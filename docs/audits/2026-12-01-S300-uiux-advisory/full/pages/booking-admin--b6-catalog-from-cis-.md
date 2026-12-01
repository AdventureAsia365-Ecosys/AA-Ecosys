---
id: OPS-08-s300-uiux-full-booking-admin-b6
title: "S300 full UI/UX audit: AA-Booking staff admin, batch B6 (Catalog from CIS)"
description: "Page-by-page audit of the six Catalog (from CIS) pages of the AA-Booking staff admin (trip plan list, trip plan detail, commercial drawer, destinations, countries, country detail), live on Dev with axe, scores and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-full-inventory-booking-admin, OPS-08-s300-uiux-booking-admin]
---

# AA-Booking staff admin, batch B6: Catalog (from CIS) (S300 full pass)

Agent: Claude Code, read-only advisory lane. Nothing was pushed, merged, deployed or written to Dev: every page and
drawer was opened by URL (GET only). The commercial drawer and the destination edit drawer were opened and closed
without saving; no Make sellable / Deactivate / Recompute / Mark reviewed / Save button was pressed.

## How the evidence was taken

- **Live host** <https://booking.lumiguides.it.com> (Dev), 01/12/2026 ~12:50 Vietnam time. Signed in as the E2E
  Booking staff identity (role `admin`, 60 capabilities), through the company managed login with the e-mail code read
  from the E2E mailbox under the MFA admin profile (flow of `tools/uat/lib/signin.cjs` `staffLogin`, own state file,
  code never printed). An earlier capture of the same lane (09:30) was discarded and re-taken.
- **Source:** AA-Booking `origin/main` `5d995453`, exported with `git archive` (the local checkout, 13 frontend files
  behind, was not used). `origin/main` has since moved to `77637f6b`, which changes only `frontend/package-lock.json`,
  so every line cited below is also current. Paths are under `apps/AA-Booking/frontend/`; `(staff)` = `app/(staff)`,
  `catalog/` = `app/(staff)/catalog/`.
- **Captures:** 32 (1440 light for every page, tab, drawer, empty and not-found state; 390 light for the seven main
  views; 1440 dark for the countries grid, the trip plan detail and the commercial drawer), Playwright Chromium,
  locale en-US. Kept (WebP, 30-218 KB each): `../shots/booking-admin/b6-*.webp` (30 files).
- **axe-core 4.13.0** (from `apps/AA-Booking/frontend/node_modules`, tags WCAG 2.0/2.1/2.2 A+AA + best practice) on
  every capture: [`booking-admin--b6-catalog-from-cis-.axe.json`](booking-admin--b6-catalog-from-cis-.axe.json).
- **Records used:** trip plan "Chiang Mai to Chiang Rai Mountain Cycling — 5 Days" (`cbfc127e…`, sellable, price
  matrix of 14 rows, components, no photos), "Bumdra Trek, Bhutan — 7 Days" (`4a2411b2…`, sellable, price hint only,
  13 photos), "Agra and Jaipur Tour from Delhi — 2 Days" (`a4966d23…`, not for sale, own agency terms); destination
  "100 Waterfalls" (Laos, hidden from customer maps); countries Bhutan (`BT`) and Thailand (`TH`); not-found probes
  with an all-zero UUID and `ZZ`.
- **Read-only API counts** (same session): trip plans 844, sellable 4, orphaned 1, 14 countries with tours, trip styles
  in use `Trekking` only; destinations 8,406, active 8,406, inactive 0, **hidden from customer maps 2,518**, 24
  countries; of 24 countries, **10 have 0 CIS tours** and **15 have 0 CIS photos**.
- **Role check** from `lib/rbac.ts:130-132` x `lib/rbac.permissions.fixture.json` (not driven live; a view-as session
  writes audit rows). What each role gets on these pages is in the table below.

Not checked: any write (Make sellable, Use for trip case, Save commercial, Recompute from rates, Mark reviewed, Save
ages / terms, Add / Generate departure, Deactivate, Add destination / country), the "Suggest from the itinerary"
drawer, Vietnamese rendering, roles other than admin live.

### Coverage marks used below

- **AA-1199** = kit accessibility quick wins (first-pass Q3-Q8, Q11, Q14, Q15).
- **AA-1200** = planner search, issue IDs in Jobs, copy Q9/Q10.
- **AA-1201** = type/spacing tokens + lint + axe/Web Vitals in CI.
- **B1** = `booking-admin--b1-shell-overview-personal-admin.md` (same lane series); **new** = in neither the first
  pass (`../../README.md`, `../../audit/booking-admin.md`), the earlier batches, nor those issues.

