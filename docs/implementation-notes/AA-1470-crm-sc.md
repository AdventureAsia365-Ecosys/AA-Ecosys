# AA-1470 part 2, root side: a spare CRM owner for live checks (S330, 01/01/2027)

## Decisions

- **Reuse, no new user** (tech lead, 01/01/2027). `southern-cross-owner` exists with its secret, and no AA-Partner E2E
  Dev spec signs in as it, so live checks of the CRM can use it while that suite runs.
- **The refusal is per account.** The CRM API counts requests per member, so `assertE2eIdle(who)` refuses only the
  accounts E2E Dev also uses (`e2eDev: true`: `A`, `B`, `RO`). `SC` and `RA` pass. An unlisted name is refused.

## Changed

- `tools/uat/lib/crm-signin.cjs` (identity `SC`, `e2eDev`), `signin.cjs` (`crm-sc`), `pilot-guard.cjs` (`crm-sc` is held to
  `southern-cross`), their tests, the secrets register's consumer, the renamed Partner spec in the pilot runbook.

## Tradeoffs

- `e2eDev` repeats what AA-Partner `e2e/helpers/identity.ts` says: a spec there that starts using `SC` or `RA` needs the
  flag here.

## Should know

- Southern Cross Journeys has its own, smaller synthetic data (locale en-AU). Checks that need Sen Vang's data, its Booking
  partner row or its review set still use `A` and wait for E2E Dev.
- No dry-run scenario uses `crm-sc`. The first sign-in is not proven: this lane ran nothing against Dev.
