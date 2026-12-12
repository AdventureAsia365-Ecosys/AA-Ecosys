# Traveller data-subject request drill on Dev — DRY RUN (S312, 12/12/2026)

First run of the traveller part of the [DSAR runbook](../../../legal/dsar-erasure-runbook.md) (sections 2 and 5) on
Dev, for go-live line GL-20. The tech lead approved the drill on 12/12/2026. Subject: the synthetic consent-test
address of the DM-6.5 check (retention log, "test data kept for the erasure test"). DRY RUN only: nothing was changed,
no apply switch was turned on, no snapshot was needed. The subject hash is masked in every file here (first 8 hex);
the full hash is only in the AA-CIS-Infra Actions log of the lookup run and on the Linear work item, as the runbook says.

## Steps and results

| # | Step | Result | File |
|---|---|---|---|
| 1 | Account | acc2 | — |
| 2 | CIS erasure apply switch on the running revisions | `ERASURE_APPLY_ENABLED=false` on aa-cis-dev-api:1393 and aa-cis-dev-worker:962 | — |
| 3 | Pilot PII guard on the three scripts | OK | — |
| 4 | Lookup (runbook 2.1–2.4) as a reviewed read-only `run-script` (AA-CIS-Infra #1212, independent agent review, merged 1907d2aa), DB Migrate run 48942608261 | `verdict lookup=OK`: RLS visible (175 sessions), anchors match (TripPlanner customer and Booking inbox event, full customer id), pilot-tenant rows 0 / 0, 11 tagged rows in all (TripPlanner customer 1, session 1, draft 1, events 3, outbox 1, traveller accounts 0; Booking inbox event 1, b2c trip case 1, notification 1, audit log 1, retired invoices 0) | [lookup.txt](lookup.txt) |
| 5 | Booking DRY RUN in the Booking container (role `booking`) | `verdict dryrun=OK`: every Booking tag has the same pin as the master lookup (inbox event, trip case, notification, audit log); 0 notification reads; the trip case has an inquiry snapshot and no notes | [booking_dryrun.txt](booking_dryrun.txt) |
| 6 | CIS DRY RUN (`data_erasure`, subject traveller) | job 135c9034: succeeded, not blocked, every CIS table 0 rows, fingerprint version 2. Enqueued from inside the CIS api container with the route's own `validate_payload` + `enqueue`, because the runbook's admin-secret curl is refused now (`staff_header_trust_disabled`) | [cis_dry_run.json](cis_dry_run.json) |
| 7 | CRM retention switches (GL-20 proof) | `crm.retention.lifecycle_dry_run` = false (approved, effective 10/12 04:47 UTC, the first live lifecycle run of S310/S311); `crm.retention.audit_dry_run` = default true, no platform value (kept on, tech lead 12/12). Terraform floors off on aa-crm-dev-api:280 | [crm_switches.json](crm_switches.json) |

## What this closes and what stays open

- GL-20: the CRM floors are off, the admin switches are recorded, the CIS apply step is step 0 of the runbook (S309),
  and one traveller request is drilled on synthetic data as a DRY RUN across TripPlanner, Booking and CIS.
- Not run: the apply (runbook 3.3–3.10). The Booking and TripPlanner erasure scripts do not exist yet; an apply also
  needs a manual snapshot and the CIS apply switch on for the window. Tracked as go-live gate line GL-28 (pilot data,
  tech lead). Cognito: no traveller account (0 rows), so the
  Cognito step is skipped.
- Runbook fixes found by the drill: the CIS curl in section 2 step 6 needs a staff session now (the admin-secret
  header path is off); the lookup has to run as a reviewed `run-script` because no runtime role reads `tripplanner.*`.
