---
id: OPS-08-s300-uiux-full-cis-admin-3-catalogue-pipeline
title: "S300 full UI/UX audit: AA-CIS admin, batch 3 (AA Catalogue pipeline and content workspace)"
description: "Page-by-page audit of the nine AA Catalogue pipeline and content workspace pages of the AA-CIS admin (Upload S0, Rewrite S1, Review Queue, Master Content, Atoms and routes, Content workspace list, new tour, tour editor, supplier links)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin, batch 3: AA Catalogue pipeline and content workspace (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://aa-cis.lumiguides.it.com`, 01/12/2026 09:00-09:40 (UTC+7), signed in as the Dev E2E CIS admin
  `e2e-cis-admin@` (built-in `admin`, read-only server side; sign-in code read from the e2e mailbox under the MFA admin
  profile, never printed). One headless browser at a time, closed after each pass; session state kept in the
  scratchpad only (a first pass lost its session at 4 captures because a sibling lane reused the same scratch state
  file; those pages were captured again with a private state file).
- **No writes.** Every non-GET request the pages sent was logged: only `POST /api/auth/refresh` (token refresh).
  Opened read-only: the Review Queue drawer, the tour editor tabs (Customer wording, Preview, History), a search with
  no match on the Content workspace list. The new-tour form was filled with nothing; Create stayed disabled. Supplier
  links: "Link suggestions…" and "Link selected" were not opened (DRY RUN posts a request).
- **Not tested:** the viewer, content, content_lead, tenant_qa and ai_ops roles in a live session (checked in code:
  `lib/rbac.ts`, `can()` calls cited below); an actual upload, rewrite run, approve, regenerate or link.
