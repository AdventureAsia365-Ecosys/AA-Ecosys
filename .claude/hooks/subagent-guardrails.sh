#!/bin/bash
# Subagent guardrail (PreToolUse hook for Bash): block release and destructive commands for SUBAGENTS only.
# The orchestrator (main session: no agent_id in the hook input) merges, pushes and deploys; workflow / Agent
# subagents (agent_id present) only code, test and commit locally.
# The patterns live in subagent-guardrails.d/*.txt (one extended regex per line, # comments): 00-generic.txt is the
# kit's generic block, other files are the project's own block. Test: bash .claude/hooks/test_subagent_guardrails.sh
# Fail closed: the hook input goes to python on stdin (one argv argument is capped at 128 KiB, and a bigger payload
# made python fail and the hook pass); when python cannot read it and the input names an agent_id, the command is
# refused. /usr/bin/python3 first (the PATH python3 may be a shim or missing); HOOK_PYTHON overrides it for tests.
#
# What the patterns see (AA-1425 J): shell_guard_core.pattern_texts() splits the command into simple commands and
# leaves out the arguments and heredoc bodies of read-only readers (grep, cat, sed without -i, git log/diff/show/grep,
# ...), so `sed -n 1,40p <a tool's path>` or a heredoc written to a notes file is not refused for the text it reads or
# writes. Every other command is matched as written, quotes included; a reader whose output can run (piped into a
# shell or xargs, inside $(...), a file it writes that the line may run) is matched as written too; a program word
# built at run time (`$(echo git) push`) is also matched as each probe program (`git push`). When the command cannot
# be split
# (unbalanced quotes, `case`, a function definition) or the splitter fails, the whole command is matched (fail closed).
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
hooks_dir="$(dirname "$0")"
parsed=$(SUBAGENT_GUARD_HOOKS_DIR="$hooks_dir" "$PY" -c '
import json, os, sys
d = json.load(sys.stdin)
ti = d.get("tool_input") or {}
cmd = ti.get("command") or "" if isinstance(ti, dict) else None
if not isinstance(cmd, str):
    raise SystemExit("tool_input.command is not a string")
# an agent_id key makes it a subagent, even an empty or blank id; only a missing key or null is the main session
if d.get("agent_id") is None:
    print("-")
    raise SystemExit(0)
print("sub")
flat = cmd.replace("\r", " ").replace("\n", " ")
try:
    sys.path.insert(0, os.environ["SUBAGENT_GUARD_HOOKS_DIR"])
    import shell_guard_core as core
    texts, _split = core.pattern_texts(cmd)
    forms = [f for t in texts for f in core.pattern_forms(t)]
except Exception:  # noqa: BLE001 - the splitter failed: match the whole command as written (fail closed)
    print("C", flat)
else:
    for f in forms:
        print("F", f)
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
mapfile -t lines <<<"$parsed"
[ "${lines[0]}" = "-" ] && exit 0
if [ "${lines[0]}" != "sub" ] || [ "${#lines[@]}" -lt 2 ]; then
  echo "BLOCKED for subagents: the guardrail could not read the hook input, so it refuses the command rather than let it through." >&2
  exit 2
fi
forms=()
for l in "${lines[@]:1}"; do
  case "$l" in
    'C '*)
      # Three forms of the whole command: as written; whitespace folded (tabs, line continuations `\<newline>`, runs
      # of spaces become one space); and that form without quotes and backslashes (git "push", git pu''sh).
      read -r cmd <<<"${l#C }"
      norm=$(printf '%s' "$cmd" | tr '\t\v\f' '   ' | sed -E 's/\\ / /g; s/ +/ /g')
      bare=$(printf '%s' "$norm" | tr -d "\"'\\\\" | sed -E 's/ +/ /g')
      forms+=("$cmd" "$norm" "$bare") ;;
    'F '*) forms+=("${l#F }") ;;
  esac
done
dir="$hooks_dir/subagent-guardrails.d"
found=0
for f in "$dir"/*.txt; do
  [ -f "$f" ] || continue
  found=1
  while IFS= read -r p || [ -n "$p" ]; do
    case "$p" in '' | '#'*) continue ;; esac
    if printf '%s\n' "${forms[@]}" | grep -Eq -- "$p"; then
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
