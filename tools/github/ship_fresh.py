#!/usr/bin/env python3
"""Merge the new base into a PR whose dependency merged after the PR's last CI (GRD-25, S316 lessons).

A PR's checks run on the merge of its head with the default branch AS IT WAS when the run was created, and a re-run
of a red run reuses that merge. When a dependency merged on the default branch after the PR's last CI, the PR's
checks never saw it: S316 Booking #504 (its MIG-4 migration merged after the code PR's CI, which then missed the file)
and root #1368 (its CI ran before the schema-reference bot PR merged). The gate of ship_merge.merge_one (and so of
every PR of a ship_wave run) calls refresh_stale() on its first read of the PR, before it refuses a red check:

  1. the PR's last CI = the creation time of the oldest of the latest pull_request runs (one per workflow) on its
     head; a re-run keeps its run's creation time and merge. No run yet: nothing to do (the coming run takes the
     current base).
  2. stale = commits on origin/<default> the head does not contain (GitHub compare API), committed at or after that
     time, that change a dependency path (DEPENDENCY_RE): a migration file (migrations/*.sql at any depth, as
     ship_wave.MIGRATION_RE), the schema reference docs/architecture/db-schema-reference.md or the ERD pages
     docs/architecture/erd/.
  3. stale: ship_wave.update_stacked_branch merges origin/<default> into the branch (no rebase, no force, the repo's
     pre-push hook, the CIS --integration stamp) and pushes; merge_one then gates the new head. A conflict stops that
     PR (exit 4). With --check-only nothing is pushed: a WARN line names the stale commits.

Reads only through `gh` (no local clone unless a merge is needed). Python stdlib only.
Test: python -m unittest discover -s tools/github -p 'test_ship_fresh.py'
"""

from __future__ import annotations

import re
import threading
from datetime import datetime

from ship_common import Runner, ShipError, default_branch, gh_json, log, pr_view, runs_on_commit, slug

DEPENDENCY_RE = re.compile(r"(^|/)migrations/[^/]+\.sql$|^docs/architecture/db-schema-reference\.md$"
                           r"|^docs/architecture/erd/")
PR_EVENTS = ("pull_request", "pull_request_target")
# The checks a MIG-4 code PR fails while its migration is not on the base its CI merged with (GRD-28): the app's
# Migration preflight job and its integration jobs (shards included). Matched on the rollup's "<workflow> / <job>" name.
MIG4_RED_RE = re.compile(r"(?i)migration|integration")
# Commits read one by one for their files; a longer list of candidates falls back to the compare's whole file list.
MAX_COMMIT_READS = 30

_locks_guard = threading.Lock()
_repo_locks: dict[str, threading.Lock] = {}


def repo_lock(repo: str) -> threading.Lock:
    """One lock per repo for every branch merge in its shared local clone (ship_wave restack and this refresh)."""
    with _locks_guard:
        return _repo_locks.setdefault(repo, threading.Lock())


def _epoch(stamp: str) -> float | None:
    try:
        return datetime.fromisoformat(str(stamp).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def last_ci_epoch(runs: list[dict]) -> float | None:
    """The creation time of the oldest latest pull_request run per workflow (None when there is no such run)."""
    latest: dict[str, dict] = {}
    for r in runs or []:
        if (r.get("event") or "") not in PR_EVENTS:
            continue
        key = r.get("workflowName") or r.get("name") or ""
        order = (r.get("createdAt") or "", int(r.get("databaseId") or 0))
        if key not in latest or order >= (latest[key].get("createdAt") or "", int(latest[key].get("databaseId") or 0)):
            latest[key] = r
    stamps = [e for e in (_epoch(r.get("createdAt") or "") for r in latest.values()) if e is not None]
    return min(stamps) if stamps else None


def stale_dependencies(runner: Runner, repo: str, head: str, since: float) -> list[str]:
    """'<sha8> <path>' for each dependency path changed on the default branch, after `since`, by a commit the head
    does not contain."""
    base = default_branch(repo)
    data = gh_json(runner, ["gh", "api", f"repos/{slug(repo)}/compare/{head}...{base}", "--jq",
                            "{commits: [.commits[] | {sha: .sha, date: .commit.committer.date}], "
                            "files: [.files[]?.filename]}"])
    if not isinstance(data, dict):
        return []
    late = [c for c in data.get("commits") or [] if (_epoch(c.get("date") or "") or 0) >= since]
    if not late:
        return []
    if len(late) > MAX_COMMIT_READS:
        files = [f for f in data.get("files") or [] if DEPENDENCY_RE.search(f)]
        return [f"{len(late)} commits {f}" for f in files]
    out = []
    for c in late:
        sha = str(c.get("sha") or "")
        files = gh_json(runner, ["gh", "api", f"repos/{slug(repo)}/commits/{sha}", "--jq", "[.files[]?.filename]"])
        out += [f"{sha[:8]} {f}" for f in (files if isinstance(files, list) else []) if DEPENDENCY_RE.search(str(f))]
    return out


def _merge_base_in(runner: Runner, repo: str, n: int) -> str | None:
    import ship_wave  # lazy: ship_wave imports ship_merge, which imports this module

    # refresh_stale already logged why (the late dependency commits); update_stacked_branch takes no reason of its own
    return ship_wave.update_stacked_branch(runner, repo, n)


def stale_since_ci(runner: Runner, repo: str, pr: dict) -> list[str]:
    """The dependency changes (stale_dependencies) an OPEN PR's last CI did not see; [] when it saw them all or has
    no CI yet. Raises ShipError when the compare cannot be read."""
    if pr.get("state") != "OPEN":
        return []
    head = str(pr.get("headRefOid") or "")
    since = last_ci_epoch(runs_on_commit(runner, repo, head)) if head else None
    if since is None:
        return []
    return stale_dependencies(runner, repo, head, since)


def mig4_red_only(red: list[str]) -> bool:
    """True when every red check is one a MIG-4 code PR turns red while its migration is not on its CI base yet
    (migration preflight, integration tests): GRD-28, S317 Booking #510."""
    return bool(red) and all(MIG4_RED_RE.search(str(name)) for name in red)


def refresh_stale(runner: Runner, repo: str, n: int, *, pr: dict | None = None, check_only: bool = False,
                  merge=None) -> str | None:
    """Merge origin/<default> into the PR's branch when a dependency merged after its last CI. Return the pushed head
    (the caller gates it), or None when the CI already saw every dependency (or with check_only)."""
    tag = f"{repo}#{n}"
    pr = pr if pr is not None else pr_view(runner, repo, n)
    try:
        stale = stale_since_ci(runner, repo, pr)
    except ShipError as e:
        log(f"WARN {tag}: dependency freshness not read ({e}): gating as is")
        return None
    if not stale:
        return None
    shown = ", ".join(stale[:6]) + (f" (+{len(stale) - 6})" if len(stale) > 6 else "")
    base = default_branch(repo)
    if check_only:
        log(f"WARN {tag}: {len(stale)} dependency change(s) merged on {base} after its last CI: {shown}; a real run "
            f"merges origin/{base} into the branch before the gate")
        return None
    log(f"{tag}: {len(stale)} dependency change(s) merged on {base} after its last CI: {shown}; merging "
        f"origin/{base} into the branch before the gate (GRD-25)")
    with repo_lock(repo):
        return (merge or _merge_base_in)(runner, repo, n)
