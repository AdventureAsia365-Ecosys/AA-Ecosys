# AA-1209 lane l10 PR 1 — guard wrappers fail closed (S310 hook test H1 + M3)

Session S310 (10/12/2026), lane l10-guard-fixes, Claude Code. The tech lead asked for the hook test and its fixes.
Report: `docs/audits/2026-12-10-S310-hooks-test/README.md` sections 3 (H1, M3) and 6 (PR 1).

## Decisions

- **The hook input goes to python on stdin, never as one argv argument.** Linux caps one argument at 128 KiB; the
  three bash wrappers (`subagent-guardrails.sh`, `subagent-mcp-guardrails.sh`, `kit-core-edit-guard.sh`) passed the
  whole JSON as `sys.argv[1]`, so a 140 KB command made python fail, the variables stayed empty and the hook let a
  subagent's push, a subagent's MCP write and an edit of a vendored kit core file through. All six PreToolUse
  wrappers now feed python with `<<<"$input"`.
- **`/usr/bin/python3` first**, `python3` on PATH only when it is missing (as `stop-dispatch.sh` already did).
  `HOOK_PYTHON` overrides the interpreter so the tests can point it at a broken one; it is read from the harness
  environment, which a subagent's Bash command cannot change.
- **When python fails (exit other than 0 or 2)**: a subagent payload (`"agent_id"` in the raw input) is refused in the
  Bash and MCP guards, a lane launch (a `lane*.js` scriptPath or the `aa-lane` name in the raw input) is refused in the
  lane guard, and an Edit/Write whose raw `file_path` has a `_kit/core/` or `ui/core/` folder outside the CIS
  canonical copy is refused in the kit guard. Everything else keeps its old outcome: the orchestrator's Bash command
  goes on with the error shown (exit 127 / 1 is a non-blocking hook error). A broken interpreter must not lock the
  main session out of its own shell; the S310 report's wider "any rc becomes 2 for Bash" was narrowed by the lane brief.
- **`aa_shell_guard.main`**: a non-object input or a string `tool_input` passes cleanly (WF-7, no traceback); a
  numeric `cwd` is read as a path instead of raising (C11: `cwd: 123` let `gh pr merge` through as an internal
  error); an internal error refuses a subagent's command and is logged as rule `INTERNAL` (the orchestrator's still
  goes on, logged too).
- **`lane_start_guard.main`** wraps `check()`: an internal error on a lane launch is exit 2 with rule `INTERNAL` in
  `guard-hits.log`; unreadable input that looks like a lane launch is refused. `plan.json` must be an object whose
  `issues` is a list of objects, and a non-UTF-8 file is "cannot read" (it raised UnicodeDecodeError, exit 1).
- **Kit guard logic moved to `kit_core_edit_guard.py`** (same rules, now a module reading stdin; exit 3 = input is not
  a JSON object, and the wrapper then decides from the raw text like any other python failure).

## Changed

- `.claude/hooks/subagent-guardrails.sh`, `subagent-mcp-guardrails.sh` (kit sources: comments stay generic),
  `kit-core-edit-guard.sh` + new `kit_core_edit_guard.py`, `aa-shell-guard.sh`, `pilot-pii-guard.sh`,
  `lane-start-guard.sh`, `aa_shell_guard.py` (`main` only), `lane_start_guard.py` (`main`, `_log` rule argument,
  plan shape check, docstring).
- Tests: new `test_hook_wrappers_failclosed.py` (a 200 KB payload and a broken python per wrapper, the malformed
  plan / kit-lanes / input repros, the numeric cwd); `test_settings_hooks.py` checks every PreToolUse wrapper pins
  `/usr/bin/python3` and reads stdin (no `sys.argv[1]` / `"$input"` argument).

## Tradeoffs

- The raw-text fallbacks are coarse (substring `"agent_id"`, a grep for the lane script name and the core folder):
  they run only when python itself failed, so over-refusing there is the intended side.
- The orchestrator is not fail-closed on a broken python for Bash: it would block every shell command, including the
  one that fixes python.

## Should know

- Run the wrapper tests: `python3 .claude/hooks/test_hook_wrappers_failclosed.py` (spawns the wrappers, ~2 s).
- Later PRs of this lane (MCP deny-by-default, lane cap) are stacked on this branch: they edit the same wrappers.
