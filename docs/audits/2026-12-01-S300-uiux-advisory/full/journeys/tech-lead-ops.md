---
id: OPS-08-s300-uiux-full-journey-tech-lead-ops
title: "S300 full UI/UX audit: tech lead / administrator journeys (CIS admin)"
description: "Five tech-lead tasks walked live end to end on the CIS admin (morning check, failed job, maker-checker setting change, monthly AWS bills and cost statement, AI gateway spend): steps, clicks, frictions with screenshots and file:line, axe per page, and what best-in-class products do."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-cis-admin, OPS-08-s300-uiux-full-inventory-cis-admin]
---

# Tech lead / administrator: role journeys on the CIS admin (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live**, 01/12/2026 about 09:00-09:40 (UTC+7), on `https://aa-cis.lumiguides.it.com`, signed in through the company
  managed login as the Dev E2E CIS admin `e2e-cis-admin@` (built-in `admin`, read-only server side; e-mail code read
  under the MFA admin profile, never printed). One headless Chromium at a time, 1440×900 and 390×844, light theme; the
  session state stayed in the scratchpad (the shared `tools/uat/work/dryrun/.state-cis-admin.json` was not touched).
- **No writes.** Every non-GET request to `/api/**` was aborted in the browser (only the Sentry beacon was hit). The
  settings change stopped with the dialog filled and "Save and approve" not pressed; no Retry, Close month, Mark all
  read or AI "Analyse" call was sent (Analyse shows rule-made cards for a read-only session, GET only).
- **Not walkable on Dev:** the checker half of maker-checker (two-person approval is off on Dev, 0 open proposals,
  shot tl-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-10-settings-propose-validation-1440-light.webp`) and `?pending=1` showed
  "0 proposals"); per-role views (the tech lead is admin; the business owner view was not opened).
- **axe-core** (from `apps/AA-CIS-App/frontend/node_modules/axe-core`, tags `wcag2a/2aa/21a/21aa/22aa`) on 23 page
  states: [tech-lead-ops-axe.json](tech-lead-ops-axe.json). Pages whose key ends in `-loading` were measured before
  their tables filled (kept because the loading state itself has a defect, F13).
- **Code:** AA-CIS-App `origin/main` `23c73bc81` read with `git show` (the local checkout is behind). Frontend paths
  are relative to `apps/AA-CIS-App/frontend/`, backend paths to `apps/AA-CIS-App/`.
- **Screenshots:** `../shots/cis-admin/tl-*.webp` (17 files, WebP, all ≤ 165 KB). AWS account IDs are masked in the
  money screens.
- **Builds on** [../../audit/cis-admin.md](../../audit/cis-admin.md) (#1-#20) and [../../README.md](../../README.md)
  §5 (Q/M items). Tags: **[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** planner
  search, issue IDs in Jobs, copy (Q9, Q10), **[AA-1201]** type/spacing tokens + lint + axe/Web Vitals in CI (M1,
  M15). A first-pass item with no Linear issue yet is tagged with its README id (e.g. "M10, no issue").

## Summary

| # | Task | Steps | Clicks | Done? | Worst friction |
|---|---|---|---|---|---|
| T1 | Morning check: My work, Ecosystem status, alerts | 8 | 11 (3 of them sign-in) | yes, slowly | Four different "needs you" numbers on four surfaces (1 / 6 / 5 / 7), none links to the others (F1) |
| T2 | Investigate a failed job | 5 | 4 (5 with "Open trace") | partly | The drawer says what failed, not why or what to do; Retry is offered on a `NonRetryable` error (F5, F6) |
| T3 | Change a platform setting with maker-checker | 6 | 3 + 2 fields | yes, to the confirm step | Self-approval is the default; the checker half cannot be exercised on Dev (F8) |
| T4 | Read monthly AWS bills and the cost statement | 7 | 7 | yes | Statement opens on the provisional month with no banner; bills and statement do not share the month (F10) |
| T5 | Review AI gateway spend | 6 | 5 | partly | A bell alert (84 % of a budget) cannot be reconciled anywhere in the UI (shows 0 %); spend is spread over 5 pages with 3 time zones of reference and 4 money precisions (F11, F12) |

Overall: the building blocks are strong (My work landing, an incident-first status page with a rule-made assistant,
deep links from alerts into Settings, a sealed bill PDF, "Nothing is counted twice" statement). What hurts the tech
lead is **joining them up**: the same question ("what needs me?", "is spend OK?") has a different answer on each page,
and several hand-offs between pages drop the context (no link, no filter, no month).

Standing-rule breach found on the way: raw connection keys with internal account labels (`bedrock:acc1`,
`bedrock:acc2`, `bedrock:acc3`, `acc2-usw2`) are shown in the admin (F12), where the rule is "AWS account IDs, never
acc1/acc2/acc3 labels".

## T1. Morning check (My work → Ecosystem status → alerts)

**Path walked:** `/login` → "Sign in with company email" → e-mail → Next → code → Continue (26 s end to end, lands on
My work: AA-1190 works) → tile "Platform problems open" → Ecosystem status (5.1 s until "N things need you" shows) →
"Analyse" on the first card → close → bell → close → sidebar Platform › Alerts → State = Firing.

| Step | What the tech lead sees | Evidence |
|---|---|---|
| My work | "45 items waiting in all"; Platform band: **"Platform problems open 1"**, tile text "Problems the status page sees open now" | tl-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-01-mywork-platform-tile-1440-light.webp`) |
| Ecosystem status | **"6 things need you"**, pills **"1 alarms firing"**, **"6 open alerts"**, "Deploy gate open"; further down "Incidents: No open incident" | tl-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-02-overview-needs-you-1440-light.webp`), tl-17 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-17-overview-cards-no-job-link-1440-light.webp`) |
| Analyse (CI red card) | One rule-made card: "#1 R0 Do nothing now and watch … No playbook covers this item yet" | tl-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-03-overview-analyse-drawer-1440-light.webp`) |
| Bell | **6, later 7** unread, a different set: "spend_budget_alert", "Source tour trashed SYNTHETIC S300 AA-1181 …", "Job running too long", … | tl-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-04-bell-1440-light.webp`), tl-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-05-bell-390-light.webp`) |
| Alerts catalogue, State = Firing | **"Firing now 5"** of 130 conditions | tl-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-06-alerts-firing-now-1440-light.webp`) |

