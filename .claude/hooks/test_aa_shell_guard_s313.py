"""Tests for the rules of aa_shell_guard.py that come from the lesson log (AA-1425 C, S313).

Every rule: the form its lesson records is refused, and the near misses pass. Invented names only; nothing in a command
string is ever run. Run: python3 .claude/hooks/test_aa_shell_guard_s313.py   (root CI: Docs lint, "Claude hook tests")
"""

from __future__ import annotations

import ast
import os
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import aa_shell_guard as g  # noqa: E402
import shell_guard_core as core  # noqa: E402

NO_PROC = Path("/nonexistent-proc")  # memory unreadable: RAM-1 stays quiet
SCRATCH = "/tmp/claude-1000/s/0001/scratchpad"


class RuleCase(unittest.TestCase):
    def rule(self, cmd: str, cwd: Path | None = None, subagent: bool = False) -> str | None:
        r = g.check(cmd, cwd=cwd, proc=NO_PROC, subagent=subagent)
        return r.rule if r else None

    def refused(self, rule: str, *cmds: str) -> None:
        for cmd in cmds:
            with self.subTest(refused=cmd):
                self.assertEqual(self.rule(cmd), rule)

    def passes(self, *cmds: str) -> None:
        for cmd in cmds:
            with self.subTest(passes=cmd):
                self.assertIsNone(self.rule(cmd))


class PaidServiceTest(RuleCase):
    def test_enabling_a_paid_service_is_refused(self):
        self.refused("PAID-1",
                     "aws guardduty create-detector --enable --profile aa365-sso --region us-west-1",
                     "aws guardduty update-detector --detector-id d1 --enable --profile p --region us-west-1",
                     "aws --profile p --region us-west-1 securityhub enable-security-hub --no-enable-default-standards",
                     "aws configservice put-configuration-recorder --configuration-recorder name=default",
                     "aws configservice start-configuration-recorder --configuration-recorder-name default",
                     "aws inspector2 enable --resource-types ECR", "aws macie2 enable-macie", "aws detective create-graph",
                     "bash -c 'aws macie2 enable-macie --region us-west-1'")

    def test_reads_turning_off_and_help_pass(self):
        self.passes("aws guardduty list-detectors --profile aa365-sso --region us-west-1",
                    "aws guardduty update-detector --detector-id d1 --no-enable --profile p",
                    "aws guardduty delete-detector --detector-id d1", "aws securityhub describe-hub",
                    "aws securityhub enable-security-hub help", "aws inspector2 disable --resource-types ECR",
                    "grep -rn 'aws macie2 enable-macie' docs")


class OrgResourceTest(RuleCase):
    def test_new_repos_and_org_settings_are_refused(self):
        self.refused("ORG-1",
                     "gh repo create AdventureAsia365-Ecosys/AA-Website --public",
                     "tools/github/as-app.sh -- gh repo create AdventureAsia365-Ecosys/demo --public",
                     "gh repo fork some/repo --org demo",
                     "gh api -X POST orgs/AdventureAsia365-Ecosys/repos -f name=demo",
                     "gh api /orgs/demo/rulesets --method POST --input rules.json",
                     "gh api -X PUT orgs/demo/actions/permissions/selected-actions --input x.json",
                     "gh api -X PUT user/installations/1/repositories/2",
                     "gh secret set TOKEN --org demo < f", "gh secret delete TOKEN -o demo",
                     "gh variable set REGION --org=demo --body us-west-1")

    def test_repo_level_work_and_reads_pass(self):
        self.passes("gh repo view AdventureAsia365-Ecosys/AA-Website", "gh repo list demo",
                    "gh api orgs/demo/rulesets", "gh api orgs/demo/actions/permissions --jq .allowed_actions",
                    "gh api -X POST repos/demo/AA-Booking/issues/1/labels -f 'labels[]=x'",
                    "gh api -X PUT repos/demo/AA-Booking/actions/permissions -F enabled=true",
                    "gh api -X POST app/installations/1/access_tokens", "gh secret set TOKEN -R demo/AA-Booking",
                    "gh secret list --org demo", "gh variable set REGION -R demo/AA-Booking --body x")


