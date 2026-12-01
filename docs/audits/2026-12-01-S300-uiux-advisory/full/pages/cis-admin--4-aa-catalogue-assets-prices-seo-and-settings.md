---
id: OPS-08-s300-uiux-full-cis-admin-4-catalogue-assets
title: "S300 full UI/UX audit: AA-CIS admin, batch 4 (AA Catalogue: assets, prices, SEO, settings)"
description: "Page-by-page audit of ten AA Catalogue pages of the AA-CIS admin (places, place cards, photos, facts, reference prices, supply copy list and detail, AA content, SEO Intelligence, catalogue settings)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-cis-admin, OPS-08-s300-uiux-advisory]
---

# AA-CIS admin, batch 4: AA Catalogue — assets, prices, SEO and settings (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://aa-cis.lumiguides.it.com`, 01/12/2026 about 09:10-09:45 (UTC+7), signed in as the Dev-only
  E2E owner `e2e-owner@` (root ADR 0006a A10h: built-in `admin`, not read-only), because `/admin/places` is
  admin-only. Sign-in code read from `inbound-admin/` under the MFA admin profile, never printed. One browser at a
  time; session state kept only in the scratchpad (chmod 600), the shared state files were not touched.
- **No writes.** Only navigation, tab clicks and opening a row's drawer (Facts, AA content). No Save, Accept, Verify,
  Reject, Sync, Build, Run, Preview, Import or Apply was pressed; no modal was confirmed. Not opened: the Excel import
  and "Read source texts" modals (Reference prices), the place-card Facts drawer, the duplicate-merge confirm.
- **Captures:** 10 routes, 1440 light (plus tabs: Places › Content validity and Merges, Photos › Gallery and Folders,
  SEO › Keywords, Gaps, Research, Settings › AA house style and SEO config, Facts and AA content drawers), 390 light
  for 9 routes, dark for Reference prices and Photos › Gallery: 33 captures. The admin scrolls inside
  `main.aa-admin-main`, so the viewport was grown to the scroller's height before each full capture (capped at
  7,000 px). axe-core 4.11 (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`, `best-practice`) on 24 of them.
  Compact results: [cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.axe.json](cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.axe.json).
  Key shots: `../shots/cis-admin/b4-*.webp` (19 files, 1.2 MiB).
- **Sample records:** Supply copy detail = first list row `0a6dd186…` ("SYNTHETIC S290 English guide (not real)",
  the list holds 21 rows, all synthetic Dev data); AA content drawer = first row (`campaign-newsletter-intro`);
  Facts drawer = the only fact (`fact_visa_sea01`).
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (`git archive` into the scratchpad; the local checkout is 20 commits
  behind and untouched). Paths below are relative to `apps/AA-CIS-App/frontend/`.
- **Builds on** the first pass ([../../audit/cis-admin.md](../../audit/cis-admin.md), #1-#20) and the README plan
  ([../../README.md](../../README.md) §5). Already filed, tagged and not argued again: **[AA-1199]** kit accessibility
  quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** issue ids in the UI and copy (Q9, Q10), **[AA-1201]** type and
  spacing tokens, lint, axe and Web Vitals in CI (M1, M15). Items in the README but not filed carry their README
  number (Q12, M3, M11, L4, first pass #12).
- **Caveat:** Japanese text in a place card ("六本木ヒルズ") renders as empty boxes in the capture
  (b4-place-cards-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-place-cards-1440-light.webp`)). The headless Chromium on this WSL
  host has no CJK font, so this is not claimed as a product defect; check once on a staff laptop (Poppins has no CJK
  glyphs, so the system fallback decides).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page at 1440 (light and dark) | `color-contrast` serious, 7-9 nodes = sidebar group titles 9.5 px `#6E7681` on `#1F2933` 3.21:1; `target-size` serious, 1 node = a sidebar group toggle 22.3 px high **[AA-1199 Q4]** |
| Photos (Overview, Gallery; 1440 and 390, light and dark) | **`select-name` critical, 1-2 nodes**: the header country `<select>` and the Gallery status `<select>` have no name (new, P-3) |
| Photos Overview (1440, 390) | `link-in-text-block` serious 1: "job c2efdba9" link `#875D12` in body text `#33363D`, 2.07:1 against the text, no underline (new, P-3) |
| AA content drawer | **`aria-required-children` critical 2**: the Write / Preview switch is `role="tablist"` holding plain buttons (both locale panels); `heading-order` moderate 1: `h3` "English" right under the drawer title (new, A-2) |
| Catalogue settings › SEO config | **`label` critical 1**: the target-market `<textarea>` has no label (new, S-2) |
| Place cards, SEO Overview, SEO Research | `empty-table-header` minor 1: the actions / bar column `<th>` is empty (kit DataTable, new, X-6) |
| Every page at 390 | none, except the Photos nodes above (the sidebar is off-canvas) |

