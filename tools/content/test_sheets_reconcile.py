"""AA-1415 phase 1 — tools/content/sheets_reconcile.py on invented sheet and CIS records: title normalising, the
score (never an exact string alone), one-to-one assignment with active CIS tours before retired and trashed ones, the
CIS state (lifecycle_stage retired / phasing_out, master inactive), cross-border candidates, field differences, the
removal list, live overlap pairs, the export-output parser (cut output refused),
per-country counts and the CLI. Invented names and places only; no network.

Run: python3 -m unittest discover -s tools/content -p 'test_*.py'
"""
from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import sheets_reconcile as sr  # noqa: E402


def s_tour(key, title, country="Bhutan", days=5, itin=5, countries=None, aliases=(), removal=False, **fields):
    f = {k: fields.get(k, False) for k in sr.COMPARED_FIELDS}
    return dict(key=key, country=country, countries=countries or [country], title=title, aliases=list(aliases),
                days=days, itinerary_day_count=itin, fields=f, removal=removal,
                source={"file": "INVENTED/SHEET", "file_id": "f1", "tab": "Tour Data", "row": 2})


def c_tour(tid, title, country="Bhutan", days=5, itin=5, state="active", published=True, lifecycle_stage="active",
           master_status="", **flags):
    t = dict(tour_id=tid, country=country, country_iso2=None, title=title, days=days, itinerary_day_count=itin,
             has_itinerary=True, source_status=state if state in ("trashed", "superseded") else "active",
             deleted=state == "trashed", lifecycle_stage=lifecycle_stage,
             master_status=master_status if master_status != "" else ("active" if published else None),
             published=published,
             pipeline_status="published" if published else "ingested", source_file="INVENTED.xlsx",
             entry_origin="sheet")
    for k in sr.CIS_FLAG.values():
        t[k] = flags.get(k, False)
    return t


def sheets_doc(tours, pairs=()):
    return {"schema": sr.SHEETS_SCHEMA, "tours": tours, "removal_list": [], "overlap_pairs": list(pairs)}


def cis_doc(tours):
    return {"schema": sr.CIS_SCHEMA, "tours": tours}


def run(sheet_tours, cis_tours, pairs=()):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "s.json"
        p.write_text(json.dumps(sheets_doc(sheet_tours, pairs)))
        sheets = sr.load_sheets(p)
    return sr.reconcile(sheets, sr.parse_cis_text(json.dumps(cis_doc(cis_tours))))


class NormaliseTest(unittest.TestCase):
    def test_title_normalising(self):
        self.assertEqual(sr.norm_title("Café Ridge & Lake – Walk"), "cafe ridge and lake walk")
        self.assertEqual(sr.norm_title("Misty Ridge Walk - 3 Days / 2 Nights (Guided)", True), "misty ridge walk")
        self.assertEqual(sr.norm_title("Misty​Ridge"), "mistyridge")
        self.assertEqual(sr.norm_title(None), "")

    def test_country_code(self):
        self.assertEqual(sr.country_code("South Korea"), "KR")
        self.assertEqual(sr.country_code("Sri_Lanka"), "LK")
        self.assertEqual(sr.country_code("Nowhere"), None)
        self.assertEqual(sr.country_code("Bhutan", "bt"), "BT")

    def test_title_score_kinds(self):
        self.assertEqual(sr.title_score(["Misty Ridge Walk"], "misty ridge walk"), (1.0, "exact"))
        self.assertEqual(sr.title_score(["Other", "Misty Ridge Walk"], "Misty Ridge Walk")[1], "exact_alias")
        self.assertEqual(sr.title_score(["Misty Ridge Walk 3 days"], "Misty Ridge Walk - 3 Days")[0], 1.0)
        self.assertEqual(sr.title_score(["Misty Ridge Walk 3 days"], "Misty Ridge Walk")[1], "equal_without_duration")
        self.assertEqual(sr.title_score(["Misty Ridge Walk Through The Pines"], "Misty Ridge Walk")[1], "prefix")
        score, how = sr.title_score(["Golden Hill Loop"], "Silver Bay Cruise")
        self.assertLess(score, 0.5)
        self.assertEqual(how, "similar")

    def test_days_change_the_score(self):
        s = s_tour("K1", "Misty Ridge Walk", days=5)
        s["_cc"] = "BT"
        same = sr.match_score(s, dict(c_tour("c1", "Misty Ridge Walk", days=5), _cc="BT"))[0]
        unknown = sr.match_score(s, dict(c_tour("c1", "Misty Ridge Walk", days=None), _cc="BT"))[0]
        other = sr.match_score(s, dict(c_tour("c1", "Misty Ridge Walk", days=9), _cc="BT"))[0]
        self.assertEqual(same, 1.0)
        self.assertGreater(same, unknown)
        self.assertGreater(unknown, other)


