# AA-1355 follow-up — no free cancel after a final quote; B2B data filter policy (root half, S305)

The root half of the tech lead decision of 05/12/2026. App halves: AA-Booking and AA-Partner
`docs/implementation-notes/AA-1355-no-free-cancel.md`; AA-Booking `docs/implementation-notes/AA-1355-e2e-supplier-answer.md`
(A10e-7).

## Decisions

- **ADR 0023 Note S305** supersedes decision 7 (the legal guard): the agency is told and decides; a cancel follows the
  normal policy and fees. Decision 7 stays in the file, marked superseded, for the record.
- **Contract `booking.b2b.v1` 1.19:** `FinalQuote.free_cancel`, `FinalQuote.free_cancel_above_pct` and
  `fee_basis.free_cancel` (CancellationResult, LineReduction) are `deprecated: true`, still optional (a 1.18 reader and
  a cached 1.18 answer stay valid), never sent. The sample of a big rise no longer carries them.
- **Data filter policy written down** as data standards DM-6.11 and Part B §6.1 (v1.20), and **guarded in CI**: the
  `booking.b2b.v1` field policy of `tools/contracts/check_contracts.py` now refuses a supplier's name, code, contact,
  notes or answer reference and AA's margin / markup anywhere in the contract, with four required rejected samples
  (`supplier_name`, `supplier_ref`, `margin`, `internal_notes`). The reviewed exception is a new `Policy.exempt_fields`
  (component, property): the voucher's `supplier` (provider name) and `confirmation_ref`, the confirmation's
  `supplier_confirmations`. In a sample, the component is the sample's `schema`.
- **Legal register:** the row of 2026-12-04 is marked superseded (kept as history) and a row of 2026-12-05 records the
  new rule and its open points for counsel.
- **ADR 0006a A10e-7:** the E2E write that records a synthetic supplier's answer.

## Changed

- `docs/adr/0023-provisional-and-final-b2b-quote.md`, `docs/adr/0006a-*.md`, `docs/contracts/booking.b2b.v1.openapi.yaml`,
  `docs/contracts/README.md`, samples under `docs/contracts/samples/booking.b2b.v1/` (one renamed, one edited, four
  new rejected), `docs/legal/register.md`, `docs/architecture/data-standards/02-data-management.md` and `README.md`,
  `tools/contracts/check_contracts.py` and its tests.

## Tradeoffs

- An exemption list in the checker vs leaving `supplier` unforbidden: forbidding it everywhere and listing the three
  document fields makes any new supplier field a reviewed change of the checker.
- Data standards version 1.20: another S305 lane already took 1.19 today; if a third lane lands first, renumber.

## Should know

- No migration, no setting, no paid call. Docs and the checker only.
