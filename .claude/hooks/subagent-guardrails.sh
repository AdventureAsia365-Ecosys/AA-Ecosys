#!/bin/bash
# Subagent guardrail (PreToolUse hook for Bash): block release and destructive commands for SUBAGENTS only.
# The orchestrator (main session: no agent_id in the hook input) merges, pushes and deploys; workflow / Agent
# subagents (agent_id present) only code, test and commit locally.
# The patterns live in subagent-guardrails.d/*.txt (one extended regex per line, # comments): 00-generic.txt is the
# kit's generic block, other files are the project's own block. Test: bash .claude/hooks/test_subagent_guardrails.sh
# Fail closed: the hook input goes to python on stdin (one argv argument is capped at 128 KiB, and a bigger payload
# made python fail and the hook pass); when python cannot read it and the input names an agent_id, the command is
# refused. /usr/bin/python3 first (the PATH python3 may be a shim or missing); HOOK_PYTHON overrides it for tests.
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
parsed=$("$PY" -c '
import json, sys
d = json.load(sys.stdin)
ti = d.get("tool_input") or {}
cmd = ti.get("command") or "" if isinstance(ti, dict) else None
if not isinstance(cmd, str):
    raise SystemExit("tool_input.command is not a string")
# an agent_id key makes it a subagent, even an empty or blank id; only a missing key or null is the main session
print("-" if d.get("agent_id") is None else "sub", cmd.replace("\r", " ").replace("\n", " "))
' 2>/dev/null <<<"$input")
rc=$?
if [ "$rc" -ne 0 ] || [ -z "$parsed" ]; then
  case "$input" in
    *'"agent_id"'*)
      echo "BLOCKED for subagents: the guardrail could not read the hook input (python exit $rc), so it refuses the command rather than let it through." >&2
      exit 2 ;;
  esac
  exit 0
fi
read -r agent cmd <<<"$parsed"
[ "$agent" = "-" ] && exit 0
dir="$(dirname "$0")/subagent-guardrails.d"
# Three forms are matched: the command as written; whitespace folded (tabs, line continuations `\<newline>`, runs of
# spaces become one space); and that form without quotes and backslashes (git "push", git pu''sh, aws ecs "x").
norm=$(printf '%s' "$cmd" | tr '\t\v\f' '   ' | sed -E 's/\\ / /g; s/ +/ /g')
bare=$(printf '%s' "$norm" | tr -d "\"'\\\\" | sed -E 's/ +/ /g')
found=0
for f in "$dir"/*.txt; do
  [ -f "$f" ] || continue
  found=1
  while IFS= read -r p || [ -n "$p" ]; do
    case "$p" in '' | '#'*) continue ;; esac
    if printf '%s\n' "$cmd" "$norm" "$bare" | grep -Eq -- "$p"; then
      echo "BLOCKED for subagents ($p): only the orchestrator merges, pushes, deploys or deletes. Report what you need in your result instead. Nothing in this command ran (heredoc file writes included): rerun the writes separately." >&2
      exit 2
    fi
  done < "$f"
done
# No pattern file: refuse rather than let a subagent push through a broken install.
if [ "$found" = 0 ]; then
  echo "BLOCKED for subagents: no pattern file in $dir (the guardrail is not installed correctly)." >&2
  exit 2
fi
exit 0
