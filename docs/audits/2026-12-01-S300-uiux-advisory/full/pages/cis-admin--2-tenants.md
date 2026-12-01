---
id: OPS-08-s300-uiux-full-cis-admin-2-tenants
title: "S300 full UI/UX audit: AA-CIS admin, batch 2 (Tenants)"
description: "Page-by-page audit of the seven Tenants pages of the AA-CIS admin (directory, Tenant 360, assignments, CRM agencies, data erasure, plans, view as partner): live captures at 1440 and 390, one dark page, axe on each, code read, scores on ten heuristics, top issues and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin, batch 2: Tenants (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://aa-cis.lumiguides.it.com`, 01/12/2026 09:05-09:25 (UTC+7), signed in as the Dev E2E CIS admin
  `e2e-cis-admin@` (built-in `admin`, read-only server side; code read from the mailbox under the MFA admin profile,
  never printed). One browser at a time; state kept in the scratchpad only.
- **No writes.** The second pass aborted every non-GET request to the app API in the browser (`page.route`, logged
  `BLOCKED`); only the token refresh and the Sentry beacon were stopped, no form was submitted. Confirm dialogs were
  opened and left at the confirm step: Offboard (directory), View as partner (Tenant 360, "Start view" pressed with an
  empty reason to show validation, no request sent), Retire plan was not opened. Data erasure: an old job was opened
  from history (GET only); "Run DRY RUN" was not pressed (it enqueues a job).
- **Not tested:** the live "view as partner" session itself (starting one creates a session and audit rows, which is
  a write; the AA-1157 lane did that on 30/11 with the E2E owner, `docs/audits/2026-12-01-S300-session/hand-steps/README.md`
  step 3). Book roles (customer_success, support, finance) were checked in code only (`lib/rbac.ts:167-174`,
  `lib/tenantDirectory.ts:31-38`), not signed in.
- **Captures:** 7 routes × 1440 light + 390 light, data erasure also 1440 dark, plus drawers and modals: 28 captures.
  axe-core 4.x (`wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`) on every capture. Compact results:
  [cis-admin--2-tenants.axe.json](cis-admin--2-tenants.axe.json). Key shots: `../shots/cis-admin/b2-*.webp`.
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (`git archive` to the scratchpad; the local checkout `41116bfbd` is
  behind, 2 files differ in this area, both in Tenant 360 booking billing). Paths below are relative to
  `apps/AA-CIS-App/frontend/`.