### What each role sees (code, not live)

| Capability on these pages | Gate | A | S | C | CC | F | X |
|---|---|---|---|---|---|---|---|
| Open all six list/detail pages | `catalog.read` (`rbac.ts:132`) | y | y | y | y | y | y |
| `/commercial` route, Commercial Edit, Make (not) sellable, Agency terms edit | `trip_plan.write` (`rbac.ts:131`) | y | – | y | – | – | y |
| Price column, price matrix, operations contact, commercial notes | `pricing.read` | y | y | y | – | y | y |
| Departures and Hotels & services tabs | `supply.read` (`TripPlanDetailView.tsx:59`, `:75-77`) | y | y | y | – | y | y |
| Use for trip case | `trip_case.write` + `version.write` (`:55-57`) | y | y | – | – | – | **–** |
| Edit in CIS link | role is admin or content_creator (`trip-plans/_parts/shared.tsx:18`) | y | – | – | y | – | – |
| Deactivate / Activate / edit destination or country | `catalog.admin` (`_parts/useGeoStatus.tsx:19`) | y | – | – | – | – | – |

Note: the seeded "Product, ops & accounting" role (X) holds `trip_case.write` but not `version.write`, so it can edit
the plan and make it sellable but never sees **Use for trip case** (`TripPlanDetailView.tsx:57`); whether that is
intended is a role-design question for the tech lead (**new**, low). Content creators get a read-only page with no
price data, which matches the data split.

## axe summary (batch)

| Rule | Impact | Captures hit | Where | Coverage |
|---|---|---|---|---|
| `color-contrast` | serious | 25 of 25 desktop captures (7 nodes each) | sidebar group headers `#6E7681` on `#1F2933`, 9.5 px, **3.21:1** | first-pass F2 / Q4 → **AA-1199** |
| `target-size` | serious | 25 of 25 desktop captures | expanded sidebar group toggle 22.3 px tall (`nav-group-catalog-…`) | B3 (fix with Q4 in **AA-1199**) |
| `aria-allowed-attr` | **critical** | commercial drawer (8 nodes, light, dark and 390), destination edit drawer (5 nodes) | `aria-readonly="true"` on a plain `<div>` in the shared `CisField` (`(staff)/_parts/CisFields.tsx:35-36`) | extends B1 (same defect on `/settings`); **new** for `CisField`, which also serves the service form of B4 |
| `scrollable-region-focusable` | serious | commercial drawer (1-2 nodes) | the multiline `CisField` (`max-h-40 overflow-y-auto`, `CisFields.tsx:38`) scrolls but cannot take focus, so "Included" is cut for keyboard users | **new** |
| `page-has-heading-one` | moderate | both not-found states | Booking `PageError` renders an `EmptyState` without `h1` (`ui/booking/PageState.tsx:39-56`) | extends Q6 / Q8 → **AA-1199** |
| `empty-table-header` | minor | trip plan list | the row-menu column has `header: ""` (`trip-plans/_parts/TripPlansView.tsx:141`) | B3 P5 (kit DataTable) |

