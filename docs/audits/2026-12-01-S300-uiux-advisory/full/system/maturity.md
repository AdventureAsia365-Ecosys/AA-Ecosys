---
id: OPS-08-s300-uiux-full-system-maturity
title: "S300 full UI/UX audit: design-system maturity and target visual direction"
description: "Maturity rating (1-5) of the AA UI kit on fourteen dimensions with evidence, a comparison with Atlassian, Carbon, Polaris and Material practice, the missing kit patterns, the local duplicates to fold into the kit, and a proposed visual direction (colour roles, type, space, radius, density."
type: report
status: draft
owner: nghiep
audience: [cto, engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-advisory, OPS-08-s300-uiux-full-system-inventory]
---

# Design-system maturity and target visual direction (S300 full pass)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev. This step reads
code, the S300 notes and primary sources only. It does not use a browser.

**Inputs.** The kit inventory [inventory.md](inventory.md) (kit vs local counts, cited below as "inv. §n"), the 29
page notes in [../pages/](../pages/) (cited by file and finding id), the journey notes in
[../journeys/](../journeys/), the first-pass report [../../README.md](../../README.md) (Q/M/L items), and the research
files [../../research/fe-foundations.md](../../research/fe-foundations.md) and
[../../research/b2b-patterns.md](../../research/b2b-patterns.md). External practice is cited by URL. Three facts were
re-checked on 01/12 for this file: Carbon's four themes, Atlassian's token lint and Polaris as one framework for all
Shopify surfaces.

**Code state changed during the audit.** The inventory read CIS `23c73bc81`. CIS `origin/main` is now `da9e7b073`,
which includes **#1762 "kit accessibility quick wins"** (AA-1199). That PR adds the two-tone focus ring
(`core/focus.css`, `--aa-focus-ring/halo` in `tokens.css`), self-hosted fonts (`core/fonts.ts`), `RouteStates.tsx`,
`PageHeaderParts.tsx`, a sticky error toast and the staged `no-accent-text` rule (`core/eslint-kit.mjs:35-39,435`).
It also includes #1765, which extends `check-kit-copy.mjs` (joined sentences, UUIDs). Booking (`0d0582b2`) and Partner
(`55eff7f8`) still pin `fee08073` in `kit.lock.json`, so **those AA-1199 fixes have not reached Booking or the agency
app yet**. TripPlanner already pins `da9e7b073`. Scores below count shipped code in CIS and the pins as they are.

Tags: **[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15), **[AA-1200]** planner search, issue IDs in
Jobs, copy (Q9, Q10), **[AA-1201]** type and spacing tokens, lint, axe and Web Vitals in CI. Items marked **new** are
not in the first pass or in any of those three issues.

## 1. Maturity model

The scale follows the usual staged design-system models (ad hoc, then defined, enforced and measured). Each level
needs the one below it.

| Level | Name | Meaning for one dimension |
|---|---|---|
| 1 | Ad hoc | Each app or page solves it alone. Nothing is shared. |
| 2 | Emerging | A shared piece exists, but few use it, or it has gaps that force local copies. |
| 3 | Defined | One shared answer is used by most consumers. Gaps are known. Rules are written down. |
| 4 | Enforced | Lint, CI or tests stop drift. Every app consumes the same version. Docs say when to use it. |
| 5 | Measured | Adoption and quality are measured over time (coverage, axe, Web Vitals, visual diffs), and the numbers drive the roadmap. |

## 2. Scorecard

Overall: **2.6 / 5** (mean of the 14 rows). The foundations are strong: colour tokens, copy guards and a byte-checked
kit. The kit is weak where page-level work happens: scales, patterns, density, data-viz and docs. This matches the
first-pass verdict ("the foundations are better than the facade", README §1) and puts a number on each part.

