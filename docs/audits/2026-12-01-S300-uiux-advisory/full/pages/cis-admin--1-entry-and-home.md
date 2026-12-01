---
id: OPS-08-s300-uiux-full-cis-admin-1-entry-and-home
title: "S300 full UI/UX audit: AA-CIS admin, batch 1 (Entry and Home)"
description: "Page-by-page audit of the seven entry and Home pages of the AA-CIS admin (sign-in, bare root, My work, Ecosystem status, App health, Reports, Data coverage): live captures at 1440 and 390, two dark pages, axe on each, code read, scores on ten heuristics, top issues and one redesign idea per page."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin, batch 1: Entry and Home (S300 full audit)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live** on `https://aa-cis.lumiguides.it.com`, 01/12/2026 09:05-09:20 (UTC+7), signed in twice as the Dev E2E CIS
  admin `e2e-cis-admin@` (built-in `admin`, `read_only: true` per `GET /api/admin/session`; e-mail code read from the
  mailbox under the MFA admin profile, never printed). Fresh sign-ins only: the shared state file
  `tools/uat/work/dryrun/.state-cis-admin.json` was not loaded, so its refresh token was not rotated. One browser at a
  time, closed after each pass; state kept in memory.
- **No writes.** No form was submitted. Clicks were limited to: "Sign in with company email", the My work "Nothing
  waiting in 5 queues" toggle (local state), and one Reports row (opens the drawer, GET only). "Generate now" in the
  Reports drawer was **not** pressed (it queues a `report_generate` job). Redirects were traced with `maxRedirects: 0`
  GET requests.
- **Captures:** 7 routes × 1440 light; 390 light for login, My work, Overview, App health, Reports, Data coverage;
  1440 dark for App health and Data coverage; the Reports drawer and the My work expanded state; full-length shots of
  the inner scroller (`main.aa-admin-main`). axe-core **4.14.0** with `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`,
  `wcag22aa` (the first pass ran 2.1 AA only, so the 2.2 rule `target-size` and the 2.5.3 rule
  `label-content-name-mismatch` are new evidence here). Compact results:
  [cis-admin--1-entry-and-home.axe.json](cis-admin--1-entry-and-home.axe.json). Key shots:
  `../shots/cis-admin/b1-*.webp` (the worker host name is masked on the App health shots: public repo).
- **Code:** AA-CIS-App `origin/main` `23c73bc81` (read with `git show`; the local checkout is 21 commits behind and
  untouched). Paths below are relative to `apps/AA-CIS-App/frontend/` unless they start with `api/`.