Every tab is titled "AA-CIS" **[AA-1199 Q6]**; the Google Fonts CSP error is in the console of every capture
**[AA-1199 Q15]**. Rendered font sizes on these pages include 10, 10.5, 11.5, 12.5 and 13.5 px; Reference prices
alone has 1,672 text nodes at 12.5 px **[AA-1201]**. Focus on kit controls is a border-colour change only
(`_kit/core/FormControls.tsx:55`), and Catalogue settings sets `outline: "none"` inline on its keyword input and
textarea (`admin/settings/page.tsx:244`, `:263`) **[AA-1199 Q5]**, new evidence.

Horizontal overflow at 390: **Reference prices only**, the row editor is 59 px wider than the screen inside
`main` (scroll width 449 px for 390 px, `.axe.json` `reference-prices@390-light`; R-2).

## Batch-wide findings (new evidence)

These repeat on several pages of the batch, so they are fixed once (kit or shared lib, ADR 0016), not per page.

### X-1. Raw codes and enum values are the visible text (high, S; extends [AA-1200 Q9/Q10])
- Place cards: the status badge reads "AUTO_CHECKED" because the English catalog maps the code to itself
  (`admin/places/cards/messages.ts:14` `auto_checked: "auto_checked"`); every fact ends in its kind code
  "(what_it_is)", "(setting)", "(history)" (`admin/places/cards/page.tsx:182`; 41 "what_it_is" on one page,
  b4-place-cards (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-place-cards-1440-light.webp`)).
- Places › Content validity: reason badges "LINEAR_WITHOUT_SHAPE", "POSSIBLE_DUPLICATE" (`admin/places/page.tsx:167`
  renders `row.original.reason`), the Detail column prints matcher internals "other/both_bare/shared_object",
  "contain_extra/bare_natural/cap:name:contain_extra/cap:geocode_fallback", the reason filter lists 12 snake-case
  codes, the gate tile lists "near_duplicate, linear_feature, area_feature, linear_without_shape" and a KPI hint reads
  "geo.tour_build" (`page.tsx:219`) (b4-places-validity (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-places-validity-1440-light.webp`)).
  A fix preview prints `JSON.stringify(before) → JSON.stringify(after)` (`page.tsx:279`).
- Places › Merges: "DRY_RUN" mode badges, country slugs in lower case ("bangladesh", "hong kong"), one mono line of
  counters per country (b4-places-merges (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-places-merges-1440-light.webp`)).
- Supply copy detail: "Booking id a6174251-…" in the subtitle, the Booking facts as `country_code`,
  `destination_id` (a UUID), `max_group_size`, `working_title`, and the change view is a raw unified diff
  "--- (none) +++ v1 @@ -0,0 +1,6 @@" (b4-supply-detail (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-supply-detail-1440-light.webp`);
  `admin/supply-content/SupplyContentDetail.tsx:383`, `:428`).
- Catalogue settings: pipeline flow chips "llm_judge", "flag_fix", "brand_audit", a SQL expression
  "lower(trim(src_name)) + lower(trim(provider))", "per-tour country from raw_tours"
  (b4-settings-pipeline (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-settings-pipeline-1440-light.webp`),
  b4-settings-seo (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-settings-seo-1440-light.webp`)).
- SEO Research: job kinds "segment_research" (9 times), "tour_paa_backfill", "Next decision: enqueue (refresh)"
  (b4-seo-research (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-seo-research-1440-light.webp`)).
- Do: one kit label map for enums (`labelOf(domain, code)`, English and Vietnamese, unknown code shown in mono as a
  fallback) and a `check-kit-copy.mjs` rule that a catalog value may not equal its key in snake case. Codes stay
  available behind a "Show keys" toggle or a tooltip for engineers.

### X-2. Tours are picked by pasting a UUID (high, M)
- Place cards: "Build cards for tour" needs a `tour_id (uuid)` typed into a free input and is disabled until it
  matches `/^[0-9a-f-]{36}$/` (`admin/places/cards/page.tsx:213-214`,
  b4-place-cards-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-place-cards-390-light.webp`)).
- AA content: "Tours (optional)" is a mono textarea, hint "One CIS tour id per line"
  (`admin/aa-content/AaContentEditor.tsx:345-351`, `messages.ts:80`).
- The kit has no picker (`_kit/core/` holds no combobox; `grep -i combobox|picker` 0 hits). Staff read tour names
  everywhere else; a UUID can only come from another tab's URL.