Console: one error on every page, the Google Fonts request blocked by the CSP (Q15 → **AA-1199**). No failed request
except the two deliberate 404 probes. No horizontal page overflow at 390; the trip plan tab row overflows its own
scroller at 390 ("Departu…", 390 detail (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-390-light.webp`)).

## Scores (1-5 per page)

Columns: Hi hierarchy · De density/scannability · IA wayfinding · Fo forms · Ta tables · St states · A11y · Re
responsiveness · Co copy · Ki kit consistency. "–" = not applicable.

| Page | Hi | De | IA | Fo | Ta | St | A11y | Re | Co | Ki | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/catalog/trip-plans` | 3 | 3 | 3 | 4 | 3 | 4 | 3 | 2 | 3 | 4 | **3.2** |
| `/catalog/trip-plans/[sourceId]` | 2 | 3 | 3 | 3 | 2 | 3 | 3 | 2 | 3 | 3 | **2.7** |
| `/catalog/trip-plans/[sourceId]/commercial` | 2 | 3 | 2 | 2 | – | 3 | 2 | 3 | 3 | 3 | **2.6** |
| `/catalog/destinations` | 3 | 2 | 3 | 3 | 3 | 4 | 3 | 3 | 3 | 4 | **3.1** |
| `/catalog/countries` | 3 | 3 | 3 | – | – | 4 | 4 | 3 | 3 | 3 | **3.3** |
| `/catalog/countries/[iso]` | 3 | 3 | 3 | – | 3 | 3 | 4 | 3 | 3 | 3 | **3.1** |

Batch mean **3.0**. The "From CIS" contract is honest and consistent: every CIS-owned block carries the `FROM CIS`
tag, the edit link goes to the right CIS page for the roles that may edit there, the Booking-owned part is labelled
"Booking-owned", Deactivate always goes through a confirm with a reason (`_parts/useGeoStatus.tsx:42-64`), and the
orphaned-plan view is a good safety net. What pulls the batch down: the **Booking work sits below or beside the CIS
copy** (the commercial facts are a side rail on desktop and 1,900 px down on the phone; the drawer opens with eight
locked CIS fields), **catalogue-sized lists with no "what needs me" entry point** (8,406 destinations, 844 tours,
840 not for sale), and **a few rule breaks**: non-USD currencies offered for the price hint, editable defaults
hard-coded in copy and form state, and a critical ARIA defect in the shared read-only field.

---

## 1. `/catalog/trip-plans` — Trip plan list (CIS catalog joined with Booking state)

Roles A S C CC F X. Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plans-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plans-390-light.webp`),
orphaned (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plans-orphaned-1440-light.webp`),
no match (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plans-empty-1440-light.webp`). axe: shell (AA-1199) + 1 `empty-table-header`.

**Top issues**

1. **The list answers "what does CIS have", not "what can I sell or fix"** — medium, **new**. 840 of 844 rows are
   "Not for sale", most with "—" in Trip style and Price from (1440 shot). The four KPI tiles are plain numbers
   (`TripPlansView.tsx:188-205`): "Orphaned plans 1 · Tour left the CIS catalog" is not a link to `?show=orphaned`,
   "Sellable 4" is not a filter. The Price setup page already knows which tours are close to sellable (first-pass
   F4). Make the tiles filters and add a "Ready to sell" / "Missing prices" split.
2. **Two different "Countries" numbers one click apart** — low, **new**. The tile says **14** (countries that have
   tours, `facets.countries.length`, `:197`); the Countries page says **24** (countries with CIS places,
   countries (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-countries-1440-light.webp`)). Label it "Countries with tours" or link it to
   the Countries page filtered the same way.
3. **The identifying column is cut at 236 px while the row has room** — medium, extends first-pass F8 (no Linear
   issue). Title and subtitle use `max-w-[236px] truncate` (`:77`, `:80`): "Chiang Mai to Chiang Rai Moun…",
   "Annapurna Base Camp Trek — 1…" (five Annapurna rows differ only in the cut part). The subtitle is the tour's
   place list from CIS ("the hotel · the teak forest region · the ju…"), generic words that do not tell tours apart;
   on the phone it becomes a 6-line bold block per card (390 shot). Let the title wrap to two lines, drop the place
   subtitle for "5 days · Thailand · from 425 USD", and show places on the detail page only.
4. **Thumbnails are empty for most rows** — low, **new**. 40 px placeholders on 22 of the first 25 rows (1440
   shot) cost a column of width for no information. Show the image only when `photo_count > 0`, else nothing.
