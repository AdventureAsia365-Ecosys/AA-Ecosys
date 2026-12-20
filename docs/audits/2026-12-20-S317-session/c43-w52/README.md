# C4.3 weekly DB review — W52 (S317, 20/12/2026)

Probe: DB Migrate `mode=run-script` `aa838_capacity_probe.py` (read-only catalog and `pg_stat_statements`, script
sha256 `50bfae9cf203`, the same file as in W51), AA-CIS-Infra run 50584861631, probe time 20/12 05:15:48Z. Raw output:
`probe-2026-12-20.txt`. Savepoint counts (OC-072 measure): DB Migrate `run-script` `aa838_s291_savepoint_counts.py`
(sha256 `10a0b780d260`, unchanged), run 50584880682, two snapshots 120 s apart ending 05:21:05Z, raw output
`savepoint-counts-2026-12-20.txt`. Both scripts declare `READ_ONLY = True` (the session ran with
`default_transaction_read_only=on`). Previous review: W51 (S313, probe 14/12 23:47:47Z), so the deltas below cover
**125.5 hours (5.2 days)**, shorter than W51's 192.1 hours: compare the per-hour and per-day rates, not the raw sums.
This review ran on Sunday 20/12 (the last day of ISO week 51) as the W52 slot of OC-001 (due 22/12).

Method as in W51: "new-call mean" = (change in total time) / (change in calls) between the two probes; the probe's p95
is mean + 2 × stddev over all calls since the entry was created (`stats_reset` 07/10), so for an old entry it is
cumulative, not this week's. "Entry new" = not in the W51 lists, so its numbers are cumulative since creation. Role
sums are over the entries present at each probe (net of evictions). No restart in the window (`postmaster_start` 06/12
05:34:06Z, as in W50 and W51), no `pg_stat_statements` reset (C4.3a still not run), so every delta is valid.

**What changed in the window.** An AI pipeline wave ran (tour rewrites, atomize, place extraction): `llm_call_log`
got 50,676 rows in the last 7 days (W51 926), `decision_log` 105,019 (W51 192). Code that shows in the probe: CIS #1912
(16/12, country-wide photo places: the place-merge cosine read, finding 6) and CIS #1919 (17/12, a busy worker keeps
its job leases: the new `cis-worker-lease` connection). None of the W51 query fixes shipped: CIS `ops_status`
`LATEST_SQL`, AA-Partner `reports/queries.py`, TripPlanner `browse/catalog.py`, the Infra probe and savepoint changes
are unchanged on `main` since 14/12.

## Summary

- **Statements:** 19,529 tracked of 20,000, `dealloc` 45,207 (W51 45,167): **40 deallocation runs in 125.5 hours
  (about 0.32 per hour; W51 0.34)**, none in the savepoint window (`dealloc_per_min=0.00`, 19,571 entries at 05:21Z).
  About 40,000 low-call entries were replaced. `rdsadmin` holds 14,008 entries (72 %; W51 14,187), `aa_app_user`
  2,946 (2,870 of them savepoint texts), `cis_app` 854 (W51 782), `crm_app` 721, `aa_cis_admin` 74.
- **Locks and bloat:** lock waits 0 at the probe (`held+waiting=9 waiting=0`), blocked sessions 0, deadlocks 0
  (cumulative), transactions > 60 s 0, bloat 0 (no table above 20 % dead with ≥ 1,000 dead rows; highest
  `generated_content` 6.3 %, `content_piece` 5.8 %, `shared.destinations` 4.4 %, `geo.tour_place` 3.4 %), cache hit
  99.73 % (cumulative), `xid_age` 7,331,187 (W51 6,593,424, about +141,000 a day). Unused indexes 181, 14.0 MB (W51
  179, 12.3 MB). The point-in-time lock count misses the wave: one CIS statement spent most of its time waiting on a
  row lock this week (finding 5).
