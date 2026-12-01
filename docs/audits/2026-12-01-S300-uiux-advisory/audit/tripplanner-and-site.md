# UI/UX audit: TripPlanner web + commercial site (S300, read-only)

Scope: the public, no-login surfaces. TripPlanner web `https://tripplanner.lumiguides.it.com` (home, `/destinations`,
`/destinations/vietnam`, one tour page, `/plan` with and without a tour, a 404) and the commercial site
`https://partners.lumiguides.it.com` (one page + 404). Checked 2026-12-01 with headless Chromium (Playwright 1.59.1)
at 1440x900 light, 1440x900 dark (`prefers-color-scheme`) and 390x844 mobile (touch), axe-core (WCAG 2 A/AA, 2.1 AA,
best practice) injected per page, Navigation/Paint/LCP/CLS timings from the Performance API. Lighthouse is not
installed, so no Lighthouse score. Timings are from a WSL desktop on a fast line, no throttling: read them as
relative, not as field data. TripPlanner code at `apps/AA-TripPlanner-Web` head `4167bcf`; site code at
`apps/AA-Website`. Nothing was changed on Dev.

Screenshots (compressed WebP): `shots/tripplanner/*.webp`, `shots/site/*.webp` (paths below are relative to this
audit folder). Raw captures stayed in the session scratchpad.

Known before this audit, not repeated: the commercial site's demo button is a `mailto:` until slice 2
(`apps/AA-Website/CONTEXT.md` Slices), `noindex` on both hosts is deliberate (TripPlanner `lib/siteMode.ts`, TL-24;
site CONTEXT "Indexing"), TripPlanner `script-src 'unsafe-inline'` follow-up (AA-1111 note), S298 site screenshots
(`docs/audits/2026-11-29-S298-session/website-v2/`).

## 1. Measured facts

| Page (1440 light) | HTTP | TTFB | FCP | LCP | CLS | Requests | Transfer | JS | axe violations |
|---|---|---|---|---|---|---|---|---|---|
| TP home | 200 | 581 ms | 732 ms | 1204 ms | 0 | 31 | 314 KB | 158 KB | 0 |
| TP /destinations | 200 | 312 | 392 | 392 | 0 | 26 | 660 KB | 155 KB | 0 |
| TP /destinations/vietnam | 200 | 528 | 604 | 604 | 0 | 23 | 260 KB | 162 KB | 0 |
| TP tour page | 200 | 494 | 568 | 568 | 0 | 23 | 268 KB | 161 KB | 0 |
| TP /plan?country=Vietnam | **202 then reload** (WAF challenge) | 239 | 308 | 1008 | **0.077** | 66 | 1178 KB | **576 KB** | 1 (no `h1`) |
| Site home | 200 | 679 (cold) / 29 (warm) | 1384 / 168 | 1384 / 168 | 0.001 | 17 | 169 KB | 14 KB | 1 (contrast, decorative) |

- Planner time to usable content: "Start with this route" list visible **6.6 s** (light) and **9.3 s** (dark run)
  after navigation; the search box after 2.2-3.7 s. The document is first answered `202` + challenge, then reloads
  (by design, `apps/AA-TripPlanner-Web/CONTEXT.md` "ECS hosting"). Mobile `/plan` LCP 2424 ms, 1711 KB transfer.
- SEO basics: every TripPlanner page has a title, description, canonical, `lang="en"`, `og:title`, JSON-LD on home /
  country / tour; **no `og:image` on home, destinations, country** (tour only when `cover_url` exists,
  `app/tours/[slug]/page.tsx:68`). The site has title + description, **no Open Graph / Twitter tags, no canonical**.
- Landmarks: header / nav / main / footer and a working "Skip to content" on every catalog page and on the site.
  `/plan` has no skip link and **no `h1`** (only an `h2` "Your trip", `components/TripPanel.tsx:218`).
- Keyboard: the first six Tab stops on every catalog page and the site show a visible ring (computed outline or
  box-shadow). Map clusters/pins are canvas layers (not focusable); the "List of tours" toggle is the keyboard path.
- Text under 12 px (rendered): TP catalog pages 1-5 elements; **TP `/plan` 27** (route results and their CTA at 11 px,
  see F3); site 101 (mostly 11-11.5 px kickers/labels and decorative SVG map text).
- Small touch targets at 390 (<24 px): TP `/plan` 9 (five "Start with this route", attribution links, search input
  height), site "Contact us" link and the seat-count input.
- No horizontal page scroll at 390 on any page.

## 2. Scores (1-5)