5. **Orphaned view names the plan by a raw UUID** — medium, **new**. The only row reads
   `07d2d49d-332c-4204-ab5f-310c6c2c562d` under "CIS TOUR KEY" (orphaned (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plans-orphaned-1440-light.webp`));
   the tour title is gone with the CIS row, so staff cannot tell what was withdrawn. Booking should keep the last
   known title and country on its plan row (snapshot on each read) and show them; the key goes to a tooltip.
   "Reset filters" is drawn in the danger colour in this view only.
6. **Phone: 10,389 CSS px for 25 rows**, four stacked KPI tiles (~520 px) and five stacked filter selects before
   the first card (390 shot). Extends first-pass F9 (no Linear issue).
7. Breadcrumb "Booking / Trip Plans" vs `h1` "Trip plans" (Title Case nav, first-pass F2 → nav part not in a Linear
   issue).

**Redesign idea.** A **sell-ready catalogue**: a segmented control at the top — *Sellable (4) · Ready to price · Needs
prices · Not for sale · Left CIS (1)* — that replaces the KPI band; a compact table (title wrapping to two lines,
country, length, price from, a "price readiness" pill linked to Price setup), sellable first; the row opens the plan,
the row menu keeps Make sellable. Filters for country and style collapse into one "Filters" button on the phone, and
the card shows title, "5 days · Thailand", price and status only.

## 2. `/catalog/trip-plans/[sourceId]` — Trip plan detail

Roles A S C CC F X (tabs and panels by capability, table above). Shots:
1440 overview (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-1440-light.webp`),
1440 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-1440-dark.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-390-light.webp`),
day by day (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-days-1440-light.webp`),
photos (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-photos-1440-light.webp`),
departures (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-departures-1440-light.webp`),
hotels & services (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-components-1440-light.webp`),
hint only (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-hint-1440-light.webp`),
not for sale (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-notsellable-1440-light.webp`),
not found (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-trip-plan-404-1440-light.webp`). axe: shell only; not found adds
`page-has-heading-one`.

**Top issues**

1. **The page leads with CIS content; Booking's own state is a side rail** — high, **new**. On the overview the first
   ~1,000 px are the CIS cover (a 700 x 300 px grey placeholder when CIS has no photo, `TripPlanDetailView.tsx:138`),
   summary and facts; status, price from, operations contact, notes and the price matrix sit in the right rail, and
   on the phone the "Commercial" card starts around y = 1,900 of 5,290 px (390 shot). Staff come here to decide
   whether and how Booking sells the tour. Put a Booking summary strip first (sellable, price from, channel,
   departures count, readiness), hide the cover when there is no photo.
2. **The price matrix is a 14-item text list in a 300 px rail** — medium, **new**. Each row repeats "Any season ·
   N pax / B2B · 24 Nov 2026 – 26 Jun 2027 · margin 20.5 % / single +210.00 USD" (`:307-335`), so comparing channels
   or bands needs reading 14 four-line items (1440 shot, ~800 px). It is a matrix: render channel x pax band as a
   table (rows = pax bands, columns = channels, cell = price, margin on hover), validity once in the caption.
3. **"Edit" on the Price matrix opens a drawer that cannot edit prices** — medium, **new**. Both Edit buttons call
   `setEditing(true)` (`:218`, `:294`); since AA-1091 the drawer shows the matrix read-only and links to Price
   versions (`CommercialDrawer.tsx:14-15`, `:252-261`). Label it "Change prices" and link straight to
   `/pricing/workbench?versions=<id>`.
4. **Agency terms: hard-coded defaults and two save buttons** — medium, **new**.
   - The hints "Empty = 11" / "Empty = 1" are literals (`AgencyTermsPanel.tsx:68`, `:71`), but the fallback is the
     editable policy key `b2b_child_age_max` (backend `app/b2b/reads.py:14`; Pricing policy label "Child price up to
     age", `pricing/policy/_parts/messages.ts:70`). Standing rule: every threshold editable in admin; the hint must
     read the policy value and link to it.
   - The new-terms form is pre-filled with deposit **30 %** and balance **30 days** (`AgencyTermsPanel.tsx:93-94`),
     next to the sentence "No tour terms: the agency's terms or AA's default apply" (hint-only shot); a save keeps 30/30
     even if the AA default differs. Pre-fill from the AA default (`/settings` already shows it,
     `settings/page.tsx:378`) or leave empty.
   - "Save ages" (ghost) and "Save terms" (primary) are two saves in one card; the remove button is an icon only
     (labelled, `:133-136`) with no confirm.
5. **Tabs change the page width** — low, **new**. Hotels & services is `max-w-[1100px]` and Departures
   `max-w-[1440px]` (`:123`, `:128`), so the content jumps between tabs (components vs departures shots). The
   components list is plain text lines repeating "Day 1" per item with a missing space "price;Price setup"
   (`ComponentsPanel.tsx:35-37`); group by day and show each line's rate status (the readiness the page links to).
6. **Not found is a dead end** — medium, extends Q8 → AA-1199. No `h1`, no back link, no hint that a plan whose tour
   left CIS lives under Orphaned plans (not-found shot; `ui/booking/PageState.tsx:51-52`). Add "Back to trip plans"
   and "See orphaned plans".
7. **Raw values and header shifts** — low, **new**: Lifecycle shows the CIS enum "active" (`:155`); Duration prints
   `duration_raw`, so one plan says "5 days" and another "2 DAYS" (not-for-sale shot, `:152`); the initials avatar
   "CM" stands in for a tour that may have a cover photo (`_parts/DetailHeader.tsx:73`); the status pills move from
   beside the title to below it when the title wraps (hint vs overview shots). The danger-outlined "Make not
   sellable" sits next to the primary action in the header; it is confirmed (`useSellableToggle.tsx`), but belongs in
   the Commercial card or a "More" menu.
8. **Dev data with issue IDs on screen** — low, data only: commercial notes "SYNTHETIC S290 live check plan (AA-1149,
   AA-1175, AA-1176)…", "ZZ S239 test commercial row (AA-679 live verify)" (overview and hint shots). Not a code
   defect; same clean-up as first-pass Q2 (test records named after issues).

