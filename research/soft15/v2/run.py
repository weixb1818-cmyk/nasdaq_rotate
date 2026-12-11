"""Run V2 against committed V1 inputs without modifying V1 artifacts."""
import hashlib,json,os,sys
from datetime import datetime,timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.chdir(ROOT)
from src.backtest import run
from src.metrics import metrics,drawdown,rolling
from audit import evaluate,OUT

START,END="2021-12-09","2026-12-09"
BENCH=["SPY","XLP","SCHD"]
COSTS=[0,10,25]


def builds(w,sectors):
    def normalize(s):return s/s.sum()
    def remove(*symbols):return normalize(w.drop(list(symbols)))
    def by_sector(shares):
        totals=w.groupby(sectors).sum()
        return w*sectors.map(pd.Series(shares)/totals)
    reduced=by_sector(dict(Caffeine=.325,Nicotine=.15,Alcohol=.375,Gaming=.15))
    remaining=w.drop(["PM","IMBBY"])
    sn=sectors.loc[remaining.index].eq("Nicotine")
    released=w.PM+w.IMBBY
    internal=remaining.copy()
    other=remaining.copy()
    internal.loc[sn]*=(remaining.loc[sn].sum()+released)/remaining.loc[sn].sum()
    other.loc[~sn]*=(remaining.loc[~sn].sum()+released)/remaining.loc[~sn].sum()
    experiments={
        "A_SOFT15":w,"B_SOFT12":remove("LVS","MGM","CHDN"),
        "C_LowerNicotine":reduced,"D_Equal":pd.Series(1/15,index=w.index),
        "E1_ExPM":remove("PM"),"E2_ExIMBBY":remove("IMBBY"),
        "E3a_WithinNicotine":internal,"E3b_OtherSectors":other,
        **{f"F_Ex_{t}":remove(t) for t in w.index},
    }
    assert len(experiments)==23
    return experiments


def aggregate_run(series,w,bps):
    return run(series.loc[:,w.index],w,bps)


def output(name,rows):
    frame=pd.DataFrame(rows)
    frame.to_csv(OUT/f"{name}.csv",index=False)
    return frame


