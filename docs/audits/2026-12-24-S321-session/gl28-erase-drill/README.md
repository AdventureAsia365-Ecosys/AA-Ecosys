# Traveller erase commands drilled on Dev — Booking and TripPlanner (S321, 24/12/2026)

Partial proof for go-live line GL-28. GL-28 **stays open**; the gaps are listed at the end. The Booking and TripPlanner
erase commands of the [customer data erase runbook](../../../ops/runbooks/customer-data-erase.md) each ran a DRY RUN,
an apply and a verify on Dev, on synthetic data only. The tech lead approved both erase windows on 24/12/2026. The
subjects were a b2b case of the synthetic E2E agency (Booking) and a traveller made by the Dev-only seed in the
synthetic E2E tenant (TripPlanner). These are two separate subjects. No real data was read or changed.

The commands, each reviewed by two independent reviewers in its lane before merge:

- AA-Booking #533 (migration bk-109, the scoped write path), merged 62e5ee30.
- AA-Booking #534 (the erase command), merged ce43af5b.
- AA-TripPlanner-Web #384 (`tp_traveller_erase`), merged 12ee29e0.
- AA-CIS-App #1971 (migration 565: `is_synthetic` on `catalog.v_tenant_tripplanner_v1`, contract tenant.entitlements.v1
  1.15), merged 65d7040c.
- AA-TripPlanner-Web #385 (markers read there, the seed `tp_synthetic_traveller_seed`), merged and deployed 753ee38d.

## Booking (`app.retention.subject_erase`, in the Booking API container)

| # | Step | Result | File |
|---|---|---|---|
| 1 | Subject | Trip case TC-000038: b2b, source crm, agency of the synthetic E2E tenant | — |
| 2 | DRY RUN | audit 9cd952ec, plan `6042d905…` | — |
| 3 | Window open | AA-CIS-Infra #1264 opened both switches (Booking and the TripPlanner jobs Lambda). Terraform Apply 51547063213 ran, then Booking Deploy Dev was re-run so the Booking API task definition carries the switch on. | — |
| 4 | Apply with `--expect-plan` = the DRY RUN plan | run 79e6fea4, status ok. 10 rows redacted: status history 2, supplier bookings 1, notifications 2, audit logs 5. Kept by rule: versions 1, holds 1, agency invoices 2. | — |
| 5 | Verify | status ok, `rows_left` 0 | — |
| 6 | Window closed | AA-CIS-Infra #1266, Terraform Apply 51552437591: both switches `false` again | — |
| 7 | Verify re-run for this record (read-only) | run 1dad56b2, status ok, `rows_left` 0, kept rows unchanged | [bk-verify-recheck.json](bk-verify-recheck.json) |

Steps 2 and 4–5 were read from the command output in the session. Only the read-only verify can be re-run now that
the rows are redacted, so it is the file kept here.

In the same window, a TripPlanner apply on the DSAR consent-test customer was refused `tenant_markers_unknown`, with
0 rows changed. The tripplanner role could not read the CIS synthetic marker; #1971 and #385 fixed that. The
consent-test subject was not applied again afterwards. Per the runbook's "Dev drill", it stays a DRY RUN subject.

## TripPlanner (`tp_traveller_erase`, jobs Lambda `enqueue`)

| # | Step | Result | File |
|---|---|---|---|
| 1 | Seed `gl28-drill` on the E2E tenant | job 56ef6f46: ok, created customers 1, sessions 1, trip drafts 1, trip events 2 | [tp-09-seed-enqueue.json](tp-09-seed-enqueue.json) |
| 2 | Same seed again (idempotent) | job 93a16cea: ok, same ids, created all 0 | [tp-10-seed-again.json](tp-10-seed-again.json) |
| 3 | DRY RUN by customer id | job d98ff560: plan `b1de5048…`, 5 rows (events 2, drafts 1, sessions 1, customers 1, outbox 0, traveller accounts 0), no marker refusal | [tp-11-dryrun.json](tp-11-dryrun.json) |
| 4 | Window open | AA-CIS-Infra #1268 (`tripplanner_jobs_tenant_erase_apply_enabled = "true"`), Terraform Apply 51568324920: 1 changed, jobs Lambda `TENANT_ERASE_APPLY_ENABLED` true | — |
| 5 | Apply with `expect_plan` = the DRY RUN plan | job bf4deeca: ok, 5 rows, `rows_after` 0 in every table | [tp-12-apply.json](tp-12-apply.json) |
| 6 | Verify with `trip_ids` = the apply's `trips_resolved` | job b31af4e9: ok, `rows_left` 0 | [tp-13-verify.json](tp-13-verify.json) |
| 7 | Window closed | AA-CIS-Infra #1269, Terraform Apply 51569450559: 1 changed, the jobs Lambda switch is `false` again | — |

Two calls before step 5 sent the payload key `mode`, which the command does not accept. Both were refused
`unknown payload keys` and changed nothing.

**Approval.** The tech lead approved the windows. The TripPlanner DRY RUN count was not shown to him before the
apply: the agent ran it under the Dev rule for synthetic data (approval steps on Dev run with E2E identities, S315).

## What this does not show (why GL-28 stays open)

1. **One subject end to end.** The line asks for one apply drilled on one subject. This drill used two unrelated
   synthetic subjects, so the chain the runbook describes was never run for one person: the DSAR section 2 lookup,
   then both commands on its ids. The runbook's own example is one traveller planned in TripPlanner and handed to
   Booking as a b2b case.
2. **Section 3 verification (step 7).** Each command ran its own verify. The section 3 step 7 verification was not run:
   re-run the section 2 lookup, the CIS verify DRY RUN, and the Cognito check. The seeded traveller has no Cognito
   account (`account_ids` [], traveller accounts 0). Section 3 steps 5, 6, 8 and 10 were not exercised either.
3. **Snapshot.** No manual pre-erasure snapshot was taken, because every erased row was synthetic and made for the
   drill. The snapshot stays required for a real request ("Before you start" in the runbook).
4. **CIS apply.** The windows used the Booking and TripPlanner switches. No CIS traveller apply ran (section 3 step 4b,
   CIS apply switch on). GL-20's CIS DRY RUN was on the consent-test subject, not on these subjects.
5. **Consent-test subject.** The line names it. It stays a DRY RUN subject: its b2c Booking case is refused
   `not_synthetic` outside prod.

Next: one synthetic traveller planned in the E2E tenant and handed to Booking as a b2b case of the E2E agency. Run the
whole section 2–3 procedure on it: lookup, snapshot, both commands and the CIS apply in their windows, then the
step 7 verification.
