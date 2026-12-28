# ADR 0019 — B2B-only ecosystem model: Adventure Asia sells to tenants only; Content is the base product, CRM and TripPlanner are add-ons, Booking is the B2B back office

- **Status:** **Accepted** (tech lead, S265, 03/11/2026) for the invariants and technical decisions d1–d23. The S265 decision page recorded all 44 items. 40 follow the recommendation. Four take another option: d6 `merge_now`, d9 `all_in_booking`, d16 `all_on_dev` and d23 `move_tp_to_ecs`. Items b1–b21 are **business decisions taken by the tech lead on the decision page (S265); the business owner may revisit** them. A change there updates this ADR. It does not reopen d1–d23.
- **Context source:** the meeting of 02/11/2026 that settled the B2B-only model.
- **Design and evidence:** the S265 ecosystem restructure audit, [`docs/audits/2026-11-03-S265-ecosystem-restructure/`](../audits/2026-11-03-S265-ecosystem-restructure/README.md): `README.md` (sections 1–13), `decisions.json` (options and trade-offs), `approvals.json` (choices and notes) and [`clarifications.md`](../audits/2026-11-03-S265-ecosystem-restructure/clarifications.md) (answers to the approval notes, the redesign for the four other choices, the staff role matrix, TripPlanner hosting cost, the prod plan and the revised order). This ADR is built from the reviewed draft `adr-0019-draft.md` in the same folder.
- **Amends:** [ADR 0001](0001-ecosystem-target-architecture.md), [0004](0004-aa-booking-stack-and-bootstrap.md), [0005](0005-pricing-and-supplier-rates.md), [0005a](0005a-b2b-resale-warn-and-vnd.md), [0006](0006-ecosystem-identity.md), [0010](0010-aa-partner-app.md), [0010a](0010a-content-studio-partner-sign-in.md), [0016](0016-one-design-system-guarded-kit-copies.md) and [0018](0018-lean-aws-account-model.md). Each one carries an "Amended by ADR 0019" pointer (see [ADRs amended](#adrs-amended)). It extends [ADR 0015](0015-tour-liveness-and-retirement-propagation.md) (d20) but does not change any of its decisions.
- **Respects, unchanged:** ADR 0002 (only CIS writes content), 0003/0003a (job tables per owner), 0006b d4 (a CIS event never grants a CRM role), 0008/0008a (no fifth app; the CRM keeps its own gateway), 0009 (gateway route order), 0010 d9 (bring-your-own integrations), 0017 (migrations in the app PR). It also keeps the standing rule that every new paid service needs its own yes, with the monthly cost stated first.
- **Scope:** every repo: AA-CIS-App, AA-Partner, AA-Booking, AA-TripPlanner-Web, AA-CIS-Infra and root.
- **Related Linear:** AA-1034 (R0: this ADR and the records), AA-1028 (becomes R1), AA-1016, AA-1029, AA-1030, AA-1007, AA-1008, AA-1004, AA-820, AA-969, AA-1005 and AA-703 (both re-scoped), AA-990, AA-1003, AA-855, AA-965.

## Context

Until now the ecosystem served two audiences. TripPlanner was a B2C front door under the Adventure Asia (AA) brand. Its leads became AA-owned B2C trip cases in Booking, and Booking held raw traveller PII. On 02/11/2026 the business settled one model: **AA sells only to partner agencies (tenants)**, sells no tour it does not operate, and keeps no end-customer data of its own.

The S265 audit found that the codebase already has most of the pieces: tenant RLS, the partner pool with MFA, the CRM vault, catalog contracts and tour liveness (ADR 0015). Four things are wrong for the new model:

- **One agency, three records.** An agency lives in `shared.tenants`, `crm.tenant` and `booking.b2b_partners`. Creating one takes seven manual steps across three UIs. There are three status vocabularies and three sets of plan names.
- **No tenant in TripPlanner.** TripPlanner has no `tenant_id`, and its leads become AA B2C cases.
- **Staff roles are too coarse.** `shared.admin_role` is `admin`, `reviewer`, `content` or `viewer`, so all tenant, money and AI work requires `admin`. Nothing assigns tenants to an account manager.
- **The CRM can sell non-AA products.** It allows agency-owned suppliers, tours included.

## Decision

### Invariants

1. AA sells to tenants only. After cut-over, no app creates an AA-owned end-customer record.
2. The tenant is the **controller** of end-customer data and AA is the **processor**, on every app. This extends ADR 0008a d1 from the CRM to the whole platform.
3. Anything a tenant shows or sells that refers to a tour or experience points to a **live** AA `tour_id` or atom (ADR 0002, 0015).
4. Tenants see content only. QA, held items and flags stay in AA Admin.
5. Mail, payments and messaging run on the agency's own accounts (bring-your-own).
6. Apps check **feature keys**, never plan names.

### Technical decisions (tech lead; dN answers TL-N)

**d1 Control plane in CIS `shared` (TL-1).** The CIS `shared` schema is the master for the tenant account, lifecycle, plans, subscriptions, entitlements, staff assignment and `data_region`.

- `crm.tenant` and `booking.b2b_partners` become read-only projections of the CIS master. CIS is the only **source**: no app edits account, lifecycle or plan data locally. Each app's own pull job writes its own projection: AA-Partner `crm_entitlement_pull` writes the CRM side, and Booking `bk_tenant_pull` creates and updates `booking.b2b_partners` (owned by `bk_owner`).
- New in R1: columns on `shared.tenants` (`account_status`, `suspend_reason`, `data_region` default `'us'`, `kind`, `time_zone`, billing fields) and the tables `shared.plan`, `shared.plan_feature`, `shared.tenant_subscription`, `shared.tenant_entitlement`, `shared.tenant_entitlement_override` and `shared.tenant_account_event`.
- Creating a tenant becomes one action: the `tenant_provision` saga on `shared.job`.
- "Booking only manages tenants (B2B)" means Booking does only B2B work with tenants. It does not hold the tenant master record.

**d2 Feature keys (TL-2).** Entitlements are materialised in `shared.tenant_entitlement` and published as the new contract `tenant.entitlements.v1`.

- The contract has three parts: the view `shared.v_tenant_entitlement_v1`, `GET /tenant/v1/tenants/{id}/account` and an account-event feed.
- Consumers pull it: CRM `crm_entitlement_pull` and Booking `bk_tenant_pull`. TripPlanner reads the view.
- The hard-coded `PLAN_LIMITS`, the 10/10/50 quota ledger and the UI `PLAN_OPTIONS` are retired. `ai.budget_usd_monthly` replaces the stand-alone budget rows (closes AA-1016).

**d3 Staff roles (TL-3).**

- `shared.admin_role` gains `content_lead`, `tenant_qa`, `customer_success`, `support`, `finance` and `ai_ops`. `ALTER TYPE` runs in its own migration.
- `reviewer` merges into `content`. The same CIS migration fixes `admin_users_email_chk`, and the `cis-reviewer` group stays as an alias for one release. (Done S269, AA-1035 R2 close-out: CIS 375 moves the last row, the A10 E2E account, to `content` and forbids `reviewer`; the alias is gone from the code and AA-CIS-Infra drops the group.)
- `shared.staff_app_grant` and `shared.staff_crm_grant` stay. Booking `sales` now means the agency desk.
- Booking gains a `finance` role (d9). This takes three changes:
  - a **CIS** migration adds `'finance'` to `staff_app_grant_role_chk`. The check is on `shared.staff_app_grant` (owner `cis_owner`), which `schema-ownership.md` gives to CIS, so Booking may not migrate it;
  - Infra adds a Cognito group `booking-finance` in `identity.tf` (proposed precedence 75, between `booking-content_creator` 70 and `crm-platform-admin` 80);
  - Booking reads the role from the Cognito group `booking-finance` in `cognito:groups`, backed by the CIS grant in
    `shared.staff_app_grant` (`role = 'finance'`), like its other roles, and gates the invoice and payment routes with
    it. The finance role is not read from the CIS → Booking bridge token, which AA-911 retires.
- The full role table and permission matrix are in `clarifications.md` section 3.

**d4 Tenant scope enforced on the server (TL-4).**

- New `shared.staff_tenant_assignment` (owner, backup or support; one owner per tenant).
- Every `{tenant_id}` route uses the `require_tenant_scope` dependency. A CI test checks that every such route uses it, and an isolation probe runs against it.
- The `crm.ops.v1` relay forwards the staff member's scope. `admin` bypasses scope.
  - *How (S269, AA-1035 R2 close-out):* the relayed token is the staff member's own, so the CRM does not trust a scope sent with it. For a caller in `cis-customer_success` / `cis-support` it reads the scope from CIS (`tenant.membership.v1` 1.3 `getStaffTenantScope`, M2M, cached at most 30 s, fail closed) and serves only those tenants (`crm.ops.v1` 1.12); CIS also filters the relay itself. `cis-admin` / `crm-platform-admin` keep every agency.
- This is an auth change, so it gets an independent review.

**d5 Support access (TL-5).** "View as tenant" is read-only, lasts at most 60 minutes, requires a reason or ticket, shows a banner and is logged in `shared.staff_view_as_session`. Staff reach end-customer PII in the CRM only through `crm.support_grant`, which the tenant owner grants.

**d6 One agency app now (TL-6, chosen over `keep_crm_host`).** In R3, AA-Partner `portal/` merges into `web/` as one Next.js app with route groups for studio, CRM and planner.

- The `aa-crm-<env>-portal` service is removed after the cut-over.
- People sign in one way only: the partner pool with MFA, through one session owned by the merged app.
- API-key sign-in for people (`/tenant-login`, `PORTAL_API_KEY_SIGNIN`) is removed in the same release, which brings forward ADR 0010a d5's clean-up.
- All tenant API-key code and data go too:
  - CIS `POST /auth/tenant-login`, which has two handlers: `api/main.py:385` (not marked deprecated) and `api/routers/auth.py:163` (`deprecated=True`). Before removal, 30 days of `audit_log` are checked for callers.
  - `verify_tenant_api_key` (`api/routers/auth.py:267`; no route depends on it), the dead Lambda authorizer, the key issue / rotate / restore code in `api/routers/admin.py`, and the API-key card in Account.
  - `shared.tenants.api_key_hash` is set to NULL, then dropped under the destructive-ops DRY RUN.
  - Offboarding moves from the `REVOKED_` key marker to `account_status` (d1).
- **Done in R3 slice 3 (S267, AA-1036):** the 30-day `audit_log` check found only synthetic E2E tenants signing in
  with a key (no agency); both `/auth/tenant-login` handlers answer 410 Gone with a body naming the partner sign-in;
  the key code (verify, issue, rotate, restore, the Account key card, the studio API page, the E2E key copy sync and
  its task role grant) is removed; CIS 368 sets `api_key_hash` NULL; the column DROP waits for its DRY RUN and the
  tech lead's yes; the four `aa-cis/dev/e2e-tenant/*` secrets are orphan-delete.
- **Consequence:** the only machine path an agency has to `/v1/*` today is the 24-hour JWT from `POST /auth/tenant-login` (`X-API-Key` is not wired to any route). Removing it ends all agency machine access to `/v1/*` until R8.
- **Stays:** AA-internal M2M. AA-Partner calls `booking.b2b.v1` and CIS `tenant.membership.v1` with `aa-m2m` client credentials. That is AA machines calling AA machines, not a tenant key.
- **Deferred to R8:** a machine API for agencies (higher tier, b4), built only when a paying tenant asks, with scoped, rotatable credentials and its own cost yes.
- The CIS tenant-session exchange stays as a server-side call, now inside the one app, so the byte copies of `portal/lib/session.ts` and `seal.ts` go.

**d7 One invitation carrying a role map (TL-7).**

- An invitation sent through the AA-Partner API carries `{"content": …, "crm": …}`. The `crm` key is valid only when the tenant has `crm.core`.
- The CRM role is written to `crm.member` by the tenant owner or admin's own action. This keeps ADR 0006b d4.
- `shared.tenant_members` and `crm.member` stay separate records.
- A tenant always lands on Content. Add-ons open per entitlement or after a "Request" to the account manager.

**d8 Booking's B2C part: freeze, port one gap, drop (TL-8).**

- Now: a feature flag plus `REVOKE INSERT` on `booking.customers` and its customer tables.
- `booking.trip_cases` gets a `b2b`-only CHECK (`NOT VALID`, then validated).
- One slice is ported to the CRM: maker-checker for manual payments, optional per tenant.
- The tables are dropped later under the destructive-ops DRY RUN procedure.
- S253 "build every Figma screen" is reversed for the B2C screens. Supply, pricing, ops and B2B screens stay, and Partners and Settlement are added.

**d9 Every invoice is issued from Booking (TL-9, chosen over `manual_split`).** Booking issues both SaaS subscription invoices and tour settlement invoices to agencies.

- **New tables (bk migration):**
  - `booking.agency_invoice`, keyed by `party_tenant_id`, with `invoice_kind` ∈ `saas`, `settlement`, period, currency, tax, status, `e_invoice_no` and a bill-to snapshot.
  - `booking.agency_invoice_line`, with a CHECK that every line has its invoice's kind, so software fees and tour money never share an invoice (b17).
  - `booking.agency_payment`: maker-checker (recorder ≠ approver), evidence required.
  - `booking.invoice_sequence`: gap-free numbers, one series per kind (`AAS-` software fee, `AAT-` tour settlement).
  - `booking.billing_entity` (AA's issuing legal entity, b10) and `booking.tax_rule` (tax and footer wording as data, b17).
- `booking.invoices` stays B2C-only (`bill_to_kind` is `'customer'` only, `trip_case_id` NOT NULL) and is frozen with d8.
- **Bill-to legal fields** (legal name, tax ID, billing e-mail) live on `shared.tenants` (CIS is master, d1). Booking takes a snapshot of them into the invoice when it is issued.
- **Every tenant**, Content-only included, gets a `booking.b2b_partners` projection row from `bk_tenant_pull`. `m2m_client_id` is AA-Partner's client, not a per-tenant one, so the row can exist for any tenant. d17 needs it too.
- **Jobs:** `bk_saas_invoice_draft` (start of period, lines from the subscription in `tenant.entitlements.v1`) and `bk_settlement_draft`.
- **Paid-through:** Booking publishes `booking.v_tenant_billing_status` (`paid_through`, `overdue_amount`). The CIS `tenant_billing_tick` job reads it and moves the subscription status. CIS stays the only writer of subscription state.
- **Role:** `finance` (d3).
- **Screens now:** a "Trade" group in the AA Admin nav opens Booking admin through the app switcher (same WORKFORCE sign-in), and Tenant 360 gets a read-only Billing tab with "Open in Booking". Merging the Booking screens into the CIS frontend is deferred to R8, after the B2C screens are gone.
- **No paid service:** invoice documents are generated in the system and payment is marked by hand (b14).

**d10 TripPlanner rebuilt in place (TL-10).** TripPlanner gets `tenant_id NOT NULL` with ENABLE and FORCE RLS, after a backfill to a demo tenant and one shadow deploy.

- The tenant comes from the path `/{slug}` on the existing host, plus a launcher button. CSP stays `frame-ancestors 'none'`.
- Tenant configuration comes from `catalog.v_tenant_tripplanner_v1` and tours from `catalog.v_tenant_tour_v1`.
- Subdomains, custom domains, iframe embed and a headless API come later, each on its own trigger.
- **Amendment (S270, AA-1038 slice 1):** the shadow phase is TripPlanner migration tp-025 (applied on Dev 05/11/2026). It adds `tenant_id uuid NOT NULL` to `tripplanner.sessions`, `trip_drafts`, `trip_events` and `outbox`, backfills every existing row to the demo tenant `aa-tripplanner` (fixed id `00000000-0000-0000-0000-000000000002`, kind `demo`), and gives the column a default that reads the `app.tenant_id` setting and falls back to that demo tenant. It turns RLS on with ENABLE, not FORCE: one permissive policy `<table>_tenant_shadow` per table, `TO tripplanner` only, allows every row while `app.tenant_id` is unset and filters reads and writes to that tenant once it is set. The owner `tp_owner` bypasses, so the owner views read by Booking and CIS (`v_inquiry_outbox`, `v_ops_*`) keep every row. The one shadow deploy is the TripPlanner code change that binds the demo tenant on every assembly request. `tenant_id` is a soft key to `shared.tenants` (no foreign key across owners); the CIS row for `aa-tripplanner` is seeded with the view-contract slice (S274). FORCE, the strict policies without the unset branch, dropping the demo fallback default and a system path for the jobs Lambda come in the FORCE slice (S276).
- **Amendment (S271, AA-1038 slice 2):** CIS 379 adds the view `catalog.v_tenant_tripplanner_v1` (contract `tenant.entitlements.v1` 1.4, SELECT to `tripplanner` only): one row per tenant with a TripPlanner subscription (kind internal excluded), with the slug, trading name, status, `served` (in service and `tp.hosted` live), the launcher and BO-8 badge flags, `theme` and `locale`. Theme and locale live in the new CIS table `shared.tenant_tripplanner_site` (kit token name -> `#rrggbb`, CHECKed). CIS 379 also seeds the demo tenant `aa-tripplanner`. **A bound tenant reads AA master catalogue rows only** (the tour views keep the master tenant in their WHERE); the tenant's own text comes with `catalog.v_tenant_tour_v1`. TripPlanner serves `/{slug}/plan` only for a served row (404 otherwise, the same for an unknown slug); the bare path stays the demo tenant. The BFF resolves the slug and sends the assembly Lambda a signed tenant assertion (`x-tp-tenant`, HMAC-SHA256, 120 s life, key derived from the existing edge key, so no new secret); the Lambda binds the tenant only after the signature and expiry check out (401 otherwise, before any SQL). RLS stays in shadow mode.
- **Amendment (S276, AA-1038 FORCE slice):** TripPlanner migration tp-028 makes the tenant row-level security of `tripplanner.sessions`, `trip_drafts`, `trip_events` and `outbox` enforcing. Row security is FORCED, and each table has three permissive policies instead of the shadow one. `<table>_tenant` (TO `tripplanner`) allows only the rows of the bound `app.tenant_id`, so a connection with no tenant context sees and writes no row. `<table>_system` (TO `tripplanner`, `tp_owner`) allows every row while the setting `app.tenant_scope` is `'system'`. Only the TripPlanner jobs Lambda opens it, for the outbox redaction and the lead delivery that work across tenants, and a TripPlanner test fails when any other module does. `<table>_owner_read` (SELECT TO `tp_owner`) allows every row with no tenant bound and the bound tenant's rows otherwise, so the owner views read by CIS (`v_ops_*`) keep their totals. The `tenant_id` default is the bound tenant with no demo fallback, and the retired `v_inquiry_outbox` becomes a `security_invoker` view. The system path is a setting, not a new database role, because the jobs Lambda shares the login role of the other two Lambdas. A per-tenant loop could not list the tenants without reading across them. The jobs code ships before the apply. The nightly DB Isolation Probe checks the four tables through `tripplanner`'s own login (AA-CIS-Infra cells `tenant.tripplanner_isolation` and `rls.tripplanner_system_scope`, expected from tp-028).
- **Amendment (S278, AA-1094, system audit M20 / M21):** CIS 404 adds the view `catalog.v_tenant_tour_v1` (contract [`catalog.tenant_tour.v1`](../contracts/catalog.tenant_tour.v1.json), SELECT to `tripplanner` only): per agency tenant in service with a TripPlanner subscription, the live AA tours with a version publishable on the agency's site, with the served text of the catalogue key and AA's facts of the live tour. Publishable means the tenant approved it, it is the agency's own edit, or it is a model's rewrite at `ai_generated` whose T3 QA gate passed; `needs_review` text (below the pass line, a T3 hard code left, a held fallback writer or a policy hold) and QA-escalated text never go public, as AA-side held content needs the owner's audited publish. The agency's own (approved or edited) text wins over newer model text. A tour with no publishable version is not listed: TripPlanner never shows AA's text under an agency's brand. Open for the tech lead (S278 decision list): whether `needs_review` / QA-escalated text may also go public without an agency step, or whether model text should need an explicit agency "show on my site" step; widening or narrowing the rule is a forward CIS migration and a contract minor. AA liveness wins (ADR 0015). CIS reads the versions through a column grant and a status-conditioned policy for `catalog_owner`, with no gate column. TripPlanner lists these tours on `/{slug}/plan` and serves the agency's own tour pages `/{slug}/tours/{tour}` under the agency's bar and brand tokens, with no AA logo, no AA price (b5) and no account link. The demo tenant keeps the AA catalogue and AA's tour pages. AA's own pages keep AA's brand, and no page offers traveller "Sign in" (d11). The map, search and route finder of an agency's planner still read AA's graph views; a per-tenant graph is a later minor.

- **Amendment (S281, AA-1090 R8, tech lead S278 D10 / D13 NEW-D):** custom domains are the first R8 slice. A tenant's
  TripPlanner site can also be served on the agency's own host (for example `trip.<agency domain>`). CIS 428 adds
  `shared.tenant_tripplanner_domain` (one row per host; status pending / validating / attaching / active / removing /
  failed); staff add a host on Tenant 360 and the page shows the agency's two DNS records (a CNAME of the host to the
  TripPlanner agency distribution and the ACM validation CNAME). Agency hosts live on a CloudFront distribution of
  their own (AA-CIS-Infra `tripplanner_agency`, a copy of the public one without its alias), so the public TripPlanner
  host keeps its Terraform distribution and wildcard certificate and never depends on an agency's DNS. The CIS job
  `tripplanner_custom_domain` requests the host's ACM certificate in us-east-1, then keeps one edge certificate on the
  agency distribution that names every attached host, and swaps the aliases and the certificate in one
  UpdateDistribution; with no host left, the distribution is back on its Terraform state. The shared edge certificate
  still ties the agencies to each other's validation records: a host whose record is gone is failed and detached
  (`validation_record_gone`, a staff alert) when a re-issued certificate stays pending past a setting, or by a daily
  renewal check once the certificate expires within a grace setting (an alert first), so one agency never blocks or
  expires the others. CIS 429 appends `custom_domains` (the active hosts) to `catalog.v_tenant_tripplanner_v1`
  (contract `tenant.entitlements.v1` 1.8). TripPlanner resolves a request's Host to the tenant and maps its paths onto
  `/{slug}`; an unknown host is a 404 and the path `/{slug}` keeps working. AA-CIS-Infra routes every alias with a
  per-distribution site header and scopes the three WAF rules the same way, so they cover every agency domain. Limits
  are settings (hosts per tenant, hosts on the edge, validation timeout, poll interval, edge pending window, renewal
  grace days). The edge certificate caps the hosts at ACM's names-per-certificate quota; past it, or when per-agency
  certificate isolation is needed, CloudFront SaaS Manager is the scale trigger, priced first. Cost about 0 USD a month
  (root audit `docs/audits/2026-11-15-S281-tp-custom-domain/`); applied only after the tech lead approves it.

- **Amendment (S303, AA-1372, business owner decision 02/12/2026):** in production each agency reads and approves AI
  content in its own brand before it goes live on its TripPlanner site. CIS 521 narrows the policy behind
  `catalog.v_tenant_tour_v1` (contract [`catalog.tenant_tour.v1.1`](../contracts/catalog.tenant_tour.v1.1.json), same
  columns): AI text (status ai_generated, QA passed) is served only for an agency whose value in force of the CIS
  setting `cis.content.t2_requires_agency_approval` is `false` (bool, scope platform + tenant, default **on**, single
  approval, every change audited, Platform › Settings "Applies to: One tenant"); the agency's approved versions and its
  own edits are always served. Value in force = the tenant's approved value, else the platform's, else the default; a
  missing definition or any other value means approval required (fail closed). The Content studio (AA-Partner My Tours)
  shows each version's site state (live / waiting for my approval / not on my site, computed by CIS with the same rule)
  and lets the owner and editors approve ("Show on my site") or reject it; a viewer gets 403, each decision one audit
  row. Approval adds the agency's step after AA's QA gate, never instead of it: only the agency's own edit, or AI text
  whose T3 QA passed that is not `needs_review` and carries no policy-hold mark, can be approved; a version still being
  written, failed, or held by AA's gate (needs_review, QA escalated or failed, a policy hold such as the elephant-riding
  review) reads "not on my site / not ready" and approve or reject on it answers 409 `version_not_ready`, the same words
  for both so the agency never learns the QA verdict (b4). A decision reaches the public site within TripPlanner's
  catalogue cache lifetime (30 minutes): a decision is not a tour lifecycle event, so it does not purge that cache, and
  the studio and the guides say "within 30 minutes". TripPlanner is unchanged. **S304 note:** the live check found an
  agency tour page opened while the AI text was live still serving it 78+ minutes after approval was switched back on
  (Next keeps a stale cached answer when its background refresh gets a 404, so the 30-minute TTL was no bound). Now a
  decision (approve, reject, edit) and an approved change of the setting send a purge (`catalog.tour.lifecycle.v1`
  minor 1.1 `tenant_text`, same `tripplanner_purge` job, no outbox), TripPlanner drops that agency's cache tag in
  seconds, and it never serves an agency tour answer older than 30 minutes, so "within 30 minutes" is a real worst
  case. `shared.tenants.skip_hitl` stays unread (its removal is a
  separate destructive cleanup). Existing agencies: the platform default is on for every agency from the apply; on Dev
  the existing in-service demo agencies with a TripPlanner subscription get a tenant value `false` through the audited
  registry right after the apply (so their demo sites keep their tours), except the E2E test agency, which keeps the
  default for the proof; production has no agency yet, so every production agency starts with approval on. 521 refuses
  to apply if any agency-approved or agency-edited row would leave the view, and logs per-tenant before / after counts
  without tenant ids.

- **Amendment (S327, AA-1486): the hosted tour page shows the agency's own text.** The page `/trip/<tour>` on the
  agencies' client host carries an agency's "Book now" form when the link names that form (`?f=<form key>`), but it
  showed AA's name and AA's text above it. The page now follows the rule of the agency's planner:
  - A link with the form key of an agency that has a publishable text of the tour shows the agency's name, title, text
    and search fields, with `noindex, follow`. Publishable means what it means for `catalog.v_tenant_tour_v1` (S278 and
    S303 amendments); a TripPlanner subscription is not needed, because this page is not the planner.
  - Any other link (no form key, an unknown or disabled one, or an agency without a publishable text) shows AA's page
    under AA's name. **AA's text never appears under the agency's name**, and a fault shows AA's page.
  - AA liveness still decides first (ADR 0015). A redirect to the tour's current address keeps the form key.
  - The CRM resolves the agency from the form key on its server and reads the text over `catalog.http.v1` 1.8
    (`getTenantTourText`, scope `cis.catalog/read`). The view stays SELECT to `tripplanner` only, a browser never sends
    or receives a tenant id, and a form key opens only its own agency's text.
  - The page is not retired: agencies' Book now links and campaign mails depend on it.

**d11 Travellers are guests; leads go to the tenant (TL-11).**

- A traveller is a guest (cookie) and gives an e-mail when they submit. They return through the CRM client-portal link.
- Leads travel on the new `lead.submitted.v1` into CRM intake. A tenant without the CRM gets a signed webhook or an e-mail.
- `inquiry.submitted` and `bk_inquiry_pull` run in parallel for one release, then stop. The EXTERNAL clients `tripplanner` and `booking-customer` are frozen.
- **Amendment (S265 review of AA-1038, recorded S270):** R0 (AA-1034: Booking #171 turned the B2C intake off, TripPlanner #218 answers the send-to-advisor route with 410 `b2b_only` before any SQL) superseded the "run in parallel for one release" step above. TripPlanner writes no new `inquiry.submitted` rows and emits `lead.submitted.v1` only, once that slice ships. Re-emitting `inquiry.submitted` with no consumer would only park outbox rows.
- **Amendment (S272, AA-1038 slice 3):** `lead.submitted.v1` is an HTTP contract ([`lead.submitted.v1.openapi.yaml`](../contracts/lead.submitted.v1.openapi.yaml)) because the CRM holds no grant on another schema (ADR 0008a): TripPlanner stores the lead in its outbox (tp-026, event `lead.submitted`) and the CRM job `crm_tp_lead_pull` pulls its own agency's leads from TripPlanner's `/trip/m2m/v1` with an M2M token (scope `tripplanner.leads/deliver`) and acknowledges each one; the ack redacts the payload. A tenant without `crm.core` gets the same JSON on a signed webhook (`X-AA-Signature`, key per tenant held by TripPlanner) or an e-mail, per its site settings (CIS 390, `catalog.v_tenant_tripplanner_v1` `lead_channel`); no route = the request is refused and nothing is stored. An undelivered lead is redacted after 7 days. The AA demo tenant keeps its demo notice. The tenant's AI budget (`ai.budget_usd_monthly`, b19) caps TripPlanner's AI stages per tenant through `catalog.v_tenant_ai_budget_v1` (CIS 390), failing closed for a tenant without a readable budget; TripPlanner's ledger rows carry the tenant.

**d12 Region field and PII class (TL-12).**

- `data_region` exists from R1.
- Each gateway stage declares a `pii_class`: PII routes to `us`, and content may route to `global`.
- An EU cell is built only on a trigger: (a) a signed contract requires EU hosting; (b) about 3–5 paying EU tenants bring about 3× the cell's cost; or (c) a legal shock in which SCCs plus the transfer impact assessment (TIA) no longer hold.
- No "AI processed in the EU" claim is made while Bedrock LLMs are blocked.

**d13 AA Admin information architecture (TL-13).** The admin nav becomes Home, Tenants, AA Catalogue, Tenant QA, AI & spend, Writing Lab and Platform. Writing Lab only regroups the UI over the existing tables. The S262 TL-11 freeze on learning logic stays, and is lifted per stage later. Old URLs redirect.

**d14 Repos and records (TL-14).** The six repos stay, with no monorepo and no fifth app. This ADR plus pointer lines in the amended ADRs record the change. Each repo rewrites its `CONTEXT.md` in R0 or R1.

**d15 Order (TL-15).**

Sizes after the four other choices: R3 6–7 sessions of work (merge and key removal 3, studio i18n 2–3, the rest of the old portal-shell scope about 1), R4 3–4, R5 4–6 (the ECS move included). R0–R8 total about 32–39 sessions, up from 25–30; the prod plan (8–10 sessions) is counted separately.

| Slot | Work |
|---|---|
| S265 | R0; close the gateway items In Review; AA-820 |
| S266–S268 | R1 (AA-1028 moved up) |
| S268–S272 | R3: merge and key removal S268–S270; studio i18n on a parallel lane S269–S272 (+AA-1007, AA-1008) |
| S269–S271 | R2 with the Booking `finance` role (parallel lane); AA-969 |
| ~S272 | **Pilot milestone 1:** Content + CRM, after R1, the R3 merge, R2 and AA-969 |
| S271–S274 | R4 (+AA-1029, AA-1030) |
| S272–S277 | R5 |
| ~S277 | **Pilot milestone 2:** TripPlanner, after R5 |
| S277–S280 | R7 |
| Parallel lane | R6 (with the d20 e-mail); d19 before 02/12/2026; P0 of the prod plan |

- **Paused:** AA-960, 963, 968, 970, 980; AA-1003, which is re-scoped.
- **AA-965** waits for b6.
- **Kept:** AA-969, AA-1024…1027, AA-820, AA-896, AA-873.

**d16 Pilot on Dev with real data (TL-16, chosen over `content_dev_crm_prod`).**

- The first pilot runs on Dev and covers Content, CRM and TripPlanner as one end-to-end trial with real agency and traveller data. This amends ADR 0018 d2 and data standard C7.1a as a **time-boxed exception**:
  - **One tenant only**, with `kind='agency'` and a pilot marker (feature key or column, settled in the R1 migration).
  - **At most 8 weeks, or until `aa-prod` exists**, whichever comes first.
  - The pilot letter says "test environment, no SLA" and comes with a DPA. The business owner settles the wording.
- **Before any real PII** (all zero cost):
  1. AA-969 (CRM security review) is done.
  2. A hook blocks agents and DB Migrate `run-script` from reading the pilot tenant's PII rows; scripts print counts only, because the Infra repo's CI logs are public.
  3. Every clean-up, E2E and wave job skips the pilot tenant.
  4. A nightly per-tenant export of the pilot tenant through `crm.export_job`, so one tenant can be restored on its own.
  5. Traveller PII stays in the CRM vault under RLS; destructive work follows DRY RUN; RDS automated backups stay on.
- **Caveat:** PITR restores the whole database of all four apps, never one tenant. No instance-wide PITR runs without telling the pilot agency first; per-tenant recovery uses the nightly export.
- **Optional, paid:** raising RDS backup retention from 7 to 14 days needs its own yes. Cost: estimated under 1 USD a month; measured about 3.9 USD a month for the 7 extra days, with charged backup at 4–12 USD a month in November 2026 (correction S300, from the S299 acc2 cost history, section 4.3).
- **Two milestones** (d15): Content + CRM at about S272, after R1, R3, R2 and AA-969; TripPlanner at about S277, after R5.
- **Exit:** the six-phase prod plan (P0–P6, about 8–10 sessions) in `clarifications.md` section 5. P0 (module split with `moved` blocks, 0 USD) runs early on a parallel lane; P2–P6 start when the business owner sets the go-live date (b18), before the first paying tenant.

**d17 "Book with AA" for Content-only tenants (TL-17).**

- A tour page in Content gets a quote/hold form. It calls `booking.b2b.v1` through the AA-Partner API under the tenant's identity, and the request lands in Booking's Agency desk.
- A "Bookings with AA" page shows status and settlement invoices.
- E-mail to the agency desk is the fallback.
- A public B2B API opens only when a tenant asks for it.

**d18 Anthropic switched on stage by stage (TL-18).** The ADR 0009 route order stays. The Anthropic key goes live in this order:

1. `s1_generate` and `place_card` (AA content).
2. The tenant writing stages, after AA-820 (b20).
3. `tp_compose`, after the per-tenant AI cap.
4. `crm_draft_reply` last, on geo `us`.

Each step goes shadow → 3 tours → at most about 50 tours, and reports cost per tour. The judge keeps the OpenAI API as its warm path, in a family different from the writer's.

**d19 AI notice (TL-19).**

- One AI-notice component in the kit, used by TripPlanner chat and narration, the CRM AI draft and the "AI-assisted" label in Content.
- `ai_generated`, model and date metadata go on CIS exports, `/v1/*` and published WordPress pages.
- Done before 02/12/2026. That date for EU AI Act Art. 50(2) comes from secondary sources and has not been checked against the official text.

**d20 Retired tours fan out (TL-20).** CIS emits `catalog.tour_liveness_changed` (append-only). Each consumer then:

| Consumer | Behaviour |
|---|---|
| TripPlanner | Hides the tour at once |
| Pending publish items | Cancelled |
| WordPress | Tenant notice plus a flag; the page stays online unless the agency moves it to draft (one click) or turned automatic drafts on (amended S276, below; was: draft after the notice period, default 7 days, b7) |
| Facebook | Notice plus a flag; nothing is deleted |
| CRM | The line is marked and the agent gets a task |
| Booking | New holds are blocked; confirmed bookings stay |

Flags show only in Tenant QA › Compliance.

Tenants are told on two channels:

- **In the portal:** already built (`tour.discontinued` in `shared.notifications`, the bell).
- **E-mail through SES (R6):** sent at once when a `retired` tour still has live pages or posts for the tenant; otherwise folded into a daily digest. Recipients are the owner and the content members. The mail names the tour, the stop date, what the system already did, when the WordPress page goes to draft, which Facebook posts to edit, and a replacement tour if any. A `restored` tour gets a "back on sale" mail; a `paused` tour gets no mail. Wording is content-style, never "flag" or "QA".

- **Amendment (S289, AA-1152; S285 decision B2 option C, tech lead): b5 means "only the agency's own price, never
  AA's".** An agency's TripPlanner pages (`/{slug}/plan`, `/{slug}/tours/{tour}`, the day cards) may show "from X per
  person" for the AA tours and AA add-ons it sells: X = AA's B2B price for that agency x (1 + the agency's own markup for
  that product type), or AA's RRP when it set none, rounded up to the agency's rounding step of its currency (CRM
  Settings; platform default USD 1, VND 10,000). The CRM computes X (one function with every price it suggests in a
  proposal) and publishes the list to TripPlanner (`tripplanner.agency_prices.v1`); TripPlanner never sees AA's B2B
  price, the markup or a supplier. A switch in the agency's CRM Settings ("Show prices on my planner", default on) hides
  every price at once (no cached page carries the price). A price is never out of date: TripPlanner hides a list older
  than its setting `tripplanner.prices.agency_stale_hours` (CIS 476, default 6 hours), and the CRM hides the list of an
  agency it no longer serves or that AA stopped selling to. The page says the price is indicative and the agency's
  quote is final. AA's own pages and the AA demo tenant show no agency price.
- **Amendment (S276, 10/11/2026, tech lead decision; AA-1039 follow-up): notice only by default.** Adventure Asia does not change an agency's WordPress site when it retires a tour, unless the agency asked for it.
  - **Default:** every live post about the retired tour, WordPress and Facebook alike, gets a `notice_only` flag (no draft date). The agency gets the bell and the e-mail, which list each page and say what it can do: rewrite it around another AA tour, move it to draft with one click, or keep it. Neither ever says AA will change the site.
  - **One click:** the Content studio (AA-Partner CRM web, Publish, beside "Put back online") and the bell offer **Move to draft** on each listed WordPress page. CIS `POST /v1/publish-log/{publish_id}/move-to-draft` moves exactly that page to draft through the same path as the old automatic draft. It accepts only the tenant's own published page with an open `tour_retired` flag (404 otherwise), is idempotent (a repeat click answers "already a draft") and writes the audit row `content_piece.moved_to_draft`. A page drafted this way is put back with "Put back online" after a restore, like an automatic draft (S275 option A).
  - **Opt-in:** Content studio Settings has "Automatically move posts about a discontinued tour to draft after N days", off by default, N from 1 to 30 (default 7), owner only. It is stored in `acp_shared.tour_retirement_policy.auto_draft` (CIS 395, agency rows only: the platform row can never opt every agency in). Only an opted-in agency gets `draft_after_notice` with `draft_due_at` = event + N days. The draft job re-reads the setting, so turning it off also cancels drafts already scheduled. Facebook is never changed.
  - **Existing data:** open `draft_after_notice` flags written before this change are left as they are; the S276 rollout reports their count.

**d21 Content gate without an LLM (TL-21).** When a piece is created and again before it is published:

- Every piece must link to at least one AA subject: a live tour, an AA atom or place, or brand content with no sales CTA.
- Sales links and CTAs may point only to AA tour pages or the tenant's TripPlanner site.
- A piece that fails is held in Tenant QA › Compliance, and the tenant sees a content-style reason.

**d22 Localisation (TL-22).** One message catalogue in the kit, with English and Vietnamese by default. The Content studio has no i18n today, so extracting its strings into the catalogue (2–3 sessions) moves into R3, together with the d6 merge. Opening the kit beyond `en`/`vi` and adding languages come in R8, after R5; machine translation tokens need their own yes. `shared.tenants.time_zone` (IANA) plus a per-user zone, with storage in UTC. A per-tenant `display_currency` for display; AA invoices stay in USD unless the contract says otherwise.

**d23 TripPlanner frontend moves to ECS (TL-23, chosen over `pro_now`).**

- The Next.js frontend becomes a Fargate ARM service (0.5 vCPU / 1 GB) in the existing cluster, behind the shared ALB, following the `aa-crm-<env>-portal` pattern. The `browse` and `assembly` Lambdas stay.
- A **new CloudFront distribution** reuses the existing VPC origin and wildcard certificate.
- A **CLOUDFRONT-scope web ACL** replaces Vercel BotID: a per-IP rate rule plus a Challenge rule on `/api/browse/search` and `/api/trip/narrate`. Today's web ACLs (`identity.tf`, `modules/waf`) are all `REGIONAL`, so this is a new resource.
- `vercel-cdn-cache-control` headers change to `s-maxage`; `/photo-cdn` becomes a CloudFront behavior.
- Per-PR Vercel previews are replaced by visual tests against `next start` in CI (R7).
- Dev runs on Spot; on-demand from the first paying tenant. A tenant never uses a surface on Vercel Hobby.
- Work: about 1–2 extra sessions in R5.
- **Two separate yeses before the Terraform apply:** Fargate (8.3–16.6 USD a month) and the WAF (about 7.4 USD a month at pilot volume). Cost basis in [Consequences](#consequences).
- **All agency-facing and staff frontends leave Vercel, Dev first (settled by the tech lead the same day, S265).**
  On Dev, one task per service and no second task: the two staff apps (CIS admin, Booking admin) run **together in
  one Fargate task** (two containers in one task definition, 0.5 vCPU / 1 GB, Spot) behind the shared ALB with an
  existing REGIONAL web ACL and no CDN, about 5 USD a month; TripPlanner runs as **one Spot task** of its own (about
  5 USD) with CloudFront (about 1 USD at Dev traffic) and the CLOUDFRONT-scope WAF (web ACL, 2 rules and requests,
  about 7.4 USD); ECR images and CloudWatch Logs about 1–2 USD. Dev total about 20–22 USD a month (AWS price list,
  03/11/2026).
  Run on Dev and watch cost, memory and latency before deciding production.
  **Production sizing (task count, on-demand vs Spot, high availability) is decided later**, with the `aa-prod`
  set-up; the earlier estimate (about 75–80 USD a month at pilot, 105–140 USD at growth, against 20 USD for one
  Vercel Pro seat) is a planning figure only. **OpenNext on Lambda behind a CloudFront flat-rate plan** (Free 0 USD /
  Pro 15 USD a month with WAF included; VPC origins only from the 200 USD Business plan) is recorded as a cheaper
  option, not used now: the adapter is community-maintained, so it is tried only in a $0 Dev spike if CloudFront and
  WAF cost grows.
- **Amendment (S271, AA-911 review):** the two staff apps run as **one Fargate Spot service each**
  (`aa-cis-<env>-admin`, `aa-booking-<env>-admin`, 0.25 vCPU / 0.5 GB per task), not two containers in one task.
  Each app keeps its own task definition family and execution role, and each app's deploy role may register and pass
  only its own, so the per-app secret isolation of AA-873 holds. Same cost: Fargate bills per vCPU and per GB, so two
  0.25 / 0.5 tasks cost what one 0.5 / 1 task does (about 4.9 USD a month on Spot). One crash or deploy no longer
  restarts both apps. Unchanged: the shared ALB with its REGIONAL web ACL and no CDN. The ALB serves the staff hosts
  with a wildcard `*.<zone>` certificate, because a certificate that names a host still CNAMEd to Vercel fails the
  CAA check. The staff hosts get their own WAF rate rule (`StaffWebRateLimit`) instead of the API-sized one, and the
  geo rule applies to them like any viewer. AA-CIS-Infra `modules/environment/staff_web.tf`, root runbook
  [staff-web-ecs-cutover](../ops/runbooks/staff-web-ecs-cutover.md).

### Business decisions taken by the tech lead on the decision page (S265); the business owner may revisit

| # | Choice (starting values are policy data, changeable without code) |
|---|---|
| b1 | Approve the commitment wording now ("AA sells only to partner agencies; never directly to travellers; never uses agency customer data for marketing"); counsel reviews it with the contract set |
| b2 | Content tiers 299 / 799 / 1,499 USD a month. Enterprise is "contact sales": contract price no lower than Business, a named owner, a higher SLA and paid EU hosting as an option. Reviewed after 3 agencies. 14-day trial |
| b3 | CRM priced per seat, below the main competitor (for example 25–35 USD per user a month) |
| b4 | TripPlanner sold as a subscription per site: base tier = hosted page plus launcher; higher tier = custom domain plus API |
| b5 | The agency is merchant of record; AA invoices the agency at the B2B price |
| b6 | The CRM may add non-AA ancillaries only (flights, insurance, visa, transfers, fees); tours must be AA's |
| b7 | Resale clause: warn, then suspend if not fixed within a 7-day notice period (adjustable at prod) |
| b8 | "Powered by AA" is optional and off by default |
| b9 | Agency = controller, AA = processor; a joint-controller clause covers the embedded collection; agencies show their own cookie notice |
| b10 | Confirm the contracting legal entity and take counsel advice (Vietnamese licence, EU representative) before Vietnamese agencies store customer data or before the first EU agency |
| b11 | Sell worldwide from US hosting with SCCs plus a TIA; EU hosting only when a contract requires it, at a price; mainland China gets Content only |
| b12 | The agency stays the organiser; AA provides a tour and supplier information pack |
| b13 | Every agency has a named owner; high-touch care for Business and Enterprise; a shared queue for the rest as volume grows |
| b14 | No Stripe Billing now; invoices issued by hand (d9); asked again when monthly volume exceeds manual capacity |
| b15 | One net price per tour per season; three agency tiers with percentage discounts set per contract (0 / 3 / 6 % to start); suggested retail price (RRP) = net + 25 % |
| b16 | New agencies pay a 30 % deposit at confirmation and the balance 30 days before departure (in full if booked late). Credit only after about 6 months of good payment, with a contract limit. USD |
| b17 | Note to the accountant now; contracts say "prices exclude tax"; two invoice kinds (software fee, tour settlement); design the invoice template now |
| b18 | Go-live date set when a pilot agency agrees to use the CRM with real customers. 99.5 % uptime for Business and Enterprise; support reply in 1 business day (4 hours for higher tiers). No SOC 2 or ISO until a large or EU agency asks. Penetration test before go-live (superseded by S286 D5, 20/11/2026: no external penetration test; self-assessments instead, see DPA Annex 2 M-28. Reconsidered when a large or EU agency asks, or before production go-live) |
| b19 | Anthropic account in the AA company's name; cap of 150 USD a month; AI included per plan: Starter 15, Growth 40, Business 80 USD, Enterprise per contract; a soft stop above that, with no overage billing yet |
| b20 | Approve the AI-terms draft (AA-820) now; counsel reviews it before the first paying agency |
| b21 | Light business checks: business registration, a travel licence where the agency's country requires one, a manual check of free public sanctions lists. The agency's owner at AA approves; the business owner approves exceptions |

**Note (S301, 2026-12-02): interim defaults.** b1, b8, b9, b11, b12, b15, b16, b17, b19 and b20, with the price list of
the S282 amendment below and the booking terms that run in Booking, are recorded as **interim defaults** in the
[legal register](../legal/register.md) section (c): what the system runs today, not yet confirmed by the business owner,
who can change any of them on the decision page. They are reviewed with the business owner before the go-live or the
first paying agency (ops calendar OC-103, go-live gate GL-23).

**Amendment (S282, 16/11/2026, tech lead decision, AA-1116): option B price list, every value data.** The tech lead
chose option B of the S282 pricing proposal and ruled that every price, threshold, limit and policy value is data an
administrator edits in the CIS admin, never a code literal. It replaces the starting values of b2, b3, b4, b18 and b19
above; the rows stay as the S265 record.

- **Prices (Tenants › Plans & add-ons, versioned and audited):** Content Starter 149, Growth 349, Business 699 USD a
  month; Enterprise by contract with a floor of 699 USD (`price_floor_usd_monthly`); CRM Core 19 and Pro 29 USD per seat
  a month with a minimum of 3 seats billed (`seats_min`; a smaller request is raised to 3); TripPlanner is sold only as
  two plans, Hosted 49 and Pro 99 USD a month per site. Each plan also carries a VND list price (reviewed quarterly
  against the reference rate) and, for Content, the overage rates.
- **No retail add-ons:** nothing is sold à la carte. There is no custom-domain add-on: the custom domain is a Pro
  feature only (TripPlanner Pro; CRM Pro as before). There is no AI pack: an agency that needs more AI gets a
  per-tenant override of its AI budget on Tenant 360. CRM and TripPlanner stay products an agency adds to its Content
  subscription.
- **Not sold, off the roadmap:** the TripPlanner embed, an open TripPlanner API and an AA sub-domain per agency.
  TripPlanner Pro no longer carries `tp.embed` or `tp.api` (plan version 2 on the Plans page); an agency's site lives at
  its `/{slug}` path or on its own custom domain (Pro).
- **AI included (b19):** Starter 15, Growth 40, Business 80 USD a month; TripPlanner Hosted adds 10 and Pro 25
  (`ai.budget_addon_usd_monthly`, part of the plans). Alerts at 80 % and a hard stop at 100 % by default.
- **Trials:** 14 days for a new account and for every CRM or TripPlanner product attached later or approved from a
  request, once per tenant and product; a trialing subscription gets 50 % of its own AI part. Pilots are free until
  go-live (no end date needed).
- **Commercial terms:** annual = 10 of 12 months; founding agencies 30 % for 12 months, at most 10 agencies, on Growth,
  Business and every CRM and TripPlanner plan (Starter excluded); combo 10 % when an agency holds Content, CRM and
  TripPlanner; founding and combo never stack (the larger applies); reference rate 26,000 VND per USD; launch prices
  reviewed after 12 months and locked for 12 months for an agency that signs up. An agreed or locked price is per billed
  unit, like the list price it replaces (per seat on a per-seat plan, so a seat added during the lock is billed at the
  locked seat price).
- **Where each value lives:** the prices on Plans & add-ons (CIS `shared.plan`, `shared.plan_feature`); the trial,
  pilot, AI threshold and commercial values on Platform › Settings (`cis.billing.*`, `cis.tenant.pilot_max_weeks`,
  maker-checker); per agency on Tenant 360 (billing currency, bill-to, founding offer dates, billed monthly or yearly,
  an agreed or locked price, an AI budget override). CIS migrations 435-439; contract `tenant.entitlements.v1` 1.9.
  Booking invoices from the same data (its AA-1116 lane); `shared.membership_plans` is no longer read for prices.
- **Decisions of the S282 open questions:** seats raised to the minimum; one trial per tenant and product; the trial
  share applies to a subscription's own AI part, never to an override; an AI budget row with no amount follows the
  plan; discounts do not stack; Booking flags annual and discounted subscriptions for a manual invoice for now; a pilot
  may have no end date; the TripPlanner chat cap follows the plan's AI increment; an "AI session" is a TripPlanner
  session with at least one AI call in a UTC month; Enterprise and internal quotas with no number mean no quota; price
  edits stay single-admin until the first paying agency; existing Dev subscriptions get no price lock backfill.

**Note (S303, 2026-12-03, business owner decision of 2026-12-02; AA-1370): launch pricing, plan fees at zero.** AA
applies no plan price list at launch: every agency that is not internal uses the products free, so that real usage
data can be collected, and the S282 list above stays as a reference price. The prices themselves do not change. It is a
CIS Platform › Settings value, `cis.billing.plan_fees_mode` (`charge` | `reference_only`, default `reference_only`,
maker-checker, audited; CIS migration 520, contract `tenant.entitlements.v1` 1.13): under `reference_only`
`catalog.v_tenant_billing_v1.bill_free` is true for every non-internal tenant (with `bill_free_reason` `launch`; a free
pilot stays `pilot`), the CIS quote totals 0 with the list lines kept, the Booking monthly software draft is 0.00 with
the list price in each line ("launch, free"), an ended trial becomes active instead of past_due, and the billing tick
never suspends for a zero total. The AI budget per plan (b19), the trial share and the per-tenant overrides are
unchanged. The Content studio Billing card and the commercial site label the list as reference prices, free at launch.
Switching the setting back to `charge` restores the S282 billing at the next run, with no code change.

**Note (S323, 2026-12-26, business owner answer #11 of 2026-12-02; AA-1371): the CRM is priced per user from one
user.** It replaces the "minimum of 3 seats billed" of the S282 list above. CRM Core stays 19 and CRM Pro 29 USD per
user a month; `seats_min` is 1 and `seats_included` empty on both plans (version 3, Plans & add-ons, data, no code
change): every seat is billed at the one seat price, so an agency with one or two
people is quoted for one or two.

- **A billable user** is every person who holds a seat: an active member of any role (owner, agent, assistant) and an
  invitation that is still open. An expired, revoked or disabled one frees the seat. This is the count the CRM Team page
  already enforces, so the quote, the invoice draft and the limit an agency sees are the same number.
- **Billed on the seats of the subscription**, not on daily use: no proration and no billing from measured CRM usage.
- Launch pricing (S303) is unchanged: plan fees stay free at launch, this sets the reference price.

**Amendment (S285, 19/11/2026, business rule and tech lead decisions B5, B6, B9, B10, B11, T19; AA-1144): b6 is
narrowed. All product data is Adventure Asia's and its suppliers'; agencies only use the apps.** It replaces b6 above;
the row stays as the S265 record.

- **Catalogue types are AA-only.** A hotel (extra nights included), a transfer or vehicle (in the tour and airport
  transfers alike, B9), a guide, a ticket or entrance, a meal or restaurant, an activity and a DMC are Adventure Asia
  products. The CRM refuses an agency's own supplier, catalogue service, booking line or proposal item of those types
  (4xx with a plain reason), and "other" is no way round it: it stays a supplier category (the agency's fee, a
  consolidator), never an item type. A lodging, activity, transport, meal or guide block of the proposal builder takes
  AA items only; the agency's own items sit on an "Other" block.
- **The agency's own items are a closed list** (B10): flight, visa, travel insurance and the agency's own service fee.
  They are typed by hand, with no external integration (no GDS, airline, visa or insurer API), and are never sent to
  AA. The agency is responsible for them towards its client (b5, b12); the partner terms say the agency is allowed to
  sell insurance in its own country (the CRM does not check that licence).
- **Extra hotel nights** (B11): the agency asks AA from the CRM ("Ask AA for extra nights": place, before or after the
  tour, check-in day, nights, rooms and party); AA quotes the nights from an AA supplier hotel and the agency adds the AA
  item. AA ground operations see the open requests on the CRM staff console.
- **Facts Entries** (B6): an agency's own facts are its prices (its markup) and its sale terms only; every product fact
  (season, itinerary, visa and entry, transfer time) comes from AA. The agency changes presentation (voice, logo, its
  contact details), never tour facts.
- **Older data** (T19): no hard delete. CRM migration crm-080 counts first, re-types the agency's own suppliers of a
  blocked type to "other", moves the ones nothing references (and the agency's transfer catalogue services) to the
  CRM trash, keeps the referenced ones readable, then narrows the CHECK constraints.
- **Next slice** (T18, not part of this amendment's first delivery): an accepted proposal writes its agency items as
  agency lines; attachments and due dates on a line; the client invoice groups "Tour (Adventure Asia)" and "Services
  provided by <agency>" with a disclaimer, visa fees and insurance always on their own lines.

**Amendment (S299, 30/11/2026, S295 pricing decision D2, approved S295; AA-1189 slice D2): b15 is extended with a
per-agency assortment.** Adventure Asia chooses which tours each agency sees and sells. b15's price model (one net per
tour per season, tier discounts, RRP) is unchanged; the row stays as the S265 record.

- **Default every tour.** Per agency, AA may allow or deny a **country** (the tour's catalogue country, ISO-2) or a
  **tour**, and may switch the agency to an **allow-list** (only allowed countries and tours). Order: a tour rule beats
  a country rule, a country rule beats the mode. No rule means every tour, as before. A tour whose catalogue country
  is unknown is not offered while any country is denied (fail closed).
- **One owner, one rule.** The assortment is AA-Booking data with the agency's other commercial terms (tier, rate cards,
  tariff): `booking.partner_assortment_rules` (bk-079, append-only). Each change needs a second person through the
  partner price maker-checker (`booking.partner_price_approvals`); the business owner may approve her own change while
  the D4 switches are on, flagged for the monthly review (as for tier discounts and rate cards). Every change is audited.
- **Enforced on every surface an agency sees.** Booking: the products list, the agency tariff (and the staff copy of
  it), price parity, departures, quotes, holds and confirms (409 `not_offered`), contract booking.b2b.v1 1.13 with
  `GET /assortment`. CIS: the Content studio pool, "In my catalog" and adding a tour (409 `tour_not_offered`) read the
  same rules from the contract view `booking.v_tenant_assortment_v1` (contract
  [`booking.assortment.v1`](../contracts/booking.assortment.v1.md), SELECT to `cis_app`). AA-Partner: the CRM's
  catalogue search filters its platform cache with `GET /assortment`; its product look-up, AA prices page, quotes and
  holds already go through Booking. No app writes another app's rows. The B2B desk (AA's own sale on the agency's
  behalf) may book outside the assortment; the booking is flagged `off_assortment` in the audit log. CIS also refuses
  new work on such a tour (retry, writing, angles, publishing) and alerts when it cannot read the view after bk-079.
- **Staff surface.** Booking admin, Pricing → Agency tiers → the agency's **Commercial** panel: tier, rate cards, the
  assortment rules with Approve, and a preview of what the agency sees (offered N of M catalogue tours, the tours left
  out and why, its tariff rows). CIS Tenant 360 › Billing links to it ("Commercial terms").
- **Not covered (later):** a product-type scope, dated rules (a rule is in force from its approval), the AA add-ons
  list (`GET /add-ons` stays unfiltered; supply lines `rt:` / `sv:` stay quotable on their own), the agency's own
  versions already written in the Content studio (kept, hidden from "In my catalog") and an agency's TripPlanner site
  (`catalog.v_tenant_tour_v1`).

**Amendment (S288, 23/11/2026, tech lead decision Q6 of S285; AA-1157): d5 also covers "view as a lower staff role".**
d5 stays for the tenant view; this adds a second, staff-internal kind with the same guarantees.

- **Who.** Only an owner may start one: the CIS `is_owner` marker. In CIS the owner must also hold the built-in admin role
  on a company (Cognito) sign-in (the `OWNER_PERMS` rule of `staff.write`); a custom role never qualifies, even one
  that holds `staff.read`, and the API and the admin web check the same rule; in Booking the marker is read through
  `shared.v_staff_booking_grant`. The business-owner marker alone does not qualify.
- **Downward only (Q6).** The target role's read rights must be a subset of the viewer's: in CIS its read surface (the
  GET routes of the route policy it passes, the unlisted content reads, the read capabilities a handler checks); in
  Booking the permissions its GET routes check plus every `*.read`. Writes do not count: a view never writes.
- **Read-only, before any route.** Every request other than GET / HEAD / OPTIONS in a view is refused 403
  `view_as_read_only`. In the browser flow the staff BFF of each app refuses it first and never forwards it; its
  trace is one structured log line in that web app's container log (`staff_view_as_write_refused` in CIS,
  `booking_view_as_write_refused` in Booking: session, viewer, method, path), not an audit-table row. A write that
  reaches an API with the view credential anyway is refused there before route code runs (CIS: a middleware inside the
  staff audit, so it leaves a `staff.request` 403 row with `details.view_as`; Booking: in `current_staff`, before any
  database access, with the same log line). During a view the effective rights are target ∩ viewer and the owner
  markers read false. A short database error while re-checking the target role answers 503 and does not end the view.
- **Logged.** The start row holds the viewer, the target role, the target role's full capability list and the time;
  the end row is logged too: on Back, a new start, sign-out, staff disable, lost rights, and for a view left to time
  out on the owner's next view-as read (the banner checks at 0 minutes) or sign-out, as `expired`. Reads are not
  logged one by one. CIS: `shared.staff_view_as_session` (CIS 470: `tenant_id` NULL, `view_role`) and
  `acp_shared.audit_log` (`staff.view_as_started` / `staff.view_as_ended`). Booking: `booking.audit_logs` rows of
  entity `staff_view_as`, no new table.
- **At most 60 minutes, a banner and a Back button; the sign-in is untouched.** Back ends the view; the Cognito session
  and its cookies never change.
- **Booking credential (deviation from "a signed cookie").** Booking has no signing secret, so its cookie holds an
  opaque session id (uuid4) checked on every request against its start / end rows and bound to the viewer: revocable
  at once, no secret, no Infra change; it can only narrow rights. CIS signs its token (HS256, its own audience). A
  signed Booking token would need a new secret (Infra PR) and is not needed for integrity.
- **Data scope.** Data limited to assignments (a customer_success or support book) follows the owner's own
  assignments during the view, so it may be empty.

## ADRs amended

Each one carries an "Amended by ADR 0019 (S265)" pointer in its header.

- **0001:** d5 (drafts open a Booking trip case) and d6 (`inquiry.submitted` to Booking) are superseded by d10/d11 and `lead.submitted.v1`. The end customer lives only in `crm.traveler`.
- **0004:** O6 (guest inquiry → Booking case) and O8 (TripPlanner as the customer front door; Booking customer app) are superseded. Booking is the B2B back office.
- **0005:** the B2C channels and margins (d4) are retired. "From" (d6) = RRP per b15, kept as policy data in `booking.pricing_rules`.
- **0005a:** "no subscription line, CRM free at launch" is superseded. Tenants pay subscriptions; CRM and TripPlanner are paid add-ons (b2–b4); settlement is invoiced from Booking (d9).
- **0006:** the EXTERNAL traveller clients `tripplanner` and `booking-customer` are frozen (d11). Phase 4 traveller accounts are re-scoped to "access through a CRM link" (AA-1005).
- **0010:** d5 is narrowed (agency suppliers for ancillaries only, b6; S285: flight, visa, travel insurance and the agency fee only). d6 ends with one app (d6 here).
- **0010a:** d1 and d6 are superseded (one app, one session, no studio service); d5's clean-up is brought forward (d6). d2 and d3 stay. d4 is delivered through the role-map invitation (d7).
- **0016:** adds a runtime per-tenant brand-token layer, the AI-notice component and the message catalogue, built once in the CIS canonical core and synced. Four kit consumers after the merge, not five.
- **0018:** d7 ("residency settled: US") becomes "US by default, EU cell on triggers" (d12); this is decided before `aa-prod` is created. d2's "test data only on Dev" gets the pilot exception (d16). The TripPlanner ECS service lives in `aa-nonprod` (no new account).

## Consequences

- (+) One master record per agency and one action to create one. Pricing and packaging change without code (feature keys).
- (+) AA holds no end-customer identity of its own. Every app is processor-only for travellers.
- (+) No new paid service in R0–R7 except these, each with its own yes:
  - d23: Fargate for TripPlanner and a CLOUDFRONT-scope WAF web ACL (new; today's web ACLs are `REGIONAL`).
  - d20: SES send volume. SES is already in use on the account, so only sending is added: 0.10 USD per 1,000 mails (<https://aws.amazon.com/ses/pricing/>, accessed 03/11/2026), cents a month at pilot volume.
  - d16 (optional): 14-day RDS backup retention. Free backup storage equals the total provisioned DB storage in the region (<https://aws.amazon.com/rds/faqs/>); beyond that 0.095 USD per GB-month in us-west-1 (AWS Price List API, accessed 03/11/2026). Estimated under 1 USD a month; the estimate was wrong. Measured: about 3.9 USD a month for the 7 extra days (about 41 GB), charged backup in total 4–12 USD a month in November 2026 (correction S300, from the S299 acc2 cost history, section 4.3).
- (+) The merge removes one Fargate service. `aa-crm-dev-portal` already runs on `FARGATE_SPOT` (`crm_portal.tf`), so the saving today is about 2.2–2.5 USD a month. The 8.3 USD on-demand figure applies only if the service would otherwise have moved to on-demand (prod).
- (−) d9 puts platform (SaaS) revenue in the DMC back office. Accounting keeps the two invoice kinds and their number series apart, and CIS must read a Booking view for paid-through.
- (−) d16 puts real PII on the shared Dev environment, with no SLA and only database-wide PITR (per-tenant recovery relies on the nightly export). The risk is accepted for one pilot tenant for at most 8 weeks, and the `aa-prod` plan is the exit.
- (−) d6 makes R3 bigger (two apps merged, all tenant key code removed, studio i18n added: 6–7 sessions of work). Agency machine access to `/v1/*` stops until R8.
- (−) d23 cost and work. Fargate ARM in us-west-1 costs 0.03725 USD per vCPU-hour and 0.00409 USD per GB-hour (AWS Price List API, accessed 03/11/2026).
  - One always-on task: about 8.3 USD a month at 0.25 vCPU / 0.5 GB, or about 16.6 at 0.5 vCPU / 1 GB.
  - Spot has no fixed list price; the Fargate pricing page says "up to a 70% discount" (<https://aws.amazon.com/fargate/pricing/>). Assuming about 70 %, a 0.5 / 1 GB task is about 5 USD a month. This is an estimate.
  - WAF (CLOUDFRONT scope): 5 USD per web ACL + 1 USD per rule (2 rules) + 0.60 USD per million requests + 0.40 USD per million Challenge responses (<https://aws.amazon.com/waf/pricing/> and the AWS Price List API, `ChallengeServed`, accessed 03/11/2026). About 7.4 USD a month at pilot volume (0.5 million requests), about 14 USD at growth volume (10 million).
  - Totals (from `clarifications.md` section 4): Dev on Spot with WAF about 16 USD a month; pilot on-demand with WAF about 28 USD; about 85–100 USD at about 50 tenants with 2 tasks, mostly CloudFront GB and request charges plus WAF. These are not small. CloudFront Asia is 0.12 USD per GB with no free tier assumed (<https://aws.amazon.com/cloudfront/pricing/>).
  - For comparison, Vercel Pro is 20 USD a month per developer seat, 20–40 USD at growth volume (<https://vercel.com/pricing>, accessed 03/11/2026). At about 50 tenants, ECS costs more than Vercel; the gain is that the tenant-facing surface stays on AWS, one sub-processor fewer in the DPA, and free ACM certificates for custom domains.
  - The move also loses Vercel's per-PR previews (replaced by `next start` in CI) and adds a deploy workflow.
- **Reversal:** d1, d2 and d10 are cheap to reverse before R1 ships. After R1, the projections make CIS the source, and moving the master is a data migration. d8's drop cannot be undone and stays behind DRY RUN.

## Open items

The approval notes (TL-1, TL-3, TL-7, TL-10, TL-11, TL-19, TL-21 explanations; TL-6 keys; TL-9 UI merge; TL-16 prod and pilot plan; TL-20 channels; TL-8; TL-22; BO-4; BO-8; BO-10; BO-14) are all answered in [`clarifications.md`](../audits/2026-11-03-S265-ecosystem-restructure/clarifications.md), and the answers are folded into d1–d23 above. The items left open in `clarifications.md` section 7 and the three questions of the S265 plan review (`docs/audits/2026-11-03-S265-plan-issue-review/review.json`) are settled.

Settled by the tech lead later the same day (S265):

1. `ai_ops` may read tenant text in Writing Lab: permission `tenant_content.read`, Lab pages only, every view logged.
2. The staff apps leave Vercel on **Dev first**, as d23 says (this replaces the earlier "stay on Vercel until
   `aa-prod`" line). The two staff apps (CIS admin, Booking admin) run together in **one Fargate Spot task** (two
   containers, 0.5 vCPU / 1 GB) behind the shared ALB. TripPlanner runs as **one Spot task** of its own with
   CloudFront and the CLOUDFRONT-scope WAF. Dev total about 20–22 USD a month. Production sizing (task count,
   on-demand vs Spot, high availability) is decided later with the `aa-prod` set-up. The staff move and the
   bridge retirement are slotted in AA-911.
3. Cost yeses given, each switched on only when its phase needs it: Fargate for the TripPlanner frontend (8.3–16.6
   USD a month, R5), the CLOUDFRONT-scope WAF (about 7.4 USD a month at pilot, about 14 USD at growth, R5), and
   14-day RDS backups (estimated under 1 USD a month, measured about 3.9 USD a month: correction S300; before the first pilot data on Dev, d16).
4. "No access keys" (d6) means: one sign-in for tenant users (partner pool, MFA) and no tenant API keys; AA's own
   app-to-app client credentials (`aa-m2m`) stay; a machine API for agencies waits for R8.
5. **Pilot exit (q-pilot, S265 plan review).** If the Dev pilot (d16, at most 8 weeks) starts with no go-live date,
   the `aa-prod` build (AA-1004 P2) starts at the latest in week 3 of the pilot, so that the pilot tenant can move
   to production inside the 8 weeks. `aa-prod` cost counts only from its first apply.
6. **SES for the tour-retirement fan-out (q-ses, S265 plan review).** Yes to SES mail for the d20 fan-out to
   tenants (AA-1039): 0.10 USD per 1,000 mails, a few cents a month at pilot volume. This is the separate cost yes
   that [Consequences](#consequences) asks for.
7. **AA-741 paid T-series run (q-aa741, S265 plan review).** Yes, at most 20 USD and at most 50 tours, through the
   interim OpenAI API / acc2 path while acc3 is closed. The run stays inside the gateway caps (the OpenAI connection
   has a 10 USD a month hard stop, CIS 327); raising that cap is not part of this yes. It is pilot-period work, not
   a pilot gate.

**Follow-ups (R0, AA-1034):**

- Done with this ADR: the README row for 0019, the next free number set to 0020, and the pointer lines in the nine amended ADRs.
- Add a note on data standard C7.1a for the d16 exception.
- Write `CONTEXT.md` in each repo, including the master-per-data-type table (d1).
- Draft `tenant.entitlements.v1` and `lead.submitted.v1` in `docs/contracts/`.
- Check 30 days of `audit_log` for callers of `POST /auth/tenant-login` (d6).

## Note S308 — 08/12/2026: d7 reaffirmed, every agency member reads tours and AA prices

The tech lead **kept d7** ("a tenant always lands on Content") when D5 was decided, and rejected the proposal to send
CRM members to the CRM first. The principle: an agency member always sees AA's tour content and prices, learns to
rewrite tours for the agency, writes articles, uses the CRM as a sales-support tool, and sells to travellers through
TripPlanner. No member sees only the CRM without the tours. [ADR 0025](0025-role-based-today-inbox.md) decision 8
holds the detail; in short:

- The partner host still lands on the studio. The studio landing page becomes `/portal/today` (renamed from
  `/portal/dashboard`, still in the studio area), with a fixed "What you sell" block. A "CRM" link is always on the
  shell.
- **Every CRM member also holds a studio membership.** The role-map invitation of d7 creates both, signed with the
  owner's own tokens (owner → owner, agent → editor, assistant → viewer by default). No new M2M path; ADR 0006b d4
  holds (no CRM role from a CIS event).
- **Every member reads AA tours, the "from" price and AA prices to the agency.** The owner may switch AA prices off
  for assistants and viewers per agency. `VIEW_MARGIN` (the agency's own margin and commission) stays denied to the
  assistant.
- Before the automatic studio membership is switched on, CIS makes plan and invoice reads (`/v1/billing`, money parts
  of `/v1/account`) owner-only.
- `/portal-access/none` is no longer a dead end: it shows a minimal "What you sell" view from the CRM's own AA catalog
  routes plus a CRM link; a CRM "AA tours" page reads the same routes.
