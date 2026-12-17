"""Unit tests for measure.py and its users (AA-1425 slice I): W from transcript usage (one count per message id), the
tool calls, first PR and snapshot step of the orchestrator, the tech lead messages, the aa-lane runs, `record.py
measure` writing the record, the log block, and the snapshot `process` section.

Run: python3 -m unittest discover -s tools/session -p 'test_*.py'   (stdlib only, offline)
The transcripts are invented, written into a temporary folder in the Claude Code layout.
"""
from __future__ import annotations

import contextlib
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
import measure as ms  # noqa: E402
import record as rc  # noqa: E402
import snapshot as sn  # noqa: E402

T0 = dt.datetime(2026, 12, 15, 0, 0, tzinfo=dt.timezone.utc)


def stamp(minutes: float) -> str:
    return (T0 + dt.timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def assistant(minutes, msg_id, usage=None, tool=None, tool_id=None):
    content = [{"type": "text", "text": "x"}]
    if tool is not None:
        content = [{"type": "tool_use", "id": tool_id or f"tu-{msg_id}-{minutes}", "name": "Bash",
                    "input": {"command": tool}}]
    msg = {"id": msg_id, "content": content, "model": "m"}
    if usage:
        msg["usage"] = usage
    return {"type": "assistant", "timestamp": stamp(minutes), "message": msg}


def user(minutes, text=None, tool_result=False, meta=False):
    content = [{"type": "tool_result", "content": "ok"}] if tool_result else text
    r = {"type": "user", "timestamp": stamp(minutes), "message": {"content": content}}
    if meta:
        r["isMeta"] = True
    return r


def write(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n", encoding="utf-8")


U1 = {"input_tokens": 100, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 10000, "output_tokens": 50}
# W(U1) = 100 + 2000 + 1000 + 250 = 3350
U2 = {"input_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0, "output_tokens": 200}  # 1000


def build(root: Path, sid: str = "sess-a", title: str = "2026-12-15-S901-invented-dev") -> None:
    write(root / f"{sid}.jsonl", [
        user(0, "start the session"),
        assistant(1, "m1", U1, tool="python3 tools/session/snapshot.py --live --out x.md"),
        assistant(1, "m1", U1, tool="python3 tools/session/snapshot.py --live --out x.md", tool_id="tu-m1-1"),
        user(2, tool_result=True),
        user(3, "<system-reminder>not typed</system-reminder>"),
        user(4, [{"type": "text", "text": "<task-notification>lane done"}]),
        user(5, "hidden", meta=True),
        assistant(10, "m2", U2, tool="gh pr create --help"),
        assistant(20, "m3", U2, tool="python3 tools/github/ship_open_prs.py --wave w.json"),
        user(30, [{"type": "text", "text": "please also check the tracker"}]),
    ])
    (root / sid).mkdir(parents=True, exist_ok=True)
    (root / sid / "custom-title.json").write_text(json.dumps({"customTitle": title}), encoding="utf-8")
    write(root / sid / "subagents" / "agent-1.jsonl", [assistant(2, "s1", U1)])
    for run, minutes, w_rows in (("wf_1", 30, [U1]), ("wf_2", 50, [U1, U2]), ("wf_3", 70, [U2])):
        largs = {"key": f"l-{run}"}
        if run != "wf_3":
            largs["budget"] = 0.004 if run == "wf_2" else 0.001  # millions of W: wf_2 (4350) over, wf_1 (3350) over
        meta = {"runId": run, "workflowName": "aa-lane", "args": largs, "durationMs": minutes * 60000,
                "scriptPath": "/x/tools/workflows/lane.js"}
        (root / sid / "workflows").mkdir(parents=True, exist_ok=True)
        (root / sid / "workflows" / f"{run}.json").write_text(json.dumps(meta), encoding="utf-8")
        write(root / sid / "subagents" / "workflows" / run / "agent-x.jsonl",
              [assistant(3, f"{run}-{i}", u) for i, u in enumerate(w_rows)])
    other = {"runId": "wf_9", "workflowName": "review-only", "durationMs": 1, "scriptPath": "/x/other.js"}
    (root / sid / "workflows" / "wf_9.json").write_text(json.dumps(other), encoding="utf-8")


class MeasureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        build(self.root)
        build(self.root, "sess-b", "2026-12-14-S9010-other")  # S9010 must not match S901

    def tearDown(self):
        self.tmp.cleanup()

    def test_find_sessions_matches_the_whole_number(self):
        self.assertEqual(ms.find_sessions(self.root, "S901"), ["sess-a"])
        self.assertEqual(ms.find_sessions(self.root, "S9010"), ["sess-b"])
        self.assertEqual(ms.find_sessions(self.root, "S902"), [])

    def test_counts(self):
        m = ms.measure(self.root, ["sess-a"])
        self.assertEqual(m["w_orchestrator"], 3350 + 1000 + 1000)  # m1 counted once although on two lines
        # subagents: agent-1 (3350) + wf_1 (3350) + wf_2 (3350 + 1000) + wf_3 (1000)
        self.assertEqual(m["w_subagents"], 3350 * 3 + 2000)
        self.assertEqual(m["w_total"], m["w_orchestrator"] + m["w_subagents"])
        self.assertEqual(m["tool_calls"], 3)  # one per tool_use id (m1 twice on two lines)
        self.assertEqual(m["snapshot_tool_calls"], 1)
        self.assertEqual(m["first_pr_minutes"], 20)  # gh pr create --help does not count
        self.assertEqual(m["tech_lead_messages"], 2)  # no reminder, notification, meta or tool result
        self.assertEqual(m["lanes"], 3)
        self.assertEqual(m["lane_median_minutes"], 50)
        self.assertEqual(m["lane_median_w"], 3350)
        self.assertEqual(m["lanes_budgeted"], 2)  # wf_3 was launched without a budget
        self.assertEqual(m["lanes_over_budget"], 2)

    def test_per_pr_and_summary(self):
        m = ms.with_per_pr(ms.measure(self.root, ["sess-a"]), 4)
        self.assertEqual(m["w_per_pr"], round(m["w_total"] / 4))
        self.assertNotIn("w_per_pr", ms.with_per_pr(ms.measure(self.root, ["sess-a"]), None))
        lines = ms.summary("S901", m)
        self.assertEqual(len(lines), 3)
        self.assertIn("3 lanes, median 50 min", lines[2])

    def test_no_transcript_is_an_error(self):
        with self.assertRaises(ValueError):
            ms.measure(self.root, [])
        with self.assertRaises(ValueError):
            ms.measure(self.root, ["missing"])

    def test_cli(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(ms.main(["S901", "--dir", str(self.root), "--json", "--prs", "2"]), 0)
        self.assertIn("w_per_pr", json.loads(out.getvalue()))
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(ms.main(["S902", "--dir", str(self.root)]), 1)

    def test_default_dir(self):
        self.assertTrue(str(ms.default_dir("/home/x/projects/AA-Ecosys")).endswith(
            ".claude/projects/-home-x-projects-AA-Ecosys"))


class RecordMeasureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "transcripts"
        build(self.root)
        self.path = Path(self.tmp.name) / ".tmp-session" / "S901-session.json"

    def tearDown(self):
        self.tmp.cleanup()

    def cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = rc.main([*argv, "--record", str(self.path)], now=dt.datetime(2026, 12, 15, 21, 0,
                                                                                  tzinfo=dt.timezone.utc))
        return code, out.getvalue()

    def test_measure_writes_the_record_and_keeps_interventions(self):
        self.assertEqual(self.cli("metric", "S901", "--interventions", "2")[0], 0)
        code, out = self.cli("measure", "S901", "--dir", str(self.root), "--prs", "5")
        self.assertEqual(code, 0, out)
        m = json.loads(self.path.read_text(encoding="utf-8"))["metrics"]
        self.assertEqual(m["interventions"], 2)
        self.assertEqual(m["lanes"], 3)
        self.assertEqual(m["w_per_pr"], round(m["w_total"] / 5))
        self.assertEqual(m["measured_at"], "2026-12-15T21:00+0000")
        node = co.load_schema()["properties"]["metrics"]
        self.assertEqual(co.schema_errors(m, node, co.load_schema(), "$.metrics"), [])
        _, todo = self.cli("todo", "S901")
        self.assertNotIn("not measured from the transcripts", todo)

    def test_measure_uses_the_record_pr_count(self):
        self.cli("metric", "S901", "--interventions", "0")
        rec = json.loads(self.path.read_text(encoding="utf-8"))
        rec["pr_counts"] = {"merged": 10}
        self.path.write_text(json.dumps(rec), encoding="utf-8")
        self.assertEqual(self.cli("measure", "S901", "--dir", str(self.root))[0], 0)
        m = json.loads(self.path.read_text(encoding="utf-8"))["metrics"]
        self.assertEqual(m["w_per_pr"], round(m["w_total"] / 10))

    def test_unmeasured_is_a_todo_and_missing_transcripts_fail(self):
        self.cli("metric", "S901", "--interventions", "0")
        self.assertIn("not measured from the transcripts", self.cli("todo", "S901")[1])
        code, out = self.cli("measure", "S901", "--dir", str(self.root / "none"))
        self.assertEqual(code, 1)
        self.assertIn("no transcript", out)


class RenderTest(unittest.TestCase):
    def test_measured_block(self):
        m = {"started_at": "2026-12-15T07:00+0700", "measured_at": "2026-12-15T21:00+0700", "w_total": 270_900_000,
             "w_orchestrator": 67_600_000, "w_subagents": 203_300_000, "lanes": 12, "lane_median_minutes": 50,
             "lane_median_w": 8_600_000, "tech_lead_messages": 34, "tool_calls": 1338}
        text = "\n".join(co.metrics_lines(m, merged=50))
        self.assertIn("- W cả phiên: 270,9M (điều phối 67,6M, subagent 203,3M); W mỗi PR: 5,4M", text)
        self.assertIn("- Lane: 12, trung vị 50 phút và 8,6M W", text)
        self.assertIn("- Tin nhắn Nghiệp gõ: 34", text)
        self.assertIn("; vượt budget 1/4", "\n".join(co.metrics_lines({**m, "lanes_budgeted": 4, "lanes_over_budget": 1})))
        self.assertIn("W mỗi PR: chưa đo", "\n".join(co.metrics_lines(m)))
        self.assertNotIn("W cả phiên", "\n".join(co.metrics_lines({"tool_calls": 3})))


class SnapshotProcessTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        build(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def ctx(self, session):
        return sn.Context(workspace=Path("/nonexistent-ws"), fetch_git=False, measure_session=session,
                          transcripts=self.root)

    def test_process_section(self):
        self.assertEqual([c.level for c in sn.sec_process(self.ctx(None))], ["SKIP"])
        checks = sn.sec_process(self.ctx("S901"))
        self.assertEqual([c.level for c in checks], ["OK"])
        self.assertIn("3 lanes", checks[0].text)
        self.assertEqual([c.level for c in sn.sec_process(self.ctx("S902"))], ["WARN"])
        self.assertIn("process", sn.SECTIONS)

    def test_measure_flag_is_checked(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            sn.main(["--section", "process", "--measure", "314"])


if __name__ == "__main__":
    unittest.main()
