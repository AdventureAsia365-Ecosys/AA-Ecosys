# AA-1209 lane l12 PR-C — shell guard gaps (S310 hook test M4, M7, M8, M9, M10, M11, SHIP1D false positive)

Session S310 (10/12/2026), lane l12-guard-medium, Claude Code. Report: `docs/audits/2026-12-10-S310-hooks-test/README.md`
sections 3 (M4, M7–M11) and 4 (SHIP1D-FALSE-POSITIVE). Runners: `.tmp-session/S310/hooks-test/tmp/run_cases.py`
(cases*.json) and the KB* Bash cases of `grpC/cases_kit.json`.

## Decisions

- **M4, lexer (`shell_guard_core.scan`)**: a quoted literal that is one plain word (`[\w./@%+=:,-]+`) keeps its text,
  so `"gh" pr merge`, `'aws' ecs ...`, `git pu''sh` and `cd "apps/x"` read as written; an empty literal glued to a word
  (`pkill -f"" x`) adds nothing. A literal with a space or a shell character is still blanked, so `grep "gh pr merge"`
  and `echo 'pkill -f x'` stay mentions. A `bash -c '<one word>'` body stays blanked as before. `program()` drops a
  leading backslash (`\gh`, `\aws`, `\pkill`). `~` is not a plain-word character: a quoted `"~/x"` is not expanded by
  the shell either.
- **M10 WT-1**: the quoted path now reads through the lexer change; `~` and `~/...` are expanded (`~user` stays
  unreadable).
- **M8 TF-1** (core): `tofu` counts; `env -C <dir>` is followed; `-chdir=` goes through `_cd` (a variable or blanked
  quote is unknown); an unknown directory, a directory that does not exist, a detached HEAD or a directory that is
  not a git checkout is refused, and so is a plan file under `.tmp-session/wt/` or one given as a variable.
- **M9 RAM-1** (core): a whole-directory target stays refused next to a test file; `-n` inside `PYTEST_ADDOPTS=`
  (read from the raw text, also `export PYTEST_ADDOPTS=...`) counts; `make test` and `tox` are refused in a lane
  whatever the memory (they run a whole Python suite). `npm test` / `npm run test` / `pnpm test` / `yarn test` (without
  a path after `--`) join `heavy_command` only: the transcript replay showed frontend lanes running `npm test` (a
  light node runner) 13 times, so a lane-wide refusal would be a false positive. `pytest --version`, `-h`,
  `--collect-only` / `--co` run nothing and pass (RAM1-LANE-FP).
- **M7 script scan** (`aa_shell_guard._scripts_run`): the script word of `bash|sh|zsh [opts] <file>`,
  `source|. <file>`, `python3 [opts] <file>` or a path run directly, any extension, resolved against the directory
  `cd` moved to; hand-written means under `.tmp-session/` or `/tmp/claude-` and not in a lane worktree (as before).
  `bash -n` / `sh -n` run nothing and are skipped. `source <(...)` keeps the old path search.
- **SHIP-1(d) false positive**: a Python script merges only through an argv list (`'gh','pr','merge'` or a list item
  naming mergeq.sh / ship_merge / ship_train), a string that STARTS with the merge command (wherever it is kept, so
  `cmd = "gh pr merge " + n; os.system(cmd)` still counts), an import of a ship tool, or a GraphQL / REST merge.
  A docs editor whose replacement text says "never run gh pr merge by hand" passes. Shell scripts keep the plain
  text check (narrowing it there would weaken a block: `c="gh pr merge 1"; $c`).
- **`python3 -c` bodies** (SHIP-1 and ECS-1): the quoted body is read from the raw text and checked like a Python
  script. `print('never gh pr merge ...')` passes.
- **`python3 -m tools.github.ship_merge`** counts as a ship_merge call (two of them in one line are refused).
- **M11 KIT-1** (new, `aa_shell_guard.kit_check`, in the path walk next to WT-1): write targets of a redirection,
  `tee`, `cp|mv|install|ln|rsync` (last argument or `-t`), `sed|perl -i`, `dd of=`, `truncate`, `python3 -c` with
  `open(..., 'w')` / `write_text`, and the files a `git apply|am` / `patch` patch names. The path rule is the kit
  guard's own (`kit_core_edit_guard.check`, git origin or the `apps/AA-CIS-App/frontend/app/_kit/core/` path), so the
  CIS canonical copy passes, including its lane worktrees. A patch that cannot be read (pipe, missing file) is refused
  only in a checkout that holds a vendored copy; an unknown directory (`cd $W && git apply -`, the session-close copy)
  passes. `tools/kit/kit-sync.sh` is the sanctioned writer. Two replay-driven exemptions: a relative
  `frontend/app/_kit/core/...` path from an unknown directory (only the CIS layout has it), and a CIS path inside a
  `.tmp-session/wt/<x>/` worktree that the same command is still creating.

## Changed

- `.claude/hooks/shell_guard_core.py` (kit source, generic): `_PLAIN_WORD` + `scan`, `program`, `worktree_check`,
  `tf_check`, `LANE_SUITES`, `INFO_ONLY`, `_pytest_addopts`, `_suite_runner`, `lane_pytest_check`, `heavy_command`,
  docstring.
- `.claude/hooks/aa_shell_guard.py`: `_script_words`, `_hand_written`, `_scripts_run`, `script_merges` (+ `PY_MERGE_*`),
  `python_c_bodies`, `_rule_ship_command` / `_rule_ecs_exec` (python -c), `_is_ship_merge` (dotted -m), KIT-1
  (`kit_check`, `_write_targets`, `_holds_vendored_core`, `FIX["KIT-1"]`, `RULE_IDS`), the one `script_merges` call in
  `check()`, docstring (SHIP-1 d, RAM-1, KIT-1).
- Tests: new `test_aa_shell_guard_gaps.py` (M4, M7, SHIP1D, M11 through the module and the wrapper); new
  `HookTestGapsTest` in `test_shell_guard_core.py` (lexer, TF-1, RAM-1, WT-1).

## Tradeoffs

- TF-1 now refuses an apply from a directory that is not a git checkout. The transcript replay found one such
  legitimate use (an `apply` of a resource-free scratch module to render a template); `terraform console` or
  `output` after `plan` does that without an apply.
- KIT-1 reads static text: a target built at run time (`cp x "$DEST"`) is not seen; CI `check-kit-copy.mjs` stays the
  real gate.
- Plain one-word literals now reach every rule. The S310 case files and a replay over 34,690 past Bash commands
  show no new refusal beyond the ones listed in the PR body.

## Should know

- Run: `python3 .claude/hooks/test_aa_shell_guard_gaps.py`, `python3 .claude/hooks/test_shell_guard_core.py`,
  `python3 .claude/hooks/test_aa_shell_guard.py`; replay: `python3 .claude/hooks/replay_shell_guard.py`.
- Other PRs of this lane change other lines of `aa_shell_guard.py` (override scope, OVR-1); they were merged together
  locally without conflict and the combined suites pass.
