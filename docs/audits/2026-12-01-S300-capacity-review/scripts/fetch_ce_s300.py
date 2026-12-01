#!/usr/bin/env python3
"""S300 lc8 (OC-032 / OC-031 / OC-030): the Cost Explorer reads that extend the S299 acc2 report to 30/11 and read the
November bill of the LLM serving organization (acc1 payer view: acc1 + acc3). Read only, single-line `aws ce` calls,
NextPageToken followed. Prints the request count (0.01 USD each). Raw JSON goes to <raw dir> (gitignored scratch).

Account IDs never leave this script in clear: LINKED_ACCOUNT keys are mapped to acc1 / acc3 / other by comparing with
the caller identity of each profile; the raw files keep only the mapped label.

Usage: python3 lc8_fetch_ce.py <raw dir> [only,names]
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

METRICS = ["UnblendedCost", "NetUnblendedCost", "AmortizedCost", "UsageQuantity"]
ACC2 = "aa365-admin"
ACC1 = "acc1-admin"   # break-glass role, read-only calls only (ce:Get*)
ACC3 = "nghiep_aa365"

SVC = "Type=DIMENSION,Key=SERVICE"
UT = "Type=DIMENSION,Key=USAGE_TYPE"
APP = "Type=TAG,Key=App"
LA = "Type=DIMENSION,Key=LINKED_ACCOUNT"
RT = "Type=DIMENSION,Key=RECORD_TYPE"
PT = "Type=DIMENSION,Key=PURCHASE_TYPE"

# name -> (profile, granularity, start, end, group-by list)
PULLS = {
    # acc2: the two days S299 did not have in full (29/11 was half a day) ...
    "d_service_2930": (ACC2, "DAILY", "2026-11-29", "2026-12-01", [SVC]),
    "d_nov_service_usage_type_2930": (ACC2, "DAILY", "2026-11-29", "2026-12-01", [SVC, UT]),
    "d_nov_tag_app_2930": (ACC2, "DAILY", "2026-11-29", "2026-12-01", [APP]),
    # ... and the November month views the README tables read, re-read for 01-30/11
    "m_nov_service": (ACC2, "MONTHLY", "2026-11-01", "2026-12-01", [SVC]),
    "m_nov_service_usage_type": (ACC2, "MONTHLY", "2026-11-01", "2026-12-01", [SVC, UT]),
    "m_nov_tag_app": (ACC2, "MONTHLY", "2026-11-01", "2026-12-01", [APP]),
    "m_nov_tag_app_service": (ACC2, "MONTHLY", "2026-11-01", "2026-12-01", [APP, SVC]),
    "m_nov_record_type": (ACC2, "MONTHLY", "2026-11-01", "2026-12-01", [RT]),
    "m_nov_service_purchase_type": (ACC2, "MONTHLY", "2026-11-01", "2026-12-01", [SVC, PT]),
    # LLM serving organization, payer view (acc1 + acc3)
    "llm_m_account_service": (ACC1, "MONTHLY", "2026-10-01", "2026-12-01", [LA, SVC]),
    "llm_m_account_record_type": (ACC1, "MONTHLY", "2026-10-01", "2026-12-01", [LA, RT]),
    "llm_d_account_service": (ACC1, "DAILY", "2026-11-01", "2026-12-01", [LA, SVC]),
}


def ce(profile: str, args: list[str]) -> dict:
    cmd = ["aws", "ce", *args, "--profile", profile, "--region", "us-east-1", "--output", "json"]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return json.loads(out.stdout)


def ident(profile: str) -> str:
    cmd = ["aws", "sts", "get-caller-identity", "--profile", profile, "--query", "Account", "--output", "text"]
    return subprocess.run(cmd, check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.strip()


def main(raw: Path, only: set[str] | None) -> int:
    raw.mkdir(parents=True, exist_ok=True)
    labels = {ident(ACC1): "acc1", ident(ACC3): "acc3"}
    requests = 0
    for name, (profile, gran, start, end, groups) in PULLS.items():
        if only and name not in only:
            continue
        base = ["get-cost-and-usage", "--time-period", f"Start={start},End={end}", "--granularity", gran,
                "--metrics", *METRICS, "--group-by", *groups]  # one flag, a list (a repeated flag keeps the last)
        pages, token = [], None
        while True:
            doc = ce(profile, base + (["--next-page-token", token] if token else []))
            requests += 1
            pages.append(doc)
            token = doc.get("NextPageToken")
            if not token:
                break
        by_start: dict[str, dict] = {}
        for doc in pages:
            for period in doc["ResultsByTime"]:
                k = period["TimePeriod"]["Start"]
                if k not in by_start:
                    by_start[k] = {**period, "Groups": list(period.get("Groups", []))}
                else:
                    by_start[k]["Groups"].extend(period.get("Groups", []))
        for period in by_start.values():
            for g in period["Groups"]:
                g["Keys"] = [labels.get(k, "other-account") if k.isdigit() and len(k) == 12 else k for k in g["Keys"]]
        merged = {"pull": name, "granularity": gran, "start": start, "end": end, "group_by": groups,
                  "ResultsByTime": [by_start[k] for k in sorted(by_start)]}
        (raw / f"{name}.json").write_text(json.dumps(merged), encoding="utf-8")
        print(f"{name}: {len(pages)} page(s), {sum(len(p['Groups']) for p in merged['ResultsByTime'])} groups")
    if not only or "forecast_dec" in only:
        try:
            doc = ce(ACC2, ["get-cost-forecast", "--time-period", "Start=2026-12-01,End=2027-01-01", "--metric",
                            "UNBLENDED_COST", "--granularity", "MONTHLY", "--prediction-interval-level", "80"])
            (raw / "forecast_dec.json").write_text(json.dumps(doc), encoding="utf-8")
            print("forecast_dec:", doc.get("Total", {}).get("Amount"))
        except subprocess.CalledProcessError as exc:
            print("forecast_dec refused:", exc.stderr.strip()[:160])
        requests += 1
    print(f"requests: {requests} (about {requests * 0.01:.2f} USD)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), set(sys.argv[2].split(",")) if len(sys.argv) == 3 else None))