def main():
    OUT.mkdir(exist_ok=True)
    selection=pd.read_csv("data/metadata/selection.csv",index_col="ticker")
    w=selection.target_weight
    sectors=selection.sector
    score=pd.read_csv("reports/holdings_scorecard.csv",index_col="ticker")
    np.testing.assert_allclose(w,score.loc[w.index,"target_weight"],rtol=0,atol=1e-15)
    assert set(score.index[score.selected])==set(w.index) and len(w)==15 and abs(w.sum()-1)<1e-12
    frames={t:pd.read_csv(f"data/processed/{t}.csv",index_col="Date",parse_dates=True).loc[START:END]
            for t in [*w.index,*BENCH]}
    dates=frames["SPY"].index
    assert len(dates)==1255 and str(dates[0].date())==START and str(dates[-1].date())==END
    for t,x in frames.items():
        if not dates.equals(x.index) or x[["Close","Adjusted Close"]].isna().any().any():
            raise ValueError(f"Missing data or mismatched session: {t}")
    price=pd.DataFrame({t:x.Close for t,x in frames.items()})
    adj=pd.DataFrame({t:x["Adjusted Close"] for t,x in frames.items()})
    y=pd.read_csv("data/raw/fred/DGS3MO.csv",index_col=0,parse_dates=True).DGS3MO
    lagged=y.reindex(y.index.union(dates)).sort_index().ffill().shift(1).reindex(dates)
    rf=(1+lagged/100)**(dates.to_series().diff().dt.days.fillna(0)/365.2425)-1
    spy=adj.SPY/adj.SPY.iloc[0]
    base=aggregate_run(adj,w,10)
    base_px=aggregate_run(price,w,10)
    v1=pd.read_csv("reports/portfolio_metrics.csv").query("model=='selected_B' and cost_bps==10").iloc[0]
    check,_,_=metrics(base.nav,rf)
    for key in ["cagr","total_return","max_drawdown","annual_volatility","sharpe","sortino"]:
        assert np.isclose(check[key],v1[key],rtol=0,atol=1e-12),(key,check[key],v1[key])
    assert abs(base_px.nav.iloc[-1]-1-v1.price_return)<1e-12
    original=pd.read_csv("data/processed/portfolio_nav.csv",index_col=0,parse_dates=True).selected_B.loc[dates]
    np.testing.assert_allclose(base.nav,original,atol=1e-12,rtol=0)
    base.trades.to_csv(OUT/"v1_rebalance_reproduction.csv",index=False)
    # The baseline check is a hard gate before any further analytics.
    print(f"V1 exact CAGR {check['cagr']:.12%}",flush=True)
    audit,stock,cash,overlay=evaluate(frames)
    experiments=builds(w,sectors)
    winner=(adj[w.index].iloc[-1]/adj[w.index].iloc[0]).nlargest(2).index.tolist()
    # Two winner-only tests and the joint test coincide with requested LOO/E rows.
    aliases=pd.DataFrame([dict(test="历史第一 "+winner[0],reused=f"F_Ex_{winner[0]}"),
                          dict(test="历史第二 "+winner[1],reused=f"F_Ex_{winner[1]}"),
                          dict(test="同时剔除前两只",reused="WinnerPair")])
    pair=w.drop(winner)
    experiments["WinnerPair"]=pair/pair.sum()
    aliases.to_csv(OUT/"winner_tests.csv",index=False)
    measures,divs,attrs,top,dds,rolling_rows,season,weight_rows,cap_rows=[],[],[],[],[],[],[],[],[]
    curves={}
    benchmark_cagrs={t:metrics(adj[t]/adj[t].iloc[0],rf)[0]["cagr"] for t in BENCH}

    def log_row(name,cost,total,px,kind):
        m,_,dd=metrics(total,rf)
        ret=total.pct_change().dropna()
        s=spy.pct_change().reindex(ret.index)
        raw_delta=m["total_return"]-(px.iloc[-1]-1)
        n=dict(model=name,cost_bps=cost,kind=kind,**m,
               downside_deviation=float(np.sqrt((np.minimum(ret-rf.loc[ret.index],0)**2).mean()*252)),
               beta_spy=ret.cov(s)/s.var(),correlation_spy=ret.corr(s),
               price_return=px.iloc[-1]-1,dividend_contribution=raw_delta)
        n.update({f"cagr_spread_{t}":m["cagr"]-bc for t,bc in benchmark_cagrs.items()})
        measures.append(n)
        dds.append(dict(model=name,cost_bps=cost,max_drawdown=m["max_drawdown"],**dd))
        if cost in [0,10]:
            for year in [3,5,10]:
                values=rolling(total,year)
                if values.empty:
                    rolling_rows.append(dict(model=name,cost_bps=cost,years=year,status="insufficient_history"))
                else:
                    rolling_rows.extend(dict(model=name,cost_bps=cost,years=year,status="ok",
                                             date=d.date(),annualized_return=v) for d,v in values.items())

    for name,q in experiments.items():
        for t,value in q.items():
            weight_rows.append(dict(model=name,ticker=t,sector=sectors[t],weight=value))
        for cost in COSTS:
            total=aggregate_run(adj,q,cost)
            px=aggregate_run(price,q,cost)
            log_row(name,cost,total.nav,px.nav,"portfolio")
            if cost!=10:
                continue
            cr=aggregate_run(cash,q,cost)
            corrected=aggregate_run(overlay,q,cost)
            divs.append(dict(model=name,kind="portfolio",vendor_total_return=total.nav.iloc[-1]-1,
                             price_return=px.nav.iloc[-1]-1,dividend_contribution=total.nav.iloc[-1]-px.nav.iloc[-1],
                             cash_rebuild_total_return=cr.nav.iloc[-1]-1,
                             verified_overlay_total_return=corrected.nav.iloc[-1]-1,
                             verified_overlay_cagr=metrics(corrected.nav,rf)[0]["cagr"]))
            curves[name]=total.nav
            p=total.pnl.sum()
            block=p.groupby(sectors).sum()
            for group,value in block.items():
                attrs.append(dict(model=name,sector=group,contribution=value))
            attrs.append(dict(model=name,sector="Trading costs",contribution=-total.costs.sum()))
            assert abs(block.sum()-total.costs.sum()-(total.nav.iloc[-1]-1))<1e-10
            for t in p.index:
                top.append(dict(model=name,ticker=t,sector=sectors[t],contribution=p[t]))
            if name in ["A_SOFT15","B_SOFT12","C_LowerNicotine"]:
                positive=block.clip(lower=0)
                cap_rows.append(dict(model=name,nicotine_pnl=block.get("Nicotine"),positive_concentration=(positive/positive.sum()).pow(2).sum()))
    for t in BENCH:
        curves[t]=adj[t]/adj[t].iloc[0]
        log_row(t,0,curves[t],price[t]/price[t].iloc[0],"benchmark")
    for x in stock.itertuples():
        divs.append(dict(model=x.ticker,kind="individual",vendor_total_return=x.vendor_adj_total_return,
                         price_return=x.price_return,dividend_contribution=x.dividend_contribution,
                         cash_rebuild_total_return=x.cash_only_total_return,
                         verified_overlay_total_return=x.official_overlay_total_return))
    for regime,mask in [("prior_3m_yield_ge_4pct",lagged.ge(4)),("prior_3m_yield_lt_4pct",lagged.lt(4))]:
        for name,s in curves.items():
            if name not in ["A_SOFT15","B_SOFT12","C_LowerNicotine",*BENCH]:
                continue
            daily=s.pct_change().dropna().loc[mask]
            season.append(dict(model=name,regime=regime,observations=len(daily),
                               compounded_selected_days=(1+daily).prod()-1,
                               annualized_daily_geometric=(1+daily).prod()**(252/len(daily))-1))
    m=output("portfolio_metrics",measures)
    reference=m.query("model=='A_SOFT15' and cost_bps==10").iloc[0]
    summary=m[(m.cost_bps.eq(10))|m.kind.eq("benchmark")].copy()
    for key in ["cagr","max_drawdown","annual_volatility","sharpe","sortino","correlation_spy","dividend_contribution"]:
        summary[f"delta_{key}"]=summary[key]-reference[key]
    summary.to_csv(OUT/"experiment_summary.csv",index=False)
    loo=summary[summary.model.str.startswith("F_Ex_")].copy()
    loo.insert(0,"excluded",loo.model.str.removeprefix("F_Ex_"))
    loo.sort_values("delta_cagr").to_csv(OUT/"leave_one_out.csv",index=False)
    summary[summary.model.str.startswith("E")].to_csv(OUT/"pm_imbby_exclusion.csv",index=False)
    output("dividend_contribution",divs)
    output("sector_attribution",attrs)
    output("stock_attribution",top)
    output("rolling_returns",rolling_rows)
    output("drawdown_analysis",dds)
    output("cost_sensitivity",measures)
    output("high_rate_regime",season)
    output("contribution_concentration",cap_rows)
    output("experiment_weights",weight_rows)
    pd.DataFrame(curves).to_csv(OUT/"daily_nav.csv")
    corr=pd.DataFrame(curves).pct_change().corr()
    corr.to_csv(OUT/"correlation_matrix.csv")
    render_figures(curves,corr,pd.DataFrame(attrs))
    meta(audit,frames,experiments,check,winner)


