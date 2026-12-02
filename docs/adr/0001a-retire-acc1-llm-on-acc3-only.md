# ADR 0001 — Amendment A1: retire acc1; LLM chat models run on acc3 only, no cross-account fallback

- **Status:** Accepted (28/10/2026, S255, AA-998: the tech lead asked for acc1 to leave the ecosystem and accepts
  losing the cross-account LLM fallback). Separate file, following the `0003a` pattern; ADR 0001 itself only gets a pointer.
  Partly reversed for Bedrock chat serving only by the Note S278 at the end (12/11/2026, AA-1095); the Note S279
  (13/11/2026, AA-1096) adds a billing-only spend alert on acc1 (e-mail only, never a stop); the Note S285
  (19/11/2026, AA-1138) lets the AA-Partner CRM task role assume the same invoker role, with its own ExternalId, for
  the first entry of its reply drafts; the Note S299 (30/11/2026, AA-1197) adds a read-only cost role on acc1 for the
  admin's monthly AWS bills.
- **Amends:** ADR 0001 decision 2 ("Single Model Gateway"), the sentence "The fallback stays inside acc3 (previous
  model) until acc1 accepts the same agreements". The fallback now stays inside acc3 for good.
- **Amended by:** [ADR 0009](0009-ai-platform-and-provider-gateway.md) decision 14 (Accepted 2026-10-31, S261):
  acc3 stays the main Bedrock chat account; acc2 may serve chat models for eval, judge and validate stages only (never
  writer or tenant stages), after the model passes the qualification ladder; the direct Anthropic and OpenAI APIs are
  warm paths outside AWS. "No cross-account fallback" therefore holds for writer and tenant stages only; judge and
  validate routes may end on acc2. The account names
  follow [ADR 0018](0018-lean-aws-account-model.md) (acc3 = `aa-ai`, acc2 = `aa-nonprod`).
- **Supersedes:** the AA-296 satellite pattern's acc1 leg and the earlier decision to keep acc1 active for it
  (ADR-2026-022, amended; record in the AA-CIS-Infra ADR index).
