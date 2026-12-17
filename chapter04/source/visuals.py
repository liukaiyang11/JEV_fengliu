from pathlib import Path
from html import escape as e
import math
ROOT=Path(__file__).resolve().parents[1]
AS=ROOT/'assets'; AS.mkdir(exist_ok=True)
TEAL='#087F8C'; NAVY='#526680'; GREY='#94A3B8'; LIGHT='#F0F5F7'; INK='#233547'; AMBER='#D97706'
F={}
def svg(w,h,body):
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10Z" fill="#8A9BAA"/></marker></defs><rect width="100%" height="100%" fill="#fff"/>{body}</svg>'
def text(x,y,s,size=19,color=INK,weight=400,anchor='middle'):
 return f'<text x="{x}" y="{y}" fill="{color}" font-family="PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{e(str(s))}</text>'
def rect(x,y,w,h,c=LIGHT,stroke='#D8E2E8',r=12):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}"/>'
def box(x,y,w,h,title,desc='',c=LIGHT):
 dark=c in [TEAL,NAVY]; fg='white' if dark else INK; sub='#DDEFF1' if dark else '#587080'
 return rect(x,y,w,h,c,c if dark else '#D8E2E8')+text(x+w/2,y+h/2+(-6 if desc else 7),title,19,fg,600)+(text(x+w/2,y+h/2+20,desc,15,sub) if desc else '')
def line(x1,y1,x2,y2,arrow=True):return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="#8A9BAA" stroke-width="2" fill="none"'+(' marker-end="url(#arrow)"' if arrow else '')+'/>'
def flow(items,w=900):
 h=26+len(items)*91; b='';
 for i,it in enumerate(items):
  t,d,c=it; y=12+i*91; b+=box(54,y,w-108,67,t,d,c)
  if i<len(items)-1:b+=line(w/2,y+68,w/2,y+87)
 return svg(w,h,b)
