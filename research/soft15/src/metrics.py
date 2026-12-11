import numpy as np
import pandas as pd


def drawdown(nav):
    peak_values = np.maximum(1., nav.cummax())
    depth = nav/peak_values-1
    trough = depth.idxmin()
    peak = nav.loc[:trough].idxmax()
    threshold = peak_values.loc[trough]
    recovery = nav.loc[trough:][nav.loc[trough:]>=threshold].first_valid_index()
    end = recovery if recovery is not None else nav.index[-1]
    return depth, dict(peak_date=peak.date(), trough_date=trough.date(),
                       recovery_date=recovery.date() if recovery is not None else None,
                       recovery_calendar_days=(end-trough).days,
                       peak_to_recovery_or_end_days=(end-peak).days,
                       recovery_censored=recovery is None)


def metrics(nav, rf):
    t = (nav.index[-1]-nav.index[0]).days/365.2425
    avg = nav.iloc[-1]**(1/t)-1
    returns = nav.pct_change().dropna()
    excess = returns-rf.reindex(returns.index)
    if excess.isna().any():
        raise ValueError("Missing risk free returns")
    dd, dates = drawdown(nav)
    down = np.sqrt(np.mean(np.minimum(excess,0)**2))
    std = returns.std(ddof=1)
    annual = nav.groupby(nav.index.year).last()
    annual = annual/annual.shift(fill_value=1.)-1
    full = annual.loc[(annual.index>nav.index[0].year)&(annual.index<nav.index[-1].year)]
    return dict(start=nav.index[0].date(), end=nav.index[-1].date(), sessions=len(nav),
                cagr=avg,total_return=nav.iloc[-1]-1,max_drawdown=dd.min(),annual_volatility=std*np.sqrt(252),
                sharpe=excess.mean()/excess.std(ddof=1)*np.sqrt(252) if excess.std()>0 else np.nan,
                sortino=excess.mean()/down*np.sqrt(252) if down else np.nan,
                calmar=avg/abs(dd.min()) if dd.min()<0 else np.nan,
                best_year=str(full.idxmax()) if len(full) else None,best_year_return=full.max(),
                worst_year=str(full.idxmin()) if len(full) else None,worst_year_return=full.min()), annual, dates


def rolling(nav, years):
    anchor = nav.index - pd.DateOffset(years=years)
    loc = nav.index.searchsorted(anchor,side="right")-1
    available=loc>=0
    paired=nav.iloc[loc[available]].to_numpy()
    end=nav.index[available]
    years_elapsed=(end-nav.index[loc[available]]).days/365.2425
    return pd.Series((nav.loc[end].to_numpy()/paired)**(1/years_elapsed)-1,index=end)
