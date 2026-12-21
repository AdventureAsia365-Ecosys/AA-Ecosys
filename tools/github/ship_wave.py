#!/usr/bin/env python3
"""Ship a whole wave of PRs: independent PRs in parallel, only declared chains in order (AA-1024 G1, skill aa-ship).

    tools/github/ship_wave.py cis#1350 cis#1352 booking#201 root#601 --wait-deploy
    tools/github/ship_wave.py 'cis#1349>apply:cis/383,cis/384' 'cis#1351@after=cis/384' cis#1350 --wait-deploy
    tools/github/ship_wave.py --dry-run 'crm#240>apply:crm/41' 'crm#241@after=crm/41' tp#230
    tools/github/ship_wave.py root#832 'crm#325@after=root#832'

Targets ('<Repo>#<pr>', repo aliases as ship_merge.py):
  <Repo>#<pr>                              independent: gated and merged at once, one worker per PR
  <Repo>#<pr>>apply:<owner>/<NNN>[,...]    a migration-only PR: merge, then its migrations go onto Dev through
                                           ship_copy_apply.py (Infra copy PR -> merge -> apply -> readiness)
  <Repo>#<pr>@after=<owner>/<NNN>[,...]    held until those migrations are applied (MIG-4 code PR)
  <Repo>#<pr>@after=<Repo>#<pr>[,...]      held until that PR has merged (S282: a Partner PR whose "Vendored CIS
                                           copies" check reads root master waits for the root PR, e.g.
                                           'crm#325@after=root#832'); then the failed runs of its head are re-run
                                           once and it is gated. A PR named there but not in the wave must already
                                           be merged (else exit 2). Migrations and PRs mix: '@after=cis/384,root#832'.
  <Repo>#<pr>@allow-deletes[=<path>,...]   S309 T9: this PR may delete files (bare: any; with a list: only the files
                                           its entries match, `**` crossing folders), e.g. 'cis#1867@allow-deletes' or
                                           'root#1206@allow-deletes=skill/kiro-delegate/**'. Mixes with the forms
                                           above. --allow-deletes still allows them in every PR of the wave.

After the wave (S309 T2): for each PR it merged, the lane worktree that has the PR's head branch checked out
(.tmp-session/wt/<session>-<key>-*) is removed with `git worktree remove` when it is clean, its HEAD is the merged head
and no UAT take waits for its upload (rules: lane_worktrees.py); every removal or kept worktree is printed.
--keep-worktrees skips it; tools/github/wt_clean.py sweeps the merged worktrees of earlier waves.

Preflight (AA-1287, S310 first-pass ship 4/9): before anything is gated, the wave is refused (exit 4, nothing merged)
when the acc2 session ends within --min-session-minutes (default 60; the session end is read as ship_common.sts_expiry
reads it, no key printed), when MemAvailable is under --min-mem-gib (default 4), or when a PR the wave gates at once
already has a red check (a held '@after=' PR is read at its own gate; GRD-28, S317 Booking #510: a PR whose only red
checks are migration preflight / integration ones, with a dependency merged after its last CI, is let through, as its
gate merges the base in and re-runs CI, GRD-25). --override-preflight REASON starts it anyway:
each problem and the reason are printed in the wave report and appended to .tmp-session/ship-overrides.jsonl. The
SUMMARY ends with the first-pass ship rate: PRs merged by this run on their first queue attempt (no merge-main push,
no re-run of red checks) over the PRs it had to ship (PRs merged before the run are not counted). --check-only and
--dry-run run no preflight. The merge-main push of a held PR (AA-1084 below) runs the repo's pre-push in its fast mode
and waits as long as that repo's full pre-push may take (ship_open_prs.PUSH_CEILING, GRD-19).

One run per PR at a time (S285: two ship_wave runs on Partner #357 broke its merge push): the run takes a lock file per
PR under .tmp-session/ship-locks/ (flock, released when the process ends, even killed) and refuses (exit 4) when
another run holds one, naming its pid, start time and command. --dry-run and --check-only take no lock.

A held code PR whose branch was stacked on the migration branch still carries the migration commit after the migration
PR squash-merged; main has the same file under another commit and the code PR's Migration preflight goes red (S277:
CIS #1436 and #1439, Booking #217, Partner #268 and #271, each one more CI round plus a hand merge of main). So once
its migrations are applied and before it is gated, the tool checks the head: when it changes a migrations/*.sql file
that the default branch already has, it merges origin/<default> into the branch (no rebase, no force) in the clean lane
worktree of that branch or a temporary worktree under .tmp-session/wt/, runs `scripts/pre-push.sh --integration` when
the repo has that mode (the stamp key changes with the diff), pushes through as-app.sh with the repo's pre-push hook,
and gates the new head. A merge conflict stops that PR (never resolved automatically). AA-1084.
Restack (AA-1425 slice I, S314): when the held PR's branch is stacked on a PR of the same repo that it waits for
('>apply:' PR or '@after=<Repo>#<pr>') and GitHub squash-merged that PR as S, a plain merge of origin/<default> replays
S's change against the branch's own copy of it and conflicts wherever a later commit touched the same lines. The tool
then merges S^, then S with `-s ours` (the change is already in the branch: the dependency's last head is an ancestor of
the branch), then origin/<default>, and pushes the result as above. A '@after=' PR of the same repo gets this step too.

Why (lessons S257, S271): a hand-written script that waits for one PR (and its deploy) before it queues the next ran a
7-PR wave in ~4 h instead of ~1 h. Here every PR that does not wait for a migration is gated and merged at the same
time (ship_merge.merge_one: EVERY check green, settle re-read, DIRTY / draft / base / deletion refusals; merge queue for
CIS, Booking, Partner; squash with --match-head-commit for the others, one PR at a time per non-queue repo). The
migrations of one owner are applied in number order, one after the other, as one batch (Migration Sync / Apply keep
owner order); a held PR starts the moment its migrations are registered. A failure stops only what depends on it.
--wait-deploy waits ONCE per deployed service at the end, until its health endpoint reports a commit that contains
every merge of the wave that touched it; never once per PR. Which services a merge deploys comes from its diff and the
deploy workflows' push paths (ship_deploy.SERVICES, AA-1048): CIS api+worker / admin, Booking api / admin, CRM api /
web. A PR that touches none (docs, tests) expects no deploy and says so (S281: Partner web-only #323 timed out on the
CRM API health while the web /healthz already served it). A new commit on the health endpoint is not yet a good deploy
(S300: AA-Partner deploy-web-dev.yml put a63575c0 on ECS, then its Studio UI smoke failed and the run rolled the web
back; the wave had already printed "live" and exited 0): once the health commit contains the merges, the tool also
waits (same --deploy-timeout) for the service's deploy workflow run on the default branch for that commit (or the
newest wave merge) to finish. Success: the health endpoint is read again and must still serve the merges. A failed or
cancelled run, or a health commit gone back, is exit 6 naming the run URL (the service may have rolled back). No such
run (a deploy that is not a GitHub workflow) keeps the health-only check with a WARN.

ECS exec guard (AA-1048, in ship_merge.merge_one): a CIS PR that deploys api/worker is refused while a
tools/ecs/ecsx.sh script runs there (fresh heartbeat on the scripts bucket), naming the run id; --allow-running-exec
is the tech lead's override (logged). The other PRs of the wave go on.

Busy job tables (S281): Migration Apply / DB Migrate refuse a contract apply while any owner job table has a queued or
running job or a rerun wave is open (DM-11.4); a tour trash / restore / Master activation queues a platform recompute
of 16-52 min. This tool cannot read the job tables (no AWS here), so it reads the refusal instead: an apply whose run
says so (ship_copy_apply exit 7) prints "<owner>/<NNN>: apply held: job tables busy (<table: kinds>)", holds that
migration, the owner's higher ones and the code PRs waiting on them (nothing ran), and the wave ends with exit 7 and a
RESUME line: run the same command again once idle. --wait-idle N re-dispatches a held apply up to N times, 5 minutes
apart, before giving up. Apply migrations before a tour lifecycle drill, not after.

Migration numbers at ship (AA-1425 F): lanes no longer own a number (they write NNN or a NEXT_<owner> placeholder).
Before anything is gated, every PR of the wave that adds a migration file is checked with mig_number.py's plan: its
files must be the owner's main max + 1, + 2, ... (the app's Migration preflight rule at merge time) counting the
Infra copies and the files of the wave's earlier PRs of the same owner; another open PR outside the wave that adds
the same number is a note (whichever ships first keeps it). A placeholder, a number taken on main or a number that is
not the next one refuses the wave (exit 4, nothing merged) naming the exact fix: `mig_number.py <worktree> --apply`,
the push, and the new '>apply:' key (plus `--map OLD:NEW` for the code PR that waits on it). --renumber does it here:
in the PR's clean lane worktree (or a temporary one) one renumber commit, pushed as the App with the repo's pre-push
hook, then the wave's '>apply:' and '@after=' keys move with it and each waiting code PR gets its `--map` commit too.
A declared '>apply:' key that is not the file the PR adds is a usage error (exit 2).

Job tables right before a backend merge (S313: two photo_sync jobs died when a CIS deploy replaced the worker; the CI
deploy gate blocks only deploy-blocking kinds): once a PR that deploys a service with a job table (CIS api/worker:
shared.job and open rerun waves, Booking api: booking.job, CRM api: crm.job) is green, the tool reads that table
the way the session snapshot does (tools/session/job_tables.py through ECS exec, counts of kind and status only;
probe output under .tmp-session/ship-wave-jobs/), right before the merge, then gates and merges at once. A running
job or an open wave waits (--job-wait N re-reads, 5 min apart, default 3), then holds the PR (exit 7, resumable);
an unreadable table refuses it (exit 4). --override-jobs REASON merges anyway (logged like the other overrides). An
ECS exec run this session started after the wave began (.tmp-session/ecsx/<run id>.out, the run id carries its start
time) is a WARN before each backend merge and in the SUMMARY; the preflight warns about runs started in the last hour.
Rule (skill aa-ship): no long job (photo sync, Sync now, a backfill) on an app while that app ships.

Stale dependency (GRD-25, S316 Booking #504 and root #1368): every PR of the wave, held or not, goes through
ship_merge's gate, which first asks ship_fresh.refresh_stale whether a migration file, the schema reference or the ERD
pages merged on the default branch after the PR's last CI. When one did, the default branch is merged into the branch
(update_stacked_branch, same lock per repo as the restack) and the new head is gated; the SUMMARY counts that PR as a
second pass ("merge of main pushed before its gate").

AWS credentials (AA-1425 slice I, S314): a PR or an apply that fails because the AWS credentials failed (the acc2
sign-in ended, as-app.sh could not read the App key: ship_common.credential_failure) no longer ends the wave. The tool
prints a WAIT line with the tech lead's renew command, checks the CLI credentials every --cred-wait-interval seconds
for up to --cred-wait minutes (default 30; 0 = fail at once), and retries that PR or apply once when they work again.
One waiter at a time; the SUMMARY lists every credential wait.

Exit: 0 all merged (and applied / deployed) | 2 usage, or a hold on a migration nothing in the wave applies and Dev
has not registered | 3 a red check | 4 refused (preflight and migration numbers included), merge failed, apply failed,
or skipped because a dependency failed |
5 timed out (checks, queue or deploy) | 6 a deploy run of the wave failed or was cancelled, or the service went back
to an older commit after it (--wait-deploy) | 7 held only: an apply was refused because job tables are busy, or a
backend PR waited for a busy job table (resumable; a real failure 1-6 anywhere in the wave wins over 7). Orchestrator only:
.claude/hooks/subagent-guardrails.sh refuses any subagent command naming this tool (the merges run inside it). Holds
no secrets.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import gitleaks_resolve
import lane_worktrees
import mig_number
import ship_copy_apply
import ship_common
import ship_deploy
import ship_fresh
import ship_merge
from ship_common import (
    AS_APP,
    GREEN_RUN_CONCLUSIONS,
    QUEUE_REPOS,
    ROOT,
    Result,
    Runner,
    ShipError,
    default_branch,
    gh_json,
    local_checkout,
    log,
    parse_target,
    pr_view,
    runs_on_commit,
    aws_profile,
    classify_checks,
    fmt_list,
    credential_failure,
    is_sso_profile,
    renew_hint,
    slug,
    sts_expiry,
    warn_mfa,
)
from ship_open_prs import FAST_PREPUSH, SAFE_HOOKS, push_failure_reason, push_timeout

# Deployed services, their deploy paths and health endpoints: ship_deploy.SERVICES (AA-1048).

Key = tuple[str, str]  # (owner, NNN)

# S281: an apply refused because a job table is busy or a rerun wave is open (DM-11.4; a tour trash / restore queues a
# platform recompute of 16-52 min) exits ship_copy_apply.EXIT_HELD: nothing ran, the wave can be run again once idle.
EXIT_HELD = ship_copy_apply.EXIT_HELD
IDLE_INTERVAL = 300.0  # --wait-idle: seconds between re-dispatches of a held apply (CLI flag, orchestrator tooling)


def held_text(detail: str) -> str:
    """Why an apply is held: busy job tables, or an expand file still waiting behind lower files (AA-1425)."""
    if detail.startswith("waiting "):
        return f"apply held: {detail}"
    return f"apply held: job tables busy ({detail or 'busy'})"


def final_exit(codes: list[int]) -> int:
    """A real failure (1-6) wins over a hold (EXIT_HELD), which wins over success: a hold must never hide a failure,
    and a held wave must not look failed."""
    real = [c for c in codes if c not in (0, EXIT_HELD)]
    if real:
        return max(real)
    return EXIT_HELD if EXIT_HELD in codes else 0


@dataclass
class Item:
    repo: str
    n: int
    applies: list[Key] = field(default_factory=list)
    after: list[Key] = field(default_factory=list)
    after_prs: list[tuple[str, int]] = field(default_factory=list)  # '@after=root#832': held until that PR merged
    allow_deletes: bool | tuple[str, ...] = False  # '@allow-deletes[=<list>]' (S309 T9)

    @property
    def tag(self) -> str:
        return f"{self.repo}#{self.n}"

    @property
    def held(self) -> bool:
        return bool(self.after or self.after_prs)


def pr_tag(dep: tuple[str, int]) -> str:
    return f"{dep[0]}#{dep[1]}"


def parse_key(text: str) -> Key:
    owner, _, num = text.strip().partition("/")
    if not num:
        raise ShipError(f"cannot read migration '{text}': use <owner>/<NNN> (cis/383, crm/041, booking/038)", 2)
    num = num.strip()
    if num.isdigit():
        num = num.zfill(3)  # crm/41 -> 041 (file names carry three digits)
    o, nnn, _ = ship_copy_apply.parse_target(owner, num)
    return o, nnn


TOKEN = r"(>apply:|@after=|@allow-deletes=|@allow-deletes)"


def parse_item(text: str) -> Item:
    m = re.fullmatch(rf"\s*(.+?)((?:\s*{TOKEN}[^>@]*)*)\s*", text)
    if not m:
        raise ShipError(f"cannot read target '{text}'", 2)
    repo, n = parse_target(m.group(1))
    item = Item(repo, n)
    for kind, keys in re.findall(rf"{TOKEN}([^>@]*)", m.group(2)):
        if kind.startswith("@allow-deletes"):
            if item.allow_deletes is not False:
                raise ShipError(f"'{text}': @allow-deletes given twice", 2)
            if kind == "@allow-deletes" and keys.strip():
                raise ShipError(f"cannot read target '{text}': write @allow-deletes=<path>,... (or bare "
                                f"@allow-deletes)", 2)
            _, item.allow_deletes = ship_merge.split_allow_deletes(kind + keys)
            continue
        if not keys.strip():
            raise ShipError(f"cannot read target '{text}': {kind} needs a value", 2)
        for k in (x.strip() for x in keys.split(",") if x.strip()):
            if kind == "@after=" and "#" in k:
                item.after_prs.append(parse_target(k))  # a PR of the wave (or already merged), not a migration
            else:
                (item.applies if kind == ">apply:" else item.after).append(parse_key(k))
    return item


def depends_on(items: list[Item]) -> dict[str, set[str]]:
    """Tags of the wave each item waits for: the PRs it names with @after=<Repo>#<pr> and the PRs that apply the
    migrations it waits for."""
    by_key = {k: it.tag for it in items for k in it.applies}
    tags = {it.tag for it in items}
    return {it.tag: ({pr_tag(d) for d in it.after_prs if pr_tag(d) in tags}
                     | {by_key[k] for k in it.after if k in by_key})
            for it in items}


def parse_items(args: list[str]) -> list[Item]:
    items = [parse_item(a) for a in args]
    seen: dict[tuple[str, int], str] = {}
    produced: dict[Key, str] = {}
    for it in items:
        if (it.repo, it.n) in seen:
            raise ShipError(f"{it.tag} is listed twice", 2)
        seen[(it.repo, it.n)] = it.tag
        for k in it.applies:
            if k in produced:
                raise ShipError(f"{k[0]}/{k[1]} is applied by both {produced[k]} and {it.tag}", 2)
            produced[k] = it.tag
        if set(it.applies) & set(it.after):
            raise ShipError(f"{it.tag} cannot apply and wait for the same migration", 2)
        if (it.repo, it.n) in it.after_prs:
            raise ShipError(f"{it.tag} cannot wait for itself", 2)
    # A cycle (a@after=b, b@after=a, or through a migration a PR applies) would hold every worker for ever.
    deps = depends_on(items)
    state: dict[str, int] = {}

    def visit(tag: str, path: list[str]) -> None:
        if state.get(tag) == 2:
            return
        if state.get(tag) == 1:
            raise ShipError(f"the wave waits in a circle: {' -> '.join(path[path.index(tag):] + [tag])}", 2)
        state[tag] = 1
        for d in sorted(deps.get(tag, ())):
            visit(d, path + [tag])
        state[tag] = 2

    for it in items:
        visit(it.tag, [])
    return items


def plan_lines(items: list[Item]) -> list[str]:
    now = [it.tag for it in items if not it.held]
    lines = [f"at once ({len(now)}, in parallel): {', '.join(now) or '-'}"]
    by_owner: dict[str, list[tuple[str, str]]] = {}
    for it in items:
        for o, nnn in it.applies:
            by_owner.setdefault(o, []).append((nnn, it.tag))
    for o, keys in sorted(by_owner.items()):
        chain = " -> ".join(f"{o}/{nnn} (after {tag} merges)" for nnn, tag in sorted(keys, key=lambda x: int(x[0])))
        lines.append(f"apply {o} in order: {chain}")
    for it in items:
        if it.after:
            lines.append(f"hold {it.tag} until applied: {', '.join(f'{o}/{n}' for o, n in it.after)}")
        if it.after_prs:
            lines.append(f"hold {it.tag} until merged: {', '.join(pr_tag(d) for d in it.after_prs)} (then re-run "
                         f"its failed checks once and gate it)")
    for it in items:
        if it.allow_deletes is True:
            lines.append(f"deletions allowed in {it.tag}: any")
        elif it.allow_deletes:
            lines.append(f"deletions allowed in {it.tag}: only {', '.join(it.allow_deletes)}")
    if by_owner:
        lines.append("note: a contract apply needs every job table idle (DM-11.4; a tour trash / restore queues a "
                     "16-52 min recompute): a refusal shows as 'apply held: job tables busy' (exit 7, resumable); "
                     "--wait-idle N re-dispatches")
    return lines


# AA-1425 slice I: the bounded wait for the AWS credentials after a credential failure (CLI flags --cred-wait and
# --cred-wait-interval; the root ship tools have no admin settings, like --wait-idle and --job-wait).
CRED_WAIT_MINUTES = 30
CRED_POLL_INTERVAL = 60.0

# --- AA-1084: a held code PR stacked on its migration branch ---------------------------------------------------------

# A migration file of an app repo: CIS / Partner api/migrations/NNN_x.sql, Booking / TripPlanner migrations/NNN_x.sql
# (not migrations/tests/...).
MIGRATION_RE = re.compile(r"(^|/)migrations/[^/]+\.sql$")
# Temporary worktrees for the merge (gitignored; the CIS pre-push finds the workspace gitleaks from here).
TMP_WT = ROOT / ".tmp-session" / "wt"
INTEGRATION_TIMEOUT = 1800  # scripts/pre-push.sh --integration: a throwaway Postgres and the touched test files


def _git(runner: Runner, wt, *args: str, timeout: float = 120) -> Result:
    return runner.run(["git", "-C", str(wt), *args], timeout=timeout)


def carried_migrations(runner: Runner, co, base_ref: str, head: str) -> list[str]:
    """Migration files the branch changes (merge-base..head) that `base_ref` already has: after a squash merge of the
    migration PR, a branch stacked on it still adds the same file under its own commit."""
    r = _git(runner, co, "-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", "--diff-filter=AM",
             f"{base_ref}...{head}")
    if not r.ok:
        raise ShipError(f"cannot diff {head[:8]} against {base_ref}: {r.last_line()}", 4)
    files = [f.strip() for f in r.out.splitlines() if MIGRATION_RE.search(f.strip())]
    return [f for f in files if _git(runner, co, "cat-file", "-e", f"{base_ref}:{f}").ok]


def _busy(runner: Runner, wt: str) -> bool:
    """A merge or rebase in progress in that worktree."""
    for name in ("MERGE_HEAD", "rebase-merge", "rebase-apply"):
        p = _git(runner, wt, "rev-parse", "--git-path", name).out.strip()
        if p and not os.path.isabs(p):
            p = os.path.join(wt, p)
        if p and os.path.exists(p):
            return True
    return False


def lane_worktree(runner: Runner, co, branch: str, head: str) -> str | None:
    """The lane worktree that has `branch` checked out at exactly the PR head, with no modified tracked file and no
    merge or rebase in progress; None otherwise (the caller then uses a temporary worktree). Never the main checkout."""
    r = _git(runner, co, "worktree", "list", "--porcelain")
    if not r.ok:
        return None
    for block in r.out.replace("\r", "").split("\n\n"):
        fields = dict(line.split(" ", 1) for line in block.splitlines() if " " in line)
        path = fields.get("worktree", "")
        if fields.get("branch") != f"refs/heads/{branch}" or not path or not os.path.isdir(path):
            continue
        if os.path.realpath(path) == os.path.realpath(str(co)):
            return None
        if fields.get("HEAD") != head:
            log(f"  lane worktree {path} is at {fields.get('HEAD', '?')[:8]}, not the PR head {head[:8]}: not reused")
            return None
        st = _git(runner, path, "status", "--porcelain", "--untracked-files=no")
        if not st.ok or st.out.strip() or _busy(runner, path):
            log(f"  lane worktree {path} is not clean: not reused")
            return None
        return path
    return None


def stamp_integration(runner: Runner, tag: str, wt: str) -> None:
    """The CIS pre-push hook refuses a push whose touched integration tests have no stamp for this code. The stamp key
    names the changed files, and the merge drops the migration from the diff, so the lane's stamp no longer matches:
    run the mode once on the merged code (it is a no-op when no integration test is touched)."""
    try:
        with open(os.path.join(wt, "scripts", "pre-push.sh"), encoding="utf-8") as fh:
            has_mode = "--integration)" in fh.read()
    except OSError:
        return
    if not has_mode:
        return
    if os.environ.get("AA_PREPUSH_SKIP_INTEGRATION") == "1":
        log(f"{tag}: AA_PREPUSH_SKIP_INTEGRATION=1: no integration run on the merged code (CI's shards are the only run)")
        return
    log(f"{tag}: scripts/pre-push.sh --integration on the merged code (throwaway Postgres)")
    r = runner.run(["bash", "-c", 'cd -- "$1" && exec bash scripts/pre-push.sh --integration', "ship-wave", wt],
                   timeout=INTEGRATION_TIMEOUT)
    if not r.ok:
        raise ShipError(f"{tag}: scripts/pre-push.sh --integration failed on the merged code (exit {r.rc}: "
                        f"{r.last_line()}); the merge is kept in {wt}: fix it there, push, then ship it again", 4)
    log(f"{tag}: integration: {r.last_line() or 'passed'}")


def squashed_parents(runner: Runner, co, repo: str, head: str, stacked_on) -> list[tuple[int, str]]:
    """AA-1425 slice I: the PRs of `stacked_on` (same repo) this head is stacked on and that GitHub squash-merged:
    (pr, squash commit), oldest squash first. Stacked = the dependency's own last head is an ancestor of this head (so
    the branch holds every change the squash commit holds); a squash commit the head already contains is left out."""
    out = []
    for m in stacked_on:
        try:
            dep = pr_view(runner, repo, m)
        except ShipError as e:
            log(f"WARN {repo}#{m}: not read for the restack ({e}): plain merge of the default branch")
            continue
        sq = str((dep.get("mergeCommit") or {}).get("oid") or "")
        dep_head = str(dep.get("headRefOid") or "")
        if dep.get("state") != "MERGED" or not sq or not dep_head:
            continue
        if not _git(runner, co, "merge-base", "--is-ancestor", dep_head, head).ok:
            log(f"  {repo}#{m}: its head {dep_head[:8]} is not in this branch: not a restack base")
            continue
        if _git(runner, co, "merge-base", "--is-ancestor", sq, head).ok:
            continue
        if not _git(runner, co, "cat-file", "-e", f"{sq}^{{commit}}").ok:
            log(f"WARN {repo}#{m}: squash commit {sq[:8]} not in the local clone: plain merge of the default branch")
            continue
        out.append((m, sq))
    # oldest squash first: a squash that is an ancestor of another goes before it
    return sorted(out, key=lambda x: sum(1 for _m, y in out if y != x[1]
                                         and _git(runner, co, "merge-base", "--is-ancestor", y, x[1]).ok))


def restack_steps(base_ref: str, squashed: list[tuple[int, str]]) -> list[tuple[str, list[str]]]:
    """The merges of a restack, in order: for each squashed PR S, `merge S^` (the default branch up to just before
    S), then `merge -s ours S` (S's change is already in the branch under its own commits: record the squash commit as
    merged without touching the tree); last `merge origin/<default>` (what came after). A plain merge of the default
    branch would replay S's change against the branch's copy of it and conflict wherever a later commit touched
    the same lines (S314)."""
    steps = []
    for m, sq in squashed:
        steps.append((f"merge {sq[:8]}^ (default branch before #{m})", ["merge", "--no-edit", "-m",
                                                                       f"Merge {sq[:8]}^ (before #{m})", f"{sq}^"]))
        steps.append((f"merge -s ours {sq[:8]} (#{m} squash, already in the branch)",
                      ["merge", "--no-edit", "-s", "ours", "-m", f"Merge {sq[:8]} (#{m} squash) with -s ours", sq]))
    steps.append((f"merge {base_ref}", ["merge", "--no-edit", "-m", f"Merge {base_ref}", base_ref]))
    return steps


def update_stacked_branch(runner: Runner, repo: str, n: int, stacked_on=(), stack_only: bool = False) -> str | None:
    """Before gating a held code PR: when its head still carries a migration file the default branch already has, or
    when it is behind origin/<default> (built before the migration merged), merge origin/<default> into the branch
    (no force) and push it. When the branch is stacked on a PR of `stacked_on` that GitHub squash-merged, the merge
    is a restack (restack_steps: merge S^, merge -s ours S, merge origin/<default>); with `stack_only` (a PR held
    only by '@after=' PRs, no migration) nothing but a restack is done. Return the pushed head, or None
    when nothing changed. A conflict, a failed integration run or a refused push raises ShipError (exit 4)."""
    tag = f"{repo}#{n}"
    pr = pr_view(runner, repo, n)
    if pr.get("state") != "OPEN":
        return None
    br, head = str(pr.get("headRefName") or ""), str(pr.get("headRefOid") or "")
    co = local_checkout(repo)
    if not br or not head or not (Path(co) / ".git").exists():
        log(f"WARN {tag}: no local clone at {co} (or no head): stacked-branch check skipped")
        return None
    base = default_branch(repo)
    base_ref = f"origin/{base}"
    f = _git(runner, co, "fetch", "-q", "origin", f"+refs/heads/{base}:refs/remotes/origin/{base}",
             f"+refs/heads/{br}:refs/remotes/origin/{br}", timeout=300)
    if not f.ok:
        log(f"WARN {tag}: git fetch failed ({f.last_line()}): stacked-branch check skipped")
        return None
    carried = carried_migrations(runner, co, base_ref, head)
    squashed = squashed_parents(runner, co, repo, head, stacked_on) if stacked_on else []
    if squashed:
        log(f"{tag}: head {head[:8]} is stacked on {', '.join(f'#{m} (squashed as {sq[:8]})' for m, sq in squashed)}:"
            f" restacking onto {base_ref} (merge S^, merge -s ours S, merge {base_ref}), no force")
    elif stack_only:
        log(f"{tag}: not stacked on a squash-merged PR of {', '.join(f'#{m}' for m in stacked_on)}: gating as is")
        return None
    elif carried:
        log(f"{tag}: head {head[:8]} still carries {', '.join(carried)}, already on {base} (branch stacked on the "
            f"migration branch): merging {base_ref} into {br}, no force")
    elif _git(runner, co, "merge-base", "--is-ancestor", base_ref, head).ok:
        log(f"{tag}: head {head[:8]} already contains {base_ref}: gating as is")
        return None
    else:
        # S277 (Booking #224, #229): a code branch built from the default branch BEFORE the migration merged runs its
        # PR checks without the migration file (Migration preflight and integration go red): bring the base in too.
        log(f"{tag}: head {head[:8]} is behind {base_ref} (the applied migration is not in it): merging {base_ref} "
            f"into {br}, no force")
    wt = lane_worktree(runner, co, br, head)
    temp = wt is None
    if wt is None:
        TMP_WT.mkdir(parents=True, exist_ok=True)
        wt = str(TMP_WT / f"ship-wave-{repo}-{n}-{os.getpid()}")
        r = _git(runner, co, "worktree", "add", "-q", "--detach", wt, head, timeout=600)
        if not r.ok:
            raise ShipError(f"{tag}: cannot add a worktree at {wt}: {r.last_line()}", 4)
        log(f"{tag}: temporary worktree {wt} at {head[:8]}")
    else:
        log(f"{tag}: reusing the clean lane worktree {wt}")
    # What the finally block does: "undo" (temporary worktree removed, lane worktree reset to the PR head), "keep"
    # (a failure after the merge: left in place for the tech lead to fix and push) or "done" (pushed).
    outcome = "undo"
    try:
        steps = (restack_steps(base_ref, squashed) if squashed
                 else [(f"merge {base_ref}", ["merge", "--no-edit", "-m", f"Merge {base_ref} into {br}", base_ref])])
        for what, args in steps:
            m = _git(runner, wt, *args, timeout=300)
            if not m.ok:
                u = _git(runner, wt, "diff", "--name-only", "--diff-filter=U")
                files = ", ".join(x.strip() for x in u.out.splitlines() if x.strip())
                _git(runner, wt, "merge", "--abort")
                step = f" (restack step: {what})" if squashed else ""
                raise ShipError(f"{tag}: merging {base_ref} into {br} conflicts{' in ' + files if files else ''}"
                                f"{step} ({m.last_line()}): not resolved automatically; resolve it in a worktree of "
                                f"{br} (git merge {base_ref}), push, then ship it again", 4)
            if squashed:
                log(f"{tag}: restack: {what}")
        still = [x for x in carried if not _git(runner, wt, "diff", "--quiet", base_ref, "HEAD", "--", x).ok]
        if still:
            raise ShipError(f"{tag}: after the merge {', '.join(still)} still differs from {base}: the code PR changes "
                            f"an applied migration; take {base}'s version by hand", 4)
        new = _git(runner, wt, "rev-parse", "HEAD").out.strip()
        log(f"{tag}: merged {base_ref}: {head[:8]} -> {new[:8]}")
        outcome = "keep"
        stamp_integration(runner, tag, wt)
        # GRD-19 (S310 Booking #467: the merge push timed out at the flat 900 s while the hook ran the full unit suite):
        # the hook runs in its fast mode (diff against origin/<default> = the PR's own diff after the merge; an
        # inherited AA_PREPUSH=full is dropped) and the push waits as long as that repo's full pre-push may take.
        limit = push_timeout(repo)
        log(f"{tag}: pushing the merge (pre-push in fast mode, limit {limit // 60} min)")
        p = runner.run([AS_APP, "--repos", repo, "--", *FAST_PREPUSH, "git", "-c", f"core.hooksPath={SAFE_HOOKS}",
                        "-C", wt, "push", "-q", "origin", f"HEAD:refs/heads/{br}"], timeout=limit)
        if not p.ok:
            raise ShipError(f"{tag}: push of the merge failed (no force; the merge is kept in {wt}): "
                            f"{push_failure_reason(p)}", 4)
        outcome = "done"
        log(f"{tag}: pushed {new[:8]} to {br} (pre-push hook passed); gating the new head")
        return new
    finally:
        if temp and outcome != "keep":
            _git(runner, co, "worktree", "remove", "--force", wt, timeout=300)
        elif not temp and outcome == "undo":
            _git(runner, wt, "reset", "-q", "--keep", head)  # the lane worktree back as it was (it was clean)


# --- S282: a PR held until another PR merged ('@after=root#832') ------------------------------------------------------

RERUN_SETTLE = 30.0  # seconds after a re-run request, so the gate does not read the old red check before it restarts


def rerun_failed_checks(runner: Runner, repo: str, n: int) -> int:
    """Once the PRs it waits for have merged: re-run the failed jobs of the latest red run per (workflow, event) on the
    PR head (its "Vendored CIS copies" check read root master before the root PR merged). Return the number of runs
    re-run. A refused re-run is a warning; the gate then reports the red check as usual."""
    tag = f"{repo}#{n}"
    pr = pr_view(runner, repo, n)
    head = str(pr.get("headRefOid") or "")
    if pr.get("state") != "OPEN" or not head:
        return 0
    latest: dict[tuple[str, str], dict] = {}
    for r in runs_on_commit(runner, repo, head):
        key = (r.get("workflowName") or r.get("name") or "", r.get("event") or "")
        stamp = (r.get("createdAt") or "", int(r.get("databaseId") or 0))
        if key not in latest or stamp >= (latest[key].get("createdAt") or "", int(latest[key].get("databaseId") or 0)):
            latest[key] = r
    red = [r for r in latest.values() if (r.get("status") or "").lower() == "completed"
           and (r.get("conclusion") or "").lower() not in GREEN_RUN_CONCLUSIONS]
    if not red:
        log(f"{tag}: no red run on head {head[:8]}: gating as is")
        return 0
    done = 0
    for r in sorted(red, key=lambda x: str(x.get("workflowName") or x.get("name") or "")):
        rid, name = str(r.get("databaseId") or ""), r.get("workflowName") or r.get("name") or "?"
        res = runner.run([AS_APP, "--repos", repo, "--", "gh", "run", "rerun", rid, "--failed", "-R", slug(repo)],
                         timeout=120)
        if res.ok:
            done += 1
            log(f"{tag}: re-running the failed jobs of {name} (run {rid}) on head {head[:8]}")
        else:
            log(f"WARN {tag}: cannot re-run {name} (run {rid}): {res.last_line()}; re-run it by hand "
                f"(gh run rerun {rid} --failed -R {slug(repo)}) or the gate refuses the red check")
    if done:
        runner.sleep(RERUN_SETTLE)
    return done


def check_pr_holds(runner: Runner, items: list[Item]) -> None:
    """A hold on a PR the wave does not ship must already be merged."""
    tags = {it.tag for it in items}
    for it in items:
        for d in it.after_prs:
            if pr_tag(d) in tags:
                continue
            state = pr_view(runner, d[0], d[1]).get("state")
            if state != "MERGED":
                raise ShipError(f"{it.tag} waits for {pr_tag(d)}, which is {str(state or 'unknown').lower()} and not "
                                f"in this wave: add '{pr_tag(d)}' to the wave (or merge it first)", 2)


# --- S285: one run per PR at a time ---------------------------------------------------------------------------------

LOCK_DIR = ROOT / ".tmp-session" / "ship-locks"


def acquire_pr_locks(items: list[Item], argv: list[str]) -> list[int]:
    """An exclusive flock per PR under LOCK_DIR, held until release_pr_locks (or the process ends, even killed, so a
    crash leaves no stale lock). Refuse (exit 4) when another run holds one of them: two runs on Partner #357 (S285)
    pushed and merged against each other. Nothing is held after a refusal."""
    import fcntl

    LOCK_DIR.mkdir(parents=True, exist_ok=True)
    fds: list[int] = []
    busy: list[str] = []
    info = json.dumps({"pid": os.getpid(), "started": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                       "argv": argv})
    for it in items:
        path = LOCK_DIR / f"{it.repo}-{it.n}.lock"
        fd = os.open(str(path), os.O_RDWR | os.O_CREAT, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            try:
                holder = json.loads(os.pread(fd, 4096, 0).decode("utf-8", "replace") or "{}")
            except (OSError, ValueError):
                holder = {}
            os.close(fd)
            busy.append(f"{it.tag} (pid {holder.get('pid', '?')}, since {holder.get('started', '?')}: "
                        f"{' '.join(str(x) for x in holder.get('argv') or []) or '?'})")
            continue
        os.ftruncate(fd, 0)
        os.pwrite(fd, info.encode("utf-8"), 0)
        fds.append(fd)
    if busy:
        release_pr_locks(fds)
        raise ShipError(f"another ship_wave run holds {'; '.join(busy)}: one run per PR at a time (S285); wait for "
                        f"it to end (ps -p <pid>) or stop it, then run again", 4)
    return fds


def release_pr_locks(fds: list[int]) -> None:
    for fd in fds:
        try:
            os.close(fd)  # closing the descriptor drops its flock; the file stays (no unlink race)
        except OSError:
            pass


# --- AA-1287: wave preflight and the first-pass ship rate ------------------------------------------------------------

# S310 first-pass ship 4/9: waves started with an acc2 session about to end (as-app.sh then fails in the middle of a
# push or merge), with little free memory (a merge-main push runs the repo's pre-push next to the lanes' builds), or
# with a PR already red (it fails at its gate and needs a second wave). Orchestrator tooling has no admin settings
# store, so the limits are flags of this tool (like --wait-idle); --override-preflight REASON goes on, logged.
MIN_SESSION_MINUTES = 60
MIN_MEM_GIB = 4.0
MEMINFO = Path("/proc/meminfo")
OVERRIDE_FLAG = "--override-preflight"


@dataclass
class HostState:
    profile: str
    kind: str  # "SSO" or "MFA"
    minutes_left: int | None  # None: the session is over or unreadable
    renew: str  # the command the tech lead runs to renew it
    mem_gib: float | None  # MemAvailable; None: unreadable


def mem_available_gib(path: Path | None = None) -> float | None:
    """MemAvailable of /proc/meminfo in GiB (the kernel's estimate of what a new process can use without swapping)."""
    try:
        for line in (path or MEMINFO).read_text(encoding="utf-8").splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / (1024 * 1024)  # kB -> GiB
    except (OSError, ValueError, IndexError):
        return None
    return None


def host_state(runner: Runner) -> HostState:
    """The acc2 session end (ship_common.sts_expiry: only expiry fields are read, no key) and the free memory."""
    profile = aws_profile()
    exp = sts_expiry(runner, profile)
    left = None
    if exp is not None:
        left = int((exp - datetime.fromtimestamp(runner.now(), tz=timezone.utc)).total_seconds() // 60)
    return HostState(profile, "SSO" if is_sso_profile(profile) else "MFA", left, renew_hint(profile),
                     mem_available_gib())


@dataclass
class Preflight:
    lines: list[str] = field(default_factory=list)  # what was checked and found fine
    problems: list[str] = field(default_factory=list)  # each one refuses the wave unless overridden
    merged_at_start: set[str] = field(default_factory=set)  # PRs merged before this run (not in the first-pass rate)
    override: str = ""  # the --override-preflight reason, when given


def preflight(runner: Runner, items: list[Item], *, min_session: int, min_mem: float, host=None) -> Preflight:
    """Read the session, the memory and the checks of every PR the wave gates at once. A held PR ('@after=') is not
    read: its checks run again after its dependency (restack push or re-run of the red ones)."""
    pf = Preflight()
    heads: dict[str, str] = {}
    h = (host or host_state)(runner)
    if h.minutes_left is None or h.minutes_left <= 0:
        pf.problems.append(f"{h.kind} session {h.profile}: expired or unreadable (as-app.sh needs it for every push "
                           f"and merge); tech lead runs: {h.renew}")
    elif h.kind == "SSO":
        # S311: an SSO profile's role credentials last 1 h and the CLI renews them from the Identity Center sign-in;
        # the CLI cache holds only 1 h token ends too, so "minutes left" is never above about 60 and says nothing
        # about the sign-in. A live session passes; an ended one fails the first as-app.sh call with a clear message.
        pf.lines.append(f"{h.kind} session {h.profile}: live ({h.minutes_left} min on the current 1 h credentials, "
                        f"renewed by the CLI from the sign-in)")
    elif h.minutes_left < min_session:
        pf.problems.append(f"{h.kind} session {h.profile}: {h.minutes_left} min left, under {min_session} min (a "
                           f"wave with a queue round and a deploy wait outlives it); tech lead runs: {h.renew}")
    else:
        pf.lines.append(f"{h.kind} session {h.profile}: {h.minutes_left} min left (>= {min_session})")
    if h.mem_gib is None:
        pf.problems.append("free memory unreadable (/proc/meminfo MemAvailable)")
    elif h.mem_gib < min_mem:
        pf.problems.append(f"free memory {h.mem_gib:.1f} GiB, under {min_mem:g} GiB (a merge-main push runs the "
                           f"repo's pre-push): wait for the heavy lanes to finish (free -m)")
    else:
        pf.lines.append(f"free memory {h.mem_gib:.1f} GiB (>= {min_mem:g})")
    for it in items:
        if it.held:
            pf.lines.append(f"{it.tag}: held, its checks are read at its own gate")
            continue
        try:
            pr = pr_view(runner, it.repo, it.n)
        except ShipError as e:
            pf.problems.append(f"{it.tag}: checks unreadable ({e})")
            continue
        state = str(pr.get("state") or "")
        heads[it.tag] = str(pr.get("headRefName") or "")
        if state == "MERGED":
            pf.merged_at_start.add(it.tag)
            pf.lines.append(f"{it.tag}: already merged")
            continue
        if state != "OPEN":
            pf.problems.append(f"{it.tag}: the PR is {state.lower() or 'unreadable'}")
            continue
        s = classify_checks(pr.get("statusCheckRollup"))
        stale = _mig4_stale(runner, it, pr, s.red)
        if stale:
            # GRD-28 (S317 Booking #510): red only because a migration merged after its CI; the gate merges the base
            # in and re-runs CI (GRD-25, ship_fresh.refresh_stale), so the preflight does not refuse the wave
            pf.lines.append(f"{it.tag}: red {fmt_list(s.red, 4)} from {len(stale)} dependency change(s) merged after "
                            f"its last CI ({fmt_list(stale, 3)}): the gate merges the base in and re-runs CI (GRD-28)")
        elif s.red:
            pf.problems.append(f"{it.tag}: red checks before queueing: {fmt_list(s.red, 6)} (fix and push, or leave "
                               f"it out of this wave)")
        elif s.pending:
            pf.lines.append(f"{it.tag}: {len(s.green)} green, {len(s.pending)} pending (the gate waits for them)")
        elif not s.total:
            pf.lines.append(f"{it.tag}: no check reported yet (the gate waits for them)")
        else:
            pf.lines.append(f"{it.tag}: all {len(s.green)} checks green")
    pf.problems.extend(release_please_problems(runner, items, heads, pf.merged_at_start))
    return pf


def _mig4_stale(runner: Runner, it: Item, pr: dict, red: list[str]) -> list[str]:
    """GRD-28: the late dependency changes behind a PR whose only red checks are MIG-4 ones (migration preflight,
    integration); [] otherwise or when the freshness cannot be read (the red checks then refuse as before)."""
    if not ship_fresh.mig4_red_only(red):
        return []
    try:
        return ship_fresh.stale_since_ci(runner, it.repo, pr)
    except ShipError as e:
        log(f"WARN {it.tag}: dependency freshness not read ({e}): its red checks refuse the wave")
        return []


RELEASE_PLEASE_HEAD = "release-please--"


def release_please_problems(runner: Runner, items: list[Item], heads: dict[str, str], merged: set[str]) -> list[str]:
    """S313 lesson 243: a release-please PR enters the merge queue alone. Queued with a PR of the same repo that changes
    .github/workflows/, the queue's merge group ran the release PR against the changed workflows and both went red
    (Booking #354 with #358). Only read when the wave holds a release-please PR."""
    out = []
    for rp in items:
        if not heads.get(rp.tag, "").startswith(RELEASE_PLEASE_HEAD) or rp.tag in merged:
            continue
        for it in items:
            if it is rp or it.repo != rp.repo or it.tag in merged:
                continue
            try:
                files = ship_deploy.changed_files(runner, it.repo, it.n)
            except ShipError as e:
                out.append(f"{it.tag}: files unreadable ({e}) next to the release-please PR {rp.tag}")
                continue
            wf = [f for f in files if f.startswith(".github/workflows/")]
            if wf:
                out.append(f"{rp.tag} is a release-please PR and {it.tag} changes {fmt_list(wf, 3)}: ship the "
                           f"release-please PR alone (its own wave), then the workflow PR")
    return out


def record_override(flag: str, reason: str, what: list[str], now: float) -> None:
    """One JSON line in the ship override log (next to --allow-running-exec's), besides the lines in the report."""
    path = ship_deploy.OVERRIDE_LOG
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"t": int(now), "flag": flag, "reason": reason, "what": what}) + "\n")
    except OSError as e:
        log(f"WARN cannot append the override to {path}: {e}")


