---
id: OPS-08-s300-uiux-full-crm-web-4-money
title: "S300 full UI/UX audit: CRM web, batch 4 (Money)"
description: "Page-by-page audit of the six Money routes of the AA-Partner CRM web (Payments, Bookings, Bookings with AA, AA prices, Commissions, Partners): live captures at 1440 and 390 for owner, agent and assistant, two dark pages, axe on each, code read, scores on ten heuristics, top issues and one."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 4: Money (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 12:54-13:10 (UTC+7). Identities from
  `tools/uat/lib/crm-signin.cjs` (partner pool, password + authenticator read at run time with the MFA admin profile,
  never printed; the four saved sessions were still valid): `A` = owner and `B` = assistant of the synthetic
  "Lữ hành Sen Vàng" (the agency with real Money data: 4 unpaid and 17 paid invoices, 3 refund requests, 91-93 booking
  lines over 57 trips, 48-49 AA bookings, 7 commissions, 1 sales partner), `RA` = agent of the synthetic
  "E2E Pilot Rehearsal Travel" (almost empty: the empty states). Record counts come from a GET-only probe through the BFF.
- **No writes.** Every non-GET request was aborted in the browser and logged. One was fired and aborted: pressing
  **Reject** on a refund request sent `POST /bff/refund-requests/<id>/reject` at once, with no confirm step (see X-1).
  Opened but not submitted: "Record received" (commission), "Partner links", "Add partner". Not pressed: Approve
  (refund, partner commission), Mark claimed, Change due date, Write off, New link, Revoke, Deactivate, Delete, Statement
  (CSV), Download CSV, Print.
- **Captures:** 33 page loads: 1440 light for every route and the open forms, 390 light for all six, Payments and
  Bookings with AA also 1440 dark, assistant and agent views of every route. One browser at a time (`free -h` before
  each launch: 4.2-5.5 GiB available), closed after each run. axe-core 4.11.3 (`wcag2a`, `wcag2aa`, `wcag21a`,
  `wcag21aa`, `wcag22aa`, `best-practice`) on every capture, plus `h1`, text under 12 px, uppercase text, targets under
  24 px, page height, currencies on the page, DOMContentLoaded and network-idle times. Compact results (selectors and
  counts, no page text): [crm-web--batch-4-money.axe.json](crm-web--batch-4-money.axe.json). Key shots:
  `../shots/crm-web/b4-*.webp` (18 files, 2-96 KB each).
- **Code:** AA-Partner `origin/main` `a42e67ce` (exported with `git archive` to the scratchpad; the local checkout is
  `af2f652c`). Paths below are relative to `apps/AA-Partner/web/` unless they start with `api/` or `infra/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md) F9: "Bookings" vs "Bookings with
  AA" names, icons reused), the README plan ([../../README.md](../../README.md) §5) and CRM batch 1
  ([crm-web--batch-1-entry-home-and-help.md](crm-web--batch-1-entry-home-and-help.md): the forbidden state for the
  assistant, X-1 silent Home failures). Already filed, tagged and not argued again: **[AA-1199]** kit accessibility quick
  wins (Q3 gold text, Q4 nav group labels, Q5 focus ring, Q6 title / skip link, Q8 route loading/error, Q11 uppercase
  badges and buttons, Q14, Q15 Google Fonts CSP), **[AA-1201]** type/spacing tokens, lint, axe and Web Vitals in CI.
  README items not filed are tagged with their number (M4, M11, Q13).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every route at 1440 light, owner and agent (payments, bookings, aa-bookings, aa-tariff, commissions, partners, and the open "Record received" form, links modal, add-partner modal) | `color-contrast` serious **5 nodes, all in the shell**: sidebar group titles CRM / Money / Grow / Apps **[AA-1199 Q4]** and the agency role line "Owner · Test agency" (batch 1, new node, same fix). **No violation inside any Money page body** |
| Payments and Bookings with AA, 1440 dark | `color-contrast` serious 6 nodes: the same shell nodes; the role line is 4.49:1 in dark (`#8A929D` on `#222C38`) |
| Every 390 capture | none (sidebar off-canvas) |
| Assistant on aa-bookings / partners (1440) | `color-contrast` serious 4 (shell only; the Apps group is hidden for the assistant) |

The Money pages pass axe; what fails is not in axe's reach: one-click money decisions (X-1), a phone layout 539 px wide
(Bookings with AA), section failures that vanish (X-4), and tabs used as navigation (X-6). Text under 12 px on the
page body is only the 11 px uppercase table headers and Panel titles (`components/PageTitle.tsx:33-44`, 11 px,
`textTransform: uppercase`) **[AA-1199 Q11, AA-1201]**. Load: DOMContentLoaded 0.6-4.7 s, network idle 2.7-12.5 s
(every page renders on the server, `force-dynamic`, no `loading.tsx` in `app/(crm)/` **[AA-1199 Q8]**; AA prices and
Bookings with AA wait up to 30 s on AA, `lib/aaTariff.ts:14`, `app/(crm)/aa-bookings/page.tsx:38`).

## Batch-wide findings (new evidence)

### X-1. Money decisions go out on one click; deletes use the browser's confirm (high, S)

- **Refund Approve and Reject** post at once (`components/invoices/RefundActions.tsx:75-80`): the live run logged
  `POST /bff/refund-requests/<id>/reject` the moment Reject was pressed (aborted in the browser; nothing reached Dev).
  The optional note sits in an always-open field above both buttons
  (b4-payments-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-payments-1440-light.webp`)), so a rejection usually goes out without a
  reason. A refund of 540.00 USD has the same click weight as a filter tab.
- **Partner commission Approve / Cancel commission / Send back** post at once
  (`components/partners/PartnerCommissionsTable.tsx:71-88`); **Revoke** a partner link (`PartnersTable.tsx:290`) and
  **Deactivate** a partner (`PartnersTable.tsx:142-149`) too. **Delete partner** uses `window.confirm`
  (`PartnersTable.tsx:155`): a new node for README **M11** (which lists `TripPanel.tsx:301` and `TeamAdmin.tsx:125`).
- Principle: a destructive or money-moving step names what it does and can be cancelled
  ([NN/g: confirmation dialogs](https://www.nngroup.com/articles/confirmation-dialog/); WCAG 2.2 SC 3.3.4 Error
  Prevention (Legal, Financial, Data), [Understanding 3.3.4](https://www.w3.org/WAI/WCAG22/Understanding/error-prevention-legal-financial-data.html)).
- Do: the kit already has `ConfirmModal` with a `reason` field and a `destructive` tone (`app/_kit/core/Modal.tsx:252-277`).
  Reject refund, Cancel commission, Revoke link, Deactivate, Delete → `ConfirmModal` naming the amount and the trip
  ("Reject the 540.00 USD refund on INV-000015?"), reason required for Reject and Cancel (it becomes the decision note);
  Approve refund → `ConfirmModal` without reason. One lint rule (no `window.confirm`, M11) and one review rule
  ("every `bffSend` that changes money goes through a confirm") cover the rest. Not filed.

### X-2. One Money area, four page patterns (medium, M)

Six sibling pages, built at different times, each with its own answer for the same three parts:

| Part | Payments | Bookings | Bookings with AA | AA prices | Commissions | Partners |
|---|---|---|---|---|---|---|
| Status filter | kit tabs (`FilterTabs`) | plain links, no visible active mark (`bookings/page.tsx:76-85`) | none | none | kit tabs | kit tabs |
| Totals | none | `<dl>` in a Panel (`:36-68`) | `KpiTile` ×3 | text line | `KpiTile` ×3 | `KpiTile` ×3 |
| Section heading | Panel 11 px caps | Panel 11 px caps | Panel 11 px caps | kit `Section` | none | raw `h2` 17 px bold (`partners/page.tsx:56`) |
| Money format | `formatAmount` (`lib/proposals`) | `formatMoney` (`lib/ledger`) | `formatMoney` | `formatAmount` | `formatAmount` | `formatAmount` |

Evidence: b4-bookings-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-bookings-1440-light-top.webp`) (links filter, `dl`) vs
b4-commissions-all-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-commissions-all-1440-light.webp`) (tiles, tabs) vs
b4-partners-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-partners-1440-light.webp`) (17 px `h2`). 156 inline `style={{…}}` objects
across the 17 page and component files of the batch, with half-step sizes 11.5 / 12.5 / 13.5 **[AA-1201]**. The CRM
page title is its own `PageTitle` (`components/PageTitle.tsx:8-21`, Fahkwang 24 px) while the kit exports
`PageHeader` and `Money` (`app/_kit/core/primitives.tsx`, `app/_kit/core/Money.tsx:13`); `Money` is not used once in
the batch.

