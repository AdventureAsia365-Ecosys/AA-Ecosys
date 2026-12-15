# C4.3 weekly DB review — W51 (S313, 15/12/2026)

Probe: DB Migrate `mode=run-script` `aa838_capacity_probe.py` (read-only catalog and `pg_stat_statements`, script
sha256 `50bfae9cf203`, unchanged since 29/11), AA-CIS-Infra run 49422666468, probe time 14/12 23:47:47Z. Raw output:
`probe-2026-12-15.txt`. Savepoint counts (ops calendar OC-072): DB Migrate `run-script` `aa838_s291_savepoint_counts.py`,
run 49422682764, two snapshots 120 s apart ending 23:52:33Z, raw output `savepoint-counts-2026-12-15.txt`. Previous
review: W50 (S307, probe 06/12 23:39:53Z), so the deltas below cover **192.1 hours (8.0 days)**. Method as in W50:
"new-call mean" = (change in total time) / (change in calls) between the two probes; the probe's p95 is mean + 2 ×
stddev over all calls since the entry was created (`stats_reset` 07/10), so for an old entry it is cumulative, not this
week's. Role sums are over the entries present at each probe (net of evictions). No restart in the window
(`postmaster_start` 06/12 05:34:06Z, as in W50), no `pg_stat_statements` reset (`stats_reset` 07/10 16:35Z; the C4.3a
reset AA-1267 planned was not run), so every delta is valid.

**Fixes that landed in the window** (merge times on `main`; this review did not check the Dev deploys, the probe shows
their effect): TripPlanner #351 (07/12 01:36Z, country places cache + `STOPS_SQL` rewrite), AA-Partner #492 (07/12
02:29Z, Booking sync proposal reads once per agency, agency gate, time-zone list per process), AA-Booking #432 (07/12
02:29Z, agency tariff `ROWS_SQL`, time-zone list per process), CIS #1844 / CIS 527 (08/12 09:15Z, External Spend tree
and Tenant 360 cost sums read closed days from `shared.llm_call_daily`). All four are AA-1209 follow-ups of W50.

## Summary

- **Statements:** 19,601 tracked of 20,000, `dealloc` 45,167 (W50 45,101): **66 deallocation runs in 192.1 hours
  (about 0.34 per hour; W50 about 2.7 per hour before the reboot)**, none in the savepoint window
  (`dealloc_per_min=0.00`, 19,638 entries at 23:52Z). Each run drops about 1,000 entries (5 % of the table), so about
  66,000 low-call entries were replaced this week. `rdsadmin` holds 14,187 entries (72 %; W50 12,939), `aa_app_user`
  2,944 (2,870 of them savepoint texts), `aa_cis_admin` 78 (W50 378). Low-call statements are evicted between probes:
  the W50 External Spend tree entry (72 calls) is gone (finding 2, finding 8).
- **Locks and bloat:** lock waits 0 (`held+waiting=9 waiting=0`), blocked sessions 0, deadlocks 0 (cumulative counter),
  transactions > 60 s 0, bloat 0 (no table above 20 % dead with ≥ 1,000 dead rows; highest `generated_content` 9.0 %
  and `geo.tour_place` 7.2 %), cache hit 99.74 % (cumulative), `xid_age` 6,593,424 (W50 5,884,440). Unused indexes
  179, 12.3 MB (W50 190, 10.9 MB).
- **Connections:** client sessions 25 / 181 (ceiling 135; W50 24). Per role vs `CONNECTION LIMIT`: `cis_app` 16 / 90
  (18 %; `cis-worker` 14, `cis-api` 2), `crm_app` 2 / 6 (33 %, W50 17 %), `tripplanner` 3 / 30 (10 %; assembly, browse,
  jobs one each, W50 browse 2), `booking` 1 / 15 (7 %), `aa_app_user` 0 / 15, `db_migrator` 0 / 5. Every role is below
  the 80 % rule; the busiest is `crm_app` at 33 %.
