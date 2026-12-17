"""Tests for lane_start_guard.py (AA-1024 G12). Run: python3 .claude/hooks/test_lane_start_guard.py"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lane_start_guard as g  # noqa: E402

LANE = "/home/someone/projects/AA-Ecosys/tools/workflows/lane.js"


def args(**kw) -> dict:
    base = {"key": "l1-demo", "goal": "AA-900: build the demo slice", "session": "S271", "date": "07/11/2026",
            "tier": "M", "budget": 8}
    base.update(kw)
    return base


class LaneStartGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs/backlog/tracker").mkdir(parents=True)
        # Gate 8 (lane cap) has its own tests below; these launch many lanes in one temporary root.
        cap = unittest.mock.patch.object(g, "LANE_MAX_HEAVY", 99)
        cap.start()
        self.addCleanup(cap.stop)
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
        self.assertIsNone(self.check({"scriptPath": LANE, "args": json.dumps(args(key="l2-a"))}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l3-a", goal="AA-741 part 2")}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l4-a", goal="AA-1099 not in the tracker")}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l5-a", goal="no issue id: docs sweep")}))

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

    def test_lane_without_tier_or_budget_is_refused(self):
        # AA-1425 slice I, gate 11
        no_tier = {k: v for k, v in args().items() if k != "tier"}
        self.assertIn("lack a tier", self.check({"scriptPath": LANE, "args": no_tier}))
        self.assertIn("lack a tier", self.check({"scriptPath": LANE, "args": args(tier="XL")}))
        self.assertIn("lack a tier", self.check({"scriptPath": LANE, "args": args(tier="m")}))
        no_budget = {k: v for k, v in args().items() if k != "budget"}
        self.assertIn("lack a budget", self.check({"scriptPath": LANE, "args": no_budget}))
        for budget in (0, -2, "8", "8M", 8_000_000, True):
            with self.subTest(budget=budget):
                self.assertIn("lack a budget", self.check({"scriptPath": LANE, "args": args(budget=budget)}))
        for key, tier in (("l2-xs", "XS"), ("l3-s", "S"), ("l4-l", "L")):
            self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key=key, tier=tier, budget=2.5)}))
        # a JSON-encoded args object is checked the same way
        self.assertIn("lack a tier", self.check({"scriptPath": LANE, "args": json.dumps(no_tier)}))

    def test_review_model_weaker_than_the_tier_is_refused(self):
        msg = self.check({"scriptPath": LANE, "args": args(models={"review": "haiku"})})
        self.assertIn("weaker than tier M", msg)
        msg = self.check({"scriptPath": LANE, "args": args(tier="L", models={"review": "sonnet"})})
        self.assertIn("weaker than tier L", msg)
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l2", models={"review": "sonnet"})}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l3", tier="L", models={"review": "opus"})}))
        self.assertIsNone(self.check({"scriptPath": LANE, "args": args(key="l4", tier="S", models={"review": "opus"})}))

    def test_replay_of_a_lane_without_tier_passes(self):
        no_tier = {k: v for k, v in args().items() if k not in ("tier", "budget")}
        self.assertIsNone(self.check({"scriptPath": LANE, "args": no_tier, "resumeFromRunId": "wf_old"}))

    def test_other_workflows_need_no_tier(self):
        self.assertIsNone(self.check({"scriptPath": "/ws/tools/workflows/research.js", "args": {"topic": "x"}}))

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
        # the same lane relaunching (resume, its worktree is there) still passes; an absolute spec path works too
        (self.root / ".tmp-session/wt/s271-l1-demo-root").mkdir(parents=True)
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

    def test_a_finished_kit_lane_whose_worktree_is_gone_stops_blocking_at_once(self):
        # S313: a lane whose PR had merged still blocked the next one for the rest of the 2 h window
        t0 = 1_800_000_000.0
        self.assertIsNone(self.kit_check(t0, key="l17-tabs", goal=self.KIT))
        detail = self.root / ".tmp-session/S271/lane-l17-tabs-detail.json"
        detail.parent.mkdir(parents=True, exist_ok=True)
        detail.write_text("{}")
        os.utime(detail, (t0 - 60, t0 - 60))  # of an earlier run of the same key: no proof
        self.assertIn("l17-tabs", self.kit_check(t0 + 600, key="l18-money", goal=self.KIT) or "")
        os.utime(detail, (t0 + 300, t0 + 300))
        wt = self.root / ".tmp-session/wt/s271-l17-tabs-cis"
        wt.mkdir(parents=True)  # finished, PR not merged yet: the worktree still blocks
        self.assertIn("worktree", self.kit_check(t0 + 600, key="l18-money", goal=self.KIT) or "")
        wt.rmdir()
        self.assertIsNone(self.kit_check(t0 + 600, key="l18-money", goal=self.KIT))

    def test_kit_skip_same_key_replay_and_other_session(self):
        t0 = 1_800_000_000.0
        self.assertIsNone(self.kit_check(t0, key="l17-tabs", goal=self.KIT))
        wt = self.root / ".tmp-session/wt/s271-l17-tabs-cis"
        wt.mkdir(parents=True)
        self.assertIsNone(self.kit_check(t0 + 60, key="l17-tabs", goal=self.KIT, resume=True))
        wt.rmdir()
        self.assertIsNone(self.kit_check(t0 + 60, key="l18-money", goal=self.KIT, resumeFromRunId="wf_x"))
        self.assertIsNone(self.kit_check(t0 + 60, key="l19-money", goal=self.KIT,
                                         kit_parallel="skip: disjoint components, tech lead ok"))
        self.assertIn("kit skip l19-money", (self.root / g.HITS_LOG).read_text())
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


class S310LaneGateTest(unittest.TestCase):
    """S310 hook test repros: H5 (plan_gate skip skipped every gate), H6 (no cap on live lanes), M14 (lane.js copies
    and later issue ids passed ungated), C13 (negated kit mentions made a kit lane). Each failed before the fix."""

    T0 = 1_800_000_000.0

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "docs/backlog/tracker").mkdir(parents=True)
        (self.root / g.PLAN).write_text(json.dumps({"session": "S271", "issues": [
            {"id": "AA-900", "session": "S271"}, {"id": "AA-1024", "session": "≥10/11"},
            {"id": "AA-950", "session": "S271"}, {"id": "AA-940", "session": "S270"},
            {"id": "AA-930", "session": "parked (owner session)"}]}), encoding="utf-8")
        self.proc = self.root / "proc"
        self.proc.mkdir()
        self.mem(8000)

    def tearDown(self):
        self.tmp.cleanup()

    def mem(self, mib: int) -> None:
        (self.proc / "meminfo").write_text(f"MemAvailable: {mib * 1024} kB\n")

    def launch(self, now: float | None = None, hook: dict | None = None, script: str = LANE, **kw) -> str | None:
        return g.check({"scriptPath": script, "args": args(**kw)}, self.root, self.proc,
                       now=self.T0 if now is None else now, hook=hook)

    def log(self) -> str:
        p = self.root / g.HITS_LOG
        return p.read_text(encoding="utf-8") if p.exists() else ""

    # --- H5 ----------------------------------------------------------------------------------------------------
    def test_plan_skip_still_runs_the_worktree_gate(self):
        (self.root / ".tmp-session/wt/s271-l1-demo-cis").mkdir(parents=True)
        msg = self.launch(plan_gate="skip: hotfix")
        self.assertIn("already exist", msg)
        self.assertIsNone(self.launch(plan_gate="skip: hotfix", resume=True))
        self.assertIn("skipped gates 2-3", self.log())

    def test_plan_skip_still_runs_the_ram_gate(self):
        self.mem(3000)
        self.assertIn("MemAvailable is 3000 MiB", self.launch(plan_gate="skip: hotfix"))

    def test_plan_skip_still_passes_a_stale_plan(self):
        (self.root / g.PLAN).write_text(json.dumps({"session": "S270", "issues": []}), encoding="utf-8")
        self.assertIsNone(self.launch(plan_gate="skip: prod hotfix"))

    # --- S313: gates 9 and 10, and the args a script never reads -------------------------------------------------
    def test_second_copy_of_a_running_lane_is_refused(self):
        # S288: a browser lane has no worktree, so gate 5 did not see its first copy
        self.assertIsNone(self.launch(key="l1-uat"))
        msg = self.launch(self.T0 + 600, key="l1-uat")
        self.assertIn("lane S271/l1-uat was started 10 min ago and its workflow run has not ended", msg)
        self.assertIsNotNone(self.launch(self.T0 + 600, key="l1-uat", resume=True))  # no worktree to resume from
        self.assertIsNotNone(self.launch(self.T0 + 600, key="l1-uat", rerun_gate="skip:"))
        self.assertIsNone(self.launch(self.T0 + 600, key="l1-uat", rerun_gate="skip: Claude Code crashed"))
        self.assertIn("rerun skip S271/l1-uat: skip: Claude Code crashed", self.log())
        # the same key in another session is another lane; a replay continues the run
        (self.root / g.PLAN).write_text(json.dumps({"session": "S272", "issues": []}), encoding="utf-8")
        self.assertIsNone(self.launch(self.T0 + 600, key="l1-uat", session="S272"))
        self.assertIsNone(g.check({"scriptPath": LANE, "args": args(key="l1-uat"), "resumeFromRunId": "wf_x"},
                                  self.root, self.proc, now=self.T0 + 700))

    def test_a_lane_relaunches_once_its_run_ended_or_expired(self):
        wf = self.root / "proj" / "sess-1" / "workflows"
        wf.mkdir(parents=True)
        hook = {"transcript_path": str(self.root / "proj" / "sess-1.jsonl")}
        now = time.time()
        self.assertIsNone(self.launch(now, hook, key="l1-uat"))
        self.assertIsNotNone(self.launch(now + 5, hook, key="l1-uat"))
        (wf / "wf_1.json").write_text(json.dumps({"status": "failed", "startTime": int((now + 1) * 1000),
                                                  "args": {"key": "l1-uat", "session": "S271"}}), encoding="utf-8")
        self.assertIsNone(self.launch(now + 10, hook, key="l1-uat"))
        self.assertIsNone(self.launch(now + 10 + g.LANE_TTL_HOURS * 3600, {}, key="l1-uat"))

    def test_resume_of_a_lane_with_a_worktree_passes_and_is_logged(self):
        self.assertIsNone(self.launch(key="l1-a"))
        (self.root / ".tmp-session/wt/s271-l1-a-cis").mkdir(parents=True)
        self.assertIsNone(self.launch(self.T0 + 600, key="l1-a", resume=True))
        self.assertIn("lane S271/l1-a resumed while its earlier run has no end on record", self.log())

    def test_second_lane_on_a_repo_must_say_what_is_not_its_work(self):
        infra = "AA-900: AA-CIS-Infra retention variables"
        self.assertIsNone(self.launch(key="l1-a", goal=infra))
        msg = self.launch(key="l2-b", goal="AA-900: Infra repo, go-live variables")
        self.assertIn("lane l2-b works on the same repo as 1 running lane(s) of S271: l1-a (infra: AA-900", msg)
        self.assertIn("add not_mine to args", msg)
        self.assertIsNotNone(self.launch(key="l2-b", repos=["Infra"], not_mine="  "))
        self.assertIsNone(self.launch(key="l2-b", goal="AA-900: Infra repo, go-live variables",
                                      not_mine="held by other lanes: l1-a = the retention variables"))

    def test_lanes_on_other_repos_need_no_not_mine(self):
        self.assertIsNone(self.launch(key="l1-a", goal="AA-900: AA-CIS-Infra variables, as CIS reads them"))
        self.assertIsNone(self.launch(key="l2-b", goal="AA-900: AA-CIS-App setting, see AA-CIS-Infra", repos=["cis"]))

    def test_worktrees_of_a_lane_tell_its_repos(self):
        # l1 names two repos but its worktree shows it works in Booking only
        self.assertIsNone(self.launch(key="l1-a", goal="AA-900: AA-Booking route, AA-Partner reads it"))
        (self.root / ".tmp-session/wt/s271-l1-a-booking-mig").mkdir(parents=True)
        self.assertEqual(g.LANE_MAX_HEAVY, 2)
        self.assertIsNone(self.launch(key="l2-b", goal="AA-900: AA-Partner page"))
        self.assertIn("l1-a (booking:", self.launch(key="l3-c", goal="AA-900: AA-Booking page"))

    def test_args_for_a_script_that_never_reads_them_are_refused(self):
        wave = self.root / "wave2.js"
        wave.write_text("// pass args to pick one lane\nexport const meta = { name: 'wave2' }\n"
                        "await agent('lane l3', { url: 'https://example.test/x' })\n")
        call = {"scriptPath": str(wave), "args": {"key": "l3"}}
        msg = g.check(call, self.root, self.proc)
        self.assertIn("never reads `args`", msg)
        self.assertIsNotNone(g.check(dict(call, scriptPath="wave2.js"), self.root, self.proc))  # relative to the root
        for passes in ({"scriptPath": str(wave)}, dict(call, args={}), dict(call, resumeFromRunId="wf_x"),
                       dict(call, scriptPath=str(self.root / "gone.js"))):
            self.assertIsNone(g.check(passes, self.root, self.proc), passes)
        wave.write_text("export const meta = { name: 'wave2' }\nconst only = args.key\n")
        self.assertIsNone(g.check(call, self.root, self.proc))
        # the lane template reads args
        real = HERE.parents[1] / "tools/workflows/lane.js"
        self.assertIsNone(g._args_ignored({"scriptPath": str(real), "args": args()}, self.root, "/"))

    # --- H6 ----------------------------------------------------------------------------------------------------
    def test_third_heavy_lane_is_refused(self):
        self.assertEqual(g.LANE_MAX_HEAVY, 2)
        self.assertIsNone(self.launch(key="l1-a"))
        self.assertIsNone(self.launch(self.T0 + 60, key="l2-b"))
        msg = self.launch(self.T0 + 120, key="l3-c")
        self.assertIn("2 heavy lanes already run: S271/l1-a (started 2 min ago), S271/l2-b (started 1 min ago)", msg)
        self.assertIn("at most 2 heavy lanes", msg)
        self.assertIn('lane_cap: "skip: <reason>"', msg)
        self.assertNotIn("S271/l3-c", json.loads((self.root / g.LANES).read_text()))  # a refusal registers nothing
        # the same lane relaunching (resume) is not counted against itself
        (self.root / ".tmp-session/wt/s271-l2-b-cis").mkdir(parents=True)
        self.assertIsNone(self.launch(self.T0 + 180, key="l2-b", resume=True))

    def test_light_lane_and_logged_override(self):
        self.launch(key="l1-a")
        self.launch(key="l2-b")
        self.assertIsNone(self.launch(key="l3-docs", heavy="no: docs only, no build or test"))
        self.assertIn("light lane l3-docs, not counted in the cap: no: docs only, no build or test", self.log())
        self.assertFalse(json.loads((self.root / g.LANES).read_text())["S271/l3-docs"]["heavy"])
        self.assertIsNotNone(self.launch(key="l4-c", lane_cap="skip:"))
        self.assertIsNone(self.launch(key="l4-c", lane_cap="skip: tiny lane, tech lead ok"))
        self.assertIn("lane cap skip l4-c with 2 heavy lanes live", self.log())
        self.assertIn("tiny lane, tech lead ok", self.log())

    def test_light_lane_needs_a_reason(self):
        """S310 review: a bare heavy: false was a second, reasonless way around the cap."""
        self.launch(key="l1-a")
        self.launch(key="l2-b")
        for heavy in (False, "no", "no:", "no:  ", "false", 0):
            msg = self.launch(key="l3-docs", heavy=heavy)
            self.assertIn("2 heavy lanes already run", msg, heavy)
            self.assertIn('heavy: "no: <reason>"', msg)
        self.assertNotIn("light lane", self.log())
        self.assertNotIn("S271/l3-docs", json.loads((self.root / g.LANES).read_text()))

    def test_lanes_of_another_session_count(self):
        self.launch(key="l1-a")
        self.launch(key="l2-b")
        (self.root / g.PLAN).write_text(json.dumps({"session": "S272", "issues": []}), encoding="utf-8")
        self.assertIn("2 heavy lanes already run", self.launch(key="l1-a", session="S272"))

    def test_a_lane_stops_counting_after_the_ttl(self):
        self.launch(key="l1-a")
        self.launch(key="l2-b")
        self.assertIsNone(self.launch(self.T0 + g.LANE_TTL_HOURS * 3600 + 1, key="l3-c"))

    def test_a_lane_stops_counting_when_its_workflow_run_ended(self):
        wf = self.root / "proj" / "sess-1" / "workflows"
        wf.mkdir(parents=True)
        hook = {"transcript_path": str(self.root / "proj" / "sess-1.jsonl")}
        now = time.time()  # the run file's mtime is real time
        self.launch(now, hook, key="l1-a")
        self.launch(now, hook, key="l2-b")
        self.assertIsNotNone(self.launch(now + 5, hook, key="l3-c"))
        run = {"runId": "wf_1", "status": "completed", "startTime": int((now + 2) * 1000),
               "args": {"key": "l1-a", "session": "S271", "goal": "x"}}
        (wf / "wf_1.json").write_text(json.dumps(run), encoding="utf-8")
        # a run of the same key that started before this registration does not end it
        old = dict(run, runId="wf_0", startTime=int((now - 3600) * 1000), args={"key": "l2-b", "session": "S271"})
        (wf / "wf_0.json").write_text(json.dumps(old), encoding="utf-8")
        self.assertIsNone(self.launch(now + 10, hook, key="l3-c"))
        self.assertEqual(sorted(json.loads((self.root / g.LANES).read_text())), ["S271/l2-b", "S271/l3-c"])

    def test_concurrent_launches_take_one_free_slot(self):
        self.launch(key="l1-a")
        results: list[str | None] = []
        lock = threading.Lock()

        def go(k: str) -> None:
            r = self.launch(key=k)
            with lock:
                results.append(r)

        threads = [threading.Thread(target=go, args=(f"l{i}-x",)) for i in range(2, 6)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(sum(r is None for r in results), 1, results)

    def test_a_broken_registry_does_not_block(self):
        (self.root / ".tmp-session").mkdir(exist_ok=True)
        (self.root / g.LANES).write_text("[not a registry", encoding="utf-8")
        self.assertIsNone(self.launch(key="l1-a"))

    # --- M14 ---------------------------------------------------------------------------------------------------
    def test_lane_script_copies_are_gated(self):
        for sp in (str(self.root / ".tmp-session/S271/lane2.js"), LANE + " ", " " + LANE, "lane.js",
                   "C:\\x\\tools\\workflows\\lane.js"):
            self.assertTrue(g.is_lane({"scriptPath": sp}), sp)
        for sp in ("/x/tools/workflows/review.js", "/x/lanes/review.js", "/x/planes.js", ""):
            self.assertFalse(g.is_lane({"scriptPath": sp}), sp)
        (self.root / g.PLAN).write_text(json.dumps({"session": "S270", "issues": []}), encoding="utf-8")
        self.assertIn("not on this session", self.launch(script=str(self.root / ".tmp-session/S271/lane2.js")))

    def test_lane_issues_are_checked_and_context_ids_only_warned(self):
        """The first id and args.issues are the lane's issues; other ids in the goal are context (S310 review)."""
        self.assertIn("AA-1024 is slotted for '≥10/11'", self.launch(goal="AA-1024 then AA-900 fix"))
        msg = self.launch(goal="AA-900 then AA-1024 fix", issues=["AA-1024"])
        self.assertIn("AA-1024 is slotted for '≥10/11'", msg)
        self.assertIsNone(self.launch(key="l2-b", goal="AA-900 then AA-1099 fix", issues=["AA-950", " AA-1099 "]))
        self.assertIn("args.issues must be a list", self.launch(key="l3-c", goal="AA-900", issues="AA-950"))
        self.assertIn("args.issues must be a list", self.launch(key="l3-c", goal="AA-900", issues=["950"]))

    def test_context_issue_ids_in_the_goal_do_not_refuse(self):
        """Regression: real S310 goal shapes that cite an issue of an earlier slot or a parked one for context."""
        goals = {
            "l8-retention": "AA-950 (High; tech lead yes S270): retention runs stop at twice the previous run's count. "
                            "Read the issue first. Follows the retention batch of AA-940 (last session).",
            "l4-drills": "AA-900 (S270 decision D3): prepare the drills of the core runbooks on Dev; the drill table "
                         "reuses the generated table of AA-940 and leaves AA-930 (parked) and AA-1024 (at go-live).",
        }
        for key, goal in goals.items():
            self.assertIsNone(self.launch(key=key, goal=goal), key)
        log = self.log()
        self.assertIn('"rule": "LANE-WARN"', log)
        self.assertIn("goal cites AA-940 (slot 'S270', not S271) as context", log)
        self.assertIn("goal cites AA-930", log)

    # --- C13 ---------------------------------------------------------------------------------------------------
    def test_negated_kit_mentions_are_not_kit_work(self):
        for goal in ("AA-900: Booking adoption, no kit core edit (kit core frozen)", "AA-900: without UI kit changes",
                     "AA-900: not the kit core", "AA-900: tables; kit core is frozen this wave"):
            self.assertFalse(g.touches_kit({"goal": goal}), goal)
        for goal in ("AA-900: tokens in frontend/ui/core", "AA-900: kit sync to Booking",
                     "AA-900: kit core Tabs, no copy",
                     # S310 review: a negation or "frozen" that is not right at the mention keeps it kit work
                     "AA-1300: no new tokens, kit core Tabs", "AA-1300 do not skip: kit core Tabs rewrite",
                     "AA-1300: not only docs, kit core Callout", "AA-1240: no new deps, kit core Tabs",
                     "AA-1240: not urgent; UI kit Callout", "AA-1240 fix without delay: kit core Tabs",
                     "AA-1240: kit core frozen-columns table", "AA-1240: kit core: frozen-state Tabs fix",
                     "AA-1240: no edits outside kit core", "AA-1240: never mind the docs\nkit core Tabs"):
            self.assertTrue(g.touches_kit({"goal": goal}), goal)
        self.assertTrue(g.touches_kit({"goal": "AA-900: no kit core edit", "kit": True}))
        self.assertFalse(g.touches_kit({"goal": "AA-900: kit core Tabs", "kit": False}))
        for goal in ("AA-900: no UI kit core change", "AA-900: never any kit core edit", "AA-900: kit core stays frozen"):
            self.assertFalse(g.touches_kit({"goal": goal}), goal)

    def test_kit_words_not_taken_for_a_kit_lane_are_logged(self):
        self.assertIsNone(self.launch(key="l1-a", goal="AA-900: kit core Tabs", kit=False))
        self.assertIsNone(self.launch(key="l2-b", goal="AA-900: no kit core edit"))
        self.assertIsNone(self.launch(key="l3-c", goal="AA-900: plain backend", heavy="no: docs only"))
        log = self.log()
        self.assertIn("lane l1-a not taken for a kit lane although its goal names the kit (kit: false in args)", log)
        self.assertIn("lane l2-b not taken for a kit lane although its goal names the kit (every kit mention negated)",
                      log)
        self.assertNotIn("lane l3-c not taken", log)


if __name__ == "__main__":
    unittest.main()
