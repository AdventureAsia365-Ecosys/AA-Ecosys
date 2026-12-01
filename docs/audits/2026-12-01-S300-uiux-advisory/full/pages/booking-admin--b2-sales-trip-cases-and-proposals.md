---
id: OPS-08-s300-uiux-full-booking-admin-b2
title: "S300 full UI/UX audit: AA-Booking staff admin, batch B2 (trip cases and proposals)"
description: "Page-by-page live audit of the AA-Booking trip case list, case workspace (5 tabs), proposal builder, proposal preview, cross-case proposals list and pricing calculator: scores, axe-core results, top issues and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-booking-admin, OPS-08-s300-uiux-full-inventory-booking-admin]
---

# AA-Booking staff admin, batch B2: Sales, trip cases and proposals

Agent: Claude Code, read-only advisory lane. Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live Dev, signed in** on <https://booking.lumiguides.it.com> (01/12/2026, 09:10-09:40 +07) as the read-only E2E
  Booking staff `e2e-booking@…` (role admin, 60 capabilities; the API refuses every write with 403). The lane used its
  own sign-in (same flow as `tools/uat/lib/signin.cjs` `staffLogin`, code read from the `inbound/` mailbox with the MFA
  admin profile, never printed) and a lane-private state file, because the shared
  `tools/uat/work/dryrun/.state-booking.json` was rotated by a parallel lane halfway through the first run (all later
  pages fell back to `/login`; that run was discarded).
- **Records:** `TC-000040` (B2B, Supplier confirming, V1 approved, 10 supplier bookings), `TC-000001` (B2C history,
  read-only), `TC-000007` V1 (the only kind of draft that exists on Dev: B2C, frozen), `TC-999999` (not found),
  `/cases?q=ZZZZ-NO-MATCH` (empty state).
- **Captures:** 1440 x 900 light for every page and tab, 390 x 844 light for the 6 main pages, 1440 dark for the case
  workspace. The shell scrolls inside its own container, so each capture grows the viewport to the content height
  (capped 3,200-4,000 px desktop, 2,600 px phone). Key shots, WebP: `../shots/booking-admin/b2-*.webp`.
- **axe-core 4.13.0** injected from `apps/AA-Booking/frontend/node_modules/axe-core` (tags wcag2a/aa, wcag21a/aa,
  wcag22aa, best-practice) on every capture; raw results, console errors, failed requests, heading outline, content
  height and font-size counts: `../shots/booking-admin/b2-axe-and-metrics.json`.
- **Code:** AA-Booking `origin/main` `5d995453`, exported with `git archive` into the scratchpad (local checkout
  `a6c0a6b4` untouched). Paths below are under `apps/AA-Booking/frontend/`. Whether Dev runs exactly `5d995453` was
  not checked; every live claim below was seen live, every code claim is cited at `5d995453`.
- **Not exercised (writes):** Assign, Edit details, Confirmation / Vouchers download, Add check, Generate / Add
  booking, Enter bill, Fewer travellers, Cancel for the agency, New proposal picker, New version, Delete draft, Apply
  price. The quote result of the calculator and the builder could not be seen: the E2E session is refused on
  `POST /booking/pricing/quote-preview` (403, `calculator-entered` capture), and the page says so (see P6).
  Builder drag handles and keyboard use could not be tried: no editable draft exists on Dev (all B2B versions arrive
  approved from the partner API; the only drafts are frozen B2C history), see P3-1.

Role reach (computed in the inventory): every page of this batch opens for A, S, C, F and X; content_creator (CC)
cannot open any of them. Write controls hide by capability (`useCan("trip_case.write" | "trip_case.assign" |
"version.write" | "pricing.write")`).

Labels used below: **new** = not in the first pass; **extends Fx** = new evidence on a first-pass finding
(`../../audit/booking-admin.md`); **AA-1199 / AA-1200 / AA-1201** = already covered by that Linear issue (first-pass
quick wins Q3-Q8, Q11, Q14, Q15 / Q9, Q10 + planner search / type tokens, lint, axe and Web Vitals in CI).

