---
id: OPS-08-s300-uiux-full-booking-admin-b3
title: "S300 full UI/UX audit: AA-Booking staff admin, batch B3 (B2B and operations)"
description: "Page-by-page audit of the eight B2B and operations pages of the AA-Booking staff admin (agency billing, agency invoice, B2B desk, manifest, departure board, trip checks, costs and profit, supplier bills), live on Dev with axe, scores and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-full-inventory-booking-admin, OPS-08-s300-uiux-booking-admin]
---

# AA-Booking staff admin, batch B3: B2B and operations (S300 full pass)

Agent: Claude Code, read-only advisory lane. Nothing was pushed, merged, deployed or written to Dev: every page was
opened with GET requests only; no form was submitted, no Accept / Approve / Issue / Run button was pressed.

## How the evidence was taken

- **Live host** <https://booking.lumiguides.it.com> (Dev), 01/12/2026 ~09:20-09:40 Vietnam time. Signed in as the
  E2E Booking staff identity (role `admin`, 61 capabilities; the API refuses its writes), through the company managed
  login with the e-mail code read from the E2E mailbox under the MFA admin profile (same flow as
  `tools/uat/lib/signin.cjs` `staffLogin`, own state file; the code was never printed).
- **Source:** AA-Booking `origin/main` `5d995453`, exported with `git archive` into the lane scratch (the local checkout,
  13 frontend files behind, was not used). Paths below are under `apps/AA-Booking/frontend/`; `(staff)` = `app/(staff)`.
- **Captures:** 37 (1440 light for every page and tab, 390 light for the six list pages and the invoice and manifest,
  1440 dark for `/departures`), Playwright Chromium, locale en-US, time zone Asia/Ho_Chi_Minh. Kept (WebP, 31-132 KB
  each): `../shots/booking-admin/b3-*.webp` (29 files).
- **axe-core** (the version in `apps/AA-Booking/frontend/node_modules`, tags WCAG 2.0/2.1/2.2 A+AA + best practice)
  on every capture except the two 404 pages: [`booking-admin--b3-b2b-and-operations.axe.json`](booking-admin--b3-b2b-and-operations.axe.json).
- **Records used:** invoices `AAT-2026-000003` (paid, one approved payment), draft tour settlement in VND
  (`5403f22f…`), draft software fee (`b108ccb1…`); departure `af6ca5eb…` (4 Dec 2026, 4/4 sold, 2 agencies) for the
  manifest and the board drawer; supplier bill `BIL-000004` (to approve); trip check of `TC-000019`.
- **Role check** from `lib/rbac.ts:136-151` x `lib/rbac.permissions.fixture.json` (origin/main): not driven live (a
  view-as session would write audit rows).

Not checked: any write flow (Issue, Record payment, Approve, Accept / Decline, Charge fee, Run drafts, Enter bill);
the printable manifest HTML (the Print button fetches it and opens a blob); finance-role and sales-role rendering live.

### Coverage marks used below

- **AA-1199** = kit accessibility quick wins (first-pass Q3-Q8, Q11, Q14, Q15).
- **AA-1200** = planner search, issue IDs in Jobs, copy Q9/Q10.
- **AA-1201** = type/spacing tokens + lint + axe/Web Vitals in CI.
- **new** = not in the first pass (`../../README.md`, `../../audit/booking-admin.md`) nor in those issues.

## axe summary (batch)

| Rule | Impact | Captures hit | Where | Coverage |
|---|---|---|---|---|
| `color-contrast` | serious | 29 of 35 (7 nodes on every 1440 capture) | sidebar group headers `#6E7681` on `#1F2933`, 9.5 px, **3.21:1** | first-pass F2 / Q4 → **AA-1199** |
| `color-contrast` | serious | `b2b-desk@390`, `manifest@390` | phone bottom-nav active label `#DB9628` on white, 10.5 px, **2.49:1** | Q3 → **AA-1199** |
| `target-size` | serious | 27 (every 1440 capture) | the expanded sidebar group toggle is **22.3 px** tall (`nav-group-*-toggle`) | **new** (same component as Q4: fix together in AA-1199) |
| `empty-table-header` | minor | 7 | every DataTable whose action column has `header: ""`: agency payments (`AgencyBillingView.tsx:421`), invoice lines / payments (`invoices/[ref]/page.tsx:120`, `:276`), billing settings (4 tables), B2B desk on-request / agency bookings / departures | **new** (kit: DataTable renders a visually hidden "Actions" when the header is empty) |
| `heading-order` | moderate | `billing-drawer` | `h3` "Lines (confirmed supplier bookings)" right after the drawer `h1`/title (`billing/_parts/BillDrawer.tsx`) | **new** |

