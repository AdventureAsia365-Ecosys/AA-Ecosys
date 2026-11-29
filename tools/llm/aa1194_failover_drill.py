"""AA-1194 (S298, Well-Architected REL12): the LLM failover drill, one route family at a time. DRY RUN by default.

Route order in force (route-control versions 10 and 11, AA-1095, root ADR 0001a Note S278; model-first order):
  - Claude models: the Anthropic API, then Bedrock on acc1, then acc3;
  - GPT models: Bedrock on acc1, then acc3, then the OpenAI API (a separate "twin" catalog model reached only
    outside AWS, right behind its AWS model on the stage chain).
This script reads that order from the live registry (it names no connection key, model or account): per family it
picks one probe model, lists its hops (model@connection in the order the gateway tries them, then the OpenAI API twin)
and plans one step per hop: step k switches off the connections of hops 0..k-1 and expects hop k to answer.

The switch is the admin's own audited connection toggle (api.services.llm_connections.set_enabled, the on/off switch
of AI providers > Connections; there is no per-deployment switch, root ADR 0001a Note S278). No IAM change, no
route-control version, no catalog change.

Runs inside the CIS api container through tools/ecs/ecsx.sh (the orchestrator or the tech lead; agent lanes are
refused that wrapper):
    tools/ecs/ecsx.sh tools/llm/aa1194_failover_drill.py DRILL_ACTOR=<who-and-why, e.g. s298-aa1194-drill>
        [DRILL_CALLS=2] [DRILL_FAMILIES=anthropic,openai] [DRILL_MODELS=anthropic=<model_key>,openai=<model_key>]
        [APPLY=1]

Without APPLY=1 nothing is written and no model is called: the preconditions, the hops per family, the steps with the
connections each one switches off, the worst-case cost estimate (client.estimate_call_usd) and the ad-hoc run cap.
With APPLY=1, only when no shared.job row is queued or running and no rerun wave is open:
  per family, per step: the step's connections switched off (audited, actor DRILL_ACTOR), DRILL_CALLS tiny requests
  through LLMClient.generate (stage adhoc_aa1194, role validate, the probe model pinned with model_tier: the route
  test's prompt and token budget, api.services.llm_route_trace), each answered one written to shared.llm_call_log
  with **billed_fields(resp) (a refused one is in the ledger through the gateway's own 0 USD attempt row); then
  every connection the family touched is switched back to the state it had before the drill. A finally block
  restores again whatever is still different (also after an error or Ctrl-C), re-reads the registry and prints
  "restored: yes" or the connections that differ (exit 3).
DRILL_CALLS: 1..MAX_CALLS_PER_HOP (the issue's "at most 5 calls per hop"; also never above the route test's own
TEST_MAX_REQUESTS).
Cost: a few hundredths of a cent per call. The script holds the whole run under DRILL_MAX_USD (the issue's "total
below 0.10 USD", an argument bound like MAX_CALLS_PER_HOP): APPLY is refused when the worst-case estimate is above
the lower of DRILL_MAX_USD and the ad-hoc run cap (Platform > Settings, cis.spend.run_cap_adhoc_usd), or when any
step's model has no price (estimate_call_usd returns 0.0 for an unpriced model or a failed estimate, which would hide
its cost), and the run stops (exit 1, connections restored) before a call whose estimate would take the spend so
far past that bound. The gateway also stops the run at the ad-hoc run cap. Other tasks (api, worker) see a toggle within the connection registry's cache window (5 minutes): wait that long
after the run before starting jobs again (docs/ops/drills/llm-failover-drill.md).
Exit codes: 0 every step answered as planned (or refused where the registry already records no access), 1 a step
answered from an unexpected hop or failed, 2 refused before any write, 3 the restore left a connection changed.
"""
from __future__ import annotations

import asyncio
import os
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Optional

STAGE = "adhoc_aa1194"
ROLE = "validate"
DEFAULT_FAMILIES = ("anthropic", "openai")
DEFAULT_CALLS = 2
# The issue's probe size ("at most 5 calls per hop"): an argument bound of this one-off script, not a platform
# threshold. The platform's spend limit for the run is the ad-hoc run cap setting the gateway enforces.
MAX_CALLS_PER_HOP = 5
# The issue's cost bound for the whole drill ("total < 0.10 USD"): an argument bound of this one-off script, like
# MAX_CALLS_PER_HOP, not a platform threshold. It can only tighten the ad-hoc run cap setting, never raise it.
DRILL_MAX_USD = 0.10
TEXT_STYLES = ("converse", "anthropic_messages", "anthropic_native", "openai_chat")
NO_ACCESS = ("access_denied", "quota_exhausted")
CONNECTIONS_SQL = ("SELECT connection_key, kind, data_scope, enabled, access_state, failure_domain "
                   "FROM shared.llm_provider_connection ORDER BY connection_key")
