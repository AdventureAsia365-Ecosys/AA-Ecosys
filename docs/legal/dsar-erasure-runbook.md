---
id: SEC-04-dsar
title: Data-subject requests and erasure runbook
description: How to answer a traveller's access or deletion request and erase a tenant after offboarding, across Booking, TripPlanner, CIS, Cognito and S3, under the DRY RUN procedure; the tenant part was drilled on Dev end to end, the traveller part on one synthetic agency traveller (2026-12-27).
type: how-to
status: draft
owner: nghiep
audience: [engineer, cio]
applies_to: [aa-booking, tripplanner-lambda, aa-cis-worker, ecosystem]
last_reviewed: 2026-12-27
review_every_days: 90
last_tested: 2026-12-27
tested_where: dev-acc2
tested_evidence: docs/audits/2026-12-27-S325-session/gl28-e2e-drill/README.md
related: [SEC-04, SEC-04-retention, SEC-04-consent-query, SEC-04-dpa-agreement, AA-839, AA-825, AA-877, AA-1093]
---

# Data-subject requests and erasure runbook

> [!WARNING]
> Partly tested - check each step before you rely on it. The CIS tenant erasure (section 4.6) ran once on Dev on a
> synthetic tenant on 2026-10-23. The offboarding saga across the four apps (section 4.4) is planned (AA-1093). The
> traveller lookup and DRY RUN (section 2) ran once on Dev on the synthetic test subject on 2026-12-12, with 0 rows
> changed ([evidence](../audits/2026-12-12-S312-session/dsar-drill/README.md)). The traveller erasure (section 3) ran end to end on Dev
> on 2026-12-27 on one synthetic agency traveller ([evidence](../audits/2026-12-27-S325-session/gl28-e2e-drill/README.md)); the
> CIS apply had 0 rows to act on, and no traveller had a Cognito account.

This page is the working procedure for a traveller who asks to see or delete their personal data (sections 1-3) and
for erasing a tenant after offboarding (section 4). Data standards DM-6.7 points here. AA-839 moves it to `active`
after the Dev drills of section 5. The tenant drill (DRY RUN, apply, verification) passed on 2026-10-23
([evidence](../audits/2026-10-23-S248-aa839-erasure-drill/README.md)). The traveller drill ran as a DRY RUN on
2026-12-12 (section 5); its apply waits for the Booking and TripPlanner erasure scripts.

