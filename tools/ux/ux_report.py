#!/usr/bin/env python3
"""AA-1299 (S309 decision D11): the per-release table of the UX measurement (clicks and time of the main tasks).

The apps walk their main staff and agency journeys on Dev with Playwright and write one result file per run in the
format ``ux-measure.v1`` (the recorder: AA-CIS-App ``tests/e2e/ux-measure/journey.ts`` and its copies in AA-Booking and
AA-Partner). This tool reads those files and builds the release table, compared with the S300 hand counts and the
journey targets of ``tools/ux/baseline.json``, and keeps the table history on the page ``docs/guides/ux-measurement.md``.

    # the latest CI results (read-only GitHub reads with gh: the CIS workflow and the Partner E2E Dev job)
    python3 tools/ux/ux_report.py fetch --dest .tmp-session/ux
    # plus agent-run files (Booking, the CIS tech lead journey) copied next to them, then:
    python3 tools/ux/ux_report.py build --input .tmp-session/ux --label "S310" \\
        --json .tmp-session/ux/report.json --markdown .tmp-session/ux/report.md
    python3 tools/ux/ux_report.py page --report .tmp-session/ux/report.json --page docs/guides/ux-measurement.md

Nothing here gates: the targets are the audit's journey targets, reported as "meets" or "over"; a release that is
slower or longer than the previous one shows its difference. Standard library only; ``fetch`` shells out to ``gh``.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

SCHEMA = "ux-measure.v1"
REPORT_SCHEMA = "ux-report.v1"
HERE = Path(__file__).resolve().parent
BASELINE = HERE / "baseline.json"
START = "<!-- ux-releases:start -->"
END = "<!-- ux-releases:end -->"
APPS = ("cis", "booking", "crm", "studio")

# Where CI keeps the results: (repo, workflow file, artifact name prefix). AA-Booking has no workflow yet (agent-run).
SOURCES = (
    ("AdventureAsia365-Ecosys/AA-CIS-App", "ux-measure.yml", "ux-measure-cis-"),
    ("AdventureAsia365-Ecosys/AA-Partner", "e2e-dev.yml", "ux-measure-partner-"),
)


class ReportError(ValueError):
    """A result file or the baseline does not have the expected shape."""


# ── reading ───────────────────────────────────────────────────────────────────────────────────────────────────────


def _need(cond: bool, msg: str) -> None:
    if not cond:
        raise ReportError(msg)


def validate(doc: Any, where: str) -> dict:
    """Check one ``ux-measure.v1`` file; returns it unchanged."""
    _need(isinstance(doc, dict), f"{where}: not a JSON object")
    _need(doc.get("schema") == SCHEMA, f"{where}: schema is {doc.get('schema')!r}, expected {SCHEMA!r}")
    for key in ("repo", "release", "host", "measured_at", "runner"):
        _need(isinstance(doc.get(key), str) and doc[key], f"{where}: missing {key}")
    _need(doc["runner"] in ("ci", "local"), f"{where}: runner must be ci or local")
    _need(isinstance(doc.get("journeys"), list) and doc["journeys"], f"{where}: no journeys")
    for j in doc["journeys"]:
        jid = j.get("id", "?")
        _need(isinstance(j.get("id"), str) and re.fullmatch(r"[a-z]+\.[a-z_]+", j["id"]) is not None,
              f"{where}: journey id {jid!r} is not <app>.<task>")
        _need(j.get("app") in APPS, f"{where}: {jid}: app must be one of {', '.join(APPS)}")
        for key in ("title", "role", "identity"):
            _need(isinstance(j.get(key), str) and j[key], f"{where}: {jid}: missing {key}")
        _need(isinstance(j.get("runs"), list) and j["runs"], f"{where}: {jid}: no runs")
        for r in j["runs"]:
            _need(isinstance(r.get("ok"), bool), f"{where}: {jid}: a run has no ok")
            for key in ("clicks", "fields", "ms"):
                _need(isinstance(r.get(key), int) and r[key] >= 0, f"{where}: {jid}: a run's {key} is not a count")
            _need(isinstance(r.get("steps"), list), f"{where}: {jid}: a run has no steps")
            for s in r["steps"]:
                _need("?" not in str(s.get("path", "")), f"{where}: {jid}: a step path carries a query string")
    return doc


def load_files(paths: Iterable[str]) -> list[dict]:
    """Every ``*.json`` result file under the given files or folders (other JSON files are skipped)."""
    found: list[Path] = []
    for p in paths:
        path = Path(p)
        _need(path.exists(), f"{path}: not found")
        found.extend(sorted(path.rglob("*.json")) if path.is_dir() else [path])
    docs = []
    for path in found:
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise ReportError(f"{path}: not JSON ({e})") from e
        if isinstance(doc, dict) and doc.get("schema") == REPORT_SCHEMA:
            continue  # an earlier report in the same folder
        docs.append(validate(doc, str(path)))
    _need(bool(docs), "no ux-measure.v1 file found")
    return docs


def load_baseline(path: Path = BASELINE) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    _need(data.get("schema") == "ux-baseline.v1", f"{path}: schema must be ux-baseline.v1")
    _need(isinstance(data.get("journeys"), dict), f"{path}: journeys must be an object")
    return data


# ── summary ───────────────────────────────────────────────────────────────────────────────────────────────────────


def _median(values: list[int]) -> Optional[float]:
    return float(statistics.median(values)) if values else None


def _s(ms: Optional[float]) -> Optional[float]:
    return None if ms is None else round(ms / 1000, 1)


def summarise(journey: dict) -> dict:
    """The numbers of one journey over its runs: clicks (and whether every run agreed), median times per step."""
    runs = journey["runs"]
    ok = [r for r in runs if r["ok"]]
    clicks = sorted({r["clicks"] for r in ok})
    fields = sorted({r["fields"] for r in ok})
    steps: list[dict] = []
    if ok:
        names = [s["name"] for s in ok[0]["steps"]]
        for i, name in enumerate(names):
            ms = [r["steps"][i]["ms"] for r in ok if i < len(r["steps"]) and r["steps"][i]["name"] == name]
            steps.append({"name": name, "clicks": ok[0]["steps"][i]["clicks"], "time_s": _s(_median(ms))})
    slowest = max((s for s in steps if s["clicks"]), key=lambda s: s["time_s"] or 0, default=None)
    variants = Counter(r.get("variant") for r in ok if r.get("variant"))
    return {
        "id": journey["id"],
        "title": journey["title"],
        "app": journey["app"],
        "role": journey["role"],
        "identity": journey["identity"],
        "runs": len(runs),
        "ok_runs": len(ok),
        "clicks": clicks[0] if len(clicks) == 1 else (clicks or None),
        "fields": fields[0] if len(fields) == 1 else (fields or None),
        "stable": len(ok) == len(runs) and len(clicks) == 1,
        "time_s": _s(_median([r["ms"] for r in ok])),
        "steps": steps,
        "slowest_step": slowest,
        "variant": variants.most_common(1)[0][0] if variants else None,
        "observed": next((r["observed"] for r in reversed(ok) if r.get("observed")), None),
        "error": next((r["error"] for r in runs if not r["ok"] and r.get("error")), None),
    }


def _single(v: Any) -> Optional[int]:
    return v if isinstance(v, int) else None


def compare(row: dict, base: Optional[dict], previous: Optional[dict]) -> dict:
    """Add the hand count, the target and the previous release to a summary row (in place); returns the row."""
    clicks = _single(row["clicks"])
    hand = (base or {}).get("hand") or {}
    target = (base or {}).get("target") or {}
    row["hand_clicks"] = hand.get("clicks")
    row["hand_time_s"] = hand.get("time_s")
    row["hand_step"] = hand.get("step")
    row["target_clicks"] = target.get("clicks")
    row["click_change_vs_hand"] = None if clicks is None or hand.get("clicks") is None else clicks - hand["clicks"]
    if hand.get("time_s") is not None:
        timed = next((s for s in row["steps"] if s["name"] == hand.get("step")), None) if hand.get("step") else row
        now = (timed or {}).get("time_s")
        row["time_change_vs_hand_s"] = None if now is None else round(now - hand["time_s"], 1)
    else:
        row["time_change_vs_hand_s"] = None
    if not row["ok_runs"]:
        row["target_status"] = "not measured"
    elif target.get("clicks") is None or clicks is None:
        row["target_status"] = "no target" if target.get("clicks") is None else "unstable"
    else:
        row["target_status"] = "meets" if clicks <= target["clicks"] else "over"
    if previous and previous.get("ok_runs"):
        pc, pt = _single(previous.get("clicks")), previous.get("time_s")
        row["vs_previous"] = {
            "release": previous.get("release"),
            "clicks": None if clicks is None or pc is None else clicks - pc,
            "time_s": None if row["time_s"] is None or pt is None else round(row["time_s"] - pt, 1),
        }
    else:
        row["vs_previous"] = None
    return row


def build(docs: list[dict], baseline: dict, label: str, previous: Optional[dict] = None,
          now: Callable[[], datetime] = lambda: datetime.now(timezone.utc)) -> dict:
    """The report of one release: one row per journey (the latest file wins when a journey appears twice)."""
    latest: dict[str, tuple[dict, dict]] = {}
    for doc in sorted(docs, key=lambda d: d["measured_at"]):
        for j in doc["journeys"]:
            latest[j["id"]] = (doc, j)
    prev_rows = {r["id"]: r for r in (previous or {}).get("rows", [])}
    order = list(baseline["journeys"])
    rows = []
    for jid in sorted(latest, key=lambda k: (order.index(k) if k in order else len(order), k)):
        doc, j = latest[jid]
        row = summarise(j)
        row.update({"repo": doc["repo"], "release": doc["release"][:12], "runner": doc["runner"],
                    "measured_at": doc["measured_at"]})
        prev = prev_rows.get(jid)
        if prev is not None:
            prev = {**prev, "release": prev.get("release")}
        rows.append(compare(row, baseline["journeys"].get(jid), prev))
    releases: dict[str, str] = {}
    for row in rows:
        releases.setdefault(row["repo"], row["release"][:8])
    return {
        "schema": REPORT_SCHEMA,
        "label": label,
        "generated_at": now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "measured": sorted({r["measured_at"][:10] for r in rows}),
        "releases": releases,
        "rows": rows,
        "missing": [jid for jid in order if jid not in latest],
    }


# ── markdown ──────────────────────────────────────────────────────────────────────────────────────────────────────


def _n(v: Any) -> str:
    if v is None:
        return "-"
    if isinstance(v, list):
        return " / ".join(str(x) for x in v)
    return str(v)


def _signed(v: Optional[float]) -> str:
    if v is None:
        return "-"
    return f"+{v:g}" if v > 0 else f"{v:g}"


def markdown(report: dict) -> str:
    """The release section of the page: a heading, the table and the notes of journeys that did not run."""
    rel = ", ".join(f"{repo} `{sha}`" for repo, sha in sorted(report["releases"].items()))
    lines = [
        f"### {report['label']} (measured {', '.join(report['measured'])})",
        "",
        f"Releases: {rel}.",
        "",
        "| Journey | Role | Clicks | Hand count (S300) | Target | Time (s) | Slowest step (s) | vs previous | Stable | Variant |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in report["rows"]:
        hand = _n(r["hand_clicks"])
        if r["hand_time_s"] is not None:
            hand += f", {r['hand_time_s']:g} s" + (f" ({r['hand_step']})" if r["hand_step"] else "")
        target = "-" if r["target_clicks"] is None else f"{r['target_clicks']} ({r['target_status']})"
        slow = "-" if not r["slowest_step"] else f"{r['slowest_step']['name']} {_n(r['slowest_step']['time_s'])}"
        prev = r.get("vs_previous")
        vs = "-" if not prev else f"{_signed(prev['clicks'])} clicks, {_signed(prev['time_s'])} s"
        stable = "yes" if r["stable"] else f"no ({r['ok_runs']}/{r['runs']} ok)"
        lines.append(
            f"| {r['title']} (`{r['id']}`) | {r['role']} | {_n(r['clicks'])} | {hand} | {target} | "
            f"{_n(r['time_s'])} | {slow} | {vs} | {stable} | {r['variant'] or '-'} |"
        )
    notes = [f"- `{r['id']}` did not reach its end: {r['error']}" for r in report["rows"] if r["error"]]
    notes += [f"- `{jid}` was not measured in this release." for jid in report["missing"]]
    observed = [f"- `{r['id']}` saw: " + ", ".join(f"{k} {v}" for k, v in r["observed"].items())
                for r in report["rows"] if r.get("observed")]
    if notes or observed:
        lines += [""] + notes + observed
    return "\n".join(lines) + "\n"


def update_page(page_text: str, report: dict) -> str:
    """Put the release section first inside the page's release block; a section with the same label is replaced."""
    _need(START in page_text and END in page_text, f"the page has no {START} ... {END} block")
    head, rest = page_text.split(START, 1)
    body, tail = rest.split(END, 1)
    sections = re.split(r"(?m)^(?=### )", body.strip("\n"))
    keep = [s.strip("\n") for s in sections if s.strip() and not s.startswith(f"### {report['label']} (")]
    keep = [s for s in keep if s.startswith("### ")]  # the placeholder line before the first release goes
    new_body = "\n\n".join([markdown(report).strip("\n")] + keep)
    return f"{head}{START}\n{new_body}\n{END}{tail}"


