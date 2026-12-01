---
id: OPS-08-s300-uiux-full-crm-web-7-settings-commercial-data-ai
title: "S300 full UI/UX audit: CRM web, batch 7 (Settings: commercial, data and AI)"
description: "Page-by-page audit of the twelve commercial, data and AI settings routes of the AA-Partner CRM web (Agreements, Payments, Pricing, Cancellation, Proposal lines, Tags, Travel, Add-ons, Trip planner, AI, Data and privacy, Access log)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 7: Settings, commercial, data and AI (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 ~13:15-13:45 (UTC+7). Identities from
  `tools/uat/lib/crm-signin.cjs` (saved partner-pool sessions; RA re-signed by the helper, no code printed): `A` = owner
  and `B` = assistant of the synthetic agency "Lữ hành Sen Vàng" (100 agreement versions, 200 trash items, 16 exports,
  26 data requests, 1 price rule, no cancellation policy, no Trip planner), `RO` = owner and `RA` = agent of "E2E Pilot
  Rehearsal Travel" (Trip planner active, 5 delivered leads). A read-only BFF probe (GET only) picked the identities.
  The saved `A` session carried a Vietnamese UI cookie at 09:34 (an earlier attempt captured `Thoả thuận`, `Giá bán`);
  this run set `aa_crm_locale=en-AU` **in the browser context only**, so every page was audited in English.
- **No writes.** Every non-GET request was aborted in the browser and logged. The only blocked request was the Sentry
  envelope `POST /api/<project>/envelope/` (a browser error report) once per context for A, B and RO; nothing reached
  Dev. Opened but not saved: the AI "Add voice" form. Not pressed: Save / Publish / Delete / Retire / Restore / Place
  hold / Export / Log request / Connect / Create a key / Request Trip planner / Allow AA support.
- **Captures:** 52 page loads: 1440 light for every page (owner), 390 light for nine pages plus the owner Trip planner,
  **Payments and Data 1440 dark**, the assistant on all twelve, the agent on eight, the pilot owner on Trip planner /
  Add-ons / Agreements / Cancellation / Data. One headless browser at a time (`free -h` before: 6.0-6.4 GiB available),
  closed after each run. axe-core (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, `best-practice`) on every
  capture, plus title, `h1`, headings, font sizes, text under 12 px, targets under 24 px, currencies, raw ids on the
  page, failed requests, DOMContentLoaded / network idle, and the focus style of the first three fields. Compact results
  (no page text, no e-mail): [crm-web--batch-7-settings-commercial-data-and-ai.axe.json](crm-web--batch-7-settings-commercial-data-and-ai.axe.json).
  Key shots: `../shots/crm-web/b7-*.webp` (20 files, all under 100 KB). E-mail addresses were replaced in the DOM before
  each shot.
- **Code:** AA-Partner `origin/main` `55eff7f8` (exported with `git archive` to the scratchpad). Paths are relative to
  `apps/AA-Partner/web/` unless they start with `api/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md), which covered only the
  Settings index: "14 single-link cards in one 620 px column", line 191), the README plan ([../../README.md](../../README.md)),
  the system inventory ([../system/inventory.md](../system/inventory.md): `Breadcrumb` and `ReadOnly*` unused by the
  CRM, lines 77, 91, 100) and batch 5 X-5 (kit `Switch` label). Already filed, tagged and not argued again:
  **[AA-1199]** kit quick wins (Q3 focus ring, Q4 nav group labels, Q6 title, Q7 toast, Q8 route states, Q11
  uppercase, Q14, Q15 fonts CSP), **[AA-1200]** copy Q9/Q10, **[AA-1201]** type and spacing tokens + lint + axe in
  CI. Unfiled README / inventory items are tagged by number (K5, K9, M7, M11).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page, 1440 light and dark, all roles | `color-contrast` serious 4-6 nodes, all in the shell: sidebar group titles and the agency card role line 11 px `#8A929D` on `#2A333E` 4.06:1 (dark: on `#222C38` 4.49:1) **[AA-1199 Q4]**. No page-body contrast failure in this batch. |
| `/settings/data` owner (1440 light, dark, 390; also the pilot owner) | + **`select-name` critical 1**: the Legal-hold reason `<select>` has no label at all (`components/settings/DataLifecycleView.tsx:185`); the scope `<select>` next to it is labelled "Legal holds", the panel title, not "Applies to" (line 175). + `empty-table-header` minor 1: the trash actions column `header: ""` (line 304). **New.** |
| Every 390 capture | none except Data (`select-name`) |

Measured, not flagged by these tags: every tab is titled "Adventure Asia Partner" **[AA-1199 Q6]**; the Google Fonts
CSP console error on every load **[AA-1199 Q15]**; the focus outline is `2px solid #DB9628` on white cards
(about 2.3:1, under the 3:1 of SC 1.4.11) **[AA-1199 Q3]**; text under 12 px: Data 77 nodes (136 at 390), Payments 27,
Tags 15 (the 11 px uppercase `Panel` titles and badges, **[K5]**, **[AA-1201]**); targets under 24 px: the native
Payments radios **13 x 13 px** (`components/ledger/PaymentsView.tsx:122,133`, raw `<input type="radio">` instead of
kit `Radio`, 16 px), the "← Settings" link (20 px high) on every page. No horizontal page overflow on any capture.