### F1. Four "what needs me" numbers that disagree (high, M) — new

- My work counts 1 because its platform tile counts only `alarm`, `service_down`, `rollout_failed` events
  (`api/services/ops_status/store.py:44-48`, tile `api/routers/admin_my_work.py:19`), while its own copy says "Problems
  the status page sees open now" and the status page says 6 (it also counts ops checks and a red main branch). The
  Alerts catalogue says 5 firing (the red main branch is not among them); the bell says 7 and holds non-problems (a
  trashed synthetic tour, a November budget alert) that the status page does not list.
- The tech lead must open all four to be sure, and the counts make each one look wrong. "Incidents: No open incident"
  under "6 things need you" adds a fifth word for the same idea (alert, problem, thing, incident, notification).
- Best in class: **one queue, many views.** Stripe Home puts the items needing action next to the charts
  ([research/b2b-patterns.md](../../research/b2b-patterns.md) §7); Linear's Inbox is one list grouped by notification
  type (§4); Lemax makes the back-office home a set of counted queues ([README](../../README.md) §3.2,
  https://lemax.net/operations/). Do: one server-side "open items" list (kinds: incident, alarm, ops check, CI, job,
  approval) that My work, the status page header, the bell badge and the Alerts "Firing now" tile all read with a
  filter; the My work tile text says what it counts ("Alarms and outages open: 1 · all open items: 6"). Glossary in
  the kit copy check: one word per concept.

### F2. The bell is a dead end (high, S) — new, kit