- Do: kit `EntityPicker` (async combobox: type a name, see name + country + days, keyboard and screen-reader
  support per the WAI-ARIA combobox pattern, https://www.w3.org/WAI/ARIA/apg/patterns/combobox/ ), first for tours,
  then places and tenants; multi-select chips for AA content. Not filed.

### X-3. A failed first load shows an endless loader; long jobs show only text (high, S; related to [AA-1199 Q8])
- Places: when `/api/admin/places/coverage` fails, the loader sets `error` and returns (`admin/places/page.tsx:118`),
  but the render returns `LoadingScreen` while `coverage` is null (`:185`), so the error banner is never drawn and the
  spinner turns forever. Photos has the same shape (`admin/photos/page.tsx:188` then `:283`). Read from code, not
  forced live (forcing a 500 would need a write or a broken API).
- Errors that do show are hand-styled red `Section`s with "Dismiss" and no Retry (`places/page.tsx:200-205`,
  `photos/page.tsx:284-289`); Supply copy detail shows a red card with no Retry and loads as a text card "…"
  (`SupplyContentDetail.tsx:116-130`). The kit `ErrorState` (with `onRetry`) is used on SEO Intelligence and AA content
  only (0 uses in places, photos, facts, reference prices, supply copy).
- Places › Content validity took **29.6 s** to render live (`.axe.json` `validity_report_ms`), with only "Running
  the validity report…" on screen. NN/g: > 10 s needs a progress indicator and a way out
  (https://www.nngroup.com/articles/response-times-3-important-limits/ ).
- Do: page loaders go through one kit hook (`usePageData` or react-query) whose states map to `LoadingScreen` /
  `ErrorState onRetry` / content, so a page cannot drop the error; long reports show elapsed time, the last
  run's numbers while the new one runs, and Cancel. AA-1199 Q8 covers route-level `loading.tsx` / `error.tsx`, not
  this data-level bug.

### X-4. Tabs do not survive a reload or a shared link on Places and Photos (medium, S; README L4)
- `useState("coverage")` (`admin/places/page.tsx:104`) and `useState("overview")` (`admin/photos/page.tsx:162`):
  the URL never changes, so Back, reload and a link from My work land on the first tab. SEO Intelligence
  (`?tab=keywords|questions|gaps|research`, `seo-intelligence/page.tsx:92-96`) and Catalogue settings (`?tab=`)
  already deep-link.
- Do: kit `Tabs` takes `urlParam="tab"` and syncs it (replaceState), so every page gets it the same way.

### X-5. Three names for one page; crumbs from an old IA (medium, S; first pass #12)
- Sidebar and Topbar "Supply copy" (`lib/adminIa.ts:100`), h1 "Supply content", in-page crumb "CIS Content /
  Assets / Supply content" (`admin/supply-content/messages.ts:10-12`)
  (b4-supply-content (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-supply-content-1440-light.webp`)). AA content: sidebar "AA content",
  h1 "AA content (CRM)", crumb "CIS Content / Assets". Facts and Reference prices also print a second crumb row
  under the Topbar (b4-reference-prices (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-reference-prices-1440-light.webp`)). "CIS Content" and
  "Assets" are not nav groups (the group is "AA Catalogue").
- Do: the README crumb rule (one crumb from `adminIa`, h1 = nav label); a unit test that each page's h1 key equals
  its `adminIa` label.

### X-6. Native dialogs and small kit gaps (medium, S; README M11, Q12)
- `window.confirm` in this batch: Places fix apply (`places/page.tsx:291`, new), Lines (`LinesTab.tsx:99,189`),
  Merges (`MergesTab.tsx:189,231`), Photos sync (`photos/page.tsx:234`), and the unsaved-changes guard of the
  Facts and AA content drawers (`facts/FactsConsole.tsx:310`, `aa-content/AaContentEditor.tsx:142`). The first is the
  apply step of a write that changes place data; it should name the count and the country in a kit `ConfirmModal`.
- Native date inputs in the Facts drawer ("mm/dd/yyyy", `FactsConsole.tsx:230,236`,
  b4-facts-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-facts-drawer-1440-light.webp`)) **[README Q12]**.
- Empty `<th>` for the actions column (`places/cards/page.tsx:186`, SEO tables) gives axe `empty-table-header`: the
  kit DataTable should render a visually hidden "Actions" for a column with an empty header.
- Local copies of kit parts: `Bar` (places, photos), `Stat` (`seo-intelligence/page.tsx:101-115`, 10 px uppercase
  label instead of `KpiTile`), `Field` + `InlineError` (`aa-content/AaContentEditor.tsx:78-99`), keyword chips
  (`settings/page.tsx:212-229`), hand-set `selectStyle` / `inputStyle` objects on 6 of the 8 page folders.

### X-7. Issue ids, session codes and a person's name in Dev data on screen (low, S; extends [AA-1200] and S283 D1)
- Facts: the only fact's source reads "AA-admin (Nghiep), … written for AA-529 live-verify"
  (b4-facts-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-facts-drawer-1440-light.webp`)); AA content history shows the author
  "seed:AA-977"; Supply copy lists "SYNTHETIC S289 AA-1153 …", "S252 AA-682 …", "S251 AA-835 …"; the SEO Gaps tab
  shows "AA-1181" (the synthetic tour, README Q2).
- Do: the AA-1200 check should also run over Dev seed and E2E fixture names (and `created_by` values such as
  `seed:AA-977`); the facts seed gets a neutral source ("Laos Ministry of Foreign Affairs e-visa portal, checked
  06/09/2026").

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/admin/places` | 3 | 3 | 2 | 3 | 3 | 2 | 3 | 3 | 2 | 2 | **2.6** |
| `/admin/places/cards` | 3 | 2 | 3 | 2 | 2 | 3 | 3 | 2 | 2 | 3 | **2.5** |
| `/admin/photos` | 3 | 3 | 2 | 2 | 3 | 2 | 2 | 3 | 3 | 2 | **2.5** |
| `/admin/facts` | 4 | 3 | 3 | 3 | 4 | 4 | 4 | 4 | 3 | 3 | **3.5** |
| `/admin/reference-prices` | 3 | 2 | 3 | 2 | 3 | 4 | 4 | 2 | 3 | 3 | **2.9** |
| `/admin/supply-content` | 3 | 3 | 2 | 3 | 4 | 3 | 4 | 3 | 3 | 3 | **3.1** |
| `/admin/supply-content/[id]` | 3 | 3 | 3 | 3 | 3 | 2 | 4 | 3 | 2 | 2 | **2.8** |
| `/admin/aa-content` | 4 | 4 | 3 | 3 | 4 | 4 | 2 | 3 | 3 | 3 | **3.3** |
| `/admin/seo-intelligence` | 4 | 3 | 4 | 3 | 3 | 4 | 4 | 4 | 3 | 3 | **3.5** |
| `/admin/settings` | 3 | 4 | 3 | 2 | 3 | 3 | 2 | 4 | 2 | 2 | **2.8** |

Batch mean **2.95** (first-pass CIS average 3.2).

### PL. `/admin/places` — Places (score 2.6)

Shots: b4-places-coverage-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-places-coverage-1440-light.webp`),
b4-places-validity-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-places-validity-1440-light.webp`),
b4-places-merges-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-places-merges-1440-light.webp`). axe: sidebar only. 390: no
overflow, 4,140 px long. 1,149 ms DOMContentLoaded, 7.1 s network idle (coverage).

