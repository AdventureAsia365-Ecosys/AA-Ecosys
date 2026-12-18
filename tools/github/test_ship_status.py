"""Unit tests for ship_status.py (AA-1425 G): the ship wave log parser on sample logs (finished, refused, held, still
running, usage error), the wave process list, the PR CI state, and the whole table within its line budget.

Run: python3 -m unittest discover -s tools/github -p 'test_*.py'   (offline: ps, gh and aws are scripted, HTTP faked)
PR numbers, SHAs and log texts are invented in the shape the wave tool prints.
"""
from __future__ import annotations

import contextlib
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
sys.path.insert(0, str(HERE.parents[1] / "tools" / "session"))

import ship_status as ss  # noqa: E402
from test_snapshot import SHA_A, FakeRunner, ecs_rules, has  # noqa: E402

FINISHED = """PLAN
  at once (2, in parallel): AA-CIS-App#901, AA-Booking#77
PREFLIGHT
  ok  free memory 6.0 GiB (>= 4)
AA-CIS-App#901: all 30 checks green, head 1111aaaa
AA-CIS-App#901: MERGED 2222bbbb
AA-Booking#77: REFUSED: red checks: CI / Unit (failure)
apply booking/012: AA-Booking#76 merged, copy + apply
SUMMARY
  AA-CIS-App#901: ok - MERGED 2222bbbb
  AA-Booking#76: ok - MERGED 3333cccc
  AA-Booking#77: exit 3 - AA-Booking#77 REFUSED: red checks: CI / Unit (failure)
  AA-Ecosys#55: exit 4 - skipped: AA-Booking#77 not merged
  AA-Partner#88: exit 7 - apply held: job tables busy (crm.job: sync=1)
  apply booking/012: applied
  apply crm/031: held: job tables busy
  preflight: passed (session, memory, no red check before queueing)
  first-pass ship rate: 2/5 (40%) (merged on the first queue attempt, no merge-main push, no check re-run)
RESUME: run the same command again once the job tables are idle
{"exit": 3}
"""
CLEAN = """AA-Ecosys#50: all 12 checks green, head 4444dddd
AA-Ecosys#50: MERGED 5555eeee
SUMMARY
  AA-Ecosys#50: ok - MERGED 5555eeee
{"exit": 0}
"""
RUNNING = """PLAN
  at once (2, in parallel): AA-CIS-App#910, AA-Partner#91
AA-CIS-App#910: all 30 checks green, head 6666ffff
AA-CIS-App#910: AA-CIS-App #910 in queue: AWAITING_CHECKS position 2
AA-CIS-App#910: AA-CIS-App #910 in queue: AWAITING_CHECKS position 1
AA-Partner#91: MERGED 7777aaaa
"""
USAGE = "ERROR cannot read target 'root#': use '<Repo> <pr>' or '<Repo>#<pr>'\n"


class ParseLogTest(unittest.TestCase):
    def test_finished_wave(self):
        w = ss.parse_log("ship-w1.log", FINISHED)
        self.assertTrue(w.finished)
        self.assertEqual(w.exit, 3)
        self.assertEqual(w.first_pass, "2/5")
        self.assertTrue(w.resume.startswith("RESUME"))
        states = {e.target: e.state for e in w.entries}
        self.assertEqual(states, {"AA-CIS-App#901": "merged", "AA-Booking#76": "merged", "AA-Booking#77": "refused",
                                  "AA-Ecosys#55": "skipped", "AA-Partner#88": "held", "apply booking/012": "applied",
                                  "apply crm/031": "held"})
        refused = next(e for e in w.entries if e.target == "AA-Booking#77")
        self.assertEqual(ss.entry_text(refused), "red checks: CI / Unit (failure)")
        self.assertEqual(ss.entry_text(next(e for e in w.entries if e.target == "AA-Ecosys#55")),
                         "AA-Booking#77 not merged")

    def test_running_wave_keeps_the_newest_line_per_pr(self):
        w = ss.parse_log("ship-w2.log", RUNNING)
        self.assertFalse(w.finished)
        by = {e.target: e for e in w.entries}
        self.assertEqual(by["AA-CIS-App#910"].state, "waiting")
        self.assertIn("position 1", by["AA-CIS-App#910"].text)
        self.assertEqual(by["AA-Partner#91"].state, "merged?")  # no exit line yet: not confirmed (AA-1425 I)

    def test_merged_only_from_the_exit_line(self):
        # AA-1425 slice I: a SUMMARY without the final {"exit": N} line (killed, or read through a pipe) confirms nothing
        no_exit = CLEAN.replace('{"exit": 0}\n', "")
        w = ss.parse_log("ship-k.log", no_exit)
        self.assertEqual([e.state for e in w.entries], ["merged?"])
        self.assertFalse(ss.is_clean(w))
        self.assertIn("AA-Ecosys#50 merged?:", "\n".join(ss.wave_lines([w], budget=10)))
        self.assertFalse(ss.is_clean(ss.parse_log("ship-k.log", CLEAN.replace('{"exit": 0}', '{"exit": 4}'))))
        self.assertEqual(ss.parse_log("ship-k.log", CLEAN.replace('{"exit": 0}', '{"exit": 4}')).entries[0].state,
                         "merged")

    def test_usage_error_and_clean(self):
        self.assertEqual(ss.parse_log("ship-x.log", USAGE).error.split(":")[0], "cannot read target 'root#'")
        self.assertTrue(ss.is_clean(ss.parse_log("ship-c.log", CLEAN)))
        self.assertFalse(ss.is_clean(ss.parse_log("ship-w1.log", FINISHED)))


