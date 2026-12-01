---
id: OPS-08-s300-uiux-full-journey-agency-owner-agent
title: "S300 full UI/UX audit: agency owner and agent journey (CRM web + Content studio)"
description: "Live end-to-end walk of the agency owner's and agent's daily tasks in AA Partner (sign in, Home, pipeline, take a phone inquiry, search AA tours, quote, inbox, plan; studio content pieces, AA prices, brand facts) with steps, clicks, friction, axe results, market patterns and kit-first fixes."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-advisory, OPS-08-s300-uiux-full-journey-content-staff]
---

# Agency owner and agent journey: CRM web + Content studio (S300 full audit, 01/12/2026)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or saved on Dev.

## How the walk was done

- **Host:** `https://portal.lumiguides.it.com` (CRM web and Content studio, one Next.js app) and the client host
  `https://go-dev.lumiguides.it.com` (the hosted inquiry form). Code read at AA-Partner `origin/main` `55eff7f8`
  (`git archive` into the scratchpad; the local checkout `af2f652c` was not touched). Paths below are relative to
  `apps/AA-Partner/web/` unless they start with `api/`.
- **Identities** (`tools/uat/lib/crm-signin.cjs`, secrets read at run time with the MFA admin profile, never printed):
  **owner** `RO` of the synthetic agency "E2E Pilot Rehearsal Travel" (owns two Content studios and the CRM),
  **agent** `RA` of the same agency (CRM only). Both signed in **fresh** from the bare host so the sign-in could be
  counted; the sessions were kept in the scratchpad only.
- **Write guard:** every request other than GET/HEAD/OPTIONS was aborted in the browser and logged. The only aborted
  requests were Sentry envelopes (`agency-owner-agent-axe.json` `non_get_aborted`); none went to the portal or the
  client host. `POST /bff/search` (a read, API action `SESSION_VIEW`, `api/app/routers/search.py:76-85`) was allowed but
  never fired, because search is off for this agency (T5). Nothing was submitted (stop points at the end). By design
  each trip, builder and client-profile load writes one "view" audit event; this walk opened 2 trips (about 9 loads)
  and 1 client profile.
- **Measured:** steps and clicks per task (typed fields counted apart), time from click or `goto` to network idle
  (Playwright, one sample, no settle waits), axe-core 4.11.3 (WCAG 2 A/AA, 2.1 AA, 2.2 AA) on 24 page states, 1440 × 900
  light plus 390 × 844 for Home, the trip, the builder and its drawer. Raw: [agency-owner-agent-axe.json](agency-owner-agent-axe.json).
- **Screenshots:** `../shots/crm-web/jo-01…jo-10`, `../shots/content-studio/jo-11…jo-14` (WebP, 13-64 KB; e-mail
  addresses and phone numbers replaced before each shot).
