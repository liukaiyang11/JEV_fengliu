#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble 风柳骑士 · Knowledge Visualization offline HTML and complete Markdown for JEV Chapter 03."""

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
MANIFEST = json.loads((SRC / "manifest_fengliu.json").read_text(encoding="utf-8"))
QUIZ = json.loads((SRC / "quiz.json").read_text(encoding="utf-8"))

EXTRA_CSS = """
.lab-head{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:8px}
.lab-kicker{font:700 12.5px/1.4 Arial,"PingFang SC",sans-serif;letter-spacing:.1em;color:var(--o)}
.lab-head .reset{margin:0;padding:5px 12px;min-height:34px;font-size:13.5px}
.controls{display:grid;grid-template-columns:1fr 1fr;gap:12px 22px;margin:12px 0 16px}
.control{min-width:0}
.control.full{grid-column:1/-1}
.control label{display:flex;justify-content:space-between;align-items:center;gap:10px;font-size:15px;margin-bottom:4px}
.results{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:14px 0}
.results .metric{background:var(--p);padding:14px 14px}
.results .metric span{display:block;font-size:13px;color:var(--g)}
.results .metric b{display:block;font-size:21px;font-family:Arial,"PingFang SC",sans-serif;color:var(--n);margin-top:4px}
.results .metric b.warn{color:var(--o)}
.barline{margin:10px 0}
.barlabel{display:flex;justify-content:space-between;font-size:14px;margin-bottom:4px}
.bartrack{height:10px;background:var(--line);border-radius:2px;overflow:hidden}
.bartrack span{display:block;height:100%;transition:width .18s}
.stack{display:flex;height:14px;border-radius:2px;overflow:hidden;margin:10px 0 6px}
.chapter-list{border:1px solid var(--line);background:var(--wash);padding:14px 18px;margin:20px 0}
.chapter-list>div{display:flex;align-items:center;gap:12px;padding:7px 0;border-bottom:1px solid var(--line);font-size:15.5px}
.chapter-list>div:last-child{border-bottom:0}
.chapter-list b{color:var(--g);font:700 13.5px Arial;min-width:24px}
.chapter-list .done b{color:var(--o)}
.filelinks{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0 8px}
.filelinks a{background:var(--n);color:var(--p);padding:7px 14px;border-radius:3px;font-size:14.5px;border:0}
.filelinks a:hover{background:var(--o);color:var(--p)}
.packnote{font-size:14px;color:var(--g);margin:6px 0 18px}
.quiz-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.quiz-foot{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:14px;flex-wrap:wrap}
.cap-title{font-weight:700;color:var(--n)}
.cap-desc{display:block;margin-top:3px;font-size:13.5px;color:var(--g)}
.ref{font-size:13.5px;font-weight:600;color:var(--o)!important;border-bottom:0!important}
nav a span{width:36px}
@media(max-width:640px){.controls{grid-template-columns:1fr}}
"""

