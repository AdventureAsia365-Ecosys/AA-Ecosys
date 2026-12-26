---
id: OPS-03-llm-failover
title: LLM failover drill
description: Switch off the first provider of each AI route family on Dev with the admin connection switch, check that the next one answers, and put every connection back; plus the probe before and after the 01/12/2026 billing transfer (OC-025).
type: how-to
status: active
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [aa-cis-api, aa-cis-worker, tripplanner-lambda, aa-crm-api]
last_reviewed: 2026-12-26
review_every_days: 90
related: [OPS-03-drills, OPS-04-llm-access-denied, OPS-08-bedrock-quota-register, ARCH-01-ai-gateway, OPS-01-ops-calendar, OPS-05-crm-exec-break-glass, AA-1194, AA-1095, AA-1018, AA-1042, AA-1280, AA-1440]
---

# LLM failover drill

> [!NOTE]
> Agent-run once on 2026-11-29 (S298): every step answered on the expected hop and every connection was restored.
> Evidence: [`audits/2026-11-29-S298-llm-failover-drill/`](../../audits/2026-11-29-S298-llm-failover-drill/README.md).
> Last run 2026-12-26 (S323), same result:
> [`audits/2026-12-26-S323-llm-failover-drill/`](../../audits/2026-12-26-S323-llm-failover-drill/README.md).

The AI gateway gives each route family an ordered list of providers (route-control versions 10 and 11, root
[ADR 0001a](../../adr/0001a-retire-acc1-llm-on-acc3-only.md) Note S278):

| Route family | Hop 0 | Hop 1 | Hop 2 |
|---|---|---|---|
| Claude models | Anthropic API (`anthropic-direct`) | Bedrock on acc1 (the LLM serving account) | Bedrock on acc3 (the fallback LLM account) |
| GPT models | Bedrock on acc1 | Bedrock on acc3 (the fallback LLM account) | OpenAI API: the model's "twin" catalog row on `openai-direct` |

