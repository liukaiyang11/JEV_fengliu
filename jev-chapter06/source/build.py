from pathlib import Path
import json, html, math, re, mistune
ROOT=Path(__file__).resolve().parent
A=ROOT/'assets'; D=A/'diagrams'; E=ROOT/'engineering/decision-harness-v01'
esc=lambda x:html.escape(str(x),quote=True)
# SVG diagrams are standalone, with vector text and no remote fonts/assets.
colors={'accent':'#087f8c','dark':'#526680','light':'#edf4f5','ink':'#23374d','line':'#a8bdc9'}
def txt(x,y,s,size=16,color='#23374d',bold=False,anchor='middle'):
 return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" fill="{color}">{esc(s)}</text>'
def rect(x,y,w,h,fill,stroke='none',rx=9):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'
def arrow(x,y,x2,y2):return f'<path d="M{x} {y} L{x2} {y2}" fill="none" stroke="#7795ae" stroke-width="2.2" marker-end="url(#arr)"/>'
def splittext(s,maxlen):
 # Approximate visual width: CJK chars 2 units, latin 1. Break primarily on spaces; no truncation.
 out=[]; cur=''; units=0
 for ch in s:
  n=2 if ord(ch)>255 else 1
  if cur and units+n>maxlen:out.append(cur);cur='';units=0
  cur+=ch;units+=n
 if cur:out.append(cur)
 return out

def boxtext(x,y,w,h,s,fill='#edf4f5',stroke='#c8d7df',size=17,color='#23374d',bold=False):
 lines=splittext(s,int((w-24)/(size*.57))); lineheight=size*1.3
 return rect(x,y,w,h,fill,stroke)+''.join(txt(x+w/2,y+h/2-(len(lines)-1)*lineheight/2+size*.32+i*lineheight,line,size,color,bold) for i,line in enumerate(lines))
