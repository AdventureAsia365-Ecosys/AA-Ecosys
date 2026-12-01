---
id: OPS-08-s300-uiux-full-crm-web-8-staff-console
title: "S300 full UI/UX audit: CRM web, batch 8 (AA staff console)"
description: "Page-by-page audit of the seven AA staff console routes of the AA-Partner CRM web (/staff redirect, ops release board, one ops release, support and emergency access start, agency and trip in a session, staff signed out)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 8: AA staff console (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written by a form.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com/staff/*`, 01/12/2026 about 12:50-13:20 (UTC+7), signed in as the Dev
  E2E staff user `e2e-crm-staff@` (WORKFORCE groups `crm-ops` + `crm-support`, root ADR 0006a A10c; the saved session
  from `tools/uat/lib/signin.cjs crm-staff` was still valid, so no new code was read). One headless Chromium at a time,
  closed after each pass; free memory checked before each launch (4.2-5.0 GB available).
- **No form writes.** Every non-GET request to `*.lumiguides.it.com` was aborted in the browser (`page.route`); the log
  shows **0 blocked requests**, i.e. no POST was even attempted. Break-glass was filled (agency, reason, ticket
  `INC-7`, 60 min) and stopped at the confirm modal ("Start now" not pressed, closed with Escape). Support start was
  not reachable: no agency grants AA support on Dev today (empty state, see page 4).
- **Accepted read side effects** (the pages are built this way, inventory note `../inventory/crm-web.md:145-148`):
  7 loads of the board, each writing one `ops_release_list` event per agency listed (2 agencies); **one** open of one
  release (trip `9f0976dc`, view count 0 → 1, one access-log line in "Lữ hành Sen Vàng"). The 390 capture of that
  release was taken by resizing the same page, not by a second load.
- **Not tested live:** a live support or emergency session (banner, End session, agency overview, trips table, trip
  detail with names). Starting one is a write that e-mails the agency owners (break-glass) or needs an owner grant
  (support). These views were read in code only (`components/staff/SessionBanner.tsx`, `AgencyTrips.tsx`,
  `support/[tenantId]/page.tsx:73-113`, `trips/[tripId]/page.tsx:55-100`) and scored with a "code" note.
  The pages were seen in their no-session state, which is the state a staff member meets from a shared link.
- **WAF incident during the run:** after about 25 page loads from this machine (other S300 lanes run on the same
  address) the CloudFront viewer rule answered **429 `{"error":"rate_limited"}`** to page navigations, with a
  `default-src 'none'` CSP, for about 5 minutes (`infra/AA-CIS-Infra/modules/waf/main.tf:705-734`, limit
  `crm_edge_rate_limit` = 5000 per 5 min, `accounts/aa365/crm_edge.tf:60-63`). The signed-out, dark and OpenStep
  captures were re-taken after it cleared. See X-6.
- **Captures:** 7 routes; 1440 light on all, 390 light on ops, release, support, agency and signed out; dark on the
  board and on the OpenStep (link from another site). 16 key shots in `../shots/crm-web/b8-*.webp`.
  axe-core 4.13.0 (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, `best-practice`) on 17 captures:
  [crm-web--batch-8-aa-staff-console.axe.json](crm-web--batch-8-aa-staff-console.axe.json).
- **Code:** AA-Partner `origin/main` `a42e67ce` (`git archive` to the scratchpad; the local checkout `af2f652c` is
  behind but the staff files are identical). Paths are relative to `apps/AA-Partner/web/` unless they start with `api/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md), which did not reach `/staff`:
  `:13`, `:250`) and the README plan ([../../README.md](../../README.md) §5). Tags: **[AA-1199]** kit accessibility
  quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** copy and issue ids (Q9, Q10), **[AA-1201]** type and spacing
  tokens, lint, axe and Web Vitals in CI (M1, M15). README items not yet filed carry their number (Q13, M2, M7, M11).
  Batch 1 of this app is cited as `b1 #n` / `b1 X-n` ([crm-web--batch-1-entry-home-and-help.md](crm-web--batch-1-entry-home-and-help.md)).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every console page, 1440 and 390 light (10 captures) | `color-contrast` serious, 1 node: the shell title "AA staff console", gold `#DB9628` on white, 17 px, **2.49:1** (`app/_kit/local/StaffShell.tsx:73`) **[AA-1199 Q3]** |
