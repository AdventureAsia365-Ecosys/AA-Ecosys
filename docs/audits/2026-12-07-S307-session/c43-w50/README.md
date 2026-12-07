# C4.3 weekly DB review — W50 (S307, 07/12/2026)

Probe: DB Migrate `mode=run-script` `aa838_capacity_probe.py` (read-only catalog and `pg_stat_statements`), run
47717438972, 06/12 23:39:53Z. Raw output: `probe-2026-12-07.txt`. Savepoint counts (ops calendar OC-072): DB Migrate
`run-script` `aa838_s291_savepoint_counts.py`, run 47717448868, two snapshots 120 s apart ending 23:44:19Z, raw output
`savepoint-counts-2026-12-07.txt`. Previous review: W49 (S299, probe 29/11 23:49:43Z), so the deltas below cover
167.8 hours (6.99 days). The S300 capacity review probe of 30/11 23:49Z
(`../../2026-12-01-S300-capacity-review/data/probe-2026-11-30.txt`) is used only to date two changes. "New-call mean"
= (change in total time) / (change in calls) between the two probes; the probe's p95 is mean + 2 × stddev over all
calls since the entry was created (`stats_reset` 07/10), so for an old entry it is cumulative, not this week's.

**The 06/12 reboot (AA-1267) and the deltas.** `postmaster_start` is 06/12 05:34:06Z: the instance was rebooted
05:33:48–05:34:59Z to apply `pg_stat_statements.max` = 20,000 (was 10,000). It reset neither statistics set:
`pg_stat_statements` keeps `stats_reset` 07/10 16:35Z and its `dealloc` counter continued (44,695 → 45,101), and the
`pg_stat_database` counters continued (commits 64.88 M → 77.00 M, no `stats_reset`). So the deltas are valid across
the reboot. What it did change: (1) the buffer cache was cold for the last 18.1 hours of the window, so calls after
05:34Z read more from disk (cumulative cache hit still 99.73 %); (2) every pool reconnected; (3) evictions stopped
after 05:34Z, so low-call statements now survive between probes. An entry evicted before the reboot and created again
later holds only calls made after W49, so it is read as it is, not as a delta: this is the case for
`COUNTRY_PLACES_SQL` (its `max` fell from 1,635 to 1,527 ms, which only happens when the entry is new, and the S300
probe of 30/11 23:49Z no longer had it). The probe cannot split the week at the reboot. AA-1267 also planned a C4.3a
reset right after the reboot; it was not run (`stats_reset` unchanged), so cumulative p95s still carry pre-fix history.

- 19,055 statements tracked of 20,000, `dealloc` 45,101 (W49 44,695): **406 deallocation runs, all before the reboot
  (about 2.7 per hour over 149.7 hours; W49 about 9 per hour), none in the savepoint window**. But at least 9,055 entries
  were created in the 18.1 hours after the reboot (the old cap was 10,000), about 500 per hour, and 26 more in the next
  4.4 minutes: the table is full again about two hours after the probe and deallocation resumes (finding 5).
  `rdsadmin` holds 12,939 entries (W49 7,941), `aa_app_user` 2,947 (W49 607), of which 2,870 are savepoint texts.