- Items are plain `<div>`s with no link to the object, a single "Mark all read", at most 10 items, no "See all"
  (`app/_kit/Topbar.tsx:168-266`; fetch `limit=10` line 205). The title falls back to the raw event type
  (`{n.title || n.event_type}`, line 261): the bell shows **"spend_budget_alert"**. The panel has no Escape handler
  (only click-outside, lines 192-199; verified: Escape did not close it) and no menu/dialog role.
- At 390 the fixed 320 px panel starts at x = −10 and is clipped on the left (tl-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-05-bell-390-light.webp`)).
- "Mark all read" is offered to the read-only E2E session (`canMarkRead` checks the role, not the read-only flag,
  line 173; same class as first-pass #15 / S283 C3).
- Best in class: Atlassian uses a flag for event confirmations and a section message where the problem is
  (b2b-patterns §4); Linear's Inbox items open their object; Vercel's Activity Log is filterable and exportable (§9).
  Do (kit, once for every app): each notification carries `href` (incident card, job, setting, tour) and a human
  title from a label map; per-item read; "Open all in My work"; panel as a kit `Popover` with Escape and focus return;
  at < 480 px a bottom sheet.

### F3. Incident cards hand off without context (medium, S) — new

- "Ops check: Job running too long … Check the running rows on the Jobs page" links only to "Alerts catalogue" and
  "Settings", not to `/admin/jobs?status=running`
  (tl-17 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-17-overview-cards-no-job-link-1440-light.webp`), which also shows "Incidents: No open
  incident" under the 6 items). When opened, Jobs showed **RUNNING 0** while the card still
  said "since 07:11", so the card reads stale.
- Two cards share one cause: "Search demand research near its monthly cap" and "Automatic search demand research
  capped" (tl-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-02-overview-needs-you-1440-light.webp`)).
- "Red for 4.831 h": hours printed as a raw float (`lib/opsStatusText.ts:81` `red_for: (m) => [str(m.hours)]`).
- "Analyse" on a red main branch returns only "Do nothing now and watch" (tl-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-03-overview-analyse-drawer-1440-light.webp`)):
  for the commonest morning item the assistant adds a drawer, not an action.
- Do: every ops check declares its target page + filter (the same `tileHref` idea My work uses, `lib/myWork.ts`);
  group cards by cause; format durations with the kit `fmtDuration` ("4 h 50 min"); a CI-red playbook card
  ("Open the failing run" with the GitHub link the Delivery card already has).

### F4. Sidebar entries are buttons, not links (medium, S) — new, kit

- `NavItem` renders `<button onClick={router.push}>` (`app/_kit/Sidebar.tsx:278-288`; probe: every sidebar entry is a
  `BUTTON`). The morning check uses 4-5 pages side by side, but no sidebar entry can be middle-clicked, opened in a new
  tab or have its link copied; the browser status bar shows no target.
- Best in class: "real links for navigation" and "URL is state" (Vercel guidelines, b2b-patterns §6, §12). Do: kit
  `NavItem` as `<Link href>` with the same styling (keep `onClick` only for external Booking/TripPlanner entries).

Also seen in T1 (already filed): sidebar group titles 3.21:1 at 9.5 px on every page **[AA-1199 Q4]**, now with new
axe evidence that the group buttons are 22.3 px tall (`target-size`, WCAG 2.2 2.5.8, 19 of 23 page states) — add the
24 px floor to that kit fix; every tab titled "AA-CIS" **[AA-1199 Q6]**; Overview length (main scroll height
**15,176 px**, 18 h2 sections) **[M9, no issue]**; `aria-hidden-focus` on the status sparklines **[AA-1199 Q14]**.

## T2. Investigate a failed job

**Path walked:** Ecosystem status › Jobs section ("Top failing job kinds: No failed jobs in this range", 24 h) →
sidebar Platform › Jobs (3.5 s) → chip **FAILED 11** ("Last 30 days") → first row → drawer → "Open trace" (not
followed: it opens the AI gateway trace for an LLM-free job).

### F5. The failed list hides the useful columns (medium, S) — new (Q9 part is AA-1200)

- The error text sits in the **Progress** column (`app/admin/jobs/JobsTable.tsx:135-136`), in red, 3-5 lines per row;
  at 1440 the **By** column is clipped and the Retry action is off-screen to the right
  (tl-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-07-jobs-failed-1440-light.webp`)).
