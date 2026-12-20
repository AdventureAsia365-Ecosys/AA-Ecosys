#!/usr/bin/env python3
"""Session-start RED lines for signals that are measured but nobody acts on (AA-1270, S306). Read-only.

The S300 ecosystem audit (risk #4 "measured, not handled", risk #15 "schedules not reliable") found an alarm in ALARM
for 3 days, a repo main red for ~18 h, merged changes not applied, drift findings growing, an RLS violation carried
through 22 schema-dump PRs and schedules that never fired, every one of them visible somewhere and none raised. This
tool turns each into one line of the opening status block (skill aa-session step "Trạng thái"); guard_runs.py runs it
after its scheduled-runs table, so the existing session-start command shows them.

Checks (threshold defaults in THRESHOLDS, each a CLI flag):

  alarm        CloudWatch alarm (acc2, us-west-1) in ALARM longer than 24 h                       aws, read-only
  main-red     a workflow whose latest finished push / workflow_run on the default branch is red,
               red for longer than 12 h (the start of the red streak counts); a later green run of
               the same workflow (any event, workflow_dispatch included) on the default branch's
               current head clears it (S317)                                                       gh
  schedule     a workflow with a cron whose last scheduled run is older than its cron period + 24 h,
               a cron that never fired, or a workflow GitHub disabled for inactivity               gh + local git
  migration    an owner's migration file on its main, numbered above the latest applied version of
               the schema reference, merged more than 12 h ago                                     gh + reference
  terraform    the latest Infra "Terraform Drift" run: a root whose plan of main is not empty (a merged
               change not applied, or a change made outside Terraform), and the count changed
               outside Terraform growing against the run before                                    gh annotations
  schema-drift the schema reference's open drift findings grew against the reference 7 days ago    local git
  rls          the schema reference reports RLS catalogue guard violations that are not allowlisted local git
  dirty        a main checkout of the workspace with changed / untracked files, off its default
               branch, or ahead of origin                                                         local git
  delivery     Delivery metrics data older than 12 h (the last green collect on master)           gh
  skill        the aa-session skill Claude loaded (the newest ~/.claude/skills/synced/*/aa-session/
               SKILL.md) differs from skill/aa-session/SKILL.md on origin/master (sha256): one WARN
               line, "not found" when no loaded copy exists (GRD-20, S310: a stale loaded copy
               counted WIP 13/8 instead of 20/8)                                                  local files + git

Each check gives RED / WARN / INFO lines; one that cannot read its source gives an UNKNOWN line ("???"), never a
silent pass. AWS is read only through the CLI profile of ship_common.aws_profile() (AA_AWS_PROFILE, else aa365-sso),
with stdin closed so a lapsed session fails instead of prompting. The schema reference is read from the root
checkout's origin/master (run `git fetch` first; the line shows how old the reference is).

    python3 tools/github/start_red.py               # lines; exit 1 on a RED line, 2 when only UNKNOWN lines are bad
    python3 tools/github/start_red.py --json
    python3 tools/github/start_red.py --only dirty,rls
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from guard_runs import ORG, RED, REPOS, default_branch, gh_json  # noqa: E402

# Defaults the tech lead can change per run with the flags below. The root tools have no admin settings page yet
# (follow-up in docs/implementation-notes/AA-1270.md); the numbers are the S300 audit's (risk #4, #15).
THRESHOLDS = {
    "alarm_hours": 24,            # an alarm in ALARM longer than this
    "main_red_hours": 12,         # a workflow red on the default branch longer than this
    "schedule_grace_hours": 24,   # a cron's period plus this before its last scheduled run counts as missing
    "migration_grace_hours": 12,  # a migration merged on its owner's main longer ago than this and not applied
    "drift_baseline_days": 7,     # schema drift open findings compared with the reference this many days ago
    "delivery_age_hours": 12,     # Delivery metrics data older than this
    "never_ran_days": 3,          # an active workflow added this many days ago with no run of any event yet
}
NEVER_RAN_WINDOW_DAYS = 30  # only workflows added this recently are read for "never ran" (one gh call each)
SCHEMA_BOT_HEAD = "bot/db-schema-reference"
CHECKS = ("alarm", "main-red", "schedule", "migration", "terraform", "schema-drift", "rls", "dirty", "delivery",
          "skill")
REGION = "us-west-1"
MAIN_EVENTS = frozenset({"push", "workflow_run"})
CONCLUSIVE = RED | {"success"}
# Workspace checkout of each repo, relative to the root checkout (every repo of guard_runs.REPOS, AA-Website included
# since AA-1271).
REPO_DIRS = {"AA-Ecosys": ".", "AA-CIS-App": "apps/AA-CIS-App", "AA-Booking": "apps/AA-Booking",
             "AA-Partner": "apps/AA-Partner", "AA-TripPlanner-Web": "apps/AA-TripPlanner-Web",
             "AA-Website": "apps/AA-Website", "AA-CIS-Infra": "infra/AA-CIS-Infra"}
# owner -> (repo, migrations folder on its main, key prefix) — the same four as AA-CIS-Infra migration-sync.yml.
OWNERS = {"cis": ("AA-CIS-App", "api/migrations", ""), "tripplanner": ("AA-TripPlanner-Web", "migrations", "tp-"),
          "booking": ("AA-Booking", "migrations", "bk-"), "crm": ("AA-Partner", "api/migrations", "crm-")}
REF_PATH = "docs/architecture/db-schema-reference.md"
REF_OWNER = {"CIS": "cis", "TripPlanner": "tripplanner", "Booking": "booking", "CRM": "crm"}
LATEST_RE = re.compile(r"\b(CIS|TripPlanner|Booking|CRM) \*\*(?:[a-z]+-)?(\d+)\*\*")
VERIFIED_RE = re.compile(r"\*\*Verified:\*\* (\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC")
RLS_RE = re.compile(r"RLS catalogue guard: (\d+) unallowlisted violation")
DRIFT_RE = re.compile(r"\*\*Drift verdict: (\w+)\*\*(?: \((\d+) open finding)?")
MIGRATION_FILE = re.compile(r"^(\d{3,4})_.+\.sql$")
TF_DRIFT_WORKFLOW = "terraform-drift.yml"
TF_DRIFT_TITLE = "Terraform drift"
TF_DRIFT_MSG = re.compile(r"^(?P<root>.+?): plan not empty \((?P<n>\d+) change\(s\), (?P<m>\d+) changed outside Terraform\)")
# drift_report.py writes these when the plan itself failed (AccessDenied, provider error, bad input): drift unknown.
TF_CHECK_FAILED_TITLES = ("Terraform drift check failed", "Terraform plan failed")
TF_ROOT_MSG = re.compile(r"^(?P<root>[^:]+?): (?P<why>.*)$", re.S)
DELIVERY_WORKFLOW = "delivery-metrics.yml"
CRON_RE = re.compile(r"""cron:\s*["']([^"']+)["']""")

Run = Callable[..., subprocess.CompletedProcess]


def line(check: str, level: str, text: str, url: str | None = None) -> dict:
    return {"check": check, "level": level, "text": text, **({"url": url} if url else {})}


def parse_time(text: str | None) -> datetime | None:
    if not text:
        return None
    try:
        t = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def hours_since(text: str | None, now: datetime) -> float | None:
    t = parse_time(text)
    return None if t is None else (now - t).total_seconds() / 3600


def fmt_h(hours: float) -> str:
    return f"{hours / 24:.1f} d" if hours >= 48 else f"{hours:.0f} h"


def pmap(fn, items: list, workers: int = 8) -> list:
    """fn over items in a small thread pool (gh reads are network-bound), results in input order."""
    if len(items) <= 1:
        return [fn(x) for x in items]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(fn, items))


# --- CloudWatch ------------------------------------------------------------------------------------------------------

def check_alarms(run: Run, now: datetime, hours: float, profile: str) -> list[dict]:
    cmd = ["aws", "cloudwatch", "describe-alarms", "--state-value", "ALARM", "--profile", profile, "--region", REGION,
           "--output", "json", "--no-cli-pager"]
    try:
        r = run(cmd, capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return [line("alarm", "UNKNOWN", f"CloudWatch alarms not read ({type(exc).__name__})")]
    if r.returncode != 0:
        first = (r.stderr or r.stdout or "").strip().splitlines()[:1]
        try:
            from ship_common import renew_hint
            hint = f"; if the session lapsed: {renew_hint(profile)}"
        except Exception:  # noqa: BLE001 - the hint is a nicety
            hint = ""
        return [line("alarm", "UNKNOWN", f"CloudWatch alarms not read (profile {profile}: "
                                          f"{first[0][:160] if first else 'aws failed'}){hint}")]
    try:
        doc = json.loads(r.stdout or "{}")
    except json.JSONDecodeError:
        return [line("alarm", "UNKNOWN", "CloudWatch alarms not read (output is not JSON)")]
    alarms = (doc.get("MetricAlarms") or []) + (doc.get("CompositeAlarms") or [])
    if not alarms:
        return [line("alarm", "INFO", "CloudWatch: no alarm in ALARM")]
    out = []
    for a in sorted(alarms, key=lambda x: str(x.get("StateTransitionedTimestamp") or x.get("StateUpdatedTimestamp"))):
        since = a.get("StateTransitionedTimestamp") or a.get("StateUpdatedTimestamp")
        age = hours_since(since, now)
        name = a.get("AlarmName", "?")
        if age is None:
            out.append(line("alarm", "WARN", f"alarm {name} in ALARM (since unknown)"))
        elif age > hours:
            out.append(line("alarm", "RED", f"alarm {name} in ALARM for {fmt_h(age)} (since {str(since)[:16]}Z, "
                                            f"limit {hours:g} h): act on it, or fix the alarm if it is wrong"))
        else:
            out.append(line("alarm", "WARN", f"alarm {name} in ALARM for {fmt_h(age)} (since {str(since)[:16]}Z)"))
    return out


# --- GitHub workflows: main red, schedules ---------------------------------------------------------------------------

def list_workflows(repo: str, run: Run) -> list[dict] | None:
    return gh_json(f"repos/{ORG}/{repo}/actions/workflows?per_page=100", ".workflows", run)


def red_streak(runs: list[dict]) -> dict | None:
    """The oldest run of the red streak at the head of `runs` (newest first, finished conclusive runs only), or None
    when the latest conclusive run is green."""
    conclusive = [r for r in runs if r.get("status") == "completed" and r.get("conclusion") in CONCLUSIVE]
    if not conclusive or conclusive[0].get("conclusion") not in RED:
        return None
    start = conclusive[0]
    for r in conclusive:
        if r.get("conclusion") not in RED:
            break
        start = r
    return {"latest": conclusive[0], "start": start}


def cleared_on_head(runs: list[dict], streak: dict, branch: str, head_sha: str | None) -> dict | None:
    """S317 (false DRIFT: AA-Partner E2E Dev red push run on 04590b98, then a green workflow_dispatch run on the new
    head d4609369): the green run of the same workflow, of any event (workflow_dispatch, schedule, push...), on the
    default branch AND on its current head, created after the streak's latest red run; None when there is none."""
    if not head_sha:
        return None
    after = str(streak["latest"].get("created_at") or "")
    for r in runs:
        if (r.get("head_branch") == branch and r.get("head_sha") == head_sha and r.get("status") == "completed"
                and r.get("conclusion") == "success" and str(r.get("created_at") or "") > after):
            return r
    return None


