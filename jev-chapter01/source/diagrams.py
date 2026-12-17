from pathlib import Path
from html import escape as E
import math, unicodedata
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'; ASSETS.mkdir(exist_ok=True)
TEAL='#087f8c'; NAVY='#526680'; TEXT='#233447'; MUTED='#526579'; BORDER='#cbd8e1'; LIGHT='#f1f6f9'; WHITE='#ffffff'

def wrap(s,maxunits):
    lines=[]; line=''; n=0
    for ch in s:
        if ch=='\n': lines.append(line);line='';n=0;continue
        u=2 if unicodedata.east_asian_width(ch) in 'WFA' else 1
        if n+u>maxunits and line: lines.append(line);line='';n=0
        line+=ch;n+=u
    if line:lines.append(line)
    return lines
class SVG:
    def __init__(self,w=760,h=400):self.w=w;self.h=h;self.p=[]
    def rect(self,x,y,w,h,fill=LIGHT,stroke=BORDER,r=12):self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>')
    def text(self,x,y,s,size=17,color=TEXT,anchor='middle',weight=400):self.p.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{E(str(s))}</text>')
    def lines(self,x,y,s,w,size=15,color=MUTED,anchor='middle',weight=400):
        ll=wrap(s,int(w/(size*.53))); 
        for i,l in enumerate(ll):self.text(x,y+i*(size+5),l,size,color,anchor,weight)
        return len(ll)
    def node(self,x,y,w,h,title,desc='',color='plain'):
        fill={'teal':TEAL,'navy':NAVY,'plain':LIGHT,'white':WHITE}.get(color,color); ink=WHITE if color in ['teal','navy'] else TEXT
        sub='#e3f2f4' if color in ['teal','navy'] else MUTED
        self.rect(x,y,w,h,fill,fill if color in ['teal','navy'] else BORDER)
        tl=wrap(title,int((w-24)/(18*.53))); dl=wrap(desc,int((w-24)/(15*.53))) if desc else []
        total=len(tl)*23+len(dl)*20+(5 if dl else 0)
        top=y+(h-total)/2+17
        for i,l in enumerate(tl):self.text(x+w/2,top+i*23,l,18,ink,weight=650)
        for i,l in enumerate(dl):self.text(x+w/2,top+len(tl)*23+3+i*20,l,15,sub)
    def line(self,x1,y1,x2,y2,arrow=True,color='#8295a6',dash=''):
        self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.7" {"marker-end=\"url(#arrow)\"" if arrow else ""} {f"stroke-dasharray=\"{dash}\"" if dash else ""}/>')
    def path(self,d,arrow=True,color='#8295a6',width=1.7,dash=''):
        self.p.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}" {"marker-end=\"url(#arrow)\"" if arrow else ""} {f"stroke-dasharray=\"{dash}\"" if dash else ""}/>')
    def circle(self,x,y,r,fill,stroke='none'):self.p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>')
    def save(self,name,title):
        content=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{E(title)}" font-family="-apple-system,BlinkMacSystemFont, Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif"><title>{E(title)}</title><defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 z" fill="#8295a6"/></marker></defs><rect width="100%" height="100%" fill="#ffffff" rx="10"/>{"".join(self.p)}</svg>'
        (ASSETS/f'{name}.svg').write_text(content,encoding='utf-8'); return name

def flow(name,title,rows,w=760):
    # rows are lists of nodes (title, description, color), optional explicit heights
    heights=[]
    for row in rows:
        count=len(row); bw=(w-56-(count-1)*20)/count
        maxh=0
        for t,d,c in row:
            maxh=max(maxh,len(wrap(t,int((bw-24)/(18*.53))))*23 + (len(wrap(d,int((bw-24)/(15*.53))))*20+5 if d else 0)+24)
        heights.append(max(66,maxh))
    h=36+sum(heights)+36*(len(rows)-1);s=SVG(w,h); y=18; prev=[]
    for row,rh in zip(rows,heights):
        count=len(row); bw=(w-56-(count-1)*20)/count; cur=[]
        for j,(t,d,c) in enumerate(row):
            x=28+j*(bw+20);cur.append((x+bw/2,y,y+rh));s.node(x,y,bw,rh,t,d,c)
        if prev:
            mid=(prev[0][2]+y)/2
            if len(prev)==len(cur):
                for a,b in zip(prev,cur):s.path(f'M{a[0]} {a[2]} V{mid} H{b[0]} V{y-3}')
            else:
                for a in prev:s.path(f'M{a[0]} {a[2]} V{mid}',False)
                s.line(min([a[0] for a in prev+cur]),mid,max([a[0] for a in prev+cur]),mid,False)
                for b in cur:s.line(b[0],mid,b[0],y-3)
        prev=cur;y+=rh+36
    return s.save(name,title)

