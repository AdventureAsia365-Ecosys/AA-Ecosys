"""Review Queue state of a few tours for the pilot-set readiness list (AA-1465). Read-only, no cost; runs INSIDE the CIS
api container (tools/session/snapshot.py --pilot-list, orchestrator only), whose own DATABASE_URL (cis_app) reads it.

    TOUR_KEYS=<key>,<key>,...   the `source_id` of `catalog.v_tour` (= `silver_aa_internal.raw_tours.source_key`)

Prints one line per tour that has an open or decided row, parsed by snapshot.py, `REVIEW <tour key> <status>`, for the
AA master content (rows of an agency's own version are left out); then `REVIEW_DONE`. No reviewer, no note, no content.
Same rule as the Review Queue page (AA-CIS-App `review.py`): 'superseded' and 'dismissed' rows are closed without a
verdict and left out. A pending row wins over a newer one: CIS enters a failed rewrite of a live tour as 'dismissed'
and keeps the pending policy review open, so the newest row alone would hide a tour that waits for a person.
Columns: docs/architecture/db-schema-reference.md (`silver_aa_internal.review_queue`: tour_id, review_status,
created_at, tenant_tour_version_id; `silver_aa_internal.raw_tours`: tour_id, source_key).
"""
from __future__ import annotations

import asyncio
import os
import re
import sys

KEY = re.compile(r"^[A-Za-z0-9_.:-]{1,128}$")
STATE_SQL = """
SELECT DISTINCT ON (rt.source_key) rt.source_key AS tour_key, rq.review_status::text AS status
FROM silver_aa_internal.review_queue rq
JOIN silver_aa_internal.raw_tours rt ON rt.tour_id = rq.tour_id
WHERE rt.source_key = ANY($1::text[]) AND rq.tenant_tour_version_id IS NULL
  AND rq.review_status NOT IN ('superseded', 'dismissed')
ORDER BY rt.source_key, (rq.review_status = 'pending') DESC, rq.created_at DESC
"""


def keys_from_env(env: dict | None = None) -> list[str]:
    raw = (os.environ if env is None else env).get("TOUR_KEYS", "")
    keys = [k for k in raw.split(",") if k]
    if not keys or not all(KEY.match(k) for k in keys):
        raise SystemExit("TOUR_KEYS must be comma-separated tour keys")
    return keys


async def main() -> None:
    import asyncpg  # in the container only

    keys = keys_from_env()
    c = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require")
    try:
        for r in await c.fetch(STATE_SQL, keys):
            print(f"REVIEW {r['tour_key']} {r['status']}", flush=True)
    finally:
        await c.close()
    print("REVIEW_DONE", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
    sys.exit(0)
