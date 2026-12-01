---
id: OPS-08-s300-uiux-full-crm-web-2-pipeline-trip-daily
title: "S300 full UI/UX audit: CRM web, batch 2 (pipeline, trip workspace and daily work)"
description: "Page-by-page audit of the seven daily-work routes of the AA-Partner CRM web (Pipeline, trip workspace, day-list proposal builder, text proposal, Tasks, Inbox, Calendar)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 2: pipeline, trip workspace and daily work (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 12:50-13:20 (UTC+7). Identities from
  `tools/uat/lib/crm-signin.cjs` (partner pool, password + authenticator read at run time with the MFA admin profile,
  never printed; sessions copied to and renewed in the scratchpad only): `RO` = owner and `RA` = agent of the synthetic
  "E2E Pilot Rehearsal Travel" (7 open trips), `B` = assistant of the synthetic "Lữ hành Sen Vàng" (90 open trips).
  Dynamic routes: the first trip on each board that has a builder proposal (RO: a Proposal-stage AA-tour trip with a
  **sent** version 1; B: a Lost trip with an **accepted** version 1). The draft state of the builder was not seen.
- **No writes.** Every non-GET request was aborted in the browser and logged: 35 aborted, all `POST` to the Sentry
  ingest host, none to the portal (axe JSON `blocked_non_get`). Not pressed: stage moves, Undo, column menu, Tags,
  "Mark as lost", "Delete trip", Reveal, Done / Reopen, assignee selects, "New task", the digest switch, "Open" on an
  Inbox row (`GET conversations/{id}/messages`, audited), "Link to client", "Create link" (calendar feed), "Send by
  e-mail". Each trip, builder and text page load writes one "view" audit event by design (`[tripId]/page.tsx:1-4`,
  `proposal/[proposalId]/page.tsx:2`); picking the records opened at most 6 trips per identity.
