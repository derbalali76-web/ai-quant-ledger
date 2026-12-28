import os,sys,time,tempfile
sys.path.insert(0,'/tmp/gq/backend')
os.environ.setdefault("GOLDQUANT_DATA_REPO","derbalali76-web/gold-ai-quant"); os.environ.setdefault("GOLDQUANT_DATA_DIR",tempfile.mkdtemp())
import numpy as np, pandas as pd
from fastapi.testclient import TestClient
from goldquant.api import create_app
from goldquant import engine as E, data_quality as DQ
from goldquant.providers.base import market_closed_mask
o=E.FW.check_market
def chk(q,bars,as_of,atr,mo):
    r=o(q,bars,as_of,atr,mo); print("FW",as_of,"open",mo,"BLOCK",[str(x) for x in r.blocking],"checks",r.checks,"atr15",atr and round(atr,2))
    for tf,d in bars.items():
        cl=market_closed_mask(d.index); t=d.tail(220); fl=(t.high-t.low)<=1e-9; ret=np.log(d.close).diff()
        print(tf,len(d),"last",d.index[-1],"closed-bars in tail220",int(market_closed_mask(t.index).sum()),"flat",int(fl.sum()),"zero-ret",int((ret.tail(220)==0).sum()))
    m=bars["M15"]; ret=np.log(m.close).diff().tail(220).dropna(); mad=(ret-ret.median()).abs().median()*1.4826
    z=((ret-ret.median()).abs()/mad)
    print("mad% now",mad*100); print("top z",[(str(i),round(v,1),round(float(ret[i])*100,2)) for i,v in z.sort_values(ascending=False).head(10).items()])
    k=~market_closed_mask(m.index); r2=np.log(m.close).diff()[k].tail(220).dropna(); r2=r2[(r2!=0)]
    mad2=(r2-r2.median()).abs().median()*1.4826; print("mad% nonzero open bars",mad2*100,"z max20",round(float(((np.log(m.close).diff().tail(20)-r2.median()).abs()/mad2).max()),1))
    print("last 24 idx",[str(i)[5:16] for i in m.index[-24:]])
    d=np.asarray([str(i.date()) for i in m.index]); print("bars per day",pd.Series(d).value_counts().sort_index().tail(12).to_dict())
    print("flat per day",pd.Series(d[((m.high-m.low)<=1e-9).to_numpy()]).value_counts().sort_index().tail(12).to_dict())
    return r
E.FW.check_market=chk
g=DQ.decision_gate
def gate(b,n,mo):
    r=g(b,n,mo); print("DQ",r["status"],[(c["code"],c["tf"],c["status"],c["value"]) for c in r["checks"]],"open",mo); return r
DQ.decision_gate=gate
def study(m):
    m=m[~m.index.duplicated()].sort_index(); c=m.close.astype(float).to_numpy(); r=np.r_[np.nan,np.diff(np.log(c))]; n=len(c)
    M=lambda x:np.median(np.abs(x-np.median(x)))*1.4826
    def rules(c,r,e):
        w=r[e-219:e+1]; w=w[~np.isnan(w)]; mad=M(w); med=np.median(w); L=r[max(1,e-1919):e+1]; big=max(mad,M(L))
        z=np.abs(r[e-19:e+1]-med); old=(z/mad>12).any()
        hot=[e-19+k for k in np.where(z/big>12)[0]]
        nb=False
        for i in hot:
            if i+2<=e and (c[i+2]-c[i-1])/(c[i]-c[i-1])<0.5: nb=True
        return old,len(hot)>0,nb
    res=[rules(c,r,e) for e in range(500,n)]; idx=m.index[500:]
    a=np.array(res); print("STUDY bars",len(a),"old blocked",a[:,0].sum(),"longscale",a[:,1].sum(),"longscale+givenback",a[:,2].sum())
    for k,nm in enumerate(("old","long","long+back")):
        s=pd.Series(a[:,k],index=idx); print("STUDY",nm,"hours by day",{str(d)[5:10]:round(v/4,1) for d,v in s.groupby(s.index.date).sum().items() if v})
    print("STUDY now",res[-1],"mad220",M(r[-220:])*100,"mad long",M(r[-1920:])*100)
    rng=np.random.default_rng(1)
    for amp in (0.005,0.01,0.02,0.05):
        hit=[0,0,0]; N=300
        for _ in range(N):
            e=int(rng.integers(500,n-1)); i=e-int(rng.integers(2,15)); c2=c.copy(); c2[i]*=1+amp*rng.choice([-1,1]); r2=np.r_[np.nan,np.diff(np.log(c2))]
            for k,v in enumerate(rules(c2,r2,e)): hit[k]+=v
        print("STUDY bad tick",amp,"caught old/long/new",[round(h/N,2) for h in hit])
_done=[0]
_c=E.FW.check_market
def chk2(q,bars,*a):
    if not _done[0]:
        _done[0]=1
        study(bars["M15"])
    return _c(q,bars,*a)
E.FW.check_market=chk2
c=TestClient(create_app()); t=time.time()
while time.time()-t<300:
    cl=(c.get("/health").json() or {}).get("cloud") or {}
    if not cl.get("enabled") or cl.get("last_sync_ok") is not None: break
    time.sleep(3)
j=c.get("/public/snapshot?asset=XAU").json()
print({k:j.get(k) for k in("action","health","health_fail","as_of","quote_time","market_closed","mode","atr_h1","reason","warning")})
