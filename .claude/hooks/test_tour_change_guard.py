"""Tests for tour_change_guard.py / tour-change-guard.sh (AA-1428). Run: python3 .claude/hooks/test_tour_change_guard.py

What marks a tour change and what does not (every row of tour_change_patterns.py runs its own example), what a pending
change blocks and what it never blocks, the Stop reminder, the waiver, broken state and the worktree path. Invented
script names, ids and issue numbers; a fake workspace root; no command of these texts is ever run.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "tools" / "sync"))
import tour_change_guard as g  # noqa: E402
import tour_change_patterns as pat  # noqa: E402

ts = g.tour_state
ECSX = "/ws/tools/ecs/ecsx.sh"
API = "https://api-cis.lumiguides.it.com/admin"
HELPER = """'use strict';
// S999 AA-9001: invented helper
const { open, call } = require('./lib.cjs');
const [cmd, a] = process.argv.slice(2);
(async () => {
  if (cmd === 'regen' && a !== '--run') return;
  if (cmd === 'close') await call(page, 'POST', `/waves/${a}/close`, {});
  else if (cmd === 'report') await call(page, 'GET', `/waves/${a}/report`);
  else await call(page, 'POST', '/run-tour-async', { tour_id: a });
})();
"""
SQL_CLOSE = """import os
MODE = os.environ.get('MODE', 'pick')
async def mode_close(c):
    await c.execute("UPDATE shared.rerun_wave SET status = 'closed', closed_at = now() WHERE id = $1", w)
{'pick': mode_pick, 'enqueue': mode_enqueue, 'close': mode_close}[MODE]()
"""
REPAIR = '''"""AA-9001 slice 2: invented repair of live tours."""
import os
apply = os.environ.get("APPLY") == "1"
SQL = "UPDATE gold_aa_internal.published_tours SET aa_name = $1"
'''


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / "ws"
        self.dir = self.root / ".tmp-session" / "S999"
        self.dir.mkdir(parents=True)
        (self.root / ".git").mkdir()
        self.env = {"CLAUDE_PROJECT_DIR": str(self.root), "AA_SYNC_STATE_DIR": str(self.root / "hookstate"),
                    "AA_SYNC_HOOKLOG": str(self.root / "log.jsonl")}
        patch = mock.patch.dict(os.environ, self.env)
        patch.start()
        self.addCleanup(patch.stop)
        self.state = ts.state_dir()

    def file(self, name: str, text: str) -> Path:
        p = self.dir / name
        p.write_text(text, encoding="utf-8")
        return p

    def marks(self, cmd: str, cwd: Path | None = None) -> list[tuple[str, str]]:
        return [(c[0], c[2]) for r in g.runs(cmd, cwd or self.dir) if (c := g.change_of(r))]

    def event(self, tool: str, tool_input: dict, event: str = "PreToolUse") -> dict:
        return {"session_id": "s1", "hook_event_name": event, "cwd": str(self.dir), "tool_name": tool,
                "tool_input": tool_input}

    def refusal(self, tool: str, **tool_input) -> str:
        return g.before(self.event(tool, tool_input))[0] or ""

    def pend(self, *issues: str) -> dict:
        return ts.add_change(self.state, "rewrite", "node regen.cjs --run", list(issues))

    def passed(self, minutes: int) -> None:
        """A passing check whose oldest output is `minutes` from now."""
        ts.write(self.state / "last-check.json",
                 {"result": "PASS", "oldest_output_at": ts.iso(ts.now() + timedelta(minutes=minutes))})


def js_of(body: str) -> str:
    """A JSON body the way JS code writes it: { mode: 'apply' }."""
    return re.sub(r'"(\w+)":', r"\1:", body).replace('"', "'")


def example(row) -> tuple[str, str]:
    method, path = row.example.split(" ")
    return method, path.replace("${", "x").replace("}", "")


def layouts(method: str, path: str, body: str = '{"x": 1}', url: str = "${B}") -> dict[str, str]:
    """The same route call the way formatters lay it out and helpers name it: {file name: code}. `path` is literal,
    `body` is JSON."""
    start, rest = path[:path.index("/", 1)] if "/" in path[1:] else path, path[path.index("/", 1):] if "/" in path[1:] else ""
    js, low, py = js_of(body), method.lower(), body.replace("true", "True").replace("false", "False")
    return {
        "a.cjs": f"require('x');\nawait fetch(`{url}{path}`, {{\n  headers: H,\n  method: '{method}',\n  body: J({js}),\n}});\n",
        "b.cjs": f"require('x');\nawait call(\n  page,\n  '{method}',\n  '{path}',\n  {js},\n);\n",
        "c.cjs": f"require('x');\nawait page.evaluate(async (b) => {{\n  const r = await fetch('/api/admin{path}', {{\n"
                 f"    method: '{method}',\n    body: J({js}),\n  }});\n}}, b);\n",
        "d.cjs": f"require('x');\nconst PATH = '{path}';\nawait call(page, '{method}', PATH, {js});\n",
        "e.cjs": f"const {{ api }} = require('./lib.cjs');\nconst P = {{ go: '{path}' }};\nawait api(P.go, '{method}', {js});\n",
        "f.py": f"import httpx\nhttpx.request(\n    '{method}',\n    f'{{BASE}}{path}',\n    json={py},\n)\n",
        "g.py": f"import urllib.request\nreq = urllib.request.Request(\n    f'{{BASE}}{path}',\n    data=b'{body}',\n"
                f"    method='{method}',\n)\n",
        "h.py": f"import urllib.request\nBASE = 'https://api.example/admin{start}'\nBODY = '{body}'\n"
                f"urllib.request.Request(f\"{{BASE}}{rest}\", data=BODY, method='{method}')\n",
        "i.py": f"import requests\nROOT = 'https://api.example/admin'\nURL = ROOT + '{path}'\n"
                f"requests.{low}(URL, json={py})\n",
        "j.cjs": f"require('x');\nconst body = {js};\nawait call(page, '{method}', '{path}', body);\n",
        "k.cjs": f"require('x');\nawait page.request.{low}(api('{path}'), {{\n  data: {{ ...base, ...{js} }},\n}});\n",
    }


class PatternTable(Case):
    """Every row of the table marks its example, through each way a route can be called."""

    def test_route_layouts(self):
        for row in pat.ROUTES:
            method, path = example(row)
            for name, code in layouts(method, path, *(row.switch.examples[:1] if row.switch else ())).items():
                self.file(name, code)
                with self.subTest(route=row.example, code=code):
                    self.assertEqual([m[0] for m in self.marks(f"{'node' if 'js' in name else 'python3'} {name}")], [row.kind])

    def test_helpers_with_their_own_method_and_shell_variables(self):
        self.file("default.py", "import os, urllib.request\ndef call(p, body=None):\n    return urllib.request.Request(B + p, "
                                "method='POST' if body is not None else 'GET')\nif os.environ.get('MODE') == 'send':\n"
                                "    call('/admin/ai-gateway/batches', {})\nelse:\n    call('/admin/ai-gateway/batches')\n")
        self.file("data.py", "import urllib.request\nurllib.request.urlopen(urllib.request.Request(\n  f'{B}/run-batch',\n  data=b'{}'))\n")
        self.file("post.cjs", "const { post } = require('./lib.cjs');\nawait post('/run-tour-async', {});\n")
        self.file("concat.cjs", "require('x');\nawait call(page, 'POST', '/tours/' + t.id + '/draft/publish', {});\n")
        self.file("curl.sh", f'API={API}\nURL="$API/run-tour-async"\ncurl -s -X POST "$URL" -d @b.json\n')
        for cmd in ("MODE=send python3 default.py", "export MODE=send; python3 default.py", "python3 data.py", "node post.cjs",
                    "node concat.cjs", "bash curl.sh", f'URL={API}/run-tour-async; curl -X POST "$URL"',
                    f"U={API}; curl -d '{{}}' ${{U}}/run-tour-async", f"curl -sXPOST {API}/run-tour-async",
                    f"curl -s -F file=@x.xlsx {API}/ingest-s3"):
            with self.subTest(cmd=cmd):
                self.assertEqual(len(self.marks(cmd)), 1)
        self.assertEqual(self.marks("MODE=list python3 default.py"), [])

    def test_a_string_only_a_reading_call_uses_does_not_mark(self):
        self.file("read.cjs", "require('x');\nawait call(page, 'POST', '/login', {});\nconst RAW = '/ai-gateway/batches';\n"
                              "await call(\n  page,\n  'GET',\n  '/ai-gateway/batches',\n);\nawait get(RAW);\nawait get(page, '/content-workspace/tours?limit=9');\nawait fetch(RAW);\n"
                              "await page.goto('https://x.example/photos/match');\nconsole.log('then POST /run-tour-async');\n")
        self.file("read.py", '"""Same as POST /admin/run-tour-async, read only."""\nimport requests\nrequests.post(f"{B}/login")\n'
                             'requests.get(\n    f"{B}/ai-gateway/batches",\n)\n')
        self.assertEqual(self.marks("node read.cjs"), [])
        self.assertEqual(self.marks("python3 read.py"), [])

    def test_routes(self):
        for row in pat.ROUTES:
            method, path = example(row)
            body = row.switch.examples[0] if row.switch else "{}"
            py = body.replace("true", "True").replace("false", "False")
            self.file("h.cjs", f"const c = require('./lib.cjs');\nawait c.call(page, '{method}', `{path}`, {js_of(body)});\n")
            self.file("h.py", f"import httpx\nhttpx.{method.lower()}(f'{{B}}{path}', json={py})\n")
            self.file("f.mjs", f"await fetch(`{API}{path}`, {{ method: '{method}', body: '{body}' }});\n")
            for cmd in ("node h.cjs", "python3 h.py", "node f.mjs", f"curl -s -X {method} '{API}{path}' -d '{body}'"):
                with self.subTest(route=row.example, cmd=cmd):
                    self.assertEqual([m[0] for m in self.marks(cmd)], [row.kind])
            with self.subTest(route=row.example, read=True):
                self.assertEqual(self.marks(f"curl -s {API}{path}"), [])


# The request fields of AA-CIS-App api/routers on 16/12/2026: what each route does with a body that has no switch.
DRY_WITHOUT_A_SWITCH = ("/photos/match", "/photos/destination-match", "/photos/import", "/photos/sku-backfill",
                        "/places/backfill", "/places/shapes/backfill", "/places/validity/fix", "/places/merges/x1/undo",
                        "/places/relocate", "/places/dedupe/run", "/raw-tours/sheet-backfill", "/reference-prices/parse",
                        "/reference-prices/import", "/content-workspace/supplier-links/apply-suggestions",
                        "/quality/lineage/fanout/x1/recheck")
WRITES_WITHOUT_A_SWITCH = ("/ingest-s3", "/photos/sync", "/photos/sources/x1/sync", "/ai-gateway/batches")


class DryRuns(Case):
    """A route with a dry run marks by the switch its own request has, in the words of the API."""

    def bodies(self, path: str, body: str) -> dict[str, str]:
        """{command: what it is} of the same request by curl, node and python, in every layout."""
        out = {f"curl -s -X POST {API}{path} -d '{body}'": "curl", f"curl -d '{body}' {API}{path}": "curl, body first",
               f'curl -X POST "{API}{path}" -d "{body.replace(chr(34), chr(92) + chr(34))}"': "curl, escaped",
               f"curl -X POST {API}{path} \\\n  -H 'a: b; c' \\\n  --data-raw '{body.replace(', ', chr(44) + chr(10))}'": "curl, lines",
               f"B='{body}'; curl -X POST {API}{path} -d \"$B\"": "curl, variable",
               f"curl -X POST {API}{path} -d @- <<'E'\n{body}\nE": "curl, heredoc"}
        self.file("body.json", body)
        out[f"curl -X POST {API}{path} -d @body.json"] = "curl, file"
        for name, code in layouts("POST", path, body).items():
            self.file(f"{path.replace('/', '_')}{name}", code)
            out[f"{'node' if 'js' in name else 'python3'} {path.replace('/', '_')}{name}"] = code
        return out

    def check(self, path: str, body: str, marked: bool) -> None:
        for cmd, what in self.bodies(path, body).items():
            with self.subTest(cmd=cmd, what=what):
                self.assertEqual(len(self.marks(cmd)), int(marked))

    def switch(self, path: str):
        return next(r.switch for r in pat.ROUTES if "POST" in r.methods and re.search(r.path, path))

    def test_the_table_knows_every_route_with_a_dry_run(self):
        for paths, default in ((DRY_WITHOUT_A_SWITCH, True), (WRITES_WITHOUT_A_SWITCH, False)):
            for path in paths:
                self.assertIs(self.switch(path).dry_default, default, path)

    def test_the_body_decides(self):
        for path in (*DRY_WITHOUT_A_SWITCH, *WRITES_WITHOUT_A_SWITCH):
            write, dry = self.switch(path).examples
            self.check(path, write.replace("{", '{"country": "Utopia", '), True)
            self.check(path, dry.replace("{", '{"country": "Utopia", '), False)

    def test_a_body_without_the_switch(self):
        for path in DRY_WITHOUT_A_SWITCH:
            self.check(path, '{"country": "Utopia"}', False)
        for path in WRITES_WITHOUT_A_SWITCH:
            self.check(path, '{"country": "Utopia"}', True)

    def test_relocate_modes(self):
        for body, marked in (('{"mode": "unhide"}', True), ('{"mode": "hide", "confirm": true}', True),
                             ('{"mode": "hide_flagged", "confirm": true}', True), ('{"mode": "hide"}', False),
                             ('{"mode": "hide_flagged", "confirm": false}', False)):
            self.check("/places/relocate", body, marked)

    def test_a_value_that_cannot_be_read_marks(self):
        call = "await call(page, 'POST', '/photos/match', {});\n"
        for n, (head, body, marked) in enumerate((
                ("const mode = process.argv[2];", "{ dry_run: mode !== 'go-on' }", True),
                ("const dry_run = !process.argv.includes('--really');", "{ dry_run }", True),
                ("const DRY = false;", "{ dry_run: DRY }", True), ("const DRY = true;", "{ dry_run: DRY }", False),
                ("const body = JSON.parse(fs.readFileSync('b.json'));", "body", True),
                ("const body = JSON.parse(fs.readFileSync('b.json')); body.dry_run = true;", "body", False),
                ("const body = { country: 'Utopia' };", "body", False))):
            self.file(f"v{n}.cjs", f"const {{ call }} = require('./lib.cjs');\n{head}\n{call.format(body)}")
            with self.subTest(head=head, body=body):
                self.assertEqual(len(self.marks(f"node v{n}.cjs")), int(marked))
        self.file("m.py", "import sys, httpx\nhttpx.post(f'{B}/places/relocate', json={'mode': sys.argv[1]})\n")
        self.assertEqual(len(self.marks("python3 m.py hide")), 1)
        self.assertEqual(self.marks("python3 m.py dry_run"), [])
        self.assertEqual(len(self.marks(f"curl -X POST {API}/photos/match -d \"{{\\\"dry_run\\\": $D}}\"")), 1)
        self.assertEqual(len(self.marks(f"curl -X POST {API}/photos/match -d @gone.json")), 1)

    def test_one_call_never_speaks_for_another(self):
        self.file("two.cjs", "require('x');\nawait call(page, 'POST', '/photos/match', { dry_run: true });\n"
                             "await call(page, 'POST', '/ingest-s3', { s3_key: k });\n")
        self.file("job.cjs", "require('x');\nawait call(page, 'POST', '/photos/match', { dry_run: true });\n"
                             "await call(page, 'POST', '/run-tour-async', { tour_id: t });\n")
        self.file("other.cjs", "require('x');\nawait call(page, 'POST', '/retention/run', { dry_run: false });\n"
                               "await call(page, 'POST', '/photos/match', { dry_run: true });\n"
                               "await fetch(u, { mode: 'cors' });\nawait call(page, 'POST', '/places/dedupe/run', {});\n")
        self.file("both.cjs", "require('x');\nfor (const d of [1]) {\n  await call(page, 'POST', '/photos/match', { dry_run: true });\n"
                              "  await call(page, 'POST', '/photos/match', { dry_run: false });\n}\n")
        for name, marked in (("two", 1), ("job", 1), ("other", 0), ("both", 1)):
            with self.subTest(name=name):
                self.assertEqual(len(self.marks(f"node {name}.cjs")), marked)
        a, b = (f"curl -X POST {API}/photos/match -d '{{\"dry_run\": {v}}}'" for v in ("true", "false"))
        self.assertEqual(self.marks(f"{a}; {a}"), [])
        self.assertTrue(self.marks(f"{a}; {b}"))


LOADER = """'use strict';
// S999 AA-9001: invented loader, one mode with a switch and modes without
const { open, call } = require('./lib.cjs');
(async () => {
  const [cmd, a, b] = process.argv.slice(2);
  if (cmd === 'fill') {
    const r = await call(page, 'POST', '/raw-tours/sheet-backfill', { items, apply: b === 'apply' });
  } else if (cmd === 'ingest') {
    const r = await call(page, 'POST', '/ingest-s3', { s3_key: a, dry_run: b !== 'apply' });
  } else if (cmd === 'decide') {
    // the row a person chose
    const r = await call(page, 'POST', `/upload-staging/${a}/decide`, { decision: b, reason: process.argv[5] });
    console.log('DECIDE', b, r.status);
  } else if (cmd === 'preview') {
    await call(page, 'POST', '/ingest-s3', { s3_key: a, dry_run: true });
  } else if (cmd === 'staging') {
    await call(page, 'GET', `/upload-staging/${a}`);
  } else if (cmd === 'finish') {
    await call(page, 'POST', `/waves/${a}/close`, {});
  }
})();
"""


class Modes(Case):
    """A script with several modes, where only some need the write switch."""

    def check(self, name: str, cases: dict[str, int], prog: str = "node") -> None:
        for args, n in cases.items():
            with self.subTest(name=name, args=args):
                self.assertEqual(len(self.marks(f"{prog} {name} {args}")), n)

    def test_a_mode_that_writes_without_the_switch(self):
        self.file("load.cjs", LOADER)
        self.check("load.cjs", {"decide abc approve": 1, "fill utopia dry": 0, "fill utopia": 0, "fill utopia apply": 1,
                                "ingest x.xlsx": 0, "ingest x.xlsx apply": 1, "preview x": 0, "staging abc": 0, "": 0,
                                "nothing": 0, "decide abc --dry-run": 0})
        self.assertEqual(self.marks("node load.cjs decide abc approve"), [("import", "node load.cjs decide")])
        self.pend()
        self.assertTrue(self.refusal("Bash", command="node load.cjs finish 12"))
        self.assertEqual(self.refusal("Bash", command="node load.cjs staging 12"), "")

    def test_ways_to_write_modes(self):
        trash = "await call(page, 'PATCH', `/tours/${id}/trash`, {});"
        regen = "await call(page, 'POST', '/run-tour-async', {});"
        head = "const { call } = require('./lib.cjs');\nconst [cmd, id] = process.argv.slice(2);\nconst RUN = process.argv.includes('--run');\n"
        for n, code in enumerate((
                f"if (cmd === 'regen' && RUN) {regen}\nif (cmd === 'trash') {trash}\n",
                f"if (cmd === 'regen') {{\n  if (!RUN) return;\n  {regen}\n}} else if (cmd === 'trash') {{\n  {trash}\n}}\n",
                f"switch (cmd) {{\n  case 'regen':\n    if (!RUN) break;\n    {regen}\n    break;\n  case 'bin':\n  case 'trash': {{\n    {trash}\n    break;\n  }}\n}}\n",
                f"async function regen() {{\n  if (!RUN) return;\n  {regen}\n}}\nasync function trash() {{\n  {trash}\n}}\n"
                "if (cmd === 'regen') await regen();\nelse if (cmd === 'trash') await trash();\n",
                f"const MODES = {{\n  regen: async () => {{\n    if (RUN) {regen}\n  }},\n  trash: async () => {{\n    {trash}\n  }},\n}};\nawait MODES[cmd]();\n",
                f"if (['trash', 'bin'].includes(cmd)) {{\n  {trash}\n}}\nif (cmd === 'regen' && RUN) {regen}\n")):
            self.file(f"m{n}.cjs", head + code)
            with self.subTest(code=code):
                self.check(f"m{n}.cjs", {"trash 123": 1, "regen": 0, "regen --run": 1, "list": 0})

    def test_a_switch_that_guards_every_mode(self):
        trash = "await call(page, 'PATCH', `/tours/${id}/trash`, {});"
        for n, code in enumerate((
                f"if (!RUN) {{\n  console.log('dry', cmd);\n  return;\n}}\nif (cmd === 'trash') {trash}\n",
                f"async function send(p) {{\n  if (!RUN) return console.log(p);\n  {trash}\n}}\nif (cmd === 'trash') await send(id);\n",
                f"if (cmd === 'trash') {{\n  console.log(id);\n  if (RUN) {trash}\n}}\n")):
            self.file(f"g{n}.cjs", "const { call } = require('./lib.cjs');\nconst [cmd, id] = process.argv.slice(2);\n"
                                   f"const RUN = process.argv.includes('--run');\n{code}")
            self.check(f"g{n}.cjs", {"trash 123": 0, "trash 123 --run": 1})

    def test_python_modes(self):
        self.file("p.py", "import argparse, httpx\nap = argparse.ArgumentParser()\nap.add_argument('cmd')\n"
                          "ap.add_argument('--apply', action='store_true')\nargs = ap.parse_args()\n\n\n"
                          "def fill():\n    if not args.apply:\n        return\n    httpx.post(f'{B}/run-batch', json={})\n\n\n"
                          "if args.cmd == 'fill':\n    fill()\nelif args.cmd == 'trash':\n    for t in ids:\n\n"
                          "        httpx.patch(f'{B}/tours/{t}/trash')\nelif args.cmd in ('look', 'see'):\n    httpx.get(f'{B}/tours')\n")
        self.check("p.py", {"trash 1": 1, "fill": 0, "fill --apply": 1, "look": 0, "see": 0}, "python3")
        self.file("e.py", "import os, sys\nAPPLY = os.environ.get('APPLY') == '1'\n\n\nasync def do_fill(c):\n    if APPLY:\n"
                          "        await c.execute('UPDATE geo.tour_place SET x = 1')\n\n\nasync def do_drop(c):\n"
                          "    await c.execute('DELETE FROM geo.tour_place WHERE id = 1')\n\n\n"
                          "{'fill': do_fill, 'drop': do_drop}[sys.argv[1]](c)\n")
        self.check("e.py", {"drop": 1, "fill": 0, "fill APPLY=1": 1}, ECSX)

    def test_a_script_that_writes_unless_told_not_to(self):
        self.file("d.cjs", "const { call } = require('./lib.cjs');\nif (process.argv.includes('--dry-run')) return;\n"
                           "await call(page, 'POST', '/run-tour-async', {});\n")
        self.check("d.cjs", {"": 1, "--dry-run": 0})
        sql = "q('UPDATE geo.tour_place SET x = 1')\n"
        self.file("on.py", f"import os\nif os.environ.get('DRY_RUN', '1') != '1':\n    {sql}")
        self.file("off.py", f"import os\nif os.environ.get('DRY_RUN') != '1':\n    {sql}")
        self.check("on.py", {"": 0, "DRY_RUN=1": 0, "DRY_RUN=0": 1}, ECSX)
        self.check("off.py", {"DRY_RUN=1": 0, "DRY_RUN=0": 1}, ECSX)

    def test_a_mode_that_starts_another_script(self):
        self.file("load.cjs", LOADER)
        self.file("drive.cjs", "const { execFileSync } = require('child_process');\nconst [cmd] = process.argv.slice(2);\n"
                               "if (cmd === 'all' && process.argv.includes('--run')) go();\n"
                               "if (cmd === 'one') execFileSync('node', ['post.cjs']);\n")
        self.file("post.cjs", "const { post } = require('./lib.cjs');\nawait post('/run-tour-async', {});\n")
        self.check("drive.cjs", {"one": 1, "all": 0})


class CodeRows(Case):
    """Writes in exec scripts that use no staff route."""

    def test_code_rows_in_an_exec_script(self):
        for row in pat.CODE:
            self.file("job.py", f"import os\nif os.environ.get('APPLY') == '1':\n    run('{row.example}')\n")
            with self.subTest(row=row.example):
                self.assertEqual(self.marks(f"{ECSX} job.py APPLY=1"), [(row.kind, "ecsx job.py APPLY=1")])
                self.assertEqual(self.marks(f"{ECSX} job.py"), [])
                self.assertEqual(self.marks(f"{ECSX} job.py APPLY=0 LIMIT=5"), [])

    def test_jobs_an_exec_script_enqueues(self):
        for kind, names in pat.JOB_KINDS.items():
            for name in names:
                for code in (f"await enqueue(\n        pool, '{name}', p)", f"K = '{name}'\nawait queue.enqueue(pool, K, p)",
                             f"await enqueue_{name}(pool, tour_id=t)",
                             f"await c.execute('''INSERT INTO shared.job (kind, payload)\n  VALUES ('{name}', $1)''', p)",
                             f"from services.jobs import {name}_job as j\nawait queue.enqueue(pool, j.KIND, p)"):
                    self.file("job.py", f"import os\nAPPLY = os.environ.get('APPLY')\n{code}\n")
                    with self.subTest(name=name, code=code):
                        self.assertEqual([m[0] for m in self.marks(f"{ECSX} job.py APPLY=1")], [kind])
                        self.assertEqual(self.marks(f"{ECSX} job.py"), [])
        for kind, modules in pat.JOB_MODULES.items():
            self.file("job.py", f"from services.jobs import (\n    {modules[0]},\n)\nawait queue.enqueue(pool, x.KIND, p)\n")
            self.assertEqual([m[0] for m in self.marks(f"{ECSX} job.py")], [kind])
        self.file("job.py", "ACTIVE = ('s1_rewrite', 'a3_atomize')\nawait enqueue(pool, 'noop_sleep', p)\n"
                            "await c.fetch('SELECT count(*) FROM shared.job WHERE kind = $1', 's1_rewrite')\n" + "x = 1\n" * 40)
        self.assertEqual(self.marks(f"{ECSX} job.py"), [])

    def test_routes_called_inside_the_container(self):
        self.file("in.py", "import httpx, os\nif os.environ.get('APPLY') == '1':\n"
                           "    httpx.post('http://localhost:8000/admin/run-tour-async', json={})\n")
        self.assertEqual(self.marks(f"{ECSX} in.py APPLY=1"), [("rewrite", "ecsx in.py APPLY=1")])
        self.assertEqual(self.marks(f"{ECSX} in.py"), [])
        self.assertEqual(self.marks(f"ECSX_SERVICE=aa-booking-dev-api {ECSX} in.py APPLY=1"), [])

    def test_mode_switches(self):
        self.file("job.py", "import os\nMODE = os.environ.get('MODE', 'preview')\nawait enqueue_place_extract(pool)\n")
        for arg in ("MODE=run", "MODE=enqueue CONFIRM=yes", "MODE=send", "STEP=write", "FILL_MODE=apply", "ACTION=submit",
                    "CONFIRM=yes", "MODE=fanout", "enqueue", "send", "submit"):
            with self.subTest(arg=arg):
                self.assertEqual(len(self.marks(f"{ECSX} job.py {arg}")), 1)
        for arg in ("", "MODE=preview", "MODE=dry_run", "MODE=pick", "MODE=status CONFIRM=yes", "MODE=close", "LIMIT=3"):
            with self.subTest(arg=arg):
                self.assertEqual(self.marks(f"{ECSX} job.py {arg}"), [])

    def test_name_words(self):
        for word, kind in pat.NAME_WORDS.items():
            with self.subTest(word=word):
                self.assertEqual(self.marks(f"{ECSX} gone/fix_{word}_rows.py APPLY=1")[0][0], kind)
                self.assertEqual(self.marks(f"{ECSX} gone/fix_{word}_rows.py LIMIT=3"), [])


class Marks(Case):
    def setUp(self):
        super().setUp()
        self.file("wave.cjs", HELPER)
        self.file("copy_repair.py", REPAIR)

    def test_changes(self):
        self.file("all.sh", f'S=copy_repair.py\nfor b in 0 1; do {ECSX} "$S" APPLY=1 PIN=$b; done\n')
        self.file("pass.sh", f'#!/bin/bash\n{ECSX} copy_repair.py "$@"\n')
        self.file("drive.py", "import subprocess\nsubprocess.run(['node', 'wave.cjs', 'regen', '--run'])\n")
        self.file("credit.py", "import os\nif os.environ.get('CREDIT_APPLY') == '1':\n  q('UPDATE shared.place_photo SET x=1')\n")
        for cmd, label in (
                ("node wave.cjs regen --run > log 2>&1; tail -2 log", "node wave.cjs --run"),
                (f"cd {self.root} && timeout 60 node .tmp-session/S999/wave.cjs regen --run", "node wave.cjs --run"),
                (f"ECSX_SERVICE=aa-cis-dev-api {ECSX} copy_repair.py APPLY=1 PIN=3:ab | tee x", "ecsx copy_repair.py APPLY=1"),
                (f"S=copy_repair.py; for b in 0 1; do {ECSX} $S APPLY=1 PIN=$b; done", "ecsx copy_repair.py APPLY=1"),
                (f'S=copy_repair.py; {ECSX} "$S" APPLY=1', "ecsx copy_repair.py APPLY=1"),
                (f"{ECSX} credit.py CREDIT_APPLY=1", "ecsx credit.py CREDIT_APPLY=1"),
                ("bash all.sh", "ecsx copy_repair.py APPLY=1"),
                ("bash pass.sh APPLY=1", "ecsx copy_repair.py APPLY=1"),
                ("bash -c 'node wave.cjs regen --run'", "node wave.cjs --run"),
                ("python3 drive.py", "node wave.cjs --run"),
                ("node -e \"require('./lib.cjs').call(p, 'POST', '/run-tour-async', {})\"", "node POST /run-tour-async"),
                (f"python3 - <<'E'\nimport requests\nrequests.post('{API}/run-batch', json={{}})\nE",
                 "python3 POST /run-tour-async"),
                (f"cat > new.cjs <<'E'\n{HELPER}\nE\nnode new.cjs regen --run", "node new.cjs --run"),
                ("gh workflow run db-migrate.yml --ref main -f environment=dev -f mode=run-script "
                 "-f script=db/scripts/fix_tour_names.py -f args='--apply'", "db-migrate run-script fix_tour_names.py --apply")):
            with self.subTest(cmd=cmd):
                self.assertEqual({m[1] for m in self.marks(cmd)}, {label})

    def test_the_directory_after_a_relative_cd(self):
        cmd = "cd S999 && node wave.cjs regen --run"
        for cwd in (self.dir.parent, self.dir):  # before the command, and where the shell stands after it
            self.assertEqual(len(self.marks(cmd, cwd)), 1, cwd)
        self.assertEqual(len(self.marks('cd "$D" && node wave.cjs regen --run')), 1)

    def test_dry_runs_reads_and_other_work(self):
        self.file("due.py", "import os\nif os.environ.get('APPLY') == '1':\n  q('UPDATE silver_aa_internal.review_queue SET d=1')\n")
        self.file("drill.py", "import os\nos.environ.get('DRILL_APPLY')\n")
        self.file("count.py", "q('SELECT count(*) FROM gold_aa_internal.published_tours')\n")
        self.file("test_routes.py", "import httpx\nhttpx.post('/run-tour-async')\n")
        self.file("local.py", "import httpx\nhttpx.post('http://localhost:8000/admin/run-tour-async')\n")
        self.file("content.cjs", "await call(page, 'POST', `/aa-content/${id}/retire`, {});\nawait call(page, 'POST', "
                                 "`/plans/${k}/retire`, {});\n")
        for cmd in (
                "node wave.cjs regen", "node wave.cjs report 12", "node wave.cjs close 12", "cat wave.cjs; grep -n run wave.cjs",
                f"{ECSX} copy_repair.py LIMIT=10", f"{ECSX} copy_repair.py GENERATE=1 MAX_USD=1",
                f"{ECSX} copy_repair.py DRY_RUN=1", f"{ECSX} due.py APPLY=1 PIN=x", f"{ECSX} drill.py DRILL_APPLY=1",
                f"{ECSX} count.py", f"{ECSX} --resume 2026", f"{ECSX} gone/replace_probe.py APPLY=1",
                f"ECSX_SERVICE=aa-booking-dev-api {ECSX} gone/fixture_tour.py APPLY=1",
                "python3 tools/github/wt_clean.py --apply", "node tools/uat/b2b-e2e.cjs --run", "python3 -m pytest tests/test_tours.py",
                "python3 test_routes.py", "python3 local.py", "node content.cjs", f"curl -s {API}/waves/3/report",
                "curl -X POST http://localhost:8000/admin/run-tour-async -d '{}'",
                "git commit -m \"feat: call POST /run-tour-async with --run\"", "grep -rn 'run-tour-async' apps",
                f"python3 - <<'E'\nopen('x.cjs','w').write('''{HELPER}''')\nE",
                "cat > note.md <<'E'\nnode wave.cjs regen --run\nE",
                "gh workflow run db-migrate.yml -f mode=check -f migration=9_fix_tour.sql",
                "gh workflow run db-migrate.yml -f mode=run-script -f script=db/scripts/fix_tour_names.py"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.marks(cmd), [])

    def test_record_writes_names_only_and_merges_repeats(self):
        tour = "0f7c1b3a-1111-4222-8333-944455556666"
        cmd = f"{ECSX} copy_repair.py APPLY=1 TOUR_IDS={tour} KEY=s3cr3tvalue"
        line = g.record(cmd, self.dir)
        g.record(cmd, self.dir)
        self.assertIn("AA-9001", line)
        self.assertIn("atoms", line)
        self.assertNotIn("\n", line)
        text = (self.state / "pending.json").read_text(encoding="utf-8")
        self.assertNotIn(tour[:8], text)
        self.assertNotIn("s3cr3t", text)
        rows = json.loads(text)["changes"]
        self.assertEqual([(r["count"], r["issues"], r["kind"]) for r in rows], [(2, ["AA-9001"], "text")])

    def issues(self, cmd: str) -> list[str]:
        return g.issues_of(cmd, g.runs(cmd, self.dir))

    def test_issues_come_from_the_paths_and_the_first_number_of_the_head(self):
        self.file("fix.py", '"""AA-9001 repair. Same pattern as AA-9002 and AA-9003."""\nimport httpx\n'
                            f"httpx.post('{API}/run-batch')\n")
        (self.dir / "aa9004").mkdir()
        self.file("aa9004/go.cjs", "require('/ws/S1/aa9005/lib.cjs');\nawait call(page, 'POST', '/run-tour-async', {});\n")
        for cmd, want in (("AWS_PROFILE=aa365-sso python3 fix.py", ["AA-9001"]),
                          ("AA_AWS_PROFILE=aa365-admin python3 fix.py --profile aa365-sso", ["AA-9001"]),
                          ("node aa9004/go.cjs", ["AA-9004"]), ("cd aa9004 && node go.cjs > run.log", ["AA-9004"]),
                          ("python3 fix.py # like AA-9006", ["AA-9001"])):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.issues(cmd), want)
        g.record("AWS_PROFILE=aa365-sso python3 fix.py", self.dir)
        for other in ("AA-9002", "AA-365"):
            self.assertEqual(self.refusal(LinearDone.TOOL, id=other, state="Done"), "")
        self.assertTrue(self.refusal(LinearDone.TOOL, id="AA-9001", state="Done"))

    def test_record_ignores_a_read(self):
        self.assertIsNone(g.record("git status", self.dir))
        self.assertIsNone(g.record(f"{ECSX} copy_repair.py", self.dir))
        self.assertFalse(self.state.exists())


class WaveClose(Case):
    def setUp(self):
        super().setUp()
        self.file("wave.cjs", HELPER)

    def test_blocked_while_owed(self):
        self.pend()
        self.file("end.sh", "node wave.cjs close $1\n")
        self.file("driver.py", "import httpx\nhttpx.post(f'{B}/admin/waves/{wid}/close')\n")
        self.file("sql.py", SQL_CLOSE)
        for cmd in ("node wave.cjs close 12", "node wave.cjs close \"$W\"", "bash end.sh 12", "python3 driver.py",
                    f"curl -s -X POST {API}/waves/12/close", f'curl -X POST "{API}/waves/$W/close" -H "a: b"',
                    f"curl -X POST \\\n  '{API}/waves/12/close'",
                    "node -e \"require('./lib.cjs').call(p, 'POST', '/waves/' + id + '/close')\"",
                    'node wave.cjs "$MODE" 12', "node wave.cjs $MODE 12", "MODE=close node wave.cjs", 'MODE="$M" node wave.cjs',
                    "export MODE=close; node wave.cjs", "node wave.cjs --mode=close 12", "node wave.cjs --mode close 12",
                    f"U={API}/waves/12/close; curl -X POST \"$U\"", f"{ECSX} sql.py MODE=close"):
            with self.subTest(cmd=cmd):
                self.assertIn("closing a rerun wave", self.refusal("Bash", command=cmd))

    def test_every_layout_of_the_close_call(self):
        self.pend()
        for name, code in layouts("POST", "/waves/12/close").items():
            self.file(name, code)
            with self.subTest(code=code):
                self.assertTrue(self.refusal("Bash", command=f"{'node' if 'js' in name else 'python3'} {name}"))

    def test_other_wave_work_passes(self):
        self.pend()
        self.file("sql.py", SQL_CLOSE)
        for cmd in ("node wave.cjs report 12", "node wave.cjs regen", "node wave.cjs regen --run", "cat wave.cjs",
                    "node wave.cjs report $W", 'node wave.cjs report "$W"', "node wave.cjs detail $W > $LOG", "node wave.cjs",
                    "for w in 1 2; do node wave.cjs report $w; done", 'node wave.cjs regen "$T"', 'node wave.cjs --wave "$W" report',
                    'MODE=report node wave.cjs "$W"', f"{ECSX} sql.py MODE=enqueue", f"{ECSX} sql.py MODE=status W=$W",
                    f"curl -s {API}/waves/12/report", f"curl -X POST {API}/waves/12/pause",
                    "grep -n '/waves/12/close' wave.cjs", "git commit -m 'docs: POST /waves/{id}/close'",
                    "gh pr list", "python3 tools/tour-sync/check.py plan"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.refusal("Bash", command=cmd), "")

    def test_passes_after_a_newer_check_and_not_after_an_older_or_failed_one(self):
        self.pend()
        row = ts.changes(self.state)
        row[0]["changed_at"] = ts.iso(ts.now() - timedelta(minutes=30))
        ts.write(self.state / "pending.json", {"changes": row})
        self.passed(-60)
        self.assertTrue(self.refusal("Bash", command="node wave.cjs close 1"))
        self.passed(-10)
        self.assertEqual(self.refusal("Bash", command="node wave.cjs close 1"), "")
        ts.write(self.state / "last-check.json", {"result": "FAIL", "oldest_output_at": ts.iso(ts.now())})
        self.assertTrue(self.refusal("Bash", command="node wave.cjs close 1"))

    def test_change_and_close_in_one_command(self):
        self.assertIn("in one call", self.refusal("Bash", command="node wave.cjs regen --run && node wave.cjs close 1"))
        self.assertEqual(self.refusal("Bash", command="node wave.cjs close 1"), "")


class LinearDone(Case):
    TOOL = "mcp__claude_ai_Linear__save_issue"

    def test_done_of_a_named_issue(self):
        self.pend("AA-9001")
        self.assertIn("AA-9001 to Done", self.refusal(self.TOOL, id="AA-9001", state="Done"))
        self.assertTrue(self.refusal(self.TOOL, id="aa-9001", state="completed"))
        self.assertIn("internal id", self.refusal(self.TOOL, id="AA-9001", state="0f7c1b3a-1111-4222-8333-944455556666"))
        self.assertIn("internal id", self.refusal(self.TOOL, id="0f7c1b3a-1111-4222-8333-944455556666", state="Done"))

    def test_everything_else_passes(self):
        self.pend("AA-9001")
        for ti in ({"id": "AA-9002", "state": "Done"}, {"id": "AA-900", "state": "Done"},
                   {"id": "AA-9001", "state": "In Review"}, {"id": "AA-9001", "description": "Done"},
                   {"title": "New", "team": "T", "state": "Done"},
                   {"id": "AA-9002", "state": "0f7c1b3a-1111-4222-8333-944455556666"}):
            with self.subTest(ti=ti):
                self.assertEqual(self.refusal(self.TOOL, **ti), "")
        self.assertEqual(self.refusal("mcp__claude_ai_Linear__save_comment", id="AA-9001", state="Done"), "")

    def test_many_issues_and_changes_are_all_held(self):
        self.pend("AA-9001")
        for n in range(30):
            ts.add_change(self.state, "rewrite", f"node r{n}.cjs --run", ["AA-9100"])
        for n in range(8):
            self.pend(f"AA-{8000 + n}")
        self.assertEqual(len(ts.owed(self.state)), 31)
        for issue in ("AA-9001", "AA-8000", "AA-8007", "AA-9100"):
            self.assertTrue(self.refusal(self.TOOL, id=issue, state="Done"), issue)

    def test_only_changes_a_check_has_passed_leave_the_file(self):
        self.pend("AA-9001")
        rows = ts.changes(self.state)
        rows[0]["changed_at"] = ts.iso(ts.now() - timedelta(hours=2))
        ts.write(self.state / "pending.json", {"changes": rows})
        ts.add_change(self.state, "photos", "node p.cjs", [])
        self.assertEqual(len(ts.changes(self.state)), 2)
        self.passed(-60)
        ts.add_change(self.state, "photos", "node q.cjs", [])
        self.assertEqual([c["command"] for c in ts.changes(self.state)], ["node p.cjs", "node q.cjs"])

    def test_a_change_without_an_issue_holds_no_issue(self):
        self.pend()
        self.assertEqual(self.refusal(self.TOOL, id="AA-9001", state="Done"), "")


class StateFiles(Case):
    def test_hand_edits_are_refused(self):
        d = ".tmp-session/tour-sync"
        self.file("fake.py", f"import json\njson.dump({{}}, open('{d}/last-check.json', 'w'))\n")
        self.file("fake.sh", f"echo '{{}}' > {self.root}/{d}/last-check.json\n")
        for name in ("last-check.json", "pending.json", "plan.json", "waiver.json"):
            for tool in ("Write", "Edit", "MultiEdit"):
                self.assertTrue(self.refusal(tool, file_path=str(self.state / name)), (tool, name))
        for cmd in (f"echo '{{}}' > {d}/last-check.json", f"echo x >> {d}/pending.json", f"rm -rf {d}",
                    f"cp /tmp/x.json {d}/last-check.json", f"mv {d}/pending.json /tmp/x", f"sed -i s/FAIL/PASS/ {d}/last-check.json",
                    f"cat x | tee {d}/waiver.json", f"cd {self.root}/{d} && rm pending.json", f"cd {self.root}/{d} && echo 1 >plan.json",
                    f"touch {d}/waiver.json", f"find {d} -name '*.json' -delete", "python3 fake.py", "bash fake.sh",
                    f"python3 -c \"import json; json.dump({{}}, open('{d}/last-check.json','w'))\"",
                    f"python3 - <<'E'\nfrom pathlib import Path\nPath('{d}/pending.json').write_text('x')\nE",
                    f"node -e \"require('fs').writeFileSync('{d}/last-check.json', '1')\""):
            with self.subTest(cmd=cmd):
                self.assertIn("written only by the hook", self.refusal("Bash", command=cmd))

    def test_a_shell_that_stands_in_the_folder(self):
        ts.write(self.state / "pending.json", {"changes": []})

        def refused(cmd: str) -> bool:
            data = {**self.event("Bash", {"command": cmd}), "cwd": str(self.state)}
            return bool(g.before(data)[0])

        for cmd in ("gh pr list", "aws sts get-caller-identity --profile aa365-sso", "npm test", "sleep 5", "make x", "true",
                    "aws s3 ls s3://bucket/key", "curl -s https://x.example/a/b", 'gh pr view "$N"', "cat pending.json", "cd .. && ls",
                    "gh api repos/o/r/pulls"):
            with self.subTest(cmd=cmd):
                self.assertFalse(refused(cmd))
        for cmd in ("rm pending.json", "rm *", "rm ./pending.json", "rm -rf .", "cp /tmp/last-check.json .", "touch waiver.json",
                    "echo 1 > plan.json", 'for f in *.json; do rm "$f"; done', "for f in *.json; do rm $f; done",
                    "perl -pi -e s/FAIL/PASS/ last-check.json"):
            with self.subTest(cmd=cmd):
                self.assertTrue(refused(cmd))

    def test_reading_and_the_tool_pass(self):
        d = ".tmp-session/tour-sync"
        for cmd in (f"cat {d}/last-check.json | jq .result", f"ls -la {d}", f"jq . {d}/pending.json 2>/dev/null > out.txt",
                    f"python3 -m json.tool {d}/pending.json", "python3 tools/tour-sync/check.py record",
                    f"python3 -c \"import json; print(json.load(open('{d}/last-check.json')))\"",
                    f"git commit -m 'docs: never edit {d}/last-check.json'", "git add tools/tour-sync",
                    f"cat > note.md <<'E'\nstate: {d}/last-check.json\nE", "rm -rf tools/tour-sync/__pycache__"):
            with self.subTest(cmd=cmd):
                self.assertEqual(self.refusal("Bash", command=cmd), "")
        self.assertEqual(self.refusal("Write", file_path=str(self.root / "tools" / "tour-sync" / "check.py")), "")


class StopReminder(Case):
    def stop(self, **extra) -> tuple:
        return g.stop_text({"session_id": "s1", "hook_event_name": "Stop", **extra})

    def test_once_per_change_in_two_lines(self):
        self.pend("AA-9001")
        text = self.stop()[0]
        self.assertEqual(len(text.splitlines()), 2)
        self.assertIn("check.py plan", text)
        self.assertIsNone(self.stop()[0])
        self.assertTrue(self.stop(session_id="s2")[0])
        ts.add_change(self.state, "photos", "node photos.cjs", [])
        self.assertIn("photos.cjs", self.stop()[0])

    def test_never_loops_and_never_holds_a_subagent(self):
        self.pend()
        self.assertEqual(self.stop(stop_hook_active=True), (None, None))
        self.assertEqual(self.stop(hook_event_name="SubagentStop"), (None, None))

    def test_waiting_for_jobs_until_a_date(self):
        entry = self.pend()
        for hours, speaks in ((2, False), (-1, True)):
            entry["waiting"] = {"until": ts.iso(ts.now() + timedelta(hours=hours)), "why": "s1 jobs"}
            ts.write(self.state / "pending.json", {"changes": [entry]})
            self.assertEqual(bool(self.stop()[0]), speaks)
        self.assertNotIn("waiting", ts.add_change(self.state, "rewrite", "node regen.cjs --run", []))

    def test_silent_when_nothing_is_owed(self):
        self.assertEqual(self.stop(), (None, None))


class Waiver(Case):
    def test_covers_earlier_changes_and_prints_its_reason(self):
        self.pend("AA-9001")
        self.file("wave.cjs", HELPER)
        ts.write(self.state / "waiver.json", {"reason": "Dev database is being restored"})
        os.utime(self.state / "waiver.json", (ts.now().timestamp() + 2,) * 2)
        refusal, note = g.before(self.event("Bash", {"command": "node wave.cjs close 1"}))
        self.assertIsNone(refusal)
        self.assertIn("Dev database is being restored", note)
        self.assertIn("being restored", g.stop_text({"session_id": "s1"})[1])
        os.utime(self.state / "waiver.json", (0, 0))
        self.assertTrue(self.refusal("Bash", command="node wave.cjs close 1"))

    def test_until_and_bad_files(self):
        rows = [self.pend()]
        for data, covers in (({"reason": "r", "until": ts.iso(ts.now() + timedelta(days=1))}, True),
                             ({"reason": "r", "until": "2020-01-01"}, False), ({"reason": "r", "until": "soon"}, False),
                             ({"reason": " "}, False), ({}, False)):
            ts.write(self.state / "waiver.json", data)
            self.assertEqual(bool(ts.waiver(self.state, rows)), covers, data)
        (self.state / "waiver.json").write_text("{broken", encoding="utf-8")
        self.assertIsNone(ts.waiver(self.state, rows))


class BrokenStateAndPaths(Case):
    def test_broken_pending_is_one_owed_change_and_a_pass_clears_it(self):
        self.state.mkdir(parents=True)
        path = self.state / "pending.json"
        for text in ("{broken", "[]", '{"changes": [1]}', '{"changes": [{"changed_at": "x"}]}'):
            path.write_text(text, encoding="utf-8")
            os.utime(path, (ts.now().timestamp() - 600,) * 2)
            self.assertEqual([c["id"] for c in ts.owed(self.state)], ["unreadable"], text)
        self.assertTrue(g.stop_text({"session_id": "s1"})[0])
        self.assertEqual(self.refusal(LinearDone.TOOL, id="AA-1", state="Done"), "")
        self.assertEqual(len(ts.add_change(self.state, "k", "c", []) and ts.changes(self.state)), 2)
        path.write_text("{broken", encoding="utf-8")
        os.utime(path, (ts.now().timestamp() - 600,) * 2)
        self.passed(-1)
        self.assertEqual(ts.owed(self.state), [])

    def test_broken_or_future_last_check_is_no_check(self):
        self.pend()
        for text in ("{broken", "[]", '{"result": "PASS"}', '{"result": "PASS", "oldest_output_at": "2999-01-01"}'):
            (self.state / "last-check.json").write_text(text, encoding="utf-8")
            self.assertEqual(len(ts.owed(self.state)), 1, text)

    def test_a_worktree_uses_the_main_checkout(self):
        wt = self.root / ".tmp-session" / "wt" / "lane-root"
        wt.mkdir(parents=True)
        (wt / ".git").write_text(f"gitdir: {self.root}/.git/worktrees/lane-root\n", encoding="utf-8")
        self.assertEqual(ts.state_dir(wt), self.state)
        self.assertEqual(ts.state_dir(self.root), self.state)
        with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(wt)}):
            self.file("wave.cjs", HELPER)
            g.record("node .tmp-session/S999/wave.cjs regen --run", self.root)
            self.assertTrue(self.refusal("Write", file_path=str(self.state / "pending.json")))
        self.assertEqual(len(ts.changes(self.state)), 1)


class Wrapper(Case):
    """The real wrapper, as Claude Code runs it."""

    def hook(self, data: object, **env) -> subprocess.CompletedProcess:
        return subprocess.run([str(HERE / "tour-change-guard.sh")], input=data if isinstance(data, str) else json.dumps(data),
                              capture_output=True, text=True, timeout=30, env={**os.environ, **self.env, **env})

    def test_mark_then_block_then_allow(self):
        self.file("wave.cjs", HELPER)
        run = {"command": "node wave.cjs regen --run"}
        for event in ("PostToolUse", "PostToolUseFailure"):
            r = self.hook(self.event("Bash", run, event))
            out = json.loads(r.stdout)["hookSpecificOutput"]
            self.assertEqual((r.returncode, out["hookEventName"]), (0, event))
        close = self.event("Bash", {"command": "node wave.cjs close 1"})
        r = self.hook(close)
        self.assertEqual(r.returncode, 2)
        self.assertIn("check.py plan", r.stderr)
        self.assertEqual(self.hook(self.event("Bash", run)).returncode, 0)

    def test_bad_input_and_a_broken_python_let_the_call_through(self):
        self.pend()
        for data in ("", "not json", "[]", {"tool_name": "Bash", "tool_input": "ls"}, {"tool_name": "Bash"},
                     self.event("Bash", {"command": 5}), self.event("Bash", {"command": "for ( ((", "x": 1})):
            self.assertEqual(self.hook(data).returncode, 0, data)
        self.assertEqual(self.hook(self.event("Bash", {"command": "ls"}), HOOK_PYTHON="/bin/false").returncode, 0)

    def test_stop_dispatcher_says_it_in_every_mode(self):
        self.pend()
        for n, mode in enumerate(("off", "log", "warn")):
            r = subprocess.run([str(HERE / "stop-dispatch.sh")], input=json.dumps({"session_id": f"d{n}", "hook_event_name": "Stop"}),
                               capture_output=True, text=True, timeout=30, env={**os.environ, **self.env, "AA_SYNC_HOOKS": mode})
            self.assertEqual(r.returncode, 2, mode)
            self.assertIn("still owed", r.stderr)


if __name__ == "__main__":
    unittest.main()
