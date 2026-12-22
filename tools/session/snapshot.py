#!/usr/bin/env python3
"""Session snapshot (AA-1418): every session start / end check in one call, a short OK / DRIFT summary on stdout and
the raw evidence in a state-snapshot.md file.

Before S313 the orchestrator ran ~30 checks by hand at each session start and end (skill aa-session "Bắt đầu phiên"
step 2 and "Kết thúc phiên" step 2): STS, 8 ECS services and their task definition revisions, 5 health endpoints and
their git_sha, the latest migration of each owner, 3 job tables, the AI gateway, head / PRs / CI of 7 repos, the guard
runs, the ops calendar, the plan WIP line and the lane worktrees. Each check cost a tool call and loaded raw output
into the model's context; this tool runs them and keeps the raw output in a file.

    python3 tools/session/snapshot.py                                   # read-only sections, summary only
    python3 tools/session/snapshot.py --out docs/audits/<dir>/state-snapshot.md
    python3 tools/session/snapshot.py --section ecs,health,migrations   # a subset
    python3 tools/session/snapshot.py --live --out <path>               # + job tables and AI gateway (orchestrator)
    python3 tools/session/snapshot.py --json
    python3 tools/session/snapshot.py --measure S313                    # + the process numbers of a session
    python3 tools/session/snapshot.py --live --section sellable --pilot-list .tmp-session/<file>.md   # + the pilot set
    python3 tools/session/snapshot.py --section alerts                  # every alert source (hourly in a session)
    python3 tools/session/snapshot.py --section alerts --alerts-since 2h   # another window: ISO time, Nh, Nd, S<nnn>

Sections (--section, comma-separated; default all): sts, ecs, health, migrations, jobs, gateway, repos (with the main
checkout's .claude settings and hooks against origin/master), guards, calendar, plan, lanes, host (free space of the
Windows drive that holds the WSL disk, package caches, the gh version, the agent memory index MEMORY.md at most 60
entries: tools/docs/check_memory_cap.py), process (with --measure S<nnn>: W, W per
PR, tool calls, lanes and first PR of that session from its transcripts, tools/session/measure.py; /aa-start passes the
previous session, /aa-end the current one), alerts (AA-1454: one line per alert source since the previous session close:
CloudWatch alarms, GuardDuty findings, the aa-sec-* / aa-identity-* EventBridge rules (with the newest raw events of
the security events log group when one matched), ops_alert_email jobs with --live, AWS Budgets), sellable (AA-1465, live
step: the tours an agency can buy today, in total and per country, out of the live tours = the rows of catalog.v_tour;
Booking computes it, tools/session/sellable_today.py). Each gives OK, WARN (worth a line, not a failure), DRIFT (state differs from what it should be),
RED (alerts: an alert to fix or explain), UNKNOWN (a source could not be read: never a silent pass) or SKIP (not run).

Live steps. `jobs`, `gateway`, `sellable` and the alert-mail line of `alerts` run scripts inside the app containers through tools/ecs/ecsx.sh (ECS exec). They run
only with --live and never inside a subagent: the subagent guardrail hook reads only the command line, so a script
that runs ECS exec internally would let a subagent past it (AA-1418 problem 4). Three layers:
  1. without --live they print "not run (live step: orchestrator, --live)";
  2. with --live the script refuses (section "not run (subagent)") when AA_SUBAGENT is set or when this file or the
     working directory is inside a lane worktree (.tmp-session/wt/), where every subagent of a workflow works;
  3. .claude/hooks/subagent-guardrails.d/50-aa.txt refuses a subagent command naming this script with --live.

Everything else is read-only: one-line AWS CLI calls (profile from AA_AWS_PROFILE, default aa365-sso; region
us-west-1; stdin closed so a lapsed session fails instead of prompting), public health GETs, `gh` reads, local git
(`git fetch` of the workspace checkouts unless --no-fetch) and the existing session-start tools, run as subprocesses:
tools/github/ship_common.py (session expiry), guard_runs.py (with start_red.py), ci_hygiene.py,
tools/ops/ops_calendar.py status, tools/linear/plan_sync.py --validate, tools/llm/gateway_status.py.

The evidence file holds names and numbers only: 12-digit numbers and ARNs are masked before anything is written or
printed, and e-mail addresses too. Exit: 0 no DRIFT / RED | 1 a DRIFT or RED | 2 neither but an UNKNOWN.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

HERE = Path(__file__).resolve().parent
CHECKOUT = HERE.parents[1]  # the root checkout this file is in (main checkout or a worktree)
sys.path.insert(0, str(CHECKOUT / "tools" / "github"))
sys.path.insert(0, str(CHECKOUT / "tools" / "linear"))

import ship_common  # noqa: E402
from guard_runs import ORG, default_branch  # noqa: E402
from plan_sync import ACCOUNT_ID, ARN  # noqa: E402
from start_red import OWNERS, REF_PATH, applied_versions  # noqa: E402

REGION = "us-west-1"
CLUSTER = "aa-cis-dev-cluster"
SERVICES = ("aa-cis-dev-api", "aa-cis-dev-worker", "aa-cis-dev-admin", "aa-booking-dev-api", "aa-booking-dev-admin",
            "aa-crm-dev-api", "aa-crm-dev-web", "aa-tripplanner-dev-web")
# acc2 ends in these digits (a suffix, not an account ID: the full number never goes into the public repo).
ACC2_SUFFIX = "5195"
SECTIONS = ("sts", "ecs", "health", "migrations", "jobs", "gateway", "repos", "guards", "calendar", "plan", "lanes",
            "host", "process", "sellable", "alerts")
LIVE_SECTIONS = frozenset({"jobs", "gateway", "sellable"})
# The repos of the session-end check: the root repo and the six app / infra repos (local dir under the workspace).
REPOS = {"AA-Ecosys": "", "AA-CIS-App": "apps/AA-CIS-App", "AA-Booking": "apps/AA-Booking",
         "AA-Partner": "apps/AA-Partner", "AA-TripPlanner-Web": "apps/AA-TripPlanner-Web",
         "AA-CIS-Infra": "infra/AA-CIS-Infra", "AA-Website": "apps/AA-Website"}
# Health endpoints: (name, url, ECS service whose image tag the git_sha must match, schema owner or None).
HEALTH = (
    ("cis-api", "https://api-cis.lumiguides.it.com/health/ready", "aa-cis-dev-api", "cis"),
    ("booking-api", "https://api-booking.lumiguides.it.com/booking/health", "aa-booking-dev-api", None),
    ("booking-ready", "https://api-booking.lumiguides.it.com/booking/health/ready", None, "booking"),
    ("crm-api", "https://portal.lumiguides.it.com/crm/health", "aa-crm-dev-api", None),
    ("crm-ready", "https://portal.lumiguides.it.com/crm/health/ready", None, "crm"),
    ("crm-web", "https://portal.lumiguides.it.com/healthz", "aa-crm-dev-web", None),
    ("tp-web", "https://tripplanner.lumiguides.it.com/api/health", "aa-tripplanner-dev-web", None),
)
KEY_PREFIX = {"cis": "", "booking": "bk-", "crm": "crm-", "tripplanner": "tp-"}
# Job tables: (table, service whose container reads it with its own DATABASE_URL).
JOB_TABLES = (("shared.job", "aa-cis-dev-api"), ("booking.job", "aa-booking-dev-api"), ("crm.job", "aa-crm-dev-api"))
# AA-1425 (S313 lessons 313, 332, 220): the host section.
HOST_DRIVE = Path("/mnt/d")   # the WSL disk image grows on this drive and never shrinks by itself
HOST_MIN_FREE_GB = 20.0
CACHE_DIRS = ("~/.cache/uv", "~/.npm")
GH_MIN = (2, 72)  # older gh (Ubuntu's 2.45) fails `gh pr edit` on the retired project API
GH_VERSION = re.compile(r"gh version (\d+)\.(\d+)(?:\.(\d+))?")
LEVELS = ("RED", "DRIFT", "UNKNOWN", "WARN", "OK", "SKIP")
# A header, one line per section, the alerts section one line per source (AA-1454), then further DRIFT / UNKNOWN lines.
SUMMARY_MAX_LINES = 21
PILOT_LIST_SIZE = 45  # the owner session sheet asks for about 40 candidates, the issue for at least 40 (AA-1465)
# Sections whose every check is a summary line (one per source), in their own order.
EVERY_LINE_SECTIONS = frozenset({"alerts"})
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


# ------------------------------------------------------------------------------------------------- plumbing

@dataclass
class Result:
    rc: int
    out: str = ""
    err: str = ""

    @property
    def ok(self) -> bool:
        return self.rc == 0


class Runner(ship_common.Runner):
    """ship_common.Runner (run / now, so ship_common.sts_expiry_line takes it) plus env and cwd for a command."""

    def run(self, argv: list[str], timeout: float | None = 120, input_text: str | None = None,  # type: ignore[override]
            env: dict | None = None, cwd: str | None = None) -> Result:
        try:
            p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL,
                               env={**os.environ, **env} if env else None, cwd=cwd)
        except subprocess.TimeoutExpired:
            return Result(124, "", f"timed out after {timeout}s")
        except FileNotFoundError as e:
            return Result(127, "", str(e))
        return Result(p.returncode, p.stdout or "", p.stderr or "")


Fetch = Callable[[str], tuple[int, str]]


def http_get(url: str, timeout: float = 20) -> tuple[int, str]:
    """(HTTP status, body) of a public GET; (0, reason) when the request failed."""
    req = urllib.request.Request(url, headers={"User-Agent": "aa-session-snapshot"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 - fixed https URLs above
            return resp.status, resp.read(200_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, (e.read(2000) or b"").decode("utf-8", "replace")
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        return 0, str(getattr(e, "reason", e))


@dataclass
class Check:
    section: str
    level: str
    text: str
    evidence: list[str] = field(default_factory=list)


def scrub(text: str) -> str:
    """No account ID, ARN or e-mail address in anything printed or written (public repo; plan_sync's patterns)."""
    return EMAIL.sub("<email>", ARN.sub("<arn>", ACCOUNT_ID.sub("<account>", text)))


def worst(checks: list[Check]) -> str:
    levels = {c.level for c in checks}
    return next((lv for lv in LEVELS if lv in levels), "SKIP")


def first_line(r: Result) -> str:
    lines = [x for x in (r.err or r.out).splitlines() if x.strip()]
    return lines[0].strip()[:200] if lines else f"exit {r.rc}"


def pmap(fn, items: list, workers: int = 8) -> list:
    if len(items) <= 1:
        return [fn(x) for x in items]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(fn, items))


def in_lane_worktree(path: Path | str) -> bool:
    return "/.tmp-session/wt/" in str(path).replace("\\", "/") + "/"


