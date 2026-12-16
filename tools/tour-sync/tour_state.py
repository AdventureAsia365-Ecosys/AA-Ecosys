"""State of the tour sync check (AA-1428): which tour changes still owe a check, and the last check's result.

Shared by the hook (.claude/hooks/tour_change_guard.py, stop_dispatch.py) and by check.py. One small folder, always in
the MAIN checkout, also when the session or the tool runs in a worktree: <main>/.tmp-session/tour-sync/

  pending.json     the changes, written by the hook after a command that changed tour data
                   {"version": 1, "changes": [{"id", "changed_at", "kind", "command", "count", "issues", "waiting"?,
                   "removed"?}]}
                   "count" = runs of that command merged into the entry; "command" is a short label built from names
                   only (never the raw command: no tour id, no secret); "removed" = {issue: {"at", "why"}}, issues the
                   agent took off with `check.py issue AA-<n> --remove`, which a repeat of the command does not add again
  plan.json        when check.py printed the commands (an output older than this is refused)
  last-check.json  the result, written only by `check.py record`
  waiver.json      made by the tech lead in their own terminal, only read here:
                   {"reason": "...", "until": "2026-12-20"}; without "until" it covers the changes made before the file

Times are UTC ISO strings. A broken pending.json counts as one unknown change (a check is owed) until `check.py record`
passes and rewrites it; a broken last-check.json counts as no check; a broken waiver.json as no waiver.
"""

from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

CHECKOUT = Path(__file__).resolve().parents[2]
UTC = timezone.utc
# A limit of this developer tool (not a product threshold): how long a wait may be.
MAX_WAIT = timedelta(days=7)


def main_checkout(root: Path) -> Path:
    """The main checkout of `root`: itself, or for a git worktree the checkout its .git file points at."""
    try:
        text = (root / ".git").read_text(encoding="utf-8") if (root / ".git").is_file() else ""
    except OSError:
        text = ""
    m = re.match(r"gitdir:\s*(.+?)/\.git/worktrees/[^/\n]+\s*$", text)
    return Path(m.group(1)) if m and m.group(1).startswith("/") else root


def state_dir(root: Path | None = None) -> Path:
    root = root or Path(os.environ.get("CLAUDE_PROJECT_DIR") or CHECKOUT)
    return main_checkout(root) / ".tmp-session" / "tour-sync"


def now() -> datetime:
    return datetime.now(UTC)


def iso(t: datetime) -> str:
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(raw: object) -> datetime | None:
    """An ISO date or time; one without a zone is local time. None when unreadable."""
    try:
        t = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t.astimezone(UTC)


def read(path: Path) -> dict | None:
    """The JSON object in `path`; {} when the file is missing, None when it is broken."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


@contextlib.contextmanager
def locked(folder: Path):
    """One writer at a time: two Bash calls of one turn can end together."""
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / ".lock").open("w") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        yield


def changes(folder: Path) -> list[dict]:
    """Every recorded change. A broken file is one unknown change, as old as the file."""
    path = folder / "pending.json"
    data = read(path)
    rows = data.get("changes", []) if data is not None else None
    if isinstance(rows, list) and all(isinstance(r, dict) and parse_time(r.get("changed_at")) for r in rows):
        return rows
    try:
        at = datetime.fromtimestamp(path.stat().st_mtime, UTC)
    except OSError:
        return []
    return [{"id": "unreadable", "changed_at": iso(at), "kind": "unknown (pending.json is unreadable)",
             "command": "", "count": 1, "issues": []}]


def last_pass(folder: Path) -> datetime | None:
    """The time of the oldest output behind the last check, when that check passed."""
    data = read(folder / "last-check.json") or {}
    at = parse_time(data.get("oldest_output_at"))
    return at if data.get("result") == "PASS" and at and at <= now() else None


def owed(folder: Path) -> list[dict]:
    """The changes with no passing check newer than they are."""
    passed = last_pass(folder)
    return [c for c in changes(folder) if passed is None or parse_time(c["changed_at"]) >= passed]


def waiver(folder: Path, rows: list[dict]) -> str | None:
    """The waiver's reason when it covers every change in `rows`."""
    path = folder / "waiver.json"
    data = read(path)
    if not data or not rows or not str(data.get("reason") or "").strip():
        return None
    if data.get("until"):
        until = parse_time(data["until"])
        covered = bool(until and now() < until)
    else:
        made = datetime.fromtimestamp(path.stat().st_mtime, UTC)
        covered = all(parse_time(c["changed_at"]) <= made for c in rows)
    return str(data["reason"]).strip()[:200] if covered else None


def waiting(change: dict) -> bool:
    """The change waits for running jobs, until a date that has not passed."""
    until = parse_time((change.get("waiting") or {}).get("until"))
    return bool(until and now() < until)


def add_change(folder: Path, kind: str, command: str, issues: list[str]) -> dict:
    """Record a change; a repeat of the same command updates its entry (newest time, count + 1, wait dropped). An owed
    change and its issues are never dropped, however many there are; only those a check has passed leave the file."""
    with locked(folder):
        rows = owed(folder)
        cid = hashlib.sha256(f"{kind}|{command}".encode()).hexdigest()[:8]
        entry = next((r for r in rows if r.get("id") == cid), None)
        if entry is None:
            entry = {"id": cid, "kind": kind, "command": command, "count": 0, "issues": []}
            rows.append(entry)
        entry["changed_at"] = iso(now())
        entry["count"] = int(entry.get("count") or 0) + 1
        new = [i for i in issues if i not in (entry.get("removed") or {})]
        entry["issues"] = list(dict.fromkeys([*(entry.get("issues") or []), *new]))
        entry.pop("waiting", None)
        rows.sort(key=lambda r: r["changed_at"])
        write(folder / "pending.json", {"version": 1, "changes": rows})
    return entry
