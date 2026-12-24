---
id: OPS-03-customer-erase
title: Erase one traveller's data in Booking and TripPlanner
description: The Booking and TripPlanner erase commands of a data-subject erasure (GL-28) - DRY RUN with a plan hash, the apply of exactly that plan, then a verification.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-booking-api, tripplanner-lambda, aa-cis-dev-db]
last_reviewed: 2026-12-24
review_every_days: 90
last_tested: 2026-12-24
tested_where: dev-acc2
tested_evidence: "docs/audits/2026-12-24-S321-session/gl28-erase-drill/README.md (Booking and TripPlanner DRY RUN, apply, verify on synthetic subjects)"
related: [SEC-04-dsar, OPS-03-tenant-restore, OPS-05-ecs-exec, AA-1443, AA-1093, AA-839]
---

# Erase one traveller's data in Booking and TripPlanner

This page is section 3 step 4 of the [data-subject request runbook](../../legal/dsar-erasure-runbook.md) for the two
app schemas: each app erases its own rows with its own command, as its runtime role, on the full row ids of the
section 2 lookup. The address, name or phone never goes into a command, a log or a work item: the commands take ids
only and print ids, codes, counts and hashes.

Both commands follow the [DRY RUN procedure](../../../skill/aa-cis-schema/references/destructive-ops.md): a DRY RUN
that changes nothing and prints rows per table and a `plan_hash`, the tech lead's approval of those counts, then the
apply of exactly that plan (the command recomputes it in one transaction and changes nothing when the hash differs),
then a verification. Each statement must touch exactly its planned rows, or the transaction rolls back.

| App | Command | Subject | Run record |
|---|---|---|---|
| Booking | `python -m app.retention.subject_erase` in the API container (ECS Exec, role `booking`) | `--trip-case` (`bk_trip_cases`), `--inbox-event` (`bk_inbox_events`, the customer) | one `booking.audit_logs` row per run (actor `system:bk_subject_erase`) |
| TripPlanner | job kind `tp_traveller_erase` through the jobs Lambda `enqueue` op | `customer_ids` (`tp_customers`), `account_ids` (`tp_traveller_accounts`), `trip_ids` | the `tripplanner.job` row (payload ids, result counts) |

## What each command changes

**Booking redacts and never deletes** (trip cases and money rows are history, DM-7.1): trip case notes and inquiry
snapshot, status notes, supplier booking notes, check contacts and notes, the hand-off inbox payload (retention
allowlist), and the notifications and audit rows of the subject. **Manual**: the archived customer invoices, items and
payments of a b2c case live in the owner-only `booking.retired_b2c_record`, which role `booking` cannot read; the plan
lists it as action `manual` (the number of b2c cases) and the reviewed bk_owner run-script of DSAR runbook section 3
step 4 sets their personal keys to `[erased]` (amounts, numbers and `retain_until` kept). Kept and counted: trip case
versions, the cases' agency holds, and the agency invoices issued or paid for them (accounting fields stay).

**TripPlanner deletes** the trips' events and drafts, the sessions of the customers and accounts, and the customers no
other session links; it rebuilds the trips' outbox payloads (ids only, the row kept for AA-Booking's dedupe) and
replaces a traveller account's `sub` with `erased:<id>`. A trip-only run keeps the session and the customer.

Neither app holds a legal hold: holds live in the CRM (`crm.legal_hold`, scopes `traveler` and `trip`). Neither
TripPlanner nor the traveller side of Booking holds an issued invoice of the traveller.

## Before you start

1. Account check: `aws sts get-caller-identity --profile aa365-sso` shows acc2. Abort on any other account.
2. The section 2 lookup of the DSAR runbook is done and its ids are in the work item.
3. **Legal hold check.** In the CRM admin, the agency's legal holds list shows no active hold of scope `traveler` or
   `trip` for this person or their trips. An active hold: stop, record it in the work item, ask the tech lead.
4. The pre-erasure snapshot of DSAR runbook section 3 step 3 exists.

## Booking

Open a shell in the Booking API container with the ECS exec helper ([ECS exec runbook](ecs-exec-s3-mediated.md),
service `aa-booking-dev-api`), then:

1. **DRY RUN** (changes nothing; one `subject.erase_dry_run` audit row):

   ```bash
   python -m app.retention.subject_erase --trip-case <case id> --inbox-event <inbox event id>
   ```

   Expected: `"status": "ok"`, the resolved `trip_case_ids` and `inbox_event_ids`, `rows` per table and a
   `plan_hash`. A case of an agency other than the subject's: stop and check the lookup. Record the counts and the hash
   in the work item; the tech lead approves them.
2. **Apply** (one transaction). It needs the Booking API task's erasure apply switch `TENANT_ERASE_APPLY_ENABLED`
   (AA-CIS-Infra `booking_tenant_erase_apply_enabled`, default `"false"`, shared with the tenant erasure): set it to
   `"true"` for the approved window (Terraform apply and a new Booking task revision, then open the shell again) and
   back to `"false"` after step 3.

   ```bash
   python -m app.retention.subject_erase --trip-case <case id> --inbox-event <inbox event id> --mode apply --expect-plan <plan_hash> # WRITE
   ```

   Expected: `"status": "ok"`, every redact table with `rows_after` 0, and a `subject.erased` audit row. Refusals change
   nothing: `plan_changed` (rows moved since the DRY RUN: run a new DRY RUN and get it approved), `dry_run_missing`,
   `apply_disabled` (the switch is off), `pilot_refused` (outside prod, a case of the pilot agency or of an agency CIS
   does not hold), `not_synthetic` (outside prod, an agency CIS does not mark synthetic, a b2c case, or no agency case
   at all: Booking has no synthetic marker for a b2c traveller), `unknown_subject`.
