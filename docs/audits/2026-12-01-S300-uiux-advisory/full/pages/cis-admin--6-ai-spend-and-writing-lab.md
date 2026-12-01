---
id: OPS-08-s300-uiux-full-cis-admin-6-ai-spend-writing-lab
title: "S300 full UI/UX audit: AA-CIS admin, batch 6 (AI & spend, Writing Lab)"
description: "Page-by-page audit of the eight AI & spend and Writing Lab pages of the AA-CIS admin (AI gateway, Spend, Usage explorer, Lab root and stages, Writing memory, Eval runs, Jev Decisions)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-advisory, OPS-08-s300-uiux-cis-admin]
---

# AA-CIS admin, batch 6: AI & spend and Writing Lab (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or changed on Dev.

## How the evidence was taken

- **Live** on `https://aa-cis.lumiguides.it.com`, 01/12/2026 09:05-09:25 (UTC+7), signed in as the Dev-only E2E
  owner (root ADR 0006a A10h: CIS `admin` with the owner marker, **not** read-only), reusing the lhand lane session
  (`.tmp-session/S300/lhand/owner.cjs`; code read from the mailbox under the MFA admin profile, never printed). The
  owner was needed because `/admin/decisions` is admin-only (`lib/rbac.ts:181`). One browser at a time; `free -h`
  showed 4.1-4.7 GB available before each launch.
