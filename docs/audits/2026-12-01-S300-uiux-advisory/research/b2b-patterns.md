# B2B SaaS UI patterns (market research, S300)

Scope: what makes Linear, Stripe Dashboard, Vercel, Notion, Retool and Atlassian feel professional and efficient,
plus NN/g and Baymard research behind it. Each point names its source. The "AA kit today" lines quote the canonical
UI kit (`apps/AA-CIS-App/frontend/app/_kit/`, ADR 0016), so a gap gets fixed once in the kit and synced to every app.

Researched 2026-12-01 (read-only, no app or Dev change).

## 1. Tables (the main B2B work surface)

- Sorting must be easy, filters "discoverable, quick, and powerful", with a clear indicator when a filter is on.
  Freeze header rows and columns on large tables. Put the most important columns first and let users hide or reorder
  columns. — https://www.nngroup.com/articles/data-tables/
- Row actions: inline only for 1–2 actions; more than that crowds the row or hides actions in a hover or "Actions"
  menu that users miss. Bulk actions: a checkbox per row, actions above or below the table, "Select all" when acting
  on the whole set is common. — https://www.nngroup.com/articles/data-tables/
- Density: 5 row heights, 24 / 32 / 40 (default) / 48 / 64 px. Header, toolbar, batch bar and pagination match the
  row height. At most 5 toolbar actions, the rest in overflow. While rows are selected the batch bar sits at the top
  and row-level menus are disabled. Sort has 3 states (unsorted arrow only on hover). Pagination at the bottom.
  — https://carbondesignsystem.com/components/data-table/usage/
- Filter chips: one chip per column ("+ Status" → "Status: Active ×"), chip label = column header, and a "Clear
  filters" link shown only when a filter is active. — https://docs.stripe.com/stripe-apps/patterns/filter-controls.md
- Saved views: Linear saves any filtered list as a view (Alt+V) that can be shared with the workspace and set as a
  user's start page; display options (grouping, ordering, shown fields) are separate from filters and can be saved as
  personal or workspace defaults. — https://linear.app/docs/custom-views , https://linear.app/docs/display-options
- Notion: every view keeps its own layout, filters, sorts, groups and shown properties; filters are personal until
  "Save for everyone"; "Copy link to view" shares a direct link; freeze a column. —
  https://www.notion.com/help/views-filters-and-sorts
- AA kit today: DataTable already has a sticky header, row selection + bulk bar, `aria-sort`, a `compact` mode and an
  empty state with an action (`_kit/core/DataTable.tsx:10-20`, `:121-124`, `:140`, `:526-543`). Saved views live
  only in browser `localStorage` (`_kit/core/savedViews.ts:3`, `:25`), so they are not shareable, not on another
  device, and not linkable. FilterBar already keeps filters in the URL (`_kit/core/FilterBar.tsx:41-51`).
  Only two densities (16 px vs 10 px side padding, `DataTable.tsx:405`).

## 2. Forms

- Validate a field when the user leaves it (or when a fixed-length value is complete), never while they are still
  typing; remove the error the moment the input is correct; show a success cue on valid fields. 31% of benchmarked
  sites have no inline validation. — https://baymard.com/blog/inline-form-validation
- Put the error next to its field; a summary at the top is not enough on its own; give live feedback only for complex
  inputs such as new passwords; red error, amber warning, green/blue success, tinted field background. —
  https://www.nngroup.com/articles/errors-forms-design-guidelines/
- Do not pre-disable Submit (let people submit to see what is missing); disable it only while the request is in
  flight, with a spinner; focus the first error on submit; never block typing or paste; warn before leaving with
  unsaved changes; set `autocomplete`, `type` and `inputmode`. — https://vercel.com/design/guidelines
