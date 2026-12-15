#!/bin/bash
# Bounded, read-only DB query through tools/ecs/ecsx.sh (AA-1425 G). Orchestrator only: the subagent guardrail hook
# refuses any subagent command naming this file, and tools/db/q_build.py refuses inside a lane worktree.
#   tools/db/q.sh <service> <sql-file> [--max-rows N] [--max-cell N] [--count-only] [--timeout S]
#   tools/db/q.sh <service> -c 'SELECT ...' [...]
# Writes .tmp-session/q/<service>-<hash>.py (tools/db/q_runner.py with the SQL as a literal), checks it with the pilot
# PII guard and prints the ecsx.sh command for the NEXT Bash call (why two calls: the tools/db/q_build.py docstring).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
exec python3 "$here/q_build.py" "$@"
