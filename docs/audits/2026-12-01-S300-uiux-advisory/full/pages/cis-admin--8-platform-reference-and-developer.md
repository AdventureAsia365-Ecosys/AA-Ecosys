---
id: OPS-08-s300-uiux-full-cis-admin-8-platform-reference
title: "S300 full UI/UX audit: AA-CIS admin, batch 8 (Platform: reference and developer)"
description: "Page-by-page audit of the seven reference and developer pages of the AA-CIS admin (Infra limits, Delivery, Product map, UI kit, API Docs, Data model, Docs)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin, batch 8: Platform — reference and developer pages (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://aa-cis.lumiguides.it.com`, 01/12/2026 about 09:00-09:40 (UTC+7), signed in as the Dev E2E CIS
  admin (built-in `admin`, read-only server side; e-mail code read from `inbound-admin/` under the MFA admin profile,
  never printed). Own state file in the scratchpad, so the shared `tools/uat/work/dryrun/.state-cis-admin.json` and the
  other lanes' states were not rotated. One headless browser at a time; `free -h` checked before each run (3.4-5.5 GiB
  available).
- **No writes.** The browser aborted every non-GET call to `/api/**` (only Sentry envelopes were caught). Not pressed:
  Refresh (Delivery, Product map: they ask the collector to rebuild), Reload (Data model, Docs, API Docs), Feedback
  answers. Error states were produced in the browser with `page.route` returning a fake 503 for `/api/admin/**`
  (nothing reached Dev).
- **Views captured:** 7 routes at 1440 light (plus a 250 ms loading frame), 390 light for all 7, 1440 dark for
  Delivery, Delivery › CIS, Product map › Graph and the Docs reader; Delivery tabs CIS / Merge queue / Git map; Product
  map tabs Features / Links / Journeys / Graph and the feature drawer; UI kit tabs DataTable / Gallery / Guide; API
  Docs with a group and an endpoint open and a search; Data model with a table selected and "Table +1"; Docs with a
  page open (README, CIS admin runbook), a search and the feedback view; the six data pages with the API failing.
  The admin scrolls `main`, so "tall" captures resize the viewport to the inner scroll height.
- **axe-core 4.x** with `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa` on 44 views:
  [cis-admin--8-platform-reference-and-developer.axe.json](cis-admin--8-platform-reference-and-developer.axe.json)
  (rule, impact, node count, one sample, timings). Key shots: `../shots/cis-admin/b8-*.webp`.
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (snapshot in the scratchpad, byte-identical to `git show` for the
  four platform pages), plus the root collector `tools/delivery/` (`master`).
- **Harness note:** on one phone run `/admin/data-model` and `/admin/docs` bounced to `/login` and the next page was
  signed in again; a re-run did not reproduce it. Most likely several lanes signing in the same E2E identity at once;
  not counted as a page finding.

Tags: **[AA-1199 Qn]** = already in the kit accessibility quick wins; **[AA-1200]** = planner search / issue ids in
Jobs / copy Q9-Q10; **[AA-1201]** = type and spacing tokens, lint, axe and Web Vitals in CI. Batch 1 and batch 7 of
this full audit (`cis-admin--1-entry-and-home.md`, `cis-admin--7-platform-people-operations-and-settings.md`) are
cited instead of repeated.

## axe summary (by rule and impact)

| Capture | Violations (all `serious`) |
|---|---|
| Every page and tab at 1440, light and dark | `color-contrast` 8 nodes (9 on Data model) = sidebar group titles 9.5 px `#6E7681` on `#1F2933` 3.21:1 **[AA-1199 Q4]**; `target-size` 1 node = the open "Platform" group toggle 208 × 22.3 px (batch 1 K-2, `_kit/core/NavGroup.tsx:66`) |
| **Delivery overview, 1440 light / dark / 390** | **+ `aria-hidden-focus` 37 nodes (new for this page):** the 12-week sparklines in each app card sit in `<span aria-hidden>` but Recharts renders a focusable surface (`platform/delivery/DeliveryPage.tsx:73`); 6 cards × 6 metrics + 1 = 37 invisible tab stops |
| Delivery › CIS tab | + `aria-hidden-focus` 4 nodes (the DORA trend charts, `platform/delivery/RangeCharts.tsx:181`, `:308`) |
| All other views (Infra, Product map 5 tabs + drawer, UI kit 4 tabs, API Docs 3 states, Data model 2 states, Docs 3 states, error states) | only the sidebar nodes above |
| All views at 390 | none except Delivery (37 / 4) — the sidebar is off-canvas |

