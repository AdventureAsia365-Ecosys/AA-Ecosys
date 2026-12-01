---
id: OPS-08-s300-uiux-full-booking-admin-b1
title: "S300 full UI/UX audit: AA-Booking staff admin, batch B1 (shell, overview, personal, admin)"
description: "Page-by-page live audit of the Booking staff admin sign-in, dashboard, notifications, settings, staff, staff detail, roles and audit log: scores, axe results, top issues and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-full-inventory-booking-admin, OPS-08-s300-uiux-booking-admin]
---

# AA-Booking staff admin, batch B1: shell, overview, personal, admin

Agent: Claude Code (read-only advisory lane), 01/12/2026. Nothing was pushed, merged, deployed or written: no form was
submitted, no toggle switched, "Mark all as read" / "Deactivate" / "Change role" were not clicked.

## How the evidence was taken

- **Live Dev**, <https://booking.lumiguides.it.com>, signed in as the read-only E2E Booking admin `e2e-booking`
  (`tools/uat/lib/signin.cjs` identity `booking`, role admin, 60 capabilities; every write answers 403
  `e2e_read_only`). The first saved session died half-way (refresh rotation); it was renewed through the managed
  login's own session cookie, no e-mail code needed. Real records: staff list (20 profiles), one other staff profile
  (the shared `admin` account), the E2E profile itself.
- **Source:** AA-Booking `origin/main` **`5d995453`** exported with `git archive` to the scratchpad (the stale local
  checkout `a6c0a6b4` was not used). Paths below are under `apps/AA-Booking/frontend/`; `file:NN` = line at that commit.