This drill proves, per family, that the gateway moves to the next hop when a hop is switched off, and that every
switch goes back afterwards (Well-Architected REL12, AA-1194). The CRM and TripPlanner have their own LLM paths and
never read the CIS connection registry, so each has its own drill; one driver runs the three (see
[Three apps](#three-apps-cis-tripplanner-crm) below).

How it switches a hop off: the admin's connection switch (AI providers > Connections, `set_enabled`, audited as
`llm_connection_changed`). There is no per-deployment switch (Note S278), so switching off `acc1` takes acc1 away from
both families for those seconds. No IAM change, no route-control version, no catalog change.

Account IDs and profiles: the [account map](../../onboarding.md#account-map). This repo is public: write roles or
`<account-id>` in notes kept here.

## What the script does

[`tools/llm/aa1194_failover_drill.py`](../../../tools/llm/aa1194_failover_drill.py) reads the live registry (it names
no connection or model). Per family it picks one probe model (the enabled chat model with the most hops that answer,
then the cheapest), lists its hops in the order the gateway tries them, then the OpenAI API twin, and plans one step
per hop: step *k* switches off the connections of hops 0 to *k*-1 and expects hop *k* to answer.

- Each step sends `DRILL_CALLS` requests (default 2, at most 5) through `LLMClient.generate` with stage
  `adhoc_aa1194`, role `validate`, the probe model pinned, and the route test's one-word prompt and 16-token budget.
  Every answered call is a `shared.llm_call_log` row written with `billed_fields`; a refused call is the gateway's own
  0 USD attempt row.
- After each family, and again in a `finally` block (also after an error or Ctrl-C), every connection goes back to the
  state it had before the drill; the script re-reads the registry and prints `restored: yes` or the connections that
  still differ (exit code 3).
- A hop whose deployment or connection already records no access (acc3 today, `access_state` `access_denied`) is
  drilled too: a refusal there is the verdict `expected_refusal`, not a failure.
- Without `APPLY=1` nothing is switched and no model is called: the plan, the cost estimate and the preconditions.

Verdicts per call: `pass` (the planned hop answered), `expected_refusal`, `moved` (another hop answered: read the
route trace) and `fail`. Exit codes: 0 all `pass` or `expected_refusal`, 1 a `moved` or `fail` or a budget stop, 2
refused before any write, 3 a connection is still changed.

**Cost.** About twelve calls of about 30 input and 16 output tokens: well under 0.01 USD, far below the issue's
0.10 USD. Claude hop 0 is the Anthropic API (sponsored credit). The script enforces that bound (`DRILL_MAX_USD`,
0.10 USD, lowered to the ad-hoc run cap `cis.spend.run_cap_adhoc_usd` in Platform > Settings when that is lower): it
refuses `APPLY=1` when the worst-case estimate is above the bound or when a step's model has no price (an unpriced
model or a failed estimate shows as 0.0000 USD and would hide its cost; the plan marks it `UNPRICED`), and it stops
(exit 1, connections restored) before a call that could take the spend so far past the bound. The gateway also stops
the run at the ad-hoc run cap.

**Effect on the rest of Dev.** The drill process sees each switch at once. The api and worker tasks see it when their
connection registry cache refreshes (5 minutes), so a task may keep a switched-off view for up to 5 minutes after
`restored: yes`. Dev has no real traffic; keep the job tables idle for those minutes.

## Before you start

- Who: the orchestrating agent or the tech lead. Agent lanes are refused the ECS exec wrapper by the subagent hooks.
- No `shared.job` row queued or running, no rerun wave open (the script refuses `APPLY=1` otherwise), no Deploy Dev or
  Migration Apply run in progress, and not within 30 minutes of the daily LLM probe (05:00 UTC, `llm_connection_probe`).
- Read the gateway first: `tools/ecs/ecsx.sh tools/llm/gateway_status.py`. Note every connection's `enabled` and
  `access_state` and every open circuit: the drill must leave them the same.
- Evidence folder: `docs/audits/<date>-S<nnn>-llm-failover-drill/` with `plan.txt`, `run.txt`, `ledger.txt`,
  `status-before.txt`, `status-after.txt` and a `README.md` with the results table below. Paste output as printed.

## Steps

1. **Plan (no write, no cost):**
   `tools/ecs/ecsx.sh tools/llm/aa1194_failover_drill.py DRILL_ACTOR=<session>-aa1194-drill`
   Expected: one `hops:` line per family in the order of the table above, one line per step with the connections it
   switches off, `estimate: at most <x> USD`, preconditions `0` and `0`, `DRY RUN`. Stop if a family is `SKIPPED` or
   the hops differ from the route-control page (AI providers > Route control).

2. **Run:** the same command with `APPLY=1` (optional `DRILL_CALLS=<1-5>`).
   Expected per family: the `switched off` lines, one result line per step (`#1 <connection>` or `#1 refused
   access_denied`), the `switched on` lines, then `restored: yes` and the summary. Time it with `date -u +%FT%TZ`
   before and after.

3. **If the run ends with `restored: NO`:** switch each named connection back on the admin page (AI providers >
   Connections) or with the same toggle `PATCH /admin/llm-connections/<key>` the page uses, then run
   `gateway_status.py` again. The drill is not finished until every connection matches `status-before.txt`.

4. **Wait 5 minutes** (the registry cache of the api and worker tasks), then
   `tools/ecs/ecsx.sh tools/llm/gateway_status.py` again into `status-after.txt`.
   Expected: the same `enabled` and `access_state` per connection as before.

5. **Ledger evidence:** the script prints the query; run it read-only through the
   [ECS exec pattern](../runbooks/ecs-exec-s3-mediated.md) (or the admin Calls tab, filtered on stage `adhoc_aa1194`).
   Expected: per family and step, `ok` rows on the planned hop and, for acc3, `refused` rows at 0 USD.

6. **Alerts:** a switched-off connection is skipped, not refused, so the drill itself raises no circuit alert. A real
   call refused on acc3 counts on acc3's circuit: check the admin bell and the ops mailbox for `llm_circuit_open`
   naming acc3 and write down whether it fired (acc3 may already be open). The route-watch fallback alert works per
   stage and the drill stage has no route policy: to see it fire, run the admin **Route test** with "refuse the
   primary" on one writer stage (the route alerts card of AI providers, `POST /admin/ai-gateway/route-trace/test`, 1 to
   6 calls, a few tenths of a cent; those rows carry the stage's own name, not the drill stage).

Rollback: step 3. Nothing else changes: no route version, no catalog row, no secret.

## Limits of the drill

- The probe model is pinned, so the gateway walks the deployments of one model. The GPT step onto the OpenAI API calls
  the twin model directly: the cross-model walk of a stage chain (GPT on Bedrock, then its twin) is the admin Route
  test above.
- The drill switches a hop off; it does not make a provider throttle or time out. A real outage of hop 0 is covered by
  the connection circuit (one `credential` or `quota_exhausted` refusal, or `access_denied` on two models of one
  connection, AA-1018) and by the [LLM calls refused](../playbooks/llm-access-denied.md) playbook.

## Results (fill after each run)

| Date | Family | Step | Switched off | Expected hop | Answered by (per call) | Verdict | Cost USD |
|---|---|---|---|---|---|---|---|
| 2026-11-29 | Claude | 0 | - | Anthropic API | Anthropic API, Anthropic API | pass | 0.000100 |
| 2026-11-29 | Claude | 1 | Anthropic API | acc1 | acc1, acc1 | pass | 0.000100 |
| 2026-11-29 | Claude | 2 | Anthropic API, acc1 | acc3 | acc3, acc3 | pass | 0.000100 |
| 2026-11-29 | GPT | 0 | - | acc1 | acc1, acc1 | pass | 0.000030 |
| 2026-11-29 | GPT | 1 | acc1 | acc3 | refused (access denied), refused | expected refusal | 0 |
| 2026-11-29 | GPT | 2 | acc1, acc3 | OpenAI API (twin) | OpenAI API, OpenAI API | pass | 0.000028 |
| 2026-12-26 | Claude | 0 | - | Anthropic API | Anthropic API, Anthropic API | pass | 0.000100 |
| 2026-12-26 | Claude | 1 | Anthropic API | acc1 | acc1, acc1 | pass | 0.000100 |
| 2026-12-26 | Claude | 2 | Anthropic API, acc1 | acc3 | acc3, acc3 | pass | 0.000100 |
| 2026-12-26 | GPT | 0 | - | acc1 | acc1, acc1 | pass | 0.000021 |
| 2026-12-26 | GPT | 1 | acc1 | acc3 | refused (access denied), refused | expected refusal | 0 |
| 2026-12-26 | GPT | 2 | acc1, acc3 | OpenAI API (twin) | OpenAI API, OpenAI API | pass | 0.000022 |

2026-11-29: restored yes (connection state before and after identical). Circuit on acc3 for the GPT model: already
known refusal, re-opened by the drill (no new access problem). Total 0.000358 USD.

2026-12-26: restored yes; the acc3 circuit for the GPT model was re-opened by the drill, no new access problem. Total
0.000343 USD.

Restored: yes / no. Circuit alert on acc3: fired / already open / none. Then set this page's `status` and the playbook's
`last_tested` (`tested_where: drill`).

## Three apps: CIS, TripPlanner, CRM

[`tools/llm/aa1280_failover_drill.py`](../../../tools/llm/aa1280_failover_drill.py) (AA-1280) runs the CIS drill above,
the TripPlanner drill and the CRM drill in one go and writes one summary and one results table for the three apps.
The TripPlanner and CRM drills switch nothing shared: each step leaves the earlier hops out of the request's (or the
run's) own copy of the route, so there is nothing to restore.

| App | Route drilled | Hop 0 | Hop 1 | Where it runs | Ledger stage |
|---|---|---|---|---|---|
| TripPlanner | the planning chat's route (`tp_plan_chat`, borrowed from `tp_compose`) | acc3 (the fallback account) | acc1 (the LLM serving account) | assembly Lambda, direct invoke `{"failover_drill": {...}}` | `adhoc_aa1280_drill_tp` (`shared.llm_call_log`) |
| CRM | the draft reply's route (`crm_draft_reply`) | Claude Haiku on acc1 | Amazon Nova Lite on the CRM's own connection | `api/scripts/aa1280_failover_drill_crm.py` in the CRM API container | `crm_adhoc_aa1280_drill` (`crm.llm_call`) |

Steps (orchestrator or tech lead; the subagent hooks refuse ECS exec and the Lambda invoke):

0. **The CRM side needs the CRM exec window (AA-1440).** ECS exec is off on `aa-crm-dev-api`, and `tools/ecs/ecsx.sh`
   runs `aa-crm-*` scripts in the one-off read task, which has no task role and opens read-only DB sessions. The CRM
   drill calls models with the task role and writes `crm.llm_call` rows, so it cannot run there. The driver refuses
   `crm` and `all` before anything runs unless the tech lead has opened the window
   ([CRM exec break-glass](../runbooks/crm-exec-break-glass.md)) and the operator passes `--crm-break-glass`, which runs
   the CRM side in the local mode of `ecsx.sh`. Without the window, run `cis` and `tp` alone and write "CRM not run (no
   exec window)" in the results.
