#!/usr/bin/env python3
"""The tour sync check (AA-1428): is everything derived from tours up to date after tours changed? Orchestrator only.

    python3 tools/tour-sync/check.py plan                      prints the read-only commands, to run one by one
    python3 tools/tour-sync/check.py record [--dir D ...]      reads their outputs and writes last-check.json
    python3 tools/tour-sync/check.py status                    what is still owed
    python3 tools/tour-sync/check.py wait --until D --why W    jobs still run: no Stop reminder before D (max 7 days)
    python3 tools/tour-sync/check.py issue AA-1234             the owed changes belong to this issue too
    python3 tools/tour-sync/check.py issue AA-1234 --remove --why W    the hook named an issue they do not belong to

The checks are tools/tour-sync/checks/*.sql: one SELECT each, with a header (README.md). `plan` does not run them: the
pilot PII hook reads a script only in its own Bash call. For every check it prints the call that builds the script
(tools/db) and the call that runs it; the queue probe (queue.sql) comes first.

`record` finds each output by the name of its script, which is a hash of the SQL, so an output of another query never
counts. Outputs are looked up in <main checkout>/.tmp-session/ecsx/ (--dir: another folder, for ECSX_OUT_DIR). It
refuses, and writes nothing, when an output is missing, failed, cut, or older than the plan or than the last change.
A check passes only when its `count` column is 0 (the sum, when the query returns a row per group). The time of the
result is the time of the OLDEST output used: a change after that moment is still owed.

Exit: 0 pass | 1 a check failed (status: something is owed) | 2 refused (usage, a bad definition, an output that cannot
be used) | 3 wait: jobs that change tours are still queued or running. State files and the waiver: tour_state.py.
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKOUT = HERE.parents[1]
for _folder in (HERE, CHECKOUT / "tools" / "db", CHECKOUT / ".claude" / "hooks"):
    sys.path.insert(0, str(_folder))

import q_build  # noqa: E402
import tour_state  # noqa: E402

OK, FAILED, REFUSED, WAIT = 0, 1, 2, 3
# TripPlanner has no container with a database login; cis_app reads its tripplanner.v_ops_* views.
SERVICES = {"cis": "cis", "booking": "booking", "crm": "crm", "tripplanner": "cis"}
HEADER = re.compile(r"^--\s*(id|service|compares|needs_empty_queue|repair|datasets|reads):\s*(.+?)\s*$", re.M)
# AA-1473: `reads: job` = the query reads the newest result of an app's scheduled check job (one row per check of that
# job: status, run_at, id, count, gate, datasets), not one count. Booking runs its checks as bk_tour_sync_check.
READS = ("count", "job")
JOB_COLUMNS = ["status", "run_at", "id", "count", "gate", "datasets"]
OUTPUT = re.compile(r"(\d{8}T\d{6})-\d+-\w+-[0-9a-f]{12}\.out")


class Refused(Exception):
    pass


@dataclass
class Check:
    id: str
    service: str
    compares: str
    needs_empty_queue: bool
    repair: str
    path: Path
    script: str  # the name tools/db gives the script of this SQL, without .py
    datasets: list[str] = field(default_factory=list)
    reads: str = "count"


def load(path: Path) -> Check:
    sql = path.read_text(encoding="utf-8")
    h = dict(HEADER.findall(sql))
    missing = [k for k in ("id", "service", "compares", "needs_empty_queue", "repair") if k not in h]
    if missing:
        raise Refused(f"{path.name}: header without {', '.join(missing)}")
    if h["id"] != path.stem:
        raise Refused(f"{path.name}: the id must be the file name ({path.stem})")
    if h["service"] not in SERVICES or h["needs_empty_queue"] not in ("yes", "no"):
        raise Refused(f"{path.name}: service is {' | '.join(SERVICES)}, needs_empty_queue is yes | no")
    if h.get("reads", "count") not in READS:
        raise Refused(f"{path.name}: reads is {' | '.join(READS)}")
    problem = q_build.read_only_problem(sql)
    if problem:
        raise Refused(f"{path.name}: not a read-only query: {problem}")
    # the same text q_build.build() writes for a call with its default caps, so the same hash
    script = q_build.build_script(q_build.query_text(sql, False), 50, 200, False, 60)
    name = q_build.script_name(q_build.service_of(SERVICES[h["service"]]), script)
    return Check(h["id"], h["service"], h["compares"], h["needs_empty_queue"] == "yes", h["repair"], path,
                 name.removesuffix(".py"), [d.strip() for d in h.get("datasets", "").split(",") if d.strip()],
                 h.get("reads", "count"))


def steps_of(here: Path) -> tuple[Check, list[Check]]:
    """(the queue probe, every query in the order to run it: the probe first, when a check needs an empty queue)."""
    checks = [load(p) for p in sorted((here / "checks").glob("*.sql"))]
    if not checks:
        raise Refused("no check in tools/tour-sync/checks/")
    queue = load(here / "queue.sql")
    return queue, ([queue] if any(c.needs_empty_queue for c in checks) else []) + checks


def not_covered(folder: Path, checks: list[Check]) -> list[str]:
    """The data the owed changes touch that no check names in its `datasets` header."""
    import tour_change_patterns as pat

    kinds = {c["kind"] for c in tour_state.owed(folder)}
    touched = [d for r in (*pat.ROUTES, *pat.CODE) if r.kind in kinds for d in r.datasets]
    named = {d for c in checks for d in c.datasets}
    return [d for d in dict.fromkeys(touched) if d not in named]


# --- plan ---------------------------------------------------------------------------------------------------------


def running_change(proc: Path = Path("/proc")) -> str | None:
    """A process of this machine that changes tours right now (a repair started in the background)."""
    import tour_change_guard as guard

    mine, pid = {os.getpid()}, os.getppid()
    while pid > 1 and pid not in mine:  # this call's own shells hold the text of the whole command
        mine.add(pid)
        try:
            pid = int((proc / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    for d in proc.iterdir():
        if not d.name.isdigit() or int(d.name) in mine:
            continue
        try:
            argv = [x.decode("utf-8", "replace") for x in (d / "cmdline").read_bytes().split(b"\0") if x]
            cwd = Path(os.readlink(d / "cwd"))
        except OSError:
            continue
        cmd = shlex.join(argv)
        if len(argv) < 2 or not guard.RUNNER.search(cmd):
            continue
        hit = next((h for h in map(guard.change_of, guard.runs(cmd, cwd)) if h), None)
        if hit:
            return f"{hit[2]} (pid {d.name})"
    return None


def plan(folder: Path, here: Path = HERE, proc: Path = Path("/proc")) -> int:
    _, steps = steps_of(here)
    busy = running_change(proc)
    if busy:
        print(f"WAIT: {busy} still changes tours on this machine; plan again when it has ended.")
        return WAIT
    with tour_state.locked(folder):
        tour_state.write(folder / "plan.json", {"issued_at": tour_state.iso(tour_state.now())})
    scripts = tour_state.main_checkout(CHECKOUT) / ".tmp-session" / "q"
    print(f"{len(steps)} read-only queries. Run each line as its own Bash call, in this order. A queue count above 0 "
          "means: wait for those jobs, then plan again.\n")
    for n, c in enumerate(steps, 1):
        service = q_build.service_of(SERVICES[c.service])
        print(f"# {n}. {c.id}: {c.compares}")
        if c.reads == "job":
            print("#    (reads the newest scheduled run: when record says WAIT, run this step again after the next run)")
        print(f"{CHECKOUT}/tools/db/q.sh {service} {c.path}")
        print(q_build.run_command(service, scripts / f"{c.script}.py") + "\n")
    gaps = not_covered(folder, steps)
    if gaps:
        print(f"No check names these data yet, look at them by hand: {', '.join(gaps)}")
    print("Then: python3 tools/tour-sync/check.py record")
    return OK


# --- record -------------------------------------------------------------------------------------------------------


def count_of(text: str) -> int:
    """The `count` of one tools/db output (q_runner.py); Refused when the run failed or the output is cut."""
    lines = text.splitlines()
    bad = next((x for x in lines if x.startswith(("Q_ERROR", "Q_REFUSED"))), None)
    if bad:
        raise Refused(f"the query failed ({bad[:80]})")
    start = [i for i, x in enumerate(lines) if x.startswith("Q_COLUMNS ")]
    end = [i for i, x in enumerate(lines) if x.startswith("Q_ROWS ")]
    if len(start) != 1 or len(end) != 1 or end[0] < start[0]:
        raise Refused("the output is cut (no Q_COLUMNS ... Q_ROWS)")
    columns = lines[start[0]][len("Q_COLUMNS "):].split(" | ")
    rows = [x.split(" | ") for x in lines[start[0] + 1:end[0]]]
    if lines[end[0]].strip() != f"Q_ROWS shown={len(rows)} more=no":
        raise Refused(f"rows are missing ({lines[end[0]]}, {len(rows)} read)")
    if columns.count("count") != 1 or not rows:
        raise Refused("the query must return at least one row and one column named count")
    at = columns.index("count")
    if any(len(r) != len(columns) or not r[at].strip().isdigit() for r in rows):
        raise Refused("a count cell is not a number")
    return sum(int(r[at]) for r in rows)


@dataclass
class JobRun:
    """The newest run of an app's check job, read by a `reads: job` query."""
    at: datetime  # start of the run's current attempt, UTC
    checks: list[tuple[str, int, bool]]  # (check id, count, gates the result)


