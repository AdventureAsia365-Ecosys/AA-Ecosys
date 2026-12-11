"""Unit tests for close_outputs.py (AA-1285, AA-1286): golden renders of the S310 example record, schema refusals,
the index / backlog updates and the plan.json round trip through plan_sync's writer.

Run: python3 -m unittest discover -s tools/session -p 'test_*.py'   (stdlib only, offline)
Golden files: tools/session/fixtures/golden/. After an intended change of the output format, rewrite them with
UPDATE_GOLDEN=1 python3 -m unittest discover -s tools/session -p 'test_*.py' and review the diff.
Account-like numbers and ARNs are built at run time, never written literally.
"""
from __future__ import annotations

import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import close_outputs as co  # noqa: E402

plan_sync = co.plan_sync
FIXTURE = HERE / "fixtures" / "S310-session.json"
GOLDEN = HERE / "fixtures" / "golden"
REPO = co.ROOT


def record() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def run(*argv) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = co.main(list(argv))
    return code, buf.getvalue()


class GoldenTest(unittest.TestCase):
    """The S310 record renders exactly the committed golden files."""

    def check(self, name: str, text: str):
        path = GOLDEN / name
        if os.environ.get("UPDATE_GOLDEN") == "1":
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.assertEqual(text, path.read_text(encoding="utf-8"), f"{name} differs (UPDATE_GOLDEN=1 to rewrite)")

    def test_log(self):
        self.check("S310-log.md", co.render_log(record()))

    def test_index_row(self):
        self.check("S310-index-row.md", co.render_index_row(record()) + "\n")

    def test_backlog_line(self):
        self.check("S310-backlog-line.md", co.render_backlog_line(record()) + "\n")

    def test_notion_block(self):
        self.check("S310-notion.md", co.render_notion(record()))

    def test_plan_log_entry(self):
        self.check("S310-plan-log.json", json.dumps(co.plan_entry(record()), ensure_ascii=False, indent=1) + "\n")


class RenderTest(unittest.TestCase):
    def test_log_has_every_section_the_skill_names(self):
        text = co.render_log(record())
        for heading in ("## Trạng thái kiểm cuối phiên", "## Quyết định của Nghiệp (theo giờ)",
                        "## Kết quả chính (theo issue)", "## Jira", "## Còn lại",
                        "## Việc cần làm đầu phiên sau (S311)", "## Lưu ý kỹ thuật cho phiên sau"):
            self.assertIn(heading, text)
        self.assertTrue(text.startswith("# S310 — 10/12/2026: "))
        self.assertIn("Tác nhân: **Claude Code**", text)
        self.assertTrue(text.rstrip().endswith("-->"))

    def test_close_minutes_and_followed_proposals_render_when_given(self):
        rec = record()
        rec["close_minutes"] = 42
        rec["followed_proposals"] = ["Invented reversible choice made on Dev"]
        text = co.render_log(rec)
        self.assertIn("Chốt phiên: 42 phút", text)
        self.assertIn("### Đã làm theo đề xuất (T3, đảo lại được)\n\n- Invented reversible choice made on Dev", text)

    def test_derived_hot_bullets_without_hot(self):
        rec = record()
        del rec["hot"]
        bullets = co.hot_bullets(rec)
        self.assertLessEqual(len(bullets), 5)
        self.assertTrue(bullets[0].startswith("Kết quả: 16 issue Done, 60 PR merge, issue mới AA-1398, AA-1399"))
        self.assertTrue(bullets[-1].startswith("Đầu S311: "))
        self.assertIn("migration CIS 535, bk-094, crm-103, tp-037", "\n".join(bullets))

    def test_notion_block_shape(self):
        lines = co.render_notion(record()).splitlines()
        self.assertTrue(lines[0].startswith("## S310 (10/12/2026, Claude Code — VSCode/WSL, Ultracode): "))
        self.assertLessEqual(sum(1 for x in lines if x.startswith("- ")), 5)
        self.assertEqual(lines[-1], "Log: " + co.LOG_URL + "docs/sessions/" + co.log_name(record()))

    def test_jira_phrases(self):
        self.assertEqual(co.jira_phrase({"posted": [], "pending": []}), "Jira: không có bài đăng")
        both = {"posted": [{"key": "PR-1"}], "pending": [{"key": "PR-2", "reason": "chờ duyệt"}]}
        self.assertEqual(co.jira_phrase(both), "Jira: đã đăng — PR-1; chờ — PR-2 (chờ duyệt)")
        self.assertEqual(co.jira_phrase(both, prefix=""), "Đã đăng — PR-1; chờ — PR-2 (chờ duyệt)")


