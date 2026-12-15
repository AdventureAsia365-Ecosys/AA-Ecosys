#!/usr/bin/env python3
"""Stop reminder (AA-1420, S313): the live session checklist was not updated in a turn that did work.

The session rule (steering session-workflow.md, skill aa-session): the orchestrator keeps
.tmp-session/S<nnn>-checklist.md up to date after every step. It depended on the agent remembering. This check runs
inside the one Stop dispatcher (stop_dispatch.py, part 3) and refuses the stop ONCE with a short reminder when all of
these hold:
- the event is Stop (the main session; a SubagentStop is never reminded) and `stop_hook_active` is not set (so it
  never loops: the next stop goes through);
- a checklist changed in the last 24 h exists (an AA session is running; else there is nothing to update);
- the current turn did work: since the last prompt of the person, the main session called a writing tool (Edit, Write,
  MultiEdit, NotebookEdit), launched a Workflow or an Agent, or ran a Bash step that moves state (git commit / merge /
  rebase / worktree add, a ship_* tool, gh pr / gh workflow, terraform, ecsx, curl to a live endpoint);
- the checklist's last change is older than that prompt.
Anything unreadable (no transcript, a prompt older than the last 4 MB of it, a bad timestamp) means no reminder.

Test: python3 .claude/hooks/test_stop_checklist.py
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

TAIL_BYTES = 4 * 1024 * 1024
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit", "Workflow", "Agent", "Task"}
STEP_COMMAND = re.compile(
    r"\bgit\b[^;&|\n]*\b(commit|merge|rebase|cherry-pick|worktree +add)\b"
    r"|\bship_[a-z_]+\.py\b|\bgh +(pr|workflow|run) +(create|merge|run|rerun|edit|ready|close)\b"
    r"|\bterraform\b|\becsx\.sh\b|\bcurl\b[^\n]*lumiguides\.it\.com")


def _ts(entry: dict) -> float | None:
    raw = entry.get("timestamp")
    if not isinstance(raw, str):
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _is_prompt(entry: dict) -> bool:
    """A message the person typed (not a tool result, not a meta / injected line, not a subagent's)."""
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain"):
        return False
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, str):
        return bool(content.strip())
    if isinstance(content, list):
        kinds = {c.get("type") for c in content if isinstance(c, dict)}
        return "text" in kinds and "tool_result" not in kinds
    return False


def _steps(entry: dict) -> int:
    if entry.get("type") != "assistant" or entry.get("isSidechain"):
        return 0
    n = 0
    for c in (entry.get("message") or {}).get("content") or []:
        if not isinstance(c, dict) or c.get("type") != "tool_use":
            continue
        name = c.get("name") or ""
        if name in WRITE_TOOLS:
            n += 1
        elif name == "Bash":
            cmd = (c.get("input") or {}).get("command") or ""
            if isinstance(cmd, str) and STEP_COMMAND.search(cmd):
                n += 1
    return n


def turn_work(transcript: Path) -> tuple[float | None, int]:
    """(time of the person's last prompt, steps done after it); (None, 0) when the turn cannot be read."""
    try:
        size = transcript.stat().st_size
        with transcript.open("rb") as fh:
            fh.seek(max(0, size - TAIL_BYTES))
            data = fh.read().decode("utf-8", errors="replace")
    except OSError:
        return None, 0
    lines = data.splitlines()
    if size > TAIL_BYTES:
        lines = lines[1:]  # the first line may be cut
    steps = 0
    for line in reversed(lines):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        if not isinstance(entry, dict):
            continue
        if _is_prompt(entry):
            return _ts(entry), steps
        steps += _steps(entry)
    return None, 0


def check(data: dict, checklist: Path | None) -> str | None:
    """The reminder text, or None to let the session stop."""
    if data.get("hook_event_name", "Stop") != "Stop" or data.get("stop_hook_active"):
        return None
    if checklist is None or not data.get("transcript_path"):
        return None
    started, steps = turn_work(Path(data["transcript_path"]))
    if started is None or steps == 0:
        return None
    try:
        if checklist.stat().st_mtime >= started:
            return None
    except OSError:
        return None
    return (f"Checklist: {checklist.name} was not updated in this turn, which did {steps} step(s) (edits, commits, "
            "lanes, ship or deploy runs). Tick what is done and add what is new or waiting (one line each, with the "
            "evidence or the blocker), then end the turn. Reminder once per turn (AA-1420).")
