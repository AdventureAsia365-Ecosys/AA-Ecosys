#!/usr/bin/env python3
"""PreToolUse guard for the Workflow tool (AA-1024 G12, S271): a lane starts only on an up-to-date master plan.

Lessons S264 and S271: lanes were opened while docs/backlog/tracker/plan.json (and the tracker's session tab) still
showed the previous session, so the tech lead's plan view was wrong for the whole wave; and lanes got a placeholder
string ("__FROM_FILE__") as args instead of an object (S252: the script read every field as undefined).

For a launch of a lane (a scriptPath whose file name is lane*.js, any folder, surrounding spaces ignored, or the name
`aa-lane`; S310 M14: a copy such as .tmp-session/S310/lane2.js went ungated) it refuses (exit 2):
  1. args that are not an object (a JSON-encoded object string is fine: the harness parses it), or that lack
     key / goal / session / date;
  2. a plan.json `session` other than args.session (aa-session step 7: update plan.json and republish the tracker
     right after the session list is agreed, BEFORE the first lane);
  3. a lane issue that is in plan.json with a `session` slot that does not name args.session (a pulled-ahead issue
     gets its slot moved to this session first; an issue not in plan.json passes). The lane issues are the first
     AA-<n> of the goal plus `issues: ["AA-<n>", ...]` in args (S310 M14: a lane on two issues names the second
     there). Any other AA-<n> in the goal is context (parked, last session's follow-up, "at go-live"): a wrong slot
     there is logged as rule LANE-WARN, never refused (S310 review: a replay of 230 lane launches refused 22 for
     context ids);
  4. (G4) MemAvailable under 4 GiB: a lane builds and tests, and the WSL VM ran out of memory with 3 lanes plus the
     orchestrator's own Playwright (S237 ... S270). The message names the heavy processes running.
     `ram_gate: "skip: <reason>"` in args passes, logged.
  5. (G20) a lane whose worktree already exists (`.tmp-session/wt/<session>-<key>-*`, lowercase session) without
     `resume: true`: a lane relaunched after a usage limit or a crash redid or overwrote half-done work (10 events,
     S243 ... S270). With `resume: true`, lane.js makes the agent report `resumed_state` (dirty files, commits ahead,
     a decision per file) before it changes anything. Remove a stale worktree (git worktree remove) to start over.
     A relaunch with `resumeFromRunId` passes gates 2, 3 and 5 (not the RAM gate): the workflow replays its journal (finished agent results are
     reused, with the lane's original args, which have no resume flag), so that is the preferred recovery path; the
     plan gates passed when the lane first started (a same-day handover may have moved plan.json on since).
     Only worktrees named <session>-<key>-<repo>[-<detail>] (repo: cis, booking, partner, tp, infra, root) count, so
     lane l2 does not see the worktrees of lane l2-w1-factsheet.
  6. (AA-1137) only when args name a `spec` (a .kiro/specs/AA-<n>-<slug> folder, relative to the workspace root or
     absolute) and `tasks` (["T1", ...]): the spec passes tools/spec/trace_check.py, its status is approved or
     in-progress, every task exists and is open (`- [ ]`), and no other lane of this session holds one of them. A lane
     that passes records its tasks in .tmp-session/spec-claims.json (keyed by spec id; a claim of an earlier session is
     stale; the same lane key relaunching passes). `tasks` without `spec` is refused. `spec_gate: "skip: <reason>"`
     passes this gate only, logged. A lane without `spec` is gated exactly as before.
  7. (S309 decision T7) a lane whose goal touches the UI kit core (`frontend/app/_kit/core`, `_kit/core`, the words
     "UI kit" or "kit core") while another kit lane of the same session is still running: every kit change rewrites
     the same manifest (file hashes) and baselines, so two kit lanes in one wave conflict at merge almost surely
     (S309 had three at once), and each sync costs three app PRs. Kit work goes into ONE lane per wave. A kit lane
     that passes is recorded in .tmp-session/kit-lanes.json (session -> key -> start time); another one counts as
     running while any of its worktrees exists (they go once its PR merged: the wave tool removes them, or
     tools/github/wt_clean.py), or for KIT_FRESH_HOURS after its start while it has none yet. A worktree of this
     session whose name has a `kit` word (`s309-l17-kit-tabs-cis`) counts too (lanes started before this gate). The
     same key relaunching and a replay pass. `kit_parallel: "skip: <reason>"` passes this gate only, logged.
     `ui/core` and "kit sync" count too. A mention does not count when the word directly before it is no / not /
     without / never (one filler word the / a / an / any / ui may sit between, no punctuation), or when the word
     "frozen" directly follows it (optionally "is" / "stays" / "remains" between; "frozen-columns" is not it)
     (S310 C13). `kit: true|false` in args decides instead of the goal words; a lane not taken for a kit lane although
     its goal names the kit is logged as rule LANE-WARN.
  8. (tech lead decision 10/12/2026, S310 H6) a third heavy lane while LANE_MAX_HEAVY (2) heavy lanes run, machine
     wide (any session). A lane that passes is registered in .tmp-session/lanes.json under a file lock
     (.tmp-session/lanes.lock: count and register are one step, so two launches cannot take one free slot); an entry
     stops counting when its workflow run ended (the harness writes <transcript>/workflows/wf_<id>.json with the
     lane's args when a run completes, fails or is killed) or LANE_TTL_HOURS after its start. The same key
     relaunching is not counted against itself. `heavy: "no: <reason>"` (a lane that runs no build or test) registers
     without counting, logged with its reason; a bare `heavy: false` carries no reason and counts as heavy (S310
     review). `lane_cap: "skip: <reason>"` passes a full cap, logged.
  9. (S313, lesson S288) the same session/key is already registered in lanes.json and its workflow run has not ended
     (gate 8's rule): two copies of one browser lane once ran together on one sign-in and overwrote each other's state.
     A lane without a worktree (UAT, browser) is seen too, which gate 5 misses. A replay (resumeFromRunId) passes,
     and so does `resume: true` for a lane that has a worktree (logged): a stopped or crashed run may leave no run
     file, and that relaunch is its documented recovery (6 past launches). `rerun_gate: "skip: <reason>"` passes this
     gate only, logged.
 10. (S313, GRD-4, lesson S309) another live lane of this session works on the same repo and args have no `not_mine`
     (a text: what the other lanes hold and this lane must not do; lane.js prints it in the brief). Two lanes once
     built the same Terraform change on two branches. A lane's repos: `repos` in args (["cis", "infra", ...]), else
     the repos its goal names; for the other lane its worktrees when it has some. Nothing known: no refusal.
 11. (AA-1425 slice I, S314) a fresh lane launch without `tier` (XS, S, M or L: the lane size the orchestrator picked)
     or `budget` (the lane budget in millions of W, the unit of tools/session/measure.py: a number above 0 and at most
     BUDGET_MAX_MW), or with `models.review` weaker than the tier allows (haiku for any lane, sonnet for an L lane;
     lane.js raises a weak choice for a risky diff at review time). The tier decides the reviewer model in lane.js. A
     replay (resumeFromRunId) passes: it runs with the args of a launch that may predate this gate.
Every Workflow launch, a lane or not (S313, lesson S280): args given to a scriptPath file that never reads
`args` is refused unless it is a replay: the script cannot filter by them, so a "rerun of one lane" restarts them all.
`plan_gate: "skip: <reason>"` in args passes gates 2 and 3 only (a hotfix lane), logged to
.tmp-session/guard-hits.log; every other gate still runs (S310 H5: the skip used to pass every gate).
Every other
Workflow launch (research, review, audits) has only the args check. plan.json is read from the main checkout
($CLAUDE_PROJECT_DIR), where the orchestrator edits it. An unreadable or malformed plan.json refuses a lane launch (the
gate cannot tell). Fail closed (AA-1209, S310 hook test): hook input that cannot be read, or an error inside a gate,
refuses a lane launch (exit 2, logged as rule INTERNAL) and lets any other Workflow go on.

Test: python3 .claude/hooks/test_lane_start_guard.py
"""

