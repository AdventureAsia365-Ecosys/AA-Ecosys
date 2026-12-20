#!/usr/bin/env python3
"""Merge one or more PRs, refusing any PR with a red check (AA-1032, skill aa-ship).

    tools/github/ship_merge.py 'AA-CIS-App 1230' AA-CIS-Infra#585 root#438 tp#208
    tools/github/ship_merge.py --check-only cis#1230          # gate only: report, merge nothing
    tools/github/ship_merge.py --serial booking#140 booking#141   # one after the other, stop at the first failure
    tools/github/ship_merge.py 'root#1206@allow-deletes=.kiro/agents/kiro-reviewer.json,skill/kiro-delegate/**'

Targets: '<Repo> <pr>' (quoted), '<Repo>#<pr>', or loose '<Repo> <pr>' argv pairs; repo aliases root, cis, booking,
partner/crm, tp, infra. Deletions per PR (S309 T9): '<Repo>#<pr>@allow-deletes=<path>[,<glob>...]' accepts exactly
the files listed (a deleted file no entry matches still refuses the PR; `*` stays inside one folder, `**` crosses
folders); '<Repo>#<pr>@allow-deletes' accepts any deletion of that PR only. The global --allow-deletes (every PR of the
run) stays for compatibility.

Gate (every target): wait for the PR's checks, then merge only when EVERY check is green (SUCCESS, NEUTRAL or
SKIPPED), required or not — S263 #1225 merged through the queue with a red non-required "Migration preflight". A
green read is not final: a job with `needs:` gets its check only when it is queued and a workflow_run workflow starts
later, so the gate reads again after SETTLE_SECONDS, requires the same set of checks still green, and requires every
workflow run on the head commit (`gh run list --commit`) to be finished and green. A check still pending
STUCK_SECONDS after its workflow finished is stuck at GitHub: exit 5 with the rerun command, not the full wait. It also
refuses a draft PR, a PR that does not target the default branch (a stacked PR still based on its parent), a DIRTY PR,
and a PR that deletes files unless that PR allows it ('@allow-deletes[=<list>]') or --allow-deletes is given (a
squash from a stale base shows up as deletions, lessons S250/S253). The gate does not see job tables or waves: aa-ship §2 still applies before backend merges.

Stale dependency (GRD-25, S316 Booking #504, root #1368): on its first read of the PR, before it refuses a red check, the
gate asks ship_fresh.refresh_stale whether a dependency (a migration file, the schema reference, the ERD pages) merged
on the default branch after the PR's last CI. When one did, the default branch is merged into the branch (no rebase,
no force, pre-push hook; ship_wave.update_stacked_branch) and the gate waits for the checks of the new head; a re-run
of the old run would reuse the old merge. --check-only only prints a WARN line.

ECS exec guard (AA-1048): an AA-CIS-App PR that touches the api/worker deploy paths is not merged while a
tools/ecs/ecsx.sh script runs in aa-cis-dev-api / -worker (a fresh heartbeat scripts/out/<run id>.txt.running on the
scripts bucket; read-only `aws s3api list-objects-v2`): the deploy would kill it. The refusal names the run id
(exit 4); --allow-running-exec merges anyway (the tech lead's call; a WARN line and a JSON line in
.tmp-session/ship-overrides.jsonl). An unreadable listing (expired MFA) refuses too. Logic: ship_deploy.py.

Change control (AA-1162, S286 decision D4): tools/github/change_control.json holds a switch that is OFF today (no
extra read, no refusal). ON (trigger in skill aa-ship §1: the first pilot with real data) it refuses, after the gate
and before the merge call (exit 4), a risky PR (risky label, or a changed file matching the config's risky paths)
without an APPROVED review of the gated head by a human (non-bot) reviewer; logic and rules: change_control.py.

Merge: AA-CIS-App, AA-Booking, AA-Partner, AA-TripPlanner-Web (AA-1119) through the merge queue (mergeq.sh). When
mergeq.sh exits 4 "not in the queue" and the PR is not merged, the merge-queue entries and the PR's merge_group runs
are read before failing: while either still holds the PR, the tool waits (S273: exit 4 while the PR's own group CI
ran). Infra and the root repo squash through the aa-agent App with --match-head-commit (the head that was gated). Queue repos run in
parallel (one worker per PR, lesson S257); PRs of one non-queue repo run one after the other. --serial keeps the given
order for all.

Exit: 0 all merged (or green with --check-only) | 2 usage / gh error | 3 a check or workflow run red, or none
reported | 4 refused (draft, base, DIRTY, deletions, closed, change control) or merge failed | 5 checks still pending at --timeout.
Orchestrator only: .claude/hooks/subagent-guardrails.sh refuses any subagent command that names this tool (the merge
runs inside it, out of the hook's sight). Holds no secrets.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import change_control
import ship_deploy
import ship_fresh
from ship_common import (
    AS_APP,
    GATE_ENV,
    MERGEQ,
    QUEUE_REPOS,
    Runner,
    ShipError,
    classify_checks,
    classify_runs,
    default_branch,
    fmt_list,
    gh_json,
    log,
    parse_target,
    parse_targets,
    pr_view,
    removed_files,
    runs_on_commit,
    slug,
    stuck_checks,
    warn_mfa,
)

NO_CHECKS_GRACE = 180  # seconds to wait for a first check to register on a fresh head
# A green read is confirmed by a second one this much later: checks of `needs:` jobs and workflow_run workflows are
# created late (the failure mode of S263 #1225: a red non-required check after the merge).
SETTLE_SECONDS = 25
STUCK_SECONDS = 300  # a check still pending this long after its workflow finished is stuck at GitHub (S314)


# S309 T9: deletions allowed per PR. True = any deletion of that PR; a tuple = only the files its entries match;
# False / () = none (the default gate).
ALLOW_DELETES_RE = re.compile(r"@allow-deletes(?:=(?P<list>[^@>]*))?\s*$")


def split_allow_deletes(text: str) -> tuple[str, bool | tuple[str, ...]]:
    """'cis#1867@allow-deletes' -> ('cis#1867', True); 'root#9@allow-deletes=a.md,docs/x/**' -> ('root#9', ('a.md',
    'docs/x/**')); a target without the suffix -> (text, False). An empty list ('@allow-deletes=') is a usage error."""
    m = ALLOW_DELETES_RE.search(text)
    if not m:
        return text, False
    rest = text[:m.start()]
    if m.group("list") is None:
        return rest, True
    entries = tuple(x.strip() for x in m.group("list").split(",") if x.strip())
    if not entries:
        raise ShipError(f"'{text}': @allow-deletes= needs the paths the PR deletes (bare @allow-deletes: any)", 2)
    return rest, entries


def _glob_re(pattern: str) -> re.Pattern:
    """`*` and `?` stay inside one path segment, `**` crosses folders; anything else is literal."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        elif pattern[i] == "?":
            out, i = out + "[^/]", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out)


