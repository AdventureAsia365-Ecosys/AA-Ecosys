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
    def __init__(self, status: int) -> None:
        self.status = status

    def __enter__(self) -> "_Resp":
        return self

    def __exit__(self, *exc: Any) -> None:
        return None


def _opener(status: int = 200):
    seen: list[str] = []

    def opener(url: str, timeout: float) -> _Resp:
        seen.append(url)
        return _Resp(status)

    opener.seen = seen  # type: ignore[attr-defined]
    return opener


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.token = Path(self.tmp.name) / "token"
        self.token.write_text(_jwt(NOW + 3600))
        os.chmod(self.token, 0o600)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def args(self, *extra: str) -> argparse.Namespace:
        return lt.parse_args(["precheck", "--cis-origin", f"https://api-cis.{ZONE}", "--tp-origin",
                              f"https://tripplanner.{ZONE}", "--token-file", str(self.token), "--tp-country",
                              "Atlantis", "--expect-account", "111122223333", *extra])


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


class Precheck(Base):
    def test_all_green(self) -> None:
        opener = _opener()
        report = lt.precheck(self.args(), FakeAws(), NOW, opener)
        self.assertTrue(report.ok, report.failures)
        self.assertEqual(opener.seen, [f"https://api-cis.{ZONE}/health/ready",  # type: ignore[attr-defined]
                                       f"https://tripplanner.{ZONE}/api/health"])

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
        self.assertTrue(env["LT_TOKEN_FILE"].endswith("token"))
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
