---
id: OPS-08-s300-uiux-full-cis-admin-b5-tenant-qa
title: "S300 full UI/UX audit: AA-CIS admin, batch 5 Tenant content QA"
description: "Page-by-page UI/UX audit of the six Tenant content QA routes of the AA-CIS admin (group root, Content quality, Content Trace, Review log, Slate, Compliance)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin, batch 5: Tenant content QA (S300 full audit, 01/12/2026)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev. No write
control was used: drawers were opened, but "Release", "Mark unpublished", sentence cut / rewrite and label save were
not clicked (the session is also read only server side).

## How the evidence was taken

- **Live, signed in** on `https://aa-cis.lumiguides.it.com` as the Dev E2E CIS admin (`/api/admin/session`: role
  `admin`, `read_only=true`), managed login with the e-mail code read from `inbound-admin/` under the MFA admin
  profile (never printed). The session state was kept in the scratchpad only (the shared `tools/uat/work/dryrun`
  state was copied, not overwritten). One browser at a time, closed after each pass.
- **Captures:** all 6 routes at 1440×900 light; the Quality tabs (Pieces, Tour versions, Gate stats) and drawers of
  Quality, Trace, Review log and Compliance; Slate with a tenant picked (the tenant with the most pieces,
  "Atlas & Hearth (Audit)", 803 slate rows); Compliance "All" tab (the "Open" tab has 0 rows on Dev); 390 light for
  Quality, Trace, Review log and Compliance; 1440 dark for Trace and Quality; 1440×2400 tall captures for Review log
  and Gate stats. Key screenshots (WebP): `../shots/cis-admin/b5-01…b5-17`.
- **axe-core 4.11.3** (tags wcag2a, wcag2aa, wcag21a, wcag21aa) on every capture; raw results by rule, impact and node
  (contrast ratio, colours, px): [cis-admin--5-tenant-content-qa.axe.json](cis-admin--5-tenant-content-qa.axe.json).
  Also recorded: `document.title`, `h1`, horizontal overflow, words on screen, rendered font sizes, the first 8 Tab
  stops, DOMContentLoaded / network-idle times and the GET time of each page's API.
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (01/12 01:51 UTC), `frontend/app/admin/tenant-qa/**` (21 files,
  4,765 lines), `admin/_components/SocialContentSubNav.tsx`, `auditPanels.tsx`, `TenantSelect.tsx`, `_kit/core/*`,
  `lib/rbac.ts`.
- **Builds on** the first pass ([../../README.md](../../README.md), [../../audit/cis-admin.md](../../audit/cis-admin.md)),
  which did not open these six pages. Findings that only repeat a first-pass class are marked with the Linear issue
  that already covers them: **AA-1199** (kit accessibility quick wins Q3-Q8, Q11, Q14, Q15), **AA-1200** (planner
  search, issue ids in Jobs, copy Q9/Q10), **AA-1201** (type/spacing tokens + lint + axe/Web Vitals in CI). Everything
  else below is new evidence.

### Data on Dev at the time (GET only)

| Source | Value |
|---|---|
| `/api/admin/content-quality/stats?days=30` | 7 tenants with pieces (most: Atlas & Hearth (Audit) 36 pieces, 21 held), 171 gate × channel rows |
| `/api/admin/a4/content-log` (Trace) | 469 pieces: blog 267, linkedin 175, facebook 7, the 5 other channels 4 each |
| `/api/admin/a4/review-log?limit=200` | 25 escalations (7 pending, 18 dismissed), 29.5 KB, 0.9 s |
| `/api/admin/dashboard/slate?tenant_id=<Atlas & Hearth (Audit)>` | 803 rows (proposed 766, picked 1, used 36, cut 0), **955 KB, 3.4 s** |
| `/api/admin/tenant-qa/compliance?state=all` | 2 flags, both resolved (1 subject gate released by staff, 1 tour retired, page drafted); open 0 |
| `/api/admin/content-quality/pieces?limit=50` | 3.1 s (second call); the Tour versions tab took **7.1 s** to show its first row on first open |

## Batch-wide findings (apply to several pages)

Impact: high / medium / low. Effort: S (≤ 1 day), M (2-4 days), L (≥ 1 week).

