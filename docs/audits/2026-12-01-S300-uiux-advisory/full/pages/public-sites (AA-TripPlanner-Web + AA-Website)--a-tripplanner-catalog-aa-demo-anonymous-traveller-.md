---
id: OPS-08-s300-uiux-full-public-sites-a-tripplanner-catalog
title: "S300 full UI/UX audit: public sites, batch A (TripPlanner catalog, anonymous traveller)"
description: "Page-by-page audit of the TripPlanner catalog pages on the AA demo (home, destinations, a sparse and a full country page, a short and a long tour page, the retired 410 and moved 308 tour states, the 404): live captures at 1440 and 390, two dark pages, axe-core 4.13 with WCAG 2.2 AA on each, code read at the live build, scores on ten heuristics, top issues and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-tripplanner-web]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# Public sites, batch A: TripPlanner catalog (AA demo, anonymous traveller)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev. No sign-in was
needed: every page in this batch is public.

## How the evidence was taken

- **Live** on <https://tripplanner.lumiguides.it.com>, 01/12/2026, build **0.19.0 / `a948176`** (`GET /api/health`).
  The local TripPlanner checkout is at `4167bcf` (two releases behind); code below is read at **`origin/main` =
  `a948176`** (what is live). Since the first pass, the tour page body moved from `app/tours/[slug]/page.tsx` into
  `components/site/TourDetailView.tsx` (AA-1181 b, shared with the new hand-made tour preview), so first-pass line
  numbers for the tour page no longer match. Paths below are relative to `apps/AA-TripPlanner-Web/frontend/` unless
  they start with `backend/`.
- **Browser:** headless Chromium (Playwright from `tools/uat`), one browser at a time, closed after each run, fresh
  context per capture. 1440x900 light for every unit, 390x844 touch light (DPR 2) for the main ones, 1440 dark
  (`prefers-color-scheme: dark`) for the long tour page, the 410 page and the 404. A full-page capture was taken after a
  real scroll to the bottom (the catalog pages use `content-visibility: auto`; even so, the CTA band and photo ribbon
  still render blank in full-page shots, see first pass F7. They were checked in viewport shots and in the HTML).
- **Client-only interactions:** typing into the home "other length" field and blurring (no submit), carousel arrows,
  "Expand all / Collapse all", scrolling. No form was submitted, no planner page was opened (that is batch B), so no
  guest trip was created.
- **axe-core 4.13.0** (`frontend/node_modules/axe-core`), tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, **`wcag22aa`**,
  `best-practice`, run once on load and once after the full scroll. Compact results per capture:
  [public-sites (AA-TripPlanner-Web + AA-Website)--a-tripplanner-catalog-aa-demo-anonymous-traveller-.axe.json](<public-sites (AA-TripPlanner-Web + AA-Website)--a-tripplanner-catalog-aa-demo-anonymous-traveller-.axe.json>).
- **Screenshots** (WebP, compressed): `../shots/tripplanner/a1-*.webp` … `a8-*.webp` (paths below are relative to
  `full/`). Raw captures and the scripts stayed in the session scratchpad.
- **Builds on** the first pass ([../../audit/tripplanner-and-site.md](../../audit/tripplanner-and-site.md), F1-F15), the
  README plan ([../../README.md](../../README.md) §5) and the traveller journey
  ([../journeys/traveller.md](../journeys/traveller.md), T1-T9). Already-filed items are tagged and not argued again:
  **[AA-1199]** kit a11y quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** planner search, issue IDs in Jobs, copy (Q9,
  Q10), **[AA-1201]** type/spacing tokens, lint, axe and Web Vitals in CI. Reported but not filed: **[Fn]** first pass,
  **[Tn]** traveller journey, **[Qn/Mn]** README rows. **NEW** = not reported before.

## Two corrections to the batch definition (live data, 01/12)

1. **The branches are the other way round.** `/destinations/vietnam` has **1 tour** (grid branch, the sparse page) and
   `/destinations/bhutan` has **32 tours** ("Showing 12 of 32", carousel branch). The carousel starts at 4 tours
   (`CAROUSEL_FROM = 4`, `app/destinations/[country]/page.tsx:65`). Both branches are covered, with the labels swapped.