**Redesign idea.** A **sell sheet**: header with title, sellable pill, one primary action for the viewer's job (Use for
trip case for sales, Make sellable / Change prices for product); under it a Booking strip (price from · channel ·
next departure · readiness with its blocking items); then tabs **Selling** (price matrix as a table, agency terms,
departures summary), **Itinerary** (CIS days with places, photos as a strip), **Hotels & services** (grouped by day,
rate status per line). CIS content stays read-only and tagged, but second; one width for every tab.

## 3. `/catalog/trip-plans/[sourceId]/commercial` — Commercial drawer over the trip plan

Roles A C X (`trip_plan.write`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-commercial-1440-light.webp`),
1440 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-commercial-1440-dark.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-commercial-390-light.webp`). axe: shell + **critical** `aria-allowed-attr` (8 nodes)
+ `scrollable-region-focusable`.

**Top issues**

1. **The price hint offers EUR, GBP, AUD and SGD** — high, **new**. The currency select lists the hard-coded
   `SELLING_CURRENCIES = ["USD", "EUR", "GBP", "AUD", "SGD"]` (`lib/api/proposals.ts:49`, used at
   `CommercialDrawer.tsx:275-280`), while the system already has an enabled-currencies setting (`enabled_currencies`,
   read by agency billing, `lib/api/agencyBilling.ts:321-322`). Standing rule: USD only, other currencies hidden by an
   admin setting. Fix once: a kit/booking `CurrencySelect` fed by the enabled list (a single option renders as plain
   text "USD"), used here, in proposals and anywhere `SELLING_CURRENCIES` is mapped.
2. **The drawer opens with eight locked CIS fields** — medium, **new**. Title, SKU, Country, Duration, Days in CIS,
   Summary, Included, Not included (`CommercialDrawer.tsx:158-179`) fill the first ~560 px, all already on the page
   behind the drawer (1440 shot). The Figma form had them; the job here is the Booking fields. Collapse the block to
   one line ("Tour content from CIS · Edit in CIS ↗") with a disclosure.
3. **Critical ARIA defect and a keyboard trap in the shared read-only field** — high (a11y), extends B1. `CisField`
   draws a `<div aria-readonly="true">` (`(staff)/_parts/CisFields.tsx:35-36`): `aria-readonly` is not allowed on a
   generic element (axe critical, 8 nodes); the multiline variant scrolls inside `max-h-40` but cannot be focused, so
   the end of "Included" is unreachable by keyboard ("…Experienced English-speaking bike guide" is cut, 1440 shot).
   Render read-only values as `<dl>`/`<dd>` text (no scroll box; let it wrap) or a real `readOnly` input. Fix once in
   `CisFields.tsx`, which also serves the destination and country drawers and the service form (B4).
4. **Buttons inside a Save/Cancel form that write at once** — medium, **new**. "Recompute from rates" and "Mark
   reviewed" (`PriceChainPanel.tsx:33-47`, `:65-98`) call the API immediately, while the drawer footer suggests
   nothing is saved until **Save**. Move them out of the form (to the Price setup page or a separate "Price chain"
   card on the page), or label them "Recompute now".
5. **Price history looks duplicated** — low, **new**. Five identical lines "24 Nov 2026 · cost sheet · 14 rows in
   force" (1440 shot): `DateText` shows the day only (`PriceChainPanel.tsx:104-107`). Show time, actor and the delta
   ("+2 rows"), or collapse same-day entries.
