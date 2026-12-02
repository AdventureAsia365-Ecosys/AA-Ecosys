# l1214 — AA-1214 supplier list limit (Booking)

- Branch `fix/aa-1214-supplier-list-limit` (AA-Booking), commit `1a825f2f`.
- Cause: `ActivityImportDrawer` and the departure cost modal asked `GET /booking/suppliers` for `limit=200`
  (API cap 100) and `GET /booking/supply/options` for `limit=200` (cap 50) → HTTP 422 → empty pickers, no error.
- Fix: suppliers paged at the cap (`suppliersApi.listAll` over `lib/pageAll.ts`), supply options at 50, load errors
  shown on the field.
- Local checks: `npm run test:unit` 250/250 (new `lib/pageAll.test.mjs` 7/7, 2 of them red on the old code),
  `tsc --noEmit`, eslint, `scripts/pre-push.sh` 9/9 (code-health ratchet included).
- Live check (after deploy): /add-ons → Import activities lists the active activity suppliers, 0 responses 422 in the
  network log; /finance → Departures → Add shared cost → By hand lists suppliers and services.
