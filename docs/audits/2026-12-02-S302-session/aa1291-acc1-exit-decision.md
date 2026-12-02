# AA-1291 — acc1 exit: decision page

Session S302 (02/12/2026), advisory lane, docs only. No AWS call, no paid call, no write outside this folder.
Public-safe: no account ID, ARN, e-mail or case number. Labels follow the onboarding account map
(acc1 = the Bedrock serving account, acc2 = `aa-nonprod`, acc3 = `aa-ai` today, acc4 = `aa-management`).

Sources read: Linear AA-1291 (no comments), root ADR 0001a with Notes S277, S278, S279, S285, S299, ADR 0018 (with its
Note S299), `docs/ecosystem-architecture.md` (accounts table, provider order), AA-CIS-Infra `accounts/acc1-bedrock`,
`accounts/management` (organization, OUs, SCPs, member access), `accounts/aa365/bedrock_satellite_assume.tf`,
`modules/environment/crm_llm_acc1.tf`, CIS migrations 304 (`bedrock-llm-org` placeholder) and 406 (`acc1`
connection), the S300 ecosystem audit (risk 6, R05), the S300 org-move record, the S300 failure-domain probe,
ops calendar OC-024 / OC-029, S301 session log.

## 1. Where things stand (02/12/2026)

| Fact | Source |
|---|---|
| acc1 is a personal account outside the company organization. It is the management (payer) account of a second organization that holds acc3. | ADR 0001a Note S277 |
| acc1 serves the gateway's 13 Bedrock chat models through one role, `AA1-Bedrock-Invoker`, trusted by the CIS task role and (since S285) the CRM task role, each with its own ExternalId. Global TPM quotas 2M to 30M. | Note S278, S285; `accounts/acc1-bedrock/main.tf` |
| Other objects on acc1: read-only cost role (S299), a hand-made break-glass admin role (created by CLI in S278, not in Terraform), the Terraform state bucket, a free budget + anomaly monitor + subscription (S279). Nothing else. | Notes S279, S299; memory of S278 |
| Route order (route-control v10/v11): Claude = Anthropic API, then acc1, then acc3. GPT = acc1, then acc3, then the OpenAI API (twin model). | ADR 0001a Note S278; architecture §AI |
| acc3 refuses 7 chat models at account level since 29/10 (5 still answer). TripPlanner calls only acc3. AWS closed the cases without lifting the block. | Probe 01/12; architecture accounts table |
| acc2 joined the company organization on 01/12 (17:23 ICT), sits in OU `Transitional` (SCP 1 only); its move to `NonProd` waits a quiet week. Billing Transfer to the reseller started 01/12. | S300 org-move record |
| The company organization has OUs `NonProd`, `Prod`, `Transitional`, `Suspended`; 3 SCPs (deny leave/close; protect audit and billing; region allow-list with a Bedrock cross-Region inference exemption); an RCP (TLS) and a report-only tag policy. `member_accounts` already accepts the key `ai`. | `accounts/management` |
| November card spend: acc1 0.34 USD, acc3 1.24 USD. The pooled AWS Lift credits (both accounts) expire 31/12 and do not cover Claude on Bedrock (Marketplace billing). | S301 log; Note S277 |
| Ownership switch of acc1 to the company: root e-mail to the company mailbox and company contact details (OC-024, due 30/11, overdue); company card, tax code, new root password + MFA held by the company (OC-029, from 03/12). | ops calendar |
| CIS already seeds a disabled connection `bedrock-llm-org` (role `AA-LLM-Invoker`, account and ExternalId empty) for "a new LLM account". | CIS migration 304 |

**What the payer has done to model access before (the "acc3 lesson"):** acc3 lost OpenAI-on-Bedrock the hour it
left its first reseller's organization (Marketplace billing went with the payer), and then 7 models were refused at
account level for weeks; joining acc1's organization did not lift it. acc2, while a member of the reseller's own
organization, could not use Claude or GPT on Bedrock at all, and its quota raises were auto-declined on "account
history". So: **access and quotas belong to the account, but a payer change can trigger a block, and a young account
gets low or zero quotas.**

