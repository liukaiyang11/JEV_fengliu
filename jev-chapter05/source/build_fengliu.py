#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble 风柳骑士 · Knowledge Visualization offline HTML and complete Markdown for JEV Chapter 05."""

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

EXTRA_CSS = """
.experiment{border:1px solid var(--line);border-top:5px solid var(--o);padding:24px 26px;font-size:15.5px;line-height:1.68;margin:26px 0 36px;background:var(--wash)}
.experiment h4{margin:0 0 12px;font-size:20px;color:var(--n)}
.experiment label{display:block;margin:8px 0}
.experiment input[type=search],.experiment input[type=text],.experiment input:not([type]),.experiment select{width:100%;padding:8px 10px;background:var(--p);border:1px solid var(--line);margin-top:4px;font-size:15px}
.experiment input[type=checkbox]{width:17px;height:17px;accent-color:var(--o);vertical-align:middle;margin-right:6px}
.experiment .controls{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px 16px;margin:10px 0}
.experiment button{background:var(--n);color:var(--p);padding:8px 14px;min-height:38px;font-size:14.5px;margin-top:8px;border-radius:3px}
.experiment button:hover{background:var(--o)}
.experiment .result{background:var(--p);border:1px solid var(--line);border-left:4px solid var(--o);padding:14px 16px;margin:14px 0;font-size:15px;line-height:1.75}
.experiment .result mark{background:var(--o);color:var(--p);padding:1px 5px;border-radius:2px}
.experiment .result pre{background:var(--n);color:var(--p);padding:12px 14px;overflow:auto;font:13.5px/1.6 ui-monospace,"SF Mono",Menlo,monospace;border-radius:3px;margin:10px 0 0}
.experiment .bar{height:10px;background:var(--line);border-radius:2px;overflow:hidden;margin:6px 0 10px}
.experiment .bar i{display:block;height:100%;background:var(--o);transition:width .18s}
.experiment .note{font-size:13.5px;color:var(--g);margin:10px 0 0}
.quizitem{border-bottom:1px solid var(--line);padding:10px 0}
.quizitem:last-of-type{border-bottom:0}
.quizitem details{margin:6px 0 0 24px}
.quizitem summary{font-size:14px;color:var(--o);font-weight:600}
.quizitem details p{background:var(--p);border-left:3px solid var(--o);padding:8px 12px;margin:6px 0 0;font-size:14.5px}
#rows p{margin:6px 0;padding:6px 0;border-bottom:1px solid var(--line);font-size:15px}
#rows small{color:var(--g);margin-left:8px}
#refs p{margin:6px 0;font-size:15px}
.cap-title{font-weight:700;color:var(--n)}
nav a span{width:36px}
"""