- **Already known, not repeated** (first pass [../../audit/crm-portal.md](../../audit/crm-portal.md), page audits
  [crm-web batch 1](../pages/crm-web--batch-1-entry-home-and-help.md), [batch 2](../pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md),
  [batch 3](../pages/crm-web--batch-3-clients-and-travel-operations.md), [batch 4](../pages/crm-web--batch-4-money.md),
  studio [batch 1](../pages/content-studio--batch-1-overview-tours-brand.md), [batch 2](../pages/content-studio--batch-2-create-and-content.md),
  [batch 3](../pages/content-studio--batch-3-account.md), [batch 4](../pages/content-studio--batch-4-access-and-legal.md)):
  gold text links, nav group labels, focus ring, titles / `h1` / skip link, route loading/error, uppercase badges
  (**[AA-1199]** Q3-Q8, Q11); "API calls / RPM" copy and UUIDs in tag reasons (**[AA-1200]** Q10); raw `fontSize` and
  spacing, axe in CI (**[AA-1201]**); the trip page as one 5,150 px column, pipeline chip walls, five Save buttons in the
  builder, three date patterns (first pass F3, F7, F10; README L3, M8); 19 reads per trip load and 429s (batch 2 X-1);
  `/` going to the studio and two agency choosers (batch 1 page 1); the setup checklist shown to non-owners (batch 1
  page 2 #4); "Priced tours: 3 of 844" wording (batch 4 page 4 #2, studio B1-3); billing "× 3" and amount-due prominence
  (studio batch 3 page 4); kit DataTable showing its blank-slate text for "no match" (CIS batch 3 X-4). Where this walk
  adds journey evidence to one of them it says so.

## Summary

| # | Task (role) | Steps | Clicks (+ typed fields) | Result | Worst friction |
|---|---|---|---|---|---|
| T1 | Sign in and reach CRM Home (owner) | 9 | 6 (+3) | **Pass, slow**: about 27 s, lands in the studio first | two app choices before any work; studio chooser then "Open CRM" hidden in a folded group |
| T1b | Sign in and reach CRM Home (agent) | 8 | 4 (+3) | **Pass, with a refusal page on every sign-in** | lands on "No Content studio access" |
| T2 | Home: what needs me today | 1 | 0 | **Pass** | no "new" action anywhere on Home |
| T3 | Open the pipeline and a trip | 3 | 3 | **Pass** | trip opens 7.1 s after the click with no feedback |
| T4 | A client phoned: put the inquiry in the pipeline | 4 tries, then a 5-click workaround | 3 dead ends, workaround ≥ 5 (+6) | **Fail**: no way to create a trip from inside the CRM | the only path is the client-facing public form, which needs the caller's e-mail and their own consent tick |
| T5 | Find an AA tour to sell (Vietnam) | 6 | 6 (+1) | **Partial**: found only inside a draft proposal; 2 of 2 non-priced picks answered "Something went wrong" | results are a bare `<select>`; the real refusal is hidden behind a generic error below the fold |
| T6 | Quote: build the proposal up to "Add AA item" | 9 | 8 (+2) | **Pass to the stop point** | two quote paths in one panel; sell price asked before the agency's net is shown |
| T7 | Reply to a client message | 4 | 3 (+ 6,000 px scroll) | **Partial** | Inbox shows only unmatched mail; a trip's Messages sit at 91 % of its height |
| T8 | What plan are we on and what does it cost (owner) | 6 | 6 | **Partial**: seats in the CRM, price only in the studio, under a different plan name | "Plan: Core" in the CRM vs "Growth $349 … $409.50" in the studio |
| S1 | Studio: review a content piece | 5 | 5 | **Pass** | drawer offers Edit / Export only (publish elsewhere, known) |
| S2 | Studio: AA prices for Vietnam | 3 | 2 (+1) | **Partial** | same agency, same minute: "Priced tours: 2 of 844" here, "3 of 844" in the CRM |
| S3 | Studio: add a brand fact (stop before save) | 3 | 3 (+5) | **Pass to the stop point** | country as free text, two native date fields |

## T1. Sign in and reach the CRM

Owner (`RO`), fresh browser, `https://portal.lumiguides.it.com/`:

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1 | open the bare host | 307 to `/portal/dashboard` (`proxy.ts:198`), then to the partner login `partner-auth…/login` | |
| 2-3 | type e-mail, click **Next** | the login card says "Sign in to your account": no product name ("AA Partner") | |
| 4-5 | type password, click **Sign in** | `/verifyPassword` | |
| 6-7 | type the 6-digit authenticator code, click **Verify** | `/mfa/totp` | |
| 8 | **Choose a Content studio** (owner of 2), click **Open** | "Signed in to AA Partner as …, with no agency selected." | jo-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-01-owner-signin-studio-chooser-1440.webp`) |
| 9 | lands on the studio **Dashboard** (plan, quota, bill) at 20.1 s; to reach the CRM: expand the folded **APPS** group, click **Open CRM** | `/home` 7.0 s after the click | jo-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/jo-14-studio-landing-open-crm-in-apps-1440.webp`) |