## Batch-wide findings (new evidence)

### X-1. Destructive and legal actions fire on the first click (high, S)
Seven one-click actions in this batch, none with a confirm or Undo:
- **Publish an agreement** (legal text travellers sign): `components/settings/AgreementsView.tsx:83`.
- **Delete a client** archived for inactivity (permanent erasure of a traveller): `components/settings/DataLifecycleView.tsx:222`.
- **Release a legal hold**: same file line 155.
- **Delete / Retire a cancellation policy** version: `components/settings/CancellationPoliciesView.tsx:175,205`.
- **Delete a price rule**: `components/proposals/PricingSettingsForm.tsx:132`; **delete a proposal line**:
  `components/settings/InclusionLibraryView.tsx:154`; **delete visa guidance**: `components/travelOps/TravelSettingsView.tsx:126`;
  **delete an AI voice**: `components/settings/AiVoicesPanel.tsx:114`.
- **"Stop using"** the payment method printed on invoices: `components/invoices/PaymentMethodsForm.tsx:69`;
  **"Use the default colours"** on the Trip planner saves at once (`components/settings/TripPlannerModuleView.tsx:271`).

In the same batch the kit `ConfirmModal` is already used for tag delete (`components/tags/TagsSettings.tsx:68-79`) and
webhook key rotation (`TripPlannerModuleView.tsx:348`), and Data's own offboarding uses a typed erase. Do: one rule in
the kit, not per page: an action that erases, publishes legal text or changes what clients are charged uses
`ConfirmModal` naming the object and the consequence; reversible removals (trash) use a toast with Undo **[AA-1199
Q7]**. Not filed (batch 5 X-3 raised the same gap on Suppliers / Services).

### X-2. Five ways to say "owner only" (medium, S, kit)
Montage: b7-assistant-owner-only-montage (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-assistant-owner-only-montage.webp`) (assistant `B`).
- Muted paragraph under the title: Payments, Pricing, Agreements (`app/(crm)/settings/payments/page.tsx:50`,
  `pricing/page.tsx:30`, `agreements/page.tsx:36`).
- Plain body-colour paragraph: Add-ons, Trip planner (`add-ons/page.tsx:32`, `add-ons/trip-planner/page.tsx:28`).
- Centred `EmptyState` with an icon: Access log (`access-log/page.tsx:33`).
- The **subtitle is replaced** by the owner-only sentence, so non-owners lose the explanation of the page:
  Cancellation, Tags, Travel, Proposal lines (`cancellation/page.tsx:27`, `tags/page.tsx:27`, `travel/page.tsx:31`,
  `inclusions/page.tsx:30`).
- A note inside a panel: AI, Data (`components/settings/AiSettingsView.tsx:142`, `DataLifecycleView.tsx:111`).

Copy also misleads: "Only the owner changes payment settings" (`lib/i18n.ts:1711`) shows on a page where the assistant
cannot **see** anything; Agreements says "read all", but non-owners get only the version labels ("Booking terms:
e2e-mx4ajvqi"), never the text they would need to answer a client (`agreements/page.tsx:38-44`). The kit already has
`ReadOnlyProvider` / `WriteOnly` / `ReadOnlyNote` (`app/_kit/core/ReadOnly.tsx:21-36`), used by no CRM page
([inventory](../system/inventory.md) line 77). Do: one kit `RoleGate` state (icon, "Only the agency owner can see /
change this", who the owner is, one action "Ask the owner" or a link to the read-only view) and `ReadOnlyProvider` for
pages that are readable but not writable, so fields render disabled with the values visible instead of disappearing.

### X-3. Every settings page hand-rolls its frame, feedback and fields (medium, M, kit)
Counted in the 22 components behind these pages (4,177 lines): **334 inline `style={{}}` objects, 160 raw `fontSize`
values in six sizes** (94 x 13, 44 x 12.5, 16 x 12, 3 x 13.5, 2 x 14, 1 x 11.5), **22 raw form elements** (7 `<select>`,
14 `<input>`, 1 `<textarea>`, with three local `field` style objects: `AgreementsView.tsx:15-25`, `PaymentsView.tsx:17-26`,
`DataLifecycleView.tsx:27-36`), **15 components with their own `message` state** and **25 inline `role="status"` /
`role="alert"` paragraphs**, **0 uses of the kit `useToast`**. Each page re-types the back link
(`<Link style={{ fontSize: 13 }}>← Settings</Link>`, e.g. `payments/page.tsx:41-43`) instead of the kit `Breadcrumb`,
and the max width varies per page: 820 (eight pages), 900 (`tags/page.tsx:23`), 960 (`add-ons/trip-planner/page.tsx:47`),
980 (`data/page.tsx:46`, `access-log/page.tsx:47`). Two section-header styles sit side by side: the CRM-local
`Panel` with an 11 px uppercase title (`components/PageTitle.tsx:26-40`) on eleven pages and the kit `Section` with a
sentence-case title on Trip planner only (b7-tripplanner-owner (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-tripplanner-owner-1440-light.webp`)
vs b7-payments-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-payments-1440-light.webp`)). Success / error lines land wherever the
component put them: top of page (Payments `PaymentsView.tsx:60`, Data `DataLifecycleView.tsx:85`, Agreements
`AgreementsView.tsx:93`), bottom of page (Cancellation `CancellationPoliciesView.tsx:75`), or inside the panel (the
others). **[AA-1201]** covers tokens and the lint; the new evidence is the scale. Do: a kit `SettingsPage` frame
(Breadcrumb, title, description, fixed width, `RoleGate`) and a kit `SettingsSection` (title, description, body,
**sticky section footer with Save and an inline status**, dirty flag, README **M7** leave guard), built once in the CIS
canonical kit (ADR 0016) and used by all twelve pages.

### X-4. USD-only rule broken by free-text currency fields (medium, S)
- Payments "Your exchange rates" is always shown (`PaymentsView.tsx:148-191`) although the agency has exactly one
  enabled currency (`enabled_currencies: [USD]` from the probe); it offers From "USD" / To placeholder "EUR" as
  free 3-letter text (`PaymentsView.tsx:173,177`) (b7-payments-1440-dark-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-payments-1440-dark-top.webp`)).
