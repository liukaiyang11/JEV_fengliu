from pathlib import Path
from html import escape
import math
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/diagrams'; OUT.mkdir(parents=True,exist_ok=True)
C={'teal':'#087f8c','navy':'#526680','pale':'#e9eff5','ink':'#24344b','muted':'#60758d','orange':'#c27b29','line':'#b9cad9','white':'#ffffff'}
class SVG:
 def __init__(self,w,h):
  self.w=w;self.h=h;self.parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><defs><marker id="a" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0L7 3.5L0 7Z" fill="#8fa5ba"/></marker></defs><rect width="{w}" height="{h}" rx="14" fill="#f8fbfd"/>']
 def rect(self,x,y,w,h,fill='pale',stroke=None,r=8): self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{C.get(fill,fill)}"'+(f' stroke="{C.get(stroke,stroke)}"' if stroke else '')+'/>')
 def txt(self,x,y,t,size=16,color='ink',anchor='middle',bold=False): self.parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="PingFang SC, Noto Sans CJK SC, Microsoft YaHei, sans-serif" font-size="{size}" font-weight="{600 if bold else 400}" fill="{C.get(color,color)}">{escape(str(t))}</text>')
 def line(self,x,y,x2,y2,arrow=True,color='line',width=2,dash=False): self.parts.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{C.get(color,color)}" stroke-width="{width}"'+(' stroke-dasharray="6 5"' if dash else '')+(' marker-end="url(#a)"' if arrow else '')+'/>')
 def path(self,d,color='line',width=2,arrow=False): self.parts.append(f'<path d="{d}" stroke="{C.get(color,color)}" stroke-width="{width}" fill="none"'+(' marker-end="url(#a)"' if arrow else '')+'/>')
 def node(self,x,y,w,h,title,sub='',fill='pale'):
  self.rect(x,y,w,h,fill,None if fill in ('teal','navy') else 'line'); fg='white' if fill in ('teal','navy') else 'ink'; sg='#dbeaf0' if fg=='white' else 'muted'; self.txt(x+w/2,y+h/2+(5 if not sub else -4),title,16,fg,bold=True)
  if sub:self.txt(x+w/2,y+h/2+17,sub,12,sg)
 def title(self,t,sub=''):
  self.txt(24,32,t,18,'ink','start',True)
  if sub:self.txt(24,52,sub,12,'muted','start')
 def save(self,name): (OUT/f'{name}.svg').write_text(''.join(self.parts)+'</svg>',encoding='utf-8')

def flow(name,title,items,sub=''):
 s=SVG(800,75+len(items)*78);s.title(title,sub)
 for i,(t,d,c) in enumerate(items):
  y=66+i*78;s.node(145,y,510,56,t,d,c)
  if i<len(items)-1:s.line(400,y+56,400,y+76)
 s.save(name)
def columns(name,title,heads,cols,sub=''):
 n=len(cols); step=750/n; h=100+max(map(len,cols))*80;s=SVG(800,h);s.title(title,sub)
 for i,(head,items) in enumerate(zip(heads,cols)):
  x=25+i*step;s.txt(x+step/2,80,head,16,'teal' if i==n-1 else 'navy',bold=True)
  for j,(t,d,c) in enumerate(items):
   y=95+j*80;s.node(x+8,y,step-16,59,t,d,c)
   if j<len(items)-1:s.line(x+step/2,y+59,x+step/2,y+79)
 s.save(name)
def grid(name,title,items,sub=''):
 rows=math.ceil(len(items)/2);s=SVG(800,75+rows*94);s.title(title,sub)
 for i,(t,d,c) in enumerate(items): s.node(25+(i%2)*380,65+(i//2)*94,370,73,t,d,c)
 s.save(name)
def branch(name,title,top,mid,branches,bottom=None,sub=''):
 n=len(branches); step=750/n;s=SVG(800,405+(75 if bottom else 0));s.title(title,sub);s.node(200,65,400,55,*top);s.line(400,120,400,145);s.node(200,145,400,58,*mid)
 for i,(t,d,c) in enumerate(branches):
  x=25+i*step+7;cx=x+(step-14)/2;s.path(f'M400 203 V225 H{cx} V250',arrow=True);s.node(x,250,step-14,75,t,d,c)
  if bottom:s.path(f'M{cx} 325 V351 H400 V380',arrow=True)
 if bottom:s.node(150,380,500,64,*bottom)
 s.save(name)
def bars(s,vals,labels,x,y,w,h,highlight=None,maxval=1):
 step=w/len(vals)
 s.line(x,y+h,x+w,y+h,False,'line',1)
 for i,v in enumerate(vals):
  bh=v/maxval*h;s.rect(x+i*step+step*.2,y+h-bh,step*.6,max(1,bh),'teal' if i==highlight else 'navy',r=3);s.txt(x+(i+.5)*step,y+h-bh-7,f'{v*100:.0f}%',12,'ink');s.txt(x+(i+.5)*step,y+h+18,labels[i],12)

columns('fig-01','生成式模型与类型化决策模型',['生成式 LLM','JEV 类决策模型'],[[('Prompt','提示词','pale'),('Tokenizer','分词器','pale'),('Transformer','共享预训练技术底座','navy'),('LM Head','语言模型输出头','navy'),('逐 Token 生成','文本 / JSON / 代码','pale')],[('State + Questions','状态与决策问题','pale'),('Decision Template','决策任务序列化','pale'),('Transformer','共享预训练技术底座','navy'),('Decision Head','专用决策输出头','teal'),('候选项概率','Choice / Score / Noul','pale')]],'区别集中于输入协议、输出头、训练目标和推理路径。')
s=SVG(800,350);s.title('自然语言 → 隐藏状态矩阵','词元和维度为教学简化。');words=['课程','价格','有点贵','下周','联系']
for i,t in enumerate(words):
 x=40+i*148;s.node(x,68,130,40,t,'','navy');s.line(x+65,108,x+65,124)
 for j in range(8):s.rect(x+12+j*13,128,10,30,['#a6c9d0','#448f9b','#087f8c','#d9e8ed'][(i+j*3)%4],r=2)
 s.line(x+65,160,x+65,185)
s.node(40,185,722,56,'Transformer 主干网络','Attention + FFN','navy')
for i in range(5):
 x=40+i*148;s.line(x+65,241,x+65,260)
 for j in range(8):s.rect(x+12+j*13,264,10,29,['#a6c9d0','#448f9b','#087f8c','#d9e8ed'][(i*3+j)%4],r=2)
 s.txt(x+65,316,f'h{i+1}',14)
s.txt(400,340,'H：上下文化隐藏状态矩阵（L × d）',14,'teal',bold=True);s.save('fig-02')
s=SVG(800,295);s.title('客户表达与候选动作的语义关联','线宽仅为概念示意，非真实模型注意力权重。')
for i,t in enumerate(['价格有点贵','再考虑一下','下周联系']):s.node(28,74+i*69,220,52,t,'','navy')
for i,t in enumerate(['提供优惠','继续介绍','创建跟进任务']):s.node(552,74+i*69,220,52,t,'','teal' if i==2 else 'pale')
for i,j,w in [(0,0,5),(0,1,2),(1,1,4),(1,2,3),(2,0,1),(2,1,1),(2,2,7)]:s.path(f'M248 {100+i*69} C390 {100+i*69},410 {100+j*69},552 {100+j*69}','#9bbac2' if w<5 else 'teal',w)
s.save('fig-03')
s=SVG(800,360);s.title('决策问题与隐藏状态读取位置','支持联合序列的实现可以读取多个标记位置。');s.node(30,65,740,50,'共享 State','客户对话与业务状态','navy')
for i,t in enumerate(['Q1 · Noul','Q2 · Score','Q3 · Choice']):
 x=30+i*248;s.node(x,140,148,49,t,'','pale');s.node(x+155,140,48,49,f'h{i+1}','','teal');s.txt(x+178,205,'MARK',10,'muted');s.path(f'M{x+179} 189 V220 H400 V239',arrow=True)
s.node(170,239,460,50,'共享 Decision Head','读取指定位置的隐藏状态','teal')
for i,t in enumerate(['真假概率','等级概率','动作概率']):
 x=35+i*250;s.path(f'M400 289 V303 H{x+110} V312',arrow=True);s.node(x,312,220,35,t,'','pale')
s.save('fig-04')
flow('fig-05','决策请求的完整转换链路',[(a,b,c) for a,b,c in [('业务层 JSON','State + Questions','navy'),('Decision Schema','验证类型、候选项与评分标准','pale'),('Decision Template','将结构化任务序列化','pale'),('Tokenizer','Token IDs、Mask、读取位置','pale'),('模型计算','隐藏状态 + 决策头','teal'),('Answer Parser','恢复业务字段、选项与概率','pale')]])
s=SVG(800,330);s.title('输出头矩阵规模对比','仅比较输出头参数，不代表整模型加速比。');s.node(170,65,460,45,'Hidden State · 4096 维','','pale');s.path('M400 110 V126 H205 V143',arrow=True);s.path('M400 110 V126 H595 V143',arrow=True)
for i,(t,d,n,c) in enumerate([('LM Head','150000 × 4096','约 6.14 亿','navy'),('Decision Head','24 × 4096 + 24','约 9.83 万','teal')]):
 x=30+i*390;s.rect(x,143,350,110,'pale','line');
 for j in range(120 if i==0 else 24):s.rect(x+15+(j%20)*16,154+(j//20)*14+(25 if i else 0),12,10,c,r=1)
 s.txt(x+175,275,t,17,c,bold=True);s.txt(x+175,297,d,14);s.txt(x+175,319,n,17,c,bold=True)
s.save('fig-06')
s=SVG(800,290);s.title('隐藏状态 → Logits → Softmax','三维教学计算；真实隐藏状态通常为数千维。')
for i,v in enumerate([.8,.6,.9]):s.node(32,70+i*65,110,44,str(v),'','navy')
for i,v in enumerate([.35,1.52,-.05]):s.node(340,70+i*65,120,44,str(v),'','teal' if i==1 else 'pale')
for i in range(3):
 for j in range(3):s.line(142,92+i*65,340,92+j*65,False,'line',1.2)
ps=[math.exp(x)/sum(math.exp(y) for y in [.35,1.52,-.05]) for x in [.35,1.52,-.05]]
for i,p in enumerate(ps):s.line(460,92+i*65,535,92+i*65);s.rect(545,82+i*65,190*p,20,'teal' if i==1 else 'navy',r=4);s.txt(760,97+i*65,f'{p:.1%}',13,'ink','end')
for x,t in [(87,'Hidden State'),(400,'Logits'),(650,'Softmax')]:s.txt(x,278,t,14,'muted')
s.save('fig-07')
s=SVG(800,265);s.title('24 个槽位的分区结构','特定 JEV 风格示意，非通用上限。')
for row,(label,n,off,col) in enumerate([('Noul',2,0,'navy'),('Score',6,2,'#7795ae'),('Choice',16,8,'teal')]):
 y=72+row*64;s.txt(25,y+23,label,16,'ink','start',True)
 for j in range(n):s.rect(145+j*38,y,33,34,col,r=4);s.txt(161.5+j*38,y+22,str(off+j),12,'white')
s.save('fig-08')
s=SVG(800,324);s.title('固定类别与动态候选槽位','同一 A/B/C 可以在不同请求中表示不同业务类别。')
for row,(label,vals,fill) in enumerate([('固定分类器',['0 · 销售','1 · 财务','2 · 技术'],'navy'),('请求一：部门路由',['A · 销售','B · 财务','C · 技术'],'teal'),('请求二：工具选择',['A · 创建订单','B · 查询库存','C · 申请退款'],'teal')]):
 y=66+row*83;s.txt(26,y+17,label,14,'muted','start',True)
 for j,t in enumerate(vals):s.node(26+j*253,y+25,240,45,t,'',fill)
s.save('fig-09')
s=SVG(800,270);s.title('LLM 与 JEV 推理时间轴','示意计算路径，不是实测耗时。');s.txt(25,86,'生成式 LLM',15,'ink','start',True);s.node(25,100,190,49,'Prefill','','navy')
for i in range(8):s.node(224+i*68,100,61,49,f'T{i+1}','','pale')
s.txt(25,191,'直接决策 JEV',15,'ink','start',True);s.node(25,204,190,46,'Backbone','','navy');s.node(224,204,110,46,'Head','','teal');s.line(334,227,373,227);s.txt(385,232,'输出概率',15,'teal','start',True);s.save('fig-10')
columns('fig-11','三种决策推理实现路径',['原生决策推理','通用 LLM 推理','双模式适配'],[[('Backbone','','navy'),('Decision Head','','teal'),('概率分布','','pale')],[('Backbone','','navy'),('受限 LM Head','','navy'),('Logprobs','','pale')],[('共享 Backbone','','navy'),('LoRA / Head','','teal'),('决策或生成','','pale')]],'可以复用通用推理框架，但需要检查实际兼容性。')
columns('fig-12','多问题决策的三种计算策略',['A · 串行','B · 批量','C · 联合'],[[('State + Q1','Forward 1','pale'),('State + Q2','Forward 2','pale'),('State + Q3','Forward 3','pale')],[('3 个独立序列','State + Q1/Q2/Q3','pale'),('Batch Forward','批次并行','navy'),('3 组结果','分别恢复业务输出','pale')],[('1 条共享序列','State + Q1 + Q2 + Q3','pale'),('Joint Forward','联合前向传播','teal'),('多个读取位置','Answer 1 / 2 / 3','pale')]],'单次 API 请求 ≠ 单批次 ≠ 单次联合前向传播。')
flow('fig-13','类型化决策模型训练全链路',[('选择预训练基础模型','Qwen / Gemma / Transformer','navy'),('构建统一决策数据','State · Questions · Criteria · Labels','pale'),('获取教师监督信号','人工标签、教师概率、业务规则','pale'),('训练决策头与适配器','Decision Head + LoRA + Loss','teal'),('校准、评测与部署','Temperature Scaling · 泛化测试 · 服务化','pale'),('可部署的决策模型','可验证的类型化决策接口','teal')])
grid('fig-14','通用决策数据集的组成设计',[('文本分类','主题、情感、意图、语言','pale'),('自然语言推断','蕴含、矛盾、中立','pale'),('工具选择','API、工具、技能、工作流','pale'),('业务决策','客服、销售、订单、任务分流','teal'),('等级评分','质量、意向、相关性、紧急程度','pale'),('困难与对抗样本','歧义、否定、未知选项、干扰','pale')],'建议覆盖范围，非商业模型真实训练配比。')
s=SVG(800,390);s.title('教师模型与学生模型的知识蒸馏','目标是拟合教师分布；教师正确性仍需验证。');s.node(165,64,470,47,'相同 State + Question + Options','','pale')
for i,(t,v,c) in enumerate([('Teacher Model',[.05,.8,.1,.05],'navy'),('Student Model',[.2,.45,.25,.1],'teal')]):
 x=35+i*390;s.path(f'M400 111 V125 H{x+170} V137',arrow=True);s.node(x,137,340,45,t,'',c);bars(s,v,list('ABCD'),x+15,204,310,82,1)
 s.path(f'M{x+170} 312 V325 H400 V333',arrow=True)
s.node(180,333,440,48,'KL 散度 → 反向传播','更新学生参数','teal');s.save('fig-15')
branch('fig-16','冻结主干网络与 LoRA 增量训练',('输入向量 x','','pale'),('线性层的两条计算路径','','pale'),[('W₀x','原始权重冻结','navy'),('(α/r)BAx','A 降维 / B 升维','teal')],('相加得到输出','W₀x + (α/r)BAx','pale'),'只训练低秩增量及指定头部。')
s=SVG(800,390);s.title('正确类别概率与交叉熵损失','L = −log(p)；正确类别概率越高，损失越低。');x,y,w,h=70,68,680,255
for v in range(5):s.line(x,y+h-v*h/4,x+w,y+h-v*h/4,False,'line',1);s.txt(x-12,y+h-v*h/4+4,v,12,'muted','end')
s.line(x,y,x,y+h,False,'muted');s.line(x,y+h,x+w,y+h,False,'muted')
s.path(' '.join(('M' if i==2 else 'L')+f'{x+i/100*w:.2f} {y+h-min(4,-math.log(i/100))*h/4:.2f}' for i in range(2,101)),'teal',3)
for p in [.45,.9]:
 xx=x+p*w; yy=y+h+math.log(p)*h/4;s.parts.append(f'<circle cx="{xx}" cy="{yy}" r="6" fill="#c27b29"/>');s.txt(xx-8,yy-13,f'p={p:.2f} · L={-math.log(p):.3f}',13,'orange','end')
for p in [0,.2,.4,.6,.8,1]:s.txt(x+p*w,y+h+20,f'{p:.1f}',12,'muted')
s.txt(410,375,'正确类别的预测概率',14);s.save('fig-17')
s=SVG(800,350);s.title('相同交叉熵，不同等级偏差','真实等级为 4，两种预测的正确类概率均为 20%。')
for i,(t,v,r) in enumerate([('模型 A · 邻近等级',[0,0,0,.8,.2,0],'.128'),('模型 B · 远离等级',[.8,0,0,0,.2,0],'.512')]):
 x=30+i*390;s.txt(x+175,81,t,16,'ink',bold=True);bars(s,v,list('012345'),x,110,350,155,4);s.txt(x+175,310,'CE = 1.609   RPS = 0'+r,16,'teal',bold=True)
s.save('fig-18')
s=SVG(800,440);s.title('可靠性图与置信度校准','人工构造 1000 条数据，ECE = 9.7%。');x,y,w,h=80,65,645,305
for v in range(0,101,20):s.line(x,y+h-v*h/100,x+w,y+h-v*h/100,False,'line',1);s.txt(x-12,y+h-v*h/100+4,f'{v}%',12,'muted','end');s.txt(x+v*w/100,y+h+20,f'{v}%',12,'muted')
s.line(x,y+h,x+w,y,False,'muted',2,True)
for c,a in [(55,50),(65,60),(75,66),(85,73),(95,84)]:
 xx=x+c*w/100-18;s.rect(xx,y+h-a*h/100,36,a*h/100,'teal',r=2);s.rect(xx,y+h-c*h/100,36,(c-a)*h/100,'orange',r=1)
s.txt(400,413,'平均预测置信度 → 实际正确率（纵轴）',14);s.save('fig-19')
columns('fig-20','AutoTrust JEV-9B 双模式架构',['System 2 · 生成','System 1 · 决策'],[[('Chat Template','聊天任务','pale'),('Qwen3.5-9B','共享基础权重','navy'),('Adapter Off','保留原始生成能力','pale'),('LM Head','逐 Token 生成','navy')],[('Decision Template','类型化决策','pale'),('Qwen3.5-9B','共享基础权重','navy'),('Adapter On','决策 LoRA','teal'),('Decision Head','24 槽位 + 校准','teal')]],'基于原章资料的架构抽象；确切部署以版本模型卡为准。')
s=SVG(800,390);s.title('MoE 混合专家网络','8 选 2 为教学例子，不是 GEV 实际专家配置。');s.node(220,65,360,45,'Token Hidden State','','pale');s.line(400,110,400,135);s.node(220,135,360,50,'Router / Gate','按 Token 选择专家','navy')
for i in range(8):
 x=20+i*97;cx=x+43;s.path(f'M400 185 V202 H{cx} V223','teal' if i in [1,5] else 'line',2,True);s.node(x,223,86,55,f'专家 {i+1}','','teal' if i in [1,5] else 'pale')
 if i in [1,5]:s.path(f'M{cx} 278 V300 H400 V321','teal',2,True)
s.node(210,321,380,52,'专家输出加权聚合','继续后续网络层','navy');s.save('fig-21')
branch('fig-22','多模态决策模型的通用架构',('文本 / 图像输入','任务、候选动作、网页截图','pale'),('Multimodal Backbone','Tokenizer + Vision Encoder + 语义融合','navy'),[('界面状态判断','','pale'),('候选动作选择','','teal'),('结果验证','','pale')],('类型化输出','Decision Head 与业务策略','teal'),'功能抽象，非 GEV 完整逐层结构。')
s=SVG(800,375);s.title('两种注意力掩码对比','深色表示可访问位置。忽略填充掩码与模型特有约束。')
for k,t in enumerate(['Causal Attention','Bidirectional Attention']):
 x=45+k*390;s.txt(x+145,80,t,16,'ink',bold=True)
 for i in range(6):
  s.txt(x-12,119+i*38,i+1,12,'muted');s.txt(x+17+i*38,95,i+1,12,'muted')
  for j in range(6):s.rect(x+j*38,103+i*38,34,34,('teal' if k else 'navy') if k or j<=i else '#e4edf3',r=3)
 s.txt(x+105,355,'访问当前及历史位置' if k==0 else '访问完整输入序列',14,'muted')
s.save('fig-23')
branch('fig-24','Decision Head 与 Span Head 协同',('客户原文','订单被重复扣款，请把多扣费用退还给我','pale'),('共享语义主干网络','理解完整客户表达','navy'),[('Decision Head','退款诉求：是（示意 96%）','teal'),('Span Head','证据：请把多扣费用退还给我','navy')],('业务结果 + 原文证据','便于复核，但不等于因果解释','pale'))
branch('fig-25','自适应快慢决策机制',('State + Question + Options','','pale'),('System 1 快速决策','置信度 / 复杂度 / 风险判定','teal'),[('保留快速结果','满足升级条件之外的情形','pale'),('System 2 深度思考','不满足快速条件时重新评价','navy')],('统一类型化决策结果','融合策略或二次评估 + 独立业务校验','teal'),'示意路径，非 GEV 官方融合算法。')
flow('fig-26','JEV 类决策模型完整技术全景图',[('01 · 业务输入层','State + Questions + Criteria','pale'),('02 · 输入协议层','Schema / Template / Tokenizer','pale'),('03 · 模型主干层','Pretrained Transformer / Dense / MoE + LoRA','navy'),('04 · 快慢决策路径','Decision Head（直接） / LM Head（思考）','teal'),('05 · 概率与策略层','Calibration / Threshold / Risk','pale'),('06 · 类型化输出','Choice / Score / Noul / 可选 Locate','pale'),('07 · Agent Harness','工具、权限、执行、审计、反馈','navy'),('08 · 训练迭代闭环','业务数据 + Teacher + CE / KL / RPS','teal')],'研究参考架构；各模型的实现和可选能力并不相同。')
branch('lab-01','Lab 01 · 共享决策头',('Hidden State · 128 维','','pale'),('nn.Linear(128, 24)','3096 个可训练参数','teal'),[('Noul','2 个槽位','pale'),('Score','6 个槽位','pale'),('Choice','最多 16 个槽位','pale')],('Softmax','各自有效槽位归一化','teal'))
branch('lab-02','Lab 02 · 动态候选项与蒸馏',('State + Option Vectors','8 维状态、4 个候选项','pale'),('逐元素乘积','构造候选匹配特征','pale'),[('教师函数','目标概率 q','navy'),('学生决策头','预测概率 p / 8 个参数','teal')],('KL 散度','反向传播 → 学生参数更新','teal'))
# More explicit branches for the two synthesis diagrams.
s=SVG(800,423);s.title('多模态决策模型的通用架构','通用功能示意，不代表 GEV 完整逐层结构。')
s.node(30,70,345,55,'文本输入','任务、候选动作','pale');s.node(425,70,345,55,'图像输入','网页截图、环境信息','pale')
s.line(202,125,202,145);s.line(597,125,597,145);s.node(30,145,345,50,'Text Tokenizer','文本分词','pale');s.node(425,145,345,50,'Vision Encoder','视觉编码器','pale')
s.path('M202 195 V211 H400 V227',arrow=True);s.path('M597 195 V211 H400 V227',arrow=True);s.node(130,227,540,50,'Multimodal Backbone','多模态语义融合','navy');s.line(400,277,400,297);s.node(175,297,450,47,'Decision Head','','teal')
for i,t in enumerate(['界面状态判断','候选动作选择','结果验证']):
 x=25+i*253;s.path(f'M400 344 V360 H{x+120} V372',arrow=True);s.node(x,372,240,38,t,'','pale')
s.save('fig-22')
s=SVG(800,780);s.title('JEV 类决策模型完整技术全景图','研究参考架构，双模式、MoE、多模态及 Locate 均为可选能力。')
for i,(t,d,c) in enumerate([('01 · 业务输入层','State + Questions + Criteria','pale'),('02 · 输入协议层','Schema / Template / Tokenizer','pale'),('03 · 模型主干层','Pretrained Transformer / Dense / MoE + LoRA','navy')]):
 y=66+i*71;s.node(90,y,620,50,t,d,c)
 if i<2:s.line(400,y+50,400,y+70)
s.path('M400 258 V273 H205 V287',arrow=True);s.path('M400 258 V273 H595 V287',arrow=True)
s.node(30,287,350,66,'04A · Decision Head','直接决策 / Softcap / Softmax','teal');s.node(420,287,350,66,'04B · LM Head','自回归推理 / 复杂任务','navy')
s.path('M205 353 V369 H400 V383',arrow=True);s.path('M595 353 V369 H400 V383',arrow=True)
for i,(t,d,c) in enumerate([('05 · 概率与策略层','Calibration / Threshold / Risk','pale'),('06 · 类型化输出','Choice / Score / Noul / 可选 Locate','pale'),('07 · Agent Harness','工具、权限、执行、审计、反馈','navy'),('08 · 训练迭代闭环','真实业务数据 + Teacher + CE / KL / RPS','teal')]):
 y=383+i*79;s.node(90,y,620,61,t,d,c)
 if i<3:s.line(400,y+61,400,y+78)
s.path('M90 650 H18 V235 H87','teal',2,True);s.txt(37,720,'反馈更新主干适配器及决策头',13,'teal','start',True);s.save('fig-26')
