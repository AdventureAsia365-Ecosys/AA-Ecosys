---
id: OPS-08-s300-uiux-full-system-inventory
title: "S300 full UI/UX audit: design-system inventory (kit vs local)"
description: "Every component and token of the UI kit core (CIS canonical), the CIS non-core kit, and per consumer app the local parts that duplicate, wrap or bypass the kit, with usage counts kit vs local and the lint scope that guards them."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-advisory]
---

# Design-system inventory: kit vs local (S300 full pass)

Read-only code audit. No browser run was needed for this part (no screenshots); every claim cites `file:line` on the
`origin/main` commits below, exported with `git archive` (local checkouts of CIS, Booking and Partner are behind).

| Repo | Commit (origin/main) | Kit copy | Profile | Pinned ref |
|---|---|---|---|---|
| AA-CIS-App | `23c73bc81` (2026-12-01) | canonical `frontend/app/_kit/core/` (50 files) | full | - |
| AA-Booking | `5d995453` (2026-12-01) | `frontend/ui/core/` | full | `fee08073` (`frontend/kit.lock.json`) |
| AA-Partner | `21371d1f` (2026-12-01) | `web/app/_kit/core/` | full | `fee08073` (`web/kit.lock.json`) |
| AA-TripPlanner-Web | `547bad4` (2026-11-30) | `frontend/ui/core/` (10 files) | tokens | `2c0cb0ca` |
| AA-Website | `6ec225d` (2026-11-29) | `site/assets/kit/tokens.css` only | tokens.css | `380515a8` |

**Copies are in sync.** Every file in the Booking and Partner copies is byte-identical to the canonical core
(`cmp`, 50/50); TripPlanner differs only in `MANIFEST.json` (older pin, tokens profile); the site's `tokens.css` has the
same SHA-256 as canonical (`17f8bc6c...`). The last canonical kit commit is `fee080733` (#1594), which is the pin of
Booking and Partner. Drift is therefore not in the copies; it is in what each app builds **next to** the kit.

Method for counts: a script resolves every `import` in an app's page/component files (tests and the core copy
excluded), maps barrel re-exports (`app/_kit/index.ts`, `ui/index.ts`) to their source layer, and counts JSX elements
`<Name` per layer. Components defined and used in the same file are not counted; type names are excluded. Counts are
static occurrences in source, not renders.

## 1. Kit core: components (CIS canonical `apps/AA-CIS-App/frontend/app/_kit/core/`)

64 exported React components in 24 `.tsx` files, plus hooks/helpers. Usage = JSX occurrences per app (Partner web split
into Studio `app/(studio)` + `_kit/local/studio` + `components/portal`, CRM `app/(crm)` + `components/*` except
`portal`, Staff `app/staff` + `components/staff`). TripPlanner renders **0** kit components (tokens profile, by design:
ADR 0016 decision 2, `docs/adr/0016-one-design-system-guarded-kit-copies.md:111-113`).

