---
id: OPS-08-s300-uiux-full-booking-admin-b4
title: "S300 full UI/UX audit: AA-Booking staff admin, batch B4 (Supply)"
description: "Page-by-page audit of the ten Supply pages of the AA-Booking staff admin (suppliers list, add, detail with five tabs, edit, rate sheet placeholder, hotels, services, service detail, stop-sales, add-ons), live on Dev with axe, scores and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-full-inventory-booking-admin, OPS-08-s300-uiux-booking-admin, OPS-08-s300-uiux-full-booking-admin-b3]
---

# AA-Booking staff admin, batch B4: Supply (S300 full pass)

Agent: Claude Code, read-only advisory lane. Nothing was pushed, merged, deployed or written to Dev: every page was
opened with GET requests only, and the capture script aborted any non-GET call to the Booking BFF
(`/api/booking`, `/api/view-as`); the blocked-writes log is empty. No form was submitted. The add-supplier form was
taken to its validation state with an empty Save (client-side validation only, nothing was sent). Drawers were opened
and closed without saving. Import Check (a dry run) was not pressed either.

## How the evidence was taken

- **Live host** <https://booking.lumiguides.it.com> (Dev), 01/12/2026 ~09:20-09:35 Vietnam time. Signed in as the E2E
  Booking staff identity (role `admin`), through the company managed login with the e-mail code read from the E2E
  mailbox under the MFA admin profile (same flow as `tools/uat/lib/signin.cjs` `staffLogin`, own state file; the code
  was never printed).
- **Source:** AA-Booking `5d995453` (the `origin/main` named by the task; `origin/main` has since moved to `77637f6b`,
  which changes only `frontend/package-lock.json`). Exported with `git archive` into the lane scratch; the local
  checkout (`a6c0a6b4`) was not used. Paths below are under `apps/AA-Booking/frontend/`, and `(staff)` means
  `app/(staff)`.
- **Captures:** 42 (1440 light for every page, tab, drawer and state; 390 light for the eight main pages; 1440 dark for
  `/suppliers/[id]`). Playwright Chromium, locale en-US, time zone Asia/Ho_Chi_Minh. Kept (WebP, 7-167 KB each):
  `../shots/booking-admin/b4-*.webp` (32 files).
- **axe-core** (the version in `apps/AA-Booking/frontend/node_modules`; tags WCAG 2.0/2.1/2.2 A+AA + best practice) on
  every capture: [`booking-admin--b4-supply.axe.json`](booking-admin--b4-supply.axe.json).
- **Records used:** supplier `SUP-000018` (hotel DMC, 4 contracts, 4 supplier bookings on `TC-000040`, no bank
  account, no bills); hotel `HTL-000007` (two selling suppliers); service `SVC-000015`; the 5 live add-ons. Dev holds
  15 suppliers, 8 hotels, 17 services, 0 stop-sales waiting, 5 add-ons.
- **Roles** come from the inventory (`lib/rbac.ts:99-129` x `lib/rbac.permissions.fixture.json`). Only `admin` was
  driven live, because a view-as session writes audit rows.

Not checked: every write (save supplier, deactivate or activate, new contract, rate entry, bank account change, import
Check or Import, publish, reopen or retire an add-on, approve or reject a stop-sale); the edit and deactivate dialogs
of a service; a populated stop-sales queue (Dev has none waiting); the supplier row menu (the click focused the
trigger without opening it, see `b4-suppliers-rowmenu-1440-light.webp`).

Dev record names carry issue keys ("SYNTHETIC S289 AA-1151 …"). That is seeded test data, not UI copy, so it is not
scored here. The system-level guard is first-pass Q2.

### Coverage marks used below

- **AA-1199** = kit accessibility quick wins (first-pass Q3-Q8, Q11, Q14, Q15).
- **AA-1200** = planner search, issue IDs in Jobs, copy Q9/Q10.
- **AA-1201** = type/spacing tokens + lint + axe/Web Vitals in CI (first-pass M1, M15).
- **first-pass Qn / Mn / Fn, no Linear issue** = in `../../README.md` or `../../audit/booking-admin.md` but not in the
  three issues above.
- **new** = not in the first pass, in the earlier batch files, or in those issues.

## axe summary (batch)

| Rule | Impact | Captures hit | Where | Coverage |
|---|---|---|---|---|
| `color-contrast` | serious | 28 of 42 (7 nodes per 1440 shell capture; the 390 layout hides the sidebar) | sidebar group headers, 9.5 px `#6E7681` on `#1F2933`, **3.21:1** | first-pass F2 / Q4 → **AA-1199** |
| `target-size` | serious | 28 (the same captures) | the expanded sidebar group toggle, 22.3 px tall | B3 "new", same component as Q4 → fix inside **AA-1199** |
| `aria-prohibited-attr` | serious | 5 of 6 hotel captures (3-5 nodes; not the empty search) | the star rating is a `<span aria-label="4 stars">` with no role (`(staff)/_parts/supply.tsx:33-43`) | **new** |
| `document-title`, `html-has-lang` | serious | `rate-sheet@1440`, `@390` | the bare Next.js error page (`#__next_error__`) behind a 500 | **new** (bug, page 5) |
| `landmark-one-main`, `region` | moderate | same two | same error page | **new** (page 5) |
| `page-has-heading-one` | moderate | `supplier-404` | "Supplier not found" is an `EmptyState` title, not an `h1` | extends Q6 → **AA-1199** |
| `heading-order` | moderate | `hotels-drawer@1440`, `@390` | drawer section headers are local `h3` kickers (`hotels/_parts/HotelDrawer.tsx:93`, `HotelSuppliers.tsx:42`) | **new** (B3 found the same in the bill drawer) |
| `empty-table-header` | minor | `add-ons@1440`, `add-ons-import` | action column `header: ""` (`add-ons/_parts/AddonsView.tsx:182`); `stop-sales/_parts/StopSalesView.tsx:154` will hit it too once a row exists | B3 P5, **new** (no Linear issue) |

