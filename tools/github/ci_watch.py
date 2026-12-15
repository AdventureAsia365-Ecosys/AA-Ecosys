#!/usr/bin/env python3
"""Watch CI and deploy runs in the background and report once, when they are done (AA-1420, S313).

The orchestrator starts it with the Bash tool's run_in_background, goes on with other work, and is notified when it
exits: the last lines say GREEN / RED / WAIT per target, and the exit code sums it up. Read-only: it calls only
`gh pr view`, `gh pr checks --watch`, `gh run list / view / watch` and `gh api` GETs, never a write, never AWS.

Targets (several in one call are watched in parallel):
  cis#1234                a PR: every check of its head (the rollup ship_merge reads), until none is pending
  run:cis:123456789       one workflow run (gh run watch), then its conclusion and failed jobs
  commit:cis:<sha>        every workflow run on one commit (CI on a merge commit, then the deploy it triggers):
                          each pending run is watched; after the last one ends the list is read again after
                          --settle seconds, because a deploy started by workflow_run shows up only then
  main:cis                the newest commit of the repo's default branch, then as commit:

Exit: 0 every target green; 1 a target red (failed or cancelled check / run); 3 a target still pending at
--max-minutes, or a run: target a newer run replaced (SUPERSEDED: watch that one); 2 a usage or read error. Usage:
  python3 tools/github/ci_watch.py cis#1234 main:booking --max-minutes 60
Skill aa-ship section "Chờ CI / deploy" and aa-session describe when to start it. Tests: test_ci_watch.py.

The wait bounds (--max-minutes, --settle, --interval) are CLI options with defaults, not settings: the root repo's
agent tools have no admin-editable settings store (follow-up noted in docs/implementation-notes/AA-1420.md).
"""

from __future__ import annotations

import argparse
import re
import sys
import threading
from dataclasses import dataclass, field

from ship_common import (
    CheckSummary,
    Runner,
    ShipError,
    classify_checks,
    classify_runs,
    default_branch,
    fmt_list,
    gh_json,
    job_annotations,
    job_log,
    log,
    normalize_repo,
    parse_target,
    pr_view,
    runs_on_commit,
    slug,
)

# S313 lesson guards (AA-1425 slice C): read a red run before fixing anything.
LOG_TAIL_LINES = 15  # lines of each failed job's log printed under a red run target
TS_PREFIX = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z\s?")
PYTEST_FAILED = re.compile(r"(^|\s)(FAILED|ERROR) \S+|short test summary info|\d+ (failed|errors?)\b")
# A pytest job was cut off: its progress stops before pytest's last line, or the runner itself says it went away.
PYTEST_PROGRESS = re.compile(r"\[\s*\d{1,3}%\]")
PYTEST_RESULT = re.compile(r"\b(\d+ (passed|skipped|deselected|xfailed|xpassed)\b.*|no tests ran) in \d[\d.]*\s?s")
# Without -v a failed test is only an F (or an E) among the progress dots: "tests/unit/test_a.py ..F. [ 48%]".
PYTEST_RED_DOTS = re.compile(r"(?:^|\s)[.sxXpP]*[FE][.sxXpPFE]*\s*(?:\[\s*\d{1,3}%\]\s*)?$", re.MULTILINE)
RUNNER_GONE = re.compile(r"runner has received a shutdown signal|lost communication with the server", re.IGNORECASE)
STEP_FAILED = re.compile(r"##\[error\]Process completed with exit code", re.IGNORECASE)
# Why GitHub stopped a job. The job time limit and the superseding run are named in the annotations, not in the log.
TIME_LIMIT = re.compile(r"[^\n]*(?:exceeded the maximum execution time|The action .+ has timed out after \d+)[^\n]*",
                        re.IGNORECASE)
SUPERSEDED = re.compile(r"Canceling since a higher priority waiting request", re.IGNORECASE)
CANCELED = re.compile(r"The operation was canceled", re.IGNORECASE)
POLICY_HINT = "check the org Actions policy for this workflow before editing it"
DEFAULT_MAX_MINUTES = 90
DEFAULT_SETTLE_S = 90
DEFAULT_INTERVAL_S = 30


