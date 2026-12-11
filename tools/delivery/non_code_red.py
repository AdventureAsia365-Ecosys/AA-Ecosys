"""AA-1273 — the non-code red rate of each app's deploy workflows (the flaky budget), from the delivery event store.

A deploy run that goes red for no reason in the change (a test that fails at random, a runner lost, a registry or
cloud login that timed out) costs a triage and hides the real reds: the S300 audit measured 18.4 % red on Partner
Deploy Web Dev and 15.9 % on TripPlanner's. The target is under `non_code_red_target` (apps.json; 5 % at the start).

Population: the runs of the app's deploy workflows on its default branch started by a deploy trigger (apps.json
`deploy_triggers`), finished (cancelled and skipped runs left out) and ended in the last `non_code_red_days` (30)
days, every attempt. A run is **red** when its result or a job of any attempt is red. A red run is **non-code** when:

  rerun_green  its newest attempt passed after an earlier attempt failed (re-run green on the same commit);
  later_green  a later run of the same workflow on the same commit passed (redeployed green, nothing changed);
  infra_step   each red job failed in a known infrastructure step: the job name matches `infra_jobs`, the first
               failed step matches `infra_steps` (apps.json, regular expressions), or no step failed at all (the
               runner was lost). A verdict job (`verdict_jobs`, e.g. "Deploy Web Dev result") is ignored while another
               job of the run is red: it only repeats that job's colour.

Every other red run is **code** (a cause in the change, or not explained). Rate = non-code red runs / runs whose jobs
were read (`n`); runs whose jobs were not read yet are counted apart (`unread`), never guessed. The first failed step
of a job is stored by the collector since AA-1273 (`aa.failed_step`); older job events carry none, so `infra_step`
grows as the store renews (the re-run and later-run signals need no step).

This module is collector-only (tools/delivery/delivery_metrics.py adds the block per app after the summary): the
engine that AA-CIS-App byte-copies (delivery_engine.py) is unchanged, so custom ranges keep working. Stdlib only.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from typing import Any, Optional

from delivery_engine import RED, Store, iso, ts

CAUSES = ("rerun_green", "later_green", "infra_step")


def _a(e: dict, k: str) -> Any:
    return e["attributes"].get(k)


def _compiled(patterns: Optional[list]) -> list[re.Pattern]:
    return [re.compile(p) for p in patterns or []]


def red_jobs(jobs: list[dict], verdict: list[re.Pattern]) -> list[dict]:
    """The red jobs of every attempt; a verdict job counts only when it is the only red job."""
    red = [j for j in jobs if _a(j, "cicd.pipeline.task.run.result") in RED]
    own = [j for j in red if not any(p.search(_a(j, "cicd.pipeline.task.name") or "") for p in verdict)]
    return own or red


def infra_failure(job: dict, steps: list[re.Pattern], job_names: list[re.Pattern]) -> bool:
    name = _a(job, "cicd.pipeline.task.name") or ""
    if any(p.search(name) for p in job_names):
        return True
    if "aa.failed_step" not in job["attributes"]:
        return False  # collected before AA-1273: the failed step is unknown
    step = _a(job, "aa.failed_step")
    if step == "":
        return True  # the job failed and no step did: the runner was lost
    return bool(step) and any(p.search(step) for p in steps)


def classify(run: dict, jobs: list[dict], later_green: bool, cfg: dict) -> str:
    """green | code | rerun_green | later_green | infra_step for one finished run with its jobs (all attempts)."""
    result = _a(run, "cicd.pipeline.result")
    newest = _a(run, "aa.run_attempt") or 1
    red = red_jobs(jobs, _compiled(cfg.get("verdict_jobs")))
    if result not in RED and not red:
        return "green"
    if result == "success":
        if any((_a(j, "aa.run_attempt") or 1) < newest for j in red):
            return "rerun_green"
        return "green"  # a red job of the newest attempt with a green run: continue-on-error, not a red run
    if later_green:
        return "later_green"
    steps, names = _compiled(cfg.get("infra_steps")), _compiled(cfg.get("infra_jobs"))
    if red and all(infra_failure(j, steps, names) for j in red):
        return "infra_step"
    return "code"


def app_block(cfg: dict, app: dict, store: Store, now: datetime, complete_since: Optional[str] = None) -> dict:
    days = int(cfg.get("non_code_red_days") or 30)
    a = now - timedelta(days=days)
    if complete_since:
        a = max(a, ts(f"{complete_since}T00:00:00Z") or a)
    repo = app["repo"]
    runs = [
        r
        for r in store.of("cicd.pipeline.run", repo)
        if _a(r, "aa.workflow.file") in app["deploy_workflows"]
        and _a(r, "vcs.ref.head.name") == app["default_branch"]
        and _a(r, "aa.trigger") in cfg["deploy_triggers"]
        and _a(r, "cicd.pipeline.run.state") == "finalizing"
        and _a(r, "cicd.pipeline.result") not in (None, "cancellation", "skip")
    ]
    read = {_a(m, "cicd.pipeline.run.id") for m in store.of("aa.jobs.read", repo)}
    jobs_by_run: dict[Any, list[dict]] = {}
    for j in store.of("cicd.pipeline.task.run", repo):
        jobs_by_run.setdefault(_a(j, "cicd.pipeline.run.id"), []).append(j)
    green_at: dict[tuple, list[datetime]] = {}
    for r in runs:
        if _a(r, "cicd.pipeline.result") == "success" and ts(_a(r, "start_time")):
            key = (_a(r, "aa.workflow.file"), _a(r, "vcs.ref.head.revision"))
            green_at.setdefault(key, []).append(ts(_a(r, "start_time")))
    counts = {"green": 0, "code": 0, **{c: 0 for c in CAUSES}}
    unread = 0
    per_wf: dict[str, dict] = {}
    recent: list[dict] = []
    for r in runs:
        end = ts(_a(r, "end_time"))
        if not end or not (a <= end <= now):
            continue
        rid = _a(r, "cicd.pipeline.run.id")
        if rid not in read and rid not in jobs_by_run:
            unread += 1
            continue
        start = ts(_a(r, "start_time"))
        key = (_a(r, "aa.workflow.file"), _a(r, "vcs.ref.head.revision"))
        later = any(start and g > start for g in green_at.get(key, ()))
        kind = classify(r, jobs_by_run.get(rid, []), later, cfg)
        counts[kind] += 1
        w = per_wf.setdefault(
            _a(r, "cicd.pipeline.name"), {"workflow": _a(r, "cicd.pipeline.name"), "runs": 0, "red": 0, "non_code": 0}
        )
        w["runs"] += 1
        w["red"] += kind != "green"
        w["non_code"] += kind in CAUSES
        if kind in CAUSES:
            recent.append({"at": iso(end), "workflow": _a(r, "cicd.pipeline.name"), "cause": kind,
                           "sha": _a(r, "vcs.ref.head.revision"), "url": _a(r, "cicd.pipeline.run.url.full")})
    n = sum(counts.values())
    non_code = sum(counts[c] for c in CAUSES)
    target = cfg.get("non_code_red_target")
    value = round(non_code / n, 4) if n else None
    for w in per_wf.values():
        w["value"] = round(w["non_code"] / w["runs"], 4) if w["runs"] else None
    recent.sort(key=lambda x: x["at"] or "", reverse=True)
    return {
        "days": days,
        "from": iso(a),
        "to": iso(now),
        "n": n,
        "unread": unread,
        "green": counts["green"],
        "red": n - counts["green"],
        "non_code": non_code,
        "code": counts["code"],
        "by_cause": {c: counts[c] for c in CAUSES},
        "value": value,
        "red_rate": round((n - counts["green"]) / n, 4) if n else None,
        "target": target,
        "met": None if value is None or target is None else value < target,
        "workflows": sorted(per_wf.values(), key=lambda w: w["workflow"] or ""),
        "recent": recent[: cfg.get("list_cap", 30)],
    }


def add_to_summary(cfg: dict, store: Store, now: datetime, summary: dict) -> None:
    """Adds `non_code_red` to each app of the summary (format 1: a new key only) and its definition."""
    by_id = {a["id"]: a for a in cfg["apps"]}
    for s in summary["apps"]:
        app = by_id.get(s["id"])
        if app:
            s["non_code_red"] = app_block(cfg, app, store, now, s.get("complete_since"))
    summary.setdefault("definitions", {})["non_code_red"] = {
        "days": int(cfg.get("non_code_red_days") or 30),
        "target": cfg.get("non_code_red_target"),
        "causes": list(CAUSES),
        "guide": "docs/guides/delivery-metrics.md#non-code-red-rate-flaky-budget",
    }


def markdown(summary: dict) -> str:
    """The run-summary table of the Delivery metrics workflow."""
    d = (summary.get("definitions") or {}).get("non_code_red") or {}
    target = d.get("target")
    goal = f"target under {target * 100:g} %" if isinstance(target, (int, float)) else "no target set"
    lines = [
        f"### Non-code red rate of the deploy workflows (last {d.get('days', '?')} days, {goal})",
        "",
        "| App | Deploy runs | Red | Non-code red | Rate | Re-run green | Later run green | Infra step | Unread |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for a in summary.get("apps", []):
        b = a.get("non_code_red")
        if not b:
            continue
        rate = "-" if b["value"] is None else f"{b['value'] * 100:.1f} %"
        if b["met"] is False:
            rate += " (over target)"
        c = b["by_cause"]
        lines.append(
            f"| {a['name']} | {b['n']} | {b['red']} | {b['non_code']} | {rate} | {c['rerun_green']} | "
            f"{c['later_green']} | {c['infra_step']} | {b['unread']} |"
        )
    return "\n".join(lines) + "\n"
