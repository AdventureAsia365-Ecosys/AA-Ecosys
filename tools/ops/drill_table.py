#!/usr/bin/env python3
"""AA-1272 (S310) — the ops drill table: the runbook table of the operations index and the core drill table of the
drill index, both generated, so neither can drift from the runbook pages again.

Two sources, one generated block each:

  - every page under docs/ops/runbooks/ (its front-matter: title, status, last_tested, tested_where, superseded_by)
    -> the runbook table of docs/ops/README.md, between ``<!-- ops-drills:runbooks:begin ... -->`` and
    ``<!-- ops-drills:runbooks:end -->``;
  - docs/ops/drills/drills.yaml (the drill plan of the six core runbooks, S309 decision D3, and the restore drill of
    the weekly cross-region database copy) -> the core drill table of docs/ops/drills/README.md, between
    ``<!-- ops-drills:core:begin ... -->`` and ``<!-- ops-drills:core:end -->``.

``check`` exits 1 on:

  - a generated block that no longer matches its sources (``render --write`` fixes it), or a page without exactly one
    pair of its markers;
  - a runbook page whose front-matter does not parse, or misses ``title`` or ``status``;
  - a drill line that breaks the registry rules: an unknown key, a missing or duplicate ``DRL-NN`` id, an unknown
    ``state`` or ``run_by``, a ``runbook`` or ``steps`` link that does not resolve (path and ``#heading``), a planned
    drill without an ISO ``planned`` date, a passed or failed drill without ``last_run``, ``result`` or an
    ``evidence`` path that exists, an ``OC-NNN`` calendar line that docs/ops/calendar.yaml does not have, or an issue
    id in a title or result (they show on rendered pages);
  - the activation rule (D3): a passed drill with ``activates: true`` whose runbook is not ``status: active``, or (a
    page under docs/ops/runbooks/) whose ``last_tested`` is not a date on or after the drill's ``last_run``.

The rendered tables never depend on today's date, so a table goes stale only when a source changes. Standard library
only; the YAML is read with the subset parser of tools/ops/golive_gate.py (front-matter included).

    python3 tools/ops/drill_table.py check
    python3 tools/ops/drill_table.py render            # print both blocks
    python3 tools/ops/drill_table.py render --write    # rewrite both pages
    python3 tools/ops/drill_table.py status            # the drills still planned or failed (session start)
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any, Optional

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from golive_gate import GateError, check_link, parse_yaml  # noqa: E402 - shared YAML subset parser and link check

REGISTRY = "docs/ops/drills/drills.yaml"
RUNBOOK_DIR = "docs/ops/runbooks"
INDEX_PAGE = "docs/ops/README.md"
DRILL_PAGE = "docs/ops/drills/README.md"
CALENDAR = "docs/ops/calendar.yaml"

TOOL = "tools/ops/drill_table.py render --write"
BLOCKS = {
    # block name -> page it lives in
    "runbooks": INDEX_PAGE,
    "core": DRILL_PAGE,
}

STATES = ("planned", "passed", "failed")
RUN_BY = ("agent", "tech lead", "agent + tech lead")
DRILL_ID = re.compile(r"^DRL-[0-9]{2}$")
CAL_ID = re.compile(r"^OC-[0-9]{3}$")
ISO = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
ISSUE_ID = re.compile(r"\bAA-[0-9]+\b")
TOP_KEYS = {"version", "updated", "drills"}
DRILL_KEYS = {"id", "title", "runbook", "steps", "run_by", "activates", "state", "planned", "last_run", "result",
              "evidence", "evidence_plan", "calendar", "source"}
REQUIRED = ("id", "title", "runbook", "steps", "run_by", "activates", "state", "source")


class DrillError(ValueError):
    pass


# --------------------------------------------------------------------------------------------------------------------
# Sources
# --------------------------------------------------------------------------------------------------------------------


def front_matter(text: str) -> Optional[str]:
    """The raw front-matter block of a Markdown page, or None when the page has none."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---\n", 4)
    if end < 0:
        raise DrillError("front-matter is never closed with '---'")
    return text[4:end]