- **Captures:** 1440 × 900 light for every page (full height of the shell's scroll area), 390 × 844 light (2×) for
  the seven main pages, dark for Staff and Settings. 17 key shots kept as WebP (16-194 KiB) in
  [`../shots/booking-admin/`](../shots/booking-admin/) (prefix `b1-`). Real staff names and e-mails are blurred in the
  Staff shots; the E2E identities and the shared `admin` account are left readable.
- **axe-core 4.13.0** (from `apps/AA-Booking/frontend/node_modules`), tags wcag2a/aa, wcag21a/aa, wcag22aa,
  best-practice, run on 15 captures. Raw per-capture results (violations by rule and impact, console errors, failed
  requests, load times, page heights; page text and staff ids stripped):
  [`booking-admin--b1-shell-overview-personal-admin.axe.json`](booking-admin--b1-shell-overview-personal-admin.axe.json).
- Built on the first pass ([`../../audit/booking-admin.md`](../../audit/booking-admin.md) F1-F13, README Q/M/L items)
  and the inventory ([`../inventory/booking-admin.md`](../inventory/booking-admin.md)). Known items are only
  repeated with new evidence and are tagged:
  **[AA-1199]** kit a11y quick wins Q3-Q8, Q11, Q14, Q15 · **[AA-1200]** copy Q9/Q10, Jobs issue IDs, planner search ·
  **[AA-1201]** type/spacing tokens + lint + axe/Web Vitals in CI (M1, M15) · **[1st-pass only]** first-pass item not
  in those three issues.

## Status update on first-pass F1 / inventory I1

**Fixed live.** `/pricing/agency-tiers/commercial` now opens for admin and renders its own empty state "Commercial
terms · Pick an agency · Open the Commercial panel from the Agencies tab of Agency tiers" instead of "You do not have
access" (live read, `meta.commercial_panel_live_text` in the JSON). Dev serves a frontend at or after `5d995453`.

## Batch summary

| Page | Score | axe (serious+critical, nodes) | Main new problem |
|---|---|---|---|
| `/login` | **4.0** | 0 | Copy still sells "customers" (B2C retired) |
| `/` Dashboard | **2.7** | 2 rules, 8 nodes (shell) | Two near-synonym counts disagree ("2 of 844 ready to buy" vs "Ready to sell 1"); orphan tile row |
| `/notifications` | **3.1** | 1 rule, 7 nodes (shell) | Feed text carries raw UUIDs, "(s)" plurals and UTC next to local times; 86 rows all tinted unread |
| `/settings` | **3.3** | 2 rules, 12 nodes (**critical** `aria-allowed-attr`) | Read-only fields are spans with `aria-readonly`; prefs list hides why most feed types cannot be switched off |
| `/staff` | **3.1** | 2 rules, 8 nodes (shell) | Role filter cannot select the custom role a staff member holds; 4 icon buttons per row, mostly disabled |
| `/staff/[id]` | **3.5** | 2 rules, 8 nodes (shell) | Facts repeated three times; raw action keys in Activity; Deactivate is the first control on a phone |
| `/roles` | **2.9** | 2 rules, 8 nodes (shell) | Capabilities shown as truncated raw keys; checkbox labels are API keys |
| `/audit-log` | **3.1** | 2 rules, 8 nodes (shell) | Summaries and the change grid show raw status keys and ISO timestamps |

Score = mean of the dimensions that apply (hierarchy, density/scannability, IA/wayfinding, forms, tables, states,
accessibility, responsiveness, copy, kit consistency), 1-5.

## Cross-page findings (shell and kit, this batch)

| # | Finding | Evidence | Covered by |
|---|---|---|---|
| X1 | Browser tab title is the app default "Booking · Adventure Asia" on 5 of 8 pages (Dashboard, Notifications, Settings, Staff, Staff detail): only the server-shell pages (`/roles`, `/audit-log`, `/login`) set `metadata`. Five tabs open on the same title; WCAG 2.4.2. | live `title` per capture (JSON); `app/layout.tsx:23` template `%s · Booking`; client pages `app/(staff)/page.tsx:1`, `notifications/page.tsx:1`, `settings/page.tsx:1`, `staff/page.tsx:1`, `staff/[cisUserId]/page.tsx:1` are `"use client"` with no metadata | extends Q6 **[AA-1199]** with Booking evidence (Q6 listed CIS/CRM/TP only) |
| X2 | Collapsed nav group headers are 22.3 px tall buttons: axe `target-size` (serious, WCAG 2.5.8) on every shell page, besides the known 3.21:1 / 3.80:1 contrast (7 nodes each page). | axe JSON `target-size` `button[aria-controls=…]` "220px by 22.3px"; `ui/core/NavGroup.tsx:67` | contrast = Q4 **[AA-1199]**; target size is new, same fix site (kit `NavGroup`, CIS canonical) |
| X3 | Google Fonts stylesheet refused by CSP on every page load (console error on 13 of 15 captures). | JSON `console_errors` | Q15 **[AA-1199]** (live confirmation) |
| X4 | Top-bar search placeholder promises "customers", the palette it opens says "pages and trip cases". | `ui/local/Topbar.messages.ts:13`, `Topbar.tsx:125` vs `CommandPalette.tsx:140`; every shot | new (copy) |
| X5 | The kit `KpiTile` has no link prop, so this batch alone carries three hand-made tile-link wrappers with the same raw classes (`TileLink` `app/(staff)/page.tsx:121-132`, PriceSetupCard inline `app/(staff)/_parts/MyWorkBand.tsx:209-217`, `MyWorkTileLink` `:154`, `:243`) and two hand-made pill links (`page.tsx:262-268` "View all cases", `notifications/page.tsx:189-195` "Open …"). | code | KpiTile `href` = first-pass F7 / M2 **[1st-pass only]**; the pill link (a kit `LinkButton variant="pill"` is missing) is new |
| X6 | Dev data with issue IDs and "SYNTHETIC" in names shows in staff and notification UI ("SYNTHETIC S290 AA-1177 …", "AA-835 evidence (S251)", "SYNTHETIC S253 AA-682 S3 …"). Data, not code, but it breaks "no issue IDs in UI" for anyone demoing Dev. | `b1-notifications-1440-light-full.webp`, `b1-staff-1440-light-full.webp` | same class as Q2 (TripPlanner) **[1st-pass only]**; Booking evidence new |
| X7 | Topbar on a phone shows the section ("Staff") on a detail page and truncates "Dashb…" | `b1-staff-detail-390-light.webp`, `b1-dashboard-390-light-top.webp` | first-pass F9 / M4 **[1st-pass only]** |

## Page by page

### `/login` — staff sign-in (public) · score 4.0

Shots: `b1-login-1440-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-login-1440-light.webp`),
`b1-login-390-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-login-390-light.webp`). axe: 0 violations (1440 and 390).
Load 2.2-5.7 s (fonts and background).

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 5 | 4 | 4 | – | 4 | 4 | 5 | 3 | 3 |

