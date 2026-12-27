"""Tours sellable today for the session snapshot (AA-1465). Read-only, no cost; runs INSIDE the Booking api container.

tools/session/snapshot.py --live runs it through tools/ecs/ecsx.sh (orchestrator only) on aa-booking-dev-api, whose own
DATABASE_URL (role booking) reads the tables. It calls `app.catalog.sellable_today.build`, the function behind
`GET /booking/catalog/sellable-today` (contract sellable_today.v1), so no staff token is needed and no sell rule is
written here: Booking decides what is sellable, live tours are the rows of `catalog.v_tour`.

    CANDIDATES=<n>   also print n candidate tours for the pilot-set readiness list (default 0; at most 200)

Prints ASCII JSON lines, parsed by snapshot.py:

    SELLABLE {"live_tours": .., "sellable_today": .., "plans": .., "missing": {..}, "operating_dmc_not_set": ..,
              "countries": [[name, live, sellable], ..], "degraded": [..]}
    CANDIDATE {"tour_key": .., "title": .., "country": .., "duration_days": .., "photos": .., "price": ..,
               "price_kind": .., "operating_dmc": .., "sellable_today": .., "missing": [..]}

Candidates: every tour sellable today first; then one tour per country per round, so no country fills the list; inside
a country the fewest missing pieces first, then the most photos. This is an order for a person to mark, not a rule.
"""
from __future__ import annotations

import asyncio
import json
import os
import sys

CONTRACT = "sellable_today.v1"
MAX_CANDIDATES = 200  # the output comes back through short exec reads


def wanted(env: dict | None = None) -> int:
    raw = (os.environ if env is None else env).get("CANDIDATES", "0").strip() or "0"
    if not raw.isdigit() or int(raw) > MAX_CANDIDATES:
        raise SystemExit(f"CANDIDATES must be 0 to {MAX_CANDIDATES}, got {raw!r}")
    return int(raw)


def summary_line(report: dict) -> str:
    """The SELLABLE line of a report; a report of another contract stops the script (never a wrong number)."""
    if report.get("contract") != CONTRACT:
        raise SystemExit(f"expected contract {CONTRACT}, got {report.get('contract')!r}")
    doc = {k: report[k] for k in ("live_tours", "sellable_today", "plans", "missing", "operating_dmc_not_set")}
    doc["countries"] = [[c["country"], c["live_tours"], c["sellable_today"]] for c in report["countries"]]
    doc["degraded"] = report["degraded"]
    return "SELLABLE " + json.dumps(doc)


def candidates(items: list[dict], n: int) -> list[dict]:
    """n live tours for the readiness list (order: see the module doc)."""
    live = sorted((i for i in items if "live_tour" not in i["missing"]),
                  key=lambda i: (len(i["missing"]), -(i["photos"] or 0), i["tour_key"]))
    out = [i for i in live if i["sellable_today"]]
    by_country: dict[str, list[dict]] = {}
    for i in live:
        if not i["sellable_today"]:
            by_country.setdefault(i["country"] or "", []).append(i)
    queues = [by_country[c] for c in sorted(by_country)]
    while len(out) < n and any(queues):
        out += [q.pop(0) for q in queues if q]
    return out[:n]


async def main() -> None:
    import asyncpg  # in the container only: the offline tests import this module without it
    from app.catalog import cost_sheet, sellable_today

    n = wanted()
    c = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require")
    try:
        report = await sellable_today.build(c, on=cost_sheet.today())
    finally:
        await c.close()
    print(summary_line(report), flush=True)
    for item in candidates(report["items"], n):
        print("CANDIDATE " + json.dumps(item, default=str), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
    sys.exit(0)
