"""Tests for running_script_edit_guard.py (AA-1425 C): a shell script is not edited while a process runs it.

Run: python3 .claude/hooks/test_running_script_edit_guard.py   (root CI: Docs lint, "Claude hook tests")
"""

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
import running_script_edit_guard as g  # noqa: E402


class RunningScriptEditGuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ws = Path(os.path.realpath(self.tmp.name))
        self.proc = self.ws / "proc"
        self.proc.mkdir()
        (self.ws / ".tmp-session/S900").mkdir(parents=True)
        self.script = self.ws / ".tmp-session/S900/appmerge.sh"
        self.script.write_text("#!/bin/bash\nread x\n", encoding="utf-8")

    def process(self, pid: int, *argv: str, cwd: Path | None = None) -> None:
        d = self.proc / str(pid)
        d.mkdir()
        (d / "cmdline").write_bytes(b"\0".join(a.encode() for a in argv) + b"\0")
        (d / "cwd").symlink_to(cwd or self.ws)

    def edit(self, path: Path | str, tool: str = "Edit") -> str | None:
        return g.check({"tool_name": tool, "cwd": str(self.ws), "tool_input": {"file_path": str(path)}}, self.proc)

    def test_a_running_script_is_not_edited(self):
        self.process(41, "bash", str(self.script), "--all")
        msg = self.edit(self.script)
        self.assertIn("is running now (pid 41)", msg)
        self.assertIn("new file name", msg)
        self.assertIsNotNone(self.edit(".tmp-session/S900/appmerge.sh", "Write"))

    def test_options_and_relative_paths_are_read(self):
        self.process(42, "/usr/bin/bash", "-euo", "pipefail", "appmerge.sh", cwd=self.script.parent)
        self.assertIn("pid 42", self.edit(self.script))

    def test_near_misses_pass(self):
        self.assertIsNone(self.edit(self.script))  # no process
        self.process(43, "tail", "-f", str(self.script))
        self.process(44, "bash", "-n", str(self.script))
        self.process(45, "bash", "-c", f"cat {self.script}")
        self.process(46, "bash", "other.sh", str(self.script))
        self.process(47, "bash", "appmerge.sh", cwd=self.ws)  # another file of that name
        self.process(48, "bash")
        self.assertIsNone(self.edit(self.script))
        self.process(49, "bash", str(self.script))
        self.assertIsNone(self.edit(self.script.with_name("appmerge2.sh")))
        self.assertIsNone(self.edit(self.script, "Read"))

    def test_only_scripts_of_the_watched_folders(self):
        other = self.ws / "app/run.sh"
        self.process(50, "bash", str(other))
        self.assertIsNone(self.edit(other))
        tool = self.ws / "tools/ecs/x.sh"
        self.process(51, "bash", str(tool))
        self.assertIsNotNone(self.edit(tool))

    def test_wrapper_sees_a_real_process(self):
        hook = str(HERE / "running-script-edit-guard.sh")
        payload = json.dumps({"tool_name": "Edit", "cwd": "/", "tool_input": {"file_path": str(self.script)}})
        run = subprocess.Popen(["bash", str(self.script)], stdin=subprocess.PIPE)
        try:
            r = subprocess.run([hook], input=payload, text=True, capture_output=True, timeout=30)
            self.assertEqual(r.returncode, 2, r.stderr)
            self.assertIn(f"pid {run.pid}", r.stderr)
        finally:
            run.communicate(b"\n", timeout=10)
        r = subprocess.run([hook], input=payload, text=True, capture_output=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(subprocess.run([hook], input="not json", text=True, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