Also on every page: tab title "AA-CIS" **[AA-1199 Q6]**; the Google Fonts CSP console error **[AA-1199 Q15]**; no
skip link (Tab goes search, EN, VI, theme, notifications, account, then the page) **[AA-1199 Q6]**. The search
inputs of Infra ("Filter limits") and Data model ("Search tables and columns") report no outline and no shadow on
focus: the kit's 1 px `--aa-accent-border` change (`_kit/core/FormControls.tsx:55`), already measured at 2.18:1 by
batch 7 **[AA-1199 Q5]**.

No horizontal page overflow on any capture at 390. No VND or other non-USD currency. No issue id in this batch's own
UI copy; the Docs reader shows them from the docs content (B8-1).

## Batch-wide findings (new evidence)

Fix once in the kit or a shared lib (ADR 0016), not per page.

### B8-1. The Docs reader shows internal issue ids and session codes to every staff role (high, S)

- b8-docs-reader-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-docs-reader-1440-light.webp`): the table of contents lists
  "Admin docs page allowlist (AA-898)"; the first paragraph ends "(S278, AA-1095; …". The captured text of the README
  view holds AA-898, AA-1095, AA-880, AA-887, AA-1020, AA-697, AA-889, AA-893 and S278, S241, S256, S257 (axe JSON,
  `docs-reader@1440-light`). `docs/README.md` alone has 132 issue ids; 364 of 461 Markdown files under `docs/`
  (journals, audits, sessions, Linear export and archive left out) contain at least one.
- The page is open to all 9 staff roles (`lib/rbac.ts:204`). The standing rule is "no issue ids in UI".
  `lib/issueIds.ts:20` `stripIssueIds()` already does this for API Docs (`api-docs/page.tsx:371`), Decisions,
  Reports and the AI gateway guide, but not for the Docs reader.
- Do: apply the same stripping once where the bundle is rendered (a `stripIssueIds` option on the kit
  `MarkdownView`, on by default in the admin; headings and TOC included), and keep the ids in "Source" on GitHub.
  Session codes (`S278`) are a wider question already raised by batch 2 for **[AA-1200]**; ADR / DM references are
  real document references and can stay, as links.

### B8-2. Reference pages hand-roll the same small parts (medium, M; extends [AA-1201])

| Local part | Copies (file:line) | Kit equivalent |
|---|---|---|
| `Code` chip | `api-docs/page.tsx:92`, `data-model/page.tsx:112`, `platform/catalogue/ProductMap.tsx:54` | none: add `InlineCode` |
| `SectionLabel` (11 px caps) | `api-docs/page.tsx:110`, `data-model/page.tsx:95`, `tenant-qa/review-log/page.tsx:350`, `tenant-qa/trace/page.tsx:656` | `Eyebrow` (`_kit/core/primitives.tsx:155`) |
| `Muted`, `Card`, `SmallBadge` | `api-docs:145`, `data-model:79,130,134`, `docs/page.tsx:108` | `Section`, `Badge size` |
| `linkStyle` / `Ext` link | 11 admin files, e.g. `platform/infra/InfraLimits.tsx:32`, `platform/delivery/DeliveryPage.tsx:48,57`, `ActivityTabs.tsx:37,48` | none: add `TextLink` (internal / external icon) |
| Page-language switch | `docs/page.tsx:140-163` (gold filled buttons) | `LangSwitch` (`_kit/core/LangSwitch.tsx:13`) |
| `StatusBadge` (same name as the kit one) | `platform/catalogue/ProductMap.tsx:59` | kit `StatusBadge` + a tone map |
| Search box with icon and clear | `api-docs/page.tsx:431-470`, `data-model/page.tsx:~650-670`, `docs/page.tsx:~515-545`; Infra uses a bare `Input` | none: add `SearchField` |
| Title icon | `title={<span …><Icon/>…}` in 18 places, 7 Platform pages; Infra, Delivery, Product map have one, UI kit, API Docs, Data model, Docs do not (shots `b8-*-1440-light`) | `PageHeader icon` prop |

Rendered font sizes in this batch at 1440 (axe JSON): Delivery uses 7 sizes (13, 12, 12.5, 11, 10, 15, 24 px),
Infra 5, Docs 5. The raw sizes per file: `data-model/page.tsx` 12 ×10, 13 ×5, 11 ×5, 15, 10; `api-docs/page.tsx` 12 ×9,
13 ×3, 14, 11; `RangeCharts.tsx` 10 ×4 … all **[AA-1201]**. The new kit parts above are the missing pieces that let
that codemod delete these copies instead of tokenising each one.

### B8-3. A selection you cannot link to (medium, S)

- Data model: selecting a table keeps the URL `/admin/data-model` (`data-model-url-after-select` in the axe JSON;
  state in `useState`, `data-model/page.tsx:540-545`). API Docs: open groups and endpoints are `useState`
  (`api-docs/page.tsx:376-377`), so "look at `POST /admin/tenants/{tenant_id}/provision`" cannot be sent as a link.
- The Docs reader already does it right (`?path=` plus `#doc-<heading>`, `docs/page.tsx:401-403`), and Delivery /
  Product map keep tabs and filters in the URL (`useUrlFilters`). Do: `?table=schema.name` and `?op=<operationId>`
  through the same `useUrlFilters`, with the selected row scrolled into view.

