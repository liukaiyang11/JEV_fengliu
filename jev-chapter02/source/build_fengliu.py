#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble 风柳骑士 · Knowledge Visualization offline HTML and complete Markdown for JEV Chapter 02."""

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

FIG_NAMES = [
    "生成式模型与类型化决策模型",
    "自然语言如何变成隐藏状态矩阵",
    "客户表达与候选动作之间的语义关联",
    "决策问题与隐藏状态读取位置",
    "决策请求的完整转换链路",
    "语言模型输出头与决策头的参数结构",
    "隐藏状态到候选动作概率的计算",
    "24 个决策槽位的分区结构",
    "固定类别与动态候选槽位",
    "LLM 与 JEV 推理时间轴",
    "三种决策推理实现路径",
    "多问题决策的三种计算策略",
    "类型化决策模型训练全链路",
    "通用决策数据集的组成设计",
    "教师模型与学生模型的知识蒸馏",
    "冻结主干网络与 LoRA 增量训练",
    "正确类别概率与交叉熵损失的关系",
    "相同分类损失，不同等级偏差",
    "可靠性图与置信度校准",
    "AutoTrust JEV-9B 双模式架构",
    "MoE 混合专家网络的基本机制",
    "多模态决策模型的通用架构",
    "两种注意力掩码对比",
    "Decision Head 与 Span Head 协同",
    "自适应快慢决策机制",
    "JEV 类决策模型完整技术全景图",
]

LABFIG_NAMES = {
    "01": ("2-27.svg", "图 2-27", "Lab 01 · 共享决策头实验架构"),
    "02": ("2-28.svg", "图 2-28", "Lab 02 · 动态候选项与蒸馏实验架构"),
}

LAB_TITLES = [
    ("输出头参数量计算器", "只比较输出头矩阵参数，不等于整模型推理加速比。"),
    ("Choice 的 Logits → Softmax", "只模拟数学计算。所有选项错误时仍可能出现高概率，须设置拒绝判断路径。"),
    ("LoRA 可训练参数量计算", "这里计算单个方形线性层，不代表整个模型训练显存比例。"),
    ("知识蒸馏与 KL 散度模拟", "教师概率固定；散度越小，分布越接近，但不代表教师一定正确。"),
    ("Temperature 如何改变概率分布？", "固定 Logits：[1.1, 3.2, 0.6, −0.4]。正温度缩放不改变最大概率选项。"),
    ("自适应决策与概率融合模拟器", "线性概率融合为教学设计，不是 GEV 官方算法复现。"),
    ("本地模型权重内存估算器", "仅为十进制权重理论值；还需操作系统、缓存、量化及框架内存。70% 为教学预警线。"),
]

QUIZ = [
    ("为什么预训练语言模型可以改造成决策模型？",
     "主干已具备语义表示能力，通过任务编码、专用决策头及训练目标将隐藏状态转换成候选概率。"),
    ("Decision Template 的主要作用是什么？",
     "将 State、Question、候选选项等转换为模型输入序列，并组织决策结果读取位置。"),
    ("4096 维隐藏状态、24 槽位线性决策头包含多少参数？",
     "4096 × 24 + 24 = 98,328 个参数（包含偏置）。"),
    ("为什么 JEV 的决策头很小，但模型整体仍然很大？",
     "语义理解主要由数十亿参数的预训练主干承担，决策头仅为读出组件。"),
    ("Noul 与 Sigmoid 之间是什么关系？",
     "二元 Softmax 的正类概率等于两 Logits 差值经过 Sigmoid 后的结果。"),
    ("一次 API 请求多个问题，就一定只需要一次前向传播吗？",
     "不一定。可能逐问题处理、批量处理或联合序列计算。"),
    ("为什么知识蒸馏需要保留教师的完整概率分布？",
     "分布包含候选项相对判断的信息，硬标签只保留被选类别。"),
    ("LoRA 为什么能够减少可训练参数？",
     "冻结原始权重，以低秩矩阵表示增量更新。"),
    ("KL 散度与 RPS 分别解决什么问题？",
     "KL 匹配概率分布，RPS 衡量有顺序的等级预测偏差。"),
    ("温度缩放是否会改变最大概率类别？",
     "正温度缩放不改变排序，但会改变概率分布集中程度。"),
    ("MoE 的激活参数量能否直接用于估算模型完整内存？",
     "不能，未被激活的专家权重仍可能需要驻留或管理。"),
    ("为什么自适应决策不能只依赖最高概率？",
     "模型可能过度自信，还须考虑候选差距、分布外任务、复杂度、风险与权限。"),
]