Console: one error on every page, the Google Fonts request blocked by the CSP (first-pass Q15 → **AA-1199**). No
horizontal overflow at 390 on any page. Failed requests other than deliberate 404s: **500** on
`/suppliers/rate-sheets/any` (page 5), and **422** on `GET /api/booking/suppliers?category=activity&status=active&limit=200`
when the add-on import drawer opens (page 10). Both are real bugs.

What axe cannot see, all **new**: the add-on import supplier list is empty because that request fails, and the drawer
shows no error (page 10). Published add-ons can be unpublished or retired with one click, without a confirm. The
add-supplier form puts its only desktop Save button at the top and its error summary at the bottom.

## Scores (1-5 per page)

Columns: Hi hierarchy · De density/scannability · IA wayfinding · Fo forms · Ta tables · St states · A11y · Re
responsiveness · Co copy · Ki kit consistency. "–" = not applicable.

| Page | Hi | De | IA | Fo | Ta | St | A11y | Re | Co | Ki | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/suppliers` | 3 | 3 | 3 | – | 3 | 4 | 3 | 2 | 4 | 3 | **3.1** |
| `/suppliers/new` | 3 | 3 | 3 | 3 | – | 3 | 3 | 3 | 4 | 2 | **3.0** |
| `/suppliers/[id]` | 3 | 2 | 3 | – | 3 | 3 | 3 | 2 | 3 | 2 | **2.7** |
| `/suppliers/[id]/edit` | 3 | 3 | 3 | 3 | – | 3 | 3 | 3 | 3 | 2 | **2.9** |
| `/suppliers/rate-sheets/[id]` | 1 | – | 1 | – | – | 1 | 1 | 2 | 2 | 1 | **1.3** |
| `/hotels` | 3 | 2 | 3 | 3 | 3 | 4 | 2 | 2 | 4 | 3 | **2.9** |
| `/services` | 3 | 3 | 3 | 4 | 3 | 4 | 3 | 2 | 4 | 4 | **3.3** |
| `/services/[id]` | 3 | 3 | 4 | – | 3 | 4 | 3 | 3 | 4 | 3 | **3.3** |
| `/stop-sales` | 3 | 4 | 2 | 3 | 3 | 4 | 3 | 4 | 4 | 3 | **3.3** |
| `/add-ons` | 3 | 3 | 3 | 2 | 2 | 2 | 3 | 3 | 3 | 2 | **2.6** |

Batch mean **2.8**. Without the broken placeholder route the other nine pages average **3.0**, level with B3.

What is good: every list uses the kit DataTable with URL filters, CSV, saved columns and a filtered-empty state that
says how to recover ("No suppliers match / Change the search or the filters…",
suppliers-empty (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-suppliers-1440-light.webp`) state in the axe file). Every page explains
its rule in one line (maker-checker and "From CIS" ownership are named). The CIS read-only boundary is visible: a
`FROM CIS` tag and "Edit in CIS ↗" on hotels and services (service (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-service-detail-1440-light.webp`)).
The expiry window for "Contracts ending soon" comes from Pricing > Policy (`suppliers/_parts/ExpiringContracts.tsx:3-4`),
so the threshold-in-settings rule holds. Dark mode holds
(supplier dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-detail-1440-dark.webp`)).

What pulls the batch down: **two broken paths** (the rate sheet route returns a 500, and the add-on import cannot
list suppliers). **One-click unpublish** on add-ons. **Record pages stuffed into drawers** (the hotel drawer is 2,178 px
with three inline forms). **Detail pages that grow without bound** (supplier activity feed). And **four import
drawers that do the same job in two different ways**.

---

## 1. `/suppliers` — Supplier list

Roles A S C F X (`supply.read`, `rbac.ts:103`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-suppliers-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-suppliers-390-light.webp`),
import pack drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-suppliers-pack-drawer-1440-light.webp`). axe: shell only (8 serious
nodes → AA-1199).

**Top issues**

