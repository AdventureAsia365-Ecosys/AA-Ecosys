---
id: ARCH-01-degraded-mode
title: Degraded mode of the add-ons when CIS or the shared database is down
description: What TripPlanner, the Partner CRM, Booking and the commercial website show, keep doing, queue, refuse and report when the CIS API or the shared RDS does not answer, each line marked "holds today" with the code that proves it or "gap" with the change it needs.
type: explanation
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [ecosystem, aa-cis-api, tripplanner-lambda, aa-tripplanner, aa-crm-api, aa-crm-web, aa-booking-api, aa-booking-admin, aa-website]
last_reviewed: 2026-12-24
review_every_days: 90
related: [ARCH-01, ARCH-01-photo-delivery, OPS-03-game-day-cis-down, OPS-02-cis, OPS-03-gameday, OPS-04, AA-1349]
---

# Degraded mode of the add-ons when CIS or the shared database is down

This page defines how each add-on behaves when one of its two upstreams does not answer:

- **CIS API down**: `api-cis` returns 5xx or times out (for example the ECS service `aa-cis-dev-api` has no running
  task). The CIS worker (`aa-cis-dev-worker`) and the shared database still run.
- **Shared DB down**: the shared RDS `aa-cis-dev-db` refuses connections. Every schema is on that one instance, so
  every app loses its own data at the same time.

Each app has 3 to 5 behaviour lines per case: what the user sees, what keeps working, what is queued and retried,
what is refused, and which health or ready check shows it. Every line is marked:

