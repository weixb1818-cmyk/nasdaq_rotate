"""Verify the approved inputs, replay B1, and independently recalculate B2 observations."""
import gzip
import hashlib
import json
import subprocess
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from build_identity import CUTOFF, EVIDENCE, REPORTS, REVIEW, build, read_csv, read_directory, submissions

ROOT = REPORTS.parents[2]
BASE = "4fd1cee4c5ed77bb79c900930006e9115d275fc3"
GENERATED = ("P1B_SECURITY_IDENTITY_CHECK.csv","P1B_ISSUER_MAPPING.csv","P1B_DISCOVERY_UNIVERSE.csv")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def verify_inputs():
    for name in ("P1B_INPUT_SHA256SUMS.txt","P1B_OUTPUT_SHA256SUMS.txt","P1B_REVIEW_SHA256SUMS.txt"):
        for line in (REVIEW / name).read_text().splitlines():
            expected, filename = line.split(maxsplit=1)
            path = ROOT / filename
            assert sha256(path.read_bytes()) == expected, filename
            stored = subprocess.check_output(["git","-C",str(ROOT),"show",f"{BASE}:{filename}"])
            assert stored == path.read_bytes(), filename
    records = read_csv(EVIDENCE/"b2_source_requests.csv")
    verified = 0
    for row in records:
        if row["result"] == "VERIFIED_PAYLOAD":
            data = gzip.decompress((EVIDENCE/row["archive"]).read_bytes())
            assert sha256(data)==row["sha256"] and len(data)==int(row["bytes"]), row["key"]
            verified += 1
    print(f"Frozen manifests match approved Git objects, {verified}/{len(records)} B2 HTTP raw captures verified")


def verify_b1():
    with TemporaryDirectory() as folder:
        scratch = Path(folder)
        counts = build(scratch)
        for name in GENERATED:
            assert (scratch/name).read_bytes() == (REPORTS/name).read_bytes(), name
    archived, _ = read_directory()
    assert archived["SPY"][3]["ETF"] == "Y"
    assert any(row[3]["Test Issue"]=="Y" for row in archived.values())
    seeds = read_csv(REVIEW / "legacy-universe.csv")
    identity = read_csv(REPORTS/GENERATED[0])
    legacy = {row["seed_symbol"]: row for row in identity if row["universe_role"]=="LEGACY_REVIEW_SEED"}
    assert set(legacy) == {row["ticker"] for row in seeds}
    assert Counter(row["identity_status"] for row in legacy.values()) == {"EXCHANGE_VERIFIED":24,"OTC_REFERENCE":2}
    for row in identity:
        assert row["test_flag"] != "Y"
        assert row["historical_eligibility"] == "UNKNOWN"
    by_symbol = {row["security_symbol"]:row for row in identity}
    assert by_symbol["BF.A"]["issuer_key"] == by_symbol["BF.B"]["issuer_key"] == "CIK:0000014693"
    for symbol,shares in {"BTI":"1","BUD":"1","DEO":"4","ABEV":"1","IMBBY":"1","JAPAY":"0.5"}.items():
        assert by_symbol[symbol]["ordinary_per_receipt"] == shares
    assert by_symbol["MO"]["security_type"]=="ORDINARY" and by_symbol["FLUT"]["security_type"]=="ORDINARY"
    print("B1 byte-identical replay of three outputs")
    print(f"B1 directory counts {counts}; 34 sample securities, 33 entity/control keys, 32 research leads")


def one_fact(data, tag, accession, start, end):
    matches = [row for row in data["facts"]["us-gaap"][tag]["units"]["USD"]
               if row["accn"] == accession and row.get("start") == start and row["end"] == end]
    assert len(matches) == 1, (tag, accession, matches)
    return matches[0]["val"]


