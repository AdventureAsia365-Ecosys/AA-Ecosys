# AA-1425 slice F: migration numbers at ship, job table right before a backend merge

Lane l16 of S313 (was AA-1423). Root repo only: `tools/github/mig_number.py` (new), `tools/github/ship_wave.py`,
their tests, and the `aa-ship` skill.

## Decisions

- **The number is the app preflight's number.** Every app's Migration preflight requires a new file to be the owner
  `main` max + 1 (then + 2, ...) at merge time, so the ship-time number is `max(main, Infra copies on main and in open
  copy PRs, files of the wave's earlier PRs of the same owner) + 1`. Other open PRs are not skipped: skipping them
  would leave a gap the preflight refuses. An open PR outside the wave that adds the same number is printed as a note
  ("whichever ships first keeps it"); it is renumbered when it ships, because its number is then taken on main.
- **ship_wave refuses rather than guesses.** A placeholder, a number taken on main or a number that is not the next
  one refuses the whole wave before anything is gated (exit 4), with the exact fix (mig_number command, the new
  `>apply:` key, the `--map` command of each code PR waiting on it). `--renumber` does the same steps inside the tool
  (renumber commit in the PR's clean lane worktree or a temporary one, push as the App with the repo's pre-push hook,
  no force) and then moves the wave's `>apply:` / `@after=` keys. A declared `>apply:` key that is neither the file's
  current number nor its ship-time number is a typo in the wave command (exit 2).
- **Placeholders.** `NEXT_<owner>[<n>]_<slug>.sql` (owner spellings cis, bk/booking, crm, tp/tripplanner); inside the
  branch's files the token stands for the bare number. Not matched by the app preflight's `NNN_name.sql` pattern, so
  a placeholder PR never reaches merge without the renumber.
- **Only known reference forms move in code, the migration file included (review fix, S313).** A migration often
  holds a literal equal to its own number (`varchar(100)`, `BETWEEN 0 AND 100`, `INTERVAL '120 seconds'`, a UUID
  ending in ...542), and `--renumber` pushes the commit with no human reading it, so an "every number token" rule in
  the migration file could change a CHECK bound, a column width or a seed id on the shared Dev RDS. Known forms: own
  stem `542_slug`, `m542_`, `M542`, `test_542_`, `migration 542` / `CIS 542` / `cis/542` / `migration:542`,
  `AA-1413 (542)`, the schema_versions row (`INSERT INTO shared.schema_versions ... VALUES ('542'`,
  `version = '542'`), `REQUIRED_CIS_SCHEMA = 542`, the prefixed key (`bk-098`) and `booking/098`; a bare quoted
  `'542'` only in notes (.md) and test files. Comments of the migration file and of tests named by the number (SQL
  `--`, Python `#`) are prose: every number token there moves (not inside a word or number, not after `.`, `#` or an
  id prefix such as `AA-`, `PR-`, `bk-`). Checked against real CIS 540/541, Booking bk-097 and CRM crm-106 files and
  the CIS 540 integration test: every reference moved, nothing else changed, nothing left over.
- **Left-over numbers are listed; the unattended run refuses.** A bare old number left in the code of the migration
  file or a numbered test (or a quoted one in another code file) is printed as "old number left unchanged" with its
  line. `--strict` refuses (exit 4) before anything moves; the wave tool's `--renumber` always passes it, so it pushes
  nothing and the PR is renumbered by hand. Every changed line of the migration file is printed into the wave log.
- **One pass.** Every rule's matches are collected on the original text first (earlier rules win an overlap), then
  applied, so 544 -> 545 and 545 -> 546 never chain, and a placeholder's new number is never moved again by a number
  rule (the earlier sequential passes could chain 543 -> 542 after `NEXT_cis` -> 543). `compiled_defaults.json` is regenerated with the app's own generator (CIS
  `scripts/settings/gen_compiled_defaults.py`, Partner `api/scripts/gen_settings_defaults.py`), never edited by text.
- **Job table read right before the merge, the way the session snapshot reads it.** There is no public job endpoint
  and the CI deploy gate blocks only deploy-blocking kinds (photo_sync is not one). The tool runs the fixed repo
  script `tools/session/job_tables.py` (kind and status counts only) through ECS exec in the app's api container, after
  the PR's gate and right before its merge (two-phase: gate with `check_only`, read, then `merge_one` gates again in
  seconds and merges). Running job or open wave = busy; queued rows are shown but do not block (scheduled rows sit
  queued for days). Busy waits (`--job-wait`, default 3 x 5 min) then holds (exit 7, resumable); unreadable refuses
  (exit 4, fail closed like the ECS exec guard); `--override-jobs REASON` merges, logged in ship-overrides.jsonl.
- **ECS exec runs of this session.** ecsx keeps `.tmp-session/ecsx/<UTC start>-<pid>-<script>.out`; the run id
  carries the start time, so runs started after the wave began are WARN lines before each backend merge and in the
  SUMMARY; the preflight warns about runs of the last hour. The probe's own runs go to `.tmp-session/ship-wave-jobs/`
  (ECSX_OUT_DIR) so they are not counted. A job started from the UI or API is not visible: skill rule.

## Changed

- `tools/github/mig_number.py` (new): owners, plan, sources (git, GitHub contents API, open PR files, Infra copies),
  rewrite, one-commit apply, `--map` for code PRs, `--reserve` for the wave, `--offline`.
- `tools/github/ship_wave.py`: migration number check (+ `--renumber`), job table re-read before backend merges
  (`--job-wait`, `--override-jobs`), ECS exec run warnings, RESUME line also for job holds, generic `record_override`.
- Review fix: `mig_number.py` known-forms rewrite, comment spans, left-over list and `--strict`; the wave tool
  passes `--strict` to its renumber; tests for literals (`varchar(N)`, `BETWEEN 0 AND N`, `INTERVAL`, UUID), strict
  refusal on git, and a refused unattended renumber that pushes nothing.
- `tools/github/test_mig_number.py` (new), `tools/github/test_ship_wave.py` (migration numbers, push of a renumber on
  real git, job re-read order, waits, hold, override, exec run warnings; fake rules for the new reads in `scripted`).
- `skill/aa-ship/SKILL.md` (migration numbers at ship; no long job on an app while it ships),
  `skill/aa-ship/references/merge-trains.md` (the wave's migration number step).

## Tradeoffs

- The two-phase merge gates a backend PR twice (the second gate is seconds: checks are green, one 25 s settle).
- The re-read narrows the window but cannot close it: the merge queue run and the deploy roll still take minutes after
  the merge. The real stop is the CIS deploy gate (a running photo_sync should block or be resumable): follow-up.
- One ECS exec per backend repo per 90 s (reads are reused across PRs of the same repo); Booking and CRM use ecsx's
  local mode, which is slower.
- No admin-settings store exists for orchestrator tooling, so the waits are CLI flags (like `--wait-idle`).

## Should know

- `mig_number.py` never pushes; a lane may run it (dry run by default). `ship_wave.py` is orchestrator only.
- After a renumber, read the lines `mig_number.py` lists as left unchanged; an id derived from the number in another
  spelling (Booking's policy ids ...b980000...) is neither changed nor listed.
- The app's `migration_refs.py` CI check still refuses an added line naming the old `NNN_slug`.
- Lane C of AA-1425 plans a guard against in-script ECS exec: the job probe here runs only the fixed repo script
  `tools/session/job_tables.py` (same as `tools/session/snapshot.py --live`) and needs the same allowance.
