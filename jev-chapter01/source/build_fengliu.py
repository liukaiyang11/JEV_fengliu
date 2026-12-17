#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble 风柳骑士 · Knowledge Visualization offline HTML and complete Markdown for JEV Chapter 01."""

import base64
import json
import re
import subprocess
from html import escape as E
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
SRC = ROOT / "source"
SVG_DIR = ROOT / "svg"
SHELL_PATH = REPO_ROOT / ".agents" / "skills" / "fengliu-knowledge-viz" / "resources" / "article_shell.html"
PROFILE = json.loads((REPO_ROOT / "viz-profile.json").read_text(encoding="utf-8"))

# Map original tokens in chapter01.md -> (svg_file, fig_num, title, caption)
FIG_MAP = {
    "fig01": ("1-01.svg", "图 1-1", "企业智能客服中的决策与生成",
              "业务流程示例，并非必须进行六次模型调用。实际系统可以合并判断，也可以使用规则直接执行部分节点。"),
    "fig02": ("1-02.svg", "图 1-2", "生成式决策与直接决策的计算路径",
              "概率为教学示例。部分决策模型支持单次前向计算，部分采用多阶段处理，不能将此图视为所有模型的统一实现。"),
    "fig03": ("1-03.svg", "图 1-3", "人工智能相关决策技术的发展脉络",
              "按照代表性技术出现或普及的时期划分，各技术路线长期并行发展。"),
    "fig04": ("1-04.svg", "图 1-4", "新一轮类型化决策模型发展时间线",
              "时间线与研究日期沿用原章，参考资料见本章附录 C。"),
    "fig05": ("1-05.svg", "图 1-5", "类型化决策模型的通用逻辑结构",
              "这里描述的是功能抽象。不同模型的实际计算结构不完全相同。"),
    "choice": ("1-06.svg", "图 1-6", "Choice 决策结果示例",
               "推荐部门：财务与支付。教学模拟数据，并非实际 API 测试结果。"),
    "score": ("1-07.svg", "图 1-7", "Score 决策结果示例",
              "假设概率分布，所有等级概率之和为 100%。"),
    "fig06": ("1-08.svg", "图 1-8", "概率校准与实际准确率",
              "示意曲线，并非任何具体模型的实际评测数据。"),
    "fig07": ("1-09.svg", "图 1-9", "JEV 在人工智能技术体系中的位置",
              "算法归属示意图。JEV 与 LLM 的能力可以重叠，部分开放权重决策模型直接复用 LLM 主干网络；并非两个完全互斥的集合。"),
    "fig08": ("1-10.svg", "图 1-10", "生成头与决策头的区别",
              "参考开放权重 JEV 类模型的实现进行抽象，并不是 TypeSafe 原版 Jev 的内部架构图。"),
    "fig09": ("1-11.svg", "图 1-11", "不同模型的应用能力定位",
              "概念定位图，不是量化评测。不同规模、训练方式和任务下的实际能力可能发生重叠或逆转。"),
    "params": ("1-12.svg", "图 1-12", "不同模型的代表性参数规模",
               "横轴采用对数刻度，以同时展示百万级与百亿级模型。B 表示十亿参数。不同模型的架构、激活参数量、量化方式不同，参数规模不能直接换算成速度。"),
    "fig10": ("1-13.svg", "图 1-13", "快速决策与深度思考的协同架构",
              "本系列提出的系统级研究架构，不是某个模型的官方内部架构图。"),
    "fig11": ("1-14.svg", "图 1-14", "强化学习的基本交互机制", ""),
    "fig12": ("1-15.svg", "图 1-15", "重排序模型与决策模型",
              "示意数据。重排序分数不一定是概率，也不一定需要归一化。"),
    "fig13": ("1-16.svg", "图 1-16", "世界模型与决策模型的协同关系",
              "一种可能的组合架构，不代表现有 JEV 已经具备完整世界建模能力。"),
    "fig14": ("1-17.svg", "图 1-17", "决策相关技术能力地图",
              "系统协同关系示意，各模块均为可选组件，并非决策模型的必要依赖。"),
    "bert": ("1-18.svg", "图 1-18", "BERT 分类架构", ""),
    "sales_probs": ("1-19.svg", "图 1-19", "JEV 候选动作概率模拟",
                    "推荐动作：创建跟进任务。仍需验证联系授权、具体跟进时间和业务权限。这里的所有概率均为教学构造，尚未调用真实模型。"),
    "fig15": ("1-20.svg", "图 1-20", "智能销售 Agent 的混合决策架构",
              "本系列的贯穿案例与目标架构，尚未完成真实模型部署和业务验证。"),
    "fig16": ("1-21.svg", "图 1-21", "类型化决策模型的潜在应用领域",
              "优先级为本系列的研究安排，并非市场成熟度排名，也不代表这些领域均已有规模化 JEV 商业部署。"),
    "benchmark": ("1-22.svg", "图 1-22", "部分模型公开决策评测准确率",
                  '同一公开评测项目中的部分条目，非全行业排名。来源：<a href="#r09">LocalLLaMA/typed-decisions</a>。不同条目存在模型版本、调用接口、请求组织方式等差异，不能视为严格受控实验。'),
    "fig17": ("1-23.svg", "图 1-23", "企业 AI 决策技术选型路径",
              "候选技术初筛方法，并非排他性决策树。复杂任务可同时采用多种技术。"),
}

