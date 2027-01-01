---
id: OPS-12-pilot-rehearsal
title: Rehearse a pilot with a synthetic agency
description: The synthetic pilot rehearsal on Dev - one synthetic agency and one AA tour through every app in 13 steps (0-12), with the cross-app checks, the LLM spend cap, the automation each step has today and the gaps.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [aa-cis-api, aa-crm-dev-api, aa-crm-dev-web, aa-booking-dev-api, tripplanner, ecosystem]
last_reviewed: 2026-11-18
review_every_days: 90
last_tested: untested
tested_where: null
tested_evidence: null
related: [OPS-12-pilot-onboarding, OPS-03-pilot-tenant, OPS-05-ecs-exec, AA-1086, AA-1093, AA-1079, AA-1082, docs/adr/0006a-identity-phase1-amendments.md, docs/adr/0019-b2b-only-ecosystem-model.md]
---

# Rehearse a pilot with a synthetic agency

> [!WARNING]
> UNTESTED - do not follow in an incident without checking each step.

Every link of the agency chain works on Dev, but no one has taken one newly provisioned agency through all of it on
the real UI (system audit S278, section 4: readiness about 70 %). This plan does that once, on a synthetic agency,
before a real agency joins. The real onboarding is the [pilot agency onboarding runbook](pilot-agency-onboarding.md).

**Done when** (AA-1086):

- The rehearsal README in `docs/audits/<date>-S<nnn>-pilot-rehearsal/` shows PASS for steps 0-12, or lists each FAIL
  with the issue that fixes it.
- The marker tenant leaves pilot mode at the end and the Dev pilot slot is free again.
- Real LLM spend is at most 10 USD (estimate 2-4 USD), reported per stage from the ledger.

The automation named below was read on `origin/main` of each repo on 2026-11-13 (AA-CIS-App `995241bc4`, AA-Partner
`5d302757`, AA-Booking `a73b031`, AA-TripPlanner-Web `9c3c213`, AA-CIS-Infra `c937d4c`).

## Two tenants, not one

The system audit proposed one tenant created as the pilot (`kind` agency with `pilot_weeks`). That tenant could not be
rehearsed with the Dev-only E2E write identities: CIS and Booking treat a tenant as synthetic only when `is_canary` is
true **and** it is not the pilot (root [ADR 0006a](../../adr/0006a-identity-phase1-amendments.md) A10b-1, A10e), and a
pilot's `is_canary` is false. Every staff write would then fall back to an administrator (see [Identities](#identities)), and Dev's one
pilot slot would hold a fake agency for the whole run. So the rehearsal uses two tenants:

| Tenant | Kind | Used for |
|---|---|---|
| `pilot-rehearsal-01` ("E2E Pilot Rehearsal Travel") | `demo` (synthetic, `is_canary` true) | Steps 1-12: the whole agency chain |
| `pilot-rehearsal-01-marker` | `agency` with `pilot_weeks` 1, no add-ons | Steps 1b and 12b only: entering and leaving pilot mode, and the second-pilot refusal |

This split is the plan's recommendation; the tech lead confirms it before step 1. If the tech lead keeps the audit's
single pilot tenant instead, every row marked "E2E identity" below becomes an administrator step.

## Fixtures

### The synthetic agency `pilot-rehearsal-01`

Three commands, **in this order** (each a one-time setup; the CIS tenant comes last):

1. Its E2E owner and agent: AA-CIS-Infra `tools/identity/crm_e2e_users.json` lists
   `e2e-test-crm-pilot-rehearsal-01-owner` and `-agent`; `crm_dev_identity.py --pool partner e2e-users --apply
   --write-secrets` creates them (credentials in `crm/dev/e2e-test-crm/pilot-rehearsal-01-<role>`) and prints their
   subjects.
2. Its CRM agency and members: AA-Partner `python -m app.seed --apply --agency pilot-rehearsal-01 --member
   pilot-rehearsal-01:owner:<sub> --member pilot-rehearsal-01:agent:<sub>` through ECS Exec on `aa-crm-dev-api`. The
   seed needs no CIS tenant: the agency id is the seed catalogue's fixed id for the key `pilot-rehearsal-01`
   (`41ea21ee-77ee-5474-bd6d-aa738d2da990`).
