#!/usr/bin/env python3
"""Push lane branches and open their PRs from a lane workflow journal (AA-1032, skill aa-session parallel-lanes).

    tools/github/ship_open_prs.py wf_85982363-f71                  # a run id: its journal.jsonl is looked up
    tools/github/ship_open_prs.py <path>/journal.jsonl --only Infra --extra-refs AA-1032
    tools/github/ship_open_prs.py wf_85982363-f71 --dry-run        # validate and print, push nothing
    tools/github/ship_open_prs.py wf_85982363-f71 --refs AA-1024   # a body with no Refs line gets one as line 1

The journal of a tools/workflows/lane.js run holds one {"type": "result", "result": {...}} line per agent. The PRs
are the prs[] of the LAST result whose prs[] has full PR entries (repo, branch, worktree, pr_title: the fix pass
replaces the implement pass; the Prep stage's prs[] of changed files is skipped, the S313 bug), in merge order, with
the lane's title and body as given. Since AA-1425 B a lane writes its full detail to
.tmp-session/<session>/lane-<key>-detail.json and its Record result names that file (detail_file). The journal's last
full prs[] stays the source of every PR field (title, body, branch, ready); the detail file only adds changed files,
and only when its Record result says written=true, its character count matches and its PRs carry the journal's titles
and bodies (a file left from an earlier run of the lane key, or an LLM copy that differs, is ignored with a warning).
The argument may also be the detail file itself (the orchestrator's choice). Old journals work as before.
A final result with ready=false is refused unless --allow-not-ready.

Every PR is checked before anything is pushed (all or nothing): the worktree exists, the branch exists locally and is
ahead of origin/<base>, no rebase in progress and no modified tracked file (lesson S254), the title is a conventional
one without an issue id (Linear reads "fix: AA-123" as a closing phrase, lesson S246), the body has "Refs AA-<n>",
no Fixes/Closes phrase and no issue id that the Refs line does not name, file paths aside (Linear links every id it
sees in a PR body and its Git automation moved such issues to Done on merge; AA-1024 G11, lessons S243-S246), and the repo's pre-push hook is installed when it ships one (core.hooksPath=.githooks, so the
push runs the repo's checks; AA-1024 l22), and gitleaks v8.30.1 (the CI pin) finds nothing in origin/<base>..<branch>
with the base's .gitleaks.toml (AA-1024 G14; AA_SKIP_GITLEAKS=1 skips it with a warning; the binary comes from
gitleaks_resolve.py: AA_GITLEAKS, then .tmp-session/gitleaks-8301/, then PATH, a candidate whose `gitleaks version`
fails, such as a mise shim with no version set, is skipped: S281). Files the branch deletes are listed as a warning
(merge gate refuses them). A migration-only PR (prs[] entry `"migration_only": true`, a body line `applies:
<owner>/<NNN>`, or a diff of migration files and notes only) also gets migration_only.py (GRD-18, S310): the repo's
Migration preflight with the pinned AA-CIS-Infra tools (and the classify replay with --classify-dsn), and a refusal of
any expand file or settings seed in it, naming the file; the verdict is printed, --dry-run included.

The text checks read the body as it will be opened: after --refs (a body with no Refs line gets 'Refs AA-<n>[, ...]'
as its first line; on a body that has one, the ids join its list), --extra-refs (ids added to the Refs line) and the
attribution line. A body with no Refs line is refused with that hint (S294). project-template (public; its denylist
forbids issue ids) needs no Refs line and refuses any AA-<n> in the title or body instead; --refs / --extra-refs are
not applied there.

A branch that already has a MERGED PR is skipped with a message, before validation and push (S292: a second run after
part of a lane merged opened root #1000 and CIS #1683, duplicates of the merged PRs); a branch whose merged-PR lookup
fails is refused.

Then for each PR: push through the aa-agent App (no force), open the PR (or reuse an open PR of that branch), check
the author is the App, print the URL and the lane's live_steps. The Claude Code attribution line is appended when the
body lacks it.

Exit: 0 all opened | 2 usage / journal | 4 a PR failed validation, push or create. Orchestrator only. No secrets.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import tempfile
from pathlib import Path

import gitleaks_resolve
import migration_only
from ship_common import (
    AS_APP,
    ROOT,
    Runner,
    ShipError,
    default_branch,
    log,
    normalize_repo,
    slug,
)

ATTRIBUTION = "🤖 Generated with [Claude Code](https://claude.com/claude-code)"
# The types every pr-title.yml lists (no 'build': no workflow accepts it).
TITLE_RE = re.compile(r"^(feat|fix|chore|refactor|docs|test|perf|ci)(\([^)]+\))?!?: \S.*$")
ISSUE_RE = re.compile(r"\bAA-\d+\b")
# Same pattern as pr-title.yml's closing check (S272 review: 'This completes AA-1040.' passed here and failed CI).
CLOSING_RE = re.compile(r"(?<![0-9A-Za-z])(close[sd]?|closing|fix(e[sd])?|fixing|resolve[sd]?|resolving"
                        r"|complete[sd]?|completing)[\s:*_`\[(\-]*(?:(?:https?://)?linear\.app/\S*?/issue/)?AA-\d+", re.IGNORECASE)
REFS_RE = re.compile(r"^\s*Refs\s+AA-\d+\b.*$", re.MULTILINE)
# The Refs line: 'Refs AA-<n>[, AA-<m>...]' at the start of a line, then any free text ("Refs AA-1040 (EU AI Act Art.
# 50(2), root ADR 0019 d19)." in merged TripPlanner#223). Its ids are the leading list only; pr-title.yml uses the
# same pattern.
REFS_LEAD_RE = re.compile(r"^\s*Refs\s+(AA-\d+(?:\s*,\s*AA-\d+)*)\b")
# Public repos whose denylist forbids issue ids (the project kit template): no Refs line, no AA-<n> anywhere.
NO_ISSUE_ID_REPOS = frozenset({"project-template"})
# An issue id inside a file name (docs/implementation-notes/AA-1024-guards-rest.md) is a path, not a link to an issue.
PATH_ID_RE = re.compile(r"[\w./-]*\bAA-\d+[\w-]*\.(?:md|py|json|ya?ml|sh|js|mjs|ts|tsx|sql|txt|html|toml)\b")
JOURNAL_GLOBS = (
    "~/.claude/projects/*/*/subagents/workflows/{id}/journal.jsonl",
    "~/.claude/projects/*/subagents/workflows/{id}/journal.jsonl",
)


def find_journal(arg: str) -> Path:
    p = Path(arg).expanduser()
    if p.is_file():
        return p
    if re.fullmatch(r"wf_[A-Za-z0-9_-]+", arg):
        hits: list[str] = []
        for g in JOURNAL_GLOBS:
            hits.extend(glob.glob(os.path.expanduser(g.format(id=arg))))
        if hits:
            return Path(max(hits, key=os.path.getmtime))
    raise ShipError(f"no journal at '{arg}' (a journal.jsonl path or a workflow run id wf_...)", 2)


# A lane PR entry the tool can open (AA-1425, S313): the Prep stage of lane.js also returns prs[] (repo, branch,
# changed_files only); picking that one refused every PR with an empty title and worktree.
FULL_PR_KEYS = ("repo", "branch", "worktree", "pr_title")


def full_prs(prs: object) -> bool:
    return (isinstance(prs, list) and bool(prs)
            and all(isinstance(p, dict) and all(p.get(k) for k in FULL_PR_KEYS) for p in prs))


def read_detail(ref: str, chars: object = None) -> tuple[dict | None, str]:
    """A lane detail file (AA-1425 B: .tmp-session/<session>/lane-<key>-detail.json, relative paths from the workspace
    root) with a full prs[], or (None, why not). With chars (the Record result's count), the file must have exactly
    that many characters: lane.js counts the text it asked for the same way."""
    p = Path(ref).expanduser()
    if not p.is_absolute():
        p = ROOT / p
    try:
        text = p.read_text(encoding="utf-8")
        obj = json.loads(text)
    except (OSError, ValueError):
        return None, "missing or not JSON"
    if chars is not None and len(text) != chars:
        return None, f"{len(text)} characters, the Record result says {chars}"
    if not (isinstance(obj, dict) and full_prs(obj.get("prs"))):
        return None, "no full prs[]"
    return obj, ""


def detail_changed_files(rec: dict, prs: list[dict]) -> dict[tuple[str, str], list[str]]:
    """changed_files of each PR (repo, branch) from the detail file a Record result names, when that file can be
    trusted: the Record result says written=true, the file has the character count it reported, and every PR it lists
    with the journal's repo and branch has the journal's pr_title and pr_body. Anything else is ignored with a warning
    (lane.js itself returns the detail inline then; a file left from an earlier run of the same lane key, or a copy the
    Record agent changed, must never become the PR text)."""
    ref = rec["detail_file"].strip()
    chars = rec.get("chars")
    if rec.get("written") is not True or not isinstance(chars, (int, float)) or isinstance(chars, bool):
        log(f"WARN the lane detail file {ref} was not written as given (written={rec.get('written')!r}); ignored")
        return {}
    detail, why = read_detail(ref, chars)
    if detail is None:
        log(f"WARN the lane detail file {ref} is ignored: {why}")
        return {}
    own = {(str(p.get("repo")), str(p.get("branch"))): p for p in prs}
    out: dict[tuple[str, str], list[str]] = {}
    for d in detail["prs"]:
        key = (str(d.get("repo")), str(d.get("branch")))
        p = own.get(key)
        if p is None or d.get("pr_title") != p.get("pr_title") or d.get("pr_body") != p.get("pr_body"):
            log(f"WARN the lane detail file {ref} does not match the journal's PRs ({key[0]} {key[1]}); ignored")
            return {}
        files = d.get("changed_files")
        if isinstance(files, list):
            out[key] = [str(f) for f in files]
    log(f"lane detail file {ref} (changed files only)")
    return out


def load_prs(path: Path) -> tuple[list[dict], dict]:
    """prs[] to open, plus the result that holds them (for ready / blocked_reason).

    - a lane detail file given directly (a .json object with prs[]): its prs[] (the orchestrator chose that file);
    - a journal: the LAST result whose prs[] has full PR entries (repo, branch, worktree, pr_title); the fix pass
      replaces the implement pass, Prep and review results are skipped. That result is the source of every PR field,
      ready and blocked_reason. When the lane's Record stage (lane.js since AA-1425 B) names a detail file it wrote
      as given, only the changed_files of that file join each PR's list: the file is an LLM copy of the same prs[], so
      it never decides the title, body, branch or ready flag that is pushed."""
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        try:
            obj = json.loads(text)
        except ValueError:
            obj = None
        if isinstance(obj, dict):
            if full_prs(obj.get("prs")):
                return obj["prs"], obj
            raise ShipError(f"{path}: no prs[] with {', '.join(FULL_PR_KEYS)} in this detail file", 2)
    last: dict | None = None
    record: dict | None = None  # the last Record result after the last full prs[]
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        res = rec.get("result") if isinstance(rec, dict) and rec.get("type") == "result" else None
        if not isinstance(res, dict):
            continue
        if full_prs(res.get("prs")):
            last, record = res, None
        if isinstance(res.get("detail_file"), str) and res["detail_file"].strip():
            record = res
    if last is None:
        raise ShipError(f"{path}: no result with prs[] that has {', '.join(FULL_PR_KEYS)} (a lane detail file can be "
                        f"given as the argument instead)", 2)
    prs = last["prs"]
    if record is not None:
        seen = detail_changed_files(record, prs)
        if seen:
            def union(p: dict) -> list[str]:
                extra = seen.get((str(p.get("repo")), str(p.get("branch"))), [])
                return list(dict.fromkeys([*(p.get("changed_files") or []), *extra]))
            prs = [{**p, "changed_files": union(p)} for p in prs]
    return prs, last


def add_refs(body: str, extra: list[str]) -> str:
    if not extra:
        return body
    m = re.compile(REFS_LEAD_RE.pattern, re.MULTILINE).search(body)
    if not m:
        return body.rstrip() + "\n\nRefs " + ", ".join(extra) + "\n"
    have = set(ISSUE_RE.findall(m.group(1)))
    add = [x for x in extra if x not in have]
    if not add:
        return body
    # after the id list, before any free text, so the added ids stay in the list
    return body[: m.end(1)] + ", " + ", ".join(add) + body[m.end(1):]


def insert_refs(body: str, refs: list[str]) -> str:
    """--refs (S294): a body with no Refs line gets 'Refs AA-<n>[, AA-<m>]' as its first line; on a body that has one,
    the ids join its list (as --extra-refs)."""
    if not refs:
        return body
    if re.compile(REFS_LEAD_RE.pattern, re.MULTILINE).search(body):
        return add_refs(body, refs)
    return "Refs " + ", ".join(refs) + "\n\n" + body.lstrip("\r\n")


def repo_of(p: dict) -> str:
    try:
        return normalize_repo(str(p.get("repo", "")))
    except ShipError:
        return ""


def final_body(p: dict, refs: list[str] = (), extra_refs: list[str] = ()) -> str:
    """The body as it will be opened: --refs, --extra-refs (not in a repo that forbids issue ids), the
    AA_PREPUSH_SKIP_INTEGRATION note and the attribution line. validate() reads this text, not the raw lane body."""
    body = str(p.get("pr_body", ""))
    if repo_of(p) not in NO_ISSUE_ID_REPOS:
        body = add_refs(insert_refs(body, list(refs)), list(extra_refs))
    return with_attribution(skip_note(body))


def merged_pr(runner: Runner, p: dict) -> tuple[str, str | None]:
    """(url of a MERGED PR of this head branch or '', error). S292: a second run after part of a lane merged opened
    root #1000 and CIS #1683, duplicates of merged PRs: the open-PR lookup alone did not see them."""
    repo, br = repo_of(p), str(p.get("branch", ""))
    if not repo or not br:
        return "", None  # validate() reports the unknown repo / missing branch
    r = runner.run(["gh", "pr", "list", "-R", slug(repo), "--head", br, "--state", "merged", "--json", "number,url",
                    "--jq", ".[0].url // empty"], timeout=60)
    if not r.ok:
        return "", f"cannot check for a merged PR of {br}: {r.last_line()}"
    return r.out.strip(), None


def stray_issue_ids(body: str) -> list[str]:
    """Issue ids the body names that its `Refs AA-<n>, ...` line does not: Linear links those to an issue the PR does
    not do. An id the PR Refs may appear anywhere (its own issue in prose), and an id inside a file path is ignored
    (the implementation-notes path CLAUDE.md asks for, `docs/implementation-notes/AA-1024-guards-rest.md`). The same
    rule runs in every repo's pr-title.yml; keep the two in step. A Refs line may carry free text after its id list;
    an id in that free text that the list lacks is stray like any other."""
    refs: set[str] = set()
    rest: list[str] = []
    for line in body.replace("\r", "").splitlines():
        m = REFS_LEAD_RE.match(line)
        if m:
            refs.update(ISSUE_RE.findall(m.group(1)))
            line = line[m.end():]
        rest.append(line)
    out: list[str] = []
    for line in rest:
        out.extend(x for x in ISSUE_RE.findall(PATH_ID_RE.sub(" ", line)) if x not in refs and x not in out)
    return out


def with_attribution(body: str) -> str:
    if "Generated with [Claude Code]" in body:
        return body
    return body.rstrip() + "\n\n" + ATTRIBUTION + "\n"


def text_problems(repo: str, title: str, body: str) -> list[str]:
    """Title and body rules (body = final_body()). project-template: no issue id at all, no Refs line needed."""
    problems: list[str] = []
    if not TITLE_RE.match(title):
        problems.append(f"title is not 'feat|fix|chore|refactor|docs|...: description': {title!r}")
    if repo in NO_ISSUE_ID_REPOS:
        ids = sorted(set(ISSUE_RE.findall(title + "\n" + body)), key=lambda x: int(x[3:]))
        if ids:
            problems.append(f"{repo} is public and its denylist forbids issue ids: the title or body names "
                            f"{', '.join(ids[:5])}; describe the work in words (no Refs line in this repo)")
        return problems
    if ISSUE_RE.search(title):
        problems.append(f"title carries an issue id (Linear may close it on merge): {title!r}")
    if not REFS_RE.search(body):
        problems.append("body has no 'Refs AA-<n>' line: pass --refs AA-<n>[,AA-<m>] (inserts 'Refs AA-<n>' as the "
                        "first body line) or add the line to the lane's pr_body")
    if CLOSING_RE.search(body):
        problems.append("body has a closing phrase (Fixes/Closes/Resolves/Completes AA-<n>): use Refs")
    stray = stray_issue_ids(body)
    if stray:
        problems.append(f"body names {', '.join(stray[:5])}, which the Refs line does not (Linear links the issue and "
                        f"may move it to Done on merge): add it to 'Refs AA-<n>, ...' only if the PR does that issue, "
                        f"else describe the other work in words")
    return problems


def root_merge_problems(git, ref: str, br: str) -> list[str]:
    """S313 lesson 46 (AA-1425): "ahead of origin/master" is not a change. A lane root branch that only re-adds a row
    another lane already merged (a DM-7.1 retention row, S279) leaves nothing after master, or goes DIRTY on merge.
    The merge of `ref` and `br` (git merge-tree --write-tree, no working tree touched) must differ from `ref`'s tree
    and merge cleanly."""
    mt = git("merge-tree", "--write-tree", "--name-only", ref, br)
    if mt.rc == 1:
        files = [x for x in mt.out.splitlines()[1:] if x.strip() and not x.startswith(("Auto-merging", "CONFLICT"))]
        return [f"{br} conflicts with {ref} ({', '.join(files[:5]) or 'see git merge-tree'}): merge {ref} into it "
                f"first, or drop the root PR when another lane already shipped the same lines"]
    if not mt.ok:
        return [f"cannot merge {br} with {ref} (git merge-tree): {mt.last_line()}"]
    tree = mt.out.splitlines()[0].strip() if mt.out.strip() else ""
    if tree and tree == git("rev-parse", f"{ref}^{{tree}}").out.strip():
        return [f"{br} adds nothing after {ref} (every line is already on it): drop this root PR (--only without it)"]
    return []


def validate(runner: Runner, p: dict, stacked_on: frozenset[str] = frozenset(), refs: list[str] = (),
             extra_refs: list[str] = (), classify_dsn: str = "", infra=None) -> tuple[list[str], list[str]]:
    """Return (problems, warnings) for one prs[] entry. `stacked_on`: branches of earlier PRs in the same list; a PR
    based on one of them is compared with the local branch (it reaches origin when the earlier PR is pushed). The body
    rules read final_body(p, refs, extra_refs), the text the PR is opened with. A migration-only PR also gets the
    GRD-18 check (migration_only.py; `classify_dsn` / `infra`: its replay database and AA-CIS-Infra clone)."""
    problems: list[str] = []
    warnings: list[str] = []
    try:
        repo = normalize_repo(str(p.get("repo", "")))
    except ShipError as e:
        return [str(e)], []
    wt, br = str(p.get("worktree", "")), str(p.get("branch", ""))
    base = str(p.get("base") or default_branch(repo)).removeprefix("origin/")
    problems.extend(text_problems(repo, str(p.get("pr_title", "")), final_body(p, refs, extra_refs)))
    if not os.path.isdir(wt):
        problems.append(f"no worktree at {wt}")
        return problems, warnings

    def git(*args: str):
        return runner.run(["git", "-C", wt, *args], timeout=120)

    if not git("rev-parse", "--verify", "--quiet", f"refs/heads/{br}").ok:
        problems.append(f"no local branch {br} in {wt}")
        return problems, warnings
    for name in ("rebase-merge", "rebase-apply"):
        r = git("rev-parse", "--git-path", name)
        gp = r.out.strip()
        if gp and not os.path.isabs(gp):
            gp = os.path.join(wt, gp)
        if gp and os.path.exists(gp):
            problems.append(f"{wt}: a rebase is in progress")
    if git("status", "--porcelain", "--untracked-files=no").out.strip():
        problems.append(f"{wt}: tracked files are modified (commit or stash first)")
    # AA-1024 l22 (G6): the repo's pre-push hook (CI checks of the diff, rebase refusal, CIS integration stamp) runs
    # inside the push only when the clone points git at .githooks; one install covers every worktree of the clone.
    hooks = git("config", "--get", "core.hooksPath").out.strip()
    if os.path.isfile(os.path.join(wt, ".githooks", "pre-push")) and hooks != ".githooks":
        problems.append(f"{wt}: the pre-push hook is not installed (core.hooksPath={hooks or 'unset'}): run "
                        f"scripts/install-hooks.sh in that repo once (shared by every worktree of the clone)")
    git("fetch", "-q", "origin")
    ref = f"origin/{base}"
    if base in stacked_on and not git("rev-parse", "--verify", "--quiet", f"refs/remotes/{ref}").ok:
        ref = base
    r = git("rev-list", "--count", f"{ref}..{br}")
    if not r.ok:
        problems.append(f"cannot compare {br} with {ref}: {r.last_line()}")
    elif int(r.out.strip() or "0") < 1:
        problems.append(f"{br} has no commit ahead of {ref}")
    elif repo == "AA-Ecosys":
        problems.extend(root_merge_problems(git, ref, br))
    d = git("diff", "--name-only", "--diff-filter=D", f"{ref}...{br}")
    gone = [x for x in d.out.splitlines() if x.strip()]
    if gone:
        warnings.append(f"{br} deletes {len(gone)} file(s): {', '.join(gone[:8])}")
    if r.ok:
        leak, note = gitleaks_check(runner, wt, ref, br)
        if leak:
            problems.append(leak)
        if note:
            warnings.append(note)
        # GRD-18 (S310): a migration-only PR holds contract files only; the repo's migration preflight runs first
        mo = migration_only.check(runner, p, wt, br, ref, repo=repo, classify_dsn=classify_dsn, infra=infra)
        if mo.migration_only:
            log(f"migration-only {repo} {br} ({mo.why}):")
            for line in mo.lines:
                log(f"    {line}")
        problems.extend(mo.problems)
        warnings.extend(mo.warnings)
    return problems, warnings


# AA-1024 G14: the orchestrator's own commits (fix-ups, merges of lane branches) were never scanned before the push;
# each leak then cost a red Secret Scan round and a squash rewrite (lessons S250-S266). Same pin and rules as CI.
GITLEAKS_VERSION = gitleaks_resolve.PIN  # .github/workflows/secret-scan.yml GITLEAKS_IMAGE
GITLEAKS_LOCAL = gitleaks_resolve.LOCAL_REL  # where lanes and the orchestrator keep the checked download


def gitleaks_bin(runner: Runner) -> gitleaks_resolve.Found:
    """S281: AA_GITLEAKS, then the checked download under ROOT, then PATH, skipping a candidate whose `gitleaks
    version` fails (a mise shim with no version set used to be picked first and refused every push). The same
    resolver as the root pre-push (gitleaks_resolve.py)."""

    def run_version(exe: str) -> tuple[str | None, str]:
        r = runner.run([exe, "version"], timeout=30)
        return gitleaks_resolve.version_of(r.rc, r.out + "\n" + r.err)

    return gitleaks_resolve.resolve([ROOT], run_version=run_version)


def gitleaks_check(runner: Runner, wt: str, ref: str, br: str) -> tuple[str | None, str | None]:
    """(problem, warning) of a gitleaks scan of <ref>..<br> with the BASE's .gitleaks.toml / .gitleaksignore (as CI
    reads them, so a branch cannot allowlist its own leak). AA_SKIP_GITLEAKS=1 skips it with a warning."""
    if os.environ.get("AA_SKIP_GITLEAKS") == "1":
        return None, f"{br}: gitleaks skipped (AA_SKIP_GITLEAKS=1); CI's Secret Scan is the only scan"
    found = gitleaks_bin(runner)
    exe, have = found.path, found.version
    hint = (f"install gitleaks v{GITLEAKS_VERSION} (github.com/gitleaks/gitleaks/releases, linux_x64 tar.gz checked "
            f"against the release checksums) at {GITLEAKS_LOCAL} or on PATH, or set AA_GITLEAKS; "
            f"AA_SKIP_GITLEAKS=1 skips the scan")
    skipped = f" (skipped: {found.note()})" if found.skipped else ""
    if not exe:
        return f"{wt}: no gitleaks binary to scan {ref}..{br}{skipped}: {hint}", None
    if have != GITLEAKS_VERSION:
        return f"{wt}: gitleaks {have or 'unreadable'} at {exe}, CI uses {GITLEAKS_VERSION}{skipped}: {hint}", None
    with tempfile.TemporaryDirectory(prefix="ship-gitleaks-") as tmp:
        args = [exe, "git", wt, f"--log-opts=--diff-merges=remerge --no-renames {ref}..{br}", "--redact", "--no-banner",
                "--exit-code", "1"]
        for name, flag in ((".gitleaks.toml", "-c"), (".gitleaksignore", "-i")):
            shown = runner.run(["git", "-C", wt, "show", f"{ref}:{name}"], timeout=60)
            if shown.ok:
                path = os.path.join(tmp, name)
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(shown.out)
                args += [flag, path]
        r = runner.run(args, timeout=600)
    if r.rc == 1:
        return (f"{br}: gitleaks found a leak in {ref}..{br} ({r.last_line()}); rewrite the branch before pushing: "
                f"git reset --soft $(git merge-base HEAD {ref}) and recommit without it (never 'fix it in a later "
                f"commit', the scan reads every commit)"), None
    if not r.ok:
        return f"{br}: gitleaks failed (exit {r.rc}): {r.last_line()}", None
    return None, None


SKIP_INTEGRATION_NOTE = ("> Pushed with AA_PREPUSH_SKIP_INTEGRATION=1: the integration tests this diff touches were not "
                         "run locally (pre-push stamp skipped); the CI integration shards are the only run.")


def skip_note(body: str) -> str:
    """AA-1024 l22 (G6): a push that skipped the CIS pre-push integration stamp says so in the PR body."""
    if os.environ.get("AA_PREPUSH_SKIP_INTEGRATION") != "1" or SKIP_INTEGRATION_NOTE in body:
        return body
    return body.rstrip() + "\n\n" + SKIP_INTEGRATION_NOTE + "\n"


# S272: pushes run the repo's pre-push through this wrapper, which drops GIT_DIR & co. first (see the file).
SAFE_HOOKS = str(Path(__file__).resolve().parent / "safe-hooks")


# GRD-19 (S310 Booking #467: the merge push of a held PR timed out at the flat 900 s while the hook ran Booking's whole
# unit suite and eslint, about 20-25 min): how long each repo's FULL pre-push may take, plus a margin. A push waits that
# long, so even a hook that falls back to full mode (unit_all on a changed conftest / requirements) is not cut off.
PUSH_CEILING = {
    "AA-CIS-App": 1800,  # fast mode runs ~5,000 unit tests (S272); --integration is a separate step before the push
    "AA-Booking": 1800,  # full: the whole unit suite with coverage + eslint, ~25 min measured (S310 #467)
    "AA-Partner": 1500,  # full: unit suite with coverage + web lint and tsc
    "AA-TripPlanner-Web": 1200,  # full: backend pytest + frontend lint
}
DEFAULT_PUSH_CEILING = 900  # root, Infra, Website, project-template: short hooks
# Every app pre-push runs fast mode (checks picked from the diff against origin/main) unless AA_PREPUSH=full is set;
# the merge push of ship_wave drops an inherited AA_PREPUSH so the hook stays in fast mode (GRD-19). Put after
# as-app.sh's `--`: as-app.sh execs the command with the App token in its environment.
FAST_PREPUSH = ("env", "-u", "AA_PREPUSH")


def push_timeout(repo: str | None = None) -> int:
    """S272: the push runs the repo's pre-push hook (CIS fast mode runs ~5,000 unit tests, more than 300 s). GRD-19:
    the limit is the repo's PUSH_CEILING (900 s for a repo not listed or no repo), unless AA_PUSH_TIMEOUT (seconds,
    60..3600) says otherwise."""
    default = PUSH_CEILING.get(repo or "", DEFAULT_PUSH_CEILING)
    try:
        return min(3600, max(60, int(os.environ.get("AA_PUSH_TIMEOUT") or default)))
    except ValueError:
        return default


HOOK_REASON_MAX = 12


def push_failure_reason(r) -> str:
    """S272: a refused push used to report only git's last line ("failed to push some refs"), which hides why the
    repo's pre-push hook refused. Return the hook's FAIL / missing / install lines (at most HOOK_REASON_MAX) so the
    caller sees the cause, for example a pre-push run by a python without pytest (AA_PREPUSH_PYTHON points it at a
    venv that has the hook's modules)."""
    lines = [x.strip() for x in (r.out + "\n" + r.err).splitlines() if x.strip()]
    keep = [x for x in lines if x.startswith("FAIL") or x.startswith("missing:") or x.startswith("install:")]
    if not keep:
        return r.last_line()
    extra = len(keep) - HOOK_REASON_MAX
    text = "\n    ".join(keep[:HOOK_REASON_MAX])
    if extra > 0:
        text += f"\n    ... {extra} more"
    hint = ""
    if any("python module" in x for x in keep):
        hint = "\n    hint: set AA_PREPUSH_PYTHON to a venv python that has the hook's modules, then re-run"
    return f"{r.last_line()}\n    {text}{hint}"


def open_one(runner: Runner, p: dict, extra_refs: list[str], draft: bool, refs: list[str] = ()) -> str:
    repo = normalize_repo(str(p["repo"]))
    wt, br = str(p["worktree"]), str(p["branch"])
    base = str(p.get("base") or default_branch(repo)).removeprefix("origin/")
    tag = f"{repo} {br}"
    r = runner.run([AS_APP, "--repos", repo, "--", "git", "-c", f"core.hooksPath={SAFE_HOOKS}", "-C", wt, "push", "-q",
                    "-u", "origin", br],
                   timeout=push_timeout(repo))
    if not r.ok:
        raise ShipError(f"{tag}: push failed (no force push here): {push_failure_reason(r)}", 4)
    existing = runner.run(["gh", "pr", "list", "-R", slug(repo), "--head", br, "--state", "open", "--json",
                           "number,url", "--jq", ".[0].url // empty"], timeout=60)
    url = existing.out.strip() if existing.ok else ""
    if url:
        log(f"{tag}: pushed to the open PR {url}")
    else:
        body = final_body(p, refs, extra_refs)
        tmpdir = ROOT / ".tmp-session"
        tmpdir.mkdir(parents=True, exist_ok=True)
        fd, fname = tempfile.mkstemp(prefix="pr-body-", suffix=".md", dir=str(tmpdir))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(body)
            argv = [AS_APP, "--repos", repo, "--", "gh", "pr", "create", "--repo", slug(repo), "--base", base,
                    "--head", br, "--title", str(p["pr_title"]), "--body-file", fname]
            if draft:
                argv.append("--draft")
            r = runner.run(argv, timeout=120)
        finally:
            os.unlink(fname)
        m = re.search(r"https://github\.com/\S+/pull/\d+", r.out + "\n" + r.err)
        if not r.ok or not m:
            raise ShipError(f"{tag}: gh pr create failed: {r.last_line()}", 4)
        url = m.group(0)
        log(f"{tag}: opened {url}")
    a = runner.run(["gh", "pr", "view", url, "--json", "author", "--jq", ".author.login"], timeout=60)
    who = a.out.strip()
    if a.ok and "aa-agent" not in who:
        log(f"WARN {url}: author is '{who}', expected the aa-agent App")
    for step in p.get("live_steps") or []:
        log(f"    live: {step}")
    return url


def id_list(text: str, flag: str) -> list[str]:
    out = [x.strip() for x in text.split(",") if x.strip()]
    for x in out:
        if not re.fullmatch(r"AA-\d+", x):
            raise ShipError(f"{flag}: '{x}' is not AA-<n>", 2)
    return out


def main(argv: list[str] | None = None, runner: Runner | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("journal", help="journal.jsonl path, workflow run id (wf_...) or a lane detail file (.json)")
    ap.add_argument("--only", default="", help="open only the PRs whose repo name contains this text")
    ap.add_argument("--extra-refs", default="", help="comma-separated issue ids to add to the Refs line")
    ap.add_argument("--refs", default="", help="comma-separated issue ids: a body with no Refs line gets 'Refs "
                    "AA-<n>[, AA-<m>]' as its first line (S294); on a body that has one, they join its list. Not "
                    "applied to project-template (no issue ids there)")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="validate and print, push nothing")
    ap.add_argument("--allow-not-ready", action="store_true", help="open PRs of a result with ready=false")
    ap.add_argument("--classify-dsn", default="", metavar="DSN",
                    help="GRD-18: superuser DSN of a throw-away PostgreSQL 15 + pgvector for the classify replay of a "
                         "migration-only PR (default AA_CLASSIFY_DSN; none: a warning, the preflight still runs)")
    a = ap.parse_args(argv)
    runner = runner or Runner()
    try:
        path = find_journal(a.journal)
        prs, res = load_prs(path)
        log(f"journal {path}: {len(prs)} PR(s), ready={res.get('ready')}")
        if res.get("ready") is False and not a.allow_not_ready:
            raise ShipError(f"the lane result is not ready: {res.get('blocked_reason') or 'no reason given'} "
                            f"(--allow-not-ready to open anyway)", 4)
        unreviewed = (res.get("review_plan") or {}).get("needs_review") or []  # a lane detail file only (S327)
        for x in unreviewed:
            log(f"WARN fixed with no review of the fix, review it before the merge: {x}")
        extra, refs = id_list(a.extra_refs, "--extra-refs"), id_list(a.refs, "--refs")
        chosen = [p for p in prs if a.only.lower() in str(p.get("repo", "")).lower()]
        if not chosen:
            raise ShipError(f"no PR matches --only '{a.only}'", 2)
        bad = False
        earlier: set[str] = set()
        todo: list[dict] = []
        for p in chosen:
            tag = f"{p.get('repo')} {p.get('branch')}"
            url, err = merged_pr(runner, p)
            if url:
                log(f"SKIP {tag}: already MERGED as {url}; not pushed and no new PR (it would duplicate the merged "
                    f"one). More work on it: a new branch from origin/<base>, then its own PR")
                continue
            if (refs or extra) and repo_of(p) in NO_ISSUE_ID_REPOS:
                log(f"WARN {tag}: --refs / --extra-refs not applied ({repo_of(p)} forbids issue ids)")
            problems, warnings = validate(runner, p, frozenset(earlier), refs, extra, classify_dsn=a.classify_dsn)
            if err:
                problems.append(err)
            todo.append(p)
            earlier.add(str(p.get("branch", "")))
            for w in warnings:
                log(f"WARN {tag}: {w}")
            for x in problems:
                log(f"REFUSED {tag}: {x}")
            bad = bad or bool(problems)
            log(f"{'ok' if not problems else 'bad'} {tag}: {p.get('pr_title')}")
        if bad:
            return 4
        if not todo:
            log("nothing to open: every chosen branch already has a merged PR")
            return 0
        if a.dry_run:
            return 0
        for p in todo:
            open_one(runner, p, extra, a.draft, refs)
        return 0
    except ShipError as e:
        log(f"ERROR {e}")
        return e.code


if __name__ == "__main__":
    sys.exit(main())
