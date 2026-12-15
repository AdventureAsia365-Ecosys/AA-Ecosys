"""Tests for check_lessons.py (AA-1024 G22). Invented lesson text; a temporary repo stands in for the root.

Run: python3 -m unittest discover -s tools/docs -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_lessons as cl

# S272: a git hook (pre-push) exports GIT_DIR and friends; a git command run in a temporary repo below would then act
# on the real repo (a hook-run test once set core.bare, a fake identity and refs in an app clone). Drop git's
# repo-local variables for this whole test process (`git rev-parse --local-env-vars`; test_git_env_isolation.py).
for _git_var in ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                 "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                 "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX", "GIT_SHALLOW_FILE",
                 "GIT_COMMON_DIR"):
    os.environ.pop(_git_var, None)

GIT_ENV = {"GIT_AUTHOR_NAME": "T", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "T",
           "GIT_COMMITTER_EMAIL": "t@example.invalid", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}

OLD = """# Lessons

Intro line.

## Area one

- **Old principle without a guard field** — symptom → cause (S200).
- **Old principle on a closed issue** — symptom → cause (S201). Guard: pending AA-1400.
"""

# S310 (AA-1209): GRD-9 and AA-1400 are mentioned in the backlog text but are not a GRD row / an open issue.
BACKLOG = """# Backlog

## 2. Waiting

- AA-1400 waits on nothing now; GRD-9 was an idea once.

## 5. Closed issues

### Guards to build (GRD)

| GRD | Guard to build | Lessons it covers |
|---|---|---|
| GRD-3 | shell guard for a demo | demo lesson |

## 6. Environment notes