- **Builds on** the first pass ([../../audit/cis-admin.md](../../audit/cis-admin.md), findings #1-#20) and the README
  plan ([../../README.md](../../README.md) §5, Q/M/L items). Findings already filed are tagged and not argued again:
  **[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** issue ids in the UI and copy
  (Q9, Q10), **[AA-1201]** type and spacing tokens, lint, axe and Web Vitals in CI (M1, M15). Items in the README but
  not yet filed are tagged with their README number (M3, M4, M5, M11, Q12, Q13, L3, first pass #14, #15).

## axe summary (by rule and impact)

| Capture | Violations |
|---|---|
| Every page at 1440 (light) | `color-contrast` serious, 9 nodes = the sidebar group titles, 9.5 px `#6E7681` on `#1F2933` 3.21:1 (3.8:1 dark) **[AA-1199 Q4]** |
| Tenants 1440 | + 1 node: lifecycle "superseded" count in gold `#DB9628` on white 2.49:1 (also the only node at 390) **[AA-1199 Q3]** |
| Tenant 360 (internal / partner) 1440 | 14 / 23 nodes: sidebar 9 + gold KPI value "Total Rewrites" 2.31:1 on `#F8F6F2` and gold text 2.49:1 (390 shows them without the sidebar) **[AA-1199 Q3]** |
| Tenants, Offboard modal | **`label` critical 1: the reason `<textarea>` has no label** (new, below T-3) |
| Data erasure, opened plan | `link-in-text-block` serious 1: the "audit" link `#875D12` in body text 2.53:1 against the text, no underline (new) |
| Data erasure, dark, while loading | `aria-prohibited-attr` serious 1: `div[aria-label="Loading"]` without a role (kit DataTable loader, new, X-4) |
| All pages at 390 | none, except the gold nodes above (the sidebar is off-canvas) |

No horizontal overflow on any capture at 390. Every tab is titled "AA-CIS" **[AA-1199 Q6]**; the first 8 Tab stops on
every page are sidebar buttons, no skip link **[AA-1199 Q6]**. The Google Fonts CSP error is on every page
**[AA-1199 Q15]**.

## Batch-wide findings (new evidence)

These repeat on several pages of the batch, so they are fixed once (kit or shared lib), not per page (ADR 0016).

### X-1. Read-only sessions see every write control in this batch (high, S; extends first pass #15)
- The read-only E2E admin sees "New tenant", a red "Offboard" on every row and a clickable status pill
  (b2-tenants-offboard-modal (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenants-offboard-modal-1440-light.webp`)), "Assign" in the
  assignments drawer (b2-assignments-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-assignments-drawer-1440-light.webp`)), "New plan",
  "Save" and "Retire plan" (b2-plans-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-plans-drawer-1440-light.webp`)) and an enabled
  "Run DRY RUN" path (b2-data-erasure-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-1440-light-full.webp`)). The API
  refuses them (403), so the user learns it only after filling a form.
- Code: none of the 5 page folders uses the kit `ReadOnly` / `WriteOnly` / `useReadOnly`
  (`grep` over `app/admin/tenants/**`: 0 hits); gates are role-only (`lib/tenantDirectory.ts:31-38`,
  `assignments/Assignments.tsx:152`). Only CRM agencies hides its actions and says why
  (`agencies/AgenciesConsole.tsx:167-171`), but from a CRM group, not the session flag.
- Do: the C3 / #15 fix once in the kit identity hook (`canWrite` includes the read-only flag), then wrap these
  controls in `WriteOnly`. Not filed yet.

### X-2. Five money formats in one batch; the kit `Money` is used once (medium, S)
- On screen: "$302.77" (Tenant 360 KPI, `lib/numberFormat` `fmtUsd`, `_components/TenantDetail.tsx:587`),
  "USD 349.00 per tenant a month" (`plans/plans.messages.ts:30`), "$0.000" and "of $2.00 budget"
  (`lib/crmConsole.ts:548`, b2-agencies-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-agencies-drawer-1440-light.webp`)),
  "3.0000" / "0.6000" in plan inputs (b2-plans-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-plans-drawer-1440-light.webp`)).
  `<Money>` appears once in the whole area (`_components/Tenant360BookingBilling.tsx:79`).
- USD-only is respected (no VND seen; the VND list hides when the currency is off, `plans/PlansCatalogue.tsx:36`).
- Do: kit `Money` (and a `formatMoney` for strings) with one rule: whole dollars in tiles, cents in tables, more
  decimals only for unit prices with a visible unit ("$0.003 per call"). Lint: no `toFixed` on money in `app/admin`.

### X-3. Dates in three formats (medium, S; related to Q12, not filed)
- "1 Dec 2026" (kit `DateText`) beside ISO "2026-10-12" (Tenant 360 "Member Since",
  b2-tenant360-viewas-validation (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenant360-viewas-validation-1440-light.webp`)),
  "2027-11-16" (Plans › Price reviews, raw string at `plans/CommercialTerms.tsx:35-37`), "2026-12-01 to 2027-01-01
  (UTC)" (agency usage period, `agencies/AgencyDrawer.tsx:248` slices the ISO string), "List price set on 2026-11-16"
  (plan drawer). The view-as quota line prints `resets_at` raw (`view-as/ViewAsPartner.tsx:146`).
- Do: every date through kit `DateText` / `useFormat().formatDate`; extend `check-kit-copy.mjs` to flag
  `.slice(0, 10)` on date fields.

### X-4. The kit has no notice component, so each page builds its own (medium, S)
- In this batch alone: the directory's error banner and market banner (`page.tsx:517-521`, `:526-538`, hand-styled
  divs), data erasure's `Notice`, `Facts` and a wrapped `Section` (`data-erasure/erasureUi.tsx:21-70`), CRM agencies'
  own `Field`, `Section`, `InlineError`, `noteStyle` (`agencies/consoleUi.tsx:13-59`, while the kit exports `Field`
  and `Section`), the view-as banner (`view-as/ViewAsPartner.tsx:69-72`). Admin-wide: 8 local `function Field` and
  6 local `function Section` (grep of `app/admin`).
- The kit DataTable's loading block has `aria-label` without a role (`_kit/core/DataTable.tsx:572`, `:583`): axe
  `aria-prohibited-attr` on the dark data-erasure load.
- Do: kit `Callout` (tone, title, one line, optional action and dismiss; `role="status"` or `alert` by tone) and a
  kit `FactGrid` (label/value tiles); delete the local copies; `role="status"` on the DataTable loader. Add
  `no-local-field-section` to `eslint-kit` with shrinking suppressions.

### X-5. Internal codes and principals in visible copy (medium, S; extends [AA-1200 Q9/Q10])
- Session and issue codes as actors: "admin:s261-orchestrator" (data erasure "By",
  b2-data-erasure-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-1440-light-full.webp`)), "last changed by
  admin:agent-s282" (plan drawer, `plans/plans.messages.ts:43`), tenant slug "aa1037-ledger-lane"
  (b2-assignments (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-assignments-1440-light.webp`)). The Q9 rule (case-insensitive `aa-\d+`)
  would miss `s282` and `aa1037`.
- Raw enums: "DRY_RUN" phase and "NULL_FIRST:CURRENT_VERSION_ID" action badge
  (b2-data-erasure-offboarding (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-offboarding-1440-light.webp`), `data-erasure/erasureUi.tsx:77`),
  "ai_generated" / "pending" tour status (Tenant 360 Tours), "job:tenant_erasure_saga" (`data-erasure/DataErasure.tsx:269-273`).
- Platform internals: "(L1)", "crm-platform-admin group" (`agencies/messages.ts:33`), a repository path as the
  runbook reference (`data-erasure/DataErasure.tsx:321-325`), setting keys under every commercial term
  (b2-plans-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-plans-1440-light-full.webp`)), "Tour rewrites (T2)", "Social posts (T5-T11)"
  in the plan feature list.
- Do: one kit `ActorLabel` for `created_by` (staff name, "Scheduler · <job label>", "Agent (Dev)") and one label map
  for enums (the Q9 helper, widened); keys and codes only behind a "Show keys" toggle; runbook as a link to the docs
  page in `/admin/docs`. Ask AA-1200 to widen its check to session codes (`s\d{3}`) and issue ids without a hyphen.

## Page by page

Scores 1-5 (5 best). Columns: H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/admin/tenants` | 2 | 2 | 3 | 2 | 3 | 3 | 2 | 2 | 3 | 2 | **2.4** |
| `/admin/tenants/[id]` | 3 | 2 | 2 | 4 | 3 | 2 | 2 | 2 | 3 | 3 | **2.6** |
| `/admin/tenants/assignments` | 3 | 2 | 3 | 3 | 3 | 3 | 3 | 3 | 4 | 4 | **3.1** |
| `/admin/tenants/agencies` | 3 | 2 | 3 | 3 | 2 | 4 | 3 | 3 | 2 | 2 | **2.7** |
| `/admin/tenants/data-erasure` | 2 | 2 | 2 | 3 | 2 | 4 | 2 | 3 | 2 | 2 | **2.4** |
| `/admin/tenants/plans` | 2 | 2 | 3 | 4 | 3 | 3 | 3 | 3 | 2 | 3 | **2.8** |
| `/admin/tenants/view-as` | 3 | 4 | 2 | 4 | 2 | 4 | 3 | 3 | 3 | 2 | **3.0** |

### T. `/admin/tenants` — Tenant directory (score 2.4)

Shots: b2-tenants-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenants-390-light.webp`),
b2-tenants-offboard-modal-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenants-offboard-modal-1440-light.webp`); first pass
shot 06 at 1440. axe 1440: sidebar 9 + gold 1; Offboard modal: `label` critical.

Top issues (new):
1. **One click on the status pill suspends a paying tenant, no confirm, no reason** (high, S). The pill is a
   `Pressable` that PATCHes `is_active` (`page.tsx:261-293`); nothing tells the user it is a control except a
   tooltip. `finance` gets it too (`lib/tenantDirectory.ts:35`, `canPatchBillingFields`), while Offboard asks for a
   reason (`page.tsx:161`) and the Offboard text even points users to "the status toggle (Suspend)". Make
   Suspend / Resume explicit row-menu actions with a `ConfirmModal` and a reason (audit trail like Offboard); the
   badge becomes read-only.
2. **The UI offers "Offboard" for the AA internal tenant** (row 1, "Adventure Asia Internal",
   b2-tenants-offboard-modal (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenants-offboard-modal-1440-light.webp`); `page.tsx:320-326`
   has no internal check). Whether the API refuses was not tested (write). Hide it for `plan_tier = internal`, as
   Tenant 360 already does for View as partner (`_components/TenantDetail.tsx:513`).
3. **Offboard modal: unlabelled reason field, hand-built form** (medium, S). axe `label` critical; the `<label>` is
   not tied to the `Textarea` and the field restyles the kit control inline (`page.tsx:185-188`). The View-as start
   modal on Tenant 360 does the same job right with kit `Field` + inline validation
   (b2-tenant360-viewas-validation (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenant360-viewas-validation-1440-light.webp`),
   `_components/ViewAsStart.tsx:76-88`): copy that pattern.
4. **Phone: the first tenant is two screens down** (medium, S). At 390 the page is 8,073 px; header, two stacked
   buttons, the 13-line market banner, four KPI cards and four filter chips fill the first 844 px
   (b2-tenants-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenants-390-light.webp`)); then the tenant activity card, then the
   list. Topbar title clips to "Dire…". (First pass #14 noted the banner and duplicate KPIs at 1440.)
5. **States are not kit states** (low, S): load error is a hand-styled red div with no Retry (`page.tsx:517-521`;
   the kit `ErrorState` has `onRetry`); fetches are raw `fetch` with a generic "loadError" string
   (`page.tsx:456-465`), so 401/403/5xx all read the same.
6. Summary cards are hand-built `Section + Eyebrow + 26px` (`page.tsx:540-552`) instead of kit `KpiTile`, and repeat
   the chip counts directly below; the lifecycle mini-bars use 10-10.5 px text (94 text nodes under 11 px on this
   page) **[AA-1201]**.

Redesign idea: **an accounts list that starts with the tenants.** One header row: title, search, primary "New
tenant". Status counts become the filter tabs themselves ("Active 17 · Suspended 0 · Offboarded 6", no separate KPI
cards). One-line `Callout` for what needs action ("15 tenants wait on 6 unsupported SEO markets · Show", "19 tenants
have no owner · Assign"). Table columns: Tenant (name, slug, country), Plan, Owner (from Assignments), Usage vs quota
(one bar), Status (read-only badge), row menu (Suspend…, Offboard…, Restore…, View as partner, Open). Tenant activity
moves to Tenant 360 and Overview. On a phone: search + filter tab, then cards with name / plan / status / one usage
line.

### D. `/admin/tenants/[id]` — Tenant 360 (score 2.6)

Shots: b2-tenant360-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenant360-390-light.webp`),
b2-tenant360-viewas-validation-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenant360-viewas-validation-1440-light.webp`)
(partner tenant `atlas-hearth`); first pass shot 04. axe: 14 (internal) / 23 (partner) contrast nodes, sidebar and
gold KPI **[AA-1199 Q3, Q4]**. 14 tabs **[README M3, L3]**.

Top issues (new):
1. **Loading and error are bare text** (medium, S): "Loading…" at 12 px and a red one-liner with no Retry
   (`_components/TenantDetail.tsx:549-550`). The first cold load took 7.4 s to DOMContentLoaded and 8.5 s to network
   idle at 1440 (`cis-admin--2-tenants.axe.json`, `tenant360@1440-light`), so the bare state is seen. Use the kit
   skeleton (header + tab row + table) and `ErrorState onRetry`.
2. **Wayfinding names the wrong place** (medium, S): Topbar "Tenants / Directory", in-page crumb "Directory", sidebar
   highlights Directory; the tenant's name appears only as the h1. Extends first pass #12 / **[README M5]**: the leaf
   should be the tenant.
3. **Phone: the KPI strip is the whole first screen** (medium, S): 8 KPI values in a 3-column wrap, then clipped tabs
   (b2-tenant360-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenant360-390-light.webp`)). Show 3 (status, plan, usage vs quota)
   and fold the rest into "Details".
