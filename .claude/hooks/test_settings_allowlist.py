"""The permission allowlist of .claude/settings.json stays short, read-only and pattern-based (AA-1274, S300 P7).

Fails when the allow list grows past the budget, carries a one-off entry (a .tmp-session or absolute path, a PR or run
number, an inline env assignment, a key-like value), pre-approves a write (apply, merge, push, rm, env rm, workflow
run, an orchestrator ship tool) or any program at all, puts a wildcard after a command whose options write a file or
run a command (git, ruff check, two docs tools), or when a deny rule of root #120 is dropped.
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
            if body is None or rule in sa.KEPT_WRITES:      # the kept writes are the tech lead's named exceptions
                continue
            rx = sa.rule_regex(body)
            for probe in sa.DANGEROUS_PROBES:
                self.assertIsNone(rx.match(probe), f"{rule} matches {probe!r}")

    def test_everyday_reads_are_pre_approved(self):
        bodies = [sa.bash_body(r) for r in load()["permissions"]["allow"] if sa.bash_body(r) is not None]
        for cmd in (
            "git fetch origin",
            "git branch --show-current",
            "gh pr checks 12 --repo AdventureAsia365-Ecosys/AA-CIS-App --watch",
            "aws sts get-caller-identity --profile aa365-admin",
            # AA-1004 (S305): the daily Identity Center profile and its one-line renew.
            "aws sts get-caller-identity --profile aa365-sso",
            "aws sso login --sso-session aa-mgmt-sso --no-browser",
            "curl -s https://api-cis.lumiguides.it.com/health/ready",
            "python3 tools/github/guard_runs.py --json",
            "ruff format --check .",
            "ruff check .",
        ):
            self.assertTrue(any(sa.rule_regex(b).match(cmd) for b in bodies), f"no allow rule for {cmd!r}")

    def test_git_reads_are_left_to_the_built_in_check(self):
        # git status / diff / log / show run without a prompt through Claude Code's built-in read-only check, which
        # looks at their flags; an allow rule for them would skip that check (S302 review).
        for rule in load()["permissions"]["allow"]:
            body = sa.bash_body(rule) or ""
            if body.startswith("git "):
                self.assertNotIn("*", body, rule)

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
                     "Bash(vercel env rm NAME:*)", "Bash(aws s3 rm:*)", "Bash(git rebase:*)"):
            self.assert_refused(rule, "write or control word")
        self.assert_refused("Bash(gh workflow run db-migrate.yml:*)", "write pattern")
        self.assert_refused("Bash(vercel env add NAME:*)", "write pattern")
        self.assert_refused("Bash(sed -i:*)", "write pattern")

    def test_only_the_kept_write_entries_pass(self):
        for rule in sa.KEPT_WRITES:
            self.assertEqual(sa.check_rule(rule), [], rule)
        # a variant of a kept entry is not the kept entry and is still refused
        self.assert_refused("Bash(/home/nghiep/projects/AA-Ecosys/tools/github/as-app.sh --repos AA-CIS-App:*)",
                            "orchestrator tool")
        self.assert_refused("Bash(gh workflow run deploy.yml:*)", "write pattern")
        self.assert_refused("Bash(python3 tools/github/ship_train.py:*)", "orchestrator tool")

    def test_orchestrator_tools_are_refused(self):
        self.assert_refused("Bash(tools/github/as-app.sh:*)", "orchestrator tool")
        self.assert_refused("Bash(python3 tools/github/ship_wave.py --allow-running-exec:*)", "orchestrator tool")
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
        for rule in ("Bash(git fetch origin)", "Bash(git worktree list)", "Bash(aws sts get-caller-identity --profile aa365-admin)",
                     "Bash(aws sts get-caller-identity --profile aa365-sso)",
                     "Bash(aws sso login --sso-session aa-mgmt-sso --no-browser)",
                     "Bash(gh run view:*)", "Bash(ruff check .)", "Bash(python3 tools/docs/check_frontmatter.py)"):
            self.assertEqual(sa.check_rule(rule), [], rule)

    def test_file_reading_and_writing_options_are_refused(self):
        # S302 review findings 1-3: a mid-pattern wildcard lets file:// read a credentials file into the output, and
        # the test runners take options that write or delete files or load any module.
        for rule in ("Bash(aws ecs describe-* --profile *)", "Bash(aws sts get-caller-identity --profile *)",
                     "Bash(python3 -m pytest:*)", "Bash(pytest:*)", "Bash(node --test:*)",
                     "Bash(npx tsc --noEmit:*)", "Bash(python3 -m unittest:*)", "Bash(ruff format --check:*)",
                     "Bash(python3 tools/linear/plan_sync.py:*)"):
            self.assert_refused(rule, "dangerous command")

    def test_option_escapes_of_the_first_list_are_refused(self):
        # S302 review: each rule below was in the first allow list and takes an option that runs a command or writes
        # a file (git grep -O, git fetch --upload-pack, git diff/log/show --output, ruff --output-file, the docs
        # tools' report paths). The probes must catch every one, so the rule cannot come back.
        cases = {
            "Bash(git grep:*)": ("git grep -Osh x", "git grep --open-files-in-pager=sh x"),
            "Bash(git fetch:*)": ("git fetch --upload-pack=sh .",),
            "Bash(git fetch origin:*)": ("git fetch origin --upload-pack=sh",),
            "Bash(git diff:*)": ("git diff --output=.claude/settings.json", "git diff /dev/null ~/.aws/credentials"),
            "Bash(git log:*)": ("git log --output=f",),
            "Bash(git show:*)": ("git show --output=f",),
            "Bash(ruff check:*)": ("ruff check --output-file=.claude/settings.json", "ruff check --fix ."),
            "Bash(python3 tools/docs/doc_impact.py check:*)": (
                "python3 tools/docs/doc_impact.py check --repo AA-Ecosys --base origin/master "
                "--c=.claude/settings.json",),
            "Bash(python3 tools/docs/check_frontmatter.py:*)": (
                "python3 tools/docs/check_frontmatter.py --f .claude/settings.json",),
        }
        for rule, probes in cases.items():
            findings = sa.check_rule(rule)
            for probe in probes:
                self.assertIn(probe, sa.DANGEROUS_PROBES)
                self.assertTrue(any(probe in f for f in findings), f"{rule}: {probe!r} not caught in {findings}")
            self.assert_refused(rule, "which is not read-only")

    def test_any_git_wildcard_is_refused(self):
        for rule in ("Bash(git status:*)", "Bash(git rev-parse:*)", "Bash(git ls-files *)", "Bash(git d*)"):
            self.assert_refused(rule, "which is not read-only")


class SettingsCheckTest(unittest.TestCase):
    def test_budget(self):
        allow = [f"Bash(tool{chr(97 + i % 26)}{i // 26} --flag)" for i in range(sa.ALLOW_BUDGET + 1)]
        findings = sa.check_settings(settings_with(allow))
        self.assertTrue(any("budget" in f for f in findings), findings)

    def test_dropped_deny_rule(self):
        deny = [r for r in sa.BASELINE_DENY if r != "Bash(gh auth token:*)"]
        findings = sa.check_settings(settings_with(["Bash(gh pr view:*)"], deny=deny))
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
            clean.write_text(json.dumps({"permissions": {"allow": ["Bash(gh pr view:*)"]}}), encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(sa.main([str(clean)]), 0)


if __name__ == "__main__":
    unittest.main()
