"""Tests for tools/checks/register.py (AA-1473). Run: python3 -m unittest discover -s tools/checks   (offline, stdlib)

The shipped register is complete and well formed; a missing, unknown or badly shaped entry is named; the listing shows
the last tour sync count of a check with its owner role. Invented check ids in the planted cases.
"""

from __future__ import annotations

import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import register  # noqa: E402

ROOT = HERE.parents[1]


class Shipped(unittest.TestCase):
    def test_the_register_is_well_formed_and_complete(self):
        reg = register.load(ROOT)
        self.assertEqual(register.shape_problems(reg), [])
        self.assertEqual(register.coverage_problems(reg, ROOT), [])

    def test_the_lag_setting_states_its_default(self):
        reg = register.load(ROOT)
        s = reg["settings"]["contract_minor_lag_days"]
        self.assertEqual(register.lag_days(reg), s["value"])
        self.assertIsInstance(s["default"], int)

    def test_the_orphan_plan_count_has_an_owner_role(self):
        by_id = {c["id"]: c for c in register.load(ROOT)["checks"]}
        plans = by_id["soft_key_trip_plans_tour"]
        self.assertIn(plans["owner_role"], register.OWNER_ROLES)
        self.assertEqual(plans["runner"], "booking-job")


class Planted(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for rel in (register.REGISTER, register.SOFT_KEYS):
            (self.root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, self.root / rel)
        shutil.copytree(ROOT / register.TOUR_SYNC, self.root / register.TOUR_SYNC)
        self.reg = register.load(self.root)

    def test_an_unregistered_check_file_and_a_registered_ghost_are_named(self):
        (self.root / register.TOUR_SYNC / "cis_invented_check.sql").write_text("-- id: cis_invented_check\nSELECT 1\n")
        reg = copy.deepcopy(self.reg)
        reg["checks"].append({**reg["checks"][0], "id": "cis_gone_check"})
        problems = register.coverage_problems(reg, self.root)
        self.assertIn(f"{register.TOUR_SYNC}/cis_invented_check.sql: not in the register", problems)
        self.assertTrue(any(p.startswith("cis_gone_check:") for p in problems))

    def test_a_job_reader_is_not_a_check_of_its_own(self):
        self.assertNotIn("booking_scheduled_job", {c["id"] for c in self.reg["checks"]})
        self.assertEqual(register.coverage_problems(self.reg, self.root), [])

    def test_a_soft_key_must_be_registered_with_its_gate(self):
        keys = json.loads((self.root / register.SOFT_KEYS).read_text())
        keys["keys"][0]["gate"] = True
        (self.root / register.SOFT_KEYS).write_text(json.dumps(keys))
        reg = copy.deepcopy(self.reg)
        reg["checks"] = [c for c in reg["checks"] if c["id"] != "soft_key_trip_case_legs_tour"]
        problems = register.coverage_problems(reg, self.root)
        self.assertIn("soft_key_trip_plans_tour: gate and runner in the register follow "
                      f"{register.SOFT_KEYS}", problems)
        self.assertIn(f"{register.SOFT_KEYS}: soft_key_trip_case_legs_tour is not in the register", problems)

    def test_the_workspace_run_compares_the_booking_files(self):
        folder = self.root / "ws" / register.BOOKING_CHECKS
        folder.mkdir(parents=True)
        booking = [c["id"] for c in self.reg["checks"] if c["runner"] == "booking-job"]
        for i in booking[1:]:
            (folder / f"{i}.sql").write_text("-- planted\n")
        (folder / "booking_invented_check.sql").write_text("-- planted\n")
        problems = register.coverage_problems(self.reg, self.root, self.root / "ws")
        self.assertIn(f"{register.BOOKING_CHECKS}/booking_invented_check.sql: not in the register", problems)
        self.assertTrue(any(p.startswith(f"{booking[0]}: the register names a Booking check") for p in problems))

    def test_bad_shapes_are_named(self):
        reg = copy.deepcopy(self.reg)
        reg["checks"][0]["owner_role"] = "everyone"
        reg["checks"][1]["runner"] = "somewhere"
        reg["checks"][2]["gate"] = "yes"
        reg["checks"][3]["id"] = reg["checks"][4]["id"]
        del reg["checks"][5]["schedule"]
        reg["settings"]["contract_minor_lag_days"]["value"] = 0
        problems = " ".join(register.shape_problems(reg))
        for why in ("owner_role is one of", "is not in runners", "gate is true or false", "unique", "without schedule",
                    "contract_minor_lag_days.value"):
            self.assertIn(why, problems)

    def test_the_listing_shows_the_last_count_with_the_owner_role(self):
        state = self.root / "state"
        state.mkdir()
        (state / "last-check.json").write_text(json.dumps({"recorded_at": "2026-12-24T01:00:00Z", "checks": [
            {"id": "soft_key_trip_plans_tour", "count": 3, "result": "INFO"}]}))
        lines = register.list_checks(self.reg, register.last_counts(state))
        row = next(x for x in lines if x.startswith("soft_key_trip_plans_tour"))
        self.assertIn("tech lead", row)
        self.assertIn("3 INFO", row)
        self.assertTrue(lines[-1].startswith("setting contract_minor_lag_days = "))
        self.assertEqual(register.last_counts(self.root / "none"), {})


if __name__ == "__main__":
    unittest.main()
