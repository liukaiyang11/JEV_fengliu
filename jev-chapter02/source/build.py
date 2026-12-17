from pathlib import Path
import re, html, base64, json, subprocess, sys, math
import mistune
from bs4 import BeautifulSoup
import matplotlib
matplotlib.use('Agg')
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'source'; AS=ROOT/'assets'; FORM=AS/'formulas'; FORM.mkdir(exist_ok=True)
subprocess.run([sys.executable,str(SRC/'diagrams.py')],check=True)
text=(SRC/'chapter02.md').read_text()
# All images and scripts are embedded so index.html works even without its sibling files.
def data_uri(p):return 'data:image/svg+xml;base64,'+base64.b64encode(p.read_bytes()).decode()
fig_names=['生成式模型与类型化决策模型','自然语言如何变成隐藏状态矩阵','客户表达与候选动作之间的语义关联','决策问题与隐藏状态读取位置','决策请求的完整转换链路','语言模型输出头与决策头的参数结构','隐藏状态到候选动作概率的计算','24 个决策槽位的分区结构','固定类别与动态候选槽位','LLM 与 JEV 推理时间轴','三种决策推理实现路径','多问题决策的三种计算策略','类型化决策模型训练全链路','通用决策数据集的组成设计','教师模型与学生模型的知识蒸馏','冻结主干网络与 LoRA 增量训练','正确类别概率与交叉熵损失的关系','相同分类损失，不同等级偏差','可靠性图与置信度校准','AutoTrust JEV-9B 双模式架构','MoE 混合专家网络的基本机制','多模态决策模型的通用架构','两种注意力掩码对比','Decision Head 与 Span Head 协同','自适应快慢决策机制','JEV 类决策模型完整技术全景图']
labtitles=[('输出头参数量计算器','只比较输出头矩阵参数，不等于整模型推理加速比。'),('Choice 的 Logits → Softmax','只模拟数学计算。所有选项错误时仍可能出现高概率，须设置拒绝判断路径。'),('LoRA 可训练参数量计算','这里计算单个方形线性层，不代表整个模型训练显存比例。'),('知识蒸馏与 KL 散度模拟','教师概率固定；散度越小，分布越接近，但不代表教师一定正确。'),('Temperature 如何改变概率分布？','固定 Logits：[1.1, 3.2, 0.6, −0.4]。正温度缩放不改变最大概率选项。'),('自适应决策与概率融合模拟器','线性概率融合为教学设计，不是 GEV 官方算法复现。'),('本地模型权重内存估算器','仅为十进制权重理论值；还需操作系统、缓存、量化及框架内存。70% 为教学预警线。')]
quiz=[('为什么预训练语言模型可以改造成决策模型？','主干已具备语义表示能力，通过任务编码、专用决策头及训练目标将隐藏状态转换成候选概率。'),('Decision Template 的主要作用是什么？','将 State、Question、候选选项等转换为模型输入序列，并组织决策结果读取位置。'),('4096 维隐藏状态、24 槽位线性决策头包含多少参数？','4096 × 24 + 24 = 98,328 个参数（包含偏置）。'),('为什么 JEV 的决策头很小，但模型整体仍然很大？','语义理解主要由数十亿参数的预训练主干承担，决策头仅为读出组件。'),('Noul 与 Sigmoid 之间是什么关系？','二元 Softmax 的正类概率等于两 Logits 差值经过 Sigmoid 后的结果。'),('一次 API 请求多个问题，就一定只需要一次前向传播吗？','不一定。可能逐问题处理、批量处理或联合序列计算。'),('为什么知识蒸馏需要保留教师的完整概率分布？','分布包含候选项相对判断的信息，硬标签只保留被选类别。'),('LoRA 为什么能够减少可训练参数？','冻结原始权重，以低秩矩阵表示增量更新。'),('KL 散度与 RPS 分别解决什么问题？','KL 匹配概率分布，RPS 衡量有顺序的等级预测偏差。'),('温度缩放是否会改变最大概率类别？','正温度缩放不改变排序，但会改变概率分布集中程度。'),('MoE 的激活参数量能否直接用于估算模型完整内存？','不能，未被激活的专家权重仍可能需要驻留或管理。'),('为什么自适应决策不能只依赖最高概率？','模型可能过度自信，还须考虑候选差距、分布外任务、复杂度、风险与权限。')]
formula_meta=[]; htmlblocks={}; mdblocks={}
def block(h,md):
 k=f'@@BLOCK{len(htmlblocks):03d}@@';htmlblocks[k]=h;mdblocks[k]=md;return k

