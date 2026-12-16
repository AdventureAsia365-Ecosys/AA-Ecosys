---
id: OPS-03-tenant-restore
title: Restore one tenant's CIS and TripPlanner data from its own backup
description: The one-tenant backup and restore drill of CIS (job tenant_backup, restore_drill into a throwaway schema, counts and checksums compared), the TripPlanner drill (jobs Lambda tp_tenant_backup and restore_drill) and the Booking per-partner drill (partner_restore_drill); the CRM has its own runbook.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-cis-api, aa-cis-worker, aa-cis-dev-db, tripplanner-lambda]
last_reviewed: 2026-11-13
review_every_days: 90
last_tested: 2026-12-16
tested_where: drill
tested_evidence: docs/audits/2026-12-16-S314-booking-partner-drill/restore-drill.json
related: [OPS-03-pilot-tenant, OPS-03-pitr, OPS-03-schema, OPS-05-ecs-exec, SEC-04-dsar, AA-1093]
---

# Restore one tenant's CIS and TripPlanner data from its own backup

RDS point-in-time recovery restores the whole shared database of all four apps, never one tenant
([Restore the shared RDS to a point in time](restore-rds-pitr.md)). A single tenant is recovered from its own backup:
the CRM from its nightly sealed export ([CRM pilot drill](pilot-tenant-restore-drill.md)), CIS from the `tenant_backup`
job below, and TripPlanner from a job of its own (planned). This page is the drill that proves a CIS backup restores
(AA-1093, gap M27 of the S278 system audit), and the TripPlanner part once it is built. Run the CIS drill before the
pilot agency gets real data, after a CIS release that adds a tenant table, and whenever the tech lead asks.

The **CIS drill passed on Dev on 2026-11-13** for the synthetic tenant `audit-atlas-hearth`: `ok` true, `complete`
true, 77 checksums verified, 76 tables, 1565 rows restored out of 1565 in the manifest
([evidence](../../audits/2026-11-13-S279-cis-restore-drill/restore-drill.json)).

## CIS

### What is in place

| Piece | Where |
|---|---|
| The backup job | CIS job kind `tenant_backup` (AA-CIS-App `services/jobs/tenant_backup_job.py`, logic `services/tenant_backup/`): background, concurrency 1, at most 2 attempts, no paid call. On demand for any tenant; nightly for the pilot tenant only (`shared.tenants.is_pilot`) once the switch `TENANT_BACKUP_PILOT=on` is set on the api task (default off, decision D11) |
| What it copies | Every table of the tenant erasure inventory (`services/erasure/inventory.py`), each read with the tenant's erasure predicate, all in one repeatable-read snapshot. Left out on purpose, each with its reason in the manifest: the cost ledgers the erasure detaches or merges, the append-only audit hash chain, job history, the model reply cache and the per-request API metering. The AA internal tenant (it owns the shared catalogue) is refused: PITR restores it |
| The files | Gold bucket, prefix `exports/tenants/<tenant>/cis/<backup id>/` (backup id = the job id): `tables/<schema>.<table>.jsonl.gz` (one `to_jsonb` row per line), `manifest.json` (format `cis-tenant-backup/1`, schema version, rows, sizes and sha256 per table, restore order) and `SHA256SUMS` written last. The bucket rule `exports-expire` deletes them after 7 days (D11) |
| Size cap | Tables are copied smallest first; a table that would cross the cap is left out whole and listed under `skipped` (the backup is then `complete: false`). The cap is 512 MiB of JSON today |
| The drill | AA-CIS-App `python -m services.tenant_backup.restore_drill` in the CIS **api** container (it has the `cis_app` DSN and reads the gold bucket) |

### 1. Take a backup (or use the nightly one)

Queue one backup from a shell of the CIS api container through the ECS exec wrapper
([Query the database through ECS exec](ecs-exec-s3-mediated.md); orchestrator only). The wrapper runs a script file
with cwd `/app`, so write a two-line starter to `.tmp-session/tenant_backup.py`:

```python
import os, sys
from services.tenant_backup.enqueue import cli
sys.exit(cli(["--tenant", os.environ["TENANT"]] if os.environ.get("TENANT") else ["--wait", os.environ["JOB"]]))
```

Then queue (prints `{"job_id": ..., "created": true}`) and wait for it (prints the status and the result counts;
the worker service runs the job):

```bash
tools/ecs/ecsx.sh .tmp-session/tenant_backup.py TENANT=<tenant uuid>
tools/ecs/ecsx.sh .tmp-session/tenant_backup.py JOB=<job id>
```

Expected: `status` `succeeded`, `complete` true, `skipped` and `unregistered` empty, `sha256sums_sha256` 64 hex
characters. A failed job prints the error code only (never a database message).

### 2. Run the drill

Write the starter `.tmp-session/restore_drill.py`:

```python
import os, sys
from services.tenant_backup.restore_drill import cli
sys.exit(cli([a for k in ("TENANT", "BACKUP") if os.environ.get(k) for a in (f"--{k.lower()}", os.environ[k])]))
```

