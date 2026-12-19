#!/usr/bin/env python3
"""AA-1117 (go-live gate GL-12) — the runner of the bounded load test of the CIS API and the TripPlanner browse path on
Dev, with no model call. Runbook: docs/ops/runbooks/load-test-cis-tp.md. The method is the CRM load test of S269
(AA-Partner loadtest/, AA-969): pre-checks, k6 with hard ceilings, the job tables and alarms re-checked while it runs,
k6 stopped on any abort condition.

Standard library only, plus the ``aws`` CLI (read-only calls: sts, logs filter-log-events, cloudwatch describe-alarms)
and ``k6`` (v0.57 or newer). It never writes anything to AWS. Run by the orchestrating agent or the tech lead only,
never by CI or a lane.

    python3 tools/ops/loadtest_cis_tp.py precheck --cis-origin https://api-cis.<zone> \\
        --tp-origin https://tripplanner.<zone> --partner-token-file P --tenant-id <synthetic tenant uuid> \\
        --tp-country <name> --expect-account <Dev account id>
    python3 tools/ops/loadtest_cis_tp.py run   (same arguments) [--duration-min 8] [--cis-rps 2] [--tp-rps 6]

What it sends (reads only, no model call, ``k6`` script tools/ops/loadtest/cis_tp_load.js):

- CIS: ``GET /v1/tours/pool`` (pages, with and without a country filter) and ``GET /v1/tours/my-versions`` with a
  Content studio tenant session of one synthetic tenant (see "Sign-in" below);
- TripPlanner: the planner web's BFF ``GET /api/browse?resource=countries|catalog-tours|by-country`` (the Lambda browse
  reads; ``search`` embeds a query and is never called).

Sign-in: ``--partner-token-file`` holds a partner-pool ACCESS token (mode 0600, never printed) of an e2e identity with
an active Content studio membership on the synthetic tenant ``--tenant-id`` (AA-Partner ``loadtest/get_token.py
--identity studio``). ``precheck`` confirms the membership (``GET /auth/tenant-memberships``, no write). ``run``
exchanges the token for the CIS tenant JWT itself (``POST /auth/tenant-session``) right before k6 starts, writes it to
a 0600 session file (``--session-file``) and deletes that file when the run ends. The tenant JWT lives at most 15
minutes (CIS ``PARTNER_SESSION_MAX_S``), never past the partner token's own expiry, so the longest run (10 minutes) plus
the wall-clock overrun (2 minutes) fits in one session; there is no refresh during a run.

Ceilings the arguments cannot raise (k6 refuses the same numbers): 4..10 minutes; CIS at most 3 requests a second and
TripPlanner at most 9 (the per-IP edge rate rules allow 1000 and 3000 requests per 5 minutes from one address: above
them the run would measure WAF blocks, not the service); https origins ``api-cis.<zone>`` and ``tripplanner.<zone>`` of
one zone.

Guards, before the start and every ``--guard-every`` seconds (any failure stops k6: SIGINT, then SIGKILL after 30 s;
exit 3): the credentials are the Dev account (``--expect-account``); the CIS ``/health/ready`` and the planner web's
``/api/health`` answer 200; ``shared.job``, ``booking.job`` and ``crm.job`` idle by their newest ``ops_metrics_sampled``
lines (at most 11 minutes old; a missing or unreadable line fails closed; the CIS due/running and starved conditions
are momentary and stop the run only on two lines in a row, as in the CRM runner; a due row or starved kind counts only
once it waited past ``--due-grace-seconds``, default 120, and the sampler's own kind ``ops_status_sample`` never
counts: the scheduler's recurring rows are due 0 s on every line; a due row the ``starved`` map does not explain as
such a fresh tick, held kinds included, is busy); no CIS / Booking / CRM / TripPlanner
alarm in ALARM; the tokens valid for the run + 2 minutes; a wall clock of the duration + 2 minutes; ``--extra-guard``.

Exit codes: 0 every threshold (objective) held; 4 k6 finished but a threshold failed; 3 aborted by a guard; 2 refused
before the start.

The latency thresholds default to the objectives of data standards C1.3 (docs/architecture/data-standards/
03-scaling.md): p95 below 800 ms on each side, errors below 1 %. They are test pass criteria passed to k6, not service
behaviour; the service-side setting is the availability objective ``cis.ops.status_slo_target_pct``.
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import json
import os
import re
import shlex
import signal
import stat
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

HERE = Path(__file__).resolve().parent
K6_SCRIPT = HERE / "loadtest" / "cis_tp_load.js"
MIN_MINUTES = 4
HARD_MAX_MINUTES = 10
HARD_MAX_CIS_RPS = 3  # the edge rule RateLimit1000: 1000 requests per 5 minutes per address (3.3 a second)
HARD_MAX_TP_RPS = 9  # the edge rule on the planner host: 3000 per 5 minutes per address (10 a second)
MAX_TP_COUNTRIES = 20
# The tenant JWT must outlive the wall clock (the duration + 2 minutes). CIS caps it at 15 minutes
# (api/routers/auth.py PARTNER_SESSION_MAX_S); EXCHANGE_SLACK_S covers the exchange and the k6 start.
TOKEN_MARGIN_S = 120
TENANT_SESSION_MAX_S = 15 * 60
EXCHANGE_SLACK_S = 60
SAMPLE_MAX_AGE_S = 11 * 60
BOOKING_MAX_DUE_AGE_S = 120
MAX_LAG_S = 900
# A due CIS row younger than this is the scheduler's own recurring tick (claimed within seconds), not a busy queue.
DUE_GRACE_S = 120
MAX_DUE_GRACE_S = 300  # one sampler interval: a longer grace would hide a real backlog between two lines
SAMPLER_KIND = "ops_status_sample"  # the sampler's own next run is always queued when it writes its line
REGION = "us-west-1"
LOG_GROUPS = {"cis": "/ecs/aa-cis-dev", "booking": "/ecs/aa-booking-dev", "crm": "/ecs/aa-crm-dev"}
ALARM_PREFIXES = ("aa-cis-dev-", "aa-booking-dev-", "aa-crm-dev-", "aa-tripplanner-dev-")
SAMPLE_EVENT = "ops_metrics_sampled"
CIS_ORIGIN_RE = re.compile(r"^https://api-cis\.([a-z0-9-]+(\.[a-z0-9-]+)+)$")
TP_ORIGIN_RE = re.compile(r"^https://tripplanner\.([a-z0-9-]+(\.[a-z0-9-]+)+)$")
COUNTRY_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,60}$")

Runner = Callable[[Sequence[str]], str]


class Refused(Exception):
    """A guard failed: the run must not start, or must stop now."""


@dataclass(frozen=True)
class Limits:
    duration_min: int = 8
    cis_rps: int = 2
    tp_rps: int = 6


@dataclass
class Report:
    ok: bool = True
    failures: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def fail(self, why: str) -> None:
        self.ok = False
        self.failures.append(why)


# ── pure checks (unit-tested in tools/ops/test_loadtest_cis_tp.py) ─────────────────────────────────────────────────


def check_limits(limits: Limits) -> list[str]:
    out = []
    if not MIN_MINUTES <= limits.duration_min <= HARD_MAX_MINUTES:
        out.append(f"duration must be {MIN_MINUTES}-{HARD_MAX_MINUTES} minutes")
    if not 1 <= limits.cis_rps <= HARD_MAX_CIS_RPS:
        out.append(f"CIS RPS must be 1..{HARD_MAX_CIS_RPS} (one address meets the edge rate rule above it)")
    if not 1 <= limits.tp_rps <= HARD_MAX_TP_RPS:
        out.append(f"TripPlanner RPS must be 1..{HARD_MAX_TP_RPS} (one address meets the edge rate rule above it)")
    return out


def check_origins(cis_origin: str, tp_origin: str) -> list[str]:
    cis = CIS_ORIGIN_RE.match(cis_origin.rstrip("/"))
    tp = TP_ORIGIN_RE.match(tp_origin.rstrip("/"))
    out = []
    if not cis:
        out.append("the CIS origin must be https://api-cis.<zone>")
    if not tp:
        out.append("the TripPlanner origin must be https://tripplanner.<zone>")
    if cis and tp and cis.group(1) != tp.group(1):
        out.append("the CIS and TripPlanner origins must be in the same zone")
    return out


def check_countries(countries: Sequence[str]) -> list[str]:
    if not 1 <= len(countries) <= MAX_TP_COUNTRIES:
        return [f"give 1..{MAX_TP_COUNTRIES} --tp-country values (names the countries list answers)"]
    bad = [c for c in countries if not COUNTRY_RE.match(c)]
    return [f"not a country name: {c!r}" for c in bad]


def token_seconds_left(token: str, now: float) -> float:
    """Seconds until the JWT's ``exp`` (no signature check: the API checks it; this only plans the run)."""
    try:
        payload = token.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        return float(claims["exp"]) - now
    except (IndexError, ValueError, KeyError, TypeError):
        raise Refused("the token file does not hold a JWT") from None


