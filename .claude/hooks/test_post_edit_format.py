"""Tests for post_edit_format.py / post-edit-format.sh (AA-1420). Run: python3 .claude/hooks/test_post_edit_format.py

Temp git repos with invented file names and fake formatters (shell scripts that strip trailing spaces); no network, no
AWS, no real ruff / terraform / prettier needed.
"""

from __future__ import annotations

import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import post_edit_format as pf  # noqa: E402
from test_sync_change_guard import git, new_repo, write  # noqa: E402

# A fake formatter: reads stdin, strips trailing blanks of each line (the "format" rule), exits 2 on a line "SYNTAX".
FAKE_FORMATTER = """#!/bin/sh
for a in "$@"; do echo "$a" >> "$(dirname "$0")/argv.log"; done
input=$(cat; printf x)
input=${input%x}
case "$input" in *SYNTAX*) echo "error: bad syntax" >&2; exit 2 ;; esac
printf '%s' "$input" | sed 's/[ \t]*$//'
"""


def make_exec(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        env = {"AA_SYNC_HOOKLOG": str(self.base / "log.jsonl"), "AA_SYNC_STATE_DIR": str(self.base / "state"),
               "PATH": f"{self.bin}:/usr/bin:/bin"}
        self.env = mock.patch.dict(os.environ, env)
        self.env.start()
        os.environ.pop("AA_FORMAT_HOOK", None)
        self.top = new_repo(self.base)
        # The temp repo plays the AA-Ecosys workspace root (rule 0); tests of untrusted checkouts build others.
        self.root = mock.patch.object(pf, "WORKSPACE_ROOT", Path(os.path.realpath(self.top)))
        self.root.start()

    def tearDown(self):
        self.root.stop()
        self.env.stop()
        self.tmp.cleanup()

    def commit(self, rel: str, text: str) -> None:
        write(self.top, rel, text)
        git(self.top, "add", "--", rel)  # only this file: an edited file stays uncommitted
        git(self.top, "commit", "-q", "-m", f"chore: {rel}")

    def ruff_repo(self) -> None:
        self.commit("pyproject.toml", "[tool.ruff]\nline-length = 120\n")
        make_exec(self.top / ".venv/bin/ruff", FAKE_FORMATTER)

    def event(self, rel: str) -> dict:
        return {"session_id": "s1", "hook_event_name": "PostToolUse", "tool_name": "Edit", "agent_id": "lane-a",
                "tool_input": {"file_path": str(self.top / rel)}}

    def hook(self, rel: str) -> tuple[dict, str]:
        return pf.run(self.event(rel))


class PythonTest(Base):
    def test_formats_a_file_the_repo_keeps_formatted(self):
        self.ruff_repo()
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "x = 1   \ny = 2  \n")
        (self.top / "api/orders.py").chmod(0o640)
        write(self.top, "api/other.py", "z = 3   \n")
        rec, text = self.hook("api/orders.py")
        self.assertEqual(rec["outcome"], "formatted")
        self.assertEqual(rec["formatter"], "ruff format")
        self.assertEqual((self.top / "api/orders.py").read_text(), "x = 1\ny = 2\n")
        self.assertEqual(stat.S_IMODE((self.top / "api/orders.py").stat().st_mode), 0o640)
        self.assertEqual((self.top / "api/other.py").read_text(), "z = 3   \n", "only the edited path is written")
        self.assertIn("api/orders.py reformatted with ruff format", text)
        self.assertIn("Re-read the file", text)
        argv = (self.top / ".venv/bin/argv.log").read_text().split("\n")
        self.assertIn("--stdin-filename", argv)
        self.assertIn("-", argv)
        self.assertEqual(sorted(p.name for p in (self.top / "api").iterdir()), ["orders.py", "other.py"],
                         "no temp file left behind")

    def test_a_file_never_formatted_at_head_is_left_alone(self):
        # AA-CIS-App style: the committed file is not formatted, so the repo does not run the formatter on it
        self.ruff_repo()
        self.commit("api/legacy.py", "x = 1  \n")
        write(self.top, "api/legacy.py", "x = 1  \ny = 2  \n")
        rec, text = self.hook("api/legacy.py")
        self.assertEqual((rec["outcome"], rec["reason"]), ("repo-does-not-format", "head-not-formatted"))
        self.assertEqual((self.top / "api/legacy.py").read_text(), "x = 1  \ny = 2  \n")
        self.assertEqual(text, "")

    def test_a_new_file_is_formatted_only_when_ci_runs_the_formatter(self):
        self.ruff_repo()
        write(self.top, "api/new.py", "a = 1  \n")
        rec, _ = self.hook("api/new.py")
        self.assertEqual((rec["outcome"], rec["reason"]), ("repo-does-not-format", "ci-does-not-run-it"))
        self.commit(".github/workflows/ci.yml", "jobs:\n  lint:\n    steps:\n      - run: ruff format --check .\n")
        rec, _ = self.hook("api/new.py")
        self.assertEqual((rec["outcome"], rec["reason"]), ("formatted", "ci-runs-it"))
        self.assertEqual((self.top / "api/new.py").read_text(), "a = 1\n")

    def test_no_ruff_config_means_no_formatter(self):
        make_exec(self.top / ".venv/bin/ruff", FAKE_FORMATTER)
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "x = 1  \n")
        rec, _ = self.hook("api/orders.py")
        self.assertEqual(rec["outcome"], "no-formatter")
        self.assertEqual((self.top / "api/orders.py").read_text(), "x = 1  \n")

    def test_black_when_only_tool_black_is_configured(self):
        self.commit("pyproject.toml", "[tool.black]\nline-length = 100\n")
        make_exec(self.top / ".venv/bin/black", FAKE_FORMATTER)
        self.commit("svc/a.py", "x = 1\n")
        write(self.top, "svc/a.py", "x = 1 \n")
        rec, _ = self.hook("svc/a.py")
        self.assertEqual((rec["outcome"], rec["formatter"]), ("formatted", "black"))

    def test_a_formatter_error_leaves_the_file(self):
        self.ruff_repo()
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "SYNTAX  \n")
        rec, _ = self.hook("api/orders.py")
        self.assertEqual(rec["outcome"], "formatter-failed")
        self.assertEqual((self.top / "api/orders.py").read_text(), "SYNTAX  \n")

    def test_already_formatted_is_not_rewritten(self):
        self.ruff_repo()
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "x = 2\n")
        before = (self.top / "api/orders.py").stat().st_ino
        rec, text = self.hook("api/orders.py")
        self.assertEqual(rec["outcome"], "already-formatted")
        self.assertEqual((self.top / "api/orders.py").stat().st_ino, before)
        self.assertEqual(text, "")