| Heuristic | TripPlanner | Site | Why |
|---|---|---|---|
| Visual hierarchy | 4 | 5 | TP catalog pages: one hero, one CTA, clear sections; the planner's left filter panel competes with the map (F5). Site: textbook hero, kicker, H1, two CTAs, live proof visual. |
| Consistency with the kit | 4 | 3 | TP uses kit tokens through Tailwind `k-*` (`tailwind.config.ts`), but 167 arbitrary values (64x `text-[11px]`) and a hard-coded light map palette (F4). Site: tokens copied byte for byte, yet 24 distinct literal `font-size` px values in `site.css` (F10). |
| Density / scannability | 3 | 4 | Tour page itinerary accordion scans well; planner result cards are dense, 11 px (F3); tour route map wastes space (F7). |
| Navigation / IA | 4 | 4 | Breadcrumbs, 3 "ways in", sticky mobile tour bar. Tour counts per country confuse (F8). Site mobile nav cut off without affordance (F11). |
| Forms / validation | 3 | 4 | Home search silently clamps 0 / 99 days to 2-30 (F9); planner search never says "no match" (F2). Site has no form (by design). |
| Tables | n/a | 4 | Site pricing is a card table; no per-tier feature comparison (F12). |
| Empty / loading / error states | 3 | 4 | Good 404s on both, a designed "Start building your trip" empty state; missing: photo-less covers on half the catalogue (F6), no-result search (F2), 6-9 s planner wait with no skeleton for the route list. |
| Accessibility | 4 | 4 | 0 axe violations on 4 of 5 TP page types; focus rings, skip links, alt text present (43 decorative `alt=""` on home, correct). Gaps: tiny text in the planner, no `h1` on `/plan`, small targets. |
| Responsiveness | 4 | 4 | Both good at 390; the mobile planner opens with the filter sheet covering half the map (F5). |
| Copy clarity | 3 | 4 | Test tour title with an issue ID on the public home (F1); "7 days" route that becomes "4 days" (F8); "AA AI" badge on mobile is jargon. Site copy plain and claim-safe. |
| Performance feel | 3 | 5 | Catalog pages fast (LCP < 1.3 s); the planner is the slow, heavy page (576 KB JS, WAF reload, CLS 0.077). Site 169 KB total, 14 KB JS. |

## 3. Findings (ranked)

### F1. A synthetic test tour with an issue ID is the first "Trips to start from" card on the public home (high / S)
- Evidence: `shots/tripplanner/home-featured-1440-light.webp`: first card "SYNTHETIC S300 AA-1181 Taiwan old towns
  and..." The home reads `getTours({ sort: "featured", limit: 9 })` (`apps/AA-TripPlanner-Web/frontend/app/page.tsx:91`),
  so any published test tour can top the showcase. Breaks the standing rule "never show issue IDs in UI" and the
  first impression of the product.
- Recommendation: (1) now: unpublish or rename the AA-1181 test tour on Dev; (2) systemic: a `is_test`/synthetic flag
  on tours that `catalog.v_*` public views exclude (owner CIS), plus a curated featured list editable in the CIS admin
  (threshold/curation editable rule) instead of an implicit sort; (3) a CI/content guard that fails when a public title
  matches `AA-\d+` or `SYNTHETIC`.
- Principle: first screens set credibility; showcase content must be curated.
  https://www.nngroup.com/articles/visual-hierarchy-ux-definition/

### F2. Planner search shows "60 places match" for gibberish: no "no results" state (high / M)
- Evidence: `shots/tripplanner/plan-search-gibberish-1440-light.webp`: query `zzqxw` → "60 places match 'zzqxw', best
  first." and 60 clustered pins. The search is semantic (embeddings, `CONTEXT.md` "browse ... embeds search text"),
  so it always returns nearest neighbours.
- Recommendation: a minimum similarity score (an admin-editable setting, not a constant) below which results are
  dropped; then a real empty state: "No experiences match 'zzqxw'", the query kept in the box, 3-4 suggested
  activity chips that do return results, and "search all countries" when a country filter is on. Log zero-result
  queries as content-gap signals.
- Principle: say plainly that nothing matched and give a way forward; irrelevant results are worse than none.
  https://www.nngroup.com/articles/search-no-results-serp/ · https://baymard.com/blog/no-results-page

