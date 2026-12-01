---
id: OPS-08-s300-uiux-full-cis-admin-7-platform
title: "S300 full UI/UX audit: AA-CIS admin, batch 7 (Platform: people, operations and settings)"
description: "Page-by-page audit of the nine Platform pages of the AA-CIS admin (group root, Staff & access with the account drawer, Roles & permissions, Audit log, Jobs, Alerts catalogue and recipients, Settings, Compliance readiness)."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin, batch 7: Platform — people, operations and settings (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://aa-cis.lumiguides.it.com`, 01/12/2026 09:05-09:20 (UTC+7), signed in as the Dev E2E CIS admin
  `e2e-cis-admin@` (built-in `admin`, `read_only: true` server side; e-mail code read from `inbound-admin/` under the
  MFA admin profile, never printed). One headless browser at a time (`free -h` checked first, 3.5-5.1 GiB available),
  state file only in the scratchpad.
- **No writes.** Only GETs were made. Not pressed: "Check now" (Staff, POST reconcile), "Add recipient" / "Send test
  e-mail" / "Refresh status" (Recipients), "Refresh evidence" (Compliance), job Retry/Cancel. Settings: the first
  "Change" dialog was opened and left before "Save and approve" (no reason typed). The staff list error state was
  produced in the browser with `page.route` (fake 500, nothing reached Dev).
- **Not tested live:** owner-only write panels (Add staff, Manage access, preset and custom-role editors) need the
  owner marker; the read-only E2E admin sees them read-only, so they were read in code only
  (`platform/staff/StaffManage.tsx`, `PresetEditor.tsx`, `RoleEditor.tsx`). "View as" on Roles is owner-only and was
  run by the AA-1157 lane (`../../../2026-12-01-S300-session/hand-steps/README.md` step 3).
- **Captures:** 9 routes; 1440 light for all, 390 light for Staff, Staff drawer, Roles, Audit, Alerts (both tabs),
  Settings; 1440 dark for Staff; a loading frame (300 ms) of each page at 1440; tall captures of the inner scroll area
  (the admin scrolls `main`, so a Playwright "full page" is only the viewport); drawers (staff, audit row, job),
  the Settings change dialog at 1440 and 390, Compliance › Controls. axe-core 4.x with `wcag2a`, `wcag2aa`,
  `wcag21a`, `wcag21aa` **and `wcag22aa`** (the first pass did not run 2.2, which is why `target-size` is new here).
  Compact results: [cis-admin--7-platform-people-operations-and-settings.axe.json](cis-admin--7-platform-people-operations-and-settings.axe.json).
  Key shots: `../shots/cis-admin/b7-*.webp`. Real people's names, work e-mails and the AWS account id are masked in
  the shots (this repo is public); E2E addresses are left as they are.
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (`git archive` into the scratchpad; the local checkout `41116bfbd`
  is behind). Paths are relative to `apps/AA-CIS-App/frontend/` unless they start with `api/` or `shared/`.
- **Builds on** the first pass ([../../audit/cis-admin.md](../../audit/cis-admin.md) #1-#20; Jobs, Settings and
  Compliance were captured there) and the README plan ([../../README.md](../../README.md) Q/M items), and on batch 2
  ([cis-admin--2-tenants.md](cis-admin--2-tenants.md) X-1 read-only controls, X-4 kit notice/`Field`, X-5 codes).
  Already filed, tagged and not argued again: **[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15),
  **[AA-1200]** planner search, issue ids in Jobs, copy (Q9, Q10), **[AA-1201]** type/spacing tokens, lint, axe and
  Web Vitals in CI (M1, M15). README items not yet filed carry their number (M3, M11, Q12, first pass #15).

## axe summary (by rule and impact)

| Capture | Violations (serious unless noted) |
|---|---|
| Every page at 1440 (light) | `color-contrast` 8 nodes = sidebar group titles 9.5 px `#6E7681` on `#1F2933` 3.21:1 (3.8:1 dark) **[AA-1199 Q4]** |
| Every page at 1440 | **`target-size` 1 node (new, WCAG 2.5.8):** the open "Platform" group header is a 208 × 22.3 px button (`_kit/core/NavGroup.tsx:66`, padding `0 10px 8px` around 9.5 px text). Extends Q4: the same fix (11-12 px text) should give the header a 24 px minimum height |
| Staff, Staff drawer 1440 / 390 | + 4 `color-contrast`: the archived custom role row is dimmed with `opacity: 0.75` (`platform/staff/EditorParts.tsx:61-62`), so its muted text drops to **3.09:1** and its name to 4.21:1 on `#F4F0E8` (new) |
| **Roles & permissions 1440 and 390** | **`aria-prohibited-attr` 144 nodes (new):** every "holds" tick in the CIS permission matrix is `<span aria-label="Holds">` without a role (`platform/roles/RolesMatrix.tsx:103`); the "not held" dot is `aria-hidden` (`:104`). A screen reader gets nothing from either cell, so the 45 × 9 matrix is empty for it |
| Audit, Jobs, Alerts, Recipients, Settings, Compliance 1440 | only the 9 sidebar nodes above |
| Settings change dialog, Audit drawer, Compliance › Controls | only the sidebar nodes |
| All pages at 390 | none except Staff (4, archived role) and Roles (144) — the sidebar is off-canvas |

Also on every page: tab title "AA-CIS" **[AA-1199 Q6]**; the Google Fonts CSP console error **[AA-1199 Q15]**.
Keyboard: every text input, select and settings area tab reports **no outline and no shadow on focus** (tab-stop
probe in the JSON: "Search this table", the audit filters, the six alert filters, "Search settings", "AI 3"). The
kit draws input focus as a 1 px border change to `--aa-accent-border` `#DDA64E` (`_kit/core/FormControls.tsx:55`),
**2.18:1 on white**, under the 3:1 WCAG 1.4.11 asks for a focus indicator. This is the CIS-side evidence for the kit
two-tone focus of **[AA-1199 Q5]** (Q5 cites only CRM `globals.css:25`); the Q5 fix must cover `CONTROL_CSS`, not
only buttons.

No horizontal page overflow at 390 on any capture. No VND or other currency seen. Jobs still shows
`scheduler:aa-1140`, `aa-1142`, `aa-1045`, `aa-1037`, `aa-1028`, `aa-1042`, `aa-1002` in "By" and in the job drawer
("Created … by scheduler:aa-1140", b7-jobs-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-jobs-drawer-1440-light.webp`)) **[AA-1200 Q9]**.

## Batch-wide findings (new evidence)

Fixed once (kit or shared lib), not per page (ADR 0016).

### P-1. Read-only sessions are offered writes on three more pages (high, S; extends first pass #15 and batch 2 X-1)
- Alerts › Recipients shows "Add recipient", "Send test e-mail" and "Refresh status" to the read-only E2E admin
  (b7-alerts-recipients (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-alerts-recipients-1440-light.webp`)). The page does gate them on
  `viewer.can_write` (`platform/alerts/AlertRecipients.tsx:328`, `:505`, `:511`), but the API sets
  `can_write = cognito` only (`api/routers/admin_alert_recipients.py:92`), so a read-only Cognito session passes.
- Staff › Directory health "Check now" (a POST that enqueues a reconcile job) has no gate at all
  (`platform/staff/DirectoryHealth.tsx:198`); Compliance "Refresh evidence" (POST ingest) neither
  (`platform/compliance/CompliancePage.tsx:430-432`). Settings "Change" opens a full dialog ending in "Save and
  approve" (b7-settings-change-form (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-settings-change-form-1440-light.webp`)) — first pass #15.
- Do: the same single fix as batch 2 X-1 (kit identity `canWrite` includes the read-only flag, `WriteOnly` around
  these controls), plus the API `viewer` blocks (`admin_alert_recipients.py:92`, staff list `viewer`) must fold in
  the session's read-only flag so the two never disagree.

### P-2. Policy caps hard-coded outside Settings (medium, S; standing rule "every threshold editable")
- Alert recipients: `MAX_ACTIVE = 10` and `MAX_ADDS_PER_DAY = 10` (`shared/alert_recipients.py:57-58`), shown on the
  page as "0 of 10 · 10 add(s) left today" (b7-alerts-recipients (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-alerts-recipients-1440-light.webp`)).
- View as a role: lengths `[15, 30, 60]` minutes, default 30, reason 3-500 characters (`lib/viewAs.ts:31-34`,
  used by `platform/roles/RoleViewStart.tsx:188`).
- Do: two registry keys each (e.g. `platform.alerts.recipients_max_active`, `platform.alerts.recipients_adds_per_day`,
  `platform.view_as.max_minutes`), read by the API; the page prints the value it got. The Alerts catalogue already
  links "Change in Settings" rows to the registry — these caps should appear there too.

### P-3. Platform tables need horizontal scroll at 1440, and the column that matters is the one cut (high, M)
- Staff: 9 columns, `tableMinWidth={1080}` (`platform/staff/StaffDirectory.tsx:283`); at 1440 the "Booking" column
  reads "Open in Booki…" under a "Scroll sideways to see every column" hint
  (b7-staff-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-1440-light-full.webp`)).
- Alerts catalogue: 9 columns, `tableMinWidth={1300}` (`platform/alerts/AlertsCatalogue.tsx:212`); **State** is the
  last column and is clipped at 1440 ("NO LIVE STAT…", "ENABLED_WIT…", b7-alerts-top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-alerts-1440-light-top.webp`)).
  The one thing an on-call reader needs (is it firing?) is the hardest to see.
- Roles matrix: `tableMinWidth={260 + roles × 110}` (`RolesMatrix.tsx:112`) — also scrolls at 1440.
- Do: in the kit DataTable, a column `priority` (the README M4/first pass #6 idea) plus "status first" ordering in
  these three tables; descriptions move into an expandable row or the drawer instead of a 380 px text cell.

### P-4. Internal codes and Dev scaffolding on staff-facing screens (medium, S; extends batch 2 X-5, [AA-1200 Q10])
- Staff: 12 "Known E2E test accounts" lines with ADR clause badges ("ADR 0006A A10E", "A10E-2", …) sit above the
  directory (b7-staff-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-1440-light-full.webp`), `DirectoryHealth.tsx:255-268`).
  Test data "Test role S287" / `custom_test_s287` carries a session code.
