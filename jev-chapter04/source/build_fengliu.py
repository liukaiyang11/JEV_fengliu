#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble 风柳骑士 · Knowledge Visualization offline HTML and complete Markdown for JEV Chapter 04."""

import base64
import csv
import json
import re
import subprocess
import sys
from html import escape as E
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
SRC = ROOT / "source"
SVG_DIR = ROOT / "svg"
sys.path.insert(0, str(SRC))
from data import QUIZ, REFS, SCENES

SHELL_PATH = REPO_ROOT / ".agents" / "skills" / "fengliu-knowledge-viz" / "resources" / "article_shell.html"
PROFILE = json.loads((REPO_ROOT / "viz-profile.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((SRC / "manifest_fengliu.json").read_text(encoding="utf-8"))

EXTRA_CSS = """
.panel-box{border:1px solid var(--line);background:var(--wash);padding:20px 22px;margin:24px 0 30px}
.panel-box h4{margin:0 0 12px;font-size:19px}
.lab-kicker{font:700 12.5px/1.4 Arial,"PingFang SC",sans-serif;letter-spacing:.1em;color:var(--o);margin-bottom:6px}
.lab-controls{display:grid;grid-template-columns:1fr 1fr;gap:12px 22px;margin:12px 0 16px}
.control{min-width:0}
.control.wide{grid-column:1/-1}
.control-top{display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:4px}
.checkline{display:flex!important;align-items:center;gap:8px;cursor:pointer;padding:4px 0;font-size:15px}
.checkline input{width:17px;height:17px;accent-color:var(--o);flex:none;margin:0}
.barrow{margin:10px 0}
.barrow>div:first-child{display:flex;justify-content:space-between;font-size:14.5px;margin-bottom:4px}
.bartrack{height:10px;background:var(--line);border-radius:2px;overflow:hidden}
.bartrack i{display:block;height:100%;transition:width .18s}
.stack{display:flex;height:14px;border-radius:2px;overflow:hidden;margin:6px 0}
.status{padding:14px 16px;margin:12px 0;background:var(--n);color:var(--p);border-left:5px solid var(--o);font-weight:650}
.status.warn{background:var(--o-wash);color:var(--n);border-left-color:var(--o)}
.kv{display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid var(--line);font-size:14.5px}
.scene-controls{display:grid;grid-template-columns:2fr 1fr;gap:12px;margin:12px 0}
.scene-controls input,.scene-controls select{width:100%;padding:8px 10px;background:var(--p);border:1px solid var(--line);font-size:15px}
.scene-scroll{max-height:420px;overflow:auto;border:1px solid var(--line);background:var(--p);margin:10px 0}
.scene-actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:10px}
.scene-actions button{background:var(--n);color:var(--p);padding:8px 14px;border-radius:3px;font-size:14.5px}
.scene-actions button:hover{background:var(--o)}
.note-box{border-left:4px solid var(--o);background:var(--wash);padding:12px 16px;margin:14px 0;font-size:15px;line-height:1.7}
.quiz-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.quiz-foot{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-top:14px;flex-wrap:wrap}
.cap-title{font-weight:700;color:var(--n)}
.cap-desc{display:block;margin-top:3px;font-size:13.5px;color:var(--g)}
.ref{font-size:13.5px;font-weight:600;color:var(--o)!important;border-bottom:0!important}
.metrics.four{grid-template-columns:repeat(4,1fr)}
.metrics.two{grid-template-columns:repeat(2,1fr)}
nav a span{width:36px}
@media(max-width:640px){.lab-controls,.scene-controls,.metrics.four,.metrics.two{grid-template-columns:1fr}}
"""

CUSTOM_JS = r"""
// Chapter 04: 8 Interactive Labs + Searchable 30-Scenario Registry + 15-Question Quiz
(()=>{
  const $q=(s,el=document)=>el.querySelector(s), $$q=(s,el=document)=>Array.from(el.querySelectorAll(s));
  const fmt=(n,d=0)=>Number(n).toLocaleString('zh-CN',{minimumFractionDigits:d,maximumFractionDigits:d});
  const yuan=(n,d=0)=>'¥'+fmt(n,d), usd=(n,d=3)=>'$'+fmt(n,d);
  function el(tag,attrs={},children=[]){
    const x=document.createElement(tag);
    for(const [k,v] of Object.entries(attrs)){
      if(k==='text')x.textContent=v;
      else if(k==='class')x.className=v;
      else if(k==='checked')x.checked=v;
      else x.setAttribute(k,v);
    }
    for(const child of children) x.append(child);
    return x;
  }
  const range=(key,label,value,min,max,step,unit='')=>({key,label,value,min,max,step,unit,type:'range'});
  const num=(key,label,value,step='any')=>({key,label,value,min:0,step,type:'number'});
  const check=(key,label,value)=>({key,label,value,type:'checkbox'});
  const metrics=items=>'<div class="metrics">'+items.map(([a,b])=>`<div><small>${a}</small><b>${b}</b></div>`).join('')+'</div>';
  const bar=(label,v,max,value,color='var(--o)')=>`<div class="barrow"><div><span>${label}</span><b>${value}</b></div><div class="bartrack"><i style="width:${Math.max(0,Math.min(100,100*v/(max||1)))}%;background:${color}"></i></div></div>`;
  const stack=(label,values,max)=>`<div class="barrow"><div><span>${label}</span><b>${fmt(values.reduce((s,x)=>s+x[0],0))} ms</b></div><div class="stack">${values.map(([v,c])=>`<span style="width:${v/max*100}%;background:${c}"></span>`).join('')}</div></div>`;

  const orange='var(--o)', navy='var(--n)', gray='var(--g)', line='var(--line)';
  const configs={
    1:{title:'实时语音响应延迟模拟器',intro:'假设各阶段串行执行，所有初始值均为教学数据。',fields:[range('asr','语音识别',300,50,1500,10,' ms'),range('old','原 LLM 决策耗时',650,50,2000,10,' ms'),range('next','专用决策模型耗时',80,10,1000,10,' ms'),range('tts','语音合成',250,50,1000,10,' ms'),range('other','端点检测及其他开销',200,50,1000,10,' ms')],calc:s=>{const a=s.asr+s.old+s.tts+s.other,b=s.asr+s.next+s.tts+s.other,m=Math.max(a,b);return stack('原有方案',[[s.asr,gray],[s.old,orange],[s.tts,navy],[s.other,line]],m)+stack('混合决策方案',[[s.asr,gray],[s.next,orange],[s.tts,navy],[s.other,line]],m)+'<p class="hint">■ ASR　<span style="color:var(--o)">■ 决策</span>　<span style="color:var(--n)">■ TTS</span>　■ 其他</p>'+metrics([['整体响应时间改善比例',fmt((1-b/a)*100,1)+'%']])},note:'假设常规回复已经由模板提供，未计入复杂回复额外调用 LLM 的耗时。真实语音系统可能采用流式及并行处理。'},
    2:{title:'RAG 检索决策层成本模拟器',fields:[range('n','每日业务请求量',10000,1000,100000,1000),range('skip','可安全跳过 RAG 的请求比例',35,0,100,1,'%'),num('cost','单次增量检索链路成本（元）',.03),num('gate','检索决策成本（元）',.002)],calc:s=>{const a=s.n*s.cost,b=s.n*(s.gate+(1-s.skip/100)*s.cost);return metrics([['全部走检索链路 / 日',yuan(a,2)],['引入决策层 / 日',yuan(b,2)],['每月增量成本节省（30 天）',yuan((a-b)*30,2)]])},note:'所有默认单价与流量为教学假设。假定跳过检索后仍能正确完成业务，且公共回复成本不变；未计算误跳过造成的损失。'},
    3:{title:'内容质量决策工作台',intro:'模拟业务质量评分，不包含真实模型推理或搜索排名预测。',fields:[...['用户需求匹配','关键词意图相关性','证据与事实质量','内容完整度','可读性'].map((n,i)=>range('s'+i,n+' · 权重 '+[25,20,30,15,10][i]+'%',[85,90,65,80,75][i],0,100,1)),check('evidence','关键事实与引用已经得到独立核查',false),check('policy','通过品牌与平台规范检查',true)],calc:s=>{const q=[.25,.2,.3,.15,.1].reduce((a,w,i)=>a+w*s['s'+i],0);return metrics([['加权内容质量分',fmt(q,1)],['当前处理策略',!s.policy?'禁止发布':!s.evidence?'补充事实核查':q>=85?'进入发布审核':q>=70?'针对性修改':'重新规划内容']])+bar('综合质量分',q,100,fmt(q,1))},note:'权重与阈值均为自主设计的教学配置。即使综合质量评分达到 100，未通过硬性事实和合规检查也不能直接发布。'},
    4:{title:'Coding Agent 上下文治理收益模拟',fields:[range('n','原始每次输入 Token',30000,5000,100000,5000),range('remove','可安全删除的上下文比例',60,0,90,5,'%'),range('calls','任务内模型调用次数',20,1,100,1),num('price','LLM 输入单价（$/百万）',2),num('filter','整个任务的筛选费用（$）',.04)],calc:s=>{const a=s.n*s.calls*s.price/1e6,b=a*(1-s.remove/100)+s.filter;return metrics([['原始任务输入费用',usd(a)],['筛选后的费用',usd(b)],['理论费用节省',a?fmt((1-b/a)*100,1)+'%':'不适用']])},note:'模拟数据。假设所有输入 Token 按相同价格计费，未考虑前缀缓存优惠、输出 Token 和上下文遗漏产生的返工。'},
    5:{title:'企业自动化决策 ROI 模拟器',intro:'默认模拟每月 10,000 次人工判断任务，不包含新增销售收益。',fields:[range('n','每月业务判断数量',10000,1000,100000,1000),range('secs','原人工单次处理时间',60,10,300,10,' 秒'),range('coverage','可安全自动化覆盖率',60,0,100,5,'%'),range('realize','节省工时的经济价值实现率',50,0,100,5,'%'),num('hourly','人工综合时薪（元）',40),num('build','初始开发投入（元）',5000),num('run','新增月运行成本（元）',800),num('error','新增月错误及复核成本（元）',300)],calc:s=>{const h=s.n*s.coverage/100*s.secs/3600,b=h*s.hourly*s.realize/100,net=b-s.run-s.error;return metrics([['每月释放工时',fmt(h,1)+' 小时'],['实际经济收益 / 月',yuan(b)],['月净收益',yuan(net)],['预计投资回收周期',net>0?fmt(s.build/net,1)+' 个月':'无法回收'],['第一年累计净收益（扣除初始投入）',yuan(12*net-s.build)]])},note:'所有默认值均为自主设计的假设数据，不是已验证的企业报价或经营收益。未计税费、资金成本、业务量波动和潜在合规损失。'},
    6:{title:'基于业务损失的决策策略',fields:[range('p','模型估计的不合格概率',5,0,100,1,'%'),range('loss','错误放行的平均损失',100,10,1000,10,' 元'),range('review','一次人工审核的成本',2,1,50,1,' 元')],calc:s=>{const a=s.p/100*s.loss;return metrics([['直接放行期望成本',yuan(a,2)],['人工审核成本',yuan(s.review,2)],['当前经济性策略',a<s.review?'直接放行成本较低':'人工审核成本不高于直接放行'],['理论复核临界概率',fmt(s.review/s.loss*100,2)+'%']])},note:'假设人工审核能够消除全部相关错误，且概率已经可靠校准。高风险业务仍须服从强制审核规则。'},
    7:{title:'个人开发者产品机会选型',fields:[{key:'mode',label:'评价目标',value:'balanced',type:'radio',options:[['business','优先验证业务与现金流'],['engineering','优先积累 Harness 技术能力'],['balanced','技术与商业均衡发展']]}],calc:s=>{const names=['AI 外呼质检','GEO 内容质检','Agent 决策网关','RAG 知识治理'],v=[[5,4,3,4,4,3],[5,4,5,4,4,4],[4,3,4,2,5,4],[4,4,3,3,4,4]],weights={business:[25,15,20,25,10,5],engineering:[10,10,10,5,55,10],balanced:[20,15,15,15,25,10]},w=weights[s.mode],scores=names.map((n,i)=>[n,v[i].reduce((a,z,j)=>a+z*w[j]/5,0)]).sort((a,b)=>b[1]-a[1]);return scores.map(([n,z],i)=>bar((i+1)+'. '+n,z,100,fmt(z,1)+' 分',i?gray:orange)).join('')+'<h5>当前评价权重</h5>'+['已有业务基础','开发便利性','数据便利性','商业验证速度','技术复用价值','风险控制'].map((n,i)=>`<div class="kv"><span>${n}</span><b>${w[i]}%</b></div>`).join('')},note:'评分和权重为本系列自主设计，不是实测收入、市场需求调查或盈利预测。'},
    8:{title:'个人经营收入验证模型',intro:'目标：每月净经营现金流 3,000 元，每月平均投入不超过约 65 小时。',fields:[range('clients','每月实际付费客户数量',4,0,20,1,' 家'),num('price','每客户月收费（元）',1000),num('variable','每客户月可变成本（元）',100),num('fixed','每月固定经营成本（元）',300),range('hours','每客户月交付工时',5,1,20,1,' 小时'),range('other','获客、开发及其他月工时',30,0,80,1,' 小时')],calc:s=>{const n=s.clients*(s.price-s.variable)-s.fixed,h=s.clients*s.hours+s.other;return metrics([['月经营收入',yuan(s.clients*s.price)],['月经营现金结余',yuan(n)],['预计月投入工时',fmt(h)+' 小时'],['单位工时经营结余',h?yuan(n/h,1):'不适用']])+`<div class="status ${n>=3000&&h<=65?'ok':'warn'}">${n>=3000&&h<=65?'数学上满足当前收入与时间约束':'当前假设尚未同时满足目标约束'}<br><small>仍需验证真实成交、回款、续费与交付工时。</small></div>`},note:'默认收费与成本为反向经营测算假设，不是市场报价。未计个人所得税、一次性启动投入及未付款订单，不能直接作为税后可支配收入预测。'},
  };

  function setupLab(root){
    const id=Number(root.dataset.lab), c=configs[id], state=Object.fromEntries(c.fields.map(f=>[f.key,f.value]));
    root.append(el('div',{class:'lab-kicker',text:'INTERACTIVE LAB · 4-0'+id}),el('h4',{text:'实验 4-'+id+'：'+c.title}));
    if(c.intro) root.append(el('p',{class:'hint',text:c.intro}));
    const controls=el('div',{class:'lab-controls'}), out=el('div',{class:'lab-results','aria-live':'polite'});
    root.append(controls,out);
    const redraw=()=>out.innerHTML=c.calc(state);
    const resets=[];
    for(const f of c.fields){
      const wrap=el('div',{class:'control '+(f.type==='number'?'':'wide')});
      const uid=`lab-${id}-${f.key}`;
      if(f.type==='radio'){
        wrap.append(el('strong',{text:f.label}));
        for(const [v,t] of f.options){
          const inp=el('input',{type:'radio',name:uid,value:v,checked:v===f.value});
          wrap.append(el('label',{class:'checkline'},[inp,document.createTextNode(t)]));
          inp.addEventListener('change',()=>{if(inp.checked){state[f.key]=v;redraw()}});
          resets.push(()=>inp.checked=v===f.value);
        }
      }else if(f.type==='checkbox'){
        const inp=el('input',{type:'checkbox',id:uid,checked:f.value});
        wrap.append(el('label',{class:'checkline',for:uid},[inp,document.createTextNode(f.label)]));
        inp.addEventListener('change',()=>{state[f.key]=inp.checked;redraw()});
        resets.push(()=>inp.checked=f.value);
      }else{
        const inp=el('input',{type:f.type,id:uid,value:f.value,min:f.min,step:f.step,...(f.max!==undefined?{max:f.max}:{})});
        const label=el('label',{for:uid,text:f.label}), val=el('output',{for:uid,text:fmt(f.value,0)+(f.unit||'')});
        const lineDiv=el('div',{class:'control-top'},[label]);
        if(f.type==='range') lineDiv.append(val);
        wrap.append(lineDiv,inp);
        inp.addEventListener('input',()=>{state[f.key]=Math.max(0,Number(inp.value)||0);if(f.type==='range')val.textContent=fmt(state[f.key])+(f.unit||'');redraw()});
        resets.push(()=>{inp.value=f.value;val.textContent=fmt(f.value)+(f.unit||'')});
      }
      controls.append(wrap);
    }
    const reset=el('button',{type:'button',text:'恢复默认参数'});
    reset.onclick=()=>{c.fields.forEach(f=>state[f.key]=f.value);resets.forEach(fn=>fn());redraw()};
    root.append(reset,el('p',{class:'hint',text:c.note}));
    redraw();
  }
  $$q('[data-lab]').forEach(setupLab);

  // Embedded chapter data
  const data=JSON.parse($q('#chapter-data').textContent);

  // Searchable 30-scenario registry
  const search=$q('#scene-search'), select=$q('#scene-filter'), body=$q('#scene-body');
  let visible=[];
  for(const n of [...new Set(data.scenes.map(r=>r[0]))]) select.append(el('option',{value:n,text:n}));
  function filterScenes(){
    visible=data.scenes.filter(r=>(select.value==='all'||r[0]===select.value)&&r.join(' ').toLowerCase().includes(search.value.toLowerCase().trim()));
    body.replaceChildren(...visible.map(r=>el('tr',{},r.map(v=>el('td',{text:v})))));
    put('scene-count','当前显示 '+visible.length+' 项');
    if(!visible.length) body.append(el('tr',{},[el('td',{colspan:4,text:'未找到匹配场景'})]));
  }
  search.oninput=select.onchange=filterScenes;
  filterScenes();
  function csv(){return '\uFEFF'+[['行业','决策节点','决策类型','研究优先级'],...visible].map(r=>r.map(v=>'"'+String(v).replaceAll('"','""')+'"').join(',')).join('\r\n')}
  $q('#scene-export').onclick=()=>{
    const url=URL.createObjectURL(new Blob([csv()],{type:'text/csv;charset=utf-8'}));
    const a=el('a',{href:url,download:'chapter04-scenes.csv'});
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  async function copyText(text){
    try{await navigator.clipboard.writeText(text);return true}
    catch{const a=el('textarea');a.value=text;a.style.position='fixed';a.style.opacity='0';document.body.append(a);a.select();let ok=false;try{ok=document.execCommand('copy')}catch{}a.remove();return ok}
  }
  $q('#scene-copy').onclick=async()=>{put('scene-status',await copyText(csv())?'已复制当前筛选结果。':'复制不可用，请使用下载 CSV。')};

  // Quiz
  const load=(k,def)=>{try{return JSON.parse(localStorage.getItem('jev-ch04-'+k))??def}catch{return def}};
  const save=(k,v)=>{try{localStorage.setItem('jev-ch04-'+k,JSON.stringify(v));return true}catch{return false}};
  const qs=$$q('#quiz .quiz-check');
  const saved=load('quiz',[]);
  if(Array.isArray(saved)) qs.forEach((c,i)=>{c.checked=saved.includes(i)});
  function updateQuiz(){
    const done=qs.flatMap((c,i)=>c.checked?[i]:[]);
    put('quiz-count', done.length+'/'+qs.length);
    const prog=$('quiz-progress');
    if(prog) prog.value=done.length;
    const ok=save('quiz',done);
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


def m_grid(items, cls=""):
    return f'<div class="metrics {cls}">' + "".join(
        f'<div><small>{E(k)}</small><b>{E(v)}</b></div>' for k, v in items
    ) + "</div>"


def make_table(head, rows):
    return (
        '<div class="tbl"><table><thead><tr>'
        + "".join(f"<th>{E(x)}</th>" for x in head)
        + "</tr></thead><tbody>"
        + "".join("<tr>" + "".join(f"<td>{E(str(x))}</td>" for x in r) + "</tr>" for r in rows)
        + "</tbody></table></div>"
    )


def fig_extras():
    return {
        "fig4": m_grid([("去重后的真实请求样本", "100 万"), ("包含的独立决策问题", "231.9 万"), ("样本采集窗口", "18 天"), ("平均每请求问题数", "2.32")], "four")
        + make_table(["任务", "决策问题数量"], [["信息提取", "425,402"], ["领域分类", "409,564"], ["情感分析", "344,158"], ["其他任务", "1,139,763"]]),
        "fig7": m_grid([("单日处理规模", "10 亿 Token"), ("Agent 会话", "7,000"), ("识别出的规则修复项", "14 项"), ("两天内审批并上线", "6 项")], "four"),
        "fig10": m_grid([("初筛模型费用降低", "约 88%"), ("岗位候选池筛选时间缩短", "约 49%")], "two")
        + make_table(["指标", "Gemini", "Jev"], [["后续获邀候选人的保留率", "93.9%", "94.6%"], ["AUC 排序质量", "0.924", "0.933"], ["每岗位筛选中位耗时", "20.3s", "10.3s"]]),
        "fig13": '<p class="hint">评价指标：平均 nDCG@10，衡量前十位检索结果的排序质量。</p>',
        "fig14": '<div class="note-box"><strong>Evidence 原始证据：</strong>标准商品签收后七天内，满足条件时可以申请退货；定制商品另有规定。<br><strong>Claim 待验证陈述：</strong>所有商品均支持十五天无条件退货。<br><strong>Evidence Decision 证据判断：</strong>业务策略：阻止原答案直接返回，要求修正。</div>',
        "fig17": '<div class="note-box"><strong>用户任务：</strong>检查 SEO 文章的重复内容和无依据结论。<br>Skill Registry 技能注册中心 → Decision Model 技能选择 → 加载相关 Skill + LLM 执行任务</div>',
    }


def fig_html(key, extra=""):
    m = MANIFEST[key]
    svg_text = (SVG_DIR / m["file"]).read_text(encoding="utf-8")
    b64 = base64.b64encode(svg_text.encode("utf-8")).decode("ascii")
    cap_desc = f'<span class="cap-desc">{m["caption"]}</span>' if m["caption"] else ""
    return (
        f'{extra}'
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
    raw_md = (SRC / "chapter-04.md").read_text(encoding="utf-8").replace("\r\n", "\n")

    html_blocks = {}
    md_blocks = {}

    def register(h, m):
        key = f"FLVBLOCK{len(html_blocks):03d}END"
        html_blocks[key] = h
        md_blocks[key] = m
        return key

    extras = fig_extras()
    for n in range(1, 26):
        k = f"fig{n}"
        m = MANIFEST[k]
        plain_cap = re.sub(r"<[^>]+>", "", m["caption"]).strip()
        md_fig = f'![{m["fig_num"]}：{m["title"]}](svg/{m["file"]})\n\n*{m["fig_num"]}：{m["title"]}' + (f"——{plain_cap}*" if plain_cap else "*")
        raw_md = raw_md.replace("{{" + k + "}}", register(fig_html(k, extras.get(k, "")), md_fig))

    lab_names = [
        "实时语音响应延迟模拟器", "RAG 检索决策层成本模拟器", "内容质量决策工作台", "Coding Agent 上下文治理收益模拟",
        "企业自动化决策 ROI 模拟器", "基于业务损失的决策策略", "个人开发者产品机会选型", "个人经营收入验证模型",
    ]
    for n in range(1, 9):
        h = f'<section class="lab" id="lab-{n}" data-lab="{n}"></section>'
        m = f"> **交互式实验 4-{n}：{lab_names[n-1]}**  \n> 👉 [在离线交互版 HTML 中运行实验 4-{n}](jev-chapter04.html#lab-{n})"
        raw_md = raw_md.replace(f"{{{{lab{n}}}}}", register(h, m))

    # Scenes
    scenes_h = (
        '<section class="panel-box" id="scene-library">'
        '<h4>可检索行业决策场景库（30 项）</h4>'
        '<p class="hint" style="margin-top:0">共 30 个候选决策场景，优先级为本系列研究安排。</p>'
        '<div class="scene-controls">'
        '<input id="scene-search" type="search" aria-label="搜索场景" placeholder="搜索业务场景，例如质检、路由、证据">'
        '<select id="scene-filter" aria-label="行业筛选"><option value="all">全部行业</option></select>'
        '</div>'
        '<p class="hint" id="scene-count"></p>'
        '<div class="scene-scroll"><table><thead><tr><th>领域</th><th>决策节点</th><th>类型</th><th>优先级</th></tr></thead><tbody id="scene-body"></tbody></table></div>'
        '<div class="scene-actions"><button type="button" id="scene-export">下载当前场景 CSV</button><button type="button" id="scene-copy">复制当前场景清单 CSV</button></div>'
        '<p class="hint" id="scene-status" aria-live="polite"></p>'
        '</section>'
    )
    scenes_md = "| 领域 | 决策节点 | 类型 | 优先级 |\n|---|---|---|---|\n" + "\n".join(
        f"| {a} | {b} | {c} | {d} |" for a, b, c, d in SCENES
    )
    raw_md = raw_md.replace("{{scenes}}", register(scenes_h, scenes_md))

    # Quiz
    quiz_rows = "".join(
        f'<div class="quiz-row">'
        f'<label><input type="checkbox" class="quiz-check" id="quiz-{i}"><span>{i}. {E(q)}</span></label>'
        f'<details><summary>查看答案 / 收起答案</summary><p>{E(a)}</p></details>'
        f'</div>'
        for i, (q, a) in enumerate(QUIZ, 1)
    )
    quiz_h = (
        '<section class="quiz" id="quiz">'
        '<div class="quiz-head"><strong>第四章 · 15 道知识自测</strong><b id="quiz-count">0/15</b></div>'
        '<div class="progress"><progress id="quiz-progress" max="15" value="0" aria-label="自测完成数"></progress></div>'
        f'{quiz_rows}'
        '<div class="quiz-foot"><span class="hint" id="quiz-storage">自测进度</span>'
        '<button type="button" id="quiz-reset">重置自测进度</button></div>'
        '</section>'
    )
    quiz_md = "*交互自测版见 [jev-chapter04.html#quiz](jev-chapter04.html#quiz)。以下为全部 15 道自测题与参考答案：*\n\n" + "\n\n".join(
        f"{i}. **{q}**  \n   参考答案：{a}" for i, (q, a) in enumerate(QUIZ, 1)
    )
    raw_md = raw_md.replace("{{quiz}}", register(quiz_h, quiz_md))

    # References
    refs_h = (
        '<div class="tbl"><table><thead><tr><th>编号</th><th>研究资料</th><th>研究价值</th></tr></thead><tbody>'
        + "".join(
            f'<tr id="r4-{i:02d}"><td>R4-{i:02d}</td><td><a href="{E(url)}" target="_blank" rel="noopener noreferrer">{E(name)}</a></td><td>{E(desc)}</td></tr>'
            for i, (name, url, desc) in enumerate(REFS, 1)
        )
        + "</tbody></table></div>"
    )
    refs_md = "| 编号 | 研究资料 | 研究价值 |\n|---|---|---|\n" + "\n".join(
        f"| R4-{i:02d} | [{name}]({url}) | {desc} |" for i, (name, url, desc) in enumerate(REFS, 1)
    )
    raw_md = raw_md.replace("{{references}}", register(refs_h, refs_md))

    # 5 structural panels
    sup_h = '<section class="panel-box">' + m_grid([("研究对象", "5,172 人"), ("平均生产力提升", "15%")], "two") + '<p class="hint">生产力以每小时解决的客户问题数量衡量，研究对象为生成式 AI 客服辅助工具，不是 JEV 专用决策模型。 <a class="ref" href="#r4-05">[R4-05]</a></p></section>'
    raw_md = raw_md.replace("{{supportMetrics}}", register(sup_h, "> 研究对象：5,172 人｜平均生产力提升：15%（生成式 AI 客服辅助工具研究 [R4-05]）"))

    du_h = '<section class="panel-box"><div class="lab-kicker">Business Decision Unit · 业务决策单元示例</div><h4>GEO 文章证据完整性检查</h4>' + make_table(["字段", "内容"], [["业务输入", "文章正文、引用来源、业务知识库"], ["决策目标", "判断关键陈述是否有充分依据"], ["原有方式", "人工审核或 LLM 质检"], ["候选技术", "规则 + 决策模型 + 人工抽检"], ["决策输出", "通过、补充证据、人工复核"], ["执行权限", "无直接发布权限"], ["评测指标", "错误放行率、审核覆盖率、P95"], ["经济指标", "单篇合格文章审核成本"]]) + "</section>"
    raw_md = raw_md.replace("{{decisionUnit}}", register(du_h, "**Business Decision Unit 示例：GEO 文章证据完整性检查**（输入→目标→候选技术→输出→权限→评测→经济指标）"))

    tb_h = '<section class="panel-box"><h4>15 小时 · 每周最大投入</h4><div class="stack">' + "".join(
        f'<span style="width:{v/15*100:.2f}%;background:{c}"></span>'
        for v, c in [(6, "var(--o)"), (4, "var(--n)"), (3, "var(--g)"), (2, "var(--line)")]
    ) + "</div>" + make_table(["工作", "小时"], [["产品开发与技术验证", "6"], ["客户访谈与商业拓展", "4"], ["业务测试与交付", "3"], ["学习、复盘与文档沉淀", "2"]]) + "</section>"
    raw_md = raw_md.replace("{{timeBudget}}", register(tb_h, "| 每周工作安排（上限 15 小时） | 小时 |\n|---|---|\n| 产品开发与技术验证 | 6 |\n| 客户访谈与商业拓展 | 4 |\n| 业务测试与交付 | 3 |\n| 学习、复盘与文档沉淀 | 2 |"))

    rm_h = '<section class="panel-box"><h4>六章研究进度 · 66.7%</h4><div class="progress"><progress value="4" max="6"></progress><span>4 / 6</span></div>' + make_table(["章节", "内容"], [["01 ✓", "发展历史与技术定位：解决是什么、为什么出现"], ["02 ✓", "底层架构与训练机制：解决模型如何实现"], ["03 ✓", "参数规模、性能评测与模型选型：解决如何评价和选择"], ["04 ✓", "行业应用与商业价值：解决在哪里使用、如何创造价值"], ["05", "开源生态与真实项目深度拆解：别人已经如何实现"], ["06", "Agent Harness 工程实践：如何自己完成工程落地"]]) + "</section>"
    raw_md = raw_md.replace("{{roadmap}}", register(rm_h, "**六章研究进度（4 / 6 · 66.7%）**：01 认知 ✓ → 02 原理 ✓ → 03 性能 ✓ → **04 业务 ✓** → 05 生态 → 06 工程"))

    deliv_h = '<section class="panel-box">' + m_grid([("编号可视化图示", "25"), ("交互式实验", "8"), ("候选行业决策场景", "30"), ("核心参考资料", "14"), ("知识自测", "15"), ("累计研究债务", "30")]) + "</section>"
    raw_md = raw_md.replace("{{delivery}}", register(deliv_h, "> 本章汇总：25 张图示 · 8 组交互实验 · 30 个候选行业场景 · 14 条核心参考资料 · 15 道自测 · 累计 30 项研究债务"))

    assert not re.search(r"\{\{[a-zA-Z0-9_]+\}\}", raw_md), "Unreplaced token in ch04"

    # Build standalone Markdown
    md_out = (
        "> **风柳骑士 · Knowledge Visualization（知识可视化）**  \n"
        "> 系列：**AI 决策模型深度研究（JEV / GEV · 第 04 / 06 章）**｜研究基准日期：2026 年 11 月 30 日  \n"
        "> 交互阅读版：[打开离线交互 HTML（含 8 组实时模拟实验、30 场景检索库与 15 题自测）](jev-chapter04.html)\n\n"
    ) + raw_md
    for k, v in md_blocks.items():
        md_out = md_out.replace(k, v)
    assert "FLVBLOCK" not in md_out
    (ROOT / "jev-chapter04.md").write_text(md_out, encoding="utf-8")

    # Convert to HTML5 + MathML
    fragment = subprocess.run(
        ["pandoc", "-f", "markdown+tex_math_dollars+raw_html", "-t", "html5", "--mathml", "--no-highlight"],
        input=raw_md, text=True, capture_output=True, check=True,
    ).stdout
    for k, v in html_blocks.items():
        fragment = fragment.replace(f"<p>{k}</p>", v).replace(k, v)
    assert "FLVBLOCK" not in fragment

    soup = BeautifulSoup(fragment, "html.parser")
    # Remove duplicated top H1/metadata before first H2
    for node in list(soup.contents):
        if getattr(node, "name", None) == "h2":
            break
        node.extract()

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
            elif "第五章" in txt or "进入" in txt:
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
        if tbl.find_parent(class_=["tbl", "scene-scroll"]):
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

    for link in soup.select('a[href^="https://"], a[href^="http://"]'):
        link["target"] = "_blank"
        link["rel"] = "noopener noreferrer"

    ch_steps = "".join(
        f'<div class="chapter-step{" current" if ch["num"] == "04" else ""}">'
        f'<span>{E(ch["num"])}</span>{E(ch["label"])}</div>'
        for ch in PROFILE.get("chapters", [])
    )
    chapter_bar = (
        '<section class="chapter-bar">'
        '<div class="kicker">CHAPTER 04 / 06　　研究基准日期：2026 年 11 月 30 日</div>'
        f'<div class="chapter-steps">{ch_steps}</div>'
        '</section>'
    )

    hero_html = (
        '<div class="hero">'
        f'<div class="series">{E(PROFILE["series_name"])} · {E(PROFILE["series_code"])} · CHAPTER 04 / 06</div>'
        '<h1>第四章：决策模型的行业应用与商业价值</h1>'
        '<p class="sub">从业务决策单元、真实案例拆解、商业 ROI 建模到个人开发者切入策略</p>'
        '<p class="term"><b>核心术语速览</b>Business Decision Unit（业务决策单元）· Decision-Augmented RAG（决策增强检索）· GEO（生成式引擎优化）· ROI（投资回报率）· Evidence Verification（证据校验）</p>'
        '</div>'
    )

    quick_links = "".join([
        '<a href="#lab-1">语音延迟</a>',
        '<a href="#lab-2">RAG 成本</a>',
        '<a href="#lab-3">质量工作台</a>',
        '<a href="#lab-5">ROI 测算</a>',
        '<a href="#lab-7">机会选型</a>',
        '<a href="#lab-8">经营验证</a>',
        '<a href="#scene-library">30 场景库</a>',
        '<a href="#quiz">自测 15 题</a>',
    ])

    data_json = json.dumps({"scenes": SCENES, "quiz": QUIZ, "references": REFS}, ensure_ascii=False).replace("</", "<\\/")
    article_html = (
        f"<style>{EXTRA_CSS}</style>\n"
        f'<script id="chapter-data" type="application/json">{data_json}</script>\n'
        f"{hero_html}\n{chapter_bar}\n{soup}"
    )

    # Export CSV registry cleanly
    with (ROOT / "scenario-registry.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["行业", "决策节点", "决策类型", "研究优先级"])
        w.writerows(SCENES)

    shell = SHELL_PATH.read_text(encoding="utf-8")
    out_html = (
        shell
        .replace("{{PAGE_TITLE}}", "AI 决策模型深度研究 · 第四章：决策模型的行业应用与商业价值")
        .replace("{{JUMP_HREF}}", "#quiz")
        .replace("{{JUMP_LABEL}}", "自测与实验")
        .replace("{{NAV_LINKS}}", "\n      ".join(nav_items))
        .replace("{{QUICK_LINKS}}", quick_links)
        .replace("{{ARTICLE_HTML}}", article_html)
        .replace("{{VOLUME_LABEL}}", f'{PROFILE["series_name"]} · 第四章（04 / 06）')
        .replace("{{CUSTOM_JS}}", CUSTOM_JS)
    )

    (ROOT / "jev-chapter04.html").write_text(out_html, encoding="utf-8")
    (ROOT / "index.html").write_text(out_html, encoding="utf-8")
    print(f"Built jev-chapter04.html & index.html ({len(out_html):,} chars, {len(nav_items)} TOC links)")
    print(f"Built jev-chapter04.md ({len(md_out):,} chars)")


if __name__ == "__main__":
    build_all()
