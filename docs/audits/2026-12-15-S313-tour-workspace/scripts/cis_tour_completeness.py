"""S313 (AA-1417) tour data completeness on Dev, CIS side. READ-ONLY, aggregate counts only.

Run as the CIS container's DATABASE_URL (role cis_app) through the S3-mediated ECS exec runner (orchestrator only).
Table and column names: docs/architecture/db-schema-reference.md (Verified 2026-12-12, CIS 540, bk-097). Every
statement runs in one read-only transaction with a statement timeout; nothing is written.

What it prints: one JSON line per query, {"q": <name>, "rows": [...]}. Rows are counts per country (ISO-2 of the
source tour) and per completeness item, plus overall totals. No tour name, no free text, no personal data. The query
"per_tour" (S314) adds one row per catalogue key: country, live, score and the required items that are missing.

Universe: one row per catalogue key (raw_tours.source_key, else COALESCE(source_group_id, tour_id)) = the ACTIVE source
tour of the AA master tenant (source_status 'active', deleted_at null), synthetic Dev test tours left out (the
catalog._live_tour rule of CIS 516). "live" = a published master that catalog._live_tour serves
(published_tours.master_status 'active', deleted_at null).

Booking columns come only from the contract views Booking grants to cis_app (bk-025 v_ops_trip_plan_keys,
bk-040 v_from_prices, v_tenant_assortment_v1); the Booking-side detail is booking_tour_completeness.py.
"""
import asyncio
import json
import os
import ssl

import asyncpg

MASTER = "00000000-0000-0000-0000-000000000001"
SYNTHETIC = r"""(COALESCE(pt.aa_name, '') || E'\n' || COALESCE(rt.src_name, '')) ~* '\msynthetic\M|(^|\n)\s*e2e\M'"""
KEY = "COALESCE(rt.source_group_id, rt.tour_id)::text"


def _nonblank(expr: str) -> str:
    return f"(NULLIF(btrim({expr}), '') IS NOT NULL)"


def _jsonb_nonempty(expr: str) -> str:
    return (f"({expr} IS NOT NULL AND jsonb_typeof({expr}) <> 'null' "
            f"AND {expr}::text NOT IN ('[]', '{{}}', '\"\"'))")


