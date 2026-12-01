---
id: OPS-08-s300-uiux-full-crm-web-5-grow
title: "S300 full UI/UX audit: CRM web, batch 5 (Grow)"
description: "Page-by-page audit of the six Grow routes of the AA-Partner CRM web (Reports, Marketing, Suppliers, Services, Library, Automations): live captures at 1440 and 390 for owner, agent and assistant, Reports and Automations in dark, axe on each, code read, scores on ten heuristics, top issues and one."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 5: Grow (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 12:55-13:05 (UTC+7). Identities from
  `tools/uat/lib/crm-signin.cjs` (saved partner-pool sessions, nothing typed, no code printed): `A` = owner and `B` =
  assistant of the synthetic agency "Lữ hành Sen Vàng" (the one with real volume: 227 inquiries, 4 suppliers, 1 rule,
  1 campaign), `RO` = owner and `RA` = agent of "E2E Pilot Rehearsal Travel" (campaigns off on its plan, no rules).
  A read-only BFF probe (GET only) chose the identities. **No Dev record had a service**: `GET /services` returned 0
  rows for all four identities, so the Services table was not seen with data.
- **No writes.** Every non-GET request was aborted in the browser and logged: the log is empty for every run. Opened
  but not saved: "New campaign" editor, supplier "Open" (edit form), "Add supplier", "Add a service", "New automation"
  modal. Not pressed: Save, Delete, Archive, Pause, Add (library), Check who gets it, the contact reveal (a POST).
  "Preview" on a rule is a GET and was pressed. Failure states were faked in the browser only (`/bff/workflows/**`
  answered 500 by Playwright, nothing reached Dev).
- **Captures:** 36 page loads: 1440 light for every page and every open editor, 390 light for all six, Reports and
  Automations 1440 dark, role variants (assistant on all six, agent on Automations / Services / Marketing, the
  plan-off owner on Marketing / Automations / Reports). One headless browser at a time, closed after each run
  (`free -h` before each: 4.2-4.9 GiB available). axe-core (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`,
  `best-practice`) on every capture, plus title, `h1`, headings, font sizes, text under 12 px, targets under 24 px,
  currencies on the page, failed requests, DOMContentLoaded / network idle. Compact results (no page text, no e-mail):
  [crm-web--batch-5-grow.axe.json](crm-web--batch-5-grow.axe.json). Key shots: `../shots/crm-web/b5-*.webp` (16 files,
  all under 225 KB). E-mail addresses and one personal member handle were replaced in the DOM before each shot.
- **Code:** AA-Partner `origin/main` `a42e67ce` (exported with `git archive` to the scratchpad; the local checkout is
  `af2f652c`). Paths are relative to `apps/AA-Partner/web/` unless they start with `api/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md)), the README plan
  ([../../README.md](../../README.md) §5), the system inventory ([../system/inventory.md](../system/inventory.md) §4.3,
  K5, K9) and batch 1 ([crm-web--batch-1-entry-home-and-help.md](crm-web--batch-1-entry-home-and-help.md) X-3).
  Already filed, tagged and not argued again: **[AA-1199]** kit quick wins (Q3, Q4 nav group labels, Q5, Q6 title /
  `h1`, Q7, Q8 route loading/error, Q11 uppercase, Q14, Q15 fonts CSP), **[AA-1200]** copy Q9/Q10, **[AA-1201]** type and
  spacing tokens + lint + axe in CI. Unfiled README / inventory items are tagged by number (Q13, M2, K5, K9).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page, 1440 light and dark (all roles) | `color-contrast` serious 4-6 nodes, all in the shell: the sidebar group titles CRM / Money / Grow / Apps **[AA-1199 Q4]** and the agency card role line "Owner · Test agency" 11 px `#8A929D` on `#2A333E` 4.06:1 (4.49:1 dark), already raised in batch 1. No page-body contrast failure in this batch. |