- Cancellation policy draft: free-text **Currency** (`CancellationPoliciesView.tsx:143-144`); visa guidance: free-text
  fee **Currency** (`TravelSettingsView.tsx:157-158`) (b7-travel (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-travel-1440-light.webp`)).
- The base-currency picker already hides itself when only one currency is enabled (`PaymentsView.tsx:88-100`), so the
  pattern exists. Do: per **[K9]**, every currency control reads the admin currency setting; with USD only, the field
  disappears and amounts carry "USD" from the kit `Money`; the FX panel shows only when two or more currencies are on.

### X-5. Internal ids and codes typed or shown instead of picked (medium, S)
- Price rule "Only this AA tour (optional)" is a free-text box for `aa_tour_source_id`
  (`PricingSettingsForm.tsx:178-179`) (b7-pricing (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-pricing-1440-light.webp`)).
- Legal hold on a trip or client asks the owner to paste the **subject id** (`DataLifecycleView.tsx:183`) and lists
  holds by `subject_id.slice(0, 8)` (line 151); data requests ask for "Client id (optional)" and list each request by
  an 8-character id link ("72d04ad3", b7-data-exports-requests (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-data-exports-requests.webp`)).
- Trip planner leads end with a "Lead" column of 8-character ids (`TripPlannerModuleView.tsx:401-402`).
- Failed exports print the raw failure class: "The export failed (decrypt_denied). Start a new one."
  (`components/settings/DataPortabilityView.tsx:171`, `lib/i18n.ts:1092`; same shot).
- Country is "Two letters, e.g. VN" (`TravelSettingsView.tsx:140-141`); VNPay asks for "Merchant code (vnp_TmnCode)"
  (`lib/i18nBookNow.ts:70`).
- Do: kit pickers that search by name (tour, trip, client, country) and return the id behind the scenes; ids never as
  visible link text (name + date instead); failure classes mapped to a sentence and an action.

### X-6. Hard-coded thresholds and caps in this group (medium, S)
- AI budget alerts at **75 / 90 / 100 %** are a constant (`api/app/llm/gateway.py:112`, `ALERT_LEVELS = (75, 90, 100)`),
  and the copy repeats them.
- List caps as code constants: 50 price rules (`api/app/proposals/pricing.py:48`), 200 proposal lines
  (`api/app/proposals/inclusions.py:39`), 40 visa entries (`api/app/travel_ops/visas.py:63`), **200 trash rows**
  (`api/app/lifecycle/trash.py:125`, see Data issue 2).
- The trash and archive ranges come from the API but the web keeps a fallback copy (`lib/lifecycle.ts:74`).
- Already right and worth copying: AI voices per member (an admin setting, `AiVoicesPanel.tsx:5`), Book-now price
  checks bounds, passport months max, the refund approval limit. Do: move the AI alert levels and the list caps into
  the platform settings in CIS admin (agency override where it makes sense), the API returns them, the copy uses
  placeholders.

### X-7. Three date controls in one settings area (low, S, kit)
Payments and Pricing use the CRM `DateInput` (typed "DD/MM/YYYY", `PaymentsView.tsx:184`, `PricingSettingsForm.tsx:184-185`);
Access log and data requests use native `<input type="date">` (`components/settings/AccessLogView.tsx:131,135`,
`DataPortabilityView.tsx:256,266,340`), which follows the browser's locale ("01/30/2027" in the capture), not the CRM's
en-AU choice; the kit has a third, `DateField` (`app/_kit/core/DateField.tsx:37`). Do: one kit date control
everywhere, formatted from the CRM locale.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean
is over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/settings/agreements` | 2 | 3 | 3 | 2 | – | 3 | 3 | 4 | 3 | 2 | **2.8** |
| `/settings/payments` | 2 | 2 | 2 | 2 | – | 3 | 2 | 3 | 2 | 2 | **2.2** |
| `/settings/pricing` | 3 | 3 | 3 | 2 | – | 3 | 3 | 3 | 2 | 3 | **2.8** |
| `/settings/cancellation` | 3 | 3 | 3 | 2 | 2 | 3 | 3 | 4 | 3 | 2 | **2.8** |
| `/settings/inclusions` | 3 | 3 | 3 | 2 | – | 3 | 3 | 4 | 3 | 3 | **3.0** |
| `/settings/tags` | 3 | 2 | 3 | 2 | 2 | 3 | 3 | 4 | 2 | 2 | **2.6** |
| `/settings/travel` | 3 | 3 | 3 | 2 | – | 3 | 3 | 4 | 3 | 3 | **3.0** |
| `/settings/add-ons` | 3 | 3 | 3 | 3 | – | 3 | 3 | 4 | 3 | 3 | **3.1** |
| `/settings/add-ons/trip-planner` | 3 | 3 | 2 | 3 | 3 | 2 | 3 | 3 | 3 | 4 | **2.9** |
| `/settings/ai` | 3 | 3 | 3 | 3 | – | 3 | 3 | 4 | 3 | 3 | **3.1** |
| `/settings/data` | 1 | 1 | 2 | 2 | 3 | 2 | 2 | 2 | 2 | 2 | **1.9** |
| `/settings/access-log` | 2 | 2 | 3 | 3 | 2 | 3 | 3 | 3 | 2 | 2 | **2.5** |

### 1. `/settings/agreements` (score 2.8)

Shot: b7-agreements-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-agreements-1440-light.webp`). axe: shell only. 1,200 px at 1440,
1,469 px at 390. Owner sees 3 versions in use and "Older versions (97)" folded.

Top issues (new):
1. **The blank "New version" form comes first** (high, S): an empty textarea and nine merge-field lines fill the first
   screen; the three versions in use start at y ≈ 840 (`AgreementsView.tsx:98-136`, the S283 order note at line 137).
   An owner opens this page to read or update the current terms, not to start from nothing.
2. **Publish is one click with no preview, no diff and no confirm** (high, S): X-1. Drafts cannot be edited or
   deleted either (the row has only Publish, line 81-87), so a typo means another draft; A has 97 older versions.
3. **Merge fields are a static list** (medium, S): `{{trip.start_date}}` etc. (lines 120-130) must be retyped by hand;
   no insert button, no check that the text uses only known fields.
4. **Non-owners cannot read the terms** they are meant to read (X-2): agent `RA` and assistant `B` see "Booking terms:
   rehearsal-1" and nothing else (`agreements/page.tsx:38-44`).
5. Raw `<select>` / `<input>` / `<textarea>` with a local style (`AgreementsView.tsx:103,113,118`); the error line sits
   above the form, far from Publish (line 93).

Redesign idea: **a document list with a reader and an editor.** Header: title, one primary "New version". Body: three
cards (Booking terms, Traveller waiver, Insurance declination), each showing the version in use, published date,
"used by N open proposals", Read / Edit as new version; History as a kit `DataTable` under a fold. "Edit" opens a
full-width editor drawer prefilled from the current text, with a merge-field side list (click to insert, unknown
fields flagged), a preview with sample trip data, and a sticky footer "Save draft" / "Publish..." where Publish opens a
`ConfirmModal` showing the diff and "applies to proposals sent from now on". Non-owners get the same cards read-only.

### 2. `/settings/payments` (score 2.2)

Shots: b7-payments-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-payments-1440-light.webp`) (full page, 70 %),
b7-payments-1440-dark-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-payments-1440-dark-top.webp`),
b7-payments-1440-light-schedule (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-payments-1440-light-schedule.webp`),
b7-payments-390-light-schedule (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-payments-390-light-schedule.webp`). axe: shell only. Nine API
reads per load (`payments/page.tsx:58-68`). **3,492 px at 1440, 4,912 px at 390.** Dark renders cleanly.

Top issues (new):
1. **Nine forms, nine save buttons, one page** (high, M): Booking lines, Your exchange rates, How clients pay you,
   Online payment (VNPay), Online booking, Invoices, Retail markup, Prices on my planner and rounding, Payment schedule
   template, each with its own Save ("Save", "Add rate", "Save instructions", "Connect", "Save", "Save invoice settings",
   "Save markups", "Save", "Save template") in two visual weights (gold filled on Booking lines and the price-check
   ceiling, outline on the rest). No order of importance: getting paid (method, gateway) sits under booking
   validation and FX.
2. **Pricing logic is split across two pages** (high, S): Retail markup and planner rounding live here
   (`payments/page.tsx:102-103`) while price rules, age bands and the discount limit live on `/settings/pricing`; the
   schedule template is here while the cancellation table is its own page. An owner setting "what clients pay and
   when" visits four places.
3. **Payment schedule editor breaks its own grid** (medium, S): row labels (Deposit, Instalment 1, Balance) sit beside
   fields whose column headers repeat per row ("Share (%)", "Days before departure"), so "Days before departure" of
   the balance floats above the wrong column; at 390 the instalment's "60" field drops under its label row and
   "Remove" floats (`components/settings/ScheduleTemplateForm.tsx:60-115`; both schedule shots). "Use the Adventure
   Asia default" disabled is almost invisible.
4. **FX panel and currency inputs while USD only** (medium, S): X-4.
5. **Jargon and raw values** (medium, S): "Merchant code (vnp_TmnCode)", "Hash secret", the Mode select truncated
   ("Test page (no money moves, Dev..."), the IPN URL as plain monospace text without a Copy button, "Website
   (synthetic): Add your form key to the tour page link: https://go-dev.../trip/<tour id>?f=..." (the online-booking
   panel), "Rates By Exchange Rate API" as a bare link under Save (`PaymentsView.tsx:143-145`). Radios are native
   13 x 13 px (axe JSON, `PaymentsView.tsx:122,133`).

Redesign idea: **split into a "Money" settings group with four short pages and one save bar each**: (a) *Getting paid*
(payment method printed on invoices, VNPay connection as a status card with Connect drawer and Copy-IPN, Book now
switch); (b) *Invoices* (prefix with live sample "INV-000001", tax, due days, service fees); (c) *Prices* (markup per
product type, rounding, age bands, discount limit, price rules: everything that changes a suggested price, merged
with today's `/settings/pricing`); (d) *Payment terms* (schedule template as a kit table Row / Share % / When, plus
the cancellation table, both versions previewed as the client will read them). Booking validation and the refund
limit move to (c) or a small *Bookings* page; FX appears only when a second currency is enabled.

### 3. `/settings/pricing` (score 2.8)

Shot: b7-pricing-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-pricing-1440-light.webp`). axe: shell only. 1,091 px.