### B1. Three tables of the same pieces, split by pipeline history, not by task (high, M) — new
- Content quality › Pieces (T9 pieces: status, gate chips, cost; drawer = text + flags), Content Trace (the same T9
  pieces, "one row per write attempt": lineage, angles, retries, publish; drawer) and Review log › Gate telemetry
  (the same pieces counted per tenant × channel) all read the same `content_piece` rows. Quality › Gate stats and
  Review log › "A4 Quality — Gate/Error Aggregate" both rank gate failures (30 days vs "all history").
  Evidence: b5-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-01-quality-1440-light.webp`), b5-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-06-trace-1440-light.webp`),
  b5-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-10-review-log-1440-light.webp`), b5-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-03-quality-stats-tall-1440-light.webp`).
  The page headers say why: `trace/page.tsx:33-38` and `review-log/page.tsx:5-17` record that these pages were made by
  moving sections out of the deleted `/admin/a4-oversight` page.
- A QA lead looking at one held piece must open Quality (flags) and then Trace (angles, retries, publish) and search
  for it again; neither drawer links to the other.
- Do: one "Pieces" workspace (Quality) whose drawer has tabs *Text & flags · Lineage & angles · Gates & retries ·
  Publish* (Trace's accordion, `trace/page.tsx:486-644`, becomes two of those tabs). One "Gate trends" view replaces
  Gate stats + the A4 aggregate + Gate telemetry. See the page redesign ideas below.

### B2. Internal stage codes and raw keys in the UI (high, S-M) — new (not in AA-1200, which covers Jobs ids and Booking/CRM copy)
- Pipeline codes as labels: tabs "Pieces (T9)", "Tour versions (T2)" (`quality/messages.ts:60-61`); "Review Log — T3 /
  A3 atomize Escalations", "A4 Quality — Gate/Error Aggregate", "AA does not gate tenant content at any T0-T11 step"
  (`review-log/messages.ts:8,20,59-60`); Gate stats note "…not only the one named in held_reason"
  (`quality/messages.ts:110-111`).
- Raw keys rendered as text: channel codes `blog`, `landing_page` in the Quality channel select and cells
  (`quality/page.tsx:149,203`), Trace badges (`trace/page.tsx:435`, although `useChannelLabel` exists at line 163),
  Slate (`slate/SlateSection.tsx:127,165`); status codes `ai_generated`, `escalated · auto`
  (b5-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-02-quality-versions-1440-light.webp`), `quality/page.tsx:256,258`); Trace piece status
  `r.status` (`trace/page.tsx:439`) and publish state `pending_publish` / `n/a` (`trace/page.tsx:621`); goal
  `introduction_awareness` (b5-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-07-trace-drawer-1440-light.webp`)); gate keys in the Trace
  ledger (`trace/page.tsx:575`) and the Review log aggregate (`review-log/page.tsx:323,503`) while Quality shows the
  readable label from `lib/gateLabels.messages` (`quality/page.tsx:98-104`); check ids in capitals repeated per item
  ("POLICY:ELEPHANT_RIDING" three times in one row, b5-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-10-review-log-1440-light.webp`),
  `review-log/page.tsx:182`); `tour_id: <uuid> · version_id: <uuid>` in the Review log drawer
  (b5-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-11-review-log-drawer-1440-light.webp`), `review-log/page.tsx:244`); raw JSON of reviews
  in the T2 drawer (`quality/TourVersionDrawer.tsx:289,303`).
- Change-history prose shown to staff: "Real backend aggregate … not a client-side rollup limited to the most recently
  loaded page (the old Cross-Tenant Oversight page's 'F1_GROUNDING × 4' tags only ever counted the last 200 rows
  loaded)" (`review-log/messages.ts:21-22`); "not a per-page-load client-side count" (`:60`); "Every content piece
  written across ALL tenants … Admin-only lesson log" (`trace/messages.ts:19-20`).