| # | Dimension | Score | Evidence (strong / weak) | What a 4 needs |
|---|---|---|---|---|
| D1 | **Colour tokens** | **4** | Strong: one source `core/tokens.css`, both themes (`:28`, `:159`), and `tokensContrast.test.mjs` fails the build on any pair below WCAG. `no-hex-colour` and `no-raw-aa-var` are on in all four Next apps, and their suppressions are empty except TripPlanner's 25 (inv. §5). Weak: 129 names, many by hue (`amber-bg..bg8`, `purple*`, `tokens.css:84-119`) rather than by role. `BRAND` hex constants bypass the theme: the access and legal frames still use `BRAND.accentDeep #9E6E16` at 4.47:1, and their buttons go 1.68:1 in dark ([content-studio b4 X-1](../pages/content-studio--batch-4-access-and-legal.md), shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/content-studio/b4-select-1440-dark.webp`)). | Role tier on top of the hue tier (sec. 6.1). Lint on `BRAND.` outside `_kit/core`. |
| D2 | **Scales** (type, space, radius, motion) | **2** | The scales exist in `tokens.css:279-295`, but `var(--aa-space/text/radius/dur-*)` has 0 uses in CIS, Booking and Partner. Raw `fontSize:` counts: CIS 2,055, Partner 1,956, Booking 696 `text-[Npx]` (inv. T3). There are two radius scales: TS md 8 / lg 12 (`tokens.ts:134` at `da9e7b073`) vs CSS md 12 / lg 16 (inv. T1). `SPACE.xl = 22` is off the grid (`tokens.ts:135`), and there is no `--aa-text-h2` (inv. T4). Live pages render 7-10 sizes each, e.g. `/suppliers` 11-28 px ([booking b4 P10](../pages/booking-admin--b4-supply.md)). **[AA-1201]** | One productive type scale and one radius scale (sec. 6.2-6.3), lint with a shrinking baseline, codemod (README L1). |
| D3 | **Components** (core) | **3** | 64 components in 24 files; CIS uses 56 of them (inv. §1). Weak: no key-value, notice, search field, text link, inline code, button-styled link, combobox or file drop. The page notes ask for these 20+ times (sec. 4). Some parts have gaps that push pages to copy: `Switch` hides its label in `aria-label` ([crm b5 X-5](../pages/crm-web--batch-5-grow.md)); `KpiTile` has no `href` and prints raw numbers ([cis b1 K-5](../pages/cis-admin--1-entry-and-home.md), [booking b1 X5](../pages/booking-admin--b1-shell-overview-personal-admin.md)); `DateField`'s button detaches with no width class ([booking b5 P5](../pages/booking-admin--b5-pricing.md)). | Close the 12 component gaps of sec. 4. Each part in the gallery with its states. |
| D4 | **Patterns** (page compositions) | **2** | The kit has a frame (`PageFrame`, `ShellFrame`), but no record page, work queue, settings page, import flow, role gate or confirm-or-undo pattern. The result: CRM settings hand-roll 334 inline style objects, 15 local `message` states and 25 inline `role=status/alert` lines across 22 components ([crm b7 X-3](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md)). There are five "owner only" patterns ([crm b7 X-2](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md), montage (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b7-assistant-owner-only-montage.webp`)) and five maker-checker patterns in Booking pricing ([booking b5 P1](../pages/booking-admin--b5-pricing.md)). About 4,000 lines of shell chrome sit around one 235-line `ShellFrame` (inv. §6). | Sec. 4 patterns P1-P8 in the kit, each with a page that uses it. |
| D5 | **Documentation** | **2** | The `KitGallery` (486 lines) renders components with fixed demo data in CIS Settings > UI kit (`app/admin/platform/ui-kit/page.tsx`). ADR 0016 governs copies. Usage rules live only in file header comments, e.g. `DataTable.tsx:10-20`. There is no do/don't, no "when to use X vs Y" (Badge vs Pill vs StatusBadge, Section vs Panel vs Card) and no props table. The result shows in parallel picks: CRM `Panel` 179 vs kit `Section` 14, Booking `Pill` 124 vs kit `Badge` 2 (inv. §4). Six components are used by no app or only by CIS (inv. §1). | A doc page per component and pattern in `/admin/docs` (docs-as-code), with a "used by" column generated from the inventory script. |
| D6 | **Governance and lint** | **3** | Copies are byte-identical (50/50) with a `kit.lock.json` pin, a `kit-sync` and a `kit-consumers` workflow, 10 kit rules plus 2 staged (`eslint-kit.mjs:18-41`), and `check-kit-copy.mjs`. Weak: lint scope gaps. CIS ignores `app/_kit/**` and `components/`; Booking skips `ui/local/**`; Partner never turned on `no-raw-form-control`, leaving 109 raw `<input>` and 67 `<select>` (inv. §5). The promotion rule ("same part in two apps belongs in core", ADR 0016 d3) is not run: 4 palettes, 3 `Fact`s, 2 URL-tab parts (inv. §7). Sync lag: the AA-1199 fixes are in CIS but not in Booking or Partner (header). | Lint scope = every path that renders UI; a quarterly promotion review from the inventory script; a sync SLA (for example, consumers within 2 working days of a kit release). |
| D7 | **Accessibility** | **3** | Strong: kit a11y unit tests (`frontend/lib/kitA11y.test.mjs`, 15 kit test files), the visual job's unnamed-control gate and keyboard spec (`tests/e2e/visual/visual.spec.ts:183-221`, `a11y-keyboard.spec.ts`), and the AA-1199 focus ring and nav titles in CIS. Weak, from axe 4.14 (WCAG 2.2 AA) over every page and journey capture of this pass (node counts summed over captures, so repeated shell nodes weigh heavily): `color-contrast` (serious) in all app families; `target-size` 322 (nav group toggles 22.3 px, [cis b1 K-2](../pages/cis-admin--1-entry-and-home.md)); `aria-prohibited-attr` 323 (mostly the DataTable loader `aria-label` without a role, `DataTable.tsx:572,583`, [cis b2 X-4](../pages/cis-admin--2-tenants.md)); `empty-table-header` 129 (action columns); `select-name` 103 critical (local filter rows, [cis b3 X-1](../pages/cis-admin--3-aa-catalogue-pipeline-and-content-workspace.md)); `label-content-name-mismatch` 69 (shell, [cis b1 K-1](../pages/cis-admin--1-entry-and-home.md)). axe does not run in any repo's CI (0 `axe-core` imports in CIS, Booking, Partner or TripPlanner). **[AA-1201]** adds it. | Fix the kit-level rules once (DataTable loader role, actions header, NavGroup target, label-in-name). axe in the visual job as a gate with a baseline per app. |
| D8 | **Theming and dark mode** | **3** | Light and dark for every `--aa-*` role, applied before paint from the theme store (`tokens.css:14-20`). A tenant brand layer re-checks contrast and drops unsafe tenant tokens (`brandTheme.ts:1-40`, `kitBrandTheme.test.mjs`). Dark reads well on CIS's 12 first-pass pages (README §4.2) and on the Booking case workspace ([booking b2](../pages/booking-admin--b2-sales-trip-cases-and-proposals.md)). Weak: the `BRAND`-hex frames break in dark (D1). The planner map ignores the theme (README M13). An agency with no theme falls back to AA gold ([TP c X-2](../pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--c-tripplanner-agency-tenant-site.md), shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/tripplanner/c3-hearth-plan-1440-dark.webp`)). TripPlanner `#1F2933` and the site `#35495E` use two "dark band" values (inv. T6). There are no surface-level tokens (raised, sunken, overlay), so dark elevation is shadow-only. | Surface roles (sec. 6.1). A neutral tenant default. A second themed tenant on Dev for the contrast regression. |
| D9 | **Density** | **2** | One per-table boolean `compact`: side padding 16 → 10 px and row padding 13 → 12 px (`DataTable.tsx:140,405,749`). Booking hard-wires it in its wrapper (`ui/booking/DataTable.tsx:4`). No control height, type size or app-wide density exists. Booking rows are 88 px tall for one line of meaning ([booking b2 P1](../pages/booking-admin--b2-sales-trip-cases-and-proposals.md)). | `data-density` on `<html>` with token values (sec. 6.4), default set in admin settings plus a per-user choice. |
| D10 | **i18n** | **3** | Kit i18n with `en`/`vi` (`core/i18n.ts`, `useI18n`, `kit.messages.ts`), locale-bound `formatDate` (`tokens.ts` `DATE_LOCALE`), and copy guards. Weak: **new**: Poppins ships no `vietnamese` subset. Google Fonts serves it only `latin`, `latin-ext` and `devanagari`, and `latin-ext` stops at U+1E9F, so the Vietnamese letters U+1EA0-1EF1 (ạ, ấ, ộ, ự ...) fall back to `system-ui` inside Poppins text. Fahkwang and JetBrains Mono do have `vietnamese` (`core/fonts.ts`; `fonts.googleapis.com/css2?family=Poppins`, checked 01/12). CRM uses its own `LocaleSwitch` (a form POST) instead of `LangSwitch` (inv. §4.3). 129 CIS files and 296 Booking files import i18n from `core/` and bypass the barrel (inv. §2). | A Vietnamese-capable fallback in `--aa-font-sans` (sec. 6.2). One `LangSwitch`. A barrel export plus a lint rule. |
| D11 | **Formatting** (money, dates, numbers) | **2** | Kit `Money`, `formatMoney`, `DateText` and `useFormat` exist. `Money` is used once in CIS and 0 times in Partner (inv. §1). Five money formats appear in one CIS batch ([cis b2 X-2](../pages/cis-admin--2-tenants.md)); spend shows 2 to 6 decimals in one column ([cis b6 X-1](../pages/cis-admin--6-ai-spend-and-writing-lab.md)). Dates appear in three formats ([cis b2 X-3](../pages/cis-admin--2-tenants.md)) and through three date controls ([crm b7 X-7](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md)). Partner has 5 local currency formatters, one with a VND branch (inv. K9). The USD-only rule fails on free-text currency fields ([crm b7 X-4](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md), [booking b5](../pages/booking-admin--b5-pricing.md)). | One money rule in the kit (whole dollars in tiles, cents in tables, sub-cent only with a unit). `CurrencySelect` fed by enabled currencies. A lint rule against `toFixed`/`toLocaleString` on money. |
| D12 | **Testing and visual regression** | **3** | 15 kit unit-test files (`frontend/lib/kit*.test.mjs`, `tokensContrast`, `eslintKit`). A `visual.yml` in CIS, Booking and Partner asserts overflow, console errors and unnamed controls at 1440/390 in light and dark (ADR 0016 d9). Weak: **new**: no pixel baselines anywhere (0 `toHaveScreenshot` in the four repos), although ADR 0016 d9 says gallery shots are compared with committed baselines and that the gallery part "becomes required once its baselines are stable". So a token or component change is not diffed visually. | Gallery baselines committed and required (sec. 7 step 3). Web Vitals field data (**[AA-1201]**). |
| D13 | **Data visualisation** | **1** | No chart tokens. CIS charts borrow status hues as series colours: `SERIES_VARS = [accent, info, purple, green, red, slate]` (`frontend/lib/deliveryRange.ts:74`), so "series 5" looks like an error. The light `--aa-accent #DB9628` is 2.50:1 on white, under the 3:1 a graphic needs (WCAG 1.4.11). Chart chrome is CIS-local (`app/_kit/chart.ts`). `KpiTile` has no trend or target encoding (research b2b §7). Decorative sparklines sit in the tab order ([cis b8 B8-6](../pages/cis-admin--8-platform-reference-and-developer.md)). | The validated palette of sec. 6.6 in `tokens.css`, a kit `Sparkline` and chart chrome in core. |
| D14 | **Adoption per app** | **3** | Kit share of JSX (inv. §4): CIS **85 %** (4), Booking **59 %** / 69 % with wrappers (3), Partner **71 %**: Studio 67, CRM 75, Staff 57 (3). TripPlanner uses the tokens profile by design and has the best scale adoption: 133 type-token classes (3). The site has `tokens.css` only, with 52 raw font sizes (2). | ≥ 85 % in every full-profile app; local parts only as listed wrappers. |

## 3. Comparison with mature systems

| Practice | Atlassian | Carbon (IBM) | Polaris (Shopify) | Material 3 | AA kit today | Gap |
|---|---|---|---|---|---|---|
| **Token tiers** | Role names `foundation.property.modifier` (e.g. `color.icon.success`); "choose tokens based on meaning" ([tokens](https://atlassian.design/foundations/tokens/design-tokens)) | Role tokens (`$layer`, `$border-subtle`, `$support-error`); "each theme shares the same variables and roles, with only the value changing" ([themes](https://carbondesignsystem.com/elements/themes/overview/)) | Admin and app surfaces share one framework "for a consistent experience across the platform" ([Polaris](https://shopify.dev/docs/api/polaris)) | Colour roles with paired `on-*` colours and tone-based surface containers ([roles](https://m3.material.io/styles/color/roles), [surfaces](https://m3.material.io/blog/tone-based-surface-color-m3)) | One tier: role-ish `K` (47 keys) over hue-named CSS (`amber-bg8`). Only `on-accent` and `on-solid` are pairs (`tokens.css:139-144`) | A role tier with fg/bg pairs and surface levels (sec. 6.1) |
| **Themes** | Light, dark, plus density and motion as themes | Four themes: White, Gray 10, Gray 90, Gray 100 | Follows the Shopify admin | Light, dark, plus dynamic colour | Light and dark, plus a tenant accent layer (`brandTheme.ts`) | Comparable. Add surface steps, not more themes |
| **Lint on tokens** | `ensure-design-token-usage`: "hardcoded values ... will be considered violations", colour by default, with `domains` for spacing and shape ([rule](https://atlassian.design/components/eslint-plugin-design-system/ensure-design-token-usage/usage)) | Stylelint presets | n/a | n/a | Colour only (`no-hex-colour`, `no-raw-aa-var`); spacing, type and radius unguarded | **[AA-1201]**: add the spacing, type and shape domains Atlassian already guards |
| **Type** | Body 14/20, 12/16 secondary, headings 12-32, metric styles ([type](https://atlassian.design/foundations/typography)) | Productive vs expressive sets ([type](https://carbondesignsystem.com/elements/typography/overview/)) | System font | Type roles | Only a fluid marketing scale. Admin hand-sizes 11-28 px | A productive scale for apps, the fluid one for public pages (sec. 6.2) |
| **Density** | Density as a theme | Table rows 24/32/40/48/64 px, toolbar and pager matched ([table](https://carbondesignsystem.com/components/data-table/usage/)) | n/a | Density steps of 4 dp ([density](https://m3.material.io/foundations/layout/grids-spacing/density)) | Per-table boolean | `data-density` tokens (sec. 6.4) |
| **Messages** | One component per job: banner, flag, section message, inline ([messages](https://atlassian.design/foundations/content/designing-messages)) | Inline, toast, actionable notifications | Banner, toast | Snackbar, banner | Toast only (sticky for errors since AA-1199). No notice component, so pages build tinted boxes ([cis b2 X-4](../pages/cis-admin--2-tenants.md), [cis b6 X-4](../pages/cis-admin--6-ai-spend-and-writing-lab.md)) | Kit `Callout` (sec. 4 P7) |
| **Docs** | Usage, props, do/don't, accessibility and content guidance per component | Usage, style, code and a11y tabs per component | Component docs with examples | Specs and guidelines | A gallery and file comments | Doc page per component (D5) |
| **Visual regression** | Visual tests on components | Visual tests on components | n/a (public facts not checked) | n/a | Assertion-based visual job, no pixel diffs (D12) | Gallery baselines |

Takeaway: AA is close to Atlassian and Carbon on **how colour is governed** (single source, contrast-tested, lint as
errors). It is two levels behind them on **scales, density, messages and docs**. Those four are what make Carbon and
Atlassian products look consistent, so they are where effort pays most.

## 4. Missing patterns (kit gaps)

Ordered by how often the page notes ask for them and by how many apps would use them. "Ask" lists the notes that
propose the pattern. Each is built once in the CIS canonical `frontend/app/_kit/core` and synced (ADR 0016).

| # | Pattern | Ask (evidence) | Proposed shape | Linear |
|---|---|---|---|---|
| P1 | **`RecordLayout` + History tab** | README L3; Booking hotel record as a drawer ([b4 P4](../pages/booking-admin--b4-supply.md)); unbounded activity feeds ([b4 P5](../pages/booking-admin--b4-supply.md)); CRM trip one column (first pass); 8 mentions | Left: key facts, stage, owner. Middle: URL tabs. Right: party, tasks, tags. A `History` tab and an `ActivityList` with a `limit`, "Open in audit log", and fields equal to the subject dropped | none |
| P2 | **`NeedsYouNow`** + `KpiTile` v2 | README M2/M9; tile-link wrappers in Booking ([b1 X5](../pages/booking-admin--b1-shell-overview-personal-admin.md)); raw numbers and three counts for one queue ([cis b1 K-5, K-6](../pages/cis-admin--1-entry-and-home.md)); tiles that repeat totals ([booking b6 P4](../pages/booking-admin--b6-catalog-from-cis-.md)) | A strip of non-zero queues with a count, the age of the oldest item and one action. `KpiTile` gets `href`/`onSelect`, number formatting, `delta`, a `target` (editable in admin) and a `sparkline` | none |
| P3 | **`FilterBar` phone mode + `FilterChips`** | README M4; 5 home-made filter rows on 9 CIS pages, kit `FilterBar` used by none of them, and all the critical `select-name` nodes ([cis b3 X-1](../pages/cis-admin--3-aa-catalogue-pipeline-and-content-workspace.md)); filters that look unset ([crm b2 X-3](../pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md), shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b2-owner-calendar-agency-kinds-1440-light.webp`)); four filter looks in one batch ([crm b3 X-5](../pages/crm-web--batch-3-clients-and-travel-operations.md)); "Reset filters" in danger red ([booking b2 P1](../pages/booking-admin--b2-sales-trip-cases-and-proposals.md)) | Below 768 px: a search box plus "Filters (n)" opening a bottom sheet. Active-filter chips with "Clear filters" (neutral tone). `FilterChips` with `aria-pressed` and counts. `SegmentedControl` for exclusive scopes. All state in the URL | none (M4) |
| P4 | **`Tabs` v2**: overflow, URL, links | README M3; tabs lost on reload ([cis b4 X-4](../pages/cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.md)); 3-4 layers of switching, clipped at 390 ([cis b6 X-3](../pages/cis-admin--6-ai-spend-and-writing-lab.md), shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b6-13-phone-390-light-first-screens.webp`)); ARIA tabs that navigate ([crm b4 X-6](../pages/crm-web--batch-4-money.md)); tabs inside vs outside cards ([booking b3 P7](../pages/booking-admin--b3-b2b-and-operations.md)) | A "More" overflow menu plus scroll hint, `urlParam="tab"`, `variant="links"` (`<nav>` + `aria-current`), one placement rule (`PageTabs` under the header) | none |
| P5 | **`CommandPalette` + action registry** | Inventory K1 (4 copies, CIS/Booking 72 % identical); README L4; placeholder promises results the palette cannot give ([booking b1 X4](../pages/booking-admin--b1-shell-overview-personal-admin.md)) | Core palette. Each app registers search sources and role-checked actions, plus a shortcut registry and a `?` overlay | none |
| P6 | **Form hook + `SettingsPage`/`SettingsSection`** | README M7; 22 settings components hand-roll frame, feedback and fields ([crm b7 X-3](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md)); 5 forms with local `field` styles ([crm b6 X-5](../pages/crm-web--batch-6-settings-agency-team-and-channels.md), shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-mailbox-smtp-open-1440-light.webp`) vs shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b6-channels-1440-light-full.webp`)) | `useKitForm` (validate on blur, clear on fix, focus first error, leave guard). A page frame with breadcrumb, title, fixed width and `RoleGate`. A section with a sticky footer holding "Save" and an inline status | none (M7) |
| P7 | **`Callout`** (notice) | [cis b2 X-4](../pages/cis-admin--2-tenants.md), [cis b6 X-4](../pages/cis-admin--6-ai-spend-and-writing-lab.md), [studio B1-4, B2-4](../pages/content-studio--batch-2-create-and-content.md) | Tone, title, one line, optional action and dismiss. `role="status"` or `alert` by tone. Separate from the toast | none |
| P8 | **`RoleGate`** + use of `ReadOnly` | 5 "owner only" styles ([crm b7 X-2](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md)); read-only sessions offered writes ([cis b2 X-1](../pages/cis-admin--2-tenants.md), [cis b7 P-1](../pages/cis-admin--7-platform-people-operations-and-settings.md)); studio account pages gated by the server only ([studio B3-1](../pages/content-studio--batch-3-account.md)). `ReadOnlyProvider`/`WriteOnly` have 0 uses outside CIS (inv. §1) | Locked state (icon, who can change it, "Ask the owner"). Readable-but-not-writable pages render disabled values. The identity hook's `canWrite` includes the read-only flag | none |
| P9 | **`FactList`** (key-value, `dl`) | Inventory K2 (`<dt>` hand-built in 38 files, three `Fact`s in Booking); three `Row` copies in staff ([crm b8 X-4](../pages/crm-web--batch-8-aa-staff-console.md)); `CisField` read-only scroll box ([booking b6 P3](../pages/booking-admin--b6-catalog-from-cis-.md)) | Label/value rows or a grid, a mono option, a copy button, a read-only value | none |
| P10 | **Confirm-or-undo** + `ProposeDrawer` | Booking irreversible actions ([b3 P1](../pages/booking-admin--b3-b2b-and-operations.md)); maker-checker five ways ([b5 P1](../pages/booking-admin--b5-pricing.md)); CRM money and legal actions on one click ([b4 X-1](../pages/crm-web--batch-4-money.md), [b7 X-1](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md)); studio one-click publish ([B2-2](../pages/content-studio--batch-2-create-and-content.md)); README M11 | `ConfirmModal` that names the object and the consequence, an `undoableToast()` helper, and `ProposeDrawer` (reason, "who can approve", fixed footer) plus `PendingBand` | none (M11 covers browser dialogs only) |
| P11 | **`ImportFlow` + `FileDrop`** | Four import drawers with two flows, plus native file inputs ([booking b4 P3](../pages/booking-admin--b4-supply.md)); studio raw drop zone ([B1-4](../pages/content-studio--batch-1-overview-tours-brand.md)) | Template, then drop, then Check (dry run), then problems by sheet and row, then Import. Import is enabled only after a Check of the same file | none |
| P12 | **Typed fields** | `DateField` read-back (inv. K3, README M7) and the detached button ([booking b5 P5](../pages/booking-admin--b5-pricing.md)); free text for typed values ([booking b5 P2](../pages/booking-admin--b5-pricing.md)); tours picked by pasting a UUID ([cis b4 X-2](../pages/cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.md)); hard-coded currency lists ([booking b6 P1](../pages/booking-admin--b6-catalog-from-cis-.md)); planner combobox and stepper ([TP b](../pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--b-tripplanner-planner-share-and-legal-aa-demo-.md)); 3 search boxes ([cis B8-2](../pages/cis-admin--8-platform-reference-and-developer.md)) | `Combobox` (async), `CurrencySelect` (enabled currencies only), `CountrySelect`, `PercentField`, `MonthDayField`, `NumberStepper`, `SearchField` | none |
| P13 | **Load / no-match / error states** | DataTable says "No hand-made tours yet" on a no-match search ([cis b3 X-4](../pages/cis-admin--3-aa-catalogue-pipeline-and-content-workspace.md), shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/cis-admin/b3-16-content-workspace-empty-search-1440-light.webp`)); failures read as empty or "all clear" ([studio B3-4](../pages/content-studio--batch-3-account.md), [crm b1 X-1](../pages/crm-web--batch-1-entry-home-and-help.md), [crm b3 X-2](../pages/crm-web--batch-3-clients-and-travel-operations.md), [crm b5 X-1](../pages/crm-web--batch-5-grow.md), [crm b6 X-2](../pages/crm-web--batch-6-settings-agency-team-and-channels.md)) | DataTable `filtered` flag with a `noMatchTitle` and its own error look. A card-level `LoadError` (the studio Billing one, moved to the kit). Route states shipped in AA-1199 (`RouteStates.tsx`) | route-level only **[AA-1199 Q8]** |
| P14 | **`PageHeader` v2 + `PageNotFound`** | Names differ between nav, crumb and `h1` ([cis b1 K-7](../pages/cis-admin--1-entry-and-home.md)); hand-made back links ([crm b3 X-5](../pages/crm-web--batch-3-clients-and-travel-operations.md), [crm b8 X-4](../pages/crm-web--batch-8-aa-staff-console.md)); title icons in 18 places ([cis B8-2](../pages/cis-admin--8-platform-reference-and-developer.md)); 404 shells without a way back ([booking b5 P4, b6 P6](../pages/booking-admin--b6-catalog-from-cis-.md)) | Title from the IA label by default, `back` and `icon` props, one product-name constant. A `PageNotFound` with `h1` and a back link | `h1`/title only **[AA-1199 Q6]** |
| P15 | **Link family**: `ButtonLink`, `TextLink`, `InlineCode` | Hand-styled anchor buttons ([booking b4 P6](../pages/booking-admin--b4-supply.md)); `linkStyle` in 11 CIS files and 3 `Code` chips ([cis B8-2](../pages/cis-admin--8-platform-reference-and-developer.md)) | Next `Link` styled as a button. A text link with an external icon. Inline mono code | none |
| P16 | **`CenteredCard`** + product name | Two "card on cream" frames ([studio b4 X-1, X-2](../pages/content-studio--batch-4-access-and-legal.md)) | Promote CRM `components/CenteredCard.tsx` with a `logo` slot and tokens. One product-name string in the kit brand file | none |
| P17 | **DataTable details** | Empty action headers (129 axe nodes); `groupBy` ([booking b3 P4, P5](../pages/booking-admin--b3-b2b-and-operations.md)); identical region names ([crm b5 X-5](../pages/crm-web--batch-5-grow.md)); chrome on 3-row tables (shot (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/full/shots/crm-web/b5-reports-1440-light.webp`)); loader role (D7) | Visually hidden "Actions", `groupBy`, region named from the caption, pager and column picker hidden under one page, `role="status"` on the loader | chrome = README Q13 (not filed) |
| P18 | **One app shell** | Inventory §6 (4,000 lines); label-in-name and button-not-link nav ([cis b1 K-1, K-3](../pages/cis-admin--1-entry-and-home.md)); README L2 | Core `AppShell` over `ShellFrame`: sidebar from a nav config, `NavItem` as a Next `Link`, topbar slots (search, notifications, account menu with language and theme), bottom nav. Apps pass config only | none (L2) |
| P19 | **`TourCard`** | Inventory §4.4; README §3.2 | One card for TripPlanner, the studio Marketplace and Booking: photo, length, "from" price in USD, policy badges, no internal score | none |
| P20 | **Charts** | D13 | Series, sequential and diverging tokens (sec. 6.6), a kit `Sparkline` (`aria-hidden`, `tabIndex=-1`, plus a text summary) and chart chrome promoted from `app/_kit/chart.ts` | Sparkline a11y only **[AA-1199 Q14]** |

## 5. Local duplicates to fold into the kit

Counts are JSX uses (inv.) or files (page notes). "Fold" means: delete the local part, move its callers to the kit
part, and add a lint rule or test so it does not come back.

| Local part | Where | Size | Fold into | Effort |
|---|---|---|---|---|
| `PageTitle` (hard-coded Fahkwang) and `Panel` (11 px caps title) | Partner `components/PageTitle.tsx:5-48` | 63 + 179 uses | `PageHeader`, `Section` | M (codemod) |
| Studio `Card`, `CardHead`, `StickyBar`, `CtaLink` | Partner `_kit/local/studio/StudioCard.tsx:13-72` | 33 | `Section` (+ sticky footer), `ButtonLink` | M |
| `Pill` + per-entity `*StatusBadge` | Booking `ui/booking/StatusBadge.tsx:142` | 124 vs kit `Badge` 2 | `Badge` with an `orange` tone and a status map | M |
| `Fact` ×3, staff `Row` ×3, hand-built `<dt>` | Booking `_parts/DetailHeader.tsx:117`, `billing/_parts/BillFields.tsx:21`; Partner staff pages; 38 files | 86 + | `FactList` (P9) | M |
| Local `EmptyState`, `ErrorState`, `Section`, `Field`, `Stat`, `StatTile`, `Kpi`, `SectionLabel`, `Card`, `Pagination` | CIS `_components/auditPanels.tsx:18-47`, `consoleUi.tsx`, `erasureUi.tsx`, `spend/costOpsUi.tsx:26`, `trace/page.tsx:392`, `review-log/page.tsx:341`, `decisions/page.tsx:110`, `seo-intelligence/page.tsx:101` | 70 of CIS's 628 local uses (inv. §4.1) | kit states, `Section`, `Field`, `KpiTile`, `Eyebrow`, DataTable pager | S-M |
| Dead `FilterBar.tsx` (78 lines), `components/NavBar.tsx` (60) | CIS | 0 importers | delete | S |
| `DateInput` (typed read-back), native `type="date"` | Partner `components/DateInput.tsx:16` (24 uses); CRM settings ([b7 X-7](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md)) | 24 + 5 files | `DateField` with read-back (P12) | S |
| `LocaleSwitch` | Partner | 10 | `LangSwitch` | S |
| `FilterTabs`, `SavedTabs`, Bookings hand links | Partner `components/FilterTabs.tsx`; Booking `_parts/SavedTabs.tsx:11` | 5 + 10 | `Tabs variant="links" urlParam` (P4) | S |
| 5 currency formatters (one VND) | Partner `lib/ai.ts:64`, `lib/studio/tours.ts:97,111`, `lib/studio/format.ts:65`, `lib/studio/billingMoney.ts:82` | 5 | `Money`/`formatMoney`; extra currencies only from the admin setting | S |
| `AccessCard` vs `CenteredCard` | Partner studio vs CRM | 2 frames | kit `CenteredCard` (P16) | S |
| Upload page `Toast` (no role, no close) | CIS `upload/page.tsx:319-333` | 1 | kit `useToast` (the AA-1199 sticky error does not reach it today) | S |
| `Code` chips ×3, search boxes ×3, `linkStyle` in 11 files, local `StatusBadge` | CIS reference pages ([B8-2](../pages/cis-admin--8-platform-reference-and-developer.md)) | ~20 | `InlineCode`, `SearchField`, `TextLink`, kit `StatusBadge` | S |
| Local `field` style objects | CRM `TeamAdmin.tsx:20`, `MailboxSettings.tsx:25`, `SavedReplies.tsx:14`, `MessageTemplates.tsx:131`, `FormsAdmin.tsx:37`, `AgreementsView.tsx:15`, `PaymentsView.tsx:17`, `DataLifecycleView.tsx:27` | 8 | `Field` + `Input`/`Select` (and Partner `STAGED_RULES` on) | M |
| Command palettes ×4 | CIS `_kit/CommandPalette.tsx` 246, Booking `ui/local/CommandPalette.tsx` 216, studio `PortalCommandPalette.tsx` 217, CRM `SearchPalette.tsx` 220 | ~900 lines | P5 | M |
| Shells (sidebar, topbar, bottom nav, view-as banner) | CIS `app/_kit/*`, Booking `ui/local/*`, studio `_kit/local/studio/*`, `CrmShell` 357, `StaffShell` 122, `AcademyShell` 140, staff `SessionBanner` | ~4,000 lines | P18 | L |
| `const mono = "ui-monospace, …"` ×4 | Partner staff ([b8 X-4](../pages/crm-web--batch-8-aa-staff-console.md)) | 4 | `K`/`mono` from kit tokens | S |
| `PageError`/`PageSkeleton` vs `QueryError` | Booking `ui/booking/PageState.tsx:14,39`, `cases/_parts/QueryError.tsx:39` | 13 | kit `RouteStates` + `LoadError` | S |
| `--bk-font-*`, site `--f-mono` (IBM Plex) | Booking `ui/booking-tokens.css:12-15`; site `site.css:24-26` | 4 vars | `--aa-font-*` | S |
| TP local `SectionHeading` beside `SectionTitle` | TP `TourDetailView.tsx:98-108` ([TP a](../pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--a-tripplanner-catalog-aa-demo-anonymous-traveller-.md)) | 1 | `SectionTitle align="start"` (TP-local, B2C layer) | S |

## 6. Target visual direction for AA

**Direction in one line: calm ink and warm paper for work, gold as a signature.** The admin apps take the Linear and
Stripe restraint the research describes (one accent, fewer emphasis levels; research b2b §6). The public sites keep
the expressive "Golden Hour" layer TripPlanner already has. Brand gold marks identity and the primary action. It is
never body text, never a status and never the data colour that carries a value alone.

### 6.1 Colour roles (a role tier over the existing values)

Add role names as aliases of today's `--aa-*` values, so nothing changes visually on day one and the hue names can be
retired by codemod. New values are marked **new**. Every ratio was computed for this file with the WCAG formula
(the `contrast()` of the dataviz validator).

| Role token | Light | Dark | Check |
|---|---|---|---|
| `--aa-surface-page` | `#F8F6F2` (= bg) | `#0F141B` (= bg) | |
| `--aa-surface-card` | `#FFFFFF` | `#19212C` | text-primary 14.76 / 13.92:1 |
| `--aa-surface-raised` (popover, drawer) | `#FFFFFF` + `shadow-md` | **new** `#212B38` | dark text 12.29:1, subtle 5.97:1 |
| `--aa-surface-sunken` (toolbar, table header, footer band) | `#FAFAF8` (= panel-bg0) | `#1C242F` (= panel-bg0) | |
| `--aa-surface-inverse` (sidebar, tooltip, band) | `#1F2933` | `#141A22` | side text `#C9CFD8` 9.42:1 |
| `--aa-text-primary` | `#1F2933` | `#EAEEF4` | 13.67:1 on page |
| `--aa-text-body` | `#33363D` | `#D4DAE2` | 12.10 / 11.52:1 |
| `--aa-text-subtle` | `#5A6270` | `#A0A8B4` | 6.15 / 6.76:1 |
| `--aa-text-on-inverse-subtle` (nav group titles) | `#8A929D` at 12 px (AA-1199 used side-text2) | same | 4.69:1 |
| `--aa-text-link` | `#1D4ED8` | `#8FB0F5` | 6.70 / 7.49:1 |
| `--aa-text-accent` (gold text: links on cream, active label) | `#875D12` | `#F0C070` | 5.83 / 9.63:1 |
| `--aa-fill-accent` (primary button, active indicator) | `#DB9628` | `#E8A838` | fill only, never text |
| `--aa-fill-accent-hover` | **new** `#C4841D` | `#F0B04A` | on-accent `#1A1206` 5.88:1 |
| `--aa-on-accent` | `#1A1206` | `#1A1206` | 7.42 / 8.90:1 |
| `--aa-border` (dividers, cards) | `#E9E4DB` | `#2A3542` | decorative, no 3:1 needed |
| `--aa-border-input` (field and control boundary, WCAG 1.4.11) | **new** `#857E73` | **new** `#66748A` | 3.72:1 on page, 3.42:1 on dark card |
| `--aa-focus-ring` / `--aa-focus-halo` | `#1F2933` / `#DB9628` | `#EAEEF4` / `#E8A838` | shipped in AA-1199 |
| `--aa-danger-text` / `-fill-subtle` / `-border` | `#C20101` / `#FBE9E7` / `#F2C4BF` | `#F2746F` / `#3A1E1C` / `#6E3330` | 6.37 / 5.79:1 |
| `--aa-success-*` | `#276B4E` / `#E4F1E9` / `#86EFAC` | `#4FB488` / `#15301F` / `#2E6B4E` | 6.36 / 6.34:1 |
| `--aa-warning-*` | **`#B45309`** / `#FEF3C7` / `#FDE68A` | `#F0B04A` / `#38290F` / `#6B5420` | 5.02:1 (4.51 on its soft) / 8.50:1 |
| `--aa-info-*` | `#1E40AF` / `#DBEAFE` | `#A5BEF7` / `#1C2847` | 8.72 / 8.73:1 |
| `--aa-discovery-*` (new feature, AI) | `#5B21B6` / `#EDE9FE` | `#B99BF0` / `#2A1F42` | 8.98 / 6.96:1 |

Two decisions behind the table:

- **Warning moves away from the brand hue.** Today the kit warning (`--aa-kit-amber #8F5F16`) is nearly the same hue
  as `--aa-accent-deep #875D12`, so a warning pill and a gold active label look alike. `#B45309` (already
  `--aa-amber-strong`) is orange-brown and passes 4.5:1. Status pills also carry an icon, so hue is never the only cue.
- **The agency default accent is ink, not gold** (fixes [TP c X-2](../pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--c-tripplanner-agency-tenant-site.md)).
  When a tenant has no theme, `brandTheme.ts` should emit `accent #35495E` (slate) with `on-accent #FFFFFF`
  (9.27:1; slate as text on cream is 8.59:1). AA gold then appears only on AA's own surfaces.

### 6.2 Typography

Two scales, one per surface type (Carbon's productive vs expressive split; Atlassian body 14/20).

| Token (productive, admin apps and agency app) | Size / line | Weight | Face | Use |
|---|---|---|---|---|
| `--aa-type-caption` | 12 / 16 | 500 | Poppins | floor: table meta, badges, nav group titles |
| `--aa-type-small` | 13 / 18 | 400 | Poppins | secondary text, dense tables (compact) |
| `--aa-type-body` | 14 / 20 | 400 | Poppins | default UI and table cells |
| `--aa-type-body-strong` | 14 / 20 | 600 | Poppins | labels, buttons (sentence case, AA-1199 Q11) |
| `--aa-type-h3` | 16 / 24 | 600 | Poppins | section title |
| `--aa-type-h2` | 20 / 28 | 600 | Poppins | sub-page or drawer title |
| `--aa-type-h1` | 24 / 32 | 600 | Fahkwang | page title (one per page) |
| `--aa-type-metric` | 28 / 36 | 600 | Poppins, `tabular-nums` | KPI values |

Rules:

- **Fahkwang is for the page `h1` and the public display sizes only.** `brand.ts` lists it for "titles, big numbers",
  but its figures were not checked for tabular alignment. KPI numbers stay in Poppins with `tabular-nums` (`Money.tsx:34`
  and `KpiTile.tsx:100` already set it). Whether Poppins has a `tnum` feature was not verified here; check it before
  relying on alignment in tables.
- **Expressive scale** (TripPlanner and the site) keeps the fluid `--aa-text-display/h1/h3` (`tokens.css:279-281`) and
  adds the missing `--aa-text-h2: clamp(1.375rem, 1.2rem + 0.8vw, 1.875rem)` (22 → 30 px).
- **Vietnamese glyph fallback (new, D10):** `--aa-font-sans: var(--font-poppins, "Poppins"), var(--font-be-vietnam-pro,
  "Be Vietnam Pro"), system-ui, …`, with `Be_Vietnam_Pro` loaded in `core/fonts.ts` with the `vietnamese` subset only.
  Fallback works per glyph, so `ạ ấ ộ ự` render in a geometric sans close to Poppins instead of the OS font.
  Alternative: move UI text to Be Vietnam Pro entirely. That is a brand decision for the tech lead.
- Weights 400/500/600 only. No 700 under 16 px. No uppercase tracking in product UI. A 12 px uppercase kicker is
  allowed on public pages.

### 6.3 Space and radius (one scale each)

- **Space** (4-based, Carbon and Atlassian alike): `0, 2, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 96`. `tokens.css`
  gets `--aa-space-0_5: 2px` and `--aa-space-10: 40px` in order (renumber: `--aa-space-1..12`). `SPACE` in `tokens.ts`
  becomes `{ xs 4, sm 8, md 12, lg 16, xl 24, 2xl 32 }` (22 → 24, inv. T2).
- **Radius**: `sm 6` (badges, chips), `md 8` (inputs, square buttons), `lg 12` (cards, drawers, tiles), `xl 16`
  (dialogs, hero cards), `2xl 24` (hero search), `pill`. `RADIUS` in `tokens.ts` and the CSS scale become the same
  table. Consequence: TripPlanner's `rounded-card` goes 16 → 12 px (`tailwind.config.ts:76-81`). That is a visible
  change on the public site, so it ships with before/after shots (ADR 0016 d4).
- **Layout widths**: `--aa-width-form 720`, `--aa-width-settings 880`, `--aa-width-page 1280`, `--aa-width-wide 1440`.
  This replaces the 820/900/960/980 per-page values in CRM settings ([crm b7 X-3](../pages/crm-web--batch-7-settings-commercial-data-and-ai.md)).

### 6.4 Density

`<html data-density="comfortable|compact">`. The app default is set in admin settings (thresholds-in-admin rule), and
each person can override it in the account menu.

| Token | Comfortable | Compact |
|---|---|---|
| `--aa-row-h` (table row, list item) | 40 px | 32 px |
| `--aa-cell-px` | 16 px | 10 px |
| `--aa-control-h` (input, select, button md) | 36 px | 32 px |
| `--aa-table-font` | 14 px (`type-body`) | 13 px (`type-small`) |
| `--aa-gap-section` | 24 px | 16 px |

Targets stay ≥ 24 × 24 px in both modes (WCAG 2.5.8). Proposed defaults: Booking and CIS spend and jobs compact,
CRM and the studio comfortable. Booking's wrapper flag (`ui/booking/DataTable.tsx:4`) then becomes the setting.

### 6.5 Elevation and motion

Keep the three shadows (`tokens.css:150-152`) in light. In dark, convey elevation with `surface-raised` (one tone
lighter) plus the existing shadow, as Material's tone-based surfaces do. Motion tokens stay as they are
(`tokens.css:303-310`). Drawers and menus use `dur-base`/`ease-out`, hover uses `dur-fast`.

### 6.6 Data-visualisation palette (validated)

Categorical slots in fixed order. Gold is slot 2 in a darkened step, because `#DB9628` is 2.50:1 on white. Validated
with `validate_palette.js` (dataviz method): lightness band, chroma floor, adjacent CVD ΔE ≥ 8, normal-vision ΔE ≥
15 and 3:1 against the card, in both themes. Checked against card **and** page surfaces.

| Slot | Hue | Light (on `#FFFFFF` / `#F8F6F2`) | Dark (on `#19212C` / `#0F141B`) |
|---|---|---|---|
| 1 | ink blue | `#2B6CB0` | `#4F8FDB` |
| 2 | AA gold | `#B57A12` | `#C98C26` |
| 3 | rose | `#D0577E` | `#E2709C` |
| 4 | green | `#3C8A2E` | `#4FAF3C` |
| 5 | violet | `#6A4FC9` | `#8F7AE8` |
| 6 | teal | `#008C7E` | `#1FA898` |
| 7 | brick | `#C2532D` | `#E06B42` |
| 8 | plum | `#9B3FB0` | `#BC6DD0` |

Validator results: light all pass, worst adjacent CVD ΔE 9.1 (green and rose, deutan), normal-vision 16.8. Dark all
pass, CVD 10.1, normal 17.6. **All-pairs forms** (scatter, map, small multiples) are capped at slots 1-3: all pairs
pass in both modes (light CVD 9.1, normal 16.8; dark CVD 9.5, normal 17.6). From a 4th series on, fold into "Other"
or facet. The hue order is the safety mechanism, so do not reorder.

- **Sequential** (one hue, ink blue). Light: `#C9DCF2 #9DC0E8 #6FA1DB #4684C9 #2B6CB0 #1F5591 #163F6E`. For ordinal
  marks start at `#6FA1DB` (2.69:1, `--ordinal` pass). Dark ordinal: `#A9CBF1 #7DAEE8 #4F8FDB #3570B5 #2A5C99`
  (end step 2.39:1, pass).
- **Diverging**: ink blue ↔ brick (slots 1 and 7) with a neutral midpoint `#E9E4DB` light / `#2A3542` dark. Never gold
  at the midpoint. Validate each arm with `--ordinal` when the ramp is built (not done here).
- **Status in charts** uses the semantic roles of 6.1 (danger, warning, success, info) with icon and label, never a
  series slot. This replaces `SERIES_VARS` (`frontend/lib/deliveryRange.ts:74`).
- **Chart chrome**: gridline `--aa-line2` (`#F0EBE0` / `#222C38`), axis `--aa-border-input`, labels `--aa-text-subtle`,
  tooltip `--aa-surface-inverse` (today's `CHART_TOOLTIP`, promoted to core). Text never takes the series colour.

### 6.7 Token file shape (DTCG)

Keep `tokens.css` as the runtime file, and generate it from one DTCG JSON (`tokens.json`, format stable since
2025.10, [designtokens.org](https://www.designtokens.org/)) with three tiers: **palette** (hue steps), **role** (6.1,
references palette), **component** (e.g. `button.primary.bg` → `fill-accent`). The contrast test then reads the JSON,
and a Figma variables import becomes possible for Booking's Figma coverage work.

## 7. Path to level 4 (kit-first order)

| Step | What | Dimensions moved | Linear |
|---|---|---|---|
| 1 | Sync AA-1199 into Booking and Partner. Set a sync SLA | D6, D7 | AA-1199 (finish) |
| 2 | Role tier (6.1) as aliases plus a lint rule for `BRAND.` outside core; neutral tenant default; Vietnamese fallback font | D1, D8, D10 | **new** |
| 3 | Gallery pixel baselines made required. axe in the visual job | D12, D7 | partly **[AA-1201]** (axe); baselines **new** |
| 4 | Scales (6.2, 6.3) and lint, then codemod by area | D2 | **[AA-1201]** |
| 5 | Lint scope: CIS `app/_kit/**` and `components/`, Booking `ui/local/**`, Partner `STAGED_RULES` | D6 | **new** (inv. K7) |
| 6 | Component gaps P7, P9, P12, P13, P15, P17, plus the `Switch` label and `KpiTile` v2 | D3, D11 | **new** |
| 7 | Patterns P2, P3, P4, P6, P8, P10 with one adopting page each | D4 | **new** (README M2-M4, M7, M11) |
| 8 | Density tokens (6.4) and data-viz tokens (6.6) | D9, D13 | **new** |
| 9 | Fold the duplicates of sec. 5, then P1 `RecordLayout`, P5 palette, P18 shell | D4, D14 | **new** (README L2-L4) |
| 10 | Doc page per component and pattern in `/admin/docs`, "used by" generated | D5 | **new** |

## Not done in this step

- No browser run, screenshot or axe run of its own: the axe ranking in D7 re-reads the JSON files of the page and
  journey notes. Node counts include repeated captures of the same shell node.
- Poppins `tnum` support and Fahkwang figure style were not checked (font file inspection tool not installed).
- The proposed light/dark role values reuse existing token values except the 4 marked **new**. A full contrast-test
  run (`tokensContrast.test.mjs`) on the proposal was not done.
- Polaris facts are limited to what `shopify.dev/docs/api/polaris` states. Its token scale was not re-checked.