- Raw AWS / API enums: alert states `ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS`, `INSUFFICIENT_DATA`, `OK`
  rendered as-is (`AlertsCatalogue.tsx:185`); audit actions `staff.request`, resource `http_route`, actor
  `admin:0059852b…` (b7-audit-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-audit-1440-light-full.webp`)); job drawer prints PAYLOAD /
  PROGRESS / RESULT as raw JSON (b7-jobs-drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-jobs-drawer-1440-light.webp`)).
- Infra and table names in copy: "Recipients (topic aa-cis-dev-acp-alerts)"; empty state "No account in
  shared.admin_users yet." (`platform/staff/messages.ts:62`); filter placeholders `admin:<id>` and `staff.`
  (`platform/audit/AuditLog.tsx:367`, `:372`). Presets read "Sets: CIS Administrator, Booking Booking admin"
  (Booking role label already contains "Booking", b7-staff-full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-1440-light-full.webp`)).
- Do: the batch 2 X-5 label map, extended to AWS alarm states and audit action/resource types; Dev-only blocks
  (E2E exceptions) collapsed behind one line "12 Dev test accounts are exempt · Show"; ADR clauses only in the
  expanded view.

### P-5. Loading frames lie or jump (medium, S)
- Directory health shows the badge **"No report yet"** while its query is still loading (default label before data,
  `DirectoryHealth.tsx:177-178`), then switches to "In sync" — a false state for ~1 s
  (b7-loading-states (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-loading-states-1440-light.webp`), top left).
