"""Build the offline chapter. Requires Python 3.10+, pandoc and beautifulsoup4."""
from pathlib import Path
import subprocess,re
from html import escape as E
from bs4 import BeautifulSoup
import diagrams
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'source'; ASSETS=ROOT/'assets'
diagrams.build()
# The text source is kept separately; all assets and styles are embedded in the final HTML.
markdown=(SRC/'chapter01.md').read_text(encoding='utf-8')
fragment=subprocess.run(['pandoc','-f','markdown+tex_math_dollars+raw_html','-t','html5','--mathml','--no-highlight'],input=markdown,text=True,capture_output=True,check=True).stdout
captions={
'fig01':'业务流程示例，并非必须进行六次模型调用。实际系统可以合并判断，也可以使用规则直接执行部分节点。',
'fig02':'概率为教学示例。部分决策模型支持单次前向计算，部分采用多阶段处理，不能将此图视为所有模型的统一实现。',
'fig03':'按照代表性技术出现或普及的时期划分，各技术路线长期并行发展。',
'fig04':'时间线与研究日期沿用原章，参考资料见本章附录 C。',
'fig05':'这里描述的是功能抽象。不同模型的实际计算结构不完全相同。',
'fig06':'示意曲线，并非任何具体模型的实际评测数据。',
'fig07':'算法归属示意图。JEV 与 LLM 的能力可以重叠，部分开放权重决策模型直接复用 LLM 主干网络；并非两个完全互斥的集合。',
'fig08':'参考开放权重 JEV 类模型的实现进行抽象，并不是 TypeSafe 原版 Jev 的内部架构图。',
'fig09':'概念定位图，不是量化评测。不同规模、训练方式和任务下的实际能力可能发生重叠或逆转。',
'fig10':'本系列提出的系统级研究架构，不是某个模型的官方内部架构图。',
'fig11':'','fig12':'示意数据。重排序分数不一定是概率，也不一定需要归一化。',
'fig13':'一种可能的组合架构，不代表现有 JEV 已经具备完整世界建模能力。',
'fig14':'系统协同关系示意，各模块均为可选组件，并非决策模型的必要依赖。',
'fig15':'本系列的贯穿案例与目标架构，尚未完成真实模型部署和业务验证。',
'fig16':'优先级为本系列的研究安排，并非市场成熟度排名，也不代表这些领域均已有规模化 JEV 商业部署。',
'fig17':'候选技术初筛方法，并非排他性决策树。复杂任务可同时采用多种技术。',
'choice':'推荐部门：财务与支付。教学模拟数据，并非实际 API 测试结果。',
'score':'假设概率分布，所有等级概率之和为 100%。',
'params':'横轴采用对数刻度，以同时展示百万级与百亿级模型。B 表示十亿参数。不同模型的架构、激活参数量、量化方式不同，参数规模不能直接换算成速度。',
'bert':'',
'sales_probs':'推荐动作：创建跟进任务。仍需验证联系授权、具体跟进时间和业务权限。这里的所有概率均为教学构造，尚未调用真实模型。',
'benchmark':'同一公开评测项目中的部分条目，非全行业排名。来源：<a href="#r09">LocalLLaMA/typed-decisions</a>。不同条目存在模型版本、调用接口、请求组织方式等差异，不能视为严格受控实验。'
}
import base64
components={}
for key,caption in captions.items():
    svg=(ASSETS/(key+'.svg')).read_text(encoding='utf-8'); title=BeautifulSoup(svg,'xml').find('title').text
    encoded=base64.b64encode(svg.encode()).decode()
    svg=svg.replace('id="arrow"',f'id="arrow-{key}"').replace('url(#arrow)',f'url(#arrow-{key})')
    components[key]=f'<figure class="visual" id="{key}"><h4>{E(title)}</h4><div class="svg-wrap">{svg}</div>{f"<figcaption>{caption}</figcaption>" if caption else ""}<div class="figure-tools"><button type="button" data-zoom="{key}">放大查看</button><a download="{key}.svg" href="data:image/svg+xml;base64,{encoded}">保存 SVG</a></div></figure>'

def panel(title,body,note=''):
    return f'<section class="panel">{f"<h4>{title}</h4>" if title else ""}{body}{f"<div class=note>{note}</div>" if note else ""}</section>'
def mini(title,body,kicker=''):
    return f'<div class="mini">{f"<div class=kicker>{kicker}</div>" if kicker else ""}<strong>{title}</strong>{body}</div>'
