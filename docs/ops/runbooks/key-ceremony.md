---
id: SEC-02-ceremony
title: Run the pre-pilot key ceremony
description: One planned session that rotates the long-lived keys the ecosystem controls, in twelve groups in run order, before the first real pilot data; per step a precheck, the command, a verify and a rollback, the keys left out with the reason, the open decisions, and a dated record.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-27
review_every_days: 90
last_tested: untested
related: [SEC-02-rotation, SEC-02, OPS-05-db-migrate, OPS-10, AA-1182]
---

# Run the pre-pilot key ceremony

> [!WARNING]
> UNTESTED - do not follow in an incident without checking each step.

One session, before the first real pilot data enters the system (tech lead decision S295). Every long-lived key the
ecosystem controls is either rotated once, in the order below, or named with a reason under
[Not rotated in the session](#not-rotated-in-the-session). Each step gets a line in the [record](#record). For a single
secret outside the ceremony (a leak, a person leaving), use [rotate a secret](secret-rotation.md).

**Duration: not measured.** The only measured rotation is
[DRL-05](../../audits/2026-12-10-S310-core-drills/drl-05-secret-rotation.md): one login, no service restart, 4 min 50 s.
Reserve a half day (an estimate, not a measurement).

A line marked **not verified** is inferred from code or documentation and has never been seen running here.

## Roles and rules

- Profile: this page keeps the MFA profile `aa365-admin` on purpose. The ceremony rotates the break-glass secret,
  which admits only the MFA admin role (AA-1004, S305); the daily profile `aa365-sso` would be refused there.
- The tech lead runs the session with a fresh MFA session (`aws sts get-caller-identity --profile aa365-admin`); the
  orchestrating agent may run the scripted steps in the same window. Steps that need a browser (GitHub App keys,
  vendor consoles) are the tech lead's.
- A new value never appears in a terminal, a chat or a file in git. It passes from the generator to Secrets Manager
  through a pipe, or through a `0600` file under `.tmp-session/` that is shredded in the same step.
- One group at a time, in number order. A group is finished when its verify line passes; a failed verify means its
  rollback, then stop and write the finding in the record.
- Every command is one line. Lines that change state end with `# WRITE`.
- The CI apply applies everything on Infra `main`. Merge each prepared Infra PR only when its own group starts; an
  earlier merge would rotate several groups in one apply.

## Open decisions (tech lead)

None of these is decided. Write each choice in the record before the day; the last column is a recommendation.

| # | Question | Options | Recommended default |
|---|---|---|---|
| D1 | E2E identities. The two E2E admins (`aa-cis/dev/e2e-test-admin`, `aa-cis/dev/e2e-test-admin-2`) are not the only full admins: the Dev-only E2E owner (root ADR 0006a A10h) is in `booking-admin`, `cis-admin` and `crm-platform-admin` | (a) disable the two E2E admins only; (b) also fence every E2E identity, the E2E owner included | (a) in group 11, because the agent verifies the ceremony as the E2E owner; then (b) on the [pilot day](pilot-agency-onboarding.md#pilot-day-fence-the-dev-only-e2e-identities), before real data. If both are the same day, (b) is the last action |
| D2 | Edge keys (group 9). One apply changes the CloudFront header, the ALB rules and the WAF, with no overlap | (a) one apply with an announced outage; (b) staged: accept old and new, switch CloudFront, drop old | (a), while there is no pilot traffic. (b) first needs an Infra change ([group 9](#group-9-edge-keys)) |
| D3 | Vendor keys and the CRM mail OAuth client (`dataforseo`, `geoapify`, `typesafe`, `crm/dev/mail-oauth`) | (a) keep the yearly date of the register; (b) add them to the session | (a): each needs its vendor console. Rotate one at once on a leak |
| D4 | TripPlanner sign-up proof key (`tripplanner/dev/cognito-signup-proof-key`). It opens nothing since AA-1275, but it is still live | (a) rotate it in group 7; (b) finish the AA-1275 clean-up, which removes it | (a), one more line in a PR that is needed anyway; skip it if (b) is live before the day |
| D5 | The human IAM access key behind `aa365-admin` | (a) keep its 90-day date (next due 2027-02-15); (b) rotate it after group 12 | (a): the session itself depends on this key |

## Not rotated in the session

| Key | Reason |
|---|---|
| LLM vendor keys: `aa-cis/dev/openai-key`, `aa-llm/dev/anthropic-direct` | On an event only: exposure, staff change, vendor alert (tech lead decision S295). Each vendor account has a hard spend limit slightly above the gateway caps, with alerts |
| `aa-cis/dev/gdrive-photo-reader` | Tech lead decision of 02/10/2026: this key does not need to change |
| `aa-cis/dev/dataforseo`, `aa-cis/dev/geoapify`, `aa-cis/dev/typesafe`, `crm/dev/mail-oauth` | Open decision D3 |
| Sentry DSNs: `aa-cis/dev/sentry-dsn-api`, `booking/dev/sentry-dsn`, `crm/dev/sentry-dsn`, `tripplanner/dev/sentry-dsn`, and the `sentry_dsn` fields of the web secrets | A DSN can only send events; the register rotates it on abuse |
| Mapbox public tokens | Public by design and restricted by URL; on abuse only |
| Tenant credentials: every `acp/cms/*` (4) and `acp/social/*` (2) secret | They belong to the tenant, who reconnects in the app; on offboarding or a suspected leak |
| E2E users of the partner pool: the nine `crm/dev/e2e-test-crm/*` secrets, `crm/dev/e2e-test-studio/viewer`, and the GitHub copies in AA-Partner (`E2ECRM*`, `E2EPORTAL*`) | Synthetic agencies only. Yearly date in the register; every GitHub copy must change with its secret |
| `aa-cis/dev/e2e-test-viewer` (GitHub copy `E2E_ADMIN_PASSWORD`), `aa-cis/dev/e2e-wordpress-test`, `aa-cis/dev/e2e-facebook-test` | A read-only test user and two test sites. Yearly date in the register |
| `GOLDEN_GUARD_KEY` (GitHub, AA-CIS-App) | It keys the fingerprints of the golden-set text guard in CI and opens nothing; a new key means new fingerprints |
| KMS `alias/crm-dev/seal` | Asymmetric, so AWS cannot rotate it, and the old key must stay enabled to verify old PDFs. 730-day date in the register |
| Other KMS keys, ACM certificates, the RDS server certificate | Renewed by AWS (class `auto` in the register) |
| The human IAM access key behind `aa365-admin` | Open decision D5 |
| Root users, vendor console logins, the GitHub break-glass account | On an event only: staff change, suspected leak, after use |

## Before the day

| Prerequisite | Why | Check |
|---|---|---|
| The RDS-managed master password is live ([history](#history-the-master-switch-done-28112026)) | group 1 rotates the master through RDS | `aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db --profile aa365-admin --region us-west-1 --query "DBInstances[0].MasterUserSecret.SecretStatus" --output text` prints `active` |
| Decisions D1 to D5 written in the record | groups 7, 9 and 11 depend on them | the record row |
| Four Infra PRs prepared, **not merged** (table below) | groups 2, 7, 8 and 9 are Terraform applies through the CI apply (its TF_VARs and plan guard) | all four PRs green; each Terraform Plan check shows only the lines its group names |
| No pilot traffic expected in the window; staff told that they will sign in again; the edge outage announced (D2) | groups 3 to 6 end sessions, groups 1, 7 and 9 refuse requests for some minutes | message sent |
| Agencies with a lead webhook know that they get a new signing key | group 8 changes every derived key | message sent |
| Merge and deploy freeze on all repos for the session | a deploy in the middle registers new tasks, and Deploy Dev uses `ADMIN_SECRET` | merge queues empty, no deploy run in progress |

The four Infra PRs (a changed `keepers` map replaces a `random_password`, so its value changes):

| PR | Group | Change |
|---|---|---|
| Redis AUTH | 2 | in `modules/elasticache`: `auth_token_update_strategy = "ROTATE"` on the replication group, and `auth_token_version` + 1. There is no second PR for `SET` (group 2 says why) |
| TripPlanner keys | 7 | `keepers = { ceremony = "<yyyy-mm>" }` on `random_password.tripplanner_api_key` (`modules/environment/tripplanner.tf`), on `random_password.identity_traveller_bff` and, with D4 (a), on `random_password.identity_traveller_signup_proof` (both `accounts/aa365/identity.tf`) |
| Lead webhook key | 8 | `local.tp_lead_webhook_key_version` + 1 in `modules/environment/tripplanner.tf` |
| Edge keys | 9 | the same `keepers` on `random_password.tp_web_site_marker` (`accounts/aa365/tripplanner_web_edge.tf`) and on `random_password.crm_origin_verify` (`accounts/aa365/crm_edge.tf`) |

## Session setup

Run every command from the workspace root, with `infra/AA-CIS-Infra` on the latest `main`
(`git -C infra/AA-CIS-Infra pull --ff-only`). Paste this block into the shell once (bash or zsh):

```bash
[ -n "$ZSH_VERSION" ] && setopt interactive_comments
PY=apps/AA-CIS-App/.venv/bin/python
mfa() { local C; C=$(aws configure export-credentials --profile aa365-admin --format env-no-export </dev/null); grep -q '^AWS_ACCESS_KEY_ID=' <<<"$C" || { echo "no MFA session" >&2; return 1; }; env -u AWS_PROFILE $(tr '\n' ' ' <<<"$C") "$@"; }
restart() { local s; for s in "$@"; do aws ecs update-service --cluster aa-cis-dev-cluster --service "$s" --force-new-deployment --profile aa365-admin --region us-west-1 --query "service.deployments[0].id" --output text || return 1; done; aws ecs wait services-stable --cluster aa-cis-dev-cluster --services "$@" --profile aa365-admin --region us-west-1; }
versions() { aws secretsmanager list-secret-version-ids --secret-id "$1" --profile aa365-admin --region us-west-1 --query "Versions[].[VersionId,VersionStages[0]]" --output text; }
```

- The first line lets zsh accept the `# WRITE` comments. An agent shell loses functions between calls: save the block as
  `.tmp-session/kc.sh` and start each call with `source .tmp-session/kc.sh`.
- `mfa <command>` runs an identity tool with the exported MFA session; those tools then take `--profile ''`. "no MFA
  session" means: run `aws sts get-caller-identity --profile aa365-admin` and enter a code.
- `restart <service> ...` starts new tasks and waits until the services are stable.
- `versions <secret>` prints version ids and stages, never a value. Run it before each write and note the `AWSCURRENT` id.

**"Move back"** in a rollback means: make the noted version of the secret current again, then `restart` the services of
that step:

```bash
aws secretsmanager update-secret-version-stage --secret-id <secret> --version-stage AWSCURRENT --move-to-version-id <noted-version-id> --remove-from-version-id <new-version-id> --profile aa365-admin --region us-west-1 # WRITE
```

## Step 0: job tables idle

1. Check the account: `aws sts get-caller-identity --profile aa365-admin` prints the acc2 account (account map in
   [onboarding](../../onboarding.md)).
2. Run the idle gate (no Terraform): `gh workflow run terraform-apply.yml -R AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f idle_gate_check=true`, then `gh run watch <run-id> -R AdventureAsia365-Ecosys/AA-CIS-Infra --exit-status`.
   - Verify: green = `shared.job`, `booking.job`, `crm.job` and `tripplanner.job` idle and no rerun wave open.
   - Abort: red = busy. Wait, or end the session; never rotate DB logins under a running job.
   - Run it again before groups 2, 3 and 6, which restart the CIS worker.
3. Confirm the freeze, and that no DB Migrate run is in progress:
   `gh run list -R AdventureAsia365-Ecosys/AA-CIS-Infra --workflow db-migrate.yml --limit 3`.
4. Note in the record the task definition of every ECS service before the first step (rollback reference):
   `aws ecs describe-services --cluster aa-cis-dev-cluster --services aa-cis-dev-api aa-cis-dev-worker aa-cis-dev-admin aa-booking-dev-api aa-booking-dev-admin aa-crm-dev-api aa-crm-dev-web aa-tripplanner-dev-web --profile aa365-admin --region us-west-1 --query "services[].[serviceName,taskDefinition]" --output text`

## Group 1: DB passwords (master + six app logins)

Logins: the master `aa_cis_admin` (RDS-managed), and `db_migrator`, `cis_app`, `aa_app_user`, `booking`, `crm_app`,
`tripplanner` (DB Migrate `set-password`, AA-CIS-Infra `db/owners.yaml` `password_roles`).

**1a. Master.**

- Precheck: `MasterUserSecret.SecretStatus` is `active` (table above).
- Command: `aws rds modify-db-instance --db-instance-identifier aa-cis-dev-db --rotate-master-user-password --apply-immediately --profile aa365-admin --region us-west-1 --query "DBInstance.MasterUserSecret.SecretStatus" --output text # WRITE`
- Verify: after the status is back to `active`, DB Migrate `mode=run-script` with `script=db/scripts/session_info.py` logs `MIGRATE master login: aa_cis_admin (in-task RDS-managed secret of aa-cis-dev-db)` and `SCRIPT session_user=aa_cis_admin`.
- Rollback: none needed; RDS keeps the secret and the password in step. If the run-script fails with a login error, use
  [recovery](#recovery-after-the-switch).

**1b. Each app login, one at a time, in this order:**

| Role | DSN secret (`<dsn-secret>`) | After `set-password` |
|---|---|---|
| `db_migrator` | `aa-cis/dev/db-migrator` | nothing (DB Migrate reads it per run) |
| `cis_app` | `aa-cis/dev/rds-cis-app` | `restart aa-cis-dev-api aa-cis-dev-worker # WRITE` |
| `aa_app_user` | `aa-cis/dev/rds-app-user` | `restart aa-cis-dev-api # WRITE` (it reads the DSN once, at start) |
| `booking` | `booking/dev/database-url` | `restart aa-booking-dev-api # WRITE` |
| `crm_app` | `crm/dev/database-url` | `restart aa-crm-dev-api # WRITE` |
| `tripplanner` | `tripplanner/dev/database-url` | dispatch the Lambda deploy (below) |

- Precheck: `versions <dsn-secret>`; note the `AWSCURRENT` id.
- Command (new password into the DSN, through a pipe only), then the last column of the table as soon as the DB Migrate
  run is green:

  ```bash
  aws secretsmanager get-secret-value --secret-id <dsn-secret> --query SecretString --output text --profile aa365-admin --region us-west-1 | python3 tools/security/dsn_new_password.py | aws secretsmanager put-secret-value --secret-id <dsn-secret> --secret-string file:///dev/stdin --profile aa365-admin --region us-west-1 --query VersionId --output text # WRITE
  gh workflow run db-migrate.yml -R AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f mode=set-password -f role=<role> # WRITE
  ```

- `tripplanner` only: a warm Lambda keeps the DSN it read at start, so its new connections fail from `set-password` until
  the Lambdas are deployed again. That deploy runs the full CI first (3 to 6 minutes in the last runs before
  27/12/2026). Do this login in the quietest minutes and dispatch at once:

  ```bash
  gh workflow run deploy-lambdas.yml -R AdventureAsia365-Ecosys/AA-TripPlanner-Web --ref main # WRITE
  ```

- Verify: the run logs `set-password: test login current_user=<role>`; then the app answers 200: CIS `https://api-cis.lumiguides.it.com/health/ready`, Booking `https://api-booking.lumiguides.it.com/booking/health/ready`, CRM `https://partner-dev.lumiguides.it.com/crm/health/ready`. TripPlanner: after the `deploy-lambdas.yml` run is green, `curl -s -o /dev/null -w "%{http_code}\n" "https://tripplanner.lumiguides.it.com/api/browse?resource=countries"` prints `200`, the browse Lambda reading the database with the new password.
- Rollback: move back `<dsn-secret>`, run `set-password` again, then the last column of the table.

## Group 2: Redis AUTH

One Terraform apply adds the new token next to the old one, the CIS tasks restart with the new one, then one CLI call
drops the old one. Two facts settle this order:

- **The `ROTATE` apply is safe for the running tasks.** With a changed `auth_token_wo_version`, provider 6.69.1 (the
  locked version) sends the new token with the configured strategy and waits until the group is available
  ([source](https://github.com/hashicorp/terraform-provider-aws/blob/v6.69.1/internal/service/elasticache/replication_group.go)).
  The secret version follows the group, with the same value. After `ROTATE`, AWS accepts the previous and the new token
  ([AWS AUTH guide](https://docs.aws.amazon.com/AmazonElastiCache/latest/dg/auth.html)).
- **Never apply a Terraform change of the strategy alone (`ROTATE` to `SET`).** The token is write-only, so with an
  unchanged version the same provider code sends an **empty** token. A `SET` with a new version is no better: it sends a
  token that no running task has. AWS wants `SET` with the same value as the last token, so this page does it with the CLI
  from the secret, and the strategy stays `ROTATE` in Terraform.

**Not verified:** no rotation has run on our group yet. The gates are the PING checks.

- Precheck: the PR's Terraform Plan check shows `aws_elasticache_replication_group` updated in place and
  `aws_secretsmanager_secret_version.redis_auth` replaced, nothing else. The idle gate is green. Note
  `versions aa-cis/dev/redis-auth`. Save this as `.tmp-session/kc_redis_ping.py`, then run the two PING lines once; both
  print `PING True` before anything changes:

  ```python
  import asyncio
  import redis.asyncio as r
  from shared.cache.redis_conn import redis_conn_args
  url, kwargs = redis_conn_args()
  print("PING", asyncio.run(r.from_url(url, **kwargs).ping()))
  ```

  ```bash
  ECSX_SERVICE=aa-cis-dev-api tools/ecs/ecsx.sh .tmp-session/kc_redis_ping.py
  ECSX_SERVICE=aa-cis-dev-worker tools/ecs/ecsx.sh .tmp-session/kc_redis_ping.py
  ```

- Command 1: merge the PR, then apply and restart the two readers:

  ```bash
  gh workflow run terraform-apply.yml -R AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f allow_guarded=true -f allow_reason="key ceremony group 2: Redis AUTH ROTATE" # WRITE
  gh run watch <run-id> -R AdventureAsia365-Ecosys/AA-CIS-Infra --exit-status
  restart aa-cis-dev-api aa-cis-dev-worker # WRITE
  ```

- Verify 1: `versions` shows a new `AWSCURRENT` id and both PING lines print `PING True`: the node accepts the token of the
  secret. Do not go on without both. `/health/ready` proves nothing here; it reads the database and the migrations only.
- Command 2 (from now on only the token of the secret is valid):

  ```bash
  aws secretsmanager get-secret-value --secret-id aa-cis/dev/redis-auth --query SecretString --output text --profile aa365-admin --region us-west-1 | tr -d '\n' | aws elasticache modify-replication-group --replication-group-id aa-cis-dev-cache --auth-token file:///dev/stdin --auth-token-update-strategy SET --apply-immediately --profile aa365-admin --region us-west-1 --query "ReplicationGroup.Status" --output text # WRITE
  aws elasticache wait replication-group-available --replication-group-id aa-cis-dev-cache --profile aa365-admin --region us-west-1
  ```

- Verify 2: both PING lines print `PING True` again, and the next Terraform Plan on Infra `main` shows no change to the
  group. This does not prove that the old token is refused.
- Rollback, before command 2: both tokens work, so move back `aa-cis/dev/redis-auth`. If the apply changed the node but
  failed to write the secret, the running tasks still work with the old token; raise `auth_token_version` once more, apply,
  and restart both services at once, because that second `ROTATE` drops the oldest token, the one they hold.
- Rollback, after command 2: none to the old token. Go forward with a new rotation.

## Group 3: admin machine secret and JWT signing key

The CIS services read both at task start, so one restart covers them.

- `aa-cis/dev/admin-secret`, with a copy in the GitHub `AA-CIS-App` environment `dev` secret `ADMIN_SECRET` (Deploy Dev
  gate and smoke). Readers: CIS api, worker and admin, and the DataForSEO balance Lambda (reads it per run).
- `aa-cis/dev/jwt-secret`: CIS api and worker. It signs the Content studio sessions of tenants (at most 15 minutes) and
  the "view as" tokens. One key per audience would be better, but it is not a prerequisite: staff sign in with Cognito
  tokens, which this key does not sign, and the old HS256 staff sign-in is off by default.

Steps:

- Precheck: no Deploy Dev run in progress (`gh run list -R AdventureAsia365-Ecosys/AA-CIS-App --workflow deploy-dev.yml --limit 3`);
  the idle gate is green; `versions` of both secrets noted; a Content studio page open and signed in.
- Command:

  ```bash
  (umask 077 && python3 -c "import secrets,sys; sys.stdout.write(secrets.token_urlsafe(48))" > .tmp-session/kc-admin.txt)
  aws secretsmanager put-secret-value --secret-id aa-cis/dev/admin-secret --secret-string file://.tmp-session/kc-admin.txt --profile aa365-admin --region us-west-1 --query VersionId --output text # WRITE
  gh secret set ADMIN_SECRET -R AdventureAsia365-Ecosys/AA-CIS-App --env dev < .tmp-session/kc-admin.txt # WRITE
  shred -u .tmp-session/kc-admin.txt
  python3 -c "import secrets,sys; sys.stdout.write(secrets.token_urlsafe(64))" | aws secretsmanager put-secret-value --secret-id aa-cis/dev/jwt-secret --secret-string file:///dev/stdin --profile aa365-admin --region us-west-1 --query VersionId --output text # WRITE
  restart aa-cis-dev-api aa-cis-dev-worker aa-cis-dev-admin # WRITE
  ```

- Verify, admin secret: the deploy gate route takes the value from a pipe, never echoed. The first line (new value) prints
  `200`, the second (old value) prints `403`. After the freeze, the first Deploy Dev run passes its gate.

  ```bash
  aws secretsmanager get-secret-value --secret-id aa-cis/dev/admin-secret --query SecretString --output text --profile aa365-admin --region us-west-1 | sed 's/^/x-admin-secret: /' | curl -s -o /dev/null -w "%{http_code}\n" -H @- https://api-cis.lumiguides.it.com/admin/job-runner/deploy-gate
  aws secretsmanager get-secret-value --secret-id aa-cis/dev/admin-secret --version-stage AWSPREVIOUS --query SecretString --output text --profile aa365-admin --region us-west-1 | sed 's/^/x-admin-secret: /' | curl -s -o /dev/null -w "%{http_code}\n" -H @- https://api-cis.lumiguides.it.com/admin/job-runner/deploy-gate
  ```

- Verify, JWT: CIS refuses the token of the open studio page (401), and the studio works again after a reload, because the
  CRM web asks CIS for a new token (**not verified**; the worst case is a new sign-in). "View as" opens from the CIS admin.
  A staff session is **not** a check: it stays valid.
- Rollback: move back the secret that failed. For the admin secret, set the GitHub copy from the restored version too:
  `aws secretsmanager get-secret-value --secret-id aa-cis/dev/admin-secret --query SecretString --output text --profile aa365-admin --region us-west-1 | tr -d '\n' | gh secret set ADMIN_SECRET -R AdventureAsia365-Ecosys/AA-CIS-App --env dev # WRITE`.

## Group 4: Cognito client secrets (two-secret overlap)

AA-CIS-Infra `tools/identity/client_secret_rotate.py`, one client at a time, in this order. The tool takes the new value
from the `AddUserPoolClientSecret` response (Describe no longer returns it after a rotation, lesson S296), stores it in the
client's Secrets Manager key and checks the stored hash. Use the `restart` helper, not the restart line the tool prints:
that line has no profile here.

| Client | Secret | Restart |
|---|---|---|
| `crm-m2m` | `aa-crm/dev/m2m-booking-client` | `aa-crm-dev-api` |
| `partner-web`, `crm-staff`, `academy-web` | `crm/dev/web` | `aa-crm-dev-web` |
| `cis-admin`, `breakglass` | `aa-cis/dev/admin-web` | `aa-cis-dev-admin` |
| `booking-staff` | `booking/dev/admin-web` | `aa-booking-dev-admin` |

- Precheck: one secret on the client, the key set; `versions <secret>` noted:

  ```bash
  mfa $PY infra/AA-CIS-Infra/tools/identity/client_secret_rotate.py --profile '' status --client <client>
  ```

- Command:

  ```bash
  mfa $PY infra/AA-CIS-Infra/tools/identity/client_secret_rotate.py --profile '' add --client <client> --apply # WRITE
  restart <service> # WRITE
  ```

- Verify: `crm-m2m`: the CRM membership pull calls CIS with the M2M token every 20 to 35 seconds; 2 minutes after the restart is stable, `curl -s https://partner-dev.lumiguides.it.com/crm/health/ready | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('membership_feed'), d.get('entitlement_feed'))"` prints `ok ok` (`failing` = the token is refused: roll back). Web clients: a sign-in on that surface works (E2E sign-in for the staff hosts). `breakglass`: `mfa $PY infra/AA-CIS-Infra/tools/identity/workforce_bootstrap.py --profile '' breakglass-verify` (raises the break-glass alarm by design).
- Then retire the old secret:

  ```bash
  mfa $PY infra/AA-CIS-Infra/tools/identity/client_secret_rotate.py --profile '' retire --client <client> --keep <new-secret-id> --apply # WRITE
  ```

- Rollback before `retire`: both secrets are valid; move back the client's secret. After `retire` there is no way back:
  run `add` again.

## Group 5: CRM web session keys

Three cookie keys in `crm/dev/web`: `session_secret` (agencies), `staff_session_secret` (staff console) and
`academy_session_secret` (AA Academy). Everyone on those surfaces signs in again. It runs after group 4, which writes the
same secret.

- Precheck: each command below without `--apply` names only its own session key under `changed`. Note
  `versions crm/dev/web`.
- Command:

  ```bash
  mfa $PY infra/AA-CIS-Infra/tools/identity/crm_dev_identity.py --profile '' web-secret --rotate-session --apply # WRITE
  mfa $PY infra/AA-CIS-Infra/tools/identity/crm_dev_identity.py --profile '' staff-web-secret --rotate-staff-session --apply # WRITE
  mfa $PY infra/AA-CIS-Infra/tools/identity/crm_dev_identity.py --profile '' academy-web-secret --rotate-academy-session --apply # WRITE
  restart aa-crm-dev-web # WRITE
  ```

- Verify: on the agency host, the staff console and the AA Academy, a session opened before the restart must sign in
  again, and a new sign-in works.
- Rollback: the three writes make three versions. Move back to the id noted in the precheck, not to `AWSPREVIOUS` (that
  version already holds two new keys).

## Group 6: TripPlanner assertion key, session key and revalidate HMAC

Three keys, one restart: the tenant assertion key (`tripplanner/dev/tenant-assertion-key`), the traveller session key
(`session_secret` in `tripplanner/dev/web`), and the HMAC shared with CIS (`aa-cis/dev/tripplanner-revalidate-hmac`,
copied into `tripplanner/dev/web`). The CIS api reads the HMAC too: it signs the preview links to TripPlanner.

- Precheck: both tools without `--apply` name only the keys you expect; the idle gate is green; the versions of the three
  secrets are noted.
- Command 1 (the last line writes the new session key and the HMAC copy in one version):

  ```bash
  mfa $PY infra/AA-CIS-Infra/tools/identity/tripplanner_assertion_key.py --profile '' --rotate --apply # WRITE
  python3 -c "import secrets,sys; sys.stdout.write(secrets.token_urlsafe(64))" | aws secretsmanager put-secret-value --secret-id aa-cis/dev/tripplanner-revalidate-hmac --secret-string file:///dev/stdin --profile aa365-admin --region us-west-1 --query VersionId --output text # WRITE
  mfa $PY infra/AA-CIS-Infra/tools/identity/tripplanner_web_secret.py --profile '' --rotate-session --apply # WRITE
  ```

- **Wait** until the `deploy_not_before` time that the first command printed (epoch seconds, compare with `date +%s`):
  10 minutes after its write. A warm Lambda
  keeps the old key set that long and would refuse pages signed with the new key.
- Command 2:

  ```bash
  restart aa-tripplanner-dev-web aa-cis-dev-api aa-cis-dev-worker # WRITE
  ```

- Verify: travellers are signed out and a new sign-in works; an agency page on the TripPlanner host loads tenant data; the
  next `tripplanner_purge` job succeeds; a new preview link opens (links made before the rotation are dead by design).
- Rollback: move back `tripplanner/dev/web` and `aa-cis/dev/tripplanner-revalidate-hmac` together. The previous assertion
  key stays valid for 24 hours (the tool's default grace, `--grace-hours`): within that time, move the secret back, wait 10
  minutes again, then restart the web.

## Group 7: TripPlanner api-key, BFF key and sign-up proof key

| Key | Readers | Effect |
|---|---|---|
| `tripplanner/dev/api-key` | browse and assembly Lambdas (cached 10 minutes), `aa-tripplanner-dev-web` | the Lambdas accept one key only: 401 until the web and the Lambdas hold the same one |
| `tripplanner/dev/cognito-bff-key` | a rule of the identity web ACL, `aa-tripplanner-dev-web` | none expected: no request carries the header since AA-1275 |
| `tripplanner/dev/cognito-signup-proof-key` (D4) | the sign-up trigger of the traveller pool, `aa-tripplanner-dev-web` | none expected: users of this pool are created by an admin only since AA-1275 |

- Precheck: the PR's Terraform Plan check replaces only the named `random_password` resources and their secret versions,
  and updates `aws_wafv2_web_acl.identity` in place.
- Command: merge the PR, then apply, and start the Lambda deploy and the restart together:

  ```bash
  gh workflow run terraform-apply.yml -R AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f allow_guarded=true -f allow_reason="key ceremony group 7: TripPlanner keys" # WRITE
  gh run watch <run-id> -R AdventureAsia365-Ecosys/AA-CIS-Infra --exit-status
  gh workflow run deploy-lambdas.yml -R AdventureAsia365-Ecosys/AA-TripPlanner-Web --ref main # WRITE
  restart aa-tripplanner-dev-web # WRITE
  ```

- The Lambda deploy only shortens the 401 window (**not verified** that it replaces every warm Lambda). Without it, each
  Lambda reads the new key at the latest 10 minutes after the write.
- Verify: `curl -s -o /dev/null -w "%{http_code}\n" "https://tripplanner.lumiguides.it.com/api/browse?resource=countries"` prints `200`, and planning a trip works (assembly Lambda). Still 401 more than 10 minutes after the apply and with the web stable: stop.
- Rollback: none to the old value (Terraform owns it). Go forward: change the keeper again, apply, restart.

## Group 8: lead webhook key

`tripplanner/dev/lead-webhook-key` is a master key: the webhook signing key of each agency is derived from it.

- Precheck: the PR's Terraform Plan check shows only `aws_secretsmanager_secret_version.tripplanner_lead_webhook_key`
  replaced; the list of agencies with a webhook is ready.
- Command: merge the PR, then:

  ```bash
  gh workflow run terraform-apply.yml -R AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f allow_guarded=true -f allow_reason="key ceremony group 8: lead webhook key" # WRITE
  gh run watch <run-id> -R AdventureAsia365-Ecosys/AA-CIS-Infra --exit-status
  ```

- Verify: the Lambdas pick the new key up within 10 minutes. Hand the re-derived agency keys out in the same window; a test
  lead of a synthetic agency then arrives with a signature that its new key verifies.
- Rollback: none (the old value was never in the Terraform state). Raise the version again and apply.

## Group 9: edge keys

`random_password.crm_origin_verify[0]` is the header CloudFront sends to the ALB for the partner, agency, client, academy
and TripPlanner hosts; `random_password.tp_web_site_marker[0]` marks the TripPlanner distribution.

**Outage.** One apply changes the distributions, the ALB rules and the regional web ACL, with no overlap. While CloudFront
propagates, those hosts answer 403 (**not verified**: the length has never been measured). The API hosts and the staff
admin hosts of CIS and Booking do not use these headers.

**Decision D2.** The steps below are option (a). Option (b), staged, cannot run today. The ALB limits would allow it
([AWS](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html): three values per
condition, five per rule; the fullest rules would go from four to five), but the Infra check
`tools/terraform/alb_rule_order.py` wants exactly one header value per rule and `modules/waf` takes one value. Both must
change first, and then it takes three applies.

- Precheck: the outage is announced; the PR's Terraform Plan check replaces only the two `random_password` resources (the
  only destroys) and updates in place the resources that carry the values (CloudFront distributions, ALB listener rules,
  the regional web ACL); nothing in bedrock or org access.
- Command: merge the PR, then the CI apply. Not a local apply: the CI apply carries the root's TF_VARs (without them a
  local plan drops the acc1 Bedrock grant) and runs the plan guard:

  ```bash
  gh workflow run terraform-apply.yml -R AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f allow_guarded=true -f allow_reason="key ceremony group 9: edge keys" # WRITE
  gh run watch <run-id> -R AdventureAsia365-Ecosys/AA-CIS-Infra --exit-status
  ```

- Verify: both lines print `200`, and the agency portal and the AA Academy open in a browser. Note the length of the 403
  window in the record:

  ```bash
  curl -s -o /dev/null -w "%{http_code}\n" https://tripplanner.lumiguides.it.com/api/health
  curl -s -o /dev/null -w "%{http_code}\n" https://partner-dev.lumiguides.it.com/crm/health
  ```

- Rollback: none to the old values. If a host still answers 403 after every distribution is deployed, run the apply again.

Note for groups 2, 7, 8 and 9: `terraform-apply.yml` runs on dispatch only, never on merge; a run without
`allow_guarded=true` is refused by the plan guard when it changes a secret version or a `random_password`.

## Group 10: GitHub App private keys

`aa-agent` (Secrets Manager `aa-ecosys/github/aa-agent-app-key`) and `aa-ecosys-ci-bot` (GitHub secret
`AA_CI_BOT_PRIVATE_KEY` in the environment `ci-bot` of six repos, consolidated in S297).

- Precheck: the settings page of each App lists the fingerprint of the current key; note it.
- Command (tech lead, browser): generate a new private key in each App's settings, then store the downloaded files. The
  third line is a dry run; the fourth stores the key in all six repos and shreds the file:

  ```bash
  aws secretsmanager put-secret-value --secret-id aa-ecosys/github/aa-agent-app-key --secret-string file://<aa-agent-pem> --profile aa365-admin --region us-west-1 --query VersionId --output text # WRITE
  shred -u <aa-agent-pem>
  bash tools/security/ci_bot_key_consolidate.sh setup --pem <ci-bot-pem>
  bash tools/security/ci_bot_key_consolidate.sh setup --pem <ci-bot-pem> --apply --shred # WRITE
  ```

- Verify: `aa-agent`: `bash tools/github/as-app.sh -- gh api /installation/repositories --jq '.repositories[].name'` lists
  the repos. ci-bot: the next DB Schema Dump or Docs Gen run opens its PR.
- Then delete the old key in the settings of each App.
- Rollback: before the delete the old key still works. `aa-agent`: move back the secret (no restart). ci-bot: GitHub never
  returns a stored secret, so generate another key and run `setup` again.

## Group 11: hand-held tokens, break-glass and E2E admins

| Item | Command | Verify |
|---|---|---|
| Linear API key (`aa-ecosys/ops/linear-api-key`) | new key in Linear settings; store it from stdin: `aws secretsmanager put-secret-value --secret-id aa-ecosys/ops/linear-api-key --secret-string file:///dev/stdin --profile aa365-admin --region us-west-1 --query VersionId --output text # WRITE`; revoke the old key | `python3 tools/linear/linear_export.py` (dry run) reads issues |
| Linear key of the plan sync workflow (GitHub `LINEAR_PLAN_SYNC_KEY`, AA-Ecosys) | only if `gh secret list -R AdventureAsia365-Ecosys/AA-Ecosys` shows it (otherwise record `not set`): new read-only key in Linear, `gh secret set LINEAR_PLAN_SYNC_KEY -R AdventureAsia365-Ecosys/AA-Ecosys # WRITE` (it prompts for the value), revoke the old key | a manual run of `plan-sync.yml` reads Linear |
| Notion MCP token (agent machine) | new internal integration token, update the local MCP config, revoke the old one # WRITE | a Notion read through the connector works |
| GitHub tokens (agent machine `gh` token, MCP plugin PAT) | `gh auth refresh` / a new fine-grained PAT; revoke the old ones # WRITE | `gh auth status` |
| Break-glass account (`aa-identity/dev/breakglass`) | `mfa $PY infra/AA-CIS-Infra/tools/identity/workforce_bootstrap.py --profile '' breakglass-init # WRITE`, then the same line with `breakglass-verify` | the verify prints the claim summary; the user ends DISABLED |
| The two E2E full-admin users (D1) | disable them on the Staff page # WRITE | their sign-in fails |
| Every other E2E identity, only with D1 (b) | follow the [pilot day](pilot-agency-onboarding.md#pilot-day-fence-the-dev-only-e2e-identities) steps, after the last check that signs in as an E2E user | the checks of that section |

- Precheck: the break-glass step raises its alarm by design; whoever watches the alerts knows.
- Rollback: an old token stays valid until it is revoked, so revoke only after the verify passed. Break-glass: run
  `breakglass-init` again. E2E users: enable them again.

## Group 12: plaintext key files on the agent machine

- Precheck: list the key files kept outside the repos (secrets register row `local:agent-machine`, "key files outside the
  repos"). For each file, either its value was rotated in this session, or the value also lives in Secrets Manager or a
  vendor console. A file with a key from [Not rotated in the session](#not-rotated-in-the-session) still holds a **live**
  value.
- Command: `shred -u <file>` for each # WRITE.
- Verify: the folder holds no key file; the register row is flipped to `deleted`.
- Rollback: none, which is why the precheck asks for a second home of every live value.

## After the ceremony

1. `/health` and `/health/ready` are 200 on every app; staff sign-in works on CIS, Booking and the CRM.
2. Every job table is idle again and the next scheduled jobs succeed. Then lift the freeze.
3. The next Terraform Plan on Infra `main` shows no changes.
4. The secrets register: `last_rotated` and `next_due` of every row touched, from this record.
5. The record below is complete and committed in the same PR as the register update.

## History: the master switch (done 28/11/2026)

Since S297 (AA-1182, AA-CIS-Infra PR #1058) RDS manages the master password of `aa-cis-dev-db` and rotates it every 180
days. The switch (steps S1 to S6, in the git history of this page) ran once and is not part of the ceremony: two targeted
local applies, an evidence run that showed the old password refused, then the deletion of the old DSN secret
`aa-cis/dev/rds` and of the GitHub secret `TF_VAR_DB_PASSWORD`.

### Recovery after the switch

- **No app outage is possible from the switch:** no app logs in as the master (CIS api and worker use `cis_app`,
  Booking `booking`, the CRM `crm_app`, TripPlanner `tripplanner`). Only DB Migrate master modes (roles/ files,
  `set-password`, `run-script`) and the restore drill scripts use it.
- **There is deliberately no revert to a hand-kept password.** Turning management off needs a new password value on a
  command line, against the rule that a value never appears in a terminal, and would bring a CI copy of the master
  back. Recovery goes forward.
- **DB Migrate cannot log in as the master:** (1) `aws rds describe-db-instances --db-instance-identifier aa-cis-dev-db --profile aa365-admin --region us-west-1 --query "DBInstances[0].MasterUserSecret.SecretStatus" --output text`
  must print `active` (not `creating` or `impaired`); (2) `aws iam get-role-policy --role-name aa-cis-dev-db-migrate-task-role --policy-name aa-cis-dev-db-migrate-task --profile aa365-admin --query "PolicyDocument.Statement[].Sid" --output text`
  must list `ReadManagedMasterSecret` and `DescribeMasterInstance`; if not, run the CI apply, which restores the policy
  `aws_iam_role_policy.db_migrate_task`; (3) if the secret is `impaired` or its value does not log in, let RDS
  set and store a fresh password (no value on the command line):
  `aws rds modify-db-instance --db-instance-identifier aa-cis-dev-db --rotate-master-user-password --apply-immediately --profile aa365-admin --region us-west-1 --query "DBInstance.MasterUserSecret.SecretStatus" --output text # WRITE`,
  then the verify of step 1a again.
- **Break-glass access:** the MFA admin profile reads the managed secret like any other secret.
- **There is no old DSN to fall back to:** `aa-cis/dev/rds` was scheduled for deletion on 28/11/2026, after its password
  was refused, and its recovery window ended on 05/12/2026.

## Record

One line per step. Result: `ok`, `rolled back`, `skipped (<decision>)` or `blocked (<why>)`. Evidence: the run URL, a log
line or an audit file under `docs/audits/<date>-S<nnn>-key-ceremony/` (never a value). The `db_migrator` drill of
10/12/2026 (DRL-05) does not fill its row: the ceremony rotates that login again.

| Step | Date (UTC) | Who | Result | Evidence |
|---|---|---|---|---|
| B Master switch: apply 1 (management on) | 2026-11-28 | S297 session | ok | [run 46113574430](https://github.com/AdventureAsia365-Ecosys/AA-CIS-Infra/actions/runs/46113574430) logs `managed_secret status=active`; the local apply itself left no log |
| B Master switch: apply 2 (180-day schedule) | 2026-11-28 | S297 session | ok | register row of the managed secret (180 days); the local apply itself left no log |
| B Master switch: evidence run (`legacy_master=refused`) | 2026-11-28 | S297 session | ok | [run 46113574430](https://github.com/AdventureAsia365-Ecosys/AA-CIS-Infra/actions/runs/46113574430) |
| B Old master DSN secret deleted (7-day window) | 2026-11-28 | S297 session | ok | [run 46113801136](https://github.com/AdventureAsia365-Ecosys/AA-CIS-Infra/actions/runs/46113801136) logs `legacy_master=absent`; [S297 snapshot](../../audits/2026-11-28-S297-session/state-snapshot.md) |
| B GitHub `TF_VAR_DB_PASSWORD` deleted | 2026-11-28 | S297 session | ok | [S297 snapshot](../../audits/2026-11-28-S297-session/state-snapshot.md); no workflow on Infra `main` reads it |
| D Decisions D1 to D5 written | | | | |
| 0 Job tables idle, freeze on, task definitions noted | | | | |
| 1a Master (RDS-managed) | | | | |
| 1b `db_migrator` | | | | |
| 1b `cis_app` | | | | |
| 1b `aa_app_user` | | | | |
| 1b `booking` | | | | |
| 1b `crm_app` | | | | |
| 1b `tripplanner` (with the Lambda deploy) | | | | |
| 2 Redis AUTH: ROTATE apply, restart, PING | | | | |
| 2 Redis AUTH: SET, PING | | | | |
| 3 Admin secret + CI copy | | | | |
| 3 JWT signing key | | | | |
| 4 `crm-m2m` | | | | |
| 4 `partner-web` | | | | |
| 4 `crm-staff` | | | | |
| 4 `academy-web` | | | | |
| 4 `cis-admin` | | | | |
| 4 `breakglass` | | | | |
| 4 `booking-staff` | | | | |
| 5 CRM agency session key | | | | |
| 5 CRM staff console session key | | | | |
| 5 AA Academy session key | | | | |
| 6 Tenant assertion key (wait respected) | | | | |
| 6 TripPlanner session key | | | | |
| 6 Revalidate HMAC | | | | |
| 7 TripPlanner api-key | | | | |
| 7 TripPlanner BFF key | | | | |
| 7 TripPlanner sign-up proof key (D4) | | | | |
| 8 Lead webhook key, agency keys handed out | | | | |
| 9 Edge keys, length of the 403 window (D2) | | | | |
| 10 `aa-agent` key | | | | |
| 10 `aa-ecosys-ci-bot` key | | | | |
| 11 Linear API key | | | | |
| 11 Plan sync Linear key (or `not set`) | | | | |
| 11 Notion MCP token | | | | |
| 11 GitHub tokens | | | | |
| 11 Break-glass | | | | |
| 11 E2E full-admin users (D1) | | | | |
| 11 Every other E2E identity (only with D1 b) | | | | |
| 12 Local key files | | | | |
| After: health, sign-in, jobs idle | | | | |
| After: Terraform plan clean, register updated | | | | |