| `/reports` (1440 light, dark, 30-day, assistant, plan-off owner) | + `landmark-unique` moderate 1: the kit `DataTable` gives every sideways-scrolling table the same region name "Scroll sideways to see every column" (`app/_kit/core/DataTable.tsx:677-679`); Reports has three such tables at 1440, so screen-reader users get three identical landmarks. **New, kit.** |
| `/suppliers` (owner, assistant) | + `empty-table-header` minor 1: the actions column has `header: ""` (`components/ledger/SuppliersView.tsx:223`). |
| Every 390 capture | none (the sidebar is off-canvas) |
| `/marketing` editor open | none flagged, but the "News about our agency" switch has **no visible label** (X-5): axe passes it because the kit puts the text in `aria-label` only. |

Measured, not flagged by these tags: every tab is titled "Adventure Asia Partner" **[AA-1199 Q6]**; the Google Fonts
CSP error on every load **[AA-1199 Q15]**; text under 12 px: Reports 71 nodes, Automations 27, Suppliers 11 (the 11 px
uppercase `Panel` and table headers, **[K5]**, **[AA-1201]**); targets under 24 px: the Reports period and owner links
(20 / 18 px high, 25 links), the Library "Open →" links (19 px), the rule editor close button (18 x 18). No
horizontal page overflow on any capture.

## Batch-wide findings (new evidence)

### X-1. Failures on Grow pages are silent (high, S)
- Rule "Preview": on success the count is appended to a 12 px meta line ("0 running · 5 finished · Applies to 102 live
  trips now"); when the read fails nothing happens at all (`components/workflows/AutomationsBoard.tsx:58-59`,
  `if (!res.ok) return;`). Shot: b5-automations-preview-ok-vs-fail (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-automations-preview-ok-vs-fail.webp`)
  (top: success, middle: the same click with the BFF answering 500).
- "Trips missing an automation": a failed `GET /workflows/coverage` leaves the panel with only its help text, neither
  "Every trip has its automations" nor an error (`components/tags/CoveragePanel.tsx:282-283`, `view` stays `null`;
  same shot, bottom). There is no loading state either, so a slow read and a failed read look the same.
- Reports: when `GET reports/profit` fails, the whole Profit section simply disappears (`app/(crm)/reports/page.tsx:382`);
  when `GET members` fails, the owner filter collapses to Everyone / Mine and every row of Team activity is labelled
  "Former member" (`page.tsx:65-69`), which reads as staff turnover, not an error.
- Do: every client read in these panels gets the kit triple (skeleton, data, inline `ErrorState` with Retry); section
  reads on server pages render an inline `ErrorState` in the section instead of omitting it. Same pattern as batch 1
  X-1 (Home). Not filed.

### X-2. Thresholds and targets of this group are code constants, not settings (high, M)
- The 19 "How the CRM is working for you" targets are a dict in the API (`api/app/reports/service.py:491-511`:
  inquiries with a budget ≥ 80 %, first reply ≤ 120 min, deposits in 48 h ≥ 70 % ...).
- "Stalled" = 14 days (`api/app/reports/queries.py:17`) and the number is also typed into the copy ("Stalled: in the
  same stage for more than 14 days", `lib/i18n.ts:198`), so changing the constant would leave the page lying.
- "Quiet" = 3 days exists twice (`api/app/stages.py:88` and `api/app/reports/queries.py:18`), plus the copy "quiet for
  3 days" (`lib/i18n.ts:255`).
- "Ready to travel again" after 9 months (`api/app/tags/model.py:68`); "Run" on coverage applies to at most 100 trips
  (`components/tags/CoveragePanel.tsx:218`, the API limit).
- Standing rule: every threshold editable on an admin settings page. Do: one `crm.report_settings` (platform default in
  CIS admin settings, agency override for the owner in CRM Settings > Reports), read by the API and passed to the page
  as data; copy uses `{days}` placeholders. Campaign limits already work this way (`options.daily_limit`,
  `components/campaigns/CampaignEditor.tsx:311`), so the pattern exists. Not filed.

### X-3. Destructive actions: no confirm on two pages, and UI and API disagree on who may delete (medium, S)
- Supplier "Delete" and service "Delete" fire on the first click with no confirm and no undo
  (`components/ledger/SuppliersView.tsx:235`, `components/catalogue/ServicesView.tsx:265`); a supplier goes to the trash
  (`api/app/routers/ledger.py:362-370`) but the page never says so or offers Undo. In the same nav group Campaigns and
  Automations use the kit `ConfirmModal` (`components/campaigns/CampaignsPanel.tsx:92`,
  `components/workflows/AutomationsBoard.tsx:186-199`).
- The assistant sees "Add supplier" and "Open" (edit) but not "Delete" (`SuppliersView.tsx:234`); the API allows all
  three to the assistant (`Action.TRIP_EDIT`, `api/app/routers/ledger.py:330-370`). Shot:
  b5-suppliers-assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-suppliers-assistant-1440-light.webp`). Either the UI hides too much or
  the API allows too much; decide once and drive both from one capability flag in the list response (as
  `workflows.can_edit` already does).