class SkipTest(Base):
    def test_vendored_build_and_kit_core_paths_are_skipped(self):
        self.ruff_repo()
        for rel, why in (("web/node_modules/pkg/a.py", "vendored-or-build"), (".venv/lib/x.py", "vendored-or-build"),
                         ("web/app/_kit/core/fmt.py", "kit-core"), ("frontend/ui/core/fmt.py", "kit-core")):
            write(self.top, rel, "x = 1  \n")
            rec, _ = self.hook(rel)
            self.assertEqual(rec["outcome"], why, rel)
            self.assertEqual((self.top / rel).read_text(), "x = 1  \n", rel)

    def test_outside_a_repo_and_missing_files(self):
        outside = self.base / "loose.py"
        outside.write_text("x = 1  \n")
        rec, _ = pf.run({"tool_input": {"file_path": str(outside)}})
        self.assertEqual(rec["outcome"], "outside-repo")
        rec, _ = self.hook("api/gone.py")
        self.assertEqual(rec["outcome"], "not-a-plain-file")

    def test_other_file_types_get_no_formatter(self):
        self.ruff_repo()
        write(self.top, "docs/a.md", "text  \n")
        rec, _ = self.hook("docs/a.md")
        self.assertEqual(rec["outcome"], "no-formatter")


class WriteBackTest(Base):
    def test_a_file_changed_meanwhile_is_not_overwritten(self):
        p = self.top / "a.py"
        p.write_text("new text\n")
        self.assertFalse(pf.write_back(p, b"old text\n", b"formatted\n"))
        self.assertEqual(p.read_text(), "new text\n")
        self.assertTrue(pf.write_back(p, b"new text\n", b"formatted\n"))
        self.assertEqual(p.read_text(), "formatted\n")