| Break-glass confirm modal | same single node; the modal itself passes (Escape closes it) |
| Trip in a session, no session (`/staff/support/{t}/trips/{trip}`) | + **`page-has-heading-one` moderate**: the refused state renders no `h1` at all (`trips/[tripId]/page.tsx:46-53`) (new, page 6) |
| Staff signed out, all 4 reasons + 390 | `color-contrast` serious 1: brand line "Adventure Asia Partner" `#DB9628` on `#F8F6F2`, 20 px, **2.31:1** (`components/CenteredCard.tsx`) **[AA-1199 Q3]**, same node as b1 #10 |
| Board 1440 dark, OpenStep 1440 dark | **none** |

No horizontal overflow on any capture (390: the kit DataTable turns rows into cards,
b8-ops-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-ops-390-light.webp`)). Every tab is titled "Adventure Asia Partner" (the staff console
name never appears in the tab) and the first 5 Tab stops on every console page are the top bar, no skip link
**[AA-1199 Q6]**. Google Fonts CSP error on every page **[AA-1199 Q15]**. No `loading.tsx` / `error.tsx` under
`app/staff` (`find app/staff`: only `page.tsx` and route handlers) **[AA-1199 Q8]**; the board took 5.0 s and the
`/staff` redirect plus board 9.0 s to render, with a blank page until then (Playwright timing, this run).

## Batch-wide findings (new evidence)

### X-1. Ids where people need words: trip "9f0976dc", departure and booking UUIDs (high, M)
- The board's Trip column, the release title, the agency trips table and the trip title all show an 8-character
  slice of a UUID: "Trip 9f0976dc" (b8-release-1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-release-1440-light.webp`);
  `ops/[tenantId]/[tripId]/page.tsx:70` uses `trip_ref`, which the API fills with that slice;
  `components/staff/AgencyTrips.tsx:33` and `support/[tenantId]/trips/[tripId]/page.tsx:61` cut `trip_id.slice(0, 8)`
  themselves). The Departures column and the release summary print full Booking UUIDs in monospace
  ("824ac043-95cd-4b98-9e6a-9ba539a26202", `components/staff/OpsBoard.tsx:91-93`, release `page.tsx:97-102`), and the
  help line asks the reader to "Look up the departure ids shown" in another app (`lib/i18nStaff.ts:41`).
- An ops person cannot tell trips apart, say one on the phone, or find it in Booking without copy-paste.
- Do: the API sends a human label per release (tour title + departure date, e.g. "Tropical Jewels · 20 Nov", which
  the release already holds in `doc.lines[].title`, `page.tsx:126`) and a deep link per departure to the Booking admin
  departure page (the board already gets `incident_admin_url`). Keep the short id only as a secondary copyable chip.
  Same ask as README Q10 ("replace UUID with tour name") for this console.

### X-2. Counts that read wrong: "1 times", "1 children", "Travellers 1" next to a party of 3 (medium, S)
- "1 times" in the Opened column and "opened 1 times so far" (`lib/i18nStaff.ts:62`, `:74`), "2 adults, 1 children"
  (`:81`) (b8-ops-1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-ops-1440-light.webp`), b8-release-1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-release-1440-light.webp`)).
  The CRM already has `plural()` with `.one` keys for exactly this (`lib/i18n.ts:5773-5777`, `lib/i18nPlurals.ts`);
  the staff files call it 0 times (`grep -c "plural(" components/staff app/staff`).
- The board says **Travellers 1** for trip `9f0976dc`; the release says **Party 2 adults, 1 children** and lists one
  traveller. The first is the number of shared traveller records (`traveller_count`), the second the booked party.
  Nothing says that 2 of 3 people have no details shared yet, which is the thing ground ops must chase.
- Do: plural keys for the 4 strings; label the board column "Details shared" as "1 of 3 travellers", and in the
  release show "3 travellers booked · 1 with details" above the table. [AA-1200 Q10] covers typo-class copy only, so
  this is new.

