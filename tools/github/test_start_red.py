"""Tests for start_red.py (AA-1270): one test per session-start RED condition. Offline: aws, gh and git are stubs
(`run` is injected), fixtures are invented. Run: python3 -m unittest discover -s tools/github -p 'test_*.py'"""
from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard_runs as g  # noqa: E402
import start_red as s  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
ORG = s.ORG


def ok(obj) -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess([], 0, obj if isinstance(obj, str) else json.dumps(obj), "")


def fail(msg: str = "boom") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess([], 1, "", msg)


class Fake:
    """A scripted `run`: gh api paths (query string included, jq already applied), raw files, git and aws commands."""

    def __init__(self, gh=None, raw=None, git=None, aws=None):
        self.gh, self.raw, self.git, self.aws = gh or {}, raw or {}, git or {}, aws
        self.calls = []

    def __call__(self, cmd, **kw):
        self.calls.append(cmd)
        if cmd[0] == "aws":
            return self.aws if self.aws is not None else fail("no aws in this test")
        if cmd[0] == "gh":
            if "Accept: application/vnd.github.raw" in cmd:
                return ok(self.raw[cmd[-1]]) if cmd[-1] in self.raw else fail("404")
            path = cmd[4]
            if path in self.gh:
                v = self.gh[path]
                return v if isinstance(v, subprocess.CompletedProcess) else ok(v)
            return fail(f"404 {path}")
        if cmd[0] == "git":
            key = " ".join(cmd[3:])
            for k, v in self.git.items():
                if key.startswith(k):
                    return v if isinstance(v, subprocess.CompletedProcess) else ok(v)
            return fail(f"no git stub for {key}")
        raise AssertionError(cmd)


def alarm(name, since):
    return {"AlarmName": name, "StateValue": "ALARM", "StateTransitionedTimestamp": since,
            "StateUpdatedTimestamp": since}


class AlarmTest(unittest.TestCase):
    def test_alarm_in_alarm_over_24h_is_red_younger_is_warn(self):
        fake = Fake(aws=ok({"MetricAlarms": [alarm("invented-copy-age", "2026-12-03T23:26:00+00:00"),
                                             alarm("invented-latency", "2026-12-06T08:00:00+00:00")],
                            "CompositeAlarms": []}))
        out = s.check_alarms(fake, NOW, 24, "demo-sso")
        self.assertEqual([x["level"] for x in out], ["RED", "WARN"])
        self.assertIn("invented-copy-age in ALARM for 2.5 d", out[0]["text"])
        self.assertIn("--profile", fake.calls[0])
        self.assertIn("demo-sso", fake.calls[0])
        self.assertIn("describe-alarms", fake.calls[0])

    def test_no_alarm_and_unreadable(self):
        self.assertEqual(s.check_alarms(Fake(aws=ok({"MetricAlarms": []})), NOW, 24, "p")[0]["level"], "INFO")
        out = s.check_alarms(Fake(aws=fail("Error when retrieving token from sso: Token has expired")), NOW, 24, "p")
        self.assertEqual(out[0]["level"], "UNKNOWN")
        self.assertIn("Token has expired", out[0]["text"])


def wf(wid, name, path, state="active", created="2026-01-01T00:00:00Z"):
    return {"id": wid, "name": name, "path": path, "state": state, "created_at": created,
            "html_url": f"https://github.com/x/{wid}"}


def wrun(event, created, conclusion, status="completed", branch="main", sha="0" * 40):
    return {"event": event, "created_at": created, "conclusion": conclusion, "status": status,
            "head_branch": branch, "head_sha": sha, "html_url": f"https://github.com/x/run-{created}"}


PUSH_WF = "on:\n  push:\n    branches: [main]\n  pull_request:\n"
PR_ONLY_WF = "on:\n  pull_request:\n    branches: [main]\n"