1. **The header puts configuration and bulk import in front of the daily job** — medium, **new**. Three equal
   header buttons in tracked capitals: "PROFILE CHOICES" (an admin editor for contact roles and payment-term lists,
   `suppliers/_parts/SupplierProfileChoices.tsx:2-6`), "IMPORT SUPPLIER PACK", "ADD SUPPLIER"
   (`SuppliersListView.tsx:251-275`; 1440 shot). Profile choices are settings, edited rarely, so they belong under
   Admin → Settings (the same place as other editable choices), or in an overflow menu. The capitals are first-pass
   Q11 → **AA-1199**.
2. **The KPI tiles are not filters, and the queue that matters is missing** — medium, extends first-pass F7 (no
   Linear issue). Total / Active / Inactive / Ending within 60 days are plain numbers (`SuppliersListView.tsx:93-95`).
   There is no tile for "Pending approval", the state that needs a second person (it is in the Status filter). Make
   the tiles links that set `?status=` / `?contracts=ending`, and replace "Total" with "Waiting for activation".
3. **The name column truncates while the categories column takes two rows of chips** — medium, first-pass F8/Q13
   (no Linear issue). "SYNTHETIC S267 Lumen Rid…", "SYNTHETIC S290 AA-1149 h…" (1440 shot) next to the chips
   "Hotel / Guide / Transport" (`SuppliersListView.tsx:198`). The Contact column is "—" on 14 of 15 rows.
4. **"Contracts ending soon" repeats the fourth tile** — low, **new**. The same single contract is shown as a tile
   ("1 / Renew or plan new terms") and as a full section card under it (1440 shot). Keep one: the tile links to
   `?contracts=ending`, which already scrolls to and opens the section (`ExpiringContracts.tsx:24-25`, `:38-40`).
5. **Phone: 5,324 CSS px for 15 suppliers** (390 shot), four tiles stacked before the list. First-pass F9/M4 (no
   Linear issue).
6. **The import drawer uses a native file input** ("Choose File No file chosen", pack-drawer shot) and puts Check and
   Import in the footer. The add-on import drawer puts Check in the body instead; see the batch patterns, P3.

**Redesign idea.** Make the list a **supplier work queue**. The top strip holds three filter chips with counts:
waiting for activation, contracts ending ≤ N days (N from Pricing > Policy), no bank account. The table shows the
name in full on line 1, with code · city · contact on line 2. Category chips collapse to "Hotel +2". A health column
shows the contract in force until a date, or "none". "Add supplier" is the only primary button. "Import supplier
pack" sits beside it as secondary. Profile choices move to Admin → Settings.

## 2. `/suppliers/new` — Add supplier form

Roles A C X (`supply.write`, `rbac.ts:99`). Shots: 1440 after empty Save (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-new-invalid-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-new-390-light.webp`). axe: shell only.

**Top issues**

1. **On desktop the only Save button is at the top of a 2,000 px form, and the error summary is at the bottom** —
   high, **new**. The header band with Cancel / SAVE SUPPLIER scrolls away; it is not sticky
   (`suppliers/_parts/SupplierForm.tsx:145-160`). The bottom Save exists only below `sm` (`:290`, `sm:hidden`). After
   an empty Save, the red "Some fields need attention…" alert renders after the Location section (`:274-287`), out of
   view, and focus does not move to the first invalid field (`submit()` only sets `tried`, `:123-127`). On the
   invalid shot, the user who pressed Save at the top sees only the two inline errors in Basic information. Fix in
   the kit, once: a form page frame with a sticky action bar (top on desktop, bottom on phone), and an error summary
   at the top that links to each field and receives focus. This is first-pass M7 (form hook: validate, focus first
   error), which has no Linear issue.
2. **The categories error is not tied to its group** — medium, **new**. The chips are `role="checkbox"` inside a
   `fieldset` with a legend (`:178-195`), but "Pick at least one category." is a sibling `span` with no
   `aria-describedby` / `aria-invalid` on the group (`:194-198`). A screen reader hears the legend, not the error.
3. **Due days and Terms note look broken** — medium, **new**. They render greyed out (invalid shot, Legal and
   payment) because they are `disabled={!terms.basis}` (`suppliers/_parts/SupplierLegalTerms.tsx:178-192`), with no
   hint that a payment basis comes first. Hide them until a basis is chosen, or add the hint "Pick a payment basis
   first".
4. **The page header is hand-built** — low, **new**. A local back link, `h1`, a Cancel text link and Save
   (`SupplierForm.tsx:145-160`) instead of the kit `PageFrame` header. The edit page shares it (page 4).

**Redesign idea.** A **two-column form page**. The left column is a short section index (Basic, Contact, Legal and
payment, Location), and each section shows ✓ when complete. The right column holds the sections. A sticky footer bar
holds "Cancel" and "Save supplier", plus a counter ("2 fields need attention", which jumps to the first). Website and
internal notes fold into "More details". Legal and payment reveals its terms fields only after a payment basis is
chosen.

## 3. `/suppliers/[id]` — Supplier detail (tabs Profile / Contracts / Rates / Bookings / Bills / Bank accounts)

Roles A S C F X (`rbac.ts:104`). Shots: profile 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-detail-1440-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-detail-1440-dark.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-detail-390-light.webp`),
contracts (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-contracts-1440-light.webp`), rates (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-rates-1440-light.webp`),
bookings (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-bookings-1440-light.webp`), bills (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-bills-1440-light.webp`),
bank (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-bank-1440-light.webp`), not found (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-404-1440-light.webp`).
axe: shell only; `page-has-heading-one` on the not-found state.