def grid(*parts):return '<div class="grid2">'+''.join(parts)+'</div>'
components['chapter_progress']=f'<section class="panel"><div class="kicker">CHAPTER 01 / 06　　研究基准日期：2026 年 11 月 29 日</div><div class="chapters">'+''.join(f'<div class="chapter {"current" if i==0 else ""}"><span>0{i+1}</span>{t}</div>' for i,t in enumerate(['认知','原理','性能','业务','生态','工程']))+'</div></section>'
components['families']=panel('',grid(mini('Jev · TypeSafe AI','<p>提出 System One Model 产品定位。</p><div class="small-note">商业托管模型</div>','原始商业模型'),mini('JEV / GEV · AutoTrust AI Lab','<p>基于已有基础模型开发专用决策能力。</p><div class="small-note">可研究、可部署的模型</div>','独立开放权重实现')))
components['systems']=panel('',grid(mini('System 1 · 快速、直觉式判断','<p>识别熟悉模式<br>快速选择动作<br>较低思考开销<br>适合高频任务</p><div class="note">例如：识别客户退款意图。</div>'),mini('System 2 · 缓慢、审慎式思考','<p>复杂逻辑推理<br>多步骤分析<br>探索未知方案<br>更高计算预算</p><div class="note">例如：分析企业复杂财务异常。</div>')))
components['reward']=panel('奖励模型的典型任务','<p>用户问题：我的订单被重复扣款怎么办？</p>'+grid(mini('回答 A','<p>我们先核查支付记录，再根据退款规则处理。</p><div class="kicker">奖励评分</div><span class="big">0.92</span>'),mini('回答 B','<p>请重新支付一次，系统可能会自动退款。</p><div class="kicker">奖励评分</div><span class="big">0.21</span>')),'模拟评分，用于解释奖励模型的作用。')
components['governance']=panel('模型判断与业务执行的职责隔离',grid(mini('模型层','<p>理解业务语义<br>预测候选动作<br>评价结果<br>输出置信度</p>'),mini('软件治理层','<p>检查真实状态<br>验证业务规则<br>控制操作权限<br>执行及审计</p>')))
def range_field(id,label,min,max,step,value,unit=''):
    return f'<div class="field"><label class="range-label" for="{id}"><span>{label}</span><output id="{id}-v" for="{id}">{value}{unit}</output></label><input type="range" id="{id}" min="{min}" max="{max}" step="{step}" value="{value}"></div>'
def radio(name,value,label,checked=False):return f'<label class="option"><input type="radio" name="{name}" value="{value}" {"checked" if checked else ""}><span>{label}</span></label>'
def check(id,label,checked=False):return f'<label class="option"><input type="checkbox" id="{id}" {"checked" if checked else ""}><span>{label}</span></label>'
def metric(id,label,initial,bar=None):
    bar_html=f'<div class="track"><span id="{bar}" class="{"teal" if bar=="decision-bar" else ""}"></span></div>' if bar else ''
    return f'<div class="metric"><small>{label}</small><b id="{id}">{initial}</b>{bar_html}</div>'

