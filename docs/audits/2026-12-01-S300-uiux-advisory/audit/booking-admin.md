---
id: OPS-08-s300-uiux-booking-admin
title: "S300 UI/UX audit: AA-Booking staff admin"
description: "Read-only UI/UX audit of the AA-Booking staff admin (dashboard, price setup, agency tiers, trip cases, suppliers, audit log) at 1440 light/dark and 390, with code-pattern scan, scores and ranked fixes."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-Booking staff admin: UI/UX audit (S300, 01/12/2026)

Agent: Claude Code (read-only advisory lane). Nothing was pushed, merged, deployed or written to Dev.

## How the evidence was taken

- **Live signed-in run: blocked.** The saved E2E Booking session (`tools/uat/work/dryrun/.state-booking.json`, 30/11)
  had expired, and a new sign-in needs the e-mail code from the E2E mailbox, which needs the MFA admin profile
  (`aws sts get-caller-identity --profile aa365-admin` asked for an MFA code). So no screenshot shows live Dev data.
- **What was used instead:** AA-Booking `origin/main` at `ccfafcb9` (exported with `git archive` into the scratchpad,
  the main checkout untouched), `next build`, then the repo's own mocked visual run (`e2e/visual/visual.spec.ts`,
  `layout-mock` fixtures, AA-1008) for 14 pages × 1440 / 390 × light / dark = **56 captures, 56 passed** (no
  horizontal overflow, 0 console errors, no failed request). Data is the synthetic fixture set
  (`e2e/layout/fixtures.ts`), so content quirks caused by fixtures are not counted as findings.
- **Live-data observations reused** from S299 (`docs/audits/2026-11-30-S299-session/ui/booking-*`), S283
  (`docs/audits/2026-11-17-S283-fe-audit/README.md` Booking rows) and the S254/S258 Figma audit
  (`docs/audits/2026-10-28-S254-booking-figma-audit/`). Known items from those are not repeated unless there is new
  evidence.
- **Code scan** on the same export (paths below are under `apps/AA-Booking/frontend/`).

Shots kept (compressed, ≤ 102 KiB each): `docs/audits/2026-12-01-S300-uiux-advisory/shots/booking-admin/`

| File | Page |
|---|---|
| `01-dashboard-1440-dark.png` | `/` dashboard + My work |
| `02-price-setup-1440-light.png` | `/pricing/workbench` (top 1700 px) |
| `03-agency-tiers-1440-light.png` | `/pricing/agency-tiers` |
| `04-trip-cases-1440-light.png` | `/cases` (first viewport) |
| `05-trip-case-detail-1440-light.png` | `/cases/TC-000001` |
| `06-suppliers-1440-light.png` | `/suppliers` (first viewport) |
| `07-audit-log-1440-dark.png` | `/audit-log` (first viewport) |
| `08-mobile-390-price-setup-dark-and-cases-light.png` | phone: price setup top (dark) + trip cases card mode (light) |

Not checked: the agency **Commercial** panel (it renders "You do not have access" for everyone, see F1), quote and
booking write flows (writes), live performance (no live session).

## Scores (1–5)

| Heuristic | Score | Why |
|---|---|---|
| Visual hierarchy | 3 | Clean page headers and section cards, but the dashboard is a wall of ~21 equal-weight number tiles and price-setup rows vary from 1 to 6 lines |
| Consistency with the kit | 3 | Colour discipline is excellent (0 raw hex, 0 Tailwind palette classes in pages); type sizes are not tokenised (829 arbitrary `text-[..px]`), page-header buttons mix `sm` and `md`, 5 native date inputs and 2 `window.confirm` remain |
| Density and scannability | 3 | Good on desktop tables; truncation hides names where space exists; phone cards repeat every column |
| Navigation / IA | 2 | 7 collapsed groups with 9.5 px low-contrast headers; "Supply" holds 12 items of which 8 are pricing; one shipped page is unreachable (F1) |
| Forms and validation | 4 | Kit `Field` wires `aria-describedby` / `aria-invalid` / required for every `FormField`; 422 errors inline |
| Tables | 3 | Kit DataTable (columns, CSV, saved views, keyboard rows); same heavy chrome on 3-row tables; phone card mode is a generic label/value dump |
| Empty / loading / error | 4 | 110 of 111 query files handle loading/error; KpiTile skeletons; clear access-denied state; one "Not available yet" tile leaks an unbuilt feature |
| Accessibility | 3 | Visible focus ring, keyboard-tested table/drawer (AA-1131), 59 live regions; sidebar group labels fail contrast, initials avatar shows "T(" |
| Responsiveness | 3 | No overflow at 390 on any of 28 phone captures; but phone pages are 4–15 screens long and the topbar title truncates to "Dashb…" |
| Copy clarity | 3 | Pages explain themselves well; two missing-space joins, internal keys shown to staff, Title Case vs sentence case mixed in nav |
| Performance feel | 3 | Not measured live; mocked pages settle in 1.0–2.1 s; dashboard fires 9 queries; price setup renders 25 tall rows |

