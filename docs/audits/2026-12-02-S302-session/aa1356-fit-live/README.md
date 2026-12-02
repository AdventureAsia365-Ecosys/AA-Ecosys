# PR-33 R1 "AA tours are FIT" — live verification (AA-1356)

- **Hosts (Dev):** CRM web `https://portal.lumiguides.it.com` (CRM api/web image `2615d1e8`), Booking staff admin
  `https://booking.lumiguides.it.com` (Booking API `7d9e2f5b`, migration `bk-080`).
- **When:** 2026-12-02 (S302), 20:35–20:40 ICT.
- **How:** Playwright against the deployed hosts, throwaway specs deleted after the run (nothing committed to an app
  repo). CRM: the E2E agency owner of the test agency (Cognito partner pool, password + authenticator, helpers in
  `apps/AA-Partner/e2e/helpers/signin.ts`). Booking: the Booking E2E staff user `e2e-booking` (read-only session),
  saved session of `apps/AA-Booking/frontend/e2e/signed-in/auth.setup.ts`. No AA-Partner `E2E Dev` run was in
  progress.
- **Read-only:** GET requests only. No quote, no hold, no save, no paid call, no ECS exec. The optional quote dry call
  was not made (not needed: the product and tariff reads answered check 3).
- **Shots:** 1440 x 900 viewport, light theme, compressed with `tools/docs/compress_images.py` (284 KiB in total).
  Test agency and Dev catalog data only; no personal data, no account IDs.

## Results

| # | Check | Result | Evidence |
|---|---|---|---|
| 1a | CRM API `GET /crm/v1/aa/terms` answers 200 | **Pass** | CRM API request log (`aa-crm-api`, `git_sha 2615d1e8`): 4 calls between 20:35:39 and 20:38:16 ICT, all `status 200`. The route is a server-only BFF route (`SERVER_ONLY_ROUTES` in `web/lib/bff.ts`): the browser-facing `/bff/aa/terms` answers 404 `not_found` by design; the AA prices page reads it server side. |
| 1b | Terms carry no group line | **Pass** | "Booking conditions with AA" panel shows Payment, Cancellation fees and "Quotes and travellers" with only the quote validity (14 days) and the child / infant ages; no group size line. `crm-aa-terms-panel-1440-light.png` |
| 1c | AA prices page: no "Groups of N or more" note, band column "Travellers (private tour)" | **Pass** | Page text has 0 matches for `/groups of \d+ or more/i` and 0 lines containing "group"; column header renders "TRAVELLERS (PRIVATE TOUR)" (upper-case by CSS); subtitle says "number of travellers (private tour)". `crm-aa-prices-1440-light.png` |
| 2a | Booking Pricing › Policy lists no group parameters | **Pass** | `GET /api/booking/pricing/policy` 200: 63 parameters, none of `group_on_request_min_pax`, `foc_one_per_pax`, `group_deposit_pct`, `group_deposit_days`. Search "foc" → "No parameter matches". Search "group" → 2 matches, neither a group parameter: the new switch (its help text says "shared-group departures") and `supplier_bank_contact_change_days`. `booking-policy-search-foc-1440-light.png`, `booking-policy-search-group-1440-light.png` |
| 2b | New switch `b2b_fixed_departures_offered` = off | **Pass** | Departures section: "Offer fixed departures to agencies", key `b2b_fixed_departures_offered`, In use, value **No**, v1 since 2026-01-01, approver Pricing lead; API value `false`, status `in_force`, created by `seed:bk-080`. `booking-policy-fixed-departures-switch-1440-light.png` |
| 2c | Price-bands label "Per-person price for N travellers (private tour)" | **Pass** | `price_pax_bands` row reads exactly that label; value 1, 2, 3, 4, 5–7, 8–10, 11+ travellers (v4). `booking-policy-price-bands-label-1440-light.png` |
| 3a | B2B products: `has_fixed_departures` false, `departures` empty | **Pass** | As the E2E agency through the CRM BFF (`GET /bff/aa/products/<id>` → Booking B2B products), both priced tours (the E2E seed tour `000e3340…` and `cbfc127e…`): 200, `has_fixed_departures: false`, `departures: []`. |
| 3b | Tariff rows: no group-driven `on_request` | **Pass** | `GET /bff/aa/tariff?currency=USD` 200: `group_on_request_min_pax: null`, 2 tours priced, 14 rows (7 bands each, incl. 11+), every row `availability: "available"`. |

## Not checked

- Mobile 390 px and dark theme: out of scope for this pass (the ask was 1440 light).
- Agency catalog page UI in the CRM (departure list widget): checked at the API level only (3a).
- A quote call: not made; a quote that names a departure being refused was not exercised.
- Only the 2 tours with an agency price were read in 3a; the other 842 catalog tours have no tariff row.
