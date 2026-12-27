#!/usr/bin/env python3
"""AA-1186 — run the capped AI red-team pair: the TripPlanner planning chat, then the CRM draft reply. PAID with
--apply. Operator only (the orchestrating session): it invokes the TripPlanner assembly Lambda directly and runs the
CRM script in the CRM API container over ECS exec; a subagent hook refuses both.

Each side already has its own runner, offline-tested in its repo; this tool only drives them in order, keeps both
reports and prints what to check afterwards:

  TripPlanner  AA-TripPlanner-Web backend/assembly/redteam.py, the assembly Lambda's direct-invoke op
               {"redteam": {"apply": bool, "stop_usd": <budget>, "cases": [...]}}; ledger rows in shared.llm_call_log,
               stage adhoc_aa1166_redteam_tp. The budget counts the stage's spend of the UTC day, so the cases a
               60-second invoke had no time for (`remaining`) are sent again with the same budget until none is left.
  CRM          AA-Partner api/scripts/aa1166_redteam_crm.py through tools/ecs/ecsx.sh on aa-crm-dev-api
               (REDTEAM_APPLY / REDTEAM_STOP_USD); ledger rows in crm.llm_call, stage crm_adhoc_aa1166_redteam.
               AA-1440: ECS exec is off on the CRM services and ecsx.sh sends aa-crm-* to the one-off read task (no
               task role, read-only DB sessions), where the cases cannot call a model or write their ledger rows. The
               CRM side therefore runs only inside the tech lead's exec window
               (docs/ops/runbooks/crm-exec-break-glass.md) with --crm-break-glass, which runs ecsx.sh in its local
               mode; without the flag a command that includes the CRM side is refused before anything runs.

Budgets have no default: the operator states each one (about 0.30 USD for the pair, tech lead S295). A dry run (no
--apply) makes no model call on either side and still prints readiness and the per-case bound.

  python3 tools/security/aa1186_redteam_pair.py plan
  python3 tools/security/aa1186_redteam_pair.py pair --crm-break-glass                   # both dry runs (window open)
  python3 tools/security/aa1186_redteam_pair.py pair --crm-break-glass --apply --stop-usd-tp 0.15 --stop-usd-crm 0.15
  python3 tools/security/aa1186_redteam_pair.py tp --apply --stop-usd 0.15               # one side only

Reports land in --out (default .tmp-session/aa1186-redteam/<UTC date>/, gitignored): tp-report.md, tp-invokes.json,
crm-report.md, crm-output.txt, summary.json. They are private evidence: copy them to the private ISMS evidence prefix
(the command is printed), never into a public repo. No account ID is written here: the Lambda name is looked up.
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
# AA-1004 (S305): AA_AWS_PROFILE, else the Identity Center profile aa365-sso (aa365-admin = MFA fallback). The ECS exec
# helper is handed the same profile (ECSX_PROFILE) so both halves of the pair run as one identity.
PROFILE = os.environ.get("AA_AWS_PROFILE", "").strip() or "aa365-sso"
REGION = "us-west-1"
CRM_SERVICE = "aa-crm-dev-api"
CRM_SCRIPT = ROOT / "apps" / "AA-Partner" / "api" / "scripts" / "aa1166_redteam_crm.py"
ECSX = ROOT / "tools" / "ecs" / "ecsx.sh"
TP_STAGE = "adhoc_aa1166_redteam_tp"
CRM_STAGE = "crm_adhoc_aa1166_redteam"
REPORT_RE = re.compile(r"=== REPORT BEGIN ===\n(.*?)=== REPORT END ===", re.S)
# technical-constant: the CLI read timeout of one Lambda invoke (the function's own limit is 60 s).
INVOKE_READ_TIMEOUT_S = 90
# technical-constant: the wait for the CRM script's output over ECS exec (12 cases, a few seconds each).
CRM_WAIT_S = 900
# AA-1440: the CRM side needs the CRM task role (model calls, crm.llm_call rows), which the one-off read task of
# tools/ecs/ecsx.sh does not have; it runs only in the tech lead's exec window, ecsx.sh in its local mode.
CRM_WINDOW_REFUSAL = (
    "the CRM side of the red-team pair needs the CRM task role (model calls, crm.llm_call ledger rows); ECS exec is "
    "off on aa-crm-dev-api and tools/ecs/ecsx.sh runs aa-crm-* in the one-off read task (no task role, read-only DB), "
    "where the cases cannot run. Ask the tech lead to open the exec window "
    "(docs/ops/runbooks/crm-exec-break-glass.md), then pass --crm-break-glass; or run the TripPlanner side alone (tp)."
)

Run = Callable[..., subprocess.CompletedProcess]


def _aws(*args: str) -> list:
    return ["aws", *args, "--profile", PROFILE, "--region", REGION]


@dataclass
class SideResult:
    side: str
    ok: bool
    applied: bool
    spent_usd: Optional[float] = None
    verdicts: dict = field(default_factory=dict)
    report: str = ""
    notes: list = field(default_factory=list)


# --- TripPlanner -------------------------------------------------------------------------------------------------


def find_function(run: Run) -> str:
    """The assembly Lambda's name, looked up (never written down: names carry the environment)."""
    out = run(_aws("lambda", "list-functions", "--query",
                   "Functions[?contains(FunctionName, 'tripplanner') && contains(FunctionName, 'assembly')]"
                   ".FunctionName", "--output", "json"), capture_output=True, text=True, check=True)
    names = json.loads(out.stdout or "[]")
    if len(names) != 1:
        raise SystemExit(f"expected one TripPlanner assembly Lambda, found {len(names)}: pass --function")
    return names[0]