- **Consistent with:** ADR 0001 decisions 1–7, ADR 0004 (every app on acc2), the account map in
  [onboarding](../onboarding.md#account-map) and the [ecosystem architecture](../ecosystem-architecture.md) §4.3–§4.4.
- **Design source:** the read-only AA-998 audit (S255): every acc1 reference in the six repos, the live paths that
  could still reach acc1, and the DRY RUN deletion list.

## Context

acc1 is a personal AWS account (ID in the [account map](../onboarding.md#account-map)). Its compute was destroyed
on 09/07/2026 (AA-271), but it stayed in the ecosystem as the **fallback LLM satellite** (role `AA-Bedrock-Invoker`,
AA-296), as a Cost Explorer reader (`AA-CostExplorer-Reader`) and as a Bedrock Batch role, all in the Terraform root
`accounts/acc1-bedrock`.
In practice:

- Since September 2026 its bill is under 1 USD a month (0.97 USD in September, S255 FinOps review), from Bedrock
  fallback calls made when an acc3 call failed.
- The Claude 5.5 models (Haiku 5.5, Sonnet 5.5, CIS migration 259) are callable on acc3 only; acc1 reports them as
  not available for the account, so the fallback leg mostly served the older legacy keys.
- Personal money is spent on ecosystem work, and a second account doubles the IAM, budget and audit surface. The
  static acc1 key in `~/.aws/credentials` caused two wrong-account writes before AA-517.

## Decision

1. **The ecosystem runs on two AWS accounts:** acc2 for all infrastructure (and the Bedrock models it calls natively
   today, such as Cohere Embed v4), acc3 as the only LLM satellite for Bedrock chat models. acc1 is not part of the
   ecosystem: no resource, deploy, secret, Cost Explorer read or LLM route goes there, and code, Terraform and the
   model catalog do not name it.
2. **No cross-account LLM fallback.** When an acc3 call fails, the stage route falls back to another model on acc3
   (the legacy chain: Sonnet, then Haiku), or the job retries, or the stage's external fallback (OpenAI) runs where
   it is configured. A full acc3 outage stops acc3-routed stages until acc3 is back; the tech lead accepts this risk.
3. **Removal order (AA-998):** cut the call paths first (CIS and TripPlanner gateways, Cost Explorer, catalog
   migration that drops acc1 profiles and limits `account_route` to acc3, AA-CIS-Infra grants and environment), then
   `terraform destroy` of `accounts/acc1-bedrock` by a human with MFA, then the DRY RUN list of leftover acc1
   resources, approved line by line by the tech lead. The account itself stays a personal account, outside the
   ecosystem.
4. **History is kept.** Old migrations, `generated_content.satellite_account = 'acc1'` rows, `llm_call_log` rows with
   `account = 'acc1'`, session logs, audits and implementation notes are not rewritten. The acc1 account ID stays in
   the public-repo leak pattern ([security baseline](../security/baseline.md)) so it never comes back.

**Done on 2026-10-28 (S255):** the call paths were cut (CIS migration 295, TripPlanner #174, AA-CIS-Infra #466),
the `accounts/acc1-bedrock` root was destroyed with its state bucket, and the leftover acc1 resources on the DRY RUN
list were deleted. The re-inventory found no ecosystem role, OIDC provider, bucket, Lambda, log group, task
definition or us-west-1 secret left in acc1.

## Consequences

- **Good:** no personal spend on the ecosystem; one satellite account to govern (IAM allow-list, budgets, model
  agreements); the gateway route model is simpler (no account order acc3 → acc1 → acc2).
- **Cost:** losing the cross-account fallback. An acc3 throttle or AccessDenied now degrades to an acc3 model or a
  retry instead of a call on another account.
- **Watch:** the first cost review after AA-998 checks that acc1 shows 0 USD for ecosystem services, and
  `shared.llm_call_log` shows no `account = 'acc1'` row after the cut-over.
- **Reversal:** adding a second satellite later means a new account under the same rules as acc3 (Terraform root,
  ExternalId, catalog profiles, budgets), not a return to the personal account.

## Note — 11/11/2026 (S277): acc1 becomes the payer of acc3, still no workload

On the reseller's advice (TrueIDC, for the Bedrock model access and quota cases), the tech lead invited acc3 into
the AWS Organization whose management account is acc1, and acc3 accepted on 11/11/2026. What changes and what does not:

- **Billing only.** acc1 pays acc3's bill. The two AWS Lift promotional credits (one per account, 1/9–31/12/2026) are
  pooled. Lift credits do not cover Claude on Bedrock: it is billed as "Claude … (Amazon Bedrock Edition)" and paid by
  card (Cost Explorer on acc1, September and October 2026).
- **No workload on acc1.** The decision of this ADR stands: no resource, deploy, secret or LLM route on acc1. acc1
  runs IAM Identity Center for its own organization; the tech lead's sign-in to acc3 can use it (permission set
  AA-Admin), next to the existing acc3 access.
- **Runtime paths unchanged.** Calls from acc2 to acc3 use the cross-account role in acc3 and do not depend on the
  organization. acc3 sits at the organization root; no SCP of acc1's organization applies to it today. Moving acc3
  into an OU with SCPs needs a check that the SCPs allow Bedrock in us-west-1.
- **Open:** the billing transfer of acc2 to the management account acc4 (ADR 0018) is a separate track. If acc3 later
  moves to acc4's organization it must leave acc1's organization first.
- A support case for the model access was also opened from acc1 as the management account (case number in the private
  case notes).

## Note — 12/11/2026 (S278): Bedrock chat models served from acc1 while acc3 is blocked

**Decision (tech lead, AA-1095):** "if acc1 can use every model of the system, use acc1 instead of acc3". This
reverses decision 1 above for ONE purpose only: serving the gateway's Bedrock chat models. Everything else in this
ADR stands.

- **Evidence.** AWS refuses the gateway's chat models on acc3 at account level (seven models refused, token quota 0
  on five; cases open with AWS and the reseller). On 12/11/2026 every chat model the gateway uses (the Claude 5.5,
  5 and 4.x models and the GPT-6, 6.1 and 5.6 models) answered a real Converse call on acc1 through its `global.`
  inference profile in us-west-1, with global token quotas of 2M to 30M.
- **Scope on acc1.** One IAM role for Bedrock invocation (Terraform root `accounts/acc1-bedrock` in AA-CIS-Infra,
  with its own state bucket on acc1), trusted only by the CIS ECS task role on acc2 with an ExternalId, allowed to
  invoke the chat models and nothing else. No data, no secret, no compute, no Batch, no Cost Explorer reader and no
  paid budget or anomaly monitor (the role and the state bucket cost under 0.01 USD a month). acc1 stays the payer of
  acc3's organization (Note S277).
- **Gateway.** acc1 is a registry connection (CIS migration 406), not a key in code: its account ID comes from a task
  environment variable set by AA-CIS-Infra from a repository secret, so neither the public app repos nor AA-CIS-Infra
  carry it. Its spend is read from
  the gateway ledger (no Cost Explorer reader on acc1), under a monthly cap copied from acc3's.
- **Route order per model family** (one audited route-control version, revertible in one click, model-first
  order): Claude models use the Anthropic API first (no cost to us at the moment), then Bedrock on acc1, then acc3.
  GPT models use Bedrock on acc1 first, then acc3, then the OpenAI API: the OpenAI API path of a GPT model is a
  separate "twin" catalog model right behind it on the stage chain (an OpenAI connection serves only OpenAI catalog
  rows), so it always comes after every Bedrock deployment of the model. While acc3 refuses, the gateway skips its
  deployments at no cost and the calls follow the decided order (acc1, then the OpenAI API). acc3 is not removed and
  not switched off: its connection and deployments stay configured behind acc1. Switching the acc3 GPT deployments
  off (the "or disabled" option) needs an audited per-deployment switch that does not exist yet; it is a follow-up
  if wanted.
- **Reversal.** When acc3's case is solved: revert the route-control version (or move acc3 back to first), switch
  the acc1 connection off, then remove the acc1 deployments and connection with a forward CIS migration, remove the
  task environment variable and the role grant in AA-CIS-Infra, and tear down the `accounts/acc1-bedrock` root with its
  state bucket (a human with the acc1 sign-in).
- **Watch.** `shared.llm_call_log` rows with `account = 'acc1'` are expected again (Claude only behind the Anthropic
  API); card spend for Claude on Bedrock moves from acc3's bill to acc1's. If acc3 starts answering again before the
  reversal, GPT calls go to acc3 before the OpenAI API (AWS preferred): do the reversal then, or switch the acc3 GPT
  deployments off.

## Note — 13/11/2026 (S279): acc1 Bedrock spend is alert only

**Decision (tech lead, AA-1096):** acc1's Bedrock spend raises alerts and is never stopped. This narrows the "no paid
budget or anomaly monitor" line of Note S278: acc1 now also holds a free spend alert. Everything else in Note S278
stands.

- **Gateway side.** The CIS gateway connection `acc1` has a monthly budget of 100 USD with a warning at 80 % and no
  hard stop: calls keep flowing above the budget, the admin pages and the gateway's alert show the overrun.
- **AWS side.** The same Terraform root `accounts/acc1-bedrock` in AA-CIS-Infra adds three free resources: a monthly
  COST budget of 100 USD on acc1's own usage (filtered to acc1 as a linked account, since acc1 also pays acc3's bill;
  credits and refunds excluded) that e-mails at 50, 80 and 100 % of actual spend and at 100 % of forecast spend; a
  cost anomaly monitor on acc1's own spend; and a daily anomaly e-mail for an impact of 10 USD or more. No budget
  action, no SNS topic, no IAM for an action: nothing on acc1 can stop or limit a call. The recipient address comes
  from an untracked variables file, never a committed file.
- **Why a budget at all.** Claude on Bedrock is paid by card on acc1's bill (the pooled AWS Lift credits do not cover
  it, Note S277), and the gateway ledger only sees calls that reach the gateway. An AWS budget also catches spend that
  bypasses the ledger, at no cost.
