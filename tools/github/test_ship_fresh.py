"""Tests for ship_fresh.py (GRD-25, S316 lessons): a PR whose dependency merged after its last CI gets the base merged
in before the gate. Offline: every gh call is scripted.

Run: python -m unittest discover -s tools/github -p 'test_ship_fresh.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import threading
import unittest
from types import SimpleNamespace
from unittest import mock

import ship_common
import ship_fresh
import ship_merge
import ship_wave
from ship_common import Result, ShipError
from ship_fakes import FakeRunner, check, pr, run_row

ORG = ship_common.ORG
HEAD = "a" * 40
NEW = "b" * 40


def js(obj) -> Result:
    return Result(0, json.dumps(obj))


def compare(*commits: tuple[str, str], files: list[str] | None = None) -> Result:
    return js({"commits": [{"sha": sha, "date": date} for sha, date in commits], "files": files or []})


EPOCH_10H = ship_fresh._epoch("2026-11-01T10:00:00Z")


class LastCiTest(unittest.TestCase):
    def test_oldest_latest_pull_request_run_per_workflow(self):
        runs = [run_row("CI", created="2026-11-01T10:00:00Z"),
                run_row("CI", created="2026-11-01T11:00:00Z"),  # a newer pull_request run of CI replaces the first
                run_row("Docs lint", created="2026-11-01T10:30:00Z"),
                run_row("Deploy", event="push", created="2026-11-01T09:00:00Z")]  # not a PR event: ignored
        self.assertEqual(ship_fresh.last_ci_epoch(runs), ship_fresh._epoch("2026-11-01T10:30:00Z"))

    def test_no_pull_request_run_is_none(self):
        self.assertIsNone(ship_fresh.last_ci_epoch([]))
        self.assertIsNone(ship_fresh.last_ci_epoch([run_row("Deploy", event="push")]))


class StaleTest(unittest.TestCase):
    def test_only_dependency_paths_of_late_commits_count(self):
        r = (FakeRunner()
             .on(("gh", "api", f"repos/{ORG}/AA-Booking/compare/{HEAD}...main"),
                 compare(("1" * 40, "2026-11-01T09:00:00Z"), ("2" * 40, "2026-11-01T10:05:00Z"),
                         ("3" * 40, "2026-11-01T10:10:00Z")))
             .on(("gh", "api", f"repos/{ORG}/AA-Booking/commits/{'2' * 40}"), js(["migrations/103_x.sql"]))
             .on(("gh", "api", f"repos/{ORG}/AA-Booking/commits/{'3' * 40}"), js(["backend/app/x.py"])))
        out = ship_fresh.stale_dependencies(r, "AA-Booking", HEAD, EPOCH_10H)
        self.assertEqual(out, ["22222222 migrations/103_x.sql"])
        self.assertFalse(r.called(f"repos/{ORG}/AA-Booking/commits/{'1' * 40}"))  # before the CI: not read

    def test_schema_reference_and_erd_count_in_the_root(self):
        r = (FakeRunner()
             .on(("gh", "api", f"repos/{ORG}/AA-Ecosys/compare/{HEAD}...master"),
                 compare(("4" * 40, "2026-11-01T10:00:00Z")))
             .on(("gh", "api", f"repos/{ORG}/AA-Ecosys/commits/{'4' * 40}"),
                 js(["docs/architecture/db-schema-reference.md", "docs/architecture/erd/booking.md", "README.md"])))
        out = ship_fresh.stale_dependencies(r, "AA-Ecosys", HEAD, EPOCH_10H)
        self.assertEqual(out, ["44444444 docs/architecture/db-schema-reference.md",
                               "44444444 docs/architecture/erd/booking.md"])

    def test_many_late_commits_use_the_compare_file_list(self):
        late = [(f"{i:040d}", "2026-11-01T11:00:00Z") for i in range(ship_fresh.MAX_COMMIT_READS + 1)]
        r = FakeRunner().on(("gh", "api", f"repos/{ORG}/AA-CIS-App/compare/{HEAD}...main"),
                            compare(*late, files=["api/x.py", "migrations/500_y.sql"]))
        out = ship_fresh.stale_dependencies(r, "AA-CIS-App", HEAD, EPOCH_10H)
        self.assertEqual(out, [f"{len(late)} commits migrations/500_y.sql"])

    def test_dependency_paths(self):
        hit = ["migrations/103_x.sql", "api/migrations/120_y.sql", "docs/architecture/db-schema-reference.md",
               "docs/architecture/erd/README.md"]
        miss = ["migrations/tests/test_x.py", "docs/architecture/other.md", "backend/app/migrations.py"]
        self.assertTrue(all(ship_fresh.DEPENDENCY_RE.search(p) for p in hit))
        self.assertFalse(any(ship_fresh.DEPENDENCY_RE.search(p) for p in miss))


def fresh_runner(stale: bool, runs=None) -> FakeRunner:
    r = FakeRunner().on(("gh", "run", "list", "--commit"), js(runs if runs is not None else [run_row("CI")]))
    commits = [("5" * 40, "2026-11-01T10:20:00Z")] if stale else []
    r.on(("gh", "api", f"repos/{ORG}/AA-Booking/compare/{HEAD}...main"), compare(*commits))
    r.on(("gh", "api", f"repos/{ORG}/AA-Booking/commits/{'5' * 40}"), js(["migrations/103_x.sql"]))
    return r


class RefreshTest(unittest.TestCase):
    def setUp(self):
        self.merged: list[tuple[str, int, bool]] = []

    def merge(self, runner, repo, n):
        self.merged.append((repo, n, ship_fresh.repo_lock(repo).locked()))
        return NEW

    def call(self, r, **kw):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            res = ship_fresh.refresh_stale(r, "AA-Booking", 504, pr=pr(504), merge=self.merge, **kw)
        return res, out.getvalue()

    def test_stale_dependency_merges_the_base_under_the_repo_lock(self):
        res, out = self.call(fresh_runner(stale=True))
        self.assertEqual(res, NEW)
        self.assertEqual(self.merged, [("AA-Booking", 504, True)])
        self.assertIn("55555555 migrations/103_x.sql", out)

    def test_default_merge_calls_the_real_update_stacked_branch_signature(self):
        # Review S317: the default merge passed a keyword update_stacked_branch does not take (TypeError, not a
        # ShipError, so ship_merge / ship_wave crashed on the first stale dependency). autospec keeps the real signature.
        with mock.patch.object(ship_wave, "update_stacked_branch", autospec=True, return_value=NEW) as usb:
            r = fresh_runner(stale=True)
            with contextlib.redirect_stdout(io.StringIO()):
                res = ship_fresh.refresh_stale(r, "AA-Booking", 504, pr=pr(504))
        self.assertEqual(res, NEW)
        usb.assert_called_once_with(r, "AA-Booking", 504)

    def test_fresh_pr_is_left_alone(self):
        self.assertEqual(self.call(fresh_runner(stale=False))[0], None)
        self.assertEqual(self.merged, [])

    def test_no_ci_run_yet_reads_nothing_more(self):
        r = fresh_runner(stale=True, runs=[])
        self.assertIsNone(self.call(r)[0])
        self.assertFalse(r.called("gh", "api"))

    def test_check_only_warns_and_pushes_nothing(self):
        res, out = self.call(fresh_runner(stale=True), check_only=True)
        self.assertIsNone(res)
        self.assertEqual(self.merged, [])
        self.assertIn("WARN AA-Booking#504", out)

    def test_unreadable_compare_gates_as_is(self):
        r = FakeRunner().on(("gh", "run", "list", "--commit"), js([run_row("CI")]))
        r.on(("gh", "api"), Result(1, "HTTP 502"))
        res, out = self.call(r)
        self.assertIsNone(res)
        self.assertIn("freshness not read", out)

    def test_closed_pr_is_skipped(self):
        r = FakeRunner()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(ship_fresh.refresh_stale(r, "AA-Booking", 1, pr=pr(1, state="MERGED"), merge=self.merge))
        self.assertEqual(r.calls, [])


class GateTest(unittest.TestCase):
    def test_red_check_of_a_stale_run_is_not_refused_the_new_head_is_gated(self):
        """S316 Booking #504: the PR's checks were red because they ran before its migration merged."""
        old = pr(504, checks=[check("Migration preflight", "FAILURE")])
        new = pr(504, head=NEW, checks=[check("Migration preflight")])
        calls = []

        def refresh(runner, repo, n, *, pr=None, check_only=False):
            calls.append((repo, n, pr["headRefOid"], check_only))
            return NEW
        r = (FakeRunner().on(("gh", "pr", "view"), js(old), js(new), js(new), js(pr(504, state="MERGED", merge_oid="9" * 40)))
             .on(("gh", "api"), Result(0, "[]\n")).on((ship_common.MERGEQ,), Result(0, "")))
        with contextlib.redirect_stdout(io.StringIO()):
            sha = ship_merge.merge_one(r, "AA-Booking", 504, refresh=refresh, interval=30)
        self.assertEqual(sha, "9" * 40)
        self.assertEqual(calls, [("AA-Booking", 504, HEAD, False)])

    def test_refresh_runs_once_and_not_after_a_pushed_restack(self):
        calls = []

        def refresh(runner, repo, n, **kw):
            calls.append(n)
            return None
        r = (FakeRunner().on(("gh", "pr", "view"), js(pr(7, head=NEW)), js(pr(7, head=NEW)),
                             js(pr(7, state="MERGED", merge_oid="9" * 40)))
             .on(("gh", "api"), Result(0, "[]\n")).on((ship_common.MERGEQ,), Result(0, "")))
        with contextlib.redirect_stdout(io.StringIO()):
            ship_merge.merge_one(r, "AA-Booking", 7, refresh=refresh, expect_head=NEW)
        self.assertEqual(calls, [])  # ship_wave already merged main into it: the new head's CI saw every dependency

    def test_check_only_gate_does_not_push_unless_asked(self):
        seen = []

        def refresh(runner, repo, n, *, pr=None, check_only=False):
            seen.append(check_only)
            return None
        r = FakeRunner().on(("gh", "pr", "view"), js(pr(8))).on(("gh", "api"), Result(0, "[]\n"))
        with contextlib.redirect_stdout(io.StringIO()):
            ship_merge.merge_one(r, "AA-Booking", 8, check_only=True, refresh=refresh)
            ship_merge.merge_one(r, "AA-Booking", 8, check_only=True, push_refresh=True, refresh=refresh)
        self.assertEqual(seen, [True, False])


