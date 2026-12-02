# Booking Price setup — live verification (AA-1258, AA-1259, AA-1260)

- **Host:** https://booking.lumiguides.it.com (Dev), image `04083981` (includes AA-Booking PR #381).
- **When:** 2026-12-02 (S302), about 16:15 ICT.
- **How:** Playwright against the deployed host. Signed in once with the Booking E2E staff user (`e2e-booking`,
  group booking-admin, read-only session) using the email-code helpers in `apps/AA-Booking/frontend/e2e/signed-in/`.
  The specs were throwaway files and were deleted after the run. Nothing was committed to the app repo.
- **Read-only:** no save, no create, no pick. Every sheet and picker was opened, captured and then cancelled. The run
  logged **0 non-GET API calls**.
- **Shots:** light theme, at 1440 x 900 and 390 x 844. Compressed with `tools/docs/compress_images.py`. They contain
  no personal data and no account IDs. The tours, hotels and suppliers shown are Dev catalog data or synthetic test
  rows.

## Results

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | AA-1258: the row button "Hotels & services" opens the drawer and the URL shows `?tour=<key>&tab=components` | PASS | `aa1258-drawer-after-reload__1440__light.png` |
| 2 | AA-1258: a reload reopens the same tour on the same tab ("Hotels & services" selected) | PASS | `aa1258-drawer-after-reload__1440__light.png` |
| 3 | AA-1258: closing the drawer (Cancel, no change) removes `tour`/`tab` from the URL | PASS | (URL check) |
| 4 | AA-1258: "Can agencies buy it?" groups the nights into one line ("Nights 1 to 17 have no hotel") and shows no rule codes such as "(N1)" | PASS | `aa1258-can-agencies-buy-it__1440__light.png`, `aa1258-can-agencies-buy-it__390__light.png` |
| 5 | AA-1258: the drawer at 390 px has no horizontal overflow (document 0 px, dialog 0 px) | PASS | `aa1258-can-agencies-buy-it__390__light.png` |
| 6 | AA-1258: the old link `?versions=<tour key>` opens the Versions tab | PASS | `aa1258-legacy-versions-link__1440__light.png` |
| 7 | AA-1259: unmatched needs show "No match" with "Choose existing", "Create hotel"/"Create service" and "New supplier (new tab)" (50 unmatched needs on the test tour) | PASS | `aa1259-unmatched-needs__1440__light.png` |
| 8 | AA-1259: "Choose existing" opens a search picker. Typing 2 letters lists 6 options; nothing was picked | PASS | `aa1259-choose-existing-picker__1440__light.png` |
| 9 | AA-1259: "Create hotel" opens an inline sheet (supplier, hotel name, country prefilled as Laos, room type); Cancel closes it | PASS | `aa1259-create-hotel-sheet__1440__light.png`, `aa1259-create-hotel-sheet__390__light.png` |
| 10 | AA-1259: "Create service" opens an inline sheet (type, rates are, supplier, working title, country); Cancel closes it | PASS | `aa1259-create-service-sheet__1440__light.png`, `aa1259-create-service-sheet__390__light.png` |
| 11 | AA-1259: with nothing changed, the drawer closes without a discard prompt | PASS | (dialog check) |
| 12 | AA-1260: `/pricing/readiness?status=missing_rates&operable=blocked` redirects to `/pricing/workbench` with the same query, and the filters are applied (Missing rates + Blocked, 0 matches, the kit empty state) | PASS | `aa1260-readiness-redirect__1440__light.png` |
| 13 | AA-1260: Price setup shows a step rail: All tours 893, Not in the catalog now 49, Add hotels & services 840, Make sellable 2, Ready to sell 2 | PASS | `aa1260-workbench__1440__light.png`, `aa1260-workbench-rail-table__390__light.png` |
| 14 | AA-1260: the step rail filters the table (`?next_step=add_components`, the tab is selected). The first attempt clicked before hydration and failed; a rerun with a hydration wait passed | PASS | `aa1260-workbench-rail-filter__1440__light.png` |
| 15 | AA-1260: the table has a "Can operate" column (Ready / Blocked with grouped night text) | PASS | `aa1260-workbench__1440__light.png` |
| 16 | AA-1260: "Download CSV" downloads `aa-price-readiness-2026-12-02.csv` (893 data rows) | PASS | `aa1260-workbench__1440__light.png` |
| 17 | AA-1260: the nav has "Price setup" and no "Price readiness" entry | PASS | `aa1260-workbench__1440__light.png` |
| 18 | AA-1260: the workbench at 390 px has no horizontal overflow (document 0 px, `main` 0 px) | PASS | `aa1260-workbench__390__light.png`, `aa1260-workbench-rail-table__390__light.png` |
| 19 | Read-only walk: no write request was sent | PASS | 0 non-GET API calls |

## Console and network per page

| Page / step | Console errors | Failed calls (HTTP 4xx/5xx) | Aborted requests |
|---|---|---|---|
| `/pricing/readiness` redirect | 0 | 0 | 0 |
| `/pricing/workbench` (rail, CSV, 390) | 0 | 0 | Next.js route prefetches (`/catalog/trip-plans/<key>`) and one `GET /api/booking/catalog/price-workbench`, cancelled by the page's own reloads and navigations |
| Drawer by URL, reload, close | 0 | 0 | Prefetches (`/catalog/trip-plans/<key>`, `/suppliers/new`) cancelled on navigation |
| Drawer: "Can agencies buy it?" | 0 | 0 | Prefetch `/suppliers/new` |
| Legacy `?versions=` link | 0 | 0 | Prefetches `/catalog/trip-plans/<key>` |
| Unmatched needs, picker, create sheets | 0 | 0 | Prefetches `/suppliers/new`, `/catalog/trip-plans/<key>` |

All aborted requests are `net::ERR_ABORTED` when the browser leaves a page while a prefetch is still running. No
same-origin response was 4xx or 5xx.

## Observations (not failures)

- **O1:** When the drawer is opened straight from the URL and the tour list is still loading, the drawer title shows
  the raw tour key for a moment ("Prices · 0130f9a6-…"). The real title appears once the list loads. See
  `aa1258-can-agencies-buy-it__1440__light.png`, where the list behind the drawer is still skeletons. The same tour
  shows its title in `aa1259-unmatched-needs__1440__light.png`. This is cosmetic. A fix could show the title from
  the suggestions response (it carries `title`) while the list loads.
- **O2:** The KPI tile "Need hotels and services" says 890, but the rail tab "Add hotels & services" says 840. The
  tile most likely counts every plan that fails the components check, including the 49 not in the catalog (840 + 49 =
  889; the last one was not traced). The rail counts plans by next step. Both numbers may well be correct, but they can look like a mismatch on the page that was meant to have
  "one set of numbers".
- **O3:** While the summary loads, the rail briefly lists every step (including "Recompute prices") and wraps onto a
  second line. It settles once the counts arrive.

## Not covered

- Dark theme (not requested).
- Saving, creating, picking or the "waits for a second person" path. These are writes, and the E2E session is
  read-only by design. The mocked layout spec `e2e/layout/price-setup-journey.spec.ts` covers them in CI.
