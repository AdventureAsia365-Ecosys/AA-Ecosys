# C4.3 weekly DB review — W49 (S299, 30/11/2026)

Probe: DB Migrate `mode=run-script` `aa838_capacity_probe.py` (read-only catalog and `pg_stat_statements`), run
46325290865, 29/11 23:49Z. Raw output: `probe-2026-11-30.txt`. Savepoint counts (ops calendar OC-072): DB Migrate
`run-script` `aa838_s291_savepoint_counts.py`, run 46325299773, same session, two snapshots 120 s apart, raw output
`savepoint-counts-2026-11-30.txt`. Previous review: W48 (S290, probe 24/11 05:35Z), so the deltas below cover about
138.2 hours (5.8 days). "New-call mean" = (change in total time) / (change in calls) between the two probes; the
probe's p95 is mean + 2 × stddev over all calls since the entry was created (`stats_reset` 07/10).

- 9,888 statements tracked, `dealloc` 44,695 (W48 43,441): **1,254 deallocation runs in 5.8 days, about 9 per hour,
  down from about 94 per hour in W48** (finding 5). `crm_app` now holds 337 entries (W48 8,927). Because evictions
  slowed, statements of every app now survive between probes, so this week's lists show statements that W48 could not
  see (the TripPlanner tour-page read, finding 2).
- Lock waits 0, blocked sessions 0, deadlocks 0, bloat 0 (no table above 20 % dead with ≥ 1,000 dead rows),
  transactions > 60 s 0, cache hit 99.73 % (cumulative), client sessions 11 / 181 (ceiling 135). Per-role connection
  use at most 17 % (`crm_app` 1 of 6). No restart since 28/10.
- Database 2.38 GB (W48 2.33 GB, about +7 MB/day). Biggest tables unchanged: `shared.decision_log` 591 MB,
  `acp_contract.atom_embedding` 456 MB, `shared.llm_call_log` 306 MB, `geo.tour_place` 221 MB. Growth this week is
  in `crm` (77 → 91 MB: `crm.audit_export_manifest` 19.0 → 24.8 MB, `crm.audit_event_p202611` 9.4 → 15.3 MB) and
  `acp_shared` (44 → 59 MB, mostly `acp_shared.ops_sample`, 12.8 MB, new in the top tables; finding 7). Another quiet
  week for AI: `llm_call_log` got 1,658 rows in the last 7 days (W48 11,859), `decision_log` 0.
- DB time grew about 18.7 s per hour of wall time (W48 ~17). New time by role: `crm_app` 684 s (26 %),
  `tripplanner` 648 s (25 %, mostly statements that now survive, finding 2), `aa_app_user` 476 s, `rdsadmin` 350 s,
  `cis_app` 205 s, `booking` 162 s. `crm_app` used about 4.9 s per hour (W48 about 8.4 s, finding 4).