- **Captures:** 9 routes (+ 3 extra Atoms sections) at 1440 light, 7 main ones at 390 light, Review Queue (and
  Upload) at 1440 dark, the loading frame of every page, plus the Review drawer, editor tabs and the empty search:
  about 45 captures. axe-core 4.x (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`) on each, and a second axe run per page
  with contrast nodes grouped by colour pair. Compact results:
  [cis-admin--3-aa-catalogue-pipeline-and-content-workspace.axe.json](cis-admin--3-aa-catalogue-pipeline-and-content-workspace.axe.json).
  Key shots: `../shots/cis-admin/b3-*.webp`.
- **Sample record** for `/admin/content-workspace/[tourId]`: the first list row,
  `SYNTHETIC S300 AA-1181 Taiwan old towns and mountain lakes (live check, not real)` (state Deleted).
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (`git archive` to the scratchpad). Paths below are relative to
  `apps/AA-CIS-App/frontend/`.
- **Builds on** the first pass ([../../audit/cis-admin.md](../../audit/cis-admin.md) #1-#20; it covered only the
  Content workspace list here, shot `../../shots/cis-admin/08-content-workspace-1440-light.png`) and the README plan
  ([../../README.md](../../README.md) §5). Filed work is tagged and not argued again: **[AA-1199]** kit accessibility
  quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** issue ids in Jobs and copy (Q9, Q10), **[AA-1201]** type and
  spacing tokens, lint, axe and Web Vitals in CI (M1, M15). README items not yet filed carry their number (Q2, M4, M5,
  M11, L4). Batch 2 findings reused here: X-1 (read-only gating) and X-5 (`ActorLabel`) in
  [cis-admin--2-tenants.md](cis-admin--2-tenants.md).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page at 1440 (light) | `color-contrast` serious, 7 nodes = sidebar group titles 9.5 px `#6E7681` on `#1F2933` 3.21:1 (3.8:1 dark) **[AA-1199 Q4]** |
| Upload 1440 / 390 | + 14 gold nodes: row "Rewrite" links `#DB9628` on white 2.49:1 ×11, "Brand Identity page" link 2.31:1, active stepper pill white on gold 2.49:1 (`upload/page.tsx:178-195`) **[AA-1199 Q3]**; **`label` critical 1** (Max tours per file) and **`select-name` critical 3** (country, file, history filters) — new |
| Rewrite (S1) 1440 / 390 | **`select-name` critical 5**: Brand identity, SEO mode, country, file, status (`s1-rewrite/page.tsx:683-715`, `:783-805`) — new; "set in AI gateway" link gold 2.49:1 at 390 **[AA-1199 Q3]** |
| Review Queue 1440 / dark / 390 | + 1: the pending count "73" gold 2.31:1 at 22 px (`review/page.tsx:453-462`) **[AA-1199 Q3]**; 390 adds the bottom-nav label **[AA-1199 Q3]** |
| Master Content 1440 / 390 | **`select-name` critical 3** (country, score, version filters) — new |
| Atoms & routes (Atomize / Segment / Score / Route-Hub) | `select-name` critical 2-3 (Tour, Market, lifecycle) — new; `link-in-text-block` serious 1 ("Content Trace" link 2.46:1 against the text, no underline); gold links in tables: **50 nodes on Score, 100 on Route/Hub** (segment and "n segments ↗" links 2.49:1) **[AA-1199 Q3]** |
| Content workspace list, new tour, tour editor, supplier links | sidebar only at 1440; **0 violations at 390** |

No horizontal overflow at 390 on any page. Every tab is titled "AA-CIS" and the first 8 Tab stops are sidebar
buttons with no skip link **[AA-1199 Q6]**. The Google Fonts CSP error is on every page **[AA-1199 Q15]**. Text under
12 px: 32-401 nodes per page (Atoms 401, Review 213 at 1440, 356 at 390), sizes 10, 10.5, 11, 11.5, 12.5, 13.5 px in
one batch **[AA-1201]**.

## Batch-wide findings (new evidence)

Fixed once (kit or shared lib) rather than per page (ADR 0016).

### X-1. Nine pages, five home-made filter rows; the kit `FilterBar` is used by none (high, S-M)
- All 15 distinct `select-name`/`label` critical nodes at 1440 (Upload 4, Rewrite 5, Master Content 3, Atoms 3) sit on
  hand-built filter or setting rows: Upload
  (`upload/page.tsx:1295-1300`, a `<label>` not tied to its `Input`), Rewrite (`s1-rewrite/page.tsx:683-715`, `<label>`
  without `htmlFor`), Master Content (`master-content/page.tsx:1299-1312`), Atoms (`atom-curation/page.tsx:1166-1192`,
  `<span>` "Tour:" beside a `Select`). axe evidence above.
- The kit already has `FilterBar` (`_kit/core/FilterBar.tsx:1-15`: label inline with each select, state in the URL
  via `useUrlFilters`, "Reset filters", toolbar layout for DataTable), used by 6 admin files (AI gateway calls, usage,
  reports, alerts, product map, supply content) and by **none of the 9 pages here**. Only Review keeps its link
  filters in the URL (`review/page.tsx:674-677`); Rewrite, Upload, Master Content, Atoms and Supplier links lose every
  filter on reload or Back (0 `useSearchParams`/`useUrlFilters` writes in those files).
- Supplier links shows **two search boxes** stacked: the DataTable's own (default `searchable = true`,
  `_kit/core/DataTable.tsx:180`) and the page's server search (`content-workspace/supplier-links/page.tsx:101`,
  b3-23 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-23-supplier-links-1440-light.webp`)).
- Do: move all five onto `FilterBar layout="toolbar"`; make kit `Select` require `label` or `aria-label` in its type
  and add `aa-kit/no-unnamed-control` to `eslint-kit`; DataTable defaults `searchable` to false when `toolbarExtra`
  holds a search. Extends Q14 (filed only for the Spend select) and README M4 (FilterBar sheet on phone).

### X-2. Hard-coded limits in the pipeline pages (high, S; standing rule "every threshold editable in admin")
- Upload: 50 MB per file (`upload/page.tsx:1056`), 50 tours default and 1-500 range (`:1014`, `:1299`; copy repeats
  them, `upload/messages.ts:133-135`).
- Rewrite: 3 tours in parallel (`s1-rewrite/page.tsx:535`), "no response after 5 minutes" give-up (`:574`), compare
  only for 2-4 tours (`:725`).
- Atoms: the market list is a constant `["US","UK","AU","DE","FR","NL"]` (`atom-curation/page.tsx:68`).
- Reason fields: "at least 3 characters" in three places (`content-workspace/_parts/TourWorkspaceEditor.tsx:344`,
  `content-workspace/supplier-links/page.tsx:221`, `:275-277`).
- Good counter-examples already in this batch: supplier-link bulk cap from the API (`supplier-links/page.tsx:122`,
  `limits.bulk_max`), score bands and pass line from settings (`review/page.tsx:60-61`, `useQualityThresholds`), preview link
  lifetime from Platform settings (editor copy). Do the same for the values above (catalogue settings keys, read
  through one hook); the 1500 ms autosave and 250 ms search pauses are UI pacing and can stay (marked so in code).

### X-3. Browser dialogs, including a `prompt()` on page load (high, S; extends README M11)
- **Review Queue asks every visitor for a "Reviewer name" in a browser prompt on first load**
  (`review/page.tsx:63-73`, called unconditionally at `:163-168`; live: dialog
  `prompt: Reviewer name (for the edit audit trail):` caught on load, see the axe JSON `browser_dialogs`). This is the
  **landing page of the viewer role** (`lib/rbac.ts:416-423`). The typed name goes into `localStorage`, the
  `x-reviewer-id` header (`_kit/api.ts:28-33`) and the DataTable saved-view key (`review/page.tsx:527`), while the BFF
  already forwards the verified Cognito identity (`app/api/admin/[...path]/route.ts:1-11`, "x-reviewer-id … can be
  retired in a follow-up"; API `api/routers/admin_pipeline/tour_detail.py:660` keeps it only as a fallback handle).
  A free-text name in an edit audit trail is also weak evidence. Do: delete the prompt and the header, key saved
  views by the signed-in user id.
- Unlock of a locked tour text asks its reason in `prompt()` (`app/admin/_components/TourDraftEditor.tsx:285`).
- `confirm()`/`alert()` on this batch: Upload trash/restore (`upload/page.tsx:395-418`), Master promote and status
  errors (`master-content/page.tsx:1093-1166`), atom delete (`atom-curation/page.tsx:287`), facts draft discard
  (`content-workspace/_parts/FactsDraftPanel.tsx:52`).
- The same action has two flows: **Trash** on Master Content opens the kit `RetireTourDialog` with a DRY RUN of the
  impact (`master-content/page.tsx:809-810`, `:1152`), Trash on Upload is a bare `confirm()` (`upload/page.tsx:395`).
- Do: one kit `ConfirmModal`/`ReasonModal` (reason length from settings, X-2), reuse `RetireTourDialog` for every
  tour trash/retire, lint `no-browser-dialog` covering `prompt` too.

### X-4. Empty, loading and error states are built per page (medium, S)
- Kit DataTable shows its `emptyTitle` for both "no data" and "no match" (`_kit/core/DataTable.tsx:587-588`). Live: a
  search with no match on Content workspace says **"No hand-made tours yet. Use New tour when…"** while 3 tours exist
  (b3-16 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-16-content-workspace-empty-search-1440-light.webp`)). Do: DataTable gets
  `noMatchTitle` (default "No rows match these filters" + "Clear filters"), once in the kit.