3. **Verify**: the same ids with `--mode verify`. Expected: `"status": "ok"`, `rows_left` 0.
4. **Archived money rows**, only when the DRY RUN listed `booking.retired_b2c_record` (action `manual`) with rows
   above 0: the reviewed AA-CIS-Infra run-script of DSAR runbook section 3 step 4 (DB Migrate `mode=run-script`, the
   master login, `bk_owner`) for the archived invoices of those b2c case ids, under the same approval. Expected: the
   affected counts equal its own DRY RUN; the verification lookup of DSAR runbook step 7 finds their personal keys
   `[erased]`.

## TripPlanner

Invoke the jobs function `aa-tripplanner-dev-jobs` with the `enqueue` op, the way the AA-TripPlanner-Web
`docs/jobs-runbook.md` shows for the tenant kinds; the answer carries the job's result.

1. **DRY RUN** payload:

   ```json
   {"op":"enqueue","kind":"tp_traveller_erase","payload":{"customer_ids":["<id>"],"account_ids":["<id>"],"trip_ids":[]}}
   ```

   Expected: job `succeeded`, `result.status` `ok`, `rows` per table and `plan_hash`. Record them; the tech lead
   approves.
2. **Apply** payload (add `"dry_run":false,"expect_plan":"<plan_hash>"` to the same ids). It needs the jobs
   function's erasure apply switch `TENANT_ERASE_APPLY_ENABLED` (AA-CIS-Infra
   `tripplanner_jobs_tenant_erase_apply_enabled`, default `"false"`, shared with the tenant erasure): `"true"` for the
   approved window, `"false"` again after step 3. Expected: `result.status` `ok`, every table with `rows_after` 0, and
   `trips_resolved` (the trips of the subject's sessions, fixed before the first write). Refusals change nothing and
   set `attention: true`: `apply_disabled`, `dry_run_missing`, `plan_changed`, `pilot_refused`, `not_synthetic`
   (outside prod, a tenant CIS does not mark synthetic, or no row with a tenant), `tenant_markers_unknown` (outside
   prod, a row without a tenant, a tenant no CIS view marks, or no readable marker view).
3. **Verify** payload (the same ids with `"verify":true`, plus the apply's `trips_resolved` as `trip_ids`: the
   sessions that led to them are gone). Expected: `result.status` `ok`, `rows_left` 0.

## After both apps

Continue with DSAR runbook section 3: the CIS part (step 4b), the Cognito user (step 5), the S3 check (step 6), the
verification lookup (step 7), the snapshot delete (step 8) and the record (step 10).

## Dev drill (go-live gate GL-28)

On Dev, run both apps on synthetic data only (never real data): DRY RUN, apply, verify in each app, with the counts
before and after from the reports. Outside prod both apps apply only to rows of agencies (Booking) and tenants
(TripPlanner) that CIS marks synthetic, so the apply drill uses a traveller of a synthetic tenant and agency (for
example a trip planned in the synthetic E2E tenant and handed to Booking as a b2b case of the synthetic E2E agency).
The consent-test subject of DSAR runbook section 5 holds a b2c Booking case: its Booking apply refuses
(`not_synthetic`) outside prod, so it stays a DRY RUN subject. Record the run ids, job ids, plan hashes
and counts as the GL-28 proof in `docs/ops/go-live/checklist.yaml`.

### TripPlanner drill subject (synthetic traveller seed)

No real traveller of an agency tenant can be made by hand (the agency planner signs the tenant assertion), so the
TripPlanner drill makes its subject with the Dev-only job kind `tp_synthetic_traveller_seed` (AA-TripPlanner-Web
`docs/jobs-runbook.md`). It runs only where `ENVIRONMENT` is dev, test or local (anything else, unset included, is
refused), refuses the AA-hosted tenant, the pilot and any tenant CIS does not mark synthetic, and writes synthetic
values only.

Prerequisites: the CIS migration that adds `is_synthetic` to `catalog.v_tenant_tripplanner_v1` is applied (contract
tenant.entitlements.v1 1.15; TripPlanner reads its markers there) and the AA-TripPlanner-Web change that reads it is
deployed. The E2E tenant (`41ea21ee-77ee-5474-bd6d-aa738d2da990`; its slug is in CIS Tenant 360) must have a
TripPlanner subscription and `is_canary` true in CIS, and must not be the pilot.

1. **Seed** (same `enqueue` invoke; the `seed_key` names the subject, the same key again creates nothing):

   ```json
   {"op":"enqueue","kind":"tp_synthetic_traveller_seed","payload":{"tenant_id":"41ea21ee-77ee-5474-bd6d-aa738d2da990","seed_key":"gl28-drill"}}
   ```

   Expected: `result.status` `ok`, `customer_id`, `session_id`, `trip_id`, and `created` 1 customer, 1 session,
   1 draft, 2 events (all 0 on a repeat).
2. **DRY RUN** with `{"customer_ids":["<customer_id>"]}`: rows customers 1, sessions 1, drafts 1, events 2, outbox 0.
3. **Apply** in the approved window (switch `"true"`, then `"false"` again), with the DRY RUN's `plan_hash`.
4. **Verify** with the same `customer_ids`, `trip_ids` = the apply's `trips_resolved`, `"verify":true`: `rows_left` 0.