Top issues (new):
1. **Four tools in one page, none deep-linkable** (medium, M): Coverage (a report), Content validity (a work queue
   with fixes), Lines (geometry exceptions) and Merges (a paid automatic job with allow-list and undo) share one
   `useState` tab (X-4). Merges alone is 3,229 px of per-country mono lines whose "Add (dry run)" button jumps between
   the left and right edge depending on the line length (b4-places-merges (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-places-merges-1440-light.webp`)).
2. **The validity queue speaks the matcher's language** (high, S): X-1. A content lead cannot tell what
   "other/both_bare/shared_object" asks them to do; "Preview fix for this tour" appears only on three reason codes and
   sits inside the Detail cell (`page.tsx:173-180`).
3. **Endless loader on a failed load; 29.6 s report with no progress** (high, S): X-3.
4. **The fix preview is a JSON dump and Apply is a browser confirm** (medium, S): `page.tsx:277-293`; the preview
   shows at most 20 changes with no count of the rest and no link to the tours.
5. Merges copy hard-codes the hold rule and model names ("more than max(5, 1%) changes… GPT-6 Luna… Claude Haiku",
   `admin/places/messages.ts:148`). If those values come from settings (not checked), the text should read them so it
   cannot drift from the live rule.

Redesign idea: **a map-readiness queue with the gate on top.** Header: "Map switch gate: 178 findings block it"
with a progress bar to 0 and the four check counts as filter chips. Main area: the findings table grouped by
reason, each group with a human title ("River drawn as a point: 170"), a one-line "what to do", and a primary group
action "Preview fix (n tours)" that opens a side panel with a readable before/after list and Apply / Undo. Coverage
becomes a compact per-country table under a "Coverage" tab; Lines and Merges move to their own routes under
Places (`/admin/places/lines`, `/admin/places/merges`) with their own sidebar sub-items, so each has a URL.

### PC. `/admin/places/cards` — Place cards (score 2.5)

Shots: b4-place-cards-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-place-cards-1440-light.webp`),
b4-place-cards-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-place-cards-390-light.webp`). axe: sidebar + `empty-table-header`.
One page of 50 cards is about 7,000 px at 1440 and over 7,000 px at 390.

Top issues (new):
1. **No bulk review** (high, S): every row carries Verify, a red Reject and Facts (150 buttons per page); the kit
   DataTable already offers `enableSelection` + `bulkActions` (used by Reference prices,
   `ReferencePricesConsole.tsx:266-273`). Reviewing 50 auto-checked cards is 50 separate clicks with no keyboard path.
2. **Raw codes** "AUTO_CHECKED" and "(what_it_is)" (X-1).
3. **Build cards by UUID** (X-2). "retry misses" is a bare checkbox whose meaning sits in a `title` tooltip
   (`page.tsx:215`), which touch and keyboard users never see.
4. **Facts are a wall** (medium, S): the "Checked facts" cell prints every fact (up to 6 lines each) at 12 px; on
   the phone card the cell is right-aligned, so bullets read ragged-left
   (b4-place-cards-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-place-cards-390-light.webp`)).
