---
description: Start an AA_Ecosys session in a fixed order - one state snapshot, the recorded state, the proposed issue list (skill aa-session).
argument-hint: S<nnn> (the new session number)
---

Start AA_Ecosys session $ARGUMENTS. Follow skill `aa-session` ("Bắt đầu phiên"); this command fixes the order and the
calls so every session starts the same way. Talk to the tech lead in Vietnamese.

0. **Name the session yourself** (standing request of the tech lead, S327 and S330; never ask, never leave it to them):
   the VSCode `renameSession` tool, `isAskedFor: true`, name `YYYY-MM-DD-$ARGUMENTS-AA-ECOSYS-dev` (local date of the
   start). No number given: the newest log in `docs/sessions/` + 1. `tools/session/measure.py` finds the session by it.
1. **State in one call** (orchestrator, main checkout, never from a lane worktree):
   `python3 tools/session/snapshot.py --live --measure <previous session> --out .tmp-session/$ARGUMENTS-start-snapshot.md`
   Keep its 10-15 summary lines for the status block (the `process` line: the previous session's W, lanes, first PR);
   open the evidence file only for a DRIFT or UNKNOWN line. The close measures this step's tool calls (target: 1).
2. **Start the session record:** `python3 tools/session/record.py lessons $ARGUMENTS`, then
   `python3 tools/session/record.py add $ARGUMENTS note --text "session start"` (sets `metrics.started_at`).
3. **Recorded state, short:** the two newest session blocks of Notion `memory.md` HOT plus the section
   "Việc cần làm đầu phiên sau" of the newest log in `docs/sessions/`; the live backlog `docs/backlog/README.md`
   ("Time-gated checks", "Waiting on Nghiệp"); `.tmp-session/$ARGUMENTS-lanes.json` when the last close prepared it.
   Then `python3 tools/linear/plan_sync.py --write` (local, not committed) and read `docs/backlog/tracker/plan.json`.
4. **Jira scan** (skill `aa-session` steps 1 and 4b): new issues and comments on PR, KAN, CON since the last close,
   read-only. **Sentry** (the snapshot's `sentry` alerts line, AA-1454): the Sentry connector, query
   `is:unresolved environment:dev` over the alerts window; fix or explain each new issue and record it as evidence.
5. **Status block** (Vietnamese): the snapshot summary as printed, drift against memory, Jira news, then the proposed
   issue list with slots (skill `aa-session` step 3: converge In Progress first, WIP from the `plan` line).
6. Wait for the tech lead to confirm the list; then skill `aa-session` step 7 (plan.json, tracker) before any lane.

During the session, after each verified issue, decision or evidence: one `python3 tools/session/record.py add
$ARGUMENTS <kind> ...` call (skill `aa-session`, "Kết thúc phiên" step 5).