- **Scope still minimal.** acc1 holds the invoker role, a break-glass admin role, the state bucket and these three
  billing resources. Still no data, secret, compute, Batch or Cost Explorer reader.
- **Reversal.** Removed with the rest of the `accounts/acc1-bedrock` root when acc3 serves again (Note S278,
  Reversal). Values (budget, percentages, anomaly floor) are Terraform variables of that root; the gateway values are
  settings of the `acc1` connection.

## Note — 19/11/2026 (S285): the CRM may assume the acc1 invoker role for its reply drafts

**Decision (tech lead, AA-1138):** after a blind comparison of ten client replies (Claude Haiku 5.5 preferred in 7 of
10 over Amazon Nova Lite), the AA-Partner CRM's reply-draft stage `crm_draft_reply` runs Claude Haiku 5.5 on Amazon
Bedrock first and keeps Amazon Nova Lite on acc2 as its last fallback. acc2 cannot run Claude and acc3 refuses models
at account level, so the CRM's Claude call goes through acc1. This widens the scope of Note S278 by one trust
statement; everything else in Notes S278 and S279 stands.

- **Scope on acc1.** No new resource: the existing invoker role `AA1-Bedrock-Invoker` gets a second trust statement
  (`AllowAcc2CrmEcsTaskRoleAssume`) naming the CRM ECS task role on acc2, with its own ExternalId, so the CIS and CRM
  assume calls stay apart in CloudTrail and either trust can be removed alone. The role's invoke policy adds exactly
  one resource, the `us.` inference profile of Claude Haiku 5.5 (it routes to us-east-1, us-east-2, us-west-1 and
  us-west-2 only). The CIS keeps its `global.` profiles. Still no data, secret or compute on acc1.
- **Why the `us.` profile.** The agency terms say CRM text is processed in US regions only (DPA Annexes 1-4) and
  [ADR 0009](0009-ai-platform-and-provider-gateway.md) decision 10 keeps tenant stages off `global.` profiles until the
  terms cover them.
