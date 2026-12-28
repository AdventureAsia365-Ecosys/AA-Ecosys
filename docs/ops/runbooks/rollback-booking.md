---
id: OPS-02-booking
title: Roll back the Booking API
description: Point aa-booking-dev-api back to the last good task-definition revision when a Booking deploy is healthy to ECS but wrong for users.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-booking-api]
last_reviewed: 2026-10-28
review_every_days: 90
last_tested: untested
tested_where: null
tested_evidence: null
related: [OPS-02-ecs, OPS-02-cis, OPS-04, OPS-10-deploy-gate, AA-869, AA-892, AA-1023]
---

# Roll back the Booking API

The shared, parameterised procedure (and its helper `tools/ops/ecs_rollback.sh`, which runs steps 1-6 below) is
[roll back any ECS service](rollback-ecs.md); this page keeps the Booking facts.

> [!WARNING]
> UNTESTED - do not follow in an incident without checking each step.
> The same procedure was drilled on CIS (S241, [rollback-cis](rollback-cis.md)); on Booking only the read-only
> steps 1-3 were run (2026-10-19). Set `status: active` after the first real run.

## Automatic rollback first (AA-1193)

Deploy Dev (`deploy-dev.yml`) rolls `aa-booking-dev-api` back by itself when its post-deploy verify is red on `main`:
job `rollback` re-runs the deploy job guard (task counts, then the OIDC deploy gate), moves the service to the revision
it ran before the deploy, waits `services-stable`, checks that `/booking/health` answers the previous commit, then
alerts the ops topic and keeps the `deploy-smoke-red` issue. Details, refusals and the drill:
[roll back any ECS service](rollback-ecs.md), section "Automatic rollback after a red post-deploy check". The CRM API
(AA-Partner `deploy-dev.yml`, `aa-crm-dev-api`, `/crm/health`) works the same way. Use this page by hand when the run
says `not rolled back (held by the deploy gate: ...)` (once the deploy-blocking job is done), `not rolled back
(refused: ...)` or `ROLLBACK FAILED`, or when the problem showed up after the verify passed.

## When to use

- Trigger: a Booking deploy finished (rollout `COMPLETED`) but `/booking/*` routes misbehave, or
  a Sentry error burst or `aa-booking-dev-no-healthy-task` right after a deploy.
- Not for:
  - a deploy that never became healthy: the ECS circuit breaker (enabled, with rollback) handles it;
  - the Booking admin frontend: ECS `aa-booking-dev-admin`, [rollback-ecs](rollback-ecs.md) (it left Vercel with AA-911);
  - a bad `bk-NNN` migration: migrations only go forward (see [DB Migrate](db-migrate.md)).

## Preconditions

- Access: profile `aa365-sso` (Identity Center session; renew with `aws sso login --sso-session aa-mgmt-sso --no-browser`; `aa365-admin` with MFA is the fallback), region `us-west-1`.
- Jobs: a rollback restarts the container like a deploy. Since AA-993 G5 the Booking deploy gate
  (`GET /booking/ops/deploy-gate`) blocks only while a retention job (`bk_retention_job`,
  `bk_retention_inbox_redact`, `bk_retention_notifications`, `bk_retention_case_text`, `bk_retention_audit_redact`) runs or is queued due within 15 minutes. Check `booking.job` for those kinds (a
  read-only DB Migrate `run-script`) before step 5. If one runs and the incident is SEV1, the tech lead decides
  ([deploy-gate override](deploy-gate-override.md)).
- Image: ECR `aa-booking-dev-api` is IMMUTABLE, tags are the full git SHA, and the lifecycle rule keeps only the
  **last 10 images**. Older revisions may have no image.
- Booking has one service (`aa-booking-dev-api`, container `api`); its worker runs in the same process.
- Cost: 0 USD.

```bash
aws sts get-caller-identity --profile aa365-sso
```