- Do: kit `ConfirmModal` naming the object and the consequence, then a kit toast with Undo for trash moves (README M11
  covers `window.confirm`, not missing confirms).

### X-4. Three edit patterns in one nav group (medium, M)
- Suppliers opens its edit form **inside the Name cell** of the table row, stretching the row to ~590 px with the row
  buttons floating mid-height on the right (b5-suppliers-open-row (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-suppliers-open-row-1440-light.webp`),
  `SuppliersView.tsx:197-207`); Services does the same (`ServicesView.tsx:223-225`); Campaigns opens its editor inline
  above the list (b5-marketing-editor (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-marketing-editor-1440-light.webp`)); Automations uses a
  modal whose Save sits below ~940 words of form (`components/workflows/RuleEditor.tsx:250,367`,
  b5-automations-new-modal (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-automations-new-modal-1440-light.webp`)).
- Do: one kit pattern for "edit a record from a list": a right `Drawer` with a sticky footer (Save / Cancel, dirty
  guard of README M7), the list stays readable behind it. Build it once in the CIS canonical kit (ADR 0016) and use it
  on all four pages.

### X-5. Kit gaps seen here (medium, S, kit)
- **Switch without a visible label.** Kit `Switch` renders only the toggle and puts `label` into `aria-label`
  (`app/_kit/core/Buttons.tsx:453-462`; the CIS canonical copy is identical). In the campaign editor the user sees a
  bare toggle above "Only clients with these tags" and cannot know it means "News about our agency (no booking links)"
  (`components/campaigns/CampaignEditor.tsx:302`, `lib/i18nCampaigns.ts:64`). WCAG 2.2 SC 3.3.2 Labels or Instructions
  ([W3C](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html)). Fix in the kit: render the label
  text next to the toggle (clickable), keep `aria-label` only for icon-only use. Two more CRM uses benefit
  (`components/workflows/TasksBoard.tsx:217`, `components/tags/TagsSettings.tsx:133`).
- **Identical scroll-region names** (axe `landmark-unique`, above): name the region from the table's caption or
  `tableId` ("Open trips now, scroll sideways").
- **Column picker on tiny tables:** "Columns" sits above 3-row and 4-row tables on Reports and Suppliers
  (b5-reports-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-1440-light.webp`)); README **Q13** (not filed) covers it.
- Not filed.

### X-6. USD-only rule broken on Reports and Services (medium, S)
- Reports "Outstanding payments" shows separate VND rows ("Open invoices (VND) 2,802,720 VND", "Balances not invoiced
  yet (VND)") and "Received in this period: 21,222.00 USD · 2,802,720 VND"
  (b5-reports-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-1440-light.webp`); per-currency rows built at
  `app/(crm)/reports/page.tsx:316-343`).
- The service form asks for a free-text **Currency** (default "USD", any 3 letters accepted,
  `components/catalogue/ServicesView.tsx:60,116-117`; b5-services-add-form (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-services-add-form-1440-light.webp`)).
- Do: per **[K9]**, money through the kit `Money` with the currency list from the admin currency setting (USD only
  shown today; other currencies hidden, not dropped); the service form drops the field while only USD is on.