**Top issues**

1. **Recent activity has no limit and repeats the supplier on every line** — medium, **new**. The Profile tab is
   3,167 px at 1440 and 4,726 px at 390. The page renders every entry the API sends, with no "Show more"
   (`SupplierDetailView.tsx:222-245`). Each entry repeats "SUP-000018 · SYNTHETIC S290 hotel rates (live check, not
   real)" although the page is about that supplier (1440 shot, right column). Show the last 5 entries with "Open in
   audit log" (filtered to the supplier). Drop the supplier name and code from the entry and keep only the contract or
   rate label.
2. **Header actions in two styles** — low. "Edit profile" is a hand-styled `Link` in mixed case
   (`SupplierDetailView.tsx:94-99`, raw `px-4 py-2 text-[13px]`), next to the kit Button "DEACTIVATE" in capitals.
   The service detail uses a kit Button "EDIT SERVICE" (`services/_parts/ServiceDetailView.tsx:87-88`), so sibling
   pages differ. The capitals are Q11 → **AA-1199**. The root cause is **new**: the kit has no anchor that looks like
   a Button, so pages hand-roll one. Add `ButtonLink` (Next `Link` + Button styles) to the CIS canonical
   `_kit/core/Buttons.tsx` and sync it.
3. **Tabs out of view on the phone, and tabs that load full table chrome for nothing** — medium. At 390 the tab row
   ends at "Bills" and "Bank accounts" is off screen with no cue (390 shot): first-pass M3 (kit `Tabs` "More"), no
   Linear issue. The Bills tab shows search + 3 filters + Columns + CSV above "No supplier bill matches" (bills shot).
   The Contracts and Rates tabs show "Columns" and a pager for 4 and 2 rows: first-pass Q13, no Linear issue.
4. **Empty states in two styles** — low, **new**. Bank accounts says "No bank account on file." as a plain line
   (`suppliers/_parts/SupplierBankTab.tsx:87`; bank shot), while Bills and Rates inventory use the kit `EmptyState`
   with an icon and a next step (bills and rates shots). An active supplier with no bank account cannot be paid. That
   deserves a warning callout ("Payouts are blocked until a bank account is approved"), not a muted line.
5. **Bookings repeat the trip case** — low, **new**. Four rows show `TC-000040` and differ only by night (bookings
   shot; `SupplierBookingsTab.tsx:38-40`). Group by trip case (B3 pattern P4, kit DataTable `groupBy`).
6. **The profile is mostly "—"** — low, **new**. Street, state, postal code, legal entity, tax code, payment terms,
   contacts by role, contact, job title, e-mail and phone are all "—" in four cards (1440 shot; 390 shot spends five
   screens on them). Show filled facts, and replace the empty ones with one "Missing for payouts and contracts: legal
   entity, tax code, payment terms · Complete profile" callout.
7. The inactive and pending banners are local `div role="status"` (`SupplierDetailView.tsx:105-114`) rather than a
   kit callout. The not-found state has no `h1` (not-found shot; extends Q6 → **AA-1199**).