- AA kit today: `Field` wires the label, hint/error, `aria-describedby`, `aria-invalid` and `aria-required`
  (`_kit/core/FormControls.tsx:9-20`, `:100-103`). The error text is passed in by each page
  (`FormControls.tsx:9`), so validation timing (on blur, clear on fix) is not enforced by the kit.

## 3. Empty, loading and error states

- Empty state = system status + a learning cue + a direct way forward (button), plus "Learn more" if needed. Show a
  loader while fetching so users never see a false "No records". — https://www.nngroup.com/articles/empty-state-interface-design/
- Atlassian: headline short and sentence case; body 1–2 sentences on why it is empty and what next; CTA an imperative
  verb of 1–2 words; few CTAs. Tell a first-use "blank slate" apart from "no results" / "all done". —
  https://atlassian.design/foundations/content/designing-messages/empty-state
- Loading: under 1 s show nothing; full page under 10 s → skeleton of the real layout; one card 2–10 s → spinner;
  over 10 s → progress bar with a time estimate; no "frame-only" skeletons. — https://www.nngroup.com/articles/skeleton-screens/
- Loading buttons keep their label; add a short show-delay and minimum show-time so loaders do not flicker. —
  https://vercel.com/design/guidelines
- Error messages: next to the cause, plain words, no raw codes, say exactly what went wrong and how to fix it, keep
  the user's input, never blame the user. — https://www.nngroup.com/articles/error-message-guidelines/
- AA kit today: DataTable renders skeleton rows with `aria-busy` while loading and an EmptyState otherwise
  (`DataTable.tsx:569-588`); KpiTile draws a skeleton for `undefined` and "—" for `null` (`_kit/core/KpiTile.tsx:4-5`).

## 4. Notifications and messages

- Indicators (passive, in context) vs validations (tied to input, must be fixed) vs notifications (system events:
  action-required → modal or persistent; passive → non-modal). Toasts fade and are easy to miss, so they suit passive
  messages, not errors. — https://www.nngroup.com/articles/indicators-validations-notifications/
- Atlassian picks one component per job: banner only for critical system-wide messages, flag for event confirmations,
  section message above the affected area, inline message for a needed action, modal for a short required task,
  spotlight for feature discovery; colour = meaning (blue info, green success, yellow warning, red danger, purple
  discovery). — https://atlassian.design/foundations/content/designing-messages , https://atlassian.design/components/flag
- Announce async updates with a polite `aria-live`. Destructive actions need a confirm or an Undo. —
  https://vercel.com/design/guidelines
- Linear reorganised its Inbox around notification type. — https://linear.app/now/how-we-redesigned-the-linear-ui
- AA kit today: every toast tone, error included, auto-dismisses after 4000 ms by default and uses `role="status"`
  (`_kit/core/Toast.tsx:7`, `:66-70`, `:109`), so an error toast can vanish before it is read, and it is not
  announced as an alert.

## 5. Command palette and keyboard shortcuts

- Accelerators are optional extra routes for repeat tasks; reveal them gradually (a hint after the user does the
  action the slow way, shortcuts shown right-aligned in menus, tooltips); never override shortcuts people know;
  confirm + Undo for accidental triggers. — https://www.nngroup.com/articles/ui-accelerators/ ,
  https://www.nngroup.com/articles/flexibility-efficiency-heuristic/
- Retool's palette searches actions and content in one box, shows a "Top result" across categories, keeps the palette
  open for chained actions, and scopes results (global / app / component) with removable context pills. —
  https://retool.com/blog/designing-the-command-palette
- Linear: Cmd/Ctrl+K command menu ranks commands for the current context first; F opens filters, Shift+V display
  options, Cmd+B list/board. — https://linear.app/docs/custom-views , https://linear.app/docs/display-options
- Stripe: press `?` on any Dashboard page for the list of shortcuts; the sidebar has a Shortcuts section of pinned and
  recently visited pages. — https://docs.stripe.com/dashboard/basics
