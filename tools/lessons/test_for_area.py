"""Tests of tools/lessons/for_area.py (AA-1425 C). Stdlib only, offline: invented lesson text in temporary files,
plus read-only checks of the committed skill/aa-lessons/lessons.md and SKILL.md.

Run: python3 -m unittest discover -s tools/lessons -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import for_area as fa  # noqa: E402

FIXTURE = """# Lessons

## Section one

- [area:db,booking] **Number a migration from the owner main** — invented symptom (S900). Guard: none: judgement x y z.
- [area:frontend] **Measure the overflow before fixing it** — invented (S901). Guard: none: judgement a b c.
  a continuation line of the frontend entry
- [area:ship] **Ship a wave with one call** — invented (S902). Guard: none: judgement d e f.

> a note line

## Section two

- [area:process] **Finish one thing before asking** — invented (S903). Guard: none: judgement g h i.
"""


def run(argv: list[str], lessons: Path) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fa.main(argv, lessons=lessons)
    return rc, buf.getvalue()


class PathMapping(unittest.TestCase):
    def test_workspace_paths(self):
        cases = {
            "apps/AA-Booking/backend/migrations/bk-090_x.sql": {"booking", "db"},
            "apps/AA-CIS-App/frontend/app/admin/page.tsx": {"cis-api", "frontend"},
            "apps/AA-CIS-App/tests/unit/test_x.py": {"cis-api", "test"},
            "apps/AA-Partner/web/app/page.tsx": {"partner", "frontend"},
            "apps/AA-TripPlanner-Web/e2e/smoke.spec.ts": {"tripplanner", "uat", "test"},
            "infra/AA-CIS-Infra/modules/ecs/main.tf": {"infra"},
            "tools/github/ship_wave.py": {"ship"},
            "tools/ecs/runner.py": {"ecs"},
            ".github/workflows/docs-lint.yml": {"ci"},
            "./.github/workflows/docs-lint.yml": {"ci"},
            "docs/ops/runbooks/x.md": {"docs"},
            ".claude/hooks/aa_shell_guard.py": {"process"},
            "apps/AA-CIS-App/shared/llm_client/call_log.py": {"cis-api", "llm"},
            "apps/AA-CIS-App/shared/jobs/worker.py": {"cis-api", "jobs"},
        }
        for path, want in cases.items():
            with self.subTest(path=path):
                self.assertEqual(set(fa.areas_for_path(path)), want)

    def test_repo_relative_paths(self):
        self.assertEqual(set(fa.areas_for_path("backend/migrations/bk-1_x.sql", "booking")), {"booking", "db"})
        self.assertEqual(set(fa.areas_for_path("frontend/app/x.tsx", "cis")), {"cis-api", "frontend"})
        self.assertEqual(set(fa.areas_for_path("tools/github/ship_wave.py", "root")), {"ship"})

    def test_every_rule_names_known_areas(self):
        for _, tags in fa.PATH_RULES:
            for t in tags:
                self.assertIn(t, fa.AREAS)


class Selection(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.lessons = Path(self.tmp.name) / "lessons.md"
        self.lessons.write_text(FIXTURE, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_paths_select_matching_entries_only(self):
        rc, out = run(["--paths", "apps/AA-Booking/backend/migrations/bk-1_x.sql"], self.lessons)
        self.assertEqual(rc, 0)
        self.assertIn("Number a migration", out)
        self.assertNotIn("Measure the overflow", out)
        self.assertNotIn("Ship a wave", out)
        self.assertIn("1 of 4 entries", out)

    def test_app_specific_entries_come_first(self):
        rc, out = run(["--areas", "frontend,db,booking"], self.lessons)
        self.assertEqual(rc, 0)
        self.assertLess(out.index("Number a migration"), out.index("Measure the overflow"))
        rc, out = run(["--areas", "frontend,ship"], self.lessons)
        self.assertLess(out.index("Measure the overflow"), out.index("Ship a wave"))  # a tie keeps the log order

    def test_continuation_lines_follow_their_entry(self):
        rc, out = run(["--areas", "frontend"], self.lessons)
        self.assertEqual(rc, 0)
        self.assertIn("a continuation line of the frontend entry", out)
        self.assertNotIn("a note line", out)

    def test_cap_says_what_was_left_out(self):
        rc, out = run(["--areas", "db,frontend,ship,process", "--max", "2"], self.lessons)
        self.assertEqual(rc, 0)
        self.assertEqual(len(re.findall(r"^- \[area:", out, re.M)), 2)
        self.assertIn("2 more matching entries left out", out)

    def test_char_cap(self):
        rc, out = run(["--areas", "db,frontend,ship,process", "--max-chars", "200"], self.lessons)
        self.assertEqual(rc, 0)
        self.assertIn("more matching entries left out", out)

    def test_unknown_area_is_refused(self):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            rc, _ = run(["--areas", "nonsense"], self.lessons)
        self.assertEqual(rc, 2)

    def test_no_area_prints_a_note(self):
        rc, out = run(["--paths", "README"], self.lessons)
        self.assertEqual(rc, 0)
        self.assertIn("no area matched", out)


class CommittedFiles(unittest.TestCase):
    """The committed log and its skill agree with the tag list."""

    def test_every_entry_has_known_tags(self):
        text = fa.LESSONS.read_text(encoding="utf-8")
        entries = fa.parse_entries(text)
        self.assertTrue(entries)
        for tags, body in entries:
            with self.subTest(entry=body[:80]):
                self.assertTrue(tags, "entry without an [area:...] tag")
                self.assertTrue(set(tags) <= set(fa.AREAS), f"unknown tag in {tags}")

    def test_skill_lists_the_same_tags(self):
        skill = (fa.ROOT / "skill" / "aa-lessons" / "SKILL.md").read_text(encoding="utf-8")
        listed = set(re.findall(r"^\| `([a-z-]+)` \|", skill, re.M))
        self.assertEqual(listed, set(fa.AREAS))


if __name__ == "__main__":
    unittest.main()
