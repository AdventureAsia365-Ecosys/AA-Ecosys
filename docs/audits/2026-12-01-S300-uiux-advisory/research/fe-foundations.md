# FE/UX foundations for data-dense B2B web apps (research notes, S300)

Scope: admin consoles and back offices (CIS admin, Booking staff admin, CRM web / tenant portal). Primary sources
only; every point carries its source URL. Fetched 2026-12-01. "AA hook" lines point at the shared kit
(`apps/AA-CIS-App/frontend/app/_kit/core/`, ADR 0016) where a principle maps to an existing file; they are
observations from reading code, not page audits.

## 1. Visual hierarchy

- Hierarchy comes from contrast (value, saturation), scale and grouping; cap contrast treatments at about 3,
  "If everything is contrasted, then nothing stands out"; save red/warm colours for warnings and errors.
  https://www.nngroup.com/articles/visual-hierarchy-ux-definition/
- Use no more than about three text sizes per view; make the most important element the biggest and limit large
  elements to two. Check with the squint (blur) test. Same source.
- Grouping: proximity and white space first, borders/backgrounds (common region) sparingly.
  https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ ; https://lawsofux.com/ (Proximity, Common Region)

## 2. Spacing scale and 4/8-pt grid

- Atlassian: 8 px base (`space.100`); tokens are multiples (`space.050` 4, `space.150` 12, `space.200` 16,
  `space.300` 24 ... `space.1000` 80). Small tokens for icon gaps / table-cell / input padding, medium for button
  padding and component gaps, large for page layout. "Use space tokens instead of raw pixel or REM values."
  https://atlassian.design/foundations/spacing
- Carbon: `$spacing-01..13` = 2, 4, 8, 12, 16, 24, 32, 40, 48, 64, 80, 96, 160 px, "multiples of two, four, and
  eight", paired with the 2x grid and type scale. https://carbondesignsystem.com/elements/spacing/overview/
- Material: density steps are fixed 4 dp changes; stacked elements inside a component are separated in 4 dp
  increments. https://m3.material.io/foundations/layout/grids-spacing/density
- AA hook: kit already has a 4-based scale `--aa-space-1..10` (`_kit/core/tokens.css:294-295`), but the header note
  says "the CIS admin does not read them yet (its components use `K` numbers)" (`tokens.css:272-273`), and kit
  components still use literal pixel values (e.g. `DataTable.tsx:405`, `:749`).

## 3. Typography scale

- Product UI uses a compact ("productive") type set; expressive/responsive sizes are for marketing and would
  distract in product. Carbon scale from 12 px: 12, 14, 16, 18, 20, 24, 28, 32 ...
  https://carbondesignsystem.com/elements/typography/overview/
- Atlassian: body default 14/20 (`font.body`) in components and limited space; 16/24 only for long-form reading;
  12/16 for secondary text; heading tokens 12-32 px; dedicated `font.metric.*` styles for numbers. One h1 per page,
  no skipped heading levels, use heading styles (not ad-hoc bold) for sections.
  https://atlassian.design/foundations/typography
- Numbers in tables/KPIs: tabular figures (`font-variant-numeric: tabular-nums`) so digits align in columns.
  https://www.w3.org/TR/css-fonts-4/ (section 6.7 font-variant-numeric)
- AA hook: kit type tokens are fluid marketing-style (`--aa-text-display`/`h1` use `clamp`, body 1rem = 16 px,
  `tokens.css:278-286`); admin components hard-code 11/12/13/14 px inline (`DataTable.tsx:164,442,539,621,650`).
  `Money.tsx:34` and `KpiTile.tsx:100` already use tabular-nums (good).

## 4. Colour: semantic tokens, layers, dark mode

- Use role-based tokens (`$layer`, `$border-subtle`, `$support-error`) not hex; the role stays, the value changes per
  theme, which enables light/dark and inline theming. Interaction states as fixed palette steps (hover half step,
  active two steps, selected one step); focus border Blue 60 on light, white on dark.
  https://carbondesignsystem.com/elements/color/overview/
