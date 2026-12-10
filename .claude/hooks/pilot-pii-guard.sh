#!/bin/bash
# AA-969 part 2 (root ADR 0019 d16): agents never read row-level personal data of tenant tables (counts only).
# PreToolUse hook for Bash (orchestrator and subagents alike). The rules and how it decides: pilot_pii_guard.py.
# Test: python3 -m unittest .claude/hooks/test_pilot_pii_guard.py
# AA-1209 (S310 hook test): /usr/bin/python3 first (HOOK_PYTHON overrides it for tests); the input goes on stdin. When
# python itself fails (exit other than 0 or 2), a subagent's command is refused; the orchestrator's goes on with the
# error shown.
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
"$PY" "$(dirname "$0")/pilot_pii_guard.py" <<<"$input"
rc=$?
case "$rc" in 0 | 2) exit "$rc" ;; esac
case "$input" in
  *'"agent_id"'*)
    echo "BLOCKED for subagents: the pilot PII guard could not run (python exit $rc), so it refuses the command." >&2
    exit 2 ;;
esac
exit "$rc"
