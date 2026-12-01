# Route inventory: Content studio (AA-Partner web, S300 full UI/UX audit)

- **App:** `apps/AA-Partner/web`, route group `app/(studio)` (the Content studio inside the one agency app since AA-1036,
  `app/(studio)/layout.tsx:1-6`).
- **Host:** `https://portal.lumiguides.it.com` (Dev). Base URL for the audit: `https://portal.lumiguides.it.com`.
- **Source of truth for paths:** `web/app/_kit/local/studio/portalNav.tsx:17-41` (`ROUTES`), sidebar groups
  `portalNav.tsx:65-98` (`NAV_GROUPS`), link-only pages `portalNav.tsx:101-105` (`EXTRA_PAGES`), phone bottom bar
  `portalNav.tsx:135-140`.
- **Page files:** 28 (`find "web/app/(studio)" -name page.tsx`): 22 under `/portal`, 2 under `/portal-access`, 4 under
  `/legal`. 3 of the 22 are redirect-only (`/portal`, `/portal/create`, `/portal/account`). No dynamic segments.
- **Old slugs:** 308 redirects (`/portal/t0-brand`, `/portal/t1-rewrite`, `/portal/t4-pool`, `/portal/t7-planning`,
  `/portal/t8-angle-gate`, `/portal/t10-review`, `/portal/t11-publish[/connection]`, `/portal/activity|billing|settings`,
  `/portal/marketplace`, `/portal/tours/marketplace`, `/portal/api`, `/portal/account/api`) in
  `web/next.config.ts:25-41`. Not pages; check one or two only to confirm the redirect.

## How access works (applies to every row)

1. **Gate.** `/portal*` needs a partner sign-in; then `studioGate` (`web/proxy.ts:313-341`) exchanges it for a CIS studio
   token: one membership -> through; several -> `/portal-access/select`; none -> `/portal-access/none`; CIS down ->
   `/portal-access/none?reason=unavailable` (fail closed). `/legal/*` are public (`web/lib/hosts.ts:46-68`).
2. **Roles** (`owner | editor | viewer`, claim `csr`). Enforced server-side for every tenant call by CIS
   `api/middleware/tenant_role.py:58-66`: **viewer** = read only (any non-GET -> 403 `studio_role_forbidden`, except
   `POST /v1/content-writing/cta-check`); **editor** = everything except account writes (`/v1/integrations`,
   `/v1/account`, `/v1/webhooks`, `tenant_role.py:48`); **owner** = all.
3. **The UI is mostly role-blind.** Only these places read the role (`useStudioRole`, `web/app/_kit/local/studio/useShellData.ts:31`):
   AA prices (`web/lib/studio/aaPrices.ts:32-33`), Trip planner (`web/lib/studio/tripPlanner.ts:34-35`), Add-ons request
   form (`_components/AccountAddOns.tsx:230,254`), tour retirement settings on Settings
   (`_components/TourRetirementSettingsCard.tsx:87-97`), Facts read-only note (`_components/BrandFacts.tsx:383`).
   Every other page shows the same buttons to all three roles and relies on the CIS 403. Only the Trip planner maps
   `studio_role_forbidden` to a message (`web/lib/studio/tripPlanner.ts:50`). **Audit lead:** open the write pages as a
   viewer and record what a refused action looks like (stop at the confirm step; do not submit).
4. **Staff "view as" a tenant** mints `csr: "viewer"` (`apps/AA-CIS-App/api/core/view_as.py:233`), so the viewer
   column also describes what an AA staff member sees in view-as.

## E2E identities (from `tools/uat/lib/signin.cjs:15-33`)

| Identity | Role | Tenant | Use for |
|---|---|---|---|
| `studio` | viewer (per signin.cjs:15; the first pass saw it act as **owner**, identity drift S299 O2 — re-check `/api/tenant/me` `content_studio_role` before trusting the column) | E2E tenant | viewer column |
| `studio-editor` | editor (can write) | E2E tenant | editor column |
| `studio-audit` | editor in 4 synthetic audit tenants | `audit-atlas-hearth` by default | the agency chooser `/portal-access/select` |
| `studio-rehearsal` | owner | pilot-rehearsal-01 | owner column (Add-ons request form, Members, Trip planner changes, retirement settings) |

## Already covered by the first pass (do not repeat without new evidence)