- Review Queue's empty state is a green check icon with no text (`review/page.tsx:660-664`).
- Tour editor: while loading the page body is a bare "…" (b3-21 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-21-tour-editor-loading-1440-light.webp`),
  `content-workspace/_parts/TourWorkspaceEditor.tsx:72`), and a load error is a red `<p>` with no Retry (`:70`).
  Master Content and Rewrite replace the whole page with a centred spinner (`LoadingScreen`,
  b3-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-11-master-content-loading-1440-light.webp`); `master-content/page.tsx:1176-1179`,
  `s1-rewrite/page.tsx:663-666`) instead of a header + table skeleton.
- Upload has its own fixed-position `Toast` (`upload/page.tsx:319-333`, no `role`, no close), so the kit Toast fix
  [AA-1199 Q7] will not reach it. Atom delete is optimistic and ignores the response: the card disappears even when
  the API refuses (`atom-curation/page.tsx:286-293`; a read-only session gets 403 and sees it "deleted").
- Do: kit `RouteLoading`/`RouteError` (README Q8, CIS after CRM), delete the local Toast, `useMutation` with rollback
  for the atom delete.

### X-5. Who did it: raw principals and a missing read-only gate (medium, S; extends batch 2 X-1 and X-5)
- Tour editor, Customer wording: **"Locked by admin:0059852b-35bd-4b66-8950-9bd4ccb2beb9, 1 Dec 2026, 06:57"**
  (b3-20 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-20-tour-editor-wording-1440-light.webp`); `app/admin/_components/TourDraftEditor.tsx:113`
  prints `lock.by` as is). Same `ActorLabel` fix as batch 2 X-5.
- Master Content description prints the internal tenant id: "aa_internal tenant · 00000000…"
  (`master-content/messages.ts:99`, b3-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-09-master-content-1440-light.webp`)).
- The read-only E2E admin sees New tour, Create tour, Trash on every Upload row, Run rewrite, Approve / Reject /
  Regenerate, Set inactive / Retire / Trash, Unlock and Save draft (shots b3-01, b3-03, b3-05, b3-09, b3-17, b3-20).
  Gates are role-only (`can(role, …)`: `content-workspace/page.tsx:73`, `review/page.tsx:137-138`,
  `TourDraftEditor.tsx:264`); 0 uses of kit `ReadOnly`/`WriteOnly` in these folders. Same fix as batch 2 X-1.

