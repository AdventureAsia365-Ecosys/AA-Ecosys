---
id: OPS-08-s300-uiux-journey-booking-staff
title: "S300 full UI/UX audit: booking, contracting and finance staff journeys (AA-Booking admin)"
description: "Live, read-only walk of six AA-Booking staff tasks (price setup, agency tiers and Commercial panel, trip case quote to booking, supplier bank details, audit log, finance views) with steps, clicks, friction, axe results and best-in-class patterns."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-booking-admin, OPS-08-s300-uiux-full-inventory-booking-admin]
---

# Booking staff journeys (S300 full pass, 01/12/2026)

Agent: Claude Code, read-only advisory lane. Nothing was pushed, merged, deployed or written on Dev.

## How this was run

- **Host:** <https://booking.lumiguides.it.com> (Dev), live data, 01/12/2026 09:00-09:45 (UTC+7).
- **Identity:** the Dev E2E Booking staff `e2e-booking@` (role `admin`, 60 capabilities), signed in through the
  company managed login with an e-mail code read from the e2e mailbox under the MFA admin profile (code never
  printed). The lane used its **own** session file: the shared `tools/uat/work/dryrun/.state-booking.json` expired
  while two lanes used it at once (`/login?reason=expired`), so a separate sign-in avoids rotating another lane's
  session.
- **Write guard:** every browser context aborted any non-GET request (Sentry beacons excluded). **0 writes were
  attempted** by the walks; every flow stopped at the confirm / save / send step, which is named in each task.
- **Accessibility:** axe-core 4.x (`apps/AA-Booking/frontend/node_modules/axe-core`) injected on 18 page states
  (tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa). Raw result:
  [`../shots/booking-admin/j-axe-booking-staff.json`](../shots/booking-admin/j-axe-booking-staff.json).
- **Timing:** warm second load per page, `domcontentloaded` → `h1` present and no `aria-busy` (data ready), plus LCP
  and CLS from `PerformanceObserver`; numbers are in the Performance section.
- **Build on, not repeat:** first pass [`../../audit/booking-admin.md`](../../audit/booking-admin.md) (F1-F13, mocked
  data) and the route inventory [`../inventory/booking-admin.md`](../inventory/booking-admin.md). Known items are only
  mentioned where this run adds live evidence. Tags used below: **[AA-1199]**, **[AA-1200]**, **[AA-1201]** = already
  covered by that Linear issue; **[1st Fn]** = first-pass finding not in those issues; **NEW** = not reported before.
- Screenshots (WebP, ≤ 69 KB each): `../shots/booking-admin/j-*.webp`.

## Summary for the tech lead

| # | Task | Screens / nav groups | Clicks to the stop point | Worst friction | Result |
|---|---|---|---|---|---|
| T1 | Set up prices for one tour (Price setup) | 4 screens, 3 nav groups | 4 to the draft step; **+4 clicks and a page change per unmatched hotel or service** (about 50 on a 15-day tour) | Unmatched lines send the user out of the drawer to `/suppliers/new`; 14 repeated block lines with rule codes push the suggestions below the fold | Partial: reached "Save 0 items" (disabled) and "New draft from the prices in force"; stopped |
| T2 | Agency tier and Commercial panel | 3 screens | 6 (tiers → Agencies tab → Assortment → tariff) | The tier select **writes on change**, no confirm, no second person, while the Commercial panel says "Every change needs a second person" | Done to the stop point ("New assortment rule", tier change) |
| T3 | Trip case from quote to booking | 5 screens | 9 to the first supplier request; **+2 per supplier line** (7 lines open on TC-000040) | No bulk "request all"; disabled "Generate from approved version" without a reason; quote, case and proposal list use 3 different action sets | Partial: stopped before "Mark as requested" |
| T4 | Supplier bank details | 3 screens + drawer | 6 + 9 fields | Currency and country are free text ("3 letters", "2 letters") in a USD-only product | Stopped before "Send for approval" |
| T5 | Audit log: who entered a bank account | 2 screens | 5 (or 3 with a search) | Diff shows raw field and enum keys (`status`, `pending → inactive`) | Done |
| T6 | Finance views (bills, settlement, profit) | 3 pages in 2 nav groups | 2 per page | Same page called "Settlement" (nav, breadcrumb) and "Agency billing" (h1); VND amounts next to USD | Done (read only) |