def job_run_of(text: str) -> JobRun:
    """The run in one tools/db output of a `reads: job` query; Refused when it cannot be used."""
    lines = text.splitlines()
    bad = next((x for x in lines if x.startswith(("Q_ERROR", "Q_REFUSED"))), None)
    if bad:
        raise Refused(f"the query failed ({bad[:80]})")
    start = [i for i, x in enumerate(lines) if x.startswith("Q_COLUMNS ")]
    end = [i for i, x in enumerate(lines) if x.startswith("Q_ROWS ")]
    if len(start) != 1 or len(end) != 1 or end[0] < start[0]:
        raise Refused("the output is cut (no Q_COLUMNS ... Q_ROWS)")
    columns = lines[start[0]][len("Q_COLUMNS "):].split(" | ")
    rows = [dict(zip(columns, x.split(" | "))) for x in lines[start[0] + 1:end[0]]]
    if lines[end[0]].strip() != f"Q_ROWS shown={len(rows)} more=no":
        raise Refused(f"rows are missing ({lines[end[0]]}, {len(rows)} read)")
    if columns != JOB_COLUMNS:
        raise Refused(f"a job result has the columns {' | '.join(JOB_COLUMNS)}")
    if not rows:
        raise Refused("the job has not run yet: wait for its first scheduled run (after the app deployed)")
    if any(r["status"] != rows[0]["status"] or r["run_at"] != rows[0]["run_at"] for r in rows):
        raise Refused("the rows are not of one run")
    if rows[0]["status"] == "failed":
        raise Refused("the newest run of the job failed: read its error on the app's Jobs page, then plan again")
    try:
        at = datetime.strptime(rows[0]["run_at"], "%Y%m%dT%H%M%S").replace(tzinfo=tour_state.UTC)
    except ValueError:
        raise Refused(f"run_at is not a time ({rows[0]['run_at'][:40]})") from None
    checks = []
    for r in rows:
        if not re.fullmatch(r"[a-z0-9_]{3,80}", r["id"]) or not r["count"].isdigit() or r["gate"] not in ("True", "False"):
            raise Refused(f"a check row of the run cannot be read ({r['id'][:40]})")
        checks.append((r["id"], int(r["count"]), r["gate"] == "True"))
    return JobRun(at, checks)