EXTRA_CSS = """
.lab-kicker{font:700 12.5px/1.4 Arial,"PingFang SC",sans-serif;letter-spacing:.1em;color:var(--o);margin-bottom:6px}
.control{margin:10px 0}
.control-line{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:4px}
.metric-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:14px 0}
.metric-grid .metric{background:var(--p);padding:14px 14px}
.metric-grid .metric span{display:block;font-size:13px;color:var(--g)}
.metric-grid .metric b{display:block;font-size:21px;font-family:Arial,"PingFang SC",sans-serif;color:var(--n);margin-top:4px}
.bar-row{display:grid;grid-template-columns:120px 1fr 58px;align-items:center;gap:10px;margin:8px 0;font-size:14.5px}
.bar-row .num{text-align:right;font-weight:700;font-family:Arial,sans-serif}
.track{height:10px;background:var(--line);border-radius:2px;overflow:hidden}
.track i{display:block;height:100%;background:var(--o);transition:width .18s}
.track i.secondary{background:var(--n)}
.lab-result-box{background:var(--n);color:var(--p);padding:14px 16px;margin:14px 0;border-left:5px solid var(--o);font-weight:650}
.result-card{border:1px solid var(--line);border-left:4px solid var(--o);background:var(--wash);padding:16px 18px;margin:22px 0}
.result-card p{margin:6px 0 10px;font-size:14px;color:var(--g)}
.quiz-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.quiz-foot{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:14px;flex-wrap:wrap}
.cap-title{font-weight:700;color:var(--n)}
nav a span{width:36px}
@media(max-width:640px){.bar-row{grid-template-columns:92px 1fr 52px;font-size:13.5px}}
"""