CUSTOM_JS = r"""
// Chapter 03: 6 Interactive Labs + 14-Question Quiz (strictly 4-color palette)
(()=>{
  const $q=(s,r=document)=>r.querySelector(s), $$q=(s,r=document)=>[...r.querySelectorAll(s)];
  const fmt=(v,d=0)=>Number(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});
  const metric=(label,value,warning=false)=>`<div class="metric"><span>${label}</span><b class="${warning?'warn':''}">${value}</b></div>`;
  const bar=(label,value,max,display,color='var(--o)')=>`<div class="barline"><div class="barlabel"><span>${label}</span><b>${display}</b></div><div class="bartrack"><span style="width:${Math.max(0,Math.min(100,max?value/max*100:0))}%;background:${color}"></span></div></div>`;
  const val=(r,key)=>{const x=Number($q(`[data-key="${key}"]`,r).value);return Number.isFinite(x)?Math.max(0,x):0};

  const renderers={
    1(r){
      const p=val(r,'p'),b=val(r,'bits'),bw=val(r,'bw'),m=p*b/8;
      return `<div class="results">${metric('理论权重大小',fmt(m,2)+' GB')}${metric('读取全部权重一次',fmt(m/bw*1000,2)+' ms')}</div>`;
    },
    2(r){
      const tau=val(r,'tau'),groups=[[99,100,99],[95,200,98],[90,250,95],[80,200,88],[70,150,76],[55,100,60]];
      const accepted=groups.filter(x=>x[0]>=tau),n=accepted.reduce((s,x)=>s+x[1],0),errors=accepted.reduce((s,x)=>s+x[1]*(1-x[2]/100),0);
      return `<div class="tbl"><table><thead><tr><th>置信度</th><th>请求量</th><th>实际正确率</th><th>策略</th></tr></thead><tbody>${groups.map(x=>`<tr><td>${x[0]}%</td><td>${x[1]}</td><td>${x[2]}%</td><td>${x[0]>=tau?'自动':'升级'}</td></tr>`).join('')}</tbody></table></div>`
        +`<div class="results">${metric('自动执行覆盖率',fmt(n/10,1)+'%')}${metric('预期自动执行错误率',n?fmt(errors/n*100,2)+'%':'无样本',n&&errors/n>.01)}${metric('需要升级的请求量',fmt(1000-n))}${metric('预期自动执行错误数',fmt(errors,1))}</div>`
        +bar('自动覆盖率',n,1000,fmt(n/10,1)+'%','var(--o)');
    },
    3(r){
      const s=val(r,'state'),q=val(r,'q'),n=val(r,'n'),a=(s+q)*n,b=s+q*n;
      return `<div class="results">${metric('独立请求总输入量',fmt(a))}${metric('联合请求总输入量',fmt(b))}${metric('理论输入量减少',fmt((1-b/a)*100,1)+'%')}</div>`
        +bar('独立请求',a,a,fmt(a)+' Token','var(--n)')
        +bar('联合请求',b,a,fmt(b)+' Token','var(--o)');
    },
    4(r){
      const d=val(r,'daily'),i=val(r,'in'),o=val(r,'out'),j=val(r,'jev'),li=val(r,'llmin'),lo=val(r,'llmout'),fx=val(r,'fx'),e=val(r,'esc')/100;
      const a=(i*li+o*lo)*d*30/1e6,b=i*j*d*30/1e6,c=b+a*e,m=Math.max(a,b,c,.001);
      return `<div class="results">${metric('全部使用 LLM / 月','$'+fmt(a,2))}${metric('全部使用 Jev / 月','$'+fmt(b,2))}${metric('Jev + LLM 混合 / 月','$'+fmt(c,2))}${metric('混合架构每月'+(a>=c?'节省':'增加')+'的 API 费用','$'+fmt(Math.abs(a-c),2),a<c)}</div>`
        +bar('全部使用 LLM',a,m,'¥'+fmt(a*fx),'var(--n)')
        +bar('全部使用 Jev',b,m,'¥'+fmt(b*fx),'var(--o)')
        +bar('混合架构',c,m,'¥'+fmt(c*fx),'var(--g)');
    },
    5(r){
      const f=val(r,'fixed'),a=val(r,'api'),v=val(r,'var'),n=a>v?f/(a-v):Infinity;
      return `<div class="results">${metric('理论盈亏平衡请求量 / 月',Number.isFinite(n)?fmt(Math.ceil(n)):'不存在')}${metric('约每日请求量',Number.isFinite(n)?fmt(n/30)+' 次':'—')}</div>`;
    },
    6(r){
      const f=val(r,'fast'),s=val(r,'slow'),p=val(r,'rate');
      return `<div class="stack"><div style="width:${100-p}%;background:var(--n)"></div><div style="width:${p}%;background:var(--o)"></div></div>`
        +`<div class="barlabel"><span>快速路径 ${100-p}%</span><span>慢路径 ${p}%</span></div>`
        +`<div class="results">${metric('平均延迟',fmt(f+p/100*s)+' ms')}${metric('P95 延迟',fmt(f+(p>5?s:0))+' ms',p>5)}${metric('P50 延迟',fmt(f+(p>50?s:0))+' ms')}${metric('P99 延迟',fmt(f+(p>1?s:0))+' ms')}</div>`;
    },
  };

  $$q('.lab[data-lab]').forEach(r=>{
    const inputs=$$q('[data-key]',r);
    function update(){
      inputs.forEach(x=>{
        const out=$q(`output[data-for="${x.dataset.key}"]`,r);
        if(out) out.textContent=fmt(Number(x.value))+(x.dataset.unit||'');
      });
      $q('.lab-results',r).innerHTML=renderers[r.dataset.lab](r);
    }
    inputs.forEach(x=>{x.addEventListener('input',update);x.addEventListener('change',update)});
    $q('.reset',r).addEventListener('click',()=>{inputs.forEach(x=>x.value=x.dataset.initial);update()});
    update();
  });

  // Quiz
  const load=(k,def)=>{try{return JSON.parse(localStorage.getItem(k))??def}catch{return def}};
  const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}};
  const qs=$$q('#quiz .quiz-check'), qkey='jev-handbook-ch03-quiz-v1';
  const saved=load(qkey,[]);
  if(Array.isArray(saved)) qs.forEach((c,i)=>{c.checked=saved.includes(i)});
  function quizUpdate(){
    const done=qs.flatMap((c,i)=>c.checked?[i]:[]);
    put('quiz-count', done.length+'/'+qs.length);
    const prog=$('quiz-progress');
    if(prog) prog.value=done.length;
    const ok=save(qkey,done);
    put('quiz-storage', ok?'自测进度已在当前浏览器本地保存。':'当前浏览器未允许本地存储；进度仅在本次页面会话中有效。');
  }
  qs.forEach(c=>c.addEventListener('change',quizUpdate));
  $('quiz-reset').addEventListener('click',()=>{
    qs.forEach(c=>c.checked=false);
    $$q('#quiz details').forEach(dt=>dt.open=false);
    quizUpdate();
  });
  quizUpdate();
})();
"""


