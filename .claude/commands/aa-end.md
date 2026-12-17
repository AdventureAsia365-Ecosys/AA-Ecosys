---
description: Close an AA_Ecosys session in the fixed order - snapshot, lessons, Jira drafts for approval, then the generated records (skill aa-session).
argument-hint: S<nnn> <slug> (the session number and the audit folder slug)
---

Close AA_Ecosys session $ARGUMENTS (first word: the session, second: the slug of
`docs/audits/<date>-<session>-<slug>/`). Follow skill `aa-session` ("Kết thúc phiên"); this command fixes the order:
close the work, check the real state, lessons, Jira approved and posted, only then the logs. Talk to the tech lead in
Vietnamese.

1. **Close the work:** Linear Done with evidence for verified issues (skill `aa-ship`), then
   `python3 tools/linear/done_audit.py --since <session start, UTC>`. Each closed issue also gets
   `python3 tools/session/record.py add <session> closed --issue AA-n --text "..."` if not recorded yet.
2. **Snapshot, one call:** `python3 tools/session/snapshot.py --live --out docs/audits/<date>-<session>-<slug>/state-snapshot.md`
   (orchestrator, main checkout). Add by hand only what the tool does not read (skill `aa-session` end step 2).
3. **Lessons:** `python3 tools/session/record.py todo <session>` lists the pending lessons; move them into
   `skill/aa-lessons/lessons.md`.
4. **Jira drafts:** `python3 tools/session/jira_drafts.py .tmp-session/<session>-session.json --snapshot
   docs/audits/<date>-<session>-<slug>/state-snapshot.md --out docs/audits/<date>-<session>-<slug>/jira-drafts.md`.
   Read the latest comments of each Jira issue, reword for the business reader, add screenshots, then paste every draft
   verbatim to the tech lead in one message and wait for "đăng". Never post without it. On Friday add the weekly
   package (skill `aa-session` end step 4a).
5. **Metrics:** `python3 tools/session/record.py measure <session>` (W, W per PR, tool calls, snapshot step, first PR,
   lanes, tech lead messages from the transcripts; run it after `pr_counts.merged` is filled, or pass `--prs N`), then
   `python3 tools/session/record.py metric <session> --interventions N` (judged by hand), then fill the rest of the record (`record.py todo <session>` until only
   the Jira result is left).
6. **Generate:** `python3 tools/linear/plan_sync.py --write --session <session> --log-draft`, then in the root PR
   worktree `python3 tools/session/close_outputs.py --check .tmp-session/<session>-session.json`, `--print`,
   `--write`; prepend the printed Notion HOT block with the connector.
7. Skill `aa-session` end steps 6-10: next-session lanes, skill packaging, Linear export and archive, root PR, clean
   repos, three-line summary.
