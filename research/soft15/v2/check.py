"""Reconcile V2 artifacts and perform paired block resampling of relative returns."""
from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd

r=Path(__file__).parent/"reports"
data=pd.read_csv(r/"daily_nav.csv",index_col=0,parse_dates=True)
m=pd.read_csv(r/"experiment_summary.csv").set_index("model")
w=pd.read_csv(r/"experiment_weights.csv")
v=json.loads((r/"run_metadata.json").read_text())
for name,digest in v["input_sha256"].items():
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
assert len(data)==1255 and data.notna().all().all()
assert len(w.model.unique())==24 and len(pd.read_csv(r/"portfolio_metrics.csv"))==75
np.testing.assert_allclose(w.groupby("model").weight.sum(),1)
assert (w.weight>=0).all()
g=w.groupby(["model","sector"]).weight.sum()
assert abs(g["E3a_WithinNicotine","Nicotine"]-.30)<1e-12
assert abs(g["E3b_OtherSectors","Nicotine"]-.15)<1e-12
assert abs(g["B_SOFT12","Nicotine"]-.30/.85)<1e-12
assert abs(g["C_LowerNicotine","Alcohol"]-.375)<1e-12
for name,s in data.items():
    calc=float(s.iloc[-1]**(365.2425/(s.index[-1]-s.index[0]).days)-1)
    assert abs(calc-m.loc[name,"cagr"])<1e-12
    assert abs(s.iloc[-1]-1-m.loc[name,"total_return"])<1e-12
atr=pd.read_csv(r/"sector_attribution.csv").groupby("model").contribution.sum()
np.testing.assert_allclose(atr,m.loc[atr.index,"total_return"],atol=1e-12)
cost=pd.read_csv(r/"cost_sensitivity.csv").query("kind=='portfolio'").pivot(index="model",columns="cost_bps",values="cagr")
assert (cost[0]>cost[10]).all() and (cost[10]>cost[25]).all()
audit=pd.read_csv(r/"dividend_audit.csv")
for t,d,cash in [("BTI","2021-12-22",.724886),("IMBBY","2022-02-17",.6274306),("SCHD","2026-12-09",.2798)]:
    x=audit[(audit.Ticker==t)&(audit["Ex-Date"]==d)]
    assert len(x)==1
    assert abs(x["Basis-Cash-Used-In-Verified-Overlay"].iat[0]-cash)<1e-12
s=pd.read_csv(r/"split_audit.csv")
assert len(s)==3 and s.price_factor_normalized.between(.8,1.2).all()
# Paired fixed-length circular blocks preserve cross-sectional dependence and
# retain some serial dependence; this is exploratory, within known holdings.
rng=np.random.default_rng(20261211)
ret=np.log(data).diff().dropna()
n=len(ret)
window=60
starts=rng.integers(0,n,size=(3000,int(np.ceil(n/window))))
indexes=((starts[:,:,None]+np.arange(window))%n).reshape(3000,-1)[:,:n]
rows=[]
for a,b in [("B_SOFT12","A_SOFT15"),("B_SOFT12","SPY"),("A_SOFT15","D_Equal"),
            ("C_LowerNicotine","A_SOFT15"),("A_SOFT15","SPY")]:
    x=(ret[a]-ret[b]).to_numpy()
    ci=np.expm1(x[indexes].mean(axis=1)*252)
    rows.append(dict(model=a,reference=b,block_sessions=window,draws=len(ci),seed=20261211,
                     relative_annualized=np.expm1(x.mean()*252),
                     lower_95=np.quantile(ci,.025),upper_95=np.quantile(ci,.975)))
pd.DataFrame(rows).to_csv(r/"paired_block_bootstrap.csv",index=False)
print("Verified V1 hash inputs, aligned 1,255 days, 24 weight cases, 72 portfolio cost runs, dividend anchor checks and attribution.")
