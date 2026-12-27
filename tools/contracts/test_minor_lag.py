"""Tests for tools/contracts/minor_lag.py (AA-1473), offline: an invented contract and a fake git history.

A consumer pinned to an old minor is red once the producer has served a newer one for longer than the setting, green
before; a consumer on the current minor is green; the setting comes from the check register and --lag-days overrides
it; a shallow history that ends too early and a declaration of another major are refused; the workspace run names a
declaration older than the consumer's own copy. The shipped declarations are never ahead of their producer.
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import minor_lag  # noqa: E402

ROOT = HERE.parents[1]


def spec(version: str) -> str:
    return f'openapi: 3.1.0\ninfo:\n  title: invented.thing.v1\n  version: "{version}"\npaths: {{}}\n'


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "docs/contracts/rules").mkdir(parents=True)
        (self.root / "docs/ops").mkdir(parents=True)
        (self.root / "docs/contracts/invented.thing.v1.openapi.yaml").write_text(spec("1.3"))
        self.register(10)
        self.declare("1.3")
        # newest first: 1.3 on 20/12, 1.2 on 10/12, 1.1 on 01/12
        self.log = [(date(2026, 12, 20), spec("1.3")), (date(2026, 12, 10), spec("1.2")), (date(2026, 12, 1), spec("1.1"))]
        self.truncated = False

    def register(self, days: int) -> None:
        (self.root / "docs/ops/check-register.json").write_text(json.dumps(
            {"version": 1, "settings": {"contract_minor_lag_days": {"value": days, "default": 14}}, "checks": []}))

    def declare(self, handles: str, declared_in: str | None = None) -> None:
        c = {"contract": "invented.thing.v1", "consumer": "Invented-App", "handles": handles, "owner_role": "tech lead"}
        if declared_in:
            c["declared_in"] = declared_in
        (self.root / "docs/contracts/rules/consumer-minors.v1.json").write_text(
            json.dumps({"version": 1, "consumers": [c]}))

    def history(self, path: Path):
        self.assertEqual(path.as_posix(), "docs/contracts/invented.thing.v1.openapi.yaml")
        return self.log, self.truncated

    def run_lag(self, *args: str) -> tuple[int, str]:
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = minor_lag.main(["--root", str(self.root), *args], history=self.history)
        return rc, out.getvalue() + err.getvalue()


class Lag(Case):
    def test_the_current_minor_is_green(self):
        rc, text = self.run_lag("--today", "2027-03-01")
        self.assertEqual(rc, 0, text)
        self.assertIn("OK   invented.thing.v1 Invented-App: handles 1.3, the producer serves 1.3", text)

    def test_an_old_minor_is_red_after_the_setting_and_green_before(self):
        self.declare("1.1")  # the producer passed 1.1 on 10/12
        rc, text = self.run_lag("--today", "2026-12-20")
        self.assertEqual(rc, 0, text)
        self.assertIn("LAG  invented.thing.v1 Invented-App: handles 1.1, the producer serves 1.3 since 2026-12-10 "
                      "(10 days, limit 10)", text)
        rc, text = self.run_lag("--today", "2026-12-21")
        self.assertEqual(rc, 1, text)
        self.assertIn("RED  invented.thing.v1", text)
        self.assertIn("(11 days, limit 10)", text)

    def test_the_lag_counts_from_the_first_newer_minor(self):
        self.declare("1.2")  # passed on 20/12, not 10/12
        rc, text = self.run_lag("--today", "2026-12-29")
        self.assertEqual(rc, 0, text)
        self.assertIn("since 2026-12-20 (9 days", text)

    def test_the_workflow_input_overrides_the_setting(self):
        self.declare("1.1")
        self.assertEqual(self.run_lag("--today", "2026-12-21", "--lag-days", "30")[0], 0)
        self.register(30)
        self.assertEqual(self.run_lag("--today", "2026-12-21")[0], 0)
        self.assertEqual(self.run_lag("--today", "2026-12-21", "--lag-days", "5")[0], 1)

    def test_refusals(self):
        self.declare("1.1")
        self.log, self.truncated = self.log[:1], True  # a shallow clone that ends while the file still served 1.3
        rc, text = self.run_lag()
        self.assertEqual(rc, 2)
        self.assertIn("shallow clone", text)
        self.truncated = False
        self.declare("2.0")
        self.assertIn("another major", self.run_lag()[1])
        self.declare("one")
        self.assertIn("not <major>.<minor>", self.run_lag()[1])
        self.register(0)
        self.declare("1.3")
        self.assertIn("contract_minor_lag_days", self.run_lag()[1])

    def test_the_workspace_run_names_a_stale_declaration(self):
        ws = self.root / "ws"
        (ws / "apps/Invented-App/docs/contracts").mkdir(parents=True)
        (ws / "apps/Invented-App/docs/contracts/invented.thing.v1.openapi.yaml").write_text(spec("1.3"))
        self.declare("1.2", "apps/Invented-App/docs/contracts/invented.thing.v1.openapi.yaml")
        rc, text = self.run_lag("--today", "2026-12-21", "--workspace", str(ws))
        self.assertEqual(rc, 1)
        self.assertIn("WRONG invented.thing.v1 Invented-App: declares 1.2, its copy", text)

    def test_a_json_schema_contract_counts_from_the_newer_file(self):
        for name in ("invented.event.v1.json", "invented.event.v1.1.json", "invented.event.v1.2.json"):
            (self.root / "docs/contracts" / name).write_text("{}")
        days = {"invented.event.v1.1.json": date(2026, 11, 1), "invented.event.v1.2.json": date(2026, 12, 15)}
        serves, passed = minor_lag.producer(self.root, "invented.event.v1",
                                            lambda p: ([(date(2026, 12, 23), "{}"), (days[p.name], "{}")], False))
        self.assertEqual(serves, (1, 2))
        self.assertEqual(passed((1, 1)), date(2026, 12, 15))
        self.assertEqual(passed((1, 0)), date(2026, 11, 1))

    def test_info_version_reads_only_the_info_block(self):
        text = 'openapi: 3.1.0\ncomponents:\n  x:\n    version: "9.9"\ninfo:\n  title: t\n  version: "1.27"\n'
        self.assertEqual(minor_lag.info_version(text), (1, 27))
        self.assertIsNone(minor_lag.info_version("openapi: 3.1.0\n"))


class Shipped(unittest.TestCase):
    def test_every_shipped_declaration_names_a_contract_and_an_owner_role(self):
        data = json.loads((ROOT / minor_lag.CONSUMERS).read_text())
        self.assertEqual(data["version"], 1)
        for c in data["consumers"]:
            self.assertIn(c["owner_role"], ("tech lead", "business owner", "staff"))
            serves, _ = minor_lag.producer(ROOT, c["contract"], lambda p: ([], False))
            handles = minor_lag.parse(c["handles"])
            # never ahead of the producer, same major; how far behind is the lag check's business, not this test's
            self.assertLessEqual(handles, serves, f"{c['contract']} {c['consumer']}")
            self.assertEqual(handles[0], serves[0])


if __name__ == "__main__":
    unittest.main()
