"""AA-1280 — the three-app failover drill driver (tools/llm/aa1280_failover_drill.py) on a fake AWS CLI and a fake ECS
exec: no AWS call, no model call. Invented model and connection keys.

Run: python3 -m unittest discover -s tools/llm -p 'test_aa1280_*.py'
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aa1280_failover_drill as drill  # noqa: E402

CIS_OUT = "\n".join([
    "route order mode: model_first; connections: vendor-a (on, ok), lead-aws (on, ok)",
    "family anthropic: probe model claude-alpha",
    "  hops: claude-alpha@vendor-a > claude-alpha@lead-aws",
    "restored: yes (every connection is back to its state before the drill)",
    "summary (family, step, expected hop, verdict per call, cost):",
    "  anthropic step 0 claude-alpha@vendor-a: pass; 0.000050 USD",
    "  anthropic step 1 claude-alpha@lead-aws: pass; 0.000050 USD",
    "  openai step 1 gpt-zeta@spare-aws: expected_refusal; 0.000000 USD",
    "spent: 0.000100 USD (answered calls; refusals 0 USD)",
])
TP_ANSWER = {
    "status": 200, "app": "tripplanner", "model": "model-north", "hops": ["spare-aws", "lead-aws"],
    "results": [
        {"step": 0, "n": 1, "expected": "spare-aws", "answered": None, "verdict": "refused", "cost_usd": 0.0},
        {"step": 1, "n": 1, "expected": "lead-aws", "answered": "lead-aws", "verdict": "pass", "cost_usd": 0.0004},
    ],
    "ok": True, "stopped": None, "spent_usd": 0.0004,
}
CRM_OUT = "\n".join([
    json.dumps({"step": 0, "n": 1, "expected": "model-a@conn-north", "answered": "conn-north", "verdict": "pass",
                "cost_usd": 0.0003}),
    json.dumps({"step": 1, "n": 1, "expected": "model-b@own", "answered": "own", "verdict": "pass",
                "cost_usd": 0.0002}),
    json.dumps({"summary": {"ok": True, "stopped": None}, "spent_usd": 0.0005, "issue": "AA-1280"}),
    "=== REPORT BEGIN ===\n# drill\n=== REPORT END ===",
])


class FakeRun:
    """Answers `aws lambda list-functions`, `aws lambda invoke` (writes the answer file) and the ECS exec wrapper
    (the CIS or the CRM output by the script it is given)."""

    def __init__(self, tp_answer=None, cis=(CIS_OUT, 0), crm=(CRM_OUT, 0), functions=("aa-tripplanner-dev-assembly",)):
        self.tp_answer = tp_answer if tp_answer is not None else TP_ANSWER
        self.cis, self.crm, self.functions = cis, crm, list(functions)
        self.calls = []

    def __call__(self, cmd, **kw):
        self.calls.append((cmd, kw))
        if cmd[:3] == ["aws", "lambda", "list-functions"]:
            return subprocess.CompletedProcess(cmd, 0, json.dumps(self.functions), "")
        if cmd[:3] == ["aws", "lambda", "invoke"]:
            self.payload = json.loads(Path(cmd[cmd.index("--payload") + 1].removeprefix("fileb://")).read_text())
            Path(cmd[cmd.index("--cli-read-timeout") + 2]).write_text(json.dumps(self.tp_answer))
            return subprocess.CompletedProcess(cmd, 0, "{}", "")
        text, rc = self.cis if kw["env"]["ECSX_SERVICE"] == drill.CIS_SERVICE else self.crm
        return subprocess.CompletedProcess(cmd, rc, text, "")

    def exec_calls(self, service):
        return [c for c, kw in self.calls if kw.get("env", {}).get("ECSX_SERVICE") == service]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name)
        self.script = self.out / "crm_drill.py"
        self.script.write_text("# fake\n")

    def tearDown(self):
        self.tmp.cleanup()

    def main(self, *args, run=None):
        run = run or FakeRun()
        rc = drill.main([*args, "--out", str(self.out), "--crm-script", str(self.script)], run=run)
        return rc, run, json.loads((self.out / "summary.json").read_text())


class TestAll(Base):
    def test_the_paid_run_reports_three_apps_and_the_total(self):
        rc, run, summary = self.main("all", "--actor", "s306-test", "--crm-break-glass", "--apply", "--stop-usd-tp", "0.02",
                                     "--stop-usd-crm", "0.02")
        self.assertEqual(rc, 0)
        self.assertEqual({k for k in summary if k != "total_spent_usd"}, set(drill.APPS))
        self.assertAlmostEqual(summary["total_spent_usd"], 0.0001 + 0.0004 + 0.0005)
        self.assertEqual(summary["cis"]["verdicts"], {"pass": 2, "expected_refusal": 1})
        self.assertEqual(summary["tripplanner"]["verdicts"], {"refused": 1, "pass": 1})
        self.assertEqual(summary["crm"]["verdicts"], {"pass": 2})
        self.assertEqual(run.payload, {"failover_drill": {"apply": True, "calls": 1, "stop_usd": 0.02}})
        cis = run.exec_calls(drill.CIS_SERVICE)[0]
        self.assertIn("APPLY=1", cis)
        self.assertIn("DRILL_ACTOR=s306-test", cis)
        crm = run.exec_calls(drill.CRM_SERVICE)[0]
        self.assertIn("DRILL_APPLY=1", crm)
        crm_env = [kw["env"] for c, kw in run.calls if kw.get("env", {}).get("ECSX_SERVICE") == drill.CRM_SERVICE][0]
        self.assertEqual(crm_env["ECSX_MODE"], "local")  # the exec window, never the read-only one-off task
        cis_env = [kw["env"] for c, kw in run.calls if kw.get("env", {}).get("ECSX_SERVICE") == drill.CIS_SERVICE][0]
        self.assertNotIn("ECSX_MODE", cis_env)
        self.assertIn("DRILL_STOP_USD=0.02", crm)
        report = (self.out / "report.md").read_text()
        self.assertIn("| tripplanner | model-north | 1 | lead-aws | lead-aws | pass | 0.0004 |", report)
        self.assertIn("| crm | - | 0 | model-a@conn-north | conn-north | pass | 0.0003 |", report)
        self.assertTrue((self.out / "crm-report.md").is_file())

    def test_the_dry_run_calls_no_model_and_sets_no_apply_flag(self):
        tp_dry = {"status": 200, "dry_run": True, "hops": ["spare-aws", "lead-aws"], "bound_usd": 0.001,
                  "blockers": []}
        crm_dry = json.dumps({"dry_run": {"hops": ["a@x", "b@y"], "bound_usd": 0.002, "blockers": []}})
        rc, run, summary = self.main("all", "--actor", "s306-test", "--crm-break-glass", run=FakeRun(tp_answer=tp_dry, crm=(crm_dry, 0)))
        self.assertEqual(rc, 0)
        self.assertNotIn("APPLY=1", run.exec_calls(drill.CIS_SERVICE)[0])
        self.assertFalse(any("DRILL_APPLY=1" in c for c in run.exec_calls(drill.CRM_SERVICE)))
        self.assertEqual(run.payload["failover_drill"], {"apply": False, "calls": 1})
        self.assertFalse(any(v["applied"] for k, v in summary.items() if k in drill.APPS))
        self.assertIn("dry run", (self.out / "report.md").read_text())

    def test_a_failing_app_makes_the_run_fail(self):
        rc, _, summary = self.main("all", "--actor", "s306-test", "--crm-break-glass", "--apply", "--stop-usd-tp", "0.02",
                                   "--stop-usd-crm", "0.02", run=FakeRun(crm=(CRM_OUT, 1)))
        self.assertEqual(rc, 1)
        self.assertFalse(summary["crm"]["ok"])
        self.assertIn("exit 1", summary["crm"]["notes"])


class TestGuards(Base):
    def test_paid_sides_need_their_budget(self):
        for args in (["tp", "--apply"], ["crm", "--crm-break-glass", "--apply"],
                     ["all", "--actor", "x", "--crm-break-glass", "--apply", "--stop-usd-tp", "1"]):
            with self.assertRaises(SystemExit):
                self.main(*args)

    def test_cis_needs_an_actor(self):
        with self.assertRaises(SystemExit):
            self.main("cis")

    def test_calls_are_bounded(self):
        with self.assertRaises(SystemExit):
            self.main("tp", "--calls", str(drill.MAX_CALLS + 1))

    def test_the_lambda_must_be_found_once(self):
        with self.assertRaises(SystemExit):
            self.main("tp", run=FakeRun(functions=()))

    def test_a_missing_crm_script_is_refused(self):
        self.script.unlink()
        with self.assertRaises(SystemExit):
            self.main("crm", "--crm-break-glass")

    def test_the_crm_side_is_refused_up_front_without_the_exec_window(self):
        # AA-1440: ecsx sends aa-crm-* to the read-only one-off task; the drill needs the task role.
        for args in (["crm"], ["crm", "--apply", "--stop-usd", "0.02"],
                     ["all", "--actor", "x", "--apply", "--stop-usd-tp", "0.02", "--stop-usd-crm", "0.02"]):
            run = FakeRun()
            with self.assertRaises(SystemExit) as ctx:
                drill.main([*args, "--out", str(self.out), "--crm-script", str(self.script)], run=run)
            self.assertIn("crm-exec-break-glass", str(ctx.exception.code))
            self.assertEqual(run.calls, [])  # nothing ran on any side, the CIS switches included
        with self.assertRaises(SystemExit):
            drill.run_crm(FakeRun(), apply=False, calls=1, stop_usd=None, script=self.script, agency=None,
                          out=self.out)

    def test_cis_and_tp_alone_need_no_window(self):
        rc, run, summary = self.main("tp", "--apply", "--stop-usd", "0.02")
        self.assertEqual(rc, 0)
        self.assertEqual(set(summary) - {"total_spent_usd"}, {"tripplanner"})

    def test_plan_prints_and_calls_nothing(self):
        run = FakeRun()
        self.assertEqual(drill.main(["plan"], run=run), 0)
        self.assertEqual(run.calls, [])


class TestParsers(unittest.TestCase):
    def test_cis_notes_a_refusal_and_an_unrestored_connection(self):
        text = "REFUSED: no family can be drilled\nrestored: NO, still different: {'lead-aws': True}"
        res = drill.parse_cis(text, 3, True)
        self.assertFalse(res.ok)
        self.assertIn("REFUSED: no family can be drilled", res.notes)
        self.assertTrue(any(n.startswith("restored: NO") for n in res.notes))
        self.assertIn("exit 3 (a connection is still changed)", res.notes)

    def test_tp_not_ok_when_the_op_says_so(self):
        res = drill.parse_tp({**TP_ANSWER, "ok": False, "stopped": "budget"}, True)
        self.assertFalse(res.ok)
        self.assertIn("stopped: budget", res.notes)
        res = drill.parse_tp({"status": 409, "error": "not_ready", "blockers": ["one hop"]}, True)
        self.assertFalse(res.ok)
        self.assertTrue(any("blockers" in n for n in res.notes))

    def test_crm_notes_a_refusal_and_skips_other_lines(self):
        text = "not json\n[1, 2]\n" + json.dumps({"refused": ["the agency's AI switch is off"]})
        res = drill.parse_crm(text, 2, True)
        self.assertFalse(res.ok)
        self.assertEqual(res.steps, [])
        self.assertIn("refused: [\"the agency's AI switch is off\"]", res.notes)


if __name__ == "__main__":
    unittest.main()