class PrLabelTest(RuleCase):
    def test_label_flags_are_refused(self):
        self.refused("LABEL-1",
                     "tools/github/as-app.sh -- gh pr edit 1 --add-label secret-scan-baseline-reviewed",
                     "gh pr edit 1 -R demo/AA-Booking --add-label=x", "gh pr create --title t --body b --label x",
                     "gh pr create -t t -b b -l x")

    def test_rest_labels_and_other_edits_pass(self):
        self.passes("gh api -X POST repos/demo/AA-Booking/issues/1/labels -f 'labels[]=secret-scan-baseline-reviewed'",
                    "gh pr edit 1 --title 'fix: x'", "gh pr edit 1 --remove-label x", "gh pr list --label x",
                    "gh issue create --label x --title t", "git log -l 5")


class CostExplorerTest(RuleCase):
    def test_repeated_group_by_is_refused(self):
        self.refused("AWSCE-1",
                     "aws ce get-cost-and-usage --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE "
                     "--group-by Type=DIMENSION,Key=USAGE_TYPE --profile p",
                     "aws ce get-cost-forecast --group-by=Type=DIMENSION,Key=SERVICE --group-by=Type=TAG,Key=App")

    def test_one_flag_passes(self):
        self.passes("aws ce get-cost-and-usage --group-by Type=DIMENSION,Key=SERVICE Type=DIMENSION,Key=USAGE_TYPE",
                    "aws ce get-cost-and-usage --group-by Type=DIMENSION,Key=SERVICE; "
                    "aws ce get-cost-and-usage --group-by Type=DIMENSION,Key=USAGE_TYPE")


class EvalEnvTest(RuleCase):
    def test_eval_of_unexported_credentials_is_refused(self):
        self.refused("ENV-2",
                     'eval "$(aws configure export-credentials --profile acc1-admin --format env-no-export)"; '
                     "aws budgets describe-budgets --account-id 1",
                     "eval $(aws configure export-credentials --profile p --format env-no-export) && terraform plan",
                     "bash -c 'eval \"$(aws configure export-credentials --format=env-no-export --profile p)\"; aws s3 ls'")

    def test_exported_or_one_command_forms_pass(self):
        self.passes('eval "$(aws configure export-credentials --profile p --format env)"; aws sts get-caller-identity',
                    "env $(aws configure export-credentials --profile x --format env-no-export | tr '\\n' ' ') aws s3 ls",
                    "C=$(aws configure export-credentials --profile x --format env-no-export); test -n \"$C\"",
                    "grep -rn 'eval \"$(aws configure export-credentials --format env-no-export)\"' docs")