- The account menu reads **"Content"** in every loading frame (same sheet) and then the real name: the server snapshot
  of the identity hook hard-codes `userName: "Content"` (`_kit/useAdminIdentity.ts:64`, fallback also at `:50`).
- Jobs and Settings replace the whole page with a centred spinner (`jobs/page.tsx:302` `LoadingScreen`; Settings the
  same), while Staff, Roles, Audit and Alerts show kit skeletons. The staff drawer deep link opens with title
  "Loading…" and an empty body. Presets/roles show plain "Loading presets…" / "Loading roles…".
- Do: kit rule — a status badge renders a skeleton pill until its data arrives; the identity hook's server snapshot
  is empty (render a skeleton avatar, not a role name); `LoadingScreen` only for the app shell, pages use
  `TableSkeleton` / `SkeletonStyle` (README Q8 `RouteLoading` covers the route level).

### P-6. Filters and tabs not in the URL on two pages (low, S)
- Audit log keeps its filters in `useState` (`AuditLog.tsx:90-91`) and builds its own form with its own
  `inputStyle` (`:336-394`), while Alerts uses the kit `FilterBar` + `useUrlFilters` (`AlertsCatalogue.tsx:142`,
  `:196-210`). An auditor cannot share "every `staff.view_as_*` row last week" as a link, and Back loses the filter.