Biggest wins, in order: **(1)** put the tier change behind the same maker-checker as the rest of the Commercial
panel (J-01); **(2)** one currency list from the AA-1191 setting everywhere (J-02); **(3)** make the price setup drawer
a work surface that never leaves the page (J-04, J-05); **(4)** bulk supplier requests on a case (J-09).

## T1. Set up prices for a tour (contracting)

**Path walked:** Dashboard → "Open the price setup" → search "Halong" → row "Hotels & services" (drawer) → scroll the
day suggestions → "Versions" tab → close → search "Tropical" → "Open" (lands on Catalog › Trip plans).

| Step | Screen | Clicks | Observation |
|---|---|---|---|
| 1 | Dashboard, Price setup progress card | 1 | "2 of 844 tours ready to buy", tiles "Need hotels and services 841", "Ready to sell 1" (j-ps-00 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-ps-00-dashboard-price-progress-1440-light.webp`)) |
| 2 | Price setup list | 1 + typing | KPIs "Trip plans 893", "Ready to sell 2", "Need hotels and services 890" (j-ps-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-ps-01-workbench-kpis-1440-light.webp`)); search narrows to 1 row |
| 3 | Hotels & services drawer | 1 | 14 lines "Night N has no hotel (N1)", then 14 checkboxes "Night N: no hotel needed", then the day suggestions; footer button "SAVE 0 HOTEL AND SERVICE ITEM(S)" disabled (j-ps-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-ps-02-drawer-nights-1440-light.webp`)) |
| 4 | Day suggestions | scroll | Every line "No match" with two links, "Create supplier" → `/suppliers/new` and "Hotels"/"Services" → list page (j-ps-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-ps-03-drawer-no-match-1440-light.webp`)) |
| 5 | Versions tab | 1 | Drawer widens and its title changes from "Hotels & services · …" to "Prices · …"; "No published version", button "New draft from the prices in force" (**stop: write**) (j-ps-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-ps-04-drawer-versions-1440-light.webp`)) |
| 6 | "Open" on a ready tour | 1 | Lands on `/catalog/trip-plans/<uuid>`; sidebar switches to Catalog (from CIS) › Trip Plans; back arrow goes to Trip plans, not to the filtered price setup (j-ps-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-ps-05-open-lands-in-catalog-1440-light.webp`)) |

