---
id: OPS-03-game-day-cis-down-2026-12-24
title: CIS-down game day on Dev, 24 December 2026
description: "First run of the CIS-down game day: the Dev CIS API was scaled to zero for about 9 minutes; the HTTP checks of each add-on, the photo gap, the alert gap and the recovery are recorded here."
type: report
status: draft
owner: nghiep
audience: [cto, engineer, devops, agent]
applies_to: [aa-cis-api, aa-cis-worker, aa-tripplanner, aa-crm-api, aa-booking-api, aa-website]
last_reviewed: 2026-12-25
review_every_days: 90
related: [OPS-03-game-day-cis-down, ARCH-01-degraded-mode, AA-1349, AA-1480, AA-1481]
---

# CIS-down game day on Dev, 24 December 2026

Run by the orchestrating agent with the tech lead's approval for this run (S321, decision at 13:00), following
[the game day runbook](../../ops/runbooks/game-day-cis-down.md). Only `aa-cis-dev-api` was stopped. The CIS worker,
the shared database and every other app kept running. Window: scaled to 0 at 07:44:26Z, back to 1 at 07:53:22Z, healthy
at 07:54:39Z (about 9 minutes down).

This run covers the HTTP checks. The browser checks (TP-2 planner, TP-3, CRM-2, CRM-3, BK-2) and CRM-4 were not run:
they need signed-in browser sessions prepared before the window, and CRM-4 needs a CRM tour id (a CIS tour id answers
404). They stay open for the next run.

## Results

| Check | Expected | Observed | Time (UTC) | Pass / fail / gap confirmed | Evidence |
|---|---|---|---|---|---|
| Start | api desired = 1, `git_sha` recorded | desired 1, running 1, one deployment, task def 1448, `git_sha` 2fb88042; no scaling policy or scheduled action | 07:41 | pass | `step1.txt`, `step2.txt`, `step3.txt` |
| CIS-1 | 503 | 503 | 07:44:54, 07:45:03 | pass | `checks-1.txt` |
| CIS-2 | worker running 1 | worker 1/1, api 0/0 | 07:45:03 | pass | `checks-1.txt` |
| TP-1 | 200 | 200 (three times, new cache-buster each) | 07:45, 07:53 | pass | `checks-1.txt`, `checks-3.txt` |
| TP-2 | text works, photos broken | home page 200; an AA photo URL on the CIS API host answered 503; planner not opened | 07:45 | gap confirmed (photos), planner not run | `checks-1.txt` |
| TP-3 | "not available right now" | not run | - | not run | - |
| TP-4 | 200 | 200 | 07:45 | pass (the outage does not show here: gap TP-C5 confirmed) | `checks-1.txt` |
| CRM-1 | feeds `failing`, ready 200 | ready 200; `membership_feed` failing at 07:45, `entitlement_feed` failing by 07:48 | 07:45, 07:48 | pass | `checks-1.txt`, `checks-2.txt` |
| CRM-2 | core CRM works | not run | - | not run | - |
| CRM-3 | studio error, clear messages | not run | - | not run | - |
| CRM-4 | cached renders, uncached 500 | not run (needs a CRM tour id) | - | not run | - |
| BK-1 | 200 | 200 | 07:45, 07:53 | pass | `checks-1.txt`, `checks-3.txt` |
| BK-2 | works, photos broken | not run | - | not run | - |
| WEB-1 | 200 | 200 | 07:45 | pass | `checks-1.txt` |
| Alerts | CIS alarms fired | no CloudWatch alarm in ALARM and no alarm state change from 07:44Z to 07:53Z | 07:48, 07:53 | fail: finding F-1 | `checks-2.txt`, `checks-3.txt` |
| R-1 | 200, same `git_sha` | `/health` ok with `git_sha` 2fb88042, `/health/ready` 200, task def 1448 | 07:54:39 | pass | `step8.txt` |
| R-2 | feeds back to `ok` | both `ok` | 07:57 | pass (back within about 4 minutes of recovery) | `recovery.txt` |
| R-3 | no CIS job stuck | `shared.job`: 0 queued, 0 running, 0 failed since 07:44Z | 07:57 | pass | `r3.txt` |
| R-4 | photos work again | the same kind of photo URL answers 302 (to storage) | 07:58 | pass (photos only; studio and settings not run) | `recovery.txt` |
| R-5 | fired alarms back to OK | none fired | - | n/a (see F-1) | - |