Console: one error on every page, the Google Fonts request blocked by the CSP (first-pass Q15 → **AA-1199**). No
horizontal overflow at 390 on any page. No failed request except the two deliberate 404s.

What axe cannot see, and the pages get wrong (all **new**, details per page): the departure calendar has no grid
semantics and its chips carry no date in their accessible name; the B2B desk Accept / Decline buttons read a raw
UUID (`Accept line ed3b770f-… of TC-000025`, `b2b-desk/_parts/B2BDeskView.tsx:297`); 29 invoice links in one table
are all named "Draft" (`agency-billing/_parts/AgencyBillingView.tsx:141-144`).

## Scores (1-5 per page)

Columns: Hi hierarchy · De density/scannability · IA wayfinding · Fo forms · Ta tables · St states · A11y · Re
responsiveness · Co copy · Ki kit consistency. "–" = not applicable.

| Page | Hi | De | IA | Fo | Ta | St | A11y | Re | Co | Ki | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/agency-billing` | 3 | 3 | 2 | 3 | 2 | 4 | 3 | 2 | 3 | 3 | **2.8** |
| `/agency-billing/invoices/[ref]` | 3 | 4 | 3 | 2 | 3 | 2 | 3 | 3 | 2 | 3 | **2.8** |
| `/b2b-desk` | 3 | 3 | 3 | 3 | 3 | 4 | 2 | 3 | 3 | 3 | **3.0** |
| `/b2b-desk/manifest/[id]` | 3 | 4 | 2 | – | 3 | 4 | 3 | 4 | 2 | 3 | **3.1** |
| `/departures` | 3 | 2 | 4 | 3 | 4 | 3 | 2 | 4 | 4 | 3 | **3.2** |
| `/trip-checks` | 3 | 2 | 3 | 3 | 2 | 4 | 3 | 2 | 3 | 4 | **2.9** |
| `/finance` | 3 | 3 | 3 | 4 | 3 | 4 | 3 | 2 | 2 | 3 | **3.0** |
| `/billing` | 3 | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 3 | 3 | **3.5** |

Batch mean **3.0**. The pages are honest and self-explaining (every header states its rule, maker-checker is named),
loading and empty states are mostly in place, and the dark theme holds (b3-departures-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-departures-1440-dark.webp`)).
What pulls the batch down is **trust in the numbers** (a VND invoice ready to issue under the USD-only rule, 100 %
margins on unknown costs, overdue counters inflated by rows nobody can act on), **one-click irreversible actions**,
and **list layouts that repeat the parent object on every row** instead of grouping by it.

---

## 1. `/agency-billing` — Agency billing (tabs Invoices / Payments to approve / Agencies / Settings)

