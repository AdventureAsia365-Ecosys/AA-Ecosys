"""Tests for mig_number.py (AA-1425 slice F). Real git in temporary repositories; GitHub reads scripted or skipped.

Run: python -m unittest discover -s tools/github -p 'test_mig_number.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

import mig_number
from ship_common import Result, Runner
from ship_fakes import FakeRunner, GitSandbox

# A stand-in for the app's compiled defaults generator: lists the migrations that carry a settings block, in name
# order (the real one reads the seed rows; the renumber only needs the file names to move).
GEN = '''import json, pathlib
root = pathlib.Path(__file__).resolve().parents[2]
names = sorted(p.name for p in (root / "api" / "migrations").glob("*.sql")
               if "settings-seed:begin" in p.read_text())
(root / "shared" / "settings" / "compiled_defaults.json").write_text(
    json.dumps({"_generated": "gen from " + ", ".join(names)}, indent=1) + "\\n")
'''

BASE_SQL = "-- Migration 540: the base table\nINSERT INTO shared.schema_versions (version) VALUES ('540');\n"


def beta_sql(num: str) -> str:
    return (f"-- Migration {num}: widget settings (AA-541 is an issue id, PR #541 too; keep both)\n"
            f"-- Number. {num}: main max is 540; apply 540 first.\n"
            f"-- settings-seed:begin\n$seed$[]$seed$\n-- settings-seed:end\n"
            f"CREATE TEMP TABLE m{num}_edit (k text);\n"
            f"DO $$ BEGIN RAISE NOTICE 'migration {num} ok'; END $$;\n"
            f"INSERT INTO shared.schema_versions (version) VALUES ('{num}');\n")


class Repo:
    """origin/main with one CIS migration (540) and the generator; helpers to make lane branches."""

    def __init__(self, gen: bool = True):
        self.s = GitSandbox()
        self.wt, self.other = self.s.wt, self.s.other
        self.s.commit(self.wt, "api/migrations/540_base.sql", BASE_SQL, "feat: base")
        if gen:
            self.s.commit(self.wt, "scripts/settings/gen_compiled_defaults.py", GEN, "chore: generator")
            self.s.commit(self.wt, "shared/settings/compiled_defaults.json", '{"_generated": "gen from "}\n',
                          "chore: defaults")
        self.s.git(self.wt, "push", "-q", "origin", "HEAD:main")
        self.s.git(self.other, "pull", "-q", "origin", "main")

    def lane(self, cwd: str, branch: str) -> None:
        self.s.git(cwd, "fetch", "-q", "origin")
        self.s.git(cwd, "checkout", "-q", "-b", branch, "origin/main")

    def commit(self, cwd: str, files: dict[str, str], msg: str) -> None:
        for path, text in files.items():
            full = os.path.join(cwd, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            Path(full).write_text(text, encoding="utf-8")
            self.s.git(cwd, "add", path)
        self.s.git(cwd, "commit", "-q", "-m", msg)

    def regen(self, cwd: str) -> None:
        Runner().run(["python3", os.path.join(cwd, "scripts/settings/gen_compiled_defaults.py")])

    def read(self, cwd: str, path: str) -> str:
        return Path(cwd, path).read_text(encoding="utf-8")

    def close(self) -> None:
        self.s.close()


def run(argv: list[str], runner=None) -> tuple[int, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = mig_number.main(argv, runner=runner)
    return code, out.getvalue() + err.getvalue()


class PlanTest(unittest.TestCase):
    CIS = mig_number.OWNERS["cis"]

    def test_next_numbers_follow_main_and_reserved(self):
        p = mig_number.plan(self.CIS, ["api/migrations/541_a.sql", "api/migrations/NEXT_cis_b.sql"], {539, 540},
                            reserved={541})
        self.assertEqual(p.targets, [542, 543])
        self.assertEqual([(r.old_name, r.new_name) for r in p.renames],
                         [("541_a.sql", "542_a.sql"), ("NEXT_cis_b.sql", "543_b.sql")])
        self.assertEqual(p.keys, ["542", "543"])

    def test_branch_already_on_the_next_number_needs_nothing(self):
        p = mig_number.plan(self.CIS, ["api/migrations/541_a.sql"], {540}, claims={541: ["AA-CIS-App#9"]})
        self.assertEqual(p.renames, [])
        self.assertIn("541 also claimed by AA-CIS-App#9", "\n".join(p.lines()))

    def test_prefixed_owner_keys(self):
        bk = mig_number.OWNERS["booking"]
        p = mig_number.plan(bk, ["migrations/NEXT_bk_x.sql"], {97, 98})
        self.assertEqual(p.keys, ["bk-099"])
        self.assertEqual(p.renames[0].new_name, "099_x.sql")

    def test_branch_migration_filter(self):
        cis = self.CIS
        self.assertTrue(mig_number.is_branch_migration(cis, "api/migrations/541_a.sql"))
        self.assertTrue(mig_number.is_branch_migration(cis, "api/migrations/NEXT_cis2_a.sql"))
        self.assertFalse(mig_number.is_branch_migration(cis, "api/migrations/NEXT_bk_a.sql"))  # another owner
        self.assertFalse(mig_number.is_branch_migration(cis, "api/migrations/tests/541_a.sql"))
        self.assertFalse(mig_number.is_branch_migration(cis, "migrations/541_a.sql"))

    def test_rewrite_one_pass_never_chains(self):
        text = "'544' and '545'; migration 544; 545_b.sql"
        out = mig_number.rewrite(text, self.CIS, {"544": "545", "545": "546"}, broad=False, stems={"545_b": "546_b"},
                                 path="docs/implementation-notes/AA-9.md")
        self.assertEqual(out, "'545' and '546'; migration 545; 546_b.sql")

    def test_rewrite_placeholder_and_number_never_chain(self):
        # 543_a moves down to 542 while the placeholder takes 543: the placeholder's 543 is not moved again
        out = mig_number.rewrite("'543' then 'NEXT_cis'; migration 543", self.CIS, {"543": "542", "NEXT_cis": "543"},
                                 broad=True, stems={}, path="tests/unit/test_a_542.py")
        self.assertEqual(out, "'542' then '543'; migration 542")

    def test_migration_literals_equal_to_the_number_stay(self):
        """S313 review: varchar(N), BETWEEN 0 AND N, INTERVAL 'N seconds', a UUID holding N and a bare SELECT N are
        values, not references: unchanged, and listed as left in code."""
        sql = ("-- Migration 542: widgets; keeps 542 rows at most (comment: rewritten)\n"
               "CREATE TABLE shared.widget (id uuid DEFAULT '5c542e1a-0000-4000-8000-000000000542', "
               "name varchar(542), pct int CHECK (pct BETWEEN 0 AND 542));\n"
               "SELECT 542; SELECT now() - INTERVAL '542 seconds';\n"
               "DO $$ BEGIN RAISE NOTICE 'migration 542 ok'; END $$;\n"
               "INSERT INTO shared.schema_versions (version, applied_at, description)\n"
               "VALUES ('542', now(), 'AA-9 (542): widgets');\n")
        new, left = mig_number._rewrite(sql, self.CIS, {"542": "544"}, broad=True, stems={},
                                        path="api/migrations/544_widget.sql")
        self.assertIn("-- Migration 544: widgets; keeps 544 rows at most", new)
        self.assertIn("'5c542e1a-0000-4000-8000-000000000542'", new)
        self.assertIn("varchar(542)", new)
        self.assertIn("BETWEEN 0 AND 542", new)
        self.assertIn("SELECT 542;", new)
        self.assertIn("INTERVAL '542 seconds'", new)
        self.assertIn("'migration 544 ok'", new)
        self.assertIn("VALUES ('544', now(), 'AA-9 (544): widgets')", new)
        self.assertEqual([x.split(":", 1)[0] for x in left], ["2", "3"])  # the two code lines with a bare 542

    def test_prefixed_owner_literals_stay(self):
        crm = mig_number.OWNERS["crm"]
        sql = ("-- Migration crm-120: limits (120 per hour)\n"
               "ALTER TABLE crm.x ADD COLUMN note varchar(120), "
               "ADD COLUMN wait interval DEFAULT INTERVAL '120 seconds';\n"
               "INSERT INTO shared.schema_versions (version) VALUES ('crm-120');\n")
        new, left = mig_number._rewrite(sql, crm, {"120": "121"}, broad=True, stems={},
                                        path="api/migrations/121_limits.sql")
        self.assertEqual(new, sql.replace("crm-120", "crm-121").replace("(120 per hour)", "(121 per hour)"))
        self.assertEqual([x.split(":", 1)[0] for x in left], ["2"])

    def test_quoted_number_in_app_code_is_listed_not_changed(self):
        new, left = mig_number._rewrite('LIMIT = "541"\nREQUIRED_CIS_SCHEMA = 541\n', self.CIS, {"541": "542"},
                                        broad=False, stems={}, path="api/core/readiness.py")
        self.assertEqual(new, 'LIMIT = "541"\nREQUIRED_CIS_SCHEMA = 542\n')
        self.assertEqual(left, ['1: LIMIT = "541"'])

    def test_rewrite_restricted_leaves_other_numbers(self):
        text = "AA-541 PR #541; row count 541; REQUIRED_CIS_SCHEMA = 541; cis/541; m541_edit; CIS 541"
        out = mig_number.rewrite(text, self.CIS, {"541": "542"}, broad=False, stems={})
        self.assertEqual(out, "AA-541 PR #541; row count 541; REQUIRED_CIS_SCHEMA = 542; cis/542; m542_edit; CIS 542")

    def test_rewrite_prefixed_owner(self):
        crm = mig_number.OWNERS["crm"]
        out = mig_number.rewrite("crm-106 and crm-064; crm/106; key 'crm-106'", crm, {"106": "107"}, broad=False,
                                 stems={})
        self.assertEqual(out, "crm-107 and crm-064; crm/107; key 'crm-107'")


class OpenClaimsTest(unittest.TestCase):
    def test_other_open_prs_claims_skip_own_branch(self):
        r = FakeRunner()
        r.on(("gh", "pr", "list"), Result(0, json.dumps([
            {"number": 7, "headRefName": "feat/a", "files": [{"path": "api/migrations/541_a.sql"},
                                                             {"path": "api/x.py"}]},
            {"number": 8, "headRefName": "feat/me", "files": [{"path": "api/migrations/541_me.sql"}]},
        ])))
        claims = mig_number.open_claims(r, mig_number.OWNERS["cis"], skip_branches={"feat/me"})
        self.assertEqual(claims, {541: ["AA-CIS-App#7"]})

    def test_infra_numbers_main_and_open_copy_prs(self):
        r = FakeRunner()
        r.on(("gh", "api"), Result(0, "540_base.sql\n541_a.sql\n"))
        r.on(("gh", "pr", "list"), Result(0, json.dumps([
            {"number": 3, "headRefName": "copy", "files": [{"path": "db/migrations/cis/542_b.sql"},
                                                           {"path": "db/migrations/crm/110_c.sql"}]}])))
        self.assertEqual(mig_number.infra_numbers(r, mig_number.OWNERS["cis"]), {540, 541, 542})


class RenumberGitTest(unittest.TestCase):
    """Two lanes take the same next CIS number; the first merges; the second is renumbered at ship."""

    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.close)
        self._p = mock.patch.object(mig_number, "infra_numbers", lambda runner, owner, offline=False: set())
        self._p.start()
        self.addCleanup(self._p.stop)

    def second_lane(self) -> None:
        r = self.r
        # lane A ships first: 541 on main
        r.lane(r.other, "feat/alpha")
        r.commit(r.other, {"api/migrations/541_alpha.sql": "-- Migration 541: alpha\n"}, "feat: alpha\n\nRefs AA-8")
        r.s.git(r.other, "push", "-q", "origin", "HEAD:main")
        # lane B was built on the old main with the same number
        r.s.git(r.wt, "checkout", "-q", "-b", "feat/beta")
        r.commit(r.wt, {
            "api/migrations/541_beta.sql": beta_sql("541"),
            "tests/integration/test_aa9_migration_541.py":
                "FILE = 'api/migrations/541_beta.sql'\nKEY = '541'\nBASE = '540'\n",
            "docs/implementation-notes/AA-9.md": "Migration 541 (541_beta) after 540; issue AA-541 unrelated.\n",
        }, "feat: beta settings\n\nRefs AA-9")
        r.regen(r.wt)
        r.s.git(r.wt, "commit", "-q", "-am", "chore: defaults\n\nRefs AA-9")

    def test_dry_run_prints_the_plan_and_changes_nothing(self):
        self.second_lane()
        head = self.r.s.git(self.r.wt, "rev-parse", "HEAD")
        code, out = run([self.r.wt, "--owner", "cis", "--offline"])
        self.assertEqual(code, 1, out)
        self.assertIn("541_beta.sql -> 542_beta.sql (542)", out)
        self.assertIn("--apply", out)
        self.assertEqual(self.r.s.git(self.r.wt, "rev-parse", "HEAD"), head)

    def test_second_branch_renumbered_across_file_version_tests_defaults(self):
        self.second_lane()
        r = self.r
        code, out = run([r.wt, "--offline", "--apply"])  # owner from origin? a sandbox origin: no, so --owner below
        self.assertEqual(code, 2, out)  # the sandbox origin is not an app repo: the owner must be named
        code, out = run([r.wt, "--owner", "cis", "--offline", "--apply"])
        self.assertEqual(code, 0, out)
        self.assertFalse(os.path.exists(os.path.join(r.wt, "api/migrations/541_beta.sql")))
        sql = r.read(r.wt, "api/migrations/542_beta.sql")
        self.assertIn("VALUES ('542')", sql)
        self.assertIn("-- Migration 542:", sql)
        self.assertIn("m542_edit", sql)
        self.assertIn("'migration 542 ok'", sql)
        self.assertIn("AA-541 is an issue id, PR #541 too", sql)  # ids untouched
        self.assertIn("apply 540 first", sql)  # the base number untouched
        self.assertFalse(os.path.exists(os.path.join(r.wt, "tests/integration/test_aa9_migration_541.py")))
        test = r.read(r.wt, "tests/integration/test_aa9_migration_542.py")
        self.assertEqual(test, "FILE = 'api/migrations/542_beta.sql'\nKEY = '542'\nBASE = '540'\n")
        notes = r.read(r.wt, "docs/implementation-notes/AA-9.md")
        self.assertEqual(notes, "Migration 542 (542_beta) after 540; issue AA-541 unrelated.\n")
        defaults = json.loads(r.read(r.wt, "shared/settings/compiled_defaults.json"))
        self.assertEqual(defaults["_generated"], "gen from 542_beta.sql")
        # ONE commit, clean tree, the branch's Refs line
        self.assertEqual(r.s.git(r.wt, "status", "--porcelain"), "")
        log = r.s.git(r.wt, "log", "-1", "--format=%B")
        self.assertTrue(log.startswith("chore: renumber migration 541 -> 542 (number assigned at ship)"), log)
        self.assertIn("Refs AA-9", log)
        self.assertEqual(r.s.git(r.wt, "rev-list", "--count", "origin/main..HEAD"), "3")
        # a second run finds nothing to do
        code, out = run([r.wt, "--owner", "cis", "--offline"])
        self.assertEqual(code, 0, out)

    def test_placeholder_gets_the_next_number(self):
        r = self.r
        r.s.git(r.wt, "checkout", "-q", "-b", "feat/gamma")
        r.commit(r.wt, {
            "api/migrations/NEXT_cis_gamma.sql":
                "-- Migration NEXT_cis: gamma\nCREATE TEMP TABLE mNEXT_cis_edit (k text);\n"
                "INSERT INTO shared.schema_versions (version) VALUES ('NEXT_cis');\n",
            "tests/unit/test_gamma_NEXT_cis.py": "FILE = 'NEXT_cis_gamma.sql'\nKEY = 'NEXT_cis'\n",
        }, "feat: gamma\n\nRefs AA-10")
        code, out = run([r.wt, "--owner", "cis", "--offline", "--apply"])
        self.assertEqual(code, 0, out)
        sql = r.read(r.wt, "api/migrations/541_gamma.sql")
        self.assertNotIn("NEXT_", sql)
        self.assertIn("VALUES ('541')", sql)
        self.assertIn("m541_edit", sql)
        self.assertEqual(r.read(r.wt, "tests/unit/test_gamma_541.py"), "FILE = '541_gamma.sql'\nKEY = '541'\n")
        # no settings block and no defaults change on the branch: the generator is not run
        self.assertEqual(json.loads(r.read(r.wt, "shared/settings/compiled_defaults.json"))["_generated"], "gen from ")

    def test_reserved_numbers_of_the_wave_push_the_floor(self):
        r = self.r
        r.s.git(r.wt, "checkout", "-q", "-b", "feat/delta")
        r.commit(r.wt, {"api/migrations/541_delta.sql": "-- Migration 541\n"}, "feat: delta")
        code, out = run([r.wt, "--owner", "cis", "--offline", "--reserve", "541,542"])
        self.assertEqual(code, 1, out)
        self.assertIn("541_delta.sql -> 543_delta.sql (543)", out)

    def lane_with_literals(self) -> str:
        r = self.r
        r.lane(r.other, "feat/alpha")
        r.commit(r.other, {"api/migrations/541_alpha.sql": "-- Migration 541: alpha\n"}, "feat: alpha\n\nRefs AA-8")
        r.s.git(r.other, "push", "-q", "origin", "HEAD:main")
        r.s.git(r.wt, "checkout", "-q", "-b", "feat/eps")
        sql = ("-- Migration 541: eps (at most 541 per page)\n"
               "CREATE TABLE shared.eps (name varchar(541), pct int CHECK (pct BETWEEN 0 AND 541));\n"
               "INSERT INTO shared.schema_versions (version) VALUES ('541');\n")
        r.commit(r.wt, {"api/migrations/541_eps.sql": sql}, "feat: eps\n\nRefs AA-13")
        return sql

    def test_literal_left_is_listed_and_kept(self):
        sql = self.lane_with_literals()
        code, out = run([self.r.wt, "--owner", "cis", "--offline", "--apply"])
        self.assertEqual(code, 0, out)
        new = self.r.read(self.r.wt, "api/migrations/542_eps.sql")
        self.assertIn("varchar(541)", new)
        self.assertIn("BETWEEN 0 AND 541", new)
        self.assertIn("VALUES ('542')", new)
        self.assertIn("-- Migration 542: eps (at most 542 per page)", new)
        self.assertIn("old number left unchanged", out)
        self.assertIn("api/migrations/542_eps.sql:2: CREATE TABLE shared.eps", out)
        self.assertNotEqual(new, sql)

    def test_strict_refuses_and_changes_nothing(self):
        self.lane_with_literals()
        head = self.r.s.git(self.r.wt, "rev-parse", "HEAD")
        code, out = run([self.r.wt, "--owner", "cis", "--offline", "--apply", "--strict"])
        self.assertEqual(code, 4, out)
        self.assertIn("renumber this branch by hand", out)
        self.assertEqual(self.r.s.git(self.r.wt, "rev-parse", "HEAD"), head)
        self.assertEqual(self.r.s.git(self.r.wt, "status", "--porcelain"), "")
        self.assertTrue(os.path.exists(os.path.join(self.r.wt, "api/migrations/541_eps.sql")))

    def test_dirty_worktree_refused(self):
        self.second_lane()
        Path(self.r.wt, "README.md").write_text("changed\n", encoding="utf-8")
        code, out = run([self.r.wt, "--owner", "cis", "--offline", "--apply"])
        self.assertEqual(code, 4, out)
        self.assertIn("modified tracked files", out)

    def test_map_mode_moves_a_code_pr_with_its_migration(self):
        r = self.r
        r.s.git(r.wt, "checkout", "-q", "-b", "feat/code")
        r.commit(r.wt, {"api/core/readiness.py": "REQUIRED_CIS_SCHEMA = 541\nOLD = 540\n",
                        "docs/implementation-notes/AA-11.md": "chain: cis/541 applied before this PR\n"},
                 "feat: code\n\nRefs AA-11")
        code, out = run([r.wt, "--owner", "cis", "--offline", "--map", "541:542"])
        self.assertEqual(code, 1, out)
        code, out = run([r.wt, "--owner", "cis", "--offline", "--map", "541:542", "--apply"])
        self.assertEqual(code, 0, out)
        self.assertEqual(r.read(r.wt, "api/core/readiness.py"), "REQUIRED_CIS_SCHEMA = 542\nOLD = 540\n")
        self.assertIn("cis/542", r.read(r.wt, "docs/implementation-notes/AA-11.md"))
        self.assertIn("follow the renumbered migration 541 -> 542", r.s.git(r.wt, "log", "-1", "--format=%s"))


class PrefixedOwnerGitTest(unittest.TestCase):
    def test_booking_key_and_folder(self):
        s = GitSandbox()
        self.addCleanup(s.close)
        s.commit(s.wt, "migrations/097_a.sql", "-- Migration bk-097\n", "feat: a")
        s.commit(s.wt, "migrations/098_b.sql", "-- Migration bk-098\n", "feat: b")
        s.git(s.wt, "push", "-q", "origin", "HEAD:main")
        s.git(s.wt, "checkout", "-q", "-b", "feat/c", "HEAD~1")  # built when 097 was the max
        s.commit(s.wt, "migrations/098_c.sql",
                 "-- Migration bk-098: c (bk-097 first)\nINSERT INTO shared.schema_versions VALUES ('bk-098');\n",
                 "feat: c\n\nRefs AA-12")
        s.commit(s.wt, "backend/app/db.py", "REQUIRED = ('bk-097', 'bk-098')\n", "feat: c reader\n\nRefs AA-12")
        with mock.patch.object(mig_number, "infra_numbers", lambda runner, owner, offline=False: set()):
            code, out = run([s.wt, "--owner", "bk", "--offline", "--apply"])
        self.assertEqual(code, 0, out)
        self.assertIn("('bk-099')", Path(s.wt, "migrations/099_c.sql").read_text(encoding="utf-8"))
        self.assertIn("-- Migration bk-099: c (bk-097 first)", Path(s.wt, "migrations/099_c.sql").read_text())
        self.assertEqual(Path(s.wt, "backend/app/db.py").read_text(), "REQUIRED = ('bk-097', 'bk-099')\n")
        self.assertIn("migrations/098_b.sql", s.git(s.wt, "ls-tree", "-r", "--name-only", "origin/main"))
        self.assertEqual(s.git(s.wt, "diff", "--name-only", "origin/main...HEAD").split(),
                         ["backend/app/db.py", "migrations/099_c.sql"])


if __name__ == "__main__":
    unittest.main()
