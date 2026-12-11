import unittest

import numpy as np
import pandas as pd

from src.backtest import run
from src.metrics import drawdown, rolling


class BacktestTest(unittest.TestCase):
    def setUp(self):
        dates = pd.to_datetime(["2024-12-30", "2024-12-31", "2025-01-02", "2025-01-03"])
        self.prices = pd.DataFrame({"A":[100,200,300,300], "B":[100,100,100,150]}, index=dates)
        self.weights = pd.Series({"A":.5,"B":.5})

    def test_rebalance_after_first_session_return(self):
        result=run(self.prices,self.weights,0)
        np.testing.assert_allclose(result.nav,[1,1.5,2,2.5])
        self.assertEqual(result.trades.iloc[-1].instruction_after_close,self.prices.index[1])
        self.assertAlmostEqual(result.pnl.sum().sum(),1.5)

    def test_gross_buy_sell_cost_and_self_financing(self):
        result=run(self.prices,self.weights,25)
        self.assertAlmostEqual(result.nav.iloc[0],1/1.0025)
        self.assertAlmostEqual(result.trades.iloc[-1].gross_notional_per_start_dollar,1/1.0025)
        self.assertAlmostEqual(result.costs.iloc[2],.0025/1.0025)
        self.assertAlmostEqual(result.nav.iloc[-1],(2-.0025)/1.0025*1.25)

    def test_no_fill_on_missing_price(self):
        p=self.prices.copy()
        p.iloc[1,0]=np.nan
        with self.assertRaises(ValueError):
            run(p,self.weights,0)

    def test_recovery_and_short_rolling(self):
        nav=pd.Series([1,1.2,.9,1.2],index=self.prices.index)
        depth,d=drawdown(nav)
        self.assertAlmostEqual(depth.min(),-.25)
        self.assertEqual(d["recovery_calendar_days"],1)
        self.assertTrue(rolling(nav,3).empty)
