---
id: OPS-03-llm-failover-2026-11-29
title: LLM failover drill, first agent-run (2026-11-29)
description: Evidence of the first LLM failover drill on Dev - per AI route family the first provider(s) switched off with the admin connection switch, two calls per step, every connection restored.
type: report
status: active
owner: nghiep
audience: [engineer, devops, cto]
applies_to: [aa-cis-api]
last_reviewed: 2026-11-29
related: [OPS-03-llm-failover, OPS-04-llm-access-denied, OPS-08-bedrock-quota-register, AA-1194]
---

# LLM failover drill, 2026-11-29 (S298, agent-run)

- **What:** `tools/llm/aa1194_failover_drill.py` in the CIS api container (ECS exec), first a DRY RUN, then `APPLY=1`
  at 03:00 UTC with the job tables idle and no rerun wave open. Stage `adhoc_aa1194` in `shared.llm_call_log`.
- **Result:** pass. Claude family: Anthropic API, then acc1, then acc3 each answered when the hops before it were
  switched off. GPT family: acc1 answered; acc3 refused as expected (account-level block, known since 29/10); the OpenAI
  API twin answered. `restored: yes`; the connection list (enabled and access state) is identical before and after.
- **Cost:** 0.000358 USD for 10 answered calls (the two acc3 refusals cost nothing).

| File | Content |
|---|---|
| [`status-before.txt`](status-before.txt) | `tools/llm/gateway_status.py` before the run |
| [`run.txt`](run.txt) | The drill output (plan, per-step answers, restore line, summary) |
| [`status-after.txt`](status-after.txt) | `gateway_status.py` 5 minutes after the run (registry cache expired) |