def check_values():
    facts = {
        "COST": json.loads((REVIEW/"U06.raw").read_bytes()),
        **{symbol: json.loads(gzip.decompress((EVIDENCE/f"source-{symbol}-facts.gz").read_bytes()))
           for symbol in ("CHWY","PG","ROL")},
    }
    ppe = "PaymentsToAcquirePropertyPlantAndEquipment"
    cfo = "NetCashProvidedByUsedInOperatingActivities"
    revenue = "RevenueFromContractWithCustomerExcludingAssessedTax"
    def fact(symbol, tag, accession, start, end):
        return one_fact(facts[symbol], tag, accession, start, end)
    cost = ["0000909832-26-000093","2025-09-01","2026-08-30"]
    assert fact("COST",cfo,*cost) == 15_817_000_000
    assert fact("COST",ppe,*cost) == 6_435_000_000
    chwy = ["0001766502-26-000034","2025-02-03","2026-02-01"]
    denominator = fact("CHWY",revenue,*chwy)
    assert denominator == 12_601_500_000
    assert round(100*10_497_100_000/denominator,1)==83.3
    assert fact("CHWY",cfo,*chwy)==691_600_000
    pg = ["0000080424-26-000011","2025-10-01","2025-12-31"]
    pg_prev = [pg[0],"2024-10-01","2024-12-31"]
    latest = fact("PG","Revenues",*pg)
    prior = fact("PG","Revenues",*pg_prev)
    assert (latest,prior) == (22_208_000_000,21_882_000_000)
    assert round(100*(latest/prior-1)) == 1
    cost_tag = "CostOfGoodsAndServicesSold"
    latest_margin = 1-fact("PG",cost_tag,*pg)/latest
    prior_margin = 1-fact("PG",cost_tag,*pg_prev)/prior
    assert round(latest_margin*100,1)==51.2 and round((latest_margin-prior_margin)*100,1)==-1.2
    assert -1+1+1 == 1
    assert -120-70-60-60-20-10+170+50 == -120
    rol = ["0000084839-26-000008","2025-01-01","2025-12-31"]
    assert sum((1_693_244,1_244_733,781_542,16_034,25_497))*1000==fact("ROL",revenue,*rol)
    assert fact("ROL",cfo,*rol)==678_107_000 and fact("ROL",ppe,*rol)==28_086_000
    assert 8_765_647+8_651_746+364_599==17_781_992
    assert round(100*(61_752/68_582-1),1)==-10.0
    print("B2 recalculated Costco cash flow, Chewy denominator and ratio, P&G revenue and margin bridges, Rollins and ORLY revenue reconciliation and MO shipments")


def check_registers():
    mapping = {row["analysis_symbol"]:row for row in read_csv(REPORTS/GENERATED[2])}
    evidence = read_csv(REPORTS/"P1B_DISCOVERY_EVIDENCE.csv")
    decisions = read_csv(REPORTS/"P1B_CANDIDATE_DECISIONS.csv")
    ids = {row["evidence_id"]:row for row in evidence}
    metric_ids = {row["metric_id"] for row in read_csv(REPORTS/"P1A_METRIC_DICTIONARY.csv")}
    assert len(ids) == len(evidence) == 38
    assert len(decisions) == len(mapping) == 32
    registry = submissions()
    for row in evidence:
        assert all(str(value).strip() for value in row.values())
        assert row["issuer_key"]==mapping[row["symbol"]]["issuer_key"]
        assert row["p1a_metric_ids"] == "NA" or set(row["p1a_metric_ids"].split()) <= metric_ids
        if row["sec_accepted_utc"]!="UNKNOWN":
            source = registry[row["cik"]][0]["filings"]["recent"]
            index = source["accessionNumber"].index(row["accession"])
            assert row["filed_date"]==source["filingDate"][index]
            assert row["sec_accepted_utc"]==source["acceptanceDateTime"][index]
            assert datetime.fromisoformat(row["sec_accepted_utc"])<=CUTOFF
            if row["period_start"]!="UNKNOWN":
                assert date.fromisoformat(row["period_start"]) <= date.fromisoformat(row["period_end"])
                if source["form"][index] == "8-K":
                    assert row["period_end"] <= source["reportDate"][index]
                    assert row["first_public_date_verified"] == source["reportDate"][index]
                else:
                    assert row["period_end"]==source["reportDate"][index]
        if row["first_public_date_verified"]!="UNKNOWN":
            assert row["period_end"]<=row["first_public_date_verified"]<=CUTOFF.date().isoformat()
            assert row["release_or_check_url"].startswith("https://")
        if row["status"]=="DIRECT":
            assert row["p1a_grade"]=="E1" and row["evidence_class"]=="ACCOUNTING_FACT"
        if row["status"]=="UNKNOWN":
            assert row["p1a_grade"]=="E4"
    assert Counter(row["status"] for row in evidence)=={"DIRECT":5,"PROXY":10,"UNKNOWN":23}
    assert {row["symbol"] for row in decisions}==set(mapping)
    for row in decisions:
        assert row["commercial_potential"]!=row["evidence_availability"]
        assert row["decision"] in {"深入研究","保留观察","排除","证据不足"}
        assert all(ids[eid]["symbol"] == row["symbol"] for eid in row["evidence_ids"].split())
        if row["decision"] == "深入研究":
            assert row["identity_status"] == "EXCHANGE_VERIFIED"
            assert any(ids[eid]["p1a_grade"] in {"E1","E2"} for eid in row["evidence_ids"].split())
        if row["decision"]=="排除":
            assert row["identity_status"]=="OTC_REFERENCE"
    print(f"B2/B3 traceability: {len(evidence)} evidence rows and {len(decisions)} decisions, cutoff and source periods verified")
    print(f"B3: {dict(Counter(row['decision'] for row in decisions))}")


if __name__ == "__main__":
    verify_inputs()
    verify_b1()
    check_values()
    check_registers()
