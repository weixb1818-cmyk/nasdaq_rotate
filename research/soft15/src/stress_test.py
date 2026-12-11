import pandas as pd

from src.backtest import run
from src.clean_data import BENCH
from src.metrics import metrics
from src.portfolio import levels,weights


def stress(market, card, name, base, rf, settings):
    start,end=base.nav.index[[0,-1]]
    w=weights(card,name)
    valid=levels(market,list(w.index),"Adjusted Close",start,end)
    winners=valid.iloc[-1].div(valid.iloc[0]).nlargest(2).index.tolist()
    sector=card.sector
    rows=[]
    for label,drop in [
        ("剔除区间个股总回报排名前两只",winners),("剔除PM",["PM"]),
        ("剔除OTC持仓",["IMBBY"]),
        ("剔除博彩",w.index[sector.loc[w.index].eq("Gaming")].tolist()),
        ("剔除整个尼古丁板块",w.index[sector.loc[w.index].eq("Nicotine")].tolist()),
    ]:
        retained=weights(card,name,drop)
        adjusted=run(levels(market,list(retained.index),"Adjusted Close",start,end),retained,10)
        m,_,_=metrics(adjusted.nav,rf)
        rows.append(dict(model=name,kind="historical_removal",case=label,tickers=" ".join(drop),**m,
                         change_in_cagr=m["cagr"]-metrics(base.nav,rf)[0]["cagr"]))
    nico=w[sector.loc[w.index].eq("Nicotine")]
    for label,drop in [("尼古丁子组合",None),("尼古丁子组合剔除PM","PM")]:
        s=nico.drop(index=drop) if drop else nico
        sub=run(levels(market,list(s.index),"Adjusted Close",start,end),s/s.sum(),10)
        rows.append(dict(model=name,kind="historical_subset",case=label,tickers=" ".join(s.index),**metrics(sub.nav,rf)[0]))
    for label,group,drop in [
        ("咖啡因下跌20%","Caffeine",-.20),("酒精下跌20%","Alcohol",-.20),
        ("博彩下跌30%","Gaming",-.30),("尼古丁监管冲击","Nicotine",settings["nicotine_shock"]),
        ("四板块同时估值压缩","ALL",settings["all_sector_shock"]),
    ]:
        target=base.weights if group=="ALL" else base.weights[sector.loc[base.weights.index].eq(group)]
        rows.append(dict(model=name,kind="hypothetical_1day",case=label,asof=end.date(),
                         shock=drop,exposure=target.sum(),total_return=target.sum()*drop))
    for label,first,last in [("2022熊市窗口","2022-01-03","2022-10-12"),
                             ("2025急跌窗口","2025-02-19","2025-04-08")]:
        if start>pd.Timestamp(first) or end<pd.Timestamp(last):
            rows.append(dict(model=name,kind="historical_window",case=label,status="outside_history"))
            continue
        series={name:base.nav.loc[first:last]}
        series.update({t:market[t]["Adjusted Close"].loc[first:last] for t in BENCH})
        for t,v in series.items():
            rows.append(dict(model=name,kind="historical_window",case=label,tickers=t,start=v.index[0].date(),
                             end=v.index[-1].date(),total_return=v.iloc[-1]/v.iloc[0]-1,
                             max_drawdown=(v/v.cummax()-1).min()))
    return rows