# One row per catalogue key with a boolean per completeness item (and a few counts). Every later query reads it.
TOUR_CTE = f"""
WITH src AS (
    SELECT rt.tour_id, COALESCE(rt.source_key, {KEY}) AS ckey, COALESCE(rt.country_iso2, '??') AS iso2,
           rt.entry_origin, rt.lifecycle_stage::text AS lifecycle_stage, rt.review_status,
           rt.pipeline_status::text AS pipeline_status,
           {_nonblank('rt.src_itineraries')} AS f_itinerary,
           ({_nonblank('rt.src_summary')} OR {_nonblank('rt.src_description')}) AS f_overview,
           {_jsonb_nonempty('rt.src_highlights')} AS f_highlights_src,
           {_nonblank('rt.inclusions')} AS f_inclusions,
           {_nonblank('rt.exclusions')} AS f_exclusions,
           {_nonblank('rt.duration')} AS f_duration,
           {_nonblank('rt.group_size')} AS f_group_size,
           ({_nonblank('rt.best_time_to_go')} OR {_nonblank('rt.period')}) AS f_best_time,
           {_nonblank('rt.price_raw')} AS f_price_raw,
           {_jsonb_nonempty('rt.links')} AS f_links,
           {_jsonb_nonempty('rt.activities')} AS f_activities,
           (rt.country_iso2 IS NOT NULL) AS f_country,
           (rt.country_raw_unresolved IS NOT NULL) AS f_country_unresolved,
           (rt.supplier_id IS NOT NULL) AS f_supplier,
           {_nonblank('rt.provider')} AS f_provider_text,
           {_nonblank('rt.sku')} AS f_sku
      FROM silver_aa_internal.raw_tours rt
      LEFT JOIN gold_aa_internal.published_tours pt
             ON pt.tour_id = rt.tour_id AND pt.tenant_id = '{MASTER}'::uuid
     WHERE rt.tenant_id = '{MASTER}'::uuid
       AND rt.source_status = 'active' AND rt.deleted_at IS NULL
       AND NOT {SYNTHETIC}
),
master AS (
    SELECT pt.tour_id, pt.id AS published_id, pt.published_at, pt.updated_at,
           (pt.master_status = 'active' AND pt.deleted_at IS NULL) AS live,
           pt.master_status::text AS master_status,
           {_nonblank('pt.aa_summary')} OR {_nonblank('pt.aa_description')} AS g_overview,
           {_jsonb_nonempty('pt.aa_highlights')} AS g_highlights,
           {_nonblank('pt.aa_itineraries')} AS g_itinerary,
           {_nonblank('pt.mobile_card_text')} AS g_card,
           ({_nonblank('pt.seo_title')} AND {_nonblank('pt.seo_meta')}) AS g_seo_meta,
           (pt.human_lock_at IS NOT NULL) AS g_human_lock,
           pt.quality_score
      FROM gold_aa_internal.published_tours pt
     WHERE pt.tenant_id = '{MASTER}'::uuid
),
photos AS (
    SELECT tour_id, count(*) AS n FROM shared.v_tour_photos GROUP BY tour_id
),
photo_kind AS (
    SELECT tour_id,
           bool_or(photo_kind = 'tour_cover') AS has_cover_kind,
           count(*) FILTER (WHERE photo_kind = 'body') AS body_n,
           count(*) FILTER (WHERE destination_id IS NOT NULL) AS placed_n,
           count(*) FILTER (WHERE licence IS NULL) AS licence_unknown_n,
           count(*) FILTER (WHERE licence = 'no_reuse') AS no_reuse_n,
           count(*) FILTER (WHERE valid_until < current_date) AS expired_n
      FROM shared.place_photo
     WHERE status = 'matched' AND tour_id IS NOT NULL
     GROUP BY tour_id
),
places AS (
    SELECT source_id, count(*) AS n,
           count(*) FILTER (WHERE destination_id IS NULL) AS unlinked_n,
           count(*) FILTER (WHERE place_card_id IS NULL) AS no_card_n
      FROM geo.tour_place GROUP BY source_id
),
atoms AS (
    SELECT tour_id, count(*) AS n, max(updated_at) AS last_at
      FROM acp_contract.v_active_tour_atoms
     WHERE NOT deleted AND NOT is_empty_marker
     GROUP BY tour_id
),
rev AS (
    SELECT tour_id, max(created_at) AS last_at FROM silver_aa_internal.raw_tour_revision GROUP BY tour_id
),
pending_review AS (
    SELECT tour_id, count(*) AS n,
           bool_or(COALESCE(escalate_detail @> '[{{"check_id": "policy:elephant_riding"}}]'::jsonb, false)) AS policy
      FROM silver_aa_internal.review_queue
     WHERE tenant_id = '{MASTER}'::uuid AND review_status = 'pending'
     GROUP BY tour_id
),
fact_draft AS (
    SELECT DISTINCT tour_id FROM silver_aa_internal.raw_tour_fact_draft WHERE status = 'draft'
),
agencies AS (
    SELECT v.published_tour_id, count(DISTINCT v.tenant_id) AS n
      FROM gold_aa_internal.tenant_tour_versions v
      JOIN shared.tenants tn ON tn.tenant_id = v.tenant_id
     WHERE tn.kind <> 'internal'
     GROUP BY v.published_tour_id
),
agency_pages AS (
    SELECT tour_id, count(DISTINCT tenant_id) AS n FROM acp_deliver.tenant_tour_pages GROUP BY tour_id
),
bk_plan AS (
    SELECT source_id, count(*) AS plans, bool_or(sellable) AS sellable
      FROM booking.v_ops_trip_plan_keys WHERE source_system = 'cis' GROUP BY source_id
),
bk_price AS (
    SELECT DISTINCT source_id FROM booking.v_from_prices WHERE source_system = 'cis'
),
bk_assort AS (
    SELECT source_id, count(DISTINCT tenant_id) FILTER (WHERE effect = 'allow') AS allow_n,
           count(DISTINCT tenant_id) FILTER (WHERE effect = 'deny') AS deny_n
      FROM booking.v_tenant_assortment_v1
     WHERE source_system = 'cis' AND source_id IS NOT NULL
     GROUP BY source_id
),
t AS (
    SELECT s.*,
           COALESCE(m.live, false) AS live, m.master_status, (m.tour_id IS NOT NULL) AS has_master,
           COALESCE(m.g_overview, false) AS g_overview, COALESCE(m.g_highlights, false) AS g_highlights,
           COALESCE(m.g_itinerary, false) AS g_itinerary, COALESCE(m.g_card, false) AS g_card,
           COALESCE(m.g_seo_meta, false) AS g_seo_meta, COALESCE(m.g_human_lock, false) AS g_human_lock,
           m.quality_score,
           (r.last_at IS NOT NULL AND m.published_at IS NOT NULL AND r.last_at > m.published_at) AS stale_text,
           (sc.tour_id IS NOT NULL) AS seo_ctx,
           (sc.expires_at IS NOT NULL AND sc.expires_at < now()) AS seo_ctx_expired,
           (sc.people_also_ask IS NOT NULL) AS seo_paa,
           COALESCE(ph.n, 0) AS photo_n,
           COALESCE(pk.has_cover_kind, false) AS has_cover_kind,
           COALESCE(pk.body_n, 0) AS body_n, COALESCE(pk.placed_n, 0) AS placed_photo_n,
           COALESCE(pk.licence_unknown_n, 0) AS licence_unknown_n, COALESCE(pk.no_reuse_n, 0) AS no_reuse_n,
           COALESCE(pk.expired_n, 0) AS expired_photo_n,
           tb.status AS build_status,
           COALESCE(pl.n, 0) AS place_n, COALESCE(pl.unlinked_n, 0) AS place_unlinked_n,
           COALESCE(pl.no_card_n, 0) AS place_no_card_n,
           COALESCE(a.n, 0) AS atom_n,
           (a.last_at IS NOT NULL AND m.published_at IS NOT NULL AND a.last_at < m.published_at) AS stale_atoms,
           COALESCE(pr.n, 0) AS pending_review_n, COALESCE(pr.policy, false) AS policy_held,
           (fd.tour_id IS NOT NULL) AS fact_draft_open,
           (rp.source_key IS NOT NULL) AS ref_price, COALESCE(rp.needs_review, false) AS ref_price_needs_review,
           COALESCE(ag.n, 0) AS agency_n, COALESCE(ap.n, 0) AS agency_page_n,
           COALESCE(bp.plans, 0) > 0 AS bk_plan, COALESCE(bp.sellable, false) AS bk_sellable,
           (bpr.source_id IS NOT NULL) AS bk_from_price,
           COALESCE(ba.allow_n, 0) AS bk_allow_agencies, COALESCE(ba.deny_n, 0) AS bk_deny_agencies
      FROM src s
      LEFT JOIN master m ON m.tour_id = s.tour_id
      LEFT JOIN rev r ON r.tour_id = s.tour_id
      LEFT JOIN silver_aa_internal.seo_context sc ON sc.tour_id = s.tour_id
      LEFT JOIN photos ph ON ph.tour_id = s.tour_id
      LEFT JOIN photo_kind pk ON pk.tour_id = s.tour_id
      LEFT JOIN geo.tour_build tb ON tb.source_id = s.ckey
      LEFT JOIN places pl ON pl.source_id = s.ckey
      LEFT JOIN atoms a ON a.tour_id = s.tour_id
      LEFT JOIN pending_review pr ON pr.tour_id = s.tour_id
      LEFT JOIN fact_draft fd ON fd.tour_id = s.tour_id
      LEFT JOIN silver_aa_internal.tour_reference_price rp ON rp.source_key = s.ckey
      LEFT JOIN agencies ag ON ag.published_tour_id = m.published_id
      LEFT JOIN agency_pages ap ON ap.tour_id = s.tour_id
      LEFT JOIN bk_plan bp ON bp.source_id = s.ckey
      LEFT JOIN bk_price bpr ON bpr.source_id = s.ckey
      LEFT JOIN bk_assort ba ON ba.source_id = s.ckey
),
scored AS (
    -- The completeness score of the S313 design (README section 2.3): the share of the 20 "required" items present.
    SELECT t.*,
           ((f_itinerary)::int + (f_overview)::int + (f_highlights_src OR g_highlights)::int + (f_inclusions)::int
            + (f_exclusions)::int + (f_duration)::int + (f_group_size)::int + (f_best_time)::int
            + (f_price_raw OR ref_price)::int + (f_country)::int + (f_supplier)::int + (live)::int
            + (g_seo_meta)::int + (seo_ctx AND NOT seo_ctx_expired)::int + (photo_n > 0)::int
            + (has_cover_kind)::int + (COALESCE(build_status, '') = 'ok')::int + (atom_n > 0)::int
            + (bk_plan)::int + (bk_from_price)::int) * 5 AS score
      FROM t
)
"""

