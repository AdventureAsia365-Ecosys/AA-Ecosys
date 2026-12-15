# AA-1425 slice C: guards for lessons a machine can catch, root tools and CI (implementation notes)

Session S313 (15/12/2026), lane g2-root-tools-ci, Claude Code. Repo: AA-Ecosys root only. Input: 41 lessons of
`skill/aa-lessons/lessons.md` with a guard spec each. The hooks (`.claude/hooks`), `lane.js` and the lessons file
belong to other lanes.

## Decisions

- **A guard sits where the mistake happens, as a refusal with the fix and an override variable.** Overrides are
  environment variables or flags of orchestrator tools, named in the message; none of them is an app setting (the root
  tools have no settings page, as noted in AA-1270 and AA-1420).
- **ECS exec** (lessons 51, 143, 196, 205, 222, 254, 303): the script lint lives in `ecsx_local.py` and runs for both
  modes. The settings rule needs an import of `shared.settings`, so a dict named `settings` does not match. An empty
  `rc=0` result exits 5 and is never rerun by the tool, because a script may write.
- **Ship tools**: an expand file stops at once (292) only behind a lower file that a person must apply: destructive, a
  contract file with a DELETE, or a number below the owner's highest registered key. Any other pending lower file is
  applied by Migration Apply in its turn (contract files too on Dev, root ADR 0017a), so the tool logs which keys it
  waits for and waits as before. The message says to land the lower file first, never to bypass the order. When the
  readiness body or a lower file cannot be read it warns and waits. The Migration Sync rerun (147) happens
  once, only on GitHub's transient ruleset timeout. The root-branch check (46) is for the root repo only: app branches
  go through the merge queue.
- **Lost runner (245)**: "requeue" needs evidence that the pytest job was cut off: the runner's shutdown message, or
  progress lines with no result line after them, no step that ended by itself and nobody who canceled the job. A
  coverage or lint gate that fails after pytest passed stays a plain RED. GitHub names a job time limit and a superseded
  run only in the check-run annotations, so those are read first: a time limit is a real RED, a superseded run is
  SUPERSEDED (exit 3: no verdict, never green).
- **Job logs** have one reader, `ship_common.job_log`: gh 2.103 answers nothing for a log with terminal codes unless
  `--allow-escape-sequences` is passed, which had silently disabled every check that reads a log.
- **Waiting for Migration Apply**: the wait reads the newest run's own stop list (`MANUAL: kind:owner/file`) and exits 4
  on a stop that needs a person. `not-copied` and `no-evidence` pass by themselves, so they are waited for. A wait that
  outlasts the limit behind lower files exits 7 (resumable), not 1.
- **Pool size (196)** is a warning: about 20 committed CIS scripts run their own queries on a pool of 1 to 4.
- **The App JWT** goes to curl on stdin, because arguments are readable in `ps`.
- **The App token (261)** is enforced by configuration, not by a refusal: the wrapper passes an empty
  `credential.helper` and then the gh helper to every git process. A refusal would have blocked every push on a machine
  with an old credentials file; this makes the wrong token impossible.
- **Drive links (64)** are refused by `lean_guard.py` on links the base version does not hold, not by a rule in
  `.gitleaks.toml`: that config also drives the nightly full-history scan, which would turn red on the links already in
  history. The Linear export masks them.
- **Provider keys (174) and a push during a rebase (183)** are in `lean_guard.py` too, the one guard every repo runs at
  push time and in CI.
- **Header trust (136)**: the admin secret alone still opens the machine routes, so only the staff headers
  `x-admin-role` / `x-admin-user-id` are flagged, also inside code fences.
- **Weekdays (71)** read added lines only. Vietnamese names must be capitalised ("thứ hai" also means "the second"),
  "Thu" is not read (a person's name here), and a single-digit `4/4` is a ratio.
- **UAT**: one launcher (`lib/launch.cjs`) instead of a flag at 12 sites; the CRM run state lives in the main checkout.

## Changed

- `tools/ecs/`, `tools/github/` (PR opener, copy and apply, wave, App wrapper, `ci_watch.py`, `start_red.py`,
  `ci_hygiene.py`, `post_agent_review.py`), `tools/repo/lean_guard.py`, `tools/docs/` (`check_weekdays.py` new,
  `check_docs_text.py`, `docslib.py`), `tools/linear/` (`plan_sync.py`, `linear_export.py`), `tools/session/snapshot.py`
  (section `host`), `tools/ops/`, `tools/llm/`, `tools/uat/`, `tools/jira/check_comment_html.py` (new).
- `.github/workflows/docs-lint.yml`: steps for the weekday check, the UAT node tests, the TTS memory guard and the Jira
  tools tests. `scripts/pre-push.sh`: the weekday check.
- Two runbooks with refused header-trust commands now use a staff token.

## Tradeoffs

- The repo secrets list (275) needs a login that may list secrets. The agent's read-only token cannot, so the row says
  "not readable" until it runs with one.
- The rollback check (240) adds two read calls to every run of the rollback tool, the dry run included.
- `start_red.py` reads only workflows added in the last 30 days for "never ran", one call each.

## Should know

- The agent token cannot read the Infra variable `DB_AUTO_APPLY_CONTRACT` (403). While it is 'false', an expand file
  behind a contract file stops the wait once a Migration Apply run has listed that file as `contract`.
- `commit:`, `main:` and PR targets of `ci_watch.py` still count a canceled latest run as red, like the ship gate
  (`classify_runs`); only a `run:` target reads the annotations.
- Not wired here: the Jira check (217) needs a PreToolUse entry in `.claude/settings.json` (matcher
  `mcp__claude_ai_Atlassian__addOrEditJiraIssueComment`, command `python3 tools/jira/check_comment_html.py`).
- `lean_guard.py` and its test are vendored byte-identical into the six child repos: copy both there for the same rules.
- The stale rows the tracker check (201) reports today are real: one waiting row and four `needs` lines name closed
  issues.
