"""Tests for artifact_publish_guard.py (AA-1425 C): no browser dialog in a published page.

Run: python3 .claude/hooks/test_artifact_publish_guard.py   (root CI: Docs lint, "Claude hook tests")
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artifact_publish_guard as g  # noqa: E402

MCP = "mcp__claude-artifacts__"
BAD = """<!DOCTYPE html><button onclick="if(confirm('Approve all?')) approveAll()">Approve all</button>"""
TWO_STEP = """<!DOCTYPE html><p>No confirm() dialog here: tap twice to confirm (the second tap approves).</p>
<button id="all">Approve all</button>
<script>
// window.confirm( is blocked in the frame
let armed = false
document.getElementById('all').onclick = e => {
  if (!armed) { armed = true; e.target.textContent = 'Tap again to confirm'; return }
  approveAll()
}
dialog.prompt('x'); showAlert('saved'); confirmAll()
</script>"""


def publish(content: str) -> str | None:
    return g.check({"tool_name": MCP + "publish_version", "tool_input": {"content": content}})


class ArtifactPublishGuardTest(unittest.TestCase):
    def test_a_browser_dialog_in_a_page_is_refused(self):
        self.assertIn("content calls confirm()", publish(BAD))
        for js in ("if (window.confirm('x')) go()", "alert('saved')", "const n = prompt('Why?')", "ok = !confirm (q)",
                   "function confirm(q) {}\nwindow.confirm('x')"):
            with self.subTest(js=js):
                self.assertIsNotNone(publish(f"<html><script>\n{js}\n</script></html>"))

    def test_a_script_end_tag_with_extra_text_still_ends_the_script(self):
        self.assertIsNotNone(publish("<html><script>confirm('a')</script\t\n bar></html>"))
        self.assertIsNone(publish("<html><script>go()</script\t\n bar><p>The text says confirm(x)</p></html>"))

    def test_an_in_page_two_step_button_passes(self):
        self.assertIsNone(publish(TWO_STEP))
        self.assertIsNone(publish("<html><script>const confirm = async q => ask(q)\nconfirm('x')</script></html>"))
        self.assertIsNone(publish("<html><script>function alert(t) { toast(t) }\nalert('x')</script></html>"))

    def test_edits(self):
        edit = {"edits": [{"old_text": "a", "new_text": "b"}, {"old_text": "c", "new_text": "if (confirm('x')) go()"}]}
        self.assertIn("edits[1].new_text", g.check({"tool_name": MCP + "edit_version", "tool_input": edit}))
        edit["edits"][1]["new_text"] = "<p>We confirm (by mail) within a day.</p>"
        self.assertIsNone(g.check({"tool_name": MCP + "edit_version", "tool_input": edit}))

    def test_an_edit_of_script_code_that_builds_html(self):
        def edit(text: str) -> str | None:
            return g.check({"tool_name": MCP + "edit_version", "tool_input": {"edits": [{"old_text": "a",
                                                                                         "new_text": text}]}})

        for js in ("el.innerHTML = '<b>hi</b>';\nif (confirm('Approve all?')) go()",
                   "function f(){ if(!window.confirm(`Delete <b>${n}</b>?`)) return }",
                   'row.innerHTML = "<td class=\\"x\\">" + n + "</td>"; const why = prompt("Why?")',
                   "for (let i = 0; i<n && m>0; i++) alert(i)",
                   "if (confirm('x')) go()\n</script>\n<p>End</p>",
                   "onclick=\"if(confirm('x'))go()\">Approve all</button>",
                   "if(confirm('x'))go()\">Approve all</button>",
                   "<button onclick=\"alert('x')\">Go</button>", "<p>a</p><script>alert('x')"):
            with self.subTest(refused=js):
                self.assertIn("edits[0].new_text calls", edit(js) or "")
        for ok in ("<p>We confirm (by mail) within a day; don't reply, it's automatic.</p>",
                   "<p>A tap never calls confirm() or window.confirm() here.</p>",
                   "<p>Refused: <code>if (confirm('x')) go()</code>.</p>",
                   "el.innerHTML = '<b>Tap again to confirm</b>'; armed = true; dialog.prompt('x')",
                   "const confirm = async q => ask(`<b>${q}</b>`)\nconfirm('x')"):
            with self.subTest(passes=ok):
                self.assertIsNone(edit(ok))

    def test_files(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "page.html").write_text(TWO_STEP, encoding="utf-8")
            (Path(d) / "app.js").write_text("export const ask = () => confirm('x')\n", encoding="utf-8")
            (Path(d) / "notes.txt").write_text("confirm('x')", encoding="utf-8")

            def files(*names: str) -> str | None:
                return g.check({"tool_name": MCP + "publish_files", "cwd": d, "tool_input": {
                    "files": [{"as": n, "path": f"{d}/{n}"} for n in names]}})

            self.assertIsNone(files("page.html", "notes.txt", "gone.html"))
            self.assertIn("app.js calls confirm()", files("page.html", "app.js"))
            # the built-in Artifact tool names one page by file_path
            (Path(d) / "bad.html").write_text(BAD, encoding="utf-8")
            art = {"tool_name": "Artifact", "cwd": d, "tool_input": {"file_path": "bad.html"}}
            self.assertIn("bad.html calls confirm()", g.check(art))
            art["tool_input"] = {"action": "read", "url": "https://example.test/a"}
            self.assertIsNone(g.check(art))

    def test_other_tools_pass(self):
        for tool in (MCP + "read_artifact", "mcp__claude_ai_Notion__notion-update-page", "Write"):
            self.assertIsNone(g.check({"tool_name": tool, "tool_input": {"content": BAD}}))

    def test_wrapper_exit_codes(self):
        def run(payload: str) -> subprocess.CompletedProcess:
            return subprocess.run([str(HERE / "artifact-publish-guard.sh")], input=payload, text=True,
                                  capture_output=True, timeout=30)

        bad = {"tool_name": MCP + "publish_version", "tool_input": {"content": BAD + "x" * 200_000}}
        r = run(json.dumps(bad))
        self.assertEqual(r.returncode, 2)
        self.assertIn("BLOCKED by artifact_publish_guard", r.stderr)
        bad["tool_input"]["content"] = TWO_STEP
        self.assertEqual(run(json.dumps(bad)).returncode, 0)
        self.assertEqual(run("not json").returncode, 0)


if __name__ == "__main__":
    unittest.main()
