"""Tests for tools/tour-sync/check.py (AA-1428). Run: python3 tools/tour-sync/test_check.py   (offline, stdlib only)

The recorder on good, failed, cut, old and missing outputs; the queue and the running process that mean "wait"; the
shipped checks against the schema reference. Invented outputs and ids; nothing here reaches AWS or a database.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402

ts = check.tour_state
ROOT = HERE.parents[1]
GOOD = "Q_COLUMNS count\n{}\nQ_ROWS shown=1 more=no\n"


def job(rows=(("booking_live_tour_without_plan", 0, True), ("soft_key_trip_plans_tour", 0, False)), minutes=-5.0,
        status="succeeded") -> str:
    """A tools/db output of a `reads: job` query: the newest run of an app's check job (invented check ids)."""
    at = (ts.now() + timedelta(minutes=minutes)).strftime("%Y%m%dT%H%M%S")
    lines = [f"{status} | {at} | {i} | {n} | {g} | catalogue" for i, n, g in rows] or []
    return ("Q_COLUMNS status | run_at | id | count | gate | datasets\n" + "".join(x + "\n" for x in lines)
            + f"Q_ROWS shown={len(lines)} more=no\n")


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.out = self.root / ".tmp-session" / "ecsx"
        self.out.mkdir(parents=True)
        (self.root / "proc").mkdir()
        patch = mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(self.root)})
        patch.start()
        self.addCleanup(patch.stop)
        self.state = ts.state_dir()
        self.queue, self.steps = check.steps_of(HERE)

    def change(self, minutes: int = -60) -> None:
        """A tour change that many minutes from now."""
        ts.add_change(self.state, "text", "ecsx repair.py APPLY=1", ["AA-9001"])
        rows = ts.changes(self.state)
        rows[-1]["changed_at"] = ts.iso(ts.now() + timedelta(minutes=minutes))
        ts.write(self.state / "pending.json", {"version": 1, "changes": rows})

    def planned(self, minutes: int = -30) -> None:
        ts.write(self.state / "plan.json", {"issued_at": ts.iso(ts.now() + timedelta(minutes=minutes))})

    def output(self, c: check.Check, text: str = GOOD.format(0), minutes: float = -10) -> Path:
        stamp = (ts.now() + timedelta(minutes=minutes)).strftime("%Y%m%dT%H%M%S")
        p = self.out / f"{stamp}-4242-{c.script}.out"
        p.write_text(text, encoding="utf-8")
        return p

    def outputs(self, **texts) -> None:
        for n, c in enumerate(self.steps):
            self.output(c, texts.get(c.id, self.passing(c)), -10 + n / 10)

    @staticmethod
    def passing(c: check.Check) -> str:
        """What a good run prints: a job check of one app never answers for another app's ids."""
        if c.reads != "job":
            return GOOD.format(0)
        return job() if c.service == "booking" else job(rows=((c.id, 0, True),))

    def record(self) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                rc = check.record(self.state, [self.out])
            except check.Refused as e:
                return check.REFUSED, str(e)
        return rc, out.getvalue() + err.getvalue()

    def last(self) -> dict:
        return ts.read(self.state / "last-check.json")