BUSY_JOBS_SQL = "SELECT count(*) AS busy FROM shared.job WHERE status IN ('queued', 'running')"
EVIDENCE_SQL = (
    "SELECT quality_signal ->> 'family' AS family, quality_signal ->> 'step' AS step, "
    "coalesce(connection_key, account) AS hop, model, status, count(*) AS calls, sum(cost_usd) AS usd "
    "FROM shared.llm_call_log WHERE stage = 'adhoc_aa1194' AND created_at > now() - interval '1 day' "
    "GROUP BY 1, 2, 3, 4, 5 ORDER BY 1, 2, 3")


@dataclass(frozen=True)
class Hop:
    model_key: str
    connection_key: str
    no_access: bool = False          # the registry already records no access (deployment or connection)
    twin: bool = False               # the vendor-API twin of the probe model (another catalog row)

    @property
    def label(self) -> str:
        return f"{self.model_key}@{self.connection_key}"


@dataclass(frozen=True)
class Step:
    index: int
    hop: Hop
    switch_off: tuple                # connection keys switched off during this step


@dataclass
class Plan:
    family: str
    model_key: Optional[str]
    hops: list = field(default_factory=list)
    steps: list = field(default_factory=list)
    skipped: list = field(default_factory=list)       # (label, reason) of hops not drilled
    problem: Optional[str] = None


# ── pure planning (unit tested) ─────────────────────────────────────────────────────────────────────────────────────

def usable(dep: Mapping, connections: Mapping[str, Mapping]) -> bool:
    """The gateway would try this deployment: it and its connection are switched on."""
    return bool(dep.get("enabled")) and bool((connections.get(dep["connection_key"]) or {}).get("enabled"))


def no_access(dep: Mapping, connections: Mapping[str, Mapping]) -> bool:
    conn = connections.get(dep["connection_key"]) or {}
    return dep.get("access_state") in NO_ACCESS or conn.get("access_state") in NO_ACCESS


def model_hops(model_key: str, deployments: list, connections: Mapping[str, Mapping], *, twin: bool = False) -> list:
    """The usable deployments of one model in the order the gateway tries them (priority, then connection key)."""
    rows = sorted((d for d in deployments if d["model_key"] == model_key and usable(d, connections)),
                  key=lambda d: (int(d.get("priority") or 0), d["connection_key"]))
    return [Hop(model_key, d["connection_key"], no_access(d, connections), twin) for d in rows]


def chat_models(models: list, family: str) -> list:
    return [m for m in models if m.family_key == family and m.enabled and m.api_style in TEXT_STYLES]


def pick_model(family: str, models: list, deployments: list, connections: Mapping[str, Mapping],
               override: Optional[str] = None) -> Optional[str]:
    """The probe model of a family: ``override`` when given, else the enabled chat model with the most usable hops
    that do not already record a refusal, then the most usable hops, then the cheapest output price, then its key."""
    candidates = chat_models(models, family)
    if override:
        return override if any(m.model_key == override for m in candidates) else None

    def rank(m):
        hops = model_hops(m.model_key, deployments, connections)
        return (-sum(1 for h in hops if not h.no_access), -len(hops),
                m.price_out_per_mtok if m.price_out_per_mtok is not None else float("inf"), m.model_key)
    ranked = sorted((m for m in candidates if model_hops(m.model_key, deployments, connections)), key=rank)
    return ranked[0].model_key if ranked else None


def plan_family(family: str, models: list, deployments: list, connections: Mapping[str, Mapping],
                twins: Mapping[str, frozenset], override: Optional[str] = None) -> Plan:
    """Hops and steps of one family. ``twins``: model reached only outside AWS -> its AWS twins
    (``data_scope.vendor_twins``); the twin's hops come after every hop of the probe model."""
    model = pick_model(family, models, deployments, connections, override)
    if model is None:
        why = (f"model {override!r} is not an enabled chat model of family {family!r}" if override
               else f"no enabled chat model of family {family!r} with a usable deployment")
        return Plan(family, None, problem=why)
    hops = model_hops(model, deployments, connections)
    for twin in sorted(t for t, aws in twins.items() if model in aws):
        hops += model_hops(twin, deployments, connections, twin=True)
    plan = Plan(family, model, hops=hops)
    if len(hops) < 2:
        plan.problem = f"{model} has {len(hops)} usable hop(s): nothing to fail over to"
        return plan
    for d in deployments:
        if d["model_key"] == model and not usable(d, connections):
            plan.skipped.append((f"{model}@{d['connection_key']}", "switched off before the drill"))
    for k, hop in enumerate(hops):
        before = list(dict.fromkeys(h.connection_key for h in hops[:k]))
        if hop.connection_key in before:
            plan.skipped.append((hop.label, "shares its connection with an earlier hop"))
            continue
        plan.steps.append(Step(k, hop, tuple(before)))
    return plan


