---
id: OPS-08-s300-uiux-cis-admin
title: "S300 UI/UX audit: AA-CIS admin"
description: "Read-only UI/UX audit of the AA-CIS admin (My work, Ecosystem status, Spend, AI gateway, Content workspace, Tenants and Tenant 360, Writing Lab, Platform settings, Jobs, Compliance readiness) at 1440 light/dark and 390, with axe checks, a code-pattern scan of the UI kit, scores and ranked fixes."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin: UI/UX audit (S300, 01/12/2026)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live, signed in** on `https://aa-cis.lumiguides.it.com` as the Dev E2E CIS admin (read-only server side). The
  saved state `tools/uat/work/dryrun/.state-cis-admin.json` (06:39) was stale after the first capture rotated the
  refresh token (same harness trap as S283 H1); `node tools/uat/lib/signin.cjs cis-admin` then failed because the
  staff-auth host signed the user straight back in (SSO cookie still valid) and `staffLogin` waits for the auth host.
  The capture script clicked "Sign in with company email" itself and kept **one browser context** for all pages
  (state kept only in the scratchpad, the shared state file was not overwritten).
- **Pages × variants:** 12 routes × 1440 light, 1440 dark, 390 light, plus 390 dark for 5 routes, the login page and
  the phone nav drawer. axe-core 4.14 (WCAG 2 A/AA, 2.1 AA) on every capture, the first 6 Tab stops at 1440,
  horizontal overflow, page title, word count, rendered font sizes, DOMContentLoaded / network-idle timings.
  Raw results: [cis-admin-axe.json](cis-admin-axe.json). Key screenshots: `../shots/cis-admin/01…08`.
- **Code:** AA-CIS-App `origin/main` `e51621de` (`git archive` into the scratchpad; the main checkout is behind and
  untouched). 256 `app/admin/**/*.tsx` files + `app/_kit/**`.
- **Not repeated** (already in S283 `docs/audits/2026-11-17-S283-fe-audit/README.md`): DataTable page-size select
  name, Drawer focus, read-only hint on Writing memory/Usage (C3), seed data with issue ids (D1), Tenant 360 Tours
  total (now fixed: "Tours (893)" with a pager, shot 04). Only new evidence is listed below.

## Scores (1–5)

| Heuristic | Score | Why |
|---|---|---|
| Visual hierarchy | 3 | Clear PageHeader on 57 pages and an incident-first status page; but tracked uppercase micro-labels everywhere, duplicated KPI rows, long prose descriptions, Overview at 4,350 words. |
| Consistency with the kit | 3 | Colour fully tokenised (0 hex literals in 256 admin files, lint `no-hex-colour`), one DataTable; but kit `DateField` used 0 times (14 native date inputs), 23 native `confirm`/`alert`, a second pager, 20 distinct `fontSize` values. |
| Density and scannability | 2 | Overview 4,350 words / 12 sections; Monthly bills is 20 ungrouped rows; pills hold whole sentences; My work leaves most of the width empty. |
| Navigation / IA | 3 | Good: My work, Ctrl K palette, phone bottom nav. Weak: 55 sidebar items in 9 groups, tab-in-tab (AI gateway 9 + sub-tabs, Tenant 360 14 tabs, Settings 4 + 15 clipped), breadcrumbs duplicated and drifting from the IA, every tab titled "AA-CIS". |
| Forms and validation | 3 | Settings change = reason + approval + history (strong). Dates typed `mm/dd/yyyy`, browser `confirm()` dialogs, an unnamed select. |
| Tables | 4 | DataTable: sort with `aria-sort`, columns, CSV, saved views, card mode on phone, tabular numbers. Missing: grouping/subtotals, column priority on phone. |
| Empty / loading / error states | 4 | Kit `ErrorState` 115 uses, `EmptyState` 48, skeletons 33; 29 bare "Loading…" strings remain. |
| Accessibility | 2 | axe "serious" on every page: gold text 2.3–2.5:1, sidebar group labels 3.2:1 at 9.5 px, login helper 2.8:1; identical page titles; focusable content inside `aria-hidden`. Focus ring is visible (good). |
| Responsiveness | 4 | No horizontal overflow on any page at 390; bottom nav; card mode. Phone pain: bills card wall (5,000 px), clipped tab rows, Overview controls push the incidents below the fold. |
| Copy clarity | 3 | Pages explain themselves; but internal codes leak ("A1 · master rewrite (S1)", "Upload (S0)", `ops_status_sample`, `scheduler:aa-1140`), raw CloudWatch text with a GitHub URL in incident cards. |
| Performance feel | 4 | DOMContentLoaded 0.25–1.0 s, network idle 1.1–4.9 s (AI gateway 4.7 s, Overview 3.3 s). One CSP console error on every page. |

