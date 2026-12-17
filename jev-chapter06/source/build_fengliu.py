#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble 风柳骑士 · Knowledge Visualization offline HTML and complete Markdown for JEV Chapter 06."""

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
ENG = ROOT / "engineering" / "decision-harness-v01"
SHELL_PATH = REPO_ROOT / ".agents" / "skills" / "fengliu-knowledge-viz" / "resources" / "article_shell.html"
PROFILE = json.loads((REPO_ROOT / "viz-profile.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((SRC / "manifest_fengliu.json").read_text(encoding="utf-8"))
QUIZ = json.loads((SRC / "quiz.json").read_text(encoding="utf-8"))
DEBT = json.loads((SRC / "research-debt.json").read_text(encoding="utf-8"))

TERMS = [
    ("Decision Engineering", "决策工程"), ("Decision Subsystem", "决策子系统"), ("Decision Gateway", "决策网关"),
    ("Decision Schema", "统一决策数据模式"), ("Mock Adapter", "模拟适配器"), ("Model Registry", "模型注册中心"),
    ("Capability Router", "能力路由器"), ("Contract Validation", "接口契约校验"), ("Decision Policy", "决策策略"),
    ("Margin", "第一与第二候选项概率差"), ("Fallback", "异常降级"), ("Execution Gate", "执行授权检查"),
    ("Host Scope", "宿主作用域"), ("Agent Scope", "智能体作用域"), ("Dependency Injection", "依赖注入"),
    ("Integration Test", "集成测试"), ("Unit Test", "单元测试"), ("Confusion Matrix", "混淆矩阵"),
    ("Decision Trace", "决策运行追踪"), ("Bad Case", "失败案例"), ("MVP", "最小可行产品"),
    ("Decision-Orchestrated Agent", "决策编排型智能体"),
]

EXTRA_CSS = """
.lab-kicker{font:700 12.5px/1.4 Arial,"PingFang SC",sans-serif;letter-spacing:.1em;color:var(--o);margin-bottom:6px}
.range-row{display:grid;grid-template-columns:1fr auto;align-items:center;gap:4px 12px;margin:10px 0}
.range-row input[type=range]{grid-column:1/-1;width:100%}
.checks{display:flex;flex-wrap:wrap;gap:10px 18px;margin:14px 0;padding:12px 14px;background:var(--p);border:1px solid var(--line)}
.checks b{width:100%;font-size:14.5px;color:var(--n)}
.checks label{display:inline-flex!important;align-items:center;gap:6px;cursor:pointer;font-size:14.5px}
.checks input{width:17px;height:17px;accent-color:var(--o);margin:0}
.stat-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:14px 0}
.stat-grid>div{background:var(--p);padding:12px 14px}
.stat-grid small{display:block;font-size:13px;color:var(--g)}
.stat-grid b{display:block;font-size:21px;font-family:Arial,"PingFang SC",sans-serif;color:var(--n);margin-top:3px}
.lab-result{background:var(--n);color:var(--p);padding:14px 16px;margin:14px 0;border-left:5px solid var(--o)}
.lab-result small{display:block;font-size:12.5px;opacity:.82}
.lab-result strong{display:block;font-size:20px;margin-top:3px}
.lab-result strong.bad{color:var(--o)}
.field{display:block;margin:10px 0}
.field span{display:block;font-size:14.5px;font-weight:600;margin-bottom:4px}
.field input[type=text],.field textarea{width:100%;padding:8px 10px;background:var(--p);border:1px solid var(--line);font-size:15px}
.field textarea{min-height:84px;resize:vertical}
.button-row{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.button-row button:disabled{opacity:.45;cursor:not-allowed}
.q-result{border:1px solid var(--line);background:var(--p);padding:12px 14px;margin:10px 0}
.q-result b{display:block;margin-bottom:6px;font-size:15px;color:var(--n)}
.barrow{display:grid;grid-template-columns:110px 1fr 48px;align-items:center;gap:10px;margin:6px 0;font-size:14px}
.barrow .bar{height:9px;background:var(--line);border-radius:2px;overflow:hidden}
.barrow .bar i{display:block;height:100%;background:var(--o)}
.confusion{display:grid;grid-template-columns:1fr 1fr;gap:8px 20px}
.asset-links{display:flex;flex-wrap:wrap;gap:10px;margin:12px 0}
.asset-links a{background:var(--n);color:var(--p);padding:8px 14px;border-radius:3px;font-size:14.5px;border:0}
.asset-links a:hover{background:var(--o);color:var(--p)}
.quiz-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.quiz-foot{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:14px;flex-wrap:wrap}
.cap-title{font-weight:700;color:var(--n)}
.cap-desc{display:block;margin-top:3px;font-size:13.5px;color:var(--g)}
[hidden]{display:none!important}
nav a span{width:36px}
@media(max-width:640px){.confusion{grid-template-columns:1fr}}
"""

CUSTOM_JS = r"""
// Chapter 06: 3 Interactive Labs (Policy, GEO Workbench, Confusion Cost) + 15-Question Quiz
(()=>{
  const $q=(s,r=document)=>r.querySelector(s), $$q=(s,r=document)=>[...r.querySelectorAll(s)];
  const num=id=>Number($(id).value);
  const save=(k,v)=>{try{localStorage.setItem('jev-ch06-'+k,JSON.stringify(v));return true}catch{return false}};
  const load=(k,d)=>{try{return JSON.parse(localStorage.getItem('jev-ch06-'+k))??d}catch{return d}};

  async function copyText(text,button){
    try{
      if(navigator.clipboard&&navigator.clipboard.writeText) await navigator.clipboard.writeText(text);
      else{const el=document.createElement('textarea');el.value=text;el.style.position='fixed';el.style.opacity='0';document.body.append(el);el.select();document.execCommand('copy');el.remove()}
      const old=button.textContent;button.textContent='已复制';setTimeout(()=>button.textContent=old,1300);
    }catch{button.textContent='请手动复制'}
  }

  function ranges(container){
    for(const input of container.querySelectorAll('input[type=range]')){
      const out=$(input.dataset.out || (input.id+'-out'));
      if(out) out.value=input.value+(input.dataset.unit||'');
    }
  }

  // Lab 6-1: Policy
  function policy(){
    const lab=$('lab-policy');
    ranges(lab);
    const p=['pa','pb','pc'].map(num), sum=p.reduce((a,b)=>a+b,0), sorted=p.slice().sort((a,b)=>b-a), margin=sorted[0]-sorted[1];
    put('psum',sum+'%'); put('pmax',sorted[0]+'%'); put('pmargin',margin+'%');
    const result=sum!==100?'拒绝：概率总和无效':!$('auth').checked?'拒绝：没有操作权限':$('risk-high').checked?'人工审核：高风险任务':!$('calibrated').checked?'人工复核：尚未校准':sorted[0]<num('threshold')||margin<num('margin')?'升级判断或人工复核':'进入后续确定性业务检查';
    put('policy-result',result);
    $('policy-result').classList.toggle('bad',result.startsWith('拒绝'));
  }
  $('lab-policy').addEventListener('input',policy);
  $('lab-policy').addEventListener('change',policy);
  $('policy-reset').onclick=()=>{
    for(const [id,val] of Object.entries({pa:94,pb:4,pc:2,threshold:90,margin:30})) $(id).value=val;
    $('auth').checked=true; $('calibrated').checked=false; $('risk-low').checked=true;
    policy();
  };
  policy();

  // Lab GEO Workbench
  let geoData=null;
  const gclear=()=>{
    geoData=null; $('geo-output').replaceChildren(); $('geo-output').hidden=true;
    $('geo-copy').disabled=true;
    $('geo-run').disabled=!$('geo-article').value.trim()||!$('geo-keyword').value.trim();
  };
  $('geo-article').oninput=gclear; $('geo-keyword').oninput=gclear;
  $('geo-example').onclick=()=>{$('geo-article').value='本课程包含基础知识、项目实践及学习指导，具体学习成果因个人情况而异。';gclear()};
  $('geo-reset').onclick=()=>{$('geo-keyword').value='成人职业教育';$('geo-article').value='我们的课程面向在职学习者，采用线上学习与项目实践相结合的方式，保证毕业后一定就业。';gclear()};
  $('geo-run').onclick=()=>{
    const text=$('geo-article').value, keyword=$('geo-keyword').value.trim();
    if(!text.trim()||!keyword) return;
    const relevant=text.includes('课程'), risk=['保证','百分百','一定就业','100%'].some(t=>text.includes(t));
    const rows=[['Q1 · 内容相关性 / Choice',['相关','不确定','不相关'],relevant?[90,5,5]:[5,90,5]],['Q2 · 承诺性表达风险 / Noul',['存在疑似风险','未命中关键词'],risk?[90,10]:[10,90]],['Q3 · 内容质量 / Score',['较差','需要复核','良好'],[5,90,5]]];
    geoData={mode:'simulation',keyword,relevance:relevant?'relevant':'uncertain',claim_keyword_match:risk,policy:'review',execution_authorized:false};
    const target=$('geo-output'); target.replaceChildren();
    for(const [name,labels,values] of rows){
      const block=document.createElement('div'); block.className='q-result';
      const h=document.createElement('b'); h.textContent=name; block.append(h);
      labels.forEach((label,i)=>{
        const row=document.createElement('div'); row.className='barrow';
        row.innerHTML=`<span>${label}</span><div class="bar"><i style="width:${values[i]}%"></i></div><span>${values[i]}%</span>`;
        block.append(row);
      });
      target.append(block);
    }
    const status=document.createElement('div'); status.className='lab-result';
    status.innerHTML='<small>处理策略</small><strong>必须人工复核</strong>';
    const note=document.createElement('p'); note.className='hint';
    note.textContent='模拟分数未经过真实模型训练或概率校准。目标关键词仅作为输入记录，当前规则并不真正理解它。';
    target.append(status,note); target.hidden=false; $('geo-copy').disabled=false;
  };
  $('geo-copy').onclick=()=>{if(geoData)copyText(JSON.stringify(geoData,null,2),$('geo-copy'))};
  gclear();

  // Lab 6-2: Confusion Matrix & Error Cost
  function cost(){
    ranges($('lab-cost'));
    const [tp,fp,fn,tn]=['tp','fp','fn','tn'].map(num), n=tp+fp+fn+tn;
    const fmt=(a,b)=>b?(a/b*100).toFixed(1)+'%':'未定义';
    put('accuracy',fmt(tp+tn,n)); put('precision',fmt(tp,tp+fp));
    put('recall',fmt(tp,tp+fn)); put('f1',fmt(2*tp,2*tp+fp+fn));
    put('cost-result','¥'+(fp*num('lossfp')+fn*num('lossfn')).toLocaleString('zh-CN'));
  }
  $('lab-cost').addEventListener('input',cost);
  $('cost-reset').onclick=()=>{
    for(const [id,v] of Object.entries({tp:80,fp:10,fn:20,tn:90,lossfp:2,lossfn:100})) $(id).value=v;
    cost();
  };
  cost();

  // Quiz (15 questions)
  const quizChecks=$$q('#quiz .quiz-check'), old=load('quiz',[]);
  quizChecks.forEach((c,i)=>c.checked=Array.isArray(old)&&old.includes(i));
  function quiz(){
    const done=quizChecks.flatMap((c,i)=>c.checked?[i]:[]);
    put('quiz-count',done.length+'/15');
    const prog=$('quiz-progress'); if(prog) prog.value=done.length;
    const ok=save('quiz',done);
    put('quiz-storage',ok?'自测进度已在当前浏览器本地保存。':'当前浏览器未允许本地存储；进度仅在本次页面会话中有效。');
  }
  quizChecks.forEach(c=>c.addEventListener('change',quiz));
  $('quiz-reset').onclick=()=>{quizChecks.forEach(c=>c.checked=false);$$q('#quiz details').forEach(d=>d.open=false);quiz()};
  $('quiz-show').onclick=()=>{
    const dts=$$q('#quiz details'), open=dts.some(d=>!d.open);
    dts.forEach(d=>d.open=open);
    $('quiz-show').textContent=open?'收起全部答案':'展开全部答案';
  };
  quiz();
})();
"""


def fig_html(key):
    m = MANIFEST[key]
    svg_text = (SVG_DIR / m["file"]).read_text(encoding="utf-8")
    b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    cap_desc = f'<span class="cap-desc">{E(m["caption"])}</span>' if m.get("caption") else ""
    return (
        f'<figure id="fig-{m["file"][:-4]}">'
        f'<button class="view" type="button" aria-label="放大查看 {E(m["fig_num"])} {E(m["title"])}">'
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{E(m["fig_num"])}：{E(m["title"])}">'
        f'</button>'
        f'<figcaption>'
        f'<span><span class="cap-title">{E(m["fig_num"])}　{E(m["title"])}</span>{cap_desc}</span>'
        f'<button class="zoom" type="button">放大查看 ↗</button>'
        f'</figcaption>'
        f'</figure>'
    )


def html_table(headers, rows):
    return (
        '<div class="tbl"><table><thead><tr>'
        + "".join(f"<th>{E(h)}</th>" for h in headers)
        + "</tr></thead><tbody>"
        + "".join("<tr>" + "".join(f"<td>{E(str(c))}</td>" for c in row) + "</tr>" for row in rows)
        + "</tbody></table></div>"
    )


def md_table(headers, rows):
    return "| " + " | ".join(headers) + " |\n| " + " | ".join(["---"] * len(headers)) + " |\n" + "\n".join(
        "| " + " | ".join(map(str, r)) + " |" for r in rows
    )


def range_html(rid, label, val, mn, mx, unit="", step=1):
    return (
        f'<div class="range-row">'
        f'<label for="{rid}">{E(label)}</label>'
        f'<output id="{rid}-out" for="{rid}">{val}{unit}</output>'
        f'<input type="range" id="{rid}" data-out="{rid}-out" min="{mn}" max="{mx}" step="{step}" value="{val}" data-unit="{unit}">'
        f'</div>'
    )


def build_all():
    raw_md = (SRC / "chapter-06.md").read_text(encoding="utf-8").replace("\r\n", "\n")

    bench = json.loads((ENG / "benchmark-results.json").read_text(encoding="utf-8"))
    testlog = (ENG / "test-results.txt").read_text(encoding="utf-8")
    t_m = re.search(r"Ran 13 tests in ([\d.]+)s", testlog)
    elapsed = t_m.group(1) if t_m else "见日志"

    html_blocks = {}
    md_blocks = {}

    def reg(h, m):
        key = f"FLVBLOCK{len(html_blocks):03d}END"
        html_blocks[key] = h
        md_blocks[key] = m
        return key

    # Build replacement map for all [[TOKEN]]
    repl_map = {}
    for i in range(1, 22):
        k = f"FIG{i:02d}"
        m = MANIFEST[k]
        repl_map[k] = (
            fig_html(k),
            f'![{m["fig_num"]}：{m["title"]}](svg/{m["file"]})\n\n*{m["fig_num"]}：{m["title"]}——{m["caption"]}*',
        )

    def mathblock(*exprs):
        return "".join(f'<math xmlns="http://www.w3.org/1998/Math/MathML" display="block">{e}</math>' for e in exprs)

    repl_map["MATH01"] = (
        mathblock('<mn>0</mn><mo>≤</mo><msub><mi>p</mi><mi>i</mi></msub><mo>≤</mo><mn>1</mn>', '<mo>|</mo><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>K</mi></munderover><msub><mi>p</mi><mi>i</mi></msub><mo>−</mo><mn>1</mn><mo>|</mo><mo>≤</mo><mi>ε</mi>'),
        "$$0\\leq p_i\\leq 1$$\n\n$$\\left|\\sum_{i=1}^{K}p_i-1\\right|\\leq\\varepsilon$$",
    )
    repl_map["MATH02"] = (
        mathblock('<mi>p</mi><mo>=</mo><mo>(</mo><msub><mi>p</mi><mn>1</mn></msub><mo>,</mo><msub><mi>p</mi><mn>2</mn></msub><mo>,</mo><mo>…</mo><mo>,</mo><msub><mi>p</mi><mi>K</mi></msub><mo>)</mo>', '<msub><mi>p</mi><mi>max</mi></msub><mo>=</mo><munder><mo>max</mo><mi>i</mi></munder><msub><mi>p</mi><mi>i</mi></msub>', '<mi>Δ</mi><mo>=</mo><msub><mi>p</mi><mrow><mo>(</mo><mn>1</mn><mo>)</mo></mrow></msub><mo>−</mo><msub><mi>p</mi><mrow><mo>(</mo><mn>2</mn><mo>)</mo></mrow></msub>', '<msub><mi>p</mi><mi>max</mi></msub><mo>≥</mo><mi>τ</mi><mspace width="1em"/><mi>Δ</mi><mo>≥</mo><mi>δ</mi>'),
        "$$p=(p_1,p_2,\\ldots,p_K)$$\n\n$$p_{\\max}=\\max_i p_i,\\quad \\Delta=p_{(1)}-p_{(2)}$$\n\n$$p_{\\max}\\geq\\tau,\\quad\\Delta\\geq\\delta$$",
    )
    repl_map["MATH03"] = (
        mathblock('<mi>C</mi><mo>=</mo><mi>FP</mi><mo>×</mo><msub><mi>c</mi><mi>FP</mi></msub><mo>+</mo><mi>FN</mi><mo>×</mo><msub><mi>c</mi><mi>FN</mi></msub>'),
        "$$C=FP\\times c_{FP}+FN\\times c_{FN}$$",
    )

    lab1_h = (
        '<section class="lab" id="lab-policy"><div class="lab-kicker">INTERACTIVE LAB · 6-1 POLICY</div>'
        '<h4>Decision Policy 决策控制台</h4>'
        '<p class="hint" style="margin-top:0">修改候选概率和业务条件，观察策略输出。概率总和必须为 100%。</p>'
        + range_html("pa", "候选动作 A", 94, 0, 100, "%")
        + range_html("pb", "候选动作 B", 4, 0, 100, "%")
        + range_html("pc", "候选动作 C", 2, 0, 100, "%")
        + '<p>概率总和：<b id="psum">100%</b></p>'
        + range_html("threshold", "最低置信度阈值", 90, 50, 100, "%")
        + range_html("margin", "最低候选概率差", 30, 0, 100, "%")
        + '<div class="checks"><b>任务风险等级与治理状态</b>'
        + '<label><input type="radio" name="risk" id="risk-low" checked>低风险</label>'
        + '<label><input type="radio" name="risk" id="risk-high">高风险</label>'
        + '<label><input type="checkbox" id="calibrated">已经通过当前业务概率校准</label>'
        + '<label><input type="checkbox" id="auth" checked>已经通过独立业务权限检查</label></div>'
        + '<div class="stat-grid"><div><small>最高候选概率</small><b id="pmax">94%</b></div><div><small>第一、第二候选差值</small><b id="pmargin">90%</b></div></div>'
        + '<div class="lab-result" aria-live="polite"><small>当前策略输出</small><strong id="policy-result">人工复核：尚未校准</strong></div>'
        + '<button type="button" id="policy-reset">恢复初始参数</button>'
        + '<p class="hint">教学阈值。允许进入下一步不代表执行操作。V0.1 实际 Mock 服务始终强制复核。</p></section>'
    )
    repl_map["LAB01"] = (lab1_h, "> **交互式实验 6-1：Decision Policy 决策控制台** 👉 [在离线交互版 HTML 中运行](jev-chapter06.html#lab-policy)")

    labgeo_h = (
        '<section class="lab" id="lab-geo"><div class="lab-kicker">INTERACTIVE LAB · GEO WORKBENCH</div>'
        '<h4>Decision Workbench · GEO 内容质检</h4>'
        '<p class="hint" style="margin-top:0">离线教学模拟，无需 Python、网络或 API Key。</p>'
        '<label class="field"><span>目标关键词</span><input type="text" id="geo-keyword" value="成人职业教育"></label>'
        '<label class="field"><span>待质检文章</span><textarea id="geo-article">我们的课程面向在职学习者，采用线上学习与项目实践相结合的方式，保证毕业后一定就业。</textarea></label>'
        '<div class="button-row"><button type="button" id="geo-run">运行模拟质检</button><button type="button" id="geo-example">载入对照文章</button><button type="button" id="geo-reset">重置</button><button type="button" id="geo-copy" disabled>复制模拟结果 JSON</button></div>'
        '<div id="geo-output" aria-live="polite" hidden></div>'
        '<p class="hint">本地关键词规则与固定模拟分数，不代表真实语义判断、事实核查或发布许可。</p></section>'
    )
    repl_map["LABGEO"] = (labgeo_h, "> **交互式实验：Decision Workbench · GEO 内容质检** 👉 [在离线交互版 HTML 中运行](jev-chapter06.html#lab-geo)")

    lab2_h = (
        '<section class="lab" id="lab-cost"><div class="lab-kicker">INTERACTIVE LAB · 6-2 BUSINESS RISK</div>'
        '<h4>业务混淆矩阵与错误成本</h4>'
        '<p class="hint" style="margin-top:0">存在风险为正类。FP 为误拦截，FN 为漏检。</p>'
        '<div class="confusion">'
        + range_html("tp", "TP 正确识别风险", 80, 0, 200)
        + range_html("fp", "FP 错误拦截", 10, 0, 200)
        + range_html("fn", "FN 漏掉风险", 20, 0, 200)
        + range_html("tn", "TN 正确识别无风险", 90, 0, 200)
        + '</div><div class="stat-grid">'
        + "".join(f'<div><small>{E(lbl)}</small><b id="{cid}">—</b></div>' for cid, lbl in [("accuracy", "Accuracy 准确率"), ("precision", "Precision 精确率"), ("recall", "Recall 召回率"), ("f1", "F1 Score")])
        + '</div>'
        + range_html("lossfp", "每次错误拦截损失", 2, 1, 50, " 元")
        + range_html("lossfn", "每次风险漏检损失", 100, 10, 1000, " 元", 10)
        + '<div class="lab-result"><small>当前样本的假设错误成本</small><strong id="cost-result">¥2,020</strong></div>'
        + '<button type="button" id="cost-reset">恢复初始参数</button>'
        + '<p class="hint">成本为教学假设，实际损失需根据业务结果调查。分母为零时显示未定义。</p></section>'
    )
    repl_map["LAB02"] = (lab2_h, "> **交互式实验 6-2：业务混淆矩阵与错误成本** 👉 [在离线交互版 HTML 中运行](jev-chapter06.html#lab-cost)")

    quiz_rows = "".join(
        f'<div class="quiz-row"><label><input type="checkbox" class="quiz-check" id="quiz-{i}"><span>{i}. {E(q)}</span></label><details><summary>查看答案 / 收起答案</summary><p>{E(a)}</p></details></div>'
        for i, (q, a) in enumerate(QUIZ, 1)
    )
    quiz_h = (
        '<section class="quiz" id="quiz">'
        '<div class="quiz-head"><strong>第六章 · 15 道知识自测</strong><b id="quiz-count">0/15</b></div>'
        '<div class="progress"><progress id="quiz-progress" max="15" value="0" aria-label="自测完成数"></progress></div>'
        '<div class="button-row"><button type="button" id="quiz-show">展开全部答案</button><button type="button" id="quiz-reset">重置学习进度</button></div>'
        f'{quiz_rows}'
        '<div class="quiz-foot"><span class="hint" id="quiz-storage">自测进度</span></div></section>'
    )
    quiz_md = "*交互自测版见 [jev-chapter06.html#quiz](jev-chapter06.html#quiz)。以下为全部 15 道自测题与参考答案：*\n\n" + "\n\n".join(
        f"{i}. **{q}**  \n   参考答案：{a}" for i, (q, a) in enumerate(QUIZ, 1)
    )
    repl_map["QUIZ"] = (quiz_h, quiz_md)
    repl_map["TERMS"] = (html_table(["英文术语", "中文解释"], TERMS), md_table(["英文术语", "中文解释"], TERMS))

    dsh_code = (ENG / "dsh" / "decision-tool.ts").read_text(encoding="utf-8")
    skill_code = (ENG / "skills" / "geo-content-review" / "SKILL.md").read_text(encoding="utf-8")
    repl_map["CODEDSH"] = (
        f'<div class="code-dark"><div class="code-head"><span>TYPESCRIPT · decision-tool.ts</span><button type="button" class="copy-btn">复制</button></div><pre><code>{E(dsh_code)}</code></pre></div>',
        f"```typescript\n{dsh_code.rstrip()}\n```",
    )
    repl_map["CODESKILL"] = (
        f'<div class="code-dark"><div class="code-head"><span>MARKDOWN · geo-content-review/SKILL.md</span><button type="button" class="copy-btn">复制</button></div><pre><code>{E(skill_code)}</code></pre></div>',
        f"```markdown\n{skill_code.rstrip()}\n```",
    )

    test_h = (
        '<div class="stat-grid">'
        '<div><small>自动化测试通过</small><b>13 / 13</b></div>'
        f'<div><small>本次复跑总耗时</small><b>{E(elapsed)}s</b></div>'
        '<div><small>HTTP 请求路径已测</small><b>4</b></div>'
        '<div><small>运行环境</small><b>CPU（无真实模型）</b></div>'
        '</div>'
        '<p class="hint"><a href="engineering/decision-harness-v01/test-results.txt">查看完整测试日志 ↗</a></p>'
    )
    repl_map["TESTRESULT"] = (test_h, f"本次复跑 13/13 通过，总耗时 {elapsed}s。详见 [测试日志](engineering/decision-harness-v01/test-results.txt)。")

    bench_rows = [[r["text"], "是" if r["gold"] == "yes" else "否", "是" if r["pred"] == "yes" else "否", "正确" if r["correct"] else "错误"] for r in bench["cases"]]
    repl_map["BENCHTABLE"] = (html_table(["测试文本", "预设标签", "规则判断", "是否正确"], bench_rows), md_table(["测试文本", "预设标签", "规则判断", "是否正确"], bench_rows))

    dl_h = (
        '<section class="lab" id="lab-delivery"><div class="lab-kicker">ENGINEERING DELIVERY</div>'
        '<h4>Decision Harness V0.1 · 本地实验源码</h4>'
        '<p class="hint" style="margin-top:0">13 项测试通过。真实模型与 DSH 插件待验证。完整工程位于 <code>engineering/decision-harness-v01/</code>。</p>'
        '<div class="asset-links">'
        '<a href="engineering/decision-harness-v01.zip" download>下载独立工程 ZIP</a>'
        '<a href="engineering/decision-harness-v01/README.md">运行说明</a>'
        '<a href="engineering/decision-harness-v01/gateway.py">Python 源码</a>'
        '</div></section>'
    )
    repl_map["DOWNLOAD"] = (dl_h, "[工程 ZIP](engineering/decision-harness-v01.zip) · [运行说明](engineering/decision-harness-v01/README.md) · [Python 源码](engineering/decision-harness-v01/gateway.py)")

    for i, (start, end) in enumerate([(0, 20), (20, 30), (30, 38)], 1):
        rows_d = [(d["id"], d["question"], d["status"]) for d in DEBT[start:end]]
        repl_map[f"DEBT{i}"] = (html_table(["编号", "研究任务", "最终状态"], rows_d), md_table(["编号", "研究任务", "最终状态"], rows_d))

    processed = re.sub(r"\[\[([A-Z0-9]+)\]\]", lambda m: reg(*repl_map[m.group(1)]), raw_md)
    assert "[[" not in processed

    # Build standalone Markdown
    md_out = (
        "> **风柳骑士 · Knowledge Visualization（知识可视化）**  \n"
        "> 系列：**AI 决策模型深度研究（JEV / GEV · 第 06 / 06 章）**｜研究基准日期：2026 年 12 月 3 日  \n"
        "> 交互阅读版：[打开离线交互 HTML（含 3 组工程实验、GEO 质检工作台与 15 题自测）](jev-chapter06.html)\n\n"
    ) + processed
    for k, v in md_blocks.items():
        md_out = md_out.replace(k, v)
    assert "FLVBLOCK" not in md_out
    (ROOT / "jev-chapter06.md").write_text(md_out, encoding="utf-8")

    # Strip header before "## 本章导读"
    body_md = processed[processed.index("## 本章导读"):]
    fragment = subprocess.run(
        ["pandoc", "-f", "markdown+tex_math_dollars+raw_html", "-t", "html5", "--mathml", "--no-highlight"],
        input=body_md, text=True, capture_output=True, check=True,
    ).stdout
    for k, v in html_blocks.items():
        fragment = fragment.replace(f"<p>{k}</p>", v).replace(k, v)
    assert "FLVBLOCK" not in fragment

    soup = BeautifulSoup(fragment, "html.parser")

    # 2-level collapsible TOC
    nav_items = []
    parent_id = None
    h2_idx = 0
    h3_idx = 0
    for h in soup.select("h2, h3"):
        txt = re.sub(r"\s+", " ", h.get_text(" ", strip=True))
        if h.name == "h2":
            h2_idx += 1
            m = re.match(r"^(\d+\.\d+)\s+(.*)", txt)
            m_app = re.match(r"^附录\s*([A-E])[：:.、\s]*(.*)", txt)
            if m:
                hid = "sec-" + m.group(1).replace(".", "-")
                code_lbl, short_lbl = m.group(1), m.group(2)
            elif m_app:
                hid = "app-" + m_app.group(1).lower()
                code_lbl, short_lbl = f"附{m_app.group(1)}", m_app.group(2)
            elif "导读" in txt:
                hid = "sec-intro"
                code_lbl, short_lbl = "导读", txt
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

    for tbl in list(soup.find_all("table")):
        if tbl.find_parent(class_="tbl"):
            continue
        wrap = soup.new_tag("div", attrs={"class": "tbl", "tabindex": "0", "role": "region", "aria-label": "数据表格，可横向滚动"})
        tbl.wrap(wrap)

    for pre in list(soup.find_all("pre")):
        if pre.find_parent(class_="code-dark"):
            continue
        code_el = pre.find("code")
        lang = "CODE"
        for cl in (pre.get("class") or []) + (code_el.get("class") or [] if code_el else []):
            cl_c = cl.replace("language-", "")
            if cl_c in ("json", "python", "bash", "text", "yaml", "typescript", "markdown"):
                lang = cl_c.upper()
                break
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

    for link in soup.select('a[href^="https://"], a[href^="http://"]'):
        link["target"] = "_blank"
        link["rel"] = "noopener noreferrer"

    ch_steps = "".join(
        f'<div class="chapter-step{" current" if ch["num"] == "06" else ""}">'
        f'<span>{E(ch["num"])}</span>{E(ch["label"])}</div>'
        for ch in PROFILE.get("chapters", [])
    )
    chapter_bar = (
        '<section class="chapter-bar">'
        '<div class="kicker">CHAPTER 06 / 06　　研究基准日期：2026 年 12 月 3 日</div>'
        f'<div class="chapter-steps">{ch_steps}</div>'
        '</section>'
    )

    hero_html = (
        '<div class="hero">'
        f'<div class="series">{E(PROFILE["series_name"])} · {E(PROFILE["series_code"])} · CHAPTER 06 / 06</div>'
        '<h1>第六章：从零构建 Decision Harness</h1>'
        '<p class="sub">决策模型的工程实践 · 从统一决策网关、DSH 插件装配到 GEO 质检 MVP</p>'
        '<p class="term"><b>核心术语速览</b>Decision Engineering（决策工程）· Decision Gateway（决策网关）· Margin（候选概率差）· Execution Gate（执行授权检查）· Decision Trace（决策追踪）· Decision-Orchestrated Agent（决策编排型智能体）</p>'
        '</div>'
    )

    quick_links = "".join([
        '<a href="#lab-policy">策略控制台</a>',
        '<a href="#lab-geo">GEO 质检台</a>',
        '<a href="#lab-cost">错误成本</a>',
        '<a href="#lab-delivery">工程源码</a>',
        '<a href="#quiz">自测 15 题</a>',
    ])

    article_html = f"<style>{EXTRA_CSS}</style>\n{hero_html}\n{chapter_bar}\n{soup}"
    shell = SHELL_PATH.read_text(encoding="utf-8")
    out_html = (
        shell
        .replace("{{PAGE_TITLE}}", "AI 决策模型深度研究 · 第六章：从零构建 Decision Harness")
        .replace("{{JUMP_HREF}}", "#quiz")
        .replace("{{JUMP_LABEL}}", "自测与实验")
        .replace("{{NAV_LINKS}}", "\n      ".join(nav_items))
        .replace("{{QUICK_LINKS}}", quick_links)
        .replace("{{ARTICLE_HTML}}", article_html)
        .replace("{{VOLUME_LABEL}}", f'{PROFILE["series_name"]} · 第六章（06 / 06）')
        .replace("{{CUSTOM_JS}}", CUSTOM_JS)
    )

    (ROOT / "jev-chapter06.html").write_text(out_html, encoding="utf-8")
    (ROOT / "index.html").write_text(out_html, encoding="utf-8")
    print(f"Built jev-chapter06.html & index.html ({len(out_html):,} chars, {len(nav_items)} TOC links)")
    print(f"Built jev-chapter06.md ({len(md_out):,} chars)")


if __name__ == "__main__":
    build_all()
