"""AA-1299: tests of tools/ux/ux_report.py on invented result files (no network, no gh, no AWS).

Run: python3 -m unittest discover -s tools/ux -p 'test_*.py'
"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ux_report as ux  # noqa: E402

FIXED_NOW = datetime(2026, 12, 10, 9, 0, tzinfo=timezone.utc)


def _run(clicks: int, ms: int, ok: bool = True, steps: list | None = None, **extra) -> dict:
    steps = steps if steps is not None else [
        {"name": "Start page", "clicks": 0, "fields": 0, "ms": ms // 2, "path": "/home"},
        {"name": "Open a trip", "clicks": clicks, "fields": 0, "ms": ms - ms // 2, "path": "/pipeline/<id>"},
    ]
    return {"ok": ok, "clicks": clicks, "fields": 0, "ms": ms, "steps": steps, **extra}


def _file(journeys: list[dict], release: str = "a1b2c3d4e5f6a7b8", measured_at: str = "2026-12-10T02:00:00Z",
          repo: str = "AA-Partner") -> dict:
    return {"schema": ux.SCHEMA, "repo": repo, "release": release, "host": "https://agency.example.test",
            "measured_at": measured_at, "runner": "ci", "journeys": journeys}


def _journey(jid: str = "crm.pipeline_trip", runs: list | None = None, app: str = "crm") -> dict:
    return {"id": jid, "title": "Home to a trip", "app": app, "role": "agency owner",
            "identity": "E2E owner (synthetic agency)", "start": "/home", "end": "/pipeline/<id>",
            "runs": runs if runs is not None else [_run(3, 6000), _run(3, 4000)]}


BASELINE = {
    "schema": "ux-baseline.v1",
    "journeys": {
        "cis.morning_check": {"hand": {"clicks": 8}, "target": {"clicks": 3}},
        "crm.pipeline_trip": {"hand": {"clicks": 3, "time_s": 7.1, "step": "Open a trip"}, "target": {"clicks": None}},
        "studio.publish": {"hand": {"clicks": None}, "target": {"clicks": None}},
    },
}


class ValidateTest(unittest.TestCase):
    def test_a_good_file_passes(self):
        doc = _file([_journey()])
        self.assertIs(ux.validate(doc, "x"), doc)

    def test_shape_errors_are_named(self):
        cases = {
            "schema": lambda d: d.update(schema="ux-measure.v0"),
            "runner": lambda d: d.update(runner="laptop"),
            "<app>.<task>": lambda d: d["journeys"][0].update(id="Pipeline Trip"),
            "app must be": lambda d: d["journeys"][0].update(app="tripplanner"),
            "not a count": lambda d: d["journeys"][0]["runs"][0].update(clicks=-1),
            "query string": lambda d: d["journeys"][0]["runs"][0]["steps"][0].update(path="/pipeline?client=x"),
            "no runs": lambda d: d["journeys"][0].update(runs=[]),
        }
        for needle, mutate in cases.items():
            doc = _file([_journey()])
            mutate(doc)
            with self.subTest(needle=needle), self.assertRaisesRegex(ux.ReportError, needle):
                ux.validate(doc, "x")


class SummaryTest(unittest.TestCase):
    def test_medians_per_journey_and_step(self):
        row = ux.summarise(_journey(runs=[_run(3, 6000), _run(3, 4000)]))
        self.assertEqual(row["clicks"], 3)
        self.assertTrue(row["stable"])
        self.assertEqual(row["time_s"], 5.0)
        self.assertEqual([s["time_s"] for s in row["steps"]], [2.5, 2.5])
        self.assertEqual(row["slowest_step"]["name"], "Open a trip")

    def test_runs_that_disagree_or_fail_are_unstable(self):
        row = ux.summarise(_journey(runs=[_run(3, 6000), _run(4, 4000)]))
        self.assertEqual(row["clicks"], [3, 4])
        self.assertFalse(row["stable"])
        row = ux.summarise(_journey(runs=[_run(3, 6000), _run(0, 0, ok=False, steps=[], error="no card")]))
        self.assertEqual((row["ok_runs"], row["runs"], row["stable"], row["error"]), (1, 2, False, "no card"))

    def test_the_hand_timed_step_is_compared_with_that_step(self):
        steps = [{"name": "Start page", "clicks": 0, "fields": 0, "ms": 6000, "path": "/home"},
                 {"name": "Open a trip", "clicks": 1, "fields": 0, "ms": 6600, "path": "/pipeline/<id>"}]
        row = ux.summarise(_journey(runs=[_run(3, 12600, steps=steps)]))
        ux.compare(row, BASELINE["journeys"]["crm.pipeline_trip"], None)
        self.assertEqual(row["time_change_vs_hand_s"], -0.5)
        self.assertEqual(row["click_change_vs_hand"], 0)
        self.assertEqual(row["target_status"], "no target")

    def test_target_status(self):
        base = BASELINE["journeys"]["cis.morning_check"]
        for clicks, want in ((3, "meets"), (2, "meets"), (4, "over")):
            row = ux.compare(ux.summarise(_journey("cis.morning_check", [_run(clicks, 2000)], "cis")), base, None)
            self.assertEqual(row["target_status"], want, clicks)
        failed = ux.summarise(_journey("cis.morning_check", [_run(0, 0, ok=False, steps=[], error="x")], "cis"))
        self.assertEqual(ux.compare(failed, base, None)["target_status"], "not measured")


class BuildTest(unittest.TestCase):
    def test_rows_follow_the_baseline_order_and_the_latest_file_wins(self):
        old = _file([_journey(runs=[_run(5, 9000)])], release="0000000000000000", measured_at="2026-12-09T02:00:00Z")
        new = _file([_journey()])
        cis = _file([_journey("cis.morning_check", [_run(3, 2000)], "cis")], repo="AA-CIS-App",
                    release="c0ffee00c0ffee00")
        report = ux.build([new, cis, old], BASELINE, "S310", now=lambda: FIXED_NOW)
        self.assertEqual([r["id"] for r in report["rows"]], ["cis.morning_check", "crm.pipeline_trip"])
        self.assertEqual(report["rows"][1]["clicks"], 3)
        self.assertEqual(report["releases"], {"AA-CIS-App": "c0ffee00", "AA-Partner": "a1b2c3d4"})
        self.assertEqual(report["missing"], ["studio.publish"])
        self.assertEqual(report["generated_at"], "2026-12-10T09:00:00Z")

    def test_the_previous_release_gives_the_difference(self):
        first = ux.build([_file([_journey(runs=[_run(4, 9000)])])], BASELINE, "R1", now=lambda: FIXED_NOW)
        second = ux.build([_file([_journey()])], BASELINE, "R2", previous=first, now=lambda: FIXED_NOW)
        self.assertEqual(second["rows"][0]["vs_previous"], {"release": "a1b2c3d4e5f6", "clicks": -1, "time_s": -4.0})
        self.assertIn("| -1 clicks, -4 s |", ux.markdown(second))


class PageTest(unittest.TestCase):
    PAGE = f"# UX\n\nIntro.\n\n{ux.START}\nNo release measured yet.\n{ux.END}\n\nAfter.\n"

    def _report(self, label: str, clicks: int = 3) -> dict:
        return ux.build([_file([_journey(runs=[_run(clicks, 5000)])])], BASELINE, label, now=lambda: FIXED_NOW)

    def test_newest_first_and_same_label_replaced(self):
        page = ux.update_page(self.PAGE, self._report("R1"))
        self.assertNotIn("No release measured yet.", page)
        page = ux.update_page(page, self._report("R2"))
        self.assertLess(page.index("### R2 ("), page.index("### R1 ("))
        page = ux.update_page(page, self._report("R2", clicks=4))
        self.assertEqual(page.count("### R2 ("), 1)
        self.assertIn("| 4 |", page.split("### R1 (")[0])
        self.assertTrue(page.startswith("# UX\n\nIntro.\n\n"))
        self.assertTrue(page.endswith(f"{ux.END}\n\nAfter.\n"))

    def test_a_page_without_the_block_is_refused(self):
        with self.assertRaisesRegex(ux.ReportError, "release"):
            ux.update_page("# UX\n", self._report("R1"))

    def test_the_markdown_names_errors_and_observations(self):
        runs = [_run(3, 4000, observed={"today_platform": 2}), _run(0, 0, ok=False, steps=[], error="timeout")]
        report = ux.build([_file([_journey(runs=runs)])], BASELINE, "R1", now=lambda: FIXED_NOW)
        md = ux.markdown(report)
        self.assertIn("did not reach its end: timeout", md)
        self.assertIn("saw: today_platform 2", md)
        self.assertIn("no (1/2 ok)", md)
        self.assertIn("`studio.publish` was not measured", md)


class FilesTest(unittest.TestCase):
    def test_folders_are_read_and_reports_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            sub = Path(tmp, "AA-Partner")
            sub.mkdir()
            (sub / "crm-pipeline-trip.json").write_text(json.dumps(_file([_journey()])), encoding="utf-8")
            (Path(tmp) / "report.json").write_text(json.dumps({"schema": ux.REPORT_SCHEMA}), encoding="utf-8")
            docs = ux.load_files([tmp])
            self.assertEqual(len(docs), 1)
            with self.assertRaisesRegex(ux.ReportError, "not found"):
                ux.load_files([str(sub / "missing-folder")])
            empty = Path(tmp, "empty")
            empty.mkdir()
            with self.assertRaisesRegex(ux.ReportError, "no ux-measure"):
                ux.load_files([str(empty)])

    def test_the_committed_baseline_names_every_journey_of_the_apps(self):
        base = ux.load_baseline()
        self.assertEqual(set(base["journeys"]), {
            "cis.morning_check", "cis.review_decision", "booking.owner_profit", "crm.pipeline_trip", "studio.publish"})
        for jid, entry in base["journeys"].items():
            self.assertIn("source", entry["hand"], jid)
            self.assertIn("source", entry["target"], jid)

    def test_the_cli_builds_and_writes_the_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = Path(tmp, "r.json")
            res.write_text(json.dumps(_file([_journey()])), encoding="utf-8")
            page = Path(tmp, "page.md")
            page.write_text(PageTest.PAGE, encoding="utf-8")
            report = Path(tmp, "report.json")
            self.assertEqual(ux.main(["build", "--input", str(res), "--label", "R1", "--json", str(report),
                                      "--markdown", str(Path(tmp, "r.md"))]), 0)
            self.assertEqual(ux.main(["page", "--report", str(report), "--page", str(page), "--check"]), 1)
            self.assertEqual(ux.main(["page", "--report", str(report), "--page", str(page)]), 0)
            self.assertEqual(ux.main(["page", "--report", str(report), "--page", str(page), "--check"]), 0)
            self.assertEqual(ux.main(["build", "--input", str(Path(tmp, "none")), "--label", "R"]), 2)


class FetchTest(unittest.TestCase):
    def test_the_newest_run_with_the_artifact_is_downloaded(self):
        calls: list[list[str]] = []
        artifacts = {"11": [], "12": ["ux-measure-partner-12"], "21": ["ux-measure-cis-21"]}

        def runner(args: list[str]) -> str:
            calls.append(args)
            if args[:2] == ["run", "list"]:
                repo = args[3]
                return json.dumps([{"databaseId": 21}] if repo.endswith("AA-CIS-App") else
                                  [{"databaseId": 11}, {"databaseId": 12}])
            if args[0] == "api":
                run_id = args[1].split("/")[-2]
                return json.dumps(artifacts[run_id])
            return ""

        with tempfile.TemporaryDirectory() as tmp:
            got = ux.fetch(tmp, runner=runner)
        self.assertEqual([Path(g).name for g in got], ["AA-CIS-App", "AA-Partner"])
        downloads = [c for c in calls if c[:2] == ["run", "download"]]
        self.assertEqual([c[2] for c in downloads], ["21", "12"])
        self.assertTrue(all(c[0] in ("run", "api") for c in calls))  # reads only: list, artifacts, download


if __name__ == "__main__":
    unittest.main()