Top issues (new):
1. **"Only this AA tour" is a free-text id** (high, S): X-5.
2. **The add-rule form is always open and longer than the rule list** (medium, S): one rule takes two lines; the empty
   "Add a rule" form below it takes ~350 px with nine fields; the From / To date fields overrun their grid cells and
   touch each other (shot, x 281-682).
3. **A rule row is a sentence, not a table** (medium, S): "Season (service dates): 30 Nov 2026 to 20 Dec 2026 · All AA
   products · Adds up with other rules · 1" with Pause and Delete; the trailing "· 1" is the priority without a label;
   Delete has no confirm (X-1); with 50 rules allowed (X-6) the list will not scan.
4. Copy: "Change (%)" with the hint "Below 0 lowers the price, above 0 raises it" asks the owner to type negative
   numbers (same pattern as batch 5 "Days (minus = before)"); "Combine: Adds up with other rules" vs "best one only"
   needs an example.
5. Dev fixture data with an issue id is visible ("S275 AA-1066 check season +10%"): data, not a UI string, but the
   page has no guard against it; worth cleaning the Dev fixtures before screenshots go to the business owner.

Redesign idea: **rules as a kit `DataTable` with a drawer editor.** Columns: Name, When (season / group size / early
booking, with dates), Products (chips), Change ("+10 %" / "−5 %" with a raise/lower select instead of a sign), Combine,
Priority, Status switch, row menu (Edit, Duplicate, Delete with confirm). Header primary "Add rule" opens a drawer with
a tour picker and a live example ("A 1,000 USD tour on 5 Dec becomes 1,100 USD"). Age bands and the discount limit
become a compact "Defaults" section at the top with one save bar.