class MainRedTest(unittest.TestCase):
    def runs_path(self, wid, branch="main"):
        return f"repos/{ORG}/AA-Booking/actions/workflows/{wid}/runs?branch={branch}&per_page=20&exclude_pull_requests=true"

    def test_red_streak_start_and_age(self):
        wfs = [wf(1, "CI", "ci.yml"), wf(2, "Deploy", "deploy.yml"), wf(3, "Green", "green.yml"),
               wf(4, "PR only", "pr.yml"), wf(5, "Old", "old.yml", state="disabled_manually")]
        texts = {"ci.yml": PUSH_WF, "deploy.yml": "on:\n  workflow_run:\n    workflows: [CI]\n",
                 "green.yml": PUSH_WF, "pr.yml": PR_ONLY_WF, "old.yml": PUSH_WF}
        fake = Fake(gh={
            self.runs_path(1): [wrun("push", "2026-12-06T11:00:00Z", None, "in_progress"),
                                wrun("push", "2026-12-06T09:00:00Z", "failure"),
                                wrun("schedule", "2026-12-06T03:00:00Z", "success"),   # not a main push: ignored
                                wrun("push", "2026-12-05T20:00:00Z", "failure"),       # streak start, 16 h ago
                                wrun("push", "2026-12-05T10:00:00Z", "success")],
            self.runs_path(2): [wrun("workflow_run", "2026-12-06T10:00:00Z", "failure"),
                                wrun("workflow_run", "2026-12-06T09:00:00Z", "cancelled"),
                                wrun("workflow_run", "2026-12-06T08:00:00Z", "success")],
            self.runs_path(3): [wrun("push", "2026-12-06T10:00:00Z", "success"),
                                wrun("push", "2026-12-05T10:00:00Z", "failure")],
            self.runs_path(4): [wrun("push", "2026-04-01T10:00:00Z", "failure")],   # trigger gone: never read
        })
        out = s.check_main_red("AA-Booking", wfs, texts, fake, NOW, 12)
        self.assertEqual([(x["level"], x["text"].split(":")[1].strip().split(" red")[0]) for x in out],
                         [("RED", "CI"), ("WARN", "Deploy")])
        self.assertIn("red for 16 h", out[0]["text"])
        self.assertFalse(any("/4/runs" in " ".join(c) for c in fake.calls))
        self.assertFalse(any("/5/runs" in " ".join(c) for c in fake.calls))

    def test_green_dispatch_run_on_the_current_head_clears_the_red_line(self):
        # S317 false DRIFT: a red push run on an older commit, then a green workflow_dispatch run on the new head
        old_sha, head = "4" * 40, "d" * 40
        branch_path = f"repos/{ORG}/AA-Booking/branches/main"
        runs = [wrun("workflow_dispatch", "2026-12-06T10:00:00Z", "success", sha=head),
                wrun("push", "2026-12-05T20:00:00Z", "failure", sha=old_sha)]
        fake = Fake(gh={self.runs_path(1): runs, branch_path: json.dumps(head)})
        self.assertEqual(s.check_main_red("AA-Booking", [wf(1, "E2E Dev", "e2e.yml")], {"e2e.yml": PUSH_WF}, fake,
                                          NOW, 12), [])

    def test_green_run_on_another_commit_or_before_the_red_does_not_clear(self):
        head = "d" * 40
        branch_path = f"repos/{ORG}/AA-Booking/branches/main"
        for runs in ([wrun("workflow_dispatch", "2026-12-06T10:00:00Z", "success", sha="e" * 40),  # not the head
                      wrun("push", "2026-12-05T20:00:00Z", "failure", sha=head)],
                     [wrun("push", "2026-12-06T10:00:00Z", "failure", sha=head),  # green before the red
                      wrun("workflow_dispatch", "2026-12-06T09:00:00Z", "success", sha=head)],
                     [wrun("workflow_dispatch", "2026-12-06T10:00:00Z", "success", sha=head, branch="feat/x"),
                      wrun("push", "2026-12-05T20:00:00Z", "failure", sha=head)]):  # not the default branch
            fake = Fake(gh={self.runs_path(1): runs, branch_path: json.dumps(head)})
            out = s.check_main_red("AA-Booking", [wf(1, "E2E Dev", "e2e.yml")], {"e2e.yml": PUSH_WF}, fake, NOW, 12)
            self.assertEqual(len(out), 1, runs)

    def test_unreadable_head_clears_nothing(self):
        runs = [wrun("workflow_dispatch", "2026-12-06T10:00:00Z", "success", sha="d" * 40),
                wrun("push", "2026-12-05T20:00:00Z", "failure", sha="4" * 40)]
        fake = Fake(gh={self.runs_path(1): runs})
        out = s.check_main_red("AA-Booking", [wf(1, "E2E Dev", "e2e.yml")], {"e2e.yml": PUSH_WF}, fake, NOW, 12)
        self.assertEqual(out[0]["level"], "RED")

    def test_unreadable_runs_are_unknown(self):
        out = s.check_main_red("AA-Booking", [wf(1, "CI", "ci.yml")], {"ci.yml": PUSH_WF}, Fake(), NOW, 12)
        self.assertEqual(out[0]["level"], "UNKNOWN")

    def test_triggers_of(self):
        self.assertEqual(s.triggers_of("name: x\non: push\n"), {"push"})
        self.assertEqual(s.triggers_of("on: [push, pull_request]\n"), {"push", "pull_request"})
        self.assertEqual(s.triggers_of("on:\n  # a comment\n  schedule:\n    - cron: '1 2 * * *'\n"
                                       "  workflow_dispatch:\n    inputs:\n      push:\n        type: string\n"
                                       "jobs:\n  a:\n"), {"schedule", "workflow_dispatch"})
        self.assertEqual(s.triggers_of("name: no trigger\n"), set())