- **Builds on** the first pass ([../../audit/cis-admin.md](../../audit/cis-admin.md), findings #1-#20) and the README
  plan ([../../README.md](../../README.md) §5). Items already filed are tagged and not argued again:
  **[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** planner search, issue ids in Jobs,
  copy (Q9, Q10), **[AA-1201]** type/spacing tokens, lint, axe and Web Vitals in CI. README items not yet filed carry
  their README number (M5, M9, first pass #5, #12, #15, #19, #20).

## axe summary (by rule and impact)

| Capture | Violations (rule, impact, nodes) |
|---|---|
| `/login` 1440 / 390 / `?error=` | `color-contrast` serious 3: subtitle and helper `#8B9BB4` on white 11 px **2.82:1**, button text white on `#DB9628` **2.49:1** **[AA-1199 Q14]** |
| Every signed-in page, 1440 (light and dark) | `color-contrast` serious 9 = sidebar group titles 9.5 px `#6E7681` on `#1F2933` 3.21:1 (dark 3.8:1) **[AA-1199 Q4]**; **`label-content-name-mismatch` serious 6 (new, K-1)**; **`target-size` serious 1 (new, K-2)** |
| Every signed-in page, 390 | `label-content-name-mismatch` serious 4 (new, K-1); My work 390 also `color-contrast` 1 = bottom-nav active label gold 2.49:1 **[AA-1199 Q3]** |
| Overview 1440 / 390 | + `aria-hidden-focus` serious 5 (resource sparklines `status-res-*`) **[AA-1199 Q14]** |
| `/` (lands on Upload) | + `label` critical 1 (Max tours per file), `select-name` critical 3 (country / file filters) — Upload belongs to batch 3, listed only because `/` lands there |

Page-level (outside the shell) violations on My work, App health, Reports, Data coverage: **0** (second pass with all
nodes, `fullPass.pageLevelViolations` in the JSON). What axe cannot see: the 145 gold drill icons on Data coverage
(`rgb(219,150,40)` SVG on white, 2.49:1 < 3:1 for non-text, WCAG 1.4.11; `data-coverage/page.tsx:295`). No horizontal
overflow on any capture at 390. Every tab is titled "AA-CIS", `/login` has no `h1` **[AA-1199 Q6]**; Google Fonts CSP
error on every page **[AA-1199 Q15]**.

## Batch scores (1-5)

| Page | Hier. | Density | IA | Forms | Tables | States | A11y | Resp. | Copy | Kit | **Avg** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `/login` | 3 | 4 | 2 | 3 | n/a | 4 | 2 | 4 | 3 | 2 | **3.0** |
| `/` (redirect) | n/a | n/a | 1 | n/a | n/a | n/a | n/a | n/a | n/a | 3 | **2.0** |
| `/admin/my-work` | 3 | 2 | 3 | n/a | n/a | 4 | 3 | 4 | 4 | 4 | **3.4** |
| `/admin/overview` | 3 | 1 | 2 | 3 | 4 | 4 | 2 | 2 | 2 | 3 | **2.6** |
| `/admin/platform/apps` | 3 | 3 | 2 | n/a | 2 | 4 | 3 | 4 | 2 | 3 | **2.9** |
| `/admin/reports` | 3 | 3 | 3 | 3 | 3 | 4 | 3 | 3 | 2 | 4 | **3.1** |
| `/admin/data-coverage` | 2 | 1 | 3 | n/a | 3 | 4 | 2 | 2 | 2 | 2 | **2.3** |

## Cross-page findings (kit or shell, fix once)

**K-1. Accessible names do not contain the visible label (new, WCAG 2.5.3 Label in Name, level A).** axe
`label-content-name-mismatch` on 6 shell controls at 1440 and 4 at 390, on every page: the sidebar logo
(`aria-label` "Adventure Asia CIS Admin — go to your start page", `_kit/Sidebar.tsx:116-118`), the search pill
("Open global search" vs visible "Search tours, tenants, jobs…", `_kit/Topbar.tsx:79-80`), EN / VI
(`_kit/core/LangSwitch.tsx:33`), Notifications (`Topbar.tsx:226`), the account button ("Account menu" vs visible
"E2E CIS admin", `Topbar.tsx:310`), bottom-nav "Review" with its badge. A speech-input user says "click Search tours"
or "click E2E CIS admin" and nothing happens. Do: start each name with the visible text ("Search tours, tenants, jobs
(Ctrl K)", "E2E CIS admin, account menu"), in the kit shell, synced to all apps. Not in AA-1199.
https://www.w3.org/WAI/WCAG22/Understanding/label-in-name.html

**K-2. Sidebar group toggles are 22.3 px tall (new, WCAG 2.2 2.5.8 Target Size, AA).** axe `target-size` on the open
group's toggle (208 × 22.3 px) on every page; `_kit/core/NavGroup.tsx:66` `padding: "0 10px 8px"`. Do: min height
32 px (as the items, `Sidebar.tsx:293` `padding: "8px 10px"`), together with the AA-1199 Q4 size/contrast change of the
same component. https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html

**K-3. Sidebar items are buttons, not links (new).** `NavItem` renders `<button onClick … router.push>`
(`_kit/Sidebar.tsx:283-286`, `:86`); the first 10 Tab stops on My work are all `BUTTON` (JSON `tabs`). Staff cannot
middle-click, Ctrl-click or "Copy link" a nav item, although the first pass found they work with Spend, Jobs and
Tenant 360 side by side. Do: kit `NavItem` = Next `<Link href>` with `aria-current="page"` (already set), keep the
external-app branch as `<a target="_blank">` (it already is, `Sidebar.tsx:270-274`). Same for the logo
(`Sidebar.tsx:116`).

**K-4. A deep link is lost at sign-in (new).** Without a session every admin page redirects to a bare `/login`
(`proxy.ts:135`, `:143`, `:262`, `:271`: no `next`), and the Cognito callback always sends
`POST_LOGIN_PATH = "/admin/dashboard"` (`lib/cognitoRoutes.ts:87`, `lib/staffSession.ts:25`), which then redirects to
the landing page. A link to `/admin/reports` pasted in chat opens My work after sign-in. The refresh route already
has a safe `next` (`lib/cognitoRoutes.ts:170-175` `safeNextPath`). Do: carry `next` through `/login` → the PKCE
`state` → the callback (same `safeNextPath` check), so sign-in returns to the page asked for.

**K-5. `KpiTile` prints raw numbers (new).** My work shows "Place cards to review **4859**" while every other count
in the admin is grouped ("24,253", "37,362"): shot
b1-my-work-1440-light-full.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-my-work-1440-light-full.webp`); `my-work/page.tsx:145`
passes a number, `_kit/core/KpiTile.tsx:99-105` renders it as is. Do: `KpiTile` formats `number` values with the
kit `useFormat` number formatter (one place, all apps).

**K-6. The same queue has three numbers on screen at once (new).** The sidebar badge on AA Catalogue / Review says
**73**; My work's tile "Review Queue: ready to review" says **25** and "Held by policy" **48** (not counted);
Data coverage says "Written, waiting in Review Queue" **73** and "Review Queue rows pending" **80**
(b1-my-work-1440-light-full.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-my-work-1440-light-full.webp`),
b1-data-coverage-1440-light-mid.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-data-coverage-1440-light-mid.webp`), JSON `rows`). 25 + 48
= 73, so each is right, but no label says which definition it uses. Do: one count definition per queue in
`lib/myWork.ts` used by the nav badge and My work alike (the badge = the actionable count, 25), with "48 held by
policy" as a secondary line.

**K-7. Page names differ between nav, breadcrumb and `h1` (new instances of first pass #12).** Nav and Topbar say
"App health", the page `h1` says "Apps" (`platform/apps/messages.ts:9`); sign-in says "CIS Internal", the sidebar
"Adventure Asia CIS ADMIN", the tab "AA-CIS". Do: the kit `PageHeader` title comes from the `adminIa` label by default
(one source), and the product name is one string in the kit brand file.

## Page by page

### 1. `/login` — Staff sign-in

Shots: b1-login-1440-light.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-login-1440-light.webp`),
b1-login-390-light.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-login-390-light.webp`). 23 words, one focusable element, DCL 0.96 s.
Legacy password form off (only the company e-mail button renders). `?error=session_expired` shows "Your session has
ended. Please sign in again." with `role="alert"` (good, `LoginForm.tsx:142`).

Top issues:
1. Contrast and missing `h1`/title **[AA-1199 Q6, Q14]**; uppercase button **[AA-1199 Q11]**.
2. Deep link lost after sign-in (K-4). This is the first screen of every shared link.
3. One-off component: the primary action is a hand-styled `<a>` with raw `padding: 12`, `fontSize: 13`,
   `background: var(--brand-gold)`, `color: "white"` (`LoginForm.tsx:122-125`) beside a kit `Button` for the disabled
   variant (`:128`). The kit has no "link styled as primary button"; this is why the contrast bug lives here and not in
   the kit. Card is a raw 380 px box with `padding: 40` and `fontSize: 11` text (`:108-117`).
4. Copy: the product is "CIS Internal" (not the name used anywhere else, K-7); the helper names the auth host
   `staff-auth.lumiguides.it.com` (useful for phishing awareness, but it reads as a technical note; say "a page of
   Adventure Asia (staff-auth…)" or drop it). Legacy-form labels are not tied to inputs (`<label>` without `htmlFor`,
   `:152`, `:163`) and the stale comment says login lands on "Overview" (`:95-99`): only matters if the flag is
   turned on, but the form would then fail axe `label`.

Redesign idea: a centred kit `AuthCard` (shared with Booking and CRM sign-in): `h1` "Sign in to AA CIS admin",
one kit primary `Button as="a"` (dark ink on gold or `accent-deep` fill), a 13 px body line "We e-mail you a
one-time code", the error `Alert` above the button, `document.title = "Sign in · AA CIS admin"`, and the `next`
target kept. The legacy form, if ever on, uses kit `Field` (label + error wiring).

### 2. `/` — bare root

Evidence (redirect trace in the JSON): without a session `/` → 307 `/admin/upload` → 307 `/login` (two hops). With the
admin session `/` → 307 **`/admin/upload` (200)**: the admin lands on Upload (S0), not My work
(b1-root-lands-on-upload-1440-light.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-root-lands-on-upload-1440-light.webp`)), while `/admin`
→ `/admin/my-work` and `/admin/dashboard` → `/admin/my-work` are right. Code: `app/page.tsx:5`
`redirect("/admin/upload")`. Roles without Upload (viewer, customer_success, support, finance, ai_ops) take a second
hop through `proxy.ts:185` `landingPage(subject)` (code read; those roles were not signed in). The sidebar also opens
the AA Catalogue group instead of Home.

