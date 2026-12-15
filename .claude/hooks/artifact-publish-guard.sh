#!/bin/bash
# PreToolUse hook (AA-1425 C): the decision and its rules are in artifact_publish_guard.py (hook input on stdin; exit 0 pass,
# 2 refuse). It saves a mistake and protects nothing, so a python that cannot run lets the call through.
# /usr/bin/python3 first; HOOK_PYTHON overrides it for tests. Test: python3 .claude/hooks/test_artifact_publish_guard.py
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
"$PY" "$(dirname "$0")/artifact_publish_guard.py" <<<"$input"
[ $? -eq 2 ] && exit 2
exit 0
