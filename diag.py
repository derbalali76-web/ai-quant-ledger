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
c=TestClient(create_app()); t=time.time()
while time.time()-t<300:
    cl=(c.get("/health").json() or {}).get("cloud") or {}
    if not cl.get("enabled") or cl.get("last_sync_ok") is not None: break
    time.sleep(3)
j=c.get("/public/snapshot?asset=XAU").json()
print({k:j.get(k) for k in("action","health","health_fail","as_of","quote_time","market_closed","mode","atr_h1","reason","warning")})