5. Duplicates hide behind "Find duplicate cards" with no count until opened, and load with a bare "Loading…"
   (`page.tsx:126-132`).

Redesign idea: **a review queue with a reading pane.** Left: a compact list (place, region, status chip, atoms,
"n facts"), filter chips by status with counts, checkbox selection and a sticky bulk bar "Verify n / Reject n".
Right: the selected card's facts with kind as a small label ("What it is", "History"), inline edit, and
Verify / Reject as the pane's primary actions with J/K to move. "Build missing cards" becomes a header action that
opens a tour picker; "Duplicates (n)" a tab with the count.

### PH. `/admin/photos` — Photos (score 2.5)

Shots: b4-photos-overview-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-photos-overview-1440-light.webp`),
b4-photos-gallery-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-photos-gallery-1440-light.webp`),
b4-photos-gallery-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-photos-gallery-1440-dark.webp`). axe: `select-name` critical
(1-2), `link-in-text-block` serious. 390: 6,397 px.

Top issues (new):
1. **The headline number is buried** (medium, S): "Tours with photos 19% (162 of 844 live tours)" is the second of
   six equal tiles; India, Japan, Laos, Nepal and Pakistan have no Drive folder at all ("NONE"), which is the actual
   gap, but it reads as one more grey pill in row 3 of the table
   (b4-photos-overview (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-photos-overview-1440-light.webp`)).
2. **Unlabelled filters, crowded header** (high, S): the country `<select>` (`page.tsx:294`), the folder filter
   (`:395`), the tour picker (`:420`) and the Gallery status `<select>` (`:441`) have no `aria-label`; the header
   holds a filter, a checkbox, Refresh and the primary "Sync all", so the filter looks page-wide while it also
   scopes the sync.
3. **States** (high, S): endless loader on a failed summary (X-3); Folders and Gallery empty states are a grey line
   of text (`:433`, `:477`), not kit `EmptyState`; the Gallery has its own Prev/Next pager (`:447-448`, first pass
   noted a second pager elsewhere) with no page number.
4. **Reject has no confirm and no undo** (medium, S): the Gallery's ghost "Reject" posts at once (`page.tsx:270-279`,
   `:470`), while Sync, which is idempotent, asks through `window.confirm` (`:234`).
5. Gallery thumbnails load late through a 302 redirect per image (`api-cis…/content/photos/<id>` → storage); for
   several seconds the grid is beige blocks (first capture). Alt text is the file name when no place is set
   ("Bhutan Punakha suspension bridge 1097574620 Website 1920x1080 fill gravityauto").

Redesign idea: **coverage first, then the library.** Top: one sentence-sized status ("162 of 844 live tours have
photos; 5 countries have no Drive folder") with a per-country bar list sorted by gap, each row with "Open folder" /
"Assign tours". Tabs (URL): Coverage, Unmatched (the work queue: folders and photos without a tour, with assign),
Library (gallery with a labelled filter bar, kit pager, select + bulk Reject with Undo toast). "Sync now" moves next
to the last-sync line it affects, with the scope stated on the button ("Sync Bhutan").

### FA. `/admin/facts` — Platform facts (score 3.5)

Shots: b4-facts-drawer-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-facts-drawer-1440-light.webp`). axe: sidebar only.
One fact in the table ("1–1 of 1").

Top issues (new):
1. **The page is a good kit page with one row** (low): DataTable with loading/error, a Drawer editor with field
   hints, history and a kit Modal for delete (`FactsConsole.tsx:167-188`, `:343-398`). Keep it as the reference for
   this batch.
2. **Native date fields** "mm/dd/yyyy" beside "6 Sept 2026" in the table (`:230`, `:236`) **[README Q12]**;
   "SAVE" uppercase in the drawer footer **[AA-1199 Q11]**; unsaved-close through `window.confirm` (`:310`, X-6).
3. **Country is free text** (medium, S): "Leave empty for every country. Otherwise the country name the tours use,
   e.g. Laos" (`:224`). A typo silently makes a fact apply to no tour. Use the same country select as the other
   catalogue pages.
4. **Seed data with an issue id and a person's name** (X-7).
5. Crumb "CIS Content / Assets / Facts" (`:151`) (X-5).

Redesign idea: keep the layout; add an **empty-state teaching block** while the table holds fewer than ~5 facts
(what a platform fact is, how a tenant fact overrides it, a "New fact" button), a Kind filter as chips with counts,
a "Valid until" column with an "expires in n days" warning tone, and a country select.

### RP. `/admin/reference-prices` — Reference prices (score 2.9)

Shots: b4-reference-prices-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-reference-prices-1440-light.webp`),
b4-reference-prices-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-reference-prices-1440-dark.webp`) (dark reads well),
b4-reference-prices-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-reference-prices-390-light.webp`). axe: sidebar only.
50 rows per page of 844.