- Job kinds are raw codes (`retention_llm_cassette`, `t8_angles`) with no description in the row or drawer.
- The same failure repeats as rows (4 × `t8_angles` with two causes); nothing groups by error class.
- "By" values carry issue and session IDs beyond the `scheduler:aa-*` set already filed: `script:s298-aa1186`,
  `admin:agent-s281-aa1090`, `orchestrator:S274-aa1055-R1` **[extends AA-1200 Q9]**; the AI gateway Budgets tab shows
  "Last changed: claude-code-s199-stop-test" (tl-15 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-15-ai-gateway-budgets-1440-light-top.webp`)).
- The Overview job section uses 24 h, the Jobs chips 30 days: "No failed jobs" there and "FAILED 11" here for the
  same moment.
- Best in class: NN/g/Carbon tables put the readable name first, keep 1-2 inline actions and put the rest in a menu
  (b2b-patterns §1). Do: an "Error" column (one line, class + first clause, full text on hover/drawer) replacing
  Progress for failed rows; kind label + one-line description from the job-kind registry (`Job kinds` tab already has
  it); "Group by error class" view; a label helper for `created_by` (Q9 fix, extended to `script:`, `admin:agent-`,
  `orchestrator:` prefixes and the settings `Last changed` actor).

### F6. The job drawer answers "what" but not "why / what next" (high, M) — new

- Drawer: error banner, lifecycle, cost, raw `PAYLOAD` and `PROGRESS` JSON, "Open trace", "Retry"
  (tl-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-08-job-drawer-nonretryable-1440-light.webp`)). Missing: the history of each attempt
  (only "Attempt 1/2"), a link to the worker log for the run window, the kind's owner/runbook, "other failures of this
  kind", and the object the job acted on when it is not a tour.
- **Retry is offered on `NonRetryable` errors**: the row and drawer show Retry for every `failed`
  (`JobsTable.tsx:196`, drawer `JobDrawer.tsx:209`), behind a browser `window.confirm` (`jobs/page.tsx:275-281`) that
  does not mention the error. For "a live manual run needs max_rows" a plain retry fails again by design.