def lab(id,title,body,note):return f'<section class="lab" id="{id}"><div class="kicker">INTERACTIVE LAB · 交互式实验</div><h4>{title}</h4>{body}<div class="note">{note}</div></section>'
components['lab1']=lab('lab1','实验 1-1：置信度与业务风险如何影响决策',range_field('confidence','模型决策置信度',0,100,1,92,'%')+range_field('threshold','自动执行阈值',50,99,1,85,'%')+'<div class="field"><strong>业务风险等级</strong><div class="options">'+radio('risk','low','低风险',True)+radio('risk','medium','中风险')+radio('risk','high','高风险')+'</div></div><div class="result" aria-live="polite"><div class="kicker">当前业务策略结果</div><div class="result-title" id="lab1-title">自动执行</div><p id="lab1-desc">模型判断满足当前阈值，且动作风险较低。</p></div>','这是业务策略模拟器，不包含真实模型推理。阈值仅用于教学。')
components['lab2']=lab('lab2','实验 1-2：减少自回归生成能节省多少时间？','<p class="note">假设两类模型主干计算开销相同，不计网络、排队和工具执行时间。</p>'+range_field('prefill','主干网络计算耗时',10,300,5,60,' ms')+range_field('tokens','LLM 输出 Token 数量',1,200,1,40)+range_field('per-token','每个追加 Token 解码耗时',1,30,1,8,' ms')+range_field('head-time','决策头计算与处理耗时',1,30,1,3,' ms')+'<div class="result" aria-live="polite"><div class="metrics">'+metric('llm-time','生成式 LLM','380 ms','llm-bar')+metric('decision-time','直接决策模型','63 ms','decision-bar')+'</div><div class="field"><div class="kicker">模拟加速比（LLM 耗时 / 决策模型耗时）</div><div class="result-title" id="speedup">6.03×</div></div></div>','理论计算器，并非真实硬件测试。将 LLM 输出 Token 数量调整到 1，可以观察两种机制的速度差距如何缩小。这里将首词元相关计算近似归入主干计算，未单独建模。')
components['lab3']=lab('lab3','实验 1-3：双系统架构的收益模拟',range_field('requests','业务请求数量',100,10000,100,1000,' 次')+range_field('escalation','需要升级至 LLM 的比例',0,100,5,20,'%')+range_field('fast-ms','System 1 单次耗时',20,500,10,80,' ms')+range_field('slow-ms','System 2 单次耗时',200,5000,100,1000,' ms')+'<div class="result metrics" aria-live="polite">'+metric('all-llm','全部使用 LLM · 平均单次耗时','1,000 ms')+metric('hybrid-time','混合决策架构 · 平均单次耗时','280 ms')+metric('saved-calls','减少的 LLM 调用次数','800')+metric('latency-change','平均延迟变化','降低 72.0%')+'</div>','假设每个请求先执行一次快速决策，升级请求再额外调用一次 LLM。不考虑并发、缓存、重试、误判和网络延迟。')
components['lab4']=lab('lab4','实验 1-4：AI 决策模型选型助手','<strong>主要输入数据类型</strong>'+radio('task-input','numeric','结构化数据、数值特征')+radio('task-input','semantic','自然语言、图像等语义数据',True)+ '<div class="result">'+check('fixed-rules','可以通过明确的确定性规则解决任务')+check('dynamic-labels','业务类别或候选动作经常变化',True)+check('generation','需要复杂推理或生成开放式内容')+check('high-frequency','属于高频调用，对响应延迟较敏感',True)+check('high-risk','涉及资金、权限或高风险业务动作')+'</div><div class="result" aria-live="polite"><div class="kicker">建议优先验证的技术路线</div><div class="result-title" id="lab4-title">JEV / GEV / 零样本分类模型</div><p id="lab4-desc">运行时动态候选类别和语义判断是类型化决策模型值得探索的典型场景。</p><div id="performance-note"><strong>性能验证要求</strong><p class="note">重点比较 P95 延迟、吞吐量、准确率与单位成功任务成本。</p></div><div id="risk-note" hidden><strong class="warning">安全治理要求</strong><p class="note">必须设置独立规则、权限校验、人工审核及执行审计。</p></div></div>','本工具采用教学启发式规则，不是经过训练的决策模型，也不能替代正式技术评测。')
questions=[('JEV 在算法体系中是否是独立于深度学习之外的新类别？','不是。公开的 JEV 类模型通常属于深度学习体系，部分直接基于预训练语言模型进行改造。'),('为什么决策模型可能比生成式 LLM 更快？','专用决策头可以减少逐 Token 自回归生成，但主干网络计算依然存在。'),('JEV 一定比 XGBoost 快吗？','不一定。轻量的传统机器学习模型完全可能具有更低的推理延迟。'),('TypeSafe Jev 与 AutoTrust JEV 是同一模型吗？','不是。前者是 TypeSafe 的商业模型，后者是独立团队开发的开放权重实现。'),('Choice、Score、Noul 有什么区别？','分别对应候选类别选择、等级评分和二元语义判断。'),('模型输出 95% 置信度就一定有 95% 的正确率吗？','不一定，需要通过真实业务评测进行概率校准验证。'),('System 1 与 System 2 应该如何协同？','将适合快速判断的任务分配给低开销路径，复杂任务升级到深度推理，高风险任务由独立策略治理。'),('决策模型与世界模型有什么区别？','世界模型关注状态及未来变化预测，决策模型关注指定目标下的候选判断。'),('决策模型适合替换所有 LLM 调用吗？','不适合。开放式生成、复杂推理、规划等任务仍可能更适合 LLM。'),('为什么决策模型需要 Harness？','模型负责判断，Harness 及软件策略负责状态、工具、权限、执行、审计和反馈闭环。')]
components['quiz']='<section class="quiz" id="quiz"><div class="progress-label"><strong>第一章学习进度</strong><b id="quiz-count">0/10</b></div><div class="progress" role="progressbar" aria-label="自测完成数" aria-valuemin="0" aria-valuemax="10" aria-valuenow="0"><span id="quiz-progress"></span></div>'+''.join(f'<div class="quiz-row"><label><input type="checkbox" class="quiz-check" id="quiz-{i+1}"><span>{i+1}. {E(q)}</span></label><details><summary>查看答案 / 收起答案</summary><p>{E(a)}</p></details></div>' for i,(q,a) in enumerate(questions))+'<div class="progress-label"><span class="small-note" id="quiz-storage">自测进度</span><button type="button" class="btn quiz-reset" id="quiz-reset">重置自测</button></div></section>'
chapters=[('发展历史与技术定位','本次已输出'),('底层架构与训练机制','下一章'),('参数规模、性能评测与模型选型','性能研究'),('行业应用与商业价值','业务研究'),('开源生态与真实项目拆解','生态研究'),('Agent Harness 工程实践','工程落地')]
components['final_progress']=panel('六章研究进度 · 1 / 6','<div class="progress"><span style="width:16.67%"></span></div>'+''.join(f'<div class="chapter-row"><span class="chapter-number">0{i+1}</span><div>{E(t)}<small>{E(d)}</small></div></div>' for i,(t,d) in enumerate(chapters)))
for key,value in components.items():
    token='{{'+key+'}}'; pattern=r'<p>\s*'+re.escape(token)+r'\s*</p>'
    fragment,count=re.subn(pattern,lambda m:value,fragment)
    assert count==1,(key,count)
