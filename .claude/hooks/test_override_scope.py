"""Override switches and caller identity of the Bash guards (AA-1209, S310 hook test M2 + F05).

Repros of the S310 report (docs/audits/2026-12-10-S310-hooks-test/README.md, M2 and run_failopen.py F05):
  - `AA_RAM_OVERRIDE=1 true; cd <lane> && pytest -n 8 tests/unit` and `AA_ECSX_BYPASS=1 true; aws ecs execute-command`
    passed: the prefix sat on `true` but covered the whole line;
  - a subagent set AA_RAM_OVERRIDE / AA_UAT_DISCARD_TAKES / AA_SKIP_GITLEAKS / AA_ECSX_BYPASS and both guards passed;
    the "ECS-1 override" log line had no agent_id;
  - the orchestrator's AA_ECSX_BYPASS (the tech lead's switch) passed without any human seeing it;
  - an empty agent_id was read as the main session.
Invented paths and payloads only; nothing in a payload is ever run. A fake project root keeps the guard log out of the
real .tmp-session. Run: python3 .claude/hooks/test_override_scope.py
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aa_shell_guard as g  # noqa: E402

NO_PROC = Path("/nonexistent-proc")  # memory unreadable: only the deterministic part of RAM-1 runs
PUSH = "git " + "push origin HEAD"  # split so this file's own text never reads as the command
ECS = "aws ecs " + "execute-command --cluster c --task t --interactive --command sh"
LANE = "/ws/.tmp-session/wt/s999-l1-lanterns"
SWITCHES = ("AA_ECSX_BYPASS", "AA_RAM_OVERRIDE", "AA_UAT_DISCARD_TAKES", "AA_SKIP_GITLEAKS")


def clean_env(root: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "AA_", "HOOK_PYTHON"))}
    env.update(CLAUDE_PROJECT_DIR=str(root), AWS_CONFIG_FILE="/dev/null", AWS_SHARED_CREDENTIALS_FILE="/dev/null",
               AWS_EC2_METADATA_DISABLED="true")
    return env


def payload(cmd: str, agent=None, tool: str = "Bash", cwd: str = "/", **extra) -> str:
    d = {"session_id": "sess-invented-1", "hook_event_name": "PreToolUse", "cwd": cwd, "tool_name": tool,
         "tool_input": {"command": cmd} if tool == "Bash" else {"q": "x"}}
    if agent is not ...:
        d["agent_id"] = agent
    d.update(extra)
    return json.dumps(d)


class ScopeTest(unittest.TestCase):
    """A switch counts only as the prefix of the one command it covers."""

    def lane_rule(self, cmd: str, subagent: bool = False):
        with tempfile.TemporaryDirectory() as d, unittest.mock.patch.object(g, "HITS_LOG", Path(d) / "hits.log"):
            r = g.check(cmd, cwd=Path("/ws"), proc=NO_PROC, subagent=subagent)
        return (r.rule, r.ask) if r else None

    def test_switch_on_another_command_does_not_count(self):
        for cmd in (
            f"AA_RAM_OVERRIDE=1 true; cd {LANE} && pytest -n 8 tests/unit",
            f"AA_RAM_OVERRIDE=1; cd {LANE} && pytest -n 8 tests/unit",
            f"AA_RAM_OVERRIDE=1 ls && pytest -n 8 {LANE}/tests/unit",
            f"env AA_RAM_OVERRIDE=1 pytest -n 8 {LANE}/tests/unit",
            f"AA_RAM_OVERRIDE=1 pytest -n 8 {LANE}/tests/unit; pytest -n 8 {LANE}/tests/unit",
            f"(AA_RAM_OVERRIDE=1 pytest -n 8 {LANE}/tests/unit)",
        ):
            self.assertEqual(self.lane_rule(cmd), ("RAM-1", False), cmd)

    def test_switch_on_its_own_command_counts(self):
        for cmd in (
            f"AA_RAM_OVERRIDE=1 pytest -n 8 {LANE}/tests/unit",
            f"cd {LANE} && AA_RAM_OVERRIDE=1 pytest -n 8 tests/unit 2>&1 | tail -5",
            f"AA_RAM_OVERRIDE=1 bash -c 'cd {LANE} && pytest tests/unit'",
            f"X=2 AA_RAM_OVERRIDE=1 pytest -q {LANE}/tests/unit | grep -c passed",
        ):
            self.assertIsNone(self.lane_rule(cmd), cmd)

    def test_a_subagent_switch_never_counts(self):
        self.assertEqual(self.lane_rule(f"AA_RAM_OVERRIDE=1 pytest -n 8 {LANE}/tests/unit", subagent=True),
                         ("RAM-1", False))
        self.assertEqual(self.lane_rule(f"AA_ECSX_BYPASS=1 {ECS}", subagent=True), ("ECS-1", False))

    def test_ecs_bypass_on_another_command_is_refused(self):
        self.assertEqual(self.lane_rule(f"AA_ECSX_BYPASS=1 true; {ECS}"), ("ECS-1", False))
        self.assertEqual(self.lane_rule(f"AA_ECSX_BYPASS=1 {ECS}"), ("ECS-1", True))

    def test_exported_switch_is_refused(self):
        for cmd in (
            "export AA_SKIP_GITLEAKS=1; " + PUSH,
            "export AA_RAM_OVERRIDE=1",
            "export AA_UAT_DISCARD_TAKES",
            "declare -x AA_ECSX_BYPASS=1",
            "typeset -x AA_RAM_OVERRIDE=1",
            'export "AA_SKIP_GITLEAKS=1"',
            "echo AA_SKIP_GITLEAKS=1 >> ~/.zshrc",
            "echo 'export AA_RAM_OVERRIDE=1' | tee -a $HOME/.bashrc",
        ):
            self.assertEqual(self.lane_rule(cmd), ("OVR-1", False), cmd)

    def test_mentions_and_other_exports_pass(self):
        for cmd in (
            "grep -n 'export AA_SKIP_GITLEAKS=1' scripts/pre-push.sh",
            "declare AA_RAM_OVERRIDE_NOTE=1",
            "export PATH=$PATH:/opt/x",
            "export AA_AWS_PROFILE=aa365-sso",
            "echo 'alias ll=ls' >> ~/.zshrc",
        ):
            self.assertIsNone(self.lane_rule(cmd), cmd)

    def test_prose_about_an_export_passes(self):
        """S310 review A1: the export check reads the skeleton, so quoted prose and a heredoc doc body pass; only a
        start-up file write reads the raw text."""
        for cmd in (
            'git commit -m "docs: never export AA_RAM_OVERRIDE=1, prefix one command"',
            "git commit -m 'never declare -x AA_ECSX_BYPASS' -m body",
            "cat > docs/x.md <<'EOF'\nOVR-1: an override switch exported (export AA_RAM_OVERRIDE=1) is refused.\nEOF",
            "cat > docs/y.md <<EOF\nexport AA_SKIP_GITLEAKS=1 covers every later command\nEOF",
            'echo "export AA_RAM_OVERRIDE=1" > /dev/null',
            'gh pr create --title "fix: refuse typeset -x AA_UAT_DISCARD_TAKES" --body "x"',
        ):
            self.assertIsNone(self.lane_rule(cmd), cmd)

    def test_quoted_or_shell_body_exports_still_refused(self):
        for cmd in (
            'export "AA_SKIP_GITLEAKS=1"',
            "export 'AA_RAM_OVERRIDE'=1",
            "export X=1 \"AA_ECSX_BYPASS=1\"",
            "declare -x 'AA_UAT_DISCARD_TAKES=1'",
            "bash -c 'export AA_RAM_OVERRIDE=1; pytest -q'",
            "bash <<'EOF'\nexport AA_SKIP_GITLEAKS=1\nEOF",
            "cat >> ~/.zshrc <<'EOF'\nexport AA_RAM_OVERRIDE=1\nEOF",
            "printf 'AA_SKIP_GITLEAKS=1\\n' >> ~/.bashrc",
        ):
            self.assertEqual(self.lane_rule(cmd), ("OVR-1", False), cmd)


class HookIoTest(unittest.TestCase):
    """The wrappers as Claude Code runs them: identity, the ask decision, the log line."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / ".tmp-session" / "S999").mkdir(parents=True)
        (self.root / ".tmp-session" / "S999" / "e.sh").write_text(f"#!/bin/bash\n{ECS}\n", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_hook(self, hook: str, data: str) -> subprocess.CompletedProcess:
        return subprocess.run([str(HERE / hook)], input=data, text=True, capture_output=True,
                              env=clean_env(self.root), timeout=30)

    def log(self) -> list[dict]:
        p = self.root / ".tmp-session" / "guard-hits.log"
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []

    def test_subagent_switches_are_refused_by_the_subagent_guard(self):
        cmds = [f"{s}=1 true" for s in SWITCHES] + [
            "AA_ECSX_BYPASS=1 bash .tmp-session/S310/e.sh",
            "AA_RAM_OVERRIDE=1 pytest -n 8",
            "AA_SKIP_GITLEAKS=1 git commit -m wip",
            "AA_UAT_DISCARD_TAKES=1 rm -rf out/takes",
            "X=1 true; export AA_SKIP_GITLEAKS=1",
            "export AA_RAM_OVERRIDE",
            "env AA_RAM_OVERRIDE=1 pytest",
            "declare -x AA_ECSX_BYPASS",
            "echo AA_SKIP_GITLEAKS=1 >> ~/.zshrc",
        ]
        for cmd in cmds:
            r = self.run_hook("subagent-guardrails.sh", payload(cmd, agent="agent-test-1"))
            self.assertEqual(r.returncode, 2, cmd)
            # the main session is never refused by this hook
            self.assertEqual(self.run_hook("subagent-guardrails.sh", payload(cmd, agent=...)).returncode, 0, cmd)
        for cmd in ("grep -rn AA_RAM_OVERRIDE .claude/hooks", "export AA_AWS_PROFILE=aa365-sso"):
            self.assertEqual(self.run_hook("subagent-guardrails.sh", payload(cmd, agent="a1")).returncode, 0, cmd)

    def test_subagent_switch_text_is_an_accepted_false_positive(self):
        """S310 review A3 (documented in 50-aa.txt): any subagent command holding `AA_<switch>=` text is refused,
        prose included; the name without `=` passes. Since AA-1425 J the arguments of a read-only reader are not
        matched, so a grep for the text passes; a reader prefixed with the switch is still refused."""
        for cmd in ('git commit -m "docs: AA_RAM_OVERRIDE=1 belongs to the orchestrator"',
                    "AA_SKIP_GITLEAKS=1 grep -n x scripts/pre-push.sh"):
            self.assertEqual(self.run_hook("subagent-guardrails.sh", payload(cmd, agent="a1")).returncode, 2, cmd)
        for cmd in ("grep -n AA_SKIP_GITLEAKS scripts/pre-push.sh", "grep -n 'AA_SKIP_GITLEAKS=' scripts/pre-push.sh"):
            self.assertEqual(self.run_hook("subagent-guardrails.sh", payload(cmd, agent="a1")).returncode, 0, cmd)
        text = (HERE / "subagent-guardrails.d" / "50-aa.txt").read_text(encoding="utf-8")
        self.assertIn("Accepted false positive", text)

    def test_subagent_ecs_bypass_is_refused_and_logged_with_its_agent(self):
        r = self.run_hook("aa-shell-guard.sh", payload("AA_ECSX_BYPASS=1 bash .tmp-session/S999/e.sh",
                                                       agent="agent-test-7", cwd=str(self.root)))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("ECS-1", r.stderr)
        entry = self.log()[-1]
        self.assertEqual((entry["rule"], entry["agent_id"], entry["session_id"]),
                         ("ECS-1", "agent-test-7", "sess-invented-1"))

    def test_orchestrator_ecs_bypass_is_refused_since_s311(self):
        # S311 D7: auto mode approved the hook's "ask" without a human, so the bypass is a hard refusal for Claude
        r = self.run_hook("aa-shell-guard.sh", payload("AA_ECSX_BYPASS=1 bash .tmp-session/S999/e.sh", agent=...,
                                                       cwd=str(self.root)))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertEqual(r.stdout.strip(), "")
        self.assertIn("ECS-1", r.stderr)
        self.assertIn("e.sh", r.stderr)
        rules = [(e["rule"], e["agent_id"], e["session_id"]) for e in self.log()]
        self.assertIn(("ECS-1 override", "", "sess-invented-1"), rules)
        self.assertIn(("ECS-1 bypass refused", "", "sess-invented-1"), rules)

    def test_empty_or_blank_agent_id_is_a_subagent(self):
        for agent in ("", "   ", "\t"):
            r = self.run_hook("subagent-guardrails.sh", payload(PUSH, agent=agent))
            self.assertEqual(r.returncode, 2, repr(agent))
            r = self.run_hook("subagent-mcp-guardrails.sh", payload("", agent=agent,
                                                                    tool="mcp__claude_ai_Linear__save_issue"))
            self.assertEqual(r.returncode, 2, repr(agent))
            r = self.run_hook("aa-shell-guard.sh", payload(f"AA_RAM_OVERRIDE=1 pytest -n 8 {LANE}/tests/unit",
                                                           agent=agent))
            self.assertEqual(r.returncode, 2, repr(agent))
        # no agent_id key (or null): the main session
        for agent in (..., None):
            self.assertEqual(self.run_hook("subagent-guardrails.sh", payload(PUSH, agent=agent)).returncode, 0)
            r = self.run_hook("subagent-mcp-guardrails.sh", payload("", agent=agent,
                                                                    tool="mcp__claude_ai_Linear__save_issue"))
            self.assertEqual(r.returncode, 0)

    def test_is_subagent(self):
        self.assertTrue(g.is_subagent({"agent_id": ""}))
        self.assertTrue(g.is_subagent({"agent_id": " "}))
        self.assertTrue(g.is_subagent({"agent_id": "a1"}))
        self.assertFalse(g.is_subagent({}))
        self.assertFalse(g.is_subagent({"agent_id": None}))


if __name__ == "__main__":
    unittest.main()