| Component | Defined at | CIS | Booking | Studio | CRM | Staff |
|---|---|---|---|---|---|---|
| `AiNotice` | `core/AiNotice.tsx:29` | 3 | 4 | 12 | 4 | 0 |
| `Button` | `core/Buttons.tsx:194` | 604 | 296 | 124 | 499 | 6 |
| `LinkButton` | `core/Buttons.tsx` | 51 | 27 | 20 | 3 | 0 |
| `IconButton` | `core/Buttons.tsx` | 27 | 23 | 15 | 1 | 0 |
| `ChipButton` | `core/Buttons.tsx` | 20 | 2 | 0 | 5 | 0 |
| `Switch` | `core/Buttons.tsx` | 6 | 2 | 0 | 3 | 0 |
| `SegmentedControl` | `core/Buttons.tsx` | 21 | 6 | 0 | 3 | 1 |
| `ButtonGroup` | `core/Buttons.tsx` | 6 | 1 | 0 | 0 | 0 |
| `ListButton` | `core/Buttons.tsx` | 3 | 7 | 5 | 2 | 0 |
| `Pressable` | `core/Buttons.tsx` | 16 | 6 | 7 | 1 | 0 |
| `ButtonStyles` | `core/Buttons.tsx:126` | 0 | 0 | 0 | 0 | 0 |
| `DataTable` | `core/DataTable.tsx` | 222 | 0 (+66 via `ui/booking/DataTable.tsx`) | 7 | 24 | 4 |
| `DateField` | `core/DateField.tsx` | 7 | 1 (+36 via `ui/booking/FormDateField.tsx`) | 0 | 0 | 0 |
| `DateText` | `core/DateText.tsx` | 56 | 147 | 0 | 0 | 0 |
| `Drawer` | `core/Drawer.tsx` | 52 | 16 (+48 via `ui/booking/FormDrawer.tsx`) | 5 | 2 | 0 |
| `FilterBar` / `FilterField` | `core/FilterBar.tsx` | 6 / 8 | 23 / 0 | 0 | 0 | 0 |
| `Field` | `core/FormControls.tsx` | 207 | 151 | 12 | 231 | 6 |
| `Input` | `core/FormControls.tsx` | 205 | 208 | 6 | 145 | 3 |
| `Select` | `core/FormControls.tsx` | 178 | 102 | 6 | 80 | 2 |
| `Textarea` | `core/FormControls.tsx` | 57 | 46 | 3 | 12 | 0 |
| `Checkbox` / `Radio` | `core/FormControls.tsx` | 39 / 3 | 14 / 1 | 2 / 0 | 21 / 1 | 1 / 0 |
| `GuidePanel` | `core/GuidePanel.tsx` | 3 | 0 | 0 | 0 | 0 |
| `KitGallery` | `core/KitGallery.tsx` | 2 | 1 | 0 | 0 | 0 |
| `KpiTile` | `core/KpiTile.tsx` | 176 | 76 | 0 | 27 | 0 |
| `LangSwitch` | `core/LangSwitch.tsx` | 1 | 1 | 0 | 0 | 0 |
| `LatencyStrip` | `core/LatencyStrip.tsx` | 2 | 0 | 0 | 0 | 0 |
| `Modal` / `ConfirmModal` | `core/Modal.tsx` | 40 / 48 | 20 / 47 (as `ConfirmDialog`) | 4 / 7 | 9 / 9 | 0 / 1 |
| `Money` | `core/Money.tsx` | 1 | 88 | 0 | 0 | 0 |
| `NavGroup` / `NavGroupHeader` | `core/NavGroup.tsx` | 1 / 0 | 1 / 0 | 2 / 0 | 0 (used in `_kit/local/CrmShell.tsx:53`) | 0 |
| `PageFrame` (+`Header`/`Body`) | `core/PageFrame.tsx` | 64 (+6/5) | 1 (+61 via `ui/booking/PageFrame.tsx`) | 2 | 1 | 0 |
| `ReadOnlyProvider` / `WriteOnly` / `ReadOnlyNote` | `core/ReadOnly.tsx` | 1 / 16 / 1 | 0 | 0 | 0 | 0 |
| `RowMenu` | `core/RowMenu.tsx` | 1 | 11 | 0 | 0 | 0 |
| `Section` | `core/Section.tsx` | 267 | 134 | 20 | 14 | 0 |
| `ShellFrame` | `core/ShellFrame.tsx` | 1 | 1 | 1 | (in `CrmShell.tsx`) | (in `StaffShell.tsx`) |
| `ToastProvider` (+`useToast`) | `core/Toast.tsx` | 34 | 1 | 7 | 0 | 0 |
| `TraceTimeline` | `core/TraceTimeline.tsx` | 2 | 0 | 0 | 0 | 0 |
| `Badge` | `core/primitives.tsx` | 561 | 2 | 31 | 177 | 12 |
| `StatusBadge` | `core/primitives.tsx` | 15 | 0 (re-exported as `KitStatusBadge`) | 5 | 1 | 0 |
| `Eyebrow` | `core/primitives.tsx` | 59 | 0 | 4 | 0 | 0 |
| `Spinner` / `LoadingScreen` | `core/primitives.tsx` | 41 / 28 | 3 / 0 | 2 / 3 | 1 / 0 | 0 |
| `SkeletonBar` / `SkeletonStyle` / `TableSkeleton` | `core/primitives.tsx` | 33 / 14 / 30 | 40 / 1 / 0 | 16 / 7 / 0 | 0 | 0 |
| `EmptyState` / `ErrorState` | `core/primitives.tsx` | 38 / 106 | 38 / 20 | 10 / 5 | 25 / 55 | 0 / 14 |
| `PageHeader` | `core/primitives.tsx` | 61 | 0 (inside the wrapper) | 18 | 0 | 0 |
| `Tabs` | `core/primitives.tsx` | 31 | 5 | 1 | 2 | 0 |
| `Breadcrumb` / `InfoTip` / `ScrollX` | `core/primitives.tsx` | 0 / 6 / 0 | 0 | 1 / 0 / 0 | 0 | 0 |
| `ModalStyles`, `PageHeaderStyles`, `ShellStyles`, `DataTableStyles`, `Providers` | style/infra injectors | internal | internal | internal | internal | internal |

