# AA-1004 S305 lane l4-sso-profile: root tools default to the Identity Center profile

The tech lead works through Identity Center (company organization, permission set AA-Admin on acc2) and asked that
every acc2 tool use the CLI profile `aa365-sso` instead of the MFA IAM-user profile `aa365-admin` (rule S305,
05/12/2026), so the tools stop asking for an MFA code. The Infra side (the two ops keys accept the Identity Center
admin role) ships first in AA-CIS-Infra.

## Decisions

- **One override variable: `AA_AWS_PROFILE`.** Order everywhere: tool-specific variable (`ECSX_PROFILE`,
  `AWS_PROFILE_LINEAR`, kept so existing habits keep working) > `AA_AWS_PROFILE` > `aa365-sso`. The GitHub App helper
  reads `key_profile` from `apps.env` (now `aa365-sso`) and lets `AA_AWS_PROFILE` override it.
- **SSO vs MFA detection from the CLI config.** `ship_common.sso_session_of()` reads the profile section of
  `AWS_CONFIG_FILE` (default `~/.aws/config`): `sso_session` → that session, `sso_start_url` → legacy SSO, anything
  else → MFA. A profile missing from the config counts as SSO when its name ends in `-sso` (CI and tests have no
  config). The shell helper asks `aws configure get sso_session` only on failure, for the hint.
- **Expiry of an SSO session.** `aws configure export-credentials` still proves the session is live and gives the
  credentials' Expiration, but for SSO those are 1 h credentials the CLI renews from the sign-in. Warning on them would
  fire every hour, so for an SSO profile the tools read the `expiresAt` field of the CLI sign-in cache
  (`~/.aws/sso/cache/<sha1 of the session name>.json`) and return the later of that and the credentials' expiry.
  Nothing else in the file is read into output. No cache file → the credentials' expiry (old behaviour).
- **Messages name the kind** (`SSO aa365-sso: ...` / `MFA aa365-admin: ...`) and the right renew command
  (`aws sso login --sso-session aa-mgmt-sso --no-browser` or `aws sts get-caller-identity --profile <p>`). The
  function names stay (`warn_mfa`, `sts_expiry_line`): callers import them and CodeQL reads credential-like names as
  secret sources (AA-1111).
- **linear_api.py keeps its own three-line resolver** (it is stdlib-only and lives outside `tools/github`); a test
  loads it and checks the same order as `ship_common.aws_profile()`.

## Changed

- `tools/github/ship_common.py`: `aws_profile()`, `sso_session_of()`, `is_sso_profile()`, `renew_hint()`,
  SSO-aware `sts_expiry()`, `warn_mfa()`, `sts_expiry_line()`; the `mfa` CLI entry defaults to `aws_profile()`.
- `tools/github/ship_deploy.py` (`exec_profile()`, refusal hint), `tools/github/apps.env`, the App helper script,
  `tools/ecs/ecsx.sh` + `ecsx_local.py`, `tools/linear/linear_api.py`.
- Tests: `tools/github/test_aws_profile.py` (new), `test_ship_merge.MfaTest` made hermetic (temp config, empty
  sign-in cache).
- Docs: `tools/github/README.md`, `tools/linear/README.md`, `docs/security/github-apps.md`,
  `docs/ops/runbooks/ecs-exec-s3-mediated.md` (profile in every command).

## Tradeoffs

- Reading the SSO cache file touches a file that also holds the sign-in token. Only `expiresAt` is taken; the
  alternative (warn on the 1 h credentials) would train the tech lead to ignore the warning.
- Other root tools still default to `aa365-admin` (LLM key plug-in, spend report, rollback, red-team pair, UAT
  sign-in helpers): outside this lane's list; listed as follow-ups so one later pass moves them to `aws_profile()`
  semantics.

## Should know

- **Merge after the Infra PR is applied.** Until `aws_secretsmanager_secret_policy.ops` lists the Identity Center role,
  `aa365-sso` gets AccessDenied on the App key and the Linear key; set `AA_AWS_PROFILE=aa365-admin` to fall back.
- `.claude/CLAUDE.md`, the steering file and `skill/` still say `aa365-admin`: the orchestrator updates them.