def unlisted_deletes(gone: list[str], allow) -> list[str]:
    """The deleted files the PR's allowance does not cover: none when allow is True, every one when it is empty."""
    if allow is True:
        return []
    pats = [_glob_re(e) for e in (allow or ())]
    return [f for f in gone if not any(p.fullmatch(f) for p in pats)]


def combine_allow(global_flag: bool, per_pr: bool | tuple[str, ...]) -> bool | tuple[str, ...]:
    """The run-wide --allow-deletes wins; else the PR's own allowance."""
    return True if global_flag else per_pr


def _stuck_now(runner: Runner, repo: str, pr: dict, pending: list[str]) -> dict[str, int]:
    """stuck_checks on the PR's head; nothing when the runs cannot be read (the wait then goes on as before)."""
    try:
        return stuck_checks(pending, runs_on_commit(runner, repo, str(pr.get("headRefOid") or "")))
    except ShipError:
        return {}


def gate(runner: Runner, repo: str, n: int, *, timeout: float = 2400, interval: float = 60,
         allow_deletes: bool | tuple[str, ...] = False, expect_head: str | None = None, refresh=None,
         check_only: bool = False) -> dict:
    """Wait for the PR's checks; return the PR (state MERGED is returned as is) or raise ShipError. `refresh`
    (ship_fresh.refresh_stale) runs once, on the first read of an open PR: a head it pushes is the one gated."""
    t0 = runner.now()
    tag = f"{repo}#{n}"
    seen_green: frozenset | None = None  # the green set of the previous read, confirmed by the next one
    stuck_since: dict[str, float] = {}  # pending check whose workflow has finished -> when that was first seen
    while True:
        pr = pr_view(runner, repo, n)
        elapsed = runner.now() - t0
        if pr.get("state") == "MERGED":
            return pr
        if pr.get("state") == "CLOSED":
            raise ShipError(f"{tag} REFUSED: the PR is closed", 4)
        if refresh is not None and not expect_head:
            # GRD-25: a dependency merged after the PR's last CI: merge the base in before reading its checks
            fresh = refresh(runner, repo, n, pr=pr, check_only=check_only)
            refresh = None
            if fresh:
                expect_head = fresh
                runner.sleep(min(interval, 30))
                continue
        refresh = None
        if expect_head and pr.get("headRefOid") != expect_head:
            if elapsed >= timeout:
                raise ShipError(f"{tag} GitHub still shows head {str(pr.get('headRefOid'))[:8]}, "
                                f"not the pushed {expect_head[:8]}", 5)
            runner.sleep(min(interval, 30))
            continue
        s = classify_checks(pr.get("statusCheckRollup"))
        if s.red:
            raise ShipError(f"{tag} REFUSED: red checks: {fmt_list(s.red)}", 3)
        if s.total == 0:
            if elapsed >= NO_CHECKS_GRACE:
                raise ShipError(f"{tag} REFUSED: no check reported on head {str(pr.get('headRefOid'))[:8]}", 3)
            runner.sleep(min(interval, 30))
            continue
        if s.pending:
            if elapsed >= timeout:
                raise ShipError(f"{tag} checks still pending after {int(timeout)}s: {fmt_list(s.pending)}", 5)
            stuck = _stuck_now(runner, repo, pr, s.pending)
            stuck_since = {k: stuck_since.get(k, elapsed) for k in stuck}
            old = [k for k, since in stuck_since.items() if elapsed - since >= STUCK_SECONDS]
            if old:
                ids = sorted({stuck[k] for k in old})
                raise ShipError(f"{tag} STUCK at GitHub: {fmt_list(old)} still pending {STUCK_SECONDS}s after the "
                                f"workflow finished; rerun it, then ship again: "
                                + "; ".join(f"tools/github/as-app.sh --repos {repo} -- gh run rerun {i} -R {slug(repo)}"
                                            for i in ids), 5)
            seen_green = None
            runner.sleep(interval)
            continue
        green = frozenset(s.green)
        if green != seen_green:
            # First all-green read, or the set changed since the last one: read again before trusting it.
            seen_green = green
            runner.sleep(SETTLE_SECONDS)
            continue
        head = str(pr.get("headRefOid") or "")
        rs = classify_runs(runs_on_commit(runner, repo, head))
        if rs.red:
            raise ShipError(f"{tag} REFUSED: red workflow runs on head {head[:8]}: {fmt_list(rs.red)}", 3)
        if rs.pending:
            if elapsed >= timeout:
                raise ShipError(f"{tag} workflow runs still pending after {int(timeout)}s: {fmt_list(rs.pending)}", 5)
            seen_green = None
            runner.sleep(interval)
            continue
        break
    if pr.get("isDraft"):
        raise ShipError(f"{tag} REFUSED: draft PR (gh pr ready first)", 4)
    base = default_branch(repo)
    if pr.get("baseRefName") != base:
        raise ShipError(f"{tag} REFUSED: base is '{pr.get('baseRefName')}', not {base} "
                        f"(stacked PR: retarget or use ship_train.py)", 4)
    if pr.get("mergeStateStatus") == "DIRTY":
        raise ShipError(f"{tag} REFUSED: DIRTY (conflicts with {base})", 4)
    if allow_deletes is not True:
        gone = removed_files(runner, repo, n)
        extra = unlisted_deletes(gone, allow_deletes)
        if extra and allow_deletes:
            raise ShipError(f"{tag} REFUSED: the PR deletes {len(extra)} file(s) its @allow-deletes list does not "
                            f"name: {fmt_list(extra, 8)} (check the base, or add them to the list)", 4)
        if extra:
            raise ShipError(f"{tag} REFUSED: the PR deletes {len(gone)} file(s): {fmt_list(gone, 8)} "
                            f"(check the base; when intended: '{tag}@allow-deletes=<paths>' for this PR)", 4)
        if gone:
            log(f"{tag}: deletes {len(gone)} file(s), each named by its @allow-deletes list")
    log(f"{tag}: all {len(s.green)} checks green, head {str(pr.get('headRefOid'))[:8]}")
    return pr


