---
id: OPS-08-s300-uiux-full-crm-web-3-clients-travel-ops
title: "S300 full UI/UX audit: CRM web, batch 3 (clients and travel operations)"
description: "Page-by-page audit of the six client and travel-operations routes of the AA-Partner CRM web (Clients, client profile, duplicate clients, Travelling now, Departures, one departure)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# CRM web, batch 3: clients and travel operations (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 about 13:00-13:30 (UTC+7). Identities from
  `tools/uat/lib/crm-signin.cjs` (password + authenticator read at run time with the MFA admin profile, never
  printed): `A` = owner and `B` = assistant of the synthetic agency "Lữ hành Sen Vàng", `RA` = agent of the synthetic
  "E2E Pilot Rehearsal Travel". Records: client `a23036cb…` (A), departure `2d3f3d0c…` (A, 3 travellers, 2 trips,
  running 27/11-02/12), departure `af6ca5eb…` and client `ae58720d…` (RA).
- **No writes.** Every non-GET request was aborted in the browser; the only POST let through is `POST /clients/search`
  (a read). The relation search on the profile is a GET. Stopped at the confirm step: "Merge these clients?" (dialog
  open, Merge not pressed), Reveal (reason step open, Show not pressed), identity Edit (form open, Save not pressed),
  "Add a group cost" (form open, Add cost not pressed). Not pressed at all: "Archive client", Upload, "Add a tag",
  "Download CSV", "Open" in Reach travellers.
- **Captures:** 39 page loads (1440 light every route and state; 390 light for all six; 1440 dark for the client
  profile and the departure; assistant and agent views). One browser at a time (`free -h` before each launch: 4.6-5.9
  GiB available), closed after each run. axe-core 4.11 (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`,
  `best-practice`) on each capture, plus title, `h1`, text under 12 px, uppercase text, targets under 24 px, issue IDs,
  snake_case, currencies, DOMContentLoaded / network-idle, a layout-shift observer on the departure page and a
  keyboard check of Reveal. A first pass of the 390/dark/assistant runs hit **HTTP 429 `rate_limited`** on the page
  itself (`{"error":"rate_limited"}` as the whole body); those loads were retaken with pauses and are left out of the
  JSON. Compact results (no page text, no e-mail addresses):
  [crm-web--batch-3-clients-and-travel-operations.axe.json](crm-web--batch-3-clients-and-travel-operations.axe.json).
  Key shots: `../shots/crm-web/b3-*.webp` (25 files, 22-159 KB).
- **Code:** AA-Partner `origin/main` `a42e67ce` (exported with `git archive` to the scratchpad; the local checkout is
  `af2f652c`). Paths below are relative to `apps/AA-Partner/web/` unless they start with `api/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md): **F11** Clients is a bare list
  with an inverted primary), the README plan ([../../README.md](../../README.md) §5: **M7** CRM forms, **M8** Clients
  as `DataTable`, **L3** record layout, **Q13** table chrome on short tables), the system inventory
  ([../system/inventory.md](../system/inventory.md) rows 191-192 and **K5**: CRM `PageTitle` / `Panel` instead of kit
  `PageHeader` / `Section`) and batch 1 ([crm-web--batch-1-entry-home-and-help.md](crm-web--batch-1-entry-home-and-help.md):
  shell contrast, X-1 silent panel failures, X-3 forbidden/not-found). Already filed, tagged and not argued again:
  **[AA-1199]** (Q4 sidebar group titles, Q6 tab title / `h1`, Q8 route loading/error, Q11 uppercase),
  **[AA-1200]** (copy Q9/Q10), **[AA-1201]** (type/spacing tokens, lint, axe/Web Vitals in CI).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every route at 1440 light, owner (16 captures incl. dialog, reveal, edit, add-cost states) | `color-contrast` serious **5 nodes, all in the shell**: the sidebar group titles CRM / Money / Grow / Apps **[AA-1199 Q4]** and the agency card role line "Owner · Test agency" 11 px `#8A929D` (4.06:1 light, 4.49:1 dark; batch 1 X-section, same node) |