def token_need_s(duration_min: int) -> int:
    """Seconds a token must still be valid when the run starts: the duration plus the wall-clock overrun."""
    return duration_min * 60 + TOKEN_MARGIN_S


def check_tenant_id(tenant_id: str) -> list[str]:
    try:
        uuid.UUID(tenant_id)
    except (ValueError, AttributeError, TypeError):
        return ["--tenant-id must be the synthetic tenant's id (a UUID)"]
    return []


def membership_failures(status: int, body: Any, tenant_id: str) -> list[str]:
    """``GET /auth/tenant-memberships``: the identity must hold an active Content studio membership on the tenant."""
    if status == 401:
        return ["CIS refused the partner token (401): sign in again (AA-Partner loadtest/get_token.py)"]
    if status == 403:
        return ["CIS: this identity cannot open the Content studio (403); use get_token.py --identity studio"]
    if status != 200 or not isinstance(body, dict) or not isinstance(body.get("memberships"), list):
        return [f"CIS memberships unreadable (HTTP {status})"]
    rows = [m for m in body["memberships"] if isinstance(m, dict)]
    if any(str(m.get("tenant_id")) == tenant_id for m in rows):
        return []
    known = ", ".join(f"{m.get('tenant_name')} ({m.get('tenant_id')})" for m in rows) or "none"
    return [f"the identity has no Content studio membership on tenant {tenant_id}; its tenants: {known}"]