def _merged_sha(runner: Runner, repo: str, n: int, tries: int = 4) -> str | None:
    """GitHub can report OPEN for a few seconds after the queue merged (lesson S255): read again before failing."""
    for i in range(tries):
        pr = pr_view(runner, repo, n)
        if pr.get("state") == "MERGED":
            return ((pr.get("mergeCommit") or {}).get("oid")) or ""
        if i < tries - 1:
            runner.sleep(10)
    return None


# mergeq.sh's "left the queue" line (exit 4). S273: printed while the PR's own merge_group CI was still running with
# several CIS PRs queued at once; isInMergeQueue read false for a moment while the queue rebuilt its groups.
LEFT_QUEUE = "not in the queue"
QUEUE_ENTRIES = ("query($o:String!,$r:String!,$b:String!){repository(owner:$o,name:$r){mergeQueue(branch:$b)"
                 "{entries(first:100){nodes{state position pullRequest{number}}}}}}")


def queue_hold(runner: Runner, repo: str, n: int) -> str:
    """What still holds the PR in the merge queue: its queue entry, or a merge_group run of its group branch
    (gh-readonly-queue/<base>/pr-<n>-<sha>) that has not finished. '' when neither (it has really left). A read that
    fails counts as nothing found (the caller then reports the failure as before)."""
    base = default_branch(repo)
    owner, name = slug(repo).split("/", 1)
    try:
        data = gh_json(runner, ["gh", "api", "graphql", "-f", f"query={QUEUE_ENTRIES}", "-f", f"o={owner}",
                                "-f", f"r={name}", "-f", f"b={base}"])
    except ShipError as e:
        log(f"{repo}#{n}: merge queue entries unreadable ({e})")
        data = None
    queue = (((data or {}).get("data") or {}).get("repository") or {}).get("mergeQueue") if isinstance(data, dict) \
        else None
    for node in (((queue or {}).get("entries") or {}).get("nodes") or []):
        if ((node or {}).get("pullRequest") or {}).get("number") == n:
            return f"queue entry {node.get('state') or '?'} at position {node.get('position')}"
    try:
        runs = gh_json(runner, ["gh", "run", "list", "-R", slug(repo), "--event", "merge_group", "-L", "50",
                                "--json", "databaseId,name,headBranch,status,conclusion"])
    except ShipError as e:
        log(f"{repo}#{n}: merge_group runs unreadable ({e})")
        runs = []
    prefix = f"gh-readonly-queue/{base}/pr-{n}-"
    live = [r for r in (runs if isinstance(runs, list) else [])
            if str(r.get("headBranch") or "").startswith(prefix) and (r.get("status") or "").lower() != "completed"]
    if live:
        return "merge_group run " + ", ".join(f"{r.get('name')} {r.get('status')}" for r in live[:3])
    return ""


