# AA-1425 l17 — lane checks match CI (implementation notes)

Session S315 (18/12/2026), lane l17-lane-checks-ci-parity, Claude Code. Repo: AA-Ecosys root only. Source: six S315
lessons where a lane's checks were green and CI went red. The tech lead's S313 rule says a lesson a machine can catch
becomes a guard in the same session.

## Decisions

- **One new check, `ci-parity`, in `tools/workflows/lane_checks.py`.** The logic lives in `tools/workflows/lane_parity.py`.
  What runs per repo is data in `tools/workflows/lane_parity.json`, so adding a suite needs no code change. The check is
  HEAVY like `prepush`: it takes the same lock and passes the same RAM-1 gate, and it runs right after that worktree's
  pre-push.
- **A suite runs only when the diff touches its inputs** (`when_changed` path prefixes, or `route_files` for routes).
  When nothing applies, the check line is SKIP. Four kinds:
  - `node-workflow-tests` (CIS, `frontend/` changed): every `node --test` line of `ci.yml` and `admin-routes.yml`,
    read at run time, never copied. The working directory comes from the step's `working-directory`, else the job's
    `defaults.run.working-directory`, else `default_cwd`. A command that two jobs repeat runs once. This catches
    G16 `visualPages`, `factDraftErrors` and the router samples (`adminRoutes.test.mjs`, which only `admin-routes.yml`
    runs). If `frontend/node_modules` is missing the suite FAILs and says to run `npm ci`, because CI runs these tests.
  - `pytest-files` (CIS `frontend-readers`, Booking `repo-wide-scanners`): test files under a glob whose text matches
    a regex, plus a fixed `always` list. On CIS, `narrow` keeps only the tests that name a changed file or a folder
    above one. Booking uses a marker regex (`.rglob(`, `os.walk(`, `ls-files`) plus `test_no_issue_ids.py`, and runs when `backend/`, `frontend/`, `migrations/` or `.github/` changes, because the scanners read all four trees (`test_gateway_bypass.py` and `test_admin_deploy_smoke.py` walk `frontend/`; a review found the first `backend/`-only scope missed a frontend-only lane). The CIS
    unit environment comes from the pre-push's `UNIT_ENV` array, read at run time. Booking uses `ENVIRONMENT=test`, as
    its pre-push does.
  - `route-integration` (CIS, a file under `api/routers/` changed): every route of the changed router files
    (`APIRouter(prefix=...)` + decorator path, cut before the first `{param}`, at least 2 segments), then each
    integration test file that names one (no word character or `-` right after it). With `--integration` these files
    run on a throwaway UTC Postgres set up like the pre-push's (or on `CIS_TEST_DB_PORT`; 5432 is refused). Without
    the flag the suite WARNs and names them. The CIS lane already passes `--integration` for the stamp.
  - `layout-fixtures` (Booking, `frontend/` changed): every `bkGet(...)` path added in the diff. Its static part (text
    before `${`, without the query) must appear as a quoted string in `frontend/e2e/layout/fixtures.ts`; if not, the
    suite FAILs and names the path. CIS has no layout-mock fixture file today, so it has no entry.
- **The check line stays one line:** `<suite> <status> (<short reason>)` per suite that ran, worst status first. The raw
  output of every command goes to `ci-parity.log`.

## Changed

- `tools/workflows/lane_parity.py` (new), `tools/workflows/lane_parity.json` (new).
- `tools/workflows/lane_checks.py`: adds `ci-parity` to `CHECKS` and `HEAVY`, documents it in the module docstring,
  and updates the `--integration` help.
- `tools/workflows/test_lane_checks.py`: the full-run test expects the new SKIP line. New `ParityTest` (11 tests) uses
  fake repos, a fake `node` on PATH, a fake venv Python and a temporary config.
- `tools/workflows/README.md`, `skill/aa-session/references/parallel-lanes.md`: the new check.
- `skill/aa-lessons/guards.md`: five S315 lessons moved here, each pointing to this guard.

## Tradeoffs

- **Run time.** Live probe on 18/12: a CIS frontend + router change ran 4 node commands (about 30 s; the eslint kit
  RuleTester takes 25 s), 13 frontend-reader files (193 tests, 17 s) and 1 route integration file (7 tests on a
  throwaway Postgres): 36 s in total. Without `narrow` the frontend readers were 43 files and 8,322 tests in 162 s,
  which is why `narrow` exists. The Booking scanners (10 files) plus the fixture check took 11 s.
- **Route matching is textual.** A test that builds the path from pieces (`"/admin/" + name`) is not found. A change
  outside a router file (a model module) does not start the suite. The router file is the place where the S315 miss
  happened (a helper in `admin_session.py`).
- **Caps live in the JSON** (`max_files` 12, like the pre-push's integration cap), not in an admin settings store. This
  is a developer tool with no settings mechanism. Above the cap, the files that name the longest route run first and
  the line is WARN.
- The Booking `layout-fixtures` check only reads `bkGet` calls. Writes (`bkSend`) do not run when a page loads, so the
  layout-mock spec does not see them.

## Should know

- Adding a repo or a suite means one JSON entry. `load_config` refuses an unknown `kind`, and a test loads the
  committed file and checks that every repo key is a known repo.
- `node-workflow-tests` reads the workflow on the lane's own branch, so a lane that adds a `node --test` line runs it.
- No note needed for app repos: this lane changes only the root repo.
