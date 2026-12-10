# DRL-02 Restore the database to a point in time (S310, 10/12/2026) — AA-1272

Drill steps: [core runbook drills, DRL-02](../../ops/drills/core-runbook-drills.md#drl-02-restore-the-database-to-a-point-in-time).
Runbook under test: [restore-rds-pitr](../../ops/runbooks/restore-rds-pitr.md) steps 1 to 5. Run by the orchestrating
agent (Claude Code); no deploy or Migration Apply was running. Cost: one `db.t4g.micro` for about 20 minutes.

| Step | Time (UTC) | Command as run | Output in short | Result |
|---|---|---|---|---|
| 1 Account, window, no old copy | 05:19:16 | `aws sts get-caller-identity`; `aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db ... LatestRestorableTime,BackupRetentionPeriod`; `aws rds describe-db-instances ... DBInstanceIdentifier` | acc2; latest restorable 05:17:01, retention 14; only `aa-cis-dev-db` | pass |
| 2 Restore (T0) | 05:19:30 → 05:33:56 | `SG=$(aws ec2 describe-security-groups ... aa-cis-dev-sg-rds ...)`; `aws rds restore-db-instance-to-point-in-time ... --target-db-instance-identifier aa-cis-dev-db-drill-20261023 --use-latest-restorable-time --db-instance-class db.t4g.micro ...`; `aws rds wait db-instance-available ...` | `$SG` starts with `sg-`; `creating`; available after 14 min 26 s (T1) | pass |
| 3 Compare (T2) | 05:34:16 → 05:36:46 | DB Migrate `mode=run-script script=db/scripts/s249_drill_compare.py` (run 48480550516, dispatched as the GitHub App) | green; `MIGRATE master login: aa_cis_admin (in-task RDS-managed secret of aa-cis-dev-db)`; `tables_live` 491 = `tables_drill` 491; heads equal (`crm-099`, `535`, `534`, `crm-098`, `533`); `missing_in_drill` 0 in all 14 schemas | pass |
| 4 Delete the copy | 05:37:07 → 05:38:49 | `aws rds delete-db-instance --db-instance-identifier aa-cis-dev-db-drill-20261023 --skip-final-snapshot --delete-automated-backups ...`; `aws rds wait db-instance-deleted ...`; list | `deleting`; the wait returned; the list holds only `aa-cis-dev-db` | pass |

Rows that differ (live minus copy) are all tables written after the restore point: job, audit, ops sample and usage
tables: `acp_shared.audit_log` +9, `acp_shared.ops_event` +1, `acp_shared.ops_external_check` +16,
`acp_shared.ops_sample` +52, `acp_shared.web_vital_sample` +433, `booking.job` +5, `crm.audit_event` +32 (its
December partition the same rows), `crm.job` +4, `shared.ai_usage_hourly` +35, `shared.job` +10,
`shared.tenant_api_usage` +5, `tripplanner.ai_rate_counter` +16.

Result: **pass**. RTO (T2 - T0): 17 min 16 s, target under 1 hour (C1.2). The master-login path of the compare
script (changed on 2026-11-28 to the RDS-managed master secret, AA-1182) ran for the first time and worked.
Finding: the compare script still names the copy `aa-cis-dev-db-drill-20261023` (the S249 name); taking the name as
an input stays a follow-up in AA-CIS-Infra, as the drill page says.