- **No writes.** Only page loads, tab changes through `?tab=` and GET reads. No button that queues a job, saves a
  route or edits a cap was pressed (Route control "Review and save", Writing memory "Mine rules" / "Backfill" / "R0
  baseline", Budgets "Edit", Usage "Save view" were left alone). **One logged read:** opening sample `t9b-006` of eval
  run `w5-t9-r2` writes the Lab tenant-text access row by design (`lab/eval-runs/EvalRuns.tsx:15-16`); the hand-steps
  lane read the same run's 12 items this morning.
- **Not tested:** the ai_ops, content_lead, tenant_qa and finance views (code only: `lib/rbac.ts:175-199`), the
  Trace drawer and route-test calls (paid), the Writing memory drawers that act on rules.
- **Captures:** 41 routes and tabs at 1440 light, 12 key routes again at full height, 8 routes at 390 light, 3 at
  1440 dark (Usage, Eval runs, Lab gate) = 64 captures. axe-core 4.11.3 (default rule set, incl. best-practice) on
  every capture, plus a second run scoped to `<main>` after a 3 s settle on 7 pages to separate page defects from the
  sidebar. Compact results: [cis-admin--6-ai-spend-and-writing-lab.axe.json](cis-admin--6-ai-spend-and-writing-lab.axe.json).
  Key shots: `../shots/cis-admin/b6-*.webp` (15, all ≤ 300 KB).
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (`git archive` to the scratchpad; the local checkout is 21 commits
  behind). Paths below are relative to `apps/AA-CIS-App/frontend/`.
- **Builds on** the first pass ([../../audit/cis-admin.md](../../audit/cis-admin.md) #1-#20, which already covered
  AI gateway, Spend overview/bills and the Lab A1 page) and the README plan ([../../README.md](../../README.md) §5).
  Tags: **[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** issue ids in the UI and copy
  (Q9, Q10, planner search), **[AA-1201]** type/spacing tokens, lint, axe and Web Vitals in CI (M1, M15). README items
  not yet filed keep their number (M3, M4, M10, Q12, Q13, first pass #7, #12, #13, #19). Batch 2
  ([cis-admin--2-tenants.md](cis-admin--2-tenants.md)) found the same money and notice gaps; this batch adds evidence
  and does not repeat its text.

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page at 1440 (light and dark) | `color-contrast` serious, 9 nodes = sidebar group titles 9.5 px 3.21:1 **[AA-1199 Q4]** |
| AI gateway Budgets / Providers / Routing, Spend "AI & data" | + gold links `#DB9628` on white 2.49:1: 12 setting links in the Budgets table, "Usage on the Mapbox console", "Open the Apps board", the Decisions link **[AA-1199 Q3]**; Routing also `link-in-text-block` serious (gold link 2.46:1 against body text, no underline) **[AA-1199 Q3]** |
| AI gateway Routing | `color-contrast` serious 3 nodes (new): the shadow model chip, `#757D88` on `#F3F4F6` 3.78:1, caused by `opacity: 0.75` on the chip text (`admin/ai-gateway/RoutingTab.tsx:64`) |
| AI gateway Routing (while loading) | `aria-prohibited-attr` serious 1: a DataTable wrapper with `aria-label` and no role (kit, same class as batch 2 X-4, `_kit/core/DataTable.tsx:572,583`) |
| AI gateway Providers, Connections, Route control, Budgets (6), Batches, Trace (2); Writing memory Releases, Metrics | `empty-table-header` minor, 13 nodes in all (new): action columns declared `header: ""` in at least 10 places (`BatchesTab.tsx:204`, `RouteControlTab.tsx:300`, `ProviderCreditPanel.tsx:177`, `SpendControlsSection.tsx:140,186`, `TraceTab.tsx:143`, `ConnectionBudgetsSection.tsx:107`, `RouteAlertsCard.tsx:320`, `JevCreditPanel.tsx:188`, `lab/writing-memory/ReleasesTab.tsx:121`) |
| AI gateway Models & trials | `landmark-unique` moderate (new): every horizontally scrolling DataTable becomes `role="region"` with the same label "Scroll sideways to see every column" (`_kit/core/DataTable.tsx:678-679`) |
| Spend (all tabs but By app and Statement) | `select-name` critical: the Tenant select **[AA-1199 Q14]** |
| Jev Decisions (1440 and 390) | `label-title-only` serious (new): the window select is named only by `title` (`admin/decisions/page.tsx:427`) |
| Eval runs, one sample open | `scrollable-region-focusable` serious (new): the "Source the judge read" pane scrolls but cannot take keyboard focus |
| All pages at 390 | none beyond the gold nodes and the two select names above (the sidebar is off-canvas) |

No horizontal page overflow at 390. Every tab is titled "AA-CIS" **[AA-1199 Q6]**; the Google Fonts CSP error is on
every capture **[AA-1199 Q15]**. Rendered type: 7-10 distinct font sizes per page, the Lab, AI gateway and Spend
pages use 10.5-11.5 px steps (code: 190 `fontSize` literals in `admin/ai-gateway`, 177 in `admin/lab`, 99 in
`admin/spend`, nine distinct values from 10.5 to 18) **[AA-1201]**.

## Batch-wide findings (new evidence)

These repeat across the batch, so they are fixed once (kit or `lib/`), not per page (ADR 0016).

### X-1. Money shows 2, 3, 4, 5 or 6 decimals, sometimes in one column (high for a spend area, S)
- Calls: one Cost column prints `$0.0000` for LLM rows and `$0.00` for Jev and geocoder rows
  (b6-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-02-ai-gateway-calls-1440-light.webp`)). Spend "AI & data": `$30.9508`, `$0.000260`
  per 1K tokens, `$0.0002` (b6-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-05-spend-ai-data-1440-light.webp`)). Usage: Cost KPI
  `$2.103`, ledger `$11.187`, `$0.4645` (b6-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-06-usage-1440-dark.webp`)). Providers:
  `$0.0000` beside `$0.00` in the same card (b6-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-01-ai-gateway-providers-1440-light.webp`)).
- Code: seven local formatters with their own precision: `admin/ai-gateway/ShadowReport.tsx:25` (5 dp),
  `RoutingTab.tsx:314` (5 dp), `ConnectionsPanel.tsx:370` (6 dp), `CatalogTable.tsx:38` (2 dp),
  `admin/spend/page.tsx:188-191` (4 or 6 dp, plus `fmtUsd2`), `admin/spend/costOpsUi.tsx:44`,
  `admin/lab/WritingLabStage.tsx:67` (2 or 4 dp). The kit `Money` (`_kit/core/Money.tsx`, "1,845.00 USD" style) is
  used 3 times in this batch and `lib/numberFormat.ts fmtUsd` 42 times, so two visual formats coexist.
- Batch 2 X-2 reported "five money formats"; this batch adds the precision problem. Do: one kit rule, e.g. totals and
  budgets in cents, unit prices (per call, per 1K tokens) with a fixed 4 significant digits and a "per …" suffix, and
  `<$0.01` instead of `$0.0000`; a `precision` prop on `Money`, the local helpers deleted, an `eslint-kit`
  `no-raw-money` rule for template literals with `$${`. USD only stays (no other currency was seen).

### X-2. Internal labels the standing rules exclude (high, S-M; partly extends [AA-1200 Q9])
- **Account labels instead of AWS account ids** (rule: admin shows account ids, never acc1/acc2/acc3): Usage
  "Ledger and provider invoices" Account column prints `acc3`, `acc2`, `acc1`
  (b6-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-06-usage-1440-dark.webp`); `admin/usage/UsageExplorer.tsx:430-431` renders
  `row.original.account` raw, while Spend runs ids through `names.short()`); Providers shows `acc2-usw2` as a
  connection key (b6-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-01-ai-gateway-providers-1440-light.webp`)); the Guide tab names
  "acc3 Bedrock (main chat account)", `gpt-6-luna@acc1` (12 text nodes, `extra.json` in the lane scratch).
