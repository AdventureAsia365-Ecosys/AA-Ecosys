---
id: OPS-08-s300-uiux-full-booking-admin-b5
title: "S300 full UI/UX audit: AA-Booking staff admin, batch B5 (Pricing)"
description: "Page-by-page audit of the nine pricing pages of the AA-Booking staff admin (rules and FX, agency tiers, tariff, Commercial panel, price readiness, price setup, policy, seasons, holiday events), live on Dev with axe, scores and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-full-inventory-booking-admin, OPS-08-s300-uiux-booking-admin, OPS-08-s300-uiux-full-booking-admin-b3]
---

# AA-Booking staff admin, batch B5: Pricing (S300 full pass)

Agent: Claude Code, read-only advisory lane. Nothing was pushed, merged, deployed or written to Dev. Pages were opened
with GET requests only; drawers were opened and left at their submit button. Every non-GET request to a
`lumiguides` host would have been aborted and logged. None was attempted (`_blocked: []` in the axe file).

## How the evidence was taken

- **Live host** <https://booking.lumiguides.it.com> (Dev), 01/12/2026. Pages were captured 09:32-09:37 and drawers
  12:50-12:56 (Vietnam time). Signed in as the E2E Booking staff identity (role `admin`), using the shared
  `tools/uat/lib/signin.cjs` state (`ensureState('booking')`, reused, no new code read).
