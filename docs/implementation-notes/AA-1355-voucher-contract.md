# AA-1355 — S308 stage 2: booking.b2b.v1 1.22, traveller vouchers (ADR 0024 decision 13)

Root side of the voucher slice built in AA-Booking (`docs/implementation-notes/AA-1355-hold-tz-vouchers.md` there).

## Decisions

- **Contract 1.22, a minor with one removal.** `Voucher.supplier` (the DMC company, 1.7) is removed and the schema no
  longer allows it; `Voucher.place` (`name`, `address`, nullable) and the required `BookingVouchers.release` are added.
  Removing a response field breaks a 1.7 reader in theory, but no consumer reads this route: the CRM prints its own
  voucher of an AA line ("Adventure Asia", never the DMC). Kept as a minor so the CRM pins nothing new.
- **Field policy.** `("BookingVouchers", "supplier")` lost its exemption. `address` is a PII field name for the policy,
  so `("BookingVouchers", "address")` is exempt there only: it is the hotel's address, not a person's. Everywhere else
  in the contract `address` stays refused.
- **Data standards v1.21** narrows the DM-6.11 exception to the place of service and records the release rule. It is a
  text alignment with ADR 0024 decision 13, which the tech lead accepted in S305; root PR under DM-11.5.

## Changed

- `docs/contracts/booking.b2b.v1.openapi.yaml`: version 1.22, Minor 1.22 text, the data filter sentence, the vouchers
  path text, `BookingVouchers.release`, `Voucher.place`, `confirmation_ref` description.
- `tools/contracts/check_contracts.py` + its test: the exemption set above.
- Samples: `vouchers-issued-valid.json`, `vouchers-waiting-valid.json`, `vouchers-with-supplier-invalid.json`.
- `docs/contracts/README.md`: the 1.21 and 1.22 rows of `booking.b2b.v1`.
- `docs/architecture/data-standards/02-data-management.md` (DM-6.11, §6.1) and `README.md` (version 1.21, changelog).
- `docs/adr/0024-contract-driven-b2b-policies.md`: Note S308 (b), how decision 13 is built, and five open questions on
  surcharges and the CRM voucher.
- `docs/guides/booking-admin-runbook.md` + `.vi.md`: the Vouchers button.

## Tradeoffs

- 200 with an empty list and a `release` block while the vouchers wait, rather than a new 409 code: the CRM need not
  learn a new error, and the answer says from when.
- `waiting_for` is a list (every reason at once) rather than the first reason, so the agency sees the whole picture.

## Should know

- The data standards README header said "Version 1.19" while the changelog already had 1.20; it now reads 1.21.
- Surcharge lines on the final quote are not specified anywhere (ADR 7f keeps enforcement for later). The open
  questions are in the ADR note, not built.