def load_runbooks(root: Path) -> tuple[list[dict], list[str]]:
    """[{path, id, title, status, last_tested, tested_where, superseded_by}] of docs/ops/runbooks/*.md, sorted by
    file name; plus the problems found."""
    pages: list[dict] = []
    problems: list[str] = []
    for path in sorted((root / RUNBOOK_DIR).glob("*.md")):
        rel = path.relative_to(root).as_posix()
        try:
            raw = front_matter(path.read_text(encoding="utf-8"))
            if raw is None:
                raise DrillError("no front-matter")
            fm = parse_yaml(raw)
            if not isinstance(fm, dict):
                raise DrillError("front-matter is not a mapping")
        except (DrillError, GateError) as exc:
            problems.append(f"{rel}: {exc}")
            continue
        for key in ("title", "status"):
            if not fm.get(key):
                problems.append(f"{rel}: front-matter has no {key}")
        pages.append({"path": rel, "id": fm.get("id"), "title": str(fm.get("title") or rel),
                      "status": fm.get("status"), "last_tested": fm.get("last_tested"),
                      "tested_where": fm.get("tested_where"), "superseded_by": fm.get("superseded_by")})
    return pages, problems


def page_front_matter(root: Path, rel: str) -> Optional[dict]:
    path = root / rel
    if not path.is_file():
        return None
    try:
        raw = front_matter(path.read_text(encoding="utf-8"))
        fm = parse_yaml(raw) if raw is not None else None
    except (DrillError, GateError):
        return None
    return fm if isinstance(fm, dict) else None


def load_registry(root: Path, rel: str = REGISTRY) -> dict:
    try:
        doc = parse_yaml((root / rel).read_text(encoding="utf-8"))
    except GateError as exc:
        raise DrillError(f"{rel}: {exc}") from None
    if not isinstance(doc, dict):
        raise DrillError(f"{rel}: must be a mapping")
    return doc


def calendar_ids(root: Path) -> set[str]:
    path = root / CALENDAR
    if not path.is_file():
        return set()
    return set(re.findall(r"^\s*-\s+id:\s*(OC-[0-9]{3})\s*$", path.read_text(encoding="utf-8"), flags=re.M))


