# AA-1461: CLI tour sync check for the stored browse places (S317, lane l9-tour-place-read-model)

## Decisions

- `tools/tour-sync/checks/cis_tour_place_read_stale.sql`: the CIS job's own statement (an md5 per tour over the stored
  rows and over the `catalog.v_tour_place` rows with a destination, in the view's order), counted; must be 0. Runs in the
  CIS container as `cis_app` (SELECT on `v_tour_place` since the AA-1461 migration).
- Ships after the DB Schema Dump PR that follows the CIS migration: `test_check.py` requires every table a check reads
  to be in `docs/architecture/db-schema-reference.md`.

## Changed

- `tools/tour-sync/checks/cis_tour_place_read_stale.sql`.
- `docs/ops/job-kinds.md`: a hand-written note row for `tour_place_read_refresh` (the generated CIS block picks the
  kind up once the CIS refresh PR is on main; test_check.py needs every queue probe kind in this register).

## Tradeoffs

- The queue probe (`tools/tour-sync/queue.sql`) must list `tour_place_read_refresh`, or a CLI run right after a
  publish or graph build counts a tour whose refresh is still queued (coalesced, 3 to 20 minutes) and records FAIL.
  The list must stay equal to `.claude/hooks/tour_change_patterns.py` JOB_KINDS (test_check.py), an agent hook
  file the coordinating agent edits, not a lane: the change is prepared as one patch for both files
  (`.tmp-session/S317/l9-queue-probe-kind.patch`, also adds `tour_place_read_job` to JOB_MODULES) and joins this
  PR before it ships. Until it lands, the live check waits for every `tour_place_read_refresh` job to end before
  `check.py plan`.

## Should know

No test needed: `tools/tour-sync/test_check.py` covers every check file (header, datasets, tables in the schema
reference).