### 4. `/settings/cancellation` (score 2.8)

Shot: b7-cancellation-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-cancellation-1440-light.webp`); assistant in the montage. axe:
shell only. 900 px (empty state for both agencies).

Top issues (new):
1. **The empty state does not say what applies today** (high, S): "No cancellation policy yet." plus the AA table and
   "Start from the Adventure Asia table" (`CancellationPoliciesView.tsx:44-60`). Does a proposal sent now carry the AA
   table, no table, or nothing? An agent reading it (role "read all") cannot tell what a client will be charged.
2. **Publish ignores unsaved edits** (high, S): on a draft, "Publish as default" sends only `{ make_default: true }`
   (line 171) and does not save the tiers typed since the last "Save" (lines 113-120); the card re-mounts on refresh
   (key with `updated_at`, line 63), so the typed edits vanish and the older draft goes live. Code-read finding, not
   exercised (it is a write).
3. **The tier editor is a row of unlabelled-looking inputs** (medium, S): Days / Charge % / Minimum charge repeat their
   labels on every row, "Days" means "days or more before departure", Remove tier sits inline; there is no preview of
   the sentence the client will read until after publishing. Free-text Currency: X-4.
4. Messages render at the bottom of the page (line 75), below every card; Delete / Retire one-click: X-1.
5. The merge-field hint "Booking terms can show it with {{cancellation.policy}}" is the first line of the page, above
   the policy itself (line 43).

Redesign idea: **one policy card with a status line and a table editor.** Top: "In use: Standard policy v2 (default)
· applies to proposals sent from 3 Nov" or, when none, "Proposals use the Adventure Asia table below until you publish
your own". Body: the tiers as a 3-column kit table (Days before departure ≥ / Charge % / Minimum USD) with Add row,
a live client-wording preview beside it, and a sticky footer: Save draft, "Publish..." (confirm, saves first),
Discard draft. Older versions in a History fold.

### 5. `/settings/inclusions` (score 3.0)

Shot: b7-inclusions-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-inclusions-1440-light.webp`). axe: shell only. Both agencies had
0 lines.

Top issues (new):
1. **Empty lists teach nothing** (medium, S): "Included: No lines yet." / "Not included: No lines yet." with no example,
   no "Start from AA's common lines" (the AA library has defaults on Cancellation; none here) and no link to where
   lines appear (the proposal builder).
2. **The add form's grid breaks** (low, S): the English field has a 3-line hint, so the List select drops to the
   bottom of its row and the Vietnamese field floats beside it (shot, `InclusionLibraryView.tsx:160-185`); the disabled
   "Add line" is pale gold on white.