def newest_output(c: Check, dirs: list[Path]) -> tuple[datetime, Path] | None:
    """The newest output of this check's script; its time is the start of the run (UTC, in the file name)."""
    found = []
    for p in (p for d in dirs for p in d.glob(f"*-{c.script}.out")):
        m = OUTPUT.fullmatch(p.name)
        if m:
            found.append((datetime.strptime(m.group(1), "%Y%m%dT%H%M%S").replace(tzinfo=tour_state.UTC), p))
    return max(found, default=None)


def record(folder: Path, dirs: list[Path], here: Path = HERE) -> int:
    queue, steps = steps_of(here)
    issued = tour_state.parse_time((tour_state.read(folder / "plan.json") or {}).get("issued_at"))
    if issued is None:
        raise Refused("no plan: run `check.py plan` first (an output taken before the plan does not count)")
    changed = max((tour_state.parse_time(c["changed_at"]) for c in tour_state.changes(folder)), default=issued)
    results: dict[str, tuple[Check, int, datetime, str]] = {}
    jobs: dict[str, tuple[Check, JobRun, str]] = {}
    problems = []
    for c in steps:
        got = newest_output(c, dirs)
        if not got:
            problems.append(f"{c.id}: no output")
        elif got[0] < issued:
            problems.append(f"{c.id}: the output is older than the plan")
        elif got[0] < changed:
            problems.append(f"{c.id}: tours changed after this output, plan again")
        else:
            text = got[1].read_text(encoding="utf-8", errors="replace")
            try:
                if c.reads == "job":
                    jobs[c.id] = (c, job_run_of(text), got[1].name)
                else:
                    results[c.id] = (c, count_of(text), *got[:1], got[1].name)
            except Refused as e:
                problems.append(f"{c.id}: {e}")
    probe = results.pop(queue.id, None)
    if probe and probe[1]:
        print(f"WAIT: {probe[1]} job(s) still change tour data. Wait until they have ended, then plan again. To end "
              "the turn meanwhile: python3 tools/tour-sync/check.py wait --until <time> --why \"<which jobs>\"")
        return WAIT
    if probe:
        problems += [f"{c.id}: it ran before the queue probe, run it again" for c, _, at, _ in results.values()
                     if c.needs_empty_queue and at < probe[2]]
    if problems:
        raise Refused("nothing recorded:\n  " + "\n  ".join(problems))
    # a scheduled run counts only when it started after the plan, the last change and (when it needs it) the probe
    floor = max(issued, changed)
    early = [(c, run) for c, run, _ in jobs.values()
             if run.at < floor or (probe and c.needs_empty_queue and run.at < probe[2])]
    if early:
        for c, run in early:
            print(f"WAIT: {c.id}: its newest run started at {tour_state.iso(run.at)}, before the plan, the last change "
                  "or the queue probe. Run its step again after the next scheduled run, then record.")
        return WAIT
    rows = [(c.id, c.service, n, True, at, name) for c, n, at, name in results.values()]
    for c, run, name in jobs.values():
        rows += [(check_id, c.service, n, gate, run.at, name) for check_id, n, gate in run.checks]
    failed = any(n and gate for _, _, n, gate, _, _ in rows)
    oldest = min(at for *_, at, _ in rows)
    gaps = not_covered(folder, steps)
    with tour_state.locked(folder):
        removed = [{"issue": i, **r} for c in tour_state.owed(folder) for i, r in (c.get("removed") or {}).items()]
        tour_state.write(folder / "last-check.json", {
            "version": 1, "result": "FAIL" if failed else "PASS", "oldest_output_at": tour_state.iso(oldest),
            "recorded_at": tour_state.iso(tour_state.now()), "not_covered": gaps, "issues_removed": removed,
            "checks": [{"id": i, "service": service, "count": n, "result": verdict(n, gate), "gate": gate,
                        "output_at": tour_state.iso(at), "output": name} for i, service, n, gate, at, name in rows]})
        if not failed:
            tour_state.write(folder / "pending.json", {"version": 1, "changes": tour_state.owed(folder)})
    for c, n, _, _ in results.values():
        print(f"{'FAIL' if n else 'PASS'}  {c.id}: {n} ({c.compares})" + (f"\n      repair: {c.repair}" if n else ""))
    for c, run, _ in jobs.values():
        for check_id, n, gate in run.checks:
            print(f"{verdict(n, gate)}  {c.service}/{check_id}: {n} (run of {tour_state.iso(run.at)})"
                  + (f"\n      repair: {c.repair.replace('<id>', check_id)}" if n and gate else ""))
    if gaps:
        print(f"Not covered by any check, look at them by hand: {', '.join(gaps)}")
    print(f"{'FAIL' if failed else 'PASS'}: recorded, as of {tour_state.iso(oldest)}."
          + (" Repair, then plan and record again." if failed else ""))
    return FAILED if failed else OK