# Per-country counts of every item. "n" is the tour count; every other column counts tours where the item holds.
ITEMS = """
    count(*) AS n,
    count(*) FILTER (WHERE live) AS live,
    count(*) FILTER (WHERE has_master AND NOT live) AS master_not_live,
    count(*) FILTER (WHERE NOT has_master) AS never_published,
    count(*) FILTER (WHERE entry_origin = 'manual') AS hand_made,
    count(*) FILTER (WHERE lifecycle_stage <> 'active') AS phasing_out_or_retired,
    count(*) FILTER (WHERE f_itinerary) AS src_itinerary,
    count(*) FILTER (WHERE f_overview) AS src_overview,
    count(*) FILTER (WHERE f_highlights_src) AS src_highlights,
    count(*) FILTER (WHERE f_inclusions) AS src_inclusions,
    count(*) FILTER (WHERE f_exclusions) AS src_exclusions,
    count(*) FILTER (WHERE f_duration) AS src_duration,
    count(*) FILTER (WHERE f_group_size) AS src_group_size,
    count(*) FILTER (WHERE f_best_time) AS src_best_time,
    count(*) FILTER (WHERE f_price_raw) AS src_price_text,
    count(*) FILTER (WHERE f_links) AS src_links,
    count(*) FILTER (WHERE f_activities) AS src_activities,
    count(*) FILTER (WHERE f_country_unresolved) AS country_unresolved,
    count(*) FILTER (WHERE f_supplier) AS supplier_linked,
    count(*) FILTER (WHERE f_provider_text AND NOT f_supplier) AS supplier_text_only,
    count(*) FILTER (WHERE f_sku) AS sku,
    count(*) FILTER (WHERE live AND g_overview) AS gen_overview,
    count(*) FILTER (WHERE live AND g_highlights) AS gen_highlights,
    count(*) FILTER (WHERE live AND g_itinerary) AS gen_itinerary,
    count(*) FILTER (WHERE live AND g_card) AS gen_card_text,
    count(*) FILTER (WHERE live AND g_seo_meta) AS gen_seo_title_meta,
    count(*) FILTER (WHERE live AND g_human_lock) AS human_locked,
    count(*) FILTER (WHERE live AND stale_text) AS stale_facts_after_publish,
    count(*) FILTER (WHERE seo_ctx) AS seo_context,
    count(*) FILTER (WHERE seo_ctx_expired) AS seo_context_expired,
    count(*) FILTER (WHERE seo_paa) AS seo_people_also_ask,
    count(*) FILTER (WHERE photo_n > 0) AS photo_any,
    count(*) FILTER (WHERE has_cover_kind) AS photo_cover_chosen,
    count(*) FILTER (WHERE body_n > 0) AS photo_body,
    count(*) FILTER (WHERE placed_photo_n > 0) AS photo_with_place,
    count(*) FILTER (WHERE licence_unknown_n > 0) AS photo_licence_unknown,
    count(*) FILTER (WHERE no_reuse_n > 0) AS photo_no_reuse,
    count(*) FILTER (WHERE expired_photo_n > 0) AS photo_licence_expired,
    count(*) FILTER (WHERE build_status = 'ok') AS places_built_ok,
    count(*) FILTER (WHERE build_status IN ('partial', 'failed', 'pending')) AS places_build_not_ok,
    count(*) FILTER (WHERE build_status IS NULL) AS places_never_built,
    count(*) FILTER (WHERE place_unlinked_n > 0) AS places_unlinked,
    count(*) FILTER (WHERE place_no_card_n > 0) AS places_without_card,
    count(*) FILTER (WHERE atom_n > 0) AS atoms,
    count(*) FILTER (WHERE live AND stale_atoms) AS atoms_older_than_publish,
    count(*) FILTER (WHERE pending_review_n > 0) AS review_pending,
    count(*) FILTER (WHERE policy_held) AS policy_held,
    count(*) FILTER (WHERE fact_draft_open) AS fact_draft_open,
    count(*) FILTER (WHERE ref_price) AS reference_price,
    count(*) FILTER (WHERE ref_price_needs_review) AS reference_price_needs_review,
    count(*) FILTER (WHERE agency_n > 0) AS picked_by_agency,
    count(*) FILTER (WHERE agency_page_n > 0) AS agency_web_page,
    count(*) FILTER (WHERE bk_plan) AS booking_trip_plan,
    count(*) FILTER (WHERE bk_sellable) AS booking_sellable,
    count(*) FILTER (WHERE bk_from_price) AS booking_from_price,
    count(*) FILTER (WHERE bk_allow_agencies > 0) AS booking_agency_allow_rule,
    count(*) FILTER (WHERE bk_deny_agencies > 0) AS booking_agency_deny_rule,
    round(avg(score)) AS score_avg,
    percentile_disc(0.5) WITHIN GROUP (ORDER BY score) AS score_median
"""

