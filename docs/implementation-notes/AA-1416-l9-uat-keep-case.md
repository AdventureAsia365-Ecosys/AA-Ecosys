# AA-1416 (lane l9, S313): the B2B E2E tool keeps a confirmed case for the live walk

`tools/uat/lib/b2b-e2e.cjs` (option, hand-off shape), `tools/uat/b2b-e2e.cjs` (the kept run, `execute()`, the
idempotent cleanup), `tools/uat/tests/b2b-e2e.test.cjs`, runbook `docs/ops/runbooks/pilot-rehearsal.md` (B2B section,
step 2).

## Decisions

- **Why.** The AA-1416 live walk (agency cancel: dry run, cancel, each DMC's confirmation, the contract mismatch tile)
  needs a confirmed synthetic FIT case with two DMC lines. A `--run` always cleaned its own run in `main()`'s
  `finally`, so no confirmed case survived.
- **`--keep-case`, with `--run` only.** `parseArgs` refuses it with `--check` or `--cleanup` (a check writes nothing,
  a cleanup keeping something contradicts itself).
- **Where the kept run stops.** After step 9 (client accepted, deposit recorded, hold confirmed, Booking's per-booking
  invoice issued) and the final leak check. Step 10 (Generate, supplier booking, bill, payout attempt) is skipped (a
  `warn` row says so): the walk cancels the case, and a bill or a payout on it would only add cleanup.
- **The DMC lines are the confirmed supplier requests.** Before step 10 the case has no supplier bookings (Generate is
  manual, step 10). Booking's AA-1416 cascade counts a confirmed supplier request with no booking as a DMC exposure,
  so the case still has two DMC lines. The hand-off lists each DMC's code and id with its request code and status;
  `supplier_bookings` lists the case's supplier bookings when someone ran Generate (usually empty).
- **Hand-off.** `L.keptCase()` (pure) builds it from the state, the staff's case read
  (`GET /trip-cases/<id>/supplier-bookings`, for the case code and status) and the desk list. It goes to the state
  (`kept_case`), to `report.json` (`kept_case`), to `tools/uat/work/b2b-e2e/kept-case.json` (mode 600) and to the
  console. Ids, codes, dates and statuses only: no supplier name, no person, no link.
- **The kept run stays owed.** `execute()` (the body `main()` had, now exported for tests) skips the run's own cleanup
  only when the hand-off was written (`run.kept`). A kept run that stopped earlier has nothing worth keeping and is
  cleaned as before. The run is never marked clean, so `cleanupQueue()` keeps it and `--cleanup` (or the next `--run`)
  cleans it.
- **Idempotent cleanup.** A CRM trip already at `cancelled` gets a passing `cleanup-cancel` row ("trip already
  cancelled") and no write. A staff withdraw that is refused is read again: a request no longer live ("already ended",
  for example withdrawn by the walk's booking cancel) is not a leftover. The invoice check already accepts the void
  invoice Booking's cancel leaves. Once a kept run is clean, `kept-case.json` is removed so a later walk cannot pick up
  a cleaned case.
- **No new threshold.** No setting was added; the 2-line check on the hand-off is a test assertion of the tool.

## Changed

- `parseArgs`: `keepCase`; `USAGE` line.
- `keptCase()`, `keptCaseLines()` (exported).
- `Run.keepCase(plan)`; `pipeline()` stores the hand-priced tour's request code and skips step 10 with `--keep-case`.
- `cleanupAll()` removes the hand-off file of a run that is now clean; `cleanup()` and `cleanupRequests()` as above;
  `report()` adds `kept_case`.
- `main()` now calls `execute(run, opts)`.
- Tests: option parsing and the refused combinations; the hand-off shape; `keepCase()` writes state, report and file
  and the run stays owed; `execute()` with `--keep-case` cleans the earlier owed run but never the kept one, and
  without it cleans both; a kept run that stopped before its hand-off is cleaned; the cleanup of an already-cancelled
  kept case writes nothing, passes every check, marks the run clean and removes the hand-off, and a second
  `--cleanup` has nothing to do; a request withdrawn between the read and the staff withdraw is not a leftover.

## Tradeoffs

- No Generate on the kept case. The walk's `confirm` of a request-backed line records the fee without cancelling a
  supplier booking. If a walk needs supplier bookings, a staff member can run Generate on the case.
- A `--run` while a case is kept cleans that case first (it is owed). Run the walk before the next rehearsal.
- The CRM side of a Booking-side cancel: the walk cancels in Booking. `crm_booking_sync` closes the CRM lines, and the
  CRM trip may stay booked. The cleanup then cancels the CRM trip as usual (charge waived); Booking answers its cancel
  with the stored cancellation.

## Should know

- Live order: `node tools/uat/b2b-e2e.cjs --run --keep-case --days-ahead <inside a paid tier>`, then the walk
  (`.tmp-session/S313/l0-aa1416/aa1416_live_walk.py`) on `trip_case_code` from `kept-case.json`, then
  `node tools/uat/b2b-e2e.cjs --cleanup`.
- Not run live from this lane (no AWS, no Dev writes in a lane).