- Read-only session still sees Retry (first-pass #15 class).
- Best in class: Stripe Workbench logs each request with its result and links to the related objects; Vercel's Activity
  Log answers "who did what, when" (b2b-patterns §9); NN/g: say what went wrong and how to fix it, in plain words
  (§3). Do: an "Attempts" timeline (kit `TraceTimeline` exists, `_kit/core/TraceTimeline.tsx`), a "Logs" link built
  from the job's start/end and service, the kind's runbook link from the registry, "Same error in the last 30 days (n)",
  and Retry disabled with the reason for non-retryable classes ("Fix the input, then start a new run") in the kit
  `ConfirmModal` (first-pass #10 / **M11, no issue**).

At 390 the drawer is usable (no horizontal overflow) but the gold "Open trace" link is 2.49:1 **[AA-1199 Q3]**. Since /
Until are native `mm/dd/yyyy` inputs **[Q12, no issue]**.

## T3. Change a platform setting with maker-checker

**Path walked:** Alerts catalogue → search "running too long" → "Open in Settings" on the CIS row → Settings opens on
`?app=cis&key=cis.ops.jobs_overdue_factor` (search pre-filled, "1 setting matches": good) → Change → value 99999 and
reason "test" typed to see validation → Escape (nothing sent) → History → `?pending=1`.

### F7. The page waits on a full-screen spinner (low, S) — new

- Settings shows a centred "Loading…" for **5.5 s** before any row, tabs only
  (tl-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-09-settings-deeplink-loading-1440-light.webp`); `SettingsRegistry.tsx:214`
  `if (!q.data) return <LoadingScreen />`). The page loads every key of the app tab to show one.
- NN/g: a page under 10 s gets a skeleton of the real layout (research/fe-foundations.md §10, b2b-patterns §3). Do:
  DataTable skeleton rows inside the page frame; for a `?key=` deep link fetch that key first.

### F8. The change dialog defaults to self-approval and hides its errors (medium, S) — new

- With two-person approval off, "Approve it now (recorded as a self-approval …)" is pre-ticked and the button reads
  **"Save and approve"** (`SettingPropose.tsx:101` `apply: canApplyAtOnce(...)`). A maker-checker flow whose default is
  "I check myself" trains the habit that will be wrong in prod.
- The submit is pre-disabled (`SettingPropose.tsx:107`); with value 99999 and a 4-character reason only one problem
  shows, at the bottom under the approve box, not next to the field (`:171`, "The value is above the maximum 10"); the
  20-character reason rule appears only as hint text (tl-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-10-settings-propose-validation-1440-light.webp`)).
- The guide (what it controls, raise, lower, when, example) fills the top half of the modal, so the value field is
  below the fold at 900 px.
- No preview of the effect ("with 1.5, 2 job kinds would have alerted in the last 7 days"); History says only "No
  change yet: the default is in force" (good, but no "used by" list).
- Best in class: Vercel guidelines: do not pre-disable Submit, focus the first error, errors next to fields
  (b2b-patterns §2); progressive disclosure for the guide (§7, "Explain" already exists on the row); Stripe-style roles
  where approving one's own change is a separate, deliberate act (§10). Do: approve box unticked by default (or a
  separate "Approve" step on My work even when two-person approval is off), all problems inline per field, guide
  collapsed to its one-line "what" with "Explain" to open, an impact line when the key has a counter.

The checker half could not be walked: `?pending=1` shows "Only the settings with an open proposal: 0 proposals"
(Dev, two-person off). The My work "Needs your approval" band would carry it (`admin_my_work.py:11`).

## T4. Read the monthly AWS bills and the cost statement

**Path walked:** sidebar AI & spend › Spend (2.1 s) → Monthly bills → October row of the main account → drawer →
close → Statement (defaults to November) → month picker.

### F9. Bills: the table grew noisier, the drawer repeats itself (medium, S) — extends first-pass #6 (M10, no issue)

- Now **24 rows**: four new "December 2026 $0.00 Estimated" rows on 1 December
  (tl-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-11-monthly-bills-1440-light-full.webp`)); a month with no usage yet adds noise.
- Drawer: each of the **36 services** has one "Usage" sub-line equal to its own total, including the $0.00 services
  ("AWS Glue $0.00 / Usage $0.00"), then "Tax $0.00 / Tax $0.00" (tl-12 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-12-bill-drawer-1440-light.webp`)).
  No comparison with the previous month in the drawer, which is the first question on a bill.
- The sealed-PDF line is good evidence design (hash, "Every download of this closed month is the same document").
- Do (on top of M10): hide a month whose four rows are all zero until it has usage; in the drawer collapse a service's
  sub-lines when there is one, fold services under $0.01 into "Other (n)", add "vs September: +$78.91 (+58 %)" per
  service. Data tables: https://www.nngroup.com/articles/data-tables/ (b2b-patterns §1).

### F10. Statement: provisional by default, month not shared, total at the bottom (medium, S) — new

