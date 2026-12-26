---
id: OPS-03-game-day-cis-down
title: Run the CIS-down game day on Dev
description: Scale the Dev CIS API to zero for 10 minutes and back, check each add-on against its degraded-mode lines while CIS is down, and record the results per app. The scale step is run by the tech lead or with his approval, never by an agent on its own.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-cis-api, aa-cis-worker, tripplanner-lambda, aa-tripplanner, aa-crm-api, aa-crm-web, aa-booking-api, aa-booking-admin, aa-website]
last_reviewed: 2026-12-26
review_every_days: 90
last_tested: 2026-12-26
tested_where: dev-acc2
tested_evidence: docs/audits/2026-12-26-S324-game-day-photos/README.md
related: [ARCH-01-degraded-mode, OPS-03-gameday, OPS-02-cis, OPS-02-ecs, OPS-04, AA-1349]
---

# Run the CIS-down game day on Dev

> [!WARNING]
> Tested on Dev on 24/12/2026 (HTTP checks) and 25/12/2026 (HTTP and browser checks), photos on 26/12/2026. Check each step before following it
> in an incident.

This game day proves the "CIS API down" lines of the
[degraded mode page](../../architecture/degraded-mode.md) on Dev acc2. It stops only the ECS service
`aa-cis-dev-api` for 10 minutes. The CIS worker, the CIS admin web, the shared database and every other app keep
running.

> [!IMPORTANT]
> **Only the tech lead runs the scale steps (steps 4 and 8), or an agent with his approval for this run.** An agent
> never scales a service on its own. Steps 1 to 3 and the checks are read-only and may be run by the orchestrating
> agent.

## Before the day

1. Agree on a 30-minute window with the tech lead: 10 minutes down, plus set-up and recovery.
2. Freeze AA-CIS-App merges and `ship_wave` runs for the window. A CIS deploy during the window would start new api
   tasks and end the test.
3. Make one draft tour preview link in CIS (Content studio, a hand-made tour, "Preview") while CIS is up. Keep the
   link for check TP-3. The link lives 30 minutes, so make it just before the window.
4. Pick one CRM public trip page `/trip/<tourId>` and open it once before the window, so its answer is cached. Pick a
   second tour id that nobody opened in the last hour.
5. Create the evidence folder `docs/audits/<date>-S<nnn>-game-day-cis-down/` in a root worktree. Save each command's
   output there as `<check id>.txt`.

## Steps

Every AWS command is one line, with `--profile aa365-sso --region us-west-1` (WSL2 rule).

### 1. Check the account

```bash
aws sts get-caller-identity --profile aa365-sso --query Account --output text
```