Top issues: wrong landing for admin and content roles; double redirect for five roles; stale IA comment "admin lands on
Overview" (`lib/adminIa.ts:67`).

Redesign idea: delete `app/page.tsx` and let `proxy.ts` treat `/` like `/admin` (`adminRoot`, `lib/rbac.ts:436`
`adminRootTarget`): one hop to the role's landing page, or `/login` with `next`. Add `/` to the existing
landing-page test (`lib/rbacCaps.test.mjs`).

### 3. `/admin/my-work` — My work (landing page)

Shots: b1-my-work-1440-light-full.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-my-work-1440-light-full.webp`),
b1-my-work-390-light-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-my-work-390-light-top.webp`). 160 words, 4 bands, 6 tiles with work
+ "Nothing waiting in 5 queues", main scroll height 1,306 px for six numbers. DCL 0.31 s. Error, empty and skeleton
states all present (`my-work/page.tsx:40-42`, `:87-92`).

Top issues:
1. Still mostly empty width (first pass #20): each band is a full-width card holding 1-2 tiles of 264 px (JSON
   `tiles`); at 1440 the fourth band starts below the fold.
2. Every non-zero count is in the warning tone (`valueTone="warning"`, `my-work/page.tsx:146`), so 25 items waiting
   since 8 Oct and 1 draft since 25 Oct look equally urgent; age, the real urgency signal, is small grey text. No SLA
   threshold exists to decide "late" (standing rule: thresholds editable in admin settings).