class Record(Case):
    def test_good_outputs_pass_and_clear_the_change(self):
        self.change()
        self.planned()
        self.outputs()
        rc, text = self.record()
        self.assertEqual(rc, check.OK, text)
        self.assertEqual(ts.owed(self.state), [])
        last = self.last()
        self.assertEqual(last["result"], "PASS")
        # the time of the result is the oldest output, not the time of the recording
        self.assertAlmostEqual((ts.now() - ts.parse_time(last["oldest_output_at"])).total_seconds(), 600, delta=30)
        self.assertNotIn("atoms", last["not_covered"])
        self.assertIn("routes", last["not_covered"])

    def test_a_count_above_zero_fails_and_names_the_repair(self):
        self.change()
        self.planned()
        bad = self.steps[-1]
        self.outputs(**{bad.id: GOOD.format(7)})
        rc, text = self.record()
        self.assertEqual(rc, check.FAILED)
        self.assertIn(bad.repair, text)
        self.assertEqual(self.last()["result"], "FAIL")
        self.assertEqual(len(ts.owed(self.state)), 1)

    def test_an_unmarked_agency_copy_of_a_replaced_tour_fails_until_it_is_marked(self):
        self.change()
        self.planned()
        self.outputs(cis_agency_copy_not_marked=GOOD.format(1))
        rc, text = self.record()
        self.assertEqual(rc, check.FAILED, text)
        self.assertIn("cis_agency_copy_not_marked", text)
        self.assertIn("/recheck", text)
        self.assertTrue(ts.owed(self.state))
        for old in self.out.glob("*.out"):
            old.unlink()
        self.outputs()
        self.assertEqual(self.record()[0], check.OK)
        self.assertEqual(ts.owed(self.state), [])

    def test_unusable_outputs_are_refused_and_write_nothing(self):
        self.change()
        self.planned()
        target = self.steps[-1]
        for text, why in (("", "cut"), ("Q_COLUMNS count\n0\n", "cut"), ("Q_ERROR UndefinedTableError sqlstate=42P01\n", "failed"),
                          ("Q_REFUSED no statement\n", "failed"), ("Q_COLUMNS count\n0\nQ_ROWS shown=2 more=no\n", "missing"),
                          ("Q_COLUMNS count\n0\nQ_ROWS shown=1 more=yes\n", "missing"), ("Q_COLUMNS count\nQ_ROWS shown=0 more=no\n", "at least one"),
                          ("Q_COLUMNS n\n0\nQ_ROWS shown=1 more=no\n", "named count"), ("Q_COLUMNS count\n1…\nQ_ROWS shown=1 more=no\n", "not a number"),
                          ("Q_COLUMNS count\nNULL\nQ_ROWS shown=1 more=no\n", "not a number")):
            with self.subTest(text=text):
                self.outputs(**{target.id: text})
                rc, said = self.record()
                self.assertEqual(rc, check.REFUSED)
                self.assertIn(why, said)
                self.assertEqual(self.last(), {})
                for p in self.out.iterdir():
                    p.unlink()

    def test_the_newest_output_counts_even_when_it_failed(self):
        self.change()
        self.planned()
        self.outputs()
        self.output(self.steps[-1], "Q_ERROR Timeout sqlstate=57014\n", -1)
        self.assertEqual(self.record()[0], check.REFUSED)

    def test_missing_and_old_outputs(self):
        self.change()
        self.assertIn("no plan", self.record()[1])
        self.planned()
        self.outputs()
        self.output(self.steps[-1]).unlink()
        for p in self.out.glob(f"*{self.steps[-1].script}*"):
            p.unlink()
        self.assertIn(f"{self.steps[-1].id}: no output", self.record()[1])
        self.output(self.steps[-1], minutes=-40)
        self.assertIn("older than the plan", self.record()[1])
        self.outputs()
        self.change(-5)
        self.assertIn("tours changed after", self.record()[1])

    def test_queue_not_empty_means_wait(self):
        self.change()
        self.planned()
        self.outputs(queue=GOOD.format(12))
        rc, text = self.record()
        self.assertEqual(rc, check.WAIT)
        self.assertIn("12 job(s)", text)
        self.assertEqual(self.last(), {})

    def test_a_check_taken_before_the_queue_probe_is_refused(self):
        self.change()
        self.planned()
        self.outputs()
        self.output(self.queue, minutes=-2)
        self.assertIn("before the queue probe", self.record()[1])

    def test_grouped_rows_are_summed(self):
        text = "Q_COLUMNS country | count\nXA | 0\nXB | 3\nQ_ROWS shown=2 more=no\n"
        self.assertEqual(check.count_of(text), 3)
        self.assertEqual(check.count_of("ecsx: note\n" + text.replace("3", "0", 1)), 0)

    def test_a_broken_pending_file_is_repaired_by_a_pass(self):
        self.state.mkdir(parents=True)
        path = self.state / "pending.json"
        path.write_text("{broken", encoding="utf-8")
        os.utime(path, ((ts.now() - timedelta(hours=1)).timestamp(),) * 2)
        self.planned()
        self.outputs()
        self.assertEqual(self.record()[0], check.OK)
        self.assertEqual(json.loads(path.read_text())["changes"], [])


