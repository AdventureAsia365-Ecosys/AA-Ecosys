# Secrets register

AA-878 (S241 finding P1-2). One row per credential the ecosystem holds: where it is stored, who owns
it, who reads it, how it is managed and rotated, and what should happen to it. **Names and metadata
only — never a value.** The machine-readable twin is [`secrets-register.yaml`](secrets-register.yaml)
(same rows); edit the YAML first, then the tables here to match (`python3 tools/security/secrets_register.py md
--write` renders the [rotation schedule](#rotation) and the Rotation and Status cells).

- Updated: 28/11/2026 (S297 close, AA-1183 + AA-1182: the CI bot key in one `ci-bot` environment per repo with a
  new key, old copies deleted; the RDS-managed master secret to keep, the old master DSN (deletion window until
  2026-12-05) and its CI copy to deleted; the three unused GitHub PATs, the Vercel account tokens and the acc1 legacy
  key deleted by the tech lead). Before: 27/11/2026 (S296, AA-1183 part 1: register v2 with a rotation block per row; 57 rows added (7 Secrets
  Manager, 15 GitHub, 4 vendor, 31 keys, certificates, domains and local credentials), 20 rows flipped to deleted, 6
  planned rows flipped to keep; the account ID left the page. Drift check against the live Secrets Manager list and
  the 27/11 GitHub listing: `diff = 0`). Earlier: 25/10/2026 (S250: acc2 `list-secrets` re-read, 53 names (49 live + 4 in the deletion window); new
  rows for the S250 secrets `aa-cis/dev/redis-auth` (AA-874), `tripplanner/dev/cognito-bff-key` and
  `tripplanner/dev/cognito-signup-proof-key` (AA-908), `crm/dev/mail-oauth` (AA-945), and for the S248–S249 names
  that were never registered (CRM web, CRM M2M client, six CRM e2e users, a second tenant CMS secret); AA-Partner
  GitHub rows (the portal deploy moved from AA-CIS-App, AA-979 P2a; the CIS copies deleted); TripPlanner traveller
  Vercel env names (AA-908). No `booking/dev/e2e-test-staff` secret: the second WORKFORCE E2E staff (Infra #361) signs
  in by email code only. Drift check with the AWS inventory: `diff = 0`; GitHub and Vercel listings not re-run).
  Earlier: 22/10/2026 (S247: `ROOT_REPO_DOCS_TOKEN` deleted, the Infra docs workflows use the
  `aa-ecosys-ci-bot` App token (AA-CIS-Infra #281); the three unused GitHub PATs flagged for revoke
  (pending the tech lead); DataForSEO exposure in the now-public AA-CIS-Infra history recorded, see
  [ADR 0014](../adr/0014-repo-visibility-and-github-plan.md) amendment; no live drift check this update).
  Earlier: 20/10/2026 (S245: first drift check with all four inventories (AWS, Lambda env, GitHub per
  repo/env, Vercel names): `diff = 8` → `diff = 0`; rows flipped below; first access review
  [2026-10-20-S245](../audits/2026-10-20-S245-access-review/README.md)). Earlier: 19/10/2026 (S244: AA-816 Stage S — S1 on Production, C9 Preview credential, I6 rotation, break-glass
  rotation, AA-878 N1; X1 S20/S22 — `db_migrator` in use. acc2 `list-secrets` re-read: 33 names, 29 live + 4 deleted in
  the recovery window, 0 with rotation enabled). Earlier: S243 (X1 S18/S19, 4 orphans deleted, viewer created). Inventory: acc2 `list-secrets` (31 secrets, 0 with rotation enabled,
  0 scheduled for deletion), Lambda env keys, ECS task-definition secret refs, the `secrets.*`
  references in workflows on `main` of the four app/infra repos, and the S241 audit's GitHub +
  Vercel name lists (17/10).
- GitHub scopes (repo vs environment) and the Vercel names are confirmed by the main session's
  M0 listing (`gh secret list` per repo/env/org, Vercel env names without values); subagents cannot
  run `gh secret`.
- **DSN host (AA-829, S248):** since the AA-829 DSN switch (23/10/2026, applied and verified) every database DSN
  secret in this register (`aa-cis/dev/rds`, `aa-cis/dev/db-migrator`, `aa-cis/dev/rds-cis-app`,
  `aa-cis/dev/rds-app-user`, `booking/dev/database-url`, `tripplanner/dev/database-url`, `crm/dev/database-url`)
  names the private host **`db.dev.internal`** (Route 53 private zone `dev.internal`, CNAME to the RDS endpoint, TTL
  60 s, resolvable only inside the VPC; AA-CIS-Infra `accounts/aa365/db_dns.tf`), not the RDS endpoint. A new DSN uses
  `db.dev.internal`. `sslmode` stays `require` (the RDS certificate does not name
  `db.dev.internal`, so `verify-full` would fail). DB Migrate `set-password` refuses a role secret whose host differs
  from the master's, so the secrets move together; a restore or replacement of the instance changes the CNAME, not the
  secrets ([restore runbook](../ops/runbooks/restore-rds-pitr.md#repoint-dbdevinternal-after-a-restore)).
- Status legend: **keep** (in use) · **open-item** (in use, open finding) · **pending-x1** (consumer
  arrives with X1) · **planned** (added this session, not created yet) · **orphan-delete** (no
  consumer; DRY RUN → the tech lead OK → delete) · **pending-removal** (plaintext/dead Lambda env key an
  open PR removes) · **deleted / removed** (kept for the log).

## Summary (27/11/2026)

| | Count |
|---|---|
| Rows | 198 (S296, 27/11/2026): 67 Secrets Manager (56 live: 54 keep, 2 open-item; 11 deleted), 64 GitHub (46 live: 45 keep, 1 open-item; 1 planned; 17 deleted/removed), 14 Vercel (all deleted), 4 Lambda env (all removed), 18 vendor (17 live, 1 orphan-delete), 31 keys, certificates, domains and local credentials (30 live, 1 orphan-delete). Rotation classes: see [Rotation](#rotation) |
| Changed 27/12/2026 (S325, AA-1182) | Eight GitHub names that workflows on `main` read and no row covered. **keep** (set in the E2E Dev run of 26/12): AA-Partner environment `e2e` `E2ECRMAGENTPASSWORD`, `E2ECRMAGENTTOTP`, `E2ECRMSTUDIOOWNEREMAIL`, `E2ECRMSTUDIOOWNERPASSWORD`, `E2ECRMSTUDIOOWNERTOTP`. **planned** (presence not checked): AA-Partner `E2ECRMINVITEOWNERPASSWORD`, `E2ECRMINVITEOWNERTOTP`; AA-Ecosys `LINEAR_PLAN_SYNC_KEY`. The rotation notes of the JWT key, Redis AUTH and the TripPlanner keys follow the reworked [key ceremony](../ops/runbooks/key-ceremony.md). No secret was rotated |
| Changed 05/12/2026 (S305, AA-1183 + AA-1004) | Vendor GitHub: the tech lead's personal GitHub account holds **0 PATs**; the MCP plugin token is the one fine-grained PAT on the company GitHub account; 7 old OAuth app grants on the personal account revoked (GitHub Android, CLI and VS Code kept). The OC-084 e2e-tenant secrets are gone (list-secrets including planned deletion is empty). acc2 operations use the Identity Center profile `aa365-sso`; the two ops keys (GitHub App aa-agent, Linear) admit the AA-Admin permission set (Infra #1138); break-glass secrets stay on the MFA path. |
| Changed 29/11/2026 (S298, AA-1192) | **planned** GitHub AA-Website environment `dev` `WEBSITE_DEPLOY_ROLE_ARN`, `WEBSITE_BUCKET` and `WEBSITE_DISTRIBUTION_ID` (identifiers of the commercial site deploy; the repo is new). Counts in the Rows line not re-tallied |
| Changed 28/11/2026 (S297, AA-1183 part 2) | The aa-ecosys-ci-bot private key moved into one environment `ci-bot` per repo (default branch only, no reviewers), with a new key: six rows `github:<repo>/ci-bot` **keep**, the six old copies (`release` x4, `ci-hygiene`, AA-CIS-Infra repo level) **deleted**; six `AA_CI_BOT_APP_ID` rows (store `github-var:`, class identifier); the App row's `last_rotated` is 2026-11-28. Weekly rotation check: section "Weekly rotation check" (Rotation) |
| Changed 28/11/2026 (S297 close, AA-1183 + AA-1182) | Live facts of 28/11: the new aa-ecosys-ci-bot key is in the environment `ci-bot` of all six repos, the six old copies are deleted, the **old App private key** still waits for the tech lead in the App settings; `aa-cis/dev/rds` scheduled for deletion (7-day recovery window, deletion date 2026-12-05) and `TF_VAR_DB_PASSWORD` deleted -> **deleted**; the RDS-managed master `rds!db-<id>` -> **keep** (180-day automatic rotation on since 28/11; exact name not written in this public repo); the tech lead deleted the three unused fine-grained PATs (the GitHub tokens row keeps only the `gho_` token), revoked the Vercel account tokens and deleted the acc1 legacy static key in IAM -> **deleted** (local profile entry: tech lead hand step); `AA_CI_BOT_APP_ID` set on AA-Partner. Counts in the Rows line not re-tallied |
| Changed 28/11/2026 (S297, AA-1182) | RDS manages the master password of `aa-cis-dev-db` (180-day rotation): new **planned** row `rds!db-<id>` (exact name after the apply, then keep); `aa-cis/dev/rds` and its GitHub copy `TF_VAR_DB_PASSWORD` -> **orphan-delete** (only the DB Migrate fallback reads the old DSN; both deleted after the switch is verified). Pre-pilot key ceremony: [key ceremony runbook](../ops/runbooks/key-ceremony.md). |
| Changed 28/11/2026 (S297, AA-1110) | **planned** GitHub AA-CIS-Infra `CHAT_ALERTS_SLACK_TEAM_ID` and `CHAT_ALERTS_SLACK_CHANNEL_ID` (the Slack workspace and channel of the chat alert channel, `TF_VAR_chat_alerts_slack_*`; repo level, never committed). Counts in the Rows line not re-tallied |
| Changed 27/11/2026 (S296, AA-1183 part 1) | Register v2: a rotation block per row (class, interval, owner role, hand-written `last_rotated`, `next_due`, `copy_of`), parser and checks in `tools/security/secrets_register.py`. Added: Secrets Manager `tripplanner/dev/tenant-assertion-key`, `crm/dev/e2e-test-crm/pilot-rehearsal-01-agent` / `-owner`, `crm/dev/e2e-test-studio/viewer`, three tenant `acp/*` secrets; GitHub `GOLDEN_GUARD_KEY` (CIS), seven AA-CIS-Infra names (identifiers, env `dev` and `dev-db-auto` `AWS_ROLE_ARN`), two AA-Partner env `e2e` names, a new AA-Ecosys section (four identifiers and the `ci-hygiene` copy of the CI bot key); Cognito client secrets, KMS keys, ACM certificates, the RDS server CA, IAM keys, domains, root users, local agent-machine credentials. Flipped to **deleted** (gone live): the 4 `aa-cis/dev/e2e-tenant/*` (deletion window), `aa-cis/dev/admin-secret-preview`, six Vercel-era GitHub secrets, AA-CIS-Infra env `prod` `AWS_ROLE_ARN`, the 8 variables of the deleted Vercel projects. **planned → keep**: `aa-cis/dev/admin-web`, `booking/dev/admin-web`, `crm/dev/e2e-test-crm/lt-agent`, `tripplanner/dev/tenant-assertion-key`, GitHub `BEDROCK_ACCT_PAYER_ID`, the three `E2EPORTAL*`. The RDS master `aa-cis/dev/rds` was rotated 27/11/2026 (S295); its GitHub copy `TF_VAR_DB_PASSWORD` still shows 07/07 in the S295 listing |
| Drift check (S296, Secrets Manager + GitHub) | **`diff = 0`** against the live `list-secrets` (27/11, 60 names: 56 live + 4 in the deletion window) and the 27/11 GitHub listing per repo and environment (was 28 before this update: 21 unregistered names, 6 planned rows that exist, 1 store moved). Vercel: no project left; Lambda env not re-read |
| Changed 25/11/2026 (S294, AA-948) | `crm/dev/web` gains one planned key, `mapbox_public_token`: the URL-restricted public Mapbox token (pk.) of the CRM proposal builder's map, written by AA-CIS-Infra `tools/identity/crm_dev_identity.py web-mapbox-token`, mapped into the CRM web task as `MAPBOX_PUBLIC_TOKEN` only while `crm_web_mapbox_enabled` is true (no new secret). Low sensitivity: it reaches the browser by design and only works from the agency host. Counts in the Rows line unchanged |
| Changed 17/11/2026 (S283, AA-1110) | **planned** GitHub AA-CIS-Infra `ALERT_EMAIL_SECONDARY` (the second alert recipient of the aa365 alerts topic, `TF_VAR_alert_email_secondary`; repo level, never committed). Counts in the Rows line not re-tallied |
| Changed 12/11/2026 (S278, AA-1095) | **planned** GitHub AA-CIS-Infra `BEDROCK_ACCT_PAYER_ID` (acc1's account ID for the aa365 plans, the `MGMT_ACCOUNT_ID` pattern); item 9: acc1 still holds no secret. Counts in the Rows line not re-tallied |
| Changed 12/11/2026 (S278, AA-1092) | **planned** `tripplanner/dev/tenant-assertion-key` (secret shell of AA-CIS-Infra `modules/environment/tripplanner.tf`, filled and rotated by `tools/identity/tripplanner_assertion_key.py`): the TripPlanner tenant assertion signing key, separate from `tripplanner/dev/api-key` (S278 system audit M19). Readers: the TripPlanner browse + assembly Lambdas and the ECS service `aa-tripplanner-dev-web` (its `current` field only). Flip to **keep** once the orchestrator has filled it. Counts in the Rows line not re-tallied |
| Changed 09/11/2026 (S274, AA-1060) | `aa-cis/dev/e2e-wordpress-test` (**keep**) gets a second consumer: the WordPress test site sidecar of the Booking admin task (AA-CIS-Infra `modules/environment/test_wp.tf`) reads it at container start; no new secret ($0 design). Counts in the Rows line not re-tallied |
| Changed 08/11/2026 (S273, AA-1004) | GitHub AA-CIS-Infra: `MGMT_ACCOUNT_ID` and `MGMT_TFVARS` registered as **keep** (in use since S259, never registered); new **keep** `MGMT_ORG_ID` (the AA organization ID for the nonprod account's organization admin role, AA-CIS-Infra `accounts/aa365/org_access.tf`; set 08/11/2026 before the Infra branch that reads it was pushed). Counts in the Rows line not re-tallied |
| Changed 08/11/2026 (S272, AA-1038 Vercel retirement) | TripPlanner Vercel retirement (root runbook [tripplanner-web-ecs-cutover](../ops/runbooks/tripplanner-web-ecs-cutover.md) section 4; the frontend runs on ECS behind CloudFront since the S272 cut-over): every `vercel:aa-tripplanner` row and GitHub AA-TripPlanner-Web `VERCEL_TOKEN` **-> orphan-delete** (the orchestrator deletes the project and the GitHub secret after the TripPlanner PR merges; flip them to **deleted** then); the TripPlanner `VERCEL_AUTOMATION_BYPASS_SECRET` row stays **removed** (no reader); `vendor:vercel` account tokens **-> orphan-delete** (no ecosystem Vercel project left); `tripplanner/dev/web` and GitHub `TP_MAPBOX_PUBLIC_TOKEN` **planned -> keep** (created 08/11/2026); the Secrets Manager rows lose their Vercel copy consumers. Counts in the Rows line not re-tallied |
| Changed 07/11/2026 (S272, AA-1038) | R5 hosting (root ADR 0019 d23, the TripPlanner frontend on ECS behind CloudFront; runbook [tripplanner-web-ecs-cutover](../ops/runbooks/tripplanner-web-ecs-cutover.md)): **planned** `tripplanner/dev/web` (secret shell of AA-CIS-Infra `modules/environment/tripplanner_web.tf`, filled by `tools/identity/tripplanner_web_secret.py`) and GitHub AA-TripPlanner-Web `TP_MAPBOX_PUBLIC_TOKEN`; `tripplanner/dev/api-key`, `tripplanner/dev/cognito-bff-key` and `tripplanner/dev/cognito-signup-proof-key` gain the ECS service `aa-tripplanner-dev-web` as a reader (its own execution role); `aa-cis/dev/tripplanner-revalidate-hmac` gains a copy in `tripplanner/dev/web`. The `vercel:aa-tripplanner` rows stayed until the Vercel retirement (08/11/2026, row above). Counts in the Rows line not re-tallied |
| Changed 14/11/2026 (S280) | AA-1105 (root ADR 0022, AA Academy): `crm/dev/web` gains two planned keys, `academy_cognito_client_secret` and `academy_session_secret` (no new secret). Counts in the Rows line unchanged |
| Changed 07/11/2026 (S272) | AA-911 Vercel retirement (root runbook staff-web-ecs-cutover.md section 4, ADR 0019 d23): the Vercel projects `aa-cis-frontend` and `aa-booking-admin` are retired (the staff admins run on ECS). Every `vercel:aa-cis-frontend` and `vercel:aa-booking-admin` row, GitHub `VERCEL_TOKEN` (AA-CIS-App, AA-Booking) and `VERCEL_AUTOMATION_BYPASS_SECRET` (AA-CIS-App), and Secrets Manager `aa-cis/dev/admin-secret-preview` (the C9 Preview credential, no holder) **-> orphan-delete**. The Vercel rows go with the project deletion; flip them to **deleted** once the projects are gone. Counts in the Rows line not re-tallied |
| Changed 06/11/2026 (S271, bridge) | AA-911 (ADR 0006a A13): `aa-cis/dev/booking-jwt-signing-key` **keep -> orphan-delete** (the CIS -> Booking bridge is retired; deletion with a 7-day recovery window after the CIS deploy). Counts in the Rows line not re-tallied |
| Changed 06/11/2026 (S271) | AA-911 (root ADR 0019 d23, staff frontends on ECS): **planned** `aa-cis/dev/admin-web` and `booking/dev/admin-web` (secret shells of AA-CIS-Infra `modules/environment/staff_web.tf`, filled by `tools/identity/staff_web_secret.py`); `aa-cis/dev/admin-secret` gains the CIS admin service `aa-cis-dev-admin` as a reader (its own execution role; the Booking admin service has its own role and reads only `booking/dev/admin-web`). Counts in the Rows line not re-tallied |
| Changed 05/11/2026 (S269) | `aa-llm/dev/anthropic-direct` **planned → keep**: created 05/11/2026 by the plug-in script ([runbook](../ops/runbooks/llm-anthropic-api-key.md), AA-1026); connection `anthropic-direct` on, 150 USD a month hard stop. Rows line re-tallied |
| Changed 30/10/2026 (S258) | **planned** `aa-llm/dev/anthropic-direct` (AA-1002 S2: the Anthropic API key, created by the tech lead with the [runbook](../ops/runbooks/llm-anthropic-api-key.md)). Created S269, see above |
| Changed 04/11/2026 (S267, AA-1036 R3 slice 3) | Tenant API keys removed (root ADR 0019 d6): Secrets Manager `aa-cis/dev/e2e-tenant/{atlas-hearth,terra-family,trail-pulse,wildkind-travel}` → **orphan-delete** (the CIS key copy sync and the CIS task role grant on them are removed; delete after the CIS deploy). Counts in the Rows line not re-tallied |
| Changed 04/11/2026 (S267) | AA-1036 (R3 slice 2 retire): `crm/dev/portal-sentry-dsn` → **deleted** with the Content studio service (it was never mapped); `crm/dev/web` loses its studio reader. Counts in the Rows line not re-tallied |
| Changed 28/10/2026 (S256) | AA-979 P2b clean-up: GitHub AA-Partner `VERCEL_TOKEN`, `VERCEL_PORTAL_BYPASS_SECRET`, `E2E_TENANT_API_KEY` → **orphan-delete** (the Vercel project `aa-cis-portal` and its workflow are deleted; API-key sign-in off); three **planned** rows `E2EPORTALEMAIL`, `E2EPORTALPASSWORD`, `E2EPORTALTOTP` (the portal smoke's partner sign-in). Counts in the Rows line not re-tallied |
| Changed 25/10/2026 (S250) | Secrets Manager: new `aa-cis/dev/redis-auth`, `tripplanner/dev/cognito-bff-key`, `tripplanner/dev/cognito-signup-proof-key`, `crm/dev/mail-oauth` (shell, no value until the OAuth clients exist); 10 S248–S249 names registered; `crm/dev/database-url`, `crm/dev/sentry-dsn`, `aa-cis/dev/tripplanner-revalidate-hmac`, `aa-ecosys/ops/linear-api-key` planned → keep. GitHub: AA-Partner rows (`VERCEL_TOKEN` team token `aa-partner-ci`, expires 23/04/2027; `VERCEL_PORTAL_BYPASS_SECRET` and `E2E_TENANT_API_KEY` moved from AA-CIS-App, deleted there). Vercel aa-tripplanner: `TP_SESSION_SECRET`, `TP_COGNITO_BFF_KEY`, `TP_COGNITO_SIGNUP_PROOF_KEY` |
| Drift check (S250, AWS inventory only) | **`diff = 0`** for Secrets Manager acc2 (was 17 before the update: 14 unregistered names + 3 rows still planned in the YAML although the secrets exist). GitHub and Vercel not re-listed this update (AA-Partner scopes taken from the workflows' environments) |
| Changed 22/10/2026 (S247) | GitHub AA-CIS-Infra `ROOT_REPO_DOCS_TOKEN` **deleted** (Infra docs workflows on the `aa-ecosys-ci-bot` App token, AA-CIS-Infra #281); vendor rows: three unused GitHub PATs, revoke recommended (pending the tech lead); DataForSEO password exposed in public AA-CIS-Infra history, rotation declined for now (the tech lead, ADR 0014 amendment). Drift check not re-run (no fresh inventories) |
| Drift check (S245, all four inventories) | **`diff = 0`** (was 8 before this update). Not checked: GitHub org secrets (the listing answers 403, no org-admin scope; no `github:org` row) |
| Orphans | 4 Secrets Manager — **deleted 19/10/2026**, recovery until 18/11 (`aa-cis/dev/api-keys`, `aa-cis/dev/acp-webhook-secret`, `aa-cis/dev/acp-partner-api`, `tripplanner/dev/mapbox-geocoding-token`); 2 GitHub — **deleted 17/10/2026** (AA-866: `VERCEL_DEPLOY_HOOK`, `ACPCORE_READ_TOKEN`), absent on 20/10; the repo-level `ADMIN_SECRET` and `AWS_ROLE_ARN` on AA-CIS-App are absent too |
| Plaintext secret in a Lambda env | none: `TRIPPLANNER_API_KEY` and the dead `MAPBOX_GEOCODING_TOKEN_ARN` left both TripPlanner Lambdas with I2 (19/10); the ops-probe `ADMIN_SECRET` left with I1 (Infra #195) |
| Planned rows | 0: the 4 planned in S243 exist now (GitHub `VERCEL_PORTAL_BYPASS_SECRET`, `E2E_TENANT_API_KEY`, env `e2e` `E2E_MAIL_ROLE_ARN`; Vercel aa-booking-admin `COGNITO_BOOKING_STAFF_CLIENT_SECRET`) and are `keep` |
| Added S245 | GitHub AA-TripPlanner-Web `AWS_DEPLOY_ROLE_ARN` (role ARN, AA-902); Secrets Manager `aa-ecosys/ops/linear-api-key` (Linear export + archive tool) |
| Rotated / revoked 20/10/2026 (S245) | local gh / MCP OAuth token (`gho_`, the tech lead); old Mapbox geocoding token revoked in the Mapbox account (geocoding API now 401) |
| Rotated 19/10/2026 (S244) | `aa-cis/dev/admin-secret` (I6), `aa-identity/dev/breakglass` (password + TOTP), `aa-cis/dev/db-migrator` (value first written by script, X1 S20) |
| Rotation enabled in Secrets Manager | 0 of 30 live |

## How to run the drift check

The checker lives in AA-CIS-Infra: `tools/secrets/register_check.py` (stdlib + PyYAML). It reads
only inventories you collected (names and dates), never calls `GetSecretValue`, prints names only,
and exits 0 when `diff = 0`, 1 on any difference, 2 on bad input. Collect the inventories into the
session scratch folder (single-line commands):

```bash
D=/home/nghiep/projects/AA-Ecosys/.tmp-session/<session>/secrets-inventory; mkdir -p $D/gh
aws secretsmanager list-secrets --include-planned-deletion --profile aa365-sso --region us-west-1 --output json > $D/list-secrets.json
for f in $(aws lambda list-functions --profile aa365-sso --region us-west-1 --query 'Functions[].FunctionName' --output text); do echo "\"$f\": $(aws lambda get-function-configuration --function-name $f --profile aa365-sso --region us-west-1 --query 'keys(Environment.Variables || `{}`)' --output json),"; done | sed '$ s/,$//' | { echo '{'; cat; echo '}'; } > $D/lambda-env.json
for r in AA-CIS-App AA-Booking AA-TripPlanner-Web AA-CIS-Infra AA-Ecosys; do gh secret list -R AdventureAsia365-Ecosys/$r --json name,updatedAt > $D/gh/$r.json; done
gh secret list -R AdventureAsia365-Ecosys/AA-CIS-App --env dev --json name,updatedAt > $D/gh/AA-CIS-App@dev.json
gh secret list -R AdventureAsia365-Ecosys/AA-CIS-Infra --env prod --json name,updatedAt > $D/gh/AA-CIS-Infra@prod.json
gh secret list --org AdventureAsia365-Ecosys --json name,updatedAt > $D/gh/org.json
```

Add one `<repo>@<env>.json` per environment that
`gh api repos/AdventureAsia365-Ecosys/<repo>/environments` lists (e.g. `AA-CIS-App@e2e.json` once
AA-816 creates it). For Vercel, save the env names of each project (Vercel MCP `filter_project_envs`,
no decrypt) as `{"aa-cis-frontend": [{"key": "...", "target": ["..."]}], ...}` in `$D/vercel.json`.
Then, from the AA-CIS-Infra checkout:

```bash
python3 tools/secrets/register_check.py --register /home/nghiep/projects/AA-Ecosys/docs/security/secrets-register.yaml --aws $D/list-secrets.json --gh $D/gh --vercel $D/vercel.json --lambda-env $D/lambda-env.json
```

Rules it applies:

- Every Secrets Manager and GitHub secret name must have a row (`UNREGISTERED` otherwise).
- Vercel and Lambda env also hold plain config, so only secret-looking names (SECRET, KEY, TOKEN,
  PASSWORD, CREDENTIAL; not `*_ARN`/`*_NAME`/`*_HEADER`/`*_ID`; for Vercel not `NEXT_PUBLIC_*`)
  need a row (`UNREGISTERED` / `LAMBDA-ENV-SECRET`).
- `keep` / `open-item` / `pending-x1` rows must exist (`MISSING`, or `SCHEDULED-FOR-DELETION`).
  `planned` rows must not exist yet (`PLANNED-NOW-PRESENT`: flip them to `keep`).
  `orphan-delete` / `pending-removal` / `deleted` / `removed` rows must be gone or scheduled for
  deletion (`STILL-PRESENT`).
- Stores without an inventory, and `vendor:*` rows, are listed as "not checked".

First run (19/10/2026, `--aws` + `--lambda-env` only; GitHub and Vercel wait for M0): `diff = 7`,
exactly the work AA-878 I2 and M2 still have to do.

```text
STILL-PRESENT lambda-env:aa-tripplanner-dev-assembly MAPBOX_GEOCODING_TOKEN_ARN (register: pending-removal)
STILL-PRESENT lambda-env:aa-tripplanner-dev-assembly TRIPPLANNER_API_KEY (register: pending-removal)
STILL-PRESENT lambda-env:aa-tripplanner-dev-browse TRIPPLANNER_API_KEY (register: pending-removal)
STILL-PRESENT secretsmanager:acc2 aa-cis/dev/acp-partner-api (register: orphan-delete)
STILL-PRESENT secretsmanager:acc2 aa-cis/dev/acp-webhook-secret (register: orphan-delete)
STILL-PRESENT secretsmanager:acc2 aa-cis/dev/api-keys (register: orphan-delete)
STILL-PRESENT secretsmanager:acc2 tripplanner/dev/mapbox-geocoding-token (register: orphan-delete)
diff = 7
```

S244 run (19/10/2026, evening; `--aws` + `--lambda-env`, 8 Lambda functions; GitHub and Vercel still need the main
session's listing): before this update `UNREGISTERED secretsmanager:acc2 aa-cis/dev/admin-secret-preview`
(`diff = 1`); after it `diff = 0`. The TripPlanner Lambda env keys (`pending-removal` rows) are already gone, so those
rows can flip to `removed`.

The "register matches" bullet of AA-878 is met when a fresh run with all four inventories prints
`diff = 0`: I2 applied, M2 deletions done and those rows flipped to `deleted`/`removed`, the
planned rows created and flipped to `keep`. Run it again at every quarterly access review.

**S245 run (20/10/2026), all four inventories.** Inputs, names only: AWS `list-secrets` (33 names) and Lambda env
keys (8 functions) collected read-only on 20/10; GitHub secret names per repo, per environment (AA-CIS-App
`dev`/`e2e`/`Preview`/`prod`/`Production`/`staging`, AA-Booking `dev`/`Preview`/`Production`, AA-TripPlanner-Web
`Preview`/`Production`, AA-CIS-Infra `dev`/`prod`/`staging`; AA-Ecosys has none) listed by the main session on
20/10; Vercel env names of `aa-cis-frontend`, `aa-tripplanner` and `aa-booking-admin` (Vercel MCP, no decrypt; the
team has no other project). The org-level listing answered 403 (the `gho_` token has no org-admin scope), so
`github:org` is not checked; the register has no org row. Dependabot secret lists are empty in all five repos.

Before the S245 update:

```text
MISSING github:AA-Booking VERCEL_AUTOMATION_BYPASS_SECRET (register: keep)
MISSING github:AA-CIS-App AWS_ROLE_ARN (register: open-item)
MISSING github:AA-TripPlanner-Web VERCEL_AUTOMATION_BYPASS_SECRET (register: keep)
PLANNED-NOW-PRESENT github:AA-CIS-App E2E_TENANT_API_KEY (set status: keep)
PLANNED-NOW-PRESENT github:AA-CIS-App VERCEL_PORTAL_BYPASS_SECRET (set status: keep)
PLANNED-NOW-PRESENT github:AA-CIS-App/e2e E2E_MAIL_ROLE_ARN (set status: keep)
PLANNED-NOW-PRESENT vercel:aa-booking-admin COGNITO_BOOKING_STAFF_CLIENT_SECRET (set status: keep)
UNREGISTERED github:AA-TripPlanner-Web AWS_DEPLOY_ROLE_ARN
diff = 8
```

After it (31 stores checked: `secretsmanager:acc2`, 19 GitHub repo/env scopes, 3 Vercel projects, 8 Lambda functions):

```text
not checked (no inventory or documentation only): 12 stores
diff = 0
```

Row changes: the 4 planned rows → `keep`; AA-CIS-App repo-level `AWS_ROLE_ARN` → `removed` (open item 6 closed);
Booking and TripPlanner `VERCEL_AUTOMATION_BYPASS_SECRET` → `removed` (absent; their workflows treat it as optional);
`VERCEL_DEPLOY_HOOK` and `ACPCORE_READ_TOKEN` `orphan-delete` → `deleted` (17/10, AA-866: absent, so the checker had
nothing to flag, but the rows were stale); the three TripPlanner Lambda `pending-removal` rows → `removed`; new
`AWS_DEPLOY_ROLE_ARN` row; `last_changed` filled from the GitHub `updatedAt` where it was `TBD-M0`.

## Open items

1. ~~**Vercel Preview `ADMIN_SECRET`** (the god-key on every preview) → a low-privilege credential.~~
   **Closed 19/10/2026 (S244, AA-816 C9 + I6).** CIS #858: the API admin-secret guards accept a verified Cognito
   principal; the new `aa-cis/dev/admin-secret-preview` (read by the API by the code-constant name in
   `api/core/staff_credential.py`) gives a principal capped at viewer, never the machine. The Vercel
   preview `ADMIN_SECRET` held that value until the project was retired (S272); preview smoke in viewer mode 59 passed / 7 skipped (CIS #859). The main
   `aa-cis/dev/admin-secret` was rotated the same day (new → 200, old → 403); its copies are now only GitHub
   AA-CIS-App env `dev` and Vercel Production.
2. **CIS task role secret reads:** narrowed by X1 S19 (Infra #204) and S261 (Infra #541, AA-873). Remaining
   follow-ups and their detail: Linear AA-873.
3. **0 rotations configured in Secrets Manager** (`RotationEnabled` null on every secret). Since register v2
   (S296) each row carries its class, interval, hand-written `last_rotated` and `next_due` ([Rotation](#rotation));
   the weekly check that turns overdue or unknown rows into findings is AA-1183 part 2.
4. **Full-admin E2E accounts** (narrowed S244): AA-878 N1 is done — GitHub `E2E_ADMIN_*` hold the viewer
   account, so `e2e-claude-code` is no longer on every PR preview; with the Preview credential a legacy admin
   login on a Preview reaches only viewer rights. Still open: disable `e2e-claude-code-2` (decision D4 / cutover
   N-F, needs an owner Cognito session on the Staff page, the tech lead); disable `e2e-claude-code` at S2 (the API
   `/auth/admin-login` answers until then).
5. **Vercel aa-cis-frontend `ADMIN_PASSWORD` / `ADMIN2_PASSWORD` (and their usernames) and
   `INTERNAL_API_KEY`**: no reader in AA-CIS-App code on `main`. Confirm and delete by hand (not in
   the M2 list yet). All still present on 20/10 (S245). Also on 20/10: Vercel flags `SENTRY_AUTH_TOKEN`,
   `ADMIN2_PASSWORD` and aa-tripplanner `TRIPPLANNER_API_KEY` (Development + Preview) as `readable-secret`
   (type Encrypted, not Sensitive); re-create them as Sensitive by hand (access review F-5).
6. ~~**AA-CIS-App repo-level `AWS_ROLE_ARN`**~~ **Closed 20/10/2026 (S245):** absent in the GitHub listing; the
   env `dev` copy is the only one.
7. **Repo-level secrets readable from any branch** (S241 P0-1): `VERCEL_TOKEN` on AA-CIS-App, AA-Booking and
   AA-TripPlanner-Web; `TF_VAR_DB_PASSWORD` on AA-CIS-Infra. The repo-level `ADMIN_SECRET` is gone (S244); the
   rotated copy lives only in env `dev`. `E2E_ADMIN_*` stay repo-level but hold only the viewer account now.
   ~~`ROOT_REPO_DOCS_TOKEN` is a personal access token~~ deleted 22/10/2026 (S247): the Infra docs workflows
   use the `aa-ecosys-ci-bot` App token (AA-CIS-Infra #281).
8. **Terraform state still holds values**: `random_password.tripplanner_api_key` (by design: the
   secret is the source of truth) and the Cognito app client secrets. The ops-probe admin secret
   left state with I1.
9. **acc3 secrets** (`nghiep_aa365`): not inventoried yet. The main session lists their names (M0 d) and adds
   rows. acc1 (a personal account) was removed from the ecosystem on 2026-10-28 (AA-998): the re-inventory after
   the clean-up found 0 Secrets Manager secrets in us-west-1. The us-east-1 tag listing of the same inventory still
   showed one old secret `aa/dev/db_credentials` (pre-acc2 stack), outside the us-west-1 clean-up; the tech lead
   deletes it after a DRY RUN. No ecosystem secret may be created there. That still holds after AA-1095 (S278, ADR
   0001a Note S278): acc1 serves the Bedrock chat models through one invoker role and holds no secret. The gateway
   reaches it with the CIS task role and an ExternalId (an identifier, not a secret); the account ID reaches the CIS
   tasks as the plain environment variable `BEDROCK_ACCT_PAYER` set by AA-CIS-Infra (from the GitHub secret
   `BEDROCK_ACCT_PAYER_ID`, so the public Infra repo holds no acc1 ID), like `BEDROCK_ACCT_PRIMARY` for acc3.
10. **CI apply role secret access:** narrowed in S261 (Infra #541, boundary Denies, AA-873). Remaining follow-ups
    and their detail: Linear AA-873 / AA-806.
11. **Infra main lost the S250 Terraform for four secrets (S250 close):** AA-CIS-Infra `main` af8ac53 (#380, schema
    drift report) was squashed from a stale branch and dropped `accounts/aa365/crm_mail.tf` (`crm/dev/mail-oauth`),
    the traveller BFF secrets in `identity.tf` (`tripplanner/dev/cognito-bff-key`, `cognito-signup-proof-key`) and the
    Redis AUTH wiring in `modules/ecs` (`aa-cis/dev/redis-auth` stays in `modules/elasticache`), among other files.
    The secrets exist live and in state. Restore the files from 5bdde4d before any `terraform-apply` from `main`;
    a plan must then show no changes.

## Who can read the RDS master (X1 S19)

AA-1182 (S297): RDS manages the master password (secret `rds!db-<id>`, 180-day automatic rotation since 28/11/2026). `aa-cis/dev/rds` is scheduled for deletion (28/11/2026, recovery window until 2026-12-05); the table below is its history. DB Migrate reads the managed secret in the migrator task the same way (roles/ files, set-password, run-script only).

Since 19/10/2026 (S243, Infra #203 + #204, AA-860; migrator rows updated for X1 S22, Infra #225, S244):

| Principal | Reads `aa-cis/dev/rds`? | Why |
|---|---|---|
| CIS api + worker containers (task role) | **No** — explicit Deny, verified 20/20 AccessDenied after IAM propagation (~8 min) | X1 S19 Deny on `aa-cis/<env>/rds-??????` (master only; `rds-app-user` / `rds-cis-app` stay readable) |
| CIS api + worker `DATABASE_URL` | No — now `aa-cis/dev/rds-cis-app` (`cis_app`) | X1 S18 |
| ECS execution role | No longer for the migrator `DATABASE_URL`: it injects `aa-cis/dev/db-migrator` since X1 S22 | Infra #225 |
| DB Migrate / Schema Dump / isolation probe / Tour Liveness Gate (migrator task) | Only inside the task (`MASTER_DSN_ID`, migrator task role) for `roles/` files, `set-password` and `run-script` (the nightly DB Tour Liveness Gate is one READ_ONLY run-script, AA-986); every other file runs with the `db_migrator` login | X1 S22; probe 58/58 after S22, `sessions.master_break_glass_only` pass |
| Humans with the admin profile (`aa365-sso`, or the MFA fallback `aa365-admin`) | Yes | Break-glass only (DM-8.9); prefer DB Migrate `mode=run-script` |
| Agent ECS exec scripts | **No** | They use the container `DATABASE_URL` (`cis_app`); see `docs/ops/runbooks/ecs-exec-s3-mediated.md` |
| CI role `aa-cis-infra-tf-apply` (any AA-CIS-Infra workflow on `main` in env `prod`: terraform-apply, db-migrate, db-schema-dump, db-isolation-probe) | **Yes** — and every other secret, `booking/*` and `tripplanner/*` included | AWS managed policy `SecretsManagerReadWrite` (one of the ten on the apply role, AA-806); the `tf_apply_boundary` boundary starts with Allow `*` and none of its Deny statements cover `secretsmanager`. Env `prod` has no GitHub protection rule; the only gate is the OIDC `ref = refs/heads/main` claim (AA-866). Open item 10, access review F-7 |

The same Deny covers `aa-cis/dev/db-migrator`, `booking/*` and `tripplanner/*` for the CIS task role. It does
not apply to the apply role above.

## Deletion log

Filled in by AA-878 step M2: DRY RUN list → the tech lead OK → `delete-secret --recovery-window-in-days 30`
→ independent re-list. Restore within 30 days:
`aws secretsmanager restore-secret --secret-id <name> --profile aa365-sso --region us-west-1`.

| Date | Store | Name | Evidence of no consumer | Command / who | Recovery until |
|---|---|---|---|---|---|
| 2026-10-19 | Secrets Manager acc2 | `aa-cis/dev/api-keys` | No reader on main of any repo (register row, M2 DRY RUN); Terraform-managed ones forgotten from state first (Infra #207) | `delete-secret --recovery-window-in-days 30` (main session, the tech lead OK S243) | 2026-11-18 |
| 2026-10-19 | Secrets Manager acc2 | `aa-cis/dev/acp-webhook-secret` | No reader on main of any repo (register row, M2 DRY RUN); Terraform-managed ones forgotten from state first (Infra #207) | `delete-secret --recovery-window-in-days 30` (main session, the tech lead OK S243) | 2026-11-18 |
| 2026-10-19 | Secrets Manager acc2 | `aa-cis/dev/acp-partner-api` | No reader on main of any repo (register row, M2 DRY RUN); Terraform-managed ones forgotten from state first (Infra #207) | `delete-secret --recovery-window-in-days 30` (main session, the tech lead OK S243) | 2026-11-18 |
| 2026-10-19 | Secrets Manager acc2 | `tripplanner/dev/mapbox-geocoding-token` | No reader on main of any repo (register row, M2 DRY RUN); Terraform-managed ones forgotten from state first (Infra #207) | `delete-secret --recovery-window-in-days 30` (main session, the tech lead OK S243) | 2026-11-18 (the token itself revoked at Mapbox 20/10, so a restore gives a dead value) |
| 2026-10-17 | GitHub AA-CIS-App (repo) | `VERCEL_DEPLOY_HOOK` | No workflow on main references it (AA-866) | deleted under AA-866 (main session); absent in the S245 listing 20/10 | none (GitHub secrets have no recovery) |
| 2026-10-17 | GitHub AA-CIS-App (repo) | `ACPCORE_READ_TOKEN` | No workflow on main references it; AA-ACP-Core archived | deleted under AA-866 (main session); absent in the S245 listing 20/10. The PAT behind it still needs revoking (the tech lead) | none |
| 2026-10-25 | GitHub AA-CIS-App (repo) | `VERCEL_PORTAL_BYPASS_SECRET` | No workflow on CIS main references it after the portal moved to AA-Partner (AA-979 P2a-3, CIS #997) | deleted by the main session (S250); the value now lives in AA-Partner | none (GitHub secrets have no recovery) |
| 2026-10-25 | GitHub AA-CIS-App (repo) | `E2E_TENANT_API_KEY` | Same: the portal smoke runs from AA-Partner (AA-979 P2a-3) | deleted by the main session (S250); copy kept in AA-Partner | none (GitHub secrets have no recovery) |

## Rotation

Register v2 (AA-1183 part 1, S296): every YAML row has a `rotation` block. The format, the rules and the parser live in
[`tools/security/secrets_register.py`](../../tools/security/secrets_register.py) (`validate`, `schedule`, `md`); the
weekly rotation and expiry check (AA-1183 part 2) reads the same blocks. `last_rotated` is written by hand: the
Secrets Manager `LastChangedDate` moves on tag edits and the current version date moves on host-only DSN changes
(AA-829), so neither is a rotation date.

| Class | Rows | Rule |
|---|---|---|
| `scheduled` | DB passwords, JWT, admin and M2M secrets (180 days); HMAC, BFF, webhook and Redis keys, GitHub App keys, staff OAuth client secrets, other vendor keys, E2E users (365 days); asymmetric signing keys (730 days, by hand); IAM access keys and personal access tokens (90 days) | A person rotates it before `next_due` (never later than `last_rotated` + `interval_days`; earlier when an event such as the key ceremony comes first). `unknown` is a finding. |
| `auto` | Customer-managed symmetric KMS keys, ACM certificates, the RDS server certificate, domains on auto-renew | AWS or the registrar renews it. Watch `expires`: a certificate still not renewed 14 days before expiry is a finding; ACM sends an "approaching expiration" event 45 days ahead (AA-CIS-Infra rule, warns at 30 days). |
| `on-incident` | LLM vendor keys (tech lead decision S295: no schedule, a vendor-side spend limit instead), public tokens, Sentry DSNs, tenant credentials, vendor console logins | Rotated only on the listed `events` (suspected leak, abuse, a person leaving, offboarding). |
| `identifier` | Role ARNs, bucket names, regions, account IDs kept as secrets so the public repos never print them | Not a credential; never rotated. |
| `retired` | Rows with status deleted, removed, orphan-delete or pending-removal | Kept for the log; `next_due` is the revoke-by date of a credential that still exists. |

A copy row (`copy_of: "<store> <name>"`, for example the GitHub copies of the CI bot App key) has the class of its
primary and its own `last_rotated`; it takes the interval and next due date of the primary. A copy older than its
primary is stale. The schedule below is rendered from the YAML; edit the YAML, then run
`python3 tools/security/secrets_register.py md --write` (it also sets the Rotation and Status cells of the tables under
[Register](#register)). Docs lint runs `md --check` through the unit tests of `tools/security`.

<!-- rotation-schedule:begin (python3 tools/security/secrets_register.py md --write) -->

Rows by class: scheduled 82, auto 20, on incident 26, identifier 42, retired 56. The table lists every row that is not an identifier or gone, soonest first; a copy row takes the interval and next due date of its primary.

| Name | Store | Class | Every | Owner role | Last rotated | Next due | Expires | Also on | Method |
|---|---|---|---|---|---|---|---|---|---|
| `GitHub personal access tokens (pqnghiep1354)` | `vendor:github` | scheduled | 90 d | tech-lead | 2026-10-20 | 2027-01-18 | — | — | vendor-console |
| `human CLI access key (source of the admin profile)` | `iam:acc2` | scheduled | 90 d | tech-lead | 2026-11-17 | 2027-02-15 | — | staff-change, suspected-leak | manual |
| `aa-cis/dev/jwt-secret` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-09-01 | 2027-02-28 | — | key-ceremony, suspected-leak | manual |
| `aa-cis/dev/rds-app-user` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-09-10 | 2027-03-09 | — | key-ceremony | script |
| `tripplanner/dev/database-url` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-09-13 | 2027-03-12 | — | key-ceremony | script |
| `GitHub PAT of the MCP plugin` | `local:agent-machine` | scheduled | 90 d | tech-lead | 2026-12-28 | 2027-03-28 | — | suspected-leak | vendor-console |
| `GitHub read-only token of the agent shell (GH_TOKEN)` | `local:agent-machine` | scheduled | 90 d | tech-lead | 2026-12-28 | 2027-03-28 | — | suspected-leak | vendor-console |
| `lumiguides.it.com` | `domain:namecheap` | auto | — | registrar | — | — | 2027-04-04 | — | registrar |
| `booking/dev/database-url` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-10-14 | 2027-04-12 | — | key-ceremony | script |
| `ADMIN_SECRET` | `github:AA-CIS-App/dev` | copy of `aa-cis/dev/admin-secret` | 180 d | tech-lead | 2026-10-19 | 2027-04-17 | — | key-ceremony, suspected-leak, staff-change | manual |
| `aa-cis/dev/admin-secret` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-10-19 | 2027-04-17 | — | key-ceremony, suspected-leak, staff-change | manual |
| `aa-cis/dev/rds-cis-app` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-10-19 | 2027-04-17 | — | key-ceremony | script |
| `aa-m2m-dev-crm` | `cognito:aa-m2m-dev` | scheduled | 180 d | tech-lead | 2026-10-23 | 2027-04-21 | — | key-ceremony, suspected-leak | manual |
| `aa-crm/dev/m2m-booking-client` | `secretsmanager:acc2` | copy of `aa-m2m-dev-crm` | 180 d | tech-lead | 2026-10-25 | 2027-04-21 | — | key-ceremony, suspected-leak | manual |
| `crm/dev/database-url` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-10-23 | 2027-04-21 | — | key-ceremony | script |
| `auth.lumiguides.it.com` | `acm:us-east-1` | auto | — | aws | — | — | 2027-05-01 | — | aws |
| `api-booking.lumiguides.it.com` | `acm:us-west-1` | auto | — | aws | — | — | 2027-05-01 | — | aws |
| `img.lumiguides.it.com` | `acm:us-east-1` | auto | — | aws | — | — | 2027-05-07 | — | aws |
| `partner-dev.lumiguides.it.com` | `acm:us-east-1` | auto | — | aws | — | — | 2027-05-08 | — | aws |
| `go-dev.lumiguides.it.com` | `acm:us-east-1` | auto | — | aws | — | — | 2027-05-10 | — | aws |
| `partner-auth.lumiguides.it.com` | `acm:us-east-1` | auto | — | aws | — | — | 2027-05-10 | — | aws |
| `*.lumiguides.it.com` | `acm:us-east-1` | auto | — | aws | — | — | 2027-05-12 | — | aws |
| `*.lumiguides.it.com` | `acm:us-west-1` | auto | — | aws | — | — | 2027-05-23 | — | aws |
| `aa-cis/dev/db-migrator` | `secretsmanager:acc2` | scheduled | 180 d | tech-lead | 2026-12-10 | 2027-06-08 | — | key-ceremony | script |
| `partners.lumiguides.it.com` | `acm:us-east-1` | auto | — | aws | — | — | 2027-06-15 | — | aws |
| `api-cis-aa365.lumiguides.it.com` | `acm:us-west-1` | auto | — | aws | — | — | 2027-06-23 | — | aws |
| `api-cis.lumiguides.it.com` | `acm:us-west-1` | auto | — | aws | — | — | 2027-06-24 | — | aws |
| `server certificate rds-ca-rsa2048-g1` | `rds:aa-cis-dev-db` | auto | — | aws | — | — | 2027-07-07 | — | aws |
| `tripplanner/dev/api-key` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-09-13 | 2027-09-13 | — | key-ceremony | manual |
| `aa-cis/dev/typesafe` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-09-29 | 2027-09-29 | — | — | vendor-console |
| `Typesafe / Jev API key (account)` | `vendor:typesafe` | copy of `aa-cis/dev/typesafe` | 365 d | tech-lead | 2026-09-29 | 2027-09-29 | — | — | vendor-console |
| `aa-cis/dev/e2e-test-admin` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-08 | 2027-10-08 | — | go-live | script |
| `aa-cis/dev/geoapify` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-14 | 2027-10-14 | — | — | vendor-console |
| `Geoapify API key (account)` | `vendor:geoapify` | copy of `aa-cis/dev/geoapify` | 365 d | tech-lead | 2026-10-14 | 2027-10-14 | — | — | vendor-console |
| `aa-cis/dev/e2e-test-admin-2` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-16 | 2027-10-16 | — | go-live | script |
| `aa-workforce-dev-booking-staff` | `cognito:aa-workforce-dev` | scheduled | 365 d | tech-lead | 2026-10-17 | 2027-10-17 | — | key-ceremony, suspected-leak | script |
| `aa-workforce-dev-breakglass` | `cognito:aa-workforce-dev` | scheduled | 365 d | tech-lead | 2026-10-17 | 2027-10-17 | — | key-ceremony, suspected-leak | script |
| `aa-workforce-dev-cis-admin` | `cognito:aa-workforce-dev` | scheduled | 365 d | tech-lead | 2026-10-17 | 2027-10-17 | — | key-ceremony, suspected-leak | script |
| `E2E_ADMIN_PASSWORD` | `github:AA-CIS-App` | copy of `aa-cis/dev/e2e-test-viewer` | 365 d | tech-lead | 2026-10-19 | 2027-10-19 | — | — | script |
| `aa-cis/dev/e2e-test-viewer` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-19 | 2027-10-19 | — | — | script |
| `aa-identity/dev/breakglass` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-19 | 2027-10-19 | — | after-use, suspected-leak, staff-change | script |
| `aa-ecosys/ops/linear-api-key` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-20 | 2027-10-20 | — | — | vendor-console |
| `aa-ecosys/github/aa-agent-app-key` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-22 | 2027-10-22 | — | key-ceremony, suspected-leak, staff-change | manual |
| `GitHub App aa-agent` | `vendor:github` | copy of `aa-ecosys/github/aa-agent-app-key` | 365 d | tech-lead | 2026-10-22 | 2027-10-22 | — | key-ceremony, suspected-leak, staff-change | manual |
| `alias/crm-dev/data` | `kms:acc2` | auto | 365 d | aws | 2026-10-23 | 2027-10-23 | — | — | aws |
| `alias/crm-dev/ingest` | `kms:acc2` | auto | 365 d | aws | 2026-10-23 | 2027-10-23 | — | — | aws |
| `aa-partner-dev-partner-web` | `cognito:aa-partner-dev` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | key-ceremony, suspected-leak | manual |
| `aa-workforce-dev-crm-staff` | `cognito:aa-workforce-dev` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | key-ceremony, suspected-leak | script |
| `E2ECRMPASSWORD` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `E2ECRMTOTP` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `aa-cis/dev/tripplanner-revalidate-hmac` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | key-ceremony | manual |
| `crm/dev/e2e-test-crm/harbour-lights-owner` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `crm/dev/e2e-test-crm/sen-vang-agent` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `crm/dev/e2e-test-crm/sen-vang-assistant` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `crm/dev/e2e-test-crm/sen-vang-owner` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `crm/dev/e2e-test-crm/southern-cross-agent` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `crm/dev/e2e-test-crm/southern-cross-owner` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-24 | 2027-10-24 | — | — | script |
| `GOLDEN_GUARD_KEY` | `github:AA-CIS-App` | scheduled | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | — | manual |
| `E2ECRMASSISTANTPASSWORD` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | — | script |
| `E2ECRMASSISTANTTOTP` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | — | script |
| `aa-cis/dev/dataforseo` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | — | vendor-console |
| `aa-cis/dev/redis-auth` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | key-ceremony | terraform |
| `tripplanner/dev/cognito-bff-key` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | key-ceremony | terraform |
| `tripplanner/dev/cognito-signup-proof-key` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | key-ceremony | terraform |
| `DataForSEO account` | `vendor:dataforseo` | copy of `aa-cis/dev/dataforseo` | 365 d | tech-lead | 2026-10-25 | 2027-10-25 | — | — | vendor-console |
| `crm/dev/mail-oauth` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-26 | 2027-10-26 | — | — | vendor-console |
| `alias/aa-cis-dev-cloudtrail` | `kms:acc2` | auto | 365 d | aws | 2026-10-28 | 2027-10-28 | — | — | aws |
| `E2EPORTALPASSWORD` | `github:AA-Partner` | scheduled | 365 d | tech-lead | 2026-10-29 | 2027-10-29 | — | — | script |
| `E2EPORTALTOTP` | `github:AA-Partner` | scheduled | 365 d | tech-lead | 2026-10-29 | 2027-10-29 | — | — | script |
| `crm/dev/e2e-test-studio/viewer` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-10-29 | 2027-10-29 | — | — | script |
| `crm/dev/e2e-test-crm/lt-agent` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-05 | 2027-11-05 | — | — | script |
| `aa-cis/dev/admin-web` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-06 | 2027-11-06 | — | key-ceremony | script |
| `booking/dev/admin-web` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-06 | 2027-11-06 | — | key-ceremony | script |
| `tripplanner/dev/lead-webhook-key` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-08 | 2027-11-08 | — | — | terraform |
| `tripplanner/dev/web` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-08 | 2027-11-08 | — | key-ceremony | script |
| `aa-cis/dev/e2e-wordpress-test` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-09 | 2027-11-09 | — | — | vendor-console |
| `tripplanner/dev/tenant-assertion-key` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-12 | 2027-11-12 | — | key-ceremony, suspected-leak | script |
| `aa-cis/dev/e2e-facebook-test` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-13 | 2027-11-13 | — | — | vendor-console |
| `crm/dev/e2e-test-crm/pilot-rehearsal-01-agent` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-13 | 2027-11-13 | — | — | script |
| `crm/dev/e2e-test-crm/pilot-rehearsal-01-owner` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-13 | 2027-11-13 | — | — | script |
| `aa-workforce-dev-academy-web` | `cognito:aa-workforce-dev` | scheduled | 365 d | tech-lead | 2026-11-14 | 2027-11-14 | — | key-ceremony, suspected-leak | script |
| `trip-domain-test.click` | `domain:route53` | auto | — | registrar | — | — | 2027-11-15 | — | registrar |
| `crm/dev/web` | `secretsmanager:acc2` | scheduled | 365 d | tech-lead | 2026-11-16 | 2027-11-16 | — | key-ceremony | script |
| `alias/aa-booking-dev-supplier-bank` | `kms:acc2` | auto | 365 d | aws | 2026-11-24 | 2027-11-24 | — | — | aws |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Booking/ci-bot` | copy of `GitHub App aa-ecosys-ci-bot` | 365 d | tech-lead | 2026-11-28 | 2027-11-28 | — | key-ceremony, suspected-leak, staff-change | manual |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-CIS-App/ci-bot` | copy of `GitHub App aa-ecosys-ci-bot` | 365 d | tech-lead | 2026-11-28 | 2027-11-28 | — | key-ceremony, suspected-leak, staff-change | manual |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-CIS-Infra/ci-bot` | copy of `GitHub App aa-ecosys-ci-bot` | 365 d | tech-lead | 2026-11-28 | 2027-11-28 | — | key-ceremony, suspected-leak, staff-change | manual |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Ecosys/ci-bot` | copy of `GitHub App aa-ecosys-ci-bot` | 365 d | tech-lead | 2026-11-28 | 2027-11-28 | — | key-ceremony, suspected-leak, staff-change | manual |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Partner/ci-bot` | copy of `GitHub App aa-ecosys-ci-bot` | 365 d | tech-lead | 2026-11-28 | 2027-11-28 | — | key-ceremony, suspected-leak, staff-change | manual |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-TripPlanner-Web/ci-bot` | copy of `GitHub App aa-ecosys-ci-bot` | 365 d | tech-lead | 2026-11-28 | 2027-11-28 | — | key-ceremony, suspected-leak, staff-change | manual |
| `GitHub App aa-ecosys-ci-bot` | `vendor:github` | scheduled | 365 d | tech-lead | 2026-11-28 | 2027-11-28 | — | key-ceremony, suspected-leak, staff-change | manual |
| `Notion MCP integration token` | `local:agent-machine` | scheduled | 365 d | tech-lead | 2026-12-04 | 2027-12-04 | — | suspected-leak | vendor-console |
| `alias/crm-dev/seal` | `kms:acc2` | scheduled | 730 d | tech-lead | 2026-10-23 | 2028-10-22 | — | suspected-leak | terraform |
| `adventure.asia` | `domain:eurodns` | auto | — | registrar | — | — | 2029-06-21 | — | registrar |
| `LINEAR_PLAN_SYNC_KEY` | `github:AA-Ecosys` | scheduled | 365 d | tech-lead | unknown | unknown | — | — | manual |
| `E2ECRMAGENTPASSWORD` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | unknown | unknown | — | — | manual |
| `E2ECRMAGENTTOTP` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | unknown | unknown | — | — | manual |
| `E2ECRMINVITEOWNERPASSWORD` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | unknown | unknown | — | — | manual |
| `E2ECRMINVITEOWNERTOTP` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | unknown | unknown | — | — | manual |
| `E2ECRMSTUDIOOWNERPASSWORD` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | unknown | unknown | — | — | manual |
| `E2ECRMSTUDIOOWNERTOTP` | `github:AA-Partner/e2e` | scheduled | 365 d | tech-lead | unknown | unknown | — | — | manual |
| `TP_MAPBOX_PUBLIC_TOKEN` | `github:AA-TripPlanner-Web` | copy of `Mapbox public token (NEXT_PUBLIC_MAPBOX_TOKEN) + account` | — | tech-lead | 2026-11-08 | — | — | abuse, staff-change | vendor-console |
| `key files outside the repos (secret_manager folder)` | `local:agent-machine` | on incident | — | tech-lead | unknown | — | — | key-ceremony | manual |
| `aa-cis/dev/gdrive-photo-reader` | `secretsmanager:acc2` | on incident | — | tech-lead | 2026-10-01 | — | — | suspected-leak | vendor-console |
| `aa-cis/dev/openai-key` | `secretsmanager:acc2` | on incident | — | tech-lead | 2026-08-21 | — | — | suspected-leak, staff-change | vendor-console |
| `aa-cis/dev/sentry-dsn-api` | `secretsmanager:acc2` | on incident | — | tech-lead | 2026-10-17 | — | — | abuse | vendor-console |
| `aa-llm/dev/anthropic-direct` | `secretsmanager:acc2` | on incident | — | business-owner | 2026-11-05 | — | — | suspected-leak, staff-change | vendor-console |
| `acp/cms/20d07d32-ed98-405f-81d5-0c2399c9fcdf` | `secretsmanager:acc2` | on incident | — | tenant | 2026-10-16 | — | — | offboarding, suspected-leak | app |
| `acp/cms/41ea21ee-77ee-5474-bd6d-aa738d2da990` | `secretsmanager:acc2` | on incident | — | tenant | 2026-11-13 | — | — | offboarding, suspected-leak | app |
| `acp/cms/692a3214-5cc2-46c6-a5ca-265389747269` | `secretsmanager:acc2` | on incident | — | tenant | 2026-10-20 | — | — | offboarding, suspected-leak | app |
| `acp/cms/9149d3c6-fcaf-4400-8e7a-4ed5e557e146` | `secretsmanager:acc2` | on incident | — | tenant | 2026-11-09 | — | — | offboarding, suspected-leak | app |
| `acp/social/20d07d32-ed98-405f-81d5-0c2399c9fcdf` | `secretsmanager:acc2` | on incident | — | tenant | 2026-10-15 | — | — | offboarding, suspected-leak | app |
| `acp/social/41ea21ee-77ee-5474-bd6d-aa738d2da990` | `secretsmanager:acc2` | on incident | — | tenant | 2026-11-13 | — | — | offboarding, suspected-leak | app |
| `booking/dev/sentry-dsn` | `secretsmanager:acc2` | on incident | — | tech-lead | 2026-10-22 | — | — | abuse | vendor-console |
| `crm/dev/sentry-dsn` | `secretsmanager:acc2` | on incident | — | tech-lead | 2026-10-23 | — | — | abuse | vendor-console |
| `rds!db-<id> (master user secret of aa-cis-dev-db)` | `secretsmanager:acc2` | auto | 180 d | aws | 2026-11-28 | — | — | key-ceremony, suspected-leak, staff-change | aws |
| `tripplanner/dev/sentry-dsn` | `secretsmanager:acc2` | on incident | — | tech-lead | 2026-10-22 | — | — | abuse | vendor-console |
| `Anthropic console (API key owner)` | `vendor:anthropic` | on incident | — | business-owner | unknown | — | — | staff-change, suspected-leak | vendor-console |
| `root users of acc1, acc2, acc3 and acc4 (password and MFA)` | `vendor:aws-root` | on incident | — | tech-lead | unknown | — | — | staff-change, suspected-leak | vendor-console |
| `EuroDNS account (adventure.asia)` | `vendor:eurodns` | on incident | — | business-owner | unknown | — | — | staff-change, suspected-leak | vendor-console |
| `GitHub break-glass account` | `vendor:github` | on incident | — | tech-lead | unknown | — | — | after-use, staff-change, suspected-leak | vendor-console |
| `Google Cloud API key (gdrive-photo-reader)` | `vendor:google` | copy of `aa-cis/dev/gdrive-photo-reader` | — | tech-lead | 2026-10-01 | — | — | suspected-leak | vendor-console |
| `Mapbox public token (NEXT_PUBLIC_MAPBOX_TOKEN) + account` | `vendor:mapbox` | on incident | — | tech-lead | unknown | — | — | abuse, staff-change | vendor-console |
| `Namecheap account (lumiguides.it.com)` | `vendor:namecheap` | on incident | — | tech-lead | unknown | — | — | staff-change, suspected-leak | vendor-console |
| `OpenAI API key (account)` | `vendor:openai` | copy of `aa-cis/dev/openai-key` | — | tech-lead | 2026-08-21 | — | — | suspected-leak, staff-change | vendor-console |
| `Sentry org dk-0ql (DSNs + auth token)` | `vendor:sentry` | on incident | — | tech-lead | unknown | — | — | staff-change, suspected-leak | vendor-console |
| `AWS payer / billing console (TrueIDC)` | `vendor:trueidc` | on incident | — | business-owner | unknown | — | — | staff-change, suspected-leak | vendor-console |
| `Zoho account` | `vendor:zoho` | on incident | — | tech-lead | unknown | — | — | staff-change, suspected-leak | vendor-console |

<!-- rotation-schedule:end -->

### Weekly rotation check

AA-1183 part 2: [`tools/security/rotation_check.py`](../../tools/security/rotation_check.py) runs every Monday in the
root workflow [`secret-rotation.yml`](../../.github/workflows/secret-rotation.yml). It reads **metadata only** and never
a secret value (a unit test fails if the tool names a call that returns one; every AWS call goes through an allowlist,
and `rotation_check.py iam-actions` prints the IAM actions it needs):

| Store | What it reads | Trusted as a rotation date? |
|---|---|---|
| Secrets Manager | names, rotation settings, creation date of the `AWSCURRENT` version | No: a host-only edit makes a new version. An `AWSCURRENT` older than `last_rotated` proves the recorded rotation never reached the store. A secret AWS rotates itself (class `auto`, the RDS-managed master): the last and next rotation dates of its own schedule. |
| GitHub Actions secrets (six repos, repo and environment level) | names and `updated_at` (aa-ecosys-ci-bot token, Secrets and Environments read) | Yes: `updated_at` moves only when the value is set. |
| Cognito app clients | creation date of each client secret (`ListUserPoolClientSecrets`, which never returns the value) | Yes. |
| ACM (every `acm:<region>` of the register) | expiry, renewal status, renewal eligibility | Expiry |
| KMS | key state, automatic rotation on/off, next rotation date | AWS rotation |
| IAM | creation date of the active access keys (no user name is printed) | Yes (the oldest active key) |
| RDS | server certificate CA and expiry | Expiry |
| Domains | the RDAP `expiration` event | Expiry |
| Vendor consoles, Vercel, local agent-machine credentials | nothing live | the register dates only |

Levels (windows and caps in [`tools/security/rotation_check.toml`](../../tools/security/rotation_check.toml), the seed
for an admin settings page once one exists):

- **RED**: overdue; last rotation `unknown`; missing from its store; a copy not updated after its primary rotated; the
  register recording a rotation the store does not show; a retired credential past its revoke-by date; a certificate or
  domain within 14 days of expiry (not renewed) or a failed ACM renewal; KMS automatic rotation off; Secrets Manager
  automatic rotation off or late on a secret AWS rotates (the RDS-managed master); a store the check could not read.
- **AMBER**: due within 30 days (14 days for the 90-day items), an expiry within 30 days, a revoke-by date near, names
  in a store that have no register row.

Each finding is one issue in this repo with the label `secret-rotation`, titled `Secret rotation: <store> <name>`:
the next run edits it when the finding changes and closes it when the row is green. It closes an issue only when
that run read the issue's store: when the AWS role or the GitHub inventory (or one store) could not be read, the
store-backed issues stay open and the run opens a "check could not read" issue instead. Fix the cause, then record the new
`last_rotated` / `next_due` here in the same PR as any copy change. A manual run (`workflow_dispatch`) is a dry run
unless `apply` is ticked. Every run also keeps `rotation-due.json` (every row's due date, for the ops calendar) as a
14-day artifact. Local dry run, register dates and RDAP only:
`python3 tools/security/rotation_check.py run --rdap --json-out /tmp/due.json`.

### AWS-generated names

Some Secrets Manager names are made by AWS, not by us: since AA-1182 the RDS-managed master password lives in a secret
named `rds!db-` followed by a UUID. The register is public, so such a row uses the **placeholder** instead of the live
name: `rds!db-<id>`, optionally followed by a space and a note (`rds!db-<id> (master user secret of aa-cis-dev-db)`).
`secrets_register.py validate` refuses a name with `<id>` that does not start with a known placeholder, a placeholder
outside a Secrets Manager store, and a live generated name written into the register. The weekly rotation check and the
drift check (AA-CIS-Infra `tools/secrets/register_check.py`) pair the placeholder row with the live name of the
placeholder's pattern and print the placeholder only; a second live name of the same pattern with no row of its own is
reported as unregistered (`rds!db-<id>`, with the count when there are several). Look the live name up with
`describe-db-instances` (`MasterUserSecret.SecretArn`). The known placeholders are listed in `MANAGED_NAMES` of
[`tools/security/secrets_register.py`](../../tools/security/secrets_register.py) and of the Infra drift check (the same
table in both).

### CI bot key

The aa-ecosys-ci-bot App private key lives in ONE place per repo: the environment `ci-bot` (deployment branches: the
default branch only, no required reviewers), secret `AA_CI_BOT_PRIVATE_KEY`; the App id is the repo variable
`AA_CI_BOT_APP_ID` (an identifier, class `identifier`, not a secret). Every workflow job that mints a ci-bot token
names `environment: ci-bot`. Until AA-1183 part 2 the copies sat in environment `release` (four app repos),
`ci-hygiene` (root) and at repo level (AA-CIS-Infra, readable by a workflow on any branch).
[`tools/security/ci_bot_key_consolidate.sh`](../../tools/security/ci_bot_key_consolidate.sh) does the move (`plan`,
`setup --pem`, `cleanup`); its header lists the order. Rotating the key later is the same `setup` with the new key
file, then deleting the old key in the App settings.

## Register

### Secrets Manager, acc2 (us-west-1) (68)

| Name | Owner app | Consumers (main) | Managed by | Rotation | Last changed | Status | Notes |
|---|---|---|---|---|---|---|---|
| `aa-cis/dev/rds` | cis | migrator task, legacy fallback only since AA-1182 (S297): the runner reads the RDS-managed master secret first, this DSN only when that one is unavailable (AA-CIS-Infra db/run_migration.py MASTER_DSN_ID); dead readers AA-CIS-App scripts/link_staff_identity.py:65, services/acp_produce/sweeper_lambda.py:37 | cli (no Terraform reference since AA-1182) | retired | 2026-11-27 | **deleted** | Master DSN (aa_cis_admin), hand-kept until AA-1182. RDS manages the master password since the S297 apply, which made this DSN's password invalid. Scheduled for deletion 28/11/2026 with a 7-day recovery window (deleted on 2026-12-05). See "Who can read the RDS master (X1 S19)". |
| `rds!db-<id> (master user secret of aa-cis-dev-db)` | infra | migrator task, db/run_migration.py MASTER_MANAGED_ID via DescribeDBInstances, for roles/ files, set-password and run-script only; humans with the MFA admin profile (break-glass) | terraform module.rds (manage_master_user_password, aws_secretsmanager_secret_rotation.master; RDS owns the secret) | auto (AWS) | 2026-11-28 | **keep** | AA-1182 (S297): JSON {username, password}. Created by the apply 28/11/2026, 180-day automatic rotation enabled the same day. The exact name is not written here (public repo): describe-db-instances, MasterUserSecret.SecretArn. |
| `aa-ecosys/ops/linear-api-key` | ecosystem | AA-Ecosys `tools/linear/linear_export.py` (orchestrating session, MFA admin profile) | cli (by hand, the tech lead) | scheduled 365 d | 2026-10-20 | **keep** | Linear personal API key (S245): export closed issues to `docs/linear-export/`, then archive via the GraphQL API (Free plan, no manual archive in the UI). Created 20/10/2026 (S245). |
| `aa-cis/dev/dataforseo` | cis | ECS api + worker DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD (modules/ecs/main.tf:509-510, :708-709) | cli (data source module.secrets.data.aws_secretsmanager_secret.dataforseo) | scheduled 365 d | 2026-10-25 | **keep** | Vendor DataForSEO login/password (JSON). Rotated S251 (25/10/2026) by the tech lead (vendor dashboard) and written here by the agent; LastChangedDate re-read S261. |
| `aa-cis/dev/acp-partner-api` | cis | — | terraform module.secrets.aws_secretsmanager_secret.acp_partner_api (forgotten by AA-878 I2, removed block) | retired | 2026-10-15 | **deleted** | Placeholder of the retired ACP v1 partner path. No reader on main of any repo; CloudTrail since 18/10: only the plan role (refresh). LastChangedDate 15/10 is a Terraform tag re-apply, not a value change. Deleted 19/10/2026 (S243), recovery until 18/11/2026. |
| `aa-cis/dev/acp-webhook-secret` | cis | — | terraform module.secrets.aws_secretsmanager_secret.acp_webhook_secret (forgotten by AA-878 I2, removed block) | retired | 2026-10-15 | **deleted** | Placeholder of the retired ACP v1 webhook HMAC. No reader on main; CloudTrail since 18/10: only the plan role. Deleted 19/10/2026 (S243), recovery until 18/11/2026. |
| `aa-cis/dev/admin-secret` | cis | ECS api + worker ADMIN_SECRET (modules/ecs/main.tf:502, :706); ops-probe Lambda aa-cis-dev-dfs-balance-check, read by ARN from the event secret_id (AA-CIS-Infra accounts/aa365/dfs_balance.tf:236, :270); ECS aa-cis-dev-admin container cis-admin ADMIN_SECRET (CIS admin BFF on ECS, its own execution role aa-cis-dev-admin-ecs-execution-role, AA-CIS-Infra modules/environment/staff_web.tf, AA-911); copies: GitHub AA-CIS-App env dev ADMIN_SECRET, Vercel aa-cis-frontend ADMIN_SECRET Production only | cli (var.secret_admin_arn, terraform.tfvars) | scheduled 180 d | 2026-10-19 | **keep** | Main admin secret (machine callers; legacy sessions until S2). Rotated 19/10/2026 (S244, I6): new → 200, old → 403; GitHub env dev + Vercel Production copies updated; api + worker restarted. Preview held `aa-cis/dev/admin-secret-preview` (C9); both Vercel copies go with the project at the Vercel retirement (07/11/2026, S272). Header trust remains for it until S2. |
| `aa-cis/dev/openai-key` | cis | ECS api + worker OPENAI_API_KEY (modules/ecs/main.tf:500, :705); AA-CIS-App shared/llm_client/client.py:134 | cli (var.secret_openai_arn, terraform.tfvars) | on incident | 2026-08-21 | **keep** | Vendor OpenAI. |
| `aa-cis/dev/api-keys` | cis | — | cli | retired | 2026-07-07 | **deleted** | APIFY_API_TOKEN placeholder; api/main.py no longer reads it (no reader on main of any repo). LastAccessedDate 2026-09-07. Deleted 19/10/2026 (S243), recovery until 18/11/2026. |
| `aa-cis/dev/e2e-test-admin` | cis | agent Booking UI checks (Booking BFF → CIS /auth/admin-login) and legacy sign-in on CIS PR previews (skill/aa-ui-verify/SKILL.md), user e2e-claude-code | cli | scheduled 365 d | 2026-10-08 | **open-item** | Full CIS admin + Booking admin, legacy password login. Not in GitHub any more (N1 done S244). No password form on Production since S1; on a Preview it reaches only viewer rights (C9). Disable at S2. |
| `aa-cis/dev/jwt-secret` | cis | ECS api + worker JWT_SECRET (modules/ecs/main.tf:503, :707); AA-CIS-App api/routers/auth.py:34 | cli (var.secret_jwt_arn, terraform.tfvars) | scheduled 180 d | 2026-09-01 | **keep** | HS256, one key for staff + tenant JWT (S241 P1-3). |
| `aa-cis/dev/tripplanner-revalidate-hmac` | cis | ECS api + worker, read by name aa-cis/<ENVIRONMENT>/tripplanner-revalidate-hmac at run time (AA-CIS-App services/jobs/tripplanner_purge_job.py, job `tripplanner_purge`, 10-min cache); copy: tripplanner/dev/web catalog_revalidate_secret (AA-1038) | cli (by hand, orchestrating session) | scheduled 365 d | 2026-10-24 | **keep** | AA-987: HMAC key of the signed cache purge notice `catalog.tour.lifecycle.v1` (root ADR 0015 A1). Bare string (JSON `{"secret": "..."}` also read by CIS), 32+ random bytes. Not under `tripplanner/*` (the CIS task role is denied that prefix); the task role's existing GetSecretValue covers it, no IAM change. Unset = the CIS job succeeds with `skipped: not_configured`. ~$0.40/month. Exists; flipped to keep at S250 close (AA-987 verified live). **Since S299 (AA-1181 slice b, CIS #1753, TripPlanner #314) a sub-key derived from the same secret also signs the TripPlanner preview links of `catalog.tour.preview.v1`:** a holder of this secret can mint preview tokens and read the current drafts of non-retired hand-made tours (blast radius wider than cache purges); readers unchanged (CIS task role, TripPlanner web task through its copy); a rotation also invalidates open preview links. |
| `aa-llm/dev/anthropic-direct` | cis | ECS api + worker, read by name at call time through the LLM connection registry (`shared.llm_provider_connection.secret_name` of `anthropic-direct`; AA-CIS-App shared/llm_client/connections.resolve_api_key, adapters/anthropic_messages.py), never injected as env | cli (`tools/llm/anthropic_key_plug_in.sh`; [runbook](../ops/runbooks/llm-anthropic-api-key.md)) | on incident | 2026-11-05 | **keep** | AA-1002 S2 (S258). Anthropic API key (bare key or JSON `api_key`). Created 05/11/2026 (S269, AA-1026) by the plug-in script from a file (never on a command line); probe `haiku-5-5` answered, connection `anthropic-direct` switched on, budget 150 USD a month with hard stop. The `aa-llm/` prefix is required by a table CHECK and the gateway; the CIS task role's existing GetSecretValue covers it (no IAM change). |
| `aa-cis/dev/rds-app-user` | cis | AA-CIS-App api/core/aa544_tenant_pool.py:128 (tenant pool, aa_app_user); AA-CIS-Infra db/isolation_probe.py:116, db/owners.yaml:64 | cli | scheduled 180 d | 2026-09-10 | **keep** | DSN of the non-BYPASSRLS tenant role (AA-544). |
| `tripplanner/dev/database-url` | tripplanner | TP Lambdas browse + assembly by ARN TRIPPLANNER_DATABASE_URL_ARN (AA-CIS-Infra accounts/aa365/tripplanner.tf env; AA-TripPlanner-Web backend/shared/db.py:33); AA-CIS-Infra db/isolation_probe.py:127, db/owners.yaml:161 | terraform aws_secretsmanager_secret.tripplanner_db (value out-of-band, ignore_changes) | scheduled 180 d | 2026-10-14 | **keep** | Read by the plan role on refresh (tf_plan_secret_arns). |
| `tripplanner/dev/api-key` | tripplanner | TP Lambdas browse + assembly, by name tripplanner/<ENVIRONMENT>/api-key (AA-TripPlanner-Web backend/shared/auth.py, AA-878 T1); ECS aa-tripplanner-dev-web (TRIPPLANNER_API_KEY, AA-1038) | terraform aws_secretsmanager_secret.tripplanner_api_key + random_password.tripplanner_api_key | scheduled 365 d | 2026-10-14 | **keep** | Edge shared secret X-TripPlanner-Key. Until AA-878 I2 is applied the value is also a plaintext Lambda env (see lambda-env rows). Still in Terraform state (random_password) by design. |
| `tripplanner/dev/mapbox-geocoding-token` | tripplanner | — | terraform aws_secretsmanager_secret.tripplanner_mapbox (forgotten by AA-878 I2, removed block) | retired | 2026-10-14 | **deleted** | AA-675 extraction token; no reader since AA-712 slice 6a. A real Mapbox token (PutSecretValue 29/09). Deleted 19/10/2026 (S243), recovery until 18/11/2026. **Revoked in the Mapbox account 20/10/2026 (S245)**: the geocoding API answers 401 with it. |
| `aa-cis/dev/typesafe` | cis | AA-CIS-App shared/secrets.py:78 (Jev decide() seam, worker) | cli | scheduled 365 d | 2026-09-29 | **keep** | Vendor Typesafe / Jev. |
| `aa-cis/dev/gdrive-photo-reader` | cis | AA-CIS-App services/photos/drive.py:83 | cli | on incident | 2026-10-01 | **keep** | Google API key (Drive API, public CON photo folders). |
| `aa-cis/dev/e2e-tenant/atlas-hearth` | cis | none since AA-1036 R3 slice 3 (S267): the CIS key copy sync and the task role grant are removed; CIS POST /auth/tenant-login answers 410 | cli (value kept in sync by app-runtime) | retired | 2026-10-15 | **deleted** | Test tenant Atlas & Hearth portal API key. AA-1036 (S267): tenant API keys removed; delete after the CIS deploy (no reader, no writer). |
| `aa-cis/dev/e2e-tenant/terra-family` | cis | none since AA-1036 R3 slice 3 (S267): the CIS key copy sync and the task role grant are removed; CIS POST /auth/tenant-login answers 410 | cli (value kept in sync by app-runtime) | retired | 2026-10-12 | **deleted** | Test tenant Terra Family Expeditions portal API key. AA-1036 (S267): tenant API keys removed; delete after the CIS deploy (no reader, no writer). |
| `aa-cis/dev/e2e-tenant/trail-pulse` | cis | none since AA-1036 R3 slice 3 (S267): the CIS key copy sync and the task role grant are removed; CIS POST /auth/tenant-login answers 410 | cli (value kept in sync by app-runtime) | retired | 2026-10-12 | **deleted** | Test tenant Trail Pulse portal API key. AA-1036 (S267): tenant API keys removed; delete after the CIS deploy (no reader, no writer). |
| `aa-cis/dev/e2e-tenant/wildkind-travel` | cis | none since AA-1036 R3 slice 3 (S267): the CIS key copy sync and the task role grant are removed; CIS POST /auth/tenant-login answers 410 | cli (value kept in sync by app-runtime) | retired | 2026-10-12 | **deleted** | Test tenant WildKind Travel portal API key. AA-1036 (S267): tenant API keys removed; delete after the CIS deploy (no reader, no writer). |
| `booking/dev/database-url` | booking | ECS aa-booking-dev-api DATABASE_URL (AA-CIS-Infra accounts/aa365/booking.tf:304); AA-CIS-Infra db/isolation_probe.py:122, db/owners.yaml:131 | terraform aws_secretsmanager_secret.booking_db (container only, value out-of-band) | scheduled 180 d | 2026-10-14 | **keep** |  |
| `crm/dev/database-url` | crm | AA-Partner api + crm.job worker DATABASE_URL (AA-933; execution role only); AA-CIS-Infra db/isolation_probe.py (login crm_app), db/run_migration.py set-password crm_app, db/owners.yaml crm | terraform aws_secretsmanager_secret.crm_db (accounts/aa365/crm_data.tf, shell only, value out-of-band) | scheduled 180 d | 2026-10-23 | **keep** | AA-932. DSN of crm_app (LOGIN, limit 6, schema crm). The tech lead writes it in the Console after the apply, then DB Migrate set-password role=crm_app. CIS task role denied crm/* (DenyMasterAndOtherAppSecrets). |
| `crm/dev/sentry-dsn` | crm | ECS aa-crm-dev-api SENTRY_DSN via the task-definition `secrets` block, only while AA-CIS-Infra `crm_sentry_enabled` is true (accounts/aa365/crm_app.tf, AA-933); AA-Partner api/app/observability/sentry.py | terraform aws_secretsmanager_secret.crm_sentry_dsn (accounts/aa365/crm_app.tf, shell only, value out-of-band) | on incident | 2026-10-23 | **keep** | AA-933. Sentry DSN of project aa-partner-api (low sensitivity: ingest-only). Readers: the CRM execution role only; CIS task role denied crm/*. |
| `crm/dev/portal-sentry-dsn` | crm | ECS aa-crm-dev-portal SENTRY_DSN via the task-definition `secrets` block, only while AA-CIS-Infra `crm_portal_sentry_enabled` is true (accounts/aa365/crm_portal.tf, AA-979); AA-Partner portal/instrumentation.ts | terraform aws_secretsmanager_secret.crm_portal_sentry_dsn (accounts/aa365/crm_portal.tf, shell only, value out-of-band) | retired | 2026-10-26 | **deleted** | AA-979 P2b (S252). Sentry DSN of the Content studio (aa-partner-portal; ingest-only), never mapped (`crm_portal_sentry_enabled` stayed false). Deleted with the studio service by AA-1036 (R3 slice 2 retire, AA-CIS-Infra; recovery window 0 on dev). |
| `booking/dev/sentry-dsn` | booking | ECS aa-booking-dev-api SENTRY_DSN via the task-definition `secrets` block, only while AA-CIS-Infra `booking_sentry_enabled` is true (accounts/aa365/booking.tf, AA-871); AA-Booking backend/app/observability/sentry.py | terraform aws_secretsmanager_secret.booking_sentry_dsn (shell only, value out-of-band) | on incident | TBD-M0 | **keep** | AA-871. Sentry DSN of project aa-booking-api (low sensitivity: ingest-only). Created and wired S247 (22/10/2026); test events verified in Sentry. |
| `tripplanner/dev/sentry-dsn` | tripplanner | TP Lambdas browse + assembly, by name tripplanner/<ENVIRONMENT>/sentry-dsn at cold start (AA-TripPlanner-Web backend/shared/observability.py resolve_dsn, AA-871); grant ReadSentryDsnSecret (AA-CIS-Infra accounts/aa365/tripplanner.tf) | terraform aws_secretsmanager_secret.tripplanner_sentry_dsn (shell only, value out-of-band) | on incident | TBD-M0 | **keep** | AA-871. Sentry DSN of project aa-tripplanner-lambdas (low sensitivity: ingest-only). No DSN in the Lambda env. Created and wired S247 (22/10/2026); test events verified in Sentry. |
| `aa-ecosys/github/aa-agent-app-key` | ecosystem | AA-Ecosys `tools/github/as-app.sh` (orchestrating session, MFA admin profile; mints 1-hour installation tokens) | cli | scheduled 365 d | 2026-10-22 | **keep** | AA-901. Private key of the GitHub App `aa-agent` (app id 5421824). The `.pem` was shredded after storing. |
| `aa-cis/dev/booking-jwt-signing-key` | cis | none once AA-CIS-App removes api/core/booking_jwt.py (AA-911, S271: the CIS -> Booking bridge is retired) | cli | retired | 2026-10-14 | **deleted** | Deleted 07/11/2026 (S272, AA-911, ADR 0006a A13; 7-day recovery window, until 14/11/2026). The CIS -> Booking bridge is retired: /auth/booking-token answers 404 (checked 08/11/2026). |
| `aa-cis/dev/geoapify` | cis | AA-CIS-App shared/secrets.py:98 (geocoder, worker) | cli | scheduled 365 d | 2026-10-14 | **keep** | Vendor Geoapify. |
| `acp/cms/20d07d32-ed98-405f-81d5-0c2399c9fcdf` | cis | AA-CIS-App api/routers/v1_integrations.py:261 (tenant WordPress credentials, acp/cms/{tenant_id}); task role grant modules/ecs/main.tf:220 | app-runtime | on incident | 2026-10-16 | **keep** | Test tenant Terra Family. Per-tenant secrets appear here as tenants connect a CMS. |
| `acp/social/20d07d32-ed98-405f-81d5-0c2399c9fcdf` | cis | AA-CIS-App api/routers/v1_integrations.py:421 (tenant Facebook Page token, acp/social/{tenant_id}); task role grant modules/ecs/main.tf:238 | app-runtime | on incident | 2026-10-15 | **keep** | Test tenant Terra Family. |
| `aa-cis/dev/e2e-wordpress-test` | cis | agent E2E channel tests (WordPress test site); AA-1060: the WordPress test site sidecar `test-wp` of the Booking admin task reads the whole JSON at container start (AA-CIS-Infra modules/environment/test_wp.tf, `TEST_WP_CREDENTIALS`: `app_user` + `app_password` become its publishing user and application password) | cli | scheduled 365 d | 2026-11-08 | **keep** | Test-only credentials (S238). Kept on purpose at cleanup. Shape `{site_url, app_user, app_password}`; since AA-1060 `site_url` is `https://test-wp.lumiguides.it.com` and `app_password` is 24 letters/digits. While the sidecar is on, deleting this secret stops the Booking admin task from starting: switch `test_wp_enabled` off first. |
| `aa-cis/dev/e2e-facebook-test` | cis | agent E2E channel tests (Facebook test Page) | cli | scheduled 365 d | 2026-10-15 | **keep** | Test-only credentials (S238). Kept on purpose at cleanup. |
| `aa-cis/dev/e2e-test-admin-2` | cis | agent Booking maker-checker verify (user e2e-claude-code-2) | cli | scheduled 365 d | 2026-10-16 | **open-item** | Full CIS admin + Booking checker. Decision D4 / cutover N-F (proposed: disable on the Staff page; needs an owner Cognito session, the tech lead). Still active 19/10. |
| `aa-identity/dev/breakglass` | identity | humans only (break-glass sign-in); written by AA-CIS-Infra tools/identity/workforce_bootstrap.py breakglass-init | terraform aws_secretsmanager_secret.identity_breakglass (identity.tf:932) + resource policy identity_alerts.tf:63 (value out-of-band) | scheduled 365 d | 2026-10-19 | **keep** | Password + TOTP seed. Resource-policy Deny for every other principal and access alarms (AA-854). Rotated 19/10/2026 (S244) after the managed-login break-glass test; breakglass-verify OK. Old TOTP seed void: the tech lead re-adds the new one to an authenticator if wanted. |
| `aa-cis/dev/sentry-dsn-api` | cis | AA-CIS-App shared/sentry_init.py:20 | cli (tag ManagedBy=manual-AA-870) | on incident | 2026-10-17 | **keep** | Sentry DSN (low sensitivity: ingest-only). |
| `aa-cis/dev/rds-cis-app` | cis | ECS aa-cis-dev-api + aa-cis-dev-worker DATABASE_URL (X1 S18, Infra #203); AA-CIS-Infra db/run_migration.py:191 (set-password), db/owners.yaml:48, db/isolation_probe.py:116 | terraform aws_secretsmanager_secret.rds_cis_app (db_migrator.tf:71) | scheduled 180 d | 2026-10-19 | **keep** | LOGIN role cis_app DSN; value generated by script at X1 S17 (S243). CIS runtime login since 19/10/2026 (api:703 / worker:260). |
| `aa-cis/dev/db-migrator` | infra | ECS aa-cis-dev-db-migrate DATABASE_URL: DB Migrate, DB Schema Dump, isolation probe (X1 S22, Infra #225; .github/scripts/migrator-task.sh:44); db/run_migration.py:207 (set-password target) | terraform aws_secretsmanager_secret.db_migrator (db_migrator.tf:78) | scheduled 180 d | 2026-10-19 | **keep** | LOGIN role db_migrator DSN. Value generated and written by script at X1 S20 (DB Migrate set-password run 39247263215; never shown). In use since X1 S22 (probe 58/58, run 39256408600). Denied to the CIS task role since X1 S19. |
| `aa-cis/dev/e2e-test-viewer` | cis | value mirrored in GitHub AA-CIS-App E2E_ADMIN_USERNAME / E2E_ADMIN_PASSWORD: the ui-smoke account on every PR preview, viewer mode (ui-smoke.yml:58-59; N1, S244); agent read-only checks on CIS PR previews (skill/aa-ui-verify/SKILL.md) | cli | scheduled 365 d | 2026-10-19 | **keep** | AA-878 C1/M3: read-only viewer staff account e2e-claude-code-viewer (CIS 249 viewer role, legacy login, Preview only), no Booking access. Created S243 (password generated by script, never shown). Not a real user. CI smoke account since S244 (59 passed / 7 skipped). |
| `aa-cis/dev/admin-secret-preview` | cis | CIS API by the code-constant name PREVIEW_SECRET_NAME (AA-CIS-App api/core/staff_credential.py:48; only when AWS_EXECUTION_ENV is set, 5 min cache); copy: was the Vercel aa-cis-frontend ADMIN_SECRET (Preview target), gone with the project (AA-911, S272) | cli | retired | 2026-10-19 | **deleted** | AA-816 C9 (CIS #858) Preview BFF credential, created 19/10/2026 (S244, about 0.40 USD a month). A match gives a principal capped at viewer, never the machine. Separate from the main secret. Closes open item 1. Its only holder, the Vercel Preview ADMIN_SECRET of aa-cis-frontend, went with the project 07/11/2026 (S272, AA-911 Vercel retirement). The CIS API still looks the name up (staff_credential.py: missing = feature off, never an error), so deletion is safe; DRY RUN + the tech lead OK, then schedule deletion with a 7-day recovery window. The C9 code removal is a follow-up. |
| `aa-cis/dev/redis-auth` | cis | ECS aa-cis-dev-api + aa-cis-dev-worker REDIS_AUTH_TOKEN via the task-definition secrets block (AA-CIS-Infra modules/ecs/main.tf redis_secrets, #372; AA-CIS-App shared/cache/redis_conn.py, CIS #983) | terraform module.elasticache aws_secretsmanager_secret.redis_auth + write-only version (secret_string_wo from an ephemeral random_password; never in state) | scheduled 365 d | 2026-10-25 | **keep** | AA-874 (S250). AUTH token of the TLS + at-rest encrypted Valkey group aa-cis-dev-cache (Infra #354); the old plain node was destroyed (Infra #373). Read by the CIS execution role only. Note (S250 close): AA-CIS-Infra main af8ac53 (#380) dropped this Terraform from main by mistake (stale squash); the resource exists live and in state. Restore the file before any apply from main. |
| `tripplanner/dev/cognito-bff-key` | tripplanner | WAF web ACL of the EXTERNAL pool: per-traveller rate rule keyed on header x-aa-traveller-bff (AA-CIS-Infra accounts/aa365/identity.tf, #374); ECS aa-tripplanner-dev-web (TP_COGNITO_BFF_KEY, AA-1038) | terraform aws_secretsmanager_secret.identity_traveller_bff[0] + version from random_password.identity_traveller_bff[0] (value in state) | scheduled 365 d | 2026-10-25 | **keep** | AA-908 (S250). Marks the TripPlanner BFF's Cognito API calls so the WAF counts them per traveller, not per Vercel egress IP. Note (S250 close): AA-CIS-Infra main af8ac53 (#380) dropped this Terraform from main by mistake (stale squash); the resource exists live and in state. Restore the file before any apply from main. |
| `tripplanner/dev/cognito-signup-proof-key` | tripplanner | EXTERNAL pre sign-up trigger, SIGNUP_PROOF_SECRET_ID (AA-CIS-Infra lambda_src/identity_triggers/external.py, #374); ECS aa-tripplanner-dev-web (TP_COGNITO_SIGNUP_PROOF_KEY, AA-1038) | terraform aws_secretsmanager_secret.identity_traveller_signup_proof[0] + version (value in state) | scheduled 365 d | 2026-10-25 | **keep** | AA-908 (S250). HMAC key of the BFF sign-up proof: only the TripPlanner BFF may sign travellers up natively (email code, no traveller passwords; ADR 0006 decisions 1 and 4). Note (S250 close): AA-CIS-Infra main af8ac53 (#380) dropped this Terraform from main by mistake (stale squash); the resource exists live and in state. Restore the file before any apply from main. |
| `tripplanner/dev/lead-webhook-key` | tripplanner | TP assembly Lambda (inline lead delivery) and jobs Lambda (tp_lead_deliver), read by name tripplanner/<ENVIRONMENT>/lead-webhook-key (AA-TripPlanner-Web backend/assembly/leads.py); grant ReadLeadWebhookKeySecret (AA-CIS-Infra modules/environment/tripplanner.tf, tripplanner_jobs.tf); Terraform refresh (tf-plan / tf-apply roles, local.tf_plan_secret_arns) | terraform aws_secretsmanager_secret.tripplanner_lead_webhook_key + write-only version from ephemeral random_password (never in state) | scheduled 365 d | 2026-11-08 | **keep** | AA-1038 (S272). Master key of the TripPlanner lead webhook channel; per-agency webhook signing keys are derived from it. Created by the first local apply of AA-CIS-Infra (AA-1038 R5 slice 3). |
| `tripplanner/dev/tenant-assertion-key` | tripplanner | TP Lambdas browse + assembly, by name tripplanner/<ENVIRONMENT>/tenant-assertion-key (AA-TripPlanner-Web backend/shared/tenant_assertion.py, 10-min cache); grant ReadTenantAssertionKeySecret (AA-CIS-Infra modules/environment/tripplanner.tf); ECS aa-tripplanner-dev-web (TP_TENANT_ASSERTION_KEY = JSON field `current`, AA-CIS-Infra modules/environment/tripplanner_web.tf) | terraform aws_secretsmanager_secret.tripplanner_tenant_assertion_key (shell only; value by AA-CIS-Infra tools/identity/tripplanner_assertion_key.py, never in state, not on the plan refresh list) | scheduled 365 d | TBD-S278 | **keep** | AA-1092 (S278 audit M19). JSON {current, previous, previous_until, edge_derived_until}. The first fill keeps the pre-AA-1092 key derived from the edge key valid for 24 h (`edge_derived_until`) so the web task that still signs with it keeps working until its deploy. ~$0.40/month. |
| `crm/dev/mail-oauth` | crm | ECS aa-crm-dev-api MAIL_OAUTH, mapped only while crm_mail_oauth_enabled is true (AA-CIS-Infra accounts/aa365/crm_mail.tf + crm_app.tf, #375; AA-Partner api/app/settings.py) | terraform aws_secretsmanager_secret.crm_mail_oauth (accounts/aa365/crm_mail.tf, shell only, value out-of-band) | scheduled 365 d | 2026-10-25 | **keep** | AA-945 (S250). JSON google_client_id, google_client_secret, ms_client_id, ms_client_secret: AA's own OAuth clients for the agencies' Gmail / Microsoft 365 send-as. Shell without a value until the tech lead creates the two OAuth clients (human step; AA-945 stays In Progress); crm_mail_oauth_enabled stays false until then (a task whose valueFrom secret has no value fails to start). Note (S250 close): AA-CIS-Infra main af8ac53 (#380) dropped this Terraform from main by mistake (stale squash); the resource exists live and in state. Restore the file before any apply from main. |
| `aa-crm/dev/m2m-booking-client` | crm | ECS aa-crm-dev-api M2M_CLIENT (AA-CIS-Infra accounts/aa365/crm_app.tf; AA-Partner api/app/cis/m2m.py); crm_membership_pull asks for scope cis.tenant/read with it (AA-978) | terraform aws_secretsmanager_secret.m2m_crm_client (accounts/aa365/identity_m2m.tf, container only, value out-of-band) | copy of `aa-m2m-dev-crm` | 2026-10-25 | **keep** | AA-972/AA-976 (S248-S249): JSON client_id, client_secret, token_url, scopes of the CRM's M2M app client. S250 (AA-978) added cis.tenant/read to its scopes (value rewritten by the orchestrator, not printed). |
| `aa-cis/dev/admin-web` | cis | ECS aa-cis-dev-admin container cis-admin (COGNITO_CIS_ADMIN_CLIENT_SECRET, COGNITO_BREAKGLASS_CLIENT_SECRET), execution role aa-cis-dev-admin-ecs-execution-role (AA-CIS-Infra modules/environment/staff_web.tf); written by AA-CIS-Infra tools/identity/staff_web_secret.py | terraform aws_secretsmanager_secret.staff_web_cis (modules/environment/staff_web.tf, shell only, value out-of-band) | scheduled 365 d |  | **keep** | AA-911 (S271, root ADR 0019 d23): JSON cis_admin_client_secret, breakglass_client_secret of the CIS admin on ECS. Replaces the Vercel aa-cis-frontend COGNITO_* secrets when that project is retired. Flip to keep after the Infra apply + staff_web_secret.py --apply. |
| `tripplanner/dev/web` | tripplanner | ECS aa-tripplanner-dev-web container web (TP_SESSION_SECRET, CATALOG_REVALIDATE_SECRET, SENTRY_DSN), execution role aa-tripplanner-dev-web-ecs-execution-role (AA-CIS-Infra modules/environment/tripplanner_web.tf); written by AA-CIS-Infra tools/identity/tripplanner_web_secret.py | terraform aws_secretsmanager_secret.tripplanner_web (modules/environment/tripplanner_web.tf, shell only, value out-of-band) | scheduled 365 d | 2026-11-08 | **keep** | AA-1038 R5 hosting (S272, ADR 0019 d23): JSON session_secret (new key; the Vercel copy cannot be read back), catalog_revalidate_secret (copy of the CIS purge key), sentry_dsn (empty = Sentry off) of the TripPlanner frontend on ECS. Replaces the Vercel aa-tripplanner TP_SESSION_SECRET / CATALOG_REVALIDATE_SECRET / SENTRY_DSN at the Vercel retirement (runbook tripplanner-web-ecs-cutover.md section 4). Flip to keep after the Infra apply + tripplanner_web_secret.py --apply. Filled 08/11/2026 (S272, tripplanner_web_secret.py --apply); the ECS service reads it since the cut-over. The Vercel copies are orphan-delete (deleted with the project). |
| `booking/dev/admin-web` | booking | ECS aa-booking-dev-admin container booking-admin (COGNITO_BOOKING_STAFF_CLIENT_SECRET), execution role aa-booking-dev-admin-ecs-execution-role (AA-CIS-Infra modules/environment/staff_web.tf); written by AA-CIS-Infra tools/identity/staff_web_secret.py | terraform aws_secretsmanager_secret.staff_web_booking (modules/environment/staff_web.tf, shell only, value out-of-band) | scheduled 365 d |  | **keep** | AA-911 (S271, root ADR 0019 d23): JSON booking_staff_client_secret of the Booking admin on ECS. Replaces the Vercel aa-booking-admin COGNITO_BOOKING_STAFF_CLIENT_SECRET when that project is retired. Flip to keep after the Infra apply + staff_web_secret.py --apply. |
| `crm/dev/web` | crm | ECS aa-crm-dev-web (CRM web BFF), execution role aa-crm-dev-web-ecs-execution-role (AA-CIS-Infra accounts/aa365/crm_web.tf); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | terraform aws_secretsmanager_secret.crm_web (accounts/aa365/crm_web.tf, shell only, value out-of-band) | scheduled 365 d | 2026-10-24 | **keep** | AA-935 (S249): JSON cognito_client_secret, session_secret of the CRM web on the partner pool. AA-1019 (S262): + staff_cognito_client_secret (WORKFORCE crm-staff client) and staff_session_secret (the staff console's own cookie key), written by crm_dev_identity.py staff-web-secret; the CRM web task maps both. AA-1036 (S267): the Content studio service aa-crm-dev-portal, which mapped only session_secret, is retired. AA-1105 (S280, planned): + academy_cognito_client_secret (WORKFORCE academy-web client, the AA Academy host academy.) and academy_session_secret (the academy's own cookie key, never equal to the other two), written by crm_dev_identity.py academy-web-secret after the Infra apply and before the next web deploy; the CRM web task maps both. AA-948 (S294, planned): + mapbox_public_token (the URL-restricted public Mapbox token of the proposal builder map, low sensitivity: browser-visible by design), written by crm_dev_identity.py web-mapbox-token; mapped as MAPBOX_PUBLIC_TOKEN only while AA-CIS-Infra crm_web_mapbox_enabled is true. |
| `crm/dev/e2e-test-crm/harbour-lights-owner` | crm | AA-Partner e2e/helpers/signin.ts (E2E Dev, Playwright); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | cli (tools/identity/crm_dev_identity.py) | scheduled 365 d | 2026-10-24 | **keep** | AA-939 (S249): sign-in material of the synthetic partner-pool e2e user e2e-test-crm-harbour-lights-owner (synthetic agency, MFA). Test-only. |
| `crm/dev/e2e-test-crm/lt-agent` | crm | AA-Partner loadtest/get_token.py (the bounded load test, run by the orchestrator); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | cli (tools/identity/crm_dev_identity.py) | scheduled 365 d | 2026-11-05 | **keep** | AA-969 (S268): sign-in material of the synthetic partner-pool load-test user e2e-test-crm-lt-agent (agent of the synthetic agencies lt-01..lt-50 only, MFA). Test-only. Created by e2e-users --apply --write-secrets; flip to keep once it exists. |
| `crm/dev/e2e-test-crm/sen-vang-agent` | crm | AA-Partner e2e/helpers/signin.ts (E2E Dev, Playwright); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | cli (tools/identity/crm_dev_identity.py) | scheduled 365 d | 2026-10-24 | **keep** | AA-939 (S249): sign-in material of the synthetic partner-pool e2e user e2e-test-crm-sen-vang-agent (synthetic agency, MFA). Test-only. |
| `crm/dev/e2e-test-crm/sen-vang-assistant` | crm | AA-Partner e2e/helpers/signin.ts (E2E Dev, Playwright); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | cli (tools/identity/crm_dev_identity.py) | scheduled 365 d | 2026-10-24 | **keep** | AA-939 (S249): sign-in material of the synthetic partner-pool e2e user e2e-test-crm-sen-vang-assistant (synthetic agency, MFA). Test-only. |
| `crm/dev/e2e-test-crm/sen-vang-owner` | crm | AA-Partner e2e/helpers/signin.ts (E2E Dev, Playwright); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | cli (tools/identity/crm_dev_identity.py) | scheduled 365 d | 2026-10-24 | **keep** | AA-939 (S249): sign-in material of the synthetic partner-pool e2e user e2e-test-crm-sen-vang-owner (synthetic agency, MFA). Test-only. |
| `crm/dev/e2e-test-crm/southern-cross-agent` | crm | AA-Partner e2e/helpers/signin.ts (E2E Dev, Playwright); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | cli (tools/identity/crm_dev_identity.py) | scheduled 365 d | 2026-10-24 | **keep** | AA-939 (S249): sign-in material of the synthetic partner-pool e2e user e2e-test-crm-southern-cross-agent (synthetic agency, MFA). Test-only. |
| `crm/dev/e2e-test-crm/southern-cross-owner` | crm | root tools/uat/lib/crm-signin.cjs (identity SC: live checks of the CRM, never E2E Dev; AA-1470); written by AA-CIS-Infra tools/identity/crm_dev_identity.py | cli (tools/identity/crm_dev_identity.py) | scheduled 365 d | 2026-10-24 | **keep** | AA-939 (S249): sign-in material of the synthetic partner-pool e2e user e2e-test-crm-southern-cross-owner (synthetic agency, MFA). Test-only. |
| `acp/cms/692a3214-5cc2-46c6-a5ca-265389747269` | cis | AA-CIS-App api/routers/v1_integrations.py (tenant CMS credentials, acp/cms/{tenant_id}); task role grant modules/ecs/main.tf | app-runtime | on incident | 2026-10-20 | **keep** | Second test tenant CMS connection (created 20/10/2026 by the app). Per-tenant secrets appear here as tenants connect a CMS; first registered at S250 close. |
| `acp/cms/41ea21ee-77ee-5474-bd6d-aa738d2da990` | cis | AA-CIS-App tenant CMS connector (app-runtime, per tenant) | app-runtime | on incident | 2026-11-13 | **keep** | Tenant-owned CMS credential of a Dev test tenant. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `acp/cms/9149d3c6-fcaf-4400-8e7a-4ed5e557e146` | cis | AA-CIS-App tenant CMS connector (app-runtime, per tenant) | app-runtime | on incident | 2026-11-09 | **keep** | Tenant-owned CMS credential of a Dev test tenant. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `acp/social/41ea21ee-77ee-5474-bd6d-aa738d2da990` | cis | AA-CIS-App tenant social connector (app-runtime, per tenant) | app-runtime | on incident | 2026-11-13 | **keep** | Tenant-owned social credential of a Dev test tenant. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `crm/dev/e2e-test-crm/pilot-rehearsal-01-agent` | partner | AA-Partner pilot rehearsal (synthetic agency user, crm_dev_identity.py) | cli | scheduled 365 d | 2026-11-13 | **keep** | Synthetic agent of the pilot rehearsal agency. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `crm/dev/e2e-test-crm/pilot-rehearsal-01-owner` | partner | AA-Partner pilot rehearsal (synthetic agency user, crm_dev_identity.py) | cli | scheduled 365 d | 2026-11-13 | **keep** | Synthetic owner of the pilot rehearsal agency. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `crm/dev/e2e-test-studio/viewer` | partner | AA-Partner Content studio smoke (synthetic studio viewer) | cli | scheduled 365 d | 2026-10-29 | **keep** | Synthetic Content studio viewer on the E2E tenant. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |

### GitHub Actions secrets and variables (84)

| Name | Store | Owner app | Consumers (main) | Rotation | Status | Notes |
|---|---|---|---|---|---|---|
| `ADMIN_SECRET` | `github:AA-CIS-App` | cis | — | retired | **removed** | Repo-level copy of the main admin secret (S241 P0-1). Confirmed absent on 19/10/2026 (S244, `gh secret list`); the only GitHub copy is environment `dev` (next row). |
| `ADMIN_SECRET` | `github:AA-CIS-App/dev` | cis | AA-CIS-App .github/workflows/deploy-dev.yml:51, :234 (jobs with environment: dev) | copy of `aa-cis/dev/admin-secret` | **keep** | Deploy Dev pre-deploy gate + post-deploy smoke. Updated with AA-816 I6 (S244). |
| `AWS_REGION` | `github:AA-CIS-App` | cis | deploy-dev.yml:28, :73, :109; eval-regression.yml:31 | identifier | **keep** | Not a secret (S241 E12: move to a variable). |
| `AWS_ROLE_ARN` | `github:AA-CIS-App` | cis | — | retired | **removed** | Repo-level legacy value for the retired aa-cis-dev-role. Absent in the S245 listing (20/10/2026); the env `dev` copy is the only one. Open item 6 closed. |
| `AWS_ROLE_ARN` | `github:AA-CIS-App/dev` | cis | deploy-dev.yml:72, :108; eval-regression.yml:43 (jobs with environment: dev) | identifier | **keep** | aa-cis-dev-app-deploy role ARN (not a secret). |
| `ECR_REGISTRY` | `github:AA-CIS-App` | cis | deploy-dev.yml:29 | identifier | **keep** | Not a secret (move to a variable). |
| `ECR_REPOSITORY` | `github:AA-CIS-App` | cis | deploy-dev.yml:30 | identifier | **keep** | Not a secret (move to a variable). |
| `ECS_CLUSTER` | `github:AA-CIS-App` | cis | deploy-dev.yml:31; eval-regression.yml:32 | identifier | **keep** | Not a secret (move to a variable). |
| `ECS_SERVICE` | `github:AA-CIS-App` | cis | deploy-dev.yml:32, :118; eval-regression.yml:33 | identifier | **keep** | Not a secret (move to a variable). |
| `E2E_ADMIN_USERNAME` | `github:AA-CIS-App` | cis | ui-smoke.yml:58 | identifier | **keep** | Since S244 (AA-878 N1) the viewer account e2e-claude-code-viewer; was e2e-claude-code (full admin). Preview smoke in viewer mode 59 passed / 7 skipped. Still repo-level (item 7), viewer-only. |
| `E2E_ADMIN_PASSWORD` | `github:AA-CIS-App` | cis | ui-smoke.yml:59 | copy of `aa-cis/dev/e2e-test-viewer` | **keep** | See E2E_ADMIN_USERNAME (N1 done S244: value from aa-cis/dev/e2e-test-viewer). |
| `VERCEL_AUTOMATION_BYPASS_SECRET` | `github:AA-CIS-App` | cis | — | retired | **deleted** | Vercel deployment-protection bypass for aa-cis-frontend previews. No workflow reads it since 07/11/2026 (S272, AA-911 Vercel retirement) (vercel-deploy.yml deleted; ui-smoke.yml and visual.yml no longer pass it). Delete from the repo. |
| `VERCEL_TOKEN` | `github:AA-CIS-App` | cis | — | retired | **deleted** | Vendor Vercel token, preview + production in one job (S241 P0-1). vercel-deploy.yml deleted 07/11/2026 (S272, AA-911 Vercel retirement). Delete from the repo. |
| `VERCEL_DEPLOY_HOOK` | `github:AA-CIS-App` | cis | — | retired | **deleted** | Deleted 17/10/2026 (AA-866); absent in the S245 listing. Stale aa-296/299/300 branches still name it in ci.yml but can no longer use it. |
| `ACPCORE_READ_TOKEN` | `github:AA-CIS-App` | cis | — | retired | **deleted** | PAT for the archived AA-ACP-Core repo. Secret deleted 17/10/2026 (AA-866); absent in the S245 listing. The PAT itself still needs revoking in GitHub settings (the tech lead; not the `gho_` token rotated in S245). |
| `VERCEL_PORTAL_BYPASS_SECRET` | `github:AA-CIS-App` | cis | ui-smoke-portal.yml:58; vercel-deploy-portal.yml:171 | retired | **deleted** | AA-885: bypass secret of the Vercel project aa-cis-portal, set 19/10. The S245 Vercel listing shows no aa-cis-portal project in the team (access review F-6). Deleted 25/10/2026 (S250, AA-979 P2a-3, CIS #997): the portal deploys from AA-Partner (row below). |
| `E2E_TENANT_API_KEY` | `github:AA-CIS-App` | cis | ui-smoke-portal.yml:61 (portal smoke) | retired | **deleted** | AA-885: test tenant portal API key for the portal smoke, set 19/10. Deleted 25/10/2026 (S250, AA-979 P2a-3, CIS #997): the portal deploys from AA-Partner (row below). |
| `E2E_MAIL_ROLE_ARN` | `github:AA-CIS-App/e2e` | cis | e2e-cognito.yml:48 (environment e2e) | identifier | **keep** | AA-816 E1: role ARN (not a secret value) of the SES e2e mailbox reader, set 19/10 in env `e2e` (branch policy). |
| `VERCEL_AUTOMATION_BYPASS_SECRET` | `github:AA-Booking` | booking | AA-Booking .github/workflows/vercel-deploy.yml:161 (optional) | retired | **removed** | Absent in the S245 listing (repo + envs). The workflow only logs the status code without it; re-add and flip to keep if wanted. AWS deploy settings are vars.*, not secrets. |
| `VERCEL_TOKEN` | `github:AA-Booking` | booking | — | retired | **deleted** | Vendor Vercel token. vercel-deploy.yml deleted 07/11/2026 (S272, AA-911 Vercel retirement). Delete from the repo. |
| `VERCEL_AUTOMATION_BYPASS_SECRET` | `github:AA-TripPlanner-Web` | tripplanner | — | retired | **removed** | Absent in the S245 listing (repo + envs). Optional in the workflow; re-add and flip to keep if wanted. No reader since 08/11/2026 (S272, AA-1038): vercel-deploy.yml deleted, visual.yml no longer passes it; do not re-add. |
| `VERCEL_TOKEN` | `github:AA-TripPlanner-Web` | tripplanner | — | retired | **deleted** | Deleted 08/11/2026 (S272, AA-1038: Vercel project aa-tripplanner removed; GitHub VERCEL_TOKEN removed). Vendor Vercel token. vercel-deploy.yml deleted 08/11/2026 (S272, AA-1038 Vercel retirement); the frontend deploys with deploy-web-dev.yml. Delete from the repo. |
| `AWS_DEPLOY_ROLE_ARN` | `github:AA-TripPlanner-Web` | tripplanner | AA-TripPlanner-Web deploy-lambdas.yml:59, :69; deploy-web-dev.yml (AA-1038) | identifier | **keep** | Lambda deploy role ARN (AA-902), a repo secret so the public repo holds no ARN; not a secret value. Added S245 (was UNREGISTERED). AA-1038: the same role deploys the TripPlanner web on ECS. |
| `TP_MAPBOX_PUBLIC_TOKEN` | `github:AA-TripPlanner-Web` | tripplanner | AA-TripPlanner-Web deploy-web-dev.yml (build arg NEXT_PUBLIC_MAPBOX_TOKEN of the ECS image) | copy of `Mapbox public token (NEXT_PUBLIC_MAPBOX_TOKEN) + account` | **keep** | AA-1038 (S272): the Mapbox PUBLIC token (URL-restricted, shipped to every browser by design). A secret only because the workflow lint refuses vars names with TOKEN. Set before the first ECS deploy; flip to keep then. Created 08/11/2026 (S272); read by every Deploy Web Dev build. The Vercel NEXT_PUBLIC_MAPBOX_TOKEN copy left with the Vercel project (AA-1038). |
| `AWS_ROLE_ARN` | `github:AA-CIS-Infra` | infra | AA-CIS-Infra .github/workflows/terraform-plan.yml:27 (no environment) | identifier | **keep** | aa-cis-infra-tf-plan role ARN (not a secret). |
| `AWS_ROLE_ARN` | `github:AA-CIS-Infra/prod` | infra | terraform-apply.yml:37; db-migrate.yml:206; db-schema-dump.yml:90; db-isolation-probe.yml:79 (environment: prod) | retired | **deleted** | aa-cis-infra-tf-apply role ARN (not a secret). Env `prod` has no GitHub protection rule; the OIDC trust requires `refs/heads/main` (access review F-7). The role reads every Secrets Manager secret (open item 10). |
| `AWS_REGION` | `github:AA-CIS-Infra` | infra | terraform-apply.yml:38, :53 | identifier | **keep** | Not a secret. |
| `TF_STATE_BUCKET` | `github:AA-CIS-Infra` | infra | terraform-apply.yml:51; terraform-plan.yml:41 | identifier | **keep** | Not a secret. |
| `MGMT_ACCOUNT_ID` | `github:AA-CIS-Infra` | infra | terraform-plan.yml, terraform-apply.yml, terraform-drift.yml (management root role ARNs and state bucket; since S273 also `TF_VAR_org_management_account_id` of the aa365 plans) | identifier | **keep** | Management account ID (AA-1004). Not a secret value; a secret so the public repo and its run logs hold no account ID. Registered S273 (was unregistered since S259). |
| `MGMT_TFVARS` | `github:AA-CIS-Infra` | infra | terraform-plan.yml, terraform-apply.yml, terraform-drift.yml (management root inputs) | identifier | **keep** | `terraform.tfvars` of the management root (AA-1004): e-mails, Identity Center users, member account IDs; since S273 also `org_access_pending_account_ids`. Registered S273 (was unregistered since S259). |
| `MGMT_ORG_ID` | `github:AA-CIS-Infra` | infra | terraform-plan.yml, terraform-apply.yml, terraform-drift.yml (`TF_VAR_org_management_org_id` of the aa365 plans) | identifier | **keep** | AA-1004 (S273): ID of the AA organization, the `aws:PrincipalOrgID` condition of the nonprod account's `OrganizationAccountAccessRole`. Not a secret value. Set 08/11/2026 before the Infra branch that reads it was pushed (GitHub passes a missing secret as an empty string), one line: `aws organizations describe-organization --profile aa-mgmt --query Organization.Id --output text \| gh secret set MGMT_ORG_ID -R AdventureAsia365-Ecosys/AA-CIS-Infra`. Required once `accounts/aa365` sets `org_access_role_enabled = true` (the variable validation rejects an empty value then). |
| `BEDROCK_ACCT_PAYER_ID` | `github:AA-CIS-Infra` | infra | terraform-plan.yml, terraform-apply.yml, terraform-drift.yml (`TF_VAR_bedrock_acct_payer_id` of the aa365 plans: the acc1 assume grant of the CIS task role and the task env `BEDROCK_ACCT_PAYER`) | identifier | **keep** | AA-1095 (S278): acc1's account ID (Bedrock chat serving while acc3 is blocked, ADR 0001a Note S278). Not a secret value; a secret so the public Infra repo and its run logs hold no ID of a personal account. Unset (an empty string in CI): the aa365 plan leaves the acc1 statement out and the env empty. Set it before the Infra branch's plan, one line: `aws sts get-caller-identity --profile pqnghiep-admin --query Account --output text \| gh secret set BEDROCK_ACCT_PAYER_ID -R AdventureAsia365-Ecosys/AA-CIS-Infra`; **keep** once set. |
| `ALERT_EMAIL_SECONDARY` | `github:AA-CIS-Infra` | infra | terraform-plan.yml, terraform-apply.yml, terraform-drift.yml (`TF_VAR_alert_email_secondary` of the aa365 plans: the second e-mail subscription of the alerts topic, `accounts/aa365/observability.tf`) | identifier | **planned** | AA-1110 (S283): the second alert recipient's inbox (a role address of the second key-holder). Not a credential; a secret so the public Infra repo and its run logs never publish the inbox that receives every alarm (spam / phishing target). Repo level, not an environment: the PR plan and drift jobs run without one. Unset (an empty string in CI): no second subscription. Set it when the tech lead names the inbox (`gh secret set ALERT_EMAIL_SECONDARY -R AdventureAsia365-Ecosys/AA-CIS-Infra`, value on stdin), then dispatch Terraform Apply (aa365); **keep** once set. Never in `terraform.tfvars` (the Infra test `test_aa1110_second_alert_channel.py` fails). |
| `CHAT_ALERTS_SLACK_TEAM_ID` | `github:AA-CIS-Infra` | infra | terraform-plan.yml, terraform-apply.yml, terraform-drift.yml (`TF_VAR_chat_alerts_slack_team_id` of the aa365 plans: the Slack workspace of the chat alert channel, `accounts/aa365/chat_alerts.tf`) | identifier | **planned** | AA-1110 (S297): ID of the Slack workspace authorised in Amazon Q Developer in chat applications. Not a credential; a secret so the public Infra repo and its run logs hold no workspace identifier. Repo level. Read only while `chat_alerts_enabled = true` (the plan fails if it is missing then). Steps: [turn on the second alert channel](../ops/runbooks/chat-alert-channel.md) piece A; **keep** once set and applied. |
| `CHAT_ALERTS_SLACK_CHANNEL_ID` | `github:AA-CIS-Infra` | infra | terraform-plan.yml, terraform-apply.yml, terraform-drift.yml (`TF_VAR_chat_alerts_slack_channel_id` of the aa365 plans) | identifier | **planned** | AA-1110 (S297): ID of the Slack channel that receives the alarms. Not a credential; kept out of the public Infra repo like the workspace ID. Repo level. Read only while `chat_alerts_enabled = true`; **keep** once set and applied. |
| `WEBSITE_DEPLOY_ROLE_ARN` | `github:AA-Website/dev` | website | AA-Website deploy.yml (job deploy, environment: dev) | identifier | **planned** | AA-1192 (S298): role ARN of `aa-website-dev-deploy` (Terraform output `website_edge.deploy_role_arn`). Not a credential; a secret because AA-Website is public and a variable is printed in the run log. Set after the first Terraform apply of `accounts/aa365/website_edge.tf` (AA-CIS-Infra `docs/runbooks/commercial-site.md`); **keep** once set and the first deploy is green. |
| `WEBSITE_BUCKET` | `github:AA-Website/dev` | website | AA-Website deploy.yml (job deploy, environment: dev) | identifier | **planned** | AA-1192 (S298): name of the private site bucket (Terraform output `website_edge.bucket`; it carries the account id). Not a credential; a secret because AA-Website is public and a variable is printed in the run log. Set after the first Terraform apply of `accounts/aa365/website_edge.tf` (AA-CIS-Infra `docs/runbooks/commercial-site.md`); **keep** once set and the first deploy is green. |
| `WEBSITE_DISTRIBUTION_ID` | `github:AA-Website/dev` | website | AA-Website deploy.yml (job deploy, environment: dev) | identifier | **planned** | AA-1192 (S298): id of the site's CloudFront distribution (Terraform output `website_edge.distribution_id`). Not a credential; a secret because AA-Website is public and a variable is printed in the run log. Set after the first Terraform apply of `accounts/aa365/website_edge.tf` (AA-CIS-Infra `docs/runbooks/commercial-site.md`); **keep** once set and the first deploy is green. |
| `TF_VAR_DB_PASSWORD` | `github:AA-CIS-Infra` | infra | none since AA-1182 (S297): no workflow reads it | retired | **deleted** | Former CI copy of the RDS master password; superseded by the RDS-managed master secret. Deleted 28/11/2026 (S297). |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-CIS-App/release` | ecosystem | not yet on main (release-please AA-891; Infra docs workflows); `kit-sync.yml` sync job (AA-994 S3s: token narrowed to one consumer app repo, Contents + Pull requests write) | retired | **deleted** | AA-901. Key of the GitHub App `aa-ecosys-ci-bot` (app id 5421877, variable `AA_CI_BOT_APP_ID`). |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-CIS-App/ci-bot` | ecosystem | .github/workflows/release-please.yml; kit-sync.yml (sync job); llm-core-sync.yml; migration-sync-wake.yml; test-durations.yml | copy of `GitHub App aa-ecosys-ci-bot` | **keep** | AA-1183 part 2: the one copy of the App key in this repo (environment `ci-bot`, main only, no reviewers); set 28/11/2026. |
| `AA_CI_BOT_APP_ID` | `github-var:AA-CIS-App` | ecosystem | every ci-bot workflow (`vars.AA_CI_BOT_APP_ID`) | identifier | **keep** | Repo variable: the App id. An identifier, not a credential. |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Booking/release` | ecosystem | not yet on main (release-please AA-891; Infra docs workflows) | retired | **deleted** | AA-901. Key of the GitHub App `aa-ecosys-ci-bot` (app id 5421877, variable `AA_CI_BOT_APP_ID`). |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Booking/ci-bot` | ecosystem | .github/workflows/release-please.yml; migration-sync-wake.yml | copy of `GitHub App aa-ecosys-ci-bot` | **keep** | AA-1183 part 2: the one copy of the App key in this repo (environment `ci-bot`, main only, no reviewers); set 28/11/2026. |
| `AA_CI_BOT_APP_ID` | `github-var:AA-Booking` | ecosystem | every ci-bot workflow (`vars.AA_CI_BOT_APP_ID`) | identifier | **keep** | Repo variable: the App id. An identifier, not a credential. |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-TripPlanner-Web/release` | ecosystem | not yet on main (release-please AA-891; Infra docs workflows) | retired | **deleted** | AA-901. Key of the GitHub App `aa-ecosys-ci-bot` (app id 5421877, variable `AA_CI_BOT_APP_ID`). |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-TripPlanner-Web/ci-bot` | ecosystem | .github/workflows/release-please.yml; migration-sync-wake.yml | copy of `GitHub App aa-ecosys-ci-bot` | **keep** | AA-1183 part 2: the one copy of the App key in this repo (environment `ci-bot`, main only, no reviewers); set 28/11/2026. |
| `AA_CI_BOT_APP_ID` | `github-var:AA-TripPlanner-Web` | ecosystem | every ci-bot workflow (`vars.AA_CI_BOT_APP_ID`) | identifier | **keep** | Repo variable: the App id. An identifier, not a credential. |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-CIS-Infra` | ecosystem | db-schema-dump.yml:233; docs-gen.yml:102, :199; migration-copy-guard.yml:172 (retention-rows job, Contents read; AA-929) — replaced `ROOT_REPO_DOCS_TOKEN` (AA-CIS-Infra #281, S247) | retired | **deleted** | AA-901. Key of the GitHub App `aa-ecosys-ci-bot` (app id 5421877, variable `AA_CI_BOT_APP_ID`). |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-CIS-Infra/ci-bot` | ecosystem | .github/workflows/db-schema-dump.yml (publish job); docs-gen.yml (publish job); migration-sync.yml | copy of `GitHub App aa-ecosys-ci-bot` | **keep** | AA-1183 part 2: the one copy of the App key in this repo (environment `ci-bot`, main only, no reviewers); set 28/11/2026. |
| `AA_CI_BOT_APP_ID` | `github-var:AA-CIS-Infra` | ecosystem | every ci-bot workflow (`vars.AA_CI_BOT_APP_ID`) | identifier | **keep** | Repo variable: the App id. An identifier, not a credential. |
| `ROOT_REPO_DOCS_TOKEN` | `github:AA-CIS-Infra` | infra | — | retired | **deleted** | Personal access token with write to the root repo (S241 P1-2). Its three Infra docs workflows moved to the `aa-ecosys-ci-bot` App token (AA-CIS-Infra #281); GitHub secret deleted 22/10/2026 (S247). The PAT behind it (most likely `aa-cis-infra-schema-dump`) was deleted by the tech lead 28/11/2026 (S297): see the GitHub tokens vendor row. |
| `VERCEL_TOKEN` | `github:AA-Partner` | crm | — (vercel-deploy-portal.yml deleted, AA-979 P2b clean-up) | retired | **deleted** | AA-979 P2a-2 (S250): Vercel token scoped to the team (name aa-partner-ci); it deployed the Vercel project aa-cis-portal. S256 (28/10/2026): the P2b clean-up deletes the project and its workflow; delete this secret the day the AA-Partner clean-up PR merges and revoke the token aa-partner-ci in the Vercel team settings (lesson S241: old branches keep repo-level secrets). |
| `VERCEL_PORTAL_BYPASS_SECRET` | `github:AA-Partner` | crm | — (no workflow on main after the AA-979 P2b clean-up) | retired | **deleted** | AA-979 P2a-2 (S250): deployment-protection bypass of the Vercel project aa-cis-portal. S256: the project is deleted at the P2b clean-up; delete this secret the same day. |
| `E2E_TENANT_API_KEY` | `github:AA-Partner` | crm | — (the Fargate portal smoke signs in with the partner pool since the AA-979 P2b clean-up) | retired | **deleted** | AA-979 P2a-2 (S250): test tenant API key for the portal smoke. S256: API-key sign-in is off on the studio (`PORTAL_API_KEY_SIGNIN=false`); the smoke uses `E2EPORTALEMAIL` / `E2EPORTALPASSWORD` / `E2EPORTALTOTP`. Delete the day the AA-Partner clean-up PR merges. The CIS key itself (aa-cis/dev/e2e-tenant/*) stays: machine API access. `VERCEL_PORTAL_PROJECT_ID` (repo variable) goes too. |
| `E2EPORTALEMAIL` | `github:AA-Partner` | crm | AA-Partner .github/workflows/ui-smoke-portal.yml (smoke step env), passed by deploy-portal-dev.yml | identifier | **keep** | AA-979 P2b clean-up (S256): sign-in e-mail of the synthetic partner-pool e2e studio user (a Content studio membership on the E2E tenant). Repo-level: the reusable smoke is called without an environment. |
| `E2EPORTALPASSWORD` | `github:AA-Partner` | crm | same as `E2EPORTALEMAIL` | scheduled 365 d | **keep** | AA-979 P2b clean-up (S256): password of the same synthetic user. |
| `E2EPORTALTOTP` | `github:AA-Partner` | crm | same as `E2EPORTALEMAIL` | scheduled 365 d | **keep** | AA-979 P2b clean-up (S256): TOTP seed of the same synthetic user (partner pool MFA). |
| `E2E_MAIL_ROLE_ARN` | `github:AA-Partner/e2e` | crm | AA-Partner .github/workflows/e2e-dev.yml:70 (environment e2e) | identifier | **keep** | AA-936/AA-939 (S249): role ARN (not a secret value) of the read-only SES e2e mailbox reader. Scope taken from the workflow's environment; not yet confirmed by a GitHub listing (subagents cannot list GitHub secrets). |
| `E2ECRMPASSWORD` | `github:AA-Partner/e2e` | crm | AA-Partner .github/workflows/e2e-dev.yml:76 | scheduled 365 d | **keep** | AA-939 (S249): password of the synthetic MFA partner-pool e2e owner (copy of a crm/dev/e2e-test-crm/* secret). Scope taken from the workflow's environment; not yet confirmed by a GitHub listing (subagents cannot list GitHub secrets). |
| `E2ECRMTOTP` | `github:AA-Partner/e2e` | crm | AA-Partner .github/workflows/e2e-dev.yml:77 | scheduled 365 d | **keep** | AA-939 (S249): TOTP seed of the same synthetic e2e owner (partner pool MFA). Scope taken from the workflow's environment; not yet confirmed by a GitHub listing (subagents cannot list GitHub secrets). |
| `SCRUB_CORPUS_ROLE_ARN` | `github:AA-Partner/scrub-corpus` | crm | AA-Partner .github/workflows/scrub-corpus.yml:65, :97 (environment scrub-corpus) | identifier | **keep** | AA-938 (S249): role ARN (not a secret value) of the nightly Scrub corpus job. Scope taken from the workflow's environment; not yet confirmed by a GitHub listing (subagents cannot list GitHub secrets). |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Partner/release` | ecosystem | AA-Partner .github/workflows/release-please.yml:42 (environment release) | retired | **deleted** | AA-901: key of the GitHub App aa-ecosys-ci-bot for release-please in AA-Partner. Scope taken from the workflow's environment; not yet confirmed by a GitHub listing (subagents cannot list GitHub secrets). |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Partner/ci-bot` | ecosystem | .github/workflows/release-please.yml; migration-sync-wake.yml | copy of `GitHub App aa-ecosys-ci-bot` | **keep** | AA-1183 part 2: the one copy of the App key in this repo (environment `ci-bot`, main only, no reviewers); set 28/11/2026. |
| `AA_CI_BOT_APP_ID` | `github-var:AA-Partner` | ecosystem | every ci-bot workflow (`vars.AA_CI_BOT_APP_ID`) | identifier | **keep** | Repo variable: the App id. An identifier, not a credential. |
| `GOLDEN_GUARD_KEY` | `github:AA-CIS-App` | cis | AA-CIS-App .github/workflows/ci.yml:92 (golden-set text guard) | scheduled 365 d | **keep** | HMAC key of the golden-set text guard (fingerprints, no text). Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `AWS_ROLE_ARN` | `github:AA-CIS-Infra/dev` | infra | AA-CIS-Infra terraform-apply.yml, db-migrate.yml, db-schema-dump.yml, db-isolation-probe.yml and the other jobs with environment: dev | identifier | **keep** | Apply role ARN (not a secret); replaces the environment prod copy. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `AWS_ROLE_ARN` | `github:AA-CIS-Infra/dev-db-auto` | infra | AA-CIS-Infra migration-apply.yml, db-auto-apply-role-check.yml (environment: dev-db-auto) | identifier | **keep** | Migration auto-apply role ARN (not a secret). Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `AWS_ACCOUNT_ALIASES` | `github:AA-CIS-Infra` | infra | AA-CIS-Infra docs-gen.yml:144, image-scan.yml:135 (account label table) | identifier | **keep** | Account label table kept as a secret so the public repo prints no account ID; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `COMPLIANCE_EVIDENCE_BUCKET` | `github:AA-CIS-Infra` | infra | AA-CIS-Infra compliance-aws.yml:99, :158, :177, :260 | identifier | **keep** | Evidence bucket name; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `COMPLIANCE_EVIDENCE_ROLE_ARN` | `github:AA-CIS-Infra` | infra | AA-CIS-Infra compliance-aws.yml:117, :204 | identifier | **keep** | Evidence collector role ARN; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `IMAGE_SCAN_UPLOAD_ROLE_ARN` | `github:AA-CIS-Infra` | infra | AA-CIS-Infra image-scan.yml:249, :273 | identifier | **keep** | Image scan upload role ARN; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `E2ECRMASSISTANTPASSWORD` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:100 | scheduled 365 d | **keep** | Password of the synthetic CRM assistant user (copy of crm/dev/e2e-test-crm/sen-vang-assistant). Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `E2ECRMASSISTANTTOTP` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:101 | scheduled 365 d | **keep** | TOTP seed of the same synthetic user. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `E2ECRMAGENTPASSWORD` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:184 | scheduled 365 d | **keep** | Password of the synthetic CRM agent user (copy of crm/dev/e2e-test-crm/sen-vang-agent). Registered S325 (AA-1182): set in the E2E Dev run 51939908848 (26/12/2026), never registered. |
| `E2ECRMAGENTTOTP` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:185 | scheduled 365 d | **keep** | TOTP seed of the same synthetic user. Registered S325 (AA-1182): set in the E2E Dev run 51939908848 (26/12/2026), never registered. |
| `E2ECRMSTUDIOOWNEREMAIL` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:187 | identifier | **keep** | Sign-in e-mail of the synthetic studio owner; not a credential. Registered S325 (AA-1182): set in the E2E Dev run 51939908848 (26/12/2026), never registered. |
| `E2ECRMSTUDIOOWNERPASSWORD` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:188 | scheduled 365 d | **keep** | Password of the synthetic studio owner (copy of crm/dev/e2e-test-crm/pilot-rehearsal-01-owner). Registered S325 (AA-1182): set in the E2E Dev run 51939908848 (26/12/2026), never registered. |
| `E2ECRMSTUDIOOWNERTOTP` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:189 | scheduled 365 d | **keep** | TOTP seed of the same synthetic user. Registered S325 (AA-1182): set in the E2E Dev run 51939908848 (26/12/2026), never registered. |
| `E2ECRMINVITEOWNERPASSWORD` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:191 | scheduled 365 d | **planned** | Password of the synthetic invite owner (copy of crm/dev/e2e-test-crm/harbour-lights-owner). Read on invite runs only (inputs.invite). Added S325 (AA-1182) as planned: the workflow names it, its presence in the environment is not checked; flip to keep once `gh secret list` shows it. |
| `E2ECRMINVITEOWNERTOTP` | `github:AA-Partner/e2e` | partner | AA-Partner .github/workflows/e2e-dev.yml:192 | scheduled 365 d | **planned** | TOTP seed of the same synthetic user. Read on invite runs only (inputs.invite). Added S325 (AA-1182) as planned: the workflow names it, its presence in the environment is not checked; flip to keep once `gh secret list` shows it. |
| `COMPLIANCE_EVIDENCE_BUCKET` | `github:AA-Ecosys` | ecosystem | AA-Ecosys .github/workflows/compliance-evidence.yml:76 | identifier | **keep** | Evidence bucket name; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `COMPLIANCE_EVIDENCE_ROLE_ARN` | `github:AA-Ecosys` | ecosystem | AA-Ecosys .github/workflows/compliance-evidence.yml:109 | identifier | **keep** | Evidence collector role ARN; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `DOCS_SYNC_BUCKET` | `github:AA-Ecosys` | ecosystem | AA-Ecosys docs-sync.yml, delivery-metrics.yml, external-checks.yml | identifier | **keep** | Docs sync bucket name; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `DOCS_SYNC_ROLE_ARN` | `github:AA-Ecosys` | ecosystem | AA-Ecosys docs-sync.yml:201, delivery-metrics.yml:141, external-checks.yml | identifier | **keep** | Docs sync role ARN; not a credential. Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `LINEAR_PLAN_SYNC_KEY` | `github:AA-Ecosys` | ecosystem | AA-Ecosys .github/workflows/plan-sync.yml:55, :105 | scheduled 365 d | **planned** | Read-only Linear key of the plan sync workflow (dispatch only; it skips while the key is not set). Added S325 (AA-1182) as planned: no run and no listing shows that it exists; flip to keep once `gh secret list` shows it. |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Ecosys/ci-hygiene` | ecosystem | AA-Ecosys .github/workflows/ci-hygiene.yml:135, :149 | retired | **deleted** | Copy of the aa-ecosys-ci-bot App private key (environment ci-hygiene). Registered S296 (AA-1183 part 1): present in the S295 listing (27/11/2026), never registered. |
| `AA_CI_BOT_PRIVATE_KEY` | `github:AA-Ecosys/ci-bot` | ecosystem | .github/workflows/ci-hygiene.yml (hygiene job); .github/workflows/plan-sync.yml; .github/workflows/secret-rotation.yml (github job, Secrets + Environments read) | copy of `GitHub App aa-ecosys-ci-bot` | **keep** | AA-1183 part 2: the one copy of the App key in this repo (environment `ci-bot`, master only, no reviewers); set 28/11/2026. |
| `AA_CI_BOT_APP_ID` | `github-var:AA-Ecosys` | ecosystem | every ci-bot workflow (`vars.AA_CI_BOT_APP_ID`) | identifier | **keep** | Repo variable: the App id. An identifier, not a credential. |

### Vercel environment variables (secret-bearing) (14)

| Name | Store | Owner app | Consumers (main) | Rotation | Status | Notes |
|---|---|---|---|---|---|---|
| `ADMIN_SECRET` | `vercel:aa-cis-frontend` | cis | — | retired | **deleted** | One name, two values (S244): Production = main secret (I6); Preview = Preview credential capped at viewer (C9). Open item 1 closed. Vercel project aa-cis-frontend retired 07/11/2026 (S272, AA-911 Vercel retirement): the CIS admin runs on ECS (aa-cis-dev-admin, values from aa-cis/dev/admin-web / aa-cis/dev/admin-secret); deleted with the project. |
| `ADMIN_PASSWORD` | `vercel:aa-cis-frontend` | cis | — | retired | **deleted** | S241 inventory; no reader in AA-CIS-App code on main (nor ADMIN_USERNAME). Candidate orphan: confirm in Vercel and delete by hand (not in the M2 list yet). Vercel project aa-cis-frontend retired 07/11/2026 (S272, AA-911 Vercel retirement): the CIS admin runs on ECS (aa-cis-dev-admin, values from aa-cis/dev/admin-web / aa-cis/dev/admin-secret); deleted with the project. |
| `ADMIN2_PASSWORD` | `vercel:aa-cis-frontend` | cis | — | retired | **deleted** | Same as ADMIN_PASSWORD (with ADMIN2_USERNAME): no reader on main, candidate orphan. Still present 20/10, type Encrypted (`readable-secret`). Vercel project aa-cis-frontend retired 07/11/2026 (S272, AA-911 Vercel retirement): the CIS admin runs on ECS (aa-cis-dev-admin, values from aa-cis/dev/admin-web / aa-cis/dev/admin-secret); deleted with the project. |
| `INTERNAL_API_KEY` | `vercel:aa-cis-frontend` | cis | — | retired | **deleted** | No backend reader of INTERNAL_API_KEY on main (the s4_trigger Lambda is gone); verify what the X-API-Key value is, then drop or document. Vercel project aa-cis-frontend retired 07/11/2026 (S272, AA-911 Vercel retirement): the CIS admin runs on ECS (aa-cis-dev-admin, values from aa-cis/dev/admin-web / aa-cis/dev/admin-secret); deleted with the project. |
| `SENTRY_AUTH_TOKEN` | `vercel:aa-cis-frontend` | cis | — | retired | **deleted** | Vendor Sentry. Type Encrypted: Vercel flags `readable-secret` (S245); re-create as Sensitive (F-5). Vercel project aa-cis-frontend retired 07/11/2026 (S272, AA-911 Vercel retirement): the CIS admin runs on ECS (aa-cis-dev-admin, values from aa-cis/dev/admin-web / aa-cis/dev/admin-secret); deleted with the project. The ECS image build does not upload source maps (no Sentry auth token in Deploy Admin Dev). |
| `COGNITO_CIS_ADMIN_CLIENT_SECRET` | `vercel:aa-cis-frontend` | identity | — | retired | **deleted** | AA-816 / ADR 0006a. The secret also sits in Terraform state (client resource). Vercel project aa-cis-frontend retired 07/11/2026 (S272, AA-911 Vercel retirement): the CIS admin runs on ECS (aa-cis-dev-admin, values from aa-cis/dev/admin-web / aa-cis/dev/admin-secret); deleted with the project. |
| `COGNITO_BREAKGLASS_CLIENT_SECRET` | `vercel:aa-cis-frontend` | identity | — | retired | **deleted** | AA-816. Vercel project aa-cis-frontend retired 07/11/2026 (S272, AA-911 Vercel retirement): the CIS admin runs on ECS (aa-cis-dev-admin, values from aa-cis/dev/admin-web / aa-cis/dev/admin-secret); deleted with the project. |
| `TRIPPLANNER_API_KEY` | `vercel:aa-tripplanner` | tripplanner | — | retired | **deleted** | Deleted 08/11/2026 (S272, AA-1038: Vercel project aa-tripplanner removed; GitHub VERCEL_TOKEN removed). Must be set on Production, Preview and Development (S237 lesson). S245: Production Sensitive; Development + Preview Encrypted (`readable-secret`, F-5). Vercel project aa-tripplanner retired 08/11/2026 (S272, AA-1038 Vercel retirement): the TripPlanner frontend runs on ECS (aa-tripplanner-dev-web; values from tripplanner/dev/web and the tripplanner/dev/* keys); deleted with the project. |
| `CATALOG_REVALIDATE_SECRET` | `vercel:aa-tripplanner` | tripplanner | — | retired | **deleted** | Deleted 08/11/2026 (S272, AA-1038: Vercel project aa-tripplanner removed; GitHub VERCEL_TOKEN removed). AA-987. Same value as the CIS secret; Production + Preview, Sensitive. Set with printf, not echo (both sides trim, but a newline elsewhere refuses every notice with 401). Unset = the route answers 503. Set (AA-987 verified live); flipped to keep at S250 close. Vercel project aa-tripplanner retired 08/11/2026 (S272, AA-1038 Vercel retirement): the TripPlanner frontend runs on ECS (aa-tripplanner-dev-web; values from tripplanner/dev/web and the tripplanner/dev/* keys); deleted with the project. |
| `SENTRY_DSN` | `vercel:aa-tripplanner` | tripplanner | — | retired | **deleted** | Deleted 08/11/2026 (S272, AA-1038: Vercel project aa-tripplanner removed; GitHub VERCEL_TOKEN removed). AA-871. DSN of Sentry project aa-tripplanner-web; server-only (never NEXT_PUBLIC_). Production + Preview. Flip to keep once set. Vercel project aa-tripplanner retired 08/11/2026 (S272, AA-1038 Vercel retirement): the TripPlanner frontend runs on ECS (aa-tripplanner-dev-web; values from tripplanner/dev/web and the tripplanner/dev/* keys); deleted with the project. |
| `COGNITO_BOOKING_STAFF_CLIENT_SECRET` | `vercel:aa-booking-admin` | booking | — | retired | **deleted** | AA-680. Sensitive, Production only; created 18/10/2026. Vercel project aa-booking-admin retired 07/11/2026 (S272, AA-911 Vercel retirement): the Booking admin runs on ECS (aa-booking-dev-admin, booking/dev/admin-web); deleted with the project. |
| `TP_SESSION_SECRET` | `vercel:aa-tripplanner` | tripplanner | — | retired | **deleted** | Deleted 08/11/2026 (S272, AA-1038: Vercel project aa-tripplanner removed; GitHub VERCEL_TOKEN removed). AA-908 (S250): set on Production + Preview by the orchestrator (value generated, never shown). Rotating it signs every traveller out. Vercel project aa-tripplanner retired 08/11/2026 (S272, AA-1038 Vercel retirement): the TripPlanner frontend runs on ECS (aa-tripplanner-dev-web; values from tripplanner/dev/web and the tripplanner/dev/* keys); deleted with the project. |
| `TP_COGNITO_BFF_KEY` | `vercel:aa-tripplanner` | tripplanner | — | retired | **deleted** | Deleted 08/11/2026 (S272, AA-1038: Vercel project aa-tripplanner removed; GitHub VERCEL_TOKEN removed). AA-908 (S250): copy of tripplanner/dev/cognito-bff-key; Production + Preview. Vercel project aa-tripplanner retired 08/11/2026 (S272, AA-1038 Vercel retirement): the TripPlanner frontend runs on ECS (aa-tripplanner-dev-web; values from tripplanner/dev/web and the tripplanner/dev/* keys); deleted with the project. |
| `TP_COGNITO_SIGNUP_PROOF_KEY` | `vercel:aa-tripplanner` | tripplanner | — | retired | **deleted** | Deleted 08/11/2026 (S272, AA-1038: Vercel project aa-tripplanner removed; GitHub VERCEL_TOKEN removed). AA-908 (S250): copy of tripplanner/dev/cognito-signup-proof-key; Production + Preview. Vercel project aa-tripplanner retired 08/11/2026 (S272, AA-1038 Vercel retirement): the TripPlanner frontend runs on ECS (aa-tripplanner-dev-web; values from tripplanner/dev/web and the tripplanner/dev/* keys); deleted with the project. |

### Lambda environment keys (acc2) (4)

| Name | Store | Owner app | Consumers (main) | Rotation | Status | Notes |
|---|---|---|---|---|---|---|
| `TRIPPLANNER_API_KEY` | `lambda-env:aa-tripplanner-dev-browse` | tripplanner | — | retired | **removed** | Removed by AA-878 I2 (Infra #207 + TP #99, 19/10): the Lambda reads the secret by name. Absent 19/10 and 20/10. |
| `TRIPPLANNER_API_KEY` | `lambda-env:aa-tripplanner-dev-assembly` | tripplanner | — | retired | **removed** | Removed by AA-878 I2 (Infra #207 + TP #99, 19/10). Absent 19/10 and 20/10. |
| `MAPBOX_GEOCODING_TOKEN_ARN` | `lambda-env:aa-tripplanner-dev-assembly` | tripplanner | — | retired | **removed** | ARN only, dead since AA-712 slice 6a. Removed by AA-878 I2 (19/10); the token was revoked at Mapbox 20/10. |
| `ADMIN_SECRET` | `lambda-env:aa-cis-dev-dfs-balance-check` | cis | — | retired | **removed** | Removed by AA-878 I1 (Infra #195, applied 19/10): the env now holds only API_BASE_URL. |

### Vendors and accounts (not machine-checked) (18)

| Credential | Store | Owner | Consumers | Rotation | Notes |
|---|---|---|---|---|---|
| AWS payer / billing console (TrueIDC) | `vendor:trueidc` | TBD-tech-lead | acc2 billing (TrueIDC is the AWS payer vendor) | on incident | Console access via TrueIDC; record who holds it. |
| Namecheap account (lumiguides.it.com) | `vendor:namecheap` | TBD-tech-lead | DNS / domain registration | on incident |  |
| Zoho account | `vendor:zoho` | TBD-tech-lead | mail / business tooling | on incident |  |
| Mapbox public token (NEXT_PUBLIC_MAPBOX_TOKEN) + account | `vendor:mapbox` | TBD-tech-lead | GitHub AA-TripPlanner-Web TP_MAPBOX_PUBLIC_TOKEN, build arg NEXT_PUBLIC_MAPBOX_TOKEN of the ECS image (URL-restricted, S239; the Vercel copy left with the project, AA-1038) | on incident | Old secret geocoding token revoked 20/10/2026 (S245, geocoding API now 401); the TripPlanner docs PR removed its last mention. |
| DataForSEO account | `vendor:dataforseo` | nghiep | aa-cis/dev/dataforseo | copy of `aa-cis/dev/dataforseo` | **Closed (S251, 25/10/2026):** the password exposed in old AA-CIS-Infra history (S247 finding) was rotated in the vendor dashboard and `aa-cis/dev/dataforseo` updated (LastChangedDate re-read S261). The old value in git history no longer works. Repos stay public (S261 decision). |
| OpenAI API key (account) | `vendor:openai` | TBD-tech-lead | aa-cis/dev/openai-key | copy of `aa-cis/dev/openai-key` |  |
| Typesafe / Jev API key (account) | `vendor:typesafe` | TBD-tech-lead | aa-cis/dev/typesafe | copy of `aa-cis/dev/typesafe` |  |
| Geoapify API key (account) | `vendor:geoapify` | TBD-tech-lead | aa-cis/dev/geoapify | copy of `aa-cis/dev/geoapify` |  |
| Sentry org dk-0ql (DSNs + auth token) | `vendor:sentry` | TBD-tech-lead | aa-cis/dev/sentry-dsn-api; booking/dev/sentry-dsn; crm/dev/sentry-dsn; tripplanner/dev/sentry-dsn; tripplanner/dev/web sentry_dsn (the Vercel SENTRY_AUTH_TOKEN and aa-tripplanner SENTRY_DSN left with their projects) | on incident |  |
| Google Cloud API key (gdrive-photo-reader) | `vendor:google` | TBD-tech-lead | aa-cis/dev/gdrive-photo-reader | copy of `aa-cis/dev/gdrive-photo-reader` | Leak closed in CIS PR #535; the tech lead decided no rotation. |
| GitHub personal access tokens (pqnghiep1354) | `vendor:github` | TBD-tech-lead | local gh / MCP OAuth token (`gho_`), the only token left | scheduled 90 d | The `gho_` rotation (20/10/2026) closes the S240 transcript exposure; its `admin:org` scope was dropped in S295. **Closed (S297, 28/11/2026):** the tech lead deleted the three unused fine-grained PATs (`aa-cis-infra-schema-dump`, `ACPCORE_READ_TOKEN`, `aa-cis-acpcore-read`). |
| GitHub App `aa-agent` | `vendor:github` | nghiep | agent sessions via `tools/github/as-app.sh` | copy of `aa-ecosys/github/aa-agent-app-key` | AA-901. App id 5421824, 5 selected repos; actions/contents/PR/workflows write, checks/statuses/issues read; no webhook, no org permissions. Key: `aa-ecosys/github/aa-agent-app-key`. |
| GitHub App `aa-ecosys-ci-bot` | `vendor:github` | nghiep | release-please (AA-891); Infra docs workflows | scheduled 365 d | AA-901. Created as `aa-ecosys-ci-bot` (`aa-ci-bot` was taken). App id 5421877, 5 selected repos; contents/issues/PR write, Actions / Secrets / Environments read. Key: `AA_CI_BOT_PRIVATE_KEY`, one copy per repo in the environment `ci-bot`. Rotated 28/11/2026 (AA-1183 part 2): new key in all six repos, old copies deleted. **Open:** the old App private key is still listed in the App settings; the tech lead deletes it. |
| Vercel account tokens | `vendor:vercel` | TBD-tech-lead | — (every GitHub VERCEL_TOKEN copy is gone, S296 listing 27/11/2026) | retired | **deleted** (S297, 28/11/2026): the tech lead revoked the Vercel account tokens; no ecosystem Vercel project is left after the TripPlanner retirement (AA-1038, 08/11/2026; the staff admins left with AA-911 on 07/11). |
| root users of acc1, acc2, acc3 and acc4 (password and MFA) | `vendor:aws-root` | nghiep | break-glass only | on incident | Check MFA on each root user yearly and when an owner or root e-mail changes. |
| GitHub break-glass account | `vendor:github` | nghiep | break-glass only | on incident | Must stay signed out of the agent machine and be checked yearly (S295 SA-09). |
| EuroDNS account (adventure.asia) | `vendor:eurodns` | nghiep | company domain registration | on incident | Holder and MFA not recorded yet. |
| Anthropic console (API key owner) | `vendor:anthropic` | nghiep | aa-llm/dev/anthropic-direct | on incident | The business owner holds the console; a vendor-side spend limit is required (SA-50). |

### Keys, certificates, domains and local credentials (not machine-checked) (31)

Read by the weekly rotation check (AA-1183 part 2), not by the drift check: Cognito client secret dates, KMS rotation status, ACM expiry and renewal, IAM key age, domain expiry (RDAP), and credentials that live only on the agent machine.

| Name | Store | Owner app | Consumers | Rotation | Status | Notes |
|---|---|---|---|---|---|---|
| `aa-m2m-dev-crm` | `cognito:aa-m2m-dev` | identity | aa-crm/dev/m2m-booking-client (stored copy) | scheduled 180 d | **keep** | Client secret of the CRM M2M client (scope includes erasure). In Terraform state (SA-05): rotate after the state lock-down. |
| `aa-partner-dev-partner-web` | `cognito:aa-partner-dev` | identity | crm/dev/web (BFF) | scheduled 365 d | **keep** | Client secret of the partner web OAuth client. In Terraform state (SA-05). |
| `aa-workforce-dev-cis-admin` | `cognito:aa-workforce-dev` | identity | aa-cis/dev/admin-web | scheduled 365 d | **keep** | Client secret of the WORKFORCE cis-admin client. |
| `aa-workforce-dev-booking-staff` | `cognito:aa-workforce-dev` | identity | booking/dev/admin-web | scheduled 365 d | **keep** | Client secret of the WORKFORCE booking-staff client. |
| `aa-workforce-dev-breakglass` | `cognito:aa-workforce-dev` | identity | aa-cis/dev/admin-web | scheduled 365 d | **keep** | Client secret of the WORKFORCE breakglass client. |
| `aa-workforce-dev-crm-staff` | `cognito:aa-workforce-dev` | identity | crm/dev/web | scheduled 365 d | **keep** | Client secret of the WORKFORCE crm-staff client. |
| `aa-workforce-dev-academy-web` | `cognito:aa-workforce-dev` | identity | crm/dev/web | scheduled 365 d | **keep** | Client secret of the WORKFORCE academy-web client. |
| `alias/crm-dev/data` | `kms:acc2` | partner | CRM per-tenant data keys | auto (AWS) | **keep** | Customer-managed symmetric key: CRM per-tenant data keys. AWS rotates it every 365 days. |
| `alias/crm-dev/ingest` | `kms:acc2` | partner | CRM raw inbound mail and audit export | auto (AWS) | **keep** | Customer-managed symmetric key: CRM raw inbound mail and audit export. AWS rotates it every 365 days. |
| `alias/aa-cis-dev-cloudtrail` | `kms:acc2` | infra | CloudTrail log files | auto (AWS) | **keep** | Customer-managed symmetric key: CloudTrail log files. AWS rotates it every 365 days. |
| `alias/aa-booking-dev-supplier-bank` | `kms:acc2` | booking | Booking supplier bank account data keys | auto (AWS) | **keep** | Customer-managed symmetric key: Booking supplier bank account data keys. AWS rotates it every 365 days. |
| `alias/crm-dev/seal` | `kms:acc2` | partner | CRM PDF seal (PAdES) on signed agreements | scheduled 730 d | **keep** | Asymmetric RSA 3072 signing key: AWS cannot rotate it. Keep the old key enabled to verify old PDFs. |
| `api-cis-aa365.lumiguides.it.com` | `acm:us-west-1` | infra | ALB listener + API Gateway custom domain | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. ALB listener + API Gateway custom domain; no public DNS name. Never delete (breaks the ALB listener). |
| `api-cis.lumiguides.it.com` | `acm:us-west-1` | infra | CIS API custom domain. | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. CIS API custom domain. |
| `api-booking.lumiguides.it.com` | `acm:us-west-1` | infra | Booking API custom domain. | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Booking API custom domain. |
| `*.lumiguides.it.com` | `acm:us-west-1` | infra | Wildcard, us-west-1 (ALB). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Wildcard, us-west-1 (ALB). |
| `auth.lumiguides.it.com` | `acm:us-east-1` | infra | Cognito custom domain (CloudFront). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Cognito custom domain (CloudFront). |
| `img.lumiguides.it.com` | `acm:us-east-1` | infra | Image CDN (CloudFront). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Image CDN (CloudFront). |
| `partner-dev.lumiguides.it.com` | `acm:us-east-1` | infra | Partner web (CloudFront). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Partner web (CloudFront). |
| `go-dev.lumiguides.it.com` | `acm:us-east-1` | infra | TripPlanner web (CloudFront). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. TripPlanner web (CloudFront). |
| `partner-auth.lumiguides.it.com` | `acm:us-east-1` | infra | Partner pool custom domain (CloudFront). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Partner pool custom domain (CloudFront). |
| `*.lumiguides.it.com` | `acm:us-east-1` | infra | Wildcard, us-east-1 (CloudFront). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Wildcard, us-east-1 (CloudFront). |
| `partners.lumiguides.it.com` | `acm:us-east-1` | website | Commercial site CloudFront distribution (AA-Website). | auto (AWS) | **keep** | TLS certificate, DNS-validated, AWS renews it about 45 days before expiry. Commercial site (AA-CIS-Infra accounts/aa365/website_edge.tf, S298); missing from the register until the S313 certificate read (OC-107). |
| `server certificate rds-ca-rsa2048-g1` | `rds:aa-cis-dev-db` | infra | clients with sslmode=require | auto (AWS) | **keep** | RDS server CA; the instance certificate expires 2027-07-07. |
| `human CLI access key (source of the admin profile)` | `iam:acc2` | infra | the tech lead's MFA admin CLI profile | scheduled 90 d | **keep** | Static key of the human CLI user; replaced by Identity Center once acc2 joins the company organization. |
| `legacy static key (acc1-legacy-default)` | `iam:acc1` | infra | — | retired | **deleted** | Inactive since AA-998 (28/10/2026); deleted in IAM by the tech lead 28/11/2026 (S297). Hand step left: the tech lead removes the local profile entry. |
| `lumiguides.it.com` | `domain:namecheap` | ecosystem | every Dev hostname and the ten ACM certificates | auto | **keep** | Auto-renew on at the registrar. |
| `adventure.asia` | `domain:eurodns` | ecosystem | company domain | auto | **keep** | Company domain; holder not recorded yet. |
| `trip-domain-test.click` | `domain:route53` | tripplanner | test domain | auto | **keep** | Route 53 auto-renew is OFF: keep-or-drop decision pending (S295 N-3). The expiry warning applies. |
| `GitHub PAT of the MCP plugin` | `local:agent-machine` | ecosystem | GitHub MCP plugin of the agent session | scheduled 90 d | **keep** | Stored in a shell profile file readable by other users (S295): fine-grained PAT with a hard expiry, file mode 600. |
| `GitHub read-only token of the agent shell (GH_TOKEN)` | `local:agent-machine` | ecosystem | gh CLI reads of the agent session | scheduled 90 d | **keep** | Reads only; pushes, pull requests and merges use the GitHub App aa-agent. Kept outside the repos. |
| `Notion MCP integration token` | `local:agent-machine` | ecosystem | Notion MCP of the agent session | scheduled 365 d | **keep** | Plaintext in a local config file (S295); file mode 600. |
| `key files outside the repos (secret_manager folder)` | `local:agent-machine` | ecosystem | hand steps only, asked before each use | on incident | **open-item** | No long-lived plaintext copies: remove them at the key ceremony. |