QUESTIONS = [
    ("JEV 在算法体系中是否是独立于深度学习之外的新类别？",
     "不是。公开的 JEV 类模型通常属于深度学习体系，部分直接基于预训练语言模型进行改造。"),
    ("为什么决策模型可能比生成式 LLM 更快？",
     "专用决策头可以减少逐 Token 自回归生成，但主干网络计算依然存在。"),
    ("JEV 一定比 XGBoost 快吗？",
     "不一定。轻量的传统机器学习模型完全可能具有更低的推理延迟。"),
    ("TypeSafe Jev 与 AutoTrust JEV 是同一模型吗？",
     "不是。前者是 TypeSafe 的商业模型，后者是独立团队开发的开放权重实现。"),
    ("Choice、Score、Noul 有什么区别？",
     "分别对应候选类别选择、等级评分和二元语义判断。"),
    ("模型输出 95% 置信度就一定有 95% 的正确率吗？",
     "不一定，需要通过真实业务评测进行概率校准验证。"),
    ("System 1 与 System 2 应该如何协同？",
     "将适合快速判断的任务分配给低开销路径，复杂任务升级到深度推理，高风险任务由独立策略治理。"),
    ("决策模型与世界模型有什么区别？",
     "世界模型关注状态及未来变化预测，决策模型关注指定目标下的候选判断。"),
    ("决策模型适合替换所有 LLM 调用吗？",
     "不适合。开放式生成、复杂推理、规划等任务仍可能更适合 LLM。"),
    ("为什么决策模型需要 Harness？",
     "模型负责判断，Harness 及软件策略负责状态、工具、权限、执行、审计和反馈闭环。"),
]

CHAPTER_OUTLINE = [
    ("发展历史与技术定位", "本次已输出"),
    ("底层架构与训练机制", "下一章"),
    ("参数规模、性能评测与模型选型", "性能研究"),
    ("行业应用与商业价值", "业务研究"),
    ("开源生态与真实项目拆解", "生态研究"),
    ("Agent Harness 工程实践", "工程落地"),
]

EXTRA_CSS = """
.panel-box{border:1px solid var(--line);background:var(--wash);padding:20px 22px;margin:24px 0 30px}
.panel-box h4{margin:0 0 12px;font-size:19px}
.mini-card{border:1px solid var(--line);background:var(--p);padding:16px 18px}
.mini-card .kicker{font-size:12.5px;letter-spacing:.08em;color:var(--o);font-weight:700;margin-bottom:4px}
.mini-card strong{display:block;font-size:17px;margin-bottom:6px;color:var(--n)}
.mini-card p{margin:6px 0;font-size:15.5px;line-height:1.7}
.mini-card .big-score{display:block;font:700 28px/1.2 Arial,sans-serif;color:var(--o);margin-top:4px}
.mini-card .sub-note,.panel-note{font-size:13.5px;color:var(--g);margin-top:8px;line-height:1.65}
.lab-kicker{font:700 12.5px/1.4 Arial,"PingFang SC",sans-serif;letter-spacing:.1em;color:var(--o);margin-bottom:6px}
.opt-group{display:flex;flex-wrap:wrap;gap:10px 18px;margin:8px 0 14px}
.opt-item{display:inline-flex!important;align-items:center;gap:7px;cursor:pointer;font-size:15.5px;min-height:36px}
.opt-item input{width:17px;height:17px;accent-color:var(--o);margin:0;flex:none}
.check-list{display:flex;flex-direction:column;gap:4px;margin:12px 0 16px;padding:10px 14px;background:var(--p);border:1px solid var(--line)}
.check-list .opt-item{display:flex!important}
.bar-track{height:8px;background:var(--line);margin-top:8px;border-radius:2px;overflow:hidden}
.bar-fill{display:block;height:100%;background:var(--n);transition:width .2s}
.bar-fill.accent{background:var(--o)}
.warn-text{color:var(--o)!important}
.metrics.four{grid-template-columns:repeat(2,1fr)}
.chapter-row{display:flex;align-items:baseline;gap:14px;padding:8px 0;border-bottom:1px solid var(--line);font-size:15.5px}
.chapter-row:last-child{border-bottom:0}
.chapter-row .ch-num{font:700 14px Arial;color:var(--o);min-width:24px}
.chapter-row small{color:var(--g);margin-left:10px;font-size:13.5px}
.quiz-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.quiz-foot{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:14px;flex-wrap:wrap}
.cap-title{font-weight:700;color:var(--n)}
.cap-desc{display:block;margin-top:3px;font-size:13.5px;color:var(--g)}
.part-divider{margin:56px 0 18px;padding:10px 16px;background:var(--n);color:var(--p);font-size:15px;font-weight:700;letter-spacing:.12em}
nav a span{width:36px}
@media(max-width:640px){.metrics.four{grid-template-columns:1fr}}
"""