Roles A F X (`rbac.ts:139`). Shots: 1440 invoices (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-agency-billing-1440-light-full.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-agency-billing-390-light-top.webp`),
Agencies tab (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-agency-billing-agencies-1440-light-full.webp`),
Settings tab (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-agency-billing-settings-1440-light-full.webp`). axe: shell only (8 serious
nodes, AA-1199) + 4 `empty-table-header` on Settings.

**Top issues**

1. **A VND invoice sits in the list, counted and issuable, under the USD-only rule** — high, **new**. The Invoices
   tab lists a draft tour settlement of **8,432,300 VND** (first row of the 1440 shot) and the API summary counts
   2 VND drafts in "Drafts to issue = 29" while `enabled_currencies` is `["USD"]`
   (`GET /agency-invoices/summary`). The tile logic hides a disabled currency only when its amount is zero
   (`AgencyBillingView.tsx:71-80`); the drafts count sums every currency (`:115`). The invoice page offers
   **Issue invoice** on it (section 2). Standing rule: USD only. Fix in the system, not the page: the draft job
   should bill in the enabled currency (convert at the approved FX, or refuse and flag), and the issue endpoint should
   refuse a disabled currency; the page shows such a draft with a "Currency not enabled" warning pill.
2. **29 rows named "Draft"** — medium, **new**. Every draft's identifying cell and link text is the word "Draft"
   (`AgencyBillingView.tsx:141-144`), duplicated by the "Draft" status pill on the same row; on the phone each card
   is titled "Draft" (390 shot). A screen-reader link list reads "Draft" 29 times. Name a draft by what it is:
   "Draft · Software fee · Dec 2026" or a draft key (`DRAFT-…`).
3. **No path from an agency's billing row to its invoices** — medium, **new**. The Agencies tab is a 27-row,
   7-column table where every row says "OK — — — — 1 / 30 days" (Agencies shot); rows are not links
   (`AgencyBillingView.tsx:497-509`) although the Invoices tab already supports `?tenant=` (`:175`, `:231-238`).
   Sort by health (overdue first), make the row open the agency's invoices, fold the identical warn/suspend column
   into the header when every row shares the default.
4. **One route, two nav names, a third name in the page** — medium, inventory I4 (new in the first pass list). Nav
   "Partners" = `?tab=agencies` and "Settlement" = the rest (`ui/local/nav.tsx:72-85`), the breadcrumb says
   "Settlement", the `h1` says "Agency billing" (1440 shot), the invoice breadcrumb says "Settlement" for a software
   fee too. Pick one name ("Agency billing") for nav, breadcrumb and `h1`; if Partners must stay, make it its own page.
5. **Forms below the kit standard** — low. "Run drafts" asks for the month as free text "YYYY-MM"
   (`AgencyBillingView.tsx:356-357`); the export uses native date inputs (`:307`, `:310`; first-pass Q12, no Linear
   issue); the search applies only on blur, Enter does nothing (`:229`, **new**). Use a month picker (kit), DateField,
   and submit on Enter.
6. **Phone: 3,690 CSS px for the first 25 invoices**, four KPI tiles stacked (≈ 330 px) before the tabs, tab row cut
   at "Setting…" (390 shot). Extends first-pass F9 (no Linear issue).
7. **Header buttons in two cases on one row** ("Export for accountant" vs "RUN DRAFTS", 1440 shot): first-pass Q11 →
   **AA-1199**.

**Redesign idea.** Make the page an **agency billing work queue**: a top strip with only the actionable counts
(drafts to issue · payments waiting for *me* · overdue), each a filter; below it one table grouped by **month**, then
by agency, with draft rows named by kind and period and a bulk "Issue selected" (behind a confirm that lists the
numbers that will be consumed). Agencies become a separate "Partners" page sorted by billing health whose rows open
the agency's invoices; Settings moves under Admin → Billing settings (it is configuration, not daily work), and the
KPI band is not repeated on it.

## 2. `/agency-billing/invoices/[ref]` — one agency invoice

Roles A F X (`rbac.ts:140`). Shots: paid 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-invoice-paid-1440-light.webp`),
paid 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-invoice-paid-390-light.webp`),
draft VND 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-invoice-draft-vnd-1440-light.webp`),
not found (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-invoice-404-1440-light.webp`). axe: shell + 1-2 `empty-table-header`.

**Top issues**

1. **"Issue invoice" consumes a gap-free legal number in one click** — high, **new**. The button calls
   `issue.mutate()` directly (`invoices/[ref]/page.tsx:86-90`, `:137`), no confirm, no preview of the number,
   bill-to, tax rule and due date that will be frozen. Void keeps the number used (`:212`), so a slip cannot be undone.
   Same for "Remove" on a line (`:123`, no confirm). Fix: kit `ConfirmDialog` with a summary ("Issue AAT-2026-000004
   to Lữ hành Sen Vàng, 8,432,300 VND, due …"), and block issuing a disabled currency (section 1).
2. **Maker-checker rule differs between the list and the invoice** — medium, **new**. The Payments tab lets the
   business owner approve a payment she recorded (`useSelfApproval`, `AgencyBillingView.tsx:426-429`); the invoice
   page never does (`page.tsx:281`: always "Another person approves"). The paid invoice shows "Recorded by
   e2e-booking-maker" but **not who approved or when** (paid 1440 shot), although the API returns `approved_by` /
   `approved_at`. One shared `PaymentActions` component for both places, and an "Approved by · when" column.
3. **Internal keys in the invoice lines** — medium, **new**. Line descriptions read "Full payment TC-000034
   (crm-proposal:6ff14365-627f-49ad-b456-6306837ea53d), departs 2026-12-04" (draft VND shot): a raw CRM key and an
   ISO date on a document the agency receives. Generate descriptions from the agency's reference and a formatted
   date; keep the key in a tooltip for staff.
4. **Loading and error are plain text, no retry, no back link** — medium, **new**. Loading = `<p>Loading…</p>`
   (`page.tsx:54`); error = the raw API message "no agency invoice with this id or number" in lower case (not-found
   shot, `:55-60`), while the manifest in the same batch uses the kit `PageSkeleton` / `PageError` with retry
   (`ManifestView.tsx:51-52`). Use the kit pair.
5. **Empty Payments section on a draft** (draft VND shot: ≈ 300 px of "No payment recorded" where no payment can be
   recorded yet), and the e-invoice input sits inside "Summary" with a disabled uppercase RECORD button (paid shot).
   Hide Payments until issued; move the e-invoice number to an "Accounting" fact with an inline edit.
6. **Reminder rows not translated** — low, **new**: "Sent to …", "Not sent: no billing e-mail on the invoice",
   column headers are literals outside `t()` (`page.tsx:385-401`).
7. 1-row tables carry the column picker and pager (paid shot): first-pass Q13 (no Linear issue).

**Redesign idea.** A **document page**: left, the invoice as the agency will see it (issuer, bill-to, lines, totals,
footer wording, rendered from the same template as the PDF) with a "Download PDF" action; right rail, the money state
(total → approved → waiting → left to pay) with one primary action for the current state (Issue → Record payment →
nothing) and the payment history as a timeline showing **recorded by / approved by** on each entry. Destructive and
irreversible actions (Issue, Void, Delete draft) sit in a "More" menu, each behind a confirm that names the number.

## 3. `/b2b-desk` — B2B desk (tabs On request / Departures & incidents / Agency bookings)

Roles A S C X (`rbac.ts:144`). Shots: on request 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-b2b-desk-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-b2b-desk-390-light-top.webp`),
departures (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-b2b-desk-departures-1440-light.webp`),
agency bookings (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-b2b-desk-agency-bookings-1440-light.webp`). axe: shell + 1
`empty-table-header` per tab; on the phone the bottom-nav label (AA-1199).