| Assistant (B) and agent (RA) at 1440 light | same rule, 4 nodes (one group fewer in their nav) |
| 1440 dark (client profile, departure) | same rule, 6 nodes; the sampled ones are the shell nodes above |
| 390 light (all six routes) | **none** (sidebar off-canvas) |
| Page content (all captures) | **none**: no rule fired on the content area of any page in this batch |

axe passing hides real problems that these tags do not test, measured here instead:
- **Focus is lost on Reveal**: Tab to "Reveal", press Enter → `document.activeElement` is `BODY`
  (results `revealFocus`); the button unmounts (`components/clients/RevealField.tsx:72-77`) and nothing receives focus.
  Keyboard and screen-reader users are thrown to the top of the page in the middle of an audited step
  ([WCAG 2.4.3 Focus Order](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html)).
- **Layout shift 0.22** on `/departures/[ref]` (results `departureCls`; roster in place at 2.5 s): "needs improvement"
  band, 0.1 is the good threshold ([web.dev CLS](https://web.dev/articles/cls)). Cause in X-2.
- Text under 12 px: 20 nodes on the profile, 20-27 on the departure, 31-51 on Travelling now, mostly the 11 px
  uppercase `Panel` titles and `Badge`s (`components/PageTitle.tsx:33-41`) **[AA-1199 Q11, AA-1201]**.
- Every tab is titled "Adventure Asia Partner" **[AA-1199 Q6]**. No horizontal overflow on any capture.

## Batch-wide findings (new evidence)

### X-1. Raw IDs where people expect names (high, S)
- `/departures/[ref]`: the `h1` is **"Departure 2d3f3d0c-f10f-44f9-8709-e7a2f5396080"**, two lines on a phone
  (b3-departure-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-1440-light.webp`),
  b3-departure-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-390-light.webp`)); source `departure.title: "Departure {ref}"`
  (`lib/i18nFinance.ts:115`) fed the URL ref (`app/(crm)/departures/[ref]/page.tsx:35,53`). The departure's real name
  ("Tropical Jewels: Bohol, Dumaguete and Siquijor — 6 Days · 27 Nov – 2 Dec") sits below as a 14 px `<strong>`
  (`components/travelOps/DepartureRoster.tsx:76`).
- `/travelling` → Reach travellers: each hidden row reads **"Hidden · e2e5ac3d"**, the first 8 hex of the traveller id
  (`components/duty/ReachList.tsx:76`) (b3-travelling-reach-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-reach-1440-light.webp`)).
  Six rows of hex give the member nothing to choose by; "Hidden" + trip title + "lead / traveller 2" would.
- `/travelling`: region **"PH · 6 travellers"** next to "Vietnam · 7 travellers": the region names are a hand list of 8
  countries (`lib/duty.ts:114-120`, `KNOWN_REGIONS` without PH) and anything else falls back to the raw code.
- Do: departure title = departure name + dates (ref only in a copy-able meta line); hidden rows labelled by trip and
  position; region names from `Intl.DisplayNames(locale, { type: "region" })` (no hand list, any ISO code). Extends
  first pass/README "UUID instead of tour name" (Q10) to new places. Not filed.

### X-2. Client-side sections fail silently and pop in late (high, S)
- The roster is fetched in the browser after the page renders; on failure it renders **nothing**:
  `if (stopped || !res.ok) return;` then `if (!view) return null;` (`DepartureRoster.tsx:43,52`). With the roster
  call faked to 500 in the browser, the page shows P&L tiles and costs and no hint that the roster, the manifest and
  the passport warnings are missing (b3-departure-roster-error-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-roster-error-1440-light.webp`)).
  While loading it is also `null`, so the roster, three tiles and the manifest (about 650 px) appear above content the
  user is already reading: the 0.22 layout shift above.
- Same pattern on the profile's relation search, which fails into an empty result (X-3), and on the manifest download
  error (`DepartureRoster.tsx:145`, a plain `<span>` with no `role="alert"`).