CUSTOM_JS = r"""
// Chapter 01 Interactive Labs & Quiz
(()=>{
  const num=id=>Number($(id).value);
  const fmt=(v,n=1)=>v.toLocaleString('zh-CN',{maximumFractionDigits:n});
  const isChk=id=>$(id).checked;
  const bind=(id,fn)=>{const el=$(id);if(!el)return;el.addEventListener('input',fn);el.addEventListener('change',fn);fn()};

  function lab1(){
    const c=num('confidence'), t=num('threshold'), r=document.querySelector('input[name=risk]:checked').value;
    put('confidence-v', c+'%');
    put('threshold-v', t+'%');
    let title, desc;
    if(r==='high'){title='进入人工审核';desc='即使模型置信度很高，高风险动作仍由业务规则强制拦截。'}
    else if(c>=t&&r==='low'){title='自动执行';desc='模型判断满足当前阈值，且动作风险较低。'}
    else if(c<50){title='补充信息或拒绝判断';desc='当前证据不足，不宜直接执行。'}
    else{title='交由 LLM 二次判断';desc='当前判断未满足自动执行的全部条件。'}
    put('lab1-title', title);
    put('lab1-desc', desc);
  }

  function lab2(){
    const p=num('prefill'), n=num('tokens'), d=num('per-token'), h=num('head-time');
    const llm=p+n*d, dec=p+h;
    for(const [k,v,u] of [['prefill',p,' ms'],['tokens',n,''],['per-token',d,' ms'],['head-time',h,' ms']]) put(k+'-v', v+u);
    put('llm-time', fmt(llm)+' ms');
    put('decision-time', fmt(dec)+' ms');
    put('speedup', (llm/dec).toFixed(2)+'×');
    $('llm-bar').style.width = (llm/Math.max(llm,dec)*100)+'%';
    $('decision-bar').style.width = (dec/Math.max(llm,dec)*100)+'%';
  }

  function lab3(){
    const n=num('requests'), r=num('escalation'), f=num('fast-ms'), s=num('slow-ms');
    const h=f+r/100*s;
    for(const [k,v,u] of [['requests',n,' 次'],['escalation',r,'%'],['fast-ms',f,' ms'],['slow-ms',s,' ms']]) put(k+'-v', fmt(v)+u);
    put('all-llm', fmt(s)+' ms');
    put('hybrid-time', fmt(h)+' ms');
    put('saved-calls', fmt(Math.round(n*(1-r/100))));
    const el=$('latency-change');
    el.textContent=(h<s?'降低 ':'增加 ')+(Math.abs(1-h/s)*100).toFixed(1)+'%';
    if(h===s) el.textContent='不变 0.0%';
    el.classList.toggle('warn-text', h>s);
  }

  function lab4(){
    const input=document.querySelector('input[name=task-input]:checked').value;
    const rule=isChk('fixed-rules'), dy=isChk('dynamic-labels'), gen=isChk('generation');
    let title, desc;
    if(rule){title='规则引擎';desc='优先采用确定性逻辑，避免承担不必要的模型推理开销。'}
    else if(input==='numeric'){title='传统机器学习 / 专用算法';desc='优先研究结构化特征预测与专用算法，再判断是否需要语义模型。'}
    else if(gen){title='LLM / 混合架构';desc='保留大语言模型的推理与生成能力，同时考虑拆分高频决策节点。'}
    else if(dy){title='JEV / GEV / 零样本分类模型';desc='运行时动态候选类别和语义判断是类型化决策模型值得探索的典型场景。'}
    else{title='BERT / 小型分类模型';desc='类别稳定时，经过任务优化的小型分类器可能更具成本优势。'}
    put('lab4-title', title);
    put('lab4-desc', desc);
    $('performance-note').hidden=!isChk('high-frequency');
    $('risk-note').hidden=!isChk('high-risk');
  }

  for(const [id,fn] of [['lab1',lab1],['lab2',lab2],['lab3',lab3],['lab4',lab4]]) bind(id,fn);

  // Quiz state with graceful localStorage fallback
  const load=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
  const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}};
  const quiz=all('.quiz-check'), qkey='jev-handbook-ch01-quiz-v1';
  const old=load(qkey,[]);
  if(Array.isArray(old)) quiz.forEach((c,i)=>{c.checked=old.includes(i)});
  function updateQuiz(){
    const indices=quiz.flatMap((c,i)=>c.checked?[i]:[]);
    put('quiz-count', indices.length+'/10');
    const prog=$('quiz-progress');
    if(prog) prog.value=indices.length;
    const ok=save(qkey,indices);
    put('quiz-storage', ok?'自测进度已在当前浏览器本地保存。':'当前浏览器未允许本地存储；进度仅在本次页面会话中有效。');
  }
  quiz.forEach(c=>c.addEventListener('change',updateQuiz));
  $('quiz-reset').addEventListener('click',()=>{
    quiz.forEach(c=>c.checked=false);
    all('.quiz-row details').forEach(d=>d.open=false);
    updateQuiz();
  });
  updateQuiz();
})();
"""