def subagent_reason(env: dict | None = None, here: Path | str = HERE, cwd: str | None = None) -> str | None:
    """Why this process counts as a subagent (live steps refused), or None for the orchestrator."""
    env = os.environ if env is None else env
    if env.get("AA_SUBAGENT", "").strip() not in ("", "0"):
        return "AA_SUBAGENT is set"
    if in_lane_worktree(here):
        return "the script runs from a lane worktree (.tmp-session/wt/)"
    cwd = os.getcwd() if cwd is None else cwd
    if in_lane_worktree(cwd):
        return "the working directory is a lane worktree (.tmp-session/wt/)"
    return None


# ------------------------------------------------------------------------------------------------- context

class Context:
    """Shared state of one snapshot run: runner, HTTP, profile, the workspace and cached reads (ECS, health)."""

    def __init__(self, runner: Runner | None = None, fetch: Fetch = http_get, profile: str | None = None,
                 workspace: Path | None = None, tools_root: Path = CHECKOUT, live: bool = False,
                 subagent: str | None = None, fetch_git: bool = True, now: datetime | None = None,
                 statvfs: Callable[[str], os.statvfs_result] = os.statvfs, measure_session: str | None = None,
                 transcripts: Path | None = None, memory_index: Path | None = None,
                 alerts_since: str | None = None, pilot_list: Path | None = None):
        self.runner = runner or Runner()
        self.fetch = fetch
        self.profile = profile or ship_common.aws_profile()
        self.workspace = workspace or ship_common.ROOT
        self.tools_root = tools_root
        self.live = live
        self.subagent = subagent
        self.fetch_git = fetch_git
        self.statvfs = statvfs
        self.measure_session = measure_session
        self.transcripts = transcripts
        self.memory_index = memory_index
        self.alerts_since = alerts_since
        self.pilot_list = pilot_list
        self.now = now or datetime.now(timezone.utc)
        self._ecs: dict | None = None
        self._health: dict | None = None
        self._fetched: set[str] = set()
        self.lock = threading.RLock()  # sections run in parallel; the ECS / health caches and fetches are shared

    def aws(self, *args: str, timeout: float = 60) -> Result:
        return self.runner.run(["aws", *args, "--profile", self.profile, "--region", REGION, "--output", "json",
                                "--no-cli-pager"], timeout=timeout)

    def aws_json(self, *args: str) -> tuple[object | None, str]:
        r = self.aws(*args)
        if not r.ok:
            return None, first_line(r)
        try:
            return json.loads(r.out or "null"), ""
        except json.JSONDecodeError:
            return None, "output is not JSON"

    def tool(self, rel: str, *args: str, timeout: float = 600) -> Result:
        return self.runner.run([sys.executable, str(self.tools_root / rel), *args], timeout=timeout,
                               cwd=str(self.workspace))

    def git(self, rel_dir: str, *args: str, timeout: float = 60) -> Result:
        return self.runner.run(["git", "-C", str(self.workspace / rel_dir), *args], timeout=timeout)

    def git_fetch(self, rel_dir: str) -> None:
        with self.lock:
            if self.fetch_git and rel_dir not in self._fetched:
                self._fetched.add(rel_dir)
                self.git(rel_dir, "fetch", "-q", "origin", timeout=120)


# ------------------------------------------------------------------------------------------------- sections

def sec_sts(ctx: Context) -> list[Check]:
    doc, why = ctx.aws_json("sts", "get-caller-identity")
    if doc is None:
        return [Check("sts", "UNKNOWN", f"STS {ctx.profile}: not signed in ({why}); tech lead runs: "
                                        f"{ship_common.renew_hint(ctx.profile)}")]
    account = str((doc or {}).get("Account", ""))
    acc_ok = account.endswith(ACC2_SUFFIX)
    code, line = ship_common.sts_expiry_line(ctx.runner, ctx.profile)
    level = "OK" if acc_ok and code == 0 else "DRIFT"
    who = "acc2" if acc_ok else f"NOT acc2 (account ending {account[-4:]})"
    return [Check("sts", level, f"{ctx.profile} -> {who}; {line}", [f"identity: account ending {account[-4:]}", line])]


def ecs_state(ctx: Context) -> dict:
    """{service: {...}} for the 8 services, cached; {"_error": why} when ECS could not be read."""
    with ctx.lock:
        return _ecs_state(ctx)


def _ecs_state(ctx: Context) -> dict:
    if ctx._ecs is not None:
        return ctx._ecs
    doc, why = ctx.aws_json("ecs", "describe-services", "--cluster", CLUSTER, "--services", *SERVICES)
    if doc is None:
        ctx._ecs = {"_error": why}
        return ctx._ecs
    found = {s.get("serviceName"): s for s in (doc or {}).get("services") or []}
    state: dict = {}

    def one(name: str) -> tuple[str, dict]:
        s = found.get(name)
        if not s:
            return name, {"missing": True}
        td = str(s.get("taskDefinition", ""))
        family_rev = td.rsplit("/", 1)[-1]
        family, _, rev = family_rev.partition(":")
        deps = s.get("deployments") or []
        primary = next((d for d in deps if d.get("status") == "PRIMARY"), {})
        info = {"running": s.get("runningCount"), "desired": s.get("desiredCount"), "family": family,
                "revision": int(rev) if rev.isdigit() else None, "rollout": primary.get("rolloutState"),
                "deployments": len(deps), "latest": None, "image": None}
        latest, _ = ctx.aws_json("ecs", "list-task-definitions", "--family-prefix", family, "--sort", "DESC",
                                 "--max-items", "1")
        arns = (latest or {}).get("taskDefinitionArns") or [] if isinstance(latest, dict) else []
        if arns and str(arns[0]).rsplit(":", 1)[-1].isdigit():
            info["latest"] = int(str(arns[0]).rsplit(":", 1)[-1])
        tdoc, _ = ctx.aws_json("ecs", "describe-task-definition", "--task-definition", family_rev)
        conts = ((tdoc or {}).get("taskDefinition") or {}).get("containerDefinitions") or [] \
            if isinstance(tdoc, dict) else []
        images = [str(c.get("image", "")) for c in conts if c.get("image")]
        if images:
            info["image"] = images[0].rsplit(":", 1)[-1] if ":" in images[0].rsplit("/", 1)[-1] else "untagged"
        return name, info

    for name, info in pmap(one, list(SERVICES)):
        state[name] = info
    ctx._ecs = state
    return state


def tag_sha(tag: str | None) -> str:
    """The git SHA in an image tag: CIS `dev-<sha>`, the others the bare SHA."""
    t = (tag or "").strip()
    return t[4:] if t.startswith("dev-") else t


def same_sha(a: str | None, b: str | None) -> bool:
    a, b = (a or "").lower(), (b or "").lower()
    return len(a) >= 7 and len(b) >= 7 and (a.startswith(b) or b.startswith(a))


def sec_ecs(ctx: Context) -> list[Check]:
    st = ecs_state(ctx)
    if "_error" in st:
        return [Check("ecs", "UNKNOWN", f"ECS {CLUSTER} not read ({st['_error']})")]
    out: list[Check] = []
    for name in SERVICES:
        i = st[name]
        if i.get("missing"):
            out.append(Check("ecs", "DRIFT", f"{name}: not in the cluster"))
            continue
        ev = (f"{name}: {i['family']}:{i['revision']} (latest {i['latest']}), image {i['image']}, "
              f"{i['running']}/{i['desired']} running, rollout {i['rollout']}, {i['deployments']} deployment(s)")
        problems = []
        if not i["desired"]:
            problems.append("desired 0 (stopped: tell the tech lead, never start it)")
        elif i["running"] != i["desired"]:
            problems.append(f"running {i['running']} != desired {i['desired']}")
        if i["rollout"] != "COMPLETED" or i["deployments"] != 1:
            problems.append(f"rollout {i['rollout']} with {i['deployments']} deployment(s)")
        if i["latest"] is not None and i["revision"] is not None and i["latest"] != i["revision"]:
            problems.append(f"latest revision {i['latest']} is not the running {i['revision']} (a Terraform apply "
                            "left a template revision the next deploy copies)")
        if i["image"] is None:
            problems.append("image tag not read")
        out.append(Check("ecs", "DRIFT" if problems else "OK", f"{name}: " + "; ".join(problems) if problems
                         else f"{name} ok", [ev]))
    api, worker = st["aa-cis-dev-api"], st["aa-cis-dev-worker"]
    if not api.get("missing") and not worker.get("missing"):
        if tag_sha(api.get("image")) != tag_sha(worker.get("image")):
            out.append(Check("ecs", "DRIFT", f"CIS api {api.get('image')} and worker {worker.get('image')} differ"))
    bad = [c for c in out if c.level != "OK"]
    if not bad:
        return [Check("ecs", "OK", f"{len(SERVICES)} services running = desired, rollout COMPLETED, running = latest "
                                   f"revision; CIS api = worker ({str(api.get('image'))[:16]})",
                      [e for c in out for e in c.evidence])]
    return bad + [Check("ecs", "OK", "", [e for c in out if c.level == "OK" for e in c.evidence])]


def health_state(ctx: Context) -> dict:
    with ctx.lock:
        return _health_state(ctx)


def _health_state(ctx: Context) -> dict:
    if ctx._health is not None:
        return ctx._health

    def one(item):
        name, url, _svc, _owner = item
        code, body = ctx.fetch(url)
        try:
            doc = json.loads(body) if code else None
        except json.JSONDecodeError:
            doc = None
        return name, {"code": code, "doc": doc if isinstance(doc, dict) else None, "body": body[:200]}

    ctx._health = dict(pmap(one, list(HEALTH)))
    return ctx._health


def sec_health(ctx: Context) -> list[Check]:
    hs = health_state(ctx)
    st = ecs_state(ctx)
    out: list[Check] = []
    for name, url, svc, owner in HEALTH:
        h = hs[name]
        doc = h["doc"] or {}
        if h["code"] != 200 or doc.get("status") != "ok":
            out.append(Check("health", "DRIFT", f"{name}: HTTP {h['code']} status {doc.get('status')!r}",
                             [f"{url} -> {h['code']} {h['body'][:120]}"]))
            continue
        ev = f"{url} -> 200 status ok" + (f", git_sha {str(doc.get('git_sha'))[:12]}" if doc.get("git_sha") else "") \
            + (f", schema_version {doc.get('schema_version')}" if doc.get("schema_version") else "")
        if svc and "_error" not in st:
            image = (st.get(svc) or {}).get("image")
            if image is None:
                out.append(Check("health", "UNKNOWN", f"{name}: ECS image of {svc} not read", [ev]))
                continue
            if not same_sha(doc.get("git_sha"), tag_sha(image)):
                out.append(Check("health", "DRIFT", f"{name}: git_sha {str(doc.get('git_sha'))[:12]} != image "
                                                    f"{image} of {svc}", [ev]))
                continue
        if owner and not doc.get("schema_version"):
            out.append(Check("health", "DRIFT", f"{name}: no schema_version", [ev]))
            continue
        out.append(Check("health", "OK", f"{name} ok", [ev]))
    if "_error" in st:
        out.insert(0, Check("health", "UNKNOWN", f"git_sha not compared: ECS images not read ({st['_error']})"))
    bad = [c for c in out if c.level != "OK"]
    if not bad:
        return [Check("health", "OK", f"{len(HEALTH)} endpoints 200, git_sha = running image tag",
                      [e for c in out for e in c.evidence])]
    return bad + [Check("health", "OK", "", [e for c in out if c.level == "OK" for e in c.evidence])]