def session_token(status: int, body: Any) -> str:
    """``POST /auth/tenant-session``: the tenant JWT, or :class:`Refused` with CIS's reason (never the token)."""
    if status == 200 and isinstance(body, dict) and isinstance(body.get("token"), str) and body["token"]:
        return body["token"]
    detail = body.get("detail") if isinstance(body, dict) else None
    raise Refused(f"the Content studio session exchange failed (HTTP {status}, {detail or 'no detail'})")


def write_private(path: Path, text: str) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.chmod(path, 0o600)


def read_token(path: Path) -> str:
    mode = stat.S_IMODE(path.stat().st_mode)
    if mode & 0o077:
        raise Refused("the token file must be mode 0600 (owner only)")
    return path.read_text(encoding="utf-8").strip()


_KV = re.compile(r"([a-z_]+)=([^\s]+)")


def parse_sample(message: str) -> Optional[dict[str, Any]]:
    """One sampler line: CIS writes structlog JSON (``event`` + fields); Booking and the CRM write
    ``ops_metrics_sampled k=v ...`` as the JSON ``event`` (or as plain text)."""
    text = message.strip()
    data: dict[str, Any] = {}
    if text.startswith("{"):
        try:
            data = json.loads(text)
        except ValueError:
            return None
        event = str(data.get("event", ""))
    else:
        event = text
    if event != SAMPLE_EVENT and not event.startswith(SAMPLE_EVENT + " "):
        return None
    for k, v in _KV.findall(event):
        data.setdefault(k, v)
    return data


def newest_samples(events: list[dict[str, Any]], n: int = 2) -> list[tuple[dict[str, Any], int]]:
    """The ``n`` newest sampler events of a ``filter-log-events`` answer, newest first; one instant counts once."""
    found: dict[int, dict[str, Any]] = {}
    for e in events:
        ts = int(e.get("timestamp", 0))
        fields = parse_sample(str(e.get("message", "")))
        if fields is not None and ts not in found:
            found[ts] = fields
    return [(found[ts], ts) for ts in sorted(found, reverse=True)[:n]]


def _num(fields: dict[str, Any], key: str) -> float:
    value = fields.get(key)
    if value is None or value == "":
        return float("inf")  # absent = not idle (fail closed)
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("inf")


CIS_REQUIRED = ("queued_due", "running", "oldest_queued_age_seconds")
CIS_ERROR_FIELDS = ("jobs_error", "ops_checks_error")
BOOKING_REQUIRED = ("due_queued_age_s", "overdue_running_jobs", "checks")
CRM_REQUIRED = ("oldest_queued_age_s", "overdue_running_jobs", "checks")
# Ops checks that stop the run: job queues and database capacity (others say nothing about this load).
GUARD_CHECK_PREFIXES = ("jobs_", "rds_", "cis_app_too_many_connections", "tenant_pool_unavailable")