- Lock waits 0, blocked sessions 0, deadlocks 0, bloat 0 (no table above 20 % dead with ≥ 1,000 dead rows),
  transactions > 60 s 0, cache hit 99.73 % (cumulative), client sessions 24 / 181 (ceiling 135; W49 11): `cis_app` 15
  (`cis-worker` 14, W49 3), `tripplanner` 4 (two browse connections, opened at Lambda init since TripPlanner #341).
  Per-role connection use at most 17 % (`cis_app` 15 of 90, `crm_app` 1 of 6). First restart since 28/10 (above).
- Database 2.51 GB (W49 2.38 GB, about **+20 MB/day**, W49 about +7). Biggest tables unchanged: `shared.decision_log`
  592 MB, `acp_contract.atom_embedding` 456 MB, `shared.llm_call_log` 331 MB (+24 MB, +42,095 rows), `geo.tour_place`
  221 MB. Growth is in `crm` (91 → 148 MB: the new partition `crm.audit_event_p202612` 32.5 MB with 50,585 rows in six
  days, `crm.audit_export_manifest` 24.8 → 31.8 MB, `crm.audit_event_p202611` 15.3 → 22.1 MB), `acp_shared` (59 → 82 MB:
  `acp_shared.ops_sample` 12.8 → 29.0 MB, 22,094 → 49,241 rows), `shared` (`llm_cassette` 28.9 → 39.2 MB,
  `tenant_api_usage` 57.7 → 66.0 MB) and `tripplanner` (8.7 → 11.4 MB, `ai_rate_counter`). AI work is back:
  `llm_call_log` got 8,251 rows in the last 7 days (W49 1,658), `decision_log` 1,822 (W49 0). Temp written +6.2 GB in the
  week (52.9 → 59.1 GB cumulative); `cis_app` wrote 419,598 temp blocks, 91 % of them the External Spend tree (finding 2).
- DB time grew about **45 s per hour of wall time (W49 ~18.7)**: 7,557 s in the week. New time by role: `crm_app`
  2,687 s (36 %), `cis_app` 1,766 s (23 %), `aa_app_user` 1,755 s (23 %), `tripplanner` 612 s (8 %), `rdsadmin` 470 s,
  `booking` 291 s. `crm_app` used about 16.0 s per hour (W49 4.9, finding 3) and `cis_app` 10.5 s per hour (W49 1.5,
  finding 2). Role sums are over the entries present at each probe (net of evictions), as in W49.
- Ledger retention: nothing past its window except `shared.job` (772 rows older than 30 days by `created_at`, W49 497;
  the rule is succeeded 30 days, failed / cancelled 90 days, which the probe's `created_at` count does not apply);
  `retention_job` runs live on schedule (last run deleted 291 of 291), `retention_cost_explorer_snapshot` live (106 of
  106). Live kinds 6 (W49 2): `retention_tenant_api_usage` (S300 D7; its oldest row, 16/09 13:53Z, passes 90 days on
  15/12, so the first real deletes fall in W51), `retention_ops_sample`, `retention_ops_event`,
  `retention_ops_external_check` (0 candidates each: the tables are younger than their windows). In `dry_run` with 0
  candidates: `decision_log`, `llm_call_log`, `llm_cassette` and the new `web_vital_sample` (CIS 522).
- Statements with ≥ 20 calls and a mean above 200 ms: 5 (W49 4): the External Spend tree, `COUNTRY_PLACES_SQL`, the
  Tenant 360 all-time cost sum, the pipeline's platform-verdict reuse and the admin daily cost series. The C3 instance
  trigger fires above 5, so it is at the line, not fired.
- C1.2 targets (worst statement p95 / mean):
  - CIS tenant reads: **met**. SLI mean 3.4 ms over 330,733 calls (W49 1.9 ms over 103,775); the SLI pattern
    (`acp_shared.%`) now also catches the status page's `acp_shared.ops_sample` reads (`cis_app`, 13,902 calls), which are
    not tenant reads. The worst tenant-role statement is again the tenant slate read (`_SLATE_SUBJECTS_SQL`, 530 new
    calls, new-call mean 64.7 ms, p95 ~83 ms, max 148 ms). The group's worst p95 (~398 ms) belongs to a statement outside
    the probe's lists (fewer than 5 calls, or a mean below the 41.7 ms top-50 cutoff), so it cannot be named; no
    tenant-role statement in the lists comes near 150 ms. Tenant tour versions worst p95 ~106 ms (W49 ~61 ms), the main
    versions read new-call mean 19.3 ms. The CRM catalog sync read of `catalog.v_tour_place` is kept apart as in W49
    (finding 6);
  - CIS admin list and cost pages: **missed, first week.** The External Spend tree (`api/routers/admin_llm_ops.py`
    `_TREE_SQL`): 72 calls, mean 768 ms, p95 ~1,504 ms, max 2.8 s (finding 2). Admin usage view p95 ~4.9 ms;
  - job claim mean 0.4 ms (< 20 ms); new-call mean about 0.008 ms over 129,737 calls; the max advisory-lock wait (45 s)
    is still the old one;
  - TripPlanner browse reads: **missed, second consecutive week.** `COUNTRY_PLACES_SQL` 93 calls (all after W49), mean
    285.2 ms, p95 ~795 ms, max 1,527 ms; also the planner stops read `STOPS_SQL` (11 calls, mean 472.5 ms, p95 ~587 ms).
    The tour page read is fixed: 1,921 calls, mean 54.8 ms, p95 ~115 ms (finding 1). Outbox p95 ~0.2 ms (< 500 ms);
  - Booking: trip-case statements 46, 3,184 calls, worst p95 ~16.9 ms (< 100 ms): met. The agency tariff read is now
    above 100 ms on new calls (136 ms), but it is not one of the C1.2 Booking statements (finding 7);
  - `catalog_views` mean 14.3 ms; the group's worst p95 (~6,833 ms) is, like the tenant-read one, a statement outside
    the lists (probe follow-up). The slowest listed catalog read is `catalog.v_tour_place` (finding 6).
- **C1.2a: escalation for TripPlanner browse.** `COUNTRY_PLACES_SQL` missed in W49 (mean 287.5 ms, p95 ~942 ms) and
  misses again on calls made after W49 (above). Two consecutive weekly misses, so it goes to the tech lead with the
  query and a proposed fix (section below; ask before creating the Linear issue). The tech lead already approved this
  fix as S300 capacity review decision D3 (01/12): the key-first tour read shipped (TripPlanner #312), the country
  places cache did not. The admin miss is the first; W51 decides. No other target missed.
- **OC-072 met again:** new asyncpg-named savepoint entries per minute = 0 for every role; the asyncpg-named entries
  that grew over the week come from the Infra isolation probe's own logins, not the app pools (finding 4).

## C1.2a escalation — TripPlanner browse (for the tech lead)

Offending query (`backend/browse/catalog.py` in AA-TripPlanner-Web, role `tripplanner`, the country page's only
`catalog.v_tour_place` read, run through `fetch_place_read` with `force_custom_plan` and `jit = off`):

```sql
SELECT p.destination_id::text AS destination_id, p.destination_name, p.lat, p.lng,
       p.tour_id::text AS tour_id, p.activity_types, p.located_by, p.precision, p.day_number
FROM catalog.v_tour_place p
WHERE p.tour_id = ANY($1::uuid[]) AND p.destination_id IS NOT NULL
```

W49: 68 calls, mean 287.5 ms, p95 ~942 ms, max 1,635 ms, about 900 rows and 38,000 buffers per call. W50 (93 calls, all
after W49): mean 285.2 ms, p95 ~795 ms, max 1,527 ms, about 1,100 rows and 45,700 buffers per call (about 42 buffers
per row: the view does four LATERAL lookups per place), all buffer hits except 1,141 blocks. Since TripPlanner #344
(06/12) the country page lists every tour of the country (Nepal 82), so the id list and the rows per call can only
grow.

Proposed fix, cheapest first (C3b):

1. **TripPlanner, now (0 USD):** cache the place rows per country in the browse Lambda, keyed by the country slug and
   the catalog's change marker the Lambda already reads (`TEXT_UPDATED_AT_SQL`), for at most the page's CDN TTL. This
   cuts the page's DB time and the load to about one read per country per catalog change. It does not make the
   statement itself cheaper, so the per-statement p95 this review measures stays near 800 ms on a cache miss.
2. **CIS, structural:** the rows depend only on the published catalog, so a per-tour place summary that CIS refreshes
   when it publishes (the C3 "materialised catalog read model" trigger, on since the S300 review) turns the read into an
   index lookup for every reader (`aa_app_user` reads the same view, finding 6). Needs a CIS migration and the tech
   lead's yes.

Recommendation: ship 1 this week and decide 2 at the December capacity review; if the tech lead prefers to judge
TripPlanner browse by request DB time (Performance Insights by `db.application.name`, C1.1b) once 1 is live, record that
in C1.2. The same review should take `STOPS_SQL` (`backend/browse/stops.py`, finding 1).

## Findings

1. **TripPlanner browse: the tour page read is fixed, the country page read is not, and a third read misses (W49
   finding 2):**
   - `TOUR_BY_SLUG_SQL`: TripPlanner #312 (merged 30/11 03:58Z) resolves the tour key first in a subquery. The old entry
     got 3 calls in the window (the S300 probe of 30/11 23:49Z already shows its final 1,965) and the new statement 1,921
     calls, mean 54.8 ms, p95 ~115 ms, max 278 ms, about 3,600 buffers per call (W49 about 15,000). Meets < 300 ms.
   - `COUNTRY_PLACES_SQL`: unchanged; second miss, see the escalation above.
   - `STOPS_SQL` (`backend/browse/stops.py`, the planner trip panel and the shared trip view: `catalog.v_tour_component`
     joined to `catalog.v_destination` on `component_id = ANY($1)`): 11 calls, mean 472.5 ms, p95 ~587 ms, max 556 ms,
     about 228,000 buffers per call for about 10 rows. First week it is visible. That many buffers for ten rows says the
     id filter is applied above the view instead of inside it (the W49 tour-read pattern). Fix direction: EXPLAIN it on
     Dev through a read-only run-script, then filter on the key the view can push down (as #312 did) and run it through
     `fetch_place_read` like the other place reads. Few calls, so little load, but each one costs half a second.
   - The other browse reads stay under 300 ms: tour cards new-call mean 93.5 ms (p95 ~186 ms), country covers 67.2 ms
     (~159 ms), countries 88.3 ms and 69.1 ms, map tiles 35.2 ms. `tripplanner` new DB time 612 s (W49 648 s).
2. **CIS admin cost reads: one miss and one near the line (first week):**
   - The External Spend tree (`_TREE_SQL`, `api/routers/admin_llm_ops.py`, unchanged since September): 72 calls (all or
     nearly all after 30/11 23:49Z; the S300 probe does not list it), mean 768 ms, p95 ~1,504 ms, max 2.8 s, 5,300 temp blocks
     (41 MB) and 10,000 disk blocks per call. A 30-day GROUP BY on raw `shared.llm_call_log` with jsonb FILTERs (159,420
     rows in 30 days, rising with AI work); AA-1267 found it the largest statement of the 01/12 02:00Z memory dip. Fix
     direction: closed days from `shared.llm_call_daily` (it needs the per-stage, per-role and quality counts the tree
     shows, so the rollup may need those columns: CIS migration) plus the raw ledger for today, as the Jev spend and
     platform cost reads already do.
   - The Tenant 360 cost sums (`api/services/tenant360_lists.py` `TENANT_COST_TOTAL_SQL` / `TENANT_COST_WINDOW_SQL`).
     Their live statements share the query id of AA-1179's S291 measurement, so the probe shows them under the text
     `PREPARE s291_tenant_total_internal_new` / `..._window_internal_new` (`pg_stat_statements` keeps the first text it
     saw). 371 new calls each, new-call mean **270.9 ms** and 161.7 ms (cumulative p95 ~857 ms and ~505 ms, max 2.9 s and
     2.2 s), about 19,900 buffers per call, of which about 8,800 come from disk. Together they read 6.54 M blocks
     (about 50 GB) from disk this week: **91 % of `cis_app`'s new disk reads** (1.06 M → 8.21 M cumulative). 19,900
     buffers is about the whole `llm_call_log` heap (160 MB), so the internal tenant's `tenant_id IS NULL` branch reads
     most of the ledger on every call. Within < 1 s on mean, not on max. Fix direction: the same rollup plus today's raw
     rows (or a per-tenant running total).
   - Within the objective: the admin daily cost series (`admin_llm_ops.py`, 35 calls, mean 206.6 ms, p95 ~365 ms), the
     job list cost sum (`shared/jobs/queue.py`, new-call mean 148.4 ms, p95 ~392 ms, max 1.06 s, about 54,000 buffers
     per call), the platform cost page (entry created again, 60 calls, mean 49.6 ms; W49 223.5 ms).
   - Jev credit spend (W49 finding 3) fixed by CIS #1745 (30/11): the new `JEV_SPEND_SQL` reads the daily rollup plus
     the raw ledger with a partial index: 284 calls, mean 142.1 ms (W49 302.3 ms), p95 ~165 ms, about 2,600 buffers per
     call, almost no disk reads (W49 about 1,800 disk blocks per call). Its raw branch still visits every `typesafe` row
     since the first top-up and drops the rolled-up days with a per-row NOT EXISTS; bounding it to the days after the
     last rolled day would cut the rest. Small; no objective at risk.
   - No C1.2 objective, noted only: the pipeline's platform-verdict reuse (`shared/llm_client/decide.py`
     `_PLATFORM_VERDICTS_SQL`) new-call mean 237.7 ms over 350 calls (p95 ~1.04 s cumulative, max 1.9 s, about 2,000
     rows per call); the atom repoint read (`services/acp_shared/atom_repoint.py`) is `cis_app`'s largest consumer,
     16,931 calls, new-call mean 29.9 ms, 506 s.
3. **CRM job worker: two sync statements now cost most of the CRM's DB time (W48 / W49 finding 4):**

   | Statement (AA-Partner) | Calls in window | New-call mean | Buffers per call | Rows |
   |---|---:|---:|---:|---:|
   | `DUE_SQL` / `LOCK_SQL`, `api/app/booking/proposal_lines.py` (accepted builder versions without AA lines) | 110,654 (11.0 / min) | **12.0 ms** (W49 0.93) | 13,600 (W49 1,150) | 46 in the week |
   | `PARK_CLOSED_SQL`, `api/app/proposals/holds.py` (AA-1383, new) | 9,679 (about 1 / min) | **40.6 ms**, p95 ~701 ms, max 3.3 s | 68,600 | 0 |
   | agency status read (`crm.tenant`) | 1,561,112 (155 / min) | 0.06 ms | 4 | — |
   | job history prune (`DELETE FROM crm.job`) | 44,974 (4.5 / min) | 3.3 ms | 950 | — |

   The proposal check's per-call cost keeps growing: about 1,150 buffers in W49, about 2,260 between W49 and the S300
   probe (24 hours), about 15,500 in the six days after. With `PARK_CLOSED_SQL` it accounts for 1,723 s of `crm_app`'s
   2,687 s, and both return nothing almost every time. The tables are small (`crm.proposal` about 380 rows,
   `crm.option` about 1,000, `crm.booking_line` about 250 in the 06/12 schema dump), so this is plan shape (the NOT
   EXISTS / EXISTS subqueries and the RLS-filtered joins re-run per candidate row), not data volume, and it grows with
   every accepted proposal, option and line the B2B rehearsals add. Fix direction: EXPLAIN (ANALYZE, BUFFERS) both as
   `crm_app` with the tenant setting through a read-only run-script, then index or rewrite the anti-join (for example a
   partial index on accepted builder proposals with a hold, a lateral `option_id` lookup per proposal), and skip the
   per-agency run when no accepted builder proposal has a hold. The agency status read stays at 155 per minute over the
   first full post-#389 week (W49 estimate about 140; #389 expected about 60): cheap per call, so a tuning question only.
   The prune rate is unchanged. No C1.2 objective for the CRM worker.
4. **Savepoints and OC-072:** in the 120 s window, new asyncpg-named entries (`__asyncpg_savepoint_<n>__`) per minute =
   **0 for every role**, and no deallocation run. Depth names are in use by the app pools: `crm_app` 8 entries with
   10,340,508 calls, `cis_app` 2 with 24,972, and now Booking 2 with 706 (W49 none: its fix is now visible). The
   asyncpg-named entries grew over the week: `aa_app_user` 477 → 2,870, `aa_cis_admin` 236 (new in the count),
   `cis_app` 52 → 186, `db_migrator` 28 → 140, `tripplanner` 276 → 294, `booking` 18 → 22. Most likely source: the
   AA-CIS-Infra isolation probe (`db/isolation_probe.py`). It logs in as `aa_app_user`, `cis_app`, `booking` and
   `tripplanner` with plain asyncpg connections and runs each check in a nested `conn.transaction()` (27 call sites, many
   in loops), and it ran six times after the reboot (06/12 07:32Z to 13:17Z, one of them failed); the `aa_cis_admin` and `db_migrator`
   entries match DB Migrate runs and run-scripts. The CIS tenant pool (`aa_app_user`) uses the depth-named connection
   since CIS #1676. asyncpg numbers savepoints with a per-connection counter, so each run reuses the same texts: the set
   is bounded by the probe's shape, shifts when checks are added, and only stayed visible now because evictions stopped.
   These texts take about 3,750 of the 20,000 slots. Fix direction: depth-named savepoints in the Infra isolation probe
   and runner (the CIS `shared/pg_connection.py` pattern). No TripPlanner change needed for its 18 new entries.
5. **`pg_stat_statements` fills up again:** at least 9,055 new entries in the 18 hours after the reboot (about 500 per
   hour) and 919 free slots when the savepoint script ended (23:44Z), so the 20,000 cap is reached about two hours after the probe and each
   deallocation run then drops 1,000 entries. `rdsadmin` (the RDS monitoring login) grew 7,941 → 12,939 entries and now
   holds 68 %; besides the isolation-probe savepoints (finding 4) it is the main new-text source. Its lists show several
   near-identical `select queryid, calls, ... from pg_stat_statements` reads with different query ids (consistent with
   the Performance Insights collector, which is on; not confirmed), and those reads spill to temp (`rdsadmin`
   +4.87 M temp blocks in the week, one variant 4.4 M cumulative), a cost that grows with the number of entries. Which
   texts churn needs the per-role statement-prefix count proposed in W48 and W49 (still not in the probe). Until then
   the larger cap buys about a day of new texts, not a week. The C4.3a reset that AA-1267 planned can run now, after
   this snapshot (tech lead's call): W51 would then read every entry as new calls only.
6. **The CRM catalog sync read grows with its rows (W49 finding 8):** `catalog.v_tour_place` (`aa_app_user`, the CIS
   catalog HTTP reader behind the CRM's hourly catalog sync): 1,430 calls, new-call mean **137.3 ms** (W49 77.8 ms),
   about 1,260 rows per call (W49 about 730) while the catalog stays at about 845 tours, so the cost per row is flat
   (about 0.11 ms) and the time follows the rows each call asks for. `catalog.v_tour_day` new-call mean 23.4 ms (W49
   12.8 ms). The cumulative p95 (~642 ms) still carries the pre-fix history (no reset). W48 and W49 kept this read out
   of the tenant-read SLI and so does this review; if the tech lead counts it as a tenant read (C1.2 lists `catalog.*`),
   a 137 ms mean puts its p95 above 150 ms and it would be a first miss. Fix direction: smaller pages from the CRM sync
   (AA-Partner) or the CIS read model of the escalation above.
7. **Booking agency tariff read over 100 ms (W49 finding 6):** `backend/app/b2b/tariff.py` `ROWS_SQL`: 874 new calls,
   new-call mean **136.0 ms** (W49 85.6 ms; about 101 ms from W49 to 30/11, about 143 ms after), p95 ~196 ms
   cumulative, about 9,500 buffers and 17 rows per call. It runs a LATERAL `catalog.v_tour` lookup and a correlated
   component count for every price row before DISTINCT ON and LIMIT, so it grows with sellable plans and price rows.
   Not a C1.2 Booking statement, but the slowest Booking API read. Fix direction: apply DISTINCT ON and LIMIT to the price
   rows first, then look up titles and component counts for the page only (one keyed `catalog.v_tour` read per tour,
   10 ms in Booking's own lookup). Also small: `SELECT EXISTS (SELECT 1 FROM pg_timezone_names WHERE name = $1)` takes
   57 ms in Booking (`backend/app/ops/lifecycle.py`, 403 calls, max 495 ms) and 97.7 ms in the CRM
   (`api/app/intake/settings.py`, 82 calls), because the function reads the zone files on each call; checking against a
   list cached once per process would make it free.
8. **Retention and the status samples (W49 finding 7) closed:** CIS #1745 (30/11) added `retention_ops_sample`; it runs
   live since S300 with the 30-day window of DM-7, 0 candidates so far (oldest samples are younger than 30 days). The
   table grows about 3,900 rows a day, inside the "up to about 4,000 rows a day" of its DM-7 row, so it settles near
   120,000 rows (about 70 MB). The other new tables in the top list (`crm.audit_event_p202612`,
   `acp_shared.audit_log`) are within their rules.

## W49 open points, answered

- **TripPlanner browse (W49: "W50 decides"):** decided. Second consecutive miss on `COUNTRY_PLACES_SQL`, judged on
  calls made after W49 only (its entry was created again during the week); escalated under C1.2a above. `TOUR_BY_SLUG_SQL`
  meets the objective since TripPlanner #312.
- **Probe changes** (leave `aa_cis_admin` and `db_migrator` out of the SLIs, per-role statement-prefix and entry counts,
  delta columns): not done; `aa838_capacity_probe.py` last changed 29/11. The two unattributable group worsts this week
  (tenant reads ~398 ms, catalog views ~6,833 ms) show why the probe should also print the worst statement of each SLI
  and drop statements with fewer than 5 calls.
- **One-off scripts:** `aa838_s291_crm_load_counts.py`, `aa838_s291_explain.py`, `aa1179_tenant_read_cost.py` and
  `aa1179_tenant_read_parity.py` are gone from AA-CIS-Infra `main`. `aa838_s291_savepoint_counts.py` did the W50
  recheck; it can go once the isolation probe names savepoints by depth or the capacity probe gets the per-role count.
- **TripPlanner savepoints:** 18 new asyncpg-named entries, most likely the isolation probe's `tripplanner` login
  (finding 4); no TripPlanner change.
- **CRM agency status read:** 155 per minute over the full week (finding 3).
- **Booking tariff read:** watched; worse, now over 100 ms on new calls (finding 7).
- **Jev spend index or rollup, `ops_sample` retention:** done in CIS #1745 (findings 2 and 8).

## Proposed follow-ups

- TripPlanner (`backend/browse/catalog.py`): per-country cache of the country places read; the CIS read model to the
  December capacity review (escalation). `backend/browse/stops.py`: EXPLAIN and push the `component_id` filter into the
  view (finding 1). Ask the tech lead before creating the Linear issue (C1.2a).
- CIS (`api/routers/admin_llm_ops.py` `_TREE_SQL`; `api/services/tenant360_lists.py` cost sums): closed days from
  `shared.llm_call_daily` plus today's raw rows, with rollup columns added if the tree needs them (finding 2). If W51
  still shows the admin miss, it is the second and goes to the tech lead.
- CIS (`shared/jev_credit.py`): bound the raw branch to the days after the last rolled day (finding 2, small).
- AA-Partner (`api/app/booking/proposal_lines.py` `DUE_SQL` / `LOCK_SQL`, `api/app/proposals/holds.py`
  `PARK_CLOSED_SQL`): EXPLAIN as `crm_app`, then index or rewrite the anti-join and skip agencies with nothing due
  (finding 3); `api/app/intake/settings.py`: cached time-zone list (finding 7).
- AA-Booking (`backend/app/b2b/tariff.py` `ROWS_SQL`): limit the price rows first, then look up the page's tours
  (finding 7); `backend/app/ops/lifecycle.py`: cached time-zone list.
- AA-CIS-Infra (`db/isolation_probe.py`, `db/run_migration.py`): depth-named savepoints (finding 4).
  `db/scripts/aa838_capacity_probe.py`: per-role entry and statement-prefix counts, the worst statement per SLI, SLIs
  without `aa_cis_admin`, `db_migrator`, the `*_owner` roles and statements under 5 calls, delta columns (findings 4 and
  5). Then delete `aa838_s291_savepoint_counts.py`.
- Tech lead: whether to run the C4.3a `pg_stat_statements_reset()` now that this snapshot is saved (finding 5), and
  whether the CRM catalog sync read counts as a tenant read (finding 6).