- **Size:** database 2,625.5 MB (W50 2,514.1 MB): **+111.4 MB, about +13.9 MB/day** (W50 about +20). By schema: `crm`
  +56.7 MB (147.5 → 204.2), `acp_shared` +31.4 MB (81.7 → 113.1), `shared` +16.3 MB (1,142.9 → 1,159.2), `booking`
  +3.4 MB, `tripplanner` +2.9 MB; the CIS content schemas (`acp_contract`, `geo`, `silver_aa_internal`,
  `gold_aa_internal`) are flat. Biggest movers: `crm.audit_event_p202612` 32.5 → 72.5 MB (50,585 → 111,962 rows,
  about 7,670 rows/day), `acp_shared.ops_sample` 29.0 → 46.3 MB (49,241 → 81,377 rows, about 4,016/day),
  `crm.audit_export_manifest` 31.8 → 39.5 MB (50,327 → 62,807 rows), `shared.tenant_api_usage` 66.0 → 71.7 MB (277,633
  → 301,538 rows), `shared.job` 33.5 → 36.7 MB, `tripplanner.ai_rate_counter` 9.4 → 12.3 MB, and
  `acp_shared.web_vital_sample` new in the top 30 (12.9 MB, 39,268 rows). Biggest tables unchanged: `shared.decision_log`
  592.2 MB, `acp_contract.atom_embedding` 455.9 MB, `shared.llm_call_log` 332.1 MB, `geo.tour_place` 220.6 MB. AI work
  was quiet: `llm_call_log` got 926 rows in the last 7 days (W50 8,251), `decision_log` 192 (W50 1,822).
- **Temp:** `aa_cis_dev` temp written +22,161.7 MB in the week (59,070.3 → 81,232.0 MB cumulative; W50 +6.2 GB), temp
  files +2,293. **One statement wrote about 97 % of it:** the status page's latest-sample read wrote 2,756,576 temp
  blocks (about 21,536 MB) on 9,888 calls (finding 3). By role (`pg_stat_statements`, net of evictions): `cis_app`
  +2,369,922 blocks (446,338 → 2,816,260), `rdsadmin` +8,731,594 (13,239,841 → 21,971,435; its monitoring reads of
  `pg_stat_statements` most likely run outside `aa_cis_dev`, as the per-database counter is far smaller), every other
  role 0. The W50 External Spend tree's temp (5,300 blocks per call) is gone with its entry.
- **DB time:** net role sums grew 5,063.9 s, about **26.4 s per hour of wall time (W50 ~45)**. By role: `cis_app`
  +1,749.7 s (9.1 s/h, W50 10.5), `crm_app` +1,395.2 s (**7.3 s/h, W50 16.0**), `aa_app_user` +1,263.4 s (6.6 s/h, W50
  10.5), `rdsadmin` +533.6 s (2.8 s/h, W50 2.8), `booking` +295.3 s (1.5 s/h), `db_migrator` +42.8 s, `crm_eraser`
  +11.6 s, `tripplanner` −224.3 s net (its W50-listed entries that are gone held 397.5 s, so its new time is at least
  173.2 s; W50 612 s). The drop is the CRM worker fix (finding 4) and the end of the AI pipeline burst.
- **Ledger retention:** `retention_ops_external_check` made its first live deletes (792 of 792 on 14/12 21:00Z),
  `retention_cost_explorer_snapshot` live (513 of 513), `retention_job` live (297 of 297), `retention_ops_sample`,
  `retention_ops_event` and `retention_tenant_api_usage` live with 0 candidates. `retention_tenant_api_usage`: the
  oldest row (16/09 13:53Z) passes 90 days on 15/12 13:53Z, so the first real deletes fall in the 15/12 21:00Z run
  (check in W52). In `dry_run`: `decision_log`, `llm_call_log`, `web_vital_sample` (0 candidates) and
  **`llm_cassette`, now 7,450 candidates (W50 0)** (finding 9). `shared.job` has 932 rows older than 30 days by
  `created_at` (W50 772; the rule is succeeded 30 days, failed / cancelled 90 days, which this count does not apply).
- **Statements with ≥ 20 calls and a mean above 200 ms: 6 (W50 5)**: the two CRM report medians (finding 5), the
  pipeline's platform-verdict reuse, the old Tenant 360 total-cost text, `COUNTRY_PLACES_SQL`, and the nightly DB Schema
  Dump catalog read (`db_migrator`). The C3 instance trigger counts primary-path statements; without the Schema Dump read
  it is 5, at the line, not fired (C3b: query fixes first in any case).
- **OC-072 met again:** new asyncpg-named savepoint entries per minute = 0 for every role (finding 7).

## C1.2 objectives this week

