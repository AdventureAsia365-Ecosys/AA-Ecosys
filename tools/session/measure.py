#!/usr/bin/env python3
"""Measure one session from its Claude Code transcripts (AA-1425 slice I): counts only, never message text.

The S313 process review (W per PR, lane median) was measured by hand with a scratch script. This tool makes it the
same number every session, so a process change can be compared with the sessions before it:

    W = input + 2 x cache_write + 0.1 x cache_read + 5 x output   (tokens weighted to input-token cost)

    python3 tools/session/measure.py S314                 # summary lines
    python3 tools/session/measure.py S314 --json          # the metrics dict record.py writes
    python3 tools/session/record.py measure S314          # write them into .tmp-session/S314-session.json

Where the transcripts are (Claude Code layout, `~/.claude/projects/<workspace path with / as ->/`, or
AA_TRANSCRIPTS_DIR): each orchestrator session is `<id>.jsonl` with a folder `<id>/` holding `custom-title.json`
(the host title, for example "2026-12-16-S314-AA-ECOSYS-dev"), `subagents/**/*.jsonl` (every subagent, workflow
agents under `subagents/workflows/<run>/`) and `workflows/<run>.json` (one workflow run: name, args, duration).
A session is every transcript whose title names it (`--session-id` picks them by id instead, for a session whose
title does not carry its number).

What is counted:
  w_orchestrator / w_subagents / w_total   W of the orchestrator transcripts, of every subagent, and both
  tool_calls            tool calls of the orchestrator
  snapshot_tool_calls   orchestrator tool calls up to and including the first `snapshot.py` call (target 1)
  first_pr_minutes      minutes from the first orchestrator message to the first PR opened (gh pr create /
                        ship_open_prs.py, not --help)
  tech_lead_messages    messages the tech lead typed (no hook, task notification, command or system text)
  lanes, lane_median_minutes, lane_median_w   the aa-lane workflow runs (tools/workflows/lane.js): count, median
                        duration and median W of their agents
  lanes_budgeted, lanes_over_budget   lanes launched with args.budget (millions of W) and how many used more
Usage of one API message appears on several transcript lines: it is counted once per message id.
Stdlib only, read only, no network.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import statistics
import sys
from pathlib import Path

SESSION_RE = re.compile(r"^S[0-9]{3,4}$")
PR_OPEN_RE = re.compile(r"gh pr create|ship_open_prs\.py")
SNAPSHOT_RE = re.compile(r"tools/session/snapshot\.py")
# A user line that is not the tech lead typing: hook output, task notifications, slash commands, system text.
NOT_HUMAN_RE = re.compile(r"\s*(<task-notification|\[SYSTEM|<system-reminder|<command|<local-command|Caveat|\[Request)")
LANE_WORKFLOWS = ("aa-lane",)


def default_dir(workspace: str | None = None) -> Path:
    if os.environ.get("AA_TRANSCRIPTS_DIR"):
        return Path(os.environ["AA_TRANSCRIPTS_DIR"])
    ws = workspace or os.environ.get("AA_ECOSYS_ROOT", "/home/nghiep/projects/AA-Ecosys")
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", ws)


def weighted(u: dict) -> float:
    return (u.get("input_tokens", 0) + 2 * u.get("cache_creation_input_tokens", 0)
            + 0.1 * u.get("cache_read_input_tokens", 0) + 5 * u.get("output_tokens", 0))


def ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _lines(path: Path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except OSError:
        return


def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def parse(path: Path) -> dict:
    """Counts of one transcript: usage per message id, tool calls in order, human messages, first / last time."""
    usage: dict[str, dict] = {}
    tools: list[tuple[dt.datetime, str]] = []
    seen_tools: set[str] = set()
    human = 0
    t0 = t1 = None
    for r in _lines(path):
        if r.get("type") not in ("assistant", "user") or "timestamp" not in r:
            continue
        try:
            t = ts(r["timestamp"])
        except ValueError:
            continue
        t0 = t0 or t
        t1 = t
        m = r.get("message") or {}
        c = m.get("content")
        if r["type"] == "assistant":
            if isinstance(m.get("usage"), dict):
                usage[m.get("id") or f"line{len(usage)}"] = m["usage"]
            for b in c if isinstance(c, list) else []:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    tid = b.get("id") or f"t{len(tools)}"
                    if tid in seen_tools:
                        continue
                    seen_tools.add(tid)
                    tools.append((t, json.dumps(b.get("input", {}), ensure_ascii=False)))
        else:
            if isinstance(c, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                continue
            txt = _text(c)
            if txt.strip() and not r.get("isMeta") and not NOT_HUMAN_RE.match(txt):
                human += 1
    return {"w": sum(weighted(u) for u in usage.values()), "tools": tools, "human": human, "t0": t0, "t1": t1}


def find_sessions(root: Path, session: str) -> list[str]:
    """Ids of the orchestrator transcripts whose host title names the session (S314 matches "...-S314-...")."""
    word = re.compile(rf"(?<![A-Za-z0-9]){re.escape(session)}(?![0-9])")
    out = []
    for title in sorted(root.glob("*/custom-title.json")):
        try:
            name = json.loads(title.read_text(encoding="utf-8")).get("customTitle", "")
        except (OSError, ValueError):
            continue
        if word.search(str(name)) and (root / f"{title.parent.name}.jsonl").exists():
            out.append(title.parent.name)
    return out


def lane_runs(folder: Path) -> list[dict]:
    """The aa-lane workflow runs of one orchestrator session: key, minutes, W of their agents."""
    out = []
    for run in sorted((folder / "workflows").glob("*.json")):
        try:
            meta = json.loads(run.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(meta, dict):
            continue
        script = str(meta.get("scriptPath") or "")
        if meta.get("workflowName") not in LANE_WORKFLOWS and not script.endswith("/lane.js"):
            continue
        agents = (folder / "subagents" / "workflows" / str(meta.get("runId") or run.stem)).glob("*.jsonl")
        args = meta.get("args") if isinstance(meta.get("args"), dict) else {}
        budget = args.get("budget")
        out.append({"key": str(args.get("key") or run.stem),
                    "minutes": (meta.get("durationMs") or 0) / 60000,
                    "w": sum(parse(p)["w"] for p in agents),
                    # lane.js args.budget (AA-1425 slice I): millions of W; lanes launched before it have none
                    "budget_w": budget * 1e6 if isinstance(budget, (int, float)) and not isinstance(budget, bool)
                    and budget > 0 else None})
    return out


def measure(root: Path, ids: list[str]) -> dict:
    """The session metrics (record.py field names) over the given orchestrator transcripts."""
    if not ids:
        raise ValueError(f"no transcript for this session under {root}")
    orch = [parse(root / f"{i}.jsonl") for i in ids]
    orch = [o for o in orch if o["t0"]]
    if not orch:
        raise ValueError("the session transcripts hold no message")
    orch.sort(key=lambda o: o["t0"])
    start = orch[0]["t0"]
    tools = sorted((t for o in orch for t in o["tools"]), key=lambda x: x[0])
    sub_w = 0.0
    lanes: list[dict] = []
    for i in ids:
        folder = root / i
        sub_w += sum(parse(p)["w"] for p in folder.glob("subagents/**/*.jsonl"))
        lanes += lane_runs(folder)
    w_orch = sum(o["w"] for o in orch)
    m: dict = {"w_orchestrator": round(w_orch), "w_subagents": round(sub_w), "w_total": round(w_orch + sub_w),
               "tool_calls": len(tools), "tech_lead_messages": sum(o["human"] for o in orch), "lanes": len(lanes)}
    first_pr = next((t for t, inp in tools if PR_OPEN_RE.search(inp) and "--help" not in inp), None)
    if first_pr is not None:
        m["first_pr_minutes"] = round((first_pr - start).total_seconds() / 60)
    snap = next((n for n, (_t, inp) in enumerate(tools, 1) if SNAPSHOT_RE.search(inp)), None)
    if snap is not None:
        m["snapshot_tool_calls"] = snap
    if lanes:
        m["lane_median_minutes"] = round(statistics.median(x["minutes"] for x in lanes))
        m["lane_median_w"] = round(statistics.median(x["w"] for x in lanes))
        budgeted = [x for x in lanes if x["budget_w"]]
        if budgeted:
            m["lanes_budgeted"] = len(budgeted)
            m["lanes_over_budget"] = sum(1 for x in budgeted if x["w"] > x["budget_w"])
    return m


def with_per_pr(m: dict, merged: int | None) -> dict:
    if merged and m.get("w_total") is not None:
        m["w_per_pr"] = round(m["w_total"] / merged)
    return m


def mega(n: float) -> str:
    return f"{n / 1e6:.1f}M"


def summary(session: str, m: dict) -> list[str]:
    lines = [f"{session}: W {mega(m['w_total'])} (orchestrator {mega(m['w_orchestrator'])}, subagents "
             f"{mega(m['w_subagents'])})" + (f", W per PR {mega(m['w_per_pr'])}" if "w_per_pr" in m else "")]
    lines.append(f"{session}: {m['tool_calls']} orchestrator tool calls, snapshot step "
                 f"{m.get('snapshot_tool_calls', 'not found')}, first PR at "
                 f"{m.get('first_pr_minutes', 'none')} min, {m['tech_lead_messages']} tech lead messages")
    if m["lanes"]:
        lines.append(f"{session}: {m['lanes']} lanes, median {m['lane_median_minutes']} min and "
                     f"{mega(m['lane_median_w'])} W" + (f", {m['lanes_over_budget']} of {m['lanes_budgeted']} with a "
                                                        f"budget over it" if "lanes_budgeted" in m else ""))
    else:
        lines.append(f"{session}: no aa-lane workflow run")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("session")
    ap.add_argument("--dir", help="transcript folder (default AA_TRANSCRIPTS_DIR or ~/.claude/projects/<workspace>)")
    ap.add_argument("--session-id", action="append", default=[], help="orchestrator transcript id (repeatable); "
                                                                       "default: every transcript titled with the session")
    ap.add_argument("--prs", type=int, help="PRs merged in the session, for W per PR")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not SESSION_RE.match(a.session):
        ap.error(f"session must look like S314, got {a.session!r}")
    root = Path(a.dir) if a.dir else default_dir()
    try:
        m = with_per_pr(measure(root, a.session_id or find_sessions(root, a.session)), a.prs)
    except ValueError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    print(json.dumps(m, indent=1) if a.json else "\n".join(summary(a.session, m)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