2. **The synthetic test tour from first-pass F1 / README Q2 is now retired.** Its page answers **410**, and the home
   "Trips to start from" row no longer shows it (9 real tours, below). The quick fix in Q2 is done on Dev. The systemic
   part of Q2 is still open: a synthetic flag excluded by the `catalog.*` views, plus a guard on public titles. This
   batch used that tour's URL (suffix `07d2d49d`) as the live 410 sample. The old slug sample
   `/tours/agra-by-car-from-delhi-same-day-india-ea434fb6` answers **308** to
   `/tours/same-day-agra-tour-by-car-from-delhi-india-ea434fb6` (one hop, then 200).

Long-tour pick: `/tours/china-adventure-beijing-to-hong-kong-20-days-china-35784e28` (20 days, the same tour the
agency batch C5 uses, so the two can be compared). None of the first 12 China cards is ≥ 10 days. That tour came from
the sitemap's China list. None of the four ≥ 14-day China tours sampled renders a photo ribbon or a from-price.

## axe summary (by rule and impact)

| Capture | Violations (rule, impact, nodes) |
|---|---|
| Home 1440 / 390; `/destinations` 1440 / 390; Vietnam 1440 / 390; both tours 1440 light and dark; 404 (three variants) 1440 / 390 / dark; 410 1440 / 390 / dark; 308 target | **0** |
| Bhutan 1440 / 390 | `landmark-unique` moderate 1: the photo ribbon section repeats a landmark name (`#around`, `app/destinations/[country]/page.tsx:317-328`, the ribbon renders a `<section>` labelled by `around-title` twice). Same rule the traveller journey found on Nepal **[T-journey §1.3]**. Not new. |
| Short tour 390, long tour 390 | `region` moderate 1: the sticky "Customise this trip / Ask an advisor" bar is a `div.fixed` outside every landmark (`components/site/TourDetailView.tsx:277-298`). Already in the traveller journey §1.3. Not new. |

**Serious or critical: 0 on every page of this batch.** Things axe does not flag, measured on the pages:

- On every page, the header AI badge renders at **10 px** ("Adventure Asia AI" / "AA AI") and its "i" glyph at **8 px**
  (`components/AiLabel.tsx:123,135`). The country badge on tour pages is 11 px. **[F3, AA-1201]**
- Header nav links and breadcrumbs are 19-22 px tall. axe `target-size` passes on spacing, so this stays a nit.
- The 410 page's two links are 19 px tall text links (`lib/goneTours.ts:156`).
- No horizontal page scroll at 390 on any capture. The home "How long" pill row scrolls sideways inside the card,
  though (H-2).
- Vitals (WSL, no throttling, read as relative): LCP 0.24-1.27 s, CLS 0 on every capture, transfer 255-660 KB. The 410
  page is 1 KB.
- Keyboard: the first 12-16 Tab stops on every SiteHeader page show a ring. On the 410 page Tab cycles between its two
  links and the browser chrome (no skip link or landmarks besides `main`). The Bhutan carousel puts **12 card links**
  in the Tab order before the next section. "Next tours" by keyboard (Enter) scrolls 1121 px and snaps to the start of
  a card; "Previous" is `aria-disabled="true"` at the start (good, `components/site/TourCarousel.tsx:29-35`).
- `prefers-reduced-motion: reduce` sets `data-motion="reduce"`, leaves 0 of 6 reveal blocks hidden and runs no
  animation. With motion allowed, only the hero image animates (good, first pass "careful reveal motion").

## Batch scores (1-5)

| Page | Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit | **Avg** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 `/` | 4 | 4 | 4 | 3 | n/a | 4 | 4 | 3 | 3 | 3 | **3.6** |
| A2 `/destinations` | 4 | 3 | 3 | n/a | n/a | 4 | 5 | 4 | 4 | 4 | **3.9** |
| A3 `/destinations/vietnam` (1 tour, grid) | 3 | 2 | 3 | n/a | n/a | 3 | 5 | 4 | 2 | 4 | **3.3** |
| A4 `/destinations/bhutan` (32 tours, carousel) | 4 | 3 | 3 | n/a | n/a | 4 | 4 | 4 | 3 | 4 | **3.6** |
| A5 short tour (2 days, no photo) | 2 | 3 | 4 | n/a | n/a | 3 | 4 | 4 | 3 | 4 | **3.4** |
| A6 long tour (20 days) | 4 | 2 | 4 | n/a | n/a | 3 | 4 | 4 | 2 | 4 | **3.4** |
| A7 retired (410) / moved (308) | 3 | 3 | 2 | n/a | n/a | 3 | 4 | 4 | 3 | 1 | **2.9** |
| A8 404 | 4 | 4 | 4 | n/a | n/a | 4 | 5 | 4 | 3 | 3 | **3.9** |

