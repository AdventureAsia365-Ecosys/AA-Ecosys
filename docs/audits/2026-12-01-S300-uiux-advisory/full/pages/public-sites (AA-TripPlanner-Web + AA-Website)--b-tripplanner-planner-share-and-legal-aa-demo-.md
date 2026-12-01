---
id: OPS-08-s300-uiux-full-public-sites-b-tripplanner-planner
title: "S300 full UI/UX audit: public sites, batch B (TripPlanner planner, share and legal, AA demo)"
description: "Page-by-page audit of the TripPlanner planner on the AA demo (empty map, route finder, tour route pinned, the ask flow and the chat tab), the read-only shared trip view and the draft privacy and terms pages: live captures at 1440 and 390, two dark captures, axe-core 4.13 with WCAG 2.2 AA on each, code read at the live build, scores on ten heuristics, top issues and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-tripplanner-web]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# Public sites, batch B: TripPlanner planner, share and legal (AA demo)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or submitted. The only state any
capture created is the anonymous guest trip that every visitor to `/plan?tour=…` gets (a guest cookie and its trip on
the planner's own table, by design). "Send to an advisor", "Compose" (the AI narration) and the chat "Send" button
were **not** pressed: the first is the demo hand-off, the other two would call a paid model. The chat suggestion chip
was clicked only to fill the input (no request).

## How the evidence was taken

- **Live** on <https://tripplanner.lumiguides.it.com>, 01/12/2026. The main capture run was at ~13:05 (+07). At ~13:25
  `GET /api/health` answered **0.19.0, `git_sha` `d026bef`**, which adds a visually hidden page heading and a skip link
  to the planner (#316, merged 13:01). A re-check at that build is recorded under `recheck_13_25` in the axe JSON below.
  Code is read at **`origin/main` = `d026bef`**; every file cited below is the same in the local checkout (`4167bcf`)
  except `app/plan/PlannerApp.tsx` and `lib/planner.messages.ts`. Paths are relative to `apps/AA-TripPlanner-Web/frontend/`
  unless they start with `backend/`.
- **Records used:** tour `3fa33633-8502-4b53-a775-a0491fd2e509` (Ho Chi Minh Trail Cycling: Vietnam and Laos, 14 days,
  the first route the Vietnam route finder offers), source `ca1d7500-…`. The share link came from its "Share link" button
  (277-314 characters, fragment only).
- **Browser:** headless Chromium (Playwright 1.59.1 from `tools/uat`), one browser at a time, closed after each run, a
  fresh context per page. 1440x900 light for every page, 390x844 touch light (DPR 2) for the planner states and the
  three non-planner pages, dark (`prefers-color-scheme: dark`) for the pinned tour (`/plan?tour=…`), the shared trip and
  the terms page. The planner document is first answered `202` (bot check) then `200`, every run.
- **axe-core 4.13.0** (`frontend/node_modules/axe-core`), tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, **`wcag22aa`**,
  `best-practice`. Compact results, rendered-text sizes, small targets, vitals and the keyboard probe:
  [public-sites (AA-TripPlanner-Web + AA-Website)--b-tripplanner-planner-share-and-legal-aa-demo-.axe.json](<public-sites (AA-TripPlanner-Web + AA-Website)--b-tripplanner-planner-share-and-legal-aa-demo-.axe.json>).
- **Screenshots** (WebP, compressed): `../shots/tripplanner/b1-*.webp` … `b7-*.webp` (paths below are relative to
  `full/`). Raw captures and the probe scripts stayed in the session scratchpad.
- **Builds on** the first pass ([../../audit/tripplanner-and-site.md](../../audit/tripplanner-and-site.md), F1-F15), the
  README plan ([../../README.md](../../README.md) §5), the traveller journey
  ([../journeys/traveller.md](../journeys/traveller.md), T1-T9) and batch A of this lane. Tags: **[AA-1199]** kit a11y
  quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** planner search, issue IDs in Jobs, copy (M12a, Q9, Q10),
  **[AA-1201]** type/spacing tokens, lint, axe and Web Vitals in CI (M1, M15). Reported but not filed: **[Fn]**, **[Tn]**,
  **[Qn/Mn]**. **NEW** = not reported before. Findings already argued elsewhere are only listed with their tag.

## One correction since the first pass: `/plan` now has an `h1` and a skip link

The 13:05 axe rows for `/plan` still show `page-has-heading-one` (moderate) on every planner state. At 13:25, on
`d026bef`, the page has an `h1` "Trip Planner" (visually hidden) and "Skip to the planner" → `#planner-main` is the
**first Tab stop**. The next stops are the logo, the AI badge, the theme switch, the search box, "Filters", the
country picker and then the activity chips (recheck JSON `tab_order_first_14`). First pass F13 and README Q6 are
**done for `/plan`** [AA-1199 Q6]. The rest of F13 (skeleton, bundle, bot-check wait) stays open.

## axe summary (by rule and impact)

| Capture | Violations (rule, impact, nodes) |
|---|---|
| Shared trip 1440 light / 390 / 1440 dark, shared empty, privacy 1440 / 390, terms 1440 / 390 / dark | **0** |
| `/plan` empty 1440, route finder 1440, listbox open | `page-has-heading-one` moderate 1. **Fixed** at `d026bef` (above). |
| `/plan` empty 390, route finder 390 | `landmark-unique` moderate 1 (`header > nav` repeats the name of another `nav`) [T-journey §1.3]. |
| `/plan?tour=…` 1440 light **and dark**, `ask=1` 1440 | **`target-size` serious 4**: "Show on map", "Activities here" (79-81x17 px), `components/DayList.tsx:266-296` [T-journey §1.3, F3]. `aria-allowed-role` minor 6: the trip-stop markers `button.tp-stop-marker` [T-journey]. Plus the old `page-has-heading-one`. |
| `ask=1` 390 trip tab | `target-size` **serious 5** (adds "+ extra night" 70x17), `landmark-unique` 1. |
| Chat tab 390 | `landmark-unique` moderate **2**: also `section[aria-label="Plan with chat"]` twice, once in the desktop side panel and once in the phone view, both in the DOM. **NEW**, small: give the phone copy its own label or render only one. |

**Serious: one rule (`target-size`), the day-card text buttons.** Things axe does not flag, measured:

- Rendered text under 12 px: empty planner **14**, route results **32** (the five "Start with this route" buttons and
  every card line are 11 px), pinned tour **82** (10 px stat labels "DAYS / COUNTRIES / KM BY ROAD", 11 px day actions),
  shared trip 4, legal pages 2 (the header AI badge at 10 px and its "i" glyph at **8 px**, `components/AiLabel.tsx:123,135`)
  [F3, AA-1201 M1].
- Targets under 24 px: "Start with this route" **144x23**; day actions 17 px tall; the search input is 20 px tall inside
  its 36 px pill (the pill is the visual target, fine). The "✨ Compose" button is 26 px.
- Vitals (WSL, no throttling, read as relative): planner LCP 0.4-1.7 s, **567 KB JS** on every planner state [F13]; CLS
  **0.077** on the route finder [F13]; **shared trip CLS 0.201** (NEW, B5-1); legal pages CLS 0, 145 KB JS.
- Phone first paint: the planner paints the **desktop layout first** (side panel 400 px, no bottom bar at 357 ms), then
  the phone layout at 418 ms (`layouts:b1-390`). A 60 ms flash, invisible on a fast line, longer on a slow phone. NEW, low.

## Batch scores (1-5)

| Page | Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit | **Avg** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 `/plan` empty | 3 | 3 | 3 | 2 | n/a | 3 | 3 | 3 | 3 | 2 | **2.8** |
| B2 `/plan?country=Vietnam&days=7&travellers=2` | 3 | 2 | 3 | 1 | n/a | 2 | 3 | 3 | 2 | 2 | **2.3** |
| B3 `/plan?tour=…&source=…` | 3 | 3 | 3 | 3 | n/a | 3 | 2 | 3 | 1 | 3 | **2.7** |
| B4 `/plan?tour=…&source=…&ask=1` + chat | 3 | 4 | 2 | 3 | n/a | 3 | 3 | 4 | 3 | 4 | **3.2** |
| B5 `/plan/shared#v=1&s=…` | 3 | 4 | 3 | 3 | n/a | 4 | 5 | 4 | 3 | 4 | **3.7** |
| B6 `/privacy` | 4 | 4 | 4 | n/a | n/a | n/a | 5 | 4 | 2 | 4 | **3.9** |
| B7 `/terms` | 4 | 4 | 4 | n/a | n/a | n/a | 5 | 4 | 2 | 4 | **3.9** |

The batch averages **3.2**, the lowest of the public-sites batches (batch A 3.5). The pattern: the read-only pages (shared,
legal) are built from the kit and score well on structure, but their **words have drifted from what the product does**.
The planner states carry the weight of the product and score lowest. The causes are a few broken controls (B2-1,
B1-2), test data and wrong derived facts on a traveller's trip (B3-1, B3-2), and the 11 px / 17 px density that F3
already named.

---

## B1. Empty planner `/plan`

Shots: `../shots/tripplanner/b1-plan-1440-light.webp`, `b1-plan-390-light.webp`, `b1-plan-trip-tab-390-light.webp`,
`b1-plan-country-listbox-1440-light.webp`. Code: `app/plan/PlannerApp.tsx`, `components/FilterChips.tsx`,
`components/TripPanel.tsx`.

What works: a designed empty state ("Start building your trip" + three numbered steps + a search tip), a clear
desktop split (map left, trip/chat tabs right, `role="tab"`), the trip usable in 1.5 s after the bot check, `h1` and skip
link since `d026bef`, a sensible Tab order from the top (search before filters before map).

Top issues:

1. **B1-1 Filter panel over the map, two country controls, phone sheet over 45 % of the map [F5, M12b; T6].** Same as
   before (`b1-plan-1440-light.webp`, `b1-plan-390-light.webp`): "Country" in the panel and "Heading to…" in the route
   finder are two pickers for one idea. No new argument.
2. **B1-2 The country picker is a hand-made listbox with no keyboard model (medium / S, kit) NEW.** `FilterChips.tsx:191-240`
   builds `aria-haspopup="listbox"` + `role="listbox"` + `role="option"` buttons, but has no key handling at all (no
   `onKeyDown`, no `Escape` in the file). Live: Enter opens it, **ArrowDown does not move into the list, Escape does not
   close it** (`aria-expanded` stays `true`, the list stays on screen; recheck JSON `country_listbox`). A keyboard user
   must Tab through up to 15 options. The ARIA promises a listbox but the page does not behave like one, which is
   worse than a plain button list. The option rows are 12 px text with a 10 px region heading
   (`FilterChips.tsx:230`), and the right-hand number is an unlabelled `component_count` ("Vietnam 60", "China 1391",
   `b1-plan-country-listbox-1440-light.webp`). Travellers cannot tell what it counts, and it disagrees with the "1 tour"
   on `/destinations/vietnam` [F8].
   Recommendation: use the kit's select/combobox (ADR 0016: built once in `frontend/app/_kit/core`, synced) with the
   WAI-ARIA listbox keys (arrows, Home/End, type-ahead, Escape returns focus to the trigger). Label the count
   ("60 experiences") or drop it. The same component then serves the route finder's "Heading to…" (B1-1 merges the two).
   https://www.w3.org/WAI/ARIA/apg/patterns/listbox/ · https://www.w3.org/WAI/ARIA/apg/patterns/combobox/
3. **B1-3 The empty trip panel leaves a dead band and repeats the advisor promise (low / S) NEW + [T2].** At 1440, ~70 px of
   empty panel sits between the "Your trip" header and the "Plan from a tour route" card (`b1-plan-1440-light.webp`, y
   150-220). The card moves up into it once routes load (`b2-route-results-1440-light.webp`, card at y 180), which is the
   route-finder layout shift (B2-3). Step 3 says "…then send the draft to an advisor" and the header tagline "hand off
   to an advisor" [T2].
4. **B1-4 Header AI badge 8-10 px, "AA AI" on phones [F15, AA-1201].** Not argued again.

**Redesign idea.** Make the empty planner a **"three ways to start" screen**. The map stays full-bleed. One floating bar
at the top holds the search box and a "Filters (n)" button (filters open in a drawer on desktop and a bottom sheet on
phones, closed by default). The right panel (phone: the first tab) offers three equal cards: **Start from a real tour
route** (one country combobox + a days stepper, B2), **Pin places from the map** (the three steps, shortened), and **Ask
the assistant** (opens the chat tab). One country control drives both the map and the route finder. The primary action
is the route finder, because it is the fastest path to a full trip.

## B2. Route finder pre-filled `/plan?country=Vietnam&days=7&travellers=2`

Shots: `../shots/tripplanner/b2-route-finding-1440-light.webp` (loading), `b2-route-results-1440-light.webp`,
`b2-route-390-light-explore.webp`, `b2-route-390-light-trip.webp`. Code: `components/RoutePlanner.tsx`.

What works: the URL is the state (country, days and travellers pre-fill the form, "Planning for 2 travellers"), five
real routes with their source tour and day range, the route drawn on the map when the list renders, and the phone
lands on the trip tab with the results.

Top issues:

1. **B2-1 The days field cannot be typed: it clamps on every keystroke (high / S) NEW.** `RoutePlanner.tsx:143`:
   `onChange={(e) => setDays(Math.max(2, Math.min(30, Number(e.target.value) || 2)))}`. Typing the first digit "1"
   becomes 2 at once, so **select-all + "14" gives 24, "10" gives 20, and clearing gives 2** (live, `days-input:b2` in the
   JSON). A traveller cannot enter 10-19 days by keyboard, the most common lengths for the catalogue's long tours; only
   the spinner arrows work. The 2-30 range is a constant here (`:59`, `:140-143`) and again in the home search (F9).
   This is not F9: that one clamps silently **on blur** on the home page, this one breaks typing on the planner.
   Recommendation: keep the raw string in state, validate on blur/submit with an inline message ("Choose 2-30 days"),
   or use a kit `NumberStepper` (− 7 +) with the range read from the planner settings in the admin
   (thresholds-editable rule). Add a unit test that types "14".
   https://www.nngroup.com/articles/errors-forms-design-guidelines/ · https://baymard.com/blog/inline-form-validation
2. **B2-2 Results are 11 px cards with a 23 px CTA, and every card says "7 days" [F3, F8, M12b].** `b2-route-results-1440-light.webp`:
   five cards, each headed "7 days" (the query, not the difference between them), the source tour name in 11 px, and
   the CTA as an outlined 11 px button 144x23. Four of the five routes start in Luang Prabang (Laos) for a Vietnam
   search. That is right by the "tour country as is" rule, but the card does not say "Laos → Vietnam". F3/F8 cover size
   and day counts. **NEW detail:** the card should carry the countries it crosses, and lead with the tour title, not
   the length everyone shares.
3. **B2-3 Loading looks like "nothing here" and the layout shifts (medium / S) NEW detail on [F13].** While routes load
   (`b2-route-finding-1440-light.webp`), the map is a blank cream globe, the button says "Finding…", and **the panel still
   shows "Start building your trip"** below. That is the empty state, not a loading state. Routes arrived 6.4 s after
   navigation in this run. When they arrive, the card jumps up ~40 px (B1-3) and CLS is 0.077. Recommendation: three
   skeleton route cards in the list's place (kit `LoadingState rows={3}`, already used by the shared view), the empty
   state hidden while a query runs, and the panel band reserved.
   https://www.nngroup.com/articles/skeleton-screens/ · https://web.dev/articles/optimize-cls
4. **B2-4 No-result state is one 11 px grey line (low / S) NEW.** `RoutePlanner.tsx:155-159`: "No tour route of about 7
   days in X yet — try another length." It gives no lengths that exist and no link to the country's tours.
   Recommendation: list the lengths that do have routes as chips ("Try 5, 10 or 12 days") and "Browse tours in X".

**Redesign idea.** Turn the route finder into a **results view**. A one-line form at the top (country combobox, a days
stepper, travellers) shows its query back as a heading: "5 routes of about 7 days through Vietnam". Below it sits a
list of route cards. Each card has the tour title (14 px) first, then a "7 of 12 days" chip, a "Laos → Vietnam" country
line, the first and last stop, and a kit `Button` size `sm` "Use this route". Hovering or focusing a card highlights its
line on the map. Skeleton cards show while loading. The no-result state offers the lengths that exist.

## B3. Tour route pinned `/plan?tour=3fa33633…&source=ca1d7500…`

Shots: `../shots/tripplanner/b3-tour-pinned-1440-light.webp`, `b3-optional-synthetic-1440-light.webp`,
`b3-narration-card-1440-light.webp` (panel crops after scrolling). Dark: captured, see the axe JSON `b3-1440-dark` (same
violations; the bright basemap is first pass F4/M13). Code: `components/TripPanel.tsx`, `components/DayList.tsx`,
`components/DayAddons.tsx`, `lib/mapbox.ts`, `lib/types.ts`.

What works: the whole route pinned in 3.8 s (first day row), a stats row (days, countries, km), "Share link" and "Print
view" near the top, numbered day cards with drag handles and a keyboard reorder model (arrow keys, Home/End, an
`aria-live` announcer, `DayList.tsx:477`), "Getting there" / "Heading home" blocks, "You might also like" chips, the
AI narration behind an explicit "Compose" button (no cost until asked).

Top issues:

1. **B3-1 Test data on a traveller's trip: five "SYNTHETIC S289 …" optional activities (high / S data, M system) NEW.**
   Day 7 (Cu Chi) offers "SYNTHETIC S289 Cu Chi tunnels half day", "… Mekong delta day trip", "… Saigon river dinner
   cruise", "… Saigon street food walk", "… Vietnamese cooking class" as tickable add-ons
   (`b3-optional-synthetic-1440-light.webp`; recheck JSON `tour_pinned_synthetic_addons`). They come from Booking's
   `booking.v_place_addons` (`backend/assembly/day_addons.py:4,54`). README Q2 found a synthetic **tour** on the public
   home (now retired, batch A). This is a second source of test data on the same public surface, and it carries a
   session code ("S289"). That breaks the "no internal IDs in UI" rule in spirit. Recommendation: now, unpublish or
   expire the S289 add-on offers on Dev (owner Booking, after checking that lane no longer needs them). System: extend
   Q2's synthetic flag to **every view a public app reads** (`catalog.*` and `booking.v_place_addons`), and run the
   Q2 title guard (`AA-\d+|SYNTHETIC|S\d{3}\b`) over add-on names too.
2. **B3-2 "Getting there: fly into Siem Reap (REP), then a domestic flight" for a trip that starts in Hue (high / S) NEW.**
   `b3-tour-pinned-1440-light.webp`: the arrival block tells a traveller to fly into Cambodia, then take a "domestic"
   flight, then an overland transfer of ~529 km to Hue. The cause is in code: the gateway is the **nearest airport by
   straight-line distance** from a hand-written table with two airports for Vietnam, Hanoi and Ho Chi Minh City
   (`lib/types.ts:259-263`, `lib/mapbox.ts:50-59`, `TripPanel.tsx:159-173`). Hue is closer to Siem Reap than to either.
   The same lookup **counts countries** (`TripPanel.tsx:175-184`): each stop is assigned the country of its nearest
   gateway, so the "2 countries" stat is a guess too. A stop in central Vietnam counts as Cambodia. The transfer wording
   comes from fixed km bands (`TripPanel.tsx:49-54`): Cu Chi to Ho Chi Minh City, 30 km, becomes "a private 4WD or boat
   transfer" (`b3-narration-card-1440-light.webp`).
   Recommendation: count countries from each stop's own place country (places keep their ISO country, catalog), and
   pick the arrival gateway **within the first stop's country** first (cross-border only when the tour itself starts
   abroad). Move the gateway list and the km bands into data the admin can edit (CIS settings or the catalog), with Da
   Nang, Hue and Nha Trang for Vietnam as the first gap. Until then, hide "Getting there" when the nearest gateway is in
   another country than the first stop.