**What is automated.** CIS has one job kind, `data_erasure` (AA-CIS-App `services/jobs/erasure_job.py`, inventory
`services/erasure/inventory.py`). It runs a **DRY RUN** by default: counts per CIS table and action, blockers, the
delete order, the tenant's S3 objects and secrets, the per-app checklist and a `fingerprint` that binds the subject
and the counts (`fingerprint_version` 2): for a tenant it hashes the tenant id with the counts, so another tenant
with the same counts has another fingerprint; for a traveller it hashes the address hash with a random salt drawn by
that DRY RUN (kept in the job's `result.subject_salt` and removed together with the hash after the apply), so the
fingerprint left in the job rows and the audit row cannot be tested against a guessed address. Its
**apply** exists but is off: the api and worker get `ERASURE_APPLY_ENABLED=false` from AA-CIS-Infra (local
`erasure_drill = false` in `accounts/aa365/main.tf`). Turning it on is a Terraform change that needs the tech lead's
approval. Booking and TripPlanner rows are other owners' schemas: their lookup and erasure run through DB
Migrate `mode=run-script` (sections 2 and 3). Every erasure follows the DRY RUN procedure
([`destructive-ops.md`](../../skill/aa-cis-schema/references/destructive-ops.md)) with the tech lead's approval.

**Operator UI.** The CIS admin page **Tenants › Data erasure** (`/admin/tenants/data-erasure`, was `/admin/data-erasure`; admin role; AA-CIS-App #960) is
the usual way to run the CIS part: it shows the settings (apply on or off, retention days, DRY RUN max age), starts a
DRY RUN for an offboarded tenant or for a traveller (the address is hashed in the browser and cleared; only the hash
is sent), shows the plan and the fingerprint, opens the apply panel only while apply is on and only for a succeeded,
unblocked, unused DRY RUN within the max age, starts the verification DRY RUN after a traveller apply, and lists the
history. The apply needs a Cognito staff sign-in. The `curl` commands below call the same API and stay as the
terminal fallback.

Scope: travellers (TripPlanner guests, and what Booking kept about them when it retired its B2C half: the b2c trip
cases, the inquiry hand-off rows and the archived customer money rows; bk-045, root ADR 0019) and offboarded tenants. Staff data is out of
scope. A tenant's own CRM contacts (AA-Partner, schema `crm`) are the tenant's records (DM-6.8): forward such a
request to the tenant. AA still erases its own copies about that person: the planner trip and the Booking case.

## 1. Intake

1. **Where requests arrive.** Today the published contact is `info@adventure.asia` (TripPlanner `/privacy` §9, portal
   `/privacy` §9). A `support@` alias is an option in the [readiness packet](readiness-packet.md) (domain 9).
2. **Log the request** the same day: a row in the
   [register's data-subject requests log](register.md#d-data-subject-requests-log) with the date, the type (access,
   correction, deletion, objection, consent withdrawal) and the mail thread's date and subject. Put no name, e-mail or
   phone in the row. If engineering work follows (a lookup or an erasure script), open one work item that points to
   the row, also without personal data.
   Expected: one row per request. Abort: none.
3. **Check identity.** Answer from the same mailbox to the address the request came from, and act only on data held
   under that address (or phone, if the person gives it in that thread). If the request names a different address,
   ask the person to write from it. The time limit for an answer is `[to be confirmed]` (TripPlanner `/privacy` §9).
   Verify: the request address matches the address you will search. Abort: no match after one reply → close as
   "identity not confirmed" in the requests log row.

## 2. Find the data (read-only)

The data sits in `booking.*` and `tripplanner.*`. No runtime role reads `tripplanner.*` (the CIS api role `cis_app`
has no table grant there, the Booking role `booking` has no schema usage, the TripPlanner web task has no database
URL and no ECS exec), and `booking.retired_b2c_record` is owner-only, so the lookup cannot run in an app container: it
runs through **DB Migrate `mode=run-script`** (the master login) as a reviewed read-only file, the same contract as
`db/scripts/dm65_consent_capture.py` in AA-CIS-Infra (`db/scripts/README.md`): `READ_ONLY = True`, output = ids, counts
and timestamps only, never row values. Column names: [`db-schema-reference.md`](../architecture/db-schema-reference.md).

**The requester's address is never written into a script, a PR, a log or a work item.** run-script takes no
parameters, so the lookup holds a constant, and that constant is the SHA-256 hash of the address, never the address
itself. The lookup prints full row ids, and the erasure scripts in section 3 act on those ids only. The hash and the ids
are the only identifiers that go into an AA-CIS-Infra PR or the DSAR work item (DM-6.3, DM-6.10). The hash is
pseudonymous, not anonymous: anyone who already knows the address can recompute it, so it stays in the Infra repo
and the work item, nowhere else. After the erasure it matches no row.

> [!CAUTION]
> AA-CIS-Infra is public until the coding phase ends (ADR 0014 amendment). While it is public, a lookup PR shows the
> hash to anyone, and anyone who knows the address can then confirm that the person made a request. Ask the tech
> lead how to run the lookup before you open such a PR.

1. Run the account check first.

   ```bash
   aws sts get-caller-identity --profile aa365-sso
   ```

   Expected: acc2 (see the account map in [onboarding](../onboarding.md)). Abort on any other account.

2. Compute the hash. The address is typed at a hidden prompt, so it stays out of the terminal output, the shell
   history and every file. Trim and lowercase it, as the SQL below does.

   ```bash
   python3 -c 'import getpass, hashlib; print(hashlib.sha256(getpass.getpass("address: ").strip().lower().encode()).hexdigest())'
   ```

   Expected: 64 hex characters. Copy them into the script below; do not keep the address anywhere. If the person also
   gave a phone number, the same hash of the phone in the format stored in `phone` can be added as a second constant.
   **Traveller of an agency (B2B, every new case):** the address alone does not find these rows. Such a traveller has no
   TripPlanner customer row, the lead payload is redacted at delivery (at most 7 days), Booking receives no traveller
   data, and the CRM's address index is keyed per agency. Ask the agency for the **client id**: its owner searches the
   exact address in its own CRM and gives AA the id, never the address. If the person does not name the agency, ask
   which agency they booked with; there is no search across agencies. The id goes into `CRM_TRAVELER_IDS` of the lookup.
3. Open an AA-CIS-Infra PR adding `db/scripts/dsar_<yyyymmdd>_lookup.py`. Start from a copy of
   `db/scripts/dsar_20261227_gl28_lookup.py` (Infra #1287), which covers agency travellers (`EMAIL_SHA256` and
   `CRM_TRAVELER_IDS`) and says at the end whether anything is left. Outline of the address part:

   ```python
   """DSAR lookup <yyyy-mm-dd>: ids and counts of rows holding one person's data. Read-only; no row values."""

   READ_ONLY = True
   # sha256 hex of the trimmed, lowercased e-mail address (section 2 step 2). Never the address itself.
   EMAIL_SHA256 = "<64-hex-characters>"

   H = "encode(sha256(convert_to(lower(btrim({col})), 'UTF8')), 'hex') = $1"
   BY_EMAIL = H.format(col="email")
   BY_PAYLOAD = H.format(col="payload -> 'customer' ->> 'email'")
   TP_CUST = f"SELECT id FROM tripplanner.customers WHERE {BY_EMAIL}"
   TP_SESS = f"SELECT id FROM tripplanner.sessions WHERE customer_id IN ({TP_CUST})"
   TP_TRIP = f"SELECT trip_id::text FROM tripplanner.trip_events WHERE session_id IN ({TP_SESS})"
   BK_INBOX = f"SELECT id FROM booking.inbox_events WHERE contract = 'inquiry.submitted' AND {BY_PAYLOAD}"
   # b2c trip cases kept as history by bk-045 (no customer_id any more): through the hand-off row while its payload
   # is unredacted (90 days, DM-6.6), and through the TripPlanner trip id in source_id for as long as TripPlanner
   # keeps the trip (the lasting link).
   BK_CASE = (f"SELECT id FROM booking.trip_cases WHERE channel = 'b2c' AND (inbox_event_id IN ({BK_INBOX})"
              f" OR (source_system = 'tripplanner' AND source_id IN ({TP_TRIP})))")
   # bk-045 archive of the retired customer invoices and payments (accounting exception, DM-7.1): to_jsonb of
   # each source row in `record`; the invoice row holds bill_to_email and trip_case_id, the others invoice_id.
   BK_RET_INV = ("SELECT source_id FROM booking.retired_b2c_record WHERE source_table = 'invoices' AND ("
                 + H.format(col="record ->> 'bill_to_email'")
                 + f" OR record ->> 'trip_case_id' IN (SELECT id::text FROM ({BK_CASE}) c))")

   QUERIES = {
       "tp_customers": TP_CUST,
       "tp_sessions": TP_SESS,
       "tp_trip_drafts": f"SELECT id FROM tripplanner.trip_drafts WHERE session_id IN ({TP_SESS})",
       "tp_trip_events": f"SELECT id FROM tripplanner.trip_events WHERE session_id IN ({TP_SESS})",
       "tp_outbox": f"SELECT id FROM tripplanner.outbox WHERE {BY_PAYLOAD}",
       "tp_traveller_accounts": f"SELECT DISTINCT account_id FROM tripplanner.sessions WHERE id IN ({TP_SESS}) AND account_id IS NOT NULL",
       "bk_inbox_events": BK_INBOX,
       "bk_trip_cases": BK_CASE,
       "bk_notifications": f"SELECT id FROM booking.notifications WHERE entity_id IN ({BK_CASE})",
       "bk_audit_logs": f"SELECT id FROM booking.audit_logs WHERE entity_id IN ({BK_CASE})",
       "bk_retired_invoices": BK_RET_INV,
       "bk_retired_invoice_rows": ("SELECT source_table || ':' || source_id FROM booking.retired_b2c_record"
                                   f" WHERE source_table <> 'invoices' AND record ->> 'invoice_id' IN"
                                   f" (SELECT source_id::text FROM ({BK_RET_INV}) i)"),
   }


   async def main(conn):
       for tag, sql in QUERIES.items():
           rows = await conn.fetch(sql, EMAIL_SHA256)
           print(f"SCRIPT {tag} rows={len(rows)} ids={[str(r[0]) for r in rows]}", flush=True)
   ```

   `sha256()` is built into PostgreSQL 11 and later (Dev runs 15.17). Python's and PostgreSQL's `lower()` agree on
   ASCII addresses; for an address with non-ASCII letters, confirm the `tp_customers` count is 1 before going on.
   Check every column name against `db-schema-reference.md` before the PR, since this outline is not run in CI.
   The earlier file `db/scripts/dsar_20261212_drill_lookup.py` (Infra #1212, the 2026-12-12 drill) covers b2c cases only.
   Both files share the safety checks. Each prints the hash masked (first 8 hex) on every line, an md5 pin
   of the sorted ids per tag (so a later DRY RUN can be compared tag by tag), anchor and row-level security checks, a
   check that no row belongs to the pilot tenant, and a closing `SCRIPT verdict lookup=OK` line (exit 13 otherwise).
   An independent reviewer (a person or an agent lane that did not write it) reviews the PR before the merge.
   Expected: CI shape check green.
4. Merge, then dispatch DB Migrate on `main`: `mode=run-script`, `script=db/scripts/dsar_<yyyymmdd>_lookup.py`.
   Expected: exit 0 and the `SCRIPT` lines in the job log. Verify: every `bk_trip_cases_b2c` id is a b2c case (one
   TripPlanner customer may have sent several trips, so several cases), and every `bk_trip_cases_b2b` id belongs to the
   agency that gave the client id (`bk_case_agency`: `of_this_agency` equals `rows`). More than one traveller on the
   trip: stop and ask the tech lead. Booking keeps no customer record since bk-045
   (`booking.customers`, its OTPs, sessions, identities and profile pictures were dropped, not archived): only the
   tags above remain. Abort: exit 13 → fix the script in a new PR.
5. **Name check, by hand.** Free text cannot be matched by a hash, and the name must not go into a committed script, so
   staff check `booking.trip_cases.notes` in the Booking admin: open each trip case the lookup found and look for the
   person's name or contact details in the notes, and search the trip-case list for the name in case another
   traveller's trip mentions them. Record only the trip-case ids where the name was found. If the admin cannot search
   notes, record that gap in the work item for AA-839.
6. **CIS check (DRY RUN job).** CIS holds no traveller data by design, so this step proves absence: it hashes the
   e-mail-shaped tokens in notification, job and audit text and compares them with the same hash, and compares the
   hash with the staff and alert-recipient e-mail columns. It takes the hash only; the API refuses an address.

   The usual path is the admin page `/admin/tenants/data-erasure`, tab "Traveller (DSAR)", from a Cognito staff session
   (admin role): type the address there (it is hashed in the browser and cleared) and start the DRY RUN. The terminal
   equivalent sends the staff session's ID token, never the admin secret:

   ```bash
   curl -s -X POST https://api-cis.lumiguides.it.com/admin/job-runner/erasure/run -H "Authorization: Bearer <staff-id-token>" -H "content-type: application/json" -d '{"subject":"traveller","email_sha256":"<64-hex-characters>"}'
   ```

   The admin secret with `x-admin-role` is refused with 403 `staff_header_trust_disabled` since S303: the main secret
   no longer carries a staff role. When no staff session is at hand (an orchestrated drill), the engineer on duty
   enqueues the same DRY RUN inside the CIS api container with
   [`tools/ops/dsar_cis_dry_run.py`](../../tools/ops/dsar_cis_dry_run.py) through the ECS exec helper `tools/ecs/ecsx.sh`
   (the script's docstring has the command). It runs the route's own payload check and enqueue, refuses anything but a
   DRY RUN, waits for the job and prints only the job id, status, `blocked`, fingerprint and per-table rows, never the
   hash or the salt. The 2026-12-12 drill ran it this way. Expected: `{"job_id": "...", "mode": "dry_run"}` (the
   script prints `enqueued`). Read the result on the admin Jobs page (kind `data_erasure`), with
   `curl -s https://api-cis.lumiguides.it.com/admin/job-runner/jobs/<job_id> -H "Authorization: Bearer <staff-id-token>"`,
   or from the script's last line. Never save the raw job to a file: it holds the hash and the salt. Expected: `status` `succeeded`, every `rows` 0, `blocked` false.
   A non-zero `delete` or `redact` row is a CIS copy to erase in section 3 step 4b; a non-zero `manual` row
   (staff account, alert recipient, audit chain) is not a traveller erasure: record it and ask the tech lead. Abort: the job
   fails → read `error`; nothing was written.
7. Record the counts and full ids per tag in the DSAR work item, and the CIS job id and `fingerprint` as one pair. A
   traveller fingerprint is salted per DRY RUN, so it changes with every DRY RUN even when the counts do not: an
   approval names the fingerprint of that exact `dry_run_job_id`, and a new DRY RUN needs a new approval. No address,
   name or phone goes there.

**Access requests.** The task log must not hold row values, so this lookup cannot produce the copy the person asked
for. Personal values never go to workflow logs, the repo, Google Drive or a laptop (DM-6.3, DM-6.10). Until a tested
export exists (AA-839), delivery is manual and `[to be confirmed]`: staff read the Booking admin trip-case views
of the cases the lookup found and the TripPlanner record, and reply to the person from the support mailbox. Booking
holds no customer record since bk-045; the TripPlanner record holds the contact details and consent (DM-6.2). The
archived invoice and payment rows (`booking.retired_b2c_record`) are read by the tech lead through a reviewed
run-script, never shown in a task log.

## 3. Erasure

### Step 0. Turn the CIS apply switch on before an apply, and off after it

The CIS part of an erasure (step 4b) only runs while `ERASURE_APPLY_ENABLED=true` on the CIS api and worker; it is
`false` on Dev between erasures (the pilot keeps deletion gated, tech lead decision of the November 2026 security
review). Plan this step at intake, because it needs a reviewed Terraform change and a CIS deploy (about 30 minutes):

1. **On**, after the CIS DRY RUN of section 2 step 6 found `delete` or `redact` rows and the tech lead approved the
   counts (step 2 below): an AA-CIS-Infra pull request that changes only the local `erasure_drill` in
   `accounts/aa365/main.tf` to `true` (the name is historical: it is the one CIS apply switch), an independent review,
   Terraform Apply, then a CIS Deploy Dev dispatch (the services copy the new task definition only on a deploy).
   Verify: the CIS DRY RUN panel of `/admin/tenants/data-erasure` offers the apply (without the switch the API answers
   403 and the job refuses).
2. **Off**, in the same session, after the verification of step 7: the same line back to `false`, Terraform Apply and
   a CIS Deploy Dev dispatch. Record both dispatches in the DSAR work item.

The Booking and TripPlanner erase commands of step 4 have their own Terraform switches (`booking_tenant_erase_apply_enabled`,
`tripplanner_jobs_tenant_erase_apply_enabled`; both `TENANT_ERASE_APPLY_ENABLED` in the app, off by default), opened
for the window like the CIS one: each runs its DRY RUN, then the apply of exactly the approved plan hash ([customer data erase runbook](../ops/runbooks/customer-data-erase.md), AA-1443). The CRM deletes run only while the CRM admin switch `crm.retention.lifecycle_dry_run` is off (Settings page,
maker-checker); its Terraform floor is turned off on Dev in S309 (AA-1117, AA-CIS-Infra
`crm_lifecycle_dry_run`), so the admin switch is the one gate.

**CRM pre-check before that floor goes off (once, before the Terraform Apply of the floor change, and again before
any later CRM deploy that carries it):** on the CIS admin Platform › Settings page, CRM tab (it reads
`GET /crm/ops/v1/settings`), `crm.retention.lifecycle_dry_run` and `crm.retention.audit_dry_run` must both read
**on** (counts only) as their approved value, with no pending or scheduled change. A switch approved off earlier
would let the next daily lifecycle run hard-delete agency data right after the deploy. Record both values and the
time read in the Infra pull request; any other value: stop, set the switch back on (maker-checker) first. Rollback:
set `crm_lifecycle_dry_run` and `crm_audit_retention_dry_run` back to `"true"` in `accounts/aa365/terraform.tfvars`,
Terraform Apply, then a CRM deploy.

**Tables and stores to cover** (AA-839 scope 1, as written):

- `booking.inbox_events.payload`
- `booking.trip_cases.notes` / `inquiry_snapshot` of the b2c cases kept as history (bk-045)
- `booking.notifications`
- `booking.audit_logs` before/after jsonb: redact, never delete
- `booking.b2b_desk_bookings.override_reason` and `booking.b2b_cancellations.waive_reason` (bk-047, staff text on
  agency bookings, never traveller data by rule): when a match is found, set the column to `[redacted]` and change
  nothing else (the bk-047 guard triggers allow only that move; run as `bk_owner`)
- `booking.departure_fees.note`, `booking.departure_price_adjustments.reason` and `booking.departures.ops_note`
  (bk-048, staff text on departures, never traveller data by rule): when a match is found, set the column to
  `[redacted]` and change nothing else (the bk-048 guard triggers allow only that move on fees and adjustments; run as
  `bk_owner`)
- `booking.price_list_versions.label` / `reason` / `reject_reason` / `withdraw_reason` (bk-054) and
  `booking.season_calendars.name` / `default_request_reason`, `booking.season_ranges.note` / `reject_reason` /
  `withdraw_reason` / `end_reason`, `booking.holiday_events.name` / `reason` / `reject_reason` / `withdraw_reason` /
  `end_reason` and `booking.trip_plans.season_calendar_request_reason` (bk-055), staff text about prices and seasons,
  never traveller data by rule: when a match is found, set the column to `[redacted]` and change nothing else (the
  bk-054 guard trigger allows only that move, the label or one reason alone, on a version that left draft; run as
  `bk_owner`)
- `booking.supply_restrictions.note` / `reject_reason` / `withdraw_reason` / `end_reason` (bk-060, staff text on
  supplier allotment, free-sale, on-request and stop-sale rows, never traveller data by rule): when a match is found,
  set the column to `[redacted]` and change nothing else (the bk-060 guard trigger allows only that move, on any row:
  a closed stop-sale or a term of a published contract; run as `bk_owner`)
- `booking.retired_b2c_record.record` (the bk-045 archive of the customer invoices and payments, accounting
  exception DM-7.1): redact the personal keys in place, never delete (section 3 step 4)
- gone since bk-045 (dropped, not archived, so nothing to erase): `booking.customers`, `customer_identities`,
  `customer_otps`, `customer_sessions`, `media_files`, the customer invoice and payment tables
- `tripplanner.customers`, `tripplanner.outbox.payload`, `tripplanner.sessions`, and
  `tripplanner.traveller_accounts` (the traveller sign-in account, linked through `sessions.account_id`)
- the Cognito EXTERNAL user
- the S3 archives written by AA-825

CIS (`data_erasure`, traveller): `shared.notifications` rows that carry the address (deleted), `shared.job`
payload / result / error that carry it (redacted), and a report of the staff, alert-recipient, audit and tenant
config matches (left for a person).

Also outside AA-839's list: `tripplanner.trip_drafts` and `tripplanner.trip_events` rows of the person's sessions
(itinerary and dates, linked through `session_id`), the staff mailbox copy of each `bk_notify_email`, any Sentry event
(step 9), the pre-erasure snapshot (step 8) and the automated backups.

Each owner erases its own schema with its own command, as its runtime role (AA-1443): the Booking subject erase
(`python -m app.retention.subject_erase`, ECS Exec on `aa-booking-dev-api`) and the TripPlanner job kind
`tp_traveller_erase` (jobs Lambda `enqueue`); steps, payloads and refusals in the
[customer data erase runbook](../ops/runbooks/customer-data-erase.md). **The commands act on the full row ids from the
section 2 lookup only**: no address, name or phone in a command, a PR or a log.

**Delete order.** The foreign keys set it (AA-839 settles the final order and whether rows are deleted or nulled):

- Booking (after bk-045 there is no customer row): the b2c trip cases are kept as history (DM-7.1) and their
  supplier bookings, bills and payouts fall under the accounting exception, so the Booking script **redacts in
  place** rather than deleting cases: `trip_cases.notes` and the personal keys of `inquiry_snapshot`, the
  `notifications` text and `data`, the `audit_logs` `before` / `after` / `entity_label` / `summary`. Only rows with
  no other purpose are deleted: `notification_reads` before their `notifications`. `trip_cases.inbox_event_id`
  points at the inbox event, so the inbox row is redacted (its payload's `customer` keys), not deleted.
  `booking.retired_b2c_record` is redacted in place, never deleted (step 4).
- TripPlanner: `trip_drafts` and `trip_events` point at `sessions` (`session_id`), and `sessions` points at
  `customers` and at `traveller_accounts` (`account_id`). Drafts and events first, then sessions, then the customer
  and the traveller account.

1. **DRY RUN.** Re-run the section 2 lookup (counts and ids) and post the counts per table in the DSAR work item.
   Expected: the same counts and ids as the intake lookup. Abort: counts changed without explanation.
2. **Approval.** The tech lead approves the counts in the work item ([`destructive-ops.md`](../../skill/aa-cis-schema/references/destructive-ops.md)
   step 1). Abort: no approval, no erasure.
3. **Snapshot.** run-script takes no RDS snapshot, so take a manual one first and note it in the work item. It holds
   the person's data, so it never takes the `keep-` prefix and is deleted in step 8 once the erasure is verified.

   ```bash
   aws rds create-db-snapshot --db-instance-identifier aa-cis-dev-db --db-snapshot-identifier dsar-<yyyymmdd>-pre --profile aa365-sso --region us-west-1 # WRITE
   ```

   Expected: status `creating`, then `available`. Rollback: this snapshot is the rollback for the next step.
4. **Erase, one transaction per owner command** ([customer data erase runbook](../ops/runbooks/customer-data-erase.md):
   the Booking subject erase and the TripPlanner `tp_traveller_erase` job, each DRY RUN, apply with the approved
   `plan_hash`, verify; both do what this step lists and refuse a moved plan). What they do, for the listed ids: delete or null the rows in the
   order above, redact the personal keys inside jsonb (`payload`, `inquiry_snapshot`, `data`, `before`, `after`), and
   compare the affected counts with the DRY RUN inside the transaction; raise (roll back) on any difference.
   `booking.audit_logs` rows are redacted, never deleted. Trip-case notes where the name check (section 2 step 5) found
   the name are cleared by id. **Archived money rows** (`bk_retired_invoices`, `bk_retired_invoice_rows`): one
   `UPDATE booking.retired_b2c_record SET record = record || jsonb_build_object(<key>, '[erased]', …)` per found row,
   by (`source_table`, `source_id`), on the personal keys only: `invoices` `bill_to_name`, `bill_to_email`,
   `bill_to_address`, `notes`, `terms`, `cancel_reason`; `invoice_items` `description`, `reason`; `payments`
   `reference`, `note`, `void_reason` (`payment_schedule` has none). Amounts, dates, numbers, ids and
   `retain_until` stay: the accounting exception keeps the money record for its period, not the person. The table
   is owner-only (role `booking` has no privilege on it), so this part stays a reviewed run-script run as `bk_owner`
   (the Booking command lists it as a `manual` entry with the number of b2c cases).
   Expected: the affected counts equal the DRY RUN. Abort: the script raises, nothing is committed.

   4b. **CIS**, only when the section 2 step 6 DRY RUN found `delete` or `redact` rows, and only while
   `ERASURE_APPLY_ENABLED=true` on the api and worker (Terraform, approved: step 0). From a Cognito staff session (admin role;
   the apply refuses a password session or the bare secret):

   The usual path is the apply panel of `/admin/tenants/data-erasure` on that DRY RUN (it builds the body from the DRY RUN
   job). The terminal equivalent:

   ```bash
   curl -s -X POST https://api-cis.lumiguides.it.com/admin/job-runner/erasure/run -H "Authorization: Bearer <staff-id-token>" -H "content-type: application/json" -d '{"subject":"traveller","email_sha256":"<64-hex>","dry_run":false,"dry_run_job_id":"<dry-run job id>","approved_fingerprint":"<its fingerprint>","approved_by":"<approver>","snapshot_id":"dsar-<yyyymmdd>-pre"}' # WRITE
   ```

   `approved_fingerprint` is the fingerprint the tech lead approved for exactly this `dry_run_job_id` (section 2 step 7):
   the fingerprint of another DRY RUN of the same person differs (its salt differs) and is refused. The job refuses
   unless the DRY RUN is a succeeded one for the same hash, at most 24 hours old, still holds its salt, and has
   `fingerprint_version` 2; it then recomputes the fingerprint with that DRY RUN's salt, and the recount in its
   transaction must give the same fingerprint. A DRY RUN made before the deploy of the subject-bound fingerprint (v1,
   no `fingerprint_version`) is refused: run a new DRY RUN after the deploy and get that one approved. It deletes / redacts exactly the approved rows, writes one
   `acp_shared.audit_log` row (`dsar.cis_erased`, counts only) and replaces the hash with `stripped-after-apply` in
   every `data_erasure` job row that holds it (this apply, its DRY RUN and any earlier DRY RUN of the request),
   removing each row's `subject_salt` with it.
   Expected: result `verified: true`. Abort: the job fails, nothing is committed. A DRY RUN serves one apply only,
   and a failed apply is never retried (the Jobs page retry answers 409): run a new DRY RUN, get it approved, and
   start a new apply.
5. **Cognito EXTERNAL user**, if one exists. Travellers can sign in to TripPlanner with an e-mail code (EXTERNAL
   pool, AA-908), so expect one when the lookup found a `tp_traveller_accounts` row (Booking's own traveller sign-in,
   `customer_identities`, was dropped by bk-045).
   The pool id comes from `aws cognito-idp list-user-pools --max-results 20 --profile aa365-sso --region us-west-1`.
   Cognito filters on the plain address, so type it at the prompt only: never in a script or file, and clear it from
   the shell history afterwards.

   ```bash
   aws cognito-idp list-users --user-pool-id <external-pool-id> --filter "email = \"<the-requester-address>\"" --profile aa365-sso --region us-west-1
   aws cognito-idp admin-delete-user --user-pool-id <external-pool-id> --username <username-from-list-users> --profile aa365-sso --region us-west-1 # WRITE
   ```

   Expected: `list-users` returns 0 or 1 user; after the delete it returns 0.
6. **S3 archives (AA-825).** Booking's inbox redaction rewrites rows in place and archives nothing
   (AA-Booking `backend/app/retention/policy.py`); job archives hold job rows. Check `archive/booking/` for an
   `inbox_events` prefix before assuming there is nothing to erase.
7. **Verify** from a new session: re-run the section 2 lookup with the same hash, the CIS DRY RUN (section 2 step 6)
   with `"verify": true`, and repeat the name check by hand:

   ```bash
   curl -s -X POST https://api-cis.lumiguides.it.com/admin/job-runner/erasure/run -H "Authorization: Bearer <staff-id-token>" -H "content-type: application/json" -d '{"subject":"traveller","email_sha256":"<64-hex-characters>","verify":true}'
   ```

   Without a staff session, `tools/ops/dsar_cis_dry_run.py` with `VERIFY=true` enqueues the same verification DRY RUN
   in the CIS api container (section 2 step 6).

   On `/admin/tenants/data-erasure` the verification DRY RUN is started from the finished apply (it uses the hash held in
   the page's memory; after a reload, type the address again). The verification job replaces the hash in its own
   row with `stripped-after-verify` when it ends (`result.hash_stripped: true`) and never stores a salt, so it
   leaves no copy behind.
   Run the lookup before the agency erases the client in its own CRM: that erasure cuts the chain the lookup follows.
   Expected: the lookup ends with `verdict lookup=OK erased=YES` (every `LEFT` line 0; for an agency traveller the kept
   case and the CRM rows are still found by id, by design), 0 in every CIS `delete` / `redact` row, the name found in no trip-case notes, and the
   Cognito user is gone. The kept b2c trip cases and the archived money rows are then found by no tag (their links
   were redacted or erased), so a read-only script also checks them by the ids of the first lookup: their personal
   keys read `[erased]` or are empty.
8. **Delete the pre-erasure snapshot** once step 7 passes, so no manual copy of the person's data remains.

   ```bash
   aws rds delete-db-snapshot --db-snapshot-identifier dsar-<yyyymmdd>-pre --profile aa365-sso --region us-west-1 # WRITE
   ```

   Expected: `describe-db-snapshots --db-snapshot-identifier dsar-<yyyymmdd>-pre` returns `DBSnapshotNotFound`. The
   automated backups (14 days on Dev since 2026-11-06, `backup_retention_period = 14` in AA-CIS-Infra `modules/rds/main.tf`)
   still hold the erased rows and cannot be edited; they age out within 14 days of the erasure. Any other manual snapshot
   (a DB Migrate pre-apply snapshot) is gone within 30 days of its creation, and the database error log within 30 days
   (data standard DM-9.7), so every copy is gone within 35 days of the erasure (DPA 11.3). The reply to the person can say so,
   unless a snapshot is under an explicit hold (`keep-` name or `aa:retain` = `keep`, a tech lead decision for a legal
   obligation or an incident): then the agency is told, as DPA 11.3 requires, and the reply names the hold.

   The hash itself: after steps 4b and 7 no `data_erasure` job row holds it (apply and `verify` strip it), and a
   traveller job that failed or was cancelled had it replaced at once (`stripped-on-failed` / `stripped-on-cancelled`),
   so the AA-825 archive of failed jobs (`archive/job/`, 90 days) never carries it. Check:
   `SELECT count(*) FROM shared.job WHERE kind = 'data_erasure' AND payload ->> 'email_sha256' = '<64-hex>'` in a
   DB Migrate run-script (expected 0). Only a DRY RUN of a request that never reached an apply keeps it, until
   `retention_job` deletes that succeeded row after 30 days (not archived).
9. **Copies outside the database.**
   - **Staff mailbox:** each inquiry sent a `bk_notify_email` message with the traveller's name, e-mail and phone to
     the Booking staff inbox (AA-Booking `backend/app/notifications/staff_email.py`). Staff delete those
     messages, and the privacy request thread once it is closed, from that mailbox and its trash.
   - **Sentry:** CIS, Booking and TripPlanner send errors to Sentry with no default PII (`send_default_pii=False`)
     and no stack-frame locals (`include_local_variables=False`, AA-941, AA-871), so no event should hold the address
     or the hash. Search each of the three Sentry projects for the e-mail address anyway (in the Sentry search box,
     not in a file) and delete any event that holds it.
   Expected: 0 hits in the mailbox and in Sentry. Abort: none; record what was found.
10. **Record**: one `booking.audit_logs` row for the erasure (actor, action, entity, no personal data in `after`), a row
    in the [retention log](retention-log.md), and a reply to the person that the data is erased and that the backup
    copies expire within 35 days (DPA 11.3).

## 4. Tenant erasure (after offboarding): the offboarding saga

> [!IMPORTANT]
> **Target procedure, planned (AA-1093).** The saga below is the design the tech lead approved on 2026-11-13
> (decisions D1-D11). Its parts are being built: the CIS job `tenant_erasure_saga` with its admin tab, Booking
> `bk_tenant_erase`, TripPlanner `tp_tenant_erase`, the CRM erasure feed, and the contract
> [`tenant.erasure.v1`](../contracts/tenant.erasure.v1.openapi.yaml). Until every part runs on Dev, a tenant is erased
> with the **CIS-only procedure of section 4.7**, which is tested, and the other apps by hand under the DRY RUN
> procedure. A section here says "planned" until its app ships; this page moves to the saga as each part lands.

`POST /admin/tenants/{id}/offboard` is **soft only**: it revokes the key and cancels queued jobs, deletes nothing, and
`/restore` brings the tenant back. Erasure is the separate, final step, run by one saga across the four apps
(orchestrator: CIS, the master of the tenant account, root ADR 0019 d1). After an app has erased, the tenant cannot be
restored.

### 4.1 Schedule

| When | What happens |
|---|---|
| **T0**, the soft offboard | Every app stops serving the tenant (CIS revokes its key and cancels its jobs; Booking's `bk_tenant_pull` suspends its partner; TripPlanner stops serving its `/{slug}` site; the CRM locks the agency through `crm_entitlement_pull`). CIS opens the erasure request (`shared.tenant_erasure_request`, phase `dry_run`, round 1) with one step per app and its `not_before`, and writes `account.erasure_requested` on `tenant.entitlements.v1` 1.7. The CRM offers the agency owner a full export of its CRM data (**planned**, AA-1093: the lock must leave the owner's Settings > Data and privacy export and download open until T0 + 90 days. Today a locked agency gets 403 `tenant_locked` on every member request, the owner's included, so until the CRM part ships the operator tells the owner before T0 and the owner exports during the term) |
| Before the first `not_before` | A CIS restore of the tenant (`/restore`) cancels the request (phase `cancelled`); nothing was erased |
| **T0 + 30 days** (D1) | Stage 1: CIS, Booking and TripPlanner run the steps of section 4.4 together |
| **T0 + 90 days** (D2) | Stage 2: the CRM runs the same steps for its own data, without the owner's click (the CRM18 rule changes for this AA-run path; the owner's own offboarding with its 72-hour cool-off stays as it is) |
| Erasure + 14 days | The erased rows have left the automated RDS backups |
| Erasure + 35 days | The erased rows and files have left every copy: manual snapshots (at most 30 days), older S3 object versions (30 days), the PostgreSQL error log (30 days) (DPA 11.3, data standard DM-9.7) |

The windows (30 and 90 days) and the approval validity (24 hours) are CIS settings in the admin-editable settings
registry (administrator role, audited), seeded with those defaults; CIS computes each step's `not_before`, so no app
computes a window. A drill on a synthetic tenant sets the windows to 0 for that tenant only (section 5).

### 4.2 What each app does

| App | Reads the request | DRY RUN | Apply | What stays | Job kind | Apply switch |
|---|---|---|---|---|---|---|
| CIS | its own tables | the `data_erasure` DRY RUN (section 4.6): counts per table and action, blockers, fingerprint | the inventory: delete, detach, merge (section 4.6); **always last** | the audit hash chain and one `tenant.erased` row; cost rows detached | `tenant_erasure_saga` (planned) drives `data_erasure` | `ERASURE_APPLY_ENABLED` (AA-CIS-Infra, default off) |
| Booking | `catalog.v_tenant_erasure_v1` (its rows) | plan per table (D3), hash | **anonymise** (the agency's footprint, `booking.tenant_erase_scope`, bk-057): the agency name replaced; staff free text of its B2B trip cases, status notes (cancel reasons), supplier bookings, trip checks (emergency contact, notes, custom titles), cancellations (`waive_reason`), agency invoices (`staff_note`, `void_reason`) and payments (`note`, `reject_reason`) redacted; notification titles and messages redacted; `booking.audit_logs` before / after, label and summary redacted; `bk_tenant_pull` skips an erased partner from then on | money rows, invoice numbers and amounts, the bill-to snapshot, payment references and decisions (accounting exception); `b2b_desk_bookings.override_reason` and `departure_fees.note` until the step 9 run-script | `bk_tenant_erase` (planned) | `TENANT_ERASE_APPLY_ENABLED`, default off |
| TripPlanner | `catalog.v_tenant_erasure_v1` (its rows) | plan per table (D4), hash | **delete** the tenant's rows (`sessions`, `trip_drafts`, `trip_events`, `outbox`, `ai_session_month` (tp-033)) and merge its `ai_spend_month` rows into the app scope | nothing of the tenant | `tp_tenant_erase` (planned, jobs Lambda) | TripPlanner's own switch, default off |
| CRM | `GET /tenant/v1/erasure-requests` (scope `cis.tenant/erasure`) | its offboarding DRY RUN counts, hash | `crm.erase_subject('tenant')` and crypto-shredding of the agency keys, run by the platform after the 90-day window (D2); documents and exports deleted last | the agency audit trail (12 months, its write-once export up to 7 years) and the receipts | the CRM's erasure kind (planned, crm-064) | `LIFECYCLE_DRY_RUN` off for this path, default on |

Each app reports back (contract `tenant.erasure.v1`): Booking and TripPlanner through their report views
`booking.v_tenant_erasure_report_v1` / `tripplanner.v_tenant_erasure_report_v1` (rows of their `tenant_erasure_log`),
the CRM through `POST /tenant/v1/erasure-requests/{id}/reports`. Reports hold ids, counts, codes and hashes only.

### 4.3 Guards (every app enforces them on its own too)

- Outside prod only synthetic data is erased. Only `ENVIRONMENT` exactly `prod` lifts this; an unset or other value keeps
  it. The CIS apply (tenant or traveller) fails with the code `not_synthetic`, and the DRY RUN says it first in
  `result.apply.synthetic_only`. A tenant must be synthetic (`is_canary`, not the pilot); every row of a traveller must
  belong to one. Expected on Dev for a real person or agency: stop, do not work around it.
- The saga refuses the pilot tenant (`is_pilot`, D8); an app that sees `is_pilot` true refuses.
- Each app's apply switch is off by default; turning one on is a reviewed AA-CIS-Infra change.
- An app applies only when its recomputed plan hash equals the `approved_plan_hash` of the current round and the
  approval has not expired; otherwise it refuses (`plan_changed`, `approval_expired`) and erases nothing.
- CIS erases last, after every other active step reported its apply: the request rows have no foreign key to
  `shared.tenants`, so the apps keep reading their request after CIS has erased the tenant.

### 4.4 The saga, step by step (one stage)

1. **Account check.** `aws sts get-caller-identity --profile aa365-sso` → acc2. Abort on any other account.
2. **The request.** The CIS admin erasure tab of the tenant (Tenant 360, planned) shows the request: phase, round,
   each step's `not_before` and status. Expected: phase `dry_run` and the stage's steps `active` once their
   `not_before` passed. Abort: `is_pilot` true, or outside prod `is_synthetic` false → stop, it is refused by design.
3. **DRY RUN per app.** The saga asks each active app for its plan; each app reports mode `dry_run`. Expected: every
   report `status` `ok` with a `plan_hash`, its tables and counts, `blockers` empty. Abort: `blocked` → resolve the
   blocker (live jobs, a held booking, a cross-tenant row: a question for the tech lead), then the saga starts a new
   round. CIS's own plan is the `data_erasure` DRY RUN of section 4.6 (copy its `s3_refs[].outside_keys` into the
   work item: it is the only pointer to those objects once the rows are gone).
4. **Approval** (D7). Phase `awaiting_approval`: the tab shows each app's plan hash and totals and one combined
   fingerprint. Post the job ids, the plan hashes, the combined fingerprint and the totals per app and action in the
   work item (a Linear comment); the tech lead approves that fingerprint once, from a Cognito admin session
   (destructive-ops.md step 1). The approval is valid 24 hours (setting). Abort: no approval, no erasure.
5. **Snapshot** (destructive-ops.md step 2), one for the stage:

   ```bash
   aws rds create-db-snapshot --db-instance-identifier aa-cis-dev-db --db-snapshot-identifier tenant-erase-<yyyymmdd>-pre --profile aa365-sso --region us-west-1 # WRITE
   ```

   Expected: `available`. It holds the tenant's data: no `keep-` prefix, deleted in step 10.
6. **Apply switches on** for the apps of the stage (approved AA-CIS-Infra change, then deploy), as in section 4.6
   step 6 for CIS.
7. **Apply.** Phase `apply`: the apps of the stage other than CIS apply in parallel (stage 1: TripPlanner and Booking;
   stage 2: the CRM alone), each recomputing its plan first; in stage 1 CIS then applies last (section 4.6 step 7,
   with the approved fingerprint and the snapshot id). Expected: every report mode `apply`, `status` `ok`. Abort: a `refused` report (`plan_changed`: the tenant's data moved since the DRY RUN)
   → nothing of that app was erased; the saga starts a new round from step 3; a `failed` report → the app's
   transaction rolled back; read the app's job, fix, new round.
8. **Verify.** Phase `verify`: each app runs a census of its `pii:`-tagged columns (DM-6.1 column comments) for the
   tenant and reports `census.pii_rows_found`. Expected: 0 in every app; CIS's verification DRY RUN (section 4.6
   step 9) shows every `delete`, `cascade`, `detach`, `merge` row 0. Abort: anything above 0 → stop, incident
   ([incident response](../ops/incident-response.md)), the snapshot stays until it is explained.
9. **Outside the database** (manual checklist, only after step 8): the CIS S3 prefixes, secrets and outside keys of
   section 4.6 step 8; the tenant's backup prefix in the gold bucket (`exports/tenants/<tenant>/cis/`, gone by itself
   7 days after the last backup); Cognito partner users whose only membership was this tenant (D6; their other
   memberships keep them); Sentry events tagged with the tenant; the retention archives decision of section 4.6
   step 8; Booking's two staff-text columns its role may not write (`b2b_desk_bookings.override_reason`,
   `departure_fees.note` of the agency's partner row, set to `[redacted]` by a reviewed bk_owner DB Migrate
   run-script as in section 3; Booking's census lists them as kept by rule). The CRM removes its own documents and
   exports inside its erase.
10. **Receipt and clean-up.** Send the agency the receipt: per app the date, the counts, what stayed and why (Booking's
    accounting records, the audit trails, posts on the agency's own channels, D5) and the backup age-out date
    (erasure + 35 days, DPA 11.3; the CRM receipt shows erasure + 30 days until it is updated). Delete the step 5 snapshot; set the apply
    switches back off; add a row to the [retention log](retention-log.md) (tenant id, date, stage, totals per app,
    job ids, the combined fingerprint; no tenant content). The saga marks the stage's steps `done`; the request is
    `done` when every step is.

Stage 2 (the CRM at T0 + 90 days) repeats steps 1-10 for the CRM step alone: a new round, its own approval and its own
snapshot.

### 4.5 What the CIS part covers

Inventory: AA-CIS-App `services/erasure/inventory.py` (`GET /admin/job-runner/erasure` lists it live).

- **Deleted:** content and planning (T9 pieces, labels, publish log, T7/T8 subjects and angles, quarter/year plans,
  route picks), brand identity and its history, planning, export and SEO config, integrations rows, T2 versions,
  the tenant's own uploads and raw tours with everything derived from them (atoms, routes, rankings, photos, found
  through foreign keys), usage counters, API usage, notifications, the tenant's finished jobs, and the
  `shared.tenants` row last.
- **Detached** (row kept, tenant link nulled): `shared.llm_call_log`, `shared.decision_log`, `shared.dfs_call_log`,
  so platform cost history stays. **Merged:** `shared.llm_call_daily` rows are added into the platform (NULL tenant)
  row of the same day and key.
- **Kept:** `acp_shared.audit_log` (append-only hash chain) - the audit trail of the tenant, plus one `tenant.erased`
  row.
- **Outside the database** (operator steps below): bronze S3 `raw-inbox/<tenant>/` and `brand-identity/<tenant>/`,
  Secrets Manager `acp/cms/<tenant>` and `acp/social/<tenant>`; the tenant's CRM rows in AA-Partner (`crm`, DM-6.8);
  Cognito partner users whose only membership was this tenant (D6); Sentry events tagged with the tenant; the
  tenant's backups in the gold bucket (`exports/tenants/<tenant>/cis/`, 7 days); automated backups (14 days).

A table that has `tenant_id` but no inventory entry is reported as `unregistered` and blocks the apply (CI fails on
it too). A row of another tenant, a kept row or another owner's row that points at a row to erase is a blocker, never
deleted.

### 4.6 The CIS part, step by step

These are the CIS steps the saga runs (and section 4.7 runs alone today). The steps refer to each other by number.

1. **Account check.** `aws sts get-caller-identity --profile aa365-sso` → acc2. Abort on any other account.
2. **Offboarded?** The tenant shows "offboarded" on `/admin/tenants` (include inactive). If not, offboard it first
   (`POST /admin/tenants/{id}/offboard`, a reason is required) and wait for the retention window.
3. **DRY RUN.**

   ```bash
   curl -s -X POST https://api-cis.lumiguides.it.com/admin/job-runner/erasure/run -H "Authorization: Bearer <staff-id-token>" -H "content-type: application/json" -d '{"subject":"tenant","tenant_id":"<tenant uuid>"}'
   curl -s https://api-cis.lumiguides.it.com/admin/job-runner/jobs/<job_id> -H "Authorization: Bearer <staff-id-token>"
   ```

   Or the tenant tab of `/admin/tenants/data-erasure`. The admin secret with `x-admin-role` is refused since S303
   (section 2 step 6).

   Expected: `status` `succeeded`; `result.tenant_state` `offboarded`; `result.blockers` empty; `result.unregistered`
   empty; `result.rows` lists rows per table and action (`delete`, `cascade`, `detach`, `merge`, `keep`,
   `null_first:*`); `result.s3` and `result.secrets` list what exists outside the DB (an `error` there means the
   worker could not look: check by hand with the commands of step 8); `result.s3_refs[]` lists, per DB column the
   apply deletes, the S3 keys outside the tenant's two prefixes (`outside_keys`): copy that list into the work item,
   it is the only pointer to those objects once the rows are gone; `result.fingerprint` is 64 hex characters.
   Abort: any blocker → resolve it first (wait for or cancel live jobs; a `cross_tenant` or `self_reference` row,
   e.g. another tenant's T2 version or a child job pointing at the tenant's rows, is a question for the tech lead;
   `s3_refs_unlisted` = more than 200 keys outside the prefixes, list them by hand first), then run a new DRY RUN.
4. **Approval.** Post the totals per action, the per-table rows, the DRY RUN job id and its fingerprint in the work
   item; the tech lead approves that fingerprint (destructive-ops.md step 1). The fingerprint binds the tenant id: it cannot
   approve another tenant with the same counts. A DRY RUN made before the deploy of the subject-bound fingerprint
   (no `fingerprint_version` in its result) is refused at apply: run a new DRY RUN after the deploy. Abort: no
   approval, no erasure.
5. **Snapshot** (destructive-ops.md step 2):

   ```bash
   aws rds create-db-snapshot --db-instance-identifier aa-cis-dev-db --db-snapshot-identifier tenant-erase-<yyyymmdd>-pre --profile aa365-sso --region us-west-1 # WRITE
   ```

   Expected: `available`. It holds the tenant's data: no `keep-` prefix, deleted in step 10.
6. **Enable the apply** (approved Terraform change in AA-CIS-Infra): `ERASURE_APPLY_ENABLED=true` on the api and
   worker task definitions; apply, then deploy CIS. Without it the API answers 403 and the job refuses. The only
   switch in Terraform is the local `erasure_drill` in `accounts/aa365/main.tf`: `true` turns the apply on. The
   retention window is not in Terraform: it is the admin setting `cis.erasure.tenant_retention_days` (Platform ›
   Settings, default 30 days; its env override was retired in November 2026). A drill on a synthetic tenant sets it to
   0 on that page for the run (the administrator may approve their own change in the dev phase) and puts 30 back
   after; a real tenant erasure keeps the window.
7. **Apply**, within 24 hours of the DRY RUN, from a Cognito staff session (admin role): the apply panel of
   `/admin/tenants/data-erasure` on that DRY RUN, or:

   ```bash
   curl -s -X POST https://api-cis.lumiguides.it.com/admin/job-runner/erasure/run -H "Authorization: Bearer <staff-id-token>" -H "content-type: application/json" -d '{"subject":"tenant","tenant_id":"<tenant uuid>","dry_run":false,"dry_run_job_id":"<dry-run job id>","approved_fingerprint":"<fingerprint>","approved_by":"<approver>","snapshot_id":"tenant-erase-<yyyymmdd>-pre"}' # WRITE
   ```

   One transaction: the recount must give the approved fingerprint and no blocker; nullable FK columns that close a
   cycle are nulled first, then detach, merge, and deletes children-first; every statement must touch exactly the
   approved rows; a recount must find 0; one `tenant.erased` audit row (counts, approval, snapshot id). Before the
   recount it locks the tenant row and checks again that the tenant is offboarded and past the retention window, so
   a restore in between stops it. Expected: result `verified: true`. Abort: the job fails with a reason, nothing is
   committed; the DRY RUN is used up and the apply is never retried: start again at step 3.
8. **Outside the database** (only after step 7 succeeded):

   ```bash
   aws s3 rm s3://aa-cis-bronze-005097885195/raw-inbox/<tenant uuid>/ --recursive --profile aa365-sso --region us-west-1 # WRITE
   aws s3 rm s3://aa-cis-bronze-005097885195/brand-identity/<tenant uuid>/ --recursive --profile aa365-sso --region us-west-1 # WRITE
   aws secretsmanager delete-secret --secret-id acp/cms/<tenant uuid> --recovery-window-in-days 7 --profile aa365-sso --region us-west-1 # WRITE
   aws secretsmanager delete-secret --secret-id acp/social/<tenant uuid> --recovery-window-in-days 7 --profile aa365-sso --region us-west-1 # WRITE
   ```

   Run only the lines whose object the DRY RUN listed. Then remove each key of the DRY RUN's
   `s3_refs[].outside_keys` (the bucket is the one in the key when it starts with `s3://`, else the bronze bucket):

   ```bash
   aws s3 rm s3://<bucket>/<key> --profile aa365-sso --region us-west-1 # WRITE
   ```

   Expected: `aws s3 ls` of each prefix and key prints nothing; `describe-secret` shows `DeletedDate`.
   **Retention archives (AA-825):** `s3://<bronze>/archive/{llm_call_log,tenant_api_usage,job,decision_log,acp_output_rules,pipeline_lessons}/` hold
   gzipped JSONL rows archived before the erasure, some with the tenant id (cost rows, API usage, failed job
   payloads). `pipeline_lessons` rows have no tenant id: search their text and `batch` for the tenant's tours. They
   hold no personal data; the tech lead decides per erasure: keep them until their lifecycle expiry
   (record that decision in the work item), or scan the objects of the tenant's active months for the tenant id
   (S3 Select) and rewrite or remove the matching objects. Then the AA-Partner CRM erasure for the tenant (DM-6.8,
   its own runbook), and Sentry events tagged with the tenant id.
9. **Verify** with a new DRY RUN (step 3). Expected: every `delete`, `cascade`, `detach`, `merge` row 0 and
   `tenant_state` null; only the `keep` audit rows remain.
10. **Clean up:** delete the step 5 snapshot; set the apply back off (Terraform, then deploy CIS); add a row to the
    [retention log](retention-log.md) (tenant id, date, totals, job ids; no tenant content).

### 4.7 Today: the CIS-only procedure (until the saga ships)

Until the saga runs on Dev, run section 4.6 steps 1-10 by hand for CIS, and the other apps by hand under the DRY RUN
procedure: Booking and TripPlanner rows through DB Migrate `mode=run-script` (section 3), the CRM through its owner's
offboarding (AA cannot run a CRM erasure before the CRM erasure feed ships). This is the procedure the 2026-10-23 drill
tested.

## 5. Test data and the Dev drill

Linked test rows from the DM-6.5 consent check are kept for the Dev test of the traveller part: see the
[retention log](retention-log.md#test-data-kept-for-the-erasure-test). Their address is a synthetic test address;
its hash is the traveller of the drill (CIS DRY RUN expected: all 0).

**Traveller drill, 2026-12-12 (DRY RUN only).** The tech lead approved the drill; the subject was that synthetic
address, nothing was changed and no apply switch was turned on
([evidence](../audits/2026-12-12-S312-session/dsar-drill/README.md)):

- lookup (section 2 steps 1-4) as the reviewed read-only run-script AA-CIS-Infra
  `db/scripts/dsar_20261212_drill_lookup.py`: verdict OK, 11 tagged rows (TripPlanner customer 1, session 1, draft 1,
  events 3, outbox 1, traveller accounts 0; Booking inbox event 1, b2c trip case 1, notification 1, audit log 1,
  archived money rows 0), none of the pilot tenant;
- a Booking DRY RUN in the Booking container (role `booking`): the same pins for every Booking tag it can read;
- the CIS DRY RUN (section 2 step 6) through `tools/ops/dsar_cis_dry_run.py`: job `135c9034…` succeeded, not
  blocked, every CIS table 0 rows, `fingerprint_version` 2;
- Cognito: the lookup found no traveller account (`tp_traveller_accounts` 0 rows), so section 3 step 5 has nothing
  to delete.

Not run in 2026-12-12: section 3 steps 1-10. The Booking and TripPlanner erase commands now exist (AA-1443). Their
apply drill of 2026-12-24 ([GL-28 drill](../audits/2026-12-24-S321-session/gl28-erase-drill/README.md)) ran each command's
DRY RUN, apply and own verify inside its switch window, on two separate synthetic subjects (a b2b case of the E2E
agency, a seeded traveller of the E2E tenant). The drill of 2026-12-27 ([GL-28 end-to-end
drill](../audits/2026-12-27-S325-session/gl28-e2e-drill/README.md)) ran one subject through the section 2 lookup, the snapshot,
both commands, the CIS apply (0 rows) and the step 7 verification. The CIS DRY RUN of 2026-12-12 leaves its `shared.job` row, with the
hash and its salt, until `retention_job` deletes it after 30 days (section 3 step 8).

The synthetic tenant of the drill is made through the admin API, never with SQL (all from a Cognito staff session
with the admin role, as in section 4.6 step 3; the 2026-10-23 drill still used the admin secret with `x-admin-role`,
which is refused since S303):

1. `POST /admin/tenants` with a name and slug starting `aa839-drill-` (the response holds the tenant id);
2. `PUT /admin/tenants/{id}/config` (one market, one channel) and `PUT /admin/tenants/{id}/brand-identity`, so the
   DRY RUN has rows to count;
3. `POST /admin/tenants/{id}/offboard` with reason `AA-839 erasure drill`;
4. section 4.6 steps 3-10, with `erasure_drill = true` in AA-CIS-Infra for the drill (apply on, retention 0 days;
   approved with step 6), and `erasure_drill = false` again in step 10.

This tenant drill ran on 2026-10-23 on the synthetic tenant `aa839-drill-1`: DRY RUN, approval, apply and
verification DRY RUN all passed, with the apply switched on for about 25 minutes
([evidence](../audits/2026-10-23-S248-aa839-erasure-drill/README.md)).

The CI tests (`tests/integration/test_aa839_erasure_job.py` in AA-CIS-App) run the same flow on synthetic rows for a
tenant (with a cross-tenant blocker and an FK cycle) and a traveller.
