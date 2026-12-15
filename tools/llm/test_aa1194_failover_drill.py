"""Tests for aa1194_failover_drill.py (AA-1194, S298). Fakes for the CIS modules, the pool and the gateway; invented
model and connection keys, no DB, no model call.

Run: python3 -m unittest discover -s tools/llm -p 'test_*.py'
"""

from __future__ import annotations

import asyncio
import sys
import types
import unittest
from unittest import mock

import aa1194_failover_drill as fd


def _model(key, family, price, api_style="converse", enabled=True):
    return types.SimpleNamespace(model_key=key, family_key=family, enabled=enabled, api_style=api_style,
                                 price_out_per_mtok=price)


MODELS = [
    _model("claude-alpha", "anthropic", 15.0),
    _model("claude-mini", "anthropic", 5.0),
    _model("gpt-zeta", "openai", 8.0),
    _model("gpt-zeta-vendor", "openai", 8.0, api_style="openai_chat"),
    _model("embed-one", "cohere", 0.1, api_style="embed"),
]
# claude-alpha: vendor API > lead Bedrock > blocked Bedrock; gpt-zeta: lead > blocked, then its vendor twin
DEPLOYMENTS = [
    {"model_key": "claude-alpha", "connection_key": "vendor-a", "priority": 10, "enabled": True, "access_state": "ok"},
    {"model_key": "claude-alpha", "connection_key": "lead-aws", "priority": 20, "enabled": True, "access_state": "ok"},
    {"model_key": "claude-alpha", "connection_key": "spare-aws", "priority": 30, "enabled": True,
     "access_state": "access_denied"},
    {"model_key": "claude-mini", "connection_key": "lead-aws", "priority": 20, "enabled": True, "access_state": "ok"},
    {"model_key": "gpt-zeta", "connection_key": "lead-aws", "priority": 10, "enabled": True, "access_state": "ok"},
    {"model_key": "gpt-zeta", "connection_key": "spare-aws", "priority": 20, "enabled": True,
     "access_state": "access_denied"},
    {"model_key": "gpt-zeta-vendor", "connection_key": "vendor-o", "priority": 10, "enabled": True,
     "access_state": "ok"},
    {"model_key": "embed-one", "connection_key": "native-aws", "priority": 10, "enabled": True, "access_state": "ok"},
]
TWINS = {"gpt-zeta-vendor": frozenset({"gpt-zeta"})}


def _conns():
    return {
        "vendor-a": {"connection_key": "vendor-a", "kind": "anthropic", "data_scope": "vendor_direct", "enabled": True,
                     "access_state": "ok", "failure_domain": "vendor-a"},
        "lead-aws": {"connection_key": "lead-aws", "kind": "bedrock", "data_scope": "aws_only", "enabled": True,
                     "access_state": "ok", "failure_domain": "aws:lead"},
        "spare-aws": {"connection_key": "spare-aws", "kind": "bedrock", "data_scope": "aws_only", "enabled": True,
                      "access_state": "ok", "failure_domain": "aws:spare"},
        "vendor-o": {"connection_key": "vendor-o", "kind": "openai", "data_scope": "vendor_direct", "enabled": True,
                     "access_state": "ok", "failure_domain": "vendor-o"},
        "native-aws": {"connection_key": "native-aws", "kind": "bedrock", "data_scope": "aws_only", "enabled": False,
                       "access_state": "ok", "failure_domain": "aws:native"},
    }


class _Db:
    def __init__(self, state):
        self.state = state

    async def fetch(self, sql, *args):
        assert sql == fd.CONNECTIONS_SQL
        return [dict(v) for _, v in sorted(self.state.conns.items())]

    async def fetchrow(self, sql, *args):
        assert sql == fd.BUSY_JOBS_SQL
        return {"busy": self.state.busy}


class _Pool:
    def __init__(self, busy=0):
        self.conns = _conns()
        self.busy = busy
        self.db = _Db(self)

    def acquire(self):
        pool = self

        class _Ctx:
            async def __aenter__(self):
                return pool.db

            async def __aexit__(self, *exc):
                return False
        return _Ctx()


