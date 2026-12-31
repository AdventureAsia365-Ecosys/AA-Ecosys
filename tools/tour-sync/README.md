# tools/tour-sync — is everything derived from tours up to date?

A tour feeds atoms, segments, scores, routes, places, photos, the catalogue, TripPlanner, Booking, the CRM and the
agencies' own rewritten copies. After a rewrite, a repair, an import or a retirement, "published" is not the end: these
data must follow. The hook `.claude/hooks/tour_change_guard.py` records every such change; this tool is the check that
clears it (AA-1428). Orchestrator only: the queries run in the app containers.

| File | What it is |
|---|---|
| `check.py` | `plan`, `record`, `status`, `wait`, `issue` (usage: `check.py --help` and its docstring) |
| `checks/*.sql` | One check per file (below); `booking_scheduled_job.sql` reads the result of Booking's own job |
| `queue.sql` | The probe that runs first: jobs that still change tours or rebuild what is derived from them |
| `tour_state.py` | The state files in `<main checkout>/.tmp-session/tour-sync/`, shared with the hook |
| `test_check.py` | Offline tests (Docs lint, "Tour sync check tests") |

## Booking runs its own checks (AA-1473)

Booking's checks live in AA-Booking (`backend/app/ops/tour_sync_checks/*.sql`, same header) and run as the job
`bk_tour_sync_check` in `booking.job`, every 15 minutes, together with the soft-key orphan counts generated from the
contract register `docs/contracts/rules/soft-keys.v1.json` (data standards DM-4.2). This tool does not hold their SQL:
`checks/booking_scheduled_job.sql` (`reads: job`) reads the newest run, one row per check. `record` takes a run only
when it started after the plan, the last change and the queue probe; an earlier run means WAIT (exit 3): run that step
again after the next run (at most 15 minutes), then `record`. A failed run or no run yet is refused. A check that only
reports (`gate: no`, the orphan counts) shows as INFO and never fails the record. Every check, its owner role and its
schedule: the check register [`docs/ops/check-register.json`](../../docs/ops/check-register.json)
(`python3 tools/checks/register.py list`).

## The CRM reads the whole catalogue first (AA-1488)

The CRM keeps its own copy of the tours, filled by its hourly job `crm_catalog_sync`. The CRM container cannot read the
CIS catalogue, so a missing tour cannot be counted there. `checks/crm_catalog_full_pass.sql` (`reads: job`) reads when the
newest complete pass began: `record` waits until one began after the last tour change (at most an hour). On 31/12/2026
the other CRM check passed while 14 of 24 new tours were not in the CRM yet.

## The steps

1. `python3 tools/tour-sync/check.py plan` prints two lines per query: build the script, run it. Run each line as its own
   Bash call, in the printed order.
2. `python3 tools/tour-sync/check.py record` reads the outputs: exit 0 pass, 1 a check failed (its `repair` line says what
   to do), 2 an output cannot be used, 3 jobs are still running.
3. After a repair, plan and record again: an older output never counts.

While jobs run for hours, `check.py wait --until 2026-12-20T08:00 --why "s1_rewrite of 24 tours"` holds the Stop reminder
(7 days at most). It does not open the wave close or the Done.

The hook takes the issues of a change from the paths of the command and its scripts (`aa1428/`) and from the first
`AA-<n>` in the head of each script. Missing: `check.py issue AA-1428`. Wrong: `check.py issue AA-1275 --remove --why
"only cited"`; the reason stays in `status` and goes into `last-check.json`.

## A check file

```sql
-- id: cis_live_tour_without_atoms          (the file name)
-- service: cis                             (cis | booking | tripplanner | crm)
-- compares: one plain sentence, true when the check passes
-- needs_empty_queue: yes                   (yes: only valid when the queue probe is 0)
-- repair: what to do when the count is above 0
-- datasets: atoms                          (optional; names from tour_change_patterns.py, so `plan` can list the gaps)
-- reads: count                             (optional; `job` = reads the newest run of an app's check job, see above)
SELECT count(*) AS count FROM ...
```

- One read-only query with a column named `count`. It passes at 0; a query that returns a row per group is summed.
- The query must return a row when all is well, so never filter the zero away (`HAVING count(*) > 0`).
- Table and column names come from `docs/architecture/db-schema-reference.md`. A container reads only its own schemas
  (`cis`: no `booking.*`; `booking`: its schema and the `catalog` views; `crm`: `crm.*`). TripPlanner has no container with
  a database login: its checks run in the CIS container, which may read the `tripplanner.v_ops_*` views. A `crm` check
  runs in the CRM one-off read task (AA-1440: ECS exec into the CRM is off); the printed commands and the outputs in
  `.tmp-session/ecsx/` are the same.
- Counts only, never a name or a text of a person (the PII guard refuses the script).

## When the hook holds a step by mistake

Run the check: it costs a few read-only queries and clears the record. When the check cannot run (the database is down),
the tech lead can make a waiver in their own terminal; agents cannot write it:
`echo '{"reason": "why", "until": "2026-12-20"}' > .tmp-session/tour-sync/waiver.json`. Without `until` it covers only the
changes made before the file.
