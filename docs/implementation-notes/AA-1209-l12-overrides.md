# AA-1209 lane l12 PR-A — override switches: scope and identity (S310 hook test M2 + F05)

Session S310 (10/12/2026), lane l12-guard-medium, Claude Code. Report: `docs/audits/2026-12-10-S310-hooks-test/README.md`
section 3 (M2) and the fail-open probe F05 of `.tmp-session/S310/hooks-test/tmp/run_failopen.py`.

## Decisions

- **A switch counts only as the prefix of the ONE simple command it covers** (`aa_shell_guard._prefixed`). The old
  check only looked at the start of the line, so `AA_RAM_OVERRIDE=1 true; cd <lane> && pytest -n 8 tests/unit` and
  `AA_ECSX_BYPASS=1 true; aws ecs execute-command ...` passed. Now the rest of the line may only be a `cd`/`pushd`
  before the command (joined by `&&`, `;` or a newline) and read-only pipe sinks after it (`tail`, `head`, `tee`,
  `grep`, `wc`, `sort`, `uniq`, `cut`, `cat`, `less`). A bare `AA_X=1;`, `env AA_X=1 ...`, `export`, a second
  command, a subshell, a group or a loop: the switch does not count. `bash -c '...'` after the prefix still counts
  (the body inherits the variable, so it is the command the switch was set for).
- **New rule OVR-1** refuses, for anyone, exporting a switch (`export`, `declare -x`, `typeset -x`, `readonly -x`,
  also quoted `export "AA_X=1"`) and writing one into a shell start-up file (`>>` / `tee` into `~/.zshrc`,
  `.bashrc`, `.profile`, ...). This is what makes "never through export" true for `AA_SKIP_GITLEAKS`, which is read
  by `scripts/pre-push.sh` and `ship_open_prs.py`, not by this hook.
- **A subagent's switch never counts** in `aa_shell_guard` (defence in depth) and `subagent-guardrails.d/50-aa.txt`
  refuses any subagent command that sets one: `AA_<switch>=` anywhere (prefix, `env`, `X=1 true; ...`, text written
  to a file) and `export|declare|typeset|readonly|local [...] AA_<switch>` without `=`.
- **AA_ECSX_BYPASS asks a human.** The docstring said "tech lead only", but the orchestrator could set it alone. When
  only the bypass let an ECS-1 hit through, `check()` returns `Refusal(..., ask=True)` and `main()` prints
  `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "ask", ...}}` with exit 0, so Claude
  Code asks before the command runs. Any other refusal in the same line still wins (exit 2).
- **Every guard-hits.log line names its caller**: `agent_id` (empty for the main session) and `session_id` from the
  hook input (`aa_shell_guard.IDENTITY`, set in `main()`). The override lines ("RAM-1 override", "ECS-1 override",
  "UAT-1 override") and the new "ECS-1 ask" line carry them too.
- **F05: an `agent_id` key makes a subagent, even an empty or blank one.** Only a missing key or `null` is the main
  session (`aa_shell_guard.is_subagent`, and the python of `subagent-guardrails.sh` / `subagent-mcp-guardrails.sh`
  now prints `sub` / `-` instead of the id, so a blank id can no longer shift the `read` fields). `null` stays the
  main session on purpose: if Claude Code ever sent `"agent_id": null` for the main session, treating it as a
  subagent would lock the orchestrator out of push and merge.
- **Review fixes (lane l12b, independent adversarial review of S310):**
  - A1: the OVR-1 export check reads the skeleton only, so prose (`git commit -m "never export AA_RAM_OVERRIDE=1"`)
    and a heredoc doc body pass. The raw text is read only when the exporting command's own argument is quoted
    (`export "AA_SKIP_GITLEAKS=1"` reads `export ""` in the skeleton) and for start-up file writes (`_RC_FILE`).
  - A3: the accepted false positive of the 50-aa.txt rule (any subagent command holding `AA_<switch>=` text) is now
    written in that file's header and pinned by a test.
  - A2 (open, for the tech lead's weekly decision page): does `permissionDecision: "ask"` reach a human under auto
    mode, or does the auto classifier answer it? If it does not reach a human, the ECS-1 bypass is no stronger than
    before for the orchestrator.

## Changed

- `.claude/hooks/aa_shell_guard.py`: `_prefixed` (scoped), `_override`, `is_subagent`, `IDENTITY` + `_log` fields,
  OVR-1 (`_rule_override_scope`, `FIX["OVR-1"]`, `RULE_IDS`), `Refusal.ask`, `check(..., subagent=)`, `main()` ask
  output; module docstring (OVR-1 and the override paragraph, ECS-1 text).
- `.claude/hooks/subagent-guardrails.sh`, `.claude/hooks/subagent-mcp-guardrails.sh`: identity line (kit sources,
  generic comment only).
- `.claude/hooks/subagent-guardrails.d/50-aa.txt`: two override rules.
- Tests: new `.claude/hooks/test_override_scope.py` (every M2 / F05 repro, through the real wrappers where the
  report used them); `test_aa_shell_guard.py` EcsExecTest now expects the ask decision for the bypass.

## Tradeoffs

- Scoping is strict: `AA_RAM_OVERRIDE=1 pytest ...; echo done` no longer counts. The fix text says to prefix the one
  command; strict beats a switch that silently covers a second heavy step.
- The 50-aa rule refuses a subagent that only mentions `AA_SKIP_GITLEAKS=1` in an argument (for example `grep
  'AA_SKIP_GITLEAKS=1' file`). Same tradeoff as the ship tool names: lanes edit such text with Read/Edit.

## Should know

- Run: `python3 .claude/hooks/test_override_scope.py` and `python3 .claude/hooks/test_aa_shell_guard.py`.
- Other S310 medium fixes ship as separate PRs (subagent regex, shell guard gaps). Merge order: this PR (A), then the
  subagent regex PR (B), then the shell guard PR (C), which is built on top of A and B.
