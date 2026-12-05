"""AI gateway status for the session-start block (skill aa-session, "Bắt đầu phiên" step 2). Read-only, no cost.

Runs inside the CIS api container through tools/ecs/ecsx.sh:
    tools/ecs/ecsx.sh tools/llm/gateway_status.py
Uses the container's DATABASE_URL (cis_app). Reads only configuration and ledger columns that carry no personal
data (shared.llm_provider_connection, shared.llm_model_deployment, shared.llm_route_config_version,
shared.llm_call_log: keys, states, timestamps, costs, status / error class); never a tenant id, actor or note, so
the pilot PII hook (.claude/hooks/pilot_pii_guard.py) accepts it. No LLM call, no write.

Prints, in order:
  - per connection: enabled, access_state, last probe, monthly cap, month-to-date spend (shadow calls excluded),
    calls in the last 24 h ok / error / expected refusals / circuit-open refusals;
  - per connection: enabled model deployments ok / access_denied / other, with the denied model keys;
  - the latest route control version (action, preset, time);
  - month-to-date spend over every connection;
  - the top 24 h error groups (stage, connection, error class), expected and circuit-open refusals left out;
  - the 24 h expected refusals (no access yet) by connection and model, on one line each;
  - the 24 h circuit-open refusals by connection, stage and the class that opened the circuit;
  - AA-1279: the vendor cost reports (Anthropic / OpenAI connections): "not connected" while no read-only admin key is
    named on the connection (shared.llm_connection_cost_policy.usage_secret_name: checked by name only, never read),
    else the month-to-date figure the vendor reported next to the ledger (shared.llm_cost_reconcile), and the credit
    left on the vendor's own figures (the newest recorded balance in shared.provider_credit_topup, plus later top-ups,
    minus what the vendor reported for the whole days after it; the CIS providers page also takes off the days the
    vendor has not reported yet, from the ledger).

Expected refusal (AA-900, S271 lane l11; the same rule as CIS shared/llm_client/expected_refusal.py): a refused row
with error class access_denied whose deployment's access_state is access_denied (its last probe found no access) on a
connection whose access_state is ok (the account answers). The routing already moves past such a model, so it is not
an error. An account-wide refusal (connection access_state not ok) or a model whose last probe answered still counts
as an error. Rows are only counted, never changed.

Circuit-open refusal (S275; the same rule as CIS shared/provider_circuit.py ``refusal_signal``): a refused row written
because a provider circuit was open, so nothing was sent (on 09/11 one Jev burst wrote 4,997 of them next to the 20
real failures that opened the circuit). The failures are rows of their own; the refusals are counted apart, never as
errors. Marked ``quality_signal.refusal = circuit_open`` since S275; older rows are matched by the refusal text
("... circuit open (<class>) until ...: nothing was sent to the provider").

S276 (lane l6): CIS LLM gateway rows of a deployment skipped behind an open circuit carry the same mark and, since
then, their connection (before, a model none of whose deployments was called wrote its refused row with a NULL
connection: never expected, always an error). Such a row of a model with no access yet matches both rules; it is
counted once, as circuit-open (nothing was sent), so the expected column keeps the real calls that were refused and
ok + err + expected + circuit-open adds up to the connection's 24 h rows.
"""
import asyncio
import os

# Keep in step with AA-CIS-App shared/llm_client/expected_refusal.py (expected_sql); ``l`` is the ledger row.
EXPECTED = """(l.status = 'refused' AND l.error_class = 'access_denied' AND EXISTS (
    SELECT 1 FROM shared.llm_model_deployment xr_d
      JOIN shared.llm_provider_connection xr_c ON xr_c.connection_key = xr_d.connection_key
     WHERE xr_d.connection_key = l.connection_key AND xr_d.model_key = l.model
       AND xr_d.access_state = 'access_denied' AND xr_c.access_state = 'ok'))"""

# Keep in step with AA-CIS-App shared/provider_circuit.py (REFUSAL_SIGNAL_KEY / REFUSAL_CIRCUIT_OPEN, refusal_text).
CIRCUIT = """(l.status = 'refused' AND (l.quality_signal ->> 'refusal' = 'circuit_open'
    OR l.quality_signal ->> 'error' LIKE '%circuit open (%nothing was sent to the provider'))"""
NOT_ERROR = f"({EXPECTED} OR {CIRCUIT})"
# S276: an expected refusal that is also a circuit-open refusal is counted as circuit-open only.
EXPECTED_SENT = f"({EXPECTED} AND NOT {CIRCUIT})"

