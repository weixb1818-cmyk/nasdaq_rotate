"""Annual first-session close execution with self-financing turnover costs."""
from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class Result:
    nav: pd.Series
    pnl: pd.DataFrame
    costs: pd.Series
    weights: pd.Series
    trades: pd.DataFrame


def rebalance(old, weights, rate, cash=0.):
    equity = old.sum() + cash
    # Solve new equity = pre-trade equity - rate * gross traded notional.
    net = equity
    for _ in range(12):
        turnover = np.abs(weights * net - old).sum()
        net = equity - rate * turnover
    cost = equity - net
    return weights * net, cost, turnover


def run(levels, weights, bps):
    weights = weights.reindex(levels.columns)
    if (levels.isna().any().any() or (levels <= 0).any().any() or len(levels)<2 or
            weights.isna().any() or (weights < 0).any() or not np.isclose(weights.sum(),1)):
        raise ValueError("Invalid prices or weights")
    holdings = np.zeros(len(weights))
    allocation = weights.to_numpy()
    rate = bps/10000
    day_returns = levels.pct_change().fillna(0).to_numpy()
    changes = np.zeros_like(day_returns)
    nav = np.zeros(len(levels))
    costs = np.zeros(len(levels))
    trades = []
    for i, date in enumerate(levels.index):
        change = holdings*day_returns[i]
        holdings += change
        changes[i] = change
        if not i or date.year != levels.index[i-1].year:
            holdings, cost, gross = rebalance(holdings, allocation, rate, 1. if not i else 0.)
            costs[i] = cost
            trades.append((date, levels.index[i-1] if i else pd.NaT, gross, cost, not i))
        nav[i] = holdings.sum()
    series = pd.Series(nav, index=levels.index)
    if not np.isclose(1+changes.sum()-costs.sum(), series.iloc[-1]):
        raise ArithmeticError("Attribution fails to reconcile")
    return Result(series, pd.DataFrame(changes,index=levels.index,columns=levels.columns),
                  pd.Series(costs,index=levels.index), pd.Series(holdings/holdings.sum(),index=levels.columns),
                  pd.DataFrame(trades,columns=["execution","instruction_after_close","gross_notional_per_start_dollar","cost","inception"]))