@dataclass
class Target:
    kind: str  # pr | run | commit | main
    repo: str
    ref: str  # PR number, run id, sha or branch
    label: str


@dataclass
class Outcome:
    target: Target
    state: str  # GREEN | RED | WAIT | SUPERSEDED | ERROR
    summary: CheckSummary = field(default_factory=CheckSummary)
    detail: str = ""
    minutes: int = 0
    tails: list[str] = field(default_factory=list)  # failed jobs' log tails (run targets)

    def line(self) -> str:
        s = self.summary
        if self.state == "GREEN":
            body = f"{len(s.green)} green"
        elif self.state == "RED":
            body = f"red: {fmt_list(s.red, 6)}"
        elif self.state == "WAIT":
            body = f"still pending: {fmt_list(s.pending, 6)}"
        elif self.state == "SUPERSEDED":
            body = "a newer run of the same workflow replaced it, no verdict: watch the newer run"
        else:
            body = self.detail
        extra = f" | {self.detail}" if self.detail and self.state != "ERROR" else ""
        head = f"{self.state} {self.target.label}: {body} ({self.minutes} min){extra}"
        return "\n".join([head, *self.tails])


def startup_policy_hints(runs: list[dict]) -> list[str]:
    """S313 lesson 248: startup_failure of a pull_request_target workflow (Secret Scan) is the org Actions policy
    refusing the workflow, not a broken workflow file."""
    return [f"{r.get('workflowName') or r.get('name') or '?'} startup_failure on pull_request_target: {POLICY_HINT}"
            for r in runs if (r.get("conclusion") or "").lower() == "startup_failure"
            and (r.get("event") or "") == "pull_request_target"]


def time_limit(log_text: str, notes: str | None) -> str:
    """The message of the job or step time limit that ended the job, else ""."""
    m = TIME_LIMIT.search(f"{notes or ''}\n{log_text}")
    return TS_PREFIX.sub("", m.group(0)).replace("##[error]", "").strip() if m else ""


def runner_lost(log_text: str, notes: str | None = "") -> bool:
    """S313 lesson 245: a pytest job that was cut off mid-run (the runner was lost), not failed by a test or by another
    step: requeue it instead of fixing a test. `notes` is the job's annotations (None: unreadable). True needs evidence
    of the cut: the runner says it went away, or pytest progress with no result line after it, no step that ended by
    itself and nobody who canceled the job. A failed test (also an F or E in the progress dots), a later gate that
    failed after pytest passed (coverage, lint), a job or step time limit and a superseded run are never a lost runner;
    with unreadable annotations only the runner's own message counts, because a time limit cannot be ruled out."""
    if "pytest" not in log_text or PYTEST_FAILED.search(log_text) or PYTEST_RED_DOTS.search(log_text):
        return False
    both = f"{notes or ''}\n{log_text}"
    if TIME_LIMIT.search(both) or SUPERSEDED.search(both):
        return False
    if RUNNER_GONE.search(both):
        return True
    if notes is None or CANCELED.search(both) or STEP_FAILED.search(log_text):
        return False
    progress = list(PYTEST_PROGRESS.finditer(log_text))
    return bool(progress) and not PYTEST_RESULT.search(log_text, progress[-1].end())


def parse(text: str) -> Target:
    """cis#12 | run:cis:123 | commit:cis:<sha> | main:cis"""
    t = text.strip()
    m = re.fullmatch(r"run:([^:]+):(\d+)", t)
    if m:
        repo = normalize_repo(m.group(1))
        return Target("run", repo, m.group(2), f"{repo} run {m.group(2)}")
    m = re.fullmatch(r"commit:([^:]+):([0-9a-fA-F]{7,40})", t)
    if m:
        repo = normalize_repo(m.group(1))
        return Target("commit", repo, m.group(2).lower(), f"{repo}@{m.group(2)[:10]}")
    m = re.fullmatch(r"main:([^:]+)", t)
    if m:
        repo = normalize_repo(m.group(1))
        return Target("main", repo, default_branch(repo), f"{repo}@{default_branch(repo)}")
    repo, n = parse_target(t)
    return Target("pr", repo, str(n), f"{repo}#{n}")


