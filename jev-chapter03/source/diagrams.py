from pathlib import Path
from html import escape
import math, json
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'diagrams'; OUT.mkdir(exist_ok=True)
T='#087F8C'; B='#526680'; G='#94A3B8'; D='#263b4e'; L='#eaf0f5'; W='#d97706'; F='#ffffff'; ST='#d6e1e7'
meta={}
def rect(x,y,w,h,fill=L,stroke='none',r=8):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'
def tx(x,y,s,size=15,fill=D,anchor='start',weight=400):return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}">{escape(str(s))}</text>'
def line(x1,y1,x2,y2,c=G,dash='',width=1.5):return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{width}" {f"stroke-dasharray={chr(34)+dash+chr(34)}" if dash else ""}/>'
def arrow(x1,y1,x2,y2):return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{G}" stroke-width="1.6" fill="none" marker-end="url(#a)"/>'
def circ(x,y,r,c=T):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def save(k,title,cap,s,h,w=800):
  key=f'fig{k:02d}' if isinstance(k,int) else k
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}" font-family="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif"><defs><marker id="a" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6" fill="none" stroke="{G}" stroke-width="1.2"/></marker></defs>{rect(0,0,w,h,F,r=0)}{s}</svg>'
  (OUT/f'{key}.svg').write_text(svg);meta[key]={'title':title,'caption':cap,'path':f'diagrams/{key}.svg'}
