"""AA-1405 S312: read-only counts on booking.audit_logs (no row content, no personal data).

Answers: have any rule decisions (auto-accepts on the suppliers' full confirmation) happened on Dev since the code
deploy, and did each carry the marker? Run inside the Booking api container (DATABASE_URL = the booking role, which
holds SELECT on booking.audit_logs); prints one JSON line.
"""
import datetime
import asyncio
import json
import os

import asyncpg

SQL = """
SELECT
  count(*) FILTER (WHERE after ->> 'auto_rule' IS NOT NULL)                                   AS marked_all_time,
  count(*) FILTER (WHERE action = 'b2b_line.accepted' AND actor_ref = 'system:supplier_confirmation') AS auto_accepts_all_time,
  count(*) FILTER (WHERE action = 'b2b_line.accepted' AND actor_ref = 'system:supplier_confirmation'
                     AND created_at >= $1::timestamptz)                                        AS auto_accepts_since_deploy,
  count(*) FILTER (WHERE action = 'b2b_line.accepted' AND actor_ref = 'system:supplier_confirmation'
                     AND created_at >= $1::timestamptz AND after ->> 'auto_rule' IS NULL)      AS unmarked_since_deploy,
  max(created_at) FILTER (WHERE action = 'b2b_line.accepted' AND actor_ref = 'system:supplier_confirmation') AS last_auto_accept_at
FROM booking.audit_logs
"""


async def main() -> None:
    # 5823dfc8 (AA-Booking #475) rollout completed on 11/12/2026; this cut-off is the evening of that day, UTC.
    since = datetime.datetime.fromisoformat(os.environ.get("SINCE", "2026-12-11T12:00:00+00:00"))
    conn = await asyncpg.connect(os.environ["DATABASE_URL"])
    try:
        row = await conn.fetchrow(SQL, since)
    finally:
        await conn.close()
    out = {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in dict(row).items()}
    out["since"] = since
    print(json.dumps(out, default=str))


asyncio.run(main())
