"""Unit tests for plan_sync.py (S263, AA-896 lane plan-sync): merge rules, file format, guards, CLI modes.

Run: python3 -m unittest discover -s tools/linear -p 'test_*.py'   (stdlib only, no Linear key, no network)
Fixtures are invented issues; account-like numbers and ARNs are built at run time, never written literally.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import plan_sync as ps  # noqa: E402

FAKE_ACCOUNT = "0" * 12
FAKE_ARN = "ar" + "n:aws:iam::" + FAKE_ACCOUNT + ":role/x"


def plan_issue(ident, **kw):
    base = {"id": ident, "title": f"Invented task {ident}", "status": "Backlog", "priority": "Medium",
            "project": "core", "milestone": "M1", "session": "S300", "size": "M",
            "next": "L1 · wire the widget", "needs": ""}
    base.update(kw)
    return base


def node(ident, *, title=None, state=("Backlog", "backlog"), priority=3, project="CIS Core — Invented",
         due=None, archived=False, trashed=False, created="2026-01-02T00:00:00.000Z"):
    return {"identifier": ident, "title": title or f"Invented task {ident}", "priority": priority, "dueDate": due,
            "archivedAt": "2026-01-03T00:00:00.000Z" if archived else None, "trashed": trashed,
            "createdAt": created, "state": {"name": state[0], "type": state[1]},
            "project": {"name": project} if project else None}


def make_plan(issues):
    return {"updated": "2026-01-01", "session": "S299", "next_session": "S300", "source": "invented",
            "projects": {"core": "Core", "data": "Data", "crm": "CRM", "portal": "Portal", "tpbk": "TP & BK"},
            "milestones": [{"id": "M1", "name": "First", "status": "active", "window": "S300",
                            "criteria": [{"text": "a thing works", "done": False}]}],
            "checks": [], "waiting": [], "log": [], "issues": issues}


class NormalizeTest(unittest.TestCase):
    def test_priority_labels(self):
        self.assertEqual([ps.normalize(node("AA-1", priority=p))["priority"] for p in range(5)],
                         ["No priority", "Urgent", "High", "Medium", "Low"])
        self.assertEqual(ps.normalize(node("AA-1", priority=None))["priority"], "No priority")

    def test_project_prefixes(self):
        cases = {"Data Platform — X": "data", "CIS Core — Y": "core", "CIS Portal — Z": "portal",
                 "TripPlanner & AA-Booking": "tpbk", "AA-Booking (AAA) — Foundation": "tpbk",
                 "Partner CRM — AA-Partner": "crm"}
        for name, key in cases.items():
            self.assertEqual(ps.project_key(name), key, name)
        self.assertIsNone(ps.project_key("Some Other Project"))
        self.assertIsNone(ps.project_key(None))
        self.assertEqual(ps.normalize(node("AA-1", project=None))["project"], "other")


class LogShapeTest(unittest.TestCase):
    """S315: a log entry whose notes was a string broke the whole tracker page (e.notes.map is not a function)."""

    def test_a_log_field_that_is_not_a_list_is_an_error(self):
        plan = make_plan([])
        plan["log"] = [{"session": "S299", "date": "01/01/2026", "closed": [], "canceled": [], "created": [],
                        "reopened": [], "notes": "one line"}]
        errors, _ = ps.validate(plan)
        self.assertTrue(any("'notes' must be a list" in e for e in errors), errors)
        plan["log"][0]["notes"] = ["one line"]
        self.assertEqual(ps.validate(plan)[0], [])


class MergeTest(unittest.TestCase):
    def test_linear_fields_overwrite_hand_fields_stay(self):
        plan = make_plan([plan_issue("AA-10", status="Todo", priority="Low", next="L2 · keep me", needs="ask")])
        linear = [ps.normalize(node("AA-10", title="Renamed task", state=("In Progress", "started"), priority=2,
                                    project="Data Platform — Invented"))]
        new, diff = ps.merge(plan, linear)
        got = new["issues"][0]
        self.assertEqual((got["title"], got["status"], got["priority"], got["project"]),
                         ("Renamed task", "In Progress", "High", "data"))
        self.assertEqual((got["next"], got["needs"], got["milestone"], got["session"], got["size"]),
                         ("L2 · keep me", "ask", "M1", "S300", "M"))
        self.assertEqual({c[1] for c in diff["changed"]}, {"title", "status", "priority", "project"})
        self.assertEqual(plan["issues"][0]["status"], "Todo", "merge must not modify its input")

    def test_private_issue_keeps_its_plan_title(self):
        plan = make_plan([plan_issue("AA-11", title="AA-11 (details private)", status="Todo", private=True)])
        linear = [ps.normalize(node("AA-11", title="Secret working title", state=("In Progress", "started")))]
        new, diff = ps.merge(plan, linear)
        self.assertEqual(new["issues"][0]["title"], "AA-11 (details private)")
        self.assertEqual(new["issues"][0]["status"], "In Progress")
        self.assertNotIn("Secret working title", repr(diff))

    def test_closed_issue_removed_with_reason(self):
        plan = make_plan([plan_issue("AA-10"), plan_issue("AA-11")])
        new, diff = ps.merge(plan, [ps.normalize(node("AA-11"))], {"AA-10": "Done in Linear"})
        self.assertEqual([i["id"] for i in new["issues"]], ["AA-11"])
        self.assertEqual(diff["removed"], [("AA-10", "Done in Linear")])

    def test_unknown_reason_when_not_in_closed_map(self):
        _, diff = ps.merge(make_plan([plan_issue("AA-10")]), [])
        self.assertIn("not open in Linear", diff["removed"][0][1])

    def test_new_issue_gets_slot_defaults_sorted_by_number(self):
        plan = make_plan([plan_issue("AA-10")])
        linear = [ps.normalize(node(i)) for i in ("AA-10", "AA-120", "AA-12")]
        new, diff = ps.merge(plan, linear)
        self.assertEqual([i["id"] for i in new["issues"]], ["AA-10", "AA-12", "AA-120"])
        self.assertEqual(diff["added"], ["AA-12", "AA-120"])
        added = new["issues"][1]
        self.assertEqual((added["milestone"], added["session"], added["needs"], added["size"], added["next"]),
                         ("later", "unscheduled", "cần xếp slot", "", ""))
        self.assertEqual(list(added), [k for k in ps.KEY_ORDER if k in added])

    def test_due_linear_wins_plan_only_due_kept_with_warning(self):
        plan = make_plan([plan_issue("AA-10", due="2026-02-01"), plan_issue("AA-11", due="2026-03-01"),
                          plan_issue("AA-12")])
        linear = [ps.normalize(node("AA-10", due="2026-02-05")), ps.normalize(node("AA-11")),
                  ps.normalize(node("AA-12", due="2026-04-01"))]
        new, diff = ps.merge(plan, linear)
        self.assertEqual([i.get("due") for i in new["issues"]], ["2026-02-05", "2026-03-01", "2026-04-01"])
        self.assertTrue(any("AA-11" in w and "set it in Linear" in w for w in diff["warnings"]))
        self.assertEqual(list(new["issues"][2])[-1], "due")

    def test_archived_open_issue_kept_with_warning(self):
        new, diff = ps.merge(make_plan([plan_issue("AA-10")]), [ps.normalize(node("AA-10", archived=True))])
        self.assertEqual(len(new["issues"]), 1)
        self.assertTrue(any("archived" in w for w in diff["warnings"]))

    def test_trashed_or_closed_nodes_count_as_gone(self):
        linear = [ps.normalize(node("AA-10", trashed=True)), ps.normalize(node("AA-11", state=("Done", "completed")))]
        new, diff = ps.merge(make_plan([plan_issue("AA-10"), plan_issue("AA-11")]), linear)
        self.assertEqual(new["issues"], [])
        self.assertEqual(len(diff["removed"]), 2)

    def test_unknown_project_warns_and_maps_to_other(self):
        new, diff = ps.merge(make_plan([]), [ps.normalize(node("AA-10", project="Brand New Project"))])
        self.assertEqual(new["issues"][0]["project"], "other")
        self.assertTrue(any("Brand New Project" in w for w in diff["warnings"]))

    def test_no_changes_when_in_sync(self):
        plan = make_plan([plan_issue("AA-10")])
        new, diff = ps.merge(plan, [ps.normalize(node("AA-10"))])
        self.assertFalse(ps.has_changes(diff))
        self.assertEqual(new, plan)


class FormatTest(unittest.TestCase):
    def test_real_plan_round_trips_byte_for_byte(self):
        text = ps.PLAN.read_text(encoding="utf-8")
        self.assertEqual(ps.dumps(json.loads(text)), text)

    def test_stamp_sets_dates_and_session(self):
        out = ps.stamp(make_plan([]), "2026-01-05", "2026-01-05T01:02Z", "S301")
        self.assertEqual(list(out)[:2], ["updated", "synced_at"])
        self.assertEqual((out["updated"], out["synced_at"], out["session"], out["next_session"]),
                         ("2026-01-05", "2026-01-05T01:02Z", "S301", "S302"))
        again = ps.stamp(out, "2026-01-06", "2026-01-06T00:00Z")
        self.assertEqual((again["synced_at"], again["session"]), ("2026-01-06T00:00Z", "S301"))

    def test_close_session_sets_log_and_slots(self):
        plan = make_plan([plan_issue("AA-1"), plan_issue("AA-2")])
        plan["log"] = [{"session": "S299", "date": "01/01/2026", "closed": [], "canceled": [], "created": [],
                        "reopened": [], "notes": "older"}]
        entry = {"date": "05/01/2026", "closed": ["AA-9"], "canceled": [], "created": [], "reopened": [],
                 "notes": "invented close", "ignored": "x"}
        out, warnings = ps.close_session(plan, "S300", entry, [{"issue": "AA-2", "text": "first step"},
                                                                 {"issue": "AA-7", "text": "gone"}, {"text": "no id"}])
        self.assertEqual((out["session"], out["next_session"]), ("S300", "S301"))
        self.assertEqual(list(out["log"][0]), list(ps.LOG_KEYS))
        self.assertEqual([x["session"] for x in out["log"]], ["S300", "S299"])
        self.assertEqual((out["issues"][1]["session"], out["issues"][1]["next"]), ("S301", "first step"))
        self.assertEqual(out["issues"][0], plan["issues"][0])
        self.assertEqual(len(warnings), 1)
        self.assertIn("AA-7", warnings[0])
        self.assertEqual(plan["session"], "S299")  # the input is not changed
        again, _ = ps.close_session(out, "S300", dict(entry, notes="second run"))
        self.assertEqual([x["session"] for x in again["log"]], ["S300", "S299"])
        self.assertEqual(again["log"][0]["notes"], ["second run"])
        self.assertEqual(list(again), list(plan))  # keys keep the file order
        with self.assertRaises(ValueError):
            ps.close_session(plan, "next", entry)

    def test_close_session_on_the_real_plan_keeps_the_format(self):
        plan = json.loads(ps.PLAN.read_text(encoding="utf-8"))
        out, _ = ps.close_session(plan, "S9001", {"date": "02/01/2031", "closed": [], "canceled": [], "created": [],
                                                  "reopened": [], "notes": "invented"})
        text = ps.dumps(out)
        self.assertEqual(ps.dumps(json.loads(text)), text)
        self.assertEqual(ps.validate(out)[0], [])

    def test_js_arrays_from_index(self):
        ses, ms = ps.orders(ps.INDEX)
        self.assertIn("unscheduled", ses)
        self.assertIn("later", ms)
        self.assertIsNone(ps.js_array("var X = 1;", "SES_ORDER"))


class GuardTest(unittest.TestCase):
    def test_safety_flags_account_ids_and_arns(self):
        self.assertTrue(ps.safety_problems(f"id {FAKE_ACCOUNT} here"))
        self.assertTrue(ps.safety_problems(FAKE_ARN))
        self.assertEqual(ps.safety_problems("AA-1003 due 2026-11-03, 1234567890123 is 13 digits"), [])

    def test_arn_only_at_a_word_start(self):
        self.assertEqual(ps.safety_problems("Learn: how the invented widget works; barn: red"), [])
        self.assertTrue(ps.safety_problems(f"see ({FAKE_ARN})"))

    def test_validate_real_plan_has_no_errors(self):
        ses, ms = ps.orders(ps.INDEX)
        errors, _ = ps.validate(json.loads(ps.PLAN.read_text(encoding="utf-8")), ses, ms)
        self.assertEqual(errors, [])

    def test_validate_errors_and_warnings(self):
        plan = make_plan([plan_issue("AA-10", due="soon", priority="Big", session="Sx", milestone="Mx"),
                          plan_issue("AA-10")])
        plan["milestones"][0]["risks"] = [{"text": "x"}]
        plan["source"] = f"see {FAKE_ACCOUNT}"
        errors, warnings = ps.validate(plan, ["S300"], ["M1"])
        joined = "\n".join(errors)
        for part in ("not YYYY-MM-DD", "priority 'Big'", "listed twice", "risk keys", "public safety"):
            self.assertIn(part, joined)
        self.assertTrue(any("Sx" in w for w in warnings) and any("Mx" in w for w in warnings))

    def test_validate_warns_on_a_number_with_a_unit_and_no_setting(self):
        # AA-1449: open criteria and next lines that name a number with a unit and not the word "setting" warn.
        plan = make_plan([plan_issue("AA-10", next="L1 · keep the widget 30 days"),
                          plan_issue("AA-11", next="L1 · keep the widget for the setting cis.zz.keep_days (30 days)")])
        plan["milestones"][0]["criteria"] += [{"text": "cap 10 USD/tháng", "done": False},
                                              {"text": "done 7 days ago", "done": True}]
        errors, warnings = ps.validate(plan, ["S300"], ["M1"])
        self.assertEqual(errors, [])
        self.assertEqual([w for w in warnings if "no 'setting'" in w], [
            "M1: criterion names a number with a unit and no 'setting': cap 10 USD/tháng",
            "AA-10: next names a number with a unit and no 'setting': L1 · keep the widget 30 days",
        ])

    def test_milestone_drift_errors(self):
        # AA-1118: done with an open criterion; all criteria done but not done; done with an open issue slotted.
        plan = make_plan([plan_issue("AA-20", milestone="M3")])
        plan["milestones"] = [
            {"id": "M1", "name": "a", "status": "done", "window": "w",
             "criteria": [{"text": "x", "done": True}, {"text": "y", "done": False}]},
            {"id": "M2", "name": "b", "status": "next", "window": "w",
             "criteria": [{"text": "x", "done": True}, {"text": "y", "done": True}]},
            {"id": "M3", "name": "c", "status": "done", "window": "w", "criteria": [{"text": "x", "done": True}]},
            {"id": "M4", "name": "d", "status": "later", "window": "w", "criteria": []},
        ]
        errors, _ = ps.milestone_drift(plan)
        self.assertEqual(errors, [
            "M1: status done but 1 of 2 criteria are open",
            "M2: all 2 criteria are done but status is 'next'; set it to done",
            "M3: status done but open issues are still slotted to it: AA-20",
        ])
        errors, _ = ps.validate(plan, ["S300"], ["M1", "M2", "M3", "M4"])
        self.assertEqual(len([e for e in errors if e.startswith("M")]), 3)

    def test_milestone_drift_warns_on_criteria_naming_only_closed_issues(self):
        plan = make_plan([plan_issue("AA-30", milestone="M1")])
        plan["log"] = [{"session": "S300", "closed": ["AA-25"], "created": ["AA-31"]}]
        plan["milestones"][0]["criteria"] = [
            {"text": "AA-21 and AA-22 shipped", "done": False},   # both gone from issues[]: closed -> warn
            {"text": "AA-21 and AA-30 shipped", "done": False},   # AA-30 still open -> no warning
            {"text": "AA-40 shipped", "done": False},             # newer than every id the plan knows -> no warning
            {"text": "no issue named", "done": False},
            {"text": "AA-21 done", "done": True},
        ]
        errors, warnings = ps.milestone_drift(plan)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, ["M1: criterion 1 is open but names only closed issues (AA-21, AA-22): "
                                    "tick it or say what is left"])

    def test_scope_allows_only_linear_owned_changes(self):
        base = make_plan([plan_issue("AA-10"), plan_issue("AA-11")])
        synced, _ = ps.merge(base, [ps.normalize(node("AA-10", state=("Todo", "unstarted"))),
                                    ps.normalize(node("AA-13", due="2026-05-01"))])
        synced = ps.stamp(synced, "2026-01-05", "2026-01-05T00:00Z")
        self.assertEqual(ps.scope_violations(base, synced), [])
        hand = json.loads(json.dumps(synced))
        hand["issues"][0]["next"] = "edited"
        hand["checks"] = [{"due": "x", "issue": "AA-10", "text": "y"}]
        hand["session"] = "S301"
        got = ps.scope_violations(base, hand)
        self.assertTrue(any("'next'" in g for g in got))
        self.assertTrue(any("'checks'" in g for g in got))
        self.assertTrue(any("'session'" in g for g in got))


TODAY = ps.dt.date(2026, 12, 6)


class FlowTest(unittest.TestCase):
    """AA-1283: WIP cap with In Review, waiting tags, milestone baseline / forecast."""

    def wip_plan(self, n_progress, n_review, extra=()):
        issues = [plan_issue(f"AA-{100 + k}", status="In Progress") for k in range(n_progress)]
        issues += [plan_issue(f"AA-{200 + k}", status="In Review") for k in range(n_review)]
        return make_plan(issues + list(extra))

    def test_wip_counts_in_review_and_goes_red_over_the_cap(self):
        red, _, info = ps.flow_report(self.wip_plan(3, 5), TODAY)
        self.assertEqual(red, [])
        self.assertTrue(info[0].startswith("WIP 8 of cap 8 (3 In Progress, 5 In Review)"))
        red, _, _ = ps.flow_report(self.wip_plan(3, 6), TODAY)
        self.assertEqual(len(red), 1)
        self.assertIn("WIP 9 of cap 8 (3 In Progress, 6 In Review)", red[0])

    def test_dated_triggers_and_waiting_date_are_listed_apart(self):
        extra = [plan_issue("AA-301", status="In Review", session="at go-live"),
                 plan_issue("AA-302", status="In Progress", session="parked"),
                 plan_issue("AA-303", status="In Review", session="≥29/12"),
                 plan_issue("AA-304", status="In Review", session=">=15/01/2027"),
                 plan_issue("AA-305", status="In Review", session="05/2027"),
                 plan_issue("AA-306", status="In Review", needs="waiting:date until 2026-12-20 vendor report"),
                 plan_issue("AA-307", status="Backlog", session="at go-live")]   # not WIP at all
        red, _, info = ps.flow_report(self.wip_plan(2, 6, extra), TODAY)
        self.assertEqual(red, [])
        self.assertIn("WIP 8 of cap 8", info[0])
        self.assertTrue(info[1].startswith("waiting for a date, not counted (6): AA-301 (at go-live), AA-302 (parked)"))
        self.assertNotIn("AA-307", info[1])

    def test_rows_that_wait_on_a_closed_issue_are_red(self):
        # S313 lesson 201 (AA-1425): AA-40 was closed at the last sync, yet rows still wait for it
        plan = make_plan([plan_issue("AA-41"), plan_issue("AA-45", needs="sau AA-40; người duyệt: tech lead"),
                          plan_issue("AA-46", needs="Sau AA-40, AA-41"),
                          plan_issue("AA-47", needs="evidence in AA-40, then after AA-41"), plan_issue("AA-90")])
        plan["waiting"] = [{"who": "Tech lead", "text": "chờ site WordPress (AA-40)"},
                           {"who": "Tech lead", "issue": "AA-41", "text": "như AA-40 đã làm"},
                           {"who": "Tech lead", "issue": "AA-95", "text": "opened after the last sync"}]
        plan["checks"] = [{"due": "20/12", "issue": "AA-40", "text": "đọc lại số"}]
        red, _, _ = ps.flow_report(plan, TODAY)
        self.assertEqual(len(red), 3, red)
        self.assertTrue(red[0].startswith("waiting row 'chờ site WordPress (AA-40)' names AA-40"))
        self.assertTrue(red[1].startswith("checks row 'đọc lại số' names AA-40"))
        self.assertTrue(red[2].startswith("AA-45: needs still waits for AA-40"))

    def test_a_date_that_has_come_counts_again(self):
        extra = [plan_issue("AA-311", status="In Review", session="≥04/12"),
                 plan_issue("AA-312", status="In Review", needs="waiting:date until 2026-12-01 reseller bill")]
        red, warnings, _ = ps.flow_report(self.wip_plan(0, 7, extra), TODAY)
        self.assertIn("WIP 9 of cap 8", red[0])
        self.assertIn("AA-311", red[0])
        self.assertIn("AA-312", red[0])
        self.assertTrue(any("AA-312: waiting:date until 2026-12-01 has passed" in w for w in warnings))

    def test_session_date_year_and_labels(self):
        self.assertEqual(ps.session_date("≥04/01", TODAY), ps.dt.date(2027, 1, 4))   # nearest to today
        self.assertEqual(ps.session_date("≥04/12", TODAY), ps.dt.date(2026, 12, 4))
        self.assertEqual(ps.session_date("05/2027", TODAY), ps.dt.date(2027, 5, 1))
        self.assertEqual(ps.session_date(">=1/2/27", TODAY), ps.dt.date(2027, 2, 1))
        for label in ("S306", "TL-11 lift", "≥31/02", "unscheduled"):
            self.assertIsNone(ps.session_date(label, TODAY), label)

    def test_waiting_human_older_than_the_limit_without_a_date_is_red(self):
        plan = make_plan([
            plan_issue("AA-401", needs="waiting:human since 2026-11-14 Tech lead: approve the rule"),   # 22 days
            plan_issue("AA-402", needs="waiting:human since 2026-11-15 Tech lead: approve"),            # 21 days
            plan_issue("AA-403", needs="waiting:human since 2026-10-01 until 2026-12-20 Business owner"),
            plan_issue("AA-404", needs="waiting:human since 2026-10-01 until 2026-12-01 Business owner"),
            plan_issue("AA-405", needs="waiting:human Tech lead: someday"),
            plan_issue("AA-406", needs="waiting:date vendor"),
            plan_issue("AA-407", needs="waiting:human since 2026-02-30 bad date"),
        ])
        red, warnings, _ = ps.flow_report(plan, TODAY)
        self.assertEqual(len(red), 1)
        self.assertTrue(red[0].startswith("AA-401: waiting on a person for 22 days (since 2026-11-14)"))
        joined = "\n".join(warnings)
        self.assertIn("AA-404: waiting:human until 2026-12-01 has passed", joined)
        self.assertIn("AA-405: waiting:human without 'since YYYY-MM-DD'", joined)
        self.assertIn("AA-406: waiting:date without 'until YYYY-MM-DD'", joined)
        self.assertIn("AA-407: waiting:human without 'since YYYY-MM-DD'", joined)
        self.assertNotIn("AA-403", joined)

    def test_rules_block_overrides_the_defaults(self):
        plan = self.wip_plan(0, 5, [plan_issue("AA-501", needs="waiting:human since 2026-11-30 x")])
        plan["rules"] = {"wip_cap": 4, "waiting_human_max_days": 5}
        red, _, _ = ps.flow_report(plan, TODAY)
        self.assertEqual(len(red), 2)
        self.assertIn("WIP 5 of cap 4", red[0])
        plan["rules"] = {"wip_cap": "eight", "other": 1}
        errors, warnings = ps.validate(plan, ["S300"], ["M1"])
        self.assertTrue(any("rules: wip_cap must be a positive whole number" in e for e in errors))
        self.assertTrue(any("rules: unknown key 'other'" in w for w in warnings))
        self.assertEqual(ps.flow_rules(plan)["wip_cap"], 8)

    def test_milestone_baseline_and_forecast(self):
        plan = make_plan([])
        plan["milestones"] = [
            {"id": "MA", "name": "a", "status": "active", "window": "w", "criteria": [],
             "baseline": "2026-11-30", "forecast": "2026-12-01"},                 # forecast overdue
            {"id": "MB", "name": "b", "status": "now", "window": "w", "criteria": [], "baseline": "2026-12-01"},
            {"id": "MC", "name": "c", "status": "next", "window": "w", "criteria": [],
             "baseline": "2026-12-10", "forecast": "2026-12-24"},                 # slipped, not late
            {"id": "MD", "name": "d", "status": "done", "window": "w", "criteria": [], "forecast": "2026-01-01"},
            {"id": "ME", "name": "e", "status": "later", "window": "w", "criteria": [], "forecast": "soon"},
        ]
        _, warnings, info = ps.flow_report(plan, TODAY)
        self.assertEqual(warnings, [
            "MA: forecast 2026-12-01 is overdue: set a new forecast or close the milestone",
            "MB: baseline 2026-12-01 has passed with no forecast: set 'forecast'",
        ])
        self.assertIn("MC: forecast 2026-12-24 is 14 days after the baseline 2026-12-10", info)
        errors, _ = ps.validate(plan)
        self.assertIn("ME: forecast 'soon' is not a YYYY-MM-DD date", errors)

    def test_real_plan_flow_report_runs(self):
        plan = json.loads(ps.PLAN.read_text(encoding="utf-8"))
        red, warnings, info = ps.flow_report(plan, TODAY)
        self.assertTrue(info or red)   # the WIP line is always there, as INFO or RED


class WeeklyReportTest(unittest.TestCase):
    def plan(self):
        plan = make_plan([
            plan_issue("AA-601", status="In Review", needs="Chủ DN: pick the pilot date"),
            plan_issue("AA-602", status="Backlog", needs="Quyết định: tech lead (rule after AA-601)"),
            plan_issue("AA-603", status="In Review", needs="Sau AA-601"),
            plan_issue("AA-604", status="Backlog", needs="Trigger: first real agency"),
            plan_issue("AA-605", status="Backlog", needs="waiting:date until 2026-12-20 report"),
            plan_issue("AA-606", status="In Progress", needs="waiting:human since 2026-11-26 Tech lead: one click"),
            plan_issue("AA-607", status="Backlog", needs=""),
        ])
        plan["milestones"] = [{"id": "M-PILOT", "name": "pilot", "status": "now", "window": "w",
                               "baseline": "2026-12-05", "forecast": "2026-12-19",
                               "criteria": [{"text": "a", "done": True}, {"text": "b", "done": False},
                                            {"text": "c", "done": False}]}]
        return plan

    def test_three_fixed_lines(self):
        gate = {"lines": 20, "met": 3, "golive_date": None, "pilot_data_date": "2026-12-15"}
        out = ps.weekly_report(self.plan(), TODAY, gate)
        self.assertIn("- Cổng go-live: **3/20** dòng đạt; ngày go-live: chưa đặt; ngày dữ liệu pilot: 15/12/2026", out)
        self.assertIn("- M-PILOT (mở khoá pilot): **1/3** tiêu chí đạt", out)
        self.assertIn("- Ngày dự kiến xong: **19/12/2026**, trễ 14 ngày so với kế hoạch đầu 05/12/2026", out)

    def test_expected_date_not_set_and_gate_unreadable(self):
        plan = self.plan()
        del plan["milestones"][0]["forecast"]
        out = ps.weekly_report(plan, TODAY, "OSError: no checklist")
        self.assertIn("- Cổng go-live: chưa đọc được checklist (OSError: no checklist)", out)
        self.assertIn("- Ngày dự kiến xong: chưa đặt (kế hoạch đầu 05/12/2026)", out)

    def test_sellable_line_quotes_the_snapshot(self):
        gate = {"lines": 20, "met": 0}
        with tempfile.TemporaryDirectory() as d:
            snap = Path(d) / "state-snapshot.md"
            snap.write_text('```\nSELLABLE {"live_tours": 40, "sellable_today": 3, "countries": [["Avaland", 25, 3], '
                            '["Borduria", 15, 0]], "degraded": []}\n```\n', encoding="utf-8")
            out = ps.weekly_report(self.plan(), TODAY, gate, snapshot=snap)
            self.assertIn("**3/40** tour đang live (hệ thống thử, giá mô phỏng); Avaland 3/25", out)
            snap.write_text("no such section", encoding="utf-8")
            self.assertIn("snapshot không có số", ps.weekly_report(self.plan(), TODAY, gate, snapshot=snap))
            self.assertIn("chưa đọc được snapshot", ps.weekly_report(self.plan(), TODAY, gate, snapshot=Path(d) / "x"))
        self.assertNotIn("bán được hôm nay", ps.weekly_report(self.plan(), TODAY, gate))

    def test_human_review_section_without_ids(self):
        # The Jira copy keeps business owner rows only; tech lead rows collapse into one count line.
        out = ps.weekly_report(self.plan(), TODAY, {"lines": 20, "met": 0})
        self.assertIn("**Việc chờ người** (3;", out)
        rows = [line for line in out.splitlines() if line.startswith("| ") and "Ai" not in line]
        self.assertEqual([r.split(" | ")[0] for r in rows], ["| Business owner"])
        self.assertIn("Ngoài ra 2 việc chờ tech lead", out)
        self.assertNotIn("one click", out)
        self.assertNotIn("AA-6", out)

    def test_with_ids_keeps_them(self):
        out = ps.weekly_report(self.plan(), TODAY, {"lines": 20, "met": 0}, with_ids=True)
        self.assertIn("| Business owner | AA-601 |", out)
        self.assertIn("rule after AA-601", out)
        rows = [line for line in out.splitlines() if line.startswith("| ") and "Ai" not in line]
        self.assertEqual([r.split(" | ")[0] for r in rows], ["| Business owner", "| Tech lead", "| Tech lead"])
        self.assertIn("(chờ 10 ngày)", rows[1])          # the waiting:human row, In Progress, before the Backlog one
        self.assertNotIn("Ngoài ra", out)

    def test_jira_copy_scrubs_paths_codes_and_costs(self):
        plan = make_plan([
            plan_issue("AA-611", status="In Review",
                       needs="Chủ DN: pick a vendor (D4 visual direction; see Partner docs/implementation-notes/AA-948.md)"),
            plan_issue("AA-612", status="Backlog",
                       needs="Chủ DN: approve t4g.medium ~+30 USD/month (sec-Q1: no real data first), not S295 Q6"),
            plan_issue("AA-613", status="Backlog", needs="Quyết định: tech lead (attach the sample guardrail)"),
        ])
        plan["issues"][1]["title"] = "[CRM W8] CRM-38 Go-real for Lumen Bay"
        out = ps.weekly_report(plan, TODAY, {"lines": 20, "met": 0})
        for leak in ("AA-948", "docs/", ".md", "D4", "USD", "sec-Q1", "S295", "Q6", "W8", "CRM-38", "guardrail"):
            self.assertNotIn(leak, out)
        self.assertIn("Chủ DN: pick a vendor (visual direction; see Partner tài liệu nội bộ)", out)
        self.assertIn("Chủ DN: approve t4g.medium có chi phí (no real data first), not", out)
        self.assertIn("| [CRM] Go-real for Lumen Bay |", out)
        self.assertIn("Ngoài ra 1 việc chờ tech lead", out)

    def test_jira_safe_keeps_jira_keys(self):
        self.assertEqual(ps.jira_safe("see PR-20 and KAN-20"), "see PR-20 and KAN-20")

    def test_cli_weekly_report_and_red_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan.json"
            plan = self.plan()
            plan["issues"] += [plan_issue(f"AA-{700 + k}", status="In Review") for k in range(8)]
            path.write_text(ps.dumps(plan), encoding="utf-8")
            out = io.StringIO()
            with mock.patch.object(ps, "golive_summary", return_value={"lines": 20, "met": 2}), \
                    contextlib.redirect_stdout(out):
                self.assertEqual(ps.main(["--plan", str(path), "--weekly-report", "--today", "2026-12-06"]), 0)
                self.assertEqual(ps.main(["--plan", str(path), "--validate", "--today", "2026-12-06"]), 0)
                self.assertEqual(ps.main(["--plan", str(path), "--validate", "--today", "2026-12-06",
                                          "--fail-on-red"]), 1)
            text = out.getvalue()
            self.assertIn("**2/20**", text)
            self.assertIn("RED   WIP 11 of cap 8", text)
            self.assertIn("0 errors, 1 red", text)

    def test_golive_summary_reads_the_real_checklist(self):
        summary = ps.golive_summary(TODAY)
        self.assertIsInstance(summary, dict, summary)
        self.assertGreater(summary["lines"], 0)


class LogDraftTest(unittest.TestCase):
    def test_closed_canceled_created_since(self):
        changed = [
            dict(node("AA-20", state=("Done", "completed")), completedAt="2026-01-03T05:00:00Z"),
            dict(node("AA-21", state=("Done", "completed")), completedAt="2025-12-30T05:00:00Z"),
            dict(node("AA-22", state=("Canceled", "canceled")), canceledAt="2026-01-02T00:00:00Z"),
            dict(node("AA-23", created="2026-01-04T00:00:00Z")),
            dict(node("AA-9", state=("Done", "completed"), created="2026-01-02T00:00:00Z"),
                 completedAt="2026-01-02T09:00:00Z"),
        ]
        d = ps.log_draft(changed, "2026-01-02", "S301", "05/01/2026")
        self.assertEqual(d["closed"], ["AA-9", "AA-20"])
        self.assertEqual(d["canceled"], ["AA-22"])
        self.assertEqual(d["created"], ["AA-9", "AA-20", "AA-21", "AA-22", "AA-23"])
        self.assertEqual((d["session"], d["date"], d["reopened"], d["notes"]), ("S301", "05/01/2026", [], []))


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "plan.json"
        self.path.write_text(ps.dumps(make_plan([plan_issue("AA-10", session="S263", milestone="M1"),
                                                 plan_issue("AA-11", session="S263", milestone="M1")])),
                             encoding="utf-8")
        self.linear = [ps.normalize(node("AA-10", state=("In Progress", "started")))]
        self.changed = [dict(node("AA-11", state=("Done", "completed")), completedAt="2026-01-02T00:00:00Z")]

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *argv, linear=None):
        out = io.StringIO()
        with mock.patch.object(ps, "fetch_open", return_value=self.linear if linear is None else linear), \
                mock.patch.object(ps, "fetch_changed_since", return_value=self.changed), \
                mock.patch("linear_api.api_key", return_value="test-key"), \
                contextlib.redirect_stdout(out):
            code = ps.main(["--plan", str(self.path), *argv])
        return code, out.getvalue()

    def test_dry_run_writes_nothing(self):
        before = self.path.read_text(encoding="utf-8")
        code, out = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("REMOVED  AA-11: Done in Linear", out)
        self.assertIn("dry run", out)
        self.assertEqual(self.path.read_text(encoding="utf-8"), before)

    def test_check_exit_codes(self):
        self.assertEqual(self.run_main("--check")[0], 1)
        self.changed = []
        self.assertEqual(self.run_main("--check", linear=[ps.normalize(node("AA-10")),
                                                          ps.normalize(node("AA-11"))])[0], 0)

    def test_write_with_session_and_log_draft(self):
        code, out = self.run_main("--write", "--session", "S301", "--log-draft")
        self.assertEqual(code, 0, out)
        got = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual([i["id"] for i in got["issues"]], ["AA-10"])
        self.assertEqual(got["issues"][0]["status"], "In Progress")
        self.assertEqual((got["session"], got["next_session"]), ("S301", "S302"))
        self.assertIn("synced_at", got)
        self.assertIn('"closed": [\n  "AA-11"', out)

    def test_public_safety_refuses_to_write(self):
        before = self.path.read_text(encoding="utf-8")
        code, out = self.run_main("--write", linear=[ps.normalize(node("AA-10", title=f"leak {FAKE_ACCOUNT}"))])
        self.assertEqual(code, 2)
        self.assertIn("refusing", out)
        self.assertEqual(self.path.read_text(encoding="utf-8"), before)

    def test_public_safety_prints_nothing_from_linear(self):
        # The workflow puts stdout in a public Actions log and the bot PR body: a leaked value must not be printed,
        # neither in a CHANGED title line nor in a WARN line with a Linear project name.
        leak_title = ps.normalize(node("AA-10", title=f"Invented title {FAKE_ACCOUNT}"))
        leak_project = ps.normalize(node("AA-12", project=f"Team {FAKE_ARN}"))
        for linear in ([leak_title], [ps.normalize(node("AA-10")), leak_project]):
            for argv in (("--check",), ("--write", "--log-draft"), ()):
                code, out = self.run_main(*argv, linear=linear)
                self.assertEqual(code, 2, out)
                self.assertNotIn(FAKE_ACCOUNT, out)
                self.assertNotIn(FAKE_ARN, out)
                self.assertNotIn("CHANGED", out)
                self.assertNotIn("WARN", out)
                self.assertIn("refusing", out)

    def test_validate_and_check_scope_offline(self):
        with mock.patch("linear_api.api_key", side_effect=AssertionError("offline modes must not read the key")):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(ps.main(["--plan", str(self.path), "--validate"]), 0)
                base = Path(self.tmp.name) / "base.json"
                edited = json.loads(self.path.read_text(encoding="utf-8"))
                base.write_text(ps.dumps(edited), encoding="utf-8")
                edited["issues"][0]["needs"] = "hand edit"
                self.path.write_text(ps.dumps(edited), encoding="utf-8")
                self.assertEqual(ps.main(["--plan", str(self.path), "--check-scope", str(base)]), 1)
            self.assertIn("hand-owned 'needs' changed", out.getvalue())


if __name__ == "__main__":
    unittest.main()