## Findings

- **F-1 (alerts):** stopping the CIS API for 9 minutes raised no CloudWatch alarm. The runbook counts "no alert after
  10 minutes" as a finding. Follow-up: an alarm on the CIS API ALB healthy host count (or the API Gateway 5xx rate) that
  reaches the ops topic within 5 minutes, proven by the next game day.
- **F-2 (photos, known gap):** AA photos are served from the CIS API host, so they break in every add-on while CIS is
  down (503 observed). Tracked in AA-1480 (serve photos through CloudFront and S3).
- **F-3 (TripPlanner health):** TripPlanner `/api/health` stays 200 while CIS is down (gap TP-C5 of the degraded mode
  page, confirmed).

## Repeat: alarm proof (AA-1481)

Same day, after Infra PR #1265 (service-down alarms treat missing data as breaching, 60 s x 5) was applied
(Terraform Apply run 51547063213). Only the alert path was checked; the add-on checks above were not repeated.

| Step | Observed | Time (UTC) | Result |
|---|---|---|---|
| Before | `aa-cis-dev-api-no-healthy-task` OK, `TreatMissingData` breaching; api desired 1, task def 1448 | 08:56:19 | pass |
| Scale to 0 | desired 0 (tech lead approved) | 08:56:31 | - |
| Metric | last `HealthyHostCount` datapoint (Minimum 1) at 08:55, none after | 08:55 | - |
| ALARM | alarm OK -> ALARM | 09:08:25 | pass (fired), slow: 11 min 54 s after the scale-down |
| Scale to 1 | desired 1; services-stable | 09:08:36, 09:09:27 | pass |
| OK | alarm ALARM -> OK, `/health` 200, same task def 1448 | 09:12:25 | pass (3 min after a healthy task) |

- **F-1 closed:** a CIS API at zero tasks now raises the ticket alarm and its OK.
- **F-4 (new, alert delay):** the alarm took about 12 minutes, not the 5 minutes the follow-up asked for. The metric
  stops publishing when the service has no target, and CloudWatch evaluates a stopped series later than one with real
  values. Follow-up (AA-1481): a signal that publishes a value at zero tasks (for example the ECS running task count
  against the desired count), then repeat this check.

## Repeat 2: wall clock evaluation window (AA-1481 F-4)

AA-CIS-Infra #1270 (merged b19d15f6, Terraform Apply 51575106879: 7 alarms updated in place) moved the 7 service-down
alarms from a sliding window to a wall clock evaluation window and from 5 to 3 periods of 60 s. The lane expected ALARM
about 4 minutes after the last healthy minute. The tech lead approved this repeat of step 4 (S321).

| Step | What | Time (UTC) | Result |
|---|---|---|---|
| Before | desired 1, running 1, task def 1448, rollout COMPLETED; `/health` 200; alarm OK | 11:31 | - |
| Scale to 0 | `aa-cis-dev-api` desired 0 | 11:32:03 | - |
| Metric | last `HealthyHostCount` datapoint (Minimum 1) at 11:31, none after | 11:31 | - |
| ALARM | alarm OK -> ALARM | 11:42:50 | fired, **10 min 47 s** after the scale-down: target 5 min missed |
| Scale to 1 | desired 1; services-stable | 11:45:51, 11:47:00 | pass (`/health` 502 for under a minute while the target registered, then 200, task def 1448) |
| OK | alarm ALARM -> OK | 11:50:50 | pass (about 4 min after the task was stable) |

- **Correction (same evening):** the wall clock window was never in effect. The next Terraform Apply
  (51582922818) planned `evaluation_window` again on all 7 alarms: CloudWatch did not keep it. This repeat therefore
  measured only `evaluation_periods` 3 on the default sliding window. AA-CIS-Infra #1272 turns the block off
  (`wall_clock_window` default false), and the next apply (51584636816) shows no changes.