| Objective (Dev) | W51 evidence | Status | W50 | W49 |
|---|---|---|---|---|
| CIS tenant API reads, p95 < 150 ms | SLI 95 statements, 551,921 calls, mean 4.3 ms. Worst listed tenant-role statement: the tenant slate read, 384 new calls, new-call mean 63.3 ms, p95 ~81.4 ms, max 148 ms. Group worst p95 ~398.2 ms is again a statement outside the lists (W50 ~398.1). Tenant tour versions worst p95 ~110.8 ms | Met | Met | Met |
| CIS admin list and cost pages, p95 < 1 s | `cis_llm_cost_aggregates` worst p95 ~899.3 ms (the old Tenant 360 total text, cumulative); job list cost sum p95 ~468.1 ms; Jev spend p95 ~162.8 ms. The External Spend tree entry was evicted and no admin cost statement with ≥ 5 calls is above the 36.0 ms mean-list cutoff (finding 2) | Met on what the probe sees | **Missed** (first) | Met |
| CIS job claim, mean < 20 ms | SLI mean 0.3 ms; advisory lock 148,661 new calls, about 0.007 ms each | Met | Met | Met |
| TripPlanner browse reads, p95 < 300 ms | `COUNTRY_PLACES_SQL` 21 new calls, new-call mean 285.7 ms, p95 ~751.9 ms (114 calls since creation), max 1,527 ms. Every other browse read is below 300 ms (finding 1) | **Missed** (third week) | Missed | Missed |
| TripPlanner assembly + outbox, p95 < 500 ms | outbox SLI 7 statements, p95 ~0.2 ms | Met | Met | Met |
| Booking API, p95 < 100 ms | trip-case SLI 25 statements, 7,132 calls, worst p95 ~2.3 ms | Met | Met | Met |
| Connection saturation, each role < 80 % of its limit | worst `crm_app` 33 % | Met | Met | Met |
| `catalog_views` (no objective of its own) | mean 12.2 ms, worst p95 ~751.9 ms = `COUNTRY_PLACES_SQL` (W50 group worst ~6,833 ms was an unlisted entry, now gone) | — | — | — |

DB error rate and `DatabaseConnections` p95 are CloudWatch signals, outside this read-only probe.