The batch averages **3.5**. Accessibility and performance are the strongest areas. The weak spots are content-driven:
missing photos, raw place lists, parse leftovers. Two state pages also sit outside the brand system: the 410 page, and
the 404's own "ways in" variant.

---

## A1. Home `/`

Shots: `../shots/tripplanner/a1-home-1440-light-top.webp`, `a1-home-1440-light-full.webp`, `a1-home-390-light-top.webp`.
Code: `app/page.tsx`, `components/site/HomeSearch.tsx`.

What works: one hero, one search card, a clear primary button, three ways in, 0 axe violations, LCP 1.1 s (0.5 s on a
phone), the footer "Preview site: a test version of this trip planner. Trips and requests sent here are not handled as
real enquiries." line present (`data-testid="preview-site-note"`), and reduced motion respected.

Top issues:

1. **H-1 The featured row is 7 of 9 Bhutan (medium / S, content + small code) NEW.** Live order: 2 Sri Lanka, then 7
   Bhutan (Bumdra Trek, Buddhist Retreat, Western Bhutan ×3, Walking Pilgrimage, Time Travel). The row is
   `getTours({ sort: "featured", limit: 9 })` (`app/page.tsx:91`), so "featured" is whatever the sort ranks first. Two of
   the three cards in the first screen are no-photo tiles (`a1-home-1440-light-full.webp`). The first pass F1 asked for a
   curated featured list editable in the CIS admin. The new evidence is the lack of variety, not a test tour.
   Recommendation: a per-country cap (an admin setting, e.g. at most 2 per country), cards with a photo first, and the
   curated list from F1.
2. **H-2 On a phone the custom "days" field is hidden off-screen in a scroll row with no cue (medium / S) NEW.** At 390
   the "How long" row shows 5 / 7 / 10 days, cuts "14 days" at the edge, and hides the free-number field
   (`a1-home-390-light-top.webp`). The row is `tp-noscrollbar … overflow-x-auto` (`components/site/HomeSearch.tsx:99`). It
   has the same pattern as the site nav, F11. Recommendation: wrap the pills onto two rows below md (4 presets + "Other"
   that reveals the field), or a fade edge plus a visible "Other…" chip first.
3. **H-3 Days clamp silently (low / S) [F9, Q16].** Re-measured: typing 0 → 2, 99 → 30, 1 → 2 on blur. No live region
   and no `aria-describedby` on the input (`min=2 max=30`). Nothing new beyond F9.
4. **H-4 Two copies of "ways in" that disagree (low / S, kit) NEW.** The home has its own inline list (`app/page.tsx:40-44`:
   "Find by destination" → `#destinations`, "Explore on the map", colour brand icons). The 404 uses
   `components/site/WaysIn.tsx:9-11` ("Browse destinations" → `/destinations`, "Plan on the map", kit line icons in
   circles). Compare `a1-home-1440-light-top.webp` with `a8-404-1440-light-top.webp`. Recommendation: one `WaysIn` with a
   `variant` prop, used by both. This follows the "built once, no per-page variants" rule.
5. **H-5 The hero and step 3 promise an advisor the demo cannot deliver [T2].** The h1 is "…tailor-made with an
   advisor" (`app/page.tsx:129`). The proof line is "every trip checked by an advisor before you book"
   (`app/page.tsx:222`), and step 3 reads "An advisor tailors it". No new evidence. T1/T2 own the fix.

**Redesign idea.** Keep the search-first structure, but make the first screen answer "what can I do here?" with real
trips. The hero shows a shorter h1 ("Plan an Asia trip from a real route"), with the search card as the only control. A
curated "Start from one of these" row follows: one card per country, photos only, ordered by an admin-curated list with
a per-country cap. "Where to go" comes next, ordered by tour count. "How it works" uses demo-tenant copy (T2). On a
phone, the search card is a 3-step stack (Where, How long as two rows of chips, Travellers) with the button pinned at
its bottom.