- **F-4 stays open.** Three periods instead of five cut about 1 minute (11 min 54 s -> 10 min 47 s). A series that stops
  publishing is still evaluated about 10 minutes late, whatever the window. The fix needs a signal that keeps
  publishing a value at zero tasks. The next candidate is a running-vs-desired task count metric, published every
  minute by a scheduled function. It costs about 0.30 USD per metric per month, about 2.10 USD for the 7 services.
  That is new spend, so the tech lead decides. The 3-period change stays: it is free and slightly faster, and its OK comes on time.

## Repeat 3: running-vs-desired alarm and the browser checks (25 December 2026)

AA-CIS-Infra #1273 (Terraform Apply 51690321742: 16 added, 0 changed, 0 destroyed) publishes a 0/1 value per ECS service
every minute and alarms after 3 short minutes. The tech lead approved this repeat (S322). It also ran the browser checks
that the first run left open.

| Step | Observed | Time (UTC) | Result |
|---|---|---|---|
| Before | desired 1, running 1, one deployment, task def 1448, `git_sha` 2fb88042; CIS job table idle, no deploy running, both alarms OK | 00:21 to 00:22 | - |
| Scale to 0 | desired 0; `/health` 503 at 00:22:58 | 00:22:36 | - |
| ALARM | `aa-cis-dev-api-service-short` OK -> ALARM, alarm action executed | 00:26:03 | pass: **3 min 27 s** after the scale-down (target 5 min) |
| Scale to 1 | desired 1; stable 00:27:38; `/health/ready` 200, same `git_sha` and task def 1448 | 00:26:28, 00:27:41 | pass |
| OK | `aa-cis-dev-api-service-short` ALARM -> OK | 00:29:03 | pass (1 min 22 s after ready) |

CIS answered no request for about 5 minutes. The window was cut short because every check and the alarm were done.
`aa-cis-dev-api-no-healthy-task` stayed OK in this short window, as expected (it needs 10 to 12 minutes).

| Check | Observed while CIS was down | Pass / fail / gap confirmed |
|---|---|---|
| CIS-1, CIS-2 | 503; worker 1/1 | pass |
| TP-1, TP-4, BK-1, WEB-1 | 200 | pass (TP-4: gap TP-C5 confirmed) |
| TP-2 | tour page text complete, 9 of its 31 images broken; the planner opens, lists tours and "Plan this route" builds a trip | gap confirmed (photos), planner pass |
| TP-3 | HTTP 500 with the site's own page "This page couldn't load right now", "Try again" and "Home" | pass as designed; the expected text of the runbook was wrong (F-5) |
| CRM-1 | ready 200, both feeds `failing` | pass |
| CRM-2 | pipeline, a trip, clients and AA prices open; a note saved on a test trip (201) | pass |
| CRM-3 | studio pages show "Content studio unavailable" with "Try again"; Add-ons: "Your add-ons cannot be shown right now"; the Trip planner settings page is a studio page and shows the same studio message | pass |
| CRM-4 | cached trip page 200; uncached page HTTP 500 "This page couldn't load" | pass |
| BK-2 | Today, a tour's price setup and trip cases open | pass; the pages opened show no AA photo, so BK-C3 was not observed |
| R-1 to R-5 | same `git_sha`; feeds `ok` by 00:29:20; photos, preview, studio, add-ons and the uncached trip page work again; alarm OK | pass |

- **F-4 closed:** the ops topic is told of a CIS API at zero tasks in 3 min 27 s, in place of 10 to 12 minutes.
- **F-5 (wording):** the degraded mode page and the runbook said the preview link shows no error page. By design it is
  the retryable error page of that route, with HTTP 500. Both pages are corrected.
- **Not proven here:** a task that crashes while desired stays 1. The function's tests cover it (running below desired).
- The test tour behind the TP-3 link was synthetic and never published; it was retired after the run.

Evidence: `repeat3-http-*.txt`, `repeat3-browser-*.txt`, `repeat3-alarm-history.txt`.