- **Issue ids through stage names**: `adhoc_aa1200` is the top row of Calls (b6-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-02-ai-gateway-calls-1440-light.webp`));
  Usage grouped by model × stage and Spend's stage list show `adhoc_aa1051`, `adhoc_aa900`, `adhoc_aa1048`; a judge
  prompt version reads `aa1048-two-step-v7` on the eval sample (b6-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-11-eval-item-1440-light.webp`));
  a Dev tenant slug `aa1037-ledger-lane` heads the Spend tenant table. Root cause for the stages: the workspace rule
  that ad-hoc scripts log `stage="adhoc_<issue>"` (root `.claude/CLAUDE.md`, "Script gọi LLM chạy tay"), so every new
  script adds one. The first-pass id check only looks for `AA-\d+`; these are lower case with no dash.
  **[AA-1200 Q9, extend the scope]**: display stage codes through one label map that renders `adhoc_aa\d+` as
  "Ad-hoc script" (id in the tooltip for staff who need it), and widen the check to `\baa[-_]?\d{3,4}\b`.
- **Session, ADR and migration codes**: the AI gateway Guide tab renders the engineering page
  `docs/architecture/ai-gateway.md` (`admin/ai-gateway/GuideTab.tsx:5`) with "as built on 2026-11-01 (S263),
  refreshed … (S265) … (S270 …, CIS 376)", PR "#1332", schema names and migration numbers, 18,235 px tall
  (b6-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-03-ai-gateway-guide-1440-light.webp`)); Writing memory "Next automatic run: off …
  (ADR 0020 W0)" (b6-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-08-writing-memory-1440-light.webp`)).
- **Raw snake_case codes as primary text** (first pass #19, new counts): 71 distinct codes on Budgets (setting keys
  are shown under their labels, which is fine, but enum values `hard_stop`, `alert` are the values), 42 on Route
  control, 24 on Calls, 78 on Usage by model × stage, 20 on Models; Lab gate reasons "golden_set, model_route,
  prompt_version_mismatch" (b6-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-07-lab-a1-gate-1440-light.webp`)); Writing memory job line
  `writing_memory_r0:`, `writing_signal_fact_filter:`. `admin/lab/messages.ts:1-2` states the policy "codes … are
  shown as sent". Do: a `lib/codeLabels.ts` map (stage, writer, run kind, job kind, enum values) with human text
  first and the code in secondary mono, shared by every page here.

### X-3. Three or four layers of switching per page (medium, M; extends first pass #7 / README M3, not filed)
- AI gateway: 9 tabs + 4 Provider views; Spend: 6 tabs + 3 views (LLM / DataForSEO / Jev) + "Group by" chips, with
  the tenant and account filters *above* the tabs; Lab stage: 4 stage tabs + 7 sub-tabs; Writing memory: 7 tabs, then
  in Claim labels 2 sub-tabs + a 3-way segment + 4 chips (b6-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-09-writing-memory-claims-1440-light.webp`)).
- The same facts live in several places: Jev spend and credit on AI gateway › Providers (Decisions card and Jev
  credit view), Spend › AI & data › Jev, and Jev Decisions; Releases and Metrics on each Lab stage and again in
  Writing memory; TripPlanner caps on Spend › AI & data and AI gateway › Budgets / App profiles.
- At 390 every one of these tab rows is clipped with no scroll hint ("AWS bill | B…", "T9 so…", "Pr…",
  b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`)). Do: kit `Tabs` overflow menu (README M3),
  and per page the merges proposed below (each fact has one home; the others link to it).

### X-4. Kit gaps this batch works around (medium, S)
- Empty header text for action columns (axe table above): kit DataTable should render a visually hidden "Actions"
  (or the column id) when `header` is empty, or offer `actionsColumn()`; 13 axe nodes go away at once.
- Duplicate region labels (`DataTable.tsx:678-679`): label the scroll region with the table's title or `tableId`.
- No kit notice component (batch 2 X-4): here the low DataForSEO balance banner (`admin/spend/page.tsx:887-899`), the
  logged-read note (`admin/lab/writing-memory/WritingMemory.tsx:560-566`), claim-label notes
  (`ClaimLabelsTab.tsx:100,193`) are hand-styled tinted boxes.
- Blank screen while the route mounts: all six route files use `<Suspense fallback={null}>` (`ai-gateway/page.tsx:10`,
  `spend/page.tsx:571`, `usage/page.tsx:10`, `lab/[stage]/page.tsx:13`, `lab/writing-memory/page.tsx:12`,
  `lab/eval-runs/page.tsx:12`) **[AA-1199 Q8: kit `RouteLoading`]**.
- One-off KPI tile: Jev Decisions draws its own `Kpi` (11 px uppercase label, 26 px value,
  `admin/decisions/page.tsx:110-117`) next to kit `KpiTile` on every other page of the batch; compare
  b6-12 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-12-decisions-1440-light.webp`) with b6-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-14-usage-1440-light.webp`).

