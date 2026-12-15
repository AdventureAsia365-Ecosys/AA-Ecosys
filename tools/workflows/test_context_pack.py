"""Tests for tools/workflows/context_pack.py (AA-1425 slice A). Offline: temporary git repos, invented names only.

Run: python3 -m unittest discover -s tools/workflows -p 'test_*.py'
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import context_pack as cp  # noqa: E402

# S272: drop git's repo-local variables before any git call in a temporary repo (tools/github/test_git_env_isolation.py):
# a test run from a git hook inherits GIT_DIR and friends and would write to the real clone.
for _git_var in ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                 "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                 "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX", "GIT_SHALLOW_FILE",
                 "GIT_COMMON_DIR"):
    os.environ.pop(_git_var, None)

CONTEXT = """# Lantern-App — Repo Context

Lantern-App sells paper lanterns to tea houses.

## Run it locally

Start the kettle service first.

## Lantern pricing

Prices come from the wick table. ```not a fence``` stays text.

```sql
# not a heading inside a fence
SELECT 1;
```

### Pricing rounding

Round half up to the nearest copper coin.

## Tea house onboarding

Nothing about money here.
"""

DETAIL = """# Wick catalogue

## Wick sizes

Small, medium, large wicks; pricing uses the size.
"""

LESSONS = """# Lessons

## Working

- **Wick prices are settings** — the pricing cap was a literal (S1, AA-1). Guard: test x
- **Kettle starts first** — the kettle service was down (S2, AA-2). Guard: none: one-off
- **Unrelated lesson** — nothing to see (S3, AA-3). Guard: none: one-off

## Data

- **Migrations of the wick table run in order** — migration 7 ran before 6 (S4, AA-4). Guard: ci x
"""

ISSUE_MD = """# AA-9001 — Lantern pricing rounding

## Problem

Lantern prices round down.

## Done when

- [ ] Prices round half up (test).
- [ ] The wick table keeps its order.

## Related

