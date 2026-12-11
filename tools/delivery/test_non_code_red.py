"""Unit tests of tools/delivery/non_code_red.py and the collector's failed step (AA-1273), on invented runs and jobs of
an invented repo. No network.

    python3 -m unittest discover -s tools/delivery -p 'test_non_code_red.py'
"""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import delivery_metrics as dm  # noqa: E402
import non_code_red as ncr  # noqa: E402

REPO = "demo-app"
NOW = dm.ts("2026-12-11T12:00:00Z")
APP = {"id": "demo", "name": "Demo", "repo": REPO, "default_branch": "main", "deploy_workflows": ["deploy.yml"],
       "deploy_job": "^Deploy to Dev$", "verify_job": "^Post-deploy verify", "ci_workflows": ["ci.yml"]}


def config(**over) -> dict:
    cfg = copy.deepcopy(dm.load_config())
    cfg["apps"] = [APP]
    cfg.update(over)
    return cfg


class Runs:
    """Builds the store events the collector writes: run events and job events (every attempt) with jobs read."""

    def __init__(self):
        self.store = dm.Store()
        self.next = 100

    def run(self, sha: str, result: str, day: str, *, attempt: int = 1, workflow: str = "deploy.yml",
            branch: str = "main", trigger: str = "push", jobs: tuple = (), read: bool = True) -> int:
        self.next += 1
        rid = self.next
        gh = {"id": rid, "name": "Deploy Dev" if workflow == "deploy.yml" else workflow, "path":
              f".github/workflows/{workflow}", "html_url": f"https://example.test/runs/{rid}", "status": "completed",
              "conclusion": result, "head_branch": branch, "head_sha": sha, "event": trigger,
              "run_attempt": attempt, "created_at": f"{day}T10:00:00Z", "run_started_at": f"{day}T10:00:00Z",
              "updated_at": f"{day}T10:20:00Z"}
        ev = dm.run_event(REPO, gh)
        self.store.put(ev)
        for i, (name, res, att, steps) in enumerate(jobs):
            j = {"id": rid * 100 + i, "name": name, "conclusion": res, "run_attempt": att, "head_sha": sha,
                 "html_url": f"https://example.test/jobs/{rid}-{i}", "started_at": f"{day}T10:01:00Z",
                 "completed_at": f"{day}T10:10:00Z"}
            if steps is not None:
                j["steps"] = steps
            self.store.put(dm.job_event(REPO, ev, j))
        if read:
            self.store.put({"event": "aa.jobs.read", "id": f"{REPO}/jobsread/{rid}", "time": f"{day}T10:20:00Z",
                            "attributes": {"vcs.repository.name": REPO, "cicd.pipeline.run.id": rid,
                                           "aa.run_attempt": attempt}})
        return rid


def steps(*pairs) -> list[dict]:
    return [{"number": i + 1, "name": n, "conclusion": c} for i, (n, c) in enumerate(pairs)]


OK_STEPS = steps(("Set up job", "success"), ("Deploy", "success"))


class TestFailedStep(unittest.TestCase):
    def test_first_failed_step_on_a_red_job_only(self):
        self.assertEqual(dm.failed_step({"steps": steps(("Set up job", "success"), ("Configure AWS credentials",
                                                                                     "failure"), ("Deploy", "skipped"))}),
                         "Configure AWS credentials")
        self.assertEqual(dm.failed_step({"steps": steps(("A", "success"), ("B", "cancelled"))}), "B")
        self.assertEqual(dm.failed_step({"steps": OK_STEPS}), "")
        self.assertIsNone(dm.failed_step({}))

    def test_job_event_keeps_its_shape_when_green_or_without_steps(self):
        r = Runs()
        r.run("a" * 40, "failure", "2026-12-10", jobs=(("Deploy to Dev", "failure", 1, steps(("Deploy", "failure"))),
                                                      ("Lint", "success", 1, OK_STEPS),
                                                      ("Old", "failure", 1, None)))
        by_name = {e["attributes"]["cicd.pipeline.task.name"]: e["attributes"]
                   for e in r.store.of("cicd.pipeline.task.run", REPO)}
        self.assertEqual(by_name["Deploy to Dev"]["aa.failed_step"], "Deploy")
        self.assertNotIn("aa.failed_step", by_name["Lint"])
        self.assertNotIn("aa.failed_step", by_name["Old"])