- **Captures:** 30 page loads: 1440 light for every route and role, 390 light for the main pages, `/tasks` and
  `/calendar` also 1440 dark. axe-core 4.11.3 (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`) on every
  capture, plus title, `h1`, `<main>` count, headings, text under 12 px, targets under 24 px, native date / file
  inputs, solid primary buttons, uppercase nodes, the first 10 Tab stops, DOMContentLoaded and network-idle times.
  Compact results (no e-mail addresses): [crm-web--batch-2-pipeline-trip-workspace-and-daily-work.axe.json](crm-web--batch-2-pipeline-trip-workspace-and-daily-work.axe.json).
  Key shots: `../shots/crm-web/b2-*.webp` (20 files, largest 212 KiB; e-mail addresses replaced, the one phone
  number in the Inbox shot blurred).
- **Rate limit hit during the run.** After about 22 page loads in 4 minutes, 13 document loads answered **HTTP 429**
  as a bare response (axe: `document-title`, `html-has-lang`; CSP `default-src 'none'`). Those records were dropped
  and re-taken with 8 s pacing (X-1).
- **Code:** AA-Partner `origin/main` `a42e67ce` (#429), exported with `git archive` to the scratchpad. Paths below are
  relative to `apps/AA-Partner/web/` unless they start with `api/`. Re-checked later on 01/12: AA-Partner `main` moved
  to `55eff7f8` (#428 "studio copy - tour titles in tag reasons"), which targets the UUID-in-tag-reasons item below
  (**[AA-1200 Q10]**); the lines cited here (`TripPanel.tsx:258-268`, `calendar/page.tsx:66-67`) are unchanged. Confirm
  Q10 on the live trip page after that deploy.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md): F3 trip page one column, F5
  titles/`h1`, F7 pipeline chip walls, F8 raw ids, F10 proposal saves and dates), the README plan
  ([../../README.md](../../README.md) §5: M7 forms, M8 pipeline cards, M11 `confirm()`, L3 `RecordLayout`) and
  batch 1 ([crm-web--batch-1-entry-home-and-help.md](crm-web--batch-1-entry-home-and-help.md) X-1 silent Home
  panels). Already filed and not argued again: **[AA-1199]** Q3 gold text, Q4 nav group labels, Q5 focus ring, Q6
  title / `h1` / skip link, Q8 route loading / error, Q11 uppercase; **[AA-1200]** Q10 copy (UUID in tag reasons);
  **[AA-1201]** type / spacing tokens and axe in CI. README items that are not filed are tagged with their number.

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page at 1440 light, all roles | `color-contrast` serious 4-5 shell nodes: sidebar group titles 3.21:1 **[AA-1199 Q4]** and the agency role line 4.06:1 (batch 1, same fix) |
| `/pipeline/[tripId]` 1440 + 390 (owner, agent) | + 2-3 nodes: "Open builder" and "Send as text" gold `#DB9628` on `#F8F6F2` **2.31:1**, "AI assistant settings" 2.49:1 (`components/pipeline/AiDraftPanel.tsx:138`) **[AA-1199 Q3]** |
| `/pipeline/[tripId]/proposal/[id]` and `/text` | + 1-2 nodes: "← Back to the trip" and "Send as text" 2.49:1 **[AA-1199 Q3]** |
| `/tasks` (team view) | + **13** nodes: every trip link in gold 2.49:1 (`components/workflows/TasksBoard.tsx:65,69,111`, `color: K.accent`) **[AA-1199 Q3]**, new location, the densest on any CRM page |
| `/pipeline?owner=me&waiting_on=agency` (owner) | + `scrollable-region-focusable` serious 1: the board's horizontal scroll area (`components/pipeline/BoardView.tsx:186`) has no focusable child when the filter leaves no cards, so it cannot be scrolled from the keyboard (new) |
| 390 captures | only the gold links above; `/pipeline`, `/inbox`, `/calendar` at 390: none |
| `/tasks`, `/calendar` 1440 dark | shell nodes only (3.8:1 and 4.49:1 in dark); the gold links pass on the dark card |

Measured, not flagged by axe: no page has a skip link and every tab is titled "Adventure Asia Partner"; the builder
and the text proposal have **no `h1`** (both **[AA-1199 Q6]**). Text under 12 px: 49-66 nodes on the pipeline and
trip pages, 366 on the assistant's board (**[AA-1201]**). Targets under 24 px: the column menu "⋯" 22 × 14 px, the
calendar filter links 25-101 × 18 px (13-16 per calendar page). No horizontal page overflow on any capture.

## Batch-wide findings (new evidence)

### X-1. The trip workspace makes 19 reads per load against a 2-slot agency gate; any failed read just removes its card (high, M)

- `app/(crm)/pipeline/[tripId]/page.tsx:128-153` fires 17 `crmCall`s in one `Promise.all`, then 2 more for owner /
  agent. The CRM API runs at most **2 request transactions per agency at once** and queues the rest up to 5 s before
  `429 tenant_busy`, and counts each call against `crm.rate.member_per_minute` (`api/app/settings.py:113-119`,
  read from the local checkout). Measured network idle: trip page **10.4 s** (owner), 5.5 s (agent); `/tasks` 10.1 s,
  `/calendar` 10.1 s, `/pipeline` 9.2 s on the first load. During this run 13 document loads came back **429** after
  about 22 loads in 4 minutes, as a bare response with no title, language or app frame (axe JSON note): an agent who
  opens a few trips from the board in quick succession can hit the same wall. That the 429 came from the member rate
  or the agency gate was not proven; both count every one of the 19 reads.
- Ten cards render only `{x.ok && <Panel/>}` (`[tripId]/page.tsx:187, 201, 213, 224, 226, 227, 240, 250`): when a read
  fails, Proposal, Invoices, Money, Signed documents, Bookings or Messages are simply **absent**, with no error. On a
  5,156 px page nobody notices that Money is missing. Same "failure reads as nothing" pattern as batch 1 X-1, on the
  page where it costs most.
- Do: one BFF read `GET /trips/{id}/workspace` that returns the header, counts and the first tab's data in one
  transaction; each tab loads its own data when opened (fits the README **L3** `RecordLayout` tabs). Every section gets
  the kit trio skeleton / data / inline `ErrorState` with Retry. The web turns an API 429 into an in-shell kit state
  ("Too many requests in a minute, retrying in 20 s") instead of a bare page. The member limit stays an admin setting.

### X-2. Selects that save on change, with no confirm and no Undo (medium, S)

- Trip header: "Waiting on" (`components/pipeline/TripPanel.tsx:214-226`) and, for the owner, "Owner"
  (`:229-243`) call `PATCH`/`POST` from `onChange`. Tasks, team view: the assignee select of every row
  (`components/workflows/TasksBoard.tsx` `Line`, `onChange={(e) => void onRun("PATCH", …)}`). Arrow keys on a
  focused native select change the value in Chromium on Windows, so a keyboard user moving through the options
  reassigns a task on every key press ([WCAG 2.2 SC 3.2.2 On Input](https://www.w3.org/WAI/WCAG22/Understanding/on-input.html)
  covers the context-change side; here the cost is a silent data change). The board's stage moves already show an
  Undo toast (`BoardView.tsx:118-125`); these do not, and the Lost trip still offers "Waiting on" as editable
  (b2-assistant-trip-1440-light-header (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-assistant-trip-1440-light-header.webp`)).
- Do: a kit `InlineSelect` that commits on close / Enter, shows "Saved · Undo" for 10 s through the kit toast (the
  board's pattern, made shared), and is read-only on closed records. Same component for every "assign" and "status"
  select across the CRM.

### X-3. Two filter patterns in one batch, one of them without a visible selected state (medium, S)

- Calendar: the month links, "My trips / Whole agency" and the 8 kind filters are plain underlined links whose state
  is only `aria-current` (`app/(crm)/calendar/page.tsx:98-122`); the only CSS for `aria-current` targets nav items
  (`app/globals.css:54-57`). With `?scope=agency&kinds=departure,payment_due` the page looks exactly like the default
  (b2-owner-calendar-agency-kinds-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-calendar-agency-kinds-1440-light.webp`) vs
  b2-owner-calendar-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-calendar-1440-light.webp`)): the user cannot tell which
  filters are on. Pipeline uses its own `Chip` (`BoardView.tsx:322-333`, gold border when on), Tasks uses the CRM
  `FilterTabs` (`TasksBoard.tsx:208`), and the kit `SegmentedControl` / `FilterBar` patterns proposed in README **M4**
  exist for none of them.
- Do: one kit `FilterChips` (toggle chips with check mark + count, `aria-pressed`) and one kit `SegmentedControl` for
  exclusive scopes ("My trips | Whole agency", "Anyone | Mine"), both URL-driven; the calendar, pipeline and tasks use
  them; phone mode per README **M4** (one "Filters (n)" button).

### X-4. Pipeline and task thresholds are constants, and one is printed in a task title (medium, S)

- Quiet after **3 days** (`api/app/stages.py:88`, again in `api/app/reports/queries.py:18`), the Proposal gate at
  **80 %** Stage 2 (`api/app/intake/completeness.py:29`, copied into `lib/pipeline.ts:86`), reply to a new inquiry
  within **2 hours** (`api/app/intake/process.py:60`), morning digest at **07:00** (`api/app/workflows/tick.py:75`). The
  standing rule says every threshold is editable in admin settings. The reply window is also baked into the task
  title "Reply within 2 h" (`lib/i18n.ts:491`), which stays on a task that is **17 days** late
  (b2-owner-tasks-team-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-tasks-team-1440-light.webp`)), and the digest hour into
  "Each member gets one e-mail at 07:00" (`lib/i18nWorkflows.ts:67`).
- Do: agency pipeline settings (Settings › Pipeline, with platform defaults in CIS admin): quiet days, Stage 2 gate,
  first-reply hours, digest hour; the web reads the gate from the board payload instead of its own copy; the task
  title becomes "Reply to the new inquiry" with the due time beside it.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables/lists, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean
is over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/pipeline` | 3 | 2 | 3 | – | – | 3 | 2 | 3 | 3 | 3 | **2.8** |
| `/pipeline/[tripId]` | 2 | 2 | 2 | 2 | – | 2 | 3 | 3 | 2 | 3 | **2.3** |
| `/pipeline/[tripId]/proposal/[proposalId]` (published) | 3 | 3 | 3 | 3 | – | 3 | 3 | 3 | 2 | 3 | **2.9** |
| `…/proposal/[proposalId]/text` | 3 | 3 | 3 | 3 | – | 3 | 3 | 3 | 2 | 3 | **2.9** |
| `/tasks` | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 4 | 2 | 4 | **3.0** |
| `/inbox` | 3 | 3 | 3 | 3 | – | 2 | 3 | 4 | 2 | 3 | **2.9** |
| `/calendar` | 3 | 3 | 2 | – | – | 2 | 2 | 4 | 3 | 2 | **2.6** |

### 1. `/pipeline` — the board (score 2.8)

Shots: b2-owner-pipeline-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-pipeline-1440-light.webp`),
b2-owner-pipeline-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-pipeline-390-light.webp`),
b2-assistant-pipeline-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-assistant-pipeline-1440-light.webp`) (90 trips). Owner, agent
and assistant checked; `?owner=me&waiting_on=agency` also. axe: shell + `scrollable-region-focusable` (filtered).
Already known, not repeated: chip walls, no value or column total, uppercase badges (F7, **M8**, **[AA-1199 Q11]**).