def record_preflight_override(reason: str, problems: list[str], now: float) -> None:
    record_override(OVERRIDE_FLAG, reason, problems, now)


def run_preflight(runner: Runner, items: list[Item], *, min_session: int, min_mem: float, override: str,
                  host=None) -> Preflight:
    """Print the preflight; refuse the wave (ShipError exit 4) on any problem unless --override-preflight REASON."""
    pf = preflight(runner, items, min_session=min_session, min_mem=min_mem, host=host)
    log("PREFLIGHT")
    for line in pf.lines:
        log(f"  ok  {line}")
    # AA-1425 F (S313): a run started this last hour may still run; a deploy of its app replaces the task under it
    for run in session_exec_runs(runner.now() - RECENT_EXEC_S):
        log(f"  WARN ECS exec run started by this session in the last {RECENT_EXEC_S // 60} min: {run}; if it still "
            f"runs, leave its app's backend PRs out of this wave until it ends (skill aa-ship)")
    if not pf.problems:
        return pf
    if not override:
        for p in pf.problems:
            log(f"  NO  {p}")
        raise ShipError(f"preflight refused the wave ({len(pf.problems)} problem(s) above); nothing was merged. Fix "
                        f"them, or {OVERRIDE_FLAG} '<reason>' to go on (logged in the wave report)", 4)
    pf.override = override
    for p in pf.problems:
        log(f"  OVERRIDE ({override}): {p}")
    record_preflight_override(override, pf.problems, runner.now())
    return pf


