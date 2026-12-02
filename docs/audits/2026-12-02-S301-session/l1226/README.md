# AA-1226 — Booking audit log in words (lane l1226, S301)

Local evidence, Booking production build against the mocked API (`e2e/layout/audit-log.spec.ts`, layout-mock):
the first rows are the kinds the S300 audit flagged (a B2B hold stored as "hold 1e629798" with an ISO time in its
summary, a case status move written "pre_departure -> on_trip", a contract whose diff holds supplier ids).

| Shot | What it shows |
|---|---|
| `audit-log-1440-light.png`, `audit-log-1440-dark.png` | The hold reads "Lotus Travel · Ha Long Bay Overnight Cruise"; its summary time is local ("3 Dec 2026, 07:12"); "Pre-departure → On trip"; the kit ChangeDiff with field and status labels, "Linked record" for an id with no name, "n fields did not change". |
| `audit-log-390-light.png`, `audit-log-390-dark.png` | The same at phone width, no sideways scroll. |

The spec asserts, with every change grid open: no UUID, no id fragment, no ISO date or time and no raw key in the
page text, at 1440 and 390, light and dark. The live Dev screenshots (Done-when) follow the deploy.