def verdict(n: int, gate: bool) -> str:
    """PASS at 0; above 0 FAIL, or INFO for a check that only reports (a soft-key orphan count, gate no)."""
    return "PASS" if n == 0 else ("FAIL" if gate else "INFO")


# --- status, wait, issue ------------------------------------------------------------------------------------------


def status(folder: Path) -> int:
    rows, passed = tour_state.owed(folder), tour_state.last_pass(folder)
    print(f"last passing check: {tour_state.iso(passed) if passed else 'none'}")
    for c in rows:
        wait = c.get("waiting") or {}
        print(f"owed: {c['kind']}: {c.get('command') or '?'} x{c.get('count', 1)} at {c['changed_at']} "
              f"[{', '.join(c.get('issues') or []) or 'no issue'}]"
              + (f" waits until {wait.get('until')}: {wait.get('why')}" if wait else "")
              + "".join(f" removed {i} ({r['why']})" for i, r in (c.get("removed") or {}).items()))
    reason = tour_state.waiver(folder, rows)
    print(f"waived by the tech lead: {reason}" if reason else f"{len(rows)} change(s) owed")
    return FAILED if rows and not reason else OK


def amend(folder: Path, change) -> int:
    """Apply `change` to every owed entry of pending.json."""
    with tour_state.locked(folder):
        rows = tour_state.changes(folder)
        owed = {c["id"] for c in tour_state.owed(folder)}
        if not owed:
            raise Refused("no tour change is owed a check")
        for c in rows:
            if c["id"] in owed:
                change(c)
        tour_state.write(folder / "pending.json", {"version": 1, "changes": rows})
    status(folder)
    return OK


