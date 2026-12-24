#!/usr/bin/env python3
"""AA-1280 (S306) — the LLM failover drill of the three apps that call models: CIS, TripPlanner and the CRM. PAID with
--apply (a few tiny probe requests per app, a few hundredths of a cent each). Operator only (the orchestrating session):
it runs scripts in the CIS and CRM containers over ECS exec and invokes the TripPlanner assembly Lambda directly; the
subagent hooks refuse both.

Each app already has its own drill, offline-tested in its repo; this tool only drives them in order, keeps their
outputs and writes one summary for the three apps:

  CIS          tools/llm/aa1194_failover_drill.py through tools/ecs/ecsx.sh on aa-cis-dev-api (DRILL_ACTOR, APPLY,
               DRILL_CALLS): per route family, switches the CIS registry connections of the earlier hops off (audited)
               and puts them back; ledger shared.llm_call_log stage adhoc_aa1194. Its own bound: DRILL_MAX_USD and the
               ad-hoc run cap (Platform > Settings).
  TripPlanner  AA-TripPlanner-Web backend/assembly/failover_drill.py, the assembly Lambda's direct-invoke op
               {"failover_drill": {"apply": bool, "calls": n, "stop_usd": <budget>}}: the chat route's hops (acc3, then
               acc1 since AA-1280), the earlier hops left out for the request only; ledger shared.llm_call_log stage
               adhoc_aa1280_drill_tp.
  CRM          AA-Partner api/scripts/aa1280_failover_drill_crm.py through tools/ecs/ecsx.sh on aa-crm-dev-api
               (DRILL_APPLY, DRILL_STOP_USD, DRILL_CALLS): the draft route's hops (acc1, then the CRM's own
               connection), the earlier hops left out for the run only; ledger crm.llm_call stage
               crm_adhoc_aa1280_drill. AA-1440: ECS exec is off on the CRM services and ecsx.sh sends aa-crm-* to the
               one-off read task (no task role, read-only DB sessions), where this drill cannot make model calls or
               write its ledger rows. The CRM side therefore runs only inside the tech lead's exec window
               (docs/ops/runbooks/crm-exec-break-glass.md) with --crm-break-glass, which runs ecsx.sh in its local
               mode; without the flag a command that includes the CRM side is refused before anything runs.

Budgets of the TripPlanner and CRM sides have no default: the operator states each (the issue expects the whole drill
below 0.05 USD). A dry run (no --apply) makes no model call and switches nothing on any side.

  python3 tools/llm/aa1280_failover_drill.py plan
  python3 tools/llm/aa1280_failover_drill.py all --actor s306-aa1280-drill --crm-break-glass  # three dry runs (window open)
  python3 tools/llm/aa1280_failover_drill.py all --actor s306-aa1280-drill --crm-break-glass --apply --stop-usd-tp 0.02 --stop-usd-crm 0.02
  python3 tools/llm/aa1280_failover_drill.py tp --apply --stop-usd 0.02                       # one app only

Outputs land in --out (default .tmp-session/aa1280-drill/<UTC date>/, gitignored): cis-output.txt, tp-invoke.json,
crm-output.txt, summary.json and report.md (the results table of docs/ops/drills/llm-failover-drill.md). No account
ID is written here: the Lambda name is looked up.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

ROOT = Path(__file__).resolve().parents[2]
# AA-1004 (S305): AA_AWS_PROFILE, else the Identity Center profile aa365-sso. The ECS exec helper gets the same profile.
PROFILE = os.environ.get("AA_AWS_PROFILE", "").strip() or "aa365-sso"
REGION = "us-west-1"
CIS_SERVICE = "aa-cis-dev-api"
CRM_SERVICE = "aa-crm-dev-api"
CIS_SCRIPT = ROOT / "tools" / "llm" / "aa1194_failover_drill.py"
CRM_SCRIPT = ROOT / "apps" / "AA-Partner" / "api" / "scripts" / "aa1280_failover_drill_crm.py"
ECSX = ROOT / "tools" / "ecs" / "ecsx.sh"
APPS = ("cis", "tripplanner", "crm")
REPORT_RE = re.compile(r"=== REPORT BEGIN ===\n(.*?)=== REPORT END ===", re.S)
# The CIS drill's summary lines: "  <family> step <k> <model>@<connection>: pass, pass; 0.000100 USD"
CIS_STEP_RE = re.compile(r"^\s+(\S+) step (\d+) (\S+): ([a-z_, ]+); ([0-9.]+) USD$")
CIS_SPENT_RE = re.compile(r"^spent: ([0-9.]+) USD")
# technical-constant: the CLI read timeout of one Lambda invoke (the function's own limit is 60 s).
INVOKE_READ_TIMEOUT_S = 90
# technical-constant: the wait for a container drill's output over ECS exec (a dozen probes, a few seconds each).
EXEC_WAIT_S = 900
DEFAULT_CALLS = 1
MAX_CALLS = 5  # technical-constant: the per-hop bound every app drill enforces ("at most 5 calls per hop")
# AA-1440: the CRM side needs the CRM task role (model calls, crm.llm_call rows), which the one-off read task of
# tools/ecs/ecsx.sh does not have; it runs only in the tech lead's exec window, ecsx.sh in its local mode.
CRM_WINDOW_REFUSAL = (
    "the CRM side of the drill needs the CRM task role (model calls, crm.llm_call ledger rows); ECS exec is off on "
    "aa-crm-dev-api and tools/ecs/ecsx.sh runs aa-crm-* in the one-off read task (no task role, read-only DB), where "
    "the drill cannot run. Ask the tech lead to open the exec window (docs/ops/runbooks/crm-exec-break-glass.md), "
    "then pass --crm-break-glass; or run the other apps alone (cis / tp)."
)

Run = Callable[..., subprocess.CompletedProcess]


def _aws(*args: str) -> list:
    return ["aws", *args, "--profile", PROFILE, "--region", REGION]


@dataclass
class AppResult:
    app: str
    ok: bool
    applied: bool
    spent_usd: Optional[float] = None
    verdicts: dict = field(default_factory=dict)
    steps: list = field(default_factory=list)       # {"family", "step", "expected", "answered", "verdict", "usd"}
    notes: list = field(default_factory=list)


def _count(res: AppResult, verdict: str) -> None:
    res.verdicts[verdict] = res.verdicts.get(verdict, 0) + 1


def _ecsx(run: Run, service: str, script: Path, pairs: list, mode: Optional[str] = None) -> subprocess.CompletedProcess:
    env = {**os.environ, "ECSX_SERVICE": service, "ECSX_TIMEOUT": str(EXEC_WAIT_S), "ECSX_PROFILE": PROFILE}
    if mode:
        env["ECSX_MODE"] = mode
    return run([str(ECSX), str(script), *pairs], capture_output=True, text=True, check=False, env=env)


# --- CIS -------------------------------------------------------------------------------------------------------------

def parse_cis(text: str, rc: int, applied: bool) -> AppResult:
    """The CIS drill's printed summary (exit 0 = every step as planned)."""
    res = AppResult("cis", rc == 0, applied)
    for line in text.splitlines():
        m = CIS_STEP_RE.match(line)
        if m:
            family, step, hop, verdicts, usd = m.groups()
            for v in (x.strip() for x in verdicts.split(",") if x.strip()):
                _count(res, v)
            res.steps.append({"family": family, "step": int(step), "expected": hop, "answered": None,
                              "verdict": verdicts.strip(), "usd": float(usd)})
            continue
        m = CIS_SPENT_RE.match(line)
        if m:
            res.spent_usd = float(m.group(1))
        if line.startswith("restored: NO"):
            res.notes.append(line.strip())
        if line.startswith(("REFUSED:", "STOPPED:", "  SKIPPED:")):
            res.notes.append(line.strip())
    if rc != 0:
        res.notes.append(f"exit {rc}" + {2: " (refused before any write)", 3: " (a connection is still changed)"}
                         .get(rc, ""))
    return res