QUERIES = {
    # Sanity: the catalogue key every app uses (raw_tours.source_key, catalog._live_tour) equals the group key the
    # content workspace impact box uses; a non-zero "differs" means the Booking / geo joins below may miss rows.
    "key_check": f"""
        SELECT count(*) AS active_sources,
               count(*) FILTER (WHERE rt.source_key IS NULL) AS no_source_key,
               count(*) FILTER (WHERE rt.source_key IS DISTINCT FROM {KEY}) AS differs
          FROM silver_aa_internal.raw_tours rt
         WHERE rt.tenant_id = '{MASTER}'::uuid AND rt.source_status = 'active' AND rt.deleted_at IS NULL""",
    "by_country": TOUR_CTE + f"SELECT iso2, {ITEMS} FROM scored GROUP BY iso2 ORDER BY iso2",
    "total": TOUR_CTE + f"SELECT {ITEMS} FROM scored",
    # Score distribution in tens (0, 10, ..., 100) per country: how many tours sit in each band.
    "score_bands": TOUR_CTE + """
        SELECT iso2, (score / 10) * 10 AS band, count(*) AS n
          FROM scored GROUP BY iso2, band ORDER BY iso2, band""",
    # Pipeline state of the active source tours (where a not-live tour is stuck).
    "pipeline_state": TOUR_CTE + """
        SELECT iso2, pipeline_status, review_status, count(*) AS n
          FROM scored WHERE NOT live GROUP BY iso2, pipeline_status, review_status ORDER BY iso2, n DESC""",
    # Photo count per live tour: quartiles per country.
    "photo_quartiles": TOUR_CTE + """
        SELECT iso2, count(*) AS live_tours,
               percentile_disc(0.25) WITHIN GROUP (ORDER BY photo_n) AS p25,
               percentile_disc(0.5) WITHIN GROUP (ORDER BY photo_n) AS p50,
               percentile_disc(0.75) WITHIN GROUP (ORDER BY photo_n) AS p75,
               max(photo_n) AS max
          FROM scored WHERE live GROUP BY iso2 ORDER BY iso2""",
    # Same name + same country more than once among the active source tours (CON-44 duplicates): groups and tours.
    "duplicate_names": f"""
        WITH a AS (
            SELECT COALESCE(rt.country_iso2, '??') AS iso2, lower(btrim(rt.src_name)) AS nm
              FROM silver_aa_internal.raw_tours rt
             WHERE rt.tenant_id = '{MASTER}'::uuid AND rt.source_status = 'active' AND rt.deleted_at IS NULL)
        SELECT iso2, count(*) AS groups, sum(c) AS tours
          FROM (SELECT iso2, nm, count(*) AS c FROM a GROUP BY iso2, nm HAVING count(*) > 1) d
         GROUP BY iso2 ORDER BY iso2""",
    # Photos not usable yet, per Drive country label (free text of the sync, CON-44 section 3.1).
    "photo_status_by_country": """
        SELECT country, status, (tour_id IS NOT NULL) AS on_tour, (destination_id IS NOT NULL) AS on_place,
               count(*) AS n
          FROM shared.place_photo GROUP BY country, status, on_tour, on_place ORDER BY country, status""",
    # Trashed source tours per country (the CIS trash, CON-44 "chỉ khớp bản trong thùng rác").
    "trashed": f"""
        SELECT COALESCE(country_iso2, '??') AS iso2, count(*) AS n
          FROM silver_aa_internal.raw_tours
         WHERE tenant_id = '{MASTER}'::uuid AND (source_status = 'trashed' OR deleted_at IS NOT NULL)
         GROUP BY 1 ORDER BY 1""",
    # Booking trip plans whose CIS key has no active source tour any more (orphans on the Booking side).
    "booking_orphan_keys": f"""
        SELECT count(*) AS plans, count(*) FILTER (WHERE k.sellable) AS sellable
          FROM booking.v_ops_trip_plan_keys k
         WHERE k.source_system = 'cis'
           AND NOT EXISTS (SELECT 1 FROM silver_aa_internal.raw_tours rt
                            WHERE COALESCE(rt.source_key, {KEY}) = k.source_id AND rt.source_status = 'active' AND rt.deleted_at IS NULL)""",
    # S314: one row per tour (catalogue key, no name) with its score and the required items that are missing.
    "per_tour": TOUR_CTE + """
        SELECT ckey, iso2, live, score, array_to_string(ARRAY_REMOVE(ARRAY[
                 CASE WHEN NOT f_itinerary THEN 'itinerary' END, CASE WHEN NOT f_overview THEN 'overview' END,
                 CASE WHEN NOT (f_highlights_src OR g_highlights) THEN 'highlights' END,
                 CASE WHEN NOT f_inclusions THEN 'inclusions' END, CASE WHEN NOT f_exclusions THEN 'exclusions' END,
                 CASE WHEN NOT f_duration THEN 'duration' END, CASE WHEN NOT f_group_size THEN 'group_size' END,
                 CASE WHEN NOT f_best_time THEN 'season' END,
                 CASE WHEN NOT (f_price_raw OR ref_price) THEN 'price_text' END,
                 CASE WHEN NOT f_country THEN 'country' END, CASE WHEN NOT f_supplier THEN 'supplier' END,
                 CASE WHEN NOT live THEN 'published' END, CASE WHEN NOT g_seo_meta THEN 'seo_meta' END,
                 CASE WHEN NOT (seo_ctx AND NOT seo_ctx_expired) THEN 'seo_context' END,
                 CASE WHEN photo_n = 0 THEN 'photo' END, CASE WHEN NOT has_cover_kind THEN 'cover' END,
                 CASE WHEN COALESCE(build_status, '') <> 'ok' THEN 'places' END,
                 CASE WHEN atom_n = 0 THEN 'atoms' END, CASE WHEN NOT bk_plan THEN 'trip_plan' END,
                 CASE WHEN NOT bk_from_price THEN 'from_price' END], NULL), ' ') AS missing
          FROM scored ORDER BY iso2, score, ckey""",
}


async def main() -> None:
    kwargs = {}
    if (os.environ.get("DB_SSL") or "require").strip().lower() != "disable":   # "disable" only for a local check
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
