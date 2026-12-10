#!/bin/bash
# AA-1024 (S271): repeated shell and ship mistakes as refusals (pkill -f, zsh word splitting, export $(...), raw or
# serial merges, heavy commands on low memory). PreToolUse hook for Bash, orchestrator and subagents alike.
# The rules and how it decides: aa_shell_guard.py. Test: python3 .claude/hooks/test_aa_shell_guard.py
# AA-1209 (S310 hook test): /usr/bin/python3 first (HOOK_PYTHON overrides it for tests); the input goes on stdin. When
# python itself fails (exit other than 0 or 2), a subagent's command is refused; the orchestrator's goes on with the
# error shown (a broken interpreter must not lock the main session out of its shell).
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
"$PY" "$(dirname "$0")/aa_shell_guard.py" <<<"$input"
rc=$?
case "$rc" in 0 | 2) exit "$rc" ;; esac
case "$input" in
  *'"agent_id"'*)
    echo "BLOCKED for subagents: aa_shell_guard could not run (python exit $rc), so it refuses the command." >&2
    exit 2 ;;
esac
exit "$rc"