def _date(value: Any) -> Optional[date]:
    if isinstance(value, str) and ISO.match(value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None
    return None


# --------------------------------------------------------------------------------------------------------------------
# Rules
# --------------------------------------------------------------------------------------------------------------------


def validate(doc: dict, root: Path) -> list[str]:
    """Every registry and activation problem, as one line each (empty = fine)."""
    problems: list[str] = []
    extra = set(doc) - TOP_KEYS
    if extra:
        problems.append(f"{REGISTRY}: unknown top-level key(s) {', '.join(sorted(extra))}")
    drills = doc.get("drills")
    if not isinstance(drills, list) or not drills:
        return problems + [f"{REGISTRY}: 'drills' must be a non-empty list"]
    seen: set[str] = set()
    cal = calendar_ids(root)
    for n, d in enumerate(drills, start=1):
        if not isinstance(d, dict):
            problems.append(f"drill #{n}: must be a mapping")
            continue
        did = d.get("id")
        tag = did if isinstance(did, str) else f"drill #{n}"
        for key in sorted(set(d) - DRILL_KEYS):
            problems.append(f"{tag}: unknown key {key!r}")
        for key in REQUIRED:
            if d.get(key) in (None, ""):
                problems.append(f"{tag}: {key} is required")
        if isinstance(did, str):
            if not DRILL_ID.match(did):
                problems.append(f"{tag}: id must look like DRL-NN")
            if did in seen:
                problems.append(f"{tag}: duplicate id")
            seen.add(did)
        if d.get("run_by") not in RUN_BY:
            problems.append(f"{tag}: run_by must be one of {', '.join(RUN_BY)}")
        if not isinstance(d.get("activates"), bool):
            problems.append(f"{tag}: activates must be true or false")
        for key in ("runbook", "steps"):
            if d.get(key):
                err = check_link(d[key], root)
                if err:
                    problems.append(f"{tag}: {key} {err}")
        for key in ("title", "result"):
            if isinstance(d.get(key), str) and ISSUE_ID.search(d[key]):
                problems.append(f"{tag}: no issue id in {key} (it shows on rendered pages; put it in source)")
        if d.get("calendar") is not None:
            if not (isinstance(d["calendar"], str) and CAL_ID.match(d["calendar"])):
                problems.append(f"{tag}: calendar must look like OC-NNN")
            elif d["calendar"] not in cal:
                problems.append(f"{tag}: calendar {d['calendar']} is not a line of {CALENDAR}")
        state = d.get("state")
        if state not in STATES:
            problems.append(f"{tag}: state must be one of {', '.join(STATES)}")
            continue
        if state == "planned":
            if _date(d.get("planned")) is None:
                problems.append(f"{tag}: a planned drill needs an ISO planned date")
            if not d.get("evidence_plan"):
                problems.append(f"{tag}: a planned drill needs evidence_plan (where the evidence will go)")
            continue
        # passed or failed: it ran
        run = _date(d.get("last_run"))
        if run is None:
            problems.append(f"{tag}: a {state} drill needs an ISO last_run date")
        if not d.get("result"):
            problems.append(f"{tag}: a {state} drill needs a one-line result")
        ev = d.get("evidence")
        if not ev:
            problems.append(f"{tag}: a {state} drill needs an evidence path")
        else:
            err = check_link(ev, root)
            if err:
                problems.append(f"{tag}: evidence {err}")
        if state == "passed" and d.get("activates") is True and d.get("runbook") and run is not None:
            problems += _activation_problems(tag, str(d["runbook"]).partition("#")[0], run, root)
    return problems


def _activation_problems(tag: str, page: str, run: date, root: Path) -> list[str]:
    fm = page_front_matter(root, page)
    if fm is None:
        return [f"{tag}: cannot read the front-matter of {page}"]
    out = []
    if fm.get("status") != "active":
        out.append(f"{tag}: passed with activates true, so {page} must be status active (S309 decision D3); "
                   f"it is {fm.get('status')}")
    if page.startswith(RUNBOOK_DIR + "/"):
        tested = _date(fm.get("last_tested"))
        if tested is None or tested < run:
            out.append(f"{tag}: {page} last_tested must be a date on or after the drill's last_run {run.isoformat()}"
                       f" (it is {fm.get('last_tested')})")
        if fm.get("tested_where") in (None, ""):
            out.append(f"{tag}: {page} needs tested_where and tested_evidence for the drill")
    return out


# --------------------------------------------------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------------------------------------------------


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _rel(target: str, page: str) -> str:
    path, _, anchor = target.partition("#")
    rel = os.path.relpath(path, os.path.dirname(page)).replace(os.sep, "/")
    if path.endswith("/"):
        rel += "/"  # a folder link keeps its slash (relpath drops it)
    return rel + (f"#{anchor}" if anchor else "")


def status_text(rb: dict, by_id: dict[str, dict], page: str) -> str:
    status = rb.get("status")
    if status == "superseded":
        new = by_id.get(str(rb.get("superseded_by")))
        if new:
            return f"superseded by [{_cell(new['title'])}]({_rel(new['path'], page)})"
        return f"superseded by {_cell(rb.get('superseded_by') or '-')}"
    if status == "draft":
        return "draft, UNTESTED" if _date(rb.get("last_tested")) is None else "draft (tested)"
    return _cell(status or "-")


def tested_text(rb: dict) -> str:
    tested = _date(rb.get("last_tested"))
    if tested is None:
        return "-"
    where = rb.get("tested_where")
    return f"{tested.isoformat()} ({_cell(where)})" if where else tested.isoformat()


def _drill_of(drills: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for d in drills:
        if isinstance(d, dict) and d.get("runbook"):
            out.setdefault(str(d["runbook"]).partition("#")[0], []).append(d)
    return out


def render_runbooks(runbooks: list[dict], drills: list[dict], page: str = INDEX_PAGE) -> str:
    """The runbook table of the operations index: the core runbooks first (registry order), then the rest by file."""
    by_id = {str(rb["id"]): rb for rb in runbooks if rb.get("id")}
    by_path = {rb["path"]: rb for rb in runbooks}
    drills_of = _drill_of(drills)
    order: list[str] = []
    for d in drills:
        path = str(d.get("runbook", "")).partition("#")[0]
        if path in by_path and path not in order:
            order.append(path)
    core = set(order)
    order += [rb["path"] for rb in runbooks if rb["path"] not in core]
    out = ["| Runbook | Status | Last tested | Core drill |", "|---|---|---|---|"]
    for path in order:
        rb = by_path[path]
        drill_cells = []
        for d in drills_of.get(path, []):
            anchor = _rel(str(d["steps"]), page)
            drill_cells.append(f"[{_cell(d['id'])}]({anchor}) {_cell(d.get('state', ''))}")
        out.append("| " + " | ".join([
            f"[{_cell(rb['title'])}]({_rel(path, page)})",
            status_text(rb, by_id, page),
            tested_text(rb),
            ", ".join(drill_cells) or "-",
        ]) + " |")
    n_active = sum(1 for rb in runbooks if rb.get("status") == "active")
    n_untested = sum(1 for rb in runbooks if rb.get("status") == "draft" and _date(rb.get("last_tested")) is None)
    out += ["", f"{len(runbooks)} runbooks: {n_active} active, {n_untested} draft and untested. Status and last test "
                f"come from each page's front-matter; the core drills from `{REGISTRY}`."]
    return "\n".join(out)


def render_core(drills: list[dict], page: str = DRILL_PAGE) -> str:
    out = ["| Drill | What it proves | Runbook | Run by | State | Planned / last run | Evidence | Steps |",
           "|---|---|---|---|---|---|---|---|"]
    for d in drills:
        if not isinstance(d, dict):
            continue
        runbook = str(d.get("runbook", ""))
        label = runbook.partition("#")[0].rsplit("/", 1)[-1].removesuffix(".md")
        if "#" in runbook:
            label += " (section)"
        state = str(d.get("state", ""))
        if state == "planned":
            when = f"planned {d.get('planned', '-')}"
            evidence = f"to `{_cell(d.get('evidence_plan', '-'))}`"
        else:
            when = f"{state} {d.get('last_run', '-')}: {_cell(d.get('result', ''))}"
            ev = str(d.get("evidence", ""))
            evidence = f"[`{_cell(ev.rstrip('/').rsplit('/', 1)[-1])}`]({_rel(ev, page)})" if ev else "-"
        if d.get("calendar"):
            when += f" (ops calendar {_cell(d['calendar'])})"
        activation = " (pass switches the runbook to active)" if d.get("activates") is True else ""
        out.append("| " + " | ".join([
            _cell(d.get("id", "")),
            _cell(d.get("title", "")) + activation,
            f"[{_cell(label)}]({_rel(runbook, page)})",
            _cell(d.get("run_by", "")),
            _cell(state),
            when,
            evidence,
            f"[steps]({_rel(str(d.get('steps', '')), page)})",
        ]) + " |")
    return "\n".join(out)


def markers(name: str) -> tuple[str, re.Pattern, re.Pattern]:
    begin = f"<!-- ops-drills:{name}:begin (generated by {TOOL}; do not edit by hand) -->"
    begin_re = re.compile(rf"^<!--\s*ops-drills:{name}:begin\b.*-->\s*$")
    end_re = re.compile(rf"^<!--\s*ops-drills:{name}:end\s*-->\s*$")
    return begin, begin_re, end_re


def splice(page_text: str, name: str, block: str, page: str) -> str:
    begin, begin_re, end_re = markers(name)
    lines = page_text.split("\n")
    begins = [i for i, line in enumerate(lines) if begin_re.match(line)]
    ends = [i for i, line in enumerate(lines) if end_re.match(line)]
    if len(begins) != 1 or len(ends) != 1 or ends[0] < begins[0]:
        raise DrillError(f"{page}: needs exactly one ops-drills:{name}:begin marker followed by one "
                         f"ops-drills:{name}:end marker")
    return "\n".join(lines[:begins[0]] + [begin, "", block, "", f"<!-- ops-drills:{name}:end -->"]
                     + lines[ends[0] + 1:])


def blocks(root: Path, registry: str = REGISTRY) -> tuple[dict[str, str], list[str]]:
    """({block name: rendered text}, problems)."""
    doc = load_registry(root, registry)
    runbooks, problems = load_runbooks(root)
    drills = [d for d in (doc.get("drills") or []) if isinstance(d, dict)]
    problems += validate(doc, root)
    return {"runbooks": render_runbooks(runbooks, drills), "core": render_core(drills)}, problems


def stale_pages(root: Path, rendered: dict[str, str]) -> list[str]:
    out = []
    for name, page in BLOCKS.items():
        text = (root / page).read_text(encoding="utf-8")
        try:
            if splice(text, name, rendered[name], page) != text:
                out.append(f"{page}: the ops-drills:{name} table is stale; run python3 {TOOL}")
        except DrillError as exc:
            out.append(str(exc))
    return out


# --------------------------------------------------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------------------------------------------------


def cmd_check(args: argparse.Namespace) -> int:
    root = Path(args.root)
    try:
        rendered, problems = blocks(root, args.registry)
    except DrillError as exc:
        print(f"ERROR {exc}")
        return 1
    problems += stale_pages(root, rendered)
    for p in problems:
        print(f"ERROR {p}")
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as fh:
            fh.write("## Ops drill table\n\n")
            fh.write("All rules hold; both generated tables are up to date.\n" if not problems else
                     "\n".join(f"- {p}" for p in problems) + "\n")
    if problems:
        return 1
    print("ops drill tables OK")
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    root = Path(args.root)
    rendered, problems = blocks(root, args.registry)
    for p in problems:
        print(f"WARNING {p}", file=sys.stderr)
    if not args.write:
        for name in BLOCKS:
            print(f"--- {name} ---\n{rendered[name]}\n")
        return 0
    for name, page in BLOCKS.items():
        path = root / page
        old = path.read_text(encoding="utf-8")
        new = splice(old, name, rendered[name], page)
        if new == old:
            print(f"{page} already up to date")
        else:
            path.write_text(new, encoding="utf-8")
            print(f"rewrote {page}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    doc = load_registry(Path(args.root), args.registry)
    open_drills = [d for d in doc.get("drills") or [] if isinstance(d, dict) and d.get("state") != "passed"]
    for d in open_drills:
        when = d.get("planned") if d.get("state") == "planned" else d.get("last_run")
        print(f"{d.get('id')} {d.get('state')} {when} {d.get('run_by')}: {d.get('title')}")
    if not open_drills:
        print("every drill passed")
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--root", default=str(REPO_ROOT), help="repo root (default: this repo)")
    ap.add_argument("--registry", default=REGISTRY)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="validate the drill registry and the activation rule; fail on a stale table")
    c.add_argument("--summary", help="append a Markdown summary to this file (GITHUB_STEP_SUMMARY)")
    r = sub.add_parser("render", help="print or rewrite both generated tables")
    r.add_argument("--write", action="store_true")
    sub.add_parser("status", help="the drills still planned or failed")
    args = ap.parse_args(argv)
    return {"check": cmd_check, "render": cmd_render, "status": cmd_status}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
