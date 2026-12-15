#!/usr/bin/env python3
"""Decision of running-script-edit-guard.sh (AA-1425 C, S313): a shell script is not edited while it runs.

bash reads a script as it goes, so an edit of a running script makes the run continue in a mix of old and new lines
(S247: a syntax error in the middle of a merge chain). Write the change to a new file name, or wait for the run to end.

Reads the PreToolUse hook input (JSON) on stdin. Exit 0: the edit may go ahead. Exit 2: refused, the reason on stderr.
Covered: Edit, Write and MultiEdit of a *.sh / *.bash file under a .tmp-session/ or tools/ folder that a live process
runs: its /proc/<pid>/cmdline is a shell with that file as the script (or the file run directly, which the kernel turns
into the same form). A relative script path is read against the process's own directory. An editor, `tail -f` or a
`bash -n` on the file is not a run. Any error passes: this hook saves a run, it protects nothing.

Test: python3 .claude/hooks/test_running_script_edit_guard.py
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

EDIT_TOOLS = ("Edit", "Write", "MultiEdit")
WATCHED = re.compile(r"/(?:\.tmp-session|tools)/.*\.(?:sh|bash)$")
SHELLS = frozenset({"bash", "sh", "zsh", "dash"})


def script_of(argv: list[str]) -> str | None:
    """The script file a shell process runs: `bash [options] <file> ...`; None for -c, -s, -n or no file."""
    if not argv or os.path.basename(argv[0]).lstrip("-") not in SHELLS:
        return None
    a = argv[1:]
    while a and a[0][:1] in ("-", "+"):
        if a[0] == "--":
            a = a[1:]
            break
        if not a[0].startswith("--") and re.search(r"[cns]", a[0][1:]):
            return None
        takes_value = re.fullmatch(r"[-+][A-Za-z]*[oO]", a[0]) or a[0] in ("--rcfile", "--init-file")
        a = a[2:] if takes_value else a[1:]
    return a[0] if a else None


def running(path: str, proc: Path = Path("/proc")) -> list[int]:
    """Process ids whose shell runs this file."""
    out = []
    for d in proc.iterdir():
        if not d.name.isdigit():
            continue
        try:
            argv = [x.decode("utf-8", "replace") for x in (d / "cmdline").read_bytes().split(b"\0")]
            script = script_of(argv[:-1] if argv and not argv[-1] else argv)
            if script and os.path.basename(script) == os.path.basename(path):
                cwd = os.readlink(d / "cwd") if not script.startswith("/") else "/"
                if os.path.realpath(os.path.join(cwd, script)) == path:
                    out.append(int(d.name))
        except OSError:  # the process ended, or belongs to another user
            continue
    return sorted(out)


def check(data: dict, proc: Path = Path("/proc")) -> str | None:
    if data.get("tool_name") not in EDIT_TOOLS:
        return None
    raw = (data.get("tool_input") or {}).get("file_path")
    if not isinstance(raw, str) or not raw:
        return None
    path = os.path.realpath(os.path.join(str(data.get("cwd") or os.getcwd()), os.path.expanduser(raw)))
    if not WATCHED.search(path):
        return None
    pids = running(path, proc)
    if not pids:
        return None
    return (f"BLOCKED by running_script_edit_guard: {path} is running now (pid {', '.join(map(str, pids[:5]))}). bash "
            f"reads a script as it goes, so this edit would mix old and new lines into that run (S247). Write the "
            f"change to a new file name, or wait until the run ends. The file was not changed.")


def main() -> int:
    try:
        msg = check(json.loads(sys.stdin.read()))
    except Exception as e:  # noqa: BLE001 - never block an edit on a hook bug; CI runs the tests
        print(f"running_script_edit_guard: {type(e).__name__}: {e} (edit allowed)", file=sys.stderr)
        return 0
    if msg:
        print(msg, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
