"""Run: python3 -m unittest discover -s tools/jira -p 'test_*.py' (stdlib, offline)."""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_comment_html as c  # noqa: E402

TABLE = "<table><tbody><tr><td>a</td></tr></tbody></table>"


class CommentHtmlTest(unittest.TestCase):
    def test_table_in_a_list_item_is_found(self):
        self.assertEqual(c.nested_tables(f"<ol>\n<li>x{TABLE}</li></ol>"), [2])
        self.assertEqual(c.nested_tables(f"<ul><li><p>x</p><div>{TABLE}</div></li></ul>"), [1])
        self.assertEqual(c.nested_tables(f"<ol><li>one<li>two {TABLE}</ol>"), [1])  # </li> left out

    def test_top_level_table_passes(self):
        for html in (TABLE, f"<p><strong>1. Prices</strong></p>{TABLE}", f"<ol><li>one</li></ol>{TABLE}",
                     "<table><tr><td><ul><li>a list in a cell</li></ul></td></tr></table>", "plain text"):
            self.assertEqual(c.nested_tables(html), [], html)

    def run_hook(self, body: str) -> subprocess.CompletedProcess:
        event = {"tool_name": "mcp__claude_ai_Atlassian__addOrEditJiraIssueComment",
                 "tool_input": {"issueIdOrKey": "PR-1", "comment": {"body": body}}}
        return subprocess.run([sys.executable, str(Path(c.__file__))], input=json.dumps(event), capture_output=True,
                              text=True, timeout=30)

    def test_as_a_pretooluse_hook(self):
        r = self.run_hook(f"<ol><li>x{TABLE}</li></ol>")
        self.assertEqual(r.returncode, 2)
        self.assertIn("<p><strong>1. ...</strong></p>", r.stderr)
        self.assertEqual(self.run_hook(TABLE).returncode, 0)


if __name__ == "__main__":
    unittest.main()