CONNECTIONS_SQL = f"""
SELECT p.connection_key, p.enabled, p.access_state, p.last_probe_at, p.monthly_budget_usd,
       (SELECT coalesce(sum(l.cost_usd), 0) FROM shared.llm_call_log l
         WHERE l.connection_key = p.connection_key AND l.created_at >= date_trunc('month', now())
           AND coalesce(l.is_shadow, false) = false) AS mtd,
       (SELECT count(*) FILTER (WHERE coalesce(l.status, 'ok') = 'ok') FROM shared.llm_call_log l
         WHERE l.connection_key = p.connection_key AND l.created_at > now() - interval '24 hours') AS ok24,
       (SELECT count(*) FILTER (WHERE coalesce(l.status, 'ok') <> 'ok' AND NOT {NOT_ERROR}) FROM shared.llm_call_log l
         WHERE l.connection_key = p.connection_key AND l.created_at > now() - interval '24 hours') AS err24,
       (SELECT count(*) FILTER (WHERE {EXPECTED_SENT}) FROM shared.llm_call_log l
         WHERE l.connection_key = p.connection_key AND l.created_at > now() - interval '24 hours') AS exp24,
       (SELECT count(*) FILTER (WHERE {CIRCUIT}) FROM shared.llm_call_log l
         WHERE l.connection_key = p.connection_key AND l.created_at > now() - interval '24 hours') AS circ24
FROM shared.llm_provider_connection p
ORDER BY p.enabled DESC, p.connection_key
"""

DEPLOYMENTS_SQL = """
SELECT connection_key,
       count(*) FILTER (WHERE access_state = 'ok') AS ok,
       count(*) FILTER (WHERE access_state = 'access_denied') AS denied,
       count(*) FILTER (WHERE access_state NOT IN ('ok', 'access_denied')) AS other,
       string_agg(model_key, ',' ORDER BY model_key) FILTER (WHERE access_state = 'access_denied') AS denied_models
FROM shared.llm_model_deployment
WHERE enabled
GROUP BY 1 ORDER BY 1
"""

ROUTE_SQL = """
SELECT version, created_at, action, preset
FROM shared.llm_route_config_version
ORDER BY version DESC LIMIT 1
"""

MONTH_SQL = """
SELECT coalesce(sum(cost_usd), 0) FROM shared.llm_call_log
WHERE created_at >= date_trunc('month', now()) AND coalesce(is_shadow, false) = false
"""

ERRORS_SQL = f"""
SELECT l.stage, l.connection_key, l.error_class, count(*) AS n
FROM shared.llm_call_log l
WHERE l.created_at > now() - interval '24 hours' AND coalesce(l.status, 'ok') <> 'ok' AND NOT {NOT_ERROR}
GROUP BY 1, 2, 3 ORDER BY 4 DESC LIMIT 6
"""

EXPECTED_SQL = f"""
SELECT l.connection_key, l.model, count(*) AS n
FROM shared.llm_call_log l
WHERE l.created_at > now() - interval '24 hours' AND {EXPECTED_SENT}
GROUP BY 1, 2 ORDER BY 1, 2
"""

CIRCUIT_SQL = f"""
SELECT l.connection_key, l.stage, l.error_class, count(*) AS n
FROM shared.llm_call_log l
WHERE l.created_at > now() - interval '24 hours' AND {CIRCUIT}
GROUP BY 1, 2, 3 ORDER BY 4 DESC LIMIT 6
"""

# AA-1279: the vendor connections, whether a usage key is named, and this month's stored reconcile days.
VENDOR_SQL = """
SELECT p.connection_key, cp.usage_secret_name IS NOT NULL AS key_named,
       count(r.day) AS days, coalesce(sum(r.provider_usd), 0) AS vendor_mtd,
       coalesce(sum(r.logged_usd), 0) AS logged_mtd,
       (SELECT l.status FROM shared.llm_cost_reconcile l WHERE l.connection_key = p.connection_key
         ORDER BY l.day DESC LIMIT 1) AS last_status
FROM shared.llm_provider_connection p
LEFT JOIN shared.llm_connection_cost_policy cp ON cp.connection_key = p.connection_key
LEFT JOIN shared.llm_cost_reconcile r ON r.connection_key = p.connection_key
     AND r.day >= date_trunc('month', now())::date AND r.status IN ('ok', 'mismatch')
WHERE p.kind IN ('anthropic', 'openai')
GROUP BY p.connection_key, cp.usage_secret_name
ORDER BY p.connection_key
"""