def _wait_out_queue(runner: Runner, repo: str, n: int, *, timeout: float, interval: float) -> str | None:
    """mergeq.sh said the PR left the queue: trust that only once queue_hold() finds nothing, then read the PR state
    again. Return the merge SHA, or None when it really left (or is still held at the timeout)."""
    tag = f"{repo}#{n}"
    t0 = runner.now()
    while True:
        hold = queue_hold(runner, repo, n)
        if not hold:
            return _merged_sha(runner, repo, n)
        if runner.now() - t0 >= timeout:
            log(f"{tag}: still held in the merge queue after {int(timeout)}s ({hold})")
            return None
        log(f"{tag}: mergeq.sh reported '{LEFT_QUEUE}', but {hold}: waiting")
        runner.sleep(interval)
        pr = pr_view(runner, repo, n)
        if pr.get("state") == "MERGED":
            return ((pr.get("mergeCommit") or {}).get("oid")) or ""


def merge_one(runner: Runner, repo: str, n: int, *, check_only: bool = False, timeout: float = 2400,
              interval: float = 60, allow_deletes: bool | tuple[str, ...] = False, expect_head: str | None = None,
              queue_timeout: float = 5400, allow_running_exec: bool = False,
              change_control_cfg: dict | None = None, refresh=ship_fresh.refresh_stale,
              push_refresh: bool | None = None) -> str:
    """Gate and merge one PR. Return the merge SHA ('' with --check-only); raise ShipError on refusal/failure.
    `refresh` (GRD-25) merges the base into a PR whose dependency merged after its last CI; it pushes unless
    check_only, or when `push_refresh` is True (ship_wave gates a backend PR with check_only, then merges it)."""
    tag = f"{repo}#{n}"
    push = (not check_only) if push_refresh is None else push_refresh
    pr = gate(runner, repo, n, timeout=timeout, interval=interval, allow_deletes=allow_deletes,
              expect_head=expect_head, refresh=refresh, check_only=not push)
    if pr.get("state") == "MERGED":
        sha = ((pr.get("mergeCommit") or {}).get("oid")) or ""
        log(f"{tag}: already merged {sha[:8]}")
        return sha
    # AA-1162: change control (tools/github/change_control.json). OFF today: reads nothing, refuses nothing. ON: a risky
    # PR needs a human APPROVED review of the gated head (exit 4); part of the gate, so --check-only reports it too.
    change_control.check(runner, repo, n, str(pr.get("headRefOid") or ""), cfg=change_control_cfg)
    if check_only:
        log(f"{tag}: green, not merged (--check-only)")
        return ""
    # AA-1048: a CIS PR that deploys api/worker is not merged while an ECS exec script runs there (the deploy kills it)
    ship_deploy.exec_guard(runner, repo, n, allow=allow_running_exec)
    os.environ[GATE_ENV] = "ship_merge"  # as-app.sh lets a gated `gh pr merge` through (AA-1024); inherited below
    if repo in QUEUE_REPOS:
        r = runner.stream([MERGEQ, repo, str(n)], prefix=f"{tag}: ", timeout=queue_timeout)
        why = f"mergeq.sh exit {r.rc}: {r.last_line()}"
    else:
        head = str(pr.get("headRefOid") or "")
        r = runner.run([AS_APP, "--repos", repo, "--", "gh", "pr", "merge", str(n), "-R", slug(repo), "--squash",
                        "--match-head-commit", head], timeout=180)
        why = f"gh pr merge exit {r.rc}: {r.last_line()}"
    sha = _merged_sha(runner, repo, n)
    if sha is None and repo in QUEUE_REPOS and r.rc == 4 and LEFT_QUEUE in r.out:
        sha = _wait_out_queue(runner, repo, n, timeout=queue_timeout, interval=interval)
    if sha is None:
        raise ShipError(f"{tag} NOT MERGED ({why})", 4)
    log(f"{tag}: MERGED {sha[:8]}")
    return sha


