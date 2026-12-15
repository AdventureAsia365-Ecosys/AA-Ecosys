"""Unit tests for tools/db/q.sh, q_build.py and q_runner.py (AA-1425 G): the read-only parser check, the subagent
refusal, the generated script (SQL as a literal, caps), the PII guard run on it, and the row / cell caps of the
container side.

Run: python3 -m unittest discover -s tools/db -p 'test_*.py'   (offline, stdlib; no AWS, no database)
The optional LocalPostgresTest runs the container side against a throwaway local Postgres when asyncpg and initdb are
there (for example with apps/AA-CIS-App/.venv/bin/python); it is skipped otherwise (CI).
Table and column names below are invented; the personal-data reference is a temporary file.
"""
from __future__ import annotations

import ast
import asyncio
import contextlib
import io
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import q_build  # noqa: E402
import q_runner  # noqa: E402

Q_SH = HERE / "q.sh"
# An invented schema reference in the format of docs/architecture/db-schema-reference.md: one tenant table with one
# personal-data column.
REFERENCE = """# DB schema reference

### `crm.guest_card`

```
id uuid
tenant_id uuid
nickname text · pii:contact
visits integer
```
"""


def problem(sql: str) -> str | None:
    return q_build.read_only_problem(sql)


class ReadOnlyCheckTest(unittest.TestCase):
    def test_allows_one_read_statement(self):
        for sql in ("SELECT status, count(*) AS n FROM shared.job GROUP BY status",
                    "select 1;", "  WITH x AS (SELECT 1 AS a) SELECT a FROM x", "VALUES (1), (2)",
                    "TABLE catalog.tag_family", "(SELECT 1) UNION ALL (SELECT 2)",
                    "SELECT updated_at, update_count FROM catalog.tag_family",  # words that only start with a keyword
                    "SELECT 1 -- delete everything\n", "SELECT 1 /* ; DROP TABLE x */",
                    "SELECT 'update; delete' AS note", 'SELECT "comment" FROM catalog.tag_family'):
            with self.subTest(sql=sql):
                self.assertIsNone(problem(sql))

    def test_refuses_writes_and_ddl(self):
        for sql, word in (("INSERT INTO t VALUES (1)", "INSERT"), ("UPDATE t SET a = 1", "UPDATE"),
                          ("DELETE FROM t", "DELETE"), ("TRUNCATE t", "TRUNCATE"), ("CREATE TABLE t (a int)", "CREATE"),
                          ("DROP TABLE t", "DROP"), ("ALTER TABLE t ADD c int", "ALTER"), ("GRANT ALL ON t TO r", "GRANT"),
                          ("MERGE INTO t USING s ON true WHEN MATCHED THEN DELETE", "MERGE"),
                          ("COPY t TO STDOUT", "COPY"), ("DO $$ BEGIN END $$", "DO"), ("SET ROLE r", "SET"),
                          ("WITH d AS (DELETE FROM t RETURNING 1) SELECT count(*) FROM d", "DELETE"),
                          ("SELECT * INTO new_t FROM t", "INTO"), ("EXPLAIN ANALYZE DELETE FROM t", "EXPLAIN")):
            with self.subTest(sql=sql):
                why = problem(sql)
                self.assertIsNotNone(why)
                self.assertIn(word, why.upper())

    def test_refuses_two_statements_locks_side_effects_and_params(self):
        self.assertIn("2 statements", problem("SELECT 1; SELECT 2"))
        self.assertIn("2 statements", problem("SELECT 1; DELETE FROM t"))
        self.assertIn("row lock", problem("SELECT a FROM t FOR UPDATE"))
        self.assertIn("row lock", problem("SELECT a FROM t FOR NO KEY UPDATE"))
        self.assertIn("row lock", problem("SELECT a FROM t FOR SHARE"))
        for fn in ("pg_terminate_backend(42)", "set_config('a', 'b', false)", "nextval('s')", "pg_sleep(5)",
                   "pg_advisory_lock(1)", "lo_import('/etc/passwd')", "dblink('x', 'y')"):
            with self.subTest(fn=fn):
                self.assertIn("side effects", problem(f"SELECT {fn}"))
        self.assertIn("$n parameter", problem("SELECT a FROM t WHERE id = $1"))
        self.assertEqual(problem(""), "no statement")

    def test_container_side_blanking_matches(self):
        """q_runner.blank_quotes (no hook file in the container) reads the same statements the same way."""
        for sql in ("SELECT 'a--b' AS x, 1", "SELECT E'it\\'s' AS x", "SELECT $t$ ; delete $t$ AS x",
                    "SELECT 1 /* nested /* ; drop */ */", 'SELECT "update" FROM t'):
            with self.subTest(sql=sql):
                self.assertIsNone(q_runner.select_only_problem(q_runner.blank_quotes(sql)))
        self.assertIsNotNone(q_runner.select_only_problem(q_runner.blank_quotes("SELECT 1; DELETE FROM t")))