Top issues (new):
1. **Moving a card needs a mouse drag** (high, S). Cards are `draggable` links (`BoardView.tsx:345-357`) and the
   column menu moves only a whole column (`:261-287`); there is no "Move to…" on a card, so keyboard, screen-reader and
   touch users must open the trip to move it. The hint "Drag a card to another column" (`lib/i18n.ts:385`) is shown on
   phones too (b2-owner-pipeline-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-pipeline-390-light.webp`)), where HTML5
   drag-and-drop on touch is unreliable. [WCAG 2.2 SC 2.5.7 Dragging Movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html)
   asks for a single-pointer way on the same function.
2. **Two of seven stages are off-screen with no cue** (medium, S): columns are `minmax(250px, 1fr)` in a horizontal
   scroller (`BoardView.tsx:186`); at 1440 Inquiry-Booked show, "Pre-departure" is cut, "Travelling" is hidden, and
   nothing says so (b2-owner-pipeline-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-pipeline-1440-light.webp`)). Empty
   columns (Qualifying, Pre-departure) take the same 250 px as full ones.
3. **Columns grow with the page** (medium, M): the assistant's Inquiry column holds 68 cards and the page is
   **7,956 px** tall (axe JSON `height_px`); the column headers scroll away, there is no search or sort inside the
   board, and Booked sits next to a 68-card column.