- AA kit today: Cmd/Ctrl+K palette searches Pages · Tours · Tenants · Jobs and deep-links to them
  (`_kit/CommandPalette.tsx:3-11`; shortcut `_kit/core/ShellFrame.tsx:94-95`); it navigates only (no actions such
  as "Create booking"), and no `?` shortcut overview exists (only `[` toggles the sidebar, `_kit/Sidebar.tsx:62`).

## 6. Navigation and information architecture

- Linear's 2024 redesign: calmer sidebar, aligned labels/icons, fewer header controls, one theme engine in LCH
  (3 inputs: base, accent, contrast instead of 98 variables), restrained brand accent, Inter Display for headings. —
  https://linear.app/now/how-we-redesigned-the-linear-ui
- Stripe sidebar: primary objects first (Home, Balances, Transactions, Customers, Product catalog), then pinned and
  recent Shortcuts, then products, with settings split into Personal / Account / Product. —
  https://docs.stripe.com/dashboard/basics
- Breadcrumbs show the hierarchy, not history; end with the unlinked current page; not needed on flat 1–2 level
  areas; on phones show only the last level or two. — https://www.nngroup.com/articles/breadcrumbs/
- URL is state: filters, tabs, pagination, open panels are deep-linkable; Back restores scroll. —
  https://vercel.com/design/guidelines
- Stripe full-page apps keep layout and navigation consistent with native Dashboard pages and keep the loading state
  inside the tab so the tab bar stays usable. — https://docs.stripe.com/stripe-apps/patterns
- AA kit today: PageFrame/PageHeader accept `breadcrumbs` (`_kit/core/PageFrame.tsx:47`, `:71`).

## 7. Dashboards and progressive disclosure

- Dashboards are for an at-a-glance, single-screen read, not exploration. Encode quantities by length and position
  (bars, lines, scatter); avoid pies, donuts, gauges, 3D; bullet charts for value-vs-target; colour only as a
  secondary cue. — https://www.nngroup.com/articles/dashboards-preattentive/
- Stripe Home lets each user add or remove overview widgets and surfaces items needing action (disputes,
  verifications) next to the charts. — https://docs.stripe.com/dashboard/basics
- Progressive disclosure: frequent items on the primary level, advanced on a clearly labelled secondary level; at
  most two levels; decide by task analysis, not analytics alone. Wizards (staged disclosure) only when steps are
  independent. — https://www.nngroup.com/articles/progressive-disclosure/
- AA kit today: KpiTile shows label, value and a toned hint plus an InfoTip for where the number comes from
  (`KpiTile.tsx:1-9`); it has no trend or target encoding (no delta/sparkline/target prop in the file).

## 8. Onboarding

- Deck-of-cards tutorials did not help: users who skipped them had 94% task success vs 91% for those who read them,
  and rated tasks harder after reading. Prefer contextual help at the moment of need. —
  https://www.nngroup.com/articles/mobile-tutorials/ , https://www.nngroup.com/articles/onboarding-tutorials/
- Stripe Apps onboarding patterns: sign-in, demo content that shows the top function, extra context on a separate
  screen, progress stepping for multi-step setup. — https://docs.stripe.com/stripe-apps/patterns
- AA kit today: `GuidePanel` / `guide.ts` exist in kit core for in-page help (`_kit/core/GuidePanel.tsx`).

## 9. Audit trail

- Vercel Activity Log: every team event, newest first, with who, what event, account type and time (hover for the
  exact timestamp); used to answer "who removed this user / domain, and when". Enterprise Audit Logs add CSV export
  and external storage. — https://vercel.com/docs/activity-log
- Stripe Workbench logs every API request with request, result, response and links to the related objects. —
  https://docs.stripe.com/dashboard/basics
- AA today: CIS has an audit page (`apps/AA-CIS-App/frontend/app/admin/platform/audit/AuditLog.tsx`) and a reusable
  `TraceTimeline` for a run's steps (`_kit/core/TraceTimeline.tsx:4-7`).