class WaveLinesTest(unittest.TestCase):
    def waves(self):
        return [ss.parse_log("ship-c1.log", CLEAN, 1.0), ss.parse_log("ship-c2.log", CLEAN, 2.0),
                ss.parse_log("ship-w1.log", FINISHED, 3.0), ss.parse_log("ship-x.log", USAGE, 4.0),
                ss.parse_log("ship-c3.log", CLEAN, 5.0), ss.parse_log("ship-w2.log", RUNNING, 6.0)]

    def test_layout(self):
        waves = self.waves()
        waves[-1].pid = 4242
        out = ss.wave_lines(waves, budget=30)
        text = "\n".join(out)
        self.assertEqual(out[0], "WAVES  6 log(s)")
        self.assertIn("2 earlier wave(s) all merged / applied: c1, c2", out[1])
        self.assertIn("ship-w1.log", text)
        self.assertIn("exit 3:", text)
        self.assertIn("AA-Booking#77 refused: red checks: CI / Unit (failure)", text)
        self.assertIn("apply crm/031 held:", text)
        self.assertIn("ERROR: cannot read target", text)
        self.assertIn("RUNNING pid 4242", text)
        self.assertIn("AA-CIS-App#910 waiting:", text)
        self.assertNotIn("AA-CIS-App#901 ", text)  # merged entries get no detail line
        self.assertTrue(all(len(x) <= ss.LINE_WIDTH for x in out))

    def test_budget_keeps_the_newest(self):
        out = ss.wave_lines(self.waves(), budget=5)
        self.assertLessEqual(len(out), 6)
        self.assertIn("older wave(s) not shown", "\n".join(out))
        self.assertTrue(any("ship-w2.log" in x for x in out))  # the newest wave always shows

    def test_no_logs(self):
        self.assertEqual(ss.wave_lines([], 10), ["WAVES  no ship log found"])


class ProcsTest(unittest.TestCase):
    def test_only_the_wave_tool_itself(self):
        r = FakeRunner().add(has("ps"), out="\n".join([
            "  101   600 python3 tools/github/ship_wave.py cis#910 crm#91 --wait-deploy",
            "  102    30 bash -c python3 tools/github/ship_wave.py cis#910 > log",
            "  103     5 grep ship_wave",
            "  104   120 /usr/bin/python3 -m ship_wave root#50",
            "  105    10 python3 tools/github/ship_status.py",
        ]))
        procs = ss.wave_processes(r, proc=Path("/nonexistent-proc"))
        self.assertEqual([p["pid"] for p in procs], [101, 104])
        lines = ss.proc_lines(procs)
        self.assertEqual(lines[0], "PROCS  2 ship wave process(es)")
        self.assertIn("pid 101 10 min -> -: cis#910 crm#91", lines[1])
        self.assertEqual(ss.proc_lines([]), ["PROCS  no ship wave process running"])

    def test_stdout_link_maps_a_running_log(self):
        tmp = Path(tempfile.mkdtemp(prefix="test-ship-status-"))
        self.addCleanup(shutil.rmtree, tmp, True)
        session = tmp / ".tmp-session" / "S900"
        session.mkdir(parents=True)
        log = session / "ship-w2.log"
        log.write_text(RUNNING, encoding="utf-8")
        (session / "ship-c1.log").write_text(CLEAN, encoding="utf-8")
        (tmp / "proc" / "101" / "fd").mkdir(parents=True)
        os.symlink(log, tmp / "proc" / "101" / "fd" / "1")
        r = FakeRunner().add(has("ps"), out="  101   60 python3 tools/github/ship_wave.py cis#910\n")
        ctx = ss.sn.Context(runner=r, workspace=tmp, fetch_git=False, profile="p")
        waves = ss.collect_waves(ctx, None, None, ss.wave_processes(r, proc=tmp / "proc"))
        self.assertEqual({w.name: w.pid for w in waves}, {"ship-c1.log": None, "ship-w2.log": 101})