Count: **4 clicks** from the dashboard to the first write (draft version). The full job for an unpriced tour then
needs, per unmatched line: "Create supplier" (leave the page) → fill the supplier form → back to Price setup (sidebar
Supply → Price setup, 2 clicks) → search again → reopen the drawer: **at least 4 clicks and one full page change per
line**, because the drawer state is not in the URL (`/pricing/workbench?q=Halong` after opening it). The walked 15-day
tour had about 50 "No match" lines (3-4 per day). Then a second person approves the version (dashboard tile "Price
versions to approve"), then "Make sellable" lives on the trip plan page in another nav group.

### Friction

- **J-03 NEW — one label, two meanings, two denominators.** The dashboard tile "Ready to sell" counts the step
  `make_sellable` (`frontend/lib/myWork.ts:254`), the workbench KPI "Ready to sell" counts finished tours (`step_done`,
  `app/(staff)/pricing/workbench/_parts/messages.ts:23`, `:93-94`, where `make_sellable` is "Make sellable"). Live: 1 vs 2
  for the same data. The dashboard says "of 844" (served plans, `MyWorkBand.tsx:187`), the workbench "Trip plans 893",
  with no note that 49 plans no agency is served. Shots j-ps-00 vs j-ps-01.
- **J-04 NEW — the drawer opens on 28 lines of night bookkeeping.** `NoHotelNights.tsx:39-43` prints one line per
  finding with the internal rule code (`({f.rule})` → "(N1)", "(N2)"), then `:73-78` one checkbox per night. On a
  15-day tour the first screen is 14 identical block lines; on the phone the first two screens
  (j-m-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-m-01-price-drawer-390-light.webp`)). The nights form has its own save path while the
  footer button saves the items: two saves in one drawer. Footer label "SAVE 0 HOTEL AND SERVICE ITEM(S)"
  (`messages.ts:181`) is uppercase **[AA-1199 Q11]** and uses "(S)".
- **J-05 NEW — "No match" sends the user away.** `ComponentsDrawer.tsx:315` links to `/suppliers/new`, `:318` to
  `/hotels` or `/services`; there is no inline "find an existing hotel" picker or "create and attach" sheet, and the
  drawer is not deep-linkable, so the user loses the tour and the day.
- **J-06 NEW — "Open" leaves the Price setup area.** `WorkbenchView.tsx:257` links to the Catalog trip plan; the page
  shows three different prices for the same tour: workbench "370.00 USD RRP for 2", trip plan "Price from 370.00 USD
  per person" and "Price hint from 400.00 USD per person" (j-ps-05), tariff "292.21 USD" agency price and "Retail (RRP)
  370.00 USD" (j-at-03).
- **J-07 NEW (low) — Versions tab:** the drawer width and title change between the two tabs (j-ps-02 vs j-ps-04);
  "New draft from the prices in force" is offered when the tab says there are no prices in force.
- Known, live-confirmed: rows of 1-6 check lines with three text links **[1st F4]**; nav group headers
  **[AA-1199 Q4]**.

### What best in class does

- **Wetu** builds an itinerary as six ordered steps with a completion tick per step
  (`../../research/travel-b2b-market.md` §1, §3 "Itinerary"): one progress bar per tour ("4 of 7") and the next step as
  the only primary button, instead of 14 repeated lines.
- **Linear** keeps any filtered list and an open item in the URL and saves views (`../../research/b2b-patterns.md` §1);
  Vercel's guideline "URL is state: open panels are deep-linkable" (§6). Put `?tour=<key>&tab=components` in the URL so
  Back and "Create supplier" return to the same drawer.
- **NN/g data tables** (b2b-patterns §1): side panel for row detail, actions in place. A "No match" line should offer
  "Pick hotel" (search existing HTL- codes inline) and "New hotel" (a nested sheet that returns the new code), never a
  page change.
- **Fix in the kit, once:** the drawer-with-tabs width belongs to the kit `Drawer` (fixed width per drawer, not per
  tab). Group findings ("Nights 1-14 have no hotel") in the page.

## T2. Agency tier and Commercial panel (contracting / B2B)

**Path walked:** Supply → Agency tiers → "Agencies" tab → row "E2E Pilot Rehearsal Travel" → "Assortment" →
Commercial panel → back → "View tariff".

| Step | Screen | Clicks | Observation |
|---|---|---|---|
| 1 | Sidebar Supply → Agency tiers | 2 | Maker-checker banner; tabs Tiers / Agencies / Rate cards |
| 2 | Agencies tab | 1 | Each row has an inline **Tier select** and two links "View tariff", "Assortment" under a column called "Commercial" (j-at-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-at-01-agencies-inline-tier-1440-light.webp`)) |
| 3 | Assortment → Commercial panel | 1 | h1 "Commercial: E2E Pilot Rehearsal Travel", browser tab "Agency commercial terms · Booking"; "Every change needs a second person"; pending rule with "Approve" (**stop: write**); "New assortment rule" (**stop**) (j-at-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-at-02-commercial-1440-light.webp`)) |
| 4 | View tariff | 1 (+ Back) | Currency select USD, EUR, GBP, AUD, SGD, VND (j-at-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-at-03-tariff-currencies-1440-light.webp`)) |