## 10. Role-aware UI

- Stripe gives team members different access levels (e.g. support staff limited to refunds and disputes). —
  https://docs.stripe.com/dashboard/basics , https://docs.stripe.com/get-started/account/teams/roles
- Hide what a role will never use (admin tools, permission-blocked features); disable (with the reason and how to get
  access) what the user could use later; avoid layout shift; never hide key buttons or filters. —
  https://smashingmagazine.com/2024/05/hidden-vs-disabled-ux/
- Server-side checks remain the real boundary; UI hiding is presentation only. (Same article; widely repeated in
  design-system permission guides, e.g. https://designsystem.emarsys.net/patterns/permission-handling-guidelines )

## 11. i18n and numbers

- English strings grow in translation: up to 10 chars by 200–300%, 11–20 by 180–200%, over 70 by about 130%; German
  "views" was 2.8× English. Let text reflow, avoid fixed-width boxes and abbreviations. —
  https://www.w3.org/International/articles/article-text-size
- Pick language from settings / browser, never IP; locale-aware dates, numbers, currency; `tabular-nums` for
  compared numbers; currency with 0 or 2 decimals, never mixed in one context; a space between number and unit;
  `translate="no"` on brand/code terms. — https://vercel.com/design/guidelines
- AA kit today: `LangSwitch`, `i18n.ts`, `Money.tsx`, `format.ts` live in kit core (`_kit/core/`), matching the
  English-default, USD-only rules.

## 12. Accessibility and visual polish

- Keyboard works everywhere, visible focus ring, hit targets ≥ 24 px (44 px on mobile), real links for navigation,
  icon-only buttons named, `prefers-reduced-motion`, status not by colour alone, verify on mobile/laptop/ultra-wide. —
  https://vercel.com/design/guidelines
- Linear raised text/icon contrast in both themes and added a user contrast setting. —
  https://linear.app/now/how-we-redesigned-the-linear-ui

## Sources

- https://www.nngroup.com/articles/data-tables/
- https://www.nngroup.com/articles/errors-forms-design-guidelines/
- https://www.nngroup.com/articles/error-message-guidelines/
- https://www.nngroup.com/articles/empty-state-interface-design/
- https://www.nngroup.com/articles/skeleton-screens/
- https://www.nngroup.com/articles/indicators-validations-notifications/
- https://www.nngroup.com/articles/ui-accelerators/
- https://www.nngroup.com/articles/flexibility-efficiency-heuristic/
- https://www.nngroup.com/articles/breadcrumbs/
- https://www.nngroup.com/articles/progressive-disclosure/
- https://www.nngroup.com/articles/dashboards-preattentive/
- https://www.nngroup.com/articles/mobile-tutorials/
- https://www.nngroup.com/articles/onboarding-tutorials/
- https://baymard.com/blog/inline-form-validation
- https://carbondesignsystem.com/components/data-table/usage/
- https://linear.app/now/how-we-redesigned-the-linear-ui
- https://linear.app/docs/custom-views
- https://linear.app/docs/display-options
- https://www.notion.com/help/views-filters-and-sorts
- https://retool.com/blog/designing-the-command-palette
- https://docs.stripe.com/dashboard/basics
- https://docs.stripe.com/stripe-apps/patterns
- https://docs.stripe.com/stripe-apps/patterns/filter-controls.md
- https://docs.stripe.com/get-started/account/teams/roles
- https://vercel.com/design/guidelines
- https://vercel.com/docs/activity-log
- https://atlassian.design/foundations/content/designing-messages
- https://atlassian.design/foundations/content/designing-messages/empty-state
- https://atlassian.design/components/flag
- https://smashingmagazine.com/2024/05/hidden-vs-disabled-ux/
- https://designsystem.emarsys.net/patterns/permission-handling-guidelines
- https://www.w3.org/International/articles/article-text-size
