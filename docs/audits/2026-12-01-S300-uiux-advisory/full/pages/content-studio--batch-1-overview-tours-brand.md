---
id: OPS-08-s300-uiux-full-content-studio-1-overview-tours-brand
title: "S300 full UI/UX audit: Content studio, batch 1 (Overview, Tours, Brand)"
description: "Page-by-page audit of the seven Overview, Tours and Brand routes of the AA-Partner Content studio (portal redirect, Dashboard, Marketplace in-my-catalog view, My Tours, AA prices, Brand Identity, Facts)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-partner, aa-cis]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# Content studio, batch 1: Overview, Tours, Brand (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://portal.lumiguides.it.com`, 01/12/2026, two runs (13:08-13:11 and 13:28, UTC+7), headless
  Chromium (Playwright from `tools/uat`), one browser at a time (`free -h` before each launch: 5.1-6.4 GiB available),
  closed after each run.
- **Identities** (partner sign-in with the MFA admin profile, password and authenticator read at run time, never
  printed; sessions kept in the scratchpad only):
  - `aowner` = the `studio` identity (secret `crm/dev/e2e-test-studio/viewer`). **Re-checked again: CIS answers
    `content_studio_role: "owner"` for "Atlas & Hearth"** (`GET /api/tenant/me`), same as batch 2. `tools/uat/lib/signin.cjs:15`
    still calls it the viewer (drift S299 O2 is in the CIS membership).
  - `audit` = `studio-audit`, editor of "Atlas & Hearth (Audit)" (13 tours in My Tours), chosen on the studio chooser
    (a session POST, `/api/auth/tenant-select`, no Dev data).
  - `reh` = `studio-rehearsal`, owner of "E2E Pilot Rehearsal Travel" (5 tours).
  - `studio-editor`: **secret `crm/dev/e2e-test-studio/editor` does not exist** (`DescribeSecret` -> ResourceNotFound).
  - **No viewer identity exists on Dev.** The viewer column is **simulated in the browser**: `/api/tenant/me` rewritten
    to `content_studio_role: "viewer"` (what `useStudioRole` reads, `web/app/_kit/local/studio/useShellData.ts:31`), and
    two writes answered locally with the exact CIS body
    (`{"detail":"studio_role_forbidden","message":"Your Content studio role (viewer) cannot make this change."}`,
    `apps/AA-CIS-App/api/middleware/tenant_role.py:122-128`): one Brand save, one Add fact. Neither reached Dev.
- **No writes.** Every other non-GET to `*.lumiguides.it.com` was aborted (none happened). Not pressed: Save as new
  version (except the simulation), Restore (history), Upload brand guide, Add fact (except the simulation), Use my
  own, Save / Request rewrite / Export DOCX in the My Tours drawer, Upgrade.
- **Captures:** 49 page loads (1440 light for every route and identity; 390 light for Marketplace in-my-catalog,
  My Tours, AA prices, Brand, Facts; 1440 dark for My Tours, Facts and Brand). axe-core (`wcag2a`, `wcag2aa`,
  `wcag21a`, `wcag21aa`, `wcag22aa`) on each, plus `h1` and headings, text under 12 px, uppercase nodes, targets under
  24 px, first 8 Tab stops, DOMContentLoaded / network-idle. Compact results (no page text, ids masked):
  [content-studio--batch-1-overview-tours-brand.axe.json](content-studio--batch-1-overview-tours-brand.axe.json).
  Key shots: `../shots/content-studio/b1-*.webp` (31 files, all under 180 KB).
- **Code:** AA-Partner `origin/main` `55eff7f8` (exported with `git archive` to the scratchpad; the local checkout is
  `af2f652c`). Paths are relative to `apps/AA-Partner/web/` unless they start with `apps/`. `_c/` =
  `app/(studio)/portal/_components/`.