Top issues
1. Copy sells a retired feature: "Trip cases, proposals and customers in one place" (`app/login/page.tsx:68`); B2C
   customers were retired (root ADR 0019, inventory). New.
2. The primary action is a hand-built `<a>` with raw `h-11`, `text-[13px]`, uppercase tracking
   (`app/login/page.tsx:84-89`) instead of the kit button: it will not follow the Q11 sentence-case change
   **[AA-1199]** or the Q14 button colour fix. New instance.
3. Reason banners exist for 8 cases (`page.tsx:24-43`) but none offers the next step as a control (for
   `no_booking_role` the CIS link is only in the footer). Low.

Redesign idea: keep the single-purpose card; render the action with the kit `Button` (`asChild` link) so it inherits
the kit's casing and contrast; change the line under the title to what staff do today ("Trip cases, agency bookings,
suppliers and prices"); for error reasons put the remedy as a secondary button inside the banner ("Open CIS → Staff").

### `/` Dashboard (all roles) · score 2.7

Shots: `b1-dashboard-1440-light-full.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-dashboard-1440-light-full.webp`) (2,070 CSS px),
`b1-dashboard-390-light-top.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-dashboard-390-light-top.webp`) (3,324 CSS px total).
axe: color-contrast 7 + target-size 1 (shell only, X2). Load 7.3 s to network idle (slowest page in the batch).

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 2 | 2 | 3 | – | 3 | 4 | 3 | 3 | 2 | 2 |

Top issues (new unless tagged)
1. **Two counts that read as the same thing disagree.** Headline "2 of 844 tours ready to buy" counts
   `by_next_step.done` (`app/(staff)/_parts/MyWorkBand.tsx:186-200`); the tile under it "Ready to sell 1" is a
   different step (one step before done). Live: 841 + 1 shown, the 2 "done" have no tile. Staff will read "ready to
   buy 2" and "ready to sell 1" as a bug.
2. **Glued text in the Pipeline card**: live "27 open ·0 opened so far this month · 18 in all of last month"
   (`app/(staff)/page.tsx:430-431`, JSX drops the space before the second `<span>`). Same class as Q10
   **[AA-1200]**, new instance.
3. **Orphan tile row by construction**: Supplier answers is rendered by its own component with its own 4-column grid
   holding one tile (`page.tsx:136-171`, grid `:148`), so at 1440 it always sits alone under In progress / Proposals
   sent / Inactive staff (shot). My work and Price setup tiles also leave the 4th column empty (3 tiles in a
   4-column grid). First-pass F3 described the orphan; the cause is new.
4. Recent trip cases: 5 fixed rows with Columns button, "5 / page" selector and pager (`page.tsx:281-296`,
   `pageSizeOptions={[5]}` `:292`); all five rows "Unassigned" with the Sales column taking 120 px. Q13 **[1st-pass
   only]** (DataTable chrome on short tables).
5. Pipeline bars sum to 30 (9 + 0 + 11 + 10) while the header says 27 open: Travel includes completed cases and
   Cancelled has its own bar (`page.tsx:414-461`); nothing says so.

