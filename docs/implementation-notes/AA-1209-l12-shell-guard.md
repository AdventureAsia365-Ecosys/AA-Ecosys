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
- **SHIP-1(d) false positive**: a Python script merges when it starts processes (`subprocess`, `os.system`,
  `os.popen`, `os.exec*`, `os.spawn*`, `pexpect`, `asyncio.create_subprocess_*`, `pty.spawn`, `sh.<cmd>(`, `plumbum`)
  AND holds the merge text (the shell-script `MERGE_IN_SCRIPT` pattern, or the three argv words `"gh"` (any path),
  `"pr"`, `"merge"` anywhere), or when it imports a ship tool or calls the GraphQL / REST merge. A docs editor that
  starts no process and whose replacement text says "never run gh pr merge by hand" passes. Shell scripts keep the plain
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

- **Review fixes (lane l12b, independent adversarial review of S310), each with a test that failed before:**
  - C1: the l12 "a command string that starts with the merge" test (`PY_MERGE_STR`) missed `os.system("cd /x && gh
    pr merge 12")`, `GH_TOKEN=x gh pr merge`, `subprocess.run("set -e; gh pr merge 12", shell=True)` (also inside
    `python3 -c`), `["/usr/bin/gh", "pr", "merge"]` and `["gh", "pr"] + ["merge"]`. Replaced by the spawn + merge-text
    rule above; `PY_MERGE_ARGV` and `PY_MERGE_STR` are gone.
  - C6: `PY_MERGE_STR` was quadratic on a long literal with slashes (a 1 MB base64 literal took 92 s here; the hook
    fails open on its timeout). Every pattern of the new rule is linear: the test checks 1 MB in under 0.5 s.
  - C2: RAM-1 treated any option starting with `--co` as "collect only", so `pytest -n 8 --color=yes`, `--cov=app`
    and `--continue-on-collection-errors` passed in a lane. Only `--co` or a prefix of `--collect-only` of 5+
    characters counts now (`_collect_only`).
  - C3: KIT-1 tested the raw word for `_kit/core/`; the target is now resolved against the directory `cd` moved to
    (`normpath(join(base, expanduser(path)))`) first, so `cd <copy>/_kit/core && sed -i ... Badge.tsx`, `>>`, `cp`,
    `core/<file>` from `_kit` and a `/./` or `//` segment are refused.
  - C4: `python3 < <script>` (and `bash < <script>`, `sh <<script>`) runs the script again as on master
    (`_stdin_script`); `-c`, `-m` and `-n` before the redirect run no script. Also from the reviewer's table:
    `cat <script> | bash` / `| python3 -` and `uv run [python] <script>`.
  - C5: the word after `-var`, `-var-file`, `-target`, `-replace`, `-state`, `-state-out`, `-backup`, `-lock-timeout`,
    `-parallelism` is a value, not a plan file; only the last positional after the subcommand is a plan file
    (`_tf_positionals`), so `terraform apply -var image_tag=$TAG` from the main Infra checkout passes.
  - Second review round: `test_aa_shell_guard_gaps.py` runs `git init` in a temporary repo, so it now drops all 15
    repo-local git variables (`git rev-parse --local-env-vars`), as `test_aa_shell_guard.py` does; with 8 it failed
    `tools/github/test_git_env_isolation.py` (S272: run from a pre-push hook it could act on the real repo).
  - Left open (reviewer cases that stay allowed): `git -C <copy> checkout -- .` (restores the committed copy),
    `find <copy> -exec sed -i ...`, a `python3 - <<EOF` heredoc that writes a copy or merges (heredoc bodies of
    Python are not read), and `pytest ... -V` (that is `--version` and runs nothing, so it passes on purpose).

## Changed

- `.claude/hooks/shell_guard_core.py` (kit source, generic): `_PLAIN_WORD` + `scan`, `program`, `worktree_check`,
  `tf_check` (+ `TF_VALUE_OPTS`, `_tf_positionals`), `LANE_SUITES`, `INFO_ONLY`, `_pytest_addopts`, `_suite_runner`,
  `_collect_only`, `lane_pytest_check`, `heavy_command`, docstring.
- `.claude/hooks/aa_shell_guard.py`: `_script_words` (+ `_stdin_script`, `uv run`), `_hand_written`, `_scripts_run`
  (+ `_CAT_PIPE`), `script_merges` (+ `PY_SPAWN`, `PY_GH_WORD`, `PY_PR_WORD`, `PY_MERGE_WORD`, `PY_MERGE_IMPORT`),
  `python_c_bodies`, `_rule_ship_command` / `_rule_ecs_exec` (python -c), `_is_ship_merge` (dotted -m), KIT-1
  (`kit_check`, `_write_targets`, `_holds_vendored_core`, `FIX["KIT-1"]`, `RULE_IDS`), the one `script_merges` call in
  `check()`, docstring (SHIP-1 d, RAM-1, KIT-1).
- Tests: new `test_aa_shell_guard_gaps.py` (M4, M7, SHIP1D, M11 through the module and the wrapper; the review
  fixes in `ReviewFixesTest` and `KitWriteTest.test_resolved_path_after_cd_is_refused`); new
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
- Merge order: override scope PR (A), subagent regex PR (B), then this PR (C). This branch is built on A and B (their
  commits are below this one), so after A and B squash-merge, `ship_wave.py` merges master into it before the gate.
- A Python helper that starts a process AND only carries the merge text (`subprocess.run(["git", "log"])` next to the
  string "never gh pr merge") is refused: the spawn + text rule cannot tell them apart. Keep such text out of
  scripts that run commands (the live guard of this session refused such a docs-edit helper too).
