"""S313 (AA-1417) tour data completeness on Dev, Booking side. READ-ONLY, aggregate counts only.

Run as the Booking container's DATABASE_URL (role booking) through the ECS exec runner (orchestrator only).
Table and column names: docs/architecture/db-schema-reference.md (Verified 2026-12-12, bk-097, CIS 540). The CIS
tours come from the catalog views Booking is granted (catalog.v_tour = the live AA tours, catalog.v_tour_retired);
nothing is written (one read-only transaction, statement timeout).

What it prints: one JSON line per query, {"q": <name>, "rows": [...]}: counts per country (the CIS country text of
catalog.v_tour) and per completeness item of the commercial side (trip plan, sellable, prices, price versions,
supplier / DMC, components, departures, season calendar, agency assortment, B2B use). No names, no amounts, no
personal data (trip cases are only counted per tour key).
"""
import asyncio
import json
import os
import ssl

import asyncpg

TOUR_CTE = """
WITH live AS (
    SELECT v.source_id, COALESCE(NULLIF(btrim(v.country), ''), '??') AS country, v.duration_days,
           v.cover_photo_path IS NOT NULL AS has_cover, v.photo_count
      FROM catalog.v_tour v
     WHERE v.source_system = 'cis'
),
plan AS (
    SELECT tp.id, tp.source_id, tp.sellable, tp.default_channel, tp.supplier_id, tp.reference_amount,
           tp.reference_reviewed_at, tp.season_calendar_id, tp.pending_season_calendar_id, tp.child_age_max,
           tp.price_hint_amount
      FROM booking.trip_plans tp
     WHERE tp.source_system = 'cis'
),
prices AS (
    SELECT trip_plan_id, count(*) AS rows_n,
           count(*) FILTER (WHERE valid_to >= current_date) AS current_n,
           count(*) FILTER (WHERE valid_to >= current_date AND net_amount IS NOT NULL) AS current_with_net_n,
           count(*) FILTER (WHERE valid_to >= current_date AND channel = 'b2b') AS current_b2b_n
      FROM booking.trip_plan_prices GROUP BY trip_plan_id
),
versions AS (
    SELECT trip_plan_id,
           bool_or(status = 'published' AND travel_to >= current_date) AS published_current,
           bool_or(status = 'pending') AS pending,
           bool_or(status = 'draft') AS draft,
           bool_or(status = 'published' AND travel_to < current_date) AS published_expired_only
      FROM booking.price_list_versions GROUP BY trip_plan_id
),
components AS (
    SELECT trip_plan_id, count(*) AS n, count(DISTINCT day_no) AS days_n
      FROM booking.trip_plan_components GROUP BY trip_plan_id
),
deps AS (
    SELECT trip_plan_id,
           count(*) FILTER (WHERE start_date >= current_date AND status <> 'cancelled') AS future_n
      FROM booking.departures GROUP BY trip_plan_id
),
overrides AS (
    SELECT DISTINCT trip_plan_id FROM booking.trip_plan_operable_overrides
     WHERE revoked_at IS NULL AND expires_at > now()
),
terms AS (
    SELECT DISTINCT trip_plan_id FROM booking.trip_plan_billing_terms
),
assort AS (
    SELECT trip_plan_id, count(DISTINCT partner_id) FILTER (WHERE effect = 'allow') AS allow_n,
           count(DISTINCT partner_id) FILTER (WHERE effect = 'deny') AS deny_n
      FROM booking.partner_assortment_rules WHERE trip_plan_id IS NOT NULL GROUP BY trip_plan_id
),
cases AS (
    SELECT source_id, count(*) AS n
      FROM booking.trip_cases
     WHERE source_system = 'cis' AND source_id IS NOT NULL AND deleted_at IS NULL
     GROUP BY source_id
),
sup AS (
    SELECT id, status FROM booking.suppliers
),
t AS (
    SELECT l.country, l.source_id, l.has_cover, l.photo_count,
           (p.id IS NOT NULL) AS has_plan, COALESCE(p.sellable, false) AS sellable,
           (p.default_channel IS NOT NULL) AS has_channel,
           (p.supplier_id IS NOT NULL) AS has_supplier,
           (s.status = 'active') AS supplier_active,
           (p.reference_amount IS NOT NULL) AS has_reference,
           (p.reference_amount IS NOT NULL AND p.reference_reviewed_at IS NULL) AS reference_unreviewed,
           (p.price_hint_amount IS NOT NULL) AS has_price_hint,
           (p.season_calendar_id IS NOT NULL) AS has_season_calendar,
           (p.pending_season_calendar_id IS NOT NULL) AS season_calendar_pending,
           (p.child_age_max IS NOT NULL) AS has_age_bands,
           COALESCE(pr.current_n, 0) > 0 AS price_current,
           COALESCE(pr.rows_n, 0) > 0 AND COALESCE(pr.current_n, 0) = 0 AS price_expired_only,
           COALESCE(pr.current_with_net_n, 0) > 0 AS price_with_net,
           COALESCE(pr.current_b2b_n, 0) > 0 AS price_b2b,
           COALESCE(v.published_current, false) AS version_published,
           COALESCE(v.pending, false) AS version_pending,
           COALESCE(v.draft, false) AS version_draft,
           COALESCE(v.published_expired_only, false) AND NOT COALESCE(v.published_current, false) AS version_expired,
           COALESCE(c.n, 0) > 0 AS has_components,
           CASE WHEN l.duration_days IS NULL OR c.days_n IS NULL THEN NULL
                ELSE c.days_n >= l.duration_days END AS components_every_day,
           COALESCE(d.future_n, 0) > 0 AS has_future_departure,
           (o.trip_plan_id IS NOT NULL) AS sell_exception,
           (tm.trip_plan_id IS NOT NULL) AS has_billing_terms,
           COALESCE(a.allow_n, 0) AS allow_n, COALESCE(a.deny_n, 0) AS deny_n,
           COALESCE(k.n, 0) AS case_n
      FROM live l
      LEFT JOIN plan p ON p.source_id = l.source_id
      LEFT JOIN sup s ON s.id = p.supplier_id
      LEFT JOIN prices pr ON pr.trip_plan_id = p.id
      LEFT JOIN versions v ON v.trip_plan_id = p.id
      LEFT JOIN components c ON c.trip_plan_id = p.id
      LEFT JOIN deps d ON d.trip_plan_id = p.id
      LEFT JOIN overrides o ON o.trip_plan_id = p.id
      LEFT JOIN terms tm ON tm.trip_plan_id = p.id
      LEFT JOIN assort a ON a.trip_plan_id = p.id
      LEFT JOIN cases k ON k.source_id = l.source_id
)
"""

