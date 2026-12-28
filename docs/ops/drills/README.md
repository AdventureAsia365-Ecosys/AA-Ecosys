---
id: OPS-03-drills
title: Drill index
description: Every restore and rollback drill run on the ecosystem, with links to its evidence in docs/audits; this page holds no evidence itself.
type: reference
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-26
review_every_days: 90
related: [OPS-03-core-drills, OPS-02-cis, OPS-02-ecs, OPS-03-pilot-tenant, OPS-03-tenant-restore, OPS-03-gameday, OPS-03-pitr, OPS-03-schema, OPS-03-tabletop, OPS-03-runbook-only, OPS-01, OPS-01-no-agent, SEC-05-second-keyholder, AA-829, AA-869, AA-1023, AA-1110, AA-1194]
---

# Drill index

Evidence (command output, JSON, times) lives in `docs/audits/<date>-S<nnn>-<slug>/` (DM-8.10, C7.2b). This page only
lists the runs. Cadence (DM-9.3): on Dev, re-run a drill when its procedure changes and once before prod; quarterly from
prod. A `last_tested` older than the review window on Dev is a warning, not an order to re-run.

Two kinds of run count differently. **Agent-run**: an agent ran the steps (often with a helper script) while the tech
lead watched. **Runbook-only**: a person other than the agent followed the page alone. Only a runbook-only run proves
that the platform can be run without the agent ([run without the agent](../run-without-agent.md)).

