"""Replay the bounded P1-B identity checks from captured evidence."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports"
REVIEW = REPORTS / "P1B_REVIEW_EVIDENCE"
EVIDENCE = REPORTS / "P1B_EXECUTION_EVIDENCE"
CUTOFF = datetime.fromisoformat("2026-12-11T14:47:19+00:00")
SEC = "https://www.sec.gov/Archives/edgar/data"
URLS = {
    "U01": "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt",
    "U02": "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt",
}
RATIOS = {"ABEV": "1", "BUD": "1", "BTI": "1", "DEO": "4", "IMBBY": "1", "JAPAY": "0.5"}
SPECIAL = {
    "MO": ("ORDINARY", f"{SEC}/764180/000076418026000017/mo-20251231.htm"),
    "BTI": ("EXCHANGE_ADS", f"{SEC}/1303523/000130352326000017/ex234_descriptionofsecur.htm"),
    "BUD": ("EXCHANGE_ADS", "https://www.ab-inbev.com/investors/share-information/adr-program-for-us-investors"),
    "ABEV": ("EXCHANGE_ADS", f"{SEC}/1565025/000129281426000640/abevform20f_2025.htm"),
    "DEO": ("EXCHANGE_ADS", "https://www.diageo.com/en/investors/shareholder-centre/adr-shares/adr-shares-faqs"),
    "IMBBY": ("OTC_ADR", "https://www.imperialbrandsplc.com/investor-hub/shareholder-centre/managing-your-shares"),
    "JAPAY": ("OTC_ADR", "https://www.adrbny.com/directory/dr-details.471105205.html"),
    "FLUT": ("ORDINARY", "https://flutter.com/investors/shareholder-information/london-stock-exchange-listing/"),
    "BF.B": ("CLASS_COMMON", "https://investors.brown-forman.com/investors/stock-information/stock-quote/default.aspx"),
    "BF.A": ("CLASS_COMMON", "https://investors.brown-forman.com/investors/stock-information/stock-quote/default.aspx"),
}
ALIASES = {"BF.A": "BF-A", "BF.B": "BF-B"}


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_directory():
    records = {}
    counts = {}
    archive_log = {item["id"]: item for item in json.loads((REVIEW / "network_checks.json").read_text())}
    for origin, key in (("U01", "Symbol"), ("U02", "ACT Symbol")):
        payload = (REVIEW / (origin + ".raw")).read_bytes()
        assert hashlib.sha256(payload).hexdigest() == archive_log[origin]["sha256"]
        header, *lines, footer = payload.decode().splitlines()
        assert footer.split("|", 1)[0] == "File Creation Time: 1211202609:31"
        counts[origin] = Counter(rows=len(lines))
        for index, (row, raw) in enumerate(zip(csv.DictReader([header, *lines], delimiter="|"), lines, strict=True), 2):
            symbol = row[key]
            assert symbol and symbol not in records
            counts[origin].update(etf=row["ETF"] == "Y", test_issue=row["Test Issue"] == "Y")
            records[symbol] = (origin, index, raw, row)
    assert len(records) == 13330
    return records, counts


def submissions():
    registry = {}
    for row in read_csv(EVIDENCE / "sec_submissions_requests.csv"):
        if row["result"] != "VERIFIED_PAYLOAD":
            continue
        payload = gzip.decompress((EVIDENCE / row["archive"]).read_bytes())
        assert hashlib.sha256(payload).hexdigest() == row["sha256"]
        data = json.loads(payload)
        assert str(data["cik"]).zfill(10) == row["cik"]
        registry[row["cik"]] = (data, row)
    return registry


def filing_rows(data):
    forms = data["filings"]["recent"]
    fields = ("accessionNumber", "form", "reportDate", "filingDate", "acceptanceDateTime", "primaryDocument")
    filings = [dict(zip(fields, values, strict=True)) for values in zip(*(forms[name] for name in fields), strict=True)]
    return [row for row in filings
            if row["form"] in {"10-K", "20-F", "40-F", "10-Q"}
            and row["acceptanceDateTime"]
            and datetime.fromisoformat(row["acceptanceDateTime"]) <= CUTOFF]


def kind_of(name):
    lowered = name.lower()
    if "closed-end fund" in lowered or "registered investment company" in lowered:
        return "FUND"
    if "depositary shares" in lowered or " adr" in lowered:
        return "EXCHANGE_ADS"
    if "class " in lowered and "common stock" in lowered:
        return "CLASS_COMMON"
    if "ordinary shares" in lowered or "common stock" in lowered:
        return "ORDINARY"
    return "UNKNOWN"


def build(output):
    registry = submissions()
    directories, counts = read_directory()
    seeds = read_csv(REPORTS / "P1B_CANDIDATE_UNIVERSE.csv")
    locators = {row["seed_symbol"]: row for row in read_csv(EVIDENCE / "cik_locator_seeds.csv")}
    legacy = {row["ticker"] for row in read_csv(REVIEW / "legacy-universe.csv")}
    assert {row["seed_symbol"] for row in seeds if row["sample_group"] == "LEGACY_REVIEW_SEED"} == legacy
    assert len(seeds) == len(locators) == 34
    identity = []
    groups = defaultdict(list)
    for seed in seeds:
        symbol = seed["observed_symbol"]
        original = seed["seed_symbol"]
        present = directories.get(symbol)
        locator = locators[original]["cik_locator"]
        data, log = registry.get(locator, ({}, {}))
        flag_etf = flag_test = "NA"
        outside = not present
        if present:
            origin, line, raw, fields = present
            assert raw == seed["directory_line"]
            venue = "Nasdaq" if origin == "U01" else {"N": "NYSE", "P": "NYSE Arca"}.get(fields["Exchange"], "UNKNOWN")
            name = fields["Security Name"]
            flag_etf, flag_test = fields["ETF"], fields["Test Issue"]
            kind = "ETF" if flag_etf == "Y" else kind_of(name)
            source = URLS[origin]
        elif original in {"IMBBY", "JAPAY"}:
            assert seed["directory_line"] == "NO_MATCH_IN_U01_AND_U02"
            origin, line, raw, name = "U01 + U02", "NA", "NO_MATCH_IN_U01_AND_U02", "UNKNOWN"
            kind, venue, source = "OTC_ADR", seed["venue"], seed["secondary_source"]
        else:
            origin, line, raw, name = "U01 + U02", "NA", "NO_MATCH", "UNKNOWN"
            kind = venue = "UNKNOWN"
            source = " ".join(URLS.values())
        kind, supplement = SPECIAL.get(symbol, (kind, "NA"))
        alias = ALIASES.get(symbol, symbol)
        mapped_venue = dict(zip(data.get("tickers", []), data.get("exchanges", []))).get(alias)
        cik = locator if mapped_venue == venue and not outside else "UNKNOWN"
        if flag_test == "Y" or kind in {"ETF", "FUND"}:
            status = "NON_OPERATING_CONTROL"
        elif outside:
            status = "OTC_REFERENCE" if kind == "OTC_ADR" else "IDENTITY_UNKNOWN"
        elif cik == "UNKNOWN" or kind == "UNKNOWN":
            status = "IDENTITY_UNKNOWN"
        else:
            status = "EXCHANGE_VERIFIED"
        entity = f"CIK:{cik}" if cik != "UNKNOWN" else f"REFERENCE:{symbol}"
        row = dict(seed_symbol=original, security_symbol=symbol, issuer_key=entity,
                   issuer_name=data.get("name", seed["issuer"]), venue=venue, security_type=kind,
                   original_security_name=name, cik=cik, sec_ticker_alias=alias if cik != "UNKNOWN" else "UNKNOWN",
                   ordinary_per_receipt=RATIOS.get(symbol, "NA"), identity_status=status,
                   universe_role=seed["sample_group"], observation_utc=CUTOFF.isoformat(), raw_directory=origin,
                   raw_line=line, raw_directory_record=raw, etf_flag=flag_etf, test_flag=flag_test,
                   directory_or_otc_source=source, identity_supplement=supplement, cik_source=log.get("url", "UNKNOWN"),
                   sec_retrieved_utc=log.get("retrieved_utc", "UNKNOWN"), historical_eligibility="UNKNOWN")
        identity.append(row)
        groups[entity].append(row)
    mapping = []
    universe = []
    identity_lookup = {row["seed_symbol"]: row for row in identity}
    assert sum(row["identity_status"]=="EXCHANGE_VERIFIED" for row in identity) == 31
    for entity, members in groups.items():
        representative = next(row for row in members if row["universe_role"]!="SECURITY_CONTROL") if any(
            row["universe_role"]!="SECURITY_CONTROL" for row in members
        ) else members[0]
        symbol = representative["security_symbol"]
        original = representative["seed_symbol"]
        cik = representative["cik"]
        status = representative["identity_status"]
        filed = {}
        if cik != "UNKNOWN":
            candidates = filing_rows(registry[cik][0])
            annual = [row for row in candidates if row["form"] in {"10-K","20-F","40-F"}]
            if annual:
                filed = max(annual, key=lambda row: (row["reportDate"], row["acceptanceDateTime"]))
        document = f'{SEC}/{int(cik)}/{filed["accessionNumber"].replace("-","")}/{filed["primaryDocument"]}' if filed else "UNKNOWN"
        mapping.append(dict(issuer_key=entity, issuer_name=representative["issuer_name"],
                            cik=cik, analysis_symbol=symbol, linked_symbols=" ".join(row["security_symbol"] for row in members),
                            member_count=len(members), identity_status=status, cik_source=representative["cik_source"],
                            sec_reported_symbol_venues=" ".join(f"{t}:{v}" for t,v in zip(
                                registry[cik][0]["tickers"], registry[cik][0]["exchanges"], strict=True
                            )) if cik != "UNKNOWN" else "UNKNOWN",
                            latest_annual_form=filed.get("form","UNKNOWN"), annual_report_end=filed.get("reportDate","UNKNOWN"),
                            annual_accession=filed.get("accessionNumber","UNKNOWN"), annual_filed=filed.get("filingDate","UNKNOWN"),
                            annual_accepted_utc=filed.get("acceptanceDateTime","UNKNOWN"), filing_locator=document,
                            listing_observation_utc=CUTOFF.isoformat()))
        if representative["universe_role"] != "SECURITY_CONTROL":
            universe.append(dict(issuer_key=entity, issuer_name=representative["issuer_name"], cik=cik,
                                 analysis_symbol=symbol, legacy_seed=original if original in legacy else "NA",
                                 discovery_group=representative["universe_role"],
                                 investigation_entry=next(seed["discovery_tag"] for seed in seeds if seed["seed_symbol"]==original),
                                 venue=representative["venue"], identity_status=status,
                                 scope="OTC_REFERENCE_ONLY" if status=="OTC_REFERENCE" else
                                       "CURRENT_EXCHANGE_RESEARCH" if status=="EXCHANGE_VERIFIED" else "PAUSED",
                                 filing_locator=document, listing_observation_utc=CUTOFF.isoformat()))
    assert len(identity_lookup)==34 and len(mapping)==33 and len(universe)==32
    write_csv(output/"P1B_SECURITY_IDENTITY_CHECK.csv",identity)
    write_csv(output/"P1B_ISSUER_MAPPING.csv",mapping)
    write_csv(output/"P1B_DISCOVERY_UNIVERSE.csv",universe)
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=REPORTS)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    print(build(args.output_dir))