### X-6. Stage codes instead of names (low, S; extends first pass #19)
- Nav "Upload (S0)", "Rewrite (S1)" (`lib/adminIa.ts:85-88`) but page h1 "S1 Rewrite" (`s1-rewrite/messages.ts:64`);
  stepper "Upload to S3" (`upload/messages.ts:15`); "see ADR-0003" in the Score intro (`atom-curation/messages.ts:81`);
  Atoms description still says "02–05" while the page has 4 sections (`atom-curation/messages.ts:187-188`, Slate
  moved out, `atom-curation/page.tsx:129-131`). Do: human names ("Import", "Rewrite", "Review", "Master pool",
  "Atoms & routes"), stage code as secondary mono text from one label map; docs references as links to `/admin/docs`.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/admin/upload` | 2 | 3 | 2 | 2 | 3 | 3 | 2 | 3 | 2 | 2 | **2.4** |
| `/admin/s1-rewrite` | 2 | 3 | 3 | 2 | 3 | 2 | 2 | 2 | 3 | 2 | **2.4** |
| `/admin/review` | 3 | 2 | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 3 | **2.8** |
| `/admin/master-content` | 3 | 2 | 3 | 3 | 3 | 3 | 3 | 1 | 2 | 2 | **2.5** |
| `/admin/atom-curation` | 2 | 1 | 2 | 2 | 2 | 2 | 1 | 2 | 2 | 2 | **1.8** |
| `/admin/content-workspace` | 4 | 4 | 3 | 4 | 3 | 3 | 4 | 4 | 4 | 4 | **3.7** |
| `/admin/content-workspace/new` | 3 | 3 | 3 | 3 | 4 | 3 | 4 | 3 | 4 | 3 | **3.3** |
| `/admin/content-workspace/[tourId]` | 3 | 3 | 2 | 3 | 4 | 2 | 4 | 3 | 2 | 3 | **2.9** |
| `/admin/content-workspace/supplier-links` | 3 | 3 | 2 | 3 | 2 | 3 | 4 | 3 | 3 | 3 | **2.9** |

Batch mean **2.7**. The newest pages (content workspace, AA-1148) score best: kit `PageHeader`, `DataTable`,
`Field`, `Tabs`, `Modal`, autosave with status, a "Before you publish" checklist, DRY RUN before a bulk link. The
pipeline pages that predate the kit (Upload 1,643 lines, Master Content 1,545, Atoms 1,268) carry most of the debt.

### U. `/admin/upload` — Upload (S0) (score 2.4)

Shots: b3-01 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-01-upload-1440-light.webp`),
b3-02 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-02-upload-390-light.webp`). axe: 21 serious / 4 critical at 1440 (table above).

Top issues (new):
1. **Hard-coded file and batch limits** (X-2): 50 MB, 50 tours default, 1-500, in code and copy.
2. **Unlabelled controls** (X-1): Max tours per file `<label>` not tied to its `Input` (`upload/page.tsx:1295-1300`),
   three unnamed filter selects; the file input has no accessible name in the probe (axe JSON `inputs`).
3. **One page, three jobs.** The import wizard (5-step stepper) sits above "Tours Ready for Rewrite" (25 rows, its own
   filters, red **Trash** button on every row, gold "Rewrite →" links) and the upload history (UUID batch ids as the
   last column, every column `enableSorting: false`, `upload/page.tsx:659-700`). The middle list duplicates the S1
   page; the subtitle line links to Brand identity, unrelated to importing (`upload/page.tsx:1627-1638`).
4. **Destructive action inline and native** (X-3): row Trash → `confirm()`, failures → `alert()`
   (`upload/page.tsx:395-418`), while Master Content's Trash uses the kit dialog with a DRY RUN.
5. **Own Toast and stepper** (X-4): `upload/page.tsx:319-333` and `:147-205` (the active pill is white on gold,
   2.49:1). The stepper should be a kit `Stepper` (Booking and the CRM proposal flow need one too).
6. Copy: "Tour Content ingestion", "Upload to S3", "Dup Review", "(S0)" (X-6); uppercase tour names come from the
   source sheet (not CSS), so a display-case helper is worth it on staff lists.

Redesign idea: **an import page that only imports.** Header "Import tours" with one primary "Upload Excel". Body: a
drop zone that turns into a per-file card list (file, rows parsed / landed / dropped / errors, status) with the
5-step progress as a slim kit stepper inside each card; "Review duplicates" opens a drawer per file. Below, "Recent
imports" (kit DataTable, sortable, file name first, batch id in a copy button in the row menu). "Tours ready for
rewrite" leaves this page: it becomes the default filter of the Rewrite page ("New since last import"). Limits come
from Catalogue settings and are shown as one hint line.

### R. `/admin/s1-rewrite` — Rewrite (S1) (score 2.4)

Shots: b3-03 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-03-s1-rewrite-1440-light.webp`),
b3-04 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-04-s1-rewrite-390-light.webp`). axe: 5 critical `select-name`.

Top issues (new):
1. **A paid batch is driven by the browser tab.** The run is a client-side queue with 3 workers
   (`s1-rewrite/page.tsx:455-468`, `:522-536`); closing or reloading the tab stops the remaining tours, and the
   give-up after 5 minutes is decided in the page (`:573-575`). Review's Regenerate, by contrast, enqueues a server job
   and returns at once (`review/reviewApi.ts:104-116`). `/admin/waves` already models a server-side run.
2. **"Select all (918)" then Run with no cost or cap.** The confirm modal names the count, SEO mode, model and brand
   but no estimated cost or time (`s1-rewrite/page.tsx:856-875`); nothing in the page caps the selection. The SEO
   mode select reads "Standard — DataForSEO keywords…", a paid data source, without a price either.
3. **The run bar sits above the page title** (b3-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-03-s1-rewrite-1440-light.webp`);
   `PageFrameHeader` holds Brand / SEO mode / Model / Run at `:680-755`, `PageHeader` comes after at `:760`). On a
   phone the first screen is the run settings and filters, no tour visible (b3-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-04-s1-rewrite-390-light.webp`)).
4. **Status pill repeats the Rewrites column**: "READY (REWRITTEN 1×)" wraps to three lines next to a "Rewrites 1"
   column (`s1-rewrite/messages.ts:26-27`) [pill length: AA-1199 Q11].
5. **Kit button overridden**: Run rewrite re-colours the kit primary button and its disabled state by hand
   (`s1-rewrite/page.tsx:739-748`); hard-coded tenant id (`:25`, also `upload/page.tsx:20`).

Redesign idea: **a run composer over a server job.** Page header "Rewrite tours" with the count of tours needing a
rewrite. Left: the tour list (kit `FilterBar`: country, file, status, "new since last import"), selection in the
DataTable. A sticky bottom bar appears on selection: "12 tours selected · about $X · about N min · Brand v2 ·
Standard SEO · Sonnet 5.5 (set in AI gateway)" with one primary "Start rewrite". Start creates a wave/job on the
server (concurrency and batch cap from Catalogue settings) and the page shows its progress from the job table, so the
tab can close; the live writing drawer stays as a "watch one tour" view.

### Q. `/admin/review` — Review Queue (score 2.8)

Shots: b3-05 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-05-review-1440-light.webp`),
b3-06 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-06-review-1440-dark.webp`), b3-07 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-07-review-390-light.webp`),
b3-08 drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-08-review-drawer-1440-light.webp`). axe: sidebar + gold count only; dark mode
reads well (no new contrast node).

Top issues (new):
1. **Browser prompt for a reviewer name on load** (X-3) — on the viewer's landing page.
2. **Rows are 125 px and carry four actions.** Each row: three reason chips + a "—" line, then Regenerate, an
   icon-only dismiss button, Reject, Approve (b3-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-05-review-1440-light.webp`)); 73 pending
   means ~9,000 px of scrolling; the tour name is cut at ~180 px ("Rajasthan: Forts, Palace…") while the reasons column
   takes 300 px. Approve without opening the drawer skips the source check the drawer asks for (17/53 sentences
   checked in the sample, b3-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-08-review-drawer-1440-light.webp`)).
3. **Empty queue = an icon with no words** (X-4, `review/page.tsx:660-664`).
4. **Same score, two colours**: "7.0" is bold green in row 1 and grey regular in row 4 of the same capture
   (b3-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-05-review-1440-light.webp`)); the legend explains reason colours but not score
   colours.
