"""Tests for ci_watch.py (AA-1420): background CI / deploy watch. Offline: every gh call is scripted (FakeRunner) and
the clock is fake. Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import unittest

import ci_watch as cw
from ship_common import Result, ShipError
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