class ScheduleTest(unittest.TestCase):
    def test_cron_periods(self):
        cases = {"17 * * * *": 1, "7,22,37,52 * * * *": 1, "41 19 * * *": 24, "0 3,15 * * *": 12,
                 "47 4 * * 1": 168, "0 6 * * 1-5": 72, "29 5 3 * *": 744, "0 0 1 1,7 *": 6 * 744,
                 "4-59/10 * * * *": 1, "0 */6 * * *": 6, "0 0 */2 * *": 48}
        for cron, hours in cases.items():
            self.assertEqual(s.cron_period_hours(cron), hours, cron)
        self.assertIsNone(s.cron_period_hours("not a cron"))
        self.assertEqual(s.crons_of('on:\n  schedule:\n    # - cron: "1 1 * * *"\n    - cron: "2 2 * * 1"\n'),
                         ["2 2 * * 1"])

    def test_stale_never_fired_and_disabled(self):
        wfs = [wf(1, "Nightly", "n.yml"), wf(2, "Weekly", "w.yml"), wf(3, "Monthly scan", "m.yml",
                                                                         created="2026-10-01T00:00:00Z"),
               wf(4, "Brand new", "b.yml", created="2026-12-06T00:00:00Z"), wf(5, "Asleep", "a.yml",
                                                                               state="disabled_inactivity"),
               wf(6, "No cron", "p.yml"), wf(7, "Unread", "u.yml")]
        texts = {"n.yml": "on:\n  schedule:\n    - cron: '41 19 * * *'\n",
                 "w.yml": "on:\n  schedule:\n    - cron: '47 4 * * 1'\n",
                 "m.yml": "on:\n  schedule:\n    - cron: '29 5 3 * *'\n",
                 "b.yml": "on:\n  schedule:\n    - cron: '29 5 3 * *'\n",
                 "p.yml": PR_ONLY_WF, "u.yml": "on:\n  schedule:\n    - cron: '1 1 * * *'\n"}
        base = f"repos/{ORG}/AA-Ecosys/actions/workflows"
        fake = Fake(gh={
            f"{base}/1/runs?event=schedule&per_page=1": [wrun("schedule", "2026-12-03T19:41:00Z", "success")],
            f"{base}/2/runs?event=schedule&per_page=1": [wrun("schedule", "2026-12-01T04:47:00Z", "success")],
            f"{base}/3/runs?event=schedule&per_page=1": [],
            f"{base}/4/runs?event=schedule&per_page=1": [],
        })
        out = s.check_schedules("AA-Ecosys", wfs, texts, fake, NOW, 24)
        got = {(x["level"], x["text"].split(":")[0]) for x in out}
        self.assertEqual(got, {("RED", "AA-Ecosys Asleep"), ("RED", "AA-Ecosys Nightly"),
                               ("RED", "AA-Ecosys Monthly scan"), ("UNKNOWN", "AA-Ecosys Unread")})
        nightly = next(x for x in out if "Nightly" in x["text"])
        self.assertIn("last scheduled run 2.7 d ago (cron every ~24 h, allowed 2.0 d)", nightly["text"])

    def test_new_workflow_with_no_run_of_any_event(self):
        # S313 lesson 459 (AA-1425): a dispatch-only workflow merged 3+ days ago that never ran
        wfs = [wf(11, "Hand check", "h.yml", created="2026-12-02T00:00:00Z"),
               wf(12, "Ran once", "r.yml", created="2026-12-02T00:00:00Z"),
               wf(13, "Too new", "t.yml", created="2026-12-05T00:00:00Z"),
               wf(14, "Old", "o.yml", created="2026-09-01T00:00:00Z"),
               wf(15, "Cron one", "c.yml", created="2026-12-01T00:00:00Z"),
               wf(16, "Reusable", "u.yml", created="2026-12-01T00:00:00Z")]
        dispatch = "on:\n  workflow_dispatch:\n"
        texts = {"h.yml": dispatch, "r.yml": dispatch, "t.yml": dispatch, "o.yml": dispatch,
                 "c.yml": "on:\n  schedule:\n    - cron: '1 1 * * *'\n", "u.yml": "on:\n  workflow_call:\n"}
        base = f"repos/{ORG}/AA-Ecosys/actions/workflows"
        fake = Fake(gh={f"{base}/11/runs?per_page=1": 0, f"{base}/12/runs?per_page=1": 1})
        out = s.check_never_ran("AA-Ecosys", wfs, texts, fake, NOW, 3)
        self.assertEqual([(x["level"], x["text"].split(":")[0]) for x in out], [("RED", "AA-Ecosys Hand check")])
        self.assertIn("no run of any event since it was added 2026-12-02", out[0]["text"])
        read = [c[4] for c in fake.calls]
        self.assertEqual(sorted(read), [f"{base}/11/runs?per_page=1", f"{base}/12/runs?per_page=1"])

    def test_workflow_file_from_local_checkout_then_gh(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "apps/AA-Booking/.git").mkdir(parents=True)
            fake = Fake(git={"show origin/main:.github/workflows/a.yml": "on: push\n"},
                        raw={f"repos/{ORG}/AA-Partner/contents/.github/workflows/b.yml?ref=main": "on: [push]\n"})
            self.assertEqual(s.read_workflow_file("AA-Booking", ".github/workflows/a.yml", ws, fake), "on: push\n")
            self.assertEqual(s.read_workflow_file("AA-Partner", ".github/workflows/b.yml", ws, fake), "on: [push]\n")
            self.assertIsNone(s.read_workflow_file("AA-Partner", ".github/workflows/c.yml", ws, fake))