# --- AA-1425 F: job tables right before a backend merge, ECS exec runs of this session -------------------------------

# Repo -> (its job table, the service whose container reads it with its own DATABASE_URL), as tools/session/snapshot.py
# reads them (root ADR 0003a: one job table per owner).
JOB_TABLES = {"AA-CIS-App": ("shared.job", "aa-cis-dev-api"), "AA-Booking": ("booking.job", "aa-booking-dev-api"),
              "AA-Partner": ("crm.job", "aa-crm-dev-api")}
JOB_SCRIPT = Path(__file__).resolve().parent.parent / "session" / "job_tables.py"
JOB_PROBE_DIR = ROOT / ".tmp-session" / "ship-wave-jobs"  # the probe's own ECS exec output (not a session run)
JOB_PROBE_TIMEOUT = 180  # a read takes about 30 s; a lost SSM session never answers (S313, S314: 900 s, then refused)
TIMED_OUT = 124  # Runner.run's exit code of a timeout
JOB_READ_TTL = 90.0  # a read this young is reused by another PR of the same repo (parallel queue workers)
JOB_WAIT = 3  # --job-wait default: re-reads of a busy table before the PR is held (CLI flag, orchestrator tooling)
JOB_INTERVAL = 300.0
JOBS_OVERRIDE_FLAG = "--override-jobs"
JOBS_LINE = re.compile(r"^JOBS (?P<table>\S+) queued=(?P<q>\d+) running=(?P<r>\d+)(?: kinds=\[(?P<kinds>.*)\])?$")
WAVES_LINE = re.compile(r"^WAVES open=(?P<n>\d+)")
ECSX_LOCAL_DIR = ROOT / ".tmp-session" / "ecsx"  # tools/ecs/ecsx.sh keeps <run id>.out here
RUN_ID = re.compile(r"^(?P<t>\d{8}T\d{6})-(?P<pid>\d+)-(?P<script>.+)\.out$")
RECENT_EXEC_S = 3600  # the preflight warns about runs started this recently (they may still run)