### B8-4. Long reference pages without in-page navigation (medium, M)

- Measured inner heights: Infra 5,625 px at 1440 and 12,778 px at 390; Delivery › CIS over 6,000 px (capture capped);
  Data model at 390 **24,290 px**, because the phone list has no height cap (`data-model/page.tsx:735`
  `maxHeight: isPhone ? "none" : …`) and renders up to 400 rows (`LIST_LIMIT`, `:66`); API Docs 75 closed groups.
- The Docs reader already has a scroll-spy table of contents (`docs/DocToc.tsx`). Do: promote it to a kit
  `PageToc` fed by `Section` ids, and use it on Infra (5 groups), Delivery app tabs and the UI kit. On phone, lists
  open search-first and show the first 50 rows with "Show more".

### B8-5. Error states: two shells and raw error codes (low, S)

- b8-error-states (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-error-states-1440-light.webp`): Infra, Delivery and Product map draw the
  kit `ErrorState` straight on the page background; API Docs, Data model and Docs draw it inside a white card. All six
  show the server code verbatim ("service_unavailable"). Infra reads "Could not load the infrastructure limits.:
  service_unavailable" — the message ends with a full stop (`platform/infra/messages.ts:31`) and the page appends
  `": "` (`InfraLimits.tsx:150`).
- Good: every page has an error state with Retry and a loading skeleton; Delivery says "not published" on 404.
- Do: `ErrorState` maps `ApiError` codes to a sentence ("The server is not answering. Try again in a minute.") with
  the code in a "Details" line, and always draws its own card, so pages stop choosing.

### B8-6. Decorative charts in the tab order (medium, S; extends [AA-1199 Q14])

The axe table above: 37 nodes on Delivery, the same defect Q14 cites on Overview (`overview/_status/Panels.tsx:100`).
Fixing the two call sites by hand leaves the next sparkline broken. Do: a kit `Sparkline` (Recharts with
`accessibilityLayer={false}`, wrapper `aria-hidden`, plus a visually hidden text summary such as "rising, last 14.8 a
week") used by Overview and Delivery, and a lint rule against a bare `LineChart` inside `aria-hidden`.

## Page by page

Scores 1-5 (5 best). H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean | axe serious nodes (1440 light) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `/admin/platform/infra` | 3 | 2 | 3 | 3 | 3 | 3 | 3 | 2 | 3 | 3 | **2.8** | 9 |
| `/admin/platform/delivery` | 3 | 2 | 2 | 3 | 3 | 4 | 2 | 3 | 3 | 3 | **2.8** | 46 (overview), 13 (CIS tab) |
| `/admin/platform/catalogue` | 3 | 3 | 3 | 3 | 3 | 4 | 3 | 3 | 2 | 3 | **3.0** | 9 |
| `/admin/platform/ui-kit` | 3 | 3 | 2 | 3 | 3 | 3 | 3 | 3 | 2 | 3 | **2.8** | 9 |
| `/admin/api-docs` | 3 | 2 | 2 | 3 | 3 | 3 | 3 | 3 | 2 | 2 | **2.6** | 9 |
| `/admin/data-model` | 3 | 3 | 2 | 3 | 3 | 4 | 3 | 2 | 3 | 2 | **2.8** | 10 |
| `/admin/docs` | 2 | 2 | 3 | 3 | 3 | 3 | 3 | 3 | 2 | 2 | **2.6** | 9 |

Batch mean **2.8**. Timings, DOMContentLoaded / network idle at 1440: Infra 0.4 / 3.4 s, Delivery 0.9 / 4.2 s,
Product map 0.8 / 4.0 s, UI kit 0.8 / 4.3 s, API Docs 0.6 / 4.3 s (schema still a skeleton after 5.5 s on the cold
first load, b8-api-docs-skeleton (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-api-docs-1440-light-skeleton.webp`); 2.8 s to content warm),
Data model 1.4 / 2.9 s, **Docs 4.6 / 8.7 s** on the first open (3.9 s later). Tab switches: Delivery Git map 9.5 s,
Product map Links 25.5 s to network idle (one sample, not re-measured).