Non-component core modules: `tokens.ts` (`K`, `RADIUS`, `SPACE`, `formatDate*`), `tokens.css`, `brand.ts`,
`brandTheme.ts`, `theme.ts`, `useTheme.ts`, `i18n.ts`, `useI18n.ts`, `kit.messages.ts`, `kitGallery.messages.ts`,
`aiNotice.messages.ts`, `format.ts`, `csv.ts`, `savedViews.ts`, `sidebarStore.ts`, `useSidebar.ts`, `useMediaQuery.ts`,
`useHydrated.ts`, `guide.ts`, `dataTableSearch.ts`, `dataTableRows.tsx`, `eslint-kit.mjs`, `check-kit-copy.mjs`,
`MANIFEST.json`.

**Never used by any app:** `Breadcrumb` except one studio use, `ScrollX`, `NavGroupHeader` (only through `NavGroup`).
**CIS-only** (no second app): `GuidePanel`, `LatencyStrip`, `TraceTimeline`, `ReadOnly*`, `TableSkeleton`, `Eyebrow`
(+ studio 4), `FilterField`. These were promoted or written for CIS; they are candidates for the KitGallery "used by"
column, not for removal.

## 2. CIS non-core kit (`apps/AA-CIS-App/frontend/app/_kit/*.ts(x)`, 23 files)

App-specific shell and helpers that sit beside the core: `AdminShell.tsx` (56 lines), `Sidebar.tsx` (334),
`Topbar.tsx` (358), `BottomNav.tsx` (86), `CommandPalette.tsx` (246), `StaffViewAsBanner.tsx` (80),
`SessionKeepAlive.tsx`, `MarkdownView.tsx`, `MermaidDiagram.tsx`, `adminNav.tsx`, `adminTokens.ts` (`KX`, 14 extra
colour names, `adminTokens.ts:8`), `api.ts`, `chart.ts`, `guideContent.ts`, `i18n.ts`, `theme.ts`, `useTheme.ts`,
`useAdminIdentity.ts`, `useReviewPendingCount.ts`, `useSessionAccess.ts`, `nav/shell/staffViewAs.messages.ts`,
`index.ts` (barrel). The barrel does not export `i18n`/`useI18n`, so 129 CIS files import `_kit/core/i18n` or
`_kit/core/useI18n` directly, against ADR 0016 decision 3 "pages import the barrel, never `core/`"
(`docs/adr/0016-one-design-system-guarded-kit-copies.md:127`); Booking does export them (`ui/index.ts`) and still has
296 files importing `ui/core/i18n` / `ui/core/useI18n` directly.

## 3. Tokens

**`core/tokens.css` (325 lines, 129 distinct `--aa-*` names).** Colour (both themes, `:root,[data-theme="light"]`
line 28, `[data-theme="dark"]` line 159): accent x5, amber x16 (`bg`..`bg8`), green x11, red x7, blue x7, purple x6,
side x6, panel x4, neutral x4, ink x3, on-* x3, shadow x3, plus `bg`, `card`, `body`, `line*`, `muted*`, `info*`,
`gold*`, `slate`, `scrim`, `hero-bg`, `toast-bg`. Theme-independent scales (line 273): fonts x3, fluid type
`--aa-text-display/h1/h3/lead/body/small/caption/kicker` (279-286), radius `sm 6 / md 12 / lg 16 / xl 24 / pill`
(288-292), space `1..10` = 4..96 px (294-295), z x3, motion `dur` x5 + `ease` x3, reduced motion under
`html[data-motion="reduce"]` (319).

**`core/tokens.ts` (135 lines).** `K` maps 47 colour roles to `var(--aa-*)` (line 21); `RADIUS = { sm 6, md 8, lg 12,
pill }` (134); `SPACE = { xs 4, sm 8, md 12, lg 16, xl 22 }` (135).