MIGRATION_FILE = re.compile(r"(?:^|/)(\d{3,4})_[^/]+\.sql$")


def main_max(ctx: Context, owner: str) -> int | None:
    repo, folder, _prefix = OWNERS[owner]
    rel = REPOS[repo]
    ctx.git_fetch(rel)
    r = ctx.git(rel, "ls-tree", "--name-only", f"origin/{default_branch(repo)}", f"{folder}/")
    if not r.ok:
        return None
    nums = [int(m.group(1)) for ln in r.out.splitlines() if (m := MIGRATION_FILE.search(ln.strip()))]
    return max(nums) if nums else None


def applied_from_health(ctx: Context) -> dict[str, int]:
    hs = health_state(ctx)
    out: dict[str, int] = {}
    for name, _url, _svc, owner in HEALTH:
        doc = hs[name]["doc"] or {}
        m = re.search(r"(\d+)$", str(doc.get("schema_version") or ""))
        if owner and m:
            out[owner] = int(m.group(1))
    return out


def sec_migrations(ctx: Context) -> list[Check]:
    applied = applied_from_health(ctx)
    ctx.git_fetch("")
    ref = ctx.git("", "show", f"origin/master:{REF_PATH}", timeout=60)
    ref_applied = applied_versions(ref.out) if ref.ok else {}
    out: list[Check] = []
    parts = []
    for owner in OWNERS:
        prefix = KEY_PREFIX[owner]
        have = applied.get(owner, ref_applied.get(owner))
        source = "health" if owner in applied else "schema reference"
        top = main_max(ctx, owner)
        if have is None or top is None:
            out.append(Check("migrations", "UNKNOWN", f"{owner}: applied {have} ({source}), main max {top}"))
            continue
        key = f"{prefix}{have:03d}"
        parts.append(key)
        ev = f"{owner}: applied {key} ({source}), latest file on main {prefix}{top:03d}"
        if top > have:
            out.append(Check("migrations", "DRIFT", f"{owner}: main has {prefix}{top:03d}, Dev has {key} "
                                                    "(copy / Migration Apply pending)", [ev]))
        elif top < have:
            out.append(Check("migrations", "DRIFT", f"{owner}: Dev {key} is past main {prefix}{top:03d}", [ev]))
        else:
            out.append(Check("migrations", "OK", ev, [ev]))
    if ref_applied and applied:
        for owner, n in applied.items():
            if ref_applied.get(owner) not in (None, n):
                out.append(Check("migrations", "WARN", f"{owner}: schema reference says {ref_applied[owner]}, "
                                                       f"health {n} (the DB Schema Dump PR is pending)"))
    bad = [c for c in out if c.level != "OK"]
    if not bad:
        return [Check("migrations", "OK", "applied = latest on main: " + ", ".join(parts),
                      [e for c in out for e in c.evidence])]
    return bad + [Check("migrations", "OK", "", [e for c in out if c.level == "OK" for e in c.evidence])]


def live_refusal(ctx: Context, section: str) -> list[Check] | None:
    if ctx.subagent:
        return [Check(section, "SKIP", f"not run (subagent): {ctx.subagent}")]
    if not ctx.live:
        return [Check(section, "SKIP", "not run (live step: the orchestrator adds --live)")]
    return None


def ecsx(ctx: Context, script: str, service: str, *pairs: str, timeout: float = 180) -> Result:
    """Run one read-only container script through tools/ecs/ecsx.sh (orchestrator only: live_refusal() first). A read
    takes about 30 s; a lost SSM session never answers (S313: 900 s, then UNKNOWN), so a timeout is read once more."""
    if ctx.subagent or not ctx.live:  # defence in depth: never reached from a subagent
        raise RuntimeError("live step refused")
    # AA-1425: the snapshot's reads take seconds; a rollout or another reader of the same script never blocks them
    env = {"ECSX_SERVICE": service, "ECSX_PROFILE": ctx.profile, "ECSX_ALLOW_ROLLOUT": "1", "ECSX_ALLOW_RERUN": "1"}
    argv = [str(ctx.tools_root / "tools" / "ecs" / "ecsx.sh"), script, *pairs]
    r = ctx.runner.run(argv, timeout=timeout, env=env, cwd=str(ctx.tools_root))
    return r if r.rc != 124 else ctx.runner.run(argv, timeout=timeout, env=env, cwd=str(ctx.tools_root))


JOBS_LINE = re.compile(r"^JOBS (?P<table>\S+) queued=(?P<q>\d+) running=(?P<r>\d+)(?: kinds=(?P<kinds>.*))?$")
WAVES_LINE = re.compile(r"^WAVES open=(?P<n>\d+)")


def sec_jobs(ctx: Context) -> list[Check]:
    refused = live_refusal(ctx, "jobs")
    if refused:
        return refused

    def one(item):
        table, service = item
        return table, ecsx(ctx, "tools/session/job_tables.py", service, f"JOB_TABLE={table}")

    out: list[Check] = []
    busy = []
    for table, r in pmap(one, list(JOB_TABLES), workers=3):
        m = next((JOBS_LINE.match(x.strip()) for x in r.out.splitlines() if JOBS_LINE.match(x.strip())), None)
        if not r.ok or m is None:
            out.append(Check("jobs", "UNKNOWN", f"{table}: not read ({first_line(r)})"))
            continue
        q, run = int(m.group("q")), int(m.group("r"))
        waves = next((int(w.group("n")) for x in r.out.splitlines() if (w := WAVES_LINE.match(x.strip()))), 0)
        ev = f"{table}: queued {q}, running {run}" + (f" ({m.group('kinds')})" if m.group("kinds") else "") + \
            (f"; rerun waves open {waves}" if waves else "")
        if q or run or waves:
            busy.append(ev)
        out.append(Check("jobs", "OK", ev, [ev]))
    unknown = [c for c in out if c.level == "UNKNOWN"]
    if busy:
        return unknown + [Check("jobs", "WARN", "busy (backend merge / deploy / contract apply wait): "
                                + "; ".join(busy), [e for c in out for e in c.evidence])]
    if unknown:
        return unknown + [c for c in out if c.level == "OK"]
    return [Check("jobs", "OK", "3 job tables idle, no open wave", [e for c in out for e in c.evidence])]


def _json_lines(out: str, tag: str) -> list[dict]:
    """The JSON objects of the `<tag> {...}` lines of a container script; a broken line raises (never half a list)."""
    return [json.loads(x.strip()[len(tag) + 1:]) for x in out.splitlines() if x.strip().startswith(tag + " {")]


def sellable_text(doc: dict) -> str:
    """The one sellable_today line: the total, the countries that sell, then how many countries do not."""
    selling = sorted((c for c in doc["countries"] if c[2]), key=lambda c: (-c[2], c[0]))
    rest = len(doc["countries"]) - len(selling)
    parts = [f"{name} {n}/{live}" for name, live, n in selling]
    parts += [f"0 in {rest} {'other ' if parts else ''}countries"] if rest else []
    return f"sellable_today {doc['sellable_today']} of {doc['live_tours']} live tours: " + ", ".join(parts)


def sec_sellable(ctx: Context) -> list[Check]:
    """AA-1465: Booking's own count (app.catalog.sellable_today); no sell rule here."""
    refused = live_refusal(ctx, "sellable")
    if refused:
        return refused
    pairs = [f"CANDIDATES={PILOT_LIST_SIZE}"] if ctx.pilot_list else []
    r = ecsx(ctx, "tools/session/sellable_today.py", "aa-booking-dev-api", *pairs)
    try:
        doc = next(iter(_json_lines(r.out, "SELLABLE")), None) if r.ok else None
        items = _json_lines(r.out, "CANDIDATE") if doc else []
    except ValueError:
        doc, items = None, []
    if doc is None:
        return [Check("sellable", "UNKNOWN", "not read (" + ("broken output" if r.ok else first_line(r)) + ")")]
    if doc["sellable_today"] is None or doc["live_tours"] is None:
        return [Check("sellable", "UNKNOWN", f"no number: Booking could not read {', '.join(doc['degraded'])}")]
    evidence = ["SELLABLE " + json.dumps(doc, ensure_ascii=False)]  # plan_sync.py --weekly-report --snapshot reads it
    evidence += [f"  {name}: {n} of {live}" for name, live, n in doc["countries"]]
    checks = [Check("sellable", "OK", sellable_text(doc), evidence)]
    if ctx.pilot_list:
        checks.append(write_pilot_list(ctx, doc, items))
    return checks


def write_pilot_list(ctx: Context, doc: dict, items: list[dict]) -> Check:
    """The pilot-set readiness list: the candidates plus their Review Queue state from CIS."""
    import pilot_list  # local: stdlib only, next to this file

    if not items:
        return Check("sellable", "UNKNOWN", "pilot list not written: Booking gave no candidate")
    keys = ",".join(i["tour_key"] for i in items)
    r = ecsx(ctx, "tools/session/review_state.py", "aa-cis-dev-api", f"TOUR_KEYS={keys}")
    lines = [x.split() for x in r.out.splitlines()]
    review = None
    if r.ok and ["REVIEW_DONE"] in lines:
        review = {x[1]: x[2] for x in lines if len(x) == 3 and x[0] == "REVIEW"}
    ctx.pilot_list.parent.mkdir(parents=True, exist_ok=True)
    ctx.pilot_list.write_text(pilot_list.render(doc, items, review, ctx.now), encoding="utf-8")
    if review is None:
        return Check("sellable", "UNKNOWN", f"pilot list: {len(items)} tours, Review Queue not read ({first_line(r)})")
    return Check("sellable", "OK", "", [f"pilot list: {len(items)} tours written"])


CONN_LINE = re.compile(r"^\s+(?P<key>\S+)\s+(?P<on>ON|off)\s+(?P<access>\S+)\s.*24h (?P<ok>\d+) ok / (?P<err>\d+) err")
DEPL_LINE = re.compile(r"^\s+(?P<key>\S+)\s+\d+ ok / (?P<denied>\d+) denied")
ROUTE_LINE = re.compile(r"^== route control: (?P<text>.*)$")