def check_main_red(repo: str, wfs: list[dict], texts: dict, run: Run, now: datetime, hours: float) -> list[dict]:
    """Workflows that still run on the default branch (a push or workflow_run trigger in today's file) whose latest
    finished run there is red; a red streak older than `hours` is RED, a younger one WARN. A later green run of the same
    workflow, of any event, on the default branch's current head clears the line (cleared_on_head)."""
    branch = default_branch(repo)
    head: dict[str, str | None] = {}

    def head_sha() -> str | None:
        if "sha" not in head:  # read once per repo, only when a workflow is red (unreadable: nothing is cleared)
            head["sha"] = gh_json(f"repos/{ORG}/{repo}/branches/{branch}", ".commit.sha", run)
        return head["sha"]

    def one(wf: dict) -> dict | None:
        runs = gh_json(f"repos/{ORG}/{repo}/actions/workflows/{wf['id']}/runs?branch={branch}&per_page=20"
                       "&exclude_pull_requests=true", ".workflow_runs", run)
        if runs is None:
            return line("main-red", "UNKNOWN", f"{repo} {wf.get('name')}: runs on {branch} not read")
        streak = red_streak([r for r in runs if r.get("event") in MAIN_EVENTS and r.get("head_branch") == branch])
        if not streak or cleared_on_head(runs, streak, branch, head_sha()):
            return None
        age = hours_since(streak["start"].get("created_at"), now) or 0.0
        level = "RED" if age > hours else "WARN"
        return line("main-red", level, f"{repo} {branch}: {wf.get('name')} red for {fmt_h(age)} "
                                       f"({streak['latest'].get('conclusion')}, since "
                                       f"{str(streak['start'].get('created_at'))[:16]}Z)",
                    streak["latest"].get("html_url"))

    live = [w for w in wfs if w.get("state") == "active" and MAIN_EVENTS & triggers_of(texts.get(w.get("path")) or "")]
    return [x for x in pmap(one, live) if x]


