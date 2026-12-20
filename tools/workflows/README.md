# tools/workflows — the lane workflow and its helpers

Root tools for the parallel code lanes of skill `aa-session` (`skill/aa-session/references/parallel-lanes.md`). The
orchestrator runs them; a lane agent only reads what they produce. Tests: `node --test tools/workflows/test_lane.cjs`
and `python3 -m unittest discover -s tools/workflows -p 'test_*.py'` (offline, run by the Docs lint "Spec tools
tests" step).

| Tool | Issue | What it does |
|---|---|---|
| `lane.js` | AA-1137, AA-1420, AA-1425 | The Workflow script of one lane: Implement, Prep (real changed files), Review (one or two reviewers by risk; the reviewer model by `tier`: sonnet for XS / S / low-risk M, opus for risky paths and L), Fix, Re-review of a deletion migration, Recheck (GRD-24: `lane_checks --only prepush` on the HEAD of every worktree after the last fix commit; a FAIL gets one pre-push fix pass, still red = not ready), Record. With `args.context_pack` every stage reads only that pack. Returns a short result; the full detail goes to `.tmp-session/<session>/lane-<key>-detail.json` (`detail_file`). Header comment lists every argument. |
| `context_pack.py` | AA-1425 | One markdown file per lane: the issue with its Done-when first, the touched files, the lessons of the touched areas (`tools/lessons/for_area.py` when it exists, else a keyword grep of `skill/aa-lessons/lessons.md`) and the matching sections of each repo's CONTEXT.md and `docs/context/*.md`. Size cap 60 kB (`--max-bytes`); what is cut is named at the end. `--help` for the arguments. |
| `lane_checks.py` + `lane_parity.py` / `lane_parity.json` | AA-1425 | The end-of-lane checks in one call (pre-push, gitleaks, change guard, doc impact, catalogue, migration preflight) plus `ci-parity`: the CI suites a fast pre-push misses, chosen per repo by `lane_parity.json` and run only when the diff touches their inputs (CIS: every `node --test` line of its workflows and the unit tests that name a changed frontend path; the integration files naming a route of a changed router, on a throwaway Postgres with `--integration`; Booking: the repo-wide scanner tests and a layout-mock fixture for each new page GET path; Booking and Partner: the WHOLE integration suite after a change to the auth package or a role / capability file, a FAIL without `--integration` (GRD-24)). Test: `test_lane_checks.py`. |

Related tools of the same issue live elsewhere: `tools/github/ship_open_prs.py` opens the lane's PRs from its journal
or its detail file. The migration number at ship
(`tools/github/mig_number.py`), the ship status summary (`tools/github/ship_status.py`) and the bounded DB query
helper (`tools/db/q.sh`, orchestrator only) are other slices of AA-1425; `lane.js` names each of them only as "if it
exists".

## Context pack, short result: the orchestrator's steps

1. Save the issue: the JSON of a Linear `get_issue` call (with its comments as `"comments": [...]`) or the export
   `docs/linear-export/<project>/AA-<n>.md`, under `.tmp-session/S<nnn>/`.
2. `python3 tools/workflows/context_pack.py AA-<n> --issue-file <file> --repo <repo or worktree>... --paths <glob>...
   --out .tmp-session/S<nnn>/pack-<lane>.md`. The paths are the ones the lane will touch, relative to each repo.
3. Launch `lane.js` with `"context_pack": "<that file>"`, `"tier"` (XS, S, M or L) and `"budget"` (millions of W,
   the unit of `tools/session/measure.py`) in `args`; `.claude/hooks/lane_start_guard.py` refuses a lane without the
   tier or the budget (AA-1425 slice I).
4. Read the short result. Open `detail_file` only for a PR body, the tests run, a review finding or the trace.
5. Open the PRs: `ship_open_prs.py <wf_id>` (PR text from the journal's last full prs[]; a `detail_file` written as
   given only adds changed files) or `ship_open_prs.py <detail_file>`.
