---
id: OPS-04-llm-access-denied
title: LLM calls refused (llm_access_denied, Bedrock Error 002)
description: Find out, account level first, why the LLM provider refuses the platform's calls, and get the case to the right party (AWS Support, the reseller, the business owner).
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-cis-worker, aa-cis-api, tripplanner-lambda]
last_reviewed: 2026-11-29
review_every_days: 90
last_tested: 2026-10-30
tested_where: incident
tested_evidence: real incident on the LLM account 29-30/10/2026; docs/ops/postmortems/2026-10-29-acc3-bedrock-access-refusal.md; probes with tools/llm/llm_last_ok.py and tools/llm/llm_connections_probe.py
related: [OPS-04, ARCH-01-ai-gateway, OPS-04-llm-cost-spike, OPS-04-pm-2026-10-29-acc3-bedrock-access, APP-06-anthropic-key, OPS-05-ecs-exec, OPS-03-llm-failover, OPS-08-bedrock-quota-register, AA-900, AA-1002, AA-1003, AA-1095, AA-1194]
---

# LLM calls refused (llm_access_denied, Bedrock Error 002)

The steps follow the 29/10/2026 incident (see the [postmortem](../postmortems/2026-10-29-acc3-bedrock-access-refusal.md)
for the story and root cause). They are ordered so an **account-level** refusal is found first: in that incident hours
went to probing single models, regions and agreements before the account itself was clearly the problem.

