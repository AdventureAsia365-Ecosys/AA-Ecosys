#!/bin/bash
# S235 (architect R6): the Bash guardrail does not cover MCP tools. Block MCP write tools for SUBAGENTS only # kit:drop
# kit:only # The Bash guardrail does not cover MCP tools. Block MCP write tools for SUBAGENTS only
# (hook input has agent_id); the orchestrator (no agent_id) keeps full access. Subagents may still read.
# One exception for every session, the orchestrator too: creating, forking or deleting a GitHub repository is the tech
# lead's call (he does it himself), so those three tools are refused whoever calls them.
# Test: bash .claude/hooks/test_subagent_mcp_guardrails.sh
# Deny by default for a subagent: a blocklist of a few servers let most write tools of every other server through
# (calendar events, mail, chat, file sharing, artifact publishing...). A subagent may call an MCP tool only when
#   - the last part of its name (after the last `__`, the server's own words such as `notion-` dropped) starts with a
#     read verb (get, list, search, read, fetch, query, find, describe, whoami, count, download, export, guide) and
#     has no write word after it (create, update, delete, send, share, access, ...: `get_or_create_x` is a write),
#   - or it is on the short allowlist below (reads whose name has no read verb first).
# Every other MCP tool is refused (exit 2) for a subagent. Add a read tool to ALLOW only after checking it writes nothing.
# Fail closed: the hook input goes to python on stdin (one argv argument is capped at 128 KiB, and a bigger payload
# made python fail and the hook pass); when python cannot read it and the input names an agent_id, the call is
# refused. /usr/bin/python3 first (the PATH python3 may be a shim or missing); HOOK_PYTHON overrides it for tests.
input=$(cat)
PY=${HOOK_PYTHON:-/usr/bin/python3}
[ -x "$PY" ] || PY=python3
parsed=$("$PY" -c '
import json, re, sys

READ_VERBS = {"get", "list", "search", "read", "fetch", "query", "find", "describe", "whoami", "count", "download",
              "export", "guide"}
# A write word anywhere after the read verb makes it a write (get_or_create_x, export_and_share_x).
WRITE_WORDS = {"create", "update", "delete", "remove", "write", "edit", "set", "send", "post", "put", "patch", "add",
               "save", "merge", "push", "publish", "upload", "share", "trash", "move", "copy", "apply", "execute",
               "cancel", "approve", "grant", "revoke", "access", "authorize", "upsert", "replace", "submit", "deploy",
               "rollback", "promote"}
# Reads whose name does not start with a read verb: server pattern, tool name.
ALLOW = ((r"Notion", r"notion-get-context"), (r"Notion", r"notion-calendar-list-[a-z-]+"),
         (r"Atlassian", r"executeRead"), (r"Atlassian", r"discover"))


def words(name):
    out = []
    for part in re.split(r"[^A-Za-z0-9]+", name):
        out += [w.lower() for w in re.findall(r"[A-Z]+(?![a-z])|[A-Z]?[a-z0-9]+", part)]
    return out


def verdict(tool):
    parts = tool.split("__")
    if len(parts) < 3 or parts[0] != "mcp" or not parts[-1]:
        return "deny"
    server, name = "__".join(parts[1:-1]), parts[-1]
    if any(re.search(s, server) and re.fullmatch(n, name) for s, n in ALLOW):
        return "allow"
    w, own = words(name), set(words(server))
    while len(w) > 1 and w[0] in own:
        w = w[1:]
    if w and w[0] in READ_VERBS and not WRITE_WORDS.intersection(w):
        return "allow"
    return "deny"


d = json.load(sys.stdin)
tool = str(d.get("tool_name") or "")
# an agent_id key makes it a subagent, even an empty or blank id; only a missing key or null is the main session
print("-" if d.get("agent_id") is None else "sub", verdict(tool), tool or "-")
' 2>/dev/null <<<"$input")
rc=$?
if [ "$rc" -ne 0 ] || [ -z "$parsed" ]; then
  case "$input" in
    *'"agent_id"'*)
      echo "BLOCKED for subagents: the MCP guardrail could not read the hook input (python exit $rc), so it refuses the call rather than let it through." >&2
      exit 2 ;;
  esac
  exit 0
fi
read -r agent verdict tool <<<"$parsed"
if [[ "$tool" =~ ^mcp__.*[Gg]it[Hh]ub.*__(create|fork|delete)_repository$ ]]; then
  echo "BLOCKED ($tool): a new, forked or deleted GitHub repository needs the tech lead first; ask him, he does it himself." >&2
  exit 2
fi
[ "$agent" = "-" ] && exit 0
[ "$verdict" = "allow" ] && exit 0
echo "BLOCKED for subagents ($tool): a subagent may only call MCP tools that read (get/list/search/read/fetch/...); only the orchestrator writes through MCP. Report what you need in your result instead." >&2
exit 2