Redesign idea: one "Needs you now" strip at the top (only non-zero queues, late first: "23 trip checks overdue, no
owner", "1 supplier bill to approve" …, each with count, age and one action), then a single **Price setup** line with
a segmented bar (`Needs hotels 841 · Ready to sell 1 · Live 2`, one vocabulary), then the sales block as two columns:
left "My queue" (the user's cases), right "Pipeline" with an explicit "of which completed" legend; Recent cases as a
5-row light list without table chrome. Tiles use kit `KpiTile href` (X5) in an `auto-fill` grid so no row orphans.

### `/notifications` — all notifications (all roles) · score 3.1

Shot: `b1-notifications-1440-light-full.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-notifications-1440-light-full.webp`)
(20 rows = 3,005 CSS px; 5,208 at 390). axe: shell only. Live: 86 unread.

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 3 | 4 | 3 | 5 | 4 | 3 | 2 | 3 |

Top issues
1. **Raw identifiers in staff text** (backend copy): "Tour withdrawn: trip plan 07d2d49d", "Tour
   000e3340-d9f5-4b7b-8609-4cdaa9c272dc is served again" — `tour_label()` falls back to the full source key when the
   title is gone (`backend/app/catalog/lifecycle.py:195-197`, `:251`, entity label `tour {id[:8]}` `:307`). New
   (Q10 **[AA-1200]** covered the same pattern in CRM only).
2. **Mixed time zones and plural hacks in one row**: header "24 Nov 2026, 15:27" (local) vs body "1 line(s) need an
   accept or decline by 25 Nov 2026, 08:27 UTC" (`backend/app/b2b/desk.py:134`). The contract text "…or what it prices
   stops selling" reads as a typo (`backend/app/supply/contract_expiry.py:121`). New.
3. **Every unread row is tinted and has a gold left border**, so with 86 unread the whole page is one colour and the
   tint carries no signal (`notifications/page.tsx:168-171`). No grouping by day or by type; three near-identical
   "B2B on-request lines on TC-0000xx" rows in a row. New.
4. Long titles push the type pill and the time onto a second line inside the text column, so the time sits left on
   some rows and right on others (contract rows in the shot; `page.tsx:175-183`, `flex-wrap`). New.
5. "MARK ALL AS READ" uppercase header button (Q11 **[AA-1199]**); "Open …" is a hand-made pill link (X5).

Redesign idea: an inbox, not a feed. Left: type facets with counts ("B2B on request 6", "Trip check due 4",
"Contract ending 3" …) replacing the Type select; main list grouped under day headers ("Today", "Yesterday", "24 Nov"),
compact one-line rows (icon · title with the record code as a link · relative time) with the message on hover/expand;
unread = bold title + dot only (no row tint); bulk "Mark these read" for the current facet. Backend messages use the
record's human label (last known tour title, else "a tour no longer in the catalog") and staff-local times.

### `/settings` — General / Sign-in & security / Notifications (all roles) · score 3.3

Shots: `b1-settings-general-1440-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-settings-general-1440-light.webp`),
`b1-settings-general-1440-dark.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-settings-general-1440-dark.webp`) (dark of the batch),
`b1-settings-notifications-1440-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-settings-notifications-1440-light.webp`).
axe: **critical `aria-allowed-attr` 5 nodes (General) / 6 nodes (Security)** + shell.

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 4 | 3 | 3 | – | 4 | 2 | 4 | 3 | 3 |

Top issues
1. **Read-only values are a styled `<span aria-readonly="true">`** (`settings/page.tsx:122-127`): `aria-readonly` is
   not allowed on a generic element (axe critical, every field on two tabs), the label is a sibling span with no
   association, and the lock icon's `aria-label` is announced inside the value. New.