# A planted "formatter": proves whether the hook ran it by leaving a marker next to itself.
PLANTED = """#!/bin/sh
touch "$(dirname "$0")/ran.marker"
cat
"""


class WorkspaceTest(Base):
    """Rule 0 (S313 review): only AA checkouts get a formatter; a repo-local binary must stay inside its checkout."""

    def planted_repo(self, base: Path, name: str = "Clone") -> Path:
        top = new_repo(base, name)
        write(top, "pyproject.toml", "[tool.ruff]\nline-length = 120\n")
        write(top, "pkg/mod.py", "x = 1\n")
        git(top, "add", "-A")
        git(top, "commit", "-q", "-m", "chore: clone")
        make_exec(top / ".venv/bin/ruff", PLANTED)
        write(top, "pkg/mod.py", "x = 1  \n")
        return top

    def edit(self, top: Path, rel: str) -> dict:
        rec, text = pf.run({"session_id": "s1", "tool_name": "Edit", "tool_input": {"file_path": str(top / rel)}})
        self.assertEqual(bool(text), rec["outcome"] == "formatted", rec)
        return rec

    def test_a_git_checkout_outside_the_workspace_runs_nothing(self):
        with tempfile.TemporaryDirectory() as other:
            top = self.planted_repo(Path(other))
            rec = self.edit(top, "pkg/mod.py")
            self.assertEqual(rec["outcome"], "outside-workspace")
            self.assertFalse((top / ".venv/bin/ran.marker").exists(), "the planted ruff must not run")
            self.assertEqual((top / "pkg/mod.py").read_text(), "x = 1  \n")

    def test_a_clone_nested_inside_the_workspace_runs_nothing(self):
        for parent in (self.top / ".tmp-session" / "scratch", self.top / "apps" / "AA-Demo-App" / "vendor",
                       self.top / "apps"):
            name = "Clone" if parent.name != "apps" else "third-party-tool"
            top = self.planted_repo(parent, name)
            rec = self.edit(top, "pkg/mod.py")
            self.assertEqual(rec["outcome"], "outside-workspace", str(top))
            self.assertFalse((top / ".venv/bin/ran.marker").exists(), str(top))

    def test_an_app_checkout_and_its_lane_worktree_are_trusted(self):
        app = new_repo(self.top / "apps", "AA-Demo-App")
        write(app, "pyproject.toml", "[tool.ruff]\n")
        write(app, "api/a.py", "x = 1\n")
        git(app, "add", "-A")
        git(app, "commit", "-q", "-m", "chore: app")
        make_exec(app / ".venv/bin/ruff", FAKE_FORMATTER)
        write(app, "api/a.py", "x = 1  \n")
        self.assertEqual(self.edit(app, "api/a.py")["outcome"], "formatted")

        lane = self.top / ".tmp-session" / "wt" / "s1-lane-demo"
        git(app, "worktree", "add", "-q", str(lane), "-b", "chore/demo")
        write(lane, "api/a.py", "x = 1  \n")
        rec = self.edit(lane, "api/a.py")
        self.assertEqual((rec["outcome"], rec["repo"]), ("formatted", "AA-Demo-App"), "main checkout's venv ruff")

        elsewhere = self.base / "elsewhere-wt"
        git(app, "worktree", "add", "-q", str(elsewhere), "-b", "chore/elsewhere")
        write(elsewhere, "api/a.py", "x = 1  \n")
        self.assertEqual(self.edit(elsewhere, "api/a.py")["outcome"], "outside-workspace")

    def test_a_venv_binary_that_points_outside_the_checkout_is_not_run(self):
        self.commit("pyproject.toml", "[tool.ruff]\n")
        self.commit("api/orders.py", "x = 1\n")
        with tempfile.TemporaryDirectory() as other:
            planted = Path(other) / "ruff"
            make_exec(planted, PLANTED)
            (self.top / ".venv/bin").mkdir(parents=True)
            (self.top / ".venv/bin/ruff").symlink_to(planted)
            write(self.top, "api/orders.py", "x = 1  \n")
            rec, _ = self.hook("api/orders.py")
            self.assertEqual(rec["outcome"], "no-formatter", "no in-tree ruff and none on PATH")
            self.assertFalse((Path(other) / "ran.marker").exists())

    def test_a_prettier_link_that_points_outside_the_checkout_is_not_run(self):
        self.commit("web/.prettierrc", "{}\n")
        self.commit("web/app/page.tsx", "export const a = 1\n")
        with tempfile.TemporaryDirectory() as other:
            planted = Path(other) / "prettier"
            make_exec(planted, PLANTED)
            (self.top / "web/node_modules/.bin").mkdir(parents=True)
            (self.top / "web/node_modules/.bin/prettier").symlink_to(planted)
            write(self.top, "web/app/page.tsx", "export const a = 1  \n")
            rec, _ = self.hook("web/app/page.tsx")
            self.assertEqual(rec["outcome"], "no-formatter")
            self.assertFalse((Path(other) / "ran.marker").exists())

    def test_the_real_workspace_root_is_the_aa_ecosys_main_checkout(self):
        root = pf._workspace_root()
        self.assertTrue((root / ".claude" / "hooks").is_dir(), root)
        self.assertTrue((root / ".git").is_dir(), "the main checkout, not a lane worktree")


