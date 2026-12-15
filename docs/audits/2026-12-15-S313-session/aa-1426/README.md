# AA-1426 live check on Dev (S313, 15/12/2026)

When a DMC confirms its cancellation fee after the agency was charged, Booking recomputes the agency's charge by the
cancellation's fee rule and bills or credits only the difference. Synthetic agency and DMCs only.

Shipped: root #1301 (retention row), AA-Booking #487 (migration bk-099, applied), AA-Booking #488 (code, merged
7f4d9aea, Deploy Dev api + admin success). CI found two problems the lane's local run did not:

- `SELECT … FOR UPDATE` on `booking.b2b_cancellations` needs UPDATE privilege, which the app role does not have (the
  table is append-only). The adjustment writers now take a transaction advisory lock on the cancellation id.
- A replay of bk-021 in the shared CI database (`REVOKE UPDATE ON TABLE`) drops bk-047's column grant, so one test
  restores it. Dev itself keeps the grant (checked live: column UPDATE true, table UPDATE false).

## Walk (case TC-000065, rehearsal run b2b20261215-7, 27/27 checks, departure 55 days out)

| Step | Result |
|---|---|
| Agency cancel (staff, for the agency) | fee 864.00 USD (the contract DMC's 40 % tier) |
| Before the hand-priced DMC answers | adjusted 0.00, charged 864.00, AA net unknown (`complete` false) |
| Contract DMC SR-000225 confirms 864.00 | no change |
| Hand-priced DMC SR-000226 confirms 150.00 | **adjusted +150.00**, charged 1,014.00 = DMC fees 1,014.00, **AA net 0.00** |
| The same confirmation again | no new adjustment (charged stays 1,014.00) |
| Settlement | one adjustment row (`dmc_confirmed`, 150.00) and one line of 150.00 on the agency's settlement **draft** |

Screenshots: `case-dmc-cancel-card-desktop.png` and `-mobile.png` show "Adjusted after the cancel 150.00 USD",
"Charged in all 1,014.00 USD", the badge "Billed to the agency 150.00 USD" on SR-000226 and "AA net 0.00 USD". Raw API
answers: `walk.json`. The case was cleaned up afterwards (`b2b-e2e.cjs --cleanup`).