def repl_formula(m):
 latex=m.group(1).strip();num=len(formula_meta)+1;p=FORM/f'eq-{num:02d}.svg'
 # mathtext portable subset; original TeX remains in source and accessible alt text.
 safe=latex.replace(r'\Vert',r'\|').replace(r'\mathbf{1}',r'\mathbf{1}')
 math_to_image('$'+safe+'$',p,prop=FontProperties(size=17),dpi=160,format='svg',color='#20354b')
 # Remove the opaque Matplotlib background so formulas blend into both themes.
 p.write_text(re.sub(r'<g id="patch_1">.*?</g>', '', p.read_text(), count=1, flags=re.S))
 formula_meta.append({'id':num,'latex':latex,'file':str(p.relative_to(ROOT))})
 h=f'<div class="formula" id="eq-{num:02d}"><img alt="{html.escape(latex,quote=True)}" src="{data_uri(p)}" loading="lazy"></div>'
 return block(h,m.group(0))
text2=re.sub(r'^\$\$(.*?)\$\$$',repl_formula,text,flags=re.M)

def repl_marker(m):
 typ,val=m.group(1),m.group(2)
 if typ in ('FIG','LABFIG'):
  if typ=='FIG':name=f'fig-{val}';caption=f'图 2-{int(val)}：{fig_names[int(val)-1]}'
  else:name=f'lab-{val}';caption=f'Lab {val} · 实验架构'
  p=AS/'diagrams'/f'{name}.svg';uri=data_uri(p);cap=html.escape(caption)
  h=f'<figure id="{name}"><img src="{uri}" alt="{cap}" loading="lazy"><figcaption><span>{cap} · 点击放大查看</span><a class="btn" href="{uri}" download="{name}.svg">SVG</a></figcaption></figure>'
  return block(h,f'![{caption}](../assets/diagrams/{name}.svg)\n\n*{caption}*')
 if typ=='LAB':
  i=int(val);title,note=labtitles[i-1];button=('<button type="button" class="btn reset small-btn">观察均匀概率分布</button>' if i==2 else '<button type="button" class="btn reset small-btn">让学生匹配教师概率</button>' if i==4 else '')
  h=f'<section class="lab" id="lab-{i}"><div class="lab-head"><div class="lab-kicker">INTERACTIVE LAB · 2-{i}</div><h4>实验 2-{i}：{title}</h4></div><div class="lab-body"><div class="controls"></div><div class="results" aria-live="polite"></div>{button}<p class="note">{note}</p></div></section>'
  return block(h,f'**实验 2-{i}：{title}**（交互版见 index.html）\n\n{note}')
 if typ=='CODE':
  code=(ROOT/'labs'/val).read_text();return block('<pre><code class="language-python">'+html.escape(code)+'</code></pre>',f'```python\n{code}```')
 raise ValueError(typ)
text2=re.sub(r'^\[\[(FIG|LABFIG|LAB|CODE):([^\]]+)\]\]$',repl_marker,text2,flags=re.M)
result=(SRC/'lab02-output.txt').read_text().strip();result_h='<div class="result-card"><strong>本次实际执行结果 · Lab 02</strong><p>合成数据教师函数拟合，不代表真实业务准确率。</p><pre><code>'+html.escape(result)+'</code></pre></div>'
text2=text2.replace('[[RESULTS]]',block(result_h,'**本次实际执行结果（合成数据）**\n\n```text\n'+result+'\n```'))
quiz_h='<section class="lab" id="quiz"><div class="lab-head"><div class="lab-kicker">KNOWLEDGE CHECK</div><h4>第二章 · 12 道知识自测</h4></div><div class="lab-body"><div class="quiz-top"><span>知识掌握进度</span><span id="quiz-count">0/12</span></div><div class="track"><i id="quiz-bar" style="width:0%"></i></div>'
for i,(q,a) in enumerate(quiz,1):quiz_h+=f'<div class="quiz-row"><label><input type="checkbox"><span>{i}. {html.escape(q)}</span></label><details><summary>查看答案</summary><p>{html.escape(a)}</p></details></div>'
quiz_h+='<button type="button" class="btn small-btn" id="quiz-reset">重置学习进度</button><p class="note">勾选进度将保存在当前浏览器（如果本地存储可用）。</p></div></section>'
text2=text2.replace('[[QUIZ]]',block(quiz_h,'\n\n'.join(f'{i}. **{q}**\n\n   答案：{a}' for i,(q,a) in enumerate(quiz,1))))
# Make a portable Markdown edition with all figures and code, keeping source template separate.
md=text2
for k,v in mdblocks.items():md=md.replace(k,v)
(SRC/'chapter02-expanded.md').write_text(md,encoding='utf-8')
(SRC/'formula-index.json').write_text(json.dumps(formula_meta,ensure_ascii=False,indent=2))
# Remove duplicated Markdown title/subtitle from the article (hero provides these).
text2=re.sub(r'^# [^\n]+\n\n\*[^\n]+\*\n\n','',text2,count=1)
renderer=mistune.create_markdown(escape=True,plugins=['table'])
rendered=renderer(text2)
for k,v in htmlblocks.items():rendered=rendered.replace('<p>'+k+'</p>',v)
assert '@@BLOCK' not in rendered
soup=BeautifulSoup(rendered,'html.parser')
headings=[];subcount=0
for i,h in enumerate(soup.find_all(['h2','h3'])):
 t=h.get_text();m=re.match(r'2\.(\d+)(?:\.(\d+))?',t)
 if m:hid='s2-'+m.group(1)+('-'+m.group(2) if m.group(2) else '')
 else:hid='intro' if t=='本章导读' else 'appendix-'+str(i) if t.startswith('附录') else 'next-chapter'
 h['id']=hid
 if h.name=='h2':headings.append((hid,t))
