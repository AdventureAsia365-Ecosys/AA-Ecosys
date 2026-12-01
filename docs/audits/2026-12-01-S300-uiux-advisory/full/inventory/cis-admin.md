---
id: OPS-08-s300-uiux-full-inventory-cis-admin
title: "S300 full UI/UX audit: AA-CIS admin route inventory"
description: "Every user-facing page route of the AA-CIS admin (63 routes), its purpose, the staff roles that may open it, and the 8 batches used for the page-by-page audit."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [aa-cis-app]
last_reviewed: 2026-12-01
review_every_days: 90
related: []
---

# AA-CIS admin: route inventory (S300 full audit)

Agent: Claude Code (read-only advisory lane). Source: AA-CIS-App `frontend/app/**/page.tsx` (64 page files, the same
set on the local `main` 41116bfbd and on `origin/main` 493ca28fc), host `https://aa-cis.lumiguides.it.com`.

## Where access is decided

- **Pages:** `frontend/lib/rbac.ts` `PAGE_RULES` (lines 155–234; first matching prefix wins, `pageRule` line 236). A
  rule opens a page to any subject holding one of its capabilities (`canSeePage`, line 241); the role lists beside the
  capabilities are documentation kept equal by `lib/rbacCaps.test.mjs`. `proxy.ts` enforces it (lines 130–174): no
  rule → `/login`; a staff session without the capability → its own landing page (not an error page).
- **Nav:** `frontend/lib/adminIa.ts` `ADMIN_IA` (8 groups, 55 items incl. 4 external Booking items) – an item shows
  only when `canSeeNavItem` passes.
- **Roles (9, not 5):** `rbac.ts:22-28` – `admin`, `content`, `viewer`, `content_lead`, `tenant_qa`,
  `customer_success`, `support`, `finance`, `ai_ops`. The `reviewer` role named in the brief no longer exists: it was
  merged into `content` (CIS 363) and its alias removed (CIS 375), `rbac.ts:19-21`. Custom roles (`custom_<name>`,
  AA-1155) open pages by their own capability list.
- **Landing page after sign-in** (`rbac.ts:416-423`): admin, content_lead, content, tenant_qa → My work;
  customer_success, support, finance → Tenants; ai_ops → AI gateway; viewer → Review Queue.

Role abbreviations below: **A** admin, **C** content, **V** viewer (read only), **CL** content_lead, **TQ** tenant_qa,
**CS** customer_success, **SU** support, **FI** finance, **AI** ai_ops. Role groups (`rbac.ts:30-62`):
ALL_STAFF = A C V CL TQ AI; CONTENT_WORKERS = A C CL; TENANT_QA = A CL TQ; WRITING_LAB = A CL TQ AI;
TENANT_DESK = A CS SU FI; TENANT_BOOK = A CS SU; AI_SPEND = A AI FI.

"First pass" = already captured in `../../audit/cis-admin.md` (12 routes, `../../audit/cis-admin-axe.json`). The full
audit re-visits them only for new evidence (other roles, states, flows).

E2E identities for the page walk (root ADR 0006a): A10b `e2e-cis-admin@` (built-in `admin`, `tools/uat/lib/signin.cjs:71`)
for every batch; A10h E2E owner for owner-only views and the AA-1157 "view as a lower role" switch (read-only session
as `content` / `customer_success` / `ai_ops` / `finance` / `viewer` to check what each role sees without extra accounts).

## Not in scope / not a page

| Path | File | Why excluded |
|---|---|---|
| `/kit-gallery` | `app/kit-gallery/page.tsx` | Visual-test page; exists only in a `KIT_GALLERY=1` build, every deployed build answers 404 (header comment lines 1–6). |
| Trade group: `/`, `/agency-billing`, `/pricing/agency-tiers`, `/b2b-desk` | `lib/adminIa.ts` (Trade) | Pages of the Booking admin app opened from the CIS sidebar (`external: "booking"`); audited in the booking-admin inventory, not here. Visible to holders of `billing.read` / `tenant.book.account.read`. |
| Legacy URLs (`/admin/content-quality`, `/admin/cost-ops`, `/admin/platform/cost`, `/admin/writing-memory`, `/admin/tenant-activity`, `/admin/platform-stats`, `/admin/data-erasure`, `/admin/platform/agencies`, `/admin/dashboard`, …) | `lib/adminIa.ts` `ADMIN_ROUTE_MOVES`; `proxy.ts:123-128` | 307 redirects only, no page. Spot-check that each lands (part of batch 1). |