class ReconcileTest(unittest.TestCase):
    def test_match_missing_and_cis_only(self):
        res = run([s_tour("BT-1", "Misty Ridge Walk"), s_tour("BT-2", "Cloud Pass Trek", days=9, itin=9)],
                  [c_tour("c1", "MISTY RIDGE WALK"), c_tour("c2", "Lantern Valley Drive", days=3)])
        self.assertEqual([m["sheet_key"] for m in res["matched"]], ["BT-1"])
        self.assertEqual([m["sheet_key"] for m in res["missing_in_cis"]], ["BT-2"])
        self.assertEqual([c["cis_tour_id"] for c in res["cis_not_in_sheets"]], ["c2"])
        row = res["per_country"][0]
        self.assertEqual((row["sheet_tours"], row["cis_active"], row["matched_active"], row["missing_in_cis"],
                          row["cis_not_in_sheets"]), (2, 2, 1, 1, 1))

    def test_same_title_tours_are_told_apart_by_days(self):
        res = run([s_tour("LA-1", "Southern Loop", country="Laos", days=5),
                   s_tour("LA-2", "Southern Loop", country="Laos", days=8)],
                  [c_tour("c8", "Southern Loop", country="Laos", days=8),
                   c_tour("c5", "Southern Loop", country="Laos", days=5)])
        pairs = {m["sheet_key"]: m["cis_tour_id"] for m in res["matched"]}
        self.assertEqual(pairs, {"LA-1": "c5", "LA-2": "c8"})

    def test_one_to_one_leaves_the_extra_sheet_copy_missing(self):
        res = run([s_tour("LA-1", "Southern Loop", country="Laos"), s_tour("LA-2", "Southern Loop", country="Laos")],
                  [c_tour("c1", "Southern Loop", country="Laos")])
        self.assertEqual(len(res["matched"]), 1)
        self.assertEqual(len(res["missing_in_cis"]), 1)

    def test_active_before_trashed_and_trash_only(self):
        res = run([s_tour("BT-1", "Misty Ridge Walk"), s_tour("BT-2", "Cloud Pass Trek")],
                  [c_tour("old", "Misty Ridge Walk", state="trashed"), c_tour("new", "Misty Ridge Walk"),
                   c_tour("t2", "Cloud Pass Trek", state="trashed", published=False)])
        by = {m["sheet_key"]: m for m in res["matched"]}
        self.assertEqual(by["BT-1"]["cis_tour_id"], "new")
        self.assertEqual(by["BT-2"]["cis_state"], "trashed")
        row = res["per_country"][0]
        self.assertEqual((row["matched_active"], row["matched_trash_only"], row["cis_trashed"]), (1, 1, 2))

    def test_superseded_versions_are_ignored(self):
        res = run([s_tour("BT-1", "Misty Ridge Walk")],
                  [c_tour("v1", "Misty Ridge Walk", state="superseded"), c_tour("v2", "Misty Ridge Walk")])
        self.assertEqual(res["matched"][0]["cis_tour_id"], "v2")
        self.assertEqual(res["cis_not_in_sheets"], [])

    def test_cross_border_sheet_tour_matches_a_tour_filed_under_the_other_country(self):
        res = run([s_tour("LA-9", "River Border Ride", country="Laos", countries=["Laos", "Thailand"], days=10)],
                  [c_tour("th1", "River Border Ride", country="Thailand", days=10)])
        self.assertEqual(res["matched"][0]["cis_country"], "Thailand")
        th = [r for r in res["per_country"] if r["country"] == "Thailand"][0]
        self.assertEqual(th["cis_not_in_sheets"], 0)

    def test_other_country_is_never_a_candidate(self):
        res = run([s_tour("BT-1", "Misty Ridge Walk")], [c_tour("c1", "Misty Ridge Walk", country="Mongolia")])
        self.assertEqual(res["matched"], [])

    def test_low_score_is_not_a_match_and_threshold_is_an_option(self):
        sheets = sheets_doc([s_tour("BT-1", "Misty Ridge Walk Through Pines", days=5)])
        for t in sheets["tours"]:
            t["_cc"], t["_ccs"] = "BT", {"BT"}
        cis = sr.parse_cis_text(json.dumps(cis_doc([c_tour("c1", "Misty Ridge Hike", days=7)])))
        self.assertEqual(sr.reconcile(sheets, cis)["matched"], [])
        loose = sr.reconcile(sheets, cis, min_score=0.3)
        self.assertEqual(len(loose["matched"]), 1)
        self.assertEqual(loose["matched"][0]["confidence"], "low")

    def test_field_differences(self):
        s = s_tour("BT-1", "Misty Ridge Walk Through Pines", days=6, itin=7, best_time_to_go=True, inclusions=True)
        c = c_tour("c1", "Misty Ridge Walk", days=5, itin=5, has_inclusions=True, has_price=True)
        diffs = sr.field_diffs(s, c)
        self.assertIn("title", diffs)
        self.assertIn("days: sheet 6 / CIS 5", diffs)
        self.assertIn("itinerary days: sheet 7 / CIS 5", diffs)
        self.assertIn("best_time_to_go: sheet only", diffs)
        self.assertIn("price_text: CIS only", diffs)
        self.assertNotIn("inclusions: sheet only", diffs)

    def test_itinerary_without_day_headings_is_not_called_missing(self):
        s = s_tour("BT-1", "Misty Ridge Walk", itin=4)
        no_heads = c_tour("c1", "Misty Ridge Walk", itin=0)
        empty = dict(c_tour("c2", "Misty Ridge Walk", itin=0), has_itinerary=False)
        self.assertIn("itinerary days: sheet 4 / CIS no day headings", sr.field_diffs(s, no_heads))
        self.assertIn("itinerary: sheet only", sr.field_diffs(s, empty))

    def test_alias_title_is_not_a_title_difference(self):
        s = s_tour("BT-1", "Misty Ridge Walk", aliases=["Misty Ridge"])
        self.assertNotIn("title", sr.field_diffs(s, c_tour("c1", "Misty Ridge")))

    def test_removal_list_and_live_overlap_pairs(self):
        res = run([s_tour("CN-1", "Lotus Plain Tour", country="China", removal=True),
                   s_tour("CN-2", "Lotus Plain Highlights", country="China", days=7, itin=7),
                   s_tour("CN-3", "Jade Gorge Hike", country="China", removal=True)],
                  [c_tour("c1", "Lotus Plain Tour", country="China"),
                   c_tour("c2", "Lotus Plain Highlights", country="China", days=7, itin=7),
                   c_tour("c3", "Jade Gorge Hike", country="China", state="trashed")],
                  pairs=[{"country": "China", "a": "CN-1", "b": "CN-2", "kind": "overlap_tab"},
                         {"country": "China", "a": "CN-1", "b": "CN-3", "kind": "overlap_tab"}])
        self.assertEqual([r["sheet_key"] for r in res["removal_still_active"]], ["CN-1"])
        self.assertEqual([(p["a"], p["b"]) for p in res["overlap_pairs_live"]], [("CN-1", "CN-2")])
        self.assertTrue(res["overlap_pairs_live"][0]["both_published"])
        self.assertEqual(res["totals"]["removal_still_active"], 1)

    def test_cis_state_reads_lifecycle_stage_and_master_status(self):
        self.assertEqual(sr.cis_state(c_tour("c1", "A")), "active")
        self.assertEqual(sr.cis_state(c_tour("c1", "A", lifecycle_stage="retired")), "retired")
        self.assertEqual(sr.cis_state(c_tour("c1", "A", master_status="inactive")), "retired")
        self.assertEqual(sr.cis_state(c_tour("c1", "A", lifecycle_stage="phasing_out")), "active")
        self.assertEqual(sr.cis_state(c_tour("c1", "A", state="trashed", lifecycle_stage="retired")), "trashed")
        self.assertEqual(sr.cis_state(c_tour("c1", "A", master_status="trashed")), "trashed")
        self.assertEqual(sr.cis_state(c_tour("c1", "A", state="superseded", master_status="inactive")), "superseded")
        # An export without the lifecycle field (older shape) still reads as active.
        self.assertEqual(sr.cis_state({"tour_id": "c1", "source_status": "active"}), "active")

    def test_retired_or_inactive_tour_is_not_still_active(self):
        res = run([s_tour("CN-1", "Lotus Plain Tour", country="China", removal=True),
                   s_tour("CN-2", "Jade Gorge Hike", country="China")],
                  [c_tour("c1", "Lotus Plain Tour", country="China", lifecycle_stage="retired",
                          master_status="inactive"),
                   c_tour("c2", "Jade Gorge Hike", country="China", master_status="inactive"),
                   c_tour("c3", "Amber Lake Ride", country="China", lifecycle_stage="retired")],
                  pairs=[{"country": "China", "a": "CN-1", "b": "CN-2", "kind": "overlap_tab"}])
        self.assertEqual(res["removal_still_active"], [])
        self.assertEqual(res["removal_phasing_out"], [])
        self.assertEqual(res["overlap_pairs_live"], [])
        self.assertEqual({m["sheet_key"]: m["cis_state"] for m in res["matched"]},
                         {"CN-1": "retired", "CN-2": "retired"})
        self.assertEqual([(c["cis_tour_id"], c["cis_state"]) for c in res["cis_not_in_sheets"]], [("c3", "retired")])
        row = res["per_country"][0]
        self.assertEqual((row["cis_active"], row["cis_retired"], row["matched_active"], row["matched_retired_only"],
                          row["cis_not_in_sheets"], row["removal_still_active"]), (0, 3, 0, 2, 0, 0))

    def test_assignment_order_active_then_retired_then_trashed(self):
        res = run([s_tour("BT-1", "Misty Ridge Walk"), s_tour("BT-2", "Cloud Pass Trek")],
                  [c_tour("t1", "Misty Ridge Walk", state="trashed"),
                   c_tour("r1", "Misty Ridge Walk", lifecycle_stage="retired"),
                   c_tour("a1", "Misty Ridge Walk"),
                   c_tour("t2", "Cloud Pass Trek", state="trashed"),
                   c_tour("r2", "Cloud Pass Trek", master_status="inactive")])
        self.assertEqual({m["sheet_key"]: m["cis_tour_id"] for m in res["matched"]}, {"BT-1": "a1", "BT-2": "r2"})
        row = res["per_country"][0]
        self.assertEqual((row["matched_active"], row["matched_retired_only"], row["matched_trash_only"],
                          row["cis_retired"], row["cis_trashed"]), (1, 1, 0, 2, 2))

    def test_phasing_out_tour_is_live_but_flagged(self):
        res = run([s_tour("CN-1", "Lotus Plain Tour", country="China", removal=True),
                   s_tour("CN-2", "Lotus Plain Highlights", country="China", days=7, itin=7),
                   s_tour("CN-3", "Jade Gorge Hike", country="China", removal=True)],
                  [c_tour("c1", "Lotus Plain Tour", country="China", lifecycle_stage="phasing_out"),
                   c_tour("c2", "Lotus Plain Highlights", country="China", days=7, itin=7),
                   c_tour("c3", "Jade Gorge Hike", country="China")],
                  pairs=[{"country": "China", "a": "CN-1", "b": "CN-2", "kind": "overlap_tab"}])
        self.assertEqual([r["sheet_key"] for r in res["removal_still_active"]], ["CN-3"])
        self.assertEqual([r["sheet_key"] for r in res["removal_phasing_out"]], ["CN-1"])
        self.assertEqual(len(res["overlap_pairs_live"]), 1)
        self.assertTrue(res["overlap_pairs_live"][0]["phasing_out"])
        by = {m["sheet_key"]: m for m in res["matched"]}
        self.assertEqual((by["CN-1"]["cis_state"], by["CN-1"]["phasing_out"]), ("active", True))
        row = res["per_country"][0]
        self.assertEqual((row["cis_active"], row["cis_phasing_out"], row["removal_still_active"],
                          row["removal_phasing_out"]), (3, 1, 1, 1))
        md = sr.render_markdown(res)
        self.assertIn("Removal-list tours already phasing out in CIS: 1", md)
        rows = list(csv.DictReader(io.StringIO(sr.render_csv(res))))
        self.assertEqual({r["sheet_key"]: r["phasing_out"] for r in rows}, {"CN-1": "yes", "CN-2": "", "CN-3": ""})

    def test_stable_result(self):
        a = run([s_tour("BT-1", "Misty Ridge Walk"), s_tour("BT-2", "Misty Ridge Walk")],
                [c_tour("c1", "Misty Ridge Walk"), c_tour("c2", "Misty Ridge Walk")])
        b = run([s_tour("BT-2", "Misty Ridge Walk"), s_tour("BT-1", "Misty Ridge Walk")],
                [c_tour("c2", "Misty Ridge Walk"), c_tour("c1", "Misty Ridge Walk")])
        self.assertEqual(a["matched"], b["matched"])