**Top issues**

1. **Accept is one click and tells every agency at once** — high, **new**. "Accept" is a primary button on every
   row (`B2BDeskView.tsx:292-297`), five yellow primaries in one table (1440 shot), no confirm and no undo, and the
   header says each answer reaches the agency's CRM. Decline does open a dialog. Make Accept a confirm-less but
   undoable action (toast with "Undo" for 10 s before the event is published) or a confirm for lines past their
   service date; one primary per row is enough: Accept as secondary/outline, Decline as a ghost.
2. **Lines whose service date has passed still ask for an answer** — medium, **new**. Two open lines are for
   30 Nov 2026 and one for 1 Dec (today), all "Overdue" (1440 shot; `GET /b2b-desk/on-request`). The desk has no
   "service date passed" state, so staff can still "Accept" a tour that already ran. Show a "Service date passed"
   badge, sort it first, and offer "Close as missed" instead of Accept.
3. **The row identity is truncated, a UUID gets the space** — medium, **new**. Item "Tropical Jewels: Bohol, Dum…"
   with the sub-line "Tour · line ed3b770f-4955-4055-…" (`B2BDeskView.tsx:215-217`); the Status column repeats
   "On request" on every row of the "Waiting for an answer" filter. The screen-reader label of Accept / Decline is
   "Accept line <uuid> of TC-000025" (`:297`). Drop the line UUID (a tooltip at most), give the item column the width,
   hide Status when the filter fixes it, and label the buttons "Accept <item> for TC-000025".