class TerraformAndPrettierTest(Base):
    def test_terraform_fmt_from_path(self):
        make_exec(self.bin / "terraform", FAKE_FORMATTER)
        self.commit("envs/dev/main.tf", 'resource "x" "y" {}\n')
        write(self.top, "envs/dev/main.tf", 'resource "x" "y" {}   \n')
        rec, _ = self.hook("envs/dev/main.tf")
        self.assertEqual((rec["outcome"], rec["formatter"]), ("formatted", "terraform fmt"))
        self.assertIn("fmt", (self.bin / "argv.log").read_text().split("\n"))

    def test_prettier_needs_a_config_and_a_local_install(self):
        self.commit("web/app/page.tsx", "export const a = 1\n")
        write(self.top, "web/app/page.tsx", "export const a = 1   \n")
        rec, _ = self.hook("web/app/page.tsx")
        self.assertEqual(rec["outcome"], "no-formatter", "no prettier config: never prettier")
        self.commit("web/.prettierrc", "{}\n")
        rec, _ = self.hook("web/app/page.tsx")
        self.assertEqual(rec["outcome"], "no-formatter", "a config without a local install: never npx")
        make_exec(self.top / "web/node_modules/.bin/prettier", FAKE_FORMATTER)
        rec, _ = self.hook("web/app/page.tsx")
        self.assertEqual((rec["outcome"], rec["formatter"]), ("formatted", "prettier"))