**Redesign idea.** A **supplier 360**. Under the header sits a four-cell readiness strip: contract in force (until a
date) · rates in force (count) · bank account (approved / missing) · open bookings to request. Each cell is a link to
its tab. Profile becomes a single compact fact sheet with a "missing" callout. Activity is a five-line timeline on
the side with a link to the audit log. The tabs are Contracts & rates (merged: contract list on the left, the
selected contract's rates on the right), Bookings (grouped by trip case), Bills, and Bank. On the phone, the tabs
collapse into a "More" menu.

## 4. `/suppliers/[id]/edit` — Edit supplier form

Roles A C X (`supply.write`, `rbac.ts:101`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-supplier-edit-1440-light.webp`);
390 capture in the axe file (2,787 px, no overflow). axe: shell only.

**Top issues**

1. **Same form, same problems as page 2** (top-only Save, bottom error summary, no focus to the first error,
   unexplained disabled terms fields): `SupplierForm.tsx` serves both pages.
2. **The title is "Edit" + the full supplier name** — low, **new**. The `h1` reads "Edit SYNTHETIC S290 AA-1149 hotel
   DMC (live check, not real)" and truncates in the header band (`SupplierForm.tsx:129`, `:150`; 1440 shot). Use
   "Edit supplier" as the `h1` and put the name and code in the breadcrumb or a sub-line.
3. **The bank account is not on the edit form** (it has its own tab and approval flow). That is correct, but the form
   does not say so. One line under Legal and payment ("Bank accounts are changed on the Bank accounts tab and need a
   second person") would stop people searching for it. **new**, low.
4. **No unsaved-changes guard is visible** — not verified (no write was attempted). The drawers use `dirty`
   (`FormDrawer`), and the page form shows no equivalent in `SupplierForm.tsx`. Check it before closing the item.

**Redesign idea.** The same form page as page 2, plus a "Changed fields" summary in the sticky bar ("3 changes ·
Review"). Show it before Save, because supplier facts feed contracts and payouts.

## 5. `/suppliers/rate-sheets/[id]` — Rate sheet review placeholder

Roles A C X (`supply.write`, `rbac.ts:100`). Shots: 500 page (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-rate-sheet-500-1440-light.webp`).
axe: `document-title`, `html-has-lang` (serious); `landmark-one-main`, `region` (moderate).

**Top issues**

1. **The route returns HTTP 500 for any id** — high, **new** (inventory I7 expected a "Coming in wave 2" frame).
   `page.tsx` is a server component (it exports `metadata` and has no `"use client"`), but it calls the client hook
   `useT` (`(staff)/suppliers/rate-sheets/[id]/page.tsx:4-12`; `ui/core/useI18n.ts:2`, `:53`). The server render
   throws, and Next serves its bare error page outside the shell: "This page couldn't load … ERROR 4276528553", no
   `lang`, no `<title>` (500 shot). It is the **only** `page.tsx` in the app that calls `useT` without `"use client"`
   (scan of every `app/**/page.tsx`).
2. **The placeholder is obsolete.** Rate sheet import now exists as a drawer with Check, review and Import as draft
   (`suppliers/_parts/RateSheetDrawer.tsx`, `RateReview.tsx`; "IMPORT RATE SHEET" on the Contracts tab, contracts
   shot), and nothing links to this route (no `rate-sheets/` href in `app/`, `ui/` or `lib/`).
3. **The bare `/suppliers/rate-sheets`** falls through to the supplier detail route and says "Supplier not found"
   (it treats "rate-sheets" as a supplier code; `404 GET /api/booking/suppliers/rate-sheets` in the axe file).
   Harmless, but it shows the route segment is a trap.
4. **A crash outside the shell has no lang, title or way back** — medium, **new**. The app has no styled global error
   page. Kit `RouteError` from first-pass Q8 → **AA-1199** should also cover `global-error.tsx`, with `<html lang>`,
   a title and a link to the dashboard.

**Redesign idea.** **Delete the route** and its page rule (`rbac.ts:100`), and redirect
`/suppliers/rate-sheets/*` to `/suppliers`. The review the placeholder promised already lives in the rate sheet drawer.
If a full-page review is still wanted for big sheets, build it as a step of that drawer flow ("Open full review"),
not as a separate wave-2 frame. Guards: a unit test that fails when a `page.tsx` without `"use client"` imports
`useT` / `useLang` / `useFormat`, and a CI smoke that GETs every registered static and sample dynamic route and fails
on a 5xx.

## 6. `/hotels` — Hotels (grid / table, hotel drawer, add)

Roles A S C F X (`supply.read`, `rbac.ts:105`). Shots: grid 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-hotels-grid-1440-light.webp`),
table (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-hotels-table-1440-light.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-hotels-390-light.webp`),
drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-hotel-drawer-1440-light.webp`). axe: shell + `aria-prohibited-attr` (3-5 nodes, also at 390) +
`heading-order` in the drawer.

**Top issues**

1. **The hotel "drawer" is a full record page** — high, **new**. 880 px wide (`hotels/_parts/HotelDrawer.tsx:36`),
   2,178 px tall at 1440. It holds Facts (12 fields, 10 of them "—"), Customer content, Supplier photos, Room types,
   Suppliers that sell this hotel (with **three inline forms**: link a supplier, map supplier room names, confirm
   facts), a 6-column Net rates table squeezed until every cell truncates ("SYNTHETIC Delux…", "SYNTHETIC S…"), and
   Recent activity (drawer shot). Buttons in one panel come in four looks: "Edit" sm, filled "Add photo", "LINK
   SUPPLIER" capitals, "CONFIRM THE FACTS TODAY" capitals. Every other supply record (supplier, service) has a page.
   Hotels should too: `/hotels/[code]` with tabs. Keep the drawer as a quick look (facts, photos, rates in force,
   "Open hotel").
2. **The star rating fails ARIA** — medium, **new**. `<span aria-label="4 stars" title="4 stars">` has no role, so
   the label is prohibited and ignored (`(staff)/_parts/supply.tsx:33-43`; axe, all hotel captures). Add `role="img"`.
   The same `Stars` serves the grid, the table and the drawer.
3. **The grid is the default view while 7 of 8 hotels have no photo** — medium, **new**. Each card spends a
   218 px 16:10 "NO PHOTO" tile (`HotelsView.tsx:348-352`; grid shot), so 8 hotels fill 1,545 px at 1440 and
   3,691 px at 390 (390 shot). Unrated hotels show "—" in the stars slot, which pushes the supplier name to the right
   edge (grid shot, first card). Default to the table until a hotel has a photo, or remember the last view per user,
   and draw no-photo cards as compact rows.
4. **The grid has its own pager** — low, **new**. The local `GridPager` (`HotelsView.tsx:438-466`) says
   "25 per page · 1 / 1" while every kit table says "25 / page · Page 1 / 1" (grid vs table shot). Use the kit pager
   in both views.
5. **Active hotels with no rate in force carry no signal** — medium, **new**. "1 room type · 0 rates in force" on an
   Active hotel (`HTL-000005`, grid shot) looks the same as a priced one. Show a warning pill ("Not sellable: no rate
   in force"), consistent with Price readiness.
6. Drawer section headings are local `h3` kickers (`HotelDrawer.tsx:93`, `HotelSuppliers.tsx:42`) that break heading
   order (axe). Use the kit `Section`.

**Redesign idea.** **Hotels as a table first, hotel as a page.** The list is the kit table: name and code, place, stars,
selling suppliers (count + preferred), rates in force, sellable yes/no, and photos as a small count. A grid toggle
stays for photo review. `/hotels/[code]` has a header with status, stars, place (From CIS) and the preferred supplier,
plus tabs: Facts & content · Rooms & rates (rates grouped by room type, with the supplier columns side by side for
comparison) · Suppliers & name mapping (the three inline forms become explicit "Link supplier" and "Map names"
drawers) · Photos · Activity.

## 7. `/services` — Services list with add drawer

Roles A S C F X (`supply.read`, `rbac.ts:106`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-services-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-services-390-light.webp`), add drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-services-add-drawer-1440-light.webp`).
axe: shell only.

**Top issues**

1. **The supplier column is unreadable** — medium, first-pass F8/Q13 (no Linear issue). Every cell is "SYNTHETIC
   S289 …" / "SYNTHETIC S280 …" (1440 shot), so you cannot tell which supplier sells a service. "Max pax" is "—" on
   15 of 17 rows. Give supplier a minimum width (or put it on line 2 under the title) and hide all-empty columns by
   default.
2. **Active services with 0 rates look sellable** — medium, **new** (same as hotels item 5). `SVC-000005` is Active
   with Rates 0 (1440 shot). Show a "No rate in force" warning in the Rates cell.
3. **Phone: 6,337 CSS px for 17 services**, the longest page of the batch (390 shot): first-pass M4 (no Linear issue).
4. **The add drawer is good** (add drawer shot). Labels, required marks and hints are in place. The "Customer text
   FROM CIS" note says up front what Booking does not own. The supplier picker filters to active suppliers of the
   matching category. Two small points: "Country" shows "—" as its empty option where every other select says "Not
   set" or "All countries", and "CIS catalog reference" asks staff to paste an internal id ("the CIS component or tour
   id"). Make it a CIS search picker like City / place. **new**, low.

**Redesign idea.** Keep the table but make it **supplier-aware**. Add a "Group by supplier" toggle (kit DataTable
`groupBy`, B3 P4) so contracting sees each DMC's catalogue together, each group headed by the contract in force and
its end date. Show a sellable column (rate in force today: yes / until a date / no). Filters become chips:
Type · Status · Country · "Not sellable".

## 8. `/services/[id]` — Service detail (Overview / Rates)

Roles A S C F X (`rbac.ts:107`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-service-detail-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-service-detail-390-light.webp`); rates tab in the axe file. axe: shell only.