3. The CIS tenant, through the CIS provisioning path, the `tenant_provision` saga (AA-CIS-App
   `services/tenant_account/provision.py`, job kind `tenant_provision`), by an administrator (the tech lead, or the
   orchestrator through the admin route; see [Identities](#identities)), because no E2E identity may create a tenant
   (ADR 0006a A10b-4). AA-CIS-App fixture (gap G1, closed by AA-1086): `python -m
   services.tenant_account.e2e_fixtures rehearsal-tenant --run <run>` through ECS Exec on `aa-cis-dev-api`, DRY RUN
   first, then `--apply`. It enqueues the same saga as `POST /admin/tenants/provision` with `name` "E2E Pilot
   Rehearsal Travel", `slug` `pilot-rehearsal-01`, `plan_tier` `growth`, `posts_per_week` 2, `kind` `demo`, `add_ons`
   `crm` (`crm.core`, 3 seats) and `tripplanner` (`tripplanner.hosted`), request key
   `aa1086-pilot-rehearsal-01-<run>`, under the same id. It prints the tenant id and the job to poll; a tenant that
   already exists is reported with its subscriptions, never created twice.

Why this order: `crm_entitlement_pull` re-reads only the tenants a feed page names, plus an hourly reconcile of every
agency it holds (AA-Partner `api/app/cis/entitlement_feed.py`). If the saga ran first, its account and subscription
events would name an agency the CRM does not hold yet; the pull skips it ("ignored") and projects it only at the next
hourly reconcile, up to an hour later, and step 1's "projected within one slot" check would fail. Seeded first, the
agency is projected in the first slot after the saga.

The CRM and portal specs then run on it with `E2ECRMPARTNER` = the tenant id and the owner's `E2ECRMEMAIL`,
`E2ECRMPASSWORD` and `E2ECRMTOTP`.

The `pilot-rehearsal-01-marker` tenant uses the same route with `name` "E2E Pilot Rehearsal Marker", `kind` `agency`,
`pilot_weeks` 1 and no add-ons. The staff evidence scenarios of steps 1b and 12b open it only under that exact name.

### Tour X

One AA tour whose Booking trip plan is sellable: a price and at least one open departure inside the rehearsal window
(`GET /booking/catalog/trip-plans?sellable=true`; readiness on Booking **Pricing › Workbench**, `GET
/booking/catalog/price-workbench`). The S278 audit counted two such plans on Dev (2 of 892). Pick one as X and keep the
other as the fallback X' (the "two trip plans" of AA-1086). If fewer than two are sellable on the day, the
customer-service team prices one more before the run; that is not code.

At every stage the evidence checks the same tour: source id, name, number of days (`end = start + days - 1`) and price.
For the planner scenarios, tour X also needs a planner route of at least two days and two stops.

### Simulated prices on the pilot tours

The tours the business owner chose get simulated prices through the E2E pricing maker (ADR 0006a A10e-13, AA-1471):

1. An administrator puts the approved trip plan ids in the set: `PUT /booking/rehearsal-set` with `plan_ids` (the whole
   set, at most `rehearsal_set_max`) and a `reason` naming the approval. The answer lists each plan with `blocked_by`.
2. For `real_operating_dmc`, the administrator sets the maker's synthetic DMC as the tour's operating DMC. A plan with
   `real_component`, `real_package` or `real_price_version` (a price version another person published or submitted) keeps
   its real price: choose another tour.
3. The maker saves the components or the package price; the checker publishes or approves. Every read shows
   `simulated - rehearsal`.
4. After the rehearsal, before the pilot data date: AA-Booking `backend/scripts/aa1471_remove_simulated_prices.py`, DRY
   RUN then `--apply` (go-live checklist GL-29).

### The agency's planner theme

Step 5 checks the agency's colours on its planner. No admin page edits a TripPlanner theme today, so the orchestrator
stores one before step 5: an invented accent set (tokens `accent`, `accent-deep`, `accent-soft`, `accent-tint`,
`accent-border`, `on-accent`, lower-case `#rrggbb`) in `shared.tenant_tripplanner_site.theme` for the rehearsal tenant,
through ECS Exec on `aa-cis-dev-api` as `cis_app` (DRY RUN first, then `--apply`). TripPlanner renders it as a
`tenant-brand` style block that sets the tokens on `body`.

### UAT scenarios of the CRM steps

Steps 6, 7, 8 and 10 have recordable UAT scenarios in the root repo, `tools/uat/scenarios/crm/`: REH-06-lead,
REH-07-quote, REH-07b-approve, REH-08-accept, REH-08b-deposit, REH-08c-aa-confirmed, REH-10-portal and REH-10b-ops-view.
The fresh seed lacks the agency's payment instructions, booking terms and waiver. REH-02b-agency-setup sets them in the
owner's UI, once, before step 6. `tools/uat/scenarios/crm/REHEARSAL.md` lists that setup, the hand-off inputs (tour X,
the lead's name and invented address) and the run order. Every step that mails the traveller first checks that the
address is an invented one.

### Identities

| Identity (ADR 0006a) | Address | Writes it may make | Steps |
|---|---|---|---|
| A10b CIS admin | `e2e-cis-admin@e2e-mail.lumiguides.it.com` | Studio invitations (viewer or editor), view-as, release of a held piece, TripPlanner add-on; the erasure saga DRY RUN drill (offboard, start drill, run now, stop, restore; A10b-5): synthetic tenants only | 1, 4, evidence views |
| A10e Booking staff | `e2e-booking-staff@` | Supplier booking request and confirm; cancel a seeded synthetic departure (A10e-1) | 8, 9, X3 |
| A10e maker / checker | `e2e-booking-maker@`, `e2e-booking-checker@` | Record a payment / approve or reject it | 11 |
| A10a Booking admin | `e2e-booking@` | None (reads the audit log) | 8-11 reads |
| A10c CRM staff | `e2e-crm-staff@` | S-02 views and S-04 support sessions on synthetic agencies | 10 |
| A10h E2E owner (AA-1176) | `e2e-owner@` | An administrator with the owner marker, Dev only, never the business owner: the Administrator rows below, view-as, Compliance Refresh, sale exceptions on synthetic plans; since S320 (A10h-2) also `crm-platform-admin` on Dev, for the onboarding runbook rehearsal on a synthetic agency (CRM agency create, first owner invite); in X5 step 10, on the run's own synthetic trip case only: Generate supplier bookings, the payout attempt on the synthetic bill, and their cleanup; never the checker of a person's work, never an erasure approval | Administrator rows, evidence views, X5 |
| A10e-6 pricing maker / checker | `e2e-cis-cs@`, `e2e-booking-pricing-checker@` | Enter / approve a bill of the maker's synthetic supplier on a synthetic agency's case (Booking refuses any other) | X5 |
| Administrator (admin role) | the tech lead's own Cognito session, the orchestrator through the admin route, or the A10h E2E owner (see below) | Create tenants (the rehearsal tenant, the marker pilot, the second-agency and second-pilot probes), the rehearsal agency's AI budget, the AI budget override and its removal, End pilot, the marker's soft offboard | 1, 1b, 12, 12b, Teardown 1-2 |
| Tech lead | own Cognito session | The CRM agency seed, owner invitations, retire and restore a tour, the approval of an erasure apply | 1, 2, X2, Teardown 2 |
| Agency owner / agent | members of `pilot-rehearsal-01` (partner pool, MFA) | Agency steps | 2-4b, 7, 8 |
| Studio viewer (S300) | the agency's E2E agent person with a Content studio `viewer` membership on `pilot-rehearsal-01` (root `tools/uat` identity `studio-viewer`) | Viewer refusals only (UAT PRT-15); the agent's CRM steps are unchanged | none |
| Traveller | invented name, address on `example.invalid` | Public pages | 5, 6, 8, 10 |

Every E2E identity signs in with an e-mail code from the E2E mailbox. Codes for A10b, A10c, A10e and A10h land under
`inbound-admin/`, which only the admin reads (the MFA admin role or the Identity Center admin set, profile `aa365-sso`), so these runs are agent-only and never CI.

**Administrator.** The rows marked "Administrator" are admin-role writes on existing CIS routes (`tenant.write` and the
admin-role check of the tenant routes). The E2E identities may not make them because ADR 0006a forbids it (A10b-4: no
E2E identity creates a tenant; A10b does not write entitlement overrides or budgets, gap G8). That is an admin-role
rule, not a person-only rule, so in the dev phase the orchestrator may make these writes instead of the tech lead.
Until S303 it called the admin route with the main admin secret, `x-admin-role: admin` and its own `x-admin-user-id`
(header trust). **Header trust has ended (AA-1111, S295 audit SA-04):** the CIS API now refuses the main secret together
with `x-admin-role` or `x-admin-user-id` with 403 `staff_header_trust_disabled`; the secret alone is the machine and
reaches only the machine routes. These rows therefore need a verified staff session: the tech lead's own Cognito
session in the admin web, or an agent with a Cognito access token of an administrator (never the E2E identities, see
above). The API takes the role and the audit actor from that token, so the audit rows name the person signed in. Each
such write is DRY RUN first, saves the API answer in the evidence folder, and has its restore in the same run. The
approval of an erasure apply stays a person's act.

## Step 0: baseline (read only)

1. `aws sts get-caller-identity --profile aa365-sso` (expected: acc2, see [onboarding](../../onboarding.md)).
2. Every ECS service of `aa-cis-dev-cluster` runs the image of its repo's `main`:

   ```bash
   aws ecs list-services --cluster aa-cis-dev-cluster --profile aa365-sso --region us-west-1 --output text
   ```

3. The job tables are idle and no wave is open: CIS `/admin/job-runner/summary` and `/admin/waves`; the Booking,
   CRM and TripPlanner job tables are quiet (`booking.job`, `crm.job`, `tripplanner.job`).
4. Spend baseline: the CIS admin **AI gateway** page (month spend per connection and the caps). If the OpenAI month
   cap is nearly used, settle the judge route first (AA-1079): the judges have no live fallback.
5. The pilot slot is free (`SELECT slug FROM shared.tenants WHERE is_pilot` returns no row).
6. The WordPress test site answers JSON on `https://test-wp.lumiguides.it.com/wp-json/`, and the Facebook test Page is
   reachable from its integration. Since AA-1185 the test site is off outside an E2E test window: open one first
   (Infra `docs/runbooks/test-wp-window.md`) and close it after the rehearsal.
7. SES: read whether the account is in the sandbox and that the mail domain verifies, before any invitation step.

Evidence: `baseline.json` (service, image, job counts, spend, slot, test-wp status). Status: manual.

## The 13 steps

Status: **automated** = a committed spec or script does it and ran live at least once; **manual** = a person or the
orchestrator does it in the UI or through the API, no spec; **gap** = it cannot pass today without new code or config
(gap IDs at the [end](#gaps)).

| Step | Actor | Surface | Automation today | Expected evidence | Status |
|---|---|---|---|---|---|
| 1. Provision `pilot-rehearsal-01` and its CRM agency; set its AI budget; try a second real agency | Administrator (the CRM seed: tech lead) | CIS admin, `POST /admin/tenants/provision`; `/admin/tenants/agencies` | None for the create. TripPlanner add-on alone: AA-CIS-App `tests/e2e/admin-evidence/tp-addon.spec.ts`, project `admin-evidence`, `E2EADMIN=1`, `TENANT_SYNTHETIC`, `TP_PLAN`, `E2E_DRY_RUN`, `E2E_CANCEL` (A10b). The fixture `e2e_fixtures rehearsal-tenant` and the CRM seed (see [Fixtures](#fixtures)) | Job `status` `succeeded` (`failed` with `error` = abort) with `tenant_created`, `content_active`, `crm_subscribed`, `tripplanner_subscribed`; `GET /tenant/v1/tenants/<tenant-id>/account` 200; CRM agency projected within one `crm_entitlement_pull` slot; Booking partner within about 5 minutes (`bk_tenant_pull`); `kind` agency without `pilot_weeks` refused 422 `dev_real_tenant_refused`, nothing written | fixture (G1 closed); the second-agency refusal manual |
| 1b. Enter pilot mode on the marker tenant; try a second pilot. Step 12b ends it with the end-pilot route (G2 closed) | Administrator | `POST /admin/tenants/provision` (`kind` agency, `pilot_weeks` 1) | None | Steps `tenant_created`, `pilot_marked`; Tenant 360 › Subscription badge "Pilot until ..."; a second pilot refused `pilot_taken` | manual |
| 2. Invite the owner; owner signs in with MFA | Tech lead, then agency owner | Tenant 360 › Members › Invite (`owner`); agency drawer › Invite owner; `portal.lumiguides.it.com` | AA-Partner `e2e/phase2/phase2.spec.ts` (`e2e/playwright.phase2.config.ts`, `E2EP2=1`, `E2EP2STAFF`, `E2EP2SINCE`, `E2EP2OUT`) claims a viewer or editor invitation only; CRM `e2e/tests/invite.spec.ts` (`E2ECRMINVITE=1`, `E2ECRMINVITEE`) an assistant; the owner's studio invitation (existing E2E account) is accepted from the e2e inbox by root `tools/uat/accept-owner-invite.cjs --since <ISO time before the invite>` | Owner sees Content studio, CRM and TripPlanner in the app switcher; no "no active owner" banner; Tenant 360 › Members lists the owner `active` | manual (G1, G10) |
| 3. Import a brand guide (.docx), adopt tour X and two more tours, Rewrite, export DOCX | Agency owner | Studio `/portal/brand`, `/portal/tours`, `/portal/tours/mine` | AA-Partner `e2e/playwright.portal.config.ts` projects `portal-setup` + `portal` (`BASE_URL`, `PORTAL_TARGET=fargate`, `E2EPORTALEMAIL`, `E2EPORTALPASSWORD`, `E2EPORTALTOTP`): `aa1040-export-marks.spec.ts` (AI mark on exports), `s268-studio-price-vi.spec.ts` (marketplace price). No spec for brand import or Rewrite | Brand rules +1; tour cards with photo and price; usage meter +1; DOCX carries `X-AI-Generated` and the AI mark in its properties | manual (G3) |
| 4. Refresh topics (time it), pick an angle, write one blog and one LinkedIn post, edit in the viewer; release a held piece | Agency owner; A10b for the release | Studio `/portal/content/create`, `/portal/content`; CIS **Tenant content QA › Compliance** | Release: AA-CIS-App `tests/e2e/admin-evidence/compliance-release.spec.ts` (`E2EADMIN=1`, `FLAG_SYNTHETIC`, `FLAG_REAL`, `E2E_DRY_RUN`) and the flag seeder `python -m services.tenant_account.e2e_fixtures subject-gate-flag --tenant <tenant-id> --run <run>` (ECS exec on `aa-cis-dev-api`, DRY RUN first). No spec for topics, angle or writing | Every adopted tour has a topic or a stated reason; slate time recorded; the viewer shows no writer brief and no search context; the held piece released by A10b with a `content_compliance.released` audit row | manual (G3); release automated |
| 4b. Publish the blog to WordPress (with a link to `/pilot-rehearsal-01/plan?tour=<X>`), take it down, publish again; post and remove on the Facebook test Page | Agency owner | Studio `/portal/account/integrations`, `/portal/content?view=ready-to-publish` (`POST /v1/publish-log/<piece-id>/publish`, put-back, move-to-draft) | None committed (the S276 drill used API calls) | Live post with the AI mark; publishing again makes no duplicate; Facebook post and removal both logged in the publish log | manual (G4) |
| 5. Open the agency's planner, search "Laos", add tour X, reorder at 390 px, chat three turns | Traveller | `tripplanner.lumiguides.it.com/pilot-rehearsal-01/plan` | Live UAT scenarios (root `tools/uat`, identity `traveller`, no sign-in): `REH-05` (theme, search, tour X, three chat turns; paid, `dryrun.cjs --record REH-05 --allow-paid`) and `REH-05.m` (390 px reorder, `--include-writable`); env `UAT_REH_TOUR_X`. Mocked specs: AA-TripPlanner-Web `e2e/visual/planner.spec.ts`, `visual.spec.ts` | Tenant colours; the list holds only the tenant's adopted tours (needs this wave's TripPlanner change: the AA catalogue keyed on the AA-hosted tenant, not on `kind` demo); search by embedding; `shared.llm_call_log` rows carry the tenant id | UAT scenarios (G5 partly closed); ledger read manual (G13) |
| 6. Send to the agency (consent ticked), click twice | Traveller, then agency owner | TripPlanner `POST /trip/<trip-id>/send-to-advisor`; CRM `/pipeline` | Traveller half: UAT scenario `REH-06` (one hand-off; the repeat is answered `already_sent`). The CRM read is the CRM group's scenario | 200 once; one lead in the CRM pipeline within about a minute (`crm_tp_lead_pull`); not visible to the audit tenants; the TripPlanner outbox row redacted (`tripplanner.outbox.redacted_at`); one hand-off for the double click | traveller half UAT; CRM read manual (G5) |
| 6b. The other lead channels: webhook and e-mail | Orchestrator | Tenant 360 lead route (`PUT /admin/tenants/<tenant-id>/tripplanner-site/lead-route`), only for a tenant without the CRM add-on | root `tools/uat/tp-lead-proof.cjs lead --channel webhook` (or `email`) (see [X4](#x4-lead-channels-and-the-ai-sessions-quota-aa-1116)) | Signature valid; Reply-To is the traveller; the agency's name is the sender's display name; `lead_delivered` logged | script (G14 closed, AA-1116) |
| 7. Quote: an AA line for tour X, own services, inclusions and exclusions; a discount above the limit | Agency owner / agent | CRM `/pipeline/<trip-id>`, proposal builder | AA-Partner `e2e/tests/aa-lines.spec.ts`, `proposal-builder.spec.ts` (`e2e/playwright.config.ts`, `E2ECRM=1`, `E2ECRMCLIENT`, `E2ECRMPARTNER`, `E2ECRMFORMKEY`, `E2ECRMEMAIL`, `E2ECRMPASSWORD`, `E2ECRMTOTP`, `E2ECRMAATOUR`), on the CRM E2E agencies today | The AA price equals the Booking quote for the agency's tier; the discount opens an approval task for the owner | automated on the CRM E2E agencies (G1); discount manual (G15) |
| 8. The client accepts, pays the deposit ("I've paid"), AA confirms | Traveller; agency owner; A10e staff | `go-dev.lumiguides.it.com/c/p`; CRM `/aa-bookings`; Booking B2B desk | AA-Partner `client-proposal.spec.ts`, `paid-lifecycle.spec.ts` (same env); AA-Booking `frontend/e2e/e2e-writers/writes.spec.ts` test 1, project `e2e-writers` (`BOOKING_E2E_WRITERS=1`, `BOOKING_E2E_FIXTURES`, `SYNTHETIC_SUPPLIER_BOOKING`); reads: project `signed-in` (`departure-board.spec.ts`, `agency-ops.spec.ts`) | Trip booked; a B2B case; seats +N on the departure; manifest matches; CRM `/aa-bookings` shows confirmed. VNPay runs as the stub only | automated (G1 for this tenant) |
| 9. Supplier booking, confirmation, voucher, purchase order, supplier bill | A10e staff | Booking `/cases/<code>`, `/finance` | `writes.spec.ts` test 1 (request and confirm) | Voucher without client name or price and with the right end date; a cost line against the revenue in USD | supplier booking automated; voucher, PO, bill gap (G6) |
| 10. Traveller portal: code sign-in, passport and flight, e-sign, itinerary and voucher; send to AA ops | Traveller; A10c reads the ops view | `go-dev.lumiguides.it.com/c/t`; CRM staff console `/staff` | `paid-lifecycle.spec.ts` (portal link, code sign-in, stage 3 lock, e-sign envelope) | The itinerary matches tour X; the ops view shows the departure | automated (G1 for this tenant) |
| 11. AA agency invoice (AAT), payment by maker, approval by checker, overdue blocks a hold (409) until paid | A10e maker and checker | Booking `/agency-billing`; CIS Tenant 360 › Booking billing (read) | `writes.spec.ts` tests 2-3 (`SYNTHETIC_AGENCY_INVOICE`, `PAYMENT_AMOUNT`); invoice from the seeder `python -m app.e2e_fixtures --apply --run <run> --agency-tenant <tenant-id>` (ECS exec on `aa-booking-dev-api`, DRY RUN first) | Payment recorded and approved by two identities, each the actor of its audit row; 409 on a hold while overdue, then open again | maker-checker automated; overdue gap (G7) |
| 12. Budget fail-closed in three apps (X1); then reset the budgets | Administrator; agency owner; traveller | Tenant 360 › Subscription override; CRM **Settings › AI**; studio and planner | None live (`planner.spec.ts` mocks the paused chat) | See [X1](#x1-ai-budget-fails-closed-in-three-apps) | manual (G8) |
| 12b. Leave pilot mode on the marker tenant | Administrator | Tenant 360 › Subscription › **End pilot** or `POST /admin/tenants/<tenant-id>/pilot/end` (reason required), as in [onboarding Step 8](pilot-agency-onboarding.md#step-8-leave-pilot-mode); then [Teardown](#teardown) | None | `changed` true and one `tenant.pilot_ended` audit row; `SELECT slug FROM shared.tenants WHERE is_pilot` returns no row; Dev pilot slot free; the CRM marker false after one `crm_entitlement_pull` | manual (G2 closed) |

The tour retirement (X2) and the AA-cancelled departure (X3) run after step 12, so they cannot break the main chain.

## Cross-app checks

### X1: AI budget fails closed in three apps

1. Administrator (see [Identities](#identities)): on Tenant 360 › Subscription, override `ai.budget_usd_monthly` for
   `pilot-rehearsal-01` to 0.05 USD with a reason and an expiry (`PUT
   /admin/tenants/<tenant-id>/entitlement-overrides/ai.budget_usd_monthly`). A10b may not do this (gap G8). The
   expiry is the safety net: a missed restore ends by itself.
2. Content studio: Rewrite a tour. Expected: refused before any model call (`shared.cost_guard`), one refused row
   in `shared.llm_call_log`.
3. TripPlanner: send one chat turn on `/pilot-rehearsal-01/plan`. Expected: the per-tenant refusal
   `tenant_budget_cap` (AA-TripPlanner-Web `backend/shared/tenant_budget.py`; the narration answer carries
   `ai_budget_exhausted`); search falls back to keyword ranking. `cap_reached` or `spend_unreadable` is the app-wide
   gateway cap (`backend/aa_llm/budget.py`), not the tenant budget: record it as a **FAIL** of X1, not a PASS.
4. CRM: the owner sets **Settings › AI** budget to 0 and asks for a draft. Expected: `budget_exhausted`, no model
   call. The CRM has its own pot (`crm.tenant_settings.ai_budget_usd`, ledger `crm.llm_call`); the CIS override does
   not reach it (onboarding gap G12).
5. Remove the override and restore the CRM budget. Expected: the three surfaces work again.

### X2: tour retirement

Retiring a tour on Dev hides it for every Dev tenant, so X2 runs last and restores at once. It changes shared Dev
state: `tour_retirement_fanout` (AA-CIS-App `services/tour_lifecycle/fanout.py`) flags every live post about the tour
for every tenant, sends `tour_notice_email` mails to every tenant holding a derivative, and schedules
`retired_page_draft` for agencies that opted into the automatic move to draft; Booking notifies staff on every open
trip case; the restore then mails a "back on sale" notice. So it starts with a read-only blast-radius check.

0. **Pre-check (read only, abort on any doubt):**
   - CIS dry run: `GET /admin/tours/<tour-id>/lifecycle-preview?action=trash_master` (the confirm dialog's dry run,
     rolled back). Expected `allowed` true; note `derivatives` (tenants, live posts) and `notifies_tenants`.
   - The tenants behind those counts, through [ECS exec and S3](ecs-exec-s3-mediated.md) on `aa-cis-dev-api`
     (container role `cis_app`, which reads these RLS tables): run `services.tour_lifecycle.derivatives.tenant_derivatives`
     with the key's tour ids, then for those ids:

     ```sql
     SELECT t.slug, t.kind, t.is_canary, t.is_pilot, coalesce(p.auto_draft, false) AS auto_draft
       FROM shared.tenants t
       LEFT JOIN acp_shared.tour_retirement_policy p ON p.tenant_id = t.tenant_id
      WHERE t.tenant_id = ANY($1::uuid[]);
     ```

   - Booking: the open trip cases and active holds on X, read-only through ECS exec (local mode) on
     `aa-booking-dev-api` with the queries the pull itself uses (AA-Booking `backend/app/catalog/lifecycle.py`,
     `AFFECTED_CASES_SQL` and `PLAN_SQL`, with X's source id).
   - **Abort unless** every tenant listed is synthetic (`is_canary` true, `is_pilot` false), none is the pilot or the
     marker tenant, and every open Booking case and hold on X is a synthetic fixture. Pick X' instead if X fails.
   - The restore (step 4) must finish before the earliest `draft_due_at` (event time + the notice period, default
     7 days), so no opted-in WordPress page is moved to draft. Plan X2 for one sitting.
1. Tech lead: trash tour X's Master in the CIS admin (`PATCH /admin/master/<tour-id>/trash`), then wait for
   `tour_retirement_fanout`.
2. Expected: the agency gets the `tour.discontinued` notice; Booking (`bk_tour_lifecycle_pull`) notifies staff per
   open trip case and refuses new quotes and holds (409 `tour_not_served`); the TripPlanner trip lists the stop as
   unavailable.
3. The CRM has no handler yet (AA-1093): record that the trip with tour X is **not** flagged.
4. Restore, in two calls. `PATCH /admin/master/<tour-id>/restore` takes the Master out of the trash but leaves it
   `inactive` (paused): the tour is still not served. Then `PATCH /admin/master/<tour-id>/activate`. A 409
   `source_not_live` means restore the source tour first; a 409 for the elephant-riding policy means the Review Queue
   approve. Expected only **after the activate**: `tour.reinstated` notices, `gold_aa_internal.v_tour_liveness` shows
   the key served (Master `active`), Booking quotes and holds on X answer again and the planner lists the stop.

Status: manual; CRM part is a gap owned by AA-1093.

### X3: AA cancels a departure the agency holds (crm-13)

Proven live on 2026-11-13 on the CRM's E2E agency (evidence in the S279 session folder, `verify/aa1087-crm13/`):

1. AA-Booking seeder `python -m app.e2e_fixtures --apply --run <run>` (ECS exec, DRY RUN first): a synthetic
   departure, the agency's booking on it, a pending supplier booking and an issued invoice. Save its JSON output.
2. AA-Partner `e2e/tests/aa-cancel.spec.ts` with `E2ECRM=1`, `E2ECRMAACANCEL=prepare` and `E2ECRMAACANCELFIXTURES`
   set to that file: a CRM trip with the seeded tour as an AA item on the seeded departure.
3. AA-Booking `writes.spec.ts` test 4 (A10e-1, `SYNTHETIC_DEPARTURE`): the staff address cancels the departure.
4. `aa-cancel.spec.ts` with `E2ECRMAACANCEL=verify`: within one `crm_booking_sync` minute the trip shows one active
   `crm.aa_cancel_case` and the board filter "AA cancelled" lists it.

Status: automated on the CRM E2E agency. On `pilot-rehearsal-01` it needs G1 and G11 (the spec accepts the CRM E2E
agency only).

### X4: lead channels and the AI sessions quota (AA-1116)

One script, `tools/uat/tp-lead-proof.cjs` (unit tests `tools/uat/tests/tp-lead-proof.test.cjs`), proves on the real
planner of a synthetic agency that a lead reaches the agency on each channel and that the plan's AI sessions quota
stops a new session. It costs 0 USD: the guest trip is one free day (`add_day`), search and narration are blocked, the
lead mode never calls the chat, and the quota check runs with the quota at 0 (no model call). Headless by default
(`UAT_HEADED=1` for a headed take); every run writes a JSON result under `tools/uat/work/` and prints PASS or FAIL.
The agency name passed with `--agency` must be the planner's exact name and carry E2E, Test, Synthetic or Rehearsal
(`pilot_guard` otherwise).

1. **CRM channel** (a tenant with `crm.core` and `tp.hosted`, for example `pilot-rehearsal-01` or the S283 test
   agency): `node tools/uat/tp-lead-proof.cjs lead --channel crm --slug <slug> --tenant <tenant-id> --agency "<name>"`.
   PASS = the send answered 200 with channel `crm` and TripPlanner logged `lead_delivered` (channel crm) for the
   tenant: the CRM pulled and stored it (`crm_tp_lead_pull` acknowledged it). The CRM pipeline read stays the CRM
   group's scenario (`REH-06-lead`).
2. **Webhook channel** (a TripPlanner-only synthetic tenant, provisioned with `tripplanner.hosted` and no CRM add-on):
   1. Expose a local port on a public https URL at no cost, for example a Cloudflare quick tunnel (no account):
      `cloudflared tunnel --url http://127.0.0.1:8787` (prints a `https://<random>.trycloudflare.com` URL; nothing
      listens yet, which is fine: nothing posts before the send).
   2. Administrator: set the lead route to that URL (`PUT /admin/tenants/<tenant-id>/tripplanner-site/lead-route`,
      `{"lead_channel": "webhook", "lead_webhook_url": "<url>"}`; CIS checks it is a public https host).
   3. `node tools/uat/tp-lead-proof.cjs lead --channel webhook --slug <slug> --tenant <tenant-id> --agency "<name>"
      --webhook-port 8787`: it reads the master secret `tripplanner/dev/lead-webhook-key` in memory only, listens on
      127.0.0.1:8787, then opens the planner and sends.

   PASS = the POST carried a valid `X-AA-Signature` (tenant key, timestamp
   within 5 minutes), `X-AA-Contract: lead.submitted.v1`, the `Idempotency-Key` of the body, this run's lead id and
   traveller; the listener answered 200 and TripPlanner logged `lead_delivered` (channel webhook). Stop the tunnel and
   set the route back (`none`) afterwards.
3. **E-mail channel** (same TripPlanner-only tenant): Administrator sets the route to the shared E2E mailbox address
   (`{"lead_channel": "email", "lead_email": "e2e@e2e-mail.lumiguides.it.com"}`; SES receives only the recipients
   listed in AA-CIS-Infra `accounts/aa365/e2e_mailbox.tf`, and this one lands under `inbound/`), then `node
   tools/uat/tp-lead-proof.cjs lead --channel email --slug <slug> --tenant <tenant-id> --agency "<name>" --lead-email
   e2e@e2e-mail.lumiguides.it.com`. PASS = the mail in the E2E mailbox (`inbound/`) is to that address,
   Reply-To the invented traveller, its sender's display name is the agency's name (AA-TripPlanner-Web
   `leads.sender_address`), its text carries the lead id; and `lead_delivered` (channel email) is logged.
4. **AI sessions quota** (any synthetic agency with a TripPlanner plan): Administrator sets the override
   `tp.ai_sessions` = 0 with a reason and an expiry (`PUT /admin/tenants/<tenant-id>/entitlement-overrides/tp.ai_sessions`,
   `{"limit_value": 0, ...}`) and reads it back (`GET /admin/tenants/<tenant-id>/subscription`: the override is listed
   with limit 0); wait 30 s (the planner caches the quota per container). Then `node tools/uat/tp-lead-proof.cjs
   sessions-cap --slug <slug> --tenant <tenant-id> --agency "<name>" --quota-zero`. PASS = the chat turn of a new
   session answered `paused` / `budget` and TripPlanner logged `tenant_ai_sessions_stop` with reason
   `tenant_sessions_cap` for the tenant (and, the first time in the month, the agency notice `ai.allowance_used`, shown
   in the studio bell). Remove the override afterwards.

### X5: the B2B booking pipeline, end to end (AA-1355)

One script, `tools/uat/b2b-e2e.cjs` (pure parts in `tools/uat/lib/b2b-e2e.cjs`, unit tests
`tools/uat/tests/b2b-e2e.test.cjs` and, for steps 11 to 14, `tools/uat/tests/b2b-e2e-steps-11-14.test.cjs`), walks the B2B pipeline of the business owner's PR-33 on `pilot-rehearsal-01`
with synthetic suppliers only, and proves each step with a check. It costs 0 USD (no model, no paid API) and needs no
state from the other UAT scenarios: it makes its own lead, trip and proposal.

Fixtures (once): two FIT tours the agency can quote (no fixed departures), on two different synthetic DMCs (supplier
names start with `SYNTHETIC`, the mark Booking's E2E staff rules read):

- a **contract-priced** tour: priced from supplier rates (hotel / service components of synthetic supply, or a DMC
  package rate). On Dev, `0323168d-ad63-4003-aff7-57d7b9f7c70d` (DMC package of `TEST-000019`, sellable since S304);
- a **hand-priced** tour: an approved price list version that covers the trip dates, sellable, with its operating DMC
  (the trip plan's supplier) set to another synthetic DMC.

`tools/uat/b2b-fixture.cjs` prepares the hand-priced tour (pure parts `tools/uat/lib/b2b-fixture.cjs`, unit tests
`tools/uat/tests/b2b-fixture.test.cjs`):

1. `node tools/uat/b2b-fixture.cjs --plan` (read only, as the Booking E2E pricing maker): the candidate tours (a trip
   plan with no components, no fixed departure, not the contract tour, no operating DMC or a synthetic one, no other
   person's version waiting on the dates), the maker's synthetic DMCs and what is still missing.
2. `node tools/uat/b2b-fixture.cjs --apply`: through the Booking staff BFF as the E2E pricing maker only, it picks an
   active synthetic DMC the maker made (not the contract tour's), or creates one and stops (exit 6) until a second person
   activates it; then one price setup workbook (dry run first) sets the tour's operating DMC and drafts a hand price
   version (b2b, USD, today + 30 to today + 180 days, invented round amounts), and it submits the draft for approval.
   It writes `tools/uat/work/b2b-e2e/handoff.json` (`contract_tour`, `hand_tour`) and prints the tech lead's steps:
   the page URL and the one value per field to check.
3. The tech lead approves the version (Price setup, the tour's Versions tab, **Approve**) and makes the tour sellable
   (the trip plan page, **Make sellable**). `--apply` never approves, activates a supplier or makes a tour sellable.
4. Before a **late run** (`--days-ahead 14` to `29`, below): `node tools/uat/b2b-fixture.cjs --price-window --dry-run`
   (read only) and then `node tools/uat/b2b-fixture.cjs --price-window`. The `--apply` version starts at today + 30,
   so a late run's hand-priced tour has no price on its day (S307: 422 `aa_quote_refused` at step 2). This mode checks
   that a published version prices every date of today + 15 to today + 60 (Booking's `in_force` of the tour's versions;
   `--from-days` / `--to-days` change the window). When a date has no price:
   - the E2E pricing maker imports a workbook for that window (dry run first, same invented amounts, the operating DMC
     unchanged) and submits the draft;
   - the E2E pricing checker approves it with the diff it read. That is the second person root ADR 0006a A10e-2 allows
     on synthetic plans: the checker approves only the maker's versions.

   The new version wins on its own dates only, so the `--apply` version keeps pricing the later dates.

   The mode is idempotent: a covered window writes nothing, and a version of the maker already waiting on the window is
   approved instead of importing again. It stops (exit 5) when:
   - another person's version waits on those dates;
   - or the tour is not ready (not sellable, no synthetic operating DMC).

   The hand tour comes from `--hand-tour`, `UAT_B2B_HAND_TOUR` or the hand-off. The checker signs in (an e-mail code
   from `inbound-admin/`) only when it has a version to approve. The version stays published, like the `--apply` one.
5. Before the **agency-cancel walk** (a `--keep-case` run, below): `node tools/uat/b2b-fixture.cjs --cancel-tiers
   --dry-run` (read only), then `node tools/uat/b2b-fixture.cjs --cancel-tiers`. Booking reads a DMC's cancellation
   fee from the tiers of its newest published contract in force on the service day. This mode makes that contract
   carry the tiers on every date of today + 15 to today + 180 for the contract DMC (`--contract-dmc`, default
   `TEST-000019`). The default tiers are `--tiers 60:0,20:40,0:100` (`min_days:fee_pct`: 60 days or more 0 %, 20 to 59
   days 40 %, under 20 days 100 %). A published contract cannot change, so the mode adds one:
   - the Dev-only E2E administrator (`e2e-owner@`, A10h; the E2E pricing maker may not create a contract or write its
     terms) creates a draft copy of the contract in force on today + 55: the same title with " (cancellation tiers)",
     validity widened to the window, the same currency and wording. It writes the full terms (every value of the copied
     contract, with the tiers) and the copied DMC commercial rules;
   - the E2E pricing checker publishes it (A10e-3: contracts of the maker's synthetic supplier; it wrote nothing on the
     draft, so it is the second person).

   The new contract has no rates, so the older contract keeps pricing. It answers the tiers, payment terms and
   commercial rules from then on. Guard (exit 5, before the first write and again before the publish): the DMC's name
   starts with `SYNTHETIC`, the E2E pricing maker made it, it is active, and every contract written belongs to it.
   Each write is pinned to those ids. Run again: nothing is written when the tiers are already in force; a draft of an
   earlier run is completed instead of a second one. It prints the contract id and tiers Booking finds on today + 55.
   The contract stays published.

The agency-side check (the tour quotable through `GET /bff/aa/products/<id>`) can only pass once the tour is sellable:
that is step 1 below.

Then, from a root checkout with the UAT tools set up (`bash tools/uat/setup.sh`) and the VPN off:

1. `node tools/uat/b2b-e2e.cjs --check --contract-tour <id> --hand-tour <id>`: the sign-ins (agency owner, Booking E2E
   staff writer, Booking E2E finance reader), the pilot guard and the supplier guard; it writes nothing. Step 10 of a
   `--run` signs in three more Booking identities (the E2E pricing maker and checker, the E2E administrator), each with
   an e-mail code from `inbound-admin/`. REFUSED (exit
   5) names the fixture that is missing.

   `--tour <contract> --tour <hand>` names the two tours instead of the two flags. **Tour scope** (AA-1467, every mode
   but `--cleanup`): each tour is a SYNTHETIC plan (the supplier guard) or a plan of the pilot rehearsal set (the
   AA-1471 set, read by the E2E administrator from `GET /booking/rehearsal-set`) that nothing blocks. A plan of the set
   that its fence still blocks (`real_operating_dmc`, `real_component`, `real_package`, `real_price_version`) and a set
   that cannot be read refuse the run (exit 5). The preflight also checks the first half of the **mail rule** (check
   `mail-recipients-pre`: every DMC of the run is SYNTHETIC and every address it has is on the E2E mail domain, or it
   has none) and walks every JSON leaf and key the agency read so far for the DMCs' names (check `no-dmc-name-pre`: each
   name as written and without the `SYNTHETIC` mark, any case).

   `--set-synthetic-dmc-email` (or env `AA1411_DMC_EMAIL=1`), with `--run` or `--check`: after the supplier guard, the
   E2E administrator gives each tour's synthetic DMC an address on the E2E mail domain
   (`dmc-sup<n>@e2e-mail.lumiguides.it.com`, skipped when it already has it), so Booking mails its supplier requests
   (to the staff notify inbox on Dev) with the DMC's answer link; a DMC with no address gets `mail_status` `no_email`
   and no link. It is the only write a preflight may make. The write guard lets
   `PATCH /api/booking/suppliers/<TEST-code>` through only after its own read of that supplier shows a company name
   starting with `SYNTHETIC`, and only for a body of exactly `{ "contact_email": "<address on the E2E mail domain>" }`;
   any other key, domain, method or path, a supplier it cannot read, or a request from a context without that read,
   is refused (fail closed).
   **One person from the planner to the case** (AA-1443): send a trip with `UAT_REH_TRAVELLER_EMAIL=<address on .invalid>
   UAT_REH_LEAD_NAME=<invented name> node tools/uat/dryrun.cjs --only REH-06 --include-writable`, read the trip id of the
   new card on the agency's pipeline, then run `--run --keep-case --crm-trip <trip id> --lead-email <the same address>`.
   Step 1 then takes over that trip instead of making a client. It refuses a trip that did not come from the planner, is
   past Inquiry, belongs to another member, has more than one traveller, or whose traveller has another address.

2. `node tools/uat/b2b-e2e.cjs --run --contract-tour <id> --hand-tour <id>` (or the env `UAT_B2B_CONTRACT_TOUR` /
   `UAT_B2B_HAND_TOUR`, or `tools/uat/work/b2b-e2e/handoff.json`): about 15-25 minutes, most of it waiting for
   `crm_booking_sync` and Booking's jobs. `--days-ahead <n>` (default 120, 14 to 330) moves the trip start; below 30 the
   run is a late booking (AA-1361 proof: one full invoice; run the fixture's `--price-window` first, fixture step 4). Its cleanup cancels inside the cancellation fee window, so
   the synthetic agency's monthly settlement draft may carry the fee line afterwards (a draft, never issued for the
   synthetic agency).

   `--keep-case` (with `--run` only; refused with `--check` or `--cleanup`): the run stops after step 9 (the client
   accepted, the deposit recorded, AA confirmed the hold, Booking issued its per-booking invoice), skips steps 10 to 14
   (no supplier booking, bill, payout, reconfirmation or cancel on the case) and its own cleanup, and hands the confirmed case to a walk that needs
   one (the AA-1416 agency-cancel walk: dry run, cancel, DMC confirmations, the contract mismatch tile, and since AA-1426 the
   confirmed DMC fee billed as its own line on the agency's settlement draft, with AA's net on the case; run fixture
   step 5 `--cancel-tiers` first, so the contract DMC's line has a fee tier). It prints and
   writes to `report.json` (`kept_case`) and to `tools/uat/work/b2b-e2e/kept-case.json` (600) the trip case id and
   code, the CRM trip id, the departure, the per-booking invoice and the two DMC lines (each DMC's code and id and its
   confirmed supplier request; supplier bookings only if someone ran Generate). Ids, codes and dates only. Pick
   `--days-ahead` inside a paid tier of both DMCs' contracts when the walk needs a fee (for example `--days-ahead 40`
   for a 20-59 day tier). The run stays owed in `state.json`, so after the walk `node tools/uat/b2b-e2e.cjs --cleanup`
   cleans it; the next `--run` would clean it too, so run the walk first. The cleanup works on a case the walk already
   cancelled: a trip already cancelled is not cancelled again, requests the booking cancel withdrew (or that end while
   the cleanup runs) are not leftovers, the invoice Booking voided passes, and `kept-case.json` is removed once its run
   is clean. A `--keep-case` run that stops before its hand-off is cleaned at its end as usual.

| Step | What is checked |
|---|---|
| 1 | The agency lead and its trip: an invented client (an address on `.invalid`, a phone from the Ofcom drama range 020 7946 0xxx), at Inquiry, then Proposal |
| 2 | A builder proposal with both tours, quoted live by AA, priced, published and sent |
| 3 | The hold (the client page's "Check availability") |
| 4 | Booking's supplier requests: exactly one per DMC, every supplier synthetic, both tours asked, no traveller name, address or phone in a request or its items (the e-mail is built from the same fields), before acceptance. Every read of the desk list asks `include_test=true` (Booking hides a test agency's requests by default; the first run of 06/12/2026 saw none without it) |
| 5 | The E2E staff writer records "confirmed" for the hand-priced tour's DMC and "confirmed at a new net" (+20 %) for the contract tour's; the last answer makes a final quote |
| 6 | The CRM: AA's final price applied (provisional to final, direction higher, the change equal to the contract line x 20 %: same margin), the owner's bell, and the price update notice both where the bell leads (the trip page's builder row, check `notice-builder`) and in the header of the version's builder page (`notice-builder-page`), each with the direction its live read gave |
| 7 | No supplier name, id, code, request code, supplier reference, supplier net or Booking-internal field in any agency-facing JSON of the run (every BFF and client-host answer, leaf by leaf) or on the agency's and the client's screens |
| 8 | The client accepts (typing the lead's name); the agency records the deposit; the trip is booked and `crm_booking_sync` confirms the hold. Then the customer-data filter again, as a deciding check: no traveller name, address or phone in any supplier request (every status) or its items, in the supplier gate's holds, or in Booking's confirmation and vouchers of the booking (one it cannot read is a warning naming it) |
| 9 | Booking's per-booking deposit invoice, issued today, with terms from the DMC contract or the AA default; the B2B desk's supplier requests (filter All, the request code in the tab's search box `q`, so the row is found among any number of test rows) list the answered request. **Late run** (`--days-ahead 14` to `29`, AA-1361): ONE per-booking full invoice instead (check `full-invoice`), no deposit or balance invoice next to it, due before the departure |
| 10 | The supplier payout gate (AA-1362), on the run's own trip case: the A10h E2E administrator generates the case's supplier bookings (one for the contract tour's DMC package and one for the hand-priced tour's operating DMC, booked whole; S307), the A10e staff writer requests and confirms one of the contract tour's DMC, the A10e-6 pricing maker enters that synthetic supplier's bill (a full bill, number marked `SYNTHETIC`), the pricing checker approves it, and the administrator tries to pay it while the agency has not paid AA. The bill's gate must read blocked, `agency_balance_unpaid`, with Pay off, and the payout attempt must be refused 409 `agency_balance_unpaid`. The attempt is dated 30 days ahead, a day Booking refuses only after the gate, so a wrong gate fails the check without recording a payout |
| 11 | Pre-trip reconfirm (AA-1363 T-7; AA-1467): the A10e staff writer requests and confirms the other DMC's booking (step 10 confirmed one), then the A10h E2E administrator records each DMC's reconfirmation; the case's readiness lists no blocker. A reconfirmation before the window (start date minus `supplier_reconfirm_days`) is recorded and counts from then: the check names the day |
| 12 | The voucher release (`booking.b2b.v1` 1.22): the agency paid AA a deposit only, so the staff preview (`format=json&preview=true`) says `waiting` for `payment`, and for `date` while today is before the first service day minus `days_before`; never for `suppliers` or `cancelled`. The download (no preview) is refused 409 while it waits; the agency's vouchers read joins the walks. The vouchers themselves come only after the full payment and within the release days, which a rehearsal booked at least 14 days ahead never reaches |
| 13 | The completion gates: the case is live and ready, every DMC booking reconfirmed, the CRM trip booked on the plan's start and end dates. Only the travel dates are then left before Booking's case lifecycle moves the case to `on_trip` and `completed` (the day after the end) and the CRM date rule moves the trip; a rehearsal books months ahead, so the moves themselves are not made |
| 14 | The agency cancels for its client (AA-1416): the CRM cancel (reason `client_request`, the agency's own charge to its client waived), Booking cancels the booking and asks every DMC to cancel, the A10h administrator records each DMC's confirmation with its contract fee (0 when the contract gives none). Booking's staff read (`b2b-desk/bookings/<ref>/cancellation`) must show every run DMC asked and confirmed, all SYNTHETIC, the agency charged at least the DMC fees, nothing waived on AA's side, and AA's net 0 or more: AA absorbs nothing. Far ahead the fees are 0; a run inside a paid tier (fixture step 5, `--days-ahead 40`) proves a fee passed on |
| mail | The mail rule, live half (check `mail-recipients`): every supplier request mail of the run and every DMC cancel told by e-mail went to the staff inbox (`redirected`) or to a SYNTHETIC supplier whose every address is on the E2E mail domain; a supplier whose addresses cannot be read fails a mail that was not redirected |
| 7 (end) | The step 7 walk again over every agency-facing answer of the run, and the DMC-name walk (check `no-dmc-name-run`: every JSON leaf and key, each DMC name as written and without the `SYNTHETIC` mark, the names of every DMC step 14 asked included) |
| C | Cleanup: the booked trip is cancelled (charge waived) and its unpaid invoice voided; step 10's bill is cancelled (any payout a wrong gate let through is voided first) and its confirmed supplier bookings cancelled (step 10's and step 11's; step 14's DMC confirmations usually cancelled them already, and a trip step 14 cancelled is not cancelled again); a trip that never booked has its proposal withdrawn (the CRM releases the version's Booking hold) and is marked Lost. Booking then withdraws the supplier requests only that hold needed (reasons `hold_released` / `booking_cancelled`); the run waits for that and falls back to a staff withdraw (synthetic only) for what is still live. A fallback after the hold end was asked fails the check `cleanup-requests` of the run. Each step is best effort and each run's cleanup counts its writes from zero |

PASS = exit 0 and the last line `B2B E2E PASS: <n>/<n> checks passed`. The report (`report.json`, ids and amounts only)
and five screenshots (the agency's price update notice on the trip page and on the builder page, the Booking B2B desk,
the deposit invoice, the supplier bill's payout gate) go to
`tools/uat/work/b2b-e2e/<time>/`. The run never asserts a free cancellation (that guard is being removed). A run that
stopped half way is cleaned at its end. Each run starts from a fresh state; a run whose cleanup left something stays
owed in `state.json` (`unclean`, with what is left), the next `--run` first retries it (its leftovers only warn there)
and `--cleanup` retries every owed run (its leftovers fail). A `--keep-case` run is the exception: it ends with its
case kept and owed, and `--cleanup` cleans it after the walk.

### X6: owner approval and two-person walks (AA-1158, AA-1189, AA-1148, AA-1429)

`node tools/uat/owner-walks.cjs <step>` (rules in `tools/uat/lib/owner-walks.cjs`, unit tests
`tools/uat/tests/owner-walks.test.cjs`) proves the supplier bank account approval and its payout lock, the content and
operations role's pending supplier, the business owner's own price version, two-person content publishing and the
Content Team's send for approval. Synthetic
records only. A step is a dry run unless `--run` is given, prints PASS or FAIL per check and writes a JSON file under
`tools/uat/work/owner-walks/`. Exit 0 PASS, 2 FAIL, 5 refused before any write, 6 a person does the next step (printed).

| Walk | Steps in order | The person's part |
|---|---|---|
| Bank account (AA-1158) | `bank-bill` (only when no approved synthetic bill exists), `bank-enter`, then `bank-lock` within 24 h, `bank-cleanup` | The business owner, or the tech lead as the fallback, approves the account between `bank-enter` and `bank-lock`. Booking refuses every E2E approver (bk-071) |
| Pending supplier (AA-1158) | `supplier-pending`; `supplier-cleanup` only when that run was interrupted | None |
| Own price version (AA-1189) | `price-self` is refused for every E2E identity; `price-verify --version <id>` after the business owner approved her own synthetic version | The business owner approves it herself; a second person withdraws it |
| Content Team sends, owner publishes (AA-1429) | `content-save`, `publish-checks --paid`, `content-submit`, `content-publish-refused`, `owner-publish --paid` | None. The Content Team identity (root ADR 0006a A10i, built-in `content` role) saves and sends the synthetic tour's draft; its own publish is refused 403 (on Dev by the E2E read-only cap; the approval rule shows as the draft's `publish_refusal = approval_required`); the E2E owner publishes |
| Two-person publishing (AA-1148) | `publish-on --ack-person-turns-off`, `publish-refused`, `publish-checks --paid`, `publish-verify`, `publish-cleanup` | A second administrator publishes the synthetic tour (`publish-second` is refused while the E2E content lead is read-only in CIS) and approves turning the switch off again |

The business owner's add and lock right (AA-1110) has its own script with the same rules, dry run and exit codes:
`node tools/uat/staff-add-lock-walk.cjs <step>`. It signs in as the Dev-only E2E business owner (root ADR 0006a A10j,
`signin.cjs` identity `cis-business-owner`), never as the business owner. The account exists only after the order in A10j
("Cross-app") is done; until then its sign-in is refused.

| Walk | Steps in order | What to do after |
|---|---|---|
| Add and lock staff (AA-1110) | `people` adds a SYNTHETIC Content Team person without an invitation, then locks, unlocks and locks that person | None. The person stays in the directory, locked |
| Lock an administrator (AA-1110) | `admin-lock` locks `e2e-cis-admin@`; its own unlock is refused | At once: the E2E owner (`cis-owner`) enables `e2e-cis-admin@` on Platform > Staff. Until then every check that signs in as `cis-admin` fails |

Test suppliers have `TEST-` codes. Before AA-1489 (30/12/2026) the same digits followed `SUP-`; a `SUP-` code now names
a real supplier. The default supplier is `TEST-000018`, not `TEST-000019`. The E2E owner changed the contact e-mail of
`TEST-000019` on 15/12/2026, so Booking refuses the approval of an account that identity enters for 30 days. An account
of `TEST-000019` that is pending or locked would also fail step 10 of X5, because the bank lock is checked before the
agency payment.
While two-person publishing is on, it applies to every tour and supply text on Dev, not only to the synthetic tour.

- **Paid job on publish.** Publishing the synthetic tour queues a paid atomize job. `publish-second --run` therefore needs
  `--paid`. A person who publishes the tour in this walk queues the same paid job, so count it before asking them.
  `owner-publish --run` (AA-1429) needs `--paid` for the same reason.
- **After an interrupted run.** Run `bank-bill` again: it approves the bill the first run left. Or run `bank-cleanup`: it
  finds every open bill of the walk in Booking by supplier, bill number (`SYNTHETIC-E2E-WALK-…`) and maker.
  `supplier-cleanup` finds a leftover supplier the same way. Neither depends on the state file.
- **Turning the switch off.** `publish-cleanup` proposes Off only when the state file shows that `publish-on` approved the
  version now in force. It exits 6 until the switch is off, on a dry run too.

## LLM spend cap

Cap 10 USD, estimate 2-4 USD (system audit S278, section 4). The infrastructure cost does not change.

| Stage | Calls | Estimate (USD) |
|---|---|---|
| T2 rewrite | 3 tours | 0.3-0.9 |
| T7 topic slate | 1-2 refreshes | 0.5-1.5 |
| T9 blog + LinkedIn + Facebook | 3 pieces | 1.0-1.5 |
| TripPlanner chat | 3 turns | 0.03-0.07 |
| Narration and embeddings | a few | < 0.05 |
| CRM AI draft | 1 | < 0.01 (0 on the stub model) |
| Budget probes (X1) | refused | <= 0.05 |

- **Stop rule:** read the running total after steps 3, 4 and 5: every CIS ledger row of the window, shadow rows
  included, plus the CRM's `crm.llm_call` of the tenant. Above 6 USD, stop and ask the tech lead; never pass 10 USD.
- **Report per stage** from the CIS ledger (read through [ECS exec and S3](ecs-exec-s3-mediated.md), container
  role `cis_app`):

  ```sql
  SELECT coalesce(app, quality_signal->>'app', 'cis') AS app, stage, status,
         coalesce(is_shadow, quality_signal @> '{"shadow": true}') AS shadow,
         count(*) AS calls, round(sum(coalesce(cost_usd, 0)), 4) AS usd
    FROM shared.llm_call_log
   WHERE tenant_id = '<tenant-id>'::uuid AND created_at >= '<run-start>'::timestamptz
   GROUP BY 1, 2, 3, 4 ORDER BY usd DESC;
  ```

  `<tenant-id>` is the id of `pilot-rehearsal-01`; `<run-start>` is the time step 1 began. Report the rows of the same
  window without a tenant id as one "untagged" line (step 0 made sure no other paid run shares the window). Shadow
  rows are billed A/B calls (CIS migration 319): they count toward the cap and the stop rule. Rows written before 319
  have `app` and `is_shadow` NULL, hence the `coalesce` from `quality_signal`. The CRM's draft spend is on
  **Settings › AI** (ledger `crm.llm_call`, `cost_usd_est`) and is added to the total.

## Teardown

Run after X3, in this order. Each CIS write below is an administrator's (see [Identities](#identities)); the approval
of an erasure apply is a person's. The evidence folder records each result.

1. **Marker tenant out of pilot mode (step 12b).** Tenant 360 › Subscription › **End pilot** (or the route) as in
   [onboarding Step 8](pilot-agency-onboarding.md#step-8-leave-pilot-mode). Then step 12b's check. The marker has
   no CRM agency (no add-ons); for a real pilot the CRM agency stays real after this step (gap G9), so ending before
   offboarding is safe.
2. **Marker tenant removed.** `pilot-rehearsal-01-marker` is `kind` agency with `is_canary` false: a non-synthetic
   tenant that root ADR 0019 d16 does not allow on Dev once it is no longer the pilot. Soft offboard it (`POST
   /admin/tenants/<tenant-id>/offboard`, reason "pilot rehearsal teardown"), then erase it with the `data_erasure` job:
   `POST /admin/job-runner/erasure/run` with `subject` tenant (DRY RUN by default), the tech lead approves the DRY RUN
   fingerprint, then the apply ([DSAR erasure runbook](../../legal/dsar-erasure-runbook.md)). The apply refuses a tenant
   offboarded less than the setting `cis.erasure.tenant_retention_days` (Platform › Settings) ago; until then the offboarded marker stays, and the README
   names the date of the apply.
3. **`pilot-rehearsal-01` is kept** as a synthetic fixture (`kind` demo, `is_canary` true) for the next rehearsal and
   for G1, with its CRM agency and E2E members. Its budget override (X1) is removed and its CRM AI budget restored. If
   the tech lead decides otherwise, offboard it like the marker (CIS offboard, CRM **Settings › Data** leave) and list
   it in the README.
4. **Channel posts taken down.** Every WordPress post of step 4b is removed by the agency owner in the studio (**Remove
   post**, `DELETE /v1/publish-log/<publish-id>`), and the Facebook test Page post likewise; the publish log shows each
   as unpublished. Then close the WordPress test window (Infra `docs/runbooks/test-wp-window.md`).
5. **Booking fixtures.** The seeder rows of steps 8-11 and X3 are synthetic and stay, tagged by their run id; cancel any
   still-open synthetic hold so it does not block the next run.
6. **CRM and TripPlanner records stay on purpose.** The takes of steps 6 and 8 (`REH-06`: one guest trip and one
   hand-off; `REH-08a`: one price check and one booking, which add a new traveller and a trip at Proposal) and their dry
   runs write synthetic records (travellers on `example.invalid`) to the kept fixture `pilot-rehearsal-01`. They stay
   as evidence of the run, like the Booking seeder rows, and have no cleanup step; the README counts them. An agency
   setting a take changed for its run (the CRM Book now switch, the CRM AI budget) is put back in the same run.
7. **Final read (read only):** step 0 checks 3 and 5 again (job tables idle, pilot slot free) and the spend total.
   Then the marker's Booking partner: if `bk_tenant_pull` projected the marker, its `booking.b2b_partners` row (by
   `tenant_id`) must read `status` `suspended` within about five minutes of the offboard; no row is also a PASS (never
   projected). Read it on the Booking admin's agency list (A10a, read only) or with a SELECT through the DB Migrate
   `mode=run-script` (`booking.*` needs the master; ECS exec's `cis_app` cannot read it). A row still `active` is a
   FAIL with its fixing issue in the README.

## Evidence

One folder, `docs/audits/<date>-S<nnn>-pilot-rehearsal/`, with a README table: step, PASS or FAIL, evidence file, and
for each FAIL the issue that fixes it. Screenshots at 1440 and 390 px, light and dark, with assertions and zero console
errors. The root repo is public: no account ID, e-mail address, tenant personal data, tour or piece text; name records
by the first 8 hex characters of their id.

## Gaps

Each gap below is a step that needs a new spec, script or rule. G2, G2a, G9, G12 and G13 are in the
[onboarding runbook](pilot-agency-onboarding.md#gaps).

| ID | Step | Repo | Proposal |
|---|---|---|---|
| G1 | 1, 2, 7-11 | AA-CIS-App, AA-Partner, AA-CIS-Infra | **Closed (AA-1086, S279)**, see [Fixtures](#fixtures). A rehearsal fixture: CIS `e2e_fixtures rehearsal-tenant` enqueues the saga (`demo`, both add-ons, DRY RUN first) and the CRM seed gets a `pilot-rehearsal-01` agency under that id with owner and agent members whose E2E users (`crm_e2e_users.json`, `crm_dev_identity.py e2e-users --write-secrets`) let every CRM and portal spec run on it |
| G3 | 3, 4 | AA-Partner | A studio rehearsal spec (portal project, opt-in): brand import from an invented .docx, adopt, Rewrite, DOCX export, topic refresh timing, angle, blog and LinkedIn, viewer edit; paid steps behind an explicit switch |
| G4 | 4b | AA-Partner | A publish spec: connect, publish, put back, move to draft on the WordPress test site (checks `/wp-json/` first) and post and remove on the Facebook test Page |
| G5 | 5, 6 | AA-TripPlanner-Web, root `tools/uat` | **Partly closed (AA-1086, S279)**: `REH-05`, `REH-05.m` and `REH-06` run live on the agency's planner (theme, search, tour X, reorder at 390 px, three chat turns, send with a double click). They run headless by default; each records `meta.waf` (`headed`, the count of the web ACL challenge proofs), and a read-only preview passed the silent challenge headless. A headed take: `UAT_HEADED=1` (needs a display). Open: the CRM pipeline read after step 6 |
| G6 | 9 | AA-Booking (+ ADR 0006a amendment) | Widen A10e staff to voucher issue, purchase order send and supplier bill on synthetic agencies, with a `writes.spec.ts` test each |
| G7 | 11 | AA-Booking | A seeder option for an overdue synthetic invoice and a test that a hold is 409 until the payment is approved |
| G8 | 12 | AA-CIS-App (+ ADR 0006a amendment), AA-TripPlanner-Web, AA-Partner | One opt-in script or spec for X1: either an A10b amendment for the `ai.budget_usd_monthly` override on synthetic tenants, or an administrator's step (see [Identities](#identities)), then the three refusals read back from both ledgers. Until then X1 items 2-3 (studio and planner refusals) are hand steps in the override window, and step 12 does not PASS on the CRM probe alone |
| G10 | 2 | AA-CIS-Infra, AA-Partner | Only if G1 is not taken: an owner recipient in `studio_invitees` and a phase 2 owner mode that stores the new password and authenticator secret in Secrets Manager |
| G11 | X3 | AA-Partner | Let `aa-cancel.spec.ts` accept a seeder run for another synthetic agency (today it requires the CRM E2E agency) |
| G14 | 6b | root `tools/uat` | **Closed (AA-1116, S284)**: `tools/uat/tp-lead-proof.cjs` (see [X4](#x4-lead-channels-and-the-ai-sessions-quota-aa-1116)) sends one lead through the webhook, e-mail or CRM channel and checks the signature, Reply-To and sender name, and stops a new AI session at a quota of 0 |
| G15 | 7 | AA-Partner | A test that a discount above the agent's limit opens the owner's approval task |
| - | X2 | AA-Partner, all | The CRM handler for `tour.discontinued`: AA-1093 |