- Do: render the roster on the server with the P&L (`Promise.all`, as the page already does for P&L + suppliers), or
  keep it client-side behind a kit skeleton of fixed height and an inline kit `ErrorState` with Retry. Same rule as
  batch 1 X-1 (Home panels); section level, not the route `error.tsx` of **[AA-1199 Q8]**. Not filed.

### X-3. Adding a relationship cannot work (high, S, live + code)
- Profile → Relationships: typing "Linh" (several "Linh …" clients exist) and pressing Search shows nothing, no error
  (b3-client-relation-search-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-relation-search-1440-light.webp`)). The page sends
  **`GET /bff/travelers?q=…` → 422** (captured, results `bffAnswers`): `findRelation()` builds
  `travelers?q=${encodeURIComponent(relQuery)}` (`components/clients/ClientProfileView.tsx:97-101`), and the API refuses
  any `q` on GET by design, "search with POST … (the term stays out of URLs)" (`api/app/routers/travellers.py:191-192`).
  The UI then sets an empty list, so the picker never appears and "Add relation" is unreachable.
- It also breaks the privacy rule the directory follows (comment `app/(crm)/clients/page.tsx:3-4`): the search term
  (a name, e-mail or phone) is put in a URL, where proxy and access logs keep it.
- Do: call `POST travelers/search` with `{ q }`, show "No client matches" / the API error inline, and add an E2E step
  "link two clients" (the current suite clearly does not cover it). This is a functional bug, not only UI.

### X-4. Thresholds and limits hard-coded in the page (medium, S)
- "Opening more than 5 travellers at once needs a reason" and "Needed for more than 5 travellers or with dietary or
  mobility. Counts in your hourly limit." come from `REASON_THRESHOLD = 5` (`lib/duty.ts:104`) and
  `MANIFEST_REASON_THRESHOLD = 5` (`lib/travelOps.ts:246`), two copies of the same number; the travel window choices are
  `WINDOWS = [1, 7, 14]` with 7 as default (`lib/duty.ts:107`, `app/(crm)/travelling/page.tsx:25`). Standing rule: every
  threshold editable in admin settings. The hourly limit is not shown anywhere before it bites.
- Do: one setting per limit (agency-level where the business owner allows, platform default in CIS settings), read
  by the API and returned with the view (`reason_threshold`, `reveal_quota_left`), so the UI shows "4 of 20 opens left
  this hour" instead of a fixed sentence.

### X-5. One page family, four looks (medium, M)
- In one batch: filters as accent chips (`/clients`, `app/(crm)/clients/page.tsx:24-32`), plain underlined links
  with no visible active state (`/travelling`, `travelling/page.tsx:43-49`; only `aria-current`), kit underline tabs
  (`/departures`, `FilterTabs`) (b3-travelling-reach-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-reach-1440-light.webp`)
  vs b3-departures-all-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departures-all-1440-light.webp`)); back links "← Back to
  clients" (profile, a 1,080 px-wide link, `ClientProfileView.tsx:106-108`) vs "← Clients" (duplicates,
  `duplicates/page.tsx:23-25`); lists as `<ul>` cards (Clients, Travelling) vs kit `DataTable` via `ReportTable`
  (Departures, roster). 86 inline `fontSize` declarations with 8 sizes (11.5-24 px) across the batch's 11 files, 15 raw
  `<input>` and 8 raw `<select>` (profile, documents, new client, search).
- Do: covered by **[AA-1201]** (tokens + lint), inventory **K5** (`PageHeader`/`Section`) and README **M7** (kit
  form controls); new here: the kit needs one **`FilterBar`** (segmented control per dimension + chips for tags) and
  `PageHeader` gets a `back` prop, so the three list pages and two record pages share one pattern.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean
is over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/clients` | 3 | 2 | 3 | 3 | 2 | 3 | 3 | 3 | 3 | 2 | **2.7** |
| `/clients/[travelerId]` | 2 | 2 | 2 | 2 | – | 2 | 2 | 3 | 3 | 2 | **2.2** |
| `/clients/duplicates` | 3 | 2 | 3 | – | – | 3 | 3 | 4 | 3 | 3 | **3.0** |
| `/travelling` | 3 | 3 | 2 | 3 | 3 | 3 | 3 | 3 | 2 | 2 | **2.7** |
| `/departures` | 3 | 4 | 3 | – | 4 | 3 | 3 | 4 | 2 | 4 | **3.3** |
| `/departures/[ref]` | 1 | 2 | 2 | 3 | 3 | 1 | 3 | 3 | 2 | 3 | **2.3** |

