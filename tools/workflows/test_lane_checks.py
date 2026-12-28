"""Tests for lane_checks.py (AA-1425 slice D). Run: python3 tools/workflows/test_lane_checks.py

Fake repos in temp folders (a bare origin per repo, a clone as the "worktree"), stub scripts for pre-push and the
migration preflight, a fake tools root (change guard, doc impact, catalogue surface, gitleaks resolver) and a fake
gitleaks. Invented names only; no network, no AWS, no real gitleaks.
"""

from __future__ import annotations

import io
import json
import re
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lane_checks as lc  # noqa: E402

GIT_ENV = {"GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid", "GIT_COMMITTER_NAME": "Test",
           "GIT_COMMITTER_EMAIL": "test@example.invalid", "GIT_CONFIG_NOSYSTEM": "1"}


def sh(cwd: Path, *args: str) -> str:
    env = {**os.environ, **GIT_ENV, "HOME": str(cwd)}
    for k in lc.GIT_LOCAL_VARS:
        env.pop(k, None)
    return subprocess.run(list(args), cwd=str(cwd), capture_output=True, text=True, check=True, env=env).stdout


def write(top: Path, rel: str, text: str, exe: bool = False) -> Path:
    p = top / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    if exe:
        p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return p


PREPUSH_OK = """#!/usr/bin/env bash
echo "env AWS_PROFILE=${AWS_PROFILE:-unset} AWS_CONFIG_FILE=$AWS_CONFIG_FILE AA_GITLEAKS=${AA_GITLEAKS:-unset}"
echo "args: $*"
echo "start $(date +%s.%N)" >> "$TIMES"
sleep 0.3
echo "end $(date +%s.%N)" >> "$TIMES"
echo "pre-push: 4 ok, 0 failed"
printf '\\033[32mINF\\033[0m no leaks found\\n' >&2
"""

PREPUSH_FLAKY_INSTALL = """#!/usr/bin/env bash
n=$(cat .runs 2>/dev/null || echo 0); n=$((n+1)); echo "$n" > .runs
if [ "$n" = 1 ]; then echo "npm ci failed: ECONNRESET"; echo "FAIL frontend_lint"; exit 1; fi
echo "pre-push: all green"
"""

PREPUSH_RED = """#!/usr/bin/env bash
printf '\\033[31mok   unit\\033[0m\\n'
echo "FAIL ruff check: 2 findings"
echo "pre-push: 1 check(s) FAILED in 3s (fast mode). Re-run the failing command to see it:"
echo "  ruff check ."
exit 1
"""

PREFLIGHT_STUB = """import sys, pathlib
pathlib.Path("preflight-argv.json").write_text(__import__("json").dumps(sys.argv[1:]))
print("Migration preflight: ok")
"""

CI_YML = """jobs:
  lint:
    runs-on: ubuntu-latest
  migration-preflight:
    name: Migration preflight
    env:
      OWNER: booking
      MIG_DIR: migrations
      READINESS_FILE: backend/app/db.py
      READY_URL: https://example.invalid/ready
  frontend-build:
    env:
      OWNER: wrong
"""

FAKE_GITLEAKS = """#!/bin/sh
if [ "$1" = "version" ]; then echo "8.30.1"; exit 0; fi
echo "$*" >> "$(dirname "$0")/gitleaks-argv.log"
if git log --format=%s "$(echo "$2" | sed 's/--log-opts=//')" | grep -q LEAKY; then
  echo "WRN leaks found: 1"; exit 1
fi
echo "INF no leaks found"
"""

CHANGE_GUARD_STUB = """import json, os, sys
top = sys.argv[sys.argv.index("--repo-dir") + 1]
findings = ["no-note"] if os.path.exists(os.path.join(top, "NEEDS_NOTE")) else []
print(json.dumps({"repo": "x", "issues": ["AA-9001"], "findings": findings, "error": ""}))
"""

DOC_IMPACT_STUB = """import json, os, sys
top = sys.argv[sys.argv.index("--repo-dir") + 1]
hits = [{"id": "d1", "files": ["a"], "pages": ["docs/a.md"], "touched": [], "open": True}] \\
    if os.path.exists(os.path.join(top, "DOC_OPEN")) else []
req = os.path.exists(os.path.join(top, "REQ_OPEN"))
if req:  # a `required` entry left open, its page holding a bracket like the real error text
    hits.append({"id": "demo-route-control", "files": ["tools/llm/demo_route.py"],
                 "pages": ["docs/architecture/demo-gateway.md"], "touched": [],
                 "open": True})
print(json.dumps(hits, indent=1))
if req and "--required" in sys.argv:
    print("::error title=Docs impact (demo-route-control)::1 changed file(s) need docs/architecture/demo-gateway.md "
          "in the same change (a root page from an app PR: a `Docs-impact: <root PR link>` line) [see map]")
    sys.exit(1)
"""