### F3. The planner's core content and CTA are 11 px (medium-high / S)
- Evidence: `shots/tripplanner/plan-1440-light.webp` (route cards on the right). Rendered audit: 11 px `P`, `LI` and
  the five "Start with this route" `BUTTON`s; 27 elements under 12 px on `/plan`. Code:
  `components/RoutePlanner.tsx:112,117,156,183,190,195` (`text-[11px]`), badge `text-[9px]` at `RoutePlanner.tsx:36`,
  `text-[8px]` in `components/AiLabel.tsx:135`, `text-[10px]` labels in `TripPanel.tsx:327,335,343`. Across the app
  64x `text-[11px]`, 12x `text-[10px]`.
- Recommendation: map these to the kit type scale (`text-caption` / `text-small` from `ui/core/tokens.css`), with a
  floor of the kit caption size for any interactive label; make the route CTA a kit `Button` size `sm` (>= 32 px tall);
  add a lint rule that rejects `text-[Npx]` below the caption token (the kit-consistency guard pattern).
- Principle: about three text sizes per view, legible minimums; targets at least 24x24 CSS px.
  https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ ·
  https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html

### F4. Dark mode: the interactive planner map stays a bright light basemap (medium / M)
- Evidence: `shots/tripplanner/plan-1440-dark.webp`: dark panels, bright `outdoors-v12` map. Style fixed at
  `components/MapView.tsx:254` (`mapbox://styles/mapbox/outdoors-v12`) and `lib/map-engine/engine.ts:62`; layer colours
  hard-coded (`MapView.tsx:313-560`, `#1F2933`, `#ffffff`, `#9AA5B1`). The static maps on tour / country pages already
  swap light-v11 / dark-v11 (S252 design, `docs/audits/2026-10-27-S252-aa995-tripplanner-design/directions/map-first.md:306`),
  so the planner is the odd one out.
- Recommendation: let the shared map engine take a theme (style URL + a layer palette read from kit CSS variables,
  as `mapAccentFrom` already does for the accent, `MapView.tsx:274`), switch on `data-theme` change with
  `map.setStyle` (re-adding layers on `style.load`). Do it in `lib/map-engine` (canonical, byte-copied to AA-Partner)
  so the CRM proposal map gets it too.
- Principle: one theme system end to end; a bright surface in a dark UI is a glare and contrast break.
  https://m3.material.io/blog/tone-based-surface-color-m3 · https://docs.mapbox.com/api/maps/styles/

### F5. Planner filter panel covers the map and stays open (medium / M)
- Evidence: desktop `shots/tripplanner/plan-1440-light.webp` and `plan-route-picked-1440-light.webp`: a ~670x280 px
  panel (search, country, 8 activity chips, intensity, month) stays open over the map even after a route is chosen;
  mobile `shots/tripplanner/plan-390-light.webp`: the panel covers ~45 % of the map on first load. There are also two
  country pickers (the panel's "Country" and the route finder's country select + days) for one concept.
- Recommendation: collapse the panel to the search bar + a "Filters (n)" button with applied-filter chips once the
  visitor acts (route picked, pin added) and on mobile by default (bottom sheet); one country control that drives both
  the map and the route finder.
- Principle: progressive disclosure; show applied filters as removable chips; on mobile, filters in a sheet.
  https://www.nngroup.com/articles/progressive-disclosure/ · https://baymard.com/blog/how-to-design-applied-filters ·
  https://www.nngroup.com/articles/mobile-faceted-search/

### F6. Half the destinations and many tours have no photo (medium / M, mostly content)
- Evidence: `shots/tripplanner/home-destinations-1440-light.webp`: 7 of 14 country tiles (India, Japan, Laos,
  Philippines, Thailand, Pakistan, Vietnam) show the script-name fallback; the tour page hero and the Vietnam tour card
  are photo-less (tour page 1440 full capture), and the mobile "List of tours" thumbnail is an empty cream box.
  The fallback is well designed (`components/site/DestinationTile.tsx`), but at 50 % coverage it becomes the look of
  the product.
- Recommendation: treat photo coverage as a tracked content KPI (per country, per tour) in the CIS admin; until then
  order tiles photo-first and give the fallback a curated per-country stock image from the CIS image library (AA-1181
  (f) images) rather than a flat colour.
- Principle: travel decisions are image-led; listing cards need a real visual.
  https://baymard.com/blog/travel-site-ux-best-practices

### F7. Tour page "Where you go": small map, long list, empty white card (low-medium / S)
- Evidence: `shots/tripplanner/tour-route-map-1440-light.webp`: a ~485x290 static map with 24 overlapping pins next to a
  26-item list; the map's white `figure` stretches to the list height, leaving ~450 px of empty white card. Code:
  `app/tours/[slug]/page.tsx:474-477` (grid `md:grid-cols-[1fr_220px]`, items stretch).
