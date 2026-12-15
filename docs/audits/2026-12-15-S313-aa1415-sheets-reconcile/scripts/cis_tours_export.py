"""S313 AA-1415 phase 1: read-only aggregate export of the AA tenant's CIS tours for the sheets reconcile.

Run by the orchestrator through ECS exec on aa-cis-dev-api (DATABASE_URL = cis_app). Read-only: one SELECT, no write,
no DDL. Prints, per raw_tours row of the AA master tenant, one line "TOUR_JSON={...}" with only:
tour_id, country, country_iso2, title (src_name), days (parsed from duration), itinerary_day_count (day numbers
covered by src_itineraries; the text itself never leaves the container), has_itinerary, has_* flags for highlights / inclusions /
exclusions / best time to go / price / group size / period, source_status, lifecycle_stage, review_status,
pipeline_status, deleted, master_status, published, sku, tour_id_external, source_file (raw_sources.filename),
entry_origin. Then "COUNT=<n>" and "DONE". No personal data (no pii-tagged column is read). On a database error it
prints the error class only, never the message.

Columns from docs/architecture/db-schema-reference.md (Verified 2026-12-12): silver_aa_internal.raw_tours,
silver_aa_internal.raw_sources (raw_tours.source_id -> raw_sources.id), gold_aa_internal.published_tours (tour_id
unique).

Consume: python3 tools/content/sheets_reconcile.py --sheets sheets.json --cis <this output file> ...
"""
import asyncio
import json
import os
import re
import ssl
import sys

import asyncpg

AA_TENANT = "00000000-0000-0000-0000-000000000001"

Q = """
SELECT rt.tour_id::text AS tour_id,
       rt.country AS country,
       rt.country_iso2 AS country_iso2,
       rt.src_name AS title,
       rt.duration AS duration,
       rt.src_itineraries AS itin,
       (coalesce(btrim(rt.src_itineraries), '') <> '') AS has_itinerary,
       (rt.src_highlights IS NOT NULL
        AND rt.src_highlights::text NOT IN ('null', '[]', '{}', '""')) AS has_highlights,
       (coalesce(btrim(rt.inclusions), '') <> '') AS has_inclusions,
       (coalesce(btrim(rt.exclusions), '') <> '') AS has_exclusions,
       (coalesce(btrim(rt.best_time_to_go), '') <> '') AS has_best_time,
       (coalesce(btrim(rt.price_raw), '') <> '') AS has_price,
       (coalesce(btrim(rt.group_size), '') <> '') AS has_group_size,
       (coalesce(btrim(rt.period), '') <> '') AS has_period,
       rt.source_status::text AS source_status,
       rt.lifecycle_stage::text AS lifecycle_stage,
       rt.review_status AS review_status,
       rt.pipeline_status::text AS pipeline_status,
       (rt.deleted_at IS NOT NULL) AS deleted,
       pt.master_status::text AS master_status,
       (pt.tour_id IS NOT NULL AND pt.deleted_at IS NULL) AS published,
       rt.sku AS sku,
       rt.tour_id_external AS tour_id_external,
       rs.filename AS source_file,
       rt.entry_origin AS entry_origin
  FROM silver_aa_internal.raw_tours rt
  LEFT JOIN gold_aa_internal.published_tours pt ON pt.tour_id = rt.tour_id
  LEFT JOIN silver_aa_internal.raw_sources rs ON rs.id = rt.source_id
 WHERE rt.tenant_id = $1::uuid
 ORDER BY rt.country NULLS LAST, rt.src_name, rt.tour_id
"""

_WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen twenty".split())}
_NUM = r"(\d{1,2}|" + "|".join(sorted(_WORDS, key=len, reverse=True)) + r")"
_DAY_HEAD = re.compile(r"(?:^|\n)[\s*#>\-•|]*days?\s*" + _NUM + r"(?:\s*(?:-|–|—|to|&|and|\+)\s*" + _NUM + r")?",
                       re.I)


def _n(tok):
    tok = tok.lower()
    return int(tok) if tok.isdigit() else _WORDS.get(tok)


def itinerary_day_count(text):
    """Distinct day numbers covered by 'Day N' / 'Days N-M' / 'DAY 01 |' / 'Day One' headings (a range counts
    every day in it), so a sheet that writes 'Days 5-6' and CIS count the same way."""
    if not text:
        return 0
    days = set()
    for m in _DAY_HEAD.finditer(text):
        a = _n(m.group(1))
        b = _n(m.group(2)) if m.group(2) else None
        if a is None:
            continue
        if b is not None and a < b <= a + 30:
            days.update(range(a, b + 1))
        else:
            days.add(a)
    days.discard(0)
    return len(days)


def days_from_duration(text):
    if not text:
        return None
    t = str(text).lower()
    m = re.search(r"(\d+)\s*-?\s*(?:days?|d\b|ngày)", t)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)\s*-?\s*nights?", t)
    if m:
        return int(m.group(1)) + 1
    if re.search(r"\b(hours?|hrs?|half[- ]day|full[- ]day)\b", t):
        return 1
    m = re.fullmatch(r"\s*(\d+)\s*", t)
    return int(m.group(1)) if m else None


async def main():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        conn = await asyncpg.connect(os.environ["DATABASE_URL"], ssl=ctx)
    except Exception as e:  # noqa: BLE001 - print the class only
        print(f"ERROR=connect:{type(e).__name__}", flush=True)
        sys.exit(1)
    n = 0
    try:
        async with conn.transaction(readonly=True):
            rows = await conn.fetch(Q, AA_TENANT)
        for r in rows:
            rec = {
                "tour_id": r["tour_id"], "country": r["country"], "country_iso2": r["country_iso2"],
                "title": r["title"], "days": days_from_duration(r["duration"]),
                "itinerary_day_count": itinerary_day_count(r["itin"]), "has_itinerary": r["has_itinerary"],
                "has_highlights": r["has_highlights"], "has_inclusions": r["has_inclusions"],
                "has_exclusions": r["has_exclusions"], "has_best_time": r["has_best_time"],
                "has_price": r["has_price"], "has_group_size": r["has_group_size"], "has_period": r["has_period"],
                "source_status": r["source_status"], "lifecycle_stage": r["lifecycle_stage"],
                "review_status": r["review_status"], "pipeline_status": r["pipeline_status"],
                "deleted": r["deleted"], "master_status": r["master_status"], "published": r["published"],
                "sku": r["sku"], "tour_id_external": r["tour_id_external"], "source_file": r["source_file"],
                "entry_origin": r["entry_origin"],
            }
            print("TOUR_JSON=" + json.dumps(rec, ensure_ascii=False, separators=(",", ":")), flush=True)
            n += 1
    except Exception as e:  # noqa: BLE001 - print the class only, never a database message
        print(f"ERROR=query:{type(e).__name__}", flush=True)
        sys.exit(1)
    finally:
        await conn.close()
    print(f"COUNT={n}", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