@dataclass
class JobState:
    table: str
    queued: int = 0
    running: int = 0
    waves: int = 0
    kinds: str = ""
    error: str = ""

    @property
    def busy(self) -> bool:
        return not self.error and (self.running > 0 or self.waves > 0)

    def text(self) -> str:
        if self.error:
            return f"{self.table}: unreadable ({self.error})"
        return (f"{self.table}: running {self.running}, queued {self.queued}" + (f" [{self.kinds}]" if self.kinds else "")
                + (f", open rerun waves {self.waves}" if self.waves else ""))


def parse_job_state(table: str, r: Result) -> JobState:
    lines = [x.strip() for x in (r.out or "").splitlines()]
    m = next((JOBS_LINE.match(x) for x in lines if JOBS_LINE.match(x)), None)
    if not r.ok or m is None:
        return JobState(table, error=r.last_line()[:200] or f"exit {r.rc}")
    waves = next((int(w.group("n")) for x in lines if (w := WAVES_LINE.match(x))), 0)
    return JobState(table, int(m.group("q")), int(m.group("r")), waves, m.group("kinds") or "")


def read_job_table(runner: Runner, repo: str) -> JobState:
    """The repo's job table, read inside its api container by tools/session/job_tables.py (a fixed repo script: kind
    and status counts only, no payload) through tools/ecs/ecsx.sh, as the session snapshot reads it."""
    table, service = JOB_TABLES[repo]
    # AA-1425: a read of a few seconds is safe while an earlier deploy of the wave rolls out or another reader runs
    argv = ["env", f"ECSX_SERVICE={service}", f"ECSX_OUT_DIR={JOB_PROBE_DIR}", "ECSX_ALLOW_ROLLOUT=1",
            "ECSX_ALLOW_RERUN=1", str(ship_deploy.ECSX_SH), str(JOB_SCRIPT), f"JOB_TABLE={table}"]
    r = runner.run(argv, timeout=JOB_PROBE_TIMEOUT)
    if r.rc == TIMED_OUT:  # read once more (read-only); a second timeout is unreadable and refuses the merge, as before
        log(f"{repo}: no answer from {table} in {JOB_PROBE_TIMEOUT}s, reading it once more")
        r = runner.run(argv, timeout=JOB_PROBE_TIMEOUT)
    return parse_job_state(table, r)