def svgwrap(w,h,body,title):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}" font-family="system-ui, PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif"><title>{esc(title)}</title><defs><marker id="arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7Z" fill="#7795ae"/></marker></defs><rect width="{w}" height="{h}" fill="#f8fafc" rx="12"/>{body}</svg>'
def diagram(d):
 kind=d.get('kind','flow');w=800;parts=[]
 if kind=='flow':
  y=22
  for i,row in enumerate(d['rows']):
   if i:parts.append(arrow(400,y-30,400,y-5))
   fill='#087f8c' if i in d.get('accent',[]) else '#526680' if i in d.get('dark',[]) else '#fff';dark=fill!='#fff';color='#fff' if dark else '#23374d'
   if len(row)==1:
    h=56;parts.append(boxtext(50,y,700,h,row[0],fill,'none' if dark else '#c8d7df',18,color,True))
   else:
    n=len(row)-1;cols=1 if n==1 else 2 if n==2 or n==4 else 3 if n in (3,6) else 2;bw=(664-(cols-1)*10)/cols;nr=math.ceil(n/cols);h=48+nr*48+max(0,nr-1)*8+16
    parts.append(rect(50,y,700,h,fill,'none' if dark else '#c8d7df'))
    parts.append(txt(400,y+30,row[0],18,color,True))
    for j,s in enumerate(row[1:]):parts.append(boxtext(68+(j%cols)*(bw+10),y+44+(j//cols)*56,bw,48,s,'#fff' if dark else '#edf4f5','none',14,'#23374d'))
   y+=h+30
  h=y-8
 elif kind=='matrix':
  cards=d['cards'];h=24+math.ceil(len(cards)/2)*133
  for i,(a,b,c) in enumerate(cards):
   x=24+i%2*382;y=18+i//2*133
   parts.extend([rect(x,y,370,117,'#fff','#c8d7df'),txt(x+18,y+30,a,19,'#087f8c',True,'start'),txt(x+18,y+61,b,16,'#23374d',True,'start'),txt(x+18,y+87,c,14,'#526680',False,'start')])
 elif kind in ('compare','compare3'):
  columns=d.get('columns') or [d['left'],d['right']];n=len(columns);bw=(w-40-(n-1)*14)/n;maxy=0
  for i,col in enumerate(columns):
   x=20+i*(bw+14);y=20
   for j,row in enumerate(col):
    height=70 if len(row)<=2 else 36+len(row)*26
    if j:parts.append(arrow(x+bw/2,y-24,x+bw/2,y-4))
    fill='#087f8c' if (j==2 and n==3) or (j==1 and i==1) else '#526680' if j==1 and i==0 else '#fff';dark=fill!='#fff';parts.append(rect(x,y,bw,height,fill,'none' if dark else '#c8d7df'))
    all_lines=[]
    for s in row:all_lines+=splittext(s,int((bw-18)/8.2))
    for k,s in enumerate(all_lines):parts.append(txt(x+bw/2,y+height/2-(len(all_lines)-1)*11+5+22*k,s,15,'#fff' if dark else '#23374d',k==0))
    y+=height+24
   maxy=max(maxy,y)
  h=maxy
  if d.get('footer'):parts.append(boxtext(55,h,690,60,d['footer'],'#087f8c','none',17,'#fff',True));h+=76
 elif kind=='donut':
  h=250;parts.extend([f'<circle cx="210" cy="125" r="82" fill="none" stroke="#d8e3e8" stroke-width="24"/><circle cx="210" cy="125" r="82" fill="none" stroke="#087f8c" stroke-width="24" stroke-dasharray="{2*math.pi*82*.625} {2*math.pi*82*.375}" transform="rotate(-90 210 125)"/>',txt(210,122,'62.5%',34,'#087f8c',True),txt(210,150,'样本准确率',16),txt(385,66,'正确判断    5 / 8',23,'#23374d',True,'start'),txt(385,108,'错误判断    3 / 8',23,'#23374d',True,'start'),txt(385,160,'假阳性 · 误拦截  2',17,'#526680',False,'start'),txt(385,192,'假阴性 · 漏检      1',17,'#526680',False,'start')])
 elif kind=='cycle':
  h=460;cx=400;cy=230;r=164;coords=[]
  for i in range(6):a=math.radians(-90+i*60);coords.append((cx+r*math.cos(a),cy+r*math.sin(a)))
  for i,(x,y) in enumerate(coords):
   a=math.radians(-90+i*60+23);b=math.radians(-90+(i+1)*60-23);parts.append(f'<path d="M{cx+r*math.cos(a):.1f} {cy+r*math.sin(a):.1f} A{r} {r} 0 0 1 {cx+r*math.cos(b):.1f} {cy+r*math.sin(b):.1f}" fill="none" stroke="#7795ae" stroke-width="2.5" marker-end="url(#arr)"/>')
  for i,(x,y) in enumerate(coords):parts.append(rect(x-84,y-32,168,64,'#087f8c' if i in (2,3) else '#526680'));parts.append(txt(x,y-5,f'0{i+1}',12,'#d7ebee'));parts.append(txt(x,y+17,d['nodes'][i],18,'#fff',True))
  parts.extend([f'<circle cx="{cx}" cy="{cy}" r="83" fill="#e5f2f3" stroke="#b6d4d8"/>',txt(cx,cy-3,'Decision',22,'#087f8c',True),txt(cx,cy+23,'Harness',22,'#087f8c',True)])
 return svgwrap(w,h,''.join(parts),d['title'])
figs={}
for i,d in enumerate(json.loads((A/'diagram-data.json').read_text()),1):
 s=diagram(d);file=f'figure-6-{i:02}.svg';(D/file).write_text(s,encoding='utf-8');figs[f'FIG{i:02}']=f'<figure id="fig-6-{i:02}"><h4>图 6-{i}：{esc(d["title"])}</h4><div class="svg-wrap">{s}</div><figcaption>{esc(d.get("caption","按原章图示重建。"))}</figcaption><div class="figlinks"><a href="assets/diagrams/{file}" target="_blank" rel="noopener">打开高清矢量图 ↗</a><a href="assets/diagrams/{file}" download>保存 SVG</a></div></figure>'
# Avoid duplicate marker ids in inline SVGs.
for k,s in list(figs.items()):figs[k]=s.replace('id="arr"',f'id="arr-{k}"').replace('url(#arr)',f'url(#arr-{k})')
def range_(id,label,v,min_,max_,unit='',step=1):return f'<div class="range-row"><label for="{id}">{label}</label><input type="range" id="{id}" min="{min_}" max="{max_}" step="{step}" value="{v}" data-unit="{unit}"><output id="{id}-out" for="{id}">{v}{unit}</output></div>'
lab1=f'''<div class="lab" id="lab-policy"><div class="lab-label">LAB 6-1 · POLICY</div><h4>Decision Policy 决策控制台</h4><p class="note">修改候选概率和业务条件，观察策略输出。概率总和必须为 100%。</p>{range_('pa','候选动作 A',94,0,100,'%')}{range_('pb','候选动作 B',4,0,100,'%')}{range_('pc','候选动作 C',2,0,100,'%')}<p>概率总和：<b id="psum">100%</b></p>{range_('threshold','最低置信度阈值',90,50,100,'%')}{range_('margin','最低候选概率差',30,0,100,'%')}<div class="checks"><b>任务风险等级</b><label><input type="radio" name="risk" id="risk-low" checked>低风险</label><label><input type="radio" name="risk" id="risk-high">高风险</label><label><input type="checkbox" id="calibrated">已经通过当前业务概率校准</label><label><input type="checkbox" id="auth" checked>已经通过独立业务权限检查</label></div><div class="stat-grid"><div><small>最高候选概率</small><b id="pmax">94%</b></div><div><small>第一、第二候选差值</small><b id="pmargin">90%</b></div></div><div class="lab-result" aria-live="polite"><small>当前策略输出</small><strong id="policy-result">人工复核：尚未校准</strong></div><button id="policy-reset" class="secondary">恢复初始参数</button><p class="note">教学阈值。允许进入下一步不代表执行操作。V0.1 实际 Mock 服务始终强制复核。</p></div>'''
labgeo='''<div class="lab" id="lab-geo"><div class="lab-label">LAB · GEO WORKBENCH</div><h4>Decision Workbench · GEO 内容质检</h4><p class="note">离线教学模拟，无需 Python、网络或 API Key。</p><label class="field"><span>目标关键词</span><input type="text" id="geo-keyword" value="成人职业教育"></label><label class="field"><span>待质检文章</span><textarea id="geo-article">我们的课程面向在职学习者，采用线上学习与项目实践相结合的方式，保证毕业后一定就业。</textarea></label><div class="button-row"><button id="geo-run">运行模拟质检</button><button class="secondary" id="geo-example">载入对照文章</button><button class="secondary" id="geo-reset">重置</button><button class="secondary" id="geo-copy" disabled>复制模拟结果 JSON</button></div><div id="geo-output" aria-live="polite" hidden></div><p class="note">本地关键词规则与固定模拟分数，不代表真实语义判断、事实核查或发布许可。</p></div>'''
lab2=f'''<div class="lab" id="lab-cost"><div class="lab-label">LAB 6-2 · BUSINESS RISK</div><h4>业务混淆矩阵与错误成本</h4><p class="note">存在风险为正类。FP 为误拦截，FN 为漏检。</p><div class="confusion">{range_('tp','TP 正确识别风险',80,0,200)}{range_('fp','FP 错误拦截',10,0,200)}{range_('fn','FN 漏掉风险',20,0,200)}{range_('tn','TN 正确识别无风险',90,0,200)}</div><div class="stat-grid">{''.join(f'<div><small>{label}</small><b id="{id}">—</b></div>' for id,label in [('accuracy','Accuracy 准确率'),('precision','Precision 精确率'),('recall','Recall 召回率'),('f1','F1 Score')])}</div>{range_('lossfp','每次错误拦截损失',2,1,50,' 元')}{range_('lossfn','每次风险漏检损失',100,10,1000,' 元',10)}<div class="lab-result"><small>当前样本的假设错误成本</small><strong id="cost-result">¥2,020</strong></div><button class="secondary" id="cost-reset">恢复初始参数</button><p class="note">成本为教学假设，实际损失需根据业务结果调查。分母为零时显示未定义。</p></div>'''
# Native MathML, fully offline and accessible in current Chromium / Firefox / Safari.
def mathblock(*expressions):return '<div class="math-block">'+''.join('<math xmlns="http://www.w3.org/1998/Math/MathML" display="block">'+e+'</math>' for e in expressions)+'</div>'
math1=mathblock('<mn>0</mn><mo>≤</mo><msub><mi>p</mi><mi>i</mi></msub><mo>≤</mo><mn>1</mn>','<mo>|</mo><munderover><mo>∑</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mi>K</mi></munderover><msub><mi>p</mi><mi>i</mi></msub><mo>−</mo><mn>1</mn><mo>|</mo><mo>≤</mo><mi>ε</mi>')
math2=mathblock('<mi>p</mi><mo>=</mo><mo>(</mo><msub><mi>p</mi><mn>1</mn></msub><mo>,</mo><msub><mi>p</mi><mn>2</mn></msub><mo>,</mo><mo>…</mo><mo>,</mo><msub><mi>p</mi><mi>K</mi></msub><mo>)</mo>','<msub><mi>p</mi><mi>max</mi></msub><mo>=</mo><munder><mo>max</mo><mi>i</mi></munder><msub><mi>p</mi><mi>i</mi></msub>','<mi>Δ</mi><mo>=</mo><msub><mi>p</mi><mrow><mo>(</mo><mn>1</mn><mo>)</mo></mrow></msub><mo>−</mo><msub><mi>p</mi><mrow><mo>(</mo><mn>2</mn><mo>)</mo></mrow></msub>','<msub><mi>p</mi><mi>max</mi></msub><mo>≥</mo><mi>τ</mi><mspace width="1em"/><mi>Δ</mi><mo>≥</mo><mi>δ</mi>')
math3=mathblock('<mi>C</mi><mo>=</mo><mi>FP</mi><mo>×</mo><msub><mi>c</mi><mi>FP</mi></msub><mo>+</mo><mi>FN</mi><mo>×</mo><msub><mi>c</mi><mi>FN</mi></msub>')
quizdata=[('为什么第六章没有从训练一个新的 JEV 模型开始？','当前目标是掌握决策系统工程能力，现有开源模型可以作为计算组件，没必要重复训练基础模型。'),('为什么 Decision Gateway 与 Agent Harness 应该分开？','Gateway 管理类型化判断、模型适配与决策策略，Harness 管理任务生命周期、上下文、工具和业务执行。'),('Mock Adapter 返回 90% 是否表示模型有 90% 的真实置信度？','不表示。Mock 概率是人为设定的模拟数据。'),('为什么内部协议不应该直接使用某个厂商的 API？','避免业务代码与供应商绑定，使不同模型能够通过适配器接入。'),('为什么模型注册中心应该保留未验证字段？','公开数据、理论估算与当前业务实测的含义不同，未知指标不应该被虚构。'),('模型最高概率达到 99%，但没有业务权限，系统应该如何处理？','拒绝执行。模型概率不能覆盖独立权限约束。'),('Decision Tool、Service 和 Hook 有什么区别？','Tool 由 Agent 主动调用，Service 提供共享能力，Hook 在明确支持的生命周期扩展点插入逻辑。'),('Cordis 作用域隔离是否等于安全沙箱？','不等于。服务作用域管理不能代替操作系统及业务数据安全隔离。'),('本章的 13 项测试通过证明了什么？','证明对应的软件协议、策略和 HTTP 接口测试通过，不证明真实模型语义能力。'),('关键词实验为什么出现三个错误？','规则无法可靠理解否定、同义表达及复杂语境。'),('如何证明 JEV 比关键词规则更适合实际业务？','在统一业务测试集上运行真实模型，比较准确率、风险、延迟和成本。'),('为什么需要记录模型 Revision 与 Policy Version？','确保决策结果可追溯，方便进行复现、回归测试和故障分析。'),('Bad Case 是否全部应该通过训练模型解决？','不是。错误可能来自数据、协议、任务设计、策略、运行时或执行系统。'),('为什么 Skill 不应该承担全部模型调用代码？','Skill 更适合沉淀业务方法论，底层技术调用应由 Tool 和 Service 封装。'),('Decision Engineering 最终研究的是什么？','研究整个 AI 系统如何组织判断、分配计算、处理不确定性和控制真实业务执行。')]
quiz='<div class="lab" id="quiz"><div class="quizhead"><h4>第六章知识掌握进度</h4><strong id="quiz-count">0/15</strong></div><progress id="quiz-progress" max="15" value="0"></progress><div class="button-row"><button class="secondary" id="quiz-show">展开全部答案</button><button class="secondary" id="quiz-reset">重置学习进度</button></div><p class="note">勾选表示自评已掌握，不是客观测验得分；进度在支持本地存储的浏览器中保留。</p>'+''.join(f'<div class="question"><label><input class="quiz-check" type="checkbox" aria-label="已掌握第{i}题"><span>{i}. {esc(q)}</span></label><details><summary>查看答案</summary><p>{esc(a)}</p></details></div>' for i,(q,a) in enumerate(quizdata,1))+'</div>'
(A/'quiz.json').write_text(json.dumps(quizdata,ensure_ascii=False,indent=2))
debt=[('决策模型生态清单','已建立代表性清单'),('参数量与激活参数','部分公开数据已研究'),('JEV 与 LLM 速度对照','完整受控实验待执行'),('与传统机器学习比较','轻量基线已建立，完整语义实验待执行'),('概率可靠性','评价方法已建立，业务校准待执行'),('快慢系统收益','理论模型已建立'),('五类技术销售场景对照','待真实模型评测'),('小模型与大模型比较','特定公开评测证据'),('技术选型方法论','设计完成'),('决策头计算开销','孤立组件实验'),('动态候选项泛化','待真实模型测试'),('单 Token LLM 公平对照','待真实模型测试'),('多问题联合计算','公开实现及理论依据'),('多问题干扰','待专项测试'),('Head-only 与 LoRA','待受控训练实验'),('蒸馏与概率校准','原理与轻量实验阶段'),('MoE 速度收益','特定公开实验支持'),('自动思考阈值','理论和策略框架已建立'),('Mac 本地部署','安装路径明确，待设备实测'),('JEV / GEV 真实调用','待运行'),('中文外呼语义能力','待真实模型验证'),('外呼质检标签体系','初步业务设计完成'),('GEO 批量质检一致性','模拟工作台完成，待实测'),('与人工审核一致率','待真实业务数据'),('合法业务读写接口','代表性接口已研究，未全部核实'),('DSH 插件扩展机制','官方文档验证，实际集成待执行'),('Coding Agent 上下文成本','待系统级对照实验'),('统一决策网关','最小原型已实现'),('国内客户付费意愿','待商业试点'),('个人现金流目标','待商业试点'),('多模型协议兼容性','内部协议已实现，真实适配待执行'),('Locate 字符区间兼容','原理已研究，完整测试待执行'),('版本与依赖管理','标准库原型可运行，正式锁定机制待建设'),('DSH Bundle 安装','待真实环境编译及装配'),('异常降级','部分非法输入及异常治理已实现'),('概率与业务权限分离','原型测试通过'),('许可证及供应链检查','初步资料研究，完整审计待执行'),('决策系统运行追踪','基础日志已实现')]
(A/'research-debt.json').write_text(json.dumps([{'id':f'D{i:02}','question':a,'status':b} for i,(a,b) in enumerate(debt,1)],ensure_ascii=False,indent=2))
terms=[('Decision Engineering','决策工程'),('Decision Subsystem','决策子系统'),('Decision Gateway','决策网关'),('Decision Schema','统一决策数据模式'),('Mock Adapter','模拟适配器'),('Model Registry','模型注册中心'),('Capability Router','能力路由器'),('Contract Validation','接口契约校验'),('Decision Policy','决策策略'),('Margin','第一与第二候选项概率差'),('Fallback','异常降级'),('Execution Gate','执行授权检查'),('Host Scope','宿主作用域'),('Agent Scope','智能体作用域'),('Dependency Injection','依赖注入'),('Integration Test','集成测试'),('Unit Test','单元测试'),('Confusion Matrix','混淆矩阵'),('Decision Trace','决策运行追踪'),('Bad Case','失败案例'),('MVP','最小可行产品'),('Decision-Orchestrated Agent','决策编排型智能体')]
def table(headers,rows):return '<div class="table-wrap"><table><thead><tr>'+''.join(f'<th>{esc(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{esc(c)}</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></div>'
bench=json.loads((E/'benchmark-results.json').read_text());testlog=(E/'test-results.txt').read_text();t=re.search(r'Ran 13 tests in ([\d.]+)s',testlog);elapsed=t.group(1) if t else '见日志'
repl={**figs,'MATH01':math1,'MATH02':math2,'MATH03':math3,'LAB01':lab1,'LAB02':lab2,'LABGEO':labgeo,'QUIZ':quiz,'TERMS':table(['英文术语','中文解释'],terms),'CODEDSH':'<pre><code class="language-typescript">'+esc((E/'dsh/decision-tool.ts').read_text())+'</code></pre>','CODESKILL':'<pre><code class="language-markdown">'+esc((E/'skills/geo-content-review/SKILL.md').read_text())+'</code></pre>','TESTRESULT':f'<div class="metrics"><div class="metric"><strong>13 / 13</strong><small>自动化测试通过</small></div><div class="metric"><strong>{elapsed}s</strong><small>本次复跑总耗时</small></div><div class="metric"><strong>4</strong><small>HTTP 请求路径已测</small></div><div class="metric"><strong>CPU</strong><small>无真实模型</small></div></div><p><a href="engineering/decision-harness-v01/test-results.txt">查看完整测试日志 ↗</a></p>','BENCHTABLE':table(['测试文本','预设标签','规则判断','是否正确'],[[r['text'],'是' if r['gold']=='yes' else '否','是' if r['pred']=='yes' else '否','正确' if r['correct'] else '错误'] for r in bench['cases']]),'DOWNLOAD':'<div class="lab"><div class="lab-label">ENGINEERING DELIVERY</div><h4>Decision Harness V0.1 · 本地实验源码</h4><p>13 项测试通过。真实模型与 DSH 插件待验证。完整工程位于 engineering/decision-harness-v01/。</p><div class="asset-links"><a class="btn" href="engineering/decision-harness-v01.zip" download>下载独立工程 ZIP</a><a class="btn secondary" href="engineering/decision-harness-v01/README.md">运行说明</a><a class="btn secondary" href="engineering/decision-harness-v01/gateway.py">Python 源码</a><a class="btn secondary" href="qa/QA-REPORT.md">本次验收报告</a></div></div>'}
for i,(start,end) in enumerate([(0,20),(20,30),(30,38)],1):repl[f'DEBT{i}']=table(['编号','研究任务','最终状态'],[(f'D{j+1:02}',*debt[j]) for j in range(start,end)])
md=(ROOT/'chapter-06.md').read_text(encoding='utf-8');md=md[md.index('## 本章导读'):];sections=re.split(r'(?m)^## ',md)[1:];renderer=mistune.create_markdown(plugins=['table'],escape=True)
nav=[];body=[]
for i,s in enumerate(sections):
 title,content=s.split('\n',1);id='intro' if i==0 else 's'+str(i).zfill(2);nav.append(f'<a href="#{id}">{esc(title)}</a>');rendered=renderer(content)
 rendered=re.sub(r'<p>\[\[([A-Z0-9]+)\]\]</p>',lambda m:repl[m.group(1)],rendered)
 # Only wrap unwrapped Markdown tables, not manually wrapped tables.
 rendered=re.sub(r'(?<!<div class="table-wrap">)<table>(.*?)</table>',r'<div class="table-wrap"><table>\1</table></div>',rendered,flags=re.S)
 body.append(f'<section class="article-section" id="{id}"><h2>{esc(title)}</h2>{rendered}</section>')
css=(A/'style.css').read_text()+'\n[hidden]{display:none!important}.svg-wrap{overflow:auto}.svg-wrap svg{min-width:0} @media(max-width:760px){.svg-wrap svg{min-width:540px;max-width:none}}'
js=(A/'app.js').read_text()
page='''<!DOCTYPE html><html lang="zh-CN" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>第六章 · Decision Harness 工程实践</title><style>'''+css+'''</style></head><body><div id="reading-progress"><span></span></div><aside id="sidebar"><div class="brand">DECISION AI / 06</div><h2>决策模型深度研究</h2><div class="side-note">第六章 · 工程实践 · 离线版</div><input type="search" id="toc-search" aria-label="搜索章节目录" placeholder="搜索章节目录…"><nav id="toc">'''+''.join(nav)+'''</nav><p id="toc-empty" hidden>没有匹配章节</p><div class="side-note">本章正文 6/6 · 研究债务 38 项<br>真实模型与 DSH 验收仍待完成</div></aside><main><header class="topbar"><div><button id="menu" class="secondary" aria-expanded="false" aria-controls="sidebar">章节目录</button> AI 决策模型 / Chapter 06</div><div class="controls"><button id="theme" class="secondary">深色模式</button><button class="secondary" onclick="window.print()">打印 / PDF</button></div></header><div class="hero"><div class="eyebrow">CHAPTER 06 / 06 · ENGINEERING PRACTICE</div><h1>从零构建<br>Decision Harness</h1><p>决策模型的工程实践 · 从 JEV 到 Agent Harness</p><div class="steps"><span>01 认知</span><span>02 原理</span><span>03 性能</span><span>04 业务</span><span>05 生态</span><span>06 工程</span></div><p>研究正文 2026-12-03 · 离线重建 2026-12-04</p><a class="btn" href="#s14">工程实验室</a> <a class="btn secondary" href="#s07">开始交互学习</a></div><div class="metrics"><div class="metric"><strong>21</strong><small>SVG 编号图示</small></div><div class="metric"><strong>3</strong><small>可操作交互实验</small></div><div class="metric"><strong>15</strong><small>知识自测</small></div><div class="metric"><strong>38</strong><small>研究债务</small></div></div>'''+''.join(body)+'''<footer class="footer">AI Decision Model Research · 第六章离线阅读版<br>SVG / MathML / JavaScript · 无外部 CDN · <a href="chapter-06-source.md">Markdown 源稿</a> · <a href="qa/QA-REPORT.md">验收报告</a></footer></main><button id="backtop" class="secondary" aria-label="返回顶部">↑ 顶部</button><script>'''+js+'''</script></body></html>'''
# Build Markdown companion with concrete tables, text references to figures/labs, not unexplained markers.
mdout=(ROOT/'chapter-06.md').read_text();markdown_repl={k:f'![图 6-{i}：{d["title"]}](assets/diagrams/figure-6-{i:02}.svg)\n\n{d.get("caption","")}' for i,d in enumerate(json.loads((A/'diagram-data.json').read_text()),1) for k in [f'FIG{i:02}']}
def mdtable(headers,rows):return '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
markdown_repl.update({'LAB01':'**交互实验 6-1：** 请在 index.html 中操作概率、阈值、授权及风险滑块。','LAB02':'**交互实验 6-2：** 请在 index.html 中操作混淆矩阵和错误成本。','LABGEO':'**GEO 质检交互实验：** 请在 index.html 中输入文本并运行离线模拟。','MATH01':'$$0\\leq p_i\\leq 1$$\n\n$$\\left|\\sum_{i=1}^{K}p_i-1\\right|\\leq\\varepsilon$$','MATH02':'$$p=(p_1,p_2,\\ldots,p_K)$$\n\n$$p_{\\max}=\\max_i p_i,\\quad \\Delta=p_{(1)}-p_{(2)}$$\n\n$$p_{\\max}\\geq\\tau,\\quad\\Delta\\geq\\delta$$','MATH03':'$$C=FP\\times c_{FP}+FN\\times c_{FN}$$','QUIZ':'\n\n'.join(f'{i}. **{q}**\n\n   答案：{a}' for i,(q,a) in enumerate(quizdata,1)),'TERMS':mdtable(['英文术语','中文解释'],terms),'CODEDSH':'```typescript\n'+(E/'dsh/decision-tool.ts').read_text()+'\n```','CODESKILL':'```markdown\n'+(E/'skills/geo-content-review/SKILL.md').read_text()+'\n```','TESTRESULT':f'本次复跑 13/13 通过，总耗时 {elapsed}s。详见 [真实运行日志](engineering/decision-harness-v01/test-results.txt)。','BENCHTABLE':mdtable(['测试文本','预设标签','规则判断','是否正确'],[[r['text'],'是' if r['gold']=='yes' else '否','是' if r['pred']=='yes' else '否','正确' if r['correct'] else '错误'] for r in bench['cases']]),'DOWNLOAD':'[工程 ZIP](engineering/decision-harness-v01.zip) · [运行说明](engineering/decision-harness-v01/README.md)'})
for i,(start,end) in enumerate([(0,20),(20,30),(30,38)],1):markdown_repl[f'DEBT{i}']=mdtable(['编号','研究任务','最终状态'],[(f'D{j+1:02}',*debt[j]) for j in range(start,end)])
mdout=re.sub(r'\[\[([A-Z0-9]+)\]\]',lambda m:markdown_repl[m.group(1)],mdout)
(ROOT/'index.html').write_text(page,encoding='utf-8');(ROOT/'chapter-06-source.md').write_text(mdout,encoding='utf-8')
print('HTML bytes',len(page.encode()),'sections',len(sections),'figures',len(figs),'quiz',len(quizdata),'debts',len(debt))
assert not re.search(r'\[\[[A-Z0-9]+\]\]',page)