- Do: one kit label layer for pipeline vocabulary (channel, piece status, publish state, gate, check id, T2 status)
  beside `gateLabels.messages`, used by every page; replace stage codes with task words ("Social pieces", "Tour
  rewrites", "Escalations"); move history to code comments. Extend `check-kit-copy.mjs` (AA-1201 lint) to flag
  `\bT\d{1,2}\b`, `\bA\d\b` and `snake_case` tokens in message files.

### B3. One-off components where the kit has one (medium, S) — new
- Local `StatTile` twice (`trace/page.tsx:392-399`, `review-log/page.tsx:341-348`: 10 px uppercase label, 15 px
  value) while the kit exports `KpiTile` (`_kit/core/KpiTile.tsx:23`); local `SectionLabel` twice
  (`trace/page.tsx:656`, `review-log/page.tsx:350`, 11 px uppercase, a "radio" icon as decoration); three hand-built
  `h2` (serif 18 px, `review-log/page.tsx:196,282,436`); page-level `EmptyState` / `ErrorState` / `fetchJson` in
  `admin/_components/auditPanels.tsx:18-47` duplicating the kit `EmptyState` / `ErrorState`
  (`_kit/core/primitives.tsx:326,363`), used by Trace, Review log and Slate; raw px input styles overriding the kit
  `Input`/`Select` (`quality/page.tsx:89-92` 12 px, `trace/page.tsx:153-156` 12.5 px, `slate/SlateSection.tsx:20-23`
  13 px).
- Rendered effect: Trace mixes 10, 11, 11.5, 12, 12.5, 13, 15 px (axe JSON `fontSizes`); Review log 10, 10.5, 11, 12,
  13, 15, 18 px. Raw font sizes are AA-1201's lint; the duplicated components are not.
- Do: delete the local tiles/labels/states, use `KpiTile`, `Section` titles and the kit states; `fetchJson`'s error
  text ("`<url>` → HTTP n", `auditPanels.tsx:20`) is shown to users as is: let the kit `apiGet` map it to a sentence.

### B4. Loading, empty and error states are uneven (medium, S) — new
- Bare "Loading…" text: Review log ×3 (`review-log/page.tsx:219,292,475`), Compliance (`compliance/page.tsx:160`).
  Error as red text with no Retry: Review log (`:221`), Compliance (`:161-164`, prints `String(q.error)`). The Quality
  Gate stats tab ignores `stats.error` (`quality/page.tsx:333-349`: a failed stats call shows two empty tables).
- Compliance "Open" (the default tab) shows only "Nothing here." centred under the filters
  (b5-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-14-compliance-1440-light.webp`)) although 2 resolved flags exist one click away.
- Kit defect seen on Quality › Tour versions while loading: axe `aria-prohibited-attr` (serious) on
  `div[aria-label="Loading"]` without a role: `_kit/core/DataTable.tsx:572,583` (use `role="status"` like
  `KpiTile.tsx:106`).
- Do: kit `EmptyState` with a next step ("No open holds. 2 resolved → View resolved"), kit `ErrorState` with Retry,
  table skeleton instead of text; fix the DataTable loading role once in the kit.

### B5. Unbounded lists and a 955 KB page (high, S-M) — new
- Slate renders **all 803 rows** of one tenant (41,212 words on screen, 955 KB JSON, 3.4 s) through `AuditTable`, which
  is the kit DataTable with `paginate={false}` (`auditPanels.tsx:119-125`; b5-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-13-slate-tenant-1440-light.webp`)).
  Review log asks for `limit=200` and shows them unpaged (`review-log/page.tsx:147,235`); Compliance the same
  (`compliance/page.tsx:75,173`). Quality and Trace page on the server (50 a page): the group has two models.
- Do: server pagination everywhere in the group (the API already takes `limit`/`offset` on Trace and Quality); Slate
  defaults to the states that need attention (picked, used, cut) with "proposed" as a filter.

### B6. Filters are not in the URL on four of five pages (medium, S) — new
- Quality keeps the whole view in the URL (`quality/page.tsx:60-87`). Trace reads only `?tenant=` (`trace/page.tsx:168-171`;
  channel, status, published and dates are `useState`, lines 182-187); Review log, Slate and Compliance keep
  everything in `useState` (`review-log/page.tsx:141,365-367`, `slate/SlateSection.tsx:98-99`,
  `compliance/page.tsx:66-69`). A tenant's Slate or its compliance flags cannot be linked from Tenant 360, shared or
  restored after Back.