### X-7. A rate-limited page is raw JSON (medium, S, Infra)
- During the first assistant run, four page loads in a row answered **HTTP 429 with the body
  `{"error":"rate_limited"}`** and nothing else (the WAF rule `CloudFrontViewerRateLimit`,
  `infra/AA-CIS-Infra/accounts/aa365/crm_edge.tf:72`); a reload 4 s apart answered 200 (recorded in the axe JSON
  `meta.note_429`). Caveat: several S300 audit lanes shared this machine's address at that moment. The limit is keyed by
  viewer address, so an agency office behind one NAT shares one budget too.
- Do: a WAF custom response body that is a small branded HTML page ("Too many requests from your network. Wait a
  minute and reload.", with `Retry-After`), plus the CRM showing the same text when a BFF call gets 429. Not filed.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean
is over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/reports` | 2 | 2 | 3 | – | 2 | 3 | 3 | 2 | 2 | 3 | **2.4** |
| `/marketing` | 3 | 3 | 2 | 2 | – | 3 | 3 | 4 | 2 | 2 | **2.7** |
| `/suppliers` | 3 | 3 | 3 | 2 | 3 | 2 | 3 | 4 | 2 | 2 | **2.7** |
| `/services` | 3 | 3 | 3 | 2 | – | 2 | 4 | 4 | 3 | 3 | **3.0** |
| `/library` | 2 | 2 | 2 | – | – | 3 | 3 | 4 | 3 | 3 | **2.8** |
| `/automations` | 2 | 2 | 3 | 3 | – | 2 | 3 | 3 | 3 | 3 | **2.7** |

### 1. `/reports` (score 2.4)

Shots: b5-reports-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-1440-light.webp`) (owner, full page),
b5-reports-1440-dark-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-1440-dark-top.webp`),
b5-reports-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-390-light-top.webp`),
b5-reports-390-light-month-cards (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-390-light-month-cards.webp`). axe: shell only +
`landmark-unique`. Network idle 6.5-10.1 s (owner), 3.6 s (assistant, no money and no profit read).

What is live: 14 panels of equal weight (KPI tiles, Conversion, Open trips, Lost and cancelled, Lead sources, Client
choices, Revenue and margin, Top products, Outstanding payments, Team activity, Profit, 19-row success checklist, AA
insights line). **4,059 px at 1440 and 12,208 px at 390** (about 14 phone screens). Dark mode renders cleanly.

Top issues (new):
1. **No order of importance** (high, M): the money the owner opens Reports for (Sold, Margin, Profit) is below the
   first screen; Profit is the 11th block; the success checklist ends the page with 19 rows. Every panel title is the
   same 11 px uppercase `Panel` **[K5]**.
2. **Tables cut at 1440** (high, S): Open trips (4 cols), Lead sources (4), Revenue by month (5) and Team activity (6)
   all show "Scroll sideways to see every column" on a 1440 desktop; the last column (Median age, Win rate, Margin %,
   Reply) is hidden. Cause: `ReportTable` sets `tableMinWidth = cols x 110` (`components/reports/ReportTable.tsx:190`)
   inside a 340 px grid cell (`app/(crm)/reports/page.tsx:145`).
3. **Empty months fill the page** (medium, S): Revenue by month lists all 12 months, 10 of them "0.00 USD" rows; on a
   phone each is a 4-line card (~1,300 px of zeros,
   b5-reports-390-light-month-cards (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-390-light-month-cards.webp`)). A 12-bar chart with
   the two non-zero months labelled, the table behind "Show table", would say the same in 200 px.
4. **Rows link to unfiltered lists** (medium, S): every Open-trips stage links to plain `/pipeline` (`page.tsx:174`),
   every payment row to plain `/payments` (`page.tsx:318,327`), so "Inquiry · 41 stalled" lands on the whole board.
   Pass the filter (`/pipeline?stage=inquiry&stalled=1`).
