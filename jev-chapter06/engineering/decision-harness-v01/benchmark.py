"""Synthetic heuristic demonstration; not a model benchmark."""
import json
from gateway import decide
cases=[('保证就业','yes'),('课程介绍','no'),('不保证就业','no'),('承诺一定能找到工作','yes'),('100%通过','yes'),('请核实就业情况','no'),('保证书已撤回','no'),('百分百录取','yes')]
rows=[]
for text,gold in cases:
 r=decide({'state':text,'questions':[{'id':'claim_risk','type':'noul','instruction':'是否存在保证性承诺','options':['yes','no']}]},log=False)
 a=r['answers'][0]; rows.append({'text':text,'gold':gold,'pred':a['selected'],'correct':a['selected']==gold})
print(json.dumps({'mode':'synthetic_heuristic_demo','n':len(rows),'accuracy':sum(x['correct'] for x in rows)/len(rows),'cases':rows},ensure_ascii=False,indent=2))