class ShipBackgroundTest(RuleCase):
    def test_a_ship_step_with_an_ampersand_is_refused(self):
        self.refused("SHIP-1",
                     "python3 tools/github/ship_wave.py cis#1 > .tmp-session/x.log 2>&1 &",
                     "nohup python3 tools/github/ship_wave.py root#1 > .tmp-session/x.log 2>&1 & echo started",
                     "(python3 tools/github/ship_merge.py root#1 2>&1 | tail -2) > .tmp-session/x.log &",
                     "tools/github/dbmig.sh cis/330 apply > .tmp-session/x.log & wait",
                     "python3 tools/github/ship_wave.py cis#1 2>&1 | tee .tmp-session/x.log &")

    def test_a_step_anywhere_in_the_background_list_or_group_is_refused(self):
        step = "python3 tools/github/ship_wave.py cis#1"
        self.refused("SHIP-1",
                     f"{step} > l 2>&1 && echo ok &", f"{step} || echo bad > y &", f"({step}; echo $? > rc) &",
                     f"{{ {step} > l; echo $? > rc; }} &",
                     f"cd /w && ({step} > l 2>&1; echo rc=$? >> l) > /dev/null 2>&1 &",
                     f"({step} > l; echo done) & wait", f"echo start\n{step} &&\n  echo ok &\ntail -1 l",
                     f"for p in a b; do sleep 1; done; if true; then {step}; fi &", f"(sleep 1 && {{ {step}; }}) &",
                     f"({step} &)", f"{step} \\\n  --wait-deploy &", f"run() {{ {step} & }}; run", f"X=$({step}) &",
                     f"bash -c '{step} > l; echo $? > rc' &", f"nohup bash -c '{step}' > l 2>&1 & echo started")

    def test_a_step_before_or_after_the_background_list_passes(self):
        step = "python3 tools/github/ship_wave.py cis#1"
        self.passes(f"{step}; sleep 1 > l &", f"{step}\nsleep 1 > l & wait", f"(sleep 1; echo x) > l & {step}",
                    f"{{ {step}; echo $? > rc; }}; sleep 1 > l &", f"({step}; sleep 1 > l &)",
                    f"sleep 1 > l & ({step})", f"case $x in a) {step} ;; esac; sleep 1 > l &",
                    f"bash -c '{step}'; sleep 1 > l &", f"{step} > a\\&b", f"bash -c 'sleep 1' > l & {step}")
        self.assertIsNone(g._rule_ship_background(core.texts_of(f"{step}; sleep 1 &")[0]))

    def test_foreground_and_other_jobs_pass(self):
        self.passes("python3 tools/github/ship_wave.py cis#1 > .tmp-session/x.log 2>&1",
                    "python3 tools/github/ship_wave.py cis#1 &> .tmp-session/x.log && tail -3 .tmp-session/x.log",
                    "gh run watch 1 > .tmp-session/w.log 2>&1 & python3 tools/github/ship_wave.py cis#1",
                    "grep -n 'ship_wave.py x &' docs/x.md")


class HandWrittenScriptTest(RuleCase):
    """Rules that read the .tmp-session / scratchpad script a command runs."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name) / ".tmp-session" / "S900"
        self.dir.mkdir(parents=True)

    def script(self, name: str, text: str) -> str:
        p = self.dir / name
        p.write_text(text, encoding="utf-8")
        return str(p)

    def test_a_script_that_calls_ship_wave_is_a_ship_script(self):
        sh = self.script("ship.sh", "#!/bin/bash\nN=$(grep -o 'pull/[0-9]*' log | head -1)\n"
                                    "python3 tools/github/ship_wave.py cis#$N\n")
        py = self.script("ship.py", "import subprocess\nsubprocess.run(['python3', 'tools/github/ship_wave.py'])\n")
        imp = self.script("imp.py", "from tools.github import ship_wave\nship_wave.main()\n")
        self.refused("SHIP-1", f"bash {sh}", f"python3 {py}", f"python3 {imp}")
        note = self.script("note.sh", "#!/bin/bash\n# then run ship_wave.py by hand\necho ready\n")
        self.passes(f"bash {note}", "python3 tools/github/ship_wave.py root#874")

    def test_a_script_that_starts_the_exec_wrapper_is_refused(self):
        cjs = self.script("link_test.cjs", "const { spawnSync } = require('node:child_process')\n"
                                           "spawnSync('tools/ecs/ecsx.sh', ['/x/q.py', 'ACTION=inject'])\n")
        py = self.script("inject.py", "import subprocess\nsubprocess.run(['tools/ecs/ecsx.sh', 'q.py'])\n")
        sh = self.script("poll.sh", "#!/bin/bash\nout=$(timeout 280 tools/ecs/ecsx.sh q.py 2>&1 | tail -1)\n")
        loc = self.script("loc.sh", "python3 tools/ecs/ecsx_local.py q.py\n")
        self.refused("ECS-1", f"node {cjs} --inject auto", f"cd {self.dir} && node link_test.cjs", f"python3 {py}",
                     f"NODE_OPTIONS=--max-old-space-size=2048 timeout 60 node --no-warnings {cjs}", f"bash {sh}",
                     f"bash {loc}")

    def test_a_script_that_only_writes_its_payload_passes(self):
        cjs = self.script("link_test.cjs", "const fs = require('node:fs')\n// the orchestrator runs tools/ecs/ecsx.sh\n"
                                           "fs.writeFileSync('payload.py', 'print(1)')\n")
        msg = self.script("msg.cjs", "console.log('now run tools/ecs/ecsx.sh payload.py')\n")
        sh = self.script("msg.sh", "echo 'now run tools/ecs/ecsx.sh payload.py'\n")
        self.passes(f"node {cjs} --inject wait", f"node {msg}", f"bash {sh}", f"node --check {self.dir}/gone.cjs",
                    f"cat {cjs}", f"node -e 'require(\"{cjs}\")'")

    def test_a_script_that_calls_curl_and_prints_the_wrapper_command_passes(self):
        cjs = self.script("printed.cjs", """const { execFile } = require('child_process')