def render_figures(curves,corr,attr):
    labels={"A_SOFT15":"SOFT 15", "B_SOFT12":"SOFT 12", "C_LowerNicotine":"Low nicotine",
            "D_Equal":"Equal weight", "E3a_WithinNicotine":"Ex PM/IMBBY (within)",
            "E3b_OtherSectors":"Ex PM/IMBBY (other)", **{t:t for t in BENCH}}
    for file,title,draw in [("equity_curves","Growth of $1 in USD",False),
                            ("drawdown_comparison","Drawdown from peak (%)",True)]:
        fig,ax=plt.subplots(figsize=(12,6),layout="constrained")
        for name in labels:
            s=curves[name]
            x=drawdown(s)[0]*100 if draw else s
            ax.plot(x.index,x,label=labels[name],lw=1.2)
        ax.set_title(title+" | portfolios at 10 bps per side")
        ax.legend(ncols=3,fontsize=9)
        ax.grid(alpha=.25)
        fig.savefig(OUT/f"{file}.png",dpi=155)
        plt.close(fig)
    t=attr[attr.model.isin(list(labels)[:4])].pivot(index="model",columns="sector",values="contribution").fillna(0)*100
    t.index=t.index.map(labels)
    ax=t.plot.bar(figsize=(10,5),rot=0,width=.8)
    ax.axhline(0,color="#555555",lw=.7)
    ax.set_ylabel("Contribution (percentage points)")
    ax.set_xlabel("")
    ax.figure.tight_layout()
    ax.figure.savefig(OUT/"sector_attribution.png",dpi=155)
    plt.close(ax.figure)
    t=corr.loc[list(labels),list(labels)]
    fig,ax=plt.subplots(figsize=(10,8),layout="constrained")
    im=ax.imshow(t,vmin=0,vmax=1,cmap="Blues")
    ax.set_xticks(range(len(t)),labels=[labels[k] for k in t],rotation=30,ha="right")
    ax.set_yticks(range(len(t)),labels=[labels[k] for k in t])
    for i in range(len(t)):
        for j in range(len(t)):
            val=t.iloc[i,j]
            ax.text(j,i,f"{val:.2f}",ha="center",va="center",color="white" if val>.6 else "black")
    fig.colorbar(im,ax=ax,label="Daily return correlation")
    fig.savefig(OUT/"correlation_heatmap.png",dpi=155)
    plt.close(fig)