class WaveCountTest(unittest.TestCase):
    def test_a_pushed_refresh_is_a_second_pass(self):
        wave = SimpleNamespace(lock=threading.Lock(), second_pass={})
        it = SimpleNamespace(tag="AA-Booking#504")
        wrapped = ship_wave.Wave.counted_refresh(wave, it, lambda runner, repo, n, **kw: NEW)
        self.assertEqual(wrapped(None, "AA-Booking", 504, pr={}), NEW)
        self.assertIn("stale dependency", wave.second_pass["AA-Booking#504"])
        quiet = ship_wave.Wave.counted_refresh(wave, SimpleNamespace(tag="x#1"), lambda *a, **k: None)
        self.assertIsNone(quiet(None, "x", 1))
        self.assertNotIn("x#1", wave.second_pass)
        self.assertIsNone(ship_wave.Wave.counted_refresh(wave, it, None))


class LockTest(unittest.TestCase):
    def test_one_lock_per_repo(self):
        self.assertIs(ship_fresh.repo_lock("AA-Booking"), ship_fresh.repo_lock("AA-Booking"))
        self.assertIsNot(ship_fresh.repo_lock("AA-Booking"), ship_fresh.repo_lock("AA-Partner"))


class Mig4PreflightTest(unittest.TestCase):
    """GRD-28 (S317 Booking #510): the wave preflight refused a MIG-4 code PR whose only red checks came from a
    migration that merged after its CI, before the gate's GRD-25 merge-base step could run."""

    HOST = staticmethod(lambda runner: ship_wave.HostState("aa365-sso", "SSO", 300, "renew", 6.0))
    RED_MIG4 = [check("Lint"), check("Migration preflight", "FAILURE"), check("Integration (1/2)", "FAILURE")]

    def runner(self, checks, late_files):
        r = (FakeRunner()
             .on(("gh", "pr", "view", "510"), js(pr(510, head=HEAD, checks=checks)))
             .on(("gh", "run", "list", "--commit", HEAD), js([run_row("CI", created="2026-11-01T10:00:00Z")])))
        if late_files:
            r.on(("gh", "api", f"repos/{ORG}/AA-Booking/compare/{HEAD}...main"),
                 compare(("5" * 40, "2026-11-01T10:20:00Z")))
            r.on(("gh", "api", f"repos/{ORG}/AA-Booking/commits/{'5' * 40}"), js(late_files))
        return r

    def preflight(self, r):
        with contextlib.redirect_stdout(io.StringIO()):
            return ship_wave.preflight(r, ship_wave.parse_items(["booking#510"]), min_session=60, min_mem=4.0,
                                       host=self.HOST)

    def test_mig4_red_only(self):
        self.assertTrue(ship_fresh.mig4_red_only(["CI / Migration preflight (failure)",
                                                 "CI / Integration (2/3) (failure)"]))
        self.assertFalse(ship_fresh.mig4_red_only(["CI / Migration preflight (failure)", "CI / Unit tests (failure)"]))
        self.assertFalse(ship_fresh.mig4_red_only([]))

    def test_red_from_a_late_migration_is_let_through_to_the_gate(self):
        pf = self.preflight(self.runner(self.RED_MIG4, ["migrations/120_x.sql"]))
        self.assertEqual(pf.problems, [])
        self.assertTrue(any("GRD-28" in ln and "55555555 migrations/120_x.sql" in ln for ln in pf.lines), pf.lines)

    def test_red_without_a_late_dependency_still_refuses(self):
        pf = self.preflight(self.runner(self.RED_MIG4, None))  # compare answers: nothing merged since the CI
        self.assertEqual(len(pf.problems), 1)
        self.assertIn("red checks before queueing", pf.problems[0])

    def test_another_red_check_refuses_without_reading_the_compare(self):
        r = self.runner([check("Migration preflight", "FAILURE"), check("Unit tests", "FAILURE")],
                        ["migrations/120_x.sql"])
        pf = self.preflight(r)
        self.assertEqual(len(pf.problems), 1)
        self.assertFalse(r.called(f"repos/{ORG}/AA-Booking/compare/{HEAD}...main"))


if __name__ == "__main__":
    unittest.main()