### X-5. Phone length (medium, M; README M4)
- Scroll height at 390: Writing memory 13,700 px, AI gateway 9,270, Eval runs 6,828, Usage 6,723, Spend 5,225. At
  1440: Guide tab 18,235, Route control 10,681, one eval sample 9,904. First screens at 390
  (b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`)): Spend spends it on date inputs and nine
  account chips, Writing memory on five action buttons in three rows, AI gateway on the description and three KPI
  tiles; no page shows its main table above the fold.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency. "–" = not applicable (mean over
the rest).

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/admin/ai-gateway` | 3 | 2 | 2 | 3 | 3 | 4 | 2 | 2 | 2 | 3 | **2.6** |
| `/admin/spend` | 2 | 2 | 2 | 2 | 3 | 3 | 2 | 2 | 2 | 2 | **2.2** |
| `/admin/usage` | 4 | 3 | 4 | 3 | 3 | 3 | 4 | 3 | 2 | 4 | **3.3** |
| `/admin/lab` (root) | 3 | 3 | 2 | – | – | 2 | 3 | 3 | 2 | 4 | **2.8** |
| `/admin/lab/[stage]` | 2 | 3 | 2 | – | 3 | 4 | 3 | 2 | 2 | 4 | **2.8** |
| `/admin/lab/writing-memory` | 2 | 2 | 2 | 3 | 3 | 3 | 3 | 2 | 2 | 3 | **2.5** |
| `/admin/lab/eval-runs` | 3 | 3 | 3 | 2 | 4 | 4 | 3 | 3 | 2 | 4 | **3.1** |
| `/admin/decisions` | 3 | 3 | 2 | 2 | 3 | 2 | 3 | 3 | 3 | 2 | **2.6** |

### G. `/admin/ai-gateway` — AI gateway (score 2.6)

Shots: b6-01 providers (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-01-ai-gateway-providers-1440-light.webp`),
b6-02 calls (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-02-ai-gateway-calls-1440-light.webp`),
b6-03 guide (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-03-ai-gateway-guide-1440-light.webp`),
b6-04 route control (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-04-ai-gateway-route-control-1440-light.webp`), phone in
b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`). axe: see table (gold links, shadow chip,
empty headers, landmark-unique). First pass covered: 9 tabs + sub-tabs and double breadcrumb (#7, #12), the long
"STOPS THE APP'S AI…" pill (#8), the read-only note (strength).

Top issues (new):
1. **The Providers overview does not answer "what needs me".** The "Need a look 2 of 13 providers" tile is not a
   link and the two rows are not marked; the reader scans eight connection rows whose Errors/Latency cell stacks
   6-8 lines ("24 h 12 calls · 8.3 % errors p50 902 ms · p95 1.9 s 7 d 49 calls …") and finds the red "Circuit open"
   on OpenAI by eye (b6-01 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-01-ai-gateway-providers-1440-light.webp`)). The overview is
   4,250 px at 1440 with six sections (App profiles, LLM connections, Jobs an account block stopped, Decisions,
   Data providers, Guards).
2. **Guide tab = the engineering "as built" document** (X-2): session and migration codes, schema names, account
   labels, "State on Dev (2026-11-05, S269)", 6,068 words, a card titled "How to read this page" whose only content is
   a collapsed disclosure with the same title (b6-03 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-03-ai-gateway-guide-1440-light.webp`);
   `GuideTab.tsx:5-13`). Staff guidance and the architecture reference are two audiences.
3. **Calls is a raw log, not a view** (medium): 100 rows of which about 60 are identical Jev `a3_question_scope /
   typesafe / SKIPPED / $0.00` lines; the Latency column is cut at the right edge at 1440 (needs sideways scroll);
   mixed `$0.0000`/`$0.00` (X-1); `adhoc_aa1200` (X-2) (b6-02 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-02-ai-gateway-calls-1440-light.webp`)).
   The first load took 22.8 s to network idle once (API answered a direct call in 1.0-1.7 s later; not reproduced
   on the second pass).