def gateway_summary(text: str) -> tuple[str, str]:
    """(level, one line) from tools/llm/gateway_status.py output."""
    conns, denied, route = [], {}, ""
    for ln in text.splitlines():
        if (m := CONN_LINE.match(ln)):
            conns.append(m.groupdict())
        elif (m := DEPL_LINE.match(ln)) and int(m.group("denied")):
            denied[m.group("key")] = int(m.group("denied"))
        elif (m := ROUTE_LINE.match(ln)):
            route = m.group("text").split(" (")[0]
    if not conns:
        return "UNKNOWN", "gateway status printed no connection line"
    on = [c for c in conns if c["on"] == "ON"]
    bad_access = [c["key"] for c in on if c["access"] != "ok"]
    traffic = ", ".join(f"{c['key']} {c['ok']}" for c in on if int(c["ok"]))
    err = sum(int(c["err"]) for c in on)
    level = "DRIFT" if bad_access else ("WARN" if err else "OK")
    line = (f"{len(on)} connection(s) ON" + (f", access not ok: {', '.join(bad_access)}" if bad_access else "")
            + f"; 24h ok calls by connection: {traffic or 'none'}; 24h errors {err}"
            + (f"; denied models on {', '.join(denied)}" if denied else "") + (f"; {route}" if route else ""))
    return level, line


def sec_gateway(ctx: Context) -> list[Check]:
    refused = live_refusal(ctx, "gateway")
    if refused:
        return refused
    r = ecsx(ctx, "tools/llm/gateway_status.py", "aa-cis-dev-api")
    if not r.ok:
        return [Check("gateway", "UNKNOWN", f"gateway status not read ({first_line(r)})", [r.out[-2000:]])]
    level, line = gateway_summary(r.out)
    return [Check("gateway", level, line, r.out.splitlines())]


def is_bot(pr: dict) -> bool:
    a = pr.get("author") or {}
    login = str(a.get("login", ""))
    return bool(a.get("is_bot")) or login.endswith("[bot]") or login.startswith("app/")


def gh(ctx: Context, *args: str) -> object | None:
    r = ctx.runner.run(["gh", *args], timeout=60)
    if not r.ok:
        return None
    try:
        return json.loads(r.out or "null")
    except json.JSONDecodeError:
        return None


def main_checkout_settings(ctx: Context) -> Check:
    """S313 lesson 313: a merged .claude/settings.json or hook change works only once the MAIN checkout is pulled (the
    session reads its files), and an `env` change only from a new session."""
    ctx.git_fetch("")
    r = ctx.git("", "diff", "--name-only", "HEAD...origin/master", "--", ".claude")
    if not r.ok:
        return Check("repos", "UNKNOWN", f"main checkout not compared with origin/master ({first_line(r)})")
    behind = [x for x in r.out.splitlines() if x == ".claude/settings.json" or x.startswith(".claude/hooks/")]
    if not behind:
        return Check("repos", "OK", "", ["main checkout: .claude settings and hooks at origin/master"])
    return Check("repos", "DRIFT", "main checkout behind origin/master on .claude/settings.json|hooks "
                                   f"({', '.join(behind[:3])}): git pull; env changes apply from a new session",
                 ["main checkout lacks: " + ", ".join(behind)])


def sec_repos(ctx: Context) -> list[Check]:
    def one(repo: str) -> Check:
        slug, branch = f"{ORG}/{repo}", default_branch(repo)
        head = gh(ctx, "api", "-X", "GET", f"repos/{slug}/commits/{branch}", "--jq",
                  "{sha: .sha[0:7], date: .commit.committer.date, msg: (.commit.message | split(\"\\n\")[0])}")
        prs = gh(ctx, "pr", "list", "-R", slug, "--state", "open", "--limit", "50", "--json",
                 "number,title,author,isDraft")
        runs = gh(ctx, "run", "list", "-R", slug, "--branch", branch, "--limit", "10", "--json",
                  "workflowName,conclusion,status,event,createdAt")
        if head is None or prs is None or runs is None:
            return Check("repos", "UNKNOWN", f"{repo}: gh read failed (login, rate limit)")
        human = [p for p in prs if not is_bot(p)]
        bots = [p for p in prs if is_bot(p)]
        done = [x for x in runs if x.get("status") == "completed"]
        last = done[0] if done else {}
        ev = (f"{repo} {branch} {head.get('sha')} {str(head.get('date'))[:16]} \"{str(head.get('msg'))[:70]}\"; "
              f"open PRs {len(human)} + {len(bots)} bot; last CI {last.get('workflowName')} {last.get('conclusion')}")
        problems = []
        if human:
            problems.append("open PR " + ", ".join(f"#{p['number']}" for p in human[:5]))
        if last.get("conclusion") in ("failure", "timed_out", "startup_failure"):
            problems.append(f"last CI on {branch} {last.get('conclusion')} ({last.get('workflowName')})")
        detail = [ev] + [f"  PR #{p['number']} {'(draft) ' if p.get('isDraft') else ''}{str(p.get('title'))[:80]}"
                         for p in human] + ([f"  bot PRs: {', '.join('#' + str(p['number']) for p in bots)}"]
                                            if bots else [])
        if problems:
            return Check("repos", "DRIFT", f"{repo}: " + "; ".join(problems), detail)
        return Check("repos", "WARN" if bots else "OK", f"{repo}: {len(bots)} bot PR(s)" if bots else f"{repo} ok",
                     detail)

    out = pmap(one, list(REPOS)) + [main_checkout_settings(ctx)]
    bad = [c for c in out if c.level in ("DRIFT", "UNKNOWN")]
    bots = sum(1 for c in out if c.level == "WARN")
    ok_line = (f"{len(REPOS)} repos: no open human PR, last CI on the default branch green"
               + (f" ({bots} repo(s) with bot PRs)" if bots else ""))
    if not bad:
        return [Check("repos", "OK", ok_line, [e for c in out for e in c.evidence])]
    return bad + [Check("repos", "OK", "", [e for c in out if c not in bad for e in c.evidence])]


def _json_tool(ctx: Context, rel: str, *args: str) -> tuple[dict | None, Result]:
    r = ctx.tool(rel, *args)
    try:
        return json.loads(r.out), r
    except json.JSONDecodeError:
        return None, r


def sec_guards(ctx: Context) -> list[Check]:
    out: list[Check] = []
    (doc, r), (hyg, hyg_r) = pmap(lambda rel: _json_tool(ctx, rel, "--json"),
                                  ["tools/github/guard_runs.py", "tools/github/ci_hygiene.py"], workers=2)
    if doc is None:
        out.append(Check("guards", "UNKNOWN", f"guard_runs.py not read ({first_line(r)})"))
    else:
        red_runs = [f"{x.get('repo')} {x.get('workflow')} {x.get('conclusion')}" for x in doc.get("rows", [])
                    if x.get("conclusion") in ("failure", "timed_out", "startup_failure", "action_required")
                    and not x.get("superseded")]
        red_lines = [f"[{x.get('check')}] {x.get('text')}" for x in doc.get("red_lines", []) if x.get("level") == "RED"]
        unknown = [f"[{x.get('check')}] {x.get('text')}" for x in doc.get("red_lines", [])
                   if x.get("level") == "UNKNOWN"]
        ev = [f"scheduled runs: {len(doc.get('rows', []))}, red {len(red_runs)}"] + red_runs + red_lines + \
            [f"??? {u}" for u in unknown]
        if red_runs or red_lines:
            out.append(Check("guards", "DRIFT", f"{len(red_runs)} red scheduled run(s), {len(red_lines)} RED "
                                                "start line(s): " + "; ".join((red_runs + red_lines)[:3])[:300], ev))
        elif unknown or doc.get("unreadable"):
            out.append(Check("guards", "UNKNOWN", f"{len(unknown)} start line(s) not read: "
                                                  + "; ".join(unknown[:2])[:200], ev))
        else:
            out.append(Check("guards", "OK", "guard runs and start RED lines green", ev))
    doc, r = hyg, hyg_r
    if doc is None:
        out.append(Check("guards", "UNKNOWN", f"ci_hygiene.py not read ({first_line(r)})"))
    else:
        reds = [f"{x.get('repo')}: {x.get('red')}" for x in doc.get("rows", []) if x.get("red")]
        if (doc.get("org") or {}).get("unknown_public"):
            reds.append("unknown public repositories: " + ", ".join(doc["org"]["unknown_public"]))
        out.append(Check("guards", "DRIFT" if reds else "OK",
                         f"CI hygiene RED: {'; '.join(reds)[:300]}" if reds else "CI hygiene green", reds))
    level = worst(out)
    if level == "OK":
        return [Check("guards", "OK", "guard runs, start RED lines and CI hygiene green",
                      [e for c in out for e in c.evidence])]
    return [c for c in out if c.level != "OK"] + [Check("guards", "OK", "", [e for c in out if c.level == "OK"
                                                                            for e in c.evidence])]


CAL_HEAD = re.compile(r"(\d+) overdue, (\d+) due soon, (\d+) open")


def sec_calendar(ctx: Context) -> list[Check]:
    r = ctx.tool("tools/ops/ops_calendar.py", "--root", str(ctx.workspace), "status", timeout=120)
    lines = [x for x in r.out.splitlines() if x.strip()]
    m = CAL_HEAD.search(lines[0]) if lines else None
    if m is None:
        return [Check("calendar", "UNKNOWN", f"ops calendar not read ({first_line(r)})")]
    overdue, soon = int(m.group(1)), int(m.group(2))
    flagged = [x for x in lines[1:] if x.startswith(("OVERDUE", "DUE_SOON", "OPEN"))]
    ids = lambda st: ", ".join(x.split()[1] for x in flagged if x.startswith(st))  # noqa: E731
    if overdue:
        return [Check("calendar", "DRIFT", f"{overdue} OVERDUE ({ids('OVERDUE')}), {soon} due soon", lines)]
    if soon:
        return [Check("calendar", "WARN", f"{soon} DUE_SOON ({ids('DUE_SOON')})", lines)]
    return [Check("calendar", "OK", lines[0], lines)]


WIP_RE = re.compile(r"\bWIP \d+ of cap \d+(?: \([^)]*\))?")


def sec_plan(ctx: Context) -> list[Check]:
    r = ctx.tool("tools/linear/plan_sync.py", "--validate", timeout=120)
    lines = [x for x in (r.out + "\n" + r.err).splitlines() if x.strip()]
    summary = next((x for x in lines if x.startswith("plan.json:")), None)
    if summary is None:
        return [Check("plan", "UNKNOWN", f"plan_sync --validate not read ({first_line(r)})")]
    wip = next((m.group(0) for x in lines if (m := WIP_RE.search(x))), None)
    red = [x for x in lines if x.startswith("RED")]
    text = "; ".join(x for x in (wip, summary) if x)
    if red or r.rc != 0:
        return [Check("plan", "DRIFT", text, lines)]
    return [Check("plan", "OK", text, lines)]


