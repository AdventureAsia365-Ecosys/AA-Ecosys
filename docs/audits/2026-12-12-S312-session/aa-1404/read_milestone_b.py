"""S312 (AA-1404 / AA-1409) milestone B, READ-ONLY, counts only. Run as the CIS container's DATABASE_URL (cis_app).

Complements the API evidence (live-report.json): the API does not show `assigned_by` (system vs a person) nor the
reminder bell row of the daily tick. Table/column names from docs/architecture/db-schema-reference.md (CIS 537).
Prints one JSON line per query. No writes (read-only transaction).
"""
import asyncio
import json
import os
import ssl

import asyncpg

MASTER = "00000000-0000-0000-0000-000000000001"
POLICY = """coalesce(rq.escalate_detail @> '[{"check_id": "policy:elephant_riding"}]'::jsonb, false)"""

QUERIES = {
    # 1. pending policy rows by holder class and who assigned them (expected: only content_writer/system, 0 late)
    "policy_by_holder": f"""
        SELECT CASE WHEN rq.assigned_to IS NULL THEN 'unassigned'
                    WHEN au.is_business_owner THEN 'business_owner'
                    WHEN au.custom_role = 'custom_content_writer' THEN 'content_writer'
                    ELSE coalesce(au.custom_role, au.role::text) END AS holder,
               CASE WHEN rq.assigned_by = 'system:auto_assign' THEN 'system'
                    WHEN rq.assigned_by LIKE 'admin:%' THEN 'person' ELSE coalesce(rq.assigned_by, '-') END AS assigned_by,
               count(*) AS n, count(*) FILTER (WHERE rq.due_at < now()) AS late, min(rq.due_at) AS min_due
          FROM silver_aa_internal.review_queue rq
          LEFT JOIN shared.admin_users au ON au.id = rq.assigned_to
         WHERE rq.tenant_id = '{MASTER}' AND rq.review_status = 'pending' AND rq.generated_content_id IS NOT NULL
           AND {POLICY}
         GROUP BY 1, 2 ORDER BY 1, 2""",
    # 2. hand assignments (a person assigned) of every pending master row, policy or not (before = after: compare
    #    with the S311 baseline; expected unchanged by the pass)
    "hand_assignments": f"""
        SELECT ({POLICY}) AS is_policy, count(*) AS n
          FROM silver_aa_internal.review_queue rq
         WHERE rq.tenant_id = '{MASTER}' AND rq.review_status = 'pending' AND rq.assigned_by LIKE 'admin:%'
         GROUP BY 1""",
    # 3. the move's audit rows: one per row, reason policy_reword, actor system:auto_assign
    "move_audit": """
        SELECT action, details->>'reason' AS reason, count(*) AS n, count(DISTINCT resource_id) AS distinct_rows,
               min(created_at) AS first_at, max(created_at) AS last_at
          FROM acp_shared.audit_log
         WHERE actor = 'system:auto_assign' AND action IN ('review.assigned', 'review.unassigned')
           AND created_at > '2026-12-11'
         GROUP BY 1, 2 ORDER BY 1, 2""",
    # 4. the reminder bell rows of the last ticks: open / late / due_today per row (expected 24 open = policy=none)
    "reminders": """
        SELECT payload->>'day' AS day, (payload->>'open')::int AS open, (payload->>'late')::int AS late,
               (payload->>'due_today')::int AS due_today, created_at
          FROM shared.notifications
         WHERE event_type = 'review.assignment.reminder' AND created_at > '2026-12-10'
         ORDER BY created_at""",
    # 5. AA-1409: rows closed by the job, and the audit trail (expected 0 while expire_live_days = 0)
    "expire_rows": """
        SELECT review_status::text AS status, count(*) AS n FROM silver_aa_internal.review_queue
         WHERE reviewed_by = 'system:auto/review_expire_live' GROUP BY 1""",
    "expire_audit": """
        SELECT action, count(*) AS n FROM acp_shared.audit_log
         WHERE action IN ('review.expired', 'review.reopened', 'review.policy_reworded') GROUP BY 1""",
    # 6. pending master rows (all), for the before/after of the dry run (expected 69 = 45 policy + 24 other)
    "pending_counts": f"""
        SELECT ({POLICY}) AS is_policy, count(*) AS n
          FROM silver_aa_internal.review_queue rq
         WHERE rq.tenant_id = '{MASTER}' AND rq.review_status = 'pending' GROUP BY 1""",
}


async def main() -> None:
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    con = await asyncpg.connect(os.environ["DATABASE_URL"], ssl=ctx)
    try:
        async with con.transaction(readonly=True):
            for name, sql in QUERIES.items():
                rows = await con.fetch(sql)
                print(json.dumps({"q": name, "rows": [dict(r) for r in rows]}, default=str))
    finally:
        await con.close()


asyncio.run(main())
