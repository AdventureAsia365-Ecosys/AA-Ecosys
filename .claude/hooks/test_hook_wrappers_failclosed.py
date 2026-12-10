"""The PreToolUse guard wrappers fail closed (AA-1209, S310 hook test H1 + M3).

Each case runs the real wrapper as Claude Code does (JSON on stdin) and reads its exit code: 0 lets the call go on, 2
refuses it, anything else is a non-blocking error (the call goes on). Repros of the S310 report:
  - H1: a hook input over 128 KiB (one argv argument's limit) made python fail in three bash wrappers and they let
    a subagent's push, a subagent's MCP write and an edit of a vendored kit core file through;
  - M3: a broken python (HOOK_PYTHON points at a script that exits 127, as a missing interpreter does) let every
    guard through; malformed plan.json / kit-lanes.json made the lane guard crash with exit 1 (the lane went on).
Invented commands, paths and payloads only; nothing in a payload is ever run. A fake project root keeps the guard
logs out of the real .tmp-session. Run: python3 .claude/hooks/test_hook_wrappers_failclosed.py
"""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parent
BIG = "x" * 200_000  # over the 128 KiB argv limit
PUSH = "git " + "push origin HEAD"  # split so this file's own text never reads as the command
PKILL = "pk" + "ill -f uvicorn"
PII = "ps" + "ql -h db.example -c 'SELECT t.email_enc FROM crm.traveler t'"
PARTNER_CORE = "/ws/apps/AA-Partner/web/app/_kit/core/Button.tsx"


def payload(tool: str, tool_input: dict, sub: bool = True, **extra) -> str:
    d = {"session_id": "s", "hook_event_name": "PreToolUse", "cwd": "/", "tool_name": tool, "tool_input": tool_input}
    if sub:
        d["agent_id"] = "agent-test-1"
    d.update(extra)
    return json.dumps(d)


def lane_input(goal: str = "invented lane goal") -> dict:
    return {"scriptPath": "/ws/tools/workflows/lane.js",
            "args": {"key": "l1", "goal": goal, "session": "S900", "date": "2026-12-10"}}


class WrapperCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "root"
        (self.root / ".tmp-session").mkdir(parents=True)
        self.broken = Path(self.tmp.name) / "broken-python"
        self.broken.write_text("#!/bin/sh\nexit 127\n", encoding="utf-8")
        self.broken.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_hook(self, hook: str, data: str, broken: bool = False) -> subprocess.CompletedProcess:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "AA_"))}
        env.update(CLAUDE_PROJECT_DIR=str(self.root), AWS_CONFIG_FILE="/dev/null",
                   AWS_SHARED_CREDENTIALS_FILE="/dev/null", AWS_EC2_METADATA_DISABLED="true")
        env.pop("HOOK_PYTHON", None)
        if broken:
            env["HOOK_PYTHON"] = str(self.broken)
        return subprocess.run([str(HOOKS / hook)], input=data, capture_output=True, text=True, env=env, timeout=60)

    def assertRc(self, want: int, hook: str, data: str, broken: bool = False):
        r = self.run_hook(hook, data, broken)
        self.assertEqual(r.returncode, want, f"{hook} broken={broken}: rc={r.returncode} stderr={r.stderr[:300]}")
        return r


class BigPayloadTest(WrapperCase):
    """H1: a 200 KB hook input is read on stdin, so the guard still decides."""

    def test_subagent_push_with_200kb_command(self):
        self.assertRc(2, "subagent-guardrails.sh", payload("Bash", {"command": f"{PUSH} ; echo {BIG}"}))

    def test_subagent_mcp_write_with_200kb_body(self):
        self.assertRc(2, "subagent-mcp-guardrails.sh",
                      payload("mcp__claude_ai_Linear__save_issue", {"title": "t", "description": BIG}))

    def test_kit_core_write_of_200kb(self):
        r = self.assertRc(2, "kit-core-edit-guard.sh",
                          payload("Write", {"file_path": PARTNER_CORE, "content": BIG}, sub=False))
        self.assertIn("canonical copy", r.stderr)

    def test_shell_guard_with_200kb_command(self):
        self.assertRc(2, "aa-shell-guard.sh", payload("Bash", {"command": f"{PKILL} # {BIG}"}))

    def test_pii_guard_with_200kb_command(self):
        self.assertRc(2, "pilot-pii-guard.sh", payload("Bash", {"command": f"{PII} # {BIG}"}, sub=False))

    def test_lane_guard_with_200kb_goal(self):
        # no plan.json in the fake root: the plan gate refuses the lane
        self.assertRc(2, "lane-start-guard.sh", payload("Workflow", lane_input("AA-1 " + BIG), sub=False))

    def test_big_harmless_payloads_still_pass(self):
        self.assertRc(0, "subagent-guardrails.sh", payload("Bash", {"command": f"echo {BIG}"}))
        self.assertRc(0, "subagent-mcp-guardrails.sh",
                      payload("mcp__claude_ai_Linear__get_issue", {"id": "x", "note": BIG}))
        self.assertRc(0, "kit-core-edit-guard.sh",
                      payload("Write", {"file_path": "/ws/docs/x.md", "content": BIG}, sub=False))
        self.assertRc(0, "aa-shell-guard.sh", payload("Bash", {"command": f"echo {BIG}"}))
        self.assertRc(0, "pilot-pii-guard.sh", payload("Bash", {"command": f"echo {BIG}"}, sub=False))


