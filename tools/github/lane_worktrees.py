"""Lane worktrees whose PR has merged: find them and remove them (S309 decision T2, lane RAM).

A lane works in `.tmp-session/wt/<session>-<key>-<repo>[-<detail>]` (tools/workflows/lane.js). Once its PR merged, the
worktree only costs disk (node_modules, .venv) and editor file watching: S309 had 45 lane folders (23 GB) and the lane
RAM gate refused new lanes twice. Two callers:

- the wave tool removes the lane worktree of every PR it merged (`--keep-worktrees` skips it);
- `tools/github/wt_clean.py` lists every worktree under `.tmp-session/wt/` with its PR state and removes the merged
  ones (dry run by default, `--apply`).

A worktree is removed only when ALL of these hold, else it is kept and the reason printed:
  1. it lives under `.tmp-session/wt/` (never a main checkout) and has a branch checked out (not detached);
  2. a PR of that branch is MERGED and none is OPEN (`gh pr list --head <branch> --state all`);
  3. its HEAD is the merged PR head, or an ancestor of it (no local commit after the merge would be lost);
  4. `git status --porcelain` is empty (untracked files count) and no merge / rebase is in progress;
  5. no PASS UAT take is waiting to be packaged and uploaded (tools/uat/check_takes_uploaded.py, hook rule UAT-1).
Removal is `git worktree remove <path>` without --force (git refuses a dirty tree a second time); the branch is kept
(a squash-merged branch is not "merged" for `git branch -d`, and -D is the tech lead's call). Holds no secrets.
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from ship_common import ROOT, Runner, ShipError, gh_json, slug

TMP_WT = ROOT / ".tmp-session" / "wt"
# lane.js names a lane worktree <session>-<key>-<repo>[-<detail>], session lowercase (s309-l21-accel-tooling-root).
LANE_NAME = re.compile(r"^s\d+-[a-z0-9][a-z0-9._-]*$")
UAT_TOOLS = Path(__file__).resolve().parents[1] / "uat"


@dataclass
class Worktree:
    path: str
    branch: str  # '' when detached
    head: str


@dataclass
class Verdict:
    wt: Worktree
    remove: bool
    reason: str
    pr: str = ""  # '#<n> MERGED' etc., for the listing


def _git(runner: Runner, where, *args: str, timeout: float = 120):
    return runner.run(["git", "-C", str(where), *args], timeout=timeout)


def list_worktrees(runner: Runner, co) -> list[Worktree]:
    """The linked worktrees of the clone `co` (the main checkout itself is never listed)."""
    r = _git(runner, co, "worktree", "list", "--porcelain")
    if not r.ok:
        raise ShipError(f"cannot list the worktrees of {co}: {r.last_line()}", 2)
    out: list[Worktree] = []
    main = os.path.realpath(str(co))
    for block in r.out.replace("\r", "").split("\n\n"):
        fields: dict[str, str] = {}
        for line in block.splitlines():
            k, _, v = line.partition(" ")
            fields[k] = v
        path = fields.get("worktree", "")
        if not path or os.path.realpath(path) == main or "bare" in fields:
            continue
        br = fields.get("branch", "")
        out.append(Worktree(path, br[len("refs/heads/"):] if br.startswith("refs/heads/") else "",
                            fields.get("HEAD", "")))
    return out


def under_tmp(path: str, tmp_root: Path | None = None) -> bool:
    root = os.path.realpath(str(tmp_root or TMP_WT))
    p = os.path.realpath(path)
    return p != root and p.startswith(root + os.sep)


def prs_of_branch(runner: Runner, repo: str, branch: str) -> list[dict]:
    data = gh_json(runner, ["gh", "pr", "list", "-R", slug(repo), "--head", branch, "--state", "all", "--json",
                            "number,state,headRefOid"])
    return [d for d in data if isinstance(d, dict)] if isinstance(data, list) else []


def _busy(runner: Runner, path: str) -> bool:
    for name in ("MERGE_HEAD", "rebase-merge", "rebase-apply"):
        p = _git(runner, path, "rev-parse", "--git-path", name).out.strip()
        if p and not os.path.isabs(p):
            p = os.path.join(path, p)
        if p and os.path.exists(p):
            return True
    return False


def pending_uat_takes(path: str) -> list[str]:
    """PASS UAT takes of the worktree not yet packaged + uploaded (hook rule UAT-1). An unreadable checker counts as
    one pending take: the worktree is then kept."""
    try:
        if str(UAT_TOOLS) not in sys.path:
            sys.path.insert(0, str(UAT_TOOLS))
        import check_takes_uploaded as ctu  # noqa: PLC0415
        uat = ctu.uat_dir(Path(path))
        if not (uat / "out").is_dir():
            return []
        return [t.line() for t in ctu.pending_takes(uat)]
    except Exception as e:  # noqa: BLE001 - keep the worktree when the check cannot run
        return [f"UAT take check failed ({type(e).__name__})"]


def assess(runner: Runner, repo: str, wt: Worktree, prs: list[dict] | None = None, *,
           tmp_root: Path | None = None) -> Verdict:
    """May this worktree go? `prs` (the PRs of its branch) is read from GitHub when not given."""
    if not under_tmp(wt.path, tmp_root):
        return Verdict(wt, False, "not under .tmp-session/wt/")
    if not wt.branch:
        return Verdict(wt, False, "detached HEAD (no branch, no PR)")
    if not os.path.isdir(wt.path):
        return Verdict(wt, False, "folder missing (git worktree prune clears the entry)")
    try:
        prs = prs_of_branch(runner, repo, wt.branch) if prs is None else prs
    except ShipError as e:
        return Verdict(wt, False, f"PR state unreadable ({e})")
    if not prs:
        return Verdict(wt, False, "no PR for this branch")
    opened = [p for p in prs if str(p.get("state")).upper() == "OPEN"]
    if opened:
        return Verdict(wt, False, f"PR #{opened[0].get('number')} is open", f"#{opened[0].get('number')} OPEN")
    merged = [p for p in prs if str(p.get("state")).upper() == "MERGED"]
    if not merged:
        return Verdict(wt, False, f"PR #{prs[0].get('number')} closed, not merged", f"#{prs[0].get('number')} CLOSED")
    tag = ", ".join(f"#{p.get('number')}" for p in merged) + " MERGED"
    heads = [str(p.get("headRefOid") or "") for p in merged]
    if wt.head not in heads and not any(
            h and _git(runner, wt.path, "merge-base", "--is-ancestor", wt.head, h).ok for h in heads):
        return Verdict(wt, False, f"HEAD {wt.head[:8]} is not the merged head "
                                  f"{', '.join(h[:8] for h in heads if h)} (local commits after the merge?)", tag)
    st = _git(runner, wt.path, "status", "--porcelain")
    if not st.ok:
        return Verdict(wt, False, f"git status failed ({st.last_line()})", tag)
    if st.out.strip():
        n = len([x for x in st.out.splitlines() if x.strip()])
        return Verdict(wt, False, f"not clean ({n} changed or untracked file(s))", tag)
    if _busy(runner, wt.path):
        return Verdict(wt, False, "a merge or rebase is in progress", tag)
    takes = pending_uat_takes(wt.path)
    if takes:
        return Verdict(wt, False, f"UAT take(s) not uploaded: {'; '.join(takes[:3])}", tag)
    return Verdict(wt, True, "clean and merged", tag)


def remove(runner: Runner, co, wt: Worktree) -> tuple[bool, str]:
    """`git worktree remove` without --force: git itself refuses a tree that turned dirty since the check."""
    r = _git(runner, co, "worktree", "remove", wt.path, timeout=600)
    return r.ok, ("" if r.ok else r.last_line())


def remove_for_pr(runner: Runner, repo: str, co, pr: dict, *, tmp_root: Path | None = None) -> list[str]:
    """After the wave merged `pr` (a `gh pr view` dict): remove the lane worktree that has its head branch checked out
    (name <session>-<key>-*, under .tmp-session/wt/). Return the log lines; never raises (a failed removal is a line,
    not a failed wave)."""
    tag = f"{repo}#{pr.get('number')}"
    branch = str(pr.get("headRefName") or "")
    if str(pr.get("state")).upper() != "MERGED" or not branch:
        return []
    try:
        wts = [w for w in list_worktrees(runner, co) if w.branch == branch
               and LANE_NAME.match(os.path.basename(w.path.rstrip("/")))]
    except ShipError as e:
        return [f"WARN {tag}: lane worktree not cleaned ({e})"]
    lines = []
    for wt in wts:
        v = assess(runner, repo, wt, [{"number": pr.get("number"), "state": "MERGED",
                                       "headRefOid": pr.get("headRefOid")}], tmp_root=tmp_root)
        if not v.remove:
            lines.append(f"{tag}: lane worktree {wt.path} kept: {v.reason}")
            continue
        ok, why = remove(runner, co, wt)
        lines.append(f"{tag}: removed lane worktree {wt.path} (branch {branch}, PR merged)" if ok
                     else f"WARN {tag}: git worktree remove {wt.path} failed: {why}")
    return lines


def scan(runner: Runner, clones: dict[str, Path], *, tmp_root: Path | None = None) -> list[tuple[str, Path, Verdict]]:
    """Every worktree under .tmp-session/wt/ of every clone {repo: path}, with its verdict."""
    out = []
    for repo, co in clones.items():
        if not (Path(co) / ".git").exists():
            continue
        for wt in list_worktrees(runner, co):
            if not under_tmp(wt.path, tmp_root):
                continue
            out.append((repo, Path(co), assess(runner, repo, wt, tmp_root=tmp_root)))
    return out


def as_json(rows: list[tuple[str, Path, Verdict]]) -> str:
    return json.dumps([{"repo": repo, "path": v.wt.path, "branch": v.wt.branch, "pr": v.pr, "remove": v.remove,
                        "reason": v.reason} for repo, _, v in rows], indent=1)


__all__ = ["TMP_WT", "LANE_NAME", "Worktree", "Verdict", "list_worktrees", "under_tmp", "prs_of_branch", "assess",
           "remove", "remove_for_pr", "scan", "as_json"]