SURFACE_STUB = """import os, sys
root = sys.argv[sys.argv.index("--apps-root") + 1]
for d, _, files in sorted(os.walk(os.path.join(root, "apps"), followlinks=True)):
    for f in files:
        print("seen", os.path.relpath(os.path.join(d, f), root))
if os.environ.get("SURFACE_DRIFT"):
    print("surface drift: cis: new route:demo_widgets")
    print("The committed surface snapshot is stale")
    sys.exit(1)
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.ws = self.base / "ws"
        self.ws.mkdir()
        self.tools = self.base / "tools-root"
        write(self.tools, "tools/sync/change_guard.py", CHANGE_GUARD_STUB)
        write(self.tools, "tools/docs/doc_impact.py", DOC_IMPACT_STUB)
        write(self.tools, "tools/catalogue/surface.py", SURFACE_STUB)
        self.gitleaks = write(self.base / "bin", "gitleaks", FAKE_GITLEAKS, exe=True)
        write(self.tools, "tools/github/gitleaks_resolve.py", f"print({str(self.gitleaks)!r})\n")
        self.times = self.base / "times.log"
        env = {"TIMES": str(self.times), "AWS_PROFILE": "should-not-leak", **GIT_ENV}
        self.env = mock.patch.dict(os.environ, env)
        self.env.start()
        os.environ.pop("AA_GITLEAKS", None)
        os.environ.pop("SURFACE_DRIFT", None)
        self.tools_patch = mock.patch.object(lc, "CODE_ROOT", self.tools)
        self.tools_patch.start()
        # RAM-1 reads a fake /proc: plenty of memory and no heavy process unless a test says otherwise.
        self.proc = self.base / "proc"
        self.meminfo(8000)
        self.proc_patch = mock.patch.object(lc, "PROC", self.proc)
        self.proc_patch.start()
        os.environ.pop("GUARD_RAM_OVERRIDE", None)

    def tearDown(self):
        self.proc_patch.stop()
        self.tools_patch.stop()
        self.env.stop()
        self.tmp.cleanup()

    def repo(self, name: str, folder: str | None = None, default: str = "main", files: dict | None = None) -> Path:
        """A bare origin <name>.git with one commit on `default`, and a clone on a lane branch."""
        origin = self.base / "origins" / f"{name}.git"
        seed = self.base / "seed" / name
        seed.mkdir(parents=True)
        sh(seed, "git", "init", "-q", "-b", default)
        for rel, text in {"README.md": "demo\n", **(files or {})}.items():
            write(seed, rel, text, exe=rel.endswith(".sh"))
        sh(seed, "git", "add", "-A")
        sh(seed, "git", "commit", "-q", "-m", "chore: seed")
        origin.parent.mkdir(parents=True, exist_ok=True)
        sh(self.base, "git", "clone", "-q", "--bare", str(seed), str(origin))
        wt = self.base / "wt" / (folder or f"s1-lane-{name}")
        wt.parent.mkdir(parents=True, exist_ok=True)
        sh(self.base, "git", "clone", "-q", str(origin), str(wt))
        sh(wt, "git", "checkout", "-q", "-b", "feat/demo")
        return wt

    def meminfo(self, avail_mib: int) -> None:
        write(self.proc, "meminfo", f"MemTotal: 10000000 kB\nMemAvailable: {avail_mib * 1024} kB\n")

    def heavy_proc(self, pid: int, argv: list[str], rss_mib: int = 900) -> None:
        (self.proc / str(pid)).mkdir(parents=True)
        (self.proc / str(pid) / "cmdline").write_bytes("\x00".join(argv).encode() + b"\x00")
        write(self.proc, f"{pid}/status", f"Name: x\nVmRSS: {rss_mib * 1024} kB\n")

    def commit(self, wt: Path, rel: str, text: str, msg: str = "feat: demo change") -> None:
        write(wt, rel, text)
        sh(wt, "git", "add", "-A")
        sh(wt, "git", "commit", "-q", "-m", msg)

    def run_main(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            rc = lc.main([*args, "--workspace", str(self.ws), "--out-dir", str(self.base / "out")])
        return rc, out.getvalue()

    def run_json(self, *args: str) -> tuple[int, dict]:
        rc, out = self.run_main(*args, "--json")
        doc = json.loads(out)
        return rc, {(r["worktree"], r["check"]): r for r in doc["results"]}


class DetectTest(Base):
    def test_repo_from_origin_url_and_base_per_repo(self):
        root = self.repo("AA-Ecosys", default="master")
        app = self.repo("AA-Booking")
        self.assertEqual((lc.detect(root).repo, lc.detect(root).base), ("AA-Ecosys", "origin/master"))
        self.assertEqual((lc.detect(app).repo, lc.detect(app).base), ("AA-Booking", "origin/main"))

    def test_unknown_repo_and_missing_base_fail_the_detect_line(self):
        other = self.repo("Some-Tool")
        rc, res = self.run_json(str(other))
        self.assertEqual(rc, 1)
        self.assertEqual(res[(other.name, "detect")]["status"], "FAIL")
        self.assertIn("unknown repo Some-Tool", res[(other.name, "detect")]["reason"])
        wt = self.repo("AA-Website")
        sh(wt, "git", "update-ref", "-d", "refs/remotes/origin/main")
        self.assertIn("git fetch first", lc.detect(wt).error)
        self.assertIn("not a git checkout", lc.detect(self.base).error)


class FullRunTest(Base):
    def booking(self) -> Path:
        wt = self.repo("AA-Booking", files={"scripts/pre-push.sh": PREPUSH_OK, ".gitleaks.toml": "title = 'x'\n",
                                            ".github/workflows/ci.yml": CI_YML,
                                            ".github/scripts/migration_preflight.py": PREFLIGHT_STUB})
        self.commit(wt, "backend/app/service.py", "VALUE = 1\n")
        return wt

    def test_all_checks_pass_one_line_each_and_logs_are_written(self):
        wt = self.booking()
        rc, out = self.run_main(str(wt))
        self.assertEqual(rc, 0, out)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), len(lc.CHECKS) + 1, out)
        by_check = {ln.split()[2]: ln.split()[3] for ln in lines[:-1]}
        self.assertEqual(by_check, {"prepush": "PASS", "ci-parity": "SKIP", "gitleaks": "PASS", "change-guard": "PASS",
                                    "doc-impact": "PASS", "catalogue": "PASS", "migration-preflight": "SKIP",
                                    "base": "PASS"})
        self.assertIn("fast: pre-push: 4 ok, 0 failed", out, "the summary line, not the last stderr line")
        self.assertIn("no leak in 1 commit(s) (gitleaks 8.30.1)", out)
        self.assertTrue(lines[-1].startswith("lane_checks: 6 PASS, 0 FAIL, 0 WARN, 2 SKIP"))
        logs = self.base / "out" / wt.name
        for check in ("prepush", "gitleaks", "change-guard", "doc-impact", "catalogue"):
            self.assertTrue((logs / f"{check}.log").is_file(), check)
        prepush = (logs / "prepush.log").read_text()
        self.assertIn("AWS_PROFILE=unset AWS_CONFIG_FILE=/dev/null", prepush, "AWS is hidden from every check")
        self.assertIn(f"AA_GITLEAKS={self.gitleaks}", prepush, "pre-push scans with the same gitleaks")
        argv = (self.gitleaks.parent / "gitleaks-argv.log").read_text()
        self.assertIn("--log-opts=origin/main..HEAD", argv)
        self.assertIn("--config .gitleaks.toml", argv)
        self.assertIn("--redact", argv)

    def test_json_output_and_warn_does_not_fail(self):
        wt = self.booking()
        write(wt, "DOC_OPEN", "")
        rc, res = self.run_json(str(wt))
        self.assertEqual(rc, 0)
        self.assertEqual(res[(wt.name, "doc-impact")]["status"], "WARN")
        self.assertIn("docs/a.md", res[(wt.name, "doc-impact")]["reason"])
        self.assertTrue(res[(wt.name, "doc-impact")]["log"].endswith("doc-impact.log"))

    def test_an_open_required_doc_entry_fails_in_the_root_and_warns_in_an_app(self):
        root = self.repo("AA-Ecosys", default="master")
        app = self.booking()
        for wt in (root, app):
            write(wt, "REQ_OPEN", "")
            write(wt, "DOC_OPEN", "")
        rc, res = self.run_json(str(root), str(app), "--only", "doc-impact")
        self.assertEqual(rc, 1, res)
        r = res[(root.name, "doc-impact")]
        self.assertEqual(r["status"], "FAIL")
        self.assertIn("demo-route-control", r["reason"])
        self.assertIn("docs/architecture/demo-gateway.md", r["reason"])
        a = res[(app.name, "doc-impact")]
        self.assertEqual(a["status"], "WARN")
        self.assertIn("Docs-impact: <root PR link>", a["reason"])
        self.assertIn("--required", (self.base / "out" / root.name / "doc-impact.log").read_text())

    def test_a_migration_change_runs_the_preflight_with_the_ci_env_and_infra_tools(self):
        wt = self.booking()
        (self.ws / "infra" / "AA-CIS-Infra" / "db" / "migrations" / "booking").mkdir(parents=True)
        self.commit(wt, "migrations/031_demo_widgets.sql", "-- migrate: expand\nSELECT 1;\n")
        rc, res = self.run_json(str(wt), "--only", "migration-preflight")
        self.assertEqual(rc, 0, res)
        self.assertEqual(res[(wt.name, "migration-preflight")]["status"], "PASS")
        self.assertIn("031_demo_widgets.sql", res[(wt.name, "migration-preflight")]["reason"])
        argv = json.loads((wt / "preflight-argv.json").read_text())
        base = sh(wt, "git", "merge-base", "origin/main", "HEAD").strip()
        self.assertEqual(argv[:8], ["--app", "booking", "--migrations-dir", "migrations", "--readiness-file",
                                    "backend/app/db.py", "--base", base])
        infra = str(self.ws.resolve() / "infra" / "AA-CIS-Infra")
        self.assertEqual(argv[argv.index("--infra-tools") + 1], infra)
        self.assertEqual(argv[argv.index("--infra-copies") + 1], f"{infra}/db/migrations/booking")

    def test_preflight_env_falls_back_when_ci_yml_has_no_job(self):
        wt = self.repo("AA-Partner")
        self.assertEqual(lc.preflight_env(lc.detect(wt)), ("crm", "api/migrations", "api/app/db.py"))


class FailureTest(Base):
    def test_a_red_prepush_fails_with_its_failing_line_and_exit_1(self):
        wt = self.repo("AA-Partner", files={"scripts/pre-push.sh": PREPUSH_RED})
        self.commit(wt, "api/app/a.py", "A = 1\n")
        rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 1)
        r = res[(wt.name, "prepush")]
        self.assertEqual(r["status"], "FAIL")
        self.assertIn("FAIL ruff check: 2 findings; pre-push: 1 check(s) FAILED", r["reason"])
        self.assertNotIn("\x1b", r["reason"])

    def test_an_install_step_failure_is_run_once_more(self):
        wt = self.repo("AA-TripPlanner-Web", files={"scripts/pre-push.sh": PREPUSH_FLAKY_INSTALL})
        self.commit(wt, "frontend/a.ts", "export const a = 1;\n")
        rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 0, res)
        self.assertIn("run twice: install step", res[(wt.name, "prepush")]["reason"])
        log = (self.base / "out" / wt.name / "prepush.log").read_text()
        self.assertIn("ECONNRESET", log)
        self.assertIn("run 2", log)

    def test_a_gitleaks_finding_fails_and_says_rewrite(self):
        wt = self.repo("AA-Booking")
        self.commit(wt, "a.txt", "x\n", msg="feat: LEAKY demo")
        rc, res = self.run_json(str(wt), "--only", "gitleaks")
        self.assertEqual(rc, 1)
        self.assertIn("1 finding(s): rewrite the branch", res[(wt.name, "gitleaks")]["reason"])
        argv = (self.gitleaks.parent / "gitleaks-argv.log").read_text()
        self.assertNotIn("--config", argv, "no .gitleaks.toml: no --config")

    def test_no_commit_ahead_skips_gitleaks_and_no_binary_fails(self):
        wt = self.repo("AA-Booking")
        _, res = self.run_json(str(wt), "--only", "gitleaks")
        self.assertEqual(res[(wt.name, "gitleaks")]["status"], "SKIP")
        self.commit(wt, "a.txt", "x\n")
        write(self.tools, "tools/github/gitleaks_resolve.py",
              "import sys\nprint('no working gitleaks found', file=sys.stderr)\nsys.exit(1)\n")
        rc, res = self.run_json(str(wt), "--only", "gitleaks")
        self.assertEqual(rc, 1)
        self.assertIn("no working gitleaks", res[(wt.name, "gitleaks")]["reason"])

    def test_change_guard_blocks_in_app_repos_and_warns_elsewhere(self):
        app = self.repo("AA-CIS-App")
        infra = self.repo("AA-CIS-Infra")
        for wt in (app, infra):
            write(wt, "NEEDS_NOTE", "")
        rc, res = self.run_json(str(app), str(infra), "--only", "change-guard")
        self.assertEqual(rc, 1)
        self.assertEqual(res[(app.name, "change-guard")]["status"], "FAIL")
        self.assertEqual(res[(infra.name, "change-guard")]["status"], "WARN")
        self.assertIn("no-note (AA-9001)", res[(app.name, "change-guard")]["reason"])

    def test_an_unknown_check_name_is_refused(self):
        with self.assertRaises(SystemExit), redirect_stdout(io.StringIO()), \
                mock.patch("sys.stderr", new_callable=io.StringIO):
            lc.main(["/nowhere", "--only", "lint-everything"])


class CatalogueTest(Base):
    def test_app_worktree_is_linked_and_other_apps_come_from_origin_main(self):
        cis_main = self.repo("AA-CIS-App", folder="main-cis",
                             files={"frontend/app/widgets/page.tsx": "export default 1\n"})
        write(cis_main, "frontend/app/local-only/page.tsx", "uncommitted\n")
        (self.ws / "apps").mkdir()
        (self.ws / "apps" / "AA-CIS-App").symlink_to(cis_main, target_is_directory=True)
        lane = self.repo("AA-Booking", files={"backend/app/routers/demo.py": "x = 1\n"})
        infra = self.repo("AA-CIS-Infra")
        rc, res = self.run_json(str(lane), str(infra), "--only", "catalogue")
        self.assertEqual(rc, 0, res)
        self.assertEqual(res[(infra.name, "catalogue")]["status"], "SKIP")
        log = (self.base / "out" / "_catalogue.log").read_text()
        self.assertIn("seen apps/AA-Booking/backend/app/routers/demo.py", log)
        self.assertIn("seen apps/AA-CIS-App/frontend/app/widgets/page.tsx", log)
        self.assertNotIn("local-only", log, "a main checkout's working tree is never read")
        os.environ["SURFACE_DRIFT"] = "1"
        rc, res = self.run_json(str(lane), "--only", "catalogue")
        self.assertEqual(rc, 1)
        self.assertIn("surface drift", res[(lane.name, "catalogue")]["reason"])
        self.assertIn("origin/main not readable", res[(lane.name, "catalogue")]["reason"], "Partner / TP absent")


CATALOGUE_TEST_STUB = """import os, unittest
class T(unittest.TestCase):
    def test_committed_catalogue_passes(self):
        self.assertFalse(os.path.exists("docs/contracts/orphan.md"), "contract without an integration entry")
