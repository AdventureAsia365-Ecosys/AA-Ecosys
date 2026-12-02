# S301 lane l1223 — synthetic data out of traveller views, trip trust details

Issue: AA-1223 (S300 audits: ecosystem N11, UI/UX P0-13). Agent: Claude Code (subagent lane).

## Before (Dev, 02/12/2026, before any deploy of this lane)

Measured with `.tmp-session/S301/l1223/shots.cjs` (Playwright, public pages, no sign-in):

| Check | Result before |
|---|---|
| TripPlanner home, any "SYNTHETIC" / "E2E" text (1440, 390) | none (the S300 test tour was already retired) |
| Dev catalogue, 844 tours through `/api/browse?resource=catalog-tours` | 0 synthetic titles |
| `/plan?tour=3fa33633…` (starts in Hue), 1440 | 5 add-ons "SYNTHETIC S289 …" on the Cu Chi day (Booking `booking.v_place_addons`) |
| Same trip, "Getting there" | "Fly into Siem Reap (REP), then a domestic flight, then an overland transfer (about 529 km away)" |
| Route finder days field, select all and type "12" | value becomes 30 (clamped per keystroke) |

Shots: `before-plan-hue-1440.webp` (Getting there, Siem Reap), `before-plan-days-typed-12-1440.webp`,
`before-home-1440.webp`.

## Fix (PRs prepared, not merged by the lane)

- CIS 518: `catalog._live_tour` leaves out tours named by the Dev test-data rule (whole word "synthetic", or a name
  starting with "E2E"); two settings `tripplanner.planner.days_min` / `days_max` (2 / 30).
- TripPlanner: the same rule hides synthetic add-on offers; "Getting there" / "Heading home" pick the gateway in the
  stop's own country (CIS place country on each itinerary stop), countries count from the stops' countries, Vietnam
  gains Da Nang, Hue and Nha Trang; the days field keeps the typed text and says "Choose 2–30 days" when it brings a
  value inside the range; the range comes from the settings (`GET /browse/planner-settings`).

## After

To fill after deploy: run `node .tmp-session/S301/l1223/shots.cjs <dir>`; every line must print `"ok":true`
(home and plan without synthetic text, Getting there not Siem Reap, typed 12 stays 12, 45 becomes 30 with the hint).
The 390 planner checks read the visible text only (the phone opens on the map): use the 1440 lines as the proof.
