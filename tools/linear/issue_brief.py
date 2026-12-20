#!/usr/bin/env python3
"""Read Linear issues in a few lines each (AA-1425, S314). Read-only: this file sends queries, never a mutation.

Why: one connector `get_issue` or `list_comments` answer is 5 to 30 thousand characters (descriptions with link markup,
author and attachment fields), and the orchestrator re-reads it in every later turn. The session start of S314 loaded
three times the text of the one before. This prints what a decision needs: state, the Done-when lines, the newest
comments cut to a length. The whole issue goes to a file when a lane needs it.

    python3 tools/linear/issue_brief.py AA-1158 AA-1189                 # state + Done-when + newest comment
    python3 tools/linear/issue_brief.py AA-1004 --comments 3 --chars 800
    python3 tools/linear/issue_brief.py AA-1428 --save .tmp-session/S314  # also <dir>/AA-1428.json for context_pack.py

The key comes from linear_api.py (Secrets Manager, in memory only). Exit 1 when an issue does not exist.

Settings check (AA-1449, tech lead S279: every threshold, limit, window or retention value is an admin-editable setting):
a Done-when or Scope line that names a number with a unit (days, weeks, months, years, hours, minutes, %, USD, VND, and
the Vietnamese ngày / tuần / tháng / năm / giờ / phút) and not the word "setting" is printed as a WARN line under the
brief, so the number is made a setting (or the line says why not) before a lane codes it. plan_sync.py --validate
applies the same check to the plan's open criteria and next-steps lines. A warning, never an exit code.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

QUERY = """query($id: String!) { issue(id: $id) { identifier title description url priorityLabel dueDate updatedAt
  state { name } project { name } parent { identifier }
  comments(first: 100) { nodes { body createdAt user { name } } } } }"""
ISSUE_ID = re.compile(r"^AA-\d+$")
LINK_TAG = re.compile(r"<issue\b[^>]*\blabel=\"(AA-\d+)\"[^>]*/?>(?:</issue>)?")
MD_LINK = re.compile(r"\[(AA-\d+)\]\(<?https?://linear\.app/[^)]*\)")
UNIT_NUMBER = re.compile(
    r"(?<![\w./:-])\d+(?:[.,]\d+)?\s?(?:%|(?:days?|weeks?|months?|years?|hours?|h|minutes?|min|usd|vnd|ngày|tuần|tháng"
    r"|năm|giờ|phút)(?!\w)(?!\s?\d))|(?<!\w)(?:usd|vnd|\$)\s?\d", re.I)  # "tháng 12 năm 2026" is a date
SETTING_WORD = re.compile(r"\bsettings?\b", re.I)


def plain(text: str) -> str:
    """Linear's issue link markup reduced to the issue id."""
    return MD_LINK.sub(r"\1", LINK_TAG.sub(r"\1", text or ""))


def section(description: str, heading: str = "done when") -> str:
    """The body of the first `## <heading>` section, or ''. Headings inside a collapsible block end it too."""
    out, on = [], False
    for line in plain(description).splitlines():
        if re.match(r"^\s{0,3}(#{1,6}\s|>>>|\+\+\+)", line):
            if on:
                break
            on = line.strip("# *:").lower().startswith(heading)
            continue
        if on and line.strip():
            out.append(line.rstrip())
    return "\n".join(out)


def unsettled_numbers(text: str) -> list[str]:
    """The lines of text that name a number with a unit and not the word "setting" (AA-1449)."""
    return [ln.strip() for ln in plain(text).splitlines() if UNIT_NUMBER.search(ln) and not SETTING_WORD.search(ln)]


def settings_warnings(description: str) -> list[str]:
    """WARN lines for the Done-when and Scope sections of an issue description."""
    out = []
    for heading in ("done when", "scope"):
        out += [f"WARN {heading}: a number with a unit and no 'setting': {ln}"
                for ln in unsettled_numbers(section(description, heading))]
    return out


def cut(text: str, limit: int) -> str:
    text = text.strip()
    return text if len(text) <= limit else f"{text[:limit].rstrip()} … [{len(text) - limit} more characters]"


def brief(issue: dict, comments: int = 1, chars: int = 600) -> str:
    nodes = sorted(issue["comments"]["nodes"], key=lambda c: c["createdAt"], reverse=True)
    meta = [issue["state"]["name"], issue.get("priorityLabel") or "No priority", (issue.get("project") or {}).get("name") or "no project"]
    if issue.get("parent"):
        meta.append(f"parent {issue['parent']['identifier']}")
    if issue.get("dueDate"):
        meta.append(f"due {issue['dueDate']}")
    lines = [f"{issue['identifier']}  {issue['title']}", f"  {' · '.join(meta)} · updated {issue['updatedAt'][:10]}",
             "  Done when:"]
    done = section(issue.get("description") or "")
    lines += [f"    {x}" for x in done.splitlines()] or ["    (no Done-when section)"]
    lines += [f"  {w}" for w in settings_warnings(issue.get("description") or "")]
    for c in nodes[:comments]:
        who = (c.get("user") or {}).get("name") or "integration"
        lines.append(f"  Comment {c['createdAt'][:10]} ({who}), {len(nodes)} in all:")
        lines += [f"    {x}" for x in cut(plain(c["body"]), chars).splitlines() if x.strip()]
    if not nodes:
        lines.append("  No comments.")
    return "\n".join(lines)


def for_pack(issue: dict) -> dict:
    """The shape tools/workflows/context_pack.py reads."""
    return {"id": issue["identifier"], "title": issue["title"], "description": issue.get("description") or "",
            "status": issue["state"]["name"], "url": issue["url"], "comments": issue["comments"]["nodes"]}


def main(argv: list[str] | None = None, fetch=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("issues", nargs="+", metavar="AA-n")
    ap.add_argument("--comments", type=int, default=1, help="newest comments to show (1)")
    ap.add_argument("--chars", type=int, default=600, help="cut a comment at this many characters (600)")
    ap.add_argument("--save", type=Path, metavar="DIR", help="also write the whole issue to DIR/AA-n.json")
    a = ap.parse_args(argv)
    bad = [i for i in a.issues if not ISSUE_ID.match(i)]
    if bad:
        ap.error(f"not an issue id: {', '.join(bad)}")
    if fetch is None:
        from linear_api import api_key, gql
        key = api_key()

        def fetch(ident: str) -> dict | None:
            return gql(key, QUERY, {"id": ident})["issue"]
    rc = 0
    for n, ident in enumerate(a.issues):
        issue = fetch(ident)
        if n:
            print()
        if not issue:
            print(f"{ident}  not found")
            rc = 1
            continue
        print(brief(issue, a.comments, a.chars))
        if a.save:
            a.save.mkdir(parents=True, exist_ok=True)
            path = a.save / f"{ident}.json"
            path.write_text(json.dumps(for_pack(issue), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"  saved {path}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