ITEMS = """
    count(*) AS live_tours,
    count(*) FILTER (WHERE has_cover) AS cis_cover_served,
    count(*) FILTER (WHERE has_plan) AS trip_plan,
    count(*) FILTER (WHERE sellable) AS sellable,
    count(*) FILTER (WHERE has_channel) AS default_channel,
    count(*) FILTER (WHERE has_supplier) AS supplier_linked,
    count(*) FILTER (WHERE has_supplier AND NOT COALESCE(supplier_active, false)) AS supplier_not_active,
    count(*) FILTER (WHERE has_reference) AS reference_price,
    count(*) FILTER (WHERE reference_unreviewed) AS reference_price_unreviewed,
    count(*) FILTER (WHERE has_price_hint) AS price_hint,
    count(*) FILTER (WHERE price_current) AS price_rows_current,
    count(*) FILTER (WHERE price_expired_only) AS price_rows_expired_only,
    count(*) FILTER (WHERE price_with_net) AS price_rows_with_net,
    count(*) FILTER (WHERE price_b2b) AS price_rows_b2b,
    count(*) FILTER (WHERE version_published) AS price_version_published_current,
    count(*) FILTER (WHERE version_pending) AS price_version_waiting_approval,
    count(*) FILTER (WHERE version_draft) AS price_version_draft,
    count(*) FILTER (WHERE version_expired) AS price_version_expired_only,
    count(*) FILTER (WHERE has_season_calendar) AS season_calendar,
    count(*) FILTER (WHERE season_calendar_pending) AS season_calendar_waiting_approval,
    count(*) FILTER (WHERE has_age_bands) AS age_bands,
    count(*) FILTER (WHERE has_components) AS components,
    count(*) FILTER (WHERE components_every_day) AS components_every_day,
    count(*) FILTER (WHERE has_future_departure) AS future_departure,
    count(*) FILTER (WHERE sell_exception) AS sell_exception_active,
    count(*) FILTER (WHERE has_billing_terms) AS tour_billing_terms,
    count(*) FILTER (WHERE allow_n > 0) AS agency_allow_rule,
    count(*) FILTER (WHERE deny_n > 0) AS agency_deny_rule,
    count(*) FILTER (WHERE case_n > 0) AS used_in_trip_case
"""

