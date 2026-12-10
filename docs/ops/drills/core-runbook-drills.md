---
id: OPS-03-core-drills
title: Core runbook drills
description: The drill of each of the six core runbooks (rollback, database restore, DB Migrate, break-glass, secret rotation, incident handling) and of the cross-region copy restore, with expected output, stop conditions, evidence and the switch to active.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-10
review_every_days: 90
related: [OPS-03-drills, OPS-01, OPS-02-ecs, OPS-03-pitr, OPS-05-db-migrate, OPS-10, SEC-02-rotation, OPS-04, AA-1272, AA-1269]
---

# Core runbook drills

> [!WARNING]
> UNTESTED - written on 2026-12-10 from the runbooks; the first run of each drill is its test.

Since the tech lead's decision D3 (S309) a core runbook becomes `status: active` when its drill passes on Dev, instead
of after a read by the tech lead. This page holds the step list of each drill. The plan, the state and the evidence
link of every drill live in [`drills.yaml`](drills.yaml) and show in the generated core drill table of the
[drill index](README.md#core-runbook-drills); the operations index shows the result per runbook.

## Rules for every drill

- **Who runs it.** The orchestrating agent (main session) runs the steps marked agent; a lane never does (no AWS
  write, no workflow dispatch). Steps marked tech lead need the tech lead at the keyboard (MFA code or console).
- **Account first.** Every drill starts with `aws sts get-caller-identity --profile aa365-sso`; the output must show
  the acc2 account of the [account map](../../onboarding.md#account-map). Any other account: stop.
- **One thing at a time.** No drill while a deploy of the wave is running or a Migration Apply run is in progress
  (a CIS restart during another app's deploy turned that deploy red, lesson S297). Run the drills one after another.
- **Times in UTC**, read from `date -u +%FT%TZ` before and after each write step; the difference is the drill's time.
- **Stop conditions.** Each drill lists them. On a stop: run the drill's undo line, record the drill as `failed`
  with the reason (below), and do not switch the runbook. A stop is a finding, not a failure of the person.
- **Evidence** goes to `docs/audits/<run date>-S<nnn>-core-drills/drl-<nn>-<slug>.md` (DRL-07 has its own folder):
  one table, one row per step: step, time, the command as run, the output in short, pass or stop. Public repo: never
  paste an account ID, an ARN, a security-group or VPC ID, an RDS endpoint, a version id of a secret or any secret
  value; write `<arn>`, `<sg-id>` instead. Counts, revision numbers, short SHAs and run ids are fine.
- **Cost.** 0 USD except DRL-02 and DRL-07: one `db.t4g.micro` for under an hour each (well under 1 USD).

## When a drill passes: switch the runbook to active

In one root PR after the drill (the drill table check refuses half of it):

1. The runbook front-matter: `status: active`, `last_tested: <run date>`, `tested_where: drill`,
   `tested_evidence: "<evidence path> (<what ran>)"`.
2. The runbook body: replace the UNTESTED or partly-tested warning under the H1 with one line naming the drill date
   and the evidence, and add a row to its **Tested log** (date, `drill`, `Claude Code` or the tech lead, evidence
   link, result with the measured time).
3. [`drills.yaml`](drills.yaml): the drill's `state: passed`, `last_run`, `result` (one line with the time),
   `evidence` (the path, which must exist); drop `planned` and `evidence_plan`.
4. A row in the history table of the [drill index](README.md) (date, drill, runbook, result, time, evidence).
5. `python3 tools/ops/drill_table.py render --write`, then `python3 tools/ops/drill_table.py check` (exit 0).

A failed drill: `state: failed`, `last_run`, `result` (what stopped it), `evidence`; the runbook stays `draft`; the
finding becomes an issue after the tech lead is asked (Linear rule). Fix the runbook, re-plan the drill
(`state: planned`, a new `planned` date).

## DRL-01 Roll back an ECS service

Runbook: [rollback-ecs](../runbooks/rollback-ecs.md). Target: the Booking staff admin `aa-booking-dev-admin` (a
frontend: no job table, no customer data). The three APIs already roll back by themselves after a red check
(drilled 2026-11-28); this drill proves the hand path with the helper. Time target: back in 10 minutes, forward in 10.

1. Account and the running build (read-only).

   ```bash
   aws sts get-caller-identity --profile aa365-sso
   bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --list
   curl -s https://booking.lumiguides.it.com/api/healthz
   ```

   Expected: `running: aa-booking-dev-admin:<current-revision> ... rollout COMPLETED deployments 1`; the health
   answer's `sha` equals the running image tag. Write down `<current-revision>` and the SHA: they are the way back.
   Stop: rollout `IN_PROGRESS` or `FAILED`, or more than one deployment (a deploy is running): wait and start again.

2. Dry run to the previous build (read-only).

   ```bash
   bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --previous
   ```

   Expected: `target: aa-booking-dev-admin:<revision> image tag <older-sha>`, the image is still in ECR,
   `config: same environment names and secret references`, `DRY RUN: nothing changed`.
   Stop: `ERROR` (no older build, image expired) or a `CONFIG DIFF` nobody can explain: record the drill as failed
   with the line, change nothing.

3. Roll back.

   ```bash
   bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --previous --apply # WRITE
   curl -s https://booking.lumiguides.it.com/api/healthz
   ```

   Expected: `DONE: aa-booking-dev-admin on aa-booking-dev-admin:<revision> (<older-sha>) in <n> s.`; `sha` in the
   health answer is the older SHA. `<n>` is the rollback time.
   Stop: the helper exits 1 (verify failed) or `<n>` passes 600 s: run step 4 at once.

4. Forward again to the revision of step 1.

   ```bash
   bash tools/ops/ecs_rollback.sh aa-booking-dev-admin --to <current-revision> --apply # WRITE
   aws ecs describe-services --cluster aa-cis-dev-cluster --services aa-booking-dev-admin --profile aa365-sso --region us-west-1 --query "services[0].[taskDefinition,deployments[0].rolloutState,length(deployments)]" --output text
   ```

   Expected: `DONE ... (<sha of step 1>)`; the describe line ends in `:<current-revision>`, `COMPLETED`, `1`; the
   health `sha` is the SHA of step 1.
   Stop: anything else: the service is on a wrong build; tell the tech lead (SEV3 on Dev) and roll forward by
   dispatching the app's Deploy Admin Dev from `main`.

Pass: steps 1 to 4 as expected, both times under 10 minutes. Activation: [rollback-ecs](../runbooks/rollback-ecs.md).

## DRL-02 Restore the database to a point in time

Runbook: [restore-rds-pitr](../runbooks/restore-rds-pitr.md) steps 1 to 5. Time target: the copy is available and
compared within 1 hour (C1.2). The compare runs the reviewed read-only script `db/scripts/s249_drill_compare.py` of
AA-CIS-Infra through DB Migrate run-script. That script looks for the copy under the name
`aa-cis-dev-db-drill-20261023` (the S249 drill name), so this drill reuses that name; a script that takes the name as
an input is a follow-up in AA-CIS-Infra.

1. Account, restore window, no copy left from earlier (read-only).

   ```bash
   aws sts get-caller-identity --profile aa365-sso
   aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db --profile aa365-sso --region us-west-1 --query "DBInstances[0].{latest:LatestRestorableTime,retention:BackupRetentionPeriod}" --output table
   aws rds describe-db-instances --profile aa365-sso --region us-west-1 --query "DBInstances[].DBInstanceIdentifier" --output text
   ```

   Expected: retention 14; `latest` a few minutes old; the list holds `aa-cis-dev-db` and no `aa-cis-dev-db-drill-*`.
   Stop: a drill instance still exists: delete it first (runbook step 5), then start again.

2. The security group, then the restore (note the time before the first line: T0).

   ```bash
   SG=$(aws ec2 describe-security-groups --filters Name=group-name,Values=aa-cis-dev-sg-rds --profile aa365-sso --region us-west-1 --query "SecurityGroups[0].GroupId" --output text)
   aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier aa-cis-dev-db --target-db-instance-identifier aa-cis-dev-db-drill-20261023 --use-latest-restorable-time --db-instance-class db.t4g.micro --db-subnet-group-name aa-cis-dev-db-subnet-group --vpc-security-group-ids $SG --db-parameter-group-name aa-cis-dev-pg15 --no-publicly-accessible --no-multi-az --no-deletion-protection --tags Key=App,Value=shared Key=Environment,Value=dev Key=Purpose,Value=restore-drill --profile aa365-sso --region us-west-1 --query "DBInstance.DBInstanceStatus" --output text # WRITE
   aws rds wait db-instance-available --db-instance-identifier aa-cis-dev-db-drill-20261023 --profile aa365-sso --region us-west-1
   ```

   Expected: `$SG` starts with `sg-`; `creating`; the wait returns in about 17 to 21 minutes (T1).
   Stop: the restore call fails, or the wait gives up: run step 4, record failed.

3. Compare the copy with the live instance (read-only, master login inside the migrator task).

   ```bash
   gh workflow run db-migrate.yml --repo AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f environment=dev -f mode=run-script -f script=db/scripts/s249_drill_compare.py
   gh run watch -R AdventureAsia365-Ecosys/AA-CIS-Infra $(gh run list -R AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml -L 1 --json databaseId --jq '.[0].databaseId')
   ```

   Expected: the job is green; its `SCRIPT {...}` line shows `tables_live` equal to `tables_drill` and the same
   `heads_live` and `heads_drill`; every `SCRIPT schema` line has `missing_in_drill` 0; the `diff_tables` are tables
   written after the restore point (job, log and ledger tables), each a small difference. Time T2 when the job ends.
   Stop: a missing table, different migration heads, or a red job: run step 4, record failed with the lines. The
   script's master-login helper changed on 2026-11-28 (RDS-managed master password) and has not run since: a login
   error here is a script finding for AA-CIS-Infra, not a restore failure; still run step 4.

4. Delete the copy (always, also after a stop).

   ```bash
   aws rds delete-db-instance --db-instance-identifier aa-cis-dev-db-drill-20261023 --skip-final-snapshot --delete-automated-backups --profile aa365-sso --region us-west-1 --query "DBInstance.DBInstanceStatus" --output text # WRITE
   aws rds wait db-instance-deleted --db-instance-identifier aa-cis-dev-db-drill-20261023 --profile aa365-sso --region us-west-1
   aws rds describe-db-instances --profile aa365-sso --region us-west-1 --query "DBInstances[].DBInstanceIdentifier" --output text
   ```

   Expected: `deleting`, the wait returns, the list holds only `aa-cis-dev-db`. Double-check the identifier before the
   delete: the drill name, never `aa-cis-dev-db`.

Pass: steps 1 to 4 as expected and T2 - T0 under 1 hour. Evidence: the times, the RTO, the `SCRIPT` lines (counts
and table names only). Activation: [restore-rds-pitr](../runbooks/restore-rds-pitr.md).

## DRL-03 Run DB Migrate

Runbook: [DB Migrate](../runbooks/db-migrate.md). Proves the read-only `check`, the master path of `run-script` and,
through DRL-05, the `set-password` write; a migration `apply` is proved by the wave's own migrations (Migration Apply
or DB Migrate) and is not forced here.

1. No DB Migrate run in progress; the newest Booking migration file on Infra `main` (read-only).

   ```bash
   gh auth status
   gh run list -R AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml -L 3
   gh api "repos/AdventureAsia365-Ecosys/AA-CIS-Infra/contents/db/migrations/booking?ref=main" --jq '.[].name' | sort | tail -1
   ```

   Expected: logged in; no run `in_progress` or `queued`; one file name `<newest-booking-file>`.
   Stop: a run in progress: wait for it.

2. Check that file (changes nothing).

   ```bash
   gh workflow run db-migrate.yml --repo AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f environment=dev -f mode=check -f migration=booking/<newest-booking-file>
   gh run watch -R AdventureAsia365-Ecosys/AA-CIS-Infra $(gh run list -R AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml -L 1 --json databaseId --jq '.[0].databaseId')
   ```

   Expected: green; the log says the version is already applied and reports each owner job table (`shared.job`,
   `booking.job`, `crm.job`) with its queued and running counts.
   Stop: red, or the version reported as not applied (the file is new: leave it to Migration Apply): record failed.

3. Run the read-only smoke script as the master.

   ```bash
   gh workflow run db-migrate.yml --repo AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f environment=dev -f mode=run-script -f script=db/scripts/session_info.py
   gh run watch -R AdventureAsia365-Ecosys/AA-CIS-Infra $(gh run list -R AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml -L 1 --json databaseId --jq '.[0].databaseId')
   ```

   Expected: green; `MIGRATE master login: aa_cis_admin (in-task RDS-managed secret of aa-cis-dev-db)`,
   `SCRIPT session_user=aa_cis_admin`, `SCRIPT application_name=db-migrate`, `SCRIPT lock_timeout=5s`,
   `SCRIPT statement_timeout=15min`.
   Stop: a login error (the master secret is out of step): stop, tell the tech lead (key ceremony step 1a fixes it).

4. The write step: DRL-05 steps 3 and 4 (set-password for `db_migrator`, then a `check` that logs in with the new
   password). Record their run ids in this drill's evidence too.

Pass: steps 1 to 3 green and DRL-05 passed. Activation: [DB Migrate](../runbooks/db-migrate.md) (after DRL-05).

## DRL-04 Use the break-glass admin

Runbook: [break-glass](../runbooks/break-glass.md) section A by the API path, then the rotation after a use
([secret rotation](../runbooks/secret-rotation.md) class 4). **The tech lead's MFA**: the break-glass secret admits
only the IAM-user profile `aa365-admin`, so the tech lead enters the MFA code at step 1 and stays for the drill. Every
read or write of the secret sends an alert e-mail and every token fires the alarm
`aa-identity-dev-breakglass-token-issued`: both are expected; tell the business owner nothing, it is a drill. Run
from a checkout of AA-CIS-Infra `main`, pulled.

1. Account with MFA (tech lead), the pool, the user disabled at rest (read-only).

   ```bash
   aws sts get-caller-identity --profile aa365-admin
   POOL=$(aws cognito-idp list-user-pools --max-results 20 --profile aa365-admin --region us-west-1 --query "UserPools[?Name=='aa-workforce-dev'].Id" --output text)
   aws cognito-idp admin-get-user --user-pool-id $POOL --username admin@adventure.asia --profile aa365-admin --region us-west-1 --query Enabled
   ```

   Expected: the acc2 account; `$POOL` set; `false`.
   Stop: `true` (someone left break-glass enabled): this is a SEV2 finding, not a drill: disable it (runbook step 5)
   and open the incident.

2. Enable, sign in with password and TOTP, revoke, sign out, disable: one command, fail-closed.

   ```bash
   python3 tools/identity/workforce_bootstrap.py --profile aa365-admin breakglass-verify # WRITE
   aws cloudwatch describe-alarms --alarm-names aa-identity-dev-breakglass-token-issued --profile aa365-sso --region us-west-1 --query "MetricAlarms[0].StateValue" --output text
   ```

   Expected: the claim summary with client `breakglass` and the groups `cis-admin` and `booking-admin`, then
   `breakglass-verify: OK`; the alarm reads `ALARM` within about 5 minutes; the secret-read alert e-mail arrives.
   Stop: exit 1 (a cleanup step failed): run the two close lines of runbook step 5 (`admin-user-global-sign-out`,
   `admin-disable-user`) at once; a client other than `breakglass` in the claims is SEV1.

3. Rotate the password and the TOTP seed after the use, then verify the new pair.

   ```bash
   python3 tools/identity/workforce_bootstrap.py --profile aa365-admin breakglass-init # WRITE
   python3 tools/identity/workforce_bootstrap.py --profile aa365-admin breakglass-verify # WRITE
   aws cognito-idp admin-get-user --user-pool-id $POOL --username admin@adventure.asia --profile aa365-admin --region us-west-1 --query Enabled
   ```

   Expected: `breakglass-init: done ...`, then `breakglass-verify: OK`; `Enabled` is `false`.
   Stop: either command exits 1: close lines of runbook step 5, then `breakglass-init` again.

4. Tech lead: open the secret in the Secrets Manager console and replace the TOTP entry in the authenticator with the
   new seed (the old one stopped working at step 3); optional: one sign-in through
   `https://aa-cis.lumiguides.it.com/api/auth/signin/cognito-breakglass` and the close of runbook step 5.

5. After about an hour: the alarm is back to `OK` (same describe line as step 2). Record the use in the session log:
   who, when, why (drill), closed when (ADR 0006 decision 11).

Pass: steps 1 to 3 as expected and the alarm back to `OK`. Not covered: sections B to E of the page (B and C are
written break-glass paths without a Dev drill, D is the [deploy-gate override](../runbooks/deploy-gate-override.md),
E the offline copy, rebuilt per its own steps). Activation: [break-glass](../runbooks/break-glass.md); its warning
names the sections the drill did not run.

## DRL-05 Rotate a database login

Runbook: [secret rotation](../runbooks/secret-rotation.md) class 2, with the pipe of the
[key ceremony](../runbooks/key-ceremony.md) group 1b. Target: `db_migrator` (secret `aa-cis/dev/db-migrator`): no app
service reads it, DB Migrate reads it per run, so nothing restarts. The value only passes through a pipe; nobody sees
it. This is one class on purpose: the full rotation stays with the key ceremony on the pilot data date (decision G3).

1. Account, no DB Migrate in progress, the current version (read-only).

   ```bash
   aws sts get-caller-identity --profile aa365-sso
   gh run list -R AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml -L 3
   aws secretsmanager describe-secret --secret-id aa-cis/dev/db-migrator --profile aa365-sso --region us-west-1 --query "[Name,LastChangedDate]" --output text
   PREV=$(aws secretsmanager list-secret-version-ids --secret-id aa-cis/dev/db-migrator --profile aa365-sso --region us-west-1 --query "Versions[?contains(VersionStages,'AWSCURRENT')].VersionId" --output text)
   ```

   Expected: acc2; no run in progress; the name and a date; `$PREV` set (keep it in the shell, not in the evidence).
   Stop: `AccessDeniedException` on the secret: repeat the drill with `--profile aa365-admin` (the tech lead's MFA)
   on the secret lines.

2. Write a new password into the DSN, through the pipe only (run from a root repo checkout).

   ```bash
   aws secretsmanager get-secret-value --secret-id aa-cis/dev/db-migrator --query SecretString --output text --profile aa365-sso --region us-west-1 | python3 tools/security/dsn_new_password.py | aws secretsmanager put-secret-value --secret-id aa-cis/dev/db-migrator --secret-string file:///dev/stdin --profile aa365-sso --region us-west-1 --query VersionId --output text # WRITE
   ```

   Expected: one new version id (do not paste it in the evidence); `NEW=<that id>` in the shell.
   Stop: an error from `dsn_new_password.py` (it names the problem, never the value): nothing was written.

3. Set the role's password from the secret (DB Migrate, master login), with a test login.

   ```bash
   gh workflow run db-migrate.yml --repo AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f environment=dev -f mode=set-password -f role=db_migrator # WRITE
   gh run watch -R AdventureAsia365-Ecosys/AA-CIS-Infra $(gh run list -R AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml -L 1 --json databaseId --jq '.[0].databaseId')
   ```

   Expected: green; the log prints `current_user` (`db_migrator`) and `rolconnlimit` of the test login, never the
   password.
   Stop: exit 11 or 12: run the undo line of step 4, then `set-password` again, and record failed.

4. Prove the next normal run logs in with the new password: DRL-03 step 2 again (a `check`, read-only).
   Expected: green.
   Undo (only on a stop at step 3 or 4): move the secret back, then step 3 again.

   ```bash
   aws secretsmanager update-secret-version-stage --secret-id aa-cis/dev/db-migrator --version-stage AWSCURRENT --move-to-version-id $PREV --remove-from-version-id $NEW --profile aa365-sso --region us-west-1 # WRITE
   ```

5. Update the register in the same root PR as the activation: the row of `aa-cis/dev/db-migrator` in
   `docs/security/secrets-register.yaml` (`rotation.last_rotated` = the run date, `rotation.next_due` per its class),
   then `python3 tools/security/secrets_register.py md --write` (names and dates only).

Pass: steps 1 to 4 green. Activation: [secret rotation](../runbooks/secret-rotation.md) (its warning keeps the
classes not drilled: 1, 3 by hand in S296, 5, 6, 7), and [DB Migrate](../runbooks/db-migrate.md) with DRL-03.

## DRL-06 Handle a synthetic incident

Runbook: [incident response](../incident-response.md), the first 15 minutes, on a symptom that is only written down:
nothing is broken on purpose. The status page record is the incident's "write it down" step; a drill opens no Linear
issue and sends no notice (drafts only). Time target: declared within 15 minutes of the start.

1. Start (T0). Scenario, written in the evidence first: "Booking staff admin pages answer 500 for every user since
   <T0>". Severity by the table of the page: SEV2 (a feature broken, a workaround exists) - write the reason.

2. Confirm (read-only): every health endpoint, and the alarms in ALARM.

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" https://booking.lumiguides.it.com/api/healthz
   curl -s https://api-booking.lumiguides.it.com/booking/health/ready
   curl -s -o /dev/null -w "%{http_code}\n" https://api-cis.lumiguides.it.com/health/ready
   aws cloudwatch describe-alarms --state-value ALARM --profile aa365-sso --region us-west-1 --query "MetricAlarms[].[AlarmName,StateValue]" --output table
   ```

   Expected: 200 and ready answers (the symptom is synthetic); the alarm list as it is. Write the real state down: a
   real alarm in ALARM is handled first, as its own incident, and the drill stops.

3. Contain, on paper: name the runbook that would stop the bleeding (here [rollback-ecs](../runbooks/rollback-ecs.md),
   proved by DRL-01) and the freeze (no merge to AA-Booking until stable).

4. Record: declare, update and close one SYNTHETIC incident on the CIS status page as the Dev E2E owner (the identity
   allowed to write incidents on Dev), from an AA-CIS-App checkout of `main`:

   ```bash
   AWS_PROFILE=aa365-sso E2EOWNER=1 E2EOWNER_INCIDENT=1 npx playwright test --project=admin-evidence incident-live
   ```

   Expected: the test passes; `tests/e2e/results/admin-evidence/incident-live.json` shows `final_status` `resolved`
   and at least 4 timeline rows (declared, status changes, notes). T1 = the declare time; T1 - T0 under 15 minutes.
   Stop: the sign-in fails (mailbox or Cognito): record the drill as failed with the reason; it is a tooling finding.

5. Tell people, as drafts in the evidence only: the business owner message (Zalo, plain text, two lines) and the
   tenant notice from the page's template. Nothing is sent.

6. After: the short write-up the page asks for (timeline, cause "synthetic", what detected it, follow-ups) in the
   evidence, and the lessons draft the status page shows.

Pass: steps 1 to 6 done, T1 - T0 under 15 minutes. Evidence: the JSON (ids and statuses only), the drafts, the
times. Activation: [incident response](../incident-response.md) is already `active`; the pass is recorded in the
drill table and the page's related drills.

## DRL-07 Restore the cross-region copy

Runbook: [restore-rds-pitr, Restore from the cross-region copy](../runbooks/restore-rds-pitr.md#restore-from-the-cross-region-copy)
steps C0 to C5, in us-west-2. Dated by the [ops calendar](../calendar.md) (the first weekly copy is due on
2026-12-13, the drill on 2026-12-15). Needs `psql` 15 or later in the operator's shell. Evidence folder:
`docs/audits/<run date>-S<nnn>-dr-copy-restore-drill/`. Time target: under 1 hour from C2 to the C4 counts.

| Step | Expected | Stop when |
|---|---|---|
| C0 newest copy | at least one `COMPLETED` recovery point; the newest under 8 days old | none, or the newest is older: record failed, then [re-run the missed weekly copy](../runbooks/restore-rds-pitr.md#re-run-a-missed-weekly-copy) (W1 to W4) and plan the drill again |
| C1 security group | `$SG` set, ingress `"Return": true` for the shell's own address only | any error: C5 for what was made |
| C2 restore (T0, T1) | `creating`, the wait returns (about 17 to 21 minutes) | refused or no instance after 60 minutes: C5 |
| C3 own master password | `$SECRET` is a Secrets Manager ARN in us-west-2 (never written to the evidence) | any error: C5 |
| C4 counts (T2) | five counts above 0 and near the schema reference estimates; newest `applied_at` not after the copy date | a 0 count on a table the reference shows with rows, or a permission error on more than one table: record failed, then C5 |
| C5 delete everything | no instance in us-west-2, 0 drill security groups, the recovery point count unchanged | anything left: delete it by hand before the drill ends |

Pass: C0 to C5 as expected, T2 - T0 under 1 hour. Not proved by this drill (the runbook says why): the CRM personal
fields and the supplier bank accounts of a copy cannot be decrypted after the loss of us-west-1. A pass is recorded
in the runbook's Tested log and here; it does not change the page status (`activates: false`), which DRL-02 decides.