`audit/crm-portal.md:21-23` loaded 7 studio pages: `/portal/dashboard`, `/portal/content`, `/portal/tours`,
`/portal/aa-prices`, `/portal/brand`, `/portal/create` (-> Social), `/portal/account/settings`. Findings already filed:
F12 primaries/all-caps/filter walls (`crm-portal.md:226-232`), shell split CRM vs studio (L2), "API Calls / RPM" and ISO
codes copy (Q10, AA-1200), route loading/error (Q8, AA-1199), nav group label contrast and 20 px targets
(AA-1199 / AA-1201). **Not yet loaded: 21 of 28 page files** (marked NEW below).

## Batches for the page-by-page audit

### Batch 1 — Overview, Tours, Brand (7 pages)

| Path | File | Purpose | Roles | First pass |
|---|---|---|---|---|
| `/portal` | `app/(studio)/portal/page.tsx` | Redirect to `/portal/dashboard` (old bookmarks) | all (signed in) | NEW (redirect check only) |
| `/portal/dashboard` | `app/(studio)/portal/dashboard/page.tsx` | Home: Getting started, usage, recent activity, notifications (`_components/DashboardTab.tsx`) | owner, editor, viewer | covered |
| `/portal/tours` (+ `?view=mine`) | `app/(studio)/portal/tours/page.tsx` | Marketplace: browse the AA catalog, add tours (starts a rewrite T2-T5); `?view=mine` = tours in my catalog with price/status | owner, editor (add); viewer read only (add -> 403) | covered (browse view); `?view=mine` NEW |
| `/portal/tours/mine` | `app/(studio)/portal/tours/mine/page.tsx` | My Tours: the agency's rewritten tour versions, export, rewrite panel, `?tour_id=` deep link (`_components/CatalogTab.tsx`) | owner, editor; viewer read only | NEW |
| `/portal/aa-prices` | `app/(studio)/portal/aa-prices/page.tsx` | AA prices for the agency (USD, read only): search, country filter, CSV, print | owner, editor see prices; viewer gets "ask the owner"; agency not B2B-activated gets a notice (`aaPrices.ts:32-33`) | covered |
| `/portal/brand` | `app/(studio)/portal/brand/page.tsx` | Brand identity: voice, tone, CTA rules, live CTA check (`_components/BrandTab.tsx`) | owner, editor edit; viewer read only (CTA check allowed) | covered |
| `/portal/facts` | `app/(studio)/portal/facts/page.tsx` | Brand › Facts: agency-sourced facts (prices, seasons, terms) the writer may cite; add/edit/delete | owner, editor edit; viewer read only with note (`BrandFacts.tsx:383`) | NEW |

### Batch 2 — Create and Content (7 pages)

| Path | File | Purpose | Roles | First pass |
|---|---|---|---|---|
| `/portal/create` | `app/(studio)/portal/create/page.tsx` | Redirect to `/portal/create/social` | all | covered (as redirect) |
| `/portal/create/social` | `app/(studio)/portal/create/social/page.tsx` | Social posts Slate (T7): subjects per channel except blog, pick to write, embedded Angle Gate wizard (`_components/PlanningTab.tsx`, `SlateTab.tsx`) | owner, editor; viewer read only | covered |
| `/portal/create/article` | `app/(studio)/portal/create/article/page.tsx` | Articles Slate: same Slate on the blog channel (search-led topics) | owner, editor; viewer read only | NEW |
| `/portal/create/write` | `app/(studio)/portal/create/write/page.tsx` | Standalone Angle Gate / writer (T8); loads only with `?resume_request_id=` (`_components/AngleGateTab.tsx`); hidden from Cmd K (`portalNav.tsx:103`) | owner, editor; viewer read only | NEW (needs a resume id; also check the empty state without one) |
| `/portal/content` | `app/(studio)/portal/content/page.tsx` | My Content: every written piece, status, review drawer, bulk export, `?piece=` deep link (`_components/ReviewList.tsx`) | owner, editor; viewer read only | covered |
| `/portal/content/publish` | `app/(studio)/portal/content/publish/page.tsx` | Publish: WordPress + Facebook connect forms or summaries, Ready to publish, Published (unpublish), Pages to put back, Posts about retired tours | owner (connect); editor publish/unpublish but not connect (`/v1/integrations` refused); viewer read only | NEW |
| `/portal/help/facebook` | `app/(studio)/portal/help/facebook/page.tsx` | Step-by-step guide for connecting a Facebook Page (static, external links) | all | NEW |

