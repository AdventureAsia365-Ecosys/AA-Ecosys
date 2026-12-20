#!/usr/bin/env python3
"""Write the session record as work happens (AA-1419): one call per verified issue, decision or piece of evidence.

The close generator (tools/session/close_outputs.py, AA-1285 / AA-1286) renders the log, index row, backlog line, Notion
HOT block and plan.json from `.tmp-session/S<nnn>-session.json`. Until S313 that record was written at the end from
the session's recall. This tool appends to it while the session runs, with a timestamp, so the close only adds the
fields that need the final snapshot (status, snapshot, left, next_session, notes, jira result).

    python3 tools/session/record.py add S313 result --issue AA-1418 --pr root#1280 --evidence "snapshot.py 1 call, 3 sections match" \\
        --project "Data Platform — Schema, Ops & Scale" --jira-text "Kiểm trạng thái đầu phiên tự động" --shipped \\
        --text "Snapshot tool live on Dev"
    python3 tools/session/record.py add S313 decision --text "Nghiệp: process optimisation goes first"
    python3 tools/session/record.py add S313 closed --issue AA-1418 --text "Done: verify live in the log"
    python3 tools/session/record.py metric S313 --tool-calls 412 --first-pr-minutes 55 --interventions 2
    python3 tools/session/record.py measure S314                # transcript metrics (measure.py): W, lanes, first PR
    python3 tools/session/record.py lessons S313                # link .tmp-session/S313-lessons-pending.md
    python3 tools/session/record.py todo S313                   # what the close still has to fill, pending lessons

Every `add` writes a `journal` entry and mirrors it where close_outputs reads it:
  result   -> results[] (issues, text, prs, evidence)       decision -> decisions[] (time HH:MM, text)
  evidence -> evidence[]                                     closed / created -> closed[] / created[] (issue ids)
  lesson / note -> journal only (lessons live in the pending file until the close moves them to skill/aa-lessons)
A shipped result with --jira-text (or --jira) is what tools/session/jira_drafts.py turns into a Jira draft, under the
epic of its app (from --project, else the --pr repos); --jira overrides with a feature story or topic issue.

The record file is gitignored scratch (`.tmp-session/`, workspace root from AA_ECOSYS_ROOT, default the main
checkout); `--record PATH` names another file (tests). Writes are atomic (temp file + rename). Stdlib only, no network.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import close_outputs  # noqa: E402
import measure  # noqa: E402

WORKSPACE = Path(os.environ.get("AA_ECOSYS_ROOT", "/home/nghiep/projects/AA-Ecosys"))
SESSION_RE = re.compile(r"^S[0-9]{3,4}$")
ISSUE_RE = re.compile(r"^AA-[0-9]+$")
JIRA_RE = re.compile(r"^[A-Z][A-Z0-9]+-[0-9]+$")
KINDS = ("result", "decision", "evidence", "closed", "created", "lesson", "note")
MIRROR_LIST = {"closed": "closed", "created": "created"}
METRICS = ("tool_calls", "snapshot_tool_calls", "first_pr_minutes", "interventions")
# Written by `record.py measure` from the transcripts (measure.py, AA-1425 slice I); the four above can still be set by hand.
MEASURED = ("w_total", "w_orchestrator", "w_subagents", "w_per_pr", "tool_calls", "snapshot_tool_calls",
            "first_pr_minutes", "tech_lead_messages", "lanes", "lane_median_minutes", "lane_median_w",
            "lanes_budgeted", "lanes_over_budget")


def record_path(session: str, override: str | None = None) -> Path:
    return Path(override) if override else WORKSPACE / ".tmp-session" / f"{session}-session.json"


def now_local() -> dt.datetime:
    return dt.datetime.now().astimezone()


def stamp(t: dt.datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M%z")


def skeleton(session: str, t: dt.datetime) -> dict:
    """A new record: the fields that grow during the session; the close fills the rest (close_outputs --check)."""
    return {"schema": "session-record.v1", "session": session, "date": t.date().isoformat(), "agent": "Claude Code",
            "decisions": [], "results": [], "closed": [], "created": [], "journal": [],
            "metrics": {"started_at": stamp(t)}}


def load(path: Path, session: str, t: dt.datetime) -> dict:
    if not path.exists():
        return skeleton(session, t)
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("session") != session:
        raise ValueError(f"{path} is the record of {rec.get('session')}, not {session}")
    return rec


def save(path: Path, rec: dict) -> None:
    problems = close_outputs.plan_sync.safety_problems(json.dumps(rec, ensure_ascii=False))
    if problems:  # the record feeds the public repo: refuse an account ID or an ARN at once, not at the close
        raise ValueError("public safety: " + "; ".join(problems))
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name, dir=str(path.parent))
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, path)


def entry_errors(entry: dict) -> list[str]:
    """The journal item against the schema's own definition (one source for the shape)."""
    schema = close_outputs.load_schema()
    node = schema["properties"]["journal"]["items"]
    return close_outputs.schema_errors(entry, node, schema, "$.journal[+]")