def build_labs():
    def ctl(num, k, label, typ, initial, lo=None, hi=None, step=None, unit="", options=None, full=False):
        cid = f"control-{num}-{k}"
        attrs = f'id="{cid}" data-key="{k}" data-initial="{initial}" data-unit="{E(unit)}"'
        out = f'<output data-for="{k}" for="{cid}"></output>' if typ == "range" else ""
        if typ == "select":
            inp = f"<select {attrs}>" + "".join(
                f'<option value="{v}" {"selected" if str(v) == str(initial) else ""}>{E(t)}</option>'
                for v, t in options
            ) + "</select>"
        else:
            mx = f' max="{hi}"' if hi is not None else ""
            inp = f'<input type="{typ}" {attrs} value="{initial}" min="{lo}"{mx} step="{step}">'
        return f'<div class="control{" full" if full else ""}"><label for="{cid}"><span>{E(label)}</span>{out}</label>{inp}</div>'

    def lab(num, title, controls, note, intro=""):
        h = (
            f'<section class="lab" id="lab-{num}" data-lab="{num}">'
            f'<div class="lab-head"><span class="lab-kicker">INTERACTIVE LAB · 3-0{num}</span>'
            f'<button class="reset" type="button">恢复默认</button></div>'
            f'<h4>实验 3-{num}：{E(title)}</h4>'
            + (f'<p class="hint" style="margin-top:0">{E(intro)}</p>' if intro else "")
            + f'<div class="controls">{"".join(controls)}</div>'
            + '<div class="lab-results" aria-live="polite"></div>'
            + f'<p class="hint">{E(note)}</p></section>'
        )
        m = f"> **交互式实验 3-{num}：{title}**  \n> {note}  \n> 👉 [在离线交互版 HTML 中运行实验 3-{num}](jev-chapter03.html#lab-{num})"
        return h, m

    return {
        1: lab(1, "模型权重与理论读取时间", [
            ctl(1, "p", "模型参数量", "select", 9, options=[(0.1443, "144M"), (0.8, "0.8B"), (4, "4B"), (9, "9B"), (26, "26B")]),
            ctl(1, "bits", "权重精度", "select", 16, options=[(16, "16-bit"), (8, "8-bit"), (4, "4-bit")]),
            ctl(1, "bw", "假设有效内存带宽", "range", 200, 50, 2000, 50, " GB/s", full=True),
        ], "这是理想化的全部权重读取估算，不是模型请求延迟预测。实际 MoE 可能仅访问部分专家，硬件缓存及批处理也会改变数据读取量。"),
        2: lab(2, "自动执行阈值模拟器", [
            ctl(2, "tau", "自动决策最低置信度", "range", 90, 50, 100, 1, "%", full=True),
        ], "这是阈值策略教学实验。实际企业必须使用独立验证集确定阈值，并在测试集上重新评估风险。", "1000 条假设业务请求，置信度与实际正确率按六组分布。"),
        3: lab(3, "共享上下文与联合问题计算", [
            ctl(3, "state", "共享业务状态 Token 数", "range", 1000, 100, 5000, 100, full=True),
            ctl(3, "q", "单个问题 Token 数", "range", 100, 20, 500, 20, full=True),
            ctl(3, "n", "决策问题数量", "range", 10, 1, 30, 1, full=True),
        ], "仅计算输入长度，不是实际 FLOPs 或延迟加速比。注意力计算复杂度、模板开销、前缀缓存以及问题干扰都会影响真实收益。"),
        4: lab(4, "企业决策成本模拟器", [
            ctl(4, "daily", "每日决策请求量", "range", 100000, 1000, 1000000, 1000, full=True),
            ctl(4, "in", "每次输入 Token 数", "range", 1000, 100, 10000, 100, full=True),
            ctl(4, "out", "LLM 每次输出 Token 数", "range", 100, 1, 1000, 1, full=True),
            ctl(4, "jev", "Jev 输入单价（$/百万）", "number", 0.042, 0, None, 0.001),
            ctl(4, "llmin", "LLM 输入单价（$/百万）", "number", 0.2, 0, None, 0.001),
            ctl(4, "llmout", "LLM 输出单价（$/百万）", "number", 0.8, 0, None, 0.001),
            ctl(4, "fx", "美元折算人民币（假设）", "number", 7.2, 0, None, 0.01),
            ctl(4, "esc", "升级到 LLM 的请求比例", "range", 20, 0, 100, 1, "%", full=True),
        ], "不包含人工审核、模型错误、开发、运维与业务执行成本。假设升级请求使用与直接 LLM 方案相同的输入输出长度，实际升级请求可能更长。", "每月按 30 天计算。初始 Jev 单价取原章公开报价，其余单价与汇率是假设值。"),
        5: lab(5, "API 与私有化部署盈亏平衡", [
            ctl(5, "fixed", "私有化每月固定费用（美元）", "number", 500, 0, None, 1, full=True),
            ctl(5, "api", "API 单次决策成本（美元）", "number", 0.000042, 0, None, 0.000001),
            ctl(5, "var", "自建单次可变成本（美元）", "number", 0.00001, 0, None, 0.000001),
        ], "500 美元固定成本和自建可变成本均为教学假设，不是实际 GPU 租赁报价。假设服务容量充足，且两种方案业务质量相同。"),
        6: lab(6, "混合决策长尾延迟模拟器", [
            ctl(6, "fast", "快速决策耗时", "range", 50, 10, 300, 10, " ms", full=True),
            ctl(6, "slow", "深度思考追加耗时", "range", 5000, 500, 20000, 500, " ms", full=True),
            ctl(6, "rate", "升级至慢路径比例", "range", 10, 0, 100, 1, "%", full=True),
        ], "简化为两个固定延迟点的概率模型，不计网络、并发和排队。实际延迟分布会更加复杂。"),
    }