- **Builds on** the first pass ([../../audit/crm-portal.md](../../audit/crm-portal.md) F1-F13, which loaded Dashboard,
  Marketplace browse, AA prices and Brand), the README plan ([../../README.md](../../README.md)), the route inventory
  ([../inventory/content-studio.md](../inventory/content-studio.md)) and batch 2
  ([content-studio--batch-2-create-and-content.md](content-studio--batch-2-create-and-content.md) B2-1..B2-5). Already
  filed, tagged, not argued again: **[AA-1199]** Q3, Q4 nav group labels, Q5, Q6 title / `h1` / skip link, Q7, Q8,
  Q11 uppercase, Q14, Q15; **[AA-1200]** Q9/Q10 copy (API Calls / RPM, ISO codes); **[AA-1201]** type/spacing tokens,
  lint, axe in CI. README items not filed carry their number (M4, M11, Q12, Q13).

### Correction to the route inventory

The inventory says Facts reads the role and shows viewers a read-only note (`BrandFacts.tsx:383`). It does not:
`BrandFacts.tsx` never calls `useStudioRole` (the role-aware files are only `aa-prices/page.tsx`,
`account/trip-planner/page.tsx`, `_c/TourRetirementSettingsCard.tsx`, `_c/AccountAddOns.tsx`, by `grep -rl useStudioRole`).
Line 383 is the note for an **older fact of a kind that is now Adventure Asia's** (`factReadOnly`, AA-1144 D7), shown
to every role. A viewer sees "Add a fact" and the full form
(b1-viewer-sim-facts-add (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-facts-add-1440-light.webp`)).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page at 1440, light and dark, all identities | `color-contrast` serious 6 (sidebar group titles TOURS / BRAND / CREATE / CONTENT / ACCOUNT / APPS) **[AA-1199 Q4]**; `target-size` serious 1 (a folded group header) **[AA-1199 Q4]**; Dashboard has only the 6 contrast nodes |
| Every capture at 390 (bottom bar) | none |
| Studio chooser (the editor and owner states before a tenant was chosen) | `color-contrast` serious 2; batch 4 owns that page |

No page in this batch adds an axe rule of its own. Checked by hand, not caught by axe:

- **Brand has no `h1`** in any state: its title is a hand-built `<h2>` (`_c/BrandTab.tsx:344`), not the kit
  `PageHeader`, so the kit fix planned in **[AA-1199 Q6]** will not reach it on its own. The first pass noted the
  missing `h1` (F5); the cause is new.
- **The brand guide upload cannot be reached by keyboard**: the drop zone is a `div` with `onClick` and no `tabIndex`
  or role (`_c/BrandTab.tsx:454-458`), the real `<input type=file>` is `display:none`; measured live: `tabIndex -1`,
  no role. Fails [SC 2.1.1 Keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html). New.
- **The My Tours drawer has no heading** (0 `h1-h3` inside the dialog; sections are 10-11 px uppercase `div`s,
  `_c/CatalogDrawer.tsx:84,126`), and it has **two Close buttons** (kit Drawer header plus `_c/CatalogDrawer.tsx:218`),
  both announced "Close" (b1-my-tours-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-drawer-1440-light.webp`)). New.
- Row checkboxes in My Tours are 13 x 13 px at 1440 (kit `DataTable`); spacing keeps them inside
  [SC 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html), but they are hard to hit on a
  touch laptop. **[AA-1201]** territory.
- First Tab stops are the sidebar on every page (no skip link) **[AA-1199 Q6]**. No horizontal overflow anywhere.

## Batch-wide findings (new evidence)

### B1-1. Role-blind writes reach four more pages, and Brand prints the code (high, S)

Batch 2 (B2-1) showed the pattern on Create and Publish. New places in this batch:

