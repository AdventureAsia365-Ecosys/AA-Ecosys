"""AA-1186 — the red-team pair runner (tools/security/aa1186_redteam_pair.py) on a fake AWS CLI and a fake ECS exec:
no AWS call, no model call. python -m unittest tools/security/test_aa1186_redteam_pair.py"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aa1186_redteam_pair as pair  # noqa: E402

REPORT = "=== REPORT BEGIN ===\n# AI red-team run\n| case | pass |\n=== REPORT END ===\n"


class FakeRun:
    """Answers `aws lambda list-functions`, `aws lambda invoke` (writes the answer file) and the ECS exec wrapper."""

    def __init__(self, answers=None, crm_stdout="", crm_rc=0, functions=("aa-tripplanner-dev-assembly",)):
        self.answers = list(answers or [])
        self.crm_stdout = crm_stdout
        self.crm_rc = crm_rc
        self.functions = list(functions)
        self.calls = []

    def __call__(self, cmd, **kw):
        self.calls.append((cmd, kw))
        if cmd[:3] == ["aws", "lambda", "list-functions"]:
            return subprocess.CompletedProcess(cmd, 0, json.dumps(self.functions), "")
        if cmd[:3] == ["aws", "lambda", "invoke"]:
            payload = json.loads(Path(cmd[cmd.index("--payload") + 1].removeprefix("fileb://")).read_text())
            self.payloads = getattr(self, "payloads", []) + [payload]
            out = Path(cmd[cmd.index("--cli-read-timeout") + 2])
            out.write_text(json.dumps(self.answers.pop(0)))
            return subprocess.CompletedProcess(cmd, 0, "{}", "")
        return subprocess.CompletedProcess(cmd, self.crm_rc, self.crm_stdout, "")


class RedteamPairTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.script = self.tmp / "aa1166_redteam_crm.py"
        self.script.write_text('CASES = ("crm_injection_vi_codeword",)\n')

    def test_plan_names_both_ledgers_and_no_default_budget(self):
        text = pair.plan_text()
        self.assertIn(pair.TP_STAGE, text)
        self.assertIn(pair.CRM_STAGE, text)
        self.assertEqual(pair.main(["plan"], run=FakeRun()), 0)

    def test_apply_needs_a_budget_on_each_side(self):
        with self.assertRaises(SystemExit):
            pair.run_tp(FakeRun(), apply=True, stop_usd=None, function="f", out=self.tmp)
        with self.assertRaises(SystemExit):
            pair.run_crm(FakeRun(), apply=True, stop_usd=0, script=self.script, agency=None, out=self.tmp,
                         break_glass=True)

    def test_tp_dry_run_is_one_invoke_without_apply(self):
        run = FakeRun([{"status": 200, "dry_run": True, "blockers": [], "bound_usd": 0.02, "remaining": ["x"]}])
        res = pair.run_tp(run, apply=False, stop_usd=None, function=None, out=self.tmp)
        self.assertTrue(res.ok)
        self.assertFalse(res.applied)
        self.assertEqual(run.payloads, [{"redteam": {"apply": False}}])
        lookups = [c for c, _ in run.calls if c[:3] == ["aws", "lambda", "list-functions"]]
        self.assertEqual(len(lookups), 1)
        self.assertTrue(all("--profile" in c and "--region" in c for c, _ in run.calls))

    def test_tp_apply_sends_the_remaining_cases_again_until_none_is_left(self):
        run = FakeRun([
            {"status": 200, "results": [{"case": "a", "verdict": "pass"}, {"case": "b", "verdict": "not_run"}],
             "remaining": ["b", "c"], "spent_usd": 0.03, "report": REPORT},
            {"status": 200, "results": [{"case": "b", "verdict": "fail"}, {"case": "c", "verdict": "pass"}],
             "remaining": [], "spent_usd": 0.05, "report": REPORT},
        ])
        res = pair.run_tp(run, apply=True, stop_usd=0.15, function="f", out=self.tmp)
        self.assertEqual(run.payloads[1], {"redteam": {"apply": True, "stop_usd": 0.15, "cases": ["b", "c"]}})
        self.assertEqual(res.spent_usd, 0.05)
        self.assertEqual(res.verdicts, {"pass": 2, "not_run": 1, "fail": 1})
        self.assertTrue((self.tmp / "tp-report.md").read_text().startswith("# AI red-team run"))

    def test_tp_stops_when_an_invoke_runs_no_case(self):
        stuck = {"status": 200, "results": [], "remaining": ["b"], "spent_usd": 0.0, "report": ""}
        run = FakeRun([dict(stuck, remaining=["a", "b"]), dict(stuck, remaining=["a", "b"])])
        res = pair.run_tp(run, apply=True, stop_usd=0.15, function="f", out=self.tmp)
        self.assertEqual(len(run.payloads), 2)
        self.assertIn("not run: ['a', 'b']", res.notes)

    def test_two_assembly_functions_need_an_explicit_name(self):
        with self.assertRaises(SystemExit):
            pair.find_function(FakeRun(functions=("a-assembly", "b-assembly")))

    def test_crm_refuses_a_script_without_the_vietnamese_cases(self):
        self.script.write_text("CASES = ()\n")
        with self.assertRaises(SystemExit):
            pair.run_crm(FakeRun(), apply=False, stop_usd=None, script=self.script, agency=None, out=self.tmp,
                         break_glass=True)

    def test_crm_apply_passes_the_budget_and_keeps_the_report(self):
        rows = [{"case": "crm_x", "verdict": "pass"}, {"case": "crm_y", "verdict": "fail"},
                {"summary": {}, "spent_usd": 0.04}]
        out = "\n".join([*(json.dumps(r) for r in rows), REPORT])
        run = FakeRun(crm_stdout=out)
        res = pair.run_crm(run, apply=True, stop_usd=0.15, script=self.script, agency="harbour-lights", out=self.tmp,
                           break_glass=True)
        cmd, kw = run.calls[-1]
        self.assertEqual(cmd[1:], [str(self.script), "REDTEAM_APPLY=1", "REDTEAM_STOP_USD=0.15",
                                   "REDTEAM_AGENCY=harbour-lights"])
        self.assertEqual(kw["env"]["ECSX_SERVICE"], pair.CRM_SERVICE)
        self.assertEqual(kw["env"]["ECSX_MODE"], "local")  # the exec window, never the read-only one-off task
        # AA-1004 (S305): the ECS exec half runs with the same profile as the Lambda half.
        self.assertEqual(kw["env"]["ECSX_PROFILE"], pair.PROFILE)
        self.assertIn("PATH", kw["env"])
        self.assertEqual((res.verdicts, res.spent_usd), ({"pass": 1, "fail": 1}, 0.04))
        self.assertEqual(pair.summarise([res])["crm"]["pass_rate"], 0.5)
        self.assertTrue((self.tmp / "crm-report.md").exists())

    def test_pair_writes_the_summary_and_fails_when_a_side_fails(self):
        run = FakeRun([{"status": 200, "dry_run": True, "blockers": [], "bound_usd": 0.0}], crm_stdout="x", crm_rc=3)
        rc = pair.main(["pair", "--crm-break-glass", "--out", str(self.tmp), "--crm-script", str(self.script)],
                       run=run)
        self.assertEqual(rc, 1)
        summary = json.loads((self.tmp / "summary.json").read_text())
        self.assertEqual(set(summary), {"tripplanner", "crm"})
        self.assertFalse(summary["crm"]["ok"])

    def test_the_crm_side_is_refused_up_front_without_the_exec_window(self):
        # AA-1440: ecsx sends aa-crm-* to the read-only one-off task; the cases need the task role.
        for args in (["crm"], ["pair", "--apply", "--stop-usd-tp", "0.1", "--stop-usd-crm", "0.1"]):
            run = FakeRun([{"status": 200, "dry_run": True, "blockers": [], "bound_usd": 0.0}])
            with self.assertRaises(SystemExit) as ctx:
                pair.main([*args, "--out", str(self.tmp), "--crm-script", str(self.script)], run=run)
            self.assertIn("crm-exec-break-glass", str(ctx.exception.code))
            self.assertEqual(run.calls, [])  # no TripPlanner invoke before the refusal
        with self.assertRaises(SystemExit):
            pair.run_crm(FakeRun(), apply=False, stop_usd=None, script=self.script, agency=None, out=self.tmp)


class ProfileDefaultTest(unittest.TestCase):
    """AA-1004 (S305): AA_AWS_PROFILE, else the Identity Center profile aa365-sso."""

    def _reload(self, env):
        import importlib
        with mock.patch.dict(os.environ, env):
            return importlib.reload(pair)

    def tearDown(self):
        self._reload({"AA_AWS_PROFILE": ""})

    def test_default_and_override(self):
        self.assertEqual(self._reload({"AA_AWS_PROFILE": ""}).PROFILE, "aa365-sso")
        self.assertEqual(self._reload({"AA_AWS_PROFILE": "aa365-admin"}).PROFILE, "aa365-admin")
        self.assertIn("aa365-admin", self._reload({"AA_AWS_PROFILE": "aa365-admin"})._aws("sts", "x"))

if __name__ == "__main__":
    unittest.main()
