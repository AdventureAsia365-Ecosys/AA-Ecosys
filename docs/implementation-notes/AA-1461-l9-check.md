# AA-1461: CLI tour sync check for the stored browse places (S317, lane l9-tour-place-read-model)

## Decisions

- `tools/tour-sync/checks/cis_tour_place_read_stale.sql`: the CIS job's own statement (an md5 per tour over the stored
  rows and over the `catalog.v_tour_place` rows with a destination, in the view's order), counted; must be 0. Runs in the
  CIS container as `cis_app` (SELECT on `v_tour_place` since the AA-1461 migration).
- Ships after the DB Schema Dump PR that follows the CIS migration: `test_check.py` requires every table a check reads
  to be in `docs/architecture/db-schema-reference.md`.

## Changed

- `tools/tour-sync/checks/cis_tour_place_read_stale.sql`.

## Tradeoffs

- The queue probe (`tools/tour-sync/queue.sql`) does not list `tour_place_read_refresh` yet: the list must stay equal to
  `.claude/hooks/tour_change_patterns.py` JOB_KINDS (test_check.py), an agent hook file this lane does not edit. Until
  both get the kind, a CLI run right after a publish can count a tour whose refresh is still queued (the in-app check
  waits for it through `PIPELINE_KINDS`).

## Should know

No test needed: `tools/tour-sync/test_check.py` covers every check file (header, datasets, tables in the schema
reference).
