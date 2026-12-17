"""Chapter 3 benchmark, reconstructed from the prior conversation's visible code.
Default vocab=32000 to reduce memory; --full-head uses the original 150000.
Results are written locally; reported original values are never overwritten.
Synthetic features and random heads are NOT real JEV/GEV inference.
"""
import argparse, os
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np, torch, time, platform, json
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import log_loss
from torch import nn
import sklearn

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--full-head',action='store_true',help='Allocate ~2.46 GB FP32 vocabulary head; use only with sufficient free memory');parser.add_argument('--output',type=Path,default=Path(__file__).with_name('rerun-results.json'));args=parser.parse_args()
    rng=np.random.default_rng(42);torch.manual_seed(42);torch.set_num_threads(1)
    X=rng.normal(size=(6000,16));W=rng.normal(size=(16,4));y=(X@W+rng.normal(size=(6000,4))*.7).argmax(1)
    tr,te=slice(0,4000),slice(5000,6000)
    models={'LR':LogisticRegression(max_iter=500).fit(X[tr],y[tr]),'HistGB':HistGradientBoostingClassifier(random_state=42,max_iter=100).fit(X[tr],y[tr])}
    def metrics(p,y):
        c=p.max(1);ok=p.argmax(1)==y;e=0
        for lo in np.arange(0,1,.1):
            m=(c>=lo)&(c<lo+.1 if lo<.89 else c<=1)
            if m.any():e+=m.mean()*abs(c[m].mean()-ok[m].mean())
        return dict(accuracy=float(ok.mean()),nll=float(log_loss(y,p,labels=[0,1,2,3])),brier=float(np.mean(np.sum((p-np.eye(4)[y])**2,axis=1))),ece=float(e))
    def timed(fn):
        for i in range(30):fn(X[te][i:i+1])
        ts=[]
        for i in range(300):
            t=time.perf_counter_ns();fn(X[te][i:i+1]);ts.append((time.perf_counter_ns()-t)/1e6)
        return dict(p50_ms=float(np.percentile(ts,50)),p95_ms=float(np.percentile(ts,95)))
    res={}
    for name,m in models.items():res[name]={**metrics(m.predict_proba(X[te]),y[te]),**timed(m.predict_proba)}
    net=nn.Sequential(nn.Linear(16,32),nn.ReLU(),nn.Linear(32,4));opt=torch.optim.Adam(net.parameters(),lr=.02);xt=torch.tensor(X[tr],dtype=torch.float32);yt=torch.tensor(y[tr]);
    for i in range(250):
        loss=nn.functional.cross_entropy(net(xt),yt);opt.zero_grad();loss.backward();opt.step()
    @torch.inference_mode()
    def pred(x):return net(torch.tensor(x,dtype=torch.float32)).softmax(-1).numpy()
    res['MLP']={**metrics(pred(X[te]),y[te]),**timed(pred)}
    torch.manual_seed(42);s=torch.randn(600,8);o=torch.randn(600,4,8);q=(torch.einsum('nd,nkd->nk',s,o)*1.5).softmax(-1);head=nn.Linear(8,1,bias=False);op=torch.optim.Adam(head.parameters(),lr=.05)
    for i in range(250):
        z=head(s[:480,None,:]*o[:480]).squeeze(-1);l=nn.functional.kl_div(z.log_softmax(-1),q[:480],reduction='batchmean');op.zero_grad();l.backward();op.step()
    with torch.no_grad():
        z=head(s[480:,None,:]*o[480:]).squeeze(-1);perm=torch.tensor([2,0,3,1]);zp=head(s[480:,None,:]*o[480:][:,perm]).squeeze(-1);dist={'accuracy':float((z.argmax(-1)==q[480:].argmax(-1)).float().mean()),'kl':float(nn.functional.kl_div(z.log_softmax(-1),q[480:],reduction='batchmean')),'perm_error':float((zp-z[:,perm]).abs().max())}
    h=torch.randn(1,4096);small=nn.Linear(4096,24,bias=False);vocab=150000 if args.full_head else 32000;large=nn.Linear(4096,vocab,bias=False)
    @torch.inference_mode()
    def headtime(m):
        for _ in range(5):m(h)
        ts=[]
        for _ in range(20):
            t=time.perf_counter_ns();m(h);ts.append((time.perf_counter_ns()-t)/1e6)
        return float(np.median(ts))
    heads={'24_slots_ms':headtime(small),f'{vocab}_vocab_ms':headtime(large),'vocab_size':vocab}
    out={'evidence':'new local run of reconstructed script','environment':{'machine':platform.machine(),'platform':platform.platform(),'torch':torch.__version__,'sklearn':sklearn.__version__,'numpy':np.__version__},'synthetic_baselines':res,'chapter2_recheck':dist,'head_only':heads}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
if __name__=='__main__':main()