4. **"Me" and "Mine" are two different filters** (medium, S): "Waiting on: Me 3" means the agency must act;
   "Owner: Mine" means trips I own (`BoardView.tsx:152-181`). Zero-count chips stay ("AA 0", "Supplier 0"); the three
   issue toggles have no counts. At 390 the filters take four rows before the first card.
5. **Booked trips still speak lead language** (low, S): "Asia, 3 nights" departs 3 Dec (in two days) and shows
   "REPLY OVERDUE" and "QUIET 17 D" but no departure countdown or readiness (passport / rooming).
6. **Column menu target 22 × 14 px** with `role="menu"` inside a `<details>` and no arrow-key handling
   (`BoardView.tsx:264-268`).

Redesign idea: **a board that works without a mouse, with list view as twin.** Header: title, primary "New trip",
a segmented "Board | List" switch, search box, and one filter row from X-3 ("Needs me · Waiting on client · Mine ·
Issues (2)"). Board: stage columns at a fixed 280 px with collapsed empty columns (a 40 px rail with the stage name
and 0), sticky column headers with count + USD total (**M8**), each column scrolling on its own after 10 cards with
"Show all 68 in list". Card: title, client · departure date, value, one urgency chip, owner avatar, and a "⋯ Move to"
menu (keyboard and touch) beside the drag handle. Booked and later stages show "Departs in 2 days" and a readiness
dot instead of reply chips. List view: kit `DataTable` with the same filters, sortable by stage, due, value, departure.

### 2. `/pipeline/[tripId]` — trip workspace (score 2.3)

