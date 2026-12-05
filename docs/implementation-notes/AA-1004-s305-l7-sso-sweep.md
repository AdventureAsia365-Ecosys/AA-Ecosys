# AA-1004 S305 lane l7-sso-sweep: the rest of the root repo moves to the Identity Center profile

Follows lane l4 (`AA-1004-s305-sso-profile.md`, same branch: GitHub App, Linear, ECS exec and ship tools). An audit
listed every remaining root place that defaulted to, or told people to use, the MFA IAM-user profile `aa365-admin`.
This lane moves them to `aa365-sso` (Identity Center, permission set AA-Admin) and keeps `aa365-admin` only where it is
the break-glass path by design.

## Decisions

- **Same order everywhere:** tool-specific variable (kept: `ROLLBACK_PROFILE`, `UAT_AWS_PROFILE`, `AWS_PROFILE_NAME`)
  > `AA_AWS_PROFILE` > `aa365-sso`, as in `ship_common.aws_profile()`.
- **UAT tools share one helper** (`tools/uat/lib/aws-profile.cjs`): profile order and the renew hint per profile kind
  (sso_session / sso_start_url / other, read from the CLI config only; a profile missing from the config counts as SSO
  when its name ends in `-sso`), the same rules as `ship_common.sso_session_of()` / `renew_hint()`.
- **Shell tools** (`ecs_rollback.sh`, `anthropic_key_plug_in.sh`) change only the default; the key plug-in asks
  `aws configure get sso_session` on failure for its hint, like the Infra gate script.
- **Red-team pair** hands its profile to the ECS exec helper (`ECSX_PROFILE`) so both halves run as one identity.
- **Allow-list:** the aa365-sso identity check and `aws sso login --sso-session aa-mgmt-sso --no-browser` added,
  the aa365-admin rule kept (fallback). Both pass `settings_allowlist.check_rule`.
- **Stop hook:** the Identity Center renew wording counts as an approval/wait context (APPROVAL_ASK) and as a
  blocked marker (BLOCKED), like MFA: `aws sso login`, `--sso-session`, `phiên SSO`, and an upper-case `SSO` followed
  by login / sign-in / session / token / hết hạn / expired; APPROVAL_ASK also takes an Identity Center sign-in phrase.
  Never a bare `SSO` (S305 review): with the case-insensitive flag `\bSSO\b` matched the profile name `aa365-sso`
  (the `-` is a word boundary), so a closing offer naming the profile passed and every checklist item naming it
  counted as blocked, which quietly turned the "finish before closing" guard off. The bare word is upper case only
  and never after `-` or a word character; negative fixtures pin it.
- **ENV-1** prints the `aa365-sso` export pattern (agents copy it verbatim).
- **Docs:** live runbooks, guides and the security baseline name `aa365-sso`; `break-glass.md` and `key-ceremony.md`
  keep `aa365-admin` with a one-line reason (the break-glass secret admits only the MFA admin role). ADRs, the
  engineering handbook's decision tables, sessions, audits, the Linear export and the archive are records and stay.
  `.claude/CLAUDE.md`, the steering file and the skills (`aa-session`, `aa-ship`, `aa-ui-verify`, `aa-cis-schema`,
  `ai-nghiep/references/aws.md`, two lessons) say `aa365-sso` daily, `aa365-admin` = MFA fallback / break-glass.

## Changed

- Tools: `tools/ops/ecs_rollback.sh`, `tools/uat/{lib/aws-profile.cjs (new), lib/mailbox.cjs, lib/crm-signin.cjs,
  lib/signin.cjs, tp-lead-proof.cjs, accept-owner-invite.cjs, dryrun.cjs}`, `tools/llm/anthropic_key_plug_in.sh`,
  `tools/llm/spend_by_stage.py`, `tools/security/aa1186_redteam_pair.py`.
- Hooks: `.claude/settings.json`, `stop_open_work.py`, `aa_shell_guard.py` (FIX text only).
- Tests: `tools/ops/test_ecs_rollback.py` (hermetic env, order test), `tools/uat/tests/aws-profile.test.cjs` (new),
  `tools/llm/test_spend_tools.py`, `tools/security/test_aa1186_redteam_pair.py`, hook tests (allow-list, stop hook
  SSO fixtures + blocked marker, ENV-1 text, ECS-1 refused with aa365-sso).
- Docs: see Decisions.

## Tradeoffs

- The UAT helper reads the CLI config file to tell SSO from MFA; no credential or cache file is read. The alternative
  (`aws configure get` per call) spawns a process for a hint only.
- `.vi.md` siblings got the same flag change; their prose was edited only where the English page changed prose.

## Should know

- **Apply gate (S305 review, blocking):** the Infra PR of this lane is applied only after the company Identity Center
  requires MFA at every sign-in (management account, IAM Identity Center → Settings → Authentication → MFA "Every time
  they sign in"; unregistered users must register at sign-in) and a CloudTrail sign-in event of the tech lead after
  the change shows the MFA challenge. IAM cannot check MFA on an Identity Center session, so before that a
  password-only sign-in would read the administrator sign-in codes and the ops keys. Detail: Infra
  `docs/implementation-notes/AA-1004-s305-l7-sso-sweep.md`, "Apply gate". `.claude/CLAUDE.md` and the onboarding page
  say the same.
- **Merge after the Infra PR of this lane is applied.** Until then `aa365-sso` is denied on the e2e mailbox (UAT and
  e2e sign-in), the ops keys and the agent session role; set `AA_AWS_PROFILE=aa365-admin` to fall back.
- `~/.aws/config`: `aa365-agent` may switch to `source_profile = aa365-sso` after the Infra apply (Infra
  `docs/agent-session-role.md`); the user-level `~/.claude/CLAUDE.md` is outside the repo (tech lead edits it).
- No test needed for the docs-only files; the tool changes carry tests.