## Findings, ranked

Impact: high / medium / low. Effort: S (≤ 1 day), M (2–4 days), L (≥ 1 week).

### 1. Brand gold used as text colour fails contrast (high, S)
- axe `color-contrast` serious: phone bottom-nav active label `#DB9628` on white **2.49:1** (my-work@390, jobs@390);
  Tenant 360 KPI value 2.31:1 on `#F8F6F2`; tenant row text and the AI gateway Mapbox link 2.49:1
  ([cis-admin-axe.json](cis-admin-axe.json)).
- Code: `app/_kit/BottomNav.tsx:77` `color: active ? K.accent : K.muted`; 49 `color: K.accent` in `app/admin`
  (e.g. `tenants/_components/TenantDetail.tsx:164,461`). The token file already has `--aa-accent-deep #875D12`
  (5.8:1) for text (`_kit/core/tokens.css`), and `lib/tokensContrast.test.mjs` checks pairs, but not "accent as text".
- Do: `K.accent` only for fills/borders/icons; text uses `K.accentDeep`. Add an `eslint-kit` rule
  "no `color: K.accent`" (with suppressions that may only shrink) and one test pair. WCAG 1.4.3 needs 4.5:1:
  https://www.w3.org/WAI/WCAG22/quickref/

### 2. Sidebar group titles: 9.5 px at 3.2:1 on every page (high, S)
- axe: `#6E7681` on `#1F2933`, 9.5 px, **3.21:1** (light) / 3.8:1 (dark), 7–10 nodes on every admin page.
- Code: `_kit/core/NavGroup.tsx:67` (fontSize 9.5, letterSpacing .16em, uppercase), `_kit/Sidebar.tsx:186-188`,
  `--aa-side-text3` (`tokens.css:130`). `tokensContrast.test.mjs:46` tests side-text/-title/-text2 but not `side-text3`.
- Do: 11–12 px, sentence or small caps with less tracking, `--aa-side-text2`; add the pair to the test. These are the
  main way into 55 pages, so they must be legible. Atlassian keeps 12 px as the smallest UI text:
  https://atlassian.design/foundations/typography

### 3. Every page and browser tab is titled "AA-CIS" (medium, S)
- All 41 captures report `document.title = "AA-CIS"` (`cis-admin-axe.json`, `page_title`). Code: `app/layout.tsx:14`;
  0 `metadata`/`document.title` in `app/admin`.
- Staff work with many tabs (Spend, Jobs, Tenant 360 side by side), history and bookmarks all read "AA-CIS", and a
  screen reader announces no page change. WCAG 2.4.2 Page Titled: https://www.w3.org/WAI/WCAG22/quickref/
- Do once in the kit: `PageHeader`/`PageFrame` sets `document.title = "<title> · <section> · AA CIS"` (consistent
  for all apps through kit sync, not per page).

### 4. Typography and spacing are not tokenised (medium, L)
- Scan of `app/admin/**/*.tsx`: **5,066** inline `style={{…}}` objects, **20** distinct `fontSize` values
  (12 ×704, 13 ×367, 12.5 ×281, 11 ×213, 11.5 ×141, 10 ×65, 10.5 ×30, 13.5 ×13 …), **113** distinct `padding`
  values, 12+ `gap` values, 10 `borderRadius` values. `SPACE` token used 4 times, `RADIUS` 64.
- Rendered: Overview has **18** different font sizes, 270 text nodes at 9 px (`cis-admin-axe.json` keeps the
  page metrics; shot 01).
