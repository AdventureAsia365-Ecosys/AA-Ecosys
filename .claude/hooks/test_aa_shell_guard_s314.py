"""Tests for PIPE-2 of aa_shell_guard.py (AA-1425 slice I, S314): a background command whose exit code is not the ship
step's. Invented names only; nothing in a command string is ever run.
Run: python3 .claude/hooks/test_aa_shell_guard_s314.py   (root CI: Docs lint, "Claude hook tests")
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aa_shell_guard as g  # noqa: E402

NO_PROC = Path("/nonexistent-proc")  # memory unreadable: RAM-1 stays quiet
WAVE = "python3 tools/github/ship_wave.py 'cis#901' root#55 --wait-deploy"
LOG = ".tmp-session/S900/ship-demo.log"


class Pipe2Test(unittest.TestCase):
    def rule(self, cmd: str, background: bool = True) -> str | None:
        r = g.check(cmd, proc=NO_PROC, background=background)
        return r.rule if r else None

    def test_hidden_exit_codes_are_refused_in_the_background(self):
        for cmd in (f"{WAVE} > {LOG} 2>&1; tail -30 {LOG}",
                    f"{WAVE} 2>&1 | tail -40",
                    f"{WAVE} 2>&1 | tee {LOG}",
                    "python3 tools/github/ship_merge.py root#55 || echo merge-failed",
                    f"cd /home/someone/ws && {WAVE} > {LOG} 2>&1\ntail -5 {LOG}",
                    f'bash -c "{WAVE} > {LOG} 2>&1; tail {LOG}"',
                    f"{WAVE} > {LOG} 2>&1; rc=$?; tail {LOG}"):  # status kept but never returned
            with self.subTest(cmd=cmd):
                self.assertEqual(self.rule(cmd), "PIPE-2")

    def test_the_step_deciding_the_exit_passes(self):
        for cmd in (f"{WAVE} > {LOG} 2>&1",
                    f"cd /home/someone/ws && {WAVE} > {LOG} 2>&1",
                    f"set -o pipefail; {WAVE} 2>&1 | tail -40",
                    f'bash -o pipefail -c "{WAVE} 2>&1 | tail -40"',
                    f"{WAVE} > {LOG} 2>&1; rc=$?; tail -20 {LOG}; exit $rc",
                    f"{WAVE} > {LOG} 2>&1 && tail -20 {LOG}",
                    f"tail -40 {LOG}; python3 tools/github/ship_status.py --logs {LOG}",
                    "sleep 600; gh pr checks 55 -R some-org/some-repo"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.rule(cmd))

    def test_foreground_commands_are_left_to_pipe1(self):
        self.assertIsNone(self.rule(f"{WAVE} 2>&1 | tail -40", background=False))
        self.assertIsNone(self.rule(f"{WAVE} > {LOG} 2>&1; tail -30 {LOG}", background=False))

    def test_message_and_fix(self):
        r = g.check(f"{WAVE} > {LOG} 2>&1; tail -30 {LOG}", proc=NO_PROC, background=True)
        self.assertIn("followed by `; tail ...`", r.detail)
        self.assertIn("ship_status.py", g.FIX["PIPE-2"])
        self.assertIn("PIPE-2", g.RULE_IDS)

    def test_hook_reads_run_in_background(self):
        payload = {"session_id": "s", "hook_event_name": "PreToolUse", "cwd": "/", "tool_name": "Bash",
                   "tool_input": {"command": f"{WAVE} > {LOG} 2>&1; tail -30 {LOG}", "run_in_background": True}}
        env = {**os.environ, "CLAUDE_PROJECT_DIR": str(HERE.parents[1])}
        r = subprocess.run([sys.executable, str(HERE / "aa_shell_guard.py")], input=json.dumps(payload),
                           capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("PIPE-2", r.stderr)
        payload["tool_input"]["run_in_background"] = False
        r = subprocess.run([sys.executable, str(HERE / "aa_shell_guard.py")], input=json.dumps(payload),
                           capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    os.environ.pop("GIT_DIR", None)
    unittest.main()