and run it (the pilot tenant and its newest backup when no variable is given):

```bash
tools/ecs/ecsx.sh .tmp-session/restore_drill.py TENANT=<tenant uuid>
```

Add `BACKUP=<job id>` to drill one given backup. In a shell of the container the same module runs as
`python -m services.tenant_backup.restore_drill [--tenant <uuid>] [--backup <job id>]`.

The drill never writes a live table: it loads every table into a temporary table of its own session (`pg_temp`,
`ON COMMIT DROP`) made from the live table's columns and types, and rolls the whole transaction back at the end. Then
it writes one audit row `tenant.restore_drill` (ids and counts only).

### 3. Read the result

The JSON it prints holds ids, table names, counts and digests, never a value of a row.

| Key | Pass when |
|---|---|
| `ok` | `true`: every digest matched and every table restored as many rows as the manifest lists (exit code 0 or 3) |
| `complete` | `true` (exit code 0). `false` with `ok: true` = exit code 3: the rows restored but the backup itself left a table out (`skipped` by the size cap, or `unregistered`) |
| `checksums_verified` | every table file and the manifest matched their `SHA256SUMS` line, and `SHA256SUMS` matched the digest kept in the job result |
| `manifest_rows` / `restored_rows` | equal; `mismatched_tables` empty |
| `tables[].live_rows`, `live_pk_matched`, `live_identical` | reported only: the tenant may have changed after the backup (`live_differs` names those tables) |
| `excluded` | the tables left out on purpose, with their reason (see "What it copies") |

Exit code 3 before the pilot has real data that matters: tell the tech lead (a larger cap or a split backup is a
design change, not a drill step).

### 4. Failure codes

A failure prints `{"ok": false, "error": "<code>"}` and exits 1 (2 for `not_configured`):

| Code | Meaning | Do |
|---|---|---|
| `no_pilot_tenant` | no tenant is marked pilot and no `--tenant` was given | pass `TENANT=<uuid>` |
| `bad_backup_id` / `no_tenant` | the id given is not a UUID, or the tenant has no row | check the ids |
| `no_backup` | no succeeded `tenant_backup` job of the tenant (or the job id given is not one) | take a backup (step 1) |
| `backup_of_another_tenant` | the job id given belongs to another tenant | use that tenant's job |
| `backup_not_ready` | the job has not succeeded or has no digest | wait for it, or take a new one |
| `object_missing` | a file is gone: the 7-day bucket rule took it | take a new backup |
| `sums_digest_mismatch` / `checksum_mismatch` / `manifest_mismatch` / `checksum_missing_file` / `sums_shape` | the stored copy changed or is incomplete | stop; incident ([incident response](../incident-response.md)) |
| `not_configured` | the container has no `DATABASE_URL` | check the CIS api task definition |
| `unexpected` | anything else: only the error class and SQLSTATE are printed | read `/ecs/aa-cis-dev` for `cis-restore-drill`, fix, run again |

### 5. Record it

Put the JSON and the date in `docs/audits/<date>-S<nnn>-cis-restore-drill/restore-drill.json` and update
`last_tested`, `tested_where` and `tested_evidence` of this page in the same root PR.

### A real one-tenant restore

