"""Unit tests for record.py and jira_drafts.py (AA-1419): the record written as work happens, its mirrors into the
fields close_outputs reads, the metrics block of the log (AA-1418), and the Jira drafts (shipped work only, no
internal ids, never posted).

Run: python3 -m unittest discover -s tools/session -p 'test_*.py'   (stdlib only, offline)
Invented names only; account-like numbers are built at run time.
"""
from __future__ import annotations

import contextlib
import copy
import datetime as dt
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import close_outputs as co  # noqa: E402
import jira_drafts as jd  # noqa: E402
import record as rc  # noqa: E402

TZ = dt.timezone(dt.timedelta(hours=7))
T0 = dt.datetime(2026, 12, 15, 7, 5, tzinfo=TZ)


def at(minutes: int) -> dt.datetime:
    return T0 + dt.timedelta(minutes=minutes)


class RecordTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ws = Path(self.tmp.name)
        self.path = self.ws / ".tmp-session" / "S901-session.json"

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv, minutes=0):
        err, out = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = rc.main([*argv, "--record", str(self.path)], now=at(minutes))
        return code, out.getvalue() + err.getvalue()

    def rec(self):
        return json.loads(self.path.read_text(encoding="utf-8"))

    def test_entries_spread_over_the_session_and_mirror(self):
        self.assertEqual(self.cli("add", "S901", "decision", "--text", "Tech lead: process work first")[0], 0)
        code, _ = self.cli("add", "S901", "result", "--issue", "AA-9001", "--pr", "root#77", "--evidence",
                           "tool prints 12 lines", "--jira", "PR-901", "--jira-text", "Kiểm tra tự động",
                           "--shipped", "--text", "Snapshot tool shipped", minutes=95)
        self.assertEqual(code, 0)
        self.cli("add", "S901", "closed", "--issue", "AA-9001", "--text", "Done with evidence", minutes=100)
        self.cli("add", "S901", "evidence", "--text", "health 7/7 ok at 09:00", minutes=101)
        r = self.rec()
        self.assertEqual(r["date"], "2026-12-15")
        self.assertEqual([e["at"][11:16] for e in r["journal"]], ["07:05", "08:40", "08:45", "08:46"])
        self.assertEqual(r["decisions"], [{"time": "07:05", "text": "Tech lead: process work first"}])
        self.assertEqual(r["results"], [{"issues": ["AA-9001"], "text": "Snapshot tool shipped", "prs": ["root#77"],
                                         "evidence": ["tool prints 12 lines"]}])
        self.assertEqual(r["closed"], ["AA-9001"])
        self.assertEqual(r["evidence"], ["health 7/7 ok at 09:00"])
        self.assertEqual(r["metrics"]["started_at"], "2026-12-15T07:05+0700")
        # every entry is valid against the schema's journal definition
        schema = co.load_schema()
        self.assertEqual(co.schema_errors(r["journal"], schema["properties"]["journal"], schema), [])

    def test_refusals(self):
        self.assertEqual(self.cli("add", "S901", "result", "--text", "no issue")[0], 1)
        self.assertEqual(self.cli("add", "S901", "decision", "--text", "x y z", "--jira", "PR-1")[0], 1)
        self.assertEqual(self.cli("add", "S901", "result", "--issue", "AA9", "--text", "bad id")[0], 1)
        acct = "12345678" + "9012"
        code, out = self.cli("add", "S901", "evidence", "--text", f"account {acct} seen")
        self.assertEqual(code, 1)
        self.assertIn("public safety", out)
        self.assertFalse(self.path.exists())
        self.cli("add", "S901", "note", "--text", "first")
        other = self.path.with_name("S902-session.json")
        other.write_text(self.path.read_text(encoding="utf-8"), encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(rc.main(["add", "S902", "note", "--text", "x y", "--record", str(other)], now=T0), 1)
        self.assertIn("record of S901", err.getvalue())

    def test_closed_issue_not_doubled(self):
        for m in (1, 2):
            self.cli("add", "S901", "closed", "--issue", "AA-9002", "--text", "done", minutes=m)
        self.assertEqual(self.rec()["closed"], ["AA-9002"])

    def test_metrics_lessons_and_todo(self):
        self.cli("add", "S901", "note", "--text", "start")
        self.assertEqual(self.cli("metric", "S901", "--tool-calls", "300", "--interventions", "1")[0], 0)
        self.assertEqual(self.cli("lessons", "S901")[0], 0)
        (self.ws / ".tmp-session" / "S901-lessons-pending.md").write_text(
            "# pending\n- principle one — symptom → cause (S901). Guard: none\n", encoding="utf-8")
        self.cli("add", "S901", "result", "--issue", "AA-9003", "--jira", "PR-902", "--text", "not shipped yet")
        code, out = self.cli("todo", "S901")
        self.assertEqual(code, 0)
        self.assertIn("lesson to move into skill/aa-lessons: principle one", out)
        self.assertIn("metric not set: first_pr_minutes", out)
        self.assertNotIn("metric not set: tool_calls", out)
        self.assertIn("not marked shipped", out)
        self.assertIn("fill: $: missing 'status'", out)
        self.assertEqual(self.rec()["metrics"]["tool_calls"], 300)
        self.assertEqual(self.cli("metric", "S901", "--interventions", "-1")[0], 1)

    def test_bad_session_name(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            rc.main(["todo", "313"])


class FixtureCompatTest(unittest.TestCase):
    """The S310 fixture stays valid; a record with the new optional fields too, and its log gets the metrics block."""

    def test_fixture_with_new_fields(self):
        rec = json.loads((HERE / "fixtures" / "S310-session.json").read_text(encoding="utf-8"))
        self.assertEqual(co.record_errors(rec), [])
        rec2 = copy.deepcopy(rec)
        rec2["metrics"] = {"started_at": "2026-12-10T07:00+0700", "tool_calls": 250, "first_pr_minutes": 40}
        rec2["lessons_pending"] = ".tmp-session/S310-lessons-pending.md"
        rec2["journal"] = [{"at": "2026-12-10T08:00+0700", "kind": "note", "text": "an invented note"}]
        self.assertEqual(co.record_errors(rec2), [])
        log = co.render_log(rec2)
        self.assertIn("## Số đo phiên (AA-1418)", log)
        self.assertIn("- Tổng lượt gọi tool của điều phối: 250", log)
        self.assertIn("- Số lần Nghiệp phải can thiệp: chưa đo", log)
        self.assertNotIn("Số đo phiên", co.render_log(rec))
        rec2["lessons_pending"] = "docs/x.md"
        self.assertTrue(co.record_errors(rec2))


SNAPSHOT = """# State snapshot — 15/12/2026 20:30 (giờ máy), 2026-12-15 13:30 UTC

## Tóm tắt

```
Session snapshot 15/12 20:30 (p): 1 DRIFT, 9 OK
OK      ecs        8 services ok
DRIFT   repos      AA-Booking: open PR #7
```

## ecs — OK
"""


def drafted_record() -> dict:
    rec = rc.skeleton("S901", T0)
    rc.add(rec, "result", "Booking cancel warning shipped (AA-9010)", at(60), issues=["AA-9010"], prs=["booking#5"],
           evidence=["Dev: 1 row, 1 notice"], jira=["PR-941"], jira_text="Cảnh báo khi đại lý huỷ đã chạy trên Dev",
           shipped=True)
    rc.add(rec, "result", "Second part for AA-9011 shipped", at(90), issues=["AA-9011"], jira=["PR-941", "PR-942"],
           shipped=True)
    rc.add(rec, "result", "Half done screen", at(120), issues=["AA-9012"], jira=["PR-943"])
    rc.add(rec, "result", "CI tool tidy", at(130), issues=["AA-9013"], shipped=True)
    return rec


class JiraDraftsTest(unittest.TestCase):
    def test_render(self):
        text = jd.render(drafted_record(), SNAPSHOT)
        self.assertIn("CHƯA ĐĂNG", text)
        self.assertIn("Số liệu lấy từ snapshot lúc 15/12/2026 20:30.", text)
        self.assertIn("- DRIFT repos: AA-Booking: open PR #7", text)
        self.assertIn("## 1. PR-941", text)
        self.assertIn("## 2. PR-942", text)
        self.assertNotIn("PR-943", text.split("## Không lên Jira")[0])  # not shipped: no draft
        self.assertIn("Half done screen — chưa ship / chưa verify live", text)
        self.assertIn("CI tool tidy — không gắn issue Jira", text)
        self.assertIn("* Cảnh báo khi đại lý huỷ đã chạy trên Dev\n", text)
        self.assertIn("Dạ chị,", text)
        self.assertIn("| Cảnh báo khi đại lý huỷ đã chạy trên Dev | Dev: 1 row, 1 notice | 08:05 |", text)
        posted = "\n".join(x for x in text.splitlines() if x.startswith("* "))
        self.assertNotRegex(posted, r"AA-[0-9]")  # no Linear id in what gets posted
        self.assertIn("* Second part for shipped  ⚠ soạn lại", text)
        self.assertNotIn("@", text)

    def test_strip_ids(self):
        self.assertEqual(jd.strip_ids("Done (AA-12) today"), ("Done today", True))
        self.assertEqual(jd.strip_ids("Nothing"), ("Nothing", False))

    def test_no_drafts_and_no_snapshot(self):
        rec = rc.skeleton("S901", T0)
        text = jd.render(rec)
        self.assertIn("không có nháp", text)
        self.assertIn("Chưa có snapshot", text)

    def test_cli_writes_file(self):
        with tempfile.TemporaryDirectory() as d:
            rp = Path(d) / "S901-session.json"
            rp.write_text(json.dumps(drafted_record(), ensure_ascii=False), encoding="utf-8")
            sp = Path(d) / "state-snapshot.md"
            sp.write_text(SNAPSHOT, encoding="utf-8")
            out = Path(d) / "audit" / "jira-drafts.md"
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = jd.main([str(rp), "--snapshot", str(sp), "--out", str(out)])
            self.assertEqual(code, 0)
            self.assertTrue(out.exists())
            self.assertIn("2 draft(s) (PR-941, PR-942)", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