2. **Notification preferences hide the rule**: the tab lists 7 switchable types (backend `STAFF_TYPES`,
   `backend/app/notifications/service.py:25-36`), while the feed shows ~20 other types (Trip check due, Bill approved:
   pay it, Contract ending soon … `ui/booking/notifications.ts:17-32`) that are deliberately not switchable
   (`service.py:37-39`). The page never says so, so a user looking for "Trip check due" finds nothing. Two of the 7
   rows describe the retired B2C flow ("A customer sent an inquiry from TripPlanner", "A customer approved a proposal
   version", `settings/page.tsx:73-76`). New.
3. **Glued link** "(a tour may have its own).Agency billing › Settings" (`settings/page.tsx:369-373`: no `{" "}`
   before the `Link`, unlike `:356`). Q10 class **[AA-1200]**, new instance.
4. `Block` and `ReadOnlyField` are page-local (`settings/page.tsx:100-132`); the two-column settings block is a
   pattern CIS and the CRM also need (first-pass M3 settings layout) **[1st-pass only]**.
5. Dark theme: complete, no light flashes (shot).

Redesign idea: keep the Figma two-column layout but make it a kit `SettingsSection` + `ReadOnlyValue` (a `<dl>` with
`<dt>`/`<dd>`, lock icon `aria-hidden`, "Managed in CIS" as visible text). Notifications tab in two groups: "You
choose" (the 7 switches, B2B wording) and "Always on: work items" (a read-only list of the other types with one line
on why). Commercial defaults as a small `<dl>` with "Change on Pricing › Policy" links aligned right.

### `/staff` — staff list (A) · score 3.1

Shots: `b1-staff-1440-light-full.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-staff-1440-light-full.webp`),
`b1-staff-1440-dark.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-staff-1440-dark.webp`),
`b1-staff-390-light-top.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-staff-390-light-top.webp`) (5,655 CSS px at 390).
axe: shell only. Live: 20 profiles (admin 10, contracting 6, finance 2, sales 1, custom 1), 9 inactive.

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 3 | 3 | 3 | 3 | 4 | 3 | 2 | 4 | 3 |

Top issues
1. **The Role filter cannot select custom roles**: options come from the built-in `STAFF_ROLES` only
   (`staff/page.tsx:126`, `lib/rbac.ts:11`); live, one active member holds "Product, ops & accounting"
   (`custom_product_ops_accounting`) and cannot be filtered (live select options in the JSON `staff-1440-light`
   capture). New.
2. **Four icon-only buttons per row, three of them usually inert**: View (duplicates the row click), Change role
   (disabled on 11 of 11 active rows with a CIS role or self), Sign-in in CIS, Deactivate (`staff/page.tsx:61-98`).
   The "Sign-in & invites in CIS" button is a hand-made `<a>` with raw `h-8 w-8` classes (`:77-86`) next to kit
   `IconButton`s. New.
3. **The CIS link is offered twice** above the table (header action `:106` and the banner `:108-113`), and the banner
   paragraph repeats the page description. New.
4. User column truncates every e-mail ("e2e-booking-staff@e2e-mail.l…") while CIS role and Last seen have spare width
   (Q13 **[1st-pass only]**). Three full-width KPI tiles for numbers the table and filter already give.
5. Phone: each card is 5 label/value rows + 4 icon buttons (~230 CSS px per person), Columns and CSV buttons are kept
   on the phone; the Inactive KPI tile orphans on its own row (M4 **[1st-pass only]**).

Redesign idea: a compact directory table: Person (name, e-mail on a sub-line, never truncated before other columns) ·
Booking role (pill, custom roles included in the filter from `/booking/staff-roles`) · Status · Last seen · a single
`RowMenu` (Change role / Deactivate / Open in CIS). Replace the banner and three KPI tiles by a filter chip row with
counts ("All 20 · Active 11 · Inactive 9 · By role …"), one "Manage staff & invites in CIS" header action. Phone:
two-line cards (name + status, role · last seen) with the menu.

### `/staff/[cisUserId]` — staff detail (own for all, any for A) · score 3.5

Shots: `b1-staff-detail-1440-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-staff-detail-1440-light.webp`),
`b1-staff-detail-activity-1440-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-staff-detail-activity-1440-light.webp`),
`b1-staff-detail-390-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-staff-detail-390-light.webp`). Record: the shared
`admin` profile; also opened the E2E user's own profile. axe: shell only.

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 3 | 4 | – | 4 | 5 | 4 | 3 | 3 | 3 |

Top issues
1. **The same facts three times**: role (header pill, Booking access, CIS account), status (pill, Booking access),
   created ("Since 14 Oct 2026" and "Profile created"), last seen (header and Booking access) (`staff/[cisUserId]/page.tsx:96-108`,
   `:160-171`); the two cards fill 40 % of the screen at 1440 (shot). New.