def build_figure_html(token_key):
    svg_file, fig_num, title, caption = FIG_MAP[token_key]
    svg_text = (SVG_DIR / svg_file).read_text(encoding="utf-8")
    b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    cap_desc = f'<span class="cap-desc">{caption}</span>' if caption else ""
    return (
        f'<figure id="fig-{svg_file[:-4]}">'
        f'<button class="view" type="button" aria-label="放大查看 {E(fig_num)} {E(title)}">'
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{E(fig_num)}：{E(title)}">'
        f'</button>'
        f'<figcaption>'
        f'<span><span class="cap-title">{E(fig_num)}　{E(title)}</span>{cap_desc}</span>'
        f'<button class="zoom" type="button">放大查看 ↗</button>'
        f'</figcaption>'
        f'</figure>'
    )


def build_components_html():
    comps = {}
    for k in FIG_MAP:
        comps[k] = build_figure_html(k)

    # Chapter progress bar from viz-profile.json
    ch_steps = "".join(
        f'<div class="chapter-step{" current" if ch["num"] == "01" else ""}">'
        f'<span>{E(ch["num"])}</span>{E(ch["label"])}</div>'
        for ch in PROFILE.get("chapters", [])
    )
    comps["chapter_progress"] = (
        '<section class="chapter-bar">'
        '<div class="kicker">CHAPTER 01 / 06　　研究基准日期：2026 年 11 月 29 日</div>'
        f'<div class="chapter-steps">{ch_steps}</div>'
        '</section>'
    )

    def panel(title, body, note=""):
        h4 = f"<h4>{E(title)}</h4>" if title else ""
        nt = f'<div class="panel-note">{E(note)}</div>' if note else ""
        return f'<section class="panel-box">{h4}{body}{nt}</section>'

    def mini(title, body, kicker=""):
        kk = f'<div class="kicker">{E(kicker)}</div>' if kicker else ""
        return f'<div class="mini-card">{kk}<strong>{E(title)}</strong>{body}</div>'

    def twos(*parts):
        return '<div class="twos">' + "".join(parts) + "</div>"

    comps["families"] = panel("", twos(
        mini("Jev · TypeSafe AI", '<p>提出 System One Model 产品定位。</p><div class="sub-note">商业托管模型</div>', "原始商业模型"),
        mini("JEV / GEV · AutoTrust AI Lab", '<p>基于已有基础模型开发专用决策能力。</p><div class="sub-note">可研究、可部署的模型</div>', "独立开放权重实现"),
    ))
    comps["systems"] = panel("", twos(
        mini("System 1 · 快速、直觉式判断", '<p>识别熟悉模式<br>快速选择动作<br>较低思考开销<br>适合高频任务</p><div class="sub-note">例如：识别客户退款意图。</div>'),
        mini("System 2 · 缓慢、审慎式思考", '<p>复杂逻辑推理<br>多步骤分析<br>探索未知方案<br>更高计算预算</p><div class="sub-note">例如：分析企业复杂财务异常。</div>'),
    ))
    comps["reward"] = panel(
        "奖励模型的典型任务",
        '<p>用户问题：我的订单被重复扣款怎么办？</p>' + twos(
            mini("回答 A", '<p>我们先核查支付记录，再根据退款规则处理。</p><div class="kicker">奖励评分</div><span class="big-score">0.92</span>'),
            mini("回答 B", '<p>请重新支付一次，系统可能会自动退款。</p><div class="kicker">奖励评分</div><span class="big-score">0.21</span>'),
        ),
        "模拟评分，用于解释奖励模型的作用。",
    )
    comps["governance"] = panel(
        "模型判断与业务执行的职责隔离",
        twos(
            mini("模型层", '<p>理解业务语义<br>预测候选动作<br>评价结果<br>输出置信度</p>'),
            mini("软件治理层", '<p>检查真实状态<br>验证业务规则<br>控制操作权限<br>执行及审计</p>'),
        ),
    )

    def slide_field(fid, label, mn, mx, step, val, unit=""):
        return (
            f'<div class="slide">'
            f'<label for="{fid}">{E(label)}</label>'
            f'<output id="{fid}-v" for="{fid}">{val}{unit}</output>'
            f'<input type="range" id="{fid}" min="{mn}" max="{mx}" step="{step}" value="{val}">'
            f'</div>'
        )

    def radio(name, val, label, checked=False):
        ck = " checked" if checked else ""
        return f'<label class="opt-item"><input type="radio" name="{name}" value="{val}"{ck}><span>{E(label)}</span></label>'

    def check(cid, label, checked=False):
        ck = " checked" if checked else ""
        return f'<label class="opt-item"><input type="checkbox" id="{cid}"{ck}><span>{E(label)}</span></label>'

    def lab_wrap(lid, title, body, note):
        return (
            f'<section class="lab" id="{lid}">'
            f'<div class="lab-kicker">INTERACTIVE LAB · 交互式实验</div>'
            f'<h4>{E(title)}</h4>'
            f'{body}'
            f'<div class="hint">{E(note)}</div>'
            f'</section>'
        )

    comps["lab1"] = lab_wrap(
        "lab1",
        "实验 1-1：置信度与业务风险如何影响决策",
        slide_field("confidence", "模型决策置信度", 0, 100, 1, 92, "%")
        + slide_field("threshold", "自动执行阈值", 50, 99, 1, 85, "%")
        + '<div style="margin-top:12px"><strong>业务风险等级</strong><div class="opt-group">'
        + radio("risk", "low", "低风险", True)
        + radio("risk", "medium", "中风险")
        + radio("risk", "high", "高风险")
        + '</div></div>'
        + '<div class="decision" aria-live="polite">'
        + '<div style="font-size:12.5px;letter-spacing:.08em;opacity:.85">当前业务策略结果</div>'
        + '<b id="lab1-title">自动执行</b>'
        + '<p id="lab1-desc" style="margin:4px 0 0;font-size:15px">模型判断满足当前阈值，且动作风险较低。</p>'
        + '</div>',
        "这是业务策略模拟器，不包含真实模型推理。阈值仅用于教学。",
    )

    comps["lab2"] = lab_wrap(
        "lab2",
        "实验 1-2：减少自回归生成能节省多少时间？",
        '<p class="hint" style="margin-top:0">假设两类模型主干计算开销相同，不计网络、排队和工具执行时间。</p>'
        + slide_field("prefill", "主干网络计算耗时", 10, 300, 5, 60, " ms")
        + slide_field("tokens", "LLM 输出 Token 数量", 1, 200, 1, 40)
        + slide_field("per-token", "每个追加 Token 解码耗时", 1, 30, 1, 8, " ms")
        + slide_field("head-time", "决策头计算与处理耗时", 1, 30, 1, 3, " ms")
        + '<div class="trio" aria-live="polite">'
        + '<div><small>生成式 LLM</small><b id="llm-time">380 ms</b><div class="bar-track"><span id="llm-bar" class="bar-fill" style="width:100%"></span></div></div>'
        + '<div><small>直接决策模型</small><b id="decision-time">63 ms</b><div class="bar-track"><span id="decision-bar" class="bar-fill accent" style="width:16.6%"></span></div></div>'
        + '<div><small>模拟加速比（LLM / 决策模型）</small><b id="speedup" style="color:var(--o)">6.03×</b><small>理论计算参考</small></div>'
        + '</div>',
        "理论计算器，并非真实硬件测试。将 LLM 输出 Token 数量调整到 1，可以观察两种机制的速度差距如何缩小。这里将首词元相关计算近似归入主干计算，未单独建模。",
    )

    comps["lab3"] = lab_wrap(
        "lab3",
        "实验 1-3：双系统架构的收益模拟",
        slide_field("requests", "业务请求数量", 100, 10000, 100, 1000, " 次")
        + slide_field("escalation", "需要升级至 LLM 的比例", 0, 100, 5, 20, "%")
        + slide_field("fast-ms", "System 1 单次耗时", 20, 500, 10, 80, " ms")
        + slide_field("slow-ms", "System 2 单次耗时", 200, 5000, 100, 1000, " ms")
        + '<div class="metrics four" aria-live="polite">'
        + '<div><small>全部使用 LLM · 平均单次耗时</small><b id="all-llm">1,000 ms</b></div>'
        + '<div><small>混合决策架构 · 平均单次耗时</small><b id="hybrid-time">280 ms</b></div>'
        + '<div><small>减少的 LLM 调用次数</small><b id="saved-calls">800</b></div>'
        + '<div><small>平均延迟变化</small><b id="latency-change">降低 72.0%</b></div>'
        + '</div>',
        "假设每个请求先执行一次快速决策，升级请求再额外调用一次 LLM。不考虑并发、缓存、重试、误判和网络延迟。",
    )

    comps["lab4"] = lab_wrap(
        "lab4",
        "实验 1-4：AI 决策模型选型助手",
        '<strong>主要输入数据类型</strong><div class="opt-group">'
        + radio("task-input", "numeric", "结构化数据、数值特征")
        + radio("task-input", "semantic", "自然语言、图像等语义数据", True)
        + '</div><div class="check-list">'
        + check("fixed-rules", "可以通过明确的确定性规则解决任务")
        + check("dynamic-labels", "业务类别或候选动作经常变化", True)
        + check("generation", "需要复杂推理或生成开放式内容")
        + check("high-frequency", "属于高频调用，对响应延迟较敏感", True)
        + check("high-risk", "涉及资金、权限或高风险业务动作")
        + '</div>'
        + '<div class="decision" aria-live="polite">'
        + '<div style="font-size:12.5px;letter-spacing:.08em;opacity:.85">建议优先验证的技术路线</div>'
        + '<b id="lab4-title">JEV / GEV / 零样本分类模型</b>'
        + '<p id="lab4-desc" style="margin:4px 0 0;font-size:15px">运行时动态候选类别和语义判断是类型化决策模型值得探索的典型场景。</p>'
        + '</div>'
        + '<div id="performance-note" class="panel-box" style="margin:12px 0;padding:12px 16px"><strong>性能验证要求</strong><p class="hint" style="margin:4px 0 0">重点比较 P95 延迟、吞吐量、准确率与单位成功任务成本。</p></div>'
        + '<div id="risk-note" class="panel-box" style="margin:12px 0;padding:12px 16px;border-left:4px solid var(--o)" hidden><strong class="warn-text">安全治理要求</strong><p class="hint" style="margin:4px 0 0">必须设置独立规则、权限校验、人工审核及执行审计。</p></div>',
        "本工具采用教学启发式规则，不是经过训练的决策模型，也不能替代正式技术评测。",
    )

    quiz_rows = "".join(
        f'<div class="quiz-row">'
        f'<label><input type="checkbox" class="quiz-check" id="quiz-{i+1}"><span>{i+1}. {E(q)}</span></label>'
        f'<details><summary>查看答案 / 收起答案</summary><p>{E(a)}</p></details>'
        f'</div>'
        for i, (q, a) in enumerate(QUESTIONS)
    )
    comps["quiz"] = (
        '<section class="quiz" id="quiz">'
        '<div class="quiz-head"><strong>第一章学习进度</strong><b id="quiz-count">0/10</b></div>'
        '<div class="progress"><progress id="quiz-progress" max="10" value="0" aria-label="自测完成数"></progress></div>'
        f'{quiz_rows}'
        '<div class="quiz-foot"><span class="hint" id="quiz-storage">自测进度</span>'
        '<button type="button" id="quiz-reset">重置自测</button></div>'
        '</section>'
    )

    ch_rows = "".join(
        f'<div class="chapter-row"><span class="ch-num">0{i+1}</span>'
        f'<div><strong>{E(t)}</strong><small>{E(d)}</small></div></div>'
        for i, (t, d) in enumerate(CHAPTER_OUTLINE)
    )
    comps["final_progress"] = panel(
        "六章研究进度 · 1 / 6",
        '<div class="progress"><progress max="6" value="1" aria-label="六章总进度"></progress><span>1 / 6</span></div>'
        + ch_rows,
    )
    return comps


