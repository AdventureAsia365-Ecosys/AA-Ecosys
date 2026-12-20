"""Tests for ship_merge.py and ship_common.py (AA-1032). Offline: every gh/aws call is scripted.

Run: python -m unittest discover -s tools/github -p 'test_*.py'
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import ship_common
import ship_merge
from ship_common import Result, ShipError, classify_checks, normalize_repo, parse_targets
from ship_fakes import FakeRunner, check, pr, run_row, status_ctx


def js(obj) -> Result:
    return Result(0, json.dumps(obj))


NO_DELETES = Result(0, "[]\n")


class NamesTest(unittest.TestCase):
    def test_project_template_is_known_without_a_local_clone(self):
        import ship_common
        self.assertEqual(normalize_repo("project-template"), "project-template")
        self.assertEqual(normalize_repo("AdventureAsia365-Ecosys/project-template"), "project-template")
        self.assertEqual(normalize_repo("template"), "project-template")
        self.assertEqual(ship_common.default_branch("project-template"), "main")
        self.assertNotIn("project-template", ship_common.QUEUE_REPOS)
        self.assertFalse((ship_common.local_checkout("project-template") / ".git").exists())

    def test_website_is_known_with_its_alias_and_clone(self):
        import ship_common
        # AA-1192 (S298): the commercial site repo; no merge queue, default branch main, checkout under apps/.
        self.assertEqual(normalize_repo("website"), "AA-Website")
        self.assertEqual(normalize_repo("apps/AA-Website"), "AA-Website")
        self.assertEqual(normalize_repo("AdventureAsia365-Ecosys/AA-Website"), "AA-Website")
        self.assertEqual(parse_targets(["website#12"]), [("AA-Website", 12)])
        self.assertEqual(ship_common.default_branch("AA-Website"), "main")
        self.assertNotIn("AA-Website", ship_common.QUEUE_REPOS)
        self.assertEqual(ship_common.local_checkout("AA-Website"), ship_common.ROOT / "apps" / "AA-Website")

    def test_normalize_repo_variants(self):
        self.assertEqual(normalize_repo("AA-Ecosys (root)"), "AA-Ecosys")
        self.assertEqual(normalize_repo("apps/AA-CIS-App"), "AA-CIS-App")
        self.assertEqual(normalize_repo("AdventureAsia365-Ecosys/AA-Booking"), "AA-Booking")
        self.assertEqual(normalize_repo("infra/AA-CIS-Infra"), "AA-CIS-Infra")
        self.assertEqual(normalize_repo("crm"), "AA-Partner")
        self.assertEqual(normalize_repo("tp"), "AA-TripPlanner-Web")
        with self.assertRaises(ShipError):
            normalize_repo("AA-Unknown")

    def test_parse_targets_forms(self):
        self.assertEqual(parse_targets(["AA-CIS-App 1230", "infra#585", "root", "438", "tp #208"]),
                         [("AA-CIS-App", 1230), ("AA-CIS-Infra", 585), ("AA-Ecosys", 438),
                          ("AA-TripPlanner-Web", 208)])
        with self.assertRaises(ShipError):
            parse_targets(["AA-CIS-App"])


class QueueReposTest(unittest.TestCase):
    def test_app_repos_merge_through_the_queue(self):
        # AA-1119: AA-TripPlanner-Web joined the merge queue; Infra and the root repo squash through the App.
        self.assertEqual(ship_common.QUEUE_REPOS,
                         {"AA-CIS-App", "AA-Booking", "AA-Partner", "AA-TripPlanner-Web"})
        self.assertTrue(ship_common.QUEUE_REPOS <= set(ship_common.REPOS))


class ClassifyTest(unittest.TestCase):
    def test_red_non_required_check_is_red(self):
        # S263 #1225: every required check green, the non-required "Migration preflight" red.
        s = classify_checks([check("OpenAPI breaking changes", wf="API contract"), check("Unit tests"),
                             check("Migration preflight", "FAILURE")])
        self.assertEqual(s.red, ["CI / Migration preflight (failure)"])
        self.assertEqual(len(s.green), 2)

    def test_rerun_replaces_older_run_but_latest_cancelled_is_red(self):
        older = check("gitleaks", "CANCELLED", wf="Secret scan", started="2026-11-01T09:00:00Z")
        newer = check("gitleaks", "SUCCESS", wf="Secret scan", started="2026-11-01T09:05:00Z")
        self.assertEqual(classify_checks([older, newer]).red, [])
        self.assertEqual(classify_checks([newer, older]).red, [])
        latest_cancelled = check("gitleaks", "CANCELLED", wf="Secret scan", started="2026-11-01T09:10:00Z")
        self.assertEqual(len(classify_checks([newer, latest_cancelled]).red), 1)

    def test_status_contexts_and_pending(self):
        s = classify_checks([status_ctx("Vercel", "PENDING"), check("Build", None, status="IN_PROGRESS"),
                             status_ctx("Vercel Preview", "FAILURE"), check("Skipped job", "SKIPPED"),
                             check("Neutral job", "NEUTRAL")])
        self.assertEqual(len(s.pending), 2)
        self.assertEqual(s.red, ["Vercel Preview (failure)"])
        self.assertEqual(len(s.green), 2)


class GateAndMergeTest(unittest.TestCase):
    def setUp(self):
        self.out = io.StringIO()
        self._redirect = contextlib.redirect_stdout(self.out)
        self._redirect.__enter__()

    def tearDown(self):
        self._redirect.__exit__(None, None, None)

    def test_refuses_red_check_and_never_merges(self):
        r = FakeRunner().on(("gh", "pr", "view"), js(pr(checks=[check("Unit tests"),
                                                                check("Migration preflight", "FAILURE")])))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-App", 1225)
        self.assertEqual(cm.exception.code, 3)
        self.assertIn("Migration preflight", str(cm.exception))
        self.assertFalse(r.called(ship_common.MERGEQ))
        self.assertFalse(r.called("merge"))

    def test_waits_for_pending_then_merges_through_queue(self):
        pending = pr(checks=[check("Unit tests"), check("Integration", None, status="IN_PROGRESS")])
        r = (FakeRunner()
             .on(("gh", "pr", "view"), js(pending), js(pr()), js(pr()), js(pr(state="MERGED", merge_oid="b" * 40)))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), Result(0, "AA-CIS-App #7 MERGED bbbbbbbb")))
        sha = ship_merge.merge_one(r, "AA-CIS-App", 7, interval=60)
        self.assertEqual(sha, "b" * 40)
        self.assertEqual(r.called(ship_common.MERGEQ), [[ship_common.MERGEQ, "AA-CIS-App", "7"]])
        self.assertGreaterEqual(r.slept, 60)

    def test_non_queue_repo_squashes_the_gated_head_as_the_app(self):
        head = "c" * 40
        r = (FakeRunner()
             .on(("gh", "pr", "view"), js(pr(head=head, base="master")), js(pr(head=head, base="master")),
                 js(pr(state="MERGED", merge_oid="d" * 40, base="master")))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.AS_APP,), Result(0, "")))
        ship_merge.merge_one(r, "AA-Ecosys", 438)
        [call] = r.called(ship_common.AS_APP)
        self.assertEqual(call[:4], [ship_common.AS_APP, "--repos", "AA-Ecosys", "--"])
        self.assertIn("--squash", call)
        self.assertNotIn("--auto", call)
        self.assertEqual(call[call.index("--match-head-commit") + 1], head)

    def test_refusals_draft_base_dirty_deletes(self):
        cases = [(pr(draft=True), "draft"), (pr(base="feat/below"), "base"), (pr(mss="DIRTY"), "DIRTY")]
        for p, word in cases:
            r = FakeRunner().on(("gh", "pr", "view"), js(p)).on(("gh", "api"), NO_DELETES)
            with self.assertRaises(ShipError) as cm:
                ship_merge.merge_one(r, "AA-CIS-Infra", 5)
            self.assertEqual(cm.exception.code, 4)
            self.assertIn(word, str(cm.exception))
        r = FakeRunner().on(("gh", "pr", "view"), js(pr())).on(("gh", "api"), Result(0, '["a.py","b.py"]\n'))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-Infra", 5)
        self.assertIn("deletes 2 file", str(cm.exception))
        r = (FakeRunner().on(("gh", "pr", "view"), js(pr()), js(pr()), js(pr(state="MERGED", merge_oid="e" * 40)))
             .on((ship_common.AS_APP,), Result(0, "")))
        self.assertEqual(ship_merge.merge_one(r, "AA-CIS-Infra", 5, allow_deletes=True), "e" * 40)

    def test_already_merged_and_check_only(self):
        r = FakeRunner().on(("gh", "pr", "view"), js(pr(state="MERGED", merge_oid="f" * 40)))
        self.assertEqual(ship_merge.merge_one(r, "AA-Booking", 3), "f" * 40)
        r = FakeRunner().on(("gh", "pr", "view"), js(pr())).on(("gh", "api"), NO_DELETES)
        self.assertEqual(ship_merge.merge_one(r, "AA-Booking", 3, check_only=True), "")
        self.assertFalse(r.called(ship_common.MERGEQ))

    def test_pending_timeout_and_no_checks(self):
        r = FakeRunner().on(("gh", "pr", "view"), js(pr(checks=[check("Slow", None, status="QUEUED")])))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-Partner", 9, timeout=300, interval=60)
        self.assertEqual(cm.exception.code, 5)
        r = FakeRunner().on(("gh", "pr", "view"), js(pr(checks=[])))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-Partner", 9)
        self.assertEqual(cm.exception.code, 3)
        self.assertIn("no check", str(cm.exception))

    def test_check_stuck_after_its_workflow_finished_is_named_with_the_rerun(self):
        # S314 CIS #1911: the job had ended, GitHub kept its check pending 40 minutes, the tool waited for all of it.
        stuck = pr(checks=[check("Unit tests"), check("lean repo guard", None, wf="Lean guard", status="IN_PROGRESS")])
        r = (FakeRunner().on(("gh", "pr", "view"), js(stuck))
             .on(("gh", "run", "list", "--commit"), js([{**run_row("Lean guard"), "databaseId": 4971}, run_row("CI")])))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-App", 1911, timeout=2400, interval=60)
        self.assertEqual(cm.exception.code, 5)
        self.assertIn("Lean guard / lean repo guard", str(cm.exception))
        self.assertIn("gh run rerun 4971", str(cm.exception))
        self.assertLess(r.slept, 600)

    def test_running_workflow_or_status_context_is_not_stuck(self):
        runs = [run_row("CI", status="in_progress", conclusion=None), run_row("CI", event="push"), run_row("Lean guard")]
        self.assertEqual(ship_common.stuck_checks(["CI / Unit tests", "Vercel"], runs), {})
        self.assertEqual(list(ship_common.stuck_checks(["Lean guard / lean repo guard"], runs)),
                         ["Lean guard / lean repo guard"])

    def test_queue_says_not_merged_but_github_already_merged(self):
        # Lesson S255: mergeq.sh can report "not merged" while the queue has just merged the PR.
        r = (FakeRunner()
             .on(("gh", "pr", "view"), js(pr()), js(pr()), js(pr()), js(pr(state="MERGED", merge_oid="1" * 40)))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), Result(4, "not merged and not in the queue")))
        self.assertEqual(ship_merge.merge_one(r, "AA-CIS-App", 11), "1" * 40)

    def test_merge_failure_is_reported(self):
        r = (FakeRunner().on(("gh", "pr", "view"), js(pr()))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), Result(4, "dropped from the queue")))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-App", 12)
        self.assertEqual(cm.exception.code, 4)
        self.assertIn("dropped from the queue", str(cm.exception))


def queue(*numbers: int) -> Result:
    """The merge-queue entries GraphQL answer with these PR numbers queued."""
    nodes = [{"state": "AWAITING_CHECKS", "position": i + 1, "pullRequest": {"number": n}}
             for i, n in enumerate(numbers)]
    return js({"data": {"repository": {"mergeQueue": {"entries": {"nodes": nodes}}}}})


def group_run(n: int, status: str = "in_progress", conclusion: str | None = None, name: str = "CI") -> dict:
    return {"databaseId": 1000 + n, "name": name, "headBranch": f"gh-readonly-queue/main/pr-{n}-{'c' * 40}",
            "status": status, "conclusion": conclusion}


LEFT = Result(4, "AA-CIS-App #13 not merged and not in the queue (state OPEN, BLOCKED). Group runs:")


class QueueExitTest(unittest.TestCase):
    """S273 (#1248/#1384/#1385/#1387): mergeq.sh printed exit 4 'not merged and not in the queue' while the PR's own
    merge_group CI was still in progress. Before failing, the queue entries and the PR's group runs are read."""

    def setUp(self):
        self.redirect = contextlib.redirect_stdout(io.StringIO())
        self.out = self.redirect.__enter__()

    def tearDown(self):
        self.redirect.__exit__(None, None, None)

    def test_still_a_queue_entry_waits_then_merged(self):
        r = (FakeRunner()
             .on(("gh", "pr", "view"), *[js(pr())] * 6, js(pr(state="MERGED", merge_oid="3" * 40)))
             .on(("graphql",), queue(12, 13))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), LEFT))
        self.assertEqual(ship_merge.merge_one(r, "AA-CIS-App", 13), "3" * 40)
        self.assertIn("queue entry AWAITING_CHECKS at position 2: waiting", self.out.getvalue())
        [q] = r.called("graphql")
        self.assertIn("b=main", q)
        self.assertIn("o=AdventureAsia365-Ecosys", q)

    def test_group_run_in_progress_waits_until_it_finishes(self):
        other = group_run(99)  # another PR's group: not ours
        r = (FakeRunner()
             .on(("gh", "pr", "view"), *[js(pr())] * 7, js(pr(state="MERGED", merge_oid="4" * 40)))
             .on(("graphql",), queue(99))
             .on(("--event", "merge_group"), js([other, group_run(13)]),
                 js([other, group_run(13, "completed", "success")]))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), LEFT))
        self.assertEqual(ship_merge.merge_one(r, "AA-CIS-App", 13), "4" * 40)
        self.assertIn("merge_group run CI in_progress: waiting", self.out.getvalue())
        self.assertEqual(len(r.called("--event", "merge_group")), 2)

    def test_really_left_the_queue_fails_at_once(self):
        r = (FakeRunner()
             .on(("gh", "pr", "view"), js(pr()))
             .on(("graphql",), queue(99))
             .on(("--event", "merge_group"), js([group_run(99), group_run(13, "completed", "failure")]))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), LEFT))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-App", 13)
        self.assertEqual(cm.exception.code, 4)
        self.assertIn("not in the queue", str(cm.exception))
        self.assertNotIn("waiting", self.out.getvalue())

    def test_unreadable_queue_falls_back_to_the_old_failure(self):
        r = (FakeRunner()
             .on(("gh", "pr", "view"), js(pr()))
             .on(("graphql",), Result(1, "", "HTTP 502"))
             .on(("--event", "merge_group"), Result(1, "", "HTTP 502"))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), LEFT))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-App", 13)
        self.assertEqual(cm.exception.code, 4)
        self.assertIn("unreadable", self.out.getvalue())

    def test_held_past_the_queue_timeout_fails(self):
        r = (FakeRunner()
             .on(("gh", "pr", "view"), js(pr()))
             .on(("graphql",), queue(13))
             .on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), LEFT))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-App", 13, queue_timeout=300, interval=60)
        self.assertEqual(cm.exception.code, 4)
        self.assertIn("still held in the merge queue after 300s", self.out.getvalue())

    def test_other_exit_4_reasons_do_not_wait(self):
        # DIRTY / enqueue failed: mergeq.sh's own verdict stands, no queue read.
        r = (FakeRunner().on(("gh", "pr", "view"), js(pr())).on(("gh", "api"), NO_DELETES)
             .on((ship_common.MERGEQ,), Result(4, "AA-CIS-App #13 DIRTY (conflicts with main): not queued")))
        with self.assertRaises(ShipError):
            ship_merge.merge_one(r, "AA-CIS-App", 13)
        self.assertFalse(r.called("graphql"))