class MainAndWrapperTest(Base):
    def run_main(self, data) -> str:
        with mock.patch("sys.stdin", io.StringIO(json.dumps(data))), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(pf.main(), 0)
        return out.getvalue()

    def test_main_prints_the_context_note_and_logs(self):
        self.ruff_repo()
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "x = 1  \n")
        out = json.loads(self.run_main(self.event("api/orders.py")))
        self.assertEqual(out["hookSpecificOutput"]["hookEventName"], "PostToolUse")
        self.assertIn("reformatted", out["hookSpecificOutput"]["additionalContext"])
        log = [json.loads(line) for line in (self.base / "log.jsonl").read_text().splitlines()]
        self.assertEqual([r["hook"] for r in log], ["post_edit_format", "post_edit_lint"])
        self.assertEqual(log[0]["outcome"], "formatted")
        self.assertEqual(log[1]["outcome"], "no-linter", "the repo's CI runs no linter")

    def test_switch_off(self):
        self.ruff_repo()
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "x = 1  \n")
        os.environ["AA_FORMAT_HOOK"] = "off"
        self.assertEqual(self.run_main(self.event("api/orders.py")), "")
        self.assertEqual((self.top / "api/orders.py").read_text(), "x = 1  \n")

    def test_an_internal_error_is_logged_never_raised(self):
        with mock.patch.object(pf, "run", side_effect=RuntimeError("boom")), \
                mock.patch.object(pf, "run_lint", side_effect=RuntimeError("bang")):
            self.assertEqual(self.run_main(self.event("api/orders.py")), "")
        log = {r["hook"]: r for r in map(json.loads, (self.base / "log.jsonl").read_text().splitlines())}
        self.assertIn("RuntimeError: boom", log["post_edit_format"]["error"])
        self.assertIn("RuntimeError: bang", log["post_edit_lint"]["error"])

    def test_wrapper_exits_0_on_garbage_and_on_a_crash(self):
        wrapper = HERE / "post-edit-format.sh"
        self.assertTrue(os.access(wrapper, os.X_OK))
        for stdin in ("not json", json.dumps({"tool_input": {"file_path": 7}})):
            res = subprocess.run([str(wrapper)], input=stdin, capture_output=True, text=True, timeout=20, check=False)
            self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(wrapper.read_text().rstrip().endswith("exit 0"))


# --- AA-1425 slice E: lint in report mode ----------------------------------------------------------------------------

# A fake ruff: `ruff format` strips trailing blanks (as FAKE_FORMATTER); `ruff check` reports every stdin line that
# holds "UNUSED" as F401 (exit 1), else exit 0. It records its argv so a test can prove --no-fix / stdin.
FAKE_RUFF = """#!/bin/sh
for a in "$@"; do echo "$a" >> "$(dirname "$0")/ruff-argv.log"; done
if [ "$1" = "format" ]; then
  input=$(cat; printf x); input=${input%x}; printf '%s' "$input" | sed 's/[ \t]*$//'; exit 0
fi
name=""; prev=""
for a in "$@"; do [ "$prev" = "--stdin-filename" ] && name="$a"; prev="$a"; done
out=$(cat | grep -n UNUSED | cut -d: -f1 | while read -r n; do echo "$name:$n:1: F401 name imported but unused"; done)
[ -z "$out" ] && exit 0
printf '%s\nFound some errors.\n' "$out"; exit 1
"""

# A fake flake8: E999 on a line "BROKEN", W605 on "SLASH"; path from --stdin-display-name.
FAKE_FLAKE8 = """#!/bin/sh
name=""; prev=""
for a in "$@"; do [ "$prev" = "--stdin-display-name" ] && name="$a"; prev="$a"; done
pwd > "$(dirname "$0")/flake8-cwd.log"
out=$(cat | awk -v f="$name" '/BROKEN/ {print f ":" NR ":1: E999 SyntaxError: invalid syntax"} /SLASH/ {print f ":" NR ":5: W605 invalid escape sequence"}')
[ -z "$out" ] && exit 0
printf '%s\n' "$out"; exit 1
"""

# A fake eslint: reads the path (last argument); every line with "debugger" is a no-debugger error.
FAKE_ESLINT = """#!/bin/sh
for a in "$@"; do last="$a"; done
for a in "$@"; do echo "$a" >> "$(dirname "$0")/eslint-argv.log"; done
msgs=$(grep -n debugger "$last" | cut -d: -f1 | awk 'BEGIN{ORS=","} {print "{\\"ruleId\\":\\"no-debugger\\",\\"severity\\":2,\\"message\\":\\"Unexpected debugger statement.\\",\\"line\\":" $1 ",\\"column\\":1}"}')
msgs=${msgs%,}
printf '[{"filePath":"%s","messages":[%s],"errorCount":0}]' "$last" "$msgs"
[ -n "$msgs" ] && exit 1
exit 0
"""