def build_html():
    raw_md = (SRC / "chapter01.md").read_text(encoding="utf-8")
    # Strip top 3 title lines since they render in the editorial .hero block
    lines = raw_md.splitlines()
    assert lines[0].startswith("# AI 决策模型深度研究")
    assert lines[4].startswith("# 第一章：")
    body_md = "\n".join(lines[6:])

    fragment = subprocess.run(
        ["pandoc", "-f", "markdown+tex_math_dollars+raw_html", "-t", "html5", "--mathml", "--no-highlight"],
        input=body_md, text=True, capture_output=True, check=True,
    ).stdout

    comps = build_components_html()
    for key, val in comps.items():
        pat = r"<p>\s*" + re.escape("{{" + key + "}}") + r"\s*</p>"
        fragment, cnt = re.subn(pat, lambda m: val, fragment)
        assert cnt == 1, f"Token {key} matched {cnt} times"
    assert not re.search(r"\{\{[a-z0-9_]+\}\}", fragment), "Unreplaced template token in HTML"

    soup = BeautifulSoup(fragment, "html.parser")

    # Convert mid-article H1 ("本章附录", "从第一章进入第二章") into styled section dividers
    for h1 in list(soup.find_all("h1")):
        div = soup.new_tag("div", attrs={"class": "part-divider"})
        div.string = h1.get_text(" ", strip=True)
        h1.replace_with(div)

    # Build 2-level collapsible TOC for h2 and h3
    nav_items = []
    parent_id = None
    h2_idx = 0
    h3_idx = 0
    for h in soup.select("h2, h3"):
        txt = re.sub(r"\s+", " ", h.get_text(" ", strip=True))
        if h.name == "h2":
            h2_idx += 1
            m = re.match(r"^(\d+\.\d+)\s+(.*)", txt)
            m_app = re.match(r"^([A-D])\.\s+(.*)", txt)
            if m:
                hid = "sec-" + m.group(1).replace(".", "-")
                code_lbl, short_lbl = m.group(1), m.group(2)
            elif m_app:
                hid = "app-" + m_app.group(1).lower()
                code_lbl, short_lbl = f"附{m_app.group(1)}", m_app.group(2)
            elif "导读" in txt:
                hid = "sec-intro"
                code_lbl, short_lbl = "导读", txt
            elif "预告" in txt:
                hid = "sec-next"
                code_lbl, short_lbl = "预告", txt
            else:
                hid = f"sec-{h2_idx:02d}"
                code_lbl, short_lbl = f"{h2_idx:02d}", txt
            h["id"] = hid
            parent_id = hid
            nav_items.append(f'<a href="#{hid}"><span>{E(code_lbl)}</span>{E(short_lbl)}</a>')
        else:
            h3_idx += 1
            m = re.match(r"^(\d+\.\d+\.\d+)\s+(.*)", txt)
            hid = "sec-" + m.group(1).replace(".", "-") if m else f"sub-{h3_idx:02d}"
            h["id"] = hid
            nav_items.append(f'<a class="sub" data-parent="{parent_id}" href="#{hid}">{E(txt)}</a>')

    # Wrap tables in .tbl
    for tbl in list(soup.find_all("table")):
        wrap = soup.new_tag("div", attrs={"class": "tbl", "tabindex": "0", "role": "region", "aria-label": "数据表格，可横向滚动"})
        tbl.wrap(wrap)

    # Upgrade code blocks to .code-dark with language header and copy button
    for pre in list(soup.find_all("pre")):
        classes = pre.get("class", [])
        code_el = pre.find("code")
        code_classes = code_el.get("class", []) if code_el else []
        lang = "CODE"
        for cl in classes + code_classes:
            if cl in ("json", "python", "bash", "text", "yaml"):
                lang = cl.upper()
                break
        if lang == "CODE" and code_el:
            txt_c = code_el.get_text()
            if txt_c.lstrip().startswith("{"):
                lang = "JSON"
            elif "def " in txt_c or "if " in txt_c:
                lang = "PYTHON"
        box = soup.new_tag("div", attrs={"class": "code-dark"})
        head = soup.new_tag("div", attrs={"class": "code-head"})
        sp = soup.new_tag("span")
        sp.string = lang
        btn = soup.new_tag("button", attrs={"type": "button", "class": "copy-btn"})
        btn.string = "复制"
        head.append(sp)
        head.append(btn)
        pre.wrap(box)
        box.insert(0, head)

    # External links open safely in new tab
    for link in soup.select('a[href^="https://"]'):
        link["target"] = "_blank"
        link["rel"] = "noopener noreferrer"

    # Preserve original delivery note verbatim and append engineering conversion note
    for p in soup.find_all("p"):
        if p.get_text().startswith("本次采用的是对话内正文交付形式"):
            extra = soup.new_tag("p", attrs={"class": "hint"})
            extra.string = "工程交付说明：上段保留原始对话交付时的原文说明；现已按「风柳骑士 · Knowledge Visualization」规范完成离线单文件 HTML、完整 Markdown、23 张品牌矢量 SVG、3000px 高清 PNG 与 ZIP 工程包重构。原文技术主张与参考资料沿用初稿。"
            p.insert_after(extra)

    hero_html = (
        '<div class="hero">'
        f'<div class="series">{E(PROFILE["series_name"])} · {E(PROFILE["series_code"])} · CHAPTER 01 / 06</div>'
        '<h1>第一章：决策模型的诞生、发展与技术定位</h1>'
        '<p class="sub">从 JEV 技术原理、行业应用到 Agent Harness 工程实践</p>'
        '<p class="term"><b>核心术语速览</b>JEV / GEV（类型化决策模型）· LLM（大语言模型）· System 1 / 2（快速决策 / 深度思考）· Calibration（概率校准）· Agent Harness（智能体运行与治理框架）</p>'
        '</div>'
    )

    article_html = f"<style>{EXTRA_CSS}</style>\n{hero_html}\n{soup}"

    quick_links = "".join([
        '<a href="#lab1">实验 1-1</a>',
        '<a href="#lab2">实验 1-2</a>',
        '<a href="#lab3">实验 1-3</a>',
        '<a href="#lab4">实验 1-4</a>',
        '<a href="#app-a">术语表</a>',
        '<a href="#quiz">自测 10 题</a>',
    ])

    shell = SHELL_PATH.read_text(encoding="utf-8")
    out_html = (
        shell
        .replace("{{PAGE_TITLE}}", "AI 决策模型深度研究 · 第一章：决策模型的诞生、发展与技术定位")
        .replace("{{JUMP_HREF}}", "#quiz")
        .replace("{{JUMP_LABEL}}", "自测与实验")
        .replace("{{NAV_LINKS}}", "\n      ".join(nav_items))
        .replace("{{QUICK_LINKS}}", quick_links)
        .replace("{{ARTICLE_HTML}}", article_html)
        .replace("{{VOLUME_LABEL}}", f'{PROFILE["series_name"]} · 第一章（01 / 06）')
        .replace("{{CUSTOM_JS}}", CUSTOM_JS)
    )

    (ROOT / "jev-chapter01.html").write_text(out_html, encoding="utf-8")
    # Also sync index.html so double-clicking index.html opens the refactored edition
    (ROOT / "index.html").write_text(out_html, encoding="utf-8")
    print(f"Built jev-chapter01.html & index.html ({len(out_html):,} chars, {len(nav_items)} TOC links)")