- Settings keeps the area tab and the search in `useState` (`platform/settings/SettingsTable.tsx:85-86`); links from
  the Alerts catalogue ("Change in Settings") and Compliance ("Scoring settings") land on the first area.
- Do: Audit → kit `FilterBar` (+ the kit `DateField`, Q12); Settings → `area` and `q` through `useUrlFilters`.

## Page by page

Scores 1-5 (5 best). H hierarchy, D density/scannability, IA wayfinding, F forms, T tables, S states
(empty/loading/error), A accessibility, R responsiveness, C copy, K kit consistency.

| Page | H | D | IA | F | T | S | A | R | C | K | Mean | axe serious nodes (1440) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `/admin/platform` (redirect) | 3 | 2 | 2 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | **2.8** | 13 |
| `/admin/platform/staff` | 2 | 2 | 3 | 3 | 3 | 2 | 3 | 3 | 3 | 3 | **2.7** | 13 |
| `/admin/platform/staff/[id]` | 4 | 4 | 3 | 3 | 3 | 3 | 3 | 4 | 4 | 3 | **3.4** | 13 |
| `/admin/platform/roles` | 3 | 2 | 3 | 3 | 2 | 4 | 1 | 2 | 2 | 3 | **2.5** | 153 |
| `/admin/platform/audit` | 3 | 2 | 3 | 2 | 2 | 4 | 3 | 3 | 2 | 2 | **2.6** | 9 |
| `/admin/jobs` | 4 | 3 | 4 | 3 | 4 | 3 | 3 | 3 | 2 | 3 | **3.2** | 9 |
| `/admin/platform/alerts` | 3 | 1 | 3 | 4 | 2 | 4 | 3 | 1 | 2 | 3 | **2.6** | 9 |
| `/admin/platform/settings` | 3 | 4 | 2 | 4 | 3 | 3 | 3 | 3 | 4 | 4 | **3.3** | 9 |
| `/admin/platform/compliance` | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | **3.0** | 9 |

Batch mean **2.9**. Timings (DOMContentLoaded / network idle): 0.9-3.7 s / 2.9-9.8 s; Jobs never goes idle (30 s
poll, 23.9 s measured).

### R. `/admin/platform` — group root (score 2.8)

Redirects at once to `/admin/platform/staff` (`platform/page.tsx:8`; landed URL in the JSON,
b7-platform-redirect (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-platform-redirect-1440-light.webp`)).

Top issues
1. The Platform group has 14 items (Staff & access … UI kit, sidebar in the shot) and no landing page: the group root
   drops the admin on the heaviest people page, not on what needs attention in Platform.
2. Breadcrumb "Platform / Staff & access" — "Platform" is not a link to anything but Staff.

Redesign idea: **a small Platform hub** at `/admin/platform`: one "Needs attention" row (alerts firing, failed jobs
in 24 h, settings awaiting approval, compliance controls in gap, directory drift) — each a count that deep-links
with its filter set — then the 14 pages as a grid of cards with a one-line purpose and the last change. Reuses the
README M2 `NeedsYouNow` component; no new data.

### S. `/admin/platform/staff` — Staff & access (score 2.7)

Shots: light full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-1440-light-full.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-390-light.webp`),
dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-1440-dark.webp`), error state (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-error-state-1440-light.webp`).

Top issues
1. **The directory is below the fold.** The table starts at y = 1,032 px at 1440 × 900 (measured, JSON
   `staff:empty-search.tableTop`); at 390 the first account card starts at about 1,950 px. Above it: two count
   chips, an "Active by role" strip with nine role counts (five of them 0), and Directory health with 12 E2E
   exception lines (P-4). The page is called Staff, but staff are the fourth thing on it.