### 1. `/clients` — client directory (score 2.7)

Shots: b3-clients-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-clients-1440-light.webp`),
b3-clients-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-clients-390-light.webp`),
b3-clients-search-empty-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-clients-search-empty-1440-light.webp`). axe: shell only.
Already known, not repeated: bare `<ul>` without headers/sort/count, "Search" primary vs "+ New client" secondary,
duplicates link styled as a chip (first pass **F11**, README **M8**).

Top issues (new):
1. **Only the name is clickable** (medium, S): the row card is 33 px tall and full width, but the link is the name
   text only, 148-185 × 21 px (results `smallTargets`; `app/(crm)/clients/page.tsx:139`). The metadata on the right
   ("e-mail on file · 1 trip · Sample data · Dec 1, 2026") is not a target, and the 21 px height is under the 24 px
   target minimum ([WCAG 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)).
2. **Metadata without labels** (medium, S): "Sample data" and "Imported" are the lead source, but nothing says so
   (`page.tsx:142-147`); "phone on file" / "e-mail on file" is the only contact hint. In a table these become column
   headers (M8); until then the lead source needs its label.
3. **Two filter dimensions look like one row of toggles** (medium, S): Active/Archived and Everyone/Only mine are four
   identical chips side by side, then "Duplicate clients" (a navigation link) in the same row, then a second row
   "Tag: Any tag · Ready to travel again · **Tag these**", where "Tag these" is a bulk action styled as a filter chip
   (`page.tsx:83-119`) (b3-clients-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-clients-1440-light.webp`)). It also stays offered
   on an empty search result (b3-clients-search-empty (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-clients-search-empty-1440-light.webp`)),
   where it would tag nothing.
4. **Search is exact, and you only learn it after a miss** (medium, S): the placeholder says "Exact e-mail, phone with
   country code (+…) or whole names"; the miss says "No client matches. Search is exact: …" with no next step
   (`page.tsx:125-126`). Offer "Add '<term>' as a new client" (prefilled `NewClientForm`) and "Clear search" in the
   empty state; the global top-bar search ("Search clients, trips, bookings") behaves differently, which adds to the
   surprise.
5. **Paging without a count** (low, S): 50 rows then "Next" only (`page.tsx:160-171`); no "1-50 of N", no page
   number. The privacy design (names only, list view audited) does not forbid a count.

Redesign idea: **a contact directory that reads like a table and acts like a start point.** Page header "Clients"
with primary **New client** (opens a side drawer: name, e-mail, phone; duplicate check inline with "Open existing").
One search field across the top with a mode hint chip ("Exact match: name, e-mail or +phone"). A kit `FilterBar`:
Status (Active | Archived) · Owner (Everyone | Mine) · Tag (menu). A notice row only when there are pairs:
"2 possible duplicates · Review". Kit `DataTable`: Name · Contact on file (icons) · Trips · Last trip · Source · Added,
whole row clickable, "1-50 of 312", bulk select → "Tag selected". On a phone: name + one meta line per row.

### 2. `/clients/[travelerId]` — client profile (score 2.2)

Shots: b3-client-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-1440-light.webp`),
b3-client-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-390-light.webp`),
b3-client-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-1440-dark.webp`),
b3-client-reveal-step-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-reveal-step-1440-light.webp`),
b3-client-edit-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-edit-1440-light.webp`),
b3-client-relation-search-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-relation-search-1440-light.webp`). axe: shell only;
focus loss on Reveal (axe summary). Relation search broken: X-3. Record page as one long column: README **L3**.

Top issues (new):
1. **Profile values break letter by letter** (high, S): "Relaxe / d", "Comfo / rt", "Annive / rsary", "Their / partne /
   r", "Within / a / month" at 1440 and 390 (b3-client-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-1440-light.webp`)). The
   `dl` grid is `max-content 1fr` (`ClientProfileView.tsx:48`), so long terms such as "Interests (codes, comma
   separated)" take the column and the values get about 50 px, then `overflowWrap: "anywhere"` (`:443`) splits words.
   Fix: stack term over value in the panel, or `minmax(0, 45%) 1fr`, and shorten the terms.