- **Source:** AA-Booking `5d995453` (origin/main at audit start; `77637f6b` since then only changes
  `package-lock.json`), exported with `git archive`. Paths below are under `apps/AA-Booking/frontend/`, and
  `(staff)` means `app/(staff)`. The Commercial panel is **live on Dev**: admin opens it and no access-denied screen
  appears (b5-commercial-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-commercial-1440-light.webp`)), so first-pass F1 is fixed
  in both code and deploy.
- **Captures:** 56. Every page and tab at 1440 light. The main pages at 390 light. `/pricing/seasons` and the
  Commercial panel at 1440 dark. 16 drawers at 1440. Playwright Chromium, locale en-US. Kept: 33 WebP files
  (`../shots/booking-admin/b5-*.webp`, 18-154 KB). Tall pages are cropped to the top 2,200-2,600 px.
- **axe-core** (from `apps/AA-CIS-App/frontend/node_modules`; tags WCAG 2.0/2.1 A+AA + best practice; **no WCAG 2.2
  tag**, so `target-size` is not re-measured here, see B3) runs on every capture:
  [`booking-admin--b5-pricing.axe.json`](booking-admin--b5-pricing.axe.json).
- **Records used:** agency "Adventure Asia TripPlanner demo" (`500089e9-…`) for the tariff and the Commercial panel.
  An all-zero partner id tests the unknown-agency state. Tour "Tropical Jewels: Bohol, Dumaguete and Siquijor" was used
  for the drawers. Calendar "Agra" was used for the season drawer.
- **Roles:** from `lib/rbac.ts:108-125` x `lib/rbac.permissions.fixture.json` (inventory). They were not checked
  live.

Not checked: any submit, including Save as pending, Save, Propose, Create, Add tier, Allow sale, New draft, Import
workbook upload and the tier select. The printed tariff (browser print dialog) and the CSV contents were not checked.
Sales, finance and custom-role rendering was not checked live.

### Coverage marks used below

- **AA-1199** = kit accessibility quick wins (first-pass Q3-Q8, Q11, Q14, Q15).
- **AA-1200** = planner search, issue IDs in Jobs, copy Q9/Q10.
- **AA-1201** = type/spacing tokens + lint + axe/Web Vitals in CI.
- **1st Fn / Mn** = first pass (`../../README.md`, `../../audit/booking-admin.md`), no Linear issue yet.
- **J-nn** = journey report [`../journeys/booking-staff.md`](../journeys/booking-staff.md) (same day). Those are
  cited, not repeated.
- **new** = in none of the above.

## axe summary (batch)

| Rule | Impact | Captures hit | Where | Coverage |
|---|---|---|---|---|
| `color-contrast` | serious | 46 of 46 at 1440 (7 nodes each), 0 of 10 at 390 | sidebar group headers `#6E7681` on `#1F2933`, 9.5 px, **3.21:1** (dark: on `#141A22`, 3.8:1) | first-pass Q4 → **AA-1199** |
| `empty-table-header` | minor | 9 captures, 79 nodes | Pricing policy: **15 per page**, one per section table (`policy-section-* … th:nth-child(5)`, `PolicyView.tsx:375-386`); Rate cards tab (`th:nth-child(8)`); Cancellation fees (`th:nth-child(6)`) | same kit fix as B3 P5 (DataTable hidden "Actions" label), **new** for these pages |
| `heading-order` | moderate | 3 | `h3` right after the drawer title in the season calendar drawer (`SeasonsView.tsx` section header) and both Price setup drawer tabs | same pattern as B3 billing drawer, **new** here |

At 390 the sidebar is hidden, which removes the contrast nodes. None of the B5 pages is a bottom-nav item, so the
first-pass Q3 label does not show. The only console error, on every page, is Google Fonts blocked by the CSP (Q15 →
**AA-1199**). No horizontal page overflow at 390. The only failed requests are the two deliberate 404s of the
unknown-agency test.

Things axe cannot see (details per page):
- The kit `DateField` puts its calendar button at the right edge of the field row, away from the input, in every
  drawer where it is used without a width class.
- The sale-exception drawer has two dismiss buttons and its action sits inside the body.
- The policy value editor is free text for typed values.

## Scores (1-5 per page)

Hi = hierarchy, De = density/scannability, IA = wayfinding, Fo = forms, Ta = tables, St = states (empty, loading,
error), A11y = accessibility, Re = responsiveness, Co = copy, Ki = kit consistency. "–" means not applicable.

| Page | Hi | De | IA | Fo | Ta | St | A11y | Re | Co | Ki | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/pricing/rules` | 4 | 3 | 3 | 3 | 3 | 4 | 3 | 4 | 3 | 3 | **3.3** |
| `/pricing/agency-tiers` | 3 | 3 | 2 | 2 | 3 | 4 | 3 | 3 | 3 | 3 | **2.9** |
| `/pricing/agency-tiers/tariff` | 4 | 2 | 2 | – | 2 | 4 | 3 | 3 | 3 | 4 | **3.0** |
| `/pricing/agency-tiers/commercial` | 4 | 4 | 2 | 2 | 3 | 2 | 3 | 4 | 3 | 4 | **3.1** |
| `/pricing/readiness` | 3 | 2 | 2 | 3 | 2 | 4 | 3 | 3 | 2 | 3 | **2.7** |
| `/pricing/workbench` | 3 | 2 | 3 | 3 | 2 | 4 | 3 | 3 | 3 | 3 | **2.9** |
| `/pricing/policy` | 3 | 2 | 3 | 2 | 2 | 4 | 3 | 2 | 3 | 3 | **2.7** |
| `/pricing/seasons` | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 3 | 2 | 3 | **2.8** |
| `/pricing/holiday-events` | 4 | 4 | 3 | 3 | – | 3 | 4 | 4 | 4 | 4 | **3.7** |

Batch mean **3.0**. The batch has a sound base:
- Every page states its rule in the header.
- Maker-checker is real: append-only rows and a second approver.
- `/pricing/policy` makes 66 business thresholds editable data, which meets the standing rule "every threshold
  editable in admin".
- Dark mode holds (b5-seasons-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-seasons-1440-dark.webp`)).
- Card mode works at 390.

Three problems pull the batch down:
- **The area is split by structure, not by task.** There are 9 sibling pages under "Supply". Two of them answer
  "which tours can be sold" with different numbers. There is no Pricing home.
- **Maker-checker is presented five different ways.** One control, the tier select, bypasses it (J-01).
- **Typed values are entered as free text:** policy values, ISO country codes, tour keys and MM-DD dates.

---

## 1. `/pricing/rules` — Pricing rules & FX (tabs Pricing rules / FX rates)