REF = """# Invented schema reference

**Verified:** 2026-12-05 12:40 UTC — invented dump. Latest migration per owner: CIS **524**, TripPlanner **tp-037**, Booking **bk-086**, CRM **crm-095** (9 versions registered).

**Totals:** 3 schemas. RLS catalogue guard: {rls} unallowlisted violation(s) (see *RLS catalogue guard (X2)*).

## Schema drift against a replay of all migrations (AA-853)

**Drift verdict: open** ({drift} open finding(s), 1 failed replay file(s))
"""


class ReferenceTest(unittest.TestCase):
    def test_rls_violations_are_red(self):
        self.assertEqual(s.check_rls(REF.format(rls=1, drift=3))[0]["level"], "RED")
        self.assertEqual(s.check_rls(REF.format(rls=0, drift=3))[0]["level"], "INFO")
        self.assertEqual(s.check_rls("no totals")[0]["level"], "UNKNOWN")

    def test_schema_drift_growing_is_red(self):
        out = s.check_schema_drift(REF.format(rls=0, drift=18), REF.format(rls=0, drift=16), "abc", 7)
        self.assertEqual(out[0]["level"], "RED")
        self.assertIn("16 -> 18 open finding(s) in 7 days", out[0]["text"])
        self.assertEqual(s.check_schema_drift(REF.format(rls=0, drift=16), REF.format(rls=0, drift=16), "a", 7)[0]
                         ["level"], "INFO")
        clean = REF.format(rls=0, drift=0).replace("**Drift verdict: open** (0 open finding(s), 1 failed replay "
                                                   "file(s))", "**Drift verdict: clean**")
        self.assertEqual(s.drift_open(clean), ("clean", 0))
        self.assertEqual(s.check_schema_drift(clean, None, "no version", 7)[0]["level"], "INFO")

    def test_reference_read_from_origin_master_and_history(self):
        fake = Fake(git={"log -1 --format=%H": "abc123\n", "show abc123:": REF.format(rls=0, drift=1),
                         "show origin/master:": REF.format(rls=0, drift=2)})
        text, where = s.read_reference(Path("/ws"), fake)
        self.assertEqual((s.drift_open(text), where), (("open", 2), "origin/master"))
        text, where = s.read_reference(Path("/ws"), fake, NOW)
        self.assertEqual((s.drift_open(text), where), (("open", 1), "abc123"))
        self.assertEqual(s.ref_line(REF, NOW)["text"], "schema reference verified 2026-12-05 12:40 UTC (23 h ago)")

    def test_applied_versions(self):
        self.assertEqual(s.applied_versions(REF), {"cis": 524, "tripplanner": 37, "booking": 86, "crm": 95})