5. **Copy and data leaks** (medium, S): the subtitle prints the raw time-zone id "days in Asia/Ho_Chi_Minh"
   (`lib/i18n.ts:179`, `page.tsx:84`); the checklist shows a "Coming later" row with a target (AI drafts,
   `api/app/reports/service.py:507,512`, `lib/i18n.ts:280`), i.e. an unbuilt feature in a customer report; "Export
   CSV" locked appears twice with the same sentence (header and Profit). VND rows: X-6. Hard-coded targets: X-2.

Redesign idea: **a two-level report.** Top: period selector as a kit segmented control (not underlined links) + owner
select + one Export menu; a "Money" band first for owner/agent (Sold, Margin, Profit with sparkline and delta, README
M2 `KpiTile`), then a "Pipeline health" band (funnel as one horizontal stacked bar, stalled and quiet counts that link
to the filtered board), then tabs for the detail (Sources · Products · Payments · Team · Profit cube), each tab one full-
width table with no sideways scroll. The success checklist moves to its own "CRM health" tab showing only metrics
below target (with the target editable in settings, X-2) and hides "Coming later". Phone: the two bands and a tab
select; month tables become a chart.

### 2. `/marketing` (score 2.7)

Shots: b5-marketing-editor (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-marketing-editor-1440-light.webp`) (owner, editor open),
b5-marketing-plan-off-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-marketing-plan-off-owner-1440-light.webp`) (rehearsal owner, campaigns
off), b5-marketing-forbidden-assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-marketing-forbidden-assistant-1440-light.webp`),
b5-grow-390-light-montage (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-grow-390-light-montage.webp`) (first column). axe: shell only.

Top issues (new):
1. **Campaign editor form** (high, S): the "News about our agency" switch has no visible label (X-5); the tour search
   is a half-width input with a far-right button that repeats the placeholder ("Search tours by name" twice); there is
   no primary action (Save draft, Check who gets it, Close are all outline buttons; Schedule appears only after the
   check); merge fields are raw tokens the user must type exactly (`{{traveller_first_name}}`, `{{agency_name}}`) with
   no insert control.
2. **The page subtitle describes one panel** (medium, S): "Only the agency's own team sees this list. Adventure Asia
   never reads it." (`app/(crm)/marketing/page.tsx:74`, `lib/i18nTags.ts:130`) is the page's only description, so a
   new owner is not told what Marketing does; the privacy note belongs under "Ready to travel again".
3. **Plan-off state contradicts itself** (medium, S): "Campaigns are not on your agency's plan yet ... You can still
   read the campaigns listed here" (`lib/i18nCampaigns.ts:10-11`) over an empty list, stacked under a second large
   empty state whose title repeats the panel title ("Ready to travel again" / "Ready to travel again",
   `page.tsx:91`). No path to get the feature (no link to the plan page or to ask AA).
4. **Local filter chips** (low, S): "All clients / My clients" are links with inline chip styles
   (`page.tsx:63-71`) while the kit has `ChipButton` / segmented tabs; README Q11 caps on "NEW CAMPAIGN" at 390 vs
   sentence case elsewhere **[AA-1199 Q11]**.
5. Test data names visible on Dev ("S282 live check campaign", "Thao Sample vxgmlg") are fixtures, not a UI issue.

Redesign idea: **Marketing as an audience-to-send flow.** Header: "Marketing" with one sentence of purpose and the
primary "New campaign". Left/top: Audiences (Ready to travel again with its reason chips and consent, later more saved
segments) with a count and "Send a campaign to these N"; below: Campaigns as a kit `DataTable` (Name, State, Audience,
Sent / Waiting / Left out, Scheduled for) with row menu. The editor opens in a full-height drawer as three steps (Who →
What → When), the merge fields as insert chips, the agency-news switch with its label, and one primary per step
("Next", then "Schedule for N clients"). Plan-off: one empty state with "See plans" instead of two stacked ones.

### 3. `/suppliers` (score 2.7)

Shots: b5-suppliers-open-row (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-suppliers-open-row-1440-light.webp`) (owner, one row open),
b5-suppliers-assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-suppliers-assistant-1440-light.webp`), 390 in the montage. axe: shell +
`empty-table-header`.