3. **"Show archived" is a checkbox here and a Switch on Tags** (low, S): `InclusionLibraryView.tsx:91` vs
   `TagsSettings.tsx:133-141`, same function, two controls.
4. Delete without confirm (X-1); the read-only subtitle replaces the explanation for the assistant (X-2).

Redesign idea: **two side-by-side lists with inline add.** Columns "Included" and "Not included", each a short list of
lines with drag to reorder, an inline "Add a line" field at the bottom (Enter to add, "+ Vietnamese" expander), and a
row menu (Edit, Archive, Delete with confirm). Empty columns offer 5-8 suggested lines ("Airport transfers", "Travel
insurance", ...) to add with one click each, and a sentence "These lines appear as ticks and crosses in your
proposals" with a thumbnail.

### 6. `/settings/tags` (score 2.6)

Shot: b7-tags-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-tags-1440-light.webp`). axe: shell only. Both agencies: 0 own tags,
12 trip system tags + 1 client system tag.

Top issues (new):
1. **"No tags yet" above 13 tags** (medium, S): each panel opens with "No tags yet. Add one from a trip or a client."
   (`TagsSettings.tsx:105-107`, `lib/i18nTags.ts:78`) and then lists the system tags under "Set by the app", so the page
   contradicts itself; the empty message should be scoped ("Your agency has no own tags yet").
2. **Counts are dead text with broken plurals** (medium, S): "On 0 records" eight times, **"On 1 records"**
   (`lib/i18nTags.ts:66`, no plural form though `lib/i18nPlurals.ts` exists); the count does not link to the trips or
   clients carrying the tag, which is the main reason to open this page.
3. **Every own tag row is a permanently open editor** (medium, S, code): Input + Select + Save + Archive + Delete on
   each row (`TagsSettings.tsx:48-66`); with 20 tags that is 100 controls. The system-tag hint is a `title` tooltip
   only (line 116), unreachable by keyboard and touch.
4. Uppercase 11 px badges **[K5]**, **[AA-1199 Q11]**; in the capture the uppercase letter-spacing splits words
   visually ("ADVENT URE SPO RT", "CHALLENG ING"), worth re-checking once **[AA-1199 Q15]** loads the real font.

Redesign idea: **one tag table.** Kit `DataTable`: Tag (coloured chip, sentence case), Applies to (Trips / Clients
filter chips above), Used on (link "69 trips" to the filtered pipeline / client list), Source (Agency / Adventure
Asia with an info icon), Status, row menu (Rename and colour in a small popover, Archive, Delete with confirm). Header
primary "New tag" (today tags can only be added from a trip or client). The "Show archived" switch becomes a status
filter.

### 7. `/settings/travel` (score 3.0)

Shot: b7-travel-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-travel-1440-light.webp`). axe: shell only. Both agencies: passport
rule 6 months, 0 visa entries.

Top issues (new):
1. **The visa form is the empty state** (medium, S): "No guidance yet." then a seven-field form always open; no
   example of what a finished entry looks like or where travellers or agents see it.
2. **Country as two typed letters, currency as three typed letters** (medium, S): X-4, X-5 (`TravelSettingsView.tsx:140-158`).
3. **One read failure blanks both panels** (low, S): the page shows one `ErrorState` unless both reads succeed
   (`travel/page.tsx:32-36`); a visa-template failure hides the passport rule too.
4. The passport Save button sits lower than its field (shot); "Most countries in the region ask for 6" is a claim
   without a source on an agency-facing page.

Redesign idea: **a rule card and a visa table.** Top card: "Passports must be valid 6 months after the trip ends"
with an inline stepper and Save, plus "Checked on every traveller's passport in Travel operations". Below: a kit
`DataTable` of visa guidance (Country with flag and name picker, Visa type, Processing days, Fee in USD, Documents
count, Official page link, row menu) with "Add visa guidance" opening a drawer; empty state shows one sample row
greyed and the "Adventure Asia gives no visa advice" sentence once.

### 8. `/settings/add-ons` (score 3.1)