6. **Form details** — low, **new**: Operations contact is a search box plus a separate select of the first 100
   suppliers (`:192-226`); use the kit combobox pattern (one field, type to search). "Trip style" is free text
   ("Free text for now", `:228`) feeding a list filter; offer the existing values as suggestions. Default channel and
   price basis are selects of 3-4 options; segmented buttons read faster. Supplier options carry Dev test names with
   issue IDs (data, same as 2.8).
7. **Two pages called "Commercial"** — low, inventory I3: this drawer is titled "Commercial details", the browser tab
   "Commercial settings · Booking", and `/pricing/agency-tiers/commercial` is "Agency commercial terms". Use "Selling
   details" here (or "Trip plan commercial").

**Redesign idea.** Keep the drawer, but make it **only the Booking decision**: a sellable switch at the top with the
readiness reasons beside it ("no price matrix", "no departures"), then a compact "How it sells" group (default
channel as segmented buttons, trip style with suggestions, operations contact as one combobox), then "Price"
(read-only from-price with a "Change prices" link to price versions; the hint with USD as text when only USD is
enabled), then notes. CIS content becomes one collapsed line; immediate actions leave the form.

## 4. `/catalog/destinations` — Destinations (CIS places + Booking state, profile drawer)

Roles A S C CC F X (edit and Deactivate: A only, `catalog.admin`). Shots:
1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-destinations-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-destinations-390-light.webp`),
drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-destination-drawer-1440-light.webp`),
edit drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-destination-edit-1440-light.webp`). axe: shell; edit drawer adds the
critical `aria-allowed-attr` (5 nodes, `CisField`, section 3).

**Top issues**

1. **The KPI band says nothing** — medium, **new**. "Total 8406 · Active 8406 · Inactive 0 · Countries 24" (1440
   shot): with every place active by default the band repeats one number. The numbers that need work are absent:
   **2,518 places hidden from customer maps** (API `summary.hidden`), places with 0 photos, places used by sellable
   tours. Show those, as filters.
2. **A–Z over 8,406 places puts junk first** — medium, **new** (data quality is CIS-owned). Default sort "Name A–Z"
   opens on "100 Waterfalls", "100 Waterfalls area", "100 Waterfalls cascade", "100 Waterfalls cascade system",
   "130th Quarter"… with 0 files on every row (1440 shot). The Bhutan tab shows CIS "places" that are phrase
   fragments ("a tributary of the Mo Chhu", "below the nearby Bumdra Monastery", "beneath a ruined fortress at the
   base of Mount Jomolhari") and same-coordinate duplicates ("Black Necked Crane Center" / "Black-Necked Crane
   Information Centre", 27.4644° N, 90.1695° E) (country destinations (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-country-destinations-1440-light.webp`)).
   Booking only reads them, so: default sort "Used by tours" / "Most photos", and raise the place-extraction quality
   with CIS (a CIS issue, not a Booking page fix).
3. **"Add destination" is a primary button for a rare admin task** — low, **new**. It opens a picker of existing CIS
   places (`DestinationsView.tsx:219-233`) to set Booking state on a place that already has it by default; every
   role with `catalog.admin` sees it in amber next to the title. Make it a secondary "Find a place" or drop it (the
   search does the same).
4. **The profile drawer is mostly empty** — low, **new**. Name and Country repeat the drawer title and the row; the
   counters "Suppliers 0 / Hotels 0 / Services 0" are not links; no list of the tours that use the place, no map
   (drawer shot). The edit drawer offers two real fields (status, notes) under five locked ones (edit shot).
5. **Columns that are always the same** — low: Booking status "Active" and Media "0 files" on all 25 rows; the
   coordinates column takes 160 px. Move status to a filter-only column and fold coordinates into the drawer.
6. Phone (390 shot): rows become label/value cards (first-pass F9, no Linear issue); the "Hidden from customers" pill
   is the only signal and works well there.

**Redesign idea.** A **place health queue** instead of a full catalogue dump: default view "Places used by sellable
or near-sellable tours", with tabs *Hidden from customer maps (2,518) · No photos · Inactive in Booking*; columns name,
country, used by N tours, photos, customer-map state; the drawer shows the tours using the place, its map pin and the
Booking state inline-editable (status switch + note), with "Fix in CIS ↗" next to each CIS-owned problem.

## 5. `/catalog/countries` — Countries grid

Roles A S C CC F X (edit and Deactivate: A only). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-countries-1440-light.webp`),
1440 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-countries-1440-dark.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-countries-390-light.webp`). axe: shell only.

