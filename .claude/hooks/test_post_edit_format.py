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
        self.assertEqual(log[-1]["hook"], "post_edit_format")
        self.assertEqual(log[-1]["outcome"], "formatted")

    def test_switch_off(self):
        self.ruff_repo()
        self.commit("api/orders.py", "x = 1\n")
        write(self.top, "api/orders.py", "x = 1  \n")
        os.environ["AA_FORMAT_HOOK"] = "off"
        self.assertEqual(self.run_main(self.event("api/orders.py")), "")
        self.assertEqual((self.top / "api/orders.py").read_text(), "x = 1  \n")

    def test_an_internal_error_is_logged_never_raised(self):
        with mock.patch.object(pf, "run", side_effect=RuntimeError("boom")):
            self.assertEqual(self.run_main(self.event("api/orders.py")), "")
        log = [json.loads(line) for line in (self.base / "log.jsonl").read_text().splitlines()]
        self.assertIn("RuntimeError: boom", log[-1]["error"])

    def test_wrapper_exits_0_on_garbage_and_on_a_crash(self):
        wrapper = HERE / "post-edit-format.sh"
        self.assertTrue(os.access(wrapper, os.X_OK))
        for stdin in ("not json", json.dumps({"tool_input": {"file_path": 7}})):
            res = subprocess.run([str(wrapper)], input=stdin, capture_output=True, text=True, timeout=20, check=False)
            self.assertEqual(res.returncode, 0, res.stderr)
        self.assertTrue(wrapper.read_text().rstrip().endswith("exit 0"))


if __name__ == "__main__":
    unittest.main()