class MergeqScriptTest(unittest.TestCase):
    """The same S273 guard inside mergeq.sh itself: run against a scripted `gh` (no network, no real sleep)."""

    def run_mergeq(self, answers: dict) -> subprocess.CompletedProcess:
        tmp = tempfile.TemporaryDirectory(prefix="mergeq-test-")
        self.addCleanup(tmp.cleanup)
        d = Path(tmp.name)
        tools, bin_ = d / "tools", d / "bin"
        tools.mkdir()
        bin_.mkdir()
        shutil.copy(Path(ship_common.MERGEQ), tools / "mergeq.sh")
        (tools / "as-app.sh").write_text("#!/usr/bin/env bash\nshift 3\necho \"queued via app: $*\"\n")
        (d / "answers.json").write_text(json.dumps(answers))
        (bin_ / "sleep").write_text("#!/usr/bin/env bash\nexit 0\n")
        (bin_ / "gh").write_text(FAKE_GH.replace("@ANSWERS@", str(d / "answers.json")))
        for f in (tools / "as-app.sh", bin_ / "sleep", bin_ / "gh"):
            f.chmod(0o755)
        env = dict(os.environ, PATH=f"{bin_}:{os.environ.get('PATH', '')}", MAXWAIT="600")
        return subprocess.run(["bash", str(tools / "mergeq.sh"), "AA-CIS-App", "13"], capture_output=True, text=True,
                              env=env, timeout=60)

    def test_group_run_still_running_keeps_waiting_then_merged(self):
        p = self.run_mergeq({
            "st": ["OPEN||CLEAN|auto", "OPEN||CLEAN|", "OPEN||CLEAN|", "MERGED|" + "5" * 40 + "|CLEAN|"],
            "inq": ["true|AWAITING_CHECKS|1", "false||", "false||"],
            "entries": ["0"], "groupruns": ["1", "0"]})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("still running", p.stdout)
        self.assertIn("MERGED 55555555", p.stdout)

    def test_queue_entry_still_listed_keeps_waiting(self):
        p = self.run_mergeq({
            "st": ["OPEN||CLEAN|auto", "OPEN||CLEAN|", "OPEN||CLEAN|", "MERGED|" + "6" * 40 + "|CLEAN|"],
            "inq": ["true|AWAITING_CHECKS|1", "false||"],
            "entries": ["1"], "groupruns": ["0"]})
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("queue entry", p.stdout)

    def test_really_left_exits_4(self):
        p = self.run_mergeq({
            "st": ["OPEN||CLEAN|auto", "OPEN||BLOCKED|"],
            "inq": ["true|AWAITING_CHECKS|1", "false||"],
            "entries": ["0"], "groupruns": ["0"]})
        self.assertEqual(p.returncode, 4, p.stdout + p.stderr)
        self.assertIn("not merged and not in the queue", p.stdout)