- **Connections:** client sessions 33 / 181 (ceiling 135; W51 25). Per role vs `CONNECTION LIMIT`: `cis_app` 22 / 90
  (24 %; `cis-worker` 14, `cis-api` 7, `cis-worker-lease` 1, new with CIS #1919), `crm_app` 2 / 6 (33 %),
  `tripplanner` 5 / 30 (17 %; browse 3, assembly 1, jobs 1), `booking` 1 / 15 (7 %), `aa_app_user` 0 / 15,
  `db_migrator` 0 / 5. Every role is below the 80 % rule; the busiest is again `crm_app` at 33 %.
- **Size:** database 2,970.7 MB (W51 2,625.5 MB): **+345.2 MB, about +66.0 MB/day (W51 +13.9)**, the AI wave. By
  schema: `acp_contract` +135.0 MB (675.0 → 810.0), `shared` +115.6 MB (1,159.2 → 1,274.8), `geo` +42.0 MB (357.0 →
  399.0), `crm` +23.0 MB (204.2 → 227.2), `acp_shared` +19.8 MB (113.1 → 132.9), `silver_aa_internal` +4.8 MB,
  `booking` +2.0 MB, `tripplanner` +1.9 MB, `gold_aa_internal` flat. Biggest movers: `acp_contract.atom_embedding`
  455.9 → 547.8 MB (+5,800 rows), `shared.decision_log` 592.2 → 653.1 MB (+105,449 rows), `shared.llm_call_log`
  332.1 → 367.4 MB (+50,004 rows), `geo.tour_place` 220.6 → 243.9 MB (+1,380 rows), `crm.audit_event_p202612` 72.5 →
  88.1 MB, `geo.tour_junction` 53.3 → 65.5 MB (+81,216 rows), `acp_shared.ops_sample` 46.3 → 57.9 MB (+19,435 rows,
  about 3,720 a day), and `acp_contract.search_volume_monthly` new in the top 30 (18.7 MB, 107,244 rows).
- **`crm.audit_event_p202612` (W51: about 7,670 rows a day):** 111,962 → 135,131 rows, **+23,169, about 4,430 rows a
  day**, +15.6 MB (about 3.0 MB a day). The W51 trend did not continue: the rate fell by about 42 %. At this week's
  rate the December partition ends the month at **about 187,000 rows and about 123 MB** (W51 projected about 230,000
  and 150 MB). From 01/01 the writes go to the January partition: `crm.audit_ensure_partitions()` keeps three months
  ahead and the CRM alarm `audit_partitions` fires if the next month is missing, so no action.
- **Temp:** `aa_cis_dev` temp written +20,896.2 MB (81,232.0 → 102,128.2 MB cumulative; about 4.0 GB a day, W51 about
  2.8 GB a day), temp files +1,912. **The status page's latest-sample read wrote about 92 % of it** again: 2,472,981
  temp blocks (about 19,320 MB) on 6,363 calls (finding 4). By role: `cis_app` +2,542,033 blocks (the rest is a new
  pipeline segment read, 69,052 blocks), `rdsadmin` +5,651,938 (its `pg_stat_statements` reads; per day flat with
  W51), every other role 0.
- **DB time:** net role sums grew 6,541.8 s, about **52.1 s per hour of wall time (W51 26.4)**. By role: `cis_app`
  +3,846.1 s (**30.7 s/h, W51 9.1**), `crm_app` +784.3 s (6.3 s/h, W51 7.3), `aa_app_user` +762.5 s (6.1 s/h, W51
  6.6), `tripplanner` +484.4 s (3.9 s/h), `rdsadmin` +370.0 s (2.9 s/h), `booking` +252.4 s (2.0 s/h), `db_migrator`
  +36.0 s, `crm_eraser` +5.9 s. The rise is all `cis_app`: the AI wave's statements (findings 5 and 6) and the status
  page (finding 4).
- **Ledger retention:** `retention_tenant_api_usage` made its first live deletes (835 of 835 on 19/12 21:00Z; the
  oldest row moved from 16/09 to 20/09; 324 rows had crossed 90 days again by the probe, for the next run).
  **`retention_llm_cassette` is now live** (1,201 of 1,201 on 19/12; the table went 30,564 → 24,967 rows), so the W51
  dry-run question is closed. Live kinds: 7 (W51 6). Still `dry_run`: `decision_log`, `llm_call_log`,
  `web_vital_sample` (0 candidates each; `web_vital_sample` 52,441 rows, about +2,520 a day). `shared.job` has 996
  rows older than 30 days by `created_at` (W51 932; the rule is by status, which this count does not apply).
- **Statements with ≥ 20 calls and a mean above 200 ms: 10 (W51 6)**: the two CRM report medians, the platform-verdict
  reuse, `COUNTRY_PLACES_SQL`, the LLM breaker row lock (new), the old Tenant 360 total text (no new calls), the job
  list cost sum, a pipeline segment read (new), the DB Schema Dump relation list and the `atom_ranking` supersede update
  (new). Without the Schema Dump read and the dead Tenant 360 entry it is **8, above the C3 instance trigger of 5**
  (finding 7).
- **OC-072 measure met again:** new asyncpg-named savepoint entries per minute = 0 for every role (finding 9).

## C1.2 objectives this week

| Objective (Dev) | W52 evidence | Status | W51 | W50 |
|---|---|---|---|---|
| CIS tenant API reads, p95 < 150 ms | Tenant slate read 132 new calls, new-call mean 71.2 ms, p95 ~83.2 ms, max 148 ms. Tenant tour versions 3,377 new calls, 22.9 ms (~26.9 ms). A third destination-covers variant (entry new, 192 calls, mean 62.0 ms, max 228 ms) has p95 ~155.2 ms on the mean + 2 × stddev estimate, which overstates a skewed tail. The `cis_tenant_reads` group worst (~197.4 ms) is the status page's health count (`acp_shared` pattern, `cis_app`), not a tenant read | Met, one statement at the line (watch) | Met | Met |
| CIS admin list and cost pages, p95 < 1 s | `cis_llm_cost_aggregates` worst p95 ~940.7 ms = the job list cost sum (new-call mean 355.3 ms, max 2,854 ms; finding 3). Jev spend 168.3 ms (~185.2 ms). The old Tenant 360 texts had 0 new calls | Met, at risk | Met on what the probe sees | **Missed** |
| CIS job claim, mean < 20 ms | SLI mean 0.3 ms; advisory lock 96,469 new calls, about 0.006 ms each | Met | Met | Met |
| TripPlanner browse reads, p95 < 300 ms | `COUNTRY_PLACES_SQL` 67 new calls, new-call mean 277.6 ms, p95 ~745.2 ms (181 calls since creation), max 1,527 ms. Every other browse read is below 300 ms (finding 1) | **Missed** (fourth week) | Missed | Missed |
| TripPlanner assembly + outbox, p95 < 500 ms | outbox SLI 7 statements, p95 ~0.2 ms | Met | Met | Met |
| Booking API, p95 < 100 ms | trip-case SLI 27 statements, 9,168 calls, worst p95 ~4.7 ms | Met | Met | Met |
| Connection saturation, each role < 80 % of its limit | worst `crm_app` 33 % | Met | Met | Met |
| `catalog_views` (no objective of its own) | mean 12.1 ms, worst p95 ~745.2 ms = `COUNTRY_PLACES_SQL` | — | — | — |

DB error rate and `DatabaseConnections` p95 are CloudWatch signals, outside this read-only probe.

**C1.2a: TripPlanner browse is missed for the fourth consecutive weekly check (W49–W52).** The tech lead decision W51
asked for (option 1: CIS per-tour place read model at the December capacity review; option 2: judge TripPlanner browse
by request DB time) is still open, and the miss got more frequent: the cached statement ran 67 times in 5.2 days (about
13 a day; W51 21 in 8 days, about 2.6 a day). The wave's tour rewrites change the catalog, and each catalog change
empties the per-country cache, so cache misses follow content work. Recommendation unchanged (option 2 now, option 1
at the December capacity review), with one addition: during content waves the miss rate is five times higher, which
weakens option 2 alone. Ask the tech lead before creating a Linear issue.

The CIS tenant read at the line is the first week over on the estimate, not a miss; W53 checks it again.

## Top statements in the window

Top 20 by new DB time (all roles):

| # | Role | Statement (source) | New time | New calls | New-call mean | p95 (cum.) |
|---:|---|---|---:|---:|---:|---:|
| 1 | `cis_app` | LLM breaker row lock `_LOCK_SQL` on `shared.llm_provider_health` (`shared/llm_client/breaker.py`), entry new | 618.4 s | 2,200 | 281.1 ms | ~1,429.1 ms |
| 2 | `cis_app` | status page latest samples, `LATEST_SQL` (`api/services/ops_status/store.py`) | 452.3 s | 6,363 | 71.1 ms | ~162.6 ms |
| 3 | `cis_app` | platform-verdict reuse `_PLATFORM_VERDICTS_SQL` (`shared/llm_client/decide.py`) | 387.9 s | 1,094 | 354.6 ms | ~1,307.6 ms |
| 4 | `cis_app` | `INSERT INTO geo.tour_place` (place extraction), entry new | 200.1 s | 6,634 | 30.2 ms | ~128.6 ms |
| 5 | `tripplanner` | browse tour cards (`catalog.v_tour`, about 900 rows per call) | 173.1 s | 1,433 | 120.8 ms | ~184.4 ms |
| 6 | `cis_app` | status page health counts `HEALTH_SQL` (`api/services/ops_status/slo.py`), entry new | 171.7 s | 6,030 | 28.5 ms | ~197.4 ms |
| 7 | `aa_app_user` | `catalog.v_tour_place` for the CRM catalog sync | 165.9 s | 2,222 | 74.7 ms | ~589.3 ms |
| 8 | `cis_app` | `INSERT INTO acp_contract.atom_ranking`, entry new | 165.1 s | 2,366,822 | 0.07 ms | ~0.3 ms |
| 9 | `crm_app` | `crm.job` history prune | 114.3 s | 33,229 | 3.4 ms | ~7.5 ms |
| 10 | `cis_app` | atom repoint read (`services/acp_shared/atom_repoint.py`) | 109.9 s | 3,353 | 32.8 ms | ~38.6 ms |
| 11 | `aa_app_user` | tour liveness read (`shared/tour_liveness.py`) | 106.8 s | 11,094 | 9.6 ms | ~14.0 ms |
| 12 | `aa_app_user` | `catalog.v_tour` tour read, few-row variant (0.2 rows per call) | 92.5 s | 4,123 | 22.4 ms | ~22.7 ms |
| 13 | `cis_app` | status page external checks, `LATEST_SQL` (`ops_status/external.py`) | 89.6 s | 1,590 | 56.4 ms | ~94.2 ms |
| 14 | `tripplanner` | browse country list (`WITH tours AS`) | 80.9 s | 931 | 86.9 ms | ~117.3 ms |
| 15 | `aa_app_user` | tenant tour versions (`latest_versions`) | 77.3 s | 3,377 | 22.9 ms | ~26.9 ms |
| 16 | `cis_app` | job list cost sum (`shared/jobs/queue.py`) | 73.2 s | 206 | 355.3 ms | ~940.7 ms |
| 17 | `aa_app_user` | `catalog.v_tour` tour read for the CRM catalog sync | 68.9 s | 1,231 | 56.0 ms | ~67.4 ms |
| 18 | `aa_app_user` | destination covers (`cover_place`) | 63.3 s | 3,826 | 16.5 ms | ~60.6 ms |
| 19 | `crm_app` | CRM report `MESSAGES_PER_BOOKED_SQL` (`api/app/reports/queries.py`) | 56.8 s | 70 | 811.4 ms | ~969.0 ms |
| 20 | `cis_app` | status page sample series, `SAMPLES_SQL` (`ops_status/store.py`) | 56.5 s | 4,768 | 11.8 ms | ~43.0 ms |

Top 20 by new-call mean (≥ 5 new calls; the probe's own `aa_cis_admin` entries left out):

| # | Role | Statement | New calls | New-call mean | p95 (cum.) | Max | W51 |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | `crm_app` | CRM report `MESSAGES_PER_BOOKED_SQL` | 70 | 811.4 ms | ~969.0 ms | 947 ms | 554.5 ms |
| 2 | `crm_app` | CRM report `CYCLE_SQL` | 70 | 797.1 ms | ~956.9 ms | 1,059 ms | 548.5 ms |
| 3 | `cis_app` | job list cost sum (`shared/jobs/queue.py`) | 206 | 355.3 ms | ~940.7 ms | 2,854 ms | 228.6 ms |
| 4 | `cis_app` | platform-verdict reuse `_PLATFORM_VERDICTS_SQL` | 1,094 | 354.6 ms | ~1,307.6 ms | 3,254 ms | 303.9 ms |
| 5 | `cis_app` | LLM breaker row lock (entry new) | 2,200 | 281.1 ms | ~1,429.1 ms | 5,975 ms | — |
| 6 | `tripplanner` | `COUNTRY_PLACES_SQL` (`backend/browse/catalog.py`) | 67 | 277.6 ms | ~745.2 ms | 1,527 ms | 285.7 ms |
| 7 | `db_migrator` | DB Schema Dump relation list | 33 | 242.4 ms | ~441.8 ms | 691 ms | 210.6 ms |
| 8 | `cis_app` | segment tour-ids read (`array_agg(DISTINCT ta.tour_id)`, entry new) | 137 | 230.2 ms | ~338.5 ms | 514 ms | — |
| 9 | `cis_app` | segment activity read (`array_agg(ta.activity_type)`) | 65 | 204.6 ms | ~310.5 ms | 1,095 ms | 188.6 ms |
| 10 | `cis_app` | `atom_ranking` supersede update (entry new) | 138 | 201.8 ms | ~267.8 ms | 353 ms | — |
| 11 | `cis_app` | research tier counts (`acp_contract.segment_research_log`) | 32 | 193.7 ms | ~282.1 ms | 547 ms | 164.5 ms |
| 12 | `db_migrator` | DB Schema Dump count read | 33 | 190.9 ms | ~236.5 ms | 292 ms | 121.3 ms |
| 13 | `cis_app` | admin places list `WITH live AS` (`api/routers/admin_places.py`) | 10 | 190.0 ms | ~209.5 ms | 265 ms | 166.7 ms |
| 14 | `cis_app` | Jev credit spend `JEV_SPEND_SQL` (`shared/jev_credit.py`) | 278 | 168.3 ms | ~185.2 ms | 286 ms | 145.4 ms |
| 15 | `cis_app` | atom counts (`acp_contract.tour_atoms`) | 32 | 146.9 ms | ~297.5 ms | 383 ms | 151.6 ms |
| 16 | `db_migrator` | DB Schema Dump constraint list | 33 | 142.4 ms | ~163.7 ms | 224 ms | 131.9 ms |
| 17 | `tripplanner` | browse tour cards | 1,433 | 120.8 ms | ~184.4 ms | 537 ms | 83.8 ms |
| 18 | `cis_app` | place-merge cosine pairs (`services/places/merges.py`, entry new) | 444 | 115.0 ms | ~597.6 ms | 1,330 ms | — |
| 19 | `cis_app` | `atom_ranking` next version (`COALESCE(MAX(version)…)`, entry new) | 138 | 111.6 ms | ~360.4 ms | 501 ms | — |
| 20 | `cis_app` | segment country read (`mode() WITHIN GROUP`, entry new) | 418 | 111.4 ms | ~140.1 ms | 270 ms | — |

**Slow statements (> 500 ms).** As in W51, the probe reads `pg_stat_statements`, not the slow-query log
(`log_min_duration_statement` = 500 ms; the CloudWatch log export was not read, no AWS in this review). No app
statement has a new-call mean above 812 ms. Statements whose max rose past 500 ms this week, or whose entry is new with
a max above 500 ms: the LLM breaker row lock (entry new, max 5,975 ms), the platform-verdict reuse 2,039 → 3,254 ms, the
job list cost sum 1,062 → 2,854 ms, the place-merge cosine pairs (entry new, 1,330 ms), the status page health count
(entry new, 1,287 ms), the segment activity read 444 → 1,095 ms, `INSERT INTO geo.tour_place` (entry new, 804 ms),
the Schema Dump relation list 524 → 691 ms, the segment tour-ids read (entry new, 514 ms) and the `atom_ranking` next
version (entry new, 501 ms). `MESSAGES_PER_BOOKED_SQL` max 880 → 947 ms.

## Findings

1. **TripPlanner browse: fourth miss, and more cache misses (W51 finding 1).** Severity: medium.
   - `COUNTRY_PLACES_SQL`: 67 new calls (about 13 a day, W51 about 2.6), new-call mean 277.6 ms, p95 ~745.2 ms, about
     44,000 buffers and 1,080 rows per call; DB time 18.6 s (W51 6.0 s in 8 days). C1.2a above.
   - The other browse reads stay under 300 ms but rose with the catalog: tour cards 120.8 ms (W51 83.8 ms, about
     28,200 buffers and 900 rows per call, p95 ~184.4 ms), country cards 103.4 ms (W51 63.3 ms), country list 86.9 ms
     (W51 85.3 ms), country covers, new form, 72.4 ms (W51 49.1 ms), map destinations 32.0 ms (W51 39.3 ms).
   - Action: tech lead picks option 2 now and option 1 at the December capacity review (C8). Watch the tour cards
     read in W53; give it the same treatment if it passes about 200 ms on new calls.
2. **CRM report medians: still rising, near 1 s (W51 finding 5).** Severity: medium-high.
   - `MESSAGES_PER_BOOKED_SQL` and `CYCLE_SQL`: 70 new calls each, new-call means **811.4 ms and 797.1 ms** (W51 554.5
     and 548.5 ms), about 29,000 buffers per call (W51 about 20,000), all cache hits, max 947 and 1,059 ms.
   - The cost follows the agency's trip count, as W51 found (a LATERAL first-booked lookup per trip before the window
     applies). At this rate the reports page passes 1 s per read within about two weeks. AA-Partner
     `api/app/reports/queries.py` is unchanged since 14/12.
   - Action (AA-Partner, now): the W51 fix. EXPLAIN (ANALYZE, BUFFERS) both as `crm_app` with the tenant setting through
     a read-only run-script, then drive both from the `crm.trip_stage_history` rows with `to_stage = 'booked'` in the
     window and join back to `crm.trip`. Ask the tech lead before creating the Linear issue.
3. **CIS job list cost sum passed W51's 300 ms watch line (W51 finding 2).** Severity: medium.
   - `shared/jobs/queue.py` cost sum: 206 new calls, new-call mean **355.3 ms** (W51 228.6 ms), about 78,800 buffers and
     430 disk blocks per call, p95 ~940.7 ms, max 2,854 ms. It grows with `shared.job` (21,212 rows, +3,913) and with
     the wave's `llm_call_log` rows it sums. It is the CIS admin objective's group worst (p95 < 1 s, met, at risk).
   - Action (CIS, small issue): the rollup treatment W51 named: read closed days from `shared.llm_call_daily` (as CIS
     #1844 did for the External Spend tree), or bound the job list sum to the listed jobs' window.
4. **Status page reads: not fixed, larger (W51 finding 3).** Severity: medium.
   - `LATEST_SQL` (`ops_status/store.py`): 6,363 new calls (about 51 an hour, as in W51), new-call mean **71.1 ms** (W51
     54.0 ms), 452.3 s, **2,472,981 temp blocks (about 19,320 MB, about 92 % of the database's temp writes)**. It sorts
     every sample of the requested kinds in the history window; `ops_sample` holds 100,812 rows (+3,720 a day).
   - With its siblings (`HEALTH_SQL` in `ops_status/slo.py`, entry new, 6,030 calls, 28.5 ms, max 1,287 ms; external
     checks `LATEST_SQL` 56.4 ms; `SAMPLES_SQL` 11.8 ms) the status page used 770.1 s, **6.1 s of DB time per hour (W51
     4.1)**, 20 % of `cis_app`'s new time.
   - Action (CIS, small issue, no migration expected): the W51 fix, the latest sample per `(kind, subject)` with a
     LATERAL `ORDER BY sampled_at DESC LIMIT 1` on the unique index `ops_sample_kind_subject_at_key`, or `since =
     fresh_since()` where only "now" is needed; same for `external.py`. Expected: temp writes near 0.
5. **New: the LLM breaker's row lock waits.** Severity: medium.
   - The largest single `cis_app` consumer this week: `SELECT … FROM shared.llm_provider_health WHERE connection_key =
     $1 AND model_key = $2 FOR UPDATE` (`_LOCK_SQL`, `shared/llm_client/breaker.py`, `apply_transition`), entry new,
     2,200 calls, mean **281.1 ms**, p95 ~1,429.1 ms, **max 5,975 ms**, 618.4 s (16 % of `cis_app`'s new time).
   - It returns 1 row and touches about 6 buffers per call, so the time is waiting, not reading: most likely row-lock
     waits while many worker tasks record outcomes for the same deployment row during the wave. The probe cannot say
     who held the lock. `breaker.py` is unchanged since 14/11, so it is load, not a code change.
   - Impact: LLM calls in pipeline jobs wait up to about 6 s before or after the provider call. No page or C1.2
     objective is affected.
   - Action (CIS): first read the RDS log for `still waiting for … lock` lines on `llm_provider_health` in the wave
     hours (`log_lock_waits = on`). If the waits are confirmed, stop the transition from queueing: `FOR UPDATE NOWAIT`
     (or `SKIP LOCKED`) falling back to the in-process copy the module already keeps, or coalesce the per-process
     outcome writes. Decide after reading the log.
6. **The AI wave's own statements: expected, noted for the capacity review.** Severity: low.
   - The platform-verdict reuse (`_PLATFORM_VERDICTS_SQL`): 1,094 new calls, new-call mean 354.6 ms (W51 303.9 ms),
     about 2,320 rows and 543 disk blocks per call, max 3,254 ms. It slows down as `decision_log` grows (+105,449 rows,
     +60.9 MB this week).
   - Entries new with the wave: `INSERT INTO geo.tour_place` 6,634 calls, 30.2 ms, about 340,000 disk blocks in all
     (index upkeep, the HNSW index is 106.7 MB); `atom_ranking` insert 2.37 M calls at 0.07 ms; the supersede update 138
     calls, 201.8 ms, about 128,000 buffers per call; the next-version read 138 calls, 111.6 ms, about 570 disk blocks
     per call; three segment reads 111–230 ms; the place-merge cosine pairs (CIS #1912) 444 calls, 115.0 ms, max
     1,330 ms.
   - Action: none now. For the December capacity review (C8): `decision_log` grows about 60 MB per wave; EXPLAIN the
     platform-verdict reuse and the `atom_ranking` next-version read before proposing any index, and only if the
     verdict reuse passes about 500 ms on new calls.
7. **The C3 instance trigger fires on paper.** Severity: medium (input to the capacity review, no resize).
   - 10 statements with ≥ 20 calls and a mean above 200 ms (W51 6). Without the DB Schema Dump read (tooling) and the
     old Tenant 360 text (0 new calls since CIS #1844) it is 8, above the trigger of 5 (t4g.medium → m7g.large).
   - C3b says cheaper levers first, and they exist: 4 of the 8 have a known query fix (the two CRM medians, finding 2;
     the job list cost sum, finding 3; `COUNTRY_PLACES_SQL` via the C1.2a read model). The other 4 are background
     statements of the AI wave (findings 5 and 6), not request paths.
   - Action: no resize. Record the trigger in the December capacity review (OC-003 has no December write-up yet) with
     the query fixes as the response, and recount in W53.
8. **`pg_stat_statements` stays full; the probe gaps remain (W51 finding 8).** Severity: low.
   - 40 deallocation runs in 125.5 hours (about 0.32 per hour, flat). `rdsadmin` holds 72 % of the entries; its
     `pg_stat_statements` reads cost 33.3–33.6 ms on new calls (W51 33.0–33.2 ms), temp per day flat.
   - Five statements this week are "entry new" although some existed before (for example `HEALTH_SQL`, shipped 25/11),
     so evictions still hide low-call statements between probes.
   - Action unchanged (AA-CIS-Infra `db/scripts/aa838_capacity_probe.py`): per-role entry and prefix counts, worst
     statement per SLI, every SLI-matching statement with calls and mean, SLIs without the admin / migrator / owner
     logins, and a tenant-only SLI so a `cis_app` status read no longer counts as a tenant read. The C4.3a reset stays
     the tech lead's call, after the December capacity review.
9. **Savepoints and OC-072: met (W51 finding 7).** Severity: low.
   - Window: new asyncpg-named entries per minute = **0 for every role**, no deallocation run.
   - Depth-named calls in the week: `crm_app` +4,505,562 (21,920,228), `cis_app` +13,542 (56,456), `booking` +983
     (2,402).
   - asyncpg-named entries: `aa_app_user` 2,870 (unchanged), `tripplanner` 276, `db_migrator` 140, `cis_app` 172 → 74,
     `booking` 18, `crm_app` 10, `aa_cis_admin` 2 → 0. In all about 3,390 (W51 about 3,500), shrinking by eviction
     only; the Infra isolation probe and runner still nest `conn.transaction()`.
   - Action unchanged: depth-named savepoints in `db/isolation_probe.py` and `db/run_migration.py`, then delete
     `aa838_s291_savepoint_counts.py`.
10. **Booking tariff read doubled its work.** Severity: low.
    - The agency tariff statement after AA-Booking #432 (`WITH plans AS MATERIALIZED`): 669 new calls, new-call mean
      64.6 ms (W51 37.4 ms), about 8,300 buffers per call (W51 about 4,300), p95 ~81.0 ms, max 134 ms. No objective
      covers it (the Booking objective is the trip-case SLI, ~4.7 ms).
    - Action: watch in W53; EXPLAIN as `booking` if it passes 100 ms on new calls.

## W51 open points, answered

- **TripPlanner browse (C1.2a, tech lead):** no decision yet; fourth miss, misses five times more frequent during the
  wave (finding 1).
- **CIS status page `LATEST_SQL`:** not shipped; larger (finding 4).
- **AA-Partner CRM report medians:** not shipped; rising (finding 2).
- **CIS job list cost sum ("rollup if it passes about 300 ms"):** passed, 355.3 ms (finding 3).
- **New External Spend tree and Tenant 360 statements named:** the old Tenant 360 texts had 0 new calls, so CIS #1844
  is live on Dev; the new rollup reads are still below the 36 ms top-50 cutoff and not named (finding 8, the probe
  change).
- **`retention_tenant_api_usage` first deletes:** done (835 rows on 19/12; the 15/12 run is not visible in this probe,
  which shows the last run only, but the oldest row moved four days).
- **`llm_cassette` live switch (W51 finding 9):** live since before 19/12 (1,201 deleted).
- **CRM worker old texts (`DUE_SQL`, old `PARK_CLOSED_SQL`, the unidentified proposal SELECT):** 0 new calls each.
  Fixed; the unidentified SELECT was a one-off.
- **Booking old tariff text and the time-zone checks:** 0 new calls in Booking; the CRM time-zone check ran 7 times
  (first calls of new processes).
- **W51 finding 10 ad-hoc vector scans:** 0 new calls; one entry evicted. No action.
- **Infra probe and savepoint changes:** not done (findings 8 and 9).
- **Tech lead questions:** the C4.3a reset timing and whether the CRM catalog sync read is a tenant read, both still
  open. The sync read itself: 2,222 calls, new-call mean 74.7 ms (W51 131.9 ms) with half the rows per call (about 670,
  W51 about 1,270); its DB time per day is flat (about 32 s, W51 about 27 s).

## Proposed follow-ups

- **Tech lead (needs a decision):** C1.2a TripPlanner browse, option 2 now and option 1 at the December capacity
  review (recommended). The C4.3a reset after that review. Ask before creating any Linear issue.
- **AA-Partner** (`api/app/reports/queries.py` `CYCLE_SQL`, `MESSAGES_PER_BOOKED_SQL`): the W51 fix, now the most
  urgent query fix of the ecosystem (finding 2).
- **CIS** (`shared/jobs/queue.py` job list cost sum): rollup from `shared.llm_call_daily` or a bounded window
  (finding 3).
- **CIS** (`api/services/ops_status/store.py` and `external.py` `LATEST_SQL`): latest sample per `(kind, subject)` on
  the unique index (finding 4).
- **CIS** (`shared/llm_client/breaker.py`): read the RDS lock-wait log lines for `llm_provider_health`, then NOWAIT /
  SKIP LOCKED with the in-process fallback, or coalesced writes (finding 5).
- **December capacity review (C8, OC-003):** the C3 trigger at 8 with the query fixes as the response (finding 7),
  `decision_log` growth per wave and the platform-verdict reuse (finding 6), `crm.audit_event` about 187,000 rows for
  December.
- **AA-CIS-Infra:** the probe changes, now with a tenant-only SLI (finding 8); depth-named savepoints in the isolation
  probe and the runner (finding 9).
- **W53 checks:** the CIS tenant read at the line (third destination-covers variant), the CRM report medians, the job
  list cost sum, the LLM breaker lock after the wave, the tour cards read, the Booking tariff read, and the C3 count.
