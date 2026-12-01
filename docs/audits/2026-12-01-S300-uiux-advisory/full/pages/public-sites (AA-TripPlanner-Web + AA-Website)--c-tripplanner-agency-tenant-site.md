---
id: OPS-08-s300-uiux-full-public-sites-c-tripplanner-agency
title: "S300 full UI/UX audit: public sites, batch C (TripPlanner agency tenant site)"
description: "Page-by-page audit of the agency (tenant) TripPlanner site under /{slug}: bare-slug redirect, the agency planner and its lead form, a second agency brand, the agency share view, the agency tour page, the agency draft privacy and terms, the agency 404, the demo-slug redirect and the tenant error."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-tripplanner-web]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# Public sites, batch C: TripPlanner agency (tenant) site

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev. No sign-in was
needed: every page in this batch is public (anonymous traveller of a served agency).

## How the evidence was taken

- **Live** on <https://tripplanner.lumiguides.it.com>, 01/12/2026, build **0.19.0 / `d026bef`** (`GET /api/health`
  `git_sha`). Code is read at TripPlanner **`origin/main` = `d026bef`** (exported with `git archive`, the live build).
  Paths are relative to `apps/AA-TripPlanner-Web/frontend/` unless they start with `backend/`.
- **Tenants:** `pilot-rehearsal-01` ("E2E Pilot Rehearsal Travel", teal theme, 5 tours in 4 countries) and
  `audit-atlas-hearth` ("Atlas & Hearth (Audit)", 7 countries) as the second brand. Neither tenant publishes agency
  prices (`GET /api/trip/agency-price` answers `{"price": null}` for both) and neither has the "Powered by" flag on, so
  the from-price and the badge were read in code only.