Top issues (new):
1. **USD-only rule broken: the currency select offers 29 currencies** (high, S): USD, EUR, GBP, AUD, SGD, THB, VND,
   JPY … AED on every row (`lib/referencePrices.ts:18-21`, live option list in the `.axe.json`
   `reference-prices@1440-light`). The platform already has an "Enabled currencies" setting (AA-1191,
   `lib/tenantPlans.ts:54` `enabled_currencies`). Read it here: show only enabled currencies, keep a stored
   non-enabled value visible as read-only text (the tenant billing view already does this with
   `billing_currency_hidden`, `lib/tenantPlans.ts:720-721`), and put the original local price in Note (the S295
   rule for suppliers that quote in local currency).
2. **Every row's Save is enabled and Accept never shows** (high, S): live, all 50 Save buttons were enabled (0
   disabled, gold primary), including rows with an empty amount, and 0 Accept buttons rendered, because the row
   editor starts from the suggestion so `changed` is true and Accept is gated on `!changed`
   (`ReferencePricesConsole.tsx:382-391`). The "Suggested" tile promises "Accept saves it"; the row offers only Save.
   (Pressing it was not tested: write.)
3. **An editor in every row** (medium, M): amount + currency + basis + Save + Note = 5 controls per row, 250 per
   page, 1,672 text nodes at 12.5 px; the page is over 7,000 px. Bulk "Accept selected" exists but only appears
   after ticking rows.
4. **Phone overflow** (medium, S): the editor's `minWidth: 300` (`:366`) pushes the Note field 59 px past the card
   (b4-reference-prices-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-reference-prices-390-light.webp`)).
5. KPI tiles overlap without saying so: "No price 844" includes the 539 "Suggested"; the default filter is "No
   price", so the first screen mixes suggested and empty rows.

Redesign idea: **a triage list with one decision per row.** Default filter "Suggested (539)" with the row showing
"Source: Starting from $3145 per person → Suggested: USD 3,145 · from, per person" and two actions, Accept (primary)
and Edit; a sticky bulk bar "Accept 50 suggestions". Editing opens a small side panel (amount, basis, enabled
currency only, note), not inline controls. "No price, no source text" becomes its own filter with an "Export to
Excel to fill" action. Tiles become a funnel bar: No source text · Suggested · Needs review · Confirmed.

### SC. `/admin/supply-content` — Supply copy list (score 3.1)

Shots: b4-supply-content-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-supply-content-1440-light.webp`). axe: sidebar only.
21 rows, all synthetic.

Top issues (new):
1. **Three names** (X-5): Supply copy / Supply content / CIS Content › Assets.
2. **The feed board is a strip of uppercase micro-labels** (low, S): "BOOKING FEED 0 pending · cursor 69 / 69",
   "LLM COST TODAY $0.000" in 10.5 px tracked caps (`SupplyContentList.tsx:236-243`); "cursor 69 / 69" means nothing
   to a content lead. Say "Booking feed: up to date (last pull 09:12)" and show the cursor only on hover.
3. **Status pills wrap with counts** "DRAFT TO REVIEW" + "1 DRAFT" + "INACTIVE" (three pills per row): the content
   column carries the queue state, the draft count and the entity's own active flag in one place.
4. Facts column shows "v1 / v2" (the Booking facts version) under the header "Facts", which reads as a count.
5. Seed rows carry issue ids (X-7).

Redesign idea: **a review queue for Booking's catalogue.** Filter chips with counts (Draft to review 12 · Published
· Unpublished · Inactive in Booking), default "Draft to review". Columns: name, type, country, state (one pill),
"facts changed since publish" warning, updated. A one-line feed status in the page header; row click opens the
detail as a side panel so a reviewer can move down the list.

### SD. `/admin/supply-content/[id]` — Supply copy detail (score 2.8)

