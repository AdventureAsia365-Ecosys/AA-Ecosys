"""S300 lane lc8 (OC-030 / OC-031 / OC-032 / OC-003): November 2026 AWS bills as stored by the CIS job
aws_bill_refresh (AA-1197) and the LLM cost ledger of November, for the ledger-vs-invoice reconcile. READ-ONLY.

Run (orchestrator): tools/ecs/ecsx.sh .tmp-session/S300/lc8/lc8_bills_ledger.py      (aa-cis-dev-api, login cis_app)
Output: lines "LC8 <section> <json>" on stdout. Aggregates only: no tenant, actor, prompt, tour or row value; every
12-digit run (an AWS account ID) is replaced by <acct> before printing (the root repo is public).
"""
import asyncio
import json
import os
import re
from datetime import date, datetime
from decimal import Decimal

import asyncpg

ACCT = re.compile(r"(?<!\d)\d{12}(?!\d)")
M_FROM = date(2026, 8, 1)
NOV, DEC = date(2026, 11, 1), date(2026, 12, 1)
OCT = date(2026, 10, 1)


def conv(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (date, datetime)):
        return v.isoformat()
    return v


def out(section, rows):
    data = [{k: conv(v) for k, v in dict(r).items()} for r in rows]
    text = json.dumps(data, default=str)
    print(f"LC8 {section} {ACCT.sub('<acct>', text)}", flush=True)


async def q(conn, section, sql, *args):
    try:
        out(section, await conn.fetch(sql, *args))
    except Exception as exc:  # one failing section must not hide the others
        print(f"LC8 {section} ERROR {type(exc).__name__}: {ACCT.sub('<acct>', str(exc))[:200]}", flush=True)