4. **Route control is a 10,681 px form with its save bar near the top** (medium): "Discard changes / REVIEW AND SAVE"
   sit under the presets (b6-04 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-04-ai-gateway-route-control-1440-light.webp`)); the 38 chain
   editors follow below, so after editing a chain the save is two screens up. The order-mode help ends with the code
   `model_first`.
5. **Routing, Route control and Trace overlap**: Routing shows LLM availability and a read-only chain per stage,
   Route control edits the same chains, Trace shows how they behaved; three tabs for one object (a stage's route).
6. Small: the shadow chip at `opacity: 0.75` fails contrast (`RoutingTab.tsx:64`); empty action headers and
   duplicate region labels (X-4); `page.tsx:3` comment says "Admin only" while `lib/rbac.ts:175` opens it to admin,
   ai_ops and finance (comment drift only).

Redesign idea: **"Is AI working, and what does it cost today" first.** Header: title, period, Refresh. One status
strip: providers answering n/m, open circuits, today's spend vs the day cap, month vs the month budget (bullet bars),
each a link. Below it a "Needs a look" list (only non-OK rows: what, since when, one action: open the connection
drawer, re-queue refused jobs). Tabs cut to five: **Overview** (status strip, needs-a-look, then one compact provider
table: Status, Today, Month vs budget bar, error rate 24 h, p95; the multi-line detail moves to a row drawer),
**Routes** (one row per stage with its chain; editing opens a drawer with preview and a sticky save bar; the row's
last 24 h behaviour from Trace sits in the same drawer), **Models**, **Budgets**, **Calls** (grouped by stage +
outcome with a count, expand for rows; Batches as a filter). The staff guide becomes a short GuidePanel; the
"as built" page stays in `/admin/docs` with a link.

### S. `/admin/spend` — Spend (score 2.2)

Shots: b6-05 AI & data (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-05-spend-ai-data-1440-light.webp`), phone in
b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`); first pass shots 02, 03 (bills). axe: Tenant
select `select-name` critical **[AA-1199 Q14]**, gold link. First pass covered: monthly bills (#6, README M10),
native date inputs `mm/dd/yyyy` (#9, Q12), "WITHIN BUDGET" wrapping (#8).

Top issues (new):
1. **Filters sit above the tabs and mix two kinds of thing** (high, S). The Account filter is nine buttons that mix
   AWS account ids, vendors and codes: `<llm-fallback-account-id>`, `<llm-serving-account-id>`, `005097885195`, `OpenAI`, `Anthropic API`,
   `Jev`, `Retired account`, `legacy` (b6-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-05-spend-ai-data-1440-light.webp`);
   `admin/spend/page.tsx:852-878`, primary/secondary `Button`s instead of kit `ChipButton`/`FilterBar`, the Select
   restyled inline with `fontSize: 12.5, padding: "5px 8px", borderRadius: 7`). It applies to "every tab but By app",
   so it appears and disappears as the user switches tabs.
2. **"AI & data spend" opens with TripPlanner's caps**, not with spend: the first 420 px are the TripPlanner cap card
   and two status pills; the LLM cost KPIs start at y ≈ 1,000 (b6-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-05-spend-ai-data-1440-light.webp`);
   `page.tsx:903-911`). The caps are a Budgets concern and are already on AI gateway › Budgets and App profiles.
3. **The same breakdown twice**: the "Spend by tenant" table (tenant × 8 account columns, sideways scroll at 1440)
   is followed by a "Group by Tenant → Account → Model" tree with the same numbers (b6-05 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-05-spend-ai-data-1440-light.webp`)).
4. **Header differs from its siblings**: no in-page breadcrumb (`page.tsx:831`, AI gateway and Usage have one), date
   presets + two native date inputs + "Apply" in the action slot; at 390 they fill the first screen.
5. **Overview forecast on day 1**: "0 of 31 days complete" and Month to date `$0.00` beside month-end forecasts of
   `$5.89`, `$3.08` (the November 7-day mean × 31) with no "based on last month" cue (shot `spend--1440-light` in the
   lane scratch, first table).
6. Copy: raw stage codes (`tp_compose`, `tp_search_embed`), tenant slugs as names (`aa_internal`, `aa1037-ledger-lane`),
   `legacy` (X-2); money precision (X-1).

Redesign idea: **"Where the money goes this month."** Header: title, one kit DateRange (presets + custom) and the
breadcrumb like its siblings. Tabs directly under the header: Overview, AI & data, AWS (bills + statement merged),
By app. Under the tabs a kit FilterBar (Tenant, Provider, AWS account as separate selects; active filters as chips
with "Clear"). Overview: three KPI tiles (month to date, forecast vs total budget with a "from the last 7 days" note
until 7 days are complete, largest change vs last month), then one provider table with a budget bar per row. AI &
data: one expandable table Provider → Account → Tenant → Model (the tree), no second flat table; the TripPlanner caps
move to AI gateway › Budgets with a link here.

### U. `/admin/usage` — Usage explorer (score 3.3, not in the first pass)

Shots: b6-14 light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-14-usage-1440-light.webp`), b6-06 dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-06-usage-1440-dark.webp`),
phone in b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`). axe: sidebar only.

Strengths to keep: every control in the URL (`useUrlFilters`), saved views stored server side per user (the market
pattern the README asks for, §3.1), active filters as chips with "Clear all", a bar or cell drills into Calls, CSV,
read-only sessions see views but cannot save (`WriteOnly`). Dark mode reads well.

Top issues (new):
1. **Account labels `acc1`/`acc2`/`acc3`** in the ledger table (X-2; `UsageExplorer.tsx:430-431`).
2. **Units mixed inside one tile**: "Latency avg / p95 5007 ms / 15.2 s" (no thousands separator, ms then s;
   `lib/usageExplorer.ts:255-258` switches to seconds at 10 s); "Tokens in / out 6,350,450 / 1,121,705" wraps to two
   lines; Cost `$2.103` (X-1) (b6-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-14-usage-1440-light.webp`)).