class SchemaTest(unittest.TestCase):
    def assertRefused(self, rec, fragment):
        errs = co.record_errors(rec)
        self.assertTrue(any(fragment in e for e in errs), f"{fragment!r} not in {errs}")

    def test_example_record_is_valid(self):
        self.assertEqual(co.record_errors(record()), [])

    def test_every_ref_resolves(self):
        schema = co.load_schema()

        def walk(node):
            if isinstance(node, dict):
                if "$ref" in node:
                    co._resolve(node, schema)
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(schema)

    def test_missing_required_field(self):
        rec = record()
        del rec["jira"]
        self.assertRefused(rec, "missing 'jira'")

    def test_unknown_field(self):
        rec = record()
        rec["extra"] = 1
        self.assertRefused(rec, "unknown field 'extra'")
        rec = record()
        rec["results"][0]["owner"] = "x"
        self.assertRefused(rec, "$.results[0]: unknown field 'owner'")

    def test_bad_values(self):
        cases = [
            (("session",), "S31", "does not match"),
            (("date",), "2026-02-30", "not a calendar date"),
            (("agent",), "Kiro", "is not one of"),
            (("slug",), "Bad Slug", "does not match"),
            (("snapshot", "path"), "docs/sessions/x.md", "does not match"),
            (("snapshot", "migrations", "booking"), "94", "does not match"),
            (("decisions", 0, "time"), "sáng", "does not match"),
            (("closed", 0), "PR-42", "does not match"),
            (("jira", "posted", 0, "comment"), "#10817", "does not match"),
            (("next_session",), [], "at least 1"),
            (("results",), [], "at least 1"),
            (("hot",), ["a bullet"] * 6, "at most 5"),
            (("pr_counts", "merged"), -1, "under the minimum"),
            (("close_minutes",), "75", "expected an integer"),
            (("close_minutes",), True, "expected an integer"),
        ]
        for keys, value, fragment in cases:
            with self.subTest(keys=keys):
                rec = record()
                rec.setdefault("close_minutes", 1)
                node = rec
                for k in keys[:-1]:
                    node = node[k]
                node[keys[-1]] = value
                self.assertRefused(rec, fragment)

    def test_cross_field_rules(self):
        rec = record()
        rec["pr_counts"]["merged"] = 61
        self.assertRefused(rec, "adds up to 60")
        rec = record()
        rec["closed"].append(rec["closed"][0])
        self.assertRefused(rec, "$.closed: an issue is listed twice")
        rec = record()
        rec["canceled"] = [rec["closed"][0]]
        self.assertRefused(rec, "in both")
        rec = record()
        rec["next_session"].append(dict(rec["next_session"][0]))
        self.assertRefused(rec, "one first step per issue")

    def test_public_safety(self):
        rec = record()
        rec["notes"].append("invented account " + "0" * 12)
        self.assertRefused(rec, "public safety")
        rec = record()
        rec["notes"].append("ar" + "n:aws:iam::x")
        self.assertRefused(rec, "public safety")


INDEX_TEXT = "# Session Logs\n\n## Index\n| Ngày | Chủ đề | File |\n| 2026-12-09 | S309 | [old](a.md) | Claude Code | Jira: x |\n"
BACKLOG_TEXT = """# Backlog

_Last updated: S309, old line._

## 2. Waiting on Nghiệp

| Id | Who |
|---|---|
| AA-1011 | tech lead |

### Invented sub-table of the waiting section

| AA-1011 | still waiting |

## 3. Ordered work queue

| Issue | Work |
|---|---|
| AA-1011 | invented calendar row |
| AA-1268 | invented open row |

### Guards to build (GRD)

| GRD | Guard |
|---|---|
| GRD-1 | invented guard |
"""