def build_markdown():
    md = (SRC / "chapter01.md").read_text(encoding="utf-8")

    # Add top metadata banner linking to offline interactive HTML
    banner = (
        "> **风柳骑士 · Knowledge Visualization（知识可视化）**  \n"
        "> 系列：**AI 决策模型深度研究（JEV / GEV · 第 01 / 06 章）**｜研究基准日期：2026 年 11 月 29 日  \n"
        "> 交互阅读版：[打开离线交互 HTML（含 4 组实时模拟实验与 10 题自测）](jev-chapter01.html)\n\n"
    )
    md = banner + md

    # Replace all 23 figure tokens with relative svg/ links + original captions
    for key, (svg_file, fig_num, title, caption) in FIG_MAP.items():
        plain_cap = re.sub(r"<[^>]+>", "", caption)
        block = f"![{fig_num}：{title}](svg/{svg_file})\n\n"
        if plain_cap:
            block += f"*{fig_num}：{title}——{plain_cap}*\n"
        else:
            block += f"*{fig_num}：{title}*\n"
        md = md.replace("{{" + key + "}}", block.strip())

    # Replace structural panels with clean Markdown equivalents (zero information loss)
    md = md.replace(
        "{{chapter_progress}}",
        "**全书六章进度（01 / 06）**：**`01 认知（本章）`** → `02 原理` → `03 性能` → `04 业务` → `05 生态` → `06 工程`",
    )
    md = md.replace(
        "{{families}}",
        "| 模型阵营 | 研发机构 | 核心定位 | 形态 |\n|---|---|---|---|\n"
        "| **Jev** | TypeSafe AI | 提出 System One Model 产品定位 | 原始商业托管模型 |\n"
        "| **JEV / GEV** | AutoTrust AI Lab | 基于已有基础模型开发专用决策能力 | 独立开放权重实现（可研究、可部署） |",
    )
    md = md.replace(
        "{{systems}}",
        "| 思维系统 | 特征与适用场景 | 示例 |\n|---|---|---|\n"
        "| **System 1 · 快速、直觉式判断** | 识别熟悉模式、快速选择动作、较低思考开销、适合高频任务 | 识别客户退款意图 |\n"
        "| **System 2 · 缓慢、审慎式思考** | 复杂逻辑推理、多步骤分析、探索未知方案、更高计算预算 | 分析企业复杂财务异常 |",
    )
    md = md.replace(
        "{{reward}}",
        "> **奖励模型的典型任务**（用户问题：*我的订单被重复扣款怎么办？*）\n>\n"
        "> - **回答 A**（模拟奖励评分：**0.92**）：我们先核查支付记录，再根据退款规则处理。\n"
        "> - **回答 B**（模拟奖励评分：**0.21**）：请重新支付一次，系统可能会自动退款。\n>\n"
        "> *注：模拟评分，用于解释奖励模型的作用。*",
    )
    md = md.replace(
        "{{governance}}",
        "| 职责分层 | 核心职责 |\n|---|---|\n"
        "| **模型层** | 理解业务语义、预测候选动作、评价结果、输出置信度 |\n"
        "| **软件治理层** | 检查真实状态、验证业务规则、控制操作权限、执行及审计 |",
    )

    # Interactive labs -> full description + direct anchor link to offline HTML
    lab_mds = {
        "lab1": "> **交互式实验 1-1：置信度与业务风险如何影响决策**  \n> 可调节参数：模型决策置信度（0%–100%，默认 92%）、自动执行阈值（50%–99%，默认 85%）、业务风险等级（低 / 中 / 高）。高风险动作无论置信度多高均由业务规则强制拦截。  \n> 👉 [在离线交互版 HTML 中运行实验 1-1](jev-chapter01.html#lab1)",
        "lab2": "> **交互式实验 1-2：减少自回归生成能节省多少时间？**  \n> 可调节参数：主干网络计算耗时（默认 60 ms）、LLM 输出 Token 数量（默认 40）、每个追加 Token 解码耗时（默认 8 ms）、决策头耗时（默认 3 ms）。默认对比：生成式 LLM 380 ms vs 直接决策模型 63 ms（模拟加速比 6.03×）。  \n> 👉 [在离线交互版 HTML 中运行实验 1-2](jev-chapter01.html#lab2)",
        "lab3": "> **交互式实验 1-3：双系统架构的收益模拟**  \n> 可调节参数：业务请求数量（默认 1,000 次）、升级至 LLM 比例（默认 20%）、System 1 单次耗时（默认 80 ms）、System 2 单次耗时（默认 1,000 ms）。默认结果：平均单次耗时由 1,000 ms 降至 280 ms（降低 72.0%），减少 800 次 LLM 调用。  \n> 👉 [在离线交互版 HTML 中运行实验 1-3](jev-chapter01.html#lab3)",
        "lab4": "> **交互式实验 1-4：AI 决策模型选型助手**  \n> 根据输入数据类型（结构化数值 / 自然语言图像语义）与 5 项业务特征开关（确定性规则、动态候选动作、开放生成、高频低延迟、高风险动作）实时给出优先验证路线与治理建议。  \n> 👉 [在离线交互版 HTML 中运行实验 1-4](jev-chapter01.html#lab4)",
    }
    for k, v in lab_mds.items():
        md = md.replace("{{" + k + "}}", v)

    # Quiz in Markdown (all 10 questions + answers preserved verbatim)
    quiz_md = ["*交互自测版见 [jev-chapter01.html#quiz](jev-chapter01.html#quiz)。以下为全部 10 道自测题与参考答案：*\n"]
    for i, (q, a) in enumerate(QUESTIONS, 1):
        quiz_md.append(f"{i}. **{q}**  \n   参考答案：{a}")
    md = md.replace("{{quiz}}", "\n".join(quiz_md))

    # Final progress
    fp_lines = ["| 章节 | 主题 | 状态 |", "|---|---|---|"]
    for i, (t, d) in enumerate(CHAPTER_OUTLINE, 1):
        fp_lines.append(f"| 0{i} | {t} | {d} |")
    md = md.replace("{{final_progress}}", "\n".join(fp_lines))

    assert not re.search(r"\{\{[a-z0-9_]+\}\}", md), "Unreplaced template token in Markdown"
    (ROOT / "jev-chapter01.md").write_text(md, encoding="utf-8")
    print(f"Built jev-chapter01.md ({len(md):,} chars)")


if __name__ == "__main__":
    build_html()
    build_markdown()