Do: one "money list" composition, built once (kit or `_kit/local` for the CRM): `PageHeader` (title, one-line
purpose, primary action) → a `KpiTile` strip whose tiles filter the list (needs `href` on `KpiTile`, README **M2**) →
`FilterTabs` with counts → `DataTable` → footnotes. All six pages adopt it; amounts through kit `Money`. Not filed.

### X-3. The USD-only rule is not enforced on Money inputs and shows legacy currencies as current (medium, S-M)

- Shown live: VND invoices on Payments ("1,650,000 VND", "1,152,720 VND",
  b4-payments-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-payments-1440-light.webp`)), VND AA quotes on Bookings with AA
  ("3,202,000 VND", b4-aa-bookings-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-bookings-1440-light-top.webp`)), EUR receipts on
  Commissions ("11.00 EUR … counts as 11.96 USD", b4-commissions-all-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-commissions-all-1440-light.webp`)).
  Rows made before the rule may keep their currency (hidden, not dropped), but nothing marks them as legacy.
- New entries can still pick any currency: free-text 3-letter inputs in "Record received"
  (`components/commissions/CommissionActions.tsx:131-132`) and in the partner form for a per-traveller amount
  (`components/partners/PartnerForm.tsx:118-119`). AA prices offers a currency `Select` with a single option, USD
  (`components/aaTariff/AaTariffView.tsx:67-74`; asking `?currency=EUR` shows "AA does not price in EUR today, so
  prices are shown in USD").
- Same class as Booking admin b3 P3 ([booking-admin--b3-b2b-and-operations.md](booking-admin--b3-b2b-and-operations.md)).
- Do: a kit `CurrencyField` that reads the platform's enabled currencies (the AA-1191 admin setting), renders nothing
  but the code when only one is enabled, and a select otherwise; legacy rows get a small "Legacy currency" note and
  their base-currency value. Not filed.

### X-4. Sections that fail disappear (medium, S)

- Payments hides the whole refund panel when `GET /refund-requests` fails (`app/(crm)/payments/page.tsx:45`,
  `{refunds.ok && <RefundsPanel …/>}`): an owner with three refunds waiting would see a clean page.
- Partners: when `GET /intake-forms` fails, the links modal offers an empty form select (`partners/page.tsx:41`).
- Good counter-examples in the same batch: Partners' commissions section shows `ErrorState` on its own
  (`partners/page.tsx:57-58`), AA prices keeps the prices when the terms read fails (`AaTermsPanel.tsx:275-278`).
- Same pattern as batch 1 X-1. Do: every section owns loading / data / inline error with Retry (kit `ErrorState`), and
  "nothing waiting" only after a successful read. Not filed.

### X-5. A busy edge answers a raw `{"error":"rate_limited"}` page (medium, S, infra)

- During the first agent run the portal answered 429 with the body `{"error":"rate_limited"}` to page navigations and
  to `/_next/static/*` chunks (b4-edge-429-raw-json-1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-edge-429-raw-json-1440.webp`)); the page
  is a bare JSON line, no wording, no "try again". Cause here: several S300 audit lanes behind one IP. The rule is the
  WAF `CloudFrontViewerRateLimit` (`infra/AA-CIS-Infra/accounts/aa365/crm_edge.tf:60-77`, 5,000 requests per 5 minutes
  per viewer IP; body `modules/waf/main.tf:193-194`), and the variable says pages, uncached static chunks, RSC
  navigations and BFF calls all count. An agency office of 10 staff behind one NAT could meet it on a busy morning.
- Do: (a) a short HTML custom response for document requests ("Too many requests from your network. Wait a minute and
  reload.", `Retry-After`), keeping the JSON body for `/bff/*`; (b) let CloudFront cache the immutable `/_next/static/*`
  chunks so they do not count. Infra change, not product copy. Not filed.

### X-6. Filter tabs are ARIA tabs that navigate (low, S, kit)

- `FilterTabs` renders the kit `Tabs` (`role="tablist"` / `role="tab"` with `aria-selected`,
  `app/_kit/core/primitives.tsx:629-662`) and moves to a new URL on change (`components/FilterTabs.tsx:32-39`,
  `router.push`). A screen reader announces "tab 2 of 4" and a keyboard user expects arrow keys to switch panels in
  place, then gets a page load. ARIA APG: tabs that load a page are navigation links with `aria-current="page"`
  ([APG tabs pattern](https://www.w3.org/WAI/ARIA/apg/patterns/tabs/), "Tabs vs. links" note).
- Do: a `variant="links"` on kit `Tabs` (same look, `<nav>` + `<a aria-current>`) used by `FilterTabs`; Bookings'
  hand links (`bookings/page.tsx:76-85`) move to it too. Not filed.

## Pages

Scores: 1 = poor … 5 = very good; n/a when the page has no such part (left out of the mean).

### 1. `/payments` — Receivables (owner, agent, assistant)

Evidence: b4-payments-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-payments-1440-light.webp`),
b4-payments-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-payments-390-light.webp`),
b4-payments-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-payments-1440-dark.webp`); agent empty state (`ra-payments` in the JSON).

| Hierarchy | Density | IA | Forms | Tables | States | A11y | Responsive | Copy | Kit | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 3 | 3 | 2 | 3 | 3 | 3 | 4 | 3 | 3 | **3.0** |

Top issues:
1. **One-click Approve / Reject on refunds, below the fold** (X-1). The refund queue is the only part of the page that
   needs a decision, yet it sits under the paged invoice list; on a phone it starts after four invoice cards
   (b4-payments-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-payments-390-light.webp`)).
2. **No totals on a receivables page.** Four overdue invoices and no "overdue: 1,080 USD + 2,802,720 VND" figure; the
   reader adds it up. Every sibling page has tiles (X-2).
3. **Cramped columns at 1440:** "INV-000002" breaks into two lines and the due date into three, while the status
   column holds a two-line sentence (b4-payments-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-payments-1440-light.webp`);
   `components/invoices/ReceivablesTable.tsx:51-54`, `:79-82`, no `nowrap` on number or date).
4. **Refund reason is server-made English with an ISO date and an internal label:** "Trip cancelled (client request).
   Booking terms e2e-mvws8bny accepted on 2026-11-01." (`api/app/cancellation.py:463`), next to "Oct 31, 2026" style
   dates elsewhere on the page; the Vietnamese UI shows the same English sentence.
5. Refund panel vanishes on a failed read (X-4); VND amounts shown without a legacy mark (X-3).

Redesign idea: **a receivables worklist.** `PageHeader` "Payments" + one line. A "Needs a decision" band on top when
refunds wait (count, oldest age; each row Approve / Reject through `ConfirmModal` with reason). Then three clickable
tiles: Overdue (USD total, count), Due in 7 days, Paid this month. Tabs become aging buckets: Overdue · Due soon ·
Later · Draft · Paid · Void, with counts. Table: Due (sorted, overdue badge) · Client and trip · Invoice no (one line) ·
Amount due (`Money`) · Status with its note in an `InfoTip`. Row action "Record payment" opens the trip's Invoices card
in a `Drawer` instead of leaving the page.

### 2. `/bookings` — Booking lines across trips (all roles; totals owner and agent)

Evidence: b4-bookings-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-bookings-1440-light-top.webp`),
b4-bookings-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-bookings-390-light-top.webp`); page height 7,596 px at 1440 and
**26,479 px at 390** (axe JSON `bookings@*`).

| Hierarchy | Density | IA | Forms | Tables | States | A11y | Responsive | Copy | Kit | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 2 | 2 | n/a | 2 | 3 | 3 | 2 | 3 | 2 | **2.3** |

Top issues:
1. **93 lines in one unpaged, unsearchable list** (`components/ledger/BookingLinesTable.tsx:237-239`,
   `searchable={false}`, `paginate={false}`), 57 trips repeated row by row; 43 of the 93 lines are cancelled and show in
   "All" by default. On a phone that is 91 cards of nine fields each (26,479 px).
2. **Columns that say nothing:** "FX (rate @ date)" is "—" for every USD line and its reading has no date
   (`lib/ledger.ts:177-181`); "Collect" is "By the agency" on all 93 lines (probe: one value); for the **assistant**
   "Sell" and "FX" are "—" on every row because the API withholds money (`b-bookings` in the JSON), yet the columns stay.
   The tariff table already drops columns no row fills (`AaTariffView.tsx:115`, `tariffOptionalColumns`).
3. **Filter = five plain underlined links with no visible active mark** (`bookings/page.tsx:76-85`; only "All" is a
   `<Link>`, the others are `<a>` with a full reload); the sibling pages use kit tabs (X-2, X-6).
4. **Totals as a `<dl>`** in the left 300 px of a 1,150 px panel, title "TOTALS IN YOUR BASE CURRENCY" in 11 px caps
   (`bookings/page.tsx:36-68`); the most useful figure (confirmed margin) has the same weight as the label next to it.
5. "Rates By Exchange Rate API" (`:92-94`) is a hard-coded English link at the very end of the list, 11.5 px.

Redesign idea: **a ledger grouped by trip.** Tiles on top (Confirmed sell, Confirmed margin, Pipeline, Cancellation
fees; clicking filters). A `FilterBar`: search (trip, supplier, confirmation no), status chips with counts (default:
Planning + Requested + Confirmed; Cancelled one click away), service-date range, supplier. Rows grouped under the trip
(trip title, dates, client, line count, trip sell) and collapsible; line columns: Day · Item · Supplier · Conf no ·
Status · Sell (`Money`). FX and Collect only when a row differs from the default, role-aware columns, 50 rows a page,
"Export CSV" as the page's secondary action. Rename to "Client bookings" (first pass F9).

### 3. `/aa-bookings` — Bookings with AA, AA invoices, billing status (owner, agent)

Evidence: b4-aa-bookings-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-bookings-1440-light-top.webp`),
b4-aa-bookings-390-light-overflow (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-bookings-390-light-overflow.webp`) (the shot is 539 px wide).

| Hierarchy | Density | IA | Forms | Tables | States | A11y | Responsive | Copy | Kit | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 3 | n/a | 2 | 3 | 3 | 1 | 3 | 2 | **2.4** |

Top issues:
1. **The page is 539 px wide on a 390 px phone.** The Item text ("Tropical Jewels: Bohol, Dumaguete and Siquijor —
   6 Days · Cancelled") is rendered as a number cell, `white-space: nowrap`, because the page does not pass
   `textColumns` to `ReportTable` (`app/(crm)/aa-bookings/page.tsx:102-118`; `components/reports/ReportTable.tsx:38-45`).
   Measured: with mobile emulation `window.innerWidth` = 539, so the browser shrinks the whole page to 72 %; in desktop
   mode at 390 px, 49 nowrap cells push `scrollWidth` to 539. At 1440 the same cells sit right-aligned next to a
   left-aligned trip column (b4-aa-bookings-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-bookings-1440-light-top.webp`)).
2. **39 of 49 rows are cancelled and each says "Not invoiced yet"**; no filter, no status badge (status is text glued
   to the item, `:110`). The answer to "what do I owe AA and what is still live" is buried.
3. **Opaque references:** "AA booking" is the first 8 hex characters of an id (`:112`, "6ea4f8f8"); the invoice card
   prints the full `booking_id` (`:144`). Neither is a number AA staff or the agency would quote.
4. **Hand-built parts where the kit has them:** the billing banner (`:55-70`, `role="alert"` on a server-rendered
   page, so it is announced on every load) and the invoice cards (`:126-153`) instead of a `DataTable` with `Money`.
5. Three tiles take a full row for "48 / 0 / 0" (b4-aa-bookings-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-bookings-1440-light-top.webp`));
   on a phone they stack into 230 px of single numbers.

Redesign idea: **"My account with AA".** Header strip: billing status (Good / Warning / Past due as a `StatusBadge`),
paid through, open balance (`Money`), with the banner text only when not Good (kit callout, `role="status"`). Two
tabs: **Bookings** (default filter Active = planning + confirmed; Cancelled tab) with columns Trip · AA tour
(wrapping text) · Status badge · AA ref (AA's booking number, copy button) · Quoted · Invoiced · Check (badge only when
it differs); and **Invoices** as a `DataTable` (number, kind, issued, due, total, balance, status, PDF link). Rename to
"AA bookings" (first pass F9).

### 4. `/aa-tariff` — AA prices (owner, agent)

Evidence: b4-aa-tariff-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-tariff-1440-light-top.webp`),
b4-aa-tariff-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-tariff-390-light.webp`).

| Hierarchy | Density | IA | Forms | Tables | States | A11y | Responsive | Copy | Kit | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 3 | 3 | 3 | 4 | 3 | 3 | 3 | 4 | **3.1** |

Top issues:
1. **One row per group-size band repeats the tour:** "Tropical Jewels … 6 Days / Philippines · 6 days" seven times in a
   row, only the band and price changing (b4-aa-tariff-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-aa-tariff-1440-light-top.webp`)).
   On a phone each band is a ten-field card (6,282 px for three tours). A rate sheet is read as a matrix.
2. **"Priced tours: 3 of 844"** (`lib/aaTariff.ts:76`, `lib/i18n.ts:1568`) reads as "AA has no price for 841 tours":
   true for Dev, but the agency cannot act on it and the page does not say what to do (ask AA for a quote).
3. **Single-option currency select** (X-3) and "Infant 0.00 USD" on every row where "Free" or "—" is meant
   (`AaTariffView.tsx:204-212`).
4. The indicative note is a bold line of its own above the toolbar (`aa-tariff/page.tsx:93-95`) and the meta line
   (date, tier, coverage) is 12.5 px under it: three separate one-liners before the table.
5. Good: section-level errors and fallbacks already exist (currency fallback notice, terms error line,
   `tariff-truncated`), and the CSV and Print paths are clear. Keep them in the redesign.

Redesign idea: **a price matrix with filters.** Toolbar: search, country and duration filters, "Download CSV",
"Print"; currency shown as a fixed "USD" label unless more are enabled. One row per tour and season: tour (title,
country, days) · dates · then one column per group-size band (1, 2, 3, 4, 5-7, 8-10, 11+) with the per-person B2B
price, "On request" bands as a badge with the guide price in a tooltip; single supplement, child, infant and RRP in an
expandable row detail (or a "Show supplements" toggle). The indicative note becomes the header's `InfoTip`; coverage
reads "AA prices are ready for 3 tours. Ask AA for a quote on any other tour" with the link. Booking conditions move to
a tab or a right-hand panel.

### 5. `/commissions` — Supplier commissions (owner, agent)

Evidence: b4-commissions-all-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-commissions-all-1440-light.webp`),
b4-commissions-receive-form-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-commissions-receive-form-1440-light.webp`),
b4-commissions-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-commissions-390-light.webp`).

| Hierarchy | Density | IA | Forms | Tables | States | A11y | Responsive | Copy | Kit | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 3 | 4 | 2 | 3 | 3 | 3 | 4 | 4 | 3 | **3.3** |

The strongest page of the batch: tiles, tabs, clear status cells, a careful received cell (rate as a pair, bank
reference, short amount), phone cards that keep the follow-up in view.

Top issues:
1. **Forms open inside the table row.** "Record received" grows the first row to about 330 px and pushes the other rows
   down; the date field reads "MM/DD/YYYY" and the currency is a free-text box (X-3)
   (b4-commissions-receive-form-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-commissions-receive-form-1440-light.webp`);
   `components/commissions/CommissionActions.tsx:126-137`).
2. **Four equal buttons per open row** (Mark claimed, Record received, Change due date, Write off,
   `CommissionActions.tsx:55-79`); only "Record received" is filled. Write off, a loss, sits at the same level.
3. **The status badge turns red when overdue** (`components/commissions/CommissionsTable.tsx:58`): "EXPECTED" in red,
   then "Due Oct 20, 2026 · 42 days overdue" under it, so the badge carries two meanings.
4. **Empty state under full chrome** (agent): three "0.00 USD" tiles, six tabs, then one muted line (`ra-commissions`).
5. Tabs have no counts; the tiles do not filter.

Redesign idea: **keep the layout, move the work into a drawer.** Tiles become filters (To collect · Overdue ·
Received this month). Each row: one primary action by state (Expected → "Record received"; Claimed → "Record
received"; Overdue → "Chase" opening the supplier's contact), the rest in a kit `RowMenu` (Mark claimed, Change due
date, Write off with `ConfirmModal` and reason). Forms open in a kit `Drawer` with the commission summary on top,
`DateField`, and the currency from the enabled list. Status badge = status; overdue = its own danger badge. With no
commissions, one `EmptyState` explaining where commissions come from replaces tiles and tabs.

### 6. `/partners` — Sales partners and partner commissions (names all; terms owner and agent; manage owner)

Evidence: b4-partners-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-partners-1440-light.webp`),
b4-partners-links-modal-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-partners-links-modal-1440-light.webp`),
b4-partners-add-modal-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-partners-add-modal-1440-light.webp`),
b4-partners-agent-empty-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-partners-agent-empty-1440-light.webp`),
b4-partners-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-partners-390-light.webp`).

| Hierarchy | Density | IA | Forms | Tables | States | A11y | Responsive | Copy | Kit | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 3 | 3 | 2 | 3 | 2 | 3 | 3 | 3 | 2 | **2.7** |

Top issues:
1. **Unconfirmed money and link actions, one native confirm** (X-1): Approve / Cancel commission, Revoke link,
   Deactivate post at once; Delete uses `window.confirm` (`components/partners/PartnersTable.tsx:155`).
2. **The commission list shows a trip code, not the trip:** "T-9F0976DC" (`PartnerCommissionsTable.tsx:124`,
   `trip_ref`), while every other Money table names the trip title.
3. **The agent's empty state tells them to do what they cannot:** "No partner yet. Add the people and agencies who
   send you clients…" (`lib/i18nPartners.ts:11`) shown to an agent with no Add button
   (b4-partners-agent-empty-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b4-partners-agent-empty-1440-light.webp`)), followed by three
   "0.00 USD" tiles and six tabs.
4. **Hard-coded policy defaults and a free-text currency** in the partner form: rate "10" and "Pay after the trip
   (days)" 30 (`components/partners/PartnerForm.tsx:33`, `:36`), currency box (`:118-119`). Standing rule: policy values
   are editable in settings, not in code. "SAVE" next to "Cancel" **[AA-1199 Q11]**.
5. **Chrome heavier than content:** for one partner, an uppercase "ADD PARTNER" outline button, a search box and
   "Columns" (kit `DataTable` defaults, `PartnersTable.tsx:192`) **[README Q13]**; four buttons per row; a 17 px
   `h2` that matches no other section heading (X-2).

Redesign idea: **two tabs under one header.** `PageHeader` "Partners" with "Add partner" (owner only) as the primary
action. Tab **Partners**: Name and kind · Terms · Open to pay (`Money`) · Trips · `RowMenu` (Edit, Links, Statement CSV,
Deactivate, Delete through `ConfirmModal`). Tab **Commissions to pay** (owner, agent): tiles that filter (To approve,
Approved to pay, Paid this month), list by trip title and partner with one primary action per state (Approve → Mark
paid) and Cancel in the row menu with a reason. Role-aware empty states ("Your owner adds partners" for agent and
assistant). Default rate and payout days come from an agency setting the owner edits.

## Coverage of standing rules in this batch

| Rule | Status | Where |
|---|---|---|
| Product UI opens in English | met (cookie `aa_crm_locale` forced `en-US` for the run; product copy in English); server-built refund reason stays English in every language | `api/app/cancellation.py:463` |
| No issue IDs in UI | met: none on any capture (axe JSON field `issueIds` empty) | — |
| Cross-cutting features once in the kit | **partial**: four page patterns (X-2), hand banner and invoice cards, `window.confirm`, no `Money` | X-1, X-2 |
| Every threshold editable in admin | **partial**: refund approval limit is an owner setting (`RefundActions.tsx:46-53`); partner default rate and payout days hard-coded | page 6 issue 4 |
| Tenants see content only (no internal scores) | not applicable to Money pages; no internal score shown | — |
| USD only | **not met** for inputs (free-text currency) and legacy rows unmarked | X-3 |

## Suggested order

1. S, now: X-1 (confirm on refund / commission / link actions; it is one kit component already shipped) and the
   Bookings with AA phone overflow (pass `textColumns={[1, 5]}` or make `ReportTable` treat non-numeric strings as text).
2. S: X-4 section errors on Payments; partner commission trip title; role-aware empty copy on Partners.
3. M: the shared money-list composition (X-2) with `KpiTile` `href` (README M2), then the page redesigns in the order
   Bookings → Bookings with AA → Payments → AA prices → Partners → Commissions.
4. Kit / infra: `CurrencyField` (X-3), `Tabs` link variant (X-6), HTML 429 page and static-chunk caching (X-5).
