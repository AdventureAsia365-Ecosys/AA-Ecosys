#!/usr/bin/env python3
"""S300 (OC-032): extend the S299 CSVs from "up to 29/11" to "up to 30/11" without re-reading the whole history.

Input: the raw JSON of the S300 lane script (.tmp-session/S300/lc8/lc8_fetch_ce.py, 10 acc2 requests):
  d_service_2930, d_nov_service_usage_type_2930, d_nov_tag_app_2930   (DAILY, 29/11 and 30/11)
  m_nov_service, m_nov_service_usage_type, m_nov_tag_app, m_nov_tag_app_service, m_nov_record_type,
  m_nov_service_purchase_type                                           (MONTHLY, 01-30/11)
  forecast_dec                                                          (December forecast)

What it does, per CSV in <csv dir>:
  - daily files (acc2-d-service, acc2-d-nov-service-usage-type, acc2-d-nov-tag-app): drop the 2026-11-29 rows (half a
    day in S299) and add the new 29/11 and 30/11 rows;
  - monthly files of the pulls above: replace every 2026-11 row with the 01-30/11 answer;
  - acc2-forecast.csv: replace the forecast_dec row; forecast_nov_rest is kept as the S299 record.
Monthly files not listed (region, AZ, operation, tag Component / Environment / Project / Name) keep 01-29/11.
Same row format and account-number guard as to_csv.py. Local files only, no AWS call.

Usage: python3 extend_to_30_11.py <raw dir> <csv dir>
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from to_csv import HEADER, rows_of, write  # noqa: E402

DAILY = {"d_service_2930": "acc2-d-service.csv",
         "d_nov_service_usage_type_2930": "acc2-d-nov-service-usage-type.csv",
         "d_nov_tag_app_2930": "acc2-d-nov-tag-app.csv"}
MONTHLY = {"m_nov_service": "acc2-m-service.csv",
           "m_nov_service_usage_type": "acc2-m-service-usage-type.csv",
           "m_nov_tag_app": "acc2-m-tag-app.csv",
           "m_nov_tag_app_service": "acc2-m-tag-app-service.csv",
           "m_nov_record_type": "acc2-m-record-type.csv",
           "m_nov_service_purchase_type": "acc2-m-service-purchase-type.csv"}


def read(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8") as h:
        r = csv.reader(h)
        header = next(r)
        if header != HEADER:
            raise SystemExit(f"{path.name}: unexpected header {header}")
        return list(r)


def main(raw: Path, out: Path) -> int:
    for pull, name in {**DAILY, **MONTHLY}.items():
        doc = json.loads((raw / f"{pull}.json").read_text(encoding="utf-8"))
        new = rows_of(doc)
        old = read(out / name)
        drop = ("2026-11-29", "2026-11-30") if pull in DAILY else ("2026-11",)
        kept = [r for r in old if r[0] not in drop]
        rows = sorted(kept + new, key=lambda r: (r[0], -float(r[4]), r[1], r[2]))
        write(out / name, HEADER, rows)
        print(f"{name}: {len(old)} -> {len(rows)} rows ({len(old) - len(kept)} replaced by {len(new)})")
    fc_path = out / "acc2-forecast.csv"
    with fc_path.open(encoding="utf-8") as h:
        fc = list(csv.reader(h))
    header, body = fc[0], [r for r in fc[1:] if r[0] != "forecast_dec"]
    doc = json.loads((raw / "forecast_dec.json").read_text(encoding="utf-8"))
    for r in doc.get("ForecastResultsByTime", []):
        body.append(["forecast_dec", r["TimePeriod"]["Start"], r["TimePeriod"]["End"], f"{float(r['MeanValue']):.2f}",
                     f"{float(r.get('PredictionIntervalLowerBound', 0)):.2f}",
                     f"{float(r.get('PredictionIntervalUpperBound', 0)):.2f}"])
    write(fc_path, header, sorted(body))
    print("acc2-forecast.csv: forecast_dec replaced")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