New findings on the token layer (not in the first pass unless marked):

| # | Finding | Evidence |
|---|---|---|
| T1 | **Two radius scales.** CSS says md 12 / lg 16, TS says md 8 / lg 12. CIS/CRM read `RADIUS` (111 / 39 uses); Booking re-types the TS numbers into Tailwind instead of referencing a token; TripPlanner reads the CSS scale (`rounded-chip/tile/card/panel/pill`, 62 uses). The same "card" is 12 px in admin apps and 16 px on TripPlanner. (First pass noted the CRM mismatch; Booking and TP are new.) | `tokens.ts:134`; `tokens.css:288-292`; Booking `app/globals.css:63-65`; TP `tailwind.config.ts:76-81` |
| T2 | **`SPACE.xl = 22`** is off the 4/8 grid and matches no `--aa-space-*` (20 or 24). | `tokens.ts:135`; `tokens.css:294` |
| T3 | **Scales exist but only TripPlanner reads them.** `var(--aa-space-*)`, `var(--aa-text-*)`, `var(--aa-radius-*)`, `var(--aa-dur/ease-*)`: 0 uses in CIS, Booking, Partner; TP 133 type-token classes, 33 motion uses. `SPACE.*` 4 uses (CIS), 0 elsewhere. Raw `fontSize:` numbers: CIS 2,055, Partner 1,956, Booking 31 (+696 `text-[Npx]`, 573 of them `text-[13px]`). Covered by **AA-1201** (type/spacing tokens + lint); counts here supersede the first pass's partial scan. | grep over `app`, `components`, `ui/booking`, `ui/local` |
| T4 | **No `--aa-text-h2`.** The fluid scale jumps display -> h1 -> h3; every app hand-sizes h2. Add it with AA-1201. | `tokens.css:279-281` |
| T5 | **Font tokens duplicated under app prefixes.** Booking defines `--bk-font-sans/display/mono` with the same families as `--aa-font-*`; the site defines `--f-display/--f-sans` as aliases and `--f-mono` as IBM Plex Mono while the kit says JetBrains Mono. | Booking `ui/booking-tokens.css:12-15`; site `site/assets/css/site.css:24-26`; `tokens.css:274-276` |
| T6 | **Two "dark band" palettes for the two public surfaces.** TP `--tp-band #1F2933` / accent `#E8B865`; site `--web-band #35495E` / `#F0C070`. Same role (navy CTA band, header, footer), different values: a promotion candidate (`--aa-band*`) if both should read as one brand. | TP `ui/tokens.css:30-33`; site `site.css:10,31` |
| T7 | Colour names by hue (`amber-bg..bg8`, `purple*`) | first pass L5; not repeated |

## 4. Consumer apps: local parts that duplicate, wrap or bypass the kit

Legend: **W** = wrapper on a kit part (allowed, ADR 0016 decision 3 (a)/(b)); **D** = duplicate of a kit role built
without it; **P** = same part in 2+ apps, so the promotion rule (`0016...md:125-126`) says it belongs in core;
**B** = by design (ADR).

### 4.1 CIS admin (`apps/AA-CIS-App/frontend`, 455 files scanned)

| Local part | Kit equivalent | Kind | Uses | Evidence |
|---|---|---|---|---|
| `EmptyState`, `ErrorState` (same names as kit) | `EmptyState`, `ErrorState` | D | 4 files | `app/admin/_components/auditPanels.tsx:24,36` |
| `Field`, `Section`, `InlineError`, `WriteModal` | `Field`, `Section`, `ConfirmModal` | D (Field/Section), W (WriteModal) | 2 files | `app/admin/tenants/agencies/consoleUi.tsx:20,32,49,62` |
| `Field`, `InlineError` | `Field` | D | | `app/admin/aa-content/AaContentEditor.tsx:78,91` |
| `Section`, `Notice` | `Section` | D | 5 files | `app/admin/tenants/data-erasure/erasureUi.tsx:21,34` |
| `Card` | `Section` | D | 1 file (Overview) | `app/admin/overview/_status/ui.tsx:26` |
| `Stat` | `KpiTile` | D | 4 files | `app/admin/spend/costOpsUi.tsx:26` |
| `Pagination` | `DataTable` pager | D | 4 files | `app/admin/_components/Pagination.tsx:15` |
| `FilterBar` (78 lines) | `FilterBar` | D, **dead** (no importer) | 0 | `app/admin/_components/FilterBar.tsx:27` |
| `components/NavBar.tsx` (60 lines, old top nav) | `Sidebar` | **dead** (no importer) | 0 | `components/NavBar.tsx` |
| Shell: Sidebar, Topbar, BottomNav, CommandPalette, ViewAs banner | none in core | P | 1 each | `app/_kit/*.tsx` (sec. 2) |