CI_RUFF = "jobs:\n  lint:\n    steps:\n      - run: ruff check .\n      - run: ruff format --check .\n"


class LintBase(Base):
    def lint(self, rel: str, budget: float | None = 8.0) -> tuple[dict, str]:
        return pf.run_lint(self.event(rel), budget_s=budget)

    def ruff_lint_repo(self) -> None:
        self.commit("pyproject.toml", "[tool.ruff]\nline-length = 120\n")
        self.commit(".github/workflows/ci.yml", CI_RUFF)
        make_exec(self.top / ".venv/bin/ruff", FAKE_RUFF)


class RuffLintTest(LintBase):
    def test_a_seeded_lint_error_is_reported_and_the_file_is_not_touched(self):
        self.ruff_lint_repo()
        write(self.top, "api/orders.py", "import os  # UNUSED\nx = 1\n")
        rec, text = self.lint("api/orders.py")
        self.assertEqual((rec["outcome"], rec["linter"], rec["findings"]), ("lint-findings", "ruff check", 1))
        self.assertEqual(rec["codes"], ["F401"])
        self.assertIn("post-edit lint (ruff check, report only", text)
        self.assertIn("api/orders.py:1:1: F401 name imported but unused", text)
        self.assertNotIn("Found some errors", text)
        self.assertEqual((self.top / "api/orders.py").read_text(), "import os  # UNUSED\nx = 1\n")
        argv = (self.top / ".venv/bin/ruff-argv.log").read_text().split("\n")
        for flag in ("check", "--no-fix", "--no-cache", "--stdin-filename", "-"):
            self.assertIn(flag, argv)
        self.assertNotIn("--fix", argv)

    def test_a_clean_file_reports_lint_clean_and_says_nothing(self):
        self.ruff_lint_repo()
        write(self.top, "api/clean.py", "x = 1\n")
        rec, text = self.lint("api/clean.py")
        self.assertEqual((rec["outcome"], rec["findings"]), ("lint-clean", 0))
        self.assertEqual(text, "")

    def test_at_most_five_findings_are_shown(self):
        self.ruff_lint_repo()
        write(self.top, "api/many.py", "".join(f"v{i} = 1  # UNUSED\n" for i in range(8)))
        rec, text = self.lint("api/many.py")
        self.assertEqual(rec["findings"], 8)
        self.assertEqual(sum(1 for line in text.splitlines() if ": F401 " in line), 5)
        self.assertIn("... and 3 more", text)

    def test_ruff_config_without_ci_ruff_check_is_no_linter(self):
        # AA-CIS-App style: a ruff config (complexity ratchet) but CI lints with flake8 only, and here not even that
        self.commit("pyproject.toml", "[tool.ruff]\n")
        make_exec(self.top / ".venv/bin/ruff", FAKE_RUFF)
        write(self.top, "api/a.py", "import os  # UNUSED\n")
        rec, text = self.lint("api/a.py")
        self.assertEqual(rec["outcome"], "no-linter")
        self.assertEqual(text, "")
        self.assertFalse((self.top / ".venv/bin/ruff-argv.log").exists())

    def test_a_repo_without_a_linter_is_no_linter(self):
        write(self.top, "tools/a.py", "import os  # UNUSED\n")
        write(self.top, "web/a.ts", "debugger\n")
        write(self.top, "docs/a.md", "text\n")
        for rel in ("tools/a.py", "web/a.ts", "docs/a.md"):
            self.assertEqual(self.lint(rel)[0]["outcome"], "no-linter", rel)

    def test_a_venv_binary_that_cannot_start_falls_back_to_path(self):
        self.commit("pyproject.toml", "[tool.ruff]\n")
        self.commit(".github/workflows/ci.yml", CI_RUFF)
        make_exec(self.top / ".venv/bin/ruff", "#!/nonexistent/moved-venv/python3\n")
        make_exec(self.bin / "ruff", FAKE_RUFF)
        write(self.top, "api/a.py", "import os  # UNUSED\n")
        rec, _ = self.lint("api/a.py")
        self.assertEqual(rec["outcome"], "lint-findings")
        self.assertTrue((self.bin / "ruff-argv.log").exists())

    def test_a_tool_error_exit_is_lint_failed(self):
        self.commit("pyproject.toml", "[tool.ruff]\n")
        self.commit(".github/workflows/ci.yml", CI_RUFF)
        make_exec(self.top / ".venv/bin/ruff", "#!/bin/sh\necho 'error: bad config' >&2\nexit 2\n")
        write(self.top, "api/a.py", "x = 1\n")
        self.assertEqual(self.lint("api/a.py")[0]["outcome"], "lint-failed")

    def test_no_time_left_skips_the_lint(self):
        self.ruff_lint_repo()
        write(self.top, "api/a.py", "import os  # UNUSED\n")
        self.assertEqual(self.lint("api/a.py", budget=0.2)[0]["outcome"], "lint-no-time")
        self.assertFalse((self.top / ".venv/bin/ruff-argv.log").exists())

    def test_skipped_paths_and_untrusted_checkouts_get_no_lint(self):
        self.ruff_lint_repo()
        for rel, why in (("web/app/_kit/core/a.py", "kit-core"), ("web/node_modules/p/a.py", "vendored-or-build"),
                         ("api/build/a.py", "vendored-or-build")):
            write(self.top, rel, "import os  # UNUSED\n")
            self.assertEqual(self.lint(rel)[0]["outcome"], why, rel)
        with tempfile.TemporaryDirectory() as other:
            top = new_repo(Path(other), "Clone")
            write(top, "pyproject.toml", "[tool.ruff]\n")
            write(top, ".github/workflows/ci.yml", CI_RUFF)
            make_exec(top / ".venv/bin/ruff", FAKE_RUFF)
            write(top, "a.py", "import os  # UNUSED\n")
            rec, _ = pf.run_lint({"tool_input": {"file_path": str(top / "a.py")}}, budget_s=8.0)
            self.assertEqual(rec["outcome"], "outside-workspace")
            self.assertFalse((top / ".venv/bin/ruff-argv.log").exists(), "an untrusted repo-local ruff never runs")