### X-3. Thresholds and windows are constants in code, not admin settings (medium, M)
- Board windows 14/30/60/120 days and default 60 (`lib/staffConsole.ts:127-128`), a hidden 14-day look-back
  (`api/app/ops_release/staff.py:46,136`), the 7-day "deleted soon" tone (`lib/staffConsole.ts:149-151`),
  break-glass 15-60 minutes (`:204-205`, and the minutes are also in the copy, `lib/i18nStaff.ts:125,129`), the
  90-day deletion written into the subtitle (`:36`), page size 25 (`lib/staffConsole.ts:290`), T-21 in the badge
  copy (`:58`). Standing rule: every threshold is editable on an admin page; today a change needs a deploy of both
  web and API and the copy drifts.
- Do: read these from the CRM platform settings the CIS admin already edits for agencies (the API's settings source,
  `staff.setting.*_own` "Set by AA for this agency / Platform setting", `lib/i18nStaff.ts:183-191`) and render the
  numbers into the copy with `fmt`.

### X-4. One-off frame parts instead of the kit (medium, M) [partly AA-1201]
- Three private copies of a label/value `Row` (`ops/[tenantId]/[tripId]/page.tsx:23-30`,
  `support/[tenantId]/page.tsx:24-31`, `support/[tenantId]/trips/[tripId]/page.tsx:21-28`), four copies of
  `const mono = "ui-monospace, …"` (OpsBoard, ExtraNightsBoard, AgencyTrips, release page), a hand-made "← Back"
  link on 4 pages instead of the kit `Breadcrumb`, the agency-side `PageTitle` / `Panel` instead of kit
  `PageHeader` / `Section` (0 uses of `Breadcrumb`, `PageHeader`, `EmptyState`, `DateText` in the staff files), a
  custom amber/red `SessionBanner` (`components/staff/SessionBanner.tsx:55-71`). 10 font sizes from 11 to 18 px and
  56 raw `gap`/`padding`/`borderRadius` numbers in the staff files **[AA-1201 M1]**.