4. **Agency bookings: an unformatted price** — medium, **new**. "4221000.00 VND" (agency bookings shot, last row)
   because the cell prints `{e.total} {e.currency}` (`AgencyBookingsTab.tsx:135`) instead of kit `Money`, next to
   "109.10 USD" rows. Also a VND booking under the USD-only rule (same root cause as section 1).
5. **Links that reload the app** — low, **new**: the manifest link and the "Answer on Suppliers tab" link are raw
   `<a href>` (`B2BDeskView.tsx:450`, `:283-289`), so they do a full page load and drop the React Query cache; use
   `next/link`.
6. **Tabs inside a card here, outside the card on Agency billing and Costs & profit** (compare the three 1440 shots):
   one kit rule for page tabs. Kit consistency, **new**.

**Redesign idea.** An **inbox**, not three tables: one list of "things an agency waits on" (on-request lines,
price overrides to approve, departure incidents) sorted by deadline, each row = item name + agency + service date +
SLA clock, and a right-hand detail pane with the context (case, supplier booking, seats) and the two answers. KPI
tiles become the inbox filters. "Agency bookings" (a record list with a "New agency booking" form) moves to its own
page under B2B, since it is data entry rather than a queue.

## 4. `/b2b-desk/manifest/[id]` — departure manifest

Roles A S C F X (`rbac.ts:146`, `ops.read`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-manifest-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-manifest-390-light.webp`),
not found (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-manifest-404-1440-light.webp`). axe: shell only.

**Top issues**

1. **No way back, and finance cannot reach the parent at all** — medium, inventory I5. The page has no breadcrumb or
   back link (`ManifestView.tsx:66-73`; 1440 shot: the topbar says "B2B desk" but nothing in the page links there).
   Finance has `ops.read` but not `b2b_desk.read` (fixture), so the desk and the board that link to the manifest are
   closed to it. Add breadcrumbs "Departures › 4 Dec 2026 › Manifest" (the board drawer already links here), and
   either give finance a read path or drop `ops.read`-only access.
2. **Internal keys and raw states** — medium, **new**. "Ref crm-proposal:5b79e5ab-237f-443e-9f09-b1c0b7dd2978"
   under each agency (1440 shot; `ManifestView.tsx:102` prints `agency_ref` as is); the supplier-booking status is the
   raw enum (`:154`, `${s.status}`); a missing title falls back to "Tour <source uuid>" (`:54`). For a sheet that is
   printed and handed to a guide, show the agency's own reference (or nothing), translated statuses, the tour name.
3. **The operational facts a manifest exists for are missing** — medium, **new**. The departure has `meeting_point`,
   `meeting_time` and staff assignments (board drawer, section 5), the manifest shows none of them; four KPI tiles
   spend 120 px on "4 Dec 2026 / 4 of 4 / 4 / 2" (1440 shot).
4. **Not-found state has no `h1`** (axe headings list empty; not-found shot) — low, **new**: kit `PageError` should
   render the title as the page heading.
5. Booking codes are raw `<a>` (`:111`): see section 3 item 5.

**Redesign idea.** A **print-first run sheet**: header block (tour, date, meeting point and time, guide / driver,
emergency line), then one compact table "agency · their ref · adults/children/infants · rooms · status", then the
supplier timeline by day and time. The screen version is the same document with a "Print" primary and a back link;
the KPI tiles go.

## 5. `/departures` — departure board (calendar / table, drawer)

Roles A S C X (`rbac.ts:148`). Shots: November calendar (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-departures-nov-1440-light.webp`),
December dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-departures-1440-dark.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-departures-390-light.webp`),
table (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-departures-table-1440-light.webp`),
drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-departures-drawer-1440-light.webp`). axe: shell only (dark: same 8 nodes).

**Top issues**

