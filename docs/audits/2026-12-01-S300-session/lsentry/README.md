# S300 lane lsentry: Booking rate sheet review 500 (Sentry)

Sentry (aa-booking-admin, 2026-12-01 02:26 UTC): `GET /suppliers/rate-sheets/[id]` "Attempted to call useT() from the
server" and the same render as "An error occurred in the Server Components render" for `/suppliers/rate-sheets/any`.

- Cause: `page.tsx` of the route (a Server Component) and `ui/booking/WaveFrame.tsx` called the client hook `useT`
  since AA-Booking #280 (2026-11-19). Every id answered 500. `any` came from the S300 UI/UX audit crawler filling `[id]`
  (`../../2026-12-01-S300-uiux-advisory/full/pages/booking-admin--b4-supply.axe.json`), not from a link in the app.
- Fix (AA-Booking branch `fix/rate-sheet-server-useT`): server shell + "use client" view, WaveFrame "use client", guard
  test `frontend/lib/serverClientHooks.test.mjs`, page added to the visual run. Notes:
  `docs/implementation-notes/S300-server-useT.md` in AA-Booking.
- Same guard against AA-Partner `web/` and AA-CIS-App `frontend/` (origin/main): no server module imports a client hook.
- `rate-sheet__1440__light.png`: the page rendered by the local visual run (`next start` + layout-mock API).
