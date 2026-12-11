"""One command to reproduce conclusions from cached or freshly collected inputs."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yaml

from src.backtest import run
from src.clean_data import BENCH, clean
from src.download_data import download, adjusted_sources, research_sources
from src.fundamentals import score
from src.metrics import drawdown, metrics, rolling
from src.portfolio import levels, weights
from src.stress_test import stress


def analyze(market, card, settings):
    rates=pd.read_csv("data/raw/fred/DGS3MO.csv",index_col=0,parse_dates=True).DGS3MO
    dates=market["SPY"].index
    # Use a previously observed yield and accrue on actual elapsed calendar days.
    rf=rates.reindex(rates.index.union(dates)).sort_index().ffill().shift(1).reindex(dates)
    elapsed=dates.to_series().diff().dt.days.fillna(0)
    rf=(1+rf/100)**(elapsed/365.2425)-1
    common_start=market["FLUT"].index[0]
    result_rows, annual_rows, roll_rows, dd_rows, trade_rows, attribution, stock_attribution, decomp, stress_rows = ([] for _ in range(9))
    curves={}
    specs={}
    for family,drop,start in [("selected",[],None),("baseline",[],None),
                              ("baseline_exFLUT",["FLUT"],None),
                              ("selected_common",[],common_start),("baseline_common",[],common_start),
                              ("baseline_exFLUT_common",["FLUT"],common_start)]:
        weight_family="selected" if family.startswith("selected") else "baseline"
        for model in ["A","B","C"]:
            name=f"{family}_{model}"
            w=weights(card,f"{weight_family}_{model}",drop)
            index=levels(market,[*w.index,*BENCH],"Adjusted Close",start).index
            specs[name]=(w,index)
    def record(name,bps,total,price,kind):
        m,a,dd=metrics(total,rf)
        keys=dict(model=name,cost_bps=bps,kind=kind)
        result_rows.append(dict(**keys,**m,price_return=price.iloc[-1]-1,
                                dividend_contribution=total.iloc[-1]-price.iloc[-1]))
        decomp.append(dict(**keys,total_return=m["total_return"],price_return=price.iloc[-1]-1,
                           dividend_contribution=total.iloc[-1]-price.iloc[-1]))
        for y,val in a.items():
            partial=y in [total.index[0].year,total.index[-1].year]
            annual_rows.append(dict(**keys,year=y,return_pct=val,partial=partial))
        roll_found=False
        for window in [3,5,10]:
            series=rolling(total,window)
            if series.empty:
                roll_rows.append(dict(**keys,years=window,status="insufficient_history"))
            else:
                roll_found=True
                roll_rows.extend(dict(**keys,years=window,date=d.date(),annualized_return=r,status="ok") for d,r in series.items())
        dd_rows.append(dict(**keys,max_drawdown=m["max_drawdown"],**dd))
    key_date={}
    for name,(w,index) in specs.items():
        adj=levels(market,list(w.index),"Adjusted Close").loc[index]
        close=levels(market,list(w.index),"Close").loc[index]
        for bps in settings["cost_bps"]:
            tr=run(adj,w,bps)
            px=run(close,w,bps)
            record(name,bps,tr.nav,px.nav,"portfolio")
            for trade in tr.trades.to_dict("records"):
                trade_rows.append(dict(model=name,cost_bps=bps,**trade))
            contrib=tr.pnl.sum()
            for t,v in contrib.items():
                stock_attribution.append(dict(model=name,cost_bps=bps,ticker=t,sector=card.at[t,"sector"],contribution=v))
            for k,v in contrib.groupby(card.sector).sum().items():
                attribution.append(dict(model=name,cost_bps=bps,sector=k,contribution=v))
            attribution.append(dict(model=name,cost_bps=bps,sector="Trading costs",contribution=-tr.costs.sum()))
            if bps==10:
                curves[name]=tr.nav
                if name in ["selected_B","baseline_exFLUT_B","baseline_B"]:
                    stress_rows.extend(stress(market,card,name,tr,rf,settings))
        key_date[index[0]]=index
    for initial,index in key_date.items():
        for ticker in BENCH:
            name=f"{ticker}_{initial.date()}"
            x=market[ticker].loc[index]
            total=x["Adjusted Close"]/x["Adjusted Close"].iloc[0]
            price=x.Close/x.Close.iloc[0]
            record(name,0,total,price,"benchmark")
            curves[name]=total
    for t in card.index:
        x=market[t]
        record(t,0,x["Adjusted Close"]/x["Adjusted Close"].iloc[0],x.Close/x.Close.iloc[0],"individual")
    outputs={"portfolio_metrics":result_rows,"annual_returns":annual_rows,"rolling_returns":roll_rows,
             "drawdowns":dd_rows,"rebalances":trade_rows,"sector_attribution":attribution,
             "stock_attribution":stock_attribution,"dividend_decomposition":decomp,"stress_tests":stress_rows}
    for name,values in outputs.items():
        pd.DataFrame(values).to_csv(f"reports/{name}.csv",index=False)
    pd.concat(curves,axis=1).to_csv("data/processed/portfolio_nav.csv")
    plots(curves)
    return pd.DataFrame(result_rows)


def plots(curves):
    portfolio_styles = {
        "selected_B": ("Final 15", "#0072B2"),
        "selected_common_B": ("Final 15", "#0072B2"),
        "baseline_B": ("Original 15", "#CC79A7"),
        "baseline_exFLUT_B": ("Original ex-Flutter", "#D55E00"),
        "baseline_exFLUT_common_B": ("Original ex-Flutter", "#D55E00"),
    }
    benchmark_styles = {"SPY":"#333333", "XLP":"#009E73", "SCHD":"#8064A2"}
    for file,title,transform in [
        ("equity_curve","USD total-return wealth",lambda x:x),
        ("drawdown","Drawdown from prior peak",lambda x:drawdown(x)[0]*100),
        ("rolling_returns","Rolling 3-year annualized total returns",lambda x:rolling(x,3)*100),
    ]:
        fig,axes=plt.subplots(1,2,figsize=(13,4.5),layout="constrained")
        for ax,base in zip(axes,["selected_B","baseline_B"]):
            anchor=curves[base].index[0].date()
            names = [(x,label,color) for x,(label,color) in portfolio_styles.items()
                     if curves[x].index[0].date()==anchor]
            names += [(f"{t}_{anchor}",t,benchmark_styles[t]) for t in BENCH]
            plotted=False
            for line,label,color in names:
                serie=transform(curves[line])
                if not serie.empty:
                    ax.plot(serie.index,serie,label=label,color=color,linewidth=1.2)
                    plotted=True
            ax.set_title(f"{anchor} to {curves[base].index[-1].date()}")
            ax.set_ylabel("Growth of $1" if file=="equity_curve" else "%")
            ax.grid(alpha=.2)
            if plotted:
                ax.legend(fontsize=8)
            else:
                ax.text(.5,.5,"Window exceeds available history",ha="center",transform=ax.transAxes)
        fig.suptitle(title)
        fig.savefig(f"reports/{file}.png",dpi=160)
        plt.close(fig)


def manifest():
    inputs={}
    for root in ["data/raw","config","src"]:
        for f in sorted(Path(root).rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                inputs[str(f)]=hashlib.sha256(f.read_bytes()).hexdigest()
    inputs["run.py"]=hashlib.sha256(Path("run.py").read_bytes()).hexdigest()
    versions=subprocess.check_output([sys.executable,"-m","pip","freeze"],text=True)
    Path("requirements.txt").write_text(versions)
    Path("data/metadata/run_manifest.json").write_text(json.dumps(dict(
        executed_at_utc=datetime.now(timezone.utc).isoformat(),python=sys.version,platform=platform.platform(),
        input_sha256=inputs,settings=Path("config/settings.yaml").read_text(),dependencies=versions.splitlines(),
        command="python run.py"),indent=2,ensure_ascii=False))


def main():
    args=argparse.ArgumentParser()
    args.add_argument("--download",action="store_true",help="Resume cached market and filing downloads")
    ns=args.parse_args()
    if ns.download:
        download()
        adjusted_sources()
        research_sources()
    settings=yaml.safe_load(Path("config/settings.yaml").read_text())
    market,coverage=clean()
    card=score(market,coverage)
    rows=analyze(market,card,settings)
    manifest()
    from src.report import write_report
    write_report(rows,card,coverage)
    print(rows.loc[(rows.kind!="individual") & rows.cost_bps.isin([0,10])].to_string(index=False))


if __name__=="__main__":
    main()
