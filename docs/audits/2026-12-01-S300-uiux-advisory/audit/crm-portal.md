# UI/UX audit: AA-Partner CRM web + Content studio (S300, 01/12/2026)

Read-only advisory lane. Agent: Claude Code. Nothing was saved, approved, published or created.

## Method

- **Live app:** `https://portal.lumiguides.it.com` (CRM web + Content studio, one Next.js app in `apps/AA-Partner/web`).
  Code read from `origin/main` `21371d1f` (#427), exported read-only to a scratch folder; the local checkout is older
  (`af2f652c`), so every `file:line` below is from `origin/main`.
- **Identities** (sessions from `tools/uat/lib/signin.cjs`, saved states still valid; no password or code read):
  - CRM: `crm-rehearsal` = E2E owner of the synthetic agency "E2E Pilot Rehearsal Travel".
  - Studio: `studio` = the E2E studio user of the synthetic agency "Atlas & Hearth" (owner today, see S299 O2).
  - **Not checked:** `crm-staff` (the AA staff console `/staff`): its sign-in needs an e-mail code read through
    AWS, and the AWS MFA session had expired (`aws sts get-caller-identity` asked for a code). `studio-rehearsal` also
    needed AWS to refresh, so the studio was checked with the `studio` identity only.
- **Browser:** headless Chromium (Playwright 1.59.1 from `tools/uat`), one browser, closed at the end; `free -h` showed
  5.8 GiB available before launch. GET/HEAD/OPTIONS only (every other request aborted). E-mail addresses and 12-digit
  numbers replaced in the page text before each shot.
- **Matrix:** 12 CRM pages + 7 studio pages × {1440 light, 1440 dark, 390 light} = 57 page loads.
  CRM: `/home`, search palette (click), `/clients`, a client profile, `/pipeline`, a trip, a proposal (builder),
  `/aa-tariff`, `/services`, `/inbox`, `/settings`, `/plan-ended`. Studio: `/portal/dashboard`, `/portal/content`
  (pieces), `/portal/tours` (Marketplace = tour search), `/portal/aa-prices`, `/portal/brand`, `/portal/create`
  (lands on Social posts), `/portal/account/settings`.
- **Measured per page** (in-page script): text contrast (WCAG formula, alpha blended over the nearest opaque
  background; gradient backgrounds give false positives, which were checked by eye and dropped), distinct font sizes,
  unnamed controls, targets under 24 px at 390, `h1` count, horizontal overflow, the first 6 Tab stops and their focus
  ring, DOMContentLoaded and network-idle times. Raw records:
  scratch `results.json` (not committed; numbers quoted below).
- **Shots kept** (13, compressed with `tools/docs/compress_images.py`, all under 170 KiB):
  `docs/audits/2026-12-01-S300-uiux-advisory/shots/crm-portal/`.
- **Known items not repeated** (already in `docs/audits/2026-11-30-S299-session/ui/README.md`): AA prices Tour column
  width (F2, fixed #420), hidden Season / discount columns (O4), "open again" wording on `/plan-ended` (O7, fixed #427),
  studio E2E identity drift (O2). Issue references inside synthetic tour titles ("SYNTHETIC S300 AA-1181 …") are
  test data, as in S297 F2.

## What works (keep it)

- **Stable.** 0 console errors, 0 failing requests, 0 px horizontal overflow on all 57 loads (390 px included).
- **Colour discipline is enforced.** The kit ESLint `inline` preset runs at `error` and
  `web/eslint-suppressions.json` is empty (`[]`): no hard-coded colour in page code (1 hex literal in all non-kit TSX).
- **Shared frame.** Both shells sit on the kit `ShellFrame` (`web/app/_kit/local/CrmShell.tsx:295`,
  `web/app/_kit/local/studio/PortalShell.tsx:67`); 32 files use the kit `DataTable`, 35 the kit `EmptyState`.
- **Every control has an accessible name** (0 unnamed controls on all pages) and every Tab stop shows a ring.
- **Good empty states and explanations**: "No trips in this stage", privacy notes on Clients ("each view is logged"),
  the date field that echoes what it understood ("Read as: 20 Dec 2026", `web/components/DateInput.tsx:3`).
- **Phone layouts are real layouts**, not shrunk desktops: KPI tiles in two columns, cards for tables, a studio bottom
  bar (`shots/crm-portal/crm-home-390-light.png`, `studio-tours-390-light.png`).

## Scores (1 = poor, 5 = excellent)

| Heuristic | Score | Why |
|---|---|---|
| Visual hierarchy | 3 | Clear H1 + subtitle + KPI tiles; but the trip page is one 5,150 px column of ~20 equal cards, pipeline cards carry 5–8 equal-weight chips, Social posts repeats a solid primary button on every row |
| Consistency with the kit | 3 | Colours locked by lint; but the CRM and studio chrome differ (brand, top bar, account, mobile nav, title), 1,873 raw `fontSize` numbers, three date-entry patterns, kit `RADIUS` ≠ CSS radius tokens |
| Density / scannability | 2 | Chip overload on pipeline cards, a 3-month trend written as text, a single-column settings list, filter walls on phone |
| Navigation / IA | 3 | Role-aware sections and search; but 21 sections behind folded groups, the main CRM pages hidden on Home, duplicate icons, "Bookings" vs "Bookings with AA" |
| Forms and validation | 3 | Good date echo and privacy hints; five separate Save buttons in one proposal, past due dates accepted silently, native file and date inputs mixed with kit fields |
| Tables | 3 | Studio Content table is strong (Columns, CSV, row actions); Clients is a bare list (no headers, sort, count) |
| Empty / loading / error states | 3 | Kit empty states used widely; but no `loading.tsx` or `error.tsx` anywhere in the app with 50 `force-dynamic` CRM pages |
| Accessibility | 2 | Gold text at 2.3–2.5:1 in 31 places, a gold focus ring at 2.3:1, 9.5–10 px nav labels at 3.2:1, no skip link, one static document title for every page, pages without an H1 |
| Responsiveness | 4 | No overflow anywhere; phone cards and drawers; studio filter wall and sub-24 px targets |
| Copy clarity | 3 | Plain, helpful subtitles; raw UUIDs on the trip page, developer terms (API calls, RPM, SEO research, ISO codes), a stale settings intro, all-caps CTAs |
| Performance feel | 3 | DOMContentLoaded median 1.0 s (CRM) / 0.5 s (studio) but network idle median 3.9 s / 3.2 s, max 7.3 s, with no instant route feedback |

## Findings (most impact first)

### F1. Gold accent used as text and focus colour fails contrast (high impact, S effort)

- **Evidence:** measured 2.31–2.50:1 on white for "Open builder", "← Back to the trip", "Edit the library", "AI
  assistant settings" (trip and proposal pages, 1440 light and 390 light). The colour is `--aa-accent #DB9628`
  (`web/app/_kit/core/tokens.css:31`); page code sets `color: K.accent` on text in **31** places, e.g.
  `web/components/proposals/ProposalPanel.tsx:337`. The global focus ring is the same colour,
  `:focus-visible { outline: 2px solid var(--aa-accent) }` (`web/app/globals.css:25`), about 2.3:1 on the white card.
  The kit already has a compliant text tone, `--aa-accent-deep #875D12` at 5.83:1 (`tokens.css:32`).
- **Principle:** text needs 4.5:1 ([WCAG 2.2 SC 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html));
  a focus indicator is a non-text UI part and needs 3:1 ([SC 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)).
- **Fix (in the CIS canonical kit, then `tools/kit/kit-sync.sh`):** a kit `TextLink` that always uses `accentDeep`
  (light) / `accentDeep` dark value; an `aa-kit` lint rule refusing `color: K.accent` on text; focus ring as a two-tone
  ring (`outline: 2px solid var(--aa-ink)` + `box-shadow: 0 0 0 4px var(--aa-accent)`), the pattern most design
  systems use so it reads on both gold and white.

### F2. No route-level loading or error boundary in the whole app (high impact, S effort)

- **Evidence:** `find web/app -name loading.tsx` and `-name error.tsx` return nothing; 50 CRM files set
  `export const dynamic = "force-dynamic"` (e.g. `web/app/(crm)/clients/page.tsx:22`). Measured network idle: CRM
  median 3.9 s, max 7.3 s (home with the search palette); studio median 3.2 s, max 5.7 s. Between a nav click and the
  server answer the user sees the old page with no feedback.
- **Principle:** Next.js App Router shows `loading.tsx` instantly while a dynamic segment renders
  ([Next.js loading.js](https://nextjs.org/docs/app/api-reference/file-conventions/loading)) and isolates crashes with
  `error.tsx` ([Next.js error.js](https://nextjs.org/docs/app/api-reference/file-conventions/error)).
- **Fix:** one `loading.tsx` per route group (`(crm)`, `(studio)/portal`, `staff`) rendering the kit
  `TableSkeleton` / page-header skeleton, and one `error.tsx` per group rendering the kit `ErrorState` with "Try again"
  (`reset()`) and a support reference. Build it once in the kit as `RouteLoading` / `RouteError` so CIS and Booking get
  the same.

### F3. The trip workspace is a 5,150 px single column of ~20 cards (high impact, M–L effort)

- **Evidence:** `shots/crm-portal/crm-trip-1440-light.png` (20 `h2` sections; 7,037 px tall at 390). Order: traveller
  info, trip, travellers, tasks, notes, inquiry answers, documents, activity, AI draft, tags, automations, proposal,
  invoices, money, AA ground operations, travel, signed documents, bookings, **messages**, WhatsApp/SMS. Messages, the
  most frequent agent action, sit at the very bottom; "Delete trip" sits beside the primary "Move to Qualifying".
- **Principle (market):** CRM record pages split into a properties sidebar, a middle column with tabs (Overview /
  Activities timeline) and an associations sidebar
  ([HubSpot: work with records](https://knowledge.hubspot.com/records/work-with-records)).
- **Fix:** a kit `RecordLayout` (left: key facts + stage + owner; centre: tabs Overview · Conversation · Proposal ·
  Money · Travel · Documents; right: travellers, tasks, tags). Move Delete into a "More" row menu (kit `RowMenu`) with
  a confirm. Same layout later for the client profile (1,570 px today) and Booking records.

### F4. Two different chromes inside one app (medium-high impact, M effort)

- **Evidence:** CRM `shots/crm-portal/crm-home-1440-light.png` vs studio `studio-dashboard-1440-light.png`:
  brand block "AA Partner" vs "Adventure Asia · PARTNER PORTAL"; CRM top bar = wide search box + locale select +
  bell + theme + sign-out icon; studio = breadcrumb + search with "Ctrl K" hint + preview + bell + avatar menu; phone:
  CRM hamburger drawer only, studio bottom tab bar. Document titles differ: CRM "Adventure Asia Partner"
  (`web/app/layout.tsx:23`), studio "Adventure Asia — Partner Portal" (`web/app/_kit/local/studio/studio.messages.ts:10`).
  Two shells: `web/app/_kit/local/CrmShell.tsx` (357 lines) and `web/app/_kit/local/studio/*` (~1,650 lines).
- **Principle:** consistency and standards ([NN/g 10 heuristics, #4](https://www.nngroup.com/articles/ten-usability-heuristics/)); the
  standing rule "cross-cutting features built once in the kit".
- **Fix:** one agency chrome on `ShellFrame`: one brand mark and product name ("Adventure Asia Partner"), one top bar
  (breadcrumb + ⌘K search + notifications + account menu holding language, theme, sign out), the studio's bottom bar
  pattern for phone in both areas (Home · Pipeline · Inbox · Content · More). Keep one `NavGroup` tree with CRM and
  Content as sibling groups.

### F5. Page titles, headings and skip link (medium impact, S effort)

- **Evidence:** every CRM page has the same `<title>` "Adventure Asia Partner"; only 12 of 110 page/layout files
  export metadata (`grep generateMetadata|export const metadata`). No `h1` on the proposal builder, studio Brand
  Identity, and `/plan-ended` (open state; the locked state has one at `web/app/plan-ended/page.tsx:151`). No skip link:
  the first Tab stops are the sidebar items on every page (focus log: Home → CRM → Money → …).
- **Principle:** [SC 2.4.2 Page Titled](https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html),
  [SC 2.4.1 Bypass Blocks](https://www.w3.org/WAI/WCAG22/Understanding/bypass-blocks.html),
  [SC 2.4.6 Headings and Labels](https://www.w3.org/WAI/WCAG22/Understanding/headings-and-labels.html).
- **Fix:** `ShellFrame` renders a "Skip to content" link to its `<main>`; the kit `PageHeader`/`PageTitle` sets
  `document.title = "<Page> · <Agency> · Adventure Asia Partner"` and always renders the `h1` (so pages cannot forget).
  Many tabs open at once in a CRM; titles also fix browser history and tab switching.

### F6. Type and spacing scales exist but are not used (medium impact, M effort, mechanical)

- **Evidence:** the kit defines `--aa-text-*` and `--aa-space-1…10` (`web/app/_kit/core/tokens.css:279-295`) but the
  JS token object exposes neither, and page code holds **1,873** numeric `fontSize` values in **15+** sizes
  (13 ×670, 12.5 ×454, 12 ×245, 13.5 ×177, 14 ×110, 11 ×76, 11.5 ×74, 10.5, 10, 9.5 …) and **3,278** numeric
  padding/margin/gap values; 0 uses of a type or space variable. Measured: 8–12 distinct font sizes per page; the
  studio nav group labels are 9.5 px, the CRM ones 10 px (both 3.21:1 in light). `RADIUS = { sm: 6, md: 8, lg: 12 }`
  (`web/app/_kit/core/tokens.ts:134`) disagrees with `--aa-radius-md: 12px; --aa-radius-lg: 16px`
  (`tokens.css:289-290`).
- **Principle (market):** mature systems ship composite type tokens (`font.heading.*`, `font.body.*`) on a fixed
  scale with 12 px as the smallest size ([Atlassian typography](https://atlassian.design/foundations/typography),
  [Atlassian design tokens](https://atlassian.design/tokens/design-tokens)).
- **Fix (kit first):** add `TYPE` (caption 12, small 13, body 14, lead 16, h3 18, h2 22, h1 28) and `SPACE` mapped to
  the CSS variables in `tokens.ts`, align `RADIUS` with the CSS tokens, add an `aa-kit/no-raw-font-size` lint rule in
  bulk-suppression mode (the file may only shrink, as with colours), then codemod the 12.5 / 13.5 / 11.5 / 10.5 half
  sizes to the nearest step. Raise the 9.5–10 px labels to 12 px.

### F7. Pipeline cards are chip walls; the board shows no money (medium impact, M effort)

- **Evidence:** `shots/crm-portal/crm-pipeline-1440-dark.png`: each card carries 5–8 all-caps chips (ME, REPLY
  OVERDUE, QUIET 16 D, PLANNING 0 %, AA MULTI-DAY TOUR, CULTURE AND HERITAGE, LOCAL LIFE, WATER ACTIVITIES, +1), so a
  column shows 3 cards at 1440 px. No trip value on a card and no total per column. Code: up to 12 `Badge`s per card
  (`web/components/pipeline/BoardView.tsx:363-413`); the kit `Badge` forces `textTransform: "uppercase"` with letter
  spacing (`web/app/_kit/core/primitives.tsx:125-126`), so agency tag names are upper-cased too.
- **Principle (market):** pipeline boards show the deal value and the stage total
  ([Pipedrive: total value by stage](https://support.pipedrive.com/en/article/how-can-i-see-the-total-value-of-my-deals-by-stage-or-pipeline));
  all-caps lowers legibility in longer labels ([NN/g glanceable fonts](https://www.nngroup.com/articles/glanceable-fonts/),
  [Stanford accessibility: all caps](https://uit.stanford.edu/accessibility/learn-about/typography/all-caps)).
- **Fix:** card = title, client, date, value (USD), one status chip (the most urgent: overdue > waiting on > quiet),
  owner avatar; tags as a "+3 tags" count with a tooltip. Column header: count + sum in USD. Kit `Badge`: sentence case
  by default (`caps` opt-in for 1–2 word system states only).

### F8. Raw IDs and developer terms in user copy (medium impact, S effort)

- **Evidence:** trip page Tags: "From the AA tour cbfc127e-28bb-413a-9eca-1e39015aa275" ×4 (message
  `"tag.reason.aa_tour": "From the AA tour {tour}"`, `web/lib/i18nTags.ts:99`, filled with the id); the inquiry note
  shows "(cal1d7500-…)" and "(sv:7e2d6d62-…)". Studio dashboard: "API Calls", "Rate limit", "300 RPM"
  (`web/app/(studio)/portal/_components/dashboard.messages.ts:22-24`) for travel agents. Social posts warning:
  "configured markets (AE, SA, SG, HK) aren't supported for SEO research" (`shots/crm-portal/studio-create-1440-light.png`).
  Settings intro: "Team, channels, payments, forms, AI, data and privacy arrive with the next cards."
  (`web/lib/i18n.ts:346`), stale now that all those cards exist.
- **Principle:** match between the system and the real world
  ([NN/g heuristic #2](https://www.nngroup.com/articles/ten-usability-heuristics/)).
- **Fix:** resolve the tour title in the tag reason (fallback "an AA tour"); strip `(sv:…)` / `(cal…)` tokens from
  the rendered inquiry text; studio usage as "Rewrites this month" and hide API/RPM unless the agency has API keys;
  country names instead of ISO codes; rewrite the settings intro ("Everything about your agency account, grouped").
  A CI copy check (like `check-kit-copy.mjs`) can refuse UUID-shaped strings in rendered message templates.

### F9. Navigation: hidden main pages, duplicate icons, ambiguous names (medium impact, S effort)

- **Evidence:** on `/home` all groups are folded, so Pipeline, Clients and Inbox are not visible
  (`shots/crm-portal/crm-home-1440-light.png`; rule in `web/app/_kit/local/CrmShell.tsx:7-9`). 21 sections
  (`web/lib/nav.ts:46-69`); icons reused: `plane` ×3 (Travelling now, Departures, Services), `users` ×2 (Clients,
  Partners), `ticket` ×2 (Bookings, Bookings with AA), `book` ×2 (AA prices, Library). "Bookings" vs "Bookings with AA"
  sit next to each other in Money. Settings is 14 single-link cards in one 620 px column with the right half of the
  screen empty (`shots/crm-portal/crm-settings-1440-light.png`).
- **Principle:** recognition rather than recall ([NN/g heuristic #6](https://www.nngroup.com/articles/ten-usability-heuristics/)).
- **Fix:** keep the CRM group open by default (fold only Money / Grow / Apps), or pin the 4 daily items
  (Pipeline, Inbox, Clients, Tasks) above the groups; one icon per section; rename "Bookings" → "Client bookings" and
  "Bookings with AA" → "AA bookings"; settings as a 2–3 column grid of icon cards or a left sub-nav with search.

### F10. Forms: fragmented saves, three date patterns, silent past dates (medium impact, M effort)

- **Evidence:** the proposal builder has five independent saves ("Save", "Save rooms", "Save discount", "Save
  schedule", "Save lines") plus "Publish v1" (`shots/crm-portal/crm-proposal-1440-light.png`); the person has to remember which card holds
  unsaved edits (whether saving one card drops another card's edits was not tested: no writes). Date entry: native `type="date"` (17 uses, e.g. trip start /
  end shows "mm/dd/yyyy" while the agency setting is EN (AU)), the CRM's own `DateInput` (22 uses, DD/MM/YYYY +
  "Read as"), ISO text "2026-12-20" with "Read as" in the payment schedule; the kit `DateField` is used 0 times outside
  the kit. The schedule shows instalment due **21 Oct 2026** and balance **20 Nov 2026** (both before today, 1 Dec)
  with no warning. Native unstyled file input ("Choose File") in Documents.
- **Principle:** one way to enter dates, typed entry always possible
  ([GOV.UK: ask users for dates](https://design-system.service.gov.uk/patterns/dates)); error prevention
  ([NN/g heuristic #5](https://www.nngroup.com/articles/ten-usability-heuristics/)).
- **Fix:** promote the CRM `DateInput` behaviour (locale order + spelled-out echo) into the kit `DateField` and use it
  everywhere (lint `type="date"` in page code); one sticky "Save changes" bar per builder with a dirty indicator and
  leave-page guard; inline warning "Due date is in the past" (threshold days editable in admin settings); kit
  `FileDrop` replacing the native input.

### F11. Lists: Clients is not a table; primary action inverted (medium impact, S effort)

- **Evidence:** `shots/crm-portal/crm-clients-1440-light.png`: rows are a bare `<ul>` (`web/app/(crm)/clients/page.tsx:133`),
  no column headers, sort, count or bulk select; four identical "Rehearsal Traveller" rows with nothing to tell them
  apart; "Search" is the solid primary (`page.tsx:74`) while "+ New client" is a small secondary pill under the
  filters (`web/components/clients/NewClientForm.tsx:36`); "Duplicate clients" is a link styled as a filter chip
  (`page.tsx:96`) in the same row as the Active/Archived and Everyone/Only mine chips.
- **Fix:** kit `DataTable` with columns Name · Trips · Last trip · Source · Added (names-only privacy kept), a row
  count, "New client" as the page-header primary, filters as labelled segmented controls (Status · Owner · Tag), the
  duplicates link as a notice ("3 possible duplicates → Review").

### F12. Studio: one primary per row, all-caps CTAs, filter walls on phone (medium impact, S–M effort)

- **Evidence:** Social posts: every topic row has a solid gold "Pick to write" (`SlateTab.tsx:626-628`, `variant="primary"`)
  → 30+ primaries on one screen; "UPDATE TOPICS" and "PUBLISH" in caps (41 `textTransform: "uppercase"` in studio /
  portal code) while CRM buttons are sentence case. Phone: My Content shows 8 filter controls (search, 5 selects, two
  native date fields) before the first item (`shots/crm-portal/studio-content-390-light.png`); Marketplace 6 controls
  (`studio-tours-390-light.png`). Studio nav group headers measured 236 × 20 px at 390 (below the 24 px minimum).
- **Principle:** on phones, filters belong in their own sheet behind one "Filters" button with an applied-filter
  summary ([Baymard: e-commerce filter UI](https://baymard.com/blog/ecommerce-filter-ui),
  [Baymard: applied filters](https://baymard.com/blog/how-to-design-applied-filters));
  [SC 2.5.8 Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).
- **Fix:** rows use a secondary/ghost "Write" with the primary saved for the page action; kit `Button` sentence case
  only; kit `FilterBar` gets a phone mode (search + "Filters (n)" button → bottom sheet + chips of applied filters),
  used by My Content, Marketplace and every CRM list; nav group headers 40 px tall on touch.

### F13. KPI tiles say trends in words (low–medium impact, S effort)

- **Evidence:** CRM Home "Last 3 months: 0.00 USD → 2,550.00 USD → 0.00 USD", "— → 14.3% → —"
  (`shots/crm-portal/crm-home-1440-light.png`); KPIs print cents ("2,381.16 USD").
- **Fix:** kit `KpiTile` with a sparkline + delta vs previous period, whole dollars in tiles (cents in tables);
  the CIS admin and Booking dashboards get it for free.

## Not checked

- AA staff console (`/staff`, `crm-staff`): AWS MFA expired, no e-mail code could be read.
- Viewer / agent / assistant roles; Vietnamese UI; write flows (forms were not submitted); the search palette open
  state (the click on the search box did not open a visible palette under the GET-only guard; no conclusion drawn).
- Keyboard traps inside drawers and dialogs (only the first 6 Tab stops per page were logged).
