# AA-1428 — tour sync hook (lane l8, root repo)

Session S314 (16/12/2026), orchestrated Claude Code. The tech lead asked for a rule an agent cannot forget: a change of
tour data spreads to every app and agency, and each time the agent reported "published" without checking what is derived
from the tours. The CIS side (check API, wave close gate, nightly job, Today row) is another lane.

## Decisions

- **The hook marks, a separate tool clears.** `tour_change_guard.py` writes `pending.json`; only `check.py record` writes
  `last-check.json`. A change is owed while no PASS is newer than it. The time of a PASS is the oldest output behind it.
- **What counts as a change is a table** (`tour_change_patterns.py`): staff routes with their method, SQL writes and service
  calls in exec scripts, words in script names, write switches. Each row carries an example that a test runs, marked and
  dry. `GENERATE=1` of the copy repair is not a change: it writes proposals, no tour.
- **Scripts are read, not guessed from their name.** `node wave.cjs regen --run` says nothing by itself, so the hook reads
  the file, through `bash x.sh`, variables, `"$@"` and scripts that start scripts (3 levels). Lexer: `shell_guard_core.py`.
- **A failed command marks too** (`PostToolUseFailure`): a repair that stops at tour 30 of 40 changed 30 tours.
- **`plan.json` binds the outputs to one plan.** A repair can run in the background, so its mark is older than its last
  write. `plan` refuses while such a process lives on this machine, and `record` refuses outputs older than the plan.
- **An output is found by the hash in its file name** (`tools/db` names the script by a hash of the SQL), so a result of an
  edited or different query cannot be taken by mistake.
- **Queue probe for all services in one query** on `shared.job`: the chain starts in CIS. Booking and CRM follow with their
  own delay, so their checks carry a grace period in the SQL.
- **Held from Done: only issues the change names** (the paths of the command and its scripts, the first number in the head
  of a script, `check.py issue`). The next numbers in a head are cited work and `aa365` is an AWS profile, so neither
  counts. A change that names none holds no issue; the mark line says so. A wrong match: `check.py issue AA-<n> --remove
  --why`, kept in the record; a repeat of the command does not add it again.
- **A script calls a route when it holds the route in a string and the method anywhere** (review round 1). The first version
  wanted both on one line, so the layout of prettier or ruff, a path in a constant and a helper with its own default method
  were missed. Constants are put in where they are used first; a string that only a GET call uses does not count.
- **A route with a dry run is judged by its own request** (review round 2). Each such route carries the body field and the
  default its request model has in AA-CIS-App: `dry_run` (default on or off), `apply`, or `mode` for place relocate and
  dedupe, where `hide` only reports until `confirm: true`. The value is read from the body of that call: typed in it, held in
  a name, a shell variable, a heredoc or a file. A dry call never excuses another call of the same script, and a field of
  the same name on a route that has none is ignored, because the server ignores it too. A value that cannot be read marks.
- **A mode that writes without the switch of its neighbour marks** (`load.cjs decide <id>` next to `load.cjs fill ... apply`).
  Only the branch of that mode word is read, with the functions it calls. It stays unmarked when the switch is used in the
  branch, in such a function, or in a guard before it. A script that knows only `--dry-run` writes without it.
- **The route table was checked against every POST, PUT, PATCH and DELETE of `api/routers` under `/admin`** (16/12/2026). Added:
  place validity fix, merge undo, dedupe approval and shape edits, photo import and the sync schedule, facts and creation of
  hand-made tours, re-validation, DataForSEO prefetch, segment research, the fan-out re-check, supplier links and reference
  prices (Booking reads both). Left out, because they change no tour that others see: drafts before their publish, reject or
  dismiss in the review queue, labels and signals, photo sources and the 960 px renditions, trip pages, AA content.
- **Only the mode word says that a helper closes a wave**: `close`, or a variable the hook cannot read. An unreadable wave or
  tour id passes, so a wave can be watched in a loop. A close by SQL in an exec script (`MODE=close`) counts too.
- **An exec script that enqueues a tour job is a change**, by the job kinds of `queue.sql` (a test keeps the two lists equal),
  and so is a staff route called on localhost inside a CIS container.
- **Nothing owed is ever dropped.** No cap on changes or issues; an entry leaves the file only when a check passed after it.
- **Stop reminder inside `stop_dispatch.py`** (one Stop hook per event, tested), in every `AA_SYNC_HOOKS` mode.
- **The state stores names only** (program, script file, switch): no raw command, tour id or key.
- **Limits are constants of a developer tool** (wait 7 days, 1 hour in the Booking check), not product
  settings: no app settings table governs a root tool. Same precedent as `tools/db` and the memory floors of the shell guard.

## Changed

- New `.claude/hooks/tour_change_guard.py`, `tour_change_patterns.py`, `tour-change-guard.sh`, `test_tour_change_guard.py`;
  `tour_change_code.py` (reads the switch of a request and the branch of a mode); new `tools/tour-sync/` (`check.py`,
  `tour_state.py`, `queue.sql`, three checks, tests, README).
- `.claude/settings.json`: PreToolUse on Bash, the edit tools and `save_issue`; PostToolUse and PostToolUseFailure on Bash.
- `stop_dispatch.py`; Docs lint path and step; steering, skills `aa-wave-rerun` and `aa-ship`, `docs/agents.md`.

## Tradeoffs

- Replayed over 29,689 past Bash commands (33 transcripts): 71 marks from 24 commands. 23 are real writes of
  tours, places or photos (some on one test tour or on three synthetic photos). One is not: a live proof that updates a version inside a
  transaction it rolls back; such a script costs one sync check. A first run also marked an inline Python program that
  only wrote a helper file: fixed, with a test. No past command wrote a state file or closed a wave, so those two rules
  are proven by tests only. Scripts deleted since then could not be read, so the replay shows few false marks, not how
  many changes it would have missed.
- Replayed again after review round 2 over the Bash commands of the last days (13,246 that run a program): no mark was lost.
  One is new and right, the S313 `decide` call that replaced raw tours and that the first version missed; two were a read
  that looked like the creation of a tour, fixed with a test.
- Cost: about 50 ms per Bash call, up to 0.6 s for a call that holds or names very large scripts.
- A script that holds a tour route and a POST to something else in one file, with no switch and no reading word, is marked
  although it may only read: one sync check too many. The replay found no such case.
- Static reading. Not seen: a click in a browser, a job retried by its id (the call does not name its kind), a route that
  only an imported module names, a command built at run time,
  `eval`, `npx` and other launchers the shell lexer does not know, an exec run that goes on in the container after this
  side gave up. An agent that fakes an output file, or removes a right issue with an invented reason, can pass: the hook
  helps an agent that forgets, it does not stop one that cheats. The CIS wave close gate is the exact one.
- A driver script that rewrites and closes in one run is only stopped when a change was already owed at its start. The wave
  skill now keeps the close out of the driver.

## Should know

- A PASS is only as good as `checks/`. Three checks ship here; `plan` and `record` list the data no check names yet.
- Changes made before this hook is live are not recorded: run `plan` and `record` once for the S314 repair and rewrites.
- A check that fails for an old reason keeps the change owed until the data are repaired or the tech lead waives it.
- Hooks load from the main checkout: pull it after the merge and start a new session (or reopen `/hooks`).
- The three queries were run on a throwaway local Postgres with one good and one bad row each (count 1 each).