### I. `/admin/platform/infra` — Infra limits (score 2.8)

Shots: top of the page (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-infra-1440-light-top.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-phone-390-light-infra-delivery-catalogue-apidocs.webp`) (first panel).

Top issues
1. **Two limits say "Not described yet"** with source "—" (`crm_edge_rate_count_only`,
   `crm_edge_rate_limit_per_5min_per_viewer`, WAF group, shot). The label catalogue lives in the CIS backend
   (`api/services/platform_infra.py`, `known` false at `:434`), so every new Terraform output ships unexplained until
   someone edits CIS. A guard is cheaper than the habit: the Infra docs run (or a CIS test against the published
   catalog) fails when `known` is false for any key.
2. **Process before values.** The first 330 px are "Where these values come from" (source page, commit, publish time
   and a 3-line "How to change a value") before any limit; the same "Why it is not a setting / Editable layer above
   it" pair then repeats in each of the 5 groups.
3. **52 rows, 5 tables, 5 "Columns" buttons, no jump list:** 5,625 px at 1440, 12,778 px at 390 (B8-4). Each group
   is a `DataTable` with `searchable={false}` (`InfraLimits.tsx:88-89`) plus a separate page filter.
4. Values print raw: "1000 requests / 5 min / IP", "10 GiB" next to "10737418240 bytes"; no thousands separator, two
   units for one value (shot, alarm group). Error copy ".:" (B8-5).

Redesign idea: **one limits table, read like a settings page.** Header with one line "Read-only. Changed by an
infrastructure pull request" and a "How to change" link (the provenance moves into an info popover). Below it a sticky
group chip row (WAF 13 · API throttles 15 · Lambda 3 · Budgets 9 · Alarms 12) that filters one `DataTable` with
columns Limit · Value (formatted once, unit as a label) · Group; the Terraform source and the "why not a setting"
text open in a row drawer. A "Not described" chip appears only when the count is above 0. Primary action: the link
to the editable layer above (Settings or Spend) at the top of the drawer.

### D. `/admin/platform/delivery` — Delivery (score 2.8)

Shots: overview (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-delivery-1440-light.webp`), dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-delivery-1440-dark.webp`),
CIS tab top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-delivery-cis-1440-light-top.webp`),
CI health (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-delivery-cis-ci-health-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-phone-390-light-datamodel-docs-delivery.webp`) (last panel).

Top issues
1. **CI failure rate rounds away the failures and still paints them red.** "Secret Scan 0 % (6)", "API contract 0 %
   (4)", "Visual 0 % (2)" in red (CI health (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-delivery-cis-ci-health-1440-light.webp`)):
   `fmtRatio` rounds to a whole percent (`lib/deliveryMetrics.ts:136-138`) and the cell turns `K.danger` for any
   failure (`DeliveryPage.tsx:280-282`). 6 of 1,621 is 0.4 %. The red rule is a hard-coded threshold while the DORA
   colours read `cis.delivery.*` settings (standing rule: every threshold editable). Do: one decimal below 1 %, and
   colour from a `cis.delivery.ci_failure_rate` setting.