- **Data.** Scrubbed agency text (F3 scrub: known values, patterns, Bedrock Guardrails on acc2, fails closed;
  placeholders instead of personal data) now passes through acc1 in transit to Bedrock, as Content studio text already
  does. acc1 keeps none of it: Bedrock model invocation logging must stay off on acc1 (checked live, read only, before
  the first CRM draft; if it is ever on, the CRM trust comes off first). The DPA Annex 3 §1.2 and the AI Use Register
  name the change; it adds no sub-processor (Amazon Web Services already lists Amazon Bedrock).
- **Spend, per app.** The CRM gets its own cap on acc1: the AA-Partner setting `crm.ai.connection_monthly_cap_usd`
  entry `"acc1"` (5 USD a month, taken from the CIS share of the acc1 connection, 100 -> 95 USD), written and approved
  before the Infra apply. The CRM gateway also fails closed: under the Dev spend rules it never calls a named
  connection that has no CRM cap. The CRM keeps its own ledger (`crm.llm_call`, [ADR 0008a](0008a-crm-separate-app-exceptions.md) §5);
  the acc1 AWS budget of Note S279 covers both apps' spend on the account.
- **Not the Anthropic API.** The platform order for Claude puts the Anthropic API first (Note S278). The CRM stays
  Bedrock only (ADR 0008a §5): it holds no vendor key and no vendor client. Giving the CRM an Anthropic API path is its
  own change (ADR 0008a amendment, provider, secret); the S285 tech lead direction is that Bedrock, managed and
  tracked per app, is the long-term path.
- **Reversal.** Switch the CRM route entry off (a forward AA-Partner migration: Nova Lite answers alone), set
  `crm_llm_acc1_enabled = false` in AA-CIS-Infra (removes the CRM task role's grant and task environment) and remove
  the trust statement and the `us.` profile from `accounts/acc1-bedrock`. The Note S278 reversal (acc3 serves again)
  removes it with the rest of the root.

## Note — 30/11/2026 (S299): a read-only cost role on acc1 for the monthly AWS bills

**Decision (tech lead, AA-1197):** acc1 gets one more role, the read-only cost role `AA1-CostExplorer-Reader`, so the
CIS admin's monthly AWS bills and the whole-system cost statement include acc1. acc1 pays the organization that holds
acc1 and acc3 (Note S277), so its Cost Explorer and its invoices cover acc3 as well. This widens the scope of
Note S278 by one role; everything else in Notes S278, S279 and S285 stands.

- **Permissions.** Read only: Cost Explorer `GetCostAndUsage`, `GetCostForecast` and `GetDimensionValues`, and the
  AWS Invoicing reads `ListInvoiceSummaries` and `GetInvoicePDF` (with the `aws-portal:ViewBilling` read that AWS
  checks on both). No write, no budget, no export, no Organizations call.
- **Trust.** The CIS ECS task role on acc2 only, with its own ExternalId, as for acc3's Cost Explorer reader. The
  caller grant sits in the acc2 root and is present only while acc1's account ID input is set.
- **Scope still minimal.** acc1 holds the invoker role, this cost role, a break-glass admin role, the state bucket
  and the three billing resources of Note S279. Still no data, secret, compute or other workload on acc1.
- **The management account.** Its matching read-only Cost Explorer role (pro forma cost under the Billing Transfer,
  for the AA organization that acc2 joins on 02/12/2026) is governed by [ADR 0018](0018-lean-aws-account-model.md), not
  by this note.
- **Privacy.** The invoice PDFs of acc1 carry the account holder's billing name and address and also cover acc1's own
  usage outside the ecosystem. The CIS bill pages that show or download them are limited to the administrator role.
- **Cost.** 0 USD for the role (IAM is free). Each Cost Explorer request costs 0.01 USD, about 0.30 USD a month for
  the bill job.
- **Reversal.** Remove `cost_explorer_reader.tf` from `accounts/acc1-bedrock` and the acc1 statement of the acc2
  grant; the CIS bill job then shows acc1 as not configured. If acc3 serves again (Note S278 reversal) while acc1
  still pays acc3's organization, keep this role and its root: those bills are still needed.

## Note — 02/12/2026 (S302): acc1 stays standalone and keeps serving Bedrock (the early-December review)

The tech lead reviewed the acc1 exit (AA-1291) on 02/12/2026 and kept acc1 as it is: a standalone account outside the
company organization, paid by card, serving Bedrock chat models to the infrastructure account through the
cross-account invoker role. Reason: the reseller that pays the company organization through Billing Transfer cannot
sell the Bedrock models the gateway needs (the same block that stops LLMs on the infrastructure account), so moving
acc1 under that payer would cut the Bedrock path. The rule "only the Bedrock invoker role and the break-glass role on
acc1" is unchanged. A separate company AI account is looked at again only when production is built. Options study:
`docs/audits/2026-12-02-S302-session/aa1291-acc1-exit-decision.md`.