**Top issues**

1. **Sections in two styles on one page** — low, **new**. Overview and Supplier are cards with titles, while
   "CUSTOMER CONTENT FROM CIS" and "SUPPLIER PHOTOS (0)" are tracked-capital kicker headings outside cards (1440 shot).
   They come from the shared `(staff)/_parts/SupplyContent.tsx`, which the hotel drawer also uses. Render them as kit
   `Section` cards.
2. **Header buttons in capitals** ("EDIT SERVICE", "DEACTIVATE"; `ServiceDetailView.tsx:87-88`) while the supplier
   detail says "Edit profile". Q11 → **AA-1199**, plus `ButtonLink` (page 3, item 2).
3. **The supplier link is a full-width accent paragraph** — low, **new**. "SYNTHETIC S289 AA-1151 activities DMC (live
   check, not real) SUP-000015" wraps over two lines in the side card (1440 shot). Use the kit person/entity cell
   (name + code on one line, truncate with a title).
4. **Facts that drive selling are "—" without a prompt** — low, **new**. Max group size, Duration and Inclusions are
   "—" (1440 shot). The add-on list shows "No customer text" for this service. Duration and inclusions feed the CIS
   draft, so say what is missing ("Add duration and inclusions so CIS can draft the customer text").

**Redesign idea.** A **service sheet**. The header carries status and a "Sellable until 10 Dec 2026" chip (from the
rate in force). The overview's left column shows the commercial facts, with missing ones flagged. The right column
shows the supplier (one line), the contract in force and its rates (inline; the Rates tab only when there is more
than one contract), and the CIS content status with "Edit in CIS". Activity collapses to the last three lines.

## 9. `/stop-sales` — Stop-sales waiting for a second person