class TestClassify(unittest.TestCase):
    def setUp(self):
        self.r = Runs()
        self.cfg = config()

    def block(self, **over):
        cfg = config(**over) if over else self.cfg
        return ncr.app_block(cfg, APP, self.r.store, NOW)

    def test_green_code_and_each_non_code_cause(self):
        sha = "b" * 40
        # 1. re-run green: attempt 1 red, attempt 2 green, same run
        self.r.run(sha, "success", "2026-12-09", attempt=2,
                   jobs=(("Deploy to Dev", "failure", 1, steps(("Smoke", "failure"))),
                         ("Deploy to Dev", "success", 2, OK_STEPS)))
        # 2. red, then a later run of the same workflow on the same commit is green
        self.r.run("c" * 40, "failure", "2026-12-09", jobs=(("UI smoke", "failure", 1, steps(("Run smoke", "failure"))),))
        self.r.run("c" * 40, "success", "2026-12-10", jobs=(("Deploy to Dev", "success", 1, OK_STEPS),))
        # 3. red in a known infra step; the verdict job repeats it and is ignored
        self.r.run("d" * 40, "failure", "2026-12-10",
                   jobs=(("Deploy to Dev", "failure", 1, steps(("Set up job", "success"),
                                                               ("Configure AWS credentials", "failure"))),
                         ("Deploy Dev result", "failure", 1, steps(("Every job succeeded", "failure")))))
        # 4. red with no failed step: the runner was lost
        self.r.run("e" * 40, "failure", "2026-12-10", jobs=(("Deploy to Dev", "failure", 1, OK_STEPS),))
        # 5. a code red: a test step failed and nothing turned it green
        self.r.run("f" * 40, "failure", "2026-12-10", jobs=(("Post-deploy verify", "failure", 1,
                                                             steps(("curl /health", "failure"))),))
        # 6. plain green
        self.r.run("1" * 40, "success", "2026-12-11", jobs=(("Deploy to Dev", "success", 1, OK_STEPS),))
        b = self.block()
        self.assertEqual(b["n"], 7)
        self.assertEqual((b["green"], b["red"], b["non_code"], b["code"]), (2, 5, 4, 1))
        self.assertEqual(b["by_cause"], {"rerun_green": 1, "later_green": 1, "infra_step": 2})
        self.assertEqual(b["value"], round(4 / 7, 4))
        self.assertEqual(b["target"], 0.05)
        self.assertFalse(b["met"])
        self.assertEqual(len(b["recent"]), 4)
        self.assertEqual(b["workflows"][0]["runs"], 7)

    def test_a_lone_verdict_job_is_still_judged(self):
        self.r.run("2" * 40, "failure", "2026-12-10",
                   jobs=(("Deploy Dev result", "failure", 1, steps(("Every job succeeded", "failure"))),))
        self.assertEqual(self.block()["code"], 1)

    def test_infra_job_by_name_and_older_jobs_without_steps(self):
        self.r.run("3" * 40, "failure", "2026-12-10", jobs=(("Pre-deploy job guard", "failure", 1, None),))
        self.r.run("4" * 40, "failure", "2026-12-10", jobs=(("Deploy to Dev", "failure", 1, None),))
        b = self.block()
        self.assertEqual((b["by_cause"]["infra_step"], b["code"]), (1, 1))   # unknown step: never guessed infra

    def test_a_red_deploy_wait_is_code_without_a_later_green(self):
        # A new image that crash-loops fails exactly at the ECS wait: a step a code change can fail is never infra.
        self.r.run("7" * 40, "failure", "2026-12-10",
                   jobs=(("Deploy to Dev", "failure", 1, steps(("Set up job", "success"),
                                                               ("Wait for the service to be stable", "failure"))),))
        self.r.run("8" * 40, "failure", "2026-12-10",
                   jobs=(("Build + deploy Lambda code", "failure", 1, steps(("Wait for updates to settle", "failure"))),))
        b = self.block()
        self.assertEqual((b["non_code"], b["code"]), (0, 2))
        cfg = dm.load_config()
        for name in ("Wait for the service to be stable", "Wait for updates to settle"):
            self.assertFalse(any(ncr.re.search(p, name) for p in cfg["infra_steps"]), name)

    def test_an_earlier_green_run_of_the_commit_does_not_excuse_a_later_red(self):
        self.r.run("5" * 40, "success", "2026-12-09", jobs=(("Deploy to Dev", "success", 1, OK_STEPS),))
        self.r.run("5" * 40, "failure", "2026-12-10", jobs=(("Smoke", "failure", 1, steps(("Run", "failure"))),))
        self.assertEqual(self.block()["code"], 1)

    def test_population(self):
        self.r.run("6" * 40, "failure", "2026-12-10", branch="feature")                     # not the default branch
        self.r.run("6" * 40, "failure", "2026-12-10", trigger="pull_request")              # not a deploy trigger
        self.r.run("6" * 40, "failure", "2026-12-10", workflow="ci.yml")                   # not a deploy workflow
        self.r.run("6" * 40, "cancelled", "2026-12-10")                                     # cancelled: left out
        self.r.run("6" * 40, "failure", "2026-11-01")                                       # older than 30 days
        self.r.run("7" * 40, "failure", "2026-12-10", read=False)                           # jobs not read yet
        b = self.block()
        self.assertEqual((b["n"], b["unread"], b["value"]), (0, 1, None))
        self.assertIsNone(b["met"])

    def test_window_and_target_come_from_the_config(self):
        self.r.run("8" * 40, "failure", "2026-11-20", jobs=(("Deploy to Dev", "failure", 1, OK_STEPS),))
        self.assertEqual(self.block()["n"], 1)
        self.assertEqual(self.block(non_code_red_days=7)["n"], 0)
        b = self.block(non_code_red_target=None)
        self.assertIsNone(b["met"])
        self.assertIsNone(b["target"])

    def test_complete_since_clips_the_window(self):
        self.r.run("9" * 40, "failure", "2026-12-01", jobs=(("Deploy to Dev", "failure", 1, OK_STEPS),))
        self.assertEqual(ncr.app_block(self.cfg, APP, self.r.store, NOW, "2026-12-05")["n"], 0)


