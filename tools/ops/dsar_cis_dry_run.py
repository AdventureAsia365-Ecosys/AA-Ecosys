"""DSAR runbook section 2 step 6 (and section 3 step 7, the verification): the CIS ``data_erasure`` DRY RUN for one
traveller, enqueued inside the CIS api container when no Cognito staff session is at hand.

Why this exists: the runbook's terminal path used the main admin secret with ``x-admin-role: admin``; since S303 the
CIS API refuses that pair with 403 ``staff_header_trust_disabled`` (the main secret no longer carries a staff role).
The usual path stays the admin page ``/admin/tenants/data-erasure`` (tab "Traveller (DSAR)") or a curl with a staff
ID token. For an orchestrated drill this script does what ``POST /admin/job-runner/erasure/run`` does for a DRY RUN:
the job's own ``validate_payload``, then ``enqueue`` on the job registry. It was used for the S312 drill (2026-12-12,
GL-20, job 135c9034).

What it writes: one ``shared.job`` row (kind ``data_erasure``, mode ``dry_run``), as the route does. It never builds an
apply: the payload has no ``mode`` other than ``dry_run`` and no approval fields, and it stops if the validated
payload is anything but a DRY RUN. The DRY RUN changes no other row.

What it prints: one ``{"enqueued": <job id>, ...}`` line, then (after the worker finishes, at most POLLS x POLL_SECONDS)
one line with the job id, status, ``blocked``, ``fingerprint``, ``fingerprint_version``, ``hash_stripped`` (a verify
run) and the per-table ``rows``. Never the subject hash and never the DRY RUN's salt: they stay in the job row (the
runbook's section 3 step 8 says how long), and every printed line is checked for both before it is printed.

How to run it (engineer on duty / orchestrator; ECS exec is not a subagent step), one line, the hash from the hidden
prompt of runbook section 2 step 2, never an address:
  tools/ecs/ecsx.sh tools/ops/dsar_cis_dry_run.py EMAIL_SHA256=<64 hex>
  tools/ecs/ecsx.sh tools/ops/dsar_cis_dry_run.py EMAIL_SHA256=<64 hex> VERIFY=true     (verification after an apply)
The container's DATABASE_URL is the CIS runtime login (cis_app), which may enqueue CIS jobs. DB_SSL=disable only for a
local database. Optional: CREATED_BY (default admin:dsar-cli), POLLS (default 60), POLL_SECONDS (default 5).

Exit codes: 0 the job succeeded and is not blocked; 1 it failed, was cancelled, is blocked or did not finish in time
(read it on the admin Jobs page); 2 a bad input (nothing was enqueued). Tests: tools/ops/test_dsar_cis_dry_run.py.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import sys
from typing import Any, Awaitable, Callable, Mapping, Optional

HEX64 = re.compile(r"^[0-9a-f]{64}$")
TERMINAL = ("succeeded", "failed", "cancelled")
DEFAULT_CREATED_BY = "admin:dsar-cli"
# The result keys that may be printed; anything else in the job result (the salt, the subject) is dropped.
PROJECTED = ("blocked", "fingerprint", "fingerprint_version", "hash_stripped", "rows")


class InputError(Exception):
    """A bad input; the message never holds the value that was given."""


def subject_hash(env: Mapping[str, str]) -> str:
    """The 64-hex subject hash from EMAIL_SHA256. The address itself is never accepted."""
    h = str(env.get("EMAIL_SHA256") or "").strip().lower()
    if not HEX64.match(h):
        raise InputError("EMAIL_SHA256 must be the 64-hex sha256 of the trimmed, lowercased address "
                         "(runbook section 2 step 2), never the address")
    return h


def flag(env: Mapping[str, str], name: str) -> bool:
    return str(env.get(name) or "").strip().lower() in ("1", "true", "yes")


def build_payload(h: str, verify: bool) -> dict[str, Any]:
    """The payload the route builds for a traveller DRY RUN (``dry_run`` true, no approval fields)."""
    payload: dict[str, Any] = {"subject": "traveller", "mode": "dry_run", "email_sha256": h}
    if verify:
        payload["verify"] = True
    return payload


def checked_dry_run(validated: Mapping[str, Any]) -> dict[str, Any]:
    """Stop unless the validated payload is still a traveller DRY RUN without approval fields."""
    p = dict(validated)
    if p.get("mode") != "dry_run" or p.get("subject") != "traveller":
        raise InputError("refused: this script only enqueues a traveller DRY RUN")
    if any(k in p for k in ("dry_run_job_id", "approved_fingerprint", "approved_by", "snapshot_id", "actor")):
        raise InputError("refused: approval fields belong to an apply, which this script never builds")
    return p


def projection(job_id: str, status: Optional[str], result: Any) -> dict[str, Any]:
    """The printable view of a finished job: id, status and the PROJECTED result keys only."""
    if isinstance(result, str):
        result = json.loads(result)
    res = result if isinstance(result, dict) else {}
    out: dict[str, Any] = {"id": str(job_id), "status": status}
    for k in PROJECTED:
        if k in res:
            out[k] = res[k]
    return out


def safe_line(obj: Any, secrets: list[str]) -> str:
    """JSON line of obj; refuses (without echoing the value) when it holds the hash or the salt."""
    line = json.dumps(obj, default=str, sort_keys=True)
    for s in secrets:
        if s and s in line:
            raise InputError("refused to print: the line holds the subject hash or the DRY RUN salt")
    return line


def exit_code(view: Mapping[str, Any]) -> int:
    return 0 if view.get("status") == "succeeded" and view.get("blocked") is False else 1


async def run(pool: Any, env: Mapping[str, str], *, kind: str,
              validate: Callable[[dict], dict],
              enqueue: Callable[..., Awaitable[tuple[Any, Any]]],
              out: Callable[[str], None] = print,
              sleep: Callable[[float], Awaitable[Any]] = asyncio.sleep) -> int:
    """Enqueue one traveller DRY RUN, wait for it and print the projection. Returns the exit code."""
    try:
        h = subject_hash(env)
        payload = checked_dry_run(validate(build_payload(h, flag(env, "VERIFY"))))
    except InputError as e:
        out(json.dumps({"error": str(e)}))
        return 2
    created_by = str(env.get("CREATED_BY") or DEFAULT_CREATED_BY)
    polls = int(env.get("POLLS") or 60)
    poll_seconds = float(env.get("POLL_SECONDS") or 5)
    job_id, _ = await enqueue(pool, kind, payload, created_by=created_by)
    out(safe_line({"enqueued": str(job_id), "kind": kind, "mode": payload["mode"],
                   "verify": bool(payload.get("verify"))}, [h]))
    row = None
    for _ in range(polls):
        await sleep(poll_seconds)
        row = await pool.fetchrow("SELECT status::text AS status, result FROM shared.job WHERE id = $1::uuid",
                                  str(job_id))
        if row and row["status"] in TERMINAL:
            break
    status = row["status"] if row else None
    result = row["result"] if row else None
    if isinstance(result, str):
        result = json.loads(result)
    salt = str((result or {}).get("subject_salt") or "") if isinstance(result, dict) else ""
    view = projection(str(job_id), status, result)
    try:
        out(safe_line(view, [h, salt]))
    except InputError as e:
        out(json.dumps({"id": str(job_id), "status": status, "error": str(e)}))
        return 1
    return exit_code(view)


async def _main() -> int:   # pragma: no cover - runs only inside the CIS api container
    import asyncpg

    from services.jobs import erasure_job as ej   # registers the data_erasure kind
    from shared.jobs.registry import NonRetryable, enqueue

    def validate(p: dict) -> dict:
        try:
            return ej.validate_payload(p)
        except NonRetryable as e:
            raise InputError(str(e)) from None

    ssl: Any = False if os.environ.get("DB_SSL") == "disable" else "require"
    pool = await asyncpg.create_pool(os.environ["DATABASE_URL"], ssl=ssl, min_size=1, max_size=2)
    try:
        return await run(pool, os.environ, kind=ej.KIND, validate=validate, enqueue=enqueue)
    finally:
        await pool.close()


if __name__ == "__main__":   # pragma: no cover
    sys.exit(asyncio.run(_main()))