3. **B3-3 The primary button is the demo dead end; the tour's "14 days" becomes "7 days" [T1, F8, M12b].**
   `b3-tour-pinned-1440-light.webp`: sticky gold "Send to an advisor" as the only primary, "Share link" a small pill.
   "Built from 1 Adventure Asia tour … tour day 1-12" for a 14-day tour that is now 7 days. Already argued. No new
   evidence beyond this tour.
4. **B3-4 Day cards: four 11-17 px text actions per card, raw phrases as titles (medium / S) [T-journey §1.3, T3c].**
   Axe `target-size` serious (above). Day 6 is titled "towards Pleiku through a wide valley of mountains and tea and
   coffee plantations". Day 4 is "waterfalls at Tad Lo". Day 2 "Ho Chi Minh Trail" has no "Show on map" (a line, not a
   point). **NEW detail:** each card repeats "Show on map / Activities here / + extra night / Remove" as separate text
   buttons, and that row makes the panel 1,752 px tall for 7 days. Recommendation: one 32 px "⋯" menu per card (kit
   `RowMenu`) with these four actions, "Show on map" also on a card click.
5. **B3-5 "✨ Compose": an emoji as the icon of the one AI action (low / S) NEW.** `b3-narration-card-1440-light.webp`: the
   emoji is the button's icon and renders as a box where no colour-emoji font exists (headless Chromium here, some
   Linux and kiosk browsers). The button is 26 px tall. Recommendation: the kit `Icon` (a sparkle glyph) and kit
   `Button` size `sm`, like every other action in the panel.