5. Drawer copy: "UNSURE 25%" chips on each sentence do not say unsure of what (the support model's confidence); the
   kit `AiNotice` line is good.
6. Phone: 4 filter selects stack into 4 rows above the first card (b3-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-07-review-390-light.webp`))
   [README M4].

Redesign idea: **a two-pane review inbox.** Left: a compact list (tour, country, score, one most-severe reason chip,
age), filters in the kit `FilterBar` with counts per reason. Right (or full-screen on phone): the selected tour with
the source check, editable fields and a fixed decision bar (Approve, Reject…, Regenerate…, Skip) plus keyboard
shortcuts (J/K next/previous, A approve, R reject). Bulk select stays for Regenerate only. Empty state: "Queue is
clear · last approved 2 h ago · Open Master Content".

### M. `/admin/master-content` — Master Content (score 2.5)

Shots: b3-09 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-09-master-content-1440-light.webp`),
b3-10 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-10-master-content-390-light.webp`),
b3-11 loading (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-11-master-content-loading-1440-light.webp`). axe: 3 critical `select-name`.

Top issues (new):
1. **Phone: no tour on the first screen and a tiny inner scroll pane.** The split frame fixes the header, four KPI
   cards, tabs and the filter wall; the list scrolls inside what is left (b3-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-10-master-content-390-light.webp`);
   `PageFrame variant="split"` with `overflow: hidden`, `master-content/page.tsx:1190`, `:1257`).
2. **Five row actions on three lines**: View, Versions, Set active/inactive, Retire, Trash (`master-content/page.tsx:900-935`);
   Set inactive is one click with no confirm (`:1131-1143`), Retire and Trash go through the DRY RUN dialog. Three
   export buttons (Export Audit CSV, CSV, XLSX) sit beside the filters.
3. **The score chart says little**: 854 of 893 tours in "9-10" and Avg Quality 9.9, while the table rows show 7.0,
   10.0 (b3-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-09-master-content-1440-light.webp`)); the hand-built bar list
   (`master-content/page.tsx:1227-1257`) sits inside the KPI grid as a fourth "tile". "Tours (filtered) 893 ↳ whole
   catalog" reads as a contradiction.