Roles A C X (`rbac.ts:108`, `pricing.write`). Shots:
1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-rules-1440-light.webp`),
FX tab (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-rules-fx-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-rules-390-light.webp`),
New rule drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-rules-new-drawer-1440-light.webp`). axe: shell only.

**Top issues**

1. **The rules table needs sideways scrolling at 1440 and truncates the note**, low, **new**.
   - 10 columns. The table shows the kit hint "Scroll sideways to see every column", and "Note" is cut to
     "S278: margin on the sellin…" with no visible way to read it in full (1440 shot).
   - The audit columns "Entered by" and "Approved by" wrap to 3-5 lines ("SYNTHETIC S267 seed (rate sheet
     checker)"), so the rows are 80-120 px tall for 6 numbers.
2. **The New rule drawer hard-codes three policy defaults**, low, **new**.
   - Peak uplift `"3"`, card fee `"3"` and RRP markup `"25"` (`rules/_parts/PolicyDrawers.tsx:84-88`).
   - The rule in force for B2B already has these values. A changed policy would still be prefilled with the old
     literals.
   - Standing rule: thresholds come from admin data, not code. Prefill from the channel's rule in force instead.
3. **Dev seed rows show issue IDs**: "AA-1029 live check" (rule note), "SYNTHETIC S248 AA-974", "AA-683", "AA-810" (FX
   source). Agency names "(AA-1030 check)" show on the tiers pages. Low, **new (data)**.
   - The UI copy is clean. These come from agent-made Dev rows.
   - The rule "no issue IDs in UI" still fails on screen (b5-rules-fx (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-rules-fx-1440-light.webp`)).
   - Rename or retire the synthetic rows. The prod seed must not carry them.
4. Tabs inside one page with two different header buttons ("New FX rate" outline + "New rule" primary on both tabs).
   The primary should follow the tab. Low, **new**.
5. Shell contrast (**AA-1199**), `text-[13px]` x7 in `PricingRulesView.tsx` (**AA-1201**).

**Redesign idea.** Make it a **"rules in force" page**.
- At the top, one card per channel (B2B, Fixed departure, B2C tailor-made) shows the margin, floor, uplift, card fee
  and RRP in force, with "since 12 Nov, approved by …".
- Each card has one action, "Propose a change", which opens the drawer prefilled from that card.
- The history becomes a collapsed "Previous rules" table per card.
- FX gets the same layout: one card per currency in force, with history below.
- Pending rows rise to a top band "Waiting for a second person (n)".

## 2. `/pricing/agency-tiers` — Agency tiers (tabs Tiers / Agencies / Rate cards)

Roles A S C F X (`rbac.ts:110`). Shots:
Tiers (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tiers-1440-light.webp`),
Agencies (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tiers-agencies-1440-light.webp`),
Rate cards (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tiers-cards-1440-light.webp`),
Agencies 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tiers-agencies-390-light.webp`),
New tier drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tiers-new-tier-drawer-1440-light.webp`). axe: shell + 1
`empty-table-header` (Rate cards).

**Top issues**

1. **The tier select writes on change, with no confirm and no second person.** **J-01** (high), confirmed again here.
   - The page banner says "A new discount or rate card starts as Pending…" (Tiers shot).
   - The Agencies tab, two clicks away, changes the effective discount at once (`AgencyTiersView.tsx:236-241`).
2. **The Agencies tab lists 27 rows of which 11 are suspended, test or erased.** Medium, **new**.
   - Examples: "Erased agency 9310c702", "test 1", "test nghiep", "Test agency – throwaway"
     (Agencies shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tiers-agencies-1440-light.webp`)).
   - Every row, suspended ones included, has a live tier select.
   - There is no status filter and no "hide suspended" default. The table has a search box only.
   - Erased agencies (GDPR erasure) should not be offered a tier at all.
3. **The header action changes per tab without explanation.** Tiers shows "New tier" + "New discount". Agencies and
   Rate cards show only "New rate card" (shots), so on Agencies there is no "change tier" action other than the
   inline select. Low, **new**.
4. **Three creation paths with three rules.**
   - "Add tier" creates at once (`AgencyDrawers.tsx:36-49`; the toast says it gives 0 % until a discount is approved).
   - Discounts and rate cards "Save as pending".
   - The tier select writes directly.
   - See cross-page pattern P1. Medium, **new**.
5. Known: banner join "…later date.B2B rule…" (**AA-1200 Q10**), mono tier key under each name (**1st F11**),
   full table chrome on a 3-row table (**1st F8 / Q13**), `sm` header buttons (**1st F6**).

**Redesign idea.** Split "what a tier is" from "who is on it".
- **Tiers** becomes three cards (Standard / Silver / Gold). Each shows the discount, the margin left, a list of its
  agencies and "Propose new discount".
- **Agencies** becomes a read-only table with a Status filter (default: active), a Tier chip and a row click that
  opens the agency's Commercial panel. The tier is changed **only** there, through the same pending flow as rate
  cards.
- **Rate cards** moves into the Commercial panel of each agency, with a cross-agency "All rate cards" view kept for
  finance.