CUSTOM_JS = r"""
// Chapter 05: 5 Interactive Experiments + 23-Item Project Registry + 17-Question Quiz + 25 References
(()=>{
  const store={get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch{}}};
  const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const opt=(values,selected)=>values.map(v=>`<option ${String(v)===String(selected)?'selected':''}>${esc(v)}</option>`).join('');
  const select=(id,label,values,selected)=>`<label>${label}<select id="${id}">${opt(values,selected)}</select></label>`;
  const check=(id,label,yes=false)=>`<label><input type="checkbox" id="${id}" ${yes?'checked':''}> ${label}</label>`;
  const range=(id,label,min,max,step,value)=>`<label>${label} <output id="${id}o">${value}</output><input id="${id}" type="range" min="${min}" max="${max}" step="${step}" value="${value}"></label>`;
  const watch=(id,fn)=>{$(id).addEventListener('input',fn);$(id).addEventListener('change',fn)};
  const exp=(id,title,html)=>{$(id).innerHTML=`<h4>${title}</h4>${html}<div class="result" id="${id}result" aria-live="polite"></div><p class="note">教学模拟，不调用真实模型或执行外部业务操作。</p>`};
  async function copyText(t){try{await navigator.clipboard.writeText(t)}catch{const x=document.createElement('textarea');x.value=t;document.body.append(x);x.select();document.execCommand('copy');x.remove()}}

  // 5-1 Locate
  const txt='客户表示课程价格偏高，希望下周再次联系，并要求不要在工作时间拨打电话。', spans=['课程价格偏高','希望下周再次联系','不要在工作时间拨打电话'];
  exp('locate','实验 5-1 · Locate 证据区间',select('span','选择证据',spans,spans[1])+'<button type="button" id="copyspan">复制 JSON</button>');
  let spanData;
  function locate(){
    const t=$('span').value, s=txt.indexOf(t), e=s+t.length;
    spanData={start:s,end:e,text:t,offset_unit:'UTF-16'};
    $('locateresult').innerHTML=esc(txt.slice(0,s))+'<mark>'+esc(t)+'</mark>'+esc(txt.slice(e))+`<pre>${esc(JSON.stringify(spanData,null,2))}</pre>`;
  }
  watch('span',locate); $('copyspan').onclick=()=>copyText(JSON.stringify(spanData,null,2)); locate();

  // 5-2 Memory Budget
  exp('memory','实验 5-2 · 本地资源预算','<div class="controls">'+select('params','参数量（B）',[.1443,.8,2,9],2)+select('bits','精度（bit）',[32,16,8,4],16)+select('ram','设备内存（GB）',[8,16,24,32],16)+'</div>'+range('os','系统预留 GB',2,12,.5,5)+range('extra','运行额外 GB',.5,12,.5,2));
  function memory(){
    const w=+$('params').value*+$('bits').value/8, t=w+ +$('os').value+ +$('extra').value, r=+$('ram').value;
    for(const k of ['os','extra']) $(k+'o').value=$(k).value;
    $('memoryresult').innerHTML=`权重 ${w.toFixed(2)} GB · 总预算 ${t.toFixed(2)} GB<div class="bar"><i style="width:${Math.min(100,t/r*100)}%"></i></div>${t>=r?'资源预算达到或超过设备内存':`估算剩余 ${(r-t).toFixed(2)} GB`}`;
  }
  ['params','bits','ram','os','extra'].forEach(k=>watch(k,memory)); memory();

  // 5-3 Capability Router
  const models=[['Julia 1',true,false,false],['Strands Decider',true,false,false],['TypeSafe Jev API',false,false,false],['Perplexity Decider v1.3 API',false,true,true],['Cloudflare Clef API',false,true,false]];
  exp('capability','实验 5-3 · Capability Router',select('type','所需能力',['choice','score','noul','locate'],'choice')+check('offline','完全本地运行')+check('vision','视觉输入'));
  function capability(){
    $('capabilityresult').innerHTML=models.map(([n,l,v,loc])=>`${($('type').value!=='locate'||loc)&&(!$('offline').checked||l)&&(!$('vision').checked||v)?'✓':'—'} ${n}`).join('<br>');
  }
  ['type','offline','vision'].forEach(k=>watch(k,capability)); capability();

  // 5-4 Project Ranking
  const scores=[['Strands Decider',5,4,5,5],['Julia 1',4,5,4,4],['DeepSeek Harness',5,4,5,5],['AnyJev',5,3,4,5],['Jev RAG',4,4,4,4],['JevBench',4,4,4,5],['AutoTrust GEV',5,1,3,4],['Perplexity Decider API',3,4,4,4],['n8n Jev Node',3,4,4,3]];
  const weights={'工程开发':[.3,.15,.25,.3],'本地运行':[.15,.5,.2,.15],'业务集成':[.15,.15,.4,.3]};
  exp('ranking','实验 5-4 · 开源项目选型',select('goal','研究目标',Object.keys(weights),'工程开发'));
  function ranking(){
    $('rankingresult').innerHTML=scores.map(([n,...s])=>[n,s.reduce((a,v,i)=>a+20*v*weights[$('goal').value][i],0)]).sort((a,b)=>b[1]-a[1]).map(([n,s],i)=>`${i+1}. ${n} · ${s.toFixed(1)}<div class="bar"><i style="width:${s}%"></i></div>`).join('');
  }
  watch('goal',ranking); ranking();

  // 5-5 Decision Policy
  exp('policy','实验 5-5 · Decision Policy',range('conf','最高预测概率 %',50,100,1,94)+check('schema','通过协议校验',true)+check('auth','具备业务权限',true)+check('cal','已通过当前任务校准')+check('risk','高风险操作'));
  function policy(){
    const p=+$('conf').value; $('confo').value=p;
    $('policyresult').textContent=!$('schema').checked?'拒绝异常结果':!$('auth').checked?'拒绝：无业务权限':$('risk').checked?'高风险人工审核':!$('cal').checked?'人工复核：未完成校准':p>=90&&2*p-100>=30?'允许进入下一步业务校验':'升级判断或人工复核';
  }
  ['conf','schema','auth','cal','risk'].forEach(k=>watch(k,policy)); policy();

  // 23-Item Project Registry
  const repos=[['Strands Decider','模型 / 服务','P0','https://github.com/strands-labs/strands-decider'],['Julia 1','轻量模型','P0','https://huggingface.co/SupersonicLabs/Julia-1'],['Julia 1 ONNX','推理','P1','https://huggingface.co/SupersonicLabs/Julia-1-ONNX'],['AutoTrust JEV-9B','模型','P0','https://huggingface.co/autotrust/JEV-9B'],['GEV-26B-Decide','模型','P1','https://huggingface.co/autotrust/GEV-26B-Decide'],['Perplexity Decider v1.3','模型 / 服务','P0','https://huggingface.co/perplexity-ai/pplx-decider-v1.3'],['Perplexity Flash v1.3','模型 / 服务','P1','https://huggingface.co/perplexity-ai/pplx-decider-flash-v1.3'],['Cloudflare Clef','模型 / 服务','P1','https://developers.cloudflare.com/workers-ai/models/clef/'],['Cloudflare Clef-omni','模型 / 服务','P2','https://developers.cloudflare.com/workers-ai/models/clef-omni/'],['TypeSafe API','协议','P0','https://docs.typesafe.ai/api/system-one'],['Transformers JEV','推理','P0','https://huggingface.co/docs/transformers/main/model_doc/jev'],['AnyJev','模型','P0','https://github.com/nokia-applied-research/AnyJev'],['Jev RAG','应用','P0','https://github.com/aifabrice/jev-rag'],['Jev Classification n8n','应用','P1','https://github.com/khmuhtadin/n8n-nodes-jev-classification'],['Strands Agent Example','应用','P0','https://github.com/strands-labs/strands-decider/tree/main/examples/strands'],['LangChain4j','协议','P1','https://github.com/langchain4j/langchain4j'],['JevBench','评测','P0','https://github.com/Leanmcp/jevbench'],['Typed Decisions','评测','P0','https://huggingface.co/datasets/LocalLLaMA/typed-decisions'],['Decision Model Testing','评测','P1','https://github.com/dorkitude/decision-model-testing'],['Decision Models Experiments','评测','P1','https://github.com/baobab-tech/decision-models-experiments'],['DeepSeek Harness','Harness','P0','https://github.com/deepseek-ai/deepseek-harness'],['DSH Extension Cookbook','Harness','P0','https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/cookbook/extension-cookbook.md'],['Awesome Decision Models','导航','P1','https://github.com/AnotiaWang/awesome-decision-models']];
  $('registry').innerHTML='<h4>项目资源索引 · 23 项</h4><input id="query" placeholder="搜索项目、类别或链接" aria-label="搜索项目"><div class="controls">'+select('category','类别',['全部',...new Set(repos.map(r=>r[1]))],'全部')+select('priority','优先级',['全部','P0','P1','P2'],'全部')+'</div><button type="button" id="csv">复制 CSV</button><p class="note" id="count"></p><div id="rows"></div><p class="note">链接来自原章，未重新逐条联网验证。</p>';
  let filtered;
  function registry(){
    filtered=repos.filter(r=>r.join(' ').toLowerCase().includes($('query').value.toLowerCase())&&($('category').value==='全部'||r[1]===$('category').value)&&($('priority').value==='全部'||r[2]===$('priority').value));
    $('count').textContent=`显示 ${filtered.length} / 23 项`;
    $('rows').innerHTML=filtered.map(r=>`<p><a href="${r[3]}" target="_blank" rel="noopener noreferrer">${esc(r[0])}</a> <small>${r[1]} · ${r[2]}</small></p>`).join('');
  }
  ['query','category','priority'].forEach(k=>watch(k,registry));
  $('csv').onclick=()=>copyText(['项目,类型,优先级,地址',...filtered.map(r=>r.join(','))].join('\n'));
  registry();

  // 17-Question Quiz
  const quiz=[['开放权重是否意味着完整开源？','不一定，训练代码、训练数据、流程和商业许可需要分别确认。'],['为什么 Decision API 不应完全照搬 Chat API？','决策任务有明确状态、问题、候选空间与概率结果。'],['AutoTrust GEV 是 TypeSafe Jev 官方开源版本吗？','不是，属于独立研发。'],['为什么优先研究 Strands Decider？','模型、推理、服务、训练、评测及本地运行路径。'],['为什么 Julia 1 不能仅凭 config.json 判断 AutoModel 兼容？','原生运行时和自动加载兼容性需要分别核实。'],['Locate 与 Noul 的区别？','Noul 判断真假；Locate 定位原文片段。'],['为什么记录 offset_unit？','不同语言的字符索引单位不同，尤其 Emoji。'],['AnyJev 对第三章有什么帮助？','提供免训练与受约束决策对照入口。'],['Jev RAG 为什么不一定需要向量库？','SQLite FTS5 与 BM25 召回后进行语义评价，具体质量仍需验证。'],['为什么需要 Capability Registry？','模型的类型、模态与限制不同。'],['DSH 的 Service、Plugin、Bundle、Profile 是什么？','共享能力、代码模块、装配单位、启动配置组合。'],['ctx.decision 是官方已有服务吗？','不是，属于拟开发服务。'],['Decision Tool 与 Hook 区别？','Tool 由 Agent 主动调用，Hook 在支持的生命周期扩展点运行。'],['为什么高置信度不能绕过 Guard？','权限和强制规则必须独立保障。'],['为何优先 Adapter 而不是 Fork？','降低耦合及维护成本。'],['11 项测试代表真实模型已经验证吗？','没有，只验证离线协议与策略。'],['第六章重点开发什么？','协议、适配器、注册中心、策略、评测、DSH 插件与业务 MVP。']];
  let done=store.get('jev05quiz',[]);
  $('quiz').innerHTML='<h4>知识自测 · 17 题</h4><div id="quizprogress"></div>'+quiz.map(([q,a],i)=>`<div class="quizitem"><label><input type="checkbox" data-q="${i}" ${done.includes(i)?'checked':''}> ${i+1}. ${esc(q)}</label><details><summary>查看答案 / 收起答案</summary><p>${esc(a)}</p></details></div>`).join('')+'<button type="button" id="resetquiz">重置学习记录</button>';
  function quizprogress(){
    const t=`学习进度 ${done.length} / 17`;
    $('quizprogress').innerHTML=`<p class="note" style="margin:0 0 6px">${t}</p><div class="bar"><i style="width:${done.length/17*100}%"></i></div>`;
    store.set('jev05quiz',done);
  }
  all('[data-q]').forEach(x=>x.onchange=()=>{const i=+x.dataset.q;done=x.checked?[...new Set([...done,i])]:done.filter(v=>v!==i);quizprogress()});
  $('resetquiz').onclick=()=>{done=[];all('[data-q]').forEach(x=>x.checked=false);all('#quiz details').forEach(d=>d.open=false);quizprogress()};
  quizprogress();

  // 25 References
  const refs=[['Hugging Face Decision Models','https://huggingface.co/blog/decision'],['Transformers JEV',repos[10][3]],['TypeSafe System One',repos[9][3]],['AutoTrust GEV',repos[4][3]],['Perplexity Decider',repos[5][3]],['Perplexity Quickstart','https://docs.perplexity.ai/docs/decisions/quickstart'],['Strands',repos[0][3]],['Strands Architecture',repos[0][3]+'/blob/main/docs/architecture.md'],['Strands Inference',repos[0][3]+'/blob/main/docs/inference.md'],['Strands Evaluation',repos[0][3]+'/blob/main/evaluation/results.md'],['Julia',repos[1][3]],['Julia ONNX',repos[2][3]],['Clef',repos[7][3]],['Clef omni',repos[8][3]],['AnyJev',repos[11][3]],['Jev RAG',repos[12][3]],['n8n',repos[13][3]],['JevBench',repos[16][3]],['DSH',repos[20][3]],['DSH Architecture',repos[20][3]+'/blob/master/docs/architecture.md'],['DSH Service',repos[20][3]+'/blob/master/docs/user/develop/framework/service.md'],['DSH Tool',repos[20][3]+'/blob/master/docs/user/develop/basic/tool.md'],['DSH Cookbook',repos[21][3]],['DSH Publish',repos[20][3]+'/blob/master/docs/user/develop/basic/publish.md'],['Awesome Decision Models',repos[22][3]]];
  $('refs').innerHTML=refs.map(([n,u],i)=>`<p>R5-${String(i+1).padStart(2,'0')} · <a href="${u}" target="_blank" rel="noopener noreferrer">${esc(n)}</a></p>`).join('');
})();
"""