def _missing(fields: dict[str, Any], required: Sequence[str]) -> list[str]:
    return [k for k in required if fields.get(k) in (None, "")]


def raised_checks(value: Any) -> list[str]:
    """CIS: ``ops_checks`` is a dict check -> result; Booking / CRM: ``checks`` is ``ok`` or ``name:result,...``."""
    if value in (None, "", "ok", {}, []):
        return []
    if isinstance(value, dict):
        return sorted(str(k) for k in value)
    return sorted({part.split(":", 1)[0] for part in str(value).split(",") if part and part != "ok"})


def _checks_raised(value: Any) -> bool:
    return any(name.startswith(GUARD_CHECK_PREFIXES) for name in raised_checks(value))


def _age_s(entry: Any) -> float:
    if not isinstance(entry, dict):
        return float("inf")  # unreadable = starved (fail closed)
    return _num(entry, "age_s")


def starved_kinds(value: Any, grace_s: float) -> list[str]:
    """The CIS kinds starved longer than the grace. ``starved`` is ``{kind: {reason, ready, age_s}}``; the sampler's
    own kind never counts, an entry without a readable ``age_s`` does, and an unreadable non-empty value fails closed."""
    if not value:
        return []
    if not isinstance(value, dict):
        return ["(unreadable)"]
    return sorted(str(k) for k, v in value.items() if k != SAMPLER_KIND and _age_s(v) > grace_s)


def _ready(entry: Any) -> float:
    if not isinstance(entry, dict):
        return 0.0  # unreadable = explains nothing (fail closed)
    n = _num(entry, "ready")
    return n if n != float("inf") and n > 0 else 0.0


def unexplained_due(fields: dict[str, Any], grace_s: float) -> float:
    """The CIS due rows that are not a fresh scheduler tick. With a readable ``starved`` map: ``queued_due`` minus the
    ``ready`` rows of the sampler's own kind and of kinds due no longer than the grace. Rows the sampler leaves out of
    ``starved`` (kinds held by the capacity backpressure or the bulk pause, kinds whose workers are full) are never
    explained, so they count. Without the map: every due row counts once ``oldest_queued_age_seconds`` passes the grace."""
    due = _num(fields, "queued_due")
    if due <= 0:
        return 0.0
    starved = fields.get("starved")
    if not isinstance(starved, dict):
        return due if _num(fields, "oldest_queued_age_seconds") > grace_s else 0.0
    explained = sum(_ready(v) for k, v in starved.items() if k == SAMPLER_KIND or _age_s(v) <= grace_s)
    return max(due - explained, 0.0)


def held_kinds(value: Any) -> list[str]:
    """The CIS kinds with due rows the capacity backpressure holds (``held_kinds``): a hold that lifts mid-run starts
    the backlog under load, so any held kind is busy; an unreadable non-empty value fails closed."""
    if not value:
        return []
    if not isinstance(value, (list, tuple)):
        return ["(unreadable)"]
    return sorted(str(k) for k in value)


def cis_transient(fields: dict[str, Any], grace_s: float = DUE_GRACE_S) -> dict[str, str]:
    """The momentary CIS conditions (the scheduler's 15-minute fast kinds): a running row, a due row that is not a
    fresh tick (see ``unexplained_due``), a held kind, a kind starved past the grace. A row that became due seconds ago
    is the scheduler's tick, not load."""
    out = {}
    held = held_kinds(fields.get("held_kinds"))
    if _num(fields, "running") > 0 or unexplained_due(fields, grace_s) > 0 or held:
        out["busy"] = (f"shared.job not idle (queued_due={fields.get('queued_due')}, running={fields.get('running')},"
                       f" held={','.join(held) or 'none'}, grace {grace_s:g} s)")
    kinds = starved_kinds(fields.get("starved"), grace_s)
    if kinds:
        out["starved"] = f"CIS job lag: starved kinds past {grace_s:g} s ({', '.join(kinds)})"
    return out


Sample = Optional[tuple[dict[str, Any], int]]


def check_due_grace(grace_s: float) -> list[str]:
    if not 0 <= grace_s <= MAX_DUE_GRACE_S:
        return [f"--due-grace-seconds must be between 0 and {MAX_DUE_GRACE_S}"]
    return []