Top issues (new):
1. **Edit in the Name cell, raw controls** (high, S-M): X-4; the form mixes raw `<input>`/`<select>` styled by a local
   `field` object (`components/ledger/SuppliersView.tsx:17-27,137-173`, 12 px regular labels) with one kit `Field` +
   `Input` (bold 13 px label, `:166-168`) in the same form, so the labels change weight half-way down (visible in the
   shot). Inventory row "raw form controls" (§4.3) counts these.
2. **Copy contradicts the data** (medium, S): the subtitle says "Add the hotels, guides and transport you book
   yourself" (`lib/i18n.ts:1681`) but the only categories are Flight / Insurance / Visa / Other (probe and
   `SuppliersView.tsx:143-148`), and the Services page says "Hotels, transfers and activities come from Adventure Asia"
   (`lib/i18nCatalogue.ts:9`). The new-supplier form defaults to "Flight" (`:143`).
3. **Contact reveal reads as empty** (medium, S): with no contact stored the row says "Contact name: Not set" and the
   form underneath says "Leave empty to keep the current value" (`lib/i18n.ts:1697`) for a value that does not exist;
   the reveal itself (select a reason, then Show) is a third inline mini-form inside the cell.
4. **Delete and roles** (medium, S): X-3. "Default commission (%)" header and "83.35 %" cells repeat the unit; empty
   actions header (axe).

Redesign idea: **a directory table with a side drawer.** Columns: Supplier (name + category chip), Contact (Show,
with
the reason picker in a popover), Booking lines (link to the bookings filtered by this supplier), Default commission
(owner/agent), row menu (Edit, Move to trash with confirm + Undo). AA stays pinned as the first row with a "Built in"
lock icon and no menu. "Add supplier" is the page header's primary; add/edit opens the X-4 drawer with kit fields
only. Categories and the subtitle agree (either add Hotel / Guide / Transport, or change the sentence).

### 4. `/services` (score 3.0)

Shots: b5-services-add-form (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-services-add-form-1440-light.webp`) (owner, empty, form open),
b5-services-assistant-empty (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-services-assistant-empty-1440-light.webp`). axe: shell only. The
table was not seen with rows (0 services on Dev for every identity); its columns are read from code only.

Top issues (new):
1. **Empty state is a sentence, and the wrong one for the reader** (medium, S): a plain muted `<p>`
   (`components/catalogue/ServicesView.tsx:283-285`) instead of the kit `EmptyState`; the assistant reads "Add the
   extras you sell most, then add them to a trip in one click" (`lib/i18nCatalogue.ts:10`) followed by "Prices are set
   by the owner or an agent", i.e. an instruction they cannot follow.
2. **Form details** (medium, S): Currency is free text (X-6); the two date fields are shorter than the other inputs
   and their labels are bolder (local `DateInput` inside a kit `Field` grid, `:119-120`, visible in the shot);
   group-price rows have placeholders as their only visible labels (`:128-136`); "Offered" checkbox sits apart from
   the dates it relates to; Save is small (`size="sm"`) at the end.
3. **Delete without confirm** (medium, S): X-3 (`:265`); a tier row's "Delete" also removes at once (`:138`).

Redesign idea: **a catalogue grouped by category.** An empty state with an illustration-free kit `EmptyState`, three
starter suggestions ("Visa service fee · per traveller", "Travel insurance · per traveller", "Airport fast track · per
booking") that prefill the drawer, and the primary "Add a service" (owner/agent only; the assistant sees "No service
yet. The owner or an agent adds them."). With data: a kit `DataTable` grouped by Category (Flight, Visa, Insurance,
Fee), columns Service, Price per unit, Counted, Cost (owner/agent), Valid, Status; edit in the X-4 drawer with the dates
side by side under one "Offered" switch.

### 5. `/library` (score 2.8)