3. What a tile counts lives only in the link's `title` (`my-work/page.tsx:142`): invisible on touch and to keyboard
   users, and it carries raw filter values ("status: auto_checked", JSON `tiles[].title`).
4. K-5 (`4859`), K-6 (25 vs 73), nav order: Overview is listed before the landing page My work (`lib/adminIa.ts:66-68`).
5. "Booking: My work" is a text link in the header actions (`my-work/page.tsx:63`) although it is one more queue.

Redesign idea: a **single work list** instead of tile bands. One kit `DataTable` (compact, no toolbar) with rows =
queues: name + one-line "what it counts", count, oldest age, an "Overdue" chip when the age passes a per-queue SLA
setting (`cis.my_work.sla_days.<queue>`, Platform › Settings), and an "Open" link; sorted by overdue then age.
"Needs your approval" and "Platform" stay as row groups; "Keep an eye on" becomes a collapsed group under the list;
Booking's queue is a row with an external-link icon. Phone: the same list in card mode (title, count, age). The page
answers "what do I do first" in the first screen.

### 4. `/admin/overview` — Ecosystem status

Shots: b1-overview-1440-light-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-overview-1440-light-top.webp`),
b1-overview-390-light-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-overview-390-light-top.webp`); full page in the first pass
(`../../shots/cis-admin/01-overview-1440-light-full.png`). Density, change markers, incident text and phone filters
are first pass #5 / README **M9**; not repeated. New measurements and issues:

1. It grew: **4,665 words** (first pass 4,350), 17 `h2` sections, **168 focusable elements** in `main`, main scroll
   height **15,952 px** at 1440 and **40,645 px** at 390 ("Drill down" heading at y 40,645, JSON `overview-390`). 564
   text nodes under 12 px at 1440, 1,327 at 390 (220 at 9 px) **[AA-1201]**.