## Strengths (keep)

- **Token discipline:** no raw hex and no Tailwind palette class in any page file (scan below); colours come from kit
  tokens with checked contrast ratios written next to them (`ui/core/tokens.css:32`, `:65-66`).
- **Accessible form plumbing:** `app/(staff)/_parts/FormField.tsx:31-35` delegates to the kit `Field`, which wires
  `aria-describedby`, `aria-invalid` and `aria-required` (`ui/core/FormControls.tsx:19-20`, `:100-103`).
- **States are handled almost everywhere:** 110 of the 111 page files that call `useQuery` reference a loading or
  error state; `KpiTile` draws a skeleton when `value === undefined` (`ui/core/KpiTile.tsx:5-6`).
- **Self-explaining pages:** each page header has a one-line purpose (e.g. Price setup, shot 02; Audit log, shot 07),
  maker-checker is stated where it applies (shot 03).
- **Guard rails already in CI:** the visual run checks overflow / console / failed requests on 1440 and 390 in both
  themes (`e2e/visual/visual.spec.ts`), and a keyboard spec covers table row → drawer → Escape
  (`e2e/visual/a11y-keyboard.spec.ts`).
- **Dark mode is complete** on every captured page (shots 01, 07): no white flashes, tones re-mapped
  (`ui/core/tokens.css:161-251`).

## Findings

Impact: high / medium / low. Effort: S (≤ 1 day), M (2–4 days), L (≥ 1 week).

### F1. The agency Commercial panel is unreachable for every staff member — high / S (bug)

- **Evidence:** `app/(staff)/pricing/agency-tiers/commercial/page.tsx` was added by #357 (`47b3e542`, the newest
  Booking feature), and the Agencies tab links to it (`app/(staff)/pricing/agency-tiers/_parts/AgencyTiersView.tsx:298`).
  `lib/rbac.ts` has rules for `/pricing/agency-tiers` and `/pricing/agency-tiers/tariff` (`:110-112`) but none for
  `/commercial`; `canSeePage` denies unknown paths (`lib/rbac.ts:172-176`). Evaluated with node on the export:
  `pageRule("/pricing/agency-tiers/commercial") = null`, `canSeePage(<admin perms>) = false`. The mocked visual run
  captured the page as "You do not have access to this page" and still **passed** (capture
  `agency-commercial__1440__dark.png`, not kept).
- **Fix:** add `{ pattern: "/pricing/agency-tiers/commercial", perms: ["pricing.read"] }` (or the capability the API
  uses for the panel). Guard: a unit test that walks every `app/**/page.tsx` route and asserts `pageRule()` is not null,
  and make the visual run fail when a staff page renders the shell's access-denied state for the all-permissions mock
  identity. Verify live once a session is available.

### F2. Navigation: low-contrast, tiny group headers and an overloaded "Supply" group — high / M

- **Evidence:** group headers are 9.5 px, 600, 0.16 em tracking in `--aa-side-text3` (`ui/core/NavGroup.tsx:52`,
  `:67`); `#6E7681` on the light-theme sidebar `#1F2933` is **3.21:1** (dark theme `#141A22`: 3.81:1), below the
  4.5:1 that WCAG 1.4.3 asks for normal text. All groups but the active one are collapsed, so on the dashboard the
  only visible entry is "Dashboard" (shot 01). "Supply" holds 12 entries, 8 of them pricing (Pricing rules & FX,
  Agency tiers, Price readiness, Price setup, Pricing policy, Seasons, Holiday events, Stop-sales: `ui/local/nav.tsx:122-141`),
  while "Pricing calculator" sits under Sales (`:107`). Labels mix Title Case ("Trip Cases", "Trip Checks",
  "Trip Plans", "Audit Log") and sentence case ("Price setup", "Costs & profit") (`ui/local/nav.tsx:105-158`).