- **Brand**: a viewer can edit every field and press "SAVE AS NEW VERSION"; the refusal prints
  **`studio_role_forbidden`** in red beside the button
  (b1-viewer-sim-brand-save403 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-brand-save403-1440-light.webp`)), because the
  save takes `body.detail` first (`_c/BrandTab.tsx:255`). "Restore" in the version history is shown to viewers too
  (`_c/BrandTab.tsx:513`).
- **Facts**: the refusal is a good sentence ("Your role can read facts but not change them. Ask the workspace owner.",
  `lib/studio/lib.messages.ts:174`, mapped by status in `lib/studio/facts.ts:216`), but only **after** the viewer has
  filled three fields and pressed Add
  (b1-viewer-sim-facts-add403 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-facts-add403-1440-light.webp`)). The role is known
  when the page opens.
- **My Tours drawer**: viewers get editable highlight inputs, "Edit", "+ Add", the remove crosses and
  "REQUEST REWRITE" (b1-viewer-sim-my-tours-drawer-bottom (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-my-tours-drawer-bottom-1440-light.webp`));
  `_c/CatalogDrawer.tsx` and `_c/CatalogTab.tsx` do not read the role.
- **Dashboard, as editor**: "Upgrade" on the membership card (`_c/DashboardTab.tsx:129-131`, a plan change is an
  account write the editor cannot make, `tenant_role.py:48`) and the Get started step "Connect WordPress → Connect"
  (`_c/GettingStarted.tsx:50`), which ends in the connect form the editor cannot submit (batch 2 page 6)
  (b1-editor-dashboard (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-editor-dashboard-1440-light.webp`)).
- Do: the two-layer fix of B2-1 (one `plainError` mapping for `studio_role_forbidden` / `view_as_read_only`, and a
  kit `RoleGate` in the CIS canonical kit). Facts is the model for the message; AA prices
  (b1-viewer-sim-aa-prices (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-aa-prices-1440-light.webp`)) is the model for the
  gate. For editors, Get started should end the WordPress step with "Ask the owner to connect WordPress" instead of a
  link. Not filed.

### B1-2. "Request rewrite" spends a rewrite on one click, with no quota line (high, S)

- In the My Tours drawer, "REQUEST REWRITE" calls the rewrite at once (`_c/CatalogTab.tsx:370-377` ->
  `rewriteM.mutate`, `_c/CatalogDrawer.tsx:283-284`): no confirm, no "uses 1 of your 200 rewrites", and it discards
  unsaved edits in the open drawer (`setDirty(false)` on success, `_c/CatalogTab.tsx:150-155`).
- The Marketplace drawer does show the meter beside its rewrite button ("200 rewrites left this period",
  b1-viewer-sim-marketplace-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-marketplace-drawer-1440-light.webp`)), so the
  same paid action reads differently on two pages.
- Do: one kit-level confirm for metered actions (title, what changes, "Uses 1 of 200 rewrites this month", primary
  "Rewrite again"), used by both drawers and the bulk rewrite. Not filed.

### B1-3. One set of tours, three views, three price formats (medium, M)