def judge_cis(sample: Sample, now_ms: int, previous: Sample = None, grace_s: float = DUE_GRACE_S) -> list[str]:
    if sample is None:
        return ["shared.job: no CIS sampler line in the last 11 minutes (fail closed)"]
    fields, ts = sample
    out = []
    if now_ms - ts > SAMPLE_MAX_AGE_S * 1000:
        out.append("shared.job: the newest CIS sampler line is older than 11 minutes")
    errors = [k for k in CIS_ERROR_FIELDS if fields.get(k)]
    if errors:
        out.append(f"shared.job: the CIS sampler could not read its checks ({', '.join(errors)}; fail closed)")
    missing = _missing(fields, CIS_REQUIRED)
    if missing:
        out.append(f"shared.job: the CIS sampler line lacks {', '.join(missing)} (fail closed)")
        return out
    before = cis_transient(previous[0], grace_s) if previous is not None else None
    for key, why in cis_transient(fields, grace_s).items():
        if before is None:
            out.append(why)
        elif key in before:
            out.append(f"{why} on two sampler lines in a row")
    if _num(fields, "oldest_queued_age_seconds") >= MAX_LAG_S:
        out.append("CIS job lag: oldest queued job >= 900 s")
    if _checks_raised(fields.get("ops_checks")):
        out.append("CIS ops checks raised a job / database finding")
    return out


def judge_booking(sample: Sample, now_ms: int) -> list[str]:
    if sample is None:
        return ["booking.job: no Booking sampler line in the last 11 minutes (fail closed)"]
    fields, ts = sample
    out = []
    if now_ms - ts > SAMPLE_MAX_AGE_S * 1000:
        out.append("booking.job: the newest Booking sampler line is older than 11 minutes")
    missing = _missing(fields, BOOKING_REQUIRED)
    if missing:
        return out + [f"booking.job: the Booking sampler line lacks {', '.join(missing)} (fail closed)"]
    if _num(fields, "due_queued_age_s") > BOOKING_MAX_DUE_AGE_S:
        out.append(f"booking.job not idle (a due row waits {fields.get('due_queued_age_s')} s)")
    if _num(fields, "overdue_running_jobs") > 0:
        out.append("booking.job: an overdue running job")
    if _checks_raised(fields.get("checks")):
        out.append("Booking ops checks raised a job / database finding")
    return out


def judge_crm(sample: Sample, now_ms: int) -> list[str]:
    if sample is None:
        return ["crm.job: no CRM sampler line in the last 11 minutes (fail closed)"]
    fields, ts = sample
    out = []
    if now_ms - ts > SAMPLE_MAX_AGE_S * 1000:
        out.append("crm.job: the newest CRM sampler line is older than 11 minutes")
    missing = _missing(fields, CRM_REQUIRED)
    if missing:
        return out + [f"crm.job: the CRM sampler line lacks {', '.join(missing)} (fail closed)"]
    if _num(fields, "oldest_queued_age_s") >= MAX_LAG_S or _num(fields, "overdue_running_jobs") > 0:
        out.append("crm.job lag above its SLO page threshold")
    if _checks_raised(fields.get("checks")):
        out.append("CRM ops checks raised a job / database finding")
    return out


def judge_alarms(alarm_names: list[str], prefixes: Sequence[str]) -> list[str]:
    return [f"CloudWatch alarm in ALARM: {n}" for n in sorted(n for n in alarm_names if n.startswith(tuple(prefixes)))]


def k6_env(args: argparse.Namespace) -> dict[str, str]:
    """The k6 script's inputs (``LT_*``); the token goes by file path, never by value."""
    return {
        "LT_CIS_ORIGIN": args.cis_origin.rstrip("/"),
        "LT_TP_ORIGIN": args.tp_origin.rstrip("/"),
        "LT_TOKEN_FILE": str(session_path(args).resolve()),
        "LT_TP_COUNTRIES": json.dumps(list(args.tp_country)),
        "LT_DURATION_MIN": str(args.duration_min),
        "LT_CIS_RPS": str(args.cis_rps),
        "LT_TP_RPS": str(args.tp_rps),
        "LT_CIS_P95_MS": str(args.cis_p95_ms),
        "LT_TP_P95_MS": str(args.tp_p95_ms),
        "LT_MAX_ERROR_RATE": str(args.max_error_rate),
        "LT_SUMMARY_FILE": str(Path(args.summary_file).resolve()),
    }