4. **Raw status codes in the Tours table**: "ai_generated", "pending", "rejected" as lowercase badges
   (b2-tenant360-viewas-validation (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenant360-viewas-validation-1440-light.webp`)) beside
   "Member Since 2026-10-12" (ISO) — see X-3, X-5.
5. "View as partner" is a small secondary button inside the KPI panel's right edge; it is the main support action
   for customer_success and support (their landing is Tenants, `lib/rbac.ts:428`). "Social content" is a placeholder
   tab with no content (`_components/TenantDetail.tsx:564-565`, comment "skeleton tab only").
6. Good: the View-as start modal (reason 3-500 characters, optional ticket, length, inline error on submit, primary
   disabled after a failed try) is the best form in the batch.

Redesign idea: **the kit `RecordLayout` (README L3).** Header: tenant name, status badge, plan, owner, and the two
actions staff use most (View as partner, row menu with Suspend / Offboard). Left rail: facts (country, member since,
rate limit, publish limit, API key state). Main: five tabs (Content, Usage & money, Brand & markets, People, Audit),
each with its own empty/loading/error from the kit. Hide placeholder tabs until they have data.

### A. `/admin/tenants/assignments` — Who looks after which tenant (score 3.1)

Shots: b2-assignments-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-assignments-1440-light.webp`),
b2-assignments-drawer-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-assignments-drawer-1440-light.webp`). axe: sidebar only.

Top issues:
1. **The table repeats the same two warnings on every row** (medium, S): on Dev every tenant shows "No owner" and
   "Pool"; 6 of the first 9 visible rows are E2E/test tenants and 2 are offboarded. The chips "All tenants / No owner
   / Support pool" carry no counts (`assignments/Assignments.tsx:201-205`), so the page never says how big the gap is.
   Add counts to the chips, a one-line summary ("19 of 19 partner tenants have no owner"), and hide offboarded tenants
   by default (assigning an owner to an offboarded tenant has no effect).
2. **Filter row is hand-assembled** (low, S): chips plus a 40 px `Input` beside 28 px chips
   (`assignments/Assignments.tsx:200-210`); `searchable={false}` leaves a DataTable toolbar band that holds only
   "Columns" (b2-assignments (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-assignments-1440-light.webp`)). Use kit `FilterBar` (search +
   chips in one row) and let the table's own toolbar sit on that row **[README Q13]**.