Agent (`RA`), same start: steps 1-7 as above, then the gate sends a CRM-only person to **"No Content studio access"**
at 12.7 s (`proxy.ts:339`, `no_membership`); click **Open the CRM** (a text link; "Sign out" is the only button),
`/home` 6.0 s later (jo-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-02-agent-signin-lands-no-studio-1440.webp`)).

### Friction

1. **Every agent sign-in starts on a refusal** (high, S; new journey evidence for batch 1 page 1 and studio batch 4
   page 2). The bare host always goes to Content (`proxy.ts:198`, ADR 0019 d7 "a tenant always lands on Content"), so a
   person whose job is the CRM is told, every morning, that they have no access, and must find a text link. The page
   also tells them to "ask Adventure Asia for an invitation", but CRM members are invited by their owner.
2. **The owner meets two app decisions before any work** (medium, S). Studio chooser (which studio), then a studio
   Dashboard about plan and quota, then a folded APPS group to reach the CRM: 3 clicks and about 7 s after the
   authenticator, every day. The studio chooser says "with no agency selected", which reads as an error.
3. **The login card does not name the product** (low, S): "Sign in / Sign in to your account" on a page whose only
   brand is the AA logo; agencies that also use the Booking or TripPlanner sign-ins cannot tell which account this is.

### What best in class does

- Linear lets each person set a view as their start page ([b2b-patterns §1](../../research/b2b-patterns.md);
  https://linear.app/docs/custom-views); Stripe puts the main objects first and remembers recent pages
  (https://docs.stripe.com/dashboard/basics).
- Role-aware UI: hide what a role never uses rather than showing a refusal
  ([b2b-patterns §10](../../research/b2b-patterns.md); https://smashingmagazine.com/2024/05/hidden-vs-disabled-ux/).

### Fix

- `/` decides once per person: one agency and no studio → CRM `/home`; studio only → studio Dashboard; both → the area
  last used (cookie, per person), with a per-agency default editable in Settings (an admin setting, not code). The
  refusal page is reached only by a direct studio link. This is batch 1's "one door, then one chooser" made concrete.
- The partner login shows "Adventure Asia Partner" as its heading (managed login branding).

## T2. Home: what needs me today

One page; network idle 4.7-10.1 s across five loads (`/home`, agency-owner-agent-axe.json `timings_ms`). "Needs you"
gives three links (3 overdue tasks · 2 late payments · 3 trips waiting on you), which is the right idea. New for this
journey: **Home has no way to start work**: no "New trip", "New client" or "Write a post" action, while it is where
both roles land in the CRM. (Folded nav, trends written as text and the checklist for non-owners are known.)

## T3. Open the pipeline and a trip

Home → expand **CRM** (1) → **Pipeline** (1, 1.3 s) → a card (1) → trip shown **7.1 s** after the click, with the board
still on screen meanwhile (no route `loading.tsx`, **[AA-1199]** Q8). Nothing new beyond the known chip walls and the
one-column trip page; the time is the journey number to quote for Q8.

## T4. A client phoned: put the inquiry in the pipeline

The commonest event of an agent's day. Every path tried, owner session:

| Try | Path | What happened | Evidence |
|---|---|---|---|
| 1 | Pipeline header and columns | no create control: 0 buttons or links named New / Add / Create on the board (`app/(crm)/pipeline/page.tsx:36-52` renders title, board and the empty-state link to the inquiry form only) | jo-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-03-pipeline-no-create-1440.webp`) |
| 2 | The top-bar box "Search clients, trips, bookings" | not a control: a `<div>` with a hover title "Search is not switched on for this agency yet" (`app/_kit/local/CrmShell.tsx:266-272`); click and Ctrl K do nothing. Search is off per agency by default (`crm.search.enabled`, `api/app/search/service.py:143-145`). Even when on, it has no actions, only records (`lib/search.ts:9-20`) | jo-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-03-pipeline-no-create-1440.webp`) (top bar) |
| 3 | Clients › **+ New client** (a small secondary button under the filters) → Name, E-mail, Phone → "Add client" [stop] | creates a client only. The client profile then has no "New trip": its Trips panel is a list or "No trips yet." (`components/clients/ClientProfileView.tsx:412-415`) | jo-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-04-new-client-form-1440.webp`) |
| 4 | Inbox (a client wrote on WhatsApp) | the copy sends the agent to the same dead end: "This client has no trip yet. Open the client to start one, then link the message." (`lib/i18nMessaging.ts:175`) | code |
| Workaround | Settings (1) › Inquiry forms and embed code (1) › copy the hosted link (1) › open it in a new tab (1-2) › fill the **client-facing** form: 17 fields, required destination, budget band, adults, name, **e-mail** and the **consent tick** "I agree that E2E Pilot Rehearsal Travel may contact me" → "SEND MY INQUIRY" [stop] | the only way a person in the agency can create a trip. A caller without e-mail cannot be entered (`components/intake/InquiryForm.tsx:271` `required`); the agent ticks the client's consent for them (`:317-319`; the API stores nothing without it, `:4`); "How did you hear about us?" has no phone, walk-in or e-mail option (`lib/i18n.ts:430-435`), so lead-source reports misattribute; the trip goes to the form's owner setting ("New inquiries from this form go to", `lib/i18nSettingsUx.ts:14`), not to the agent who took the call | jo-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-05-hosted-inquiry-form-1440-full.webp`) |

Root cause (code): the API creates trips only from the public intake form (`api/app/intake/process.py:116`), "Book
now" (`api/app/intake/booking.py:144`), the owner's CSV import (`api/app/imports/engine.py:130`) and an AA cancellation
re-quote (`api/app/travel_ops/aa_cancel.py:177`); there is no `POST /trips` for a member. Batches 2 and 3 drew a "New
trip" button in their redesign ideas; this walk shows the button would need an API first.

### What best in class does

- Pipedrive: "+ Deal" sits in the pipeline view, the forecast view and the list view, and a "+" in a person's detail
  view creates a deal for that contact; a deal needs a contact, not an e-mail
  (https://support.pipedrive.com/en/article/deals-what-they-are-and-how-to-add-them).
- Lemax and Rezdy agent portals let staff create the booking or quote for the customer directly
  ([travel-b2b-market §1](../../research/travel-b2b-market.md); https://lemax.net/sales/ ; https://www.rezdy.com/resellers/).
- Retool / Linear palettes run actions ("Create …") as well as finding records
  ([b2b-patterns §5](../../research/b2b-patterns.md); https://retool.com/blog/designing-the-command-palette).

### Fix

- API: `POST /trips` for owner, agent and assistant, body = the Stage 1 intake schema with `source` in
  {phone, walk-in, e-mail, WhatsApp, other}, e-mail optional, consent recorded as "verbal, recorded by <member>" with a
  timestamp; owner = the member who created it.
- Web: one "New trip" drawer (the intake fields, prefilled from a client when started on a profile) reachable from the
  Pipeline header (primary), the client profile, Home and the Inbox no-trip row. Build the drawer on the kit `Drawer` +
  `Field` pattern and add a kit "create action" slot to `PageHeader` so CIS ("New tour"), Booking ("New trip case") and
  CRM use one placement.

## T5. Find an AA tour to sell

Search term "Vietnam" (AA sells many Vietnam tours; the catalogue has 844).

| Place | Steps | What happened | Evidence |
|---|---|---|---|
| Top-bar search | — | off (T4 try 2); and AA tours are not a search kind (`lib/search.ts:9-20`) | |
| Money › **AA prices** (`/aa-tariff`) | expand Money (1) › AA prices (1) › type "Vietnam" | **0 rows** and the blank-slate text "No AA prices to show · AA has no tour it can price for your agency today", although 14 rows exist without the filter: the kit DataTable shows `emptyTitle` whenever `totalFiltered === 0` (`app/_kit/core/DataTable.tsx:587-588`, used by `components/aaTariff/AaTariffView.tsx:242-243`). Known for CIS (CIS batch 3 X-4); new evidence on both Partner price pages | jo-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-08-crm-aa-prices-filter-empty-1440.webp`) |
| Proposal builder › **+ Add** › AA inventory › "Find an AA tour" | open a trip (1) › Open builder (1) › + Add (1) › type › Search (1) › open the select and pick (2) | the only place in the CRM that searches all 844 tours, and only inside a **draft proposal**. Results come back in 1.2 s as a native `<select>` of titles + days (`components/proposals/BuilderAaDrawer.tsx:236-255`): no country, photo, price or "AA sells this to you". Picking "Ho Chi Minh Trail Cycling — Vietnam and Laos" and, for "Bohol", "Birdwatching in Cebu …" both answered **404 `aa_product_not_found` "AA does not sell this tour to agencies yet"**; the page shows "Something went wrong. Check the values and try again." because `builderErrorKey` has no entry for that code (`lib/builder.ts:203-228`), and the message renders 371 px below the select, outside the 900 px viewport (measured: select at y 593, error at y 964) | jo-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-07-aa-pick-generic-error-1440.webp`) |
| Studio › Marketplace (`/portal/tours`) | Apps (1) › Open Content studio (1) › Tours (1) | browses the catalogue with cards (first pass, studio batch 1), but in the other app area, and adding there starts a content rewrite, not a quote | first pass |

### What best in class does

- Agent portals show real-time rates and availability in the search itself (Asian Trails eConnect,
  https://www.asiantrails.travel/econnect/); tour lists show photo, duration and a "from" price on every result, and
  filter by country and type (Baymard, Bókun; [travel-b2b-market §3](../../research/travel-b2b-market.md);
  https://baymard.com/blog/travel-site-ux-best-practices ; https://www.bokun.io/grow/marketplace).
- Error messages sit next to the cause, in plain words, and say what to do
  ([b2b-patterns §3](../../research/b2b-patterns.md); https://www.nngroup.com/articles/error-message-guidelines/).
- Tell "no results" apart from a blank slate (Atlassian,
  https://atlassian.design/foundations/content/designing-messages/empty-state).

### Fix

- Kit `TourPicker` (CIS canonical kit, then `kit-sync`): a combobox with result rows = title, country, days, "from"
  agency price and a "Bookable by your agency" / "Ask AA" badge, filter "Bookable only" on by default; used by the
  builder drawer, AA prices and the studio Marketplace (one component, three places).
- `builderErrorKey`: map `aa_product_not_found` to "AA does not sell this tour to agencies yet. Ask AA for a quote."
  and render drawer errors directly under the field that caused them (kit `Field` error slot), scrolled into view.
- Kit DataTable: a separate `noMatchTitle` ("No tours match 'Vietnam'" + "Clear search") shown when rows exist but the
  filter leaves none; fixes AA prices in both apps and CIS Content workspace at once.
- Top-bar search: while `crm.search.enabled` is off, render nothing (or a disabled input with visible text), not a box
  that looks live.

## T6. Quote: build the proposal up to "Add AA item"

Owner, inquiry trip "Vietnam, 6 nights" with a builder working copy:

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1 | open the trip | Proposal panel at y **2,071 of 5,150 px** (1440) / **3,116 of 6,861 px** (390) | |
| 2 | read the Proposal panel | two ways to quote at once: the builder card ("Open builder") **and** an always-open text-proposal form (Proposal text, Total, Deposit, Booking terms, Balance due on, Save draft) (`components/proposals/ProposalPanel.tsx:364-425`) | jo-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-06-proposal-panel-two-paths-1440.webp`) |
| 3 | **Open builder** | 2,752 px page, 30+ buttons (known F10) | |
| 4-6 | **+ Add** on the day, type "Bohol", **Search** | 6 results in a select (T5) | |
| 7 | pick "Tropical Jewels … 6 Days" (priced) | "What to book: The whole tour", "Fixed departure: Our own date" (default) with options "2026-12-04 · Sold out", "2027-01-13 · 10 seats left" in ISO dates (`BuilderAaDrawer.tsx:278`, `d.start_date` raw) while the agency writes dates as EN (AU); "AA's public price starts from 370.00 USD per person" | jo-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-09-builder-aa-pick-390.webp`) |
| 8 | "Sell price for the party (USD)" | asked **before** the agency's net is shown: net, margin and availability appear only after "Add AA item", which asks AA for a live quote (`BuilderAaDrawer.tsx:3-4`, `:290-299`). The agency's net (292.21 USD pp) is on AA prices, opened from the drawer in a new tab | |
| 9 | **Add AA item** | [stop] | |

Then "Publish v1" and "Send to the client" (not pressed). Counted to the stop: 8 clicks + 2 typed fields + one
2,000 px scroll; on the phone add the menu (2 taps) and 1,902 px of scroll to "+ Add" in the builder.

### What best in class does

- Lemax and Tourplan recalculate the quote as items are added and keep several options in one quote; GYG shows
  commission next to each line; Airbnb leads with the total ([travel-b2b-market §3 Pricing](../../research/travel-b2b-market.md);
  https://lemax.net/sales/ ; https://www.tourplan.com/products/ ; https://www.getyourguide.supply/fall2025).
- Wetu: one ordered builder flow with a completion state per step
  (https://knowledge.wetu.com/how-do-i-build-a-basic-itinerary-using-the-itinerary-builder).

### Fix

- Drawer shows, read-only before the add: agency net per person and for the party, AA RRP, a suggested sell and the
  margin the typed sell gives (a GET quote preview); the sell field defaults to the suggested sell.
- Proposal panel: the builder is the default path; the text proposal sits behind "Write a text proposal instead"
  (collapsed), so the panel has one primary.
- Departure options through the shared date formatter (`formatDate`, as the rest of the builder), and "Our own date"
  not preselected when the tour runs fixed departures.

## T7. Reply to a client message

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1-2 | Home › expand CRM › **Inbox** | "Mail that could not be matched to a client or a trip … Nothing unmatched." The Inbox holds only unmatched mail and client SMS/WhatsApp with no open trip | |
| 3 | Home › "3 trips waiting on you" › a trip | conversations live on each trip | |
| 4 | scroll to **Messages** | at y **6,018 of 6,574 px** on a Proposal-stage trip (91 %), 6,280 of 6,861 at 390; "WhatsApp and SMS" is a second panel below it | |

Nothing lists "clients waiting for my reply" across trips; the agent works trip by trip. (The page order is known, F3;
the missing cross-trip inbox is new.)

**Best in class:** one conversation thread per booking (TourRadar Booking Conversation Page; Lemax per-booking e-mail
history, [travel-b2b-market §3](../../research/travel-b2b-market.md); https://help.tourradar.com/en/operators/enquiries-bookings);
Linear's Inbox grouped by type (https://linear.app/now/how-we-redesigned-the-linear-ui).
**Fix:** Inbox = every client conversation, filters "Needs reply · Mine · Unmatched · Channel", a reading pane with the
trip's facts beside it, reply in place; the trip `RecordLayout` (README L3) gets a Conversation tab fed by the same list.

## T8. What plan are we on and what does it cost (owner)

| Step | Action | What happened | Evidence |
|---|---|---|---|
| 1 | Settings (sidebar bottom) | one 2,197 px column, 15 sections, 22 links | |
| 2 | **Team, roles and plan** | "Plan: Core · 2 of 3 seats used". No price, no change, no link to billing | jo-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-10-team-plan-core-1440.webp`) |
| 3 | Settings › Add-ons | Trip planner on; CRM card; no prices | |
| 4-6 | Apps (1) › Open Content studio (1, 5.4 s) › Billing (1, under the folded ACCOUNT group: +1) | "Current plan **Growth** $349/month", then the bill: Growth $349, CRM Core × 3 $57, TripPlanner Hosted $49, combo −10 % = **$409.50** | jo-12 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/jo-12-studio-billing-1440.webp`) |

The same agency has a plan called **Core** in the CRM and **Growth** in the studio, and the CRM owner learns the cost
only in the other area. The agent sees "Only the agency owner manages the team" (right). Studio billing copy itself is
known (studio batch 3 page 4).

**Best in class:** Stripe separates Personal / Account / Product settings and keeps billing in one Account place
(https://docs.stripe.com/dashboard/basics, README §3.1). **Fix:** one "Plan and billing" page for the agency, reached
from the account menu of both areas (kit shell), listing every product line with its unit price ("CRM: 3 seats ×
$19 = $57"); the CRM Team page links to it and names the product ("CRM Core plan").

## Studio tasks (owner)

| # | Path | Clicks | What happened | Evidence |
|---|---|---|---|---|
| S1 | CRM Home › Apps › Open Content studio › CONTENT group (folded) › My Content › a row | 5 | drawer opens in 1.0 s with the full text, the AI notice and **Edit / Export** only; publishing is on the Publish page (known, studio batch 2 #1) | |
| S2 | Studio › TOURS group (folded) › AA prices, type "Vietnam" | 2 (+1) | "0 of 14 rows shown" and the blank-slate text (T5). Header says **"Priced tours: 2 of 844"** where the CRM's AA prices said **"3 of 844"** for the same agency minutes earlier. Both pages share `AaTariffView` but read different endpoints (CRM `GET aa/tariff`, `app/(crm)/aa-tariff/page.tsx:83`; studio `GET studio/aa-prices`, `lib/studio/aaPrices.ts:4-5,22`); which count is right was not proven | jo-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/jo-11-studio-aa-prices-filter-empty-1440.webp`), jo-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/jo-08-crm-aa-prices-filter-empty-1440.webp`) |
| S3 | Studio › BRAND group (folded) › Facts › **Add a fact** | 3 (+5) | form: Kind (select), Subject, Fact, Source, **Country (free text)**, Stated on and Valid until (**native** `type="date"`). Stopped before saving | jo-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/jo-13-studio-add-fact-form-1440.webp`) |