**Top issues**

1. **Half the cards are empty shells** — medium, **new**. 15 of 24 cards show a grey cover with the ISO code and "0
   images", 10 of 24 show "Tours 0", and every card says "No area" (1440 shot; `CountriesView.tsx:178-181`). The grid
   is alphabetical, so Bangladesh (1 destination, 0 tours) leads and Thailand (37 tours, 1 sellable) is last.
   Sort by tours (or sellable tours) and visually demote countries with no tours; hide "No area" when no country has
   an area.
2. **The KPI band repeats the same two numbers** — low, **new**: "Countries 24 · Active in Booking 24 · Inactive 0 ·
   CIS places without a country 0" (`:60-68`). Same fix as 4.1: show coverage gaps (countries with no tours, no
   photos, no supplier) as filters.
3. **"Add country" is a primary button** — low, **new**: it stores Booking state for an ISO code not listed yet
   (`:7`, `:53`); countries appear from CIS on their own. Secondary at most.
4. **Card counts are not links** — low, **new**: "Tours 32" could open `/catalog/trip-plans?country=Bhutan` (the
   detail page already does, `CountryDetailView.tsx:188-193`); "Suppliers 1" could open the suppliers list for the
   country.
5. Card grid is page-local (`CountryCard`, `CountriesView.tsx:146-185`) with raw sizes `text-[15px]`,
   `text-[12.5px]`, `text-[11.5px]`; kit has no media-card yet (first-pass F5 → **AA-1201** for the sizes; the card
   itself is **new**: hotels grid in B4 has a similar card, build one kit `MediaCard`).
6. Phone: 8,611 CSS px for 24 cards (390 shot), each card ~330 px with a 150 px empty cover on 15 of them.