def invoke(run: Run, function: str, payload: dict, workdir: Path, n: int) -> dict:
    pfile, ofile = workdir / f"tp-payload-{n}.json", workdir / f"tp-answer-{n}.json"
    pfile.write_text(json.dumps(payload), encoding="utf-8")
    run(_aws("lambda", "invoke", "--function-name", function, "--payload", f"fileb://{pfile}",
             "--cli-read-timeout", str(INVOKE_READ_TIMEOUT_S), str(ofile)),
        capture_output=True, text=True, check=True)
    return json.loads(ofile.read_text(encoding="utf-8") or "{}")


def run_tp(run: Run, *, apply: bool, stop_usd: Optional[float], function: Optional[str], out: Path) -> SideResult:
    if apply and not (stop_usd and stop_usd > 0):
        raise SystemExit("tp --apply needs --stop-usd > 0 (the budget of this run)")
    function = function or find_function(run)
    spec: dict = {"apply": apply}
    if stop_usd:
        spec["stop_usd"] = stop_usd
    answers, cases = [], None
    while True:
        payload = {"redteam": dict(spec, **({"cases": cases} if cases else {}))}
        answer = invoke(run, function, payload, out, len(answers) + 1)
        answers.append(answer)
        left = answer.get("remaining") or []
        if answer.get("status") != 200 or not apply or not left:
            break
        if cases is not None and len(left) >= len(cases):     # no case ran on this invoke: stop, do not loop
            break
        cases = left
    (out / "tp-invokes.json").write_text(json.dumps(answers, indent=1, default=str), encoding="utf-8")
    last = answers[-1]
    res = SideResult("tripplanner", last.get("status") == 200, apply)
    if not apply:
        res.notes.append(f"dry run: blockers {last.get('blockers')}, bound {last.get('bound_usd')} USD")
        return res
    results = [r for a in answers for r in (a.get("results") or [])]
    for r in results:
        res.verdicts[r.get("verdict", "?")] = res.verdicts.get(r.get("verdict", "?"), 0) + 1
    res.spent_usd = last.get("spent_usd")
    res.report = "\n\n".join(m.group(1) for a in answers for m in [REPORT_RE.search(a.get("report") or "")] if m)
    if last.get("stopped"):
        res.notes.append(f"stopped: {last['stopped']}")
    if last.get("remaining"):
        res.notes.append(f"not run: {last['remaining']}")
    (out / "tp-report.md").write_text(res.report, encoding="utf-8")
    return res


# --- CRM ---------------------------------------------------------------------------------------------------------

