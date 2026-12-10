---
id: GUIDE-18
title: "UX measurement: clicks and time of the main tasks, per release"
description: How the click and time count of the main staff and agency tasks is measured on Dev with Playwright after each release, which journeys and identities it uses, how to read and update the per-release table, and how it compares with the S300 hand counts and the journey targets.
type: how-to
status: draft
owner: nghiep
audience: [engineer, agent, cto]
applies_to: [aa-cis-admin, aa-booking-admin, aa-crm-web]
last_reviewed: 2026-12-10
review_every_days: 90
related: [GUIDE-17, GUIDE-16, GUIDE-12]
lang: en
---

# UX measurement: clicks and time of the main tasks, per release

The S300 UI audit counted the clicks and the time of each main task by hand, once
([audit section 4](../audits/2026-12-01-S300-uiux-advisory/full/README.md)). Since S309 (decision D11) the same tasks
are walked automatically on Dev after each release, so the numbers are measured again every time and a release that
makes a task longer shows it. The agency SUS and SEQ interviews wait for a pilot agency (the business owner names it).

## What is measured

A **journey** is one main task walked the way a person does it in the deployed app: the start page (where the sign-in
lands, or the app's home), then each click and the wait until the next screen shows what the person needs. For each
journey the run records:

- **clicks**: the person's clicks after the start page (the sign-in is not counted); typed fields are counted apart;
- **time**: per step, from the click until the next screen is ready (the start page step waits until the page can be
  used, React hydration included); the journey time is the sum, the table shows the median of the walks;
- **stable**: every walk of the run reached the end with the same click count (each run walks each journey twice);
- **variant**: which path the app offered when it offers more than one (a folded sidebar group, which Today row);
- **observed**: numbers read on the way, for example the "needs you" count of each surface of the morning check.

| Journey | App | Role | Path | Identity | Where it runs |
|---|---|---|---|---|---|
| `cis.review_decision` | CIS admin | content staff | Today → "Held by policy" (else "Review Queue: ready to review") → the first row → the review page with its decision bar | E2E content account (read-only) | CIS workflow `ux-measure.yml`, after each admin deploy |
| `cis.morning_check` | CIS admin | tech lead | Today → Ecosystem status → the bell → View all | E2E CIS admin (read-only) | agent-run (`admin-evidence` project, `E2EADMIN=1`) |
| `booking.owner_profit` | Booking admin | business owner | Today → the money tile of this month → Costs & profit | E2E Booking staff (read-only) | agent-run (signed-in suite) |
| `crm.pipeline_trip` | CRM web | agency owner | CRM Home → the CRM group → Pipeline → a trip | E2E agency owner (synthetic agency) | Partner E2E Dev, job `ux-measure` |
| `studio.publish` | Content studio | agency content staff | studio home → the Content group → My Content → Publish | e2e studio user (synthetic tenant) | Partner E2E Dev, job `ux-measure` |

Each journey stops at its decision point (the decision bar, the Publish page) and never presses it. A spec fails on any
request that could write (the session refresh excepted; the Web Vitals beacon is answered in the browser, so no E2E
sample reaches Platform › Web Vitals). The result files carry counts, times, step names and page paths (ids written as
`<id>`, no query string), never a name, an e-mail, a cookie or a screenshot.

## Where the code is

| Part | Place |
|---|---|
| Recorder (canonical) | AA-CIS-App `tests/e2e/ux-measure/journey.ts`; copies in AA-Booking `frontend/e2e/signed-in/helpers/uxJourney.ts` and AA-Partner `e2e/ux/journey.ts` (only the quotes differ) |
| CIS journeys | AA-CIS-App `tests/e2e/ux-measure/review-decision.spec.ts`, `tests/e2e/admin-evidence/ux-morning-check.spec.ts`; workflow `.github/workflows/ux-measure.yml` |
| Booking journey | AA-Booking `frontend/e2e/signed-in/ux-owner-today.spec.ts` |
| Agency journeys | AA-Partner `e2e/ux/` (config `e2e/playwright.ux.config.ts`); job `ux-measure` of `.github/workflows/e2e-dev.yml` |
| Release table | root `tools/ux/ux_report.py`, baseline `tools/ux/baseline.json`, one report per release in `tools/ux/reports/`, this page |

The result format is `ux-measure.v1` (one JSON file and its markdown twin per spec run); `ux_report.py` refuses a file
that does not match it.

## Update the table after a release

1. Fetch the newest CI results (read-only GitHub reads with `gh`):
   `python3 tools/ux/ux_report.py fetch --dest .tmp-session/ux`.
2. Add the agent-run journeys when they were walked for this release (one browser at a time, `free -m` first):
   in AA-CIS-App `AWS_PROFILE=aa365-sso E2EADMIN=1 npx playwright test --project admin-evidence ux-morning-check`, in
   AA-Booking `frontend/` `AWS_PROFILE=aa365-sso AWS_REGION=us-west-1 npm run test:signed-in -- ux-owner-today`; copy
   their `results/ux-measure/*.json` into `.tmp-session/ux/`. Set `UX_RELEASE` to the deployed commit when you run
   them, so the table names the release.
3. Build the table, with the previous release's report (the newest file of `tools/ux/reports/`) for the difference:
   `python3 tools/ux/ux_report.py build --input .tmp-session/ux --label "<session or date>" --previous tools/ux/reports/<newest>.json --json tools/ux/reports/<date>-<label>.json`.
4. Write it at the top of the release history below:
   `python3 tools/ux/ux_report.py page --report tools/ux/reports/<date>-<label>.json` (a section with the same label
   is replaced), and ship the page and the report file in one root PR. The report holds counts, times, step names and
   the release commits only.

## Read the table

- **Hand count (S300)**: the clicks the audit counted by hand for the same task, with its time when the audit timed a
  step (the step is named). The sources are in `tools/ux/baseline.json`.
- **Target**: the audit's or the ADR's target for the task, with "meets" or "over". Targets are reference values for
  this report, never a gate: no run fails on a number.
- **vs previous**: the difference with the previous release's table (fewer clicks or seconds is negative).
- **Stable "no"**: a walk failed (its first error line is listed under the table) or two walks counted different
  clicks: read the variant and the notes before trusting the numbers.
- A journey that cannot reach its end (a page or a selector broke) makes its run red: in CIS the `UX measurement`
  workflow, in AA-Partner the `ux-measure` job of E2E Dev (not part of the e2e-dev-red issue). The engineer on duty reads
  it like a red smoke: test drift (update the journey to the intended product) or a product bug.

## Release history

<!-- ux-releases:start -->
### S310 first measurement (local) (measured 2026-12-10)

Releases: AA-Booking `bfe1c83f`, AA-CIS-App `04f52513`, AA-Partner `b2fd1264`.

| Journey | Role | Clicks | Hand count (S300) | Target | Time (s) | Slowest step (s) | vs previous | Stable | Variant |
|---|---|---|---|---|---|---|---|---|---|
| Morning check: Today, status, alerts (`cis.morning_check`) | tech lead | 3 | 8 | 3 (meets) | 2.2 | Open Ecosystem status from Today 0.9 | - | yes | platform-open |
| Today to a review decision (`cis.review_decision`) | content staff | 2 | 5 | 3 (meets) | 4.5 | Open the Review Queue from Today 1.3 | - | yes | review_held_by_policy |
| Owner Today to the profit of the month (`booking.owner_profit`) | business owner | 1 | 2 | 1 (meets) | 3.8 | Open the profit from the money tile 1.1 | - | yes | staff Today |
| CRM Home to a trip in the pipeline (`crm.pipeline_trip`) | agency owner | 3 | 3, 7.1 s (Open a trip) | - | 16.2 | Open a trip 7.2 | - | yes | CRM group folded |
| Studio home to the Publish page (`studio.publish`) | agency content staff | 3 | - | - | 6.1 | Open My Content 1.3 | - | yes | Content group folded |

- `cis.morning_check` saw: today_platform 2, status_needs_you 2, bell_unread 41
- `cis.review_decision` saw: queue_rows 25, decision_bar shown
- `booking.owner_profit` saw: profit_table rows
- `crm.pipeline_trip` saw: cards 82
<!-- ux-releases:end -->

The first measurement ran from the engineer's machine before the CI jobs existed (runner `local`); the next ones come
from CI for CIS and the agency journeys.