- **Fix:** in the kit (CIS canonical `frontend/app/_kit/core/NavGroup.tsx`, then `tools/kit/kit-sync.sh`): group
  header 11 px and `--aa-side-text2` (4.69:1 / 5.56:1), and expand the groups the user has opened before (store, not
  "only active"). In Booking `nav.tsx`: split a **Pricing** group (setup → rules → tiers → policy → seasons → events →
  calculator) out of Supply; agency tiers could also sit under B2B; sentence case everywhere.
- **Principle:** contrast minimum https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html ; sentence case for
  UI labels https://learn.microsoft.com/en-us/style-guide/capitalization ; progressive disclosure should hide
  secondary, not primary, choices https://www.nngroup.com/articles/progressive-disclosure/

### F3. Dashboard is a tile wall without priority — medium / M

- **Evidence:** shot 01: My work shows 13 tiles in two bands with holes (a 2-tile row, then 4 + 3), then 4 price-setup
  tiles, then 4 more KPI tiles (3 + 1 orphan), then Recent cases, Pipeline and My queue: ~21 numbers of equal size.
  The amber hint is used both for neutral ages ("Oldest 2 d ago") and real warnings; red is used for overdue. One tile
  is permanently "— Not available yet" (`app/(staff)/_parts/MyWorkBand.tsx:273`). On the phone the page is about 4,300
  CSS px tall (capture `dashboard__390__light.png`, 8606 px at 2×). Recent trip cases repeats the full DataTable chrome
  (Columns button, "5 / page", pager) for 5 fixed rows.
- **Fix:** one "Needs you now" strip with only non-zero, overdue-first items (count + oldest + one action), the rest
  as a compact list; zero queues stay folded (the "Nothing waiting in 3 queues" chip already does this, extend it to
  all). Hide tiles whose source is not built instead of shipping "Not available yet". A `LightTable` (already in
  `ui/booking/LightTable.tsx`) for the 5-row widgets. Keep tile grid widths stable (`auto-fill` with min width) so a
  row never leaves a single orphan tile.
- **Principle:** dashboards should use pre-attentive cues for the few items that need action
  https://www.nngroup.com/articles/dashboards-preattentive/

### F4. Price setup rows: variable height and three link actions per row — medium / M

- **Evidence:** shot 02: each row lists every failing check (1–6 lines) plus a status pill and 2–3 accent links
  ("Hotels & services", "Price versions", "Open"); 25 rows fill 3,347 px at 1440. The KPI tiles above the list are
  plain numbers, not filters (`app/(staff)/pricing/workbench/_parts/WorkbenchView.tsx:290-299`), while the same numbers
  on the dashboard are links (`app/(staff)/_parts/MyWorkBand.tsx:154`, `:193`). On the phone each card is ~300 px
  (shot 08 left half shows the 5 KPI tiles fill the first screen before the list).
- **Fix:** checks as a compact "4 / 7" segmented bar with the missing items in a tooltip / expandable row; one primary
  next-step button per row, secondary actions in the kit `RowMenu`; KPI tiles that set the matching filter (needs an
  `href` / `onClick` on the kit `KpiTile`, see F7).
- **Principle:** row actions — one visible primary action, the rest in an overflow menu
  https://carbondesignsystem.com/components/data-table/usage/ ; https://polaris-react.shopify.com/components/tables/index-table

### F5. Type scale is off-token: 829 arbitrary pixel sizes — medium / M

- **Evidence:** in `app/` + `ui/booking` + `ui/local`: `text-[13px]` 573×, `text-[11px]` 30×, `text-[12px]` 27×,
  `text-[13.5px]` 20×, `text-[11.5px]` 12×, `text-[14px]` 10×, `text-[12.5px]` 9×, `text-[15px]` 8× (nine sizes
  between 11 and 15 px). The kit already defines `--aa-text-small` 14 px, `--aa-text-caption` 13 px and
  `--aa-text-kicker` 12 px (`ui/core/tokens.css:284-286`), but `app/globals.css` maps no Tailwind `text-*` utility to
  them, so pages cannot use them. Inline `style={{ fontSize: … }}` in the shell adds 9.5, 11, 12, 12.5, 13, 14
  (`ui/local/Sidebar.tsx:122-304`, 19 inline styles; `ui/local/Topbar.tsx` 29).
