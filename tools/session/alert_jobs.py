"""Ops alert e-mail jobs for the session snapshot (AA-1454). Read-only, no cost; runs INSIDE the CIS api container.

tools/session/snapshot.py runs it through tools/ecs/ecsx.sh for the alert-mail line of its `alerts` section (with the
live flag, orchestrator only), on aa-cis-dev-api, whose own DATABASE_URL (cis_app) reads shared.job:

    ALERTS_SINCE=<ISO time, UTC>   the window start (the previous session close)

Prints one line, parsed by snapshot.py:

    ALERTJOBS since=<ISO> total=<n> failed=<n> templates=[<template>:<status>=<n>, ...]

Reads only the payload's `template` name, the status and a count of the `ops_alert_email` jobs created since then: no
recipient, no message, no other payload field (the `test` template carries who asked for it). Columns:
docs/architecture/db-schema-reference.md (`shared.job`: kind text, status text, payload jsonb, created_at timestamptz);
the templates: CIS services/jobs/ops_alert_email_job.py.
"""
from __future__ import annotations

import asyncio
import os
import re
import sys
from datetime import datetime, timezone

KIND = "ops_alert_email"
COUNT_SQL = ("SELECT payload->>'template' AS template, status, count(*) AS n FROM shared.job "
             "WHERE kind = $1 AND created_at >= $2 GROUP BY 1, 2 ORDER BY 1, 2")
SAFE_NAME = re.compile(r"^[a-z][a-z0-9_]{0,60}$")


def since_from_env(env: dict | None = None) -> datetime:
    """ALERTS_SINCE as an aware datetime (naive = UTC); anything else stops the script."""
    raw = (os.environ if env is None else env).get("ALERTS_SINCE", "").strip()
    try:
        d = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        raise SystemExit(f"ALERTS_SINCE must be an ISO time, got {raw!r}") from None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def alert_jobs_line(since: datetime, rows: list[dict]) -> str:
    """The ALERTJOBS line; a template name that is not a plain identifier is printed as `other`."""
    total = sum(int(r["n"]) for r in rows)
    failed = sum(int(r["n"]) for r in rows if r["status"] == "failed")
    parts = []
    for r in rows:
        template = str(r.get("template") or "")
        template = template if SAFE_NAME.match(template) else "other"
        status = str(r["status"]) if SAFE_NAME.match(str(r["status"])) else "other"
        parts.append(f"{template}:{status}={int(r['n'])}")
    stamp = since.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"ALERTJOBS since={stamp} total={total} failed={failed}" + (f" templates=[{', '.join(parts)}]"
                                                                       if parts else "")


async def main() -> None:
    import asyncpg  # in the container only: the offline tests import this module without it

    since = since_from_env()
    c = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require")
    try:
        rows = [dict(r) for r in await c.fetch(COUNT_SQL, KIND, since)]
        print(alert_jobs_line(since, rows), flush=True)
    finally:
        await c.close()


if __name__ == "__main__":
    asyncio.run(main())
    sys.exit(0)