Expected: the acc2 account from the [account map](../../onboarding.md#account-map).

## Steps

1. Read the running revision and SHA.

   ```bash
   aws ecs describe-services --cluster aa-cis-dev-cluster --services aa-booking-dev-api --profile aa365-sso --region us-west-1 --query "services[0].{td:taskDefinition,r:deployments[0].rolloutState}" --output table
   curl -s https://api-booking.lumiguides.it.com/booking/health
   ```

   Expected: `COMPLETED`; `/booking/health` shows `git_sha`.
   Rollback: none - read-only.

2. List recent revisions with their image SHA and pick the newest one with a different, good SHA.

   ```bash
   for r in $(aws ecs list-task-definitions --family-prefix aa-booking-dev-api --sort DESC --profile aa365-sso --region us-west-1 --query "taskDefinitionArns[:6]" --output text); do echo "${r##*/} $(aws ecs describe-task-definition --task-definition $r --profile aa365-sso --region us-west-1 --query 'taskDefinition.containerDefinitions[0].image' --output text | sed 's/.*://')"; done
   ```

   Expected: lines like `aa-booking-dev-api:<rev> <40-char sha>`.
   Verify: the SHA is the commit before the bad PR in AA-Booking `main`.
   Rollback: none - read-only.

3. Check the image still exists.

   ```bash
   aws ecr describe-images --repository-name aa-booking-dev-api --image-ids imageTag=<good-sha> --profile aa365-sso --region us-west-1 --query "imageDetails[0].imagePushedAt" --output text
   ```

   Expected: a timestamp. `ImageNotFoundException`: the image expired (10-image rule); fix forward instead.
   Rollback: none - read-only.

4. Compare configuration. Booking Deploy Dev copies the family's **latest** revision (so Terraform env and
   secrets changes reach the task), which means an older revision can carry an older configuration.

   ```bash
   aws ecs describe-task-definition --task-definition aa-booking-dev-api:<target-rev> --profile aa365-sso --region us-west-1 --query "taskDefinition.containerDefinitions[0].[environment[].name, secrets[].valueFrom]" --output json
   ```

   Expected: same names and secret references as the current revision. A difference: the tech lead decides.
   Rollback: none - read-only.

5. Point the service at the target revision and wait.

   ```bash
   aws ecs update-service --cluster aa-cis-dev-cluster --service aa-booking-dev-api --task-definition aa-booking-dev-api:<target-rev> --profile aa365-sso --region us-west-1 --query "service.deployments[0].rolloutState" --output text # WRITE
   aws ecs wait services-stable --cluster aa-cis-dev-cluster --services aa-booking-dev-api --profile aa365-sso --region us-west-1
   ```

   Expected: `IN_PROGRESS`, then the wait returns.
   Verify: step 6.
   Rollback: the same command with the revision from step 1.

6. Verify live.

   ```bash
   curl -s https://api-booking.lumiguides.it.com/booking/health
   curl -s https://api-booking.lumiguides.it.com/booking/health/ready
   ```

   Expected: `git_sha` = the good SHA; ready shows `"db":"ok"` and the current `schema_version` (an old build must
   still accept the newer `bk-NNN`; if ready fails on the schema, roll forward instead).
   Rollback: step 5 with the revision from step 1.

7. Revert the bad PR on AA-Booking `main`; Deploy Dev then registers a fresh revision from the latest one.

## Verify the result

- Service `COMPLETED`, `/booking/health` reports the good SHA, `/booking/health/ready` 200,
  no new Sentry errors on the changed routes.

## Roll back or abort

- Step 5 is undone by pointing the service at the revision from step 1.
- Abort when step 3 or 4 fails: fix forward with a revert PR instead.

## Escalation

- [Incident response](../incident-response.md). Booking holds customer records (test data only on Dev, D-01).

## Tested log

| Date | Where | By | Evidence | Result |
|---|---|---|---|---|
| 2026-10-19 | dev-acc2, read-only steps 1-3 | Claude Code | `docs/audits/2026-10-19-S243-ops-runbooks/readonly-checks.md` | read-only only; write steps untested |
