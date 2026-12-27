"""Unit tests for snapshot.py, job_tables.py (AA-1418), alert_jobs.py (AA-1454), sellable_today.py, review_state.py
and pilot_list.py (AA-1465): every section on scripted command output, the DRIFT cases the
issue names (an open PR, a lane branch on no remote, a revision drift), and the refusal of the live steps inside a
subagent.

Run: python3 -m unittest discover -s tools/session -p 'test_*.py'   (stdlib + git, offline: no AWS, no gh, no HTTP)
Account-like numbers and ARNs are built at run time, never written literally.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import job_tables  # noqa: E402
import pilot_list  # noqa: E402
import review_state  # noqa: E402
import sellable_today  # noqa: E402
import snapshot as sn  # noqa: E402

# S272: a git hook (pre-push) exports GIT_DIR and friends; the temporary repos of LanesTest would then act on the real
# repo. Drop git's repo-local variables for this whole test process (`git rev-parse --local-env-vars`;
# tools/github/test_git_env_isolation.py).
for _git_var in ("GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG", "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_COUNT",
                 "GIT_OBJECT_DIRECTORY", "GIT_DIR", "GIT_WORK_TREE", "GIT_IMPLICIT_WORK_TREE", "GIT_GRAFT_FILE",
                 "GIT_INDEX_FILE", "GIT_NO_REPLACE_OBJECTS", "GIT_REPLACE_REF_BASE", "GIT_PREFIX", "GIT_SHALLOW_FILE",
                 "GIT_COMMON_DIR"):
    os.environ.pop(_git_var, None)

NOW = datetime(2026, 12, 15, 1, 0, tzinfo=timezone.utc)
SHA_A = "a" * 40
SHA_B = "b" * 40
ACC = "1234" + "0000" + sn.ACC2_SUFFIX  # an invented 12-digit account ending like acc2


class FakeRunner(sn.Runner):
    """Answers commands from a list of (predicate, Result); records every argv and env."""

    def __init__(self, rules=None):
        self.rules = list(rules or [])
        self.calls: list[tuple[list[str], dict | None]] = []

    def add(self, pred, rc=0, out="", err=""):
        self.rules.append((pred, sn.Result(rc, out, err)))
        return self

    def add_seq(self, pred, outs):
        """Answers successive matching calls with successive outputs; the last one repeats."""
        self.rules.append((pred, [sn.Result(0, o, "") for o in outs]))
        return self

    def run(self, argv, timeout=None, input_text=None, env=None, cwd=None):  # noqa: D401
        self.calls.append((list(argv), env))
        for pred, res in self.rules:
            if pred(argv):
                if isinstance(res, list):
                    return res.pop(0) if len(res) > 1 else res[0]
                return res
        return sn.Result(1, "", "no rule for " + " ".join(argv[:4]))

    def now(self) -> float:
        return NOW.timestamp()

    def ran(self, word: str) -> bool:
        return any(word in " ".join(a) for a, _ in self.calls)


def has(*words):
    return lambda argv: all(w in argv for w in words)


def ecs_rules(r: FakeRunner, revs=None, latest=None, images=None, desired=None, rollout="COMPLETED") -> FakeRunner:
    revs = revs or {}
    latest = latest or {}
    images = images or {}
    desired = desired or {}
    services = []
    for name in sn.SERVICES:
        rev = revs.get(name, 10)
        services.append({"serviceName": name, "taskDefinition": f"x/{name}:{rev}", "runningCount": desired.get(name, 1),
                         "desiredCount": desired.get(name, 1),
                         "deployments": [{"status": "PRIMARY", "rolloutState": rollout}]})
    r.add(has("describe-services"), out=json.dumps({"services": services}))
    for name in sn.SERVICES:
        rev = revs.get(name, 10)
        r.add(lambda a, n=name: "list-task-definitions" in a and n in a,
              out=json.dumps({"taskDefinitionArns": [f"x/{name}:{latest.get(name, rev)}"]}))
        tag = images.get(name, f"dev-{SHA_A}" if name.startswith("aa-cis") else SHA_A)
        r.add(lambda a, n=name: "describe-task-definition" in a and any(x.startswith(n + ":") for x in a),
              out=json.dumps({"taskDefinition": {"containerDefinitions": [{"image": f"repo/{name}:{tag}"}]}}))
    return r


def health_fetch(sha=SHA_A, schema=None, down=()):
    schema = schema or {"cis": "540", "booking": "bk-097", "crm": "crm-106"}

    def fetch(url):
        for name, u, _svc, owner in sn.HEALTH:
            if u == url:
                if name in down:
                    return 503, "{}"
                doc = {"status": "ok", "git_sha": sha}
                if owner:
                    doc["schema_version"] = schema[owner]
                return 200, json.dumps(doc)
        return 404, ""
    return fetch


def ctx_for(runner, fetch=None, live=False, subagent=None, workspace=None) -> sn.Context:
    return sn.Context(runner=runner, fetch=fetch or health_fetch(), profile="p-test",
                      workspace=workspace or Path("/nonexistent-ws"), live=live, subagent=subagent, fetch_git=False,
                      now=NOW)


def levels(checks):
    return [c.level for c in checks]


class SubagentGuardTest(unittest.TestCase):
    """Live steps (ECS exec) are refused inside a subagent: AA-1418 Done-when 'refused (shown by a test)'."""

    def test_reason_from_env_marker(self):
        self.assertIn("AA_SUBAGENT", sn.subagent_reason({"AA_SUBAGENT": "1"}, here="/w/tools/session", cwd="/w"))

    def test_reason_from_lane_worktree_paths(self):
        lane = "/ws/.tmp-session/wt/s1-l1-x-root/tools/session"
        self.assertIn("lane worktree", sn.subagent_reason({}, here=lane, cwd="/ws"))
        self.assertIn("working directory", sn.subagent_reason({}, here="/ws/tools/session",
                                                             cwd="/ws/.tmp-session/wt/s1-l1-x-cis"))

    def test_orchestrator_main_checkout_is_not_a_subagent(self):
        self.assertIsNone(sn.subagent_reason({"AA_SUBAGENT": "0"}, here="/ws/tools/session", cwd="/ws"))

    def test_live_sections_refused_in_subagent_and_no_ecs_exec_runs(self):
        r = FakeRunner()
        ctx = ctx_for(r, live=True, subagent="AA_SUBAGENT is set")
        for name in ("jobs", "gateway"):
            checks = sn.RUNNERS[name](ctx)
            self.assertEqual(levels(checks), ["SKIP"])
            self.assertIn("not run (subagent)", checks[0].text)
        self.assertFalse(r.ran("ecsx.sh"))
        with self.assertRaises(RuntimeError):
            sn.ecsx(ctx, "tools/session/job_tables.py", "aa-cis-dev-api")

    def test_live_sections_need_the_flag(self):
        r = FakeRunner()
        checks = sn.sec_jobs(ctx_for(r, live=False))
        self.assertIn("not run (live step", checks[0].text)
        self.assertFalse(r.ran("ecsx.sh"))

    def test_cli_live_with_marker_is_refused(self):
        r = FakeRunner()
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"AA_SUBAGENT": "1"}), contextlib.redirect_stdout(out):
            code = sn.main(["--section", "jobs,gateway", "--live", "--no-fetch"], runner=r,
                           workspace=Path("/nonexistent-ws"))
        self.assertEqual(code, 0)
        self.assertEqual(out.getvalue().count("not run (subagent)"), 2)
        self.assertFalse(r.ran("ecsx.sh"))

    def test_abbreviated_live_flag_is_not_accepted(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            sn.main(["--liv"], runner=FakeRunner())

    def test_guardrail_pattern_refuses_live_for_subagents(self):
        hook = HERE.parents[1] / ".claude" / "hooks" / "subagent-guardrails.sh"

        def verdict(cmd):
            payload = json.dumps({"agent_id": "a1", "tool_input": {"command": cmd}})
            return subprocess.run(["bash", str(hook)], input=payload, capture_output=True, text=True).returncode
        self.assertEqual(verdict("python3 tools/session/snapshot.py --section jobs --live"), 2)
        self.assertEqual(verdict("python3 tools/session/snapshot.py --out x.md"), 0)


class StsEcsHealthTest(unittest.TestCase):
    def test_sts_acc2_ok_and_other_account_drift(self):
        r = FakeRunner().add(has("get-caller-identity"), out=json.dumps({"Account": ACC}))
        r.add(has("export-credentials"), out=json.dumps({"Expiration": "2026-12-15T05:00:00Z"}))
        checks = sn.sec_sts(ctx_for(r))
        self.assertEqual(levels(checks), ["OK"])
        self.assertNotIn(ACC, checks[0].text + " ".join(checks[0].evidence))
        r2 = FakeRunner().add(has("get-caller-identity"), out=json.dumps({"Account": "999999999999"}))
        r2.add(has("export-credentials"), out=json.dumps({"Expiration": "2026-12-15T05:00:00Z"}))
        self.assertEqual(levels(sn.sec_sts(ctx_for(r2))), ["DRIFT"])

    def test_sts_not_signed_in_is_unknown(self):
        r = FakeRunner().add(has("get-caller-identity"), rc=255, err="Token has expired")
        self.assertEqual(levels(sn.sec_sts(ctx_for(r))), ["UNKNOWN"])

    def test_ecs_all_ok(self):
        checks = sn.sec_ecs(ctx_for(ecs_rules(FakeRunner())))
        self.assertEqual(levels(checks), ["OK"])
        self.assertEqual(sum(e.startswith("aa-") for e in checks[0].evidence), 8)

    def test_ecs_template_revision_drift(self):
        r = ecs_rules(FakeRunner(), revs={"aa-booking-dev-api": 12}, latest={"aa-booking-dev-api": 13})
        checks = sn.sec_ecs(ctx_for(r))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("latest revision 13 is not the running 12", checks[0].text)

    def test_ecs_api_worker_sha_differ(self):
        r = ecs_rules(FakeRunner(), images={"aa-cis-dev-worker": f"dev-{SHA_B}"})
        self.assertTrue(any("worker" in c.text and c.level == "DRIFT" for c in sn.sec_ecs(ctx_for(r))))

    def test_ecs_stopped_service_is_drift(self):
        r = ecs_rules(FakeRunner(), desired={"aa-crm-dev-web": 0})
        self.assertIn("never start it", sn.sec_ecs(ctx_for(r))[0].text)

    def test_ecs_unreadable(self):
        self.assertEqual(levels(sn.sec_ecs(ctx_for(FakeRunner()))), ["UNKNOWN"])

    def test_health_ok_and_sha_mismatch(self):
        self.assertEqual(levels(sn.sec_health(ctx_for(ecs_rules(FakeRunner())))), ["OK"])
        checks = sn.sec_health(ctx_for(ecs_rules(FakeRunner()), fetch=health_fetch(sha=SHA_B)))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("git_sha", checks[0].text)

    def test_health_down(self):
        checks = sn.sec_health(ctx_for(ecs_rules(FakeRunner()), fetch=health_fetch(down=("tp-web",))))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("tp-web: HTTP 503", checks[0].text)

    def test_health_without_ecs_is_one_unknown(self):
        checks = sn.sec_health(ctx_for(FakeRunner()))
        self.assertEqual([c.level for c in checks if c.text], ["UNKNOWN"])

    def test_same_sha(self):
        self.assertTrue(sn.same_sha(SHA_A, SHA_A[:7]))
        self.assertFalse(sn.same_sha(SHA_A, SHA_B))
        self.assertFalse(sn.same_sha("", ""))
        self.assertEqual(sn.tag_sha(f"dev-{SHA_A}"), SHA_A)


def migration_rules(r: FakeRunner, tops: dict[str, int], tp_applied: int = 37) -> FakeRunner:
    ref = ("# ref\n**Latest migration per owner:** CIS **540** · TripPlanner **tp-%03d** · Booking **bk-097** · "
           "CRM **crm-106**\n" % tp_applied)
    r.add(lambda a: "show" in a and any(x.endswith(sn.REF_PATH) for x in a), out=ref)
    for owner, (repo, folder, _p) in sn.OWNERS.items():
        top = tops[owner]
        files = "\n".join(f"{folder}/{n:03d}_x.sql" for n in (top - 1, top)) + f"\n{folder}/README.md"
        r.add(lambda a, f=folder, rp=repo: "ls-tree" in a and f"{f}/" in a and a[2].endswith(sn.REPOS[rp] or "ws"),
              out=files)
    return r


class MigrationsTest(unittest.TestCase):
    TOPS = {"cis": 540, "tripplanner": 37, "booking": 97, "crm": 106}

    def ctx(self, r):
        return ctx_for(r, workspace=Path("/ws"))

    def test_applied_equals_main(self):
        checks = sn.sec_migrations(self.ctx(migration_rules(FakeRunner(), self.TOPS)))
        self.assertEqual(levels(checks), ["OK"])
        self.assertIn("bk-097", checks[0].text)
        self.assertIn("tp-037", checks[0].text)

    def test_main_ahead_is_drift(self):
        checks = sn.sec_migrations(self.ctx(migration_rules(FakeRunner(), {**self.TOPS, "crm": 107})))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("crm-107", checks[0].text)


def job_out(table, q=0, run=0, waves=None):
    rows = ([{"kind": "k_one", "status": "queued", "n": q}] if q else []) + \
           ([{"kind": "k_two", "status": "running", "n": run}] if run else [])
    text = job_tables.jobs_line(table, rows)
    return text + (f"\nWAVES open={waves}" if waves is not None else "")


class LiveSectionsTest(unittest.TestCase):
    """With the orchestrator (live, no subagent) the sections parse the container scripts' output."""

    def test_jobs_idle_and_busy(self):
        r = FakeRunner()
        for table, service in sn.JOB_TABLES:
            r.add(lambda a, t=table: "ecsx.sh" in a[0] and f"JOB_TABLE={t}" in a,
                  out=job_out(table, waves=0 if table == "shared.job" else None))
        checks = sn.sec_jobs(ctx_for(r, live=True))
        self.assertEqual(levels(checks), ["OK"])
        envs = [env["ECSX_SERVICE"] for argv, env in r.calls if env]
        self.assertEqual(sorted(envs), sorted(s for _t, s in sn.JOB_TABLES))
        r2 = FakeRunner()
        for table, _s in sn.JOB_TABLES:
            r2.add(lambda a, t=table: f"JOB_TABLE={t}" in a, out=job_out(table, q=2 if table == "crm.job" else 0))
        checks = sn.sec_jobs(ctx_for(r2, live=True))
        self.assertEqual(levels(checks), ["WARN"])
        self.assertIn("crm.job: queued 2", checks[0].text)

    def test_jobs_unreadable(self):
        checks = sn.sec_jobs(ctx_for(FakeRunner(), live=True))
        self.assertEqual(set(levels(checks)), {"UNKNOWN"})

    GATEWAY = "\n".join([
        "== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)",
        "  acc1-bedrock       ON  ok             probe 15/12 00:10Z  cap   100 USD  MTD 1.2000 USD  "
        "24h 120 ok / 0 err / 0 expected / 0 circuit-open",
        "  vendor-direct      ON  ok             probe 15/12 00:10Z  cap    50 USD  MTD 0.1000 USD  "
        "24h 5 ok / 2 err / 0 expected / 0 circuit-open",
        "  spare-account      off denied         probe -             cap     - USD  MTD 0.0000 USD  "
        "24h 0 ok / 0 err / 0 expected / 0 circuit-open",
        "== model deployments by connection (enabled only): ok / denied / other",
        "  acc1-bedrock       7 ok / 1 denied / 0 other  denied: model-x",
        "== route control: version 11 (apply, preset p) 14/12 09:00Z",
    ])

    def test_gateway_summary(self):
        level, line = sn.gateway_summary(self.GATEWAY)
        self.assertEqual(level, "WARN")
        self.assertIn("2 connection(s) ON", line)
        self.assertIn("acc1-bedrock 120, vendor-direct 5", line)
        self.assertIn("24h errors 2", line)
        self.assertIn("version 11", line)
        self.assertEqual(sn.gateway_summary("nothing")[0], "UNKNOWN")
        bad = self.GATEWAY.replace("vendor-direct      ON  ok    ", "vendor-direct      ON  denied")
        self.assertEqual(sn.gateway_summary(bad)[0], "DRIFT")

    def test_gateway_section_runs_the_status_tool(self):
        r = FakeRunner().add(lambda a: "tools/llm/gateway_status.py" in a, out=self.GATEWAY)
        checks = sn.sec_gateway(ctx_for(r, live=True))
        self.assertEqual(levels(checks), ["WARN"])

    def test_short_reads_pass_the_rollout_and_rerun_refusals(self):
        r = FakeRunner()
        sn.ecsx(ctx_for(r, live=True), "x.py", "aa-cis-dev-api")
        env = r.calls[-1][1]
        self.assertEqual((env["ECSX_ALLOW_ROLLOUT"], env["ECSX_ALLOW_RERUN"]), ("1", "1"))

    def test_a_timed_out_read_is_repeated_once(self):
        r = FakeRunner().add(lambda a: True, rc=124, err="timed out after 180s")
        res = sn.ecsx(ctx_for(r, live=True), "x.py", "aa-cis-dev-api")
        self.assertEqual((res.rc, len(r.calls)), (124, 2))


