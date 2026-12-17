"""Tests for check_memory_cap.py (AA-1425 slice I, S314). Run: python -m unittest discover -s tools/docs -p 'test_*.py'.
Invented entries only; the real memory index is never read."""

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

import check_memory_cap as mc


def index(n: int) -> str:
    head = "Each line's leading marker is the index format.\n\n"
    body = "".join(f"- [Invented note {i}](note-{i}.md) — an invented fact\n" for i in range(n))
    return head + body + "  - a nested line is not an entry\n-not an entry\n"


class MemoryCapTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "MEMORY.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mc.main(["--path", str(self.path), *argv])
        return code, out.getvalue()

    def test_counts_top_level_entries_only(self):
        self.assertEqual(mc.count_entries(index(3)), 3)

    def test_at_the_cap_passes_and_over_it_fails(self):
        self.path.write_text(index(60), encoding="utf-8")
        code, out = self.run_cli()
        self.assertEqual(code, 0)
        self.assertIn("60 of 60 entries", out)
        self.path.write_text(index(61), encoding="utf-8")
        code, out = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn("61 entries, cap 60: merge 1 or more", out)
        self.assertEqual(self.run_cli("--max", "70")[0], 0)

    def test_no_file_passes_and_the_file_is_never_written(self):
        code, out = self.run_cli()
        self.assertEqual(code, 0)
        self.assertIn("no memory index", out)
        self.assertFalse(self.path.exists())
        self.path.write_text(index(80), encoding="utf-8")
        before = self.path.read_text(encoding="utf-8")
        self.run_cli()
        self.assertEqual(self.path.read_text(encoding="utf-8"), before)

    def test_default_path_follows_the_workspace(self):
        p = mc.default_path("/home/x/projects/AA-Ecosys")
        self.assertTrue(str(p).endswith(".claude/projects/-home-x-projects-AA-Ecosys/memory/MEMORY.md"))

    def test_bad_max(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            mc.main(["--max", "0"])


if __name__ == "__main__":
    unittest.main()