class MigrationTest(unittest.TestCase):
    def fake(self, booking_names=("085_x.sql", "086_y.sql")):
        c = f"repos/{ORG}/AA-CIS-App"
        return Fake(gh={
            f"{c}/contents/api/migrations?ref=main": ["523_a.sql", "524_b.sql", "525_c.sql", "526_d.sql", "README.md"],
            f"{c}/commits?path=api/migrations/525_c.sql&sha=main&per_page=1": ["2026-12-05T16:00:00Z"],
            f"{c}/commits?path=api/migrations/526_d.sql&sha=main&per_page=1": ["2026-12-06T11:00:00Z"],
            f"repos/{ORG}/AA-Booking/contents/migrations?ref=main": list(booking_names),
            f"repos/{ORG}/AA-TripPlanner-Web/contents/migrations?ref=main": ["037_z.sql"],
        })

    def test_merged_not_applied_after_the_grace_is_red(self):
        out = s.check_migrations(REF.format(rls=0, drift=0), self.fake(), NOW, 12)
        levels = {(x["level"], x["text"].split(" (")[0]) for x in out}
        self.assertIn(("RED", "cis 525"), levels)
        self.assertIn(("INFO", "cis 526"), levels)
        self.assertIn(("UNKNOWN", "crm: AA-Partner api/migrations not listed"), levels)   # listing failed
        self.assertFalse(any(x["text"].startswith(("booking", "tripplanner")) for x in out))
        red = next(x for x in out if x["level"] == "RED")
        self.assertIn("merged on AA-CIS-App main 20 h ago, not applied on Dev (latest applied 524", red["text"])

    def test_open_schema_bot_pr_turns_red_into_info(self):
        # S313 lesson 259 (AA-1425): the reference on master lags while the dump bot PR waits
        fake = self.fake()
        bot = f"repos/{ORG}/AA-Ecosys/pulls?state=open&head={ORG}:bot/db-schema-reference"
        fake.gh[bot] = ["https://github.com/x/AA-Ecosys/pull/9"]
        out = s.check_migrations(REF.format(rls=0, drift=0), fake, NOW, 12)
        self.assertFalse([x for x in out if x["level"] == "RED"])
        self.assertTrue(out[0]["text"].startswith("schema reference stale: merge the bot PR"))
        self.assertIn("[reference stale: bot PR open]", next(x for x in out if x["text"].startswith("cis 525"))["text"])
        fake.gh[bot] = []  # no bot PR: the RED stays
        self.assertTrue([x for x in s.check_migrations(REF.format(rls=0, drift=0), fake, NOW, 12)
                         if x["level"] == "RED"])

    def test_prefixed_keys_and_missing_owner_line(self):
        out = s.check_migrations(REF.format(rls=0, drift=0), self.fake(("086_y.sql", "087_new.sql")), NOW, 12)
        self.assertTrue(any(x["text"].startswith("booking bk-087") and x["level"] == "UNKNOWN" for x in out))
        self.assertEqual(s.check_migrations("no owner line", self.fake(), NOW, 12)[0]["level"], "UNKNOWN")