Fixes: S2 one price source for both pages (the CRM endpoint and the studio endpoint must agree, or show the same
"as of" and scope); S3 country as the kit country select (ISO names, as the CRM uses), dates through the kit
`DateField` (README M7).

## Phone (390 × 844)

- Quote on the phone works but is long: Menu (1) › CRM group (1) › Pipeline (1) › card (1) › trip of **6,861 px
  (8 screens)** with Proposal at 3,116 px › Open builder (1) › builder of 4,543 px with "+ Add" at 1,902 px › Search ›
  native picker. No horizontal overflow on any capture.
- Targets under 24 px on the walk: pipeline column menu "⋯" 22 × 14 (known batch 2), trip and builder text links 18-20 px
  tall ("Open builder" 86 × 20, "← Back to the trip" 108 × 18), Home "Needs you" and checklist links 19-20 px tall.

## Accessibility (axe, this walk)

24 page states ([agency-owner-agent-axe.json](agency-owner-agent-axe.json)):

| Rule | Impact | States | Nodes | Where | Status |
|---|---|---|---|---|---|
| `color-contrast` | serious | 23 / 24 | 1-7 per state | sidebar group titles 3.21:1 (9.5 px studio, 10 px CRM); agency role line 4.06:1; gold links on trip and builder 2.31-2.49:1 | **[AA-1199]** Q3, Q4 (role line: batch 1) |
| `color-contrast` | serious | hosted inquiry form | 1 | the agency name heading, gold `#DB9628` on `#F8F6F2`, **2.31:1**, 20 px (`[data-testid="centered-card-brand"]`): the first thing a traveller reads on the public form | new location of **[AA-1199]** Q3 (the client host's `CenteredCard`) |
| `target-size` | serious | 5 studio states | 1 | studio nav group header 20.3 px tall | known (first pass F12) |

No `aria`, label or landmark violations on the journey pages; the AA tour select is wrapped in its label
(`BuilderAaDrawer.tsx:237-255`).

## Time to usable content (approximate, one sample each)

| Moment | Time | Note |
|---|---|---|
| Fresh sign-in to studio Dashboard (owner) | 20.1 s | includes the authenticator step and the studio chooser |
| Fresh sign-in to the no-access page (agent) | 12.7 s | then 6.0 s to CRM Home |
| Studio Dashboard → CRM Home | 7.0 s | after "Open CRM" |
| CRM Home (5 loads) | 4.7-10.1 s to network idle | the 10 s loads had DOMContentLoaded at 2.8-5.3 s |
| Pipeline card → trip | 7.1 s | old page shown meanwhile |
| Builder draft (4 loads) | 5.9-10.6 s | |
| AA search in the drawer | 1.2 s | good |
| CRM → studio ("Open Content studio") | 5.4 s | |

## Ranked recommendations (kit first)

| # | What | Where | Impact | Effort | Status |
|---|---|---|---|---|---|
| 1 | Member-created trips: `POST /trips` + one "New trip" drawer (Pipeline primary, client profile, Home, Inbox), phone / walk-in / e-mail sources, e-mail optional, verbal consent recorded | API `routers/pipeline.py`, web; kit `PageHeader` create slot | high | M | **new** |
| 2 | One door: `/` sends each person to their area (CRM-only → `/home`, both → last used, per-agency default in Settings) | `proxy.ts:198`, `:339` | high | S | new evidence for batch 1 page 1 |
| 3 | Map `aa_product_not_found` and show drawer errors under the field, in view | `lib/builder.ts:203-228`, kit `Field` | high | S | **new** |
| 4 | Kit `TourPicker` with country, days, agency "from" price and a bookable badge, "Bookable only" default; used by builder, AA prices, studio Marketplace | CIS kit core → `kit-sync` | high | M | **new** |
| 5 | Drawer shows agency net, RRP, suggested sell and margin before "Add AA item" | `BuilderAaDrawer.tsx`, API quote preview (GET) | high | M | **new** |
| 6 | Kit DataTable `noMatchTitle` + "Clear search" when a filter leaves no rows | `_kit/core/DataTable.tsx:587-588` | medium | S | known (CIS batch 3 X-4), new evidence on both AA price pages |
| 7 | Inbox of all client conversations with "Needs reply", reading pane, reply in place | `app/(crm)/inbox`, trip `RecordLayout` (L3) | medium | M | **new** |
| 8 | One "Plan and billing" page from both areas, per-line unit prices, one plan name | kit shell account menu, `settings/team`, studio billing | medium | S-M | **new** |
| 9 | One AA price source for CRM and studio ("3 of 844" vs "2 of 844") | `aa/tariff` vs `studio/aa-prices` | medium | S | **new** |
| 10 | Search box: render nothing (or a visibly disabled input) while search is off; add "Create trip / client" actions when on | `CrmShell.tsx:266-272`, `lib/search.ts` | medium | S | **new** |
| 11 | Proposal panel: builder default, text proposal collapsed | `ProposalPanel.tsx:364-425` | medium | S | **new** |
| 12 | ISO departure dates in the drawer through `formatDate`; no "Our own date" default on fixed-departure tours | `BuilderAaDrawer.tsx:274-280` | low | S | **new** |
| 13 | Partner login heading names "Adventure Asia Partner" | Cognito managed login branding (Infra) | low | S | **new** |
| 14 | Hosted inquiry form brand heading in `accentDeep` | client-host `CenteredCard` | low | S | **[AA-1199]** Q3 (new location) |
| 15 | Studio Facts: country select, kit `DateField` | `BrandFacts` form | low | S | README M7 (new place) |

Standing rules checked on this walk: product UI opened in English for both roles; no issue IDs on any journey page
(the synthetic trip titles carry "SYNTHETIC S290" test data only); only USD shown (the CRM AA prices offers a
one-currency select, known); the tenant saw no internal quality scores (studio content shows status and "AI-assisted"
only); the pipeline thresholds stay constants (batch 2 X-4, not repeated).

## Stop points (writes not made)

- Not submitted: "Add client" (`POST travelers`), the hosted inquiry form "Send my inquiry" (creates a lead and trip),
  "Start the builder" / "Save draft" on the Proposal panel, "Add AA item" (live AA quote + block), "Publish v1",
  "Send to the client", Add a fact (studio), any Settings save, invitations.
- Not opened: Reveal on the client profile (writes an audit row with a reason), Inbox "Open" (none existed),
  "Ask AA for extra nights".
- Not checked: the assistant role, Vietnamese UI, dark mode on this walk, the search palette when switched on (off
  for this agency), keyboard-only operation of the builder drawer.