**First-pass F1 is fixed live:** `/pricing/agency-tiers/commercial` opens for an admin (load to data-ready 1.3 s), so
Dev runs AA-Booking #359 or later.

### Friction

- **J-01 NEW, high — the tier select writes on change, with no confirm and no second person.**
  `AgencyTiersView.tsx:236-241`: `onChange={(e) => moveTier.mutate(…)}`; `moveTier` (`:117-124`) calls
  `setPartnerTier` directly and shows a success toast. A stray keyboard arrow on a focused select changes an agency's
  discount. The Commercial panel, which shows that tier under "Price terms", says "Every change needs a second
  person" (`CommercialView.messages.ts:37`), and the Agency tiers banner says new discounts and rate cards are
  maker-checker; only the audit log records the tier change (`AgencyTiersView.messages.ts:70`). Not exercised (write);
  evidence from code plus the live control in j-at-01.
- **J-02 NEW, high (standing rule "USD only") — currency lists are hard-coded per page.** Tariff:
  `TARIFF_CURRENCIES = ["USD","EUR","GBP","AUD","SGD","VND"]` (`lib/api/agencyPricing.ts:240`), shown live with "(no FX
  rate today)" on three of them (j-at-03). Trip case fields: `CURRENCIES = ["USD","EUR","GBP","AUD","SGD"]`
  (`app/(staff)/cases/_parts/fields.tsx:15`). B2B desk: `["USD","EUR","VND"]`
  (`app/(staff)/b2b-desk/_parts/AgencyBookingsTab.tsx:64`). Only agency billing reads the enabled-currencies setting
  (AA-1191, `backend/app/agency_billing/currencies.py:47`). Live finance pages also show VND amounts (T6).
- **J-08 NEW, medium — four names for one thing, no way back.** Column "Commercial", link "Assortment"
  (`AgencyTiersView.tsx:294`, `:302`), h1 "Commercial: …", tab title "Agency commercial terms". The Commercial and
  tariff pages have no in-page back link or breadcrumb to the agency row (topbar shows only "Booking / Agency tiers",
  j-at-02, j-at-03). "Tours in its tariff" shows "—" while the tariff page lists 2 tours in 14 rows (j-at-02 vs j-at-03).
- **J-08b (low):** the tariff repeats the full tour title and country on all 7 band rows of a tour (j-at-03), so 2
  tours fill 14 tall rows; group rows by tour.
- Known: banner sentence join "…later date.B2B rule…" **[AA-1200 Q10]**; full table chrome on short tables
  **[1st F8 / Q13]**.

### What best in class does

- **Hidden vs disabled and confirm** (b2b-patterns §10, §4): destructive or money-moving changes get a confirm or an
  Undo (Vercel guidelines); Atlassian uses a modal only for a short required task. Here: the select opens a "Change tier"
  dialog with effective date and reason, and the change enters the same pending/approve flow as rate cards.
- **Bókun** keeps per-channel / per-reseller price catalogues as one object with layered rules
  (travel-b2b-market §1, §3 "Pricing"): one "Commercial" page per agency holding tier, cards, assortment and tariff as
  tabs, one name in nav, link, h1 and title.
- Currencies: one kit/app hook that reads the AA-1191 enabled list; every currency select uses it (USD only today).

## T3. Trip case from quote to booking (sales / operations)

**Path walked:** Sales → Trip Cases → TC-000040 ("Supplier confirming", B2B agency booking) → tabs Overview, Proposals,
Suppliers, Checks, Activity → proposal V1 builder → Preview → Proposals list.