def drift_runs(*conclusions):
    return [{"id": 900 + k, "event": "schedule", "conclusion": c, "status": "completed",
             "created_at": f"2026-12-0{6 - k}T05:37:00Z", "html_url": f"https://github.com/x/{900 + k}"}
            for k, c in enumerate(conclusions)]


def drift_note(root, n, m):
    return {"annotation_level": "failure", "title": "Terraform drift",
            "message": f"{root}: plan not empty ({n} change(s), {m} changed outside Terraform); see the job summary"}


class TerraformTest(unittest.TestCase):
    base = f"repos/{ORG}/AA-CIS-Infra"
    runs = f"{base}/actions/workflows/terraform-drift.yml/runs?branch=main&status=completed&per_page=10"

    def test_not_applied_and_growing_drift_are_red(self):
        fake = Fake(gh={
            self.runs: drift_runs("failure", "failure"),
            f"{self.base}/actions/runs/900/jobs": [{"id": 1, "conclusion": "failure"}, {"id": 2, "conclusion": "success"}],
            f"{self.base}/check-runs/1/annotations": [drift_note("accounts/aa365", 2, 3),
                                                      {"annotation_level": "failure", "title": "Other", "message": "x"}],
            f"{self.base}/check-runs/2/annotations": [],
            f"{self.base}/actions/runs/901/jobs": [{"id": 3, "conclusion": "failure"}],
            f"{self.base}/check-runs/3/annotations": [drift_note("accounts/aa365", 2, 1)],
        })
        out = s.check_terraform(fake)
        self.assertEqual([x["level"] for x in out], ["RED", "RED"])
        self.assertIn("the plan of main is not empty (2 change(s), 3 changed outside Terraform", out[0]["text"])
        self.assertIn("changes outside Terraform growing 1 -> 3", out[1]["text"])

    def test_in_sync_and_unreadable(self):
        self.assertEqual(s.check_terraform(Fake(gh={self.runs: drift_runs("success")}))[0]["level"], "INFO")
        self.assertEqual(s.check_terraform(Fake())[0]["level"], "UNKNOWN")
        fake = Fake(gh={self.runs: drift_runs("failure")})
        self.assertEqual(s.check_terraform(fake)[0]["level"], "UNKNOWN")   # annotations not readable

    def test_failed_plan_is_never_in_sync(self):
        # drift_report.py: a plan that fails (AccessDenied, provider error) carries only a "check failed" annotation.
        fake = Fake(gh={
            self.runs: drift_runs("failure", "success"),
            f"{self.base}/actions/runs/900/jobs": [{"id": 1, "conclusion": "failure", "name": "drift (envs/dev)"}],
            f"{self.base}/check-runs/1/annotations": [
                {"annotation_level": "failure", "title": "Terraform drift check failed",
                 "message": "`envs/dev`: plan exit 1 (AccessDenied on an invented call)"},
                {"annotation_level": "failure", "title": "Terraform plan failed",
                 "message": "`accounts/sample`: plan exit 1 (provider error)"}],
        })
        out = s.check_terraform(fake)
        self.assertEqual([x["level"] for x in out], ["RED", "RED"])
        self.assertTrue(out[0]["text"].startswith("Terraform accounts/sample: drift check failed"))
        self.assertIn("Terraform envs/dev: drift check failed, drift unknown (plan exit 1 (AccessDenied", out[1]["text"])
        self.assertFalse(any("every root in sync" in x["text"] for x in out))

    def test_failed_run_without_annotation_is_unknown(self):
        fake = Fake(gh={
            self.runs: drift_runs("failure"),
            f"{self.base}/actions/runs/900/jobs": [{"id": 1, "conclusion": "failure"}],
            f"{self.base}/check-runs/1/annotations": [{"annotation_level": "failure", "title": "Other", "message": "x"}],
        })
        out = s.check_terraform(fake)
        self.assertEqual([x["level"] for x in out], ["UNKNOWN"])
        self.assertIn("failed without a drift result", out[0]["text"])