def run_cis(run: Run, *, apply: bool, calls: int, actor: str, out: Path) -> AppResult:
    if not actor:
        raise SystemExit("cis needs --actor <who-and-why> (the audit actor of every connection switch)")
    pairs = [f"DRILL_ACTOR={actor}", f"DRILL_CALLS={calls}"] + (["APPLY=1"] if apply else [])
    proc = _ecsx(run, CIS_SERVICE, CIS_SCRIPT, pairs)
    text = (proc.stdout or "") + (proc.stderr or "")
    (out / "cis-output.txt").write_text(text, encoding="utf-8")
    res = parse_cis(text, proc.returncode, apply)
    if not apply:
        res.notes.append("dry run: nothing switched, no model called")
    return res


# --- TripPlanner -----------------------------------------------------------------------------------------------------

def find_function(run: Run) -> str:
    """The assembly Lambda's name, looked up (never written down: names carry the environment)."""
    out = run(_aws("lambda", "list-functions", "--query",
                   "Functions[?contains(FunctionName, 'tripplanner') && contains(FunctionName, 'assembly')]"
                   ".FunctionName", "--output", "json"), capture_output=True, text=True, check=True)
    names = json.loads(out.stdout or "[]")
    if len(names) != 1:
        raise SystemExit(f"expected one TripPlanner assembly Lambda, found {len(names)}: pass --function")
    return names[0]