4. **Internal id in the description** (X-5) and a whole-page spinner while loading (X-4).
5. "LLM Cost (30d) $30.95" on a content page is useful context but belongs next to Spend; USD only, correct.

Redesign idea: **a catalogue list with a detail drawer.** Header "Master pool" + counts as filter tabs (Active 860 ·
Inactive 24 · Trashed 9). Toolbar: kit `FilterBar` (search, country, score band from settings, version), one
"Export ▾" menu. Table: tour, country, score (with band chip), versions, status, last change; one row menu (Set
inactive…, Retire…, Trash…, all through the kit dialog with reason and DRY RUN). Score distribution becomes a small
histogram above the table that filters on click, with bands from settings (so 9-10 splits further if most tours sit
there). Cost moves to a link "LLM spend for these tours → Spend".

### A. `/admin/atom-curation` — Atoms & routes (score 1.8)

Shots: b3-12 Atomize (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-12-atom-curation-atomize-1440-light.webp`),
b3-13 Score (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-13-atom-curation-score-1440-light.webp`),
b3-14 Route/Hub (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-14-atom-curation-route-hub-1440-light.webp`),
b3-15 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-15-atom-curation-390-light.webp`). axe: up to 109 serious (Route/Hub).

Top issues (new):
1. **6,000-8,400 words per section on first load** (Atomize 7,072, Route/Hub 8,373; 401 text nodes under 12 px on
   Atomize). The Atomize view lists 893 tours and atom cards side by side with every chip in caps; Score/Route tables
   wrap the tour name over five lines (b3-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-13-atom-curation-score-1440-light.webp`)).
2. **Navigation inside navigation, not in the URL.** A second left nav (01 Atomize … 04 Route/Hub) sits beside the
   global sidebar; switching sets state only (`atom-curation/page.tsx:1122-1126`), so `?section=` works on entry but
   reload/Back/sharing loses the section. Header "Market" and a table "Market" filter coexist on Score and Route/Hub.
3. **Numbers unformatted and repeated**: header tiles "26046", "10295", "88728" (`atom-curation/page.tsx:1212`, no
   `useFormat`), then "Total atoms 26046" again in the Atomize section; route scores elsewhere are "14,232.2".
   Header tiles are hand-built (`:1198-1215`) instead of kit `KpiTile`.
4. **Stale and internal copy** (X-6): "02–05", "see ADR-0003", "Platform-wide monitoring — Atomize is the only section
   AA acts on…"; clipped placeholders "Min total rai", "Search Route nam" (b3-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-13-atom-curation-score-1440-light.webp`),
   b3-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-14-atom-curation-route-hub-1440-light.webp`)).
5. **Delete without feedback** (X-4): optimistic, response ignored (`atom-curation/page.tsx:286-293`); its own pager
   (`PageFooter`, `:1068-1083`) beside the DataTable pager on the other sections; hard-coded markets (X-2).
6. Gold links in every Score/Route row: 50-100 contrast failures per view **[AA-1199 Q3]**.

Redesign idea: **split "act" from "monitor".** Atomize (the only section AA acts on, per its own copy) becomes a
review list: unreviewed atoms grouped by tour, filter by lifecycle/market, actions Keep / Remove… with undo.
Segment, Score and Route/Hub become tabs of one read-only "Routes & scores" page whose tab is in the URL
(`?section=`), each a kit DataTable with tour name as a fixed-width column, numbers through `useFormat`, a single
filter bar (tour, market) and a formula explainer in a `GuidePanel`. The six header counts become one compact line
("893 tours · 26,046 atoms · 10,295 segments · 1,180 routes · 26 hubs").

### W. `/admin/content-workspace` — Hand-made tours list (score 3.7)

Shot: b3-16 empty search (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-16-content-workspace-empty-search-1440-light.webp`); first pass shot 08.
axe: sidebar only.

