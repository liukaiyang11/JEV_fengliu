(()=>{
'use strict';
const $=(id)=>document.getElementById(id);
const num=(id)=>Number($(id).value);
const fmt=(v,n=1)=>v.toLocaleString('zh-CN',{maximumFractionDigits:n});
const text=(id,v)=>{$(id).textContent=v};
const checked=(id)=>$(id).checked;
const listen=(id,fn)=>{$(id).addEventListener('input',fn);$(id).addEventListener('change',fn);fn()};
function lab1(){let c=num('confidence'),t=num('threshold'),r=document.querySelector('input[name=risk]:checked').value;text('confidence-v',c+'%');text('threshold-v',t+'%');let title,desc;if(r==='high'){title='进入人工审核';desc='即使模型置信度很高，高风险动作仍由业务规则强制拦截。'}else if(c>=t&&r==='low'){title='自动执行';desc='模型判断满足当前阈值，且动作风险较低。'}else if(c<50){title='补充信息或拒绝判断';desc='当前证据不足，不宜直接执行。'}else{title='交由 LLM 二次判断';desc='当前判断未满足自动执行的全部条件。'}text('lab1-title',title);text('lab1-desc',desc)}
function lab2(){let p=num('prefill'),n=num('tokens'),d=num('per-token'),h=num('head-time'),llm=p+n*d,dec=p+h;for(const [k,v,u] of [['prefill',p,' ms'],['tokens',n,''],['per-token',d,' ms'],['head-time',h,' ms']])text(k+'-v',v+u);text('llm-time',fmt(llm)+' ms');text('decision-time',fmt(dec)+' ms');text('speedup',(llm/dec).toFixed(2)+'×');$('llm-bar').style.width=llm/Math.max(llm,dec)*100+'%';$('decision-bar').style.width=dec/Math.max(llm,dec)*100+'%'}
function lab3(){let n=num('requests'),r=num('escalation'),f=num('fast-ms'),s=num('slow-ms'),h=f+r/100*s;for(const [k,v,u] of [['requests',n,' 次'],['escalation',r,'%'],['fast-ms',f,' ms'],['slow-ms',s,' ms']])text(k+'-v',fmt(v)+u);text('all-llm',fmt(s)+' ms');text('hybrid-time',fmt(h)+' ms');text('saved-calls',fmt(Math.round(n*(1-r/100))));text('latency-change',(h<s?'降低':h>s?'增加':'不变 ')+(Math.abs(1-h/s)*100).toFixed(1)+'%');$('latency-change').classList.toggle('warning',h>s)}
function lab4(){let input=document.querySelector('input[name=task-input]:checked').value,rule=checked('fixed-rules'),dy=checked('dynamic-labels'),gen=checked('generation');let title,desc;if(rule){title='规则引擎';desc='优先采用确定性逻辑，避免承担不必要的模型推理开销。'}else if(input==='numeric'){title='传统机器学习 / 专用算法';desc='优先研究结构化特征预测与专用算法，再判断是否需要语义模型。'}else if(gen){title='LLM / 混合架构';desc='保留大语言模型的推理与生成能力，同时考虑拆分高频决策节点。'}else if(dy){title='JEV / GEV / 零样本分类模型';desc='运行时动态候选类别和语义判断是类型化决策模型值得探索的典型场景。'}else{title='BERT / 小型分类模型';desc='类别稳定时，经过任务优化的小型分类器可能更具成本优势。'}text('lab4-title',title);text('lab4-desc',desc);$('performance-note').hidden=!checked('high-frequency');$('risk-note').hidden=!checked('high-risk')}
for(const [id,fn] of [['lab1',lab1],['lab2',lab2],['lab3',lab3],['lab4',lab4]]){listen(id,fn)}
// Browser storage is optional: works in-memory even when local file storage is blocked.
const load=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
const save=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));return true}catch{return false}};
const quiz=[...document.querySelectorAll('.quiz-check')], qkey='jev-handbook-ch01-quiz-v1';
const old=load(qkey,[]);if(Array.isArray(old))quiz.forEach((c,i)=>{c.checked=old.includes(i)});
function updateQuiz(){const indices=quiz.flatMap((c,i)=>c.checked?[i]:[]);text('quiz-count',indices.length+'/10');$('quiz-progress').style.width=indices.length*10+'%';$('quiz-progress').parentElement.setAttribute('aria-valuenow',indices.length);const ok=save(qkey,indices);text('quiz-storage',ok?'自测进度已在当前浏览器本地保存。':'当前浏览器未允许本地存储；进度仅在本次页面会话中有效。')}
quiz.forEach(c=>c.addEventListener('change',updateQuiz));$('quiz-reset').addEventListener('click',()=>{quiz.forEach(c=>c.checked=false);document.querySelectorAll('.quiz-row details').forEach(d=>d.open=false);updateQuiz()});updateQuiz();
// Navigation, read progress, and theme.
const theme=load('jev-handbook-theme','light');document.documentElement.dataset.theme=theme==='dark'?'dark':'light';
function themeLabel(){text('theme-toggle',document.documentElement.dataset.theme==='dark'?'浅色':'深色')}
themeLabel();$('theme-toggle').addEventListener('click',()=>{document.documentElement.dataset.theme=document.documentElement.dataset.theme==='dark'?'light':'dark';save('jev-handbook-theme',document.documentElement.dataset.theme);themeLabel()});
$('print-page').addEventListener('click',()=>window.print());$('menu-toggle').addEventListener('click',()=>{const b=$('sidebar').classList.toggle('open');$('menu-toggle').setAttribute('aria-expanded',String(b))});
const links=[...document.querySelectorAll('.toc a')], headings=[...document.querySelectorAll('article h1[id], article h2[id],article h3[id]')];
links.forEach(a=>a.addEventListener('click',()=>{$('sidebar').classList.remove('open');$('menu-toggle').setAttribute('aria-expanded','false')}));
function onScroll(){const max=document.documentElement.scrollHeight-innerHeight;$('readbar').style.width=(max>0?100*scrollY/max:0)+'%';let active=headings[0];for(const h of headings){if(h.getBoundingClientRect().top<=112)active=h;else break}let parent=active;while(parent&&parent.tagName==='H3'){parent=parent.previousElementSibling;while(parent&&!['H1','H2'].includes(parent.tagName))parent=parent.previousElementSibling}for(const a of links){a.classList.toggle('active',a.dataset.target===active?.id);if(a.classList.contains('sub'))a.classList.toggle('expanded',a.dataset.parent===parent?.id)}}
window.addEventListener('scroll',onScroll,{passive:true});window.addEventListener('resize',onScroll);onScroll();
// Copy code, with a local-file-compatible fallback.
for(const b of document.querySelectorAll('.copy'))b.addEventListener('click',async()=>{let val=b.parentElement.querySelector('pre').innerText,ok=false;try{await navigator.clipboard.writeText(val);ok=true}catch{const el=document.createElement('textarea');el.value=val;el.style.position='fixed';el.style.opacity='0';document.body.append(el);el.select();try{ok=document.execCommand('copy')}catch{}el.remove()}b.textContent=ok?'已复制':'请手动复制';setTimeout(()=>b.textContent='复制代码',1600)});
// All vector diagrams can be opened in a native zoomable dialog; no network needed.
const dialog=$('figure-dialog');for(const b of document.querySelectorAll('[data-zoom]'))b.addEventListener('click',()=>{const fig=b.closest('figure');$('zoom-title').textContent=fig.querySelector('h4').textContent;const svg=fig.querySelector('svg').cloneNode(true);$('zoom-body').replaceChildren(svg);dialog.showModal()});$('close-dialog').addEventListener('click',()=>dialog.close());dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
})();