# The credit anchor of each vendor connection (the newest balance check, else the first top-up), the top-ups after
# it, and the vendor's reported spend for the whole days after the anchor day.
CREDIT_SQL = """
WITH e AS (
    SELECT connection_key, kind, effective_at, amount_usd, id FROM shared.provider_credit_topup
     WHERE connection_key = ANY($1::text[])),
a AS (
    SELECT DISTINCT ON (connection_key) connection_key, effective_at, id FROM e
     ORDER BY connection_key, (kind = 'opening_balance') DESC,
              CASE WHEN kind = 'opening_balance' THEN effective_at END DESC NULLS LAST, effective_at, id)
SELECT a.connection_key, a.effective_at AS since,
       (SELECT sum(e.amount_usd) FROM e WHERE e.connection_key = a.connection_key
          AND (e.id = a.id OR (e.kind = 'topup' AND (e.effective_at, e.id) > (a.effective_at, a.id)))) AS recorded,
       (SELECT coalesce(sum(r.provider_usd), 0) FROM shared.llm_cost_reconcile r
         WHERE r.connection_key = a.connection_key AND r.day > (a.effective_at AT TIME ZONE 'UTC')::date
           AND r.status IN ('ok', 'mismatch')) AS vendor_spent
FROM a
"""


def vendor_line(r, credit) -> str:
    """One printed line of a vendor connection (pure)."""
    if not r["key_named"]:
        return f"  {r['connection_key']:<18} not connected (no read-only admin key named)"
    if not r["days"]:
        return f"  {r['connection_key']:<18} key named, no vendor day this month yet (last {r['last_status'] or '-'})"
    line = (f"  {r['connection_key']:<18} connected: vendor MTD {float(r['vendor_mtd']):.4f} USD vs ledger "
            f"{float(r['logged_mtd']):.4f} USD over {r['days']} day(s)")
    if credit and credit["recorded"] is not None:
        left = float(credit["recorded"]) - float(credit["vendor_spent"])
        line += f"; credit {left:.2f} USD left on vendor figures (recorded on {credit['since']:%d/%m})"
    return line


async def main() -> None:
    import asyncpg                     # in the container only: the offline tests import this module without it

    c = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require")
    try:
        print("== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)",
              flush=True)
        for r in await c.fetch(CONNECTIONS_SQL):
            cap = f"{r['monthly_budget_usd']:.0f}" if r["monthly_budget_usd"] is not None else "-"
            lp = r["last_probe_at"].strftime("%d/%m %H:%MZ") if r["last_probe_at"] else "-"
            print(f"  {r['connection_key']:<18} {'ON ' if r['enabled'] else 'off'} {r['access_state']:<14} "
                  f"probe {lp:<12} cap {cap:>5} USD  MTD {float(r['mtd']):.4f} USD  "
                  f"24h {r['ok24']} ok / {r['err24']} err / {r['exp24']} expected / {r['circ24']} circuit-open",
                  flush=True)

        print("== model deployments by connection (enabled only): ok / denied / other", flush=True)
        for r in await c.fetch(DEPLOYMENTS_SQL):
            denied = f"denied: {r['denied_models']}" if r["denied_models"] else ""
            print(f"  {r['connection_key']:<18} {r['ok']} ok / {r['denied']} denied / {r['other']} other  {denied}",
                  flush=True)

        v = await c.fetchrow(ROUTE_SQL)
        if v:
            preset = f", preset {v['preset']}" if v["preset"] else ""
            print(f"== route control: version {v['version']} ({v['action']}{preset}) {v['created_at']:%d/%m %H:%MZ}",
                  flush=True)
        else:
            print("== route control: no version", flush=True)

        total = await c.fetchval(MONTH_SQL)
        print(f"== spend this month (all connections, excl. shadow): {float(total):.4f} USD", flush=True)

        print("== top stages by 24h errors (expected and circuit-open refusals left out)", flush=True)
        for r in await c.fetch(ERRORS_SQL):
            print(f"  {r['stage']:<26} {r['connection_key'] or '-':<16} {r['error_class'] or '-':<18} {r['n']}",
                  flush=True)

        print("== 24h expected refusals (no access yet; the route moves on, not errors)", flush=True)
        for r in await c.fetch(EXPECTED_SQL):
            print(f"  {r['connection_key']:<18} {r['model']:<26} {r['n']}", flush=True)

        print("== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)", flush=True)
        for r in await c.fetch(CIRCUIT_SQL):
            print(f"  {r['connection_key'] or '-':<18} {r['stage']:<26} {r['error_class'] or '-':<18} {r['n']}",
                  flush=True)

        print("== vendor cost reports (read-only admin keys; credit on the vendor's own figures)", flush=True)
        vendors = await c.fetch(VENDOR_SQL)
        credits = {r["connection_key"]: r for r in await c.fetch(CREDIT_SQL, [v["connection_key"] for v in vendors])}
        for r in vendors:
            print(vendor_line(r, credits.get(r["connection_key"])), flush=True)
    finally:
        await c.close()


if __name__ == "__main__":
    asyncio.run(main())