def flow(k,title,rows,cap,cols=1):
  s=''; n=len(rows)
  if cols==1:
    for i,(a,b) in enumerate(rows):
      y=12+i*76; color=T if i==n-1 or 'Decision' in a or '决策模型' in a else B if i==0 else L; fg=F if color in [T,B] else D
      s+=rect(100,y,600,58,color,ST if color==L else 'none')+tx(400,y+23,a,16,fg,'middle',600)+tx(400,y+44,b,13,fg,'middle')
      if i<n-1:s+=arrow(400,y+58,400,y+73)
    save(k,title,cap,s,n*76+2)
  else:
    for i,(a,b) in enumerate(rows):
      x=12+(i%cols)*(776/cols);y=12+(i//cols)*90;w=776/cols-10
      s+=rect(x,y,w,77,L,ST)+rect(x,y,5,77,T if i%2==0 else B,r=2)+tx(x+16,y+26,a,16,D,'start',600)+tx(x+16,y+52,b,12)
    save(k,title,cap,s,math.ceil(n/cols)*90+10)
def bars(k,title,rows,cap,unit='',maxv=None,log=False,lo=.01):
  h=36+len(rows)*40; s='';maxv=maxv or max(x[1] for x in rows);x0=235;bw=470
  for i,row in enumerate(rows):
    name,v,*rest=row; color=rest[0] if rest else T; y=16+i*40
    p=(math.log10(v/lo)/math.log10(maxv/lo)) if log else v/maxv
    s+=tx(12,y+20,name,14)+rect(x0,y+2,bw,23,L,r=4)+rect(x0,y+2,max(2,bw*p),23,color,r=4)+tx(789,y+20,f'{v:g}{unit}',14,D,'end',600)
  if log:s+=tx(x0,h-8,'对数刻度',12,B)
  save(k,title,cap,s,h)
def group(k,title,rows,cap,leg=('方案 A','方案 B'),unit='%',maxv=100):
  s=rect(235,9,14,14,B)+tx(255,21,leg[0],13)+rect(455,9,14,14,T)+tx(475,21,leg[1],13)
  for i,(n,a,b) in enumerate(rows):
    y=39+i*65;s+=tx(12,y+24,n,14,D,'start',600)
    for j,v in enumerate([a,b]):
      yy=y+j*25;s+=rect(235,yy,460,17,L,r=3)+rect(235,yy,max(1,460*v/maxv),17,[B,T][j],r=3)+tx(785,yy+14,f'{v:g}{unit}',13,D,'end')
  save(k,title,cap,s,52+len(rows)*65)
def chart(k,title,points,cap,xrange,yrange,xlabel,ylabel,xticks,yticks,series=None,threshold=None):
  x0,y0,ww,hh=85,30,650,315
  xx=lambda v:x0+(v-xrange[0])/(xrange[1]-xrange[0])*ww; yy=lambda v:y0+hh-(v-yrange[0])/(yrange[1]-yrange[0])*hh
  s=''
  for v in xticks:s+=line(xx(v),y0,xx(v),y0+hh,ST)+tx(xx(v),y0+hh+25,v,12,D,'middle')
  for v in yticks:s+=line(x0,yy(v),x0+ww,yy(v),ST)+tx(x0-10,yy(v)+4,v,12,D,'end')
  s+=line(x0,y0,x0,y0+hh,B)+line(x0,y0+hh,x0+ww,y0+hh,B)+tx(410,395,xlabel,14,D,'middle')+f'<text x="20" y="190" transform="rotate(-90 20 190)" text-anchor="middle" fill="{D}" font-size="14">{escape(ylabel)}</text>'
  if threshold is not None:s+=line(x0,yy(threshold),x0+ww,yy(threshold),W,'5 4')+tx(x0+ww-8,yy(threshold)-8,f'风险限制 {threshold}%',12,W,'end')
  if series:
    for j,(n,ps) in enumerate(series):
      col=[T,B][j];s+=f'<polyline points="'+ ' '.join(f'{xx(x)},{yy(y)}' for x,y in ps)+f'" fill="none" stroke="{col}" stroke-width="3"/>'
      s+=rect(100+j*200,10,12,12,col)+tx(120+j*200,21,n,13)
  for row in points:
    n,x,y,*offset=row;dx,dy=offset or (8,-10);s+=circ(xx(x),yy(y),6,T)+tx(xx(x)+dx,yy(y)+dy,n,12,D,'end' if dx<0 else 'start')
  save(k,title,cap,s,410)
flow(1,'图 3-1：本章研究全链路', [('01 · Model Registry','模型资产清单与版本核查'),('02 · Compute Analysis','参数规模与实际计算开销'),('03 · Benchmark','公开评测与统一对照实验'),('04 · Reliability','准确率、概率校准与泛化能力'),('05 · Deployment','CPU、GPU、Mac 与量化部署'),('06 · Cost Modeling','运行成本、错误成本与商业价值'),('07 · Model Selection','基于业务需求进行模型选型'),('可复用的企业决策模型选型体系','承接前两章的 20 项研究债务')],'本章研究路线。')
flow(2,'图 3-2：当前决策模型的四类技术路线',[('商业托管决策模型','TypeSafe Jev · API 标准化服务'),('共享主干双模式模型','AutoTrust JEV · 适配器与决策头'),('轻量专用决策模型','Julia 1、Jeff · 低资源占用'),('混合及扩展决策模型','GEV、Decider · 思考、多模态、证据')],'根据公开模型主要能力进行分类，各路线并不互斥。',2)
bars('extra_julia','Julia 1 · 官方模型卡报告',[('Julia 1 · 144.3M',73.15,T),('Jev 参考结果',72.7,G)],'来源：Julia 1 模型卡 [R3-10]。2,000 项测试判断上的报告结果，不代表所有业务场景均优于 Jev。','%',100)
bars(3,'图 3-3：决策模型参数规模跨度',[(n,v,T if v<3 else B) for n,v in [('Julia 1',.1443),('Jeff 0.8B',.8),('Jeff 2B',2),('NeoHorse 4B',4),('JEV-9B',9),('GEV-26B',26),('JEV-27B',27),('JEV-35B',35)]],'公开标称总参数规模，不表示性能排名。MoE 使用总参数量。','B',50,True,.1)
s=tx(15,26,'JEV-9B · 稠密主干',16,D,'start',600)+rect(15,41,760*9/26,38,B)+tx(30,65,'9B',16,F,'start',600)+tx(15,104,'GEV-26B · 混合专家主干（约 4B 激活 / 26B 总量）',16,D,'start',600)+rect(15,119,760*4/26,38,T)+rect(15+760*4/26,119,760*22/26,38,G)+tx(28,144,'4B',15,F)+tx(500,144,'其余专家权重',15,F,'middle');save(4,'图 3-4：Dense 与 MoE 模型的参数差异','基础模型标称规模。忽略适配器和附加组件，不是实际 FLOPs 测量。',s,178)
s=line(85,350,740,350,B)+line(85,350,85,25,B)+f'<path d="M85 350 L360 65 H740" fill="none" stroke="{T}" stroke-width="4"/>'+line(360,65,360,350,G,'5 4')+tx(180,160,'内存带宽限制',18,D)+tx(550,49,'计算能力限制',18,D,'middle')+tx(225,310,'Memory Bound',14,B,'middle')+tx(550,310,'Compute Bound',14,B,'middle')+tx(410,389,'Arithmetic Intensity（计算强度）',16,D,'middle')+f'<text x="24" y="180" transform="rotate(-90 24 180)" text-anchor="middle" fill="{D}" font-size="16">有效计算性能</text>';save(5,'图 3-5：模型推理性能的两类瓶颈','屋顶线模型原理示意。实际瓶颈受序列长度、批次及硬件影响。',s,410)
flow(6,'图 3-6：多问题业务决策评测结构',[('State：客户沟通记录','价格偏高，暂时不购买，希望下周再次联系'),('Q1 · Noul','是否有后续联系意愿？'),('Q2 · Score','当前购买意向等级？'),('Q3 · Choice','下一步应该执行什么动作？'),('Q4 · Noul','是否需要立即转人工？'),('Q5 · Choice','当前主要购买障碍是什么？')],'统一业务案例，不是评测数据集原始样本。')
flow('extra_typed','Typed Decisions · 评测数据规模',[('400','业务案例'),('5','每案例问题数'),('2,000','总决策问题')],'来源：Typed Decisions [R3-05]。',3)
flow('extra_gev','GEV · 不同评测口径',[('62.48','Decision Index 0.2.1 · 混合模式综合分'),('52.2%','Typed Decisions · 零样本准确率')],'来源：[R3-04] [R3-05]。两项指标不能直接比较。',2)
bars(7,'图 3-7：Typed Decisions 部分模型准确率',[(n,v,T if 'JEV' in n or 'GEV' in n or 'TypeSafe' in n else G) for n,v in [('Quyet-1.0-Large · 31B',79.1),('Amos 1 medium · 9B',76.45),('Amos 1 large · 27B',76.1),('signpost-d-9b',73.45),('Clef · 27B',72.8),('TypeSafe Jev 1.13',72.7),('GEV-26B-Decide',52.2),('Jeff-Qwen3.5-2B',51.1),('JEV-27B',49.5),('Jeff-Qwen3.5-0.8B',48.3),('类别先验基线',47)]],'来源：[R3-05]。400 个案例，2,000 个决策问题；不同提交者和请求方式可能不同。','%',100)
chart(8,'图 3-8：模型准确率与校准误差',[('Quyet',79.1,9.3,-6,18),('Amos 9B',76.45,10.3,-5,-12),('Clef',72.8,2.5,8,-10),('Jev 1.13',72.7,14.4,8,-10),('GEV',52.2,6.6,8,17),('JEV 27B',49.5,13.6,8,-10),('Prior',47,8.8,-8,-10)],'依据 [R3-05]。右下通常更理想，仍需考虑覆盖率与其他概率指标。',(40,82),(0,20),'准确率 %（向右更好）','ECE %（向下更好）',[40,50,60,70,80],[0,5,10,15,20])
chart(9,'图 3-9：风险与自动执行覆盖率',[],'教学假设曲线，非实际 JEV 结果。',(0,100),(0,22),'自动执行覆盖率 %','自动执行错误率 %',[0,20,40,60,80,100],[0,5,10,15,20], [('模型 A',[(10,.1),(20,.2),(40,.55),(60,1),(80,3),(100,10)]),('模型 B',[(10,.55),(20,1.1),(40,3),(60,6),(80,11),(100,18)])],1)
group(10,'图 3-10：不同参数规模的模型权重内存需求',[(n,p*2,p*.5) for n,p in [('Julia 1',.1443),('0.8B',.8),('2B',2),('4B',4),('9B',9),('26B',26),('35B',35)]],'理论权重，不含运行开销；不代表量化格式可用。',('BF16','4-bit'),' GB',70)
flow(11,'图 3-11：模型部署内存组成',[('模型权重','Backbone、Decision Head、Adapter'),('中间激活值','前向传播过程中的临时张量'),('缓存','KV Cache、共享上下文及其他缓存'),('运行时开销','推理框架、算子工作区、内存分配器'),('系统与其他服务','操作系统、API 服务、业务进程')],'占比受模型结构、长度、并发、推理实现影响，不使用固定比例。')
group(12,'图 3-12：量化对决策概率的潜在影响',[(f'动作 {n}',a,b) for n,a,b in zip('ABCD',[5,91,3,1],[10,76,11,3])],'教学假设：90% 自动执行阈值下，BF16 允许进入自动路径，INT4 升级二次判断。',('BF16 模型','INT4 模型'))
bars(13,'图 3-13：计算机界面操作实验',[('GEV-26B',85,T),('JEV-9B',200,B),('JEV-27B-VL',260,B)],'官方报告 [R3-04]：60 个多步骤任务，单张 B200，三者任务完成率均为 95%；特定浏览器操作原型。',' ms',260)
chart(14,'图 3-14：机器人机械臂仿真决策实验',[('GEV-26B',61,40,8,-10),('JEV-9B',163,50,8,-10),('JEV-27B-VL',239,75,-8,-10)],'官方模型卡 [R3-04]：20 个随机仿真场景。61ms/40%，163ms/50%，239ms/75%。样本较少。',(0,270),(0,100),'单次决策延迟 ms','任务成功率 %',[0,50,100,150,200,250],[0,20,40,60,80,100])
bars('extra_latency','第三方评测中的部分低延迟模型',[('Celeris-1.1 Decision',56),('Elephant 9B',70),('TypeSafe Jev 1.14',92)],'来源：[R3-07]。特定单任务耗时，非 P95 API 延迟。',' ms',100)
s=tx(15,25,'单请求推理 · 完整响应时间',17,D,'start',600)+rect(15,40,120,44,G)+rect(145,40,490,44,B)+rect(645,40,140,44,L)+tx(75,68,'请求',15,F,'middle')+tx(390,68,'模型计算',15,F,'middle')+tx(715,68,'返回',15,D,'middle')+tx(15,120,'批量推理 · 单位计算成本',17,D,'start',600)
for i in range(32):s+=rect(15+i%8*97,135+i//8*36,89,29,L)+tx(59+i%8*97,155+i//8*36,str(i+1),12,D,'middle')
s+=arrow(400,278,400,299)+rect(100,302,600,48,T)+tx(400,332,'GPU Batch Forward · 共享计算资源',16,F,'middle',600);save(15,'图 3-15：单请求延迟与批处理效率','批处理可以降低平均每个决策的资源消耗，但也可能引入等待时间。',s,365)
flow(16,'图 3-16：统一业务决策评测架构',[('统一业务数据集','客户对话、业务状态、候选动作、真实标签'),('A · 传统机器学习','LR / XGBoost'),('B · 深度学习分类','BERT / NLI'),('C · 生成式语言模型','LLM + JSON'),('D · 优化语言模型','LLM + 单 Token / Logits'),('E · 专用决策模型','JEV / GEV / Decider'),('Evaluation Engine','准确率、F1、P50/P95、ECE、风险覆盖、泛化、成本')],'公平对照：算法级、模型级、业务级分别控制变量。')
bars(17,'图 3-17：本次自主实验准确率',[('LR',87.9,T),('MLP',86.8,B),('HistGB',82.1,B)],'第三章原文报告的合成数据实测结果。近似线性数据天然有利于 LR，不能外推。','%',100)
bars(18,'图 3-18：本次自主实验概率校准误差',[('LR',1.97,T),('HistGB',3.67,G),('MLP',7.73,G)],'第三章原文报告值。ECE 越低越好，但不能单独评价模型。','%',10)
bars(19,'图 3-19：CPU 单样本推理延迟',[('MLP',.017967,T),('LR',.0340165,B),('HistGB',1.860599,B)],'第三章原文报告的 CPU P50；包含部分预测接口开销，不含文本处理、通信或业务执行。',' ms',3,True,.01)
flow('extra_head','Lab 3-02 · 输出头独立计算实验',[('0.0084 ms','24 槽位决策头 · 中位时间'),('118.76 ms','150,000 词表输出头 · 中位时间'),('6,250 倍','权重矩阵大小之比')],'原文报告值；仅测试随机初始化线性层，较大矩阵约 2.46 GB FP32。',3)
flow('extra_distill','Lab 3-03 · 第二章实验复核',[('100%','教师动作一致率'),('0.00000348','测试集 KL 散度'),('0.000000','候选重排误差'),('8','可训练参数')],'原文报告值；合成数据原理验证，不是自然语言泛化实测。',2)
flow('extra_price','TypeSafe Jev · 官方公开报价',[('$0.042 / 百万输入 Token','输出 Token 免费；无额外请求费用'),('80 请求/s','初始请求速率限制'),('100,000 Token/s','初始 Token 速率限制')],'原章核查日期 2026-11-30；来源：[R3-11]。')
bars(20,'图 3-20：部分决策模型的百万任务成本',[('Celeris-1.1 Decision',14,T),('Decider v1.2',68,G),('Drex Max v1.1',102,G),('Clef',859,G)],'来源：[R3-07]。美元/百万标准评测任务；非统一 Token 单价，质量不同。',' USD',859)
flow(21,'图 3-21：企业 AI 决策系统成本结构',[('模型成本','Token、API、推理费用'),('基础设施成本','GPU、服务器、存储'),('开发成本','集成、数据、评测'),('运维成本','监控、更新、稳定性'),('人工成本','审核、接管、异常处理'),('错误成本','返工、投诉、业务损失')],'TCO 六类成本。',2)
group(22,'图 3-22：复杂推理任务的快慢决策对比',[('扫雷逻辑判断',21,86),('四子棋单步判断',54,99.5),('Wordle 候选词判断',52,100),('数独判断',76,99.5)],'AutoTrust 官方实验 [R3-04]；特定生成式谜题任务，不能外推。',('System 1','自适应思考'))
s='';xs=[15,290,455,630];s+=rect(8,5,784,38,B);headers=['评测','System 1','自适应','思考比例'];s+=''.join(tx(x,30,v,14,F,'start',600) for x,v in zip(xs,headers))
for i,row in enumerate([('BFCL','94.4','96','7%'),('API-Bank','84.3','86','18%'),('CLINC150+OOS','93.3','94.4','10%'),('ToolRet','66.8','66.9','84%'),('BANKING77','88','85','19%')]):
 y=49+i*42;s+=rect(8,y,784,38,L if i%2==0 else F,r=3)+''.join(tx(x,y+25,v,14,W if i==4 and j==2 else D) for j,(x,v) in enumerate(zip(xs,row)))
save(23,'图 3-23：工具调用与分类任务的快慢决策对比','来源：[R3-04]。BFCL/API-Bank 准确率类指标；CLINC150/BANKING77 Macro-F1；ToolRet nDCG@10。',s,267)
bars(24,'图 3-24：快慢路径的时间尺度差异',[('快速判断',.045,T),('自适应 + 推测解码',7.7,B),('自适应思考',13.4,B),('复杂任务 P90',33,B)],'来源：[R3-04]。45ms 与复杂任务估算值不同统计口径；仅展示时间量级。',' s',40,True,.01)
s=rect(160,10,480,55,L,ST)+tx(400,33,'业务请求',17,D,'middle',600)+tx(400,53,'状态 · 任务 · 候选动作 · 业务约束',13,D,'middle')+arrow(400,65,400,83)+rect(160,85,480,55,B)+tx(400,109,'Policy Router（策略路由器）',17,F,'middle',600)+tx(400,130,'规则 · 任务类型 · 时间预算 · 风险等级',13,F,'middle')
for i,(a,b,c) in enumerate([('LEVEL 0 · 规则 / ML','确定性判断与结构化预测',L),('LEVEL 1 · Decision Model','动态语义选择与评分',T),('LEVEL 2 · Reasoning LLM','复杂推理与开放式生成',B),('LEVEL 3 · HITL 人在环','高风险与异常业务审核',L)]):
 x=8+i*198;fg=F if c in [T,B] else D;s+=line(400,140,400,155)+line(107,155,701,155)+arrow(x+99,155,x+99,175)+rect(x,177,190,82,c,ST if c==L else 'none')+tx(x+95,205,a,13,fg,'middle',600)+tx(x+95,230,b,12,fg,'middle')+line(x+95,259,x+95,276)
s+=line(103,276,697,276)+arrow(400,276,400,295)+rect(160,298,480,55,L,ST)+tx(400,321,'Decision Gateway（决策网关）',16,D,'middle',600)+tx(400,341,'统一结果 · 阈值 · 权限 · 审计',13,D,'middle')+arrow(400,353,400,372)+rect(160,375,480,42,T)+tx(400,401,'Tool / Skill / Workflow 执行层',16,F,'middle',600);save(25,'图 3-25：多级决策与计算预算治理架构','本系列研究设计，非厂商现有实现。各路径可独立运行或按条件升级。',s,430)
s='';cx,cy=400,200;names=['准确率','泛化能力','概率校准','决策延迟','吞吐量','部署难度','运行成本','生态成熟度'];pt=lambda i,r:(cx+math.cos(-math.pi/2+i*math.pi/4)*r,cy+math.sin(-math.pi/2+i*math.pi/4)*r)
for r in [35,70,105,140]:s+='<polygon points="'+' '.join(f'{x},{y}' for x,y in [pt(i,r) for i in range(8)])+f'" fill="none" stroke="{ST}"/>'
for i,n in enumerate(names):
 x,y=pt(i,140);xx,yy=pt(i,177);s+=line(cx,cy,x,y,ST)+tx(xx,yy+5,n,14,D,'middle')
for vals,c in [([85,78,75,90,85,55,80,65],T),([90,92,55,40,50,78,48,95],B)]:s+='<polygon points="'+' '.join(f'{x},{y}' for x,y in [pt(i,1.4*v) for i,v in enumerate(vals)])+f'" fill="{c}" fill-opacity=".13" stroke="{c}" stroke-width="2.5"/>'
s+=rect(230,410,14,14,T)+tx(250,422,'假设候选方案 A',13)+rect(440,410,14,14,B)+tx(460,422,'假设候选方案 B',13);save(26,'图 3-26：企业决策模型综合评价体系','教学框架。分数为构造数据，统一越高越好，不代表真实模型评价。',s,440)
s='';x=15
for v,c in [(4,T),(11,'#7795ae'),(5,G)]:s+=rect(x,15,770*v/20,30,c,r=0);x+=770*v/20
for i,(n,v,c) in enumerate([('达到当前理论、设计或公开证据目标',4,T),('已获得阶段性证据，仍需补充实验',11,'#7795ae'),('关键实验尚未执行',5,G)]):s+=rect(15,65+i*35,15,15,c)+tx(42,78+i*35,n,15)+tx(785,78+i*35,f'{v} 项',16,D,'end',600)
save(27,'图 3-27：20 项研究债务当前状态','阶段性完成不等于全部技术假设通过生产级验证。',s,180)
flow(28,'图 3-28：企业决策模型评测与选型全景图',[('01 · 业务需求层','任务类型 · 输入输出 · 响应时间 · 风险 · 成本'),('02 · Model Registry','模型版本、参数、许可证、能力、运行环境'),('03 · 多技术路线候选层','Rule / ML · BERT / NLI · Decision Model · LLM'),('04 · 统一评测层','Quality · Reliability · Performance · Robustness'),('05 · 工程部署层','CPU / Mac / GPU / Cloud API · 量化、内存、并发'),('06 · 经济评估层','TCO · Performance-Cost Frontier · 错误成本'),('07 · Model Selection & Decision Policy','最低合理计算成本 + 业务质量约束'),('08 · Agent Harness','路由、执行、权限、审计、反馈与持续评测'),('持续评测与模型更新闭环','Bad Case → Benchmark → Registry → Policy')],'前三章知识整合形成的工程参考架构。')
(OUT/'manifest.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
print('diagrams:',len(meta))