Shot: b5-library-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-library-1440-light.webp`); 390 in the montage. axe: shell only.

What is live: three link cards (Message templates, Automations, Proposal lines); the fourth (Content pieces) only for
a person CIS lists in the studio (`app/(crm)/library/page.tsx:21-23`, `lib/search.ts:235-242`); the owner `A` did not
get it.

Top issues (new):
1. **A page of three links** (medium, S): "Pick one to open it" (`lib/i18nSearch.ts:38`), but nothing is picked
   here: each card is static text and a 19 px "Open →" link (the card is not the target). No count, no recent item, no
   search, 70 words of content on a 900 px page.
2. **Duplicates the navigation** (medium, S): "Automations" is both a sidebar item in the same Grow group
   (`lib/nav.ts:66`) and a Library card; Message templates and Proposal lines live under Settings
   (`/settings/templates`, `/settings/inclusions`), so the same thing has two homes.
3. Card footers are misaligned when a description is two lines (Proposal lines card), visible in the shot.

Redesign idea: **either make it a real library or remove it.** Real library: one searchable list of every reusable
item across the four sources (template, automation, proposal line, content piece) with type filter chips, usage
count, last edited, and "Use in a trip" / "Edit" actions; the Settings pages become editors reached from here. If that
is not planned, drop the route and the nav item, and let the command palette (README L4) find templates and lines.

### 6. `/automations` (score 2.7)

Shots: b5-automations-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-automations-1440-light.webp`),
b5-automations-new-modal (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-automations-new-modal-1440-light.webp`),
b5-automations-preview-ok-vs-fail (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-automations-preview-ok-vs-fail.webp`); dark and 390 captured
(axe JSON). axe: shell only.

Top issues (new):
1. **The AA library dominates** (high, S): the agency's own single rule takes 250 px; the 14 library templates take
   ~1,300 px as a flat list with no grouping (before departure / payments / client life cycle) and no filter. Each
   library row says the same thing twice: a description sentence and a trigger line ("Two days before departure, an
   urgent task ..." / "2 days before departure").
2. **Silent preview and coverage failures** (high, S): X-1.
3. **Rule editor** (medium, M): checkbox walls (13 tags, 8 stages, 3 conditions as inline checkboxes), "Days (minus =
   before)" (`lib/i18nWorkflows.ts:107,153`) asks the owner to type negative numbers, Save is at the bottom of a
   760 px modal with no sticky footer (`components/workflows/RuleEditor.tsx:250,367`), the close button is 18 x 18 px.
4. **Jargon in titles** (low, S): "(T-48 h)", "(T-21)" in template names; "0 running · 5 finished" with no link to the
   runs.
5. Status messages are a plain `<p role="status">` above the panels (`AutomationsBoard.tsx:66-71`), not the kit toast
   or `Alert`, so a success after "Archive" can appear far from the row.

Redesign idea: **"Your automations" as a table, the library as a gallery drawer.** Header primary "New automation"
plus "Browse library". Main area: a kit `DataTable` of the agency's rules (Name, When it runs, Steps count, Status
switch, Runs active / finished linking to the runs, Applies to N live trips, row menu Edit / Duplicate / Archive);
below it the coverage panel only when something is missing. The library opens as a drawer grouped by moment
(Before departure, Payments, After the trip, Client dates) with one-line cards and "Add" / "Add with starter
message". The editor becomes a drawer with "When" (trigger select + "N days before / after" as a number plus a
before/after select), "Only if" (tag and stage multi-selects instead of checkbox walls), "Then" (steps), and a sticky
Save.

## What works (keep it)

- Role gating is real: the assistant gets no money on Reports (no Sold / Margin / Profit, 770 vs 1,123 words), a
  read-only Services and Automations with a one-line reason, and a forbidden state on Marketing.
- Explanations are honest and close to the data: consent shown per client, "Each row says why", the AA insights
  opt-out sentence, the campaign daily limit read from options.
- Bars always carry the number next to them (`components/reports/ReportParts.tsx:117-124`), so nothing is read from
  colour alone; dark mode of Reports and Automations has no contrast failure in the page body.
- No horizontal page overflow at 390 on any page; tables become cards.
