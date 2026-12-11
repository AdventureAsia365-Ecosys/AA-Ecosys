#!/usr/bin/env python3
"""Replay aa_shell_guard.py over past Bash commands (AA-1024 G2): hit counts per rule, for false-positive review.

    python3 .claude/hooks/replay_shell_guard.py                       # this machine's AA-Ecosys transcripts
    python3 .claude/hooks/replay_shell_guard.py --out hits.jsonl a.jsonl b.jsonl

Reads Claude Code transcripts (read-only; default ~/.claude/projects/-home-nghiep-projects-AA-Ecosys/*.jsonl), takes
every Bash tool_use command once (deduplicated by text and working directory), runs the hook's rules on it from the
directory it was typed in (the transcript's `cwd`: rules that read paths, such as KIT-1, depend on it; S311 review). A
lane worktree deleted since stands for its repo's main checkout (`.tmp-session/wt/<lane>-cis[-x]/frontend` ->
apps/AA-CIS-App/frontend); another missing folder, or --root-cwd, falls back to the workspace root. Prints, per rule,
how many commands it would refuse. RAM-1 depends on the live memory, so the replay counts the commands the heavy
classifier picks (they are refused only while memory is low), plus the lane pytest runs it refuses whatever the
memory. Scripts a command ran are read from disk as they are now (a script deleted since is skipped). --out writes
every hit (rule, detail, command, cwd) as JSON lines for review. Prints no command text unless --show N is given.
Nothing is written except --out.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aa_shell_guard as guard  # noqa: E402

DEFAULT_GLOB = os.path.expanduser("~/.claude/projects/-home-nghiep-projects-AA-Ecosys/*.jsonl")
# the repo key in a lane worktree's name (.tmp-session/wt/s311-l4-<topic>-<repo>[-<detail>]) -> its main checkout
WT_REPOS = {"cis": "apps/AA-CIS-App", "booking": "apps/AA-Booking", "partner": "apps/AA-Partner",
            "tp": "apps/AA-TripPlanner-Web", "website": "apps/AA-Website", "infra": "infra/AA-CIS-Infra", "root": ""}


def resolve_cwd(cwd: str | None, root: Path) -> str | None:
    """The directory to replay a command from: its own, a deleted lane worktree's main checkout, else None (root)."""
    if not cwd:
        return None
    if os.path.isdir(cwd):
        return cwd
    m = re.match(r"^(.*?/\.tmp-session/wt/)([^/]+)(/.*)?$", cwd)
    if m:
        keys = re.findall(r"-(" + "|".join(WT_REPOS) + r")(?=-|$)", m.group(2))
        if keys:
            main = os.path.normpath(os.path.join(str(root), WT_REPOS[keys[-1]]) + (m.group(3) or ""))
            if os.path.isdir(main):
                return main
    return None


def commands(paths: list[str]):
    """Yield (command, cwd) for every Bash tool_use command in the transcripts (cwd None when not recorded)."""
    for p in paths:
        try:
            fh = open(p, encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                if '"name":"Bash"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                content = ((d.get("message") or {}).get("content")) or []
                if not isinstance(content, list):
                    continue
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "tool_use" and item.get("name") == "Bash":
                        cmd = (item.get("input") or {}).get("command")
                        if isinstance(cmd, str) and cmd.strip():
                            cwd = d.get("cwd")
                            yield cmd, (cwd if isinstance(cwd, str) else None)


def replay(cmds, proc_low: bool = False, root_cwd: bool = False) -> tuple[int, Counter, list[dict], int]:
    """cmds: commands, or (command, cwd) pairs."""
    seen: set[tuple[str, str | None]] = set()
    hits: list[dict] = []
    counts: Counter = Counter()
    heavy = 0
    for item in cmds:
        cmd, cwd = item if isinstance(item, tuple) else (item, None)
        cwd = None if root_cwd else resolve_cwd(cwd, guard.ROOT)
        if (cmd, cwd) in seen:
            continue
        seen.add((cmd, cwd))
        try:
            # memory unreadable -> RAM-1 never fires here
            r = guard.check(cmd, cwd=Path(cwd) if cwd else None, proc=Path("/nonexistent-proc"))
        except Exception as e:  # noqa: BLE001 - report, keep going
            counts["ERROR"] += 1
            hits.append({"rule": "ERROR", "detail": f"{type(e).__name__}: {e}", "command": cmd, "cwd": cwd})
            continue
        if r:
            counts[r.rule] += 1
            hits.append({"rule": r.rule, "detail": r.detail, "command": cmd, "cwd": cwd})
        texts = guard.texts_of(cmd)
        if any(guard.heavy_command(w) for t in texts for w in guard.simple_commands(t.skeleton)):
            heavy += 1
    return len(seen), counts, hits, heavy


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("paths", nargs="*", help="transcript .jsonl files (default: this project's transcripts)")
    ap.add_argument("--out", help="write every hit as JSON lines here")
    ap.add_argument("--show", type=int, default=0, help="print the first N hit commands per rule (truncated)")
    ap.add_argument("--root-cwd", action="store_true", help="run every command from the workspace root")
    a = ap.parse_args(argv)
    paths = a.paths or sorted(glob.glob(DEFAULT_GLOB))
    total, counts, hits, heavy = replay(commands(paths), root_cwd=a.root_cwd)
    print(f"transcripts: {len(paths)}  distinct (Bash command, directory) pairs: {total}")
    for rule in guard.RULE_IDS:
        if rule == "RAM-1":
            print(f"  RAM-1   heavy commands (refused only while MemAvailable is low): {heavy}; refused whatever the "
                  f"memory (lane pytest -n > 2 / whole test directory): {counts.get(rule, 0)}")
        else:
            print(f"  {rule:7} would refuse: {counts.get(rule, 0)}")
    if counts.get("ERROR"):
        print(f"  ERROR   hook errors: {counts['ERROR']}")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            for h in hits:
                fh.write(json.dumps(h, ensure_ascii=False) + "\n")
    if a.show:
        for rule in sorted(counts):
            print(f"--- {rule}")
            for h in [x for x in hits if x["rule"] == rule][:a.show]:
                print("   ", h["detail"][:100], "::", h["command"].replace("\n", "\\n")[:160])
    return 0


if __name__ == "__main__":
    sys.exit(main())