class CiStateTest(unittest.TestCase):
    def test_rollup(self):
        self.assertEqual(ss.ci_state([]), "none")
        self.assertEqual(ss.ci_state([{"status": "COMPLETED", "conclusion": "SUCCESS"},
                                      {"state": "SUCCESS"}]), "green")
        self.assertEqual(ss.ci_state([{"status": "IN_PROGRESS", "conclusion": ""},
                                      {"status": "COMPLETED", "conclusion": "SKIPPED"}]), "pending")
        self.assertEqual(ss.ci_state([{"status": "IN_PROGRESS"}, {"status": "COMPLETED", "conclusion": "FAILURE"}]),
                         "red")
        self.assertEqual(ss.ci_state([{"state": "PENDING"}]), "pending")
        self.assertEqual(ss.ci_state([{"state": "ERROR"}]), "red")


def fetch_ok(url: str) -> tuple[int, str]:
    sha = SHA_A if "tripplanner" not in url else "c" * 40
    return 200, json.dumps({"status": "ok", "git_sha": sha, "schema_version": "100"})


class TableTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="test-ship-status-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        s = self.tmp / ".tmp-session"
        for n in (899, 900):
            (s / f"S{n}").mkdir(parents=True)
        (s / "S899" / "ship-old.log").write_text(FINISHED, encoding="utf-8")  # an older session: not read
        (s / "S900" / "ship-w1.log").write_text(FINISHED, encoding="utf-8")
        (s / "S900" / "ship-c1.log").write_text(CLEAN, encoding="utf-8")

    def runner(self) -> FakeRunner:
        r = FakeRunner()
        r.add(has("ps"), out="  7 1 python3 tools/github/ship_status.py\n")
        pr = [{"number": 901, "author": {"login": "aa-agent", "is_bot": False}, "isDraft": False,
               "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "FAILURE"}]},
              {"number": 902, "author": {"login": "app/dependabot", "is_bot": True}, "isDraft": False,
               "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "SUCCESS"}]}]
        r.add(lambda a: a[:3] == ["gh", "pr", "list"] and "AdventureAsia365-Ecosys/AA-CIS-App" in a,
              out=json.dumps(pr))
        r.add(lambda a: a[:3] == ["gh", "pr", "list"], out="[]")
        r.add(lambda a: a[:3] == ["gh", "run", "list"],
              out=json.dumps([{"workflowName": "CI", "conclusion": "success", "status": "completed"}]))
        ecs_rules(r, rollout="COMPLETED")
        return r

    def test_whole_table_fits(self):
        r = self.runner()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = ss.main([], runner=r, fetch=fetch_ok, workspace=self.tmp, proc=self.tmp / "proc")
        self.assertEqual(rc, 0)
        out = buf.getvalue().splitlines()
        text = "\n".join(out)
        self.assertLessEqual(len(out), ss.MAX_LINES)
        self.assertTrue(out[0].startswith("Ship status "))
        self.assertIn("WAVES  2 log(s)", text)
        self.assertNotIn("ship-old.log", text)
        self.assertIn("AA-Booking#77 refused", text)
        self.assertIn("PROCS  no ship wave process running", text)
        self.assertIn("AA-CIS-App", text)
        self.assertIn("PRs #901 red | bot #902 green", text)
        self.assertIn("ECS    8/8 rollout COMPLETED", text)
        self.assertIn("cis-dev-api r10 dev-aaaaaaaa", text)
        self.assertIn("cis-api aaaaaaaa =img", text)
        self.assertIn("tp-web cccccccc != img aaaaaaaa", text)
        self.assertFalse(r.ran("execute-command"))  # read-only: no ECS exec, no write
        self.assertFalse(any(a[:2] == ["gh", "pr"] and a[2] not in ("list", "view") for a, _ in r.calls))

    def test_sections_and_since(self):
        r = self.runner()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ss.main(["--section", "waves", "--since", "2999-01-01T00:00"], runner=r, fetch=fetch_ok,
                    workspace=self.tmp, proc=self.tmp / "proc")
        self.assertEqual(buf.getvalue().splitlines()[1:], ["WAVES  no ship log found"])
        self.assertFalse(r.ran("describe-services"))
        with self.assertRaises(SystemExit):
            ss.parse_sections("waves,nope")
        with self.assertRaises(SystemExit):
            ss.parse_since("yesterday")

    def test_json(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ss.main(["--json", "--section", "waves,procs", "--logs", str(self.tmp / ".tmp-session" / "S900")],
                    runner=self.runner(), fetch=fetch_ok, workspace=self.tmp, proc=self.tmp / "proc")
        doc = json.loads(buf.getvalue())
        self.assertEqual(sorted(w["name"] for w in doc["waves"]), ["ship-c1.log", "ship-w1.log"])
        self.assertEqual(doc["procs"], [])


if __name__ == "__main__":
    unittest.main()