2. **Edit shows every field empty** (high, S): identity Edit opens 11 blank inputs, even "Name shown in lists" whose
   value is the page title (b3-client-edit (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-edit-1440-light.webp`)); values are
   write-only by design (`:49`, `:166`). Nothing on the form says "leave blank to keep", and Save with nothing typed does
   nothing and says nothing (`:166-167` sends only when there are changes, no message otherwise). Nationality and
   passport country are free 2-letter text (`:181`), dates are native `type="date"` showing "mm/dd/yyyy" (`:180`, README
   **M7**). Fix: per field "Change…" that opens one input with a "Currently set / empty" hint (keeps write-only), a
   country `Select`, kit `DateField`, and an explicit "Nothing to save" message.
3. **Archive is one click, no confirm, no undo** (medium, S): "Archive client" is a ghost button next to the name that
   posts at once (`:125-136`); archived clients disappear from lists and messaging stops (the code comment at `:124`).
   Merge has a dialog; archive should at least have an Undo toast or a small confirm.
4. **Reveal: lost focus, anonymous buttons, generic error** (medium, S): focus falls to `BODY` after Reveal (axe
   summary); every button is just "Reveal" (`RevealField.tsx:74-76`) so a screen reader hears ten identical buttons
   once fields are filled; a failed reveal says the trip error text `trip.error` (`:101-103`). Fix: move focus to the
   reason select, `aria-label="Reveal e-mail"`, and a reveal-specific error ("Could not open. Try again" / "Hourly
   limit reached, opens again at 14:00").
5. **What matters is at the bottom** (medium, M): order is identity (11 rows, mostly "—"), consent, profile (17 rows),
   health, relationships, trips, documents, tags (b3-client-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-client-390-light.webp`):
   trips at about 2,050 px of 2,631 on a phone). An agent opens a client to see their trips, open tasks and contact
   options; the empty identity rows take the first screen. The document upload form (type select, file input, Upload)
   is always open even with "No documents yet" (`components/clients/DocumentsPanel.tsx:202-237`), and Tags sits outside the 1,080 px grid in a
   full-width panel (`app/(crm)/clients/[travelerId]/page.tsx:44`).
6. **Internal codes shown as content** (low, S): "Interests (codes, comma separated): culture, food", "Country of
   residence (2 letters)" (`ClientProfileView.tsx:218,221`). Labels describe the storage format, not the person.
7. **Not-found has no way on** (low, S): an unknown id renders "This client is not in your agency." as a bare
   `ErrorState` with HTTP 200 (`page.tsx:31-33`), no link back to Clients (batch 1 X-3 `NotFoundState` would cover it).

Redesign idea: **a record page with a header card and tabs.** Header: name, owner (changeable), tags, lead source,
and the actions **New trip** (primary), Message, and a "⋯" menu (Archive with undo, Merge, Export). Left column (wide):
Trips (upcoming first, stage and dates), then open tasks and last messages. Right column (narrow): "Contact and
identity" as one compact list of what is on file with a single "Reveal…" that asks the reason once for the fields
picked (still one audit event per field), Consent, and Relationships. A "Profile" tab holds the bands as chips grouped
Travel style / Budget / Health codes, each group with its own Edit; Documents become a tab with a drop zone. On a phone
the header and Trips come first. This is README **L3** `RecordLayout` applied to the client.

### 3. `/clients/duplicates` — duplicate pairs and merge (score 3.0)

