"""Local educational gateway; keyword mock, no actual model or execution."""
import json, math, time, uuid, threading
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT=Path(__file__).resolve().parent
LOG=ROOT/'traces.jsonl'
LOCK=threading.Lock()
REGISTRY={'mock':{'mode':'simulation','types':['choice','score','noul'],'calibrated':False}}

def validate(req):
    if not isinstance(req,dict): raise ValueError('request must be object')
    state=req.get('state'); qs=req.get('questions')
    if not isinstance(state,str) or not state.strip() or len(state)>20000: raise ValueError('invalid state')
    if not isinstance(qs,list) or not 1<=len(qs)<=20: raise ValueError('invalid questions')
    ids=set()
    for q in qs:
        if not isinstance(q,dict): raise ValueError('invalid question')
        i=q.get('id'); t=q.get('type'); opts=q.get('options')
        if not isinstance(i,str) or not i or i in ids: raise ValueError('invalid or duplicate question id')
        ids.add(i)
        if t not in REGISTRY['mock']['types']: raise ValueError('unsupported type')
        if not isinstance(q.get('instruction'),str) or not q['instruction'].strip(): raise ValueError('invalid instruction')
        if not isinstance(opts,list) or not 2<=len(opts)<=24 or not all(isinstance(x,str) and x for x in opts) or len(set(opts))!=len(opts): raise ValueError('invalid options')
        if t=='noul' and opts!=['yes','no']: raise ValueError('noul requires yes/no')
    if req.get('provider','mock')!='mock': raise ValueError('provider not enabled')
    return qs

def validate_probs(opts,p):
    if not isinstance(p,dict) or set(p)!=set(opts): raise ValueError('candidate mismatch')
    if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=1 for x in p.values()): raise ValueError('invalid probability')
    if not math.isclose(sum(p.values()),1,rel_tol=0,abs_tol=1e-6): raise ValueError('invalid sum')

def mock(state,q):
    opts=q['options']; winner=sorted(opts)[0]
    if q['id']=='claim_risk' and q['type']=='noul': winner='yes' if any(w in state for w in ('保证','百分百','一定就业','100%')) else 'no'
    if q['id']=='intent' and 'relevant' in opts: winner='relevant' if '课程' in state else 'uncertain'
    if q['id']=='quality' and 'needs_review' in opts: winner='needs_review'
    if winner not in opts: winner=sorted(opts)[0]
    return {k:(.9 if k==winner else .1/(len(opts)-1)) for k in opts}

def policy(p,*,calibrated=False,authorized=False,high_risk=False):
    if not authorized: return 'deny'
    if high_risk or not calibrated: return 'review'
    top=sorted(p.values(),reverse=True)
    return 'candidate' if top[0]>=.9 and top[0]-top[1]>=.3 else 'review'

def decide(req,log=True):
    start=time.perf_counter(); qs=validate(req); trace_id=str(uuid.uuid4()); answers=[]
    for q in qs:
        p=mock(req['state'],q); validate_probs(q['options'],p)
        answers.append({'id':q['id'],'selected':max(sorted(p),key=p.get),'probabilities':p,'score_semantics':'synthetic_fixture','calibrated':False,'policy':'review','execution_authorized':False})
    result={'trace_id':trace_id,'provider':'mock','mode':'simulation','answers':answers,'latency_ms':round((time.perf_counter()-start)*1000,3)}
    if log:
        with LOCK,LOG.open('a',encoding='utf-8') as f: f.write(json.dumps({'trace_id':trace_id,'provider':'mock','mode':'simulation','question_count':len(qs),'latency_ms':result['latency_ms'],'policy':'review'},ensure_ascii=False)+'\n')
    return result

def geo(article,keyword):
    if not isinstance(article,str) or not isinstance(keyword,str) or not keyword.strip(): raise ValueError('invalid article or keyword')
    return decide({'state':article,'questions':[{'id':'intent','type':'choice','instruction':'目标关键词相关性：'+keyword,'options':['relevant','uncertain','irrelevant']},{'id':'claim_risk','type':'noul','instruction':'是否有保证性承诺','options':['yes','no']},{'id':'quality','type':'score','instruction':'内容质量','options':['poor','needs_review','good']}]})

class Handler(BaseHTTPRequestHandler):
    def send_json(self,status,data):
        b=json.dumps(data,ensure_ascii=False,allow_nan=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path=='/':
            b=(ROOT/'index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
        elif self.path=='/health': self.send_json(200,{'status':'ok','mode':'simulation'})
        elif self.path=='/models': self.send_json(200,REGISTRY)
        else: self.send_json(404,{'error':'not found'})
    def do_POST(self):
        try:
            if self.path not in ('/decide','/geo/review'): self.send_json(404,{'error':'not found'}); return
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=200000: raise ValueError('invalid body size')
            req=json.loads(self.rfile.read(n))
            if not isinstance(req,dict): raise ValueError('request must be object')
            res=decide(req) if self.path=='/decide' else geo(req.get('article'),req.get('keyword'))
            self.send_json(200,res)
        except (ValueError,TypeError,UnicodeError) as e: self.send_json(400,{'error':str(e)})
        except OSError: self.send_json(503,{'error':'local storage or service failure'})

if __name__=='__main__':
    print('Simulation workbench: http://127.0.0.1:8088',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8088),Handler).serve_forever()