class InputTest(unittest.TestCase):
    def test_export_output_lines(self):
        lines = ["noise", "TOUR_JSON=" + json.dumps(c_tour("c1", "Misty Ridge Walk")) + "\r",
                 "TOUR_JSON=" + json.dumps(c_tour("c2", "Cloud Pass Trek")), "COUNT=2", "DONE"]
        doc = sr.parse_cis_text("\n".join(lines))
        self.assertEqual([t["tour_id"] for t in doc["tours"]], ["c1", "c2"])

    def test_cut_or_unfinished_output_is_refused(self):
        line = "TOUR_JSON=" + json.dumps(c_tour("c1", "Misty Ridge Walk"))
        with self.assertRaisesRegex(sr.InputError, "output was cut"):
            sr.parse_cis_text(line + "\nCOUNT=2\n")
        with self.assertRaisesRegex(sr.InputError, "did not finish"):
            sr.parse_cis_text(line + "\n")

    def test_bad_schema_and_duplicate_ids(self):
        with self.assertRaisesRegex(sr.InputError, "schema"):
            sr.parse_cis_text(json.dumps({"schema": "other", "tours": []}))
        with self.assertRaisesRegex(sr.InputError, "duplicate"):
            sr.parse_cis_text(json.dumps(cis_doc([c_tour("c1", "A"), c_tour("c1", "B")])))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            p.write_text(json.dumps({"schema": sr.SHEETS_SCHEMA, "tours": [{"key": "K", "country": "Bhutan"}]}))
            with self.assertRaisesRegex(sr.InputError, "no title"):
                sr.load_sheets(p)