Shots: b4-supply-detail-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-supply-detail-1440-light.webp`) (record
`0a6dd186…`). axe: sidebar only. 390: no overflow.

Top issues (new):
1. **Engineer-facing content** (X-1): raw unified diff, snake-case Booking fact keys, a destination UUID, the Booking
   id in the subtitle.
2. **States** (medium, S): loading is a text card "…" and the error is a red card without Retry
   (`SupplyContentDetail.tsx:116-130`) (X-3).
3. **Hand-built sections** (low, S): section titles are local `h2` at 10.5 px tracked caps (`:292`), cards and pills
   are local styles (`:285`); the page does not use kit `Section` / `Badge`.
4. Good, keep: the state card says what Booking shows ("Booking shows no CIS text until one is published"), "Edit
   facts in Booking" deep link, Publish / Reject next to the draft with "Ready to publish" checks.

Redesign idea: **two columns: copy on the left, facts on the right.** Left: the draft as the customer will read it
(title, paragraph, highlights) with a "Compare with published" toggle that shows a word-level diff (green / red
inline, not a patch), Publish (primary) / Reject / Edit. Right: Booking facts as a labelled list ("Country:
Thailand", "Group size: —", "Destination: Bangkok" resolved from the id), photos, history. Booking id under a "Show
ids" disclosure.

### AC. `/admin/aa-content` — AA content for the partner CRM (score 3.3)

Shots: b4-aa-content-drawer-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-aa-content-drawer-1440-light.webp`). axe on the
drawer: `aria-required-children` critical 2, `heading-order` moderate 1. List: 30 items, 1–25 of 30.

Top issues (new):
1. **Write / Preview switch fails ARIA** (high, S): `role="tablist"` with plain buttons
   (`AaContentEditor.tsx:295`); screen readers announce an empty tab list. Use the kit `Tabs` (it has `role="tab"`),
   or a pair of toggle buttons with `aria-pressed`.
2. **Tours by UUID** (X-2).
3. **The drawer title is the group key** "campaign-newsletter-intro" while the list leads with "Newsletter
   introduction" (the item title); the author line shows "seed:AA-977" (X-7).
4. **Local `Field`, `InlineError`, `fieldStyle`** duplicate the kit (`AaContentEditor.tsx:71-99`, X-6); the
   1,120 px drawer (`:150`) is near full width at 1440 (side-by-side EN / VI is right, but it is a page, not a drawer).
5. Good, keep: both locales side by side with their own publish state, "Version 1 is published. Saving starts
   draft v2; agencies keep v1 until an admin publishes the new one" (clear versioning), kit `ConfirmModal` for
   publish / retire / restore (`:399-411`).

Redesign idea: **a content item page, not a drawer.** `/admin/aa-content/<group>`: header = human title, kind,
countries, tours (picker), publish state per locale; body = EN and VI columns, each with Write / Preview tabs, a
character counter and its own "Publish v2"; right rail = version history with "Restore". The list gains a "Missing
VI" filter, since a locale without a version is the main gap a writer fixes.

### SEO. `/admin/seo-intelligence` — SEO Intelligence (score 3.5)

Shots: b4-seo-overview-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-seo-overview-1440-light.webp`),
b4-seo-research-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-seo-research-1440-light.webp`). axe: sidebar +
`empty-table-header` (bar column). Tabs deep-link; `LoadingScreen`, `ErrorState onRetry`, `EmptyState` all used
(`page.tsx:288-314`, `ResearchTab.tsx:221-233`, `:300-301`).

Top issues (new):
1. **Gaps is 17 tables** (medium, S): one DataTable per country, each with its own "Columns" button (14+ on
   screen), 3,316 words, over 7,000 px (`page.tsx:197-215`). One table with a Country column and a country filter
   does the same job with one set of controls.
2. **Research KPIs truncate and use the display font** (low, S): "Research spend this m…", "Never-researched
   plac…", "$0.000 of $5.00" in the serif display face; "Next decision: enqueue (refresh)" (X-1).
3. **Paid run form takes free text** (medium, S): "Markets (comma separated)" and "Spend cap for this run (USD)"
   are plain inputs (`ResearchTab.tsx:168-173`); a market list typo is caught only by the API. Use a multi-select of
   the enabled markets and a number field with the monthly remaining cap shown beside it ("$5.00 left this month").
4. Local `Stat` (10 px uppercase label) instead of kit `KpiTile` (`page.tsx:101-115`).
5. Good, keep: the "Preview (free)" before every paid action, the monthly cap and the link to its setting.

Redesign idea: **lead with the decision.** Overview: "566 of 893 masters have keywords with real volume; 327 have
none" as the headline, then two short lists, "Biggest demand we do not cover" and "Tours with no measured
demand", each linking to Gaps filtered. Research tab: status line (auto on, next window, month spend vs cap) on
top, the run form below with a cost preview inline before the Run button.