def run_targets(runner: Runner, targets: list[tuple[str, int]], *, serial: bool = False,
                per_pr: dict[tuple[str, int], dict] | None = None, **kw) -> int:
    """Merge every target; return the worst exit code (0 when all merged). per_pr {(repo, n): {kw: value}} overrides
    the run-wide keywords for one PR (its '@allow-deletes' allowance)."""
    per_pr = per_pr or {}
    if serial:
        groups = [targets]
    else:
        groups = []
        by_repo: dict[str, list] = {}
        for t in targets:
            if t[0] in QUEUE_REPOS:
                groups.append([t])
            else:
                by_repo.setdefault(t[0], []).append(t)
        groups.extend(by_repo.values())

    results: dict[tuple[str, int], tuple[int, str]] = {}

    def work(group: list[tuple[str, int]]) -> None:
        for i, (repo, n) in enumerate(group):
            try:
                sha = merge_one(runner, repo, n, **{**kw, **per_pr.get((repo, n), {})})
                results[(repo, n)] = (0, f"MERGED {sha[:8]}" if sha else "green (not merged)")
            except ShipError as e:
                log(f"ERROR {e}")
                results[(repo, n)] = (e.code, str(e))
                for rest in group[i + 1:]:
                    results[rest] = (4, f"{rest[0]}#{rest[1]} skipped: an earlier PR in the same run failed")
                return

    if len(groups) == 1:
        work(groups[0])
    else:
        with ThreadPoolExecutor(max_workers=len(groups)) as pool:
            list(pool.map(work, groups))

    log("SUMMARY")
    worst = 0
    for t in targets:
        code, msg = results.get(t, (4, "not run"))
        log(f"  {t[0]}#{t[1]}: {'ok' if code == 0 else f'exit {code}'} - {msg}")
        worst = max(worst, code)
    return worst