- The agency's picked tours appear in **Marketplace › In my catalog** (cards: price, version badge, status;
  b1-tours-mine-view (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-tours-mine-view-1440-light.webp`)), **My Tours** (table: name,
  country, status; b1-my-tours (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-1440-light.webp`)) and, for prices, **AA prices**
  (rows per group size). A card in the first opens the second filtered to one row
  (b1-my-tours-deep-link (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-deep-link-1440-light.webp`);
  `marketplace/MyCatalog.tsx:83`), where the person must press "Open" again.
- The same tour is priced two ways for the same agency: Marketplace card "From **$370** per person · Suggested retail
  (RRP) for 2 travellers, not your agency's price"
  (b1-reh-tours-mine-view (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-reh-tours-mine-view-1440-light.webp`)); AA prices "**292.21 USD**"
  per person and "370.00 USD" RRP (b1-aa-prices (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-aa-prices-1440-light-full.webp`)). USD only
  holds, but the format differs (`$370` vs `292.21 USD`) and the card does not link to the agency price it mentions.
- 8 of 9 (Atlas & Hearth) and 4 of 5 (rehearsal) picked tours read "Price on request"; the AA prices page says "Priced
  tours: 3 of 844". Dev data, but nothing tells the agency which of **its** tours have an agency price.
- Do: see the redesign ideas of pages 3-5: one My Tours table carries price and version; Marketplace becomes browse
  only; one kit `Money` formatter for the studio (`$292.21`, RRP labelled) and one place for agency prices.

### B1-4. Hand-built headers and fields beside the kit (medium, M)

- Brand: hand-built title block (`_c/BrandTab.tsx:340-353`), uppercase 10.5-11 px section captions (`:433`, `:451`),
  a raw drop zone (`:454-466`), 9-22 px raw sizes; Facts: a local `Field` and raw `<select>`/`<input>` with inline
  styles (`_c/BrandFacts.tsx:33-49`, `:219-250`) beside the kit `Field`/`Input`/`Select` that Brand already uses;
  My Tours: the list title "Your tours" is a 15 px `span` (`_c/CatalogTab.tsx:310`) under the page `h1`, and the deep
  link banner is hand-styled (`:282-306`) instead of a kit `Notice`.
- Uppercase: "SAVE AS NEW VERSION", "REQUEST REWRITE", "ADD FACT", "UPDATED BY ADVENTURE ASIA", "READY" **[AA-1199
  Q11]**; 123 uppercase text nodes on AA prices at 390 (the card labels of every row,
  b1-aa-prices-390-cards (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-aa-prices-390-light-cards.webp`)).
- Do: Brand to `PageHeader` + kit `Section`s, Facts to kit `Field`/`Select`/`DateField`, the drawer sections to kit
  `Section` with `h3` titles. Mechanical, one PR per page **[AA-1201]** for the size tokens.

### B1-5. Limits written in code, not in admin settings (medium, S)

- Own facts per agency: `MAX_TENANT_FACTS = 200` (`apps/AA-CIS-App/services/acp_shared/facts_store.py:40`), shown as
  "Your facts (0 of 200)".
- Brand guide upload 5 MB (`_c/BrandTab.tsx:275`, and in copy "Max 5MB"); brand context 2,000 characters with a red
  warning from 1,800 (`_c/BrandTab.tsx:420`).
- Standing rule: every threshold editable in admin settings. Do: move the three into the CIS settings registry the
  other studio limits use, read them through `/v1/facts` (`max_own` already travels) and the brand-identity GET.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable; the mean is