1. **The calendar is a set of divs** — medium, **new**. Weekday labels are `span`s and day cells `div`s
   (`DepartureBoardView.tsx:272-292`): no `role="grid"` / `columnheader` / `gridcell`, the day number is not tied to
   its departures, and a chip's accessible name is "Tropical Jewels: Bohol, Dumaguete and Siquijor — 6 Days 100 %"
   with no date (live DOM probe, results JSON `departures__1440__light.extra`). A screen-reader user hears departures
   without days. Today (1 Dec) is not marked and past days are not dimmed (dark shot). Follow the APG grid pattern,
   put the date in each chip's label ("4 Dec: Tropical Jewels, 4 of 4 sold"), mark today.
2. **35 cells for 4 departures, and the chips say the least useful thing** — medium, **new**. November shows four
   departures in a 5-week grid of ~150 x 95 px cells (Nov shot); every chip truncates the same tour name to
   "Tropical Jewels: B…" and shows only a percentage, not "4/4" or "1 free". With one trip plan the grid is mostly
   white space; with many plans the chips would stack. Default to the **table** when the month has few departures or
   offer an agenda (list by day) view; chips show seats "3/4" and status icons first, name second.
3. **The drawer is four forms in one panel** — medium, **new**. Ops sheet (meeting point, free-text "HH:MM" time,
   note, "Save ops sheet"), staff assignment ("Assign"), departure fees ("Charge fee"), price adjustment
   ("Propose price adjustment"), each with its own submit in a different style (drawer shot). Split into sections
   with read views and an "Edit" per section (one form open at a time), use a time picker for the meeting time.
4. **Calendar error has no retry, loading is a text line** (`DepartureBoardView.tsx:201-204`, `:273-274`) while the
   table view passes `onRetry` (`:207`) — low, **new**.
5. Phone (390 shot) is good: a day list replaces the grid (`:252-270`). Keep it.

**Redesign idea.** A **capacity timeline**: rows = trip plans (or departures in the table view), columns = days of
the month, each departure a bar coloured by state (guaranteed / at risk / full / cancelled) with "sold/capacity" on
it; filters for country and plan stay. Clicking opens the drawer, whose first block is the decision the ops person
needs (run or cancel, with the minimum and the decision date), then seats by agency, then the ops sheet in read mode.

## 6. `/trip-checks` — pre-departure checks

Roles A S C F X (`rbac.ts:142`). Shots: 1440 top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-trip-checks-1440-light-top.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-trip-checks-390-light-top.webp`),
drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-trip-checks-drawer-1440-light.webp`). axe: shell only.

**Top issues**

1. **The overdue count is mostly rows nobody can act on** — high, **new**. Of 42 open checks, **15 belong to frozen
   B2C trips** (read-only since root ADR 0019: the drawer says "Read-only … kept as history", drawer shot) and
   9 of the 23 overdue are those; **16 of the 23 overdue are for trips that have already started** (counts from
   `GET /trip-checks?status=open`, 01/12). "Re-check every booking before departure" overdue on an "On trip" case
   is noise. Exclude frozen B2C checks from the default view and counts (an "Archived B2C" filter keeps them), and
   let the lifecycle job close pre-departure checks as "Missed" when the trip starts.
2. **Each case is repeated on 2-3 rows** — medium, **new**. 42 rows for **18 cases**; the Trip case cell repeats
   code + status pill + progress bar on every row (1440 shot). Group by trip case (one row per case with its checks
   as chips: Insurance ✓, Re-check ✗, Emergency contact –) — a third of the rows and the progress bar means
   something.
3. **Owner column says "Anyone" on all 42 rows** (0 assigned, same API read) — low, **new**: hide the column when no
   check has an owner, or default the owner to the case's sales person.
4. **Two controls for the same filter** — low, **new**: status tabs with counts and a Status select both set
   `status` (`trip-checks/page.tsx:228`, `:238`); keep the tabs.
5. **Contradicting copy** — low, **new**: "Reminders: 0 check(s) due" in Automatic updates while the tab says
   23 overdue (1440 shot bottom); the job counts checks due soon, the line should say "0 due in the next N days ·
   23 already overdue".
6. In the drawer of a frozen trip the Status select and Note look editable (no lock, normal colours) while Check and
   Owner show a lock (drawer shot; `CheckDrawer.tsx:243`, `:295` disable them, the kit disabled style is too faint)
   — low, **new**, kit.
7. Phone: 4,230 CSS px for 25 rows (390 shot): first-pass F9.