Roles A S C F X (`supply.read`, `rbac.ts:127`; deciding needs `stop_sale.approve`). Shots:
1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-stop-sales-1440-light.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-stop-sales-390-light.webp`).
axe: shell only (no rows, so the empty action header did not fire).

**Top issues**

1. **The page name promises more than the page does** — medium, **new**. The nav says "Stop-sales", but the page
   lists only stop-sales **waiting for review** (`stop-sales/_parts/StopSalesView.tsx:2-7`). Stop-sales in force,
   which close dates for sale, are visible only on each contract. During a supplier incident, staff need "what is
   closed right now, across all suppliers". Either rename it in the nav ("Stop-sale approvals") or add tabs: Waiting
   for review · In force · Lifted.
2. **Full table chrome on an empty queue** — low, first-pass Q13 (no Linear issue). A "Show" select and "Columns"
   above "Nothing waits for review" (1440 shot).
3. **The action column header is empty** (`StopSalesView.tsx:154`) and will trip axe `empty-table-header` once a row
   exists. This is the kit-level fix B3 P5.
4. Reject asks for a reason in a dialog (`:72-86`, `:210`), and approve is maker-checker enforced by the API (403
   `maker_checker`, `:5-7`). That is good. It was not exercised live (no rows on Dev).

**Redesign idea.** A **closures board**. The tabs are Waiting for review (count) · In force · Lifted (last 30 days).
"In force" is a compact timeline: suppliers as rows, dates as columns, closed ranges as bars, a click opening the
contract. The waiting tab keeps today's table, with "Waits for: approval / lifting" as the first column and the
decision buttons labelled with the subject ("Approve closing 12-15 Jan").

## 10. `/add-ons` — Add-on offers

Roles A S C CC F (`addon.read`, `rbac.ts:129`; not X). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-add-ons-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-add-ons-390-light.webp`), import drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-add-ons-import-drawer-1440-light.webp`),
draft filter, empty (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b4-add-ons-draft-empty-1440-light.webp`). axe: shell + `empty-table-header`.

**Top issues**

1. **Import activities cannot pick a supplier** — high, **new** (bug). The drawer asks for
   `suppliers?category=activity&status=active&limit=200` (`add-ons/_parts/ActivityImportDrawer.tsx:82-85`), and the
   API caps `limit` at 100 (`backend/app/routers/suppliers.py:162`, `le=100`). It answers **422** (failed request in
   the axe file, `add-ons-import`). The query error is never shown, so the Supplier select holds only "Pick an AA
   supplier" (`:148-153`; import-drawer shot), and both Check and Import stay unusable with no explanation. The same
   `limit: 200` is in `finance/_parts/DeparturesTab.tsx:460` (manual-cost supplier picker, B3 page `/finance`).
   Fix: `limit: 100` with server search, through one shared supplier picker. `(staff)/_parts/supply.tsx:79` already
   has one at 100, and six other call sites each build their own `<Select>` from `suppliersApi.list`. Guards: a unit test
   that every `suppliersApi.list` limit is ≤ the API cap, and the kit `Select` should render a query error as its
   field error.
2. **One click unpublishes or retires a live add-on** — high, **new** (B3 pattern P1). "Back to draft" and "Retire" on
   a Published row call `act.mutate` directly, with no confirm and no undo (`AddonsView.tsx:206-217`). Reopening takes
   the offer off sale until a second person publishes it again. Use the kit `ConfirmDialog` with the consequence
   ("Agencies stop seeing this add-on until it is published again").
3. **The action buttons wrap into three-line circles** — medium, **new**. "Back / to / draft" is a 60 px pill on three
   lines (1440 shot), because the kit `Button` sets no `white-space: nowrap` (`ui/core/Buttons.tsx:207-230`). Fix in
   the kit (CIS canonical `_kit/core/Buttons.tsx`, sync). Put row actions in the kit `RowMenu` with one visible
   primary.
4. **The filtered-empty state says the catalogue is empty** — medium, **new**. With Status = Draft the page says "No
   add-on yet / Import a file of activities…" while 5 published add-ons exist (draft-empty shot;
   `AddonsView.tsx:258`). Use the kit pattern the supplier list already follows ("No add-ons match / Reset filters").
5. **"Published" next to a red "No customer text"** — medium, **new**. Publishing is allowed when the only missing
   item is `no_content` (`AddonsView.tsx:190`), yet the list flags it in danger red on every live row (1440 shot). The
   service drawer says the title "is for staff" and customer text comes from CIS
   (`services/_parts/ServiceFormDrawer` copy, add drawer shot). So either a published add-on without CIS text shows
   agencies a staff working title, or nothing at all. Check what the B2B catalogue renders. Then either block publish
   until CIS text exists, or show a neutral "CIS text pending" pill. That rule (tenants see content only) belongs to
   the platform, not this page.
6. **"Contracts ending soon" lists contracts of every kind** on a page about activities
   (`add-ons/_parts/AddonsView.tsx:70`; `ExpiringContracts` has no category prop, `ExpiringContracts.tsx:18-29`).
   Filter it to activity contracts here. **new**, low.
7. Status options are lower-case ("draft", "published", "retired", `AddonsView.tsx:228-231`) while the pills are
   capitalised. The Status select is 108 px wide next to a 210 px "Show" select (1440 shot). **new**, low.

**Redesign idea.** An **add-on catalogue by place**. Group the table by place (Ho Chi Minh City …), and give each row
the activity, sale days and times, lead time, price in force (USD, per person), and a readiness strip (rate ✓ · CIS
text ✓ · supplier contract until a date). Row actions go into a menu, and unpublish/retire sit behind a confirm.
"Import activities" opens a fixed import flow (pick supplier → template → file → Check → Import). The expiring
contracts panel shows only activity contracts and only when one ends within the policy window.

