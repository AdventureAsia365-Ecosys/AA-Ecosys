#!/bin/bash
# AA-994 / root ADR 0016 decision 8: agents never edit a vendored copy of the UI kit core.
# PreToolUse hook for Edit, Write, MultiEdit and NotebookEdit (orchestrator and subagents alike).
# How it decides: kit_core_edit_guard.py (reads the hook input on stdin; exit 0 pass, 2 refuse).
# Fail closed (AA-1209, S310 hook test): the input goes to python on stdin, never as one argv argument (capped at
# 128 KiB: a 200 KB Write made python fail and the hook pass). When python fails or cannot read the input, the edit is
# refused if the raw input names an edit tool and a `_kit/core/` or `ui/core/` path outside the CIS canonical copy;
# anything else passes. /usr/bin/python3 first; HOOK_PYTHON overrides it for tests.
# Test: bash .claude/hooks/test_kit_core_edit_guard.sh
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
"$PY" "$(dirname "$0")/kit_core_edit_guard.py" <<<"$input"
rc=$?
[ "$rc" -eq 0 ] && exit 0
[ "$rc" -eq 2 ] && exit 2
# python failed (rc $rc): decide from the raw text
printf '%s' "$input" | grep -Eq '"tool_name" *: *"(Edit|Write|MultiEdit|NotebookEdit)"' || exit 0
fp=$(printf '%s' "$input" | grep -oE '"(file_path|notebook_path)" *: *"[^"]*"' | head -n 1)
if [ -z "$fp" ]; then
  # no readable path: refuse only when the input mentions a core folder at all
  printf '%s' "$input" | grep -Eq '(_kit|ui)/core/' || exit 0
elif ! printf '%s' "$fp" | grep -Eq '["/](_kit|ui)/core/' \
  || printf '%s' "$fp" | grep -q '/apps/AA-CIS-App/frontend/app/_kit/core/'; then
  exit 0
fi
echo "BLOCKED: the kit core edit guard could not check this edit (python exit $rc) and the path may be a vendored copy of the UI kit core (root ADR 0016), so it refuses it. Edit the CIS canonical copy (AA-CIS-App frontend/app/_kit/core), then sync with tools/kit/kit-sync.sh." >&2
exit 2
