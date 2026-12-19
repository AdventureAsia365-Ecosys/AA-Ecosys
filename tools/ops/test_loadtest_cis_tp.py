"""Unit tests of tools/ops/loadtest_cis_tp.py (AA-1117, go-live gate GL-12). No network, no AWS, no k6: the AWS reads
and the HTTP health checks are scripted. Run: python3 -m unittest discover -s tools/ops -p 'test_loadtest_cis_tp.py'
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import loadtest_cis_tp as lt  # noqa: E402

NOW = 1_800_000_000.0
NOW_MS = int(NOW * 1000)
ZONE = "example-zone.test"
TENANT = "00000000-0000-4000-8000-00000000a001"
OTHER_TENANT = "00000000-0000-4000-8000-00000000a002"


def _jwt(exp: float) -> str:
    def part(obj: dict[str, Any]) -> str:
        return base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip("=")

    return f"{part({'alg': 'none'})}.{part({'exp': exp})}.sig"


def _cis_line(ts_ms: int, **fields: Any) -> dict[str, Any]:
    body = {"event": "ops_metrics_sampled", "queued_due": 0, "running": 0, "oldest_queued_age_seconds": 0, **fields}
    return {"timestamp": ts_ms, "message": json.dumps(body)}


def _kv_line(ts_ms: int, text: str) -> dict[str, Any]:
    return {"timestamp": ts_ms, "message": json.dumps({"event": f"ops_metrics_sampled {text}"})}


IDLE = {
    "/ecs/aa-cis-dev": [_cis_line(NOW_MS - 60_000), _cis_line(NOW_MS - 360_000)],
    "/ecs/aa-booking-dev": [_kv_line(NOW_MS - 60_000, "due_queued_age_s=0 overdue_running_jobs=0 checks=ok")],
    "/ecs/aa-crm-dev": [_kv_line(NOW_MS - 60_000, "oldest_queued_age_s=0 overdue_running_jobs=0 checks=ok")],
}


class FakeAws:
    def __init__(self, logs: dict[str, list[dict[str, Any]]] | None = None, alarms: list[str] | None = None,
                 account: str = "111122223333") -> None:
        self.logs = IDLE if logs is None else logs
        self.alarms = alarms or []
        self.account = account
        self.calls: list[list[str]] = []

    def __call__(self, args: Any) -> str:
        args = list(args)
        self.calls.append(args)
        if args[:2] == ["sts", "get-caller-identity"]:
            return json.dumps({"Account": self.account})
        if args[:2] == ["logs", "filter-log-events"]:
            return json.dumps({"events": self.logs.get(args[args.index("--log-group-name") + 1], [])})
        if args[:2] == ["cloudwatch", "describe-alarms"]:
            return json.dumps({"MetricAlarms": [{"AlarmName": n} for n in self.alarms]})
        raise AssertionError(f"unexpected aws call {args}")


class _Resp:
    def __init__(self, status: int, body: bytes = b"{}") -> None:
        self.status = status
        self.body = body

    def read(self, n: int = -1) -> bytes:
        return self.body

    def __enter__(self) -> "_Resp":
        return self

    def __exit__(self, *exc: Any) -> None:
        return None


MEMBER = json.dumps({"memberships": [{"tenant_id": TENANT, "tenant_name": "Invented Test Travel",
                                       "content_studio_role": "owner", "membership_id": OTHER_TENANT}]}).encode()


def _opener(status: int = 200, memberships: tuple[int, bytes] = (200, MEMBER),
            session: tuple[int, bytes] | None = None):
    """Health URLs answer ``status``; the CIS auth calls answer ``memberships`` / ``session``."""
    seen: list[str] = []
    sent: list[Any] = []

    def opener(req: Any, timeout: float) -> _Resp:
        url = getattr(req, "full_url", req)
        seen.append(url)
        if url.endswith("/auth/tenant-memberships"):
            sent.append(req)
            return _Resp(*memberships)
        if url.endswith("/auth/tenant-session"):
            sent.append(req)
            return _Resp(*(session or (200, json.dumps({"token": _jwt(NOW + 900)}).encode())))
        return _Resp(status)

    opener.sent = sent  # type: ignore[attr-defined]

    opener.seen = seen  # type: ignore[attr-defined]
    return opener


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.token = Path(self.tmp.name) / "token"
        self.token.write_text(_jwt(NOW + 1800))
        os.chmod(self.token, 0o600)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def args(self, *extra: str) -> argparse.Namespace:
        return lt.parse_args(["precheck", "--cis-origin", f"https://api-cis.{ZONE}", "--tp-origin",
                              f"https://tripplanner.{ZONE}", "--partner-token-file", str(self.token),
                              "--tenant-id", TENANT, "--tp-country", "Atlantis", "--expect-account", "111122223333",
                              *extra])


class PureChecks(unittest.TestCase):
    def test_limits(self) -> None:
        self.assertEqual(lt.check_limits(lt.Limits()), [])
        self.assertEqual(len(lt.check_limits(lt.Limits(duration_min=11, cis_rps=4, tp_rps=10))), 3)
        self.assertEqual(len(lt.check_limits(lt.Limits(duration_min=3, cis_rps=0, tp_rps=0))), 3)

    def test_origins(self) -> None:
        self.assertEqual(lt.check_origins(f"https://api-cis.{ZONE}/", f"https://tripplanner.{ZONE}"), [])
        self.assertTrue(lt.check_origins(f"http://api-cis.{ZONE}", f"https://tripplanner.{ZONE}"))
        self.assertTrue(lt.check_origins(f"https://api-booking.{ZONE}", f"https://tripplanner.{ZONE}"))
        self.assertIn("the CIS and TripPlanner origins must be in the same zone",
                      lt.check_origins(f"https://api-cis.{ZONE}", "https://tripplanner.other.test"))

    def test_countries(self) -> None:
        self.assertEqual(lt.check_countries(["Atlantis", "El Dorado"]), [])
        self.assertTrue(lt.check_countries([]))
        self.assertTrue(lt.check_countries(["x;drop"]))

    def test_token(self) -> None:
        self.assertAlmostEqual(lt.token_seconds_left(_jwt(NOW + 100), NOW), 100.0)
        with self.assertRaises(lt.Refused):
            lt.token_seconds_left("not-a-jwt", NOW)

    def test_parse_sample_both_shapes(self) -> None:
        self.assertEqual(lt.parse_sample(json.dumps({"event": "ops_metrics_sampled", "running": 1}))["running"], 1)
        self.assertEqual(lt.parse_sample("ops_metrics_sampled checks=ok")["checks"], "ok")
        self.assertIsNone(lt.parse_sample(json.dumps({"event": "other"})))
        self.assertIsNone(lt.parse_sample("{not json"))

    def test_cis_momentary_conditions_need_two_lines(self) -> None:
        busy = (json.loads(_cis_line(0, running=1)["message"]), NOW_MS - 60_000)
        idle = (json.loads(_cis_line(0)["message"]), NOW_MS - 360_000)
        self.assertEqual(lt.judge_cis(busy, NOW_MS, idle), [])
        self.assertTrue(any("two sampler lines" in f for f in lt.judge_cis(busy, NOW_MS, busy)))
        self.assertTrue(lt.judge_cis(busy, NOW_MS, None), "no previous line: fail closed")
        self.assertTrue(lt.judge_cis(None, NOW_MS))

    def test_cis_lag_errors_and_stale_lines_stop_at_once(self) -> None:
        idle = (json.loads(_cis_line(0)["message"]), NOW_MS - 60_000)
        lag = (json.loads(_cis_line(0, oldest_queued_age_seconds=901)["message"]), NOW_MS - 60_000)
        self.assertTrue(lt.judge_cis(lag, NOW_MS, idle))
        err = (json.loads(_cis_line(0, jobs_error="timeout")["message"]), NOW_MS - 60_000)
        self.assertTrue(lt.judge_cis(err, NOW_MS, idle))
        stale = (json.loads(_cis_line(0)["message"]), NOW_MS - 12 * 60_000)
        self.assertTrue(lt.judge_cis(stale, NOW_MS, idle))
        lacking = ({"event": "ops_metrics_sampled"}, NOW_MS - 60_000)
        self.assertTrue(any("lacks" in f for f in lt.judge_cis(lacking, NOW_MS, idle)))
        checks = (json.loads(_cis_line(0, ops_checks={"rds_cpu": "high"})["message"]), NOW_MS - 60_000)
        self.assertTrue(lt.judge_cis(checks, NOW_MS, idle))
        other = (json.loads(_cis_line(0, ops_checks={"llm_stage_coverage": "low"})["message"]), NOW_MS - 60_000)
        self.assertEqual(lt.judge_cis(other, NOW_MS, idle), [], "a check that says nothing about load is ignored")

    def test_booking_and_crm(self) -> None:
        ok_b = (lt.parse_sample("ops_metrics_sampled due_queued_age_s=0 overdue_running_jobs=0 checks=ok"), NOW_MS)
        self.assertEqual(lt.judge_booking(ok_b, NOW_MS), [])
        late = (lt.parse_sample("ops_metrics_sampled due_queued_age_s=500 overdue_running_jobs=0 checks=ok"), NOW_MS)
        self.assertTrue(lt.judge_booking(late, NOW_MS))
        self.assertTrue(lt.judge_booking(None, NOW_MS))
        ok_c = (lt.parse_sample("ops_metrics_sampled oldest_queued_age_s=0 overdue_running_jobs=0 checks=ok"), NOW_MS)
        self.assertEqual(lt.judge_crm(ok_c, NOW_MS), [])
        jobs = (lt.parse_sample("ops_metrics_sampled oldest_queued_age_s=0 overdue_running_jobs=0 "
                                "checks=jobs_stuck:raised"), NOW_MS)
        self.assertTrue(lt.judge_crm(jobs, NOW_MS))
        self.assertTrue(lt.judge_crm((lt.parse_sample("ops_metrics_sampled checks=ok"), NOW_MS), NOW_MS))

    def test_alarms(self) -> None:
        self.assertEqual(lt.judge_alarms(["other-alarm"], lt.ALARM_PREFIXES), [])
        self.assertEqual(lt.judge_alarms(["aa-tripplanner-dev-errors"], lt.ALARM_PREFIXES),
                         ["CloudWatch alarm in ALARM: aa-tripplanner-dev-errors"])


def _starved(*kinds: str, age_s: int = 0) -> dict[str, Any]:
    return {k: {"reason": "claimable", "ready": 1, "age_s": age_s} for k in kinds}


# The shape of three live Dev sampler lines five minutes apart (19/12 07:22 / 07:27 / 07:32Z, GL-12): the scheduler's
# recurring kinds and the sampler's own next run are due 0 s ago on every line, nothing runs, nothing waits.
LIVE_0722 = _cis_line(NOW_MS - 660_000, queued_due=1, oldest_queued_age_seconds=0.0,
                      starved=_starved("ops_status_sample"))
LIVE_0727 = _cis_line(NOW_MS - 360_000, queued_due=1, oldest_queued_age_seconds=0.0,
                      starved=_starved("ops_status_sample"))
LIVE_0732 = _cis_line(NOW_MS - 60_000, queued_due=4, oldest_queued_age_seconds=0.0,
                      starved=_starved("ops_status_sample", "ai_usage_rollup", "llm_route_watch",
                                       "ops_external_check"))


def _sample(line: dict[str, Any]) -> tuple[dict[str, Any], int]:
    return json.loads(line["message"]), line["timestamp"]


class DueGrace(unittest.TestCase):
    def test_live_lines_with_fresh_due_rows_pass(self) -> None:
        self.assertEqual(lt.judge_cis(_sample(LIVE_0727), NOW_MS, _sample(LIVE_0722)), [])
        self.assertEqual(lt.judge_cis(_sample(LIVE_0732), NOW_MS, _sample(LIVE_0727)), [])
        self.assertEqual(lt.cis_transient(_sample(LIVE_0732)[0], 0), {}, "a row due 0 s ago never counts")

    def test_a_real_starved_kind_refuses(self) -> None:
        stuck = _sample(_cis_line(NOW_MS - 60_000, queued_due=3, oldest_queued_age_seconds=900.0,
                                  starved=_starved("ai_usage_rollup", age_s=900)))
        before = _sample(_cis_line(NOW_MS - 360_000, queued_due=3, oldest_queued_age_seconds=600.0,
                                   starved=_starved("ai_usage_rollup", age_s=600)))
        joined = " | ".join(lt.judge_cis(stuck, NOW_MS, before))
        self.assertIn("starved kinds past 120 s (ai_usage_rollup) on two sampler lines in a row", joined)
        self.assertIn("shared.job not idle", joined)
        self.assertIn("oldest queued job >= 900 s", joined)

    def test_starved_past_the_grace_needs_two_lines(self) -> None:
        late = _sample(_cis_line(NOW_MS - 60_000, queued_due=1, oldest_queued_age_seconds=300.0,
                                 starved=_starved("llm_route_watch", age_s=300)))
        self.assertEqual(lt.judge_cis(late, NOW_MS, _sample(LIVE_0727)), [], "one line is momentary")
        self.assertTrue(any("starved" in f for f in lt.judge_cis(late, NOW_MS, late)))
        self.assertTrue(lt.judge_cis(late, NOW_MS, None), "no previous line: fail closed")

    def test_the_sampler_kind_never_blocks(self) -> None:
        own = _sample(_cis_line(NOW_MS - 60_000, queued_due=1, oldest_queued_age_seconds=600.0,
                                starved=_starved("ops_status_sample", age_s=600)))
        self.assertEqual(lt.judge_cis(own, NOW_MS, own), [])

    def test_running_rows_stay_busy(self) -> None:
        running = _sample(_cis_line(NOW_MS - 60_000, running=1))
        self.assertTrue(any("not idle" in f for f in lt.judge_cis(running, NOW_MS, running)))

    def test_without_a_starved_map_the_oldest_age_decides(self) -> None:
        waiting = _sample(_cis_line(NOW_MS - 60_000, queued_due=2, oldest_queued_age_seconds=200.0))
        fresh = _sample(_cis_line(NOW_MS - 60_000, queued_due=2, oldest_queued_age_seconds=5.0))
        self.assertTrue(lt.judge_cis(waiting, NOW_MS, waiting))
        self.assertEqual(lt.judge_cis(fresh, NOW_MS, fresh), [])

    def test_unreadable_starved_fails_closed(self) -> None:
        for value in (["ai_usage_rollup"], "ai_usage_rollup", {"ai_usage_rollup": {"reason": "claimable"}},
                      {"ai_usage_rollup": {"age_s": "soon"}}, {"ai_usage_rollup": 5}):
            line = _sample(_cis_line(NOW_MS - 60_000, queued_due=1, starved=value))
            self.assertTrue(any("starved" in f for f in lt.judge_cis(line, NOW_MS, line)), value)

    def test_held_due_rows_refuse(self) -> None:
        held = _sample(_cis_line(NOW_MS - 60_000, queued_due=40, oldest_queued_age_seconds=0.0, starved={},
                                 held_kinds=["a_held_kind"]))
        joined = " | ".join(lt.judge_cis(held, NOW_MS, held))
        self.assertIn("shared.job not idle", joined)
        self.assertIn("held=a_held_kind", joined)
        self.assertIn("on two sampler lines in a row", joined)

    def test_due_rows_outside_the_starved_map_refuse(self) -> None:
        hidden = _sample(_cis_line(NOW_MS - 60_000, queued_due=40, oldest_queued_age_seconds=0.0,
                                   starved=_starved("ops_status_sample")))
        self.assertEqual(lt.unexplained_due(hidden[0], lt.DUE_GRACE_S), 39)
        self.assertTrue(any("not idle" in f for f in lt.judge_cis(hidden, NOW_MS, hidden)))

    def test_live_lines_explain_every_due_row(self) -> None:
        for line in (LIVE_0722, LIVE_0727, LIVE_0732):
            self.assertEqual(lt.unexplained_due(_sample(line)[0], lt.DUE_GRACE_S), 0)

    def test_unreadable_held_kinds_or_ready_fail_closed(self) -> None:
        odd = _sample(_cis_line(NOW_MS - 60_000, queued_due=0, held_kinds="a_held_kind"))
        self.assertTrue(any("held=(unreadable)" in f for f in lt.judge_cis(odd, NOW_MS, odd)))
        no_ready = _sample(_cis_line(NOW_MS - 60_000, queued_due=1,
                                     starved={"llm_route_watch": {"reason": "claimable", "age_s": 0}}))
        self.assertTrue(any("not idle" in f for f in lt.judge_cis(no_ready, NOW_MS, no_ready)))

    def test_grace_option_bounds(self) -> None:
        self.assertEqual(lt.check_due_grace(lt.DUE_GRACE_S), [])
        self.assertEqual(lt.check_due_grace(0), [])
        self.assertTrue(lt.check_due_grace(-1))
        self.assertTrue(lt.check_due_grace(lt.MAX_DUE_GRACE_S + 1))


class Precheck(Base):
    def test_all_green(self) -> None:
        opener = _opener()
        report = lt.precheck(self.args(), FakeAws(), NOW, opener)
        self.assertTrue(report.ok, report.failures)
        self.assertEqual(opener.seen, [f"https://api-cis.{ZONE}/auth/tenant-memberships",  # type: ignore[attr-defined]
                                       f"https://api-cis.{ZONE}/health/ready",
                                       f"https://tripplanner.{ZONE}/api/health"])
        req = opener.sent[0]  # type: ignore[attr-defined]
        self.assertEqual(req.get_method(), "GET", "the precheck reads memberships, it opens no session")
        self.assertEqual(req.get_header("Authorization"), f"Bearer {self.token.read_text()}")

    def test_live_dev_lines_pass_the_precheck(self) -> None:
        logs = dict(IDLE)
        logs["/ecs/aa-cis-dev"] = [LIVE_0722, LIVE_0727, LIVE_0732]
        report = lt.precheck(self.args(), FakeAws(logs=logs), NOW, _opener())
        self.assertTrue(report.ok, report.failures)

    def test_a_long_starved_kind_refuses_the_precheck(self) -> None:
        stuck = [_cis_line(NOW_MS - 60_000 - i * 300_000, queued_due=1, oldest_queued_age_seconds=900.0 - i * 300,
                           starved=_starved("ops_external_check", age_s=900 - i * 300)) for i in range(2)]
        logs = dict(IDLE)
        logs["/ecs/aa-cis-dev"] = stuck
        report = lt.precheck(self.args(), FakeAws(logs=logs), NOW, _opener())
        self.assertFalse(report.ok)
        self.assertTrue(any("ops_external_check" in f for f in report.failures), report.failures)

    def test_a_grace_out_of_bounds_refuses(self) -> None:
        report = lt.precheck(self.args("--due-grace-seconds", "301"), FakeAws(), NOW, _opener())
        self.assertIn("--due-grace-seconds must be between 0 and 300", report.failures)

    def test_wrong_account_and_bad_limits_refuse_before_any_guard_read(self) -> None:
        aws = FakeAws(account="999999999999")
        report = lt.precheck(self.args("--cis-rps", "5"), aws, NOW, _opener())
        self.assertFalse(report.ok)
        self.assertIn("the AWS credentials are not the expected Dev account", report.failures)
        self.assertFalse(any(c[0] == "logs" for c in aws.calls), "guards are read only after the basic checks pass")

    def test_token_mode_and_expiry(self) -> None:
        os.chmod(self.token, 0o644)
        self.assertIn("the token file must be mode 0600 (owner only)", lt.precheck(self.args(), FakeAws(), NOW,
                                                                                   _opener()).failures)
        os.chmod(self.token, 0o600)
        self.token.write_text(_jwt(NOW + 60))
        self.assertTrue(any("expires" in f for f in lt.precheck(self.args(), FakeAws(), NOW, _opener()).failures))

    def test_membership_on_the_tenant_is_required(self) -> None:
        other = json.dumps({"memberships": [{"tenant_id": OTHER_TENANT, "tenant_name": "Invented Other"}]}).encode()
        failures = lt.precheck(self.args(), FakeAws(), NOW, _opener(memberships=(200, other))).failures
        self.assertTrue(any("no Content studio membership" in f and OTHER_TENANT in f for f in failures), failures)
        failures = lt.precheck(self.args(), FakeAws(), NOW, _opener(memberships=(401, b"{}"))).failures
        self.assertTrue(any("sign in again" in f for f in failures), failures)
        failures = lt.precheck(self.args(), FakeAws(), NOW, _opener(memberships=(403, b"{}"))).failures
        self.assertTrue(any("--identity studio" in f for f in failures), failures)
        failures = lt.precheck(self.args("--tenant-id", "lt-01"), FakeAws(), NOW, _opener()).failures
        self.assertIn("--tenant-id must be the synthetic tenant's id (a UUID)", failures)

    def test_open_session_exchanges_and_writes_owner_only(self) -> None:
        opener = _opener()
        path = lt.open_session(self.args(), opener, NOW)
        self.assertEqual(path, Path(f"{self.token}.cis-session"))
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertTrue(lt.token_seconds_left(path.read_text(), NOW) > 0)
        req = opener.sent[0]  # type: ignore[attr-defined]
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(json.loads(req.data), {"tenant_id": TENANT})

    def test_open_session_refuses_a_short_or_refused_session(self) -> None:
        short = (200, json.dumps({"token": _jwt(NOW + 300)}).encode())
        with self.assertRaises(lt.Refused):
            lt.open_session(self.args(), _opener(session=short), NOW)
        with self.assertRaisesRegex(lt.Refused, "no_membership"):
            lt.open_session(self.args(), _opener(session=(403, b'{"detail": "no_membership"}')), NOW)
        self.assertFalse(Path(f"{self.token}.cis-session").exists())

    def test_run_deletes_the_session_file_even_when_k6_fails(self) -> None:
        from unittest import mock

        session = Path(f"{self.token}.cis-session")

        def fake_open(args: Any) -> Path:
            lt.write_private(session, "x.y.z")
            return session

        with mock.patch.object(lt, "precheck", return_value=lt.Report()), \
                mock.patch.object(lt, "open_session", side_effect=fake_open), \
                mock.patch.object(lt, "_run_k6", side_effect=RuntimeError("k6 crashed")):
            with self.assertRaises(RuntimeError):
                lt.run_load(self.args(), FakeAws())
        self.assertFalse(session.exists())
        with mock.patch.object(lt, "precheck", return_value=lt.Report()), \
                mock.patch.object(lt, "open_session", side_effect=lt.Refused("exchange failed")):
            self.assertEqual(lt.run_load(self.args(), FakeAws()), 2)

    def test_the_longest_run_fits_one_tenant_session(self) -> None:
        # CIS caps the tenant JWT at 15 minutes; the longest run + the wall-clock overrun + the exchange must fit.
        self.assertLessEqual(lt.token_need_s(lt.HARD_MAX_MINUTES) + lt.EXCHANGE_SLACK_S, lt.TENANT_SESSION_MAX_S)
        self.assertEqual(lt.check_limits(lt.Limits(duration_min=lt.HARD_MAX_MINUTES)), [])

    def test_busy_queue_alarm_and_unready_service_stop(self) -> None:
        logs = dict(IDLE)
        logs["/ecs/aa-booking-dev"] = []
        report = lt.precheck(self.args(), FakeAws(logs=logs, alarms=["aa-cis-dev-api-5xx"]), NOW, _opener(503))
        joined = " | ".join(report.failures)
        self.assertIn("booking.job: no Booking sampler line", joined)
        self.assertIn("CloudWatch alarm in ALARM: aa-cis-dev-api-5xx", joined)
        self.assertIn("CIS not ready (HTTP 503)", joined)

    def test_k6_env_carries_paths_not_the_token(self) -> None:
        env = lt.k6_env(self.args())
        self.assertEqual(env["LT_TP_COUNTRIES"], '["Atlantis"]')
        self.assertTrue(env["LT_TOKEN_FILE"].endswith("token.cis-session"))
        self.assertNotIn(self.token.read_text(), json.dumps(env))
        self.assertEqual(env["LT_CIS_P95_MS"], "800")

    def test_k6_script_ceilings_match_the_runner(self) -> None:
        js = lt.K6_SCRIPT.read_text(encoding="utf-8")
        self.assertIn(f"const HARD_MAX_CIS_RPS = {lt.HARD_MAX_CIS_RPS};", js)
        self.assertIn(f"const HARD_MAX_TP_RPS = {lt.HARD_MAX_TP_RPS};", js)
        self.assertIn(f"const HARD_MAX_MINUTES = {lt.HARD_MAX_MINUTES};", js)
        self.assertNotIn("resource=search", js, "search embeds a query (a paid model call)")
        self.assertNotIn("/api/trip", js, "the trip paths reach a model or write")


if __name__ == "__main__":
    unittest.main()