def to_restore(original: Mapping[str, bool], current: Mapping[str, bool]) -> dict[str, bool]:
    """Connection -> the enabled value it must get back (only the ones the drill changed)."""
    return {k: v for k, v in sorted(original.items()) if k in current and current[k] != v}


def verdict(step: Step, answered: Optional[str], error_class: Optional[str]) -> str:
    """pass: the planned hop answered; expected_refusal: refused where the registry already records no access;
    moved: another hop answered; fail: refused or failed."""
    if answered is not None:
        return "pass" if answered == step.hop.connection_key else "moved"
    return "expected_refusal" if step.hop.no_access and error_class in NO_ACCESS else "fail"


def clamp_calls(raw: Optional[str], ceiling: int) -> int:
    try:
        n = int(raw) if raw not in (None, "") else DEFAULT_CALLS
    except ValueError:
        n = DEFAULT_CALLS
    return max(1, min(n, ceiling))


def spend_bound(cap: Optional[float]) -> float:
    """The most the drill may spend: DRILL_MAX_USD, or the ad-hoc run cap when that is lower."""
    return DRILL_MAX_USD if cap is None else min(float(cap), DRILL_MAX_USD)


class DrillBudgetStop(RuntimeError):
    """The next call could take the drill's spend past its bound (spend_bound)."""


def parse_models(raw: Optional[str]) -> dict[str, str]:
    out = {}
    for part in (raw or "").split(","):
        if "=" in part:
            fam, model = (s.strip() for s in part.split("=", 1))
            if fam and model:
                out[fam] = model
    return out


# ── the run ─────────────────────────────────────────────────────────────────────────────────────────────────────────

async def _enabled(pool) -> dict[str, bool]:
    async with pool.acquire() as db:
        return {r["connection_key"]: bool(r["enabled"]) for r in await db.fetch(CONNECTIONS_SQL)}


async def _set(pool, lc, key: str, enabled: bool, actor: str, out) -> None:
    async with pool.acquire() as db:
        await lc.set_enabled(db, key, enabled=enabled, actor=actor)
    out(f"    connection {key} switched {'on' if enabled else 'off'}")


async def _restore(pool, lc, original: Mapping[str, bool], actor: str, out) -> dict[str, bool]:
    """Switch every changed connection back; returns what still differs after a fresh read."""
    for key, value in to_restore(original, await _enabled(pool)).items():
        try:
            await _set(pool, lc, key, value, actor, out)
        except Exception as e:  # noqa: BLE001 — keep restoring the others, report below
            out(f"    RESTORE FAILED for {key}: {type(e).__name__}: {str(e)[:200]}")
    return to_restore(original, await _enabled(pool))


async def _call(pool, gw, plan: Plan, step: Step, n: int, actor: str) -> dict:
    """One drill request; an answered one is written to the ledger."""
    try:
        resp = await asyncio.to_thread(gw.generate, step.hop.model_key)
    except Exception as e:  # noqa: BLE001 — the gateway already wrote its attempt rows
        if gw.is_cap_stop(e):
            raise
        return {"n": n, "answered": None, "error_class": gw.failure_class(e), "cost": 0.0,
                "error": f"{type(e).__name__}: {str(e)[:160]}"}
    answered = getattr(resp, "connection_key", None) or getattr(resp, "satellite_account", None)
    await gw.record_call_with_pool(
        pool, stage=STAGE, role=ROLE, model=resp.model_used, tokens_in=resp.input_tokens,
        tokens_out=resp.output_tokens, cost_usd=resp.cost_usd,
        quality_signal={"drill": "aa1194", "family": plan.family, "step": step.index,
                        "expected_hop": step.hop.label, "switched_off": list(step.switch_off), "actor": actor[:64]},
        stop_reason=resp.stop_reason, account=resp.satellite_account, fallback_used=resp.fallback_used,
        provider=resp.provider, **gw.billed_fields(resp))
    return {"n": n, "answered": answered, "error_class": None, "cost": float(resp.cost_usd or 0.0),
            "model": resp.model_used}


