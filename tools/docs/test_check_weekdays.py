"""Tests for check_weekdays.py (AA-1425, S313 lesson 71). Run: python -m unittest discover -s tools/docs -p 'test_*.py'."""

from __future__ import annotations

import contextlib
import datetime as dt
import io
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_weekdays as cw

# S272: never inherit git's repo-local variables (a pre-push hook exports GIT_DIR and friends): the temporary repos below
# would act on the real one (tools/github/test_git_env_isolation.py).
for _git_var in ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                 "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                 "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX", "GIT_SHALLOW_FILE",
                 "GIT_COMMON_DIR"):
    os.environ.pop(_git_var, None)

TODAY = dt.date(2026, 12, 15)


def bad(text: str, path: str = "docs/x.md") -> bool:
    return bool(cw.check_line(text, *cw.year_for(path, TODAY)))


class LineTest(unittest.TestCase):
    def test_the_lesson_sample(self) -> None:
        self.assertTrue(bad("Trang quyết định tuần: thứ Sáu 12/12/2026."))   # 12/12/2026 is a Saturday
        self.assertFalse(bad("Trang quyết định tuần: thứ Sáu 11/12/2026."))

    def test_vietnamese_forms(self) -> None:
        self.assertTrue(bad("(thứ Sáu từ 12/12/2026, tối đa 10 lựa chọn)"))
        self.assertFalse(bad("họp Thứ Hai 14/12, xong Chủ nhật 20/12/2026"))
        self.assertTrue(bad("họp thứ Ba 14/12"))                             # no year: the year of today
        self.assertFalse(bad("sao lưu vùng thứ hai 12/12/2026"))             # "the second", not Monday
        self.assertFalse(bad("smoke thứ Năm 4/4 đạt"))                       # a ratio

    def test_english_forms_and_iso(self) -> None:
        self.assertTrue(bad("first page: Friday 12/12/2026"))
        self.assertFalse(bad("first page: Fri 2026-12-11 (weekly)"))
        self.assertTrue(bad("2026-12-12 (Friday): review"))
        self.assertFalse(bad("2026-12-12 (Saturday), 2026-12-13 (Sunday)"))  # each owns the date before it
        self.assertFalse(bad("Thu 08/05/2026 gave the file"))               # a name, not Thursday

    def test_ranges_code_ignore_and_bad_dates_are_skipped(self) -> None:
        self.assertFalse(bad("thứ Hai - thứ Sáu 12/12/2026"))
        self.assertFalse(bad("Monday to Friday 12/12/2026"))
        self.assertFalse(bad("the wrong note said `thứ Sáu 12/12/2026`"))
        self.assertFalse(bad("thứ Sáu 12/12/2026 <!-- docs-lint: ignore -->"))
        self.assertFalse(bad("Friday 12/25/2026"))                           # not a dd/mm day
        self.assertFalse(bad("Friday. The run of 12/12/2026 passed"))        # another sentence

    def test_year_from_the_file_name_and_around_new_year(self) -> None:
        self.assertFalse(bad("thứ Năm 16/10", "docs/sessions/2025-10-16-S100-x.md"))  # 2025, not today's 2026
        self.assertTrue(bad("thứ Năm 16/10", "docs/sessions/2026-10-16-S240-x.md"))
        self.assertFalse(bad("thứ Sáu 01/01"))                               # written in December: 01/01/2027


class DiffTest(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        self.git("init", "-q", "-b", "master")
        self.write("docs/old.md", "old line: thứ Sáu 12/12/2026\n")
        self.git("add", "-A")
        self.git("commit", "-qm", "start")

    def git(self, *args: str) -> str:
        env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        return subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                               *args], check=True, capture_output=True, text=True, env=env).stdout

    def write(self, rel: str, text: str) -> None:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def run_main(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cw.main([*args, "--root", str(self.root)], today=TODAY)
        return code, out.getvalue()

    def test_only_added_lines_in_scope_are_read(self) -> None:
        self.git("checkout", "-qb", "feat")
        self.write("docs/old.md", "old line: thứ Sáu 12/12/2026\nnew: thứ Sáu 11/12/2026\n")
        self.write("src/app.md", "thứ Sáu 12/12/2026\n")  # out of scope
        self.git("add", "-A")
        self.git("commit", "-qm", "ok")
        self.assertEqual(self.run_main("--base", "master")[0], 0)
        self.write("docs/backlog/tracker/plan.json", '{"due": "thứ Sáu 12/12/2026"}\n')
        self.git("add", "-A")
        code, out = self.run_main("--base", "master")  # not committed yet: the working tree counts
        self.assertEqual(code, 1, out)
        self.assertIn("file=docs/backlog/tracker/plan.json,line=1", out)
        self.git("commit", "-qm", "bad")
        self.assertEqual(self.run_main("--base", "master", "--two-dot")[0], 1)
        self.assertEqual(self.run_main("--all", "docs/old.md")[0], 1)  # an audit reads every line


if __name__ == "__main__":
    unittest.main()