def parse_tp(answer: dict, applied: bool) -> AppResult:
    res = AppResult("tripplanner", answer.get("status") == 200 and (not applied or bool(answer.get("ok"))), applied)
    for r in answer.get("results") or []:
        _count(res, r.get("verdict", "?"))
        res.steps.append({"family": answer.get("model"), "step": r.get("step"), "expected": r.get("expected"),
                          "answered": r.get("answered"), "verdict": r.get("verdict"), "usd": r.get("cost_usd")})
    res.spent_usd = answer.get("spent_usd")
    if answer.get("status") != 200:
        res.notes.append(f"status {answer.get('status')}: {answer.get('error')} {answer.get('reason') or ''}".strip())
    if answer.get("blockers"):
        res.notes.append(f"blockers: {answer['blockers']}")
    if answer.get("stopped"):
        res.notes.append(f"stopped: {answer['stopped']}")
    if not applied:
        res.notes.append(f"dry run: hops {answer.get('hops')}, bound {answer.get('bound_usd')} USD")
    return res


def run_tp(run: Run, *, apply: bool, calls: int, stop_usd: Optional[float], function: Optional[str],
           out: Path) -> AppResult:
    if apply and not (stop_usd and stop_usd > 0):
        raise SystemExit("tp --apply needs a TripPlanner budget > 0 (--stop-usd / --stop-usd-tp)")
    function = function or find_function(run)
    spec: dict = {"apply": apply, "calls": calls}
    if stop_usd:
        spec["stop_usd"] = stop_usd
    pfile, ofile = out / "tp-payload.json", out / "tp-invoke.json"
    pfile.write_text(json.dumps({"failover_drill": spec}), encoding="utf-8")
    run(_aws("lambda", "invoke", "--function-name", function, "--payload", f"fileb://{pfile}",
             "--cli-read-timeout", str(INVOKE_READ_TIMEOUT_S), str(ofile)),
        capture_output=True, text=True, check=True)
    return parse_tp(json.loads(ofile.read_text(encoding="utf-8") or "{}"), apply)


# --- CRM -------------------------------------------------------------------------------------------------------------