Shots: b2-owner-trip-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-trip-1440-light.webp`) (5,156 px),
b2-owner-trip-1440-light-header (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-trip-1440-light-header.webp`),
b2-owner-trip-1440-light-proposal-card (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-trip-1440-light-proposal-card.webp`),
b2-owner-trip-390-light-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-trip-390-light-top.webp`) (7,389 px in all),
b2-assistant-trip-1440-light-header (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-assistant-trip-1440-light-header.webp`). Owner, agent and
assistant checked (agent: no owner select; assistant: no Money card, no Delete). axe: shell + 3 gold links. Already
known: one long column (F3, **L3**), UUIDs in tag reasons (**[AA-1200 Q10]**), `window.confirm` delete (**M11**,
`TripPanel.tsx:301`), native date inputs showing `01/13/2027` on an EN (AU) agency (F10, **M7**). Reads and silent
cards: X-1; selects: X-2.

Top issues (new):
1. **Two primary stage buttons, one of them backwards** (high, S): "Move to Qualifying" and "Move to Booked" are both
   solid gold on a Proposal-stage trip (`TripPanel.tsx:258-268` renders every allowed move as `variant="primary"`).
   Nothing shows that Qualifying is a step back; the page has 4 solid primaries in all (moves ×2, "Save rooming
   list", "Send"; axe JSON `solid_primary_buttons`). There is no stage stepper, so the only stage cue is a small
   "PROPOSAL" badge.
2. **A second proposal editor under a sent proposal** (high, M): the Proposal card shows "Version 1 · SENT · 220.00
   USD · Open builder", then an empty "Proposal text (what the client reads)" box with empty Total and Deposit and
   "Save draft" (b2-owner-trip-1440-light-proposal-card (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-trip-1440-light-proposal-card.webp`)).
   Two ways to make a proposal on one card, one of them blank beside a 220 USD sent version; an agent cannot tell
   which one the client sees.
3. **Overdue tasks look like any task** (medium, S): the Tasks card lists "URGENT … due 16 Nov 2026" and "Follow up …
   due 18 Nov 2026" on 1 Dec with no overdue marker or lateness
   (b2-owner-trip-1440-light-header (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-trip-1440-light-header.webp`)); `/tasks` files the same
   tasks under "Overdue".
4. **Header repeats the title** (low, S): the `h1` "Tropical Jewels: Bohol, Dumaguete and Siquijor — 6 Days" is
   followed by the source line "AA TOUR · Tropical Jewels: Bohol, Dumaguete and Siquijor — 6 Days · Departs …"
   (`TripSourceLine`), then two badge rows and the action row: five lines before any content.
5. **Empty cards with no text** (low, S): "Inquiry answers" renders a titled empty box (header shot); "Activity" holds
   one line; together with 30 headings (axe JSON `headings`) the page reads as a form index.

Redesign idea: **a trip record with a stage stepper and tabs** (README **L3** `RecordLayout`, applied here first).
Header band: title, client · party · dates on one line, a 7-step stage stepper with the current stage filled,
one primary "Move to Booked" (the next forward stage), and "More ▾" holding Back to Qualifying, Mark as lost, Cancel
trip, Delete. Left rail: trip facts, owner and waiting-on (X-2 `InlineSelect`), travellers with Reveal, tags. Centre
tabs: Overview (next actions: overdue tasks first with "3 days late", Stage 2 completeness, the latest message) ·
Conversation (mail + WhatsApp/SMS in one thread) · Proposal (versions list, one "Open builder", no inline text editor)
· Money (invoices, P&L, supplier bills) · Travel (passports, rooming, vouchers, visas, PDFs, signed documents) ·
Activity. Each tab loads on open (X-1). Phone: stepper becomes "Stage 3 of 7 · Proposal", tabs scroll.

### 3. `/pipeline/[tripId]/proposal/[proposalId]` — day-list builder (score 2.9)

Shots: b2-owner-proposal-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-proposal-1440-light.webp`) (sent version),
b2-owner-proposal-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-proposal-390-light.webp`),
b2-assistant-proposal-1440-light-header (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-assistant-proposal-1440-light-header.webp`) (accepted
version, 8 days). Owner, agent (net and margin shown) and assistant (sell only) checked. The draft state, the
supplier / catalogue drawer and the five Save buttons were not reachable without a write (F10, **M7** cover the
draft). axe: shell + 2 gold links; no `h1` **[AA-1199 Q6]**.

Top issues (new):
1. **The assistant is told about a margin it may not see** (medium, S): the header shows "Sell · Pay on arrival ·
   Deposit" (net and margin hidden for the assistant, `BuilderPage.tsx:413-414`) and then the warning "SOME ITEMS HAVE
   NO NET COST (MARGIN INCOMPLETE)" (b2-assistant-proposal-1440-light-header (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-assistant-proposal-1440-light-header.webp`)):
   `view.checks.warnings` is rendered for every role (`BuilderPage.tsx:424-435`, message `lib/i18n.ts:2517`). Filter
   money warnings by `seesMargin(role)` in the API, which already strips the amounts.