class _Lc:
    def __init__(self, pool, refuse_on=()):
        self.pool, self.calls, self.refuse_on = pool, [], set(refuse_on)

    async def set_enabled(self, db, key, *, enabled, actor):
        self.calls.append((key, enabled, actor))
        if enabled and key in self.refuse_on:
            raise ValueError("refused for the test")
        self.pool.conns[key]["enabled"] = enabled


class _Rc:
    async def read_world(self, pool):
        return types.SimpleNamespace(models=MODELS, deployments=DEPLOYMENTS, reach={},
                                     live={"order_mode": "model_first"})


class _Denied(RuntimeError):
    pass


class _CapStop(RuntimeError):
    pass


class _Gw:
    """The gateway's model-first walk over the fake registry: the first enabled deployment on an enabled connection
    answers, a deployment with no access refuses (access_denied, no other hop of the model is tried after it)."""

    def __init__(self, pool, cap=1.0, cap_after=None, moved=None, estimates=None, cost=0.0001):
        self.pool, self.cap, self.cap_after, self.moved = pool, cap, cap_after, moved or {}
        self.estimates, self.cost = estimates or {}, cost
        self.records, self.generated = [], []

    def generate(self, model_key):
        if self.cap_after is not None and len(self.generated) >= self.cap_after:
            raise _CapStop("ad-hoc run cap reached")
        self.generated.append(model_key)
        for d in fd.model_hops(model_key, DEPLOYMENTS, self.pool.conns):
            if d.no_access:
                raise _Denied("access denied for the account")
            conn = self.moved.get(d.connection_key, d.connection_key)
            return types.SimpleNamespace(model_used=model_key, input_tokens=20, output_tokens=2, cost_usd=self.cost,
                                         stop_reason="end_turn", satellite_account=None, fallback_used=False,
                                         provider="fake", connection_key=conn)
        raise RuntimeError("no usable deployment")

    def estimate(self, model_key):
        return self.estimates.get(model_key, 0.0005)

    @staticmethod
    def failure_class(exc):
        return "access_denied" if isinstance(exc, _Denied) else "other"

    @staticmethod
    def billed_fields(resp):
        return {"connection_key": resp.connection_key, "pricing_mode": "catalog"}

    async def record_call_with_pool(self, pool, **kw):
        self.records.append(kw)

    @staticmethod
    def vendor_twins(models, reach):
        return TWINS

    @staticmethod
    def is_cap_stop(exc):
        return isinstance(exc, _CapStop)

    def run_cap_usd(self):
        return self.cap


def _run(*, apply=False, busy=0, waves=(), calls=2, families=("anthropic", "openai"), overrides=None, cap=1.0,
         cap_after=None, refuse_on=(), moved=None, estimates=None, cost=0.0001):
    pool = _Pool(busy=busy)
    gw = _Gw(pool, cap=cap, cap_after=cap_after, moved=moved, estimates=estimates, cost=cost)
    lc, lines = _Lc(pool, refuse_on), []

    async def _waves():
        return list(waves)
    code = asyncio.run(fd.run(pool, actor="s298-test", apply=apply, calls=calls, families=families,
                              overrides=overrides or {}, rc=_Rc(), lc=lc, gw=gw, waves=_waves, out=lines.append))
    return code, pool, lc, gw, "\n".join(lines)