def n(t,d='',c='plain'):return (t,d,c)
def timeline(name,title,items):
    s=SVG(760,36+sum(max(89,46+len(wrap(d,74))*20) for _,_,d in items)); y=20
    s.line(35,y+12,35,s.h-38,False,'#b7c9d4')
    for i,(date,t,d) in enumerate(items):
        s.circle(35,y+12,9,TEAL if i==len(items)-1 else NAVY)
        s.text(61,y+12,date,14,TEAL,'start',650);s.text(61,y+38,t,19,TEXT,'start',650)
        cnt=s.lines(61,y+61,d,665,15,MUTED,'start');y+=max(89,46+cnt*20)
    s.save(name,title)

def bar(name,title,items,suffix='%',log=False):
    h=46+len(items)*45;s=SVG(760,h)
    for i,(label,v,c) in enumerate(items):
        y=16+i*45;s.text(8,y+20,label,16,TEXT,'start');s.rect(215,y,450,25,'#edf2f6','none',5)
        frac=math.log10(v/.05)/math.log10(100/.05) if log else v/100
        s.rect(215,y,max(2,450*frac),25,c,'none',5);s.text(675,y+19,f'{v:g}{suffix}',15,TEXT,'start',650)
    s.save(name,title)

def build():
    flow('fig01','图 1-1：企业智能客服中的决策与生成',[[n('客户发起请求','我的订单被重复扣款了，帮我处理一下。')],[n('01 意图识别 · 决策任务','判断客户属于退款、投诉还是售前咨询')],[n('02 任务路由 · 决策任务','选择财务、售后或销售工作流')],[n('03 工具选择 · 决策任务','查询订单、查询支付记录或查询退款记录')],[n('04 风险判断 · 决策任务','确定是否需要人工审批')],[n('05 业务动作选择 · 决策任务','退款、继续核查或转接人工')],[n('06 生成客户回复 · 生成任务','根据实际处理结果生成自然、完整的回复。','navy')]])
    flow('fig02','图 1-2：生成式决策与直接决策的计算路径',[[n('路径 A：生成式 LLM','输入上下文与指令','navy'),n('路径 B：直接决策模型','输入上下文、问题与候选选项','teal')],[n('Prefill（输入预填充计算）'),n('神经网络前向计算','Decision Head（决策头）','teal')],[n('Decode（逐步解码生成）','Token 1 → Token 2 → Token 3 → Token N','navy'),n('候选概率','售后 96% · 销售 3% · 其他 1%')],[n('解析输出、校验、业务执行'),n('业务策略校验与执行')]])
    timeline('fig03','图 1-3：人工智能相关决策技术的发展脉络',[
      ('1950s—1980s','规则引擎与专家系统','人类显式编写知识与判断条件，计算机根据确定性逻辑进行决策。IF 条件满足 → THEN 执行动作'),('1980s—2000s','统计机器学习','从历史数据中学习概率关系，形成分类、回归与预测能力。代表：逻辑回归、决策树、SVM（支持向量机）'),('2000s—2010s','集成学习与深度学习','提升复杂模式识别能力，逐步减少手工特征工程。代表：随机森林、CNN、RNN、XGBoost'),('2017—2020','Transformer 与预训练模型','通过大规模预训练学习可迁移的语义表示。代表：BERT、GPT、基于自然语言推断的零样本分类'),('2020—2024','通用大语言模型','通过自然语言指令解决不同任务，并具备上下文学习和生成能力。代表：GPT、Llama、Qwen、DeepSeek'),('2024—2026','推理模型与 Agent 系统','模型参与复杂任务规划、工具调用、环境交互与多步骤执行。'),('2026 年 · 本系列研究重点','通用类型化决策模型','尝试保留通用语义理解能力，同时将判断结果限制在软件定义的输出空间内。代表：TypeSafe Jev、AutoTrust JEV / GEV、Perplexity Decider')])
    timeline('fig04','图 1-4：新一轮类型化决策模型发展时间线',[
      ('2026.09.15','TypeSafe 正式发布 Jev','将 System One Model 作为独立的模型产品方向。 [R01]'),('2026.09.29','出现独立学术评测','《Evaluating and Benchmarking the System One Model Jev》研究开始评估其决策能力。 [R07]'),('2026.10','开放权重决策模型生态扩展','AutoTrust JEV、GEV 及 Perplexity Decider 等实现进入公开技术讨论与评测。'),('2026.10','TypeSafe Jev 1.14','开始进一步探索图像输入、新决策类型和更长上下文。'),('2026.11.09','Hugging Face Transformers 接入 JEV','决策模型逐步进入通用模型加载与推理工具体系。 [R03]'),('2026.11.12','Perplexity Decider v1.3 技术报告','进一步拓展类型化判断与证据片段提取能力。 [R06]'),('2026.11','决策模型标准化与研究进一步展开','Hugging Face 推动通用决策接口，研究者开始对不同决策头进行受控实验。 [R02, R08]')])
    flow('fig05','图 1-5：类型化决策模型的通用逻辑结构',[[n('State 状态','文本、图片、JSON、业务数据、会话记录'),n('Question 问题','判断目标、候选选项、评分标准、约束')],[n('Backbone（主干网络）','上下文理解与语义表示','navy')],[n('Decision Head（决策头）','候选选项评分与概率计算','teal')],[n('Choice','类别选择'),n('Score','等级评分'),n('Noul','真假判断')]])
    s=SVG(760,455);x0,y0,x1,y1=92,366,696,36
    for v in range(0,101,20):
        x=x0+(x1-x0)*v/100;y=y0-(y0-y1)*v/100;s.line(x0,y,x1,y,False,'#e3e9ee');s.text(x0-15,y+5,f'{v}%',14,MUTED,'end');s.text(x,y0+24,f'{v}%',14,MUTED)
    s.path(f'M{x0} {y1} V{y0} H{x1}',False,TEXT);s.text(395,416,'模型预测置信度',16);s.p.append('<text transform="translate(23 200) rotate(-90)" text-anchor="middle" font-size="16" fill="#233447">实际正确率</text>')
    for vals,c,dash in [([0,20,40,60,80,100],'#94a3b8','6 5'),([0,18,39,58,77,97],TEAL,''),([0,10,21,34,48,64],'#d97706','')]:
        points=[(x0+(x1-x0)*i/5,y0-(y0-y1)*v/100) for i,v in enumerate(vals)];s.path('M'+' L'.join(f'{x} {y}' for x,y in points),False,c,3,dash)
        if not dash:
            for x,y in points:s.circle(x,y,3,c)
    for i,(t,c) in enumerate([('理想校准','#94a3b8'),('较好校准',TEAL),('过度自信','#d97706')]):s.line(118+i*180,438,146+i*180,438,False,c);s.text(155+i*180,443,t,14,MUTED,'start')
    s.save('fig06','图 1-6：概率校准与实际准确率')
    s=SVG(760,460);s.rect(12,12,736,432,'#f8fafb',BORDER);s.text(28,39,'AI（人工智能）',20,TEXT,'start',650);s.rect(28,56,704,323,'#f1f5f8',BORDER);s.text(45,82,'ML（机器学习）',18,TEXT,'start',650);s.rect(45,98,670,224,'#e7eef4','#9fb1c1');s.text(62,124,'DL（深度学习）',18,TEXT,'start',650);s.rect(64,140,632,118,'#dce6ef','#9fb1c1');s.text(82,163,'预训练 Transformer 模型',17,TEXT,'start');s.node(82,179,286,61,'生成式 LLM','','navy');s.node(392,179,286,61,'JEV / GEV','','teal');s.text(380,293,'CNN · RNN · 其他深度网络',17);s.node(45,332,670,35,'LR · SVM · 决策树 · XGBoost','','white');s.text(380,415,'专家系统 · 符号推理 · 规则系统',18);s.save('fig07','图 1-7：JEV 在人工智能技术体系中的位置')
    flow('fig08','图 1-8：生成头与决策头的区别',[[n('输入 Token 序列')],[n('预训练 Transformer Backbone','Embedding（嵌入层） · Attention（注意力机制） · FFN（前馈神经网络） · Hidden State（隐藏状态表示）')],[n('LM Head（语言模型输出头）','整个词表的预测分数','navy'),n('Decision Head（专用决策输出头）','有限候选选项的分数','teal')],[n('自回归生成','继续预测后续 Token'),n('结构化决策','类别、等级、概率')]])
    s=SVG(760,460);s.path('M82 25 V390 H728',False,TEXT);s.text(399,444,'输出空间的开放程度',16);s.text(82,415,'固定',14,MUTED,'start');s.text(728,415,'开放',14,MUTED,'end');s.p.append('<text transform="translate(24 210) rotate(-90)" text-anchor="middle" font-size="16" fill="#233447">任务适用范围与通用性</text>');s.text(68,40,'高',14,MUTED,'end');s.text(68,387,'低',14,MUTED,'end')
    for x,y,rx,ry,t,d,c in [(165,335,74,32,'规则引擎','','#e5ebef'),(225,255,99,40,'传统 ML','','#dce5ed'),(298,168,124,44,'BERT / 零样本','分类模型','#dce5ed'),(425,94,115,47,'JEV / GEV','受约束的语义决策','#d4f0ef'),(643,67,70,39,'LLM','',NAVY)]:
        s.p.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" stroke="{TEAL if "JEV" in t else BORDER}"/>')
        s.text(x,y+(6 if not d else -3),t,18,WHITE if c==NAVY else (TEAL if 'JEV' in t else TEXT),weight=650)
        if d:s.text(x,y+19,d,14,MUTED)
    s.save('fig09','图 1-9：不同模型的应用能力定位')
    flow('fig10','图 1-10：快速决策与深度思考的协同架构',[[n('用户请求 / 业务事件')],[n('System 1 · 快速决策','候选判断、复杂度识别、风险初判','teal')],[n('业务策略','风险、置信度、任务类型')],[n('直接执行','简单且可靠 · Tool / Skill'),n('System 2','复杂或不确定 · LLM 深度思考','navy'),n('拦截审核','高风险或无权限 · 规则 / 人工')],[n('统一执行与治理层','验证 · 权限 · 状态 · 日志 · 反馈')]])
    s=SVG(760,300);s.node(220,15,320,80,'Agent 智能体','Policy（策略网络）','teal');s.node(220,205,320,80,'Environment','业务或物理环境','navy');s.line(480,95,480,202);s.line(280,205,280,98);s.text(495,150,'动作 a',17,TEXT,'start');s.text(264,140,'状态 s',17,TEXT,'end');s.text(264,165,'奖励 r',17,TEXT,'end');s.save('fig11','图 1-11：强化学习的基本交互机制')
    flow('fig12','图 1-12：重排序模型与决策模型',[[n('Reranker','Query + 候选文档'),n('Decision Model','状态 + 问题 + 动作')],[n('文档相关性评价','','navy'),n('语义决策评价','','teal')],[n('文档 A：0.94\n文档 B：0.76\n文档 C：0.32','输出相关性排序'),n('直接回答：72%\n继续检索：23%\n拒绝回答：5%','输出候选动作判断')]])
    flow('fig13','图 1-13：世界模型与决策模型的协同关系',[[n('当前环境状态')],[n('World Model 世界模型','理解环境与预测动作后果')],[n('动作 A','预测后果 A'),n('动作 B','预测后果 B'),n('动作 C','预测后果 C')],[n('Decision Model 决策模型','结合目标与约束评价候选动作','teal')],[n('安全校验与动作执行')]])
    flow('fig14','图 1-14：决策相关技术能力地图',[[n('World Model','理解状态与预测未来'),n('Reward Model','评价行为或结果'),n('Reranker','候选对象相关性排序'),n('Rule Engine','确定性条件与约束')],[n('Decision Model','基于目标与上下文评价候选选项','teal')],[n('LLM','复杂推理与内容生成','navy'),n('Harness','执行与治理','navy')]])
    flow('fig15','图 1-15：智能销售 Agent 的混合决策架构',[[n('客户语音 / 在线会话')],[n('ASR（自动语音识别）与上下文构建','当前表达 · CRM 客户数据 · 历史沟通')],[n('确定性规则层','联系授权、黑名单、退订状态、优惠权限')],[n('传统机器学习','客户成交概率预测 · 历史客户价值评估'),n('JEV 决策模型','客户实时意图判断 · 候选业务动作选择','teal')],[n('策略融合与风险校验')],[n('模板回复','简单问题'),n('LLM 回复','复杂问题','navy'),n('人工接管','特殊情况')],[n('Harness 统一执行层','CRM 更新 · 跟进任务 · 工具调用 · 权限与日志')],[n('业务结果与数据闭环','真实 QA · Bad Case（失败案例）· 转化结果 · 模型评测')]])
    s=SVG(760,514)
    items=[('AI Agent','意图识别、工具选择、任务路由、结果验证','优先研究'),('智能客服','客户分类、售后分流、转人工判断','优先研究'),('智能营销','客户意向、跟进策略、话术路径','优先研究'),('AI Coding','上下文筛选、工具路由、操作风险判断','优先研究'),('电子商务','商品分类、评价质检、售后流程','重点探索'),('内容与安全治理','内容审核、异常识别、输出验证','重点探索'),('工业制造','告警分级、异常辅助判断、任务调度','审慎验证'),('具身智能','视觉判断、候选动作选择、任务规划辅助','审慎验证')]
    for i,(t,d,p) in enumerate(items):
        x=12+i%2*374;y=10+i//2*126;s.node(x,y,362,114,t,d+' · '+p,'white')
    s.save('fig16','图 1-16：类型化决策模型的潜在应用领域')
    s=SVG(760,632);s.node(16,10,728,52,'明确业务目标、输入、输出与约束','','navy');s.line(240,62,240,83)
    for i,(q,a) in enumerate([('是否存在确定性规则？','规则引擎'),('是否为结构化预测？','传统 ML'),('是否为稳定的固定分类？','小型分类模型'),('是否为动态候选语义判断？','JEV / 零样本'),('是否需要开放式生成？','LLM')]):
        y=86+i*86;s.node(16,y,448,54,q);s.line(464,y+27,505,y+27);s.text(486,y+18,'是',13);s.node(510,y,234,54,a,'','teal' if i==3 else 'plain')
        if i<4:s.line(240,y+54,240,y+83);s.text(255,y+73,'否',13,MUTED,'start')
        else:s.line(240,y+54,240,y+81);s.text(255,y+73,'其他',13,MUTED,'start')
    s.node(16,516,728,64,'考虑专用算法、工具或混合架构','最终通过业务实验确定技术路线','navy');s.text(380,610,'全链路增加规则、权限、风险及成本校验',17);s.save('fig17','图 1-17：企业 AI 决策技术选型路径')
    bar('choice','Choice 决策结果示例',[('财务与支付',97,TEAL),('技术支持',2,'#94a3b8'),('销售咨询',1,'#94a3b8')])
    s=SVG(760,280);s.text(24,30,'最可能的意向等级：3 / 5',20,TEAL,'start',650);s.line(36,232,730,232,False,BORDER)
    for i,v in enumerate([1,3,16,62,15,3]):
        x=61+i*115;h=v*2.6;s.rect(x,232-h,68,h,TEAL if i==3 else '#94a3b8','none',4);s.text(x+34,222-h,f'{v}%',15);s.text(x+34,255,str(i),16)
    s.save('score','Score 决策结果示例')
    bar('params','不同模型的代表性参数规模',[('BERT Base',.11,'#94a3b8'),('BERT Large',.34,'#94a3b8'),('JEV-9B',9,TEAL),('GEV-26B',26,TEAL),('JEV-27B',27,TEAL),('JEV-35B',35,TEAL),('Qwen-72B 示例',72,NAVY)],'B',True)
    flow('bert','BERT 分类架构',[[n('客户对话文本')],[n('BERT Encoder（编码器）','文本语义特征提取')],[n('Classification Head（分类头）','训练时定义五种业务类别','navy')],[n('预测类别：创建跟进任务')]])
    bar('sales_probs','JEV 候选动作概率模拟',[('继续介绍价值',7,'#94a3b8'),('提供优惠方案',1,'#94a3b8'),('创建跟进任务',86,TEAL),('转接人工销售',4,'#94a3b8'),('停止后续联系',2,'#94a3b8')])
    bar('benchmark','部分模型公开决策评测准确率',[(t,v,TEAL if t.startswith(('JEV','GEV','TypeSafe')) else '#94a3b8') for t,v in [('FastBrain-9B',75.25),('d3-mini 4B',74.3),('TypeSafe Jev 1.13',72.7),('JEV-35B',70),('JEV-27B-VL',68.8),('Qwen3.8-27B',66.1),('GEV-26B-Decide',52.2),('JEV-27B',49.5)]])
if __name__=='__main__':build()