def main(argv: list[str] | None = None, runner: Runner | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("targets", nargs="+", help="'<Repo> <pr>' or '<Repo>#<pr>'[@allow-deletes[=<path>,...]]")
    ap.add_argument("--check-only", action="store_true", help="gate and report, merge nothing")
    ap.add_argument("--serial", action="store_true", help="one PR after the other in the given order")
    ap.add_argument("--allow-deletes", action="store_true",
                    help="accept deletions in EVERY PR of the run (prefer '<Repo>#<pr>@allow-deletes=<paths>')")
    ap.add_argument("--timeout", type=float, default=2400, help="max seconds to wait for checks (default 2400)")
    ap.add_argument("--interval", type=float, default=60, help="seconds between check reads (min 30)")
    ap.add_argument("--queue-timeout", type=float, default=5400, help="max seconds for mergeq.sh (default 5400)")
    ap.add_argument(ship_deploy.ALLOW_FLAG, dest="allow_running_exec", action="store_true",
                    help="merge a CIS api/worker PR although an ECS exec script runs there (tech lead's call, logged)")
    a = ap.parse_args(argv)
    runner = runner or Runner()
    try:
        targets, per_pr = parse_targets_with_flags(a.targets, a.allow_deletes)
    except ShipError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return e.code
    if not a.check_only:
        warn_mfa(runner)
    return run_targets(runner, targets, serial=a.serial, per_pr=per_pr, check_only=a.check_only, timeout=a.timeout,
                       interval=max(30.0, a.interval), allow_deletes=a.allow_deletes, queue_timeout=a.queue_timeout,
                       allow_running_exec=a.allow_running_exec)


def parse_targets_with_flags(args: list[str], allow_all: bool = False
                             ) -> tuple[list[tuple[str, int]], dict[tuple[str, int], dict]]:
    """parse_targets plus the per-PR '@allow-deletes[=<list>]' suffix. The suffix goes on a '<Repo>#<pr>' (or quoted
    '<Repo> <pr>') target; on the number of a loose pair it is a usage error."""
    plain: list[str] = []
    flagged: list[tuple[str, bool | tuple[str, ...]]] = []
    for a in args:
        rest, allow = split_allow_deletes(a)
        plain.append(rest)
        if allow is not False:
            if rest.strip().isdigit() or not re.search(r"[#\s]\d+\s*$", rest):
                raise ShipError(f"'{a}': put @allow-deletes on a '<Repo>#<pr>' target", 2)
            flagged.append((rest, allow))
    targets = parse_targets(plain)
    per_pr: dict[tuple[str, int], dict] = {}
    for rest, allow in flagged:
        per_pr[parse_target(rest)] = {"allow_deletes": combine_allow(allow_all, allow)}
    return targets, per_pr


if __name__ == "__main__":
    sys.exit(main())
