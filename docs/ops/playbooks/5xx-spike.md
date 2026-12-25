---
id: OPS-04-5xx-spike
title: 5xx spike on an API
description: Diagnose and stop a burst of 5xx answers from the CIS, Booking or CRM services, or errors from the TripPlanner Lambdas.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-cis-api, aa-booking-api, aa-crm-api, aa-crm-web, tripplanner-lambda]
last_reviewed: 2026-11-01
review_every_days: 90
related: [OPS-04, OPS-02-cis, OPS-02-booking, OPS-02-tp-lambda, OPS-04-queue-stuck, AA-870, AA-892]
---

# 5xx spike on an API

> [!WARNING]
> UNTESTED - written from the alarm definitions and logs as they are on 2026-10-28; not yet used in a real incident.

## Triggers

| Alarm | Fires when |
|---|---|
| `aa-*-dev-*-service-short` (the 7 ECS services behind the load balancer) | the service ran fewer tasks than desired, or its desired count is 0, for 3 minutes (service down; the first alarm to fire) |
| `aa-cis-dev-service-short-silent` | the function behind the `*-service-short` alarms stopped publishing: those alarms keep their last state, so check the services by hand |
| `aa-cis-dev-api-no-healthy-task`, `aa-booking-dev-no-healthy-task`, `aa-crm-dev-no-healthy-task`, `aa-crm-dev-web-no-healthy-task` (the Content studio is part of the web since AA-1036) | no healthy target behind the ALB (service down, or a running task that fails its health check); 10 to 12 minutes when the service has no task at all |
| `aa-tripplanner-dev-browse-errors`, `aa-tripplanner-dev-assembly-errors` | 3 or more Lambda errors in 5 minutes |
| `aa-tripplanner-dev-browse-throttles` | more than 5 throttles in 5 minutes, 2 of 3 periods |
| `aa-cis-dev-rds-*` (CPU, free storage, connections) | the shared database is the cause |
| EventBridge rule `aa-sec-dev-rds-instance-event` (e-mail `[aa-rds] aa-cis-dev-db: RDS-EVENT-...`) | the shared database shut down, restarted, stopped, failed, is recovering or is low on storage |
| `aa-ecosys-dev-nat-system-check-recover`, `aa-ecosys-dev-nat-instance-check-failed` | the NAT instance failed its system check (CloudWatch recovers it) or its guest OS check (reboot it): all private-subnet egress, the in-app check e-mails included, goes through it |

Since the S263 alert diet (AA-1025) there is no CloudWatch alarm on API 5xx, latency, unhealthy hosts or service CPU:
an app error that answers 5xx is a **Sentry** issue (CIS, Booking and Partner report to Sentry), an outage is the
`*-service-short` alarm (about 4 minutes), then the `*-no-healthy-task` alarm.

Also: a Sentry issue (free plan), or a person reporting a broken page. Exact conditions: the
[alarm catalog](../../generated/alarms.md).

## First 5 minutes

1. Confirm and scope it (read-only).

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" https://api-cis.lumiguides.it.com/health/ready
   curl -s https://api-booking.lumiguides.it.com/booking/health/ready
   curl -s -o /dev/null -w "%{http_code}\n" "https://tripplanner.lumiguides.it.com/api/browse?resource=countries"
   curl -s -o /dev/null -w "%{http_code}\n" https://partner-dev.lumiguides.it.com/crm/health
   curl -s -o /dev/null -w "%{http_code}\n" https://portal.lumiguides.it.com/api/healthz
   aws cloudwatch describe-alarms --state-value ALARM --profile aa365-sso --region us-west-1 --query "MetricAlarms[?!starts_with(AlarmName, 'TargetTracking')].[AlarmName,StateUpdatedTimestamp]" --output table
   ```

   Expected: `200` from each, and readiness JSON from Booking (checked 2026-10-28). One app failing points at that app;
   all of them failing points at RDS (the `[aa-rds]` event e-mail if it is down or stopped), the network (NAT recover
   alarm `aa-ecosys-dev-nat-system-check-recover`; NAT guest-OS alarm `aa-ecosys-dev-nat-instance-check-failed`:
   reboot the instance) or DNS.

2. Was there a deploy in the last hour? If yes, that is the first suspect.

   ```bash
   aws ecs describe-services --cluster aa-cis-dev-cluster --services aa-cis-dev-api aa-cis-dev-worker aa-booking-dev-api aa-crm-dev-api aa-crm-dev-web --profile aa365-sso --region us-west-1 --query "services[].{n:serviceName,td:taskDefinition,r:deployments[0].rolloutState,since:deployments[0].createdAt}" --output table
   ```

   Also: `gh run list -R AdventureAsia365-Ecosys/<repo> -L 5` for app repos and for AA-CIS-Infra (a Terraform apply can
   break access as well).

3. Read the errors.

   ```bash
   aws logs tail /ecs/aa-cis-dev --since 15m --filter-pattern '?ERROR ?Traceback ?"status=5"' --profile aa365-sso --region us-west-1
   aws logs tail /ecs/aa-booking-dev --since 15m --filter-pattern '?ERROR ?Traceback' --profile aa365-sso --region us-west-1
   aws logs tail /ecs/aa-crm-dev --since 15m --filter-pattern '?ERROR ?Traceback' --profile aa365-sso --region us-west-1
   aws logs tail /aws/lambda/aa-tripplanner-dev-browse --since 15m --filter-pattern '?ERROR ?Task' --profile aa365-sso --region us-west-1
   ```

## Decide

| Pattern | Action |
|---|---|
| Started with a deploy | Roll back: [CIS](../runbooks/rollback-cis.md), [Booking](../runbooks/rollback-booking.md), [TP Lambdas](../runbooks/rollback-tp-lambda.md), [Terraform](../runbooks/rollback-terraform.md). CRM API, web and portal: no runbook yet; until 2026-11-03 the portal can fall back to Vercel ([rollback-vercel](../runbooks/rollback-vercel.md)) |
| `AccessDenied` / `42501 permission denied` after an Infra apply or a migration | A grant or IAM change: roll back that change; for DB grants run the [isolation probe](../runbooks/isolation-probe.md) |
| `too many connections`, pool acquire timeouts, `aa-cis-dev-rds-connections-high` | Connection budget (C2.2): find the caller in the CIS ops check `rds_role_connections` (admin bell / alert e-mail, roles over 80 %); scale the noisy service down to its minimum, stop a runaway job ([queue stuck](queue-stuck.md)) |
| Tenant routes only (`/v1/...`), `aa817_tenant_pool_unavailable` in the log | Tenant pool or RLS: switch the route back to the admin pool ([feature flags](../feature-flags.md), break-glass C) |
| Slow, not failing | RDS CPU or a long query; a heavy job running - check the Jobs page |
| Only Bedrock/OpenAI-backed routes | Provider outage or quota: see [LLM cost spike](llm-cost-spike.md) for the routes, wait or switch the route |

## Close

- The alarm returns to `OK` (e-mail on OK, D-20); write the timeline in the incident issue
  ([incident response](../incident-response.md)). A missing alarm or log becomes an issue.