2. **The list error is hidden.** With the list API failing, the error box renders after Directory health, below the
   fold, and the count chips simply vanish (b7-staff-error (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-error-state-1440-light.webp`);
   order in `StaffDirectory.tsx:237-285`). A user sees a healthy-looking page.
3. Table scrolls sideways at 1440 and cuts "Open in Booking" (P-3); that per-row link repeats the drawer footer
   (`StaffDirectory.tsx:184-189`, `:366`).
4. Three different jobs on one page: directory, people-role presets, CIS custom roles (`StaffDirectory.tsx:288-291`),
   each a long text block. Presets and custom roles are role administration and fit Roles & permissions.
5. Loading frame shows "No report yet" and "Content" as the user (P-5); archived role row fails contrast (axe table).
6. Dark theme reads well (no surface or contrast break beyond the shared sidebar nodes,
   b7-staff-dark (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-1440-dark.webp`)).

Redesign idea: **Directory first.** Header "Staff" + primary "Add staff" (owners) → one compact summary line
("10 active · 2 not signed in yet · directory in sync · checked 30 Nov 13:23 · Details") → the table with 6 columns
(Name+email, CIS role, Booking role, CRM role, Status, Last sign-in; Created/Last invited/Booking link in the drawer).
Directory health becomes a drawer or a collapsible callout that opens itself only when `drift_total > 0`; the E2E
exception list moves inside it, collapsed. Presets and custom roles move to Roles & permissions as tabs. Errors of
the main list render in the table slot (kit `DataTable` `error` prop), never below side panels.

### I. `/admin/platform/staff/[id]` — account drawer (score 3.4)

Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-id-drawer-1440-light.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-staff-id-drawer-390-light.webp`).
Sample: first row (break-glass account).

Top issues
1. Works as specified: the deep link opens the drawer over the directory, the URL follows open/close
   (`StaffDirectory.tsx:104-107`), the 390 drawer is full-width and readable, the account id has a copy button with a
   live status. The rest is small.
2. Thirteen label/value rows with equal weight; the decision-relevant facts (role in each app, company sign-in
   linked, last sign-in) are not grouped apart from audit facts (created, updated, id).
3. Read-only explanation is a grey sentence at the end ("Only a platform owner…"), not near the fields it explains;
   no link to this account's audit rows (the audit log can filter by actor, but not from here).
4. Local `Field` definition list (`StaffDirectory.tsx:477-486`) — one of the copies batch 2 X-4 counts; also
   `DField` in `AuditLog.tsx:489-496`.
5. While loading, the drawer title is "Loading…" and the body is empty (loading sheet, bottom right).

Redesign idea: drawer in three blocks — **Access** (CIS / Booking / CRM role chips with "Change" for owners),
**Sign-in** (company sign-in linked, last sign-in, last invite with "Resend" for owners), **Record** (created,
updated, id, "See audit trail" → `/admin/platform/audit?actor=admin:<id>` once P-6 puts filters in the URL). Kit
`DescriptionList` replaces the local copies; skeleton rows while loading.

### P. `/admin/platform/roles` — Roles & permissions (score 2.5)

Shots: 1440 full (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-roles-1440-light-full.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-roles-390-light.webp`).

Top issues
1. **Screen readers get an empty matrix** — 144 `aria-prohibited-attr` nodes (axe table; `RolesMatrix.tsx:103-104`).
2. **Permissions are only codes.** Every role shows 10-45 chips like `tenant.book.account.read`,
   `a4.unpublish`, `lab.tenant_text.read` (`RolesMatrix.tsx:38-43`); nowhere does the page say what a permission
   lets someone do. The matrix repeats the same codes as 45 rows. The intro promises "what it may do".
3. **Inconsistent per app:** Booking built-in roles say "Defined in the Booking app" while the Booking custom role
   lists 22 capabilities; CRM groups say "Fixed in the CRM" (full shot, lower half). A reader cannot compare
   Booking "Finance" with CIS "Finance".
4. Length: 4,622 px at 1440, **21,167 px at 390** (every chip wraps in card mode). The matrix scrolls sideways at
   1440 (P-3) and its role headers scroll away over 45 rows.
5. Role codes under each name (`content_lead`, `customer_succe…` cut at 1440) and a "Based on" column that is "—" for
   every built-in row.

Redesign idea: **role cards + one grouped matrix.** Top: one card per role (name, one-line purpose, people holding it,
"View as" for owners) for each app in tabs (CIS / Booking / CRM). Below: one matrix with permissions **grouped by
area** (Content, Tenants, Spend & billing, Platform…) and **human labels** ("Publish tours" with the code in a
tooltip), sticky role headers, ✓ cells as `role="img" aria-label="Has"` and empty cells with visually hidden "No".
Booking built-ins pulled from the Booking API so all apps read the same way. Presets and custom roles (from Staff)
live here as tabs.