def meta(audit,frames,experiments,check,winner):
    paths={Path("data/metadata/selection.csv"),Path("data/processed/portfolio_nav.csv"),Path("reports/holdings_scorecard.csv"),
           Path("reports/portfolio_metrics.csv"),Path("data/raw/fred/DGS3MO.csv"),Path("src/backtest.py"),
           Path("src/metrics.py"),Path("config/security_identity.csv"),Path("config/verified_actions.csv")}
    paths.update(Path(f"data/processed/{t}.csv") for t in frames)
    paths.update(Path(f"data/raw/sa/{t}_div.json") for t in frames if Path(f"data/raw/sa/{t}_div.json").exists())
    paths.update(p for p in Path("v2/raw").iterdir() if p.is_file() and not p.name.startswith("jpm_js"))
    paths.update(Path("v2").glob("*.py"))
    d=dict(executed_utc=datetime.now(timezone.utc).isoformat(),v1_cagr=check["cagr"],
           v1_reproduced_all_daily_nav=True,dates=[START,END],instruments=len(frames),market_rows=sum(map(len,frames.values())),
           experiments=len(experiments),cost_scenarios=len(experiments)*3,winners=winner,
           audit_status_counts=audit["Validation-Status"].value_counts().to_dict(),
           audit_denominator=len(audit),dependencies={p:__import__(p).__version__ for p in ["numpy","pandas","matplotlib","pypdf"]},
           input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)})
    (OUT/"run_metadata.json").write_text(json.dumps(d,indent=2,ensure_ascii=False,default=str))


if __name__=="__main__":
    main()