The drill proves the copy restores; restoring a tenant's rows into the live tables after a loss is a separate decision
of the tech lead, under the DRY RUN procedure of `skill/aa-cis-schema/references/destructive-ops.md` (load the backup
into a scratch schema, compare, then insert parents first in the manifest's restore order). Never run an
instance-wide PITR while the pilot runs without telling the pilot agency first (root ADR 0019 d16). A tenant erased
by the offboarding saga is not restored from its backup: the erasure's manual checklist removes the backup prefix when
the erasure falls inside the backup's 7 days ([DSAR runbook](../../legal/dsar-erasure-runbook.md) section 4).

## TripPlanner

The **TripPlanner drill passed on Dev on 2026-11-15** for the synthetic tenant `pilot-rehearsal-01`: `passed` true,
every checksum matched, 4 tables, 42 rows restored out of 42 in the manifest, every row identical to the live one
([evidence](../../audits/2026-11-15-S281-session/verify/aa1093/tp-restore-drill/restore-drill.json)). The CIS drill
above passed on 2026-11-13.

### What is in place

| Piece | Where |
|---|---|
| The backup job | `tp_tenant_backup` in `tripplanner.job`, run by the TripPlanner jobs Lambda (AA-TripPlanner-Web `backend/jobs/tenant_backup.py`): daily for the tenant CIS marks pilot, on demand for any tenant |
| What it copies | `tripplanner.sessions`, `trip_drafts`, `trip_events`, `outbox` of one tenant, one fixed statement per table |
| The files | Gold bucket, prefix `exports/tenants/<tenant>/tripplanner/<backup id>/` (backup id = the job id): JSONL per table, a manifest and `SHA256SUMS`; the job result keeps the digest of `SHA256SUMS`. Kept 7 days |
| The drill | `tp_tenant_restore_drill` (op `restore_drill` of the jobs Lambda): loads the backup into `pg_temp`, compares counts and digests with the manifest and the live rows, rolls back |

### Steps (orchestrator, AWS CLI single line, MFA session of the Dev profile)

1. Back up one tenant (slug or id); the answer carries the job result:
   `aws lambda invoke --function-name aa-tripplanner-dev-jobs --cli-binary-format raw-in-base64-out --payload '{"op":"enqueue","kind":"tp_tenant_backup","payload":{"tenant_slug":"<slug>"}}' --cli-read-timeout 300 --profile <dev profile> --region us-west-1 out.json`
   Expected: `status` `succeeded`, `rows` per table, `sha256sums_sha256` 64 hex characters; note `backup_id`.
2. Run the drill on that backup:
   `aws lambda invoke --function-name aa-tripplanner-dev-jobs --cli-binary-format raw-in-base64-out --payload '{"op":"restore_drill","payload":{"tenant_slug":"<slug>","backup_id":"<backup id>"}}' --cli-read-timeout 300 --profile <dev profile> --region us-west-1 out.json`
3. Pass when `passed` is true, every `checks` entry is true, and every table has `manifest_rows` = `restored_rows` with
   `digest_ok` true. `live_rows` / `identical` are reported only (the tenant may have changed after the backup).
   `attention` true or a failed job: read the jobs Lambda log, fix, run again.
4. Record it like the CIS drill (evidence JSON under `docs/audits/<date>-S<nnn>-…/`, then `last_tested` and
   `tested_evidence` here).

## Booking

Booking has no per-tenant backup job: a partner agency's rows are recovered from the shared database (PITR) or, for
one agency, with the drill below, which proves that the agency's rows can be taken out and put back (go-live gate
GL-11). Run on Dev on 2026-12-16 with the synthetic rehearsal agency: passed, 1,726 of 1,726 rows in 48 tables, every
digest equal ([restore-drill.json](../../audits/2026-12-16-S314-booking-partner-drill/restore-drill.json)).

### What is in place

| Piece | Where |
|---|---|
| The drill | AA-Booking `python -m app.b2b.partner_restore_drill` in the Booking **api** container (role `booking`) |
| What it copies | Every table of the agency's footprint, with the predicates of the tenant erasure (`app/b2b/tenant_erase.py` `CENSUS` and `KEPT`): the partner row, its B2B cases and their status history, checks and supplier bookings, its quotes, holds, desk bookings, cancellations and departure fees, its agency invoices with their reminders and payments, and the notifications and audit rows of the footprint |
| The files | Format `booking-partner-backup/1`: `tables/<table>.jsonl.gz` (one `to_jsonb` row per line, byte order), `manifest.json` (rows and sha256 per table), `SHA256SUMS` written last; kept only in the container's `/tmp` when `--out` is given (never in a bucket) |
| The restore | In the same session: each file is decompressed and loaded into a `pg_temp` copy of the live table (`LIKE`, `jsonb_populate_recordset`), read back and compared; the transaction is rolled back, nothing stays |

### Steps (orchestrator, ECS exec, Dev only)

1. Pick a **synthetic** partner agency with B2B cases and invoices (never the pilot agency before its DPA, GL-16).
   Its tenant id is `booking.b2b_partners.tenant_id`.
2. Write the starter `.tmp-session/partner_restore_drill.py`:

   ```python
   import os, sys
   from app.b2b.partner_restore_drill import main
   sys.exit(main(["--tenant", os.environ["TENANT"]]))
   ```

   Add `"--out", "/tmp/partner-drill"` only to copy the files out of the container (a real recovery); without it nothing
   stays there.

   and run it in the Booking api container through the ECS exec wrapper ([Query the database through ECS
   exec](ecs-exec-s3-mediated.md); local output mode is the default for Booking):

   ```bash
   ECSX_SERVICE=aa-booking-dev-api tools/ecs/ecsx.sh .tmp-session/partner_restore_drill.py TENANT=<tenant uuid>
   ```

3. Pass when the JSON shows `passed` true, `mismatched_tables` empty, `manifest_rows` = `restored_rows` > 0, and every
   table `digest_ok` true. Exit 3 = it ran but a table did not come back whole: stop and tell the tech lead. Exit 1
   with `no_partner` (wrong id), `no_temp_privilege` (the role lost `TEMP`) or `unexpected` (read `/ecs/aa-booking-dev`
   for `booking-partner-restore-drill`): fix and run again.
4. Record it like the CIS drill: the JSON (ids, counts and digests only) in
   `docs/audits/<date>-S<nnn>-booking-partner-drill/restore-drill.json`, then `last_tested` and `tested_evidence` of
   this page, and the go-live gate line GL-11 gets the JSON as its proof (`python3 tools/ops/golive_gate.py render
   --write`, then `check`).