| Step | Screen | Clicks | Observation |
|---|---|---|---|
| 1 | Sidebar Sales → Trip Cases | 2 | Saved tabs All 41 / Mine / Unassigned / Pre-sale 9 / Closed 14 |
| 2 | Case TC-000040 | 1 | Header: 4 equal secondary buttons (Assign, Edit details, Confirmation, Vouchers), 4-column phase checklist, tabs start at y ≈ 400 px (j-tc-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-tc-01-case-header-1440-light.webp`)) |
| 3 | Proposals tab → V1 builder → Preview | 3 | "Approved: this version is locked"; preview "OPEN BUILDER" |
| 4 | Suppliers tab | 1 | "Suppliers 3/10"; 7 lines "To request"; "GENERATE FROM APPROVED VERSION" disabled (j-tc-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-tc-02-supplier-bookings-1440-light.webp`)) |
| 5 | Row menu "…" | 1 | Mark as requested / Voucher details… / Cancel booking… (**stop: write**) |
| 6 | Proposals list (Sales → Proposals) | 1 | 4 icon-only buttons per row (j-tc-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-tc-03-proposals-icons-1440-light.webp`)) |

Count: **9 clicks** from the sidebar to the first supplier request; each further line needs the row menu and the
item (**2 clicks**), so the 7 open lines of TC-000040 take **14 more clicks** and 7 confirmation-ref entries later.
Each tab change keeps the 400 px header, so the tab content starts below the fold at 1440 × 900 (j-tc-02 is scrolled).

### Friction

- **J-09 NEW, medium — no bulk on supplier lines.** The Supplier bookings table has no row selection; the only
  per-line path is the "…" menu. "Generate from approved version" is disabled when nothing is left to generate
  (`SuppliersTab.tsx:303`, `bookable.length === 0`) with no visible reason.
- **J-10 NEW, low — the header does not say what to do next.** For "Supplier confirming" the obvious next action
  ("Chase 7 suppliers") is not in the header; the phase checklist ticks "Discovery" and "Proposal sent" for an agency
  booking that came from the CRM (plausible: these phases did not happen for this source).
- **J-11 NEW, low — Proposals list actions:** "Open builder" uses a pencil icon, so a locked, approved version looks
  editable; "New version" and "Delete" are disabled icon buttons whose reason lives only in a hover `title`
  ("Only a draft can be deleted"; nothing for a closed case) (`app/(staff)/proposals/page.tsx:237-260`, same pattern
  in `cases/[code]/ProposalsTab.tsx:98`); every row's Trip column says "Custom" although the version is the catalog
  tour (j-tc-03).
- **J-12 [1st F9] — phone:** tabs overflow with a cut "Check…" label and no scroll cue
  (j-m-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-m-02-case-390-light.webp`)); the Suppliers tab measured 7,500 CSS px tall at 390 px.
- Known: generic browser title "Booking · Adventure Asia" on `/cases`, the case, `/proposals`, the builder
  **[AA-1199 Q6]**; uppercase buttons "NEW PROPOSAL", "OPEN BUILDER", "GENERATE…" **[AA-1199 Q11]**; one-line stepper
  **[1st F12]**.

### What best in class does

- **Lemax operations** (travel-b2b-market §1, §3 "Booking status"): a central overview of unconfirmed reservations,
  supplier YES/NO confirm links, assigned vs unassigned per employee. For AA: select lines → "Send requests (7)" →
  each supplier gets one message; the case header shows "7 waiting for suppliers · oldest 6 d" with one primary button.
- **Viator** confirmation types with a visible time box for pending requests (same file §3): the line status shows
  "Requested 2 d ago · answer due in 1 d", with the window from an admin setting (standing rule: thresholds editable).
- **NN/g + Carbon tables** (b2b-patterns §1): inline only 1-2 row actions, checkbox + batch bar for the rest; disabled
  actions explain why in text, not hover (Smashing "hidden vs disabled", §10).

## T4. Supplier bank details (finance / contracting)

**Path walked:** Supply → Suppliers → search "hotel" → supplier row → "Bank accounts" tab → "Enter bank account"
drawer; a supplier with a pending change (SUP-000019) for the read view.