3. **Assigning is one tenant at a time** (medium, M): the drawer assigns one person per click; filling 19 owners is
   19 drawers. Add row selection + "Assign owner…" for the selection.
4. Errors show "Could not load: HTTP 500" (`assignments/Assignments.tsx:31`, `:211`): the API's `detail` is kept but
   not shown in the list error.
5. The read-only session sees "Assign" (X-1). Drawer footer "CLOSE" is uppercase md, the primary "Assign" is sm
   **[AA-1199 Q11]**.

Redesign idea: **a coverage board, not a list.** Top strip: "Without owner 19 · Without backup 18 · In support pool
19", each a filter. Table: tenant, plan, status, owner (inline picker for admin), backup, support, last contact.
Select rows → "Assign owner / backup / support". Better still, fold this into the directory as the Owner column with
the same picker, and keep this page as the bulk view.

### G. `/admin/tenants/agencies` — CRM agencies console (score 2.7)

Shots: b2-agencies-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-agencies-1440-light.webp`),
b2-agencies-drawer-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-agencies-drawer-1440-light.webp`),
b2-agencies-390-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-agencies-390-light.webp`). axe: sidebar only.

Top issues:
1. **No order, no count, filter only over loaded pages** (medium, S): rows arrive as "Load Test Agency 37, 41, 29,
   49, 03…", every one "Synthetic"; there is no total, no default sort and the filter searches only the 50 loaded
   rows ("Filter the loaded agencies", `agencies/AgenciesConsole.tsx:188-190`, "Load more" `:197-204`). Ask the CRM
   for server-side search and sort, show "n of N", default sort by last activity.
2. **Dev load-test agencies bury the real ones** (medium, S): a "Synthetic" column that says "Synthetic" on every
   row adds nothing; make it a filter ("Hide synthetic", on by default where real agencies exist) and a small tag.
3. **Copy for engineers** (medium, S): "(L1)", "crm-platform-admin group", "CIS membership feed, as the CRM reports
   it (all agencies)", AI spend "$0.000", period "2026-12-01 to 2027-01-01 (UTC)" (X-2, X-3, X-5). Say "You can
   view agencies; changes need CRM admin access (ask the tech lead)".
4. **Local copies of kit pieces** (medium, S): `agencies/consoleUi.tsx` re-implements `Field`, `Section`,
   `InlineError` and an input style with 13.5/12.5 px sizes (X-4) while the kit exports them.
5. The agency is not linked to its CIS tenant: the drawer shows "Agency id 00e3…" but no "Open Tenant 360" link,
   although the list search already resolves CIS tenants (`AgenciesConsole.tsx:100-101`). On a phone the card shows
   all 5 fields at equal weight, 9,688 px for the list **[README M4]**.

Redesign idea: **agencies as a tab of the tenant, plus a lean list.** List: Agency (name + CIS tenant link), State
(+ who locked it), Owner yes/no, Seats used, AI spend vs budget, Last activity; server search; filter chips
"Locked · No owner · Synthetic"; total count. The drawer keeps the meters and actions, and Tenant 360 gets a "CRM"
section that shows the same meters for that tenant.

### E. `/admin/tenants/data-erasure` — Data erasure (score 2.4)

Shots: b2-data-erasure-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-1440-light-full.webp`),
b2-data-erasure-plan-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-plan-1440-light.webp`),
b2-data-erasure-offboarding-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-offboarding-1440-light.webp`),
b2-data-erasure-1440-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-1440-dark.webp`) (the batch's dark page: surfaces
and badges read well; the disabled "Run DRY RUN" gold looks almost enabled on dark). axe: sidebar; opened plan
`link-in-text-block` 2.53:1; loader `aria-prohibited-attr` (X-4).

Top issues:
1. **The flow is a form above a log, not a case** (high, M): DRY RUN → approve fingerprint → snapshot → apply →
   verify is one case per subject, but the page shows settings, an empty subject form, then a flat history where
   one subject's DRY RUN, APPLY and verify rows are separate lines ("ce1fb25b" three times,
   full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-1440-light-full.webp`)). Opening a job renders the plan **below the
   form**, with the 36-character job UUID as its first fact (plan (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-data-erasure-plan-1440-light.webp`));
   the plan is 3,000+ words.
2. **Subjects are anonymous hashes** (medium, S): erased tenants show as "ce1fb25b", "9310c702 · erased"; nothing
   tells what they were (the history could keep the tenant name and slug captured at DRY RUN time, which is not
   personal data).
3. **The cross-app saga is the second tab** (medium, S): "Tenant offboarding" (every offboarded tenant across CIS,
   Booking, TripPlanner, CRM, `data-erasure/TenantOffboarding.tsx`) is the flow staff follow after an offboard (the
   My work tile links `?tab=offboarding`, `DataErasure.tsx:22-24`), yet the page opens on the single-app "DRY RUN and
   apply" tab. Traveller DSARs are not a tenant task but live under the Tenants group.
4. Copy: repository path as the runbook, "DRY RUN" hard-coded in 4 places (`DataErasure.tsx:242`, `:378`, `:382`,
   `:390`, not translated), "Saga settings", "DRY_RUN", "30 day(s)", actor "admin:s261-orchestrator" (X-5). Two
   Refresh buttons on the offboarding tab (page and section). "Stop" uses `window.confirm`
   (`data-erasure/TenantOffboarding.tsx:97`) **[README M11]**.
5. Good: the selected jobs live in the URL (`?job=…&apply=…`, survives reload and deploys), apply is guarded
   (single-use DRY RUN, apply flag off on Dev shown as "Off (DRY RUN only)"), skeletons and `ErrorState` on every
   load.

Redesign idea: **an erasure case list with a stepper.** Tab 1 "Tenant offboarding" (default): one row per tenant
case with a stage stepper (Exit window → DRY RUN → Approve → Apply → Verify), the next step's button, and the age.
Tab 2 "Traveller requests" (or move to Platform › Compliance): same layout per request. "New request" opens a
3-step drawer (subject → DRY RUN → review fingerprint and blockers, then Apply). Settings collapse into one line
("Apply off · retention 30 days · DRY RUN valid 24 h · 94 tables") with a link to Platform › Settings. History groups
by subject and shows names captured at DRY RUN time.

### P. `/admin/tenants/plans` — Plans and add-ons (score 2.8)

Shots: b2-plans-1440-light-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-plans-1440-light-full.webp`),
b2-plans-drawer-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-plans-drawer-1440-light.webp`). axe: sidebar only.

Top issues:
1. **The catalogue is below the fold, under its own reference data** (high, S): Commercial terms (14 rows with
   setting keys) and Price reviews render first (`plans/PlansCatalogue.tsx:104`), so the Content plans table starts at
   about y = 1,370 px on a 1440×900 screen (full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-plans-1440-light-full.webp`)); finance opens
   this page for prices and subscribers.