# ── AWS / HTTP reads (read-only) ──────────────────────────────────────────────────────────────────────────────────

AWS_TIMEOUT_S = 60
EXTRA_GUARD_TIMEOUT_S = 120


def aws_runner(profile: str) -> Runner:
    """Read-only ``aws`` calls; stdin closed, so an expired session fails at once; any failure is :class:`Refused`."""

    def run(args: Sequence[str]) -> str:
        cmd = ["aws", *args, "--profile", profile, "--region", REGION, "--output", "json"]
        try:
            done = subprocess.run(  # noqa: S603
                cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=AWS_TIMEOUT_S, check=False
            )
        except subprocess.TimeoutExpired:
            raise Refused(f"aws {args[0]} {args[1]} timed out after {AWS_TIMEOUT_S} s") from None
        except OSError as exc:
            raise Refused(f"aws {args[0]} {args[1]} could not start ({type(exc).__name__})") from None
        if done.returncode != 0:
            raise Refused(f"aws {args[0]} {args[1]} failed (exit {done.returncode})")
        return done.stdout

    return run


def account_of(run: Runner) -> str:
    return str(json.loads(run(["sts", "get-caller-identity"])).get("Account", ""))


def recent_samples(run: Runner, log_group: str, now_ms: int, n: int = 2) -> list[tuple[dict[str, Any], int]]:
    out = run(["logs", "filter-log-events", "--log-group-name", log_group, "--start-time",
               str(now_ms - SAMPLE_MAX_AGE_S * 1000), "--filter-pattern", f'"{SAMPLE_EVENT}"', "--max-items", "200"])
    return newest_samples(json.loads(out or "{}").get("events", []), n)


def alarms_in_alarm(run: Runner) -> list[str]:
    data = json.loads(run(["cloudwatch", "describe-alarms", "--state-value", "ALARM", "--max-items", "200"]) or "{}")
    return [a["AlarmName"] for a in data.get("MetricAlarms", []) + data.get("CompositeAlarms", [])]


def cis_json(url: str, token: str, body: Optional[dict[str, Any]] = None,
             opener: Callable[..., Any] = urllib.request.urlopen) -> tuple[int, Any]:
    """One CIS auth call with the partner token as Bearer: GET without a body, POST with a JSON body. Returns
    (status, parsed body); a network failure is :class:`Refused`. The token never reaches the output."""
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method="GET" if body is None else "POST",
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    try:
        with opener(req, timeout=10) as resp:  # noqa: S310 — https origins checked
            status, raw = resp.status, resp.read(65536)
    except urllib.error.HTTPError as exc:
        status, raw = exc.code, exc.read(65536) if exc.fp is not None else b""
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        raise Refused(f"CIS auth call unreachable ({type(exc).__name__})") from None
    try:
        return status, json.loads(raw or b"{}")
    except ValueError:
        return status, None


def session_path(args: argparse.Namespace) -> Path:
    return Path(args.session_file) if args.session_file else Path(f"{args.partner_token_file}.cis-session")


def open_session(args: argparse.Namespace, opener: Callable[..., Any] = urllib.request.urlopen,
                 now: Optional[float] = None) -> Path:
    """Exchange the partner token for the tenant JWT, check it outlives the run, write it to the 0600 session file."""
    partner = read_token(Path(args.partner_token_file))
    url = f"{args.cis_origin.rstrip('/')}/auth/tenant-session"
    token = session_token(*cis_json(url, partner, {"tenant_id": args.tenant_id}, opener))
    left = token_seconds_left(token, time.time() if now is None else now)
    if left < token_need_s(args.duration_min):
        need = token_need_s(args.duration_min)
        raise Refused(f"the Content studio session lives {int(left)} s, the run needs {need} s: sign in again or"
                      " shorten --duration-min")
    path = session_path(args)
    write_private(path, token)
    return path


def health(url: str, label: str, opener: Callable[..., Any] = urllib.request.urlopen) -> list[str]:
    try:
        with opener(url, timeout=10) as resp:  # noqa: S310 — https origins checked
            if resp.status != 200:
                return [f"{label} not ready (HTTP {resp.status})"]
    except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
        return [f"{label} unreachable ({type(exc).__name__})"]
    return []


