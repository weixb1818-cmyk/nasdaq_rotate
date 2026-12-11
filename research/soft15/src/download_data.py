"""Download reusable source snapshots with hashes and retry for transient errors."""
import concurrent.futures as cf
import hashlib
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
import time

import pandas as pd
import requests

RAW = Path("data/raw")
NASDAQ = "https://api.nasdaq.com/api/quote/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"


def fetch(name, url):
    path = RAW / name
    if path.is_file():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": UA, "Referer": "https://www.nasdaq.com/"}
    if ".sec.gov/" in url:
        headers = {"User-Agent": os.getenv("SOFT15_SEC_USER_AGENT", "SOFT15 independent financial research contact research@example.com")}
    for attempt in range(3):
        try:
            response = requests.get(url, headers=headers, timeout=22)
            response.raise_for_status()
            temp = path.with_suffix(".partial")
            temp.write_bytes(response.content)
            path.with_suffix(path.suffix + ".meta").write_text(json.dumps({
                "url": response.url, "download_utc": datetime.now(timezone.utc).isoformat(),
                "sha256": hashlib.sha256(response.content).hexdigest(), "bytes": len(response.content),
            }))
            temp.replace(path)
            return path
        except requests.RequestException as exc:
            logging.warning("%s attempt %s: %s", name, attempt + 1, exc)
            if getattr(exc.response, "status_code", None) in (400, 403, 404, 429):
                break
            time.sleep(2 ** attempt)
    return None


def tasks(items, workers=4):
    with cf.ThreadPoolExecutor(max_workers=workers) as executor:
        list(executor.map(lambda args: fetch(*args), items))


def download():
    logging.basicConfig(filename="logs/download.log", level=logging.INFO, format="%(asctime)s %(message)s")
    names = list(pd.read_csv("config/universe.csv").ticker) + ["SPY", "XLP", "SCHD"]
    tickers = fetch("sec/tickers.json", "https://www.sec.gov/files/company_tickers.json")
    lookup = {} if not tickers else {x["ticker"]: x["cik_str"] for x in json.loads(tickers.read_text()).values()}
    for ticker, cik in {"BTI": 1303523, "DEO": 835403, "BUD": 1668717, "ABEV": 1565025}.items():
        lookup.setdefault(ticker, cik)
    with cf.ThreadPoolExecutor(max_workers=3) as stages:
        equities = stages.submit(tasks, [
            (f"nasdaq/{t}.json", f"{NASDAQ}{'BF/B' if t == 'BF-B' else t}/historical?assetclass={'etf' if t in ['SPY','XLP','SCHD'] else 'stocks'}&fromdate=1990-01-01&todate=2026-12-10&limit=10000")
            for t in names
        ])
        fundamentals = stages.submit(tasks, [
            (f"sec/{t}.json", f"https://data.sec.gov/api/xbrl/companyfacts/CIK{lookup[t]:010d}.json")
            for t in names[:-3] if t in lookup
        ], 3)
        supplemental = stages.submit(tasks, [
            *[(f"digrin/{t}_div.html", f"https://www.digrin.com/stocks/detail/{t}/") for t in names],
            ("fred/DGS3MO.csv", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS3MO&cosd=1990-01-01"),
            *[(f"stockanalysis/{t}.html", f"https://stockanalysis.com/quote/otc/{t}/history/?p=10y") for t in ["IMBBY","JAPAY"]],
        ], 4)
        for stage in [equities, fundamentals, supplemental]:
            stage.result()


if __name__ == "__main__":
    download()


def adjusted_sources():
    logging.basicConfig(filename="logs/download.log", level=logging.INFO, format="%(asctime)s %(message)s")
    jobs = []
    for t in list(pd.read_csv("config/universe.csv").ticker) + ["SPY", "XLP", "SCHD"]:
        symbol = ("a/OTC-" + t if t in ["IMBBY", "JAPAY"] else
                  "e/" + t if t in ["SPY", "XLP", "SCHD"] else "s/" + t.replace("-", "."))
        for name, endpoint in [("price", "history?range=5Y"), ("div", "dividend"), ("split", "splits")]:
            jobs.append((f"sa/{t}_{name}.json", f"https://api.stockanalysis.com/api/symbol/{symbol}/{endpoint}"))
    tasks(jobs, 5)


def research_sources():
    names = pd.read_csv("config/universe.csv").ticker
    jobs = []
    for ticker in names:
        path = f"quote/otc/{ticker}" if ticker in ["IMBBY", "JAPAY"] else f"stocks/{ticker.lower()}"
        jobs.append((f"overview/{ticker}.html", f"https://stockanalysis.com/{path}/"))
    jobs.extend([
        ("fx/ecb.json", "https://api.frankfurter.dev/v1/2026-12-09?base=USD&symbols=GBP,JPY,EUR,BRL"),
        ("official/FLUT_10k.html", "https://www.sec.gov/Archives/edgar/data/1635327/000163532726000005/flut-20251231.htm"),
        ("official/DKNG_10k.html", "https://www.sec.gov/Archives/edgar/data/1883685/000188368526000013/dkng-20251231.htm"),
        ("official/DEO_20f.html", "https://www.sec.gov/Archives/edgar/data/835403/000162828026057529/deo-20260630.htm"),
        ("official/PENN_10k.html", "https://www.sec.gov/Archives/edgar/data/921738/000092173826000008/penn-20251231.htm"),
        ("official/CHDN_10k.html", "https://www.sec.gov/Archives/edgar/data/20212/000002021226000025/chdn-20251231.htm"),
        ("official/JAPAY.pdf", "https://www.jt.com/investors/results/forecast/pdf/2025/Full_Year/20260323_04.pdf"),
        ("official/IMBBY.html", "https://www.imperialbrandsplc.com/investor-hub/full-year-results-2026"),
        ("official/KDP_Q3.html", "https://www.keurigdrpepper.com/keurig-dr-pepper-reports-q3-results-and-reaffirms-guidance-for-2026/"),
    ])
    tasks(jobs, 5)