def previous_report(path: Optional[str]) -> Optional[dict]:
    if not path:
        return None
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    _need(data.get("schema") == REPORT_SCHEMA, f"{path}: not a {REPORT_SCHEMA} report")
    return data


# ── fetch (read-only GitHub reads through gh) ─────────────────────────────────────────────────────────────────────


Runner = Callable[[list[str]], str]


def _gh(args: list[str]) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, timeout=120).stdout


def fetch(dest: str, runner: Runner = _gh, look_back: int = 10) -> list[str]:
    """Download the newest measurement artifact of each CI source into ``dest/<repo>/``; returns the folders.

    Looks at the newest ``look_back`` runs of main of each workflow (a red E2E Dev run can still carry the measurement
    of its ux-measure job) and takes the first one that has the artifact.
    """
    got = []
    for repo, workflow, prefix in SOURCES:
        runs = json.loads(runner(["run", "list", "-R", repo, "--workflow", workflow, "--branch", "main",
                                  "--limit", str(look_back), "--json", "databaseId"]))
        for run in runs:
            run_id = str(run["databaseId"])
            names = json.loads(runner(["api", f"repos/{repo}/actions/runs/{run_id}/artifacts",
                                       "--jq", "[.artifacts[] | select(.expired == false) | .name]"]))
            if not any(n.startswith(prefix) for n in names):
                continue
            folder = os.path.join(dest, repo.split("/")[-1])
            os.makedirs(folder, exist_ok=True)
            runner(["run", "download", run_id, "-R", repo, "-p", f"{prefix}*", "-D", folder])
            got.append(folder)
            break
    return got