Shots: b3-duplicates-confirm-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-duplicates-confirm-1440-light.webp`),
b3-duplicates-agent-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-duplicates-agent-1440-light.webp`),
b3-duplicates-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-duplicates-390-light.webp`). axe: shell only. The dialog is the kit
`Modal` (good); "MERGE" in capitals **[AA-1199 Q11]**.

Top issues (new):
1. **The owner merges blind** (high, S): each side shows only the name, trip count and date added
   (`components/onboarding/DuplicatesView.tsx:88-93`). For the agent's agency every card reads "Rehearsal Traveller ·
   1 trip · Added Nov 14, 2026" on both sides (b3-duplicates-agent (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-duplicates-agent-1440-light.webp`)).
   Nothing tells which record has the e-mail, the phone, the passport, the open trip or the portal access, which is
   exactly what decides "Keep this one". Show per side: owner, contact on file (icons), last trip with date, documents
   count, portal access, and which fields differ (still no values, so the privacy model holds).
2. **The confirm names only the survivor** (medium, S): "Linh Nguyen rv202611011 stays. The trips, notes … move to Linh
   Nguyen rv202611011, and details Linh Nguyen rv202611011 lacks are filled in." (`onb.dup.confirmBody`,
   `lib/i18nOnboarding.ts:222`; b3-duplicates-confirm (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-duplicates-confirm-1440-light.webp`)).
   With two identical names the dialog cannot show which one goes; give it a two-column "Keeps / Goes to trash" summary
   with the added date and trip count of each.
3. **Clusters shown as pairs** (medium, M): four or more identical clients produce every pair (A-B, A-C, B-C …), so the
   agent sees 6+ pairs of the same people (b3-duplicates-agent (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-duplicates-agent-1440-light.webp`));
   merging one pair silently changes the others. Group into clusters ("4 clients look like the same person") with one
   "Merge into…" choice.
4. **Non-owners learn they cannot act at the end** (low, S): "Only the agency owner merges clients." is the last line,
   after all pairs (`DuplicatesView.tsx:111`). Put it at the top as an info notice with "Ask <owner>".

Redesign idea: **a review queue, one cluster at a time.** Header "Possible duplicates (3)" with progress. Each
cluster is a side-by-side comparison table (rows: added, owner, contact on file, trips, last trip, documents, portal
access; differing rows highlighted), a radio "Keep" per column, primary **Merge into selected**, secondary **Not the
same person** (a decision the system remembers, so the pair stops coming back). After a merge the next cluster slides
in; the confirm dialog repeats the Keeps / Goes summary.

### 4. `/travelling` — travelling now (score 2.7)

Shots: b3-travelling-reach-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-reach-1440-light.webp`),
b3-travelling-reach-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-reach-390-light.webp`),
b3-travelling-agent-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-agent-1440-light.webp`). axe: shell only. Raw ids,
"PH": X-1; the hard-coded 5 and windows: X-4; the window links: X-5.

Top issues (new):
1. **No "all clear" for incidents** (medium, S): with no open AA incident the incident panel renders nothing
   (`components/duty/IncidentPanel.tsx:31`), so the page never confirms the one thing a duty check wants to know. Show
   a quiet line "No open incident on Adventure Asia services · checked 13:05" when the read succeeded, and the panel
   when not.
2. **The page answers "which trips", not "who is where today"** (medium, M): each trip row gives dates, "Day 5" and the
   running services, but the day plan's place appears only when present (`travelling/page.tsx:82`) and is absent on
   every row live; trips titled "Việt Nam, 3 đêm" are listed under **PH** because their running service is in the
   Philippines (b3-travelling-reach-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-reach-1440-light.webp`)), with no word on
   why. The agent's agency shows "Region not known · 1 traveller"
   (b3-travelling-agent (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-agent-1440-light.webp`)).
3. **"Reach travellers here" is a hidden second page** (medium, S): a `<details>` per region holds the field
   checkboxes, the reason select, a full `DataTable` with a Columns button for 6 rows (README **Q13**), and the "Open"
   button only after a row is selected (`ReachList.tsx:176-184`). On a phone it is 1,100 px of controls inside the region
   card (b3-travelling-reach-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-travelling-reach-390-light.webp`)).
4. **Badges carry the status, the colour carries nothing extra** (low, S): "TRAVELLING" green, "BOOKED" blue, "MINE"
   grey, all 11 px capitals; 31 uppercase nodes on the page **[AA-1199 Q11]**.

