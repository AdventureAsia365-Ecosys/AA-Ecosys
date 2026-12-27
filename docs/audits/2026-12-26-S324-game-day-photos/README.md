---
id: OPS-03-game-day-photos-2026-12-26
title: "CIS-down game day, photos (26 December 2026)"
description: Fourth CIS-down game day on Dev. The photos of TripPlanner and Booking load while the CIS API runs zero tasks, also those that are not in the CloudFront cache.
type: reference
status: active
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-cis-api, aa-tripplanner, aa-booking-admin, aa-crm-web]
last_reviewed: 2026-12-26
review_every_days: 365
related: [OPS-03-game-day-cis-down, AA-1480, AA-1349]
---

# CIS-down game day, photos (26 December 2026)

Run by the orchestrating agent after the tech lead approved it (S324). The runbook is
[Run the CIS-down game day on Dev](../../ops/runbooks/game-day-cis-down.md). This run checks one thing: photos no longer
need the CIS API (AA-1480).

| Step | Observed | Time (UTC) |
|---|---|---|
| Before | api desired 1, running 1, task definition 1461, `git_sha` 3c8d5024; no scaling policy, no deploy running | 12:29 |
| Scale to 0 | desired 0; `/health` 503 at 12:31:10 | 12:30:54 |
| Scale to 1 | `/health/ready` 200 at 12:33:22, same `git_sha` and task definition | 12:32:18 |

| Check while CIS was down | Observed | Result |
|---|---|---|
| TripPlanner home and three tour pages | no broken photo, no photo URL on the CIS host | pass |
| Photos not in the CloudFront cache | five tours not opened before: pages 200; 8 photos fetched directly, all 200 with `Miss from cloudfront`, so S3 answered | pass |
| Booking countries and trip plans | 15 of 15 and 5 of 5 photos loaded | pass |
| CRM | trip page and AA prices open; they show no AA photo. The only CRM page with AA photos is the Content studio tour list, and the studio itself says "Content studio unavailable" while CIS is down | not observable; the studio is a known degraded-mode line |
| TripPlanner, Booking and Website HTTP checks | 200 | pass |

The window was about two and a half minutes, so the "service short" alarm (three short minutes) did not fire. It was
proven on 25 December 2026. Pages without photos in the record (destinations, hotels, one tour) have none when CIS is up.

Evidence: `http-*.txt`, `photos-*.txt`, `cold-down.txt`.
