from pathlib import Path
import base64, json, re, html, subprocess, sys
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
import matplotlib as mpl
mpl.rcParams["savefig.transparent"]=True
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'source'; AS=ROOT/'assets';AS.mkdir(exist_ok=True)
subprocess.run([sys.executable,str(SRC/'diagrams.py')],check=True)
manifest=json.loads((ROOT/'diagrams/manifest.json').read_text()); md=MarkdownIt('commonmark',{'html':True}).enable('table')
def esc(x):return html.escape(str(x),quote=True)
def data(path):return 'data:image/svg+xml;base64,'+base64.b64encode(path.read_bytes()).decode()
def refs(s):return re.sub(r'\[(R3-\d\d)\](?!\()',lambda m:f'<a class="ref" href="#ref-{m[1]}">[{m[1]}]</a>',s)
def figure(k):
 m=manifest[k];return f'<figure class="figure" id="{k}"><div class="figure-title">{esc(m["title"])}</div><img src="{data(ROOT/m["path"])}" alt="{esc(m["title"])}"><figcaption>{esc(m["caption"])}</figcaption><div class="figure-tools"><button class="zoom" type="button">放大图表</button></div></figure>'
quiz=[('为什么 GEV-26B 不能直接当作一个普通 4B 模型部署？','4B 是标称激活参数量级，完整专家权重以及运行时开销仍然需要被管理。'),('为什么决策头参数量减少 6250 倍，不代表模型加速 6250 倍？','输出头只占整个模型计算的一部分，主干网络、注意力机制、内存访问和框架开销仍然存在。'),('比较 JEV 与 LLM 时，为什么必须增加单 Token 对照组？','避免通过让 LLM 生成不必要的长文本，人为放大专用决策模型的速度优势。'),('为什么不同 Decision Index 排行榜不能直接拼接？','任务、模型版本、计分方式、推理配置和硬件环境可能不同。'),('为什么 ECE 较低的模型不一定更优秀？','模型可能准确率很低，只是对自己的错误概率表达得相对准确。'),('Risk-Coverage 曲线解决什么问题？','衡量在特定错误风险约束下，系统能够自动处理多少比例的请求。'),('批量平均 2.5 ms 每个决策，是否意味着用户响应延迟为 2.5 ms？','不是。批量平均计算成本与单次请求的端到端响应时间是不同的指标。'),('为什么量化后需要重新验证决策阈值？','即使分类标签不变，概率分布也可能变化，从而影响自动执行和升级比例。'),('为什么开启 System 2 不一定提升准确率？','深度思考可能引入额外错误，甚至覆盖 System 1 原本正确的结果。'),('为什么实时业务特别需要关注 P95？','少数慢路径请求可能形成长尾延迟，影响真实用户体验。'),('什么是单位成功任务成本？','系统总成本除以成功完成的业务任务数量，能够体现错误和返工带来的经济影响。'),('本章自主实验是否已经证明 JEV 优于 BERT 和 LLM？','没有。当前实测主要是轻量模型、孤立输出头及合成数据蒸馏，完整真实语义对照尚未完成。'),('为什么模型注册中心应该保留 null 指标？','没有实际评测的数据应该保留为未知，避免将公开排行榜或理论估算错误地当作自主实测结果。'),('企业选型最终应该追求什么？','在满足业务准确率、风险和服务等级要求的前提下，采用最低合理计算成本的技术方案。')]
(SRC/'quiz.json').write_text(json.dumps([dict(question=q,answer=a) for q,a in quiz],ensure_ascii=False,indent=2))
def ctl(k,label,typ,initial,lo=None,hi=None,step=None,unit='',options=None,full=False):
 id=f'control-{current}-{k}';attrs=f'id="{id}" data-key="{k}" data-initial="{initial}" data-unit="{esc(unit)}"';out=f'<output data-for="{k}" for="{id}"></output>' if typ=='range' else ''
 if typ=='select':
  inp=f'<select {attrs}>'+''.join(f'<option value="{v}" {"selected" if str(v)==str(initial) else ""}>{esc(t)}</option>' for v,t in options)+'</select>'
 else:inp=f'<input type="{typ}" {attrs} value="{initial}" min="{lo}" '+(f'max="{hi}" ' if hi is not None else '')+f'step="{step}">'
 return f'<div class="control{" full" if full else ""}"><label for="{id}">{esc(label)}{out}</label>{inp}</div>'