def grid(items,cols=2,w=900):
 bw=(w-52-(cols-1)*16)/cols; h=26+math.ceil(len(items)/cols)*100; b=''
 for i,(t,d,c) in enumerate(items):b+=box(26+(i%cols)*(bw+16),13+(i//cols)*100,bw,84,t,d,c)
 return svg(w,h,b)
def bars(rows,maxv=None,suffix='%',w=900):
 maxv=maxv or max(v for _,v,_ in rows); b=''; h=len(rows)*58+30
 for i,(n,v,c) in enumerate(rows):
  y=15+i*58; b+=text(20,y+25,n,18,INK,500,'start')+rect(340,y+7,420,24,'#E7EEF1','#E7EEF1',5)+rect(340,y+7,max(1,420*v/maxv),24,c,c,5)+text(875,y+25,f'{v:g}{suffix}',18,INK,600,'end')
 return svg(w,h,b)
def fig(n,title,image,caption='',extra=''):
 name=f'figure-4-{n:02}.svg'; (AS/name).write_text(image,encoding='utf-8'); F[f'fig{n}']=f'<figure id="fig-{n}"><header><span class="eyebrow">FIGURE 4-{n:02}</span><h4>{e(title)}</h4></header>{extra}<a class="diagram-link" href="assets/{name}" target="_blank" title="打开原始 SVG"><img src="assets/{name}" alt="{e(title)}" loading="lazy"></a><figcaption>{caption}</figcaption></figure>'
def m(items):return '<div class="metrics">'+''.join(f'<div><small>{e(k)}</small><strong>{e(v)}</strong></div>' for k,v in items)+'</div>'
def table(head,rows):return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+e(x)+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(str(x))+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def ref(n):return f' <a class="ref" href="#r4-{n:02}">[R4-{n:02}]</a>'
fig(1,'从模型能力到企业商业价值',flow([('01 · Industry Research 行业研究','了解行业现状、业务流程与现有技术',LIGHT),('02 · Decision Mapping 决策节点识别','拆解业务中重复发生的判断任务',LIGHT),('03 · Technology Selection 技术选型','规则、ML、决策模型、LLM 的合理分工',LIGHT),('04 · Workflow Integration 工作流集成','业务数据、工具接口、执行权限',LIGHT),('05 · Business Evaluation 商业价值评估','准确率、效率、转化、错误成本',LIGHT),('06 · Productization 产品化','可复用模块、行业产品、服务交付',LIGHT),('可衡量、可交付、可持续优化的业务系统','',TEAL)]))
fig(2,'企业决策能力的技术演进',flow([('第一阶段 · Human Decision 人工判断','人读取信息、判断业务状态并操作系统；人工成本与处理规模',LIGHT),('第二阶段 · Rule Engine 规则引擎','明确业务规则转化成确定性程序；复杂语义与规则维护',LIGHT),('第三阶段 · Machine Learning 机器学习','学习分类、预测与排序关系；任务适配与动态语义',LIGHT),('第四阶段 · LLM 大语言模型','自然语言理解与复杂判断生成；部分高频判断计算成本',NAVY),('第五阶段 · Typed Decision Model 类型化决策模型','优化受约束语义判断；仍需验证准确率、泛化与可靠性',TEAL)]),'这是企业决策能力的演进视角，各种技术长期共存，并非后一代完全替代前一代。')
fig(3,'决策模型在企业业务链路中的位置',flow([('感知层 · Perception','ASR、OCR、图片识别、业务数据读取',NAVY),('理解与决策层 · Decision','意图识别、业务状态判断、任务路由',TEAL),('规划与生成层 · Reasoning & Generation','复杂推理、内容生成、任务规划',NAVY),('执行层 · Execution','API、数据库、Tool、Skill、Workflow',NAVY),('治理与反馈层 · Governance','权限、审计、结果校验、评测与迭代',NAVY)]),'决策模型主要参与第二层，也可以作为执行前后验证组件，但不能替代整个业务系统。')
b='<circle cx="220" cy="160" r="105" fill="none" stroke="#E0E8ED" stroke-width="45"/>'; acc=0;circ=2*math.pi*105
for name,v,c in [('信息提取',18.344,TEAL),('领域分类',17.662,NAVY),('情感分析',14.841,'#77A9B4')]:
 b+=f'<circle cx="220" cy="160" r="105" fill="none" stroke="{c}" stroke-width="45" stroke-dasharray="{v/100*circ} {circ-v/100*circ}" stroke-dashoffset="{-acc/100*circ}" transform="rotate(-90 220 160)"/>';acc+=v
b+=text(220,158,'50.8%',40,INK,700)+text(220,187,'前三类任务',17,'#587080')
for i,(name,v,c) in enumerate([('信息提取','18.3%',TEAL),('领域分类','17.7%',NAVY),('情感分析','14.8%','#77A9B4'),('其他七类任务','49.2%',GREY)]):b+=rect(430,55+i*55,18,18,c,c,3)+text(465,71+i*55,name,20,INK,500,'start')+text(830,71+i*55,v,20,INK,600,'end')
fig(4,'真实决策请求的业务分布',svg(900,320,b),'根据 Perplexity 官方技术报告计算。其他任务包括意图路由、相关性排序、内容审核、质量合规、实体匹配、商业分析等。样本经过隐私脱敏并取得研究许可，不代表全球决策模型市场份额。'+ref(2),m([('去重后的真实请求样本','100 万'),('包含的独立决策问题','231.9 万'),('样本采集窗口','18 天'),('平均每请求问题数','2.32')])+table(['任务','决策问题数量'],[['信息提取','425,402'],['领域分类','409,564'],['情感分析','344,158'],['其他任务','1,139,763']]))
fig(5,'Agent 生命周期中的决策节点',flow([(f'{i+1:02} · '+t,d,TEAL if k else LIGHT) for i,(t,d,k) in enumerate([('接收用户任务','构建用户目标与当前上下文',0),('Intent Router 意图路由','判断任务类型、是否需要调用 Agent',1),('Context Selector 上下文筛选','选择相关 Memory、文档与历史记录',1),('Planner 任务规划','生成行动计划，拆解复杂任务',0),('Tool / Skill Selector','从可用工具与技能中选择候选项',1),('Policy Check 策略检查','语义风险初判、确定性权限校验',1),('Execution 执行','调用 API、执行代码、更新业务状态',0),('Observation Verification','判断工具结果是否满足当前任务要求',1),('Completion Check 完成判断','继续执行、重新规划、结束或人工接管',1)])]),'青绿色为值得验证专用决策模型的节点，不代表这些节点都必须独立调用一次模型。')
def branched(top,mid,branches,end):
 b=box(160,12,580,66,*top)+line(450,79,450,103)+box(160,105,580,66,*mid)
 n=len(branches); bw=(850-(n-1)*14)/n; y=224
 b+=line(450,171,450,193,False)
 for i,(t,d,c) in enumerate(branches):
  x=25+i*(bw+14); cx=x+bw/2; b+=f'<path d="M450 193 H{cx} V220" stroke="#8A9BAA" stroke-width="2" fill="none" marker-end="url(#arrow)"/>'+box(x,y,bw,84,t,d,c)+f'<path d="M{cx} 309 V332 H450" stroke="#8A9BAA" stroke-width="2" fill="none"/>'
 b+=line(450,332,450,351)+box(160,355,580,70,*end);return svg(900,440,b)
fig(6,'规则优先的 Agent 快速路径',branched(('业务请求','',LIGHT),('Deterministic Check','确定性规则检查',LIGHT),[('直接处理','业务规则 / 普通代码',LIGHT),('Decision Model','语义判断；不确定时升级 LLM',TEAL)],('执行前权限与策略校验','',LIGHT)),'根据 AWS 的工程设计思想绘制，并非 AWS 某个现成产品的完整架构图。证据等级 L1—L2。'+ref(3))
fig(7,'Perplexity 的 Agent 安全治理案例',branched(('Agent 运行日志','',LIGHT),('分析与治理','实时检查与离线分析',LIGHT),[('实时规则检查','确定性、低延迟',LIGHT),('Decider 离线分析','发现漏报及误报',TEAL)],('生成修复建议 → 人工审批 → 更新规则','',NAVY)),'Perplexity 自身披露的内部生产应用。证据等级 L3；尚非独立审计的商业收益数据。'+ref(2),m([('单日处理规模','10 亿 Token'),('Agent 会话','7,000'),('识别出的规则修复项','14 项'),('两天内审批并上线','6 项')]))
fig(8,'面向业务转化的实时语音决策系统',flow([('客户语音输入','电话线路 / 在线语音会话',LIGHT),('VAD 语音活动检测 · ASR 自动语音识别','',LIGHT),('Conversation State 会话状态','当前表达、历史沟通、CRM、产品及业务规则',LIGHT),('Consent & Policy Gate','联系授权、拒接退订、通话限制、敏感操作权限',LIGHT),('实时语义决策模型','客户意向 · 拒绝联系识别 · 购买障碍 · 下一步动作 · 话术分支 · 人工接管',TEAL),('Decision Policy 决策策略','话术模板 / LLM 回复 / 人工接管 / 结束联系',LIGHT),('执行与反馈层','TTS 语音合成 · CRM 更新 · 跟进任务 · 质检记录',NAVY)]),'本系列提出的目标架构。没有真实上线数据，属于 L0 业务方案。')
fig(9,'Jack & Jill 的模型替换路径',flow([('每个岗位的候选池 · 6,000 人','',LIGHT),('Initial Scoring 初步评价','原有模型 Gemini Flash Lite → 替换模型 TypeSafe Jev',TEAL),('候选名单：约 2,000 人','',LIGHT),('更强模型进行深入评价','',NAVY),('提供给招聘方的候选名单','',LIGHT)]),'依据 TypeSafe 公布的客户案例重新绘制。属于供应商披露的生产应用，不代表独立审计结论。'+ref(1))
fig(10,'模型替换前后的核心业务指标',bars([('Gemini',.755,NAVY),('Jev',.092,TEAL)],.755,' 美元'),'来源：TypeSafe 客户案例。质量评估基于 150 个真实岗位的离线对照，召回率差异未达到统计显著。预计年度节省 50 万美元是基于未来业务增长的预测，而非已经兑现的收益。'+ref(1),m([('初筛模型费用降低','约 88%'),('岗位候选池筛选时间缩短','约 49%')])+ '<p class="small">每千名候选人的评价费用</p>'+table(['指标','Gemini','Jev'],[['后续获邀候选人的保留率','93.9%','94.6%'],['AUC 排序质量','0.924','0.933'],['每岗位筛选中位耗时','20.3s','10.3s']]))
b=''
for i,(n,v,ww,c) in enumerate([('商品数据库','100,000 件',800,NAVY),('SQL 确定性过滤','5,000 件',690,'#7795AE'),('向量召回 / 搜索引擎','200 件',560,GREY),('决策模型 / Reranker 评价','20 件',430,TEAL),('LLM 生成推荐说明','5 件',320,NAVY)]):
 y=10+i*100;b+=box((900-ww)/2,y,ww,62,v,'',c)+text(450,y+85,n,18)
fig(11,'电商商品匹配漏斗',svg(900,510,b),'以下候选数量为教学设定。')
b=''; a=['用户问题','向量检索','Top-K 文档','Reranker','LLM 生成','返回答案'];z=['用户问题','检索必要性判断','知识库路由','检索 + Reranker','证据充分性判断','LLM 生成','答案证据验证']
for j,arr in enumerate([a,z]):
 x=30+j*440;b+=text(x+200,32,['传统 RAG','决策增强 RAG'][j],23,INK,600)
 for i,t in enumerate(arr):
  y=55+i*77; c=TEAL if j and i in [1,2,4,6] else NAVY if 'LLM' in t else LIGHT;b+=box(x,y,400,54,t,'',c)
  if i<len(arr)-1:b+=line(x+200,y+55,x+200,y+74)
fig(12,'传统 RAG 与 Decision-Augmented RAG',svg(900,600,b),'概念架构对比。现有 Advanced RAG 系统已经包含类似路由与验证机制，专用决策模型只是其中一种新的实现方案。')
fig(13,'公开检索重排序实验',bars([('Decider v1.3',83.99,TEAL),('Qwen3-Reranker-8B',82.18,NAVY),('Jev 1.14',81.75,NAVY)],100,''),'研发方报告，后两项根据报告中的分差计算。证据支持特定任务下的排序能力，不代表所有 Reranker 都应该被替换。'+ref(2),'<p class="small">评价指标：平均 nDCG@10，衡量前十位检索结果的排序质量。</p>')
fig(14,'知识库答案证据验证',bars([('证据支持',1,GREY),('证据矛盾',97,AMBER),('证据不足',2,GREY)],100),'教学模拟概率，不是实际模型调用结果。','<div class="note"><b>Evidence 原始证据：</b>标准商品签收后七天内，满足条件时可以申请退货；定制商品另有规定。<br><b>Claim 待验证陈述：</b>所有商品均支持十五天无条件退货。<br><b>Evidence Decision 证据判断：</b>业务策略：阻止原答案直接返回，要求修正。</div>')
fig(15,'决策增强型 GEO 工作台',flow([(t,d,TEAL if k else LIGHT) for t,d,k in [('关键词发现','站点数据、行业词、真实用户查询',0),('关键词意图判断','信息型、交易型、导航型、其他',1),('选题与内容价值评价','需求匹配、已有内容重复、业务相关性',1),('素材与证据筛选','资料相关性、来源可靠性、证据充分性',1),('内容规划与生成','LLM 生成大纲、正文与页面',0),('多维内容质检','语义质量、事实支持、品牌规范',1),('发布资格判断','规则校验、人工审核、发布条件',1),('平台执行与数据监控','CMS、Search Console、业务 API',0),('内容优化决策','更新、合并、补充证据或保留',1)]]),'青绿色为适合验证语义决策的节点。实际发布许可与真实性校验仍需独立业务规则。')
fig(16,'GEO 工作台的读、判、写、监控能力',grid([('READ · 数据读取','网站、关键词、业务数据、公开资料',LIGHT),('DECIDE · 语义决策','分类、评价、质检、内容优化建议',TEAL),('WRITE · 内容执行','CMS 更新、授权发布、文章修改',LIGHT),('MONITOR · 效果监控','索引状态、曝光、点击、转化',LIGHT)]))
fig(17,'Coding Agent 的动态技能路由',bars([('geo-content-review',94,TEAL),('geo-content-production',3,GREY),('code-review',2,GREY),('geo-distribution',1,GREY)],100),'概率为教学模拟。实际任务可能需要多个技能，应使用多标签判断或候选召回与排序，而不是强制单选。','<div class="note"><b>用户任务：</b>检查 SEO 文章的重复内容和无依据结论。<br>Skill Registry 技能注册中心 → Decision Model 技能选择 → 加载相关 Skill + LLM 执行任务</div>')
b='';
for i,(t,d,w,c) in enumerate([('完整代码仓库与知识资产','',820,LIGHT),('第一层：确定性检索','文件路径、关键字、AST 抽象语法树、依赖关系',740,LIGHT),('第二层：语义召回','Embedding、向量检索、Reranker',660,LIGHT),('第三层：任务相关性决策','相关、可能相关、无关',580,TEAL),('LLM Context','精简后的上下文',440,NAVY)]):
 y=12+i*96;b+=box((900-w)/2,y,w,70,t,d,c)
 if i<4:b+=line(450,y+71,450,y+93)
fig(18,'Coding Agent 上下文筛选漏斗',svg(900,490,b),'本系列提出的组合架构。实际系统应保留强制加载的项目指令和必要依赖，不能由模型随意过滤。')
fig(19,'Decision-Enhanced Harness 插件架构',flow([('DeepSeek Harness Host','宿主与运行环境',NAVY),('Decision Plugin 决策插件','Intent Router · Skill Router · Context Selector · Result Verifier',LIGHT),('Model Registry / Decision Policy','模型注册与决策策略',LIGHT),('Unified Decision Service','统一决策服务',TEAL),('本地模型 CPU / MLX · 云端 API · LLM','Jev / Decider · 复杂判断兜底',LIGHT),('Tool / Skill / Workflow','实际业务执行与结果反馈',LIGHT)]),'第六章的候选工程设计。当前尚未核实全部 DSH 插件扩展点，也没有实际完成插件开发。')
fig(20,'具身智能的分层决策架构',flow([('任务目标','将桌面上的指定物品移动到目标位置',LIGHT),('Task Planner 任务规划器','理解任务、拆解步骤',NAVY),('Semantic Decision 语义决策','识别目标、评价候选动作、判断任务状态',TEAL),('Motion Planner 运动规划器','轨迹规划、碰撞检测、运动学计算',LIGHT),('Controller 实时控制器','电机、传感器、闭环控制',LIGHT),('Safety System 独立安全系统','安全约束、保护机制、紧急停止',LIGHT)]),'逻辑分层示意。独立安全系统应能够监督并拦截各层动作，不应被理解为只在最后执行一次检查。')
fig(21,'技术价值向商业价值的转化关系',grid([('推理延迟降低','业务响应速度改善；等待与处理时间减少',LIGHT),('决策准确率提高','错误流程减少；返工、投诉与人工成本降低',LIGHT),('概率校准改善','安全自动化覆盖扩大；人工审核工作量减少',LIGHT),('吞吐量提高','单位时间任务增加；资源利用率提高',LIGHT),('动态候选项支持','业务配置更灵活；降低维护与接入成本',LIGHT),('多问题联合决策','减少重复计算；批量质检与分类成本降低',LIGHT)]),'这些是需要通过实际业务实验验证的因果链路，而不是只要替换模型就必然发生的收益。')
fig(22,'决策模型产业链与创业切入位置',flow([('L1 · 硬件与推理基础设施','GPU、云算力、推理引擎',NAVY),('L2 · 基础决策模型','预训练、蒸馏、模型权重、训练数据',NAVY),('L3 · Decision Service 决策中间件','模型适配、决策协议、评测与策略',TEAL),('L4 · 垂直行业决策产品','客服质检、GEO 质检、Agent 路由',TEAL),('L5 · 企业集成与业务服务','业务交付、陪跑、数据与持续运营',TEAL)]),'青绿色表示本系列建议个人开发者优先研究的产业链位置，而不是市场份额或盈利能力排名。')
op_names=['AI 外呼质检','GEO 内容质检','Agent 决策网关','RAG 知识治理']; op_dims=['已有业务基础','初期开发难度低','数据获取便利性','商业验证周期短','长期技术复用价值','初期风险较低']; op_vals=[[5,4,3,4,4,3],[5,4,5,4,4,4],[4,3,4,2,5,4],[4,4,3,3,4,4]]
b='';
for j,n in enumerate(['外呼质检','GEO 质检','决策网关','RAG 治理']):b+=text(310+j*165,32,n,19,INK,600)
for i,n in enumerate(op_dims):
 b+=text(24,80+i*65,n,18,INK,500,'start')
 for j in range(4):
  v=op_vals[j][i]; x=240+j*165;y=49+i*65;c={2:'#E6EDF0',3:'#C4DCE0',4:'#6DA8B0',5:TEAL}[v];b+=rect(x,y,140,48,c,c,8)+text(x+70,y+31,f'{v}/5',21,'white' if v>=4 else INK,600)
fig(23,'四类产品机会的初步评价',svg(900,455,b),'主观研究评分，5 为更有利。外呼质检假设拥有合法授权的脱敏数据；GEO 质检假设使用自有站点和获授权的内容。')
b=box(25,16,414,80,'AI 外呼质检产品','客户意图、质量检查、跟进建议',LIGHT)+box(461,16,414,80,'GEO 内容质检产品','关键词、证据、质量与优化',LIGHT)+f'<path d="M232 97 V126 H668 V97 M450 126 V146" fill="none" stroke="#8A9BAA" stroke-width="2" marker-end="url(#arrow)"/>'+box(80,150,740,94,'Decision Harness · 共享技术底座','统一协议 · 模型适配器 · 评测引擎 · 概率校准 · 策略路由 · 执行治理',TEAL)+line(450,245,450,273)+box(80,278,740,75,'真实业务数据与 Bad Case 闭环','沉淀新的规则、评测数据、决策技能与模型配置',LIGHT)
fig(24,'业务产品与技术底座的双层架构',svg(900,370,b))
fig(25,'Decision AI 行业应用与商业价值全景图',flow([('01 · 行业业务入口','智能客服 / 外呼 / 电商 / 营销 / RAG / GEO / Coding / 办公 / 工业运维',LIGHT),('02 · Business Decision Unit','输入状态、任务问题、候选动作、评价标准',LIGHT),('03 · 多级智能计算层','Rule Engine / ML / BERT / Decision Model / Reasoning LLM',TEAL),('04 · Decision Service','类型化协议、模型注册、概率校准、策略路由',LIGHT),('05 · Agent Harness','Context · Memory · Tool · Skill · Workflow',NAVY),('06 · 企业业务执行层','CRM / ERP / CMS / API / MCP · 权限、操作、事务、人工审核',LIGHT),('07 · 商业价值评估层','成本 Cost · 效率 Efficiency · 质量 Quality · 风险 Risk · 转化 Conversion · 收益 ROI',LIGHT),('08 · 业务数据与持续优化闭环','真实结果 → Bad Case → Benchmark → Policy',TEAL)]),'整合前四章形成的行业参考架构，并非已完成的商业软件系统。')
F['supportMetrics']='<div class="panel">'+m([('研究对象','5,172 人'),('平均生产力提升','15%')])+'<p class="small">生产力以每小时解决的客户问题数量衡量，研究对象为生成式 AI 客服辅助工具，不是 JEV 专用决策模型。'+ref(5)+'</p></div>'
F['decisionUnit']='<div class="panel"><span class="eyebrow">Business Decision Unit · 业务决策单元示例</span><h4>GEO 文章证据完整性检查</h4>'+table(['字段','内容'],[['业务输入','文章正文、引用来源、业务知识库'],['决策目标','判断关键陈述是否有充分依据'],['原有方式','人工审核或 LLM 质检'],['候选技术','规则 + 决策模型 + 人工抽检'],['决策输出','通过、补充证据、人工复核'],['执行权限','无直接发布权限'],['评测指标','错误放行率、审核覆盖率、P95'],['经济指标','单篇合格文章审核成本']])+'</div>'
F['timeBudget']='<div class="panel"><h4>15 小时 · 每周最大投入</h4><div class="stack">'+''.join(f'<span style="width:{v/15*100}%;background:{c}"></span>' for v,c in [(6,TEAL),(4,NAVY),(3,'#7795AE'),(2,GREY)])+'</div>'+table(['工作','小时'],[['产品开发与技术验证','6'],['客户访谈与商业拓展','4'],['业务测试与交付','3'],['学习、复盘与文档沉淀','2']])+'</div>'
F['roadmap']='<div class="panel"><h4>六章研究进度 · 66.7%</h4><progress value="4" max="6"></progress>'+table(['章节','内容'],[['01 ✓','发展历史与技术定位：解决是什么、为什么出现'],['02 ✓','底层架构与训练机制：解决模型如何实现'],['03 ✓','参数规模、性能评测与模型选型：解决如何评价和选择'],['04 ✓','行业应用与商业价值：解决在哪里使用、如何创造价值'],['05','开源生态与真实项目深度拆解：别人已经如何实现'],['06','Agent Harness 工程实践：如何自己完成工程落地']])+'</div>'
F['delivery']='<div class="panel">'+m([('编号可视化图示','25'),('交互式实验','8'),('候选行业决策场景','30'),('核心参考资料','14'),('知识自测','15'),('累计研究债务','30')])+'</div>'
