# Supplier links for the old sheet tours (S301, sheet row 17) — DRY RUN plan

Date: 2026-12-02. Status: **plan ready, writes not run** (they need a real staff session, see "Why it stopped").

## Before (measured live, read-only)

- CIS Supplier links: **917** source tours unlinked (844 of them live), **0** with a suggestion, 1 linked.
- Booking has 15 suppliers, all synthetic test records; none matches a tour provider.
- The 917 tours carry **57** distinct provider texts (**56** after the CIS name normalising: two spellings of one
  provider merge), plus **46** tours with an empty provider. Countries: 14, all in the Booking country list.

Cause of "0 suggestions": the CIS matcher (`services/content_workspace/suppliers.py`, `suggestion()`) links a tour
only when exactly one non-inactive Booking supplier has the same normalised name and no contradicting country. No such
supplier exists yet.

## Plan (`plan.json`, kept outside the repo)

- Create **55** Booking suppliers, one per normalised provider name: name = the provider text (the most common spelling,
  inner spaces collapsed), category `dmc`, country = the tours' country when all its tours are in one country, else
  none (5 providers span several countries). No contact, no bank account, no contract. `POST /booking/suppliers` always
  creates a supplier **pending** (activation is a second person's step), so none of them is sellable. Internal note:
  "Created from the tour sheet provider name (S301); details to be completed by contracting".
- Not created: **adventure.asia** (18 tours) — these are Adventure Asia's own tours; AA is not its own supplier.
- No provider text looks like a person's name. Flagged for contracting (created anyway, 7): 4 booking platforms
  (the real operator is unknown), one name that reads like a product, one trading name, one name with a description in it.
- Then CIS Supplier links › apply-suggestions: DRY RUN, then apply in batches of `bulk_max` = 100 (about 9 calls).

Simulated with the CIS matcher itself (imported, not re-written): **853** tours would link; **64** stay unlinked =
46 empty provider + 18 adventure.asia. Both are explainable leftovers.

Supplier names are kept outside this public repo (they are commercially sensitive, see the S295 DB-01 fix); per-country totals:

| Country | Suppliers created | Tours | Flagged |
|---|---|---|---|
| LK | 2 | 126 | 0 |
| CN | 2 | 103 | 0 |
| IN | 3 | 151 | 0 |
| NP | 3 | 83 | 0 |
| several countries | 5 | 148 | 0 |
| PH | 2 | 46 | 1 |
| TW | 1 | 30 | 0 |
| BT | 2 | 32 | 0 |
| MN | 1 | 17 | 0 |
| JP | 11 | 51 | 1 |
| PK | 2 | 14 | 0 |
| TH | 12 | 30 | 1 |
| KR | 9 | 22 | 4 |
| **Total** | **55** | **853** | **7** |

## Why it stopped before the writes

The E2E staff sessions are read-only by design (root ADR 0006a A10/A10b/A10e): the CIS E2E admin gets
`403 e2e_read_only` on `apply-suggestions` even for a DRY RUN (checked live), and the Booking E2E writers may create
only suppliers whose name starts with "SYNTHETIC". Real supplier records therefore need a real staff session:
Booking `supply.write` (admin or contracting) and CIS `content.publish`. No new API is missing.

## How to run it (tech lead, about 10 minutes)

`l22-write.cjs` (a copy is here; run it from `.tmp-session/S301/l22-suppliers/` next to `plan.json`):

1. `node l22-write.cjs signin booking` and `node l22-write.cjs signin cis` (a browser window opens; sign in).
2. `node l22-write.cjs create` (DRY RUN), then `node l22-write.cjs create --apply` (skips names that already exist).
3. `node l22-write.cjs link` (DRY RUN: expect 853 matches), then `node l22-write.cjs link --apply`.
4. `node l22-write.cjs measure` (read-only E2E): expect 64 unlinked (46 empty provider + 18 adventure.asia).
5. Delete the two `.state-*-writer.json` files.