Shot: b7-addons-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-addons-1440-light.webp`); pilot owner and assistant in the axe JSON.
axe: shell only.

Top issues (new):
1. **The Trip planner page points here for the launcher code, which is not here** (high, S): Trip planner says "Share
   this address, or put the launcher code from the Add-ons page on your website" (`lib/i18nTripPlanner.ts:15`); the
   Add-ons page for the pilot owner shows "Your agency has the Trip planner ... Manage the Trip planner →" and no code
   (axe JSON `ro-addons` text). A circular dead end.
2. **The CRM card is noise inside the CRM** (low, S): an owner reading this page already has the CRM; "CRM · ON · Your
   agency has this add-on." takes a full card (`components/settings/AddOnsView.tsx:28`).
3. Request without price or what happens next (medium, S): "Request Trip planner" sends a note, but the card does not
   say cost, plan requirement or expected response time; there is no "request sent on ..." state visible on a fresh
   page for A (none pending).

Redesign idea: **an add-on catalogue card per product with a clear state machine.** Card: name, one-line value,
screenshot, plan / price line, state (Not added → Requested on 1 Dec, AA replies within 2 working days → Being set up
→ On). On: "Manage" plus the launcher snippet with Copy right on the card. Drop the CRM card or turn it into a
"Your plan" summary line at the top.

### 9. `/settings/add-ons/trip-planner` (score 2.9)

Shots: b7-tripplanner-not-active-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-tripplanner-not-active-1440-light.webp`) (A),
b7-tripplanner-owner-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-tripplanner-owner-1440-light.webp`) (RO); 390 and agent in the
axe JSON. axe: shell only. Network idle 4.0-6.4 s (two relays: CIS and TripPlanner).

Top issues (new):
1. **Not-active is a dead sentence** (high, S): "Your agency does not have the Trip planner yet. Request it on the
   Add-ons page." with no link or button (`TripPlannerModuleView.tsx:429`), under a subtitle promising "address, where
   its leads go, its look..." (47 words on a 900 px page).
2. **"Where leads go" contradicts itself** (medium, S): badge "NOW: CRM" and the sentence "Leads go to your CRM", then
   a radio group with "Nowhere (the planner refuses leads)" selected and a Save button. The radio is the fallback when
   the CRM is gone, but it reads as the current route.
3. **Leads table carries internals** (medium, S): "Lead" column of 8-character ids, an empty "Last error" column and
   "Tries 0" on every delivered row (`TripPlannerModuleView.tsx:395-402`); no link from a lead to its inquiry in the
   CRM although the section says "Open a lead where it was delivered".
4. Brand colours as hex text with a 22 px swatch (lines 248-256), no picker or contrast check against white; "Use the
   default colours" saves at once (X-1); the language select stretches to 900 px.
5. Kit-consistent but alone: the only page in the batch on kit `Section` / `KpiTile` / `DataTable` (X-3).

Redesign idea: **an overview first, configuration behind tabs.** Header: planner address with Copy / Open and the
launcher snippet (fixing issue 1 of Add-ons). Row of three KPI tiles. Tabs: Leads (table: Sent, Traveller name, Trip
summary, Delivered to, Status, link "Open in Inbox"), Routing (the current route as a status card; "If the CRM is
switched off" as a secondary setting), Look (colour pickers with a live planner preview and a contrast warning,
language), Webhook (key status, rotate with confirm). Not active: a teaser card with screenshot and "Request the Trip
planner" button that posts the same request as Add-ons.

### 10. `/settings/ai` (score 3.1)

Shot: b7-ai-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-ai-1440-light.webp`); voice form open and the agent / assistant views in
the axe JSON. axe: shell only.

Top issues (new):
1. **The switch and the budget hide inside a form below the meter** (medium, S): status "OFF" is a badge at the top,
   but turning AI on is a checkbox in the second panel that needs Save (`AiSettingsView.tsx:115-139`); the most
   important decision is the least prominent control. The help under it is a 55-word paragraph about placeholders.
2. **A budget the owner cannot raise is shown as an editable field** (medium, S): "Monthly AI budget (USD) 2.00" with
   "Up to USD 2.00 a month: the AI budget your plan includes (upgrade your plan to raise it)"; the only valid change is
   lowering it, which the page does not say.
3. **Alert levels fixed in code** (medium, S): X-6.
4. **Voices read failure removes the panel silently** (low, S): `voices.ok && <AiVoicesPanel/>` (`ai/page.tsx:39`),
   while Payments shows "unavailable" per section (AA-1096 pattern, `payments/page.tsx:89-95`).
5. The voice form is eight selects in two ragged rows plus a required Name with "Never a client's name" (voice-form
   capture), and "You keep 0 of 4 voices." reads as a quota warning on an empty state.

Redesign idea: **a control panel, then explanations.** Top card: big switch "AI drafts for your team" (On / Off, saves
immediately with a toast and Undo), beside it the month meter "0.00 of 2.00 USD · resets 1 Jan" and the plan line
"Included in your plan; ask for more" (link). Second: "Writing voices" as cards with a sample sentence each and
"Add voice" opening a drawer with the descriptors as segmented controls. Third: "How AI drafts work" folded by
default for returning owners, open on first visit.

### 11. `/settings/data` (score 1.9)

Shots: b7-data-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-data-1440-light.webp`) (full page, 55 %),
b7-data-trash-kind-undefined (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-data-trash-kind-undefined.webp`),
b7-data-exports-requests (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-data-exports-requests.webp`),
b7-data-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-data-390-light-top.webp`); dark in the axe JSON. axe: **`select-name`
critical**, `empty-table-header`. **4,937 px at 1440 (1,318 words), 9,576 px at 390 (about 11 phone screens).**
Network idle 7.3 s (owner).

Top issues (new):
1. **Ten panels in one scroll, reference first** (high, M): Retention rules (19-row table), Your settings, Legal holds,
   Trash (200 rows paged), Clients archived, Last lifecycle runs (10 lines "Dry run · 151 items"), Leave AA Partner,
   AA support access, Export your data, Data requests. At 390 the 19 rules render as 19 cards (~2,700 px) before the
   owner's first control. Overdue data requests, the one thing with a legal deadline (four "OVERDUE" rows, due
   29 Nov), are the **last** panel.