### A. `/admin/platform/audit` — Audit log (score 2.6)

Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-audit-1440-light-full.webp`), drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-audit-drawer-1440-light.webp`),
390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-audit-390-light.webp`).

Top issues
1. **The Action column carries no information.** The 15 newest rows all read `staff.request`; the meaning is in the
   route (`POST /admin/job-runner/retention/run`), and the Resource column repeats the route as
   `http_route /admin/job-runner/…` (shot; columns at `AuditLog.tsx:142-168`). Meaningful events
   (`staff.view_as_started`, `settings.*`) drown in request rows.
2. Who: name + truncated `admin:0059852b…` on two lines in every row; rows are ~64 px for one line of facts.
3. Filters: hand-rolled form, not in the URL (P-6); free-text "Actor (exact)" expects `admin:<uuid>`; native date
   inputs `mm/dd/yyyy` **[Q12]**; at 390 the six filters fill the first screen before any row
   (b7-audit-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-audit-390-light.webp`)).
4. The hash-chain card is good and honest, but its three sentences (chain, pre-chain rows, bypass note) sit above
   the table on every visit.
5. Drawer: 13 fields + raw JSON; no "previous / next row" and no link to the resource.

Redesign idea: **event log, not request log.** Default view "Changes" = rows whose action is not `staff.request`,
with a human event label ("Started view as Content", "Closed October bill"), the target as a link, the actor's name
(id in the drawer), and a time column; a "Requests" toggle shows the raw request rows. Filters through the kit
`FilterBar` in the URL: actor as a staff picker, action as a select of known event families, date range with
`DateField`; on phone, filters in a "Filters (2)" sheet. Chain status as one line in the header ("Chain verified up to
#8122 · details") opening the full text in a popover.

### J. `/admin/jobs` — Jobs (score 3.2; first pass covered the page)

Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-jobs-1440-light.webp`), drawer (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-jobs-drawer-1440-light.webp`).

New evidence only
1. Job drawer prints PAYLOAD, PROGRESS and RESULT as raw JSON and "by scheduler:aa-1140" **[AA-1200 Q9]**; the
   result's useful facts (e.g. `status: sampled`, `verdict: attention`) are not lifted out.
2. Load error is a hand-styled red div (`jobs/page.tsx:331-335`) instead of the kit `ErrorState` used by Staff,
   Roles, Alerts and Audit; first load is a full-page spinner (`:302`, P-5); Retry/Cancel use `window.confirm`
   (`:281`) **[M11]**; inline `<style>` keyframes for the refresh icon (`:329`).
3. Status chips are tracked caps with counts ("SUCCEEDED 10,962") **[AA-1199 Q11]**; dates `mm/dd/yyyy` **[Q12]**.

Redesign idea: keep the layout (it is the best table page of the batch); make the drawer a **summary first**
(outcome sentence, duration vs expected, cost, attempts, the 3-5 result fields the job kind declares) with the JSON
in a collapsed "Raw" section; kit `ErrorState`/`TableSkeleton` and `ConfirmModal` naming the job.

### L. `/admin/platform/alerts` — Alerts catalogue and Recipients (score 2.6)

