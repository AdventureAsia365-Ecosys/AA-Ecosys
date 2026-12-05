---
id: GUIDE-01
title: "Onboarding: accounts and access"
description: Every account a new engineer or operator needs, who grants it, how to check it works, and the only AWS account-map table in the docs.
type: tutorial
status: draft
owner: nghiep
audience: [engineer, devops]
applies_to: [ecosystem]
last_reviewed: 2026-11-08
review_every_days: 90
related: [GUIDE-10, GUIDE-05, GUIDE-02, TPL-02, AA-897, AA-517]
---

# Onboarding: accounts and access

How the whole delivery system works: [engineering handbook](engineering-handbook.md).

This page lists the accounts you need to work on AA-Ecosys, who grants each one and the command or page that proves
it works. It also holds the **only** AWS account-map table in the docs; every other page links to
[Account map](#account-map). For the learning path (what to read and build in week one) open the
[new engineer guide](guides/new-engineer.md).

Today the team is the tech lead plus AI agents, so **the tech lead grants every access below**. Ask in one message
with the list of accounts you need.

## Account map

All infrastructure lives in **acc2**. acc3 hosts just the Bedrock "satellite" role that lets acc2 call chat models,
the Bedrock batch roles, a read-only Cost Explorer role and its own budget and cost anomaly alerts (ecosystem
architecture §4.3, §4.4). Workloads use these two accounts only; a third, the management account, holds the AA
organization and runs no workload (below). LLM chat calls run on Bedrock
in acc1 first and acc3 behind it: since 2026-11-12, while AWS blocks acc3 ([ADR 0001a](adr/0001a-retire-acc1-llm-on-acc3-only.md)
retired acc1 on 2026-10-28), acc1 serves them through one Bedrock invoker role (AA-1095, ADR 0001a Note S278; Terraform root `accounts/acc1-bedrock/`, applied by a
human; spend there is alert only, ADR 0001a Note S279), which the CIS and, since 2026-11-19, the CRM reply drafts
assume, each with its own ExternalId (AA-1138, ADR 0001a Note S285); since [ADR 0009](adr/0009-ai-platform-and-provider-gateway.md)
decision 14 (accepted 2026-10-31) acc2 may also serve chat models for eval, judge and validate stages once a model
passes the qualification ladder, and the direct Anthropic and OpenAI APIs are capped warm paths outside AWS.

**Target names ([ADR 0018](adr/0018-lean-aws-account-model.md), accepted 2026-10-31):** acc2 becomes `aa-nonprod`
and acc3 `aa-ai` when they join the AA-owned AWS organization; the new management account `aa-management` (created
2026-10-30, AA-1004) holds the organization and billing only, never a workload; `aa-prod` is created at go-live. The
organization root is applied (organization, OUs, SCPs, organization trail, budgets, Identity Center; checked
2026-11-01), and no workload account has joined yet. The management account is reached only through IAM Identity
Center: run `aws sso login --sso-session aa-mgmt-sso`, then use the profile `aa-mgmt`. Its ID is kept out of this
public repo; read it with `aws sts get-caller-identity --profile aa-mgmt`.

| Name | AWS account ID | Region | CLI profile | Holds | Notes |
|---|---|---|---|---|---|
| **acc2** - main | 005097885195 | us-west-1 | `aa365-sso` (Identity Center; `aa365-admin` / `default` = IAM user + MFA fallback and break-glass) | Everything: VPC, RDS, ECS, Lambda, API Gateway, S3, Cognito, SES, alarms, budgets | Member account under a reseller (TrueIDC); Bedrock chat models are blocked here, Cohere embeddings are allowed |
| **acc3** - LLM satellite (behind acc1 since 2026-11-12, while AWS refuses models here) | 786888028788 | us-west-1 | `nghiep_aa365` | Role `AA3-Bedrock-Invoker`, Bedrock batch roles, Cost Explorer reader `AA3-CostExplorer-Reader`, budget `aa3-llm-monthly-total` and cost anomaly alerts | Terraform root `accounts/acc3-bedrock/`, applied by a human |

History: acc1 (a personal account, ID 867490540162, profile `pqnghiep-admin`) was removed from the ecosystem on
2026-10-28 (AA-998). Its ID stays here only as the source for the public-repo leak pattern in the
[security baseline](security/baseline.md). Since 2026-11-11 it is the payer of acc3's organization (billing only), and
since 2026-11-12 it serves the Bedrock chat models through one invoker role only (AA-1095, ADR 0001a Note S278; the
app and Infra repos read its ID from a task environment variable and a repository secret, never a committed file).
Since 2026-11-13 the same root also holds a free, alert-only spend guard: budget `aa1-llm-monthly-total` (100 USD a
month, e-mail at 50/80/100 % actual and 100 % forecast) and a daily cost anomaly e-mail, never a stop (AA-1096, ADR
0001a Note S279). Never create any other resource there, route anything else to it or use it for other AA work.

> [!WARNING]
> The `default` profile points at **acc2** since AA-517 (2026-09-02). Before that it was a static key of another account and caused
> two wrong-account Secrets Manager writes. Do not point `default` anywhere else, and still pass `--profile` on every
> command.

The old Quanskill accounts and their `aa-dev`, `aa-stg`, `aa-prod` profiles (ap-southeast-1) are **not** part of
AA-Ecosys. Never deploy there.

Prod does not exist yet. It will be a separate RDS instance in its own AWS account, `aa-prod`
([ADR 0018](adr/0018-lean-aws-account-model.md), data standards C7.2a, decision D-17), dated when go-live is set (AA-880). Dev holds **test data only** (D-01).

## Accounts you need

| # | Account | What for | Granted by | Check it works |
|---|---|---|---|---|
| 1 | **AWS acc2** (Identity Center user, MFA at sign-in) | CLI reads, ECS exec, Terraform plan | Tech lead | `aws sts get-caller-identity --profile aa365-sso` prints the acc2 ID |
| 2 | AWS acc3 | Only for the Bedrock satellite Terraform root `accounts/acc3-bedrock/` | Tech lead, rarely needed | `aws sts get-caller-identity --profile nghiep_aa365` prints the acc3 ID |
| 3 | **GitHub** org `AdventureAsia365-Ecosys` | Code, PRs, CI | Tech lead (org owner) | You can push branches to `AA-Ecosys`, `AA-CIS-Infra` and the four app repos (`AA-CIS-App`, `AA-Booking`, `AA-TripPlanner-Web`, `AA-Partner`). The app repos are public; the root repo is public for now (ADR 0014 amendment) |
| 4 | **CIS staff account** (Cognito WORKFORCE) | Admin console, Booking admin | An owner, on CIS admin → Platform → Staff | The invite e-mail arrives; "Sign in with company email" works |
| 5 | ~~Vercel team~~ | Not needed: no Vercel project is left. Every frontend runs on ECS (the tenant portal since October 2026, the two staff admins since 2026-11-07, TripPlanner behind CloudFront since 2026-11-08); frontend deploy logs are in each repo's GitHub Actions deploy workflow and in CloudWatch Logs `/ecs/<service>` (covered by row 1) | — | — |
| 6 | **Linear** workspace and team `AA_Ecosys` | Work items | Tech lead | You see the four projects (see the [PM guide](guides/pm.md)) |
| 7 | Notion workspace `AA_Ecosys`, page Program Brain | Session memory (`memory.md`) | Tech lead | You can open Program Brain → memory.md |
| 8 | Jira (Adventure Asia site, projects PR, KAN, CON) | Requests from the business owner | The tech lead asks the business owner | You can read the PR project |
| 9 | Sentry org | Error reports for CIS | Tech lead | You see projects `aa-cis-api` and `aa-cis-frontend` |
| 10 | Google Drive folder AdventureAsia | Files shared with the business owner, photo originals | Tech lead | You can open the folder |

Use your `@adventure.asia` address everywhere. GitHub requires 2FA for the org; use an authenticator app or a
passkey, never SMS (AA-867).

## Set up the AWS CLI

1. Install AWS CLI v2 inside WSL2 (Ubuntu), not in Windows.
2. The tech lead gives you an Identity Center user of the company organization with a permission set on acc2. Name the
   acc2 profile **`aa365-sso`** (`sso_session = aa-mgmt-sso`, `region = us-west-1`): every doc, skill and script uses
   that name, and the tools read `AA_AWS_PROFILE` first. Sign in once a day with
   `aws sso login --sso-session aa-mgmt-sso --no-browser`. The CLI asks for no code; MFA is the Identity Center browser
   sign-in, which the company Identity Center must require every time (the AA-1004 Infra policies that admit this
   permission set are applied only after that is verified). The IAM-user profile
   `aa365-admin` (MFA) is the tech lead's fallback and break-glass path only (AA-1004, S305).
3. Check it:

   ```bash
   aws sts get-caller-identity --profile aa365-sso
   ```

   Expected: `"Account"` is the acc2 ID in the [account map](#account-map). Anything else: stop and fix the profile.
4. Terraform and boto3 need the session as environment variables. Never run a bare `export $(…)`: if the inner
   command fails or prints nothing, `export` prints your whole environment, tokens included (S244). Run the tool
   through `env` instead, inside `bash -c`, and stop when the credentials are missing:

   ```bash
   bash -c 'C=$(aws configure export-credentials --profile aa365-sso --format env-no-export </dev/null); grep -q "^AWS_ACCESS_KEY_ID=" <<<"$C" || exit 1; env -u AWS_PROFILE $(tr "\n" " " <<<"$C") terraform plan'
   ```

   Expected: the plan runs. If the session has expired, run `aws sso login --sso-session aa-mgmt-sso --no-browser`
   and try again.

Rules that bite on day one (full list in [STYLE](STYLE.md#commands)):

- **One AWS CLI command per line.** A `\` line continuation hangs WSL2.
- Always pass `--profile` and `--region`.
- Run `aws sts get-caller-identity --profile aa365-sso` before any command that creates or changes something.
- Never print a secret value (`get-secret-value`) into a terminal you share, a chat or a file. Secret **names** are fine.
- Reach the database only through the S3-mediated ECS exec pattern over SSM, never SSH and never a public endpoint
  (`skill/aa-cis-schema`, data standards DM-8.8).

## Set up git and the workspace

1. Sign in once with `gh auth login`, then clone into WSL, never a Windows UNC path (`\\wsl.localhost\...` gives "dubious ownership" errors):

   ```bash
   mkdir -p ~/projects/AA-Ecosys && cd ~/projects/AA-Ecosys
   gh repo clone AdventureAsia365-Ecosys/AA-Ecosys .
   gh repo clone AdventureAsia365-Ecosys/AA-CIS-App apps/AA-CIS-App
   gh repo clone AdventureAsia365-Ecosys/AA-Booking apps/AA-Booking
   gh repo clone AdventureAsia365-Ecosys/AA-TripPlanner-Web apps/AA-TripPlanner-Web
   gh repo clone AdventureAsia365-Ecosys/AA-Partner apps/AA-Partner
   gh repo clone AdventureAsia365-Ecosys/AA-CIS-Infra infra/AA-CIS-Infra
   ```

2. Each folder is its own repo with its own `.git`. The root repo `AA-Ecosys` uses `master`; the five others use
   `main`.
3. Scratch files go in `.tmp-session/` inside the workspace (git-ignored), never in your home folder.

## Get a CIS staff account

1. An owner (today the tech lead) adds you on CIS admin → **Platform → Staff** with your `@adventure.asia` e-mail and a
   role (`admin`, `reviewer` or `content`; a Booking role if you need the Booking admin).
2. You get an invite e-mail. Open `https://aa-cis.lumiguides.it.com`, choose **Sign in with company email** and type
   the one-time code sent to you (sign-in page `staff-auth.lumiguides.it.com`, ADR 0006a).
3. Only owners change roles. If your role looks wrong, ask the tech lead. The legacy password form is off since
   2026-10-22 (AA-816).

## Leaving or changing role

An owner disables the staff row (never deletes it; history stays) and the tech lead removes the AWS identity, GitHub
membership and SaaS seats in the same session. The quarterly access review (data standards DM-8.10) checks
that nothing was missed.

## Related

- [New engineer guide](guides/new-engineer.md), [DevOps guide](guides/devops.md)
- [Agent instruction index](agents.md)
- [Style guide](STYLE.md), [glossary](glossary.md)