class JobTablesTest(unittest.TestCase):
    def test_only_job_tables_accepted(self):
        self.assertEqual(job_tables.table_from_env({"JOB_TABLE": "booking.job"}), "booking.job")
        for bad in ("", "crm.traveler", "shared.job; drop"):
            with self.assertRaises(SystemExit):
                job_tables.table_from_env({"JOB_TABLE": bad})

    def test_line_shape_matches_the_parser(self):
        line = job_tables.jobs_line("shared.job", [{"kind": "k_a", "status": "queued", "n": 3},
                                                   {"kind": "k_b", "status": "running", "n": 1}])
        m = sn.JOBS_LINE.match(line)
        self.assertEqual((m.group("q"), m.group("r")), ("3", "1"))
        self.assertEqual(job_tables.jobs_line("crm.job", []), "JOBS crm.job queued=0 running=0")


def tour(key: str, country: str, missing=(), photos=0, dmc=True) -> dict:
    """An item of Booking's sellable_today.v1 report (invented tour)."""
    return {"tour_key": key, "title": f"Invented | {key}", "country": country, "duration_days": 5, "photos": photos,
            "price": None if "price" in missing else {"amount": "610.00", "currency": "USD", "season": None},
            "price_kind": None if "price" in missing else "rates", "sellable_today": not missing,
            "operating_dmc": {"code": "SUP-1", "name": "Invented DMC", "status": "active"} if dmc else None,
            "missing": list(missing)}


