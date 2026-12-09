"""Tests for lane_start_guard.py (AA-1024 G12). Run: python3 .claude/hooks/test_lane_start_guard.py"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lane_start_guard as g  # noqa: E402

LANE = "/home/someone/projects/AA-Ecosys/tools/workflows/lane.js"


def args(**kw) -> dict:
    base = {"key": "l1-demo", "goal": "AA-900: build the demo slice", "session": "S271", "date": "07/11/2026"}
    base.update(kw)
    return base


class LaneStartGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs/backlog/tracker").mkdir(parents=True)
        self.plan({"session": "S271", "issues": [{"id": "AA-900", "session": "S271"},
                                                  {"id": "AA-741", "session": "S271–S272"},
                                                  {"id": "AA-1024", "session": "≥10/11"}]})

    def tearDown(self):
        self.tmp.cleanup()

    def plan(self, data: dict) -> None:
        (self.root / g.PLAN).write_text(json.dumps(data), encoding="utf-8")

    def check(self, tool_input: dict, avail_mib: int = 8000) -> str | None:
        proc = self.root / "proc"
        proc.mkdir(exist_ok=True)
        (proc / "meminfo").write_text(f"MemAvailable: {avail_mib * 1024} kB\n")
        return g.check(tool_input, self.root, proc)

    def test_up_to_date_plan_passes(self):
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args()}))
        # A JSON-encoded object is parsed by the harness: it passes like the object.
        self.assertIsNone(self.check({"scriptPath": LANE, "args": json.dumps(args())}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(goal="AA-741 part 2")}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(goal="AA-1099 not in the tracker")}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(goal="no issue id: docs sweep")}))

    def test_plan_still_on_previous_session_is_refused(self):
        self.plan({"session": "S270", "issues": []})
        msg = self.check({"scriptPath": LANE, "args": args()})
        self.assertIn("session='S270'", msg)
        self.assertIn("republish the tracker", msg)

    def test_issue_not_slotted_for_this_session_is_refused(self):
        msg = self.check({"scriptPath": LANE, "args": args(goal="AA-1024: guards")})
        self.assertIn("AA-1024 is slotted for '≥10/11'", msg)

    def test_placeholder_or_incomplete_args_are_refused(self):
        self.assertIn("not a JSON object", self.check({"scriptPath": LANE, "args": "__FROM_FILE__"}))
        self.assertIn("not a JSON object", self.check({"scriptPath": LANE, "args": "[1, 2]"}))
        self.assertIn("got missing", self.check({"scriptPath": LANE}))
        self.assertIn("got list", self.check({"scriptPath": LANE, "args": [1]}))
        self.assertIn("lack session", self.check({"scriptPath": LANE, "args": args(session="")}))

    def test_skip_with_reason_passes_and_is_logged(self):
        self.plan({"session": "S270", "issues": []})
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(plan_gate="skip: prod hotfix")}))
        self.assertIn("prod hotfix", (self.root / g.HITS_LOG).read_text())
        self.assertIsNotNone(self.check({"scriptPath": LANE, "args": args(plan_gate="skip:")}))

    def test_low_memory_refuses_a_new_lane(self):
        msg = self.check({"scriptPath": LANE, "args": args()}, avail_mib=3000)
        self.assertIn("MemAvailable is 3000 MiB", msg)
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(ram_gate="skip: last small lane")},
                                     avail_mib=3000))
        self.assertIsNone(self.check({"scriptPath": "/x/tools/workflows/review.js", "args": {}}, avail_mib=100))

    def test_existing_worktree_needs_resume(self):
        wt = self.root / ".tmp-session/wt/s271-l1-demo-cis"
        wt.mkdir(parents=True)
        (self.root / ".tmp-session/wt/s271-l10-other-root").mkdir()
        msg = self.check({"scriptPath": LANE, "args": args()})
        self.assertIn("already exist", msg)
        self.assertIn("s271-l1-demo-cis", msg)
        self.assertNotIn("l10-other", msg)
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(resume=True)}))
        self.assertIsNotNone(self.check({"scriptPath": LANE, "args": args(resume="yes")}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l2-new")}))

    def test_resume_from_run_id_replays_without_resume_flag(self):
        # A Workflow replay sends the lane's original args (no resume flag); the journal reuses finished results.
        (self.root / ".tmp-session/wt/s271-l1-demo-cis").mkdir(parents=True)
        self.assertIsNone(self.check({"scriptPath": LANE, "resumeFromRunId": "wf_x", "args": args()}))
        self.assertIn("resumeFromRunId", self.check({"scriptPath": LANE, "resumeFromRunId": " ", "args": args()}))

    def test_another_lane_whose_key_starts_the_same_is_not_a_duplicate(self):
        # S272 review: lane l2 was refused on the worktrees of lane l2-w1-factsheet, l4 on l4-aa911-vercel-retire-*
        for name in ("s271-l2-w1-factsheet-cis", "s271-l2-w1-factsheet-cis-mig386", "s271-l2-w1-factsheet-root",
                     "s271-l4-aa911-vercel-retire-infra-apex"):
            (self.root / ".tmp-session/wt" / name).mkdir(parents=True)
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l2")}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l4")}))
        self.assertIn("already exist", self.check({"scriptPath": LANE, "args": args(key="l2-w1-factsheet")}))
        (self.root / ".tmp-session/wt/s271-l2-cis-mig390").mkdir()
        self.assertIn("s271-l2-cis-mig390", self.check({"scriptPath": LANE, "args": args(key="l2")}))

    def test_replay_passes_the_plan_gate_after_a_handover_but_not_the_ram_gate(self):
        plan = json.loads((self.root / g.PLAN).read_text())
        plan["session"] = "S999"
        (self.root / g.PLAN).write_text(json.dumps(plan))
        self.assertIn("not on this session", self.check({"scriptPath": LANE, "args": args()}))
        self.assertIsNone(self.check({"scriptPath": LANE, "resumeFromRunId": "wf_x", "args": args()}))
        self.assertIn("MemAvailable", self.check({"scriptPath": LANE, "resumeFromRunId": "wf_x", "args": args()},
                                                 avail_mib=1000))

    def test_other_workflows_and_unreadable_plan(self):
        self.assertIsNone(self.check({"script": "export const meta = {name: 'audit'}", "args": "x"}))
        self.assertIsNone(self.check({"scriptPath": "/x/tools/workflows/review.js", "args": None}))
        self.assertIsNotNone(self.check({"name": "aa-lane", "args": "x"}))
        (self.root / g.PLAN).write_text("{not json")
        self.assertIn("cannot read", self.check({"scriptPath": LANE, "args": args()}))

    # --- AA-1137 spec gate ---------------------------------------------------------------------------------------

    def spec(self, status: str = "approved", tasks: str | None = None, name: str = "AA-900-demo") -> str:
        d = self.root / ".kiro/specs" / name
        d.mkdir(parents=True, exist_ok=True)
        approved = "approved_at: 2026-11-07" if status != "draft" else ""
        (d / "requirements.md").write_text(
            f"---\nid: spec-AA-900\nissue: AA-900\nstatus: {status}\nowner_repo: AA-Example\nkind: quick\n"
            f"{approved}\n---\n\n# Demo\n\n- R1.1 WHEN a bell rings THE SYSTEM SHALL count it.\n"
            "  Verify: tests/unit/test_bell.py\n", encoding="utf-8")
        (d / "tasks.md").write_text(tasks if tasks is not None else (
            "- [ ] T1 Count rings\n  _Requirements: R1.1_\n- [ ] T2 Show the count\n  _Requirements: R1.1_\n"
            "- [x] T3 Done already\n  _Requirements: R1.1_\n"), encoding="utf-8")
        return f".kiro/specs/{name}"

    def test_lane_without_spec_is_gated_as_before(self):
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args()}))
        self.assertFalse((self.root / g.CLAIMS).exists())

    def test_spec_lane_passes_and_claims_its_tasks(self):
        sp = self.spec()
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T1"])}))
        claims = json.loads((self.root / g.CLAIMS).read_text())
        self.assertEqual(claims["spec-AA-900"]["T1"], {"session": "S271", "key": "l1-demo"})
        # the same lane relaunching (resume) still passes; an absolute spec path works too
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(spec=str(self.root / sp), tasks=["T1"],
                                                                          resume=True)}))

    def test_another_lane_cannot_take_a_claimed_task(self):
        sp = self.spec()
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T1"])}))
        msg = self.check({"scriptPath": LANE, "args": args(key="l2-other", spec=sp, tasks=["T2", "T1"])})
        self.assertIn("already holds T1 (lane l1-demo)", msg)
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l2-other", spec=sp, tasks=["T2"])}))
        # a claim of an earlier session is stale
        self.plan({"session": "S272", "issues": [{"id": "AA-900", "session": "S272"}]})
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l3", session="S272", spec=sp,
                                                                          tasks=["T1"])}))
        # an explicit skip passes the spec gate only
        self.plan({"session": "S271", "issues": [{"id": "AA-900", "session": "S271"}]})
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l4", spec=sp, tasks=["T1"],
                                                                          spec_gate="skip: split the task")}))
        self.assertIn("spec skip l4", (self.root / g.HITS_LOG).read_text())

    def test_spec_status_and_task_state(self):
        sp = self.spec(status="draft")
        self.assertIn("status 'draft'", self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T1"])}))
        sp = self.spec(status="in-progress")
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T1"])}))
        self.assertIn("no task T9", self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T9"])}))
        self.assertIn("T3 [x]", self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T3"])}))

    def test_bad_spec_args(self):
        sp = self.spec()
        self.assertIn("no spec", self.check({"scriptPath": LANE, "args": args(tasks=["T1"])}))
        self.assertIn("non-empty list", self.check({"scriptPath": LANE, "args": args(spec=sp)}))
        self.assertIn("non-empty list", self.check({"scriptPath": LANE, "args": args(spec=sp, tasks="T1")}))
        self.assertIn("does not exist", self.check({"scriptPath": LANE,
                                                    "args": args(spec=".kiro/specs/AA-1-x", tasks=["T1"])}))

    def test_broken_spec_is_refused(self):
        sp = self.spec(tasks="- [ ] T1 Count rings\n  _Requirements: R7.7_\n")
        msg = self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T1"])})
        self.assertIn("fails tools/spec/trace_check.py", msg)
        self.assertIn("R7.7", msg)

    def test_claim_is_written_only_when_every_gate_passes(self):
        sp = self.spec()
        self.assertIn("MemAvailable", self.check({"scriptPath": LANE, "args": args(spec=sp, tasks=["T1"])},
                                                 avail_mib=1000))
        self.assertFalse((self.root / g.CLAIMS).exists())
        # a replay does not re-run the spec gate (its tasks were claimed at the first launch)
        self.assertIsNone(self.check({"scriptPath": LANE, "resumeFromRunId": "wf_x",
                                      "args": args(spec=sp, tasks=["T3"])}))

    # --- S309 T7: one UI kit lane per wave ---------------------------------------------------------------------------

    KIT = "AA-900: Tabs v2 in frontend/app/_kit/core, then kit sync"

    def kit_check(self, now: float, **kw) -> str | None:
        proc = self.root / "proc"
        proc.mkdir(exist_ok=True)
        (proc / "meminfo").write_text(f"MemAvailable: {8000 * 1024} kB\n")
        tool_input = {"scriptPath": LANE, "args": args(**kw)}
        if "resumeFromRunId" in kw:
            tool_input["resumeFromRunId"] = kw.pop("resumeFromRunId")
            tool_input["args"] = args(**kw)
        return g.check(tool_input, self.root, proc, now=now)

    def test_goal_words_that_mark_a_kit_lane(self):
        for goal in ("AA-900: frontend/app/_kit/core/Tabs.tsx", "AA-900: the UI kit money rules", "kit core a11y",
                     "AA-900: ui-kit tokens"):
            self.assertTrue(g.touches_kit({"goal": goal}), goal)
        for goal in ("AA-900: Booking hotels table", "AA-900: toolkit docs", "AA-900: kitchen sink"):
            self.assertFalse(g.touches_kit({"goal": goal}), goal)

    def test_second_kit_lane_is_refused_while_the_first_runs(self):
        t0 = 1_800_000_000.0
        self.assertIsNone(self.kit_check(t0, key="l17-tabs", goal=self.KIT))
        rec = json.loads((self.root / g.KIT_LANES).read_text())
        self.assertEqual(rec["S271"]["l17-tabs"]["at"], t0)
        # just started, no worktree yet: still running
        msg = self.kit_check(t0 + 600, key="l18-money", goal="AA-900: UI kit money display")
        self.assertIn("another kit lane of S271 is still running: lane l17-tabs (started 10 min ago)", msg)
        self.assertIn("ONE lane per wave", msg)
        # a lane that does not touch the kit is not affected
        self.assertIsNone(self.kit_check(t0 + 600, key="l19-hotels", goal="AA-900: Booking hotels table"))
        # its worktree keeps it running past the fresh window; once the worktree is gone the next kit lane may go
        wt = self.root / ".tmp-session/wt/s271-l17-tabs-cis"
        wt.mkdir(parents=True)
        msg = self.kit_check(t0 + 5 * 3600, key="l18-money", goal="AA-900: UI kit money display")
        self.assertIn("lane l17-tabs (worktree s271-l17-tabs-cis)", msg)
        wt.rmdir()
        self.assertIsNone(self.kit_check(t0 + 5 * 3600, key="l18-money", goal="AA-900: UI kit money display"))

    def test_kit_skip_same_key_replay_and_other_session(self):
        t0 = 1_800_000_000.0
        self.assertIsNone(self.kit_check(t0, key="l17-tabs", goal=self.KIT))
        self.assertIsNone(self.kit_check(t0 + 60, key="l17-tabs", goal=self.KIT, resume=True))
        self.assertIsNone(self.kit_check(t0 + 60, key="l18-money", goal=self.KIT, resumeFromRunId="wf_x"))
        self.assertIsNone(self.kit_check(t0 + 60, key="l18-money", goal=self.KIT,
                                         kit_parallel="skip: disjoint components, tech lead ok"))
        self.assertIn("kit skip l18-money", (self.root / g.HITS_LOG).read_text())
        self.assertIsNotNone(self.kit_check(t0 + 60, key="l20-fields", goal=self.KIT, kit_parallel="skip:"))
        # another session's kit lane does not count
        self.plan({"session": "S272", "issues": [{"id": "AA-900", "session": "S272"}]})
        self.assertIsNone(self.kit_check(t0 + 60, key="l1-kit", session="S272", goal=self.KIT))

    def test_kit_worktree_of_a_lane_started_before_the_gate_counts(self):
        (self.root / ".tmp-session/wt/s271-l17-kit-tabs-callout-cis").mkdir(parents=True)
        (self.root / ".tmp-session/wt/s270-l3-kit-old-cis").mkdir(parents=True)
        msg = self.kit_check(1_800_000_000.0, key="l18-money", goal=self.KIT)
        self.assertIn("worktree s271-l17-kit-tabs-callout-cis", msg)
        self.assertNotIn("s270", msg)

    def test_kit_lane_is_recorded_only_when_every_gate_passes(self):
        proc = self.root / "proc"
        proc.mkdir(exist_ok=True)
        (proc / "meminfo").write_text(f"MemAvailable: {1000 * 1024} kB\n")
        self.assertIn("MemAvailable", g.check({"scriptPath": LANE, "args": args(goal=self.KIT)}, self.root, proc,
                                              now=1.0))
        self.assertFalse((self.root / g.KIT_LANES).exists())

    def test_hook_exit_codes(self):
        env = dict(os.environ, CLAUDE_PROJECT_DIR=str(self.root))
        sh = HERE / "lane-start-guard.sh"
        self.assertTrue(os.access(sh, os.X_OK))

        def run(payload: str) -> int:
            return subprocess.run([str(sh)], input=payload, text=True, capture_output=True, env=env,
                                  timeout=30).returncode

        # Exit 0 on a launch that is not gated (a lane launch would also read the real /proc memory here).
        self.assertEqual(run(json.dumps({"tool_name": "Workflow", "tool_input": {"scriptPath": "/x/review.js",
                                                                                 "args": args()}})), 0)
        self.assertEqual(run(json.dumps({"tool_name": "Workflow", "tool_input": {"scriptPath": LANE,
                                                                                 "args": "{}"}})), 2)
        self.assertEqual(run("not json"), 0)


if __name__ == "__main__":
    unittest.main()