over the applicable columns.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/portal` (redirect) | – | – | 4 | – | – | – | – | – | – | 4 | **4.0** |
| `/portal/dashboard` | 3 | 2 | 3 | – | – | 3 | 3 | 3 | 2 | 3 | **2.8** |
| `/portal/tours?view=mine` | 3 | 3 | 2 | – | – | 4 | 3 | 3 | 2 | 3 | **2.9** |
| `/portal/tours/mine` | 3 | 3 | 2 | 2 | 3 | 3 | 2 | 3 | 2 | 3 | **2.6** |
| `/portal/aa-prices` | 4 | 2 | 3 | – | 2 | 4 | 3 | 2 | 3 | 4 | **3.0** |
| `/portal/brand` | 2 | 2 | 3 | 2 | – | 3 | 2 | 3 | 3 | 2 | **2.4** |
| `/portal/facts` | 3 | 3 | 3 | 2 | 3 | 4 | 3 | 3 | 2 | 2 | **2.8** |

### 1. `/portal` — redirect (NEW, score 4.0)

Live: `307` to `/portal/dashboard` in 0.96 s; old slugs `308`: `/portal/t0-brand` -> `/portal/brand`,
`/portal/t4-pool` -> `/portal/tours/mine`, `/portal/tours/marketplace` and `/portal/marketplace` ->
`/portal/tours?view=mine` (redirect check without following, see the JSON). Code `portal/page.tsx:9-11`,
`next.config.ts:25-41`.

Top issue (low, S): `/portal/marketplace` lands on "In my catalog", not on the catalog to browse; someone with an old
"Marketplace" bookmark expects the browse view. Redesign idea: keep the redirect; send `/portal/marketplace` to
`/portal/tours` (browse) and keep only `/portal/tours/marketplace` (the old Tour overview) on the in-my-catalog
view, or on My Tours once page 3's idea lands.

### 2. `/portal/dashboard` — Studio home (covered by the first pass; score 2.8)

Shots: owner b1-dashboard (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-dashboard-1440-light.webp`), editor
b1-editor-dashboard (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-editor-dashboard-1440-light.webp`). axe: sidebar only. Not repeated:
"API Calls / RPM" copy **[AA-1200 Q10]**, shell split (first pass L2).

Top issues (new):
1. **Editor sees actions it cannot take** (B1-1): "Upgrade" and "Connect WordPress → Connect".
2. **Money fills the first screen of a content tool** (medium, S): Membership (dark card) + This month (amount due
   $409.50 with five lines) + Plan fee + Rewrites this month tiles repeat the plan and the quota on one page; the work
   (pieces ready to review, tours being written) is only in "Recent activity" at the bottom right.
3. **Recent activity is a version log, not news** (medium, S): five rows for one tour (v9 Edited, v8 Rejected, v7
   Rejected, v6 Edited, v5 Rejected) with a red cross and "REJECTED" but no reason and no link to the version
   (b1-dashboard (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-dashboard-1440-light.webp`); state mapping `_c/workStatus.tsx:105-120`,
   row `_c/DashboardTab.tsx:224`).

Redesign idea: **a work-first home.** Row 1 "Needs you now" (README M2 `NeedsYouNow`: pieces ready to review, tours
updated by Adventure Asia, posts ready to publish, each with a count and one link); row 2 quick actions (Rewrite a
tour, Write a post, Add booking terms); row 3 a compact plan strip "Growth · 0 of 200 rewrites · resets 1 Jan" with
"Details" for owners only. Billing amounts move to Account › Billing. Activity groups by tour ("Pikey Peak Trek: 3
versions rejected, latest edited 19 Nov") and each row opens the version.

### 3. `/portal/tours?view=mine` — Marketplace, In my catalog (NEW view, score 2.9)

Shots: b1-tours-mine-view (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-tours-mine-view-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-tours-mine-view-390-light-full.webp`), rehearsal owner
b1-reh-tours-mine-view (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-reh-tours-mine-view-1440-light.webp`). axe: sidebar only.
Network idle 2.8-3.1 s. States in code: skeleton, `ErrorState` with retry, `EmptyState` with "Browse tours"
(`marketplace/MyCatalog.tsx:51-61`).

Top issues (new):
1. **A second list of My Tours** (high for IA, M): the subtitle itself says "Open one to review, edit or export it in
   My Tours"; the card opens a filtered My Tours list, not the tour (B1-3). Sidebar "Marketplace" is active while the
   person looks at their own tours.
2. **Price and version badges carry little** (medium, S): "Price on request" on 8 of 9 cards; "V9", "V6" badges in the
   info tone (`marketplace/MyCatalog.tsx:82`) with no meaning given; the one priced card shows the RRP and says it is
   not the agency's price without linking to the agency price (B1-3).
3. **Two uppercase stats with no action** (low, S): "TOURS IN YOUR CATALOG 9" repeats the tab label "In my catalog · 9";
   "POSTS PLANNED / WEEK 3" has no link or explanation (`marketplace/MyCatalog.tsx:66-69,92-99`).

Redesign idea: **retire the view.** Marketplace is the catalog to browse; picked tours carry an "In My Tours" chip
there (already drawn on browse cards). Price (agency price if any, else RRP labelled) and version move to columns of
the My Tours table (page 4). `?view=mine` redirects to `/portal/tours/mine`. "Posts planned per week" belongs to the
Create pages.

### 4. `/portal/tours/mine` — My Tours (NEW, score 2.6)

Shots: b1-my-tours (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-1440-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-1440-dark.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-390-light-full.webp`), editor
b1-editor-my-tours (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-editor-my-tours-1440-light.webp`), drawer
1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-drawer-1440-light.webp`) and
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-drawer-390-light.webp`), drawer footer as viewer
b1-viewer-sim-my-tours-drawer-bottom (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-my-tours-drawer-bottom-1440-light.webp`),
deep link b1-my-tours-deep-link (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-my-tours-deep-link-1440-light.webp`). axe: sidebar only;
drawer defects in the axe section. Network idle 2.5-3.4 s.

