# CIS admin type scale — live verification (AA-1288)

- **Host:** https://aa-cis.lumiguides.it.com (Dev), image `010303fe` (AA-CIS-App PR #1799, the codemod that moved raw
  font sizes and spacing onto the kit tokens).
- **When:** 2026-12-02 (S302), 18:55–19:03 ICT.
- **How:** Playwright (Chromium, headless) against the deployed host. Signed in with the Dev-only E2E CIS admin
  (`tools/uat/lib/signin.cjs cis-admin`: Cognito managed login with an e-mail code, read-only session). The session
  was reused from a saved storage state. The measuring scripts were throwaway files outside the repo.
- **Theme:** forced per run with `localStorage.cis_theme` plus the matching `prefers-color-scheme`; `<html data-theme>`
  was checked on every page (light = `light`, dark = `dark`).
- **Viewports:** 1440 x 900 (DPR 1) and 390 x 844 (DPR 2, mobile + touch). Viewport screenshots, not full page.
- **Read-only:** no click on any write control. The only non-GET requests were the app's own session refresh
  (`POST /api/auth/refresh`) and the Sentry envelope. Opening the drawer is a row click (it adds `?job=<id>`).
- **Privacy:** the AWS account IDs on AI & spend and a staff name in the Settings "Last change" column are masked
  (grey boxes) in the shots. Tenants, tours and jobs shown are Dev catalog or synthetic rows.
- **Shots:** compressed with `tools/docs/compress_images.py` (all < 70 KiB, 1.9 MiB in total).

## What was measured on every page and theme

1. Horizontal overflow: `document.documentElement` scrollWidth − clientWidth, and the same for the admin scroll
   container `.aa-admin-main`. For the drawer, also the `[role="dialog"]`.
2. Sidebar count pills (`.aa-sidebar-badge-pill`, the folded group pill `[data-nav-group-badge="true"]`): font size,
   box size, text line count, scroll vs client size.
3. Phone BottomNav (`[data-testid="admin-bottom-nav"]`): every label's font size, line count, width inside its button,
   and the nav's own scrollWidth.
4. Every visible pill-shaped element on the page (radius ≥ half its height, 10–60 px tall): wrapped or clipped text.
5. Console errors and page errors; every HTTP response ≥ 400.

## Results per page and theme

Overflow columns are px (0 = none). "Pill" = sidebar count pill; "BottomNav" = the five phone labels.

| Page | Width | Theme | Doc overflow | Main overflow | Pill | BottomNav | Console errors | 4xx/5xx | Result | Shot |
|---|---|---|---|---|---|---|---|---|---|---|
| Overview (home) | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS | `overview__1440__light.png` |
| Overview (home) | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS | `overview__1440__dark.png` |
| Overview (home) | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `overview__390__light.png` |
| Overview (home) | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `overview__390__dark.png` |
| My work | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS | `my-work__1440__light.png` |
| My work | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS | `my-work__1440__dark.png` |
| My work | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `my-work__390__light.png` |
| My work | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `my-work__390__dark.png` |
| Jobs | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS | `jobs__1440__light.png` |
| Jobs | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS | `jobs__1440__dark.png` |
| Jobs | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `jobs__390__light.png` |
| Jobs | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `jobs__390__dark.png` |
| Jobs › job drawer | 1440 | light | 0 (dialog 0) | 0 | OK | — | 0 | 0 | PASS | `jobs-drawer__1440__light.png` |
| Jobs › job drawer | 1440 | dark | 0 (dialog 0) | 0 | OK | — | 0 | 0 | PASS | `jobs-drawer__1440__dark.png` |
| Jobs › job drawer | 390 | light | 0 (dialog 0) | 0 | — | OK | 0 | 0 | PASS | `jobs-drawer__390__light.png` |
| Jobs › job drawer | 390 | dark | 0 (dialog 0) | 0 | — | OK | 0 | 0 | PASS | `jobs-drawer__390__dark.png` |
| Platform › Settings | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS | `platform-settings__1440__light.png` |
| Platform › Settings | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS | `platform-settings__1440__dark.png` |
| Platform › Settings | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `platform-settings__390__light.png` |
| Platform › Settings | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `platform-settings__390__dark.png` |
| Tenants (list) | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS | `tenants__1440__light.png` |
| Tenants (list) | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS | `tenants__1440__dark.png` |
| Tenants (list) | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `tenants__390__light.png` |
| Tenants (list) | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `tenants__390__dark.png` |
| Review Queue | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS | `review-queue__1440__light.png` |
| Review Queue | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS | `review-queue__1440__dark.png` |
| Review Queue | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `review-queue__390__light.png` |
| Review Queue | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `review-queue__390__dark.png` |
| AI & spend › Spend | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS (see W1) | `ai-spend__1440__light.png` |
| AI & spend › Spend | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS (see W1) | `ai-spend__1440__dark.png` |
| AI & spend › Spend | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `ai-spend__390__light.png` |
| AI & spend › Spend | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `ai-spend__390__dark.png` |
| Master Content (table-heavy) | 1440 | light | 0 | 0 | OK | — | 0 | 0 | PASS | `master-content-table__1440__light.png` |
| Master Content (table-heavy) | 1440 | dark | 0 | 0 | OK | — | 0 | 0 | PASS | `master-content-table__1440__dark.png` |
| Master Content (table-heavy) | 390 | light | 0 | 0 | — | OK | 0 | 0 | PASS | `master-content-table__390__light.png` |
| Master Content (table-heavy) | 390 | dark | 0 | 0 | — | OK | 0 | 0 | PASS | `master-content-table__390__dark.png` |
| Phone "More" sidebar (on Review) | 390 | light | 0 | 0 | OK | OK | 0 | 0 | PASS | `more-menu__390__light.png` |
| Phone "More" sidebar (on Review) | 390 | dark | 0 | 0 | OK | OK | 0 | 0 | PASS | `more-menu__390__dark.png` |

