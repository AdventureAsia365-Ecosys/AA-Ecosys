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
--max-minutes; 2 a usage or read error. Usage:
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
    log,
    normalize_repo,
    parse_target,
    pr_view,
    runs_on_commit,
    slug,
)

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
    state: str  # GREEN | RED | WAIT | ERROR
    summary: CheckSummary = field(default_factory=CheckSummary)
    detail: str = ""
    minutes: int = 0

    def line(self) -> str:
        s = self.summary
        if self.state == "GREEN":
            body = f"{len(s.green)} green"
        elif self.state == "RED":
            body = f"red: {fmt_list(s.red, 6)}"
        elif self.state == "WAIT":
            body = f"still pending: {fmt_list(s.pending, 6)}"
        else:
            body = self.detail
        extra = f" | {self.detail}" if self.detail and self.state != "ERROR" else ""
        return f"{self.state} {self.target.label}: {body} ({self.minutes} min){extra}"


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
        failed = [j.get("name", "?") for j in data.get("jobs") or []
                  if (j.get("conclusion") or "").lower() not in ("success", "skipped", "neutral", "")]
        detail = (f"failed jobs: {fmt_list(failed, 5)}; " if failed and s.red else "") + str(data.get("url") or "")
        return self._verdict(t, s, start, detail.strip("; "))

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
                return self._verdict(t, s, start, f"commit {sha[:10]}")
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
    elif "WAIT" in states:
        code = 3
    else:
        code = 0
    names = {0: "all green", 1: "RED", 2: "read error", 3: "still pending"}
    bad = [o.target.label for o in outcomes if o.state != "GREEN"]
    log(f"ci_watch: {names[code]}" + (f" in {', '.join(bad)}" if bad else ""))
    return code


if __name__ == "__main__":
    sys.exit(main())
