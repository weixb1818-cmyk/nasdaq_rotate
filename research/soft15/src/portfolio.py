import pandas as pd


def weights(card, name, drop=()):
    rows = card.drop(index=list(drop)).copy()
    rows = rows[rows.baseline.gt(0)] if name.startswith("baseline_") else rows[rows.selected]
    model = name.split("_")[-1]
    if model == "A":
        w = pd.Series(1.,index=rows.index)
    elif model == "B":
        w = rows.baseline if name.startswith("baseline_") else rows.target_weight
    elif model == "C":
        w = 1/rows.sector.map(rows.sector.value_counts())
    else:
        raise ValueError(name)
    return w/w.sum()


def levels(market, tickers, key, start=None, end=None):
    x = pd.concat({t:market[t][key] for t in tickers},axis=1).sort_index()
    first = max(market[t].index[0] for t in tickers)
    last = min(market[t].index[-1] for t in tickers)
    if start is not None:
        first=max(first,pd.Timestamp(start))
    if end is not None:
        last=min(last,pd.Timestamp(end))
    result=x.loc[first:last]
    if result.isna().any().any():
        raise ValueError(f"Missing bars inside common history: {result.isna().sum().to_dict()}")
    return result