## 3. `/pricing/agency-tiers/tariff?partner=` — One agency's tariff

Roles A S C F X (`rbac.ts:112`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tariff-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tariff-390-light.webp`). The no-partner state ("Pick an agency" with "Go to Agencies")
is good (results key `tariff-nopartner`). axe: shell only.

**Top issues**

1. **Hard-coded currency list (USD, EUR, GBP, AUD, SGD, VND)** under the USD-only rule.
   - **J-02** (high), confirmed live: the select's options carry EUR/VND text
     (`lib/api/agencyPricing.ts:240`, `TariffView.tsx:195-199`).
2. **One row per pax band, with the tour title and country repeated on 7 rows.** **J-08b**.
   - 2 tours fill 14 rows, 1,406 px.
   - At 390 each band is its own card: 7 cards per tour, about 260 px each
     (390 shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-tariff-390-light.webp`)).
3. **No way back to the agency.** **J-08**. The topbar shows "Booking / Agency tiers" only.
4. **"Per person" and "1 traveller: 292.21 USD" duplicate each other on every row.** The line under the price is the
   group total, which only means something from 2 travellers up. Low, **new**.
5. The page header sentence is 47 words of pricing conditions above the table ("Prices as a B2B quote on 1 Dec 2026
   would charge them, per person for the smallest group…"). It belongs in a footnote on the printout. Low, **new**.

**Redesign idea.** Use a **price matrix**, the layout agencies know from Tourplan and Bókun price lists.
- One row per tour (title, country, days, travel dates) and one column per pax band (1, 2, 3, 4, 5-7, 8-10, 11+),
  with the RRP as a last column or a second line.
- The CSV keeps the long format.
- At 390 each tour card shows a 2-column band list.
- Header: agency name + tier chip, "Valid for departures 1 Dec 2026 – 26 Jun 2027", USD only (no selector until the
  enabled-currencies setting allows more), "Download CSV" and "Print".

## 4. `/pricing/agency-tiers/commercial?partner=` — One agency's Commercial panel (live)

Roles A S C F X (`rbac.ts:115`, #359). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-commercial-1440-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-commercial-1440-dark.webp`),
unknown agency (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-commercial-unknown-partner-1440-light.webp`),
New assortment rule (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-commercial-new-rule-drawer-1440-light.webp`). axe: shell only.

**Top issues**

1. **An unknown or wrong agency id renders the full panel with dashes and an active "New assortment rule" button.**
   Medium, **new**.
   - With `?partner=00000000-…` the API answers 404 for the preview and the tariff
     (`/pricing/partner-assortment/…/preview`, `/pricing/partner-tariffs/…`).
   - The page still shows "Commercial terms", Tier "—", Mode "—", "Contract rate cards None" and the
     "Every tour — No rule yet: the agency sees and sells every AA tour" empty state (unknown-agency shot).
   - That last sentence is false for a missing agency.
   - Code: the title falls back when `partner` is null (`CommercialView.tsx:127`); the preview and tariff queries
     (`:171-175`) have no error branch; only the rules table passes `error` (`:298`).
   - Fix: when `terms` has loaded and no partner matches, render the kit not-found state ("This agency does not exist
     or was erased", link to Agencies) and hide the action.
2. **The New assortment rule drawer asks for codes as free text.**
   - "Country (ISO code)", 2 letters, monospace, uppercase (`CommercialView.tsx:427-428`).
   - "One tour" is a free-text tour key (`:433`, error "Enter the tour key.").
   - The holiday drawer on the same area already uses a country select, and the app has a tour search.
   - Same pattern as **J-13** (bank form). Medium, **new** for this form.
3. Four names for one thing, no back link, "Tours in its tariff —". **J-08**.
   - Live today it shows "2 priced" for the demo agency: 1440 shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-commercial-1440-light.webp`).
4. "Change the tier" links to the Agencies tab (`CommercialView.tsx:161-162`), where the tier is changed without a
   second person, although the header of this page says "Every change needs a second person". Same root as **J-01**.

**Redesign idea.** Make this the **agency's single commercial record**, reached by clicking an agency anywhere.
- Header: breadcrumb `Pricing / Agencies / <agency>`, status chip, tier chip.
- Three tabs (Price terms, Assortment, Tariff), each with its own pending band.
- One "Propose a change" menu (tier, rate card, assortment rule). Every item uses the same pending drawer with a
  country select and a tour combobox.
- The "What the agency sees" preview stays as the summary card on top.

## 5. `/pricing/readiness` — Price readiness

Roles A S C F X (`rbac.ts:117`). Shots: 1440 top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-readiness-1440-light-top.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-readiness-390-light-top.webp`),
empty search (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-readiness-empty-1440-light.webp`),
Sale exception drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-readiness-sale-exception-drawer-1440-light.webp`). axe: shell only.

**Top issues**

1. **Two pages answer "what can be sold": Price readiness and Price setup (`/pricing/workbench`).** Medium, **new**
   (IA; J-03 covers one label).
   - They are adjacent in the nav and show the same 893 trip plans with different tiles and numbers. Readiness:
     "Priced 3 / Missing rates or FX 0 / No components 890". Price setup: "Ready to sell 2 / Need hotels and services
     890 / Need supplier rates 0 / Provisional prices 1".
   - Both have a tour table with search, country filter and status column. Both link the same blocked rows to
     different drawers: "Allow sale…" here, "Hotels & services" there.
   - A pricing user must learn which page is the source of truth.
2. **The table overflows at 1440.** The last column is cut ("TRI…", "Op…" in the top shot).
   - The "Can operate" cell lists up to three findings with their rule codes ("Night 3 has no hotel (N1)", "A guide on
     some days but not on day 2, 3, 4, 5 (N5)") plus "and 15 more".
   - The page is 5,293 px tall for 25 rows, and 11,317 px at 390.
   - The rule codes are the **J-04** copy point, here in the list.
3. **Sale exception drawer: the action sits in the body and the footer has two dismiss buttons.** Medium, **new**.
   - The drawer is a `FormDrawer` whose submit is "Close" and does `onClose` (`SellExceptionDrawer.tsx:33`).
   - The real action "ALLOW SALE" is a full-width body button (`:120`). The footer reads "Cancel" + primary "CLOSE"
     (drawer shot).
   - Fix: submit = "Allow sale" (disabled until the reason is long enough), and only "Cancel" as secondary.
4. **Hard-coded threshold and untranslated labels in that drawer.** Low, **new**.
   - `REASON_MIN = 20` (`:21`) is a literal, although the drawer's own header says the day limit comes from Pricing
     policy. The reason minimum should be a policy parameter too.
   - `RULE_LABEL` (`:23`) holds English strings outside `useT`, so the VI shell shows them in English.
5. "Rates read to 2027-12-01" prints the raw ISO date (`ReadinessView.tsx:223`, `data.horizon_to`). Every other date on
   the page is "1 Dec 2026" via `DateText`. Low, **new**.
6. The KPI tiles are not links (`ReadinessView.tsx:223-236`); same as **1st F4 / M6** on Price setup.

**Redesign idea.** **Merge readiness into Price setup** as its "Why not sellable" view:
- one page, one tile row whose tiles are filters ("Sellable", "Blocked by hotels/services", "Blocked by rates",
  "Blocked by FX", "Exception active");
- one table with a single "Blocker" column (the first finding in words + a count chip, no rule codes) and one next-step
  button per row;
- the sale exception as a row-menu item for administrators.

Keep `/pricing/readiness` as a redirect to `/pricing/workbench?view=blockers` so links survive. The CSV stays.

## 6. `/pricing/workbench` — Price setup

Roles A S C F X; actions `trip_plan.write` (`rbac.ts:119`). Shots:
1440 top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-workbench-1440-light-top.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-workbench-390-light-top.webp`),
Versions drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-workbench-versions-drawer-1440-light.webp`). axe: shell + `heading-order`
in both drawer tabs.

This page is covered in depth by the first pass (**1st F4 / M6**: rows of 1-6 check lines, three links per row, KPIs
not clickable) and by journey T1 (**J-03 to J-07**: two meanings of "Ready to sell", 28 lines of night bookkeeping,
"No match" leaves the drawer, "Open" jumps to Catalog, drawer width/title jump). There is also `window.confirm` at
`ComponentsDrawer.tsx:200` (**1st M11**). New here:

1. **Version cards repeat the number and show a migration key.** Each card renders `v{version_no}` and then the label
   (`VersionsDrawer.tsx:96-97`). The migrated labels already start with "v4", so the card reads "v4 v4 (in force
   before versions)". The note says "migrated by bk-054" (Versions drawer shot): a migration id in staff UI.
   - Fix: hide the label when it equals `v<no>…`.
   - Rewrite the migrated labels to "Prices before versioning" (data).
   - Low, **new**.
2. **Shared drawer heading levels:** `h3` sections straight after the drawer title (axe `heading-order`). Low,
   **new** (kit `FormDrawer` should render the title as `h2` and sections as `h3`, or sections as `h2`).
3. 9 `text-[13px]` in `WorkbenchView.tsx`, 16 in `VersionsDrawer.tsx` (**AA-1201**).

**Redesign idea.** Build the **Pricing home** that also absorbs Readiness (section 5).
- Header: "n of 844 served tours sellable" with a progress bar.
- A step rail (Hotels & services → Supplier rates → FX → Price version approved → Sellable) whose steps are filters.
- The table shows one row per tour, a single "Next step" button and a status chip. Everything else moves to the
  drawer, which becomes deep-linkable (`?tour=&tab=`) at one fixed width.

## 7. `/pricing/policy` — Pricing policy (tabs Parameters / Cancellation fees)

Roles A S C F, not X (`rbac.ts:121`, `pricing_policy.read`). Shots:
1440 top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-policy-1440-light-top.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-policy-390-light-top.webp`),
Cancellation fees (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-policy-cancellation-1440-light.webp`),
Change drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-policy-change-drawer-1440-light.webp`). axe: shell + **15
`empty-table-header`**.

This page is how the standing rule "every threshold editable in admin" is met for Booking. 66 parameters, each with
an explanation, version, approver, Change and History. The problems are form and density, not the concept.

1. **The value editor is free text for every typed value.** Medium-high, **new**.
   - `ValueInput` offers a select for booleans and codes, otherwise a plain `Input` (`policy/_parts/ChangeDrawer.tsx:51-75`).
   - The following are all typed by hand as strings: month-day ("11-01", "08-31"), percentages ("5 %"), day counts,
     traveller bands ("1, 2, 3, 4, 5-7, 8-10, 11+"), day lists ("12-24, 12-31"), code lists ("fx, tax") and a map
     ("VN: VND, others: USD").
   - Validation only happens after submit (`localProblem`, `:40-48`).
   - Code choices are shown as raw values (`label: c`, `:70`).
   - The fix belongs in the kit: a typed field per parameter type (number with unit suffix, percent, month-day picker,
     chip list, key-value rows). The parameter catalog already carries `type`, `minimum` and `maximum`.
2. **15 full DataTables on one page.** Each section (Quotes, Prices, Surcharges, Payments, B2B holds, …) is its own
   table with a "Columns" button, "1-5 of 5", "25 / page" and "Page 1 / 1" (`PolicyView.tsx:375-386`).
   - The page is 13,503 px at 1440 and 24,235 px at 390.
   - 15 header cells are empty (axe).
   - Table chrome on short tables is **1st F8 / Q13**. The policy-specific fix is a settings layout (below). Medium.
3. **15 of 66 parameters are "Not enforced yet", mixed in with live ones.** Low-medium, **new**.
   - KPI "Enforced today 51". The rows carry an orange pill and a sentence like "Not enforced yet: Surcharges after
     confirmation are not built yet".
   - Honest, but a user tuning prices has to read each row to know if the value does anything.
   - Fix: a default "Enforced" filter and a collapsed "Planned (15)" group.
4. **"Agency currency by country = VN: VND, others: USD"** (Payments section, 1440 full capture) conflicts with the
   USD-only standing rule.
   - The parameter is marked "Not enforced yet", so nothing bills in VND from it.
   - It should either read "USD" or be tied to the enabled-currencies setting (AA-1191). Extends **J-02 / J-17**.
5. **Kit `DateField` button detached from its input** in the Change drawer: the "Takes effect on" input is about
   320 px wide and its calendar button sits at the right edge of the row, 140 px away (drawer shot).
   - Same in the holiday drawer (section 9).
   - Cause: the wrapper is a full-width flex row (`ui/core/DateField.tsx:113`), the input does not grow (style at
     `:140`), and the button is `position:absolute; right:4` (`:150-152`).
   - Fix in the **CIS canonical** `frontend/app/_kit/core/DateField.tsx` (`flex: 1 1 auto` on the input), then
     kit-sync. Low, **new (kit)**.
6. Values shown as stored ("11-01", "v1 · since 2026-01-01"), parameter keys in mono under every name. The keys are
   useful for the tech lead but not for sales or finance (66 snake_case keys on screen). Low, **new**.

**Redesign idea.** A **settings page, not a report**.
- A left rail of the 13 sections (sticky; at 390 a section select).
- Each section is a compact definition list with three columns: name + one-line purpose, value in words
  ("1 November", "14 days", "5 %"), and an Edit button.
- The key, approver and version go into an expandable row detail.
- Pending and scheduled changes show as a band at the top of their section.
- A typed editor per parameter type, with the "what happens if" guide kept beside it, as in the current drawer.
- Cancellation fees becomes one section of the same rail rather than a tab.

## 8. `/pricing/seasons` — Seasons

Roles A S C F X (`rbac.ts:124`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-seasons-1440-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-seasons-1440-dark.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-seasons-390-light-top.webp`),
New calendar (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-seasons-new-drawer-1440-light.webp`),
Calendar drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-seasons-calendar-drawer-1440-light.webp`). axe: shell + `heading-order` in
the calendar drawer.