Totals over 38 page states (plus the re-runs): **0 console errors, 0 HTTP 4xx/5xx, 0 px horizontal overflow** on the
document, on `.aa-admin-main` and on the drawer.

## The two risky spots

**Sidebar count pill — PASS.** `.aa-sidebar-badge-pill` ("73" on Review Queue) and the folded group pill
`[data-nav-group-badge="true"]` (on the "AA catalogue" header) render at 12 px / 700 in a 16 px tall box (26 x 16 and
24 x 16). One line, no horizontal overflow, the digits are centred and fully visible in both themes
(`zoom-review-queue-item__{light,dark}.png`, `zoom-jobs-group__{light,dark}.png`, 3x zoom). Note: the text line box is
18 px (12 px x 1.5 line height) inside the 16 px box, so `scrollHeight` (18) > `clientHeight` (16). The pill has
`overflow: visible` and the glyphs are about 9 px tall, so nothing is cut. A `lineHeight: 1` on the pill would make
the box exact; cosmetic only.

**Phone BottomNav — PASS.** All five labels ("My work", "Review", "Master", "Jobs", "More") are 12 px, one line,
29–48 px wide inside 78 px buttons; the nav is 390/390 (no overflow) on every page and both themes. The Review badge
("73") on the icon is 18 x 14, not clipped.

## Warnings (not caused by AA-1288)

- **W1 — wrapped status badge on AI & spend › Spend › Overview (1440).** "Within budget" wraps onto 2 lines in the
  STATUS column (Jev and DataForSEO rows): selector
  `[data-testid="kit-datatable-row"] > td:nth-of-type(6) > span > span:nth-of-type(1)` (kit `Badge`), 98–102 x 42 px.
  Crop: `spend-within-budget-pill__1440__light.png`.
- **W2 — wrapped "Not measured yet" badge on Overview › Apps (TripPlanner tile, and CRM tile rows).** The badge wraps
  onto 3 lines (84 x 60 px) next to its explanation text: selector
  `[data-testid="status-app-tripplanner"] > span:nth-of-type(1) > span:nth-of-type(1)` (and
  `[data-testid="status-app-crm"] > span:nth-of-type(2|3) > span:nth-of-type(1)`), at 1440 and 390. Crops: `overview-app-tile-not-measured__{1440,390}__light.png`.
- Why not AA-1288: the kit `Badge` (`app/_kit/core/primitives.tsx`) was not changed by PR #1799 and was already
  12 px (`TYPE.caption`); the texts beside both badges were 12 px before and after. The badge has no
  `white-space: nowrap`, so it wraps when its flex/grid cell is narrow. A follow-up fix is `whiteSpace: "nowrap"` on
  the kit Badge (or `flexShrink: 0` where it sits beside long text).

## Observations (no action needed for AA-1288)

- Raw sizes left below 12 px in the shell: the topbar notification count (`span.aa-topbar-notif > div > button >
  span`, 9 px) and the BottomNav Review badge (8.5 px). Both are small count dots by design.
- Recharts axis ticks on Overview (9–10 px) and Spend (11 px) are SVG chart text, outside the codemod scope.
- The phone topbar title ends in an ellipsis ("Revi…", "Setti…"). Its font was 13 px before and after (`TYPE.small`),
  so this is unchanged behaviour.
- The Settings area tab strip and the Content/TripPlanner/CRM/Booking tabs scroll sideways inside their own strip at
  390 px (and the area tabs at 1440); the page itself does not overflow.

## Not checked

- Admin write flows (the E2E session is read-only).
- The global error page (unchanged by the PR; not opened).