from __future__ import annotations

import fcntl
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aa_shell_guard  # noqa: E402  (the /proc readers of RAM-1)

# The spec checker lives next to this hook in the same checkout (tools/spec/trace_check.py, stdlib only).
SPEC_TOOLS = Path(__file__).resolve().parents[2] / "tools" / "spec"

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
PLAN = Path("docs/backlog/tracker/plan.json")
HITS_LOG = Path(".tmp-session/guard-hits.log")
CLAIMS = Path(".tmp-session/spec-claims.json")
KIT_LANES = Path(".tmp-session/kit-lanes.json")
# A kit lane counts as running this long after its start while it has no worktree yet (a lane makes its worktree in
# its first minutes; a lane that died before that stops blocking). Hook constant: no admin settings for agent hooks.
KIT_FRESH_HOURS = 2
KIT_GOAL = re.compile(r"frontend/app/_kit/core|_kit/core|\bui/core\b|\bui[ -]kit\b|\bkit[ -]core\b|\bkit[ -]sync\b",
                      re.IGNORECASE)
# A kit mention whose word directly before is a negation (one filler word may sit between, no punctuation), or that
# "frozen" directly follows, is not kit work (S310 C13: "Booking adoption, no kit core edit (kit core frozen)" was
# taken for a kit lane). Narrow on purpose (S310 review): "no new tokens, kit core Tabs", "fix without delay: kit
# core Tabs" or "kit core frozen-columns table" stay kit work, so gate 7 is never weaker than the plain word match.
_KIT_NEGATED = re.compile(r"\b(?:no|not|without|never)[ \t]+(?:(?:the|a|an|any|ui)[ \t]+)?$", re.IGNORECASE)
_KIT_FROZEN = re.compile(r"[ \t]+(?:(?:is|stays|remains)[ \t]+)?frozen(?![-\w])", re.IGNORECASE)
_KIT_WORD = re.compile(r"(^|-)kit(-|$)")
SPEC_STATUSES = ("approved", "in-progress")
REQUIRED = ("key", "goal", "session", "date")
# Gate 11 (AA-1425 slice I): the lane tiers of lane.js (laneTier); the budget bound only catches a raw token count
# passed by mistake (hook constant, same value as lane.js BUDGET_MAX_MW).
TIERS = ("XS", "S", "M", "L")
BUDGET_MAX_MW = 200
LANE_MEM_FLOOR_MIB = 4096
# Gate 8 (tech lead decision 10/12/2026, S310 hook test H6): at most this many heavy lanes run at once, machine wide.
# Hook constants: the root repo has no admin settings for agent hooks (as KIT_FRESH_HOURS).
LANE_MAX_HEAVY = 2
# A registered lane stops counting when its workflow run ends (the run file appears) or this long after its start
# (the longest lane of 449 runs took 2.6 h; a crashed session leaves no run file).
LANE_TTL_HOURS = 4
LANES = Path(".tmp-session/lanes.json")
LANES_LOCK = Path(".tmp-session/lanes.lock")
SKIP = re.compile(r"skip:\s*\S")
LIGHT = re.compile(r"no:\s*\S")  # heavy: "no: <reason>" marks a lane that runs no build or test
ISSUE_ID = re.compile(r"\bAA-\d+\b")
FIX = ("Update docs/backlog/tracker/plan.json first (session, next_session, and the session slot of every agreed "
       "issue, pulled-ahead ones too), run tools/linear/plan_sync.py --validate, republish the tracker (skill "
       "aa-session step 7), then launch the lane. Hotfix only: add plan_gate: \"skip: <reason>\" to args.")