2. **"UNDEFINED" kind on 34 trash rows** (high, S): the API lists seven kinds (`api/app/lifecycle/trash.py:62-70`
   includes `agency_supplier` and `booking_line`), the web type and copy know five (`lib/lifecycle.ts:100`,
   `lib/i18n.ts:1033-1037`), so suppliers render a grey "UNDEFINED" badge (probe: 33 suppliers + 1 booking line). The
   list is also capped at 200 rows (`trash.py:125`) while the footer says "1-10 of 200" as if that were the total.
3. **Silent failures that read as facts** (high, S): a failed trash read shows "Trash is empty" (`data/page.tsx:61`
   passes `[]`), a failed support-access read hides the panel (line 68); a failed export shows the raw class
   "decrypt_denied" (X-5).
4. **Unlabelled and id-based controls** (high, S): the hold reason select has no name (axe critical), the scope select
   is labelled with the panel title, holds are placed by pasting an id; archived-client Delete is one click (X-1);
   "AI privacy placeholders · 1 days" (no plural, `lib/lifecycle.ts:118-119`); data-request rows show an id link, a
   native mm/dd/yyyy date, "Extend to", a "Done · Fulfilled" select and "Close as" on every row, five controls per row
   for 26 requests.
5. **Every load writes to the access log** (medium, S): reading the trash decrypts client names and logs a
   `list_view` (`trash.py:268-276`), so simply opening this page adds "viewed the trash list · 97 items shown" to the
   log (visible in the Access log capture).

Redesign idea: **a Data and privacy hub with sub-pages, tasks first.** Landing: three status cards in a row: "Client
requests: 4 overdue, 1 open" (primary, links to a Requests page with a kit table sorted by due date, row drawer with
the actions), "Trash: 200 items, oldest removed on 7 Dec" (links to a Trash page with kind filter chips and bulk
Restore), "AA support access: Off" (inline switch with confirm). Below: Exports (one primary "Export all agency
data", last three runs), Legal holds (count + "Place hold" drawer with trip / client pickers). The retention rules
become a reference page ("What we keep and for how long") linked from the header; "Leave AA Partner" moves to a
separate danger-zone page at the end of Settings, styled as such. The dry-run notice becomes a single environment
banner.

### 12. `/settings/access-log` (score 2.5)

Shot: b7-accesslog-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-accesslog-1440-light.webp`); 390, filtered and assistant views in
the axe JSON. axe: shell only. 2,601 px for 50 entries.

Top issues (new):
1. **Bell reads drown the log** (high, S): roughly half of the first 50 lines are "Owner 2 opened the agency ·
   notifications" (shot), because every bell read is audited
   (`api/app/proposals/events.py:158`, `ctx.audit("view", ..., fields=("bell",))`) and the shell reads the bell on
   every page load. An owner looking for "who opened this client's passport" scrolls past them; the "Your team" chip
   cannot remove them either (they are team reads), and the Action filter can only pick one action
   (`lib/accessLog.ts:18-24`), not hide the bell's `view` events.
2. **A flat list without grouping or object links** (medium, S): 50 identical-weight lines "1 Dec 2026 13:22 Owner 2
   viewed the trip list", no day headers, no grouping of repeated events ("× 12 in 2 minutes"), no link to the object
   (the code has `objectHref`, `lib/accessLog.ts`, but list/view events show no link in the capture).
3. **Filters in two modes** (medium, S): the actor chips apply at once, the dates / Action / Result need "Show"; the
   dates are native mm/dd/yyyy (X-7); "Download CSV" and "Download JSON" sit inside the filter card, so it is unclear
   whether they download the filtered rows (they do, `AccessLogView.tsx:93-98`).
4. Copy: "Assistant 2 handed over the work of the permission · reason: not allowed for this role"
   (`lib/i18nAuditLog.ts:115` plus the object noun) does not parse; "Owner 2" / "Assistant 2" are role numbers, not
   names, so the owner cannot tell which person did it.
5. Non-owners get a centred `EmptyState` saying "Your own trip pages show their activity" with no link to one (X-2).

Redesign idea: **an audit table with smart defaults.** Kit `DataTable`: When (grouped by day), Who (member name with
role), Action, Object (link), Result chip; a default filter "Hide routine reads (notifications, lists)" switched on,
with a count of hidden rows; repeated identical events collapsed into one row with a count; the filter bar as one kit
`FilterBar` (chips + date range + action) that applies on change; Download as a header action "Export filtered
(CSV / JSON)". In the API, either stop auditing bell reads or tag them `routine` so the default filter can drop them.

## What works (keep it)

- Role gating is real on every page and backed by the API (the probe: 403 `role_forbidden` for B / RA on every
  owner-only read), and owner-only pages do not even call the API for other roles (`payments/page.tsx:45-55`).
- Payments already shows "unavailable" per section when one of nine reads fails (AA-1096, `payments/page.tsx:89-95`),
  the pattern the other pages should copy.
- Data portability does it right for the riskiest action: erasure has a dry-run preview and a confirm
  (`DataPortabilityView.tsx:336-382`), offboarding a typed confirmation; tag delete and webhook-key rotation use the
  kit `ConfirmModal` with the consequence in the body.
- Several limits already come from settings, not code: the AI voice quota, the Book-now price-check bounds, the
  passport maximum, the trash and archive ranges, the refund approval limit.
- No horizontal overflow at 390 on any page; dark mode of Payments and Data has no page-body contrast failure; the
  Trip planner page shows what a kit-first settings page looks like.