class RenderTest(unittest.TestCase):
    def test_rows_and_cells_are_capped(self):
        rows = [(i, "x" * 300, None) for i in range(60)]
        out = q_runner.render(["id", "body", "gone"], rows, max_rows=50, max_cell=200)
        self.assertEqual(out[0], "Q_COLUMNS id | body | gone")
        self.assertEqual(len(out), 1 + 50 + 1)
        self.assertEqual(out[-1], "Q_ROWS shown=50 more=yes")
        body = out[1].split(" | ")[1]
        self.assertEqual(len(body), 200)
        self.assertTrue(body.endswith("…"))
        self.assertTrue(out[1].endswith("| NULL"))

    def test_small_result_and_line_breaks(self):
        out = q_runner.render(["a"], [("one\ntwo\tthree",)], max_rows=50, max_cell=200)
        self.assertEqual(out[1], "one\\ntwo three")
        self.assertEqual(out[-1], "Q_ROWS shown=1 more=no")


class BuildScriptTest(unittest.TestCase):
    def test_settings_are_literals(self):
        text = q_build.build_script("SELECT 'it''s' AS a\nFROM t", 7, 40, False, 9)
        tree = ast.parse(text)
        values = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body
                  if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
                  and n.targets[0].id in q_build.SETTINGS}
        self.assertEqual(values, {"SQL": "SELECT 'it''s' AS a\nFROM t", "MAX_ROWS": 7, "MAX_CELL": 40,
                                  "COUNT_ONLY": False, "TIMEOUT_MS": 9000})
        self.assertNotIn("SELECT 1 AS ok", text)  # the template's own SQL line is gone

    def test_template_without_a_setting_is_refused(self):
        with self.assertRaises(q_build.Refused):
            q_build.build_script("SELECT 1", 1, 10, False, 1, template="SQL = 1\n")

    def test_count_only_wraps_the_query(self):
        self.assertEqual(q_build.query_text("SELECT a FROM t;\n", True), "SELECT count(*) AS n FROM (\nSELECT a FROM t\n) AS q")
        self.assertEqual(q_build.query_text("SELECT a FROM t -- note", True),
                         "SELECT count(*) AS n FROM (\nSELECT a FROM t -- note\n) AS q")
        self.assertEqual(q_build.query_text("SELECT a FROM t;", False), "SELECT a FROM t")


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="test-q-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        (self.tmp / "docs" / "architecture").mkdir(parents=True)
        (self.tmp / "docs" / "architecture" / "db-schema-reference.md").write_text(REFERENCE, encoding="utf-8")
        patcher = mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.tmp)})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.out = self.tmp / "q"

    def test_writes_a_checked_script_and_prints_the_next_command(self):
        path, command = q_build.build("crm", "SELECT count(*) AS n FROM crm.guest_card", out_dir=self.out, subagent=None)
        self.assertTrue(path.is_file())
        self.assertEqual(path.parent, self.out.resolve())
        self.assertTrue(path.name.startswith("crm-") and path.suffix == ".py")
        self.assertEqual(command, f"ECSX_SERVICE=aa-crm-dev-api {q_build.ECSX} {path}")
        again, _ = q_build.build("aa-crm-dev-api", "SELECT count(*) AS n FROM crm.guest_card", out_dir=self.out,
                                 subagent=None)
        self.assertEqual(again, path)  # same query, same file

    def test_the_printed_command_passes_the_pii_hook_in_the_next_call(self):
        """The hook reads the script named on the ecsx.sh line: the printed command passes, and the same run in the call
        that also writes the script is refused (why q.sh prints the command instead of running it)."""
        import pilot_pii_guard as hook
        protected = hook.load_protected(REFERENCE)
        path, command = q_build.build("crm", "SELECT count(*) AS n FROM crm.guest_card", out_dir=self.out,
                                      subagent=None)
        call = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(self.tmp)}
        self.assertIsNone(hook.check(call, protected))
        both = dict(call, tool_input={"command": f"python3 tools/db/q_build.py crm -c 'SELECT 1' && {command}"})
        self.assertIn("write the script in one Bash call", hook.check(both, protected) or "")
        bad = self.out / "crm-handwritten.py"
        bad.write_text(path.read_text(encoding="utf-8").replace(
            "SELECT count(*) AS n FROM crm.guest_card", "SELECT g.nickname FROM crm.guest_card g"), encoding="utf-8")
        refused = hook.check(dict(call, tool_input={"command": command.replace(str(path), str(bad))}), protected)
        self.assertIn("crm.guest_card.nickname", refused or "")

    def test_personal_data_read_is_refused_and_the_file_removed(self):
        with self.assertRaises(q_build.Refused) as cm:
            q_build.build("crm", "SELECT g.nickname FROM crm.guest_card g", out_dir=self.out, subagent=None)
        self.assertIn("crm.guest_card.nickname", str(cm.exception))
        self.assertEqual(list(self.out.glob("*.py")), [])

    def test_subagent_is_refused_before_anything_is_written(self):
        with self.assertRaises(q_build.Refused) as cm:
            q_build.build("cis", "SELECT 1", out_dir=self.out, subagent="AA_SUBAGENT is set")
        self.assertIn("orchestrator only", str(cm.exception))
        self.assertFalse(self.out.exists())

    def test_write_is_refused_before_anything_is_written(self):
        with self.assertRaises(q_build.Refused) as cm:
            q_build.build("cis", "UPDATE shared.job SET status = 'x'", out_dir=self.out, subagent=None)
        self.assertIn("not a read-only query", str(cm.exception))
        self.assertFalse(self.out.exists())

    def test_caps_and_service_are_checked(self):
        for kwargs in ({"max_rows": 0}, {"max_rows": q_build.ROWS_CEILING + 1}, {"max_cell": 5}, {"timeout_s": 0}):
            with self.subTest(**kwargs), self.assertRaises(q_build.Refused):
                q_build.build("cis", "SELECT 1", out_dir=self.out, subagent=None, **kwargs)
        with self.assertRaises(q_build.Refused) as cm:
            q_build.build("aa-cis-dev-worker", "SELECT 1", out_dir=self.out, subagent=None)
        self.assertIn("unknown service", str(cm.exception))

    def test_main_prints_three_lines(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = q_build.main(["booking", "-c", "SELECT 1 AS ok", "--max-rows", "5"], out_dir=self.out, subagent=None)
        self.assertEqual(rc, 0)
        lines = buf.getvalue().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertIn("<= 5 rows", lines[0])
        self.assertTrue(lines[2].startswith("ECSX_SERVICE=aa-booking-dev-api "))

    def test_main_needs_exactly_one_sql_source(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(q_build.main(["cis"], out_dir=self.out, subagent=None), 2)
        self.assertIn("exactly one", err.getvalue())


class QShTest(unittest.TestCase):
    """q.sh end to end (a subprocess, the real refusals; nothing is written in either case)."""

    def run_q(self, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
        base = {k: v for k, v in os.environ.items() if k != "AWS_PROFILE"}
        base.update({"AWS_CONFIG_FILE": os.devnull, "AWS_SHARED_CREDENTIALS_FILE": os.devnull}, **(env or {}))
        return subprocess.run(["bash", str(Q_SH), *args], capture_output=True, text=True, timeout=60, env=base,
                              stdin=subprocess.DEVNULL)

    def test_refuses_a_write_statement(self):
        p = self.run_q("cis", "-c", "DELETE FROM shared.job")
        self.assertEqual(p.returncode, 2)
        self.assertIn("REFUSED: not a read-only query: starts with DELETE", p.stderr)

    def test_refuses_a_subagent(self):
        p = self.run_q("cis", "-c", "SELECT 1 AS ok", env={"AA_SUBAGENT": "1"})
        self.assertEqual(p.returncode, 2)
        self.assertIn("orchestrator only (AA_SUBAGENT is set)", p.stderr)


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _pg_bin() -> Path | None:
    for d in sorted(Path("/usr/lib/postgresql").glob("*/bin"), reverse=True):
        if (d / "initdb").exists():
            return d
    return None


try:
    import asyncpg  # noqa: F401
    HAVE_ASYNCPG = True
except ImportError:
    HAVE_ASYNCPG = False


@unittest.skipUnless(HAVE_ASYNCPG and _pg_bin(), "needs asyncpg and a local Postgres (initdb)")
class LocalPostgresTest(unittest.TestCase):
    """The container side on a throwaway cluster: caps, count, the read-only transaction (ssl off locally)."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="test-q-pg-"))
        cls.port = _free_port()
        b = _pg_bin()
        subprocess.run([str(b / "initdb"), "-D", str(cls.dir / "data"), "-U", "qtest", "--auth=trust", "-E", "UTF8"],
                       check=True, capture_output=True)
        subprocess.run([str(b / "pg_ctl"), "-D", str(cls.dir / "data"), "-o",
                        f"-p {cls.port} -k {cls.dir} -c listen_addresses=''", "-w", "start", "-l",
                        str(cls.dir / "log")], check=True, capture_output=True)
        cls.dsn = f"postgresql://qtest@/postgres?host={cls.dir}&port={cls.port}"
        cls.pg = b

        async def seed():
            c = await asyncpg.connect(cls.dsn)
            await c.execute("CREATE TABLE note (id int, body text); INSERT INTO note SELECT g, repeat('y', 250) "
                            "FROM generate_series(1, 60) g; CREATE FUNCTION add_note() RETURNS int LANGUAGE sql AS "
                            "'INSERT INTO note VALUES (0, null) RETURNING 1'")
            await c.close()
        asyncio.run(seed())

    @classmethod
    def tearDownClass(cls):
        subprocess.run([str(cls.pg / "pg_ctl"), "-D", str(cls.dir / "data"), "-m", "immediate", "stop"],
                       capture_output=True)
        shutil.rmtree(cls.dir, True)

    def run_runner(self, sql: str, **settings) -> tuple[int, list[str]]:
        real = asyncpg.connect

        def connect(dsn, **kw):
            kw.pop("ssl", None)
            return real(self.dsn, **kw)

        values = {"SQL": sql, "MAX_ROWS": 50, "MAX_CELL": 200, "COUNT_ONLY": False, "TIMEOUT_MS": 5000, **settings}
        buf = io.StringIO()
        with mock.patch.multiple(q_runner, **values), mock.patch.object(asyncpg, "connect", connect), \
                mock.patch.dict(os.environ, {"DATABASE_URL": self.dsn}), contextlib.redirect_stdout(buf):
            rc = asyncio.run(q_runner.run())
        return rc, buf.getvalue().splitlines()

    def test_rows_capped(self):
        rc, out = self.run_runner("SELECT id, body FROM note ORDER BY id")
        self.assertEqual(rc, 0)
        self.assertEqual(out[0], "Q_COLUMNS id | body")
        self.assertEqual(out[-1], "Q_ROWS shown=50 more=yes")
        self.assertEqual(out[1], "1 | " + "y" * 199 + "…")

    def test_count_only(self):
        rc, out = self.run_runner(q_build.query_text("SELECT id FROM note", True), COUNT_ONLY=True)
        self.assertEqual((rc, out), (0, ["Q_COUNT 60"]))

    def test_a_write_through_a_function_fails_in_the_read_only_transaction(self):
        rc, out = self.run_runner("SELECT add_note()")
        self.assertEqual(rc, 3)
        self.assertEqual(out, ["Q_ERROR ReadOnlySQLTransactionError sqlstate=25006"])

    def test_refused_statement_never_reaches_the_database(self):
        rc, out = self.run_runner("DELETE FROM note")
        self.assertEqual(rc, 2)
        self.assertTrue(out[0].startswith("Q_REFUSED starts with DELETE"))


if __name__ == "__main__":
    unittest.main()