2. **Five search boxes and five "Columns" buttons for 2-14 rows each** (medium, S): every DataTable keeps its full
   toolbar (`plans/CommercialTerms.tsx:58-65`, `PlansCatalogue.tsx:109-121`) **[README Q13]**.
3. **The same thing three times** (low, S): plan name, `plan_key` in mono below it, and a Tier column that repeats
   the name in lower case ("Growth / content.growth / growth"); the drawer title is the key, not the name ("Plan
   content.growth").
4. Copy and formats: setting keys under each term, "content.growth, content.business, crm.*, tripplanner.*" as a
   value, ISO review dates, "USD 349.00 per tenant a month", feature labels with stage codes "(T2)", "(T5-T11)",
   "last changed by admin:agent-s282" (X-2, X-3, X-5). The "Edit on Platform › Settings" link is unstyled 13 px text
   (`plans/CommercialTerms.tsx:57`). The retired switch has its label twice, once as `aria` and once as a sibling
   span that does not toggle it (`PlansCatalogue.tsx:101-102`). Empty title "—" for the terms table (`CommercialTerms.tsx:60`).
5. Good: the plan drawer is kit-first (kit `Field` with hints and errors, a version check against stale saves,
   `ConfirmModal` for Retire, a line that says how many tenants a save affects).

Redesign idea: **catalogue first, terms second.** Top: three product columns (Content, CRM add-on, TripPlanner add-on)
of plan cards: name, price (kit `Money`, unit), live subscribers, Public / Hidden, features count, "Edit". "New plan"
asks for the product first. Commercial terms and price reviews go to a second tab ("Terms & reviews") or a right
rail, keys hidden behind "Show keys". One compact table style without toolbars for short reference tables.

### V. `/admin/tenants/view-as` — View as partner (score 3.0)

Shots: b2-view-as-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-view-as-1440-light.webp`) (no session open),
b2-tenant360-viewas-validation-1440-light (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-tenant360-viewas-validation-1440-light.webp`)
(start modal). The active session view was not opened (see "Not tested").