Top issues (new; the first pass covered the sentence pill):
1. **"No hand-made tours yet" for a search with no match** (X-4, kit DataTable).
2. The list loads `?limit=200` with no server paging (`content-workspace/page.tsx:30`): past 200 tours rows vanish
   silently.
3. All three rows are synthetic test tours with issue ids in their names ("SYNTHETIC S300 AA-1181 …", "SYNTHETIC S290
   AA-1148 …"), and the first row is a Deleted tour [README Q2 / S283 D1; not a code defect]. A "Show deleted" filter
   (off by default) would keep deleted tours out of the default view.
4. Buttons nested in links (`<Link><Button>`, `content-workspace/page.tsx:66-76`; 2 `a button` found live): two Tab
   stops per action, invalid nesting; "Refresh" `aria-label` is a hard-coded English string (`:70`).
5. "Supplier links" (917 Excel tours) hangs off this hand-made list as a header button (see S below).

Redesign idea: keep the layout (it is the best page of the batch); add state filter tabs (Draft · Live · Deleted),
server paging, a "no match" state, and turn "Supplier links" into a Catalogue item of its own.

### N. `/admin/content-workspace/new` — New hand-made tour (score 3.3)

Shots: b3-17 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-17-content-workspace-new-1440-light.webp`),
b3-18 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-18-content-workspace-new-390-light.webp`). axe: sidebar only; 0 at 390.

Top issues (new):
1. **Range field split across rows**: "Group size from" sits in the third column and "to" wraps alone to the next row
   (b3-17 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-17-content-workspace-new-1440-light.webp`); auto-fit grid
   `content-workspace/_parts/FactsForm.tsx:143`, fields at `:173-177`). Do: one kit `RangeField` (from–to in one
   control group with one label).
2. **Supplier = two controls**: a search box above a native select that lists every supplier (up to 200 in
   the same API, `supplier-links/page.tsx:201`; `FactsForm.tsx:95-98`), and the list shows test suppliers with issue ids
   (`SYNTHETIC S289 AA-1153 Lotus DMC A …`). Do: kit `Combobox` (type-ahead, server search, "Add in Booking" hint).
3. **Create is visible to the read-only session** and stays disabled with no reason until a name is typed (probe:
   `CREATE TOUR (disabled)`); "Create tour" is uppercase while other buttons are not [AA-1199 Q11].
4. Good: "Before you publish" checklist on the right, personal-data warning in Basics, "1 day usually means 0
   nights" hint, Customer wording / History tabs disabled until the tour exists.

Redesign idea: **a short create step, then the editor.** "New tour" opens a modal with the three required facts
(name, country, AA supplier via combobox) and Create; the full facts form, days, images and inclusions are the
editor's job (autosave already exists there). This removes the long disabled form and the double breadcrumb.

### E. `/admin/content-workspace/[tourId]` — Tour editor (score 2.9)

Shots: b3-19 Facts (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-19-tour-editor-facts-1440-light.webp`),
b3-20 Customer wording (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-20-tour-editor-wording-1440-light.webp`),
b3-21 loading (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-21-tour-editor-loading-1440-light.webp`),
b3-22 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-22-tour-editor-390-light.webp`). axe: sidebar only; 0 at 390.

Top issues (new):
1. **A Deleted tour reads as ready to publish.** Header pill "DELETED", Facts disabled, yet the side panel says
   "100% complete · Everything needed is there. Publish from the Customer wording tab", and Customer wording keeps
   editable fields, Save draft and Unlock (b3-19 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-19-tour-editor-facts-1440-light.webp`),
   b3-20 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-20-tour-editor-wording-1440-light.webp`)). Facts use `view.editable`
   (`TourWorkspaceEditor.tsx:145`), the draft editor only the role (`TourDraftEditor.tsx:264`). Do: one
   `editable` from the tour state for every tab, and a "This tour is deleted · Restore" banner instead of the checklist.
2. **"Locked by admin:<uuid>"** (X-5) and **Unlock reason in `prompt()`** (X-3).
3. **States**: "…" while loading, red text on error (X-4); a stale-save conflict offers only a full page reload
   (`TourWorkspaceEditor.tsx:310`), which drops the user's unsaved edit; show both versions or keep the edit in
   the field.
4. **Wayfinding**: tab not in the URL (`useState("facts")`, `TourWorkspaceEditor.tsx:276`), breadcrumb shows
   "Content workspace" without the tour, top bar shows "AA Catalogue / Content workspace" [README M5]; the 75-char
   title wraps to 4 lines on a phone (b3-22 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-22-tour-editor-390-light.webp`)).
