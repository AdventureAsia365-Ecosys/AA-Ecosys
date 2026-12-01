# Role journey: traveller (TripPlanner) and agency prospect (commercial site)

S300 full UI/UX audit, journey lane. Read-only: nothing was submitted, no form was sent, no Dev data changed. The
"Send to an advisor" button was pressed once on the AA demo planner: it is a demo that sends nothing and collects no
contact details (`apps/AA-TripPlanner-Web/frontend/lib/advisorDemo.ts:1-5`, confirmed by the notice it shows). The
"Book a demo" links were read, not opened (they are `mailto:`).

- Hosts: TripPlanner <https://tripplanner.lumiguides.it.com> (the AA demo tenant `aa-tripplanner`), commercial site
  <https://partners.lumiguides.it.com>. Code: TripPlanner `apps/AA-TripPlanner-Web/frontend` at `4167bcf` (origin/main
  is `547bad4`, a release-notes commit on top), site `apps/AA-Website` at `6ec225d`.
- How: headless Chromium (Playwright from `tools/uat`), 1440x900 desktop and 390x844 touch phone, light theme, fresh
  browser context per run, clipboard permission granted so the share link could be read back. axe-core injected on
  every page (WCAG 2.0/2.1 A+AA, **2.2 AA**, best practice). The walk script and the timing probe are kept beside
  this file: [traveller-walk.cjs](traveller-walk.cjs), [traveller-plan-timing.cjs](traveller-plan-timing.cjs); raw axe
  output: [traveller-axe.json](traveller-axe.json).
