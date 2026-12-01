---
id: OPS-08-s300-uiux-full-content-studio-2-create-content
title: "S300 full UI/UX audit: Content studio, batch 2 (Create and Content)"
description: "Page-by-page audit of the seven Create and Content routes of the AA-Partner Content studio (create redirect, Social posts, Articles, the standalone writer, My Content, Publish, the Facebook guide)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner, aa-cis]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# Content studio, batch 2: Create and Content (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026 12:50-13:40 (UTC+7), headless Chromium (Playwright from
  `tools/uat`), one browser at a time (`free -h` before each launch: 4.0-5.4 GiB available), closed after each run.
- **Identities** (fresh partner sign-in with the MFA admin profile, password and authenticator read at run time, never
  printed; sessions kept in the scratchpad only):
  - `ah-owner` = the `studio` identity (secret `crm/dev/e2e-test-studio/viewer`). **Re-checked: it is still the OWNER
    of "Atlas & Hearth"** (`GET /api/tenant/me` -> `content_studio_role: "owner"` after a fresh sign-in, not a stale
    session). Drift S299 O2 is in the CIS membership, not in the saved state. `tools/uat/lib/signin.cjs:15` still calls
    it the viewer.
  - `audit-editor` = `studio-audit`, editor of "Atlas & Hearth (Audit)" (nothing connected, 29 pieces ready).
  - `reh-owner` = `studio-rehearsal`, owner of "E2E Pilot Rehearsal Travel" (WordPress and Facebook connected).
  - `studio-editor` could not be used: **secret `crm/dev/e2e-test-studio/editor` does not exist** (identity not enrolled).
  - **No viewer identity exists on Dev.** The viewer column was **simulated in the browser only**: the answer of
    `/api/tenant/me` was rewritten to `content_studio_role: "viewer"` (the only thing the UI reads,
    `web/app/_kit/local/studio/useShellData.ts:21-28`), and the refused write was answered locally with the exact body
    CIS sends (`{"detail":"studio_role_forbidden","message":"Your Content studio role (viewer) cannot make this
    change."}`, `apps/AA-CIS-App/api/middleware/tenant_role.py:122-128`). Three simulated requests, none reached Dev:
    one `pick`, one `publish`, one WordPress `connect` (editor). Staff view-as (`csr=viewer`) was not used: starting a
    session writes an audit row.
- **No writes.** Every non-GET request to Dev was aborted in the browser (the only ones were Sentry envelopes). Not
  pressed: Pick to write, Skip topic (its browser dialog was opened and dismissed), Update topics, Apply this / Reject
  (reallocation), Publish, Unpublish (the confirm dialog was opened and closed with Escape), Put back online, Move to
  draft, Test & Connect (except the local simulation above), Start over, Change angle.