1. **Calendar names come from free-text itinerary phrases.** Medium, **new (data, CIS places)**.
   - Rows read "a hotel in Nasu, Tochigi", "a hotel in Shirahama", "a pre-booked hotel in Arusha" next to "Agra" and
     "Ahangama" (1440 shot).
   - These are destination calendars created by the catalog sync from day-1 places
     (`seasons/_parts/messages.ts:25-35`).
   - The destination name is taken as is (`SeasonsView.tsx:460`, `setName(place.name)`).
   - The place records in CIS hold the phrase, not a destination. Fix at the CIS place/destination source; the
     Booking list could also flag names that start with an article.
2. **329 calendars, almost all with 0 ranges, and no way to find the ones that matter.** Medium, **new**.
   - Every visible row shows "Low · 0 ranges · 0 waiting". The calendar drawer of Agra: "No range: every date takes
     the season of the other dates" (drawer shot).
   - The table has search and "Show: Every change" only. There is no "has ranges", country or "used by n tours" sort,
     although a "Tours" column exists.
3. **The sync card reads as a failure:** "Last run 1 Dec 2026: 0 of 0 tours given a calendar … 242 tours wait for the
   recheck interval". With "Tours without a calendar 242" beside it, a reader cannot tell whether those 242 are a
   problem. Low-medium, **new**.
