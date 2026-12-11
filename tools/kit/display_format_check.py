#!/usr/bin/env python3
"""Display-format check (GRD-21, AA-1209 S311): end-to-end and smoke strings still written in an old display format.

S310 (AA-1248): the Partner kit adoption moved every money display to the kit rule ("From 245 USD per person"); the
portal smoke spec still expected "From $245", the PR merged green because that smoke runs only after the deploy, and
the post-deploy check rolled the web back. A change to a shared display rule (the kit's money or date formatter) has
to come with the e2e / smoke strings that spell the old format.

What it does, for one app checkout (report mode: it lists, it never fails unless --strict):
  1. `git diff <base>...HEAD`: does the change touch a shared display rule file (RULES[...]["files"]: the kit core's
     format.ts, Money.tsx, DateText.tsx, ... in `_kit/core/` or `ui/core/`), or add lines that start using the rule
     (RULES[...]["uses"]: `<Money`, `formatMoney(`, `<DateText`, `formatDay(`, ...: an app adopting the kit rule
     changes what its screens say, S310 Partner #519)? --all skips this step.
  2. For each rule touched, every tracked end-to-end or smoke file (a path with an `e2e` folder, or a folder or file
     name starting with `smoke`) is read line by line (comment lines skipped) for the old formats of that rule
     (RULES[...]["old"]: a currency symbol before the amount, `$${amount}` templates, slash or month-first dates).
  3. Each hit is one line `path:line: [rule] what: text`; --github also writes a `::warning` annotation.

    python3 tools/kit/display_format_check.py check --repo-dir apps/AA-Partner --base origin/main
    python3 tools/kit/display_format_check.py check --repo-dir . --base "$BASE_SHA" --github     # the CI call
    python3 tools/kit/display_format_check.py check --repo-dir apps/AA-CIS-App --all              # every rule

Wired for the app PR checks through the reusable root workflow .github/workflows/display-format-check.yml (warning
only). Exit 0 (also when the diff cannot be read: a warning line), 1 with --strict and at least one hit, 2 on a usage
error. Read only; no network. Test: python3 -m unittest discover -s tools/kit -p 'test_*.py'
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

KIT_CORE = r"(?:^|/)(?:_kit|ui)/core/"
RULES: dict[str, dict] = {
    "money": {
        "files": re.compile(KIT_CORE + r"(?:format\.ts|Money\.tsx|currency\.ts|money\.\w+)$"),
        # an app file that starts showing amounts through the kit rule changes what the screen says too (S310: the
        # Partner kit adoption, Partner #519, touched no formatter file)
        "uses": re.compile(r"<Money\b|\bformat(?:Money|Usd)\s*\("),
        "old": [
            (re.compile(r"(?<![\w$])[$€£¥₫]\s?(?:\d{2,}|\d[.,]\d)"), "a currency symbol before the amount ($245)"),
            (re.compile(r"[$€£¥₫]\$\{"), "a symbol before a template amount (`$${amount}`)"),
            (re.compile(r"\bUS\$\s?\d"), "a US$ amount"),
        ],
    },
    "date": {
        "files": re.compile(KIT_CORE + r"(?:format\.ts|DateText\.tsx|DateField\.tsx|tokens\.ts|date\w*\.\w+)$"),
        "uses": re.compile(r"<DateText\b|\bformat(?:Day|Date|DateTime)\s*\("),
        "old": [
            (re.compile(r"(?<![\w/])\d{1,2}/\d{1,2}/(?:19|20)\d{2}(?![\w/])"), "a numeric date with slashes (31/12/2026)"),
            (re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]* \d{1,2}, (?:19|20)\d{2}\b"),
             "a month-first date (Oct 9, 2026)"),
        ],
    },
}
SCAN_EXT = frozenset({".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py"})
MAX_BYTES = 1_000_000
COMMENT = re.compile(r"^\s*(?://|#|\*|/\*)")
# Text a test types into a field is input, not display: a date field accepts "01/12/2027" by design (kit parseDayInput).
TYPED = re.compile(r"\.(?:fill|type|pressSequentially|setInputFiles)\s*\(")


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)


def is_e2e_file(path: str) -> bool:
    """A tracked end-to-end or smoke file: an `e2e` folder in the path, or a folder or file name starting with
    `smoke` (e2e/smoke-portal/x.spec.ts, tests/e2e/smoke/y.ts, scripts/smoke-dev.mjs)."""
    parts = path.split("/")
    if "node_modules" in parts or Path(path).suffix not in SCAN_EXT:
        return False
    return "e2e" in parts[:-1] or any(p.lower().startswith("smoke") for p in parts)


def rules_touched(changed: list[str], added: list[str] = ()) -> list[str]:
    """The rules whose formatter files changed, or whose kit component / function the added lines start to use."""
    return [name for name, r in RULES.items()
            if any(r["files"].search(f) for f in changed) or any(r["uses"].search(a) for a in added)]


def added_lines(diff: str) -> list[str]:
    """The added lines of a unified diff, outside end-to-end and smoke files (their own strings are the hits)."""
    out, path = [], ""
    for ln in diff.splitlines():
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else ""
        elif ln.startswith("+") and path and not is_e2e_file(path):
            out.append(ln[1:])
    return out


def scan(repo: Path, files: list[str], rules: list[str]) -> list[dict]:
    hits = []
    for rel in files:
        p = repo / rel
        try:
            if p.stat().st_size > MAX_BYTES:
                continue
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if COMMENT.match(line) or TYPED.search(line):
                continue
            for rule in rules:
                for rx, what in RULES[rule]["old"]:
                    m = rx.search(line)
                    if m:
                        hits.append({"path": rel, "line": n, "rule": rule, "what": what, "match": m.group(0),
                                     "text": line.strip()[:160]})
                        break
    return hits


def check(repo: Path, base: str | None, all_rules: bool) -> tuple[list[str], list[dict], str | None]:
    """(rules checked, hits, a warning when the diff or the file list could not be read)."""
    if all_rules:
        rules = list(RULES)
    else:
        r = git(repo, "diff", "--name-only", f"{base}...HEAD")
        if r.returncode != 0:
            return [], [], f"diff {base}...HEAD not read: {r.stderr.strip()[:200]}"
        u = git(repo, "diff", "--unified=0", "--no-color", f"{base}...HEAD", "--", "*.ts", "*.tsx", "*.js", "*.jsx")
        rules = rules_touched(r.stdout.split(), added_lines(u.stdout if u.returncode == 0 else ""))
        if not rules:
            return [], [], None
    r = git(repo, "ls-files")
    if r.returncode != 0:
        return rules, [], f"git ls-files failed: {r.stderr.strip()[:200]}"
    files = [f for f in r.stdout.splitlines() if is_e2e_file(f)]
    return rules, scan(repo, files, rules), None


def _annotation(text: str) -> str:
    return text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="list e2e / smoke strings in an old display format")
    c.add_argument("--repo-dir", default=".", help="the app checkout (default: .)")
    c.add_argument("--base", default="origin/main", help="diff base (default: origin/main)")
    c.add_argument("--all", action="store_true", help="check every rule, whatever the diff")
    c.add_argument("--github", action="store_true", help="also write ::warning annotations")
    c.add_argument("--strict", action="store_true", help="exit 1 when a string is found")
    a = ap.parse_args(argv)
    repo = Path(a.repo_dir)
    rules, hits, warn = check(repo, a.base, a.all)
    if warn:
        print(f"display-format: {warn}; nothing checked")
        if a.github:
            print(f"::warning title=Display format::{_annotation(warn)}; nothing checked")
        return 0
    if not rules:
        print("display-format: no shared display rule changed (kit money / date formatters); nothing to check")
        return 0
    why = "every rule (--all)" if a.all else f"rule(s) {', '.join(rules)} changed by this diff"
    print(f"display-format: {why}; {len(hits)} e2e / smoke string(s) in an old format")
    for h in hits:
        print(f"  {h['path']}:{h['line']}: [{h['rule']}] {h['what']}: {h['text']}")
        if a.github:
            msg = (f"[{h['rule']}] {h['what']} ({h['match']}): this e2e / smoke string may still expect the old display "
                   f"format; post-deploy smoke specs do not run on the PR")
            print(f"::warning file={h['path']},line={h['line']},title=Display format::{_annotation(msg)}")
    return 1 if a.strict and hits else 0


if __name__ == "__main__":
    sys.exit(main())