2. Issue ids on the status page from test data: the two top incidents read "Drill: SYNTHETIC **AA-1198** push drill A
   (open)" / "… B (snoozed first)", and the snooze reason "SYNTHETIC AA-1198 live check" (shot 1440). The E2E evidence
   spec writes these titles into Dev (`tests/e2e/admin-evidence/incident-live.spec.ts:29`
   `` `SYNTHETIC AA-1198 live check incident ${STAMP}` ``). Not the Jobs case of **[AA-1200]**; extend its scope: test
   fixtures name the drill, not the issue, and synthetic incidents are hidden by default (a "Show drills" filter).
3. App status is shown twice: the Overview "Apps" section and the App health page apply "the same rule"
   (`platform/apps/AppsBoard.tsx:21-23`); see page 5.
4. The header "Refresh" is a `ghost` md button (`overview/page.tsx:182`) while My work, App health, Reports and Data
   coverage use `secondary` sm with an icon: four Home pages, two looks **[AA-1199 Q11]** for the case, the variant is
   new.
5. Stale-data handling is good (live/paused chip, `aria-live` verdict "9 things need you · 1 set aside", auto refresh
   paused on hidden tab): keep.

Redesign idea (adds to M9): split the page into **three tabs in the URL** — "Now" (verdict, incidents, apps with
health + SLO, default), "Trends" (golden signals, what changed, cost, AI, capacity) and "Reference" (services and
data, external checks, sources and freshness, events, drill-down links) — so the default view is one screen at 1440
and about three at 390. App health folds into "Now" as a per-app drawer (page 5). Synthetic drills are filtered out
of the verdict count unless "Show drills" is on.

### 5. `/admin/platform/apps` — App health

Shots: b1-app-health-1440-light-full.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-app-health-1440-light-full.webp`),
b1-app-health-1440-dark-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-app-health-1440-dark-top.webp`),
b1-app-health-390-light-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-app-health-390-light-top.webp`). 509 words, 4 app cards + a
Frontends card, scroll height 1,979 px (3,159 px at 390). Dark mode reads well. Skeleton, error and "refresh failed"
states present (`AppsBoard.tsx:108-118`).

Top issues:
1. Duplicate of the Overview Apps section, and the IA comment already says it is temporary ("until the Home health
   strip replaces it", `lib/adminIa.ts:69`).
2. Cards of very different heights in a 3-column grid: the TripPlanner card carries a 5-column stage-caps table in a
   one-third column that needs sideways scrolling ("Scroll sideways to see every column", stage cap column cut to
   "non com cap"), and the CRM card a 5-column jobs table that overflows its card
   (full shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-app-health-1440-light-full.webp`); `TpStageCaps.tsx`, `AppsBoard.tsx:475-492`).
3. No headings: card titles are `<span>` (`AppsBoard.tsx:238`), so the page has an `h1` and zero `h2` (JSON `h2: []`);
   screen-reader users cannot jump between apps.
4. Copy: "The **three** web frontends (Vercel)…" above **four** links (`platform/apps/messages.ts:91`; and at least the
   CRM web runs on ECS, not Vercel, per the workspace map); "CRM JOBS (CRM.JOB)" puts a table name in a heading (`messages.ts:69`); a sentence in a pill "A
   REACHED CAP STOPS THE AI (DEV SPEND RULES)" (new instance of first pass #8); oldest queued age in raw seconds "0 s"
   (`AppsBoard.tsx:490`); numbers formatted with a hard-coded `en-US` (`AppsBoard.tsx:362-364`) instead of `useFormat`.
5. The worker id shows the private EC2 host name (`AppsBoard.tsx:333-336`): fine for admins, noise for the reader and
   unsafe to screenshot into the public repo (masked here). Show "worker 1 · rev 900 · 0 running" with the full id in a
   copy button.
6. One-off card / field layout (`cardStyle`, `Fields`, `noteStyle`, 12.5 px, `AppsBoard.tsx:142-210`) rather than kit
   `Section` + a kit description list.

Redesign idea: **one table, one drawer.** App health becomes a kit `DataTable` with one row per app (status pill,
health, ready, running commit, schema, requests 24 h, 5xx, p95, alarms) — the four apps compare in one glance — and
a row click opens a kit `Drawer` with the app's detail (CIS workers and deploy gate, CRM job backlog, TripPlanner stage
caps as full-width tables, Frontends links). The same drawer opens from the Overview "Apps" section, so the separate
nav item can go once the Overview "Now" tab ships.

### 6. `/admin/reports` — Reports

