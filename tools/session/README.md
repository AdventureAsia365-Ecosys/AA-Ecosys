# tools/session — session start and close in a few calls

Root tools for the session ritual of skill `aa-session` (orchestrator: `/aa-start`, `/aa-end` in `.claude/commands/`).
Stdlib only; tests: `python3 -m unittest discover -s tools/session -p 'test_*.py'` (offline, run by the Docs lint).

| Tool | Issue | What it does |
|---|---|---|
| `snapshot.py` | AA-1418 | Every start / end state check in one call: STS + session expiry, 8 ECS services (revision, image, rollout), 5 app health endpoints (git_sha vs image, schema_version), latest migration per owner, job tables and AI gateway (`--live`, ECS exec, orchestrator only), head / PRs / CI of 7 repos, guard runs + start RED lines + CI hygiene, ops calendar, plan WIP, lane worktrees with commits on no remote. Prints 10-15 OK / WARN / DRIFT / UNKNOWN lines; `--out` writes the raw evidence (state-snapshot.md); `--section` picks a subset. Exit 1 on DRIFT, 2 on UNKNOWN only. |
| `job_tables.py` | AA-1418 | Runs inside an app container (through `snapshot.py --live`): queued / running counts by kind of one job table, open rerun waves. |
| `record.py` | AA-1419 | Appends to `.tmp-session/S<nnn>-session.json` as work happens (`add` result / decision / evidence / closed / created / lesson / note, with a timestamp), sets the session `metric`s, links the pending `lessons` file, and lists what the close still has to fill (`todo`). |
| `jira_drafts.py` | AA-1419 | Jira drafts from the record and the snapshot: one per Jira key a shipped result names, Vietnamese, no internal ids, evidence table; a file for the tech lead to approve, never posted. |
| `close_outputs.py` | AA-1285, AA-1286 | Renders the session log (with the metrics block), index row, backlog line, plan.json entry and the Notion HOT block from the record. |

Schema of the record: `session.schema.json` (the close fields, plus the optional `journal`, `metrics` and
`lessons_pending` written during the session).

## Live steps and subagents

The subagent guardrail hook reads only the command line. `snapshot.py` runs ECS exec (job tables, AI gateway) only
with `--live`, and refuses it ("not run (subagent)") when `AA_SUBAGENT` is set or when the script or the working
directory is in a lane worktree (`.tmp-session/wt/`); `.claude/hooks/subagent-guardrails.d/50-aa.txt` also refuses a
subagent command with `snapshot.py ... --live`. A new script with a live step follows the same pattern.