def lane_worktrees(ctx: Context) -> list[tuple[str, Path, str]]:
    """(repo, worktree path, branch) of every worktree under <workspace>/.tmp-session/wt/."""
    base = (ctx.workspace / ".tmp-session" / "wt").resolve()
    out = []
    for repo, rel in REPOS.items():
        if not (ctx.workspace / rel / ".git").exists():
            continue
        r = ctx.git(rel, "worktree", "list", "--porcelain")
        path, branch = None, ""
        for ln in r.out.splitlines() + [""]:
            if ln.startswith("worktree "):
                path, branch = Path(ln[9:]), ""
            elif ln.startswith("branch "):
                branch = ln[7:].removeprefix("refs/heads/")
            elif not ln.strip() and path is not None:
                if str(path).startswith(str(base) + "/"):
                    out.append((repo, path, branch or "(detached)"))
                path = None
    return out


def sec_lanes(ctx: Context) -> list[Check]:
    wts = lane_worktrees(ctx)
    if not wts:
        return [Check("lanes", "OK", "no lane worktree under .tmp-session/wt/")]

    def one(item):
        repo, path, branch = item
        r = ctx.runner.run(["git", "-C", str(path), "rev-list", "--count", "HEAD", "--not", "--remotes"], timeout=60)
        age = ctx.runner.run(["git", "-C", str(path), "log", "-1", "--format=%cr"], timeout=30)
        dirty = ctx.runner.run(["git", "-C", str(path), "status", "--porcelain"], timeout=60)
        n = int(r.out.strip()) if r.ok and r.out.strip().isdigit() else None
        nd = len([x for x in dirty.out.splitlines() if x.strip()]) if dirty.ok else None
        return repo, path.name, branch, n, nd, age.out.strip()

    rows = pmap(one, wts)
    ev = [f"{name} [{branch}] unpushed commits {n}, changed files {nd}, last commit {age}"
          for _repo, name, branch, n, nd, age in rows]
    unpushed = [f"{name} ({n}, {age})" for _repo, name, _b, n, _nd, age in rows if n]
    unknown = [name for _repo, name, _b, n, _nd, _age in rows if n is None]
    if unpushed:
        return [Check("lanes", "DRIFT", f"{len(unpushed)} of {len(rows)} lane worktree(s) with commits on no remote: "
                                        + ", ".join(unpushed[:3]) + (" ..." if len(unpushed) > 3 else ""), ev)]
    if unknown:
        return [Check("lanes", "UNKNOWN", f"lane worktrees not read: {', '.join(unknown[:4])}", ev)]
    return [Check("lanes", "OK", f"{len(rows)} lane worktree(s), every commit pushed", ev)]


def memory_check(ctx: Context) -> Check:
    """tools/docs/check_memory_cap.py on this workspace's MEMORY.md: OK, or DRIFT naming how many to merge."""
    sys.path.insert(0, str(ctx.tools_root / "tools" / "docs"))
    import check_memory_cap  # local: stdlib only, read only

    path = ctx.memory_index or check_memory_cap.default_path(str(ctx.workspace))
    code, line = check_memory_cap.check(Path(path), check_memory_cap.DEFAULT_MAX)
    return Check("host", "DRIFT" if code else "OK", ("memory index: " + line.split(" ", 1)[1]) if code else
                 line.split(" ", 1)[1], [line])


def sec_host(ctx: Context) -> list[Check]:
    out = []
    # --- disk: the vhdx only grows, so a full host drive stops every lane
    caches = []
    for d in CACHE_DIRS:
        r = ctx.runner.run(["du", "-sk", os.path.expanduser(d)], timeout=60)
        kb = r.out.split()[0] if r.ok and r.out.split() else ""
        caches.append(f"{d} {int(kb) / 1e6:.1f} GB" if kb.isdigit() else f"{d} not read")
    n_wt = len(lane_worktrees(ctx))
    ev = [f"caches: {', '.join(caches)}; lane worktrees under .tmp-session/wt: {n_wt}"]
    try:
        st = ctx.statvfs(str(HOST_DRIVE))
        free = st.f_bavail * st.f_frsize / 1e9
        text = f"{HOST_DRIVE} {free:.0f} GB free"
        if free < HOST_MIN_FREE_GB:
            out.append(Check("host", "DRIFT", f"{text}, under {HOST_MIN_FREE_GB:.0f} GB: uv cache prune, npm cache clean "
                                              f"--force, remove merged lane worktrees (wt_clean.py); shrinking the WSL "
                                              f"disk itself is the tech lead's manual step ({ev[0]})", ev))
        else:
            out.append(Check("host", "OK", text, ev))
    except OSError as e:
        out.append(Check("host", "WARN", f"{HOST_DRIVE} not read ({e.strerror or e}): free host space unknown", ev))
    # --- the agent memory index (AA-1425 slice I): at most check_memory_cap.DEFAULT_MAX entries
    mem = memory_check(ctx)
    if mem.level == "OK":
        out[0].evidence += mem.evidence  # within the cap: evidence only, the summary line stays the disk line
    else:
        out.append(mem)
    # --- gh: the first one on PATH
    r = ctx.runner.run(["gh", "--version"], timeout=20)
    m = GH_VERSION.search(r.out)
    if not m:
        out.append(Check("host", "UNKNOWN", f"gh version not read ({first_line(r)})"))
    elif (int(m.group(1)), int(m.group(2))) < GH_MIN:
        out.append(Check("host", "DRIFT", f"{m.group(0)} is first on PATH, older than {GH_MIN[0]}.{GH_MIN[1]} (gh pr "
                                          f"edit fails): put ~/.local/bin before /usr/bin", [m.group(0)]))
    else:
        out[0].evidence.append(m.group(0))
        if out[0].level == "OK":
            out[0].text += f"; {m.group(0)}"
    return sorted(out, key=lambda c: LEVELS.index(c.level))


def sec_process(ctx: Context) -> list[Check]:
    """AA-1425 slice I: the session's own numbers (W, lanes, first PR), read from the transcripts; info, never DRIFT."""
    if not ctx.measure_session:
        return [Check("process", "SKIP", "not run (pass --measure S<nnn>)")]
    import measure  # local: stdlib only, next to this file
    root = ctx.transcripts or measure.default_dir(str(ctx.workspace))
    try:
        m = measure.measure(root, measure.find_sessions(root, ctx.measure_session))
    except ValueError as exc:
        return [Check("process", "WARN", f"{ctx.measure_session} not measured: {exc}")]
    lines = measure.summary(ctx.measure_session, m)
    return [Check("process", "OK", lines[0] + "; " + lines[-1].split(": ", 1)[1], lines)]


# ------------------------------------------------------------------------------------------------- alerts (AA-1454)
# Every existing alert source, read from the source in one call, one line each, over one window: since the previous
# session close. RED = an alert to fix or to explain in writing (skill aa-session), WARN = it fired and is back, or
# lower severity, OK = nothing fired, UNKNOWN = the source was not read. Raw detail goes to the evidence only.

ALERT_RULE_PREFIXES = ("aa-sec-", "aa-identity-")
# Rules whose matches are routine (each session's own Identity Center admin sign-in, AWS Health notices, RDS maintenance
# events): WARN, still listed and explained once. A match on any other aa-sec / aa-identity rule is RED. A list of
# rule kinds (name parts), not a threshold.
ROUTINE_RULE_PARTS = ("-sso-admin-signin-", "-aws-health", "-rds-instance-event")
# AWS's own GuardDuty severity bands (Low 1-3.9, Medium 4-6.9, High 7-8.9, Critical 9+): a definition, not a threshold.
GUARDDUTY_HIGH = 7.0
# AA-1454 slice 2: every aa-sec-* / aa-identity-* rule that mails the alerts topic also copies its raw event into this
# log group (AA-CIS-Infra accounts/aa365/security_events_log.tf). Read only when a rule matched in the window, with one
# bounded filter-log-events call; the evidence keeps the newest events, one line each. Display bounds of a root CLI,
# not app settings.
SEC_EVENTS_LOG_GROUP = "/aws/events/aa-sec-dev-security-events"
SEC_EVENTS_READ_MAX = 200
SEC_EVENTS_SHOWN = 20
# filter-log-events returns the OLDEST events of a window first: when one read hits SEC_EVENTS_READ_MAX, up to this
# many more bounded reads look at the end of the window (the rest of it, then its last half, quarter, ...) so the
# newest events are read too. A display bound of a root CLI, not an app setting.
SEC_EVENTS_TAIL_TRIES = 6
# Request parameters that name the resource a CloudTrail event acted on (names only: never a value, a policy or a
# password field), in the order tried.
SEC_EVENT_RESOURCE_KEYS = ("roleArn", "roleName", "secretId", "userPoolId", "groupName", "groupId", "policyArn",
                           "userName", "name", "trailName", "keyId", "certificateArn", "detectorId", "analyzerArn")
# No close found anywhere (fresh workspace): look back one day. A display window of a root CLI, not an app setting.
FALLBACK_LOOKBACK_H = 24
ALERTS_SINCE_SPEC = re.compile(r"^(?:(?P<n>\d{1,3})(?P<unit>[hd])|(?P<session>S\d{3,4}))$")
SNAP_UTC = re.compile(r"^# State snapshot — .*, (?P<utc>\d{4}-\d{2}-\d{2} \d{2}:\d{2}) UTC")
RECORD_NAME = re.compile(r"^S(?P<n>\d{3,4})-session\.json$")
ALERTJOBS_LINE = re.compile(r"^ALERTJOBS since=(?P<since>\S+) total=(?P<total>\d+) failed=(?P<failed>\d+)"
                            r"(?: templates=\[(?P<templates>.*)\])?$")
TEMPLATE_PART = re.compile(r"^(?P<template>[^:]+):(?P<status>[a-z_]+)=(?P<n>\d+)$")


