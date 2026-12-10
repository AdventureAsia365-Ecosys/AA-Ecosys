# DRL-05 Rotate a database login (S310, 10/12/2026) — AA-1272

Drill steps: [core runbook drills, DRL-05](../../ops/drills/core-runbook-drills.md#drl-05-rotate-a-database-login).
Runbook under test: [secret rotation](../../ops/runbooks/secret-rotation.md) class 2, with the pipe of the
[key ceremony](../../ops/runbooks/key-ceremony.md) group 1b. Target: `db_migrator` (secret `aa-cis/dev/db-migrator`;
no app service reads it). The value passed only through a pipe; nobody saw it. The two version ids stayed in a
private scratch file for the undo and were deleted after step 4; they are not in this record.

| Step | Time (UTC) | Command as run | Output in short | Result |
|---|---|---|---|---|
| 1 Account, no DB Migrate in progress, current version | 06:08:43 | `aws sts get-caller-identity`; `gh run list ... db-migrate.yml -L 1`; `aws secretsmanager describe-secret --secret-id aa-cis/dev/db-migrator ...`; `list-secret-version-ids ... AWSCURRENT` | acc2; last run `completed`; last changed 2026-11-06; the current version id kept for the undo | pass |
| 2 New password into the DSN, through the pipe | 06:08:55 | `aws secretsmanager get-secret-value ... \| python3 tools/security/dsn_new_password.py \| aws secretsmanager put-secret-value --secret-id aa-cis/dev/db-migrator --secret-string file:///dev/stdin ...` | one new version id, different from the old one | pass |
| 3 Set the role's password from the secret, test login | 06:09 → 06:11:13 | DB Migrate `mode=set-password role=db_migrator` (run 48485040282) | green; master login via the RDS-managed secret; `ALTER ROLE db_migrator PASSWORD '<SCRAM-SHA-256 verifier>' done`; `test login current_user=db_migrator rolconnlimit=5` | pass |
| 4 The next normal run logs in with the new password | 06:11 → 06:13:33 | DB Migrate `mode=check migration=booking/093_workqueue_settings.sql` (run 48485355545) | green; `login db_migrator`, `ran as: bk_owner`, bk-093 already applied | pass |
| 5 Register | in this PR | `docs/security/secrets-register.yaml` row `aa-cis/dev/db-migrator`: `rotation.last_rotated` 2026-12-10, `next_due` per its class; `secrets_register.py md --write` | names and dates only | pass |

Result: **pass**, 4 min 50 s from step 1 to the green check. Undo was not needed.