assert not re.search(r'\{\{[a-z0-9_]+\}\}',fragment)
soup=BeautifulSoup(fragment,'html.parser')
# Stable, readable chapter anchors independent of Chinese slug rendering.
nav=[]; parent=None; idx=0; subidx=0
for h in soup.select('h1,h2,h3'):
    title=h.get_text(' ',strip=True);level=int(h.name[1]);
    if level==1:
        idx+=1;hid=f'title-{idx}';parent=hid
        if idx in (3,4):nav.append(f'<a class="major appendix" data-target="{hid}" href="#{hid}">{E(title)}</a>')
    elif level==2:
        match=re.match(r'^(\d+\.\d+)',title);hid='section-'+match[1].replace('.','-') if match else f'section-{len(nav)+1}';parent=hid;nav.append(f'<a class="major" data-target="{hid}" href="#{hid}">{E(title)}</a>')
    else:
        subidx+=1;match=re.match(r'^(\d+\.\d+\.\d+)',title);hid='section-'+match[1].replace('.','-') if match else f'sub-{subidx}';nav.append(f'<a class="sub" data-parent="{parent}" data-target="{hid}" href="#{hid}">{E(title)}</a>')
    h['id']=hid
for table in list(soup.find_all('table')):
    box=soup.new_tag('div',attrs={'class':'table-wrap','tabindex':'0','role':'region','aria-label':'数据表格，可横向滚动'});table.wrap(box)
for pre in list(soup.find_all('pre')):
    box=soup.new_tag('div',attrs={'class':'code-box'});pre.wrap(box);b=soup.new_tag('button',attrs={'class':'copy','type':'button'});b.string='复制代码';box.insert(0,b)
for link in soup.select('a[href^="https://"]'):
    link['target']='_blank';link['rel']='noopener noreferrer'
# Preserve the original chapter's delivery note verbatim, clarify that it predates this conversion.
for p in soup.find_all('p'):
    if p.get_text().startswith('本次采用的是对话内正文交付形式'):
        extra=soup.new_tag('p',attrs={'class':'small-note'});extra.string='网页制作说明：上段是原始对话交付时的说明，现已制作 HTML 和 Markdown 工程包。原文技术主张与参考资料沿用初稿；本次未重新验证来源真实性或执行模型性能评测。';p.insert_after(extra)
css=(SRC/'style.css').read_text();js=(SRC/'interactions.js').read_text()
html=f'''<!DOCTYPE html><html lang="zh-CN" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>第一章 · 决策模型的诞生、发展与技术定位</title><meta name="description" content="AI 决策模型深度研究：第一章离线交互式研究手册"><style>{css}</style></head><body><header class="top"><button class="btn menu-toggle" id="menu-toggle" aria-expanded="false" aria-controls="sidebar">目录</button><div class="brand">AI 决策模型深度研究<small>JEV / GEV · 研究手册 01 / 06</small></div><div class="spacer"></div><div class="toolbar"><button class="btn" id="theme-toggle" type="button">深色</button><button class="btn print-btn" id="print-page" type="button">打印 / PDF</button><a class="btn" href="#quiz">自测</a></div><div id="readbar" class="readbar"></div></header><div class="shell"><aside id="sidebar" class="sidebar"><div class="side-title">第一章 · 阅读目录</div><nav class="toc" aria-label="章节目录">{''.join(nav)}</nav></aside><main><article class="paper">{soup}<footer class="page-footer">第一章 · 离线交互版　|　静态 HTML + SVG + MathML + JavaScript<br>无需联网即可阅读与操作。参考资料外链需要联网；模拟实验不调用模型、不上传数据。</footer></article></main></div><dialog id="figure-dialog"><div class="dialog-head"><strong id="zoom-title"></strong><div class="spacer"></div><button type="button" class="btn" id="close-dialog">关闭</button></div><div id="zoom-body"></div></dialog><script>{js}</script></body></html>'''
(ROOT/'index.html').write_text(html,encoding='utf-8')
print(f'Build complete: {len(html):,} characters, {len(components)} components, {len(nav)} navigation entries')