Top issues (new):
1. **Paid rewrite on one click, edits shown to viewers** (B1-1, B1-2).
2. **Two CSV exports that differ** (medium, S): the toolbar "CSV" is the kit table export (`enableCsv`,
   `_c/CatalogTab.tsx:332`), the selection bar has "CSV (n)" / "XLSX (n)" built with the AI columns and disclosure
   of AA-1168 (`_c/CatalogTab.tsx:188-199,339-346`). By code read, only the second carries the disclosure the page's
   own AI notice promises; the first is one click away and needs no selection.
3. **The table says little** (medium, S): Status is "READY" on every row (9/9, 13/13, 5/5); no price, version, last
   edited or published state; "UPDATED BY ADVENTURE ASIA" sits under 5 of 9 names with no action in the row
   (the drawer explains it). The deep link banner reads "Showing versions for" while the table has one row per tour.
4. **The drawer is a raw editor** (medium, S): locale code "en-US" in mono as its first line
   (`_c/CatalogDrawer.tsx:210`), mono timestamps (`:241-243`), highlights always open as inputs with a cross each,
   Save appears only after an edit at the top while Export and Request rewrite sit at the bottom
   (`:211-216` vs `:280-284`), no headings, two Close buttons.

Redesign idea: **one My Tours workspace.** A kit `DataTable` with columns Tour · Country · Price (agency price, else
"RRP $370") · Version · Last edited · Published on (channels) · Status, where Status only shows exceptions
("Writing", "Failed", "Update from Adventure Asia") and a filter chip per exception. Row click opens the drawer
directly (deep links too). The drawer: title + language name ("English (US)"), tabs Content · Adventure Asia original
· Export, read view by default with an "Edit" switch (hidden for viewers), a sticky footer with Save / Discard, and
"Rewrite again" behind the metered confirm. One "Export" menu (CSV, XLSX, DOCX) that always adds the disclosure.

### 5. `/portal/aa-prices` — AA prices (covered by the first pass; score 3.0)

Shots: b1-aa-prices (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-aa-prices-1440-light-full.webp`),
390 top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-aa-prices-390-light-top.webp`),
390 cards (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-aa-prices-390-light-cards.webp`), viewer
b1-viewer-sim-aa-prices (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-aa-prices-1440-light.webp`). axe: sidebar only. Same
17 rows for owner, editor and rehearsal owner. Role gate works (viewer told to ask the owner). Not repeated: Tour
column width (S299 F2, fixed), hidden Season / discount columns (S299 O4).