class ScheduledJob(Case):
    """AA-1473: Booking runs its checks as bk_tour_sync_check; the tool reads the newest run."""

    def setUp(self):
        super().setUp()
        self.job = next(c for c in self.steps if c.id == "booking_scheduled_job")
        self.change()
        self.planned()

    def test_a_passing_run_records_each_check_of_the_job_and_an_orphan_count_only_informs(self):
        self.outputs(**{self.job.id: job(rows=(("booking_live_tour_without_plan", 0, True),
                                               ("soft_key_trip_plans_tour", 3, False)))})
        rc, text = self.record()
        self.assertEqual(rc, check.OK, text)
        self.assertIn("INFO  booking/soft_key_trip_plans_tour: 3", text)
        rows = {r["id"]: r for r in self.last()["checks"]}
        self.assertEqual(rows["soft_key_trip_plans_tour"], {**rows["soft_key_trip_plans_tour"], "count": 3,
                                                             "result": "INFO", "gate": False, "service": "booking"})
        self.assertNotIn(self.job.id, rows)
        self.assertEqual(ts.owed(self.state), [])

    def test_a_gated_count_fails_and_names_the_check_file(self):
        self.outputs(**{self.job.id: job(rows=(("booking_live_tour_without_plan", 2, True),))})
        rc, text = self.record()
        self.assertEqual(rc, check.FAILED, text)
        self.assertIn("tour_sync_checks/booking_live_tour_without_plan.sql", text)
        self.assertEqual(len(ts.owed(self.state)), 1)

    def test_a_crm_pass_that_began_before_the_change_means_wait(self):
        """AA-1488: 20 of 24 new tours were in the CRM while every check said 0; its last full pass was older."""
        crm = next(c for c in self.steps if c.id == "crm_catalog_full_pass")
        self.outputs(**{crm.id: job(rows=((crm.id, 0, True),), minutes=-180)})
        rc, text = self.record()
        self.assertEqual(rc, check.WAIT, text)
        self.assertEqual(len(ts.owed(self.state)), 1)

    def test_a_run_older_than_the_probe_or_the_plan_means_wait(self):
        for minutes in (-12, -40):
            with self.subTest(minutes=minutes):
                self.outputs(**{self.job.id: job(minutes=minutes)})
                rc, text = self.record()
                self.assertEqual(rc, check.WAIT, text)
                self.assertIn("after the next scheduled run", text)
                self.assertEqual(self.last(), {})

    def test_unusable_runs_are_refused(self):
        mixed = job().replace("succeeded | ", "failed | ", 1)
        for text, why in ((job(rows=()), "not run yet"), (job(status="failed", rows=(("x_failed", 0, True),)), "failed"),
                          (mixed, "one run"), (job(rows=(("Bad Id", 0, True),)), "cannot be read"),
                          (GOOD.format(0), "columns"), (job().replace("True", "maybe"), "cannot be read")):
            with self.subTest(why=why):
                self.outputs(**{self.job.id: text})
                rc, said = self.record()
                self.assertEqual(rc, check.REFUSED, said)
                self.assertIn(why, said)
                self.assertEqual(self.last(), {})
                for p in self.out.iterdir():
                    p.unlink()


class Plan(Case):
    def run_plan(self) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = check.plan(self.state, proc=self.root / "proc")
        return rc, out.getvalue()

    def test_prints_the_queue_first_and_the_names_tools_db_gives(self):
        rc, text = self.run_plan()
        self.assertEqual(rc, check.OK)
        self.assertLess(text.index("queue.sql"), text.index("tour-sync/checks/"))
        self.assertTrue(ts.read(self.state / "plan.json")["issued_at"])
        for c in self.steps:
            with mock.patch.dict(os.environ, {"CLAUDE_PROJECT_DIR": str(ROOT)}):  # the real PII guard accepts it too
                path, _ = check.q_build.build(check.SERVICES[c.service], c.path.read_text(encoding="utf-8"),
                                              out_dir=self.root / "q")
            self.assertEqual(path.stem, c.script)
            self.assertIn(f"{c.script}.py", text)

    def test_waits_for_a_change_that_still_runs_on_this_machine(self):
        helper = self.root / ".tmp-session" / "regen.cjs"
        helper.write_text("await call(page, 'POST', '/run-tour-async', {});\n", encoding="utf-8")
        d = self.root / "proc" / "999999"
        d.mkdir()
        (d / "cmdline").write_bytes(b"node\0.tmp-session/regen.cjs\0")
        (d / "cwd").symlink_to(self.root)
        rc, text = self.run_plan()
        self.assertEqual(rc, check.WAIT)
        self.assertIn("regen.cjs (pid 999999)", text)
        self.assertEqual(ts.read(self.state / "plan.json"), {})