Shots: catalogue top (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-alerts-1440-light-top.webp`), 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-alerts-390-light.webp`),
recipients (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-alerts-recipients-1440-light.webp`).

Top issues
1. **26,784 px long at 1440 and 71,262 px at 390, 10,208 words** (tall capture height in the JSON): 130 rows of
   ~150 px each, every row with description, owner, runbook, a full CloudTrail event list and a Terraform file path.
2. **Firing is not first.** "Firing now 5" is a KPI that is not a link or filter; the table is sorted by app, State
   is the last and clipped column (P-3), raw AWS states (P-4). To find the 5 firing alarms a user must know to set
   "State: Firing" in the sixth filter.
3. Tabs sit **above** the page title (`platform/alerts/page.tsx:20-25`), unlike Compliance and Jobs (tabs under the
   header): the h1 changes with the tab ("Alerts catalogue" / "Alert recipients") and the page has no stable title.
4. Recipients: write buttons for a read-only session (P-1), hard-coded caps (P-2), infra topic name in the section
   title (P-4). The empty state is clear ("No other recipients · AWS e-mails them a confirmation link").
5. Good: filters are the kit `FilterBar` in the URL; coverage gaps listed honestly; freshness per source shown.

Redesign idea: **an on-call view.** Header "Alerts" with tabs under it (Catalogue · Recipients). First block: the
firing alerts (and "no live state") as compact cards with state since, severity, runbook button; then the KPIs as
filter chips (Firing 5 · Page 29 · Gaps 6 — click = filter). The catalogue table shows 6 columns (State first,
Alert name + one-line description, App, Severity, Threshold, Change in) with one ~48 px line per row; the long
condition, event list, channel and Terraform path go in a row drawer. Default sort: firing, then page severity.

### G. `/admin/platform/settings` — Settings registry (score 3.3; first pass covered the page)

Shots: 1440 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-settings-1440-light.webp`), change dialog (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-settings-change-form-1440-light.webp`),
change dialog 390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-settings-change-form-390-light.webp`).

New evidence only
1. The change dialog is the strongest form in the batch (what it controls, raise/lower effects, example at the
   default, allowed range, required reason) — but for a read-only session it still ends in "Save and approve"
   **[first pass #15 / P-1]**; buttons are stacked full-width tracked caps "CANCEL" / "SAVE AND APPROVE"
   **[AA-1199 Q11]**.
2. Area tab and search are not in the URL (P-6), so the Alerts and Compliance links into Settings cannot open the
   right area; the 4 app tabs + 20 area tabs overflow is **[M3]**.
3. The area tab button "AI 3" shows no focus ring when tabbed to (tab-stop probe), same kit focus gap as Q5.

Redesign idea: unchanged from the first pass (areas as a left list with counts, `?app=&area=&q=` in the URL); add
"Requested by link" support so every page that names a threshold opens `/admin/platform/settings?key=<key>` with the
change dialog's explanation visible (read-only sessions see it without the form).

### C. `/admin/platform/compliance` — Compliance readiness (score 3.0; first pass covered the page)

Shots: overview (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-compliance-1440-light.webp`), controls (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b7-compliance-controls-1440-light.webp`).

New evidence only
1. Each framework card shows three numbers (Weighted %, Strict %, Reference hand assessment %) plus a red
   "−38.1 pts" delta; the reader is not told which one to act on, and the 0.0 % strict values next to 7.7 % weighted
   read as contradictions.
2. If the overview returns no frameworks, the empty state title is the **load error text** ("Could not load the
   compliance readiness", `platform/compliance/CompliancePage.tsx:395`) — a wrong state message.
3. "Refresh evidence" is offered to read-only sessions (P-1); the "Scoring settings" link is a raw `<a>` with a local
   style (`:429`) rather than the kit `LinkButton`. The kit `Toast` has no warning tone, so refresh warnings are
   shown as info (`:415` comment) — a kit gap.
4. Controls table: control ids `AAC-PRV-01` in the first column and "gap" in red for every row; requirement text
   lists laws in 5-line cells.

Redesign idea: one number per framework (**Evidenced %**, the strict one) with a small "of which stale" note and the
weighted/reference values in a tooltip; cards sorted by gap count; the Controls tab grouped by state (Gap first)
with the requirement list in the drawer. Empty state "No framework is configured yet" with a link to Scoring
settings.

## Suggested order for this batch

1. **Roles matrix accessibility** (P-section axe row): `role="img"` + text for the cells — one line in
   `RolesMatrix.tsx`, removes 144 serious nodes. S.
2. **P-1 read-only writes** together with batch 2 X-1 (kit `canWrite` + API `viewer` blocks). S.
3. **[AA-1199] additions:** Q4 also fixes the nav header target size; Q5 also covers `FormControls.tsx:55`. S.
4. **P-2 caps into Settings** (recipients, view-as). S.
5. **Staff: directory first + error in the table slot** (page S idea, part 1), P-5 loading truths. S-M.
6. **Alerts on-call view** (firing first, 6 columns, row drawer) and P-3 column priority in the kit DataTable. M.
7. **Audit log event view** with URL filters (P-6) and the label map of P-4. M.
8. **Roles cards + grouped human-labelled matrix**, presets/custom roles moved from Staff; Platform hub at the group
   root. M.
