"""As-of annual SEC company facts, explicit source lineage, and selection."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from src.clean_data import ASOF, load_json

TAGS = {
    "revenue": "RevenueFromContractWithCustomerExcludingAssessedTax Revenues SalesRevenueNet Revenue RevenueFromContractsWithCustomers RevenueFromContractWithCustomerIncludingAssessedTax",
    "gross": "GrossProfit",
    "cogs": "CostOfRevenue CostOfGoodsAndServicesSold CostOfSales",
    "operating": "OperatingIncomeLoss ProfitLossFromOperatingActivities",
    "net_income": "NetIncomeLoss ProfitLossAttributableToOwnersOfParent ProfitLoss",
    "cfo": "NetCashProvidedByUsedInOperatingActivities CashFlowsFromUsedInOperatingActivities NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
    "capex": "PaymentsToAcquirePropertyPlantAndEquipment PaymentsToAcquireProductiveAssets PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets",
    "da": "DepreciationDepletionAndAmortization DepreciationDepletionAndAmortizationPropertyPlantAndEquipment DepreciationAndAmortisationExpense DepreciationAndAmortization AdjustmentsForDepreciationAndAmortisationExpense",
    "tax": "IncomeTaxExpenseBenefit IncomeTaxExpenseContinuingOperations",
    "pretax": "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest ProfitLossBeforeTax",
    "cash": "CashAndCashEquivalentsAtCarryingValue CashAndCashEquivalents",
    "eq": "StockholdersEquity EquityAttributableToOwnersOfParent Equity",
    "debt_total": "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities LongTermDebt Borrowings",
    "debt_long": "LongTermDebtNoncurrent LongTermDebtAndCapitalLeaseObligationsNoncurrent LongtermBorrowings",
    "debt_current": "LongTermDebtCurrent LongTermDebtAndCapitalLeaseObligationsCurrent CurrentPortionOfLongtermBorrowings CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
    "short_debt": "ShortTermBorrowings ShorttermBorrowings",
    "dividends_paid": "PaymentsOfDividendsCommonStock PaymentsOfDividends DividendsPaidClassifiedAsFinancingActivities",
    "buybacks": "PaymentsForRepurchaseOfCommonStock PaymentsForRepurchaseOfEquity ClassOfEquityRepurchase",
    "shares": "CommonStockSharesOutstanding EntityCommonStockSharesOutstanding NumberOfSharesOutstanding",
}
INSTANT = {"cash", "eq", "debt_total", "debt_long", "debt_current", "short_debt", "shares"}


def facts_for(facts, key, unit=None, end=None, filing_ceiling=ASOF):
    events = []
    tags = TAGS[key].split()
    for ns in ["us-gaap", "ifrs-full", "dei"]:
        for i, tag in enumerate(tags):
            for units, rows in facts.get(ns, {}).get(tag, {}).get("units", {}).items():
                if (unit and units != unit) or (not unit and units not in ["USD","GBP","EUR","BRL","JPY"]):
                    continue
                for row in rows:
                    if row.get("form") not in ["10-K", "20-F", "40-F", "10-K/A", "20-F/A"]:
                        continue
                    if not row.get("filed") or row["filed"] > filing_ceiling or (end and row["end"] != end):
                        continue
                    if key in INSTANT:
                        if row.get("start"):
                            continue
                    elif not row.get("start") or not 350 <= (pd.Timestamp(row["end"]) - pd.Timestamp(row["start"])).days <= 380:
                        continue
                    events.append({**row, "unit":units, "tag":f"{ns}:{tag}", "priority":i})
    if not events:
        return None
    latest = max(r["end"] for r in events)
    return sorted((r for r in events if r["end"] == latest),
                  key=lambda r:(r["priority"], r["filed"], r.get("accn", "")))[0]


def score(market, coverage):
    universe = pd.read_csv("config/universe.csv")
    overrides = pd.read_csv("config/official_fundamentals.csv").set_index("ticker")
    fx_source = load_json("fx/ecb.json")
    fx = {"USD": 1, **fx_source.get("rates", {})}
    manual = pd.read_csv("config/filing_adjustments.csv")
    raw, lineage = [], []
    for row in universe.to_dict("records"):
        ticker = row["ticker"]
        f = load_json(f"sec/{ticker}.json")
        facts = f.get("facts", {})
        revenue = facts_for(facts, "revenue")
        vals = {}
        if revenue and ticker not in overrides.index:
            end, currency = revenue["end"], revenue["unit"]
            row.update(fiscal_end=end, currency=currency, filed=revenue["filed"],
                       source=f"https://www.sec.gov/Archives/edgar/data/{f['cik']}/{revenue['accn'].replace('-', '')}/")
            for key in TAGS:
                fact = facts_for(facts, key, "shares" if key == "shares" else currency, end)
                if fact:
                    vals[key] = fact["val"]
                    lineage.append(dict(ticker=ticker, metric=key, **fact,
                                        source=f"https://www.sec.gov/Archives/edgar/data/{f['cik']}/{fact['accn'].replace('-', '')}/"))
            for yrs in [1, 3, 5]:
                olddate = pd.Timestamp(end) - pd.DateOffset(years=yrs)
                old = None
                for day in [0, *range(-7,0), *range(1,8)]:
                    trial = (olddate + pd.Timedelta(days=day)).date().isoformat()
                    old = facts_for(facts, "revenue", currency, trial)
                    if old:
                        break
                if old and old["val"] > 0 and vals.get("revenue",0)>0:
                    vals[f"sales_cagr_{yrs}y"] = (vals["revenue"]/old["val"])**(1/yrs)-1
                    lineage.append(dict(ticker=ticker, metric=f"comparison_revenue_{yrs}y", **old,
                                        source=f"https://www.sec.gov/Archives/edgar/data/{f['cik']}/{old['accn'].replace('-', '')}/"))
            oldshares = facts_for(facts,"shares","shares",
                                 (pd.Timestamp(end)-pd.DateOffset(years=1)).date().isoformat())
            if oldshares and oldshares["val"] and vals.get("shares"):
                vals["shares_change_1y"] = vals["shares"]/oldshares["val"]-1
                lineage.append(dict(ticker=ticker,metric="comparison_shares_1y",**oldshares,
                                    source=f"https://www.sec.gov/Archives/edgar/data/{f['cik']}/{oldshares['accn'].replace('-', '')}/"))
        else:
            vals = overrides.loc[ticker].dropna().to_dict()
            row.update({k: vals.pop(k) for k in ["fiscal_end","filed","currency","source"]})
            for key,value in vals.items():
                lineage.append(dict(ticker=ticker, metric=key, val=value, end=row["fiscal_end"],
                                    filed=row["filed"], unit=row["currency"], source=row["source"]))
        # Filing-level line items missing from a standardized consolidated tag.
        for m in manual.loc[manual.ticker.eq(ticker) & manual.end.eq(row["fiscal_end"])].itertuples():
            vals[m.metric] = m.value
            lineage.append(dict(ticker=ticker, metric=m.metric, val=m.value, end=m.end,
                                filed=m.filed, unit=row["currency"], source=m.source, tag=m.basis))
        base = vals.get("revenue", np.nan)
        cfo, capex = vals.get("cfo",np.nan), vals.get("capex",np.nan)
        capex += vals.get("software_capex",0)
        fcf = vals.get("fcf_override", cfo - capex)
        op, profit = vals.get("operating",np.nan), vals.get("net_income",np.nan)
        da = vals.get("da",np.nan)
        ebitda = op + da
        debt = vals.get("debt_total",np.nan)
        if row["currency"] in ("USD",) and "debt_long" in vals and "debt_current" in vals:
            debt = vals["debt_long"] + vals["debt_current"] + vals.get("short_debt",0)
        elif not np.isfinite(debt) and "debt_long" in vals:
            short = vals.get("debt_current", vals.get("short_debt", np.nan))
            debt = vals["debt_long"] + short
        cash = vals.get("cash",np.nan)
        nd = vals.get("net_debt", debt - cash)
        overview = Path(f"data/raw/overview/{ticker}.html").read_text()
        cap = float(re.findall(r"marketCap:(\d+)", overview)[-1])
        exchange = re.findall(r'exchange:"([^"]+)"', overview)[-1]
        fx_rate = fx.get(row["currency"], np.nan)
        mcap = cap * fx_rate
        x = market[ticker]
        yearly_div = x.Dividends.fillna(0).groupby(x.index.year).sum()
        dps = yearly_div.get(2025, np.nan)
        dps_previous = yearly_div.get(2024, np.nan)
        pe = mcap/profit if profit>0 else np.nan
        ev_ebitda = (mcap+nd)/ebitda if ebitda>0 else np.nan
        fcy = fcf/mcap
        lev = nd/ebitda if ebitda>0 else np.nan
        earnings_rate = vals.get("tax",np.nan)/vals.get("pretax",np.nan) if vals.get("pretax",0)>0 else np.nan
        # Negative equity or tax outside 0–40% voids this simplified proxy.
        ic = vals.get("eq",np.nan) + nd
        roic = op*(1-earnings_rate)/ic if ic>0 and vals.get("eq",0)>0 and 0<=earnings_rate<=.4 else np.nan
        payout = vals.get("dividends_paid",np.nan)/profit if profit>0 else np.nan
        quality = int(np.interp(fcf/base, [-.05,0,.05,.10,.18,.25], [0,4,8,12,17,20])) if np.isfinite(fcf) else 0
        balance = int(np.interp(lev, [0,1,2,3,4,6], [10,9,8,6,4,0])) if np.isfinite(lev) else 4
        distribution = 1 if fcf>0 else 0
        distribution += 2 if dps>0 else 0
        distribution += int(dps>dps_previous) if np.isfinite(dps_previous) else 0
        distribution += int(vals.get("buybacks",0)>0)
        valuation = int(np.interp(fcy, [-.02,0,.02,.04,.06,.09], [0,1,3,5,8,10])) if np.isfinite(fcy) else 0
        row.update(vals, exchange=exchange, gross_margin=vals.get("gross",base-vals.get("cogs",np.nan))/base,
                   operating_margin=op/base, fcf=fcf, fcf_margin=fcf/base, net_debt=nd, net_debt_ebitda=lev,
                   roic_year_end_proxy=roic, market_cap_usd=cap, fx_local_per_usd=fx_rate,
                   fx_date=fx_source.get("date"), pe_fy=pe, ev_ebitda_fy_proxy=ev_ebitda, fcf_yield_fy=fcy,
                   payout_ratio=payout, dividend_2025_usd=dps, dividend_growth_2025=dps/dps_previous-1 if dps_previous>0 else np.nan,
                   fcf_score=quality, balance_score=balance, shareholder_score=distribution, valuation_score=valuation,
                   score=sum(row[k] for k in ["purity","habit","moat","pricing"])+quality+balance+distribution+valuation)
        raw.append(row)
    card = pd.DataFrame(raw).set_index("ticker").join(coverage[["grade","median_60d_dollar_volume"]])
    minimum = yaml.safe_load(Path("config/settings.yaml").read_text())["minimum_60_session_median_dollar_volume"]
    card["eligible"] = (card.median_60d_dollar_volume>=minimum) & card.revenue.notna() & (card.fiscal_end >= "2024-12-01")
    holdings = {}
    for sector, group in card.groupby("sector",sort=False):
        baseline = group[group.baseline>0]
        selected = group[group.eligible].sort_values(["score","purity"],ascending=False).head(len(baseline))
        if len(selected) != len(baseline):
            raise ValueError(f"Insufficient eligible stocks in {sector}")
        keep = selected.index.intersection(baseline.index)
        for t in keep:
            holdings[t] = baseline.loc[t,"baseline"]
        removed = baseline.drop(keep).sort_values(["score","purity"],ascending=False)
        for new, old in zip(selected.index.difference(keep,sort=False), removed.index):
            holdings[new] = baseline.loc[old,"baseline"]
            card.loc[new,"replacement_for"] = old
    organic = pd.read_csv("config/organic_growth.csv").set_index("ticker")
    organic = organic.rename(columns={
        "period_end":"organic_period_end", "release_date":"organic_release_date",
        "growth":"organic_growth", "measure":"organic_definition", "source":"organic_source",
    })
    card = card.join(organic)
    card["selected"] = card.index.isin(holdings)
    card["target_weight"] = pd.Series(holdings)/100
    card.to_csv("reports/holdings_scorecard.csv")
    pd.DataFrame(lineage).to_csv("reports/fundamental_sources.csv",index=False)
    card[["sector","baseline"]].query("baseline > 0").assign(weight=lambda d:d.baseline/100).drop(columns="baseline").to_csv("config/weights_baseline.csv")
    card.loc[card.selected,["sector","target_weight","score"]].to_csv("data/metadata/selection.csv")
    return card