def session_exec_runs(since: float, folder: Path | None = None) -> list[str]:
    """ECS exec runs this workspace started at or after `since` (epoch seconds), from the local copies ecsx.sh keeps
    (.tmp-session/ecsx/<UTC start>-<pid>-<script>.out): ['<run id> (<script>)', ...], oldest first."""
    out = []
    try:
        names = sorted(os.listdir(folder or ECSX_LOCAL_DIR))
    except OSError:
        return []
    for name in names:
        m = RUN_ID.match(name)
        if not m:
            continue
        try:
            t = datetime.strptime(m.group("t"), "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp()
        except ValueError:
            continue
        if t >= since:
            out.append(f"{name[:-4]} ({m.group('script')})")
    return out


# --- AA-1425 F: migration numbers at ship ---------------------------------------------------------------------------


@dataclass
class MigFix:
    item: Item
    owner: mig_number.Owner
    plan: mig_number.Plan
    declared: list[str]  # the item's '>apply:' numbers of this owner


def migration_plans(runner: Runner, items: list[Item], files_of=None) -> list[MigFix]:
    """mig_number's plan for every wave PR that adds a migration file: main max + 1 counting the Infra copies and the
    files of the wave's earlier PRs of the same owner (in '>apply:' order, then argument order)."""
    files_of = files_of or (lambda repo, n: ship_deploy.changed_files(runner, repo, n))
    tags = {it.tag for it in items}
    found: dict[str, list[tuple[Item, list[str]]]] = {}
    main_names: dict[str, set[str]] = {}
    for it in items:
        owner = mig_number.owner_of_repo(it.repo)
        if owner is None:
            continue
        try:
            files = files_of(it.repo, it.n)
        except ShipError as e:
            log(f"WARN {it.tag}: {e}; its migration number is not checked here (the CI preflight still is)")
            continue
        mine = [f for f in files if mig_number.is_branch_migration(owner, f)]
        if not mine:
            continue
        if owner.key not in main_names:
            main_names[owner.key] = set(mig_number.gh_names(runner, owner.repo, owner.mig_dir,
                                                            default_branch(owner.repo)))
        added = [f for f in mine if Path(f).name not in main_names[owner.key]]
        if added:
            found.setdefault(owner.key, []).append((it, added))
    fixes: list[MigFix] = []
    for key, entries in found.items():
        owner = mig_number.OWNERS[key]
        taken = mig_number.numbers_of(main_names[key]) | mig_number.infra_numbers(runner, owner)
        claims = mig_number.open_claims(runner, owner)

        def order(entry: tuple[Item, list[str]]) -> tuple:
            it, added = entry
            declared = [int(n) for o, n in it.applies if o == key]
            nums = sorted(mig_number.numbers_of(added))
            return (min(declared or nums or [10 ** 6]), items.index(it))

        reserved: set[int] = set()
        for it, added in sorted(entries, key=order):
            own = {n: [t for t in who if t != it.tag and t not in tags] for n, who in claims.items()}
            p = mig_number.plan(owner, added, taken, reserved=reserved, claims=own)
            reserved |= set(p.targets)
            fixes.append(MigFix(it, owner, p, [n for o, n in it.applies if o == key]))
    return fixes


def _key_moves(fix: MigFix) -> dict[Key, Key]:
    o = fix.owner.key
    return {(o, r.old_token): (o, r.new_num) for r in fix.plan.renames if r.old_token.isdigit()}


def declared_problems(fixes: list[MigFix]) -> list[str]:
    """A '>apply:' key that is not a file the PR adds (before its renumber) is a typo in the wave command."""
    out = []
    for f in fixes:
        if not f.declared:
            continue
        current = sorted(m.group(1) for m in (mig_number.NUM_FILE.match(x) for x in f.plan.files) if m)
        if sorted(f.declared) not in (current, sorted(mig_number.fmt(n) for n in f.plan.targets)):
            out.append(f"{f.item.tag} declares >apply:{','.join(f'{f.owner.key}/{n}' for n in f.declared)} but adds "
                       f"{', '.join(f.plan.files)}")
    return out


def waiting_on(items: list[Item], fix: MigFix) -> list[Item]:
    """The wave's code PRs that wait on this PR's migrations (by the old or the new key)."""
    moves = _key_moves(fix)
    keys = set(moves) | set(moves.values()) | set(fix.item.applies)
    return [it for it in items if it is not fix.item and set(it.after) & keys]


def _map_arg(fix: MigFix) -> str:
    return ",".join(f"{o[1]}:{n[1]}" for o, n in _key_moves(fix).items())


def fix_commands(fix: MigFix, items: list[Item]) -> list[str]:
    """The exact hand fix of one PR whose numbers move (and of the code PRs that wait on them)."""
    res = f" --reserve {fix.plan.floor}"
    lines = [f"{fix.item.tag}: {'; '.join(fix.plan.lines()[1:])}",
             f"  fix: in a worktree of its branch: python3 tools/github/mig_number.py <worktree> --apply{res}, push it, "
             f"then name it '{fix.item.tag}>apply:{','.join(f'{fix.owner.key}/{k[len(fix.owner.prefix):]}' for k in fix.plan.keys)}'"]
    for dep in waiting_on(items, fix) if _key_moves(fix) else []:
        lines.append(f"  and {dep.tag} (waits on it): python3 tools/github/mig_number.py <its worktree> --map "
                     f"{_map_arg(fix)} --apply, push it, then '@after=' the new key(s)")
    return lines


def _worktree_for(runner: Runner, repo: str, n: int) -> tuple[str, str, str, str, bool]:
    """(clone, branch, head, worktree, temporary) for one open PR: its clean lane worktree at the head, else a
    temporary detached worktree under TMP_WT. ShipError (exit 4) when the clone or the head cannot be read."""
    tag = f"{repo}#{n}"
    pr = pr_view(runner, repo, n)
    br, head = str(pr.get("headRefName") or ""), str(pr.get("headRefOid") or "")
    co = local_checkout(repo)
    if pr.get("state") != "OPEN" or not br or not head or not (Path(co) / ".git").exists():
        raise ShipError(f"{tag}: not open, no head or no local clone at {co}: renumber it by hand", 4)
    base = default_branch(repo)
    f = _git(runner, co, "fetch", "-q", "origin", f"+refs/heads/{base}:refs/remotes/origin/{base}",
             f"+refs/heads/{br}:refs/remotes/origin/{br}", timeout=300)
    if not f.ok:
        raise ShipError(f"{tag}: git fetch failed ({f.last_line()})", 4)
    wt = lane_worktree(runner, co, br, head)
    if wt is not None:
        return str(co), br, head, wt, False
    TMP_WT.mkdir(parents=True, exist_ok=True)
    wt = str(TMP_WT / f"ship-wave-mig-{repo}-{n}-{os.getpid()}")
    r = _git(runner, co, "worktree", "add", "-q", "--detach", wt, head, timeout=600)
    if not r.ok:
        raise ShipError(f"{tag}: cannot add a worktree at {wt}: {r.last_line()}", 4)
    return str(co), br, head, wt, True


def push_renumber(runner: Runner, repo: str, n: int, args: list[str]) -> str:
    """Run mig_number.py (args after the worktree) in a worktree of the PR, then push the commit as the App with the
    repo's pre-push hook (no force). Return the new head. A temporary worktree is removed unless the push failed."""
    tag = f"{repo}#{n}"
    co, br, head, wt, temp = _worktree_for(runner, repo, n)
    outcome = "undo"
    try:
        # --strict: an old number left in code outside a known form (varchar(N), a literal) refuses, nothing changed
        rc = mig_number.main([wt, *args, "--apply", "--strict", "--no-fetch", "--base",
                              f"origin/{default_branch(repo)}"], runner=runner)
        if rc != 0:
            raise ShipError(f"{tag}: mig_number.py exit {rc} in {wt}: nothing pushed (the lines above say why)", 4)
        new = _git(runner, wt, "rev-parse", "HEAD").out.strip()
        if not new or new == head:
            log(f"{tag}: nothing to renumber")
            return head
        outcome = "keep"
        stamp_integration(runner, tag, wt)
        limit = push_timeout(repo)
        p = runner.run([AS_APP, "--repos", repo, "--", *FAST_PREPUSH, "git", "-c", f"core.hooksPath={SAFE_HOOKS}",
                        "-C", wt, "push", "-q", "origin", f"HEAD:refs/heads/{br}"], timeout=limit)
        if not p.ok:
            raise ShipError(f"{tag}: push of the renumber failed (no force; the commit is kept in {wt}): "
                            f"{push_failure_reason(p)}", 4)
        outcome = "done"
        log(f"{tag}: pushed the renumber {head[:8]} -> {new[:8]} to {br}")
        return new
    finally:
        if temp and outcome != "keep":
            _git(runner, co, "worktree", "remove", "--force", wt, timeout=300)
        elif not temp and outcome == "undo":
            _git(runner, wt, "reset", "-q", "--keep", head)


def check_migration_numbers(runner: Runner, items: list[Item], *, renumber: bool, files_of=None,
                            push=push_renumber) -> dict[str, str]:
    """Refuse (exit 4) a wave whose migration numbers are not the ship-time ones, naming the fix; with --renumber
    renumber and push here, then move the wave's keys. Return {tag: why} of the PRs pushed (not first pass)."""
    fixes = migration_plans(runner, items, files_of)
    if not fixes:
        return {}
    log("MIGRATION NUMBERS")
    for f in fixes:
        for line in f.plan.lines()[1:]:
            log(f"  {f.item.tag}: {line.strip()}")
    bad = declared_problems(fixes)
    if bad:
        raise ShipError("; ".join(bad) + ": fix the wave command", 2)
    todo = [f for f in fixes if f.plan.renames]
    if not todo:
        return {}
    if not renumber:
        lines = [line for f in todo for line in fix_commands(f, items)]
        for line in lines:
            log(f"  NO  {line}")
        raise ShipError(f"migration numbers move for {', '.join(f.item.tag for f in todo)} (main or the wave took "
                        f"them, or a placeholder): nothing was merged. Run the fix above, or add --renumber", 4)
    pushed: dict[str, str] = {}
    for f in todo:
        # --reserve <floor>: mig_number then counts what the wave's earlier PRs of this owner take, as planned here
        push(runner, f.item.repo, f.item.n, ["--owner", f.owner.key, "--reserve", str(f.plan.floor)])
        pushed[f.item.tag] = "migration renumbered and pushed before its gate"
        moves = _key_moves(f)
        deps = waiting_on(items, f) if moves else []
        f.item.applies = [moves.get(k, k) for k in f.item.applies]
        for dep in deps:
            push(runner, dep.repo, dep.n, ["--owner", f.owner.key, "--map", _map_arg(f)])
            dep.after = [moves.get(k, k) for k in dep.after]
            pushed[dep.tag] = "its migration's number moved: --map pushed before its gate"
        log(f"{f.item.tag}: now '>apply:{','.join(f'{o}/{n}' for o, n in f.item.applies)}'")
    return pushed


def first_pass(wave: "Wave", merged_at_start: set[str]) -> tuple[list[str], list[tuple[str, str]]]:
    """(first-pass tags, [(tag, why not)]) over the PRs this run had to ship (merged before it: not counted). First
    pass = merged by this run's one gate and queue attempt, with no merge-main push and no re-run of red checks."""
    first: list[str] = []
    other: list[tuple[str, str]] = []
    for it in wave.items:
        if it.tag in merged_at_start:
            continue
        if not wave.merged_sha.get(it.tag):
            code, msg = wave.results.get(it.tag, (4, "not run"))
            other.append((it.tag, f"not merged ({'held' if code == EXIT_HELD else f'exit {code}'})"))
        elif it.tag in wave.second_pass:
            other.append((it.tag, wave.second_pass[it.tag]))
        else:
            first.append(it.tag)
    return first, other


def first_pass_lines(wave: "Wave", merged_at_start: set[str]) -> list[str]:
    first, other = first_pass(wave, merged_at_start)
    total = len(first) + len(other)
    pct = f" ({round(100 * len(first) / total)}%)" if total else ""
    lines = [f"first-pass ship rate: {len(first)}/{total}{pct} (merged on the first queue attempt, no merge-main push, "
             f"no check re-run)"]
    if merged_at_start:
        lines.append(f"  not counted (merged before this run): {', '.join(sorted(merged_at_start))}")
    lines += [f"  not first pass: {tag}: {why}" for tag, why in other]
    return lines


class Wave:
    """Runs the items: merge workers, one apply worker per owner, held PRs released by their migrations."""

    def __init__(self, runner: Runner, items: list[Item], *, merge_kw: dict, apply_fn, fetch, check_only: bool,
                 restack=update_stacked_branch, wait_idle: int = 0, idle_interval: float = IDLE_INTERVAL,
                 rerun=rerun_failed_checks, job_probe=None, job_wait: int = JOB_WAIT,
                 job_interval: float = JOB_INTERVAL, job_override: str = "", files_of=None, exec_dir: Path | None = None,
                 cred_wait: float = CRED_WAIT_MINUTES * 60, cred_interval: float = CRED_POLL_INTERVAL):
        self.runner = runner
        # AA-1425 slice I: after an AWS credential failure, wait (bounded) for the CLI credentials and retry once
        self.cred_wait = max(0.0, cred_wait)
        self.cred_interval = cred_interval
        self.cred_retries: list[str] = []
        self.rerun = rerun
        # AA-1425 F: the job table re-read right before a backend merge (None: off, e.g. --check-only)
        self.job_probe = job_probe
        self.job_wait = max(0, job_wait)
        self.job_interval = job_interval
        self.job_override = job_override
        self.files_of = files_of or (lambda repo, n: ship_deploy.changed_files(runner, repo, n))
        self.exec_dir = exec_dir
        self.started = runner.now()
        self.job_reads: dict[str, tuple[float, JobState]] = {}
        self.job_locks = {r: threading.Lock() for r in JOB_TABLES}
        self.exec_warned: set[str] = set()
        self.wait_idle = max(0, wait_idle)
        self.idle_interval = idle_interval
        self.held: dict[Key, str] = {}  # migrations held by busy job tables (nothing ran): the wave is resumable
        self.items = items
        self.merge_kw = merge_kw
        self.apply_fn = apply_fn
        self.fetch = fetch
        self.check_only = check_only
        self.restack = restack
        # GRD-25: the same lock as ship_fresh.refresh_stale (in merge_one), so two merges never share a clone at once
        self.restack_locks = {r: ship_fresh.repo_lock(r) for r in {it.repo for it in items}}
        self.results: dict[str, tuple[int, str]] = {}
        self.merged_sha: dict[str, str] = {}
        self.second_pass: dict[str, str] = {}  # AA-1287: PRs that needed a merge-main push or a check re-run, and why
        self.merge_done = {it.tag: threading.Event() for it in items}
        keys = {k for it in items for k in it.applies + it.after}
        self.applied = {k: threading.Event() for k in keys}
        self.apply_ok: dict[Key, bool] = {}
        self.repo_locks = {r: threading.Lock() for r in {it.repo for it in items} if r not in QUEUE_REPOS}
        self.lock = threading.Lock()

    def _set(self, tag: str, code: int, msg: str) -> None:
        with self.lock:
            self.results[tag] = (code, msg)

    def cred_retry(self, what: str, text: str) -> bool:
        """An AWS credential failure (credential_failure) with waiting on: wait for the credentials, True = retry once."""
        if self.cred_wait <= 0 or not credential_failure(text):
            return False
        ok = ship_common.wait_for_credentials(self.runner, what, self.cred_wait, self.cred_interval)
        with self.lock:
            self.cred_retries.append(f"{what}: {'retried' if ok else 'credentials did not come back'}")
        return ok

    def stack_deps(self, it: Item) -> list[int]:
        """PRs of the same repo this held PR waits for (its '@after=' PRs and the PRs that apply the migrations it
        waits for): the candidates its branch may be stacked on (AA-1425 slice I restack)."""
        by_key = {k: other.n for other in self.items if other.repo == it.repo for k in other.applies}
        deps = [d[1] for d in it.after_prs if d[0] == it.repo] + [by_key[k] for k in it.after if k in by_key]
        return sorted(set(deps))

    # -- AA-1425 F: job tables and ECS exec runs right before a backend merge ------------------------------------

    def backend(self, it: Item) -> bool:
        """Does the merge deploy a service that runs this repo's jobs (CIS api/worker, Booking api, CRM api)? An
        unreadable file list counts as yes."""
        if it.repo not in JOB_TABLES:
            return False
        try:
            files = self.files_of(it.repo, it.n)
        except ShipError as e:
            log(f"{it.tag}: {e}; treating it as a backend PR for the job table re-read")
            return True
        return any(s.name == "api" for s in ship_deploy.touched_services(it.repo, files))

    def read_jobs(self, repo: str, fresh: bool = False) -> JobState:
        with self.job_locks[repo]:
            t, state = self.job_reads.get(repo, (None, None))
            if not fresh and t is not None and self.runner.now() - t < JOB_READ_TTL:
                return state
            try:
                state = self.job_probe(self.runner, repo)
            except Exception as e:  # noqa: BLE001 - an unreadable table is reported, never a crash
                state = JobState(JOB_TABLES[repo][0], error=f"{type(e).__name__}: {e}")
            self.job_reads[repo] = (self.runner.now(), state)
            return state

    def job_recheck(self, it: Item) -> None:
        """Right before the merge: the repo's job table must have no running job and (CIS) no open rerun wave. Busy:
        re-read up to --job-wait times, then hold (EXIT_HELD, resumable). Unreadable: refuse (exit 4).
        --override-jobs merges anyway, logged."""
        tries = 0
        while True:
            state = self.read_jobs(it.repo, fresh=tries > 0)
            if not state.error and not state.busy:
                log(f"{it.tag}: job table idle right before the merge ({state.text()})")
                return
            what = state.text()
            if self.job_override:
                log(f"WARN {it.tag}: {JOBS_OVERRIDE_FLAG} ({self.job_override}): merging although {what}")
                record_override(JOBS_OVERRIDE_FLAG, self.job_override, [f"{it.tag}: {what}"], self.runner.now())
                return
            if state.error:
                raise ShipError(f"{it.tag} REFUSED: cannot read its job table right before the merge ({what}); "
                                f"renew the session or {JOBS_OVERRIDE_FLAG} '<reason>' (the tech lead's call)", 4)
            if tries >= self.job_wait:
                raise ShipError(f"{it.tag}: held: {what} right before the merge (its deploy replaces the task under "
                                f"the job, S313); run the wave again once idle, or --job-wait N", EXIT_HELD)
            tries += 1
            log(f"{it.tag}: {what}: waiting {int(self.job_interval)}s before the merge (--job-wait "
                f"{tries}/{self.job_wait})")
            self.runner.sleep(self.job_interval)

    def warn_exec_runs(self, tag: str = "") -> list[str]:
        """ECS exec runs this session started after the wave began (each named once)."""
        new = [x for x in session_exec_runs(self.started, self.exec_dir) if x not in self.exec_warned]
        for x in new:
            self.exec_warned.add(x)
            log(f"WARN {tag + ': ' if tag else ''}ECS exec run started by this session after the wave began: {x}; a "
                f"deploy of that app replaces the task under it if it still runs (skill aa-ship: no long job while "
                f"the app ships)")
        return new

    def counted_refresh(self, it: Item, refresh):
        """GRD-25: ship_fresh.refresh_stale for merge_one, counting a pushed merge of main as a second pass."""
        if refresh is None:
            return None

        def run(runner: Runner, repo: str, n: int, **kw) -> str | None:
            new = refresh(runner, repo, n, **kw)
            if new:
                with self.lock:
                    self.second_pass[it.tag] = "merge of main pushed before its gate (stale dependency)"
            return new
        return run

    def gate_then_recheck(self, it: Item, kw: dict) -> str | None:
        """A backend PR: gate it (wait for every check), re-read the job table, then the caller merges (merge_one
        gates again in seconds: the checks are green). Return the merge SHA when the PR is already merged."""
        # GRD-25: a stale dependency is merged in (and pushed) here too: the real merge follows this gate
        sha = ship_merge.merge_one(self.runner, it.repo, it.n, check_only=True, push_refresh=not self.check_only, **kw)
        if sha:
            return sha
        self.job_recheck(it)
        self.warn_exec_runs(it.tag)
        return None

    def merge(self, it: Item) -> None:
        try:
            try:
                self._merge_once(it)
            except ShipError as e:
                if not self.cred_retry(it.tag, str(e)):
                    raise
                log(f"{it.tag}: retrying after the credential failure ({str(e)[:120]})")
                self._merge_once(it)
        except ShipError as e:
            log(f"ERROR {e}")
            self._set(it.tag, e.code, str(e))
        except Exception as e:  # noqa: BLE001 - one worker's crash must not hang the waiters
            log(f"ERROR {it.tag}: {type(e).__name__}: {e}")
            self._set(it.tag, 4, f"{type(e).__name__}: {e}")
        finally:
            self.merge_done[it.tag].set()

    def _merge_once(self, it: Item) -> None:
        """One attempt: wait for what the item is held on, restack, gate, merge. Raises ShipError on a failure."""
        if it.held and not self.check_only:  # --check-only gates a held PR at once (nothing gets applied)
            for k in it.after:
                self.applied[k].wait()
            for d in it.after_prs:
                ev = self.merge_done.get(pr_tag(d))
                if ev is not None:  # not in the wave: check_pr_holds found it merged
                    ev.wait()
            unmerged = [pr_tag(d) for d in it.after_prs
                        if pr_tag(d) in self.merge_done and not self.merged_sha.get(pr_tag(d))]
            if unmerged:
                if all(self.results.get(t, (4, ""))[0] == EXIT_HELD for t in unmerged):
                    # the PR it waits for is itself held by busy job tables: resumable, not failed
                    self._set(it.tag, EXIT_HELD, f"held: {', '.join(unmerged)} held, not merged yet")
                else:
                    self._set(it.tag, 4, f"skipped: {', '.join(unmerged)} not merged")
                return
            if it.after_prs:
                log(f"{it.tag}: {', '.join(pr_tag(d) for d in it.after_prs)} merged")
            bad = [(o, n) for o, n in it.after if not self.apply_ok.get((o, n))]
            if bad:
                names = ", ".join(f"{o}/{n}" for o, n in bad)
                if all(k in self.held for k in bad):
                    # S281: held, not failed: re-run the same wave once the job tables are idle
                    self._set(it.tag, EXIT_HELD, f"held: migration(s) {names} not applied yet "
                                                 f"({self.held[bad[0]]})")
                else:
                    self._set(it.tag, 4, f"skipped: migration(s) {names} not applied")
                return
            if it.after:
                log(f"{it.tag}: migrations {', '.join(f'{o}/{n}' for o, n in it.after)} applied, checking the "
                    f"branch")
        expect = None
        stack = self.stack_deps(it)
        if (it.after or stack) and not self.check_only and self.restack:
            # AA-1084: a branch stacked on the migration branch gets origin/<default> merged in (and pushed)
            # before the gate; one at a time per repo (shared clone, and the CIS pre-push is heavy). AA-1425 I:
            # stacked on a PR of the same repo that squash-merged: restack (merge S^, -s ours S, main).
            with self.restack_locks[it.repo]:
                expect = (self.restack(self.runner, it.repo, it.n, stacked_on=stack, stack_only=not it.after)
                          if stack else self.restack(self.runner, it.repo, it.n))
            if expect:
                with self.lock:
                    self.second_pass[it.tag] = "merge of main pushed before its gate"
        if it.after_prs and not self.check_only and not expect and self.rerun:
            # S282: its checks ran before the PR it waits for merged (Vendored CIS copies read the old root
            # master): re-run the red ones once; a pushed restack head runs every check anew instead.
            if self.rerun(self.runner, it.repo, it.n):
                with self.lock:
                    self.second_pass[it.tag] = "red checks re-run before its gate"
        kw = dict(self.merge_kw, expect_head=expect) if expect else dict(self.merge_kw)
        kw["refresh"] = self.counted_refresh(it, kw.get("refresh", ship_fresh.refresh_stale))
        if it.allow_deletes is not False:  # S309 T9: this PR's own allowance; the run-wide flag still wins
            kw["allow_deletes"] = ship_merge.combine_allow(bool(self.merge_kw.get("allow_deletes") is True),
                                                           it.allow_deletes)
        if self.job_probe and not self.check_only and self.backend(it):
            # AA-1425 F (S313): the job table is read after the checks are green, right before the merge
            done = self.gate_then_recheck(it, kw)
            if done:
                self.merged_sha[it.tag] = done
                self._set(it.tag, 0, f"MERGED {done[:8]}")
                return
        lock = self.repo_locks.get(it.repo)
        if lock:
            with lock:
                sha = ship_merge.merge_one(self.runner, it.repo, it.n, check_only=self.check_only, **kw)
        else:
            sha = ship_merge.merge_one(self.runner, it.repo, it.n, check_only=self.check_only, **kw)
        self.merged_sha[it.tag] = sha
        self._set(it.tag, 0, f"MERGED {sha[:8]}" if sha else "green (not merged)")

    def _apply(self, owner: str, nnn: str) -> tuple[int, str]:
        """apply_fn returns an exit code, or (exit code, what held it) for an apply held by busy job tables, or
        (exit code, what held it, the error text). AA-1425 I: a failure whose error text is an AWS credential failure
        waits for the credentials and runs the apply once more (it is idempotent: a registered key is not dispatched)."""
        rc, detail, err = self._apply_raw(owner, nnn)
        if rc not in (0, EXIT_HELD) and self.cred_retry(f"apply {owner}/{nnn}", err):
            rc, detail, _err = self._apply_raw(owner, nnn)
        return rc, detail

    def _apply_raw(self, owner: str, nnn: str) -> tuple[int, str, str]:
        res = self.apply_fn(owner, nnn)
        if isinstance(res, tuple):
            return int(res[0]), str(res[1] or ""), str(res[2] or "") if len(res) > 2 else ""
        return int(res), "", ""

    def apply_owner(self, owner: str, keys: list[tuple[str, Item]]) -> None:
        """Apply one owner's migrations in number order; a failure fails every higher one (owner order). An apply held
        by busy job tables (exit EXIT_HELD, nothing ran) is re-dispatched up to --wait-idle times, idle_interval apart;
        still held, it and every higher one are held, not failed (the wave can be run again once idle)."""
        failed = None
        held_by = None
        for nnn, it in sorted(keys, key=lambda x: int(x[0])):
            key = (owner, nnn)
            try:
                if failed:
                    log(f"apply {owner}/{nnn}: skipped ({failed})")
                    self.apply_ok[key] = False
                    if held_by:
                        self.held[key] = held_by
                    continue
                self.merge_done[it.tag].wait()
                code = self.results.get(it.tag, (4, ""))[0]
                if code != 0 or self.check_only:
                    failed = f"{it.tag} not merged" if code else "--check-only"
                    log(f"apply {owner}/{nnn}: skipped ({failed})")
                    self.apply_ok[key] = False
                    continue
                log(f"apply {owner}/{nnn}: {it.tag} merged, copy + apply")
                rc, detail = self._apply(owner, nnn)
                tries = 0
                while rc == EXIT_HELD and tries < self.wait_idle:
                    tries += 1
                    log(f"{owner}/{nnn}: {held_text(detail)}; re-dispatching in "
                        f"{int(self.idle_interval)}s (--wait-idle {tries}/{self.wait_idle})")
                    self.runner.sleep(self.idle_interval)
                    rc, detail = self._apply(owner, nnn)
                self.apply_ok[key] = rc == 0
                if rc == EXIT_HELD:
                    held_by = held_text(detail)
                    self.held[key] = held_by
                    failed = f"{owner}/{nnn} {held_by}"
                    self._set(it.tag, EXIT_HELD, f"merged {self.merged_sha.get(it.tag, '')[:8]} but {failed}")
                    log(f"{owner}/{nnn}: {held_by}; not applied, nothing ran (exit {EXIT_HELD}: resumable)")
                elif rc != 0:
                    failed = f"{owner}/{nnn} apply exit {rc}"
                    self._set(it.tag, 4, f"merged {self.merged_sha.get(it.tag, '')[:8]} but {failed}")
                    log(f"ERROR apply {owner}/{nnn}: exit {rc}")
            except Exception as e:  # noqa: BLE001 - a crash must release the held PRs
                failed = f"{owner}/{nnn}: {type(e).__name__}: {e}"
                self.apply_ok[key] = False
                self._set(it.tag, 4, failed)
            finally:
                self.applied[key].set()

    def run(self) -> None:
        by_owner: dict[str, list[tuple[str, Item]]] = {}
        for it in self.items:
            for o, nnn in it.applies:
                by_owner.setdefault(o, []).append((nnn, it))
        # Keys held on but applied by nothing in the wave were checked at start (already registered on Dev).
        for k, ev in self.applied.items():
            if not any(k in it.applies for it in self.items):
                self.apply_ok[k] = True
                ev.set()
        workers = len(self.items) + len(by_owner)
        with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
            futures = [pool.submit(self.merge, it) for it in self.items]
            futures += [pool.submit(self.apply_owner, o, keys) for o, keys in by_owner.items()]
            for f in futures:
                f.result()


def check_holds(items: list[Item], fetch) -> None:
    """A hold on a migration the wave does not apply must already be registered on Dev."""
    produced = {k for it in items for k in it.applies}
    for it in items:
        for o, nnn in it.after:
            if (o, nnn) in produced:
                continue
            if o not in ship_copy_apply.READY_URL or not ship_copy_apply.ready_now(o, nnn, fetch):
                raise ShipError(f"{it.tag} waits for {o}/{nnn}, which no PR in this wave applies and Dev has not "
                                f"registered: add its migration PR with '>apply:{o}/{nnn}'", 2)


def contains(runner: Runner, repo: str, base: str, head: str) -> bool:
    """Does commit `head` contain commit `base` (identical or ahead)?"""
    if head.startswith(base) or base.startswith(head):
        return True
    data = gh_json(runner, ["gh", "api", f"repos/{slug(repo)}/compare/{base}...{head}", "--jq", "{status: .status}"])
    return isinstance(data, dict) and data.get("status") in ("identical", "ahead")


def deploy_plan(runner: Runner, wave: Wave, files_of=None) -> dict[ship_deploy.Service, list[str]]:
    """The merges of the wave each deployed service must serve: a merged PR counts for the services whose deploy
    paths its diff touches (AA-1048: Partner web-only #323 waited on the CRM API and timed out). A PR that touches
    none (docs, tests, a migration file alone) expects no deploy; an unreadable file list waits on every service of
    its repo."""
    files_of = files_of or (lambda repo, n: ship_deploy.changed_files(runner, repo, n))
    plan: dict[ship_deploy.Service, list[str]] = {}
    for it in wave.items:
        sha = wave.merged_sha.get(it.tag)
        if not sha or it.repo not in ship_deploy.DEPLOYED_REPOS or wave.results.get(it.tag, (1,))[0] != 0:
            continue
        try:
            services = ship_deploy.touched_services(it.repo, files_of(it.repo, it.n))
        except ShipError as e:
            services = ship_deploy.services_of(it.repo)
            log(f"WARN deploy {it.tag}: {e}; waiting on every service of {it.repo} "
                f"({', '.join(s.name for s in services)})")
        if not services:
            log(f"deploy {it.tag}: no deploy expected (no file under the deploy paths of "
                f"{', '.join(s.label for s in ship_deploy.services_of(it.repo))})")
            continue
        log(f"deploy {it.tag}: waits on {', '.join(f'{s.name} ({s.label})' for s in services)}")
        for s in services:
            plan.setdefault(s, []).append(sha)
    return plan


EXIT_DEPLOY_FAILED = 6  # --wait-deploy: the deploy run failed / was cancelled, or the service went back (S300)
DEPLOY_RUN_LIMIT = 50  # recent runs of one deploy workflow read per poll (a wave adds a handful)


def _same_sha(a: str, b: str) -> bool:
    return bool(a and b) and (a.startswith(b) or b.startswith(a))


def find_deploy_run(runner: Runner, svc: ship_deploy.Service, candidates: list[str]) -> dict | None:
    """The newest run of the service's deploy workflow on the default branch whose head is the first of `candidates`
    (commits, in preference order) that has one: {headSha, status, conclusion, url, databaseId}. None when no
    candidate has a run, or the repo has no such workflow (a deploy that is not a GitHub workflow). ShipError (exit 2)
    when the run list cannot be read for another reason."""
    wf = svc.workflow.rsplit("/", 1)[-1]
    r = runner.run(["gh", "run", "list", "-R", slug(svc.repo), "--workflow", wf, "--branch",
                    default_branch(svc.repo), "-L", str(DEPLOY_RUN_LIMIT), "--json",
                    "headSha,status,conclusion,url,databaseId"], timeout=60)
    if not r.ok:
        text = f"{r.out}\n{r.err}".lower()
        if "could not find any workflows" in text or "not found" in text:
            return None
        raise ShipError(f"cannot list the {wf} runs of {svc.repo}: {r.last_line()}", 2)
    try:
        runs = json.loads(r.out or "null") or []
    except json.JSONDecodeError as e:
        raise ShipError(f"the {wf} run list of {svc.repo} is not JSON ({e})", 2) from e
    for sha in candidates:
        mine = [x for x in runs if isinstance(x, dict) and _same_sha(str(x.get("headSha") or ""), sha)]
        if mine:
            return max(mine, key=lambda x: int(x.get("databaseId") or 0))
    return None


def _contains_all(runner: Runner, repo: str, shas: list[str], running: str) -> bool:
    return bool(running) and all(contains(runner, repo, s, running) for s in shas)


def _read_running(svc: ship_deploy.Service, fetch, what: str) -> str:
    try:
        return ship_deploy.running_sha(fetch(svc.url))
    except Exception as e:  # noqa: BLE001 - report and retry until the timeout
        log(f"deploy {what}: {svc.url} unreachable ({type(e).__name__})")
        return ""


def confirm_deploy_run(runner: Runner, svc: ship_deploy.Service, shas: list[str], running: str, fetch, deploy_run, *,
                       t0: float, timeout: float, interval: float) -> int:
    """S300: the health endpoint serves the wave's merges; now the deploy run of that commit must conclude success
    (its post-deploy checks can still fail and roll the service back), and the health must still serve the merges
    afterwards. No run found: WARN and the health-only result (0)."""
    what, wf = f"{svc.repo} {svc.name}", svc.workflow.rsplit("/", 1)[-1]
    candidates = [running] + [s for s in reversed(shas) if not _same_sha(s, running)]
    while True:
        try:
            run, err = deploy_run(runner, svc, candidates), ""
        except ShipError as e:
            run, err = None, str(e)
            log(f"WARN deploy {what}: {err}; reading again")
        if run is None and not err:
            log(f"WARN deploy {what}: no {wf} run on {default_branch(svc.repo)} for {running[:8]} or the wave's "
                f"merges: not confirmed by a deploy run (health only)")
            log(f"deploy {what}: live {running[:8]} contains {len(shas)} merge(s) of the wave")
            return 0
        status = str((run or {}).get("status") or "").lower()
        if run is not None and status == "completed":
            break
        if runner.now() - t0 >= timeout:
            where = (run or {}).get("url") or f"the {wf} run of {svc.repo}"
            log(f"ERROR deploy {what}: {where} still {status or 'unreadable'} after {int(timeout)}s; {svc.url} "
                f"serves {running[:8]} but the deploy is not finished (its post-deploy checks may still roll it back)")
            return 5
        runner.sleep(interval)
    url, conclusion = str(run.get("url") or f"run {run.get('databaseId')}"), str(run.get("conclusion") or "").lower()
    if conclusion != "success":
        log(f"ERROR deploy {what}: {wf} run {url} concluded {conclusion or 'unknown'} for "
            f"{str(run.get('headSha') or '')[:8]}: the service may have rolled back; read the run's failed job, then "
            f"read {svc.url} again")
        return EXIT_DEPLOY_FAILED
    now = _read_running(svc, fetch, what)
    if not _contains_all(runner, svc.repo, shas, now):
        log(f"ERROR deploy {what}: {wf} run {url} succeeded but {svc.url} now serves {now[:8] or 'unknown'}, not "
            f"{', '.join(s[:8] for s in shas)}: the service went back (rolled back or replaced); read the run and the "
            f"ECS service events")
        return EXIT_DEPLOY_FAILED
    log(f"deploy {what}: live {now[:8]} contains {len(shas)} merge(s) of the wave (confirmed by {wf} run {url}: "
        f"success)")
    return 0


def wait_deploy_run_only(runner: Runner, svc: ship_deploy.Service, shas: list[str], deploy_run, *, timeout: float,
                         interval: float) -> int:
    """A service without a health endpoint that names its commit (the TripPlanner Lambdas): wait until the deploy run
    of the wave's last merge exists and concluded success. No run by the timeout is exit 5, not a warning: nothing else
    would show that the merge is not live."""
    what, wf, t0 = f"{svc.repo} {svc.name}", svc.workflow.rsplit("/", 1)[-1], runner.now()
    while True:
        try:
            run = deploy_run(runner, svc, [shas[-1]])
        except ShipError as e:
            run = None
            log(f"WARN deploy {what}: {e}; reading again")
        status = str((run or {}).get("status") or "").lower()
        if status == "completed":
            break
        if runner.now() - t0 >= timeout:
            log(f"ERROR deploy {what}: the {wf} run of {shas[-1][:8]} is {status or 'not found'} after {int(timeout)}s")
            return 5
        runner.sleep(interval)
    url, conclusion = str(run.get("url") or ""), str(run.get("conclusion") or "").lower()
    if conclusion != "success":
        log(f"ERROR deploy {what}: {wf} run {url} concluded {conclusion or 'unknown'} for {shas[-1][:8]}")
        return EXIT_DEPLOY_FAILED
    log(f"deploy {what}: {wf} run {url} deployed {shas[-1][:8]}, {len(shas)} merge(s) of the wave")
    return 0


def wait_deploys(runner: Runner, wave: Wave, fetch, *, timeout: float, interval: float = 30, files_of=None,
                 deploy_run=None) -> int:
    """Once per deployed service the wave touched: wait until its running commit contains every merge of the wave
    that touched it, then (S300) until the service's deploy run for that commit concluded success and the health still
    serves the merges (confirm_deploy_run). One --deploy-timeout budget per service covers both waits."""
    deploy_run = deploy_run or find_deploy_run
    worst = 0
    plan = deploy_plan(runner, wave, files_of)
    for svc, shas in sorted(plan.items(), key=lambda kv: (kv[0].repo, kv[0].name)):
        repo, url, what = svc.repo, svc.url, f"{svc.repo} {svc.name}"
        if not url:
            worst = max(worst, wait_deploy_run_only(runner, svc, shas, deploy_run, timeout=timeout, interval=interval))
            continue
        t0 = runner.now()
        while True:
            running = _read_running(svc, fetch, what)
            if _contains_all(runner, repo, shas, running):
                log(f"deploy {what}: {url} serves {running[:8]} (contains the wave's merges); checking its "
                    f"{svc.workflow.rsplit('/', 1)[-1]} run")
                worst = max(worst, confirm_deploy_run(runner, svc, shas, running, fetch, deploy_run, t0=t0,
                                                      timeout=timeout, interval=interval))
                break
            if runner.now() - t0 >= timeout:
                log(f"ERROR deploy {what}: {url} still {running[:8] or 'unknown'} after {int(timeout)}s, not "
                    f"{', '.join(s[:8] for s in shas)} (check the {svc.workflow} run of {repo})")
                worst = max(worst, 5)
                break
            runner.sleep(interval)
    return worst


def help_epilog() -> str:
    """--help shows the examples, the target forms (incl. '@after=<Repo>#<pr>') and the per-PR lock rule."""
    parts = (__doc__ or "").split("\n\n")
    keep = [p for p in parts[1:] if p.lstrip().startswith(("tools/github/", "Targets (", "One run per PR",
                                                            "After the wave", "Preflight ("))]
    return "\n\n".join(keep)


def main(argv: list[str] | None = None, runner: Runner | None = None, apply_fn=None,
         fetch=ship_copy_apply.fetch_ready, restack=update_stacked_branch, rerun=rerun_failed_checks,
         deploy_run=find_deploy_run, cleanup=None, host=None, job_probe=read_job_table,
         mig_check=check_migration_numbers) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=help_epilog(),
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="+", help="<Repo>#<pr>[>apply:<owner>/<NNN>,...][@after=<owner>/<NNN>|"
                                               "<Repo>#<pr>,...] (forms below)")
    ap.add_argument("--wait-deploy", action="store_true",
                    help="at the end, wait once per deployed service: health serves the merges, then its deploy run "
                         "concluded success (failed / cancelled / rolled back: exit 6)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan, touch nothing")
    ap.add_argument("--check-only", action="store_true", help="gate every PR, merge and apply nothing")
    ap.add_argument("--allow-deletes", action="store_true",
                    help="accept deletions in EVERY PR of the wave (prefer '<Repo>#<pr>@allow-deletes=<paths>')")
    ap.add_argument("--keep-worktrees", action="store_true",
                    help="keep the lane worktrees of merged PRs (default: remove the clean ones, S309 T2)")
    ap.add_argument("--timeout", type=float, default=2400, help="max seconds to wait for a PR's checks")
    ap.add_argument("--interval", type=float, default=60, help="seconds between check reads (min 30)")
    ap.add_argument("--queue-timeout", type=float, default=5400, help="max seconds in the merge queue")
    ap.add_argument("--deploy-timeout", type=float, default=1800, help="max seconds per app for --wait-deploy")
    ap.add_argument("--wait-idle", type=int, default=0, metavar="N",
                    help="an apply held by busy job tables (exit 7) is re-dispatched up to N times, "
                         "--wait-idle-interval apart (default 0: report the hold and stop that chain)")
    ap.add_argument("--wait-idle-interval", type=float, default=IDLE_INTERVAL, help=argparse.SUPPRESS)
    ap.add_argument(ship_deploy.ALLOW_FLAG, dest="allow_running_exec", action="store_true",
                    help="merge CIS api/worker PRs although an ECS exec script runs there (tech lead's call, logged)")
    ap.add_argument("--min-session-minutes", type=int, default=MIN_SESSION_MINUTES,
                    help=f"preflight: refuse the wave when the acc2 session ends sooner (default {MIN_SESSION_MINUTES})")
    ap.add_argument("--min-mem-gib", type=float, default=MIN_MEM_GIB,
                    help=f"preflight: refuse the wave when MemAvailable is lower (default {MIN_MEM_GIB:g})")
    ap.add_argument(OVERRIDE_FLAG, dest="override_preflight", default="", metavar="REASON",
                    help="start the wave although the preflight refused it (each problem and the reason are printed "
                         "in the wave report and logged)")
    ap.add_argument("--renumber", action="store_true",
                    help="a PR whose migration number moved (main or the wave took it, or a NEXT_<owner> placeholder): "
                         "renumber it with mig_number.py, push as the App, move its '>apply:' / '@after=' keys")
    ap.add_argument("--job-wait", type=int, default=JOB_WAIT, metavar="N",
                    help=f"a backend PR whose job table is busy right before its merge: re-read up to N times, "
                         f"5 min apart, then hold it (exit 7; default {JOB_WAIT})")
    ap.add_argument("--job-wait-interval", type=float, default=JOB_INTERVAL, help=argparse.SUPPRESS)
    ap.add_argument("--cred-wait", type=float, default=CRED_WAIT_MINUTES, metavar="MIN",
                    help=f"after an AWS credential failure (sign-in over, as-app.sh cannot read the App key), wait up "
                         f"to MIN minutes for the CLI credentials to work again, then retry that PR or apply once "
                         f"(default {CRED_WAIT_MINUTES}; 0: fail at once as before)")
    ap.add_argument("--cred-wait-interval", type=float, default=CRED_POLL_INTERVAL, help=argparse.SUPPRESS)
    ap.add_argument(JOBS_OVERRIDE_FLAG, dest="override_jobs", default="", metavar="REASON",
                    help="merge backend PRs although their job table is busy or unreadable (the tech lead's call, "
                         "logged)")
    a = ap.parse_args(argv)
    if a.job_wait < 0:
        print("ERROR --job-wait must be 0 or more", file=sys.stderr)
        return 2
    if JOBS_OVERRIDE_FLAG in (argv if argv is not None else sys.argv[1:]) and not a.override_jobs.strip():
        print(f"ERROR {JOBS_OVERRIDE_FLAG} needs a reason", file=sys.stderr)
        return 2
    if a.wait_idle < 0:
        print("ERROR --wait-idle must be 0 or more", file=sys.stderr)
        return 2
    if a.cred_wait < 0:
        print("ERROR --cred-wait must be 0 or more", file=sys.stderr)
        return 2
    if OVERRIDE_FLAG in (argv if argv is not None else sys.argv[1:]) and not a.override_preflight.strip():
        print(f"ERROR {OVERRIDE_FLAG} needs a reason", file=sys.stderr)
        return 2
    if runner is None and not os.environ.get("AA_GITLEAKS"):
        # S282: a merge push runs the repo's pre-push gitleaks; pick the binary the root resolver finds (the mise
        # install of the CI pin when the shim has no version) so the hook does not fail on the shim.
        found = gitleaks_resolve.resolve()
        if found.path:
            os.environ["AA_GITLEAKS"] = found.path
    runner = runner or Runner()
    try:
        items = parse_items(a.targets)
    except ShipError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return e.code
    log("PLAN")
    for line in plan_lines(items):
        log(f"  {line}")
    if a.dry_run:
        return 0
    locks: list[int] = []
    try:
        if not a.check_only:
            locks = acquire_pr_locks(items, list(argv if argv is not None else sys.argv[1:]))
        check_holds(items, fetch)
        check_pr_holds(runner, items)
        # AA-1287: --check-only merges and pushes nothing, so it needs neither the session nor the memory
        pf = None if a.check_only else run_preflight(runner, items, min_session=a.min_session_minutes,
                                                     min_mem=a.min_mem_gib, override=a.override_preflight.strip(),
                                                     host=host)
        # AA-1425 F: migration numbers are assigned at ship (refused, or renumbered with --renumber)
        renumbered = mig_check(runner, items, renumber=a.renumber and not a.check_only) if mig_check else {}
    except ShipError as e:
        release_pr_locks(locks)
        log(f"ERROR {e}")
        return e.code
    try:
        return _run(a, runner, items, apply_fn, fetch, restack, rerun, deploy_run, cleanup or clean_lane_worktrees,
                    pf=pf, job_probe=job_probe, renumbered=renumbered)
    finally:
        release_pr_locks(locks)


