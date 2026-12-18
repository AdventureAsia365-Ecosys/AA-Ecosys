"""Tests for ship_wave.py (AA-1024 G1). Offline: gh/aws scripted, migrations and health reads injected.

Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import mig_number
import ship_common
import ship_deploy
import ship_merge
import ship_wave
from ship_common import Result, Runner, ShipError
from ship_fakes import FakeRunner, GitSandbox, HybridRunner, check, healthy_host, pr

_EMPTY_ECSX: tempfile.TemporaryDirectory | None = None


def setUpModule():
    """No test reads the workspace's real .tmp-session/ecsx (this session's ECS exec runs would show as WARN lines)."""
    global _EMPTY_ECSX
    _EMPTY_ECSX = tempfile.TemporaryDirectory(prefix="ecsx-empty-")
    ship_wave._REAL_ECSX_DIR = ship_wave.ECSX_LOCAL_DIR
    ship_wave.ECSX_LOCAL_DIR = Path(_EMPTY_ECSX.name)


def tearDownModule():
    ship_wave.ECSX_LOCAL_DIR = ship_wave._REAL_ECSX_DIR
    _EMPTY_ECSX.cleanup()


MERGE_SHA = {1350: "c" * 40, 1351: "d" * 40, 1349: "e" * 40, 601: "f" * 40}
HEALTHY = healthy_host()


def js(obj) -> Result:
    return Result(0, json.dumps(obj))


class Recorder:
    """Order of events across the worker threads."""

    def __init__(self):
        self.events: list[str] = []
        self.lock = threading.Lock()

    def add(self, e: str) -> None:
        with self.lock:
            self.events.append(e)


def scripted(numbers, rec: Recorder, *, wait_for: dict | None = None, repo_of: dict | None = None,
             dirty: tuple = (), files: dict | None = None, heartbeats: list | None = None) -> FakeRunner:
    """A FakeRunner where each PR is OPEN and green until its merge call ran, then MERGED.

    wait_for {a: b}: the merge call of PR a blocks until the merge call of PR b has STARTED (proves parallelism:
    a serial run would wait for ever, so the call gives up after 5 s and fails).
    files {n: [paths]}: the PR's changed files (default none: docs-only, no deploy, no ECS exec check).
    heartbeats: the scripts/out/ listing the ECS exec guard reads (default empty)."""
    started = {n: threading.Event() for n in numbers}
    merged: set[int] = set()
    r = FakeRunner()
    r.on(("export-credentials",), Result(1, "", "no session"))

    def paginate(argv):
        if any("removed" in a for a in argv):  # removed_files: the gate's deletion check
            return Result(0, "[]\n")
        n = int(next(a for a in argv if "/pulls/" in a).split("/pulls/")[1].split("/")[0])
        return js((files or {}).get(n, ["docs/notes.md"]))

    def listing(argv):  # heartbeats: (key, age in seconds at the time of the read, on the fake clock)
        return js([{"Key": k, "LastModified": datetime.fromtimestamp(r.t - age, tz=timezone.utc).isoformat()}
                   for k, age in (heartbeats or [])])

    r.on(("--paginate",), paginate)
    r.on(("s3api", "list-objects-v2"), listing)
    # --wait-deploy's deploy-run read (S300): by default no run is listed, so the health-only check applies (WARN).
    r.on(("gh", "run", "list", "--workflow"), js([]))

    def view(n):
        def answer(argv):
            if n in merged:
                return js(pr(n, state="MERGED", merge_oid=MERGE_SHA.get(n, "a" * 40)))
            return js(pr(n, mss="DIRTY" if n in dirty else "CLEAN", base=ship_common.default_branch(
                (repo_of or {}).get(n, "AA-CIS-App"))))
        return answer

    def merge(n):
        def answer(argv):
            started[n].set()
            rec.add(f"merge-start {n}")
            other = (wait_for or {}).get(n)
            if other is not None and not started[other].wait(5):
                rec.add(f"merge-timeout {n}")
                return Result(4, "", "partner never started: serial run")
            merged.add(n)
            rec.add(f"merged {n}")
            return Result(0, f"MERGED {n}")
        return answer

    # AA-1425 F: the job table re-read right before a backend merge answers idle; the migration number sources list
    # main up to the lowest migration of the PRs (each PR's own files are then the next numbers) and no open PR.
    r.on((str(ship_wave.JOB_SCRIPT),), Result(0, "JOBS shared.job queued=0 running=0\nWAVES open=0\n"))
    nums = sorted(n for paths in (files or {}).values() for p in paths
                  if "migrations/" in p and (n := mig_number.number_of(Path(p).name)) is not None)
    r.on(("--jq", ".[].name"), Result(0, "".join(f"{i:03d}_m.sql\n" for i in range(1, (nums[0] if nums else 1)))))
    r.on(("gh", "pr", "list"), js([]))
    for n in numbers:
        r.on(("gh", "pr", "view", str(n)), view(n))
        r.on((ship_common.MERGEQ, str(n)), merge(n))
        r.on(("gh", "pr", "merge", str(n)), merge(n))
    return r


class ParseTest(unittest.TestCase):
    def test_forms(self):
        items = ship_wave.parse_items(["cis#1350", "cis#1349>apply:cis/383,cis/384", "booking#201@after=bk/38",
                                       "AA-Partner#45>apply:crm/41@after=cis/384"])
        self.assertEqual([(i.repo, i.n) for i in items],
                         [("AA-CIS-App", 1350), ("AA-CIS-App", 1349), ("AA-Booking", 201), ("AA-Partner", 45)])
        self.assertEqual(items[1].applies, [("cis", "383"), ("cis", "384")])
        self.assertEqual(items[2].after, [("booking", "038")])
        self.assertEqual((items[3].applies, items[3].after), ([("crm", "041")], [("cis", "384")]))

    def test_refusals(self):
        for bad in (["cis#1", "cis#1"], ["cis#1>apply:cis/383", "cis#2>apply:cis/383"], ["cis#1>apply:383"],
                    ["cis#1>apply:cis/383@after=cis/383"], ["nope#1"]):
            with self.assertRaises(ShipError, msg=bad):
                ship_wave.parse_items(bad)

    def test_plan(self):
        lines = ship_wave.plan_lines(ship_wave.parse_items(
            ["cis#1350", "cis#1349>apply:cis/384,cis/383", "cis#1351@after=cis/384"]))
        self.assertEqual(lines[0], "at once (2, in parallel): AA-CIS-App#1350, AA-CIS-App#1349")
        self.assertIn("cis/383 (after AA-CIS-App#1349 merges) -> cis/384", lines[1])
        self.assertEqual(lines[2], "hold AA-CIS-App#1351 until applied: cis/384")


class WaveTest(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()
        # The default stacked-branch check of a held PR finds no local clone here (it is tested on its own below).
        self._tmp = tempfile.TemporaryDirectory(prefix="ship-wave-")
        self._clone = mock.patch.object(ship_wave, "local_checkout", lambda repo: Path(self._tmp.name) / "no-clone")
        self._clone.start()
        # S285 per-PR lock files: in the test's own temp dir, never the workspace .tmp-session
        self._locks = mock.patch.object(ship_wave, "LOCK_DIR", Path(self._tmp.name) / "ship-locks")
        self._locks.start()
        # AA-1287 preflight: a healthy host (long session, free memory); PreflightTest covers the refusals
        self._host = mock.patch.object(ship_wave, "host_state", lambda runner: HEALTHY)
        self._host.start()

    def tearDown(self):
        self._host.stop()
        self._locks.stop()
        self._clone.stop()
        self._tmp.cleanup()
        self._redirect.__exit__(None, None, None)

    def test_held_pr_branch_is_updated_after_apply_and_before_its_gate(self):
        # AA-1084: the stacked-branch update runs once the migration is applied, before the held PR is gated, and
        # the gate then waits for the pushed head; the independent PR is never touched.
        rec = Recorder()
        r = scripted([1349, 1350, 1351], rec)

        def apply_fn(owner, nnn):
            rec.add(f"apply {owner}/{nnn}")
            return 0

        seen = []

        def restack(runner, repo, n, **kw):
            rec.add(f"restack {n}")
            seen.append((repo, n))
            return "a" * 40  # the head the scripted PR view shows

        with mock.patch.object(ship_merge, "merge_one", wraps=ship_merge.merge_one) as m1:
            code = ship_wave.main(["cis#1349>apply:cis/383", "cis#1351@after=cis/383", "cis#1350"], runner=r,
                                  apply_fn=apply_fn, fetch=lambda url: {}, restack=restack)
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertEqual(seen, [("AA-CIS-App", 1351)])
        ev = rec.events
        self.assertLess(ev.index("apply cis/383"), ev.index("restack 1351"))
        self.assertLess(ev.index("restack 1351"), ev.index("merge-start 1351"))
        heads = {c.args[2]: c.kwargs.get("expect_head") for c in m1.call_args_list}
        self.assertEqual(heads, {1349: None, 1350: None, 1351: "a" * 40})

    def test_failed_branch_update_stops_that_pr_only(self):
        rec = Recorder()
        r = scripted([1349, 1350, 1351], rec)

        def restack(runner, repo, n, **kw):
            raise ShipError(f"{repo}#{n}: merging origin/main into feat/x conflicts in api/x.py", 4)

        code = ship_wave.main(["cis#1349>apply:cis/383", "cis#1351@after=cis/383", "cis#1350"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=lambda url: {}, restack=restack)
        self.assertEqual(code, 4)
        self.assertNotIn("merge-start 1351", rec.events)
        self.assertIn("merged 1350", rec.events)
        self.assertIn("AA-CIS-App#1351: exit 4 - AA-CIS-App#1351: merging origin/main into feat/x conflicts",
                      self.out.getvalue())

    def test_check_only_never_updates_a_branch(self):
        r = scripted([1349, 1351], Recorder())
        called = []
        code = ship_wave.main(["cis#1349>apply:cis/383", "cis#1351@after=cis/383", "--check-only"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=lambda url: {},
                              restack=lambda runner, repo, n, **kw: called.append(n))
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertEqual(called, [])

    def test_independent_prs_are_merged_in_parallel(self):
        # Each merge call waits until the other one has started: only a parallel run gets both through.
        rec = Recorder()
        r = scripted([1350, 1351], rec, wait_for={1350: 1351, 1351: 1350})
        code = ship_wave.main(["cis#1350", "cis#1351"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: {})
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertNotIn("merge-timeout 1350", rec.events)
        self.assertEqual(sorted(e for e in rec.events if e.startswith("merged")), ["merged 1350", "merged 1351"])

    def test_held_pr_waits_for_its_migration_and_independent_pr_does_not(self):
        rec = Recorder()
        r = scripted([1349, 1350, 1351], rec, wait_for={1350: 1349})

        def apply_fn(owner, nnn):
            rec.add(f"apply {owner}/{nnn}")
            return 0

        code = ship_wave.main(["cis#1349>apply:cis/383,cis/384", "cis#1351@after=cis/384", "cis#1350"],
                              runner=r, apply_fn=apply_fn, fetch=lambda url: {})
        self.assertEqual(code, 0, self.out.getvalue())
        ev = rec.events
        self.assertLess(ev.index("merged 1349"), ev.index("apply cis/383"))
        self.assertLess(ev.index("apply cis/383"), ev.index("apply cis/384"))
        self.assertLess(ev.index("apply cis/384"), ev.index("merge-start 1351"))
        self.assertNotIn("merge-timeout 1350", ev)

    def test_failed_apply_skips_the_held_pr_only(self):
        rec = Recorder()
        r = scripted([1349, 1350, 1351], rec)
        code = ship_wave.main(["cis#1349>apply:cis/383", "cis#1351@after=cis/383", "cis#1350"], runner=r,
                              apply_fn=lambda o, n: 1, fetch=lambda url: {})
        self.assertEqual(code, 4)
        self.assertIn("merged 1350", rec.events)
        self.assertNotIn("merge-start 1351", rec.events)
        self.assertIn("AA-CIS-App#1351: exit 4 - skipped: migration(s) cis/383 not applied", self.out.getvalue())

    def test_busy_job_tables_hold_the_chain_and_the_wave_is_resumable(self):
        # S281: a recompute kept shared.job busy; the apply refused (exit 7), nothing ran. The held code PR and the
        # owner's higher migration are held (not failed), the independent PR merges, the exit is 7 with a RESUME line.
        rec = Recorder()
        r = scripted([1349, 1350, 1351], rec)
        calls = []

        def apply_fn(owner, nnn):
            calls.append(f"{owner}/{nnn}")
            return ship_wave.EXIT_HELD, "shared.job: recompute:running=1"

        code = ship_wave.main(["cis#1349>apply:cis/383,cis/384", "cis#1351@after=cis/384", "cis#1350"], runner=r,
                              apply_fn=apply_fn, fetch=lambda url: {})
        out = self.out.getvalue()
        self.assertEqual(code, ship_wave.EXIT_HELD, out)
        self.assertEqual(calls, ["cis/383"])  # 384 is never dispatched past a held 383 (owner order)
        self.assertIn("cis/383: apply held: job tables busy (shared.job: recompute:running=1)", out)
        self.assertIn("AA-CIS-App#1351: held - held: migration(s) cis/384 not applied yet", out)
        self.assertIn("apply cis/384: HELD (apply held: job tables busy", out)
        self.assertIn("RESUME: the wave is held, not failed", out)
        self.assertIn("merged 1350", rec.events)
        self.assertNotIn("merge-start 1351", rec.events)
        self.assertIn("RESUME", out)

    def test_wait_idle_redispatches_until_the_apply_goes_through(self):
        rec = Recorder()
        r = scripted([1349, 1351], rec)
        naps = []
        real_sleep = r.sleep
        r.sleep = lambda s: (naps.append(s), real_sleep(s))
        answers = iter([(ship_wave.EXIT_HELD, "shared.job: recompute:running=1"),
                        (ship_wave.EXIT_HELD, "shared.job: recompute:queued=1"), 0])
        calls = []

        def apply_fn(owner, nnn):
            calls.append(nnn)
            return next(answers)

        code = ship_wave.main(["cis#1349>apply:cis/383", "cis#1351@after=cis/383", "--wait-idle", "3"], runner=r,
                              apply_fn=apply_fn, fetch=lambda url: {})
        out = self.out.getvalue()
        self.assertEqual(code, 0, out)
        self.assertEqual(calls, ["383", "383", "383"])
        self.assertEqual(naps.count(ship_wave.IDLE_INTERVAL), 2)  # 5 minutes apart, once per re-dispatch
        self.assertIn("re-dispatching in 300s (--wait-idle 1/3)", out)
        self.assertIn("merged 1351", rec.events)
        self.assertNotIn("RESUME", out)

    def test_wait_idle_gives_up_after_n_and_stays_held(self):
        r = scripted([1349], Recorder())
        calls = []

        def apply_fn(owner, nnn):
            calls.append(nnn)
            return ship_wave.EXIT_HELD, ""

        code = ship_wave.main(["cis#1349>apply:cis/383", "--wait-idle", "2"], runner=r, apply_fn=apply_fn,
                              fetch=lambda url: {})
        self.assertEqual(code, ship_wave.EXIT_HELD, self.out.getvalue())
        self.assertEqual(len(calls), 3)  # the first try and 2 re-dispatches
        self.assertIn("apply held: job tables busy (busy)", self.out.getvalue())

    def test_a_real_failure_wins_over_a_hold(self):
        r = scripted([1349, 1352, 1350], Recorder(), dirty=(1350,))
        code = ship_wave.main(["cis#1349>apply:cis/383", "cis#1352>apply:crm/41", "cis#1350"], runner=r,
                              apply_fn=lambda o, n: (ship_wave.EXIT_HELD, "x") if o == "cis" else 1,
                              fetch=lambda url: {})
        self.assertEqual(code, 4, self.out.getvalue())
        self.assertEqual(ship_wave.final_exit([0, ship_wave.EXIT_HELD, 5]), 5)
        self.assertEqual(ship_wave.final_exit([0, ship_wave.EXIT_HELD]), ship_wave.EXIT_HELD)
        self.assertEqual(ship_wave.final_exit([0, 0]), 0)

    def test_plan_names_the_busy_rule_when_the_wave_applies(self):
        lines = ship_wave.plan_lines(ship_wave.parse_items(["cis#1349>apply:cis/383", "cis#1350"]))
        self.assertIn("apply held: job tables busy", lines[-1])
        self.assertNotIn("note:", " ".join(ship_wave.plan_lines(ship_wave.parse_items(["cis#1350"]))))

    def test_wait_idle_must_not_be_negative(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(ship_wave.main(["cis#1350", "--wait-idle", "-1"], runner=FakeRunner()), 2)

    def test_default_apply_passes_the_hold_reason_from_copy_apply(self):
        seen = {}

        def fake_main(argv, runner=None, fetch=None, report=None):
            seen["argv"] = argv
            report["held"] = "crm.job: send_mail:running=1"
            return ship_wave.EXIT_HELD

        r = scripted([1352], Recorder())
        with mock.patch.object(ship_wave.ship_copy_apply, "main", fake_main):
            code = ship_wave.main(["cis#1352>apply:crm/41"], runner=r, fetch=lambda url: {})
        self.assertEqual(code, ship_wave.EXIT_HELD, self.out.getvalue())
        self.assertEqual(seen["argv"], ["crm", "041"])
        self.assertIn("crm/041: apply held: job tables busy (crm.job: send_mail:running=1)", self.out.getvalue())

    def test_dirty_pr_is_refused_without_blocking_the_rest(self):
        rec = Recorder()
        r = scripted([1350, 1351], rec, dirty=(1350,))
        code = ship_wave.main(["cis#1350", "cis#1351"], runner=r, apply_fn=lambda o, n: 0, fetch=lambda url: {})
        self.assertEqual(code, 4)
        self.assertIn("DIRTY", self.out.getvalue())
        self.assertEqual([e for e in rec.events if e.startswith("merged")], ["merged 1351"])

    def test_hold_on_a_migration_nothing_applies_must_be_registered(self):
        r = scripted([1351], Recorder())
        code = ship_wave.main(["cis#1351@after=cis/384"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: {"registered_keys": ["383"]})
        self.assertEqual(code, 2)
        self.assertIn("no PR in this wave applies", self.out.getvalue())
        rec = Recorder()
        r = scripted([1351], rec)
        code = ship_wave.main(["cis#1351@after=cis/384"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: {"registered_keys": ["384"]})
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertIn("merged 1351", rec.events)

    def test_non_queue_repo_squashes_one_at_a_time(self):
        rec = Recorder()
        r = scripted([601, 602], rec, repo_of={601: "AA-Ecosys", 602: "AA-Ecosys"})
        code = ship_wave.main(["root#601", "root#602"], runner=r, apply_fn=lambda o, n: 0, fetch=lambda url: {})
        self.assertEqual(code, 0, self.out.getvalue())
        starts = [e for e in rec.events if e.startswith(("merge-start", "merged"))]
        self.assertIn(starts, (["merge-start 601", "merged 601", "merge-start 602", "merged 602"],
                               ["merge-start 602", "merged 602", "merge-start 601", "merged 601"]))

    def test_wait_deploy_once_per_app_until_the_wave_is_live(self):
        rec = Recorder()
        r = scripted([1350, 1351], rec, files={1350: ["api/routers/x.py"], 1351: ["shared/y.py"]})
        r.on(("gh", "api", f"repos/{ship_common.ORG}/AA-CIS-App/compare/{'c' * 40}...{'9' * 40}"),
             js({"status": "ahead"}))
        r.on(("gh", "api", f"repos/{ship_common.ORG}/AA-CIS-App/compare/{'d' * 40}...{'9' * 40}"),
             js({"status": "ahead"}))
        reads = iter([{"git_sha": "1" * 40}, {"git_sha": "1" * 40}, {"git_sha": "9" * 40}])
        r.on(("gh", "api"), js({"status": "behind"}))
        urls = []

        def fetch(url):
            urls.append(url)
            return next(reads)

        code = ship_wave.main(["cis#1350", "cis#1351", "--wait-deploy"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=fetch)
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertEqual(set(urls), {ship_deploy.service("AA-CIS-App", "api").url})
        self.assertEqual(len(urls), 3)  # one wait for the app, not one per PR
        self.assertIn("contains 2 merge(s)", self.out.getvalue())

    def test_wait_deploy_timeout_is_exit_5(self):
        r = scripted([1350], Recorder(), files={1350: ["api/x.py"]})
        r.on(("gh", "api"), js({"status": "behind"}))
        code = ship_wave.main(["cis#1350", "--wait-deploy", "--deploy-timeout", "60"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=lambda url: {"git_sha": "1" * 40})
        self.assertEqual(code, 5)

    def _partner_wave(self, files: list[str], live: dict) -> tuple[int, list[str], str]:
        """One Partner PR (#323) with `files`; `live` maps a health URL to the commit it serves."""
        merged = "a" * 40  # what scripted() reports for a merged PR without a MERGE_SHA entry
        r = scripted([323], Recorder(), files={323: files})
        r.rules.insert(0, (("gh", "api", f"repos/{ship_common.ORG}/AA-Partner/compare/{merged}...{'1' * 40}"),
                           [js({"status": "behind"})]))
        urls: list[str] = []

        def fetch(url):
            urls.append(url)
            return {"git_sha": live.get(url, "1" * 40)}

        code = ship_wave.main(["crm#323", "--wait-deploy", "--deploy-timeout", "60"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=fetch)
        return code, urls, self.out.getvalue()

    def test_web_only_partner_pr_waits_on_the_crm_web_not_the_api(self):
        # S281 #323: only web/ changed; the web /healthz already serves the merge, the API keeps its old commit.
        web, api = ship_deploy.service("AA-Partner", "web"), ship_deploy.service("AA-Partner", "api")
        code, urls, out = self._partner_wave(["web/app/page.tsx", "web/tests/x.test.ts"], {web.url: "a" * 40})
        self.assertEqual(code, 0, out)
        self.assertEqual(set(urls), {web.url})
        self.assertNotIn(api.url, urls)
        self.assertIn("deploy AA-Partner web: live aaaaaaaa contains 1 merge(s)", out)

    def test_api_only_partner_pr_waits_on_the_crm_api(self):
        api = ship_deploy.service("AA-Partner", "api")
        code, urls, out = self._partner_wave(["api/app/routers/x.py"], {api.url: "a" * 40})
        self.assertEqual(code, 0, out)
        self.assertEqual(set(urls), {api.url})

    def test_partner_pr_touching_both_waits_on_both(self):
        web, api = ship_deploy.service("AA-Partner", "web"), ship_deploy.service("AA-Partner", "api")
        code, urls, out = self._partner_wave(["api/app/x.py", "web/lib/y.ts"], {api.url: "a" * 40})
        self.assertEqual(code, 5, out)  # the web never served the merge: that service times out, named
        self.assertEqual(set(urls), {api.url, web.url})
        self.assertIn(f"ERROR deploy AA-Partner web: {web.url} still 11111111", out)

    def test_docs_only_partner_pr_expects_no_deploy(self):
        code, urls, out = self._partner_wave(["docs/guide.md", "api/tests/unit/test_x.py", "api/migrations/050_x.sql"],
                                             {})
        self.assertEqual(code, 0, out)
        self.assertEqual(urls, [])
        self.assertIn("deploy AA-Partner#323: no deploy expected", out)

    # --- S300: the deploy run must conclude success, not only the health show the new commit -----------------------

    RUN_URL = "https://github.com/AdventureAsia365-Ecosys/AA-Partner/actions/runs/46611776047"

    def _web_deploy(self, run_answers: list, reads: list[str]) -> tuple[int, FakeRunner, str]:
        """A web-only Partner PR (#323, merged as 'a' * 40). `run_answers`: successive answers of the deploy-web-dev.yml
        run list; `reads`: successive commits the web /healthz serves (the last repeats)."""
        merged = "a" * 40
        r = scripted([323], Recorder(), files={323: ["web/app/page.tsx"]})
        r.rules.insert(0, (("gh", "api", f"repos/{ship_common.ORG}/AA-Partner/compare/{merged}...{'1' * 40}"),
                           [js({"status": "behind"})]))
        r.rules.insert(0, (("gh", "run", "list", "--workflow", "deploy-web-dev.yml", "--branch", "main"),
                           list(run_answers)))
        seq = list(reads)

        def fetch(url):
            return {"git_sha": seq.pop(0) if len(seq) > 1 else seq[0]}

        code = ship_wave.main(["crm#323", "--wait-deploy", "--deploy-timeout", "600"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=fetch)
        return code, r, self.out.getvalue()

    def _run_row(self, status: str, conclusion: str | None, sha: str = "a" * 40, rid: int = 46611776047) -> dict:
        return {"headSha": sha, "status": status, "conclusion": conclusion, "databaseId": rid,
                "url": f"https://github.com/AdventureAsia365-Ecosys/AA-Partner/actions/runs/{rid}"}

    def test_deploy_run_success_confirms_the_live_commit(self):
        other = self._run_row("completed", "failure", sha="b" * 40, rid=46611000000)  # an older merge: ignored
        code, r, out = self._web_deploy(
            [js([self._run_row("in_progress", None), other]), js([self._run_row("completed", "success"), other])],
            ["a" * 40])
        self.assertEqual(code, 0, out)
        self.assertIn(f"deploy AA-Partner web: live aaaaaaaa contains 1 merge(s) of the wave (confirmed by "
                      f"deploy-web-dev.yml run {self.RUN_URL}: success)", out)
        self.assertEqual(len(r.called("gh", "run", "list", "--workflow")), 2)  # waited for the in-progress run
        self.assertNotIn("WARN deploy", out)

    def test_deploy_run_failure_after_the_health_went_live_is_an_error(self):
        # S300 run 46611776047: ECS served a63575c0, then Studio UI smoke failed and the run rolled the web back.
        code, _, out = self._web_deploy(
            [js([self._run_row("in_progress", None)]), js([self._run_row("completed", "failure")])],
            ["a" * 40, "a" * 40, "1" * 40])
        self.assertEqual(code, ship_wave.EXIT_DEPLOY_FAILED, out)
        self.assertEqual(code, 6)
        self.assertIn(f"ERROR deploy AA-Partner web: deploy-web-dev.yml run {self.RUN_URL} concluded failure", out)
        self.assertIn("may have rolled back", out)
        self.assertNotIn("live aaaaaaaa contains", out)
        self.assertIn('{"exit": 6}', out)

    def test_cancelled_deploy_run_is_an_error(self):
        code, _, out = self._web_deploy([js([self._run_row("completed", "cancelled")])], ["a" * 40])
        self.assertEqual(code, 6, out)
        self.assertIn("concluded cancelled", out)

    def test_no_deploy_run_found_keeps_the_health_only_check_with_a_warning(self):
        for answer in (js([self._run_row("completed", "success", sha="b" * 40)]),
                       Result(1, "", "could not find any workflows named deploy-web-dev.yml")):
            self.out.truncate(0)
            self.out.seek(0)
            code, _, out = self._web_deploy([answer], ["a" * 40])
            self.assertEqual(code, 0, out)
            self.assertIn("WARN deploy AA-Partner web: no deploy-web-dev.yml run on main for aaaaaaaa", out)
            self.assertIn("deploy AA-Partner web: live aaaaaaaa contains 1 merge(s) of the wave", out)

    def test_deploy_run_success_but_health_went_back_is_an_error(self):
        code, _, out = self._web_deploy([js([self._run_row("completed", "success")])], ["a" * 40, "1" * 40])
        self.assertEqual(code, 6, out)
        self.assertIn(f"ERROR deploy AA-Partner web: deploy-web-dev.yml run {self.RUN_URL} succeeded but "
                      f"{ship_deploy.service('AA-Partner', 'web').url} now serves 11111111", out)

    def test_deploy_run_still_running_at_the_timeout_is_exit_5(self):
        code, _, out = self._web_deploy([js([self._run_row("in_progress", None)])], ["a" * 40])
        self.assertEqual(code, 5, out)
        self.assertIn(f"ERROR deploy AA-Partner web: {self.RUN_URL} still in_progress after 600s", out)

    def test_unreadable_run_list_is_read_again(self):
        code, _, out = self._web_deploy([Result(1, "", "HTTP 502: Bad Gateway"),
                                         js([self._run_row("completed", "success")])], ["a" * 40])
        self.assertEqual(code, 0, out)
        self.assertIn("HTTP 502", out)
        self.assertIn("confirmed by deploy-web-dev.yml run", out)

    def test_deploy_run_seam_is_injected_through_main(self):
        seen = []

        def deploy_run(runner, svc, candidates):
            seen.append((svc.repo, svc.name, list(candidates)))
            return {"headSha": candidates[0], "status": "completed", "conclusion": "failure", "url": "u://run"}

        r = scripted([323], Recorder(), files={323: ["web/app/page.tsx"]})
        code = ship_wave.main(["crm#323", "--wait-deploy"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: {"git_sha": "a" * 40}, deploy_run=deploy_run)
        self.assertEqual(code, 6, self.out.getvalue())
        self.assertEqual(seen, [("AA-Partner", "web", ["a" * 40])])

    def _lambda_deploy(self, answers: list) -> tuple[int, list, str]:
        """A backend-only TripPlanner PR: no health names the Lambda code, so only the deploy run is watched."""
        seen, left = [], list(answers)

        def deploy_run(runner, svc, candidates):
            seen.append((svc.name, list(candidates)))
            return left.pop(0) if len(left) > 1 else left[0]

        r = scripted([323], Recorder(), files={323: ["backend/browse/stops.py"]})
        fetched = []
        code = ship_wave.main(["tp#323", "--wait-deploy", "--deploy-timeout", "300"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: fetched.append(url) or {}, deploy_run=deploy_run)
        self.assertEqual(fetched, [])
        return code, seen, self.out.getvalue()

    def test_lambda_deploy_waits_for_the_run_of_the_merge(self):
        code, seen, out = self._lambda_deploy([None, {"status": "in_progress"},
                                               {"status": "completed", "conclusion": "success", "url": "u://run"}])
        self.assertEqual(code, 0, out)
        self.assertEqual(seen, [("lambdas", ["a" * 40])] * 3)
        self.assertIn("deploy AA-TripPlanner-Web lambdas: deploy-lambdas.yml run u://run deployed aaaaaaaa", out)
        self.assertNotIn("no deploy expected", out)

    def test_lambda_deploy_red_or_missing_is_an_error(self):
        code, _, out = self._lambda_deploy([{"status": "completed", "conclusion": "failure", "url": "u://run"}])
        self.assertEqual(code, ship_wave.EXIT_DEPLOY_FAILED, out)
        self.out.truncate(0)
        self.out.seek(0)
        code, _, out = self._lambda_deploy([None])
        self.assertEqual(code, 5, out)
        self.assertIn("is not found after 300s", out)

    def test_unreadable_file_list_waits_on_every_service_of_the_repo(self):
        r = scripted([323], Recorder())
        r.rules.insert(0, (("--paginate", "repos/AdventureAsia365-Ecosys/AA-Partner/pulls/323/files?per_page=100",
                            "[.[] | .filename, (.previous_filename // empty)]"), [Result(1, "", "HTTP 502")]))
        plan_wave = ship_wave.Wave(r, ship_wave.parse_items(["crm#323"]), merge_kw={}, apply_fn=None, fetch=None,
                                   check_only=False)
        plan_wave.merged_sha["AA-Partner#323"] = "f" * 40
        plan_wave.results["AA-Partner#323"] = (0, "MERGED")
        plan = ship_wave.deploy_plan(r, plan_wave)
        self.assertEqual({s.name for s in plan}, {"api", "web"})
        self.assertIn("HTTP 502", self.out.getvalue())

    def test_running_ecs_exec_refuses_the_cis_backend_pr_only(self):
        # AA-1048: a fresh heartbeat holds the CIS api PR; the CIS frontend PR and the root PR merge.
        rec = Recorder()
        r = scripted([1350, 1351, 601], rec, repo_of={601: "AA-Ecosys"},
                     files={1350: ["api/x.py"], 1351: ["frontend/app/page.tsx"], 601: ["tools/x.py"]},
                     heartbeats=[("scripts/out/20261026T070000-42-recount.txt.running", 30)])
        code = ship_wave.main(["cis#1350", "cis#1351", "root#601"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: {})
        out = self.out.getvalue()
        self.assertEqual(code, 4, out)
        self.assertNotIn("merge-start 1350", rec.events)
        self.assertIn("merged 1351", rec.events)
        self.assertIn("merged 601", rec.events)
        self.assertIn("20261026T070000-42-recount (heartbeat 30s ago)", out)
        self.assertEqual(len(r.called("s3api")), 1)  # only the backend PR reads the heartbeats

    def test_allow_running_exec_lets_the_wave_merge_and_logs_it(self):
        rec = Recorder()
        r = scripted([1350], rec, files={1350: ["api/x.py"]},
                     heartbeats=[("scripts/out/run-1.txt.running", 10)])
        with mock.patch.object(ship_deploy, "OVERRIDE_LOG", Path(self._tmp.name) / "overrides.jsonl"):
            code = ship_wave.main(["cis#1350", "--allow-running-exec"], runner=r, apply_fn=lambda o, n: 0,
                                  fetch=lambda url: {})
            logged = (Path(self._tmp.name) / "overrides.jsonl").read_text()
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertIn("merged 1350", rec.events)
        self.assertIn("WARN AA-CIS-App#1350: --allow-running-exec", self.out.getvalue())
        self.assertIn('"pr": "AA-CIS-App#1350"', logged)

    def test_dry_run_touches_nothing(self):
        r = FakeRunner()
        code = ship_wave.main(["cis#1349>apply:cis/383", "cis#1351@after=cis/383", "--dry-run"], runner=r)
        self.assertEqual(code, 0)
        self.assertEqual(r.calls, [])

    # -- S285: one run per PR at a time ------------------------------------------------------------------------------

    def test_a_second_run_on_the_same_pr_is_refused_while_the_first_holds_it(self):
        held = ship_wave.acquire_pr_locks(ship_wave.parse_items(["cis#1350"]), ["cis#1350", "--wait-deploy"])
        try:
            rec = Recorder()
            r = scripted([1350, 1351], rec)
            code = ship_wave.main(["cis#1350", "cis#1351"], runner=r, apply_fn=lambda o, n: 0, fetch=lambda url: {})
            out = self.out.getvalue()
            self.assertEqual(code, 4, out)
            self.assertIn(f"another ship_wave run holds AA-CIS-App#1350 (pid {os.getpid()}, since ", out)
            self.assertIn("cis#1350 --wait-deploy", out)
            self.assertEqual(rec.events, [])  # nothing gated or merged, not even the free PR
            # the refused run released what it took: #1351 can be locked by another run now
            ship_wave.release_pr_locks(ship_wave.acquire_pr_locks(ship_wave.parse_items(["cis#1351"]), []))
            # --check-only and --dry-run take no lock (they merge nothing)
            self.assertEqual(ship_wave.main(["cis#1350", "--check-only"], runner=r, apply_fn=lambda o, n: 0,
                                            fetch=lambda url: {}), 0, self.out.getvalue())
            self.assertEqual(ship_wave.main(["cis#1350", "--dry-run"], runner=r), 0)
        finally:
            ship_wave.release_pr_locks(held)
        # once the first run ends, the same wave runs; its own locks are released at the end
        rec = Recorder()
        code = ship_wave.main(["cis#1350"], runner=scripted([1350], rec), apply_fn=lambda o, n: 0,
                              fetch=lambda url: {})
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertIn("merged 1350", rec.events)
        ship_wave.release_pr_locks(ship_wave.acquire_pr_locks(ship_wave.parse_items(["cis#1350"]), []))

    # -- S282: '@after=<Repo>#<pr>' ----------------------------------------------------------------------------------

    def test_after_pr_parses_mixes_with_migrations_and_is_planned(self):
        items = ship_wave.parse_items(["root#832", "crm#325@after=root#832", "cis#1351@after=cis/384,root#832",
                                       "cis#1349>apply:cis/384"])
        self.assertEqual(items[1].after_prs, [("AA-Ecosys", 832)])
        self.assertEqual((items[2].after, items[2].after_prs), ([("cis", "384")], [("AA-Ecosys", 832)]))
        lines = ship_wave.plan_lines(items)
        self.assertEqual(lines[0], "at once (2, in parallel): AA-Ecosys#832, AA-CIS-App#1349")
        self.assertIn("hold AA-Partner#325 until merged: AA-Ecosys#832 (then re-run its failed checks once and gate "
                      "it)", lines)

    def test_after_pr_refusals_self_and_circles(self):
        for bad in (["crm#325@after=crm#325"], ["crm#325@after=root#832", "root#832@after=crm#325"],
                    ["cis#1349>apply:cis/383@after=root#832", "root#832@after=cis/383"],
                    ["cis#1@after=cis#2", "cis#2@after=cis#3", "cis#3@after=cis#1"]):
            with self.assertRaises(ShipError, msg=bad) as cm:
                ship_wave.parse_items(bad)
            self.assertEqual(cm.exception.code, 2)
        with self.assertRaises(ShipError) as cm:
            ship_wave.parse_items(["crm#325@after=root#832", "root#832@after=crm#325"])
        self.assertIn("waits in a circle: AA-Partner#325 -> AA-Ecosys#832 -> AA-Partner#325", str(cm.exception))

    def test_app_pr_waits_for_the_root_merge_then_reruns_its_red_checks_before_its_gate(self):
        # S282 (Partner #325, root #832): run in parallel, the app check read root master before the root merge
        rec = Recorder()
        r = scripted([832, 325, 1350], rec, wait_for={1350: 832},
                     repo_of={832: "AA-Ecosys", 325: "AA-Partner"})
        reruns = []

        def rerun(runner, repo, n):
            rec.add(f"rerun {n}")
            reruns.append((repo, n))
            return 1

        code = ship_wave.main(["root#832", "crm#325@after=root#832", "cis#1350"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: {}, rerun=rerun)
        self.assertEqual(code, 0, self.out.getvalue())
        ev = rec.events
        self.assertLess(ev.index("merged 832"), ev.index("rerun 325"))
        self.assertLess(ev.index("rerun 325"), ev.index("merge-start 325"))
        self.assertNotIn("merge-timeout 1350", ev)  # the independent PR still ran beside the root PR
        self.assertEqual(reruns, [("AA-Partner", 325)])
        self.assertIn("AA-Partner#325: AA-Ecosys#832 merged", self.out.getvalue())

    def test_app_pr_is_skipped_when_the_root_pr_fails(self):
        rec = Recorder()
        r = scripted([832, 325], rec, dirty=(832,), repo_of={832: "AA-Ecosys", 325: "AA-Partner"})
        code = ship_wave.main(["root#832", "crm#325@after=root#832"], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda url: {}, rerun=lambda *a: self.fail("no rerun after a failed dependency"))
        self.assertEqual(code, 4)
        self.assertNotIn("merge-start 325", rec.events)
        self.assertIn("AA-Partner#325: exit 4 - skipped: AA-Ecosys#832 not merged", self.out.getvalue())

    def test_after_pr_outside_the_wave_must_already_be_merged(self):
        rec = Recorder()
        r = scripted([325], rec, repo_of={325: "AA-Partner"})
        r.rules.insert(0, (("gh", "pr", "view", "832"), [js(pr(832, state="OPEN", base="master"))]))
        code = ship_wave.main(["crm#325@after=root#832"], runner=r, apply_fn=lambda o, n: 0, fetch=lambda url: {},
                              rerun=lambda *a: 0)
        self.assertEqual(code, 2)
        self.assertIn("waits for AA-Ecosys#832, which is open and not in this wave: add 'AA-Ecosys#832'",
                      self.out.getvalue())
        self.assertEqual(rec.events, [])
        r.rules[0] = (("gh", "pr", "view", "832"), [js(pr(832, state="MERGED", merge_oid="b" * 40))])
        code = ship_wave.main(["crm#325@after=root#832"], runner=r, apply_fn=lambda o, n: 0, fetch=lambda url: {},
                              rerun=lambda *a: 0)
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertIn("merged 325", rec.events)

    def test_check_only_gates_an_after_pr_hold_at_once_without_rerun(self):
        r = scripted([832, 325], Recorder(), repo_of={832: "AA-Ecosys", 325: "AA-Partner"})
        code = ship_wave.main(["root#832", "crm#325@after=root#832", "--check-only"], runner=r,
                              apply_fn=lambda o, n: 0, fetch=lambda url: {},
                              rerun=lambda *a: self.fail("--check-only re-runs nothing"))
        self.assertEqual(code, 0, self.out.getvalue())

    def test_help_documents_after_pr_and_the_lock(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), self.assertRaises(SystemExit):
            ship_wave.main(["--help"])
        text = buf.getvalue()
        self.assertIn("<Repo>#<pr>@after=<Repo>#<pr>[,...]", text)
        self.assertIn("'crm#325@after=root#832'", text)
        self.assertIn("One run per PR at a time", text)

    def test_merge_marks_the_gate_for_as_app(self):
        import os
        os.environ.pop(ship_common.GATE_ENV, None)
        r = scripted([1350], Recorder())
        ship_wave.main(["cis#1350"], runner=r, apply_fn=lambda o, n: 0, fetch=lambda url: {})
        self.assertEqual(os.environ.get(ship_common.GATE_ENV), "ship_merge")
        os.environ.pop(ship_common.GATE_ENV, None)


class RerunFailedChecksTest(unittest.TestCase):
    """S282: after the PR it waited for merged, the latest red run per workflow on the head is re-run once."""

    def runs(self):
        def row(rid, name, conclusion, created, event="pull_request"):
            return {"databaseId": rid, "name": name, "workflowName": name, "event": event, "status": "completed",
                    "conclusion": conclusion, "createdAt": created}
        return [row(11, "CI", "failure", "2026-11-25T10:00:00Z"),           # Vendored CIS copies red: re-run
                row(12, "Lint", "failure", "2026-11-25T09:00:00Z"),         # superseded by the green run below
                row(13, "Lint", "success", "2026-11-25T09:30:00Z"),
                row(14, "Secret scan", "success", "2026-11-25T10:00:00Z")]

    def runner(self, rerun: Result) -> FakeRunner:
        r = FakeRunner()
        r.on(("gh", "pr", "view", "325"), js(pr(325, head="b" * 40)))
        r.on(("gh", "run", "list", "--commit"), js(self.runs()))
        r.on((ship_common.AS_APP,), rerun)
        return r

    def test_only_the_latest_red_run_is_rerun_through_the_app(self):
        r = self.runner(Result(0, ""))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(ship_wave.rerun_failed_checks(r, "AA-Partner", 325), 1)
        [call] = r.called(ship_common.AS_APP)
        self.assertEqual(call[call.index("--") + 1:], ["gh", "run", "rerun", "11", "--failed", "-R",
                                                         f"{ship_common.ORG}/AA-Partner"])
        self.assertEqual(r.slept, ship_wave.RERUN_SETTLE)
        self.assertIn("re-running the failed jobs of CI (run 11) on head bbbbbbbb", out.getvalue())

    def test_a_refused_rerun_is_a_warning_with_the_hand_command(self):
        r = self.runner(Result(1, "", "HTTP 403: Resource not accessible by integration"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(ship_wave.rerun_failed_checks(r, "AA-Partner", 325), 0)
        self.assertIn("WARN AA-Partner#325: cannot re-run CI (run 11): HTTP 403", out.getvalue())
        self.assertIn("gh run rerun 11 --failed", out.getvalue())
        self.assertEqual(r.slept, 0)

    def test_green_head_or_closed_pr_reruns_nothing(self):
        r = FakeRunner()
        r.on(("gh", "pr", "view", "325"), js(pr(325, head="b" * 40)))
        r.on(("gh", "run", "list", "--commit"), js(self.runs()[2:]))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(ship_wave.rerun_failed_checks(r, "AA-Partner", 325), 0)
        self.assertEqual(r.called(ship_common.AS_APP), [])
        merged = FakeRunner()
        merged.on(("gh", "pr", "view", "325"), js(pr(325, state="MERGED", merge_oid="e" * 40)))
        self.assertEqual(ship_wave.rerun_failed_checks(merged, "AA-Partner", 325), 0)


MIG = "api/migrations/400_add_widget.sql"
MIG_SQL = "CREATE TABLE demo.widget (id int);\n"


class StackedBranchTest(unittest.TestCase):
    """update_stacked_branch on real git: a bare origin, a 'clone' (the app checkout) and an 'other' clone that plays
    the lane and GitHub's squash merge. gh and as-app.sh are scripted; the scripted push runs the real git push."""

    def setUp(self):
        self.s = GitSandbox()
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()
        self.tmp_wt = os.path.join(self.s.tmp.name, "tmp-wt")
        self._patches = [mock.patch.object(ship_wave, "local_checkout", lambda repo: Path(self.s.wt)),
                         mock.patch.object(ship_wave, "TMP_WT", Path(self.tmp_wt)),
                         mock.patch.dict(os.environ, {"AA_PREPUSH_SKIP_INTEGRATION": ""})]
        for p in self._patches:
            p.start()
        self.pushes: list[list[str]] = []

    def tearDown(self):
        for p in reversed(self._patches):
            p.stop()
        self._redirect.__exit__(None, None, None)
        self.s.close()

    # -- scenario helpers ------------------------------------------------------------------------------------------

    def git(self, cwd, *args):
        return self.s.git(cwd, *args)

    def stacked_branch(self, *, main_sql: str = MIG_SQL, extra_code: dict | None = None) -> str:
        """Lane: feat/mig adds the migration, feat/code is stacked on it; then the migration PR squash-merges (main
        gets the same file under another commit, plus an unrelated commit). Return the code head."""
        o = self.s.other
        self.git(o, "checkout", "-q", "-b", "feat/mig", "origin/main")
        self.s.commit(o, MIG, MIG_SQL, "feat: add widget table")
        self.git(o, "checkout", "-q", "-b", "feat/code")
        self.s.commit(o, "api/widget.py", "WIDGET = 1\n", "feat: widget reader")
        for path, text in (extra_code or {}).items():
            self.s.commit(o, path, text, f"chore: {path}")
        self.git(o, "push", "-q", "origin", "feat/mig", "feat/code")
        head = self.git(o, "rev-parse", "HEAD")
        self.git(o, "checkout", "-q", "main")
        self.s.commit(o, MIG, main_sql, "feat: add widget table (#1)")
        self.s.commit(o, "docs/other.md", "unrelated\n", "docs: unrelated")
        self.git(o, "push", "-q", "origin", "main")
        return head

    def runner(self, head: str, *, push_result: Result | None = None, bash: list | None = None) -> HybridRunner:
        r = HybridRunner()
        r.on(("gh", "pr", "view", "7"), Result(0, json.dumps(pr(7, head=head, branch="feat/code"))))

        def push(argv):
            self.pushes.append(argv)
            if push_result is not None:
                return push_result
            return Runner().run(argv[argv.index("--") + 1:], timeout=120)

        r.on((ship_common.AS_APP,), push)
        r.on(("bash",), *(bash or [Result(0, "integration: passed; stamp x written")]))
        return r

    def remote(self, ref: str) -> str:
        self.git(self.s.wt, "fetch", "-q", "origin")
        return self.git(self.s.wt, "rev-parse", f"origin/{ref}")

    def tmp_worktrees(self) -> list[str]:
        return sorted(os.listdir(self.tmp_wt)) if os.path.isdir(self.tmp_wt) else []

    # -- cases -----------------------------------------------------------------------------------------------------

    def test_stacked_branch_gets_main_merged_and_pushed_without_force(self):
        head = self.stacked_branch()
        r = self.runner(head)
        new = ship_wave.update_stacked_branch(r, "AA-CIS-App", 7)
        self.assertEqual(new, self.remote("feat/code"))
        self.assertNotEqual(new, head)
        # a fast-forward of the old head (no force), now containing main, and the PR diff lost the migration
        self.git(self.s.wt, "merge-base", "--is-ancestor", head, "origin/feat/code")
        self.git(self.s.wt, "merge-base", "--is-ancestor", "origin/main", "origin/feat/code")
        diff = self.git(self.s.wt, "diff", "--name-only", "origin/main...origin/feat/code").split()
        self.assertEqual(diff, ["api/widget.py"])
        argv = self.pushes[0]
        self.assertNotIn("--force", " ".join(argv))
        self.assertIn(f"core.hooksPath={ship_wave.SAFE_HOOKS}", argv)
        self.assertEqual(argv[-1], "HEAD:refs/heads/feat/code")
        self.assertEqual(self.tmp_worktrees(), [])  # the temporary worktree is removed
        log = self.out.getvalue()
        self.assertIn(f"still carries {MIG}, already on main", log)
        self.assertIn("temporary worktree", log)
        self.assertIn("pushed", log)

    def test_clean_lane_worktree_is_reused(self):
        head = self.stacked_branch()
        lane = os.path.join(self.s.tmp.name, "lane")
        self.git(self.s.wt, "fetch", "-q", "origin")
        self.git(self.s.wt, "worktree", "add", "-q", "-b", "feat/code", lane, "origin/feat/code")
        new = ship_wave.update_stacked_branch(self.runner(head), "AA-CIS-App", 7)
        self.assertEqual(self.git(lane, "rev-parse", "HEAD"), new)
        self.assertEqual(new, self.remote("feat/code"))
        self.assertEqual(self.tmp_worktrees(), [])
        self.assertIn(f"reusing the clean lane worktree {lane}", self.out.getvalue())

    def test_lane_worktree_with_modified_files_is_left_alone(self):
        head = self.stacked_branch()
        lane = os.path.join(self.s.tmp.name, "lane")
        self.git(self.s.wt, "fetch", "-q", "origin")
        self.git(self.s.wt, "worktree", "add", "-q", "-b", "feat/code", lane, "origin/feat/code")
        with open(os.path.join(lane, "api", "widget.py"), "w", encoding="utf-8") as fh:
            fh.write("WIDGET = 2\n")
        new = ship_wave.update_stacked_branch(self.runner(head), "AA-CIS-App", 7)
        self.assertEqual(new, self.remote("feat/code"))
        self.assertEqual(self.git(lane, "rev-parse", "HEAD"), head)  # untouched, edit kept
        self.assertIn("M api/widget.py", self.git(lane, "status", "--porcelain"))
        self.assertIn("not clean: not reused", self.out.getvalue())

    def test_branch_without_a_main_migration_is_left_as_is(self):
        o = self.s.other
        self.git(o, "checkout", "-q", "-b", "feat/code", "origin/main")
        head = self.s.commit(o, "api/widget.py", "WIDGET = 1\n", "feat: widget reader")
        self.git(o, "push", "-q", "origin", "feat/code")
        r = self.runner(head)
        self.assertIsNone(ship_wave.update_stacked_branch(r, "AA-CIS-App", 7))
        self.assertEqual(self.pushes, [])
        self.assertIn("already contains origin/main: gating as is", self.out.getvalue())

    def test_code_branch_built_before_the_migration_merged_gets_main_merged(self):
        # S277 (Booking #224, #229): the code branch was cut from main before the migration PR merged, so it carries
        # no migration file but is behind main; its PR checks ran without the migration. Main is merged in and pushed.
        o = self.s.other
        self.git(o, "checkout", "-q", "-b", "feat/code", "origin/main")
        head = self.s.commit(o, "api/widget.py", "WIDGET = 1\n", "feat: widget reader")
        self.git(o, "push", "-q", "origin", "feat/code")
        self.git(o, "checkout", "-q", "main")
        self.s.commit(o, MIG, MIG_SQL, "feat: add widget table (#1)")
        self.git(o, "push", "-q", "origin", "main")
        new = ship_wave.update_stacked_branch(self.runner(head), "AA-CIS-App", 7)
        self.assertEqual(new, self.remote("feat/code"))
        self.git(self.s.wt, "merge-base", "--is-ancestor", head, "origin/feat/code")
        self.git(self.s.wt, "merge-base", "--is-ancestor", "origin/main", "origin/feat/code")
        self.assertNotIn("--force", " ".join(self.pushes[0]))
        self.assertIn("is behind origin/main", self.out.getvalue())

    def test_own_new_migration_is_not_mistaken_for_a_stacked_one(self):
        # A code branch that adds a migration main does not have (a normal expand PR) is not touched.
        o = self.s.other
        self.git(o, "checkout", "-q", "-b", "feat/code", "origin/main")
        head = self.s.commit(o, "api/migrations/401_more.sql", "SELECT 1;\n", "feat: more")
        self.git(o, "push", "-q", "origin", "feat/code")
        self.assertIsNone(ship_wave.update_stacked_branch(self.runner(head), "AA-CIS-App", 7))
        self.assertEqual(self.pushes, [])

    def test_conflict_stops_with_a_clear_message_and_pushes_nothing(self):
        head = self.stacked_branch(main_sql="CREATE TABLE demo.widget (id bigint);\n")  # main's squash differs
        with self.assertRaises(ShipError) as cm:
            ship_wave.update_stacked_branch(self.runner(head), "AA-CIS-App", 7)
        self.assertEqual(cm.exception.code, 4)
        self.assertIn(f"conflicts in {MIG}", str(cm.exception))
        self.assertIn("not resolved automatically", str(cm.exception))
        self.assertEqual(self.pushes, [])
        self.assertEqual(self.remote("feat/code"), head)
        self.assertEqual(self.tmp_worktrees(), [])

    def test_integration_mode_runs_before_the_push(self):
        head = self.stacked_branch(extra_code={"scripts/pre-push.sh": "case $1 in --integration) ;; esac\n"})
        r = self.runner(head)
        ship_wave.update_stacked_branch(r, "AA-CIS-App", 7)
        order = [c[0] for c in r.calls if c[0] in ("bash", ship_common.AS_APP)]
        self.assertEqual(order, ["bash", ship_common.AS_APP])
        self.assertEqual(r.called("bash")[0][-2:][0], "ship-wave")
        self.assertIn("pre-push.sh --integration", r.called("bash")[0][2])

    def test_failed_integration_keeps_the_merge_and_pushes_nothing(self):
        head = self.stacked_branch(extra_code={"scripts/pre-push.sh": "case $1 in --integration) ;; esac\n"})
        r = self.runner(head, bash=[Result(1, "!! [integration] failed (exit 1): no stamp written")])
        with self.assertRaises(ShipError) as cm:
            ship_wave.update_stacked_branch(r, "AA-CIS-App", 7)
        self.assertIn("the merge is kept in", str(cm.exception))
        self.assertEqual(self.pushes, [])
        self.assertEqual(len(self.tmp_worktrees()), 1)

    def test_skip_integration_env_skips_the_run(self):
        head = self.stacked_branch(extra_code={"scripts/pre-push.sh": "case $1 in --integration) ;; esac\n"})
        r = self.runner(head)
        with mock.patch.dict(os.environ, {"AA_PREPUSH_SKIP_INTEGRATION": "1"}):
            ship_wave.update_stacked_branch(r, "AA-CIS-App", 7)
        self.assertEqual(r.called("bash"), [])
        self.assertEqual(len(self.pushes), 1)

    def test_refused_push_reports_the_hook_and_keeps_the_merge(self):
        head = self.stacked_branch()
        refused = Result(1, "", "FAIL  unit  2 failed\nerror: failed to push some refs")
        with self.assertRaises(ShipError) as cm:
            ship_wave.update_stacked_branch(self.runner(head, push_result=refused), "AA-CIS-App", 7)
        self.assertIn("FAIL  unit  2 failed", str(cm.exception))
        self.assertIn("no force", str(cm.exception))
        self.assertEqual(self.remote("feat/code"), head)
        self.assertEqual(len(self.tmp_worktrees()), 1)

    def test_merge_push_runs_the_fast_hook_with_the_repo_ceiling(self):
        # GRD-19 (S310 Booking #467): the merge push dropped an inherited AA_PREPUSH=full and waited 900 s flat
        head = self.stacked_branch()
        r = self.runner(head)
        timeouts = []
        run = r.run

        def recording(argv, timeout=None, input_text=None):
            if argv and argv[0] == ship_common.AS_APP:
                timeouts.append(timeout)
            return run(argv, timeout=timeout, input_text=input_text)

        r.run = recording
        with mock.patch.dict(os.environ, {"AA_PREPUSH": "full", "AA_PUSH_TIMEOUT": ""}):
            ship_wave.update_stacked_branch(r, "AA-Booking", 7)
        argv = self.pushes[0]
        i = argv.index("--")
        self.assertEqual(argv[i + 1:i + 5], ["env", "-u", "AA_PREPUSH", "git"])
        self.assertEqual(timeouts, [ship_wave.push_timeout("AA-Booking")])
        self.assertEqual(timeouts, [1800])
        self.assertIn("pre-push in fast mode, limit 30 min", self.out.getvalue())

    def test_merged_pr_is_not_touched(self):
        r = HybridRunner()
        r.on(("gh", "pr", "view", "7"), Result(0, json.dumps(pr(7, state="MERGED", merge_oid="e" * 40))))
        self.assertIsNone(ship_wave.update_stacked_branch(r, "AA-CIS-App", 7))
        self.assertEqual([c for c in r.calls if c[0] == "git"], [])

    # -- AA-1425 slice I: restack on a squash-merged PR -------------------------------------------------------------

    def squash_stack(self, *, late_dep_commit: bool = False) -> tuple[str, str, str]:
        """PR #5 (feat/s) changes line b of api/rules.txt; the code PR #7 (feat/code) is stacked on it. GitHub squashes
        #5 into main, then a later main commit changes the same line again. Return (code head, #5 head, squash)."""
        o = self.s.other
        self.git(o, "checkout", "-q", "main")
        self.s.commit(o, "api/rules.txt", "a\nb\nc\n", "chore: rules")
        self.git(o, "push", "-q", "origin", "main")
        self.git(o, "checkout", "-q", "-b", "feat/s")
        dep_head = self.s.commit(o, "api/rules.txt", "a\nB\nc\n", "feat: rule b")
        self.git(o, "checkout", "-q", "-b", "feat/code")
        head = self.s.commit(o, "api/widget.py", "WIDGET = 1\n", "feat: widget reader")
        if late_dep_commit:  # #5 got one more commit after #7 branched from it
            self.git(o, "checkout", "-q", "feat/s")
            dep_head = self.s.commit(o, "api/other.txt", "late\n", "fix: review note")
        self.git(o, "push", "-q", "origin", "feat/s", "feat/code")
        self.git(o, "checkout", "-q", "main")
        squash = self.s.commit(o, "api/rules.txt", "a\nB\nc\n", "feat: rule b (#5)")
        if late_dep_commit:
            squash = self.s.commit(o, "api/other.txt", "late\n", "feat: rule b (#5)")
        self.s.commit(o, "api/rules.txt", "a\nB2\nc\n", "feat: rule b again (#6)")
        self.git(o, "push", "-q", "origin", "main")
        return head, dep_head, squash

    def stack_runner(self, head: str, dep_head: str, squash: str) -> HybridRunner:
        r = self.runner(head)
        r.rules.insert(0, (("gh", "pr", "view", "5"),
                           [Result(0, json.dumps(pr(5, state="MERGED", head=dep_head, merge_oid=squash,
                                                    branch="feat/s")))]))
        return r

    def test_plain_merge_of_main_conflicts_on_a_squashed_parent(self):
        # why the restack exists: without it the same branch stops on a conflict
        head, _dep, _sq = self.squash_stack()
        with self.assertRaises(ShipError) as cm:
            ship_wave.update_stacked_branch(self.runner(head), "AA-CIS-App", 7)
        self.assertIn("conflicts in api/rules.txt", str(cm.exception))

    def test_restack_on_a_squashed_parent_merges_cleanly_and_pushes_without_force(self):
        head, dep_head, squash = self.squash_stack()
        new = ship_wave.update_stacked_branch(self.stack_runner(head, dep_head, squash), "AA-CIS-App", 7,
                                              stacked_on=[5])
        self.assertEqual(new, self.remote("feat/code"))
        self.git(self.s.wt, "merge-base", "--is-ancestor", head, new)        # a fast-forward of the old head
        self.git(self.s.wt, "merge-base", "--is-ancestor", "origin/main", new)  # main is in it
        self.assertEqual(self.git(self.s.wt, "show", f"{new}:api/rules.txt"), "a\nB2\nc")  # main's later change kept
        diff = self.git(self.s.wt, "diff", "--name-only", f"origin/main...{new}").split()
        self.assertEqual(diff, ["api/widget.py"])  # the PR diff is its own change only
        self.assertNotIn("--force", " ".join(self.pushes[0]))
        log = self.out.getvalue()
        self.assertIn(f"stacked on #5 (squashed as {squash[:8]})", log)
        self.assertIn(f"restack: merge -s ours {squash[:8]}", log)
        self.assertEqual(self.tmp_worktrees(), [])

    def test_no_restack_when_the_parent_got_commits_the_branch_lacks(self):
        # -s ours would drop #5's late commit: fall back to the plain merge (which stops on the conflict)
        head, dep_head, squash = self.squash_stack(late_dep_commit=True)
        with self.assertRaises(ShipError) as cm:
            ship_wave.update_stacked_branch(self.stack_runner(head, dep_head, squash), "AA-CIS-App", 7,
                                            stacked_on=[5])
        self.assertIn("conflicts", str(cm.exception))
        self.assertIn("not a restack base", self.out.getvalue())
        self.assertEqual(self.pushes, [])

    def test_stack_only_without_a_squashed_parent_gates_as_is(self):
        o = self.s.other
        self.git(o, "checkout", "-q", "-b", "feat/code", "origin/main")
        head = self.s.commit(o, "api/widget.py", "WIDGET = 1\n", "feat: widget reader")
        self.git(o, "push", "-q", "origin", "feat/code")
        self.git(o, "checkout", "-q", "main")
        self.s.commit(o, "docs/other.md", "unrelated\n", "docs: unrelated")
        self.git(o, "push", "-q", "origin", "main")
        r = self.runner(head)
        r.rules.insert(0, (("gh", "pr", "view", "5"), [Result(0, json.dumps(pr(5, state="OPEN")))]))
        self.assertIsNone(ship_wave.update_stacked_branch(r, "AA-CIS-App", 7, stacked_on=[5], stack_only=True))
        self.assertEqual(self.pushes, [])
        self.assertIn("not stacked on a squash-merged PR of #5: gating as is", self.out.getvalue())

    def test_restack_steps_order(self):
        steps = ship_wave.restack_steps("origin/main", [(5, "f" * 40)])
        self.assertEqual([s[1][-1] for s in steps], ["f" * 40 + "^", "f" * 40, "origin/main"])
        self.assertIn("-s", steps[1][1])
        self.assertEqual(steps[1][1][steps[1][1].index("-s") + 1], "ours")

    def test_stack_deps_are_same_repo_prs_the_item_waits_for(self):
        items = ship_wave.parse_items(["cis#5>apply:cis/383", "cis#6", "root#9",
                                       "cis#7@after=cis/383,cis#6,root#9"])
        fake = mock.Mock(items=items)
        self.assertEqual(ship_wave.Wave.stack_deps(fake, items[3]), [5, 6])
        self.assertEqual(ship_wave.Wave.stack_deps(fake, items[1]), [])


class PreflightTest(unittest.TestCase):
    """AA-1287: the wave preflight (session, memory, red checks), its override and the first-pass ship rate."""

    def setUp(self):
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()
        self._tmp = tempfile.TemporaryDirectory(prefix="ship-wave-pre-")
        self.overrides = Path(self._tmp.name) / "overrides.jsonl"
        self._patches = [mock.patch.object(ship_wave, "local_checkout", lambda repo: Path(self._tmp.name) / "none"),
                         mock.patch.object(ship_wave, "LOCK_DIR", Path(self._tmp.name) / "ship-locks"),
                         mock.patch.object(ship_deploy, "OVERRIDE_LOG", self.overrides)]
        for p in self._patches:
            p.start()

    def tearDown(self):
        for p in reversed(self._patches):
            p.stop()
        self._tmp.cleanup()
        self._redirect.__exit__(None, None, None)

    def host(self, minutes=300, mem=6.0, kind="SSO"):
        if kind == "MFA":
            return lambda runner: ship_wave.HostState("aa365-admin", "MFA", minutes,
                                                      "aws sts get-caller-identity --profile aa365-admin", mem)
        return lambda runner: ship_wave.HostState("aa365-sso", "SSO", minutes,
                                                  "aws sso login --sso-session aa-mgmt-sso --no-browser", mem)

    def wave(self, targets, *, host, runner=None, rec=None, extra=(), **kw):
        rec = rec or Recorder()
        r = runner or scripted([1349, 1350, 1351], rec)
        code = ship_wave.main([*targets, *extra], runner=r, apply_fn=lambda o, n: 0, fetch=lambda url: {},
                              host=host, **kw)
        return code, rec, self.out.getvalue()

    def test_short_session_refuses_the_wave_and_merges_nothing(self):
        code, rec, out = self.wave(["cis#1350", "cis#1351"], host=self.host(minutes=59, kind="MFA"))
        self.assertEqual(code, 4, out)
        self.assertEqual(rec.events, [])
        self.assertIn("NO  MFA session aa365-admin: 59 min left, under 60 min", out)
        self.assertIn("aws sts get-caller-identity --profile aa365-admin", out)
        self.assertIn("preflight refused the wave", out)
        # the refused run released its locks: the same PRs can be locked again
        ship_wave.release_pr_locks(ship_wave.acquire_pr_locks(ship_wave.parse_items(["cis#1350", "cis#1351"]), []))

    def test_live_sso_session_passes_whatever_the_1h_credentials_say(self):
        # S311: SSO credentials are 1 h and renewed by the CLI; 20 min left on them is a live sign-in, not a short one
        code, rec, out = self.wave(["cis#1350"], host=self.host(minutes=20))
        self.assertEqual(code, 0, out)
        self.assertIn("merged 1350", rec.events)
        self.assertIn("SSO session aa365-sso: live (20 min on the current 1 h credentials", out)

    def test_expired_session_refuses(self):
        code, _rec, out = self.wave(["cis#1350"], host=self.host(minutes=None))
        self.assertEqual(code, 4)
        self.assertIn("expired or unreadable", out)

    def test_low_memory_refuses(self):
        code, rec, out = self.wave(["cis#1350"], host=self.host(mem=3.5))
        self.assertEqual(code, 4, out)
        self.assertEqual(rec.events, [])
        self.assertIn("NO  free memory 3.5 GiB, under 4 GiB", out)
        # the limits are flags
        code, rec, out = self.wave(["cis#1350"], host=self.host(mem=3.5, minutes=40),
                                   extra=["--min-mem-gib", "3", "--min-session-minutes", "30"])
        self.assertEqual(code, 0, out)
        self.assertIn("merged 1350", rec.events)

    def test_a_red_pr_refuses_the_wave_but_a_held_one_is_read_at_its_gate(self):
        rec = Recorder()
        r = scripted([1349, 1350, 1351], rec)
        red = js(pr(1350, checks=[check("Lint"), check("Unit tests", "FAILURE")]))
        r.rules.insert(0, (("gh", "pr", "view", "1350"), [red]))
        code, _rec, out = self.wave(["cis#1350", "cis#1349"], host=self.host(), runner=r, rec=rec)
        self.assertEqual(code, 4, out)
        self.assertEqual(rec.events, [])
        self.assertIn("NO  AA-CIS-App#1350: red checks before queueing: CI / Unit tests (failure)", out)
        # a held PR's red check (its checks run again after its dependency) does not stop the wave
        rec2 = Recorder()
        r2 = scripted([1349, 1351], rec2)
        state = {"merged": False}
        r2.rules.insert(0, (("gh", "pr", "view", "1351"), [lambda argv: js(
            pr(1351, state="MERGED", merge_oid="d" * 40) if state["merged"] else
            pr(1351, checks=[check("Lint", "FAILURE")]) if not state.get("restacked") else pr(1351))]))

        def restack(runner, repo, n, **kw):
            state["restacked"] = True
            return None

        def merge_1351(argv):
            state["merged"] = True
            return Result(0, "MERGED 1351")

        r2.rules.insert(0, ((ship_common.MERGEQ, "1351"), [merge_1351]))
        code, _rec, out = self.wave(["cis#1349>apply:cis/383", "cis#1351@after=cis/383"], host=self.host(),
                                    runner=r2, rec=rec2, restack=restack)
        self.assertEqual(code, 0, out)
        self.assertIn("ok  AA-CIS-App#1351: held, its checks are read at its own gate", out)

    def test_override_goes_on_and_is_in_the_report_and_the_log(self):
        code, rec, out = self.wave(["cis#1350"], host=self.host(minutes=20, kind="MFA"),
                                   extra=["--override-preflight", "tech lead renews the session during the queue"])
        self.assertEqual(code, 0, out)
        self.assertIn("merged 1350", rec.events)
        self.assertIn("OVERRIDE (tech lead renews the session during the queue): MFA session aa365-admin: 20 min left",
                      out)
        summary = out[out.index("SUMMARY"):]
        self.assertIn("preflight OVERRIDDEN (tech lead renews the session during the queue)", summary)
        logged = json.loads(self.overrides.read_text(encoding="utf-8").splitlines()[-1])
        self.assertEqual(logged["flag"], "--override-preflight")
        self.assertEqual(logged["reason"], "tech lead renews the session during the queue")
        self.assertIn("20 min left", logged["what"][0])

    def test_override_needs_a_reason(self):
        with contextlib.redirect_stderr(io.StringIO()):
            code, rec, _out = self.wave(["cis#1350"], host=self.host(minutes=20), extra=["--override-preflight", " "])
        self.assertEqual(code, 2)
        self.assertEqual(rec.events, [])

    def test_the_job_table_read_passes_the_rollout_and_rerun_refusals(self):
        # AA-1425: a wave reads the job table while its own earlier deploy rolls out
        r = FakeRunner().on((str(ship_wave.JOB_SCRIPT),), Result(0, "JOBS shared.job queued=0 running=0\n"))
        self.assertEqual(ship_wave.read_job_table(r, "AA-CIS-App").error, "")
        self.assertIn("ECSX_ALLOW_ROLLOUT=1", r.calls[0])
        self.assertIn("ECSX_ALLOW_RERUN=1", r.calls[0])

    def test_a_timed_out_job_table_read_is_repeated_once(self):
        # S314: one lost SSM session held a green PR for 900 s and then refused it
        class Flaky(FakeRunner):
            answers: list = []

            def run(self, argv, **kw):
                self.calls.append(list(argv))
                return self.answers.pop(0)
        lost, good = Result(124, "", "timed out after 180s"), Result(0, "JOBS shared.job queued=0 running=0\n")
        for answers, error, reads in (([lost, good], "", 2), ([lost, lost], "timed out after 180s", 2), ([good], "", 1),
                                      ([Result(1, "", "AccessDenied")], "AccessDenied", 1)):
            r = Flaky()
            r.answers = list(answers)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(ship_wave.read_job_table(r, "AA-CIS-App").error, error)
            self.assertEqual(len(r.calls), reads)

    def test_a_release_please_pr_with_a_workflow_pr_of_the_same_repo_is_refused(self):
        # S313 lesson 243: a release PR plus a PR of the same repo that changes .github/workflows/ (#354 with #358)
        items = ship_wave.parse_items(["booking#354", "booking#358", "cis#1350"])
        r = scripted([354, 358, 1350], Recorder(), files={358: [".github/workflows/ci.yml", "app/x.py"],
                                                          1350: [".github/workflows/deploy.yml"]})
        r.rules.insert(0, (("gh", "pr", "view", "354"), [js(pr(354, branch="release-please--branches--main"))]))
        pf = ship_wave.preflight(r, items, min_session=60, min_mem=4, host=self.host())
        text = " ".join(pf.problems)
        self.assertIn("AA-Booking#354 is a release-please PR and AA-Booking#358 changes .github/workflows/ci.yml", text)
        self.assertNotIn("AA-CIS-App#1350", text)  # another repo's workflow PR is not affected
        # the release-please PR alone, or with a PR that changes no workflow, passes
        for wave, files in ((["booking#354"], {}), (["booking#354", "booking#358"], {358: ["app/x.py"]})):
            r = scripted([354, 358], Recorder(), files=files)
            r.rules.insert(0, (("gh", "pr", "view", "354"), [js(pr(354, branch="release-please--branches--main"))]))
            pf = ship_wave.preflight(r, ship_wave.parse_items(wave), min_session=60, min_mem=4, host=self.host())
            self.assertEqual(pf.problems, [], wave)

    def test_check_only_and_dry_run_run_no_preflight(self):
        def boom(runner):
            raise AssertionError("no preflight in --check-only / --dry-run")

        code, _rec, out = self.wave(["cis#1350"], host=boom, extra=["--check-only"])
        self.assertEqual(code, 0, out)
        self.assertNotIn("first-pass ship rate", out)
        self.assertEqual(ship_wave.main(["cis#1350", "--dry-run"], runner=FakeRunner(), host=boom), 0)

    def test_first_pass_rate_counts_restacks_and_failures_but_not_earlier_merges(self):
        rec = Recorder()
        r = scripted([1349, 1350, 1351, 601], rec, dirty=(601,), repo_of={601: "AA-CIS-App"})
        # 1349 was merged by an earlier run of the same wave (a resumed wave): not counted
        r.rules.insert(0, (("gh", "pr", "view", "1349"), [js(pr(1349, state="MERGED", merge_oid="e" * 40))]))
        code, _rec, out = self.wave(["cis#1349>apply:cis/383", "cis#1351@after=cis/383", "cis#1350", "cis#601"],
                                    host=self.host(), runner=r, rec=rec, restack=lambda runner, repo, n, **kw: "a" * 40)
        self.assertEqual(code, 4, out)  # 601 is DIRTY
        summary = out[out.index("SUMMARY"):]
        self.assertIn("preflight: passed", summary)
        self.assertIn("first-pass ship rate: 1/3 (33%)", summary)
        self.assertIn("not counted (merged before this run): AA-CIS-App#1349", summary)
        self.assertIn("not first pass: AA-CIS-App#1351: merge of main pushed before its gate", summary)
        self.assertIn("not first pass: AA-CIS-App#601: not merged (exit 4)", summary)

    def test_a_rerun_of_red_checks_is_not_first_pass(self):
        rec = Recorder()
        r = scripted([1350, 1351], rec)
        code, _rec, out = self.wave(["cis#1350", "cis#1351@after=cis#1350"], host=self.host(), runner=r, rec=rec,
                                    rerun=lambda runner, repo, n: 1)
        self.assertEqual(code, 0, out)
        self.assertIn("first-pass ship rate: 1/2 (50%)", out)
        self.assertIn("AA-CIS-App#1351: red checks re-run before its gate", out)

    def test_mem_available_and_host_state_read_the_session_end_without_a_key(self):
        meminfo = Path(self._tmp.name) / "meminfo"
        meminfo.write_text("MemTotal:       10178560 kB\nMemFree:  1000 kB\nMemAvailable:    5242880 kB\n",
                           encoding="utf-8")
        self.assertEqual(ship_wave.mem_available_gib(meminfo), 5.0)
        meminfo.write_text("MemTotal: 1 kB\n", encoding="utf-8")
        self.assertIsNone(ship_wave.mem_available_gib(meminfo))
        self.assertIsNone(ship_wave.mem_available_gib(Path(self._tmp.name) / "missing"))
        r = FakeRunner()
        end = datetime.fromtimestamp(r.t + 45 * 60, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        r.on(("export-credentials",), js({"Version": 1, "Expiration": end}))
        env = {"AA_AWS_PROFILE": "lantern-mfa", "AWS_CONFIG_FILE": os.devnull}
        with mock.patch.dict(os.environ, env), mock.patch.object(ship_wave, "MEMINFO", meminfo):
            h = ship_wave.host_state(r)
        self.assertEqual((h.profile, h.kind, h.minutes_left), ("lantern-mfa", "MFA", 45))
        self.assertIn("aws sts get-caller-identity --profile lantern-mfa", h.renew)
        self.assertNotIn("SecretAccessKey", repr(h))
        self.assertEqual(r.called("export-credentials")[0][-2:], ["--format", "process"])


# --- AA-1425 F: migration numbers at ship, job table right before a backend merge ------------------------------------


def mig_runner(main_max: int, *, open_prs: list | None = None) -> FakeRunner:
    """GitHub reads of the migration number check: CIS main (and the Infra copies) up to main_max, open PRs."""
    r = FakeRunner()
    r.on(("--jq", ".[].name"), Result(0, "".join(f"{i:03d}_m.sql\n" for i in range(530, main_max + 1))))
    r.on(("gh", "pr", "list", "-R", f"{ship_common.ORG}/AA-CIS-App"), js(open_prs or []))
    r.on(("gh", "pr", "list"), js([]))
    return r


class MigrationNumbersTest(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()

    def tearDown(self):
        self._redirect.__exit__(None, None, None)

    def check(self, targets, files, *, main_max=541, renumber=False, open_prs=None):
        items = ship_wave.parse_items(targets)
        pushes = []

        def push(runner, repo, n, args):
            pushes.append((n, args))
            return "b" * 40

        r = mig_runner(main_max, open_prs=open_prs)
        moved = ship_wave.check_migration_numbers(r, items, renumber=renumber, files_of=lambda repo, n: files[n],
                                                  push=push)
        return items, pushes, moved

    def test_collision_with_main_refused_without_renumber(self):
        files = {7: ["api/migrations/541_beta.sql"], 8: ["api/core/readiness.py"]}
        with self.assertRaises(ShipError) as e:
            self.check(["cis#7>apply:cis/541", "cis#8@after=cis/541"], files)
        self.assertEqual(e.exception.code, 4)
        out = self.out.getvalue()
        self.assertIn("541_beta.sql -> 542_beta.sql (542)", out)
        self.assertIn("python3 tools/github/mig_number.py <worktree> --apply --reserve 541", out)
        self.assertIn("'AA-CIS-App#7>apply:cis/542'", out)
        self.assertIn("AA-CIS-App#8 (waits on it): python3 tools/github/mig_number.py <its worktree> --map 541:542", out)

    def test_renumber_pushes_and_moves_the_wave_keys(self):
        files = {7: ["api/migrations/541_beta.sql"], 8: ["api/core/readiness.py"], 9: ["docs/x.md"]}
        items, pushes, moved = self.check(["cis#7>apply:cis/541", "cis#8@after=cis/541", "cis#9"], files,
                                          renumber=True)
        self.assertEqual(pushes, [(7, ["--owner", "cis", "--reserve", "541"]),
                                  (8, ["--owner", "cis", "--map", "541:542"])])
        self.assertEqual(items[0].applies, [("cis", "542")])
        self.assertEqual(items[1].after, [("cis", "542")])
        self.assertEqual(set(moved), {"AA-CIS-App#7", "AA-CIS-App#8"})

    def test_next_number_passes_and_another_open_pr_is_a_note(self):
        files = {7: ["api/migrations/542_beta.sql"]}
        claim = [{"number": 99, "headRefName": "feat/other", "files": [{"path": "api/migrations/542_other.sql"}]}]
        _, pushes, moved = self.check(["cis#7>apply:cis/542"], files, open_prs=claim)
        self.assertEqual((pushes, moved), ([], {}))
        self.assertIn("542 also claimed by AA-CIS-App#99", self.out.getvalue())

    def test_two_wave_prs_of_one_owner_take_consecutive_numbers(self):
        files = {7: ["api/migrations/542_a.sql"], 8: ["api/migrations/542_b.sql"]}
        with self.assertRaises(ShipError):
            self.check(["cis#7>apply:cis/542", "cis#8"], files)
        self.assertIn("AA-CIS-App#8: 542_b.sql -> 543_b.sql (543)", self.out.getvalue())
        self.assertIn("AA-CIS-App#7: 542_a.sql: ok (542)", self.out.getvalue())

    def test_placeholder_is_numbered_at_ship(self):
        files = {7: ["api/migrations/NEXT_cis_gamma.sql"]}
        with self.assertRaises(ShipError):
            self.check(["cis#7"], files)
        self.assertIn("NEXT_cis_gamma.sql -> 542_gamma.sql (542)", self.out.getvalue())
        # the orchestrator may already name the key mig_number gives it
        items, pushes, _ = self.check(["cis#7>apply:cis/542"], files, renumber=True)
        self.assertEqual(pushes, [(7, ["--owner", "cis", "--reserve", "541"])])
        self.assertEqual(items[0].applies, [("cis", "542")])

    def test_declared_key_that_is_not_the_file_is_a_usage_error(self):
        with self.assertRaises(ShipError) as e:
            self.check(["cis#7>apply:cis/560"], {7: ["api/migrations/542_beta.sql"]})
        self.assertEqual(e.exception.code, 2)

    def test_main_refuses_a_collision_before_anything_merges(self):
        rec = Recorder()
        r = scripted([7], rec, files={7: ["api/migrations/541_beta.sql"]})
        r.rules.insert(0, (("--jq", ".[].name"), [Result(0, "540_m.sql\n541_m.sql\n")]))
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(ship_wave, "LOCK_DIR", Path(tmp)), \
                mock.patch.object(ship_wave, "host_state", lambda runner: HEALTHY):
            code = ship_wave.main(["cis#7>apply:cis/541"], runner=r, apply_fn=lambda o, n: 0, fetch=lambda u: {})
        self.assertEqual(code, 4, self.out.getvalue())
        self.assertNotIn("merge-start 7", rec.events)
        self.assertIn("--renumber", self.out.getvalue())


class PushRenumberTest(unittest.TestCase):
    """push_renumber on real git: the PR branch took 541 while main merged another 541; the renumber commit is pushed
    (scripted App push runs the real git push) and the branch on origin now adds 542."""

    def setUp(self):
        self.s = GitSandbox()
        self.addCleanup(self.s.close)
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()
        self.addCleanup(self._redirect.__exit__, None, None, None)
        tmp_wt = os.path.join(self.s.tmp.name, "tmp-wt")
        for p in (mock.patch.object(ship_wave, "local_checkout", lambda repo: Path(self.s.wt)),
                  mock.patch.object(ship_wave, "TMP_WT", Path(tmp_wt)),
                  mock.patch.object(mig_number, "infra_numbers", lambda runner, owner, offline=False: set()),
                  mock.patch.dict(os.environ, {"AA_PREPUSH_SKIP_INTEGRATION": "1"})):
            p.start()
            self.addCleanup(p.stop)

    def test_renumber_commit_is_pushed_to_the_pr_branch(self):
        s, o = self.s, self.s.other
        s.commit(o, "api/migrations/540_base.sql", "-- Migration 540\n", "feat: base")
        s.git(o, "push", "-q", "origin", "HEAD:main")
        s.git(o, "checkout", "-q", "-b", "feat/beta")
        s.commit(o, "api/migrations/541_beta.sql", "INSERT INTO shared.schema_versions VALUES ('541');\n",
                 "feat: beta\n\nRefs AA-9")
        s.git(o, "push", "-q", "origin", "feat/beta")
        head = s.git(o, "rev-parse", "HEAD")
        s.git(o, "checkout", "-q", "main")
        s.commit(o, "api/migrations/541_alpha.sql", "-- alpha\n", "feat: alpha (#1)")
        s.git(o, "push", "-q", "origin", "main")

        r = HybridRunner()
        r.on(("gh", "pr", "view", "7"), js(pr(7, head=head, branch="feat/beta")))
        r.on(("gh", "pr", "list"), js([]))
        r.on((ship_common.AS_APP,), lambda argv: Runner().run(argv[argv.index("--") + 1:], timeout=120))
        new = ship_wave.push_renumber(r, "AA-CIS-App", 7, ["--owner", "cis", "--reserve", "541"])
        s.git(s.wt, "fetch", "-q", "origin")
        self.assertEqual(new, s.git(s.wt, "rev-parse", "origin/feat/beta"))
        names = s.git(s.wt, "diff", "--name-only", "origin/main...origin/feat/beta").split()
        self.assertEqual(names, ["api/migrations/542_beta.sql"])
        self.assertIn("'542'", s.git(s.wt, "show", "origin/feat/beta:api/migrations/542_beta.sql"))
        self.assertEqual(os.listdir(os.path.join(s.tmp.name, "tmp-wt")), [])  # temporary worktree removed
        push = r.called(ship_common.AS_APP)[0]
        self.assertNotIn("--force", push)
        self.assertIn("HEAD:refs/heads/feat/beta", push)

    def test_literal_equal_to_the_number_refuses_and_pushes_nothing(self):
        """S313 review: varchar(541) in the migration is a value, not a reference; the unattended renumber (--strict)
        refuses instead of pushing a commit that leaves it, or changes it, without a human reading it."""
        s, o = self.s, self.s.other
        s.commit(o, "api/migrations/540_base.sql", "-- Migration 540\n", "feat: base")
        s.git(o, "push", "-q", "origin", "HEAD:main")
        s.git(o, "checkout", "-q", "-b", "feat/beta")
        s.commit(o, "api/migrations/541_beta.sql", "CREATE TABLE shared.beta (name varchar(541));\n"
                 "INSERT INTO shared.schema_versions VALUES ('541');\n", "feat: beta\n\nRefs AA-9")
        s.git(o, "push", "-q", "origin", "feat/beta")
        head = s.git(o, "rev-parse", "HEAD")
        s.git(o, "checkout", "-q", "main")
        s.commit(o, "api/migrations/541_alpha.sql", "-- alpha\n", "feat: alpha (#1)")
        s.git(o, "push", "-q", "origin", "main")

        r = HybridRunner()
        r.on(("gh", "pr", "view", "7"), js(pr(7, head=head, branch="feat/beta")))
        r.on(("gh", "pr", "list"), js([]))
        r.on((ship_common.AS_APP,), lambda argv: Runner().run(argv[argv.index("--") + 1:], timeout=120))
        with self.assertRaises(ShipError) as cm:
            ship_wave.push_renumber(r, "AA-CIS-App", 7, ["--owner", "cis", "--reserve", "541"])
        self.assertEqual(cm.exception.code, 4)
        self.assertEqual(r.called(ship_common.AS_APP), [])
        s.git(s.wt, "fetch", "-q", "origin")
        self.assertEqual(s.git(s.wt, "rev-parse", "origin/feat/beta"), head)
        self.assertEqual(os.listdir(os.path.join(s.tmp.name, "tmp-wt")), [])  # temporary worktree removed


class JobRecheckTest(unittest.TestCase):
    """S313: the job table is read after the gate, right before the merge, for a backend PR only."""

    def setUp(self):
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()
        self._tmp = tempfile.TemporaryDirectory(prefix="ship-wave-")
        self.exec_dir = Path(self._tmp.name) / "ecsx"
        self.exec_dir.mkdir()
        for p in (mock.patch.object(ship_wave, "local_checkout", lambda repo: Path(self._tmp.name) / "no-clone"),
                  mock.patch.object(ship_wave, "LOCK_DIR", Path(self._tmp.name) / "ship-locks"),
                  mock.patch.object(ship_wave, "host_state", lambda runner: HEALTHY),
                  mock.patch.object(ship_wave, "ECSX_LOCAL_DIR", self.exec_dir),
                  mock.patch.object(ship_deploy, "OVERRIDE_LOG", Path(self._tmp.name) / "overrides.jsonl")):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        self._redirect.__exit__(None, None, None)
        self._tmp.cleanup()

    def wave(self, files: list[str], states: list[str], *extra: str, exec_run: str = "") -> tuple[int, FakeRunner,
                                                                                                    Recorder]:
        rec = Recorder()
        r = scripted([1350], rec, files={1350: files})

        def probe(argv):
            rec.add("jobs read")
            if exec_run:  # this session starts an ECS exec run while the wave runs
                (self.exec_dir / exec_run).write_text("x\n", encoding="utf-8")
            return Result(0, states.pop(0) if len(states) > 1 else states[0])

        r.rules.insert(0, ((str(ship_wave.JOB_SCRIPT),), [probe]))
        code = ship_wave.main(["cis#1350", "--job-wait-interval", "60", *extra], runner=r, apply_fn=lambda o, n: 0,
                              fetch=lambda u: {})
        return code, r, rec

    IDLE = "JOBS shared.job queued=2 running=0 kinds=[a:queued=2]\nWAVES open=0\n"
    BUSY = "JOBS shared.job queued=0 running=2 kinds=[photo_sync:running=2]\nWAVES open=0\n"

    def test_backend_pr_reads_the_table_after_the_gate_right_before_the_merge(self):
        code, r, rec = self.wave(["api/routes/x.py"], [self.IDLE])
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertLess(rec.events.index("jobs read"), rec.events.index("merge-start 1350"))
        probe = next(i for i, c in enumerate(r.calls) if str(ship_wave.JOB_SCRIPT) in c)
        views = [i for i, c in enumerate(r.calls) if c[:3] == ["gh", "pr", "view"]]
        self.assertLess(views[0], probe)  # gated first
        self.assertTrue(any(i > probe for i in views))  # gated again (seconds) after the read, then merged
        argv = r.calls[probe]
        self.assertIn("ECSX_SERVICE=aa-cis-dev-api", argv)
        self.assertIn("JOB_TABLE=shared.job", argv)
        self.assertIn("job table idle right before the merge (shared.job: running 0, queued 2", self.out.getvalue())

    def test_docs_or_frontend_pr_reads_no_table(self):
        code, r, rec = self.wave(["frontend/app/page.tsx", "docs/x.md"], [self.BUSY])
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertNotIn("jobs read", rec.events)

    def test_a_job_started_since_the_gate_waits_then_merges(self):
        code, r, rec = self.wave(["api/routes/x.py"], [self.BUSY, self.IDLE])
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertEqual(rec.events.count("jobs read"), 2)
        self.assertIn("photo_sync:running=2", self.out.getvalue())
        self.assertGreaterEqual(r.slept, 60)

    def test_still_busy_holds_the_pr_resumable(self):
        code, r, rec = self.wave(["api/routes/x.py"], [self.BUSY], "--job-wait", "1")
        self.assertEqual(code, ship_wave.EXIT_HELD, self.out.getvalue())
        self.assertNotIn("merge-start 1350", rec.events)
        self.assertIn("RESUME", self.out.getvalue())

    def test_unreadable_table_refuses_and_override_merges_logged(self):
        code, _, rec = self.wave(["api/routes/x.py"], ["ecsx: no running task"])
        self.assertEqual(code, 4, self.out.getvalue())
        self.assertNotIn("merge-start 1350", rec.events)
        code, _, rec = self.wave(["api/routes/x.py"], [self.BUSY], "--override-jobs", "tech lead: job is idempotent")
        self.assertEqual(code, 0, self.out.getvalue())
        logged = (Path(self._tmp.name) / "overrides.jsonl").read_text(encoding="utf-8")
        self.assertIn("--override-jobs", logged)
        self.assertIn("tech lead: job is idempotent", logged)

    def test_check_only_reads_no_table(self):
        code, r, rec = self.wave(["api/routes/x.py"], [self.BUSY], "--check-only")
        self.assertEqual(code, 0, self.out.getvalue())
        self.assertNotIn("jobs read", rec.events)

    def test_exec_run_started_after_the_wave_began_is_warned(self):
        # the fake clock starts on 2026-10-26T07:33:20Z; a run id one minute later is "after the wave began"
        code, _, _ = self.wave(["api/routes/x.py"], [self.IDLE], exec_run="20261026T073420-4242-inject_links.out")
        self.assertEqual(code, 0, self.out.getvalue())
        out = self.out.getvalue()
        self.assertIn("ECS exec run started by this session after the wave began: 20261026T073420-4242-inject_links "
                      "(inject_links)", out)
        self.assertIn("WARN ECS exec run started after the wave began: 20261026T073420-4242-inject_links", out)

    def test_session_exec_runs_reads_the_run_id_time(self):
        for name in ("20261026T070000-1-old.out", "20261026T080000-2-new_one.out", "notes.txt"):
            (self.exec_dir / name).write_text("", encoding="utf-8")
        since = datetime(2026, 10, 26, 7, 30, tzinfo=timezone.utc).timestamp()
        self.assertEqual(ship_wave.session_exec_runs(since, self.exec_dir),
                         ["20261026T080000-2-new_one (new_one)"])

    def test_parse_job_state(self):
        st = ship_wave.parse_job_state("crm.job", Result(0, "noise\nJOBS crm.job queued=1 running=0\n"))
        self.assertFalse(st.busy)
        st = ship_wave.parse_job_state("shared.job", Result(0, "JOBS shared.job queued=0 running=0\nWAVES open=1\n"))
        self.assertTrue(st.busy)
        st = ship_wave.parse_job_state("shared.job", Result(2, "", "ecsx: no running task"))
        self.assertTrue(st.error)


class CredentialWaitTest(unittest.TestCase):
    """AA-1425 slice I: an AWS credential failure waits (bounded) for the CLI credentials and retries once."""

    LIVE = Result(0, json.dumps({"Version": 1, "Expiration": "2026-10-26T09:00:00Z"}))
    DEAD = Result(255, "", "Error when retrieving token from sso: Token has expired and refresh failed")
    AS_APP_FAIL = "as-app: cannot read some/key with profile p (session over? run: aws sso login --sso-session s)"

    def setUp(self):
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()

    def tearDown(self):
        self._redirect.__exit__(None, None, None)

    def runner(self, *creds: Result) -> FakeRunner:
        return FakeRunner().on(("aws", "configure", "export-credentials"), *creds)

    def wave(self, r, targets, **kw):
        return ship_wave.Wave(r, ship_wave.parse_items(targets), merge_kw={}, fetch=None, check_only=False,
                              restack=None, rerun=None, **kw)

    def test_credential_failure_texts(self):
        for text in (self.DEAD.err, self.AS_APP_FAIL, "An error occurred (ExpiredTokenException) when calling",
                     "Unable to locate credentials. You can configure credentials by running",
                     "The SSO session associated with this profile has expired or is otherwise invalid"):
            self.assertTrue(ship_common.credential_failure(text), text)
        for text in ("AA-CIS-App#7 REFUSED: red checks: CI / Unit (failure)", "merge conflict", "", "exit 4"):
            self.assertFalse(ship_common.credential_failure(text), text)

    def test_wait_returns_once_the_credentials_work_and_is_bounded(self):
        r = self.runner(self.DEAD, self.DEAD, self.LIVE)
        self.assertTrue(ship_common.wait_for_credentials(r, "x#1", max_wait=600, interval=60, profile="p"))
        self.assertEqual(r.slept, 120)
        self.assertIn("WAIT x#1: the AWS credentials of p failed", self.out.getvalue())
        self.assertIn("work again after 2 min", self.out.getvalue())
        r = self.runner(self.DEAD)
        self.assertFalse(ship_common.wait_for_credentials(r, "x#1", max_wait=300, interval=60, profile="p"))
        self.assertEqual(r.slept, 300)
        self.assertIn("still fail after 5 min", self.out.getvalue())

    def test_a_merge_that_failed_on_credentials_is_retried_once(self):
        r = self.runner(self.DEAD, self.LIVE)
        w = self.wave(r, ["root#5"], apply_fn=None, cred_wait=600, cred_interval=60)
        with mock.patch.object(ship_merge, "merge_one",
                               side_effect=[ShipError(self.AS_APP_FAIL, 4), "c" * 40]) as m:
            w.merge(w.items[0])
        self.assertEqual(m.call_count, 2)
        self.assertEqual(w.results["AA-Ecosys#5"], (0, "MERGED cccccccc"))
        self.assertEqual(w.cred_retries, ["AA-Ecosys#5: retried"])
        self.assertEqual(r.slept, 60)

    def test_other_failures_and_cred_wait_zero_are_not_retried(self):
        r = self.runner(self.LIVE)
        w = self.wave(r, ["root#5"], apply_fn=None, cred_wait=600)
        with mock.patch.object(ship_merge, "merge_one", side_effect=[ShipError("red checks: CI (failure)", 3)]) as m:
            w.merge(w.items[0])
        self.assertEqual(m.call_count, 1)
        self.assertEqual(w.results["AA-Ecosys#5"][0], 3)
        w = self.wave(r, ["root#6"], apply_fn=None, cred_wait=0)
        with mock.patch.object(ship_merge, "merge_one", side_effect=[ShipError(self.AS_APP_FAIL, 4)]) as m:
            w.merge(w.items[0])
        self.assertEqual(m.call_count, 1)
        self.assertEqual(w.results["AA-Ecosys#6"][0], 4)
        self.assertEqual(r.called("export-credentials"), [])

    def test_credentials_that_never_come_back_keep_the_failure(self):
        r = self.runner(self.DEAD)
        w = self.wave(r, ["root#5"], apply_fn=None, cred_wait=120, cred_interval=60)
        with mock.patch.object(ship_merge, "merge_one", side_effect=[ShipError(self.AS_APP_FAIL, 4)]) as m:
            w.merge(w.items[0])
        self.assertEqual(m.call_count, 1)
        self.assertEqual(w.results["AA-Ecosys#5"][0], 4)
        self.assertEqual(w.cred_retries, ["AA-Ecosys#5: credentials did not come back"])

    def test_an_apply_that_failed_on_credentials_is_run_again(self):
        r = self.runner(self.LIVE)
        calls = []

        def apply_fn(owner, nnn):
            calls.append((owner, nnn))
            return (4, "", "ERROR " + self.DEAD.err) if len(calls) == 1 else 0

        w = self.wave(r, ["cis#5>apply:cis/383"], apply_fn=apply_fn, cred_wait=600)
        self.assertEqual(w._apply("cis", "383"), (0, ""))
        self.assertEqual(len(calls), 2)
        # a plain apply failure is not run again
        calls.clear()
        w2 = self.wave(r, ["cis#5>apply:cis/383"], apply_fn=lambda o, n: (calls.append(1), (1, "", "run failed"))[1],
                       cred_wait=600)
        self.assertEqual(w2._apply("cis", "383"), (1, ""))
        self.assertEqual(len(calls), 1)


if __name__ == "__main__":
    unittest.main()