## Batches

| # | Batch | Routes | First pass covered |
|---|---|---|---|
| 1 | Entry and Home | 7 | login, my-work, overview |
| 2 | Tenants | 7 | tenants, tenants/[id] |
| 3 | AA Catalogue: pipeline and content workspace | 9 | content-workspace |
| 4 | AA Catalogue: assets, prices, SEO and settings | 10 | none |
| 5 | Tenant content QA | 6 | none |
| 6 | AI & spend and Writing Lab | 8 | ai-gateway, spend, lab |
| 7 | Platform: people, operations and settings | 9 | jobs, platform/settings, platform/compliance |
| 8 | Platform: reference and developer | 7 | none |
| | **Total** | **63** | 12 |

### Batch 1 – Entry and Home

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/login` | `app/login/page.tsx` | Staff sign-in (Cognito WORKFORCE "Sign in with company email"; legacy password form off by default). | public |
| `/` | `app/page.tsx` | Bare root; redirects to `/admin/upload` (line 5). | any (redirect) |
| `/admin/my-work` | `app/admin/my-work/page.tsx` | Landing page: the caller's queues as tiles by capability (Needs your approval, Content work, Platform, Keep an eye on). | A C CL TQ (+ custom roles with a tile capability or `ops.read`) |
| `/admin/overview` | `app/admin/overview/page.tsx` | Ecosystem status: live and period status of CIS, TripPlanner, Booking and CRM (AA-1140). | A |
| `/admin/platform/apps` | `app/admin/platform/apps/page.tsx` | App health: health and running commit of every app (Home group item). | A |
| `/admin/reports` | `app/admin/reports/page.tsx` | Report register, KPI scorecard runs, "generate now". | A |
| `/admin/data-coverage` | `app/admin/data-coverage/page.tsx` | Live counts of every stage from raw upload to TripPlanner, Booking and CRM (numbers only). | A |

Note for the audit (code evidence, new): `/` sends every role to `/admin/upload` (`app/page.tsx:5`), while the landing
page since AA-1190 is My work for admin/content roles (`rbac.ts:419`). Roles without Upload (V, CS, SU, FI, AI) take a
second redirect from the proxy (`proxy.ts:171-174`); admin and content roles land on Upload, not My work. `/admin`
itself is fixed on `origin/main` (S299 OC-082, `adminRootTarget`), `/` is not.

### Batch 2 – Tenants

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/admin/tenants` | `app/admin/tenants/page.tsx` | Tenant directory: lifecycle stats, status (active / suspended / offboarded), offboard / restore; rows filtered to the caller's book. | A CS SU FI |
| `/admin/tenants/[id]` | `app/admin/tenants/[id]/page.tsx` | Tenant 360 (tabs: subscription, billing, members, settings, brand, markets, tours, quality, cost, activity, api, audit). Sample: `/admin/tenants/00000000-0000-0000-0000-000000000001` (AA internal tenant). | A CS SU FI |
| `/admin/tenants/assignments` | `app/admin/tenants/assignments/page.tsx` | Who looks after which tenant (owner, backup, support); only admin assigns. | A CS SU |
| `/admin/tenants/agencies` | `app/admin/tenants/agencies/page.tsx` | CRM agencies console (CRM L1 relay); read-only for the book roles. | A CS SU |
| `/admin/tenants/data-erasure` | `app/admin/tenants/data-erasure/page.tsx` | Data erasure inventory and runs (DRY RUN first; apply needs a flag and Cognito session). Audit stops at the confirm step. | A |
| `/admin/tenants/plans` | `app/admin/tenants/plans/page.tsx` | Plans and add-ons catalogue (create, edit, retire: admin). | A FI |
| `/admin/tenants/view-as` | `app/admin/tenants/view-as/page.tsx` | Read-only "view as partner" of one tenant; reached from the Tenant 360 start button (`_components/ViewAsStart.tsx:4`), not in the sidebar. | A CS SU |

