#!/usr/bin/env python3
"""Decision of kit-core-edit-guard.sh (AA-994, root ADR 0016 decision 8): agents never edit a vendored kit core copy.

Reads the PreToolUse hook input (JSON) on stdin. Exit 0: the edit may go ahead. Exit 2: refused, the reason on stderr.
Exit 3: the input is not a JSON object; the wrapper then decides from the raw text (fail closed for an edit tool on a
core path), as it does for any other failure of this script (S310 hook test: a 200 KB Write passed as one argv argument
made python fail and the hook let the edit through).

Blocks a file path that has a `_kit/core/` or `ui/core/` folder in it (globs `**/_kit/core/**`, `**/ui/core/**`)
unless the file is the canonical copy: AA-CIS-App `frontend/app/_kit/core/`. The canonical copy is recognised
  - by git: the file's repo has an `origin` ending in `AA-CIS-App` and the path inside it starts with
    `frontend/app/_kit/core/` (works in CIS worktrees under .tmp-session/wt/ too), or
  - by path: it contains `apps/AA-CIS-App/frontend/app/_kit/core/`.
The path is normalised first (`..`, symlinks), and a relative path is read against the hook input's `cwd`.
Any other tool passes: the integrity check in each app's CI is the real gate, this hook only saves wasted work.
Test: bash .claude/hooks/test_kit_core_edit_guard.sh
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
COPY = re.compile(r"(^|/)(_kit|ui)/core/")
CANON_REL = "frontend/app/_kit/core/"


def _git(d: str, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", d, *args], capture_output=True, text=True, timeout=5)
    except Exception:  # noqa: BLE001 - no git: the path rule alone decides
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def check(data: dict) -> str | None:
    """None when the edit may go ahead, else the refusal message."""
    if data.get("tool_name") not in EDIT_TOOLS:
        return None
    ti = data.get("tool_input") or {}
    if not isinstance(ti, dict):
        raise ValueError("tool_input is not an object")
    raw = ti.get("file_path") or ti.get("notebook_path") or ""
    if not isinstance(raw, str) or not raw:
        return None
    cwd = data.get("cwd") or os.getcwd()
    path = os.path.realpath(os.path.join(str(cwd), os.path.expanduser(raw)))
    if not COPY.search(path):
        return None
    if "/apps/AA-CIS-App/" + CANON_REL in path:
        return None
    d = os.path.dirname(path)
    while d and d != "/" and not os.path.isdir(d):
        d = os.path.dirname(d)
    top = _git(d, "rev-parse", "--show-toplevel") if d else ""
    if top:
        rel = os.path.relpath(path, os.path.realpath(top))
        origin = _git(d, "remote", "get-url", "origin")
        if re.search(r"[/:]AA-CIS-App(\.git)?/?$", origin) and rel.startswith(CANON_REL):
            return None
    return (
        f"BLOCKED: {raw} is a vendored copy of the UI kit core (root ADR 0016). "
        "Edit the CIS canonical copy (AA-CIS-App frontend/app/_kit/core), then sync: "
        "tools/kit/kit-sync.sh <portal|crm-web|booking|tripplanner>. Never edit the copy; "
        "CI integrity (core/check-kit-copy.mjs) rejects it anyway. "
        "App-only parts go in the app's local/ folder or barrel."
    )


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (ValueError, UnicodeDecodeError):
        return 3
    if not isinstance(data, dict):
        return 3
    msg = check(data)
    if msg:
        print(msg, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
