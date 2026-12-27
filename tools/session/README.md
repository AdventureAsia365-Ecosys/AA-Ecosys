# tools/session — session start and close in a few calls

Root tools for the session ritual of skill `aa-session` (orchestrator: `/aa-start`, `/aa-end` in `.claude/commands/`).
Stdlib only; tests: `python3 -m unittest discover -s tools/session -p 'test_*.py'` (offline, run by the Docs lint).

| Tool | Issue | What it does |
|---|---|---|
| `snapshot.py` | AA-1418 | Every start / end state check in one call: STS + session expiry, 8 ECS services (revision, image, rollout), 5 app health endpoints (git_sha vs image, schema_version), latest migration per owner, job tables and AI gateway (`--live`, ECS exec, orchestrator only), head / PRs / CI of 7 repos, guard runs + start RED lines + CI hygiene, ops calendar, plan WIP, lane worktrees with commits on no remote. Prints 10-20 OK / WARN / DRIFT / RED / UNKNOWN lines; `--out` writes the raw evidence (state-snapshot.md); `--section` picks a subset. Exit 1 on DRIFT, 2 on UNKNOWN only. |
| `snapshot.py --section alerts` | AA-1454 | Every alert source since the previous session close, one OK / WARN / RED / UNKNOWN line each: CloudWatch alarms in ALARM now (RED) or fired and back (WARN); GuardDuty findings not archived and updated in the window (High / Critical RED); matches of the `aa-sec-*` / `aa-identity-*` EventBridge rules (routine ones such as the admin sign-in or AWS Health WARN, any other RED) (`AWS/Events` `MatchedEvents`); when one matched, the newest raw events of the log group `/aws/events/aa-sec-dev-security-events` (AA-CIS-Infra `security_events_log.tf`; bounded `filter-log-events` reads: a read that hits the cap is followed by a few reads of the end of the window, and the line names any part not read): the line names the event types, the evidence keeps one masked line per event (detail-type, service, eventName / eventTypeCode, resource name, caller role or identity type, error code, time; no IP, no e-mail address, no account ID), and a missing log group is a note, not UNKNOWN; `ops_alert_email` jobs of `shared.job` (live flag only, through `alert_jobs.py`; a failed mail RED); AWS Budgets actual (RED) or forecast (WARN) over each budget's limit. The window starts at the close of the newest closed session record (`.tmp-session/S<nnn>-session.json`: its close snapshot, else its latest stamp), else the newest `docs/audits/*/state-snapshot.md`, else one day back; `--alerts-since 2h|1d|<ISO>|S<nnn>` sets another. Sentry stays a connector step of skill `aa-session`. |
| `alert_jobs.py` | AA-1454 | Runs inside the CIS api container (through the alerts section): `ops_alert_email` jobs since a time by template and status; reads no recipient and no message. |
| `snapshot.py --section sellable` | AA-1465 | Live step: one line with the tours an agency can buy today, in total and per country, out of the live tours (rows of `catalog.v_tour`). Booking computes it (`sellable_today.py` runs in its api container and calls the function behind `GET /booking/catalog/sellable-today`); an unread answer is UNKNOWN, never 0. The evidence keeps the `SELLABLE {...}` line that `tools/linear/plan_sync.py --weekly-report --snapshot <file>` quotes. `--pilot-list .tmp-session/<file>.md` also writes the pilot-set readiness list (`pilot_list.py`: 45 candidates with country, days, photos, price, supplier, Review Queue state from `review_state.py` in the CIS api container; Dev numbers labelled simulated); it names suppliers, so any path outside `.tmp-session/` is refused. |
| `job_tables.py` | AA-1418 | Runs inside an app container (through `snapshot.py --live`): queued / running counts by kind of one job table, open rerun waves. |
| `record.py` | AA-1419 | Appends to `.tmp-session/S<nnn>-session.json` as work happens (`add` result / decision / evidence / closed / created / lesson / note, with a timestamp), sets the session `metric`s (`measure` reads them from the transcripts, `metric` sets one by hand), links the pending `lessons` file, and lists what the close still has to fill (`todo`). |
| `measure.py` | AA-1425 I | The session's process numbers from its Claude Code transcripts (counts only, never text): W = input + 2×cache write + 0.1×cache read + 5×output for the orchestrator and every subagent, W per PR, orchestrator tool calls, the snapshot step, minutes to the first PR, tech lead messages, aa-lane runs (count, median minutes and W). `record.py measure` writes them into the record; `snapshot.py --measure S<nnn>` prints them as the `process` section. |
| `jira_drafts.py` | AA-1419 | Jira drafts from the record and the snapshot: each shipped result goes to the epic of its app (Linear project from `record.py --project`, else the PR repos: CIS PR-22, TripPlanner PR-24, Booking PR-25, CRM PR-26, Platform PR-27); `--jira` overrides with a feature story or topic (CON-44 for CIS photos by SKU), and an epic of another app is warned and corrected; the shared "TripPlanner & AA-Booking" project with no TripPlanner or Booking PR is warned and not drafted unless `--jira` names PR-24 or PR-25. Vietnamese, no internal ids, evidence table; a file for the tech lead to approve, never posted. |
| `close_outputs.py` | AA-1285, AA-1286 | Renders the session log (with the metrics block), index row, backlog line, plan.json entry and the Notion HOT block from the record. |

Schema of the record: `session.schema.json` (the close fields, plus the optional `journal`, `metrics` and
`lessons_pending` written during the session).

## Session metrics (AA-1418, AA-1425 slice I)

The `host` section of `snapshot.py` also counts the agent memory index (`tools/docs/check_memory_cap.py`, at most 60
entries): over the cap it is a DRIFT line naming how many to merge; the orchestrator merges them, no tool edits the
memory files.

`/aa-end` step 5 runs `record.py measure S<nnn>` once `pr_counts.merged` is in the record (else `--prs N`): it finds
every transcript whose host title names the session (`~/.claude/projects/<workspace>/<id>/custom-title.json`, or
`--session-id`), and the log gets the block "Số đo phiên". `interventions` stays a judged count set by hand
(`record.py metric --interventions N`); `tech_lead_messages` is the raw count next to it. `/aa-start` runs the
snapshot with `--measure S<previous>`, so the status block shows the last session's full numbers, its close included.

## Live steps and subagents

The subagent guardrail hook reads only the command line. `snapshot.py` runs ECS exec (job tables, AI gateway, sellable tours, alert mails) only
with `--live`, and refuses it ("not run (subagent)") when `AA_SUBAGENT` is set or when the script or the working
directory is in a lane worktree (`.tmp-session/wt/`); `.claude/hooks/subagent-guardrails.d/50-aa.txt` also refuses a
subagent command with `snapshot.py ... --live`. A new script with a live step follows the same pattern.