def _expand(field: str, lo: int, hi: int) -> list[int] | None:
    """A cron field as a sorted list of values in [lo, hi]; None for '*'."""
    if field == "*":
        return None
    vals: set[int] = set()
    for part in field.split(","):
        step = 1
        if "/" in part:
            part, s = part.split("/", 1)
            step = int(s)
        if part in ("*", ""):
            a, b = lo, hi
        elif "-" in part:
            a, b = (int(x) for x in part.split("-", 1))
        else:
            a = b = int(part)
        vals.update(range(a, b + 1, step))
    if hi == 7 and 7 in vals:  # day of week: 7 is Sunday like 0
        vals.discard(7)
        vals.add(0)
    return sorted(vals)


def _max_gap(values: list[int], cycle: int) -> int:
    if len(values) == 1:
        return cycle
    gaps = [b - a for a, b in zip(values, values[1:])] + [values[0] + cycle - values[-1]]
    return max(gaps)


def cron_period_hours(cron: str) -> float | None:
    """The longest gap between two firings of a 5-field cron, in hours (approximate for month days); None if
    unreadable."""
    f = cron.split()
    if len(f) != 5:
        return None
    try:
        _, hour, dom, mon, dow = f
        if mon != "*":
            months = _expand(mon, 1, 12) or []
            return _max_gap(months, 12) * 31 * 24.0
        if dom != "*":
            if dom.startswith("*/"):
                return int(dom[2:]) * 24.0
            days = _expand(dom, 1, 31) or []
            return _max_gap(days, 31) * 24.0 if len(days) > 1 else 31 * 24.0
        if dow != "*":
            return _max_gap(_expand(dow, 0, 7) or [], 7) * 24.0
        if hour != "*":
            return float(_max_gap(_expand(hour, 0, 23) or [], 24))
        return 1.0
    except (ValueError, IndexError):
        return None