Totals (JSX occurrences): kit core **3,493** (56 of 64 components used), CIS shell 11, app-local 628 -> kit share
**85 %**. Local components with a kit name (`Section` 30, `Field` 21, `EmptyState` 10, `ErrorState` 9) account for 70
of the 628.

### 4.2 Booking staff admin (`apps/AA-Booking/frontend`, 420 files)

| Local part | Kit equivalent | Kind | Uses | Evidence |
|---|---|---|---|---|
| `DataTable` (compact density, CSV guard) | `DataTable` | W | 66 | `ui/booking/DataTable.tsx:1-5` |
| `PageFrame` (wide column, Booking gutter) | `PageFrame` | W | 61 | `ui/booking/PageFrame.tsx:1-6` |
| `FormDrawer` (dirty guard, 422) | `Drawer` | W | 48 | `ui/booking/FormDrawer.tsx:1-5` |
| `DateField` = `FormDateField` | `DateField` | W | 36 | `ui/booking/FormDateField.tsx` |
| `FormField`, cases `Field` | `Field` | W | 130 + 49 | `app/(staff)/_parts/FormField.tsx:14`; `app/(staff)/cases/_parts/fields.tsx:27` |
| `Pill` + per-entity `*StatusBadge` | `Badge` / `StatusBadge` | D (adds `orange` tone) | 124 (+ per-entity badges) | `ui/booking/StatusBadge.tsx:142`; kit `Badge` used 2x |
| bill `Field` (plain `<label>`, no ARIA/error) | `Field` | D | | `app/(staff)/billing/_parts/BillFields.tsx:8` |
| `Fact` x3 (two looks: uppercase 11.5 px vs 12 px) | none (no key-value part in kit) | D, P | 86 | `app/(staff)/_parts/DetailHeader.tsx:117`; `billing/_parts/BillFields.tsx:21` |
| `PageError`/`PageSkeleton` and `QueryError` (two 403/404 views) | `ErrorState`, `SkeletonBar` | W, but two of them | 7 + 6 | `ui/booking/PageState.tsx:14,39`; `app/(staff)/cases/_parts/QueryError.tsx:39` |
| `SavedTabs` (URL status tabs) | `Tabs` | W, P (CRM `FilterTabs`) | 10 | `app/(staff)/_parts/SavedTabs.tsx:11` |
| `TimeField`, `Stepper`, `PersonCell`, `Code`, `LightTable`, `ExportCsvButton`, `PricePanel`, `NotificationPopover`, `FromCis`, `CisPhoto`, `WaveFrame` | none | Booking-specific | | `ui/booking/*.tsx` |
| Shell: `AdminShell`, `Sidebar` (321), `Topbar` (411), `BottomNav` (73), `CommandPalette` (216), `ViewAsBanner` (80) | CIS `app/_kit/*` | P | | `ui/local/*.tsx` |

Totals: kit core **1,575** (41 used), `ui/booking` 494 (of which 211 are the four kit wrappers), `ui/local` 46,
app-local 546 -> kit share **59 %**, **69 %** counting the wrappers. `--bk-*` tokens: 8 (`ui/booking-tokens.css`).

### 4.3 AA-Partner web (`apps/AA-Partner/web`, 438 files: Studio 132, CRM 214, Staff 23)