- Do: one kit hook `useUrlState` (the Quality pattern) for every filter bar in the group.

### B7. The group sub-nav repeats the sidebar, and its active item fails contrast (low-medium, S)
- At 1440 the five links show twice: in the expanded sidebar group and in the sub-nav row
  (b5-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-01-quality-1440-light.webp`)). The row helps only when the sidebar is hidden (390).
- axe `color-contrast` serious on every page of the batch: the active sub-nav label is `#DB9628` on `#FBF3E3`,
  **2.26:1** at 12.5 px bold (`SocialContentSubNav.tsx:56-57`, `color: K.accent`). Same class as first-pass Q3
  (gold as text) → **covered by AA-1199** (lint `no-accent-text`); this file should be in that PR's fix list. Trace's
  "Published ↗" link is the same (2.49:1 on white, `trace/page.tsx:443`, and the job link `:521`).
- Do: show the sub-nav only when the sidebar is collapsed or on phone (one switch in `SocialContentSplit`).

### B8. Two date controls in one group (medium, S)
- Trace uses the kit `DateField` (`trace/page.tsx:382-387`), which renders borderless with a 16 px `dd/mm/yyyy`
  placeholder next to 12.5 px bordered selects (b5-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-06-trace-1440-light.webp`),
  b5-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-09-trace-1440-dark.webp`)): the field does not look like a field inside the kit
  `FilterField as="div"`. Review log uses native `type="date"` (`review-log/page.tsx:446-456`, `mm/dd/yyyy`,
  b5-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-10-review-log-1440-light.webp`)). Native dates are first-pass Q12 (not in AA-1199; the
  Q12 file list does not name `review-log/page.tsx`); the DateField look inside `FilterField` is new (kit).

### B9. Phone: filters push the data off the first two screens (medium, M) — new
- 390: Quality shows search, tenant, 2+2 selects, Columns, CSV before the first card
  (b5-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-05-quality-390-light.webp`)); Trace shows 6 filters + 6 stat tiles and no row in
  the first screen (b5-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-08-trace-390-light.webp`)). Same remedy as first-pass finding 5: a kit
  "Filters" sheet with an active-filter count.

### B10. Already covered (seen again here, no new action)
- Every tab titled "AA-CIS", no skip link: the first 8 Tab stops are logo + 7 sidebar buttons before any page control
  (axe JSON `tab_stops_quality`) → Q6, **AA-1199**.
- Sidebar group titles 9.5 px at 3.21:1 (3.8:1 dark) on every capture → Q4, **AA-1199**.
- Uppercase table headers and pills (gate chips wrap to 2-5 lines, b5-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-01-quality-1440-light.webp`)) → Q11, **AA-1199**.
- Google Fonts CSP console error on every page → Q15, **AA-1199**.
- Raw font sizes / spacing → **AA-1201**; axe in CI → **AA-1201** (the contrast and role defects above would fail it).
- Native `window.confirm` for "Mark unpublished" (`trace/page.tsx:234`) → first-pass finding 10 (no Linear issue yet).
- Standing rules checked: product UI opens in English (yes); no issue ids seen in this batch's UI (the synthetic
  fixture "E2E fixture (synthetic) s279" carries a session number only); costs in USD (`$0.080`); internal scores stay
  on these internal pages, and Compliance shows the tenant's sentence separately ("What the tenant reads"), which is
  the right pattern. Thresholds: the release reason minimum (3 characters, `compliance/page.tsx:181`) and the Gate stats
  window (`days=30`, `quality/page.tsx:335`) are hard-coded; the first belongs in Platform settings, the second should
  be a page filter.

## Page by page

Scores 1-5 (5 best). H hierarchy · D density/scannability · IA wayfinding · F forms · T tables · S states · A11y ·
R responsiveness · C copy · K kit consistency. "n/t" = not tested.

### 1. `/admin/tenant-qa` (group root)

- Live: answers with the Content quality page (final URL `/admin/tenant-qa/quality`, DOMContentLoaded 0.96 s,
  network idle 6.6 s, same axe result as Quality: 10 serious colour-contrast nodes, all sidebar/sub-nav).