def clean_lane_worktrees(runner: Runner, wave: "Wave") -> list[str]:
    """S309 T2: remove the clean lane worktree of every PR the wave merged (lane_worktrees.remove_for_pr). A repo with
    no local clone is skipped; nothing here fails the wave."""
    lines: list[str] = []
    for it in wave.items:
        if not wave.merged_sha.get(it.tag) or wave.results.get(it.tag, (4,))[0] != 0:
            continue
        co = local_checkout(it.repo)
        if not (Path(co) / ".git").exists():
            continue
        try:
            lines += lane_worktrees.remove_for_pr(runner, it.repo, co, pr_view(runner, it.repo, it.n))
        except Exception as e:  # noqa: BLE001 - cleanup is best effort, the merge already happened
            lines.append(f"WARN {it.tag}: lane worktree not cleaned ({type(e).__name__}: {e})")
    return lines


def _run(a, runner: Runner, items: list[Item], apply_fn, fetch, restack, rerun, deploy_run=find_deploy_run,
         cleanup=clean_lane_worktrees, pf: Preflight | None = None, job_probe=None,
         renumbered: dict[str, str] | None = None) -> int:
    if not a.check_only:
        warn_mfa(runner)
    if apply_fn is None:
        def apply_fn(owner: str, nnn: str) -> tuple[int, str]:
            report: dict = {}
            rc = ship_copy_apply.main([owner, nnn], runner=runner, fetch=fetch, report=report)
            return rc, str(report.get("held") or ""), str(report.get("error") or "")
    wave = Wave(runner, items, apply_fn=apply_fn, fetch=fetch, check_only=a.check_only, restack=restack,
                merge_kw={"timeout": a.timeout, "interval": max(30.0, a.interval), "allow_deletes": a.allow_deletes,
                          "queue_timeout": a.queue_timeout, "allow_running_exec": a.allow_running_exec},
                wait_idle=a.wait_idle, idle_interval=a.wait_idle_interval, rerun=rerun,
                job_probe=None if a.check_only else job_probe, job_wait=a.job_wait,
                job_interval=a.job_wait_interval, job_override=a.override_jobs.strip(),
                cred_wait=a.cred_wait * 60, cred_interval=a.cred_wait_interval)
    wave.second_pass.update(renumbered or {})
    wave.run()
    codes: list[int] = []
    if a.wait_deploy and not a.check_only:
        codes.append(wait_deploys(runner, wave, fetch, timeout=a.deploy_timeout, deploy_run=deploy_run))
    if not a.check_only and not a.keep_worktrees and cleanup:
        for line in cleanup(runner, wave):
            log(line)
    log("SUMMARY")
    if not a.check_only:
        wave.warn_exec_runs()  # runs started since the last backend merge (each named once)
    for run in sorted(wave.exec_warned):
        log(f"  WARN ECS exec run started after the wave began: {run}")
    for it in items:
        code, msg = wave.results.get(it.tag, (4, "not run"))
        log(f"  {it.tag}: {'ok' if code == 0 else 'held' if code == EXIT_HELD else f'exit {code}'} - {msg}")
        codes.append(code)
    for line in wave.cred_retries:
        log(f"  credential wait: {line}")
    for k in sorted(wave.apply_ok):
        if any(k in it.applies for it in items):
            state = "applied" if wave.apply_ok[k] else f"HELD ({wave.held[k]})" if k in wave.held else "NOT applied"
            log(f"  apply {k[0]}/{k[1]}: {state}")
    if pf is not None:
        if pf.override:
            log(f"  preflight OVERRIDDEN ({pf.override}): {'; '.join(pf.problems)}")
        else:
            log("  preflight: passed (session, memory, no red check before queueing)")
        for line in first_pass_lines(wave, pf.merged_at_start):
            log(f"  {line}")
    worst = final_exit(codes)
    if wave.held or any(c == EXIT_HELD for c, _ in wave.results.values()):
        log(f"RESUME: the wave is held, not failed (exit {EXIT_HELD}): once every job table is idle (no recompute or "
            f"other job queued/running, no open rerun wave), run the same ship_wave.py command again (merged PRs are "
            f"kept, registered migrations are not dispatched again), or add --wait-idle N")
    log(json.dumps({"exit": worst}))
    return worst


if __name__ == "__main__":
    sys.exit(main())