class DeliveryTest(unittest.TestCase):
    path = f"repos/{ORG}/AA-Ecosys/actions/workflows/delivery-metrics.yml/runs?branch=master&status=success&per_page=10"

    def test_data_age(self):
        def runs(updated, event="schedule"):
            return [{"event": "pull_request", "updated_at": "2026-12-06T11:59:00Z"},
                    {"event": event, "updated_at": updated, "created_at": updated, "html_url": "u"}]
        self.assertEqual(s.check_delivery(Fake(gh={self.path: runs("2026-12-06T09:00:00Z")}), NOW, 12)[0]["level"],
                         "INFO")
        out = s.check_delivery(Fake(gh={self.path: runs("2026-12-05T20:00:00Z", "workflow_run")}), NOW, 12)
        self.assertEqual(out[0]["level"], "RED")
        self.assertIn("Delivery metrics data 16 h old", out[0]["text"])
        self.assertEqual(s.check_delivery(Fake(gh={self.path: []}), NOW, 12)[0]["level"], "RED")
        self.assertEqual(s.check_delivery(Fake(), NOW, 12)[0]["level"], "UNKNOWN")


class DirtyTest(unittest.TestCase):
    def test_dirty_off_branch_and_ahead(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            for rel in ("", "apps/AA-Booking", "apps/AA-Partner", "infra/AA-CIS-Infra"):
                (ws / rel / ".git").mkdir(parents=True, exist_ok=True)
            status = {str(ws / "."): "## master...origin/master\n M docs/x.json\n?? tmp.txt\n",
                      str(ws / "apps/AA-Booking"): "## main...origin/main\n",
                      str(ws / "apps/AA-Partner"): "## feat/x...origin/feat/x\n",
                      str(ws / "infra/AA-CIS-Infra"): "## main...origin/main [ahead 2]\n"}

            def run(cmd, **kw):
                return ok(status[cmd[2]])
            out = s.check_dirty(ws, run)
            texts = sorted(x["text"] for x in out)
            self.assertTrue(all(x["level"] == "RED" for x in out))
            self.assertEqual(len(out), 3)
            self.assertIn("main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/x.json, tmp.txt", texts)
            self.assertTrue(any("apps/AA-Partner (AA-Partner): on branch feat/x, not main" in t for t in texts))
            self.assertTrue(any("2 local commit(s) not on origin" in t for t in texts))

    def test_clean_and_main_checkout_from_a_worktree(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / ".git").mkdir()
            self.assertEqual(s.check_dirty(ws, lambda cmd, **kw: ok("## master...origin/master\n"))[0]["level"],
                             "INFO")
            fake = Fake(git={"rev-parse": f"{tmp}/.git\n"})
            self.assertEqual(s.main_checkout(Path("/somewhere/wt"), fake), ws)


class SkillTest(unittest.TestCase):
    """GRD-20: the loaded aa-session skill compared with the repo copy (sha256), one line."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.pattern = str(self.home / "synced" / "*" / "aa-session" / "SKILL.md")
        self.ws = self.home / "ws"
        (self.ws / "skill" / "aa-session").mkdir(parents=True)

    def loaded(self, folder: str, text: str, mtime: int) -> Path:
        f = self.home / "synced" / folder / "aa-session" / "SKILL.md"
        f.parent.mkdir(parents=True)
        f.write_text(text, encoding="utf-8")
        os.utime(f, (mtime, mtime))
        return f

    def test_differs_is_one_warn_line_and_the_newest_copy_counts(self):
        self.loaded("org-a_one", "# rules v2\n", 1_700_000_000)
        self.loaded("org-b_two", "# rules v1\n", 1_600_000_000)
        out = s.check_skill(self.ws, Fake(git={"show origin/master:skill/aa-session/SKILL.md": "# rules v3\n"}),
                            self.pattern)
        self.assertEqual(len(out), 1)
        self.assertEqual((out[0]["check"], out[0]["level"]), ("skill", "WARN"))
        self.assertIn("differs from skill/aa-session/SKILL.md on origin/master", out[0]["text"])
        self.assertIn("newest of 2 synced copies", out[0]["text"])
        self.assertIn("2023-11-14", out[0]["text"])  # the newest copy's date
        self.assertEqual(s.exit_code(out), 0)  # a WARN never fails the start block

    def test_same_copy_is_info_and_missing_copy_says_not_found(self):
        self.loaded("org-a_one", "# rules v3\n", 1_700_000_000)
        out = s.check_skill(self.ws, Fake(git={"show origin/master:": "# rules v3\n"}), self.pattern)
        self.assertEqual(out[0]["level"], "INFO")
        self.assertIn("matches", out[0]["text"])
        out = s.check_skill(self.ws, Fake(), str(self.home / "nowhere" / "*" / "SKILL.md"))
        self.assertEqual(out[0]["level"], "INFO")
        self.assertIn("loaded copy not found", out[0]["text"])

    def test_repo_copy_falls_back_to_the_working_file_then_unknown(self):
        self.loaded("org-a_one", "# rules v3\n", 1_700_000_000)
        (self.ws / "skill" / "aa-session" / "SKILL.md").write_text("# rules v3\n", encoding="utf-8")
        out = s.check_skill(self.ws, Fake(), self.pattern)  # git show fails: the working file is read
        self.assertEqual(out[0]["level"], "INFO")
        self.assertIn("the working tree", out[0]["text"])
        (self.ws / "skill" / "aa-session" / "SKILL.md").unlink()
        self.assertEqual(s.check_skill(self.ws, Fake(), self.pattern)[0]["level"], "UNKNOWN")

    def test_skill_is_a_check_of_collect(self):
        self.assertIn("skill", s.CHECKS)
        self.loaded("org-a_one", "# old\n", 1_700_000_000)
        fake = Fake(git={"rev-parse": f"{self.ws}/.git\n", "show origin/master:": "# new\n"})
        lines = s.collect(fake, NOW, only=("skill",), root=self.ws, skill_glob=self.pattern)
        self.assertEqual([x["level"] for x in lines], ["WARN"])


class DriverTest(unittest.TestCase):
    def test_collect_order_exit_code_and_guard_runs_integration(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / ".git").mkdir()
            gh = {f"repos/{ORG}/{r}/actions/workflows?per_page=100": [] for r in g.REPOS}
            gh[DeliveryTest.path] = [{"event": "schedule", "updated_at": "2026-12-06T10:00:00Z", "html_url": "u"}]
            gh[TerraformTest.runs] = drift_runs("success")
            fake = Fake(gh=gh, aws=ok({"MetricAlarms": [alarm("invented-old", "2026-12-01T00:00:00+00:00")]}),
                        git={"rev-parse": f"{tmp}/.git\n", "status": "## master...origin/master\n",
                             "show origin/master:": REF.format(rls=1, drift=2), "log -1": ""})
            for c in s.OWNERS.values():
                gh[f"repos/{ORG}/{c[0]}/contents/{c[1]}?ref=main"] = []
            lines = s.collect(fake, NOW, root=ws, profile="demo-sso")
            self.assertEqual([x["level"] for x in lines][:2], ["RED", "RED"])
            self.assertEqual({x["check"] for x in lines if x["level"] == "RED"}, {"alarm", "rls"})
            self.assertEqual(s.exit_code(lines), 1)
            self.assertEqual(s.exit_code([s.line("x", "UNKNOWN", "t")]), 2)
            self.assertEqual(s.exit_code([s.line("x", "INFO", "t")]), 0)

            def run(cmd, **kw):   # guard_runs' scheduled-runs read gets an empty list; the rest is the fake above
                if cmd[:2] == ["gh", "api"] and cmd[4].endswith("/actions/runs") and "event=schedule" in cmd:
                    return ok([])
                return fake(cmd, **kw)
            out = io.StringIO()
            real = s.collect
            with mock.patch("sys.stdout", out), mock.patch.object(s, "collect", side_effect=lambda *a, **k: real(
                    *a, root=ws, profile="demo-sso")):
                self.assertEqual(g.main([], run, NOW), 1)
            self.assertIn("Session-start RED lines (AA-1270, start_red.py): 2 red", out.getvalue())
            self.assertIn("RED  [alarm] alarm invented-old in ALARM for 5.5 d", out.getvalue())

    def test_only_rejects_unknown_checks(self):
        with mock.patch("sys.stderr", io.StringIO()), self.assertRaises(SystemExit):
            s.main(["--only", "nope"], Fake(), NOW)


if __name__ == "__main__":
    unittest.main()
