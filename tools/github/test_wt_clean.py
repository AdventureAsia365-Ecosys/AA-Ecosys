"""Tests for wt_clean.py (S309 T2): dry run lists, --apply removes only the merged clean lane worktrees.

Real git in a temporary repository, gh scripted. Run: python3 -m unittest discover -s tools/repo -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "github"))

import wt_clean  # noqa: E402
from ship_common import Result  # noqa: E402
from ship_fakes import GitSandbox, HybridRunner  # noqa: E402


class WtCleanTest(unittest.TestCase):
    def setUp(self):
        self.box = GitSandbox()
        self.tmp_root = Path(self.box.tmp.name) / ".tmp-session" / "wt"
        self.tmp_root.mkdir(parents=True)
        self.merged = str(self.tmp_root / "s309-l1-done-root")
        self.open = str(self.tmp_root / "s309-l2-open-root")
        self.box.git(self.box.wt, "worktree", "add", "-q", self.merged, "-b", "docs/done")
        self.head = self.box.commit(self.merged, "docs/done.md", "merged work\n", "docs: done")
        self.box.git(self.box.wt, "worktree", "add", "-q", self.open, "-b", "docs/open")

    def tearDown(self):
        self.box.close()

    def runner(self) -> HybridRunner:
        def prs(argv):
            br = argv[argv.index("--head") + 1]
            rows = {"docs/done": [{"number": 5, "state": "MERGED", "headRefOid": self.head}],
                    "docs/open": [{"number": 6, "state": "OPEN", "headRefOid": "0" * 40}]}[br]
            return Result(0, json.dumps(rows))
        return HybridRunner().on(("gh", "pr", "list"), prs)

    def run_tool(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = wt_clean.main(list(argv), runner=self.runner(), tmp_root=self.tmp_root,
                                 repo_dirs={"AA-Ecosys": Path(self.box.wt), "AA-Booking": Path("/nonexistent")})
        return code, out.getvalue()

    def test_dry_run_lists_and_removes_nothing(self):
        code, out = self.run_tool()
        self.assertEqual(code, 0, out)
        self.assertIn("remove AA-Ecosys", out)
        self.assertIn("#5 MERGED: clean and merged", out)
        self.assertIn("#6 OPEN: PR #6 is open", out)
        self.assertIn("2 worktree(s) under .tmp-session/wt/, 1 to remove (dry run: add --apply)", out)
        self.assertTrue(os.path.isdir(self.merged) and os.path.isdir(self.open))

    def test_apply_removes_only_the_merged_one(self):
        code, out = self.run_tool("--apply")
        self.assertEqual(code, 0, out)
        self.assertIn(f"removed {self.merged}", out)
        self.assertFalse(os.path.exists(self.merged))
        self.assertTrue(os.path.isdir(self.open))

    def test_json(self):
        code, out = self.run_tool("--json")
        self.assertEqual(code, 0, out)
        rows = json.loads(out[:out.rindex("]") + 1])
        self.assertEqual(sorted((r["branch"], r["remove"]) for r in rows), [("docs/done", True), ("docs/open", False)])


if __name__ == "__main__":
    unittest.main()
