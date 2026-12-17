#!/usr/bin/env python3
"""The agent memory index stays short (AA-1425 slice I, S314): MEMORY.md has at most --max entries.

Claude Code loads `~/.claude/projects/<workspace path with / as ->/memory/MEMORY.md` into every session of this
workspace, so each entry costs tokens in every turn of every lane. The orchestrator merges old entries (into the skills
or one combined entry) when the count passes the cap; this lint only counts, it never edits the memory files.

    python3 tools/docs/check_memory_cap.py                 # default path, cap 60
    python3 tools/docs/check_memory_cap.py --path <file> --max 60

An entry is a top-level list line (`- ...`), the index format of that file. No file (CI, another machine): passes.
Exit 0 within the cap or no file | 1 over the cap | 2 usage. Stdlib only, read only.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

# The cap: a lint argument (the root tools have no admin settings store; the tech lead set 60 in S314).
DEFAULT_MAX = 60
ENTRY = re.compile(r"^- \S")


def default_path(workspace: str | None = None) -> Path:
    ws = workspace or os.environ.get("AA_ECOSYS_ROOT", "/home/nghiep/projects/AA-Ecosys")
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", ws) / "memory" / "MEMORY.md"


def count_entries(text: str) -> int:
    return sum(1 for ln in text.splitlines() if ENTRY.match(ln))


def check(path: Path, cap: int) -> tuple[int, str]:
    if not path.is_file():
        return 0, f"OK no memory index at {path} (nothing to check)"
    n = count_entries(path.read_text(encoding="utf-8", errors="replace"))
    if n > cap:
        return 1, (f"OVER {path}: {n} entries, cap {cap}: merge {n - cap} or more (fold settled decisions into the "
                   f"skills or one combined entry); this lint never edits the file")
    return 0, f"OK {path}: {n} of {cap} entries"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--path", help="the MEMORY.md to count (default: this workspace's agent memory index)")
    ap.add_argument("--max", type=int, default=DEFAULT_MAX, help=f"most entries allowed (default {DEFAULT_MAX})")
    a = ap.parse_args(argv)
    if a.max < 1:
        ap.error("--max must be 1 or more")
    code, line = check(Path(a.path) if a.path else default_path(), a.max)
    print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