---

## Cross-page patterns of this batch (build once in the kit)

| # | Pattern | Pages | Where to fix | Coverage |
|---|---|---|---|---|
| P1 | Lists or pickers that ask the API for more than its cap, with the error swallowed (`limit: 200` vs `le=100`) | 10 (+ B3 `/finance`) | shared `SupplierPicker` (async search) in `(staff)/_parts/supply.tsx`; unit test on list limits; kit `Select` shows a query error | **new** |
| P2 | A server `page.tsx` calling a client hook → 500 outside the shell | 5 | unit test over `app/**/page.tsx`; a 5xx route smoke in CI; styled `global-error.tsx` | **new** (global error page extends Q8 → AA-1199) |
| P3 | Four import drawers, two flows: Check in the footer and Import gated on a passed Check (supplier pack, price setup) vs Check in the body and Import allowed without a Check (rate sheet, activities); native "Choose File" inputs (5 here, 3 more in billing / case suppliers) | 1, 3, 10 | kit `ImportFlow` (template → file drop → Check (dry run) → problems by sheet and row → Import, Import enabled only after a Check of the same file) + kit `FileDrop`; files: `SupplierPackDrawer.tsx:140-156`, `RateSheetDrawer.tsx:125-160`, `ActivityImportDrawer.tsx:122-170`, `pricing/workbench/_parts/ImportDrawer.tsx:132-143` | **new** |
| P4 | Record pages built as drawers (hotel) while sibling records have pages | 6 | `/hotels/[code]` page; drawer only as a quick look | **new** |
| P5 | Unbounded activity feeds that repeat the parent | 3, 6, 8 | kit `ActivityList` with `limit` + "Open in audit log", which drops fields equal to the page subject | **new** |
| P6 | Anchor buttons hand-styled because the kit has no `ButtonLink`; Button text wraps | 3, 8, 10 | kit `ButtonLink` + `white-space: nowrap` in `Button` (CIS canonical, synced) | **new** (case is Q11 → AA-1199) |
| P7 | Filtered-empty vs truly-empty copy chosen per page | 10 (correct on 1, 6, 7) | kit DataTable: pass `filtered` and render "No … match / Reset filters" automatically | **new** |
| P8 | "Active" records that cannot be sold (no rate in force) look the same as sellable ones | 6, 7, 8 | one `Sellable` cell / badge shared with Price readiness | **new** |
| P9 | Empty action-column headers | 9, 10 | kit DataTable visually hidden "Actions" | B3 P5, **new** |
| P10 | Arbitrary type sizes: 101 `text-[Npx]` in these five folders; 10 distinct text sizes rendered on `/suppliers` at 1440 (11, 11.5, 12, 12.5, 13, 13.5, 15, 16, 24, 28 px, measured live) | all | tokens + codemod + lint | first-pass F5/M1 → **AA-1201** |

Code-pattern scan of the five folders (`suppliers`, `hotels`, `services`, `stop-sales`, `add-ons`; 6,598 lines of
`.tsx`): raw hex 0, Tailwind palette classes 0, `window.confirm` 0, native `type="date"` 0, inline `style={{}}` 2,
`text-[Npx]` 101, native `type="file"` 3 (plus the shared photo input `_parts/SupplyContent.tsx:225`). Every list query
passes `loading` / `error` / `onRetry` to the DataTable. The swallowed error is the import drawer's supplier query
(P1).

## Figma coverage note

Every supply frame in `apps/AA-Booking/docs/figma-coverage.md` is marked built or replaced-by (lines 29-42, 53-54,
60-67, 73-86, 108-111, 127), and the live pages match. Two doc drifts, both low and **new**: the hotel drawer is listed
as `/hotels?view=[id]` (lines 76, 85), but the code and live URL use `?hotel=HTL-…` (`hotels/_parts/HotelsView.tsx:70`,
`:226`; `?view=` is now the grid/table switch, `:98`). The doc has no "addition" rows at all, so `/stop-sales` and
`/add-ons` (post-Figma screens) are not tracked as the first-pass README asks (line 124). Stale B2C rows: first-pass
Q17 (no Linear issue).

## Evidence index

- Shots: `../shots/booking-admin/b4-*.webp` (32; three added in this pass: `b4-add-ons-draft-empty-1440-light.webp`,
  `b4-supplier-bookings-1440-light.webp`, `b4-supplier-404-1440-light.webp`).
- axe, page height, overflow, console errors and failed requests per capture:
  [`booking-admin--b4-supply.axe.json`](booking-admin--b4-supply.axe.json).
- Live failures: `500 GET /suppliers/rate-sheets/any`; `422 GET /api/booking/suppliers?category=activity&status=active&limit=200`;
  deliberate 404s `SUP-999999` and the bare `/suppliers/rate-sheets`.
- Source: AA-Booking `5d995453` (`git archive`), API cap `backend/app/routers/suppliers.py:162`.
