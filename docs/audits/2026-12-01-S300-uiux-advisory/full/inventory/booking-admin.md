---
id: OPS-08-s300-uiux-full-inventory-booking-admin
title: "S300 full UI/UX audit: AA-Booking staff admin route inventory"
description: "Every user-facing page of the AA-Booking staff admin with its purpose, page rule, the roles that can open it, and the audit batches for the page-by-page pass."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-booking-admin]
---

# AA-Booking staff admin: route inventory (S300 full pass)

Host: <https://booking.lumiguides.it.com> (Dev). Source: AA-Booking `origin/main` **`5d995453`** (01/12/2026).
Paths below are under `apps/AA-Booking/frontend/`; `rbac.ts:NN` means `lib/rbac.ts` at that commit.

**Read the checkout note first.** The local `apps/AA-Booking` checkout is at `a6c0a6b4` (29/11), 13 frontend files
behind `origin/main`. `origin/main` adds `app/(staff)/pricing/agency-tiers/commercial/page.tsx` (#357) and its page
rule (`rbac.ts:113-115`, #359 `5d995453` "fix: add the page rule for the agency Commercial panel"). So first-pass
finding **F1** (`../../audit/booking-admin.md` §F1) is **fixed in code**; whether Dev runs that build is not checked
here. Audit from `origin/main` / the live host, not from the stale checkout.

## How access works

- The shell (`app/(staff)/layout.tsx`) asks `GET /booking/staff/me`; 401 → `/login`, inactive / no Booking role /
  API down → a full-page notice instead of the shell.
- Pages open by **capability**, not role name: `canSeePage(permissions, path)` (`rbac.ts:175-179`), first matching
  rule wins, unknown paths are denied (allow-list). Inside a page, write actions hide by capability (`useCan`).
- Role → capability matrix: `lib/rbac.permissions.fixture.json` (generated from backend `app/auth/staff.py`
  PERMISSIONS, guarded by a backend test). Built-in roles: `admin`, `sales`, `contracting` (shown as "Product &
  operations", `rbac.ts:17-18`), `content_creator`, `finance`. Custom roles (AA-1155) are built from capabilities on
  `/roles`; the seeded example `custom_product_ops_accounting` is in the fixture.
- The role columns below were **computed** by evaluating the `origin/main` rules against the fixture (script in the
  agent scratchpad, not kept), not read by hand.

Role key: **A** admin · **S** sales · **C** contracting ("Product & operations") · **CC** content_creator ·
**F** finance · **X** custom `custom_product_ops_accounting` (seed). "all" = every signed-in staff member.

## Shell entries (every page)

| Element | Where | Note for the audit |
|---|---|---|
| Sidebar, 7 nav groups (Overview, B2B, Sales, Operations, Supply, Catalog (from CIS), Admin) | `ui/local/nav.tsx:96-162`, `ui/local/Sidebar.tsx` | Visible entries per role (computed): A 29/29, C 24, X 24, S 23, F 23, CC 5. "Supply" alone is 12 entries (11 for S and F, mostly read-only for them). |
| Topbar: bell → `/notifications`, avatar → `/settings` | `ui/local/Topbar.tsx`, `nav.tsx:164-181` | |
| Command palette (local copy, not kit core) | `ui/local/CommandPalette.tsx` | Already noted in the first pass (README research table). |
| Bottom nav (phone) | `ui/local/BottomNav.tsx` | |
| "View as a lower role" banner (owner, read-only, AA-1157) | `ui/local/ViewAsBanner.tsx`, `app/api/view-as/route.ts` | Starting a view is a POST that writes a log row: not used by this read-only audit. |
| Session notices (inactive, no role, forbidden, API down) | `app/(staff)/SessionNotice.tsx`, `layout.tsx:36-68` | Not reachable with the E2E admin; review from code. |

## Route inventory (48 page files)

"Nav" = has its own sidebar entry; "1st" = already shot in the first pass (`../../shots/booking-admin/`).

### Outside the staff shell

| Route | File | Purpose | Rule | Roles | Nav | 1st |
|---|---|---|---|---|---|---|
| `/login` | `app/login/page.tsx` | Staff sign-in: "Sign in with company email" → Cognito WORKFORCE managed login; pinned light. | public (no rule; outside `(staff)`) | anyone | – | – |
| `/kit-gallery` | `app/kit-gallery/page.tsx` | Kit component gallery for the CI visual job; `notFound()` unless `KIT_GALLERY=1`. | none | **not user-facing** (404 on every deployed build) | – | – |

### Overview, personal and admin

| Route | File | Purpose | Rule | Roles | Nav | 1st |
|---|---|---|---|---|---|---|
| `/` | `app/(staff)/page.tsx` | Dashboard: My work queues, KPI tiles, pipeline by phase, recent cases; sales block folded unless `trip_case.write`; CC gets a "content is read-only, edit in CIS" note (`page.tsx:526`). | `rbac.ts:82` ANY | all | Dashboard | yes (`01`) |
| `/notifications` | `app/(staff)/notifications/page.tsx` | All notifications, unread/type/q filters in URL, keyset pages, mark read. | `rbac.ts:83` ANY | all | bell | – |
| `/settings` | `app/(staff)/settings/page.tsx` | Tabs General / Sign-in & security / Notifications; profile read-only (CIS owns it), theme, commercial values in force (read-only). | `rbac.ts:84` ANY | all | avatar | – |
| `/staff` | `app/(staff)/staff/page.tsx` | Staff list: KPI tiles, search + role/status filters, View / Change role / Activate–Deactivate. Invites live in CIS. | `rbac.ts:93` `staff.admin` | A | Staff | – |
| `/staff/[cisUserId]` | `app/(staff)/staff/[cisUserId]/page.tsx` | Staff detail: Overview, Assigned cases, Activity (admin). Own profile for everyone; others → API 403. | `rbac.ts:94` ANY (API enforces self/admin) | all (own) · A (any) | – | – |
| `/roles` | `app/(staff)/roles/page.tsx` | Custom roles: owner clones a built-in role and ticks capabilities; admins read. | `rbac.ts:97` `staff.admin` | A | Roles | – |
| `/audit-log` | `app/(staff)/audit-log/page.tsx` | Audit log list over `GET /booking/audit-logs`. | `rbac.ts:95` `audit.read` | A | Audit Log | yes (`07`) |

### Sales: trip cases and proposals

| Route | File | Purpose | Rule | Roles | Nav | 1st |
|---|---|---|---|---|---|---|
| `/cases` | `app/(staff)/cases/page.tsx` | Trip case list: saved-filter tabs with counts, FilterBar, server pages, filters in URL. | `rbac.ts:88` `trip_case.read` | A S C F X | Trip Cases | yes (`04`, `08`) |
| `/cases/[code]` | `app/(staff)/cases/[code]/page.tsx` | Case workspace: header band, 4-phase stepper, tabs Overview / Proposals / Suppliers / Checks / Activity; b2c cases read-only history. | `rbac.ts:89` `trip_case.read` | A S C F X | – | yes (`05`) |
| `/cases/[code]/proposals/[n]` | `app/(staff)/cases/[code]/proposals/[n]/page.tsx` | Version builder: day cards, item cards with net cost lines, save items, title/notes. | `rbac.ts:89` | A S C F X (writes need `trip_case.write`/`version.write`) | – | – |
| `/cases/[code]/proposals/[n]/preview` | `app/(staff)/cases/[code]/proposals/[n]/preview/page.tsx` | Customer-style preview: day cards, Overview + Price side panels, Edit. | `rbac.ts:89` | A S C F X | – | – |
| `/proposals` | `app/(staff)/proposals/page.tsx` | Cross-case proposal versions: Open builder, Preview, New version, Delete draft, "+ New proposal" case picker. | `rbac.ts:90` `trip_case.read` | A S C F X | Proposals | – |
| `/pricing/calculator` | `app/(staff)/pricing/calculator/page.tsx` | Stand-alone quote preview: net cost lines + settings → live priced result (nothing saved). | `rbac.ts:91` `pricing.read` | A S C F X | Pricing calculator | – |

### B2B and operations

| Route | File | Purpose | Rule | Roles | Nav | 1st |
|---|---|---|---|---|---|---|
| `/agency-billing` (tabs `agencies`, `invoices`, `payments`, `settings`) | `app/(staff)/agency-billing/page.tsx` | Agency billing: each agency's billing status, software-fee and tour-settlement invoices, payments (maker-checker), billing settings (due/warn/suspend days). | `rbac.ts:139` `agency_billing.read` | A F X | Partners (`?tab=agencies`) + Settlement | – |
| `/agency-billing/invoices/[ref]` | `app/(staff)/agency-billing/invoices/[ref]/page.tsx` | One agency invoice: draft lines, Issue, e-invoice number, Record payment, Void, approve/reject payment, reminders. | `rbac.ts:140` | A F X | – | – |
| `/b2b-desk` (tabs `on-request`, `agency-bookings`, `departures`) | `app/(staff)/b2b-desk/page.tsx` | B2B desk: on-request lines, agency bookings, departure incidents. | `rbac.ts:144` `b2b_desk.read` | A S C X | B2B desk | – |
| `/b2b-desk/manifest/[id]` | `app/(staff)/b2b-desk/manifest/[id]/page.tsx` | Departure manifest (counts only, printable). | `rbac.ts:146` `ops.read` | A S C F X | – | – |
| `/departures` (views `calendar`, `table`) | `app/(staff)/departures/page.tsx` | Departure board: month calendar + table across trip plans, risk column, drawer. | `rbac.ts:148` `b2b_desk.read` | A S C X | Departures | – |
| `/trip-checks` | `app/(staff)/trip-checks/page.tsx` | Pre-departure checks across sold cases, soonest due first; filters in URL; check drawer; lifecycle run list. | `rbac.ts:142` `ops.read` | A S C F X | Trip Checks | – |
| `/finance` (tabs `departures`, `orders`, `profit`) | `app/(staff)/finance/page.tsx` | Costs & profit: departure shared costs, purchase orders, profit by case / departure / agency; tabs by capability. | `rbac.ts:151` `bill.read`/`ops.read`/`profit.read` | A S C F X | Costs & profit | – |
| `/billing` | `app/(staff)/billing/page.tsx` | Supplier bills: 4 KPIs, bill list, bill drawer; second-person approval, admin payouts. Old `?tab=invoices/payments` lands here. | `rbac.ts:136` `bill.read` | A S C F X | Supplier bills | – |

Observation for the audit (new): the manifest opens for **F** (`ops.read`) while its parent `/b2b-desk` and
`/departures` do not (`b2b_desk.read`), so finance reaches a manifest only by direct link; check the back link and
breadcrumb for F. The nav lists `/agency-billing` twice (Partners, Settlement, `nav.tsx:76-87`) and calls it B2B,
while the page header comment says "Operations → Agency billing" (`agency-billing/page.tsx:1`): check that the page
title matches the nav entry the user clicked.

### Supply: suppliers, hotels, services, stop-sales, add-ons

| Route | File | Purpose | Rule | Roles | Nav | 1st |
|---|---|---|---|---|---|---|
| `/suppliers` | `app/(staff)/suppliers/page.tsx` | Supplier list (bk-008). | `rbac.ts:103` `supply.read` | A S C F X | Suppliers | yes (`06`) |
| `/suppliers/new` | `app/(staff)/suppliers/new/page.tsx` | Add supplier form. | `rbac.ts:99` `supply.write` | A C X | – | – |
| `/suppliers/[id]` | `app/(staff)/suppliers/[id]/page.tsx` | Supplier detail: profile, bank, contracts, bookings, bills tabs. | `rbac.ts:104` `supply.read` | A S C F X | – | – |
| `/suppliers/[id]/edit` | `app/(staff)/suppliers/[id]/edit/page.tsx` | Edit supplier form. | `rbac.ts:101` `supply.write` | A C X | – | – |
| `/suppliers/rate-sheets/[id]` | `app/(staff)/suppliers/rate-sheets/[id]/page.tsx` | Rate sheet review: **placeholder** ("Coming in wave 2", layout frame only). | `rbac.ts:100` `supply.write` | A C X | – | – |
| `/hotels` (views `grid`, `table`) | `app/(staff)/hotels/page.tsx` | Hotels grid/table with hotel drawer (`?new=1` add). | `rbac.ts:105` `supply.read` | A S C F X | Hotels | – |
| `/services` | `app/(staff)/services/page.tsx` | Services (activities) list, add-service drawer. | `rbac.ts:106` `supply.read` | A S C F X | Services | – |
| `/services/[id]` | `app/(staff)/services/[id]/page.tsx` | Service detail, edit drawer, deactivate dialog; CIS content read-only. | `rbac.ts:107` `supply.read` | A S C F X | – | – |
| `/stop-sales` | `app/(staff)/stop-sales/page.tsx` | Stop-sales waiting for a second person, across suppliers; decisions need `stop_sale.approve`. | `rbac.ts:127` `supply.read` | A S C F X | Stop-sales | – |
| `/add-ons` | `app/(staff)/add-ons/page.tsx` | Add-on offers per place and day: drafts, second-person publish, expiring contracts. | `rbac.ts:129` `addon.read` | A S C CC F (not X) | Add-ons | – |

### Pricing

| Route | File | Purpose | Rule | Roles | Nav | 1st |
|---|---|---|---|---|---|---|
| `/pricing/rules` | `app/(staff)/pricing/rules/page.tsx` | Pricing rules & FX with maker-checker. | `rbac.ts:108` `pricing.write` | A C X | Pricing rules & FX | – |
| `/pricing/agency-tiers` (tabs `tiers`, `cards`, `agencies`) | `app/(staff)/pricing/agency-tiers/page.tsx` | Agency tiers and rate cards; approvals `pricing.approve`. | `rbac.ts:110` `pricing.read` | A S C F X | Agency tiers | yes (`03`) |
| `/pricing/agency-tiers/tariff?partner=&currency=USD` | `app/(staff)/pricing/agency-tiers/tariff/page.tsx` | One agency's tariff, printable, CSV. | `rbac.ts:112` `pricing.read` | A S C F X | – | – |
| `/pricing/agency-tiers/commercial?partner=` | `app/(staff)/pricing/agency-tiers/commercial/page.tsx` (origin/main only) | One agency's Commercial panel: tier, rate cards, assortment rules (maker-checker), preview of what the agency sees. | `rbac.ts:115` `pricing.read` (#359) | A S C F X | – | – (was F1) |
| `/pricing/readiness` | `app/(staff)/pricing/readiness/page.tsx` | Which trip plans price and why the others do not. | `rbac.ts:117` `pricing.read` | A S C F X | Price readiness | – |
| `/pricing/workbench` (tabs incl. `components`, `versions`) | `app/(staff)/pricing/workbench/page.tsx` | Price setup: per-tour checks + next step, suggested hotels/services, bulk workbook import, versions drawer. | `rbac.ts:119` `pricing.read` | A S C F X | Price setup | yes (`02`, `08`) |
| `/pricing/policy` | `app/(staff)/pricing/policy/page.tsx` | Pricing policy parameters (quote validity, group size, surcharges, deposits), maker-checker. | `rbac.ts:121` `pricing_policy.read` | A S C F (not X) | Pricing policy | – |
| `/pricing/seasons` | `app/(staff)/pricing/seasons/page.tsx` | Season calendars per destination/contract, ranges and stop-sale ranges, maker-checker. | `rbac.ts:124` `pricing.read` | A S C F X | Seasons | – |
| `/pricing/holiday-events` | `app/(staff)/pricing/holiday-events/page.tsx` | Holidays per country/year as data, maker-checker. | `rbac.ts:125` `pricing.read` | A S C F X | Holiday events | – |

### Catalog (from CIS)

| Route | File | Purpose | Rule | Roles | Nav | 1st |
|---|---|---|---|---|---|---|
| `/catalog/trip-plans` | `app/(staff)/catalog/trip-plans/page.tsx` | Trip plan list: live join of CIS catalog + Booking state (bk-009). | `rbac.ts:132` `catalog.read` | A S C CC F X | Trip Plans | – |
| `/catalog/trip-plans/[sourceId]` | `app/(staff)/catalog/trip-plans/[sourceId]/page.tsx` | Trip plan detail; CIS content read-only + "Edit in CIS". | `rbac.ts:132` | A S C CC F X | – | – |
| `/catalog/trip-plans/[sourceId]/commercial` | `app/(staff)/catalog/trip-plans/[sourceId]/commercial/page.tsx` | Same page with the commercial drawer open. | `rbac.ts:131` `trip_plan.write` | A C X | – | – |
| `/catalog/destinations` | `app/(staff)/catalog/destinations/page.tsx` | Destinations: CIS places + Booking state, profile drawer. | `rbac.ts:132` | A S C CC F X | Destinations | – |
| `/catalog/countries` | `app/(staff)/catalog/countries/page.tsx` | Countries grid: CIS places and tours + Booking state. | `rbac.ts:132` | A S C CC F X | Countries | – |
| `/catalog/countries/[iso]` | `app/(staff)/catalog/countries/[iso]/page.tsx` | Country detail (ISO alpha-2). | `rbac.ts:132` | A S C CC F X | – | – |

Total: 46 staff-facing pages + `/login` = **47 user-facing routes**; `/kit-gallery` is CI-only.

## Inventory-level findings (new evidence, not in the first pass)

| # | Finding | Evidence | Covered by |
|---|---|---|---|
| I1 | F1 (Commercial panel denied to everyone) is fixed on `origin/main`; the local checkout still lacks it. The live check must confirm Dev runs ≥ `5d995453` and the panel opens for A. | `git log origin/main -- frontend/lib/rbac.ts` → `5d995453 fix: add the page rule for the agency Commercial panel (#359)`; `rbac.ts:113-115` | first-pass F1 (status update) |
| I2 | Dangling page rule `/cases/new` with no page file: an allowed role typing it gets a Next 404, not the shell's "no access" state; the Figma matrix still maps a frame to `/cases/new`. | `rbac.ts:86`; no `app/(staff)/cases/new/page.tsx` in `git ls-tree origin/main`; `docs/figma-coverage.md` row for `/cases/new` | partly first-pass F13 (stale Figma matrix); rule itself is new |
| I3 | Two pages both called "Commercial" with different meanings: per trip plan (`/catalog/trip-plans/[id]/commercial`, `trip_plan.write`) and per agency (`/pricing/agency-tiers/commercial`, `pricing.read`); neither has a nav entry. Check titles/breadcrumbs say which one the user is on. | `rbac.ts:115`, `rbac.ts:131`; `commercial/page.tsx` metadata title "Agency commercial terms" | new |
| I4 | One route, two nav entries in group "B2B" (Partners = `?tab=agencies`, Settlement = the rest) while the file header calls it Operations → Agency billing. | `nav.tsx:76-87`; `agency-billing/page.tsx:1` | new (adds to first-pass F2 nav) |
| I5 | Finance can open a departure manifest (`ops.read`) but not the desk or board that link to it (`b2b_desk.read`). | `rbac.ts:144-148`; fixture `finance` has `ops.read`, no `b2b_desk.read` | new |
| I6 | Sales and finance see 11 of the 12 "Supply" entries, almost all read-only for them; the group is the longest in the sidebar for roles that do not work it. | computed nav counts above; fixture `sales`/`finance` lack `supply.write`, `pricing.write` | extends first-pass F2 (nav overload) with per-role numbers |
| I7 | Rate sheet review is a registered placeholder page ("Coming in wave 2") reachable by A/C/X by URL. | `suppliers/rate-sheets/[id]/page.tsx:1-2` | new; check it is not linked from the supplier pages |
| I8 | The Figma coverage matrix still names retired routes (`/customers`, `/customers/[id]`, `/billing/invoices/[number]`, `/billing/payments/[ref]`) for 12 frames. | `docs/figma-coverage.md` (origin/main) route counts: customers 5 + 3, billing/invoices 3, billing/payments 1 | first-pass F13 (count is new) |

## Audit batches (page-by-page pass)

Sign-in: `node tools/uat/lib/signin.cjs booking` (identity `e2e-booking@…`, role booking-admin, codes under
`inbound/`; `tools/uat/lib/signin.cjs:13,72`). Admin opens every page, so one identity covers all batches; role
variants (S, C, CC, F) are reviewed from the computed matrix and `useCan` gates in code, since "view as" writes a log
row. The A10e writers (`booking-staff`/`-maker`/`-checker`) are not needed for a read-only pass. Per page: 1440 light
+ dark, 390 light, axe-core, empty/error/loading states from code, write flows stopped at the confirm step.

| Batch | Area | Pages (count) | Focus beyond the first pass |
|---|---|---|---|
| **B1** | Shell, overview, personal, admin | `/login`, `/`, `/notifications`, `/settings` (3 tabs), `/staff`, `/staff/[cisUserId]`, `/roles`, `/audit-log` (8) | Sidebar/topbar/palette/bottom nav once; login pinned light vs app theme; notifications empty and keyset paging; settings 3 tabs; role editor checkbox grid accessibility; staff detail tabs. |
| **B2** | Sales: trip cases and proposals | `/cases`, `/cases/[code]` (5 tabs), `/cases/[code]/proposals/[n]`, `/cases/[code]/proposals/[n]/preview`, `/proposals`, `/pricing/calculator` (6) | Builder drag handles and keyboard use; preview vs builder consistency; proposals row actions; calculator live recalculation feedback; USD display. |
| **B3** | B2B and operations | `/agency-billing` (4 tabs), `/agency-billing/invoices/[ref]`, `/b2b-desk` (3 tabs), `/b2b-desk/manifest/[id]`, `/departures` (calendar + table), `/trip-checks`, `/finance` (3 tabs), `/billing` (8) | Maker-checker clarity (who may approve); money in USD; print view of manifest; calendar keyboard/ARIA; I4, I5. |
| **B4** | Supply | `/suppliers`, `/suppliers/new`, `/suppliers/[id]` (5 tabs), `/suppliers/[id]/edit`, `/suppliers/rate-sheets/[id]`, `/hotels` (grid + table), `/services`, `/services/[id]`, `/stop-sales`, `/add-ons` (10) | Form layout, validation and labels (new/edit supplier, bank fields); "From CIS" read-only pattern; deactivate dialogs; placeholder page I7. |
| **B5** | Pricing | `/pricing/rules`, `/pricing/agency-tiers` (3 tabs), `/pricing/agency-tiers/tariff`, `/pricing/agency-tiers/commercial`, `/pricing/readiness`, `/pricing/workbench`, `/pricing/policy`, `/pricing/seasons`, `/pricing/holiday-events` (9) | Commercial panel live (I1, I3); thresholds editable in admin (policy, seasons) vs hard-coded; tariff print + CSV USD; maker-checker banners consistent across 5 pages. |
| **B6** | Catalog (from CIS) | `/catalog/trip-plans`, `/catalog/trip-plans/[sourceId]`, `/catalog/trip-plans/[sourceId]/commercial`, `/catalog/destinations`, `/catalog/countries`, `/catalog/countries/[iso]` (6) | "From CIS / Edit in CIS" consistency; drawer vs page for commercial (I3); content_creator view; no internal quality scores shown. |

Batches cover 47 routes (8 + 6 + 8 + 10 + 9 + 6); `/kit-gallery` is excluded (404 when deployed).
