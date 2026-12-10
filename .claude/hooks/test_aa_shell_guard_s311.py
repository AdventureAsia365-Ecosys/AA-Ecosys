"""aa_shell_guard: the hook gaps the S310 review left open, closed in S311 (AA-1209, lane l4-aa1209-hook-gaps).

docs/implementation-notes/AA-1209-l12-shell-guard.md "Left open": `git -C <copy> checkout <ref> -- .` (another version
written over a kit copy), `find <copy> -exec sed -i ...`, a `python3 - <<EOF` heredoc that writes a copy or merges, and
`set -a` (allexport turns a plain override assignment into an export). Each gap has forms that must be refused and
near-misses that must pass. Invented paths, scripts and names only; nothing in a command is ever run: the guard only
reads the text and the fixture files. Run: python3 .claude/hooks/test_aa_shell_guard_s311.py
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

# S272: a git hook (pre-push) exports GIT_DIR and friends; the `git init` below would then act on the real repo.
for _git_var in ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                 "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                 "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX", "GIT_SHALLOW_FILE",
                 "GIT_COMMON_DIR"):
    os.environ.pop(_git_var, None)

NO_PROC = Path("/nonexistent-proc")
MERGE_ARGV = '["gh", "pr", "merge", "12", "--squash"]'
ECS_ARGV = '["aws", "ecs", "execute-command", "--cluster", "c", "--task", "t", "--command", "ls"]'
PUSH = "git " + "push origin HEAD"  # split so this file's text never reads as the command


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for p in (unittest.mock.patch.object(g, "HITS_LOG", self.root / "hits.log"),
                  unittest.mock.patch.object(g, "ROOT", self.root)):
            p.start()
            self.addCleanup(p.stop)
        self.partner = self.root / "apps" / "AA-Partner"
        self.core = self.partner / "web" / "app" / "_kit" / "core"
        self.core.mkdir(parents=True)
        (self.core / "Button.tsx").write_text("export const a = 1\n", encoding="utf-8")
        (self.partner / "api").mkdir()
        self.canon = self.root / "apps" / "AA-CIS-App" / "frontend" / "app" / "_kit" / "core"
        self.canon.mkdir(parents=True)
        subprocess.run(["git", "init", "-q"], cwd=self.partner, check=True, capture_output=True)

    def tearDown(self):
        self.tmp.cleanup()

    def rule(self, cmd: str, cwd: Path | None = None) -> str | None:
        r = g.check(cmd, cwd=cwd or self.root, proc=NO_PROC)
        return r.rule if r else None


class HeredocPythonTest(Case):
    """A Python program fed on a heredoc is read like a `python3 -c` body (SHIP-1, ECS-1) and checked for kit writes."""

    def test_merges_and_ecs_exec_in_a_heredoc_are_refused(self):
        merge = f"import subprocess\nsubprocess.run({MERGE_ARGV})\n"
        ecs = f"import subprocess\nsubprocess.run({ECS_ARGV})\n"
        for cmd, want in ((f"python3 - <<'EOF'\n{merge}EOF", "SHIP-1"), (f"python3 <<EOF\n{merge}EOF", "SHIP-1"),
                          (f"uv run python - <<'PY'\n{merge}PY", "SHIP-1"),
                          (f"cat <<'EOF' | python3 -\n{merge}EOF", "SHIP-1"),
                          (f"python3 -u - first-arg <<-EOF\n\t{merge.replace(chr(10), chr(10) + chr(9))}EOF",
                           "SHIP-1"),
                          (f"cd /tmp && python3 - <<\"EOF\"\n{ecs}EOF\necho done", "ECS-1"),
                          (f"bash <<'SH'\npython3 - <<'PY'\n{merge}PY\nSH", "SHIP-1")):
            self.assertEqual(self.rule(cmd), want, cmd)

    def test_heredoc_data_and_text_editors_pass(self):
        merge = f"import subprocess\nsubprocess.run({MERGE_ARGV})\n"
        for cmd in (f"python3 tools/x.py <<'EOF'\n{merge}EOF",  # the heredoc is the script's data
                    f"python3 -c 'import sys; print(sys.stdin.read())' <<'EOF'\n{merge}EOF",
                    f"cat > /tmp/x.py <<'EOF'\n{merge}EOF",  # written, not run
                    "python3 - <<'EOF'\nfrom pathlib import Path\np = Path('guide.md')\n"
                    "p.write_text(p.read_text().replace('a', 'never run gh pr merge by hand'))\nEOF",
                    f"python3 - <<'EOF'\n# {MERGE_ARGV}\nprint('ok')\nEOF"):
            self.assertIsNone(self.rule(cmd), cmd)

    def test_kit_core_writes_in_a_heredoc_are_refused(self):
        c = self.core
        for body in (f"from pathlib import Path\ncore = Path('{c}')\n(core / 'Button.tsx').write_text('x')\n",
                     f"from pathlib import Path\ncore = Path('{c}')\nfor p in sorted(core.glob('*.tsx')):\n"
                     "    p.write_text(p.read_text().replace('a', 'b'))\n",
                     f"open('{c}/Button.tsx', 'w').write('x')\n",
                     f"import shutil\nshutil.copy('/tmp/Button.tsx', '{c}/Button.tsx')\n",
                     f"from pathlib import Path\nroot = Path('{self.partner}/web/app/_kit/core')\n"
                     "target = root / 'Button.tsx'\nwith open(target, mode='w') as fh:\n    fh.write('x')\n"):
            self.assertEqual(self.rule(f"python3 - <<'EOF'\n{body}EOF"), "KIT-1", body)

    def test_heredoc_reads_of_a_copy_and_the_canonical_copy_pass(self):
        c = self.core
        for body in (f"from pathlib import Path\nsrc = Path('{c}')\ntext = src.joinpath('Button.tsx').read_text()\n"
                     "Path('/tmp/report.md').write_text(text)\n",
                     f"from pathlib import Path\nfor p in Path('{c}').glob('*.tsx'):\n    print(p.read_text())\n",
                     f"from pathlib import Path\n(Path('{self.canon}') / 'Button.tsx').write_text('x')\n",
                     f"import shutil\nshutil.copy('{c}/Button.tsx', '/tmp/Button.tsx')\n"):
            self.assertIsNone(self.rule(f"python3 - <<'EOF'\n{body}EOF"), body)


class KitTreeWriteTest(Case):
    """KIT-1 for writes that name a folder or a source: git checkout/restore from another version, find -exec
    writers, and xargs writers fed by a listing command."""

    def test_refused(self):
        p, c = self.partner, self.core
        for cmd in (f"git -C {p} checkout origin/main -- .",
                    f"git -C {p} checkout origin/main -- web/app/_kit/core/Button.tsx",
                    f"cd {p} && git checkout HEAD~1 web/app/_kit/core",
                    f"git -C {p} restore --source=origin/main web",
                    f"git -C {p} restore -s HEAD~2 -- web/app/_kit/core/Button.tsx",
                    f"git -C {p} restore --source origin/main --staged web/app",
                    f'git -C {p} checkout origin/main -- "$FILE"',
                    f"find {c} -name '*.tsx' -exec sed -i s/a/b/ {{}} +",
                    f"find {p}/web -type f -exec perl -pi -e s/a/b/ {{}} \\;",
                    f"cd {p} && find . -name '*.tsx' -execdir sed -i s/a/b/ {{}} +",
                    f"find {p} -exec sh -c 'sed -i s/a/b/ \"$1\"' _ {{}} \\;",
                    f"grep -rl Button {c} | xargs sed -i s/a/b/",
                    f"find {c} -name '*.tsx' -print0 | xargs -0 sed -i s/a/b/",
                    f"cd {p} && git ls-files | xargs sed -i s/a/b/",
                    f"find {self.root}/apps -name '*.tsx' -exec sed -i s/a/b/ {{}} +"):
            self.assertEqual(self.rule(cmd), "KIT-1", cmd)

    def test_reads_index_restores_and_other_folders_pass(self):
        p, c = self.partner, self.core
        for cmd in (f"git -C {p} checkout -- .",  # restores the committed copy from the index
                    f"git -C {p} checkout -- web/app/_kit/core/Button.tsx",
                    f"git -C {p} checkout main", f"git -C {p} checkout -b x origin/main",
                    f"git -C {p} checkout --theirs -- web/app/_kit/core/Button.tsx",
                    f"git -C {p} restore web/app/_kit/core/Button.tsx",
                    f"git -C {p} checkout origin/main -- api/x.py",
                    f"find {c} -name '*.tsx'", f"find {c} -exec cat {{}} +",
                    f"find {p}/api -exec sed -i s/a/b/ {{}} +",
                    f"find {self.canon} -name '*.tsx' -exec sed -i s/a/b/ {{}} +",
                    f"grep -rl Button {p}/web | xargs grep -n a",
                    f"grep -rl Button {p}/api | xargs sed -i s/a/b/",
                    # grep -l lists only the files holding the pattern: a folder above a copy does not count
                    f"cd {p} && grep -rl 'old text' . --include=*.json | xargs -r sed -i s/a/b/",
                    f"git -C {self.root}/apps/AA-CIS-App checkout origin/main -- frontend/app/_kit/core"):
            self.assertIsNone(self.rule(cmd), cmd)

    def test_refused_through_the_wrapper(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "AA_"))}
        env.update(CLAUDE_PROJECT_DIR=self.tmp.name, AWS_CONFIG_FILE="/dev/null")
        cmd = f"find {self.core} -name '*.tsx' -exec sed -i s/a/b/ {{}} +"
        r = subprocess.run([str(HERE / "aa-shell-guard.sh")], text=True, capture_output=True, env=env, timeout=30,
                           input=json.dumps({"tool_name": "Bash", "cwd": str(self.root),
                                             "tool_input": {"command": cmd}}))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("KIT-1", r.stderr)


class AllexportTest(Case):
    """OVR-1: `set -a` / `set -o allexport` / zsh `setopt allexport` before a plain switch assignment (or a sourced
    file that sets one) exports the switch to every later command."""

    def setUp(self):
        super().setUp()
        self.env = self.root / "switch.env"
        self.env.write_text("FOO=1\nAA_SKIP_GITLEAKS=1\n", encoding="utf-8")
        self.clean = self.root / "clean.env"
        self.clean.write_text("FOO=1\nBAR=2\n", encoding="utf-8")

    def test_refused(self):
        for cmd in (f"set -a; AA_SKIP_GITLEAKS=1; {PUSH}", "set -o allexport; AA_RAM_OVERRIDE=1; pytest -q x",
                    "setopt ALL_EXPORT; AA_ECSX_BYPASS=1; ls", "set -ae\nAA_UAT_DISCARD_TAKES=1\nls",
                    f"set -a; source {self.env}; {PUSH}", f"set -a && . {self.env} && ls",
                    f"bash -c 'set -a; AA_SKIP_GITLEAKS=1; {PUSH}'"):
            self.assertEqual(self.rule(cmd), "OVR-1", cmd)

    def test_passes(self):
        for cmd in ("set -A arr a b; echo $arr", "set -euo pipefail; ls", "set +a; ls",
                    f"set -a; source {self.clean}; ls", "set -a; FOO=1; ls",
                    'git commit -m "set -a; AA_SKIP_GITLEAKS=1 is refused"', "AA_RAM_OVERRIDE=1 pytest -q x"):
            self.assertIsNone(self.rule(cmd), cmd)


if __name__ == "__main__":
    unittest.main()