CUSTOM_JS = r"""
// Chapter 02: 7 Interactive Labs + 12-Question Quiz (strictly 4-color palette)
(()=>{
  const $q=(s,r=document)=>r.querySelector(s), $$q=(s,r=document)=>[...r.querySelectorAll(s)];
  const fmt=n=>Number(n).toLocaleString('en-US');
  const perc=p=>(p*100).toFixed(1)+'%';
  const softmax=(z,t=1)=>{const m=Math.max(...z),e=z.map(x=>Math.exp((x-m)/t)),s=e.reduce((a,b)=>a+b,0);return e.map(x=>x/s)};
  const argmax=z=>z.indexOf(Math.max(...z));

  function ctl(r,name,label,type,value,opts){
    const wrap=document.createElement('div');
    wrap.className='control';
    const id=r.id+'-'+name;
    if(type==='range'){
      const [min,max,step]=opts;
      wrap.innerHTML=`<div class="control-line"><label for="${id}">${label}</label><output for="${id}">${value}</output></div><input id="${id}" data-key="${name}" type="range" min="${min}" max="${max}" step="${step}" value="${value}">`;
    }else{
      wrap.innerHTML=`<div class="control-line"><label for="${id}">${label}</label><select id="${id}" data-key="${name}">${opts.map(x=>`<option value="${x[0]}" ${String(x[0])===String(value)?'selected':''}>${x[1]}</option>`).join('')}</select></div>`;
    }
    r.querySelector('.controls').append(wrap);
    return wrap.querySelector('input,select');
  }
  const metric=(label,value)=>`<div class="metric"><span>${label}</span><b>${value}</b></div>`;
  const metrics=(r,arr)=>{$q('.results',r).innerHTML='<div class="metric-grid">'+arr.map(a=>metric(...a)).join('')+'</div>'};
  const bars=(ps,names,secondary=false)=>ps.map((p,i)=>`<div class="bar-row"><span>${names[i]}</span><div class="track"><i class="${secondary?'secondary':''}" style="width:${Math.min(100,Math.max(0,p*100))}%"></i></div><span class="num">${perc(p)}</span></div>`).join('');

  function setup(n,defs,render){
    const r=$('lab-'+n), fields={};
    for(const d of defs) fields[d[0]]=ctl(r,...d);
    const update=()=>{
      const v={};
      Object.keys(fields).forEach(k=>{
        const f=fields[k]; v[k]=Number(f.value);
        const o=f.closest('.control').querySelector('output');
        if(o) o.value=f.value;
      });
      render(r,v);
    };
    Object.values(fields).forEach(f=>{f.addEventListener('input',update);f.addEventListener('change',update)});
    update();
    return {r,fields,update};
  }

  const actionNames=['继续介绍产品','创建跟进任务','转接人工','结束联系'];

  setup(1,[
    ['d','隐藏层维度 Hidden Size','select',4096,[[768,'768'],[2048,'2048'],[4096,'4096'],[5120,'5120']]],
    ['v','词表大小','range',150000,[32000,256000,1000]],
    ['k','决策槽位数','range',24,[2,256,1]],
  ],(r,v)=>{
    const lm=v.d*v.v, head=(v.d+1)*v.k;
    metrics(r,[
      ['LM Head 矩阵参数',fmt(lm)],
      ['Decision Head 参数',fmt(head)],
      ['输出头参数规模比',fmt(Math.round(lm/head))+'×'],
      ['决策头占比',(head/lm*100).toFixed(4)+'%'],
    ]);
  });

  const x=setup(2,actionNames.map((n,i)=>['z'+i,n,'range',[.8,2.6,.3,-.2][i],[-5,5,.1]]),(r,v)=>{
    const z=[v.z0,v.z1,v.z2,v.z3], p=softmax(z);
    $q('.results',r).innerHTML=bars(p,actionNames)+`<div class="lab-result-box">当前最大概率动作：${actionNames[argmax(z)]} · ${perc(Math.max(...p))}${z.every(val=>val===z[0])?'（并列）':''}</div>`;
  });
  $q('.reset',x.r).addEventListener('click',()=>{Object.values(x.fields).forEach(f=>f.value=0);x.update()});

  setup(3,[
    ['d','线性层输入、输出维度','select',4096,[[768,'768'],[2048,'2048'],[4096,'4096']]],
    ['r','LoRA Rank','range',16,[4,128,4]],
  ],(r,v)=>{
    const full=v.d**2, lora=2*v.d*v.r;
    metrics(r,[
      ['原矩阵参数',fmt(full)],
      ['LoRA 增量参数',fmt(lora)],
      ['可训练比例',(lora/full*100).toFixed(2)+'%'],
      ['原矩阵 / 增量',(full/lora).toFixed(1)+'×'],
    ]);
    $q('.results',r).insertAdjacentHTML('beforeend',`<div class="track" style="margin-top:12px"><i style="width:${lora/full*100}%"></i></div>`);
  });

  const teacher=[.05,.8,.1,.05];
  const d=setup(4,['A','B','C','D'].map((n,i)=>['z'+i,'学生 Logit · '+n,'range',[0,1,0,-.5][i],[-4,5,.001]]),(r,v)=>{
    const z=[v.z0,v.z1,v.z2,v.z3], p=softmax(z);
    const kl=teacher.reduce((s,q,i)=>s+q*Math.log(q/p[i]),0);
    $q('.results',r).innerHTML='<p class="hint" style="margin:6px 0">教师概率（深墨蓝）</p>'+bars(teacher,['A','B','C','D'],true)+'<p class="hint" style="margin:10px 0 6px">学生概率（焦橙色）</p>'+bars(p,['A','B','C','D'])+'<div class="metric-grid">'+metric('KL 散度',Math.max(0,kl).toFixed(6))+metric('教师动作','B')+'</div>';
  });
  $q('.reset',d.r).addEventListener('click',()=>{Object.values(d.fields).forEach((f,i)=>f.value=Math.log(teacher[i]));d.update()});

  setup(5,[['t','Temperature 温度','range',1,[.2,4,.05]]],(r,v)=>{
    const p=softmax([1.1,3.2,.6,-.4],v.t);
    $q('.results',r).innerHTML=bars(p,['动作 A','动作 B','动作 C','动作 D'])+'<div class="metric-grid">'+metric('最大概率动作','B')+metric('最大预测概率',perc(p[1]))+'</div><p class="hint">'+(v.t<1?'低温度：分布更集中。':v.t>1?'高温度：分布更平缓。':'温度 1：原始分布。')+'</p>';
  });

  setup(6,[['threshold','升级思考阈值','range',80,[40,99,1]],['weight','System 2 融合权重','range',70,[0,100,5]]],(r,v)=>{
    const f=[.1,.55,.3,.05], s=[.05,.85,.08,.02];
    const think=.55<v.threshold/100;
    const p=f.map((val,i)=>think?(1-v.weight/100)*val+v.weight/100*s[i]:val);
    $q('.results',r).innerHTML=`<div class="lab-result-box">${think?'触发升级：System 1 → System 2':'保持快速路径：仅 System 1'}</div>`+bars(p,['动作 A','动作 B','动作 C','动作 D']);
  });

  setup(7,[
    ['n','模型参数规模','select',9,[[.6,'0.6B'],[4,'4B'],[9,'9B'],[26,'26B'],[35,'35B']]],
    ['bits','权重精度','select',16,[[16,'16-bit'],[8,'8-bit'],[4,'4-bit']]],
    ['memory','Mac 统一内存','select',16,[[8,'8 GB'],[16,'16 GB'],[24,'24 GB'],[32,'32 GB']]],
  ],(r,v)=>{
    const size=v.n*v.bits/8, ratio=size/v.memory;
    metrics(r,[['理论权重大小',size.toFixed(2)+' GB'],['占标称内存',perc(ratio)]]);
    $q('.results',r).insertAdjacentHTML('beforeend',`<div class="track" style="margin-top:12px"><i class="${ratio>.7?'':'secondary'}" style="width:${Math.min(100,ratio*100)}%"></i></div><div class="lab-result-box">${ratio>=1?'理论权重已达到或超过内存':ratio>.7?'剩余运行空间非常有限':'理论上留有一定运行空间'}</div>`);
  });

  // Quiz
  const safeLoad=(k,def)=>{try{return JSON.parse(localStorage.getItem(k))??def}catch{return def}};
  const safeSave=(k,val)=>{try{localStorage.setItem(k,JSON.stringify(val));return true}catch{return false}};
  const qs=$$q('#quiz .quiz-check'), qkey='jev-handbook-ch02-quiz-v1';
  const saved=safeLoad(qkey,[]);
  if(Array.isArray(saved)) qs.forEach((c,i)=>{c.checked=saved.includes(i)});
  function updateQuiz(){
    const done=qs.flatMap((c,i)=>c.checked?[i]:[]);
    put('quiz-count', done.length+'/'+qs.length);
    const prog=$('quiz-progress');
    if(prog) prog.value=done.length;
    const ok=safeSave(qkey,done);
    put('quiz-storage', ok?'自测进度已在当前浏览器本地保存。':'当前浏览器未允许本地存储；进度仅在本次页面会话中有效。');
  }
  qs.forEach(c=>c.addEventListener('change',updateQuiz));
  $('quiz-reset').addEventListener('click',()=>{
    qs.forEach(c=>c.checked=false);
    $$q('#quiz details').forEach(dt=>dt.open=false);
    updateQuiz();
  });
  updateQuiz();
})();
"""


