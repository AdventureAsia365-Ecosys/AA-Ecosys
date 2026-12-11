---
id: OPS-08-s311-drl-04-break-glass
title: "DRL-04 break-glass admin drill (S311)"
description: "Evidence of the DRL-04 drill on 11/12/2026: the break-glass IAM-user path with MFA, role assumed, read-only checks, session ended."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-11
---

# DRL-04 Use the break-glass admin — 11/12/2026 (S311)

Drill: [DRL-04](../../ops/drills/core-runbook-drills.md#drl-04-use-the-break-glass-admin). Run by the agent
(Claude Code, orchestrator) with the tech lead's MFA for the IAM-user profile `aa365-admin` (code sent at 07:3x +07).
Infra checkout `main` b8c1480b. Times are UTC.

| Step | When | Result |
|---|---|---|
| 1 Account, pool, user disabled at rest | 00:38 | acc2; pool found; `Enabled` = `false` |
| 2 `breakglass-verify` (enable, password + TOTP sign-in, revoke, global sign-out, disable) | 00:39 | claims: groups `booking-admin`, `cis-admin`; `amr` mfa/otp/pwd; token 900 s; refresh token revoked; user DISABLED; `breakglass-verify: OK` |
| 2 alarm `aa-identity-dev-breakglass-token-issued` | 00:40 | `ALARM` (as designed); secret-read alert e-mail sent |
| 3 `breakglass-init` then `breakglass-verify` | 00:39-00:41 | password and TOTP seed rotated; `breakglass-verify: OK`; `Enabled` = `false` |
| 4 Tech lead loads the new seed into the authenticator | 01:05 | CloudTrail `GetSecretValue` on `aa-identity/dev/breakglass` by the IAM user `nghiep-admin` through the console, after the rotation (00:39:53); tech lead confirmed done |
| 5 Alarm back to `OK` | 00:47 | `OK` |

**Result: pass** (steps 1 to 3 as expected, alarm back to `OK`). The optional managed-login sign-in of step 4 was not
run. Use recorded per ADR 0006 decision 11: who = the agent with the tech lead, when = 11/12/2026 00:38-00:47 UTC,
why = scheduled drill DRL-04 (AA-1272), closed = 00:41 (user disabled, credentials rotated).
