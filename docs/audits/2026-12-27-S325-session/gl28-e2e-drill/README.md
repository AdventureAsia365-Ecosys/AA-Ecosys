# One synthetic traveller erased end to end on Dev (S325, 27/12/2026)

Proof for go-live line GL-28. One synthetic person, with one `example.invalid` address, was found, erased and verified in
TripPlanner, Booking and CIS on Dev, following sections 2 and 3 of the
[data-subject request runbook](../../../legal/dsar-erasure-runbook.md). No real data was read or changed.

**Result: passed.** The lookup said `erased=NO` before and `erased=YES` after, with every `LEFT` count at 0. TripPlanner erased
25 rows and Booking redacted 4. **CIS held no row about this person, so its apply ran on 0 rows.** The erase switches were off
again at 05:46 UTC, read from the running tasks and the Lambda.

## The subject

| Row | Made by | Id |
|---|---|---|
| TripPlanner customer, session, trip A | Dev-only seed `gl28-e2e` | customer `2ae2cb8d-5021-5f0a-b40a-8ff0b7060e92`, trip `98c0b983-795c-5a56-9647-faaf50c51c4d` |
| Two planner trips sent to the synthetic E2E agency | rehearsal script | `2c3d3ff1-413a-44c4-81d0-3c62263dcedb`, `36d71e2e-16df-4793-8107-b1c3d02e8dd2` |
| CRM client of that agency | the agency's lead pull | `09289e30-22c7-4522-bcc1-7692229afce0` |
| Booking b2b case | deposit paid, hold confirmed | `02d3cd17-00cb-4445-8b6b-f726ad79d742` |

## Steps

Times are UTC on 27/12/2026. The tech lead approved both plans and the CIS fingerprint after seeing the DRY RUN counts.

| Runbook | Step | Result | Record |
|---|---|---|---|
| 2 | Lookup | `lookup=OK erased=NO`; left to erase: 6 rows by address, 20 rows of the sent trips, 4 in Booking | AA-CIS-Infra #1287, run 52048635296 |
| 3.1 | DRY RUN Booking | plan `9bc45f38`, 4 rows | [bk-dry.json](bk-dry.json) |
| 3.1 | DRY RUN TripPlanner | plan `7fe06109`, 25 rows | [tp-dry.json](tp-dry.json) |
| 3.3 | Manual snapshot `dsar-20261227-pre` | available, 03:16 | - |
| 3.0 | Switches on: CIS api and worker, Booking, TripPlanner jobs Lambda | exactly 4 resources changed | AA-CIS-Infra #1288, Terraform Apply 52049973814 |
| 3.4 | TripPlanner apply, verify | 25 rows; `rows_left` 0 | [tp-apply.json](tp-apply.json), [tp-verify.json](tp-verify.json) |
| 3.4 | Booking apply, verify | 4 rows; `rows_left` 0; version, hold and invoice kept by rule | [bk-apply.json](bk-apply.json), [bk-verify.json](bk-verify.json) |
| 3.7 | Lookup again, before the CIS step | `lookup=OK erased=YES` | run 52052732137 |
| 3.4b | CIS DRY RUN, apply, verify on `/admin/tenants/data-erasure` | no blockers; 0 rows; `verified: true`; verify 0 rows, `hash_stripped: true` | jobs `e65c992e`, `50e5cd7c`, `67a8f5e3`, 04:35 to 04:40 |
| 3.5 | Cognito | no traveller account in the lookup, so no user to delete | same lookup |
| 3.6 | S3 archive | `archive/booking/` holds no `inbox_events` archive | listed 04:43 |
| 3.7 | Lookup after everything | `lookup=OK erased=YES`; every `LEFT` 0; the kept case has no notes and no inquiry text | run 52058241583 |
| 3.8 | Hash count, snapshot | 0 CIS jobs hold this person's hash; snapshot: deleted at 05:48 UTC, DBSnapshotNotFound | same run |
| 3.9 | Sentry | 0 events for the customer id and for the name, last 24 hours, all projects | searched 04:47 |
| 3.0 | Switches off | exactly 4 resources changed; CIS api and worker false on task definitions 1470 / 1038; Booking false on 287; Lambda `false` | AA-CIS-Infra #1289, Terraform Apply 52058664720 |
| 3.10 | Record | one row in the [retention log](../../../legal/retention-log.md) | - |

The CIS approval and the click were the tech lead's, given in a separate session of the same day ("Duyệt 6d9291cb", 11:38 local
time), where an agent filled the form in the tech lead's signed-in browser. Seven screenshots are in the private media archive
under this folder's path ([how to fetch one](../../../ops/repo-media-archive.md)); they show a staff name, so they are not here.

## What the drill found

1. **The section 2 lookup missed agency travellers.** It matched the address and b2c cases only, and every new case is b2b. The
   new lookup starts from the client id the agency finds in its own CRM. The runbook is changed.
2. **The erase page has wrong text.** It says backups age out in 7 days (it is 14 on Dev) and that the business owner approved,
   whoever did. Fixed in AA-CIS-App PR 1999.
3. **One older CIS erasure job, of another subject, still holds a hash.** The runbook allows it: a DRY RUN that never reached an apply
   keeps the hash until its row is deleted after 30 days.

## What this does not show

1. **No CIS row was really redacted.** The 0-row apply proves the switch, the approval, the recount, the audit row and the hash
   strip only. CIS holds no traveller data by design.
2. The person has a seeded customer row and two sent trips. They are linked through the drill's subject, not by one customer row: an
   agency send never creates a customer row.
3. The guest session rows of the sent trips stay (a token hash, no name or address).
4. The staff mailbox (step 3.9) was not opened. A hold that comes from the CRM should send no staff mail; this was not verified.
5. The consent-test subject named in the gate title stays a DRY RUN subject: its b2c case is refused `not_synthetic` outside prod.
6. Archived b2c money rows and the Cognito user delete had nothing to act on.
7. Automated backups hold the erased rows until they expire, 14 days on Dev.