"""


class CatalogueRootTest(Base):
    """GRD-27 (S317 root #1375): on the root worktree the catalogue check also runs the tools/catalogue unittests and
    catalogue.py check, as the Catalogue workflow does on a root PR."""

    def root(self) -> Path:
        return self.repo("AA-Ecosys", default="master", files={
            "tools/catalogue/test_catalogue.py": CATALOGUE_TEST_STUB, "tools/catalogue/surface.py": SURFACE_STUB,
            "tools/catalogue/catalogue.py": "import sys\nprint('catalogue ok')\n"})

    def test_root_unittests_run_and_a_red_one_fails_the_check(self):
        root = self.root()
        rc, res = self.run_json(str(root), "--only", "catalogue")
        self.assertEqual(rc, 0, res)
        self.assertIn("tools/catalogue unittests + catalogue.py check PASS", res[(root.name, "catalogue")]["reason"])
        log = (self.base / "out" / root.name / "catalogue.log").read_text()
        self.assertIn("# --- tools/catalogue unittests (GRD-27) ---", log)
        self.commit(root, "docs/contracts/orphan.md", "# orphan\n")
        rc, res = self.run_json(str(root), "--only", "catalogue")
        self.assertEqual(rc, 1)
        self.assertEqual(res[(root.name, "catalogue")]["status"], "FAIL")
        self.assertIn("tools/catalogue unittests red", res[(root.name, "catalogue")]["reason"])

    def test_an_app_worktree_does_not_run_the_root_unittests(self):
        app = self.repo("AA-Booking", files={"tools/catalogue/test_catalogue.py": "raise SystemExit(1)\n"})
        rc, res = self.run_json(str(app), "--only", "catalogue")
        self.assertEqual(rc, 0, res)
        self.assertNotIn("unittests", res[(app.name, "catalogue")]["reason"])


CODE_HEALTH_STUB = """import os, shutil, sys
print("argv", " ".join(sys.argv[1:]))
print("ruff", shutil.which("ruff") or "missing")
if "--allow-missing-tools" in sys.argv:
    sys.exit(0)
if not shutil.which("ruff"):
    print("ruff is not installed"); sys.exit(2)
kinds = sys.argv[sys.argv.index("--kind") + 1]
if "typescript" in kinds and not os.path.exists("frontend/node_modules/eslint"):
    print("[typescript] frontend/node_modules is missing"); sys.exit(2)
if os.path.exists("COMPLEX"):
    print("[python] NEW api/x.py::handler complexity 13 > 10"); sys.exit(1)
print("python: 1 measured, limit 10, 0 over the limit (baseline 0)")
"""


class CodeHealthTest(Base):
    """GRD-29 (S317 l11 / l12): the CIS prepush line also runs code_health with the venv on PATH; typescript only when
    the diff touches frontend/ or the code-health files (S318 review: a backend lane has no frontend/node_modules)."""

    def cis(self, venv: bool = True) -> Path:
        wt = self.repo("AA-CIS-App", files={"scripts/pre-push.sh": PREPUSH_OK,
                                            ".github/scripts/code_health.py": CODE_HEALTH_STUB})
        if venv:
            write(wt, ".venv/bin/python", f"#!/bin/sh\nexec {sys.executable} \"$@\"\n", exe=True)
            write(wt, ".venv/bin/ruff", "#!/bin/sh\necho ruff 0.16.9\n", exe=True)
        self.commit(wt, "api/x.py", "X = 1\n")
        return wt

    def prepush(self, wt: Path) -> tuple[int, dict, str]:
        with mock.patch.dict(os.environ, {"PATH": "/usr/bin:/bin"}):
            rc, res = self.run_json(str(wt), "--only", "prepush")
        return rc, res, (self.base / "out" / wt.name / "code-health.log").read_text()

    def test_a_backend_diff_without_node_modules_runs_python_and_files_only(self):
        wt = self.cis()
        self.assertFalse((wt / "frontend" / "node_modules").exists())
        rc, res, log = self.prepush(wt)
        self.assertEqual(rc, 0, res)
        self.assertIn("code_health PASS", res[(wt.name, "prepush")]["reason"])
        self.assertIn("check --kind python,files --base origin/main", log)
        self.assertIn(f"ruff {wt}/.venv/bin/ruff", log)

    def test_a_frontend_diff_adds_typescript(self):
        wt = self.cis()
        write(wt, "frontend/node_modules/eslint/package.json", "{}\n")
        self.commit(wt, "frontend/app/page.tsx", "export const X = 1;\n")
        rc, res, log = self.prepush(wt)
        self.assertEqual(rc, 0, res)
        self.assertIn("check --kind python,files,typescript --base origin/main", log)

    def test_a_code_health_baseline_change_adds_typescript(self):
        wt = self.cis()
        write(wt, "frontend/node_modules/eslint/package.json", "{}\n")
        self.commit(wt, ".github/code-health-baseline.json", "{}\n")
        rc, res, log = self.prepush(wt)
        self.assertEqual(rc, 0, res)
        self.assertIn("--kind python,files,typescript", log)

    def test_a_frontend_diff_without_node_modules_fails_with_the_install_hint(self):
        wt = self.cis()
        self.commit(wt, "frontend/app/page.tsx", "export const X = 1;\n")
        rc, res, log = self.prepush(wt)
        self.assertEqual(rc, 1, res)
        reason = res[(wt.name, "prepush")]["reason"]
        self.assertIn("code_health typescript needs frontend/node_modules", reason)
        self.assertIn("npm ci", log)

    def test_a_new_complex_function_fails_the_prepush_line(self):
        wt = self.cis()
        write(wt, "COMPLEX", "1\n")
        with mock.patch.dict(os.environ, {"PATH": "/usr/bin:/bin"}):
            rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 1)
        reason = res[(wt.name, "prepush")]["reason"]
        self.assertIn("fast passed but code_health exit 1", reason)
        self.assertIn("[python] NEW api/x.py::handler", reason)

    def test_a_missing_ruff_fails_instead_of_passing(self):
        wt = self.cis(venv=False)
        with mock.patch.dict(os.environ, {"PATH": "/usr/bin:/bin"}):
            rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 1, res)
        self.assertIn("no .venv/ venv found", res[(wt.name, "prepush")]["reason"])

    def test_other_repos_run_no_code_health(self):
        wt = self.repo("AA-Booking", files={"scripts/pre-push.sh": PREPUSH_OK,
                                            ".github/scripts/code_health.py": "raise SystemExit(1)\n"})
        rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 0, res)
        self.assertFalse((self.base / "out" / wt.name / "code-health.log").exists())


class BaseCheckTest(Base):
    """GRD-32 (S317 l8 / l12): WARN when origin/<default> is behind the remote or the branch is behind it."""

    def test_current_base_passes(self):
        wt = self.repo("AA-Booking")
        self.commit(wt, "a.py", "A = 1\n")
        rc, res = self.run_json(str(wt), "--only", "base")
        self.assertEqual((rc, res[(wt.name, "base")]["status"]), (0, "PASS"), res)

    def advance_origin(self, name: str, wt: Path) -> None:
        other = self.base / "other" / name
        sh(self.base, "git", "clone", "-q", str(self.base / "origins" / f"{name}.git"), str(other))
        self.commit(other, "b.py", "B = 1\n", "feat: merged elsewhere")
        sh(other, "git", "push", "-q", "origin", "HEAD:main")

    def test_a_stale_local_base_and_a_branch_behind_warn_but_do_not_fail(self):
        wt = self.repo("AA-Booking")
        self.commit(wt, "a.py", "A = 1\n")
        self.advance_origin("AA-Booking", wt)
        rc, res = self.run_json(str(wt), "--only", "base")
        self.assertEqual(rc, 0, "warn only")
        r = res[(wt.name, "base")]
        self.assertEqual(r["status"], "WARN")
        self.assertIn("origin/main is ? commit(s) behind the remote: git fetch origin", r["reason"])
        sh(wt, "git", "fetch", "-q", "origin")
        rc, res = self.run_json(str(wt), "--only", "base")
        r = res[(wt.name, "base")]
        self.assertEqual(r["status"], "WARN")
        self.assertNotIn("behind the remote", r["reason"])
        self.assertIn("the branch is 1 commit(s) behind origin/main: git merge origin/main", r["reason"])
        sh(wt, "git", "merge", "-q", "--no-edit", "origin/main")
        rc, res = self.run_json(str(wt), "--only", "base")
        self.assertEqual(res[(wt.name, "base")]["status"], "PASS")

    def test_an_unreadable_remote_skips(self):
        wt = self.repo("AA-Booking")
        sh(wt, "git", "remote", "set-url", "origin", str(self.base / "gone" / "AA-Booking.git"))
        rc, res = self.run_json(str(wt), "--only", "base")
        self.assertEqual(res[(wt.name, "base")]["status"], "SKIP", res)


class HeavyTest(Base):
    def test_prepush_runs_one_at_a_time_across_worktrees(self):
        wts = [self.repo(name, files={"scripts/pre-push.sh": PREPUSH_OK})
               for name in ("AA-Booking", "AA-Partner", "AA-Website")]
        rc, out = self.run_main(*map(str, wts), "--only", "prepush,doc-impact")
        self.assertEqual(rc, 0, out)
        marks = [(kind, float(t)) for kind, t in (ln.split() for ln in self.times.read_text().splitlines())]
        self.assertEqual([k for k, _ in marks], ["start", "end"] * 3, "never two pre-push runs at once")
        starts, ends = [t for k, t in marks if k == "start"], [t for k, t in marks if k == "end"]
        self.assertTrue(all(starts[i + 1] >= ends[i] for i in range(2)))

    def test_low_memory_refuses_the_prepush_and_names_the_heavy_pids(self):
        self.assertTrue(lc.GUARD_CORE.is_file(), "the shell guard core sits next to this tool")
        wt = self.repo("AA-Booking", files={"scripts/pre-push.sh": PREPUSH_OK})
        self.meminfo(3000)
        for pid in (4101, 4102, 4103):
            self.heavy_proc(pid, ["python3", "-m", "pytest", "tests/unit"])
        rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 1)
        r = res[(wt.name, "prepush")]
        self.assertEqual(r["status"], "FAIL")
        self.assertIn("RAM-1: MemAvailable 3000 MiB", r["reason"])
        self.assertIn("pid 4101 pytest", r["reason"])
        self.assertFalse(self.times.exists(), "the pre-push never started")
        os.environ["GUARD_RAM_OVERRIDE"] = "1"
        hits = self.base / "guard-hits.log"
        with mock.patch.object(lc._guard_core(), "HITS_LOG", hits):
            rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual((rc, res[(wt.name, "prepush")]["status"]), (0, "PASS"))
        self.assertIn("RAM-1 override", hits.read_text(), "an override is logged like the hook's")

    def test_below_the_floor_refuses_with_no_heavy_process(self):
        wt = self.repo("AA-Booking", files={"scripts/pre-push.sh": PREPUSH_OK})
        self.meminfo(1500)
        rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 1)
        self.assertIn("heavy running: none", res[(wt.name, "prepush")]["reason"])

    def hold_lock(self, seconds: float) -> subprocess.Popen:
        lock = self.base / "out" / lc.HEAVY_LOCK
        lock.parent.mkdir(parents=True, exist_ok=True)
        code = ("import fcntl, sys, time\n"
                "fh = open(sys.argv[1], 'a+')\nfcntl.flock(fh, fcntl.LOCK_EX)\n"
                "fh.write('pid other-lane'); fh.flush()\nprint('held', flush=True)\ntime.sleep(float(sys.argv[2]))\n")
        holder = subprocess.Popen([sys.executable, "-c", code, str(lock), str(seconds)], stdout=subprocess.PIPE,
                                  text=True)
        self.assertEqual(holder.stdout.readline().strip(), "held")
        self.addCleanup(holder.stdout.close)
        self.addCleanup(holder.wait)
        return holder

    def test_a_second_lane_checks_process_waits_for_the_heavy_lock(self):
        wt = self.repo("AA-Booking", files={"scripts/pre-push.sh": PREPUSH_OK})
        self.hold_lock(1.5)
        with mock.patch.object(lc, "HEAVY_LOCK_POLL_S", 0.1):
            rc, res = self.run_json(str(wt), "--only", "prepush")
        self.assertEqual(rc, 0, res)
        self.assertIn("waited", res[(wt.name, "prepush")]["reason"])

    def test_a_lock_held_past_the_limit_fails_without_running(self):
        wt = self.repo("AA-Booking", files={"scripts/pre-push.sh": PREPUSH_OK})
        holder = self.hold_lock(5)
        with mock.patch.object(lc, "HEAVY_LOCK_POLL_S", 0.1), mock.patch.object(lc, "PREPUSH_TIMEOUT_S", 0.4):
            rc, res = self.run_json(str(wt), "--only", "prepush")
        holder.kill()
        self.assertEqual(rc, 1)
        self.assertIn("another lane_checks heavy check", res[(wt.name, "prepush")]["reason"])
        self.assertIn("pid other-lane", res[(wt.name, "prepush")]["reason"])
        self.assertFalse(self.times.exists())

    def test_cis_integration_flag_reaches_only_the_cis_prepush(self):
        cis = self.repo("AA-CIS-App", files={"scripts/pre-push.sh": PREPUSH_OK})
        web = self.repo("AA-Website", files={"scripts/pre-push.sh": PREPUSH_OK})
        rc, _ = self.run_main(str(cis), str(web), "--only", "prepush", "--integration")
        self.assertEqual(rc, 0)
        out = self.base / "out" / cis.name
        self.assertIn("args: --integration", (out / "prepush-integration.log").read_text())
        self.assertIn("args: \n", (out / "prepush.log").read_text(), "the fast mode runs as well")
        self.assertIn("args: \n", (self.base / "out" / web.name / "prepush.log").read_text())

    def test_cis_integration_does_not_hide_a_red_fast_check(self):
        # S323 (AA-1311): --integration passed, the fast mode never ran, and flake8 was red only at the push
        wt = self.repo("AA-CIS-App", files={"scripts/pre-push.sh": PREPUSH_OK})
        for red in ("", "--integration"):
            script = ("#!/usr/bin/env bash\n"
                      f'if [ "$*" = "{red}" ]; then echo "    FAIL  0.2s  flake8"; exit 1; fi\n'
                      'echo "pre-push: all checks passed"\n')
            write(wt, "scripts/pre-push.sh", script)
            rc, res = self.run_json(str(wt), "--only", "prepush", "--integration")
            self.assertEqual(rc, 1, red)
            self.assertEqual(res[(wt.name, "prepush")]["status"], "FAIL", red)
            self.assertIn("flake8", res[(wt.name, "prepush")]["reason"], red)


# --- ci-parity (lane_parity.py, S315 lessons) ---------------------------------------------------------------------

FAKE_NODE = """#!/bin/sh
echo "node $* @ $(pwd)" >> "$PARITY_LOG"
case "$*" in *red*) echo "not ok 1 - red demo"; exit 1 ;; esac
echo "ok 1"
"""

FAKE_PY = """#!/usr/bin/env python3
import json, os, sys
keys = ("ENVIRONMENT", "DEMO_FLAG", "DATABASE_URL", "DEMO_DB_PORT", "PYTHONDONTWRITEBYTECODE", "DEMO_ADMIN_DSN",
        "AA_ECOSYS_ROOT")