def fig_html(svg_file, fig_num, title):
    svg_text = (SVG_DIR / svg_file).read_text(encoding="utf-8")
    b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    return (
        f'<figure id="fig-{svg_file[:-4]}">'
        f'<button class="view" type="button" aria-label="放大查看 {E(fig_num)} {E(title)}">'
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{E(fig_num)}：{E(title)}">'
        f'</button>'
        f'<figcaption>'
        f'<span><span class="cap-title">{E(fig_num)}　{E(title)}</span></span>'
        f'<button class="zoom" type="button">放大查看 ↗</button>'
        f'</figcaption>'
        f'</figure>'
    )


def build_all():
    raw_md = (SRC / "chapter02.md").read_text(encoding="utf-8").replace("\r\n", "\n")

    html_blocks = {}
    md_blocks = {}

    def register(h, m):
        key = f"FLVBLOCK{len(html_blocks):03d}END"
        html_blocks[key] = h
        md_blocks[key] = m
        return key

    def repl_marker(match):
        typ, val = match.group(1), match.group(2)
        if typ == "FIG":
            idx = int(val)
            svg_file = f"2-{idx:02d}.svg"
            fig_num = f"图 2-{idx}"
            title = FIG_NAMES[idx - 1]
            return register(fig_html(svg_file, fig_num, title), f"![{fig_num}：{title}](svg/{svg_file})\n\n*{fig_num}：{title}*")
        if typ == "LABFIG":
            svg_file, fig_num, title = LABFIG_NAMES[val]
            return register(fig_html(svg_file, fig_num, title), f"![{fig_num}：{title}](svg/{svg_file})\n\n*{fig_num}：{title}*")
        if typ == "LAB":
            i = int(val)
            title, note = LAB_TITLES[i - 1]
            btn = (
                '<button type="button" class="reset">观察均匀概率分布</button>' if i == 2
                else '<button type="button" class="reset">让学生匹配教师概率</button>' if i == 4
                else ""
            )
            h = (
                f'<section class="lab" id="lab-{i}">'
                f'<div class="lab-kicker">INTERACTIVE LAB · 2-{i}</div>'
                f'<h4>实验 2-{i}：{E(title)}</h4>'
                f'<div class="controls"></div>'
                f'<div class="results" aria-live="polite"></div>'
                f'{btn}'
                f'<p class="hint">{E(note)}</p>'
                f'</section>'
            )
            m = f"> **交互式实验 2-{i}：{title}**  \n> {note}  \n> 👉 [在离线交互版 HTML 中运行实验 2-{i}](jev-chapter02.html#lab-{i})"
            return register(h, m)
        if typ == "CODE":
            code = (ROOT / "labs" / val).read_text(encoding="utf-8")
            h = (
                '<div class="code-dark">'
                f'<div class="code-head"><span>PYTHON · {E(val)}</span><button type="button" class="copy-btn">复制</button></div>'
                f'<pre><code>{E(code)}</code></pre>'
                '</div>'
            )
            return register(h, f"```python\n{code.rstrip()}\n```")
        raise ValueError(f"Unknown marker: {typ}")

    text2 = re.sub(r"^\[\[(FIG|LABFIG|LAB|CODE):([^\]]+)\]\]$", repl_marker, raw_md, flags=re.M)

    lab2_res = (SRC / "lab02-output.txt").read_text(encoding="utf-8").strip()
    res_h = (
        '<div class="result-card">'
        '<strong>本次实际执行结果 · Lab 02</strong>'
        '<p>合成数据教师函数拟合，不代表真实业务准确率。</p>'
        '<div class="code-dark" style="margin:8px 0 0">'
        '<div class="code-head"><span>OUTPUT</span><button type="button" class="copy-btn">复制</button></div>'
        f'<pre><code>{E(lab2_res)}</code></pre>'
        '</div></div>'
    )
    text2 = text2.replace("[[RESULTS]]", register(res_h, f"**本次实际执行结果（合成数据）**\n\n```text\n{lab2_res}\n```"))

    quiz_rows = "".join(
        f'<div class="quiz-row">'
        f'<label><input type="checkbox" class="quiz-check" id="quiz-{i}"><span>{i}. {E(q)}</span></label>'
        f'<details><summary>查看答案 / 收起答案</summary><p>{E(a)}</p></details>'
        f'</div>'
        for i, (q, a) in enumerate(QUIZ, 1)
    )
    quiz_h = (
        '<section class="quiz" id="quiz">'
        '<div class="quiz-head"><strong>第二章 · 12 道知识自测</strong><b id="quiz-count">0/12</b></div>'
        '<div class="progress"><progress id="quiz-progress" max="12" value="0" aria-label="自测完成数"></progress></div>'
        f'{quiz_rows}'
        '<div class="quiz-foot"><span class="hint" id="quiz-storage">自测进度</span>'
        '<button type="button" id="quiz-reset">重置学习进度</button></div>'
        '</section>'
    )
    quiz_md = "*交互自测版见 [jev-chapter02.html#quiz](jev-chapter02.html#quiz)。以下为全部 12 道自测题与参考答案：*\n\n" + "\n\n".join(
        f"{i}. **{q}**  \n   参考答案：{a}" for i, (q, a) in enumerate(QUIZ, 1)
    )
    text2 = text2.replace("[[QUIZ]]", register(quiz_h, quiz_md))

    # Build complete standalone Markdown
    md_out = (
        "> **风柳骑士 · Knowledge Visualization（知识可视化）**  \n"
        "> 系列：**AI 决策模型深度研究（JEV / GEV · 第 02 / 06 章）**｜研究基准日期：2026 年 11 月 30 日  \n"
        "> 交互阅读版：[打开离线交互 HTML（含 7 组实时模拟实验与 12 题自测）](jev-chapter02.html)\n\n"
    ) + text2
    for k, v in md_blocks.items():
        md_out = md_out.replace(k, v)
    assert "FLVBLOCK" not in md_out
    (ROOT / "jev-chapter02.md").write_text(md_out, encoding="utf-8")

    # Strip duplicated H1 + subtitle before Pandoc conversion
    body_md = re.sub(r"^# [^\n]+\n\n\*[^\n]+\*\n\n", "", text2, count=1)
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
            m_app = re.match(r"^附录\s*([A-D])[：:.、\s]+(.*)", txt)
            if m:
                hid = "sec-" + m.group(1).replace(".", "-")
                code_lbl, short_lbl = m.group(1), m.group(2)
            elif m_app:
                hid = "app-" + m_app.group(1).lower()
                code_lbl, short_lbl = f"附{m_app.group(1)}", m_app.group(2)
            elif "导读" in txt:
                hid = "sec-intro"
                code_lbl, short_lbl = "导读", txt
            elif "第三章" in txt or "预告" in txt:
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

    # Upgrade remaining plain <pre> blocks (not already inside .code-dark)
    for pre in list(soup.find_all("pre")):
        if pre.find_parent(class_="code-dark"):
            continue
        code_el = pre.find("code")
        lang = "CODE"
        for cl in (pre.get("class") or []) + (code_el.get("class") or [] if code_el else []):
            cl_clean = cl.replace("language-", "")
            if cl_clean in ("json", "python", "bash", "text", "yaml"):
                lang = cl_clean.upper()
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
        f'<div class="chapter-step{" current" if ch["num"] == "02" else ""}">'
        f'<span>{E(ch["num"])}</span>{E(ch["label"])}</div>'
        for ch in PROFILE.get("chapters", [])
    )
    chapter_bar = (
        '<section class="chapter-bar">'
        '<div class="kicker">CHAPTER 02 / 06　　研究基准日期：2026 年 11 月 30 日</div>'
        f'<div class="chapter-steps">{ch_steps}</div>'
        '</section>'
    )

    hero_html = (
        '<div class="hero">'
        f'<div class="series">{E(PROFILE["series_name"])} · {E(PROFILE["series_code"])} · CHAPTER 02 / 06</div>'
        '<h1>第二章：JEV 底层架构与训练机制</h1>'
        '<p class="sub">从 Transformer 主干、决策头、知识蒸馏到概率校准与自适应快慢决策</p>'
        '<p class="term"><b>核心术语速览</b>Decision Head（专用决策头）· Active Slots（有效槽位）· Knowledge Distillation（知识蒸馏）· LoRA（低秩适配）· KL Divergence / RPS（分布与等级损失）· Temperature Scaling（温度缩放）</p>'
        '</div>'
    )

    quick_links = "".join([
        '<a href="#lab-1">实验 2-1</a>',
        '<a href="#lab-2">实验 2-2</a>',
        '<a href="#lab-3">实验 2-3</a>',
        '<a href="#lab-4">实验 2-4</a>',
        '<a href="#lab-5">实验 2-5</a>',
        '<a href="#lab-6">实验 2-6</a>',
        '<a href="#lab-7">实验 2-7</a>',
        '<a href="#quiz">自测 12 题</a>',
    ])

    article_html = f"<style>{EXTRA_CSS}</style>\n{hero_html}\n{chapter_bar}\n{soup}"
    shell = SHELL_PATH.read_text(encoding="utf-8")
    out_html = (
        shell
        .replace("{{PAGE_TITLE}}", "AI 决策模型深度研究 · 第二章：JEV 底层架构与训练机制")
        .replace("{{JUMP_HREF}}", "#quiz")
        .replace("{{JUMP_LABEL}}", "自测与实验")
        .replace("{{NAV_LINKS}}", "\n      ".join(nav_items))
        .replace("{{QUICK_LINKS}}", quick_links)
        .replace("{{ARTICLE_HTML}}", article_html)
        .replace("{{VOLUME_LABEL}}", f'{PROFILE["series_name"]} · 第二章（02 / 06）')
        .replace("{{CUSTOM_JS}}", CUSTOM_JS)
    )

    (ROOT / "jev-chapter02.html").write_text(out_html, encoding="utf-8")
    (ROOT / "index.html").write_text(out_html, encoding="utf-8")
    print(f"Built jev-chapter02.html & index.html ({len(out_html):,} chars, {len(nav_items)} TOC links)")
    print(f"Built jev-chapter02.md ({len(md_out):,} chars)")


if __name__ == "__main__":
    build_all()