_LANE_SCRIPT = re.compile(r"lane[^/]*\.js")


def is_lane(tool_input: dict) -> bool:
    """A lane launch: a scriptPath whose file name is lane*.js (any folder: a copy such as .tmp-session/S310/lane2.js
    or a trailing space passed ungated before S310, M14), or the workflow name aa-lane."""
    sp = str(tool_input.get("scriptPath") or "").strip().replace("\\", "/")
    return bool(_LANE_SCRIPT.fullmatch(sp.rsplit("/", 1)[-1])) or str(tool_input.get("name") or "").strip() == "aa-lane"


# lane.js names a worktree <session>-<key>-<repo>[-<detail>]; <repo> is one of these (S272 review: a bare prefix
# match took s272-l2-w1-factsheet-cis, of lane l2-w1-factsheet, for a worktree of a new lane l2).
REPO_SUFFIXES = ("cis", "booking", "partner", "tp", "infra", "root")
_LANE_REST = re.compile(rf"(?:{'|'.join(REPO_SUFFIXES)})(?:-[a-z0-9]+)*")


# Gate 10: how a lane goal names each repo (the keys are the worktree repo names above): the repo's own name, or
# "<app> repo" / "<app> lane". A bare "CIS" or "CRM" is mostly context and does not count (replay S313).
REPO_WORDS = {
    "cis": re.compile(r"\bAA-CIS-App\b|\bCIS (?:repo|lane)\b"),
    "booking": re.compile(r"\bAA-Booking\b|\bBooking (?:repo|lane)\b"),
    "partner": re.compile(r"\bAA-Partner\b|\b(?:Partner|CRM) (?:repo|lane)\b"),
    "tp": re.compile(r"\bAA-TripPlanner-Web\b|\bTripPlanner (?:repo|lane)\b"),
    "infra": re.compile(r"\bAA-CIS-Infra\b|\bInfra (?:repo|lane)\b"),
    "root": re.compile(r"\b[Rr]oot repo\b|\bROOT repo\b|\bAA-Ecosys repo\b"),
}


def lane_repos(args: dict) -> list[str]:
    """The repos a lane works on: args.repos, else the repos its goal names."""
    given = args.get("repos")
    if isinstance(given, list) and given:
        return sorted({str(r).strip().lower() for r in given} & set(REPO_SUFFIXES))
    goal = str(args.get("goal") or "")
    return sorted(k for k, pattern in REPO_WORDS.items() if pattern.search(goal))


def lane_worktrees(root: Path, session: str, key: str) -> list[str]:
    """Worktree directories this lane already made: .tmp-session/wt/<session>-<key>-<repo>[-<detail>]."""
    wt = root / ".tmp-session" / "wt"
    prefix = f"{session.lower()}-{key}-"
    try:
        return sorted(str(p) for p in wt.iterdir() if p.is_dir() and p.name.startswith(prefix)
                      and _LANE_REST.fullmatch(p.name[len(prefix):]))
    except OSError:
        return []