### SET. `/admin/settings` — Catalogue settings (score 2.8)

Shots: b4-settings-pipeline-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-settings-pipeline-1440-light.webp`),
b4-settings-seo-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b4-settings-seo-1440-light.webp`). axe on SEO config: `label`
critical (textarea).

Top issues (new):
1. **SEO config is edited outside the settings registry** (high, M): custom keywords and the target market save
   straight to `PATCH /api/admin/settings/seo` (`settings/page.tsx:164-170`) with no reason, approval or version
   history, while the brand-audit threshold on the first tab is (correctly) read-only here and changed on Platform ›
   Settings with reason and history. The target market holds policy values (language, age range 40-60, countries)
   edited as **raw JSON** in an unlabelled textarea; a syntax slip is caught only at Save ("invalidJson", `:159-161`).
   Last saved 20 Apr 2026. Move these keys into the Platform settings registry (typed fields: language select,
   age range number pair, countries multi-select) so every policy value has one editor and one audit trail.
2. **Focus removed** (high, S): `outline: "none"` inline on the keyword input and the textarea (`:244`, `:263`),
   and kit controls only change border colour on focus (axe section above) **[AA-1199 Q5]**.
3. **Pipeline gates is an engineer diagram** (medium, S): a 36 px number, a SQL dedup expression and seven code
   chips (X-1); "brand_audit only runs on tours that pass validate (score ≥ threshold)" mixes two scores.
4. Save feedback is a green "Saved" that disappears after 3 s and an error line with no `role` (`:179`, `:281-287`)
   **[AA-1199 Q7]**.
5. The page title says "Catalogue settings" but holds one editable group; two of three tabs are read-only views.

Redesign idea: **settings as one registry view filtered to the catalogue.** Reuse the Platform settings list
(category "Catalogue": brand-audit threshold, SEO keywords, target market) with its Change → reason → approval →
history flow, typed editors, and "Explain". Keep a short read-only "How the pipeline runs" card with human step
names (Write, Check, Judge, Brand check, Ground, Fix, Recheck) and a link to the pipeline docs page.

## Rule check (standing rules)

| Rule | Result in this batch | Evidence |
|---|---|---|
| Product UI opens in English | pass: `lang="en"`, EN selected on first load; VI catalog present for every page folder | captures; `*/messages.ts` |
| No issue ids in UI | **fail (data)**: AA-529, AA-977, AA-1153, AA-682, AA-835, AA-1181 on screen; no id comes from page code | X-7; `.axe.json` `issue_ids_on_screen` |
| Cross-cutting features once in the kit | **partial**: local Bar, Stat, Field, InlineError, chips, select styles; 7 `window.confirm` | X-6 |
| Every threshold editable in admin settings | **partial**: brand-audit threshold and research caps are in Platform settings; SEO target market (age range, countries) is edited here without the registry; Merges copy hard-codes "max(5, 1%)" (source of the value not checked) | SET-1, PL-5 |
| Tenants see content only | pass: these are staff pages; AA content and Supply copy say agencies / Booking get only published versions; no scores leave the admin | b4-aa-content-drawer, b4-supply-detail |
| USD only | **fail**: Reference prices offers 29 currencies | RP-1 |

## Suggested order for this batch

1. S, high: RP-1 (enabled currencies), RP-2 (Accept / Save state), X-3 (loader swallows errors), AC-1 (tablist),
   PH-2 (select names), SET-2 (focus) — small, user-visible, mostly one file each.
2. S-M, kit once: X-1 enum label map + copy check, X-4 Tabs `urlParam`, X-6 `ConfirmModal` swap and DataTable hidden
   header, then X-2 `EntityPicker`.
3. M, page redesigns: Place cards review queue (PC), Reference prices triage (RP), SEO config into the registry
   (SET-1), Places split into routes (PL).

## Not tested

- Any write path (Save, Accept, Verify, Reject, Merge, Apply, Sync, Build, Run, Import, Publish); validation messages
  on those forms were read from code only.
- Roles other than admin (content, viewer, content_lead, tenant_qa, ai_ops, customer_success, finance): read-only
  behaviour checked in code only (`canWrite` gates in `FactsConsole.tsx`, `ReferencePricesConsole.tsx:99`,
  `AaContentConsole.tsx:70`, `SupplyContentDetail.tsx:92`, `settings/page.tsx` `canEdit`); first pass #15 found the
  read-only session flag ignored elsewhere.
- Places › Lines tab, Photos › Tours tab, SEO › Questions tab, the place-card Facts drawer, Excel import / parse
  modals, the AA content drawer at 390.
- Forced error states (would need a broken API); X-3 is from code.