| GRD-8 | a table row under another heading does not count |
"""


class RepoCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for p, text in {
            "skill/aa-lessons/lessons.md": OLD,
            ".claude/hooks/aa_shell_guard.py": 'RULES = (("PKILL-1", 1), ("ZSH-1", 2))\nRULE_IDS = ("RAM-1",)\n',
            "tools/github/ship_wave.py": "# tool\n",
            "tools/workflows/lane.js": "// lane\n",
            "docs/backlog/README.md": BACKLOG,
            "docs/backlog/tracker/plan.json": ('{"waiting": [{"text": "AA-1400 closed at the last sync"}], '
                                               '"issues": [{"id": "AA-1500", "status": "Todo"}]}\n'),
        }.items():
            f = self.root / p
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
        self.git("init", "-q", "-b", "master")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True,
                       env=dict(os.environ, **GIT_ENV))

    def add_line(self, line: str) -> None:
        p = self.root / cl.LESSONS
        p.write_text(p.read_text(encoding="utf-8") + line + "\n", encoding="utf-8")

    def run_main(self, *argv) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cl.main(list(argv), root=self.root)
        return code, out.getvalue()


class CheckLineTest(RepoCase):
    def why(self, line: str) -> str | None:
        return cl.check_line(line, self.root, cl.hook_rules(self.root), cl.planned_ids(self.root))

    def test_good_forms(self):
        for line in (
            "- **Do X** — y → z (S271, AA-1024). Guard: tool tools/github/ship_wave.py.",
            "- **Do X** — y → z (S271). Guard: hook aa_shell_guard:PKILL-1",
            "- **Do X** — y (S271). Guard: lane tools/workflows/lane.js:46",
            "- **Do X** — y (S271). Guard: test apps/AA-Demo/tests/unit/test_x.py::test_y",
            "- **Do X** — y (S271). Guard: pending GRD-3.",
            "- **Do X** — y (S271). Guard: pending AA-1500",
            "- **Do X** — y (S270, S271). Guard: none: judgement which source the business trusts is a choice.",
            "- **Do X** — y (S271). Guard: none: external the vendor portal has no API at all.",
        ):
            self.assertIsNone(self.why(line), line)

    def test_child_paths_are_checked_on_the_child_main_in_ci(self):
        # AA-1024 G22: without the child checkout (CI), a child-repo guard path is read through the GitHub API
        from unittest import mock
        seen = []

        def fake(repo, rel):
            seen.append((repo, rel))
            return {"tests/unit/test_x.py": True, "tests/unit/gone.py": False}.get(rel)

        with mock.patch.dict(os.environ, {"LESSONS_REMOTE_CHECK": "1"}), \
                mock.patch.object(cl, "remote_exists", fake):
            cl.REMOTE_WARNINGS.clear()
            self.assertIsNone(self.why("- **Do X** — y (S271). Guard: test apps/AA-Demo/tests/unit/test_x.py::t"))
            self.assertIn("does not exist on AA-Demo main",
                          self.why("- **Do X** — y (S271). Guard: test apps/AA-Demo/tests/unit/gone.py"))
            self.assertIsNone(self.why("- **Do X** — y (S271). Guard: ci infra/AA-Infra/unknown.yml"))
            self.assertEqual(len(cl.REMOTE_WARNINGS), 1)  # the API could not tell: a warning, not a failure
            cl.REMOTE_WARNINGS.clear()
        self.assertIn(("AA-Demo", "tests/unit/test_x.py"), seen)
        with mock.patch.dict(os.environ, {"LESSONS_REMOTE_CHECK": ""}), \
                mock.patch.object(cl, "remote_exists", lambda *a: self.fail("no API call outside CI")):
            self.assertIsNone(self.why("- **Do X** — y (S271). Guard: test apps/AA-Demo/tests/unit/gone.py"))

    def test_bad_forms(self):
        cases = {
            "- **Do X** — y → z (S271). Bắt bằng: a query.": "no Guard field",
            "- **Do X** — y (S271). Guard: tool tools/github/nope.py": "does not exist",
            "- **Do X** — y (S271). Guard: hook aa_shell_guard:NOPE-9": "has no rule NOPE-9",
            "- **Do X** — y (S271). Guard: lane tools/github/ship_wave.py": "tools/workflows/",
            "- **Do X** — y (S271). Guard: test": "needs a target",
            "- **Do X** — y (S271). Guard: pending GRD-77": "not a row of the 'Guards to build (GRD)' table",
            "- **Do X** — y (S271). Guard: pending soon": "GRD-<n> or AA-<n>",
            "- **Do X** — y (S271). Guard: none": "reason kind",
            "- **Do X** — y (S271). Guard: none: judgement": "3+ words",
            "- **Do X** — y (S262, S271). Guard: none: one-off it happened only this time": "repeat",
            "- **Do X** — y (S271). Guard: maybe later": "unknown Guard kind",
        }
        for line, want in cases.items():
            why = self.why(line)
            self.assertIsNotNone(why, line)
            self.assertIn(want, why, line)


class PendingOpenTest(RepoCase):
    """S310 (AA-1209): a pending id counts only while it is open (AA) or a GRD row (GRD), not as a text mention."""

    def why(self, line: str) -> str | None:
        return cl.check_line(line, self.root, cl.hook_rules(self.root), cl.planned_ids(self.root))

    def test_open_aa_id_is_accepted(self):
        self.assertIsNone(self.why("- **Do X** — y (S310). Guard: pending AA-1500 (the guard lands there)."))

    def test_closed_aa_id_is_refused_even_when_the_backlog_mentions_it(self):
        why = self.why("- **Do X** — y (S310). Guard: pending AA-1400")
        self.assertIsNotNone(why)
        self.assertIn("AA-1400 is not an open issue", why)
        self.assertIn("closed or unknown", why)

    def test_grd_row_of_the_table_is_accepted(self):
        self.assertIsNone(self.why("- **Do X** — y (S310). Guard: pending GRD-3."))

    def test_grd_missing_from_the_table_is_refused(self):
        for grd in ("GRD-9", "GRD-8", "GRD-77"):  # prose mention, a row under another heading, unknown
            why = self.why(f"- **Do X** — y (S310). Guard: pending {grd}")
            self.assertIsNotNone(why, grd)
            self.assertIn(f"{grd} is not a row of the 'Guards to build (GRD)' table", why)

    def test_planned_ids_read_the_issues_and_the_grd_table_only(self):
        planned = cl.planned_ids(self.root)
        self.assertEqual(planned.open_issues, frozenset({"AA-1500"}))
        self.assertEqual(planned.grd_rows, frozenset({"GRD-3"}))

    def test_a_hash_comment_in_a_code_fence_does_not_end_the_grd_table(self):
        p = self.root / cl.BACKLOG
        text = p.read_text(encoding="utf-8")
        heading = next(l for l in text.splitlines() if l.startswith("#") and cl.GRD_HEADING in l)
        p.write_text(text.replace(heading, heading + "\n\n```bash\n# a comment, not a heading\n```\n\n| GRD-21 | x | y |", 1),
                     encoding="utf-8")
        self.assertIn("GRD-21", cl.grd_rows(self.root))
        self.assertIn("GRD-3", cl.grd_rows(self.root))

    def test_missing_or_broken_plan_has_no_open_issue(self):
        (self.root / cl.PLAN).write_text("{not json", encoding="utf-8")
        self.assertEqual(cl.open_issues(self.root), frozenset())
        (self.root / cl.PLAN).unlink()
        self.assertIn("not an open issue", self.why("- **Do X** — y (S310). Guard: pending AA-1500"))


class MainTest(RepoCase):
    def test_base_mode_checks_only_new_or_changed_lines(self):
        code, out = self.run_main("--base", "master")
        self.assertEqual(code, 0, out)  # the old line has no Guard field and is not checked
        self.add_line("- **New principle** — symptom → cause (S271). Bắt bằng: careful reading.")
        code, out = self.run_main("--base", "master")
        self.assertEqual(code, 1)
        self.assertIn("1 new or changed lesson line(s)", out)
        self.assertIn("::error file=skill/aa-lessons/lessons.md,line=9,title=Lesson needs a Guard::", out)

    def test_editing_an_old_line_needs_the_field_too(self):
        p = self.root / cl.LESSONS
        p.write_text(p.read_text().replace("(S200).", "(S200, S271 again)."), encoding="utf-8")
        code, out = self.run_main("--base", "master")
        self.assertEqual(code, 1, out)
        p.write_text(p.read_text().replace("(S200, S271 again).", "(S200, S271). Guard: pending GRD-3."),
                     encoding="utf-8")
        code, out = self.run_main("--base", "master")
        self.assertEqual(code, 1, out)  # AA-1425: a changed line needs its area tag too
        self.assertIn("title=Lesson needs an area tag::no area tag", out)
        p.write_text(p.read_text().replace("- **Old principle without", "- [area:ship] **Old principle without"),
                     encoding="utf-8")
        self.assertEqual(self.run_main("--base", "master")[0], 0)

    def test_tagging_an_old_line_does_not_make_it_changed(self):
        # AA-1425: re-tagging every old line must not ask the old lines for a Guard field
        p = self.root / cl.LESSONS
        p.write_text(p.read_text().replace("- **Old principle", "- [area:db,booking] **Old principle"),
                     encoding="utf-8")
        code, out = self.run_main("--base", "master")
        self.assertEqual(code, 0, out)
        self.assertIn("0 new or changed lesson line(s)", out)

    def test_area_tag_forms(self):
        self.add_line("- [area:nonsense] **Bad tag** — x (S313). Guard: pending GRD-3")
        self.add_line("- [area:db,ci,ship,ecs] **Too many** — x (S313). Guard: pending GRD-3")
        self.add_line("- [area:db,db] **Twice** — x (S313). Guard: pending GRD-3")
        self.add_line("- [area:ecs,uat] **Good** — x (S313). Guard: pending GRD-3")
        code, out = self.run_main("--base", "master")
        self.assertEqual(code, 1, out)
        self.assertIn("unknown area tag(s) nonsense", out)
        self.assertEqual(out.count("1 to 3 distinct area tags"), 2, out)
        self.assertNotIn("line=12", out)

    def test_pending_file_needs_no_tag(self):
        pend = self.root / "pending.md"
        pend.write_text("# S999 pending\n\n- **A** — b (S999). Guard: pending GRD-3\n")
        self.assertEqual(self.run_main("--pending", str(pend))[0], 0)

    def test_pending_file_and_sweep(self):
        pend = self.root / "pending.md"
        pend.write_text("# S999 pending\n\n- **A** — b (S999). Guard: pending GRD-3\n- **C** — d (S999).\n")
        code, out = self.run_main("--pending", str(pend))
        self.assertEqual(code, 1)
        self.assertIn("line=4", out)
        self.add_line("- **Guarded** — x (S271). Guard: tool tools/github/ship_wave.py")
        code, out = self.run_main("--sweep")
        self.assertEqual(code, 0)
        self.assertIn("delete me (guard tool tools/github/ship_wave.py exists)", out)

    def test_sweep_lists_old_and_new_lines_whose_pending_id_is_closed_or_unknown(self):
        # the old line (pending AA-1400, closed) is not checked by --base but the sweep reports it
        self.assertEqual(self.run_main("--base", "master")[0], 0)
        self.add_line("- **New open** — x (S310). Guard: pending AA-1500")
        self.add_line("- **New grd** — x (S310). Guard: pending GRD-3")
        self.add_line("- **New unknown grd** — x (S310). Guard: pending GRD-77")
        code, out = self.run_main("--sweep")
        self.assertEqual(code, 0, out)  # a report, never a failure
        stale = [ln for ln in out.splitlines() if "pending closed or unknown" in ln]
        self.assertEqual(len(stale), 2, out)
        self.assertIn("skill/aa-lessons/lessons.md:8: pending closed or unknown (AA-1400 is not an open issue", out)
        self.assertIn("GRD-77 is not a row", out)
        self.assertNotIn("AA-1500", out)
        self.assertNotIn("GRD-3 ", out)

    def test_real_lessons_file_parses(self):
        real = cl.REPO_ROOT / cl.LESSONS
        lines = cl.lesson_lines(real.read_text(encoding="utf-8"))
        self.assertGreater(len(lines), 50)
        self.assertTrue(all(t.startswith("- ") for _, t in lines))
        # AA-1425: every committed entry carries a valid area tag
        bad = [(n, cl.tag_problem(t)) for n, t in lines if cl.tag_problem(t)]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
