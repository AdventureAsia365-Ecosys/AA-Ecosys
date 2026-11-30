"""S299 AA-1197: queue one aws_bill_refresh backfill job (July-November 2026) before the 02/12 organization move.

Runs inside the CIS api container (cwd /app). Writes one shared.job row through the app's own enqueue helper, then
waits up to 10 minutes for the worker to finish it and prints the job status and result summary (totals per account
and month only; no account ID). Cost: one Cost Explorer request pair per configured account (~0.08 USD).
"""
import asyncio
import json
import os
import ssl

import asyncpg

from services.jobs.aws_bill_refresh_job import KIND
from shared.jobs.queue import enqueue


async def main():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    pool = await asyncpg.create_pool(os.environ["DATABASE_URL"], ssl=ctx, min_size=1, max_size=2)
    try:
        job_id, created = await enqueue(
            pool, KIND, {"backfill": {"from": "2026-07", "to": "2026-11"}, "trigger": "manual",
                         "requested_by": "agent:S299"},
            idempotency_key="aws_bill_refresh:backfill:S299-2026-07-2026-11", max_attempts=1,
            created_by="agent:S299",
        )
        print(f"job {job_id} created={created}")
        for _ in range(60):
            row = await pool.fetchrow(
                "SELECT status, result, error, finished_at FROM shared.job WHERE id = $1::uuid", job_id)
            if row["finished_at"] is not None:
                break
            await asyncio.sleep(10)
        print(f"status={row['status']} error={(row['error'] or '')[:300]}")
        result = row["result"]
        if isinstance(result, str):
            result = json.loads(result)
        print(json.dumps(result, default=str)[:3000])
        rows = await pool.fetch(
            "SELECT account_key, to_char(month, 'YYYY-MM') AS m, revision, status, estimated, "
            "round(unblended_total::numeric, 2) AS total FROM shared.aws_bill_month ORDER BY 1, 2, 3"
        )
        for r in rows:
            print(f"bill {r['account_key']:<12} {r['m']} rev={r['revision']} {r['status']:<9} "
                  f"estimated={r['estimated']} total={r['total']}")
    finally:
        await pool.close()


asyncio.run(main())