| Local part | Kit equivalent | Kind | Uses | Evidence |
|---|---|---|---|---|
| `PageTitle` (hard-coded `'Fahkwang'` family, 24 px) | `PageHeader` | D | 63 (CRM 57, staff 7); kit `PageHeader` 0 in CRM | `components/PageTitle.tsx:5-24` |
| `Panel` (uppercase 11 px title, radius 10) | `Section` | D | 179 (CRM 166) vs kit `Section` 14 | `components/PageTitle.tsx:26-48` |
| Studio `Card`, `CardHead`, `ProgressBar`, `TextLink`, `CtaLink`, `StickyBar` | `Section`, `LinkButton` | D | 33 | `app/_kit/local/studio/StudioCard.tsx:13-72` |
| `DateInput` (reads typed date back) | `DateField` (0 uses in Partner) | D, worth promoting | 24 | `components/DateInput.tsx:16` |
| `LocaleSwitch` (form POST) | `LangSwitch` (0 uses) | D | 10 | `components/LocaleSwitch.tsx` |
| `FilterTabs` (URL status tabs) | `Tabs` | W, P (Booking `SavedTabs`) | 5 | `components/FilterTabs.tsx` |
| `ReportTable` | `DataTable` | W | 11 | `components/reports/ReportTable.tsx:1-4` |
| `SectionSkeleton` | `Section` + `SkeletonBar` | W | 8 | `app/(studio)/portal/_components/SectionSkeleton.tsx:9` |
| Money: `Intl`/`toLocaleString` currency formatters in 4 lib files (one VND branch) | `Money` / `formatMoney` (0 uses) | D | | `lib/ai.ts:64`; `lib/studio/tours.ts:97,111`; `lib/studio/format.ts:65`; `lib/studio/billingMoney.ts:82` (`vi-VN`/`VND`) |
| Raw form controls in CRM: 109 visible `<input>` (not hidden/file), 67 `<select>` | `Input`, `Select` | B? see sec. 5 L2 | | e.g. `components/proposals/ProposalPanel.tsx:387,391` |
| Shells: `CrmShell` (357), `StaffShell` (122), `AcademyShell` (140), studio `PortalShell` (99) + `PortalSidebar` (289) + `PortalTopbar` (231) + `PortalBottomNav` (43) + `PortalCommandPalette` (217), CRM `SearchPalette` (220) | `ShellFrame` + CIS shell | P | | `app/_kit/local/**`; `components/search/SearchPalette.tsx` |

Totals: kit core **1,827** (39 used), `_kit/local` 46, app-local 685 -> kit share **71 %** (Studio 67 %, CRM 75 %,
Staff 57 %). Partner does not use `DateField`, `DateText`, `Money`, `FilterBar`, `RowMenu`, `LangSwitch` at all.

### 4.4 TripPlanner (`apps/AA-TripPlanner-Web/frontend`, 116 files)

Tokens profile only; its B2C components are a separate brand surface by decision (ADR 0016
`0016...md:111-113`), so they are **B**, not drift: `ui/Button.tsx:29`, `ui/Badge.tsx:15`, `ui/States.tsx:8,20,34`
(`EmptyState`/`ErrorState`/`LoadingState`), `ui/AiNotice.tsx:26` (wording from the kit `aiNotice.messages.ts`),
`ui/Icon.tsx`, `ui/ThemeToggle.tsx`, `ui/SiteLink.tsx`, plus 25 `components/*.tsx` and 31 `components/site/*.tsx`.
JSX: local `ui/` 150, app components 179, kit 0. `--tp-*` tokens: 28 names (`ui/tokens.css`). Adoption of kit
token scales is the best of all apps (T3). Cross-app candidate: `TourCard` here and studio
`app/(studio)/portal/_components/marketplace/TourCard.tsx` (first pass: one kit `TourCard`).

### 4.5 AA-Website (`apps/AA-Website/site`, static)

`site.css` (609 lines) reads 21 distinct `--aa-*` tokens 392 times and defines 16 local variables (`--web-*`, `--f-*`,
`--ease`, `site.css:10-31`). Bypass: 52 raw `font-size` px/rem values and 7 `clamp()`s, 0 `--aa-text-*`; 176 raw
`padding`/`margin`/`gap` values, 0 `--aa-space-*`; 12 hex literals (band palette, T6); its own `--ease` instead of
`--aa-ease-*`. No component layer (CSS classes only); covered by AA-1201 for scales.

## 5. Lint scope: where the kit rules do not reach (new)

The kit rules (`core/eslint-kit.mjs:16-34`) only guard the paths each app lists, so the duplicates above sit mostly in
unguarded folders.