# A scripted `gh` for mergeq.sh: answers each kind of call from answers.json in order (the last answer repeats).
FAKE_GH = r'''#!/usr/bin/env python3
import json, sys
path = "@ANSWERS@"
args = sys.argv[1:]
joined = " ".join(args)
def answer(kind):
    data = json.load(open(path))
    seq = data.get(kind) or [""]
    out = seq.pop(0) if len(seq) > 1 else seq[0]
    data[kind] = seq
    json.dump(data, open(path, "w"))
    print(out)
    sys.exit(0)
if args[:2] == ["pr", "checks"]:
    sys.exit(0)
if args[:2] == ["pr", "view"] and "id" in args:
    answer("id")
if args[:2] == ["pr", "view"]:
    answer("st")
if args[:2] == ["api", "graphql"] and "isInMergeQueue" in joined:
    answer("inq")
if args[:2] == ["api", "graphql"] and "mergeQueue(" in joined:
    answer("entries")
if args[:2] == ["run", "list"] and "headBranch" in joined:
    answer("groupruns")
if args[:2] == ["run", "list"]:
    print("(group runs)")
    sys.exit(0)
print("unexpected gh call: " + joined, file=sys.stderr)
sys.exit(9)
'''


class SettleTest(unittest.TestCase):
    """A green read is confirmed by a second read and by the workflow runs on the head (late checks)."""

    def setUp(self):
        self.redirect = contextlib.redirect_stdout(io.StringIO())
        self.redirect.__enter__()

    def tearDown(self):
        self.redirect.__exit__(None, None, None)

    def test_new_pending_check_on_the_second_read_is_waited_for(self):
        # A `needs:` job registers its check only once it is queued: it shows up on the settle read.
        first = pr(checks=[check("Lint"), check("Unit tests")])
        late_pending = pr(checks=[check("Lint"), check("Unit tests"), check("Apply plan", None, status="QUEUED")])
        late_red = pr(checks=[check("Lint"), check("Unit tests"), check("Apply plan", "FAILURE")])
        r = (FakeRunner().on(("gh", "pr", "view"), js(first), js(late_pending), js(late_red))
             .on(("gh", "api"), NO_DELETES).on((ship_common.MERGEQ,), Result(0, "")))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-CIS-App", 21)
        self.assertEqual(cm.exception.code, 3)
        self.assertIn("Apply plan", str(cm.exception))
        self.assertFalse(r.called(ship_common.MERGEQ))
        self.assertGreaterEqual(r.slept, ship_merge.SETTLE_SECONDS)

    def test_new_green_check_resets_the_settle_read(self):
        first = pr(checks=[check("Lint")])
        more = pr(checks=[check("Lint"), check("Copy guard")])
        r = (FakeRunner().on(("gh", "pr", "view"), js(first), js(more), js(more),
                             js(pr(state="MERGED", merge_oid="9" * 40)))
             .on(("gh", "api"), NO_DELETES).on((ship_common.AS_APP,), Result(0, "")))
        self.assertEqual(ship_merge.merge_one(r, "AA-CIS-Infra", 22), "9" * 40)
        self.assertEqual(len(r.called("gh", "pr", "view")), 4)
        # one settle read of the gate + the GRD-25 freshness read (ship_fresh: the PR's last CI)
        self.assertEqual(len(r.called("--commit")), 2)

    def test_pending_or_red_workflow_run_on_the_head_blocks(self):
        # A workflow_run workflow has no check on the PR yet, but its run on the head commit is queued, then red.
        runs_pending = js([run_row("CI"), run_row("Migration Copy Guard", status="queued", conclusion=None,
                                              event="workflow_run")])
        runs_red = js([run_row("CI"), run_row("Migration Copy Guard", conclusion="failure", event="workflow_run")])
        r = (FakeRunner().on(("gh", "pr", "view"), js(pr(base="master")))
             .on(("gh", "run", "list", "--commit"), runs_pending, runs_red)
             .on(("gh", "api"), NO_DELETES).on((ship_common.AS_APP,), Result(0, "")))
        with self.assertRaises(ShipError) as cm:
            ship_merge.merge_one(r, "AA-Ecosys", 23)
        self.assertEqual(cm.exception.code, 3)
        self.assertIn("Migration Copy Guard (workflow_run) failure", str(cm.exception))
        self.assertFalse(r.called(ship_common.AS_APP))
        self.assertEqual(len(r.called("--commit")), 2)

    def test_superseded_cancelled_run_does_not_block(self):
        runs = [run_row("CI", conclusion="cancelled", created="2026-11-01T09:00:00Z"),
                run_row("CI", created="2026-11-01T09:05:00Z")]
        s = ship_common.classify_runs(runs)
        self.assertEqual((s.red, s.pending), ([], []))
        s = ship_common.classify_runs(list(reversed(runs)) + [run_row("CI", conclusion="cancelled",
                                                                        created="2026-11-01T09:10:00Z")])
        self.assertEqual(s.red, ["CI (pull_request) cancelled"])

    def test_same_second_twin_is_ordered_by_run_id(self):
        # gh run list is newest first; a cancelled twin created in the same second must not hide the green run.
        green = dict(run_row("API contract", created="2026-11-16T05:00:00Z"), databaseId=43604071960)
        cancelled = dict(run_row("API contract", conclusion="cancelled", created="2026-11-16T05:00:00Z"),
                         databaseId=43604071839)
        for runs in ([green, cancelled], [cancelled, green]):
            s = ship_common.classify_runs(runs)
            self.assertEqual((s.red, s.pending, s.green), ([], [], ["API contract (pull_request)"]))