- **Fix:** add `--text-caption`, `--text-small`, `--text-kicker` to the `@theme` block (kit-owned, synced), codemod
  `text-[13px]` → `text-caption` etc., then an ESLint rule (kit `eslint-kit.mjs`) that rejects `text-[Npx]`.
- **Principle:** a small, named type scale as tokens https://m3.material.io/styles/typography/type-scale-tokens ;
  https://atlassian.design/foundations/typography

### F6. Page-header buttons use two different looks — low / S

- **Evidence:** Suppliers uses default-size buttons, which the kit renders uppercase with tracking ("PROFILE CHOICES",
  "IMPORT SUPPLIER PACK", "ADD SUPPLIER": shot 06, `app/(staff)/suppliers/_parts/SuppliersListView.tsx:261-268`);
  Audit log "EXPORT CSV" is the same (shot 07). Agency tiers uses `size="sm"` mixed-case ("+ New tier", "+ New
  discount": shot 03, `AgencyTiersView.tsx:385-390`), Price setup likewise ("Download workbook", "Import workbook":
  shot 02). Across `app/(staff)` there are 138 `size="sm"` buttons. The kit says `sm` is for dense table rows
  (`ui/core/Buttons.tsx:182-184`).
- **Fix:** let `PageFrame` `actions` render buttons at one size (kit decides), or a lint rule: no `size="sm"` inside
  `actions=`. Pick one: most admin systems use sentence-case header buttons, which also reads better than tracked
  uppercase at 3 buttons in a row.

### F7. One-off wrappers where the kit should own the pattern — low / S

- **Evidence:** `KpiTile` has no link prop (`ui/core/KpiTile.tsx:23-40`), so My work wraps it in a local
  `MyWorkTileLink` (`app/(staff)/_parts/MyWorkBand.tsx:154`) and Price setup tiles stay unclickable (F4).
  `window.confirm` remains in `app/(staff)/pricing/workbench/_parts/ComponentsDrawer.tsx:200` and
  `app/(staff)/cases/[code]/proposals/[n]/page.tsx:175` (the browser dialog, not the kit `ConfirmDialog`). Native
  `<Input type="date">` in the newer agency-billing pages (`app/(staff)/agency-billing/_parts/AgencyBillingView.tsx:307`,
  `:310`, `_parts/BillingSettings.tsx:295`, `invoices/[ref]/page.tsx:165`, `:369`) although S254 item 4 moved every
  other date to the kit `DateField` (US `mm/dd/yyyy` on an en-US browser).
- **Fix:** `href` / `onClick` on kit `KpiTile` (CIS canonical, synced); replace the two `window.confirm` with the
  kit dialog; swap the 5 date inputs to `DateField`; add an ESLint ban on `type="date"` and `window.confirm` in
  `app/(staff)`.
- **Principle:** modal dialog focus and labelling https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/

### F8. Tables truncate the column that identifies the row — medium / S

- **Evidence:** Trip cases (shot 04): "Traveller (B2…", "Grand Indochina D…", "Pham Quoc …" while the Dates and Status
  columns have spare width and an extra arrow-button column duplicates the row click. Suppliers (shot 06): supplier
  name and contact truncate while two rows of category chips take the width. Agency tiers (shot 03) shows the
  internal key under each tier name in mono (`standard`, `silver`; `AgencyTiersView.tsx:166`) and a "Columns" button
  plus pager on a 3-row table.
- **Fix:** give the identifying column `minSize` / flex priority, move secondary text (source, contact e-mail) to a
  sub-line, collapse category chips to "Hotel +3"; drop the arrow column (row is already the target); hide the
  column picker and pager when the table has fewer rows than one page (kit `DataTable` option, default on).
- **Principle:** https://www.nngroup.com/articles/data-tables/

### F9. Phone layouts reuse the desktop table as label/value cards — medium / M

- **Evidence:** shot 08: each trip case card repeats FOR / TRIP / DATES / STATUS / SALES rows with values right-aligned
  and the status pill floating mid-card; four filter selects stack above the list at different widths; the topbar
  title truncates to "Price s…" / "Dashb…" (captures `*__390__*`). Long pages: trip cases 8,260 CSS px, audit log
  13,600, agency tariff 14,600 (heights of the 390 captures ÷ 2).
- **Fix (kit DataTable phone mode, once for every app):** a card template with title + status on line 1, one
  sub-line, one meta line; filters behind a "Filters (n)" button opening a sheet; show the page title as the page
  `h1` only and drop it from the phone topbar.
