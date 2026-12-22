# AA-1467 (lane l2, S320): B2B rehearsal steps 11 to 14, tour scope, DMC-name walk, mail-recipient rule

`tools/uat/lib/b2b-e2e.cjs` (pure checks, `--tour`, write caps), `tools/uat/b2b-e2e.cjs` (preflight additions, steps
11 to 14, the mail probe, the shared trip cancel), `tools/uat/tests/b2b-e2e-steps-11-14.test.cjs`, runbook
`docs/ops/runbooks/pilot-rehearsal.md` (X5). Slice 1 only: `--check` and unit tests; no live `--run` yet.

## Decisions

- **`--tour <id> --tour <id>`** = the contract tour, then the hand-priced tour; refused next to `--contract-tour` /
  `--hand-tour` (one form). The run still needs two tours on two DMCs.
- **Tour scope, every mode but `--cleanup`.** A tour passes when it is a SYNTHETIC plan (the existing supplier guard)
  or a plan of the AA-1471 pilot rehearsal set (`GET /booking/rehearsal-set`, the A10h E2E administrator: the route is
  `staff.admin`) with an empty `blocked_by`. A blocked plan of the set (a real operating DMC, component, package or a
  price version of someone else) is refused even when its names read SYNTHETIC; an unreadable set refuses the run
  (fail closed, exit 5).
- **Mail rule in two halves.** Preflight (`mail-recipients-pre`, deciding): every DMC of the run is SYNTHETIC and every
  address it has (`contact_email`, `role_contacts[].email`) is on the E2E mail domain or empty, so even a mail the Dev
  redirect missed reaches nobody real. Live (`mail-recipients`, after step 14): each supplier request of the run and
  each DMC cancel told by `request_mail` either went to the staff inbox (`redirected`) or to a SYNTHETIC supplier with
  E2E addresses only; a supplier whose addresses cannot be read fails a mail that was not redirected.
- **DMC-name walk** over every JSON leaf AND key of every agency-facing answer (BFF and client host), each DMC name as
  written and with the `SYNTHETIC` mark stripped, lower case, needles of at least 6 characters (technical-constant of
  the walk, not a product setting). Runs in the preflight (`no-dmc-name-pre`) and at the end (`no-dmc-name-run`, with
  the names of every DMC step 14 asked). Paths only in the report, never the value.
- **Step 11** reconfirms through the A10h administrator (the A10e staff writer may request and confirm supplier
  bookings but not reconfirm). The writer requests and confirms the other DMC's booking first (caps `sb_request` /
  `sb_confirm` 1 -> 2). Readiness must list no blocker; a reconfirmation before `start - supplier_reconfirm_days` is
  recorded but the gate counts it only from then, which the check reports instead of failing.
- **Step 12** checks the release state, not an issued voucher: the run pays AA a deposit only and books at least 14
  days ahead, so Booking must say `waiting` for `payment` (and `date` while early) and refuse the download 409.
- **Step 13** checks the completion gates, not a completed trip: a completed CRM trip can no longer be cancelled
  (step 14, the cleanup), and Booking's case lifecycle moves only on the travel dates. It proves nothing but the dates
  is left (case live and ready, every DMC booking reconfirmed, the CRM trip booked on the plan's dates).
- **Step 14** cancels through the CRM (reason `client_request`, the agency's own client charge waived: that is the
  agency's business), then the administrator confirms each DMC cancel with its contract fee (0 in the cancellation
  currency when the contract gives none). Booking's staff read must show every run DMC asked and confirmed, SYNTHETIC,
  `aa_side.charged >= supplier_fees`, no `waived`, `aa_net >= 0` and `complete`.

## Changed

- Write allow-list: `sb_request` 2, `sb_confirm` 2, new `sb_reconfirm` 2, `sb_cancel` 2, new `sc_confirm` 4 (one per
  DMC exposure; pipeline phase only, never preflight or cleanup).
- The cleanup's CRM cancel moved into `tripCancelBody()` / `cancelTrip()`, shared with step 14. A trip step 14 already
  cancelled is not cancelled again, and the cleanup then waits for Booking's hold end of the supplier requests
  (`agency_cancelled_at` in the state). `cleanupPayout` cancels every DMC booking the run confirmed (`payout.booking_id`
  plus `payout.more_bookings`).
- `--keep-case` now skips steps 10 to 14 (warn rows for 11 to 14).

## Tradeoffs

- Steps 12 and 13 prove the gates, not the end states ("voucher issued", "trip completed"). Reaching them needs a
  booking paid in full inside the voucher release days and a trip whose dates passed, which the agency flow cannot
  make on a synthetic agency. Follow-up for the tech lead: a Booking DRY RUN of the case lifecycle with an as-of date,
  or a past-dated synthetic case fixture.
- The mail probe reads mail state Booking exposes (supplier requests, DMC cancels). The agency invoice and its
  reminders go to the synthetic agency (redirected outside prod) and are not in the probe yet.
- No new product threshold: the needle length and the write caps are technical constants of the rehearsal tool.

## Should know

- The preflight now signs in the A10h E2E administrator in `--check` too (the rehearsal set and the DMC reads).
- The Done-when live proof (`--run` 14/14 on the rehearsal set, the mail probe, the onboarding runbook on a new
  synthetic agency) is slice 2; this slice was checked by unit tests only.