- Recommendation: `self-start` + `sticky` on the map figure, a taller aspect at >= lg, and the list capped at 8 with
  "Show all 26 stops". Note: full-page screenshots show this section blank because of `content-visibility: auto`
  (`app/globals.css:422`); a real scroll renders it (checked), so it is not a user-facing bug, but visual-regression
  jobs must scroll before a full-page capture.
- Principle: proximity and white space for grouping. https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ ·
  https://web.dev/articles/content-visibility

### F8. Day and tour counts disagree between views (medium / S-M)
- Evidence: route card "7 days ... Laos to Vietnam Cycling Tour, day 1-7" → after "Start with this route" the trip
  says **4 days, 1 country, ~31 km** (`shots/tripplanner/plan-route-picked-1440-light.webp`). From the 14-day Vietnam
  tour, "Customise this trip" builds a trip labelled **7 days** while its card says "tour day 1-12" (plan-from-tour
  capture). `/destinations/vietnam` says "1 tour" and the mobile "Tours in Vietnam (1)", while the route finder for
  Vietnam offers 5 routes (Laos-to-Vietnam tours count under Laos by the "tour country as is" rule).
- Recommendation: one definition of "days" shown everywhere (nights + travel days, or say "4 stops over 7 days"); on
  the country page add "Also passes through Vietnam: N tours" (keeps the tour's own country, adds a cross-border
  section); state the cap when a long tour is trimmed ("first 7 of 12 days, add more").
- Principle: consistency and standards; match between system and the real world.
  https://www.nngroup.com/articles/ten-usability-heuristics/

### F9. Home search clamps days silently (low / S)
- Evidence: typing 99 becomes 30 on blur, 0 is shown until blur then becomes 2, no message
  (`components/site/HomeSearch.tsx:32-49`, `clampCount(daysRaw, 2, 30, 7)`; inputs use `outline-none` at lines 115/138,
  the chip around them carries the focus style). The 2-30 range is a constant, not an admin setting.
- Recommendation: helper text "2-30 days" under the field and an inline note when a value is corrected; read the
  range from the tenant/planner settings (admin-editable rule).
- Principle: inline validation, explain the constraint before the error. https://baymard.com/blog/inline-form-validation ·
  https://www.nngroup.com/articles/errors-forms-design-guidelines/

### F10. Commercial site: 24 literal font sizes beside the kit scale (low-medium / S)
- Evidence: `apps/AA-Website/site/assets/css/site.css`: 52 `font-size: Npx` declarations with 24 distinct values (9,
  9.5, 10, 10.5, 12, 12.5, 13, 13.5, 14, 14.5, 15, 15.5, 16, 16.5, 17, 18, 20, 21, 24, 26, 30, 44 px); 101 rendered
  elements under 12 px. The kit tokens are present (`site/assets/kit/tokens.css`, 392 `var(--aa-*)` uses).
- Recommendation: map to the kit's `--aa-text-*` steps (5-6 sizes), keep 11.5 px only for the uppercase kicker token;
  add `check_site.py` rule: no literal `font-size` outside tokens.
- Principle: a small fixed type ramp. https://atlassian.design/foundations/typography ·
  https://carbondesignsystem.com/elements/typography/overview/

### F11. Commercial site mobile nav is cut off with no scroll cue (low / S)
- Evidence: `shots/site/home-390-light.webp`: "Founding age..." clipped at the right edge; `site.css:88`
  (`.mnav ul{overflow-x:auto;scrollbar-width:none}`).
- Recommendation: a right-edge fade mask, or shorten labels at <= 400 px ("Founders"), or 4 items in two rows.
- Principle: visible navigation, no hidden affordances. https://www.nngroup.com/articles/ten-usability-heuristics/

### F12. Pricing cards repeat tier prices and do not say what a tier adds (medium / M)
- Evidence: `shots/site/pricing-1440-light.webp`: each card shows chips (Starter / Growth / Business), a sentence
  repeating all three prices, and the big number for the selected tier; nothing says what Growth or Business adds over
  Starter (catalogue size, seats, channels, limits).
- Recommendation: replace the sentence with 3-5 short "what you get" lines per selected tier, and add a compact
  comparison table (rows = 5-8 attributes that differ) below; on mobile, tabs per product. Feed the rows from the same
  `content/pricing.json` snapshot of CIS plan settings so the page never states a limit the product does not enforce.
- Principle: static comparison tables for < 5 pricing packages, short cells, only attributes users care about.
  https://www.nngroup.com/articles/comparison-tables/ · https://www.nngroup.com/articles/mobile-tables/