2. **The first panel is a 250 px empty map with operator copy** (medium, S): "Map not set up yet. The trip map
   appears here once the map service is set up for this workspace." (`lib/i18nBuilderMap.ts:9`) on both agencies.
   Agencies cannot set up the map service; on Dev it pushes the days below the fold at 390. Show a one-line notice in
   the header (or nothing) and give the days the space.
3. **A warning with no way to act** (medium, S): "AA PRICES EXPIRED: REFRESH THEM" on a published version, twice
   (header and the option, `BuilderPage.tsx:288`, `lib/i18n.ts:2504`), but a published version cannot be refreshed; the
   way is "New version from this". Say so: "AA prices expired. Start a new version to refresh them →".
4. **Time zones as IANA ids** (low, S): "Day 1 · 13 Jan 2027 · Asia/Ho_Chi_Minh (UTC+07:00)" (`BuilderPage.tsx:525`)
   and, on a draft, a free-text "tz" input with `maxLength={64}` (`:553`). Show "Vietnam time (UTC+7)" and pick from a
   kit time-zone select.
5. **Source text pasted as is** (low, M): the Included list shows the AA tour's raw lines with " / " separators and
   ". ." ("provided for a minimum of 4 full paying person. ."); the same text goes to the client (page 4).

Redesign idea: **a three-pane builder with one status bar.** Top bar (sticky): "Version 1 · Sent 14 Nov · Viewed
once", totals (role-filtered), checks as one "2 issues" button opening a list where each issue has its action
("Start new version"), and the single primary ("Publish" on a draft, "New version from this" on a sent one). Left:
the day list with a done tick per day (README benchmark: Wetu). Centre: the selected day's blocks and options. Right:
the map when configured, otherwise the catalogue / supplier drawer docked. Settings (rooms, discount, schedule,
terms) move into a "Pricing and terms" tab with one sticky "Save changes" (**M7**).

### 4. `/pipeline/[tripId]/proposal/[proposalId]/text` — text proposal (score 2.9)

Shots: b2-owner-proposal-text-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-proposal-text-1440-light.webp`); the assistant
was also checked (same layout, the "Send by e-mail" button is not solid for the assistant's accepted version). axe:
shell + 1 gold link; no `h1` (the title is a `<strong>`, `components/proposals/TextProposalPage.tsx:145`) **[AA-1199 Q6]**.

Top issues (new):
1. **The client-facing text carries a past due date and template plurals** (high, S): "Instalment 1: 88.00 USD due
   14 Nov 2026" in a preview taken on 1 Dec, "Rooms: double (2 adult(s))" (`api/app/proposals/text_render.py:59`,
   golden files `api/tests/unit/golden/text_proposal_*_en.txt:3`), and the source's ". ." This is what "Send by
   e-mail" sends. The builder's past-date issue is known (F10); here it reaches the client.
2. **"Send by e-mail" is the primary on a version already sent** (medium, S): the note "This version was sent
   already: the client has its link, so the text carries none" sits just above a solid "Send by e-mail". Label it
   "Send again" and say what the client will get.
3. **The preview is a fixed-height inner scroller** (medium, S): the message is cut at "Instalment 1: 88.00 USD
   due 14 Nov 2026" with 300 px of empty page below; the reader scrolls inside a box to check what will be sent.
4. **"Price reference f6d51f041b0b"** (low, S): a hash in the header (`lib/i18n.ts:2550`,
   `TextProposalPage.tsx:147-148`); keep it in a tooltip or the Activity.
5. **Format is a radio, language and template are selects that reload the preview on change** (low, S): fine for a
   preview, but three controls of three kinds for one choice "what to send".

Redesign idea: **a send dialog with a real preview.** Left column: To (the lead's channel, masked), Channel (E-mail
| WhatsApp segmented), Language, Template, and a checks list ("Instalment 1 due date is in the past → Edit in
builder", "Link already sent"); right column: the message rendered as the client will see it (e-mail frame or
WhatsApp bubble), full height. One primary at the bottom: "Send e-mail" / "Copy for WhatsApp" / "Send again", with
Undo for 10 s as today.

### 5. `/tasks` — my tasks, team, done (score 3.0)

Shots: b2-owner-tasks-team-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-tasks-team-1440-light.webp`),
b2-owner-tasks-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-tasks-390-light.webp`),
b2-owner-tasks-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-tasks-1440-dark.webp`) (dark capture of the batch). Owner (mine,
team, done) and assistant checked. axe: shell + up to 13 gold trip links **[AA-1199 Q3]**. Thresholds: X-4;
assignee selects: X-2.