- The Statement opens on **November 2026**, all four AWS rows "Estimated" (it is 1 December; the close day is the 5th),
  with no banner that the figures will move; the only closed month (October) needs the month picker
  (tl-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-13-statement-1440-light-full.webp`); default `defaultStatementMonth`,
  `CostStatement.tsx` header lines 1-8).
- Bills and Statement each keep their own month; opening October in Bills and then Statement shows November.
- The grand total ($335.40) sits below a 9-row table with search, Columns and a "1-9 of 9 / 100 per page" pager.
- Usage text mixes formats: "net 269.88, tax 0.00, credits -0.21" beside "$269.88".
- Best in class: dashboards lead with the number and its status (b2b-patterns §7, NN/g dashboards); Carbon hides table
  chrome when it is not needed (§1, Q13). Do: total + status first ("November 2026 · provisional until 5 Dec ·
  $335.40"), default to the latest closed month when the newest is still estimated (or show the banner), one `?month=`
  shared by the three month views (`SpendMonthViews.tsx`), money in the kit `Money` everywhere, no search/pager under
  ~20 rows (**Q13, no issue**).

Phone (390): the statement has no horizontal overflow and axe found nothing; the bills table at 390 is the known
5,000 px card wall (**M4, no issue**).

## T5. Review AI gateway spend

**Path walked:** Ecosystem status › AI gateway section → sidebar AI gateway (Providers › Overview) → Connections →
Budgets → Calls → Usage explorer. Trigger: the bell item "LLM connection openai-direct: spend this month $8.37 is 84 %
of the $10.00 monthly budget" (tl-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-04-bell-1440-light.webp`)).

### F11. The spend question has five answers and no reconciliation (high, M) — new

- The bell says openai-direct is at **84 %**; AI gateway › Connections says **"Within budget $0.00 of $10.00"** and
  Providers says "Monthly $0.00 of $10.00 · 0.0 %" (tl-16 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-16-ai-gateway-connections-1440-light.webp`)).
  Both are right (the alert is November's, created 30/11 23:42 UTC; the UTC month reset at 00:00) but nothing says so:
  the bell item has no month and no link, and the gateway has no "last month" view.
- AI gateway › Providers shows openai-direct as **CIRCUIT OPEN** ("Recent calls failed, so the gateway skips this
  connection for now"), but it is not one of the status page's 6 items; the status page AI section shows it only as
  "openai · 2 requests · 50.0 %" errors (tl-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-14-overview-ai-connection-keys-1440-light.webp`)).