| Date | Drill | Runbook | Result | RTO / duration | Evidence |
|---|---|---|---|---|---|
| 2026-10-17 | Full PITR restore of `aa-cis-dev-db` to a temporary instance, compare per schema, delete | [restore-rds-pitr](../runbooks/restore-rds-pitr.md) | pass: 148/148 tables, migration heads equal, row differences only after the restore point | about 22 min (target < 1 h, C1.2) | [`audits/2026-10-17-S241-restore-drill/`](../../audits/2026-10-17-S241-restore-drill/), S241 decisions D-10, AA-829 comment |
| 2026-10-24 | PITR restore to a point between two marked writes, compare, **single-schema restore (option A)**, **repoint `db.dev.internal` to the copy and back** (4 services redeployed each way), delete | [restore-rds-pitr](../runbooks/restore-rds-pitr.md), [restore-schema](../runbooks/restore-schema.md) | pass: 164/164 tables, heads equal; 40/40 rows restored; services ran on the copy (readiness refused the copy where its schema was older); back on live with no Terraform drift | restore 21 min 20 s; repoint ~40 s + ~3 min redeploy each way | [`audits/2026-10-24-S249-restore-drill/`](../../audits/2026-10-24-S249-restore-drill/), AA-829 |
| 2026-10-17 | CIS api + worker rollback two revisions back to an older image, `/health` 200, then forward again | [rollback-cis](../runbooks/rollback-cis.md) | pass | minutes (not timed) | S241 session log (AA-869) |
| 2026-11-02 | Rollback game day, agent-run: Booking API and CRM API back one build and forward (`tools/ops/ecs_rollback.sh`), the Booking admin on Vercel (since retired), Lambda `aa-tripplanner-dev-browse` (path B), the terraform-apply job-idle gate | [rollback-ecs](../runbooks/rollback-ecs.md), [rollback-tp-lambda](../runbooks/rollback-tp-lambda.md), [game day plan](rollback-game-day.md) | pass, 5/5; finding: the helper reported `IN_PROGRESS` once before ECS reached `COMPLETED` | back 150 s / 166 s (ECS), 11 s (Lambda) | [`audits/2026-11-02-S264-rollback-game-day/`](../../audits/2026-11-02-S264-rollback-game-day/README.md), AA-1023 |
| 2026-11-05 | CRM one-agency restore from its sealed nightly export (synthetic agency), agent-run | [pilot-tenant-restore-drill](../runbooks/pilot-tenant-restore-drill.md) | pass: 169 checksums verified, 83 tables, 24/24 manifest rows restored; a second agency's export failed on a key mix-up, fixed the same session | not timed | [`audits/2026-11-05-S269-aa969-loadtest/restore-drill.json`](../../audits/2026-11-05-S269-aa969-loadtest/restore-drill.json) |
| 2026-12-10 | DRL-01: `aa-booking-dev-admin` back one build and forward with `tools/ops/ecs_rollback.sh`, agent-run | [rollback-ecs](../runbooks/rollback-ecs.md) | pass; runbook switched to active | back 174 s, forward 156 s | [`audits/2026-12-10-S310-core-drills/drl-01-rollback.md`](../../audits/2026-12-10-S310-core-drills/drl-01-rollback.md), AA-1272 |
| 2026-12-10 | DRL-02: PITR restore of `aa-cis-dev-db` to a temporary copy, compare every schema, delete, agent-run | [restore-rds-pitr](../runbooks/restore-rds-pitr.md) | pass: 491/491 tables, heads equal; runbook switched to active | available 14 min 26 s, RTO 17 min 16 s | [`audits/2026-12-10-S310-core-drills/drl-02-restore.md`](../../audits/2026-12-10-S310-core-drills/drl-02-restore.md), AA-1272 |
| 2026-12-10 | DRL-03: DB Migrate check, run-script as the master and (with DRL-05) set-password, agent-run | [db-migrate](../runbooks/db-migrate.md) | pass; runbook switched to active | about 10 min for the 4 runs | [`audits/2026-12-10-S310-core-drills/drl-03-db-migrate.md`](../../audits/2026-12-10-S310-core-drills/drl-03-db-migrate.md), AA-1272 |
| 2026-12-10 | DRL-05: rotate the `db_migrator` login (class 2) through the pipe, set-password, next check, agent-run | [secret-rotation](../runbooks/secret-rotation.md) | pass; runbook active for the drilled classes | 4 min 50 s | [`audits/2026-12-10-S310-core-drills/drl-05-secret-rotation.md`](../../audits/2026-12-10-S310-core-drills/drl-05-secret-rotation.md), AA-1272 |
| 2026-12-10 | DRL-06: synthetic SEV2 (Booking admin 500s) declared, updated and closed on the CIS status page, drafts only, agent-run | [incident response](../incident-response.md) | pass | declared within 1 minute | [`audits/2026-12-10-S310-core-drills/drl-06-incident.md`](../../audits/2026-12-10-S310-core-drills/drl-06-incident.md), AA-1272 |
| 2026-11-13 | CIS one-tenant restore (`tenant_backup`, then restore into a throwaway schema), synthetic tenant, agent-run | [tenant-restore-drill](../runbooks/tenant-restore-drill.md) | pass: `ok` and `complete` true, 77 checksums verified, 76 tables, 1565/1565 rows restored | not timed | [`audits/2026-11-13-S279-cis-restore-drill/`](../../audits/2026-11-13-S279-cis-restore-drill/restore-drill.json), AA-1093 |
| 2026-12-16 | Booking one-partner restore (`partner_restore_drill`, restore into temporary tables, rolled back), synthetic agency, agent-run | [tenant-restore-drill](../runbooks/tenant-restore-drill.md#booking) | pass: 1,726 of 1,726 rows, 48 tables, every digest equal | about 2 minutes, ECS exec included | [`restore-drill.json`](../../audits/2026-12-16-S314-booking-partner-drill/restore-drill.json) |
| yyyy-mm-dd (to fill) | Runbook-only deploy (GitHub **Run workflow**), rollback and roll-forward (AWS CLI) of the Booking admin `aa-booking-dev-admin`; run kind to fill: runbook-only (operator role) or agent-run (rehearsal) | [runbook-only drill](runbook-only-deploy-rollback.md), [rollback-ecs](../runbooks/rollback-ecs.md) | to fill: pass / fail per part, findings | to fill: deploy / rollback / forward minutes (targets 15 / 10 / 10) | to fill: `audits/<date>-S<nnn>-runbook-only-drill/`, AA-1110 |
| not planned (tech lead decision, 17/12/2026) | Security tabletop: who calls whom, break-glass sign-in by a second key-holder, CRM key rotation walk-through, leaked-secret talk-through | [security tabletop](security-tabletop.md) | to fill: answers, gaps, alert arrival | to fill: minutes per part | to fill: `audits/<date>-S<nnn>-security-tabletop/`, AA-1110 |
| 2026-11-29 | LLM failover, agent-run: per AI route family switch off the first provider(s) with the admin connection switch, two calls per step, restore | [llm-failover-drill](llm-failover-drill.md) | pass: Claude Anthropic API > acc1 > acc3 all answered; GPT acc1 answered, acc3 refused as expected, OpenAI API twin answered; restored yes | about 15 s of calls; 0.000358 USD | [`audits/2026-11-29-S298-llm-failover-drill/`](../../audits/2026-11-29-S298-llm-failover-drill/README.md), AA-1194 |
| 2026-12-26 | LLM failover, agent-run: per AI route family switch off the first provider(s) with the admin connection switch, two calls per step, restore | [llm-failover-drill](llm-failover-drill.md) | pass: Claude Anthropic API > acc1 > acc3 all answered; GPT acc1 answered, acc3 refused as expected, OpenAI API twin answered; restored yes | about 15 s of calls; 0.000343 USD | [`audits/2026-12-26-S323-llm-failover-drill/`](../../audits/2026-12-26-S323-llm-failover-drill/README.md), AA-1194 |
| 2026-11-15 | TripPlanner one-tenant restore (job `tp_tenant_restore_drill`), synthetic tenant, agent-run | [tenant-restore-drill](../runbooks/tenant-restore-drill.md) | pass: checksums and manifest match, every table restored with equal digests | not timed | [`audits/2026-11-15-S281-session/verify/aa1093/tp-restore-drill/`](../../audits/2026-11-15-S281-session/verify/aa1093/tp-restore-drill/restore-drill.json), AA-1093 |
| 2026-11-25 | SLO burn alert, agent-run: about 300 synthetic HTTP 503 answers on CIS so the 1 h burn passes the fast-burn line | [incident response](../incident-response.md) | pass: the fast-burn alert `slo-fast-cis` fired at a 38.5x burn | not timed | S292 session log (`docs/sessions/2026-11-25-S292-status-p2-ops-assist-t9-yield-job-lanes.md`), AA-1142 |
| 2026-11-28 | Automatic rollback after a red post-deploy check, agent-run, three apps: a deploy with a failing verify on the Booking API, the CRM and CIS api + worker | [rollback-ecs](../runbooks/rollback-ecs.md) | pass: each deploy ended `ROLLED BACK`, `/health` answered the previous commit, the deploy-smoke-red issue opened and closed (Booking #346, Partner #412, CIS #1732) | minutes (not timed) | [`audits/2026-11-28-S297-session/state-snapshot.md`](../../audits/2026-11-28-S297-session/state-snapshot.md), AA-1193 |
| 2026-12-01 | Incident declared through the admin status page, agent-run: a SYNTHETIC incident #1 opened, pushed to SEV2 by the drill step, resolved | [incident response](../incident-response.md) | pass: 14 timeline rows including the SEV2 push | not timed | [`audits/2026-12-01-S300-session/aa1198/`](../../audits/2026-12-01-S300-session/aa1198/README.md) (`incident-live.json`), AA-1198 |

## Core runbook drills

The tech lead's decision D3 (S309): a core runbook (rollback, database restore, DB Migrate, break-glass, secret
rotation, incident handling) becomes `active` when its drill passes on Dev. The plan is [`drills.yaml`](drills.yaml),
the step lists with expected output, stop conditions and the switch to active are [core runbook drills](core-runbook-drills.md);
the table below is generated by `tools/ops/drill_table.py` (the Ops drill table check fails when it is stale). A drill
that ran also gets a row in the history table above.

<!-- ops-drills:core:begin (generated by tools/ops/drill_table.py render --write; do not edit by hand) -->

| Drill | What it proves | Runbook | Run by | State | Planned / last run | Evidence | Steps |
|---|---|---|---|---|---|---|---|
| DRL-01 | One ECS service back one build and forward with the helper (staff admin frontend, no job table) (pass switches the runbook to active) | [rollback-ecs](../runbooks/rollback-ecs.md) | agent | passed | passed 2026-12-10: pass: aa-booking-dev-admin back one build in 174 s and forward in 156 s with tools/ops/ecs_rollback.sh | [`drl-01-rollback.md`](../../audits/2026-12-10-S310-core-drills/drl-01-rollback.md) | [steps](core-runbook-drills.md#drl-01-roll-back-an-ecs-service) |
| DRL-02 | Point-in-time restore of the shared database to a temporary instance, compare every schema, delete (pass switches the runbook to active) | [restore-rds-pitr](../runbooks/restore-rds-pitr.md) | agent | passed | passed 2026-12-10: pass: PITR copy available in 14 min 26 s, compare green (491/491 tables, heads equal, 0 missing), RTO 17 min 16 s, copy deleted | [`drl-02-restore.md`](../../audits/2026-12-10-S310-core-drills/drl-02-restore.md) | [steps](core-runbook-drills.md#drl-02-restore-the-database-to-a-point-in-time) |
| DRL-03 | DB Migrate check and a read-only run-script, then set-password (the write step, shared with DRL-05) (pass switches the runbook to active) | [db-migrate](../runbooks/db-migrate.md) | agent | passed | passed 2026-12-10: pass: check, run-script as the master (RDS-managed secret) and set-password all green | [`drl-03-db-migrate.md`](../../audits/2026-12-10-S310-core-drills/drl-03-db-migrate.md) | [steps](core-runbook-drills.md#drl-03-run-db-migrate) |
| DRL-04 | Break-glass admin signs in and is closed again (API path), then its password and TOTP are rotated (pass switches the runbook to active) | [break-glass](../runbooks/break-glass.md) | agent + tech lead | passed | passed 2026-12-11: pass: breakglass-verify OK (groups cis-admin + booking-admin, amr mfa/otp/pwd, user disabled after), token alarm ALARM then OK in 7 min, password and TOTP rotated and verified, tech lead loaded the new seed | [`drl-04-break-glass.md`](../../audits/2026-12-11-S311-core-drills/drl-04-break-glass.md) | [steps](core-runbook-drills.md#drl-04-use-the-break-glass-admin) |
| DRL-05 | Rotate one database login (the migrator role, read per run, no service restart) and roll the procedure through (pass switches the runbook to active) | [secret-rotation](../runbooks/secret-rotation.md) | agent | passed | passed 2026-12-10: pass: db_migrator rotated through the pipe, set-password and the next check green in 4 min 50 s | [`drl-05-secret-rotation.md`](../../audits/2026-12-10-S310-core-drills/drl-05-secret-rotation.md) | [steps](core-runbook-drills.md#drl-05-rotate-a-database-login) |
| DRL-06 | A synthetic incident handled by the first 15 minutes: confirm, contain, record on the status page, notices drafted (pass switches the runbook to active) | [incident-response](../incident-response.md) | agent | passed | passed 2026-12-10: pass: synthetic SEV2 declared within 1 minute, 7 timeline rows, resolved; drafts written, nothing sent | [`drl-06-incident.md`](../../audits/2026-12-10-S310-core-drills/drl-06-incident.md) | [steps](core-runbook-drills.md#drl-06-handle-a-synthetic-incident) |
| DRL-07 | Restore the newest weekly cross-region copy in the second region, count rows, delete everything | [restore-rds-pitr (section)](../runbooks/restore-rds-pitr.md#restore-from-the-cross-region-copy) | agent | planned | planned 2026-12-15 (ops calendar OC-118) | to `docs/audits/<run date>-S<nnn>-dr-copy-restore-drill/` | [steps](core-runbook-drills.md#drl-07-restore-the-cross-region-copy) |

<!-- ops-drills:core:end -->

## Not drilled yet

| Runbook or drill | Blocker or next step |
|---|---|
| Runbook-only deploy and rollback: a person follows the [runbook-only drill](runbook-only-deploy-rollback.md) alone (one deploy by **Run workflow**, one ECS rollback and forward of the Booking admin) | AA-1110: script ready (row "to fill" above); the tech lead can run it alone; no second key-holder is named; an agent-run rehearsal can go first |
| [Security tabletop](security-tabletop.md): who calls whom, a real break-glass sign-in, the CRM data-key rotation walk-through, a leaked-secret talk-through (extra part: cross-agency read, a real `db_migrator` rotation) | AA-1110: not planned; the business owner has a narrow backup role without the break-glass sign-in (17/12/2026) |
| [rollback-ecs](../runbooks/rollback-ecs.md), [rollback-tp-lambda](../runbooks/rollback-tp-lambda.md) | agent-run once (2026-11-02, above; `last_tested` and the tested logs record it); never runbook-only; rollback-ecs becomes `active` when its core drill DRL-01 passes (above), rollback-tp-lambda stays `draft` |
| [rollback-booking](../runbooks/rollback-booking.md) | never run beyond its read-only steps (the game day used rollback-ecs for Booking) |
| [rollback-terraform](../runbooks/rollback-terraform.md) | once before prod (DM-9.3); cost 0 USD |
| [break-glass](../runbooks/break-glass.md) via managed login | done with the tech lead 2026-10-19 (S244); the API path and the rotation are core drill DRL-04 (above, the tech lead's MFA); no second key-holder is named, so no other person has run it |
| [legacy-login-flag](../runbooks/legacy-login-flag.md) | the AA-816 cutover itself |