- Code: `page.tsx:5-7` server `redirect`. Header comment says "admin only" (line 2), but `lib/rbac.ts:196` opens the
  group to admin, content_lead, tenant_qa (stale comment already noted by the inventory, observation 1).

| H | D | IA | F | T | S | A11y | R | C | K |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 3 | 3 | 3 | 3 | 2 | 3 | 2 | 3 |

Scores inherit Quality (the page it lands on), except IA: the redirect works, but the group has no place that says
what needs attention across its five pages.

**Top issues**
1. No group overview: held pieces, open compliance holds and pending escalations live on three different pages
   (B1, B4).
2. Stale access comment (`page.tsx:2` vs `rbac.ts:196`).

**Redesign idea.** Keep the URL, make it a small "QA inbox" instead of a redirect: four kit `KpiTile`s (held pieces
7 days, blocking fails 7 days, open compliance holds, pending escalations), each opening the filtered page; below, the
top 3 failing gates this week with their fail rate trend. Primary action: "Review held pieces" (Quality filtered to
`status=held`).

### 2. `/admin/tenant-qa/quality` (Content quality)

- Live: b5-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-01-quality-1440-light.webp`) Pieces, b5-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-02-quality-versions-1440-light.webp`)
  Tour versions, b5-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-03-quality-stats-tall-1440-light.webp`) Gate stats,
  b5-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-04-quality-drawer-1440-light.webp`) piece drawer, b5-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-05-quality-390-light.webp`)
  390. Dark: no new axe issue (9 nodes, sidebar). DOMContentLoaded 2.1 s, idle 6.5 s.
- axe: colour-contrast (sidebar Q4 + sub-nav B7); in the drawer `scrollable-region-focusable` serious ×4 (`<pre>`
  blocks with `maxHeight: 320, overflow: auto`, `quality/PieceDrawer.tsx:84`, and the text box `:114`): keyboard users
  cannot scroll the writer inputs. Tour versions while loading: kit `aria-prohibited-attr` (B4).

| H | D | IA | F | T | S | A11y | R | C | K |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 3 | 3 | 3 | 3 | 2 | 3 | 2 | 3 |

**Top issues**
1. Rows are 180-230 px tall: the "Blocking · Warnings" column stacks up to 5 uppercase chips that wrap ("TRIP FACT NOT
   IN SOURCE (OPTIONAL, TIME, CAVEAT, DATE, THIN MOMENT, HAZARD, BASE)" in 5 lines), so the first screen at 1440 shows
   two pieces (b5-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-01-quality-1440-light.webp`); `GateResults`, `quality/page.tsx:109-117`,
   `maxWidth: 260`). The title column, the one people scan, is cut at 240 px (`:155`).
2. Three different objects behind one tab row: T9 pieces, T2 tour versions (a different pipeline: score, QA status,
   brand claims), and gate statistics. The tabs are labelled with stage codes (B2).
3. Tour versions table: raw `ai_generated` / `escalated · auto`; the Tour column wraps to 5-7 lines while Score,
   Brand claims and Escalations are narrow numbers with wide headers (b5-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-02-quality-versions-1440-light.webp`));
   7.1 s before the first row on first open.
4. Gate stats is 171 flat rows of gate × channel, mostly 4-run channels at 0 %
   (b5-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-03-quality-stats-tall-1440-light.webp`)); the comparison that matters (which gate
   fails on which channel) needs a pivot. Gate names show both label and key (`F9_brand_style`), and the stats error is
   not handled (B4).
5. Filter bar wraps to two lines at 1440 ("Any label" alone on line 2, b5-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-01-quality-1440-light.webp`));
   raw px styles override the kit controls (`quality/page.tsx:89-92`); channel options are raw codes (`:203`).
6. Drawer: the piece text shows markdown source ("## Marwar as a region", b5-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-04-quality-drawer-1440-light.webp`));
   flagged spans are underlined in gold only (no second cue for colour-blind readers besides hover).