1. `python3 tools/llm/aa1280_failover_drill.py plan`, then the dry run
   `python3 tools/llm/aa1280_failover_drill.py all --actor <session>-aa1280-drill --crm-break-glass`.
   Expected: CIS as in step 1 above; TripPlanner hops acc3 then acc1 with no blockers (or acc1 alone, with acc3 listed
   under `not_drilled`, when acc3's circuit is open after its refusals: the run then drills acc1 alone); CRM hops acc1
   then its own connection with no blockers.
2. Paid run, budgets stated by the operator:
   `python3 tools/llm/aa1280_failover_drill.py all --actor <session>-aa1280-drill --crm-break-glass --apply --stop-usd-tp 0.02 --stop-usd-crm 0.02`.
   Expected: every step `pass`, total below 0.05 USD. TripPlanner step 0 is `refused` while acc3 refuses at account
   level: every attempt on acc3 was a refusal and acc1 answered in the same request (the case the acc1 hop exists
   for), then step 1 passes on acc1 and the app is `ok`. `moved` (acc3 failed another way and acc1 answered) is not ok.
   TripPlanner calls the `us.` twin of each `global.` profile (root ADR 0009 decision 10), so its acc1 step also proves
   the `us.` profiles answer there.
3. CIS steps 4 and 5 above (registry cache, ledger). Paste the driver's `report.md` into the results below.

## Probe before and after the billing transfer (OC-025)

The infrastructure account (acc2) moved into the company organization on 01/12/2026, one day before the planned
02/12 (the reseller confirmed the Billing Transfer early; ops calendar OC-025, done 01/12: before and after both
passed, evidence `docs/audits/2026-11-30-S299-session/oc025-before` and `docs/audits/2026-12-01-S300-session/oc025-after`). The CIS
task role on acc2 calls acc1 through an assumed role, and acc2 serves the embedding models and the Bedrock models of
the judge and validate stages itself, so an organization policy of the new organization could refuse either path.
acc1 and acc3 do not change organization.

1. **Before (30/11/2026):** `tools/ecs/ecsx.sh tools/llm/gateway_status.py` and the live probe of every connection,
   `tools/ecs/ecsx.sh tools/llm/llm_connections_probe.py PROBE_ACTOR=<session>-oc025-before` (one tiny call per
   connection, a few hundredths of a cent). Re-read the failure domains:
   `SELECT connection_key, enabled, access_state, failure_domain, data_scope FROM shared.llm_provider_connection ORDER BY 1`
   (read-only, ECS exec pattern). Save the three outputs in the session's audit folder.
2. **After (first session from 01/12/2026, once the transfer shows complete):** the same three reads with
   `PROBE_ACTOR=<session>-oc025-after`, then the daily probe's next run (05:00 UTC) on the admin page.
   Expected: every connection that answered before answers again with the same `access_state`; the acc1 connection
   still answers (the assumed role from acc2 is not refused); the acc2 embedding probe still answers.
3. **Anything refused after the transfer:** the [LLM calls refused](../playbooks/llm-access-denied.md) playbook, step 7
   (organization membership and payer) first, then the new organization's service control policies on acc2's
   organizational unit (`bedrock:InvokeModel`, `sts:AssumeRole`).