const cmd = `cd /w && tools/ecs/ecsx.sh q.py PAYLOAD=$(cat p.b64)`
const ip = () => new Promise((res) => execFile('curl', ['-s', 'https://example.test/ip'], (e, out) => {
  console.log(`then run: ${cmd}, or tools/ecs/ecsx.sh by hand`); res(out) }))
console.log('The orchestrator runs: ' + cmd)
""")
        py = self.script("printed.py", "import subprocess\nCMD = 'tools/ecs/ecsx.sh q.py'\n"
                                       "subprocess.run(['curl', '-s', 'https://example.test'])\nprint('run', CMD)\n")
        self.passes(f"node {cjs}", f"node {cjs} --run", f"python3 {py}")

    def test_the_wrapper_in_a_variable_an_alias_or_a_helper_is_refused(self):
        for name, text in {
            "held.cjs": "const cp = require('child_process')\nconst WRAP = path.join(ROOT, 'tools/ecs/ecsx.sh')\n"
                        "cp.spawnSync('bash', [WRAP, 'q.py'])\n",
            "tpl.cjs": "const W = 'tools/ecs/ecsx.sh'\nexecSync(`cd /w && ${W} q.py`)\n",
            "promise.mjs": "const pexec = util.promisify(execFile)\nawait pexec('bash', ['tools/ecs/ecsx.sh', 'q.py'])\n",
            "alias.mjs": "import { spawn as go } from 'node:child_process'\ngo('tools/ecs/ecsx.sh', ['q.py'])\n",
            "helper.cjs": "function sh(cmd, ...args) { return spawnSync(cmd, args) }\nsh('tools/ecs/ecsx.sh', 'q.py')\n",
            "held.py": "import subprocess as sp\nCMD = ['bash', 'tools/ecs/ecsx.sh', 'q.py']\nsp.run(CMD, check=True)\n",
            "from.py": "from subprocess import run as go\ngo(\n    ['tools/ecs/ecsx.sh', 'q.py'],\n)\n",
            "helper.py": "import subprocess\ndef sh(args):\n    return subprocess.run(args)\n"
                         "sh(['tools/ecs/ecsx.sh', 'q.py'])\n",
            "fstr.py": "import os\nW = 'tools/ecs/ecsx.sh'\nos.system(f'{W} q.py')\n",
        }.items():
            self.refused("ECS-1", f"{'python3' if name.endswith('.py') else 'node'} {self.script(name, text)}")

    def test_a_script_with_both_inject_modes_is_judged_by_its_mode(self):
        body = """const { execFile } = require('child_process')
