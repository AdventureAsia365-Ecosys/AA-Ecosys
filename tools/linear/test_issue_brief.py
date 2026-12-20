"""Offline tests of issue_brief.py (AA-1425, S314)."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import issue_brief as b  # noqa: E402

DESC = """## Problem
Long text with <issue id="x" label="AA-11" href="https://linear.app/aa-ecosys/issue/AA-11/some-title" />.

## Done when

- [ ] First line, see [AA-12](https://linear.app/aa-ecosys/issue/AA-12/other).
- [ ] Second line.

>>> Agent notes
* hidden detail
>>>
"""


def issue(**kw) -> dict:
    base = {"identifier": "AA-10", "title": "[Area] Title", "description": DESC, "url": "u", "priorityLabel": "High",
            "dueDate": None, "updatedAt": "2026-12-16T00:00:00Z", "state": {"name": "Todo"}, "project": {"name": "Core"},
            "parent": None, "comments": {"nodes": [
                {"body": "old", "createdAt": "2026-12-01T00:00:00Z", "user": {"name": "A"}},
                {"body": "n" * 50, "createdAt": "2026-12-15T00:00:00Z", "user": None}]}}
    return {**base, **kw}


class BriefTest(unittest.TestCase):
    def test_done_when_only_with_plain_issue_ids(self):
        self.assertEqual(b.section(DESC), "- [ ] First line, see AA-12.\n- [ ] Second line.")
        self.assertIn("AA-11.", b.plain(DESC))

    def test_newest_comment_first_and_cut(self):
        out = b.brief(issue(), comments=1, chars=20)
        self.assertIn("Comment 2026-12-15 (integration), 2 in all:", out)
        self.assertIn("[30 more characters]", out)
        self.assertNotIn("old", out)
        self.assertNotIn("hidden detail", out)

    def test_a_number_with_a_unit_and_no_setting_warns(self):
        # AA-1449: a Done-when or Scope line naming a number with a unit and no "setting" is printed as a WARN line.
        desc = ("## Scope\n- Keep a held quote 30 days.\n- Cap at 5 USD per run (setting cis.zz.cap_usd).\n"
                "## Done when\n- Retry 3 times within 24h.\n- 90% of rows match, see S279 and 20/12/2026.\n"
                "- Giữ 14 ngày, tháng 12 năm 2026 thì xong.\n- Ship 2 PRs.\n")
        warns = b.settings_warnings(desc)
        self.assertEqual(warns, [
            "WARN done when: a number with a unit and no 'setting': - Retry 3 times within 24h.",
            "WARN done when: a number with a unit and no 'setting': - 90% of rows match, see S279 and 20/12/2026.",
            "WARN done when: a number with a unit and no 'setting': - Giữ 14 ngày, tháng 12 năm 2026 thì xong.",
            "WARN scope: a number with a unit and no 'setting': - Keep a held quote 30 days.",
        ])
        self.assertIn("  WARN done when", b.brief(issue(description=desc)))
        self.assertEqual(b.unsettled_numbers("S279, AA-1449, 20/12/2026, tháng 12 năm 2026, 3 lanes"), [])
        self.assertNotIn("WARN", b.brief(issue()))

    def test_missing_parts_are_named(self):
        out = b.brief(issue(description=None, comments={"nodes": []}))
        self.assertIn("(no Done-when section)", out)
        self.assertIn("No comments.", out)

    def test_save_writes_the_pack_shape_and_missing_issue_exits_1(self):
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as out:
            rc = b.main(["AA-10", "AA-99", "--save", tmp], fetch=lambda i: issue() if i == "AA-10" else None)
            saved = json.loads(Path(tmp, "AA-10.json").read_text(encoding="utf-8"))
        self.assertEqual(rc, 1)
        self.assertIn("AA-99  not found", out.getvalue())
        self.assertEqual((saved["id"], saved["status"], len(saved["comments"])), ("AA-10", "Todo", 2))

    def test_no_mutation_in_the_source(self):
        self.assertNotRegex(b.QUERY, r"(?i)\bmutation\b")

    def test_bad_id_is_refused(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            b.main(["1158"], fetch=lambda i: None)


if __name__ == "__main__":
    unittest.main()