- The kit has a 4-px scale (`tokens.css:294-295`) and type tokens, but they are marketing-fluid (body 16 px) and the
  admin does not read them. Market practice: a small productive type set (12/14/16/20/24…) and spacing tokens only:
  https://carbondesignsystem.com/elements/typography/overview/ , https://atlassian.design/foundations/spacing
- Do: add admin type tokens (`K.fs.xs 11, sm 12, md 13/14, lg 16, xl 20, xxl 24`) and use `SPACE`; an
  `eslint-kit` rule `no-raw-font-size` (half-step sizes first: 12.5, 11.5, 10.5, 13.5, 9.5), then a codemod per area.
  This is the main source of the "slightly different on every page" feel.

### 5. Ecosystem status (Overview) is too dense for a first screen (high, M)
- 4,350 words, 12 h2 sections, 12 tables / 148 rows on one page (shot 01). Golden-signal charts draw every deploy,
  setting, migration as a dashed line with a letter label: on 24 h the labels overlap into an unreadable band.
  Incident cards print the raw CloudWatch description with a GitHub runbook URL.
- At 390 the first screen is time range, compare toggle, auto-refresh, app chips, saved views; "8 things need you"
  starts at the bottom of the fold (`overview-390-light.png` in the run).
- Do: keep "N things need you" + Apps at the top; collapse the other sections behind one-line summaries
  (progressive disclosure: https://www.nngroup.com/articles/progressive-disclosure/ ); aggregate change markers
  (one tick per hour with a count, details on hover); show the alarm's own short message and a "Runbook" link;
  on phone move filters into a "Filters" sheet. Dashboards should lead with the few signals that need action:
  https://www.nngroup.com/articles/dashboards-preattentive/

### 6. Monthly bills: flat list, hard to compare months (medium, M)
- Shot 02: 20 rows = 4 accounts × 5 months, not grouped, no month subtotal; "November 2026" wraps so rows are 66 px;
  Tax and Credits are mostly `$0.00`; negative credits print as `$-0.16`; status words Estimated / Closed / Final
  are mixed (September "Final" beside September "Estimated" for a $0 account).
- Shot 03 (390): every row becomes a 9-field card, the tab is about 5,000 px long and the tab row is clipped.
- Do: group by month with a subtotal row (or month columns × account rows); hide zero-only columns by default;
  format negatives as `−$0.16` in the kit `Money`; explain the three states once in a legend. In DataTable add a
  column `priority` meta so phone cards show 3–4 fields with "More". Tables: https://www.nngroup.com/articles/data-tables/ ,
  https://carbondesignsystem.com/components/data-table/usage/

### 7. Tabs inside tabs (medium, M)
- AI gateway: 9 tabs + a second tab row (Overview / Connections / Jev credit / Credit) + in-page breadcrumb.
- Tenant 360: 14 tabs under an 8-value KPI strip (shot 04; `TenantDetail.tsx:557-576`).
- Platform settings: 4 app tabs, then 15+ category tabs that run off the right edge ("Quali…") with no scroll hint
  (shot 07; also at 390).
- Do: kit `Tabs` gets an overflow "More ▾" menu and a visible scroll affordance (once, all apps). Settings
  categories become a left list or a select with counts. Tenant 360: group into 4–5 tabs (Content, Usage & money,
  Brand & markets, People, Audit).

### 8. Pills that carry sentences; uppercase everywhere (medium, S)
- "DRAFT (CUSTOMERS DO NOT SEE IT)" wraps in shot 08; "STOPS THE APP'S AI WHEN REACHED (DEV SPEND RULES)" on AI
  gateway; "WITHIN BUDGET" wraps to two lines on Spend; "THE LIVE RELEASE MUST BE CHECKED AGAIN (ITS INPUTS
  CHANGED); IT KEEPS SERVING MEANWHILE" on Writing Lab. Table headers, KPI labels and pills are all tracked caps
  (`_kit/core/primitives.tsx:126,179`, `DataTable.tsx:652,705`, plus 85 page-level `textTransform: "uppercase"`).
- Do: kit `Pill` = 1–2 words; longer text goes in a description line or tooltip; table headers in sentence case at
  12 px medium. Uppercase small text is slower to read and wraps sooner.

