# AA-1425 slices D + E — one-call lane checks and the lint hook (implementation notes)

Session S313 (15/12/2026), lane l15-aa1425-de-checks-lint, Claude Code. Repo: AA-Ecosys root only. The other slices
of AA-1425 (context pack, short lane results, lessons triage, migration number at ship, orchestrator code mode) are
other lanes; this lane does not touch `lane.js` or the skills.

## Decisions

- **D. `tools/workflows/lane_checks.py <worktree>...`** runs, per worktree: the fast `scripts/pre-push.sh`, gitleaks
  over `origin/<default>..HEAD`, `tools/sync/change_guard.py check`, `tools/docs/doc_impact.py check`, the catalogue
  surface check and the migration preflight. One line per check (PASS / FAIL / WARN / SKIP + a short reason), raw
  output in `.tmp-session/lane-checks/<worktree>/<check>.log`, exit 1 on any FAIL, `--json` for a machine reader.
- **WARN is a fourth status**, used only by warn-only checks that found something (doc impact OPEN pages; change guard
  findings in the root, Infra and Website, where CI does not block). It never makes the exit non-zero, so a lane does
  not "fix" a warn-only note to get green, and the orchestrator still sees it.
- **Repo from the origin URL**, falling back to the main checkout's folder name; base `origin/master` for the root,
  `origin/main` elsewhere. The script never fetches (a lane fetches when it creates its worktree; a hidden fetch would
  move refs under a running lane).
- **RAM-1.** Pre-push is the only heavy check: all pre-push runs of one call go through a single worker, one at a time,
  while the light checks share a pool of 4. A pre-push FAIL whose log tail names an install step (pip install,
  pip-audit, npm ci, ECONNRESET) runs once more (lesson S296 "rerun once before calling it red"); both runs stay in
  the log.
- **RAM-1 across processes (review fix).** A single worker only serialises the pre-push runs of one call, and the
  shell guard does not see `python3 tools/workflows/lane_checks.py` as heavy, so two lanes calling it at once would
  start two pre-push suites with no memory gate. Each heavy check now takes an `fcntl` lock on
  `<out-dir>/.heavy.lock` (default `<workspace>/.tmp-session/lane-checks/`, shared by every worktree of the
  workspace), waiting at most the pre-push timeout; then it applies the shell guard's own RAM-1 rule, imported from
  `.claude/hooks/shell_guard_core.py` (its `mem_available_mib`, `processes`, `MEM_FLOOR_MIB`, `MEM_BUSY_MIB`,
  `MAX_HEAVY_PROCS`; no second copy of the numbers). A refusal is a FAIL naming MemAvailable and the heavy pids;
  `GUARD_RAM_OVERRIDE=1` overrides and is logged in `guard-hits.log` like the hook's. The lock holder writes its pid
  into the lock file, so a timed-out waiter names it. No guard module = no memory gate (the lock still holds).
- **Required doc entries (review fix).** The doc impact call passes `--required`. An open entry marked `required`
  (AA-1282, route control) is a FAIL in the root, where `docs-lint.yml` "Required doc pages" blocks, and a WARN in an
  app, where the Docs impact job fails unless the PR body has a `Docs-impact: <root PR link>` line (lane_checks cannot
  see the PR body). The JSON list is decoded from its first line (`raw_decode`), not sliced to the last `]`, since
  the `::error` lines after it can hold brackets.
- **gitleaks** comes from `tools/github/gitleaks_resolve.py` (the pre-push and PR opener resolver: AA_GITLEAKS, the
  checked `.tmp-session/gitleaks-8301/gitleaks`, the mise install of the pin, PATH). No working binary = FAIL, as CI
  runs it anyway. The same binary goes to the pre-push scripts as `AA_GITLEAKS`.
- **Catalogue once per call, never from a stale working tree.** The surface tool reads every app. Each app worktree of
  the call is linked in; every other app is read from its `origin/main` with `git archive` of only the paths the tool
  reads. The first version linked the main checkouts and showed false drift on this machine (three main checkouts were
  behind origin/main, "gone" settings and routes).
