#!/usr/bin/env python3
"""Build the portable chapter page. Build dependency: pandoc, beautifulsoup4. Runtime: browser only."""
import subprocess,re,json,base64,html,csv
from pathlib import Path
from bs4 import BeautifulSoup
from visuals import F, ROOT, table, m
from data import SCENES,QUIZ,REFS
S=ROOT/'source'; esc=html.escape
for n in range(1,9): F[f'lab{n}']=f'<div class="lab" id="lab-{n}" data-lab="{n}"></div>'
F['scenes']='''<div class="panel" id="scene-library"><h4>可检索行业决策场景库</h4><p class="small">共 30 个候选决策场景，优先级为本系列研究安排。</p><div class="scene-controls"><input id="scene-search" type="search" aria-label="搜索场景" placeholder="搜索业务场景，例如质检、路由、证据"><select id="scene-filter" aria-label="行业筛选"><option value="all">全部行业</option></select></div><p class="small" id="scene-count"></p><div class="scene-scroll"><table><thead><tr><th>领域</th><th>决策节点</th><th>类型</th><th>优先级</th></tr></thead><tbody id="scene-body"></tbody></table></div><div class="scene-actions"><button class="primary-btn" id="scene-export">下载当前场景 CSV</button><button class="small-btn" id="scene-copy">复制当前场景清单 CSV</button></div><p class="small" id="scene-status" aria-live="polite"></p></div>'''
F['quiz']='''<div class="panel" id="quiz-panel"><div class="quiz-head"><b>第四章知识掌握进度</b><span id="quiz-counter">0 / 15</span></div><progress id="quiz-progress" max="15" value="0"></progress><div id="quiz-items"></div><p id="quiz-message" class="small" aria-live="polite"></p><button class="small-btn" id="quiz-reset">重置自测进度</button></div>'''
F['references']='<div class="table-wrap"><table><thead><tr><th>编号</th><th>研究资料</th><th>研究价值</th></tr></thead><tbody>'+''.join(f'<tr id="r4-{i:02}"><td>R4-{i:02}</td><td><a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(name)}</a></td><td>{esc(desc)}</td></tr>' for i,(name,url,desc) in enumerate(REFS,1))+'</tbody></table></div>'
md=(S/'chapter-04.md').read_text(); raw=subprocess.check_output(['pandoc','-f','markdown+tex_math_dollars','-t','html5','--mathml','--wrap=none'],input=md.encode()).decode()
for name, fragment in F.items():raw=raw.replace('<p>{{'+name+'}}</p>',fragment)
assert '{{' not in raw or not re.search(r'\{\{(?:fig\d+|lab\d+|scenes|quiz|references|roadmap|delivery)\}\}',raw), 'Unrendered placeholder'
soup=BeautifulSoup(raw,'html.parser'); toc=[]
# Stable section ids and readable title hierarchy.
for i,h in enumerate(soup.find_all('h2')):
 title=h.get_text(); match=re.match(r'4\.(\d+)\s',title); key='s4-'+match.group(1) if match else 'section-'+str(i);h['id']=key;toc.append((key,title))
for h in soup.find_all('h3'):
 match=re.match(r'4\.(\d+)\.(\d+)\s',h.get_text())
 if match:h['id']='s4-'+match.group(1)+'-'+match.group(2)
for node in soup.select('math[display=block]'):
 wrapper=soup.new_tag('div',attrs={'class':'math display'});node.wrap(wrapper)
for t in soup.find_all('table'):
 if not (t.parent.get('class') and any(x in t.parent.get('class',[]) for x in ['table-wrap','scene-scroll'])):
  wrapper=soup.new_tag('div',attrs={'class':'table-wrap'});t.wrap(wrapper)
for a in soup.find_all('a',href=True):
 if a['href'].startswith(('https://','http://')):a['target']='_blank';a['rel']='noopener noreferrer'
for a in soup.select('a.diagram-link'):
 im=a.img; src=im['src']; img64='data:image/svg+xml;base64,'+base64.b64encode((ROOT/src).read_bytes()).decode();im['src']=img64; a['href']='#';a.attrs.pop('target',None);a['title']='点击放大图示';a['aria-label']='放大'+im['alt']
# Hero replaces duplicated opening heading/metadata.
for node in list(soup.contents):
 if getattr(node,'name',None)=='h2':break
 node.extract()
hero='''<section class="hero"><div class="eyebrow">AI 决策模型深度研究　/　CHAPTER 04 OF 06</div><h1>第四章：决策模型的<br>行业应用与商业价值</h1><p>从 JEV 技术原理、行业应用到 Agent Harness 工程实践</p><div class="meta">研究基准日期：2026 年 11 月 30 日 · 离线交互学习版</div><div class="chapters">'''+''.join(f'<span class="{"done" if i<4 else ""}">0{i+1} · {t}</span>' for i,t in enumerate(['认知','原理','性能','业务','生态','工程']))+'</div>'+m([('可视化图示','25'),('交互实验','8'),('行业场景','30'),('学习自测','15')])+'</section>'
css=(S/'style.css').read_text();js=(S/'app.js').read_text();js+='''\nconst dialog=document.getElementById('diagram-dialog'); document.querySelectorAll('.diagram-link').forEach(a=>{a.addEventListener('click',e=>{e.preventDefault();const im=a.querySelector('img');const copy=dialog.querySelector('img');copy.src=im.src;copy.alt=im.alt;dialog.showModal()})});document.getElementById('close-diagram').onclick=()=>dialog.close();dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});'''
data={'scenes':SCENES,'quiz':QUIZ,'references':REFS};(S/'chapter-data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2));with_csv=ROOT/'assets'/'scenario-registry.csv'
with with_csv.open('w',encoding='utf-8-sig',newline='') as f: w=csv.writer(f);w.writerow(['行业','决策节点','决策类型','研究优先级']);w.writerows(SCENES)
nav=''.join(f'<a href="#{key}">{esc(title)}</a>' for key,title in toc)
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light"><title>第四章 · 决策模型的行业应用与商业价值</title><style>{css}</style></head><body><header class="topbar"><div class="brand"><b>JEV</b><span>AI 决策模型深度研究</span></div><div class="top-actions"><button id="nav-toggle" aria-expanded="false" aria-controls="sidebar">目录</button><button id="print-btn">打印 / PDF</button></div></header><div id="reading-progress"></div><aside class="sidebar" id="sidebar"><div class="eyebrow">RESEARCH HANDBOOK / 04</div><h2>行业应用与商业价值</h2><div class="chapter-index">{''.join('<span class="done"></span>' if i<4 else '<span></span>' for i in range(6))}</div><nav id="toc" aria-label="章节目录">{nav}</nav></aside><main><article>{hero}{str(soup)}<div class="footer">HTML 工程化版本 · 本地离线阅读 · 研究基准日期 2026-11-30<br>原正文最后的交付状态说明保留为历史记录；本压缩包为后续 HTML 转换成果。所有图表与交互模拟沿用原章研究证据边界。<br>第 4 章 / 共 6 章</div></article></main><button id="top-btn" title="返回顶部" aria-label="返回顶部">↑</button><dialog id="diagram-dialog"><button id="close-diagram" class="small-btn">关闭 ×</button><img alt="放大图示"></dialog><script id="chapter-data" type="application/json">{json.dumps(data,ensure_ascii=False).replace('</','<\\/')}</script><script>{js}</script></body></html>'''
(ROOT/'index.html').write_text(page,encoding='utf-8');print('Created',ROOT/'index.html',len(page),'characters')