def parse_crm(text: str, rc: int, applied: bool) -> AppResult:
    """The CRM script's JSON lines (one per probe, then the summary) and its report."""
    res = AppResult("crm", rc == 0, applied)
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict):
            continue
        if "verdict" in row:
            _count(res, row["verdict"])
            res.steps.append({"family": None, "step": row.get("step"), "expected": row.get("expected"),
                              "answered": row.get("answered"), "verdict": row["verdict"], "usd": row.get("cost_usd")})
        if "spent_usd" in row and "summary" in row:
            res.spent_usd = row["spent_usd"]
        for key in ("refused", "stopped"):
            if key in row:
                res.notes.append(f"{key}: {row[key]}")
        if "dry_run" in row:
            dry = row["dry_run"]
            res.notes.append(f"dry run: hops {dry.get('hops')}, bound {dry.get('bound_usd')} USD, "
                             f"blockers {dry.get('blockers')}")
    if rc != 0:
        res.notes.append(f"exit {rc}")
    return res


def run_crm(run: Run, *, apply: bool, calls: int, stop_usd: Optional[float], script: Path, agency: Optional[str],
            out: Path, break_glass: bool = False) -> AppResult:
    if not break_glass:
        raise SystemExit(CRM_WINDOW_REFUSAL)
    if apply and not (stop_usd and stop_usd > 0):
        raise SystemExit("crm --apply needs a CRM budget > 0 (--stop-usd / --stop-usd-crm)")
    if not script.is_file():
        raise SystemExit(f"CRM drill script not found: {script} (pull AA-Partner main first)")
    pairs = [f"DRILL_CALLS={calls}"]
    if apply:
        pairs += ["DRILL_APPLY=1", f"DRILL_STOP_USD={stop_usd}"]
    if agency:
        pairs.append(f"DRILL_AGENCY={agency}")
    proc = _ecsx(run, CRM_SERVICE, script, pairs, mode="local")  # the exec window is open (break_glass)
    text = (proc.stdout or "") + (proc.stderr or "")
    (out / "crm-output.txt").write_text(text, encoding="utf-8")
    m = REPORT_RE.search(text)
    if m:
        (out / "crm-report.md").write_text(m.group(1), encoding="utf-8")
    return parse_crm(text, proc.returncode, apply)


# --- plan and output -------------------------------------------------------------------------------------------------

def plan_text() -> str:
    return "\n".join([
        "AA-1280 failover drill of the three apps: the plan",
        "0. No job queued or running in shared.job and crm.job, no wave open, no deploy in progress.",
        "1. Dry run (no switch, no model call):",
        "   python3 tools/llm/aa1280_failover_drill.py all --actor <session>-aa1280-drill --crm-break-glass",
        "   Expect: CIS one hops line per family and DRY RUN; TripPlanner hops [acc3, acc1] (or [acc1] with acc3 in",
        "   not_drilled when its circuit is open) and blockers [];",
        "   CRM hops [acc1, own] and blockers [].",
        "   The CRM side needs the CRM exec window (docs/ops/runbooks/crm-exec-break-glass.md, tech lead) and",
        "   --crm-break-glass; without the window run `cis` and `tp` alone and note the CRM side as not run.",
        "2. Paid run, budgets stated by the operator (the whole drill below 0.05 USD):",
        "   python3 tools/llm/aa1280_failover_drill.py all --actor <session>-aa1280-drill --crm-break-glass --apply "
        "--stop-usd-tp 0.02 --stop-usd-crm 0.02",
        "3. CIS: wait 5 minutes (connection registry cache), then tools/llm/gateway_status.py: same state as before.",
        "4. Ledger: shared.llm_call_log stages adhoc_aa1194 (CIS) and adhoc_aa1280_drill_tp (TripPlanner);",
        "   crm.llm_call stage crm_adhoc_aa1280_drill (CRM).",
        "5. Paste report.md into docs/ops/drills/llm-failover-drill.md (Results) and the session's audit folder.",
    ])


def summarise(results: list) -> dict:
    out = {r.app: {"ok": r.ok, "applied": r.applied, "spent_usd": r.spent_usd, "verdicts": r.verdicts,
                   "steps": len(r.steps), "notes": r.notes} for r in results}
    spent = [r.spent_usd for r in results if r.spent_usd is not None]
    out["total_spent_usd"] = round(sum(spent), 6) if spent else None
    return out


def _cell(v) -> str:
    return str(v if v not in (None, "") else "-").replace("|", "\\|")


