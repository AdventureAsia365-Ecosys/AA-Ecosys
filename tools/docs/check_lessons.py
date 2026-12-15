#!/usr/bin/env python3
"""Lessons log lint (AA-1024 G22): a new lesson line must say how the mistake is stopped next time. Stdlib only.

The tech lead (S271): writing a lesson does not stop the mistake; the same families kept coming back because a repeat
was appended to the old line instead of becoming a guard. So every NEW or CHANGED lesson line of
skill/aa-lessons/lessons.md (a top-level `- ` bullet under a `## ` section) ends with a Guard field
(skill/aa-lessons/SKILL.md section 3):

  Guard: test|hook|tool|ci|lane <path or hook rule>   the machine check that stops it; it must exist
  Guard: pending GRD-<n>|AA-<n>                      a guard not built yet: GRD-<n> must be a row of the "Guards to
                                                     build (GRD)" table of docs/backlog/README.md; AA-<n> must be an
                                                     OPEN issue, i.e. in docs/backlog/tracker/plan.json `issues`
                                                     (plan_sync keeps only issues that are not Done there)
  Guard: none: judgement|external|one-off <why>      no machine check is possible; the reason needs 3+ words

AA-1425 (S313): every entry starts with an area tag, `- [area:<tag>[,<tag>]] **principle** ...`; the tags are AREAS of
tools/lessons/for_area.py (which prints the entries of the areas a change touches). A new or changed line needs 1-3 known
tags; a change of the tag alone does not make a line "changed" (the comparison drops the tag), so re-tagging old lines
does not ask them for a Guard field.

Checks: the area tag (lessons.md lines only, not a pending file); the field is there and well formed; a test/hook/tool/ci/lane target exists (a root path is checked here; a
path in a child repo, apps/... or infra/..., is checked in that checkout when it exists, else on the child's main
through the GitHub contents API when LESSONS_REMOTE_CHECK=1 (CI; public repos, the workflow token; an API error only
warns);
`aa_shell_guard:<RULE>` must be a rule of .claude/hooks/aa_shell_guard.py); a pending id is planned and still open
(S310, AA-1209: a mere mention of the id in the backlog text no longer counts, so a line pointing at a closed issue
fails when it is touched); a line that cites two or more sessions (a repeat) cannot be `none: one-off`. Old lines are
not checked (the backfill is the guards list, skill/aa-lessons/guards.md); `--sweep` reports them.

Usage:
  python tools/docs/check_lessons.py --base origin/master        # CI: lines new or changed since the base ref
  python tools/docs/check_lessons.py --pending .tmp-session/S271-lessons-pending.md   # every line of a pending file
  python tools/docs/check_lessons.py --sweep                     # report, every line old or new: a guard that
                                                                 # exists ("delete me"), a pending id closed/unknown
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from docslib import REPO_ROOT, Finding, emit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lessons"))
from for_area import AREAS, TAG_RE  # noqa: E402

LESSONS = Path("skill/aa-lessons/lessons.md")
HOOK_GUARD = Path(".claude/hooks/aa_shell_guard.py")
BACKLOG = Path("docs/backlog/README.md")
PLAN = Path("docs/backlog/tracker/plan.json")
GRD_HEADING = "Guards to build (GRD)"
KINDS = ("test", "hook", "tool", "ci", "lane")
NONE_REASONS = ("judgement", "external", "one-off")
GUARD_RE = re.compile(r"\bGuard:\s*(?P<body>.+?)\s*\.?\s*$")
SESSION_RE = re.compile(r"\bS(\d{3})\b")
PENDING_RE = re.compile(r"(GRD-\d+|AA-\d+)\b")


@dataclass(frozen=True)
class Planned:
    """Where a pending guard may point: the open issues (plan.json `issues`) and the GRD rows of the backlog."""
    open_issues: frozenset[str]
    grd_rows: frozenset[str]


def open_issues(root: Path) -> frozenset[str]:
    """Issue ids of docs/backlog/tracker/plan.json `issues`: plan_sync.py keeps only the issues that are not Done."""
    try:
        data = json.loads((root / PLAN).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return frozenset()
    issues = data.get("issues") if isinstance(data, dict) else None
    return frozenset(i["id"] for i in issues or () if isinstance(i, dict) and isinstance(i.get("id"), str))


def grd_rows(root: Path) -> frozenset[str]:
    """GRD ids that are the first cell of a row of the 'Guards to build (GRD)' table of docs/backlog/README.md."""
    try:
        text = (root / BACKLOG).read_text(encoding="utf-8")
    except OSError:
        return frozenset()
    out, inside, fenced = set(), False, False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced:
            continue  # a '#' comment inside a code block is not a heading
        elif re.match(r"#{1,6} ", line):
            inside = GRD_HEADING in line
        elif inside:
            m = re.match(r"\|\s*(GRD-\d+)\s*\|", line)
            if m:
                out.add(m.group(1))
    return frozenset(out)


def planned_ids(root: Path) -> Planned:
    return Planned(open_issues(root), grd_rows(root))


def pending_problem(pid: str, planned: Planned) -> str | None:
    """Why a pending id is not acceptable (closed or unknown), or None."""
    if pid.startswith("GRD-"):
        if pid in planned.grd_rows:
            return None
        return (f"{pid} is not a row of the '{GRD_HEADING}' table of {BACKLOG}: add the row (what the guard would "
                f"check) first")
    if pid in planned.open_issues:
        return None
    return (f"{pid} is not an open issue (not in the `issues` of {PLAN}): it is closed or unknown, so point the line "
            f"at the guard that exists now or at a GRD row of {BACKLOG}")


def strip_tag(line: str) -> str:
    """The line without its leading area tag (the base comparison ignores a tag-only change)."""
    return TAG_RE.sub("- ", line, count=1)


def tag_problem(line: str) -> str | None:
    """Why the area tag of a lessons.md line is missing or wrong, or None."""
    m = TAG_RE.match(line)
    if not m:
        return ("no area tag: start the line with '- [area:<tag>[,<tag>]] ' (tags: " + ", ".join(AREAS) +
                "; skill/aa-lessons/SKILL.md section 3)")
    tags = m.group(1).split(",")
    unknown = [t for t in tags if t not in AREAS]
    if unknown:
        return f"unknown area tag(s) {', '.join(unknown)} (tags: {', '.join(AREAS)})"
    if not 1 <= len(tags) <= 3 or len(set(tags)) != len(tags):
        return "an entry carries 1 to 3 distinct area tags"
    return None


def lesson_lines(text: str) -> list[tuple[int, str]]:
    """(line number, text) of every top-level bullet under a `## ` section."""
    out = []
    in_section = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            in_section = True
        elif in_section and line.startswith("- "):
            out.append((i, line))
    return out


def hook_rules(root: Path) -> set[str]:
    try:
        src = (root / HOOK_GUARD).read_text(encoding="utf-8")
    except OSError:
        return set()
    return set(re.findall(r"\"([A-Z]+-\d+)\"", src))


def child_checkout(root: Path, path: str) -> Path | None:
    """The child repo checkout a workspace path points into, when it is checked out here."""
    m = re.match(r"((?:apps|infra)/[^/]+)/", path)
    if not m:
        return None
    d = root / m.group(1)
    return d if (d / ".git").exists() else None


ORG = "AdventureAsia365-Ecosys"
REMOTE_WARNINGS: list[str] = []


def remote_exists(repo: str, path: str) -> bool | None:
    """Whether <path> exists on <repo> main (GitHub contents API); None when the API cannot tell."""
    url = (f"https://api.github.com/repos/{ORG}/{repo}/contents/{urllib.parse.quote(path)}?ref=main")
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            json.load(r)
            return True
    except urllib.error.HTTPError as e:
        return False if e.code == 404 else None
    except (urllib.error.URLError, OSError, ValueError):
        return None


def check_child(path: str, root: Path, exists=None) -> str | None:
    """A child-repo guard path: the local checkout when there is one, else (LESSONS_REMOTE_CHECK=1) its main."""
    co = child_checkout(root, path)
    if co is not None:
        return None if (root / path).exists() else f"{path} does not exist in the {co.name} checkout"
    if os.environ.get("LESSONS_REMOTE_CHECK") != "1":
        return None
    repo, rel = path.split("/", 2)[1], path.split("/", 2)[2] if path.count("/") >= 2 else ""
    found = (exists or remote_exists)(repo, rel)
    if found is None:
        REMOTE_WARNINGS.append(f"{path}: the GitHub API could not say whether it exists on {repo} main")
        return None
    return None if found else f"{path} does not exist on {repo} main"


def check_target(kind: str, target: str, root: Path, rules: set[str]) -> str | None:
    """Why the target is not acceptable, or None."""
    tok = target.split()[0].strip("`'\",;()")
    m = re.fullmatch(r"aa_shell_guard(?:\.py)?:([A-Z]+-\d+)", tok)
    if m:
        return None if m.group(1) in rules else f"aa_shell_guard has no rule {m.group(1)} (rules: " \
                                                    f"{', '.join(sorted(rules)) or 'none found'})"
    path = re.sub(r":[\w.-]+$", "", tok.split("::")[0])  # drop ::test_name, then :line
    if "/" not in path and "." not in path:
        return f"'{tok}' is not a path or hook rule (use e.g. tools/github/ship_wave.py or aa_shell_guard:PKILL-1)"
    if kind == "lane" and not path.startswith("tools/workflows/"):
        return f"a lane guard lives in tools/workflows/, not {path}"
    if path.startswith(("apps/", "infra/")):
        return check_child(path, root)
    if not (root / path).exists():
        return f"{path} does not exist"
    return None


def check_line(text: str, root: Path, rules: set[str], planned: Planned) -> str | None:
    m = GUARD_RE.search(text)
    if not m:
        return ("no Guard field: end the line with 'Guard: <test|hook|tool|ci|lane> <path>', 'Guard: pending "
                "GRD-<n>' or 'Guard: none: <judgement|external|one-off> <why>' (skill/aa-lessons/SKILL.md section 3)")
    body = m.group("body")
    kind, _, rest = body.partition(" ")
    kind = kind.rstrip(":").lower()
    if kind in KINDS:
        if not rest.strip():
            return f"Guard: {kind} needs a target path or hook rule"
        return check_target(kind, rest.strip(), root, rules)
    if kind == "pending":
        pm = PENDING_RE.match(rest.strip())
        if not pm:
            return "Guard: pending needs a GRD-<n> or AA-<n> id"
        return pending_problem(pm.group(1), planned)
    if kind == "none":
        nm = re.match(r":?\s*(\S+)\s*(.*)", rest)
        reason = (nm.group(1) if nm else "").rstrip(":,").lower()
        why = nm.group(2) if nm else ""
        if reason not in NONE_REASONS:
            return f"Guard: none: needs a reason kind ({', '.join(NONE_REASONS)}), got '{reason or '-'}'"
        if len(why.split()) < 3:
            return "Guard: none: say why no machine check fits (3+ words)"
        if reason == "one-off" and len(set(SESSION_RE.findall(text))) >= 2:
            return "the line cites two or more sessions (a repeat), so it is not one-off: build or plan a guard"
        return None
    return f"unknown Guard kind '{kind}' (use {', '.join(KINDS)}, pending or none:)"


def base_text(ref: str, root: Path) -> str:
    r = subprocess.run(["git", "-C", str(root), "show", f"{ref}:{LESSONS.as_posix()}"], capture_output=True,
                       text=True)
    if r.returncode != 0:
        raise SystemExit(f"check_lessons: cannot read {LESSONS} at {ref}: {r.stderr.strip()}")
    return r.stdout


def lint(lines: list[tuple[int, str]], relpath: str, root: Path, tags: bool = False) -> list[Finding]:
    rules = hook_rules(root)
    planned = planned_ids(root)
    out = []
    for n, text in lines:
        if tags:
            why = tag_problem(text)
            if why:
                out.append(Finding(relpath, n, "Lesson needs an area tag", why))
        why = check_line(strip_tag(text), root, rules, planned)
        if why:
            out.append(Finding(relpath, n, "Lesson needs a Guard", why))
    return out


def sweep(lines: list[tuple[int, str]], root: Path) -> list[str]:
    """Every line, old or new: a machine guard that exists (a candidate to delete: the guard replaces the line), and a
    `pending` id that is closed or unknown (point the line at the guard that exists now or at a GRD row)."""
    rules = hook_rules(root)
    planned = planned_ids(root)
    out = []
    for n, text in lines:
        m = GUARD_RE.search(text)
        if not m:
            continue
        kind, _, rest = m.group("body").partition(" ")
        kind = kind.rstrip(":").lower()
        if kind in KINDS and rest.strip() and check_target(kind, rest.strip(), root, rules) is None:
            out.append(f"{LESSONS}:{n}: delete me (guard {kind} {rest.split()[0]} exists)")
        elif kind == "pending":
            pm = PENDING_RE.match(rest.strip())
            why = pending_problem(pm.group(1), planned) if pm else "Guard: pending needs a GRD-<n> or AA-<n> id"
            if why:
                out.append(f"{LESSONS}:{n}: pending closed or unknown ({why})")
    return out


def main(argv: list[str] | None = None, root: Path = REPO_ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--base", help="git ref: check the lesson lines new or changed since it")
    g.add_argument("--pending", help="a pending-lessons file: check every line")
    g.add_argument("--sweep", action="store_true",
                   help="every line: guards that exist and pending ids closed or unknown (report only)")
    a = ap.parse_args(argv)
    if a.pending:
        p = Path(a.pending)
        text = p.read_text(encoding="utf-8")
        lines = [(i, x) for i, x in enumerate(text.splitlines(), 1) if x.startswith("- ")]
        findings = lint(lines, str(p), root)
    else:
        current = lesson_lines((root / LESSONS).read_text(encoding="utf-8"))
        if a.sweep:
            for line in sweep(current, root):
                print(line)
            return 0
        old = {strip_tag(t) for _, t in lesson_lines(base_text(a.base, root))}
        new = [(n, t) for n, t in current if strip_tag(t) not in old]
        findings = lint(new, LESSONS.as_posix(), root, tags=True)
        print(f"check_lessons: {len(new)} new or changed lesson line(s) since {a.base}, {len(findings)} without a "
              f"valid Guard field")
    for w in REMOTE_WARNINGS:
        print(f"::warning title=Lesson guard path::{w}")
    emit(findings, "error")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