class RunTargetsTest(unittest.TestCase):
    def test_one_red_one_green_in_parallel(self):
        def view(argv):
            n = argv[argv.index("view") + 1]
            if n == "1":
                return js(pr(1, checks=[check("Migration preflight", "FAILURE")]))
            return js(pr(2, base="master", state="MERGED" if r.called(ship_common.AS_APP) else "OPEN",
                         merge_oid="2" * 40))
        r = FakeRunner().on(("gh", "pr", "view"), view).on(("gh", "api"), NO_DELETES).on(
            (ship_common.AS_APP,), Result(0, ""))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = ship_merge.run_targets(r, [("AA-CIS-App", 1), ("AA-Ecosys", 2)])
        self.assertEqual(code, 3)
        self.assertIn("AA-Ecosys#2: ok - MERGED 22222222", out.getvalue())
        self.assertFalse(r.called(ship_common.MERGEQ))

    def test_serial_stops_at_first_failure(self):
        r = FakeRunner().on(("gh", "pr", "view"), js(pr(checks=[check("Unit tests", "FAILURE")])))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = ship_merge.run_targets(r, [("AA-Booking", 1), ("AA-Booking", 2)], serial=True)
        self.assertEqual(code, 4)
        self.assertIn("AA-Booking#2: exit 4 - AA-Booking#2 skipped", out.getvalue())
        self.assertEqual(len(r.called("gh", "pr", "view")), 1)