class FileUpdateTest(unittest.TestCase):
    def test_index_row_inserted_under_the_header_then_replaced(self):
        rec = record()
        row = co.render_index_row(rec)
        once = co.update_index(INDEX_TEXT, row, "S310")
        lines = once.splitlines()
        self.assertEqual(lines[lines.index(co.INDEX_HEADER) + 1], row)
        rec["jira"]["posted"] = []
        twice = co.update_index(once, co.render_index_row(rec), "S310")
        self.assertEqual(twice.count("| S310 |"), 1)
        self.assertIn("Jira: không có bài đăng", twice)

    def test_index_without_header_is_refused(self):
        with self.assertRaises(ValueError):
            co.update_index("# nothing\n", "| row |", "S310")

    def test_backlog_line_replaced_closed_rows_dropped_outside_waiting_and_grd(self):
        text, dropped = co.update_backlog(BACKLOG_TEXT, "_Last updated: NEW._", ["AA-1011", "AA-1"])
        self.assertIn("_Last updated: NEW._", text)
        self.assertNotIn("old line", text)
        self.assertEqual(dropped, ["| AA-1011 | invented calendar row |"])
        self.assertIn("| AA-1011 | tech lead |", text)
        self.assertIn("| AA-1011 | still waiting |", text)
        self.assertIn("| AA-1268 | invented open row |", text)
        self.assertIn("| GRD-1 | invented guard |", text)

    def test_backlog_without_last_updated_is_refused(self):
        with self.assertRaises(ValueError):
            co.update_backlog("# Backlog\n", "_Last updated: x._", [])


class WriteTest(unittest.TestCase):
    """--write on a copy of the real repo files: every output lands, plan.json keeps plan_sync's exact format."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="close-outputs-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        for rel in (co.INDEX, co.BACKLOG, co.PLAN):
            (self.tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / rel, self.tmp / rel)
        self.rec = record()
        self.rec["session"], self.rec["date"] = "S9001", "2031-01-02"  # a session the real plan never has
        self.path = self.tmp / "S9001-session.json"
        self.path.write_text(json.dumps(self.rec, ensure_ascii=False), encoding="utf-8")

    def snapshot(self):
        return {p: p.read_text(encoding="utf-8") for p in self.tmp.rglob("*") if p.is_file()}

    def test_write_then_rerun_is_stable(self):
        plan_before = json.loads((self.tmp / co.PLAN).read_text(encoding="utf-8"))
        code, out = run("--write", str(self.path), "--root", str(self.tmp))
        self.assertEqual(code, 0, out)
        self.assertIn("===== Notion HOT block", out)
        log = self.tmp / co.log_path(self.rec)
        self.assertTrue(log.exists())
        plan_text = (self.tmp / co.PLAN).read_text(encoding="utf-8")
        self.assertEqual(plan_sync.dumps(json.loads(plan_text)), plan_text)  # the round-trip format test's rule
        plan = json.loads(plan_text)
        self.assertEqual((plan["session"], plan["next_session"]), ("S9001", "S9002"))
        self.assertEqual(plan["log"][0]["session"], "S9001")
        self.assertEqual(plan["log"][1:], plan_before["log"])
        self.assertEqual(plan["issues"] and [i["id"] for i in plan["issues"]], [i["id"] for i in plan_before["issues"]])
        self.assertEqual(plan_sync.validate(plan)[0], [])
        self.assertIn("| S9001 |", (self.tmp / co.INDEX).read_text(encoding="utf-8"))
        self.assertIn("_Last updated: S9001, 02/01/2031", (self.tmp / co.BACKLOG).read_text(encoding="utf-8"))
        first = self.snapshot()
        code, out = run("--write", str(self.path), "--root", str(self.tmp))
        self.assertEqual(code, 0, out)
        self.assertEqual(self.snapshot(), first)

    def test_print_writes_nothing(self):
        before = self.snapshot()
        code, out = run("--print", str(self.path), "--root", str(self.tmp))
        self.assertEqual(code, 0, out)
        self.assertIn("===== docs/sessions/2031-01-02-S9001-", out)
        self.assertEqual(self.snapshot(), before)

    def test_hand_written_log_is_not_overwritten_without_force(self):
        log = self.tmp / co.log_path(self.rec)
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text("# hand-written log\n", encoding="utf-8")
        code, out = run("--write", str(self.path), "--root", str(self.tmp))
        self.assertEqual(code, 1)
        self.assertIn("--force", out)
        self.assertEqual(log.read_text(encoding="utf-8"), "# hand-written log\n")
        code, out = run("--write", str(self.path), "--root", str(self.tmp), "--force")
        self.assertEqual(code, 0, out)
        self.assertIn("generated by tools/session/close_outputs.py", log.read_text(encoding="utf-8"))

    def test_check_modes(self):
        self.assertEqual(run("--check", str(FIXTURE))[0], 0)
        bad = copy.deepcopy(self.rec)
        bad["session"] = "nope"
        self.path.write_text(json.dumps(bad), encoding="utf-8")
        code, out = run("--check", str(self.path))
        self.assertEqual(code, 1)
        self.assertIn("ERROR $.session", out)
        self.path.write_text("{not json", encoding="utf-8")
        self.assertEqual(run("--check", str(self.path))[0], 1)


if __name__ == "__main__":
    unittest.main()