2. **Raw keys in the Activity tab**: a row with no summary shows the action key ("PROVISIONED staff.provisioned",
   `page.tsx:256`: `a.summary ?? a.action`, not translated); "Assigned as" prints the raw assignment role with
   `capitalize` (`:201`). New.
3. **Destructive action leads on the phone**: the red Deactivate button is the first control under the name, before
   tabs and content (390 shot); at 1440 it sits left of the primary action. New.
4. Third way to render an audit entry (here a pill + text list `:250-263`; Audit log `AuditRow`; dashboard none) and a
   hand-made skeleton (`:241` `animate-pulse` div instead of `SkeletonBar`). Kit duplication, new.
5. States are good: 404 "profile not found", 403 "Only an admin can view another staff profile" with "Open my profile"
   (`:62-84`).

Redesign idea: the kit `RecordLayout` proposed in L3 **[1st-pass only]**: header = name, role pill, status, e-mail;
one fact strip (Booking role · Status · Last seen · Since · Open assignments); tabs Assigned cases / Activity; the CIS
account card collapses into a single "Managed in CIS" line with the link. Danger actions move into a header
`RowMenu` ("More ▾ → Deactivate…") with the kit confirm. Activity reuses the Audit log row component filtered by actor.

### `/roles` — custom staff roles (A reads, owner writes) · score 2.9

Shot: `b1-roles-1440-light.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-roles-1440-light.webp`). Viewer is admin, not owner, so
the editor (New role / Edit / Archive) is hidden and was reviewed from code. axe: shell only.

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 3 | 3 | 2 | 4 | 4 | 3 | 2 | 3 |

Top issues
1. **Capabilities are unreadable**: built-in roles show a comma list of API keys truncated at 480 px
   ("addon.approve, addon.read, addon.write, agency_billing.read, agency…", `roles/_parts/RolesView.tsx:204-211`); the
   full list is only in a `title` tooltip (not keyboard or touch reachable). Custom roles show "25 capabilities"
   (`:162-168`). An admin cannot answer "what can Finance do?" from this page. New.
2. **The editor labels checkboxes with API keys** (`c.name`, `RolesView.tsx:352-357`), grouped only by key prefix
   (`groupCapabilities`); the "Code" field asks the owner to type `custom_…` with the rule in a hint (`:327-328`). New.
3. Owner-only page features are invisible to the admin who reads it: no hint where "View as" or editing would appear
   (`:100-103`, `:117-119` text only). Low.
4. Columns button and pager on a 1-row and a 5-row table (Q13 **[1st-pass only]**); the custom role code repeated
   in mono under its name (`:154-157`).

Redesign idea: a **capability matrix**: rows = capability areas in plain words (Trip cases, Proposals, Suppliers,
Pricing, Agency billing, Staff …) expandable to actions (View / Change / Approve), columns = roles (5 built-in +
custom), cells ✓ / — / "approve" badge; a custom role column is editable in place for the owner (approve cells
locked with the reason). The plain-word labels live in the kit/Booking message files next to the capability list, so
CIS can reuse the same matrix for its roles.

### `/audit-log` — audit log (A) · score 3.1