- Atlassian naming `foundation.property.modifier` (e.g. `color.icon.success`); "Choose tokens based on meaning ...
  not specific values" — matching by colour breaks other themes. Themes also cover density, reduced motion.
  https://atlassian.design/foundations/tokens/design-tokens
- shadcn/ui: background/foreground pairs (`primary` + `primary-foreground`), tokens `background, card, popover,
  primary, secondary, muted, accent, destructive, border, input, ring, chart-1..5, sidebar-*`, dark mode overrides
  the same variables under `.dark`, colours in `oklch()`. https://ui.shadcn.com/docs/theming
- Material 3: dark surfaces use tone-based surface roles (Surface Container Lowest ... Highest, Surface Dim/Bright)
  instead of elevation overlays. https://m3.material.io/blog/tone-based-surface-color-m3
- Contrast: text 4.5:1 (large text 3:1); UI component boundaries, states and meaningful graphics 3:1; colour never
  the only signal. https://www.w3.org/WAI/WCAG22/quickref/ (1.4.1, 1.4.3, 1.4.11)
- Token interchange standard: DTCG format, first stable version 2025.10 (Figma, Style Dictionary, Tokens Studio,
  Penpot ... adopt it). https://www.designtokens.org/
- AA hook: kit has `data-theme` light/dark with prefers-color-scheme fallback (`tokens.css:17-29,159`), but the `K`
  map mixes semantic names (`danger`, `success`, `info`) with hue names (`amber`, `purple`, `slate`)
  (`_kit/core/tokens.ts:21-46`).

## 5. Density modes

- Dense layouts suit lists, tables and long forms ("easier to scan, view, and compare"); users should opt in;
  do not apply density to text fields by default or shrink targets below the minimum.
  https://m3.material.io/foundations/layout/grids-spacing/density ; https://m3.material.io/blog/material-density-web
- Carbon table sizes: xs 24, sm 32, md 40 (default), lg 48, xl 64 px; toolbar, batch bar and pagination heights
  match row height. https://carbondesignsystem.com/components/data-table/usage/
- Atlassian treats density as a theme (token values), not per-component flags.
  https://atlassian.design/foundations/tokens/design-tokens
- AA hook: density today is a per-table boolean `compact` (`DataTable.tsx:140,405`), no app-wide density setting.

## 6. Data tables (the core B2B surface)

- Support four tasks: find records, compare, view/edit one row, act on records. Readable identifier as the first
  column, columns ordered by importance, visible active filters; freeze header row/column when larger than screen;
  light borders / zebra / hover highlight; nonmodal side panel keeps context better than a modal; batch actions via
  checkboxes + Select all. https://www.nngroup.com/articles/data-tables/
- Toolbar: up to 5 global actions, overflow beyond; batch bar replaces toolbar while selecting and disables row
  actions; three sort states with visible arrow on sorted column; pagination at bottom with items-per-page.
  https://carbondesignsystem.com/components/data-table/usage/

## 7. Component libraries (what to borrow)

- Radix Primitives: WAI-ARIA authoring-practice roles, keyboard support and focus management (e.g. AlertDialog
  focuses Cancel) built in; labels remain the developer's job. https://www.radix-ui.com/primitives/docs/overview/accessibility
- shadcn/ui: copy-in components on Radix + CSS-variable tokens (above). https://ui.shadcn.com/docs/theming
- Carbon (IBM) is the best public reference for enterprise data density (tables, productive type).
  https://carbondesignsystem.com/components/data-table/usage/
- Shopify admin apps: match the host admin's look and behaviour, consistent spacing, clear header hierarchy, built
  with accessibility. https://shopify.dev/docs/apps/design

## 8. WCAG 2.2 AA essentials

- New in 2.2 at A/AA: 2.4.11 Focus Not Obscured (sticky headers/toasts must not fully cover the focused element),
  2.5.7 Dragging Movements (single-pointer alternative to drag, e.g. column reorder, kanban), 2.5.8 Target Size
  24x24 CSS px (or spacing), 3.2.6 Consistent Help, 3.3.7 Redundant Entry, 3.3.8 Accessible Authentication; 4.1.1
  Parsing removed. https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/
