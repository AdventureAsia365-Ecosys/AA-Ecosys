#!/usr/bin/env python3
"""S299 (OC-023, AA-1004): turn the Cost Explorer pulls of fetch_ce.py into long-format CSVs.

Usage: python3 to_csv.py <raw dir> <csv dir>
One CSV per pull, named acc2-<pull>.csv, columns:
  period (YYYY-MM for MONTHLY, YYYY-MM-DD for DAILY), key1, key2 (empty for one group-by), estimated,
  unblended_usd, net_unblended_usd, amortized_usd, usage_qty, usage_unit
Rows whose four metrics are all zero are dropped. A tag group with an empty value is written as "(untagged)".
The root repo is public: any twelve-digit run (an AWS account number, e.g. inside a bucket name of the Name tag) is
replaced by "<acct>" before writing, and the script fails if one is still present afterwards.
Also writes acc2-forecast.csv from the forecast pulls. Stdlib only; reads local files only.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ACCOUNT_RUN = re.compile(r"(?<!\d)\d{12}(?!\d)")
HEADER = ["period", "key1", "key2", "estimated", "unblended_usd", "net_unblended_usd", "amortized_usd",
          "usage_qty", "usage_unit"]


def label(key: str) -> str:
    if "$" in key:
        value = key.split("$", 1)[1]
        return value or "(untagged)"
    return key


def mask(value: str) -> str:
    return ACCOUNT_RUN.sub("<acct>", value)


def rows_of(doc: dict) -> list[list[str]]:
    monthly = doc["granularity"] == "MONTHLY"
    out = []
    for period in doc["ResultsByTime"]:
        start = period["TimePeriod"]["Start"]
        per = start[:7] if monthly else start
        est = "true" if period.get("Estimated") else "false"
        for group in period.get("Groups", []):
            keys = [mask(label(k)) for k in group["Keys"]] + [""]
            m = group["Metrics"]
            vals = [float(m[x]["Amount"]) for x in ("UnblendedCost", "NetUnblendedCost", "AmortizedCost", "UsageQuantity")]
            if not any(abs(v) > 0 for v in vals):
                continue
            out.append([per, keys[0], keys[1], est, f"{vals[0]:.6f}", f"{vals[1]:.6f}", f"{vals[2]:.6f}",
                        f"{vals[3]:.6f}", m["UsageQuantity"].get("Unit", "")])
    out.sort(key=lambda r: (r[0], -float(r[4]), r[1], r[2]))
    return out


def write(path: Path, header: list[str], rows: list[list[str]]) -> None:
    for row in rows:
        for cell in row:
            if ACCOUNT_RUN.search(cell):
                raise SystemExit(f"account-number-shaped value left in {path.name}")
    with path.open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main(raw: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(raw.glob("[md]_*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        rows = rows_of(doc)
        write(out / f"acc2-{doc['pull'].replace('_', '-')}.csv", HEADER, rows)
        print(f"{f.stem}: {len(rows)} rows")
    fc = []
    for f in sorted(raw.glob("forecast_*.json")):
        doc = json.loads(f.read_text(encoding="utf-8"))
        for r in doc.get("ForecastResultsByTime", []):
            fc.append([f.stem, r["TimePeriod"]["Start"], r["TimePeriod"]["End"], f"{float(r['MeanValue']):.2f}",
                       f"{float(r.get('PredictionIntervalLowerBound', 0)):.2f}",
                       f"{float(r.get('PredictionIntervalUpperBound', 0)):.2f}"])
    write(out / "acc2-forecast.csv", ["pull", "start", "end", "mean_usd", "p80_low_usd", "p80_high_usd"], fc)
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