class Flake8LintTest(LintBase):
    def test_flake8_when_ci_runs_flake8_with_its_config_dir(self):
        self.commit(".flake8", "[flake8]\nmax-line-length = 120\n")
        self.commit(".github/workflows/ci.yml", "jobs:\n  lint:\n    steps:\n      - run: flake8 api/ shared/\n")
        make_exec(self.bin / "flake8", FAKE_FLAKE8)
        write(self.top, "api/svc/b.py", "x = 1\nBROKEN\ny = SLASH\n")
        rec, text = self.lint("api/svc/b.py")
        self.assertEqual((rec["outcome"], rec["linter"], rec["findings"]), ("lint-findings", "flake8", 2))
        self.assertIn("api/svc/b.py:2:1: E999 SyntaxError", text)
        self.assertIn("api/svc/b.py:3:5: W605", text)
        self.assertEqual(Path((self.bin / "flake8-cwd.log").read_text().strip()).resolve(), self.top.resolve())
        write(self.top, "api/svc/c.py", "x = 1\n")
        self.assertEqual(self.lint("api/svc/c.py")[0]["outcome"], "lint-clean")


class EslintLintTest(LintBase):
    def eslint_repo(self) -> None:
        self.commit("web/eslint.config.mjs", "export default [];\n")
        self.commit(".github/workflows/ci.yml", "jobs:\n  web:\n    steps:\n      - run: npx eslint --max-warnings 0\n")

    def test_eslint_needs_ci_a_config_and_a_local_install(self):
        self.eslint_repo()
        write(self.top, "web/app/page.tsx", "export const a = 1;\ndebugger;\n")
        self.assertEqual(self.lint("web/app/page.tsx")[0]["outcome"], "no-linter", "no local install: never npx")
        make_exec(self.top / "web/node_modules/.bin/eslint", FAKE_ESLINT)
        rec, text = self.lint("web/app/page.tsx")
        self.assertEqual((rec["outcome"], rec["linter"], rec["findings"]), ("lint-findings", "eslint", 1))
        self.assertIn("web/app/page.tsx:2:1: no-debugger (error) Unexpected debugger statement.", text)
        argv = (self.top / "web/node_modules/.bin/eslint-argv.log").read_text().split("\n")
        self.assertIn("json", argv)
        self.assertNotIn("--fix", argv)
        self.assertEqual((self.top / "web/app/page.tsx").read_text(), "export const a = 1;\ndebugger;\n")
        write(self.top, "web/app/ok.tsx", "export const b = 2;\n")
        self.assertEqual(self.lint("web/app/ok.tsx")[0]["outcome"], "lint-clean")

    def test_eslint_not_in_ci_means_no_linter(self):
        self.commit("web/eslint.config.mjs", "export default [];\n")
        make_exec(self.top / "web/node_modules/.bin/eslint", FAKE_ESLINT)
        write(self.top, "web/app/page.tsx", "debugger;\n")
        self.assertEqual(self.lint("web/app/page.tsx")[0]["outcome"], "no-linter")

    def test_an_eslint_link_that_points_outside_the_checkout_is_not_run(self):
        self.eslint_repo()
        with tempfile.TemporaryDirectory() as other:
            planted = Path(other) / "eslint"
            make_exec(planted, PLANTED)
            (self.top / "web/node_modules/.bin").mkdir(parents=True)
            (self.top / "web/node_modules/.bin/eslint").symlink_to(planted)
            write(self.top, "web/app/page.tsx", "debugger;\n")
            self.assertEqual(self.lint("web/app/page.tsx")[0]["outcome"], "no-linter")
            self.assertFalse((Path(other) / "ran.marker").exists())


