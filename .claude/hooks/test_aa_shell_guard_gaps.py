"""aa_shell_guard gaps found by the S310 hook test (AA-1209): M4, M7, M11 (KIT-1) and the SHIP-1(d) false positive.

Report: docs/audits/2026-12-10-S310-hooks-test/README.md sections 3 and 4. Every repro below passed (or, for the false
positives, was refused) before the fix. Invented paths, scripts and names only; nothing in a command is ever run: the
guard only reads the text and the fixture files. The generic parts (lexer, TF-1, RAM-1, WT-1) are tested in
test_shell_guard_core.py. Run: python3 .claude/hooks/test_aa_shell_guard_gaps.py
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

for _git_var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_COMMON_DIR",
                 "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT", "GIT_PREFIX"):
    os.environ.pop(_git_var, None)

NO_PROC = Path("/nonexistent-proc")
MERGE = "gh pr " + "merge"  # split so this file's own text never reads as the command
ECS = "aws ecs " + "execute-command"


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.s = self.root / ".tmp-session" / "S999"
        self.s.mkdir(parents=True)
        for p in (unittest.mock.patch.object(g, "HITS_LOG", self.root / "hits.log"),
                  unittest.mock.patch.object(g, "ROOT", self.root)):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def rule(self, cmd: str, cwd: Path | None = None) -> str | None:
        r = g.check(cmd, cwd=cwd or self.root, proc=NO_PROC)
        return r.rule if r else None


class QuotedProgramTest(Case):
    """M4: a quoted or backslash-escaped program name hid the command from every rule."""

    def test_refused(self):
        for cmd, want in ((f"\\{MERGE} 12 --squash", "SHIP-1"), ('"gh" pr merge 12 --squash', "SHIP-1"),
                          (f"\\{ECS} --cluster c --task t --command x", "ECS-1"),
                          ("'aws' ecs execute-command --cluster c --task t --command x", "ECS-1"),
                          ("\\pkill -f worker", "PKILL-1"), ('pkill -f"" worker', "PKILL-1")):
            self.assertEqual(self.rule(cmd), want, cmd)

    def test_mentions_still_pass(self):
        for cmd in (f'grep -n "{MERGE}" notes.md', f"echo '{ECS} is not the way'", "git log --grep merge -5"):
            self.assertIsNone(self.rule(cmd), cmd)


class ScriptScanTest(Case):
    """M7: a script in quotes, after `cd`, without extension, or a `python3 -c` body; and the SHIP-1(d) false
    positive (a docs editor that only mentions the merge command, `bash -n`)."""

    def setUp(self):
        super().setUp()
        (self.s / "ship_fake.sh").write_text(f"#!/bin/bash\n{MERGE} 12 --squash\n", encoding="utf-8")
        (self.s / "ship_noext").write_text(f"#!/bin/bash\n{MERGE} 13 --squash\n", encoding="utf-8")
        (self.s / "ecs_fake.sh").write_text(f"#!/bin/bash\n{ECS} --cluster c --task t --command ls\n",
                                            encoding="utf-8")
        (self.s / "docs_edit.py").write_text(
            "from pathlib import Path\np = Path('guide.md')\n"
            f"p.write_text(p.read_text().replace('never run {MERGE} by hand', 'never merge by hand'))\n",
            encoding="utf-8")
        (self.s / "argv_merge.py").write_text(
            "import subprocess\nsubprocess.run(['gh', 'pr', 'merge', '12'])\n", encoding="utf-8")
        (self.s / "str_merge.py").write_text(
            f"import os\ncmd = '{MERGE} ' + '12'\nos.system(cmd)\n", encoding="utf-8")
        (self.s / "tool_merge.py").write_text(
            "import subprocess\nsubprocess.run(['python3', 'tools/github/ship_" + "merge.py', 'cis#1'])\n",
            encoding="utf-8")

    def test_scripts_found_in_every_form(self):
        for cmd, want in ((f'bash "{self.s}/ship_fake.sh"', "SHIP-1"), (f"cd {self.s} && bash ship_fake.sh", "SHIP-1"),
                          (f"bash {self.s}/ship_noext", "SHIP-1"), (f"cd {self.s} && ./ship_noext", "SHIP-1"),
                          (f"source '{self.s}/ship_fake.sh'", "SHIP-1"),
                          (f'bash "{self.s}/ecs_fake.sh"', "ECS-1"), (f"cd {self.s} && sh ecs_fake.sh", "ECS-1"),
                          (f"python3 {self.s}/argv_merge.py", "SHIP-1"), (f"python3 {self.s}/str_merge.py", "SHIP-1"),
                          (f"python3 -u {self.s}/tool_merge.py", "SHIP-1")):
            self.assertEqual(self.rule(cmd), want, cmd)

    def test_python_c_bodies(self):
        for cmd, want in (
            ('python3 -c "import subprocess; subprocess.run([\'gh\',\'pr\',\'merge\',\'12\'])"', "SHIP-1"),
            ("python3 -c 'import os; os.system(\"" + MERGE + " 12\")'", "SHIP-1"),
            ('python3 -c "import subprocess; subprocess.run([\'aws\',\'ecs\',\'execute-command\',\'--task\',\'t\'])"',
             "ECS-1"),
        ):
            self.assertEqual(self.rule(cmd), want, cmd)
        self.assertIsNone(self.rule(f"python3 -c \"print('never {MERGE} by hand')\""))

    def test_false_positives_pass(self):
        for cmd in (f"python3 {self.s}/docs_edit.py", f"bash -n {self.s}/ship_fake.sh", f"cat {self.s}/ship_fake.sh",
                    f"sh -n {self.s}/ship_noext"):
            self.assertIsNone(self.rule(cmd), cmd)

    def test_ecs_bypass_still_covers_a_script(self):
        r = g.check(f'AA_ECSX_BYPASS=1 bash "{self.s}/ecs_fake.sh"', cwd=self.root, proc=NO_PROC)
        self.assertNotEqual((r.rule if r else None, getattr(r, "ask", False)), ("ECS-1", False))


class KitWriteTest(Case):
    """M11 KIT-1: a Bash write into a vendored kit core copy (28/28 forms passed)."""

    def setUp(self):
        super().setUp()
        self.partner = self.root / "apps" / "AA-Partner"
        self.core = self.partner / "web" / "app" / "_kit" / "core"
        self.core.mkdir(parents=True)
        (self.core / "Button.tsx").write_text("export const a = 1\n", encoding="utf-8")
        self.booking_core = self.root / "apps" / "AA-Booking" / "frontend" / "ui" / "core"
        self.booking_core.mkdir(parents=True)
        self.canon = self.root / "apps" / "AA-CIS-App" / "frontend" / "app" / "_kit" / "core"
        self.canon.mkdir(parents=True)
        subprocess.run(["git", "init", "-q"], cwd=self.partner, check=True, capture_output=True)
        (self.root / "ok.patch").write_text("--- a/web/app/page.tsx\n+++ b/web/app/page.tsx\n@@ -1 +1 @@\n-a\n+b\n",
                                            encoding="utf-8")
        (self.root / "core.patch").write_text(
            "diff --git a/web/app/_kit/core/Button.tsx b/web/app/_kit/core/Button.tsx\n"
            "--- a/web/app/_kit/core/Button.tsx\n+++ b/web/app/_kit/core/Button.tsx\n", encoding="utf-8")

    def test_writes_into_a_copy_are_refused(self):
        p, b = self.core / "Button.tsx", self.booking_core / "Card.tsx"
        for cmd in (f"sed -i 's/a/b/' {p}", f"cp /tmp/Button.tsx {b}", f"echo x | tee {p}", f"echo x >> {p}",
                    f"cat > {p} <<'EOF'\nexport const x = 1\nEOF", f"perl -pi -e 's/a/b/' {b}",
                    f"dd if=/tmp/x of={p}", f"mv /tmp/x {self.core}/", f"cd {self.partner} && sed -i s/a/b/ "
                    "web/app/_kit/core/Button.tsx", f"cp -t {self.core} /tmp/x",
                    f"git -C {self.partner} apply {self.root}/core.patch",
                    f"git -C {self.partner} apply /nonexistent/kit.patch", f"cat x.patch | git -C {self.partner} apply",
                    f"python3 -c \"open('{p}','w').write('x')\"",
                    f"python3 -c \"from pathlib import Path; Path('{p}').write_text('x')\""):
            self.assertEqual(self.rule(cmd), "KIT-1", cmd)

    def test_reads_and_the_canonical_copy_pass(self):
        p = self.core / "Button.tsx"
        for cmd in (f"cat {p}", f"cp {p} /tmp/x", f"grep -rn Button {self.core}", f"sed -n 1,5p {p}",
                    f"sed -i 's/a/b/' {self.canon}/Button.tsx", f"echo x > {self.canon}/Card.tsx",
                    "tools/kit/kit-sync.sh crm-web", f"git -C {self.partner} apply {self.root}/ok.patch",
                    f"git -C {self.partner} apply --check {self.root}/core.patch", f"diff {p} {self.canon}/Button.tsx",
                    f"python3 -c \"print(open('{p}').read())\""):
            self.assertIsNone(self.rule(cmd), cmd)

    def test_refused_through_the_wrapper(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "AA_"))}
        env.update(CLAUDE_PROJECT_DIR=self.tmp.name, AWS_CONFIG_FILE="/dev/null")
        r = subprocess.run([str(HERE / "aa-shell-guard.sh")], text=True, capture_output=True, env=env, timeout=30,
                           input=json.dumps({"tool_name": "Bash", "cwd": str(self.root),
                                             "tool_input": {"command": f"sed -i s/a/b/ {self.core}/Button.tsx"}}))
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("KIT-1", r.stderr)
        self.assertIn("kit-sync.sh", r.stderr)

    def test_rule_ids_have_a_fix(self):
        for rule in g.RULE_IDS:
            self.assertIn(rule, g.FIX)


if __name__ == "__main__":
    unittest.main()