Redesign idea: **a duty board.** Header "Travelling now · Tue 1 Dec" with the window as a kit segmented control (Today
| 7 days | 14 days). First line: the incident status (all clear, or the open flags with affected trips). Then a compact
table grouped by country: Trip · Lead traveller (hidden until opened) · Day x of y · Today's place · Services running ·
Owner, with "Mine" as a filter rather than a badge; arriving/leaving today highlighted. "Reach travellers" becomes one
action per country (or per selection) that opens a side drawer with the fields, the reason (when the agency's setting
asks for it) and the remaining hourly opens.

### 5. `/departures` — departure list (score 3.3)

Shots: b3-departures-all-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departures-all-1440-light.webp`),
b3-departures-past-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departures-past-1440-light.webp`),
b3-departures-all-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departures-all-390-light.webp`). axe: shell only. The best page of
the batch: kit tabs that keep the URL, a kit table that turns into cards at 390, short subtitle.

Top issues (new):
1. **Past departures still say "Scheduled"** (medium, S): under Past, the 13 Nov and 20 Nov departures (6-day tours,
   ended) read "Scheduled" (b3-departures-past (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departures-past-1440-light.webp`)); the 27 Nov one is
   on day 5 and also "Scheduled" while `/travelling` calls its trips "Travelling". The column shows the Booking feed
   state as is (`app/(crm)/departures/page.tsx:53`), whose vocabulary (scheduled / guaranteed / cancelled) has no
   "running" or "completed". Derive the shown status from the dates + feed state: Scheduled, Guaranteed, Running (day
   5/6), Completed, Cancelled.
2. **"Stage 3" is internal jargon** (medium, S): the column "STAGE 3" with "0 / 2" (`lib/i18nTravelOps.ts:150`, tile
   "Stage 3 complete" `:143`). Agents know it as the traveller-details step only if they read the proposal portal. Say
   "Traveller details 0 / 2" with a tooltip, and colour it when the departure is close.
3. **The title column repeats one tour name** (low, S): the four rows are the same tour, the date is appended at the
   end of a long link (`page.tsx:52`), so the eye has to read to the end of each row to tell them apart. Put the date
   first, in its own column, sortable; the "Departure" cell then reads "27 Nov 2026 · Tropical Jewels …".
4. **Empty upcoming list explains, but no way on** (low, S): code read (`page.tsx:42-43`); the empty state could link
   to AA bookings (where departures come from).

Redesign idea: **a dated manifest list.** Columns: Date (start-end) · Tour · Status (derived, with Running/Completed) ·
Trips · Travellers (adults/children) · Traveller details (progress bar) · Next action (e.g. "2 passports missing").
Default view Upcoming + Running, sorted by date; a "Needs attention" filter for departures within 14 days with missing
details or passports. Row opens the departure.

### 6. `/departures/[ref]` — one departure: roster, manifest, costs and P&L (score 2.3)

Shots: b3-departure-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-1440-light.webp`),
b3-departure-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-390-light.webp`),
b3-departure-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-1440-dark.webp`),
b3-departure-assistant-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-assistant-1440-light.webp`),
b3-departure-addcost-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-addcost-1440-light.webp`),
b3-departure-badref-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-badref-1440-light.webp`),
b3-departure-roster-error-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-roster-error-1440-light.webp`). axe: shell only;
CLS 0.22. UUID title: X-1; silent roster: X-2. Money is USD everywhere (good, `formatMoney` with `base_currency`).

Top issues (new):
1. **The subtitle describes the bottom of the page** (medium, S): under the `h1`, "Costs your agency carries for the
   whole group, shared by traveller over the trips on it." (`departure.subtitle`, `lib/i18nFinance.ts:116`), then the
   roster and the manifest come first; the assistant gets a different subtitle, "Every traveller of your agency on
   this departure." (b3-departure-assistant (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-assistant-1440-light.webp`)). The page was
   a P&L page (AA-1068) and the roster was put on top (AA-1070, comment `[ref]/page.tsx:5-6`) without re-titling.