- **Principle:** https://www.nngroup.com/articles/mobile-tables/ ; filter pattern
  https://carbondesignsystem.com/patterns/filtering/

### F10. Audit log is hard to scan — low / S

- **Evidence:** shot 07: each entry is 4 lines; the record path is a full-width monospace line (`<Code wrap>`,
  `app/(staff)/audit-log/AuditLogView.tsx:211-215`); "By" is glued to the name ("ByNguyen Thi…") because
  `{t("By")}` is followed directly by the link (`AuditLogView.tsx:223-229`). No grouping by day.
- **Fix:** "By " with a space (or `t("By {0}")`); record label in the body font with only the code (`SUP-000001`) in
  mono; group entries under a day header; a dense table view (time · who · action · record · change) as the default
  on desktop.

### F11. Copy defects and internal terms — low / S

- **Evidence:** Agency tiers banner reads "…enter a new row with a later date.B2B rule in force…" (shot 03): the
  second sentence is rendered without a leading space (`AgencyTiersView.tsx:403-406`). Avatar initials take the
  first character of each word, so "Traveller (B2C history)" becomes "T(" (shots 01, 04, 05;
  `ui/booking/PersonCell.tsx:7-10`). Column header "Pending rows" and the mono tier key are data-model words.
- **Fix:** add the space (`{" "}`), initials from letters only (`/\p{L}/u`), and plain labels ("Waiting for
  approval"). A copy lint already exists for the kit (`ui/core/check-kit-copy.mjs`); extend it to page message files
  for `\.[A-Z]` joins.

### F12. Case header: the stepper takes the space the next action needs — low / M

- **Evidence:** shot 05: the 4-phase stepper lists all 13 statuses as radio rows (≈ 170 px), the header shows status
  pills and meta but no primary next action; "Trip legs" show CIS keys (`tour-1`) on the right.
- **Fix:** a one-line stepper (phase + current status + "next: …" button), full status list in a popover; hide raw
  keys behind "From CIS" hover.

### F13. Figma coverage matrix is stale after the B2C retirement — low / S (docs)

- **Evidence:** `/billing` is now Supplier bills only; the customer invoice / payment tabs were retired with B2C
  (`app/(staff)/billing/page.tsx:2-7`, AA-1046, root ADR 0019), and `app/(staff)/billing/` has no `RowMenu`.
  `apps/AA-Booking/docs/figma-coverage.md` (last change `45de0368`, 30/10/2026) still marks `PAYMENT & INVOICE*.png`
  and `EDIT PAYMENT.png` "built" with an invoice / payment row menu (lines 78, 96-99). The S258 open item "hotels photo
  grid" is now closed (`app/(staff)/hotels/_parts/HotelsView.tsx:98`, `:148`, `:183`).
- **Fix:** mark the B2C frames "retired (ADR 0019)" in `figma-coverage.md` so the "every Figma screen" rule
  (memory `booking-figma-full-coverage`) is measured against frames that still apply.

## Code-pattern scan (numbers)

Run on `origin/main` `ccfafcb9`, files `app/`, `ui/booking/`, `ui/local/` (`ui/core` is the synced kit).

| Pattern | Count | Note |
|---|---|---|
| Raw hex in `.tsx` | 0 | good |
| Tailwind palette classes (`bg-red-500` …) | 0 | good |
| Arbitrary pixel utilities `*-[Npx]` | 829 | 9 font sizes, see F5 |
| Inline `style={{…}}` | 109 | 67 in the shell (`Topbar` 29, `Sidebar` 19, `CommandPalette` 19) |
| `useQuery` files without a loading / error reference | 1 of 111 | `app/(staff)/cases/[code]/layout.tsx` |
| Native `type="date"` | 5 | all in agency billing (F7) |
| `window.confirm` | 2 | F7 |
| `aria-label` in pages | 102 | |
| `onClick` on `div/span/li` | 12 | all `stopPropagation` wrappers, no click-only controls found |
| Route without an RBAC page rule | 1 | `/pricing/agency-tiers/commercial` (F1) |

## Already known, not repeated

S254/S258 Figma items (all closed but F13), S277 raw ids in Costs & profit, S283 Booking rows (B2B agency shown as
UUID, half-translated VI shell, seasons sync, test pricing rule, dashboard activation tile), S299 version-card crash
(fixed #355).