def extra_guard(command: str) -> list[str]:
    try:
        done = subprocess.run(  # noqa: S603
            shlex.split(command), stdin=subprocess.DEVNULL, capture_output=True, timeout=EXTRA_GUARD_TIMEOUT_S,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return [f"extra guard timed out after {EXTRA_GUARD_TIMEOUT_S} s"]
    except (OSError, ValueError) as exc:
        return [f"extra guard could not run ({type(exc).__name__})"]
    return [f"extra guard exited {done.returncode}"] if done.returncode != 0 else []


# ── the guard pass, the precheck and the run ──────────────────────────────────────────────────────────────────────


def _grace(args: argparse.Namespace) -> float:
    return float(getattr(args, "due_grace_seconds", DUE_GRACE_S))


def guard_pass(args: argparse.Namespace, run: Runner, now: Optional[float] = None,
               opener: Callable[..., Any] = urllib.request.urlopen) -> Report:
    report = Report()
    now = time.time() if now is None else now
    now_ms = int(now * 1000)
    report.failures += health(f"{args.cis_origin.rstrip('/')}/health/ready", "CIS", opener)
    report.failures += health(f"{args.tp_origin.rstrip('/')}/api/health", "TripPlanner web", opener)
    try:
        cis = recent_samples(run, LOG_GROUPS["cis"], now_ms, 2)
        newest = cis[0] if cis else None
        previous = cis[1] if len(cis) > 1 else None
        report.failures += judge_cis(newest, now_ms, previous, _grace(args))
        booking = recent_samples(run, LOG_GROUPS["booking"], now_ms, 1)
        report.failures += judge_booking(booking[0] if booking else None, now_ms)
        crm = recent_samples(run, LOG_GROUPS["crm"], now_ms, 1)
        report.failures += judge_crm(crm[0] if crm else None, now_ms)
        report.failures += judge_alarms(alarms_in_alarm(run), args.alarm_prefix or ALARM_PREFIXES)
    except Refused as exc:
        report.failures.append(str(exc))
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        report.failures.append(f"unreadable AWS answer ({type(exc).__name__})")
    if args.extra_guard:
        report.failures += extra_guard(args.extra_guard)
    report.ok = not report.failures
    return report


def precheck(args: argparse.Namespace, run: Runner, now: Optional[float] = None,
             opener: Callable[..., Any] = urllib.request.urlopen) -> Report:
    report = Report()
    now = time.time() if now is None else now
    for why in (check_limits(Limits(args.duration_min, args.cis_rps, args.tp_rps))
                + check_origins(args.cis_origin, args.tp_origin) + check_countries(args.tp_country)
                + check_due_grace(_grace(args))):
        report.fail(why)
    if not os.path.isfile(K6_SCRIPT):
        report.fail("the k6 script is missing")
    for why in check_tenant_id(args.tenant_id):
        report.fail(why)
    partner = ""
    try:
        partner = read_token(Path(args.partner_token_file))
        if token_seconds_left(partner, now) < token_need_s(args.duration_min) + EXCHANGE_SLACK_S:
            report.fail("the partner token expires before the run ends (+3 min): sign in again")
    except (Refused, OSError) as exc:
        report.fail(str(exc))
        partner = ""
    try:
        if not args.expect_account or account_of(run) != args.expect_account:
            report.fail("the AWS credentials are not the expected Dev account")
    except (Refused, ValueError) as exc:
        report.fail(str(exc))
    if report.ok:
        try:
            status, body = cis_json(f"{args.cis_origin.rstrip('/')}/auth/tenant-memberships", partner, None, opener)
            for why in membership_failures(status, body, args.tenant_id):
                report.fail(why)
        except Refused as exc:
            report.fail(str(exc))
    if report.ok:
        guards = guard_pass(args, run, now, opener)
        report.failures += guards.failures
        report.notes += guards.notes
    report.ok = not report.failures
    return report


def _emit(what: str, report: Report, **extra: Any) -> None:
    print(json.dumps({"step": what, "ok": report.ok, "failures": report.failures, "notes": report.notes, **extra}))


def _stop(proc: subprocess.Popen) -> None:
    try:
        proc.send_signal(signal.SIGINT)
        proc.wait(timeout=30)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
    except ProcessLookupError:
        pass


def run_load(args: argparse.Namespace, run: Runner) -> int:
    pre = precheck(args, run)
    _emit("precheck", pre)
    if not pre.ok:
        return 2
    try:
        session = open_session(args)
    except (Refused, OSError) as exc:
        print(json.dumps({"step": "session", "ok": False, "failures": [str(exc)]}))
        return 2
    try:
        return _run_k6(args, run)
    finally:
        with contextlib.suppress(OSError):
            session.unlink()


def _run_k6(args: argparse.Namespace, run: Runner) -> int:
    started = time.monotonic()
    wall_s = args.duration_min * 60 + 120
    proc = subprocess.Popen([args.k6, "run", "--quiet", str(K6_SCRIPT)], env={**os.environ, **k6_env(args)})  # noqa: S603
    aborted: list[str] = []
    # k6 never outlives the runner: any runner failure is an abort, and the finally stops k6.
    try:
        while proc.poll() is None:
            time.sleep(min(args.guard_every, max(1.0, wall_s - (time.monotonic() - started))))
            if proc.poll() is not None:
                break
            if time.monotonic() - started > wall_s:
                aborted = ["wall clock: duration + 2 minutes passed"]
            else:
                guards = guard_pass(args, run)
                _emit("guard", guards, elapsed_s=int(time.monotonic() - started))
                aborted = guards.failures
            if aborted:
                _stop(proc)
                break
    except KeyboardInterrupt:
        aborted = ["stopped by hand"]
    except Exception as exc:  # noqa: BLE001 — fail closed: any runner error stops the load
        aborted = [f"the runner failed ({type(exc).__name__}); k6 stopped"]
    finally:
        if proc.poll() is None:
            _stop(proc)
    code = proc.wait()
    if aborted:
        print(json.dumps({"step": "aborted", "reasons": aborted, "k6_exit": code}))
        return 3
    print(json.dumps({"step": "done", "k6_exit": code, "summary_file": args.summary_file}))
    return 0 if code == 0 else 4  # k6 exits 99 when a threshold failed


def default_profile() -> str:
    return os.environ.get("AA_AWS_PROFILE", "").strip() or "aa365-sso"


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="loadtest_cis_tp.py", description=__doc__.split("\n\n")[0])
    p.add_argument("command", choices=["precheck", "run"])
    p.add_argument("--cis-origin", required=True)
    p.add_argument("--tp-origin", required=True)
    p.add_argument("--partner-token-file", required=True,
                   help="a partner-pool access token (mode 0600) of an e2e Content studio member"
                        " (AA-Partner loadtest/get_token.py --identity studio)")
    p.add_argument("--tenant-id", required=True, help="the synthetic tenant the identity is a Content studio member of")
    p.add_argument("--session-file", default="", help="where run writes the tenant JWT (0600, deleted after the run)")
    p.add_argument("--tp-country", action="append", default=[], help="a country name for by-country (repeat)")
    p.add_argument("--expect-account", default="", help="the Dev account id (from docs/onboarding.md)")
    p.add_argument("--profile", default=default_profile())
    p.add_argument("--duration-min", type=int, default=Limits.duration_min)
    p.add_argument("--cis-rps", type=int, default=Limits.cis_rps)
    p.add_argument("--tp-rps", type=int, default=Limits.tp_rps)
    p.add_argument("--cis-p95-ms", type=int, default=800, help="data standards C1.3 (CIS tenant reads)")
    p.add_argument("--tp-p95-ms", type=int, default=800, help="data standards C1.3 (TripPlanner browse reads)")
    p.add_argument("--max-error-rate", type=float, default=0.01)
    p.add_argument("--guard-every", type=float, default=30.0)
    p.add_argument("--due-grace-seconds", type=float, default=DUE_GRACE_S,
                   help=f"a due CIS row or starved kind counts as busy only after waiting this long (0..{MAX_DUE_GRACE_S};"
                        f" the scheduler's own recurring rows are due 0 s; {SAMPLER_KIND} never counts)")
    p.add_argument("--alarm-prefix", action="append", default=[])
    p.add_argument("--extra-guard", default="")
    p.add_argument("--k6", default="k6")
    p.add_argument("--summary-file", default="loadtest-cis-tp-summary.json")
    return p.parse_args(list(argv))


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    run = aws_runner(args.profile)
    if args.command == "precheck":
        report = precheck(args, run)
        _emit("precheck", report)
        return 0 if report.ok else 2
    return run_load(args, run)


if __name__ == "__main__":
    sys.exit(main())