with open(os.environ["PARITY_LOG"], "a") as fh:
    fh.write("py " + json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd(),
                                 "env": {k: os.environ.get(k) for k in keys}}) + "\\n")
if os.environ.get("PARITY_PRINT") and "pytest" in sys.argv:
    print(os.environ["PARITY_PRINT"])
sys.exit(1 if any("red" in a for a in sys.argv) else 0)
"""

PARITY_WORKFLOW = """jobs:
  frontend-lint:
    runs-on: ubuntu-latest
    defaults:
      run:
        working-directory: web
    steps:
      - name: Kit lint rules
        run: node --test --no-warnings lib/alpha.test.mjs
      # node --test lib/commented.test.mjs is a comment, never run
      - name: Two lines
        working-directory: .
        run: |
          node tools/self-check.mjs
          node --test lib/beta.test.mjs lib/gamma.test.mjs
  frontend-build:
    steps:
      - name: Same command again (CI runs it in two jobs)
        run: node --test --no-warnings lib/alpha.test.mjs
"""

PARITY_CONFIG = {
    "repos": {
        "AA-CIS-App": {
            "python": ["venv/bin/python"],
            "env_from_prepush": "UNIT_ENV",
            "suites": [
                {"id": "node-tests", "kind": "node-workflow-tests", "when_changed": ["web/"],
                 "workflows": [".github/workflows/ci.yml"], "default_cwd": "web"},
                {"id": "frontend-readers", "kind": "pytest-files", "when_changed": ["web/"], "cwd": ".",
                 "glob": "tests/unit/test_*.py", "match": "web/"},
                {"id": "route-integration", "kind": "route-integration", "route_files": "^api/routers/.+\\.py$",
                 "cwd": ".", "glob": "tests/integration/test_*.py", "min_segments": 2, "max_files": 1,
                 "postgres": {"user": "demo", "database": "demo_db", "port_env": "DEMO_DB_PORT",
                              "env": {"DATABASE_URL": "postgresql://{user}@127.0.0.1:{port}/{database}"}}},
            ],
        },
        "AA-Booking": {
            "python": ["backend/venv/bin/python"],
            "env": {"ENVIRONMENT": "test"},
            "suites": [
                {"id": "repo-wide-scanners", "kind": "pytest-files",
                 "when_changed": ["backend/", "frontend/", "migrations/", ".github/"], "cwd": "backend",
                 "glob": "tests/unit/test_*.py", "match": "\\.rglob\\(", "always": ["tests/unit/test_named.py"]},
                {"id": "layout-fixtures", "kind": "layout-fixtures", "when_changed": ["frontend/"],
                 "fixtures": "frontend/e2e/layout/fixtures.ts",
                 "call": "\\bbkGet\\s*(?:<[^()]*?>)?\\s*\\(\\s*[\"'`]([^\"'`]+)[\"'`]"},
                {"id": "auth-full-integration", "kind": "full-integration",
                 "when_changed_re": ["^backend/app/auth/", "^backend/app/(.+/)?[^/]*(role|capabilit)[^/]*\\.py$"],
                 "cwd": "backend", "paths": ["tests/integration"], "no_skips": True,
                 "setup": [["{python}", "-m", "tests.integration.bootstrap_roles",
                            "postgresql://postgres@127.0.0.1:{port}/{database}"]],
                 "postgres": {"user": "postgres", "database": "demo_ci", "port_env": "DEMO_DB_PORT",
                              "env": {"DEMO_ADMIN_DSN": "postgresql://demo_admin@127.0.0.1:{port}/{database}",
                                      "AA_ECOSYS_ROOT": "{aa_root}"}}},
            ],
        },
    }
}

CIS_PREPUSH = """#!/usr/bin/env bash
UNIT_ENV=(ENVIRONMENT=test
  DEMO_FLAG=on)