**Redesign idea.** Content quality becomes *the* pieces workspace (B1): saved views on the left or as chips (Held ·
Blocking fails · Unlabelled · Mine), one-line rows (Written · Tenant · Channel label · Title · Status · "3 blocking ·
2 warnings" count chip with a hover list · Cost), drawer with tabs *Text & flags* (rendered markdown, flags in a side
list, sentence actions) · *Lineage & angles* · *Gates & retries* · *Publish*. Tour versions moves to its own page under
the group ("Tour rewrites"); Gate stats becomes a "Gate trends" pivot (gates × channels, fail-rate cells, 7/30/90-day
filter) shared with Review log (page 4).

### 3. `/admin/tenant-qa/trace` (Content Trace)

- Live: b5-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-06-trace-1440-light.webp`), drawer b5-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-07-trace-drawer-1440-light.webp`),
  390 b5-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-08-trace-390-light.webp`), dark b5-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-09-trace-1440-dark.webp`).
  469 pieces, 50 a page; DOMContentLoaded 2.3 s, idle 6.0 s. axe at 390: gold "Published ↗" link 2.49:1
  (`trace/page.tsx:443`).

| H | D | IA | F | T | S | A11y | R | C | K |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 3 | 2 | 3 | 3 | 4 | 2 | 2 | 2 | 2 |

**Top issues**
1. Duplicates Quality (B1); the drawer has the unique value (lineage, all three angles, gate ledger with violation
   text, retry reasons, publish), the table mostly does not.
2. Column sort orders only the 50 rows on screen (`trace/page.tsx:65-70`, "A column sort orders the rows of the page on
   screen"): sorting "Gates" on page 1 of 10 looks like a global sort and is not.
3. Nine stat tiles (total + one per channel, 10 px uppercase labels, local `StatTile`) take a full row for numbers that
   a channel filter already gives (b5-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-06-trace-1440-light.webp`)).
4. Raw codes in badges and drawer (channel `BLOG`, status, `pending_publish`, `n/a`, goal `introduction_awareness`, gate
   keys) although the page has a channel label helper (B2).
5. "Mark unpublished" uses `window.confirm` (`trace/page.tsx:234`) inside a Drawer; its error shows in the drawer
   (good, `:329-334`).
6. Filters (except tenant) are not in the URL (B6); DateField looks unlike the selects (B8); at 390 no row is visible
   in the first screen (B9).

**Redesign idea.** Retire the separate table: Trace becomes the *Lineage & angles* and *Gates & retries* tabs of the
Quality drawer, plus a "Show every attempt" toggle on the Quality table for the rare per-attempt view. If the page
stays, it needs URL filters, server-side sort, labels instead of codes, and the stat row replaced by the active
filter's count in the pager ("469 pieces · blog 267 · linkedin 175 · 6 more").

### 4. `/admin/tenant-qa/review-log` (Review log)

- Live: b5-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-10-review-log-1440-light.webp`) (1440×2400), drawer
  b5-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-11-review-log-drawer-1440-light.webp`). 25 escalations + 45 telemetry rows; 2,106 words at
  390. In one capture taken at network idle + 1.2 s all three sections still showed bare "Loading…" text; on a
  warm retry the first section rendered at 2.9 s. axe: `link-in-text-block` serious (the "Content Trace" link inside the intro, `#1F2933` vs
  `#5A6270` 2.39:1 and no underline, `review-log/page.tsx:287`), plus B7/Q4 contrast.

| H | D | IA | F | T | S | A11y | R | C | K |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 2 | 2 | 2 | 3 | 2 | 2 | 3 | 1 | 2 |

**Top issues**
1. Three stacked sections with their own titles and filters: Escalations (tenant filter), A4 aggregate (no filter,
   "all history"), Gate telemetry (own date range + channel chips). The tenant filter at the top does not apply to the
   two sections below it (`review-log/page.tsx:141,205` vs `:265-268,365-377`): a reader filtering to one tenant still
   sees platform totals.
2. The page name says "log" but it is mostly statistics; its pending rows ("PENDING", 7 of 25) have no action and no
   link to the tour version or the Review Queue, while the intro says "neither is a queue to action"
   (`review-log/messages.ts:9-10`). A reader cannot tell where to act on a pending escalation.
3. Copy written for developers (B2): stage codes in every title, history of the deleted oversight page, "real backend
   aggregate".
