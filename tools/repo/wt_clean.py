#!/usr/bin/env python3
"""List and remove the lane worktrees whose PR has merged (S309 decision T2: free RAM, disk and editor watches).

    python3 tools/repo/wt_clean.py                 # dry run: every worktree under .tmp-session/wt/, PR state, verdict
    python3 tools/repo/wt_clean.py --apply         # remove the ones marked "remove"
    python3 tools/repo/wt_clean.py --repo cis --json

Reads the worktrees of the root checkout and of every child clone (apps/*, infra/AA-CIS-Infra), keeps only those under
`.tmp-session/wt/`, and asks GitHub (read-only `gh pr list --head <branch> --state all`) for the PR of each branch. A
worktree is removed only when its PR is MERGED (none OPEN), its HEAD is the merged head (or an ancestor), `git status`
is empty (untracked files count), no merge / rebase is in progress, and no PASS UAT take waits for its upload; the rules
and the reason texts live in tools/github/lane_worktrees.py (the wave tool uses the same module after each merge).
Removal is `git worktree remove` without --force, followed by `git worktree prune`; branches are kept.

Exit: 0 done (dry run, or every removal went through) | 1 a removal failed | 2 usage or an unreadable clone.
Holds no secrets; writes nothing outside the worktrees it removes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "github"))

import lane_worktrees as lw  # noqa: E402
from ship_common import LOCAL_DIRS, Runner, ShipError, local_checkout, normalize_repo  # noqa: E402


def clones(only: list[str] | None = None) -> dict[str, Path]:
    names = [normalize_repo(x) for x in only] if only else list(LOCAL_DIRS)
    return {r: local_checkout(r) for r in names}


def render(rows) -> list[str]:
    lines = []
    for repo, _, v in rows:
        mark = "remove" if v.remove else "keep  "
        lines.append(f"{mark} {repo:<18} {v.wt.path}  [{v.wt.branch or 'detached'}] {v.pr or '-'}: {v.reason}")
    return lines


def main(argv: list[str] | None = None, runner: Runner | None = None, tmp_root: Path | None = None,
         repo_dirs: dict[str, Path] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--apply", action="store_true", help="remove the worktrees marked remove (default: dry run)")
    ap.add_argument("--repo", action="append", metavar="REPO",
                    help="only this repo (alias root, cis, booking, partner, tp, infra, website); repeatable")
    ap.add_argument("--json", action="store_true", help="print the listing as JSON")
    a = ap.parse_args(argv)
    runner = runner or Runner()
    try:
        dirs = repo_dirs if repo_dirs is not None else clones(a.repo)
        rows = lw.scan(runner, dirs, tmp_root=tmp_root)
    except ShipError as e:
        print(f"ERROR {e}", file=sys.stderr)
        return 2
    if a.json:
        print(lw.as_json(rows))
    else:
        for line in render(rows):
            print(line)
    todo = [(repo, co, v) for repo, co, v in rows if v.remove]
    print(f"{len(rows)} worktree(s) under .tmp-session/wt/, {len(todo)} to remove"
          + ("" if a.apply else " (dry run: add --apply)"))
    if not a.apply:
        return 0
    failed = 0
    pruned: set[Path] = set()
    for repo, co, v in todo:
        ok, why = lw.remove(runner, co, v.wt)
        if ok:
            print(f"removed {v.wt.path} ({repo}, branch {v.wt.branch}, {v.pr})")
            pruned.add(co)
        else:
            failed += 1
            print(f"ERROR git worktree remove {v.wt.path}: {why}", file=sys.stderr)
    for co in sorted(pruned):
        runner.run(["git", "-C", str(co), "worktree", "prune"], timeout=120)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