def lab(num,title,controls,note,intro=''):
 return f'<section class="lab" id="lab-{num}" data-lab="{num}"><div class="lab-head"><span class="labtag">INTERACTIVE LAB 3-0{num}</span><button class="reset" type="button">恢复默认</button></div><h4>实验 3-{num}：{title}</h4>'+ (f'<p class="lab-note">{intro}</p>' if intro else '')+f'<div class="controls">{"".join(controls)}</div><div class="lab-results" aria-live="polite"></div><div class="lab-note">{note}</div></section>'
current=1
labs={1:lab(1,'模型权重与理论读取时间',[ctl('p','模型参数量','select',9,options=[(.1443,'144M'),(.8,'0.8B'),(4,'4B'),(9,'9B'),(26,'26B')]),ctl('bits','权重精度','select',16,options=[(16,'16-bit'),(8,'8-bit'),(4,'4-bit')]),ctl('bw','假设有效内存带宽','range',200,50,2000,50,' GB/s',full=True)],'这是理想化的全部权重读取估算，不是模型请求延迟预测。实际 MoE 可能仅访问部分专家，硬件缓存及批处理也会改变数据读取量。')}
current=2;labs[2]=lab(2,'自动执行阈值模拟器',[ctl('tau','自动决策最低置信度','range',90,50,100,1,'%',full=True)],'这是阈值策略教学实验。实际企业必须使用独立验证集确定阈值，并在测试集上重新评估风险。','1000 条假设业务请求，置信度与实际正确率按六组分布。')
current=3;labs[3]=lab(3,'共享上下文与联合问题计算',[ctl('state','共享业务状态 Token 数','range',1000,100,5000,100,full=True),ctl('q','单个问题 Token 数','range',100,20,500,20,full=True),ctl('n','决策问题数量','range',10,1,30,1,full=True)],'仅计算输入长度，不是实际 FLOPs 或延迟加速比。注意力计算复杂度、模板开销、前缀缓存以及问题干扰都会影响真实收益。')
current=4;labs[4]=lab(4,'企业决策成本模拟器',[ctl('daily','每日决策请求量','range',100000,1000,1000000,1000,full=True),ctl('in','每次输入 Token 数','range',1000,100,10000,100,full=True),ctl('out','LLM 每次输出 Token 数','range',100,1,1000,1,full=True),ctl('jev','Jev 输入单价（$/百万）','number',.042,0,None,.001),ctl('llmin','LLM 输入单价（$/百万）','number',.2,0,None,.001),ctl('llmout','LLM 输出单价（$/百万）','number',.8,0,None,.001),ctl('fx','美元折算人民币（假设）','number',7.2,0,None,.01),ctl('esc','升级到 LLM 的请求比例','range',20,0,100,1,'%',full=True)],'不包含人工审核、模型错误、开发、运维与业务执行成本。假设升级请求使用与直接 LLM 方案相同的输入输出长度，实际升级请求可能更长。','每月按 30 天计算。初始 Jev 单价取原章公开报价，其余单价与汇率是假设值。')
current=5;labs[5]=lab(5,'API 与私有化部署盈亏平衡',[ctl('fixed','私有化每月固定费用（美元）','number',500,0,None,1,full=True),ctl('api','API 单次决策成本（美元）','number',.000042,0,None,.000001),ctl('var','自建单次可变成本（美元）','number',.00001,0,None,.000001)],'500 美元固定成本和自建可变成本均为教学假设，不是实际 GPU 租赁报价。假设服务容量充足，且两种方案业务质量相同。')
current=6;labs[6]=lab(6,'混合决策长尾延迟模拟器',[ctl('fast','快速决策耗时','range',50,10,300,10,' ms',full=True),ctl('slow','深度思考追加耗时','range',5000,500,20000,500,' ms',full=True),ctl('rate','升级至慢路径比例','range',10,0,100,1,'%',full=True)],'简化为两个固定延迟点的概率模型，不计网络、并发和排队。实际延迟分布会更加复杂。')
quiz_html='<section class="lab" id="quiz"><div class="quiz-head"><span>第三章知识掌握进度</span><span id="quiz-count">0/14</span></div><div class="meter"><span id="quiz-bar" style="width:0"></span></div>'+''.join(f'<div class="quiz-item"><label><input type="checkbox"><span>{i+1}. {esc(q)}</span></label><details><summary>查看答案</summary><div class="quiz-answer">{esc(a)}</div></details></div>' for i,(q,a) in enumerate(quiz))+'<button id="quiz-reset" type="button">重置学习进度</button></section>'
chapters=['发展历史与技术定位','底层架构与训练机制','参数规模、性能评测与模型选型','行业应用与商业价值','开源生态与真实项目拆解','Agent Harness 工程实践']
chapter_html='<div class="chapter-list">'+''.join(f'<div class="{"done" if i<3 else ""}"><b>{"✓" if i<3 else f"0{i+1}"}</b><span>{esc(t)}</span></div>' for i,t in enumerate(chapters))+'</div>'
filelinks='<div class="filelinks"><a href="labs/benchmark.py" download>实验源码 benchmark.py</a><a href="labs/results.json" download>原章报告数据 results.json</a></div><p class="packnote">本次网页整理说明：原始实验文件未挂载到当前环境，源码从上一轮可见代码重建；results.json 为原章报告值整理，不是原始日志。新运行记录另存，不替换原章正文中的数值。<a href="labs/rerun-results.json">查看本次复跑结果</a>。</p>'
raw=(SRC/'chapter03.md').read_text();raw=raw[raw.index('## 本章导读'):]
formula_count=0
def mathreplace(m):
 global formula_count
 formula_count+=1;latex=m.group(1);p=AS/f'formula-{formula_count:02d}.svg';math_to_image('$'+latex+'$',p,format='svg',dpi=144,color='#243447',prop=FontProperties(size=19));return f'\n<div class="formula" data-latex="{esc(latex)}"><img src="{data(p)}" alt="{esc(latex)}"></div>\n'
