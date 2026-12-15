#!/usr/bin/env python3
"""Jira comment HTML check (AA-1425, S313 lesson 217): Jira answers 400 INVALID_INPUT to a comment whose HTML has a
`<table>` inside an `<li>`, and its error text blames the embedded images (S285). Keep every table at the top level and
number the sections with `<p><strong>1. ...</strong></p>` instead of `<ol>`.

As a Claude Code PreToolUse hook (matcher mcp__claude_ai_Atlassian__addOrEditJiraIssueComment) it reads the hook JSON on
stdin and exits 2 with the reason on stderr; by hand it checks files:

  python3 tools/jira/check_comment_html.py draft.html        # exit 1 on a finding
Stdlib only.
"""
from __future__ import annotations

import json
import sys
from html.parser import HTMLParser
from typing import Any, Iterator

FIX = ("Jira refuses a <table> inside an <li> (400 INVALID_INPUT, with a message about images): put the table at the top "
       "level and write the item as <p><strong>1. ...</strong></p>")
VOID = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"})


class _Nesting(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.open: list[str] = []
        self.lines: list[int] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "table" and "li" in self.open:
            self.lines.append(self.getpos()[0])
        if tag == "li" and "li" in self.open and not {"ul", "ol"} & set(self.open[self._last("li"):]):
            del self.open[self._last("li"):]  # <li> without </li>: a new item closes the one before
        if tag not in VOID:
            self.open.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in self.open:
            del self.open[self._last(tag):]

    def _last(self, tag: str) -> int:
        return len(self.open) - 1 - self.open[::-1].index(tag)


def nested_tables(html: str) -> list[int]:
    """1-based lines of every <table> inside an open <li>."""
    p = _Nesting()
    p.feed(html)
    p.close()
    return p.lines


def strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def hook(stdin_text: str) -> int:
    try:
        event = json.loads(stdin_text or "{}")
    except json.JSONDecodeError:
        return 0  # not a hook call this check understands; Jira still validates the comment
    if any(nested_tables(s) for s in strings(event.get("tool_input")) if "<table" in s.lower()):
        print(f"BLOCKED: {FIX}", file=sys.stderr)
        return 2
    return 0


def main(argv: list[str]) -> int:
    if not argv:
        return hook(sys.stdin.read())
    bad = 0
    for path in argv:
        for line in nested_tables(open(path, encoding="utf-8").read()):
            print(f"{path}:{line}: {FIX}")
            bad = 1
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