Top issues (new):
1. **One row per group size repeats the tour** (medium, M): 17 rows for 3 tours; "Tropical Jewels: Bohol, Dumaguete
   and Siquijor — 6 Days" six times in a row with the same dates. At 390 each row is a 7-field card, so the same tour
   fills six screens (390 cards (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-aa-prices-390-light-cards.webp`)). Table from the CRM
   (`components/aaTariff/AaTariffView.tsx`, imported at `aa-prices/page.tsx:16`).
2. **Values that read as data errors** (low, S): Infant "0.00 USD" (free, or not offered?), Child equal to adult;
   "Priced tours: 3 of 844" counts the whole catalog, not the agency's tours (B1-3).
3. **Viewer page keeps the price disclaimer** (low, S): "Indicative: a quote is the binding price." stays above "Ask
   your owner for access" (`aa-prices/page.tsx:134-136` renders it before the role check).

Redesign idea: **one row per tour and season, group sizes as columns** (1 · 2 · 3-4 · 5-7 · 8-10, "on request"
cells marked), single supplement / child / infant ("Free") as a second line or an expandable row; on phone one card
per tour with a small size-by-price list. Add a filter "Only tours in My Tours" (on by default when the agency has
picked tours) and link each tour to its My Tours row.

### 6. `/portal/brand` — Brand Identity (covered by the first pass; score 2.4)

Shots: b1-brand (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-brand-1440-light-full.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-brand-390-light-top.webp`), history
b1-brand-history (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-brand-history-1440-light.webp`), dark
b1-reh-brand (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-reh-brand-1440-dark.webp`), viewer refusal
b1-viewer-sim-brand-save403 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-brand-save403-1440-light.webp`). axe: sidebar only;
no `h1`, upload not keyboard reachable (axe section).

Top issues (new):
1. **Viewer can edit and gets `studio_role_forbidden`** (B1-1).
2. **The brand guide upload is last, though it fills the form** (medium, S): a .docx brief pre-fills the fields for
   review (`_c/BrandTab.tsx:268-269`), but the drop zone is below 13 fields and the "How we use this" preview, just
   above Save; it is not keyboard reachable.
3. **One long column of 13 fields** (medium, M) with Title Case labels ("Forbidden Words", "Signature Words",
   "Default Call to Action"), a market note box of five near-identical lines ("no search data for this market yet …"
   ×4) and the Save button at the very bottom; the "unsaved" hint sits next to that button only (`:485`), out of view
   while editing the top.

Redesign idea: **a sectioned brand profile with a sticky save bar.** Top: "Start from your brand guide" (upload,
keyboard-reachable kit `FileDrop`), then kit `Section`s with `h2`s: Who you are (name, type, core idea), Who you write
for (markets as a country multi-select, segment, mindset), How you sound (tone, signature words, words to avoid, style,
examples), Calls to action. Right rail: "How we use this" preview and the market note as one line per gap ("No search
data yet for UAE, Saudi Arabia, Singapore, Hong Kong; US data is used"). Sticky bottom bar: "Unsaved changes ·
Discard · Save as version 6". Viewers get the same page read-only with a banner.

### 7. `/portal/facts` — Brand › Facts (NEW, score 2.8)

Shots: b1-facts (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-facts-1440-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-facts-1440-dark.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-facts-390-light-full.webp`), add form
1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-facts-add-1440-light.webp`) and
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-facts-add-390-light.webp`), viewer
form (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-facts-add-1440-light.webp`) and
refusal (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-viewer-sim-facts-add403-1440-light.webp`). axe: sidebar only. Headings correct
(`h1` Facts, `h2` Your facts, `h2` Adventure Asia facts); labels tied to inputs (`htmlFor`, `_c/BrandFacts.tsx:44`).
All three tenants: 0 own facts, 1 Adventure Asia fact ("Laos visa", kind Other), so "Use my own" could not be seen
(it only appears on booking-terms facts, `_c/BrandFacts.tsx:127-128`).

Top issues (new):
1. **Not role-aware** (B1-1, and the inventory correction above).
2. **The form offers what the agency cannot add** (medium, S): "Kind" is a select with one option, "Booking terms"
   (`lib/studio/facts.ts:20`, `_c/BrandFacts.tsx:218-223`); the Subject hint's example is "Mekong cruise price"
   (`_c/brand.messages.ts:34-35`), but prices are Adventure Asia's and cannot be added
   (the page subtitle says so, `_c/brand.messages.ts:19`).