raw=re.sub(r'^\$\$(.*?)\$\$$',mathreplace,raw,flags=re.M)
for i in range(1,29):raw=raw.replace('{{FIG%02d}}'%i,figure(f'fig{i:02d}'))
for k in manifest:
 if k.startswith('extra_'):raw=raw.replace('{{'+k.upper()+'}}',figure(k))
for i,h in labs.items():raw=raw.replace('{{LAB%d}}'%i,h)
raw=raw.replace('{{QUIZ}}',quiz_html).replace('{{CHAPTERS}}',chapter_html).replace('{{LABFILES}}',filelinks)
raw=refs(raw)
assert '{{' not in raw
soup=BeautifulSoup(md.render(raw),'html.parser')
# Anchor references in bibliography, headings and wrapping tables
for tr in soup.select('tr'):
 td=tr.find('td');
 if td and re.fullmatch(r'R3-\d\d',td.get_text(strip=True)):tr['id']='ref-'+td.get_text(strip=True)
for t in list(soup.find_all('table')):
 if not (t.parent.name=='div' and 'table-wrap' in t.parent.get('class',[])):
  d=soup.new_tag('div',attrs={'class':'table-wrap'});t.wrap(d)
sections=[];current_group=None;counts={}
for h in soup.find_all(['h2','h3','h4']):
 if h.parent!=soup:continue
 title=h.get_text(strip=True);match=re.match(r'^(3\.\d+(?:\.\d+)?)',title)
 if match:id='sec-'+match[1].replace('.','-')
 elif h.name=='h2':id={'本章导读':'intro','本章附录':'appendix','从第三章进入第四章':'next'}.get(title,'section-'+str(len(sections)))
 else:id=(current_group['id'] if current_group else 'intro')+'-sub-'+str(counts.get(current_group['id'] if current_group else 'intro',0)+1);counts[current_group['id'] if current_group else 'intro']=counts.get(current_group['id'] if current_group else 'intro',0)+1
 h['id']=id
 if h.name=='h2':current_group={'id':id,'title':title,'subs':[]};sections.append(current_group)
 elif current_group and h.name=='h3':current_group['subs'].append((id,title))
