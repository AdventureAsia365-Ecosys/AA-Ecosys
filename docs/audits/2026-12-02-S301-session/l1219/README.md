# S301 lane l1219 — AA-1219 USD only in every currency control

Branch `feat/aa-1219-currency-select` in AA-CIS-App, AA-Booking and AA-Partner (worktrees `.tmp-session/wt/s301-l1219-*`).

Evidence (local, 02/12/2026):

- Kit lint `check-currency-literals.mjs`: before the change CIS 1 list (Reference prices, 29 codes), Booking 5
  (tariff, case, desk, selling, cost), Partner 2 (tariff, ledger decimals). After: **0 / 0 / 0**, asserted by a unit
  test in each app (`lib/aa1219Currency.test.mjs`, `lib/aa1219Currencies.test.mjs`, `tests/aa1219Currencies.test.ts`).
- CIS pre-push green except `frontend_tsc` (linked node_modules Sentry types, unrelated); Booking pre-push green except
  `test_kit_provenance` (lock `"ref": "local"` until the re-sync to the merged CIS sha); Partner the same.
- No screenshots: Dev live check (only USD offered) is the orchestrator's step after deploy.