# ── command line ──────────────────────────────────────────────────────────────────────────────────────────────────


def main(argv: Optional[list[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build the release table from ux-measure.v1 files")
    b.add_argument("--input", nargs="+", required=True, help="result files or folders")
    b.add_argument("--label", required=True, help='the release name, e.g. "S310" or "2026-12-10"')
    b.add_argument("--baseline", default=str(BASELINE))
    b.add_argument("--previous", help="the previous release's report JSON (adds the difference)")
    b.add_argument("--json", dest="json_out")
    b.add_argument("--markdown", dest="md_out")
    p = sub.add_parser("page", help="put a report at the top of the page's release block")
    p.add_argument("--report", required=True)
    p.add_argument("--page", default="docs/guides/ux-measurement.md")
    p.add_argument("--check", action="store_true", help="exit 1 when the page would change (no write)")
    f = sub.add_parser("fetch", help="download the newest CI measurement artifacts (gh, read-only)")
    f.add_argument("--dest", required=True)
    args = ap.parse_args(argv)
    try:
        if args.cmd == "build":
            report = build(load_files(args.input), load_baseline(Path(args.baseline)), args.label,
                           previous_report(args.previous))
            if args.json_out:
                Path(args.json_out).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            text = markdown(report)
            if args.md_out:
                Path(args.md_out).write_text(text, encoding="utf-8")
            else:
                sys.stdout.write(text)
        elif args.cmd == "page":
            report = previous_report(args.report)
            page = Path(args.page)
            old = page.read_text(encoding="utf-8")
            new = update_page(old, report)
            if args.check:
                return 0 if new == old else 1
            page.write_text(new, encoding="utf-8")
            print(f"{page}: release {report['label']} written")
        else:
            for folder in fetch(args.dest):
                print(folder)
    except (ReportError, OSError, subprocess.SubprocessError) as e:
        print(f"ux_report: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
