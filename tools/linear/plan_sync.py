#!/usr/bin/env python3
"""Sync the master plan tracker (docs/backlog/tracker/plan.json) from Linear, one way: Linear -> plan.json.

Design: docs/audits/2026-11-01-S262-assessment-followup/README.md section 6 (approved S263, $0).

Field ownership (6.2):
- Linear owns, and this script always overwrites in issues[]: the set of open issues (state type triage, backlog,
  unstarted, started; open issues archived with a parent are kept), id, title, status, priority, project, due.
- People own, and this script never touches: per issue milestone, session, size, next, needs; the blocks milestones,
  checks, waiting, log, projects, next_session (except --session).
Conflict rules (6.4): closed issues leave issues[] and are listed in the diff; a new open issue enters with
milestone "later", session "unscheduled", needs "cần xếp slot"; a due date only the plan has is kept with a warning;
unknown project / session / milestone values warn. Only the public-safety guard (12-digit account ID, "arn:") fails.

Usage (from the AA-Ecosys root; key from Secrets Manager with an unlocked MFA profile, or LINEAR_API_KEY):
    python3 tools/linear/plan_sync.py                        # dry run: print the diff, write nothing
    python3 tools/linear/plan_sync.py --check                # exit 1 when plan.json differs from Linear
    python3 tools/linear/plan_sync.py --write                # write plan.json (sets updated + synced_at)
    python3 tools/linear/plan_sync.py --write --session S263 # session close: also session / next_session
    python3 tools/linear/plan_sync.py --log-draft            # print a log[0] draft (closed / canceled / created)
    python3 tools/linear/plan_sync.py --validate             # offline: shape, due/risks, milestone drift, public
                                                             # safety (no Linear)
    python3 tools/linear/plan_sync.py --check-scope BASE     # offline: only Linear-owned fields differ from BASE
    python3 tools/linear/plan_sync.py --weekly-report        # offline: PR-20 block (gate x/N, M-PILOT x/N,
                                                             # expected date, waiting on people); --with-ids

Milestone drift (AA-1118, S282 audit R21; part of --validate, so the Docs lint fails on it without Linear access):
errors where plan.json contradicts itself: a milestone marked done with an open criterion, a milestone whose criteria
are all done but whose status is not done, an open issue in issues[] slotted to a done milestone. A warning (not
deterministic enough to fail: a criterion can wait on a date) for an open criterion that names only issues missing
from issues[] (closed at the last sync) and no newer than the newest issue the plan knows.

Settings check (AA-1449, tech lead S279; part of --validate, warnings only): an open milestone criterion or an issue's
next-steps line that names a number with a unit (days, months, years, hours, %, USD, VND, ...; the rule of
tools/linear/issue_brief.py) and not the word "setting" warns, so the number becomes a setting before a lane codes it.

Flow rules (AA-1283, S306; also part of --validate, printed as RED / WARN / INFO lines that never fail the Docs lint;
--fail-on-red makes a RED line exit 1):
- WIP cap (tech lead TL-3, 8): counts In Progress AND In Review. An issue whose session is a dated trigger (">=dd/mm",
  "≥dd/mm", "mm/yyyy", "at go-live", "parked") or whose needs carry "waiting:date until YYYY-MM-DD" is listed apart
  ("waiting for a date") and not counted. Over the cap = RED.
- needs "waiting:human since YYYY-MM-DD [until YYYY-MM-DD]": older than 21 days with no until = RED; no since, a
  passed until, a waiting:date with no or a passed until = WARN.
- milestones may carry "baseline" (the first planned finish) and "forecast" (today's expected finish), ISO dates: a
  forecast in the past, or a passed baseline with no forecast, on an open milestone = WARN.
- a waiting / checks row, or a needs line, that waits on an issue no longer in issues[] (closed at the last sync) =
  RED: the next session still reports "waiting for ..." for work that is done (AA-1425, S313 lesson 201). Read: the
  row's "issue" field; without one, every id of its text; in needs only the ids right after sau / after / chờ / until.
  An id newer than the newest one in issues[] is not synced yet and never flagged.
The cap and the 21 days can be overridden in an optional top-level "rules" block of plan.json.

Stdlib only. Never writes to Linear.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from issue_brief import unsettled_numbers  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "docs" / "backlog" / "tracker" / "plan.json"
INDEX = ROOT / "docs" / "backlog" / "tracker" / "index.html"
PLAN_REL = "docs/backlog/tracker/plan.json"

TEAM_KEY = "AA"
OPEN = ("triage", "backlog", "unstarted", "started")
CLOSED = ("completed", "canceled")
PRIORITY = {0: "No priority", 1: "Urgent", 2: "High", 3: "Medium", 4: "Low"}
# Linear project name prefix -> plan.json project key (6.2). An unknown name warns and maps to "other".
PROJECT_PREFIX = (
    ("Data Platform", "data"),
    ("CIS Core", "core"),
    ("CIS Portal", "portal"),
    ("TripPlanner", "tpbk"),
    ("AA-Booking", "tpbk"),
    ("Partner CRM", "crm"),
)
LINEAR_FIELDS = ("id", "title", "status", "priority", "project", "due")
HAND_FIELDS = ("milestone", "session", "size", "next", "needs")
KEY_ORDER = ("id", "title", "status", "priority", "project", "milestone", "session", "size", "next", "needs", "due")
NEW_DEFAULTS = {"milestone": "later", "session": "unscheduled", "size": "", "next": "", "needs": "cần xếp slot"}
# Top-level keys a sync may change; every other block is hand-owned (6.2).
SYNC_TOP_KEYS = ("issues", "updated", "synced_at")

ACCOUNT_ID = re.compile(r"(?<!\d)\d{12}(?!\d)")
ARN = re.compile(r"(?<![A-Za-z0-9])arn:")  # "arn:aws:..."; not the tail of a word such as "Learn:"
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
ISSUE_REF = re.compile(r"\bAA-(\d+)\b")
DONE = "done"

OPEN_QUERY = """
query($after: String, $team: String!, $types: [String!]!) {
  issues(first: 100, after: $after, includeArchived: true,
         filter: { team: { key: { eq: $team } }, state: { type: { in: $types } } }) {
    pageInfo { hasNextPage endCursor }
    nodes { identifier title priority dueDate archivedAt trashed createdAt state { name type } project { name } }
  }
}
"""

CHANGED_SINCE_QUERY = """
query($after: String, $team: String!, $since: DateTimeOrDuration!) {
  issues(first: 100, after: $after, includeArchived: true,
         filter: { team: { key: { eq: $team } }, updatedAt: { gte: $since } }) {
    pageInfo { hasNextPage endCursor }
    nodes { identifier title createdAt completedAt canceledAt trashed state { name type } }
  }
}
"""


class SafetyError(Exception):
    """plan.json would carry an account ID or an ARN (the tracker page can be shared; the repo is public)."""


# ---------------------------------------------------------------------------------------------------------------
# Pure part: normalise, merge, validate. No I/O; covered by tools/linear/test_plan_sync.py.
# ---------------------------------------------------------------------------------------------------------------

def issue_num(ident: str) -> int:
    m = re.search(r"(\d+)$", ident or "")
    return int(m.group(1)) if m else 0


def project_key(name: str | None) -> str | None:
    """Plan project key for a Linear project name; None when no prefix matches (caller warns, uses "other")."""
    for prefix, key in PROJECT_PREFIX:
        if name and name.startswith(prefix):
            return key
    return None


def normalize(node: dict) -> dict:
    """One Linear GraphQL issue node -> the Linear-owned plan fields plus a few flags for the diff."""
    pname = (node.get("project") or {}).get("name")
    return {
        "id": node["identifier"],
        "title": node["title"],
        "status": node["state"]["name"],
        "state_type": node["state"]["type"],
        "priority": PRIORITY.get(node.get("priority") or 0, "No priority"),
        "project": project_key(pname) or "other",
        "project_name": pname,
        "due": node.get("dueDate") or None,
        "archived": bool(node.get("archivedAt")),
        "trashed": bool(node.get("trashed")),
    }


def ordered(issue: dict) -> dict:
    """Keys in the order plan.json uses, so a rewrite does not churn; unknown keys keep their place at the end."""
    out = {k: issue[k] for k in KEY_ORDER if k in issue}
    out.update({k: v for k, v in issue.items() if k not in out})
    return out


def merge(plan: dict, linear: list[dict], closed: dict[str, str] | None = None) -> tuple[dict, dict]:
    """Apply Linear-owned fields to plan["issues"]. Pure: returns (new_plan, diff); `plan` is not modified.

    linear: normalized open issues (normalize()); a trashed or closed node passed in is treated as gone.
    closed: optional {identifier: state name} of issues known to be closed, to say why an issue left the plan.
    diff: {"removed": [(id, reason)], "added": [id], "changed": [(id, field, old, new)], "warnings": [str]}.
    """
    closed = closed or {}
    new = copy.deepcopy(plan)
    diff: dict = {"removed": [], "added": [], "changed": [], "warnings": []}
    live = {i["id"]: i for i in linear if i.get("state_type", "started") in OPEN and not i.get("trashed")}

    issues = []
    for old in plan.get("issues", []):
        ident = old["id"]
        src = live.pop(ident, None)
        if src is None:
            diff["removed"].append((ident, closed.get(ident, "not open in Linear (closed, deleted or another team)")))
            continue
        cur = dict(old)
        for field in ("title", "status", "priority", "project"):
            if field == "title" and cur.get("private"):
                continue  # private work: the plan keeps its public-safe label, the Linear title never reaches the repo
            if cur.get(field) != src[field]:
                diff["changed"].append((ident, field, cur.get(field), src[field]))
                cur[field] = src[field]
        if src["due"]:
            if cur.get("due") != src["due"]:
                diff["changed"].append((ident, "due", cur.get("due"), src["due"]))
                cur["due"] = src["due"]
        elif cur.get("due"):
            diff["warnings"].append(f"{ident}: due {cur['due']} is only in plan.json; set it in Linear")
        _flag(src, diff)
        issues.append(ordered(cur))

    for ident in sorted(live, key=issue_num):
        src = live[ident]
        item = {k: src[k] for k in ("id", "title", "status", "priority", "project")}
        item.update(NEW_DEFAULTS)
        if src["due"]:
            item["due"] = src["due"]
        diff["added"].append(ident)
        _flag(src, diff)
        issues.append(ordered(item))

    new["issues"] = issues
    return new, diff


def _flag(src: dict, diff: dict) -> None:
    if src.get("archived"):
        diff["warnings"].append(f"{src['id']}: open but archived in Linear (kept; unarchive it)")
    if src["project"] == "other":
        diff["warnings"].append(f"{src['id']}: project {src.get('project_name')!r} has no plan key (mapped to 'other')")


def has_changes(diff: dict) -> bool:
    return bool(diff["removed"] or diff["added"] or diff["changed"])


def stamp(plan: dict, today: str, synced_at: str, session: str | None = None) -> dict:
    """Set updated / synced_at (and session + next_session when given). Returns a new dict, keys in file order."""
    rest = {k: v for k, v in plan.items() if k not in ("updated", "synced_at")}
    out = {"updated": today, "synced_at": synced_at, **rest}
    if session:
        out["session"] = session
        m = re.fullmatch(r"S(\d+)", session)
        if m:
            out["next_session"] = f"S{int(m.group(1)) + 1}"
    return out


LOG_KEYS = ("session", "date", "closed", "canceled", "created", "reopened", "notes")


def close_session(plan: dict, session: str, entry: dict, next_items: list[dict] | None = None) -> tuple[dict, list[str]]:
    """Session close (AA-1286, tools/session/close_outputs.py): set session + next_session, put `entry` at log[0]
    (it replaces log[0] when that is the same session, so a second run does not add a second entry) and slot every
    next-session item that names an issue of issues[] (session = next_session, next = the item's text).

    Only hand-owned blocks change; the Linear-owned fields stay as the last sync left them. Returns a new plan (keys in
    file order) and warnings (an item naming an issue the plan does not list). The caller writes it with dumps().
    """
    m = re.fullmatch(r"S(\d+)", session)
    if not m:
        raise ValueError(f"session {session!r} is not S<number>")
    nxt = f"S{int(m.group(1)) + 1}"
    out = copy.deepcopy(plan)
    out["session"] = session
    out["next_session"] = nxt
    row = {k: copy.deepcopy(session if k == "session" else entry[k]) for k in LOG_KEYS if k == "session" or k in entry}
    for k in LOG_KEYS[2:]:  # S315: the page maps each of these lists; a lone string becomes a one-item list
        if isinstance(row.get(k), str):
            row[k] = [row[k]] if row[k] else []
    log = list(out.get("log") or [])
    if log and isinstance(log[0], dict) and log[0].get("session") == session:
        log[0] = row
    else:
        log.insert(0, row)
    out["log"] = log
    warnings: list[str] = []
    by_id = {i.get("id"): i for i in out.get("issues", []) if isinstance(i, dict)}
    for item in next_items or ():
        ident = item.get("issue")
        if not ident:
            continue
        issue = by_id.get(ident)
        if issue is None:
            warnings.append(f"{ident}: next-session item names an issue that is not open in plan.json (not slotted)")
            continue
        issue["session"] = nxt
        issue["next"] = item["text"]
    return out, warnings


def dumps(plan: dict) -> str:
    """The exact file format of plan.json (indent 1, UTF-8 kept, final newline) so a rewrite does not churn."""
    return json.dumps(plan, indent=1, ensure_ascii=False) + "\n"


def safety_problems(text: str) -> list[str]:
    hits = [f"12-digit number (account ID?) {m.group(0)[:4]}…" for m in ACCOUNT_ID.finditer(text)]
    if ARN.search(text):
        hits.append("'arn:' found")
    return hits


def validate(plan: dict, ses_order: list[str] | None = None, ms_order: list[str] | None = None) -> tuple[list, list]:
    """(errors, warnings). Errors: shape, due/risks rules, public safety. Warnings: unknown session / milestone."""
    errors: list[str] = []
    warnings: list[str] = []
    for key in ("updated", "session", "next_session", "projects", "milestones", "checks", "waiting", "log", "issues"):
        if key not in plan:
            errors.append(f"missing top-level key {key!r}")
    # S315: the tracker page maps each log list (notes as a string broke the whole page, S313-S315).
    for n, entry in enumerate(plan.get("log", [])):
        for k in LOG_KEYS[2:]:
            if k in entry and not isinstance(entry[k], list):
                errors.append(f"log[{n}] {entry.get('session', '?')}: {k!r} must be a list, not {type(entry[k]).__name__}")
    seen = set()
    for i in plan.get("issues", []):
        ident = i.get("id", "?")
        for k in LINEAR_FIELDS[:-1] + HAND_FIELDS:
            if k not in i:
                errors.append(f"{ident}: missing {k!r}")
        if ident in seen:
            errors.append(f"{ident}: listed twice")
        seen.add(ident)
        if i.get("priority") not in PRIORITY.values():
            errors.append(f"{ident}: priority {i.get('priority')!r} is not a Linear priority label")
        if ses_order is not None and i.get("session") not in ses_order:
            warnings.append(f"{ident}: session {i.get('session')!r} not in SES_ORDER (index.html)")
        if ms_order is not None and i.get("milestone") not in ms_order:
            warnings.append(f"{ident}: milestone {i.get('milestone')!r} not in MS_ORDER (index.html)")
        if i.get("project") not in plan.get("projects", {}):
            warnings.append(f"{ident}: project {i.get('project')!r} not in projects")
    for x in plan.get("milestones", []) + plan.get("issues", []):
        if "due" in x and not ISO_DATE.fullmatch(str(x["due"])):
            errors.append(f"{x.get('id', '?')}: due {x['due']!r} is not YYYY-MM-DD")
    for m in plan.get("milestones", []):
        for key in ("baseline", "forecast"):  # AA-1283: optional, ISO dates
            if key in m and _iso(str(m[key])) is None:
                errors.append(f"{m.get('id', '?')}: {key} {m[key]!r} is not a YYYY-MM-DD date")
    for key, value in (plan.get("rules") or {}).items():
        if key not in FLOW_DEFAULTS:
            warnings.append(f"rules: unknown key {key!r} (known: {', '.join(FLOW_DEFAULTS)})")
        elif not isinstance(value, int) or isinstance(value, bool) or value < 1:
            errors.append(f"rules: {key} must be a positive whole number, not {value!r}")
    for m in plan.get("milestones", []):
        for r in m.get("risks", []):
            if set(r) != {"text", "owner_role", "trigger"}:
                errors.append(f"{m.get('id', '?')}: risk keys must be text, owner_role, trigger")
    drift_errors, drift_warnings = milestone_drift(plan)
    errors += drift_errors
    warnings += drift_warnings
    warnings += settings_warnings(plan)
    errors += [f"public safety: {p}" for p in safety_problems(dumps(plan))]
    return errors, warnings


def settings_warnings(plan: dict) -> list[str]:
    """AA-1449: open criteria and issue next-steps lines that name a number with a unit and not the word "setting"."""
    out = []
    for m in plan.get("milestones", []):
        for c in m.get("criteria", []):
            if not c.get("done"):
                out += [f"{m.get('id', '?')}: criterion names a number with a unit and no 'setting': {ln}"
                        for ln in unsettled_numbers(str(c.get("text") or ""))]
    for i in plan.get("issues", []):
        out += [f"{i.get('id', '?')}: next names a number with a unit and no 'setting': {ln}"
                for ln in unsettled_numbers(str(i.get("next") or ""))]
    return out


def milestone_drift(plan: dict) -> tuple[list[str], list[str]]:
    """(errors, warnings): milestone status vs its criteria vs the open issues slotted to it. Offline, plan.json only."""
    errors: list[str] = []
    warnings: list[str] = []
    issues = plan.get("issues", [])
    open_ids = {i.get("id") for i in issues}
    known = [issue_num(i["id"]) for i in issues if isinstance(i.get("id"), str) and ISSUE_REF.fullmatch(i["id"])]
    for entry in plan.get("log", []):
        for key in ("closed", "canceled", "created", "reopened"):
            known += [issue_num(x) for x in entry.get(key, []) if isinstance(x, str) and ISSUE_REF.fullmatch(x)]
    newest = max(known, default=0)
    slotted: dict[str, list[str]] = {}
    for i in issues:
        slotted.setdefault(i.get("milestone"), []).append(i.get("id", "?"))
    for m in plan.get("milestones", []):
        mid = m.get("id", "?")
        criteria = m.get("criteria", [])
        done = [c for c in criteria if c.get("done") is True]
        status = m.get("status")
        if status == DONE and len(done) < len(criteria):
            errors.append(f"{mid}: status done but {len(criteria) - len(done)} of {len(criteria)} criteria are open")
        if criteria and len(done) == len(criteria) and status != DONE:
            errors.append(f"{mid}: all {len(criteria)} criteria are done but status is {status!r}; set it to done")
        if status == DONE and slotted.get(mid):
            errors.append(f"{mid}: status done but open issues are still slotted to it: {', '.join(slotted[mid])}")
        warnings += _stale_criteria(mid, criteria, open_ids, newest)
    return errors, warnings


def _stale_criteria(mid: str, criteria: list[dict], open_ids: set, newest: int) -> list[str]:
    """Open criteria that name only issues gone from issues[] (closed at the last sync) and not newer than the plan."""
    out = []
    for n, c in enumerate(criteria, 1):
        if c.get("done") is True:
            continue
        refs = sorted({f"AA-{x}" for x in ISSUE_REF.findall(str(c.get("text", "")))}, key=issue_num)
        if refs and not (set(refs) & open_ids) and all(issue_num(r) <= newest for r in refs):
            out.append(f"{mid}: criterion {n} is open but names only closed issues ({', '.join(refs)}): "
                       "tick it or say what is left")
    return out


# ---------------------------------------------------------------------------------------------------------------
# Flow rules (AA-1283, S306): WIP cap with In Review, waiting tags, milestone baseline / forecast. Part of --validate,
# but reported as RED / WARN / INFO lines, never as errors: the Docs lint runs --validate on every docs PR, and a WIP
# count is a state to act on at session start, not a broken file (--fail-on-red makes RED exit 1 for a gate).
# ---------------------------------------------------------------------------------------------------------------

WIP_STATUSES = ("In Progress", "In Review")
# The tech lead's numbers (WIP cap 8: TL-3, S262; 21 days: S300 audit risk #2). plan.json may override them in an
# optional hand-owned top-level block "rules" ({"wip_cap": 8, "waiting_human_max_days": 21}); there is no admin
# settings page for the root tools yet (follow-up in docs/implementation-notes/AA-1283.md).
FLOW_DEFAULTS = {"wip_cap": 8, "waiting_human_max_days": 21}
# A session label that is a date or a trigger, not a session slot: the issue waits for that day or event.
TRIGGER_SESSIONS = ("at go-live", "parked")
DATED_SESSION = re.compile(r"(?:≥|>=)\s*(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?|(\d{1,2})/(\d{4})")
WAIT_TAG = re.compile(r"\bwaiting:(human|date)\b")
WAIT_SINCE = re.compile(r"\bsince (\S+)")
WAIT_UNTIL = re.compile(r"\buntil (\S+)")


def _iso(value: str | None) -> dt.date | None:
    if not value or not ISO_DATE.fullmatch(value):
        return None
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        return None


def flow_rules(plan: dict) -> dict:
    rules = dict(FLOW_DEFAULTS)
    rules.update({k: v for k, v in (plan.get("rules") or {}).items()  # a bad value is a validate error; keep default
                  if k in FLOW_DEFAULTS and isinstance(v, int) and not isinstance(v, bool) and v >= 1})
    return rules


def waiting_of(issue: dict) -> dict | None:
    """The waiting tag in `needs`: {"kind": human|date, "since": str|None, "until": str|None}, or None.

    Grammar (needs stays free text around it): `waiting:human since YYYY-MM-DD [until YYYY-MM-DD] <who / what>` and
    `waiting:date until YYYY-MM-DD <what happens that day>`."""
    needs = str(issue.get("needs") or "")
    m = WAIT_TAG.search(needs)
    if not m:
        return None
    since, until = WAIT_SINCE.search(needs), WAIT_UNTIL.search(needs)
    return {"kind": m.group(1), "since": since.group(1).rstrip(",;:.") if since else None,
            "until": until.group(1).rstrip(",;:.") if until else None}


def session_date(session: str, today: dt.date) -> dt.date | None:
    """The day a dated session label waits for: "≥dd/mm[/yyyy]" (a year-less date takes the year that puts it nearest
    to today) or "mm/yyyy" (the first of that month); None for any other label or an impossible date."""
    m = DATED_SESSION.fullmatch(session)
    if not m:
        return None
    try:
        if m.group(5):
            return dt.date(int(m.group(5)), int(m.group(4)), 1)
        day, month = int(m.group(1)), int(m.group(2))
        if m.group(3):
            year = int(m.group(3))
            return dt.date(year + 2000 if year < 100 else year, month, day)
        return min((dt.date(today.year + k, month, day) for k in (-1, 0, 1)), key=lambda d: abs((d - today).days))
    except ValueError:
        return None


def waits_for_date(issue: dict, today: dt.date) -> str | None:
    """Why an In Progress / In Review issue is not counted in the WIP cap (it waits for a trigger or a date still
    ahead), or None. A dated label or a waiting:date whose day has come counts again."""
    session = str(issue.get("session") or "").strip()
    if session in TRIGGER_SESSIONS:
        return session
    day = session_date(session, today)
    if day is not None and day > today:
        return session
    w = waiting_of(issue)
    if w and w["kind"] == "date":
        until = _iso(w["until"])
        if until is None or until > today:
            return f"waiting:date until {w['until'] or '?'}"
    return None


def wip_summary(plan: dict, today: dt.date) -> dict:
    wip = [i for i in plan.get("issues", []) if i.get("status") in WIP_STATUSES]
    why = {i.get("id", "?"): waits_for_date(i, today) for i in wip}
    counted = [i for i in wip if not why[i.get("id", "?")]]
    return {
        "cap": flow_rules(plan)["wip_cap"],
        "counted": [i.get("id", "?") for i in counted],
        "by_status": {s: sum(1 for i in counted if i.get("status") == s) for s in WIP_STATUSES},
        "parked": [(i.get("id", "?"), why[i.get("id", "?")]) for i in wip if why[i.get("id", "?")]],
    }


ANY_ISSUE_ID = re.compile(r"(?<![/\w-])AA-(\d+)(?!\w)")
NEEDS_WAITS_FOR = re.compile(r"\b(?:sau|after|chờ|until|waits? for|waiting for)\s+(?:khi\s+)?"
                             r"(AA-\d+(?!\w)(?:\s*(?:,|\+|và|and)\s*AA-\d+(?!\w))*)", re.IGNORECASE)


def stale_waits(plan: dict) -> list[str]:
    """Rows that still wait on a closed issue (RED lines of the flow report)."""
    open_ids = {issue_num(i["id"]) for i in plan.get("issues", []) if i.get("id")}
    newest = max(open_ids, default=0)

    def closed(nums: list[int]) -> list[int]:
        return sorted({n for n in nums if n not in open_ids and n < newest})

    out: list[str] = []
    for name in ("waiting", "checks"):
        for row in plan.get(name) or []:
            own = [int(n) for n in ANY_ISSUE_ID.findall(str(row.get("issue") or ""))]
            nums = own or [int(n) for n in ANY_ISSUE_ID.findall(str(row.get("text") or ""))]
            gone = closed(nums)
            if gone and len(gone) == len(set(nums)):  # it also names open work: the row is still about something open
                ids = ", ".join(f"AA-{n}" for n in gone)
                out.append(f"{name} row '{str(row.get('text') or '')[:60]}' names {ids}, closed at the last sync: "
                           f"remove the row (or move it to the issue that is still open)")
    for i in plan.get("issues", []):
        # "Sau AA-1, AA-2": still waiting while one of the two is open
        groups = [[int(x) for x in ANY_ISSUE_ID.findall(g)] for g in NEEDS_WAITS_FOR.findall(str(i.get("needs") or ""))]
        gone = sorted({n for g in groups if len(closed(g)) == len(set(g)) for n in g})
        if gone:
            out.append(f"{i['id']}: needs still waits for {', '.join(f'AA-{n}' for n in gone)}, closed at the last sync: "
                       f"clear it")
    return out


def flow_report(plan: dict, today: dt.date) -> tuple[list[str], list[str], list[str]]:
    """(red, warnings, info): WIP over the cap, waiting:human past the limit, waiting dates and milestone forecasts."""
    red: list[str] = []
    warnings: list[str] = []
    info: list[str] = []
    rules = flow_rules(plan)
    s = wip_summary(plan, today)
    n, cap = len(s["counted"]), s["cap"]
    parts = ", ".join(f"{s['by_status'][st]} {st}" for st in WIP_STATUSES)
    line = f"WIP {n} of cap {cap} ({parts}): {', '.join(s['counted']) or 'none'}"
    (red if n > cap else info).append(line + (" — converge before moving a new issue to In Progress" if n > cap else ""))
    if s["parked"]:
        info.append(f"waiting for a date, not counted ({len(s['parked'])}): "
                    + ", ".join(f"{i} ({why})" for i, why in s["parked"]))

    red.extend(stale_waits(plan))

    limit = rules["waiting_human_max_days"]
    for i in plan.get("issues", []):
        w = waiting_of(i)
        if not w:
            continue
        ident = i.get("id", "?")
        until = _iso(w["until"])
        if w["until"] and until is None:
            warnings.append(f"{ident}: waiting:{w['kind']} until {w['until']!r} is not YYYY-MM-DD")
        if w["kind"] == "date":
            if not w["until"]:
                warnings.append(f"{ident}: waiting:date without 'until YYYY-MM-DD'")
            elif until is not None and until < today:
                warnings.append(f"{ident}: waiting:date until {w['until']} has passed: check it and move the issue on")
            continue
        since = _iso(w["since"])
        if since is None:
            warnings.append(f"{ident}: waiting:human without 'since YYYY-MM-DD' (its age cannot be measured)")
            continue
        if until is not None:
            if until < today:
                warnings.append(f"{ident}: waiting:human until {w['until']} has passed: chase it or set a new date")
            continue
        age = (today - since).days
        if age > limit:
            red.append(f"{ident}: waiting on a person for {age} days (since {w['since']}) with no date; limit "
                       f"{limit} days: get the answer, set 'until YYYY-MM-DD', or move the issue back to Backlog")

    for m in plan.get("milestones", []):
        if m.get("status") == DONE:
            continue
        mid = m.get("id", "?")
        base, fc = _iso(m.get("baseline")), _iso(m.get("forecast"))
        if fc is not None and fc < today:
            warnings.append(f"{mid}: forecast {m['forecast']} is overdue: set a new forecast or close the milestone")
        elif fc is None and base is not None and base < today:
            warnings.append(f"{mid}: baseline {m['baseline']} has passed with no forecast: set 'forecast'")
        if fc is not None and base is not None and fc > base:
            info.append(f"{mid}: forecast {m['forecast']} is {(fc - base).days} days after the baseline {m['baseline']}")
    return red, warnings, info


# ---------------------------------------------------------------------------------------------------------------
# Weekly report block (AA-1283): the three fixed lines of the PR-20 weekly report and the human-review section, both
# generated from plan.json (and the go-live checklist), so the report and the tracker never disagree. Vietnamese: the
# block is pasted into the Jira draft (skill aa-jira-update); Linear ids are left out unless --with-ids.
# ---------------------------------------------------------------------------------------------------------------

PILOT_MILESTONE = "M-PILOT"
NOT_HUMAN = re.compile(r"^\s*(?:sau|after)\s+AA-\d+|^\s*trigger:|^\s*cần xếp slot\s*$", re.IGNORECASE)
OWNER_WORDS = re.compile(r"chủ DN|chủ doanh nghiệp|business owner|chị Thư", re.IGNORECASE)
# A Linear id in free text (not inside a path such as notes/AA-948.md): the Jira copy says "another task" instead.
ISSUE_ID_TEXT = re.compile(r"(?<![/\w-])AA-\d+(?![\w.])")
# Jira copy scrubbing (skill aa-jira-update rules 4 and 7: no internal codes, paths or detailed internal cost).
# A repo path (it may hold an issue id), any Linear id, an internal decision / spec code (D4, S295, Q6, W8, sec-Q1,
# ai-A2, CRM-38; Jira keys PR-/KAN-/CON- stay) and a USD amount.
JIRA_PATH = re.compile(r"(?<!\w)(?:[\w.-]+/)+[\w.-]+\.(?:md|py|json|ya?ml|sql|tsx?|html)\b")
JIRA_ANY_ID = re.compile(r"(?<![\w-])AA-\d+(?!\w)")
JIRA_CODE = re.compile(r"(?<![\w/-])(?:[a-z]+-[A-Z]{1,3}\d+|(?!(?:PR|KAN|CON)-)[A-Z]{2,5}-\d+|[A-Z]{1,2}\d{1,3})(?![\w-])"
                       r"(?:\s*:)?")
JIRA_USD = re.compile(r"[~≈±+−-]*\s*\d[\d.,]*(?:\s*(?:–|-|to)\s*[~+−-]?\d[\d.,]*)?\s*USD(?:\s*/\s*[a-zA-Zà-ỹ]+)?")


def jira_safe(text: str) -> str:
    """The Jira copy of a plan text: paths, ids, internal codes and USD amounts removed, then the leftovers tidied."""
    text = JIRA_PATH.sub("tài liệu nội bộ", text)
    text = JIRA_ANY_ID.sub("việc khác", text)
    text = JIRA_USD.sub("có chi phí", text)
    text = JIRA_CODE.sub("", text)
    text = re.sub(r"\(\s*[,;:]?\s*\)", "", text)            # "( )" left by a removed code
    text = re.sub(r"([(\[])\s+", r"\1", text)
    text = re.sub(r"\s+([)\],;:.])", r"\1", text)
    text = re.sub(r"([,;])\1+|,\s*,", ",", text)
    return re.sub(r"\s{2,}", " ", text).strip(" ,;:")


def human_review_rows(plan: dict) -> list[dict]:
    """Open issues that wait on a person: a non-empty `needs` that is not a dependency, a trigger or a dated wait."""
    rows = []
    for i in plan.get("issues", []):
        needs = str(i.get("needs") or "").strip()
        w = waiting_of(i)
        if not needs or NOT_HUMAN.search(needs) or (w and w["kind"] == "date"):
            continue
        who = "Business owner" if OWNER_WORDS.search(needs) else "Tech lead"
        rows.append({"id": i.get("id", "?"), "title": i.get("title", ""), "status": i.get("status", ""),
                     "needs": needs, "who": who, "since": (w or {}).get("since")})
    rows.sort(key=lambda r: (r["who"] != "Business owner", r["status"] not in WIP_STATUSES, issue_num(r["id"])))
    return rows


def _vi_date(iso: str | None) -> str:
    d = _iso(iso)
    return d.strftime("%d/%m/%Y") if d else "chưa đặt"


SELLABLE_LINE = re.compile(r"^SELLABLE (\{.*\})$", re.MULTILINE)


def sellable_line(snapshot: Path) -> str:
    """AA-1465: the live-tour and sellable-today numbers of a session snapshot (its evidence file), so the weekly report
    quotes the snapshot's numbers and never counts the catalogue itself."""
    try:
        found = SELLABLE_LINE.search(snapshot.read_text(encoding="utf-8"))
    except OSError as exc:
        return f"- Tour bán được hôm nay: chưa đọc được snapshot ({type(exc).__name__})"
    if not found:
        return "- Tour bán được hôm nay: snapshot không có số (chạy mục sellable)"
    doc = json.loads(found.group(1))
    selling = [f"{name} {n}/{live}" for name, live, n in doc["countries"] if n]
    return (f"- Tour bán được hôm nay: **{doc['sellable_today']}/{doc['live_tours']}** tour đang live (hệ thống thử, giá "
            "mô phỏng)" + (f"; {', '.join(selling)}" if selling else ""))


def weekly_report(plan: dict, today: dt.date, gate: dict | str, with_ids: bool = False,
                  snapshot: Path | None = None) -> str:
    """Markdown for the PR-20 weekly report: three fixed lines + the generated human-review section.

    gate: the go-live gate summary of tools/ops/golive_gate.py evaluate() ({met, lines, golive_date, pilot_data_date}),
    or an error text when the checklist could not be read. snapshot: also print its sellable-today line (AA-1465)."""
    def clean(text: str) -> str:
        return text if with_ids else jira_safe(text)

    out = [f"**Ba dòng cố định** (sinh tự động ngày {today.strftime('%d/%m/%Y')})", ""]
    if isinstance(gate, dict) and gate.get("lines"):
        out.append(f"- Cổng go-live: **{gate.get('met')}/{gate.get('lines')}** dòng đạt; ngày go-live: "
                   f"{_vi_date(gate.get('golive_date'))}; ngày dữ liệu pilot: {_vi_date(gate.get('pilot_data_date'))}")
    else:
        out.append(f"- Cổng go-live: chưa đọc được checklist ({gate})")
    pilot = next((m for m in plan.get("milestones", []) if m.get("id") == PILOT_MILESTONE), None)
    if pilot is None:
        out += [f"- {PILOT_MILESTONE}: không có trong plan.json", "- Ngày dự kiến: chưa đặt"]
    else:
        crit = pilot.get("criteria", [])
        done = sum(1 for c in crit if c.get("done") is True)
        out.append(f"- {PILOT_MILESTONE} (mở khoá pilot): **{done}/{len(crit)}** tiêu chí đạt")
        fc, base = _iso(pilot.get("forecast")), _iso(pilot.get("baseline"))
        if fc is not None:
            slip = f", trễ {(fc - base).days} ngày so với kế hoạch đầu {_vi_date(pilot.get('baseline'))}" \
                if base is not None and fc > base else ""
            late = " — **đã qua, cần đặt lại**" if fc < today and pilot.get("status") != DONE else ""
            out.append(f"- Ngày dự kiến xong: **{_vi_date(pilot.get('forecast'))}**{slip}{late}")
        else:
            plan_line = f" (kế hoạch đầu {_vi_date(pilot.get('baseline'))})" if base is not None else ""
            out.append(f"- Ngày dự kiến xong: chưa đặt{plan_line} — tech lead đặt `forecast` trong plan.json")
    if snapshot is not None:
        out.append(sellable_line(snapshot))
    rows = human_review_rows(plan)
    tech = 0
    if not with_ids:
        # Jira copy: infra / architecture choices are the tech lead's, not Jira material; only their count stays.
        tech = sum(1 for r in rows if r["who"] != "Business owner")
        rows = [r for r in rows if r["who"] == "Business owner"]
    out += ["", f"**Việc chờ người** ({len(rows) + tech}; sinh từ trường needs của plan.json, thay cho trang duyệt riêng)",
            ""]
    tech_line = f"Ngoài ra {tech} việc chờ tech lead (quyết định kỹ thuật, tech lead tự xử lý)." if tech else ""
    if not rows:
        out.append(tech_line or "Không có việc nào chờ người.")
        return "\n".join(out) + "\n"
    head = ["Ai", "Việc", "Trạng thái", "Cần gì"]
    if with_ids:
        head.insert(1, "Issue")
    out += ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        age = ""
        since = _iso(r["since"])
        if since is not None:
            age = f" (chờ {(today - since).days} ngày)"
        cells = [r["who"], clean(r["title"]), r["status"], clean(r["needs"]) + age]
        if with_ids:
            cells.insert(1, r["id"])
        out.append("| " + " | ".join(c.replace("|", "/").replace("\n", " ") for c in cells) + " |")
    if tech_line:
        out += ["", tech_line]
    return "\n".join(out) + "\n"


def golive_summary(today: dt.date) -> dict | str:
    """The go-live gate summary from tools/ops/golive_gate.py (read only), or the error text."""
    import importlib.util

    path = ROOT / "tools" / "ops" / "golive_gate.py"
    try:
        spec = importlib.util.spec_from_file_location("golive_gate_for_plan_sync", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _, _, summary = mod.evaluate(mod.load_checklist(ROOT), today, ROOT)
        return summary or "empty checklist"
    except Exception as exc:  # noqa: BLE001 - a broken checklist must not stop the report; the line says so
        return f"{type(exc).__name__}: {exc}"


def scope_violations(base: dict, new: dict) -> list[str]:
    """What changed between base and new outside the Linear-owned fields (6.5: the bot merges only when empty)."""
    out = []
    for k in sorted(set(base) | set(new)):
        if k not in SYNC_TOP_KEYS and base.get(k) != new.get(k):
            out.append(f"top-level {k!r} changed")
    old_by_id = {i["id"]: i for i in base.get("issues", [])}
    for i in new.get("issues", []):
        old = old_by_id.get(i["id"])
        ref = old if old is not None else NEW_DEFAULTS
        for k in HAND_FIELDS:
            if i.get(k) != ref.get(k):
                out.append(f"{i['id']}: hand-owned {k!r} changed")
        extra = set(i) - set(LINEAR_FIELDS) - set(HAND_FIELDS)
        if old is None and extra:
            out.append(f"{i['id']}: new issue with extra keys {sorted(extra)}")
        elif old is not None:
            for k in extra:
                if i.get(k) != old.get(k):
                    out.append(f"{i['id']}: hand-owned {k!r} changed")
    return out


def log_draft(changed: list[dict], since: str, session: str | None, date: str) -> dict:
    """A log[0] draft from issues updated since `since` (YYYY-MM-DD): closed, canceled, created. Notes stay by hand."""
    def on_or_after(ts: str | None) -> bool:
        return bool(ts) and ts[:10] >= since

    closed, canceled, created = [], [], []
    for n in sorted(changed, key=lambda x: issue_num(x["identifier"])):
        st = n["state"]["type"]
        if st == "completed" and on_or_after(n.get("completedAt")) and not n.get("trashed"):
            closed.append(n["identifier"])
        elif st == "canceled" and on_or_after(n.get("canceledAt")):
            canceled.append(n["identifier"])
        if on_or_after(n.get("createdAt")):
            created.append(n["identifier"])
    return {"session": session or "S?", "date": date, "closed": closed, "canceled": canceled, "created": created,
            "reopened": [], "notes": []}


def js_array(html: str, name: str) -> list[str] | None:
    """Read `var NAME = [...]` from index.html (SES_ORDER, MS_ORDER); None when absent."""
    m = re.search(r"var\s+" + re.escape(name) + r"\s*=\s*(\[[^\]]*\])", html)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError:
        return None


def format_diff(diff: dict) -> str:
    lines = []
    for ident, reason in diff["removed"]:
        lines.append(f"REMOVED  {ident}: {reason}")
    for ident in diff["added"]:
        lines.append(f"NEW      {ident}: slot needed (milestone later, session unscheduled)")
    for ident, field, old, new in diff["changed"]:
        lines.append(f"CHANGED  {ident} {field}: {old!r} -> {new!r}")
    for w in diff["warnings"]:
        lines.append(f"WARN     {w}")
    head = (f"plan_sync: {len(diff['removed'])} removed, {len(diff['added'])} new, "
            f"{len(diff['changed'])} field changes, {len(diff['warnings'])} warnings")
    return "\n".join([head] + lines)


# ---------------------------------------------------------------------------------------------------------------
# I/O part: Linear reads, files, CLI.
# ---------------------------------------------------------------------------------------------------------------

def _paged(key: str, query: str, variables: dict) -> list[dict]:
    from linear_api import gql  # local import: the offline modes and the tests never need it

    nodes, after = [], None
    while True:
        page = gql(key, query, {**variables, "after": after})["issues"]
        nodes += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return nodes
        after = page["pageInfo"]["endCursor"]


def fetch_open(key: str) -> list[dict]:
    return [normalize(n) for n in _paged(key, OPEN_QUERY, {"team": TEAM_KEY, "types": list(OPEN)})]


def fetch_changed_since(key: str, since: str) -> list[dict]:
    return _paged(key, CHANGED_SINCE_QUERY, {"team": TEAM_KEY, "since": f"{since}T00:00:00.000Z"})


def iso_day(value: str | None) -> str | None:
    """`updated` as YYYY-MM-DD; a hand-written DD/MM/YYYY (S273 close) is converted instead of breaking the Linear query."""
    if not value:
        return None
    m = re.fullmatch(r"(\d{2})/(\d{2})/(\d{4})", value.strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else value.strip()[:10]


def committed_updated(path: Path) -> str | None:
    """`updated` of plan.json as committed at HEAD (a local session-start --write must not move the log window)."""
    if path.resolve() != PLAN.resolve():
        return None
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{PLAN_REL}"], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    try:
        return json.loads(r.stdout).get("updated")
    except json.JSONDecodeError:
        return None


def now_local() -> dt.datetime:
    try:
        from zoneinfo import ZoneInfo
        return dt.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh"))
    except Exception:  # noqa: BLE001 - no tz database: fall back to UTC
        return dt.datetime.now(dt.timezone.utc)


def orders(index: Path) -> tuple[list[str] | None, list[str] | None]:
    if not index.exists():
        return None, None
    html = index.read_text(encoding="utf-8")
    return js_array(html, "SES_ORDER"), js_array(html, "MS_ORDER")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="exit 1 when plan.json differs from Linear")
    mode.add_argument("--write", action="store_true", help="write plan.json (default: dry run)")
    mode.add_argument("--validate", action="store_true", help="offline checks of plan.json only")
    mode.add_argument("--check-scope", metavar="BASE", help="offline: fail when fields other than Linear-owned differ")
    mode.add_argument("--weekly-report", action="store_true",
                      help="offline: print the PR-20 weekly report block (three fixed lines + waiting on people)")
    ap.add_argument("--session", help="with --write: set session (and next_session = the next S number)")
    ap.add_argument("--log-draft", action="store_true", help="also print a log[0] draft as JSON")
    ap.add_argument("--since", help="log draft window start YYYY-MM-DD (default: committed plan.json updated)")
    ap.add_argument("--plan", default=str(PLAN), help=argparse.SUPPRESS)
    ap.add_argument("--today", help="YYYY-MM-DD for the flow rules and the weekly report (default: today, ICT)")
    ap.add_argument("--fail-on-red", action="store_true", help="with --validate: exit 1 on a RED flow line too")
    ap.add_argument("--with-ids", action="store_true", help="with --weekly-report: keep Linear ids (internal copy)")
    ap.add_argument("--snapshot", metavar="STATE_SNAPSHOT_MD", type=Path,
                    help="with --weekly-report: add the live-tour and sellable-today numbers of this session snapshot")
    args = ap.parse_args(argv)

    path = Path(args.plan)
    plan = json.loads(path.read_text(encoding="utf-8"))
    ses_order, ms_order = orders(INDEX)
    today = dt.date.fromisoformat(args.today) if args.today else now_local().date()

    if args.weekly_report:
        print(weekly_report(plan, today, golive_summary(today), args.with_ids, args.snapshot), end="")
        return 0

    if args.validate or args.check_scope:
        errors, warnings = validate(plan, ses_order, ms_order)
        red: list[str] = []
        if args.check_scope:
            base = json.loads(Path(args.check_scope).read_text(encoding="utf-8"))
            errors += [f"scope: {v}" for v in scope_violations(base, plan)]
        else:
            red, flow_warnings, info = flow_report(plan, today)
            warnings += flow_warnings
            for line in info:
                print(f"INFO  {line}")
            for line in red:
                print(f"RED   {line}")
        for w in warnings:
            print(f"WARN  {w}")
        for e in errors:
            print(f"ERROR {e}")
        print(f"{path.name}: {len(errors)} errors, {len(red)} red, {len(warnings)} warnings")
        return 1 if errors or (red and args.fail_on_red) else 0

    from linear_api import api_key

    key = api_key()
    linear = fetch_open(key)
    since = iso_day(args.since or committed_updated(path) or plan.get("updated"))
    changed = fetch_changed_since(key, since) if since else []
    closed = {n["identifier"]: f"{n['state']['name']} in Linear" for n in changed if n["state"]["type"] in CLOSED}
    closed.update({n["identifier"]: "deleted in Linear" for n in changed if n.get("trashed")})
    new_plan, diff = merge(plan, linear, closed)

    now = now_local()
    if args.write:
        new_plan = stamp(new_plan, now.date().isoformat(),
                         dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), args.session)
    report = format_diff(diff)
    draft = log_draft(changed, since or now.date().isoformat(), args.session, now.strftime("%d/%m/%Y")) \
        if args.log_draft else None
    # Public-safety gate BEFORE anything is printed: the Plan sync workflow puts this output in the Actions log and in
    # the bot PR body, both public (the root repo is public). On a hit print only the redacted hits, nothing else.
    hits = safety_problems("\n".join([report, dumps(new_plan), json.dumps(draft, ensure_ascii=False)]))
    if hits:
        for h in hits:
            print(f"ERROR    public safety: {h}")
        print("refusing to continue: Linear data would put an account ID or an ARN into plan.json or this output")
        return 2
    print(report)

    errors, warnings = validate(new_plan, ses_order, ms_order)
    for w in warnings:
        print(f"WARN     {w}")
    for e in errors:
        print(f"ERROR    {e}")

    if draft is not None:
        print("log draft (since " + str(since) + "):")
        print(json.dumps(draft, ensure_ascii=False, indent=1))

    if args.check:
        return 1 if has_changes(diff) else 0
    if args.write:
        if errors:
            print("not written: fix the errors above")
            return 1
        path.write_text(dumps(new_plan), encoding="utf-8")
        print(f"wrote {path}")
        return 0
    print("dry run: nothing written (use --write)")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