- **holds today**, with the file and line that proves it, or
- **gap**, with what must change. All gaps are listed again under [Follow-ups](#follow-ups).

The [CIS-down game day runbook](../ops/runbooks/game-day-cis-down.md) tests the "CIS API down" lines on Dev and
records the result per app. The "Shared DB down" lines are design only: no game day stops the database.

Code references point at `origin/main` of each repo on 2026-12-24: AA-CIS-App `023954ece`, AA-TripPlanner-Web
`ca39a43`, AA-Partner `069093a9`, AA-Booking `45c0f231`, AA-Website `9b82cea`, AA-CIS-Infra `eb9971c1`.

## Where each add-on depends on CIS

Most cross-app reads go through the shared database (the `catalog.*` views and owner grants), not through the CIS API.
So "CIS API down" hurts far less than "Shared DB down".

| Add-on | Calls the CIS API for | Reads CIS data through the DB |
|---|---|---|
| TripPlanner | Tour and place photos (`{CIS_API_BASE}{path}`, [AA photos](../ecosystem-architecture.md#45-aa-photos-aa-708-2026-10-01-fact)); the draft tour preview page | `catalog.v_tour`, `catalog.v_destination`, the tour graph and tenant tour views |
| Partner CRM | Content studio and Academy (whole UI), the add-on list, Trip planner settings, the public trip page, the membership and entitlement feeds, the AA tour cache, enabled currencies, studio invitation activation | None (the CRM holds no grant on a CIS schema) |
| Booking | Tour photos in the staff admin; Web Vitals forwarding | `catalog.v_tour`, `catalog.v_destination`, liveness and supply content views, read live |
| Website | Nothing | Nothing |

Staff and agency sign-in does not go through the CIS API: Booking staff use the Cognito WORKFORCE pool (the CIS bridge
token is off), and the CRM web uses the Cognito PARTNER pool with the role read from `crm.member`.

## TripPlanner

### CIS API down

| # | Behaviour | Status |
|---|---|---|
| TP-C1 | The travellers browse, search, open tours and plan as usual: every catalog read is a SQL read of the `catalog.*` views on the shared DB, and the planner and its AI chat do not call CIS. | holds today: AA-TripPlanner-Web `backend/browse/handler.py:106` (`route` reads only the pool), CONTEXT.md "Position" |
| TP-C2 | Tour and place photos do not load (broken images), because every photo URL is built on the CIS API host and redirects to S3 from there. | gap: TripPlanner shows the URL the catalog views publish, and the CIS setting `cis.photos.public_host` still points it at the CIS API; the switch to the photos CDN closes it ([photo delivery](photo-delivery.md), slices 6 and 7) |
| TP-C3 | A draft preview link (`/preview/tours/[token]`) shows the site's own "This page couldn't load right now" page with "Try again" (HTTP 500 by design), never "this link is not valid". | holds today: AA-TripPlanner-Web `frontend/lib/tourPreview.ts:112` (any status but 404 / 410 is `unavailable`) and `:136` (a transport error is `unavailable`) |
| TP-C4 | Nothing is queued: TripPlanner never writes to CIS. Leads go to the CRM through `tripplanner.outbox`, not through CIS. | holds today: AA-TripPlanner-Web CONTEXT.md "Position" (the arrow points one way) |
| TP-C5 | No TripPlanner check shows the outage: `/api/health` makes no upstream call, so it stays 200. | gap: AA-TripPlanner-Web `frontend/app/api/health/route.ts:5`; add a ready check (or a synthetic photo probe) that reports the photo origin |

### Shared DB down

| # | Behaviour | Status |
|---|---|---|
| TP-D1 | Tour, destination and country pages already rendered keep serving the last good page; a page never rendered fails. | holds today: AA-TripPlanner-Web `frontend/app/tours/[slug]/page.tsx:19` (`revalidate = 1800`: Next.js keeps the last good page when a regeneration throws) |
| TP-D2 | Browse API calls (search, tiles, catalog lists) answer a generic 5xx: the Lambda adapter has no handler for a pool or connection error. | gap: AA-TripPlanner-Web `backend/browse/handler.py:402` (`_handle`); answer a typed `503 {"error":"db_unavailable"}` with `no-store`, as the tenant routes already do at `backend/browse/handler.py:174` |
| TP-D3 | The planner refuses every write (add a stop, save, chat, send to advisor); nothing is queued in the browser. | gap: AA-TripPlanner-Web `backend/assembly/handler.py`; show one "planning is paused, try again in a few minutes" state on a DB error instead of each call's own error |
| TP-D4 | The AI chat answers "paused" with reason `unavailable` when its spend read fails, never a crash. | holds today: AA-TripPlanner-Web `backend/assembly/handler.py:573` (`_chat_paused`) |
| TP-D5 | Only the Lambda error alarms show the outage; `/api/health` stays 200. | gap: same as TP-C5; the ready check also reads the DB |

## Partner CRM

### CIS API down

| # | Behaviour | Status |
|---|---|---|
| CRM-C1 | Agencies sign in and work as usual on pipeline, trips, clients, quotes and bookings: all of it is the CRM's own schema. The AA tour list comes from the CRM's hourly cache, and memberships and entitlements from the last pulled projection. | holds today: AA-Partner `api/app/auth/identity_config.py:7` (PARTNER pool, role from `crm.member`), `api/app/catalog/sync.py:19` (a CIS failure ends the run and keeps the cache), `api/app/cis/entitlement_feed.py:1` (`crm.tenant_entitlement` is a read-only projection), `api/app/catalog/currencies.py:8` (the last currency answer stays) |
| CRM-C2 | The Content studio and Academy do not work: their pages proxy to CIS and get `502 Upstream connection error`. Opening a studio from the agency picker goes back to the picker with `error=unavailable`. | gap: AA-Partner `web/app/api/tenant/[...path]/route.ts:88` answers a raw 502; show one "Content studio is unavailable right now" page (`web/app/api/auth/tenant-select/route.ts:31` already redirects cleanly; a studio page opened while CIS is down already shows "Content studio unavailable" with "Try again", observed on 25/12/2026, so the gap is only the calls of a page that was open before) |
| CRM-C3 | Settings pages that read CIS refuse with a clear message: the add-on list answers `503 addons_unavailable`, and Trip planner settings answer "The Trip planner settings cannot be read right now." The app menu still renders. | holds today: AA-Partner `api/app/cis/addons.py:17`, `api/app/routers/tripplanner_module.py:100`, `web/app/api/studio/apps/route.ts:43` (`canSwitch` falls back to false) |
| CRM-C4 | Queued and retried: the membership and entitlement pulls record the error class and back off, the catalog sync backs off to the next hour, and a studio invitation activation job is retried. Each catches up after CIS returns. | holds today: AA-Partner `api/app/cis/entitlement_feed.py:22`, `api/app/catalog/sync.py:21`, `api/app/jobs/handlers.py:213` |
| CRM-C5 | `/crm/health/ready` stays 200 and reports `membership_feed` and `entitlement_feed` as `failing`; the ops check `membership_feed_stuck` alerts AA ops. A public trip page already cached keeps serving for an hour; a new one answers 500. | holds today: AA-Partner `api/app/db.py:227` (the feed words never fail readiness), `api/app/cis/feed_state.py:116`, `web/lib/tripPage.ts:13` and `:20` |

### Shared DB down

| # | Behaviour | Status |
|---|---|---|
| CRM-D1 | Every data page of the CRM web fails; the sign-in page still loads. | gap: check in a drill what the web shows; it should show one "the CRM is unavailable, your work is saved up to the last successful action" state on 503 |
| CRM-D2 | The API process stays up: the ALB checks liveness only, so a DB outage never starts an ECS rollback loop. | holds today: AA-Partner `api/app/routers/health.py:26` (`/crm/health` makes no DB call) |
| CRM-D3 | The in-process job worker backs off and keeps going; claimed jobs whose lease ran out are reaped and retried after the DB returns. | holds today: AA-Partner `api/app/jobs/worker.py:235` and `:199` |
| CRM-D4 | `/crm/health/ready` answers 503. | holds today: AA-Partner `api/app/routers/health.py:35` |

## Booking

### CIS API down

| # | Behaviour | Status |
|---|---|---|
| BK-C1 | Staff sign in and work as usual: sign-in is Cognito WORKFORCE only, and a failed JWKS refresh keeps the last good key set. | holds today: AA-Booking `backend/app/auth/identity_config.py:60` (`BRIDGE_ENABLED = False`), `backend/app/auth/tokens.py:100` |
| BK-C2 | Trip plans, tours, places and supply content still read CIS data, because Booking reads the `catalog.*` views live on the shared DB. | holds today: AA-Booking CONTEXT.md "Consumes" (`catalog.v_tour` and the other views, read live at request time) |
| BK-C3 | Tour photos in the staff admin do not load: the photo base is the CIS API host. | gap: Booking shows the URL the catalog views publish; same switch as TP-C2 |
| BK-C4 | Nothing is queued on the Booking side. The supply facts for CIS wait in `booking.outbox` until the CIS worker pulls them; the worker keeps running when only the CIS API is down. | holds today: AA-Booking CONTEXT.md "Publishes" (`booking.v_supply_outbox`, pulled by CIS) |
| BK-C5 | `/booking/health/ready` stays 200; nothing needs to show the outage except the broken photos. | holds today: AA-Booking `backend/app/routers/health.py:60` (readiness reads only the DB) |

### Shared DB down

| # | Behaviour | Status |
|---|---|---|
| BK-D1 | Every staff page and every B2B call fails; the sign-in page still loads. | gap: check in a drill what the staff admin shows; one "Booking is unavailable" state on 503 |
| BK-D2 | The API process stays up: the ALB checks liveness only. | holds today: AA-Booking `backend/app/routers/health.py:1` (docstring: no DB call on `/booking/health`) |
| BK-D3 | The `booking.job` worker backs off and keeps going; lost leases are reaped and retried. | holds today: AA-Booking `backend/app/jobs/worker.py:207` and `:176` |
| BK-D4 | `/booking/health/ready` answers 503. | holds today: AA-Booking `backend/app/routers/health.py:62` |

## Commercial website

| # | Behaviour | Status |
|---|---|---|
| WEB-1 | The site works in both cases: static files on S3 behind CloudFront, no API call. The site checker refuses any network call or other origin in the built pages. | holds today: the AA-Website site checker, `check_site.py:81` and `:83` (folder `tools` of that repo) |
| WEB-2 | "Book a demo" and "Contact us" are `mailto:` links, so nothing is queued or lost. | holds today: AA-Website `site/index.html:43` |
| WEB-3 | No health check is needed: CloudFront serves the cached files. | holds today (by design) |

## What the CIS side shows

When the CIS API is down, `https://api-cis.lumiguides.it.com/health` answers 503 from the load balancer, and the CIS
admin and the Content studio cannot load data. The CIS worker keeps running jobs from `shared.job`, so CIS pulls of
the Booking and TripPlanner outboxes go on. When the DB is down, CIS `/health/ready` answers 503 like the others.

## Follow-ups

The gaps above, in order of user impact. No Linear issue is opened from this page; the tech lead picks them up from
the backlog.

1. **Photos without the CIS API** (TP-C2, BK-C3; also the CRM AA tour cards and studio): serve photo paths from
   CloudFront and S3 directly, so a CIS API outage no longer breaks images in three apps.
   Design and slices: [Photo delivery without the CIS API host](photo-delivery.md).
2. **CRM Content studio unavailable page** (CRM-C2): replace the raw `502 Upstream connection error` with one
   friendly page and a retry.
3. **TripPlanner typed 503 on a DB error** (TP-D2, TP-D3): the browse Lambda answers `503 db_unavailable` with
   `no-store`; the planner shows one paused state.
4. **TripPlanner ready check** (TP-C5, TP-D5): a ready route that reads the DB and probes the photo origin, so the
   deploy smoke and alarms see both outages. It also gives `ship_wave` a migration readiness answer.
5. **CRM and Booking web on a DB outage** (CRM-D1, BK-D1): check in a drill what each web shows on a 503, then add
   one unavailable state if it shows a raw error.