class PlanTests(unittest.TestCase):
    def test_claude_hops_follow_the_provider_order_and_flag_the_blocked_account(self):
        plan = fd.plan_family("anthropic", MODELS, DEPLOYMENTS, _conns(), TWINS)
        self.assertEqual(plan.model_key, "claude-alpha")
        self.assertEqual([h.label for h in plan.hops],
                         ["claude-alpha@vendor-a", "claude-alpha@lead-aws", "claude-alpha@spare-aws"])
        self.assertEqual([h.no_access for h in plan.hops], [False, False, True])
        self.assertEqual([s.switch_off for s in plan.steps], [(), ("vendor-a",), ("vendor-a", "lead-aws")])

    def test_the_gpt_route_ends_on_its_vendor_twin(self):
        plan = fd.plan_family("openai", MODELS, DEPLOYMENTS, _conns(), TWINS)
        self.assertEqual(plan.model_key, "gpt-zeta")
        self.assertEqual([h.label for h in plan.hops],
                         ["gpt-zeta@lead-aws", "gpt-zeta@spare-aws", "gpt-zeta-vendor@vendor-o"])
        self.assertTrue(plan.hops[-1].twin)
        self.assertEqual(plan.steps[-1].switch_off, ("lead-aws", "spare-aws"))

    def test_a_switched_off_connection_is_not_a_hop(self):
        conns = _conns()
        conns["vendor-a"]["enabled"] = False
        plan = fd.plan_family("anthropic", MODELS, DEPLOYMENTS, conns, TWINS)
        self.assertEqual([h.connection_key for h in plan.hops], ["lead-aws", "spare-aws"])
        self.assertIn(("claude-alpha@vendor-a", "switched off before the drill"), plan.skipped)

    def test_an_override_must_be_an_enabled_chat_model_of_the_family(self):
        self.assertEqual(fd.pick_model("anthropic", MODELS, DEPLOYMENTS, _conns(), "claude-mini"), "claude-mini")
        self.assertIsNone(fd.pick_model("anthropic", MODELS, DEPLOYMENTS, _conns(), "gpt-zeta"))
        plan = fd.plan_family("anthropic", MODELS, DEPLOYMENTS, _conns(), TWINS, "claude-mini")
        self.assertIn("nothing to fail over to", plan.problem)

    def test_an_unknown_family_has_no_plan(self):
        self.assertIn("no enabled chat model", fd.plan_family("mistral", MODELS, DEPLOYMENTS, _conns(), TWINS).problem)

    def test_verdicts(self):
        step = fd.Step(1, fd.Hop("m", "b"), ("a",))
        blocked = fd.Step(2, fd.Hop("m", "c", no_access=True), ("a", "b"))
        self.assertEqual(fd.verdict(step, "b", None), "pass")
        self.assertEqual(fd.verdict(step, "c", None), "moved")
        self.assertEqual(fd.verdict(step, None, "access_denied"), "fail")
        self.assertEqual(fd.verdict(blocked, None, "access_denied"), "expected_refusal")
        self.assertEqual(fd.verdict(blocked, None, "timeout"), "fail")

    def test_argument_parsing(self):
        self.assertEqual(fd.clamp_calls(None, 5), fd.DEFAULT_CALLS)
        self.assertEqual(fd.clamp_calls("9", 5), 5)
        self.assertEqual(fd.clamp_calls("0", 5), 1)
        self.assertEqual(fd.clamp_calls("x", 5), fd.DEFAULT_CALLS)
        self.assertEqual(fd.parse_models("anthropic=claude-mini, openai = gpt-zeta,bad"),
                         {"anthropic": "claude-mini", "openai": "gpt-zeta"})
        self.assertEqual(fd.to_restore({"a": True, "b": False}, {"a": False, "b": False}), {"a": True})

    def test_the_spend_bound_is_the_lower_of_the_drill_bound_and_the_run_cap(self):
        self.assertEqual(fd.spend_bound(None), fd.DRILL_MAX_USD)
        self.assertEqual(fd.spend_bound(5.0), fd.DRILL_MAX_USD)
        self.assertEqual(fd.spend_bound(0.02), 0.02)


class DryRunTests(unittest.TestCase):
    def test_dry_run_prints_the_plan_and_switches_nothing(self):
        code, pool, lc, gw, text = _run()
        self.assertEqual(code, 0)
        self.assertEqual((lc.calls, gw.generated, gw.records), ([], [], []))
        self.assertIn("hops: claude-alpha@vendor-a > claude-alpha@lead-aws > claude-alpha@spare-aws "
                      "(no access on record)", text)
        self.assertIn("step 2: switch off lead-aws, spare-aws; expect gpt-zeta-vendor@vendor-o", text)
        self.assertIn("estimate: at most 0.0060 USD for 12 call(s)", text)
        self.assertIn("drill bound 0.10 USD", text)
        self.assertIn("DRY RUN", text)

    def test_dry_run_reports_busy_jobs_without_refusing(self):
        code, pool, lc, gw, text = _run(busy=3)
        self.assertEqual(code, 0)
        self.assertIn("shared.job queued or running = 3", text)


