"""Tests for root_pin.py (AA-1136, S302). Offline: temp git repos only. Run: python3 -m unittest discover -s tools/github"""
from __future__ import annotations

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import root_pin as rp  # noqa: E402

# git's repo-local variables (set when this runs under a git hook) would point the temp repos at the real clone (S272)
for _git_var in ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                 "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                 "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX", "GIT_SHALLOW_FILE",
                 "GIT_COMMON_DIR"):
    os.environ.pop(_git_var, None)

OLD = "0123456789abcdef0123456789abcdef01234567"

SPEC_TRACE = f"""name: Spec trace
jobs:
  spec-trace:
    name: Spec trace
    uses: AdventureAsia365-Ecosys/AA-Ecosys/.github/workflows/spec-trace.yml@{OLD} # v2026.01.01
    with:
      tools-ref: {OLD}
"""

CHANGE_GUARD = f"""name: Change guard
jobs:
  guard:
    steps:
      - name: Checkout the AA-Ecosys change guard
        uses: actions/checkout@{'ab' * 20} # v7.0.1
        with:
          repository: AdventureAsia365-Ecosys/AA-Ecosys
          ref: {OLD}
          path: aa-tools
"""


def run(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


def init_repo(path: Path) -> None:
    path.mkdir(parents=True)
    run(path, "init", "--quiet", "-b", "master")
    run(path, "config", "user.email", "demo@example.invalid")
    run(path, "config", "user.name", "Demo")
    run(path, "config", "commit.gpgsign", "false")


def commit_file(repo: Path, rel: str, text: str, message: str, date: str = "2026-03-04T10:00:00+00:00") -> str:
    f = repo / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)
    run(repo, "add", rel)
    subprocess.run(["git", "-C", str(repo), "commit", "--quiet", "-m", message], check=True, capture_output=True,
                   env={"GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date, "PATH": "/usr/bin:/bin",
                        "HOME": str(repo)})
    return run(repo, "rev-parse", "HEAD")


class RootPinTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.root = self.tmp / "root"
        init_repo(self.root)
        commit_file(self.root, ".github/workflows/spec-trace.yml", "on: workflow_call\n", "spec trace")
        self.master_sha = commit_file(self.root, "tools/sync/change_guard.py", "def ci(): pass\n", "ci command")
        # origin/master = the local master (no network): the reference branch the tool checks against
        run(self.root, "update-ref", "refs/remotes/origin/master", self.master_sha)
        # a PR head that never reaches master (the squash-merge case)
        run(self.root, "switch", "--quiet", "-c", "feat/demo")
        self.pr_head = commit_file(self.root, "tools/sync/change_guard.py", "def ci(): return 1\n", "pr head")
        run(self.root, "switch", "--quiet", "master")
        self.children = []
        for name in ("app-one", "app-two"):
            child = self.tmp / name
            init_repo(child)
            commit_file(child, ".github/workflows/spec-trace.yml", SPEC_TRACE, "spec trace caller")
            commit_file(child, ".github/workflows/change-guard.yml", CHANGE_GUARD, "change guard")
            self.children.append(child)

    def main(self, *argv: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            rc = rp.main(list(argv))
        return rc, out.getvalue()

    def dirs(self) -> list[str]:
        return [a for c in self.children for a in ("--repo-dir", str(c))]

    def test_set_pins_every_reference_with_the_commit_date_and_commits(self):
        rc, out = self.main("set", self.master_sha[:12], "--root", str(self.root), "--no-fetch", *self.dirs(),
                            "--commit", "--refs", "AA-1136", "--trailer", "Co-Authored-By: Demo <demo@example.invalid>")
        self.assertEqual(rc, 0, out)
        for child in self.children:
            spec = (child / ".github/workflows/spec-trace.yml").read_text()
            guard = (child / ".github/workflows/change-guard.yml").read_text()
            self.assertIn(f"spec-trace.yml@{self.master_sha} # v2026.03.04", spec)
            self.assertIn(f"tools-ref: {self.master_sha}", spec)
            self.assertIn(f"ref: {self.master_sha}", guard)
            self.assertNotIn(OLD, spec + guard)
            # the action pin of actions/checkout is not a root pin and stays
            self.assertIn(f"actions/checkout@{'ab' * 20}", guard)
            msg = run(child, "log", "-1", "--format=%B")
            self.assertTrue(msg.startswith("chore: pin change guard and spec trace to AA-Ecosys master"))
            self.assertIn("Refs AA-1136", msg)
            self.assertIn("Co-Authored-By: Demo", msg)
            self.assertEqual(run(child, "status", "--porcelain"), "")
        rc, out = self.main("check", "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 0, out)
        self.assertIn("ok: 2 repo(s)", out)

    def test_set_refuses_a_pr_head_that_is_not_on_master(self):
        rc, out = self.main("set", self.pr_head, "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 1)
        self.assertIn("is not on origin/master", out)
        self.assertIn(OLD, (self.children[0] / ".github/workflows/spec-trace.yml").read_text())

    def test_set_refuses_a_master_commit_without_the_needed_file(self):
        first = run(self.root, "rev-list", "--max-parents=0", "master")
        rc, out = self.main("set", first, "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 1)
        self.assertIn("has no tools/sync/change_guard.py", out)

    def test_set_refuses_a_branch_name_and_an_unknown_commit(self):
        rc, out = self.main("set", "master", "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 1)
        self.assertIn("is not a commit SHA", out)
        rc, out = self.main("set", "f" * 40, "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 1)
        self.assertIn("does not name a commit", out)

    def test_set_errors_when_a_file_lacks_its_pin(self):
        (self.children[1] / ".github/workflows/change-guard.yml").write_text("name: Change guard\n")
        rc, out = self.main("set", self.master_sha, "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 2)
        self.assertIn("expected 1 root pin", out)

    def test_set_without_refs_is_a_usage_error(self):
        with self.assertRaises(SystemExit):
            with contextlib.redirect_stderr(io.StringIO()):
                rp.main(["set", self.master_sha, "--root", str(self.root), "--no-fetch", *self.dirs(), "--commit"])

    def test_check_refuses_a_pr_head_pin_and_different_pins(self):
        for child in self.children:
            for rel in (".github/workflows/spec-trace.yml", ".github/workflows/change-guard.yml"):
                p = child / rel
                p.write_text(p.read_text().replace(OLD, self.pr_head))
        rc, out = self.main("check", "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 1)
        self.assertIn("is not on origin/master", out)
        p = self.children[1] / ".github/workflows/spec-trace.yml"
        p.write_text(p.read_text().replace(self.pr_head, self.master_sha))
        rc, out = self.main("check", "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 1)
        self.assertIn("the repos pin different root commits", out)

    def test_check_reports_a_missing_pin(self):
        (self.children[0] / ".github/workflows/spec-trace.yml").unlink()
        rc, out = self.main("check", "--root", str(self.root), "--no-fetch", *self.dirs())
        self.assertEqual(rc, 1)
        self.assertIn("spec-trace.yml: no root pin found", out)


if __name__ == "__main__":
    unittest.main()
