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


class ReviewFindingsTest(Case):
    """The S311 review's open forms: KIT-1 through xargs -I{}, `$(find ...)`, loops, git grep / fd / rg, grep -l
    whose pattern is in the kit, Python `.open("w")` and process argv; restores from HEAD pass."""

    def test_listing_forms_are_refused(self):
        p, c = self.partner, self.core
        for cmd in (f"cd {p} && find web -type f | xargs -I{{}} sed -i s/a/b/ {{}}",
                    f"cd {p} && find web -type f | xargs -I {{}} sed -i s/a/b/ {{}}",
                    f"cd {p} && sed -i s/a/b/ $(find web -type f)",
                    f"cd {p} && sed -i s/a/b/ `find web -type f`",
                    f"cd {p} && for f in $(find web -type f); do sed -i s/a/b/ $f; done",
                    f"cd {p} && find web -type f | while read f; do sed -i s/a/b/ \"$f\"; done",
                    f"xargs sed -i s/a/b/ < <(find {p}/web -type f)",
                    f"cd {p} && git grep -l export | xargs sed -i s/a/b/",
                    f"git -C {p} grep -l export -- web | xargs sed -i s/a/b/",
                    f"cd {p} && fd . web | xargs sed -i s/a/b/",
                    f"fdfind . {p}/web -x sed -i s/a/b/",
                    f"cd {p} && rg --files web | xargs sed -i s/a/b/",
                    f"find {c} -type f | xargs cp /tmp/new.tsx",  # xargs appends: the listed file is the target
                    f"for f in $(ls {c}); do cp /tmp/x {c}/$f; done"):
            self.assertEqual(self.rule(cmd), "KIT-1", cmd)

    def test_grep_listing_whose_pattern_is_in_the_kit_is_refused(self):
        p = self.partner
        for cmd in (f"grep -rl export {p}/web | xargs sed -i s/a/b/",
                    f"grep -rl 'export const' {p}/web | xargs sed -i s/a/b/",  # quoted: read from the raw text
                    f"grep -rliF EXPORT {p}/web | xargs sed -i s/a/b/",
                    f"grep -rlE 'const|zzz' {p}/web | xargs sed -i s/a/b/",
                    f"grep -rl \"$PAT\" {p}/web | xargs sed -i s/a/b/",  # a pattern that cannot be read
                    f"grep -rL zzz {p}/web | xargs sed -i s/a/b/",  # files WITHOUT the pattern
                    f"grep -rlv zzz {p}/web | xargs sed -i s/a/b/",
                    f"cd {p} && rg -l export | xargs sed -i s/a/b/",
                    f"cd {p} && grep -rl -e zzz -e export . | xargs sed -i s/a/b/"):
            self.assertEqual(self.rule(cmd), "KIT-1", cmd)

    def test_grep_listing_that_cannot_reach_the_kit_passes(self):
        p, c = self.partner, self.core
        for cmd in (f"grep -rl zzz-not-there {p}/web | xargs sed -i s/a/b/",
                    f"grep -rl 'no such text' {p}/web | xargs sed -i s/a/b/",
                    f"grep -rl --exclude-dir=_kit export {p}/web | xargs sed -i s/a/b/",
                    f"grep -rl --exclude-dir=core export {p}/web | xargs sed -i s/a/b/",
                    f"grep -rl export {p}/web --include=*.json | xargs sed -i s/a/b/",
                    f"grep -rl 'a+b' {p}/web | xargs sed -i s/a/b/",  # BRE: + is a literal
                    f"cd {p} && git grep -l zzz-not-there | xargs sed -i s/a/b/",
                    f"cp $(find {c} -name '*.tsx') /tmp/backup/",  # copies out of the kit
                    f"find {c} -type f | xargs -I{{}} cp {{}} /tmp/out/",
                    f"find {c} -type f | xargs cp -t /tmp/out",
                    f"for f in $(find {p}/api -type f); do sed -i s/a/b/ $f; done",
                    f"cd {p} && find web -type f | wc -l",
                    f"cd {p} && git ls-files -z | xargs -0 -I{{}} sh -c 'true'"):  # S311 replay: a one-word body
            self.assertIsNone(self.rule(cmd), cmd)

    def test_python_write_idioms_are_refused(self):
        c = self.core
        for body in (f"from pathlib import Path\nPath(\"{c}/Button.tsx\").open(\"w\").write('x')\n",
                     f"from pathlib import Path\nwith Path('{c}/Button.tsx').open(mode='w') as fh:\n"
                     "    fh.write('x')\n",
                     f"import subprocess\nsubprocess.run([\"sed\", \"-i\", \"s/a/b/\", \"{c}/Button.tsx\"])\n",
                     f"import subprocess\nsubprocess.run([\n    'sed', '-i', 's/a/b/',\n    '{c}/Button.tsx',\n])\n",
                     f"import os\nos.system('cp /tmp/x.tsx {c}/')\n",
                     f"m = 'w'\nopen('{c}/Button.tsx', m).write('x')\n",
                     f"import io\nio.open('{c}/Button.tsx', 'a').write('x')\n"):
            self.assertEqual(self.rule(f"python3 - <<'EOF'\n{body}EOF"), "KIT-1", body)
        self.assertEqual(self.rule(f"python3 -c \"from pathlib import Path; Path('{c}/Button.tsx').open('w')\""),
                         "KIT-1")

    def test_python_reads_pass(self):
        c = self.core
        for body in (f"from pathlib import Path\nprint(Path('{c}/Button.tsx').open().read())\n",
                     f"from pathlib import Path\nprint(Path('{c}/Button.tsx').open(encoding='utf-8').read())\n",
                     f"print(open('{c}/Button.tsx', 'r').read())\n",
                     f"import subprocess\nsubprocess.run(['cp', '{c}/Button.tsx', '/tmp/Button.tsx'])\n",
                     f"import subprocess\nsubprocess.run(['grep', '-n', 'a', '{c}/Button.tsx'])\n"):
            self.assertIsNone(self.rule(f"python3 - <<'EOF'\n{body}EOF"), body)

    def test_restores_from_head_pass(self):
        p = self.partner
        for cmd in (f"git -C {p} checkout HEAD -- .", f"cd {p} && git checkout HEAD -- web/app",
                    f"git -C {p} checkout HEAD -- web/app/_kit/core/Button.tsx",
                    f"git -C {p} restore --source=HEAD --staged --worktree .",
                    f"git -C {p} checkout HEAD -- $F", f"git -C {p} checkout @ -- web"):
            self.assertIsNone(self.rule(cmd), cmd)
        self.assertEqual(self.rule(f"git -C {p} checkout HEAD~1 -- web"), "KIT-1")