class MfaTest(unittest.TestCase):
    """AA-1004 S305: the default profile is the Identity Center one (aa365-sso). Hermetic: an empty AWS config, no
    AA_AWS_PROFILE and an empty sign-in cache, so the real ~/.aws never decides the outcome."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="ship-mfa-")
        cfg = Path(self._tmp.name) / "config"
        cfg.write_text("", encoding="utf-8")
        env = {k: v for k, v in os.environ.items() if k != "AA_AWS_PROFILE"}
        env["AWS_CONFIG_FILE"] = str(cfg)
        self._env = mock.patch.dict(os.environ, env, clear=True)
        self._env.start()

    def tearDown(self):
        self._env.stop()
        self._tmp.cleanup()

    def test_reads_only_expiration_and_prints_no_secret(self):
        secret = "SECRETVALUE-not-to-print"
        creds = {"Version": 1, "AccessKeyId": "AKIAEXAMPLE", "SecretAccessKey": secret, "SessionToken": secret,
                 "Expiration": "2026-10-28T03:20:00+00:00"}
        r = FakeRunner().on(("aws", "configure", "export-credentials"), js(creds))
        r.t = 1_793_156_400.0  # 2026-10-28T03:00:00Z: 20 minutes left on the credentials
        # AA-1420 (S313): the MFA profile keeps the minutes warning; its credentials end with the session
        os.environ["AA_AWS_PROFILE"] = "aa365-admin"
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ship_common.warn_mfa(r, need_minutes=30)
        self.assertIn("MFA session aa365-admin ends in 20 min", out.getvalue())
        self.assertIn("aws sts get-caller-identity --profile aa365-admin", out.getvalue())
        self.assertNotIn(secret, out.getvalue())
        self.assertNotIn("AKIA", out.getvalue())

    def test_sso_profile_gets_no_false_expiry_warning(self):
        # AA-1420 (S313): the SSO profile's 1 h role credentials are renewed by the CLI; 20 minutes left on them is
        # not the end of the sign-in, so no warning
        creds = {"Version": 1, "AccessKeyId": "AKIAEXAMPLE", "Expiration": "2026-10-28T03:20:00+00:00"}
        r = FakeRunner().on(("aws", "configure", "export-credentials"), js(creds))
        r.t = 1_793_156_400.0
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ship_common.warn_mfa(r, need_minutes=60)
        self.assertEqual(out.getvalue(), "")

    def test_session_start_line(self):
        r = FakeRunner().on(("aws",), js({"Expiration": "2026-10-28T08:00:00+00:00", "SessionToken": "x" * 20}))
        r.t = 1_793_156_400.0  # 03:00Z
        code, line = ship_common.sts_expiry_line(r, "aa365-admin")
        self.assertEqual(code, 0)
        self.assertIn("(2026-10-28T08:00Z), 300 min left; remind the tech lead at", line)
        self.assertNotIn("x" * 20, line)
        code, line = ship_common.sts_expiry_line(r)
        self.assertEqual(code, 0)
        self.assertIn("SSO aa365-sso: signed in", line)
        self.assertNotRegex(line, r"min left|remind the|ends ")
        code, line = ship_common.sts_expiry_line(FakeRunner().on(("aws",), Result(255, "", "expired")))
        self.assertEqual(code, 1)
        self.assertIn("SSO aa365-sso: expired or not signed in", line)
        self.assertIn("aws sso login --sso-session aa-mgmt-sso --no-browser", line)
        code, line = ship_common.sts_expiry_line(FakeRunner().on(("aws",), Result(255, "", "expired")), "aa365-admin")
        self.assertEqual(code, 1)
        self.assertIn("MFA aa365-admin: expired", line)
        self.assertIn("aws sts get-caller-identity --profile aa365-admin", line)

    def test_expired_session_warns(self):
        r = FakeRunner().on(("aws",), Result(255, "", "token expired"))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            ship_common.warn_mfa(r)
        self.assertIn("expired or unreadable", out.getvalue())


if __name__ == "__main__":
    unittest.main()