**Redesign idea.** A **"trips leaving soon" readiness board**: one card or row per trip case ordered by start date,
showing the departure countdown, the case status and a checklist strip; the overdue items of trips that are still
ahead are the only red. Started trips drop off into "Missed checks" (for the record); frozen B2C history lives behind
a filter. The lifecycle run log moves to Admin → Jobs.

## 7. `/finance` — Costs & profit (tabs Profit / Departure costs / Purchase orders)

Roles A S C F X (`rbac.ts:151`; tabs by capability, `finance/_parts/FinanceView.tsx:20-28`). Shots:
profit 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-finance-1440-light-full.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-finance-390-light-top.webp`),
departure costs (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-finance-departures-1440-light.webp`). axe: shell only.

**Top issues**

1. **A headline margin built on unknown costs** — high, **new**. The Profit tab (next 3 months) shows margin
   **54.7 %**; three non-cancelled cases count **0.00 USD cost** at **100 % margin** because their supplier cost is
   not known yet: TC-000032 1,000.00 USD ("Bookings"), TC-000036 and TC-000038 168.84 USD each ("1 not billed
   yet") (profit 1440 shot; `ProfitTab.tsx:91-96`). That is 1,337.68 of 3,351.43 USD revenue with no cost. A finance
   reader cannot tell a real margin from a missing one. Show such rows as "cost pending" with no margin, and split the
   KPI into "Margin on costed cases" + "n cases without cost (x USD revenue)". (Cancellation-fee rows at 100 % are
   correct.)
2. **Three cost columns that are mostly zero** — medium, **new**: Planned cost and Billed cost are 0.00 USD on 13 of
   14 rows, the real number is in "Best cost" (profit shot). Show one Cost column with a basis tag (quote / planned /
   billed) and put the breakdown in a row expansion.
3. **Raw status values** — low, **new**: Departure costs prints `scheduled` / `cancelled` in lower case
   (`DeparturesTab.tsx:97-98`; departure costs shot); the booking sub-lines print `{b.code} · {b.status}` (`:284`).
4. **KPI labels repeat the unit** ("Revenue (USD)" → "3,351.43 USD") and trip-case links are styled as plain bold
   text here (`ProfitTab.tsx:64`) but accent-coloured on the B2B desk — low, **new**, kit link style.
5. Phone: 2,575 CSS px for 14 rows (390 shot): first-pass F9.

**Redesign idea.** Lead with **one P&L for the period**: revenue → cost (costed / pending) → profit → margin on
costed sales, with a "cases without cost" warning that is a filter; below it a single table whose grouping switch
(trip case / departure / agency-month) is a segmented control, rows expandable to the cost breakdown. Purchase
orders leave this page for Supply (they are an action list, not a report), and Departure costs become a section of
the departure drawer on `/departures`.

## 8. `/billing` — Supplier bills

Roles A S C F X (`rbac.ts:136`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-billing-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-billing-390-light.webp`),
drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b3-billing-drawer-1440-light.webp`). axe: shell + `heading-order` in the drawer.

**Top issues**

1. **Copy names the wrong roles** — medium, **new**. The no-access text says supplier bills need "admin, sales or
   contracting" (`billing/page.tsx:28`; list empty state `SupplierBills.tsx:255`; file header `page.tsx:4`), but
   finance and the custom ops-and-accounting role hold `bill.read` (fixture). Finance also cannot approve or pay
   (`bill.approve`, `payout.write` are admin/contracting and admin only), which the header sentence "an admin records
   the payouts" hints at but the page never says to a finance user. Name capabilities in plain words ("you need
   permission to read supplier bills"), never role lists that drift.
2. **A titleless section header band** — low, **new**: `/billing` renders `<SupplierBillsList />` without a title
   (`billing/page.tsx:25`; the prop is optional, `SupplierBills.tsx:75-79`, `:181-191`), so a 70 px header holds only
   "ENTER BILL" (1440 shot). Put "Enter bill" in the PageFrame actions and drop the band.
3. **Maker-checker not visible in the list** — low, **new**: the list has an "Entered by" filter but no entered-by
   or approved-by column (1440 shot); the drawer shows "Entered by" and, once approved, "Approved by"
   (`BillDrawer.tsx:275`). A second person scanning for "bills I may approve" has to open each drawer; add both
   columns (or a "you entered this" marker).
4. **Drawer headings** — low, **new**: `h3` "LINES (CONFIRMED SUPPLIER BOOKINGS)" after the drawer title (axe
   `heading-order`), section labels in tracked capitals; the drawer title wraps the supplier name to two lines.
5. Trip case cells are plain text in the list (1440 shot), links in the drawer: same kit link-style point as
   section 7.

**Redesign idea.** Keep the structure (it is the cleanest page of the batch) and make it a **payables queue**: tiles
as filters ("To approve · by someone else", "To pay", "Overdue"), the list sorted by due date with entered-by and
approver visible, and the drawer's primary action matched to the viewer (Approve for a second person, Record payout
for an admin, nothing for a reader, with one line saying who can).

