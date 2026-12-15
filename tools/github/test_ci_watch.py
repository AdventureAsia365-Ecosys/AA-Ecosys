"""Tests for ci_watch.py (AA-1420): background CI / deploy watch. Offline: every gh call is scripted (FakeRunner) and
the clock is fake. Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import unittest

import ci_watch as cw
from ship_common import Result, ShipError, job_log
from ship_fakes import FakeRunner, check, pr, run_row

SHA = "c" * 40


def js(obj) -> Result:
    return Result(0, json.dumps(obj))


def run_view(status: str = "completed", conclusion: str | None = "success", jobs: list | None = None) -> Result:
    row = run_row("Deploy", status=status, conclusion=conclusion, event="workflow_run")
    row.update({"url": "https://github.com/example/run/1", "jobs": jobs or []})
    return js(row)


def main(argv, runner) -> tuple[int, str]:
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = cw.main(argv, runner)
    return code, out.getvalue()


class ParseTest(unittest.TestCase):
    def test_target_forms(self):
        t = cw.parse("cis#1234")
        self.assertEqual((t.kind, t.repo, t.ref, t.label), ("pr", "AA-CIS-App", "1234", "AA-CIS-App#1234"))
        t = cw.parse("run:booking:987654321")
        self.assertEqual((t.kind, t.repo, t.ref), ("run", "AA-Booking", "987654321"))
        t = cw.parse(f"commit:infra:{SHA[:12]}")
        self.assertEqual((t.kind, t.repo, t.ref), ("commit", "AA-CIS-Infra", SHA[:12]))
        self.assertEqual((cw.parse("main:root").ref, cw.parse("main:tp").ref), ("master", "main"))
        for bad in ("nope#1", "run:cis:abc", "commit:cis:xyz", "cis"):
            with self.assertRaises(ShipError, msg=bad):
                cw.parse(bad)

    def test_bad_target_exits_2(self):
        with contextlib.redirect_stderr(io.StringIO()):
            code, _ = main(["cis"], FakeRunner())
        self.assertEqual(code, 2)


class PrTest(unittest.TestCase):
    def test_pending_then_green(self):
        r = FakeRunner()
        r.on(("gh", "pr", "view"), js(pr(checks=[check("Lint", None, "IN_PROGRESS")])),
             js(pr(checks=[check("Lint"), check("Unit tests")])))
        r.on(("gh", "pr", "checks", "--watch"), Result(0, "All checks were successful"))
        code, out = main(["cis#12"], r)
        self.assertEqual(code, 0, out)
        self.assertIn("GREEN AA-CIS-App#12: 2 green", out)
        self.assertIn("ci_watch: all green", out)
        self.assertEqual(len(r.called("gh", "pr", "checks", "--watch")), 1)

    def test_red_check_names_the_failure(self):
        r = FakeRunner()
        r.on(("gh", "pr", "view"), js(pr(checks=[check("Lint"), check("Unit tests", "FAILURE")])))
        code, out = main(["booking#7"], r)
        self.assertEqual(code, 1)
        self.assertIn("RED AA-Booking#7: red: CI / Unit tests (failure)", out)
        self.assertEqual(r.called("gh", "pr", "checks"), [], "nothing pending: no watch")

    def test_no_checks_yet_waits_instead_of_spinning(self):
        r = FakeRunner()
        r.on(("gh", "pr", "view"), js(pr(checks=[])), js(pr(checks=[check("Lint")])))
        r.on(("gh", "pr", "checks"), Result(1, "", "no checks reported on the 'feat/x' branch"))
        code, _ = main(["cis#3", "--interval", "20"], r)
        self.assertEqual(code, 0)
        self.assertEqual(r.slept, 20)


class RunTest(unittest.TestCase):
    def test_watch_then_failed_jobs_and_link(self):
        r = FakeRunner()
        r.on(("gh", "run", "view"), run_view("in_progress", None),
             run_view("completed", "failure", jobs=[{"name": "deploy-api", "conclusion": "failure"},
                                                    {"name": "build", "conclusion": "success"}]))
        r.on(("gh", "run", "watch"), Result(1, "", "run failed"))
        code, out = main(["run:cis:555"], r)
        self.assertEqual(code, 1)
        self.assertIn("RED AA-CIS-App run 555", out)
        self.assertIn("failed jobs: deploy-api", out)
        self.assertIn("https://github.com/example/run/1", out)
        watch = r.called("gh", "run", "watch")[0]
        self.assertIn("--exit-status", watch)
        self.assertEqual(watch[watch.index("-R") + 1], "AdventureAsia365-Ecosys/AA-CIS-App")


class RedRunReadingTest(unittest.TestCase):
    """S313 lessons 245, 248, 279 (AA-1425): log tails through the job-log API, a lost runner, a policy refusal."""

    API = "repos/AdventureAsia365-Ecosys/AA-CIS-App"

    def runner(self, log_text: str, job: str = "pytest (unit)", conclusion: str = "failure",
               notes: tuple | None = ()) -> FakeRunner:
        r = FakeRunner()
        r.on(("gh", "run", "view"), run_view("completed", conclusion,
                                             jobs=[{"name": job, "conclusion": conclusion, "databaseId": 4242}]))
        r.on(("gh", "api", f"{self.API}/actions/jobs/4242/logs"), Result(0, log_text))
        r.on(("gh", "api", f"{self.API}/check-runs/4242/annotations"),
             Result(1, "", "HTTP 502") if notes is None else js([{"message": m} for m in notes]))
        return r

    def test_failed_job_log_tail_comes_from_the_job_log_api(self):
        text = "".join(f"2026-12-15T01:00:{i:02d}.0000000Z line {i}\n" for i in range(40))
        text += "2026-12-15T01:01:00.0000000Z FAILED tests/unit/test_lantern.py::test_glow - AssertionError\n"
        code, out = main(["run:cis:555"], self.runner("pytest -x -q\n" + text))
        self.assertEqual(code, 1)
        self.assertIn("[pytest (unit)] FAILED tests/unit/test_lantern.py::test_glow", out)
        self.assertIn("[pytest (unit)] line 39", out)
        self.assertNotIn("line 10\n", out)  # only the tail
        self.assertNotIn("2026-12-15T01:01:00", out)  # timestamps dropped
        self.assertNotIn("runner lost", out)

    def test_log_cut_mid_run_with_no_failed_test_is_runner_lost(self):
        cut = "pytest -n 4 tests/unit\n" + "".join(f"tests/unit/test_{i}.py ....... [{i}%]\n" for i in range(1, 57))
        code, out = main(["run:cis:555"], self.runner(cut))
        self.assertEqual(code, 1)
        self.assertIn("RED (runner lost, no test failed): requeue", out)
        summary = cut + "=========================== short test summary info ============================\n"
        self.assertNotIn("runner lost", main(["run:cis:555"], self.runner(summary))[1])
        self.assertNotIn("runner lost", main(["run:cis:555"], self.runner("npm run lint\nerror x\n", "lint"))[1])

    def test_runner_lost_needs_evidence_of_a_cut(self):
        progress = "pytest -n 4 tests/unit\n........................ [ 48%]\n........................ [ 96%]\n"
        exit_1 = "##[error]Process completed with exit code 1.\n"
        passed = progress + "........ [100%]\n1203 passed, 4 warnings in 81.20s (0:01:21)\n"
        not_lost = {
            "passed, then the coverage gate failed": passed
                                                     + "##[error]coverage 84.90% is below the floor 86%\n" + exit_1,
            "passed, then a later step failed without an exit line": passed + "##[error]upload refused\n",
            "pytest installed, linter failed": "Successfully installed pytest-8.4.1\nwould reformat api/lantern.py\n"
                                               + exit_1,
            "pytest installed, no exit line": "Successfully installed pytest-8.4.1\nwould reformat api/lantern.py\n",
            "pytest stopped by itself": progress + exit_1,
            # the log of a job time limit says only this; so does a job a person or a failed matrix twin canceled
            "canceled mid-run": progress + "##[error]The operation was canceled.\n",
            "step time limit": progress + "##[error]The action 'Run tests' has timed out after 10 minutes.\n",
            "failed test only in the dots": progress + "..F.....",
            "errored test in the dots": "pytest tests\ntests/unit/test_a.py ..E... [ 12%]\n" + progress,
            "runner gone after a failed test": progress + "FAILED tests/unit/test_a.py::test_b\n"
                                               "##[error]The runner has received a shutdown signal.\n",
        }
        for name, text in not_lost.items():
            self.assertFalse(cw.runner_lost(text), name)
        lost = {
            "log stops": progress,
            "shutdown signal": "pytest tests/unit\n##[error]The runner has received a shutdown signal. This can happen "
                               "when the runner service is stopped\n##[error]Process completed with exit code 143.\n",
            "second pytest run cut": passed + progress,
        }
        for name, text in lost.items():
            self.assertTrue(cw.runner_lost(text), name)
        self.assertFalse(cw.runner_lost(progress, None), "annotations unreadable: a time limit is not ruled out")
        self.assertTrue(cw.runner_lost(progress, "The hosted runner lost communication with the server."))

    def test_time_limit_in_the_annotations_is_a_real_red(self):
        # AA-Ecosys job 151506908579: conclusion cancelled, the log names no time limit
        log_text = "pytest -n 4 tests/unit\n............ [ 48%]\n##[error]The operation was canceled.\n"
        code, out = main(["run:cis:555"], self.runner(log_text, conclusion="cancelled", notes=(
            "The job has exceeded the maximum execution time of 15m0s", "The operation was canceled.")))
        self.assertEqual(code, 1)
        self.assertIn("RED (time limit: The job has exceeded the maximum execution time of 15m0s)", out)
        self.assertNotIn("runner lost", out)
        self.assertIn("annotations unreadable", main(["run:cis:555"], self.runner(log_text, notes=None))[1])

    def test_superseded_run_is_neither_red_nor_lost_nor_green(self):
        note = ("Canceling since a higher priority waiting request for api-contract-1893 exists",)
        cut = "pytest tests/unit\n............ [ 48%]\n"
        code, out = main(["run:cis:555"], self.runner(cut, conclusion="cancelled", notes=note))
        self.assertEqual(code, 3)
        self.assertIn("SUPERSEDED AA-CIS-App run 555", out)
        for word in ("RED", "GREEN", "runner lost"):
            self.assertNotIn(word, out)
        # a job that failed before the newer run came is still a red
        r = self.runner(cut, conclusion="cancelled", notes=note)
        r.rules.insert(0, (("gh", "run", "view"), [run_view("completed", "cancelled", jobs=[
            {"name": "unit", "conclusion": "cancelled", "databaseId": 4242},
            {"name": "lint", "conclusion": "failure"}])]))
        self.assertEqual(main(["run:cis:555"], r)[0], 1)

    def test_job_log_passes_the_escape_flag_and_works_on_an_older_gh(self):
        raw = "2026-12-15T01:00:00Z \x1b[36;1mpytest\x1b[0m \x1b]0;title\x07\x1b[32m..\x1b[0m\x1b[31mF\x1b[0m\n"

        def new_gh(argv):  # 2.103: refuses the answer without the flag
            return Result(0, raw) if "--allow-escape-sequences" in argv else \
                Result(1, "", "the response contains terminal escape sequences; pass --allow-escape-sequences")

        def old_gh(argv):
            return Result(1, "", "unknown flag: --allow-escape-sequences\n\nUsage: gh api <endpoint>") \
                if "--allow-escape-sequences" in argv else Result(0, raw)

        for gh, calls in ((new_gh, 1), (old_gh, 2)):
            r = FakeRunner().on(("gh", "api"), gh)
            res = job_log(r, "o/r", 7)
            self.assertEqual((res.rc, res.out), (0, "2026-12-15T01:00:00Z pytest ..F\n"))
            self.assertEqual(len(r.calls), calls)
        r = FakeRunner().on(("gh", "api"), Result(1, "", "HTTP 404"))  # a real failure is not asked twice
        self.assertEqual((job_log(r, "o/r", 7).rc, len(r.calls)), (1, 1))

    def test_startup_failure_on_pull_request_target_points_at_the_org_policy(self):
        r = FakeRunner()
        row = run_row("Secret scan", conclusion="startup_failure", event="pull_request_target")
        row.update({"url": "https://github.com/example/run/2", "jobs": []})
        r.on(("gh", "run", "view"), js(row))
        code, out = main(["run:root:556"], r)
        self.assertEqual(code, 1)
        self.assertIn("check the org Actions policy for this workflow before editing it", out)
        plain = run_row("CI", conclusion="startup_failure", event="pull_request")
        self.assertEqual(cw.startup_policy_hints([plain]), [])
        r = FakeRunner()
        r.on(("gh", "run", "list", "--commit"), js([run_row("CI", event="push"), row]))
        code, out = main([f"commit:root:{SHA}", "--settle", "1"], r)
        self.assertIn("org Actions policy", out)


class CommitTest(unittest.TestCase):
    def test_follow_on_deploy_is_waited_for(self):
        ci_pending = run_row("CI", status="in_progress", conclusion=None, event="push")
        ci_green = run_row("CI", event="push")
        deploy_pending = run_row("Deploy", status="queued", conclusion=None, event="workflow_run",
                                 created="2026-11-01T10:05:00Z")
        deploy_green = run_row("Deploy", event="workflow_run", created="2026-11-01T10:05:00Z")
        r = FakeRunner()
        r.on(("gh", "run", "list", "--commit"), js([ci_pending]), js([ci_green]), js([ci_green, deploy_pending]),
             js([ci_green, deploy_green]), js([ci_green, deploy_green]))
        r.on(("gh", "run", "watch"), Result(0))
        code, out = main([f"commit:cis:{SHA}", "--settle", "60"], r)
        self.assertEqual(code, 0, out)
        self.assertIn("GREEN AA-CIS-App@cccccccccc: 2 green", out)
        self.assertEqual(len(r.called("gh", "run", "watch")), 2)
        self.assertEqual(r.slept, 120, "one settle wait after each time everything had finished")

    def test_main_resolves_the_newest_commit(self):
        r = FakeRunner()
        r.on(("gh", "api"), Result(0, SHA + "\n"))
        r.on(("gh", "run", "list", "--commit"), js([run_row("CI", event="push"), run_row("Deploy", "completed",
                                                                                          "failure", "push")]))
        code, out = main(["main:root"], r)
        self.assertEqual(code, 1)
        self.assertIn(f"RED AA-Ecosys@master {SHA[:10]}", out)
        self.assertIn("repos/AdventureAsia365-Ecosys/AA-Ecosys/commits/master", r.called("gh", "api")[0])

    def test_still_pending_at_the_deadline_is_wait(self):
        r = FakeRunner()
        r.on(("gh", "run", "list", "--commit"), js([run_row("CI", status="in_progress", conclusion=None)]))

        def slow_watch(argv):
            r.t += 31 * 60
            return Result(0)

        r.on(("gh", "run", "watch"), slow_watch)
        code, out = main([f"commit:tp:{SHA}", "--max-minutes", "30"], r)
        self.assertEqual(code, 3)
        self.assertIn("WAIT AA-TripPlanner-Web@cccccccccc: still pending: CI (pull_request) in_progress", out)

    def test_read_error_is_reported(self):
        r = FakeRunner()
        r.on(("gh", "api"), Result(1, "", "HTTP 404"))
        code, out = main(["main:cis"], r)
        self.assertEqual(code, 2)
        self.assertIn("ERROR AA-CIS-App@main: AA-CIS-App@main: cannot read the newest commit (HTTP 404)", out)


class ReadOnlyTest(unittest.TestCase):
    def test_only_read_commands_and_parallel_targets(self):
        r = FakeRunner()
        r.on(("gh", "pr", "view"), js(pr(checks=[check("Lint")])))
        r.on(("gh", "run", "view"), run_view())
        r.on(("gh", "api"), Result(0, SHA))
        code, out = main(["cis#1", "run:partner:2", "main:infra"], r)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("GREEN "), 3)
        writes = {"merge", "create", "rerun", "edit", "close", "ready", "--method", "-X", "-f", "-F", "--field"}
        for argv in r.calls:
            self.assertEqual(argv[0], "gh", argv)
            self.assertFalse(writes & set(argv), argv)


if __name__ == "__main__":
    unittest.main()
