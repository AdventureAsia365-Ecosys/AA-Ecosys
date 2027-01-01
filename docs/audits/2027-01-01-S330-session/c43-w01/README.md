# C4.3 weekly DB review — week 1 of 2027 (S330, 01/01/2027)

Probe: DB Migrate `mode=run-script` `aa838_capacity_probe.py` (read-only), AA-CIS-Infra run 53102867889, probe time 01/01 06:51:22Z, raw output `probe-2027-01-01.txt`. Savepoint counts: run 53102887363, `savepoint-counts-2027-01-01.txt`. Previous review: W53 (S323, probe 26/12 05:00:45Z), so the deltas cover **145.8 hours (6.1 days)**. No restart and no `pg_stat_statements` reset in the window.

Method as before: "new-call mean" = change in total time / change in calls. The probe's p95 is cumulative for an old entry. An entry marked *new* was not in the previous probe's top lists, so its figures may include older calls.

This was a busy week: the Laos, Sri Lanka and India loads and their AI rewrites ran on Dev.

## Summary

| Measure | This week | W53 |
|---|---|---|
| DB time per hour of wall time, app roles | **about 69.7 s** | 24.2 s |
| `cis_app` / `aa_app_user` / `crm_app` / `booking` / `tripplanner` | 40.0 / 12.0 / 11.4 / 5.1 / 1.2 s | 6.2 / 5.6 / 7.0 / 4.3 / 1.1 s |
| Database size | 3,484.7 MB, **+72 MB a day** | 3,047.1 MB, +12.8 MB a day |
| Temp written | +8,074.8 MB, about 1.3 GB a day | about 0.5 GB a day |
| Statements with >= 20 calls and mean > 200 ms (cumulative) | **16** | 8 |
| Lock waits, blocked sessions, deadlocks, bloat at probe time | 0 | 0 |
| Connections, busiest role vs its limit | `crm_app` 33 %, `cis_app` 23 % | `cis_app` 18 % |
| Cache hit (cumulative) | 99.70 % | 99.73 % |
| Counter-named savepoints created in the window | 0 | 56.5 a minute (`cis_app`) |

An hour holds 3,600 s, so 69.7 s is about 2 % of one core: no resize is proposed. The growth is the load itself (`atom_embedding` +76.9 MB, `decision_log` +58.3 MB, `search_volume_monthly` +45.1 MB).

## Last week's points, answered

| Point | Evidence | Result |
|---|---|---|
| Booking agency tariff read | 1,096 new calls, **16.8 ms** (64.6, then 154.9 ms) | Better; 2 to 6 ms measured on 01/01 |
| Booking product feed for partners | 509 new calls, **232.0 ms** (86.7, then 160.2 ms) | **Worse, third week in a row** (finding 1) |
| CRM pipeline report: EXPLAIN when the new-call mean passes 50 ms | 4,367 new calls, **104.2 ms**, max 4,814 ms, 455 s | Passed the line, but on the version before the fix of 31/12 (finding 2) |
| Review Queue list and count | count 12,751 new calls at 45.2 ms, 576.6 s | Same rate (about 87 an hour), dearer per call (finding 3) |
| `cis_app` counter-named savepoints | 0 new in a 120 s window | Met in this window |
| TripPlanner browse | country places 220 calls, 284.1 ms | **Missed, sixth week** (objective 300 ms at p95; p95 about 481 ms) |
| LLM breaker row under a wave | 2,004 new calls, 150.0 ms, 300.6 s (W52 2,200 calls, 618.4 s) | Half the cost of W52, still a queue on one row during a wave |

## Findings

1. **Booking product feed for partners, 232 ms** (`products_sql()` in `backend/app/b2b/reads.py`). Severity: medium. About 17,100 blocks a call for about 13 rows. Likely cause, not proven yet: a delta sync looks at every tour plan (1,215), not only the 14 on sale. AA-1496.
2. **CRM pipeline report, 104 ms.** Closed. AA-Partner #655 and #660 (31/12/2026) rewrote it; the current version has a mean of 7.8 ms over 1,985 calls, and 10 to 14 ms for the agency with 1,001 trips.
3. **Review Queue count is polled about 87 times an hour.** Severity: low. The steady rate points to one open tab or a scheduled check.
4. **Decision log read** (`DISTINCT ON (subject_key, question_key)`): 1,667 new calls at 294.8 ms, 491.5 s, reading about 2,300 rows a call. Severity: medium, because it grows with the log and runs in every wave.
5. **Three Booking checks of the tour sync** run 256 times at 352 to 815 ms (414.5 s). Severity: low: scheduled checks, no person waits for them.
6. **CRM workspace status read: 18.8 million calls** at 0.1 ms, 979 s, the largest statement of the CRM. Severity: low. One read per request or job step; a short cache would remove most of it.

## Follow-ups

Finding 1 is AA-1496. Finding 4 needs an EXPLAIN (ANALYZE, BUFFERS) under the app's own role before any change. New issues only after the tech lead agrees. Next review due 08/01/2027.

## Correction, 01/01/2027

The first version of this page put the 232 ms of the product feed on the agency tariff, and counted the CRM report as slow although its fix was live. Found with the read-only plan script `aa1496_slow_read_plans.py` (AA-CIS-Infra run 53123726467), then checked by recomputing every delta from the raw probes.
