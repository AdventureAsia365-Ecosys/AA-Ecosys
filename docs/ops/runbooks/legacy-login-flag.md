---
id: OPS-06-legacy-login
title: Switch off the legacy staff password login (AA-816 cutover)
description: Readiness checks, the flag change and the rollback for turning off the CIS username/password staff login once every active staff row signs in through Cognito.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-cis-dev-admin, aa-cis-api]
last_reviewed: 2026-11-07
review_every_days: 90
last_tested: 2026-10-23
tested_where: dev-acc2
tested_evidence: docs/audits/2026-10-19-S244-aa816-cutover/cutover-report.md (S1, S244); Linear AA-816 S247 comment + S248 live check (S2)
related: [OPS-06, OPS-10, SEC-02-rotation, docs/adr/0006a-identity-phase1-amendments.md, AA-816, AA-680]
---

# Switch off the legacy staff password login (AA-816 cutover)

> [!NOTE]
> **Both stages are done.** S1 (2026-10-19, S244): Vercel `aa-cis-frontend` Production held `false`. S2
> (2026-10-22, S247, CIS #922): the **code default is now off** in the API and the BFF, so every host refuses
> password sessions (ADR 0006a A12). Since the AA-911 Vercel retirement (2026-11-07, S272) the BFF runs on ECS
> (`aa-cis-dev-admin`), whose task definition does not set the flag, and the Vercel project and its Preview host are
> gone (ADR 0006a A13). Live check 2026-10-23 (S248): api task definition without the variable, `POST /api/auth/login` → 404,
> an HS256-shaped token on `/auth/verify-admin` → 401 "Password sessions are switched off; sign in again".
> This page is now the **rollback** reference; steps 1-3 below are the history of S1.

The flag is the legacy admin login flag, `LEGACY_ADMIN_LOGIN_ENABLED`. Its name contains underscores, so the tech
lead edits it by hand (Terraform in VSCode). Agents do not write commands that set it.

## What the flag does (ADR 0006a A6)

- Values (since S2, ADR 0006a A12): **off by default**. Only `1`, `true`, `yes` or `on` (case and spaces ignored)
  turn it on; unset, empty or a typo keeps the legacy login off. The API and the BFF parse it the same way. Before
  S2 the rule was the reverse (on unless explicitly off).
- It gates the CIS UI password form, the BFF route `/api/auth/login` (404 when off) and the HS256 path of
  `/auth/verify-admin`.
- It does **not** gate `/auth/admin-login`, which is still in the CIS API. Booking no longer signs in through CIS:
  `/auth/booking-token` is removed (404) since AA-911 (06/11/2026, ADR 0006a A13), and the Booking code that accepted
  its token was deleted on 29/12/2026 (AA-1054).
- It is read in two places: the BFF (the `aa-cis-dev-admin` ECS task definition, AA-CIS-Infra
  `modules/environment/staff_web.tf`; not set, so off) and the API (the api task definition; not set, so off).
- History: S1 turned off only the Production BFF on Vercel (the tech lead's call N5); S2 flipped the code default once
  Preview had a Cognito sign-in (ADR 0006a A11); the Vercel copy of the flag went with the project (S272).

## Preconditions (readiness)

- Every active `shared.admin_users` row that a person uses has an email and its own `cognito_sub`. Check on the
  admin **Staff** page (cutover readiness block) or `GET /admin/platform/staff-directory/health`.
- Accounts without a person (`e2e-claude-code*`) have a decision: disabled, or kept with Preview-only use (AA-878 D4).
- The break-glass path through managed login (`/api/auth/signin/cognito-breakglass`) was tested
  ([break-glass](break-glass.md)), so there is a way in if Cognito sign-in breaks.
- The business owner and every other staff member signed in once with the email code. S243/S244 (decision N-A): a
  row with no password, an email and a CONFIRMED Cognito user (the business owner's row) counts as ready, because the flag cannot lock it out; it
  links itself on the first email-code sign-in.
- Cost: 0 USD.

## Steps

1. Snapshot readiness (read-only). Staff page, or a CIS [ECS exec](ecs-exec-s3-mediated.md) script:
   `SELECT username, is_active, email IS NOT NULL AS has_email, cognito_sub IS NOT NULL AS linked FROM shared.admin_users ORDER BY username`.
   Expected: every active human row `has_email` and `linked`.
   Verify: save the output under `docs/audits/<date>-S<nnn>-aa816-cutover/`.
   Rollback: none - read-only.

2. (History, S1 on Vercel.) The tech lead set the flag to `false` on Vercel `aa-cis-frontend`, **Production** target
   only, then redeployed production. Since the Vercel retirement the BFF flag lives in the `aa-cis-dev-admin` task
   definition (AA-CIS-Infra), and a change reaches the task on the next `Deploy Admin Dev` run. # WRITE
   Expected: a new production deployment `READY`.
   Rollback: step 5.

3. Verify the cutover.

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" -X POST https://aa-cis.lumiguides.it.com/api/auth/login
   ```

   Expected: `404` (the BFF route is off). The login page shows only "Sign in with company email".
   Verify: one staff member signs in with the email code and opens an admin page; the API log shows
   `staff_bearer_verified`.

4. Watch for one working day: no staff member locked out, `aa-identity-dev-workforce-pre-token-errors` stays OK.
   Two login paths coexist on the API for the legacy window (30 days after cutover, ADR 0006a).

5. Rollback (any time): the tech lead deletes the Production value or sets it to `true`, then redeploys production.
   Expected: the password form is back and `/api/auth/login` no longer answers 404.
   **Since S2 this alone is not enough** (unset = off, and the API refuses HS256): see Roll back below.

6. The principal-aware admin-secret check, the Preview credential and the admin-secret rotation (AA-816 C9 + I6,
   [secret rotation](secret-rotation.md)) did not wait for AA-680 (decision N-C): done on 2026-10-19 right after S1.
7. S2 (2026-10-22, S247): CIS #922 flipped the default to off in `api/core/staff_identity.py` and
   `frontend/lib/staffSession.ts`, after the Preview Cognito sign-in (CIS #911) and the smoke split (CIS #912) were
   live. No Terraform change: the api task definition never set the variable. Then the tech lead disabled the legacy
   account `e2e-claude-code` on the Staff page.
   Verify (any time, read-only):

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" -X POST https://aa-cis.lumiguides.it.com/api/auth/login
   curl -s -X POST https://api-cis.lumiguides.it.com/auth/verify-admin -H 'content-type: application/json' -d '{"token":"a.b.c"}'
   ```

   Expected: `404`, then `{"detail":"Password sessions are switched off; sign in again"}`. The CIS Cognito E2E
   (`e2e-cognito.yml`, dispatch from `main`) stays green.

## Verify the result

- Production host `aa-cis.lumiguides.it.com` (ECS `aa-cis-dev-admin`): password route 404, Cognito sign-in works.
  There is no Preview host since the AA-911 Vercel retirement (S272), so there is no second host to check.
- Pull-request builds run no staff sign-in: CIS `Visual (next start)` covers the public pages and the kit gallery only.
- AA-Booking: unaffected. Its staff sign in with Cognito WORKFORCE only; the CIS password path to Booking is gone (AA-911,
  AA-1054).

## Roll back or abort

- Since S2, unset means off, so removing a value no longer brings the password form back. Two ways:
  - **Revert** CIS #922 (`30b64228`) through a PR, then run `Deploy Dev` (api + worker) and `Deploy Admin Dev`
    (the BFF on ECS `aa-cis-dev-admin`). Simplest; restores the old default everywhere.
  - **Flag on:** set the variable to `true` on the api task definition **and** on the `aa-cis-dev-admin` task
    definition (AA-CIS-Infra; the admin one is in `modules/environment/staff_web.tf`). The name has underscores, so
    the tech lead edits both by hand in VSCode. Then Terraform Apply, then `Deploy Dev` and `Deploy Admin Dev` (each
    deploy copies the latest task definition revision and swaps only the image, so the new value reaches the
    tasks). Both sides are needed: a BFF form whose sessions the API refuses bounces at the first verify.
  - Either way, a legacy account must be active to use the form: `e2e-claude-code*` are disabled (Staff page).
- Step 5 above describes the pre-S2 rollback of S1 (on Vercel, now gone) and no longer works.

## Escalation

- Staff locked out of the admin: SEV2; use [break-glass](break-glass.md) first (Cognito sign-in is the only path
  since S2), then "Roll back or abort" above if a password login is truly needed.

## Tested log

| Date | Where | By | Evidence | Result |
|---|---|---|---|---|
| 2026-10-19 | dev-acc2, step 1 only (S243 main session) | Claude Code | `docs/audits/2026-10-19-S243-platform-lanes/aa816-readiness-snapshot.json`: tech lead linked; break-glass and business owner not linked yet; two e2e accounts without email | not ready |
| 2026-10-19 | dev-acc2, steps 1-3 on Production (S244 main session) | Claude Code + tech lead | `docs/audits/2026-10-19-S244-aa816-cutover/cutover-report.md`: readiness snapshot (7 active rows; no email: the three `e2e-claude-code*` rows; no `cognito_sub` before the break-glass link: `admin`, the three e2e rows and the business owner's row — the latter ready per N-A, `admin` linked by the break-glass test), Production flag `false` + redeploy, `POST /api/auth/login` 404, login page email-only, Cognito E2E 7/7 | pass (S1 done; rollback step 5 not run) |
| 2026-10-22 | dev-acc2, S2 (S247 main session) | Claude Code + tech lead | Linear AA-816 S247 comment: HS256 on `/auth/verify-admin` 200 → 401 after CIS #922; `/auth/booking-token` unchanged; BFF `/api/auth/login` 404; Cognito E2E green (run 39720383620); `e2e-claude-code` disabled | pass |
| 2026-10-23 | dev-acc2, step 7 verify, read-only (S248 lane) | Claude Code | api task definition `aa-cis-dev-api:775`, image `dev-5a54bd26…`, no `LEGACY_*` env; `POST /api/auth/login` 404; HS256-shaped token → 401 "Password sessions are switched off" | pass |