def sellable_report(items: list[dict]) -> dict:
    """The report Booking answers for these items (its shape: AA-Booking tests/unit/test_aa1465_sellable_today.py)."""
    live = [i for i in items if "live_tour" not in i["missing"]]
    names = sorted({i["country"] for i in live})
    return {"contract": "sellable_today.v1", "today": "2026-12-15", "plans": len(items), "live_tours": len(live),
            "sellable_today": sum(i["sellable_today"] for i in items), "missing": {"price": 1},
            "operating_dmc_not_set": 0, "degraded": [], "items": items,
            "countries": [{"country": c, "live_tours": sum(i["country"] == c for i in live),
                           "sellable_today": sum(i["country"] == c and i["sellable_today"] for i in live),
                           "missing": {}} for c in names]}


class SellableTest(unittest.TestCase):
    """AA-1465: the printed number is the one Booking (and so its price workbench) gives; root adds no rule."""

    ITEMS = [tour("t-1", "Avaland"), tour("t-2", "Avaland", ["price", "sell_switch"], photos=3),
             tour("t-3", "Borduria", ["price"], photos=1, dmc=False), tour("t-4", "Borduria", ["price"], photos=9),
             tour("t-5", "Caldonia", ["components", "price"]), tour("t-6", "Avaland", ["live_tour"])]

    def runner(self, items=None, report=None, review="REVIEW t-1 approved\nREVIEW t-4 pending\nREVIEW_DONE\n"):
        items = self.ITEMS if items is None else items
        lines = [sellable_today.summary_line(report or sellable_report(items))]
        lines += ["CANDIDATE " + json.dumps(i) for i in sellable_today.candidates(items, sn.PILOT_LIST_SIZE)]
        r = FakeRunner().add(lambda a: "tools/session/sellable_today.py" in a, out="noise\n" + "\n".join(lines) + "\n")
        return r.add(lambda a: "tools/session/review_state.py" in a, out=review, rc=0 if review else 1)

    def test_the_line_prints_bookings_number(self):
        r = self.runner()
        checks = sn.sec_sellable(ctx_for(r, live=True))
        self.assertEqual(levels(checks), ["OK"])
        self.assertEqual(checks[0].text,
                         "sellable_today 1 of 5 live tours: Avaland 1/2, 0 in 2 other countries")
        self.assertEqual(r.calls[-1][1]["ECSX_SERVICE"], "aa-booking-dev-api")
        self.assertIn("  Borduria: 0 of 2", checks[0].evidence)
        doc = json.loads(checks[0].evidence[0].removeprefix("SELLABLE "))
        self.assertEqual(doc["sellable_today"], sellable_report(self.ITEMS)["sellable_today"])

    def test_nothing_sellable(self):
        checks = sn.sec_sellable(ctx_for(self.runner(self.ITEMS[1:4]), live=True))
        self.assertEqual(checks[0].text, "sellable_today 0 of 3 live tours: 0 in 2 countries")

    def test_no_number_is_unknown_never_zero(self):
        self.assertEqual(levels(sn.sec_sellable(ctx_for(FakeRunner(), live=True))), ["UNKNOWN"])
        cut = FakeRunner().add(lambda a: True, out='SELLABLE {"live_tours": 5, "sella')
        self.assertIn("broken output", sn.sec_sellable(ctx_for(cut, live=True))[0].text)
        blind = sellable_report([]) | {"live_tours": None, "sellable_today": None, "degraded": ["catalog"]}
        checks = sn.sec_sellable(ctx_for(self.runner([], blind), live=True))
        self.assertEqual((levels(checks), "catalog" in checks[0].text), (["UNKNOWN"], True))

    def test_live_step_only(self):
        r = self.runner()
        self.assertEqual(levels(sn.sec_sellable(ctx_for(r))), ["SKIP"])
        self.assertEqual(levels(sn.sec_sellable(ctx_for(r, live=True, subagent="AA_SUBAGENT"))), ["SKIP"])
        self.assertEqual(r.calls, [])

    def test_candidates_sellable_first_then_one_per_country(self):
        keys = [i["tour_key"] for i in sellable_today.candidates(self.ITEMS, 10)]
        self.assertEqual(keys, ["t-1", "t-2", "t-4", "t-5", "t-3"])  # t-6 is not live
        self.assertEqual(len(sellable_today.candidates(self.ITEMS, 2)), 2)
        self.assertEqual(sellable_today.wanted({"CANDIDATES": "45"}), 45)
        self.assertEqual(sellable_today.wanted({}), 0)
        self.assertGreaterEqual(sn.PILOT_LIST_SIZE, 40)
        for bad in ("201", "-1", "x"):
            with self.assertRaises(SystemExit):
                sellable_today.wanted({"CANDIDATES": bad})
        with self.assertRaises(SystemExit):
            sellable_today.summary_line(sellable_report([]) | {"contract": "sellable_today.v2"})

    def write_list(self, r: FakeRunner) -> tuple[list, str]:
        with tempfile.TemporaryDirectory() as d:
            ctx = ctx_for(r, live=True)
            ctx.pilot_list = Path(d) / "S319" / "pilot-list.md"
            return sn.sec_sellable(ctx), ctx.pilot_list.read_text(encoding="utf-8")

    def test_pilot_list_rows_and_labels(self):
        r = self.runner()
        checks, text = self.write_list(r)
        self.assertEqual(levels(checks), ["OK", "OK"])
        self.assertIn("CANDIDATES=45", r.calls[0][0])
        self.assertIn("TOUR_KEYS=t-1,t-2,t-4,t-5,t-3", r.calls[1][0])
        self.assertEqual(r.calls[1][1]["ECSX_SERVICE"], "aa-cis-dev-api")
        rows = [x for x in text.splitlines() if x.startswith("| ")][1:]
        self.assertEqual(len(rows), 5)
        self.assertEqual({x.count("|") for x in rows}, {len(pilot_list.HEAD) + 1})
        self.assertIn("610.00 USD (mô phỏng) | Invented DMC [active] (mô phỏng) | đã duyệt | có | không |", rows[0])
        self.assertIn("| 9 | chưa có | Invented DMC [active] (mô phỏng) | đang chờ duyệt | chưa |", rows[2])
        self.assertIn("| chưa đặt | không có trong hàng đợi |", rows[4])
        self.assertIn("số liệu mô phỏng", text)

    def test_pilot_list_says_when_the_review_queue_was_not_read(self):
        checks, text = self.write_list(self.runner(review="REVIEW t-1 approved\n"))  # cut before REVIEW_DONE
        self.assertEqual(levels(checks), ["OK", "UNKNOWN"])
        self.assertIn("chưa đọc được", text)
        self.assertNotIn("đã duyệt", text)

    def test_pilot_list_path_stays_out_of_the_repo(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"AA_SUBAGENT": "1"}):
            ws = Path(d)
            args = ["--section", "sellable", "--no-fetch", "--live", "--pilot-list"]
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                sn.main([*args, str(ws / "docs" / "x.md")], runner=FakeRunner(), workspace=ws)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(sn.main([*args, str(ws / ".tmp-session" / "x.md")], runner=FakeRunner(), workspace=ws),
                                 0)  # refused inside a subagent: SKIP, nothing written
            self.assertFalse((ws / ".tmp-session").exists())

    def test_review_state_pending_wins_and_closed_rows_are_left_out(self):
        # CIS enters a failed rewrite of a live tour as 'dismissed' while an older policy review stays pending.
        sql = " ".join(review_state.STATE_SQL.split())
        self.assertIn("rq.review_status NOT IN ('superseded', 'dismissed')", sql)
        self.assertTrue(sql.endswith(
            "ORDER BY rt.source_key, (rq.review_status = 'pending') DESC, rq.created_at DESC"), sql)

    def test_every_review_status_the_query_returns_has_a_label(self):
        # review_status_enum of CIS (migrations 003, 073, 158) without the values the query leaves out
        enum = {"pending", "approved", "rejected", "skipped", "superseded", "dismissed"}
        left_out = {s for s in enum if f"'{s}'" in review_state.STATE_SQL.split("NOT IN (")[1].split(")")[0]}
        self.assertEqual(enum - left_out, set(pilot_list.REVIEW))

    def test_review_state_keys(self):
        self.assertEqual(review_state.keys_from_env({"TOUR_KEYS": "a-1,b:2"}), ["a-1", "b:2"])
        for bad in ("", "a b", "a;drop"):
            with self.assertRaises(SystemExit):
                review_state.keys_from_env({"TOUR_KEYS": bad})