2. **Workflow rows named after pull requests.** "PR #1179", "PR #1645", "PR #1570", "PR #1538", "PR #1467" appear as
   workflows beside "CI" and "Deploy Dev" (same shot). The collector groups runs by the run name
   (`tools/delivery/delivery_metrics.py:284` `r.get("name")`, grouped at `tools/delivery/delivery_engine.py:574`); a
   workflow with a dynamic `run-name` splits into one row per PR. Group by `aa.workflow.file` and show the name of
   its newest run.
3. **One tab strip for three kinds of thing.** A range picker styled as tabs sits on a second tab row that mixes
   views (Overview, Merge queue, Git map) and six apps; at 390 the row is clipped to "rview … Git map CIS E" with no
   scroll cue (phone shot) **[README M3]**. The app tab then stacks KPI tiles (7 tiles, "Main branch" alone on a
   second row, CIS tab top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-delivery-cis-1440-light-top.webp`)), flow, trend, a 40-row deploy
   table, the lead-time chart, CI health (40 rows), failed deploys and flaky jobs: over 6,000 px with no jump list.
4. 37 sparkline tab stops hidden from screen readers (B8-6).
5. Good and worth keeping: worst-first card sort, `n` under every value, "Dev numbers" badge, "How to read this page".

Redesign idea: **overview as one comparison table, app pages in three sections.** Overview = rows per app, columns
for the five DORA keys and CI p95 (value, `n`, kit `Sparkline`, colour from settings), a status chip for main; a row
click opens the app. The app page keeps the range picker in the header actions and splits into "Flow" (KPI row in
one line + flow + trend), "Deploys" (deploys, failed deploys and recovery) and "CI" (the five worst workflows by
failures and minutes, the rest behind "All workflows"), reachable from a `PageToc`. Merge queue and Git map become
links in a "Activity" menu instead of peers of the apps.

### P. `/admin/platform/catalogue` — Product map (score 3.0)

Shots: apps (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-catalogue-1440-light.webp`),
features (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-catalogue-features-1440-light.webp`),
graph (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-catalogue-graph-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-phone-390-light-infra-delivery-catalogue-apidocs.webp`) (third panel).

Top issues
1. **Role keys instead of role names.** "Who uses it" prints `customer_success, ai_ops, content_lead, tenant_qa`
   (`ProductMap.tsx:240-241`; the drawer the same as chips, `:181`), while Roles & permissions shows display names.
   Feature names carry pipeline stage codes "(A0)", "(A1)", "(A2)", "(A3)" from `features.yaml` (features shot).
2. **The graph is hard to read and does nothing.** The count "4" sits on the AA-CIS box edge, the Outside →
   TripPlanner edge runs under AA-CIS, two-way pairs are two near-parallel curves (graph shot); nodes are not links.
   "Links per pair" below lists only codes (`INT-010 INT-020 …`) with no names.
3. **Coverage gaps are invisible.** The UAT column shows 0 for live features (CIS-F003 Tour upload, F004 rewrite
   waves, F010 SEO research) in the same weight as 1 or 2; nothing flags them. The five KPI tiles (counts only) take
   120 px at 1440 and a full screen at 390, and leave an empty sixth slot.
4. Local `Code` and a local `StatusBadge` that shadows the kit name (B8-2).