- Spend lives on five pages: status page "Cost, month to date" and "AI gateway", AI gateway Providers / Connections /
  Budgets (Budgets alone is **10,942 px**, 9 sections, two of them named "LLM connection budgets" and "Connection
  budgets", tl-15 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-15-ai-gateway-budgets-1440-light-top.webp`)), Spend › AI & data spend, and
  Usage explorer. Caps are edited in two places ("Edit on Platform › Settings" for spend controls, "Edit in
  Connections" for connection budgets).
- Reference time differs by page: "since UTC midnight" (gateway), UTC months (Spend, Statement), **"Times are Vietnam
  time (ICT)"** (Usage explorer, `app/admin/usage/messages.ts:11`), local times on the status page.
- Money precision differs: "$0.0021", "$0.6952", "$2.103", "$8.37" on the same journey (Providers, Usage).
- Skeletons stay up to **7.4 s** on Providers (slowest API 1.4 s; many parallel panels), 3.3 s on Budgets.
- Best in class: Stripe Home lets each user pick overview widgets and shows what needs action beside them
  (b2b-patterns §7); one decimal policy for currency, never mixed in one context (Vercel guidelines, §11); bullet
  charts for value vs target (NN/g, §7). Do: one "Budget health" strip at the top of AI gateway (each cap as a bullet
  bar, month and day, with the period named: "November closed at 84 % · December 0 %"); notifications carry their
  period and a link to that strip; one reference time per page family with the zone in the header; kit `Money` with a
  fixed rule (2 decimals, 4 only under $0.01 and marked "<$0.01"); merge the two connection-budget sections.

### F12. Internal account labels in the admin (high, S) — new, standing rule

- The status page AI section lists connections as raw keys **`bedrock:acc1`, `bedrock:acc2`, `bedrock:acc3`**
  (tl-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-14-overview-ai-connection-keys-1440-light.webp`);
  `app/admin/overview/_status/Panels.tsx:275` renders `<code>{row.original.key}</code>`). AI gateway › Connections
  shows the key **`acc2-usw2`** under "Bedrock, main account, us-west-2"
  (tl-16 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-16-ai-gateway-connections-1440-light.webp`)).
- Standing rule: the admin shows AWS account IDs at runtime, never acc1/acc2/acc3 labels. AI gateway already has the
  human label ("Bedrock, payer account (assume role)" + the account ID), so the status page should reuse it. Do: one
  `connectionLabel()` in `lib/aiGateway` used by Panels and Connections; the key only in a secondary mono line where
  an engineer needs it, and never with an `accN` label (rename the connection key or hide it).

## Cross-journey accessibility (axe, 23 page states)

| Rule | Impact | Page states | Nodes | Where | Tag |
|---|---|---|---|---|---|
| `color-contrast` | serious | 21 | 170 | sidebar group titles `#6E7681` on `#1F2933` 3.21:1 at 9.5 px (every page); gold `#DB9628` links 2.49:1 (tenant links on Budgets at 390, "Open trace" at 390) | [AA-1199 Q3, Q4] |
| `target-size` | serious | 19 | 34 | sidebar group buttons 208 × 22.3 px | **new evidence**, fold into [AA-1199 Q4] |
| `aria-prohibited-attr` | serious | 3 | 14 | `aria-label="Loading"` on a role-less `div` in the DataTable skeleton (`_kit/core/DataTable.tsx:572,583`) | **new** (F13) |
| `aria-hidden-focus` | serious | 1 | 5 | status sparklines | [AA-1199 Q14] |
| `scrollable-region-focusable` | serious | 1 | 1 | bill drawer body (`div[role=dialog] > div:nth-child(3)`) | **new** (F13) |
| `select-name` | critical | 1 | 1 | Spend overview tenant select | [AA-1199 Q14] |

### F13. Two kit defects that every loading table and drawer carries (low, S) — new, kit

- DataTable's loading block puts `aria-label` on a plain `div` (`_kit/core/DataTable.tsx:572`, `:583`): axe
  `aria-prohibited-attr`, so screen readers get nothing. `KpiTile.tsx:106` already does it right
  (`role="status" aria-label`). Do: `role="status"` + `aria-live="polite"` on the DataTable skeleton.
- The kit Drawer's scrolling body is not focusable (`scrollable-region-focusable` on the bill drawer): keyboard users
  cannot scroll 36 service rows. Do: `tabIndex={0}` + `aria-label` on the Drawer body when it scrolls.
- Both belong in the AA-1199 kit PR (same files, same sync).

Console: every page logs the Google Fonts CSP error **[AA-1199 Q15]**.

## Mobile notes (390 × 844)

- Bell panel clipped on the left (F2, tl-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/tl-05-bell-390-light.webp`)).
- My work at 390: 1,754 px for 3 bands; only the color-contrast node on the bottom-nav active label **[AA-1199 Q3]**.
- AI gateway tabs scroll sideways with "Providers" and "Routing" off-screen to the left once Budgets is active
  (`Providers@-181` in the probe) **[M3, no issue]**.
- Job drawer and Settings at 390: no horizontal overflow; Settings at 390 had no axe violation.

## Suggested order for the tech-lead experience

1. **F12** (rule breach, S) and **F2** bell links + labels + Escape + phone sheet (kit, S): small, visible every morning.
2. **F1** one "open items" source behind My work, status header, bell and Alerts tile (M): removes the disagreeing
   numbers; then **F3** card targets reuse it.
3. **F6 + F5** job drawer "why / what next" and the failed-list columns (M), with the Q9 label helper extended
   ([AA-1200]).
4. **F11 + F10** spend: budget-health strip with named periods, statement total first + shared month, kit `Money`
   precision rule (M).
5. **F8** maker-checker defaults and inline errors (S), **F7** skeleton (S), **F4** sidebar links and **F13** kit
   a11y (S, ride with [AA-1199]).