def repo_rules(r: FakeRunner, prs=None, ci="success", behind="") -> FakeRunner:
    prs = prs or {}
    for repo in sn.REPOS:
        slug = f"{sn.ORG}/{repo}"
        r.add(lambda a, s=slug: a[:2] == ["gh", "api"] and any(x.startswith(f"repos/{s}/commits/") for x in a),
              out=json.dumps({"sha": "abc1234", "date": "2026-12-14T10:00:00Z", "msg": "docs: x"}))
        r.add(lambda a, s=slug: a[:3] == ["gh", "pr", "list"] and s in a, out=json.dumps(prs.get(repo, [])))
        r.add(lambda a, s=slug: a[:3] == ["gh", "run", "list"] and s in a,
              out=json.dumps([{"workflowName": "CI", "status": "completed", "conclusion": ci}]))
    r.add(lambda a: a[0] == "git" and "diff" in a and "HEAD...origin/master" in a, out=behind)
    return r


class ReposTest(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(levels(sn.sec_repos(ctx_for(repo_rules(FakeRunner())))), ["OK"])

    def test_open_human_pr_is_drift_and_bot_pr_is_not(self):
        prs = {"AA-Booking": [{"number": 7, "title": "feat: x", "author": {"login": "someone"}}],
               "AA-Ecosys": [{"number": 9, "title": "docs: dump", "author": {"login": "app/ci-bot", "is_bot": True}}]}
        checks = sn.sec_repos(ctx_for(repo_rules(FakeRunner(), prs=prs)))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("AA-Booking: open PR #7", checks[0].text)
        self.assertFalse(any("AA-Ecosys" in c.text for c in checks if c.level == "DRIFT"))

    def test_main_checkout_behind_on_claude_settings_is_drift(self):
        # S313 lesson 313 (AA-1425)
        checks = sn.sec_repos(ctx_for(repo_rules(FakeRunner(), behind=".claude/settings.json\n")))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("main checkout behind origin/master on .claude/settings.json|hooks", checks[0].text)
        self.assertIn("env changes apply from a new session", checks[0].text)
        checks = sn.sec_repos(ctx_for(repo_rules(FakeRunner(), behind=".claude/CLAUDE.md\n")))
        self.assertEqual(levels(checks), ["OK"])
        r = repo_rules(FakeRunner())
        r.rules.insert(0, (lambda a: "HEAD...origin/master" in a, sn.Result(128, "", "fatal: bad revision")))
        self.assertEqual(sn.sec_repos(ctx_for(r))[0].level, "UNKNOWN")  # never a silent pass

    def test_red_ci_is_drift(self):
        checks = sn.sec_repos(ctx_for(repo_rules(FakeRunner(), ci="failure")))
        self.assertEqual(checks[0].level, "DRIFT")


class ToolSectionsTest(unittest.TestCase):
    def test_guards(self):
        g = {"rows": [{"repo": "AA-Ecosys", "workflow": "Ops calendar", "conclusion": "failure"},
                      {"repo": "AA-CIS-App", "workflow": "Nightly", "conclusion": "failure", "superseded": True}],
             "red_lines": [{"check": "dirty", "level": "RED", "text": "x dirty"}], "unreadable": []}
        h = {"rows": [{"repo": "AA-CIS-App", "red": []}], "org": {"unknown_public": []}}
        r = FakeRunner().add(lambda a: a[-2].endswith("guard_runs.py"), out=json.dumps(g))
        r.add(lambda a: a[-2].endswith("ci_hygiene.py"), out=json.dumps(h))
        checks = sn.sec_guards(ctx_for(r))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("1 red scheduled run(s), 1 RED start line(s)", checks[0].text)
        g["rows"], g["red_lines"] = [], []
        r2 = FakeRunner().add(lambda a: a[-2].endswith("guard_runs.py"), out=json.dumps(g))
        r2.add(lambda a: a[-2].endswith("ci_hygiene.py"), out=json.dumps(h))
        self.assertEqual(levels(sn.sec_guards(ctx_for(r2))), ["OK"])

    def test_calendar(self):
        out = ("ops calendar 2026-12-14: 1 overdue, 2 due soon, 0 open, 9 lines\n"
               "OVERDUE    OC-901  2026-12-11  tech lead      a duty\nDUE_SOON   OC-902  2026-12-15  agent  b\n")
        r = FakeRunner().add(lambda a: "ops_calendar.py" in a[1], rc=1, out=out)
        checks = sn.sec_calendar(ctx_for(r))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("OC-901", checks[0].text)
        r2 = FakeRunner().add(lambda a: "ops_calendar.py" in a[1], out=out.replace("1 overdue", "0 overdue")
                              .replace("OVERDUE    OC-901  2026-12-11  tech lead      a duty\n", ""))
        self.assertEqual(levels(sn.sec_calendar(ctx_for(r2))), ["WARN"])

    def test_plan(self):
        out = ("INFO  waiting\nRED   WIP 9 of cap 8 (4 In Progress, 5 In Review): AA-1, AA-2 — converge first\n"
               "plan.json: 0 errors, 1 red, 0 warnings\n")
        r = FakeRunner().add(lambda a: "plan_sync.py" in a[1], out=out)
        checks = sn.sec_plan(ctx_for(r))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertTrue(checks[0].text.startswith("WIP 9 of cap 8 (4 In Progress, 5 In Review)"))
        r2 = FakeRunner().add(lambda a: "plan_sync.py" in a[1], out=out.replace("RED   WIP 9", "INFO  WIP 7")
                              .replace("1 red", "0 red"))
        self.assertEqual(levels(sn.sec_plan(ctx_for(r2))), ["OK"])
        self.assertEqual(levels(sn.sec_plan(ctx_for(FakeRunner()))), ["UNKNOWN"])


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True,
                   env={**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"})


class LanesTest(unittest.TestCase):
    """A lane worktree whose branch is on no remote shows as DRIFT (S313: four branches of a dead S312 lane)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.remote = base / "remote.git"
        self.ws = base / "ws"
        git("init", "-q", "--bare", str(self.remote), cwd=base)
        git("init", "-q", "-b", "master", str(self.ws), cwd=base)
        (self.ws / "a.txt").write_text("a\n")
        git("add", "a.txt", cwd=self.ws)
        git("commit", "-q", "-m", "init", cwd=self.ws)
        git("remote", "add", "origin", str(self.remote), cwd=self.ws)
        git("push", "-q", "origin", "master", cwd=self.ws)
        self.wt = self.ws / ".tmp-session" / "wt" / "s1-l1-demo-root"
        git("worktree", "add", "-q", "-b", "feat/demo", str(self.wt), "origin/master", cwd=self.ws)

    def tearDown(self):
        self.tmp.cleanup()

    def section(self):
        return sn.sec_lanes(ctx_for(sn.Runner(), workspace=self.ws))

    def test_pushed_lane_ok_then_unpushed_drift(self):
        self.assertEqual(levels(self.section()), ["OK"])
        (self.wt / "b.txt").write_text("b\n")
        git("add", "b.txt", cwd=self.wt)
        git("commit", "-q", "-m", "wip", cwd=self.wt)
        checks = self.section()
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("s1-l1-demo-root (1,", checks[0].text)

    def test_no_lane(self):
        git("worktree", "remove", str(self.wt), cwd=self.ws)
        self.assertEqual(self.section()[0].text, "no lane worktree under .tmp-session/wt/")


class HostTest(unittest.TestCase):
    """S313 lessons 332 and 220 (AA-1425): free space of the host drive, and the first gh on PATH."""

    def ctx(self, free_gb: float, gh: str = "gh version 2.103.3 (2026-10-26)\n", missing: bool = False) -> sn.Context:
        def statvfs(path):
            if missing:
                raise FileNotFoundError(2, "No such file or directory")
            return mock.Mock(f_bavail=int(free_gb * 1e9 / 4096), f_frsize=4096)
        r = FakeRunner().add(has("gh", "--version"), out=gh).add(has("du"), out="5200000\t/home/x/.cache/uv\n")
        ctx = ctx_for(r)
        ctx.statvfs = statvfs
        return ctx

    def test_low_space_is_drift_and_names_the_fix(self):
        checks = sn.sec_host(self.ctx(4))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("uv cache prune", checks[0].text)
        self.assertIn("npm cache clean", checks[0].text)
        self.assertIn("5.2 GB", checks[0].text)
        checks = sn.sec_host(self.ctx(60))
        self.assertEqual(levels(checks), ["OK"])
        self.assertIn("60 GB free", checks[0].text)
        self.assertEqual(levels(sn.sec_host(self.ctx(0, missing=True))), ["WARN"])

    def test_memory_index_over_the_cap_is_drift(self):
        # AA-1425 slice I: tools/docs/check_memory_cap.py on an invented index (the real one is never read here)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "MEMORY.md"
            path.write_text("".join(f"- [Invented {i}](n{i}.md) — x\n" for i in range(61)), encoding="utf-8")
            ctx = self.ctx(60)
            ctx.memory_index = path
            checks = sn.sec_host(ctx)
            self.assertEqual(levels(checks), ["DRIFT", "OK"])
            self.assertIn("memory index:", checks[0].text)
            self.assertIn("61 entries, cap 60", checks[0].text)
            path.write_text("- [Invented](n.md) — x\n", encoding="utf-8")
            checks = sn.sec_host(ctx)
            self.assertEqual(levels(checks), ["OK"])
            self.assertTrue(any("1 of 60 entries" in e for e in checks[0].evidence))

    def test_old_gh_is_drift(self):
        checks = sn.sec_host(self.ctx(60, gh="gh version 2.45.0 (2024-03-04)\n"))
        self.assertEqual(checks[0].level, "DRIFT")
        self.assertIn("gh version 2.45.0 is first on PATH", checks[0].text)
        self.assertEqual(levels(sn.sec_host(self.ctx(60, gh="gh version 2.72.0\n"))), ["OK"])
        self.assertIn("UNKNOWN", levels(sn.sec_host(self.ctx(60, gh=""))))


ALERTS = json.loads((HERE / "fixtures" / "alerts.json").read_text(encoding="utf-8"))
import alert_jobs  # noqa: E402


# Invented values for the {acc} / {arn} / {mail} tokens of the secevents fixture (no real-looking value in the file).
SEC_MAIL = "demo.person" + "@" + "example.test"


def sec_events_out(c: dict) -> str:
    """The filter-log-events output of one read of a secevents fixture case, tokens replaced."""
    events = []
    for e in c["events"]:
        msg = json.dumps(e["doc"]) if "doc" in e else e["message"]
        msg = msg.replace("{acc}", ACC).replace("{arn}", "arn" + ":aws").replace("{mail}", SEC_MAIL)
        events.append({"logStreamName": "demo-stream", "timestamp": e["timestamp"], "message": msg})
    out = {"events": events}
    if c.get("NextToken"):
        out["NextToken"] = c["NextToken"]
    return json.dumps(out)


def alert_rules(r: FakeRunner, cw="quiet", gd="quiet", eb="quiet", mail="quiet", budgets="quiet",
                sec="present") -> FakeRunner:
    """Answers every AWS read of the alerts section from tools/session/fixtures/alerts.json (one case per source)."""
    c = ALERTS["cloudwatch"][cw]
    r.add(has("describe-alarms"), out=json.dumps(c["describe-alarms"]))
    r.add(has("describe-alarm-history"), out=json.dumps(c["describe-alarm-history"]))
    g = ALERTS["guardduty"]
    r.add(has("list-detectors"), out=json.dumps(g["list-detectors"]))
    r.add(has("list-findings"), out=json.dumps(g[gd]["list-findings"]))
    if "get-findings" in g[gd]:
        r.add(has("get-findings"), out=json.dumps(g[gd]["get-findings"]))
    e = ALERTS["eventbridge"]
    for prefix, doc in e["list-rules"].items():
        r.add(lambda a, p=prefix: "list-rules" in a and p in a, out=json.dumps(doc))
    r.add(has("get-metric-data"), out=json.dumps(e[eb]["get-metric-data"]))
    if sec:
        r.add(has("describe-log-groups"), out=json.dumps(ALERTS["secevents"][sec]["describe-log-groups"]))
        case = ALERTS["secevents"][sec]
        if "events" in case:
            r.add_seq(has("filter-log-events"), [sec_events_out(x) for x in [case, *case.get("tail", [])]])
    r.add(lambda a: "tools/session/alert_jobs.py" in a, out=ALERTS["alert-mail"][mail] + "\n")
    r.add(has("get-caller-identity"), out=json.dumps({"Account": ACC}))
    r.add(has("describe-budgets"), out=json.dumps(ALERTS["budgets"][budgets]["describe-budgets"]))
    return r


def alerts_ws(d: str, close: str = "2026-12-14 12:20") -> Path:
    """A workspace whose previous session (S316) closed with an evidence file at `close` UTC; S317 is still open."""
    ws = Path(d)
    (ws / ".tmp-session").mkdir()
    snap = ws / "docs" / "audits" / "2026-12-14-S316-demo" / "state-snapshot.md"
    snap.parent.mkdir(parents=True)
    snap.write_text(f"# State snapshot — 14/12/2026 19:20 (giờ máy), {close} UTC\n", encoding="utf-8")
    (ws / ".tmp-session" / "S316-session.json").write_text(json.dumps({
        "session": "S316", "snapshot": {"path": "docs/audits/2026-12-14-S316-demo/state-snapshot.md"},
        "journal": [{"at": "2026-12-14T19:28+0700", "kind": "note", "text": "closed"}]}), encoding="utf-8")
    (ws / ".tmp-session" / "S317-session.json").write_text(json.dumps({
        "session": "S317", "journal": [{"at": "2026-12-15T07:00+0700", "kind": "note", "text": "open"}]}),
        encoding="utf-8")
    return ws


def by_source(checks):
    return {c.text.split(":", 1)[0]: c for c in checks}


class AlertsTest(unittest.TestCase):
    """AA-1454: one line per alert source; each seeded fixture turns its own line WARN / RED."""

    def run_alerts(self, live=False, **cases):
        with tempfile.TemporaryDirectory() as d:
            r = alert_rules(FakeRunner(), **cases)
            ctx = ctx_for(r, live=live, workspace=alerts_ws(d))
            checks = sn.run_section(ctx, "alerts")
        return by_source(checks), r, checks

    def test_quiet_sources_are_one_ok_line_each(self):
        src, _r, checks = self.run_alerts(live=True)
        self.assertEqual(list(src), [name for name, _fn in sn.ALERT_SOURCES])
        self.assertEqual(levels(checks), ["OK"] * 5 + ["SKIP"])
        self.assertIn("is:unresolved environment:dev", src["sentry"].text)
        self.assertIn("since 14/12 12:20Z", src["sentry"].text)
        self.assertIn("window: 2026-12-14T12:20:00Z (S316 close)", checks[0].evidence[0])
        self.assertIn("since 14/12 12:20Z", src["cloudwatch"].text)

    def test_cloudwatch_seeded(self):
        self.assertEqual(self.run_alerts(cw="warn")[0]["cloudwatch"].level, "WARN")
        src, _r, _c = self.run_alerts(cw="red")
        self.assertEqual(src["cloudwatch"].level, "RED")
        self.assertIn("demo-db-free-storage-low", src["cloudwatch"].text)

    def test_cloudwatch_history_window_is_the_previous_close(self):
        _src, r, _c = self.run_alerts()
        argv = next(a for a, _ in r.calls if "describe-alarm-history" in a)
        self.assertEqual(argv[argv.index("--start-date") + 1], "2026-12-14T12:20:00Z")

    def test_guardduty_seeded(self):
        self.assertEqual(self.run_alerts(gd="warn")[0]["guardduty"].level, "WARN")
        src, r, _c = self.run_alerts(gd="red")
        self.assertEqual(src["guardduty"].level, "RED")
        self.assertIn("1 High/Critical", src["guardduty"].text)
        argv = next(a for a, _ in r.calls if "list-findings" in a)
        crit = json.loads(argv[argv.index("--finding-criteria") + 1])["Criterion"]
        self.assertEqual(crit["service.archived"], {"Eq": ["false"]})
        self.assertEqual(crit["updatedAt"]["GreaterThanOrEqual"],
                         int(datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc).timestamp() * 1000))

    def test_eventbridge_seeded(self):
        src, _r, _c = self.run_alerts(eb="warn")
        self.assertEqual(src["eventbridge"].level, "WARN")
        self.assertIn("(routine only): aa-sec-demo-sso-admin-signin-demo-admin x3", src["eventbridge"].text)
        self.assertEqual(self.run_alerts(eb="red_identity")[0]["eventbridge"].level, "RED")
        src, r, _c = self.run_alerts(eb="red")
        self.assertEqual(src["eventbridge"].level, "RED")
        self.assertIn("aa-sec-demo-root-activity x1, aa-sec-demo-sso", src["eventbridge"].text)
        argv = next(a for a, _ in r.calls if "get-metric-data" in a)
        q = json.loads(argv[argv.index("--metric-data-queries") + 1])
        self.assertEqual({x["MetricStat"]["Metric"]["MetricName"] for x in q}, {"MatchedEvents"})
        self.assertEqual(len(q), 4)

    def test_eventbridge_match_names_the_event_types_from_the_log(self):
        # AA-1454 slice 2: a matched rule reads the security events log group; the line names the event types and the
        # evidence has one masked line per event, newest first.
        src, r, checks = self.run_alerts(eb="red")
        line = src["eventbridge"]
        self.assertEqual(line.level, "RED")
        self.assertIn("events: AWS_EC2_DEMO_SCHEDULED_CHANGE x1, AssumeRoleWithSAML x1, PutRolePolicy x1", line.text)
        sec = [x for x in line.evidence if x.startswith("secevent ")]
        self.assertEqual(len(sec), 3)
        self.assertEqual(sec[0], "secevent 2026-12-15T00:00:00Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML"
                                 " | resource AWSReservedSSO_DemoAdmin_0a1b2c3d | by SAMLUser")
        self.assertEqual(sec[1], "secevent 2026-12-14T23:00:00Z AWS API Call via CloudTrail | iam PutRolePolicy"
                                 " | resource demo-app-task | by demo-operator | error AccessDenied")
        self.assertEqual(sec[2], "secevent 2026-12-14T22:00:00Z AWS Health Event | EC2 AWS_EC2_DEMO_SCHEDULED_CHANGE"
                                 " | resource i-0demo0001")
        self.assertTrue(any("3 event(s) read from /aws/events/aa-sec-dev-security-events" in x for x in line.evidence))
        blob = json.dumps([sn.asdict(c) for c in checks])
        for secret in (ACC, SEC_MAIL, "203.0.113", "arn" + ":aws", "policyDocument", "Statement"):
            self.assertNotIn(secret, blob)
        argv = next(a for a, _ in r.calls if "filter-log-events" in a)
        self.assertEqual(argv[argv.index("--log-group-name") + 1], sn.SEC_EVENTS_LOG_GROUP)
        self.assertEqual(argv[argv.index("--start-time") + 1],
                         str(int(datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc).timestamp() * 1000)))
        self.assertEqual(argv[argv.index("--end-time") + 1], str(int(NOW.timestamp() * 1000)))
        self.assertEqual(argv[argv.index("--max-items") + 1], str(sn.SEC_EVENTS_READ_MAX))

    def test_eventbridge_routine_match_lists_events_too(self):
        src, _r, _c = self.run_alerts(eb="warn")
        self.assertEqual(src["eventbridge"].level, "WARN")
        self.assertIn("; events: ", src["eventbridge"].text)

    def test_eventbridge_no_match_reads_no_log(self):
        _src, r, _c = self.run_alerts()
        self.assertFalse(r.ran("describe-log-groups"))
        self.assertFalse(r.ran("filter-log-events"))

    def test_missing_log_group_is_a_note_not_unknown(self):
        src, r, _c = self.run_alerts(eb="red", sec="absent")
        line = src["eventbridge"]
        self.assertEqual(line.level, "RED")
        self.assertIn("event content not read (no security events log group)", line.text)
        self.assertTrue(any(x.startswith("secevents: note: log group") for x in line.evidence))
        self.assertFalse(r.ran("filter-log-events"))

    def test_unreadable_log_keeps_the_match_level(self):
        src, _r, _c = self.run_alerts(eb="warn", sec=None)
        self.assertEqual(src["eventbridge"].level, "WARN")
        self.assertIn("event content not read (", src["eventbridge"].text)

    def test_read_cap_reads_the_end_of_the_window(self):
        # filter-log-events gives the oldest events first: a capped read is followed by reads of the end of the window
        # (the rest of it, then its last half, ...) until one is not capped; the newest events lead the evidence and
        # the note names the part of the window not read.
        src, r, _c = self.run_alerts(eb="red", sec="capped")
        line = src["eventbridge"]
        self.assertIn("(read cap reached: events from 14/12 14:00Z to 14/12 19:30Z not read; narrow with "
                      "--alerts-since)", line.text)
        sec = [x for x in line.evidence if x.startswith("secevent ")]
        self.assertEqual(len(sec), 4)
        self.assertTrue(sec[0].startswith("secevent 2026-12-15T00:30:00Z AWS API Call via CloudTrail | ec2 "
                                          "RevokeSecurityGroupIngress | resource sg-0demo0002"))
        self.assertTrue(sec[1].startswith("secevent 2026-12-15T00:00:00Z"))
        self.assertTrue(sec[-1].startswith("secevent 2026-12-14T13:00:00Z"))
        self.assertTrue(any("newest 4 of those read below" in x for x in line.evidence))
        reads = [a for a, _ in r.calls if "filter-log-events" in a]
        self.assertEqual(len(reads), 3)
        starts = [int(a[a.index("--start-time") + 1]) for a in reads]
        last = int(datetime(2026, 12, 14, 14, 0, tzinfo=timezone.utc).timestamp() * 1000)
        end = int(NOW.timestamp() * 1000)
        self.assertEqual(starts[1], last + 1)
        self.assertEqual(starts[2], end - (end - last - 1) // 2)
        self.assertTrue(all(a[a.index("--end-time") + 1] == str(end) for a in reads))
        self.assertTrue(all(a[a.index("--max-items") + 1] == str(sn.SEC_EVENTS_READ_MAX) for a in reads))

    def test_read_cap_still_reached_says_the_newest_may_be_missing(self):
        src, r, _c = self.run_alerts(eb="red", sec="capped_always")
        self.assertIn("the newest may be missing; narrow with --alerts-since)", src["eventbridge"].text)
        self.assertEqual(sum("filter-log-events" in a for a, _ in r.calls), 1 + sn.SEC_EVENTS_TAIL_TRIES + 1)
        sec = [x for x in src["eventbridge"].evidence if x.startswith("secevent ")]
        self.assertTrue(sec[0].startswith("secevent 2026-12-15T00:59:00Z"))

    def test_read_cap_tail_read_fails_names_the_cut_end(self):
        with tempfile.TemporaryDirectory() as d:
            r = FakeRunner()
            case = ALERTS["secevents"]["capped_always"]
            r.add_seq(has("filter-log-events"), [sec_events_out(case), "not json"])
            alert_rules(r, eb="red", sec=None)
            r.add(has("describe-log-groups"), out=json.dumps(case["describe-log-groups"]))
            src = by_source(sn.run_section(ctx_for(r, workspace=alerts_ws(d)), "alerts"))
        self.assertIn("(read cap reached: oldest 1 read, events after 14/12 13:00Z not read; narrow with "
                      "--alerts-since)", src["eventbridge"].text)

    def test_security_event_kinds_name_service_type_and_resource_only(self):
        # GuardDuty's detail.service is a dict (with the remote IP): the line takes the source instead; RDS, ACM and
        # Access Analyzer events print their event id or type and a resource name, never a dict, an IP or an ARN.
        src, _r, checks = self.run_alerts(eb="red", sec="kinds")
        sec = [x for x in src["eventbridge"].evidence if x.startswith("secevent ")]
        self.assertEqual(sec, [
            "secevent 2026-12-15T00:00:00Z GuardDuty Finding | guardduty Recon:EC2/PortProbeUnprotectedPort"
            " | resource Instance",
            "secevent 2026-12-14T23:00:00Z RDS DB Instance Event | rds RDS-EVENT-0006 | resource demo-db",
            "secevent 2026-12-14T22:00:00Z ACM Certificate Approaching Expiration | acm ACM Certificate Approaching"
            " Expiration | resource demo-cert-0001",
            "secevent 2026-12-14T21:00:00Z Access Analyzer Finding | access-analyzer Access Analyzer Finding"
            " | resource demo-bucket",
        ])
        blob = json.dumps([sn.asdict(c) for c in checks])
        for secret in (ACC, "198.51.100", "{'", "serviceName", "arn" + ":aws", "demo.example.test"):
            self.assertNotIn(secret, blob)

    def test_alert_mail_seeded_and_live_only(self):
        src, r, _c = self.run_alerts(live=False, mail="red")
        self.assertEqual(src["alert-mail"].level, "SKIP")
        self.assertFalse(r.ran("alert_jobs.py"))
        self.assertEqual(self.run_alerts(live=True, mail="test_only")[0]["alert-mail"].level, "OK")
        self.assertEqual(self.run_alerts(live=True, mail="warn")[0]["alert-mail"].level, "WARN")
        src, r, _c = self.run_alerts(live=True, mail="red")
        self.assertEqual(src["alert-mail"].level, "RED")
        argv, env = next((a, e) for a, e in r.calls if "tools/session/alert_jobs.py" in a)
        self.assertIn("ALERTS_SINCE=2026-12-14T12:20:00Z", argv)
        self.assertEqual(env["ECSX_SERVICE"], "aa-cis-dev-api")

    def test_alert_mail_refused_in_subagent(self):
        with tempfile.TemporaryDirectory() as d:
            r = alert_rules(FakeRunner(), mail="red")
            checks = sn.sec_alerts(ctx_for(r, live=True, subagent="AA_SUBAGENT is set", workspace=alerts_ws(d)))
        self.assertEqual(by_source(checks)["alert-mail"].level, "SKIP")
        self.assertFalse(r.ran("ecsx.sh"))

    def test_budgets_seeded_and_no_account_in_output(self):
        self.assertEqual(self.run_alerts(budgets="warn")[0]["budgets"].level, "WARN")
        src, _r, checks = self.run_alerts(budgets="red")
        self.assertEqual(src["budgets"].level, "RED")
        self.assertIn("demo-app-monthly 41/40", src["budgets"].text)
        blob = json.dumps([sn.asdict(c) for c in checks])
        self.assertNotIn(ACC, blob)

    def test_unread_source_is_unknown_and_others_still_run(self):
        with tempfile.TemporaryDirectory() as d:
            r = FakeRunner().add(has("list-detectors"), rc=255, err="ExpiredToken")
            checks = sn.sec_alerts(ctx_for(alert_rules(r), workspace=alerts_ws(d)))
        src = by_source(checks)
        self.assertEqual(src["guardduty"].level, "UNKNOWN")
        self.assertEqual(src["cloudwatch"].level, "OK")

    def test_summary_prints_one_line_per_source_and_red_exits_1(self):
        with tempfile.TemporaryDirectory() as d:
            r = alert_rules(FakeRunner(), cw="red", budgets="warn")
            ctx = ctx_for(r, live=True, workspace=alerts_ws(d))
            results = sn.collect(ctx, ("alerts",))
        lines = sn.summary_lines(results, ctx)
        self.assertEqual(len(lines), 1 + len(sn.ALERT_SOURCES))
        self.assertTrue(lines[1].startswith("RED     alerts     cloudwatch:"))
        self.assertTrue(lines[5].startswith("WARN    alerts     budgets:"))
        self.assertIn("1 RED", lines[0])
        self.assertEqual(sn.exit_code(results), 1)


class AlertsWindowTest(unittest.TestCase):
    def ctx(self, ws, since=None):
        return sn.Context(runner=FakeRunner(), profile="p-test", workspace=ws, fetch_git=False, now=NOW,
                          alerts_since=since)

    def test_previous_close_from_the_newest_closed_record(self):
        with tempfile.TemporaryDirectory() as d:
            ws = alerts_ws(d)
            self.assertEqual(sn.alerts_window(self.ctx(ws)),
                             (datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc), "S316 close"))
            # the close evidence file is gone: the record's latest stamp
            (ws / "docs" / "audits" / "2026-12-14-S316-demo" / "state-snapshot.md").unlink()
            self.assertEqual(sn.alerts_window(self.ctx(ws))[0], datetime(2026, 12, 14, 12, 28, tzinfo=timezone.utc))

    def test_fallbacks_last_snapshot_then_one_day(self):
        with tempfile.TemporaryDirectory() as d:
            ws = alerts_ws(d)
            (ws / ".tmp-session" / "S316-session.json").unlink()
            t, label = sn.alerts_window(self.ctx(ws))
            self.assertEqual(t, datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc))
            self.assertIn("last close snapshot 2026-12-14-S316-demo", label)
        with tempfile.TemporaryDirectory() as d:
            t, label = sn.alerts_window(self.ctx(Path(d)))
            self.assertEqual(NOW.timestamp() - t.timestamp(), sn.FALLBACK_LOOKBACK_H * 3600)
            self.assertIn("no session close found", label)

    def test_explicit_since(self):
        with tempfile.TemporaryDirectory() as d:
            ws = alerts_ws(d)
            self.assertEqual(sn.alerts_window(self.ctx(ws, "2h"))[0], datetime(2026, 12, 14, 23, 0, tzinfo=timezone.utc))
            self.assertEqual(sn.alerts_window(self.ctx(ws, "1d"))[0], datetime(2026, 12, 14, 1, 0, tzinfo=timezone.utc))
            self.assertEqual(sn.alerts_window(self.ctx(ws, "S316"))[1], "S316 close")
            self.assertEqual(sn.alerts_window(self.ctx(ws, "2026-12-14T08:00+0700"))[0],
                             datetime(2026, 12, 14, 1, 0, tzinfo=timezone.utc))
            with self.assertRaises(ValueError):
                sn.alerts_window(self.ctx(ws, "S317"))  # still open: no close
            self.assertEqual(levels(sn.sec_alerts(self.ctx(ws, "S999"))), ["UNKNOWN"])

    def test_cli_refuses_a_bad_since(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            sn.main(["--section", "alerts", "--alerts-since", "yesterday"], runner=FakeRunner())


class AlertJobsTest(unittest.TestCase):
    def test_since_from_env(self):
        self.assertEqual(alert_jobs.since_from_env({"ALERTS_SINCE": "2026-12-14T12:20:00Z"}),
                         datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc))
        with self.assertRaises(SystemExit):
            alert_jobs.since_from_env({"ALERTS_SINCE": "1; DROP"})

    def test_line_shape_matches_the_parser(self):
        since = datetime(2026, 12, 14, 12, 20, tzinfo=timezone.utc)
        rows = [{"template": "spend_budget", "status": "failed", "n": 1},
                {"template": "Odd Name!", "status": "succeeded", "n": 2}, {"template": None, "status": "queued", "n": 1}]
        line = alert_jobs.alert_jobs_line(since, rows)
        self.assertEqual(line, "ALERTJOBS since=2026-12-14T12:20:00Z total=4 failed=1 "
                               "templates=[spend_budget:failed=1, other:succeeded=2, other:queued=1]")
        level, text = sn.alert_jobs_summary(line)
        self.assertEqual(level, "RED")
        self.assertIn("other x3", text)
        self.assertEqual(sn.alert_jobs_summary(alert_jobs.alert_jobs_line(since, []))[0], "OK")
        self.assertIsNone(sn.alert_jobs_summary("Traceback (most recent call last):"))

    def test_sql_reads_no_recipient(self):
        self.assertNotIn("requested_by", alert_jobs.COUNT_SQL)
        self.assertIn("payload->>'template'", alert_jobs.COUNT_SQL)
        self.assertIn("$1", alert_jobs.COUNT_SQL)


class DriverTest(unittest.TestCase):
    def test_scrub(self):
        arn = "arn" + ":aws:ecs:us-west-1:" + ACC + ":service/x"
        self.assertNotIn(ACC, sn.scrub(f"id {ACC} and {arn}"))
        self.assertNotIn("arn" + ":aws", sn.scrub(arn))
        self.assertEqual(sn.scrub("mail " + "ops" + "@" + "example.org" + " sent"), "mail <email> sent")

    def test_summary_is_short_and_exit_codes(self):
        r = ecs_rules(FakeRunner(), revs={"aa-cis-dev-admin": 3}, latest={"aa-cis-dev-admin": 4})
        ctx = ctx_for(r)
        results = sn.collect(ctx, ("ecs", "health", "jobs"))
        lines = sn.summary_lines(results, ctx)
        self.assertLessEqual(len(lines), sn.SUMMARY_MAX_LINES)
        self.assertIn("DRIFT", lines[1])
        self.assertEqual(sn.exit_code(results), 1)
        self.assertEqual(sn.exit_code({"x": [sn.Check("x", "UNKNOWN", "t")]}), 2)
        self.assertEqual(sn.exit_code({"x": [sn.Check("x", "WARN", "t")], "y": [sn.Check("y", "SKIP", "t")]}), 0)

    def test_many_drifts_fit_the_cap(self):
        results = {name: [sn.Check(name, "DRIFT", f"{name} {i}") for i in range(4)] for name in sn.SECTIONS}
        lines = sn.summary_lines(results, ctx_for(FakeRunner()))
        self.assertEqual(len(lines), sn.SUMMARY_MAX_LINES)
        self.assertIn("more in the evidence file", lines[-1])

    def test_broken_section_is_unknown_not_a_crash(self):
        with mock.patch.dict(sn.RUNNERS, {"plan": lambda ctx: 1 / 0}):
            results = sn.collect(ctx_for(FakeRunner()), ("plan",))
        self.assertEqual(levels(results["plan"]), ["UNKNOWN"])

    def test_evidence_file(self):
        r = ecs_rules(FakeRunner())
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "audit" / "state-snapshot.md"
            with contextlib.redirect_stdout(io.StringIO()) as buf, mock.patch.dict(os.environ, {"AA_SUBAGENT": "1"}):
                code = sn.main(["--section", "ecs,health,jobs", "--out", str(out), "--no-fetch"], runner=r,
                               fetch=health_fetch(), workspace=Path("/nonexistent-ws"))
            text = out.read_text(encoding="utf-8")
        self.assertEqual(code, 0)
        self.assertIn("## ecs — OK", text)
        self.assertIn("## jobs — SKIP", text)
        self.assertIn("evidence:", buf.getvalue())

    def test_unknown_section(self):
        with self.assertRaises(SystemExit):
            sn.parse_sections("ecs,vercel")


if __name__ == "__main__":
    unittest.main()
