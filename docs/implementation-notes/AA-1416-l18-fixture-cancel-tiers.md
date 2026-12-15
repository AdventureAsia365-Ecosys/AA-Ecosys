# AA-1416 (lane l18, S313): the B2B fixture gives the contract DMC's contract cancellation tiers

`tools/uat/b2b-fixture.cjs` gets a fourth mode, `--cancel-tiers [--dry-run] [--contract-dmc SUP-000019] [--tiers
60:0,20:40,0:100]`. The pure parts are in `tools/uat/lib/b2b-fixture.cjs`. The unit tests are in
`tools/uat/tests/b2b-fixture-cancel-tiers.test.cjs`, with one changed assertion in `tools/uat/tests/b2b-fixture.test.cjs`.
The runbook entry is `docs/ops/runbooks/pilot-rehearsal.md` X5, fixture step 5.

Why: the live walk cancels a confirmed synthetic FIT case inside a fee tier. Booking reads a DMC's fee from the
`cancellation_tiers` of the supplier's newest published contract in force on the service day (`TIERS_SQL` in
AA-Booking `backend/app/b2b/cancel_costs.py`). The contract DMC of the rehearsal has a contract but no tiers, so
every DMC line answered `no_tiers` and no fee was passed on.

## Decisions

- **A new contract, not an edit.** A published contract and its terms are fixed in Booking (409 `contract_locked`). The
  only way to change the tiers in force is a newer published contract. That is the same as "export, edit, import back",
  which Booking documents for a contract change.
- **The draft is the E2E owner's, not the E2E pricing maker's.** The maker's allow-list (AA-Booking
  `app/auth/e2e_staff.py` E2E_WRITERS) has the rate-sheet import and the contract status PATCH. It has no
  `POST /suppliers/{ref}/contracts`, no `PUT /contracts/{id}/terms` and no `PUT /contracts/{id}/commercial-rules`, so
  the maker cannot write tiers. A rate-sheet import draft carries no structured tiers. Publishing it would also need
  `acknowledge_checks` whenever the review warns, and the checker's body must be exactly `{"status": ...}`. The Dev-only
  E2E owner (root ADR 0006a A10h, `lib/signin.cjs` booking-owner) is a plain administrator, so Booking lets it create a
  contract and write its terms. Booking does not fence it to synthetic records, so this tool does (rule D6, below).
  Widening the maker's allow-list would be a Booking change, outside this lane. No new grant and no ADR change.
- **The E2E pricing checker publishes.** A10e-3 already lets it publish contracts of the maker's synthetic supplier
  (Booking checks `CONTRACT_SYNTHETIC_SQL`). It wrote nothing on the draft, so the maker-checker rule accepts it. The
  owner wrote the draft, so it cannot publish.
- **A faithful copy.** The draft copies the contract in force on the walk day (today + 55):
  - title + " (cancellation tiers)";
  - reference, currency, payment and cancellation wording;
  - its validity, widened to cover today + 15 to today + 180;
  - its full terms (deposit, balance or credit days, child %), with the tiers replaced;
  - its five DMC commercial rules.

  The newest published contract also answers the payment terms and the commercial rules (`app/terms/dmc.py`), so a
  copy without them would change those for the walk. The new contract has no rates, so prices keep coming from the
  older contract: the rate order picks the newest contract that has a matching rate.
- **Idempotent.** The check mirrors `TIERS_SQL` in JavaScript (`newestContractOn`: published, valid on the day, newest
  `published_at`, none last, then the greatest id) for every date of the window. Nothing is written when each date's
  contract already has the wanted tiers. A draft of an earlier run (same title and dates, made by the E2E owner) is
  completed and published instead of creating a second one. A draft like that made by anyone else is named and never
  touched.
- **Guard, twice.** `tiersGuard` checks three things:
  - the supplier reads SYNTHETIC the way Booking's E2E rules read it (the name starts with the mark AND the E2E pricing
    maker created it);
  - it is active;
  - every contract named belongs to it.

  It runs before any write (in a dry run too), again after the draft exists, and again right before the publish, on
  fresh reads. The writes are on `WRITES` (owner: create, terms, rules; checker: publish with a body of exactly
  `{"status":"published"}`). Each is pinned to the ids that passed the guard (`pins`). The pins are checked in the
  tool's `call()` and in each browser context's route guard.
- **`--tiers` follows Booking's rules** (`parse_tiers`): 1 to 20 tiers, a whole `min_days` from 0 to 730, each
  unique, one of them 0, a fee from 0 to 100 with at most 2 decimals, never falling as the day gets closer. A bad
  value stops at the parse, before any sign-in.
- **Window and walk day are technical constants of the tool** (today + 15 to today + 180; read back on today + 55),
  like the late price window. They are test parameters of a Dev fixture, not product settings. The default tiers are
  the walk's need: 20 to 59 days at 40 %.

## Changed

- `lib/b2b-fixture.cjs`:
  - `DEFAULTS`: tiers, window, walk day, owner identity, title suffix, note;
  - the mode and `--tiers` in `parseArgs`. `--dry-run` now goes with `--price-window` or `--cancel-tiers`;
  - `parseTiers`, `checkTiers`, `tiersKey`, `feePctFor`, `newestContractOn`, `tiersWindow`, `contractsByDay`,
    `tiersGuard`, `termsWithTiers`, `termsKey`, `rulesKey`, `draftBody`, `tiersPlan`;
  - `WRITES`: four pinned rules. `assertWrite` takes `pins` and `body`, and `newPins()` makes the empty pins.
- `b2b-fixture.cjs`:
  - `Fixture` takes `owner` and `pins`, and `call()` passes both to `assertWrite`;
  - `cancelTiers()`, `tiersState()`, `guard()`, `tiersReadBack()`;
  - `main()` signs the owner in lazily, and the route guard passes the pins and the request body;
  - the header documents the mode.
- Tests: tier parsing and arguments, the newest-contract pick, the plan states, the terms copy, the guard, the pinned
  writes, the dry run (only the maker reads), apply and then a second run that writes nothing, resuming a draft, and
  the refusals: a real DMC, another maker's, an inactive one, no contract in force, a contract of another supplier, a
  refused publish, and the supplier renamed before the publish.
- Runbook X5 fixture step 5.

## Tradeoffs

- The new contract stays published, like the rehearsal's price versions. Its validity and terms equal the copied
  contract's, with tiers added. Retiring it later is a normal Expire by a second person.
- Three identities sign in on a real run: the maker reads, the owner writes and the checker publishes. That is up to
  two e-mail codes from `inbound-admin/` when their saved sessions have expired. A dry run signs in the maker only.
- The tiers are checked for every date of the window by one rule; a contract that ends inside the window is covered by
  the new one (validity widened), which then answers its later dates too.

## Should know

- Live order:
  1. `node tools/uat/b2b-fixture.cjs --cancel-tiers --dry-run`, then `node tools/uat/b2b-fixture.cjs --cancel-tiers`
     (it prints the contract id and the tiers Booking finds on today + 55);
  2. then the kept-case run and the walk (lane l9 note).
- Not run against Dev from this lane (no Dev writes in a lane).
- `lib/signin.cjs` comments still say only `b2b-e2e.cjs` uses the booking-owner and booking-pricing-checker
  identities. The fixture's `--price-window` already used the checker before this change.
- No new threshold or setting.
