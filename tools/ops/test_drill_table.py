"""AA-1272 — tools/ops/drill_table.py: the runbook table (status words from front-matter, core runbooks first, a
superseded page linked to its successor), the core drill table, the registry rules, the activation rule of S309
decision D3 (a passed drill needs an active runbook tested on or after the drill), stale-table detection with
render --write, and the committed tables of this repo. Invented runbooks, drills and paths only; no network.

Run: python3 -m unittest discover -s tools/ops -p 'test_drill_table.py'
"""
from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import drill_table as dt  # noqa: E402

REAL_ROOT = Path(__file__).resolve().parents[2]

STEPS_PAGE = """---
id: OPS-X
title: Widget drills
---

# Widget drills

## DRL-01 Turn the widget off and on

## DRL-02 Restore the gadget
"""


def _runbook(title: str, status: str, tested: str = "untested", where: str = "", extra: str = "") -> str:
    lines = ["---", f"id: OPS-{title.split()[0].upper()}", f"title: {title}", "type: how-to", f"status: {status}",
             "owner: nghiep", f"last_tested: {tested}"]
    if where:
        lines += [f"tested_where: {where}", 'tested_evidence: "docs/audits/2026-01-02-S001-widget/ (invented)"']
    if extra:
        lines.append(extra)
    return "\n".join(lines + ["---", "", f"# {title}", "", "## Section one", ""])


def _drill(**over) -> dict:
    d = {"id": "DRL-01", "title": "Turn the widget off and on", "runbook": "docs/ops/runbooks/widget.md",
         "steps": "docs/ops/drills/steps.md#drl-01-turn-the-widget-off-and-on", "run_by": "agent",
         "activates": True, "state": "planned", "planned": "2026-01-05",
         "evidence_plan": "docs/audits/<run date>-S<nnn>-widget/", "source": "Invented decision 9999"}
    d.update(over)
    return d


def _yaml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    return '"' + str(v).replace('"', '\\"') + '"'


def _registry(*drills: dict) -> str:
    out = ["version: 1", "updated: 2026-01-01", "", "drills:"]
    for d in drills:
        first = True
        for k, v in d.items():
            out.append(("  - " if first else "    ") + f"{k}: {_yaml_value(v)}")
            first = False
    return "\n".join(out) + "\n"


class Repo:
    """A throwaway repo root with two invented runbooks, a step page, the two index pages and a calendar."""

    def __init__(self, tmp: str, drills: tuple = ()):
        self.root = Path(tmp)
        rb = self.root / "docs/ops/runbooks"
        rb.mkdir(parents=True)
        (rb / "widget.md").write_text(_runbook("Widget restart", "draft", "2026-01-01", "drill"), encoding="utf-8")
        (rb / "gadget.md").write_text(_runbook("Gadget restore", "draft"), encoding="utf-8")
        (rb / "old.md").write_text(_runbook("Old way", "superseded", extra="superseded_by: OPS-WIDGET"),
                                   encoding="utf-8")
        (self.root / "docs/ops/drills").mkdir(parents=True)
        (self.root / "docs/ops/drills/steps.md").write_text(STEPS_PAGE, encoding="utf-8")
        (self.root / "docs/ops/README.md").write_text(
            "# Ops\n\n<!-- ops-drills:runbooks:begin -->\n<!-- ops-drills:runbooks:end -->\n\nAfter.\n",
            encoding="utf-8")
        (self.root / "docs/ops/drills/README.md").write_text(
            "# Drills\n\n<!-- ops-drills:core:begin -->\nold\n<!-- ops-drills:core:end -->\n", encoding="utf-8")
        (self.root / "docs/ops/calendar.yaml").write_text("items:\n  - id: OC-201\n    kind: deadline\n",
                                                          encoding="utf-8")
        self.write_registry(*(drills or (_drill(),)))

    def write_registry(self, *drills: dict) -> None:
        (self.root / dt.REGISTRY).write_text(_registry(*drills), encoding="utf-8")

    def set_runbook(self, name: str, text: str) -> None:
        (self.root / "docs/ops/runbooks" / name).write_text(text, encoding="utf-8")

    def run(self, *argv: str) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = dt.main(["--root", str(self.root), *argv])
        return code, buf.getvalue()

    def problems(self) -> list[str]:
        return dt.validate(dt.load_registry(self.root), self.root)