def _log(root: Path, what: str, rule: str = "LANE-1") -> None:
    try:
        p = root / HITS_LOG
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"rule": rule, "what": what[:300]}, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _plan_gates(args: dict, session: str, root: Path) -> str | None:
    """Gates 2 and 3 (the plan slot); plan_gate: "skip: <reason>" passes these two only."""
    try:
        plan = json.loads((root / PLAN).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:  # ValueError: bad JSON or not UTF-8
        return f"cannot read {PLAN} ({type(e).__name__}) to check the master plan before the lane. {FIX}"
    issues = plan.get("issues") or [] if isinstance(plan, dict) else None
    if not isinstance(issues, list) or not all(isinstance(i, dict) for i in issues):
        return (f"{PLAN} is not a plan (a JSON object whose issues is a list of objects), so the gate cannot check "
                f"the lane. {FIX}")
    if str(plan.get("session")) != session:
        return (f"the master plan is not on this session: {PLAN} has session={plan.get('session')!r}, the lane says "
                f"{session!r}. {FIX}")
    extra = args.get("issues")
    if extra is not None and not (isinstance(extra, list) and all(isinstance(x, str) and ISSUE_ID.fullmatch(x.strip())
                                                                   for x in extra)):
        return f'args.issues must be a list of issue ids (["AA-<n>", ...]), got {extra!r}.'
    named = list(dict.fromkeys(ISSUE_ID.findall(str(args["goal"]))))
    lane_issues = list(dict.fromkeys(named[:1] + [x.strip() for x in extra or []]))
    for issue_id in dict.fromkeys(lane_issues + named):
        issue = next((i for i in issues if i.get("id") == issue_id), None)
        if issue is None:
            continue
        slot = str(issue.get("session") or "")
        if session in re.findall(r"S\d+", slot):
            continue
        if issue_id in lane_issues:
            return (f"{issue_id} is slotted for {slot!r} in {PLAN}, not {session}: move its session slot "
                    f"(and `next`) to {session} if it was pulled ahead. {FIX}")
        # an issue the goal only cites for context: warn, never refuse (S310 review)
        _log(root, f"lane {args.get('key')}: goal cites {issue_id} (slot {slot!r}, not {session}) as context, "
                   f"not checked; list it in args.issues if the lane works on it", "LANE-WARN")
    return None


def _tier_gate(args: dict) -> str | None:
    """Gate 11: tier and budget are given; models.review is not weaker than the tier allows."""
    tier = args.get("tier")
    if tier not in TIERS:
        return (f"lane.js args lack a tier (got {tier!r}): add tier: one of {', '.join(TIERS)} (XS <= 2 files and low "
                f"risk, usually done inline; S one agent; M / L the full lane) and budget: millions of W "
                f"(AA-1425 slice I).")
    budget = args.get("budget")
    if isinstance(budget, bool) or not isinstance(budget, (int, float)) or not 0 < budget <= BUDGET_MAX_MW:
        return (f"lane.js args lack a budget (got {budget!r}): add budget: the lane budget in millions of W "
                f"(tools/session/measure.py units), a number above 0 and at most {BUDGET_MAX_MW} (AA-1425 slice I).")
    models = args.get("models")
    review = models.get("review") if isinstance(models, dict) else None
    if review == "haiku" or (tier == "L" and review not in (None, "opus")):
        return (f"lane.js args.models.review {review!r} is weaker than tier {tier} allows: reviews run on sonnet at "
                f"least and on opus for an L lane or a risky diff; drop models.review or name a stronger model.")
    return None


def _worktree_gate(args: dict, session: str, root: Path) -> str | None:
    """Gate 5: a fresh launch of a lane whose worktree exists needs resume: true."""
    existing = lane_worktrees(root, session, str(args["key"]))
    if existing and args.get("resume") is not True:
        return (f"the worktree(s) of lane {args['key']} already exist: {', '.join(existing)}. Resume the run with "
                f"resumeFromRunId (preferred: finished results are reused), or relaunch it with resume: true in args (the lane then reports resumed_state and continues from git status/log), or "
                f"remove the stale worktree(s) first (git -C <repo> worktree remove <path>) to start over.")
    return None


def _load_trace_check():
    if str(SPEC_TOOLS) not in sys.path:
        sys.path.insert(0, str(SPEC_TOOLS))
    import trace_check  # noqa: PLC0415
    return trace_check


def _read_claims(root: Path) -> dict:
    try:
        data = json.loads((root / CLAIMS).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _spec_gate(args: dict, root: Path) -> tuple[str | None, tuple[str, list[str]] | None]:
    """(refusal, claim). claim = (spec id, tasks) to record once every other gate passed; None without a spec."""
    spec_arg, tasks = args.get("spec"), args.get("tasks")
    if spec_arg is None and tasks is None:
        return None, None
    if re.match(r"skip:\s*\S", str(args.get("spec_gate") or "")):
        _log(root, f"spec skip {args.get('key')}: {args.get('spec_gate')}")
        return None, None
    if not spec_arg or not isinstance(spec_arg, str):
        return "lane.js args name tasks but no spec: add spec (the .kiro/specs/AA-<n>-<slug> folder).", None
    if not isinstance(tasks, list) or not tasks or not all(isinstance(t, str) and t.strip() for t in tasks):
        return (f"lane.js args.spec is {spec_arg!r} but tasks is not a non-empty list of task ids "
                f"(for example [\"T1\", \"T2\"]).", None)
    for k in ("key", "session"):
        if not str(args.get(k) or "").strip():
            return f"lane.js args lack {k} (a spec lane needs key and session to claim its tasks).", None
    spec_dir = Path(spec_arg)
    if not spec_dir.is_absolute():
        spec_dir = root / spec_dir
    if not spec_dir.is_dir():
        return f"spec folder {spec_arg!r} does not exist in {root}.", None
    try:
        tc = _load_trace_check()
        spec = tc.load_spec(spec_dir)
    except Exception as e:  # noqa: BLE001  (a broken checker must refuse a spec lane, not pass it)
        return f"cannot read spec {spec_arg!r} ({type(e).__name__}: {str(e)[:120]}).", None
    errors = [f.render() for f in spec.findings if f.level == "error"]
    if errors:
        return (f"spec {spec_arg!r} fails tools/spec/trace_check.py ({len(errors)} errors; first: "
                f"{'; '.join(errors[:3])}). Fix the spec first.", None)
    if spec.status not in SPEC_STATUSES:
        return (f"spec {spec.spec_id} has status {spec.status!r}; a lane starts only on an approved or in-progress "
                f"spec (the session list approves it: set status approved and approved_at).", None)
    wanted = [t.strip() for t in tasks]
    unknown = [t for t in wanted if t not in spec.tasks]
    if unknown:
        return f"spec {spec.spec_id} has no task {', '.join(unknown)} (tasks.md lists {', '.join(spec.tasks)}).", None
    closed = [f"{t} [{spec.tasks[t].state}]" for t in wanted if spec.tasks[t].state != " "]
    if closed:
        return f"task(s) {', '.join(closed)} of {spec.spec_id} are not open; a lane takes open tasks only.", None
    session, key = str(args["session"]).strip(), str(args["key"]).strip()
    held = _read_claims(root).get(spec.spec_id) or {}
    taken = [f"{t} (lane {c.get('key')})" for t in wanted
             if isinstance(c := held.get(t), dict) and c.get("session") == session and c.get("key") != key]
    if taken:
        return (f"another lane of {session} already holds {', '.join(taken)} of {spec.spec_id} "
                f"({CLAIMS}). Give this lane other tasks, or add spec_gate: \"skip: <reason>\" to args.", None)
    return None, (spec.spec_id, wanted)


def _claim(root: Path, args: dict, claim: tuple[str, list[str]]) -> None:
    spec_id, tasks = claim
    data = _read_claims(root)
    entry = data.setdefault(spec_id, {})
    for t in tasks:
        entry[t] = {"session": str(args["session"]).strip(), "key": str(args["key"]).strip()}
    try:
        p = root / CLAIMS
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    except OSError:
        pass


def touches_kit(args: dict) -> bool:
    """args.kit (true / false) decides when given; else a kit mention in the goal that is not negated."""
    if isinstance(args.get("kit"), bool):
        return args["kit"]
    goal = str(args.get("goal") or "")
    for m in KIT_GOAL.finditer(goal):
        if _KIT_NEGATED.search(goal[:m.start()]) or _KIT_FROZEN.match(goal[m.end():]):
            continue
        return True
    return False


def _read_kit_lanes(root: Path) -> dict:
    try:
        data = json.loads((root / KIT_LANES).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def lane_ended(root: Path, session: str, key: str, started: float) -> bool:
    """The lane wrote its detail file (lane.js Record stage, its last step) after this start."""
    try:
        return (root / ".tmp-session" / session / f"lane-{key}-detail.json").stat().st_mtime >= started
    except OSError:
        return False


def running_kit_lanes(root: Path, session: str, key: str, now: float) -> list[str]:
    """Other kit lanes of this session that still run (see gate 7), as 'lane <key> (<why>)' strings."""
    out: list[str] = []
    seen_dirs: set[str] = set()
    for other, rec in sorted((_read_kit_lanes(root).get(session) or {}).items()):
        if other == key or not isinstance(rec, dict):
            continue
        wts = lane_worktrees(root, session, other)
        seen_dirs.update(wts)
        if wts:
            out.append(f"lane {other} (worktree {Path(wts[0]).name})")
        elif (now - float(rec.get("at") or 0) < KIT_FRESH_HOURS * 3600
              and not lane_ended(root, session, other, float(rec.get("at") or 0))):
            out.append(f"lane {other} (started {int((now - float(rec.get('at') or 0)) // 60)} min ago)")
    own = f"{session.lower()}-{key}-"
    try:
        for p in sorted((root / ".tmp-session" / "wt").iterdir()):
            name = p.name
            if (p.is_dir() and name.startswith(f"{session.lower()}-") and not name.startswith(own)
                    and str(p) not in seen_dirs and _KIT_WORD.search(name[len(session) + 1:])):
                out.append(f"worktree {name}")
    except OSError:
        pass
    return out


def _kit_gate(args: dict, root: Path, now: float) -> tuple[str | None, bool]:
    """(refusal, record): record = this lane is a kit lane to note in KIT_LANES once every gate passed."""
    if not touches_kit(args):
        if KIT_GOAL.search(str(args.get("goal") or "")):
            why = "kit: false in args" if args.get("kit") is False else "every kit mention negated"
            _log(root, f"lane {args.get('key')} not taken for a kit lane although its goal names the kit ({why})",
                 "LANE-WARN")
        return None, False
    session, key = str(args.get("session") or "").strip(), str(args.get("key") or "").strip()
    if not session or not key:
        return None, False  # gate 1 reports the missing args
    if re.match(r"skip:\s*\S", str(args.get("kit_parallel") or "")):
        _log(root, f"kit skip {key}: {args.get('kit_parallel')}")
        return None, True
    running = running_kit_lanes(root, session, key, now)
    if running:
        return (f"lane {key} touches the UI kit core and another kit lane of {session} is still running: "
                f"{', '.join(running[:4])}. Kit work goes into ONE lane per wave (shared manifest and baselines "
                f"conflict at merge; skill aa-session references/parallel-lanes.md): add this work to that lane or "
                f"launch it once that lane's PR merged and its worktree is gone. Deliberate: add kit_parallel: "
                f"\"skip: <reason>\" to args."), False
    return None, True


def _record_kit(root: Path, args: dict, now: float) -> None:
    data = _read_kit_lanes(root)
    data.setdefault(str(args["session"]).strip(), {})[str(args["key"]).strip()] = {
        "at": now, "goal": str(args.get("goal") or "")[:160]}
    try:
        p = root / KIT_LANES
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    except OSError:
        pass


def _read_lanes(root: Path) -> dict:
    try:
        data = json.loads((root / LANES).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _workflows_dir(hook: dict | None) -> str:
    """Where the harness writes a finished workflow run (<transcript without .jsonl>/workflows/wf_<id>.json)."""
    tp = str((hook or {}).get("transcript_path") or "")
    return tp[: -len(".jsonl")] + "/workflows" if tp.endswith(".jsonl") else ""


def _run_ended(rec: dict) -> bool:
    """The lane's workflow run has a run file (written when the run completes, fails or is killed) that started
    after the lane was registered."""
    folder = str(rec.get("workflows") or "")
    if not folder:
        return False
    since_ms = (float(rec.get("at") or 0) - 120) * 1000
    try:
        files = [f for f in Path(folder).glob("wf_*.json") if f.stat().st_mtime * 1000 >= since_ms]
    except OSError:
        return False
    for f in files:
        try:
            run = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(run, dict) or str(run.get("status") or "") == "running":
            continue
        a = run.get("args")
        if isinstance(a, str):
            try:
                a = json.loads(a)
            except ValueError:
                a = None
        if (isinstance(a, dict) and str(a.get("key") or "").strip() == rec.get("key")
                and str(a.get("session") or "").strip() == rec.get("session")
                and float(run.get("startTime") or 0) >= since_ms):
            return True
    return False


def live_lanes(data: dict, now: float) -> dict:
    """Registry entries that still count: started under LANE_TTL_HOURS ago and their workflow run not ended."""
    return {k: rec for k, rec in data.items() if isinstance(rec, dict)
            and now - float(rec.get("at") or 0) < LANE_TTL_HOURS * 3600 and not _run_ended(rec)}


def _rerun_gate(args: dict, live: dict, root: Path, now: float) -> str | None:
    """Gate 9: a copy of this lane is still running."""
    me = f"{str(args['session']).strip()}/{str(args['key']).strip()}"
    if me not in live:
        return None
    if args.get("resume") is True and lane_worktrees(root, str(args["session"]).strip(), str(args["key"]).strip()):
        _log(root, f"lane {me} resumed while its earlier run has no end on record: check that it stopped", "LANE-WARN")
        return None
    override = str(args.get("rerun_gate") or "")
    if SKIP.match(override):
        _log(root, f"rerun skip {me}: {override}")
        return None
    age = int((now - float(live[me].get("at") or 0)) // 60)
    return (f"lane {me} was started {age} min ago and its workflow run has not ended, so this launch would run a second "
            f"copy of it (S288: two copies shared one sign-in and overwrote each other). Wait for it, stop it, or "
            f"continue it with resumeFromRunId. If that run is gone (Claude Code crashed or the launch was refused "
            f"later), add rerun_gate: \"skip: <reason>\" to args (logged).")


def _not_mine_gate(args: dict, live: dict, root: Path) -> str | None:
    """Gate 10: another live lane of the session works on the same repo, and the brief does not say what it holds."""
    if str(args.get("not_mine") or "").strip():
        return None
    session, key = str(args["session"]).strip(), str(args["key"]).strip()
    mine = set(lane_repos(args))
    shared = []
    for rec in live.values():
        other = str(rec.get("key") or "")
        if rec.get("session") != session or not other or other == key:
            continue
        prefix = f"{session.lower()}-{other}-"
        made = {Path(w).name[len(prefix):].split("-")[0] for w in lane_worktrees(root, session, other)}
        both = mine & (made or set(rec.get("repos") or lane_repos(rec)))
        if both:
            shared.append(f"{other} ({', '.join(sorted(both))}: {str(rec.get('goal') or '')[:70]})")
    if not shared:
        return None
    return (f"lane {key} works on the same repo as {len(shared)} running lane(s) of {session}: {'; '.join(shared[:4])}. "
            f"Read the Done-when of both and add not_mine to args: what the other lanes hold and this lane must not do "
            f"(\"held by other lanes: l2 = the retention variables; ...\"), so two lanes never build the same change "
            f"(S309). If the goal names a repo only as context, list the lane's real ones in args.repos.")


def _cap_gate(args: dict, root: Path, now: float, hook: dict | None, replay: bool = False) -> str | None:
    """Gates 9 and 10 (not for a replay), then gate 8: count the live heavy lanes and register this one, under one file lock (two launches at once cannot
    both see one free slot). args.heavy "no: <reason>" (a lane that runs no build or test) is registered but not
    counted, logged with its reason (a bare false has no reason and counts as heavy);
    lane_cap: "skip: <reason>" passes a full cap, logged."""
    session, key = str(args["session"]).strip(), str(args["key"]).strip()
    me = f"{session}/{key}"
    light = args["heavy"] if isinstance(args.get("heavy"), str) else ""
    heavy = not LIGHT.match(light.strip())
    lock = root / LANES_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    with open(lock, "a", encoding="utf-8") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)  # released when the file closes
        live = live_lanes(_read_lanes(root), now)
        if not replay:
            refusal = _rerun_gate(args, live, root, now) or _not_mine_gate(args, live, root)
            if refusal:
                return refusal
        others = sorted(k for k, rec in live.items() if k != me and rec.get("heavy", True) is not False)
        if heavy and len(others) >= LANE_MAX_HEAVY:
            override = str(args.get("lane_cap") or "")
            if not SKIP.match(override):
                ages = [f"{k} (started {int((now - float(live[k].get('at') or 0)) // 60)} min ago)" for k in others]
                return (f"{len(others)} heavy lanes already run: {', '.join(ages)}; at most {LANE_MAX_HEAVY} heavy "
                        f"lanes at once (tech lead decision 10/12/2026: the 10 GB WSL VM ran out of memory with more, "
                        f"S309/S310). Launch this lane when one of them has finished (its workflow run ended), or, "
                        f"for a lane that runs no build or test, add heavy: \"no: <reason>\" to args (a bare false "
                        f"carries no reason and counts). Deliberate: add lane_cap: \"skip: <reason>\" to args "
                        f"(logged).")
            _log(root, f"lane cap skip {key} with {len(others)} heavy lanes live ({', '.join(others)}): {override}")
        if not heavy:
            _log(root, f"light lane {key}, not counted in the cap: {light.strip()}")
        live[me] = {"session": session, "key": key, "at": now, "heavy": heavy,
                    "goal": str(args.get("goal") or "")[:160], "repos": lane_repos(args),
                    "workflows": _workflows_dir(hook)}
        p = root / LANES
        tmp = p.with_suffix(".json.tmp")
        try:
            tmp.write_text(json.dumps(live, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            os.replace(tmp, p)
        except OSError:
            pass
    return None


_JS_COMMENTS = re.compile(r"/\*.*?\*/|(?m:(?<![:\"'`\w])//[^\n]*$)", re.S)


def _args_ignored(tool_input: dict, root: Path, cwd: str) -> str | None:
    """A fresh launch that passes args to a script which never reads them. An unreadable script passes."""
    if not tool_input.get("args") or str(tool_input.get("resumeFromRunId") or "").strip():
        return None
    path = str(tool_input.get("scriptPath") or "").strip()
    text = None
    for base in (cwd, str(root)) if path else ():
        try:
            text = Path(os.path.join(base, os.path.expanduser(path))).read_text(encoding="utf-8")
            break
        except (OSError, ValueError):
            continue
    if text is None or re.search(r"\bargs\b", _JS_COMMENTS.sub(" ", text)):
        return None
    return (f"the script {path} never reads `args`, so it ignores them: a rerun restarts every lane in it "
            f"(S280: a whole wave started again). Write a script for the one lane, make it filter by args, or continue "
            f"the run with resumeFromRunId.")


def check(tool_input: dict, root: Path = ROOT, proc: Path = Path("/proc"), now: float | None = None,
          hook: dict | None = None) -> str | None:
    """None when the launch may go ahead, else the refusal message. hook = the whole hook input (its
    transcript_path tells gate 8 where finished workflow runs are written)."""
    refusal = _args_ignored(tool_input, root, str((hook or {}).get("cwd") or root))
    if refusal:
        return refusal
    if not is_lane(tool_input):
        return None
    args = tool_input.get("args")
    if isinstance(args, str):
        try:
            parsed = json.loads(args)
        except json.JSONDecodeError:
            parsed = None
        if isinstance(parsed, dict):
            args = parsed
    claim = None
    kit = False
    now = time.time() if now is None else now
    replay = bool(str(tool_input.get("resumeFromRunId") or "").strip())
    if isinstance(args, dict) and not replay:
        # a replay reuses the lane's original args; its tasks were claimed when it first passed
        refusal, claim = _spec_gate(args, root)
        if refusal:
            return refusal
        refusal, kit = _kit_gate(args, root, now)
        if refusal:
            return refusal
    refusal = _check_lane(tool_input, root, proc)
    if refusal is None and isinstance(args, dict):
        refusal = _cap_gate(args, root, now, hook, replay)
    if refusal is None and claim is not None:
        _claim(root, args, claim)
    if refusal is None and kit:
        _record_kit(root, args, now)
    return refusal


def _check_lane(tool_input: dict, root: Path, proc: Path) -> str | None:
    """Gates 1 to 5 and 11 (the args, the tier, the plan, the worktrees, the RAM)."""
    args = tool_input.get("args")
    if isinstance(args, str):
        # The harness parses a JSON-encoded object (replay S271: 191 lane launches passed args that way and ran); a
        # placeholder such as "__FROM_FILE__" stays one string and the lane breaks (lesson S252).
        try:
            parsed = json.loads(args)
        except json.JSONDecodeError:
            parsed = None
        if not isinstance(parsed, dict):
            return (f"lane.js args is a string that is not a JSON object ({args[:40]!r}): write the args object "
                    f"inline, never a placeholder string.")
        args = parsed
    if not isinstance(args, dict):
        kind = type(args).__name__ if args is not None else "missing"
        return f"lane.js args must be a JSON object, got {kind}."
    missing = [k for k in REQUIRED if not str(args.get(k) or "").strip()]
    if missing:
        return f"lane.js args lack {', '.join(missing)} (required: {', '.join(REQUIRED)})."
    session = str(args["session"]).strip()
    replay = bool(str(tool_input.get("resumeFromRunId") or "").strip())
    if replay:
        # a replay re-runs a lane that already passed the plan gates, with its original args (S272 review: a same-day
        # handover moved plan.json to the next session and gate 2 refused the replay of an open lane); RAM still counts
        _log(root, f"replay {args.get('key')}: {tool_input.get('resumeFromRunId')}")
    else:
        refusal = _tier_gate(args)
        if refusal:
            return refusal
        gate = str(args.get("plan_gate") or "")
        if SKIP.match(gate):
            # S310 H5: the skip passes the plan slot gates (2, 3) only; the worktree, RAM and lane cap gates still run
            _log(root, f"skip {args.get('key')}: {gate} (skipped gates 2-3; ran gates 1, 5, 4, 8)")
        else:
            refusal = _plan_gates(args, session, root)
            if refusal:
                return refusal
        refusal = _worktree_gate(args, session, root)
        if refusal:
            return refusal
    avail = aa_shell_guard.mem_available_mib(proc)
    if avail is not None and avail < LANE_MEM_FLOOR_MIB:
        ram_gate = str(args.get("ram_gate") or "")
        if re.match(r"skip:\s*\S", ram_gate):
            _log(root, f"ram skip {args.get('key')} at {avail} MiB: {ram_gate}")
            return None
        heavy = [f"pid {p[0]} {p[1]} MiB {p[2]}" for p in aa_shell_guard.processes(proc) if p[2]][:6]
        return (f"MemAvailable is {avail} MiB, under {LANE_MEM_FLOOR_MIB} MiB for a new lane (a lane builds and "
                f"tests; the WSL VM ran out of memory with 3 lanes). Heavy processes: {'; '.join(heavy) or 'none'}. "
                f"Wait for a lane to finish, or add ram_gate: \"skip: <reason>\" to args.")
    return None


# A lane launch in the raw hook input, for input the guard cannot parse (same shapes as is_lane).
LANE_RAW = re.compile(r'"scriptPath"\s*:\s*"\s*([^"]*/)?lane[^"/\\]*\.js\s*"|"name"\s*:\s*"aa-lane"')


def main() -> int:
    """Fail closed for a lane launch (AA-1209, S310 hook test): unreadable input or an error inside the gates refuses
    it (exit 2, logged as rule INTERNAL); any other Workflow passes as before."""
    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except ValueError:
        data = None
    tool_input = data.get("tool_input") if isinstance(data, dict) else None
    if not isinstance(tool_input, dict):
        if LANE_RAW.search(raw):
            msg = "cannot read the hook input of what looks like a lane launch, so it is refused (fail closed)."
            _log(ROOT, msg, "INTERNAL")
            print(f"BLOCKED by lane_start_guard: {msg}", file=sys.stderr)
            return 2
        return 0
    try:
        msg = check(tool_input, hook=data)
    except Exception as e:  # noqa: BLE001 - a bug in a gate must not open the gate for a lane
        if not (is_lane(tool_input) or LANE_RAW.search(raw)):
            print(f"lane_start_guard: internal error {type(e).__name__}: {e} (not a lane launch: allowed)",
                  file=sys.stderr)
            return 0
        msg = (f"internal error {type(e).__name__}: {str(e)[:160]} while checking a lane launch, so it is refused "
               f"(fail closed). Fix the input (plan.json, kit-lanes.json, args) or the guard, then relaunch.")
        _log(ROOT, msg, "INTERNAL")
        print(f"BLOCKED by lane_start_guard: {msg}", file=sys.stderr)
        return 2
    if msg:
        _log(ROOT, msg)
        print(f"BLOCKED by lane_start_guard: {msg}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