def fig_html(key):
    m = MANIFEST[key]
    svg_text = (SVG_DIR / m["file"]).read_text(encoding="utf-8")
    b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    return (
        f'<figure id="fig-{m["file"][:-4]}">'
        f'<button class="view" type="button" aria-label="放大查看 {E(m["fig_num"])} {E(m["title"])}">'
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{E(m["fig_num"])}：{E(m["title"])}">'
        f'</button>'
        f'<figcaption>'
        f'<span><span class="cap-title">{E(m["fig_num"])}　{E(m["title"])}</span></span>'
        f'<button class="zoom" type="button">放大查看 ↗</button>'
        f'</figcaption>'
        f'</figure>'
    )


def build_all():
    raw_md = (SRC / "chapter05.md").read_text(encoding="utf-8").replace("\r\n", "\n")

    html_blocks = {}
    md_blocks = {}

    def register(h, m):
        key = f"FLVBLOCK{len(html_blocks):03d}END"
        html_blocks[key] = h
        md_blocks[key] = m
        return key

    # Replace old <figure>...assets/figNN.svg...</figure>
    def repl_fig(match):
        num = int(match.group(1))
        k = f"fig{num:02d}"
        m = MANIFEST[k]
        return "\n\n" + register(fig_html(k), f'![{m["fig_num"]}：{m["title"]}](svg/{m["file"]})\n\n*{m["fig_num"]}：{m["title"]}*') + "\n\n"

    processed = re.sub(r'<figure>.*?assets/fig(\d+)\.svg.*?</figure>', repl_fig, raw_md, flags=re.S)

    # Build clean Markdown
    md_out = (
        "> **风柳骑士 · Knowledge Visualization（知识可视化）**  \n"
        "> 系列：**AI 决策模型深度研究（JEV / GEV · 第 05 / 06 章）**  \n"
        "> 交互阅读版：[打开离线交互 HTML（含 5 组交互实验、23 项项目索引与 17 题自测）](jev-chapter05.html)\n\n"
    ) + processed
    for k, v in md_blocks.items():
        md_out = md_out.replace(k, v)
    # Replace interactive div placeholders in Markdown with readable links
    md_exp_map = {
        '<div id="locate" class="experiment"></div>': "> **交互式实验 5-1：Locate 证据区间** 👉 [在离线 HTML 中运行](jev-chapter05.html#locate)",
        '<div id="memory" class="experiment"></div>': "> **交互式实验 5-2：本地资源预算** 👉 [在离线 HTML 中运行](jev-chapter05.html#memory)",
        '<div id="capability" class="experiment"></div>': "> **交互式实验 5-3：Capability Router** 👉 [在离线 HTML 中运行](jev-chapter05.html#capability)",
        '<div id="ranking" class="experiment"></div>': "> **交互式实验 5-4：开源项目选型** 👉 [在离线 HTML 中运行](jev-chapter05.html#ranking)",
        '<div id="policy" class="experiment"></div>': "> **交互式实验 5-5：Decision Policy** 👉 [在离线 HTML 中运行](jev-chapter05.html#policy)",
        '<div id="registry" class="experiment"></div>': "> **23 项开源项目资源索引** 👉 [在离线 HTML 中搜索与导出 CSV](jev-chapter05.html#registry)",
        '<div id="quiz" class="experiment"></div>': "> **第五章 17 道知识自测** 👉 [在离线 HTML 中交互作答](jev-chapter05.html#quiz)",
        '<div id="refs"></div>': "> **25 条核心参考资料（R5-01 ~ R5-25）** 👉 [在离线 HTML 中查看完整列表](jev-chapter05.html#refs)",
    }
    for old_div, md_rep in md_exp_map.items():
        md_out = md_out.replace(old_div, md_rep)
    assert "FLVBLOCK" not in md_out
    (ROOT / "jev-chapter05.md").write_text(md_out, encoding="utf-8")

    # Strip top H1 before Pandoc
    body_md = re.sub(r"^# [^\n]+\n\n", "", processed, count=1)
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
            m_app = re.match(r"^([A-E])\s+(.*)", txt)
            if m:
                hid = "sec-" + m.group(1).replace(".", "-")
                code_lbl, short_lbl = m.group(1), m.group(2)
            elif m_app:
                hid = "app-" + m_app.group(1).lower()
                code_lbl, short_lbl = f"附{m_app.group(1)}", m_app.group(2)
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
        wrap = soup.new_tag("div", attrs={"class": "tbl", "tabindex": "0", "role": "region", "aria-label": "数据表格，可横向滚动"})
        tbl.wrap(wrap)

    for pre in list(soup.find_all("pre")):
        if pre.find_parent(class_="code-dark"):
            continue
        code_el = pre.find("code")
        lang = "CODE"
        for cl in (pre.get("class") or []) + (code_el.get("class") or [] if code_el else []):
            cl_c = cl.replace("language-", "")
            if cl_c in ("json", "python", "bash", "text", "yaml", "typescript"):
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
        f'<div class="chapter-step{" current" if ch["num"] == "05" else ""}">'
        f'<span>{E(ch["num"])}</span>{E(ch["label"])}</div>'
        for ch in PROFILE.get("chapters", [])
    )
    chapter_bar = (
        '<section class="chapter-bar">'
        '<div class="kicker">CHAPTER 05 / 06　　开源生态与真实项目深度拆解</div>'
        f'<div class="chapter-steps">{ch_steps}</div>'
        '</section>'
    )

    hero_html = (
        '<div class="hero">'
        f'<div class="series">{E(PROFILE["series_name"])} · {E(PROFILE["series_code"])} · CHAPTER 05 / 06</div>'
        '<h1>第五章：开源生态与真实项目深度拆解</h1>'
        '<p class="sub">从模型、统一协议、推理框架到 DeepSeek Harness 插件化工程实践</p>'
        '<p class="term"><b>核心术语速览</b>Open Weights（开放权重）· Adapter Pattern（适配器模式）· Capability Registry（能力注册表）· Locate / Span（证据片段定位）· Cordis / Bundle（插件服务装配）</p>'
        '</div>'
    )

    quick_links = "".join([
        '<a href="#locate">Locate 实验</a>',
        '<a href="#memory">内存预算</a>',
        '<a href="#capability">能力路由</a>',
        '<a href="#ranking">项目选型</a>',
        '<a href="#policy">策略模拟</a>',
        '<a href="#registry">23 项项目库</a>',
        '<a href="#app-c">术语表</a>',
        '<a href="#quiz">自测 17 题</a>',
    ])

    article_html = f"<style>{EXTRA_CSS}</style>\n{hero_html}\n{chapter_bar}\n{soup}"
    shell = SHELL_PATH.read_text(encoding="utf-8")
    out_html = (
        shell
        .replace("{{PAGE_TITLE}}", "AI 决策模型深度研究 · 第五章：开源生态与真实项目深度拆解")
        .replace("{{JUMP_HREF}}", "#quiz")
        .replace("{{JUMP_LABEL}}", "自测与实验")
        .replace("{{NAV_LINKS}}", "\n      ".join(nav_items))
        .replace("{{QUICK_LINKS}}", quick_links)
        .replace("{{ARTICLE_HTML}}", article_html)
        .replace("{{VOLUME_LABEL}}", f'{PROFILE["series_name"]} · 第五章（05 / 06）')
        .replace("{{CUSTOM_JS}}", CUSTOM_JS)
    )

    (ROOT / "jev-chapter05.html").write_text(out_html, encoding="utf-8")
    (ROOT / "index.html").write_text(out_html, encoding="utf-8")
    (ROOT / "standalone.html").write_text(out_html, encoding="utf-8")
    print(f"Built jev-chapter05.html / index.html / standalone.html ({len(out_html):,} chars, {len(nav_items)} TOC links)")
    print(f"Built jev-chapter05.md ({len(md_out):,} chars)")


if __name__ == "__main__":
    build_all()
