# AA-1383 (lane l9, S306) — the hand-priced tour fixture of the B2B pipeline rehearsal

`tools/uat/b2b-fixture.cjs` (runner), `tools/uat/lib/b2b-fixture.cjs` (pure parts), `tools/uat/lib/xlsx-mini.cjs` (the
workbook writer), `tools/uat/tests/b2b-fixture.test.cjs` (unit tests, fake Booking BFF), identity
`booking-pricing-maker` in `tools/uat/lib/signin.cjs`, runbook X5 in `docs/ops/runbooks/pilot-rehearsal.md`. The proof
of AA-1383 (and of the other Booking slices of the same rehearsal) is the `b2b-e2e.cjs --check` / `--run` that follows.

## Decisions

- **The E2E pricing maker writes, nobody else.** `e2e-cis-cs@` (root ADR 0006a A10e-2 / A10e-3) is the only E2E
  identity that may create a synthetic supplier, import the price setup workbook and submit a version; the finance
  maker `booking-maker` cannot. Its sign-in code lands under `inbound-admin/` like the other A10e writers.
- **One price setup workbook instead of the single forms.** The maker's allow-list has no `PUT …/commercial` (the
  operating DMC on the form) and no `POST …/price-versions` (a new draft), so both go through
  `POST /catalog/price-import`: the Tours sheet's `Supplier code` (tour pack, AA-1187) sets the operating DMC and the
  Prices sheet makes the draft (`source = import`). `Sellable` stays empty (unchanged). Dry run first, then the import.
- **A minimal .xlsx writer, no dependency.** Every cell is an inline string (Booking's converters read dates as
  `YYYY-MM-DD` text and numbers from text); stored zip, fixed timestamps (the same workbook gives the same bytes, so a
  re-run on the same day reuses the maker's open import draft). Checked once against Booking's real
  `app.catalog.price_import.parse` + `check_shapes` (origin/main d0ca2eb2): no problem.
- **Which tour.** A trip plan row, a number of days, not the contract tour; no components (a tour with components is
  priced and asked from its component suppliers), no fixed departure (FIT, PR-33 R1), operating DMC unset or synthetic
  and not the contract tour's (a real DMC is never replaced), no other person's pending version on the window.
  Ranked: a synthetic DMC already set, not sellable, shorter. The hand-off's tour goes first when it still qualifies.
- **Which DMC.** An active `SYNTHETIC…` supplier made by the maker (the A10e-7 answer route takes only the maker's
  supply), not the contract tour's (`SUP-000019`, its trip plan supplier and its package suppliers). None active: a
  pending one waits for its activation; none at all: `--apply` creates `SYNTHETIC Rehearsal DMC Two` (category dmc) and
  stops with exit 6 and the activation step.
- **Idempotent.** A published version covering the b2b-e2e trip (today + 120 to + 150 days) or the maker's own pending
  one: no new draft. The operating DMC already set: Tours row skipped (no import at all when both are done).
- **Writes are checked twice.** `WRITES` (create supplier, import with an explicit dry_run, submit) is enforced by the
  call wrapper and again by the browser route guard; `--plan` lets no write leave the browser.

## Changed

- `lib/b2b-e2e.cjs` `checkPlanSuppliers`: Booking's trip plan read names the supplier `company_name`
  (`{ id, code, company_name, status }`), not `name`; the hand-priced tour's DMC was always "not synthetic", so
  `b2b-e2e --check` refused every hand tour. Now normalised by `planSupplierOf` (also feeds the leak walk the DMC name).
- Nothing in the apps.

## Tradeoffs

- The candidate list does not ask the agency side (`GET /bff/aa/products/<id>`): before the tour is sellable Booking
  does not list it to agencies, so that check belongs to `b2b-e2e --check` after the tech lead's two clicks.
- Whether a plan is "synthetic" for the E2E rules (no real agency's quote, hold or departure on it) is not readable
  through the API: the import's dry run answers 403 `e2e_synthetic_only` and the tool stops before any write, naming
  `--hand-tour` to pick another.
- Window and amounts are test parameters (technical constants in `DEFAULTS`), not product settings.

## Should know

- `--plan` ran on Dev on 06/12/2026 (read only): 844 tours passed the first pass, five 1-day candidates qualified,
  active maker DMCs `SUP-000015`..`SUP-000018`, so `--apply` would use `SUP-000015` without creating a supplier.
- No test needed for the runbook text; the tool has 13 unit tests (mocked fetch).