4. Check chips repeat the same id once per item ("POLICY:ELEPHANT_RIDING" ×3 in one row) instead of "×3"
   (b5-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-10-review-log-1440-light.webp`), `review-log/page.tsx:180-184`); the drawer is a mono
   block with raw UUIDs (b5-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-11-review-log-drawer-1440-light.webp`)).
5. States: bare "Loading…" ×3, error without Retry, `limit=200` unpaged (B4, B5); native date inputs (B8).

**Redesign idea.** Rename to "Escalations & gate trends" and order by action: (1) one filter bar at the top in the URL
(tenant, channel, date range) that drives everything; (2) a KPI strip (pending escalations, top failing gate and its
rate, held rate, retries per piece); (3) "Pending escalations" table grouped by check ("Elephant riding policy ×12 ·
4 tenants"), each row opening the T2 version drawer with a link to the Review Queue item; dismissed ones behind a
"Show dismissed" toggle; (4) the shared "Gate trends" pivot from Quality (page 2) instead of the A4 bar list and the
telemetry table.

### 5. `/admin/tenant-qa/slate` (Slate)

- Live: empty state b5-12 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-12-slate-1440-light.webp`); with "Atlas & Hearth (Audit)"
  b5-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-13-slate-tenant-1440-light.webp`): 803 rows, 41,212 words on screen, API 955 KB / 3.4 s.
  Not captured at 390 (low-traffic page; the table is the kit DataTable, which has card mode).

| H | D | IA | F | T | S | A11y | R | C | K |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 1 | 2 | 3 | 2 | 3 | 3 | n/t | 2 | 3 |

**Top issues**
1. All 803 rows render at once, no pager (B5). 766 of them are "proposed" (system ideas nobody acted on), so the 36
   used and 1 picked rows, the interesting ones, are buried.
2. The Topic cell lists every tour the segment appears in ("tour: A Glimpse of China, Best of China, China Avatar
   Explorer, …" over 7 lines, b5-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-13-slate-tenant-1440-light.webp`)); Score is a raw rank
   ("505") whose meaning lives in a sentence above the table (`SlateSection.tsx:160-162`).
3. The explainer card (3 lines + a 7-item legend, `SlateSection.tsx:58-81`) sits above the picker on every visit; the
   empty state then repeats it ("Select a Tenant … so no Tour needs to be chosen first", `atom-curation/messages.ts:165-167`).
   Title Case "Select a Tenant", "Kind — Segment".
4. Picked tenant and channel are not in the URL (B6): Tenant 360 cannot link to "this tenant's slate".
5. State and channel shown as raw codes (`proposed`, `ads`) with help only on hover (`cursor: help`, `:152,169`).

**Redesign idea.** Tenant-first funnel: picker (in the URL) at the top, then a 4-step funnel strip *Proposed 766 →
Picked 1 → Used 36 · Cut 0* with conversion rates (the planner's real quality signal), then a server-paged table that
opens on "Picked + Used + Cut"; Topic on one line with "12 tours" in a popover; the legend becomes a "?" popover next
to the title. Long term the Slate belongs on Tenant 360 › Content as a tab, with this page as the cross-tenant
comparison (proposal-to-use rate per tenant).

### 6. `/admin/tenant-qa/compliance` (Compliance)

- Live: Open tab (default, 0 rows) b5-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-14-compliance-1440-light.webp`), All tab
  b5-15 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-15-compliance-all-1440-light.webp`), drawer of the released subject-gate flag
  b5-16 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-16-compliance-drawer-1440-light.webp`), 390 b5-17 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-17-compliance-all-390-light.webp`).
  Release was not exercised: no open subject-gate flag exists on Dev, and the audit stops before Release by rule (the
  drawer footer `Release` button appears only for open subject-gate flags, `compliance/page.tsx:180-185`).
  DOMContentLoaded 0.6 s, idle 7.3 s. axe: only B7/Q4 contrast.

| H | D | IA | F | T | S | A11y | R | C | K |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 4 | 3 | 3 | 4 | 2 | 3 | 3 | 3 | 3 |