3. **Chart axis**: the first bar (24 Nov) has no label and the last reads "2026-12-01-2026-12-01 10:00"; dates are ISO
   while the rest of the admin writes "1 Dec 2026" (b6-14 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-14-usage-1440-light.webp`);
   `UsageExplorer.tsx:332`).
4. **Rows without meaning**: Breakdown shows `(none)` (24 requests, $0.0035) and `unknown` (14 requests, 100 % error
   rate) with no explanation; by model × stage gives 173 rows and 78 stage codes (X-2). The table needs sideways scroll
   at 1440 (Error rate cut, b6-06 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-06-usage-1440-dark.webp`)).
5. **Saved views sit alone above the filters** (a row of their own, right-aligned) instead of at the start of the
   FilterBar where a "view" belongs; Error rate 6.3 % turns red above a **hard-coded 5 %** (`UsageExplorer.tsx:303-304`, `error_rate > 0.05`), which breaks the "every threshold editable in admin settings" rule and is not shown to the reader.
6. States: the "not set up" message is chosen by matching the string "372" in the error text
   (`UsageExplorer.tsx:207`), and CRM read failures print the raw reason (`messages.ts:67`
   `CRM: could not be read (${why})`). No `EmptyState` is imported; an empty query shows only the table's empty title.

Redesign idea: **keep the page, tighten it into an analytics view.** One FilterBar row: Saved view ▾ (first), Period,
Group by, Then by, Filters (n), with "Save view" at its end. KPI tiles with one unit each (Requests, Tokens with an
in/out split bar, Cost in cents, p95 latency in seconds with avg as the hint, Error rate with the alert threshold from
settings as a marker). Chart with every bucket on the axis (zero-filled) in the admin date format. Breakdown with
human labels (code map, account ids), `(none)` and `unknown` explained in a tooltip, column priority so it fits 1440
without sideways scroll.

### L. `/admin/lab` — Writing Lab root (score 2.8)

Shot: lane scratch `lab--1440-light.png` (identical to b6-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-07-lab-a1-gate-1440-light.webp`)).
First pass covered: "A1 · master rewrite (S1)" as the h1 (#19).

Top issues (new):
1. **The nav item "Stages" lands on one stage**: `/admin/lab` redirects to A1 (`lab/page.tsx:7`), the Topbar says
   "Writing Lab / Stages", the in-page breadcrumb "Writing Lab / A1 · master rewrite (S1)" (two crumbs that disagree;
   first pass #12). There is no place that shows the four writers side by side, although all four show the same gate
   state today ("The live release must be checked again"; Lab gate captures for a1-s1, t2-rewrite, t9-blog, t9-social).
2. **Unknown stage says "could not be loaded"**: `/admin/lab/nope` renders the EmptyState titled `loadError` ("The
   Writing Lab could not be loaded.") with a button to A1 (`WritingLabStage.tsx:115`); the right message is "No
   stage called 'nope'".
3. The Lab's three pages (Stages, Writing memory, Eval runs) and Jev Decisions share a nav group but not a shared
   header or cross-links beyond "Open Writing memory".

Redesign idea: **a Lab overview instead of the redirect.** Four stage cards in pipeline order (A1, T2, T9 articles,
T9 social), each with: gate state as one short phrase + tone, live release and its age, newest evaluation verdict,
open signals/claims to review, and one next action ("Re-check the live release" → Writing memory › Releases with the
writer pre-filtered). Nav label "Overview"; the stage pages stay one click away.

### LS. `/admin/lab/[stage]` — one Lab stage (score 2.8)

Shots: b6-07 gate (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-07-lab-a1-gate-1440-light.webp`), dark `lab-a1-gate--1440-dark` in the lane
scratch, phone in b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`). Checked live: a1-s1 (all 7
tabs), t2-rewrite, t9-blog, t9-social. First pass covered: the long gate pill (#8).

Top issues (new):
1. **The gate says what is wrong but not what to do.** State "must be checked again", reasons as codes
   (`golden_set, model_route, prompt_version_mismatch`), then six KPI tiles and two release cards; no button or link
   to the re-check (b6-07 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-07-lab-a1-gate-1440-light.webp`)). The page is read-only by design,
   which makes the hand-off link the primary action.
2. **Duplicate content**: "Live release" and "Newest release" are the same release 0 with identical fields; "Releases
   by status" is a one-row table with a Columns picker (README Q13); "Live release evaluation: baseline" and
   "Newest evaluation, any release: informative" use run vocabulary without a legend.
3. **Two tab rows, 4 × 7** (X-3): the stage segment and seven underline tabs; Releases and Metrics duplicate the
   Writing memory tabs of the same name; both rows clip at 390.
4. **Samples**: "Newest 50 items" with a search box that only searches those 50 (`lab-a1-samples` capture: 77 samples
   in the set); four 260 px KPI tiles for 77 / 51 / 21 / 5 (a split bar would do).
5. Copy: "Not available yet: the tables of this part are not applied on this environment." (`lab/messages.ts:31`)
   is deployment language; raw `content_class` / `train_kind` codes in the release facts (`WritingLabStage.tsx:160-161`).