def wait_until(folder: Path, until: str, why: str) -> int:
    t = tour_state.parse_time(until)
    if t is None or not tour_state.now() < t <= tour_state.now() + tour_state.MAX_WAIT:
        raise Refused(f"--until must be a future date or time, at most {tour_state.MAX_WAIT.days} days away")
    if len(why.strip()) < 5:
        raise Refused("--why must name the jobs the check waits for")
    return amend(folder, lambda c: c.update(waiting={"until": tour_state.iso(t), "why": why.strip()[:120]}))


def add_issue(folder: Path, issue: str) -> int:
    if not re.fullmatch(r"AA-\d+", issue):
        raise Refused("the issue is AA-<number>")

    def add(c: dict) -> None:
        c["issues"] = list(dict.fromkeys([*(c.get("issues") or []), issue]))
        (c.get("removed") or {}).pop(issue, None)

    return amend(folder, add)


def remove_issue(folder: Path, issue: str, why: str) -> int:
    """Take a wrong issue off the owed changes; who reads the record sees it, with the reason."""
    if len(why.strip()) < 5:
        raise Refused("--why must say why the changes do not belong to this issue")
    if not any(issue in (c.get("issues") or []) for c in tour_state.owed(folder)):
        raise Refused(f"no owed change names {issue}")

    def remove(c: dict) -> None:
        if issue in (c.get("issues") or []):
            c["issues"].remove(issue)
            c.setdefault("removed", {})[issue] = {"at": tour_state.iso(tour_state.now()), "why": why.strip()[:120]}

    return amend(folder, remove)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools/tour-sync/check.py", description=(__doc__ or "").split("\n\n")[0])
    sub = ap.add_subparsers(dest="mode", required=True)
    sub.add_parser("plan", help="print the read-only commands")
    rec = sub.add_parser("record", help="read the outputs and write the result")
    rec.add_argument("--dir", action="append", type=Path, default=[], help="also look for outputs here")
    sub.add_parser("status", help="what is still owed")
    wait = sub.add_parser("wait", help="jobs still run: hold the Stop reminder")
    wait.add_argument("--until", required=True)
    wait.add_argument("--why", required=True)
    issue = sub.add_parser("issue", help="add an issue to the owed changes, or remove a wrong one")
    issue.add_argument("issue")
    issue.add_argument("--remove", action="store_true")
    issue.add_argument("--why", default="")
    a = ap.parse_args(argv)
    folder = tour_state.state_dir()
    try:
        if a.mode == "plan":
            return plan(folder)
        if a.mode == "record":
            return record(folder, [tour_state.main_checkout(CHECKOUT) / ".tmp-session" / "ecsx", *a.dir])
        if a.mode == "wait":
            return wait_until(folder, a.until, a.why)
        if a.mode == "issue":
            return remove_issue(folder, a.issue, a.why) if a.remove else add_issue(folder, a.issue)
        return status(folder)
    except (Refused, q_build.Refused, OSError) as e:
        print(f"tour-sync: REFUSED: {e}", file=sys.stderr)
        return REFUSED


if __name__ == "__main__":
    sys.exit(main())