class Watcher:
    def __init__(self, runner: Runner, max_minutes: int, settle_s: int, interval_s: int) -> None:
        self.r = runner
        self.max_s = max_minutes * 60
        self.settle_s = settle_s
        self.interval_s = interval_s

    def _left(self, start: float) -> float:
        return self.max_s - (self.r.now() - start)

    def _minutes(self, start: float) -> int:
        return int((self.r.now() - start) // 60)

    def _verdict(self, t: Target, s: CheckSummary, start: float, detail: str = "") -> Outcome:
        if s.red:
            state = "RED"
        elif s.pending:
            state = "WAIT"
        elif s.total == 0:
            return Outcome(t, "ERROR", s, "no check or run found", self._minutes(start))
        else:
            state = "GREEN"
        return Outcome(t, state, s, detail, self._minutes(start))

    # -- a PR ----------------------------------------------------------------------------------------------------
    def watch_pr(self, t: Target, start: float) -> Outcome:
        while True:
            data = pr_view(self.r, t.repo, int(t.ref))
            s = classify_checks(data.get("statusCheckRollup"))
            detail = "" if data.get("state") == "OPEN" else f"PR {str(data.get('state')).lower()}"
            if (s.total and not s.pending) or self._left(start) <= 0:
                return self._verdict(t, s, start, detail)
            # gh polls for us; when it returns (done, or an early exit) the rollup is read again
            res = self.r.run(["gh", "pr", "checks", t.ref, "-R", slug(t.repo), "--watch",
                              "--interval", str(self.interval_s)], timeout=max(1.0, self._left(start)))
            if res.rc not in (0, 1) or "no checks reported" in (res.out + res.err):
                self.r.sleep(self.interval_s)  # no check has started yet, or gh stopped early: never a busy loop

    # -- one run -------------------------------------------------------------------------------------------------
    def _run_view(self, repo: str, run_id: str) -> dict:
        data = gh_json(self.r, ["gh", "run", "view", run_id, "-R", slug(repo), "--json",
                                "databaseId,name,workflowName,event,status,conclusion,createdAt,url,jobs"])
        if not isinstance(data, dict):
            raise ShipError(f"{repo} run {run_id}: unexpected gh output", 2)
        return data

    def watch_run(self, t: Target, start: float) -> Outcome:
        data = self._run_view(t.repo, t.ref)
        if (data.get("status") or "").lower() != "completed" and self._left(start) > 0:
            self.r.run(["gh", "run", "watch", t.ref, "-R", slug(t.repo), "--exit-status",
                        "--interval", str(self.interval_s)], timeout=max(1.0, self._left(start)))
            data = self._run_view(t.repo, t.ref)
        s = classify_runs([data])
        failed_jobs = [j for j in data.get("jobs") or []
                       if (j.get("conclusion") or "").lower() not in ("success", "skipped", "neutral", "")]
        failed = [j.get("name", "?") for j in failed_jobs]
        notes, tails = startup_policy_hints([data]), []
        replaced = False
        real = any((j.get("conclusion") or "").lower() != "cancelled" for j in failed_jobs)
        if s.red:
            # S313 lesson 279: `gh run view --log` can come back empty for a finished run; the job-log API does not.
            for j in [j for j in failed_jobs if j.get("databaseId")][:5]:
                name = j.get("name", "?")
                why = job_annotations(self.r, slug(t.repo), j["databaseId"])
                if why and SUPERSEDED.search(why):
                    replaced = True
                    continue
                res = job_log(self.r, slug(t.repo), j["databaseId"])
                limit = time_limit(res.out, why)
                if limit:
                    real = True
                    notes.append(f"{name}: RED (time limit: {limit})")
                elif why is None:
                    notes.append(f"{name}: annotations unreadable, a time limit is not ruled out")
                if not res.ok:
                    tails.append(f"  [{name}] log unreadable: {res.last_line()}; annotations: "
                                 f"{'; '.join((why or 'none').splitlines())}")
                    continue
                if runner_lost(res.out, why):
                    notes.append(f"{name}: RED (runner lost, no test failed): requeue")
                lines = [TS_PREFIX.sub("", x).rstrip() for x in res.out.splitlines() if x.strip()]
                tails.extend(f"  [{name}] {x}" for x in lines[-LOG_TAIL_LINES:])
        detail = "; ".join([*( [f"failed jobs: {fmt_list(failed, 5)}"] if failed and s.red else []), *notes,
                            str(data.get("url") or "")]).strip("; ")
        o = self._verdict(t, s, start, detail)
        if replaced and not real:
            o.state, o.detail = "SUPERSEDED", str(data.get("url") or "")
            tails = []
        o.tails = tails
        return o

    # -- every run on a commit -----------------------------------------------------------------------------------
    def watch_commit(self, t: Target, start: float, sha: str) -> Outcome:
        settled_count = -1
        while True:
            runs = runs_on_commit(self.r, t.repo, sha)
            s = classify_runs(runs)
            if self._left(start) <= 0:
                return self._verdict(t, s, start)
            pending = [r for r in runs if (r.get("status") or "").lower() != "completed"]
            if pending:
                settled_count = -1
                rid = str(pending[0].get("databaseId"))
                self.r.run(["gh", "run", "watch", rid, "-R", slug(t.repo), "--exit-status",
                            "--interval", str(self.interval_s)], timeout=max(1.0, self._left(start)))
                continue
            if settled_count == len(runs) and runs:
                return self._verdict(t, s, start, "; ".join([f"commit {sha[:10]}", *startup_policy_hints(runs)]))
            # all finished: wait once for runs that start from these (deploy on workflow_run), then read again
            settled_count = len(runs)
            self.r.sleep(self.settle_s if runs else self.interval_s)

    def watch(self, t: Target) -> Outcome:
        start = self.r.now()
        try:
            if t.kind == "pr":
                return self.watch_pr(t, start)
            if t.kind == "run":
                return self.watch_run(t, start)
            sha = t.ref
            if t.kind == "main":
                res = self.r.run(["gh", "api", f"repos/{slug(t.repo)}/commits/{t.ref}", "--jq", ".sha"], timeout=60)
                sha = res.out.strip()
                if not res.ok or not re.fullmatch(r"[0-9a-f]{40}", sha):
                    raise ShipError(f"{t.label}: cannot read the newest commit ({res.last_line()})", 2)
                t.label = f"{t.repo}@{t.ref} {sha[:10]}"
            return self.watch_commit(t, start, sha)
        except ShipError as e:
            return Outcome(t, "ERROR", detail=str(e), minutes=self._minutes(start))


def main(argv: list[str] | None = None, runner: Runner | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("targets", nargs="+", help="cis#12 | run:cis:<id> | commit:cis:<sha> | main:cis")
    ap.add_argument("--max-minutes", type=int, default=DEFAULT_MAX_MINUTES)
    ap.add_argument("--settle", type=int, default=DEFAULT_SETTLE_S, help="seconds to wait for follow-on runs")
    ap.add_argument("--interval", type=int, default=DEFAULT_INTERVAL_S, help="gh polling interval, seconds")
    a = ap.parse_args(argv)
    try:
        targets = [parse(x) for x in a.targets]
    except ShipError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 2
    w = Watcher(runner or Runner(), a.max_minutes, a.settle, a.interval)
    log(f"ci_watch: watching {', '.join(t.label for t in targets)} (max {a.max_minutes} min)")
    outcomes: list[Outcome] = []
    lock = threading.Lock()

    def one(t: Target) -> None:
        o = w.watch(t)
        with lock:
            outcomes.append(o)
        log(o.line())

    threads = [threading.Thread(target=one, args=(t,), daemon=True) for t in targets]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    states = [o.state for o in outcomes]
    if "ERROR" in states:
        code = 2
    elif "RED" in states:
        code = 1
    elif "WAIT" in states or "SUPERSEDED" in states:
        code = 3
    else:
        code = 0
    names = {0: "all green", 1: "RED", 2: "read error", 3: "still pending or superseded"}
    bad = [o.target.label for o in outcomes if o.state != "GREEN"]
    log(f"ci_watch: {names[code]}" + (f" in {', '.join(bad)}" if bad else ""))
    return code


if __name__ == "__main__":
    sys.exit(main())