- **Captures:** 27 page loads (1440 light for every route; 390 light for Social, Articles, the writer, Publish, the
  guide; 1440 dark for Articles and Publish). axe-core 4.11.3 (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa`)
  on each, plus title, `h1`, headings, font sizes, targets under 24 px at 390, overflow, the first 8-14 Tab stops and
  DOMContentLoaded / network-idle times. Compact results (no page text, ids masked):
  [content-studio--batch-2-create-and-content.axe.json](content-studio--batch-2-create-and-content.axe.json). Key shots:
  `../shots/content-studio/b2-*.webp` (21 files, all under 70 KB).
- **Code:** AA-Partner `origin/main` `a42e67ce` (exported with `git archive` to the scratchpad; the local checkout is
  `af2f652c`). Paths below are relative to `apps/AA-Partner/web/` unless they start with `apps/`. `_c/` =
  `app/(studio)/portal/_components/`.
- **Rate limiting.** Several loads got HTTP 429 from the portal host (page routes and `/api/tenant/*`), even with a
  12 s pause between loads; other audit lanes were loading the same host from the same IP at the same time, so this is
  not counted against the pages. It did show one real state (Articles error state, page 3).
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md) F1-F13, which loaded Social posts
  and My Content), the README plan ([../../README.md](../../README.md) Q/M/L items) and the route inventory
  ([../inventory/content-studio.md](../inventory/content-studio.md)). Already filed, tagged, not argued again:
  **[AA-1199]** Q3 gold text, Q4 nav group labels, Q5 focus ring, Q6 title / `h1` / skip link, Q7 error toasts, Q8 route
  loading/error, Q11 uppercase, Q14, Q15 Google Fonts CSP; **[AA-1200]** Q9/Q10 copy (ISO market codes, API/RPM);
  **[AA-1201]** type/spacing tokens, lint, axe in CI. README items not filed carry their number (M4, M7, M11, L2).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every studio page at 1440 (light and dark, all identities) | `color-contrast` serious 6: the six sidebar group titles TOURS / BRAND / CREATE / CONTENT / ACCOUNT / APPS, 9.5 px `#6E7681` on `#1F2933` **[AA-1199 Q4]**; `target-size` serious 1: a folded group header whose 20 px safe area touches its neighbour **[AA-1199 Q4]** (the Facebook guide has only the 6 contrast nodes) |
| Every capture at 390 (bottom bar, no sidebar) | none |
| `/portal/content?piece=` (drawer open) | the same 6 + 1 sidebar nodes |

axe passes these pages, but it misses the defects that matter most here; measured separately:

- **No `h1`** on `/portal/create/write` in any state (empty, resumed, bad id): the first heading is an `h3`
  ("Pick a Subject to start" / "3 · Write") **[AA-1199 Q6 covers the kit fix; new page]**.
- **The connect forms' inputs have no visible focus.** All five inputs on Publish (WordPress URL, user, application
  password; Facebook Page ID, token) report `outline: none`, `box-shadow: none` and an unchanged border when focused
  (in-page check, `editor-publish-1440-light` in the JSON). Cause: `inputStyle` sets `outline: "none"` inline
  (`_c/WordPressConnect.tsx:28-32`), which beats the global `:focus-visible` rule. Fails
  [SC 2.4.7 Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html). New (Q5 is about the ring's
  colour, not its absence).
- **The labels are not tied to the inputs**: `<label style={labelStyle}>` without `htmlFor` around a bare `<input>`
  (`_c/WordPressConnect.tsx:118-132`, `_c/FacebookConnect.tsx:160-168`); `input.labels.length` is 0 for all five. axe
  accepts the placeholder as the name, so a screen reader announces the application password field as
  "xxxx xxxx xxxx xxxx xxxx xxxx". [SC 1.3.1](https://www.w3.org/WAI/WCAG22/Understanding/info-and-relationships.html),
  [SC 3.3.2](https://www.w3.org/WAI/WCAG22/Understanding/labels-or-instructions.html). The kit `Field` wires `useId`
  (`app/_kit/core/FormControls.tsx:110-136`) and is already used by other studio cards
  (`_c/TourRetirementSettingsCard.tsx:16`). New.
- **The main lists are not headings.** "Ready to publish" and "Article topics" / "Social topics" are the legacy
  `CardHead`, an 11 px uppercase `<span>` (`app/_kit/local/studio/StudioCard.tsx:26-35`), while the connect forms on the
  same page are `h2`. Heading navigation on Publish reads: Publish, Connect WordPress, Connect Facebook Page,
  Published; the list the person came for is skipped. New.
- 390 targets under 24 px: "Step-by-step guide" 157 x 21 (Publish), "Manage connections" / "Manage" 19 px tall
  (Publish), six inline links 19 px tall (guide), "2 · Angle" 69 x 19 (writer). Inline text links are exempt under
  [SC 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html); "Manage" and "2 · Angle" are not.
- No horizontal overflow on any capture. Every tab is titled "Adventure Asia — Partner Portal" **[AA-1199 Q6]**.

## Batch-wide findings (new evidence)

### B2-1. A refused write shows the machine code `studio_role_forbidden` (high, S)

- The UI is role-blind on all seven pages: no `useStudioRole` in `_c/SlateTab.tsx`, `_c/AngleGateWizard.tsx`,
  `_c/PublishPendingList.tsx`, `_c/PublishedList.tsx`, `_c/WordPressConnect.tsx`, `_c/FacebookConnect.tsx`,
  `_c/PutBackList.tsx`, `_c/RetiredPagesList.tsx` (grep). With the role set to viewer the Articles page still shows 26
  "Pick to write" and 26 "Skip topic" buttons, and Publish shows both "Publish" buttons
  (b2-reh-owner-publish-viewer-sim (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-publish-viewer-sim-1440-light-publish403.webp`)).
- When CIS refuses, the page prints the `detail` field, which is the code, not the sentence. Seen (simulated with the
  exact CIS body) in three places:
  Articles pick (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-article-viewer-sim-1440-light-pick403.webp`) (red box
  "studio_role_forbidden · Refresh", `_c/SlateTab.tsx:548`),
  Publish (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-publish-viewer-sim-1440-light-publish403.webp`)
  (`_c/PublishPendingList.tsx:112`), and the **editor** connecting WordPress
  (connect (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-publish-editor-connect-sim-1440-light-connect403.webp`),
  `_c/WordPressConnect.tsx:89`). The editor case is not a simulation of a rare role: every editor sees both connect
  forms whenever a channel is not connected, and CIS refuses `/v1/integrations` for editors (`tenant_role.py:48`).
  CIS sends a readable `message` beside the code (`tenant_role.py:126-127`) that no studio component reads; only the
  Trip planner maps the code (`lib/studio/tripPlanner.ts:50`). `plainError` takes `detail` first
  (`_c/studioError.ts:77-88`).
- Do (two layers, both once): (1) `plainError` / `detailOf` map `studio_role_forbidden` and `view_as_read_only` to a
  translated sentence ("Your role in this studio is Viewer. Ask the owner to make this change."), and never show a
  snake_case `detail`; (2) a kit `RoleGate` (`<RoleGate need="editor">…</RoleGate>`, reading `useStudioRole`) that
  renders write controls disabled with a tooltip, or hides them, for roles that cannot use them, and a read-only banner
  for viewers and staff view-as. Write it in the CIS canonical kit so CIS view-as and the CRM roles use the same piece.
  Not filed.

### B2-2. One-click writes to a public website, and browser dialogs (high, S)

- **Publish** posts to the agency's live WordPress or Facebook Page on one click, with no preview and no confirm
  (`_c/PublishPendingList.tsx:196-203`); its reverse, Unpublish, has a proper kit `ConfirmModal` that names the post and
  the consequence (unpublish confirm (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-publish-1440-light-unpublish-confirm.webp`),
  `_c/PublishedList.tsx:174-193`). "Put back online" and "Move to draft" (`_c/PutBackList.tsx:69`,
  `_c/RetiredPagesList.tsx:80`) also act on one click. The asymmetry is backwards: publishing is the harder one to undo
  (a Facebook post is seen and shared before an unpublish).
- **"Skip topic"** uses `window.confirm` ("Skip this topic? It won't be suggested again.", `_c/SlateTab.tsx:557`,
  captured live) and **"Start over"** on the writer too (`_c/AngleGateWizard.tsx:602`). New instances of README **M11**.
- Do: Publish opens a kit `ConfirmModal` (title, channel, destination URL or Page name, "Publish now"), with an option
  "don't ask again for this channel" stored per person; Skip gets an undo toast instead of a dialog (it is reversible on
  the server only by an admin today, so either add an undo endpoint or keep a modal). Put back / Move to draft get the
  same modal as Unpublish.

### B2-3. Internal numbers and ids shown to the agency (medium-high, S)

- **"SCORE 593" / "SCORE 5631"** badge on the standalone writer
  (b2-reh-owner-write-resume (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-write-resume-1440-light.webp`);
  `_c/AngleGateWizard.tsx:216`, message `"Score {n}"` at `_c/writer.messages.ts:254`). Standing rule: tenants see
  content only, no internal scores. The file's own note says "never … score" (`_c/writer.messages.ts:214`).
- **Raw tour ids** in the reallocation card on Social posts: "+4 ADD 69fe6398-3efe-…, 8908e6ad-…, …" in mono
  (b2-audit-editor-social-realloc (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-social-1440-light-realloc.webp`);
  `_c/PlanningTab.tsx:179-190`, `suggestion.added.join(", ")`). Same class as first-pass F8 (UUID in a tag reason),
  new place.
- **Raw API sentence with the id** on a bad resume link: "request_id=00000000-0000-4000-8000-… not found for this
  tenant" (b2-ah-owner-write-bad-id (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-write-bad-id-1440-light.webp`);
  `_c/AngleGateWizard.tsx:435` prefers `detailOf(e)` over the written `loadFailed` message at
  `_c/writer.messages.ts:267`).
- **Facebook Page id** as the Page's name: "Page 1322105971158088 · Working"
  (b2-reh-owner-publish-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-publish-390-light.webp`);
  `content/content.messages.ts:14`). The Graph API returns the Page name with the token check.
- **Pipeline words** in tenant copy: "Couldn't load the Slate — try again." (`_c/writer.messages.ts:124`; the
  Vietnamese line already says "danh sách chủ đề"), "PAA questions", "avoid-list violations" on angle cards
  (`_c/writer.messages.ts:255-260`, code read; no request in step 2 was available live).
- Do: drop the score badge (or show it only in CIS view-as for staff); resolve tour ids to tour names in the
  reallocation card; map every writer load error to its written message; store and show the Page name; rename
  "Slate", "PAA", "avoid-list" in copy. Extend `check-kit-copy.mjs` (README Q10) to refuse `Score {`, `PAA` and
  UUID-shaped interpolations in studio message files. AA-1200 covers Q9/Q10 only; these are new.

### B2-4. Two card systems and hand-built forms inside one page (medium, M)

- Publish mixes the kit `Section` (connect forms, Published table: `h2`, 15 px title) with the legacy studio `Card` +
  `CardHead` (Ready to publish: 11 px uppercase span, sticky bar) — see
  b2-audit-editor-publish (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-publish-1440-light.webp`). Articles and Social use
  only the legacy `Card` with a page `PageHeader` above it, so the page shows a title, a subtitle, a caption
  ("ARTICLE TOPICS") and a second subtitle that repeats the first ("Ranked blog topics with measured search demand…" /
  "Blog topics people are searching for, best first…").
- Forms: the WordPress and Facebook connect forms are raw `<label>` + `<input>` with uppercase 11 px labels
  (`_c/WordPressConnect.tsx:28-37`), not kit `Field` + `Input`; status messages are hand-built danger/success boxes
  (`_c/WordPressConnect.tsx:135-151`, `_c/PublishPendingList.tsx:211-234`) instead of the kit `Notice`/`InlineAlert`.
- Raw type sizes in this batch's files: 13 distinct values from 10.5 to 17 px, 100 numeric `fontSize` (e.g.
  `_c/AngleGateWizard.tsx` 26 values, `_c/SlateTab.tsx` 12 in 7 sizes) **[AA-1201]**.
- Do: retire `StudioCard`/`CardHead` for kit `Section` (title as `h2`, actions slot, optional sticky header) and move
  the connect forms to kit `Field`; that fixes the focus and label defects above for free. Mechanical, one PR per page.

### B2-5. Errors that hide themselves (medium, S)

- "Ready to publish" turns a failed read into an empty list and then says "Nothing to publish"
  (`_c/PublishPendingList.tsx:77-82`, `.then(r => (r.ok ? r.json() : { data: [] }))`); "Pages to put back" and
  "Posts about retired tours" return nothing on error (`_c/PutBackList.tsx:41`, `_c/RetiredPagesList.tsx:46`). An
  agency with live posts about a retired tour is told nothing when that read fails. Same pattern as CRM batch 1 X-1.
- The Slate does it right: kit `EmptyState` with "Try again" when the read fails (seen live under the 429s,
  b2-reh-owner-article (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-article-1440-light.webp`), `_c/SlateTab.tsx:343-346`).
- Do: every section uses the kit pattern loading / data / inline error with Retry; "nothing" only after a successful
  read with zero rows.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean is
over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/portal/create` (redirect) | – | – | 3 | – | – | – | – | – | – | 4 | **3.5** |
| `/portal/create/social` | 3 | 2 | 3 | – | – | 3 | 3 | 3 | 2 | 2 | **2.6** |
| `/portal/create/article` | 2 | 2 | 3 | – | – | 3 | 3 | 3 | 2 | 2 | **2.5** |
| `/portal/create/write` | 2 | 3 | 1 | 3 | – | 2 | 2 | 3 | 2 | 2 | **2.2** |
| `/portal/content` | 3 | 2 | 3 | 3 | 4 | 3 | 3 | 2 | 3 | 3 | **2.9** |
| `/portal/content/publish` | 2 | 2 | 2 | 2 | 3 | 2 | 2 | 3 | 2 | 2 | **2.2** |
| `/portal/help/facebook` | 3 | 3 | 2 | – | – | 4 | 3 | 4 | 3 | 3 | **3.1** |

### 1. `/portal/create` — redirect (score 3.5)

Live: `307` to `/portal/create/social` for all three identities (request without following redirects); code
`create/page.tsx:5-7`. Works. Issue (low, S): "Create" always means social posts, so the sidebar group "Create" and the
phone bottom bar item "Create" (`portalNav.tsx:138`) never land on Articles, the channel with measured search demand.
Redesign idea: keep the redirect but to the person's last used Create page (per person, browser storage is enough), or
make `/portal/create` the combined topic list of page 3's idea below.

### 2. `/portal/create/social` — Social posts (covered by the first pass; score 2.6)

Shots: b2-audit-editor-social-realloc (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-social-1440-light-realloc.webp`),
b2-audit-editor-social-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-social-390-light.webp`). axe: sidebar only
**[AA-1199 Q4]**. Not repeated: one primary per row and caps (first pass F12, **[AA-1199 Q11]**), ISO market codes
**[AA-1200 Q10]**. Measured: DOMContentLoaded 0.8-2.4 s, network idle 3.6-7.0 s.

Top issues (new):
1. **Reallocation card shows tour ids and offers "Apply this" without saying what changes** (medium, S):
   "+4 ADD" followed by four UUIDs, then a primary "Apply this" (B2-3; `_c/PlanningTab.tsx:177-196`). The card sits
   under the 126-topic list, so few people reach it; it is about next quarter's tour plan, not about social topics.
2. **"Already decided" rows are dead ends** (medium, S): "In progress" / "Written" rows have no action after a reload
   (`_c/SlateTab.tsx:638-644` shows "Continue" only for a topic picked in this visit; the reason is in the header comment
   `_c/SlateTab.tsx:38-41`), and the empty-state copy promises "reuse a topic below" (`_c/writer.messages.ts:149`).
3. **"Skip topic" uses a browser dialog** (B2-2).

Redesign idea: see page 3 (one Create workspace). For this page specifically, move the reallocation card to the
Dashboard or My Tours as a "Next quarter's tours" notice with tour names, added/removed lists and Apply / Keep; give
every decided row a link to its piece in My Content (`/portal/content?piece=`).

### 3. `/portal/create/article` — Articles (NEW, score 2.5)

Shots: b2-ah-owner-article-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-article-1440-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-article-1440-dark.webp`),
b2-audit-editor-article-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-article-390-light.webp`), error state
b2-reh-owner-article (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-article-1440-light.webp`), viewer
pick 403 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-article-viewer-sim-1440-light-pick403.webp`). axe: sidebar only, dark
the same. Measured: DOMContentLoaded 0.5-1.8 s, network idle 2.5-9.7 s (9.7 s at 390).

Top issues (new):
1. **The topics are itinerary lines, not article ideas** (high, M). Rows read "Take a 5-hour train journey · Delhi",
   "Stop · Lotus Temple", "Continue to · the Forbidden City", "Cover · Basilica of Bom Jesus", "Stop at · Parliament
   House" (captured live, both tenants). The page promises "Ranked blog topics with measured search demand"
   (`content/content.messages.ts:21`), but the row title is built from the itinerary verb and the place
   (`subjectTitle`, `_c/SlateTab.tsx:489-493`; "The API has no written headline for a Subject yet", `:487-488`). An
   agency cannot judge an article from "Stop · Lotus Temple".
2. **"Best first" is not visible and does not follow the one number shown** (medium, S). Demand down the list:
   74,000 · 40,500 · 6,600 · 2,400 · 8,100 · 5,400 · 2,900 (owner) and 49,500 · 18,100 · 27,100 · 8,100 · 14,800 ·
   110,000 (editor). The ranking uses more than demand (`ClearedBarReason`, `_c/SlateTab.tsx:80-86`), but the row shows
   only searches, so the order looks random. And the searches are flagged as "not specific to those markets" in the
   banner above (UAE, Saudi Arabia, Singapore, Hong Kong).
3. **Chrome before content** (medium, S): page title + subtitle, then the card's caption + a second subtitle, the
   "last updated" line with an outlined UPDATE TOPICS button, the markets banner, and a tab strip with **one** tab
   ("Blog 14", `_c/SlateTab.tsx:302-337` renders the strip even when `tabs.length === 1`). At 390 the first topic starts
   about 570 px down (390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-article-390-light.webp`)).
4. **14-26 identical gold primaries** "Pick to write" (first pass F12 on Social; same component here,
   `_c/SlateTab.tsx:627`), shown to viewers too (B2-1).

Redesign idea: **a topic table with the reason in view.** One `h1` "Article ideas" with one line under it; a kit
`DataTable` (on phone the card template of README M4) with columns: Working title (an LLM-free headline built from the
search query that cleared the bar, e.g. "Delhi to Agra by train: what the 5-hour ride is like"), Place · tour, Monthly
searches (with the market it was measured in), Questions it answers (the PAA count in plain words, "answers 4 common
questions"), and a single row action "Write" (secondary; one page primary "Write the top idea"). Sort by the same
score the server uses, and show the sort ("Ranked by demand and how much your tour can say"). The markets notice moves
into the column header tooltip. No single-tab strip. Decided topics move to a "Written / in progress" filter that links
to My Content.

### 4. `/portal/create/write` — standalone writer (NEW, score 2.2)

Shots: empty b2-ah-owner-write-empty (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-write-empty-1440-light.webp`), resumed
b2-reh-owner-write-resume (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-write-resume-1440-light.webp`) and
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-write-resume-390-light.webp`), bad id
b2-ah-owner-write-bad-id (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-write-bad-id-1440-light.webp`). Real ids taken from
`GET /api/tenant/v1/content-writing/reviews` (read only); both requests were already written, so the page opened on
step 3. axe: sidebar only. No `h1` in any state.

Top issues (new):
1. **An orphan route** (high, S). Nothing in the app links to it: `grep` for `createWrite` / `resume_request_id` finds
   only the route table and the page itself (`portalNav.tsx:30,82,103`, `_c/AngleGateTab.tsx:20`); the Slate opens the
   same wizard in a drawer instead (`_c/SlateTab.tsx:357`), and it is hidden from Cmd K (`portalNav.tsx:103`). Yet the
   sidebar marks **Social Posts** active on it (`portalNav.tsx:82`, `also: [ROUTES.createWrite]`), even for a Blog
   request (resume shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-write-resume-1440-light.webp`)), and the bad-id state
   sends the person to Social posts only.
2. **Internal score and a raw error on screen** (B2-3): "SCORE 593"; "request_id=… not found for this tenant" printed
   above the generic "Nothing to write yet" empty state, so the page shows an error and an empty state at once.
3. **No page title**: the page starts with a 12 px grey sentence ("Choose a content goal, then pick 1 of the 3 angles
   … Adventure Asia never approves or blocks this for you.", `_c/AngleGateWizard.tsx:630-632`) and has no
   `PageHeader` (`create/write/page.tsx:14-20`); the topbar says "Write Content". The subject line is the mechanical
   "the Forbidden City — continue to" (`_c/AngleGateWizard.tsx:209`), unlike the action-first title the Slate uses.
4. **"Start over" says it clears write progress** ("This clears your current goal, angle, and write progress",
   `_c/writer.messages.ts:272`), but it only navigates to the empty page (`_c/AngleGateWizard.tsx:600-607`); the piece
   stays in My Content. The words scare more than the action does.

Redesign idea: **retire the page as a destination; keep the URL as a deep link into the drawer.**
`/portal/create/write?resume_request_id=` redirects to the Create page of the request's channel with the writer drawer
open on that request (the drawer already exists, `_c/WriterPanel.tsx`), and without a valid id it redirects to Create
with a toast "That draft could not be found". Then there is one writing surface, one breadcrumb, the right nav item, a
real heading (the drawer title is the topic), and the score badge goes with the deleted `SubjectHeader`.

### 5. `/portal/content` — My Content (covered by the first pass; score 2.9)

Shot: deep link with the review drawer open
b2-ah-owner-content-piece-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-content-piece-drawer-1440-light.webp`)
(`?piece=` opens the drawer as designed). axe: sidebar only. Not repeated: phone filter wall (first pass F12, README
**M4**), native date fields (README **M7/Q12**).

Top issues (new):
1. **The drawer does not say the piece is live** (medium, S): the row says PUBLISHED, but the drawer shows the text,
   Edit and three exports, with no status, no "View live post" link, no Unpublish and no publish date
   (drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-content-piece-drawer-1440-light.webp`)). Editing a live piece there gives
   no hint that the live copy will not change.
2. **Publish lives on another page reached by a small link** (medium, S): "PUBLISH" in the page header
   (`content/page.tsx:28`) leads to `/portal/content/publish`, which is not in the sidebar (`portalNav.tsx:101-102`).
   The same pieces appear in both pages with different actions (My Content: edit/export; Publish: publish/unpublish).
3. A synthetic piece titled "Beyond the Shoreline: Bentota Read Slowly" shows a 25-word body about "Lantern Cove"
   (test data from an earlier write scenario); test data, not a UI defect, noted so it is not mistaken for one.

Redesign idea: see page 6: My Content becomes the one list of pieces, with status filter chips (Draft · Ready ·
Published · Removed) and the publish actions in the row menu and in the drawer footer.

### 6. `/portal/content/publish` — Publish (NEW, score 2.2)

Shots: editor, nothing connected
b2-audit-editor-publish (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-publish-1440-light.webp`) and
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-publish-390-light.webp`); owner, both connected
b2-reh-owner-publish-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-publish-390-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-publish-1440-dark.webp`); refusals
editor connect (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-audit-editor-publish-editor-connect-sim-1440-light-connect403.webp`),
viewer publish (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-publish-viewer-sim-1440-light-publish403.webp`); Unpublish confirm
b2-ah-owner-unpublish-confirm (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-publish-1440-light-unpublish-confirm.webp`). axe:
sidebar only; focus and label defects above. Measured: network idle 2.6-8.9 s.

Top issues (new):
1. **The editor's page opens with two forms the editor cannot submit** (high, S). Nothing connected -> two connect
   cards fill the first screen (`content/publish/page.tsx:122-135`); for an editor both end in
   `studio_role_forbidden` (B2-1). The 29 ready pieces start below the fold, each with the same grey line "Connect
   WordPress above to publish" (`_c/PublishPendingList.tsx:205-207`).
2. **Publish is one click to a public site; Unpublish has a confirm** (B2-2).
3. **The connect forms fail focus and labels** (axe section) and are hand-built (B2-4); the same forms also live on
   Account › Integrations (`account/integrations/page.tsx:17-18,72`), so there are two places to connect a channel and
   the Facebook guide points at both (page 7).
4. **"Published" table lists removed posts** under the title "Published" (owner rehearsal: rows with status UNPUBLISHED,
   "Removed 21 Nov 2026", viewer sim shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-reh-owner-publish-viewer-sim-1440-light-publish403.webp`));
   every published row carries a red "Unpublish" button (4 red buttons on one screen,
   unpublish confirm shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-publish-1440-light-unpublish-confirm.webp`)). The
   channel names in that table come from an English-only map (`_c/PublishedList.tsx:39-43`) beside the translated one
   (`_c/channelLabels`).
5. **Silent read failures** (B2-5) and the Page id as name (B2-3).

Redesign idea: **Publish becomes a status view of My Content, not a second page.** Order by what the person does: (1) a
one-line channel strip at the top ("WordPress · test-wp… · Working · Manage" and "Facebook · <Page name> · Not
connected · Connect" — connecting happens only on Account › Integrations, and for an editor the strip says "Ask the
owner to connect Facebook"); (2) "Ready to publish" as a kit `DataTable` with bulk select, channel, preview in the
drawer, and one page primary "Publish selected…" that opens a confirm listing the destinations; (3) "Live" and
"Removed" as tabs of the same table, Unpublish in the row menu; (4) the two attention lists ("Pages to put back",
"Posts about retired tours") as a `NeedsYouNow` band (README M2) above the table, with an error state. The route can
stay as `/portal/content?status=ready`.

### 7. `/portal/help/facebook` — Facebook connection guide (NEW, score 3.1)

Shots: b2-ah-owner-help-facebook-1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-help-facebook-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b2-ah-owner-help-facebook-390-light.webp`). axe: sidebar only. 16 headings, one `h1`,
readable 760 px column; good structure (before you start, 7 numbered steps, a tip, common problems with Why/Fix).

Top issues (new):
1. **The guide sends the person to two different places** (medium, S): "Back to Integrations" at the top
   (`help/facebook/page.tsx:96-101`, message at `facebookGuide.messages.ts:31`), but step 7 says "Go to Publish. In the
   Connect Facebook Page card…" (`facebookGuide.messages.ts:98`); once the channel is connected that card is no longer on
   Publish (only a summary, `content/publish/page.tsx:131-134`).
2. **No place in the nav** (low, S): the sidebar highlights nothing on this page (breadcrumb "Help / Connect your
   Facebook Page", no Help item); it is reachable only from the Facebook connect card.
3. **"STEPS" and "COMMON PROBLEMS" are 11 px uppercase `h2`s** at the same level as each step's `h2`
   (`help/facebook/page.tsx:23-26,113,126`), so the outline is flat; the step `h2` is 15.5 px
   (`help/facebook/page.tsx:82`) **[AA-1201]**.
4. Steps 3-5 handle a long-lived Page token by hand in the Graph API Explorer (about 15 minutes, by the page's own
   estimate). That is the product gap behind the guide, not a page defect: Meta's Facebook Login for Business returns
   a Page token after one consent screen ([Meta: Facebook Login for Business](https://developers.facebook.com/docs/facebook-login/facebook-login-for-business/)).

Redesign idea: keep the content, change the frame: a kit `Stepper`/checklist guide component (numbered steps with a
"done" tick saved per person, the current step expanded, the rest collapsed), one consistent end point ("Account ›
Integrations › Facebook Page"), and a Help group in the nav (or a "?" in the topbar) that lists the studio guides. Long
term, replace steps 3-6 with a "Connect with Facebook" button (OAuth) so the guide shrinks to the Live-mode check.

## Not checked

- A real viewer session (no viewer identity on Dev; simulated as described) and staff view-as (writes an audit row).
- `studio-editor` (secret missing); Vietnamese UI; the writer's step 1 and 2 (no request in `pending_goal` /
  `pending_choice` was available without a write; the angle-card copy is from code).
- "Pages to put back" and "Posts about retired tours" with rows (none of the three tenants had any; both render nothing
  when empty).
- Keyboard traps in the writer drawer and the Unpublish modal (the modal closed on Escape).

## Proposed follow-ups (not filed; for the tech lead)

| # | What | Where | Size |
|---|---|---|---|
| 1 | Map `studio_role_forbidden` / `view_as_read_only` to a sentence in `plainError`; kit `RoleGate` + read-only banner (B2-1) | CIS kit canonical + studio | S |
| 2 | Publish confirm, Put back / Move to draft confirm, Skip undo (B2-2; M11 instances) | studio | S |
| 3 | Remove score badge, tour ids, Page id, raw writer errors, "Slate/PAA/avoid-list" copy; copy check rule (B2-3) | studio + `check-kit-copy.mjs` | S |
| 4 | Retire `StudioCard`/`CardHead` for kit `Section`; connect forms on kit `Field` (B2-4, fixes focus + labels) | studio | M |
| 5 | Section-level error states for Ready to publish, Put back, Retired posts (B2-5) | studio | S |
| 6 | `/portal/create/write` -> redirect into the writer drawer (page 4) | studio | S |
| 7 | Article ideas table with working titles and visible ranking (page 3) | studio + CIS Slate API (headline) | M |
| 8 | Publish as a status view of My Content (page 6) | studio | M |
| 9 | Fix `tools/uat/lib/signin.cjs:15` identity note (studio = owner today) and enrol `crm/dev/e2e-test-studio/editor` plus a real viewer | tools/uat + CIS membership | S |