echo "pre-push: ok"
"""

ROUTER = """from fastapi import APIRouter
router = APIRouter(prefix="/admin/widgets",
                   tags=["demo"])
other = APIRouter()

@router.get("", response_model=dict)
async def list_widgets(): ...

@router.put("/{widget_id}/colour")
async def paint(widget_id: str): ...

@other.get("/health")
async def health(): ...
"""


class ParityTest(Base):
    def setUp(self):
        super().setUp()
        cfg = self.base / "lane_parity.json"
        cfg.write_text(json.dumps(PARITY_CONFIG), encoding="utf-8")
        self.cfg_patch = mock.patch.object(lc.lane_parity, "CONFIG", cfg)
        self.cfg_patch.start()
        write(self.base / "bin", "node", FAKE_NODE, exe=True)
        self.plog = self.base / "parity.log"
        os.environ.pop("VIRTUAL_ENV", None)
        os.environ.pop("DEMO_DB_PORT", None)
        os.environ.update({"PARITY_LOG": str(self.plog), "PATH": f"{self.base / 'bin'}:{os.environ['PATH']}"})

    def tearDown(self):
        self.cfg_patch.stop()
        super().tearDown()

    def calls(self, kind: str) -> list:
        lines = self.plog.read_text().splitlines() if self.plog.exists() else []
        return [ln[len(kind) + 1:] if kind == "node" else json.loads(ln[3:]) for ln in lines
                if ln.startswith(kind + " ")]

    def cis(self, extra: dict | None = None) -> Path:
        files = {".github/workflows/ci.yml": PARITY_WORKFLOW, "scripts/pre-push.sh": CIS_PREPUSH,
                 "tests/unit/test_reads_web.py": "SRC = 'web/app/page.tsx'\n",
                 "tests/unit/test_other.py": "X = 1\n", "api/routers/widgets.py": ROUTER,
                 "tests/integration/test_widgets_pg.py": "URL = '/admin/widgets'\n",
                 "tests/integration/test_widgets_colour_pg.py": "URL = '/admin/widgets/w1/colour'\n",
                 "tests/integration/test_health_pg.py": "URL = '/health' + '/admin/widgetsX'\n", **(extra or {})}
        wt = self.repo("AA-CIS-App", files=files)
        write(wt, "venv/bin/python", FAKE_PY, exe=True)  # untracked: not part of the diff
        return wt

    def parity(self, wt: Path, *args: str) -> dict:
        rc, res = self.run_json(str(wt), "--only", "ci-parity", *args)
        return {"rc": rc, **res[(wt.name, "ci-parity")]}

    def test_node_commands_follow_the_workflow_working_directory_and_skip_duplicates(self):
        wt = self.cis()
        cmds = lc.lane_parity.node_commands(wt, PARITY_CONFIG["repos"]["AA-CIS-App"]["suites"][0])
        self.assertEqual(cmds, [("web", "node --test --no-warnings lib/alpha.test.mjs"),
                                (".", "node --test lib/beta.test.mjs lib/gamma.test.mjs")])

    def test_a_unit_test_that_joins_the_path_part_by_part_is_picked(self):
        """S326, CIS #2022: test_aa977 reads REPO / "frontend" / "app" / ... and ran only in CI."""
        wt = self.cis()
        self.commit(wt, "tests/unit/test_joined.py", 'T = (REPO / "web" / "app" / "page.tsx").read_text()\n')
        self.commit(wt, "web/app/page.tsx", "export default 1;\n")
        self.parity(wt)
        self.assertIn("tests/unit/test_joined.py", self.calls("py")[0]["argv"])

    def test_a_frontend_change_runs_the_ci_node_tests_and_the_unit_tests_that_read_frontend(self):
        wt = self.cis()
        self.commit(wt, "web/app/page.tsx", "export default 1;\n")
        r = self.parity(wt)
        self.assertEqual((r["rc"], r["status"]), (0, "PASS"), r)
        self.assertIn("node-tests PASS (2 command(s))", r["reason"])
        self.assertIn("frontend-readers PASS (1 file(s))", r["reason"])
        self.assertNotIn("route-integration", r["reason"], "no router changed: the suite stays silent")
        node = self.calls("node")
        self.assertEqual(len(node), 2)
        self.assertTrue(node[0].endswith(f"@ {wt / 'web'}"), node)
        py = self.calls("py")[0]
        self.assertIn("tests/unit/test_reads_web.py", py["argv"])
        self.assertNotIn("tests/unit/test_other.py", py["argv"])
        self.assertEqual((py["env"]["ENVIRONMENT"], py["env"]["DEMO_FLAG"]), ("test", "on"),
                         "the unit env is read from the pre-push UNIT_ENV array")

    def test_a_red_node_test_fails_and_names_the_file(self):
        wt = self.cis({".github/workflows/ci.yml": PARITY_WORKFLOW.replace("gamma", "red")})
        self.commit(wt, "web/lib/x.ts", "export const x = 1;\n")
        r = self.parity(wt)
        self.assertEqual((r["rc"], r["status"]), (1, "FAIL"), r)
        self.assertIn("1/2 command(s) red: lib/beta.test.mjs lib/red.test.mjs", r["reason"])
        self.assertIn("not ok 1 - red demo", Path(r["log"]).read_text())

    def test_a_backend_only_change_skips_the_frontend_suites(self):
        wt = self.cis()
        self.commit(wt, "api/core/thing.py", "X = 2\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "SKIP", r)
        self.assertFalse(self.plog.exists())

    def test_narrow_picks_tests_naming_a_changed_file_or_a_folder_above_it(self):
        covers = lc.lane_parity.covers
        self.assertTrue(covers(["web/"], ["web/app/a.tsx"]))
        self.assertTrue(covers(["web/."], ["web/app/a.tsx"]))
        self.assertTrue(covers(["web/lib", "web/lib/other.ts"], ["web/lib/x.ts"]))
        self.assertTrue(covers(["web/lib/x.ts"], ["web/lib/x.ts"]))
        self.assertFalse(covers(["web/lib/rbac.ts", "web/libs"], ["web/lib/x.ts"]))
        wt = self.cis({"tests/unit/test_reads_other.py": "SRC = 'web/lib/rbac.ts'\n"})
        self.commit(wt, "web/app/page.tsx", "export default 2;\n")
        cfg = json.loads(lc.lane_parity.CONFIG.read_text())
        cfg["repos"]["AA-CIS-App"]["suites"][1]["narrow"] = "web/[^\\s\"'`)*?\\[{,]*"
        lc.lane_parity.CONFIG.write_text(json.dumps(cfg))
        r = self.parity(wt)
        self.assertEqual(r["status"], "PASS", r)
        argv = self.calls("py")[0]["argv"]
        self.assertIn("tests/unit/test_reads_web.py", argv)
        self.assertNotIn("tests/unit/test_reads_other.py", argv, "names only a file the diff did not change")

    def test_routes_of_joins_the_prefix_and_cuts_path_parameters(self):
        self.assertEqual(lc.lane_parity.routes_of(ROUTER, 2), {"/admin/widgets"})
        self.assertEqual(lc.lane_parity.routes_of(ROUTER, 1), {"/admin/widgets", "/health"})

    def test_a_changed_router_finds_integration_files_naming_its_routes(self):
        wt = self.cis()
        self.commit(wt, "api/routers/widgets.py", ROUTER + "\nEXTRA = 1\n")
        r = self.parity(wt)
        self.assertEqual((r["rc"], r["status"]), (0, "WARN"), r)
        self.assertIn("2 file(s) name /admin/widgets: re-run with --integration", r["reason"])
        log = Path(r["log"]).read_text()
        self.assertIn("test_widgets_colour_pg.py", log)
        self.assertNotIn("test_health_pg.py", log.split("# integration files naming one:")[1].splitlines()[0],
                         "'/admin/widgetsX' is another route; '/health' has one segment")

    def test_integration_runs_on_the_configured_port_and_respects_the_cap(self):
        wt = self.cis()
        self.commit(wt, "api/routers/widgets.py", ROUTER + "\nEXTRA = 1\n")
        os.environ["DEMO_DB_PORT"] = "6543"
        r = self.parity(wt, "--integration")
        self.assertEqual(r["status"], "WARN", r)
        self.assertIn("1 more over the cap of 1 not run", r["reason"])
        py = self.calls("py")[-1]
        self.assertEqual(py["env"]["DATABASE_URL"], "postgresql://demo@127.0.0.1:6543/demo_db")
        self.assertEqual(len([a for a in py["argv"] if a.startswith("tests/integration/")]), 1)
        os.environ["DEMO_DB_PORT"] = "5432"
        r = self.parity(wt, "--integration")
        self.assertEqual(r["status"], "FAIL")
        self.assertIn("DEMO_DB_PORT=5432", r["reason"])

    def booking(self) -> Path:
        files = {"backend/tests/unit/test_scan.py": "import pathlib\nFILES = pathlib.Path('app').rglob('*.py')\n",
                 "backend/tests/unit/test_named.py": "X = 1\n", "backend/tests/unit/test_plain.py": "Y = 1\n",
                 "frontend/e2e/layout/fixtures.ts": 'if (p === "trip-cases") return ok(CASES);\n'}
        wt = self.repo("AA-Booking", files=files)
        write(wt, "backend/venv/bin/python", FAKE_PY, exe=True)
        return wt

    def test_booking_backend_change_always_runs_the_repo_wide_scanners(self):
        wt = self.booking()
        self.commit(wt, "backend/app/policy.py", "QUESTION = 'demo'\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "PASS", r)
        py = self.calls("py")[0]
        self.assertEqual(sorted(py["argv"][-2:]), ["tests/unit/test_named.py", "tests/unit/test_scan.py"])
        self.assertEqual(py["cwd"], str(wt / "backend"))
        self.assertEqual(py["env"]["ENVIRONMENT"], "test")

    def test_a_frontend_only_booking_change_still_runs_the_scanners_that_read_frontend(self):
        wt = self.booking()
        self.commit(wt, "frontend/app/demo/page.tsx", "export default function Page() { return null; }\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "PASS", r)
        self.assertEqual(sorted(self.calls("py")[0]["argv"][-2:]), ["tests/unit/test_named.py", "tests/unit/test_scan.py"])

    def test_an_auth_change_without_integration_fails_and_names_the_flag(self):
        # GRD-24 (S316 l3, AA-1451): integration tests the lane did not touch went red in CI
        wt = self.booking()
        self.commit(wt, "backend/app/auth/staff.py", "APPROVER_ROLES = ('admin',)\n")
        r = self.parity(wt)
        self.assertEqual((r["rc"], r["status"]), (1, "FAIL"), r)
        self.assertIn("backend/app/auth/staff.py changed: re-run lane_checks with --integration", r["reason"])
        self.assertIn("repo-wide-scanners PASS", r["reason"])

    def test_a_role_file_with_integration_runs_the_bootstrap_then_the_whole_suite(self):
        wt = self.booking()
        write(wt, "backend/tests/integration/test_demo_pg.py", "X = 1\n")
        self.commit(wt, "backend/app/role_tabs.py", "TABS = {'admin': ['all']}\n")
        os.environ["DEMO_DB_PORT"] = "6544"
        r = self.parity(wt, "--integration")
        self.assertEqual(r["status"], "PASS", r)
        self.assertIn("auth-full-integration PASS", r["reason"])
        setup, suite = [c for c in self.calls("py") if c["cwd"] == str(wt / "backend")][-2:]
        self.assertEqual(setup["argv"], ["-m", "tests.integration.bootstrap_roles",
                                         "postgresql://postgres@127.0.0.1:6544/demo_ci"])
        self.assertEqual(suite["argv"][-2:], ["-rs", "tests/integration"])
        self.assertEqual(suite["env"]["DEMO_ADMIN_DSN"], "postgresql://demo_admin@127.0.0.1:6544/demo_ci")
        self.assertEqual(suite["env"]["AA_ECOSYS_ROOT"], str(lc.lane_parity.AA_ROOT))

    def test_a_skipped_integration_test_fails_the_full_suite(self):
        wt = self.booking()
        write(wt, "backend/tests/integration/test_demo_pg.py", "X = 1\n")
        self.commit(wt, "backend/app/auth/staff.py", "APPROVER_ROLES = ('admin',)\n")
        os.environ.update({"DEMO_DB_PORT": "6544", "PARITY_PRINT": "40 passed, 2 skipped in 3.1s"})
        try:
            r = self.parity(wt, "--integration")
        finally:
            os.environ.pop("PARITY_PRINT", None)
        self.assertEqual(r["status"], "FAIL", r)
        self.assertIn("2 integration test(s) skipped", r["reason"])

    def test_a_plain_backend_change_does_not_run_the_full_suite(self):
        wt = self.booking()
        self.commit(wt, "backend/app/policy.py", "QUESTION = 'demo'\n")
        r = self.parity(wt)
        self.assertNotIn("auth-full-integration", r["reason"])

    def test_the_committed_full_suites_cover_the_auth_and_role_files(self):
        real = lc.lane_parity.load_config(HERE / "lane_parity.json")
        cases = {"AA-Booking": (["backend/app/auth/staff.py", "backend/app/role_tabs.py", "backend/app/routers/staff_roles.py",
                                 "backend/app/auth/custom_roles.py"], ["backend/app/policy.py", "frontend/lib/rbac.ts"]),
                 "AA-Partner": (["api/app/auth/route_guard.py", "api/app/permissions.py", "api/app/mail_roles.py"],
                                ["api/app/main.py", "web/lib/roles.ts"])}
        for repo, (hit, miss) in cases.items():
            suite = next(x for x in real["repos"][repo]["suites"] if x["kind"] == "full-integration")
            pats = [re.compile(p) for p in suite["when_changed_re"]]
            for f in hit:
                self.assertTrue(any(p.search(f) for p in pats), f)
            for f in miss:
                self.assertFalse(any(p.search(f) for p in pats), f)
            self.assertTrue(suite["no_skips"])
            self.assertEqual(suite["paths"], ["tests/integration"])

    def test_the_committed_booking_scanner_scope_covers_every_tree_the_scanners_read(self):
        real = lc.lane_parity.load_config(HERE / "lane_parity.json")
        suite = next(s for s in real["repos"]["AA-Booking"]["suites"] if s["id"] == "repo-wide-scanners")
        for tree in ("backend/", "frontend/", "migrations/", ".github/"):
            self.assertIn(tree, suite["when_changed"])

    def test_a_new_page_get_path_needs_a_layout_mock_answer(self):
        wt = self.booking()
        self.commit(wt, "frontend/lib/api/tabs.ts",
                    'export const a = () => bkGet<Tabs>("role-tabs");\n'
                    "export const b = (id: string) => bkGet<Case>(`trip-cases/${id}`);\n")
        r = self.parity(wt)
        self.assertEqual((r["rc"], r["status"]), (1, "FAIL"), r)
        self.assertIn("for: role-tabs", r["reason"])
        self.assertNotIn("trip-cases", r["reason"].split("for:")[1])
        self.commit(wt, "frontend/e2e/layout/fixtures.ts",
                    'if (p === "trip-cases") return ok(CASES);\nif (p === "role-tabs") return ok(TABS);\n')
        r = self.parity(wt)
        self.assertEqual(r["status"], "PASS", r)
        self.assertIn("2 new GET path(s) answered", r["reason"])

    def test_a_repo_without_suites_skips_and_the_committed_config_is_valid(self):
        wt = self.repo("AA-Website")
        self.commit(wt, "site/index.html", "<p>demo</p>\n")
        self.assertEqual(self.parity(wt)["status"], "SKIP")
        real = lc.lane_parity.load_config(HERE / "lane_parity.json")
        self.assertTrue(set(real["repos"]) <= set(lc.KNOWN_REPOS))
        bad = self.base / "bad.json"
        bad.write_text(json.dumps({"repos": {"AA-Booking": {"suites": [{"id": "x", "kind": "nope"}]}}}))
        with self.assertRaisesRegex(ValueError, "unknown kind 'nope'"):
            lc.lane_parity.load_config(bad)



IMPORTERS_CONFIG = {"repos": {"AA-CIS-App": {"python": ["venv/bin/python"], "suites": [
    {"id": "importers", "kind": "importers", "cwd": ".", "test_roots": ["tests/"],
     "unit_glob": "tests/unit/**/test_*.py", "integration_glob": "tests/integration/**/test_*.py", "max_files": 2,
     "postgres": {"user": "demo", "database": "demo_db", "port_env": "DEMO_DB_PORT",
                  "env": {"DATABASE_URL": "postgresql://{user}@127.0.0.1:{port}/{database}"}}},
    {"id": "clock-lint", "kind": "clock-lint", "when_changed": ["web/"], "test_re": "\\.(test|spec)\\.[cm]?[jt]sx?$"}]}}}

PINNED_TEST = """import { vi } from "vitest";
vi.setSystemTime(new Date("2026-12-01T10:00:00Z"));
const due = "2026-12-20T10:00:00Z";
const now = Date.now();
"""
BOMB_TEST = """const due = "2026-12-20T10:00:00Z";
test("card E is still open", () => {
  expect(new Date(due).getTime() > Date.now()).toBe(true);
});
"""


class ImportersClockTest(Base):
    """GRD-30 (S317 l11, S229) and GRD-31 (S317 offlinePwa card E, S288) ci-parity suites."""

    def setUp(self):
        super().setUp()
        cfg = self.base / "lane_parity.json"
        cfg.write_text(json.dumps(IMPORTERS_CONFIG), encoding="utf-8")
        self.cfg_patch = mock.patch.object(lc.lane_parity, "CONFIG", cfg)
        self.cfg_patch.start()
        self.plog = self.base / "parity.log"
        os.environ.pop("VIRTUAL_ENV", None)
        os.environ.update({"PARITY_LOG": str(self.plog), "DEMO_DB_PORT": "6544"})

    def tearDown(self):
        self.cfg_patch.stop()
        super().tearDown()

    def cis(self) -> Path:
        wt = self.repo("AA-CIS-App", files={
            "tests/integration/test_counts_pg.py": "def _card(x):\n    return x\n\ndef test_counts():\n    pass\n",
            "tests/integration/test_today_pg.py": "import test_counts_pg as t1\n\ndef test_today():\n    t1._card(1)\n",
            "tests/unit/helpers.py": "def make():\n    return 1\n",
            "tests/unit/test_a.py": "from tests.unit.helpers import make\n",
            "tests/unit/test_b.py": "from tests.unit import (\n    other,\n    helpers,\n)\n",
            "tests/unit/test_c.py": "import tests.unit.helpers_more\n",
            "api/scoring.py": "def judge(units, sources):\n    return 1\n\ndef keep():\n    return 2\n",
            "tests/unit/test_judge.py": "from api.scoring import judge\n",
            "tests/unit/test_keep.py": "from api.scoring import keep\n"})
        write(wt, "venv/bin/python", FAKE_PY, exe=True)
        return wt

    def pytest_calls(self) -> list[list[str]]:
        lines = self.plog.read_text().splitlines() if self.plog.exists() else []
        return [json.loads(ln[3:])["argv"] for ln in lines if ln.startswith("py ")]

    def parity(self, wt: Path, *args: str) -> dict:
        rc, res = self.run_json(str(wt), "--only", "ci-parity", *args)
        return {"rc": rc, **res[(wt.name, "ci-parity")]}

    def test_a_removed_test_helper_runs_the_integration_file_still_using_it(self):
        wt = self.cis()
        self.commit(wt, "tests/integration/test_counts_pg.py", "def test_counts():\n    pass\n")
        r = self.parity(wt)
        self.assertEqual((r["rc"], r["status"]), (1, "FAIL"), r)
        self.assertIn("1 integration file(s) import tests/integration/test_counts_pg.py", r["reason"])
        self.assertIn("--integration (GRD-30)", r["reason"])
        r = self.parity(wt, "--integration")
        self.assertEqual(r["status"], "PASS", r)
        self.assertEqual(self.pytest_calls()[-1][-1], "tests/integration/test_today_pg.py")

    def test_a_changed_helper_runs_every_importer_form_and_the_cap_warns(self):
        wt = self.cis()
        self.commit(wt, "tests/unit/helpers.py", "def make():\n    return 2\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "PASS", r)
        self.assertEqual(self.pytest_calls()[-1][-2:], ["tests/unit/test_a.py", "tests/unit/test_b.py"])
        self.assertNotIn("tests/unit/test_c.py", self.pytest_calls()[-1], "helpers_more is another module")
        write(wt, "tests/unit/test_d.py", "from tests.unit.helpers import make\n")
        sh(wt, "git", "add", "-A")
        sh(wt, "git", "commit", "-q", "-m", "test: one more importer")
        self.commit(wt, "tests/unit/helpers.py", "def make():\n    return 3\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "PASS", "test_d.py is a changed file of the lane: its pre-push runs it")

    def test_an_app_signature_change_runs_the_tests_naming_the_function(self):
        wt = self.cis()
        self.commit(wt, "api/scoring.py", "def judge(units, sources: dict):\n    return 1\n\ndef keep():\n    return 2\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "PASS", r)
        self.assertEqual(self.pytest_calls()[-1][-1], "tests/unit/test_judge.py")
        self.assertNotIn("tests/unit/test_keep.py", self.pytest_calls()[-1])

    def test_an_app_change_without_a_def_change_skips(self):
        wt = self.cis()
        self.commit(wt, "api/scoring.py", "def judge(units, sources):\n    return 5\n\ndef keep():\n    return 2\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "SKIP", r)
        self.assertEqual(self.pytest_calls(), [])

    def test_a_red_importer_fails(self):
        wt = self.cis()
        write(wt, "tests/unit/test_0red.py", "from tests.unit.helpers import make\n")
        sh(wt, "git", "add", "-A")
        sh(wt, "git", "commit", "-q", "-m", "test: seed")
        sh(wt, "git", "update-ref", "refs/remotes/origin/main", "HEAD")
        self.commit(wt, "tests/unit/helpers.py", "def make():\n    return 9\n")
        r = self.parity(wt)
        self.assertEqual(r["status"], "FAIL", r)
        self.assertIn("unit file(s) importing tests/unit/helpers.py", r["reason"])

    def test_clock_lint_fails_a_time_bomb_and_passes_a_pinned_clock(self):
        wt = self.cis()
        self.commit(wt, "web/tests/cards.test.ts", BOMB_TEST)
        r = self.parity(wt)
        self.assertEqual((r["rc"], r["status"]), (1, "FAIL"), r)
        self.assertIn("web/tests/cards.test.ts:3", r["reason"])
        self.commit(wt, "web/tests/cards.test.ts", PINNED_TEST)
        self.assertEqual(self.parity(wt)["status"], "PASS")
        self.commit(wt, "web/tests/cards.test.ts", "// real-clock-ok: measures a duration\n" + BOMB_TEST)
        self.assertEqual(self.parity(wt)["status"], "PASS")

    def test_clock_findings_rules(self):
        f = lc.lane_parity.clock_findings
        self.assertEqual(f("const t = Date.now();\n"), 0, "no fixed date: nothing to drift from")
        self.assertEqual(f("const d = new Date('2026-01-02');\nconst n = new Date();\n"), 2)
        self.assertEqual(f("const d = Date.UTC(2026, 0, 2);\nconst n = Date.now();\n"), 2)
        self.assertEqual(f("const d = '2026-01-02';\nconst n = new Date(d);\n"), 0, "new Date(x) is no clock read")
        self.assertEqual(f("vi.useFakeTimers();\nconst d = '2026-01-02';\nDate.now();\n"), 0)

    def test_the_committed_config_has_both_suites_for_every_app(self):
        cfg = lc.lane_parity.load_config(Path(lc.__file__).with_name("lane_parity.json"))  # CONFIG is patched here
        kinds = {repo: {s["kind"] for s in e["suites"]} for repo, e in cfg["repos"].items()}
        for repo in ("AA-CIS-App", "AA-Booking", "AA-Partner"):
            self.assertIn("importers", kinds[repo], repo)
        for repo in ("AA-CIS-App", "AA-Booking", "AA-Partner", "AA-TripPlanner-Web"):
            self.assertIn("clock-lint", kinds[repo], repo)
        partner = next(s for s in cfg["repos"]["AA-Partner"]["suites"] if s["kind"] == "clock-lint")
        self.assertIn("web/", partner["when_changed"])
        self.assertTrue(re.search(partner["test_re"], "web/tests/offlinePwa.test.ts"))

if __name__ == "__main__":
    unittest.main()