- Ledger retention: nothing past its window except `shared.job` (497 rows older than 30 days by `created_at`, W48
  1,708); `retention_job` runs live on schedule (last run deleted 35 of 35 candidates),
  `retention_cost_explorer_snapshot` live (847 of 847). The new `retention_llm_cassette` kind (CIS #1735, 29/11) runs in `dry_run` with 0 candidates, like
  `decision_log`, `llm_call_log` and `tenant_api_usage`.
- Statements with ≥ 20 calls and a mean above 200 ms: 4 (W48 1); the C3 instance trigger fires above 5, so not fired.
- C1.2 targets (worst statement p95 / mean):
  - CIS tenant reads: **met**. SLI mean 1.9 ms over 103,775 calls (W48 7.0 ms over 17,917). The group's worst p95
    (~440 ms) is AA-1179's own measurement of the retired W48 statement by the master login, not tenant traffic; the
    worst tenant-role statement is ~78 ms (finding 1). Tenant tour versions worst p95 ~61 ms;
  - CIS admin list and cost pages: met, worst p95 ~728 ms (< 1 s); the slowest one by mean is the Jev credit spend sum
    (302 ms, finding 3); admin usage view p95 ~1.7 ms;
  - job claim mean 0.4 ms (< 20 ms); new-call mean about 0.01 ms over 105,520 calls; the max advisory-lock wait
    (45 s) is still the old one, so no new long wait;
  - TripPlanner browse reads: **worst p95 ~942 ms and ~392 ms (objective < 300 ms)**, first week these statements are
    visible (finding 2); outbox p95 ~0.2 ms (< 500 ms);
  - Booking: trip-case statements 13, 875 calls, worst p95 ~1.7 ms (< 100 ms); the probe no longer reports a customer
    SLI (no customer statements). The agency tariff read sits near the line (finding 6);
  - `catalog_views` mean 14.7 ms, worst p95 ~942 ms (< 1 s; the TripPlanner country-page place read).
- **C1.2a: no escalation.** The CIS tenant-read miss of W48 did not repeat, so there are no two consecutive misses and
  the tenant-read target stays at < 150 ms (the ops calendar's "W49 decides the tenant-read target"). TripPlanner browse
  is missed for the first time; W50 decides. The queries and fix directions are below, ready for the tech lead if W50
  confirms the miss.
- **OC-072 met:** new asyncpg-named savepoint entries per minute = 0 for every role (finding 5).

## Findings

1. **The W48 tenant-read miss is gone (W48 finding 1):** the served-badge lookup `REQUEST_TOURS_SQL`
   (`shared/tour_liveness.py`) was rewritten in CIS #1671 (merged 24/11 14:54Z, nine hours after the W48 probe): the
   representative tour is computed once per request row (LATERAL) and the key state is a one-key LATERAL lookup of
   `gold_aa_internal.v_tour_liveness` (with the CIS 480 key index). AA-1179 (CIS #1694) left that statement as is and
   added tests. The W48 entry (`aa_app_user`, 806 calls, mean 121.6 ms, p95 ~155 ms) is no longer called and has left
   the lists. The live statement is below the probe's top-50-by-mean cutoff (16.4 ms) and outside `aa_app_user`'s top 5
   by mean (cutoff 29.7 ms), so its mean is under 16.4 ms. The worst tenant-role statement now is the tenant slate
   read (`services/acp_shared/slate.py` `_SLATE_SUBJECTS_SQL`, 136 calls, mean 63.8 ms, p95 ~78 ms).
   The group's worst p95 (~440 ms, `aa_cis_admin`, 180 calls, mean 136.2 ms) is the statement text
   `/* aa1179_probe request_tours t1_one w48 master */`: `aa1179_tenant_read_cost.py` timing the old W48 statement as
   the master. The probe's SLI patterns match statement text for every role, so measurement scripts land in the SLIs;
   the probe should leave out `aa_cis_admin` and `db_migrator` (follow-up). Caveat: the probe shows only the top 50 by
   mean, so a tenant statement with a low mean and a long tail could still exceed 150 ms unseen; the SLI mean
   (1.9 ms) and the lists give no sign of one.
2. **TripPlanner browse reads over their objective, first visible week:** both are in
   `backend/browse/catalog.py` (AA-TripPlanner-Web), role `tripplanner`, all buffer hits (the time is CPU):
   - `TOUR_BY_SLUG_SQL` (the tour page read): 1,962 calls, mean 197.4 ms, p95 ~392 ms, max 764 ms, about 15,000
     buffers per call for one row. `WHERE t.slug = $1 OR left(replace(t.source_id, '-', ''), 8) = $2` filters on
     values `catalog.v_tour` computes (the slug) or that no index serves, so the view is built for every tour on each
     call. The tour days read that follows it (`TOUR_DAYS_SQL`, 1,961 calls) takes 16.2 ms. Fix direction: resolve the
     slug to a key first (the Lambda already reads the slug list, `SELECT t.slug FROM catalog.v_tour t`, 152 calls,
     29.4 ms; a cached slug → `tour_id` map) and read the tour by key, which the view answers fast (Booking's keyed
     `catalog.v_tour` lookup takes 10.3 ms); or a stored, indexed slug in the CIS catalog model (CIS migration).
   - `COUNTRY_PLACES_SQL` (the destination page places, the S257 rewrite): 68 calls, mean 287.5 ms, p95 ~942 ms, max
     1,635 ms, about 900 rows and 38,000 buffers per call. Fix direction: the rows change only when the catalog does,
     so cache them per country in the Lambda (or behind the CDN TTL the page already has) rather than reading
     `catalog.v_tour_place` per page view.
   W48 reported TripPlanner browse at ~95 ms, but in W48 `tripplanner` held only 35 entries (total 43.6 s, the rest
   evicted by the CRM churn); now 335 entries and 691.6 s. Neither statement was in W48's lists, so they have no delta
   and the p95 above is over all calls since the entry was created; W50 can judge on new-call figures. Needs a TripPlanner change; proposed as a follow-up.
3. **Anomaly-breaker baseline fixed (W48 finding 3); the Jev credit spend sum is now the slowest admin read:**
   - The W48 `BASELINE_SQL` entry (2,148 calls, mean 145 ms, about 3 GB of temp) is gone: CIS #1671 put the median
     behind the per-process cache and AA-1179 (CIS #1694, 25/11) made each raw day an index range. The live statement
     is below the 16.4 ms list cutoff, and `cis_app` temp written dropped to 26,740 blocks in total (W48 368,842 from
     that one statement). AA-1179's timings of the three generations as the master (180 calls each): W48 text
     44.1 ms (p95 ~147 ms, temp 6,976 blocks), S291 text 40.4 ms (~131 ms, 6,439), S293 text 33.0 ms (~97 ms, no
     temp). The W48 admin tenant cost sums (`tenant_id = $1 OR ...`) are now two-branch statements
     (`api/services/tenant360_lists.py`) and no longer in the lists.
   - New at the top by mean: `JEV_SPEND_SQL` (`shared/jev_credit.py`, the Jev credit check every 30 min and the
     Settings card), role `cis_app`: 300 calls, mean 302.3 ms, p95 ~590 ms, max 862 ms, about 1,800 blocks read from
     disk per call; it accounts for 541,111 of `cis_app`'s 1,062,105 cumulative disk reads. It filters
     `shared.llm_call_log` on `provider` (no index leads with it) since the first top-up date, so it reads the whole
     window. Within the admin objective (< 1 s). Fix direction: an index on `(provider, created_at)` or the
     `shared.llm_call_daily` rollup for closed days plus the raw ledger for today, as the other cost reads do.
   - Also above 200 ms: the platform cost page (`api/services/platform_cost.py`, `WITH rolled AS`, 56 calls, mean
     223.5 ms, p95 ~516 ms, 25,824 temp blocks) and the admin job list cost sum (`shared/jobs/queue.py`, 90 calls,
     mean 104.8 ms, p95 ~213 ms); both within < 1 s. The pipeline's platform-verdict reuse
     (`shared/llm_client/decide.py` `_PLATFORM_VERDICTS_SQL`, 119 calls, mean 134 ms, p95 ~775 ms, max 1.8 s) has
     no C1.2 objective; noted only.
4. **CRM job-worker load cut (W48 finding 4; AA-Partner #389, merged 24/11 16:43Z, about 11 hours into the window):**

   | Statement group | W48 rate | W49 window average | W49 after the change (estimate) | #389 expectation |
   |---|---:|---:|---:|---:|
   | accepted-proposal check (`crm.proposal` join) | 60.8 / min | 15.1 / min | ~11 / min | ~12 / min |
   | agency status read (`crm.tenant`) | ~384 / min | 159.7 / min | ~140 / min | ~60 / min |
   | job history prune (`DELETE FROM crm.job`) | 8.7 / min | 4.8 / min | ~4.5 / min | ≤ 3 / min per worker process |

   The estimate assumes the W48 rates held until the merge time. The proposal check still returns almost nothing
   (9 rows in the window, 36 since the stats reset); its new-call mean is 0.93 ms and each call touches about 1,150
   buffers (W48 about 1,020), so its per-call cost still grows with the table, at a quarter of the call rate. The
   agency status read fell by about two thirds but stays above #389's ~60 / min; the probe cannot split worker reads
   from member requests (which #389 left unchanged), so W50's full post-change week gives the clean rate. The prune
   rate fits ≤ 3 / min per process if two worker processes run (the probe cannot see processes). `crm_app` new DB time
   fell from about 8.4 to 4.9 s per hour.
5. **Savepoint churn stopped; OC-072 is met:** the S296 savepoint PRs name nested savepoints by depth (CRM `crm_sp_<n>`
   AA-Partner #389, Booking `bk_sp_<n>` #331 and CIS `cis_sp_<n>` #1676, both 27/11). In the 120 s window, new
   asyncpg-named entries (`__asyncpg_savepoint_<n>__`) per minute = **0 for every role**. Depth names are in use:
   `crm_app` 7 entries with 4,298,634 calls, `cis_app` 2 entries with 6,106 calls; Booking has no depth entry yet (no
   nested transaction in the window), so its fix shows only as the absence of new asyncpg names. The asyncpg-named
   entries left (`aa_app_user` 477, `tripplanner` 276, `cis_app` 52, `db_migrator` 28, `booking` 18, `crm_app` 10) are
   old ones that stay until evicted. Two caveats. The count is net (new minus evicted) and the window had evictions,
   so W50 should see these counts only fall; `tripplanner` was not in the S296 PRs (its Lambdas also use asyncpg), so
   its count is the one to watch. And evictions have not reached zero: `dealloc` runs fell to about 9 per hour over the
   week, but the 120 s window caught 6 runs (3 per minute, 9,499 entries left). That rate cannot have lasted more than
   about 7 hours of the week (1,254 runs in total), so it is a burst, and not savepoints. Correction to W48:
   `dealloc` counts deallocation runs, not entries; each run drops the least-used 5 % of entries (about 500), so W48's
   "18,600 evictions" were 18,600 runs. `rdsadmin` (the RDS monitoring login; `pg_stat_statements` is shared by every
   database of the instance) now holds 7,941 of the 9,888 entries (W48 358). Whether it is a new churn source or the
   long tail that the CRM churn used to push out needs the per-role statement-prefix count proposed in W48 (follow-up).
   W48's restore-drill temp table suspicion is not needed to explain the CRM churn: `crm_app` fell to 337 entries.
6. **Booking season sync no longer retries the same plans (W48 finding 6; AA-Booking #328, 24/11):** the per-plan
   `catalog.v_tour` lookup ran 2,192 times in the window (about 16 per hour; W48 about 200 per hour) and the first-day
   place read 1,758 times; plans without a destination are now recorded in `booking.season_sync_checks` and rechecked
   after the policy interval. Separately, the agency tariff read (`backend/app/b2b/tariff.py` `ROWS_SQL`, AA-Booking
   #338 on 27/11) is the slowest Booking statement: one entry 312 new calls with a new-call mean of 85.6 ms (cumulative
   p95 ~109 ms, max 136 ms), the other 250 calls, mean 86.6 ms, p95 ~97 ms, about 8,000 buffers per call. It is not one
   of the C1.2 Booking statements (`booking.trip_cases`, `booking.customers`), but it is the closest Booking API read to
   the 100 ms line; watch in W50.
7. **`acp_shared.ops_sample` grows without a retention window:** the AA-1140 five-minute status sampler
   (`api/services/ops_status/sampler.py`) now runs as the `ops_status_sample` job 1,709 times in 30 days (W48 52) and
   its table holds 22,094 rows, 12.8 MB. No delete or retention kind for it was found in the CIS code. Small today, but
   it grows every 5 minutes for ever. Proposal: a C5.4 retention line and a `retention_*` kind (dry run first, like the
   others).
8. **Catalog places read keeps improving (W48 finding 2):** `catalog.v_tour_place` (`aa_app_user`, CIS catalog HTTP
   reader): 1,966 calls since W48, new-call mean **77.8 ms** (W48 window about 140 ms; cumulative 222 → 203 ms), about
   730 rows per call, no new temp spill. `catalog.v_tour_day` new-call mean 12.8 ms (W48 about 24 ms). Still the top
   statement by total time; its cumulative p95 (~667 ms) falls slowly until a C4.3a reset.

## W48 open points, answered

- **Tenant-read target (C1.2 / C1.2a):** met in W49 (finding 1). One miss (W48) then a pass, so no escalation; keep the
  objective at < 150 ms.
- **The one-off scripts** `aa838_s291_crm_load_counts.py` and `aa838_s291_explain.py` ("delete once the C4.3 W49 review
  confirms the change"): **confirmed, both can be deleted.** The CRM change is live and effective (finding 4: all three
  rates fell, the proposal check to its expected rate; savepoint churn stopped, finding 5; evictions down by about
  90 %). The agency status read above #389's expectation is a tuning question that the weekly probe can follow by delta
  (W50 is the first full post-change week); it does not need the one-off script. The S291 statements that
  `aa838_s291_explain.py` compared are live and have left the slow lists (findings 1 and 3); its own measurement runs
  (statement names `s291_*`, recorded under `cis_app`, 157 runs each) are the only trace left. The same holds for
  `aa1179_tenant_read_cost.py` and `aa1179_tenant_read_parity.py` (also "delete both once the C4.3 W49 review confirms
  the change"): confirmed, they can go in the same PR. Keep `aa838_s291_savepoint_counts.py` for the W50 recheck of
  finding 5 (its README line says delete once OC-072 is closed; OC-072 is met, so it may go too if W50 uses the probe's
  prefix count instead).
- **Evictions, size, locks, connections, job claim, Booking / TripPlanner, cost aggregates, retention:** see the
  summary bullets and findings 2 to 8.

## Proposed follow-ups

- TripPlanner: tour page read by key instead of the computed slug, and cached country places (finding 2). If W50 still
  shows the browse miss, raise it to the tech lead under C1.2a with these queries (ask before creating the Linear
  issue).
- CIS: index or rollup for `JEV_SPEND_SQL` (finding 3); retention for `acp_shared.ops_sample` (finding 7).
- Probe (AA-CIS-Infra `db/scripts/aa838_capacity_probe.py`): leave `aa_cis_admin` and `db_migrator` out of the C1.2
  SLIs (finding 1); add the per-role statement-prefix count and entry count per role between runs (finding 5); add
  the delta columns this review computes by hand (still open from W48).
- TripPlanner: name nested savepoints by depth like the S296 PRs, if W50 shows new asyncpg-named entries for
  `tripplanner` (finding 5).
- AA-CIS-Infra: delete `aa838_s291_crm_load_counts.py`, `aa838_s291_explain.py`, `aa1179_tenant_read_cost.py` and
  `aa1179_tenant_read_parity.py` with their README lines (W48 open points, above).
- CRM: recheck the agency status read rate in W50 (finding 4).