Dark theme holds (dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-countries-1440-dark.webp`)): placeholders, chips and pills keep
their contrast.

**Redesign idea.** A **coverage table with a map**: one row per country (tours, sellable tours, places, photos,
active suppliers, Booking state), sorted by sellable then tours, rows opening the country; above it a small choropleth
or bar strip of tours per country. Cards only for countries with a cover photo, or drop the grid; the CSV stays.

## 6. `/catalog/countries/[iso]` — Country detail

Roles A S C CC F X (Edit country, Deactivate: A only). Shots:
Bhutan 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-country-1440-light.webp`),
Bhutan 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-country-390-light.webp`),
destinations tab (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-country-destinations-1440-light.webp`),
tours tab (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-country-tours-1440-light.webp`),
Thailand (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-country-th-1440-light.webp`),
not found (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b6-country-404-1440-light.webp`). axe: shell only; not found adds
`page-has-heading-one`.

**Top issues**

1. **A photo wall before the Booking state** — medium, **new**. Bhutan's overview is a 1,130 x 280 px cover, four
   KPI tiles, then 24 photos (~650 px) before "Booking state" (status, area, reason, notes) and "Country information"
   (empty: "CIS has no country description, FAQ or festival content yet") (1440 shot). Thailand shows a grey cover
   with 0 images. Lead with Booking state and coverage; photos as one strip with "Open CIS photos ↗".
2. **The destinations tab is capped at 200 of 295 with a pager over the cap** — low, **new**. "Showing the first 200
   of 295. See all 295 destinations →" then "1–25 of 200 · Page 1 / 8" (destinations tab; API cap
   `CountryDetailView.tsx:77`). Use server paging (the destinations page already pages server-side) or link out
   without an in-tab pager.
3. **Tours tab: the row is not clickable, SKU is always empty** — low, **new**. Only the title is a link
   (`CountryDetailView.tsx:51-58`), the table has no `onRowClick` (`:194-202`) while every other catalog table opens
   on row click; the SKU column is "—" on all 32 rows; column headers "Tour", "SKU", "Days", "Status" are literals
   outside `t()` (`:51-64`), so they stay English in Vietnamese. Row click to the plan, hide empty columns, translate
   the headers.
4. **Not found as in 2.6** — no `h1`, no back link (not-found shot).
5. Header: "Deactivate" (danger outline) beside the primary "Edit country" (1440 shot); confirmed by a dialog, but
   belongs in a "More" menu (same as 2.7). Double breadcrumb: topbar "Booking / Countries" plus the in-page back bar
   "Countries / Bhutan" (also on the trip plan detail).

**Redesign idea.** A **country sales overview**: header with name, status and one action; first row the coverage
strip (tours · sellable · places · photos · active suppliers, each a link to the filtered list); then "Sellable and
near-sellable tours" (top 10 with price from); then "Places used by those tours" (with photos and hidden-from-maps
state); Booking state as an inline-editable card on the right; photos and CIS country text last.

---

## Cross-page patterns of this batch (build once)

| # | Pattern | Pages | Where to fix | Coverage |
|---|---|---|---|---|
| P1 | Currency choices hard-coded instead of the enabled-currencies setting | 3 | one `CurrencySelect` fed by `enabled_currencies`; lint against mapping `SELLING_CURRENCIES` in JSX | new (USD-only rule) |
| P2 | Editable policy defaults copied into copy or form state ("Empty = 11", deposit 30 / 30) | 2 | read the policy/setting values through the API; a test that no `messages.ts` string embeds a number that is a policy default | new (thresholds-in-admin rule) |
| P3 | `CisField` read-only value: `aria-readonly` on a `div`, unfocusable scroll box | 3, 4 (+ B4 service form) | `(staff)/_parts/CisFields.tsx` → `<dl>` text; if the kit gets a `ReadOnlyValue` (B1 proposal), use it | extends B1 |
| P4 | KPI tiles that are plain numbers, and bands where every tile repeats the total | 1, 4, 5 | kit `KpiTile` `href` / `onSelect` (filter) prop; page rule: a tile must be actionable or hidden when it equals another | extends first-pass F4 (no Linear issue) |
| P5 | Detail headers put a danger-outlined action next to the primary one | 2, 6 | `DetailHeader` actions: one primary + "More" menu for status changes | new |
| P6 | Whole-page 404 without `h1` and without a way back | 2, 6 | `ui/booking/PageState.tsx` `PageError`: `h1`, back link prop | extends Q6/Q8 → **AA-1199** |
| P7 | Catalogue-sized lists opened A–Z with no work-queue default | 1, 4, 5 | page design (sections 1, 4, 5); saved views already exist in the kit DataTable | new |
| P8 | Raw type sizes (`text-[13px]`, `[13.5px]`, `[12.5px]`, `[15px]`, `[11.5px]`): 89 `text-[Npx]` (101 arbitrary px in all) under `catalog/` | all | tokens + codemod + lint | first-pass F5 → **AA-1201** |
| P9 | Dev test records with issue IDs in names and notes (suppliers, commercial notes) | 2, 3 | Dev data clean-up + the synthetic-name guard proposed in Q2 | Q2 (no Linear issue) |

## Figma coverage note

All six pages map to Figma frames (`apps/AA-Booking/docs/figma-coverage.md` rows `TEMPLATE MANAGEMENT`, `TRIP PLAN
TEMPLATES`, `CREATE NEW / EDIT TEMPLATE`, `DESTINATION MANAGEMENT / DETAILS`, `ADD / EDIT DESTINATION`, `COUNTRY
MANAGAMENT`, `COUNTRY DETAILS`, `ADD / EDIT COUNTRY`, `DELETE COUNTRY / DESTINATION / TRIP`). One row is stale
(**new**, docs): `CREATE NEW TEMPLATE*` and `EDIT TEMPLATE*` (lines 57-59, 81-83 at `5d995453`) still say the drawer
edits "the per-person price matrix"; since AA-1091 the matrix is read-only there and changes go through price
versions (`CommercialDrawer.tsx:14-15`). Fold into the Q17 coverage clean-up.

## Evidence index

- Shots: `../shots/booking-admin/b6-*.webp` (30).
- axe per capture: [`booking-admin--b6-catalog-from-cis-.axe.json`](booking-admin--b6-catalog-from-cis-.axe.json).
- Capture and probe scripts (lane scratch, not in git): `.tmp-session/S300/uiux-bk-b6/capture.cjs`, `probe4.cjs`.
- Read-only API facts quoted above (01/12/2026): `GET /catalog/trip-plans/facets` total 844, sellable 4, orphaned 1,
  14 countries; `GET /catalog/geo/destinations` summary total 8,406, active 8,406, inactive 0, countries 24, hidden
  2,518; `GET /catalog/geo/countries` 24 items, tours 0 for BD KH HK KZ KG MO MV KP RU TZ, photos 0 for 15; `GET
  /staff/me` role admin, `read_only` false.