QUERIES = {
    "by_country": TOUR_CTE + f"SELECT country, {ITEMS} FROM t GROUP BY country ORDER BY country",
    "total": TOUR_CTE + f"SELECT {ITEMS} FROM t",
    # Trip plans whose CIS key is not live: retired / paused (tombstone) or simply gone from catalog.v_tour.
    "plans_not_live": """
        SELECT CASE WHEN r.source_id IS NOT NULL THEN 'tombstone_' || r.state ELSE 'not_served' END AS why,
               count(*) AS plans, count(*) FILTER (WHERE tp.sellable) AS sellable
          FROM booking.trip_plans tp
          LEFT JOIN catalog.v_tour v ON v.source_system = tp.source_system AND v.source_id = tp.source_id
          LEFT JOIN catalog.v_tour_retired r ON r.source_system = tp.source_system AND r.source_id = tp.source_id
         WHERE v.source_id IS NULL
         GROUP BY 1 ORDER BY 1""",
    # DMC supply: suppliers by status and country, and how many trip plans point at each status.
    "suppliers": """
        SELECT COALESCE(s.country_code, '??') AS country_code, s.status, count(*) AS suppliers,
               count(*) FILTER (WHERE EXISTS (SELECT 1 FROM booking.trip_plans tp WHERE tp.supplier_id = s.id))
                   AS used_by_trip_plans
          FROM booking.suppliers s GROUP BY 1, 2 ORDER BY 1, 2""",
    # Agency (B2B partner) side: partners by status and tier, and assortment rules by scope and effect.
    "partners": """
        SELECT status, tier_code, count(*) AS partners FROM booking.b2b_partners GROUP BY 1, 2 ORDER BY 1, 2""",
    "assortment_rules": """
        SELECT scope, effect, count(*) AS rules, count(DISTINCT partner_id) AS partners
          FROM booking.partner_assortment_rules GROUP BY 1, 2 ORDER BY 1, 2""",
    # Price versions waiting for the approver (the business owner's queue) and their age in whole days.
    "price_versions_waiting": """
        SELECT count(*) AS waiting,
               max(EXTRACT(day FROM now() - submitted_at))::int AS oldest_days
          FROM booking.price_list_versions WHERE status = 'pending'""",
}


async def main() -> None:
    ssl_mode = (os.environ.get("DB_SSL") or "require").strip().lower()
    kwargs = {}
    if ssl_mode != "disable":
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        kwargs["ssl"] = ctx
    con = await asyncpg.connect(os.environ["DATABASE_URL"], **kwargs)
    try:
        async with con.transaction(readonly=True):
            await con.execute("SET LOCAL statement_timeout = '120s'")
            for name, sql in QUERIES.items():
                try:
                    async with con.transaction():   # a savepoint: one failed query never hides the others
                        rows = await con.fetch(sql)
                    print(json.dumps({"q": name, "rows": [dict(r) for r in rows]}, default=str))
                except Exception as exc:  # noqa: BLE001 — report and go on
                    print(json.dumps({"q": name, "error": type(exc).__name__, "detail": str(exc)[:300]}))
    finally:
        await con.close()


asyncio.run(main())