class SmallModes(Case):
    def main(self, *argv: str) -> int:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return check.main(list(argv))

    def test_wait_and_issue(self):
        soon, far = ts.iso(ts.now() + timedelta(hours=3)), ts.iso(ts.now() + timedelta(days=30))
        self.assertEqual(self.main("wait", "--until", soon, "--why", "s1 jobs"), check.REFUSED)  # nothing owed
        self.change()
        self.assertEqual(self.main("wait", "--until", soon, "--why", "s1 jobs"), check.OK)
        self.assertTrue(ts.waiting(ts.changes(self.state)[0]))
        for until, why in ((far, "s1 jobs"), ("2020-01-01", "s1 jobs"), ("soon", "s1 jobs"), (soon, "x")):
            self.assertEqual(self.main("wait", "--until", until, "--why", why), check.REFUSED)
        self.assertEqual(self.main("issue", "AA-9002"), check.OK)
        self.assertEqual(ts.changes(self.state)[0]["issues"], ["AA-9001", "AA-9002"])
        self.assertEqual(self.main("issue", "9002"), check.REFUSED)
        for _ in range(8):  # an added issue stays when the command runs again and names others
            ts.add_change(self.state, "text", "ecsx repair.py APPLY=1", [f"AA-{8000 + n}" for n in range(8)])
        self.assertIn("AA-9002", ts.changes(self.state)[0]["issues"])
        self.assertEqual(self.main("status"), check.FAILED)


    def test_a_wrong_issue_is_removed_with_a_reason_and_stays_in_the_record(self):
        self.change()
        self.assertEqual(self.main("issue", "AA-9001", "--remove"), check.REFUSED)  # no reason
        self.assertEqual(self.main("issue", "AA-9002", "--remove", "--why", "only cited"), check.REFUSED)  # not named
        self.assertEqual(self.main("issue", "AA-9001", "--remove", "--why", "only cited"), check.OK)
        self.assertEqual(ts.changes(self.state)[0]["issues"], [])
        self.change()  # the command runs again and names it again
        self.assertEqual(ts.changes(self.state)[0]["issues"], [])
        self.planned()
        self.outputs()
        self.assertEqual(self.record()[0], check.OK)
        self.assertEqual([(r["issue"], r["why"]) for r in self.last()["issues_removed"]], [("AA-9001", "only cited")])

    def test_adding_an_issue_again_undoes_its_removal(self):
        self.change()
        self.main("issue", "AA-9001", "--remove", "--why", "only cited")
        self.assertEqual(self.main("issue", "AA-9001"), check.OK)
        self.assertEqual((ts.changes(self.state)[0]["issues"], ts.changes(self.state)[0]["removed"]), (["AA-9001"], {}))


class ShippedChecks(unittest.TestCase):
    def test_definitions_load_and_bad_ones_are_refused(self):
        _, steps = check.steps_of(HERE)
        self.assertEqual(len({c.script for c in steps}), len(steps))
        head = "-- id: x\n-- service: cis\n-- compares: c\n-- needs_empty_queue: no\n-- repair: r\n"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.sql"
            for text in ("SELECT 1", head.replace("cis", "other") + "SELECT 1", head.replace("id: x", "id: y") + "SELECT 1",
                         head.replace(": no", ": maybe") + "SELECT 1", head + "DELETE FROM t", head + "SELECT 1; SELECT 2",
                         head + "-- reads: rows\nSELECT 1"):
                p.write_text(text, encoding="utf-8")
                with self.assertRaises(check.Refused, msg=text):
                    check.load(p)

    def test_tables_are_in_the_schema_reference_and_job_kinds_in_the_register(self):
        reference = (ROOT / "docs/architecture/db-schema-reference.md").read_text(encoding="utf-8")
        kinds = (ROOT / "docs/ops/job-kinds.md").read_text(encoding="utf-8")
        for p in (HERE / "queue.sql", *(HERE / "checks").glob("*.sql")):
            for table in re.findall(r"(?<!DISTINCT)\s(?:FROM|JOIN)\s+(\w+\.\w+)", p.read_text(encoding="utf-8")):
                self.assertIn(f"### `{table}`", reference, p.name)
        listed = re.search(r"kind IN \((.*)\)", (HERE / "queue.sql").read_text(encoding="utf-8"), re.S).group(1)
        for kind in re.findall(r"'(\w+)'", listed):
            self.assertIn(f"`{kind}`", kinds)

    def test_the_hook_knows_the_job_kinds_of_the_queue_probe(self):
        import tour_change_patterns as pat

        listed = re.search(r"kind IN \((.*)\)", (HERE / "queue.sql").read_text(encoding="utf-8"), re.S).group(1)
        self.assertEqual(sorted(re.findall(r"'(\w+)'", listed)), sorted(k for names in pat.JOB_KINDS.values() for k in names))

    def test_datasets_use_the_names_of_the_hook(self):
        import tour_change_patterns as pat

        for c in check.steps_of(HERE)[1]:
            self.assertLessEqual(set(c.datasets), set(pat.TEXT), c.id)


if __name__ == "__main__":
    unittest.main()