| Step | Screen | Clicks | Observation |
|---|---|---|---|
| 1 | Sidebar Supply → Suppliers, search | 2 + typing | 1 row |
| 2 | Supplier → Bank accounts tab | 2 | Profile tab has "Legal and payment" (method Bank transfer) but the account lives on a separate tab |
| 3 | Enter bank account | 1 | 9 fields; "Currency (3 letters)", "Bank country (2 letters)" free text; "SEND FOR APPROVAL" (**stop: write**) (j-sb-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-sb-02-bank-form-1440-light.webp`)) |
| 4 | Pending account (SUP-000019) | – | "Payouts to this supplier are paused until the bank account change is decided"; entered 24 Nov, still waiting on 01/12; only the business owner approves (j-sb-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-sb-01-bank-pending-1440-light.webp`)) |

Count: **6 clicks + 9 fields** to the send step. The control design is strong: masked number, call-back rule,
payout pause, reason required, and the entry shows in the supplier's Recent activity and the audit log.

### Friction

- **J-13 NEW, medium — free-text codes where the app already has lists.** `SupplierBankTab.messages.ts:43-44`
  ("Currency (3 letters)", "Bank country (2 letters)"); the supplier form one tab away uses a Country select with
  names (Edit supplier). With USD only, currency should default to USD and be locked unless the AA-1191 setting
  enables more.
- **J-14 NEW, low — pending change has no age or nudge.** The card shows the entry time but not "waiting 7 days";
  payouts stay paused. The My work tile exists only for holders of `supplier_bank.approve`
  (`backend/app/my_work.py:22`), so the admin who entered it sees nothing on the dashboard (j-ps-00 tiles).
- Known: uppercase "ENTER BANK ACCOUNT", "DEACTIVATE" **[AA-1199 Q11]**.

### What best in class does

- **Stripe** settings for payouts and the Vercel/Atlassian message rules (b2b-patterns §4, §6): a section message
  above the affected area with age and owner ("Waiting for the business owner since 24 Nov · payouts paused"), and a
  "Remind approver" action.
- **Forms** (b2b-patterns §2, Baymard/Vercel): pickers for constrained values (`type`, `inputmode`, select), validate on
  blur; the kit `Field` already wires labels and errors.

## T5. Audit log: who entered a supplier's bank account

**Path walked:** Admin → Audit Log → Record type "Supplier" → "Show changes" on the first entry; also `?q=bank` and
`?q=SUP-000019`.

Count: **5 clicks** (2 nav + select + option + Show changes), or 3 with a typed search. Search by code and by word
works (`?q=bank` → "Showing 2 entries", both bank entries).

### Friction

- **J-15 NEW, low — raw keys in the diff and descriptions.** The change table shows field `status`, values
  `pending → inactive` (j-al-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-al-01-audit-diff-1440-light.webp`)); a trip case entry reads
  "pre_departure -> on_trip (automatic: travel dates, 2026-12-01)" and a trip plan record is labelled "tour 07d2d49d".
  The Record type list (25 types) has no "Supplier bank account", so bank entries hide under "Supplier".
  "Reset filters" turns red when a filter is set (j-al-01) while other pages show it grey (j-ps-01).
- Known: "By" glued to the name ("ByE2E owner") **[AA-1200 Q10]**; 4-line entries and no day grouping **[1st F10]**.

### What best in class does

- **Vercel Activity Log** (b2b-patterns §9): who, what event, when (exact time on hover), newest first, filter by
  person and type; **Stripe Workbench** links each entry to the related objects. Map field keys and enum values to the
  same labels the forms use (one label map per record type, kit-owned audit renderer shared with CIS).

## T6. Finance views (supplier bills, agency settlement, profit)

**Path walked:** Operations → Supplier bills; Operations → Costs & profit (Profit, Departure costs, Purchase orders);
B2B → Settlement (Invoices, Payments to approve, Agencies, Settings).

Count: **2 clicks per page**, 3 pages in **2 nav groups** (Operations and B2B). Every page loaded to data-ready in
1.2-1.4 s.

### Friction

- **J-16 NEW, medium — one page, two names.** Nav B2B › "Settlement" (`ui/local/nav.tsx:85`) and topbar breadcrumb
  "Settlement" open a page whose h1 is "Agency billing"; nav "Partners" (`nav.tsx:78`) opens the same page on another
  tab (j-fi-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-fi-02-settlement-vs-agency-billing-1440-light.webp`)). A finance person's three
  pages sit in two groups.
