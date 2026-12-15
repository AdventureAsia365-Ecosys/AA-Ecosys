#!/usr/bin/env python3
"""Weekday names next to a date must be the date's weekday (AA-1425, S313 lesson 71: "thứ Sáu 12/12/2026" was a
Saturday, and a whole schedule was built on it). Reads only the lines a change adds, so old pages never turn red.

  python tools/docs/check_weekdays.py --base origin/master          # added lines of <base>...HEAD + the working tree
  python tools/docs/check_weekdays.py --base FETCH_HEAD --two-dot   # CI: the base commit was fetched with depth 1
  python tools/docs/check_weekdays.py --all docs/ops                # every line of these paths (an audit, by hand)

Scope: docs/**/*.md (not docs/linear-export and docs/archive), .kiro/steering/*.md, skill/**/*.md and
docs/backlog/tracker/plan.json. Line by line: a weekday and a date split by a line break are not matched.

Read: a weekday (Vietnamese "thứ Hai".."thứ Bảy", "Chủ nhật"; English Monday..Sunday and Mon..Sun) with a date
(dd/mm, dd/mm/yyyy or yyyy-mm-dd) right before it ("12/12/2026 (thứ Bảy)") or up to a few words after it
("thứ Sáu từ 11/12/2026"). A day without a year takes it from the file name (2026-12-15-...), else from today; near the
turn of the year the next or previous year is tried too. Ranges ("thứ Hai - thứ Sáu 8/12") and inline code are skipped;
a line that quotes a wrong date on purpose ends with <!-- docs-lint: ignore -->. Exit 1 on a mismatch.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docslib import IGNORE_MARKER, REPO_ROOT, Finding, emit  # noqa: E402

SCOPE = ("docs/", ".kiro/steering/", "skill/")
PLAN = "docs/backlog/tracker/plan.json"
SKIP = ("docs/linear-export/", "docs/archive/")  # copies of other systems and frozen pages
VI = {"Hai": 0, "Ba": 1, "Tư": 2, "Năm": 3, "Sáu": 4, "Bảy": 5}
EN = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
# Vietnamese day names are capitalised ("thứ hai" is also "the second", "lần thứ ba"); "Thu" is a person's name here.
WEEKDAY = re.compile(r"(?<!\w)(?:[Tt]hứ\s+(?P<vi>Hai|Ba|Tư|Năm|Sáu|Bảy)|(?P<cn>[Cc]hủ\s+[Nn]hật)|"
                     r"(?P<en>(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|Mon|Tue|Wed|Fri|Sat|Sun))(?!\w)")
DATE = r"(?:(?P<iso>\d{4}-\d{2}-\d{2})|(?P<d>\d{1,2})/(?P<m>\d{1,2})(?:/(?P<y>\d{4}))?)(?![\d/])"
DATE_AFTER = re.compile(r"[^\d.;|<>\n]{0,15}?(?<![\d/])" + DATE)
DATE_BEFORE = re.compile(r"(?<![\d/])" + DATE + r"\s*\(?\s*$")
RANGE_BEFORE = re.compile(r"(?:thứ\s+\w+|chủ\s+nhật|day|Mon|Tue|Wed|Thu|Fri|Sat|Sun)\s*(?:-|–|—|->|→|đến|tới|to)\s*$",
                          re.IGNORECASE)
RANGE_AFTER = re.compile(r"\s*(?:-|–|—|->|→|đến|tới|to)\s*(?:thứ|chủ|\d|mon|tue|wed|thu|fri|sat|sun)", re.IGNORECASE)
CODE = re.compile(r"`[^`]*`")
PATH_YEAR = re.compile(r"(\d{4})-\d{2}-\d{2}")
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,\d+)? @@")


def weekday_of(m: re.Match[str]) -> int:
    if m.group("vi"):
        return VI[m.group("vi")]
    if m.group("cn"):
        return 6
    return [x[:3] for x in EN].index(m.group("en").lower()[:3])


def candidate_dates(m: re.Match[str], year: int, month: int) -> list[dt.date]:
    """The dates this match can mean (a missing year: the file's or today's, plus its neighbour near New Year)."""
    if m.group("iso"):
        ymd = [tuple(int(x) for x in m.group("iso").split("-"))]
    else:
        d, mo = int(m.group("d")), int(m.group("m"))
        if m.group("y"):
            ymd = [(int(m.group("y")), mo, d)]
        else:
            if d == mo and len(m.group("d")) == 1:
                return []  # "smoke 4/4", "9/9 posted": a ratio, not 4 April (a date is written 04/04)
            years = [year] + ([year + 1] if mo <= 2 and month >= 11 else []) + \
                ([year - 1] if mo >= 11 and month <= 2 else [])
            ymd = [(y, mo, d) for y in years]
    out = []
    for y, mo, d in ymd:
        try:
            out.append(dt.date(y, mo, d))
        except ValueError:
            pass  # 31/02, 12/25 (a US date): not a dd/mm day, nothing to say
    return out


def check_line(text: str, year: int, month: int) -> list[str]:
    """Messages for one line (empty list: fine)."""
    if IGNORE_MARKER in text:
        return []
    line = CODE.sub(lambda m: " " * len(m.group(0)), text)
    out = []
    for w in WEEKDAY.finditer(line):
        before, after = line[:w.start()], line[w.end():]
        if RANGE_BEFORE.search(before) or RANGE_AFTER.match(after):
            continue
        near = [m for m in (DATE_BEFORE.search(before), DATE_AFTER.match(after)) if m]
        # a date right before the weekday owns it ("11/12 (thứ Sáu), 12/12 ..."); else the one after it
        dates = [d for m in near[:1] for d in candidate_dates(m, year, month)]
        if not dates or any(d.weekday() == weekday_of(w) for d in dates):
            continue
        d = dates[0]
        out.append(f"'{w.group(0)}' is written next to {d.isoformat()}, which is a {EN[d.weekday()].capitalize()}. "
                   f"Compute it: date -d {d.isoformat()} +%A")
    return out


def year_for(path: str, today: dt.date) -> tuple[int, int]:
    m = PATH_YEAR.search(path)  # docs/sessions/2026-12-15-..., docs/audits/2026-12-10-S310-session/...
    return (int(m.group(1)), int(m.group(0)[5:7])) if m else (today.year, today.month)


def in_scope(path: str) -> bool:
    return path == PLAN or (path.startswith(SCOPE) and path.endswith(".md") and not path.startswith(SKIP))


def added_lines(root: Path, base: str, two_dot: bool = False) -> list[tuple[str, int, str]]:
    """(path, line number, text) of every line the change adds, committed or still in the working tree."""
    spec = [base, "HEAD"] if two_dot else [subprocess.run(["git", "-C", str(root), "merge-base", base, "HEAD"],
                                                          capture_output=True, text=True, check=True).stdout.strip()]
    r = subprocess.run(["git", "-C", str(root), "-c", "core.quotepath=off", "diff", "-U0", "--no-renames", "--no-color",
                        "--no-ext-diff", "--diff-filter=AM", *spec, "--", *SCOPE, PLAN],
                       capture_output=True, text=True, check=True)
    out, path, n = [], "", 0
    for ln in r.stdout.splitlines():
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else ""
        elif (m := HUNK.match(ln)):
            n = int(m.group(1))
        elif ln.startswith("+") and path and in_scope(path):
            out.append((path, n, ln[1:]))
            n += 1
    return out


def all_lines(root: Path, paths: list[str]) -> list[tuple[str, int, str]]:
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *paths], capture_output=True, text=True,
                       check=True)
    out = []
    for path in sorted(x for x in r.stdout.split("\0") if x and in_scope(x)):
        text = (root / path).read_text(encoding="utf-8", errors="replace")
        out.extend((path, i, ln) for i, ln in enumerate(text.splitlines(), 1))
    return out


def check(lines: list[tuple[str, int, str]], today: dt.date) -> list[Finding]:
    return [Finding(path, n, "Wrong weekday", msg, kind="weekday") for path, n, text in lines
            for msg in check_line(text, *year_for(path, today))]


def main(argv: list[str] | None = None, today: dt.date | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--base", help="read the lines added since this ref")
    src.add_argument("--all", nargs="+", metavar="PATH", help="read every line of these paths")
    ap.add_argument("--two-dot", action="store_true", help="diff base and HEAD directly (shallow CI checkout)")
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    a = ap.parse_args(argv)
    today = today or dt.date.today()
    try:
        lines = all_lines(a.root, a.all) if a.all else added_lines(a.root, a.base, a.two_dot)
    except subprocess.CalledProcessError as e:
        print(f"weekdays: git failed: {(e.stderr or '').strip()}", file=sys.stderr)
        return 2
    findings = check(lines, today)
    emit(findings, "error")
    print(f"weekdays: {len(lines)} lines read, {len(findings)} wrong weekday(s)")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