## Shell findings seen on every page of the batch (not repeated per page)

| # | Finding | Evidence | Status |
|---|---|---|---|
| S1 | 7 serious `color-contrast` nodes = the 7 sidebar group headers (`#6E7681` on `#1F2933`, 3.21:1, 9.5 px) and 1 serious `target-size` (group toggle 220 x 22.3 px) on **every** 1440 capture | `b2-axe-and-metrics.json` (`button[aria-controls] > span`, `data-testid="nav-group-sales-toggle"`) | AA-1199 (Q4) |
| S2 | Phone bottom nav: active label "Cases" `#DB9628` on white, 2.49:1 (serious) | `cases__390__light` in the JSON | AA-1199 (Q3) |
| S3 | One console error per page: the Google Fonts stylesheet is refused by the CSP | every entry's `consoleErrors` in the JSON | AA-1199 (Q15) |
| S4 | Browser tab title is "Booking · Adventure Asia" on all 21 captures: the page name is never in the title (client pages set no metadata) | `title` per entry in the JSON | AA-1199 (Q6), new evidence for Booking (Q6 assumed Booking's title template already works) |
| S5 | Uppercase tracked buttons beside sentence-case ones ("PREVIEW", "OPEN BUILDER", "NEW PROPOSAL", "ADD CHECK", "GENERATE FROM APPROVED VERSION" vs "Reset", "Assign") | `b2-builder-approved-1440-light.webp`, `b2-preview-1440-light.webp`, `b2-proposals-1440-light.webp`, `b2-case-tab-checks-1440-light.webp` | AA-1199 (Q11) |
| S6 | Breadcrumb / phone topbar never goes below the list: builder and preview still read "Booking / Trip Cases" (phone "Trip C…"), and use Title Case while the page h1 says "Trip cases" | `b2-builder-approved-1440-light.webp`, `b2-builder-approved-390-light.webp` | new (extends F2 casing, F9 phone title) |
| S7 | Live type sizes on these pages: 11, 11.5, 12, 12.5, 13, 13.5, 14, 15, 17 px (e.g. `/cases`: 13 px x126, 12 px x114, 11.5 px x50, 12.5 px x25); B2 files hold 135 arbitrary `-[Npx]` utilities, 109 of them `text-[Npx]` | `fontSizes` in the JSON; code scan table at the end | AA-1201 |

Dark theme: the case workspace in dark (`b2-case-1440-dark.webp`) has no contrast failure beyond S1, no white flash,
pills and the stepper re-tone correctly. No horizontal page overflow at 390 on any page.

## Scores (1-5, live)

"–" = not applicable on that page. Average over the scored columns.

| Page | Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit | **Avg** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P1 `/cases` | 3 | 2 | 3 | 4 | 3 | 4 | 3 | 2 | 3 | 4 | **3.1** |
| P2 `/cases/[code]` (5 tabs) | 2 | 3 | 3 | 4 | 3 | 4 | 3 | 3 | 2 | 3 | **3.0** |
| P3 `/cases/[code]/proposals/[n]` | 3 | 2 | 3 | 2 | – | 3 | 3 | 3 | 2 | 3 | **2.7** |
| P4 `…/proposals/[n]/preview` | 3 | 2 | 3 | – | – | 4 | 3 | 4 | 3 | 3 | **3.1** |
| P5 `/proposals` | 3 | 2 | 2 | 3 | 3 | 4 | 3 | 2 | 2 | 3 | **2.7** |
| P6 `/pricing/calculator` | 4 | 4 | 3 | 3 | – | 4 | 4 | 4 | 3 | 4 | **3.7** |

The thread through the batch: **the sales area is still shaped like the retired B2C funnel** (inquiry → proposal →
send → invoice → payment), while every live case is a B2B booking that arrives confirmed with an approved V1 from the
partner API. The stepper, the builder, the proposals list, the "New proposal" action and the calculator defaults all
describe work that no longer happens; the work that does happen (supplier confirmations, agency changes, checks before
departure) sits in tabs.

---

## P1. `/cases`: trip case list

File: `app/(staff)/cases/page.tsx`. Shots: `b2-cases-1440-light.webp`, `b2-cases-390-light.webp`,
`b2-cases-empty-1440-light.webp`. axe (1440): S1 + `empty-table-header` (minor, the unlabeled arrow column `th:nth-child(7)`).
Settles in about 4 s; 41 cases, 25 per page, content 2,671 px at 1440 and **8,167 px at 390**.

Top issues

1. **"B2B" said three times per row, while every listed case is B2B** — new. Each "For" cell shows the agency name,
   a `B2B` pill and the sub-line "B2B agency b…" (`b2-cases-1440-light.webp`; `cases/page.tsx:217` pill,
   `casePartySub`). With B2C retired (AA-1046, page comment `:145`) the channel carries no information on new cases; it
   pushes the agency name into truncation ("Lữ hành Sen …", "E2E Pilot Reh…"). Only the 11 B2C history cases need a marker.
2. **Rows are 88 px tall for one line of meaning** — new (extends F8). Each row stacks name / pill / sub-line and
   status / "Updated …"; 25 rows take 2,600 px and the Sales column says "Unassigned" on all 25 rows
   (`b2-cases-1440-light.webp`). The table cannot be scanned for "what needs me": there is no supplier progress, no
   next date, no agency filter.
3. **Search finds only a case code** — new. Placeholder "Search case code" (`cases/page.tsx:107`), while the sibling
   `/proposals` searches "case code, customer or version title" (`proposals/page.tsx:145`) and the topbar palette
   promises "trip cases, customers". An agent asked about a booking by an agency name cannot find it here.
4. **Tab counts are partial**: "Mine" and "Unassigned" have no count (`tabCount`, `cases/page.tsx:67-75`), and "All 41"
   still reads 41 while a search shows 0 rows (`b2-cases-empty-1440-light.webp`) — new.
5. **Reset filters is drawn in the danger red** when a filter is active (`b2-cases-empty-1440-light.webp`): a
   non-destructive action in the destructive colour — new (kit `FilterBar`).
6. Truncated trip titles and the duplicate arrow column: first-pass F8 (Q13, not in a Linear issue yet). Phone card
   mode 8,167 px: F9.

Redesign idea: make `/cases` a **work queue for B2B bookings**. Default tab "Needs action" (supplier bookings still to
request or confirm, checks due within 14 days, agency changes not yet answered) with counts on every tab; one dense
row per case: `TC-000040 · E2E Pilot Rehearsal Travel` (agency in full) / trip title / travel dates + pax /
status pill / **Suppliers 3/10** progress / owner avatar (empty = "Assign" link in the row). Search across code,
agency and trip title. B2C history becomes a "History (B2C)" tab, the only place that shows a channel marker.

## P2. `/cases/[code]`: case workspace (Overview, Proposals, Suppliers, Checks, Activity)

Files: `app/(staff)/cases/[code]/page.tsx` and the tab files beside it; stepper `ui/booking/Stepper.tsx`. Shots:
`b2-case-1440-light.webp`, `b2-case-1440-dark.webp`, `b2-case-390-light.webp`, `b2-case-tab-proposals-1440-light.webp`,
`b2-case-tab-suppliers-1440-light.webp`, `b2-case-tab-checks-1440-light.webp`, `b2-case-tab-activity-1440-light.webp`,
`b2-case-b2c-history-1440-light.webp`. axe: S1 only on Overview, Proposals, Checks, Activity; Suppliers adds
`empty-table-header` (minor, the row-menu column).

Top issues

1. **The stepper shows a false history for B2B cases** — new (F12 covered its height only). `stepState` marks every
   status before the current one as done (`ui/booking/Stepper.tsx` `stepState`, phases at the top of the file), so
   `TC-000040` shows New inquiry, Discovery, Building and Proposal sent ticked although its Activity says
   "opened -> confirmed: B2B confirm … of hold …" (`b2-case-1440-light.webp` vs `b2-case-tab-activity-1440-light.webp`).
   It also shows Invoice sent / Payment pending / Paid ahead, which a B2B case never reaches: the Checks tab itself
   says "A B2B trip has no customer invoice: the agency settles outside Booking" (`b2-case-tab-checks-1440-light.webp`),
   and live B2B cases move from Supplier confirming to Pre-departure (`b2-cases-1440-light.webp`).
2. **Activity shows raw status keys and internal IDs** — new. "confirmed -> supplier_confirming: Auto: …" and
   "opened -> confirmed: B2B confirm by cog:49d9493e-b081-… of hold 4fb056ec-c7dd-…" (`b2-case-tab-activity-1440-light.webp`).
   The UI prints `a.summary ?? a.action` (`cases/[code]/page.tsx:572`); the strings come from the API
   (`GET /booking/trip-cases/TC-000040/activity`, `summary` field, read live). A Cognito subject and a hold UUID mean
   nothing to staff.
3. **No primary next action; four equal ghost buttons** — extends F12. Header: Assign, Edit details, Confirmation,
   Vouchers, all ghost (`cases/[code]/page.tsx:158-172`); the real next step for a Supplier-confirming case (7 bookings
   "To request") is two clicks away in the Suppliers tab, where "Generate from approved version" is a **disabled primary
   button with no reason** (`SuppliersTab.tsx:303`, `disabled={… || bookable.length === 0}`; `b2-case-tab-suppliers-1440-light.webp`).
4. **The same facts three times, empty facts kept** — new. Status is the header pill, the stepper and the first fact
   in Trip details (`page.tsx:124`, `:174`, `:455`); "Agent: Unassigned" in the header vs "Assigned sales" in People
   (`page.tsx:145`, `:402`) name one thing two ways; Countries "—", Trip style "—" and Currency "USD" (USD is the only
   currency, rule S295) fill a B2B card (`page.tsx:462-464`); the empty "Trip legs" strip carries a "From CIS" tag
   though nothing comes from CIS (`page.tsx:370-377`).
5. **Suppliers tab lists every booking twice** — new. "Supplier bookings" (10 rows) and "Cost vs billed" (the same 10
   rows) are two DataTables with their own Columns button and pager on one tab; the page is 2,834 px
   (`b2-case-tab-suppliers-1440-light.webp`). Supplier names are accent-coloured links, which reads as a second
   status colour (`SuppliersTab.tsx:199`).
6. **Phone:** the tab strip overflows (scrollWidth 410 > 334 px, "Checks" cut, "Activity" hidden, no fade or arrow;
   measured with `[role=tablist]`), and the 4-phase stepper collapses to "Supplier co…" (`b2-case-390-light.webp`) —
   new.
7. **Copy defect in the catalog alert** — new. `TourAlerts` renders `{reason}{tr("since")}<DateText/>` with no spaces
   (`page.tsx:276-283`; message `"since": "since"`, `page.messages.ts:31`), so a retired tour reads
   "…Retired from catalogsince12 Nov 2026; used by …". Code-read only (no live case has a tour alert).
8. B2C history case: trip legs show the CIS tour UUID in mono on every leg and "Days 1–1"
   (`b2-case-b2c-history-1440-light.webp`; `page.tsx:363`); avatar "T(" is F11 / AA-1200 (Q10).

Redesign idea: a **B2B booking workspace**. Header: title, agency, dates, pax, one status pill, and **one primary
button for the next step** chosen from state (e.g. "Request 7 supplier bookings", "Answer agency change", "Close
check: Insurance"), the rest in a "More" menu. Replace the 13-status stepper with a channel-aware 4-step progress line
for B2B (Confirmed → Suppliers confirmed → Ready to travel → Completed) whose steps are earned from data, not from the
status order. Overview becomes a "What is left" checklist (supplier progress, open checks, agency changes) beside a
compact facts card (agency, dates, pax, approved total) and notes. Activity renders labelled events ("Status:
Confirmed → Supplier confirming, automatic, after SB-000021 was requested") with people's names; IDs only behind a
"details" disclosure. Suppliers tab: one table with an expandable cost row (expected / billed / variance) instead of
two.

## P3. `/cases/[code]/proposals/[n]`: proposal builder

Files: `app/(staff)/cases/[code]/proposals/[n]/page.tsx` (+ `DetailsDrawer`, `ItemDrawer`, `SupplyPicker`),
`ui/booking/PricePanel.tsx`. Shots: `b2-builder-approved-1440-light.webp`, `b2-builder-approved-390-light.webp`,
`b2-builder-readonly-draft-1440-light.webp`. axe: S1 only.

Top issues

1. **The editor has nothing to edit in the B2B model, and is open where it should be closed** — new. Every B2B
   version on Dev is approved (read live from `GET /booking/versions`: the 4 unapproved versions are B2C), so the
   builder is a read-only document for every current case. On the read-only B2C draft (`TC-000007` V1, banner "Read-only:
   … can no longer be changed") the **Channel and Selling currency selects, Peak checkbox, Override total, every cost
   amount / currency / note input, "Remove cost line" and "Add net cost" are enabled** (16 enabled form controls besides navigation, listed from
   the DOM; `b2-builder-readonly-draft-1440-light.webp`) and the page fires a quote preview. Cause: the price panel
   disables on `locked` (sent/approved) instead of `!editable` (`proposals/[n]/page.tsx:542` `disabled={locked}`,
   `:556` `CostGroup disabled={locked}`; `editable = canWrite && !locked && !closed` at `:139`). Edits are dropped
   silently (no Save button) and then trip the leave guard (`window.confirm`, `:175`, already F7). The same applies to
   any user without `version.write` on an open draft.
2. **Retired actions still named** — new. "Saved version total … (this is what Send locks)" (`page.tsx:601`, Send was
   retired with B2C, file header `:10`); the approve dialog says "The customer approved V{n}" (`page.tsx:680`).
3. **Internal values printed as content** — new. The approved V1 cost note reads "B2B quote 4c94dd24-d554-4a89-84b9-…"
   and the Version card shows "Agency proposal SYNTHETIC-S290-1149-A v1" (`b2-builder-approved-1440-light.webp`): a
   quote UUID and a partner reference string, shown in input fields that look editable (disabled inputs at
   1440 look the same as live ones).
4. **Low information density** — new. A 5-day single-tour trip renders 5 day cards, 4 of them only "Continues: Chiang
   Mai to Chiang Rai Mountain Cycling — 5 Days (day 2 of 5)" each with its own collapse button
   (`page.tsx:480`); the "Version" card repeats Sent / Valid until / Approved from the Price card and truncates the
   title ("Chiang Mai to Chiang R…"). "1 net cost line(s)", "1 line(s)" (`page.messages.ts:109`, `:117`).
5. "PREVIEW" is an outlined accent button and the only header action, while "Open case TC-000040" sits as a bare link
   under the right column at the very bottom (`b2-builder-approved-1440-light.webp`) — new.

Redesign idea: split the page by state. **Approved / locked version = a read view** (the preview layout from P4 with
a price breakdown panel: net per item, margin, FX, total, valid until), actions "New version" and "Open case" in the
header. **Editable draft = the editor**, entered only when `editable`: one row per item spanning its days (a multi-day
tour is one bar across days 1-5, not five cards), drag handle + keyboard reorder on the item rows, the cost lines
inline under each item, a sticky price summary with one "Apply price" primary. Never render enabled inputs on a
read-only version; the kit could own this as a `ReadOnlyBoundary` that disables every control inside it.

## P4. `/cases/[code]/proposals/[n]/preview`: customer-style preview

File: `app/(staff)/cases/[code]/proposals/[n]/preview/page.tsx`. Shots: `b2-preview-1440-light.webp`,
`b2-preview-390-light.webp`. axe: S1 only; 7 `color-contrast` "incomplete" (text over tinted panels, axe could not
decide).

Top issues

1. **The tour title three times per day, the day twice, the date twice** — new. Each day card: kicker "DAY 1", h2 =
   tour title, date top-right, big "1 / DAY", "Saturday, 23 Jan 2027", then the item again with the same title
   (`b2-preview-1440-light.webp`). The outline has 5 identical h2s ("Chiang Mai to Chiang Rai Mountain Cycling — 5 Days";
   `headings` in the JSON), so a screen-reader user cannot jump between days.
2. **Internal facts in a "customer-style" view** — new. The Overview panel shows Status "Supplier confirming" and
   "Sales: Unassigned", items carry "From CIS" tags and the agency is shown as "For" (`preview/page.tsx:305-318`, `:241`).
   Either it is what the agency sees (then these are staff internals, rule: tenants see content only) or it is a staff
   view (then it duplicates the builder).
3. **Builder and preview disagree** — new: "Approved: this version is locked." vs "Approved by the agency: this
   version is locked." on the same version; preview "Dates: 23 Jan 2027" vs builder/case "23 Jan 2027 – 27 Jan 2027";
   "Open builder" uses the Eye icon that means "Preview" everywhere else (`preview/page.tsx:161`; proposals row action
   `proposals/page.tsx:241`).
4. "Destinations: —" for a Thailand cycling tour (country comes from legs, which B2B cases do not have) — new.

Redesign idea: make the preview **exactly the itinerary document the agency receives** (same component as the CRM
proposal / confirmation file), behind a slim staff bar ("Staff preview · V1 approved · Open in builder · Open case").
Day blocks: "Day 1 · Sat 23 Jan" as the h2, the item title once, its description and inclusions; a multi-day tour shown
once with its day range. Price as the agency sees it (total, validity, deposit per payment terms). No status, sales
owner or CIS tags in the document area.

## P5. `/proposals`: all proposal versions

File: `app/(staff)/proposals/page.tsx`. Shots: `b2-proposals-1440-light.webp`, `b2-proposals-390-light.webp`. axe:
S1 only at 1440; none at 390 beyond S2. 33 versions, 25 per page, 108 visible buttons, content 2,005 px at 1440 and
**7,122 px at 390**.

Top issues

1. **Non-USD totals displayed** — new. Six rows show VND ("3,964,000 VND", "4,221,000 VND", "3,202,000 VND";
   `b2-proposals-1440-light.webp`; `Money … currency={row.original.currency}`, `proposals/page.tsx:460`). The standing
   rule is one currency, USD, everywhere (S295); history in other currencies needs a USD figure (with the locked FX)
   or a clear "historical, VND" marker, decided once in the kit `Money`.
2. **"Trip: Custom" on every B2B row** — new. The column prints `legs[0] ?? "Custom"` (`proposals/page.tsx:446`);
   B2B cases have no legs, so a version titled "Chiang Mai to Chiang Rai Mountain Cycling" is labelled a custom trip.
3. **Four icon actions on every row, one of them misleading** — new. Pencil "Open builder", Eye "Preview", CopyPlus
   "New version", Trash "Delete" (`proposals/page.tsx:237-256`): Delete is disabled on every row of page 1 (only an unfrozen
   draft can be deleted, and none exists), Copy is enabled on some approved B2B rows (a new version of an agency-confirmed booking,
   not tried), and the pencil promises editing on locked versions (P3-1).
4. **A list without segmentation**: every row is "Approved", no status tabs or counts; the status filter is a native
   single select while `/cases` uses a multi-select; "Sales: Anyone" here vs "Sales rep: All reps" there — new.
5. "+ NEW PROPOSAL" is the page's primary action although cases now come only from the partner API (cases page
   `:145`) — new; the picker creates V1 on a case (write, not tried).
6. Phone: generic label/value cards with an "ACTIONS" row of four icons per card (F9).

Redesign idea: fold this page into the case workspace for B2B and keep a slim **"Proposal versions" report** for
oversight: tabs Draft / Approved / Superseded with counts, columns case · agency · trip (from the version title) ·
total in USD · approved on · valid until, the row opens the read view (P3); one overflow menu per row for "New version"
(only where allowed) and "Delete draft" (only on drafts). Remove the header "New proposal" while the B2B channel is
the only one.

## P6. `/pricing/calculator`: stand-alone quote preview

File: `app/(staff)/pricing/calculator/page.tsx`, `ui/booking/PricePanel.tsx`. Shots: `b2-calculator-1440-light.webp`,
`b2-calculator-entered-1440-light.webp`, `b2-calculator-390-light.webp`. axe: S1 only at 1440, none at 390 beyond S2.

Top issues

1. **Defaults to the retired channel** — new. `DEFAULT_SETTINGS = { channel: "b2c_tailor_made", … }`
   (`calculator/page.tsx:16`); the Channel select lists "B2C tailor-made", "Fixed departure", "B2B" in that order
   (`lib/api/channels.ts:4-8`; options read live). A sales user pricing an agency quote gets B2C rules unless they
   change it.
2. **Selling currency offers EUR, GBP, AUD, SGD** — new (rule USD only, S295: other currencies hidden by an admin
   setting). Live options: "USD", "EUR", "GBP (no FX rate today)", "AUD (no FX rate today)", "SGD (no FX rate
   today)"; the list is a hard-coded constant (`lib/api/proposals.ts:49` `SELLING_CURRENCIES`), not an admin setting.
   The cost-currency field is a free 3-letter text input with a datalist (`PricePanel.tsx:97-104`), so "VDN" is only
   caught after typing.
3. **Good state handling, keep it**: the read-only E2E session gets a clear panel "Live quote not available in this
   session … Admin, sales and contracting users see the live quote here" instead of a raw 403
   (`b2-calculator-entered-1440-light.webp`). The live result layout (rule, FX, rounding, margin, floor) could not be
   seen with this identity.
4. "Reset" is a small ghost button in the header (`calculator/page.tsx:39-48`, `size="sm"`), first-pass F6 / AA-1199
   (Q11). Placement in the nav (under Sales, far from Pricing) is F2.

Redesign idea: a **two-column quick quote**: left, "Agency tier" (from `/pricing/agency-tiers`, default the standard
B2B tier) + travel dates (peak derived from the season calendar instead of a checkbox) + cost lines with a currency
select limited to the currencies that have an FX rate in force; right, a sticky result card with the total in USD
first, then the breakdown. Channel select hidden while B2B is the only open channel (an admin setting, like the
currency list).

---

## Code-pattern scan of the batch (origin/main 5d995453)

| File | `-[Npx]` | `text-[Npx]` | `style={{…}}` | raw hex |
|---|---|---|---|---|
| `cases/page.tsx` | 13 | 5 | 0 | 0 |
| `cases/[code]/page.tsx` | 25 | 21 | 0 | 0 |
| `cases/[code]/SuppliersTab.tsx` | 13 | 9 | 1 | 0 |
| `cases/[code]/CostVsBilled.tsx` | 15 | 13 | 0 | 0 |
| `cases/[code]/AgencyBookingPanel.tsx` | 11 | 11 | 0 | 0 |
| `cases/[code]/ChecksTab.tsx` | 6 | 5 | 0 | 0 |
| `cases/[code]/ProposalsTab.tsx` | 4 | 4 | 0 | 0 |
| `cases/[code]/proposals/[n]/page.tsx` | 20 | 19 | 3 | 0 |
| `cases/[code]/proposals/[n]/preview/page.tsx` | 14 | 13 | 1 | 0 |
| `proposals/page.tsx` | 10 | 9 | 3 | 0 |
| `pricing/calculator/page.tsx` | 0 | 0 | 0 | 0 |

Plus `ui/booking/PricePanel.tsx` (inline `style={{ fontSize: 12, height: 32 }}` on the cost note input, `:125`).
Colours are clean (0 raw hex); type is the AA-1201 problem. One `window.confirm` left in the batch
(`proposals/[n]/page.tsx:175`, F7). Stepper is a Booking-local component (`ui/booking/Stepper.tsx`), not kit; if a
channel-aware progress line is built, the CRM booking view could reuse it from the kit.

## Data hygiene seen while auditing (Dev only, not code)

Dev records carry issue IDs in user-visible names: supplier "SYNTHETIC S290 AA-1149 ground DMC (live check, not real)"
(`b2-case-tab-suppliers-1440-light.webp`) and version "SYNTHETIC S289 AA-1153 Saigon Courtyard …"
(`b2-proposals-1440-light.webp`). Same class as first-pass Q2 (synthetic guard); the rule "no issue IDs in UI" holds
for data shown in the UI too, so the synthetic guard proposed there should cover Booking supplier and version names.

## Figma coverage (rule: every Figma screen)

The B2 frames are marked "built" in `apps/AA-Booking/docs/figma-coverage.md` (origin/main), but several now point at
retired routes or flows: `ADD NEW TRIP 8.png` → `/cases/new` (line 41; no such route on origin/main, and the list
says "no New trip case", `cases/page.tsx:145`), `ITINERARY BUILDER-2.png` → "Send proposal dialog" (line 88; Send
retired, builder `:10`), `TRIP CASES DETAILS-2.png` → `?tab=billing` and `CREATE INVOICE.png` (lines 115, 56; Billing
tab retired, workspace `page.tsx:5-6`). Extends inventory I8 / first-pass F13: mark them "retired (root ADR 0019)".

## Ranked fixes for this batch

| # | Fix | Where | Size | Status |
|---|---|---|---|---|
| 1 | Disable the whole price panel and cost lines unless `editable` (not only when `locked`); kit `ReadOnlyBoundary` so no page can render live inputs under a read-only banner | builder `:542`, `:556`; kit | S | new (bug) |
| 2 | Human activity summaries: status labels instead of keys, staff names instead of `cog:` subjects, no hold/quote UUIDs (API builds `summary`); UI fallback never prints `a.action` | Booking API activity; `page.tsx:572` | S-M | new |
| 3 | Channel-aware stepper (B2B path, steps earned from data) | `ui/booking/Stepper.tsx` | M | new |
| 4 | USD only: calculator default B2B, selling-currency list from an admin setting, VND history shown as USD (or marked) in `Money` | calculator `:16`, `lib/api/proposals.ts:49`, `proposals/page.tsx:460`, kit `Money` | M | new |
| 5 | Case list as a B2B work queue (agency in full, supplier progress column, search by agency/title, counts on every tab, B2C in a history tab) | `cases/page.tsx` | M | new (+ F8/Q13) |
| 6 | Case header: one primary next action; disabled buttons say why (Generate) | `page.tsx:158-172`, `SuppliersTab.tsx:303` | S | new (+ F12) |
| 7 | Preview = the agency document; one h2 per day; no status/sales/CIS tags | `preview/page.tsx` | M | new |
| 8 | Copy: "since" spacing, "line(s)", "Send locks", "The customer approved", "Agent" vs "Assigned sales", "Custom" trip label | `page.tsx:276-283`, `page.messages.ts:109,117`, builder `:601`, `:680`, `proposals/page.tsx:446` | S | new; spacing class matches AA-1200 (Q10) |
| 9 | Proposals list: status tabs, one overflow menu per row, no header "New proposal" while B2B-only | `proposals/page.tsx` | S-M | new |
| 10 | Tab strip scroll hint at 390; Reset filters not in danger colour | kit `Tabs`, kit `FilterBar` | S | new (kit) |