Redesign idea: **a gate checklist with one next step.** Header: stage name in words ("Master rewrite", code A1 as a
secondary tag), stage switcher as a select or the kit Tabs overflow. Body: a three-step checklist (Release approved ✓,
Writing memory on ✓, Live release re-checked ✗ "inputs changed: golden set, model route, prompt version") with the
failing step's button ("Re-check in Writing memory"). Below: Samples (one split bar + table with server search),
Labels, Experiments, Prompts. Releases and Metrics become links to Writing memory filtered by this writer.

### W. `/admin/lab/writing-memory` — Writing memory (score 2.5)

Shots: b6-08 signals (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-08-writing-memory-1440-light.webp`),
b6-09 claim labels (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-09-writing-memory-claims-1440-light.webp`), phone in
b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`). axe: sidebar; `empty-table-header` on Releases
and Metrics. Checked live: all 7 tabs.

Top issues (new):
1. **Six header actions in three looks** (high, S): Refresh (ghost), "Backfill (dry run)" (ghost), "BACKFILL SIGNALS"
   and "RUN FACT FILTER" (secondary, upper case), "R0 baseline" (ghost), "MINE RULES" (primary)
   (`WritingMemory.tsx:544-557`; button case per size is first pass #13). They queue jobs, one of them paid; at 390
   they take three rows before any content.
2. **Status line of raw job kinds** under the KPIs: `writing_memory_r0: SUCCEEDED 25 Nov 2026, 12:43
   writing_signal_fact_filter: SUCCEEDED …` (`WritingMemory.tsx:574-580`). Tenants appear as "TENANT 9149D3C6" (an id
   hash in an upper-case pill that wraps to two lines) rather than the tenant name (b6-08 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-08-writing-memory-1440-light.webp`)).
3. **Claim labels has four layers of controls and a bare empty state**: Review queue / Label sets, two selects, To
   review / Answered / All, four proposal chips, then "Nothing to review under these filters." as plain text, while
   "891 of 891 answered" is the real news (b6-09 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-09-writing-memory-claims-1440-light.webp`)).
   Use kit `EmptyState` with the done state ("Queue empty: all 891 sentences labelled") and the next step.
4. **The cap is shown, not linked**: "cap $25.00 · $1.00 / run" reads the setting `cis.writing_memory.month_cap_usd`
   (`api/migrations/407_platform_settings_registry.sql:389`), but the tile has no link to change it, while Budgets on
   AI gateway links every cap to its setting. "Next automatic run: off … (ADR 0020 W0)" (X-2).
5. **Length**: 2,885 words on Signals, 13,700 px at 390; the logged-read note for ai_ops is a hand-styled amber box
   (`WritingMemory.tsx:560-566`, X-4).

Redesign idea: **a work queue first, tools second.** Header: title, Refresh, one primary "Mine rules…" (opens the
cost confirm it already has) and a "More actions" menu (Backfill, Backfill dry run, Fact filter, R0 baseline) showing
each job's last run. KPI row with links (signals needing pass/fail, candidates to review, claims to label, spend vs
cap → setting). Tabs regrouped by job: **To review** (grey signals + claim labels, with counts), **Rules** (candidates
+ releases), Exemplars, Metrics. The guide moves into the kit GuidePanel side sheet. Tenant name (with id on hover)
everywhere.

### E. `/admin/lab/eval-runs` — Eval runs (score 3.1)

Shots: b6-10 runs (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-10-eval-runs-1440-light.webp`),
b6-11 one sample (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-11-eval-item-1440-light.webp`),
b6-15 look up (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-15-eval-lookup-1440-light.webp`); dark `eval-runs--1440-dark` in the lane
scratch; phone in b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`). Real record: run `w5-t9-r2`
(`3e79e8d8…`), sample `t9b-006`.

Strengths to keep: the run → sample drill keeps `?run=` and `?item=` in the URL; the run page puts candidate and
control verdicts side by side per sample; the sample view shows the source the judge read next to the output, flagged
claims highlighted, Markdown export.

Top issues (new):
1. **Candidate and control are stacked, not compared**: on a sample, "candidate · regenerate" is beside the source,
   "control · rejudge" starts below it after ~2,000 px; the page is 9,904 px. The output carries inline citation
   tokens `[R:9ff1c9baf0759943]` after most sentences (b6-11 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-11-eval-item-1440-light.webp`)).
   The source pane scrolls but is not focusable (axe `scrollable-region-focusable`).
2. **Filter row misaligned**: the Pre-registration label sits higher than Writer / Run kind because of its hint, and
   the "Show" button is a small pill beside a 40 px input (b6-10 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-10-eval-runs-1440-light.webp`));
   same on Look up (b6-15 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-15-eval-lookup-1440-light.webp`)), whose fields take raw UUIDs
   ("Object id", "Tour id") although the command palette can already find tours by name.