5. Field labels in caps with character counts ("SEO META 144/170") are good guidance; the limits come from the API
   (`lib/contentWorkspace.ts:60`), as the rule asks.

Redesign idea: **a record layout with a status rail** (README L3 `RecordLayout`): header = tour name, state badge,
supplier, "Saved 06:58", one primary action that follows the state (Publish, Restore, or Unlock); left = tabs in the
URL (Facts, Customer wording, Preview, History); right rail = "Before you publish" (only for draft/live), "Who this
change reaches", preview link. Read-only and deleted states use one banner and disable every tab the same way.

### S. `/admin/content-workspace/supplier-links` — Supplier links (score 2.9)

Shots: b3-23 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-23-supplier-links-1440-light.webp`),
b3-24 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-24-supplier-links-390-light.webp`). axe: sidebar only; 0 at 390.

Top issues (new):
1. **Hidden page for a 917-tour job.** Not in the sidebar (link from the hand-made list only,
   `content-workspace/page.tsx:66`), although it is about Excel tours, not hand-made ones; top bar says "AA Catalogue /
   Content workspace" with no leaf.
2. **Two search boxes** (X-1) and a country select.
3. **The key column is empty**: "Supplier text in the sheet" shows "—" on every visible row and every suggestion is
   "None: choose one"; KPI "With a suggestion 0" (b3-23 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-23-supplier-links-1440-light.webp`)).
   Either the source text is not read for these rows or the description ("whose supplier is only the text of the
   Excel sheet") is wrong; to verify with the data owner (read-only lane, not checked in the DB).
4. Good: DRY RUN before "Apply suggestions", bulk cap from the API, kit `Modal` + `Field`, reason required.
5. 1,585 words at 390: 50 cards with five fields each; the per-row "Link" action needs the card's tap target
   [README M4 priority columns].

Redesign idea: **a work queue in the Catalogue nav** ("Supplier links · 917"). Default view groups unlinked tours by
the sheet's supplier text (or by country when the text is empty), so one pick of an AA supplier links a group with
one reason and a DRY RUN preview; suggestions first, then the rest. KPIs become the filter tabs (Not linked ·
Suggested · Linked).

## Strengths to keep

- Review Queue links and filters live in the URL (`review/page.tsx:674-677`), score bands and pass line come from
  settings, regenerate is a background job, the drawer has a sentence-level source check and the kit `AiNotice`.
- Master Content retire/trash use a kit dialog with a DRY RUN of the impact (`master-content/page.tsx:809`).
- Content workspace is built from kit parts end to end, with autosave status, server limits for text fields, a
  required-items checklist and a "Who this change reaches" panel; 0 axe violations at 390 on its four pages.
- USD only (Master Content cost), English by default, no tenant-facing internal scores on these staff pages.

## Suggested order for this batch

1. X-3 remove the Review prompt and the `x-reviewer-id` shim; E-1 one `editable` for deleted tours. S, stop wrong
   input today.
2. Kit once: required name on `Select`, DataTable `noMatchTitle` and `searchable` default, `RangeField`, `Combobox`,
   `ReasonModal` (reason length from settings), `ActorLabel` (batch 2 X-5); then X-1 move the five filter rows onto
   `FilterBar` with URL state. S-M.
3. X-2 limits into Catalogue settings (upload size and range, rewrite concurrency and give-up, markets). S.
4. Page work: Rewrite as a server job with a cost line (R-1, R-2), Master Content phone layout and row menu, Review
   two-pane, Atoms split into "Atomize" and "Routes & scores" with URL tabs. M each.

No finding needs a new paid service. Proposed Linear issues are not created here (ask first).
