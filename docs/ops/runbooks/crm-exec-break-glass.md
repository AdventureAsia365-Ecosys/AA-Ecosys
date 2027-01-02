---
id: OPS-05-crm-exec-break-glass
title: Open ECS exec into a CRM service for one session (break-glass)
description: How the tech lead turns ECS exec on for the CRM API or web for one bounded window and off again, now that it is off by default (AA-1440), and how to prove it is closed.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops]
applies_to: [aa-crm-api, aa-crm-web]
last_reviewed: 2027-01-02
review_every_days: 90
last_tested: 2027-01-02
tested_where: dev-acc2
tested_evidence: "Tested log in this page; service and running task read back with exec off"
related: [OPS-05-ecs-exec, OPS-02-ecs, AA-1440]
---

# Open ECS exec into a CRM service for one session (break-glass)

ECS exec is **off** on `aa-crm-dev-api` and `aa-crm-dev-web` (AA-1440). An exec session runs with the CRM task role,
which can decrypt every agency's data and reach their connected mailboxes, so a shell in that container sees everything.
Routine checks do not need it: read-only SQL runs in the one-off read task
([task mode](ecs-exec-s3-mediated.md#crm-api-task-mode-no-ecs-exec)). This page is for the rare case nothing else can
answer, for example an incident that needs the live process, a script that must write, or a script that needs the task
role.

Owner: **the tech lead only**, with the admin profile (`aa365-sso`; `aa365-admin` if Identity Center is down). The agent
session role (`aa365-agent`) and the CIS deploy role are denied ECS exec into any task tagged `App=crm`, so an agent
cannot open the window or use it through those roles.

## What makes exec work, and what closes it

| Layer | Off (default) | On (window) |
|---|---|---|
| Service flag `enableExecuteCommand` | `false` | `true`, for tasks started **after** the change |
| Task role `ssmmessages:*` and exec session logs | not granted | granted |
| Switch | `crm_api_execute_command_enabled` / `crm_web_execute_command_enabled` = `false` | `true` |

Both variables live in AA-CIS-Infra `accounts/aa365/crm_variables.tf`. They are passed to `modules/environment` and
default to off. Never set them in `terraform.tfvars`: a window opens only through `-var` on one apply.

## Open the window

1. Write down why, the service, and the planned end time in the session log before you start.
2. Check that the CRM job table is idle: a new deployment restarts the in-process worker. Use the CRM Jobs page, or
   `/crm/health/ready`.
3. Run the plan from an up-to-date AA-CIS-Infra `main` checkout, never a lane worktree. Use the credential recipe in
   `docs/onboarding.md` (Account map / Terraform), with `terraform plan` replaced by:
   `terraform apply -target=module.environment.aws_ecs_service.crm_api -target=module.environment.aws_iam_role_policy.crm_ecs_task -var crm_api_execute_command_enabled=true`
   (for the web: `aws_ecs_service.crm_web`, `aws_iam_role_policy.crm_web_ecs_task`, `crm_web_execute_command_enabled`).
   Set `TF_VAR_bedrock_acct_payer_id` first (the acc1 account ID from the account map; CI reads it from a repo secret).
   Without it the plan also replaces the task definition and drops the CRM's AI route through acc1.
   Read the plan: only the service flag and the task policy change ("0 to add, 2 to change, 0 to destroy"). Anything
   else: do not apply.
4. Start a task that has the agent:
   `aws ecs update-service --cluster aa-cis-dev-cluster --service aa-crm-dev-api --force-new-deployment --profile aa365-sso --region us-west-1`,
   then `aws ecs wait services-stable --cluster aa-cis-dev-cluster --services aa-crm-dev-api --profile aa365-sso --region us-west-1`.
5. Use it. A script runs with `ECSX_MODE=local ECSX_SERVICE=aa-crm-dev-api tools/ecs/ecsx.sh <script.py>`. Every session
   is logged to `/ecs/aa-cis-dev/exec-sessions` (365 days). Never print environment or secret values.

A CI **Terraform Apply** during the window closes it again, because the variable defaults to off. Do not run one until you
are done.

## Close the window

1. The same targeted apply **without** `-var` (the default is off), with `TF_VAR_bedrock_acct_payer_id` still set:
   `terraform apply -target=module.environment.aws_ecs_service.crm_api -target=module.environment.aws_iam_role_policy.crm_ecs_task`
2. Replace the task that still has the agent: the same `update-service --force-new-deployment` and `wait services-stable`
   as above.
3. Prove it is closed, using the newest task:
   `aws ecs describe-services --cluster aa-cis-dev-cluster --services aa-crm-dev-api --profile aa365-sso --region us-west-1 --query 'services[0].enableExecuteCommand'`
   must print `false`, and
   `aws ecs execute-command --cluster aa-cis-dev-cluster --task <newest task arn> --container api --interactive --command "true" --profile aa365-sso --region us-west-1`
   must fail with "execute command was not enabled when the task was run".
4. Write the end time and the result of step 3 in the session log and in the table below.

## Tested log

| Date | Where | By | What |
|---|---|---|---|
| 01/01/2027 | `aa-crm-dev-api` | the agent, approved by the tech lead (S330, AA-704) | Open 05:50 to 06:19 UTC for two capped rounds of the agency assistant (0.04 USD). Closed: service flag and the running task both `false`. The direct `execute-command` proof was not run: the workspace shell guard (ECS-1) keeps it for the tech lead |
| 02/01/2027 | `aa-crm-dev-api` | the agent, approved by the tech lead for one use (S331, AA-704) | Open 08:48 to 09:16 UTC for the red-team round of the agency assistant on the synthetic agency: 51 questions, 0.03 USD, no data leak. Closed: service flag and the running task both `false`, no `ssmmessages` in the task role. The direct `execute-command` proof stays with the tech lead (ECS-1) |