3. **The run view keeps the list's h1**: h1 stays "Eval runs" and the breadcrumb "Writing Lab / Eval runs"; the run
   name "Run w5-t9-r2" is a section title, the UUID is printed under it (lane capture `eval-run--1440-light-tall`).
4. **No agreement signal**: the samples table shows Golden label, Candidate, Control as three pills; whether the
   candidate matched the golden label (the question the page exists for) has to be worked out per row.
5. Copy: run kinds and writers as codes (`r2`, `baseline_import`, `t9_blog`); one pre-registration id reads
   `w5-null-t9-blog-v7-g150` (a `null` from the run that created it, data not UI); judge version `aa1048-two-step-v7`
   (X-2).

Redesign idea: **a review workspace.** Runs list: name, writer (label), kind (label), pass share as a bar with the
delta to control, cost vs cap, verdict. Run page: h1 = run name, breadcrumb includes it, a summary sentence ("Candidate
passed 5 of 12, control 1 of 12; 19 flagged claims vs 60"), samples table with a "matches golden label" column and
filters (disagreements first). Sample page: three columns (Source | Candidate | Control) with linked scroll and the
same claim highlights, citation tokens behind a "Show sources" toggle, j/k to step between samples. Look up accepts a
tour name or id through the shared search.

### J. `/admin/decisions` — Jev Decisions (score 2.6)

Shot: b6-12 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-12-decisions-1440-light.webp`); phone in
b6-13 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`). axe: `label-title-only` serious (window select).

Top issues (new):
1. **Not built like its siblings** (medium, S): own `Kpi` tile (X-4), raw `fetch` in `useEffect`
   (`decisions/page.tsx:356-371`) instead of the react-query `apiGet` the other pages use, errors as a red text
   `Section` and a full-page `LoadingScreen` (`:450-451`) instead of `ErrorState` with Retry and skeletons, no
   `EmptyState` (0 in the file).
2. **No URL state**: the tab is `useState("overview")` (`:332`) and filters are local; `/admin/decisions?tab=questions`
   opens Overview (captures `decisions` and `decisions-questions` are identical, 289 words each). Every other page in
   the batch deep-links its tabs.
3. **The chart hides empty days**: "Verdicts per day, by zone" over the last 7 days draws two bars (30 Nov, 1 Dec)
   stretched across the width (`:480`, no zero fill), so a quiet week looks like two busy days
   (b6-12 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-12-decisions-1440-light.webp`)).
4. **The headline is missing**: 68 % of verdicts are "Grey" (no decision) and 16 % skipped; the page shows six equal
   KPI tiles and leaves that conclusion to the zone bar. "0 % — fail-open" is jargon without a tooltip.
5. **IA**: an admin-only page about a paid provider sits in the Writing Lab group (`lib/adminIa.ts`, Writing Lab
   items), while Jev's spend, credit and switch are on AI gateway › Providers and Spend › AI & data › Jev (X-3).

Redesign idea: **Jev as one provider page inside AI & spend.** Move it to AI & spend (or as the Jev row's detail on AI
gateway). Header with the period in a labelled FilterBar (URL state). One sentence on top ("Jev answered 158 questions
in 7 days; 68 % came back grey and changed nothing; 26 verdicts changed a stage"), then KpiTiles (calls, cost,
acted-on rate, grey rate with a target from settings, errors, latency), the zone bar and a zero-filled daily chart.
Questions and Verdicts tabs as kit DataTables with FilterBar; spend and credit link to Spend instead of repeating them.

## Suggested order for this batch

1. **Kit, once** (S): DataTable empty-header text and unique region labels (X-4), `Money` precision rule + delete the
   seven local formatters (X-1), `lib/codeLabels.ts` with account ids and the `adhoc_aaNNNN` rule (X-2, with
   **[AA-1200]** widening its id check), kit `Callout` (batch 2 X-4). `RouteLoading` rides on **[AA-1199 Q8]**.
2. **Small page fixes** (S each): Usage account ids + unit-consistent tiles + chart axis + the 5 % error-rate
   threshold moved to a setting; Decisions URL state, kit
   states, `aria-label` on the window select; Routing shadow chip contrast; eval source pane `tabIndex=0`; Lab unknown
   stage message; Writing memory actions menu and tenant names.
3. **Page reorders** (M): Spend filters under the tabs as a FilterBar and TripPlanner caps moved to Budgets; AI gateway
   Overview "needs a look" strip and compact provider table; Guide tab split from the "as built" doc.
4. **Larger** (M-L): AI gateway Routes tab (Routing + Route control + Trace per stage), Lab overview + gate checklist,
   Eval runs three-column compare, Jev page moved to AI & spend.

None of these needs a new paid service. Thresholds the redesigns show as markers (error-rate alert, grey-rate target)
must come from admin settings, not constants. Proposed Linear issues are not created here (ask first).