**Top issues**
1. The drawer of a resolved flag does not say who resolved it, when, or why: `release_reason`, `resolved_by`,
   `resolved_at` are in the row (`compliance/page.tsx:39,48-49`) but not rendered; the drawer shows Findings, stage,
   tour, refused link and the tenant sentence only (b5-16 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-16-compliance-drawer-1440-light.webp`)).
   A staff release is an override of a gate: its record should be visible where it is read.
2. Default tab "Open 0" lands on "Nothing here." with no next step; only the Open tab carries a count
   (`compliance/page.tsx:135-140`), so the 2 resolved flags are invisible until "All" is clicked (B4).
3. Copy: the description says "Tenants only see the sentence in the last column" but the last column is Created
   (`compliance/messages.ts:10-11`, b5-15 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-15-compliance-all-1440-light.webp`)); "Checked at:
   writing" reads oddly (`stage_write`, `messages.ts`); the tenant cell prints the first 8 characters of the tenant UUID
   under the name (`compliance/page.tsx:109`); channel raw in the Piece sub-line (`:120`).
4. Release form: minimum reason 3 characters hard-coded (`:181`), no success message (the `released` string exists in
   `messages.ts` but is unused), error shown as `String(error)` (`:216`); 200-row cap without a pager (`:75,173`).
5. Kit use is otherwise good: kit `Tabs`, `DataTable`, `Drawer` with footer action, `Field` + `Textarea` with hint;
   the six columns fit at 1440 and the 390 card mode works (b5-17 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b5-17-compliance-all-390-light.webp`)).

**Redesign idea.** A holds queue with a visible decision trail: tabs Open / Resolved / All each with counts; when Open
is empty, a positive empty state with "2 resolved in the last 30 days → View"; rows grouped by kind (Not an AA subject:
"held until the link changes"; Tour retired: "WordPress page drafts on 12 Dec"), with a due-date column for
draft-after-notice; the drawer becomes a timeline (flagged at writing → tenant told "…" → released by <staff> on <date>
with reason, text hash) and the Release action shows the exact text being released and requires a reason whose
minimum length comes from Platform settings.

## Score summary

| Page | H | D | IA | F | T | S | A11y | R | C | K | Avg | axe serious nodes (1440 light) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `/admin/tenant-qa` (→ quality) | 3 | 2 | 3 | 3 | 3 | 3 | 2 | 3 | 2 | 3 | 2.7 | 10 |
| `/admin/tenant-qa/quality` | 3 | 2 | 3 | 3 | 3 | 3 | 2 | 3 | 2 | 3 | 2.7 | 10 (+4 in drawer, +1 loading) |
| `/admin/tenant-qa/trace` | 3 | 3 | 2 | 3 | 3 | 4 | 2 | 2 | 2 | 2 | 2.6 | 12 |
| `/admin/tenant-qa/review-log` | 2 | 2 | 2 | 2 | 3 | 2 | 2 | 3 | 1 | 2 | 2.1 | 11 |
| `/admin/tenant-qa/slate` | 3 | 1 | 2 | 3 | 2 | 3 | 3 | n/t | 2 | 3 | 2.4 | 10 |
| `/admin/tenant-qa/compliance` | 3 | 4 | 3 | 3 | 4 | 2 | 3 | 3 | 3 | 3 | 3.1 | 10 |

Of the 10 serious nodes per page, 7-9 are the sidebar group titles (Q4, AA-1199) and 1 is the active sub-nav item
(Q3 class, AA-1199); the page-specific ones are listed per page above.

## Suggested order

1. B5 Slate pagination + B2 label layer (labels, not codes) — biggest gain for the least code (S-M).
2. Compliance drawer decision trail + empty state (page 6 issues 1-2) — an audit gap on a gate override (S).
3. B3/B4 kit states and tiles (delete the local copies) + the DataTable loading role fix in the kit (S).
4. B6 URL state hook for the group (S).
5. B1 merge Trace into the Quality drawer and the shared Gate trends pivot (M-L), then the QA inbox landing (S).

## Not tested

- The `customer_success` view of Content quality ("own book, read only", `lib/rbac.ts:195`): no E2E identity with that
  role was used; whether write actions hide for it needs a view-as capture.
- Release, Mark unpublished, sentence cut / rewrite, label save: write controls, not clicked by rule.
- Slate at 390; dark mode beyond Trace and Quality.