def fig_html(key):
    m = MANIFEST[key]
    svg_text = (SVG_DIR / m["file"]).read_text(encoding="utf-8")
    b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    cap_desc = f'<span class="cap-desc">{E(m["caption"])}</span>' if m["caption"] else ""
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


def build_all():
    raw_full = (SRC / "chapter03.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    raw = raw_full[raw_full.index("## 本章导读"):]

    html_blocks = {}
    md_blocks = {}

    def register(h, m):
        key = f"FLVBLOCK{len(html_blocks):03d}END"
        html_blocks[key] = h
        md_blocks[key] = m
        return key

    # Figures (28 numbered + 7 extras = 35)
    for k, m in MANIFEST.items():
        tok = "{{" + k.upper() + "}}"
        if tok in raw:
            md_fig = f'![{m["fig_num"]}：{m["title"]}](svg/{m["file"]})\n\n*{m["fig_num"]}：{m["title"]}——{m["caption"]}*'
            raw = raw.replace(tok, register(fig_html(k), md_fig))

    # Labs
    labs = build_labs()
    for i, (lh, lm) in labs.items():
        raw = raw.replace(f"{{{{LAB{i}}}}}", register(lh, lm))

    # Quiz
    quiz_rows = "".join(
        f'<div class="quiz-row">'
        f'<label><input type="checkbox" class="quiz-check" id="quiz-{i}"><span>{i}. {E(item["question"])}</span></label>'
        f'<details><summary>查看答案 / 收起答案</summary><p>{E(item["answer"])}</p></details>'
        f'</div>'
        for i, item in enumerate(QUIZ, 1)
    )
    quiz_h = (
        '<section class="quiz" id="quiz">'
        '<div class="quiz-head"><strong>第三章 · 14 道知识自测</strong><b id="quiz-count">0/14</b></div>'
        '<div class="progress"><progress id="quiz-progress" max="14" value="0" aria-label="自测完成数"></progress></div>'
        f'{quiz_rows}'
        '<div class="quiz-foot"><span class="hint" id="quiz-storage">自测进度</span>'
        '<button type="button" id="quiz-reset">重置学习进度</button></div>'
        '</section>'
    )
    quiz_md = "*交互自测版见 [jev-chapter03.html#quiz](jev-chapter03.html#quiz)。以下为全部 14 道自测题与参考答案：*\n\n" + "\n\n".join(
        f'{i}. **{item["question"]}**  \n   参考答案：{item["answer"]}' for i, item in enumerate(QUIZ, 1)
    )
    raw = raw.replace("{{QUIZ}}", register(quiz_h, quiz_md))

    # Chapters list
    chapters = ["发展历史与技术定位", "底层架构与训练机制", "参数规模、性能评测与模型选型", "行业应用与商业价值", "开源生态与真实项目拆解", "Agent Harness 工程实践"]
    ch_h = '<div class="chapter-list">' + "".join(
        f'<div class="{"done" if i < 3 else ""}"><b>{"✓" if i < 3 else f"0{i+1}"}</b><span>{E(t)}</span></div>'
        for i, t in enumerate(chapters)
    ) + "</div>"
    ch_md = "\n".join(f"- `0{i+1}` {t}（{'已完成' if i < 3 else '待研究'}）" for i, t in enumerate(chapters))
    raw = raw.replace("{{CHAPTERS}}", register(ch_h, ch_md))

    # Lab files
    lf_h = (
        '<div class="filelinks">'
        '<a href="labs/benchmark.py" download>实验源码 benchmark.py</a>'
        '<a href="labs/results.json" download>原章报告数据 results.json</a>'
        '<a href="labs/rerun-results.json" download>复跑记录 rerun-results.json</a>'
        '</div>'
        '<p class="packnote">工程交付说明：原始实验源码与数据资产保存在 <code>labs/</code>、<code>model-registry/</code> 与 <code>research/</code> 目录下，原文报告数值完整保留。</p>'
    )
    lf_md = "> 实验资产：[labs/benchmark.py](labs/benchmark.py) · [labs/results.json](labs/results.json) · [labs/rerun-results.json](labs/rerun-results.json)"
    raw = raw.replace("{{LABFILES}}", register(lf_h, lf_md))

    assert "{{" not in raw, "Unreplaced token in ch03"

    # Build standalone Markdown
    md_out = (
        "> **风柳骑士 · Knowledge Visualization（知识可视化）**  \n"
        "> 系列：**AI 决策模型深度研究（JEV / GEV · 第 03 / 06 章）**｜研究基准日期：2026 年 11 月 30 日  \n"
        "> 交互阅读版：[打开离线交互 HTML（含 6 组实时模拟实验与 14 题自测）](jev-chapter03.html)\n\n"
        "# 第三章：决策模型的参数规模、性能评测与工程选型\n\n"
    ) + raw
    for k, v in md_blocks.items():
        md_out = md_out.replace(k, v)
    assert "FLVBLOCK" not in md_out
    (ROOT / "jev-chapter03.md").write_text(md_out, encoding="utf-8")

    # Convert to HTML5 + native MathML via Pandoc
    raw_html_src = re.sub(r"\[(R3-\d\d)\](?!\()", lambda m: f'<a class="ref" href="#ref-{m[1]}">[{m[1]}]</a>', raw)
    fragment = subprocess.run(
        ["pandoc", "-f", "markdown+tex_math_dollars+raw_html", "-t", "html5", "--mathml", "--no-highlight"],
        input=raw_html_src, text=True, capture_output=True, check=True,
    ).stdout

    for k, v in html_blocks.items():
        fragment = fragment.replace(f"<p>{k}</p>", v).replace(k, v)
    assert "FLVBLOCK" not in fragment

    soup = BeautifulSoup(fragment, "html.parser")

    # Reference table row anchors
    for tr in soup.select("tr"):
        td = tr.find("td")
        if td and re.fullmatch(r"R3-\d\d", td.get_text(strip=True)):
            tr["id"] = "ref-" + td.get_text(strip=True)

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
            if m:
                hid = "sec-" + m.group(1).replace(".", "-")
                code_lbl, short_lbl = m.group(1), m.group(2)
            elif "导读" in txt:
                hid = "sec-intro"
                code_lbl, short_lbl = "导读", txt
            elif "附录" in txt:
                hid = "sec-appendix"
                code_lbl, short_lbl = "附录", txt
            elif "第四章" in txt or "进入" in txt:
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
            if cl_c in ("json", "python", "bash", "text", "yaml"):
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

    for link in soup.select('a[href^="https://"]'):
        link["target"] = "_blank"
        link["rel"] = "noopener noreferrer"

    ch_steps = "".join(
        f'<div class="chapter-step{" current" if ch["num"] == "03" else ""}">'
        f'<span>{E(ch["num"])}</span>{E(ch["label"])}</div>'
        for ch in PROFILE.get("chapters", [])
    )
    chapter_bar = (
        '<section class="chapter-bar">'
        '<div class="kicker">CHAPTER 03 / 06　　研究基准日期：2026 年 11 月 30 日</div>'
        f'<div class="chapter-steps">{ch_steps}</div>'
        '</section>'
    )

    hero_html = (
        '<div class="hero">'
        f'<div class="series">{E(PROFILE["series_name"])} · {E(PROFILE["series_code"])} · CHAPTER 03 / 06</div>'
        '<h1>第三章：决策模型的参数规模、性能评测与工程选型</h1>'
        '<p class="sub">从模型资产清单、计算瓶颈、公开评测、概率校准、部署量化到 TCO 经济建模</p>'
        '<p class="term"><b>核心术语速览</b>Model Registry（模型注册表）· Roofline（屋顶线瓶颈）· Risk-Coverage（风险覆盖曲线）· ECE（期望校准误差）· P95 Tail Latency（长尾延迟）· TCO（总拥有成本）</p>'
        '</div>'
    )

    quick_links = "".join([
        '<a href="#lab-1">实验 3-1</a>',
        '<a href="#lab-2">实验 3-2</a>',
        '<a href="#lab-3">实验 3-3</a>',
        '<a href="#lab-4">实验 3-4</a>',
        '<a href="#lab-5">实验 3-5</a>',
        '<a href="#lab-6">实验 3-6</a>',
        '<a href="#sec-3-11">研究债务</a>',
        '<a href="#quiz">自测 14 题</a>',
    ])

    article_html = f"<style>{EXTRA_CSS}</style>\n{hero_html}\n{chapter_bar}\n{soup}"
    shell = SHELL_PATH.read_text(encoding="utf-8")
    out_html = (
        shell
        .replace("{{PAGE_TITLE}}", "AI 决策模型深度研究 · 第三章：决策模型的参数规模、性能评测与工程选型")
        .replace("{{JUMP_HREF}}", "#quiz")
        .replace("{{JUMP_LABEL}}", "自测与实验")
        .replace("{{NAV_LINKS}}", "\n      ".join(nav_items))
        .replace("{{QUICK_LINKS}}", quick_links)
        .replace("{{ARTICLE_HTML}}", article_html)
        .replace("{{VOLUME_LABEL}}", f'{PROFILE["series_name"]} · 第三章（03 / 06）')
        .replace("{{CUSTOM_JS}}", CUSTOM_JS)
    )

    (ROOT / "jev-chapter03.html").write_text(out_html, encoding="utf-8")
    (ROOT / "index.html").write_text(out_html, encoding="utf-8")
    print(f"Built jev-chapter03.html & index.html ({len(out_html):,} chars, {len(nav_items)} TOC links)")
    print(f"Built jev-chapter03.md ({len(md_out):,} chars)")


if __name__ == "__main__":
    build_all()