async def run(pool, *, actor: str, apply: bool, calls: int, families: tuple, overrides: Mapping[str, str],
              rc, lc, gw, waves, out: Callable[[str], Any] = print) -> int:
    """``rc`` = api.services.llm_route_control (read_world), ``lc`` = api.services.llm_connections (set_enabled),
    ``gw`` = the gateway calls (generate / estimate / record_call_with_pool / billed_fields / failure_class /
    is_cap_stop / run_cap_usd), ``waves`` = async () -> open rerun waves. Injected so the tests use fakes."""
    world = await rc.read_world(pool)
    async with pool.acquire() as db:
        conns = {r["connection_key"]: dict(r) for r in await db.fetch(CONNECTIONS_SQL)}
        busy = int((await db.fetchrow(BUSY_JOBS_SQL))["busy"])
    open_waves = await waves()
    twins = gw.vendor_twins(world.models, world.reach)
    out(f"route order mode: {world.live.get('order_mode')}; connections: "
        + ", ".join(f"{k} ({'on' if c['enabled'] else 'off'}, {c.get('access_state')})" for k, c in conns.items()))
    plans = [plan_family(f, world.models, world.deployments, conns, twins, overrides.get(f)) for f in families]
    total = 0.0
    per_call: dict[str, float] = {}            # model key -> worst-case USD of one drill request
    for p in plans:
        out(f"family {p.family}: probe model {p.model_key or '-'}")
        if p.hops:
            marks = [h.label + (" (no access on record)" if h.no_access else "") + (" (vendor twin)" if h.twin else "")
                     for h in p.hops]
            out("  hops: " + " > ".join(marks))
        for label, why in p.skipped:
            out(f"  not drilled: {label}: {why}")
        if p.problem:
            out(f"  SKIPPED: {p.problem}")
            continue
        for s in p.steps:
            one = per_call.setdefault(s.hop.model_key, float(gw.estimate(s.hop.model_key) or 0.0))
            est = one * calls
            total += est
            out(f"  step {s.index}: switch off {', '.join(s.switch_off) or '(nothing)'}; expect {s.hop.label}; "
                f"{calls} call(s), at most {est:.4f} USD" + ("" if one > 0 else " (UNPRICED: no estimate)"))
    drillable = [p for p in plans if not p.problem and p.steps]
    unpriced = sorted({s.hop.model_key for p in drillable for s in p.steps if per_call[s.hop.model_key] <= 0})
    cap = gw.run_cap_usd()
    bound = spend_bound(cap)
    out(f"estimate: at most {total:.4f} USD for {sum(len(p.steps) for p in drillable) * calls} call(s); ad-hoc run "
        f"cap {('%.2f USD' % cap) if cap is not None else 'not set'} (cis.spend.run_cap_adhoc_usd); drill bound "
        f"{bound:.2f} USD")
    out(f"preconditions: shared.job queued or running = {busy}; open rerun waves = {len(open_waves)}")
    if not drillable:
        out("REFUSED: no family can be drilled")
        return 2
    if not apply:
        out("DRY RUN: nothing switched, no model called. Run again with APPLY=1 when the job tables are idle.")
        return 0
    if busy or open_waves:
        out("REFUSED: a job is queued or running, or a rerun wave is open; nothing switched")
        return 2
    if unpriced:
        out(f"REFUSED: no cost estimate for {', '.join(unpriced)} (unpriced model or failed estimate); nothing "
            "switched")
        return 2
    if total > bound:
        out(f"REFUSED: the estimate is above the drill bound of {bound:.2f} USD (the lower of {DRILL_MAX_USD:.2f} USD "
            "and the ad-hoc run cap); nothing switched")
        return 2

    original = await _enabled(pool)
    results: list[tuple[Plan, Step, list]] = []
    stopped = None
    try:
        for p in drillable:
            out(f"family {p.family}:")
            try:
                for s in p.steps:
                    for key in s.switch_off:
                        if (await _enabled(pool)).get(key):
                            await _set(pool, lc, key, False, actor, out)
                    rows = []
                    for n in range(1, calls + 1):
                        spent = sum(r["cost"] for _, _, done in results for r in done) + sum(r["cost"] for r in rows)
                        if spent + per_call[s.hop.model_key] > bound:
                            if rows:
                                results.append((p, s, rows))
                            raise DrillBudgetStop(f"spent {spent:.6f} USD; the next call (at most "
                                                  f"{per_call[s.hop.model_key]:.6f} USD) would pass the drill "
                                                  f"bound of {bound:.2f} USD")
                        rows.append(await _call(pool, gw, p, s, n, actor))
                    results.append((p, s, rows))
                    out(f"  step {s.index} ({s.hop.label}): " + "; ".join(
                        f"#{r['n']} {r['answered'] or 'refused ' + str(r['error_class'])}" for r in rows))
            finally:
                left = await _restore(pool, lc, original, actor, out)
                if left:
                    out(f"  RESTORE INCOMPLETE after family {p.family}: {left}")
    except Exception as e:  # noqa: BLE001 — a cap stop or an unexpected failure ends the drill, restore below
        stopped = f"{type(e).__name__}: {str(e)[:200]}"
        out(f"STOPPED: {stopped}")
    finally:
        left = await _restore(pool, lc, original, actor, out)
        out("restored: yes (every connection is back to its state before the drill)" if not left
            else f"restored: NO, still different: {left}")
    if left:
        return 3

    worst = 0
    out("summary (family, step, expected hop, verdict per call, cost):")
    for p, s, rows in results:
        verdicts = [verdict(s, r["answered"], r["error_class"]) for r in rows]
        if any(v in ("fail", "moved") for v in verdicts):
            worst = 1
        out(f"  {p.family} step {s.index} {s.hop.label}: {', '.join(verdicts)}; "
            f"{sum(r['cost'] for r in rows):.6f} USD")
    out(f"spent: {sum(r['cost'] for _, _, rows in results for r in rows):.6f} USD (answered calls; refusals 0 USD)")
    out("evidence query (shared.llm_call_log, the drill stage, last 24 h):")
    out("  " + EVIDENCE_SQL)
    if stopped:
        return 1
    return worst