- **No writes.** A Playwright route aborted every non-GET request (except the AWS WAF token handshake, which is the
  page's own bot check). The log shows only Mapbox telemetry POSTs aborted, nothing to the planner API. The lead form
  was reached **without creating a guest trip**: the trip read `GET /api/trip?trip_id=…` was answered **in the
  browser** with a synthetic 7-stop trip built from the public `GET /api/browse?resource=routes&country=China&days=7`
  answer (real component ids). The form was opened, consent ticked and "Send my request" pressed with empty fields: the
  client check stops it (`components/LeadForm.tsx:63-65`), and the POST would have been aborted anyway. The share link
  uses the same 7 real component ids.
- **Captures:** 32 page loads, one headless Chromium at a time, closed after each run (`free -h` before each: 5.0-6.4
  GiB available). 1440x900 light for every unit, 390x844 touch (DPR 2) for planner, lead form, share, tour, privacy,
  404; 1440 dark for the planner of both brands and the share view. axe-core from `frontend/node_modules/axe-core`, tags
  `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, `best-practice`, plus title, `h1`, skip link, text under
  12 px, targets under 24 px, "Adventure Asia" in text and HTML, favicon, brand `<style>` block, resolved brand tokens,
  `[to be confirmed]` count, currencies, failed requests. Compact results:
  [public-sites (AA-TripPlanner-Web + AA-Website)--c-tripplanner-agency-tenant-site.axe.json](<public-sites (AA-TripPlanner-Web + AA-Website)--c-tripplanner-agency-tenant-site.axe.json>).
- **Screenshots** (WebP, all <= 300 KB): `../shots/tripplanner/c2-*.webp` … `c9-*.webp` (20 files). Raw captures and the
  script stayed in the session scratchpad.
- **Builds on** the first pass ([../../audit/tripplanner-and-site.md](../../audit/tripplanner-and-site.md), F1-F15), the
  README plan ([../../README.md](../../README.md) §5), the system inventory ([../system/inventory.md](../system/inventory.md),
  K1-K9), the traveller journey ([../journeys/traveller.md](../journeys/traveller.md), T1-T9) and batch B (AA demo
  planner, share and legal: [public-sites … b-tripplanner-planner-share-and-legal-aa-demo-.md](<public-sites (AA-TripPlanner-Web + AA-Website)--b-tripplanner-planner-share-and-legal-aa-demo-.md>),
  B1-B7). The agency planner is the same `PlannerApp` as `/plan`, so batch B's planner findings (B1-2 country listbox,
  B2-1 days field, B3-1 synthetic add-ons, B3-2 "Getting there", B5-1 share CLS, B5-3 native date, B5-4 hard-coded share
  strings, B6/B7 legal drift) apply here too and are **not argued again**. Already filed, tagged only:
  **[AA-1199]** kit a11y quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** planner search, issue IDs in Jobs, copy Q9/Q10,
  **[AA-1201]** type/spacing tokens, lint, axe and Web Vitals in CI. **NEW** = not reported before.

## Live routing facts (01/12)

| Request | Answer | Note |
|---|---|---|
| `/pilot-rehearsal-01` | **307** → `/pilot-rehearsal-01/plan` | as designed (`app/[tenant]/page.tsx:15`) |
| `/pilot-rehearsal-01/plan`, `/audit-atlas-hearth/plan` | **202** (AWS WAF challenge page), then 200 after the token | 2.7-9.3 s to a usable page |
| `/pilot-rehearsal-01/plan/shared#…` | **202** WAF challenge, then 200 | 5.0-9.3 s; the legal pages answer 200 at once (0.8 s) |
| `/pilot-rehearsal-01/tours/china-adventure-…-35784e28` | 200 | agency title "China by Sleeper Train and Gorge Trail…" (AA's slug kept) |
| `/pilot-rehearsal-01/privacy`, `/terms` | 200 | |
| `/pilot-rehearsal-01/destinations`, `/pilot-rehearsal-01/tours/no-such-tour-00000000` | **404**, agency 404 | |
| `/no-such-agency-zz/plan` | 202 WAF challenge, then **404** with AA's 404 | by design (`app/[tenant]/layout.tsx:12-15`) |
| `/aa-tripplanner/privacy`, `/aa-tripplanner/terms` | **307** → AA `/privacy`, `/terms` | as designed |
| `/aa-tripplanner`, `/aa-tripplanner/plan` | 307 → 200 | a second URL of the demo planner, see C9 |

## axe summary (by rule and impact)

| Capture | Violations (rule, impact, nodes) |
|---|---|
| Planner empty, both brands, 1440 light / dark, 390; share 1440 / 390 / dark / empty; privacy; terms | **0** |
| Planner with a trip (1440, both brands; lead form open; lead errors) | `target-size` **serious 6** (day-card "Show on map" / "Activities here", 79-81 x 16.5 px, `components/DayList.tsx`) and `aria-allowed-role` minor 5 (`button.tp-stop-marker` with `role="img"`). Same nodes as batch B on `/plan` [T-journey §1.3, F3]. |
| Planner with a trip 390 (trip tab, lead form) | `target-size` **serious 8** (adds "+ extra night") |
| Agency tour page (both brands, 1440 and 390) | **`definition-list` serious 1 + `dlitem` serious 4: NEW, agency page only** (C5-3). |
| Agency 404 (`/destinations`, missing tour; 1440 and 390) | `page-has-heading-one` moderate 1: NEW (C8-2). |

Measured, not flagged by axe:

- **Brand:** "Adventure Asia" appears **0 times** in the text and HTML of every agency page (planner, share, tour,
  legal, 404). The tab title, description and `og:site_name` name the agency. Two AA marks remain (X-1): the
  **favicon** (`app/icon.svg`, AA's gold mountain lines on navy) on every agency page, and the **mountain motif** of the
  legal pages' title band (`components/site/PageIntro.tsx:38`).
- **Brand tokens (teal tenant):** white on accent `#1f6f8b` 5.67:1; accent-deep `#14485a` on tint 9.12:1 and on card
  9.98:1; band accent `#629aae` on the navy band 4.74:1; dark: white on `#2a7691` 5.12:1, deep `#79a9b9` on the dark
  card 6.32:1, band accent 4.66:1. **Every derived pair passes 4.5:1.** The derivation in `lib/tenantBrand.ts` works.
- **Second brand:** `audit-atlas-hearth` renders **no brand `<style>` block** (its theme has no valid accent), so it
  wears the kit default accent `#DB9628`, which is AA's gold (`ui/core/tokens.css:31,36`). See X-2.
- Text under 12 px: planner 15-18 nodes empty, **63-72 with a trip and the lead form** (10 px stat labels, 11 px form
  labels and legal lines); share 4-5; tour 4-5; legal 4-5 (the header AI badge at 10 px and its "i" at 8 px) [F3,
  AA-1201]. Targets under 24 px: the agency header "Privacy" 40x16 and "Terms" 35x16 on **every** agency page (X-5).
- No horizontal overflow on any capture. No currency on any page except the lead form's budget bands (USD only).
  No score or internal signal on any page (tenants-see-content rule holds).

## Batch-wide findings (new evidence)

### X-1. Two Adventure Asia marks survive on every agency page (high, S) NEW
- **Favicon:** every agency page (planner, share, tour, privacy, terms, 404) links `/icon.svg?…`, which is AA's logo
  mark (`app/icon.svg`: "The logo's gold mountain lines … on the navy band colour"). The browser tab, bookmarks and
  the phone home-screen icon of an agency's site therefore show AA's mark next to the agency's name. Evidence: `favicon`
  field of every capture in the axe JSON.
- **Legal band motif:** the privacy and terms title band draws `MountainMotif` (`components/site/PageIntro.tsx:38`,
  used by `components/AgencyLegalPage.tsx:56`), the same mountain lines as the AA logo. Shot:
  c6-privacy-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c6-privacy-1440-light-top.webp`).
- The S282 rule (root ADR 0019 d10, `lib/brand.ts`, `lib/agencyBrand.test.ts`) checks words, not images, so neither
  is caught.
- Do: an agency favicon route (`app/[tenant]/icon.tsx` or a `generateMetadata` `icons` entry) that draws the agency's
  initial on its accent, or a neutral planner glyph when there is no logo; a `motif={false}` / neutral variant of
  `PageIntro` for agency pages; extend `agencyBrand.test.ts` to assert the icon href and the absence of
  `MountainMotif` under `app/[tenant]/**`.

### X-2. An agency without a theme wears AA's gold (high, S) NEW
- `plannerBrandCss` returns an empty string when the theme has no valid accent (`lib/tenantBrand.ts:249-259`,
  `ui/core/brandTheme.ts:140-147`). The page then keeps the kit default accent, `#DB9628`, which **is** AA's brand gold
  (`ui/core/tokens.css:31` "--aa-accent", `:36` "--aa-gold: alias of accent").
- Live: Atlas & Hearth has no brand block; its "Send to Atlas & Hearth (Audit)" button, the "Start from a tour route"
  dashed box, the active tab and the band label are AA gold
  (c3-hearth-plan-trip-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c3-hearth-plan-trip-1440-light.webp`),
  c3-hearth-plan-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c3-hearth-plan-1440-dark.webp`)). The same gold shows on **every**
  agency 404, because the not-found pages never render the brand block (C8).
- So the batch's "second brand" check could only confirm the fallback: there is no second themed tenant on Dev. Seed
  one (a dark or saturated accent, e.g. a deep red) for the contrast regression.
- Do: give the brand layer a **neutral agency default** (ink / slate accent, not gold) used whenever an agency page
  has no usable theme, in the kit core brand layer (CIS canonical `frontend/app/_kit/core/brandTheme.ts`, ADR 0016),
  and make the tenant onboarding in the Content studio require (or suggest from the logo) a brand colour.

### X-3. The agency planner's map shows AA's whole catalogue, the agency's tours are behind a tab (high, M) NEW
- The country list, route finder and tour routes are agency-scoped (`lib/routeFinder.ts:16`, `SCOPED_RESOURCES =
  countries, routes, tour-route`): `pilot-rehearsal-01` gets **4 countries / 5 tours**, Atlas & Hearth 7 countries.
  The map tiles are **not** scoped (`app/api/browse/route.ts:51-53`, `resource === "tiles"` has no tenant), so the
  agency's map shows every AA place cluster: India 127, Maldives 228, Japan 197, Thailand 203 …
  (c2-plan-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-1440-light.webp`)). A traveller can pin places in countries the
  agency does not sell and send them as a request.
- The agency's own five tours are in "List of tours", a toggle at the bottom of the map
  (c2-plan-tours-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-tours-1440-light.webp`)): five small cards, two without a
  photo, the same Buddha photo on both Sri Lanka tours, titles cut to two lines, and 70 % of the panel empty.
- Do: scope the tiles (and search) to the tenant's countries, or at least dim the others, and open an agency planner
  on its own catalogue (see the C2 redesign idea). This is a product rule to confirm with the tech lead, the code
  change is small once decided.

### X-4. Agency pages still talk about "an advisor" (medium, S) NEW
- Agency planner footer: "An advisor confirms logistics before anything is booked." (`components/TripPanel.tsx:695`,
  `lib/planner.messages.ts:137`); after a send: "✓ Sent to advisor" (`:134`, used at `TripPanel.tsx:631`); empty-state
  step 3: "then send the draft to an advisor" (`planner.messages.ts:88`); route gaps "Your advisor can suggest a bridge"
  (`:102`). Share view footer: "confirmed by the travel advisor" (`components/SharedTripView.tsx:222`).
  Shots: c2-plan-lead-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-lead-1440-light.webp`) (bottom line),
  c4-shared-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c4-shared-1440-light.webp`) (last line).
- The lead form itself names the agency correctly ("Send this trip to E2E Pilot Rehearsal Travel. They plan it with
  you…"), so the same panel uses two voices.
- Do: every planner message that names the receiver takes the agency name (or "{agency}'s team") on an agency planner,
  the way `sendTo` already does; "advisor" stays for the AA demo only.

### X-5. The agency header: no logo slot, 11 px legal links, name cut on phones (medium, S) NEW
- `AgencyHeader` (`components/Header.tsx:69-110`) shows the trading name as 16 px text, the AI badge, the "TRIP
  PLANNER" label (`text-[11px]`, `:90`) and the Privacy / Terms links at `text-[11px]` (`:96`), 40x16 and 35x16 px
  targets on every agency page. At 390 the name is cut to "E2E Pilot Rehear…" because the legal links and the theme
  toggle keep their place (c2-plan-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-390-light.webp`)).
- No logo: an agency cannot show its own mark anywhere on its site (the theme carries colours only).
- Do: a kit "tenant bar" with a logo slot (`theme.logo_url`, falling back to the name), legal links moved into a
  small menu or the page footer on phones, and 24 px targets. One component for planner, share, tour and legal pages.

### X-6. Agency pages have no way to reach the agency (medium, S-M) NEW
- No page of the agency site shows an e-mail, phone, address or website of the agency. The privacy notice says "For
  any privacy question or request, contact E2E Pilot Rehearsal Travel" and "You can ask {agency} to show you the data"
  (`app/[tenant]/privacy/page.tsx:49-51,153-157`) with no channel; the draft banner says the same
  (`components/AgencyLegalPage.tsx:31-32`). The only contact path is the lead form, which needs a trip.
- Do: an "agency contact" block (from the CRM / Content studio agency profile) in the tenant bar menu, the share view
  footer and the legal pages; the privacy notice fills "who is responsible" and "how to contact" from the same data.

### X-7. The share view and the planner sit behind the WAF challenge (low-medium, S, Infra) NEW
- `/pilot-rehearsal-01/plan/shared#…` answers **202** (the AWS WAF challenge interstitial) before the page, 5.0-9.3 s
  to a usable page in the run, while the legal pages answer 200 in 0.8 s. The share view is read-only (no trip call,
  `components/SharedTripView.tsx:3-5`); the challenge exists for the model calls (`lib/wafChallenge.ts`). A recipient
  opening a forwarded link on a phone sees a blank page first.
- Do: exempt `/{slug}/plan/shared` and `/plan/shared` from the challenge rule (the browse reads it makes are cached
  GETs), in the AA-CIS-Infra web ACL. Planner pages keep it.

### X-8. Mapbox telemetry is on (low, S) NEW
- The planner posts usage events to `events.mapbox.com` (aborted in this run, logged as blocked). Nothing in
  `components/MapView.tsx` / `lib/**` turns telemetry off, and the agency privacy notice (§6, `privacy/page.tsx:134-137`)
  says only that Mapbox "receives your IP address and the map area you view". Same on `/plan`.
- Do: disable Mapbox telemetry in the map engine, or name it in both privacy notices.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean is
over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 `/pilot-rehearsal-01` (redirect) | – | – | 3 | – | – | 4 | – | – | – | – | **3.5** |
| C2 `/pilot-rehearsal-01/plan` + lead form | 3 | 2 | 2 | 2 | – | 3 | 3 | 3 | 2 | 2 | **2.4** |
| C3 `/audit-atlas-hearth/plan` (second brand) | 3 | 2 | 2 | – | – | 3 | 3 | 3 | 2 | 2 | **2.5** |
| C4 `/pilot-rehearsal-01/plan/shared#…` | 3 | 4 | 3 | 3 | – | 4 | 4 | 4 | 2 | 4 | **3.4** |
| C5 `/pilot-rehearsal-01/tours/…-35784e28` | 3 | 2 | 3 | – | – | 3 | 3 | 3 | 3 | 2 | **2.8** |
| C6 `/pilot-rehearsal-01/privacy` | 4 | 4 | 4 | – | – | – | 4 | 4 | 2 | 3 | **3.6** |
| C7 `/pilot-rehearsal-01/terms` (incl. `#ai`) | 4 | 4 | 4 | – | – | – | 4 | 4 | 2 | 3 | **3.6** |
| C8 `/pilot-rehearsal-01/destinations` (agency 404) | 2 | 4 | 2 | – | – | 3 | 3 | 4 | 3 | 2 | **2.9** |
| C9 `/aa-tripplanner/privacy` (demo redirect) | – | – | 3 | – | – | – | – | – | – | 3 | **3.0** |
| C10 `app/[tenant]/error.tsx` (code only) | 2 | 4 | 2 | – | – | 3 | 3 | – | 4 | 3 | **3.0** |

The batch averages **3.1**. The agency site keeps the word-level promise (no "Adventure Asia" anywhere, agency name in
every title, brand tokens with good contrast), and the read-only pages (share, legal) are solid. What lets it down is
that it is **the AA demo planner with the agency's name on top**: AA's whole map, AA's default gold, AA's favicon,
AA's "advisor" voice, and an agency tour page that is a thinner one-off of the AA tour page.

### C1. `/pilot-rehearsal-01` → `/pilot-rehearsal-01/plan` (score 3.5)

Evidence: 307 to `/plan` (table above; `app/[tenant]/page.tsx:10-16`); no shot (it lands on C2).

What works: one hop, no body, the lookup failure goes to the retryable error (C10), an unknown slug to the 404.

Top issues:
1. **The agency has no home (medium, M) NEW.** The bare slug, and on an agency's own domain `/` (`proxy.ts:76`), lands
   straight on the full planner: a world map of AA's clusters (X-3) with a 9-control filter card. A traveller arriving
   from an agency's newsletter link gets no "who we are / what we sell" moment.
2. **Two URLs for one page (low, S).** `/pilot-rehearsal-01` and `/pilot-rehearsal-01/plan` both reach the planner;
   fine with the 307, but share and tour links use `/plan`, so the bare slug is the one people type. Keep the 307.

Redesign idea: keep the redirect, but make the page it lands on an **agency start view** (see C2): the agency's name
and logo, one line of its own pitch from the Content studio, its tours as photo cards, and "Build your own trip" as
the second door into the map.

### C2. `/pilot-rehearsal-01/plan`, lead form (score 2.4)

Shots: c2-plan-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-1440-light.webp`),
c2-plan-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-390-light.webp`),
c2-plan-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-1440-dark.webp`),
c2-plan-tours-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-tours-1440-light.webp`),
c2-plan-lead-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-lead-1440-light.webp`),
c2-plan-lead-errors-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-lead-errors-1440-light.webp`),
c2-plan-lead-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-lead-390-light.webp`). axe: 0 empty; `target-size` serious 6 / 8
with a trip (known). Code: `app/[tenant]/plan/page.tsx`, `components/LeadForm.tsx`, `components/TripPanel.tsx`.

What works: agency name in the bar and the tab title "Trip planner · E2E Pilot Rehearsal Travel"; teal brand applied
to tabs, buttons, chips, the band label and the map accent (all pairs pass contrast); `h1` + "Skip to the planner"
now present (`d026bef`); the lead form names the agency in its intro, consent and privacy lines, keeps "Phone
optional", USD-only budget bands, a separate marketing opt-in, and links the agency's own Privacy and Terms; the form
cannot be sent without consent; no AA text anywhere.

Top issues:
1. **The map is AA's catalogue and the agency's tours are hidden (high, M) NEW**: X-3.
2. **The lead form uses placeholders as labels (high, S) NEW.** Name, e-mail, phone and message have only
   `placeholder` + `aria-label` (`LeadForm.tsx:90-116,163-171`); the label disappears once typing starts, and the phone
   hint is cut at both widths ("Phone with country code, optional (e.g. +44 20 7"). No field is marked required.
   README "Validate when leaving the field" research row applies.
3. **Errors are a red border only (high, S) NEW.** With consent ticked and empty fields, "Send my request" turns the
   name and e-mail borders red and nothing else: no message, no `aria-invalid`, focus stays on the button
   (`LeadForm.tsx:26-32` `field()` changes only the class; the `message` alert at `:210-213` is for server errors)
   (c2-plan-lead-errors-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-lead-errors-1440-light.webp`)). A screen-reader or
   colour-blind user gets no feedback.
4. **The form replaces the trip it sends (medium, M) NEW.** The form is ~600 px inside the sticky footer of a 400 px
   side panel; at 1440 it pushes the itinerary out of view, at 390 it fills the whole trip tab
   (c2-plan-lead-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c2-plan-lead-390-light.webp`)). The traveller cannot see what they
   are sending while they fill it in.
5. **One-off form controls (medium, S) NEW.** Raw `<input>` / `<select>` / `<textarea>` with a local `INPUT` class
   (`LeadForm.tsx:26-32`), 11 px labels (`:118-161`), a native date field (`:140-145`, `mm/dd/yyyy` at 1440), an
   all-caps disabled button in pale accent. The kit has `Field` / `DateField` [K3, README Q12]. The **budget bands are
   code constants** (`lib/leadForm.ts:14-21`, `planner.messages.ts:279-286`), so an agency cannot match them to its
   price range (standing rule: thresholds editable in admin).
6. **"Advisor" voice in the agency's panel (medium, S)**: X-4. **Name cut on phones, 11 px legal links**: X-5.
7. "Powered by" badge: not seen live (flag off on both tenants). In code it is `text-[10px]` under the CTA
   (`TripPanel.tsx:697-705`): when an agency turns it on, it will be the smallest text on the page. Make it 12 px.

Redesign idea: **an agency planner that opens on the agency, not on the world.** First screen: the tenant bar (logo,
name, contact menu); a left column "Our trips" with the agency's tours as photo cards (from-price when published) and
a "Start from scratch" card; the map, scoped to the agency's countries, on the right. The trip panel keeps the
itinerary visible at all times; "Send to {agency}" opens a **two-step drawer** (step 1: who travels, when, budget;
step 2: name, e-mail, phone, consent), each field a kit `Field` with a visible label, inline error text on blur,
focus moved to the first error, and a summary of the trip ("7 days, 1 country, 7 stops") at the top of the drawer.
Budget bands come from the agency's settings.

### C3. `/audit-atlas-hearth/plan` (second brand) (score 2.5)

Shots: c3-hearth-plan-trip-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c3-hearth-plan-trip-1440-light.webp`),
c3-hearth-plan-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c3-hearth-plan-1440-dark.webp`). axe: 0 empty; trip as C2.

What works: the agency name everywhere, 0 "Adventure Asia" in text or HTML, agency-scoped countries (7), dark theme
consistent apart from the light basemap [F4, M13].

Top issues:
1. **No brand, so AA's gold (high, S) NEW**: X-2. The brand-token contrast check could not run on a second palette;
   the teal tenant (C2) passes every pair.
2. **Favicon is AA's mark (high, S)**: X-1.
3. Everything in C2 (map scope, lead form, advisor voice) applies unchanged.

Redesign idea: same layout as C2. The difference should be **only** the tenant's tokens and logo, and a tenant with
no theme should look neutral (ink/slate), so a missing setting never reads as "this is an Adventure Asia site". Add
a Dev tenant with a hard palette (deep red, near-black) to the brand regression set.

### C4. `/pilot-rehearsal-01/plan/shared#v=1&s=…` (score 3.4)

Shots: c4-shared-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c4-shared-1440-light.webp`) (full page),
c4-shared-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c4-shared-390-light.webp`); dark captured, 0 axe (JSON). Code:
`app/[tenant]/plan/shared/page.tsx`, `components/SharedTripView.tsx`.

What works: agency bar and agency brand tokens, `h1` "Trip plan · E2E Pilot Rehearsal Travel", 7 day cards with place
photos and kit states, print and `.ics`, 0 axe in light, phone and dark, nothing stored.

Top issues (agency-specific; batch B's B5-1..B5-4 apply too and are not repeated):
1. **Closing line names "the travel advisor", not the agency (medium, S)**: X-4 (`SharedTripView.tsx:222`).
2. **No agency contact, no "send this to the agency" (medium, M) NEW.** The recipient of a shared agency trip can
   only "Plan your own trip" (a secondary, 26 px pill). The one thing an agency wants from a forwarded plan, a
   request, is not offered. See X-6.
3. **Behind the WAF challenge (low-medium, S)**: X-7.
4. **No skip link (low, S) NEW.** The planner got one in `d026bef`; the share, tour and legal pages under `/{slug}`
   still have none (`skip` empty for those captures in the axe JSON).

Redesign idea: the batch B layout (trip name as `h1`, static route map, day cards) plus an **agency footer card**:
the agency's logo and name, "Like this plan? Ask {agency} for a quote" as the primary action (opens the agency
planner with these stops and the send drawer), and the agency's contact line.

### C5. `/pilot-rehearsal-01/tours/china-adventure-beijing-to-hong-kong-20-days-china-35784e28` (score 2.8)

Shots: c5-tour-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c5-tour-1440-light-top.webp`),
c5-tour-1440-light-full-half (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c5-tour-1440-light-full-half.webp`) (full page at half scale),
c5-tour-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c5-tour-390-light.webp`). axe: `definition-list` + `dlitem` serious. Code:
`app/[tenant]/tours/[tour]/page.tsx`.

What works: the agency's own title, subtitle, summary and highlights (not AA's text); no AA logo or AA price; the
"Make it yours" card with both actions sits under the facts (AA-1130); the AI notice links the agency's "Use of AI";
legal links at the end; `noindex`.

Top issues:
1. **A one-off, thinner copy of the AA tour page (high, M) NEW.** The AA tour page renders `TourDetailView`
   (day-by-day `<details>` timeline with "Expand all", "Where you go" map, "Included", photo gallery;
   `components/site/TourDetailView.tsx:414-486`). The agency page has its own 198-line layout with **none** of these:
   the itinerary is `itinerary_text` split into paragraphs (`page.tsx:157-168`), so 20 days arrive as one 4,000 px
   wall of text with "Day 1 - …" as plain words, not headings (**5,986 px at 1440, 10,074 px at 390**,
   c5-tour-1440-light-full-half (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c5-tour-1440-light-full-half.webp`)). Same tour, two
   experiences; every improvement to the AA tour page misses the agency's.
2. **Invalid `<dl>` (serious, S) NEW.** The facts list wraps each `dt`/`dd` pair in `div > (svg, div > dt + dd)`
   (`page.tsx:98-110`); a `dl` may only hold `dt`/`dd` or `div`s of them. Screen readers lose the term/value pairing.
   A kit `FactList` [K2] fixes this once for all apps.
3. **Price area is empty without a word (medium, S).** Neither Dev agency publishes prices, so `AgencyFromPrice`
   renders nothing (`components/site/AgencyFromPrice.tsx:107`); the card reads "… confirms every detail and price in
   your quote" with no anchor. Show "Price on request" (agency setting) instead of nothing, so the card keeps its shape
   when prices arrive.
4. **SEO title and h1 differ (low, S).** Tab: "China Beijing to Hong Kong: 20-Day Small-Group Tour"; `h1`: "China by
   Sleeper Train and Gorge Trail: Beijing to Hong Kong in 20 Days"; URL keeps AA's slug words ("china-adventure…").
   Acceptable while the page is `noindex`; align before tenant canonical URLs ship.
5. Uppercase CTA labels "CUSTOMISE THIS TRIP" / "ASK E2E PILOT REHEARSAL TRAVEL" [AA-1199 Q11]; no skip link (C4-4);
   "Back to the planner" 22 px tall.

Redesign idea: **render the agency tour through `TourDetailView`** with an "agency mode" (agency text, no AA price,
agency CTA, agency legal), so both pages share the hero gallery, the facts strip, the sticky "Make it yours" card (with
the agency from-price or "Price on request"), the day-by-day accordion with day 1 open, "Where you go" map and
"Included". The agency's free-text itinerary is parsed into days when it carries "Day N" markers, or shown collapsed
under "Full itinerary" when it does not.

### C6. `/pilot-rehearsal-01/privacy` (score 3.6)

Shots: c6-privacy-1440-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c6-privacy-1440-light-top.webp`),
c6-privacy-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c6-privacy-390-light.webp`). axe 0. Code: `app/[tenant]/privacy/page.tsx`,
`components/AgencyLegalPage.tsx`.

What works: names the agency only, a visible draft banner (`role="note"`) that says the agency has not approved it,
numbered `h2` sections, a readable column, "Back to the trip planner", "See also Terms of use", facts that match the
code (guest cookie, WAF cookie, AI calls, no copy kept after delivery).

Top issues:
1. **AA's mountain motif in the title band (high, S)**: X-1.
2. **"Contact {agency}" with no channel (medium, S-M)**: X-6. Seven `[to be confirmed]` markers (`tbc` = 7) are the
   agency's to fill; batch B's B6-2 chip treatment applies.
3. **Draft legal text public on an agency site with no "approved" path (medium, M, product) NEW.** The banner is
   honest, but nothing in the code lets an agency publish its approved text or link its own existing policy: every
   served agency shows the same AA-written draft. A Content studio field "Privacy policy URL / approved text" with the
   draft as the fallback closes it.
4. Mapbox telemetry not described (X-8).

Redesign idea: the batch B legal layout (sticky contents list, 65-70 ch measure) in agency colours with a **neutral**
title band; a "Contact {agency}" card at the top (e-mail, address from the agency profile); the draft banner shown
only while the agency has not supplied an approved text or URL; `[to be confirmed]` rendered as kit chips.

### C7. `/pilot-rehearsal-01/terms` incl. `#ai` (score 3.6)

Shots: c7-terms-ai-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c7-terms-ai-1440-light.webp`). axe 0. Code:
`app/[tenant]/terms/page.tsx`.

What works: `#ai` lands on "3. Use of AI" with the Anthropic Usage Policy link; "A trip plan is not a booking" in plain
words; agency named throughout; 3 `[to be confirmed]`.

Top issues: X-1 motif; X-6 no contact; C6-3 draft without an "approved" path; batch B's B7-1 (AI section drift) applies
to this copy too (same sentences). No new page-level issue.

Redesign idea: as C6, with a three-line "The essentials" box at the top (batch B B7) and "Use of AI" as a short card
that every AI notice on the agency site links to.

### C8. `/pilot-rehearsal-01/destinations` (agency 404) (score 2.9)

Shots: c8-404-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c8-404-1440-light.webp`) (and, for contrast, the unknown-slug AA 404
c8-404-unknown-slug-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c8-404-unknown-slug-1440-light.webp`)). axe:
`page-has-heading-one` moderate. Code: `app/[tenant]/[...rest]/not-found.tsx`, `components/TenantNotFound.tsx`,
`ui/States.tsx`.

What works: a real 404 status, no AA bar or footer, one way back ("Plan a trip" to the agency planner, path taken from
the address bar), tab title names the agency.

Top issues:
1. **No agency bar, no brand, AA gold (high, S) NEW.** `TenantNotFound` renders a bare `main` with a kit
   `EmptyState` (`TenantNotFound.tsx:14-21`); no `Header agency`, no brand `<style>`, so the card's dashed border, icon
   badge and "Plan a trip" button are AA gold even on the teal tenant (resolved `--aa-accent=#db9628` on this
   capture). A traveller loses the agency's identity on the one page where they are already lost. A not-found file gets
   no params, but the slug is in the path (`tenantPlanPathFromPath` already reads it), so a server `not-found` per
   `[tenant]` segment can resolve the tenant and render bar + brand.
2. **No heading (moderate, S) NEW.** The `EmptyState` / `ErrorState` title is a `<p>` (`ui/States.tsx:14,26`), so the
   page has no `h1`; the same shape on the missing-tour 404 and the tenant error state (C10). One change in the
   TripPlanner states (an `as="h1"` option for full-page use) fixes all three.
3. **One way out (low, S).** Only "Plan a trip"; no link to the agency's tours, no contact (X-6).

Redesign idea: the agency's normal page shell (tenant bar, footer with legal + contact) around a full-page state:
`h1` "We couldn't find that page", one line, then two cards, "See our trips" (agency tours) and "Build your own trip"
(planner), in the agency's colours.

### C9. `/aa-tripplanner/privacy` → `/privacy` (score 3.0)

Evidence: 307 to AA `/privacy` (table above); c9-demo-slug-plan-header-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c9-demo-slug-plan-header-1440-light.webp`).
axe on the AA privacy page: 0 (batch B B6).

What works: the AA-hosted demo tenant keeps AA's own legal pages, as designed (`privacy/page.tsx:28`, `isAgencyPlanner`).

Top issues:
1. **The demo slug is half redirected (low, S) NEW.** `/aa-tripplanner/privacy` and `/terms` redirect to AA's pages,
   but `/aa-tripplanner` and `/aa-tripplanner/plan` render a **second copy of the demo planner** with an agency-style
   bar "Adventure Asia TripPlanner demo" (text, no logo) instead of the AA bar of `/plan`
   (c9-demo-slug-plan-header-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c9-demo-slug-plan-header-1440-light.webp`)). Two looks
   for one product. The agency bar is chosen by `page.tsx` passing `agency` for any served slug, while the legal links
   in that bar fall back to AA's pages for the demo (`components/Header.tsx:97-98`).

Redesign idea: 308 every `/aa-tripplanner/**` path to its AA equivalent (`/plan`, `/plan/shared`, `/privacy`,
`/terms`, `/tours/…`), so the demo has one URL set and one look.

### C10. `app/[tenant]/error.tsx` (code review only) (score 3.0)

Evidence: code (`app/[tenant]/error.tsx:1-24`); not reproducible without breaking the browse Lambda. Rendered with the
TripPlanner `ErrorState` (`ui/States.tsx:20-26`), so it looks like the 404 card with the danger hairline.

What works: a retryable error, never a false 404 (`app/[tenant]/layout.tsx:37-39`); "Try again" reloads (no cached
failure); the error digest as a reference, never the message (AA-1111); kit `Button`, `ButtonLink`, `ErrorState`.

Top issues:
1. **"Home" goes to Adventure Asia (medium, S) NEW.** The secondary action is `href="/"` (`error.tsx:19`). On the
   shared host that is AA's home page, so an agency's traveller is sent to Adventure Asia's site when the agency lookup
   fails. On an agency's own domain `/` is rewritten to the planner (`proxy.ts:76`), which is the page that just
   failed. Remove "Home", or send it to `/{slug}/plan` read from the path (as `TenantNotFound` does).
2. **No heading, no agency bar (low, S).** Title is a `<p>` (C8-2). The bar cannot use the agency's name (the lookup
   failed), but a neutral bar with the slug's planner link would keep the page from looking broken.
3. **No automatic retry (low, S).** A transient Lambda failure needs a click; one silent retry after 2-3 s with a
   visible "Trying again…" would recover most cases.

Redesign idea: a neutral full-page error (no AA marks, no agency marks) with an `h1`, "Try again" as the primary
action with one automatic retry, the reference code in small print, and no link off the agency's site.

## What works (keep it)

- **Word-level brand separation holds:** 0 "Adventure Asia" in the text and HTML of every agency page; agency name in
  the title template, description and `og:site_name` (`lib/brand.ts tenantMetadata`); agency legal pages; no AA price
  or account link.
- **Brand-token derivation with contrast checks** (`lib/tenantBrand.ts`): every derived pair on the teal tenant passes
  4.5:1 in light and dark, including the band accent. The follow-up at `lib/tenantBrand.ts:135-136` (move the
  derivation into the kit core brand layer so every app gets it) is the right next step and should carry X-2's
  neutral default.
- **Honest states:** a real 404 vs a retryable lookup error, never confused; draft legal pages that say so.
- **Lead form substance:** consent and marketing are separate opt-ins, the agency is named as the receiver, the planner
  keeps no copy, USD-only bands, phone optional.
- **Privacy by design on share links:** ids only, in the fragment, nothing stored.

## Not done in this batch

- No real lead was sent; the lead form was reached with an in-browser synthetic trip, so the server answers
  (`leadResultMessage` for 200 / 4xx / 429) were read in code only.
- The agency from-price and the "Powered by" badge were not seen live (no Dev agency has either on).
- An agency's own domain (proxy rewrite, `lib/tenantHost.ts`) was not tested: no served agency domain exists on Dev.
- The tenant error state (C10) was reviewed from code; forcing it would need the browse Lambda to fail.
- A Vietnamese-locale agency was not available; the `lang` attribute (`app/[tenant]/layout.tsx:40-44`) and the
  hard-coded English strings of the share and tour pages (batch B B5-4, and `tours/[tour]/page.tsx` "Make it yours",
  "Highlights", "The itinerary") were not seen in Vietnamese.
- Real phone browsers were not tested; headless Chromium only.