| App | Kit rules run on | Not covered | Evidence |
|---|---|---|---|
| CIS | `app/**` minus `app/_kit/**` | the whole CIS shell (`app/_kit/Sidebar.tsx`, `BottomNav.tsx` with the gold-text bug of Q3, `CommandPalette.tsx`) and `components/` (dead `NavBar.tsx`) | `frontend/eslint.config.mjs:35-40` |
| Booking | `app/**`, `ui/booking/**` (button rule off there) | `ui/local/**` (the whole staff shell) | `frontend/eslint.config.mjs:23-28` |
| Partner | `app/**`, `components/**` minus core | **`no-raw-form-control` (rule 8) is not on**: Partner passes only `no-legacy-kit`, not `STAGED_RULES`, so 109 raw inputs / 67 selects in CRM are unguarded (the header plans "Partner S6c") | `web/eslint.config.mjs:42-47`; `core/eslint-kit.mjs:27-31,381` |
| TripPlanner | `app`, `components`, `ui` | 5 of 8 rules off (`no-raw-main/table/dialog`, `no-hand-styled-button`, `no-legacy-kit`) and rule 8 not on: by design for the B2C surface | `frontend/eslint.config.mjs:23-33` |

All four `eslint-suppressions.json` are empty except TripPlanner (25 `aa-kit/no-hex-colour`), so within the guarded
paths the rules hold.

## 6. Shell and palette duplication (adds numbers to first pass L2/L4)

| Part | CIS `app/_kit` | Booking `ui/local` | Studio `_kit/local/studio` | CRM | Similarity |
|---|---|---|---|---|---|
| Shell | `AdminShell` 56 | `AdminShell` 80 | `PortalShell` 99 | `CrmShell` 357, `StaffShell` 122, `AcademyShell` 140 | all on core `ShellFrame` (235 lines) |
| Sidebar | 334 | 321 | 289 | inside `CrmShell` | CIS vs Booking 24 % lines equal |
| Topbar | 358 | 411 | 231 | inside `CrmShell` | 29 % |
| BottomNav | 86 | 73 | 43 | - | 42 % |
| Command palette | 246 | 216 | 217 | `SearchPalette` 220 | **CIS vs Booking 72 % (167 lines equal)**; studio 31 % |
| View-as banner | `StaffViewAsBanner` 80 | `ViewAsBanner` 80 | - | - | 40 % |

About 4,000 lines of shell chrome sit around one 235-line `ShellFrame`. The palette is the clearest promotion case:
four copies, two of them 72 % identical. First pass L4 proposes the merge; **no Linear issue covers it yet**
(AA-1199/1200/1201 do not).

## 7. Promotion candidates (P) and kit gaps, ranked

| # | Candidate for core | Apps today | Why | Linear |
|---|---|---|---|---|
| K1 | `CommandPalette` + action registry | CIS, Booking, Studio, CRM | 4 copies, 72 % overlap CIS/Booking (sec. 6) | none (first pass L4) |
| K2 | `FactList` / key-value (`dl`) | Booking 3 `Fact`s, CIS 9 files, CRM 16 files with `<dt>` | no kit part; two looks in Booking alone | none |
| K3 | `DateField` "read back" (from CRM `DateInput`) | CRM 24, Booking (wrapper), CIS 7 | first pass M7 | none (M7) |
| K4 | URL status tabs (`SavedTabs` / `FilterTabs`) | Booking, CRM | same pattern, two implementations | none |
| K5 | `PageHeader` replaces CRM `PageTitle`; `Section` replaces `Panel` / studio `Card` | CRM 63 + 179, studio 22 | kit parts exist, unused | Q6 `h1` in AA-1199 covers the header only |
| K6 | Delete dead CIS `FilterBar.tsx`, `components/NavBar.tsx`; replace CIS local `EmptyState/ErrorState/Section/Field/Stat/Pagination` | CIS | shadowing names hide kit fixes (AA-1199 Q7/Q8 will not reach them) | none |
| K7 | Partner turns on `STAGED_RULES`; CIS/Booking extend kit rules to `app/_kit/**` and `ui/local/**` | CIS, Booking, Partner | sec. 5 | AA-1201 is about type/spacing lint, not this |
| K8 | One radius scale; `SPACE.xl` 22 -> 24; add `--aa-text-h2`; drop `--bk-font-*` | all | T1, T2, T4, T5 | AA-1201 (tokens) |
| K9 | Money through kit `Money` / `formatMoney` in Partner; the extra currencies (a `vi-VN`/VND branch today) come from the admin currency setting, not from a local formatter (USD-only rule: hidden, not dropped) | Partner | 5 local currency formatters | none |