class ReplayCwdTest(Case):
    """The replay runs each command from its own directory; a deleted lane worktree stands for its main checkout."""

    def test_resolve_cwd(self):
        import replay_shell_guard as r
        wt = self.root / ".tmp-session" / "wt"
        self.assertEqual(r.resolve_cwd(str(self.partner), self.root), str(self.partner))
        self.assertEqual(r.resolve_cwd(f"{wt}/s9-l1-topic-partner-web/web", self.root), str(self.partner / "web"))
        self.assertIsNone(r.resolve_cwd(f"{wt}/s9-l1-topic-booking", self.root))  # no main checkout here
        self.assertIsNone(r.resolve_cwd(f"{self.root}/gone", self.root))
        self.assertIsNone(r.resolve_cwd(None, self.root))

    def test_replay_passes_the_directory(self):
        import replay_shell_guard as r
        cmd = "find web -type f | xargs sed -i s/a/b/"
        with unittest.mock.patch.object(r.guard, "ROOT", self.root):
            total, counts, hits, _ = r.replay([(cmd, str(self.partner)), (cmd, str(self.root / "apps"))])
        self.assertEqual((total, counts.get("KIT-1")), (2, 1))
        self.assertEqual(hits[0]["cwd"], str(self.partner))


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

    def test_sourced_file_is_read_from_the_command_directory(self):
        (self.partner / "x.env").write_text("AA_SKIP_GITLEAKS=1\n", encoding="utf-8")
        (self.partner / "ok.env").write_text("FOO=1\n", encoding="utf-8")
        p = self.partner
        self.assertEqual(self.rule(f"set -a; source x.env; {PUSH}", cwd=p), "OVR-1")
        self.assertEqual(self.rule(f"cd apps/AA-Partner && set -a && . ./x.env && {PUSH}"), "OVR-1")
        self.assertIsNone(self.rule("set -a; source ok.env; ls", cwd=p))
        self.assertIsNone(self.rule("cd apps/AA-Partner && set -a && . ./ok.env && ls"))
        for cmd in ("set -a; source $F; ls", "set -a; source missing.env; ls", 'set -a; eval "$(cat x.env)"; ls',
                    "cd $W && set -a && . ./ok.env && ls"):
            self.assertEqual(self.rule(cmd, cwd=p), "OVR-1", cmd)

    def test_passes(self):
        for cmd in ("set -A arr a b; echo $arr", "set -euo pipefail; ls", "set +a; ls",
                    f"set -a; source {self.clean}; ls", "set -a; FOO=1; ls",
                    'git commit -m "set -a; AA_SKIP_GITLEAKS=1 is refused"', "AA_RAM_OVERRIDE=1 pytest -q x"):
            self.assertIsNone(self.rule(cmd), cmd)


if __name__ == "__main__":
    unittest.main()