- **Migration preflight** runs only when the branch changes the migrations folder or the readiness file, read from the
  repo's own `ci.yml` migration-preflight job env (OWNER / MIG_DIR / READINESS_FILE; a table fallback). It passes the
  merge base as `--base`, and the workspace's AA-CIS-Infra checkout as `--infra-tools` / `--infra-copies`. No
  `--ready-url` (no network call from a lane).
- **Child environment.** Every check runs with `AWS_PROFILE` removed, the AWS config and credentials files set to
  `/dev/null`, instance metadata off, git's repo-local variables removed (S272), and `MISE_SHELLCHECK_VERSION=0.10.0`
  when unset (the Infra pre-push needs it, lesson S296).
- **E. Lint in report mode inside the post-edit hook** (`post_edit_format.py`, new `run_lint`, logged as hook
  `post_edit_lint`). It picks the linter the repo's CI / pre-push text runs: `ruff check` (Booking, Partner: a ruff
  config plus "ruff check" in CI), else `flake8` (AA-CIS-App), and `eslint` for JS/TS with an eslint config and a local
  `node_modules/.bin/eslint` inside the checkout. Python goes in on stdin (`--no-fix --no-cache` for ruff), eslint
  reads the path and is never given `--fix`, so the hook never writes for the lint. At most 5 findings in the note,
  `... and N more` after; a clean file says nothing. Same file rules as the formatter (AA checkouts only, no kit core,
  no vendored / build folders). `AA_LINT_HOOK=off` turns only the lint off; `AA_FORMAT_HOOK=off` now turns only the
  format off.
- **A venv binary that cannot start is passed over.** The CIS main checkout's `.venv/bin/flake8` has a shebang to a
  folder that moved; the linter tries the next candidate (PATH) instead of failing.

## Changed

- `tools/workflows/lane_checks.py` (new), `tools/workflows/test_lane_checks.py` (new, 20 tests: fake repos with a bare
  origin, stub pre-push / preflight / tools, a fake gitleaks, a fake /proc for RAM-1, a second process holding the
  heavy lock).
- `.claude/hooks/post_edit_format.py`: lint step (`Linter`, `pick_linter`, `run_linter`, `parse_findings`,
  `run_lint`), `main` runs format then lint and prints one combined note; `post-edit-format.sh` header.
- `.claude/hooks/test_post_edit_format.py`: 16 new lint tests (seeded error reported, clean file lint-clean, no
  linter, CI gating, fallback, budget, skips, eslint, flake8, switches) and two old tests read the log by hook name.

## Tradeoffs

- The lint runs inside the hook's 10 s budget (`.claude/settings.json`). It gets the time the format step left, at most
  6 s; under 1 s left it logs `lint-no-time`. eslint on a CIS page took ~1–2.5 s on this machine (S313).
- flake8 lints any edited `.py` of AA-CIS-App, also outside CI's `api/ services/ shared/` scope (tests, scripts):
  report only, so a finding there is advice, not a red CI.
- The RAM-1 gate refuses instead of waiting for memory: the lane re-runs later. Waiting inside the lock would hold
  every other lane's heavy check behind a machine that may stay busy for a long time.
- `lane_checks.py` is still not in the shell guard's heavy command list; its own gate covers it. Adding it there is
  left to the lane that owns `.claude/hooks/shell_guard_core.py`.
- The catalogue check reads other apps from `origin/main` as last fetched; a stale ref can still show a difference.
- The timeouts of lane_checks (pre-push 1800 s, others 300 s) and the hook's lint timeout are tool constants of
  developer tooling, not product thresholds, so they are not admin settings.

## Should know

- `test_lane_checks.py` is not yet in a CI step: the root `docs-lint.yml` "Spec tools tests" step and the root
  pre-push `lane-unit` check run only `tools/spec` and `test_lane.cjs`. Adding `python -m unittest discover -s
  tools/workflows -p 'test_*.py'` there is left to the lane that owns those files (the context-pack lane adds tests
  in the same folder). The hook tests run in CI already (`unittest discover -s .claude/hooks`).
- The pre-push of AA-CIS-App with `--integration` needs a local Postgres; the flag is opt-in.
- No test needed for the note itself.