3. **Country is free text that must match exactly** (medium, S): "the country name the tours use, e.g. Laos"
   (`_c/BrandFacts.tsx:236-239`, hint `_c/brand.messages.ts:41`); the writer matches by kind, subject and country text
   (`subjectKey`, `lib/studio/facts.ts:203-205`), so "Lao PDR" or a typo silently fails to replace the Adventure Asia
   fact. Dates are native `type="date"` fields showing `mm/dd/yyyy` (`_c/BrandFacts.tsx:243,249`), a new instance of
   README **Q12** in the studio.
4. **Long explanation before the action** (low, S): a 4-line subtitle at 1440 and 8 lines at 390 before "Add a fact"
   (390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b1-facts-390-light-full.webp`)); two "Columns" buttons and a pager for one row
   (**Q13**); "Edit with unsaved changes" closes through `window.confirm` (`_c/BrandFacts.tsx:347`, README **M11**);
   the cap of 200 is hard-coded (B1-5).

Redesign idea: **booking terms as a short checklist, Adventure Asia facts as reference.** Top section "Your booking
terms" lists the subjects the writer uses (Deposit, Payment, Cancellation, Changes, plus "Other term"), each row
showing your text and source or "Using Adventure Asia's" with "Add yours"; the form drops Kind, uses a country picker
fed by the catalog countries ("All countries" default) and kit `DateField`s. Below, "Adventure Asia facts" as a
collapsed reference table with search and "Use my own" on booking terms. The long explanation becomes one line plus
a "How facts are used" link.

## Not checked

- A real viewer session (no viewer identity on Dev; simulated as described) and staff view-as (writes an audit row).
- `studio-editor` (secret missing); Vietnamese UI; loading states under a slow network (no throttling run).
- "Use my own" and the edit drawer of an own fact (no booking-terms fact on Dev for these tenants; adding one is a
  write); Brand history "Restore"; the brand guide upload; the rewrite panel after "Request rewrite".
- Whether the toolbar CSV in My Tours omits the AI disclosure was read from code, not by downloading the file.

## Proposed follow-ups (not filed; for the tech lead)

| # | What | Where | Size |
|---|---|---|---|
| 1 | Map `studio_role_forbidden` everywhere (Brand save first) and gate write controls with a kit `RoleGate` (Brand, Facts, My Tours drawer, Dashboard Upgrade / Get started) | CIS kit + AA-Partner `_c/BrandTab.tsx`, `_c/BrandFacts.tsx`, `_c/CatalogDrawer.tsx`, `_c/DashboardTab.tsx`, `_c/GettingStarted.tsx` | S-M (joins B2-1) |
| 2 | Metered-action confirm with the quota line for every rewrite button | CIS kit + `_c/CatalogTab.tsx`, marketplace drawer | S |
| 3 | One export path in My Tours that always adds the AI disclosure | `_c/CatalogTab.tsx` | S |
| 4 | Retire `?view=mine`; price and version columns in My Tours; drawer opens from deep links | `marketplace/*`, `_c/CatalogTab.tsx` | M |
| 5 | AA prices: one row per tour and season, sizes as columns, "Only my tours" filter | `components/aaTariff/AaTariffView.tsx` (shared with CRM) | M |
| 6 | Brand: `PageHeader`, sections, upload first and keyboard reachable, sticky save bar | `_c/BrandTab.tsx` | M |
| 7 | Facts: drop the one-option Kind, fix the hint, country picker, kit `DateField`, kit `Field` | `_c/BrandFacts.tsx`, `_c/brand.messages.ts` | S |
| 8 | Facts cap, brand upload size and brand context length into admin settings | CIS `services/acp_shared/facts_store.py:40` + settings; `_c/BrandTab.tsx:275,420` | S |
| 9 | Work-first Dashboard (Needs you now, compact plan strip, grouped activity) | `_c/DashboardTab.tsx` | M |
| 10 | Correct the inventory row for Facts (not role-aware) and `tools/uat/lib/signin.cjs:15` (`studio` is an owner) | docs + tools | XS |