class OutputTest(unittest.TestCase):
    def test_markdown_csv_and_cli(self):
        sheets = sheets_doc([s_tour("BT-1", "Misty Ridge Walk", best_time_to_go=True),
                             s_tour("BT-2", "Cloud Pass Trek")])
        cis = cis_doc([c_tour("c1", "Misty Ridge Walk"), c_tour("c9", "Lantern Valley Drive")])
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "s.json").write_text(json.dumps(sheets))
            (d / "c.json").write_text(json.dumps(cis))
            out = io.StringIO()
            with redirect_stdout(out):
                rc = sr.main(["--sheets", str(d / "s.json"), "--cis", str(d / "c.json"), "--out-json",
                              str(d / "r.json"), "--out-md", str(d / "r.md"), "--out-csv", str(d / "r.csv")])
            self.assertEqual(rc, 0)
            md = (d / "r.md").read_text()
            self.assertIn("| Bhutan | 2 | 2 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 |", md)
            self.assertIn("best_time_to_go (sheet only) 1", md)
            rows = list(csv.DictReader(io.StringIO((d / "r.csv").read_text())))
            self.assertEqual(sorted(r["status"] for r in rows), ["cis_only", "matched", "sheet_only"])
            self.assertEqual(json.loads((d / "r.json").read_text())["schema"], "aa1415.reconcile.v1")
            (d / "bad.json").write_text(json.dumps({"schema": "x"}))
            err = io.StringIO()
            with redirect_stderr(err), redirect_stdout(io.StringIO()):
                self.assertEqual(sr.main(["--sheets", str(d / "bad.json"), "--cis", str(d / "c.json")]), 2)
            self.assertIn("schema", err.getvalue())


if __name__ == "__main__":
    unittest.main()