- Expected: the acc2 account of the [account map](../../onboarding.md#account-map).
- Abort: any other account. Stop here.

### 2. Record the starting state of the CIS api

```bash
aws ecs describe-services --cluster aa-cis-dev-cluster --services aa-cis-dev-api aa-cis-dev-worker --query "services[].{name:serviceName,desired:desiredCount,running:runningCount,td:taskDefinition}" --profile aa365-sso --region us-west-1
curl -s https://api-cis.lumiguides.it.com/health
```

- Expected: api and worker each `running` = `desired` (1 on Dev), one task definition each; `/health` answers
  `"status":"ok"` with a `git_sha`.
- Verify: write the api `desired` value and the `git_sha` in the results table. Step 8 restores this value.
- Abort: a deployment in progress (two task definitions, or `running` ≠ `desired`). Wait for it, or move the day.

### 3. Check that nothing scales the api back up

The api has an Application Auto Scaling target whose minimum is the desired count. With no scaling policy, nothing
acts on it.

```bash
aws application-autoscaling describe-scaling-policies --service-namespace ecs --resource-id service/aa-cis-dev-cluster/aa-cis-dev-api --query "length(ScalingPolicies)" --profile aa365-sso --region us-west-1
aws application-autoscaling describe-scheduled-actions --service-namespace ecs --resource-id service/aa-cis-dev-cluster/aa-cis-dev-api --query "length(ScheduledActions)" --profile aa365-sso --region us-west-1
```

- Expected: `0` and `0`.
- Abort: any policy or scheduled action. Ask the tech lead; do not change the scaling target in this runbook.

### 4. Scale the CIS api to zero (tech lead)

Note the start time in UTC, then run:

```bash
aws ecs update-service --cluster aa-cis-dev-cluster --service aa-cis-dev-api --desired-count 0 --query "service.desiredCount" --profile aa365-sso --region us-west-1
aws ecs wait services-stable --cluster aa-cis-dev-cluster --services aa-cis-dev-api --profile aa365-sso --region us-west-1
```

- Expected: `0`, then the wait returns after the tasks drain (about 90 seconds: the api stop timeout).
- Verify: `curl -s -o /dev/null -w "%{http_code}\n" https://api-cis.lumiguides.it.com/health` answers 503.
- Rollback: step 8 at any time.

### 5. Run the checks while CIS is down

Run every row of the [checks table](#checks-while-cis-is-down) once, between minute 1 and minute 9. Record the
observed result and the UTC time in the [results table](#results). At minute 5, run step 2's `describe-services`
again: api `desired` must still be `0`.

Abort and go to step 8 at once if any of these happens:

- an app other than CIS fails a check marked "holds today" in a way that affects data (for example a CRM write fails);
- the api `desired` count is no longer 0 (something scaled it back: record it as a finding);
- the tech lead asks to stop.

### 6. Watch the alerts

Expected: the CloudWatch alarm `aa-cis-dev-api-service-short` goes to ALARM within 5 minutes of step 4 (measured 3 min
27 s on 25/12/2026) and its e-mail reaches the alerts topic and the chat channel. A small function publishes, every
minute, whether each service runs fewer tasks than desired; a desired count of 0 also counts as short, so a service
scaled to zero by mistake alarms too.

The older alarm `aa-cis-dev-api-no-healthy-task` (no healthy target behind the ALB) follows after 10 to 12 minutes, so it
stays OK in a window of 10 minutes or less. Both are ticket-severity state alarms: they mail again on OK after step 8. The
CIS api 5xx rate alarm is not expected to fire: with zero tasks the load balancer answers 503 itself, so there is no CIS
5xx to count.

Record the ALARM time and when the mail arrived. Read the state changes with one line:

```bash
aws cloudwatch describe-alarm-history --alarm-name aa-cis-dev-api-service-short --history-item-type StateUpdate --max-items 4 --query "AlarmHistoryItems[].[Timestamp,HistorySummary]" --output text --profile aa365-sso --region us-west-1
```

No ALARM 5 minutes after step 4 is a finding. Then read `aa-cis-dev-service-short-silent`: it alarms when the function
itself stopped publishing.

### 7. Keep the window at 10 minutes

At minute 10 move to step 8, whatever is left of the checks.

### 8. Scale the CIS api back (tech lead)

Use the `desired` value recorded in step 2 (1 on Dev):

```bash
aws ecs update-service --cluster aa-cis-dev-cluster --service aa-cis-dev-api --desired-count 1 --query "service.desiredCount" --profile aa365-sso --region us-west-1
aws ecs wait services-stable --cluster aa-cis-dev-cluster --services aa-cis-dev-api --profile aa365-sso --region us-west-1
curl -s https://api-cis.lumiguides.it.com/health
curl -s -o /dev/null -w "%{http_code}\n" https://api-cis.lumiguides.it.com/health/ready
```

- Expected: `1`; the wait returns; `/health` answers `"status":"ok"` with the **same** `git_sha` as step 2;
  `/health/ready` answers 200.
- Verify: `describe-services` shows `running` = `desired` and the task definition of step 2.
- Abort: no healthy task after 10 minutes. Follow [roll back the CIS API and worker](rollback-cis.md) to the task
  definition recorded in step 2.

### 9. Check the recovery

Run the [after-recovery checks](#after-recovery-checks), record them, and lift the merge freeze.

## Checks while CIS is down

The "Expected" column is the degraded-mode line named in "Line". A check whose line is a gap is expected to fail
in the way the line says: record what you see, so the follow-up has evidence.

| Check | App | What to do | Expected | Line |
|---|---|---|---|---|
| CIS-1 | CIS | `curl -s -o /dev/null -w "%{http_code}\n" https://api-cis.lumiguides.it.com/health` | 503 | - |
| CIS-2 | CIS | `describe-services` of step 2 for `aa-cis-dev-worker` | running 1: the worker keeps running | - |
| TP-1 | TripPlanner | `curl -s -o /dev/null -w "%{http_code}\n" "https://tripplanner.lumiguides.it.com/api/browse?resource=countries&_cb=<n>"` (a new number each time) | 200 | TP-C1 |
| TP-2 | TripPlanner | Open a tour page and the planner in a browser; add a stop | Page text, planner and photos work | TP-C1, TP-C2 |
| TP-3 | TripPlanner | Open the preview link made before the day | The site's own page "This page couldn't load right now" with "Try again" (HTTP 500 by design) | TP-C3 |
| TP-4 | TripPlanner | `curl -s https://tripplanner.lumiguides.it.com/api/health` | 200: the outage does not show here | TP-C5 (gap) |
| CRM-1 | Partner CRM | `curl -s https://partner-dev.lumiguides.it.com/crm/health/ready` after the next feed slot | 200, `membership_feed` and `entitlement_feed` = `failing` | CRM-C5 |
| CRM-2 | Partner CRM | Sign in to `https://crm.lumiguides.it.com` as the Dev E2E owner; open the pipeline, a trip, clients and the AA tours list; save one harmless edit on a test trip | All work | CRM-C1 |
| CRM-3 | Partner CRM | Open the Content studio from the agency picker, then Settings › Add-ons and the Trip planner settings | Studio and its Trip planner settings: "Content studio unavailable" with "Try again" (a raw 502 on a studio page that was already open is the gap); Add-ons: "cannot be shown right now" | CRM-C2 (gap), CRM-C3 |
| CRM-4 | Partner CRM | Open the cached `/trip/<tourId>`, then the uncached one | Cached page renders; uncached answers 500 | CRM-C5 |
| BK-1 | Booking | `curl -s -o /dev/null -w "%{http_code}\n" https://api-booking.lumiguides.it.com/booking/health/ready` | 200 | BK-C5 |
| BK-2 | Booking | Sign in to the staff admin; open a trip plan and a tour | Work, photos too | BK-C1, BK-C2, BK-C3 |
| WEB-1 | Website | `curl -s -o /dev/null -w "%{http_code}\n" https://partners.lumiguides.it.com/` | 200 | WEB-1 |

## After-recovery checks

| Check | What to do | Expected |
|---|---|---|
| R-1 | CIS `/health` and `/health/ready` (step 8) | 200, same `git_sha` as before |
| R-2 | `curl -s https://partner-dev.lumiguides.it.com/crm/health/ready` after the feeds' backoff | `membership_feed` and `entitlement_feed` back to `ok`; record how long it took |
| R-3 | Ask the orchestrator to read `crm.aa_catalog_state` and `shared.job` (queued and running counts) through its DB tool | The next catalog sync ends without an error class; no CIS job stuck from the window |
| R-4 | TP-2, CRM-3 and BK-2 again | Photos, studio, add-ons and Trip planner settings work again |
| R-5 | Every alarm that fired in step 6 (`aa-cis-dev-api-service-short`) | Back to OK within about 2 minutes of a healthy task; the OK mail arrives |

## Results

Copy this table into the evidence folder's `README.md` and fill it in. Then copy the summary row per app into the
"Tested log" below, set `last_tested`, `tested_where: dev-acc2` and `tested_evidence` in the front-matter, and run
`python3 tools/ops/drill_table.py render --write` in the same PR.

| Check | Expected | Observed | Time (UTC) | Pass / fail / gap confirmed | Evidence |
|---|---|---|---|---|---|
| Start | api desired = ?, `git_sha` = ? | | | | `step2.txt` |
| CIS-1 | 503 | | | | |
| CIS-2 | worker running 1 | | | | |
| TP-1 | 200 | | | | |
| TP-2 | text and photos work | | | | |
| TP-3 | "couldn't load right now", "Try again" | | | | |
| TP-4 | 200 | | | | |
| CRM-1 | feeds `failing`, ready 200 | | | | |
| CRM-2 | core CRM works | | | | |
| CRM-3 | studio error, clear messages | | | | |
| CRM-4 | cached renders, uncached 500 | | | | |
| BK-1 | 200 | | | | |
| BK-2 | works, photos too | | | | |
| WEB-1 | 200 | | | | |
| Alerts | `aa-cis-dev-api-service-short` in ALARM within 5 minutes of step 4, mail received | | | | |
| R-1 to R-5 | recovered | | | | |

## Tested log

| Date | Where | By | Evidence | TripPlanner | Partner CRM | Booking | Website |
|---|---|---|---|---|---|---|---|
| 2026-12-24 | dev-acc2 | orchestrating agent, tech lead approved (S321) | [audit](../../audits/2026-12-24-S321-game-day-cis-down/README.md) | text and browse 200, photos 503 (AA-1480), health stays 200 (gap); browser checks not run | ready 200, feeds failing then ok within 4 min; browser checks not run | ready 200; admin not run | 200 |
| 2026-12-24 (repeat, alarm only) | dev-acc2 | orchestrating agent, tech lead approved (S321) | [audit, repeat section](../../audits/2026-12-24-S321-game-day-cis-down/README.md#repeat-alarm-proof-aa-1481) | not checked | not checked | not checked | not checked |
| 2026-12-24 (repeat 2, wall clock window) | dev-acc2 | orchestrating agent, tech lead approved (S321) | [audit, repeat 2](../../audits/2026-12-24-S321-game-day-cis-down/README.md#repeat-2-wall-clock-evaluation-window-aa-1481-f-4) | not checked | not checked | not checked | not checked |
| 2026-12-25 (repeat 3) | dev-acc2 | orchestrating agent, tech lead approved (S322) | [audit, repeat 3](../../audits/2026-12-24-S321-game-day-cis-down/README.md#repeat-3-running-vs-desired-alarm-and-the-browser-checks-25-december-2026) | planner works, photos broken (AA-1480), preview shows the retry page | core CRM works, a note saved; studio and add-ons say unavailable | staff pages work | 200 |
| 2026-12-26 (repeat 4, photos) | dev-acc2 | orchestrating agent, tech lead approved (S324) | [audit](../../audits/2026-12-26-S324-game-day-photos/README.md) | photos load, also outside the CDN cache | core pages open; studio unavailable, so its photos were not observable | photos load | 200 |