Top issues:
1. **An open session is invisible outside this page** (high, S): the partner view-as banner is rendered by this page
   only (`view-as/ViewAsPartner.tsx:232`); the admin shell shows only the AA-1157 role banner
   (`_kit/AdminShell.tsx:46`, `_kit/StaffViewAsBanner.tsx`). A support agent who navigates away keeps a live
   read-only partner token for up to 60 minutes with no sign of it and no "End view" until they come back here.
2. **Two view-as banners, two designs** (medium, S): the role banner (amber strip, 13 px, "Back") and the partner
   banner (sticky card with a 2 px amber border, "End view", reason and ticket) do the same job
   (`_kit/StaffViewAsBanner.tsx:66-75` vs `view-as/ViewAsPartner.tsx:69-88`). One shell-level `ViewAsBar` for both kinds.
3. **Wayfinding** (medium, S): not in the sidebar (by design), but the Topbar says "Tenants / Directory" and the
   sidebar highlights Directory while the in-page crumb says "View as partner"
   (b2-view-as (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b2-view-as-1440-light.webp`)).
4. **The partner's data is shown as raw API fields** (medium, M, from code): status, channel and role print the API
   value in a neutral badge (`ViewAsPartner.tsx:114`), plan tier and `resets_at` raw (`:144-146`); column sets guess
   keys (`pickText` over several names, `:171-199`). Staff see something close to the API, not the partner's screen.
   Tenants see content only, and nothing here adds internal scores (checked: the reads are the partner's own
   `/v1/*` routes).
5. The empty state's action is a `<Link>` wrapping a `<Button>` (nested interactive, `ViewAsPartner.tsx:216`); it
   sends the user back to the directory to find the tenant again.

Redesign idea: **view-as as a shell mode, not a page.** Starting a session puts a single kit `ViewAsBar` (tenant,
read-only, countdown, reason, End view) at the top of every admin page until it ends, for both the role and the
partner kind. The page itself renders the partner's real Content studio pages read-only (or the same components
with human labels), with tabs matching the studio's own nav. The empty state offers a tenant picker with the reason
form, so a session starts here as well as from Tenant 360.

## Suggested order for this batch

1. X-1 read-only gating (with first pass #15) and T-1 suspend confirm: both stop a wrong write. S.
2. Kit pieces once: `Callout`, `FactGrid`, `Money` rules, DataTable loader role, `ActorLabel` + enum labels (X-2,
   X-4, X-5), then delete the local copies in agencies and data erasure. S-M.
3. Page reorders that need no new component: Plans catalogue first, data erasure opens on Tenant offboarding,
   Tenant 360 kit loading/error, Tenants phone order. S each.
4. View-as shell bar (V-1, V-2). S-M.
5. Larger: data erasure case list with stepper, Tenant 360 on `RecordLayout` (L3), assignments bulk assign. M-L.

None of the findings above needs a new paid service. Proposed Linear issues are not created here (ask first).