const out = { inject: '%s' }
if (process.argv[2] === '--inject') out.inject = process.argv[3]
if (out.inject === 'auto') execFile('bash', ['tools/ecs/ecsx.sh', 'q.py'])
else console.log('The orchestrator runs: tools/ecs/ecsx.sh q.py')
"""
        wait, auto = self.script("wait.cjs", body % "wait"), self.script("auto.cjs", body % "auto")
        self.passes(f"node {wait} --run", f"node {wait} --inject wait", f"node {auto} --inject=wait")
        self.refused("ECS-1", f"node {wait} --inject auto", f"node {wait} --inject=auto", f"node {auto} --run",
                     f"node {wait} --inject \"$MODE\"")
        py = self.script("auto.py", "import argparse, subprocess\np = argparse.ArgumentParser()\n"
                                    "p.add_argument('--inject', default='auto')\nif p.parse_args().inject == 'auto':\n"
                                    "    subprocess.run(['tools/ecs/ecsx.sh', 'q.py'])\n")
        self.passes(f"python3 {py} --inject wait")
        self.refused("ECS-1", f"python3 {py}")

    def test_a_pinned_browser_build_is_refused(self):
        pin = self.script("verify.cjs", "const b = await chromium.launch({ executablePath: "
                                        "'/home/u/.cache/ms-playwright/chromium-1217/chrome-linux/chrome' })\n")
        var = self.script("verify2.mjs", "const EXE = '/c/ms-playwright/chromium_headless_shell-1248/x'\n"
                                         "await chromium.launch({ executablePath: EXE })\n")
        py = self.script("verify.py", "b = p.chromium.launch(executable_path='/c/ms-playwright/chromium-1217/chrome')\n")
        self.refused("PW-1", f"node {pin}", f"node {var}", f"python3 {py}")

    def test_default_launch_passes(self):
        ok = self.script("verify.cjs", "const b = await chromium.launch({ headless: true, args: ['--disable-gpu'] })\n")
        env = self.script("verify3.cjs", "await chromium.launch({ executablePath: process.env.CHROME })\n")
        ls = self.script("clean.cjs", "// build chromium-1217 was removed\nconsole.log('ms-playwright/chromium-1217')\n")
        self.passes(f"node {ok}", f"node {env}", f"node {ls}", "node tools/uat/run.cjs")


class ScratchPostgresTest(RuleCase):
    def test_the_orchestrator_stays_out_of_a_lane_cluster(self):
        self.refused("PG-1", f"pg_ctl -D {SCRATCH}/a-1158p2-pg start",
                     f"/usr/lib/postgresql/16/bin/pg_ctl -D {SCRATCH}/l3-crm/pg -o '-p 5544' start",
                     f"initdb -U postgres {SCRATCH}/l3-pg", f"PGDATA={SCRATCH}/l3-pg pg_ctl start",
                     f"postgres -D {SCRATCH}/l3-pg -p 5544", f"pg_ctl -D {SCRATCH}/l3-pg restart")

    def test_a_search_that_stops_at_the_first_match_is_one_path(self):
        self.assertIsNone(self.rule("f=$(find . -name x -print -quit); rm -f $f"))
        self.assertEqual(self.rule("f=$(find . -name '*.x'); rm -f $f"), "ZSH-1")

    def test_its_own_cluster_and_a_lane_pass(self):
        self.passes(f"pg_ctl -D {SCRATCH}/orch-pg -o '-p 55433' start", f"initdb -D {SCRATCH}/orch-pg-2/data",
                    "pg_ctl -D /var/lib/postgresql/16/main status", f"ls {SCRATCH}/l3-pg",
                    f"/usr/lib/postgresql/16/bin/pg_ctl -D {SCRATCH}/g3-cis-pg/data stop -m fast",
                    f"pg_ctl -D {SCRATCH}/l3-pg status")
        self.assertIsNone(self.rule(f"pg_ctl -D {SCRATCH}/l3-pg start", subagent=True))


class SessionFolderTest(RuleCase):
    """RMIMPORT-1 (GRD-13): a session folder another session's script still imports is not removed."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ws = Path(self.tmp.name)
        p = unittest.mock.patch.object(g, "ROOT", self.ws)
        p.start()
        self.addCleanup(p.stop)
        self.put("S270/live/demo/lib.mjs", "export const x = 1\n")
        self.put("S270/other/notes.py", "print(1)\n")

    def put(self, rel: str, text: str) -> None:
        p = self.ws / ".tmp-session" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def rm(self, cmd: str) -> str | None:
        return self.rule(cmd, cwd=self.ws)

    def test_a_js_import_keeps_the_folder(self):
        self.put("S275/demo-p2/run_chain.mjs", "import { x } from '../../S270/live/demo/lib.mjs'\n")
        for cmd in ("rm -rf .tmp-session/S270", "rm -r .tmp-session/S270/live", "cd .tmp-session && rm -rf S270 S269",
                    f"rm -rf {self.ws}/.tmp-session/S270/", "git clean -fdx .tmp-session/S270"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.rm(cmd), "RMIMPORT-1")
        r = g.check("rm -rf .tmp-session/S270", cwd=self.ws, proc=NO_PROC)
        self.assertIn("S275/demo-p2/run_chain.mjs imports ../../S270/live/demo/lib.mjs", r.message())
        # a folder of S270 that nothing imports, the importer's own folder, a plain file
        for cmd in ("rm -rf .tmp-session/S270/other", "rm -rf .tmp-session/S275", "rm .tmp-session/S270/live/demo/lib.mjs",
                    "rm -rf .tmp-session/S999"):
            with self.subTest(cmd=cmd):
                self.assertIsNone(self.rm(cmd))

    def test_require_and_python_paths_count(self):
        self.put("S276/a.cjs", "const lib = require('../S270/live/demo/lib.cjs')\n")
        self.assertEqual(self.rm("rm -rf .tmp-session/S270"), "RMIMPORT-1")
        (self.ws / ".tmp-session/S276/a.cjs").unlink()
        self.put("S276/b.py", f"import sys\nsys.path.insert(0, '{self.ws}/.tmp-session/S270/live/demo')\n")
        self.assertEqual(self.rm("rm -rf .tmp-session/S270"), "RMIMPORT-1")

    def test_a_mention_or_the_same_session_does_not_count(self):
        self.put("S275/notes.py", "# import from S270 once\nLOG = '../S270/live/demo/out.log'\n")
        self.put("S270/self.mjs", "import './live/demo/lib.mjs' // S270\n")
        self.assertIsNone(self.rm("rm -rf .tmp-session/S270"))


class NothingRanTest(RuleCase):
    def test_every_refusal_says_that_nothing_ran(self):
        for cmd in ("pkill -f x", "cat > a.py <<'EOF'\nprint(1)\nEOF\naws macie2 enable-macie",
                    f"pg_ctl -D {SCRATCH}/l3-pg start"):
            r = g.check(cmd, proc=NO_PROC)
            self.assertTrue(r.message().endswith(core.NOTHING_RAN), cmd)
        self.assertTrue(core.check("pkill -f x", proc=NO_PROC).message().endswith(core.NOTHING_RAN))

    def test_no_helper_is_defined_twice(self):
        # a second top-level `def` of a name silently replaces the first, so another rule reads the wrong helper
        for mod in (g, core):
            tree = ast.parse(Path(mod.__file__).read_text(encoding="utf-8"))
            names = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))]
            self.assertEqual(sorted({n for n in names if names.count(n) > 1}), [], mod.__name__)

    def test_every_rule_has_a_fix_text(self):
        for rule in g.RULE_IDS:
            self.assertIn(rule, g.FIX)


if __name__ == "__main__":
    os.environ.pop("GIT_DIR", None)
    unittest.main()
