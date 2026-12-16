#!/bin/bash
# PreToolUse / PostToolUse / PostToolUseFailure hook (AA-1428): the rules are in tour_change_guard.py (hook input on
# stdin; exit 0 pass, 2 refuse; its one line goes to stdout). It keeps a check from being forgotten and protects no
# secret, so a python that cannot run lets the call through.
# /usr/bin/python3 first; HOOK_PYTHON overrides it for tests. Test: python3 .claude/hooks/test_tour_change_guard.py
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
"$PY" "$(dirname "$0")/tour_change_guard.py" <<<"$input"
[ $? -eq 2 ] && exit 2
exit 0
