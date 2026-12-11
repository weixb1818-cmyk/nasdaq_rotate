"""Independent dividend cash ledger and reconciliation to vendor adjustment factors."""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from pypdf import PdfReader

V2 = Path(__file__).resolve().parent
RAW = V2 / "raw"
OUT = V2 / "reports"
BNY_BUD = "https://www.adrbny.com/directory/dr-details/_jcr_content/root/drDetailsComponent.dividends.dividends.03524A108.html"
BNY_ABEV = "https://www.adrbny.com/bin/adr/export/exportDSF?cactnId=170000064465&exportFormat=pdf&statusCode=F"
BNY_ABEV_2025 = "https://www.adrbny.com/bin/adr/export/exportDSF?cactnId=170000070675&exportFormat=pdf&statusCode=F"
SCHWAB = "https://www.schwabassetmanagement.com/products/schd"
KO_ANNUAL = "https://investors.coca-colacompany.com/stock-info/year-end"
PM_DATES = "https://www.pmi.com/investor-relations/pm-stock-and-bond-information"
PM_ANN = "https://www.pmi.com/media-center/press-releases/press-details?newsId=30411"


def source(key):
    return json.loads((RAW / f"{key}.json").read_text())["url"]


def official_adr():
    rows = {}
    for line in "\n".join(p.extract_text(extraction_mode="layout") for p in PdfReader(RAW/"BTI.raw").pages).splitlines():
        if not re.match(r"^20\d\d-\d\d-\d\d\s", line):
            continue
        d = line.split()
        if len(d)!=13 or d[6]!="CASH":
            continue
        rows["BTI",d[4]] = dict(pay=d[5], gross=float(d[8]), net=float(d[12]),
                                 conversion=float(d[3]), local=float(d[2]), local_ccy="GBP",
                                 accuracy="depositary_final", src=source("BTI"))
    for x in json.loads((RAW/"jpm_div_0.raw").read_text())["data"]["items"]:
        f = x["underlying"]
        ratio = x["ratio"]
        if ratio!="1:1" or f["currency"]!="GBP":
            raise ValueError(f"Incorrect ratio: {x}")
        rows["IMBBY",x["recordDate"][:10]] = dict(
            pay=x["paymentDate"][:10],gross=x["ratePerDr"],net=x["finalDivRatePerDr"],
            conversion=f["finalExchangeRate"],local=f["currencyPerDr"],local_ccy=f["currency"],
            fee=x.get("dividendFee"), accuracy="depositary_final" if x["status"]=="Final" else "depositary_preliminary",
            src="https://api.markitdigital.com/jpmadr-public/v1/cms/document?cmsId="+x["notices"]["pdf"],
            local_exchange_date=str(f.get("exchangeDate") or "")[:10], announcement=x["announcementDate"][:10])
    # BNY historical dividend ledger (record date, US payment date, net USD per ADS).
    for record,pay,amount in [
        ("2022-05-04","2022-06-02",.3957),("2023-05-04","2023-06-14",.6174),
        ("2024-05-06","2024-06-07",.6602),("2025-05-07","2025-06-06",.8461),
        ("2025-11-19","2025-12-17",.1296),("2026-05-08","2026-06-05",.8811),
        ("2026-11-20","2026-12-16",.3344),
    ]:
        rows["BUD",record] = dict(pay=pay,net=amount,accuracy="depositary_net_rounded"
                                 if record!="2026-11-20" else "depositary_preliminary",src=BNY_BUD)
    rows["ABEV","2023-12-26"] = dict(pay="2024-01-05",gross=.150969,net=.128323,
                                   conversion=1/4.83675,local=.7302,local_ccy="BRL",accuracy="depositary_final",src=BNY_ABEV)
    rows["BTI","2021-12-24"].update(
        ex="2021-12-22",
        src="https://depositaryreceipts.citi.com/adr/guides/viewDocument.aspx?annid=2&divid=035&secid=BATO&type=P"
            " | https://tradersunion.com/stocks/dividends/bti-usd/")
    rows["ABEV","2025-12-22"] = dict(pay="2026-01-09",gross=.083252,net=.083252,
                                   conversion=1/5.5398,local=.4612,local_ccy="BRL",accuracy="depositary_partial",
                                   src=BNY_ABEV_2025)
    return rows


def settlement_ex_date(record, sessions):
    """Ordinary cash dividend convention; flag inference, never claim official ex-date."""
    date = pd.Timestamp(record)
    i = sessions.searchsorted(date,side="right")-1
    if date < pd.Timestamp("2024-05-28") and date in sessions:
        i -= 1
    return sessions[i] if i>=0 else None