Shots: b1-reports-1440-light-full.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-reports-1440-light-full.webp`),
b1-reports-drawer-1440-light.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-reports-drawer-1440-light.webp`),
b1-reports-390-light-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-reports-390-light-top.webp`). 66 reports, 25 rows per page,
5 KPI tiles, filters in the URL, DataTable with saved views, drawer with runs and rendered Markdown. DCL 0.30 s.
In-page breadcrumb "Platform / Overview / Reports" vs Topbar "Home / Reports" is first pass #12 (README M5).

Top issues:
1. **Read-only session sees "Generate now".** The session is `read_only: true`, yet the drawer footer shows the
   primary "Generate now" button (JSON `generateVisibleReadOnly: true`; shot drawer). `ReportsBoard.tsx:242`
   `canRun = can(role, "ops.write")` checks the role only. Same root cause as first pass #15 (Platform settings
   "Change"): the kit identity hook's `canWrite` should include the read-only flag; here is a second page to cover.
   Also no confirm and no cost line before a write that queues a job.
2. **Internal process text and labels in the drawer** (shot drawer, JSON `drawer`): "Jira comment under the weekly
   platform report epic **PR-20** … no Linear IDs, no 'ạ' … docs/audits/<date>-S<nnn>-session-close/jira-drafts.md",
   "skill/aa-ship/SKILL.md", KPI definitions with "**acc2** MTD … **acc3** gross … infra/AA-CIS-Infra/accounts/aa365/
   variables.tf lines 159-162". `stripIssueIds` only removes `AA-\d+` (`lib/issueIds.ts:8-18`), so a Jira key passes;
   the standing rule shows AWS account ids, never acc1/acc2/acc3 labels. Source: the vendored registry
   (`services/reports/registry/`, from root `docs/reports/catalog.yaml`). Extend **[AA-1200]**: strip Jira keys too,
   and split the catalogue into a reader field (decision, readers, cadence) and an internal "how it is made" field
   that the page shows collapsed.
3. Raw enum values in cells: Automation "semi"/"auto", State today "partial"/"missing"/"planned", Family "executive"/
   "finops" (`ReportsBoard.tsx:118-125` render `accessorKey` as is). Mixed date formats on one screen: "2026-11-23 –
   2026-11-29" (`lib/reports.ts:151-155` `periodText`, ISO strings) next to "30 Nov 2026" in the tiles.
4. The Due pill "NOT GENERATED HERE" wraps to three lines and is not a due state (it is a property of the report);
   "FIRST RUN PENDING" likewise (first pass #8 class).
5. Selected run marked only by a gold "●" (`ReportsBoard.tsx:266`): colour-only state, no text for screen readers.
   Phone: five KPI tiles stack one per row (~390 px) before the list; the page is 8,385 px tall at 390.

Redesign idea: a **master-detail register**: left, the reports grouped by family (Executive, FinOps, …) as a compact
list with a due chip only when something is due/overdue/failed; right (or full-screen on phone), the selected report:
title, "Who reads it / what it decides / when", latest run output first, older runs below, and the "How it is made"
internals collapsed. Quick filters as chips at the top: "Due now", "Overdue", "Failed (7 d)", "Generated here".
"Generate now" appears only with write access and asks for confirmation with the period it will cover.

### 7. `/admin/data-coverage` — Data coverage

Shots: b1-data-coverage-1440-light-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-data-coverage-1440-light-top.webp`),
b1-data-coverage-1440-light-mid.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-data-coverage-1440-light-mid.webp`),
b1-data-coverage-1440-light-end.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-data-coverage-1440-light-end.webp`),
b1-data-coverage-390-light-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-data-coverage-390-light-top.webp`),
b1-data-coverage-1440-dark-top.webp (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b1-data-coverage-1440-dark-top.webp`). Not in the first pass.

1. **Too long to find the gaps.** About 150 metric rows in 9 separate tables (+ a funnel and 6 tiles), status pills
   INFO **81**, OK **39**, GAP **18**, BACKLOG **16**, N/A 1 (JSON `badges`); 3,099 words; main scroll height
   **12,630 px** at 1440 and **44,950 px** at 390 (every row a 7-field card); **324 focusable elements** in `main`
   (an InfoTip per row + 145 drill links). The 18 defects the KPI tile announces are spread across 9 tables.
