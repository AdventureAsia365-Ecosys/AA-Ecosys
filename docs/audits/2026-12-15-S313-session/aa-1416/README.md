# AA-1416 live walk on Dev (S313, 15/12/2026)

Agency cancel passes the DMC cancellation fees on to the agency; AA never absorbs them. Run by the orchestrator on Dev,
synthetic agency and synthetic DMCs only. Booking at bk-098 (`/booking/health/ready`).

## Case

- B2B rehearsal `node tools/uat/b2b-e2e.cjs --run --keep-case --days-ahead 55` (run b2b20261215-6): 27/27 checks
  PASS, kept trip case TC-000064 (confirmed, departure 2027-02-08, deposit invoice AAT-2026-000024), two DMC lines:
  SR-000224 (contract DMC SUP-000019, net 2,160.00 USD) and SR-000223 (hand-priced DMC, no net).
- The first run (`--days-ahead 40`) stopped at step 9: Booking issued one full invoice (AAT-2026-000023) because the
  departure fell inside the balance days plus the invoice due days. Booking was right; the rehearsal tool waited for a
  deposit. Guard: root #1289 (the tool fails at once and names `--days-ahead`).
- The synthetic contract DMC had no cancellation tiers, so the first dry run showed no DMC fee. Fixture:
  `node tools/uat/b2b-fixture.cjs --cancel-tiers` (root #1295) published contract 54dab736 for SUP-000019 with tiers
  60+ days 0 %, 20+ days 40 %, 0+ days 100 % (E2E owner drafted, E2E pricing checker published).

## Walk (`aa1416_live_walk.py`, staff BFF as the Dev-only E2E owner)

| Step | Result | File |
|---|---|---|
| ready | PASS `/booking/health/ready` 200 lists bk-098 | — |
| dry run | fee rule `max_policy_or_supplier`; agency policy fee 0.00; SR-000224 fee 864.00 USD (40 % of 2,160.00, 55 days before) passed on; agency fee 864.00 USD; no `aa_loses` key; SR-000223 `no_net`, so `complete` false, `aa_net_usd` null and `contract_mismatch` true (by design: an unknown DMC fee is a mismatch, never an AA cost) | `dry-run.json` |
| cancel | 200; charged fee equals the dry run; 2 DMC cancel rows, both `asked`; fees visible with `pricing.read` | `cancel.json` |
| DMC confirmations | SR-000224 confirmed at 864.00 USD (equals the contract fee); SR-000223 confirmed at 150.00 USD with no contract fee: an audit row `b2b_cancellation.contract_mismatch`, reason `dmc_fee_above_contract` | `confirm-sr224.json`, `confirm-sr223.json` |
| My work tile | `cancellations_contract_mismatch` present, count 4 equals the audit list it opens (4); the old `cancellations_aa_loss` tile is gone | `tile.json` |

The dry-run check "AA net >= 0" of the walk script failed only because the script assumed both DMC fees are known;
with one fee unknown Booking reports the net as null and raises the mismatch, which is the AA-1416 design.

## Cleanup

`node tools/uat/b2b-e2e.cjs --cleanup` after the walk (see `cleanup.log` in the session scratch folder).
