"""Tests for stop_checklist.py and its part in stop_dispatch.py (AA-1420). Run: python3 .claude/hooks/test_stop_checklist.py

Temp transcripts and checklists with invented text; no network, no AWS.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stop_checklist as sc  # noqa: E402


def iso(t: float) -> str:
    return datetime.fromtimestamp(t, tz=timezone.utc).isoformat().replace("+00:00", "Z")


def prompt(t: float, text: str = "go on with lane l2") -> dict:
    return {"type": "user", "timestamp": iso(t), "message": {"role": "user", "content": text}}


def tool(t: float, name: str, **inp) -> dict:
    return {"type": "assistant", "timestamp": iso(t),
            "message": {"content": [{"type": "tool_use", "name": name, "input": inp}]}}


def result(t: float) -> dict:
    return {"type": "user", "timestamp": iso(t),
            "message": {"content": [{"type": "tool_result", "tool_use_id": "x", "content": "ok"}]}}


def say(t: float, text: str = "Done: lane l2 merged.") -> dict:
    return {"type": "assistant", "timestamp": iso(t), "message": {"content": [{"type": "text", "text": text}]}}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / ".tmp-session").mkdir()
        self.checklist = self.root / ".tmp-session" / "S998-checklist.md"
        self.checklist.write_text("# S998\n- [x] start\n", encoding="utf-8")
        self.now = time.time()

    def tearDown(self):
        self.tmp.cleanup()

    def transcript(self, rows: list[dict]) -> str:
        p = self.root / "t.jsonl"
        p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        return str(p)

    def touch_checklist(self, t: float) -> None:
        os.utime(self.checklist, (t, t))


class TurnWorkTest(Base):
    def test_counts_steps_after_the_last_prompt_only(self):
        t = self.now - 100
        rows = [prompt(t - 50, "old prompt"), tool(t - 40, "Edit", file_path="/x/a.py"), result(t - 39),
                prompt(t), tool(t + 1, "Edit", file_path="/x/b.py"), result(t + 2),
                tool(t + 3, "Bash", command="git -C /w commit -m 'feat: x'"), result(t + 4),
                tool(t + 5, "Bash", command="git status"), result(t + 6),
                tool(t + 7, "Workflow", script="x"), result(t + 8), say(t + 9)]
        started, steps = sc.turn_work(Path(self.transcript(rows)))
        self.assertAlmostEqual(started, t, places=3)
        self.assertEqual(steps, 3)

    def test_state_moving_bash_commands(self):
        t = self.now
        for cmd, want in (("python3 tools/github/ship_merge.py root#1", 1), ("gh pr create --title x", 1),
                          ("terraform plan", 1), ("curl -s https://api-cis.lumiguides.it.com/health", 1),
                          ("git worktree add /w -b b origin/main", 1), ("git log --oneline", 0),
                          ("grep -n commit README.md", 0), ("pytest -q tests/unit/test_x.py", 0)):
            rows = [prompt(t), tool(t + 1, "Bash", command=cmd), result(t + 2)]
            self.assertEqual(sc.turn_work(Path(self.transcript(rows)))[1], want, cmd)

    def test_meta_sidechain_and_tool_results_are_not_prompts(self):
        t = self.now
        rows = [prompt(t), tool(t + 1, "Edit", file_path="/x"),
                {"type": "user", "isMeta": True, "timestamp": iso(t + 2), "message": {"content": "caveat"}},
                {**prompt(t + 3, "subagent brief"), "isSidechain": True}, result(t + 4)]
        started, steps = sc.turn_work(Path(self.transcript(rows)))
        self.assertAlmostEqual(started, t, places=3)
        self.assertEqual(steps, 1)

    def test_unreadable_or_promptless_transcripts(self):
        self.assertEqual(sc.turn_work(self.root / "missing.jsonl"), (None, 0))
        self.assertEqual(sc.turn_work(Path(self.transcript([tool(self.now, "Edit", file_path="/x")]))), (None, 0))


class CheckTest(Base):
    def data(self, rows, **extra) -> dict:
        return {"hook_event_name": "Stop", "transcript_path": self.transcript(rows), **extra}

    def test_reminds_when_the_turn_did_work_and_the_checklist_is_older(self):
        t = self.now - 60
        self.touch_checklist(t - 30)
        text = sc.check(self.data([prompt(t), tool(t + 1, "Write", file_path="/x"), say(t + 2)]), self.checklist)
        self.assertIn("S998-checklist.md was not updated in this turn, which did 1 step(s)", text)
        self.assertIn("Reminder once per turn", text)

    def test_quiet_cases(self):
        t = self.now - 60
        rows = [prompt(t), tool(t + 1, "Edit", file_path="/x"), say(t + 2)]
        self.touch_checklist(t + 5)  # updated during the turn
        self.assertIsNone(sc.check(self.data(rows), self.checklist))
        self.touch_checklist(t - 30)
        self.assertIsNone(sc.check(self.data(rows, stop_hook_active=True), self.checklist))
        self.assertIsNone(sc.check(self.data(rows, hook_event_name="SubagentStop"), self.checklist))
        self.assertIsNone(sc.check(self.data(rows), None), "no checklist of the last 24 h: no AA session")
        self.assertIsNone(sc.check(self.data([prompt(t), say(t + 1)]), self.checklist), "a turn with no step")
        self.assertIsNone(sc.check({"hook_event_name": "Stop"}, self.checklist), "no transcript")


class DispatcherTest(Base):
    def run_dispatch(self, data: dict, mode: str) -> tuple[int, str]:
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.root), "AA_SYNC_HOOKS": mode,
               "AA_SYNC_HOOKLOG": str(self.root / "log.jsonl"), "AA_SYNC_STATE_DIR": str(self.root / "state")}
        res = subprocess.run(["bash", str(HERE / "stop-dispatch.sh")], input=json.dumps(data), capture_output=True,
                             text=True, env=env, timeout=30, check=False)
        return res.returncode, res.stderr

    def test_warn_mode_refuses_the_stop_once_log_mode_only_logs(self):
        t = self.now - 60
        self.touch_checklist(t - 30)
        rows = [prompt(t), tool(t + 1, "Edit", file_path="/x/a.py"), say(t + 2, "Lane l2 is merged and live.")]
        data = {"session_id": "s", "hook_event_name": "Stop", "transcript_path": self.transcript(rows)}
        code, err = self.run_dispatch(data, "warn")
        self.assertEqual(code, 2)
        self.assertIn("S998-checklist.md was not updated", err)
        self.assertEqual(self.run_dispatch({**data, "stop_hook_active": True}, "warn"), (0, ""))
        self.assertEqual(self.run_dispatch(data, "log"), (0, ""))
        self.assertEqual(self.run_dispatch(data, "off"), (0, ""))
        log = [json.loads(line) for line in (self.root / "log.jsonl").read_text().splitlines()]
        self.assertEqual([r.get("checklist") for r in log], ["remind", "none", "remind"])


if __name__ == "__main__":
    unittest.main()