4. **New calendar: a search box and a separate select for one choice.** "Search a destination" (Input) filters the
   options of "Destination" (Select) below it (`SeasonsView.tsx:450-466`; drawer shot). Use the kit combobox, as the
   CIS admin does. Low, **new**.
5. **Five verbs for maker-checker** across this area. This page uses "Create" (new calendar) and "Ask to change" (the
   season of the other dates, a small outline button beside a select, calendar drawer). See P1.

**Redesign idea.** Lead with **the year**, not the list.
- A 12-month timeline per country: one row per destination calendar that has ranges, coloured low / high / peak /
  festive, with festive bars labelled by their holiday event.
- Below it, "Calendars with no ranges (n)" collapsed, sorted by tours affected.
- The sync status becomes one line under the header: "242 tours without a calendar: 0 can be matched automatically,
  see why".

## 9. `/pricing/holiday-events` — Holiday events

Roles A S C F X (`rbac.ts:125`). Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-holiday-events-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b5-holiday-events-390-light.webp`). axe: shell only.

The cleanest page of the batch: one purpose, one table, a good header sentence ("entered as data each year (no
holiday date is written in code)").

1. **Empty, and the empty state has no action.** "No holiday event yet / Add this year's holidays…" sits under four
   filters that have nothing to filter. The only add button is the header one. The kit `DataTable` supports
   `emptyAction` (`ui/core/DataTable.tsx:124`), and the page does not pass it (`HolidayEventsView.tsx:262-263`).
   Low, **new**.
2. **No event exists while other pages depend on events.** Festive season ranges take their dates from here (seasons
   header), and the policy parameter "Quote validity, festive periods" names Tet, Christmas and New Year. A banner or
   a Pricing-home task "0 holiday events for 2027" would surface this. Low, **new**.
3. New holiday event drawer:
   - dates are typed "dd/mm/yyyy" with the detached calendar button (section 7.5);
   - "Event code" is free text "made from the name", which should be auto-filled and read-only unless edited;
   - the primary is "PROPOSE" (P1).

**Redesign idea.** A **year grid per country**: columns are countries (from the served catalogue), rows are the
year's events.
- "Copy last year's events" is the primary action for a new year, so lunar dates are the only thing to edit.
- The Seasons timeline (section 8) links here from each festive bar.

---

## Cross-page patterns of this batch (build once in the kit)

| # | Pattern | Pages | Where to fix | Coverage |
|---|---|---|---|---|
| P1 | Maker-checker presented five ways. Banners on 2 pages (rules, tiers), header sentences on 4. Submit labels: "Save as pending" (rules, FX, discount, rate card, assortment), "Save" + checkbox "Submit for approval now" (policy), "Propose" (holiday), "Create" (calendar), "Ask to change" (season default), "Add tier" (no pending). The tier select has no pending step at all. | 1, 2, 4, 7, 8, 9 | kit `ProposeDrawer` (title "Propose …", fixed footer "Cancel / Submit for approval", reason field, "who can approve" line) + one `PendingBand` per section; lint: a `FormDrawer` on a pricing route must use it | **new** (J-01 is the tier case) |
| P2 | Typed values entered as free text (policy values, ISO country, tour key, event code, MM-DD) | 4, 7, 9 | kit fields: `PercentField`, `MonthDayField`, `ChipListField`, `CountrySelect`, `TourCombobox`; the policy catalog `type` picks the field | extends **J-13** |
| P3 | Two pages for one question (readiness vs workbench), nine sibling pages with no Pricing home | 5, 6 | Booking `ui/local/nav.tsx` Pricing group (1st M5) + merge readiness into Price setup | extends **1st F2 / M5**, merge is **new** |
| P4 | Unknown-record state: a page renders an empty shell with live actions on a missing id | 4 | kit `PageNotFound` used whenever a detail query returns 404 / no match | **new** |
| P5 | `DateField` calendar button detached when the input has no width class | 7, 9 (+ `AgencyDrawers.tsx:138,251,258` only safe because it passes `inputCls`) | CIS canonical `_kit/core/DateField.tsx`: input `flex: 1` | **new (kit)** |
| P6 | Short tables with full chrome; 15 on the policy page; empty action headers | 2, 7 | DataTable `compact` (no pager under 26 rows, no Columns under 5 columns) + hidden "Actions" header | **1st F8 / Q13**, header = B3 P5 |
| P7 | Arbitrary type sizes: **109** `text-[13px]` + 1 `text-[15px]` in `app/(staff)/pricing` (top: `VersionsDrawer.tsx` 16, `SeasonsView.tsx` 11, `AgencyTiersView.tsx` 10, `ComponentsDrawer.tsx` 10) | all | tokens + codemod + lint | **AA-1201** |
| P8 | Agent-made Dev rows with issue IDs and "SYNTHETIC"/"test" names visible on staff pages | 1, 2 | data cleanup on Dev; seed guard for prod | **new (data)** |

## Standing-rule check (B5)

| Rule | Result | Evidence |
|---|---|---|
| Opens in English | Pass | every capture, locale en-US; one gap: `RULE_LABEL` in `SellExceptionDrawer.tsx:23` bypasses i18n |
| No issue IDs in UI | Copy passes, **data fails** | issue IDs in Dev rows (P8, section 1.3) |
| Built once in the kit | Partial | P1, P2, P5 are per-page today |
| Every threshold editable in admin | Mostly met by `/pricing/policy`; gaps | `REASON_MIN = 20` (`SellExceptionDrawer.tsx:21`), rule drawer defaults 3/3/25 (`PolicyDrawers.tsx:84-88`) |
| Tenants see content only | Not applicable here (staff pages); the Commercial "What the agency sees" preview shows counts only, no scores | commercial shot |
| Every Figma screen | No Figma frame for these 9 pages (post-Figma, AA-1029/1030/1091/1189); the Figma Pricing card is covered by the trip-plan Commercial drawer (`docs/figma-coverage.md:57-83`, not this batch) | figma-coverage |
| USD only | **Fails** in the tariff selector (J-02) and the policy parameter "Agency currency by country" (7.4) | tariff and policy shots |

## Evidence index

- Shots: `../shots/booking-admin/b5-*.webp` (33).
- axe and page metrics per capture (56): [`booking-admin--b5-pricing.axe.json`](booking-admin--b5-pricing.axe.json).
- Lane scripts (not committed): `.tmp-session/S300/uiux-b5-pricing/capture.cjs`, `drill2.cjs`.