def evaluate(frames):
    evidence = official_adr()
    adr = pd.read_csv("config/security_identity.csv").set_index("ticker")
    records, stock, splits = [], [], []
    recon, revised = {}, {}
    for t,x in frames.items():
        f = Path(f"data/raw/sa/{t}_div.json")
        vendor = {}
        if f.exists():
            for entry in (json.loads(f.read_text()).get("data") or {}).get("history",[]):
                date = pd.Timestamp(entry["dt"])
                if x.index[0]<date<=x.index[-1]:
                    vendor.setdefault(date,[]).append(entry)
        prior = x.Close.shift(1)
        split_factor = x["Stock Splits"].fillna(1).iloc[::-1].cumprod().iloc[::-1].shift(-1,fill_value=1)
        # Recover as-traded units from the split-normalized vendor closes and then
        # convert the preceding share value into today's share units.
        traded = x.Close * split_factor
        prev_in_today_units = traded.shift()/x["Stock Splits"].fillna(1)
        px = traded/prev_in_today_units
        if not np.allclose(px.iloc[1:],(x.Close/prior).iloc[1:]):
            raise AssertionError(t)
        adj = x["Adjusted Close"] / x["Adjusted Close"].shift()
        implied = prior*(1-px/adj)
        implied_days = set(implied[(implied/prior).abs()>=.00005].index)
        vendor_cash = pd.Series(0.,index=x.index)
        audited_cash = vendor_cash.copy()
        pending = {}
        for (symbol,record),e in evidence.items():
            if symbol!=t:
                continue
            matching = [d for d,events in vendor.items() if any(r.get("record")==record for r in events)]
            d = (pd.Timestamp(e["ex"]) if "ex" in e else
                 matching[0] if len(matching)==1 else settlement_ex_date(record,x.index))
            if d is not None and x.index[0]<d<=x.index[-1] and record<=x.index[-1].date().isoformat():
                pending[d] = (record,e,len(matching)==1)
        for date in sorted(set(vendor)|implied_days|set(pending)):
            es = vendor.get(date,[])
            dividends = [float(e["amt"].replace("$","").replace(",","")) for e in es]
            amount = sum(dividends) if dividends else np.nan
            vd_pay = "|".join(sorted({e.get("pay","") for e in es}))
            if date in x.index:
                vendor_cash.loc[date] = 0. if np.isnan(amount) else amount
            record,ref,is_same_record = pending.get(date,("",{},False))
            net = ref.get("net",np.nan)
            gross = ref.get("gross",np.nan)
            fx = ref.get("conversion",1.0 if t not in adr.index else np.nan)
            fx_check = (gross-ref.get("local",np.nan)*fx) if np.isfinite(gross) else np.nan
            pay = ref.get("pay") or vd_pay
            is_final = ref.get("accuracy") in {"depositary_final","depositary_net_rounded"}
            use = is_final and date in x.index
            status = "unverified_vendor_only" if es else "unverified_adjustment_only"
            notes = ["复权反推金额仅用于核对"]
            link = ref.get("src","")
            if ref:
                if "ex" in ref:
                    notes.append("美国除息日期由第二行情源核对；托管行另列本地除息日")
                elif not is_same_record:
                    notes.append("美国除息日按登记日和结算惯例推定")
                else:
                    notes.append("托管行登记日对应数据商除息日")
                if fx_check==fx_check and abs(fx_check)>.0001:
                    notes.append("托管行本币和汇率与税前USD乘积有差异")
                status = ref["accuracy"]
                if is_final:
                    status += "_match" if np.isfinite(amount) and abs(amount-net)<=.0001 and vd_pay==pay else "_vendor_diff"
                if status=="depositary_partial":
                    notes.append("同一登记日多期支付，仅核实一笔，不能替代全部")
                elif not is_final:
                    notes.append("原样本终点时最终支付金额待确定")
            if t=="PM" and date==pd.Timestamp("2026-10-02"):
                link = PM_ANN
                status = "issuer_ex_pay_amount_match" if amount==1.60 and vd_pay=="2026-10-26" else "issuer_vendor_diff"
                gross=net=1.60
                use=True
            elif t=="PM" and date in pd.to_datetime(["2026-03-19","2026-06-25"]):
                link=PM_DATES+" | "+("https://www.sec.gov/Archives/edgar/data/1413329/000162828026042357/june2026dividend.htm" if date.month==6 else "https://www.sec.gov/Archives/edgar/data/1413329/000162828026049493/pm-20260630.htm")
                expected = {pd.Timestamp("2026-03-19"):"2026-04-13",pd.Timestamp("2026-06-25"):"2026-07-20"}
                status="issuer_schedule_and_prior_rate_match" if amount==1.47 and vd_pay==expected[date] else "issuer_vendor_diff"
                gross=net=1.47
                use=True
            elif t=="SCHD" and date==pd.Timestamp("2026-12-09"):
                link=SCHWAB
                gross=net=.2798
                pay="2026-12-14"
                status="issuer_ex_pay_amount_match" if abs(amount-net)<1e-6 and vd_pay==pay else "issuer_vendor_diff"
                use=True
                notes.append("发行人分配已确认，V1终点复权因子未体现")
            elif t=="KO" and es:
                link=KO_ANNUAL
                status="issuer_annual_total_check_only"
                notes.append("发行人年度总额核对，逐笔日期和支付日未独立核实")
            if date in x.index:
                audited_cash.loc[date] = net if use else vendor_cash.loc[date]
            if not es and not use:
                notes.append("现金重建对此事件未加入金额，差异不代表无分红")
            rebuilt = (x.Close.get(date,np.nan)+vendor_cash.get(date,np.nan))/prior.get(date,np.nan)-1
            records.append({
                "Ticker":t, "Ex-Date":date.date(), "Payment-Date":pay, "Vendor-Payment-Date":vd_pay,
                "Dividend-Per-Share":amount,"Currency":"USD","ADR-Ratio":adr.at[t,"ordinary_shares_per_receipt"] if t in adr.index else np.nan,
                "FX-Rate":fx,"FX-Convention":"USD per local currency unit","Local-Currency":ref.get("local_ccy"),
                "Local-Dividend-Per-Share":ref.get("local"),"FX-Date":ref.get("local_exchange_date"),
                "Official-Record-Date":record,"Official-Announcement-Date":ref.get("announcement"),"Vendor-Record-Date":"|".join(sorted({e.get("record","") for e in es})),"Official-Gross-USD":gross,"Official-Net-USD":net,
                "Official-Fee-USD":ref.get("fee"),"Official-FX-Calculation-Diff":fx_check,
                "Basis-Cash-Used-In-Verified-Overlay":audited_cash.get(date,np.nan),
                "Adjusted-Close-Change":adj.get(date,np.nan)-1,"Implied-Dividend":implied.get(date,np.nan),
                "Reconstructed-Total-Return":rebuilt,"Return-Difference-Bps":1e4*(rebuilt+1-adj.get(date,np.nan)),
                "Source":(str(f) if f.exists() else "")+(" | "+link if link else ""),
                "Validation-Status":status,"Notes":" / ".join(notes),
            })
        def rebuild(cash):
            # Cash is per split-normalized share, so restore to as-traded share units.
            return ((traded+cash*split_factor)/prev_in_today_units).fillna(1).cumprod()
        recon[t] = rebuild(vendor_cash)
        revised[t] = rebuild(audited_cash)
        norm_adj=x["Adjusted Close"]/x["Adjusted Close"].iloc[0]
        stock.append(dict(ticker=t,price_return=x.Close.iloc[-1]/x.Close.iloc[0]-1,
                          vendor_adj_total_return=norm_adj.iloc[-1]-1,
                          cash_only_total_return=recon[t].iloc[-1]-1,
                          official_overlay_total_return=revised[t].iloc[-1]-1,
                          cash_only_difference=recon[t].iloc[-1]-norm_adj.iloc[-1],
                          official_overlay_difference=revised[t].iloc[-1]-norm_adj.iloc[-1],
                          vendor_cash_sum_usd=vendor_cash.sum(),official_overlay_cash_sum_usd=audited_cash.sum()))
        for d in x.index[x["Stock Splits"].notna()]:
            splits.append(dict(ticker=t,date=d.date(),ratio=x.loc[d,"Stock Splits"],
                               price_factor_normalized=px.loc[d],adjusted_total_factor=adj.loc[d],
                               recovered_as_traded_close=traded.loc[d],prior_recovered_as_traded_close=traded.shift().loc[d]))
    audit = pd.DataFrame(records)
    audit.to_csv(OUT/"dividend_audit.csv",index=False)
    ko_html = (RAW/"KO_annual.raw").read_text()
    ko_yearly = {}
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>",ko_html,re.S):
        parts = re.findall(r"<td[^>]*>(.*?)</td>",row,re.S)
        cells = [re.sub(r"<[^>]+>","",x).strip() for x in parts]
        if len(cells)==3 and re.fullmatch(r"20\d{2}",cells[0]) and cells[2].startswith("$"):
            ko_yearly[int(cells[0])] = float(cells[2][1:])
    assert all(y in ko_yearly for y in range(2022,2026))
    ko = audit[audit.Ticker.eq("KO")].copy()
    ko["year"] = pd.to_datetime(ko["Ex-Date"]).dt.year
    ko_checks = []
    for year,cash_total in ko.groupby("year")["Dividend-Per-Share"].sum().items():
        base_total = ko_yearly.get(year,np.nan)
        ko_checks.append(dict(ticker="KO",year=year,vendor_cash_total=cash_total,issuer_annual_total=base_total,
                              difference=cash_total-base_total,source=KO_ANNUAL,
                              status="market_window_partial" if year==2026 else
                              "annual_only_match" if abs(cash_total-base_total)<1e-6 else "annual_only_diff"))
    pd.DataFrame(ko_checks).to_csv(OUT/"issuer_annual_dividend_crosscheck.csv",index=False)
    pd.DataFrame(splits).to_csv(OUT/"split_audit.csv",index=False)
    s = pd.DataFrame(stock)
    s["dividend_contribution"] = s.vendor_adj_total_return-s.price_return
    s.to_csv(OUT/"stock_dividend_reconciliation.csv",index=False)
    return audit,s,pd.DataFrame(recon),pd.DataFrame(revised)
