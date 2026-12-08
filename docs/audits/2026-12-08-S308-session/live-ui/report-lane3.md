# S308 live UI lane 3 — AA-1234 + AA-1318 (Booking Today, Dev, read-only)

Run 2026-12-08 ~21:00 ICT. Booking admin healthz sha `846886de` (includes #448 `d1c85c51`). Identities: `booking`
(e2e-booking read-only) and `booking-owner` (E2E owner, for `?view=owner`). Every non-GET aborted (only Sentry envelopes
were blocked); no 4xx/5xx from lumiguides hosts. Script: `run.cjs`, `probe.cjs`; raw data `results.json`.

## CLS (PerformanceObserver layout-shift, buffered, hadRecentInput ignored, 5 s after load; fresh context per load)

| Page | Identity | Viewport | Loads | CLS |
|---|---|---|---|---|
| /today | e2e-booking (read-only) | 1440 | 3 | 0 / 0 / 0 |
| /today | e2e-booking (read-only) | 390 | 3 | 0 / 0 / 0 |
| /today | E2E owner | 1440 | 1 | 0 |
| /today | E2E owner | 390 | 1 | 0 |
| /today?view=owner | E2E owner | 390 | 2 | 0 / 0 |

Observer sanity: a forced 300 px prepend on the same page registered 0.318, so 0 is a real zero.

## Kit components (AA-1234)
- NeedsYouNow: `[data-kit-needs]` testid `today-needs`, 8 rows, bands late 1 / due_today 6 / waiting 56,
  summary "63 waiting on you · 1 late".
- KpiTile: 6 `[data-kit-kpi]` (4 in `today-kpis`: profit, in progress, proposals sent, supplier answers pending;
  2 `size=sm` in the price setup card).
- Redirects: `/` → `/today` (200), `/?x=1` → `/today?x=1`; `/dashboard` → 404 (no redirect; not a route).

## Visible KPI labels (AA-1318 vocabulary)
- Profit, trips this month 1,460.10 USD (Margin 78.9 %)
- In progress 1 · Proposals sent 0 · Supplier answers pending 0 (7 still to request)
- Price setup headline: "4 sellable of 845 served tours (48 not served)"
- Need hotels and services 836 · Ready to make sellable 5  (4 + 836 + 5 = 845: served total explained)
- Owner preview: Revenue 1,850.10 USD, Cost 390.00 USD (= profit 1,460.10), Overdue agency invoices 1;
  "Sellable tours by country — 4 sellable of 845 served tours".
- No near-synonym pair seen ("Sellable" / "Ready to make sellable" / "served" / "not served" only; no "Trip plans" or
  "Ready" duplicates on the page).

## Owner preview mobile 390 — overflow NOT fixed
- `main` scrollWidth 403 vs 390 (overflow-x:auto, scrolls 13 px sideways); document itself does not overflow.
- Culprit: `#owner-kpi-revenue` value span "1,850.10 USD" right edge 403. Money tiles still render 2-up
  (screenshot `owner-preview-today-mobile.png`; profit value clipped "1,460.10 U").
- Root cause: #448 changed OwnerMoney to `grid-cols-1 sm:grid-cols-2`, but the div keeps class `aa-kpi-grid`, and
  `frontend/ui/local/shell.css` (phone media query, line ~68) forces `.aa-kpi-grid { grid-template-columns:
  repeat(2, minmax(0,1fr)) !important }`, overriding it. Fix: drop `aa-kpi-grid` from that div (or exempt it).
- Same 2-up rule clips the profit value on the ordinary Today mobile ("1,460.10 USI", no overflow, just cut) — cosmetic.

## Screenshots
readonly-today-desktop.png, readonly-today-mobile.png, owner-identity-today-desktop.png, owner-identity-today-mobile.png,
owner-preview-today-mobile.png (email + account chip masked).

## Verdict
- AA-1234: met (NeedsYouNow + KpiTile live on /today; CLS 0 on all 6 read-only loads, desktop and mobile).
- AA-1318: met (CLS 0; one vocabulary, served total explained, no near-synonym numbers).
- Side finding (AA-1394 / #448): owner preview phone overflow persists; needs a follow-up fix.