Redesign idea: **open on Features with the gaps first.** Replace the KPI row by one line of gap chips ("3 live
features with no UAT scenario", "2 links without a kill switch", "1 feature needs a secret") that filter the table;
app as a left filter rail; role chips with display names from the role registry; the graph nodes click to filter
Links, labels sit on the edge midpoint with a white halo, two-way pairs drawn as one double-headed edge with "6 / 7";
link codes stay as secondary mono text after the link name.

### K. `/admin/platform/ui-kit` — UI kit (score 2.8)

Shots: primitives (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-ui-kit-1440-light.webp`), gallery (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-ui-kit-gallery-1440-light.webp`).

Top issues
1. **No foundations.** The page shows components only: no colour tokens with their contrast pairs, no type scale, no
   spacing or radius scale. The two biggest kit problems of this audit (gold as text **[AA-1199 Q3]**, 20 raw font
   sizes **[AA-1201]**) have no reference to point engineers to. Kit parts with no demo: `PageHeader`, `Breadcrumb`,
   `Spinner`, `TableSkeleton`, `TraceTimeline`, `LatencyStrip`, `LangSwitch` (0 uses in `KitGallery.tsx` and
   `SettingsKitTab.tsx`).
2. **The reference shows the inconsistencies as the norm**: "SAVE" and "EXPLORE" in caps beside "Cancel" and "Delete"
   in sentence case, a gold "DISABLED" button, a borderless "Start date" `DateField`, an unlabelled dark icon block in
   "Icon only" (gallery shot) **[AA-1199 Q11]**.
3. Scaffolding copy on a staff page: "react-query resolved: 8 demo rows (via app-wide QueryClientProvider)"
   (`_components/SettingsKitTab.messages.ts:15`), a "Toggle" button for the skeleton.
4. No usage guidance (Drawer vs Modal, when a `KpiTile`, when a `Section` without padding) and no anchor list across
   5 tabs.

Redesign idea: **a small design-system site inside the admin.** Left list grouped Foundations (colour, type,
spacing, radius, elevation, rendered from `tokens.css` with the pairs of `tokensContrast.test.mjs`), Inputs, Data
display, Feedback, Overlays, Layout; each entry: live example, props table, Do / Don't with one screenshot each, a11y
notes, and "used on N pages" from a build-time scan. The lint rules of AA-1201 link to the matching entry.

### A. `/admin/api-docs` — API Docs (score 2.6)

Shots: groups (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-api-docs-1440-light.webp`),
group and endpoint open (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-api-docs-open-1440-light.webp`),
cold-load skeleton (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-api-docs-1440-light-skeleton.webp`).

Top issues
1. **75 groups named by raw tag slugs**, alphabetical, all closed: "admin", "admin-a4", "admin-aa-content",
   "admin-claim-shadow" … for 709 endpoints. The tag is the only grouping (`api-docs/openapi.ts:92`), and "admin"
   alone holds 56 mixed endpoints (catalog, notifications, plans, tenants, tours).
2. **Summaries in internal shorthand**: "Set N4-N6 markets/channels/capacity for one tenant", "The tenant's monthly
   and annual quote (option B rules)", "Tenant 4-tab detail view", "End a tenant's pilot (clears the pilot marker; the
   Dev pilot slot is free again)" (open shot). These come from route docstrings; issue ids are already stripped there.
3. **What a caller needs is missing**: responses list only 200 and 422 (no 401 / 403 / 409), the required role or
   capability is not shown, the legacy `x-admin-secret` header shows as a parameter on admin routes (open shot). No
   link to one endpoint (B8-3).
4. Cold first load stayed a skeleton for over 5.5 s (skeleton shot), 2.8 s warm. Local `Code`, `SectionLabel`,
   `Muted` and a hand-built search label (B8-2).

Redesign idea: **a two-pane API reference.** Left: domains (Tenants, Catalogue, AI gateway, Jobs, Platform, Docs…)
from OpenAPI `tags[]` display names, each with its endpoints as `METHOD path` rows and method filter chips; right: the
endpoint (summary, required capability from the RBAC map, parameters, request and response schemas, every status
code, a copyable `curl` with a placeholder token), addressed by `?op=<operationId>`. Search stays global with counts.

### M. `/admin/data-model` — Data model (score 2.8)

Shots: table selected (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-data-model-detail-1440-light.webp`),
neighbours only (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-data-model-neighbours-1440-light.webp`),
390 drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-phone-390-light-datamodel-docs-delivery.webp`) (first panel).

Top issues
1. **"Neighbours only" keeps the search, so neighbours disappear.** With "job" typed and `acp_shared.content_piece`
   selected (2 referenced-by, 4 references), the list shows "2 of 585 tables" (neighbours shot): the filters are
   ANDed (`data-model/page.tsx:557-567`). The toggle label also switches from "Table +1" to "Neighbours only"
   (`messages.ts:69`), and the wider label shrinks the search box.
2. **The nav calls it a live ERD, the page has no diagram.** Neighbours are three columns of chips; the kit already
   has `_kit/MermaidDiagram.tsx`. No link to a selected table (B8-3).
3. **Phone**: the list is the page (24,290 px, B8-4), the drawer title is "Table" (`messages.ts:77`) while the name
   is the first line inside.
4. Copy: "1 table(s) added · 1 FK(s) added" (`messages.ts:13,16`; the shot) — use the plural helper; local `Card`,
   `SectionLabel`, `Code`, `Muted`, `SmallBadge` (`page.tsx:79-143`).
5. Good: the "Changed since the previous dump" block worked live (584 → 585 tables between 06:53 and 09:06, "1 table
   added · 1 FK added", "Show changed only"); PII and RLS facts on each row.

Redesign idea: **list | table | neighbourhood graph.** `?table=` in the URL; the centre pane shows columns (type,
null, keys, data tag, change) and the right pane draws the +1 graph (selected table in the middle, FKs as arrows,
other schemas tinted) where each node opens that table. "Neighbours only" becomes a chip on the list that clears the
search with a one-line notice. Phone: search first, 50 rows, the table as a full-screen sheet titled with its name.

### O. `/admin/docs` — Docs (score 2.6)

Shots: reader (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-docs-reader-1440-light.webp`),
runbook with VI copy (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-docs-runbook-1440-light.webp`),
search (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-docs-search-1440-light.webp`), dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-docs-reader-1440-dark.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b8-phone-390-light-datamodel-docs-delivery.webp`) (second and third panels).

Top issues
1. **The text starts at the fold.** The table of contents moves to a side column only when the reader is at least
   898 px wide (210 + 28 + 660, `lib/docsReader.ts:483-489`); at 1440 the reader is about 770 px (sidebar 236, page
   list 320, `docs/page.tsx:648`), so on the most common laptop width the TOC is always inline. Above the first
   sentence sit the header, meta, "Page history (10)" and a 13-entry TOC: body text starts at about y = 800 px
   (reader shot), and at 390 below two screens.
2. **Issue ids and session codes in the content** (B8-1), including the TOC.
3. **Two EN | VI switches on one screen** with different looks: the topbar UI language and the page-language
   buttons (`docs/page.tsx:140-163`, gold filled), which sit above the breadcrumb; the "Known issues" banner sits
   above the title (runbook shot). The order breadcrumb → title → meta → banner is the one people scan.
4. **Search lists language twins and boilerplate**: "runbook" returns "CRM runbook" and "Runbook CRM VI" as two hits,
   with the snippet "A Vietnamese version of this page is crm-runbook.vi.md" (search shot).
5. Engineering metadata for every role: the description "187 pages from AA-Ecosys@ef7d28c88763" (`messages.ts:28`),
   doc ids "GUIDE-12-cis-admin · How-to" under each list title (`DocsList.tsx:110`). IA: Docs is item 13 of the
   Platform group (`lib/adminIa.ts:164`); for the 8 non-admin roles that group holds only Docs (inventory
   observation 2). First open 4.6 s to DOMContentLoaded, 8.7 s to idle.

Redesign idea: **a reading mode like a docs site.** When a page is open the page list folds into a "Pages" rail
(button + `[` shortcut), the text sits in a centred column of about 72 characters with the TOC sticky on the right
from 1280 px; header = breadcrumb, title, one meta line (type · status · updated · read time · language switch built
on the kit `LangSwitch`), then the known-issues banner; history and Source / History / Edit links go into a "Page
info" popover. Search merges language twins into one hit with an EN / VI tag and uses the matched heading as the
snippet. Move "Docs" to a Help entry in the topbar (and the Home group) so every role finds it outside Platform; the
repo and commit stay in "Page info" for engineers.

## Suggested order for this batch

1. **B8-1 strip issue ids in the Docs reader** (one option on `MarkdownView`, on by default). S.
2. **Delivery data fixes**: CI failure rate with a decimal and a settings threshold; group workflows by file in the
   collector. S.
3. **Infra "Not described yet" guard** and the two missing labels. S.
4. **[AA-1199] additions**: Q14 becomes a kit `Sparkline` (B8-6, removes 41 serious nodes on Delivery). S.
5. **B8-3 URL state** for Data model and API Docs; Data model "Neighbours only" clears search. S.
6. **Kit parts of B8-2** (`InlineCode`, `TextLink`, `SearchField`, `PageHeader icon`, `PageToc`) and the
   `ErrorState` code map (B8-5), then delete the local copies in these seven pages. M, fits the AA-1201 codemod.
7. **Docs reading mode** and Help entry; **UI kit foundations** page. M.
8. **Page redesigns**: Delivery overview table, API Docs two-pane, Data model graph, Product map gaps-first. M each.