Top issues (new):
1. **Overdue says when, not how late** (medium, S): all 13 team tasks sit in one "OVERDUE (13)" panel, each with an
   absolute time "13 Nov 2026, 7:24 pm GMT+7" (`formatInstant`, `TasksBoard.tsx` `Line`); the oldest (18 days) and
   the newest (7 days) look the same, and the list is not grouped by person in the team view.
2. **Rows cannot be told apart** (medium, S): the owner's three tasks read "URGENT · Adventure Asia no longer offers
   an AA tour of this trip … · Tropical Jewels: Bohol, Dumaguete and Siquijor — 6 Days · 16 Nov 2026"
   three times (b2-owner-tasks-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-tasks-1440-dark.webp`)): three trips share the
   title and the row shows only the title. Add the client and the departure date.
3. **An owner setting on the work list** (low, S): the "Morning digest" switch and its explanation sit between the
   tabs and the list (`TasksBoard.tsx:215-230`), for the owner only, and fix 07:00 (X-4). It belongs in Settings ›
   Notifications.
4. **"CRM" as a source** (low, S): system tasks carry a "CRM" chip (`lib/i18nWorkflows.ts:62`), which says nothing in
   the CRM; "Automation", "AA EVENT" and "CRM" chips repeat on every row.
5. **Done has no Undo** (low, S): "Done" posts and refreshes (`TasksBoard.tsx` `run`); a mis-click needs the Done tab
   and "Reopen".

Redesign idea: **a task inbox.** Left: views "My tasks · Team · Done" with counts, and in Team a per-person list.
Main: a kit `DataTable` (checkbox, task, trip · client · departure, due as "18 days late" in red / "today 15:00",
assignee avatar, source icon), grouped Overdue / Today / Next 7 days / Later with sticky group headers, bulk "Mark
done" and "Assign to…", row click opens the trip on the Overview tab with the task highlighted. Primary "New task"
in the page header. Done shows a 10 s Undo toast. The digest moves to Settings with an editable hour.

### 6. `/inbox` — unmatched conversations (score 2.9)

Shots: b2-owner-inbox-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-inbox-1440-light.webp`) (empty),
b2-assistant-inbox-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-assistant-inbox-1440-light.webp`) (6 rows; addresses replaced,
the phone number blurred). axe: shell only. "Open" was not pressed (an audited read); the opened state was read in
code (`components/mail/UnmatchedInbox.tsx:60-115`).

Top issues (new):
1. **Contact details in clear here, behind an audited Reveal on the trip** (medium, S): the Inbox rows show the
   sender's full e-mail address and phone number (`UnmatchedInbox.tsx:29`, `c.sender`), to an assistant, while the
   trip page shows "E-mail •••••• Reveal" and "Each reveal is recorded in the access log"
   (b2-owner-trip-1440-light-header (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-trip-1440-light-header.webp`)). An unknown sender has
   to be identified, so some detail is needed; the product should decide once (for example masked local part
   `j•••@gmail.com` with Reveal, or clear only for unmatched senders) and say it on the page.
2. **"2 messages", one shown** (medium, S): "Open" shows only the first inbound message
   (`UnmatchedInbox.tsx:78`, `thread.messages.find((m) => m.direction === "in")`), so a reply in the thread is never
   visible before linking.
3. **One label for two actions** (low, S): the search submit and each search result both read "Link to client"
   (`UnmatchedInbox.tsx:93-104`, `lib/i18n.ts:1900`); the first only searches.