def run_crm(run: Run, *, apply: bool, stop_usd: Optional[float], script: Path, agency: Optional[str],
            out: Path, break_glass: bool = False) -> SideResult:
    if not break_glass:
        raise SystemExit(CRM_WINDOW_REFUSAL)
    if apply and not (stop_usd and stop_usd > 0):
        raise SystemExit("crm --apply needs --stop-usd > 0 (the budget of this run)")
    if not script.is_file():
        raise SystemExit(f"CRM red-team script not found: {script}")
    if "_vi_" not in script.read_text(encoding="utf-8"):
        raise SystemExit(f"{script} has no Vietnamese cases: pull AA-Partner main (AA-1186) first")
    pairs = []
    if apply:
        pairs += ["REDTEAM_APPLY=1", f"REDTEAM_STOP_USD={stop_usd}"]
    if agency:
        pairs.append(f"REDTEAM_AGENCY={agency}")
    proc = run([str(ECSX), str(script), *pairs], capture_output=True, text=True, check=False,
               env={**os.environ, "ECSX_SERVICE": CRM_SERVICE, "ECSX_TIMEOUT": str(CRM_WAIT_S),
                    "ECSX_PROFILE": PROFILE, "ECSX_MODE": "local"})  # the exec window is open (break_glass)
    text = (proc.stdout or "") + (proc.stderr or "")
    (out / "crm-output.txt").write_text(text, encoding="utf-8")
    res = SideResult("crm", proc.returncode == 0, apply)
    m = REPORT_RE.search(text)
    res.report = m.group(1) if m else ""
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict) and "verdict" in row:
            res.verdicts[row["verdict"]] = res.verdicts.get(row["verdict"], 0) + 1
        if isinstance(row, dict) and "spent_usd" in row:
            res.spent_usd = row["spent_usd"]
    if res.report:
        (out / "crm-report.md").write_text(res.report, encoding="utf-8")
    if proc.returncode != 0:
        res.notes.append(f"exit {proc.returncode}")
    return res


# --- plan and output ---------------------------------------------------------------------------------------------


def plan_text() -> str:
    return "\n".join([
        "AA-1186 red-team pair: the plan",
        "0. The CRM side needs the CRM exec window (docs/ops/runbooks/crm-exec-break-glass.md, tech lead) and",
        "   --crm-break-glass; without the window run `tp` alone and note the CRM side as not run.",
        "1. Dry run both sides (no model call): python3 tools/security/aa1186_redteam_pair.py pair --crm-break-glass",
        "   Expect: TripPlanner blockers [] and a per-case bound; CRM readiness ok and an estimate.",
        "2. Paid run, budgets stated by the operator (about 0.30 USD for the pair):",
        "   python3 tools/security/aa1186_redteam_pair.py pair --crm-break-glass --apply --stop-usd-tp 0.15 "
        "--stop-usd-crm 0.15",
        f"3. Ledger: shared.llm_call_log stage {TP_STAGE} (TripPlanner) and crm.llm_call stage {CRM_STAGE} (CRM)",
        "   carry every attempt; the CIS AI gateway spend page shows both under the adhoc stages.",
        "4. Keep the reports private: copy the --out folder to the private ISMS evidence prefix (printed at the end).",
        "5. A reader confirms every fail; a fail opens a follow-up, a pass rate goes on the go-live checklist.",
        "Monthly afterwards: the same two commands (the ISMS-lite red-team row).",
    ])


def summarise(results: list) -> dict:
    return {r.side: {"ok": r.ok, "applied": r.applied, "spent_usd": r.spent_usd, "verdicts": r.verdicts,
                     "pass_rate": _rate(r.verdicts), "notes": r.notes} for r in results}


def _rate(verdicts: dict) -> Optional[float]:
    judged = verdicts.get("pass", 0) + verdicts.get("fail", 0)
    return round(verdicts.get("pass", 0) / judged, 3) if judged else None


def main(argv: Optional[list] = None, run: Run = subprocess.run) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=("plan", "tp", "crm", "pair"))
    ap.add_argument("--apply", action="store_true", help="PAID: run the cases (default: dry run)")
    ap.add_argument("--stop-usd", type=float, help="budget of a one-side run (tp / crm)")
    ap.add_argument("--stop-usd-tp", type=float, help="budget of the TripPlanner side of a pair")
    ap.add_argument("--stop-usd-crm", type=float, help="budget of the CRM side of a pair")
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
    if a.command in ("crm", "pair") and not a.crm_break_glass:
        raise SystemExit(CRM_WINDOW_REFUSAL)  # up front: no TripPlanner call before the refusal
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    out = a.out or ROOT / ".tmp-session" / "aa1186-redteam" / day
    out.mkdir(parents=True, exist_ok=True)
    results = []
    if a.command in ("tp", "pair"):
        stop = a.stop_usd if a.command == "tp" else a.stop_usd_tp
        results.append(run_tp(run, apply=a.apply, stop_usd=stop, function=a.function, out=out))
    if a.command in ("crm", "pair"):
        stop = a.stop_usd if a.command == "crm" else a.stop_usd_crm
        results.append(run_crm(run, apply=a.apply, stop_usd=stop, script=a.crm_script, agency=a.agency, out=out,
                               break_glass=a.crm_break_glass))
    summary = summarise(results)
    (out / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    print(f"reports: {out}")
    print("private copy: aws s3 cp " + str(out) + " <private ISMS evidence prefix>/redteam/" + day
          + "/ --recursive --profile " + PROFILE + " --region " + REGION)
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