Account ids and profiles: the [account map](../../onboarding.md#account-map). This repo is public: write
`<account-id>` placeholders in notes and cases kept here.

## Routes and accounts in force

Since 2026-11-12 (route-control versions 10 and 11, root
[ADR 0001a](../../adr/0001a-retire-acc1-llm-on-acc3-only.md) Note S278) each model family tries its providers in this
order, one connection after the other (model-first order):

| Route family | First | Then | Last |
|---|---|---|---|
| Claude models | Anthropic API (`anthropic-direct`) | Bedrock on acc1 | Bedrock on acc3 (fallback) |
| GPT models | Bedrock on acc1 | Bedrock on acc3 (fallback) | OpenAI API (the model's twin catalog row on `openai-direct`) |

| Account | Role | How the platform reaches it |
|---|---|---|
| acc1 | LLM serving account: every Bedrock chat model; nothing else runs there | the CIS task role (and the CRM task role for its reply drafts) assumes the acc1 invoker role with an ExternalId (AA-CIS-Infra root `accounts/acc1-bedrock`); the only admin path is the break-glass role |
| acc3 | Fallback LLM account behind acc1; AWS refuses seven models here at account level since 2026-10-29 | the acc3 invoker role; its deployments stay configured and are skipped at 0 USD while they refuse |
| acc2 | Infrastructure account: Cohere Embed v4 and Amazon Nova for judge / validate stages only | the CIS task role directly |

So in the CIS gateway a refused hop alone does not fail a job: the gateway moves to the next hop. A job error
`llm_access_denied` means every hop of the stage's route refused, or the route had only one. Read which hop refused first (step 2), then work on
that account.

**TripPlanner Lambda is different.** Its own gateway does not read this route order and has no failover hop for chat:
`tp_compose` and `tp_plan_chat` call Claude Sonnet 4.6 through the acc3 satellite role only (Lambda env
`BEDROCK_ACCT_PRIMARY`); the acc1 invoker role does not trust the TripPlanner Lambda role and there is no vendor-API
hop. Its embeddings (`tp_search_embed`) try acc2 first, then the acc3 copy of the same model. So an acc3 refusal stops
the TripPlanner planning chat and compose until acc3 answers again; moving TripPlanner chat to acc1 is a separate
change (Lambda env, invoker trust and grant, TripPlanner code), not a switch in this playbook. The per-account Bedrock quotas are in the [quota register](../bedrock-quota-register.md); the
[failover drill](../drills/llm-failover-drill.md) shows the fallback order working hop by hop.

**Cost rule.** Probe through the gateway first ([`llm_connections_probe.py`](../../../tools/llm/llm_connections_probe.py)):
it logs every answered call in `shared.llm_call_log`. A direct `converse` call (steps 3-5, 8) bypasses that log, so use
it only while the gateway already fails (a refused call costs 0), with `maxTokens` 5, and note each one in the session
log.

## Triggers

- Job errors starting with `llm_access_denied` (the gateway fails fast on an account-level refusal, AA-900).
- An admin bell "LLM connection paused" and the ops e-mail `llm_circuit_open`: a connection-level circuit opened
  (AA-1018; one `credential` or `quota_exhausted` refusal, or `access_denied` on two models of one connection).
- CIS admin **AI providers** (`/admin/ai-gateway`): the LLM availability card on the Routing tab shows `blocked`, or
  the Providers tab shows a connection with `access_state` `access_denied`, `quota_exhausted` or `unconfigured`, an
  open or half-open circuit, or a failed last probe.
- The daily probe (`llm_connection_probe`, 05:00 UTC, on Dev since Infra #574) fails on a connection that answered
  the day before.
- The OPS-12 daily digest's LLM line reports failures (AA-1003).
- A provider message such as "Error 002: Access to Bedrock models is not allowed for this account", or
  `AccessDeniedException` naming the account, not the role.

## Steps

1. **Confirm the symptom** in the job error, the availability card or the digest. Write down the first refusal time
   and the exact error text.
   Expected: the error names access or the account, not throttling (`ThrottlingException` is a quota problem: see the
   lessons log, section Vận hành; compare with the [quota register](../bedrock-quota-register.md)). Abort if it is
   throttling or a 5xx ([5xx spike](5xx-spike.md)).

2. **When it last worked, per account** (read-only, no cost). First look at the connection's `last_probe_at` and
   `access_state` on AI providers › Providers, and at the Calls tab filtered on that connection: refused attempts
   are ledger rows at 0 USD (`status` `refused`, `error_class`). Then: `tools/ecs/ecsx.sh tools/llm/llm_last_ok.py`
   (optional `LAST_OK_DAYS=14`, `LAST_OK_ACCOUNT=<label>`).
   Expected: one account (or connection) stops at a clear time while the others continue. That time is the start of
   the incident; compare it with organization, billing or credit events (step 7).

3. **Gateway probe of every connection:** `tools/ecs/ecsx.sh tools/llm/llm_connections_probe.py PROBE_ACTOR=<session>-access-check`.
   Expected: the refused connections show `ok: false` with their `error_class`. Then the direct call as the account's
   IAM admin, which rules out the invoker role and its policy:
   `aws bedrock-runtime converse --model-id <model-id> --messages '[{"role":"user","content":[{"text":"OK?"}]}]' --inference-config '{"maxTokens":5}' --profile <llm-account-admin-profile> --region us-west-1`
   Refused for the admin too → not IAM; go on. On acc1 the only admin is the break-glass role (its profile in the
   account map, 1-hour sessions). On acc1, if the admin call answers but the gateway's error names `sts:AssumeRole`
   or the ExternalId, the cause is the trust between the CIS task role and the acc1 invoker role (AA-CIS-Infra root
   `accounts/acc1-bedrock`), not Bedrock: stop here and check that root's last apply.

4. **First-party model** (Amazon Nova; pick an id or inference profile from `aws bedrock list-inference-profiles --profile <llm-account-admin-profile> --region us-west-1`): the same `converse` call with `--model-id <nova-model-or-profile-id>`.
   Refused too → not a Marketplace or third-party agreement problem.

5. **Another region:** the same call with `--region us-east-1` (or `us-west-2`).
   Refused too → not a regional problem.

6. **Model access state:** `aws bedrock get-foundation-model-availability --model-id <model-id> --profile <llm-account-admin-profile> --region us-west-1`
   (agreement, authorization = the use-case form, entitlement, region). Fix what is missing in the Bedrock console; after
   a new Marketplace agreement **wait about 30 minutes** and retry once before concluding anything (lessons log,
   section Vận hành).
   Expected: everything available and still refused → account level.

7. **Organization membership and payer:**
   `aws organizations describe-organization --profile <llm-account-admin-profile> --region us-east-1`
   (`AWSOrganizationsNotInUseException` = standalone account), then
   `aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventSource,AttributeValue=organizations.amazonaws.com --max-results 20 --profile <llm-account-admin-profile> --region us-east-1`.
   Ask the reseller for the end date of its credit or package on the account.
   Organizations today: acc1 manages its own organization and pays for acc3, a member since 2026-11-11 (Note S277);
   acc2 moves into the company organization on 2026-12-01 (ops calendar OC-025), whose service control policies then
   apply to acc2: a refused `bedrock:InvokeModel` on acc2, or a refused `sts:AssumeRole` from acc2 to acc1, right after
   that date points to such a policy.
   Expected: a leave / join / payer change near the time from step 2 explains the refusal.

8. **Compare with another account**, only one the tech lead names for the probe (today the natural pair is acc1 and
   acc3, same models, different organization role): the same one-line `converse` call there. Works there → the refusal is specific to this account; refused there too → an AWS-wide rule
   for standalone accounts in this situation.

9. **AWS Support case.** Basic support can open an **Account and billing** case (no paid plan needed). Text:

   ```text
   Subject: Bedrock refuses all model access on account <account-id> since <first-refusal-time UTC>

   Since <first-refusal-time UTC>, every Bedrock Runtime call from account <account-id> in <region> fails with
   "<error text>". This includes the account's IAM administrator, the first-party Amazon Nova models and other
   regions (<regions tried>). Model access, the use-case form and Marketplace agreements show as available.
   At <time> the account <left / joined> the AWS Organization of <reseller>; the payment method is valid.
   Please tell us why model access is blocked and what is needed to restore it.
   ```

   Live chat opener: "Our account <account-id> lost all Bedrock model access at <time UTC> after leaving a reseller's
   organization; case <case-id> has the details."
   Expected: a case id; record it in the session log and the postmortem, not the account id.

10. **Communication.** Give the business owner the neutral list of supply options (time, cost, fee, deposit,
    lock-in, new contract or not) in Vietnamese and let them choose; vendor messages follow
    `skill/ai-nghiep/references/stakeholders-english.md`. Add the reseller's credit or package end date to the live
    backlog, section "Time-gated checks" (`docs/backlog/README.md`).
    Expected: one decision owner, one dated check.

Rollback: every step is read-only except step 6 (agreements or forms, which only add access) and the probes' log and
audit rows. Abort the probing as soon as step 7 or the support case gives the cause.

## While access is refused

- No retry loops or catalogue reruns: refused calls are free, but a half-done wave is not. The connection circuit
  already skips every deployment of the refused connection and lets the route move on to another failure domain
  where the stage's data scope allows one ([AI gateway](../../architecture/ai-gateway.md) §4).
- Jobs refused at account level end `failed` with `llm_access_denied`; they are held, not lost. Once the connection
  answers again (a real call, the daily probe or Test connection), re-queue them:
  `POST /admin/job-runner/jobs/retry-llm-denied` (dry run by default; at most 50 per apply). A job whose connection
  still refuses stays held.
- To take a refusing connection out of the route on purpose, use its switch on AI providers > Connections (audited);
  the [failover drill](../drills/llm-failover-drill.md) shows what each family falls back to when a hop is off.
- A fallback route is configuration, not code (AA-1002 connection registry). The Anthropic API key path:
  [Anthropic API key runbook](../runbooks/llm-anthropic-api-key.md) and `tools/llm/aa1002_anthropic_probe.py`.

## Close

- `llm_connections_probe.py` shows `ok: true` on the restored connection, its `access_state` is `ok`, the connection
  circuit is closed, the availability card is no longer `blocked`, and the next digest line is clean.
- The held jobs are re-queued with `retry-llm-denied` (apply), and the re-queued jobs finish.
- The invalid paid runs of the outage are listed for a re-run, and the postmortem's actions are updated.