**What limits the blast radius today:** the gateway already puts a vendor API on every chat path. If Bedrock on acc1
were refused, Claude stages lose nothing in normal operation (Anthropic API is first), GPT stages fall to the OpenAI
API twin, and only the CRM reply draft degrades (Claude Haiku 5.5 is Bedrock-only for the CRM; it falls back to Nova
Lite on acc2, which lost a blind comparison 3 to 7). TripPlanner is unaffected by acc1 (it calls acc3 only).

## 2. Options

### Option 1 — Move acc1 itself into the company organization, own OU `AI`, Bedrock-only SCP

The account keeps its ID, model entitlements, Marketplace subscriptions and quotas. It changes payer (from itself to
the company organization, whose bill goes to the reseller under Billing Transfer).

**Steps**

1. Finish the ownership switch first (OC-024, OC-029): company mailbox as root e-mail, company contact, card, tax
   code, root password and MFA held by the company. acc1 must be able to stand alone again (card, contact, support
   plan) for the rollback to exist.
2. TripPlanner gets an acc1 hop (S300 audit item X1) so nothing depends on acc3's current payer any more.
3. Export the organization-level Cost Explorer and invoices of acc1's organization (they are not kept after the
   organization is deleted).
4. acc3 leaves acc1's organization (invited account, no waiting period). acc1's organization is deleted (needs zero
   members). This also removes acc1's own Identity Center: the tech lead's sign-in moves to the break-glass role
   (works today) and, after step 6, to the company Identity Center.
5. The management account invites acc1; acc1 accepts. It lands in `Transitional` (SCP 1 only), like acc2.
6. Same day: `tools/llm/bedrock_account_check.sh` on acc1 (13 Converse calls, maxTokens 5, about 0.003 USD), the
   gateway connection probe, Identity Center AA-Admin on the account.
7. After one quiet week: move to the new OU `AI` with SCP 1, 2, 3 and the new `aa-scp-ai-bedrock-only` (section 3).
   Probe again after the attach.

**Terraform**