def report_md(results: list, when: str) -> str:
    lines = [f"# AA-1280 failover drill, three apps ({when})", "",
             "| App | Family / model | Step | Expected hop | Answered by | Verdict | Cost USD |",
             "|---|---|---|---|---|---|---|"]
    for r in results:
        for s in r.steps:
            lines.append(f"| {r.app} | {_cell(s.get('family'))} | {_cell(s.get('step'))} | {_cell(s.get('expected'))} "
                         f"| {_cell(s.get('answered'))} | {_cell(s.get('verdict'))} | {_cell(s.get('usd'))} |")
        if not r.steps:
            lines.append(f"| {r.app} | - | - | - | - | {'dry run' if not r.applied else 'no result'} | - |")
    lines.append("")
    for r in results:
        spent = f"{r.spent_usd:.6f} USD" if r.spent_usd is not None else "-"
        lines.append(f"- {r.app}: {'ok' if r.ok else 'NOT ok'}, spent {spent}"
                     + (f"; {'; '.join(r.notes)}" if r.notes else ""))
    total = summarise(results)["total_spent_usd"]
    lines.append(f"- total: {total:.6f} USD" if total is not None else "- total: -")
    return "\n".join(lines) + "\n"


def main(argv: Optional[list] = None, run: Run = subprocess.run) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=("plan", "cis", "tp", "crm", "all"))
    ap.add_argument("--apply", action="store_true", help="PAID: make the probe calls (default: dry run)")
    ap.add_argument("--calls", type=int, default=DEFAULT_CALLS, help=f"probes per hop, 1..{MAX_CALLS}")
    ap.add_argument("--actor", default="", help="CIS: the audit actor of the connection switches (who-and-why)")
    ap.add_argument("--stop-usd", type=float, help="budget of a one-app run (tp / crm)")
    ap.add_argument("--stop-usd-tp", type=float, help="budget of the TripPlanner side of `all`")
    ap.add_argument("--stop-usd-crm", type=float, help="budget of the CRM side of `all`")
    ap.add_argument("--function", help="the TripPlanner assembly Lambda (default: looked up)")
    ap.add_argument("--crm-script", type=Path, default=CRM_SCRIPT)
    ap.add_argument("--agency", help="synthetic Dev agency seed key of the CRM run (the script's default otherwise)")
    ap.add_argument("--crm-break-glass", action="store_true",
                    help="the CRM exec window is open (crm-exec-break-glass runbook): run the CRM side in local mode")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    if a.command == "plan":
        print(plan_text())
        return 0
    if a.command in ("crm", "all") and not a.crm_break_glass:
        raise SystemExit(CRM_WINDOW_REFUSAL)  # up front: no CIS switch and no TripPlanner call before the refusal
    if not 1 <= a.calls <= MAX_CALLS:
        ap.error(f"--calls must be 1..{MAX_CALLS}")
    now = datetime.now(timezone.utc)
    out = a.out or ROOT / ".tmp-session" / "aa1280-drill" / now.strftime("%Y-%m-%d")
    out.mkdir(parents=True, exist_ok=True)
    results = []
    if a.command in ("cis", "all"):
        results.append(run_cis(run, apply=a.apply, calls=a.calls, actor=a.actor, out=out))
    if a.command in ("tp", "all"):
        stop = a.stop_usd if a.command == "tp" else a.stop_usd_tp
        results.append(run_tp(run, apply=a.apply, calls=a.calls, stop_usd=stop, function=a.function, out=out))
    if a.command in ("crm", "all"):
        stop = a.stop_usd if a.command == "crm" else a.stop_usd_crm
        results.append(run_crm(run, apply=a.apply, calls=a.calls, stop_usd=stop, script=a.crm_script,
                               agency=a.agency, out=out, break_glass=a.crm_break_glass))
    summary = summarise(results)
    (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    (out / "report.md").write_text(report_md(results, now.strftime("%Y-%m-%d %H:%M UTC")), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    print(f"outputs: {out}")
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
