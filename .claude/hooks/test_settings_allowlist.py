"""The permission allowlist of .claude/settings.json stays short, read-only and pattern-based (AA-1274, S300 P7).

Fails when the allow list grows past the budget, carries a one-off entry (a .tmp-session or absolute path, a PR or run
number, an inline env assignment, a key-like value), pre-approves a write (apply, merge, push, rm, env rm, workflow
run, an orchestrator ship tool) or any program at all, or when a deny rule of root #120 is dropped.
Run: python3 .claude/hooks/test_settings_allowlist.py   (root CI: Docs lint, "Claude hook tests")
A local file: python3 .claude/hooks/settings_allowlist.py .claude/settings.local.json
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import settings_allowlist as sa  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = ROOT / ".claude" / "settings.json"


def load() -> dict:
    return json.loads(SETTINGS.read_text(encoding="utf-8"))


def settings_with(allow: list[str], deny: list[str] | None = None, env: dict | None = None) -> dict:
    return {"permissions": {"allow": allow, "deny": list(sa.BASELINE_DENY) if deny is None else deny},
            "env": env or {}}


class CommittedSettingsTest(unittest.TestCase):
    def test_committed_settings_are_clean(self):
        self.assertEqual(sa.check_settings(load()), [])

    def test_allow_is_within_budget_and_not_empty(self):
        allow = load()["permissions"]["allow"]
        self.assertGreater(len(allow), 0)
        self.assertLessEqual(len(allow), sa.ALLOW_BUDGET)

    def test_baseline_deny_rules_are_kept(self):
        deny = load()["permissions"]["deny"]
        for rule in sa.BASELINE_DENY:
            self.assertIn(rule, deny)

    def test_no_allow_rule_matches_a_dangerous_command(self):
        for rule in load()["permissions"]["allow"]:
            body = sa.bash_body(rule)
            if body is None:
                continue
            rx = sa.rule_regex(body)
            for probe in sa.DANGEROUS_PROBES:
                self.assertIsNone(rx.match(probe), f"{rule} matches {probe!r}")

    def test_everyday_reads_are_pre_approved(self):
        bodies = [sa.bash_body(r) for r in load()["permissions"]["allow"] if sa.bash_body(r) is not None]
        for cmd in (
            "git status --short",
            "git log --oneline -5",
            "gh pr checks 12 --repo AdventureAsia365-Ecosys/AA-CIS-App --watch",
            "aws sts get-caller-identity --profile aa365-admin",
            "aws ecs describe-services --cluster c --services s --profile aa365-admin --region us-west-1",
            "curl -s https://api-cis.lumiguides.it.com/health/ready",
            "python3 tools/github/guard_runs.py --json",
            "python3 -m pytest -x -q tests/unit",
            "ruff format --check .",
        ):
            self.assertTrue(any(sa.rule_regex(b).match(cmd) for b in bodies), f"no allow rule for {cmd!r}")

    def test_hooks_still_wired(self):
        # The allowlist reset never touches the hooks: the guards of AA-1024 stay registered.
        cmds = json.dumps(load().get("hooks") or {})
        for name in ("subagent-guardrails.sh", "pilot-pii-guard.sh", "aa-shell-guard.sh", "lane-start-guard.sh",
                     "subagent-mcp-guardrails.sh", "kit-core-edit-guard.sh", "stop-dispatch.sh"):
            self.assertIn(name, cmds)


class RuleCheckTest(unittest.TestCase):
    """The checker refuses each kind of entry the S300 audit found in the accumulated lists."""

    def assert_refused(self, rule: str, why: str):
        findings = sa.check_rule(rule)
        self.assertTrue(any(why in f for f in findings), f"{rule}: expected '{why}' in {findings}")

    def test_write_patterns_are_refused(self):
        for rule in ("Bash(terraform apply:*)", "Bash(gh pr merge:*)", "Bash(git push:*)", "Bash(rm -rf:*)",
                     "Bash(vercel env rm:*)", "Bash(aws s3 rm:*)", "Bash(git rebase:*)"):
            self.assert_refused(rule, "write or control word")
        self.assert_refused("Bash(gh workflow run:*)", "write pattern")
        self.assert_refused("Bash(vercel env add:*)", "write pattern")
        self.assert_refused("Bash(sed -i:*)", "write pattern")

    def test_orchestrator_tools_are_refused(self):
        self.assert_refused("Bash(tools/github/as-app.sh:*)", "orchestrator tool")
        self.assert_refused("Bash(python3 tools/github/ship_wave.py:*)", "orchestrator tool")
        self.assert_refused("Bash(tools/ecs/ecsx.sh:*)", "orchestrator tool")

    def test_one_off_entries_are_refused(self):
        self.assert_refused("Bash(bash /home/user/projects/x/.tmp-session/S1/run.sh)", ".tmp-session")
        self.assert_refused("Bash(/home/user/venv/bin/python -m pytest:*)", "absolute path")
        self.assert_refused("Bash(gh pr view 1234:*)", "names a number")
        self.assert_refused("Bash(gh api repos/o/r/pulls/45/files)", "PR, issue or run")
        self.assert_refused("Bash(FOO=1 make test)", "env variable inline")

    def test_key_like_values_are_refused(self):
        self.assert_refused("Bash(curl -H x-api-key:sk-abcdef https://example.invalid)", "key-like")
        self.assert_refused("Bash(DEMO_SECRET=abc tool:*)", "key-like")

    def test_run_anything_rules_are_refused(self):
        for rule in ("Bash(python3:*)", "Bash(bash -c:*)", "Bash(env *)", "Bash(timeout:*)", "Bash(npx:*)"):
            self.assertTrue(sa.check_rule(rule), rule)
        self.assertTrue(sa.check_rule("Bash(*)"))

    def test_wildcard_spanning_a_push_is_refused(self):
        # A wildcard after `git -C` also matches `git -C <dir> push origin log`.
        self.assert_refused("Bash(git -C * log:*)", "dangerous command")

    def test_read_rules_pass(self):
        for rule in ("Bash(git status:*)", "Bash(aws ecs describe-* --profile *)", "Bash(gh run view:*)"):
            self.assertEqual(sa.check_rule(rule), [], rule)


class SettingsCheckTest(unittest.TestCase):
    def test_budget(self):
        allow = [f"Bash(tool{chr(97 + i % 26)}{i // 26} --flag)" for i in range(sa.ALLOW_BUDGET + 1)]
        findings = sa.check_settings(settings_with(allow))
        self.assertTrue(any("budget" in f for f in findings), findings)

    def test_dropped_deny_rule(self):
        deny = [r for r in sa.BASELINE_DENY if r != "Bash(gh auth token:*)"]
        findings = sa.check_settings(settings_with(["Bash(git status:*)"], deny=deny))
        self.assertTrue(any("deny lost Bash(gh auth token:*)" in f for f in findings), findings)

    def test_rule_in_allow_and_deny(self):
        findings = sa.check_settings(settings_with(["Bash(aws configure get:*)"]))
        self.assertTrue(any("both allow and deny" in f for f in findings), findings)

    def test_bypass_mode_and_key_env(self):
        data = settings_with([], env={"DEMO_TOKEN": "x"})
        data["permissions"]["defaultMode"] = "bypassPermissions"
        findings = sa.check_settings(data)
        self.assertTrue(any("bypassPermissions" in f for f in findings), findings)
        self.assertTrue(any("env DEMO_TOKEN" in f for f in findings), findings)

    def test_cli_on_a_local_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            local = Path(tmp) / "settings.local.json"
            local.write_text(json.dumps({"permissions": {"allow": ["Bash(git push:*)"]}}), encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                rc = sa.main([str(local)])
            self.assertEqual(rc, 1)
            self.assertIn("write or control word 'push'", out.getvalue())
            # a local file has no deny list of its own: no "deny lost" finding
            self.assertNotIn("deny lost", out.getvalue())
            clean = Path(tmp) / "clean.local.json"
            clean.write_text(json.dumps({"permissions": {"allow": ["Bash(git status:*)"]}}), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(sa.main([str(clean)]), 0)


if __name__ == "__main__":
    unittest.main()