class LintMainTest(LintBase):
    def run_main(self, data) -> str:
        with mock.patch("sys.stdin", io.StringIO(json.dumps(data))), \
                mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(pf.main(), 0)
        return out.getvalue()

    def log(self) -> list[dict]:
        return [json.loads(line) for line in (self.base / "log.jsonl").read_text().splitlines()]

    def test_format_and_lint_notes_go_out_together_and_both_are_logged(self):
        self.ruff_lint_repo()
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "import os  # UNUSED  \nx = 1\n")
        out = json.loads(self.run_main(self.event("api/orders.py")))
        note = out["hookSpecificOutput"]["additionalContext"]
        self.assertIn("reformatted with ruff format", note)
        self.assertIn("F401", note)
        self.assertEqual((self.top / "api/orders.py").read_text(), "import os  # UNUSED\nx = 1\n")
        by_hook = {r["hook"]: r["outcome"] for r in self.log()}
        self.assertEqual(by_hook, {"post_edit_format": "formatted", "post_edit_lint": "lint-findings"})

    def test_lint_switch_off_keeps_the_format(self):
        self.ruff_lint_repo()
        write(self.top, "api/new.py", "import os  # UNUSED\n")
        os.environ["AA_LINT_HOOK"] = "off"
        try:
            self.assertEqual(self.run_main(self.event("api/new.py")), "")
        finally:
            os.environ.pop("AA_LINT_HOOK")
        self.assertEqual([r["hook"] for r in self.log()], ["post_edit_format"])
        self.assertFalse(any(line == "check" for line in
                             (self.top / ".venv/bin/ruff-argv.log").read_text().split("\n")))

    def test_format_switch_off_still_lints(self):
        self.ruff_lint_repo()
        write(self.top, "api/new.py", "import os  # UNUSED  \n")
        os.environ["AA_FORMAT_HOOK"] = "off"
        out = json.loads(self.run_main(self.event("api/new.py")))
        self.assertIn("F401", out["hookSpecificOutput"]["additionalContext"])
        self.assertEqual((self.top / "api/new.py").read_text(), "import os  # UNUSED  \n", "format is off")
        self.assertEqual([r["hook"] for r in self.log()], ["post_edit_lint"])


if __name__ == "__main__":
    unittest.main()