2. **Statuses that contradict the numbers.** "Slowest tour on/off event to a finished recompute, last 30 days:
   **4,446** minutes, target ≤ 30" is **INFO** (`api/services/data_coverage/registry.py:312-315`, kind `info`), and
   "events whose recompute finished over 30 minutes later: 58 of 58, 100 %" is INFO too (`:316-319`); "Trip plans 893
   of 844 live tours **105.8 %**" and "AA tours cached in the CRM 845 of 844, 100.1 %, missing 1" (GAP) use a
   denominator that is not the population (shot end). A reader learns to ignore the pills.
3. **Hard-coded limits** (standing rule: every threshold editable in admin settings): `limit=30` minutes
   (`registry.py:314`), `limit=30` days (`:362`), `limit=120` minutes (`:631`), and the note "the ops alert fires at
   30 minutes" (`:310`). Move them to `cis.coverage.*` settings (or read the existing ops alert setting) and show the
   value with its setting link.
4. **Internal codes in visible copy** (new instances of first pass #19, the "issue" badge `page.tsx:233`): "paid
   research run (POST /admin/segment-research/preview, then /run)" (`registry.py:331`), "place pipeline off
   (PLACE_PIPELINE_AUTO, paid)" (`:373`), "place_geocode stalled", "dead column" (`:256`), "shared.rerun_wave
   'aa645-kept-on-v1'" (`:243`, an issue number in a wave name, **[AA-1200]** scope), section titles "Inputs (S0
   uploads)", "Raw tours (A0)", "S1 and Master (A1–A3)", "T-series and tenants", "T0: …", "T7 Subjects …".
5. **Two visual languages on one page:** the summary strip is hand-made tiles with 11 px uppercase labels
   (`page.tsx:171-189`) while "Intelligence" below uses kit `KpiTile` (`ContentPipeline.tsx:72-85`); coverage groups
   are bare `h2` + table, the funnel and Intelligence are kit `Section` cards (end shot). "Atoms 26,046"
   (Intelligence) vs "Active atoms 24,253" (table) on the same page without saying which is which. Funnel deltas glued
   to numbers: "44+1/7d" (`ContentPipeline.tsx:41-44`).
6. Drill icons in gold `K.accent` 2.49:1 (`page.tsx:295`, non-text contrast) **[AA-1199 Q3]** for the rule, new
   instance; 9 "Columns" buttons, one per table.

Good: one call, cached, throttled Refresh with "as of … (cached 37 s)" and a Stale badge (`page.tsx:155-163`), CSV
export, skeleton, every row has a source tooltip and a drill link.

Redesign idea: **"Gaps first" single table.** One kit DataTable for all rows with a Stage column (Inputs, Raw,
Master, Atoms and routes, Places, Tenants, TripPlanner, Booking, CRM) instead of 9 tables; default filter =
GAP + BACKLOG (34 rows, one screen), chips "Gaps 18 · Backlog 16 · OK 39 · Info 81 · n/a 1" that are also the KPI
tiles; a "Next step" column with a human verb ("Run paid research", "Confirm hub rule") linking to the page that does
it, never the API path; thresholds from settings; status computed from the threshold so 4,446 vs ≤ 30 is GAP. The
content funnel and Intelligence counts move to a second tab ("Content inventory"). Phone: the filtered list in card
mode shows ~34 cards instead of ~150.

## Suggested order for this batch

1. Kit, one PR synced to all apps: K-1 label in name, K-2 toggle height (with AA-1199 Q4), K-3 nav links, K-5
   `KpiTile` number format, K-7 title from `adminIa`. S.
2. Entry: K-4 keep `next` through sign-in; `/` → `adminRoot` (page 2); login `AuthCard` (page 1, with AA-1199 Q14). S.
3. Read-only gate: `canWrite` includes the session flag (first pass #15) and covers Reports "Generate now". S.
4. Copy and data hygiene with AA-1200: strip Jira keys, no acc labels, catalogue reader/internal split, drill fixtures
   without issue ids, data-coverage next-step labels. S-M.
5. Pages: Data coverage "Gaps first" + settings-backed limits (M), My work work list with SLA settings (M), App health
   table + drawer then Overview tabs (M9, M-L), Reports master-detail (M).