---

## Cross-page patterns of this batch (build once in the kit)

| # | Pattern | Pages | Where to fix | Coverage |
|---|---|---|---|---|
| P1 | Irreversible or agency-visible actions without a confirm or undo (Issue invoice, Remove line, Accept line) | 2, 3 | kit `ConfirmDialog` + an "undoable toast" helper; a lint that flags `mutate()` on buttons labelled Issue/Accept/Approve without either | new |
| P2 | Internal keys shown to staff and on documents (`crm-proposal:<uuid>`, line UUIDs, raw enums) | 2, 3, 4, 7 | API returns display labels; extend `check-kit-copy.mjs` / a render test that fails on UUID-shaped text in table cells | extends Q10 → AA-1200 (copy), the data part is new |
| P3 | Money not through `Money`, and non-USD records shown and actionable under the USD-only rule | 1, 2, 3 | ESLint: no `{x.total} {x.currency}` in JSX; backend: drafts and bookings in the enabled currency | new |
| P4 | List repeats the parent on every row (case on trip checks, agency on invoices) | 1, 6 | kit DataTable `groupBy` with a group header row | new |
| P5 | Empty action-column headers (`empty-table-header`) | 1, 2, 3 | kit DataTable: visually hidden "Actions" label | new |
| P6 | Three error/loading styles in one batch (plain text, `role=alert` text, kit `PageError`) | 2, 4, 5 | kit `PageSkeleton` / `PageError` (with `h1`) everywhere; lint against `<p>Loading…</p>` | extends Q8 → AA-1199 |
| P7 | Page tabs placed inside a card on one page, outside on others | 1, 3, 7 | kit `PageTabs` with one placement | new |
| P8 | Raw `<a href>` for in-app links | 3, 4 | ESLint `@next/next/no-html-link-for-pages` on `app/(staff)` | new |
| P9 | Arbitrary type sizes: 119 `text-[13px]`, plus 13.5 / 12 / 14 / 11.5 / 15 / 11 px in these 6 folders | all | tokens + codemod + lint | first-pass F5 → **AA-1201** |

## Figma coverage note

Batch pages map to Figma frames only for Trip checks (`TRIP CHECKS (03)`, `trip-checks/page.tsx:2`) and Supplier bills
(`PAYMENT & INVOICE (09)`, `billing/page.tsx:2`); agency billing, B2B desk, manifest, departure board and costs &
profit are post-Figma additions (AA-1037, AA-975, AA-1075, AA-1073, AA-1074). The stale B2C rows of
`docs/figma-coverage.md` are first-pass Q17 (no Linear issue).

## Evidence index

- Shots: `../shots/booking-admin/b3-*.webp` (29).
- axe per capture: [`booking-admin--b3-b2b-and-operations.axe.json`](booking-admin--b3-b2b-and-operations.axe.json).
- Read-only API counts quoted above (01/12/2026): invoice summary `by_currency` USD 27 drafts / VND 2 drafts,
  `enabled_currencies ["USD"]`; trip checks open 42 / B2C 15 / overdue 23 / overdue B2C 9 / overdue already started 16
  / cases 18 / assigned 0; on-request open lines with service dates 30 Nov, 30 Nov, 1 Dec, 12 Jan, 23 Jan.