def add(rec: dict, kind: str, text: str, t: dt.datetime, issues: list[str] = (), prs: list[str] = (),
        evidence: list[str] = (), jira: list[str] = (), jira_text: str | None = None,
        shipped: bool = False, project: str | None = None) -> dict:
    """Append one journal entry and mirror it into the field close_outputs reads. Returns the entry."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    bad = [i for i in issues if not ISSUE_RE.match(i)] + [k for k in jira if not JIRA_RE.match(k)]
    if bad:
        raise ValueError(f"not an issue / Jira key: {', '.join(bad)}")
    if kind in ("result", "closed", "created") and not issues:
        raise ValueError(f"{kind} needs --issue")
    if (jira or jira_text or shipped or project) and kind != "result":
        raise ValueError("--jira / --jira-text / --shipped / --project belong to a result")
    entry: dict = {"at": stamp(t), "kind": kind, "text": text.strip()}
    for key, value in (("issues", list(issues)), ("prs", list(prs)), ("evidence", list(evidence)),
                       ("jira", list(jira))):
        if value:
            entry[key] = value
    if jira_text:
        entry["jira_text"] = jira_text.strip()
    if project and project.strip():
        entry["project"] = project.strip()
    if shipped:
        entry["shipped"] = True
    errs = entry_errors(entry)
    if errs:
        raise ValueError("; ".join(errs))
    rec.setdefault("journal", []).append(entry)
    if kind == "result":
        res = {"issues": list(issues), "text": entry["text"]}
        if prs:
            res["prs"] = list(prs)
        if evidence:
            res["evidence"] = list(evidence)
        rec.setdefault("results", []).append(res)
    elif kind == "decision":
        rec.setdefault("decisions", []).append({"time": t.strftime("%H:%M"), "text": entry["text"]})
    elif kind == "evidence":
        rec.setdefault("evidence", []).append(entry["text"])
    elif kind in MIRROR_LIST:
        target = rec.setdefault(MIRROR_LIST[kind], [])
        target += [i for i in issues if i not in target]
    return entry


def set_metrics(rec: dict, values: dict) -> dict:
    m = rec.setdefault("metrics", {})
    for key, value in values.items():
        if value is not None:
            if value < 0:
                raise ValueError(f"{key} must be >= 0")
            m[key] = value
    return m


def apply_measure(rec: dict, measured: dict, t: dt.datetime) -> dict:
    """Write the transcript metrics (measure.py) into the record; interventions stay the tech lead count by hand.

    W per PR uses pr_counts.merged when the record has it (the close fills it), else the --prs count."""
    m = rec.setdefault("metrics", {})
    m.update({k: v for k, v in measured.items() if k in MEASURED})
    m["measured_at"] = stamp(t)
    return m


def pending_lessons(rec: dict, workspace: Path) -> list[str]:
    rel = rec.get("lessons_pending")
    if not rel:
        return []
    path = workspace / rel
    if not path.exists():
        return [f"(missing file {rel})"]
    return [ln.strip()[2:] for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip().startswith("- ")]


def todo(rec: dict, workspace: Path) -> list[str]:
    """What the close still has to do with this record: schema gaps, pending lessons, unmeasured metrics."""
    out = []
    missing = [e for e in close_outputs.record_errors(rec) if "missing" in e or "needs at least" in e]
    other = [e for e in close_outputs.record_errors(rec) if e not in missing]
    out += [f"fill: {e}" for e in missing] + [f"fix: {e}" for e in other]
    lessons = pending_lessons(rec, workspace)
    out += [f"lesson to move into skill/aa-lessons: {x}" for x in lessons]
    if not rec.get("lessons_pending"):
        out.append("lessons: no pending file linked (record.py lessons S<nnn>)")
    m = rec.get("metrics") or {}
    out += [f"metric not set: {k}" for k in METRICS if k not in m]
    if "measured_at" not in m:
        out.append("metrics not measured from the transcripts (record.py measure S<nnn>)")
    unshipped = [e for e in rec.get("journal", []) if e["kind"] == "result" and e.get("jira") and not e.get("shipped")]
    out += [f"result with Jira {', '.join(e['jira'])} not marked shipped: {e['text'][:80]}" for e in unshipped]
    return out


def main(argv: list[str] | None = None, now: dt.datetime | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a_add = sub.add_parser("add", help="append one entry (result, decision, evidence, closed, created, lesson, note)")
    a_add.add_argument("session")
    a_add.add_argument("kind", choices=KINDS)
    a_add.add_argument("--text", required=True)
    a_add.add_argument("--issue", action="append", default=[])
    a_add.add_argument("--pr", action="append", default=[], help="repo#n, e.g. root#1280, cis#1700")
    a_add.add_argument("--evidence", action="append", default=[])
    a_add.add_argument("--jira", action="append", default=[],
                       help="override: the Jira story / topic the result touches (PR-34, CON-44); without it the draft "
                            "goes to the epic of the result's app (jira_drafts.py)")
    a_add.add_argument("--project", help="Linear project of the issue (\"Partner CRM — AA-Partner\"): picks the app "
                                         "epic; default: the repos of --pr")
    a_add.add_argument("--jira-text", help="Vietnamese line for the Jira draft (business reader, no internal ids)")
    a_add.add_argument("--shipped", action="store_true", help="the result is verified live (aa-ship)")
    a_met = sub.add_parser("metric", help="set session metrics (AA-1418)")
    a_met.add_argument("session")
    for key in METRICS:
        a_met.add_argument("--" + key.replace("_", "-"), type=int)
    a_mea = sub.add_parser("measure", help="session metrics from the Claude Code transcripts (measure.py)")
    a_mea.add_argument("session")
    a_mea.add_argument("--dir", help="transcript folder (default AA_TRANSCRIPTS_DIR or ~/.claude/projects/<workspace>)")
    a_mea.add_argument("--session-id", action="append", default=[], help="orchestrator transcript id (repeatable)")
    a_mea.add_argument("--prs", type=int, help="PRs merged (default pr_counts.merged of the record)")
    a_les = sub.add_parser("lessons", help="link .tmp-session/S<nnn>-lessons-pending.md")
    a_les.add_argument("session")
    a_todo = sub.add_parser("todo", help="what the close still has to fill")
    a_todo.add_argument("session")
    for p in (a_add, a_met, a_mea, a_les, a_todo):
        p.add_argument("--record", help="record file (default <workspace>/.tmp-session/S<nnn>-session.json)")
    a = ap.parse_args(argv)
    if not SESSION_RE.match(a.session):
        ap.error(f"session must look like S313, got {a.session!r}")
    t = now or now_local()
    path = record_path(a.session, a.record)
    try:
        rec = load(path, a.session, t)
        if a.cmd == "add":
            e = add(rec, a.kind, a.text, t, a.issue, a.pr, a.evidence, a.jira, a.jira_text, a.shipped, a.project)
            save(path, rec)
            print(f"{path}: {e['kind']} at {e['at']} ({len(rec['journal'])} journal entries)")
        elif a.cmd == "metric":
            m = set_metrics(rec, {k: getattr(a, k) for k in METRICS})
            save(path, rec)
            print(f"{path}: metrics {json.dumps(m, ensure_ascii=False)}")
        elif a.cmd == "measure":
            root = Path(a.dir) if a.dir else measure.default_dir(str(WORKSPACE))
            measured = measure.measure(root, a.session_id or measure.find_sessions(root, a.session))
            merged = a.prs if a.prs is not None else (rec.get("pr_counts") or {}).get("merged")
            m = apply_measure(rec, measure.with_per_pr(measured, merged), t)
            save(path, rec)
            for ln in measure.summary(a.session, m):
                print(ln)
            print(f"{path}: metrics measured at {m['measured_at']}")
        elif a.cmd == "lessons":
            rec["lessons_pending"] = f".tmp-session/{a.session}-lessons-pending.md"
            save(path, rec)
            print(f"{path}: lessons_pending = {rec['lessons_pending']}")
        else:
            lines = todo(rec, path.parent.parent)  # the record lives in <workspace>/.tmp-session/
            for ln in lines:
                print(ln)
            print(f"{path}: {len(lines)} item(s) left for the close")
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