async def main():
    conn = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require",
                                 server_settings={"application_name": "cis-exec-s300-lc8"})
    await conn.execute("SET default_transaction_read_only = on")
    print(f"LC8 header {json.dumps({'at_utc': datetime.utcnow().isoformat(timespec='seconds')})}", flush=True)

    # A. Every stored bill revision Aug..Dec, per account (infra = acc2, llm_serving = acc1, llm_fallback = acc3,
    #    management = acc4).
    await q(conn, "bill_month", """
        SELECT account_key, month, revision, status, estimated, round(unblended_total, 4) AS unblended,
               round(net_unblended_total, 4) AS net_unblended, round(tax_total, 4) AS tax,
               round(credit_total, 4) AS credit, round(refund_total, 4) AS refund,
               round(marketplace_total, 4) AS marketplace, fetched_at, final_at, closed_at
          FROM shared.aws_bill_month
         WHERE month >= $1
         ORDER BY month, account_key, revision""", M_FROM)

    # B. Lines of the latest revision for October and November, every account.
    await q(conn, "bill_line", """
        WITH latest AS (
            SELECT DISTINCT ON (account_key, month) bill_id, account_key, month
              FROM shared.aws_bill_month WHERE month IN ($1, $2)
             ORDER BY account_key, month, revision DESC)
        SELECT l.account_key, l.month, b.dimension, b.service, b.billing_entity, b.record_type,
               round(b.unblended, 4) AS unblended, round(b.net_unblended, 4) AS net_unblended, b.estimated
          FROM latest l JOIN shared.aws_bill_line b ON b.bill_id = l.bill_id
         WHERE abs(b.unblended) >= 0.005 OR abs(b.net_unblended) >= 0.005
         ORDER BY l.account_key, l.month, b.dimension, b.unblended DESC""", OCT, NOV)

    # C. The bill refresh job: last runs (status, timing, cost); the error text is truncated and scrubbed.
    await q(conn, "bill_jobs", """
        SELECT status, created_at, started_at, finished_at, round(cost_usd, 4) AS cost_usd,
               payload ->> 'trigger' AS trigger, left(coalesce(error, ''), 160) AS error
          FROM shared.job WHERE kind = 'aws_bill_refresh'
         ORDER BY created_at DESC LIMIT 6""")

    # D. Ledger coverage: rolled-up days in llm_call_daily (those days are no longer in llm_call_log).
    await q(conn, "ledger_daily_cover", """
        SELECT min(day) AS first_day, max(day) AS last_day, count(DISTINCT day) AS days,
               round(sum(cost_usd)::numeric, 4) AS usd
          FROM shared.llm_call_daily WHERE day >= $1 AND day < $2""", OCT, DEC)

    # E. Ledger by month x provider x account x connection (log rows; rolled days added from llm_call_daily with
    #    connection '(rolled-up)'). Shadow and not-ok calls split out: they are billed by the provider too.
    await q(conn, "ledger_provider", """
        SELECT to_char(date_trunc('month', created_at AT TIME ZONE 'UTC'), 'YYYY-MM') AS month,
               coalesce(provider, '?') AS provider, coalesce(account, '-') AS account,
               coalesce(connection_key, '-') AS connection_key, role,
               count(*) AS calls, round(coalesce(sum(cost_usd), 0), 4) AS usd,
               count(*) FILTER (WHERE cost_usd IS NULL) AS unpriced,
               count(*) FILTER (WHERE coalesce(is_shadow, false)) AS shadow_calls,
               round(coalesce(sum(cost_usd) FILTER (WHERE coalesce(is_shadow, false)), 0), 4) AS shadow_usd,
               count(*) FILTER (WHERE coalesce(status, 'ok') <> 'ok') AS not_ok,
               count(*) FILTER (WHERE pricing_mode LIKE 'estimate%') AS estimate_priced
          FROM shared.llm_call_log
         WHERE created_at >= ($1::date::timestamp AT TIME ZONE 'UTC') AND created_at < ($2::date::timestamp AT TIME ZONE 'UTC')
         GROUP BY 1, 2, 3, 4, 5 ORDER BY 1, 7 DESC""", OCT, DEC)
    await q(conn, "ledger_provider_rolled", """
        SELECT to_char(date_trunc('month', day), 'YYYY-MM') AS month, coalesce(provider, '?') AS provider,
               coalesce(account, '-') AS account, role, sum(calls)::bigint AS calls,
               round(sum(cost_usd)::numeric, 4) AS usd
          FROM shared.llm_call_daily WHERE day >= $1 AND day < $2
         GROUP BY 1, 2, 3, 4 ORDER BY 1, 6 DESC""", OCT, DEC)

    # F. Bedrock rows by account x model, November (compares with the per-model bill lines of acc1 / acc3).
    await q(conn, "ledger_bedrock_model", """
        SELECT coalesce(account, '-') AS account, model, count(*) AS calls,
               round(coalesce(sum(cost_usd), 0), 4) AS usd,
               sum(coalesce(tokens_in, 0))::bigint AS tokens_in, sum(coalesce(tokens_out, 0))::bigint AS tokens_out,
               sum(coalesce(cache_read_tokens, 0))::bigint AS cache_read, sum(coalesce(cache_write_tokens, 0))::bigint AS cache_write
          FROM shared.llm_call_log
         WHERE created_at >= ($1::date::timestamp AT TIME ZONE 'UTC') AND created_at < ($2::date::timestamp AT TIME ZONE 'UTC')
           AND (provider ILIKE '%bedrock%' OR account IN ('acc1', 'acc2', 'acc3'))
         GROUP BY 1, 2 ORDER BY 1, 4 DESC""", NOV, DEC)

    # G. Bedrock / every provider by UTC day, November (daily shape for the CE comparison).
    await q(conn, "ledger_day_provider", """
        SELECT (created_at AT TIME ZONE 'UTC')::date AS day, coalesce(provider, '?') AS provider,
               coalesce(account, '-') AS account, count(*) AS calls, round(coalesce(sum(cost_usd), 0), 4) AS usd
          FROM shared.llm_call_log
         WHERE created_at >= ($1::date::timestamp AT TIME ZONE 'UTC') AND created_at < ($2::date::timestamp AT TIME ZONE 'UTC')
         GROUP BY 1, 2, 3 ORDER BY 1, 5 DESC""", NOV, DEC)

    # H. The nightly ledger-vs-provider check (llm_cost_reconcile, AA-1026 D6), November, per connection.
    await q(conn, "reconcile_nov", """
        SELECT connection_key, source, status, count(*) AS days, min(day) AS first_day, max(day) AS last_day,
               round(sum(logged_usd), 4) AS logged_usd, sum(logged_calls) AS logged_calls,
               round(sum(provider_usd), 4) AS provider_usd, round(sum(diff_usd), 4) AS diff_usd,
               max(abs(diff_pct)) AS max_abs_diff_pct, max(checked_at) AS last_checked
          FROM shared.llm_cost_reconcile WHERE day >= $1 AND day < $2
         GROUP BY 1, 2, 3 ORDER BY 1, 2, 3""", NOV, DEC)
    await q(conn, "reconcile_cover", """
        SELECT min(day) AS first_day, max(day) AS last_day, count(*) AS rows, max(checked_at) AS last_checked
          FROM shared.llm_cost_reconcile""")
    # Keys of details only (the values may carry provider text); one sample of keys per source.
    await q(conn, "reconcile_detail_keys", """
        SELECT source, status, array_agg(DISTINCT k ORDER BY k) AS keys
          FROM shared.llm_cost_reconcile, jsonb_object_keys(details) AS k
         WHERE day >= $1 AND day < $2 GROUP BY 1, 2""", NOV, DEC)
    await q(conn, "reconcile_mismatch_days", """
        SELECT connection_key, source, day, status, round(logged_usd, 4) AS logged_usd,
               round(provider_usd, 4) AS provider_usd, round(diff_usd, 4) AS diff_usd, diff_pct
          FROM shared.llm_cost_reconcile
         WHERE day >= $1 AND day < $2 AND status IN ('mismatch', 'error')
         ORDER BY abs(coalesce(diff_usd, 0)) DESC LIMIT 25""", NOV, DEC)

    # I. The connection registry (no account ID column, no secret name).
    await q(conn, "connections", """
        SELECT connection_key, kind, auth_mode, label, data_scope, enabled, monthly_budget_usd
          FROM shared.llm_provider_connection ORDER BY connection_key""")

    # J. Non-LLM paid data calls outside the LLM ledger (finding P8 of S265): DataForSEO and the geocoder.
    await q(conn, "dfs_month", """
        SELECT to_char(date_trunc('month', created_at AT TIME ZONE 'UTC'), 'YYYY-MM') AS month, endpoint,
               count(*) AS calls, count(*) FILTER (WHERE cache_hit) AS cache_hits,
               round(coalesce(sum(cost_usd), 0), 4) AS usd
          FROM shared.dfs_call_log
         WHERE created_at >= ($1::date::timestamp AT TIME ZONE 'UTC') AND created_at < ($2::date::timestamp AT TIME ZONE 'UTC')
         GROUP BY 1, 2 ORDER BY 1, 5 DESC""", OCT, DEC)
    await q(conn, "geocode_month", """
        SELECT to_char(date_trunc('month', called_at AT TIME ZONE 'UTC'), 'YYYY-MM') AS month, provider, endpoint,
               count(*) AS rows, sum(requests) AS requests, round(sum(cost_usd), 4) AS usd
          FROM geo.geocode_call
         WHERE called_at >= ($1::date::timestamp AT TIME ZONE 'UTC') AND called_at < ($2::date::timestamp AT TIME ZONE 'UTC')
         GROUP BY 1, 2, 3 ORDER BY 1, 6 DESC""", OCT, DEC)

    # K. Published tours (unit cost), same rule as tools/finops/collect_month.py.
    await q(conn, "published_tours", """
        SELECT count(*) FILTER (WHERE published_at >= ($1::date::timestamp AT TIME ZONE 'UTC')
                                  AND published_at < ($2::date::timestamp AT TIME ZONE 'UTC')) AS published_nov,
               count(*) FILTER (WHERE deleted_at IS NULL) AS live_now
          FROM gold_aa_internal.published_tours""", NOV, DEC)
    await conn.close()


asyncio.run(main())