2. **The same numbers twice** (medium, S): "Travellers 3" is a tile in the roster block (`DepartureRoster.tsx:86`) and
   again in the money tiles (`[ref]/page.tsx:56`); each passport problem shows in the table's Passport column and again
   as a full-width uppercase badge "E2E S262 AA1019 1101023407: NO PASSPORT EXPIRY" (`DepartureRoster.tsx:108-114`),
   which also capitalises the traveller's name.
3. **3 travellers, 2 roster rows** (medium, S): the roster lists 2 rows (both "(lead)") for 3 travellers
   (b3-departure-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-1440-light.webp`)); the unnamed companion does not appear,
   and nothing says "1 traveller without details". A tour leader's list must count to the pax total.
4. **Any ref opens an empty departure** (medium, S): `/departures/NOPE-123` shows "Departure NOPE-123", four zero
   tiles and an active "Add a group cost" (b3-departure-badref (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-badref-1440-light.webp`));
   the ref pattern accepts any 1-80 characters (`[ref]/page.tsx:23`) because an agency may type its own group code. A
   mistyped link and a new own group look the same. Say which it is: "No Adventure Asia departure with this code. Start
   an own group 'NOPE-123'?" with the costs form behind that choice.
5. **Manifest controls always armed** (low, S): the reason select and its note show even when no reason is needed (3
   travellers, no health field), and "Download CSV" is the only solid primary on the page although it is the rarest
   action (b3-departure-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b3-departure-1440-light.webp`)). Show the reason only when the
   chosen columns need it; make the download secondary.

Redesign idea: **a departure record with three tabs.** Header: tour name, dates, derived status ("Running · day 5 of 6"),
departure code as meta, primary **Download manifest** (opens a drawer with columns + reason when needed). Summary
strip once: Travellers 3 (2 adults, 1 child) · Trips 2 · Traveller details 0/2 · Passports 2 issues · Profit 426.84 USD
(owner/agent only). Tabs: **Roster** (every traveller, issues as inline status icons, missing people as "1 traveller
without details"), **Trips** (trip table with revenue/cost/profit), **Group costs** (list + "Add group cost" drawer).
Assistants see Roster and Trips without money. The roster renders on the server with the rest, so nothing shifts.

## Not checked

- Merge, archive, reveal, identity/profile/health save, relation add, document upload/download, tag add, group cost
  add, manifest download and "Open" in Reach travellers (all writes or audited reads; stopped at the confirm step).
- A departure with incidents, rooms or a "guaranteed"/"cancelled" state (none in the E2E data); the incident panel and
  the room column were read in code only.
- The 409 "merge blocked" swap path, the archived-client view and the `/clients?archived=true` list (0 archived).
- Vietnamese UI, keyboard beyond the Reveal check, screen-reader output (no SR run).

## Proposed follow-ups (not filed; for the tech lead)

| # | What | Where | Size |
|---|---|---|---|
| B3-1 | Fix relation search: `POST travelers/search`, inline empty/error, E2E "link two clients" (X-3) | CRM `ClientProfileView` + e2e | S |
| B3-2 | Roster on the server or skeleton + `ErrorState` with Retry; manifest error as `role="alert"` (X-2) | CRM departure | S |
| B3-3 | Names instead of ids: departure title, hidden rows by trip, `Intl.DisplayNames` regions (X-1) | CRM | S |
| B3-4 | Reveal/manifest thresholds, hourly quota and travel windows as settings returned by the API (X-4) | API + CIS/CRM settings | S |
| B3-5 | Client profile: stacked bands (no letter breaks), write-only edit with hints + country/date controls, archive undo, Reveal focus/labels | CRM | S |
| B3-6 | Duplicates: side-by-side comparison, clusters, Keeps/Goes confirm, "Not the same person" | CRM + API | M |
| B3-7 | Departure status derived (Running/Completed), "Traveller details" wording, date column | CRM + API | S |
| B3-8 | Kit `FilterBar` and `PageHeader` back link; CRM list/record pages move onto them (X-5, with K5/M8/L3) | Kit + CRM | M |