**Redesign idea.** Make the pinned trip a **trip workspace with one clear end action**. A sticky header shows "Your
7-day version of Ho Chi Minh Trail Cycling" with three stat chips (7 days · Vietnam, Laos · ~688 km), whose countries
come from the places. "Share this trip" is the primary (Send to an advisor only on an agency tenant, T1), with "Print /
PDF" as secondary. Below it: a compact "Getting there" line, then the day list. Each day card has a title, place, an
icon, a "⋯" menu and a collapsed "3 optional activities" disclosure, and the map highlights the day on focus. The AI
narration lives in a "Day-by-day story" section at the end with a kit button and the AI notice.

## B4. Ask flow `/plan?tour=…&source=…&ask=1` and the chat tab

Shots: `../shots/tripplanner/b4-ask-confirm-1440-light.webp` (a trip that already has stops), `b4-ask-390-light.webp`
(a fresh guest on a phone), `b4-chat-draft-1440-light.webp`. Code: `components/PlanPrefill.tsx`, `lib/planIntent.ts:28`,
`app/plan/PlannerApp.tsx:314`, `components/PlanChat.tsx`, `lib/planChat.ts:149`.

`ask=1` is what the tour page's "Ask an advisor" sends. On the AA demo it does what "Customise this trip" does (pins the
route) and opens the trip tab on a phone. It does **not** open the chat or an advisor contact.

