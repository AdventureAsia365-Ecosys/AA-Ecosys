# C4.3 weekly DB review — W53 slot (S323, 26/12/2026)

Probe: DB Migrate `mode=run-script` `aa838_capacity_probe.py` (read-only, script sha256 `50bfae9cf203`, unchanged),
AA-CIS-Infra run 51899933755, probe time 26/12 05:00:45Z, raw output `probe-2026-12-26.txt`. Savepoint counts:
`aa838_s291_savepoint_counts.py` (sha256 `10a0b780d260`, unchanged), run 51900482936, raw output
`savepoint-counts-2026-12-26.txt`. Previous review: W52 (S317, probe 20/12 05:15:48Z), so the deltas cover **143.7
hours (6.0 days)**. No restart (`postmaster_start` 06/12) and no `pg_stat_statements` reset in the window.

Method as in W52: "new-call mean" = change in total time / change in calls. The probe's p95 is mean + 2 × stddev since
the entry was created, so for an old entry it is cumulative, not this week's.

## Summary

| Measure | W53 | W52 |
|---|---|---|
| DB time per hour of wall time (all roles) | **about 27.4 s** | 52.1 s (AI wave) |
| of which `cis_app` / `crm_app` / `aa_app_user` / `booking` / `tripplanner` | 6.2 / 7.0 / 5.6 / **4.3** / 1.1 s | 30.7 / 6.3 / 6.1 / 2.0 / 3.9 s |
| Database size | 3,047.1 MB, **+12.8 MB a day** | 2,970.7 MB, +66.0 MB a day |
| Temp written | +3,022.9 MB, **about 0.5 GB a day** | about 4.0 GB a day |
| Statements with ≥ 20 calls and mean > 200 ms (cumulative) | 8 | 10 |
| Lock waits, blocked sessions, deadlocks, bloat | 0 | 0 |
| Connections, busiest role vs its limit | `cis_app` 18 % (25 sessions of 181) | `crm_app` 33 % |
| Cache hit (cumulative) | 99.73 % | 99.73 % |
| Unused indexes | 176, 14.9 MB | 181, 14.0 MB |

A quiet week: no AI wave ran (`llm_call_log` 1,095 rows in 7 days, W52 50,676). Fixes from W52 are live and show.

## W52 checks, answered

| W52 point | W53 evidence | Result |
|---|---|---|
| CRM report medians near 1 s | 0 new calls of both old texts since AA-Partner #581 | **Fixed** |
| Status page `LATEST_SQL` sort spill | 96 new calls, 37,280 temp blocks; the old text stopped with CIS #1944; temp writes down about 87 % | **Fixed** |
| Job list cost sum passed 300 ms | 2 new calls: the text is hardly called any more | **Fixed** |
| LLM breaker row lock | 42 new calls, 0.6 s in all (W52 2,200 calls, 618.4 s) | Quiet without a wave; check again at the next wave |
| CIS tenant read at the line (destination covers, third variant) | 0 new calls; the main variant 4,701 calls at 3.9 ms | Met |
| TripPlanner tour cards read | 286 new calls, 134.3 ms, p95 ~189.8 ms (W52 120.8 ms) | Below the 200 ms watch line |
| **Booking tariff read ("EXPLAIN if it passes 100 ms")** | 885 new calls, **154.9 ms** (W52 64.6 ms, W51 37.4 ms), max 580 ms | **Passed the line** (finding 1) |
| C3 instance trigger (more than 5 slow statements) | 8 cumulative; this week only 2 passed 200 ms on ≥ 20 new calls, both AI pipeline reads (platform verdicts 306.7 ms, segment activities 204.5 ms) | No resize |

## C1.2 objectives

| Objective (Dev) | W53 evidence | Status |
|---|---|---|
| CIS tenant API reads, p95 < 150 ms | no tenant read of the lists above 100 ms on new calls; the group's worst p95 (~208.8 ms) is a status page count of `cis_app` | Met |
| CIS admin lists and cost pages, p95 < 1 s | worst p95 ~941.3 ms is the retired job list text (2 new calls); the new spend tree 45.0 ms, p95 ~201.7 ms, max 2,638 ms | Met |
| CIS job claim, mean < 20 ms | 0.3 ms | Met |
| TripPlanner browse, p95 < 300 ms | `COUNTRY_PLACES_SQL` 25 new calls (about 4 a day, W52 13), new-call mean 196.0 ms (W52 277.6 ms), cumulative p95 ~723.9 ms | **Missed on the estimate, fifth week; better** |
| TripPlanner assembly and outbox, p95 < 500 ms | ~0.2 ms | Met |
| Booking API (trip cases), p95 < 100 ms | ~5.5 ms | Met |
| Connections, each role < 80 % of its limit | worst 18 % | Met |

## Findings

1. **Booking agency tariff read keeps doubling.** Severity: medium. `ROWS_SQL` (`backend/app/b2b/tariff_rows.py`):
   37.4 → 64.6 → **154.9 ms** on new calls over three reviews, 137.1 s this week, the largest part of the rise of
   `booking` from 2.0 to 4.3 s of DB time an hour. The text did not change; it does one keyed `catalog.v_tour` lookup
   per plan that has an agency price in force, so the likely cause is the growing number of priced plans (the pilot
   rehearsal prices of 22/12). Not proven: no EXPLAIN was run. It will grow again when all sellable tours are priced.
   Action: EXPLAIN (ANALYZE, BUFFERS) as `booking`, then read title, country and days from Booking's own copy or page
   the plans before the lookup.
2. **CRM pipeline report is the new largest statement.** Severity: low. `WITH cohort AS`
   (`api/app/reports/queries.py`): 9,918 calls, mean 23.0 ms, p95 ~395.9 ms, **max 3,217 ms**, 227.8 s. No objective
   covers it. Watch; EXPLAIN if the new-call mean passes 50 ms.
3. **CIS Review Queue list and count run about 85 times an hour.** Severity: low. 7,496 list calls (28.0 ms) and 4,782
   count calls (38.6 ms), 394 s together, 44 % of `cis_app`'s new time. Both entries are new in this probe.
   Check whether a scheduled check or an open tab polls them before changing the SQL.
4. **`cis_app` created counter-named savepoints again.** Severity: low. 56.5 new asyncpg-named entries a minute in the
   120 s window (W52 0). The api, tenant and worker pools all use the depth-named connection class, so the source is
   another connection; no scheduled CIS job ran in the window, a DB Freshness Probe run did. Not proven. Repeat the count with no probe
   running; OC-072 is not met until it reads 0.
5. **Growth is normal.** `crm.audit_event_p202612` 135,131 → 168,884 rows, about 5,600 a day, so about 200,000 rows
   and 130 MB at the month's end. `ops_sample` +12.7 MB and still under its live retention rule. `decision_log` and
   `llm_call_log` flat.
6. **`pg_stat_statements` stays full** (19,143 of 20,000 entries, 85 deallocation runs in 6 days, about 0.6 an hour;
   `rdsadmin` holds 89 %). Unchanged advice: reset after a saved monthly review (C4.3a), tech lead's call.

## Proposed follow-ups

- **AA-Booking:** finding 1 (one small issue; ask the tech lead before creating it).
- **Next review (due 02/01/2027):** findings 2, 3 and 4, the TripPlanner browse estimate, the tariff read.