- Screenshots (WebP): `../shots/tripplanner/j1-*.webp`, `../shots/site/j2-*.webp` (paths below are relative to this
  folder's parent, `full/`).
- Timings: WSL desktop, fast line, no throttling, Dev (no CDN page cache). Read as relative.

Builds on the first pass ([../../audit/tripplanner-and-site.md](../../audit/tripplanner-and-site.md), findings F1-F15,
and README §5 Q/M rows). Those findings are only referenced here when this walk added new evidence. Coverage tags:
**[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** planner search + issue IDs + copy
(M12a, Q9, Q10), **[AA-1201]** type/spacing tokens + lint + axe/Web Vitals in CI (M1, M15), **[first pass Fn]**
already reported but not in Linear yet, **NEW** = not reported before.

## 1. Journey J1: traveller plans and shares a trip (TripPlanner)

Task: "I want a trek in Nepal. Find one, make it mine, send it to my partner."
Path walked: home → Destinations → Nepal → first tour (Everest Base Camp Trek, 15 days) → "Customise this trip" →
planner → "Share link" → partner opens the link on another device (fresh browser context).

### 1.1 Steps, clicks, time

| # | Screen | Action | Clicks desktop / phone | Time to usable | Friction seen |
|---|---|---|---|---|---|
| 1 | Home `/` | read hero, open Destinations | 1 / 2 (phone: menu first) | 3.8 s cold load (2.7 s phone) | Hero promises "tailor-made with an advisor": the AA demo cannot hand off (T2). |
| 2 | `/destinations` | pick Nepal ("81 tours · 1-24 days") | 1 / 1 | 0.5 s | none new (photo-less tiles: first pass F6). |
| 3 | `/destinations/nepal` | pick a tour card | 1 / 1 | 0.3 s | Only 12 of 81 tours, in a sideways carousel, no filter or sort; the rest "in the planner" (T4). |
| 4 | Tour page | "Customise this trip" | 1 / 1 | 0.7 s | No price on 24 of 24 sampled tours, no cancellation terms (T5); "Included" list shows heading rows and another tour's permits (T3). |
| 5 | `/plan?tour=…` | wait for the trip | 0 / 1 (phone: "Your trip" tab) | **5.4-8.8 s** to the first day row (202 bot check, then reload; 567 KB JS) | Phone lands on the map with the filter sheet over it, the trip is on another tab (T6); 15-day tour becomes "10 days · tour day 2-14" (first pass F8, M12b). |
| 6 | Planner | "Share link" | 1 / 1 | 0.8 s | Works: link copied, clear status. The working end action is a 26 px secondary pill; the full-width gold button is the demo dead end (T1). |
| 7 | `/plan/shared#…` (recipient) | read the trip | 0 | 5.0-5.4 s | Generic "Trip plan" title, no tour name, no map, no photos, no way to contact anyone; link preview has no image; a stop shows "Everest North Base Camp, China" (T7, T3). |
| | **Total** | | **5 / 7 clicks, 6 screens** | ~25-30 s wall time of which 5-9 s planner wait | |

Context kept (good): a reload of `/plan` keeps all 10 days (guest trip on the server), and Back from the planner
returns to the tour page (walk log `after-reload`, `after-back`). Context lost: re-opening `/plan` shows the trip in
the panel but the map at whole-Asia zoom with "All countries" (`../shots/tripplanner/j1-plan-return-advisor-demo-1440.webp`, T8).

### 1.2 Findings (ranked)

#### T1. The planner's main button is a dead end on the AA demo; the action that works is the smallest control (high / S) NEW

- Evidence: `../shots/tripplanner/j1-plan-from-tour-1440.webp` and `j1-plan-trip-tab-390.webp`: a full-width sticky gold
  "Send to an advisor" (`components/TripPanel.tsx:625-632`) is the only primary action; pressing it shows "This planner
  is a demo ... trips are not sent to an advisor from here" (`j1-plan-return-advisor-demo-1440.webp`,
  `TripPanel.tsx:592-603`, `lib/advisorDemo.ts:20-24`). The toast after "Customise this trip" says "Make it yours, then
  send it to an advisor" (same screenshot, bottom centre). The tour page rail says "No payment to send a draft". The
  one thing a traveller can finish here, "Share link" / "Print view", is a `text-xs` `py-1` pill 26 px tall
  (`components/ShareTrip.tsx:40-58`; walk log `plan-state.shareVisible.h = 26`).
- First pass F15 noted the advisor copy as a small expectation issue; this walk shows it is the end of the main
  journey: every route through the planner ends on the demo notice.
- Recommendation: when the tenant is the AA demo (`ADVISOR_HANDOFF_DEMO`), make the sticky footer action "Share this
  trip" (primary) + "Print / PDF" (secondary), and show "Send to an advisor" only on a served agency tenant, where it
  opens the real `LeadForm` (`components/LeadForm.tsx`). Change the toast and the tour rail copy in the same flag.
  One flag, three strings, one button swap.
- Best in class: Wetu and Travefy end the builder on "outputs" (web link, PDF, app) from the same itinerary
  ([../../research/travel-b2b-market.md](../../research/travel-b2b-market.md) §1 rows Wetu/Travefy, §3 "build once,
  output many"); NN/g: one primary action per screen, and it must work (README §2 row 13).

#### T2. Traveller-facing copy promises an advisor hand-off the AA demo does not offer (medium / S) NEW (extends F15)

- Evidence: home `h1` "Plan your Asia adventure, tailor-made with an advisor" (walk log `facts:home`); planner header
  "Pin experiences · build your trip · hand off to an advisor"; tour rail "an advisor prices and confirms it with you"
  (`../shots/tripplanner/j1-plan-from-tour-1440.webp`); versus `DEMO_NOTICE` (`lib/advisorDemo.ts:20-24`).
- Recommendation: one demo-tenant copy set (home h1, planner tagline, tour rail, toast) that says what happens today:
  "Plan it on the map, then share it with your travel agency". Keep the advisor wording for served agency tenants,
  where it is true. Put the strings next to `DEMO_NOTICE` so they switch together.
- Principle: match between system and the real world; do not promise what the next step will not do
  (https://www.nngroup.com/articles/ten-usability-heuristics/).

#### T3. Tour and stop content that breaks trust: heading rows in "Included", other tours' permits, a stop in the wrong country (high / S for the parser, content for the rest) NEW

- Evidence:
  - `../shots/tripplanner/j1-tour-included-header-rows-1440.webp`: on Everest Base Camp Trek the "Included" list starts
    with an item "Included" and "Not included" starts with "Excluded". A sample of 24 tour pages (12 each from the
    first page of Nepal, Japan, India, China; `curl` of the server HTML) found 4 with such heading rows. Cause:
    `lib/text.ts:4-10` `splitLines` keeps every line of the source text, including its own section headings.
  - Same screenshot: the EBC tour lists "Annapurna Conservation Area permit", "Upper Mustang restricted area permit",
    transport to Pokhara and "the Touch Kailash team" (a supplier name). None of these is on an Everest route: the
    source text was copied from another tour.
  - `../shots/tripplanner/j1-shared-ebc-china-1440.webp`: in the planner and the shared view, day 6 "Everest Base
    Camp" resolves to "Everest North Base Camp, China" (the trek goes to the south base camp in Nepal) while the trip
    summary says "1 country".
  - Stop names shown as day titles are raw phrases: "a Hindu temple", "historical places in the Kathmandu valley"
    (`j1-shared-view-1440.webp`).
- Recommendation: (a) TripPlanner, now: drop list lines that only repeat a section heading
  (`/^(included|excluded|inclusions?|exclusions?|not included)\s*:?$/i`) in `splitLines`, with a unit test.
  (b) CIS content checks, systemic: a lint in the tour quality pipeline that flags permits/regions not on the tour's
  route and supplier names in public text, and a place-match check that a resolved place's country is one the tour
  visits (the "tour country as is" rule keeps the tour's country, but a stop's place still needs to be the right one).
  These stay "flag for review", never silent rewrites (source-fidelity rule). (c) Use the place's display name
  ("Pashupatinath Temple") as the day title when the component name is a generic phrase.
- Best in class: GetYourGuide's supplier portal keeps photos, text and itinerary in one product-details view checked
  together, and its cards surface "key info" only from that verified record
  ([../../research/travel-b2b-market.md](../../research/travel-b2b-market.md) §1 GYG row); Baymard: inclusions and
  requirements are the facts travellers check before they commit (https://baymard.com/blog/travel-site-ux-best-practices).

#### T4. A country page shows 12 of 81 tours and sends the rest to the heaviest page (medium / M) NEW

- Evidence: `../shots/tripplanner/j1-country-12-of-81-1440.webp`: "Showing 12 of 81. Open one and change it day by
  day." in a horizontal carousel with Previous/Next, and "See them all in the planner →"
  (`app/destinations/[country]/page.tsx:165-174`). No duration/style/difficulty filter, no sort, no list view; the walk
  found no control on the page except "Reduce motion" (walk log `country-tours.controls`). The planner it links to is
  the 567 KB JS page with a 202 bot check (5-9 s, §1.1 step 5). The hero chips are "Trek / Transit / Other" and the
  intro says "Typical days include trek, transit, other" and lists "Tribhuvan International Airport" as a place the
  tours "take in" (same screenshot).
- Recommendation: a "All 81 tours" list section on the country page (server-rendered, paged), with 4-6 domain
  filters as chips (duration band, activity, difficulty, month) and a sort, built once as a kit `TourGrid` + filter
  chips so the agency tenant pages reuse it. Keep "See them on the map" as a secondary link. Drop "Transit"/"Other"
  and airports from the generated country summary (they are day types, not reasons to go).
- Best in class: Baymard: lists without filters force users to open every item; 5-10 industry filters (duration,
  difficulty, family) and applied-filter chips
  ([../../research/travel-b2b-market.md](../../research/travel-b2b-market.md) §2 and §3 "Search and filter of
  tours"); split map + list where zooming the map narrows the list (same file §2, Baymard split view).

#### T5. No price or cancellation terms anywhere on the traveller path (medium / M, product decision) NEW

- Evidence: 0 of 24 sampled tour pages render the "from" price line (`data-testid="from-price"`,
  `app/tours/[slug]/page.tsx:247-256`, fed from `booking.v_from_prices`, `backend/browse/catalog.py:585-659`); 3 of 24
  mention "cancel" and only inside exclusions ("flight delays/cancellations"). The walk log `tour-info` on EBC:
  `hasPrice: false`, `hasCancel: false`. The page footnote says prices are confirmed in the official quote.
- Why it matters: price is the first filter travellers apply; without it they must contact someone for every tour.
  In the B2B model AA does not sell to travellers, so the answer may be "price comes from your agency", but the page
  should say that, not stay silent.
- Recommendation: either fill `v_from_prices` for the public catalogue (Booking owns it) so the existing line shows, or
  show an explicit "Price: quoted by your travel agency" fact in the key-facts row on the AA demo, and the agency's
  from-price (already built, `components/site/AgencyFromPrice.tsx`) on agency tenants. Add the cancellation summary
  as a key fact once Booking has a policy per tour.
- Best in class: tour cards carry photo, duration, "from" price and a policy badge; up to 83 % of sites lack full
  cancellation info and it costs conversions
  ([../../research/travel-b2b-market.md](../../research/travel-b2b-market.md) §2, §3; README §3.2 "Tổng giá trước").

#### T6. Phone: "Customise this trip" lands on a map covered by filters; the trip is one tab away (medium / S) NEW (adds to F5 / M12b)

- Evidence: `../shots/tripplanner/j1-plan-from-tour-390.webp`: after the tap the phone shows the Explore tab with the
  filter sheet over the top ~45 % of the map, the route pins behind it, and a toast "... is on your trip"; the trip
  itself needs a tap on "Your trip 10" (`j1-plan-trip-tab-390.webp`). `app/plan/PlannerApp.tsx:314` opens the trip
  tab only for `?ask=1` ("Ask an advisor"), not for "Customise this trip". F5 reported the open filter panel; the new
  point is that the hand-off from the tour page lands on the wrong tab.
- Also: the phone bottom bar (Explore / Your trip / Chat, `PlannerApp.tsx:225-260`) is three plain buttons with no
  selected state for assistive tech (`aria-pressed`/`aria-current` or a `tablist`), while the desktop panel uses a
  proper `role="tab"` (`PlannerApp.tsx:83-98`).
- Recommendation: open "Your trip" whenever the URL carries a `tour` (the traveller just chose a trip), with the map
  one tap away; mark the selected bottom-bar item (`aria-current="page"` or the kit tab pattern) and build that bar
  once in the kit as `BottomTabs` (the CIS kit already has `app/_kit/BottomNav.tsx`).
- Principle: keep the user's context across a hand-off; on phones, filters in a tray over results, results first
  (https://www.nngroup.com/articles/mobile-faceted-search/).

#### T7. The shared trip is a bare list: no name, no map, no photos, no next step for the recipient (medium / M) NEW

- Evidence: `../shots/tripplanner/j1-shared-view-1440.webp`: title "Trip plan" (`components/SharedTripView.tsx:73`,
  "Trip plan · {agency}" on agency tenants), "10 days", 10 day cards with icons only (the cards take
  `photo_url_small` when present, `SharedTripView.tsx:124`; none showed here), no map, no tour name. Actions: "Print or
  save as PDF", "Plan your own trip" (a blank planner, `SharedTripView.tsx:194-197`), "Add to calendar". The recipient
  cannot ask anyone about this trip. Link preview: `og:title` "Shared trip · Adventure Asia", no `og:image` (walk log
  `shared-view`; `app/plan/shared/page.tsx:7-8`); the link is 425 characters of UUIDs (walk log `share-result`).
- What is right: the privacy design (ids only in the fragment, nothing stored, `lib/shareTrip.ts:1-9`), clear
  "Link copied. Anyone with it sees this trip and cannot change it.", 0 axe violations, a working print sheet and
  `.ics` export.
- Recommendation: (a) carry the source tour title in the fragment as a tour id (already a catalog id, so no free text)
  and show "Based on Everest Base Camp Trek" as the h1; (b) render the same static route map the tour page uses
  (light/dark static image) above the days; (c) replace "Plan your own trip" with "Open in the planner" that loads
  these stops as a new guest trip (decode is already there); (d) on agency tenants add the agency's contact block;
  (e) a static branded `og:image` for `/plan/shared` (first pass F14 asked for it on catalog pages; the share link is
  the page most likely to be pasted into a chat).
- Best in class: Wetu "Map Itinerary" and web output put the route map and day photos on the shared page; Travefy
  gives each client a branded landing page ([../../research/travel-b2b-market.md](../../research/travel-b2b-market.md)
  §1 Wetu/Travefy rows, §3 "Map + list layouts"). Open Graph image for link previews: https://ogp.me/.

#### T8. Coming back to the planner, the map does not show the trip (low-medium / S) NEW

- Evidence: `../shots/tripplanner/j1-plan-return-advisor-demo-1440.webp`: `/plan` re-opened with a 10-day Nepal trip
  in the panel; the map is at whole-Asia zoom with country "All countries" and grey clusters everywhere. Right after
  "Customise this trip" the map also showed all of Asia for at least ~3 s after the day list appeared
  (`j1-plan-from-tour-1440.webp`), then fitted Nepal (it was fitted ~13 s later in the share step capture).
- Recommendation: on load with a non-empty trip, fit the map to the trip's stops first (the engine already has
  `fitBounds`, `lib/map-engine/engine.ts:131`) and set the country filter from the trip when it has one country.
- Principle: the map and the list show the same set (https://baymard.com/blog/accommodations-split-view).

#### T9. Planner wait: 5-9 s from "Customise this trip" to the first day row (medium / M) [first pass F13; AA-1201 measures it]

- New numbers (clean runs, [traveller-plan-timing.cjs](traveller-plan-timing.cjs)): document answered `202` then
  `200` every time; first day row attached after 8.8 s and 5.4 s on the phone profile, 8.2 s on desktop; 567 KB of
  script; CLS 0-0.012 (better than the 0.077 the first pass measured on the no-tour page). The tour page itself is
  0.7 s. No change to F13's recommendation (branded loading state during the bot check, skeleton rows, lazy chat/lead
  form); add a journey timing to the AA-1201 Web Vitals work: "tour CTA → first day row" as a tracked metric.

### 1.3 Accessibility on the journey (axe-core, WCAG 2.2 AA tags)

| Page | Desktop 1440 | Phone 390 | Status |
|---|---|---|---|
| Home, `/destinations`, tour page, shared trip | 0 | 0 (tour page: 1) | Phone tour page: `region` (moderate) on the sticky "Customise / Ask" bar, a `div.fixed` outside any landmark (`app/tours/[slug]/page.tsx:547`). NEW: wrap it in `<aside aria-label="Trip actions">`. |
| `/destinations/nepal` | `landmark-unique` (moderate, 1) | same | NEW: the photo ribbon `#around` (`app/destinations/[country]/page.tsx:316-318`) repeats a landmark role and name already used on the page; give it a unique label or drop the region role. |
| `/plan?tour=…` | `target-size` (**serious**, 6), `page-has-heading-one` (moderate), `aria-allowed-role` (minor, 10) | `aria-allowed-role` (10), `landmark-unique` (`header > nav`) | `target-size`: "Show on map", "Activities here", "+ extra night" are bare 11 px text buttons (`components/DayList.tsx:266-296`). This is the WCAG 2.2 rule; it extends first pass F3 (11 px planner text, M12b, not in Linear). `page-has-heading-one`: [AA-1199] Q6. `aria-allowed-role`: the map's trip-stop marker `<button>`s ("Day 1: …", `components/MapView.tsx:821-824`) carry a role axe rejects on a button (likely added by the map library's Marker wrapper), NEW. |
| Site home | `color-contrast` (serious, 1, `.off`) | same | [first pass F15] decorative "Your data" pill. |

Keyboard path: not re-walked (first pass: visible focus on the first six Tab stops of every catalog page; map pins are
reachable through the "List of tours" toggle).

## 2. Journey J2: agency prospect on the commercial site

Task: "I run a small agency. What is this, what does it cost for my team, how do I start?"
Path walked: land → "See prices" (phone: "Pricing" in the section bar) → switch Content Studio tier to Growth → Yearly
→ estimator: +1 CRM seat, tick "Founding agency" → "Book a demo".

### 2.1 Steps, clicks, time

| # | Section | Action | Clicks desktop / phone | Friction |
|---|---|---|---|---|
| 1 | Hero | read offer, "See prices" | 1 / 1 | none: clear h1, two CTAs, live product demos below (strength). |
| 2 | Pricing cards | tier Growth, Yearly | 2 / 2 | tiers do not say what they add ([first pass F12 / M14], not in Linear). |
| 3 | Estimator | seats +1, founding | 2 / 2 | clear: "3,318 USD per year", explains why the founding offer wins over the combo (`../shots/site/j2-estimator-1440.webp`). |
| 4 | Estimator / Founding / Contact | "Book a demo" | 1 / 1 (opens the mail app) | the estimate is not in the e-mail (S1); no product to try (S2); no stated reply time (S3). |
| | **Total** | | **6 / 6 clicks, 1 page** (5,683 px desktop, 10,953 px phone, ~13 phone screens) | Sign-up is "write us an e-mail" by design until slice 2 (`apps/AA-Website/CONTEXT.md:19`, `:57`); not re-reported. |

Load: 3.1-4.3 s cold, 0 console errors, 0 forms, 9 `mailto:` links, 0 links to any product host (walk log
`site-links`).

### 2.2 Findings

#### S1. The estimate the prospect just built is lost at "Book a demo" (medium / S) NEW

- Evidence: the estimator's "Book a demo" (`apps/AA-Website/site/index.html:531`) is the same
  `mailto:<company-mailbox>?subject=Demo%20request%3A%20Adventure%20Asia%20Partner` as the other eight links
  (`tools/build.py:162`); nothing of the chosen plans, seats, billing period or founding choice goes with it (walk log
  `estimator.cta`). The contact section then asks the prospect to retype "your agency's name, your country and the
  products you are interested in" (`index.html:571`).
- Recommendation: `site.js` rewrites the estimator's link on every change to add a `body=` with the selection
  ("Content Studio Growth, CRM Core x 4 seats, TripPlanner Hosted, yearly, founding: yes, estimate 3,318 USD/yr") plus
  blank lines for agency name and country. Still no data collected by AA and no form (the CONTEXT "no input" rule
  holds: the text lives only in the visitor's mail app). When slice 2's CRM form arrives, pass the same selection as
  hidden fields.
- Best in class: Stripe and other self-serve pricing pages carry the chosen plan into the next step; the B2B research
  rule "URL is state" (README §3.1 "URL là trạng thái"; https://vercel.com/design/guidelines) applies to the hand-off
  too. Baymard: never make users re-enter what they already gave.

#### S2. Prospects cannot see a real product, though the TripPlanner demo is public (medium / S, after Q2) NEW

- Evidence: walk log `site-links.external = []`: the site links to no product host; the "Products" section shows
  three scripted mini demos (strength, `index.html:255-398`). The AA TripPlanner demo is live and public
  (<https://tripplanner.lumiguides.it.com>), but today it would show the synthetic test tour on its home (README Q2) and
  the dead-end advisor button (T1).
- Recommendation: after Q2 and T1, add "Try the demo trip planner" under the TripPlanner product card (opens the
  demo tenant in a new tab). Later, the same for a read-only Content Studio sample. Keep "Book a demo" as the primary.
- Best in class: Stripe Apps onboarding: "demo content that shows the top function" before sign-up
  ([../../research/b2b-patterns.md](../../research/b2b-patterns.md) §8); Travefy and Wetu publish live sample
  itineraries as their proof ([../../research/travel-b2b-market.md](../../research/travel-b2b-market.md) §1).

#### S3. "Book a demo" does not say what happens next or when (low / S) NEW

- Evidence: stop 1 of "How it works" says "Tell us about your agency. We show you the products on a demo account"
  (`index.html:411`); no reply time, no "what to include" next to the hero CTA, and on a phone without a mail app the
  link does nothing (the site's own comment, `site/assets/js/site.js:511`; the Copy address button is the fallback).
- Recommendation: one line under each "Book a demo": "We reply within N business days" (N from the CIS plan settings
  snapshot `content/pricing.json`, so it is editable, not page copy) and make "Copy address" visible next to the hero
  button on phones (it is already there on desktop, `index.html:64`).
- Principle: visibility of system status, set expectations before the action
  (https://www.nngroup.com/articles/ten-usability-heuristics/).

Not re-reported (first pass, unchanged by this walk): mobile section bar cut off without a scroll cue (F11, Q16),
24 literal font sizes (F10, [AA-1201] M1), no Open Graph on the site (F14, Q16), tier comparison (F12, M14),
decorative pill contrast (F15).

## 3. What a best-in-class version of these two journeys looks like

| Moment | AA today | Best in class (source) | Smallest AA step |
|---|---|---|---|
| Find a tour in a country | 12-card carousel, rest in planner | full list + 5-10 filters + chips; split map/list (Baymard via research §2-3) | T4 kit `TourGrid` |
| Judge a tour | days, highlights, inclusions; no price, no cancellation | photo, duration, from-price, policy badge, cancellation beside price (Baymard; GYG) | T5 price/"quoted by your agency" fact |
| Make it mine | one tap, 5-9 s wait, lands right on desktop, wrong tab on phone | builder opens on the trip with the map redrawn as you build (Wetu route builder) | T6, T8, T9 |
| Finish | "Send to an advisor" demo notice | outputs: link, PDF, map itinerary, app (Wetu outputs; Travefy client page) | T1 swap primary to Share |
| Recipient | bare list, no name/map/preview | branded page with map and photos (Wetu Map Itinerary; Travefy) | T7 |
| Agency evaluates | scripted demos, prices, estimator | live sample + plan carried into contact/sign-up (Stripe onboarding) | S1 mailto body, S2 demo link |

## 4. Kit-first and standing-rule notes

- Built once, in the kit (ADR 0016, canonical `apps/AA-CIS-App/frontend/app/_kit/core`): the country tour list
  (`TourGrid` + filter chips, T4), the phone bottom tab bar with selected state (T6), and a share/output block
  pattern (T1, T7) belong in the kit so agency tenant pages and the CRM proposal view reuse them. The heading-row
  filter (T3a) is TripPlanner `lib/text.ts`; the content checks (T3b) are CIS pipeline.
- Editable in admin: the "reply within N days" (S3) and the 2-30 day range (first pass F9) come from settings, not
  constants.
- English UI, no issue IDs, USD only: the walk saw English everywhere and USD only on the site; one hard-coded
  English label "Shared trip" in `components/SharedTripView.tsx:185` bypasses the planner message tables (Vietnamese
  agency tenants would see it in English), NEW, small.
- Tenants see content only: no internal scores were visible on any traveller page walked.

## 5. Not walked

- An agency tenant's planner (`/{slug}/plan`) and its real `LeadForm` submit: no served agency tenant was used, and
  submitting would write a lead. The demo hand-off was the only "send" path pressed.
- Planner search, chat narration and route finder (covered by first pass F2/F5, [AA-1200] M12a).
- Dark theme on this journey (first pass F4/M13 covers the planner map in dark mode).
- Real phone browsers (Safari share sheet: `navigator.share` is used on coarse pointers, `ShareTrip.tsx:25-29`; headless
  Chromium has no share sheet, so the clipboard path was tested).