### Batch 3 — Account (8 pages)

| Path | File | Purpose | Roles | First pass |
|---|---|---|---|---|
| `/portal/account` | `app/(studio)/portal/account/page.tsx` | Redirect to `/portal/account/settings` | all | NEW (redirect check only) |
| `/portal/account/settings` | `app/(studio)/portal/account/settings/page.tsx` | Team & settings: signed-in as, workspace facts, tour retirement settings (owner edits), sign out (`_components/PlaceholderTabs.tsx` `SettingsTab`) | all view; owner changes retirement settings | covered |
| `/portal/account/members` | `app/(studio)/portal/account/members/page.tsx` | Members of the workspace from the CIS directory, read only (role, status, dates; no names) | all (read only) | NEW |
| `/portal/account/billing` | `app/(studio)/portal/account/billing/page.tsx` | Plan, usage meter vs quota, amount due (USD), API-calls note (`PlaceholderTabs.tsx` `BillingTab`) | all (read only) | NEW |
| `/portal/account/activity` | `app/(studio)/portal/account/activity/page.tsx` | Activity trail: DataTable with server paging, type/date filters, CSV export (`_components/AccountActivity.tsx`) | all (read only) | NEW |
| `/portal/account/add-ons` | `app/(studio)/portal/account/add-ons/page.tsx` | CRM and Trip planner add-ons: state, launcher code, owner's request to AA | all view; owner sends the request (`AccountAddOns.tsx:230`) | NEW |
| `/portal/account/integrations` | `app/(studio)/portal/account/integrations/page.tsx` | Channel connections: WordPress, Facebook Page (health, test, change credentials, disconnect with confirm), Calendar sync card | owner changes; editor and viewer read (writes refused by `tenant_role.py:48`) | NEW |
| `/portal/account/trip-planner` | `app/(studio)/portal/account/trip-planner/page.tsx` | Trip planner module for an agency without the CRM add-on: site settings, usage, leads, lead route; linked from Add-ons only (`AccountAddOns.tsx:155`), not in the sidebar | owner changes; editor sees; viewer refused (`tripPlanner.ts:34-35`) | NEW (not in nav: check findability) |

### Batch 4 — Access and legal (6 pages)

| Path | File | Purpose | Roles | First pass |
|---|---|---|---|---|
| `/portal-access/select` | `app/(studio)/portal-access/select/page.tsx` | Agency chooser for a person in several studios (name + role per agency), sign out | signed-in partner with 2+ memberships (`studio-audit`) | NEW |
| `/portal-access/none` | `app/(studio)/portal-access/none/page.tsx` | No studio access / CIS unavailable (`?reason=unavailable`); "Open the CRM" when the person has a CRM agency; support contact; sign out | signed-in partner without a studio membership (open the URL directly to view) | NEW (two variants) |
| `/legal/partner-terms` | `app/(studio)/legal/partner-terms/page.tsx` | Draft partner terms (noindex) | public | NEW |
| `/legal/privacy` | `app/(studio)/legal/privacy/page.tsx` | Draft privacy notice (noindex) | public | NEW |
| `/legal/data` | `app/(studio)/legal/data/page.tsx` | "How we handle your data" from DPA Annex 3 (noindex) | public | NEW |
| `/legal/subprocessors` | `app/(studio)/legal/subprocessors/page.tsx` | Sub-processor list, one card per vendor, from DPA Annex 3 (noindex) | public | NEW |

## Write actions to stop before (read-only audit)

Add tour to catalog / start rewrite (`/portal/tours`), rewrite panel (`/portal/tours/mine`), brand save and fact
add/edit/delete (`/portal/brand`, `/portal/facts`), pick-to-write and the writer (`/portal/create/*`), bulk publish /
unpublish / put back / move to draft (`/portal/content*`), connect / test / disconnect (`/portal/content/publish`,
`/portal/account/integrations`), retirement settings save (`/portal/account/settings`), add-on request
(`/portal/account/add-ons`), Trip planner settings and key (`/portal/account/trip-planner`). Open forms and confirm
dialogs to screenshot them; never submit.