for tb in soup.find_all('table'):
 wrap=soup.new_tag('div',attrs={'class':'tablewrap','tabindex':'0','role':'region','aria-label':'技术对照表'});tb.wrap(wrap)
for pre in soup.find_all('pre'):
 code=pre.find('code');language='text'
 if code and code.get('class'):language=code['class'][0].replace('language-','')
 wrap=soup.new_tag('div',attrs={'class':'codebox'});pre.wrap(wrap)
 bar=soup.new_tag('div',attrs={'class':'codebar'});span=soup.new_tag('span');span.string=language.upper();btn=soup.new_tag('button',attrs={'class':'copy','type':'button'});btn.string='复制代码';bar.append(span);bar.append(btn);pre.insert_before(bar)
for a in soup.find_all('a',href=True):
 if a['href'].startswith('https:'):a['target']='_blank';a['rel']='noopener noreferrer'
nav=''.join(f'<a href="#{id}">{html.escape(t)}</a>' for id,t in headings)
road=''.join(f'<div class="road-item {"complete" if i==0 else "current" if i==1 else ""}"><i>{"✓" if i==0 else f"0{i+1}"}</i>{s}</div>' for i,s in enumerate(['发展历史与技术定位','底层架构与训练机制','参数规模、性能与选型','行业应用与商业价值','开源生态与真实项目','Agent Harness 工程实践']))
steps=''.join(f'<span class="{"on" if i<2 else ""}">{s}</span>' for i,s in enumerate(['认知','原理','性能','业务','生态','工程']))
css=(SRC/'style.css').read_text();js=(SRC/'interactions.js').read_text()
page=f'''<!DOCTYPE html><html lang="zh-CN" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="AI 决策模型深度研究 · 第二章：JEV 底层架构与训练机制"><title>第二章 · JEV 底层架构与训练机制</title><style>{css}</style></head><body><header><button class="btn" id="menu" type="button" aria-expanded="false" aria-label="打开目录">☰ 目录</button><div class="brand"><div class="mark">JEV</div><div>AI 决策模型深度研究<small>DECISION MODEL RESEARCH</small></div></div><span class="header-meta">CHAPTER 02 / 06　·　已读 <span id="progress-text">0%</span></span><button class="btn" id="theme" type="button">深色</button></header><div id="progress" aria-hidden="true"></div><div class="layout"><aside class="sidebar" aria-label="章节导航"><p class="eyebrow">学习路线 / ROADMAP</p><div class="road">{road}</div><p class="eyebrow">第二章目录 / CONTENTS</p><nav class="nav">{nav}</nav></aside><main><section class="hero"><div class="hero-kicker">CHAPTER 02 / 06 · MODEL ARCHITECTURE</div><h1>JEV 底层架构与训练机制</h1><p>从 Transformer 主干、决策头、知识蒸馏到概率校准与自适应快慢决策</p><div class="meta"><span>研究日期：2026.11.30</span><span>26 张正文图 + 2 张实验图</span><span>{len(formula_meta)} 个公式</span><span>7 个交互实验 · 12 道自测</span></div><div class="chapter-steps">{steps}</div></section><article class="content">{str(soup)}</article><div class="footer">第二章 · 独立离线学习手册　|　图示、公式、交互全部内嵌　|　原始资料与模型版本边界见附录 D</div></main><aside class="rightbar" aria-label="当前小节导航"><p class="eyebrow">ON THIS PAGE</p><div class="section-label" id="sub-title">本章导读</div><nav class="nav" id="subnav"></nav><div class="tip">阅读提示：架构图点击可放大，支持 SVG 导出；公式采用矢量排版；交互实验仅用于教学模拟。</div></aside></div><dialog id="zoom"><div class="row"><b id="zoom-title">架构图</b><button type="button" class="btn" id="zoom-close">关闭 ×</button></div><img id="zoom-img" alt=""></dialog><script>{js}</script></body></html>'''
(ROOT/'index.html').write_text(page,encoding='utf-8')
print('Build:',len(page),'characters;',len(formula_meta),'formulas;',len(headings),'sections')
