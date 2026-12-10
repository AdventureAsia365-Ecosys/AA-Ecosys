---
id: OPS-03-pitr
title: Restore the shared RDS to a point in time
description: Restore aa-cis-dev-db to a new temporary instance with point-in-time recovery, check it schema by schema, and delete it; the basis of the restore drill and of a single-schema restore.
type: how-to
status: active
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [aa-cis-dev-db]
last_reviewed: 2026-12-09
review_every_days: 90
last_tested: 2026-12-10
tested_where: drill
tested_evidence: "docs/audits/2026-12-10-S310-core-drills/drl-02-restore.md (DRL-02: PITR copy, compare per schema, delete; RTO 17 min)"
related: [OPS-03, OPS-03-schema, OPS-03-drills, OPS-05, AA-829, AA-892, AA-1269]
---

# Restore the shared RDS to a point in time

## When to use

- The restore drill (DM-9.3): on Dev when this procedure changes and once before prod; quarterly from prod.
- First half of a [single-schema restore](restore-schema.md) after data loss in one app (DM-9.4).
- Not for, on its own: replacing the live instance. A restore that replaces the shared instance rolls back every app;
  it needs every owner's agreement (DM-9.4). The DSN cutover for that case is the DM-9.5 CNAME (AA-829, S248); it moves
  the apps because every DSN secret names it since 2026-10-23 (see Facts): see
  [Repoint db.dev.internal after a restore](#repoint-dbdevinternal-after-a-restore) below.

## Facts (read 2026-10-19, DNS facts 2026-10-23, Terraform re-checked 2026-10-28)

- `aa-cis-dev-db`: PostgreSQL 15, `db.t4g.small`, single-AZ, encrypted, deletion protection on, automated backups
  **14 days** (PITR window, root ADR 0019 d16), backup window 03:00-04:00 UTC, subnet group `aa-cis-dev-db-subnet-group`, parameter
  group `aa-cis-dev-pg15`, one security group (`aa-cis-dev-sg-rds`). `LatestRestorableTime` trails now by about
  5 minutes.
- Drill on 2026-10-17: restore started 08:21:59Z, available 08:39:17Z, checked 08:43:37Z, about **22 minutes** end to
  end against the Dev target RTO < 1 h (C1.2). 148/148 tables, migration heads equal; 18 Booking and 25 shared rows
  differed, all written after the restore point. Drill on 2026-10-24 (S249): restore 21 min 20 s, 164/164 tables,
  migration heads equal.
- Cost: a `db.t4g.micro` for under an hour, well under 1 USD.
- Since S248 (AA-829) the private host **`db.dev.internal`** exists: a Route 53 CNAME (TTL 60 s, private zone
  `dev.internal`, VPC only) to the RDS endpoint (`accounts/aa365/db_dns.tf` in AA-CIS-Infra). Since the AA-829 DSN
  switch (2026-10-23, 7/7 secrets, services restarted and verified) every DSN secret (master, `db-migrator`,
  `rds-cis-app`, `rds-app-user`, Booking, TripPlanner, CRM) names that host. Pointing the apps at another instance =
  changing that one record, not seven secrets. Step R0 below still checks it before a cut-over.

## Preconditions

- Access: profile `aa365-sso` (Identity Center session; renew with `aws sso login --sso-session aa-mgmt-sso --no-browser`; `aa365-admin` with MFA is the fallback).
- The temporary instance name is free: `aa-cis-dev-db-drill-<yyyymmdd>`.
- For the cross-region copy (us-west-2), see [Restore from the cross-region copy](#restore-from-the-cross-region-copy).

```bash
aws sts get-caller-identity --profile aa365-sso
```

Expected: the acc2 account from the [account map](../../onboarding.md#account-map).

## Steps

1. Read the restore window (read-only).

   ```bash
   aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db --profile aa365-sso --region us-west-1 --query "DBInstances[0].{latest:LatestRestorableTime,retention:BackupRetentionPeriod,sng:DBSubnetGroup.DBSubnetGroupName,pg:DBParameterGroups[0].DBParameterGroupName}" --output table
   ```

   Expected: retention 14; the restore time you want is inside the last 14 days and before `latest`.
   Rollback: none - read-only.

2. Look up the RDS security group ID (IDs stay out of docs).

   ```bash
   SG=$(aws ec2 describe-security-groups --filters Name=group-name,Values=aa-cis-dev-sg-rds --profile aa365-sso --region us-west-1 --query "SecurityGroups[0].GroupId" --output text)
   ```

   Expected: `$SG` starts with `sg-`.
   Rollback: none - read-only.

3. Restore to a new instance. Use `--restore-time <ISO-8601 UTC>` for an exact point, or
   `--use-latest-restorable-time`.

   ```bash
   aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier aa-cis-dev-db --target-db-instance-identifier aa-cis-dev-db-drill-<yyyymmdd> --use-latest-restorable-time --db-instance-class db.t4g.micro --db-subnet-group-name aa-cis-dev-db-subnet-group --vpc-security-group-ids $SG --db-parameter-group-name aa-cis-dev-pg15 --no-publicly-accessible --no-multi-az --no-deletion-protection --tags Key=App,Value=shared Key=Environment,Value=dev Key=Purpose,Value=restore-drill --profile aa365-sso --region us-west-1 --query "DBInstance.DBInstanceStatus" --output text # WRITE
   aws rds wait db-instance-available --db-instance-identifier aa-cis-dev-db-drill-<yyyymmdd> --profile aa365-sso --region us-west-1
   ```

   Expected: `creating`, then the wait returns (about 17 minutes in the drill). Note both times for the RTO.
   The S241 drill used the same settings (micro class, same subnet group and security group); this exact command
   line was written from them on 2026-10-19 and has not been pasted as-is yet. Tags follow DM-10.1 (`App` +
   the existing `Environment`, same values as the source instance).
   Verify: `aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db-drill-<yyyymmdd> --profile aa365-sso --region us-west-1 --query "DBInstances[0].[DBInstanceStatus,Endpoint.Address]" --output text`
   shows `available` and an endpoint.
   Rollback: step 5 (delete the copy).

4. Compare the copy with the source, per schema: table count, row count per table, latest
   `shared.schema_versions`. Run the comparison as a reviewed **read-only** `db/scripts/` file through
   [DB Migrate run-script](db-migrate.md). The migrator task reads the master DSN; the script connects a second time
   with the same credentials and the drill host. The S249 drill ran it this way (`db/scripts/s249_drill_compare.py`,
   run 39991070753).
   - Do not use [ECS exec](ecs-exec-s3-mediated.md) for this. Since X1 S19 (live since 2026-10-19) the CIS task role
     cannot read the master secret, and `cis_app` cannot read `booking.*` / `tripplanner.*`. The S241 drill script
     (`docs/audits/2026-10-17-S241-restore-drill/drill_check.py`) used that older path and no longer works.

   Expected: equal table counts, equal migration heads, row differences only in tables written after the restore point.
   Verify: save the JSON output in `docs/audits/<date>-S<nnn>-restore-drill/` (DM-8.10, C7.2b).
   Rollback: none - read-only.

5. Delete the temporary instance (no final snapshot; it is a copy).

   ```bash
   aws rds delete-db-instance --db-instance-identifier aa-cis-dev-db-drill-<yyyymmdd> --skip-final-snapshot --delete-automated-backups --profile aa365-sso --region us-west-1 --query "DBInstance.DBInstanceStatus" --output text # WRITE
   aws rds wait db-instance-deleted --db-instance-identifier aa-cis-dev-db-drill-<yyyymmdd> --profile aa365-sso --region us-west-1
   ```

   Expected: `deleting`, then the wait returns.
   Verify: `aws rds describe-db-instances --profile aa365-sso --region us-west-1 --query "DBInstances[].DBInstanceIdentifier" --output text`
   lists only `aa-cis-dev-db`.
   Rollback: none (it was a copy). Double-check the identifier before running: never the source name.

## Restore from the cross-region copy

Since AA-1269 (S309, tech lead decision D7) AWS Backup copies the instance to **us-west-2** once a week (Sunday 05:00
UTC; vault `aa-cis-dev-rds-dr-copy`, each copy kept 14 days, so two copies; AA-CIS-Infra
`accounts/aa365/rds_backup_dr.tf`). Use this section for the drill of that copy (once after the first copy, then when
the procedure changes) and, after a loss of us-west-1, as the first half of a region recovery. It restores the newest
copy into a temporary instance in us-west-2, counts the rows of a few tables and deletes everything it created.

What the copy cannot give back yet: it is a byte copy of the database, and two kinds of column in it are ciphertext
whose keys exist only in us-west-1 (no multi-Region KMS key): every CRM personal field (per-tenant data keys in
`crm.tenant_key.wrapped_dek`, wrapped by the CRM data key, AA-CIS-Infra `modules/environment/crm_data.tf`) and the
Booking supplier bank accounts (the `booking_supplier_bank` key). While KMS in us-west-1 answers, a restored copy reads
in full. After the loss of the whole region, the restored database opens and the plaintext schemas are there, but no
CRM client field and no supplier bank account can be decrypted, so the copy guards against losing the plaintext data
only. The drill below counts rows and cannot show this. Closing it needs multi-Region replica keys and a re-wrap of the
data keys (follow-up for the tech lead before the prod DM-9.6 target; AA-CIS-Infra implementation note AA-1269).

Why a public endpoint: us-west-2 has no VPC of ours, and neither the operator's shell nor the us-west-1 VPC has a
network path to a private subnet there. The drill instance gets one security group that admits only the operator's
own address (/32) on 5432, TLS is forced (`rds.force_ssl` = 1 on the default `postgres15` parameter group), the master
password is a new one RDS generates and keeps in Secrets Manager in us-west-2 (never the live one), and the instance
lives under an hour. A person with the console can use a CloudShell VPC environment in the default VPC instead
(private, `--no-publicly-accessible`, the default security group); the steps below are the CLI path.

Preconditions: profile `aa365-sso`; the copy vault exists (AA-CIS-Infra applied with `rds_backup_dr_enabled = true`);
the shell has `psql` (15 or later). Never paste a password or a row into a log; the checks print counts only.

C0. Find the newest copy and its age (read-only).

   ```bash
   aws backup list-recovery-points-by-backup-vault --backup-vault-name aa-cis-dev-rds-dr-copy --profile aa365-sso --region us-west-2 --query "reverse(sort_by(RecoveryPoints[?Status=='COMPLETED'],&CreationDate))[].[CreationDate,RecoveryPointArn]" --output text
   ```

   Expected: one to three lines; the first `CreationDate` is less than 8 days old (the AA-1269 Done-when) and its ARN is
   an RDS snapshot ARN in us-west-2 (`...:snapshot:awsbackup:copyjob-...`). Set `SNAP=<that ARN>`.
   Nothing listed or an older first line: read the job in the AWS Backup console (Jobs, us-west-1) and the
   `aa-sec-dev-rds-dr-failed` mail, fix the cause, then [re-run the missed weekly copy](#re-run-a-missed-weekly-copy).
   Rollback: none - read-only.

C1. Make the temporary security group in the default VPC of us-west-2. `MYIP` is the public address the shell leaves
   from (with a VPN on, the VPN's exit address).

   ```bash
   VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --profile aa365-sso --region us-west-2 --query "Vpcs[0].VpcId" --output text)
   MYIP=$(curl -s https://checkip.amazonaws.com)
   SG=$(aws ec2 create-security-group --group-name aa-cis-dev-db-drdrill-<yyyymmdd> --description "AA-1269 restore drill, delete after the drill" --vpc-id $VPC --tag-specifications "ResourceType=security-group,Tags=[{Key=App,Value=shared},{Key=Environment,Value=dev},{Key=Purpose,Value=restore-drill}]" --profile aa365-sso --region us-west-2 --query GroupId --output text) # WRITE
   aws ec2 authorize-security-group-ingress --group-id $SG --protocol tcp --port 5432 --cidr $MYIP/32 --profile aa365-sso --region us-west-2 # WRITE
   ```

   Expected: `$VPC` starts with `vpc-`, `$SG` with `sg-`; the ingress call prints `"Return": true`.
   Rollback: step C5.

C2. Restore the copy into a new instance (note the start time for the RTO).

   ```bash
   aws rds restore-db-instance-from-db-snapshot --db-instance-identifier aa-cis-dev-db-drdrill-<yyyymmdd> --db-snapshot-identifier $SNAP --db-instance-class db.t4g.micro --vpc-security-group-ids $SG --publicly-accessible --no-multi-az --no-deletion-protection --tags Key=App,Value=shared Key=Environment,Value=dev Key=Purpose,Value=restore-drill --profile aa365-sso --region us-west-2 --query "DBInstance.DBInstanceStatus" --output text # WRITE
   aws rds wait db-instance-available --db-instance-identifier aa-cis-dev-db-drdrill-<yyyymmdd> --profile aa365-sso --region us-west-2
   ```

   Expected: `creating`, then the wait returns (the us-west-1 PITR drills took about 17-21 minutes). No subnet group is
   named, so RDS uses the default VPC's subnets; no parameter group, so `default.postgres15`. If RDS refuses the AWS
   Backup snapshot, restore it from the AWS Backup console (vault `aa-cis-dev-rds-dr-copy`, Restore, same settings).
   Rollback: step C5.

C3. Give the copy its own master password, kept by RDS in Secrets Manager in us-west-2 (the restored instance would
   otherwise keep the live password of the snapshot's day).

   ```bash
   aws rds modify-db-instance --db-instance-identifier aa-cis-dev-db-drdrill-<yyyymmdd> --manage-master-user-password --apply-immediately --profile aa365-sso --region us-west-2 --query "DBInstance.DBInstanceIdentifier" --output text # WRITE
   aws rds wait db-instance-available --db-instance-identifier aa-cis-dev-db-drdrill-<yyyymmdd> --profile aa365-sso --region us-west-2
   read -r HOST DBN DBU SECRET <<<"$(aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db-drdrill-<yyyymmdd> --profile aa365-sso --region us-west-2 --query "DBInstances[0].[Endpoint.Address,DBName,MasterUsername,MasterUserSecret.SecretArn]" --output text)"
   ```

   Expected: `$SECRET` is a Secrets Manager ARN in us-west-2 and `$HOST` ends in `.rds.amazonaws.com`.
   Rollback: step C5 (deleting the instance deletes this secret too).

C4. Count rows of a few tables, one per app, and read the migration heads (read-only; counts only).

   ```bash
   PGPASSWORD=$(aws secretsmanager get-secret-value --secret-id "$SECRET" --profile aa365-sso --region us-west-2 --query SecretString --output text | python3 -c "import json,sys;print(json.load(sys.stdin)['password'])") psql "host=$HOST port=5432 dbname=$DBN user=$DBU sslmode=require" -X -A -F ' ' -c "SELECT 'shared.schema_versions' AS t, count(*) AS n FROM shared.schema_versions UNION ALL SELECT 'silver_aa_internal.raw_tours', count(*) FROM silver_aa_internal.raw_tours UNION ALL SELECT 'gold_aa_internal.published_tours', count(*) FROM gold_aa_internal.published_tours UNION ALL SELECT 'booking.audit_logs', count(*) FROM booking.audit_logs UNION ALL SELECT 'crm.fx_rate_platform', count(*) FROM crm.fx_rate_platform" -c "SELECT version, applied_at FROM shared.schema_versions ORDER BY applied_at DESC LIMIT 4"
   ```

   Expected: five counts, each above 0 and near the `~N rows` estimate of the same table in
   [the schema reference](../../architecture/db-schema-reference.md) (estimates as of its Verified line; small
   differences are rows written since); the newest `applied_at` is not after the copy's `CreationDate` of C0, and the
   heads are at or below the latest migration per owner on the schema reference's Verified line. A permission error on
   one table: note it and count the others (the master login read every schema in the us-west-1 drills).
   Keep to these tables: the master login has no `BYPASSRLS`, so a table with RLS on + FORCE whose policies need
   `app.tenant_id` (for example `crm.tenant`) reads **0 rows, without an error**, on a good copy. The five above either
   have no RLS (`shared.schema_versions`, `booking.audit_logs`, `crm.fx_rate_platform`) or a `USING true` policy for
   `cis_owner`, a role of the master (`raw_tours`, `published_tours`); check the "RLS on" and policy lines of any table
   you swap in.
   Verify: save the output, the C0 line (date only, no ARN), the C2 start, available and checked times and the RTO
   in `docs/audits/<date>-S<nnn>-dr-copy-restore-drill/` (DM-8.10, C7.2b).
   Rollback: none - read-only.

C5. Delete everything the drill made: the instance (no final snapshot; it is a copy), then the security group.

   ```bash
   aws rds delete-db-instance --db-instance-identifier aa-cis-dev-db-drdrill-<yyyymmdd> --skip-final-snapshot --delete-automated-backups --profile aa365-sso --region us-west-2 --query "DBInstance.DBInstanceStatus" --output text # WRITE
   aws rds wait db-instance-deleted --db-instance-identifier aa-cis-dev-db-drdrill-<yyyymmdd> --profile aa365-sso --region us-west-2
   aws ec2 delete-security-group --group-id $SG --profile aa365-sso --region us-west-2 # WRITE
   ```

   Expected: `deleting`, the wait returns, the group delete prints nothing.
   Verify: `aws rds describe-db-instances --profile aa365-sso --region us-west-2 --query "DBInstances[].DBInstanceIdentifier" --output text`
   prints nothing; `aws ec2 describe-security-groups --filters Name=group-name,Values=aa-cis-dev-db-drdrill-* --profile aa365-sso --region us-west-2 --query "length(SecurityGroups)"`
   prints 0; `aws backup list-recovery-points-by-backup-vault --backup-vault-name aa-cis-dev-rds-dr-copy --profile aa365-sso --region us-west-2 --query "length(RecoveryPoints)"`
   still prints the C0 count (the drill never deletes a copy).
   Rollback: none (it was a copy). Double-check the identifier: the drill name, never `aa-cis-dev-db`, and the region
   us-west-2.

## Re-run a missed weekly copy

Use when the `aa-sec-dev-rds-dr-failed` mail arrived (the weekly snapshot or its copy failed, was aborted or expired)
or C0 shows no copy younger than 8 days. The previous copy (at most 14 days old) is still in us-west-2 meanwhile.
AWS Backup has no "run the plan now": an on-demand backup job does **not** run the plan's copy action, so the two
steps are started by hand, each with the same lifecycle as the plan. Never leave out `--lifecycle`: a recovery point
without one is kept forever, above the backup ceiling (DM-9.7) that the guard enforces only on plans. Fix the cause
named in the failed job first (AWS Backup console, Jobs, us-west-1, the job id in the mail), or the re-run fails the
same way.

W1. Look up the ARNs (read-only; IDs stay out of docs).

   ```bash
   DB=$(aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db --profile aa365-sso --region us-west-1 --query "DBInstances[0].DBInstanceArn" --output text)
   ROLE=$(aws iam get-role --role-name aa-cis-dev-rds-dr-backup --profile aa365-sso --region us-west-1 --query Role.Arn --output text)
   DEST=$(aws backup describe-backup-vault --backup-vault-name aa-cis-dev-rds-dr-copy --profile aa365-sso --region us-west-2 --query BackupVaultArn --output text)
   ```

   Expected: `$DB` is the `...:db:aa-cis-dev-db` ARN in us-west-1, `$ROLE` ends in `role/aa-cis-dev-rds-dr-backup`,
   `$DEST` ends in `backup-vault:aa-cis-dev-rds-dr-copy` in us-west-2.
   Rollback: none - read-only.

W2. Take the snapshot into the source vault, kept 1 day like the plan's rule (it only feeds the copy).

   ```bash
   JOB=$(aws backup start-backup-job --backup-vault-name aa-cis-dev-rds-dr-source --resource-arn $DB --iam-role-arn $ROLE --lifecycle DeleteAfterDays=1 --profile aa365-sso --region us-west-1 --query BackupJobId --output text) # WRITE
   aws backup describe-backup-job --backup-job-id $JOB --profile aa365-sso --region us-west-1 --query "[State,RecoveryPointArn,StatusMessage]" --output text
   ```

   Expected: run the `describe-backup-job` line again every few minutes until `State` is `COMPLETED` (about 5-15
   minutes; a single-AZ instance pauses I/O for a moment at the start). Then set `RP=<the RecoveryPointArn>` (an
   `...:snapshot:awsbackup:job-...` ARN). `FAILED` or `ABORTED`: read `StatusMessage`, fix, start again.
   Rollback: none needed; the point expires after 1 day on its own.

W3. Copy it to us-west-2, kept 14 days like the plan's copy action.

   ```bash
   COPY=$(aws backup start-copy-job --recovery-point-arn $RP --source-backup-vault-name aa-cis-dev-rds-dr-source --destination-backup-vault-arn $DEST --iam-role-arn $ROLE --lifecycle DeleteAfterDays=14 --profile aa365-sso --region us-west-1 --query CopyJobId --output text) # WRITE
   aws backup describe-copy-job --copy-job-id $COPY --profile aa365-sso --region us-west-1 --query "CopyJob.[State,DestinationRecoveryPointArn,StatusMessage]" --output text
   ```

   Expected: run the `describe-copy-job` line again every few minutes until `State` is `COMPLETED` (the first copy is
   a full one; later ones are incremental). `FAILED`: read `StatusMessage`; the mail of the failure rule arrives too.
   Rollback: none needed; the copy expires after 14 days on its own (a person may delete it earlier from the vault).

W4. Verify with [C0](#restore-from-the-cross-region-copy): the first line is now today's copy. Note the re-run (date,
   cause, job ids) in the session log.

## Repoint db.dev.internal after a restore

Use only when a restored instance must **take over** from `aa-cis-dev-db` (every owner agreed, DM-9.4). A drill copy is
never repointed outside a drill. Tested 2026-10-24 (S249 drill: repoint to the copy and back, 4 services redeployed each way,
no Terraform drift afterwards). If the restored copy predates a migration a service requires, that service reports
`not_ready` until the migration is re-applied with DB Migrate (readiness check, seen in the S249 drill).

Preconditions: the AA-829 DSN switch is applied (R0); the restored instance is `available` and step 4 passed against
it; every job table is idle
(`shared.job`, `booking.job`, `crm.job`; DM-11.4); an MFA session; a local checkout of AA-CIS-Infra `main`, pulled
(apply from `main`, never from a branch). No CI **Terraform Apply** may run while the override is set (it would point
the name back to the old instance): tell the team before step R2.

R0. Check that the apps connect by name. In the CIS api container (ECS exec, [pattern](ecs-exec-s3-mediated.md)):

   ```bash
   python3 -c "import os,urllib.parse;print(urllib.parse.urlsplit(os.environ['DATABASE_URL']).hostname)"
   ```

   Expected: `db.dev.internal` (repeat in the Booking api container). Anything else: the switch is not applied and R2
   would move no app; apply the AA-829 switch first (every owner's go), or stop and repoint the secrets instead.
   Rollback: none - read-only.

R1. Read the restored instance's address (bare hostname, no port).

   ```bash
   aws rds describe-db-instances --db-instance-identifier <restored-id> --profile aa365-sso --region us-west-1 --query "DBInstances[0].Endpoint.Address" --output text
   ```

   Expected: a hostname ending in `.rds.amazonaws.com`.
   Rollback: none - read-only.

R2. Point the CNAME at it: a targeted local apply with the override (the variable validation refuses a scheme or a
   port).

   ```bash
   bash -c 'cd /home/nghiep/projects/AA-Ecosys/infra/AA-CIS-Infra/accounts/aa365 && C=$(aws configure export-credentials --profile aa365-sso --format env-no-export </dev/null) ; grep -q "^AWS_ACCESS_KEY_ID=" <<<"$C" || exit 1 ; env -u AWS_PROFILE $(tr "\n" " " <<<"$C") terraform apply -target=aws_route53_record.db -var db_dns_target_override=<address-from-R1>' # WRITE
   ```

   Expected: the plan shows only `aws_route53_record.db` updated in place (its `records`), 0 to add, 0 to destroy.
   Verify: `aws route53 list-hosted-zones-by-name --dns-name dev.internal --max-items 1 --profile aa365-sso --region us-west-1 --query "HostedZones[0].Id" --output text`, then
   `aws route53 list-resource-record-sets --hosted-zone-id <zone-id> --profile aa365-sso --region us-west-1 --query "ResourceRecordSets[?Name=='db.dev.internal.'].ResourceRecords[0].Value" --output text`
   prints the R1 address.
   Rollback: the same command without `-var db_dns_target_override=...` points the name back to `aa-cis-dev-db`.

R3. Move the open connections. New connections follow within the 60 s TTL; pooled ones stay on the old instance until
   they are recycled. With the tech lead's go, force a new deployment of each running ECS service (CIS api + worker, Booking,
   CRM) and let the TripPlanner Lambdas cycle; then check CIS `/health/ready` and Booking `/booking/health`, and run
   [DB Migrate](db-migrate.md) `check` to see the restored instance's migration heads.
   Rollback: R2 rollback, then the same redeploys.

R4. Make it permanent before the next CI apply. Never leave the override only on a laptop.

   **Default: keep the override and record it in the Infra repo by PR** (`db_dns_target_override` = the R1 address
   in `accounts/aa365/terraform.tfvars`), so a CI apply keeps the name on the restored instance.

   Only after a drill has tested it: bring the restored instance under Terraform. Renaming alone does not work: the
   state of `module.rds.aws_db_instance.main` is keyed by the instance's resource id, so Terraform keeps tracking the
   OLD instance and the next plan tries to rename it back (and the CI plan guard refuses `aws_db_instance` changes
   anyway). Do it in a local MFA session: rename the old instance away and the restored one to `aa-cis-dev-db` (AWS
   CLI), `terraform state rm module.rds.aws_db_instance.main`, then
   `terraform import module.rds.aws_db_instance.main aa-cis-dev-db`; the next plan must show no replace of the instance
   before a PR removes the override. (An import in CI would need `allow_guarded`.)

   The DSN secrets do not change: after the AA-829 switch they name `db.dev.internal`. DB Migrate `set-password` keeps
   working because the master secret and every role secret name the same host.

## Verify the result

- The evidence folder holds the compare JSON, the start, available and checked times, and the RTO against < 1 h.
- No `aa-cis-dev-db-drill-*` instance is left running.
- AA-829 gets a comment with the numbers; the [drills index](../drills/README.md) gets a row.

## Roll back or abort

- At any point, step 5 removes the copy. The source instance is never written by this runbook.

## Escalation

- A drill that fails (missing tables, migration head mismatch, RTO over 1 h) is a SEV3 finding with an issue. A real
  data loss is SEV1: [incident response](../incident-response.md).

## Tested log

| Date | Where | By | Evidence | Result |
|---|---|---|---|---|
| 2026-10-17 | drill (Dev acc2) | Claude Code (main session) + tech lead | `docs/audits/2026-10-17-S241-restore-drill/`, S241 decisions D-10, AA-829 comment | pass, ~22 min |
| 2026-12-10 | drill DRL-02 (Dev acc2) | Claude Code (main session) | [`audits/2026-12-10-S310-core-drills/drl-02-restore.md`](../../audits/2026-12-10-S310-core-drills/drl-02-restore.md) | pass: available 14 min 26 s, RTO 17 min 16 s, 491/491 tables; runbook active (S309 decision D3) |
| 2026-10-24 | drill (Dev acc2) incl. repoint R0–R3 and back | Claude Code (main session), approved by the tech lead | `docs/audits/2026-10-24-S249-restore-drill/` | pass, restore 21 min 20 s |
| 2026-10-19 | dev-acc2, step 1 only | Claude Code | `docs/audits/2026-10-19-S243-ops-runbooks/readonly-checks.md` | read-only |