### F13. Planner page structure: no `h1`, no skip link, CLS 0.077, 576 KB JS (low-medium / M)
- Evidence: axe `page-has-heading-one` on `/plan` (all three modes); no skip link; CLS 0.077 at 1440; JS 576 KB vs
  ~160 KB on catalog pages; first document load answered 202 + challenge reload (6.6-9.3 s to the route list).
- Recommendation: a visually hidden `h1` "Trip planner" and a skip link to the trip panel; reserve the route-list
  height (skeleton rows) while routes load to remove the shift; lazy-load the chat tab and the lead form; show a
  branded loading state during the WAF challenge instead of a blank document. Measure with Lighthouse CI on `/plan`.
- Principle: LCP < 2.5 s, CLS < 0.1, skeletons for waits of 2-10 s. https://web.dev/articles/vitals ·
  https://web.dev/articles/optimize-cls · https://www.nngroup.com/articles/skeleton-screens/ ·
  https://www.nngroup.com/articles/response-times-3-important-limits/

### F14. Link previews: no `og:image` (TripPlanner) and no Open Graph at all (site) (low / S)
- Evidence: §1 SEO row; `app/tours/[slug]/page.tsx:68` sets an image only when `cover_url` exists; the site `<head>`
  has no `og:` tags. Agencies will share both links by chat/e-mail where previews matter even while `noindex`.
- Recommendation: a static branded 1200x630 default `og:image` (Next.js `opengraph-image` per route on TripPlanner,
  per tenant brand later); `og:title/description/image` + `twitter:card=summary_large_image` on the site.
- Principle: the Open Graph protocol. https://ogp.me/

### F15. Small items
- Site: axe `color-contrast` 4.44:1 on the "Your data" pill inside the decorative "How it works" mini switch
  (`apps/AA-Website/site/index.html:418`, parent `aria-hidden`): raise the token pair anyway, as the kit contrast test
  should cover it. https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- TripPlanner mobile header badge "AA AI ⓘ" is an abbreviation travellers will not read; "AI" alone with the same
  explanation popover is clearer (copy, `components/AiLabel.tsx`).
- B2B framing: the demo tenant's copy promises "an advisor makes it yours" / "Ask an advisor" while the hand-off is a
  demo (`lib/advisorDemo.ts`); the footer "Preview site" line explains it, but a small "Demo" tag next to "Send to an
  advisor" would set expectations where the action is.

## 4. Strengths to keep

- TripPlanner catalog pages: fast (LCP 0.3-1.2 s), CLS 0, 0 axe violations, skip link, landmarks, JSON-LD, canonical,
  focus rings on every first stop, careful reveal motion that renders visible on the server and respects reduced motion
  (`app/globals.css:212-236`, footer "Reduce motion" toggle).
- Strong, distinctive art direction from the kit (Poppins + script titles, gold/navy/sand), consistent between
  TripPlanner, its dark theme and the commercial site.
- Mobile tour page: sticky "Customise this trip / Ask an advisor" bar with safe-area padding; mobile planner has a
  clear Explore / Your trip / Chat tab bar with a stop count.
- Designed empty state in the trip panel ("Start building your trip" + 3 numbered steps + search tip).
- Real map-first value: picking a tour pins its whole route with days, distances and "Getting there"
  (`plan-route-picked-1440-light.webp`).
- Commercial site: 169 KB total, 14 KB JS, self-hosted fonts, strict CSP, system light/dark, honest claims, interactive
  but static price calculator in USD only.

## 5. Code pattern scan (TripPlanner frontend)

- Hex colours outside `ui/core`: 26, nearly all in `components/MapView.tsx` map layer paint (F4) plus the two
  `theme-color` metas in `app/layout.tsx:43-44` (fine).
- Arbitrary Tailwind values: 167 (`text-[11px]` 64, `text-[10px]` 12, `max-w-[72ch]` 9, `text-[9px]`, `text-[8px]`).
  The measure values (`72ch`) are reasonable candidates for a kit token; the font sizes are drift (F3).
- Inline `style={{}}`: 15 (mostly `cvSize()` intrinsic sizes, acceptable).
- Large components: `MapView.tsx` 944 lines, `TripPanel.tsx` 712, `DayList.tsx` 482: candidates to split along the
  shared map engine seam.
- Plain `<img>` everywhere (no `next/image`), but with width/height and `loading="lazy"` on 60 of 70 home images; fine
  given the CloudFront photo proxy.
