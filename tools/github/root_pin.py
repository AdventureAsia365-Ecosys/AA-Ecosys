#!/usr/bin/env python3
"""Root pin of the app repos' change guard and Spec trace (AA-1136, S302). Stdlib + local git only, no network
but one `git fetch` of the root checkout (skipped with --no-fetch).

Five repos (AA-CIS-App, AA-Booking, AA-Partner, AA-TripPlanner-Web, AA-CIS-Infra) pin the root repo AA-Ecosys in two
workflow files that must move together:

  * .github/workflows/spec-trace.yml   `uses: AdventureAsia365-Ecosys/AA-Ecosys/.github/workflows/spec-trace.yml@<sha>
                                        # vYYYY.MM.DD` and `tools-ref: <sha>`
  * .github/workflows/change-guard.yml the `ref: <sha>` of the step that checks out
                                        `repository: AdventureAsia365-Ecosys/AA-Ecosys` (tools/sync/change_guard.py)

The pin must be a commit ON the root default branch. The root repo squash-merges, so the head commit of a root PR
never reaches master: a child pinned to it cannot resolve the reusable `uses:` (Spec trace errors) and its change
guard checkout fails (the guard then passes with a warning, i.e. silently does nothing). S302 review finding.
So the order is always: merge the root PR, then pin the children to its squash commit.

    # after the root PR merged: rewrite the pins in each child worktree and commit there
    python3 tools/github/root_pin.py set <master sha> --root . --repo-dir <child worktree> [--repo-dir ...] \\
        --commit --refs AA-1136 [--trailer 'Co-Authored-By: ...']
    # before pushing child branches: every pin is one commit, on origin/master, carrying the files it needs
    python3 tools/github/root_pin.py check --root . --repo-dir <child worktree> [--repo-dir ...]

`set` and `check` refuse a commit that is not an ancestor of `origin/master` in --root, or that lacks a --needs path
(default: tools/sync/change_guard.py and .github/workflows/spec-trace.yml). `check` also refuses pins that differ
between the given repos. Exit: 0 ok | 1 a refused pin (each reason printed) | 2 a usage or git error.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT_REPO = "AdventureAsia365-Ecosys/AA-Ecosys"
DEFAULT_BRANCH = "origin/master"
DEFAULT_NEEDS = ("tools/sync/change_guard.py", ".github/workflows/spec-trace.yml")
SPEC_TRACE = ".github/workflows/spec-trace.yml"
CHANGE_GUARD = ".github/workflows/change-guard.yml"

SHA = r"[0-9a-f]{40}"
USES = re.compile(rf"(uses:\s*{re.escape(ROOT_REPO)}/\.github/workflows/spec-trace\.yml@)({SHA})(\s*#\s*v)(\d{{4}}\.\d{{2}}\.\d{{2}})")
TOOLS_REF = re.compile(rf"(\btools-ref:\s*)({SHA})\b")
CHECKOUT_REF = re.compile(rf"(repository:\s*{re.escape(ROOT_REPO)}\s*\n\s*ref:\s*)({SHA})\b")


class PinError(Exception):
    """A usage or git problem (exit 2)."""


def git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise PinError(f"git {' '.join(args)}: {r.stderr.strip() or r.returncode}")
    return r.stdout.strip()


def git_ok(root: Path, *args: str) -> bool:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True).returncode == 0


def read_pins(repo_dir: Path) -> dict[str, list[str]]:
    """{file: [sha, ...]} of the root pins in one child repo; a missing file or pin is an empty list."""
    out: dict[str, list[str]] = {}
    for rel, patterns in ((SPEC_TRACE, (USES, TOOLS_REF)), (CHANGE_GUARD, (CHECKOUT_REF,))):
        path = repo_dir / rel
        text = path.read_text() if path.is_file() else ""
        out[rel] = [m.group(2) for p in patterns for m in p.finditer(text)]
    return out


def verify_root_commit(root: Path, sha: str, needs: tuple[str, ...], branch: str = DEFAULT_BRANCH) -> list[str]:
    """Reasons the commit cannot be a pin (empty = fine)."""
    if not git_ok(root, "cat-file", "-e", f"{sha}^{{commit}}"):
        return [f"{sha[:12]} is not a commit in {root} (fetch it, or it does not exist)"]
    reasons = []
    if not git_ok(root, "merge-base", "--is-ancestor", sha, branch):
        reasons.append(f"{sha[:12]} is not on {branch}: pin the squash commit of the merged root PR, never a PR head")
    for path in needs:
        if not git_ok(root, "cat-file", "-e", f"{sha}:{path}"):
            reasons.append(f"{sha[:12]} has no {path}")
    return reasons


def rewrite(repo_dir: Path, sha: str, date: str) -> list[str]:
    """Point every root pin of one repo at `sha`; return the files changed. Refuses unless each file has its pins."""
    expected = {SPEC_TRACE: ((USES, 1), (TOOLS_REF, 1)), CHANGE_GUARD: ((CHECKOUT_REF, 1),)}
    new_text: dict[str, str] = {}
    for rel, patterns in expected.items():
        path = repo_dir / rel
        if not path.is_file():
            raise PinError(f"{repo_dir}: {rel} not found")
        text = path.read_text()
        for pattern, count in patterns:
            found = len(pattern.findall(text))
            if found != count:
                raise PinError(f"{repo_dir}/{rel}: expected {count} root pin(s) for {pattern.pattern[:40]}..., found {found}")
        text = USES.sub(lambda m: f"{m.group(1)}{sha}{m.group(3)}{date}", text)
        text = TOOLS_REF.sub(lambda m: f"{m.group(1)}{sha}", text)
        text = CHECKOUT_REF.sub(lambda m: f"{m.group(1)}{sha}", text)
        new_text[rel] = text
    changed = []
    for rel, text in new_text.items():
        path = repo_dir / rel
        if path.read_text() != text:
            path.write_text(text)
            changed.append(rel)
    return changed


def commit(repo_dir: Path, files: list[str], sha: str, refs: str, trailers: list[str]) -> None:
    message = f"chore: pin change guard and spec trace to AA-Ecosys master {sha[:12]}\n\nRefs {refs}\n"
    if trailers:
        message += "\n" + "\n".join(trailers) + "\n"
    git(repo_dir, "add", "--", *files)
    git(repo_dir, "commit", "--quiet", "-m", message)


def cmd_set(args: argparse.Namespace) -> int:
    root = Path(args.root)
    if not args.no_fetch:
        git(root, "fetch", "--quiet", "origin", "master")
    if not re.fullmatch(r"[0-9a-f]{7,40}", args.sha):
        print(f"refused: {args.sha} is not a commit SHA (a branch or tag name moves; pin the commit)")
        return 1
    try:
        sha = git(root, "rev-parse", "--verify", "--quiet", f"{args.sha}^{{commit}}")
    except PinError:
        print(f"refused: {args.sha} does not name a commit in {root} (fetch it, or it does not exist)")
        return 1
    reasons = verify_root_commit(root, sha, tuple(args.needs or DEFAULT_NEEDS), args.branch)
    if reasons:
        for r in reasons:
            print(f"refused: {r}")
        return 1
    date = git(root, "show", "-s", "--format=%cd", "--date=format:%Y.%m.%d", sha)
    for d in args.repo_dir:
        repo_dir = Path(d)
        changed = rewrite(repo_dir, sha, date)
        if changed and args.commit:
            commit(repo_dir, changed, sha, args.refs, args.trailer or [])
        print(f"{repo_dir}: {'pinned ' + sha[:12] + ' (' + ', '.join(changed) + ')' if changed else 'already on ' + sha[:12]}"
              f"{' and committed' if changed and args.commit else ''}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root)
    if not args.no_fetch:
        git(root, "fetch", "--quiet", "origin", "master")
    needs = tuple(args.needs or DEFAULT_NEEDS)
    problems: list[str] = []
    seen: dict[str, list[str]] = {}
    for d in args.repo_dir:
        pins = read_pins(Path(d))
        for rel, shas in pins.items():
            if not shas:
                problems.append(f"{d}/{rel}: no root pin found")
            for s in shas:
                seen.setdefault(s, []).append(f"{d}/{rel}")
    if len(seen) > 1:
        problems.append("the repos pin different root commits: " + "; ".join(f"{s[:12]} in {len(w)} place(s)" for s, w in seen.items()))
    for s in seen:
        problems.extend(verify_root_commit(root, s, needs, args.branch))
    for p in problems:
        print(f"refused: {p}")
    if not problems:
        print(f"ok: {len(args.repo_dir)} repo(s) pin {next(iter(seen))[:12]} on {args.branch}")
    return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("set", "check"):
        p = sub.add_parser(name)
        if name == "set":
            p.add_argument("sha", help="the root commit (the squash commit of the merged root PR)")
            p.add_argument("--commit", action="store_true", help="commit the change in each repo dir")
            p.add_argument("--refs", default="", help="issue ids for the commit's Refs line, e.g. AA-1136")
            p.add_argument("--trailer", action="append", help="a trailer line for the commit message")
        p.add_argument("--root", default=".", help="a checkout of AA-Ecosys (its origin/master is the reference)")
        p.add_argument("--repo-dir", action="append", required=True, help="a child repo checkout or worktree")
        p.add_argument("--needs", action="append", help="a path the pinned commit must contain (repeatable)")
        p.add_argument("--branch", default=DEFAULT_BRANCH, help=argparse.SUPPRESS)
        p.add_argument("--no-fetch", action="store_true", help="do not fetch origin master first")
    args = ap.parse_args(argv)
    if args.cmd == "set" and args.commit and not args.refs:
        ap.error("--commit needs --refs (the commit message carries a Refs line)")
    try:
        return cmd_set(args) if args.cmd == "set" else cmd_check(args)
    except PinError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