- Core carry-overs for admin apps: 1.3.1 Info and relationships (real `<th>`, labels), 1.4.10 Reflow at 320 px
  (data tables exempt), 1.4.13 hover content dismissible, 2.1.1 keyboard, 2.4.7 focus visible, 3.3.1/3.3.2 errors
  and labels in text, 4.1.2 name/role/value, 4.1.3 status messages announced without moving focus (save toasts,
  result counts). https://www.w3.org/WAI/WCAG22/quickref/

## 9. Performance: Core Web Vitals and Next.js

- Good = LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1, at the 75th percentile, split mobile/desktop; INP replaced FID
  in 2024. https://web.dev/articles/vitals
- LCP = TTFB + load delay + load duration + render delay; fixes: `fetchpriority="high"` on the LCP image, never
  lazy-load it, SSR/prerender, CDN. https://web.dev/articles/optimize-lcp
- INP: keep handlers light, yield to the main thread, smaller DOM, `content-visibility` for off-screen content,
  beware big client-rendered HTML (large tables). https://web.dev/articles/optimize-inp
- CLS: set image dimensions/aspect-ratio, reserve space for late content (skeletons), font metric overrides /
  `font-display`, animate `transform` only. https://web.dev/articles/optimize-cls
- Next.js: Server Components by default, check `"use client"` boundary placement, `loading.js` + Suspense
  streaming, parallel data fetching, `next/font` (self-hosted, less layout shift), `next/image`, `next/script`,
  `global-error.tsx`/`not-found`, `eslint-plugin-jsx-a11y`, `useReportWebVitals` for field data,
  `@next/bundle-analyzer`. https://nextjs.org/docs/app/guides/production-checklist
- AA hook: kit `tokens.css:267-270` says CIS, Partner and Booking load fonts via a Google Fonts `<link>` (only
  TripPlanner uses next/font). A grep of `apps/AA-CIS-App/frontend` found no `useReportWebVitals` / bundle analyzer.

## 10. Feedback, loading, empty and error states

- Response limits: 0.1 s feels instant, 1 s keeps flow (show busy state beyond), 10 s keeps attention (progress
  bar with percent + cancel beyond). https://www.nngroup.com/articles/response-times-3-important-limits/
- Skeleton for full-page loads (< 10 s), spinner for one module (2-10 s), progress bar for > 10 s or processes;
  nothing under 1 s; skeletons do not replace performance work.
  https://www.nngroup.com/articles/skeleton-screens/
- Empty states: tell system status (loading vs failed vs no data), teach the feature in context, give a direct CTA;
  never show "No records" while still loading. https://www.nngroup.com/articles/empty-state-interface-design/
- Errors: next to the field, colour + icon, plain language (hide codes), specific problem + next step, keep the
  user's input, validate inline only for error-prone fields, not on blur of empty fields.
  https://www.nngroup.com/articles/error-message-guidelines/

## 11. Heuristics and Laws of UX that matter most for back offices

- Nielsen 10: visibility of system status; match the real world; user control (undo/cancel); consistency and
  standards; error prevention; recognition over recall; flexibility and efficiency (shortcuts); aesthetic and
  minimalist design; help users recover from errors; help in context.
  https://www.nngroup.com/articles/ten-usability-heuristics/
- Progressive disclosure: core options first, advanced behind an obvious labelled control, max two levels; staged
  disclosure (wizards) only for independent steps. https://www.nngroup.com/articles/progressive-disclosure/
- Dashboards: glanceable monitoring on one screen; length/position (bar, line) for quantities, avoid pie/donut/
  gauges/3D, colour for categories not magnitude. https://www.nngroup.com/articles/dashboards-preattentive/
- Laws of UX most relevant: Jakob's Law (work like tools users know), Hick's Law / Choice Overload (fewer choices
  per step), Fitts's Law (big, close targets for frequent actions), Doherty Threshold (< ~400 ms responses),
  Miller's Law / Chunking (group fields), Tesler's Law (move irreducible complexity into the system), Aesthetic-
  Usability Effect, Von Restorff (one visually distinct primary action). https://lawsofux.com/