class RenderTests(unittest.TestCase):
    def test_status_words_order_and_superseded_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Repo(tmp, (_drill(runbook="docs/ops/runbooks/widget.md"),))
            runbooks, problems = dt.load_runbooks(repo.root)
            self.assertEqual(problems, [])
            table = dt.render_runbooks(runbooks, [_drill()])
            rows = [r for r in table.split("\n") if r.startswith("| [")]
            self.assertIn("[Widget restart](runbooks/widget.md) | draft (tested) | 2026-01-01 (drill)", rows[0])
            self.assertIn("[DRL-01](drills/steps.md#drl-01-turn-the-widget-off-and-on) planned", rows[0])
            gadget = next(r for r in rows if "Gadget" in r)
            self.assertIn("| draft, UNTESTED | - | - |", gadget)
            old = next(r for r in rows if "Old way" in r)
            self.assertIn("superseded by [Widget restart](runbooks/widget.md)", old)
            self.assertIn("3 runbooks: 0 active, 1 draft and untested", table)

    def test_core_table_planned_and_passed(self):
        planned = dt.render_core([_drill(calendar="OC-201")])
        self.assertIn("planned 2026-01-05 (ops calendar OC-201)", planned)
        self.assertIn("(pass switches the runbook to active)", planned)
        self.assertIn("[steps](steps.md#drl-01-turn-the-widget-off-and-on)", planned)
        passed = dt.render_core([_drill(state="passed", last_run="2026-01-06", result="pass in 90 s",
                                        evidence="docs/audits/2026-01-06-S001-widget/")])
        self.assertIn("passed 2026-01-06: pass in 90 s", passed)
        self.assertIn("[`2026-01-06-S001-widget`](../../audits/2026-01-06-S001-widget/)", passed)

    def test_render_is_stable(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Repo(tmp)
            first, _ = dt.blocks(repo.root)
            second, _ = dt.blocks(repo.root)
            self.assertEqual(first, second)


class RuleTests(unittest.TestCase):
    def test_valid_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(Repo(tmp, (_drill(calendar="OC-201"),)).problems(), [])

    def test_shape_errors(self):
        cases = {
            "unknown key 'colour'": _drill(colour="blue"),
            "id must look like DRL-NN": _drill(id="DRILL-1"),
            "run_by must be one of": _drill(run_by="robot"),
            "state must be one of": _drill(state="maybe"),
            "needs an ISO planned date": _drill(planned="soon"),
            "steps docs/ops/drills/steps.md#nope: no heading with that anchor": _drill(
                steps="docs/ops/drills/steps.md#nope"),
            "runbook docs/ops/runbooks/missing.md: dead path": _drill(runbook="docs/ops/runbooks/missing.md"),
            "calendar OC-999 is not a line": _drill(calendar="OC-999"),
            "no issue id in title": _drill(title="Widget drill for AA-9999"),
        }
        for needle, drill in cases.items():
            with self.subTest(needle=needle), tempfile.TemporaryDirectory() as tmp:
                problems = Repo(tmp, (drill,)).problems()
                self.assertTrue(any(needle in p for p in problems), problems)

    def test_duplicate_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            problems = Repo(tmp, (_drill(), _drill(title="Again"))).problems()
            self.assertTrue(any("duplicate id" in p for p in problems), problems)

    def test_ran_drill_needs_result_and_existing_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Repo(tmp, (_drill(state="failed", last_run="2026-01-06", evidence="docs/audits/none/"),))
            problems = repo.problems()
            self.assertTrue(any("needs a one-line result" in p for p in problems), problems)
            self.assertTrue(any("evidence docs/audits/none/: dead path" in p for p in problems), problems)

    def test_activation_rule(self):
        passed = _drill(state="passed", last_run="2026-01-06", result="pass in 90 s",
                        evidence="docs/audits/2026-01-06-S001-widget/")
        with tempfile.TemporaryDirectory() as tmp:
            repo = Repo(tmp, (passed,))
            (repo.root / "docs/audits/2026-01-06-S001-widget").mkdir(parents=True)
            problems = repo.problems()
            self.assertTrue(any("must be status active" in p for p in problems), problems)
            self.assertTrue(any("last_tested must be a date on or after" in p for p in problems), problems)
            # the runbook switched to active, but tested before the drill: still refused
            repo.set_runbook("widget.md", _runbook("Widget restart", "active", "2026-01-05", "drill"))
            problems = repo.problems()
            self.assertEqual([p for p in problems if "must be status active" in p], [])
            self.assertTrue(any("last_tested must be a date on or after" in p for p in problems), problems)
            repo.set_runbook("widget.md", _runbook("Widget restart", "active", "2026-01-06", "drill"))
            self.assertEqual(repo.problems(), [])

    def test_activates_false_and_failed_never_need_active(self):
        ran = dict(last_run="2026-01-06", result="stopped at step 2", evidence="docs/audits/2026-01-06-S001-widget/")
        for drill in (_drill(state="passed", activates=False, **ran), _drill(state="failed", **ran)):
            with self.subTest(state=drill["state"]), tempfile.TemporaryDirectory() as tmp:
                repo = Repo(tmp, (drill,))
                (repo.root / "docs/audits/2026-01-06-S001-widget").mkdir(parents=True)
                self.assertEqual(repo.problems(), [])


class CliTests(unittest.TestCase):
    def test_stale_then_write_then_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Repo(tmp)
            code, out = repo.run("check")
            self.assertEqual(code, 1)
            self.assertIn("docs/ops/README.md: the ops-drills:runbooks table is stale", out)
            self.assertIn("docs/ops/drills/README.md: the ops-drills:core table is stale", out)
            self.assertEqual(repo.run("render", "--write")[0], 0)
            code, out = repo.run("check")
            self.assertEqual((code, out.strip()), (0, "ops drill tables OK"))
            self.assertIn("After.", (repo.root / "docs/ops/README.md").read_text(encoding="utf-8"))
            # a front-matter change makes the index stale again
            repo.set_runbook("gadget.md", _runbook("Gadget restore", "draft", "2026-01-03", "dev-acc2"))
            code, out = repo.run("check")
            self.assertEqual(code, 1)
            self.assertIn("ops-drills:runbooks table is stale", out)

    def test_missing_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Repo(tmp)
            (repo.root / "docs/ops/README.md").write_text("# Ops\n", encoding="utf-8")
            code, out = repo.run("check")
            self.assertEqual(code, 1)
            self.assertIn("needs exactly one ops-drills:runbooks:begin marker", out)

    def test_status_lists_open_drills(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, out = Repo(tmp).run("status")
            self.assertEqual(code, 0)
            self.assertIn("DRL-01 planned 2026-01-05 agent: Turn the widget off and on", out)


class RealRepoTests(unittest.TestCase):
    def test_committed_tables_are_current_and_valid(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = dt.main(["--root", str(REAL_ROOT), "check"])
        self.assertEqual(code, 0, buf.getvalue())

    def test_six_core_runbooks_have_a_drill(self):
        doc = dt.load_registry(REAL_ROOT)
        runbooks = {str(d["runbook"]).partition("#")[0] for d in doc["drills"] if d.get("activates") is True}
        self.assertEqual(runbooks, {
            "docs/ops/runbooks/rollback-ecs.md", "docs/ops/runbooks/restore-rds-pitr.md",
            "docs/ops/runbooks/db-migrate.md", "docs/ops/runbooks/break-glass.md",
            "docs/ops/runbooks/secret-rotation.md", "docs/ops/incident-response.md"})


if __name__ == "__main__":
    unittest.main()