### Batch 3 – AA Catalogue: pipeline and content workspace

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/admin/upload` | `app/admin/upload/page.tsx` | Upload (S0): Excel ingest of supplier tours, ingest runs and gates (1,643 lines). | A C CL |
| `/admin/s1-rewrite` | `app/admin/s1-rewrite/page.tsx` | Rewrite (S1): tours with rewrite count, history, trigger a rewrite. | A C CL |
| `/admin/review` | `app/admin/review/page.tsx` | Review Queue (HITL): edit, regenerate (bulk), approve. Landing page of the viewer. | A C V CL TQ AI (writes hidden for V) |
| `/admin/master-content` | `app/admin/master-content/page.tsx` | Master Content: the master pool with filters and quality-score distribution (1,545 lines). | A C V CL TQ AI |
| `/admin/atom-curation` | `app/admin/atom-curation/page.tsx` | Atoms and routes: atomize, segment, score, route/hub sections (`?section=`). | A CL |
| `/admin/content-workspace` | `app/admin/content-workspace/page.tsx` | List of hand-made tours (supplier sent one tour outside Excel). | A C V CL TQ AI (New tour needs `content.write`) |
| `/admin/content-workspace/new` | `app/admin/content-workspace/new/page.tsx` | New hand-made tour form (Create makes the tour + first draft). Audit stops before Create. | same page rule as above; creating needs A C CL |
| `/admin/content-workspace/[tourId]` | `app/admin/content-workspace/[tourId]/page.tsx` | Editor of one tour: facts, customer wording through the draft gate, preview, history, required list. Sample: first row of the list. | A C V CL TQ AI |
| `/admin/content-workspace/supplier-links` | `app/admin/content-workspace/supplier-links/page.tsx` | Live tours whose supplier is only sheet text; link to an AA supplier (DRY RUN first). Not in the sidebar (link on the list page, line 66). | A C V CL TQ AI (linking: A CL) |

### Batch 4 – AA Catalogue: assets, prices, SEO and settings

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/admin/places` | `app/admin/places/page.tsx` | Places: coverage per country, content validity report, fixes (merge, hide trails, area precision). | A |
| `/admin/places/cards` | `app/admin/places/cards/page.tsx` | Place cards: verify / reject, duplicates, build missing cards (was Content quality › Cards). | A CL TQ |
| `/admin/photos` | `app/admin/photos/page.tsx` | AA marketing photos: Overview, Tours, Folders, Gallery; match places and covers. | A CL |
| `/admin/facts` | `app/admin/facts/page.tsx` | Platform Facts Entries the T9 writer may cite; add / edit / delete need `quality.write`. | A C V CL TQ AI |
| `/admin/reference-prices` | `app/admin/reference-prices/page.tsx` | Structured reference prices per tour: inline edit, accept, Excel export / import with DRY RUN. | A C CL CS FI (writes: A CS) |
| `/admin/supply-content` | `app/admin/supply-content/page.tsx` | Supply copy: list of Booking hotels / services copy. | A C V CL TQ AI |
| `/admin/supply-content/[id]` | `app/admin/supply-content/[id]/page.tsx` | One hotel or service (Booking's "Edit in CIS" target): edit, regenerate, publish / reject. Sample: first row of the list. | A C V CL TQ AI |
| `/admin/aa-content` | `app/admin/aa-content/page.tsx` | AA content for the partner CRM: drafts, publish / retire / restore. | A C V CL TQ AI |
| `/admin/seo-intelligence` | `app/admin/seo-intelligence/page.tsx` | SEO Intelligence: Overview, Keywords, Questions, Gaps (search demand × SEO context × published tours). | A CL |
| `/admin/settings` | `app/admin/settings/page.tsx` | Catalogue settings: pipeline gates, AA house style, SEO config (old `?tab=tenant` / `?tab=ui-kit` redirect away). | A C V CL TQ AI |

### Batch 5 – Tenant content QA

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/admin/tenant-qa` | `app/admin/tenant-qa/page.tsx` | Group root; redirects to Content quality (line 6). | A CL TQ |
| `/admin/tenant-qa/quality` | `app/admin/tenant-qa/quality/page.tsx` | Content quality: every T9 piece with status, failed gates and flags; sentence cut / rewrite; T2 versions. Tenants never see this (internal scores). | A CL TQ CS (CS: own book, read only) |
| `/admin/tenant-qa/trace` | `app/admin/tenant-qa/trace/page.tsx` | Content Trace: one merged table of write / angle / gate / review / publish per tenant piece. | A CL TQ |
| `/admin/tenant-qa/review-log` | `app/admin/tenant-qa/review-log/page.tsx` | Review log (was Platform Stats): cross-tenant review statistics. | A CL TQ |
| `/admin/tenant-qa/slate` | `app/admin/tenant-qa/slate/page.tsx` | Per-tenant Slate (was atom-curation section 05). | A CL TQ |
| `/admin/tenant-qa/compliance` | `app/admin/tenant-qa/compliance/page.tsx` | AA-subject gate holds and retired-tour flags of live posts; release (admin, reason + content hash). Audit stops before Release. | A CL TQ |

### Batch 6 – AI & spend and Writing Lab

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/admin/ai-gateway` | `app/admin/ai-gateway/page.tsx` | AI gateway: Providers (connections, credit), Routing, Models & trials, Budgets with app profiles, Calls, Guide (`?tab=`). | A AI FI |
| `/admin/spend` | `app/admin/spend/page.tsx` | Spend: overview, by app, LLM tree, DataForSEO, monthly AWS bills / cost statement (1,248 lines). | A AI FI |
| `/admin/usage` | `app/admin/usage/page.tsx` | Usage explorer: requests, tokens, cost, latency by one or two dimensions; saved views (all controls in the URL). | A AI FI |
| `/admin/lab` | `app/admin/lab/page.tsx` | Writing Lab root; redirects to the first stage (`/admin/lab/a1-s1`). | A CL TQ AI |
| `/admin/lab/[stage]` | `app/admin/lab/[stage]/page.tsx` | One pipeline stage of the Writing Lab. Stages (`lib/writingLab.ts:26-29`): `a1-s1`, `t2-rewrite`, `t9-blog`, `t9-social`. | A CL TQ AI |
| `/admin/lab/writing-memory` | `app/admin/lab/writing-memory/page.tsx` | Writing memory: signals, candidate rules, fact verdicts, mining jobs (writes: A AI). ai_ops reads tenant text, logged per read. | A CL TQ AI |
| `/admin/lab/eval-runs` | `app/admin/lab/eval-runs/page.tsx` | Eval runs: runs, a run's items, one item beside its source and flags; lineage reads. | A CL TQ AI |
| `/admin/decisions` | `app/admin/decisions/page.tsx` | Jev Decisions: decision summary, log, questions with status guide. | A |

### Batch 7 – Platform: people, operations and settings

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/admin/platform` | `app/admin/platform/page.tsx` | Group root; redirects to Staff (line 24). | A |
| `/admin/platform/staff` | `app/admin/platform/staff/page.tsx` | Staff & access directory: create, roles, disable / enable, sign-out (writes need an owner on Cognito). | A |
| `/admin/platform/staff/[id]` | `app/admin/platform/staff/[id]/page.tsx` | Deep link: directory with one account's drawer open (Booking "managed in CIS" link). Sample: first row. | A |
| `/admin/platform/roles` | `app/admin/platform/roles/page.tsx` | Roles & permissions of every app, read only (built-in and custom). | A |
| `/admin/platform/audit` | `app/admin/platform/audit/page.tsx` | Audit log (hash-chained staff and system events). | A |
| `/admin/jobs` | `app/admin/jobs/page.tsx` | Jobs: durable job queue (`shared.job`), Queue & workers, history and cost. | A |
| `/admin/platform/alerts` | `app/admin/platform/alerts/page.tsx` | Alerts: Catalogue (every alert condition) and Recipients (`?tab=`). | A |
| `/admin/platform/settings` | `app/admin/platform/settings/page.tsx` | Settings registry: every threshold, limit and cap; propose / approve / reject with reason and history. Audit stops before Propose. | A |
| `/admin/platform/compliance` | `app/admin/platform/compliance/page.tsx` | Compliance readiness per framework (Evidenced %), controls and evidence; Refresh evidence. | A (`compliance.read`) |

### Batch 8 – Platform: reference and developer

| Route | File | Purpose | Roles |
|---|---|---|---|
| `/admin/platform/infra` | `app/admin/platform/infra/page.tsx` | Infra limits kept in Terraform (WAF, API GW throttles, Lambda concurrency, budgets, alarms), read only, with where to change each. | A |
| `/admin/platform/delivery` | `app/admin/platform/delivery/page.tsx` | Delivery: CI/CD and DORA per app (`?app=` tab). | A |
| `/admin/platform/catalogue` | `app/admin/platform/catalogue/page.tsx` | Product map: what each app can do and how the apps link. | A |
| `/admin/platform/ui-kit` | `app/admin/platform/ui-kit/page.tsx` | UI kit living reference (static sample data). | A |
| `/admin/api-docs` | `app/admin/api-docs/page.tsx` | OpenAPI reader for the CIS API (rendered with the kit). | A |
| `/admin/data-model` | `app/admin/data-model/page.tsx` | Live ERD of every schema from the nightly dump, PII tags, diff summary. | A |
| `/admin/docs` | `app/admin/docs/page.tsx` | Docs catalog reader (EN / VI switch, owner-only pages filtered by the backend; feedback view admin only). | all 9 roles (`docs.read`) |

## Inventory observations (code only, for the page-by-page batches)

1. **Stale "Admin only" headers.** Several page headers state an access rule the RBAC table no longer has:
   `app/admin/docs/page.tsx:6` says "Admin only" but `rbac.ts:204` opens it to every staff role (AA-1133 B7);
   `app/admin/lab/page.tsx:2` and `app/admin/lab/writing-memory/page.tsx:2` say admin only, `rbac.ts:199` opens the
   Lab to A CL TQ AI; `app/admin/tenant-qa/slate/page.tsx:2` and `app/admin/tenant-qa/page.tsx:2` say admin only,
   `rbac.ts:196` is TENANT_QA; `app/admin/tenants/agencies/page.tsx:2` and `app/admin/tenants/plans/page.tsx:2` say
   admin only, `rbac.ts:167,169` add CS SU / FI. Low UX impact, but agents read these headers first.
2. **Sidebar breadth vs role.** Admin sees all 55 nav items (Home 5, Tenants 5, AA Catalogue 15, Tenant content QA 5,
   AI & spend 3, Writing Lab 4, Trade 4, Platform 14); a `viewer` 8 (Review Queue, Master Content, Content workspace,
   Facts, Supply copy, AA content, Catalogue settings, Docs; Review is its landing page); a `finance` user 7 CIS items
   (Directory, Plans & add-ons, AI gateway, Spend, Usage explorer, Reference prices, Docs) plus the 4 Trade links. The
   full audit should capture the sidebar per role (view-as) to check the empty-group and naming experience.
3. **Pages reachable only from inside another page:** `/admin/tenants/view-as`, `/admin/content-workspace/new`,
   `/admin/content-workspace/supplier-links`, `/admin/platform/staff/[id]`, `/admin/supply-content/[id]`,
   `/admin/content-workspace/[tourId]`, `/admin/tenants/[id]`: breadcrumbs and Back behaviour matter here.
4. **Very large single-file pages** (density and maintainability candidates): Upload 1,643 lines, Master Content
   1,545, atom-curation 1,268, Spend 1,248, S1 rewrite 951, data-model 780, review 688, decisions 676, docs 668,
   trace 665.