toc=''
for s in sections:
 toc+=f'<a data-section="{s["id"]}" href="#{s["id"]}">{esc(s["title"])}</a>'
 if s['subs']:toc+='<details class="toc-group"><summary>小节目录</summary><div class="toc-sub">'+''.join(f'<a href="#{id}">{esc(t)}</a>' for id,t in s['subs'])+'</div></details>'
strip=''.join(f'<div class="{"complete" if i<2 else "current" if i==2 else ""}">{"✓" if i<2 else f"0{i+1}"}<br>{t}</div>' for i,t in enumerate(['认知','原理','性能','业务','生态','工程']))
css=(SRC/'style.css').read_text();js=(SRC/'interactions.js').read_text()
page=f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>第三章 | AI 决策模型深度研究</title><style>{css}</style></head><body><header><div class="brand"><span class="mark">J</span><span>AI 决策模型深度研究 <span style="color:var(--muted);font-weight:400"> / 03</span></span></div><div class="header-tools"><button class="mobile-menu" id="menu">目录</button><button id="theme">深色</button><button onclick="window.print()">打印</button></div></header><div id="reading-progress" class="reading-progress"></div><div class="layout"><aside id="sidebar" class="sidebar"><button id="menu-close" class="toc-mobile-close">关闭</button><div class="eyebrow">CHAPTER 03 / 06</div><div class="side-title">本章目录</div><nav class="toc">{toc}</nav></aside><main><section class="hero"><div class="eyebrow">CHAPTER 03 · PERFORMANCE & SELECTION</div><h1>决策模型的参数规模、<br>性能评测与工程选型</h1><p>从 JEV 技术原理、行业应用到 Agent Harness 工程实践</p><div class="chapter-strip">{strip}</div><div class="hero-meta"><span>2026 年 11 月 30 日</span><span>28 张编号图表</span><span>6 个交互实验</span><span>14 道自测题</span></div></section><article class="doc">{soup}</article><div class="foot">AI 决策模型深度研究 · 第三章 · 离线学习版</div></main><aside class="rightbar"><div class="sidecard"><h4>本章速览</h4><div class="stat"><span>编号图表</span><b>28</b></div><div class="stat"><span>交互实验</span><b>6</b></div><div class="stat"><span>研究债务</span><b>20</b></div><div class="stat"><span>知识自测</span><b id="side-quiz">0/14</b></div><div class="meter"><span id="side-quiz-bar" style="width:0"></span></div></div><div class="sidecard"><h4>交互实验</h4>{''.join(f'<a href="#lab-{i}">3-{i} · {t}</a>' for i,t in enumerate(['权重读取时间','自动执行阈值','联合问题计算','企业 API 成本','部署盈亏平衡','混合决策延迟'],1))}<a href="#quiz">知识自测 →</a></div><div class="sidecard"><h4>工程资产</h4><a href="labs/benchmark.py" download>实验源码</a><a href="labs/results.json" download>原章报告值</a><a href="source/chapter03.md" download>Markdown 源文</a><a href="#sec-3-11">研究债务与勘误</a><p>完全离线阅读；参考资料外链需要联网。</p></div></aside></div><div class="lightbox" id="lightbox" role="dialog" aria-label="图表放大"><button id="close-lightbox">关闭 ×</button><img alt="放大图表"></div><script>{js}</script></body></html>'''
(ROOT/'index.html').write_text(page)
(ROOT/'source/build-info.json').write_text(json.dumps({'figures':len(manifest),'numbered_figures':28,'formulas_svg':formula_count,'formula_text':len(soup.select('.formula-text')),'interactive_labs':len(labs),'quiz_questions':len(quiz),'sections':len(sections)},ensure_ascii=False,indent=2))
print('built',len(page),'chars',formula_count,'formulas')