class TestSummary(unittest.TestCase):
    def test_added_per_app_with_its_definition_and_markdown(self):
        r = Runs()
        r.run("a" * 40, "success", "2026-12-10", attempt=2,
              jobs=(("Deploy to Dev", "failure", 1, steps(("Smoke", "failure"))),
                    ("Deploy to Dev", "success", 2, OK_STEPS)))
        r.run("b" * 40, "success", "2026-12-10", jobs=(("Deploy to Dev", "success", 1, OK_STEPS),))
        cfg = config()
        summary = {"apps": [{"id": "demo", "name": "Demo", "complete_since": None}], "definitions": {}}
        ncr.add_to_summary(cfg, r.store, NOW, summary)
        self.assertEqual(summary["apps"][0]["non_code_red"]["value"], 0.5)
        self.assertEqual(summary["definitions"]["non_code_red"]["days"], 30)
        md = ncr.markdown(summary)
        self.assertIn("target under 5 %", md)
        self.assertIn("| Demo | 2 | 1 | 1 | 50.0 % (over target) | 1 | 0 | 0 | 0 |", md)

    def test_every_app_in_apps_json_gets_a_block(self):
        cfg = dm.load_config()
        self.assertIsInstance(cfg["non_code_red_target"], float)
        for p in cfg["infra_steps"] + cfg["infra_jobs"] + cfg["verdict_jobs"]:
            ncr.re.compile(p)
        summary = {"apps": [{"id": a["id"], "name": a["name"]} for a in cfg["apps"]], "definitions": {}}
        ncr.add_to_summary(cfg, dm.Store(), NOW, summary)
        self.assertTrue(all("non_code_red" in a for a in summary["apps"]))


if __name__ == "__main__":
    unittest.main()
