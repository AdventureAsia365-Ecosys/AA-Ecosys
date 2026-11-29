---
id: OPS-08-bedrock-quota-register
title: Bedrock quota register
description: The Amazon Bedrock service quotas per account and per model the AI gateway uses (read 2026-11-29), the gateway's own connection limits, how to read both again with one command, and the history of quota requests.
type: reference
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [aa-cis-api, aa-cis-worker, tripplanner-lambda, aa-crm-api]
last_reviewed: 2026-11-29
review_every_days: 30
related: [OPS-08, OPS-03-llm-failover, OPS-04-llm-access-denied, ARCH-01-ai-gateway, OPS-08-s261-acc3-quota-snapshot, OPS-01-ops-calendar, AA-1194, AA-1095, AA-862, AA-1025]
---

# Bedrock quota register

Which Bedrock limits the AI gateway runs against, per account, so a throttling error or a quota request can be checked
without searching old audits (Well-Architected REL12, AA-1194). Two layers:

1. **AWS service quotas** per account and model (this page, read with the commands below). AWS enforces them.
2. **Gateway limits** per connection and model (`rpm_limit`, `max_concurrency`, `tpm_limit`), set by the platform below
   the AWS quota. The gateway enforces them before AWS does.

Accounts by role (IDs and CLI profiles: the [account map](../onboarding.md#account-map); this repo is public, so no
account ID here):

| Role | Label | What it serves today |
|---|---|---|
| LLM serving account | acc1 | Every Bedrock chat model of the gateway, since 2026-11-12 (root ADR 0001a Note S278) |
| Fallback LLM account | acc3 | Behind acc1; AWS refuses seven models here at account level, Claude 5.x and the newer GPT quotas are 0 |
| Infrastructure account | acc2 | Cohere Embed v4 (search and place embeddings) and Amazon Nova for judge / validate stages only (root ADR 0009 d14) |

## AWS quotas (read 2026-11-29, us-west-1)

The gateway calls Bedrock through `global.` inference profiles (S278), so the **global cross-region** quotas apply.
Service Quotas lists only a tokens-per-minute (TPM) quota for the Claude 5.x and GPT models: they have no
requests-per-minute (RPM) row. Values are the applied quota; "0" means the account cannot call the model.

| Model | Quota code (TPM) | acc1 TPM | acc3 TPM | RPM (code: acc1 / acc3) |
|---|---|---|---|---|
| Claude Sonnet 5.5 | L-31AB82D0 | 6,000,000 | 0 | no RPM quota |
| Claude Opus 5.5 | L-A103A344 | 30,000,000 | 0 | no RPM quota |
| Claude Haiku 5.5 | L-F26CA8D1 | 10,000,000 | 0 | no RPM quota |
| Claude Sonnet 5 | L-DD84E5CA | 6,000,000 | 0 | no RPM quota |
| Claude Sonnet 4.6 | L-7BEE40FB | 6,000,000 | 6,000,000 | L-F6E116D7: 10,000 / 10,000 |
| Claude Opus 4.6 | L-3DCCFAA4 | 3,000,000 | 3,000,000 | L-3DD46812: 10,000 / 10,000 |
| Claude Haiku 4.5 | L-9A11C666 | 5,000,000 | 5,000,000 | L-E5084BBA: 10,000 / 10,000 |
| GPT-6 Luna | L-CCC92354 | 4,000,000 | 4,000,000 | no RPM quota |
| GPT-5.6 Luna | L-D983F7C0 | 4,000,000 | 0 | no RPM quota |
| GPT-6 Astra | L-B38B530A | 4,000,000 | 0 | no RPM quota |
| GPT-6 Sol | L-039AF68B | 2,000,000 | 2,000,000 | no RPM quota |
| GPT-6.1 Sol | L-B5C023CA | 2,000,000 | 2,000,000 | no RPM quota |
| GPT-6.1 Terra | L-AFFB7581 | 4,000,000 | 4,000,000 | no RPM quota |

acc3 answers no Claude or GPT call today even where its quota is above 0: the refusal is at account level
([postmortem](postmortems/2026-10-29-acc3-bedrock-access-refusal.md)). A non-zero acc3 quota only says what would serve
once the AWS case is solved.

Infrastructure account (acc2) and the embedding fallback:

| Model | Quota | acc2 | acc1 | acc3 |
|---|---|---|---|---|
| Cohere Embed v4, global RPM | L-7089DC7D | 2,000 (AWS default since; was 20 in October) | 2,000 | 2,000 |
| Cohere Embed v4, global TPM | L-02DFBB76 | 300,000 | 300,000 | 300,000 |
| Amazon Nova Lite, cross-region RPM (not adjustable) | L-89F8391A | 4,000 | 4,000 | 4,000 |
| Amazon Nova Lite, cross-region TPM | L-7C42E72A | 8,000,000 | 8,000,000 | 8,000,000 |

## Read the quotas again

One line each (replace `<profile>` with the account's profile from the account map; read-only, no cost):

```bash
aws service-quotas list-service-quotas --service-code bedrock --region us-west-1 --profile <profile> --query "Quotas[?starts_with(QuotaName,'Global cross-region model inference')].[QuotaCode,QuotaName,Value]" --output text
```

```bash
aws service-quotas get-service-quota --service-code bedrock --quota-code L-31AB82D0 --region us-west-1 --profile <profile> --query "Quota.[QuotaName,Value,Adjustable]" --output text
```

```bash
aws service-quotas get-aws-default-service-quota --service-code bedrock --quota-code L-31AB82D0 --region us-west-1 --profile <profile> --query "Quota.Value" --output text
```

```bash
aws service-quotas list-requested-service-quota-change-history --service-code bedrock --region us-west-1 --profile <profile> --query "RequestedQuotas[].[Created,QuotaCode,DesiredValue,Status]" --output text
```

A model name changes between AWS and the catalog (`Opus 4.6 V1` is the gateway's Opus 4.6): match on the quota name.
[`tools/llm/bedrock_account_check.sh`](../../tools/llm/bedrock_account_check.sh) prints the same TPM quotas next to one
tiny call per model (paid, about 0.0002 USD per model).

## Gateway limits (read on the platform)

The gateway's limits sit below the AWS quotas and are what a busy job meets first. They are settings, not code:

- **Per connection:** `rpm_limit` and `max_concurrency` (the per-process limiter) and the monthly budget, on AI
  providers > Connections (edit: administrator; `PATCH /admin/llm-connections/<key>`).
- **Per connection and model:** `tpm_limit`, the bulk and Dev shares and the prod guard (AA-1025), on
  `GET /admin/ai-gateway/capacity` and the capacity panel of the admin overview.
- Read-only SQL through the [ECS exec pattern](runbooks/ecs-exec-s3-mediated.md):
  `SELECT connection_key, enabled, rpm_limit, max_concurrency, monthly_budget_usd FROM shared.llm_provider_connection ORDER BY 1`
  and
  `SELECT connection_key, model_key, tpm_limit, bulk_pct, dev_pct, prod_guard FROM shared.llm_capacity_limit ORDER BY 1, 2`.

Rule of thumb: a `tpm_limit` above the account's AWS TPM for that model is wrong (AWS throttles first and the gateway
counts it as `throttled`); keep each `tpm_limit` at or below the table above. Record the values here when you change
them, with the date.

| Connection | rpm_limit | max_concurrency | tpm_limit per model | Read on |
|---|---|---|---|---|
| acc1 | none set | none set | no `llm_capacity_limit` row | 2026-11-29 (monthly cap 95 USD) |
| acc3 | none set | none set | no `llm_capacity_limit` row | 2026-11-29 (monthly cap 100 USD) |
| acc2 | none set | none set | no `llm_capacity_limit` row | 2026-11-29 (monthly cap 25 USD) |

Read 2026-11-29: the gateway sets no request, concurrency or token limit of its own on the three Bedrock connections,
only the monthly USD cap, so the AWS quotas in the table above are the only rate limit (no `tpm_limit` can exceed them).

## Request history

| Date | Account | Quota | Asked | Result | Note |
|---|---|---|---|---|---|
| 2026-10-16 | acc2 | L-7089DC7D Cohere Embed v4 global RPM | 20 to 2,500 | refused (case closed: "account history, usage patterns") | AA-856 / AA-862; the embed chain falls back to acc3, then acc1, then keyword search |
| 2026-10-31 | acc3 | Claude 5.x TPM | none (read only) | applied 0, AWS default 6,000,000 for Sonnet 5.5 | [quota snapshot](../audits/2026-10-31-S261-aws-bedrock-org-access/acc3-quota-snapshot-2026-10-31.md); the AWS case asks for the defaults back |
| 2026-11-09 | acc3, acc2 | the seven refused models and their quotas | access and quotas | open (two AWS Support cases, S274) | case notes in the S261 audit folder; no Service Quotas request was filed |
| 2026-11-12 | acc1 | none | none | every model at the AWS default, enough for Dev | S278 check before moving Bedrock serving to acc1 |
| 2026-11-29 | acc2 | L-7089DC7D | none (read only) | applied 2,000 = AWS default | the 20 RPM cap behind AA-862 is gone |

No quota increase request exists in Service Quotas for acc1 or acc3 (us-west-1, read 2026-11-29).

**OC-077** (ops calendar, tech lead, open since 2026-11-15): "Re-request Bedrock quotas on the infrastructure account in
small steps" (AA-862 follow-up, the Cohere Embed v4 RPM on acc2). The applied value is now the AWS default of 2,000 RPM,
a hundred times the 20 that caused AA-862, so no request is needed for Dev traffic. Close OC-077 with this read, or keep
it for a prod-sized step once prod traffic is known. **OC-078** (from 2026-12-01): batch inference on acc3 once it has
on-demand history; acc3 has none while it refuses.

## When to read again

- Before any paid batch or rerun wave that moves a model to another account.
- After an AWS quota change, a support case reply, or a move of an account between organizations (the 01/12/2026
  billing transfer of acc2, ops calendar OC-025; see the [failover drill](drills/llm-failover-drill.md#probe-before-and-after-the-billing-transfer-oc-025)).
- Every 30 days otherwise (`review_every_days`).