def _gateway():
    """The real gateway calls (CIS modules, imported inside the container)."""
    from api.services.llm_route_trace import TEST_MAX_TOKENS, TEST_SYSTEM_PROMPT, TEST_USER_PROMPT
    from shared.llm_client import breaker, caps_settings, data_scope
    from shared.llm_client.call_log import billed_fields as _billed_fields
    from shared.llm_client.call_log import record_call_with_pool as _record_call_with_pool
    from shared.llm_client.client import LLMClient, estimate_call_usd
    from shared.llm_client.models import LLMRequest
    from shared.cost_guard import BudgetExceeded

    def request(model_key: str) -> LLMRequest:
        return LLMRequest(system_prompt=TEST_SYSTEM_PROMPT, user_prompt=TEST_USER_PROMPT, max_tokens=TEST_MAX_TOKENS,
                          temperature=0.0, stage=STAGE, model_tier=model_key, role=ROLE)

    class Gw:
        @staticmethod
        def generate(model_key: str):
            return LLMClient().generate(request(model_key))

        @staticmethod
        def estimate(model_key: str) -> float:
            return estimate_call_usd(request(model_key), model_key)

        failure_class = staticmethod(breaker.failure_class)
        # aliases: a class body cannot read an enclosing function's local of the same name it assigns
        billed_fields = staticmethod(_billed_fields)
        record_call_with_pool = staticmethod(_record_call_with_pool)
        vendor_twins = staticmethod(data_scope.vendor_twins)

        @staticmethod
        def is_cap_stop(exc: BaseException) -> bool:
            return isinstance(exc, BudgetExceeded)      # the ad-hoc run cap or a central budget refused the call

        @staticmethod
        def run_cap_usd() -> Optional[float]:
            return caps_settings.run_cap_usd("adhoc")

    return Gw


async def main() -> int:
    actor = os.environ.get("DRILL_ACTOR", "").strip()
    if not actor:
        sys.exit("DRILL_ACTOR=<who-and-why> is required (the audit actor of every connection switch)")
    sys.path.insert(0, "/app")
    import asyncpg

    from api.services import llm_connections, llm_route_control
    from api.services.llm_route_trace import TEST_MAX_REQUESTS
    from services.quality import edit_gate

    families = tuple(f.strip() for f in (os.environ.get("DRILL_FAMILIES") or ",".join(DEFAULT_FAMILIES)).split(",")
                     if f.strip())
    pool = await asyncpg.create_pool(os.environ["DATABASE_URL"], ssl="require", min_size=1, max_size=3)
    try:
        return await run(pool, actor=actor, apply=os.environ.get("APPLY") == "1",
                         calls=clamp_calls(os.environ.get("DRILL_CALLS"), min(MAX_CALLS_PER_HOP, TEST_MAX_REQUESTS)),
                         families=families, overrides=parse_models(os.environ.get("DRILL_MODELS")),
                         rc=llm_route_control, lc=llm_connections, gw=_gateway(),
                         waves=lambda: edit_gate.read_open_waves(pool))
    finally:
        await pool.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