Shots: `b1-audit-log-changes-1440-light-top.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-audit-log-changes-1440-light-top.webp`)
(first row expanded), `b1-audit-log-390-light-top.webp` (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/booking-admin/b1-audit-log-390-light-top.webp`).
50 rows = 5,121 CSS px at 1440, 6,741 at 390. axe: shell only.

| Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit |
|---|---|---|---|---|---|---|---|---|---|
| 3 | 2 | 4 | 4 | 2 | 5 | 4 | 2 | 2 | 3 |

Top issues
1. **Raw values everywhere staff read**: summaries "pre_departure -> on_trip (automatic: travel dates, 2026-12-01)",
   "B2B hold of 1 lines until 2026-12-03T00:12+00:00", "notified staff about 0 trip case(s), 1 plan(s)"; the change
   grid prints field keys and raw values (`status`, `pre_departure` → `on_trip`) (`AuditLogView.tsx:231`, `:262-273`;
   the summaries are written by the backend). New.
2. "BySystem" still glued (`AuditLogView.tsx:233-241`) — Q10 **[AA-1200]**, live confirmation on origin/main.
3. **Pairs of system rows drown human changes**: on 01/12 the first screen is 9 hold Placed/Released pairs "by
   System" although the text says "released by the agency"; no way to hide system rows or group by record. New.
4. The change grid is a hand-made `role="table"` of divs (`:256-275`) — a third table implementation next to
   `DataTable` and `LightTable`. New (kit).
5. Record ids in mono ("hold 1e629798", "tour 07d2d49d") with no human label (Q10 class, first-pass F10
   **[1st-pass only]** for the layout).

Redesign idea: default desktop view is a dense table (Time · Who · Action · Record · Summary), grouped under day
headers, with a "Show system changes" toggle (off by default) and "group by record" to fold Placed/Released pairs; the
row expands to a before/after diff rendered by one kit `ChangeDiff` component that maps field keys and enum values
to labels (the same component the staff Activity tab and the CIS audit pages use). Backend summaries keep data
values out of the sentence (time and status labels come from the UI formatter).

## Role notes (from code, not opened as each role)

- **CC (content_creator)** on `/`: My work hides, `CatalogDashboard` shows a two-sentence card and a CIS link
  (`app/(staff)/page.tsx:520-532`): the only dashboard content for that role. A list of the catalog pages they can open
  (Trip plans, Destinations, Countries) would make the page worth opening.
- **F (finance)** on `/settings`: sees Commercial defaults with the Agency billing link (`agency_billing.read`);
  **CC** does not see the block at all (`settings/page.tsx:144`, `:199`), correct per S280.
- **Every non-admin** opening `/staff/<someone else>` gets the 403 state with "Open my profile"; the sidebar has no
  "My profile" entry (the avatar goes to `/settings`), so their own staff page is reachable only from that state.

## Fix list for this batch (new items only)

| Item | Where | Size |
|---|---|---|
| Page `metadata` (or a `usePageTitle`) on the 5 client pages; kit `PageFrame` sets `document.title` (Q6 path) | Booking pages + kit | S |
| Nav group header ≥ 24 px target (with Q4) | kit `NavGroup` (CIS canonical, sync) | S |
| One price-setup vocabulary on the dashboard; dedupe Supplier answers into the main tile grid; `auto-fill` tile grid | `MyWorkBand.tsx`, `app/(staff)/page.tsx` | S |
| Spaces: Pipeline header, Settings deposit help, Audit "By" | 3 lines | S |
| `ReadOnlyValue` as `<dl>` (no `aria-readonly` on spans) | kit + Settings | S |
| Settings › Notifications "Always on" group; B2B wording of the 7 help lines | `settings/page.tsx` | S |
| Role filter from the staff-roles list (custom roles included) | `staff/page.tsx` | S |
| Staff row actions → `RowMenu`; drop duplicate CIS banner | `staff/page.tsx` | S |
| Capability labels in plain words + matrix view | Booking `staff-roles` messages, Roles page | M |
| Human labels in backend notification and audit summaries (tour title fallback, local time, no `(s)`, no ISO) | Booking backend (`lifecycle.py`, `desk.py`, audit writers) | M |
| Kit `ChangeDiff` + `LinkButton` pill variant; reuse in Activity and Audit log | kit + 2 pages | M |
| Rename Dev synthetic records without issue IDs (data) | Dev data, seed scripts | S |

## Not checked

Write flows (Change role, Deactivate/Activate, Mark read, preference switches, role editor, View as): stopped before
the action by design. Loading and error states were read from code, not forced live. `/staff` and `/roles` as a
non-admin (no read-only non-admin E2E identity in this lane). Web Vitals were not measured (load times in the JSON are
time to network idle from a WSL2 host, indicative only).
