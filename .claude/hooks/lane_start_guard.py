#!/usr/bin/env python3
"""PreToolUse guard for the Workflow tool (AA-1024 G12, S271): a lane starts only on an up-to-date master plan.

Lessons S264 and S271: lanes were opened while docs/backlog/tracker/plan.json (and the tracker's session tab) still
showed the previous session, so the tech lead's plan view was wrong for the whole wave; and lanes got a placeholder
string ("__FROM_FILE__") as args instead of an object (S252: the script read every field as undefined).

For a launch of tools/workflows/lane.js (by scriptPath, any checkout, or by the name `aa-lane`) it refuses (exit 2):
  1. args that are not an object (a JSON-encoded object string is fine: the harness parses it), or that lack
     key / goal / session / date;
  2. a plan.json `session` other than args.session (aa-session step 7: update plan.json and republish the tracker
     right after the session list is agreed, BEFORE the first lane);
  3. a goal whose first AA-<n> issue is in plan.json with a `session` slot that does not name args.session (a pulled-
     ahead issue gets its slot moved to this session first; an issue not in plan.json passes);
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
`plan_gate: "skip: <reason>"` in args passes (a hotfix lane), logged to .tmp-session/guard-hits.log. Every other
Workflow launch (research, review, audits) is not gated. plan.json is read from the main checkout
($CLAUDE_PROJECT_DIR), where the orchestrator edits it. An unreadable or malformed plan.json refuses a lane launch (the
gate cannot tell). Fail closed (AA-1209, S310 hook test): hook input that cannot be read, or an error inside a gate,
refuses a lane launch (exit 2, logged as rule INTERNAL) and lets any other Workflow go on.

Test: python3 .claude/hooks/test_lane_start_guard.py
"""

from __future__ import annotations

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
KIT_GOAL = re.compile(r"frontend/app/_kit/core|_kit/core|\bui[ -]kit\b|\bkit[ -]core\b", re.IGNORECASE)
_KIT_WORD = re.compile(r"(^|-)kit(-|$)")
SPEC_STATUSES = ("approved", "in-progress")
REQUIRED = ("key", "goal", "session", "date")
LANE_MEM_FLOOR_MIB = 4096
FIX = ("Update docs/backlog/tracker/plan.json first (session, next_session, and the session slot of every agreed "
       "issue, pulled-ahead ones too), run tools/linear/plan_sync.py --validate, republish the tracker (skill "
       "aa-session step 7), then launch the lane. Hotfix only: add plan_gate: \"skip: <reason>\" to args.")


def is_lane(tool_input: dict) -> bool:
    sp = str(tool_input.get("scriptPath") or "")
    return sp.replace("\\", "/").endswith("tools/workflows/lane.js") or tool_input.get("name") == "aa-lane"


# lane.js names a worktree <session>-<key>-<repo>[-<detail>]; <repo> is one of these (S272 review: a bare prefix
# match took s272-l2-w1-factsheet-cis, of lane l2-w1-factsheet, for a worktree of a new lane l2).
REPO_SUFFIXES = ("cis", "booking", "partner", "tp", "infra", "root")
_LANE_REST = re.compile(rf"(?:{'|'.join(REPO_SUFFIXES)})(?:-[a-z0-9]+)*")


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


def _plan_and_worktree_gates(args: dict, session: str, root: Path) -> str | None:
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
    m = re.search(r"\bAA-\d+\b", str(args["goal"]))
    if m:
        issue = next((i for i in issues if i.get("id") == m.group(0)), None)
        if issue is not None:
            slot = str(issue.get("session") or "")
            if session not in re.findall(r"S\d+", slot):
                return (f"{m.group(0)} is slotted for {slot!r} in {PLAN}, not {session}: move its session slot "
                        f"(and `next`) to {session} if it was pulled ahead. {FIX}")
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
    return bool(KIT_GOAL.search(str(args.get("goal") or "")))


def _read_kit_lanes(root: Path) -> dict:
    try:
        data = json.loads((root / KIT_LANES).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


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
        elif now - float(rec.get("at") or 0) < KIT_FRESH_HOURS * 3600:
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


def check(tool_input: dict, root: Path = ROOT, proc: Path = Path("/proc"), now: float | None = None) -> str | None:
    """None when the launch may go ahead, else the refusal message."""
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
    if refusal is None and claim is not None:
        _claim(root, args, claim)
    if refusal is None and kit:
        _record_kit(root, args, now)
    return refusal


def _check_lane(tool_input: dict, root: Path, proc: Path) -> str | None:
    """Gates 1 to 5 (the plan, the args, the worktrees, the RAM)."""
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
    gate = str(args.get("plan_gate") or "")
    if re.match(r"skip:\s*\S", gate):
        _log(root, f"skip {args.get('key')}: {gate}")
        return None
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
        refusal = _plan_and_worktree_gates(args, session, root)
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
        msg = check(tool_input)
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