def crons_of(text: str) -> list[str]:
    return [m.group(1) for ln in text.splitlines() if not ln.lstrip().startswith("#") for m in CRON_RE.finditer(ln)]


ON_RE = re.compile(r"""^["']?on["']?\s*:\s*(.*?)\s*(?:#.*)?$""")


def triggers_of(text: str) -> set[str]:
    """The events a workflow file listens to (`on: push`, `on: [push, pull_request]` or the keys of the `on:` block)."""
    lines = text.splitlines()
    for i, ln in enumerate(lines):
        m = ON_RE.match(ln)
        if not m:
            continue
        if m.group(1):
            return {x.strip() for x in m.group(1).strip("[]").split(",") if x.strip()}
        keys: set[str] = set()
        indent = None
        for nxt in lines[i + 1:]:
            if not nxt.strip() or nxt.lstrip().startswith("#"):
                continue
            if not nxt[0].isspace():
                break
            ind = len(nxt) - len(nxt.lstrip())
            indent = ind if indent is None else indent
            k = re.match(r"\s*([A-Za-z_]+)\s*:", nxt)
            if ind == indent and k:
                keys.add(k.group(1))
        return keys
    return set()


def read_workflow_file(repo: str, path: str, workspace: Path, run: Run) -> str | None:
    """The workflow file on origin/<default branch> of the local checkout; gh contents when the checkout lacks it."""
    branch = default_branch(repo)
    d = workspace / REPO_DIRS.get(repo, "")
    if (d / ".git").exists():
        r = run(["git", "-C", str(d), "show", f"origin/{branch}:{path}"], capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            return r.stdout
    r = run(["gh", "api", "-X", "GET", "-H", "Accept: application/vnd.github.raw",
             f"repos/{ORG}/{repo}/contents/{path}?ref={branch}"], capture_output=True, text=True, timeout=60)
    return r.stdout if r.returncode == 0 else None


def check_schedules(repo: str, wfs: list[dict], texts: dict, run: Run, now: datetime, grace: float) -> list[dict]:
    out = []
    for wf in wfs:
        if wf.get("state") == "disabled_inactivity":
            out.append(line("schedule", "RED", f"{repo} {wf.get('name')}: GitHub disabled the workflow for "
                                               "inactivity (its schedule no longer fires); enable it again",
                            wf.get("html_url")))

    def one(wf: dict) -> dict | None:
        text = texts.get(wf.get("path"))
        if text is None:
            return None  # a listed workflow whose file left the default branch has no schedule to check
        periods = [p for p in (cron_period_hours(c) for c in crons_of(text)) if p]
        if not periods:
            return None
        allowed = min(periods) + grace
        runs = gh_json(f"repos/{ORG}/{repo}/actions/workflows/{wf['id']}/runs?event=schedule&per_page=1",
                       ".workflow_runs", run)
        if runs is None:
            return line("schedule", "UNKNOWN", f"{repo} {wf.get('name')}: scheduled runs not read")
        if not runs:
            age = hours_since(wf.get("created_at"), now)
            if age is not None and age > allowed:
                return line("schedule", "RED", f"{repo} {wf.get('name')}: its cron never fired (workflow added "
                                               f"{str(wf.get('created_at'))[:10]})", wf.get("html_url"))
            return None
        age = hours_since(runs[0].get("created_at"), now)
        if age is not None and age > allowed:
            return line("schedule", "RED", f"{repo} {wf.get('name')}: last scheduled run {fmt_h(age)} ago "
                                           f"(cron every ~{fmt_h(min(periods))}, allowed {fmt_h(allowed)})",
                        runs[0].get("html_url"))
        return None

    return out + [x for x in pmap(one, [w for w in wfs if w.get("state") == "active"]) if x]


def check_never_ran(repo: str, wfs: list[dict], texts: dict, run: Run, now: datetime, days: float) -> list[dict]:
    """S313 lesson 459: a new workflow must run for real once before the work is reported done. A scheduled one is
    covered by check_schedules ("its cron never fired"); this lists an active, recently added workflow without a cron
    (dispatch-only, paths-filtered, workflow_run; a reusable workflow_call-only file is skipped) that has no run of any event `days` after it was added."""
    def one(wf: dict) -> dict | None:
        text = texts.get(wf.get("path"))
        if text is None or crons_of(text) or str(wf.get("path", "")).startswith("dynamic/"):
            return None
        if triggers_of(text) <= {"workflow_call"}:
            return None  # a reusable workflow runs in its callers' repos, never under its own name
        age = hours_since(wf.get("created_at"), now)
        if age is None or age < days * 24 or age > NEVER_RAN_WINDOW_DAYS * 24:
            return None
        total = gh_json(f"repos/{ORG}/{repo}/actions/workflows/{wf['id']}/runs?per_page=1", ".total_count", run)
        if total != 0:
            return None  # ran at least once, or not readable (the main-red / schedule reads report gh failures)
        return line("schedule", "RED", f"{repo} {wf.get('name')}: no run of any event since it was added "
                                       f"{str(wf.get('created_at'))[:10]} ({fmt_h(age)} ago): run it once for real "
                                       f"(workflow_dispatch or a PR that touches its paths) before calling it done",
                    wf.get("html_url"))

    return [x for x in pmap(one, [w for w in wfs if w.get("state") == "active"]) if x]


# --- schema reference: migrations, drift, RLS -----------------------------------------------------------------------

def read_reference(root: Path, run: Run, before: datetime | None = None) -> tuple[str | None, str]:
    """(text, where) of the schema reference on origin/master (or its version as of `before`)."""
    rev = "origin/master"
    if before is not None:
        r = run(["git", "-C", str(root), "log", "-1", "--format=%H", f"--before={before.isoformat()}", rev, "--",
                 REF_PATH], capture_output=True, text=True, timeout=30)
        sha = (r.stdout or "").strip() if r.returncode == 0 else ""
        if not sha:
            return None, f"no version before {before.date()}"
        rev = sha
    r = run(["git", "-C", str(root), "show", f"{rev}:{REF_PATH}"], capture_output=True, text=True, timeout=60)
    if r.returncode == 0:
        return r.stdout, rev
    if before is None and (root / REF_PATH).exists():
        return (root / REF_PATH).read_text(encoding="utf-8"), "working tree"
    return None, f"git show {rev} failed"


def applied_versions(ref: str) -> dict[str, int]:
    head = next((ln for ln in ref.splitlines()[:20] if "Latest migration per owner" in ln), "")
    return {REF_OWNER[m.group(1)]: int(m.group(2)) for m in LATEST_RE.finditer(head)}


def ref_line(ref: str, now: datetime) -> dict:
    m = VERIFIED_RE.search(ref[:4000])
    if not m:
        return line("schema-drift", "INFO", "schema reference: no Verified line")
    age = hours_since(m.group(1).replace(" ", "T") + ":00+00:00", now) or 0.0
    return line("schema-drift", "INFO", f"schema reference verified {m.group(1)} UTC ({fmt_h(age)} ago)")


def check_rls(ref: str) -> list[dict]:
    m = RLS_RE.search(ref[:8000])
    if not m:
        return [line("rls", "UNKNOWN", "schema reference has no RLS catalogue guard total")]
    n = int(m.group(1))
    if n:
        return [line("rls", "RED", f"RLS catalogue guard: {n} unallowlisted violation(s) in the latest schema dump: "
                                   "fix the object or allowlist it with a reason (section 'RLS catalogue guard (X2)')")]
    return [line("rls", "INFO", "RLS catalogue guard: 0 unallowlisted violations")]


def drift_open(ref: str) -> tuple[str, int] | None:
    m = DRIFT_RE.search(ref)
    if not m:
        return None
    return m.group(1), int(m.group(2) or 0)


def check_schema_drift(ref: str, old: str | None, old_where: str, days: int) -> list[dict]:
    cur = drift_open(ref)
    if cur is None:
        return [line("schema-drift", "UNKNOWN", "schema reference has no drift verdict")]
    verdict, n = cur
    prev = drift_open(old) if old else None
    if prev is None:
        return [line("schema-drift", "INFO", f"schema drift: verdict {verdict}, {n} open finding(s) "
                                             f"(no reference {days} days ago to compare: {old_where})")]
    if n > prev[1]:
        return [line("schema-drift", "RED", f"schema drift growing: {prev[1]} -> {n} open finding(s) in {days} days "
                                            "(a manual change on Dev hides in a drift that never cleans): decide each "
                                            "new finding (AA-CIS-Infra db/schema_drift_decisions.json) or fix it")]
    return [line("schema-drift", "INFO", f"schema drift: verdict {verdict}, {n} open finding(s) "
                                         f"({prev[1]} {days} days ago)")]


def schema_bot_prs(run: Run) -> list[str]:
    """Open bot/db-schema-reference PRs on the root repo (DB Schema Dump publishes the newer reference there)."""
    urls = gh_json(f"repos/{ORG}/AA-Ecosys/pulls?state=open&head={ORG}:{SCHEMA_BOT_HEAD}", "[.[].html_url]", run)
    return [str(u) for u in urls] if isinstance(urls, list) else []


def check_migrations(ref: str, run: Run, now: datetime, grace: float) -> list[dict]:
    out = _check_migrations(ref, run, now, grace)
    bot = schema_bot_prs(run)
    if not bot:
        return out
    # S313 lesson 259: the reference on master lags while the dump bot PR waits; "merged but not applied" is then
    # usually false. Say so once and keep the lines as information.
    stale = [x for x in out if x["level"] == "RED"]
    if not stale:
        return out
    return [line("migration", "INFO", f"schema reference stale: merge the bot PR ({', '.join(bot)}), then read "
                                      "these again", bot[0])] + \
        [dict(x, level="INFO", text=x["text"] + " [reference stale: bot PR open]") if x in stale else x for x in out]


def _check_migrations(ref: str, run: Run, now: datetime, grace: float) -> list[dict]:
    applied = applied_versions(ref)
    if len(applied) < len(OWNERS):
        return [line("migration", "UNKNOWN", "schema reference has no 'Latest migration per owner' line for every "
                                             f"owner (found {sorted(applied)})")]

    def one(owner: str) -> list[dict]:
        repo, folder, prefix = OWNERS[owner]
        names = gh_json(f"repos/{ORG}/{repo}/contents/{folder}?ref={default_branch(repo)}",
                        '[.[] | select(.type == "file") | .name]', run)
        if names is None:
            return [line("migration", "UNKNOWN", f"{owner}: {repo} {folder} not listed")]
        pending = sorted((int(m.group(1)), n) for n in names if (m := MIGRATION_FILE.match(n))
                         and int(m.group(1)) > applied[owner])
        out = []
        for num, name in pending[:5]:
            dates = gh_json(f"repos/{ORG}/{repo}/commits?path={folder}/{name}&sha={default_branch(repo)}&per_page=1",
                            "[.[].commit.committer.date]", run)
            key = f"{prefix}{num:03d}"
            if not dates:
                out.append(line("migration", "UNKNOWN", f"{owner} {key}: merge time not read"))
                continue
            age = hours_since(dates[0], now) or 0.0
            text = (f"{owner} {key} ({name}) merged on {repo} main {fmt_h(age)} ago, not applied on Dev (latest "
                    f"applied {prefix}{applied[owner]:03d} per the schema reference)")
            out.append(line("migration", "RED" if age > grace else "INFO",
                            text + (": check its copy PR and the Infra Migration Apply run" if age > grace
                                    else " (in the copy / apply pipeline)")))
        if len(pending) > 5:
            out.append(line("migration", "RED", f"{owner}: {len(pending) - 5} more migration(s) not applied"))
        return out

    return [x for group in pmap(one, list(OWNERS)) for x in group]


# --- Terraform drift (AA-CIS-Infra) ---------------------------------------------------------------------------------

def drift_counts(run_id: int, run: Run) -> tuple[dict[str, tuple[int, int]], dict[str, str]] | None:
    """From a Terraform Drift run's annotations: ({root: (planned changes, changed outside Terraform)},
    {root: why the check failed}), or None when the annotations cannot be read."""
    jobs = gh_json(f"repos/{ORG}/AA-CIS-Infra/actions/runs/{run_id}/jobs", ".jobs", run)
    if not isinstance(jobs, list):
        return None
    counts: dict[str, tuple[int, int]] = {}
    failed: dict[str, str] = {}
    for job in jobs:
        if job.get("conclusion") == "skipped" or not job.get("id"):
            continue
        notes = gh_json(f"repos/{ORG}/AA-CIS-Infra/check-runs/{job['id']}/annotations", ".", run)
        if not isinstance(notes, list):
            return None
        for n in notes:
            msg = n.get("message") or ""
            if n.get("title") == TF_DRIFT_TITLE:
                m = TF_DRIFT_MSG.match(msg)
                if m:
                    counts[m.group("root").strip("`")] = (int(m.group("n")), int(m.group("m")))
            elif n.get("title") in TF_CHECK_FAILED_TITLES:
                m = TF_ROOT_MSG.match(msg)
                root = (m.group("root") if m else job.get("name") or "?").strip("`")
                failed[root] = (m.group("why") if m else msg).strip()[:200] or "no message"
    return counts, failed


def check_terraform(run: Run) -> list[dict]:
    runs = gh_json(f"repos/{ORG}/AA-CIS-Infra/actions/workflows/{TF_DRIFT_WORKFLOW}/runs?branch=main&status=completed"
                   "&per_page=10", ".workflow_runs", run)
    if runs is None:
        return [line("terraform", "UNKNOWN", "Terraform Drift runs not read")]
    done = [r for r in runs if r.get("event") in ("schedule", "workflow_dispatch")
            and r.get("conclusion") in ("success", "failure")][:2]
    if not done:
        return [line("terraform", "UNKNOWN", "no finished Terraform Drift run on main")]
    url = done[0].get("html_url")
    parsed = drift_counts(done[0]["id"], run) if done[0]["conclusion"] == "failure" else ({}, {})
    if parsed is None:
        return [line("terraform", "UNKNOWN", "Terraform Drift annotations not read", url)]
    latest, failed = parsed
    when = str(done[0].get("created_at"))[:16]
    out = [line("terraform", "RED", f"Terraform {root}: the plan of main is not empty ({n} change(s), {m} changed "
                                    f"outside Terraform; drift run {when}Z): apply main if the code is right "
                                    "(merged but not applied), else fix the code or revert the manual change", url)
           for root, (n, m) in sorted(latest.items()) if n or m]
    out += [line("terraform", "RED", f"Terraform {root}: drift check failed, drift unknown ({why}; drift run {when}Z): "
                                     "fix the access or provider error and rerun Terraform Drift", url)
            for root, why in sorted(failed.items())]
    if len(done) > 1:
        prev_parsed = drift_counts(done[1]["id"], run) if done[1]["conclusion"] == "failure" else ({}, {})
        before = prev_parsed[0] if prev_parsed is not None else None
        for root, (_, m) in sorted(latest.items()):
            prev = (before or {}).get(root, (0, 0))[1]
            if before is not None and m > prev:
                out.append(line("terraform", "RED", f"Terraform {root}: changes outside Terraform growing {prev} -> {m} "
                                                    "since the run before", url))
    if out:
        return out
    if done[0]["conclusion"] == "failure":
        # A red run with no drift and no check-failed annotation (a setup step failed, or every root read 0/0):
        # never a silent pass.
        return [line("terraform", "UNKNOWN", f"Terraform Drift run {when}Z failed without a drift result; read the run",
                     url)]
    return [line("terraform", "INFO", f"Terraform drift: every root in sync (run {when}Z)")]


# --- Delivery metrics data age ---------------------------------------------------------------------------------------

def check_delivery(run: Run, now: datetime, hours: float) -> list[dict]:
    runs = gh_json(f"repos/{ORG}/AA-Ecosys/actions/workflows/{DELIVERY_WORKFLOW}/runs?branch=master&status=success"
                   "&per_page=10", ".workflow_runs", run)
    if runs is None:
        return [line("delivery", "UNKNOWN", "Delivery metrics runs not read")]
    good = [r for r in runs if r.get("event") != "pull_request"]
    if not good:
        return [line("delivery", "RED", "Delivery metrics: no green collect on master in the last 10 runs")]
    age = hours_since(good[0].get("updated_at") or good[0].get("created_at"), now) or 0.0
    text = f"Delivery metrics data {fmt_h(age)} old (last green collect {str(good[0].get('updated_at'))[:16]}Z, " \
           f"{good[0].get('event')})"
    return [line("delivery", "RED" if age > hours else "INFO", text + (f": limit {hours:g} h" if age > hours else ""),
                 good[0].get("html_url"))]


# --- dirty main checkouts -------------------------------------------------------------------------------------------

def main_checkout(start: Path, run: Run) -> Path:
    """The workspace's main checkout, also when this runs from a git worktree (the common .git dir's parent)."""
    r = run(["git", "-C", str(start), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, timeout=30)
    common = (r.stdout or "").strip()
    return Path(common).parent if r.returncode == 0 and common else start


def check_dirty(workspace: Path, run: Run) -> list[dict]:
    out = []
    for repo, rel in REPO_DIRS.items():
        d = workspace / rel
        if not (d / ".git").exists():
            continue
        r = run(["git", "-C", str(d), "status", "--porcelain=v1", "--branch"], capture_output=True, text=True,
                timeout=30)
        if r.returncode != 0:
            out.append(line("dirty", "UNKNOWN", f"{repo}: git status failed"))
            continue
        lines = (r.stdout or "").splitlines()
        head = lines[0] if lines and lines[0].startswith("## ") else ""
        files = [x[3:] for x in lines if not x.startswith("## ")]
        branch = head[3:].split("...")[0].split(" ")[0] if head else "?"
        ahead = re.search(r"ahead (\d+)", head)
        problems = []
        if branch != default_branch(repo):
            problems.append(f"on branch {branch}, not {default_branch(repo)}")
        if files:
            problems.append(f"{len(files)} changed/untracked file(s): {', '.join(files[:3])}"
                            + (" ..." if len(files) > 3 else ""))
        if ahead:
            problems.append(f"{ahead.group(1)} local commit(s) not on origin")
        if problems:
            out.append(line("dirty", "RED", f"main checkout {rel if rel != '.' else 'root'} ({repo}): "
                                            + "; ".join(problems)))
    return out or [line("dirty", "INFO", "every main checkout is clean on its default branch")]


# GRD-20 (S311): the copy of the aa-session skill Claude loads lives outside the repo (claude.ai skill sync); when
# it is older than the repo copy the session-start ritual runs old rules (S310: the loaded copy still listed 9 services
# and counted WIP from In Progress only). Several synced folders can exist (one per account / org): the newest counts.
LOADED_SKILL_GLOB = "~/.claude/skills/synced/*/aa-session/SKILL.md"
SKILL_REL = "skill/aa-session/SKILL.md"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_skill(workspace: Path, run: Run, pattern: str = LOADED_SKILL_GLOB) -> list[dict]:
    """One line comparing the loaded aa-session skill with the repo copy on origin/master (else the working file)."""
    loaded = sorted(glob.glob(os.path.expanduser(pattern)), key=lambda f: (os.path.getmtime(f), f))
    if not loaded:
        return [line("skill", "INFO", f"aa-session skill: loaded copy not found ({pattern})")]
    r = run(["git", "-C", str(workspace), "show", f"origin/master:{SKILL_REL}"], capture_output=True, text=True,
            timeout=30)
    repo = r.stdout if r.returncode == 0 and r.stdout else None
    where = "origin/master"
    if repo is None:
        try:
            repo, where = (workspace / SKILL_REL).read_text(encoding="utf-8"), "the working tree"
        except OSError:
            return [line("skill", "UNKNOWN", f"aa-session skill: {SKILL_REL} not read (git show and the file)")]
    newest = loaded[-1]
    try:
        have = Path(newest).read_text(encoding="utf-8")
    except OSError:
        return [line("skill", "UNKNOWN", f"aa-session skill: loaded copy {newest} not readable")]
    more = f", newest of {len(loaded)} synced copies" if len(loaded) > 1 else ""
    if _sha(have) == _sha(repo):
        return [line("skill", "INFO", f"aa-session skill: the loaded copy matches {SKILL_REL} on {where} "
                                      f"(sha256 {_sha(repo)[:12]}{more})")]
    day = datetime.fromtimestamp(os.path.getmtime(newest), timezone.utc).strftime("%Y-%m-%d")
    return [line("skill", "WARN", f"aa-session skill: the loaded copy ({day}{more}, sha256 {_sha(have)[:12]}) differs "
                                  f"from {SKILL_REL} on {where} (sha256 {_sha(repo)[:12]}): follow the repo copy; "
                                  f"upload a fresh zip (tools/skills/package_skills.sh aa-session)")]


# --- driver -----------------------------------------------------------------------------------------------------------

def collect(run: Run = subprocess.run, now: datetime | None = None, thresholds: dict | None = None,
            only: tuple[str, ...] = CHECKS, root: Path | None = None, profile: str | None = None,
            skill_glob: str | None = None) -> list[dict]:
    now = now or datetime.now(timezone.utc)
    t = {**THRESHOLDS, **(thresholds or {})}
    root = root or Path(__file__).resolve().parents[2]
    workspace = main_checkout(root, run)
    out: list[dict] = []
    if "alarm" in only:
        if profile is None:
            from ship_common import aws_profile
            profile = aws_profile()
        out += check_alarms(run, now, t["alarm_hours"], profile)
    if "main-red" in only or "schedule" in only:
        for repo in REPOS:
            wfs = list_workflows(repo, run)
            if wfs is None:
                out.append(line("main-red", "UNKNOWN", f"{repo}: workflows not listed (gh login, rate limit)"))
                continue
            active = [w for w in wfs if w.get("state") == "active"]
            texts = dict(zip([w.get("path") for w in active],
                             pmap(lambda w: read_workflow_file(repo, w.get("path", ""), workspace, run), active)))
            if "main-red" in only:
                out += check_main_red(repo, wfs, texts, run, now, t["main_red_hours"])
            if "schedule" in only:
                out += check_schedules(repo, wfs, texts, run, now, t["schedule_grace_hours"])
                out += check_never_ran(repo, wfs, texts, run, now, t["never_ran_days"])
    if {"migration", "schema-drift", "rls"} & set(only):
        ref, where = read_reference(workspace, run)
        if ref is None:
            out.append(line("schema-drift", "UNKNOWN", f"schema reference not read ({where})"))
        else:
            out.append(ref_line(ref, now))
            if "rls" in only:
                out += check_rls(ref)
            if "schema-drift" in only:
                days = int(t["drift_baseline_days"])
                old, old_where = read_reference(workspace, run, now - timedelta(days=days))
                out += check_schema_drift(ref, old, old_where, days)
            if "migration" in only:
                out += check_migrations(ref, run, now, t["migration_grace_hours"])
    if "terraform" in only:
        out += check_terraform(run)
    if "delivery" in only:
        out += check_delivery(run, now, t["delivery_age_hours"])
    if "dirty" in only:
        out += check_dirty(workspace, run)
    if "skill" in only:
        out += check_skill(workspace, run, skill_glob or LOADED_SKILL_GLOB)
    order = {"RED": 0, "UNKNOWN": 1, "WARN": 2, "INFO": 3}
    out.sort(key=lambda x: order.get(x["level"], 9))
    return out


def render(lines: list[dict]) -> list[str]:
    mark = {"RED": "RED ", "UNKNOWN": "??? ", "WARN": "WARN", "INFO": "    "}
    return [f"{mark.get(x['level'], x['level'])} [{x['check']}] {x['text']}" + (f"  {x['url']}" if x.get("url") else "")
            for x in lines]


def exit_code(lines: list[dict]) -> int:
    if any(x["level"] == "RED" for x in lines):
        return 1
    return 2 if any(x["level"] == "UNKNOWN" for x in lines) else 0


def add_threshold_args(ap: argparse.ArgumentParser) -> None:
    for key, value in THRESHOLDS.items():
        ap.add_argument("--" + key.replace("_", "-"), type=float, default=value, help=f"(default {value})")


def thresholds_from(a: argparse.Namespace) -> dict:
    return {k: getattr(a, k) for k in THRESHOLDS}


def main(argv: list[str] | None = None, run: Run = subprocess.run, now: datetime | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--only", help=f"comma-separated subset of {','.join(CHECKS)}")
    add_threshold_args(ap)
    a = ap.parse_args(argv)
    only = tuple(x.strip() for x in a.only.split(",")) if a.only else CHECKS
    unknown = set(only) - set(CHECKS)
    if unknown:
        ap.error(f"unknown check(s): {', '.join(sorted(unknown))}")
    lines = collect(run, now, thresholds_from(a), only)
    if a.json:
        print(json.dumps({"lines": lines, "red": sum(x["level"] == "RED" for x in lines)}, indent=1))
    else:
        print(f"Session-start RED lines (AA-1270): {sum(x['level'] == 'RED' for x in lines)} red")
        for text in render(lines):
            print(text)
    return exit_code(lines)


if __name__ == "__main__":
    sys.exit(main())