What works: an empty trip gets the route at once, and a trip with stops is asked first ("Add … to your current trip?
Add its route / Not now", `PlanPrefill.tsx:77-92`), so nothing is merged silently. The tour params are dropped from the
URL once answered, so a reload does not ask again (`:17-28`). The chat tab explains itself in one sentence ("…suggests
one from the tours and places of this planner. Nothing changes in your trip until you apply a suggestion"). It offers
three suggestion chips, shows the AI notice under every model-written reply with a link to the terms' AI section
(`PlanChat.tsx:204-205`), and its phone view is clean (`axe` only `landmark-unique`).

Top issues:

1. **B4-1 "Ask an advisor" leads to the same planner with the same dead-end button (medium / S) NEW detail on [T1, T2].**
   On the demo tenant there is nobody to ask, so the link promises a conversation and delivers a route. Recommendation:
   on the demo, label the tour-page button "Ask about this trip" and send `ask=1` to the **chat tab** with the tour as
   context (the chat already answers from this planner's tours). On agency tenants keep the advisor hand-off.
2. **B4-2 The confirm prompt is a live region with buttons, focus does not move (medium / S) NEW.** `PlanPrefill.tsx:77`
   wraps the question and its two buttons in `role="status"`, and focus stays where it was
   (`confirm:b4 focusIsInPrompt false`). A screen-reader user hears the question once with no cue that it needs an
   answer. A keyboard user must Tab through the skip link, header, search, filters, 8 chips and the map controls to
   reach "Add its route". The prompt also says "(14 days)" while the trip it would make is 7 days (F8).
   Recommendation: a kit non-modal prompt (`role="alertdialog"`, labelled by its question, focus on the primary, Escape =
   "Not now", focus returned afterwards). Build it once in the kit, as the "GuestResetNotice" and toast patterns need
   the same thing.
   https://www.w3.org/WAI/ARIA/apg/patterns/alertdialog/
3. **B4-3 The chat has no "what is sent" line where the traveller types (low / S) NEW.** The AI notice appears only under
   replies. Before the first message, nothing near the input says that the typed text goes to an AI model, or links to
   the privacy section. The legal pages do not mention the chat either (B6-1). Recommendation: one muted line under the
   input, "Your message goes to an AI model to plan routes. Don't include personal details. How we use AI", in the
   planner message tables.

**Redesign idea.** Treat "ask" as a **conversation about a given tour**. Arriving with `ask=1` opens the chat tab (the
trip tab on a phone stays one tap away). The tour is shown as a context chip ("About: Ho Chi Minh Trail Cycling, 14
days"), three tour-specific suggestions follow ("Make it 7 days", "Easier pace", "Add a cooking class"), and the input
has its AI line. Applying a suggestion shows a diff of the trip ("+2 days, −1 stop") before it is applied. On agency
tenants, "Talk to an advisor" sits under the chat as the human route.

## B5. Shared trip `/plan/shared#v=1&s=…`

Shots: `../shots/tripplanner/b5-shared-1440-light.webp`, `b5-shared-390-light.webp`, `b5-shared-1440-dark.webp`,
`b5-shared-empty-1440-light.webp` (no fragment), `b5-shared-print-1440.webp` (print media). Code:
`components/SharedTripView.tsx`, `app/plan/shared/page.tsx`.

What works: privacy by design (ids in the fragment, nothing stored), 0 axe violations in all three captures, the kit
`LoadingState` / `EmptyState` / `ErrorState` with retry (`SharedTripView.tsx:95-112`), a clear message for gone places
("These places are not offered any more", tested with a dead id), a real `h1`, light print theme, `.ics` export, kit
`Button` / `ButtonLink` and type tokens (`text-caption`, `text-h1`, `text-small`). The dark theme is consistent
(`b5-shared-1440-dark.webp`).

Top issues:

1. **B5-1 CLS 0.201: the page shifts as the trip loads (medium / S) NEW.** The header renders first, then the "7 days" line
   and the "First day" card are inserted **above** the list once the ids resolve (`SharedTripView.tsx:187`, `:201-217`).
   That pushes the loading rows and the actions down. 0.201 is in the "needs improvement" band; the threshold for good
   is 0.1. Recommendation: render the date card (disabled) and a days placeholder during loading, or move the calendar
   card below the list, where it belongs in the reading order anyway.
   https://web.dev/articles/cls
2. **B5-2 A generic "Trip plan" with no map and no next step for the recipient [T7].** Unchanged from the journey: title,
   map, photos, "Open in the planner". Not argued again.
3. **B5-3 Native date input, and a disabled "Add to calendar" that does not say why (low / S) NEW.** `SharedTripView.tsx:205-216`:
   `type="date"` shows `mm/dd/yyyy` at 1440 (browser locale, US order for an Asia audience), and the `.ics` button is
   disabled until a date is set, with no hint. README Q12 moves CIS and Booking date inputs to the kit `DateField`.
   TripPlanner was not in that list, so add it. Put "Pick the first day to add the trip to your calendar" as helper text.
4. **B5-4 Strings outside the message tables (low / S) NEW detail on [T-journey §4].** Besides "Shared trip", every
   label here is hard-coded English ("Print or save as PDF", "Plan your own trip", "First day", "Add to calendar (.ics)",
   "Loading the trip", the empty, error and "One place … not offered any more" sentences, `SharedTripView.tsx:95-227`).
   A Vietnamese agency tenant's shared view would mix languages. Move them into `lib/planner.messages.ts` with the rest
   of the planner.

**Redesign idea.** Make the shared view a **one-page itinerary a traveller is proud to forward**. The h1 is the trip's
name ("7 days on the Ho Chi Minh Trail, Vietnam and Laos", from the source tour id). Below it come a static route map
(light/dark, the tour page's image), a summary line (days, countries from places, km), and the day cards with a photo
where the catalogue has one. The actions are "Open in the planner" (primary: loads these stops as a new guest trip),
"Print / PDF", and "Add to calendar" with a kit `DateField`. On agency tenants an agency contact block closes the page.
Layout is reserved from the first paint (no shift), and a static `og:image` gives link previews [F14, T7].

## B6. Privacy notice `/privacy` (draft, noindex)

Shots: `../shots/tripplanner/b6-privacy-1440-light.webp`, `b6-privacy-390-light.webp`. Code: `app/privacy/page.tsx`,
`components/site/LegalPage.tsx`, `components/site/LegalSection.tsx`.

What works: the shared `LegalPage` / `LegalSection` shell (agency legal pages reuse it, AA-1115), a clear "Draft — pending
legal review" callout that explains `[to be confirmed]`, a version and date line, numbered sections with anchors, 16 px
body, 0 axe violations, `noindex`, skip link, breadcrumbs, 975 words in 12 sections.

Top issues:

1. **B6-1 The notice no longer describes the product (high for a legal page / S) NEW.** "Draft v0.2 · last updated 3
   November 2026" predates the **planning chat** (shipped 11/11, TripPlanner #252/#253). §5 "AI features"
   (`app/privacy/page.tsx:99-106`) lists only the day-by-day description and search matching, and says "We send them
   the contents of your trip … and your search text". It does not mention the free text a traveller types into the
   chat. It also states "These models run on Amazon Bedrock". The ecosystem's LLM route order since S278 is Claude =
   Anthropic API → acc1 Bedrock → acc3 (root CLAUDE.md "route-control v10/v11"), and the narration uses the gateway
   stage `tp_compose` (`backend/assembly/plan_chat.py:53`, `backend/config.py:121`). So the Anthropic API may be the
   processor for some calls, and §6 "Who receives your data" lists only AWS and Mapbox. I did not read the live
   `shared.llm_role_config` (no DB access in this lane): the drift needs confirming against it. §5 also promises "Every
   itinerary is reviewed by an Adventure Asia advisor before you book", which the AA demo does not do (T1/T2).
   Recommendation: (a) now, add the chat to §5 and the processor list to §6 as they are today. (b) System: generate the
   "AI features" and "Who receives your data" paragraphs from one source, the AI Use Register / gateway route config,
   so a route change updates the legal text in the same PR (docs-as-code rule). Add a CI check that fails when a new
   gateway stage used by TripPlanner has no entry in the register the legal pages read.
2. **B6-2 `[to be confirmed]` appears 10 times as plain text (low / S) NEW.** The callout explains the marker, but the
   markers are unstyled (`tbcStyled 0`), so a reader cannot scan for the open parts. Recommendation: render them through
   one `Tbc` component (a muted highlighted chip), and show the count in the draft callout ("10 points are still open").
3. **B6-3 Long measure (low / S) NEW.** ~86-88 characters per line at 1440 (`legal:privacy`). Long legal text reads better
   at 60-75 characters per line. Cap the legal column at ~68ch (a kit `--aa-measure` token would also serve the 9
   `max-w-[72ch]` values the first pass counted).
   https://www.w3.org/WAI/WCAG22/Understanding/visual-presentation.html

**Redesign idea.** A **legal page in the shape of a docs page**. At ≥ lg it has a sticky left table of contents (the 12
sections) and a 68ch reading column. The top holds a summary box, "In short: what we collect, why, who receives it, your
rights", with one line each and links to the sections. A "What changed in this version" box sits under the draft
callout. The AI and processor sections are generated from the AI Use Register. Open points show as chips with a count.

## B7. Terms of use `/terms` (draft, noindex), including "Use of AI"

Shots: `../shots/tripplanner/b7-terms-ai-1440-light.webp` (`/terms#ai`), `b7-terms-390-light.webp`, `b7-terms-1440-dark.webp`.
Code: `app/terms/page.tsx`.

What works: same shell and states as B6, `#ai` lands below the sticky header (heading at y 112, header ends at y 64), a
plain-language "A trip plan is not a booking" section, an honest "AI can make mistakes … do not rely on it for travel,
visa, health or safety decisions", the Anthropic Usage Policy link, 0 axe violations in light, phone and dark.

Top issues:

1. **B7-1 "Use of AI" names one provider path and omits the chat (high for a legal page / S) NEW, same root as B6-1.** §3
   (`app/terms/page.tsx:54-80`) says "The trip narration is written by Anthropic's Claude, through Amazon Bedrock (Amazon
   Web Services), on Adventure Asia's own account". The comment at `:5` ties this to the AI Use Register row
   `tp_compose` as of S266. The S278 route order puts the Anthropic API first for Claude. The planning chat (which uses
   the same `tp_compose` stage, `plan_chat.py:53`) is not listed among the AI features in the first bullet.
   Recommendation: as B6-1. One generated block shared by `/privacy` §5 and `/terms` §3, so the two pages cannot
   disagree.
2. **B7-2 Five `[to be confirmed]`, including liability and governing law (product decision, not UI).** The draft
   callout covers it. Business and legal choices belong to the business owner and counsel; listed here only so the UI
   work (B6-2 chips) covers this page too.
3. **B7-3 Long measure (low / S)** as B6-3 (~86 characters per line).

**Redesign idea.** The same docs layout as B6. The top gets a three-line "The essentials" box: a plan is not a booking;
AI drafts some text and can be wrong; the confirmed quote is what binds. "Use of AI" becomes its own short card that is
linked from every AI notice in the product (it already is the target of `termsHref`). It names the models and the
processors from the register and states plainly what a traveller's text is used for.

---

## Cross-page notes for this batch

- **Kit-first (ADR 0016).** Three components here are one-offs that the kit should own, so agency tenants and the CRM
  proposal view inherit them: the country **combobox** (B1-2), the **non-modal confirm prompt** (B4-2), and the **number
  stepper** (B2-1). The shared view shows that kit states (`LoadingState`, `EmptyState`, `ErrorState`) are already
  available. The planner itself does not use them for the route list (B2-3).
- **Editable in admin.** Constants found on this batch's pages: the 2-30 day range (`RoutePlanner.tsx:59,140-143`, and
  F9's home search), the gateway airport table (`lib/types.ts:223-263`), and the transfer km bands (`TripPanel.tsx:49-54`).
  All three should be settings or catalog data.
- **No internal IDs in UI.** "SYNTHETIC S289" add-ons (B3-1) are the live breach on this batch. The Q2 guard should
  match `S\d{3}` and `SYNTHETIC` as well as `AA-\d+`.
- **English UI.** Every planner state opens in English. The shared view's hard-coded strings (B5-4) are the gap for
  non-English agency tenants.
- **USD only / tenants see content only.** No price is shown anywhere on the AA demo planner ("your advisor confirms it
  and its price in your quote"). No score or internal quality signal appears on any page of this batch.
- **Legal text drift** (B6-1, B7-1) is a docs-as-code gap rather than a UI one. Product features shipped after 3
  November did not update the legal pages in the same PR.

## Not done in this batch

- No chat message was sent and "Compose" was not pressed (paid model calls). The AI reply, its notice and the "apply
  suggestion" flow were read in code only (`PlanChat.tsx:190-210`).
- "Send to an advisor" was not pressed (journey T1 covers the demo notice). An agency tenant's lead form is batch C.
- The live LLM route for `tp_compose` (`shared.llm_role_config`) was not read; B6-1 and B7-1 state the drift against the
  documented route order and ask for a check.
- Real phone browsers (iOS share sheet, colour-emoji rendering) were not tested. Headless Chromium only.
