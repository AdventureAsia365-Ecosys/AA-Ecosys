#!/bin/bash
# AA-1420 (S313): PostToolUse Edit|Write|MultiEdit. Runs the repo's own formatter (ruff format / black, terraform fmt,
# prettier when configured) on the one edited file, only when the repo keeps that file formatted. How it decides:
# post_edit_format.py. AA-1425 (S313): then the repo's linter in report mode on the same file (ruff check / flake8 /
# eslint, only when the repo's CI runs it; at most 5 findings in the note; AA_LINT_HOOK=off). Never edits for it.
# Test: python3 .claude/hooks/test_post_edit_format.py
# Never fails the tool call: whatever the script does, this wrapper exits 0 (stdout, the note JSON, passes through).
# /usr/bin/python3 first: the PATH python3 is a mise shim that costs ~0.5 s per start (S285 measure); stdlib only.
export AA_SYNC_T0="${EPOCHREALTIME:-}"
PY=/usr/bin/python3
[ -x "$PY" ] || PY=python3
"$PY" "$(dirname "$0")/post_edit_format.py"
exit 0
