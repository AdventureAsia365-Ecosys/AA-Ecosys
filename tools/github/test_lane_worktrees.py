"""Tests for lane_worktrees.py (S309 T2): a lane worktree goes only when its PR merged and nothing local would be lost.

Real git in a temporary repository (HybridRunner), gh scripted. Run: python -m unittest discover -s tools/github -p
'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

import lane_worktrees as lw
import ship_wave
from ship_common import Result
from ship_fakes import GitSandbox, HybridRunner, healthy_host, pr


def js(obj) -> Result:
    return Result(0, json.dumps(obj))


class LaneWorktreeTest(unittest.TestCase):
    def setUp(self):
        self.box = GitSandbox()
        self.co = self.box.wt  # the "main checkout"
        self.tmp_root = Path(self.box.tmp.name) / ".tmp-session" / "wt"
        self.tmp_root.mkdir(parents=True)

    def tearDown(self):
        self.box.close()

    def lane(self, name: str, branch: str, *, commit: bool = True) -> tuple[str, str]:
        path = str(self.tmp_root / name)
        self.box.git(self.co, "worktree", "add", "-q", path, "-b", branch)
        head = self.box.commit(path, f"docs/{branch.replace('/', '-')}.md", "a lane change\n", "docs: lane") \
            if commit else self.box.git(path, "rev-parse", "HEAD")
        return path, head

    def wt(self, path: str) -> lw.Worktree:
        [w] = [w for w in lw.list_worktrees(HybridRunner(), self.co) if os.path.realpath(w.path) ==
               os.path.realpath(path)]
        return w

    def verdict(self, path: str, prs: list[dict]) -> lw.Verdict:
        return lw.assess(HybridRunner(), "AA-Ecosys", self.wt(path), prs, tmp_root=self.tmp_root)

    def test_list_skips_the_main_checkout_and_reads_branch_and_head(self):
        path, head = self.lane("s309-l9-demo-root", "docs/demo")
        listed = lw.list_worktrees(HybridRunner(), self.co)
        self.assertEqual([(os.path.realpath(w.path), w.branch, w.head) for w in listed],
                         [(os.path.realpath(path), "docs/demo", head)])

    def test_merged_and_clean_is_removed_by_the_wave_hook(self):
        path, head = self.lane("s309-l9-demo-root", "docs/demo")
        lines = lw.remove_for_pr(HybridRunner(), "AA-Ecosys", self.co,
                                 {"number": 7, "state": "MERGED", "headRefName": "docs/demo", "headRefOid": head},
                                 tmp_root=self.tmp_root)
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("removed lane worktree", lines[0])
        self.assertFalse(os.path.exists(path))
        self.assertEqual(lw.list_worktrees(HybridRunner(), self.co), [])
        # the branch is kept (a squash-merged branch is not "merged" for git branch -d)
        self.assertIn("docs/demo", self.box.git(self.co, "branch", "--list", "docs/demo"))

    def test_open_or_unmerged_pr_is_ignored_by_the_wave_hook(self):
        path, head = self.lane("s309-l9-demo-root", "docs/demo")
        for state in ("OPEN", "CLOSED"):
            self.assertEqual(lw.remove_for_pr(HybridRunner(), "AA-Ecosys", self.co,
                                              {"number": 7, "state": state, "headRefName": "docs/demo",
                                               "headRefOid": head}, tmp_root=self.tmp_root), [])
        self.assertTrue(os.path.isdir(path))

    def test_only_lane_named_worktrees_are_touched_by_the_wave_hook(self):
        path, head = self.lane("scratch-docs", "docs/demo")
        lines = lw.remove_for_pr(HybridRunner(), "AA-Ecosys", self.co,
                                 {"number": 7, "state": "MERGED", "headRefName": "docs/demo", "headRefOid": head},
                                 tmp_root=self.tmp_root)
        self.assertEqual(lines, [])
        self.assertTrue(os.path.isdir(path))

    def test_untracked_or_modified_file_keeps_it(self):
        path, head = self.lane("s309-l9-demo-root", "docs/demo")
        Path(path, "notes.txt").write_text("unsaved work\n", encoding="utf-8")
        v = self.verdict(path, [{"number": 7, "state": "MERGED", "headRefOid": head}])
        self.assertFalse(v.remove)
        self.assertIn("not clean (1 changed or untracked file(s))", v.reason)
        lines = lw.remove_for_pr(HybridRunner(), "AA-Ecosys", self.co,
                                 {"number": 7, "state": "MERGED", "headRefName": "docs/demo", "headRefOid": head},
                                 tmp_root=self.tmp_root)
        self.assertIn("kept: not clean", lines[0])
        self.assertTrue(os.path.isfile(Path(path, "notes.txt")))

    def test_a_local_commit_after_the_merged_head_keeps_it(self):
        path, head = self.lane("s309-l9-demo-root", "docs/demo")
        self.box.commit(path, "docs/later.md", "after the merge\n", "docs: later")
        v = self.verdict(path, [{"number": 7, "state": "MERGED", "headRefOid": head}])
        self.assertFalse(v.remove)
        self.assertIn("is not the merged head", v.reason)

    def test_head_behind_the_merged_head_may_go(self):
        path, old = self.lane("s309-l9-demo-root", "docs/demo")
        self.box.commit(path, "docs/fix.md", "review fix\n", "docs: fix")
        newer = self.box.git(path, "rev-parse", "HEAD")
        self.box.git(path, "reset", "-q", "--keep", old)  # the orchestrator pushed the fix from elsewhere
        v = self.verdict(path, [{"number": 7, "state": "MERGED", "headRefOid": newer}])
        self.assertTrue(v.remove, v.reason)

    def test_pr_states(self):
        path, head = self.lane("s309-l9-demo-root", "docs/demo")
        cases = [([], False, "no PR for this branch"),
                 ([{"number": 7, "state": "OPEN", "headRefOid": head}], False, "PR #7 is open"),
                 ([{"number": 7, "state": "CLOSED", "headRefOid": head}], False, "PR #7 closed, not merged"),
                 ([{"number": 6, "state": "MERGED", "headRefOid": head}, {"number": 8, "state": "OPEN"}], False,
                  "PR #8 is open"),
                 ([{"number": 7, "state": "MERGED", "headRefOid": head}], True, "clean and merged")]
        for prs, remove, reason in cases:
            v = self.verdict(path, prs)
            self.assertEqual((v.remove, v.reason), (remove, reason), prs)

    def test_pr_list_is_read_from_github_when_not_given(self):
        path, head = self.lane("s309-l9-demo-root", "docs/demo")
        r = HybridRunner().on(("gh", "pr", "list"), js([{"number": 7, "state": "MERGED", "headRefOid": head}]))
        v = lw.assess(r, "AA-Ecosys", self.wt(path), tmp_root=self.tmp_root)
        self.assertTrue(v.remove, v.reason)
        [call] = r.called("gh", "pr", "list")
        self.assertEqual(call[call.index("--head") + 1], "docs/demo")
        self.assertIn("all", call)

    def test_outside_tmp_and_detached_are_kept(self):
        outside = os.path.join(self.box.tmp.name, "elsewhere")
        self.box.git(self.co, "worktree", "add", "-q", outside, "-b", "docs/out")
        v = lw.assess(HybridRunner(), "AA-Ecosys", self.wt(outside), [], tmp_root=self.tmp_root)
        self.assertEqual((v.remove, v.reason), (False, "not under .tmp-session/wt/"))
        det = str(self.tmp_root / "ship-wave-AA-Ecosys-7-1")
        self.box.git(self.co, "worktree", "add", "-q", "--detach", det)
        v = lw.assess(HybridRunner(), "AA-Ecosys", self.wt(det), [], tmp_root=self.tmp_root)
        self.assertEqual((v.remove, v.reason), (False, "detached HEAD (no branch, no PR)"))

    def test_pending_uat_take_keeps_it(self):
        path, _ = self.lane("s309-l9-demo-root", "docs/demo")
        self.box.commit(path, ".gitignore", "tools/uat/out/\n", "chore: ignore takes")
        head = self.box.git(path, "rev-parse", "HEAD")
        out = Path(path, "tools", "uat", "out")
        out.mkdir(parents=True)
        (out / "demo-take.mp4").write_bytes(b"\x00")
        (out / "demo-take.result.json").write_text(json.dumps({"verdict": "PASS"}), encoding="utf-8")
        v = self.verdict(path, [{"number": 7, "state": "MERGED", "headRefOid": head}])
        self.assertFalse(v.remove)
        self.assertIn("UAT take(s) not uploaded: demo-take", v.reason)


class WaveCleanupTest(unittest.TestCase):
    """The wave tool removes the lane worktree of each PR it merged, unless --keep-worktrees or --check-only."""

    def setUp(self):
        self.box = GitSandbox()
        self.tmp_root = Path(self.box.tmp.name) / ".tmp-session" / "wt"
        self.tmp_root.mkdir(parents=True)
        self.path = str(self.tmp_root / "s309-l9-demo-root")
        self.box.git(self.box.wt, "worktree", "add", "-q", self.path, "-b", "docs/demo")
        self.head = self.box.commit(self.path, "docs/demo.md", "a lane change\n", "docs: lane")
        self._p = [mock.patch.object(ship_wave, "local_checkout", lambda repo: Path(self.box.wt)),
                   mock.patch.object(ship_wave, "LOCK_DIR", Path(self.box.tmp.name) / "locks"),
                   mock.patch.object(lw, "TMP_WT", self.tmp_root),
                   mock.patch.object(ship_wave, "host_state", lambda runner: healthy_host())]
        for p in self._p:
            p.start()
        self.out = io.StringIO()
        self._r = contextlib.redirect_stdout(self.out)
        self._r.__enter__()

    def tearDown(self):
        self._r.__exit__(None, None, None)
        for p in self._p:
            p.stop()
        self.box.close()

    def runner(self) -> HybridRunner:
        merged: set[int] = set()

        def view(argv):
            if merged:
                return js(pr(7, state="MERGED", merge_oid="7" * 40, base="master", branch="docs/demo",
                             head=self.head))
            return js(pr(7, base="master", branch="docs/demo", head=self.head))

        r = HybridRunner()
        r.on(("export-credentials",), Result(1, "", "no session"))
        r.on(("--paginate",), Result(0, "[]\n"))
        r.on(("gh", "pr", "view", "7"), view)
        r.on(("gh", "pr", "merge", "7"), lambda argv: (merged.add(7), Result(0, ""))[1])
        return r

    def test_merged_lane_worktree_is_removed_and_printed(self):
        code = ship_wave.main(["root#7"], runner=self.runner(), apply_fn=lambda o, n: 0, fetch=lambda url: {})
        out = self.out.getvalue()
        self.assertEqual(code, 0, out)
        self.assertIn(f"AA-Ecosys#7: removed lane worktree {self.path} (branch docs/demo, PR merged)", out)
        self.assertFalse(os.path.exists(self.path))

    def test_keep_worktrees_and_check_only_leave_it(self):
        for flag in ("--keep-worktrees", "--check-only"):
            code = ship_wave.main(["root#7", flag], runner=self.runner(), apply_fn=lambda o, n: 0,
                                  fetch=lambda url: {})
            self.assertEqual(code, 0, self.out.getvalue())
            self.assertTrue(os.path.isdir(self.path), flag)
        self.assertNotIn("removed lane worktree", self.out.getvalue())


if __name__ == "__main__":
    unittest.main()
