#!/bin/bash
# AA-1024 G12 (S271): a lane workflow (tools/workflows/lane.js) starts only when plan.json is on this session and the
# lane's issue is slotted in it. PreToolUse hook for the Workflow tool. Rules: lane_start_guard.py.
# Test: python3 .claude/hooks/test_lane_start_guard.py
# AA-1209 (S310 hook test): /usr/bin/python3 first (HOOK_PYTHON overrides it for tests); the input goes on stdin. When
# python itself fails (exit other than 0 or 2), a lane launch (a lane*.js script or the aa-lane name in the input) is
# refused; any other Workflow goes on with the error shown.
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
"$PY" "$(dirname "$0")/lane_start_guard.py" <<<"$input"
rc=$?
case "$rc" in 0 | 2) exit "$rc" ;; esac
if printf '%s' "$input" | grep -Eq '"scriptPath" *: *" *([^"]*/)?lane[^"/\\]*\.js *"|"name" *: *"aa-lane"'; then
  echo "BLOCKED by lane_start_guard: the guard could not run (python exit $rc), so it refuses the lane launch." >&2
  exit 2
fi
exit "$rc"