class ApplyTests(unittest.TestCase):
    def test_apply_is_refused_while_jobs_run_a_wave_is_open_or_the_cap_is_too_low(self):
        for kw in ({"busy": 1}, {"waves": [{"id": "w"}]}, {"cap": 0.001}):
            code, pool, lc, gw, text = _run(apply=True, **kw)
            self.assertEqual((code, lc.calls, gw.generated), (2, [], []), kw)
            self.assertIn("REFUSED", text)

    def test_apply_is_refused_when_a_step_model_has_no_price(self):
        # estimate_call_usd returns 0.0 for an unpriced model or a failed estimate: that must not read as free
        code, pool, lc, gw, text = _run(apply=True, estimates={"gpt-zeta-vendor": 0.0})
        self.assertEqual((code, lc.calls, gw.generated), (2, [], []))
        self.assertIn("UNPRICED", text)
        self.assertIn("REFUSED: no cost estimate for gpt-zeta-vendor", text)

    def test_apply_is_refused_above_the_drill_bound_even_with_a_high_or_unset_run_cap(self):
        # 12 calls at 0.01 USD = 0.12 USD > 0.10 USD
        for cap in (5.0, None):
            code, pool, lc, gw, text = _run(apply=True, cap=cap, estimates={
                "claude-alpha": 0.01, "gpt-zeta": 0.01, "gpt-zeta-vendor": 0.01})
            self.assertEqual((code, lc.calls, gw.generated), (2, [], []), cap)
            self.assertIn("REFUSED: the estimate is above the drill bound of 0.10 USD", text)

    def test_the_run_stops_before_a_call_that_would_pass_the_drill_bound(self):
        # the estimate fits (12 x 0.0005 USD) but the answers cost more: stop once the next call could pass 0.10 USD
        code, pool, lc, gw, text = _run(apply=True, cost=0.04)
        self.assertEqual(code, 1, text)
        self.assertIn("STOPPED: DrillBudgetStop", text)
        self.assertEqual(gw.generated, ["claude-alpha"] * 3)     # 0.08 + 0.0005 fits, 0.12 + 0.0005 does not
        self.assertIn("restored: yes", text)
        self.assertEqual(pool.conns, _conns())

    def test_apply_walks_every_hop_logs_each_answer_and_restores_every_connection(self):
        code, pool, lc, gw, text = _run(apply=True)
        self.assertEqual(code, 0, text)
        self.assertEqual(pool.conns, _conns())
        self.assertIn("restored: yes", text)
        # anthropic: off vendor-a, then lead-aws, restore; openai: off lead-aws, then spare-aws, restore
        self.assertEqual(lc.calls, [
            ("vendor-a", False, "s298-test"), ("lead-aws", False, "s298-test"),
            ("lead-aws", True, "s298-test"), ("vendor-a", True, "s298-test"),
            ("lead-aws", False, "s298-test"), ("spare-aws", False, "s298-test"),
            ("lead-aws", True, "s298-test"), ("spare-aws", True, "s298-test")])
        self.assertEqual(len(gw.records), 8)            # 12 calls, the 4 to the blocked account refused at 0 USD
        rec = gw.records[0]
        self.assertEqual((rec["stage"], rec["role"], rec["pricing_mode"]), ("adhoc_aa1194", "validate", "catalog"))
        self.assertEqual(rec["quality_signal"]["expected_hop"], "claude-alpha@vendor-a")
        self.assertIn("anthropic step 2 claude-alpha@spare-aws: expected_refusal, expected_refusal", text)
        self.assertIn("openai step 2 gpt-zeta-vendor@vendor-o: pass, pass", text)
        self.assertIn(fd.EVIDENCE_SQL, text)

    def test_an_answer_from_another_hop_is_flagged(self):
        code, pool, lc, gw, text = _run(apply=True, families=("anthropic",), moved={"lead-aws": "elsewhere"})
        self.assertEqual(code, 1)
        self.assertIn("claude-alpha@lead-aws: moved, moved", text)
        self.assertEqual(pool.conns, _conns())

    def test_a_cap_stop_ends_the_drill_and_still_restores(self):
        code, pool, lc, gw, text = _run(apply=True, cap_after=3)
        self.assertEqual(code, 1)
        self.assertIn("STOPPED", text)
        self.assertIn("restored: yes", text)
        self.assertEqual(pool.conns, _conns())
        self.assertEqual(gw.generated, ["claude-alpha"] * 3)

    def test_a_failed_restore_exits_3_and_names_the_connection(self):
        code, pool, lc, gw, text = _run(apply=True, families=("anthropic",), refuse_on=("vendor-a",))
        self.assertEqual(code, 3)
        self.assertIn("RESTORE FAILED for vendor-a", text)
        self.assertIn("restored: NO, still different: {'vendor-a': True}", text)


