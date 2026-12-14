"""Job table state for the session snapshot (AA-1418). Read-only, no cost; runs INSIDE an app container.

tools/session/snapshot.py --live runs it through tools/ecs/ecsx.sh (orchestrator only), once per job table, in the
container whose own DATABASE_URL may read that table (root ADR 0003a: each owner one job table):

    JOB_TABLE=shared.job   on aa-cis-dev-api      (cis_app; also counts open rerun waves, shared.rerun_wave)
    JOB_TABLE=booking.job  on aa-booking-dev-api  (booking)
    JOB_TABLE=crm.job      on aa-crm-dev-api      (crm_app)

Prints one line per table, parsed by snapshot.py (no time filter: a job stuck for days counts too):

    JOBS <table> queued=<n> running=<n> kinds=[<kind>:<status>=<n>, ...]
    WAVES open=<n>                                             (shared.job only)

Reads only kind and status (no payload, no actor, no tenant data). Columns: docs/architecture/db-schema-reference.md
(`shared.job`, `booking.job`, `crm.job`: kind text, status text; `shared.rerun_wave`: status text).
"""
from __future__ import annotations

import asyncio
import os
import sys

TABLES = ("shared.job", "booking.job", "crm.job")
COUNT_SQL = ("SELECT kind, status, count(*) AS n FROM {table} WHERE status IN ('queued', 'running') "
             "GROUP BY kind, status ORDER BY kind, status")
WAVES_SQL = "SELECT count(*) AS n FROM shared.rerun_wave WHERE status = 'open'"


def table_from_env(env: dict | None = None) -> str:
    """The table to read; only the three job tables are accepted (the name goes into SQL text)."""
    table = (os.environ if env is None else env).get("JOB_TABLE", "").strip()
    if table not in TABLES:
        raise SystemExit(f"JOB_TABLE must be one of {', '.join(TABLES)}, got {table!r}")
    return table


def jobs_line(table: str, rows: list[dict]) -> str:
    queued = sum(int(r["n"]) for r in rows if r["status"] == "queued")
    running = sum(int(r["n"]) for r in rows if r["status"] == "running")
    kinds = ", ".join(f"{r['kind']}:{r['status']}={int(r['n'])}" for r in rows)
    return f"JOBS {table} queued={queued} running={running}" + (f" kinds=[{kinds}]" if kinds else "")


async def main() -> None:
    import asyncpg  # in the container only: the offline tests import this module without it

    table = table_from_env()
    c = await asyncpg.connect(os.environ["DATABASE_URL"], ssl="require")
    try:
        rows = [dict(r) for r in await c.fetch(COUNT_SQL.format(table=table))]
        print(jobs_line(table, rows), flush=True)
        if table == "shared.job":
            print(f"WAVES open={int(await c.fetchval(WAVES_SQL))}", flush=True)
    finally:
        await c.close()


if __name__ == "__main__":
    asyncio.run(main())
    sys.exit(0)