## A2. Destinations `/destinations`

Shots: `../shots/tripplanner/a2-destinations-1440-light-full.webp`, `a2-destinations-390-light-top.webp`. Code:
`app/destinations/page.tsx`, `components/site/DestinationTile.tsx`.

What works: fast (LCP 0.3 s), 0 axe, a clear lead ("844 tours in 14 countries. Pick one to see its tours and the
places they visit."), big tappable tiles, tours and day range on each tile, a CTA band.

Top issues:

1. **D-1 The order hides the biggest destination (medium / S) NEW.** Tiles are photo-first (`gridWithPhotos`,
   `app/destinations/page.tsx:39`), so **India (181 tours, the largest)** comes 8th, after Mongolia (17). Japan (79) is
   9th, and all seven no-photo tiles are grouped at the end (`a2-destinations-1440-light-full.webp`). Photo-first was
   meant to make the grid look good. With 50 % photo coverage it ranks countries by asset coverage instead of by what
   travellers can do. Recommendation: order by tour count (or an admin-curated order), and keep the no-photo tile design
   **[F6]** for the gaps.
2. **D-2 The page repeats the home section and adds nothing (low-medium / M) NEW.** Same tile component, same data,
   no filter, no map, no "best months", no region grouping (South Asia / Himalaya / East Asia / Southeast Asia). The
   page is the "Destinations" target of the header nav and of every breadcrumb, so it is a hub page with hub-page
   traffic.
3. **D-3 No-photo tiles [F6].** 7 of 14 tiles, unchanged since the first pass.

**Redesign idea.** A hub, not a second copy of the home. Show a static map of Asia with the 14 countries shaded by tour
count. Next to it, a list grouped by region, each row with photo, tours, day range, best months and 2-3 signature places
(already in the country data). Add two filter chips (trip length band, activity) that narrow the list and the map
together. Primary action per row: "See {n} tours".

## A3. Country, sparse data `/destinations/vietnam` (1 tour, grid branch)

Shots: `../shots/tripplanner/a3-vietnam-1440-light-full.webp`, `a3-vietnam-390-light-top.webp`. Code:
`app/destinations/[country]/page.tsx`, `backend/browse/catalog.py:781-799`.

Top issues:

1. **V-1 The intro and the place list are in alphabetical order (medium / S) NEW.** The hero reads "They take in places
   such as A Luoi, A Shau Valley, Attapeu to South Vietnam, Buon Ma Thuot." The list runs 1. A Luoi, 2. A Shau
   Valley, 3. Attapeu to South Vietnam … 7. Cu Chi Tunnels (`a3-vietnam-1440-light-full.webp`). The cause: places are
   ranked by tour count and then by name (`out.sort(key=lambda d: (-d["tour_count"], d["name"] or ""))`,
   `backend/browse/catalog.py:798`), and the intro takes the first four (`app/destinations/[country]/page.tsx:50`). With
   one tour every count is 1, so the order is A-Z. Bhutan, with real counts, reads well (31, 24, 23 tours…). Two smaller
   problems: "Attapeu to South Vietnam" is a road segment name, and the first two "Vietnam" places are on the Lao border
   leg. Recommendation: break ties by itinerary order (first day, then position) and skip `precision = line` places in
   the intro.
2. **V-2 One tour card sits alone in a three-column grid, and both visuals are no-photo tiles (medium / S) NEW.** The
   grid is `md:grid-cols-2 lg:grid-cols-3` (`app/destinations/[country]/page.tsx:252`), so one card leaves two thirds of
   the band blank. The hero is the navy no-photo hero, the card is the "Vietnam" no-photo tile, and every place
   thumbnail in the list is the motif. The page has no photo at all.
3. **V-3 "1 tour" for Vietnam [F8, T-journey].** The only tour is "Ho Chi Minh Trail Cycling — Vietnam and Laos". The
   Laos-to-Vietnam tours count under Laos ("tour country as is"). The "Also passes through Vietnam: N tours" section
   recommended in F8 matters most on exactly this kind of page.
4. **V-4 Intro activities "bike, transit, culture" and a "Transit" chip [T4].** Same as Nepal in the journey.

**Redesign idea.** A sparse-country layout when a country has ≤ 3 tours. The tour or tours become wide horizontal cards
(photo or map left, title, length, the tour's own summary, "Explore trip"), placed beside the static map, which then
shows that tour's route in itinerary order. Below, an "Also passes through Vietnam" row of cross-border tours. The
generated intro is replaced by the first sentence of the tour summary. The ranked place list is hidden when every
count is 1, since it only repeats the map.

## A4. Country, full data `/destinations/bhutan` (32 tours, carousel branch)

Shots: `../shots/tripplanner/a4-bhutan-1440-light-full.webp`, `a4-bhutan-1440-light-carousel2.webp`,
`a4-bhutan-1440-light-places.webp`, `a4-bhutan-390-light-top.webp`.

What works: a photo hero with a clear primary "Plan a trip to Bhutan" (LCP 0.33 s); places ranked by real counts with
thumbnails; a sticky map next to a scrollable, focusable list (`tabIndex=0`, `role=region`,
`app/destinations/[country]/page.tsx:280-283`); keyboard carousel controls.

Top issues:

1. **B-1 Three of the four cards in view are no-photo tiles (medium / M, content + rule) NEW.** After "Next", the view
   shows "Western Bhutan with Phobjikha Extension", "Western Bhutan Highlights" and "Bhutan Walking Pilgrimage" as
   navy/cream "Bhutan" tiles (`a4-bhutan-1440-light-carousel2.webp`). The tours do have a cover, but the
   duplicate-cover rule (`firstUseOfCover`, `app/destinations/[country]/page.tsx:143`) turns any cover already used on
   the page into a no-photo tile. On a 32-tour country with few distinct covers, most cards look the same and differ
   only by title. Recommendation: prefer each tour's own first gallery photo over the shared cover before falling back
   (CIS photo picking), and track "tours with a unique cover" per country as part of the photo KPI in **[F6]**.
2. **B-2 12 of 32, no list, no filter [T4].** "Showing 12 of 32 … See them all in the planner →". T4 already covers this.
3. **B-3 Hero copy runs under the transparent header while scrolling (low / S) NEW.** At the scroll position of
   `a4-bhutan-1440-light-carousel2.webp`, the hero paragraph overlaps the logo and the AI badge. The header turns solid
   only once the hero's bottom edge passes under it (`components/site/HeaderScrollState.tsx`). Recommendation: switch
   to solid when the hero text block (not the hero end) reaches the header, or add a stronger top scrim.
4. **B-4 Ribbon landmark name duplicated** (`landmark-unique`, see axe summary). Nothing more to add.

**Redesign idea.** The country page as a shop window with a working shelf. After the hero, a compact "Plan a trip to
Bhutan" bar (length chips + button) opens the planner pre-filled. Below it, "All 32 tours" as a server-rendered list:
filter chips for length band, activity and month, a sort, 12 per page with real photos. Each card carries "best months"
and the 2 signature places. The places map moves to a "Where tours go" tab next to the list, so map and list share one
filter (Baymard split view, as in T4).

## A5. Short tour `/tours/agra-and-jaipur-tour-from-delhi-2-days-india-a4966d23`

Shots: `../shots/tripplanner/a5-short-tour-1440-light-full.webp`, `a5-short-tour-390-light-top.webp`,
`a5-short-tour-1440-light-where.webp`. Code: `components/site/TourDetailView.tsx`, `lib/tourMap.ts`.

What works: clean breadcrumb, an h1 that matches the tab title, a sticky "Make it yours" card at 1440 with two clear
actions, both days readable at once (day 1 open, "Expand all" for more), the AI notice under the text, and the phone
sticky bar. The page correctly shows no CTA band for a 2-day tour (`CTA_BAND_MIN_DAYS = 5`, `TourDetailView.tsx:92`).

Top issues:

1. **S-1 With no photo, the first screen is a 440 px empty navy block (high / S) NEW.** The tour has no photo and no
   destination fallback, so the gallery renders `NoPhotoTile` at `h-[260px] md:h-[440px]`
   (`TourDetailView.tsx:128-149`, height at `:135`). At 1440 the title starts below the first screen's midpoint. At 390
   the first screen is the breadcrumb plus a navy box, with the title under it and the sticky bar over the body
   (`a5-short-tour-390-light-top.webp`). The tile repeats the title in small text inside the box. Recommendation: when
   there is no photo, drop the gallery and lead with the title block. Use the route static map (the page already has
   it) as the visual in the gallery slot, or a short 160 px band.
2. **S-2 "Numbers follow the itinerary order", but they do not (medium / S) NEW.** The list reads 1 Agra, 2 Jaipur,
   3 Taj Mahal, 4 Fatehpur Sikri, 5 Red Fort, 6 Delhi …, and the drawn route zig-zags Agra → Jaipur → Agra
   (`a5-short-tour-1440-light-where.webp`). The tour starts in Delhi and visits Agra before Fatehpur Sikri and Jaipur.
   `routePoints` sorts by day and then by **position**, which is the order a place is mentioned in the day text, and
   drops only consecutive repeats (`lib/tourMap.ts:22-33`). The caption makes a promise the data cannot keep.
   Recommendation: either change the caption to "Places on each day" and number per day (1a, 1b…), or order within a
   day by a travel order from CIS (segment from/to already exist on `v_tour_place`, `backend/browse/catalog.py:115-123`).
3. **S-3 Raw phrases as place names (low-medium, content) [T3c].** Day 1 places line: "Delhi to Agra · Jaipur · Taj
   Mahal · Fatehpur Sikri · their residence or hotel in Delhi · Agra Fort". Day 2 ends "Delhi airport or a ho…". Same
   cause as T3 (c). New sample only.
4. **S-4 Thin facts, and silence where a traveller looks for price and inclusions [T5].** Only "Duration 2 days" and
   "Places 11 places". The tour has no Included / Not included section at all, and the page says nothing about it
   (no empty state). Recommendation: when inclusions are missing, show "Inclusions are confirmed in your quote" in that
   slot, so the absence reads as deliberate.

**Redesign idea.** A title-first PDP for short or photo-less tours. The top row holds the title, a one-line summary and
the facts row (duration, start/end city, pickup). The right column holds the "Make it yours" card. The full-width visual
under that row is the route map with day colours, instead of a gallery of nothing. The two days follow as open cards
(no accordion for ≤ 3 days), and "What's included" ends the page with an explicit empty message.

## A6. Long tour `/tours/china-adventure-beijing-to-hong-kong-20-days-china-35784e28`

Shots: `../shots/tripplanner/a6-long-tour-1440-light-top.webp`, `a6-long-tour-1440-light-scrolled.webp`,
`a6-long-tour-1440-light-where.webp`, `a6-long-tour-1440-light-included.webp`, `a6-long-tour-1440-dark-top.webp`,
`a6-long-tour-390-light-bottom.webp`.

What works: the destination-photo hero is honestly captioned ("Destination photo · Yonghe Temple",
`TourDetailView.tsx:142-146`). The "Make it yours" card stays in view while scrolling (at scroll 2600 its top is at
88 px, `a6-long-tour-1440-light-scrolled.webp`). The 20-day timeline opens one day and "Expand all" opens all 20 (page
grows from 5,819 to 11,204 px). Dark mode is coherent: dark surfaces, gold accents, readable body text, 0 axe
violations (`a6-long-tour-1440-dark-top.webp`). The phone sticky bar never covers the footer: at the bottom the last
footer line ends at 716 px and the bar starts at 771 px (`a6-long-tour-390-light-bottom.webp`). The CTA band
"Talk it through with an advisor" is present in the HTML (`id="plan-this-trip-title"`).

Top issues:

1. **L-1 "Where you go": 45 numbered stops with repeats, and a 1,180 px empty card (medium / S) [F7] + NEW.** The list
   has 45 rows: Yonghe Temple appears as 2 and 14, Mutianyu Great Wall as 15 and 17, Chengdu as 19, 21 and 23, Xizhou as
   34 and 36, Erhai Lake as 35 and 37, Yangshuo as 43 and 45. The map image is 292 px tall in a white figure stretched to
   1,471 px (`a6-long-tour-1440-light-where.webp`; grid `md:grid-cols-[1fr_220px]`, `TourDetailView.tsx:458`). F7
   reported the stretch on a short tour. On a 20-day tour it is ~1,180 px of blank card, and the repeats are new:
   `routePoints` removes only consecutive duplicates (`lib/tourMap.ts:29`). The key facts say **"37 places"** while the
   list numbers 45 (`placeCount` is a Set, `TourDetailView.tsx:315`): two counts for one thing on one page.
   Recommendation: dedupe the list (a place listed once, with "days 2, 4"), group it by day ranges or legs, and make the
   map `self-start sticky` (F7).
2. **L-2 "Included" starts with "Included:", and every row carries a second bullet "·" (medium / S) [T3a] + NEW.**
   Rows read "Included:", "· 7 nights' hotel & 10 nights' guesthouse…", "· 3 breakfasts…". "Not included" starts with
   "Excluded:" (`a6-long-tour-1440-light-included.webp`). T3 (a) found the heading rows on Nepal. New here: `splitLines`
   strips leading `- * – —` but not the middle dot `·` that this source uses (`lib/text.ts:8`), so each row shows a
   check icon plus a dot. Recommendation: add `·` (and `•`, `▪`) to the strip set together with the T3 (a) heading
   filter, with one unit test covering both.
3. **L-3 No own photos on a 20-day flagship (medium, content) [F6].** 0 tour photos, 1 destination photo, no "More from
   this trip" ribbon (the ribbon needs ≥ 8 photos, `TourDetailView.tsx:333`). The same holds on the 3 other ≥ 14-day
   China tours sampled.
4. **L-4 Day sub-lines are raw segments [T3c].** For example "Dali to Kunming · Kunming · The Loft · Yuantong Temple ·
   Kunming to Guilin · the station to Gre…" and "Guilin train station to Hong Kong"
   (`a6-long-tour-1440-light-scrolled.webp`). New sample only.

**Redesign idea.** Turn a long itinerary into legs. Under the title block, a horizontal "route strip" shows the legs
(Beijing 1-4 · Xi'an 5-6 · Chengdu 7-9 · Yunnan 10-15 · Guangxi 16-19 · Hong Kong 20) with travel mode icons (train,
flight). The day-by-day list is grouped by leg, each leg collapsible, with the leg's static map at the top of the group,
so no separate 45-row "Where you go" list is needed. The sticky "Make it yours" card stays on the right. On phones the
route strip becomes a horizontal chip row that jumps to the leg, and the sticky bar stays.

## A7. Retired tour (410) and moved tour (308)

Shots: `../shots/tripplanner/a7-gone-1440-light-top.webp`, `a7-gone-390-light-top.webp`, `a7-gone-1440-dark-top.webp`.
Code: `proxy.ts:122-137`, `lib/goneTours.ts:134-161`.

What works: the status codes are right. A retired tour answers 410 with `noindex` and `max-age=60`. An old slug answers
a single 308 to the current slug, then 200. The 410 page follows the system dark theme and has a clear h1, "This tour is
no longer offered", plus two ways on.

Top issues:

1. **G-1 The 410 page is off-brand and off-kit (medium / S) NEW.** It is a hand-written HTML string with its own
   palette (`--bg:#fbfaf7`, `--accent:#8a5a00` and dark equivalents, `lib/goneTours.ts:143-144`), the system font, no
   AA header, logo, footer, skip link or "Preview site" line (`a7-gone-1440-light-top.webp`: a white page with one
   heading and two underlined links). Every other state page uses the kit (PageIntro, Button). The traveller arrives
   from an old link, often a shared one, and lands on the least branded page of the site.
2. **G-2 It does not say which tour, and "See all tours" goes to the home (medium / S) NEW.** The page is identical
   for every retired tour. "See all tours" links to `/` (`lib/goneTours.ts:156`), which shows 9 featured tours, not
   "all tours". The proxy only knows the slug suffix (`proxy.ts:123`), but the slug text itself carries the country
   ("…-india-ea434fb6"), so a "See tours in India" link would cost nothing.
3. **G-3 Small, bare links (low / S).** Two 19 px tall text links, no button styling, no focus styling beyond the
   browser default.

**Redesign idea.** A branded "gone" page in the site shell. Same header and footer, a PageIntro "This tour is no longer
offered" with the tour title rebuilt from the slug words ("Agra by car from Delhi, same day"), and a primary "See tours
in India" (country from the slug's last word before the suffix). A secondary "Plan a trip" sits next to it, and three
current tours from the same country follow as cards. Delivery options, to check in code: have the proxy rewrite to an
internal Next route and keep the 410 status on that response. If the proxy cannot carry the status on a rewrite,
generate this HTML at build time from the kit tokens and brand files instead of a hand-coded palette. Either way it
should pass the same tokens test as the rest of the site.

## A8. 404 `/no-such-page` (and the missing tour / destination variants)

Shots: `../shots/tripplanner/a8-404-1440-light-top.webp`, `a8-404-390-light-top.webp`. Code: `app/not-found.tsx`,
`components/site/AaNotFoundPage.tsx:20-33`, `components/site/WaysIn.tsx`.

What works: a branded title band ("Off the trail / We couldn't find that page"), primary "Plan a trip" plus "Home",
three ways in, the full footer with the Preview line, a real 404 status, 0 axe in light, dark and 390. The same page
serves an unknown destination (`/destinations/atlantis`) and an unknown tour slug, all with 404.

Top issues:

1. **N-1 The tab title never says "not found" (low-medium / S) NEW.** `/no-such-page` is titled "Trip planner ·
   Adventure Asia" (the layout default). A missing destination is titled "Destination · Adventure Asia" and a missing
   tour "Tour · Adventure Asia" (`app/destinations/[country]/page.tsx:70`, `app/tours/[slug]/page.tsx:32`, the
   `generateMetadata` fallbacks). Screen reader users hear the title first, and history and bookmarks show it.
   Recommendation: "Page not found · Adventure Asia" in all three fallbacks, the same pattern as README Q6 (titles that
   name the page).
2. **N-2 The ways in differ from the home's (H-4).** Different labels, icons and targets for the same three entries.
3. **N-3 No search or nearest match (low / M).** For a mistyped tour slug the 404 could use the same suffix logic as
   the 308 (`lib/goneTours.ts:29-34` already extracts it). For a destination, a list of the 14 countries as chips would
   fix most typos in one click.

**Redesign idea.** The same band, plus a "Popular destinations" chip row (the 14 countries, ordered by tour count)
and the shared `WaysIn`. For `/tours/*` misses, add a line "Looking for a tour? Browse {country}" when the slug ends with
a country word.

---

## Cross-page notes for this batch

- **Kit consistency.** The catalog pages are clean: 0 hex colours in the page and site component files, and only
  layout-size arbitrary values (`h-[440px]`, `max-w-[72ch]`). The off-kit exceptions are the 410 page (G-1, its own
  palette and font), the two `WaysIn` lists (H-4), the AI badge at 10 / 8 px **[F3, AA-1201]**, and a local
  `SectionHeading` in the tour page (`TourDetailView.tsx:98-108`: script h2, left-aligned, gold rule) beside the shared
  `components/site/SectionTitle.tsx` (centred). The local heading should become an `align="start"` variant of
  `SectionTitle`, not a second component (ADR 0016 "built once"). TripPlanner's `ui/core` is the synced kit copy
  (`ui/core/MANIFEST.json`), so these site components live in TripPlanner, and the rule applies inside the app.
- **Content is the main lever.** Three of the four content findings here (V-1 order, S-2 route order, L-1 repeats)
  come from one place: how `v_tour_place` positions become a sequence. One small backend change would fix all three on
  every tour and country page: an itinerary order per tour plus deduped places with their days. Photo coverage stays the
  biggest visual gap **[F6]**: the long tour, the short tour and Vietnam have no own photo, and Bhutan shows mostly
  no-photo cards (B-1).
- **Standing rules.** English only on every page. No issue IDs in the UI (the synthetic tour is retired, and no
  other title matched `AA-\d+` or `SYNTHETIC` on the pages opened). No internal scores shown to travellers. No price
  anywhere **[T5]**, so USD did not come up. The day-range clamp 2-30 is a constant, not an admin setting **[F9]**,
  and the carousel threshold `CAROUSEL_FROM = 4` and `CTA_BAND_MIN_DAYS = 5` are layout constants (not policy values,
  fine as code).

## Not done in this batch

- `/plan` and the planner states (batch B), agency tenant pages (batch C), commercial site (batch D).
- The live "error" state of a country or tour page (`app/destinations/[country]/error.tsx`, `app/tours/[slug]/error.tsx`)
  cannot be reproduced without breaking the browse Lambda. Not reviewed here.
- The 410 page was taken from one retired tour (the synthetic one). No real retired catalogue tour was found among
  135 old slugs probed from earlier audit files (56 answered 308, 77 answered 404, 2 answered 410, both with the
  synthetic tour's suffix).
