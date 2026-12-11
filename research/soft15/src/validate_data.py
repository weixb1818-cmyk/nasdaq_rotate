"""Independently reconcile reports with price endpoints and fixed-weight segments."""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from src.portfolio import weights


def verify():
    r=Path("reports")
    metrics=pd.read_csv(r/"portfolio_metrics.csv")
    cv=pd.read_csv(r/"data_coverage.csv")
    selection=pd.read_csv(r/"holdings_scorecard.csv",index_col="ticker")
    manifest=json.loads(Path("data/metadata/run_manifest.json").read_text())
    for file,wanted in manifest["input_sha256"].items():
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==wanted, file
    assert len(selection)==26 and selection.selected.sum()==15
    assert cv.sessions.sum()==35860 and len(cv)==29
    assert cv.missing_count.sum()==0
    assert cv.loc[cv.ticker.eq("FLUT"),"start"].iat[0]=="2024-01-29"
    checks=0
    price_cache={}
    for ticker in cv.ticker:
        price_cache[ticker]=pd.read_csv(f"data/processed/{ticker}.csv",index_col="Date",parse_dates=True)
    for m in metrics.itertuples():
        expected=(1+m.total_return)**(365.2425/(pd.Timestamp(m.end)-pd.Timestamp(m.start)).days)-1
        assert np.isclose(m.cagr,expected,atol=1e-12),m.model
        assert np.isclose(m.dividend_contribution,m.total_return-m.price_return,atol=1e-12)
        if m.kind=="portfolio":
            others=metrics[(metrics.start==m.start)&(metrics.end==m.end)&metrics.kind.eq("benchmark")]
            assert len(others)==3
        if m.kind!="portfolio":
            symbol=m.model.split("_")[0]
            x=price_cache[symbol].loc[m.start:m.end]
            assert np.isclose(m.total_return,x["Adjusted Close"].iloc[-1]/x["Adjusted Close"].iloc[0]-1)
            assert np.isclose(m.price_return,x.Close.iloc[-1]/x.Close.iloc[0]-1)
        if m.cost_bps==0 and m.kind=="portfolio":
            family="selected" if m.model.startswith("selected") else "baseline"
            drop=["FLUT"] if "exFLUT" in m.model else []
            w=weights(selection,f"{family}_{m.model[-1]}",drop)
            panels={ticker:price_cache[ticker].loc[m.start:m.end,"Adjusted Close"] for ticker in w.index}
            panel=pd.DataFrame(panels)
            annual=panel.index[panel.index.to_series().dt.year.ne(panel.index.to_series().dt.year.shift())]
            boundaries=annual.append(pd.DatetimeIndex([panel.index[-1]])).unique()
            factors=[(panel.loc[end]/panel.loc[start]).dot(w) for start,end in zip(boundaries[:-1],boundaries[1:])]
            expected=np.prod(factors)-1
            assert np.isclose(m.total_return,expected,atol=1e-11),(m.model,expected,m.total_return)
            checks+=1
    for _,group in metrics[metrics.kind.eq("portfolio")].groupby("model"):
        assert group.sort_values("cost_bps").total_return.is_monotonic_decreasing
    attribution=pd.read_csv(r/"sector_attribution.csv")
    total=attribution.groupby(["model","cost_bps"]).contribution.sum()
    model=metrics[metrics.kind.eq("portfolio")].set_index(["model","cost_bps"]).total_return
    np.testing.assert_allclose(total.sort_index(),model.sort_index(),atol=1e-11)
    print(f"Verified {len(manifest['input_sha256'])} input hashes, {len(metrics)} performance rows, "
          f"{checks} zero-cost portfolios against independent yearly segment products, "
          f"{len(model)} attribution and cost scenarios.")


if __name__=="__main__":
    verify()