def parse_stamp(text: object) -> datetime | None:
    """An ISO time ('2026-12-19T19:28+0700', '...Z', '2026-12-19T12:20:00+00:00'); naive = UTC; None if not one."""
    t = str(text or "").strip()
    if not t or not t[:1].isdigit():
        return None
    t = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", t.replace("Z", "+00:00"))
    try:
        d = datetime.fromisoformat(t)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def utc(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def short(d: datetime) -> str:
    return d.astimezone(timezone.utc).strftime("%d/%m %H:%MZ")


def evidence_time(path: Path) -> datetime | None:
    """The UTC time in the header of a state-snapshot.md written by this tool."""
    try:
        with path.open(encoding="utf-8") as f:
            m = SNAP_UTC.match(f.readline())
    except OSError:
        return None
    return datetime.strptime(m.group("utc"), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if m else None


def record_close(workspace: Path, path: Path) -> datetime | None:
    """The close time of a session record, or None when that session has not closed (no `snapshot` yet): the time of
    its close snapshot (the evidence file it names), else its latest journal / metrics stamp."""
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    snap = rec.get("snapshot") if isinstance(rec, dict) else None
    if not snap:
        return None
    rel = snap.get("path") if isinstance(snap, dict) else None
    t = evidence_time(workspace / rel) if isinstance(rel, str) and rel else None
    if t:
        return t
    stamps = [parse_stamp(e.get("at")) for e in rec.get("journal") or [] if isinstance(e, dict)]
    stamps.append(parse_stamp((rec.get("metrics") or {}).get("measured_at") if isinstance(rec.get("metrics"), dict)
                              else None))
    stamps = [s for s in stamps if s]
    return max(stamps) if stamps else None


def previous_close(workspace: Path, now: datetime) -> tuple[datetime | None, str]:
    """(time, where it came from) of the last session close before `now`: the newest closed session record
    (.tmp-session/S<nnn>-session.json), else the newest docs/audits/*/state-snapshot.md."""
    tmp = workspace / ".tmp-session"
    records = sorted(((int(m.group("n")), p) for p in (tmp.glob("S*-session.json") if tmp.is_dir() else [])
                      if (m := RECORD_NAME.match(p.name))), reverse=True)
    for n, p in records:
        t = record_close(workspace, p)
        if t and t < now:
            return t, f"S{n:03d} close"
    snaps = [(t, p.parent.name) for p in (workspace / "docs" / "audits").glob("*/state-snapshot.md")
             if (t := evidence_time(p)) and t < now]
    if snaps:
        t, where = max(snaps)
        return t, f"last close snapshot {where}"
    return None, "no session close found"


def alerts_window(ctx: Context) -> tuple[datetime, str]:
    """(start, label) of the alerts window: --alerts-since, else the previous session close, else one day back."""
    spec = (ctx.alerts_since or "").strip()
    if spec:
        m = ALERTS_SINCE_SPEC.match(spec)
        if m and m.group("session"):
            t = record_close(ctx.workspace, ctx.workspace / ".tmp-session" / f"{m.group('session')}-session.json")
            if t is None:
                raise ValueError(f"{m.group('session')} has no closed session record")
            return t, f"{m.group('session')} close"
        if m:
            hours = int(m.group("n")) * (24 if m.group("unit") == "d" else 1)
            return datetime.fromtimestamp(ctx.now.timestamp() - hours * 3600, timezone.utc), f"last {spec}"
        t = parse_stamp(spec)
        if t is None:
            raise ValueError(f"--alerts-since {spec!r} is not an ISO time, Nh, Nd or S<nnn>")
        return t, "--alerts-since"
    t, where = previous_close(ctx.workspace, ctx.now)
    if t is None:
        return (datetime.fromtimestamp(ctx.now.timestamp() - FALLBACK_LOOKBACK_H * 3600, timezone.utc),
                f"{where}: last {FALLBACK_LOOKBACK_H} h")
    return t, where


def alert_cloudwatch(ctx: Context, since: datetime) -> Check:
    """Alarms in ALARM now (RED) and alarms that went to ALARM in the window and are back (WARN)."""
    now_doc, why = ctx.aws_json("cloudwatch", "describe-alarms", "--state-value", "ALARM")
    if not isinstance(now_doc, dict):
        return Check("alerts", "UNKNOWN", f"cloudwatch: alarms not read ({why or 'no output'})")
    hist, why = ctx.aws_json("cloudwatch", "describe-alarm-history", "--history-item-type", "StateUpdate",
                             "--start-date", utc(since), "--end-date", utc(ctx.now), "--max-items", "500")
    if not isinstance(hist, dict):
        return Check("alerts", "UNKNOWN", f"cloudwatch: alarm history not read ({why or 'no output'})")
    firing = [a for key in ("MetricAlarms", "CompositeAlarms") for a in now_doc.get(key) or []]
    fired: dict[str, int] = {}
    ev = [f"cloudwatch in ALARM now: {a.get('AlarmName')} since {a.get('StateUpdatedTimestamp')}: "
          f"{str(a.get('StateReason') or '')[:160]}" for a in firing]
    for item in hist.get("AlarmHistoryItems") or []:
        summary = str(item.get("HistorySummary") or "")
        ev.append(f"cloudwatch {item.get('Timestamp')} {item.get('AlarmName')}: {summary[:120]}")
        if summary.rstrip().endswith("to ALARM"):
            fired[str(item.get("AlarmName"))] = fired.get(str(item.get("AlarmName")), 0) + 1
    names = ", ".join(str(a.get("AlarmName")) for a in firing[:4])
    back = sorted(set(fired) - {str(a.get("AlarmName")) for a in firing})
    back_text = ", ".join(f"{n} x{fired[n]}" for n in back[:4])
    if firing:
        return Check("alerts", "RED", f"cloudwatch: {len(firing)} alarm(s) in ALARM now: {names}"
                     + (f"; {len(back)} more fired since {short(since)} and are back: {back_text}" if back else ""), ev)
    if back:
        return Check("alerts", "WARN", f"cloudwatch: {len(back)} alarm(s) fired since {short(since)} and are back "
                                       f"in OK: {back_text}", ev)
    return Check("alerts", "OK", f"cloudwatch: no alarm in ALARM, none fired since {short(since)}", ev)


def alert_guardduty(ctx: Context, since: datetime) -> Check:
    """GuardDuty findings not archived and updated in the window: High / Critical RED, the rest WARN."""
    det, why = ctx.aws_json("guardduty", "list-detectors")
    if not isinstance(det, dict):
        return Check("alerts", "UNKNOWN", f"guardduty: detectors not read ({why or 'no output'})")
    ids = det.get("DetectorIds") or []
    if not ids:
        return Check("alerts", "WARN", f"guardduty: no detector in {REGION} (GuardDuty off: no findings to read)")
    criteria = json.dumps({"Criterion": {"service.archived": {"Eq": ["false"]},
                                         "updatedAt": {"GreaterThanOrEqual": int(since.timestamp() * 1000)}}},
                          separators=(",", ":"))
    findings: list[dict] = []
    for detector in ids:
        listed, why = ctx.aws_json("guardduty", "list-findings", "--detector-id", detector,
                                   "--finding-criteria", criteria)
        if not isinstance(listed, dict):
            return Check("alerts", "UNKNOWN", f"guardduty: findings not listed ({why or 'no output'})")
        fids = [str(x) for x in listed.get("FindingIds") or []]
        for i in range(0, len(fids), 50):  # get-findings takes at most 50 ids
            got, why = ctx.aws_json("guardduty", "get-findings", "--detector-id", detector, "--finding-ids",
                                    *fids[i:i + 50])
            if not isinstance(got, dict):
                return Check("alerts", "UNKNOWN", f"guardduty: findings not read ({why or 'no output'})")
            findings += [f for f in got.get("Findings") or [] if isinstance(f, dict)]
    findings.sort(key=lambda f: -float(f.get("Severity") or 0))
    ev = [f"guardduty {f.get('UpdatedAt')} severity {f.get('Severity')} {f.get('Type')} "
          f"x{(f.get('Service') or {}).get('Count', 1)} id {f.get('Id')}: {str(f.get('Title') or '')[:140]}"
          for f in findings]
    if not findings:
        return Check("alerts", "OK", f"guardduty: no finding updated since {short(since)} that is not archived", ev)
    high = [f for f in findings if float(f.get("Severity") or 0) >= GUARDDUTY_HIGH]
    types = ", ".join(sorted({str(f.get("Type")) for f in (high or findings)})[:3])
    text = (f"guardduty: {len(findings)} finding(s) not archived updated since {short(since)}"
            + (f", {len(high)} High/Critical" if high else ", none High") + f": {types}")
    return Check("alerts", "RED" if high else "WARN", text, ev)


def alert_rules(ctx: Context, since: datetime) -> Check:
    """Matches of the aa-sec-* and aa-identity-* EventBridge rules in the window (AWS/Events MatchedEvents, summed): a
    routine rule (ROUTINE_RULE_PARTS) WARN, any other RED."""
    rules: list[str] = []
    for prefix in ALERT_RULE_PREFIXES:
        doc, why = ctx.aws_json("events", "list-rules", "--name-prefix", prefix)
        if not isinstance(doc, dict):
            return Check("alerts", "UNKNOWN", f"eventbridge: rules not listed ({why or 'no output'})")
        rules += [str(r.get("Name")) for r in doc.get("Rules") or [] if r.get("Name")]
    if not rules:
        return Check("alerts", "WARN", f"eventbridge: no {'* / '.join(ALERT_RULE_PREFIXES)}* rule in {REGION} "
                                       "(the security rules are expected there)")
    seconds = max(int(ctx.now.timestamp() - since.timestamp()), 60)
    period = 300 if seconds <= 2 * 86400 else 3600  # resolution only: 5-minute points, hourly over long windows
    queries = [{"Id": f"m{i}", "Label": name, "ReturnData": True,
                "MetricStat": {"Metric": {"Namespace": "AWS/Events", "MetricName": "MatchedEvents",
                                          "Dimensions": [{"Name": "RuleName", "Value": name}]},
                               "Period": period, "Stat": "Sum"}} for i, name in enumerate(rules)]
    doc, why = ctx.aws_json("cloudwatch", "get-metric-data", "--metric-data-queries",
                            json.dumps(queries, separators=(",", ":")), "--start-time", utc(since),
                            "--end-time", utc(ctx.now))
    if not isinstance(doc, dict):
        return Check("alerts", "UNKNOWN", f"eventbridge: MatchedEvents not read ({why or 'no output'})")
    by_id = {q["Id"]: q["Label"] for q in queries}
    matched: dict[str, int] = {}
    for res in doc.get("MetricDataResults") or []:
        n = int(sum(float(v) for v in res.get("Values") or []))
        if n:
            name = by_id.get(str(res.get("Id")), str(res.get("Label")))
            matched[name] = matched.get(name, 0) + n
    ev = [f"eventbridge rules read: {len(rules)} ({', '.join(rules)})"] + \
        [f"eventbridge {name}: {n} match(es) since {utc(since)}" for name, n in sorted(matched.items())]
    if not matched:
        return Check("alerts", "OK", f"eventbridge: {len(rules)} aa-sec / aa-identity rule(s), no match since "
                                     f"{short(since)}", ev)
    serious = sorted(n for n in matched if not any(part in n for part in ROUTINE_RULE_PARTS))
    listing = ", ".join(f"{n} x{matched[n]}" for n in sorted(matched, key=lambda x: (x not in serious, x))[:4])
    events_text, events_ev = sec_events(ctx, since)
    return Check("alerts", "RED" if serious else "WARN", f"eventbridge: {len(matched)} rule(s) matched since "
                 f"{short(since)}" + ("" if serious else " (routine only)") + f": {listing}; {events_text}",
                 ev + events_ev)


def _arn_name(value: object) -> str:
    """The name part of an ARN ('arn:aws:iam::<acct>:role/a/b/Name' -> 'Name'); any other value as is."""
    text = str(value or "").strip()
    if text.startswith("arn:"):
        tail = text.split(":", 5)[-1]
        return tail.rsplit("/", 1)[-1] if "/" in tail else tail.rsplit(":", 1)[-1]
    return text


def _clip(value: object, limit: int = 60) -> str:
    text = scrub(_arn_name(value)).replace("\n", " ").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _str_field(doc: dict, *keys: str) -> str:
    """The first of `keys` whose value in `doc` is a non-empty string, else ''. A dict or list value (a GuardDuty
    detail.service, an Access Analyzer principal) is never printed."""
    return next((v for k in keys if isinstance(v := doc.get(k), str) and v.strip()), "")


def sec_event_summary(message: str) -> tuple[str, str] | None:
    """(event type, one evidence line) of one raw EventBridge event from the security events log, or None when the
    message is not an event. Prints detail-type, service, eventName / eventTypeCode, the resource name, the caller's
    role name or identity type, the error code and the time; never an IP, a user name in clear, a request value
    other than a resource name, an ARN or an account id (scrub)."""
    try:
        doc = json.loads(message)
    except (TypeError, ValueError):
        return None
    if not isinstance(doc, dict) or "detail-type" not in doc:
        return None
    detail = doc.get("detail") if isinstance(doc.get("detail"), dict) else {}
    source = str(doc.get("source") or "")
    # Only string fields name the service or the event: a GuardDuty finding's detail.service is a dict (with the remote
    # IP), so it falls back to the source ('guardduty').
    service = (_str_field(detail, "eventSource", "service") or source).replace(".amazonaws.com", "")
    service = service[4:] if service.startswith("aws.") else service
    code = _str_field(detail, "eventName", "eventTypeCode", "type", "EventID") or _str_field(doc, "detail-type")
    params = detail.get("requestParameters") if isinstance(detail.get("requestParameters"), dict) else {}
    resource: object = next((params[k] for k in SEC_EVENT_RESOURCE_KEYS if params.get(k)), None)
    if resource is None:
        entities = detail.get("affectedEntities") if isinstance(detail.get("affectedEntities"), list) else []
        gd = detail.get("resource") if isinstance(detail.get("resource"), dict) else {}
        resource = ((entities[0] or {}).get("entityValue") if entities and isinstance(entities[0], dict) else None) \
            or _str_field(detail, "SourceIdentifier") or _str_field(gd, "resourceType") \
            or _str_field(detail, "resource") or next(iter(doc.get("resources") or []), None)
    resource = resource if isinstance(resource, (str, int)) else None
    who = ""
    identity = detail.get("userIdentity") if isinstance(detail.get("userIdentity"), dict) else {}
    if identity:
        issuer = ((identity.get("sessionContext") or {}).get("sessionIssuer") or {}) \
            if isinstance(identity.get("sessionContext"), dict) else {}
        who = str((issuer.get("userName") if isinstance(issuer, dict) else "") or identity.get("type") or "")
    error = detail.get("errorCode")
    when = doc.get("time") or detail.get("eventTime") or ""
    line = (f"secevent {_clip(when, 25)} {_clip(doc.get('detail-type'), 40)} | {_clip(service, 30)} {_clip(code)}"
            f" | resource {_clip(resource) if resource else '-'}" + (f" | by {_clip(who, 50)}" if who else "")
            + (f" | error {_clip(error, 40)}" if error else ""))
    return _clip(code), line


def _sec_log_read(ctx: Context, start_ms: int, end_ms: int) -> tuple[object, str]:
    """One bounded filter-log-events read of the security events log over [start_ms, end_ms]."""
    return ctx.aws_json("logs", "filter-log-events", "--log-group-name", SEC_EVENTS_LOG_GROUP,
                        "--start-time", str(start_ms), "--end-time", str(end_ms),
                        "--max-items", str(SEC_EVENTS_READ_MAX))


def _ms_short(ms: int) -> str:
    return short(datetime.fromtimestamp(ms / 1000, tz=timezone.utc))


def _sec_log_tail(ctx: Context, events: list[dict], end_ms: int) -> tuple[list[dict], str]:
    """(events of the tail read, cap note) after a read that hit SEC_EVENTS_READ_MAX. filter-log-events gives the
    oldest events first, so the newest of the window were not read: read the rest of the window, then its last half,
    quarter, ... (at most SEC_EVENTS_TAIL_TRIES more reads) until one read is not capped. The note says truthfully
    which part of the window was not read."""
    last = max(int(e.get("timestamp") or 0) for e in events)
    lo = last + 1
    tail: tuple[int, dict] | None = None
    for i in range(SEC_EVENTS_TAIL_TRIES + 1):
        t_start = end_ms - max(1, (end_ms - lo) >> i)
        got, _why = _sec_log_read(ctx, t_start, end_ms)
        if not isinstance(got, dict):
            break
        tail = (t_start, got)
        if not got.get("NextToken"):
            break
    if tail is None:
        return [], (f" (read cap reached: oldest {len(events)} read, events after {_ms_short(last)} not read; "
                    "narrow with --alerts-since)")
    t_start, got = tail
    rows = [e for e in got.get("events") or [] if isinstance(e, dict)]
    if got.get("NextToken"):
        return rows, (f" (read cap reached: oldest {len(events)} and part of the window from {_ms_short(t_start)} read,"
                      " the newest may be missing; narrow with --alerts-since)")
    if t_start <= lo:
        return rows, ""
    return rows, (f" (read cap reached: events from {_ms_short(last)} to {_ms_short(t_start)} not read; "
                  "narrow with --alerts-since)")


def sec_events(ctx: Context, since: datetime) -> tuple[str, list[str]]:
    """(text, evidence) of the raw events in the security events log group over the window: the event types with their
    counts for the summary line, the newest SEC_EVENTS_SHOWN events read one line each for the evidence. A read that
    hits the cap is followed by bounded reads of the end of the window (_sec_log_tail), so the newest events are read.
    A missing log group (Infra not applied) or a failed read is a note, never UNKNOWN: the match counts above were
    read."""
    doc, why = ctx.aws_json("logs", "describe-log-groups", "--log-group-name-prefix", SEC_EVENTS_LOG_GROUP)
    if not isinstance(doc, dict):
        return (f"event content not read ({why or 'no output'})",
                [f"secevents: log group {SEC_EVENTS_LOG_GROUP} not described ({why or 'no output'})"])
    if not any(g.get("logGroupName") == SEC_EVENTS_LOG_GROUP for g in doc.get("logGroups") or []):
        return ("event content not read (no security events log group)",
                [f"secevents: note: log group {SEC_EVENTS_LOG_GROUP} not found (AA-CIS-Infra security_events_log.tf "
                 "not applied in this account): only match counts"])
    end_ms = int(ctx.now.timestamp() * 1000)
    got, why = _sec_log_read(ctx, int(since.timestamp() * 1000), end_ms)
    if not isinstance(got, dict):
        return (f"event content not read ({why or 'no output'})",
                [f"secevents: {SEC_EVENTS_LOG_GROUP} not read ({why or 'no output'})"])
    events = [e for e in got.get("events") or [] if isinstance(e, dict)]
    more = ""
    if got.get("NextToken") and events:
        tail, more = _sec_log_tail(ctx, events, end_ms)
        seen = {(e.get("eventId"), e.get("timestamp"), e.get("message")) for e in events}
        events += [e for e in tail if (e.get("eventId"), e.get("timestamp"), e.get("message")) not in seen]
    raw = sorted(events, key=lambda e: int(e.get("timestamp") or 0), reverse=True)
    parsed = [x for x in (sec_event_summary(str(e.get("message") or "")) for e in raw) if x]
    if not parsed:
        return (f"no event in the security events log since {short(since)}{more}",
                [f"secevents: {len(raw)} log event(s) read from {SEC_EVENTS_LOG_GROUP}, none an EventBridge event"])
    counts: dict[str, int] = {}
    for kind, _line in parsed:
        counts[kind] = counts.get(kind, 0) + 1
    kinds = ", ".join(f"{k} x{n}" for k, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:4])
    ev = [f"secevents: {len(parsed)} event(s) read from {SEC_EVENTS_LOG_GROUP}{more}; newest "
          f"{min(len(parsed), SEC_EVENTS_SHOWN)} of those read below"]
    ev += [line for _kind, line in parsed[:SEC_EVENTS_SHOWN]]
    return f"events: {kinds}{more}", ev


def alert_jobs_summary(out: str) -> tuple[str, str] | None:
    """(level, text) from the ALERTJOBS line of tools/session/alert_jobs.py, None when the line is missing: a failed
    alert mail RED (an alert nobody got), any other alert mail WARN (an alert fired), only test mails OK."""
    m = next((ALERTJOBS_LINE.match(x.strip()) for x in out.splitlines() if ALERTJOBS_LINE.match(x.strip())), None)
    if m is None:
        return None
    parts = [p for x in (m.group("templates") or "").split(",") if (p := TEMPLATE_PART.match(x.strip()))]
    failed = int(m.group("failed"))
    real = {}
    for p in parts:
        if p.group("template") != "test" and p.group("status") != "cancelled":
            real[p.group("template")] = real.get(p.group("template"), 0) + int(p.group("n"))
    listing = ", ".join(f"{t} x{n}" for t, n in sorted(real.items(), key=lambda kv: -kv[1])[:4])
    if failed:
        return "RED", f"alert-mail: {failed} ops_alert_email job(s) failed (alert not delivered); sent: {listing}"
    if real:
        return "WARN", f"alert-mail: {sum(real.values())} ops alert e-mail(s): {listing}"
    return "OK", f"alert-mail: no ops alert e-mail (total {m.group('total')}, test mails only)" \
        if int(m.group("total")) else "alert-mail: no ops alert e-mail"


def alert_mail(ctx: Context, since: datetime) -> Check:
    """ops_alert_email jobs of shared.job in the window, through ECS exec (orchestrator only, --live)."""
    refused = live_refusal(ctx, "alerts")
    if refused:
        return Check("alerts", "SKIP", f"alert-mail: {refused[0].text}")
    r = ecsx(ctx, "tools/session/alert_jobs.py", "aa-cis-dev-api", f"ALERTS_SINCE={utc(since)}")
    got = alert_jobs_summary(r.out) if r.ok else None
    if got is None:
        return Check("alerts", "UNKNOWN", f"alert-mail: shared.job not read ({first_line(r)})", [r.out[-1000:]])
    level, text = got
    return Check("alerts", level, f"{text} since {short(since)}",
                 [x.strip() for x in r.out.splitlines() if x.startswith("ALERTJOBS")])


def _amount(node: object) -> float | None:
    try:
        return float((node or {}).get("Amount")) if isinstance(node, dict) else None
    except (TypeError, ValueError):
        return None


def alert_budgets(ctx: Context, since: datetime) -> Check:
    """AWS Budgets of the account: actual over its limit RED, forecast over its limit WARN (the budget's own limit)."""
    ident, why = ctx.aws_json("sts", "get-caller-identity")
    account = str((ident or {}).get("Account", "")) if isinstance(ident, dict) else ""
    if not account:
        return Check("alerts", "UNKNOWN", f"budgets: account not read ({why or 'no output'})")
    doc, why = ctx.aws_json("budgets", "describe-budgets", "--account-id", account)
    if not isinstance(doc, dict):
        return Check("alerts", "UNKNOWN", f"budgets: not read ({why or 'no output'})")
    rows = []
    for b in doc.get("Budgets") or []:
        limit = _amount(b.get("BudgetLimit"))
        spend = b.get("CalculatedSpend") or {}
        actual, forecast = _amount(spend.get("ActualSpend")), _amount(spend.get("ForecastedSpend"))
        if limit:
            rows.append((str(b.get("BudgetName")), limit, actual or 0.0, forecast, str(b.get("TimeUnit") or "")))
    if not rows:
        return Check("alerts", "WARN", "budgets: no budget with a limit in the account")
    rows.sort(key=lambda r: -(max(r[2], r[3] or 0) / r[1]))
    ev = [f"budget {n} ({unit}): actual {a:.2f} / limit {lim:.2f}"
          + (f", forecast {f:.2f}" if f is not None else ", no forecast") for n, lim, a, f, unit in rows]
    over = [r for r in rows if r[2] >= r[1]]
    fore = [r for r in rows if r[3] is not None and r[3] >= r[1] and r not in over]
    fmt = lambda r: f"{r[0]} {r[2]:.0f}/{r[1]:.0f}" + (f" (forecast {r[3]:.0f})" if r[3] is not None else "")  # noqa: E731
    if over:
        return Check("alerts", "RED", f"budgets: {len(over)} over the limit: " + ", ".join(map(fmt, over[:3])), ev)
    if fore:
        return Check("alerts", "WARN", f"budgets: {len(fore)} forecast over the limit: "
                     + ", ".join(map(fmt, fore[:3])), ev)
    return Check("alerts", "OK", f"budgets: {len(rows)} under the limit, forecast too; highest {fmt(rows[0])}", ev)


def alert_sentry(ctx: Context, since: datetime) -> Check:
    """S318 (AA-1454): Sentry has no read token here; the orchestrator reads it through the Sentry connector. This
    line keeps that step in the printed summary, so a session start cannot skip it (S318 missed retention_held)."""
    return Check("alerts", "SKIP", f"sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved "
                 f"environment:dev', issues seen since {short(since)}; fix or explain each, record.py evidence")


ALERT_SOURCES: tuple[tuple[str, Callable[[Context, datetime], Check]], ...] = (
    ("cloudwatch", alert_cloudwatch), ("guardduty", alert_guardduty), ("eventbridge", alert_rules),
    ("alert-mail", alert_mail), ("budgets", alert_budgets), ("sentry", alert_sentry))


def sec_alerts(ctx: Context) -> list[Check]:
    """AA-1454: one line per alert source over one window (the previous session close until now). Sentry stays the
    orchestrator's connector step (skill aa-session); every RED / WARN line is a fix or a written explanation."""
    try:
        since, label = alerts_window(ctx)
    except ValueError as exc:
        return [Check("alerts", "UNKNOWN", f"alerts window not read: {exc}")]

    def one(item: tuple[str, Callable[[Context, datetime], Check]]) -> Check:
        name, fn = item
        try:
            return fn(ctx, since)
        except Exception as exc:  # noqa: BLE001 - one broken source never hides the others
            return Check("alerts", "UNKNOWN", f"{name}: failed: {type(exc).__name__}: {str(exc)[:120]}")

    checks = pmap(one, list(ALERT_SOURCES), workers=len(ALERT_SOURCES))
    checks[0].evidence.insert(0, f"window: {utc(since)} ({label}) until {utc(ctx.now)}")
    return checks


RUNNERS: dict[str, Callable[[Context], list[Check]]] = {
    "sts": sec_sts, "ecs": sec_ecs, "health": sec_health, "migrations": sec_migrations, "jobs": sec_jobs,
    "gateway": sec_gateway, "repos": sec_repos, "guards": sec_guards, "calendar": sec_calendar, "plan": sec_plan,
    "lanes": sec_lanes, "host": sec_host, "process": sec_process, "sellable": sec_sellable,
    "alerts": sec_alerts,
}


# ------------------------------------------------------------------------------------------------- driver

def run_section(ctx: Context, name: str) -> list[Check]:
    started = time.monotonic()
    try:
        checks = RUNNERS[name](ctx)
    except Exception as exc:  # noqa: BLE001 - one broken section never hides the others
        checks = [Check(name, "UNKNOWN", f"section failed: {type(exc).__name__}: {str(exc)[:160]}")]
    for c in checks:
        c.text, c.evidence = scrub(c.text), [scrub(e) for e in c.evidence]
    checks[0].evidence.append(f"(section took {time.monotonic() - started:.1f} s)")
    return checks


def collect(ctx: Context, sections: tuple[str, ...] = SECTIONS, workers: int = 4) -> dict[str, list[Check]]:
    """Every section, in parallel (the slow ones are network-bound: guards ~5 min alone), results in input order."""
    return dict(zip(sections, pmap(lambda name: run_section(ctx, name), list(sections), workers=workers)))


def summary_lines(results: dict[str, list[Check]], ctx: Context) -> list[str]:
    """A header, one line per section (its worst check first), then further DRIFT / UNKNOWN lines while they fit in
    SUMMARY_MAX_LINES (the rest is in the evidence file)."""
    counts = {lv: sum(1 for cs in results.values() if worst(cs) == lv) for lv in LEVELS}
    lines = [f"Session snapshot {ctx.now.astimezone().strftime('%d/%m %H:%M')} ({ctx.profile}): "
             + ", ".join(f"{counts[lv]} {lv}" for lv in LEVELS if counts[lv])]
    extra: list[str] = []
    for name, checks in results.items():
        if name in EVERY_LINE_SECTIONS:
            lines += [f"{c.level:<7} {name:<10} {c.text}"[:220] for c in checks if c.text]
            continue
        shown = sorted((c for c in checks if c.text), key=lambda c: LEVELS.index(c.level))
        lines.append(f"{worst(checks):<7} {name:<10} {shown[0].text if shown else ''}"[:220])
        extra += [f"{c.level:<7} {name:<10} {c.text}"[:220] for c in shown[1:] if c.level in ("DRIFT", "UNKNOWN")]
    room = SUMMARY_MAX_LINES - len(lines)
    if len(extra) > room:
        extra = extra[:max(room - 1, 0)] + ([f"        ... {len(extra) - room + 1} more in the evidence file"]
                                            if room > 0 else [])
    return lines + extra


def render_evidence(results: dict[str, list[Check]], ctx: Context, summary: list[str]) -> str:
    out = [f"# State snapshot — {ctx.now.astimezone().strftime('%d/%m/%Y %H:%M')} (giờ máy), "
           f"{ctx.now.strftime('%Y-%m-%d %H:%M')} UTC", "",
           "Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. "
           f"Profile `{ctx.profile}`, region {REGION}, cluster `{CLUSTER}`.", "",
           "## Tóm tắt", "", "```", *summary, "```", ""]
    for name, checks in results.items():
        out += [f"## {name} — {worst(checks)}", ""]
        out += [f"- **{c.level}** {c.text}" for c in checks if c.text]
        ev = [e for c in checks for e in c.evidence]
        if ev:
            out += ["", "```", *ev, "```"]
        out.append("")
    return scrub("\n".join(out).rstrip() + "\n")


def exit_code(results: dict[str, list[Check]]) -> int:
    levels = {worst(cs) for cs in results.values()}
    if levels & {"DRIFT", "RED"}:
        return 1
    return 2 if "UNKNOWN" in levels else 0


def parse_sections(text: str | None) -> tuple[str, ...]:
    if not text:
        return SECTIONS
    names = tuple(x.strip() for x in text.split(",") if x.strip())
    unknown = sorted(set(names) - set(SECTIONS))
    if unknown:
        raise SystemExit(f"unknown section(s): {', '.join(unknown)} (one of {', '.join(SECTIONS)})")
    return names


def main(argv: list[str] | None = None, runner: Runner | None = None, fetch: Fetch = http_get,
         workspace: Path | None = None) -> int:
    """CLI. `runner` / `fetch` / `workspace` are for the tests; the subagent check always reads the real process."""
    # allow_abbrev=False: `--liv` must not mean --live (the guardrail line matches the full flag).
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], allow_abbrev=False)
    ap.add_argument("--section", help=f"comma-separated subset of {','.join(SECTIONS)} (default all)")
    ap.add_argument("--out", help="write the evidence (Markdown) to this path, e.g. docs/audits/<dir>/state-snapshot.md")
    ap.add_argument("--live", action="store_true", help="also run the ECS exec sections jobs, gateway and sellable "
                                                        "(orchestrator only; refused inside a subagent)")
    ap.add_argument("--no-fetch", action="store_true", help="do not git fetch the workspace checkouts first")
    ap.add_argument("--json", action="store_true", help="print the checks as JSON instead of the summary")
    ap.add_argument("--measure", metavar="S<nnn>", help="section process: measure this session from its transcripts")
    ap.add_argument("--alerts-since", metavar="WHEN",
                    help="section alerts: window start, an ISO time, Nh, Nd or S<nnn> (that session's close); default "
                         "the previous session close")
    ap.add_argument("--pilot-list", metavar="PATH",
                    help="section sellable (live step): also write the pilot-set readiness list, under .tmp-session/ "
                         "only (it names suppliers, the repos are public)")
    a = ap.parse_args(argv)
    if a.measure and not re.match(r"^S[0-9]{3,4}$", a.measure):
        ap.error(f"--measure takes a session like S314, got {a.measure!r}")
    if a.alerts_since and not ALERTS_SINCE_SPEC.match(a.alerts_since.strip()) and not parse_stamp(a.alerts_since):
        ap.error(f"--alerts-since takes an ISO time, Nh, Nd or S<nnn>, got {a.alerts_since!r}")
    sections = parse_sections(a.section)
    pilot_list = Path(a.pilot_list).resolve() if a.pilot_list else None
    if pilot_list:
        tmp = ((workspace or ship_common.ROOT) / ".tmp-session").resolve()
        if "sellable" not in sections or not a.live or not pilot_list.is_relative_to(tmp):
            ap.error("--pilot-list needs the live section sellable and a path under .tmp-session/")
    ctx = Context(runner=runner, fetch=fetch, workspace=workspace, pilot_list=pilot_list, live=a.live, subagent=subagent_reason(),
                  fetch_git=not a.no_fetch, measure_session=a.measure, alerts_since=a.alerts_since)
    results = collect(ctx, sections)
    summary = summary_lines(results, ctx)
    if a.out:
        path = Path(a.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_evidence(results, ctx, summary), encoding="utf-8")
    if a.json:
        print(json.dumps({k: [asdict(c) for c in v] for k, v in results.items()}, indent=1, ensure_ascii=False))
    else:
        print("\n".join(summary))
        if a.out:
            print(f"evidence: {a.out}")
    return exit_code(results)


if __name__ == "__main__":
    sys.exit(main())