class BrokenPythonTest(WrapperCase):
    """M3: when the interpreter fails, a subagent call, a lane launch and a kit core edit are refused; the
    orchestrator's other calls go on (a broken python must not lock the main session out)."""

    def test_subagent_guardrails(self):
        self.assertRc(2, "subagent-guardrails.sh", payload("Bash", {"command": PUSH}), broken=True)
        self.assertRc(2, "subagent-guardrails.sh", payload("Bash", {"command": "git status"}), broken=True)
        self.assertRc(0, "subagent-guardrails.sh", payload("Bash", {"command": PUSH}, sub=False), broken=True)

    def test_subagent_mcp_guardrails(self):
        self.assertRc(2, "subagent-mcp-guardrails.sh", payload("mcp__claude_ai_Linear__save_issue", {}), broken=True)
        self.assertRc(0, "subagent-mcp-guardrails.sh", payload("mcp__claude_ai_Linear__save_issue", {}, sub=False),
                      broken=True)

    def test_kit_core_edit_guard(self):
        r = self.assertRc(2, "kit-core-edit-guard.sh", payload("Write", {"file_path": PARTNER_CORE, "content": "x"},
                                                                sub=False), broken=True)
        self.assertIn("canonical copy", r.stderr)
        self.assertRc(2, "kit-core-edit-guard.sh",
                      payload("Edit", {"file_path": "web/ui/core/x.ts", "old_string": "a", "new_string": "b"},
                              sub=False), broken=True)
        for path in ("/ws/docs/x.md", "/ws/apps/AA-CIS-App/frontend/app/_kit/core/Button.tsx"):
            self.assertRc(0, "kit-core-edit-guard.sh", payload("Write", {"file_path": path, "content": "x"},
                                                               sub=False), broken=True)
        self.assertRc(0, "kit-core-edit-guard.sh", payload("Read", {"file_path": PARTNER_CORE}, sub=False),
                      broken=True)

    def test_aa_shell_guard(self):
        self.assertRc(2, "aa-shell-guard.sh", payload("Bash", {"command": "ls"}), broken=True)
        self.assertRc(127, "aa-shell-guard.sh", payload("Bash", {"command": "ls"}, sub=False), broken=True)

    def test_pilot_pii_guard(self):
        self.assertRc(2, "pilot-pii-guard.sh", payload("Bash", {"command": "ls"}), broken=True)
        self.assertRc(127, "pilot-pii-guard.sh", payload("Bash", {"command": "ls"}, sub=False), broken=True)

    def test_lane_start_guard(self):
        self.assertRc(2, "lane-start-guard.sh", payload("Workflow", lane_input(), sub=False), broken=True)
        named = {"name": "aa-lane", "args": {}}
        self.assertRc(2, "lane-start-guard.sh", payload("Workflow", named, sub=False), broken=True)
        other = {"scriptPath": "/ws/tools/workflows/research.js", "args": {}}
        self.assertRc(127, "lane-start-guard.sh", payload("Workflow", other, sub=False), broken=True)


class MalformedInputTest(WrapperCase):
    """M3 / WF-7: input python can read but the gates choke on."""

    def write_plan(self, text: str | bytes):
        p = self.root / "docs" / "backlog" / "tracker" / "plan.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        (p.write_bytes if isinstance(text, bytes) else p.write_text)(text)

    def test_lane_refused_on_bad_plan_shapes(self):
        for plan in ("[]", '{"session": "S900", "issues": "AA-1"}', b"\xff\xfe{}",
                     '{"session": "S900", "issues": ["AA-1"]}'):
            with self.subTest(plan=plan):
                self.write_plan(plan)
                r = self.assertRc(2, "lane-start-guard.sh", payload("Workflow", lane_input("AA-1 fix"), sub=False))
                self.assertIn("BLOCKED by lane_start_guard", r.stderr)

    def test_lane_refused_on_bad_kit_lanes_file(self):
        self.write_plan('{"session": "S900", "issues": []}')
        (self.root / ".tmp-session" / "kit-lanes.json").write_text('{"S900": ["l0"]}', encoding="utf-8")
        r = self.assertRc(2, "lane-start-guard.sh", payload("Workflow", lane_input("kit core tokens"), sub=False))
        self.assertIn("internal error", r.stderr)
        log = (self.root / ".tmp-session" / "guard-hits.log").read_text(encoding="utf-8")
        self.assertIn('"rule": "INTERNAL"', log)

    def test_lane_refused_on_unreadable_input(self):
        raw = payload("Workflow", lane_input(), sub=False)[:-1]  # truncated JSON
        self.assertRc(2, "lane-start-guard.sh", raw)
        self.assertRc(0, "lane-start-guard.sh", "not json")

    def test_non_object_inputs_pass_cleanly(self):
        # WF-7: valid JSON that is not a hook object (no traceback, no exit 1) for the orchestrator
        for hook in ("aa-shell-guard.sh", "lane-start-guard.sh", "kit-core-edit-guard.sh"):
            for raw in ("[]", json.dumps({"tool_name": "Bash", "tool_input": "ls"})):
                with self.subTest(hook=hook, raw=raw):
                    self.assertRc(0, hook, raw)

    def test_subagent_with_string_tool_input_is_refused(self):
        raw = json.dumps({"agent_id": "agent-test-1", "tool_name": "Bash", "tool_input": PUSH})
        self.assertRc(2, "subagent-guardrails.sh", raw)

    def test_shell_guard_reads_a_numeric_cwd(self):
        # S310 C11: cwd 123 made an internal error and the merge went through
        merge = "gh pr " + "merge 12 --squash"
        self.assertRc(2, "aa-shell-guard.sh", payload("Bash", {"command": merge}, sub=False, cwd=123))


if __name__ == "__main__":
    unittest.main()
