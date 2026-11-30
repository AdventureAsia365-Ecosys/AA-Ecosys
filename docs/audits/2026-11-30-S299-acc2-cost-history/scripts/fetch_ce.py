#!/usr/bin/env python3
"""S299 (OC-023, AA-1004): export every Cost Explorer view of acc2 that is worth keeping, before the payer change.

Read only. Each request is one single-line `aws ce ...` call (the WSL2 rule), with NextPageToken followed until the
last page. Cost Explorer bills 0.01 USD per request; the script prints the request count at the end.

Usage (from the repo root):
  python3 docs/audits/2026-11-30-S299-acc2-cost-history/scripts/fetch_ce.py <END exclusive YYYY-MM-DD> <raw dir> [pull,pull]
  python3 docs/audits/2026-11-30-S299-acc2-cost-history/scripts/to_csv.py <raw dir> docs/audits/2026-11-30-S299-acc2-cost-history/data

The raw JSON stays outside the repo (gitignored .tmp-session/); only the CSVs are committed. Cost Explorer keeps 13
months plus the current one at MONTHLY and DAILY granularity, so START is the first day of the month 13 months back.
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import date
from pathlib import Path

PROFILE = "aa365-admin"
METRICS = "UnblendedCost NetUnblendedCost AmortizedCost UsageQuantity"

# name -> (granularity, start override or None, [group-by specs])
PULLS: dict[str, tuple[str, str | None, list[str]]] = {
    # monthly views over the whole retained history
    "m_service": ("MONTHLY", None, ["Type=DIMENSION,Key=SERVICE"]),
    "m_service_usage_type": ("MONTHLY", None, ["Type=DIMENSION,Key=SERVICE", "Type=DIMENSION,Key=USAGE_TYPE"]),
    "m_service_region": ("MONTHLY", None, ["Type=DIMENSION,Key=SERVICE", "Type=DIMENSION,Key=REGION"]),
    "m_service_operation": ("MONTHLY", None, ["Type=DIMENSION,Key=SERVICE", "Type=DIMENSION,Key=OPERATION"]),
    "m_service_purchase_type": ("MONTHLY", None, ["Type=DIMENSION,Key=SERVICE", "Type=DIMENSION,Key=PURCHASE_TYPE"]),
    "m_service_az": ("MONTHLY", None, ["Type=DIMENSION,Key=SERVICE", "Type=DIMENSION,Key=AZ"]),
    "m_record_type": ("MONTHLY", None, ["Type=DIMENSION,Key=RECORD_TYPE"]),
    "m_tag_app": ("MONTHLY", None, ["Type=TAG,Key=App"]),
    "m_tag_app_service": ("MONTHLY", None, ["Type=TAG,Key=App", "Type=DIMENSION,Key=SERVICE"]),
    "m_tag_component": ("MONTHLY", None, ["Type=TAG,Key=Component"]),
    "m_tag_environment": ("MONTHLY", None, ["Type=TAG,Key=Environment"]),
    "m_tag_project": ("MONTHLY", None, ["Type=TAG,Key=Project"]),
    "m_tag_name": ("MONTHLY", None, ["Type=TAG,Key=Name"]),
    # daily views
    "d_service": ("DAILY", None, ["Type=DIMENSION,Key=SERVICE"]),
    "d_nov_service_usage_type": ("DAILY", "2026-11-01", ["Type=DIMENSION,Key=SERVICE", "Type=DIMENSION,Key=USAGE_TYPE"]),
    "d_nov_tag_app": ("DAILY", "2026-11-01", ["Type=TAG,Key=App"]),
    "d_oct_service_usage_type": ("DAILY", "2026-10-01", ["Type=DIMENSION,Key=SERVICE", "Type=DIMENSION,Key=USAGE_TYPE"]),
}


def history_start(end: date) -> str:
    year, month = end.year, end.month - 13
    while month <= 0:
        month += 12
        year -= 1
    return date(year, month, 1).isoformat()


def ce(args: list[str]) -> dict:
    cmd = ["aws", "ce", *args, "--profile", PROFILE, "--region", "us-east-1", "--output", "json"]
    out = subprocess.run(cmd, check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return json.loads(out.stdout)


def main(end_s: str, raw_dir: Path, only: set[str] | None = None) -> int:
    end = date.fromisoformat(end_s)
    start_all = history_start(end)
    raw_dir.mkdir(parents=True, exist_ok=True)
    requests = 0
    for name, (gran, start_override, groups) in PULLS.items():
        if only and name not in only:
            continue
        start = start_override or start_all
        if gran == "DAILY" and name.startswith("d_oct"):
            stop = "2026-11-01"
        else:
            stop = end_s
        base = [
            "get-cost-and-usage", "--time-period", f"Start={start},End={stop}", "--granularity", gran,
            "--metrics", *METRICS.split(),
        ]
        base += ["--group-by", *groups]  # one flag with a list: a repeated --group-by keeps only the last one
        pages, token = [], None
        while True:
            doc = ce(base + (["--next-page-token", token] if token else []))
            requests += 1
            pages.append(doc)
            token = doc.get("NextPageToken")
            if not token:
                break
        merged = {"pull": name, "granularity": gran, "start": start, "end": stop, "group_by": groups,
                  "ResultsByTime": [], "DimensionValueAttributes": []}
        # pages repeat the periods; append groups per period start
        by_start: dict[str, dict] = {}
        for doc in pages:
            for period in doc["ResultsByTime"]:
                key = period["TimePeriod"]["Start"]
                if key not in by_start:
                    by_start[key] = {**period, "Groups": list(period.get("Groups", []))}
                else:
                    by_start[key]["Groups"].extend(period.get("Groups", []))
        merged["ResultsByTime"] = [by_start[k] for k in sorted(by_start)]
        (raw_dir / f"{name}.json").write_text(json.dumps(merged), encoding="utf-8")
        print(f"{name}: {len(pages)} page(s), {sum(len(p['Groups']) for p in merged['ResultsByTime'])} groups")
    # forecasts: November (whole month, actuals + forecast) and December, unblended
    for label, (fs, fe) in {"forecast_nov_rest": (end_s, "2026-12-01"), "forecast_dec": ("2026-12-01", "2027-01-01")}.items():
        if fs >= fe or (only and label not in only):
            continue
        try:
            doc = ce(["get-cost-forecast", "--time-period", f"Start={fs},End={fe}", "--metric", "UNBLENDED_COST",
                      "--granularity", "MONTHLY", "--prediction-interval-level", "80"])
            requests += 1
            (raw_dir / f"{label}.json").write_text(json.dumps(doc), encoding="utf-8")
            print(f"{label}: {doc.get('Total', {}).get('Amount')}")
        except subprocess.CalledProcessError as exc:  # forecast refuses short or sparse windows
            requests += 1
            print(f"{label}: refused ({exc.stderr.strip()[:160]})")
    print(f"requests: {requests} (about {requests * 0.01:.2f} USD)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], Path(sys.argv[2]), set(sys.argv[3].split(",")) if len(sys.argv) == 4 else None))