- The "← Back" link is a block element 1408 px wide and 20 px tall (measured), so the whole row is a click target
  and the link text sits alone at the left (b8-support-agency-nosession (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-support-agency-nosession-1440-light.webp`)).
- Do: a kit `KeyValueList` (label/value rows, mono option, copy button) used by the three pages and by the CIS /
  Booking detail drawers that hand-roll the same thing; kit `Breadcrumb` ("Ops releases › Trip …"); kit `PageHeader`
  for the title; a kit `SessionBanner`/`Callout` tone pair if CIS view-as (AA-1157 banner) is the same pattern.

### X-5. Times are shown in UTC to staff who work in Vietnam time (low, S)
- Banner "Ends …", "Allowed until …", "Your session is open until …" and the session and stage history all pass
  `"UTC"` (5 places: `SessionBanner.tsx:31`, `SupportStart.tsx:48`, `BreakglassStart.tsx:109`,
  `SessionHistory.tsx:27`, `trips/[tripId]/page.tsx:93`). The label says "UTC", so it is not wrong, but a 15-minute
  emergency session ending "1 Dec 2026, 6:12 am UTC" makes the reader do arithmetic under time pressure.
- Do: the staff member's browser zone with the zone label, plus a relative "in 14 min" (kit `DateText` /
  `relativeTime`, `app/_kit/core/DateText.tsx:20-32`).

### X-6. A rate-limited page is a raw JSON body under a CSP that blocks everything (medium, S, Infra)
- During this run the CRM edge answered page navigations with HTTP 429 and the body `{"error":"rate_limited"}`
  (`raw` log of the first pass: `/staff/signed-out`, `/staff/ops`, `/staff/support/<uuid>`, `/_next/static/chunks/*`).
  A staff member (or an agency behind one office NAT) sees a JSON line, no product name, no "try again in a few
  minutes". The cause here was several audit lanes on one address, which is also what an office looks like.
- Do (Infra, free): a second custom response body `rate_limited_html` (short HTML page, same security headers, inline
  style allowed by a hash) for requests whose `Accept` contains `text/html`; keep JSON for API calls. Same for the
  403 `blocked` body.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean is
over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/staff` (redirect) | – | – | 4 | – | – | 3 | 4 | – | – | 4 | **3.8** |
| `/staff/ops` | 3 | 2 | 3 | 4 | 2 | 3 | 3 | 4 | 2 | 3 | **2.9** |
| `/staff/ops/[tenantId]/[tripId]` | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 4 | 2 | 2 | **2.9** |
| `/staff/support` | 3 | 3 | 3 | 2 | – | 3 | 3 | 4 | 3 | 3 | **3.0** |
| `/staff/support/[tenantId]` (no session live; session view from code) | 2 | 3 | 2 | – | 3 | 2 | 3 | 4 | 2 | 2 | **2.6** |
| `/staff/support/[tenantId]/trips/[tripId]` (same) | 1 | 3 | 2 | – | – | 2 | 2 | 4 | 1 | 2 | **2.1** |
| `/staff/signed-out` | 3 | 4 | 3 | – | – | 2 | 3 | 4 | 2 | 3 | **3.0** |

### 1. `/staff` — redirect to the first section (score 3.8)

Live: `/staff` → `/staff/ops` for a `crm-ops` member (HTTP 200 after a server redirect, 9.0 s to a rendered board in
this run). Code: `app/staff/(console)/page.tsx:8-11`, `homeFor` (`lib/staffConsole.ts:375-377`): ops first, else
support. Anonymous `/staff/ops` → managed login on `staff-auth.lumiguides.it.com/login` (checked live).

Top issues:
1. **A redirect, not a home** (medium, M): staff who hold both groups (the E2E user does) land on the board and never
   see that, for example, an agency granted support an hour ago. The console has two sections and no place that says
   what needs a person now.
2. **Blank screen while the board loads** (medium, S): no `loading.tsx`, 5-9 s on Dev **[AA-1199 Q8]**.
3. Tab title "Adventure Asia Partner" on every staff page **[AA-1199 Q6]**.

Redesign idea: make `/staff` a **"Today" page** (README M2 pattern, kit `NeedsYouNow`): three counters with links,
"Releases departing in 21 days with missing details: 5", "Extra-night requests open: 0", "Agencies allowing support
now: 0 · Your open sessions: 0"; below, the last 5 access events you caused. Keep the redirect only for single-group
users.

### 2. `/staff/ops` — ops release board and extra-night requests (score 2.9)

Shots: b8-ops-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-ops-1440-light.webp`), b8-ops-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-ops-390-light.webp`),
b8-ops-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-ops-1440-dark.webp`). Live data: 5 releases (2 agencies), 0 extra-night
requests. axe: shell title only.

Top issues (new):
1. **The window label is wrong and past trips mix with coming ones** (high, S): the control says "Departing within
   14 / 30 / 60 / 120 days" (`lib/i18nStaff.ts:37-38`), but the query also takes every release that started in the
   last 14 days (`api/app/ops_release/staff.py:46,63-65,136`). Live, the "14 days" view shows the same 5 rows as
   "120 days", the first two already back (20-25 Nov, 26-29 Nov; today 1 Dec), each with a red **"Missing 21 days
   before departure"** badge (`OpsBoard.tsx:82`). The ground team cannot see at a glance which departures are
   actionable.
2. **No order by urgency, no completeness filter** (medium, S): rows sort by start date (`staff.py:67`); the only
   columns that matter for action (details missing, days to departure) are badges inside a free-text cell
   ("0 of 1 complete · Booking details: 1 · Waiver: 1 · Arrival flight: 1 · Departure flight: 1 · MISSING 21 DAYS
   BEFORE DEPARTURE", `OpsBoard.tsx:64-86`). Uppercase tracked badges make the line hard to read **[AA-1199 Q11]**.
   "Booking details: 1" means "1 traveller lacks booking details", which the copy does not say (`lib/i18nStaff.ts:64-67`).
3. **9 columns at 980 px minimum, 3 of them ids** (medium, M): Trip slice, Departures UUIDs, Opened count (X-1).
   "Opened 1 times" (X-2). "Deleted in 84 days" is a privacy fact, not an ops task, yet it has its own column.
4. **The extra-nights table is a second page under the first** (low, S): own `h2` 16 px vs page `h1` 24 px with a
   24 px margin (`components/staff/ExtraNightsBoard.tsx:55-56`), and when empty it still shows the "Columns" picker
   and a 150 px empty illustration (README **Q13**). There is no action on a request (quote from a hotel happens in
   Booking, with no link to it).

Redesign idea: **an ops queue, not a ledger.** Tabs "Departing (next N days)" / "Back, details kept" / "Withdrawn";
default sort by days to departure. Each row: **tour name + departure date** (link), agency, "3 travellers · 1 with
details" as a small progress bar, the missing items as icons with a tooltip, T-21 as a red left border only while it
still applies, and one row action "Open in Booking" (departure deep link). Extra nights become a third tab with a
count badge and an "Open in Booking" action per request. Window values from settings (X-3).

### 3. `/staff/ops/[tenantId]/[tripId]` — one ops release (score 2.9)

Shots: b8-release-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-release-1440-light.webp`), b8-release-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-release-390-light.webp`).
Record: Lữ hành Sen Vàng, trip `9f0976dc`, 1 traveller row. Bad id → b8-release-badid (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-release-badid-1440-light.webp`).

Top issues (new):
1. **Title is an id and the subtitle is a privacy notice** (medium, S): "Trip 9f0976dc" / "This view is counted and
   shown to the agency (opened 1 times so far)" (`page.tsx:69-72`). The tour name appears only in the third card.
2. **Party and travellers disagree** (medium, S): "2 adults, 1 children" above a table of one person (X-2). The
   ground team needs "2 people still missing" stated, not inferred.
3. **Summary card mixes four kinds of facts** (low, S): agency, time zone, dates, party, completeness, two UUID rows,
   deletion date, version, and an incident link on two rows with an empty label (`page.tsx:110-119`). On 390 it is
   one long column of 12 rows before the travellers (b8-release-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-release-390-light.webp`)).
4. **Raw codes in the travellers table** (low, S): age band `"18_64".replace("_", "–")`, dietary / mobility / insurance
   / room codes by `replace(/_/g, " ")` (`components/staff/ReleaseTravellers.tsx:15,20,25,27`), not translated labels;
   the Vietnamese view will show English codes.
5. **A bad id leaves the console** (low, S): `/staff/ops/not-a-uuid/x` renders the root 404 without the staff shell,
   "Adventure Asia Partner · 404 · This page does not exist. Home", and Home goes to `/` (the agency/studio entry),
   not `/staff` (b1 X-3, staff variant).

Redesign idea: **header = what and when**: "Tropical Jewels: Bohol, Dumaguete and Siquijor · 20-25 Nov 2026 ·
Lữ hành Sen Vàng", status chip ("1 of 3 travellers ready"), primary action **"Download supplier list"** and
secondary "Open departure in Booking" / "Flag incident" in the header. Then one table "Travellers" with a row per
booked person (missing ones as placeholder rows "Traveller 2 · details not shared yet"). Version, deletion date and
the view count move to a small "Record" footer with the audit sentence.

### 4. `/staff/support` — start support or emergency access (score 3.0)

Shots: b8-support-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-support-1440-light.webp`), b8-support-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-support-390-light.webp`),
b8-support-breakglass-empty-error (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-support-breakglass-empty-error-1440-light.webp`),
b8-support-breakglass-confirm (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-support-breakglass-confirm-1440-light.webp`). Live: 0 agencies grant
support; the break-glass agency list has **67 options** (synthetic agencies incl. "Load Test Agency 01…").

Top issues (new):
1. **Break-glass defaults to the maximum, 60 minutes** (medium, S): `useState(String(BREAKGLASS_MINUTES_MAX))`
   (`components/staff/BreakglassStart.tsx:33`). Emergency access is least-privilege by design ("15 to 60 minutes");
   the default should be the minimum, the person raising it on purpose.
2. **Validation speaks in field labels, in one line under the button** (medium, S): empty form → "Choose an agency";
   minutes 90 → the error text is the label itself, "Minutes (15 to 60)"; no reason → "Reason"
   (`BreakglassStart.tsx:44-50`; live: `bgMinutes`, `bgEmpty` in the run log). Fields get no `aria-invalid` and no
   message next to them. README **M7** (kit form behaviour), not filed.
3. **A 67-item native select with no search** (medium, S): `Select` with every agency (`BreakglassStart.tsx:74-81`);
   in an incident the person types a name. "(Agency locked)" is appended to the label text.
4. **Field row misaligned** (low, S): the Ticket field's hint pushes its label 24 px above the other three
   (`alignItems: "end"`, `BreakglassStart.tsx:70`; visible in the shots).
5. **The "Agencies that allow AA support now" panel is a sentence when empty** and does not say how to ask an agency
   (no contact, no link to the agency's owner list) (`SupportStart.tsx:84-89`).
6. Good: the confirm modal is explicit ("You will read Atlas & Hearth without the owner's permission for 60 minutes.
   The owners are e-mailed now and AA ops are alerted"), destructive tone, Escape closes it, axe clean (focus order not tested).

Redesign idea: **two clear cards side by side on desktop**, "With the owner's permission" (list of granting agencies
as rows: name, allowed until (relative), names shown/hidden, "Start session" with a ticket field in a small dialog) and
"Emergency access" (red outline). Emergency becomes a 3-step dialog: search agency (combobox) → reason + ticket +
minutes (default 15, slider with the settings range) → the confirm text. Errors inline per field.

### 5. `/staff/support/[tenantId]` — one agency in a session (score 2.6; live without a session)

Shot: b8-support-agency-nosession-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-support-agency-nosession-1440-light.webp`)
(Atlas & Hearth, no session ever). OpenStep from another site: b8-openstep-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-openstep-1440-dark.webp`).
Live session view: code only (`page.tsx:73-113`).

Top issues (new):
1. **"No session" is shown as an error with a red warning icon and no way on** (medium, S): `ErrorState` with "You
   have no open session in this agency." (`page.tsx:62-71`). It is the normal state for a shared link. No "Start a
   support session" (if granted) or "Emergency access for this agency" (crm-ops) button, though the page knows the
   agency id; the session history panel appears only if the user had sessions (`:69`).
2. **Session view in code: settings dump, pipeline as one sentence** (medium, M): "Trips per stage" is
   `Object.entries(o.pipeline).map(... ).join(" · ")` (`page.tsx:86-90`); the settings card lists every setting row
   including "Base currency" and "Exchange rates" (`lib/i18nStaff.ts:194-196`, rendered by `settingRows`), which on a
   USD-only platform is noise for support. Status and locale print raw values (`o.status`, `o.default_locale`,
   `page.tsx:84-85`).
3. **OpenStep uses a text link for its only action** (low, S): "Open the page →" (`components/staff/OpenStep.tsx:19-21`)
   where the decision deserves a button pair ("Open and log it" / "Back to Support access"); the explanation is good.
4. Session banner (code): `role="status"` without `aria-live` politeness choice, End session with no confirm and no
   undo, the end time in UTC (X-5).

Redesign idea: **agency case page**. Header: agency name, status chip, the session banner fixed under the top bar with
a countdown ("Emergency · ends in 14 min · Ticket INC-7 · End session"). No session: a kit `EmptyState` "You have no
open session here" with the right primary action for the user's group. With a session: 4 KPI tiles (trips per stage
as a mini bar), "Settings that matter for support" (AI on/off and budget, form limit, validation level) with the rest
behind "All settings", then the trips table.

### 6. `/staff/support/[tenantId]/trips/[tripId]` — one trip in a session (score 2.1; live without a session)

Shot: b8-support-trip-nosession-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-support-trip-nosession-1440-light.webp`) (a real
tenant/trip pair from the board, no session). axe: `page-has-heading-one`.

Top issues (new):
1. **Wrong message for "never had a session"** (high, S): the page says "This session has ended. The agency owner may
   have ended AA support." (`staff.refused.support_session_ended`, `lib/i18nStaff.ts:153`) to a user who never
   started one. It blames the agency owner for something that did not happen.
2. **No heading, no agency, no trip** (medium, S): the refused branch renders only Back + `ErrorState`
   (`page.tsx:46-53`); axe `page-has-heading-one`. The user cannot tell which agency or trip the link was for.
3. Session view (code): title "Trip {first 8 of trip_id}" (`page.tsx:61`, X-1), stage history shows the reason code
   with underscores replaced, English only (`page.tsx:94`), and dates in UTC (X-5); the hidden-names state is a grey
   sentence (`:75-78`) where a lock icon + "Names hidden: the owner did not allow names / emergency access never shows
   names" would explain why.

Redesign idea: same header as page 5 (agency + banner), then a **trip summary strip** (stage chip, waiting on, dates,
party, destinations), "Travellers" (names or the reasoned hidden state), and a **timeline** of stage changes with
translated reasons and local times. Refused state: agency name in the `h1`, the true reason from the session list
(the page already fetches `mine`, `page.tsx:43-44`), and the start action.

### 7. `/staff/signed-out` — after sign-out or a failed sign-in (score 3.0)

Shots: b8-signed-out-unavailable-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-signed-out-unavailable-1440-light.webp`),
b8-signed-out-no_group-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-signed-out-no_group-1440-light.webp`),
b8-signed-out-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b8-signed-out-390-light.webp`). axe: brand line 2.31:1 [AA-1199 Q3].

Top issues:
1. **"You are signed out" for every reason** (medium, S): the `h1` is always `staff.signedOut`
   (`app/staff/signed-out/page.tsx:26`) for `failed`, `no_group` and `unavailable` too; same defect as the agency
   page (b1 #10), copied into the staff console.
2. **"Not set up" with a Sign-in button under it** (medium, S): `?reason=unavailable` shows "Staff sign-in is not set
   up on this server yet." and the primary "Sign in with your AA staff account" button, because the button hides only
   when the config is missing, not for that reason (`page.tsx:16-17,30-36`).
3. **Brand says "Adventure Asia Partner", not the staff console** (low, S): the card brand line and tab are the agency
   product's; the "AA staff console" name appears only in the h1 sentence. A staff member who reached it from a
   bookmark does not see where they are.
4. The no-group line names a role ("Ask the tech lead") with no way to reach them (no link or address) (`lib/i18nStaff.ts:17`).

Redesign idea: **one card per outcome**, titled by what happened: "Signed out" (Sign in again), "Sign-in did not
finish" (Try again + likely causes), "Your account has no staff console access" (no sign-in button; "Request access"
mailto to the platform team with the e-mail pre-filled), "Staff sign-in is unavailable" (no button; "Try again
later"). Brand line "AA staff console" with the environment badge, language switch in the footer.

## Not checked

- A live support session and a live break-glass session (write: e-mails owners / needs an owner grant). Banner,
  End session, agency overview, trips table, trip detail with names: code only.
- The `crm-support`-only view (the E2E user holds both groups; code: `support/page.tsx:20-25`, ops nav hidden by
  `StaffShell.tsx:33-36,53`), and a staff account with no group (code: `signed-out?reason=no_group` page only).
- Vietnamese UI (the staff strings have VI copies, `lib/i18nStaff.ts:230+`); screen reader; manifest CSV download
  (logged and shown to the agency, so not pressed).
- Web Vitals beyond the Playwright timings above.

## Proposed follow-ups (not filed; for the tech lead)

1. **Ops board fix pack** (S): correct window label + split past/coming, urgency sort, plural keys, "1 of 3
   travellers" (issues 2.1-2.3, X-2). Web + one API field.
2. **Human trip and departure labels + Booking deep links** across the staff console (M, X-1). API + web.
3. **Staff console settings** for windows, break-glass range (default = minimum), deletion and T-21 days (M, X-3).
4. **Session state copy and actions**: true "no session" message, `h1` with agency name, start actions on pages 5
   and 6; signed-out per-reason titles and no sign-in button for unavailable/no_group (S).
5. **Kit `KeyValueList` + `Breadcrumb` + `PageHeader` adoption** in the staff console (M, X-4) [AA-1201 overlap].
6. **WAF HTML body for 429/403 on page navigations** (S, Infra, X-6).