**C1.2a: TripPlanner browse is still missed, now three consecutive weekly checks (W49, W50, W51), and goes to the
tech lead again.** W50 escalated it with the query and a two-step fix. Step 1 shipped: TripPlanner #351 caches the
place rows per country, so the statement now runs 21 times a week instead of 93 and its DB time fell 26.5 s → 6.0 s.
W50 said this would happen: step 1 does not make the statement itself cheaper. On a cache miss it still costs about
285 ms on average and about 750 ms at p95 (about 60,850 buffers and 1,550 rows per call; Nepal lists 82 tours since
TripPlanner #344). This needs a decision from the tech lead, not more code in TripPlanner:

1. **Keep the per-statement measure and approve step 2:** the CIS per-tour place summary (materialised catalog read
   model, refreshed on publish; C3 trigger on since S300). It needs a CIS migration and fixes the CRM catalog sync read
   as well (finding 6). Proposed for the December capacity review (C8).
2. **Or record in C1.2 that TripPlanner browse is judged by request DB time** (Performance Insights by
   `db.application.name`, C1.1b). With the cache, a cache hit costs no DB time, and the miss rate is about one read per
   country per catalog change or 30 minutes.

Recommendation: option 2 now (the page-level cost is solved), and option 1 at the December capacity review together
with finding 6. Ask the tech lead before creating a Linear issue for either.

The CIS admin miss of W50 was not repeated, so it is not a second consecutive miss and is not escalated. No other
objective slipped.

## Top statements in the window

Top 20 by new DB time (all roles; "entry new" = not in the W50 lists, so its numbers are cumulative since creation):

| # | Role | Statement (source) | New time | New calls | New-call mean | p95 (cum.) |
|---:|---|---|---:|---:|---:|---:|
| 1 | `cis_app` | status page latest samples, `LATEST_SQL` (`api/services/ops_status/store.py`) | 533.8 s | 9,888 | 54.0 ms | ~138.9 ms |
| 2 | `cis_app` | atom repoint read (`services/acp_shared/atom_repoint.py`) | 300.7 s | 10,352 | 29.0 ms | ~37.6 ms |
| 3 | `aa_app_user` | tour liveness read (`shared/tour_liveness.py`) | 250.3 s | 30,470 | 8.2 ms | ~13.8 ms |
| 4 | `aa_app_user` | `catalog.v_tour_place` for the CRM catalog sync | 215.2 s | 1,632 | 131.9 ms | ~617.1 ms |
| 5 | `aa_app_user` | tenant tour versions (`latest_versions`) | 202.4 s | 10,383 | 19.5 ms | ~25.8 ms |
| 6 | `aa_app_user` | destination covers (`cover_place`) | 198.1 s | 9,982 | 19.8 ms | ~57.4 ms |
| 7 | `cis_app` | status page external checks, `LATEST_SQL` (`api/services/ops_status/external.py`), entry new | 175.5 s | 4,326 | 40.6 ms | ~83.6 ms |
| 8 | `crm_app` | `crm.job` history prune | 161.7 s | 51,101 | 3.2 ms | ~7.2 ms |
| 9 | `crm_app` | CRM report `MESSAGES_PER_BOOKED_SQL` (`api/app/reports/queries.py`) | 109.8 s | 198 | 554.5 ms | ~813.2 ms |
| 10 | `crm_app` | CRM report `CYCLE_SQL` (same file) | 108.6 s | 198 | 548.5 ms | ~806.2 ms |
| 11 | `crm_app` | old `PARK_CLOSED_SQL` text (`api/app/proposals/holds.py` before #492) | 89.0 s | 1,964 | 45.3 ms | ~716.4 ms |
| 12 | `cis_app` | status page sample series, `SAMPLES_SQL` (`ops_status/store.py`) | 78.6 s | 7,416 | 10.6 ms | ~42.2 ms |
| 13 | `rdsadmin` | `pg_stat_activity` poll | 75.9 s | 691,443 | 0.1 ms | ~0.4 ms |
| 14 | `rdsadmin` | `pg_stat_statements` read (variant 1) | 75.7 s | 2,282 | 33.2 ms | ~37.2 ms |
| 15 | `tripplanner` | tenant route read `ROUTE_SQL` (`backend/assembly/leads.py`), entry new | 71.3 s | 121,132 | 0.6 ms | ~1.2 ms |
| 16 | `crm_app` | agency status read (`crm.tenant`) | 70.9 s | 1,751,347 | 0.04 ms | ~0.2 ms |
| 17 | `rdsadmin` | `pg_stat_statements` read (variant 2) | 67.9 s | 2,056 | 33.0 ms | ~32.5 ms |
| 18 | `aa_app_user` | visible-tour count | 61.0 s | 1,222 | 49.9 ms | ~66.5 ms |
| 19 | `aa_app_user` | `catalog.v_tour` tour read | 60.7 s | 1,632 | 37.2 ms | ~57.9 ms |
| 20 | `cis_app` | Jev credit spend `JEV_SPEND_SQL` (`shared/jev_credit.py`) | 60.2 s | 414 | 145.4 ms | ~162.8 ms |

Top 20 by new-call mean (≥ 5 new calls; the probe's own `aa_cis_admin` entries left out):

| # | Role | Statement | New calls | New-call mean | p95 (cum.) | Max | W50 |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | `crm_app` | CRM report `MESSAGES_PER_BOOKED_SQL` | 198 | 554.5 ms | ~813.2 ms | 880 ms | 185.1 ms (all calls) |
| 2 | `crm_app` | CRM report `CYCLE_SQL` | 198 | 548.5 ms | ~806.2 ms | 1,059 ms | 181.8 ms (all calls) |
| 3 | `cis_app` | Tenant 360 total cost, old text (`PREPARE s291_tenant_total_internal_new`) | 29 | 355.2 ms | ~899.3 ms | 2,926 ms | 270.9 ms, 371 calls |
| 4 | `cis_app` | platform-verdict reuse `_PLATFORM_VERDICTS_SQL` (`shared/llm_client/decide.py`) | 127 | 303.9 ms | ~1,137.7 ms | 2,039 ms | 237.7 ms, 350 calls |
| 5 | `tripplanner` | `COUNTRY_PLACES_SQL` (`backend/browse/catalog.py`) | 21 | 285.7 ms | ~751.9 ms | 1,527 ms | 285.2 ms, 93 calls |
| 6 | `cis_app` | job list cost sum (`shared/jobs/queue.py`) | 49 | 228.6 ms | ~468.1 ms | 1,062 ms | 148.4 ms |
| 7 | `db_migrator` | DB Schema Dump relation list | 47 | 210.6 ms | ~388.3 ms | 524 ms | — |
| 8 | `cis_app` | segment activity read (`array_agg(ta.activity_type)`) | 79 | 188.6 ms | ~258.5 ms | 444 ms | — |
| 9 | `cis_app` | admin places list `WITH live AS` (`api/routers/admin_places.py`) | 48 | 166.7 ms | ~188.7 ms | 207 ms | — |
| 10 | `cis_app` | research tier counts (`acp_contract.segment_research_log`) | 31 | 164.5 ms | ~259.0 ms | 547 ms | — |
| 11 | `cis_app` | atom counts (`acp_contract.tour_atoms`) | 31 | 151.6 ms | ~295.2 ms | 383 ms | — |
| 12 | `cis_app` | Jev credit spend | 414 | 145.4 ms | ~162.8 ms | 286 ms | 142.1 ms |
| 13 | `db_migrator` | DB Schema Dump constraint list | 47 | 131.9 ms | ~150.1 ms | 173 ms | — |
| 14 | `aa_app_user` | `catalog.v_tour_place` for the CRM catalog sync | 1,632 | 131.9 ms | ~617.1 ms | 1,529 ms | 137.3 ms |
| 15 | `cis_app` | Tenant 360 window cost, old text | 29 | 131.0 ms | ~494.6 ms | 2,205 ms | 161.7 ms, 371 calls |
| 16 | `db_migrator` | DB Schema Dump count read | 47 | 121.3 ms | ~151.5 ms | 190 ms | — |
| 17 | `booking` | agency tariff `ROWS_SQL`, old text (before #432) | 46 | 115.2 ms | ~199.4 ms | 272 ms | 136.0 ms, 874 calls |
| 18 | `aa_app_user` | destination covers, second variant (entry new) | 37 | 101.2 ms | ~110.8 ms | 117 ms | — |
| 19 | `cis_app` | `geo.tour_place` embedding scan (entry new, finding 10) | 100 | 100.8 ms | ~516.0 ms | 2,165 ms | — |
| 20 | `crm_app` | `pg_timezone_names` check (before #492) | 7 | 100.0 ms | ~394.2 ms | 408 ms | 97.7 ms, 82 calls |

**Slow statements (> 500 ms).** The probe reads `pg_stat_statements`, not the slow-query log
(`log_min_duration_statement` = 500 ms; the CloudWatch log export was not read, no AWS in this review). On
`pg_stat_statements`, no app statement has a new-call mean above 555 ms (the probe's own one-call ledger count
took 1,109 ms). Statements whose max rose past 500 ms this week, or
whose entry is new with a max above 500 ms: old `PARK_CLOSED_SQL` 3,304 → 3,766 ms, an unidentified `crm_app`
`SELECT p.proposal_id FROM crm.proposal p WHERE p.proposal_id IN (...)` (entry new, 130 calls, max 3,133 ms, 0 rows;
finding 4), old `DUE_SQL` 2,013 → 2,219 ms, the `geo.tour_place` embedding scans (entries new, max 2,165 and 1,835 ms),
the platform-verdict reuse 1,888 → 2,039 ms, `CYCLE_SQL` 370 → 1,059 ms, `MESSAGES_PER_BOOKED_SQL` 359 → 880 ms, the
research tier counts 196 → 547 ms, the CRM hold-line read `SELECT DISTINCT ON (l.bk_hold_id)` 172 → 540 ms (125,960
new calls, mean 0.3 ms), and the Schema Dump relation list 428 → 524 ms.

## Findings

1. **TripPlanner browse: the cache works, the statement still misses (W50 finding 1).**
   - `COUNTRY_PLACES_SQL`: 21 new calls (W50 93), new-call mean 285.7 ms, p95 ~751.9 ms, about 60,850 buffers per
     call; DB time 6.0 s (W50 26.5 s). Third consecutive miss, C1.2a above. Proposed: the tech lead picks option 2 now
     and option 1 at the December capacity review.
   - `STOPS_SQL` (rewritten in #351): the old entry (W50 11 calls, 472.5 ms) is gone and the new text is not in the
     lists, so it has a mean below 36.0 ms or fewer than 5 calls. Fixed as far as the probe can see; no action.
   - The other browse reads stay under 300 ms: tour cards 334 new calls, new-call mean 83.8 ms (p95 ~174.4 ms);
     country list 85.3 ms (~121.6 ms); country cards 63.3 ms (~122.0 ms); country covers, new form, 49.1 ms (~72.1 ms);
     map destinations 39.3 ms (~90.1 ms); tour page (`TOUR_BY_SLUG_SQL`, #312) 33 calls, 36.4 ms (~114.7 ms). No
     action.
2. **CIS admin cost reads: not missed this week; the evidence is thinner than it should be (W50 finding 2).**
   CIS #1844 (08/12) moved the External Spend tree and the Tenant 360 sums onto `shared.llm_call_daily`.
   - The tree's W50 entry (72 calls, mean 768 ms, p95 ~1,504 ms) was evicted (finding 8), and no tree statement with
     ≥ 5 calls is above the 36.0 ms mean-list cutoff. So it is fixed or it is rarely called; the probe cannot name it.
   - The old Tenant 360 texts ran 29 times each (W50 371): total 355.2 ms, window 131.0 ms. Together they read 722,725
     blocks from disk (W50 6.54 M). The probe cannot tell whether these calls came before #1844 reached Dev or from its
     "nothing rolled" branch, which runs the old statement verbatim.
   - Within the objective but rising: the job list cost sum (`shared/jobs/queue.py`) 49 new calls, new-call mean
     228.6 ms (W50 148.4 ms), about 65,200 buffers and 760 disk blocks per call, p95 ~468.1 ms, max 1,062 ms. It grows
     with `shared.job` (17,299 rows, +2,548 in the week). Flat: Jev spend 145.4 ms (W50 142.1 ms).
   - No objective, noted only: the platform-verdict reuse (`_PLATFORM_VERDICTS_SQL`, `shared/llm_client/decide.py`)
     127 new calls (W50 350), new-call mean 303.9 ms (W50 237.7 ms), about 1,790 rows and 436 disk blocks per call.
   - Proposed: no CIS code now. W52 confirms with the probe naming the worst statement per SLI (Infra follow-up,
     finding 8). If the job list cost sum keeps rising, give it the same rollup treatment.
3. **New: the Ecosystem status page's latest-sample read is the largest CIS DB consumer and writes about 97 % of the
   temp files.** `LATEST_SQL` in `api/services/ops_status/store.py` (`SELECT DISTINCT ON (kind, subject) ... FROM
   acp_shared.ops_sample WHERE kind = ANY($1) AND sampled_at >= $2 ORDER BY kind, subject, sampled_at DESC`):
   - Load: 9,888 new calls (about 51 an hour), new-call mean **54.0 ms** (W50 18.6 ms over all calls), 533.8 s (30 % of
     `cis_app`'s new time). It wrote **2,756,576 temp blocks** (about 279 per call, about 21,536 MB) and returned about
     5.5 rows per call.
   - Cause: the callers (`ops_status/__init__.py`, `sections.py`, `forecast.py`) pass `since = now − history_days`, so
     every call sorts every sample of those kinds in the history window. The sort no longer fits in `work_mem`
     (4,096 kB) now that `ops_sample` holds 81,377 rows (W50 49,241).
   - Outlook: it will get worse until the 30-day retention caps the table near 120,000 rows.
   - The sibling reads add 254.1 s more: external checks `LATEST_SQL` (`ops_status/external.py`, 4,326 calls, 40.6 ms,
     175.5 s) and `SAMPLES_SQL` (7,416 calls, 10.6 ms, 1,226 rows per call, 78.6 s). With them the status page is
     about 45 % of `cis_app`'s new DB time.
   - No C1.2 objective is at risk (it is an admin page, well under 1 s), but it is the one growing cost in CIS.
   - Proposed fix (CIS, no migration expected): read the latest sample per `(kind, subject)` with a LATERAL `ORDER BY
     sampled_at DESC LIMIT 1` on the existing unique index `ops_sample_kind_subject_at_key`, over the subjects of the
     requested kinds; or bound `since` to `fresh_since()` for callers that only need "now", and keep the history-window
     scan for the "last seen" case. Same for `external.py`. Expected: temp writes near 0, a few ms per call.
4. **CRM job worker fixed (W50 finding 3, AA-Partner #492).**
   - Old texts: `DUE_SQL` ran 2,094 times in the window (W50 110,654; 24.0 ms, about 27,000 buffers per call) and old
     `PARK_CLOSED_SQL` 1,964 times (W50 9,679; 45.3 ms, about 76,200 buffers). Together 139.3 s (W50 1,723 s).
   - New texts (MATERIALIZED CTEs behind the agency gate): not in the lists, so each is below 36.0 ms mean or rare.
   - Effect: `crm_app` fell from 16.0 to 7.3 s of DB time per hour.
   - Unchanged: the agency status read, 1,751,347 calls (about 152 per minute; W50 155), 0.04 ms each. The prune,
     51,101 calls (4.4 per minute), new-call mean 3.2 ms.
   - The unidentified `SELECT p.proposal_id FROM crm.proposal p WHERE p.proposal_id IN (SELECT q.proposal_id FROM
     crm.proposal q JOIN crm.trip t ...)` (130 calls, mean 48.1 ms, max 3,133 ms, 0 rows) is the old park lock subquery
     run as a plain SELECT. It is not in AA-Partner `main` or the Infra history, and is most likely the read-only Dev
     measurement for #492. No action unless it shows new calls in W52.
5. **New: the CRM reports' two median reads tripled.** `CYCLE_SQL` and `MESSAGES_PER_BOOKED_SQL`
   (`api/app/reports/queries.py`, AA-Partner):
   - Cost: 198 new calls each, new-call means **548.5 ms and 554.5 ms** (W50 181.8 and 185.1 ms over all calls), about
     20,000 buffers per call, all cache hits, max 1,059 ms and 880 ms.
   - Cause: both run a LATERAL `min(h.at)` lookup on `crm.trip_stage_history` (via `trip_stage_history_trip_idx`) for
     every trip of the agency and only then apply the window to the result. `MESSAGES_PER_BOOKED_SQL` adds a message
     count per trip. So the cost follows the agency's trip count, which the B2B rehearsals keep raising, not the window.
   - No C1.2 objective covers the CRM, but if the cost keeps growing at this week's rate, the reports page passes 1 s per read soon.
   - Proposed fix (AA-Partner): EXPLAIN (ANALYZE, BUFFERS) both as `crm_app` with the tenant setting through a read-only
     run-script; then drive both from the `crm.trip_stage_history` rows with `to_stage = 'booked'` in the window
     (grouped by trip, `_NOT_UNDONE` applied there) and join back to `crm.trip`. Add an index on `(to_stage, at)` if the
     plan needs one (the table has about 3,353 rows, so probably not).
6. **The CRM catalog sync read is flat (W50 finding 6).** `catalog.v_tour_place` for `aa_app_user`: 1,632 calls (W50
   1,430), new-call mean 131.9 ms (W50 137.3 ms), about 1,266 rows and 30,300 buffers per call. `catalog.v_tour_day`
   22.6 ms (W50 23.4 ms). It is still kept out of the tenant-read SLI. Whether it counts as a tenant read is still the
   tech lead's question from W50. The CIS read model of the C1.2a option 1 fixes it too. No other action.
7. **Savepoints and OC-072: met (W50 finding 4).**
   - Window: in the 120 s window, new asyncpg-named entries (`__asyncpg_savepoint_<n>__`) per minute = **0 for every
     role**, and no deallocation run.
   - Depth-named calls in the week: `crm_app` +7,074,158 (17,414,666), `cis_app` +17,942 (42,914), `booking` +713
     (1,419).
   - asyncpg-named entries: `aa_app_user` 2,870 (unchanged), `tripplanner` 294 → 276, `cis_app` 186 → 172, `booking`
     22 → 18, `db_migrator` 140, `aa_cis_admin` 236 → 2. In all about 3,500 savepoint texts (W50 about 3,770). They
     shrank by eviction only: `db/isolation_probe.py` and `db/run_migration.py` in AA-CIS-Infra still use nested
     `conn.transaction()` (last changed 30/11).
   - Proposed fix unchanged: depth-named savepoints in the isolation probe and the runner (the CIS
     `shared/pg_connection.py` pattern).
8. **`pg_stat_statements` is full, and eviction now hides the weekly review's own targets (W50 finding 5).**
   - Churn: 19,601 entries, 66 deallocation runs in the week (about 1,000 entries each). That is far below W50's
     post-reboot estimate of about 500 new texts per hour, but enough to drop the low-call admin statements between
     probes (the External Spend tree had 72 calls).
   - `rdsadmin`: holds 72 % of the entries. Its `pg_stat_statements` reads now cost 33.0–33.2 ms on new calls (W50
     about 17.6–21 ms cumulative) and wrote 8.73 M temp blocks in the week (W50 4.87 M): the cost grows with the table,
     as W50 expected.
   - Probe: `aa838_capacity_probe.py` is unchanged since 29/11 (per-role entry and prefix counts, the worst statement
     per SLI, SLIs without `aa_cis_admin` / `db_migrator` / `*_owner` and calls < 5, delta columns: not done).
   - Proposed fix (AA-CIS-Infra): those probe changes, plus one more: print every statement whose text matches an SLI
     pattern with its calls and mean, so an admin statement with few calls is named even when it is below the
     top-50 cutoff.
   - The C4.3a reset stays the tech lead's call. After this snapshot it would make W52 read new calls only, but it
     would also reset the cumulative p95s that the C1.2a TripPlanner decision relies on. Suggest: run it only after the
     December capacity review.
9. **Retention: `llm_cassette` has rows past its window but is still a dry run.** `retention_llm_cassette` found 7,450
   candidates on 14/12 (W50 0). The table is 40.6 MB, 30,564 rows (+969 in the week). Deleting cassettes cannot be
   undone. Proposed: put the live switch on the weekly decision page (tech lead), with the replay tests that still need
   old cassettes named first. Also noted for the December capacity review:
   - `crm.audit_event_p202612` grows about 7,670 rows a day (about 230,000 rows and about 150 MB by month end, if the
     rate holds). Its retention rule is not in this probe.
   - `acp_shared.ops_sample` adds about 4,016 rows a day, the top of its DM-7 row.
   - `acp_shared.web_vital_sample` (39,268 rows, dry run, 0 candidates).
10. **New, noted only: ad-hoc vector scans as `cis_app`.** Five new entries scan `geo.tour_place` embeddings
    (`SELECT destination_id, MIN(embedding <=> $1::vector) AS best ... GROUP BY ...` and `WITH scan AS MATERIALIZED
    ...`), with 100, 100, 100, 124 and 124 calls. Means are 41.7–100.8 ms, max up to 2,165 ms, up to about 37,500 buffers per
    call, and 12,317 and 12,260 disk blocks on two of them. The texts are not in CIS `main`, and the round call counts
    look like a measurement run through the `cis_app` login (ECS exec), not app load. No action. If this becomes a
    feature, it should use the HNSW index (`geo.tour_place_embedding_hnsw`, 96 MB, 224 scans) and log its cost as
    `adhoc_<issue>` if it calls a model.

## W50 open points, answered

- **TripPlanner browse (escalated in W50):** step 1 shipped (#351); the per-statement miss continues (third week);
  back to the tech lead for the option 1 / option 2 decision (C1.2a above). `STOPS_SQL` fixed. `TOUR_BY_SLUG_SQL` still
  meets.
- **CIS admin cost (W50: "W51 decides"):** decided: no second miss. CIS #1844 shipped the rollup reads (finding 2).
- **CIS Jev spend raw branch bound (small):** not changed; flat at 145.4 ms. Still optional.
- **CRM worker `DUE_SQL` / `LOCK_SQL` / `PARK_CLOSED_SQL`:** fixed by AA-Partner #492 (finding 4).
- **Booking tariff `ROWS_SQL` and the time-zone checks:** fixed by AA-Booking #432 and AA-Partner #492. The new tariff
  statement (`WITH plans AS MATERIALIZED`): 898 calls, mean **37.4 ms** (W50 136.0 ms), p95 ~47.1 ms, max 68 ms,
  about 4,300 buffers per call (W50 about 9,500). The time-zone check ran 30 times in Booking (W50 403) and 7 times in
  the CRM (W50 82), each the first call of a process or a call before the deploy.
- **Infra isolation probe savepoints:** not done (finding 7).
- **Capacity probe changes:** not done (finding 8).
- **`aa838_s291_savepoint_counts.py`:** used again for OC-072. Delete it once the probe counts savepoints per role.
- **Tech lead questions from W50:** the C4.3a reset (finding 8) and whether the CRM catalog sync read is a tenant read
  (finding 6). Both are still open.

## Proposed follow-ups

- **Tech lead (C1.2a, needs a decision):** TripPlanner browse. Either record request DB time (PI) as the C1.2 measure
  now, or approve the CIS per-tour place read model for the December capacity review (recommended: both, in that order).
  Also: the `llm_cassette` live retention switch (finding 9) and the C4.3a reset timing (finding 8). Ask before
  creating any Linear issue.
- **CIS** (`api/services/ops_status/store.py` `LATEST_SQL`, `api/services/ops_status/external.py` `LATEST_SQL`): latest
  sample per `(kind, subject)` on the unique index, or `since = fresh_since()` where only "now" is needed (finding 3).
  A small issue; it is the largest CIS DB consumer and the temp writer.
- **AA-Partner** (`api/app/reports/queries.py` `CYCLE_SQL`, `MESSAGES_PER_BOOKED_SQL`): EXPLAIN as `crm_app`, then
  start from the booked stage-history rows in the window (finding 5).
- **AA-CIS-Infra** (`db/scripts/aa838_capacity_probe.py`): per-role entry and prefix counts, worst statement per SLI,
  every SLI-matching statement with calls and mean, SLIs without the admin / migrator / owner logins and calls < 5,
  delta columns (finding 8). `db/isolation_probe.py`, `db/run_migration.py`: depth-named savepoints (finding 7). Then
  delete `aa838_s291_savepoint_counts.py`.
- **CIS** (`shared/jobs/queue.py` job list cost sum): watch in W52; rollup or bound if it passes about 300 ms on new
  calls (finding 2).
- **W52 checks:** the first `retention_tenant_api_usage` deletes (15/12 run), the new tree and Tenant 360 statements
  named, `COUNTRY_PLACES_SQL` call count, the CRM report medians.