- `accounts/management`: new OU `AI` (`organization.tf`, `ou_parent_ids`, the `ou` validation list), the new SCP and
  its policy file (`scp.tf`, `policies/`), attachments for `AI` (SCP 1–4 + `FullAWSAccess` = 5, the AWS maximum per
  target), RCP TLS on `AI`, `member_accounts["ai"]` (invited, `account_id` from `MGMT_TFVARS`, `ou = "transitional"`
  then `"ai"`, `budget_usd` 100 to match today's acc1 budget), `org_access_pending_account_ids` before the invite.
- `accounts/acc1-bedrock`: add `org_access.tf` (OrganizationAccountAccessRole trusted by `aa-org-member-access`,
  checked by `aws:PrincipalOrgID`, as `accounts/aa365/org_access.tf`); import or delete the hand-made break-glass role;
  remove `cost_guard.tf` once the management per-account budget and anomaly monitor cover acc1; keep
  `cost_explorer_reader.tf` until the CIS bill job reads acc1 through the management reader, then remove it; add the
  root to the CI plan / drift runs (S300 audit R44). The invoker role does not change.
- `accounts/aa365`, `modules/environment`: no change (same role ARN, same repo secret, same ExternalIds).

**Route control and CIS config:** none. The connection `acc1`, its 13 deployments, the route-control version and the
CRM route entry stay as they are; the account behind them is the same. Only the labels in docs change (ADR 0018 table:
`aa-ai` becomes this account; ADR 0001a Note; `docs/catalogue/platform.yaml`; onboarding account map).

**Model-access risk:** low to medium. Same account history, entitlements and quotas. The open risk is the payer
change: Marketplace models (Claude, GPT) billed through the company organization under the reseller's Billing
Transfer. This can be tested before the move (section 4, gate G2).

**Cost:** 0 USD for the organization, OU, SCP and roles. Bedrock prices unchanged. The acc1 bill moves to the
company organization's invoice (paid through the reseller). Lift credit: acc1's organization is deleted, so the
pooled credit splits back per account; what is left of acc1's own credit in December may or may not apply under the
Billing Transfer (ask the reseller). Either way it is a few USD: the credit never covered Claude.

**Billing:** company, through the reseller's invoice (VAT invoice possible). No personal card after the move.

**Time:** about 1 day of agent work (two PRs: management + acc1 root; docs PR), about 1–2 hours of tech-lead hand
steps (ownership switch, organization delete, invite accept, Identity Center assignment), plus one quiet week before
the OU move.

**Rollback:** the management account removes acc1 from the organization (not subject to SCPs); acc1 is standalone
again with the company card. If Bedrock is refused after the move, the gateway keeps every stage running through
the vendor APIs (section 1) while the case runs. Caveat from the acc3 lesson: returning to standalone is itself a payer
change and is not guaranteed to restore access.

### Option 2 — New company AI account in the organization, acc1 retired

**Steps**

1. Create `aa-ai` from the management root (`member_accounts["ai"]`, `account_id = null`). Needs a unique root
   e-mail: the company mail host has no alias admin today, so a new mailbox (or a tested `+` sub-address) is a
   prerequisite.
2. Bootstrap state bucket and a new root (copy of `accounts/acc1-bedrock`, role `AA-LLM-Invoker` to match the CIS
   placeholder, trust for CIS and CRM with new ExternalIds).
3. Model access: Anthropic first-time-use form; first invoke of each third-party model by a principal with
   `aws-marketplace:Subscribe` (the subscription is created on first call); check `get-foundation-model-availability`
   for all 13 models.
4. Quotas: request global cross-Region TPM for the 13 models (Service Quotas, AWS Sales if refused).
5. CIS forward migration: fill `bedrock-llm-org` (account from a new task env var, ExternalId), 13 deployments; new
   route-control version (new account first among Bedrock deployments). Infra: grant, env var, new repo secret; CRM:
   trust, grant, connection key, cap. TripPlanner later.
6. Run in parallel with acc1 behind it for two weeks; then retire acc1 (Note S278 reversal steps) and decide acc3.

**Terraform / route control / CIS:** a new root, new grants and env in `accounts/aa365` and `modules/environment`, a
CIS migration and a route-control version, a CRM migration (connection key and cap), docs. Roughly 5–6 PRs.

**Model-access risk:** high. A brand-new account under the same payer: the acc3 and acc2 history says new or
young accounts get 0 or low TPM on the newest models and quota raises can be auto-declined. The 7 models refused on acc3
are exactly the newest ones the writers use.

**Cost:** 0 USD for the account and roles. A paid support plan (Business, from about 100 USD a month) is the usual way
to speed a quota case; not proposed.

**Billing:** company, through the reseller, from day 1.

**Time:** 1–2 days of engineering; AWS access and quotas unknown, 1 to 6 weeks by the acc3 record.

**Rollback:** easy while acc1 still serves: revert the route-control version (one click). Hard after acc1 is retired.

### Option 3 — Keep acc1 standalone until prod (made a company account)

**Steps:** finish OC-024 / OC-029 so the account is held by the company (mailbox, contact, card, tax code, MFA);
freeze the exceptions (section 3); revisit when `aa-prod` is created (ADR 0018: prod needs its own prod-only invoker
role on the AI account, and a prod path through an account outside the organization is weak governance).

**Terraform / route control / CIS:** none.

**Model-access risk:** none now (no payer change).

**Cost:** 0 USD. Card spend continues on acc1's own bill (company card after OC-029).

**Billing:** company card on acc1's own invoice; no VAT invoice through the reseller.

**Time:** tech-lead hand steps only (about 30 minutes).

**Rollback:** not needed.

**What it leaves open:** acc1 stays outside the organization's SCPs, trail, budgets and Identity Center; it remains
the payer of acc3's organization; ADR 0018's "no workload outside the organization" target is not met; risk R05 of
the S300 audit stays open.

### Comparison

| | Option 1 (move acc1) | Option 2 (new account) | Option 3 (stay standalone) |
|---|---|---|---|
| Model-access risk | Low–medium (payer change only) | High (new account, quotas) | None now |
| Code / Terraform | 2 Infra PRs + docs; 0 CIS/CRM change | ~5–6 PRs across Infra, CIS, CRM | None |
| Tech-lead time | ~1–2 h + ownership switch | ~1–2 h + quota follow-ups | ~30 min (ownership switch) |
| Elapsed | ~2 weeks incl. quiet week | 1–6 weeks (AWS) | 0 |
| Billing | Company org, reseller invoice | Company org, reseller invoice | Company card on acc1 |
| Governance | Full (SCPs, org trail, budgets, Identity Center) | Full | Partial (account's own controls) |
| Rollback | Remove from org (access not guaranteed) | Route-control revert | n/a |

## 3. Freeze the acc1 exceptions now (scope item 2) and the Bedrock-only SCP

**Frozen list (as of 02/12/2026):** the invoker role (2 trust statements, 13 `global.` profiles + 1 `us.` profile,
`ListFoundationModels`), the read-only cost role, the break-glass admin role, the state bucket, the budget, the
anomaly monitor and its subscription, and acc1's own Identity Center (for acc3 sign-in, gone with option 1 step 4).
Any addition needs a new ADR 0001a Note before the PR.

Proposed guards ($0, agent work):

- A test in AA-CIS-Infra that the `accounts/acc1-bedrock` resource addresses equal an allow-list file (a new resource
  fails CI until the list and the ADR note change together).
- The break-glass role is the one object outside Terraform: import it into the root (or delete it after option 1, when
  the company Identity Center reaches the account).

**`aa-scp-ai-bedrock-only` (sketch, for the `AI` OU only):**

- Statement 1, deny everything except: `bedrock:*` (subject to statement 2), `aws-marketplace:ViewSubscriptions`,
  `aws-marketplace:Subscribe`, `aws-marketplace:Unsubscribe` (model access), `iam:*` and `sts:*` (roles; the protect-
  exempt-roles part of SCP 2 still applies), `s3:*` (state bucket; could be narrowed to the state bucket ARN),
  `servicequotas:*`, `support:*`, `supportplans:*`, `budgets:*`, `ce:*`, read-only `cloudtrail`, `organizations`,
  `account`, `billing`, `invoicing`, `health:*`, `tag:Get*`. No principal exemption except the member access role.
- Statement 2, deny for every principal but the member access role: `bedrock:PutModelInvocationLoggingConfiguration`
  (Note S285 requires model invocation logging to stay off for CRM text), `bedrock:CreateProvisionedModelThroughput`
  (hourly commitment, a cost trap), `bedrock:CreateModelCustomizationJob`, `bedrock:CreateModelInvocationJob` (no
  Batch on this account, Note S278), agents and knowledge bases.
- Statement 3: deny `iam:CreateUser`, `iam:CreateAccessKey`, `iam:CreateLoginProfile` (no IAM users or static keys).
- Kept under 5,120 characters minified, like the other three; tested with the existing policy tests.

## 4. Recommendation

**Option 1, gated, with option 3 as the fallback.** Move acc1 itself (same ID, same entitlements and quotas) into
the company organization under a new `AI` OU with the Bedrock-only SCP. Do not build a new AI account now: it carries
the highest model-access risk for no gain the move does not already give. Reconsider a fresh account only when
`aa-prod` is created, with quota requests filed weeks before go-live.

**Gates before the move (all must hold):**

- **G1** — ownership switch done (OC-024 and OC-029).
- **G2** — evidence that Marketplace chat models work for a member of the company organization under the Billing
  Transfer: (a) two Converse calls from acc2, which is in the organization since 01/12 (Claude Haiku 5.5 and GPT-6 Luna
  through their `global.` profiles, maxTokens 5, about 0.001 USD; `MODELS_ONLY=... tools/llm/bedrock_account_check.sh`),
  and (b) the reseller's written answer that the Billing Transfer passes Bedrock Marketplace charges (Anthropic,
  OpenAI) through. If (a) answers, the payer side is proven. If (a) is refused, it is not conclusive (acc2 has its own
  history of refusals): then (b) decides. If (b) is no or unclear: option 3.
- **G3** — TripPlanner has its acc1 hop, so acc3 can leave acc1's organization without breaking anything.
- **G4** — acc2 has moved from `Transitional` to `NonProd` (one organization change at a time).

**Dated plan**

| Date | Who | Step |
|---|---|---|
| 02–04/12 | agent | Freeze guard PR (allow-list test), ADR 0001a Note "exceptions frozen"; G2(a) probe (needs a yes for ~0.001 USD); draft the one-line question to the reseller for G2(b) |
| from 03/12 | tech lead | OC-024 (overdue) + OC-029: mailbox, contact, card, tax code, root password + MFA (G1) |
| 07–11/12 | agent | TripPlanner acc1 hop (G3); management PR with OU `AI` + `aa-scp-ai-bedrock-only` (attached to nothing yet); acc1 root PR with `org_access.tf` and the break-glass import |
| ~08–09/12 | agent + tech lead | acc2 `Transitional` → `NonProd` after its quiet week (G4) |
| 11/12 (early-December review) | tech lead | Go / no-go on G1–G4 |
| 14/12 | agent + tech lead | Export acc1 organization cost history; acc3 leaves acc1's organization; delete acc1's organization |
| 15/12 | tech lead + agent | Invite + accept into `Transitional`; 13-model check (~0.003 USD) + gateway probe; Identity Center AA-Admin |
| 22/12 (or 05/01 if no change is wanted in the holiday week) | agent + tech lead | Move to OU `AI`; probe after the attach; remove `cost_guard.tf`; docs (ADR 0018 table, platform.yaml, onboarding map) |
| after the move | agent | acc3 decision carried out (decision 5); AA-1291 Done: Note in ADR 0001a + 13 models answer from the new location |

Lift credits expire 31/12 either way and cover almost nothing we use; they are not a reason to move earlier or later.

## 5. Decisions for the tech lead (click list)

| # | Question | Proposed answer |
|---|---|---|
| 1 | Which path for the acc1 exit? | **Option 1**: move acc1 itself into the company organization (own `AI` OU, Bedrock-only SCP). Option 3 if the gates fail. No new AI account until `aa-prod`. |
| 2 | Is the payer-side test enough as go / no-go: two Converse calls from acc2 (~0.001 USD) plus the reseller's written yes that the Billing Transfer covers Bedrock Marketplace charges? | **Yes.** Refused probe + unclear reseller answer = stay on option 3. |
| 3 | Freeze the acc1 exceptions at today's list, with a CI allow-list test and the break-glass role imported into Terraform? | **Yes**, from today; any addition needs an ADR 0001a Note first. |
| 4 | Window: go / no-go on 11/12, move into `Transitional` on 14–15/12, into `AI` one quiet week later (22/12 or 05/01)? | **Yes, 22/12** unless you prefer no organization change in the holiday week (then 05/01). |
| 5 | acc3, once TripPlanner calls acc1: leave acc1's organization and close it (destroy `accounts/acc3-bedrock`, switch the CIS `acc3` connection off by a forward migration)? | **Yes, close it.** It serves nothing acc1 does not, stays blocked on the newest models, and keeps the model at four accounts (management, nonprod, AI, later prod). |

## Decision (tech lead, 02/12/2026, S302)

Option 3, kept as today: acc1 stays standalone, outside the company organization, and keeps serving Bedrock to the
infrastructure account through the cross-account invoker role. Reason: the reseller that pays the company organization
cannot sell the Bedrock models the gateway needs (the same block that stops LLMs on the infrastructure account), so
moving acc1 under that payer would cut the Bedrock path. The rule "only the Bedrock invoker role and the break-glass role
on acc1" stays as it is. A separate AI account is looked at again only when production is built.
