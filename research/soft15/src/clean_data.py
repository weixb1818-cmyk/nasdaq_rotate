"""Normalize USD trading lines and audit observed corporate actions."""
from pathlib import Path
import json

import exchange_calendars as xc
import numpy as np
import pandas as pd

from src.download_data import RAW

ASOF = "2026-12-10"
LAST_MARKET_SESSION = "2026-12-09"
BENCH = ["SPY", "XLP", "SCHD"]


def load_json(relative):
    path = RAW / relative
    return json.loads(path.read_text()) if path.exists() else {}


def clean():
    u = pd.read_csv("config/universe.csv")
    market = {}
    events, audit, anomalies = [], [], []
    sessions = xc.get_calendar("XNYS", start="2021-01-01", end=ASOF).sessions
    actions = pd.read_csv("config/verified_actions.csv")
    for ticker in [*u.ticker, *BENCH]:
        source = f"sa/{ticker}_price.json"
        x = pd.DataFrame(load_json(source).get("data", []))
        if x.empty:
            raise ValueError(f"No adjusted market data: {ticker}")
        x = x.rename(columns=dict(t="Date", o="Open", h="High", l="Low", c="Close",
                                  a="Adjusted Close", v="Volume")).set_index("Date").sort_index()
        x.index = pd.to_datetime(x.index)
        discarded = 0
        if ticker == "FLUT":
            discarded = int((x.index < "2024-01-29").sum())
            x = x.loc["2024-01-29":]
        x = x.loc[:LAST_MARKET_SESSION]
        cols = ["Open", "High", "Low", "Close", "Adjusted Close", "Volume"]
        x = x[cols].apply(pd.to_numeric, errors="coerce")
        if (x.index.has_duplicates or x[cols].isna().any().any() or
                (x[cols[:-1]] <= 0).any().any() or (x.Volume < 0).any()):
            raise ValueError(f"Invalid input: {ticker}")
        if (x.High + 0.011 < x[["Open", "Close", "Low"]].max(axis=1)).any() or (
                x.Low - 0.011 > x[["Open", "Close", "High"]].min(axis=1)).any():
            raise ValueError(f"Invalid OHLC: {ticker}")
        div = load_json(f"sa/{ticker}_div.json").get("data") or {}
        dividends = {}
        for row in div.get("history", []):
            date = pd.Timestamp(row["dt"])
            if x.index[0] <= date <= x.index[-1]:
                amount = float(row["amt"].replace("$", "").replace(",", ""))
                dividends[date] = dividends.get(date, 0) + amount
                events.append((ticker, date, "reported_dividend", amount, f"sa/{ticker}_div.json"))
        x["Dividends"] = pd.Series(dividends, dtype=float).reindex(x.index)
        x["Stock Splits"] = np.nan
        for a in actions.loc[actions.ticker.eq(ticker)].itertuples():
            date = pd.Timestamp(a.date)
            if date in x.index:
                x.loc[date, "Stock Splits"] = a.ratio
                events.append((ticker, date, "verified_split", a.ratio, a.source))
        # The vendor's price series is already split-adjusted. Never multiply by an event again.
        delta = x["Adjusted Close"].pct_change() - x.Close.pct_change()
        adj_dates = delta[delta.abs() >= 0.0002].index
        overlap = adj_dates.intersection(pd.DatetimeIndex(list(dividends)))
        unexpected = adj_dates.difference(overlap)
        for date in unexpected:
            anomalies.append((ticker, date, "adjustment_without_reported_ex_date", delta.loc[date]))
        for date, ret in x["Adjusted Close"].pct_change().dropna().items():
            if abs(ret) >= .20:
                anomalies.append((ticker, date, "daily_total_return_abs_ge_20pct", ret))
        for d in x.index.difference(sessions):
            raise ValueError(f"Non-session bar: {ticker} {d}")
        missing = sessions[(sessions >= x.index[0]) & (sessions <= x.index[-1])].difference(x.index)
        nd = (load_json(f"nasdaq/{ticker}.json").get("data") or {}).get("tradesTable", {}).get("rows") or []
        nd = pd.DataFrame(nd)
        matches = checked = 0
        if len(nd):
            nd.index = pd.to_datetime(nd.date, format="%m/%d/%Y")
            official = pd.to_numeric(nd.close.str.replace(r"[$,]", "", regex=True), errors="coerce")
            comp = x.Close.to_frame().join(official.rename("check")).dropna()
            checked = len(comp)
            matches = int(((comp.Close / comp.check - 1).abs() <= .002).sum())
        liquidity = (x.Close * x.Volume).tail(60).median()
        metadata = load_json(source + ".meta")
        audit.append(dict(ticker=ticker, start=x.index[0].date(), end=x.index[-1].date(), sessions=len(x),
                          missing_count=len(missing), missing_dates=" ".join(str(d.date()) for d in missing),
                          zero_volume=int(x.Volume.eq(0).sum()), median_60d_dollar_volume=liquidity,
                          adjusted_non_null=int(x["Adjusted Close"].notna().sum()),
                          dividends_reported=len(dividends), implied_adjust_events=len(adj_dates),
                          ex_dates_matched=len(overlap),
                          dividend_date_coverage=len(overlap)/len(adj_dates) if len(adj_dates) else np.nan,
                          verified_splits=int(x["Stock Splits"].notna().sum()),
                          nasdaq_overlap=checked, nasdaq_matches_within_20bps=matches,
                          removed_pre_nyse=discarded, source=source, source_url=metadata.get("url"),
                          download_utc=metadata.get("download_utc"), sha256=metadata.get("sha256"),
                          grade=("B" if not checked or len(unexpected) or len(missing) or matches < checked*.98 else "A")))
        x.to_csv(f"data/processed/{ticker}.csv")
        market[ticker] = x
    coverage = pd.DataFrame(audit).set_index("ticker")
    coverage.to_csv("reports/data_coverage.csv")
    pd.DataFrame(events, columns=["ticker","date","type","value","source"]).to_csv("reports/corporate_actions.csv",index=False)
    pd.DataFrame(anomalies, columns=["ticker","date","type","value"]).to_csv("reports/data_anomalies.csv",index=False)
    return market, coverage