- **J-17 NEW, medium — currency (USD-only rule).** Profit shows "158.56 USD / 3,964,000 VND" for TC-000034
  (j-fi-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/j-fi-01-profit-1440-light.webp`)); the November tour-settlement draft for the same
  agency is "8,432,300 VND" (j-fi-02). Either VND is enabled in the CIS currency setting (then this is correct) or the
  drafts predate AA-1191; not checked against the setting in this read-only run.
- **J-18 NEW, low — profit columns.** "Planned cost", "Billed cost" and "Best cost … From the quote" side by side
  (j-fi-01): finance has to know the precedence rule written in the section text. 29 "Drafts to issue" have no
  "Issue selected" bulk action (j-fi-02).
- Known: `/billing` browser title generic **[AA-1199 Q6]**; "RUN DRAFTS", "ENTER BILL" uppercase **[AA-1199 Q11]**.

### What best in class does

- **Stripe** sidebar puts the primary money objects together (Balances, Transactions, Customers) and its Home
  surfaces items that need action (b2b-patterns §6, §7): one **Finance** group (Supplier bills, Agency billing,
  Costs & profit, Purchase orders) with the page named the same in nav, breadcrumb and h1.
- **Lemax sales** "filters for unpaid reservations" and purchase/payment history per agent (travel-b2b-market §1).
- One "Cost" column with a source chip (Billed / Planned / Quote) instead of three numbers.

## Accessibility (axe-core, 18 page states, live)

| Rule | Impact | Nodes | Where | Status |
|---|---|---|---|---|
| `color-contrast` | serious | 7 on every page | sidebar nav group header labels (`button[aria-controls] > span`) | **[AA-1199 Q4]** live-confirmed |
| `target-size` | serious | 1 on every page | a sidebar nav group header button below 24 px without spacing | NEW evidence for **[AA-1199 Q4]** (add 24 px min height) |

No other violation on the page bodies, the open drawers (price setup, bank form), the Commercial panel, tariff,
case, builder, audit log or finance pages. axe does not judge the J-04 and J-11 issues (meaningful order and
disabled-reason discoverability); they are manual findings.

## Performance (warm load, 1440 × 900, light)

| Page | DOMContentLoaded | Data ready | LCP | CLS | API calls |
|---|---|---|---|---|---|
| `/` dashboard | 647 ms | 1.69 s | 636 ms | **0.169** | 9 |
| `/pricing/workbench` | 508 ms | 1.91 s | 512 ms | 0 | 3 |
| `/pricing/readiness` | 503 ms | 1.50 s | 504 ms | 0.009 | 3 |
| `/pricing/agency-tiers` | 496 ms | 1.32 s | 500 ms | 0.013 | 6 |
| Commercial panel | 482 ms | 1.34 s | 484 ms | 0 | 7 |
| `/cases` | 507 ms | 1.26 s | 520 ms | 0 | 5 |
| `/cases/TC-000040` | 501 ms | 1.40 s | 1,212 ms | 0 | 6 |
| `/suppliers` | 477 ms | 1.26 s | 480 ms | 0.078 | 6 |
| `/audit-log` | 470 ms | 1.20 s | 468 ms | 0 | 4 |
| `/finance` | 489 ms | 1.25 s | 492 ms | 0 | 3 |
| `/agency-billing` | 496 ms | 1.36 s | 500 ms | 0.001 | 4 |

Fast enough everywhere. The dashboard's CLS 0.169 is above the 0.1 "good" line (tiles and the price setup card
arrive in steps); covered by the Web Vitals gate of **[AA-1201]**; reserve tile heights in the kit `KpiTile` skeleton.
Every page logs a CSP error for `fonts.googleapis.com` **[AA-1199 Q15]**.

## New findings, ranked

| ID | Finding | Impact / effort | Where to fix (one place) |
|---|---|---|---|
| J-01 | Tier select writes on change, no confirm, outside maker-checker | high / S-M | Booking `AgencyTiersView.tsx:236-241` + backend tier route; reuse the pending/approve flow of rate cards |
| J-02 | Hard-coded currency lists (tariff 6, case 5, B2B desk 3) vs USD-only + AA-1191 setting | high / S | One `useEnabledCurrencies()` in Booking `ui/booking/fxInForce*` read by every select; lint ban on literal currency arrays |
| J-05 | "No match" lines leave the drawer; drawer not in URL | high / M | Workbench drawer: inline pick-existing + create sheet; `?tour=&tab=` in URL |
| J-04 | Drawer opens on 14 repeated block lines with rule codes + 14 checkboxes | medium / S | `NoHotelNights.tsx`: group ranges, drop `(rule)`, nights form collapsed, one save |
| J-03 | "Ready to sell" means two steps; 844 vs 893 unexplained | medium / S | `lib/myWork.ts:254` label "Ready to make sellable"; card says "of 844 served (49 not served)" |
| J-09 | No bulk supplier requests; disabled Generate without reason | medium / M | Kit DataTable selection + batch bar (exists, `_kit/core/DataTable.tsx`), enable on Supplier bookings |
| J-16 | Settlement vs Agency billing naming; finance split over 2 groups | medium / S | Booking `ui/local/nav.tsx:76-87` |
| J-17 | VND amounts in profit and agency drafts | medium / S (check) | Verify against the AA-1191 setting; if USD only, hide via the setting |
| J-08 | Commercial: 4 names, no back link, "Tours in its tariff —" | medium / S | CommercialView + PageFrame `breadcrumbs` (kit already supports) |
| J-13 | Bank form free-text currency/country | medium / S | `SupplierBankTab`: kit country select + currency from J-02 |
| J-06 | Price setup "Open" jumps to Catalog; three price labels for one tour | low-medium / S | Open the trip plan in a drawer or keep the Price setup nav active; one price vocabulary (agency price / RRP) |
| J-10 | Case header lacks the next action | low / M | Case header: one primary "next step" button per status |
| J-11 | Proposal row icons: edit on locked, hover-only reasons, Trip "Custom" | low / S | Kit `RowMenu` + visible disabled reason |
| J-14 | Pending bank change has no age/nudge for the enterer | low / S | Bank card age + "Remind approver" |
| J-15 | Audit diff raw keys; no bank record type; red Reset | low / S | Label map per record type in the audit renderer |
| J-07 | Versions drawer width/title jump; "from the prices in force" with none | low / S | Kit `Drawer` fixed width; copy |
| J-18 | Three cost columns; no bulk issue of 29 drafts | low / M | Profit: one cost + source chip; agency invoices batch Issue |

Standing rules checked: product UI opened in English (EN selected by default, all walks); no issue IDs in the UI
chrome (issue IDs seen only inside synthetic Dev data names such as "SYNTHETIC S290 AA-1149 …", which is seed data,
not product copy); Booking-only fixes above stay in Booking pages, cross-cutting ones (drawer width, disabled reasons,
row selection, nav group header) go to the CIS canonical kit `frontend/app/_kit/core` (ADR 0016); thresholds such as a
supplier-answer window (J-09) must be admin settings.

## Stop points (writes not made)

New draft from the prices in force (T1), Save hotel and service items (T1), tier select change and New assortment rule
/ Approve (T2), Mark as requested (T3), Send for approval of a bank account (T4). The route guard logged 0 blocked
writes for the walks.