4. **The page says "Mail"** (low, S): subtitle "Mail that could not be matched…" (`lib/i18n.ts:1898`) above WhatsApp
   and SMS rows. The empty state is a grey sentence, not the kit `EmptyState` (`UnmatchedInbox.tsx:128-133`), on an
   otherwise blank page (b2-owner-inbox-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-inbox-1440-light.webp`)).
5. **No way out for noise** (low, M): no "Create client from sender", "Not a client / dismiss" or spam action; test
   probes from October still sit at the top.

Redesign idea: **a two-pane triage inbox.** Left: the unmatched list (channel icon, sender masked per decision 1,
subject, preview, age) with filters All · E-mail · WhatsApp · SMS. Right: the whole thread, then a "Match" box with
three outcomes: "Link to existing client" (search with results as rows), "Create client and trip" (prefilled from the
sender), "Dismiss" (with reason, recoverable for 30 days, window an admin setting). Empty state: kit `EmptyState`
"All mail is matched", with a link to Settings › Mailbox to check forwarding.

### 7. `/calendar` — month agenda and calendar feeds (score 2.6)

Shots: b2-owner-calendar-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-calendar-1440-light.webp`) (default),
b2-owner-calendar-agency-kinds-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-calendar-agency-kinds-1440-light.webp`)
(`?scope=agency&kinds=departure,payment_due`), b2-owner-calendar-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-calendar-1440-dark.webp`).
Owner, agent and assistant checked; 390 also. axe: shell only; 13-16 targets under 24 px (the filter links). Invisible
filter state: X-3.

Top issues (new):
1. **The owner's default view says "Nothing this month" while a trip departs in two days** (high, S): the page opens
   on "My trips" (`calendar/page.tsx:66`), which leaves out unassigned trips; "Whole agency" shows the 3 Dec
   departure of "Asia, 3 nights". The empty state ("No departures, due dates, tasks or calls fall in this month",
   `lib/i18n.ts:2879`) does not hint that the agency has events. Default the owner to the whole agency (or include
   unassigned trips in "mine"), and let the empty state say "1 event in the whole agency → Show".
2. **An agenda, not a calendar** (medium, M): one list of days with events; no month grid, week view or "today"
   marker beyond a darker date heading (`calendar/page.tsx:135`); prev / next are text links 18-20 px tall.
3. **Heading levels skip** (low, S): day headings are `h3` directly under the `h1` (the agenda `Panel` has no title,
   `calendar/page.tsx:126-130`; axe JSON `headings`: H1 Calendar → H3 3 Dec 2026 → H2 Subscribe…).
4. **The month is chosen in UTC** (low, S): `thisMonth = new Date().toISOString().slice(0, 7)` (`calendar/page.tsx:67`)
   on the server, so between 00:00 and 07:00 Vietnam time on the 1st the page opens on the previous month, although the
   API returns the agency's `timezone` (used at `:159`).
5. **The feed card sits under an empty month** (low, S): "Subscribe in your calendar" and "Team calendar links" take
   more room than the calendar when the month is quiet; they are set up once.

Redesign idea: **a real month view with the agency's timeline.** Header: month name with ‹ › and "Today", a
segmented "Month | Week | Agenda", "Mine | Whole agency" (X-3), kind chips with colour keys matching the event
badges. Month grid on desktop (events as coloured chips, "+3 more"), agenda on phone; departures in the next 14 days
pinned above as "Coming up". The ICS feed and team links move to a "Subscribe" button that opens a drawer (and to
Settings › Calendar), so the page is the calendar.

## Not checked

- The builder in draft state, its supplier / catalogue drawer and map with a token (Dev shows the no-token state);
  the "New task" modal, the column bulk-move and gate dialogs, the Lost and Cancel flows, an opened Inbox thread
  (all need a click that writes or reads an audited thread).
- Vietnamese UI; keyboard paths beyond the first 10 Tab stops; screen reader output.
- The agent's Calendar feed with an existing link (none exists for these identities).

## Sources

- WCAG 2.2: [2.5.7 Dragging Movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html),
  [3.2.2 On Input](https://www.w3.org/WAI/WCAG22/Understanding/on-input.html),
  [2.5.8 Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html),
  [1.3.1 Info and Relationships](https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html) (heading levels).
- Record page pattern and pipeline totals: first pass F3 / F7 sources (HubSpot records, Pipedrive stage totals).