Nothing.
"""


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                   env={"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
                        "GIT_COMMITTER_EMAIL": "t@example.invalid", "PATH": "/usr/bin:/bin", "HOME": str(repo)})


class PackTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.repo = base / "Lantern-App"
        (self.repo / "docs" / "context").mkdir(parents=True)
        (self.repo / "api" / "pricing").mkdir(parents=True)
        (self.repo / "CONTEXT.md").write_text(CONTEXT, encoding="utf-8")
        (self.repo / "docs" / "context" / "wick-catalogue.md").write_text(DETAIL, encoding="utf-8")
        (self.repo / "api" / "pricing" / "rounding.py").write_text("x = 1\n", encoding="utf-8")
        (self.repo / "api" / "kettle.py").write_text("y = 2\n", encoding="utf-8")
        git(self.repo, "init", "-q")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "init")
        self.root = base / "ws"
        (self.root / "skill" / "aa-lessons").mkdir(parents=True)
        (self.root / "skill" / "aa-lessons" / "lessons.md").write_text(LESSONS, encoding="utf-8")
        self.issue = base / "issue.md"
        self.issue.write_text(ISSUE_MD, encoding="utf-8")
        self.out = base / "out" / "pack.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *extra: str, paths=("api/pricing/**", "api/pricing/new_cap.py")) -> int:
        return cp.main(["AA-9001", "--issue-file", str(self.issue), "--repo", str(self.repo), "--root", str(self.root),
                        "--out", str(self.out), "--paths", *paths, *extra])

    def test_keywords_drop_generic_words_and_stem_plurals(self):
        self.assertEqual(cp.keywords(["api/pricing/**", "migrations/*.sql", "tests/unit/test_wick_rows.py"]),
                         ["pricing", "migration", "wick", "rows"])  # short words keep their s
        self.assertIn("aa-9001", cp.keywords([], "AA-9001"))
        self.assertIn("lantern", cp.keywords([], "", ["Lantern-App"]))

    def test_pack_holds_done_when_first_files_lessons_and_matching_sections(self):
        self.assertEqual(self.run_main(), 0)
        text = self.out.read_text(encoding="utf-8")
        # Done-when comes before the rest of the issue text and is not repeated there
        self.assertLess(text.index("### Done when"), text.index("### Issue text"))
        self.assertIn("Prices round half up", text)
        self.assertEqual(text.count("Prices round half up"), 1)
        # files: tracked matches plus a literal path that does not exist yet
        self.assertIn("- api/pricing/rounding.py", text)
        self.assertIn("- api/pricing/new_cap.py (new)", text)
        self.assertNotIn("api/kettle.py", text)
        # lessons: grep fallback (no tools/lessons/for_area.py in this root), unrelated entries left out
        self.assertIn("Wick prices are settings", text)
        self.assertNotIn("Unrelated lesson", text)
        self.assertIn("grep of skill/aa-lessons/lessons.md", text)
        # CONTEXT: first section always, pricing sections and the detail page, not the unrelated one
        self.assertIn("sells paper lanterns", text)
        self.assertIn("Lantern pricing", text)
        self.assertIn("Pricing rounding", text)
        self.assertIn("docs/context/wick-catalogue.md", text)
        self.assertNotIn("Nothing about money here", text)
        # a '#' line inside a code fence is not a heading
        self.assertIn("# not a heading inside a fence", text)
        self.assertNotIn("› # not a heading", text)
        self.assertIn("do not re-read the Linear issue, CONTEXT.md or", text)

    def test_heading_matches_rank_first(self):
        self.assertEqual(self.run_main(), 0)
        text = self.out.read_text(encoding="utf-8")
        self.assertLess(text.index("› ## Lantern pricing"), text.index("Wick sizes"))

    def test_size_cap_holds_and_cuts_are_named(self):
        big = CONTEXT + "\n".join(f"\n## Pricing note {i}\n\n" + ("pricing words " * 400) for i in range(30))
        (self.repo / "CONTEXT.md").write_text(big, encoding="utf-8")
        self.assertEqual(self.run_main("--max-bytes", "12000"), 0)
        data = self.out.read_bytes()
        self.assertLessEqual(len(data), 12000)
        text = data.decode("utf-8")
        self.assertIn("## Cut for size", text)
        self.assertRegex(text, r"Pricing note \d+\": (left out|cut at)")
        # the issue survives the cap
        self.assertIn("Prices round half up", text)

    def test_for_area_tool_is_used_when_present(self):
        tool = self.root / "tools" / "lessons" / "for_area.py"
        tool.parent.mkdir(parents=True)
        tool.write_text("import sys\nprint('- tagged lesson for ' + ' '.join(sys.argv[sys.argv.index('--paths') + 1:]))\n",
                        encoding="utf-8")
        self.assertEqual(self.run_main(), 0)
        text = self.out.read_text(encoding="utf-8")
        self.assertIn("- tagged lesson for api/pricing/** api/pricing/new_cap.py", text)
        self.assertIn("Chosen by: tools/lessons/for_area.py --paths", text)
        self.assertNotIn("Wick prices are settings", text)

    def test_json_issue_from_get_issue_with_comments(self):
        self.issue = Path(self.tmp.name) / "issue.json"
        self.issue.write_text(json.dumps({
            "id": "AA-9001", "title": "Lantern pricing rounding", "status": "Todo",
            "description": "## Problem\n\nRound down.\n\n## Done when\n\n- [ ] Half up.\n",
            "comments": [{"body": "Tea house asked twice."}],
        }), encoding="utf-8")
        self.assertEqual(self.run_main(), 0)
        text = self.out.read_text(encoding="utf-8")
        self.assertIn("# AA-9001 — Lantern pricing rounding", text)
        self.assertIn("Status: Todo", text)
        self.assertIn("- [ ] Half up.", text)
        self.assertIn("Tea house asked twice.", text)
        self.assertLess(text.index("Half up"), text.index("Round down"))

    def test_usage_errors(self):
        self.assertEqual(cp.main(["AA-9001", "--issue-file", "/nonexistent/x.md", "--repo", str(self.repo),
                                  "--out", str(self.out)]), 2)
        self.assertEqual(cp.main(["AA-9001", "--issue-file", str(self.issue), "--repo", "/nonexistent/repo",
                                  "--out", str(self.out)]), 2)
        self.assertEqual(cp.main(["9001", "--issue-file", str(self.issue), "--repo", str(self.repo),
                                  "--out", str(self.out)]), 2)
        self.assertEqual(self.run_main("--max-bytes", "100"), 2)

    def test_split_done_when_stops_at_the_next_heading_of_its_level(self):
        done, rest = cp.split_done_when(ISSUE_MD)
        self.assertTrue(done.startswith("## Done when"))
        self.assertNotIn("Related", done)
        self.assertIn("## Related", rest)
        self.assertEqual(cp.split_done_when("no section")[0], "")


if __name__ == "__main__":
    unittest.main()
