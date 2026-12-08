# AA-1361 (lane b2b, stage 3, S308): the late run's price window of the B2B rehearsal fixture

`tools/uat/b2b-fixture.cjs` gets a third mode, `--price-window [--dry-run]`. The pure parts are in
`tools/uat/lib/b2b-fixture.cjs` (`lateWindow`, `uncovered`, `pricedSpans`, `latePlan`, `lateTourCheck`, `approveBody`, and
the write allow-list per identity and mode). The unit tests are in `tools/uat/tests/b2b-fixture.test.cjs`, and
`tools/uat/b2b-e2e.cjs` gets a hint when the hand quote is refused. Runbook X5 is
`docs/ops/runbooks/pilot-rehearsal.md`, fixture step 4. The issue's last Done-when line is "a booking 20 days out gets
one full invoice, due before departure". It is proved by `b2b-e2e.cjs --run --days-ahead 20`, which S307 could not
finish: the hand tour's only version (from `--apply`, today + 30 to today + 180) did not price day 6 of a trip that
starts 20 days out, and the quote answered 422 `aa_quote_refused`.

## Decisions

- **A separate mode, not a wider `--apply` window.** `--apply` picks a tour and a DMC, and leaves approval and the
  sellable switch to the tech lead. The late window is a top-up on a tour that is already approved and sellable, so it
  gets its own mode. Changing `windowFromDays` would not have helped: the published S306 version would still count as
  "covering the trip" for `--apply`, so no write would happen.
- **The E2E pricing checker approves.** Root ADR 0006a A10e-2 has, from the start, given the checker
  (`e2e-booking-pricing-checker@`) `POST /price-versions/{id}/approve` on synthetic plans, for the maker's versions only.
  The tool uses that write, through the Booking BFF and the diff SHA-256 it read (`GET /catalog/price-versions/{id}`).
  No ADR amendment is needed, and no new grant. The checker signs in lazily, only when a version waits for its
  approval, so a dry run or a covered window never asks for its e-mail code.
- **Coverage = Booking's own `in_force`.** `GET …/price-versions` already returns which version prices which dates
  today, after the overlap rule and the sale windows. The tool reads that, so it never guesses the winner. The fallback
  for an answer without `in_force` is the travel windows of the published versions whose sale window holds today.
- **Idempotent by gaps, not by version.** The tool writes only when a date of today + 15 to today + 60 (ICT) has no
  price. The day after an apply, the window moves by one day, but the `--apply` version still prices today + 61, so
  nothing is written. A daily run makes no new version until the late version's dates fall out of the window.
- **Order of states:**
  1. covered: nothing to do;
  2. blocked: another person's version waits on the window, so stop (exit 5);
  3. approve: the maker's own version already waits on the window, so the checker approves it and the tool reads again;
  4. import: dry run, import, submit, approve.

  At most one import per run. If the read back still shows a gap, the tool stops (exit 1) and names the dates.
- **Window 15 to 60 days (technical constants, not product settings).** A late run is `--days-ahead 14` to `29`. The
  hand tour starts after the contract tour (5 days on Dev): at most 29 + 5 = 34 days out, and at least 14 + 1 = 15. A
  unit test pins those cases. `--from-days` / `--to-days` change the window, bounded 1 to 330 like b2b-e2e.
- **Same amounts and operating DMC.** The workbook is the S306 one: Tours = the tour's current operating DMC (unchanged),
  Prices = b2b, USD, 1500.00 for 1 traveller, 1200.00 per person for 2+, single supplement 300.00. The new version wins
  on its own dates only (Booking's overlap rule, newest approval). The S306 version keeps pricing the later dates and
  is not superseded.
- **The write allow-list is now per identity and mode.** The maker in `--price-window` may import and submit only; it
  never creates a supplier, the job of `--apply`. The checker may approve only, and only in `--price-window`. `--plan`
  and `--dry-run` make no write at all. The same check runs twice: in the tool's `call()`, and in each browser
  context's route guard.

## Changed

- New `--price-window` mode with `--dry-run`, `--from-days`, `--to-days`. Its hand tour comes from `--hand-tour`,
  `UAT_B2B_HAND_TOUR` or `handoff.json`.
- `assertWrite(method, path, { who, mode })`. The old two-argument call keeps its meaning (maker, apply).
- `workbookSheets({ …, window })` takes an explicit window.
- In b2b-e2e step 2, a hand quote refused with `aa_quote_refused` names the day and the fixture command
  (`quoteRefusedHint`).
- Runbook X5: fixture step 4 and the late-run line.

## Tradeoffs

- **The late version stays published, like the S306 one.** The runbook already accepts that synthetic hand prices of a
  synthetic plan show catalogue-wide (A10e-2 "Exposure added"). Withdrawing the version after the run would need the
  checker's withdraw, which is not on this tool's list, and the next late run would make a new version.
- **No new admin setting.** The window and amounts are test parameters of a Dev-only rehearsal tool, not product
  policy (same rule as the S306 constants).
- **No live run from the lane.** The orchestrator runs the dry run, the apply and the rehearsal (live_steps).

## Should know

- Booking's `today()` is the UTC date and the tool's is the ICT date. They differ between 00:00 and 07:00 ICT. A
  15-day margin on the front of the window absorbs that.
- `import_draft` withdraws the maker's older open import draft of the tour when the file differs. A leftover draft from
  an interrupted run is replaced, never stacked.
- The checker's approval is refused 403 `e2e_synthetic_only` if a non-synthetic agency ever quoted or held the hand
  tour. The tool then stops with that code, and the fix is to pick another tour with `--apply`.
- Expected live result of the rehearsal after the fixture: check `full-invoice` ok, meaning one per-booking invoice of
  kind `full`, no `deposit` or `balance` invoice next to it, due before the departure.