class GatewayFactoryTest(unittest.TestCase):
    """S313 lesson 321 (AA-1425): _gateway() builds a class from the CIS modules. In S298 `x = staticmethod(x)` in that
    class body raised NameError at the first live run (a class body cannot read an enclosing function's local of the same
    name it assigns), and no test called the factory. The modules are stubs: names only, no CIS code, no call."""

    def stubs(self) -> dict[str, types.ModuleType]:
        def module(name: str, **attrs) -> types.ModuleType:
            m = types.ModuleType(name)
            m.__dict__.update(attrs)
            return m

        class Client:
            def generate(self, request):
                return ("generated", request.model_tier)

        class Request(types.SimpleNamespace):
            pass

        breaker = module("shared.llm_client.breaker", failure_class=lambda e: "throttled")
        caps = module("shared.llm_client.caps_settings", run_cap_usd=lambda kind: 1.5 if kind == "adhoc" else None)
        scope = module("shared.llm_client.data_scope", vendor_twins=lambda key: {"twin-of": key})
        mods = {
            "api": module("api"), "api.services": module("api.services"),
            "api.services.llm_route_trace": module("api.services.llm_route_trace", TEST_MAX_TOKENS=8,
                                                   TEST_SYSTEM_PROMPT="s", TEST_USER_PROMPT="u"),
            "shared": module("shared"),
            "shared.cost_guard": module("shared.cost_guard", BudgetExceeded=type("BudgetExceeded", (Exception,), {})),
            "shared.llm_client": module("shared.llm_client", breaker=breaker, caps_settings=caps, data_scope=scope),
            "shared.llm_client.breaker": breaker, "shared.llm_client.caps_settings": caps,
            "shared.llm_client.data_scope": scope,
            "shared.llm_client.call_log": module("shared.llm_client.call_log", billed_fields=lambda r: {"billed": r},
                                                 record_call_with_pool=lambda pool, **kw: ("recorded", kw)),
            "shared.llm_client.client": module("shared.llm_client.client", LLMClient=Client,
                                               estimate_call_usd=lambda req, key: 0.25),
            "shared.llm_client.models": module("shared.llm_client.models", LLMRequest=Request),
        }
        return mods

    def test_the_gateway_class_builds_and_forwards(self):
        mods = self.stubs()
        with mock.patch.dict(sys.modules, mods):
            gw = fd._gateway()
            self.assertEqual(gw.billed_fields("reply"), {"billed": "reply"})
            self.assertEqual(gw.failure_class(ValueError()), "throttled")
            self.assertEqual(gw.record_call_with_pool(None, stage="x"), ("recorded", {"stage": "x"}))
            self.assertEqual(gw.vendor_twins("m"), {"twin-of": "m"})
            self.assertEqual(gw.generate("claude-alpha"), ("generated", "claude-alpha"))
            self.assertEqual(gw.estimate("claude-alpha"), 0.25)
            self.assertEqual(gw.run_cap_usd(), 1.5)
            self.assertTrue(gw.is_cap_stop(mods["shared.cost_guard"].BudgetExceeded()))
            self.assertFalse(gw.is_cap_stop(ValueError()))


if __name__ == "__main__":
    unittest.main()
