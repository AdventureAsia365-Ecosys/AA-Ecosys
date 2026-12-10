"""Tests for migration_only.py (GRD-18): the migration-only PR check ship_open_prs.py runs before any push.

Real git in temporary repositories (an app clone and an AA-CIS-Infra clone); the migration preflight, the classify
replay, gh and gitleaks are scripted. Invented names only. Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

import migration_only as mo
import ship_common
import ship_open_prs as sop
from ship_common import Result
from ship_fakes import GitSandbox, HybridRunner

CI_YML = """name: CI
jobs:
  lint:
    runs-on: ubuntu-latest
    env:
      OWNER: wrong
  migration-preflight:
    name: Migration preflight
    env:
      OWNER: crm
      MIG_DIR: api/migrations
      READINESS_FILE: api/app/db.py
      READY_URL: https://example.invalid/ready
      INFRA_TOOLS_SHA: {sha}
  web-build:
    env:
      MIG_DIR: elsewhere
"""
CONTRACT_SQL = "-- Migration crm-002: lantern glow column (invented)\nALTER TABLE crm.lantern ADD COLUMN glow int;\n"
EXPAND_SQL = "-- migrate: expand\n-- Migration crm-002: lantern shelf table (invented)\nCREATE TABLE crm.lantern_shelf (id int);\n"
SEED_SQL = ("-- Migration crm-002: lantern glow setting (invented)\n"
            "INSERT INTO crm.setting_definition (key) VALUES ('crm.lantern.glow_floor');\n")
BODY = "Lantern glow column, migration only.\n\napplies: crm/002\n\nRefs AA-9001\n"


def table(name: str, header: str, klass: str, classify: str = "no evidence") -> str:
    return ("### Migration preflight\n\n| file | key | header | lint | classify | class | apply |\n"
            "|---|---|---|---|---|---|---|\n"
            f"| `{name}` | crm-002 | {header} | ok | {classify} | **{klass}** | copied by the bot |\n")


class PureTest(unittest.TestCase):
    def test_migration_only_reason(self):
        mig, note = "api/migrations/002_lantern.sql", "docs/implementation-notes/AA-9001.md"
        self.assertIn("marks it", mo.migration_only_reason({"migration_only": True}, ["api/x.py"]))
        self.assertIn("applies:", mo.migration_only_reason({"pr_body": "x\napplies: crm/002\n"}, ["api/x.py"]))
        self.assertIn("only migration", mo.migration_only_reason({}, [mig, note]))
        self.assertEqual(mo.migration_only_reason({}, [mig, "api/app/lantern.py"]), "")  # a code PR (expand + code)
        self.assertEqual(mo.migration_only_reason({}, [note]), "")
        self.assertEqual(mo.migration_only_reason({"pr_body": "chain: crm/002 applied before this PR"}, ["a.py"]), "")

    def test_preflight_env_reads_only_the_preflight_job(self):
        env = mo.preflight_env(CI_YML.format(sha="ab" * 20))
        self.assertEqual(env, {"OWNER": "crm", "MIG_DIR": "api/migrations", "READINESS_FILE": "api/app/db.py",
                               "INFRA_TOOLS_SHA": "ab" * 20})
        self.assertEqual(mo.preflight_env("jobs:\n  lint:\n    env:\n      OWNER: crm\n"), {})

    def test_header_and_table(self):
        self.assertEqual(mo.header_of(EXPAND_SQL), "expand")
        self.assertEqual(mo.header_of("-- migrate: destructive\nDROP TABLE x;\n"), "destructive")
        self.assertEqual(mo.header_of(CONTRACT_SQL), "none")
        self.assertEqual(mo.header_of("SELECT 1;\n-- migrate: expand\n"), "none")  # after the leading block
        rows = mo.parse_table(table("002_lantern.sql", "none", "contract"))
        self.assertEqual(rows["002_lantern.sql"]["class"], "contract")
        self.assertEqual(mo.preflight_errors("x\n::error::Migration preflight: `002_x.sql`: number 002 is taken\n"),
                         ["`002_x.sql`: number 002 is taken"])

    def test_verdict_refuses_expand_and_settings_seed_naming_the_file(self):
        path = "api/migrations/002_lantern.sql"
        problems, lines = mo.verdict("crm", {path: EXPAND_SQL}, {})
        self.assertEqual(len(problems), 1)
        self.assertIn(f"{path}: an expand file", problems[0])
        self.assertIn("REFUSED", lines[0])
        problems, _ = mo.verdict("crm", {path: SEED_SQL}, {})
        self.assertIn(f"{path}: a settings seed ('INSERT INTO crm.setting_definition')", problems[0])
        cis_seed = "INSERT INTO shared.setting_definition (key) VALUES ('cis.lantern.glow');\n"
        self.assertTrue(mo.verdict("cis", {"api/migrations/600_x.sql": cis_seed}, {})[0])
        # a Booking settings row is a contract config row that ships alone (bk-093 pattern): not a seed here
        self.assertEqual(mo.verdict("booking", {"migrations/094_x.sql": "INSERT INTO booking.settings VALUES (1);"},
                                    {})[0], [])
        problems, lines = mo.verdict("crm", {path: CONTRACT_SQL}, {"002_lantern.sql": {"class": "contract",
                                                                                        "header": "none"}})
        self.assertEqual(problems, [])
        self.assertIn("class contract", lines[0])
        self.assertIn("fine in a migration-only PR", lines[0])
        # the preflight's class wins over the header reading (classify evidence)
        self.assertTrue(mo.verdict("crm", {path: CONTRACT_SQL}, {"002_lantern.sql": {"class": "expand",
                                                                                      "header": "expand"}})[0])


class CheckTest(unittest.TestCase):
    """An app clone (Partner-like) with a lane branch, and an AA-CIS-Infra clone with the pinned tools."""

    def setUp(self):
        self.infra = GitSandbox()
        self.infra.commit(self.infra.wt, "db/run_migration.py", "print('{}')\n", "feat: runner")
        self.infra.commit(self.infra.wt, "db/migrations/crm/001_lantern.sql", "CREATE TABLE crm.lantern (id int);\n",
                          "feat: copy crm-001")
        self.infra.commit(self.infra.wt, "db/migrations/roles/001_roles.sql", "SELECT 1;\n", "feat: roles")
        self.infra.git(self.infra.wt, "push", "-q", "origin", "HEAD:main")
        self.sha = self.infra.git(self.infra.wt, "rev-parse", "HEAD")
        self.app = GitSandbox()
        wt = self.app.wt
        self.app.commit(wt, ".github/workflows/ci.yml", CI_YML.format(sha=self.sha), "ci: preflight job")
        self.app.commit(wt, ".github/scripts/migration_preflight.py", "# stand-in, never run\n", "ci: preflight")
        self.app.commit(wt, "api/migrations/001_lantern.sql", "CREATE TABLE crm.lantern (id int);\n", "feat: 001")
        self.app.git(wt, "push", "-q", "origin", "HEAD:main")
        self.app.git(wt, "fetch", "-q", "origin")
        self.app.git(wt, "checkout", "-q", "-b", "feat/glow")
        self.seen: dict = {}

    def tearDown(self):
        self.app.close()
        self.infra.close()

    def branch(self, sql: str, name: str = "002_lantern.sql") -> None:
        self.app.commit(self.app.wt, f"api/migrations/{name}", sql, "feat: lantern migration")
        self.app.commit(self.app.wt, "docs/implementation-notes/AA-9001.md", "# note\n", "docs: note")

    def runner(self, preflight: Result) -> HybridRunner:
        r = HybridRunner()

        def run_preflight(argv):
            self.seen["argv"] = argv
            tools = Path(argv[argv.index("--infra-tools") + 1])
            self.seen["tools_ok"] = (tools / "db" / "run_migration.py").is_file()
            self.seen["copies"] = sorted(os.listdir(argv[argv.index("--infra-copies") + 1]))
            return preflight

        r.on(("bash", "migration-preflight"), run_preflight)
        return r

    def check(self, r, p: dict | None = None, **kw):
        p = p or {"pr_body": BODY}
        return mo.check(r, p, self.app.wt, "feat/glow", "origin/main", repo="AA-Partner", infra=self.infra.wt,
                        python="python3", **kw)

    def test_contract_file_passes_with_the_pinned_infra_tools_and_copies(self):
        self.branch(CONTRACT_SQL)
        out = self.check(self.runner(Result(0, table("002_lantern.sql", "none", "contract"))))
        self.assertTrue(out.migration_only)
        self.assertEqual(out.problems, [])
        argv = self.seen["argv"]
        self.assertEqual(argv[4], self.app.wt)  # runs in the lane worktree (reads its working tree)
        self.assertEqual(argv[argv.index("--app") + 1], "crm")
        self.assertEqual(argv[argv.index("--migrations-dir") + 1], "api/migrations")
        self.assertEqual(argv[argv.index("--readiness-file") + 1], "api/app/db.py")
        self.assertEqual(argv[argv.index("--base") + 1], self.app.git(self.app.wt, "rev-parse", "origin/main"))
        self.assertTrue(self.seen["tools_ok"])
        self.assertEqual(self.seen["copies"], ["001_lantern.sql"])
        self.assertIn("passed", " ".join(out.lines))
        self.assertIn("api/migrations/002_lantern.sql: class contract", " ".join(out.lines))
        self.assertIn("classify replay not run", " ".join(out.warnings))

    def test_expand_file_is_refused_naming_it(self):
        self.branch(EXPAND_SQL)
        out = self.check(self.runner(Result(0, table("002_lantern.sql", "expand", "expand"))))
        self.assertEqual(len(out.problems), 1, out.problems)
        self.assertIn("api/migrations/002_lantern.sql: an expand file", out.problems[0])

    def test_settings_seed_is_refused(self):
        self.branch(SEED_SQL)
        out = self.check(self.runner(Result(0, table("002_lantern.sql", "none", "contract"))))
        self.assertIn("a settings seed", " ".join(out.problems))

    def test_a_preflight_refusal_is_a_refusal(self):
        self.branch(CONTRACT_SQL, name="003_lantern.sql")
        text = table("003_lantern.sql", "none", "contract") + \
            "::error::Migration preflight: `003_lantern.sql`: number 003 is not the next one (002 = main max + 1)\n"
        out = self.check(self.runner(Result(1, text)))
        self.assertIn("migration preflight: `003_lantern.sql`: number 003 is not the next one", out.problems[0])

    def test_diff_with_only_migrations_counts_without_a_lane_mark(self):
        self.branch(EXPAND_SQL)
        out = self.check(self.runner(Result(0, table("002_lantern.sql", "expand", "expand"))), p={"pr_body": "x"})
        self.assertIn("only migration files", out.why)
        self.assertTrue(out.problems)

    def test_code_pr_is_not_checked(self):
        self.branch(EXPAND_SQL)
        self.app.commit(self.app.wt, "api/app/lantern.py", "GLOW = 1\n", "feat: reader")
        r = HybridRunner()  # no preflight rule: a call would fail the test
        out = self.check(r, p={"pr_body": "Lantern shelf.\n\nRefs AA-9001\n"})
        self.assertFalse(out.migration_only)
        self.assertEqual((out.problems, out.lines), ([], []))

    def test_missing_infra_clone_or_commit_refuses(self):
        self.branch(CONTRACT_SQL)
        out = mo.check(HybridRunner(), {"pr_body": BODY}, self.app.wt, "feat/glow", "origin/main", repo="AA-Partner",
                       infra=os.path.join(self.app.tmp.name, "no-infra"), python="python3")
        self.assertIn("no AA-CIS-Infra clone", " ".join(out.problems))
        self.app.git(self.app.wt, "checkout", "-q", "main")
        self.app.commit(self.app.wt, ".github/workflows/ci.yml", CI_YML.format(sha="cd" * 20), "ci: bump pin")
        self.app.git(self.app.wt, "push", "-q", "origin", "HEAD:main")
        self.app.git(self.app.wt, "checkout", "-q", "feat/glow")
        self.app.git(self.app.wt, "merge", "-q", "--no-edit", "main")
        out = self.check(HybridRunner())
        self.assertIn("not found, even after a fetch", " ".join(out.problems))

    def test_worktree_not_at_the_branch_refuses(self):
        self.branch(CONTRACT_SQL)
        self.app.git(self.app.wt, "checkout", "-q", "main")
        out = self.check(HybridRunner())
        self.assertIn("is not at feat/glow", " ".join(out.problems))

    def test_no_migration_file_in_a_marked_pr_refuses(self):
        self.app.commit(self.app.wt, "docs/implementation-notes/AA-9001.md", "# note\n", "docs: note")
        out = self.check(HybridRunner())
        self.assertIn("adds no migration file", out.problems[0])

    def test_repo_without_a_preflight_script_gets_the_header_checks(self):
        self.app.git(self.app.wt, "rm", "-q", ".github/scripts/migration_preflight.py")
        self.app.git(self.app.wt, "commit", "-q", "-m", "chore: no preflight")
        self.branch(EXPAND_SQL)
        out = mo.check(HybridRunner(), {"pr_body": BODY}, self.app.wt, "feat/glow", "origin/main",
                       repo="AA-TripPlanner-Web", infra=self.infra.wt)
        self.assertIn("header and settings-seed checks only", out.warnings[0])
        self.assertIn("an expand file", out.problems[0])

    def test_classify_replay_runs_with_a_dsn_and_feeds_the_preflight(self):
        self.branch(CONTRACT_SQL)
        other = GitSandbox()
        self.addCleanup(other.close)
        for path in ("api/migrations/500_cis.sql", "migrations/050_booking.sql"):
            other.commit(other.wt, path, "SELECT 1;\n", f"feat: {path}")
        other.git(other.wt, "push", "-q", "origin", "HEAD:main")
        other.git(other.wt, "fetch", "-q", "origin")
        r = self.runner(Result(0, table("002_lantern.sql", "none", "contract", classify="contract")))

        def replay(argv):
            self.seen["replay"] = argv
            Path(argv[argv.index("--out") + 1]).write_text(json.dumps({"files": []}), encoding="utf-8")
            return Result(0, "CLASSIFY contract crm/002_lantern.sql\n")

        r.on(("--classify",), replay)
        word = "invented-pass"
        dsn = "@".join([f"postgresql://postgres:{word}", "127.0.0.1:55432/postgres"])  # no literal URI with a password
        out = self.check(r, classify_dsn=dsn, clone_of=lambda repo: Path(other.wt))
        self.assertEqual(out.problems, [])
        rp = self.seen["replay"]
        sources = [rp[i + 1].split("=", 1)[0] for i, a in enumerate(rp) if a == "--source"]
        self.assertEqual(sources, ["roles", "cis", "booking", "tripplanner", "crm"])
        self.assertEqual(rp[rp.index("--files") + 1], "crm/002_lantern.sql")
        self.assertIn("--classify-json", self.seen["argv"])
        self.assertEqual(self.seen["argv"][self.seen["argv"].index("--classify-status") + 1], "0")
        self.assertNotIn("invented-pass", " ".join(out.lines + out.warnings + out.problems))

    def test_open_prs_dry_run_prints_the_verdict_and_refuses_before_any_push(self):
        self.branch(EXPAND_SQL)
        journal = Path(self.app.tmp.name) / "journal.jsonl"
        p = {"repo": "AA-Partner", "worktree": self.app.wt, "branch": "feat/glow", "base": "main",
             "pr_title": "feat: lantern shelf table", "pr_body": BODY, "live_steps": []}
        journal.write_text(json.dumps({"type": "result", "result": {"ready": True, "prs": [p]}}) + "\n",
                           encoding="utf-8")
        r = self.runner(Result(0, table("002_lantern.sql", "expand", "expand")))
        r.on(("gitleaks", "version"), Result(0, "8.30.1\n"))
        r.on(("gitleaks", "git"), Result(0, ""))
        r.on(("gh", "pr", "list", "--state", "merged"), Result(0, ""))
        out = io.StringIO()
        env = {"AA_GITLEAKS": "gitleaks", "AA_SKIP_GITLEAKS": "", "HOME": str(Path(self.app.tmp.name) / "home"),
               "MISE_DATA_DIR": "", "XDG_DATA_HOME": ""}
        with mock.patch.dict(os.environ, env), mock.patch.object(sop, "ROOT", Path(self.app.tmp.name)), \
                mock.patch.object(mo, "ROOT", Path(self.app.tmp.name)), contextlib.redirect_stdout(out):
            infra_dir = Path(self.app.tmp.name) / "infra"
            infra_dir.mkdir()
            (infra_dir / "AA-CIS-Infra").symlink_to(self.infra.wt)
            code = sop.main([str(journal), "--dry-run"], runner=r)
        text = out.getvalue()
        self.assertEqual(code, 4, text)
        self.assertIn("migration-only AA-Partner feat/glow (its body has an 'applies: <owner>/<NNN>' line):", text)
        self.assertIn("api/migrations/002_lantern.sql: class expand", text)
        self.assertIn("REFUSED AA-Partner feat/glow: api/migrations/002_lantern.sql: an expand file", text)
        self.assertEqual(r.called(ship_common.AS_APP), [])


if __name__ == "__main__":
    unittest.main()