### 9. Kit `DateField` exists but the admin uses native date inputs (medium, S)
- 14 `<Input type="date">` in 12 files, 0 `DateField` uses in `app/admin` (`spend/page.tsx:841,844`,
  `jobs/JobsTable.tsx:280,284`, `platform/audit/AuditLog.tsx`, `tenants/_components/Tenant360Subscription.tsx` …).
  On screen: `mm/dd/yyyy` (US order) next to "1 Dec 2026" everywhere else (shot 05, Spend header).
- `_kit/core/DateField.tsx` header says it was made for exactly this. Do: swap (same value contract) and stage the
  `no-raw-form-control` rule for date.

### 10. Browser `confirm()` / `alert()` instead of the kit `ConfirmModal` (medium, M)
- 23 calls in 16 files: `master-content/page.tsx:1093` (promote), `:1106,1139` (`alert` on failure),
  `places/MergesTab.tsx:189,231`, `places/LinesTab.tsx:99,189`, `atom-curation/page.tsx:287`,
  `facts/FactsConsole.tsx:310` … The kit has `ConfirmModal` (`_kit/core/Modal.tsx:252`) and `Toast`.
- Native dialogs cannot name the object, show the impact or style a destructive action, and errors vanish on OK.
  Do: replace, and add an `eslint-kit` rule banning `window.confirm/alert`. Error messages should say what happened
  and how to fix it, in place: https://www.nngroup.com/articles/error-message-guidelines/

### 11. Issue ids visible in the UI from code (medium, S)
- Jobs "By" column shows `scheduler:aa-1140`, `scheduler:aa-1142`, `scheduler:aa-1045`, `scheduler:aa-1042`
  (shot 05; detected on Jobs at 1440 and 390). Source is code, not seed data: e.g.
  `api/core/ops_metrics_sampler.py:304,328,345` `created_by="scheduler:aa-917"`, also
  `services/jobs/ai_usage_rollup_job.py`, `compliance_db_checks_job.py`. Breaks the "no issue ids in UI" rule.
- Synthetic test tours still carry ids ("SYNTHETIC S300 AA-1181 …", shot 08, Tenant 360) — known S283 D1, still open.
- Do: name scheduler principals by job kind (`scheduler:ops-status-sample`) and render `created_by` through a kit
  label helper ("Scheduler · status sample"); extend the existing issue-id check to lower case `aa-\d+`.

