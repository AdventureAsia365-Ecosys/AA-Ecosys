# AA-1110: the E2E business owner, root part (A10j)

A permanent Dev test account for the business owner's add and lock right (S326).

## Decisions

- ADR 0006a A10j holds the decision; the account never holds the business-owner marker.
- The walk has two steps. `admin-lock` is apart because it takes `e2e-cis-admin@` out of use until the E2E owner enables it.
- The walk uses one fixed synthetic person. A rerun reports the add as skipped, so a skipped add is never read as proof.
- The trigger holds the address until AA-Partner caps it (ADR A10j, Cross-app). The AA-Partner change is not part of
  this lane.

## Changed

- `docs/adr/0006a-identity-phase1-amendments.md`, `docs/ops/runbooks/pilot-rehearsal.md` (X6).
- `tools/uat/lib/signin.cjs` (identity `cis-business-owner`), `tools/uat/lib/mailbox.cjs`.
- New `tools/uat/staff-add-lock-walk.cjs` and its unit tests.

## Tradeoffs

- Proving the add again needs a new `--address`; each one leaves a locked synthetic account.

## Should know

- The walk works only after the CIS migration, the CIS deploy, the AA-Partner change on Dev, the Terraform apply with
  `identity_e2e_business_owner_enabled = true` and the row on Platform > Staff.
- A real person's row is never tried live: the CIS unit tests hold those refusals.