### 12. Breadcrumbs: two per page and out of step with the IA (low, S)
- 20 pages pass `breadcrumbs` to `PageHeader` while the Topbar already shows one (AI gateway shows "AI & spend /
  AI gateway" twice). Labels drift from `lib/adminIa.ts`: Facts says "CIS Content / Assets"
  (`facts/messages.ts:9-10`) and Reports "Platform / Overview" (`reports/messages.ts:10-11`), but the nav groups are
  "AA Catalogue" and "Home" (`lib/adminIa.ts:65-105`). Tenant 360's Topbar says "Tenants / Directory", not the tenant.
- Do: one breadcrumb, built from `adminIa` + an optional leaf (tenant name, tour name); drop in-page group crumbs.
  https://www.nngroup.com/articles/breadcrumbs/

### 13. Button case depends on size (low, S)
- `_kit/core/Buttons.tsx:225`: md/lg primary and secondary are uppercase, sm is not. Tenants' header actions are md
  ("REFRESH", "NEW TENANT", shot 06), Jobs/My work/AI gateway use sm ("Refresh"). Same action, two looks.
- Do: `PageHeader` actions always one size (sm or md) in the kit, and drop uppercase for admin md buttons (brand caps
  can stay on the public sites).

### 14. Tenants directory: repeated numbers, wall-of-text banner, red button per row (medium, S)
- Shot 06: "Active 17" in the KPI row and again "Active tenants 17" in the Tenants card; a 6-line amber banner listing
  markets "not yet supported for SEO research"; each row has a red "Offboard" button beside "Detail".
- Do: one KPI row; banner becomes a one-line chip ("15 tenants wait on 6 unsupported markets · Show"); destructive
  actions go into the kit `RowMenu` with `ConfirmModal`.

### 15. Read-only sessions see "Change" on Platform settings (low, S — extends S283 C3 with new evidence)
- Shot 07: every row shows "Change" for the read-only E2E session; AI gateway on the same session hides its controls
  and says so. `platform/settings/SettingsRegistry.tsx:138` gates on the role (`canWrite`), not on the session's
  read-only flag; only 10 admin files use the kit `ReadOnly`/`WriteOnly`.
- Do: `canWrite` in the kit identity hook includes the read-only flag (the C3 fix), so every page hides or disables
  the same way. Hidden vs disabled: https://smashingmagazine.com/2024/05/hidden-vs-disabled-ux/

### 16. Login page contrast (medium, S)
- axe on `/login`: helper text `#8B9BB4` on white at 11 px **2.82:1**; the sign-in pill white on `#DB9628` 2.49:1
  (13 px, uppercase). This is the first screen every staff member sees.
- Do: helper text `--aa-muted`; primary pill text dark ink on gold, or `accent-deep` fill (both pass).

### 17. Small accessibility defects (low, S)
- `aria-hidden-focus` (5 nodes): the Recharts sparkline inside `<div aria-hidden>` is focusable
  (`overview/_status/Panels.tsx:100`). Add `tabIndex={-1}`/`accessibilityLayer={false}` or drop `aria-hidden` and
  give the tile a text summary.
- `select-name` critical on Spend: the Tenant select has no accessible name (same class as S283 K1).
- Phone review badge: white on `#F2746F` 2.79:1 at 8.5 px in dark mode.

### 18. Fonts from Google + a CSP error on every page (low, S)
- Every capture logs "Connecting to 'https://fonts.googleapis.com/css2?…' violates … Content Security Policy"
  (`app/layout.tsx:55-58`, `lib/securityHeaders.ts:34-35`). Fonts still render, but each page carries a console error
  and a third-party round trip.
- Do: self-host Fahkwang/Poppins/JetBrains Mono with `next/font` (no runtime request, no CSP entry, better LCP):
  https://nextjs.org/docs/app/guides/production-checklist

### 19. Internal codes in visible copy (low, M)
- "A1 · master rewrite (S1)" (Writing Lab h1), "Upload (S0)", "Rewrite (S1)" in the nav, job kinds as raw
  `ops_status_sample`, "Release 0", "baseline_import". Do: human label first, code second in mono/secondary text,
  from one label map in `lib/`.

### 20. My work wastes width (low, S)
- Shot in run (`my-work-1440-light`): 3 sections, 4 tiles of ~260 px, most of the 1,130 px content width empty,
  46 items behind 3 scrolls. Do: one compact list of queues (name, count, oldest age, link) sorted by urgency, or a
  4-column tile grid.

## Strengths to keep

- **Colour system is real:** 0 hex literals in admin pages, `eslint-kit` `no-hex-colour`/`no-raw-aa-var`, a contrast
  unit test over token pairs, and a dark theme that reads well on all 12 pages (no broken surface found).
- **One table:** DataTable everywhere with sort + `aria-sort`, column picker, CSV, saved views, phone card mode,
  tabular figures; no horizontal page scroll on any page at 390.
- **Ops patterns that match the market:** incident-first status page ("8 things need you", severity, Analyse,
  runbook links), My work as the landing, Ctrl K command palette, phone bottom nav with a review badge, visible focus
  ring on the first Tab stops.
- **Settings governance:** every threshold editable with reason, approval, version history and "Explain" — exactly
  the standing rule.
- **States:** `ErrorState` (115), `EmptyState` (48), skeletons (33); read-only note on AI gateway.
- **Rules respected:** English by default (`lang="en"`), EN/VI switch, USD only (no VND seen), AWS account ids shown as
  numbers, tenants' internal scores only on staff pages.

## Suggested order (fits the kit-first rule, ADR 0016)

1. Kit accessibility pass (findings 1, 2, 16, 17) + `document.title` (3) — one kit PR, synced to all apps. S.
2. Kit consistency guards: `no-raw-font-size`, `no-native-confirm`, `no-accent-text` lint rules with shrinking
   suppressions; `DateField` swap; `PageHeader` action size; Tabs overflow (4, 9, 10, 13, 7). M.
3. Page work: Overview progressive disclosure (5), Monthly bills grouping + phone priority fields (6), Tenants (14),
   Tenant 360 tab groups (7), labels for codes and schedulers (11, 19). M each.
