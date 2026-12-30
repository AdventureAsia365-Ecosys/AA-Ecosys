# ADR 0006 — Amendment A: identity Phase 1 as shipped (CIS staff on Cognito WORKFORCE)

- **Status:** Accepted (18/10/2026, S242). Records what Phase 1 (CIS staff login + staff directory) shipped on Dev
  and where it departs from the ADR 0006 text. Separate file referenced from `docs/adr/0006-ecosystem-identity.md`.
- **Amends:** ADR 0006 decision 3 (Booking role storage, who may write the directory, directory operations, IAM),
  decision 7 (what "reset" means), decision 10 (custom domain timing, DNS), decision 11 (break-glass address,
  secret shape, guards), decision 12 (branding now in Terraform), the Phase 1 row of the Migration plan (legacy
  flag scope) and the "Remaining open risks" list (the `AdminCreateUser` line). A10 (19/10/2026, S243) adds a
  temporary exception to the `@adventure.asia`-only staff rule for the E2E test account; A10a (24/10/2026, S250)
  adds a second E2E address for the Booking staff admin. A10b (26/10/2026, S252) adds a third, Dev-only E2E address for
  the CIS admin, read-only except the content-quality sentence-apply routes; A10b-1 adds the Content studio invitation
  routes and A10b-2 (05/11/2026, S268) a read-only view-as session, both on synthetic tenants only. A10c (01/11/2026,
  S262) adds a fourth, Dev-only E2E address for the AA-Partner staff console (crm-ops + crm-support, synthetic agencies only).
  A10d (05/11/2026, S270) adds a fifth, Dev-only E2E address for a CIS customer_success member, read-only with no write
  allow-list, synthetic tenants only in its book. A10b-3 (12/11/2026, S278) lets the A10b admin release a held piece of
  a synthetic tenant, A10b-4 (12/11/2026, S278) lets it attach or cancel the TripPlanner add-on of a synthetic tenant,
  A10b-5 (13/11/2026, S279) lets it run the DRY RUN drill of the tenant offboarding erasure saga on a synthetic tenant
  (never approve), and A10e (12/11/2026, S278) adds three Dev-only write-capable AA-Booking E2E addresses (supplier
  ops; a finance maker / checker pair), each held to its own writes on synthetic agencies; A10e-1 (12/11/2026, S278)
  lets its staff address cancel a synthetic departure (crm-13); A10e-2 (14/11/2026, S279) adds a pricing maker / checker
  pair (the A10d address with the "Pricing team" preset, and a Dev-only Booking contracting address) for the AA-1091
  live check with synthetic prices on synthetic trip plans; A10e-3 (proposed 14/11/2026, S280, pending the tech lead)
  would let that pair load the synthetic supplier, hotels, services and rates the check prices from (the checker
  publishes the contract); A10e-4 (24/11/2026, S289) lets the maker import the activity catalogue of that synthetic
  supplier for the add-on live check (marked titles only; the A10h owner publishes the offers); A10e-5 (24/11/2026, S289)
  lets the maker link its synthetic hotel to a second synthetic supplier and enter a desk booking of that hotel's rooms
  on a synthetic agency, for the hotel-contract live check; A10e-6 (24/11/2026, S290) lets the pricing checker decide
  the E2E owner's group-size band changes and lets the pair enter and approve supplier bills of the synthetic supplier
  on a synthetic agency's trip case, for the band-change and payout live checks; A10e-7 (05/12/2026, S305) lets the
  staff identity and the maker record a supplier's answer to a booking request of the maker's synthetic supplier on a
  synthetic agency, for the full B2B pipeline E2E (supplier answer to final quote); A10e-8 (06/12/2026, S306) lets the
  staff identity withdraw such a request, the rehearsal cleanup's fallback; A10e-9 (07/12/2026, S307) lets the maker
  Quick add a marked DMC and save the one-tour package price of its synthetic DMC on a synthetic trip plan, for the
  package price live check; A10e-10 (12/12/2026, S312) lets the pricing pair use the price-version review sheet (the
  checker's batch approve, the maker's submit of one import file) on the maker's versions of synthetic plans;
  A10e-11 (19/12/2026, S316) lets the pricing maker make a draft price version of a synthetic plan and repeat its own
  version of one for next year, for the two-year price version live check; A10e-12 (21/12/2026, S318) lets the
  pricing maker set a SYNTHETIC tour's DMC and hotel choices and a synthetic agency's overrides for one, for the
  several-DMCs and hotels-like-DMCs live checks; A10e-13 (22/12/2026, S319) lets it set simulated prices on the trip
  plans of the pilot rehearsal set an administrator chooses, until the pilot data date; A10e-14 (24/12/2026, S321)
  lets the pricing checker approve a synthetic bill the E2E owner entered, the finance maker pay such a bill and the
  finance checker close a synthetic agency's trip case, for the case close live check. A11 and A12 (22/10/2026,
  S247, recorded S248) add the Preview staff sign-in and switch the legacy flag off by default (cutover S2). A13
  (06/11/2026, S271) retires the CIS -> Booking bridge once the staff frontends run on ECS (ADR 0019 d23). A14
  (20/11/2026, S286) adds custom staff roles as data and the CIS contract view Booking reads a person's Booking role
  from (amends decision 3 and A1); A10f and A10g (same day) add two Dev-only E2E addresses for it (a CIS
  `content_lead` and the custom-role maker). A10i (18/12/2026, S315) adds a Dev-only Content Team address (built-in
  `content`) that saves and sends a synthetic tour's draft for approval, never publishes (AA-1429 live proof). A10h-2
  (23/12/2026, S320) lets the Dev-only E2E owner (A10h) also hold `crm-platform-admin`, so the agent can rehearse the
  pilot agency onboarding runbook on a synthetic agency (AA-1467). A16 (28/12/2026, S326) lets the business
  owner add staff with ordinary roles, lock or unlock ordinary staff and lock an administrator who is not a platform owner
  (amends decision 3 and A1). A10j (28/12/2026, S326) adds a Dev-only E2E business owner address that exercises that
  right on synthetic staff and E2E accounts only, without the business-owner marker.
- **Implements:** ADR 0006 Phase 1 for CIS. Booking (Phase 2) was unchanged and still pending on 18/10/2026.
- **Update 2026-10-28:** Booking Phase 2 has shipped in part: Booking verifies WORKFORCE tokens of the
  `booking-staff` and `breakglass` clients and takes roles from the `booking-*` groups; the CIS bridge stays until
  AA-911 P6b (A12). The A8 alarm is built (AA-CIS-Infra `identity_alerts.tf`, section 4). The staff invitation
  email is built (`staff_invite_email` job). The daily reconcile is scheduled by the ops-probe Lambda
  (`/admin/job-runner/staff-reconcile/schedule`).
- **Plan and evidence:** `docs/audits/2026-10-18-S242-cognito-phase1/plan.md` (judged plan, stages A/B/S/D),
  `docs/audits/2026-10-18-S242-cognito-phase1/aa854-evidence.md` (Phase 0 done-when evidence).
  Implementation notes: AA-CIS-App `docs/implementation-notes/AA-816*.md`; AA-CIS-Infra
  `docs/implementation-notes/AA-854.md`, `AA-816.md`, `AA-816-staff-auth-domain.md`.
- **Related Linear:** AA-703 (epic), AA-854 (Phase 0 finish + Phase 1 prerequisites), AA-816 (staff directory).

## Context

Phase 0 finished on 18/10/2026: WORKFORCE pool `aa-workforce-dev`, a staff user signs in
with an email code through managed login, a user without a staff group is refused by the pre token trigger, self
sign-up is refused, and break-glass signs in with password + TOTP and raises its alarm. A user created with
`AdminCreateUser` (`MessageAction=SUPPRESS`, no password, `email_verified=true`) is `CONFIRMED` at once and signs
in with `EMAIL_OTP`, which answers open items 3c/3d: no random password and no `FORCE_CHANGE_PASSWORD` step.

Phase 1 then shipped in CIS (PRs #807–#813, #826) and Infra (#183–#186, #194):

- CIS migration 247 (identity columns + `shared.staff_app_grant`);
- the multi-issuer verifier and its use in `/auth/verify-admin` and a staff Bearer middleware;
- admin sign-in through Cognito (authorization code + PKCE in the BFF), legacy password login kept behind a flag;
- staff directory writes (create, roles, disable, enable, sign-out) and a report-only reconcile job;
- the CIS task role grant on WORKFORCE, break-glass secret alerts, and managed login on our own domain.

Building it forced the choices below. Each one replaces the matching ADR 0006 text.

## Decisions

### A1. Booking roles live in `shared.staff_app_grant`, not in a column on `admin_users`

Replaces "per-app role columns" (decision 3) and "Booking role column" (Phase 1 row).

- CIS 247 creates `shared.staff_app_grant (admin_user_id → admin_users ON DELETE CASCADE, app, role,
  created_at, updated_at)`, PK `(admin_user_id, app)`. `app` CHECK = `booking`; `role` CHECK =
  `admin | sales | contracting | content_creator` (the Booking `staff_users_role_chk` values). One row per
  person per app; a new app widens the CHECK in a CIS migration.
- `admin_users.role` stays NOT NULL and keeps the CIS role.
- The directory writes the grant first, then mirrors it to the `booking-<role>` WORKFORCE group.
- Booking does not read the table. It keeps the PR #721 bridge until Phase 2, and from Phase 2 it reads
  `cognito:groups` (decision 3, unchanged).
- The same migration adds to `admin_users`:
  - `email`: lower-case, exactly `…@adventure.asia`, unique on `lower(email)`;
  - `display_name`;
  - `cognito_iss` + `cognito_sub`: both set or both NULL, unique as a pair (decision 9);
  - `last_login_at`: means "last seen", written at most once per 60 s cache entry;
  - `is_owner`.

  `password_hash` becomes nullable. A NULL hash fails closed on the legacy login (401, not 500).

### A2. Only owners write the staff directory (`staff.write` = admin + Cognito session + `is_owner`)

Narrows decision 3 ("the directory's admin UI is the only writer").

- A directory write needs all three: CIS role `admin`; a request authenticated by a verified Cognito Bearer
  (`auth = cognito`; a legacy password session can read the directory but never write it); and
  `admin_users.is_owner = true`.
- There is no `platform-admin` group. Owner is a directory flag. It is set out of band by
  `scripts/link_staff_identity.py` (audited) and is never writable through the directory API.
- Every write locks the owner rows and re-reads the actor (active, `is_owner`, role `admin`) inside its own
  transaction. This closes the 60 s identity-cache window and the 15-minute window of a demoted owner's token.
- Guards: the last active owner cannot be demoted or disabled; nobody can demote or disable themselves.

### A3. Directory operations, and "reset" = sign-out everywhere + re-enable

Details decision 3 and decision 7.

- **Order:** the DB is written first, then Cognito (decision 3, unchanged).
  - If a Cognito step fails, the API answers 502 "saved, Cognito pending" with the failed step, and an
    idempotent retry (`POST …/{id}/sync`) repairs it.
  - Cognito steps run under a 20 s deadline, so the UI gets the pending answer before the API Gateway
    timeout.
- **Create:** `AdminCreateUser` with `MessageAction=SUPPRESS` and `email_verified=true`, `@adventure.asia`
  only, then the `cis-<role>` and `booking-<role>` groups. Cognito sends no mail; the staff invitation email
  is a follow-up (in progress).
- **Disable:** `AdminDisableUser`, then `AdminUserGlobalSignOut` (decision 7 order).
- **Enable:** `AdminEnableUser`.
- **Reset:** staff have no password to reset. "Reset" means `AdminEnableUser`, then
  `AdminUserGlobalSignOut`, plus `is_active = true` if the row was disabled. The person signs in again with a
  fresh email code.
- **Allow-list in code:** the CIS writer refuses any Cognito operation outside its allow-list, on top of IAM.
- **IAM:** `accounts/aa365/identity_iam.tf` grants the CIS task role exactly the eight decision-3 actions on
  the WORKFORCE pool ARN. The worker shares this role.
  - It adds an explicit Deny on both pools for `AdminSetUserPassword`, `AdminUpdateUserAttributes`,
    `AdminLinkProviderForUser`, `AdminInitiateAuth`, `AdminRespondToAuthChallenge`, `AdminDeleteUser` and
    `AdminSetUserMFAPreference`, so a later broad grant cannot undo the exclusions.
    (S303 note: [ADR 0006e](0006e-staff-sign-in-reset-by-admin.md) moves `AdminSetUserMFAPreference` on the WORKFORCE
    pool from this Deny to an Allow for the staff sign-in reset; it stays denied on the EXTERNAL pool.)
  - There is no EXTERNAL grant yet.
- **Break-glass row:** the break-glass row is read-only in the UI; every write to it answers 403.
- **Reconcile:** the job `staff_directory_reconcile` (`shared.job`) is report-only. It calls `ListUsers` /
  `ListUsersInGroup` only and reports these as drift:
  - Cognito users missing from the directory;
  - rows missing from Cognito;
  - group/role drift;
  - users bound to another `sub` or issuer;
  - status findings;
  - break-glass state.

  It also shows **cutover readiness**: active rows without an email or a `cognito_sub`. It runs on demand from
  the Staff page. The daily trigger needs one Infra line in the ops-probe Lambda's path list (follow-up).

### A4. Break-glass: address, secret shape, guards

Replaces decision 11's address and makes "readable only by the admin role, retrieval alerted" concrete.

- **Address `admin@adventure.asia`** (tech lead, S241), not `breakglass@…`. The tech lead's own staff account is a
  separate personal `@adventure.asia` address.
  - The break-glass user has TOTP enrolled. With optional MFA, an enrolled TOTP removes the email code as a
    first factor (decision 1), so the mailbox alone does not sign in.
  - Groups: `cis-admin` + `booking-admin`. MFA `SOFTWARE_TOKEN_MFA`.
  - It is kept **disabled** between uses.
- **Secret `aa-identity/dev/breakglass`:** JSON `{username, password, totp_seed, pool_id, client_id, created_at}`,
  with `created_at` in UTC ISO-8601.
  - It is written only by AA-CIS-Infra `tools/identity/workforce_bootstrap.py breakglass-init`, which uses
    `PutSecretValue` only and rotates without reading the old value. Terraform holds the container, never a
    version.
- **Resource policy:** denies `GetSecretValue` and `PutSecretValue` to every principal except the MFA admin role
  `nghiep-admin-12h` (by `aws:PrincipalArn`). Since AA-1004 (S273) that role is managed in Terraform (AA-CIS-Infra
  `accounts/aa365/admin_role.tf`); it replaced the hand-made `nghiep-admin-8h-session`. `DescribeSecret` and `GetResourcePolicy` are not denied,
  so Terraform refresh keeps working.
- **Alerts:**
  - EventBridge rule `aa-identity-dev-breakglass-secret-access` (`ENABLED_WITH_ALL_CLOUDTRAIL_MANAGEMENT_EVENTS`)
    sends to the alerts SNS topic on any read or write of the secret. Denied attempts are included, as are
    `UpdateSecret`, resource-policy changes, delete/restore, replicate and rotate.
  - Alarm `aa-identity-dev-breakglass-token-issued` fires on every break-glass token issue, whichever client
    is used. Any `client_id` other than `breakglass` in that log line is an incident: the client restriction
    is procedural.
- **Directory row:** break-glass needs an active `admin_users` row (role `admin`, `password_hash` NULL), because
  the CIS API admits no WORKFORCE token without one.
- **Runbook** (single-line commands, MFA admin profile; record every use in the session log). `<workforce-pool-id>`
  is the id of the pool `aa-workforce-dev`, from the Terraform output of `identity.tf` or from
  `aws cognito-idp list-user-pools --max-results 20 --profile aa365-admin --region us-west-1 --query "UserPools[?Name=='aa-workforce-dev'].Id" --output text`:
  1. Enable:
     `aws cognito-idp admin-enable-user --user-pool-id <workforce-pool-id> --username admin@adventure.asia --profile aa365-admin --region us-west-1`
  2. Read the secret in the Secrets Manager console. This sends an alert e-mail by design. Add `totp_seed`
     to an authenticator if it is not there yet.
  3. Open `https://aa-cis.lumiguides.it.com/api/auth/signin/cognito-breakglass` and sign in with password +
     TOTP. The token alarm fires. The refresh window is 1 h.
  4. When done, log out, then:
     `aws cognito-idp admin-user-global-sign-out --user-pool-id <workforce-pool-id> --username admin@adventure.asia --profile aa365-admin --region us-west-1`
     and
     `aws cognito-idp admin-disable-user --user-pool-id <workforce-pool-id> --username admin@adventure.asia --profile aa365-admin --region us-west-1`
  5. API-only check without the UI: `workforce_bootstrap.py breakglass-verify` (enable → sign in → revoke →
     disable; fails closed if cleanup fails). Rotation: `breakglass-init`.

### A5. Managed login on our own domain, branded, now (not "later")

Brings decision 10's custom domain forward and replaces decision 12's "branding stays out of Terraform".

- **Why now:** Chrome Safe Browsing flagged `lumiguides.it.com` as deceptive once staff sign-in redirected to the
  unbranded prefix domain `aa365-staff-auth-dev.auth.us-west-1.amazoncognito.com`.
- **Domain:** WORKFORCE managed login is served on **`https://staff-auth.lumiguides.it.com`**. The BFF uses it
  for `/oauth2/authorize`, `/oauth2/token`, `/oauth2/revoke` and `/logout`.
  - It is a code constant with the env override `COGNITO_WORKFORCE_DOMAIN`. Setting that override back to the
    prefix domain is the zero-deploy rollback, since a pool keeps both domains.
  - The issuer is unchanged: it is the pool endpoint, not the domain.
- **Apex:** Cognito needs an A record on the parent name. The apex `lumiguides.it.com` is now an A record to
  Vercel (`76.76.21.21`), claimed by the `aa-cis-frontend` project, which redirects it to
  `aa-cis.lumiguides.it.com`. *Update 07/11/2026 (S272, AA-911):* the apex is now an alias A record to the shared ALB,
  whose :443 listener redirects it to `aa-cis.` (AA-CIS-Infra `dns.tf`, `alb_rules.tf`); the Vercel claim is gone with
  the project (A13).
- **DNS:** the custom-domain records are Route 53 alias records (`dns.tf`, `identity.tf`), not Namecheap.
- **EXTERNAL:** `auth.lumiguides.it.com` exists too, but EXTERNAL keeps the prefix URL until it has its own style.
- **Branding:** `aws_cognito_managed_login_branding` for the three WORKFORCE clients, now that Infra runs AWS
  provider 6.x (#193).
  - Light mode, Adventure Asia logo and colours.
  - The page shows no "adventure.asia" text: a brand domain shown on a different domain is an impersonation
    signal.
  - The page footer is off: Cognito's 1:1–4:1 logo ratio rule rules out a readable text strip.
- **Long term:** the brand/domain mismatch goes away only with a sign-in host under `adventure.asia`. That is a
  business decision.

### A6. The legacy flag is split (D3): CIS UI only, Booking keeps its paths until Phase 2

Narrows the Phase 1 cutover text ("password login is switched off by a config flag").

- **Values:** `LEGACY_ADMIN_LOGIN_ENABLED` defaults to on. Only `0`, `false`, `no` or `off` (case and spaces
  ignored) switch it off; unset, empty or a typo keeps legacy on. The API and the BFF parse it the same way.
- **What it gates:**
  - the CIS UI password form and the BFF `/api/auth/login` route (404 when off);
  - the HS256 path of `/auth/verify-admin`.
- **What it does not gate:** `/auth/admin-login` and `/auth/booking-token`. Booking signs in through them until
  Phase 2, and `/auth/booking-token` accepts only an HS256 CIS session.
- **Preview:** keeps password login. Preview hosts cannot be registered callbacks, and the sign-in route refuses
  any host outside its allow-list. So the BFF flag stays on for Preview.
- **Open for the cutover (Stage S):** the API is one service for Production and Preview, so turning its flag off
  would also end Preview password logins. The tech lead decides at cutover between "API flag stays on, only the
  Production BFF switches off" and "previews lose admin login".
- **Superseded in part by A12 (S247):** the values above (default on) and the open cutover item. Since S2 the flag
  is off by default in the API and the BFF, and Preview signs in through Cognito (A11), not with a password.

### A7. Gap: WORKFORCE access tokens carry `email` but no `email_verified`

Qualifies decisions 6 and 8 rule 7.

- **What exists:** the WORKFORCE pre token trigger adds only `email` to the access token. It refuses to issue
  any token unless `email_verified` is true and the address is `@adventure.asia`.
- **What CIS does:** the first sign-in binds the directory row by that email, once
  (`WHERE lower(email) = … AND cognito_iss IS NULL AND cognito_sub IS NULL AND is_active`). It refuses only when
  the claim is present and false. The verifier's `Principal.email_verified` is therefore `None` for WORKFORCE
  tokens.
- **Rebinding:** a row bound to another `sub` is never rebound automatically. Rebinding is an owner action.
- **Follow-up:** make the trigger emit `email_verified` as a JSON boolean, then require it to be true at first
  link.

### A8. Residual risk: `AdminCreateUser` can still mint a staff login without a mailbox

Corrects the "Remaining open risks" line, which said a CIS-created staff user is "not usable without that
mailbox or Google account". That is too strong.

- **The gap:** IAM has no condition key for `MessageAction` or `TemporaryPassword`, and `PASSWORD` is a
  pool-wide first factor (break-glass needs it). So a compromised CIS task role could:
  - create a user with its own temporary password, add staff groups and sign in through
    `NEW_PASSWORD_REQUIRED`; or
  - use `MessageAction=RESEND` to set a new temporary password on a user still in `FORCE_CHANGE_PASSWORD`.
- **Mitigation (detective):**
  - The reconcile job flags Cognito users missing from the directory.
  - It reports every user not in `CONFIRMED`: `FORCE_CHANGE_PASSWORD` is listed as pending first sign-in,
    other statuses count as drift.
  - Directory-created users are `CONFIRMED` from the start (A3), so a non-confirmed staff user is a signal.
- **Not built:** an EventBridge alarm on `AdminCreateUser` with a password or `RESEND`. Add it before Booking
  honours `booking-admin` or before production.

### A9. CIS API verification rules for staff tokens (decision 8 applied)

- **Token selection:** the issuer is chosen by the unverified `iss`, and only the WORKFORCE issuer is accepted
  on staff routes. Then: RS256 only, `client_id` ∈ {`cis-admin`, `breakglass`}, `token_use = access`, no `aud`
  check, leeway ≤ 60 s.
- **JWKS:** one cache per issuer, prefetched at start-up. On an unknown `kid` it refetches at most once a
  minute, and it keeps the last good key set.
- **Role:** the CIS role is the highest `cis-*` group (`admin > reviewer > content`). No `cis-*` group → 403,
  even with `booking-*` groups, because the trigger is not client-aware.
  - The group decides. A different DB role is logged as `staff_role_drift` and reported by the reconcile job,
    not denied: denying would be a lock-out path.
- **Staff Bearer middleware:** on every staff path, a verified Cognito Bearer overwrites `x-admin-role` and
  `x-admin-user-id` from the verified principal and drops the client's copies. This ends header trust for
  Bearer requests.
  - `X-Admin-Secret` is still required until the cutover step that makes the secret check principal-aware
    (plan C9).
  - Header trust remains for secret-only and legacy requests until then.
  - *Update 03/12/2026 (S303, AA-1111, S295 audit SA-04):* header trust has ended. On a staff path the CIS API
    refuses the main admin secret together with `x-admin-role` or `x-admin-user-id` (403
    `staff_header_trust_disabled`), unless the legacy login rollback switch is on; the secret alone is the machine
    principal on the machine routes only. The Preview credential stays capped at the viewer.
- **BFF:** authorization code + PKCE with a confidential client. Cookies:
  - `cis_admin_token` holds the 15-minute Cognito access token. The cookie lives for the refresh window, so
    middleware can refresh.
  - `cis_staff_rt` holds the refresh token: httpOnly, `path=/api/auth`, 12 h, or 1 h for break-glass.
  - There is one refresh route, single-flight.
- **Staff sign-in method:** email one-time code only. The WORKFORCE Google IdP and the decision 4/5 Google
  linking rules do not apply to staff (S236 decision, unchanged).

### A10. Temporary exception: the E2E test mailbox as one staff address (19/10/2026, S243)

- **Decision (tech lead, option B):** the Cognito email-code E2E test (AA-816 E1, AA-CIS-App `e2e-cognito.yml`) signs
  in as a staff user whose address is the SES inbound test mailbox itself, `e2e@e2e-mail.lumiguides.it.com`
  (AA-CIS-Infra `e2e_mailbox.tf`). Option A, a company address forwarded to that mailbox, needed a manual
  change in the adventure.asia mail host. It was the only staff address outside `@adventure.asia` until A10a added the Booking E2E address. It is
  **temporary**: it is removed when the E2E work is finished.
- **Guards:**
  - **One exact address per allow-map entry** (this one; A10a adds the second), with no pattern and no other local
    part or sub-domain. It is a code constant in each place, never configuration: CIS migration 250 (`admin_users_email_chk`), CIS
    `staff_directory.E2E_TEST_STAFF_EMAIL`, and the WORKFORCE pre sign-up and pre token triggers.
  - **Content only** (reviewer until 05/11/2026). The DB CHECK accepts the address only with `role = 'content'`, not
    an owner and with no password. The directory refuses any other CIS role. The pre token trigger denies the token
    unless the staff groups are exactly `cis-content`. *Update S269 (AA-1035 R2 close-out, root ADR 0019 d3):* the
    `reviewer` role merged into `content` (CIS 363) and its alias is gone (CIS 375 moves this row to `content` and
    forbids `reviewer`; the CIS API maps no role to `cis-reviewer`; AA-CIS-Infra drops the `cis-reviewer` group and the
    trigger's map entry becomes `cis-content`). The exception is otherwise unchanged: same address, same mailbox, no
    Booking access, still temporary.
  - **No Booking access.** The directory refuses a Booking grant for the address, and the pre token trigger
    denies any `booking-*` group on it.
  - **Short-lived codes at rest.** Mailbox objects expire after 1 day.
  - **Narrow reader.** The reader role `aa-cis-dev-e2e-mail-reader` is read-only (List + Get). Its trust is the
    `e2e` environment and `refs/heads/main` of two repos: AA-CIS-App and, since AA-936, AA-Partner (its synthetic
    agency users' codes). The bucket policy also lets the MFA admin role read the objects.
  - **Created like any staff member:** through the staff directory (`create_staff`, audited
    `staff.created`), without an invitation. The Staff page still accepts `@adventure.asia` only.
  - **Domain dependency.** Whoever receives mail for `e2e-mail.lumiguides.it.com` can receive the sign-in
    codes. This access therefore depends on keeping the `lumiguides.it.com` registration and its Route 53 zone
    and MX record. Losing control of any of them (lapsed registration, zone or MX change) triggers the removal
    below at once. The SES receipt rule requires TLS.
  - **Tracked removal.** The removal is an open item under AA-816 in `docs/backlog/README.md` until it is done.
- **Removal (when the E2E work is finished):**
  1. Disable the user (directory disable + global sign-out).
  2. Delete the `shared.admin_users` row (DRY RUN procedure) and the Cognito user (console; the writer may
     not call `AdminDeleteUser`).
  3. Add a new CIS migration that restores the 247 CHECK. It RAISEs while a row still uses either E2E address
     (A10 `e2e@`, A10b `e2e-cis-admin@`, A10d `e2e-cis-cs@`; migration 283's header holds the SQL).
  4. Remove `E2E_TEST_STAFF_EMAIL` and the scope checks from CIS. Remove the trigger exception from Infra and
     run Terraform Apply.
  5. Point the E2E test at a company address, or retire it.
  6. Add a closing line here.
  The A10a Booking address, the A10b CIS admin address, the A10c CRM staff address and the A10d customer success
  address go in the same cleanup (see each one's "Removal").

#### A10a. Second E2E address: the Booking staff admin (24/10/2026, S250, AA-910)

- **Decision (tech lead, S250):** agents, and later CI, need a signed-in check of the Booking staff admin. A second
  dedicated E2E staff identity, `e2e-booking@e2e-mail.lumiguides.it.com`, may sign in with the staff groups exactly
  `booking-admin`. It is the least-privileged Booking group that reads every staff page, `/staff` and `/audit-log`
  included (AA-Booking `backend/app/auth/staff.py`). Temporary, like A10.
- **How the trigger holds it:** the WORKFORCE pre sign-up and pre token triggers now keep a fixed, read-only
  allow-map `{address: exact group tuple}` (`workforce.E2E_TEST_STAFF`, a code constant, never configuration):
  the A10 address with `cis-reviewer` (`cis-content` since S269, see A10), this address with `booking-admin`. Exact match after lower-casing, and only
  when the raw email attribute is ASCII: `str.lower()` folds some non-ASCII letters to ASCII (U+212A KELVIN SIGN
  becomes `k`), so a look-alike user would otherwise pass as this one. Any other group set on either address denies
  the token (logged `workforce_pre_token_denied`), it is never stripped. The A10 address behaves as before.
- **Exposure.** `booking-admin` is Booking's full write admin, not a read role: `staff.admin`, `retention.admin`
  (DRY RUN and live delete / redaction of Booking rows), `b2b.admin` (which agencies may call `booking.b2b.v1`),
  `customer.admin` and every write. Whoever can read a sign-in code can get that role on the production client
  `booking-staff`. Code readers: the mailbox reader role (AA-CIS-App and AA-Partner, environment `e2e`, `main`), the
  MFA admin role, and anyone who controls mail for `e2e-mail.lumiguides.it.com`. A10's **domain dependency**
  applies to this address too: losing the registration, the zone or the MX triggers the removal of both
  addresses at once.
- **Read-only session, enforced by Booking.** Because of that exposure, AA-Booking refuses every request other than
  GET / HEAD / OPTIONS from this user with 403 `e2e_read_only`, on every client, before any DB access
  (`backend/app/auth/staff.py` `E2E_TEST_STAFF_EMAIL`, next to the A11 `preview_read_only` cap). Reads keep the admin
  permissions, so the smoke can open `/staff` and `/audit-log`. What stays exposed is the admin reads of Dev Booking
  data (synthetic, no real customers in Dev).
- **No CIS access.** The address is not in the CIS staff directory: migration 250's CHECK accepts only the A10
  address, so the directory cannot hold a row for it. CIS refuses its tokens with 403 `no_cis_group` (it has no
  `cis-*` group) before any row lookup. No CIS change.
- **Created outside the directory, without a password.** An admin creates it once with `AdminCreateUser`,
  `MessageAction=SUPPRESS`, `email_verified=true`, and adds it to `booking-admin`. It never gets a password (the
  identity.tf rule "nobody but break-glass holds a usable password" and the A8 alarm apply); it signs in with an
  email code read from the SES mailbox, like the A10 user. So there is no Secrets Manager secret for it. The CIS
  reconcile job reports it under `cognito_without_row` (expected, not in the directory).
- **Mailbox:** the SES receipt rule `e2e-cognito` lists the address. Its codes share the `inbound/` prefix, so
  the existing reader role can read them too (accepted for Dev). An AA-Booking CI job needs its own `sub` added to
  the reader role's trust (AA-Booking repo, environment `e2e`, `refs/heads/main`) in the PR that adds the job.
- **Booking side:** the first sign-in provisions a `booking.staff_users` row (`cog:<sub>`, role admin, active). It
  shows on `/staff` and in the StaffPicker, so real staff could assign trip cases to it; deactivate it between runs if
  that happens.
- **Removal (with A10):** `AdminDisableUser` + global sign-out, delete the Cognito user (console), drop the map
  entry and the receipt-rule recipient (AA-CIS-Infra), Terraform Apply, deactivate the Booking staff row, and
  remove `E2E_TEST_STAFF_EMAIL` and its write cap from AA-Booking `app/auth/staff.py`.

#### A10b. Third E2E address: the CIS admin, Dev only, read-only (26/10/2026, S252, AA-816)

- **Decision (S252, orchestrator under the tech lead's standing approval; design reviewed in the S252 session):** the orchestrating agent must sign itself in to the CIS
  admin as an **admin** to screenshot the admin-only pages (`/admin/content-quality`, `/admin/writing-memory`) and to
  produce the AA-916 WM-07 sample (admin sentence actions through the UI, on synthetic Dev tenants). The A10 account is
  a reviewer only (content since S269). A third dedicated WORKFORCE E2E identity, `e2e-cis-admin@e2e-mail.lumiguides.it.com`, signs in with
  the staff groups exactly `cis-admin`, on Dev only. The name carries the app (`e2e-cis-admin@`, not `e2e-admin@`), so
  nothing that greps for `admin@` (the break-glass address `admin@adventure.asia`, username `admin`) confuses them.
  Temporary, like A10.
- **Groups (trigger):** a second read-only map in the WORKFORCE triggers, `workforce.E2E_DEV_ONLY_TEST_STAFF =
  {e2e-cis-admin@: ("cis-admin",)}`, a code constant consulted only while the Lambda env
  `E2E_DEV_ONLY_STAFF_ENABLED` is exactly `"true"` (read per call; missing or anything else is off). The flag can
  only switch the entry on; it cannot add an address or widen the group set. Any other group set (another `cis-*`,
  any `booking-*` or `crm-*`) denies the token, never stripped. Same ASCII-only exact lookup as A10a. `e2e@` and
  `e2e-booking@` cannot borrow `cis-admin` (the map is per address).
- **Environment guard (two layers):**
  - Terraform (`identity.tf`): `E2E_DEV_ONLY_STAFF_ENABLED = var.environment == "dev" ? "true" : "false"`, plus a
    `precondition` on the trigger Lambdas that refuses `"true"` outside dev.
  - CIS API: the directory creates, re-enables or syncs the account only where `ENVIRONMENT` is exactly `dev` (403
    `e2e_not_allowed_here`, no `"dev"` default), and `staff_identity.resolve_staff` refuses its token with the same
    403 anywhere else. Disabling it stays allowed everywhere.
- **Directory row:** `shared.admin_users`, `role = 'admin'`, `is_owner = false`, `password_hash IS NULL`, no
  `staff_app_grant`. CIS migration 283 extends `admin_users_email_chk` with exactly that tuple (the A10 clause is
  unchanged). `staff.write` needs `is_owner`, so the account can never change the directory.
- **Read-only cap with one allow-list (CIS):** the identity carries `e2e_read_only`. The staff bearer middleware
  refuses every method other than GET / HEAD / OPTIONS on the staff paths with 403 `e2e_read_only`, before the route
  runs, except POST `/admin/content-quality/pieces/{piece_id}/sentences/apply` and POST
  `/admin/content-quality/tour-versions/{version_id}/sentences/apply` (Cut and manual Edit with a reason chip). Those
  routes accept only `mode` `cut` / `manual` from it; `…/sentences/suggest` (the paid model call), the exemplar
  toggle, labels, place cards and everything else stay refused. `staff_authz` refuses the same writes again by route
  template (defence in depth). Since A10b-1 (AA-979) the allow-list also holds the two Content studio invitation
  routes, synthetic tenants only. `/auth/verify-admin` returns `admin`, so the BFF opens the admin pages.
- **Mailbox isolation (Infra `e2e_mailbox.tf`):** its own SES receipt rule `e2e-cognito-admin` (dev only; recipient
  this address only; TLS Require; spam / virus scan), writing to its own prefix `inbound-admin/`. The address is never
  a recipient of `e2e-cognito`. The SES PutObject statements pair rule ARN and prefix, so neither rule writes into the
  other's prefix. A bucket-policy Deny (`DenyAdminPrefixReadsExceptMfaAdmin`) refuses object reads under
  `inbound-admin/*` to every principal except the MFA admin role, the CI reader role included whatever its identity
  policy says; that policy stays scoped to `inbound/*` (which does not match `inbound-admin/…`). 1-day expiry like the
  rest of the bucket.
- **Exposure.** Code readers: the MFA admin role (already full AWS admin) and whoever controls mail for
  `e2e-mail.lumiguides.it.com` (A10's domain dependency applies: losing it removes all three addresses at once). What a
  code yields: CIS admin **reads** on Dev (tenant text in writing memory, the staff directory's emails and display
  names, the audit log, spend and AI settings, CRM ops reads) plus sentence Cut / Edit on synthetic Dev tenants. The CI
  apply role can still rewrite the bucket policy (true for every statement; PR review and the plan guard cover it).
  Since S255 (AA-898) a code also yields read access to the owner-only pages of `/admin/docs` on Dev, through the
  `docs.owner_read` permission (AA-CIS-App `staff_authz.docs_owner_read_via` returns `"e2e_dev"`); `is_owner` stays
  false and no owner write opens.
- **Cross-app:** no `booking-*` group, so Booking answers `no_booking_role`; the CIS to Booking bridge mints only from
  password sessions (A11), so no Booking token. AA-Partner `/crm/ops/v1` gives `cis-admin` reads only (writes need
  `crm-platform-admin`, which the trigger never allows on this address); a Preview-host session is the viewer (A11).
- **Created through the directory:** an S3-mediated ECS exec script on the CIS API calls `staff_directory.create_staff`
  with `role="admin"`, `booking_role=None`, `send_invite=False`, the active owner row as the audited actor
  (`staff.created`). Not Terraform (the directory is the only writer of WORKFORCE users, ADR 0006 §3), not
  `workforce_bootstrap.py` (company addresses only, no row). `AdminCreateUser` is SUPPRESS with no password, so the A8
  alarm does not fire.
- **Reconcile:** before the first sign-in the user is listed under `pending_first_sign_in` (not counted); after it,
  nowhere. Group or grant drift on the row is reported as `group_drift`.
- **Detection:** `workforce_e2e_test_token_issued` (with `email`), `staff_bearer_verified` (`e2e_read_only`),
  `staff_identity_e2e_read_only`, `staff_bearer_refused reason=e2e_read_only`.
- **Used only by the agent, locally:** AA-CIS-App Playwright project `admin-evidence` (`E2EADMIN=1`, no workflow sets
  it), run by the orchestrator with the MFA admin role (`AWS_PROFILE=aa365-admin`). Never CI: no CI role can read the
  prefix.
- **Removal (end of project code, with A10 / A10a):** directory disable + global sign-out; delete the row (DRY RUN
  procedure) and the Cognito user (console); the restore-247 migration (A10 step 3); drop the CIS constants
  (`api/core/e2e_staff.py`), the environment guard, the read-only cap and the allow-list; drop the trigger map and flag,
  the `E2E_DEV_ONLY_STAFF_ENABLED` env and precondition, the receipt rule `e2e-cognito-admin` and the two bucket
  statements; Terraform Apply; a closing line here. Also drop the `docs.owner_read` E2E branch (AA-CIS-App
  `staff_authz.docs_owner_read_via` `"e2e_dev"`, AA-898): owner-only `/admin/docs` pages are then read by verified
  Cognito owners only.

##### A10b-1. Amendment: Content studio invitations on synthetic tenants (26/10/2026, S252, AA-979)

- **Decision (tech lead, S252, option (a)):** the A10b identity may call exactly two more write routes, the Content
  studio invitation routes of Tenant 360, so the AA-979 phase 2 re-enrolment E2E (AA-Partner `e2e/phase2/`, mode
  `a10b`) runs without a person:
  - POST `/admin/tenants/{tenant_id}/members/invitations` (create an `invited` membership, relay the mail once to
    the CRM);
  - POST `/admin/tenants/{tenant_id}/members/{membership_id}/invitation/send` (send the same invitation again).
  Option (b), keeping A10b read-only and having the tech lead send each invitation from their own staff session, was not
  chosen: every phase 2 run and every 7-day clean-up run would wait for a person.
- **Scope, enforced by CIS (AA-CIS-App `api/core/e2e_staff.py`, `api/routers/admin_tenant360.py`):**
  - **Two routes only.** They join `E2E_ALLOWED_WRITES` (route templates, `staff_authz`) and
    `E2E_ALLOWED_WRITE_PATHS` (concrete paths, UUIDs, full match, bearer middleware). Every other write, including
    every other Tenant 360 write (member role change, member removal, tenant status, plan, key, config, offboard),
    still gets 403 `e2e_read_only` before the route runs.
  - **Synthetic tenants only.** On both routes, for the A10b session, CIS reads `shared.tenants.is_canary` (CIS
    migration 058: "TRUE for synthetic canary tenant") and refuses with 403 `e2e_read_only` unless it is exactly
    TRUE. NULL, FALSE or no row count as real. The check runs after the tenant lookup and before any membership row,
    audit row or CRM relay, so a refused call changes nothing and sends no mail.
  - **E2E mailbox addresses only.** The invitee address must be on `e2e-mail.lumiguides.it.com` (exact domain,
    ASCII only, no sub-domain, the A10a look-alike rule). The two dedicated recipients are
    `e2e-test-studio-viewer@` and `e2e-test-studio-editor@` (AA-CIS-Infra `tools/identity/crm_e2e_users.json`
    `studio_invitees`, receipt rule `e2e-cognito`, prefix `inbound/`).
  - **Viewer or editor only.** A new invitation from A10b may grant `viewer` or `editor`, never `owner`. A
    send-again re-seals the existing invitation to the address in the request, so A10b may send again only an
    `invited` membership whose stored role is `viewer` or `editor`: an `owner` invitation a real admin created on a
    synthetic tenant cannot be redirected to an E2E mailbox (403 `e2e_read_only`, before the relay).
  - **Dev only.** Unchanged from A10b: the token exists only where the WORKFORCE flag is on (Terraform: dev), and
    CIS refuses the identity unless `ENVIRONMENT` is exactly `dev` (403 `e2e_not_allowed_here`).
- **Audit, one row per call.** Every A10b write that passes the bearer cap gets the AA-884 `staff.request` row in
  `acp_shared.audit_log` (actor `admin:<the A10b admin_users.id>`, route, status), whether the route allowed or
  refused it. An accepted invitation also writes `tenant.member_invited`. A refusal by the route is logged
  `tenant_member_invitation_e2e_refused` with `reason` (`tenant_not_synthetic`, `address`, `role`; no address). A
  refusal by the bearer cap stays `staff_bearer_refused reason=e2e_read_only` (log only, as before).
- **Cross-app (corrects A10b "Cross-app" for this route).** AA-Partner `crm.ops.v1 POST
  /tenants/{id}/studio-invitations` (AA-979 P2b) accepts any OPS caller, `cis-admin` included, and does not check
  for synthetic tenants. So a leaked A10b code could already call that CRM route directly before this amendment; CIS
  is the gate this amendment adds. A matching CRM check (refuse the A10b address unless the agency or tenant is
  synthetic) is an open follow-up, AA-Partner.
  - *Closing line (26/10/2026, S252, AA-979):* AA-Partner #83 adds that CRM check (for the A10b address only:
    synthetic-only environment, E2E mailbox address, a synthetic CRM agency with that id, and an `invited` viewer or
    editor membership CIS confirms through `tenant.membership.v1` getTenantMembers). Because the CRM marks every Dev
    agency synthetic, the agency term alone is weak on Dev, so `tenant.membership.v1` 1.2 adds
    `TenantMembers.is_synthetic` (from `shared.tenants.is_canary`, NULL = false) and the CRM also requires it to be
    true, in the same call; a CIS answer without the field is refused (fail closed). Real admins are unchanged.
- **Exposure added.** Whoever reads an A10b code can now also send AA system invitation mails to the E2E mailbox
  and claim a partner-pool account as a viewer or editor of a synthetic Dev tenant. No real tenant and no address
  outside the mailbox domain can be reached.
- **Revoke (any time, without waiting for the A10 / A10a / A10b removal):** drop the two routes from
  `E2E_STUDIO_INVITATION_WRITES` and `E2E_ALLOWED_WRITE_PATHS` and the route check (`_refuse_e2e_invitation`) in
  AA-CIS-App, update the guard test `test_the_write_allow_list_is_exactly_the_reviewed_routes`, deploy. Faster stop
  on Dev: disable the A10b user (directory disable + global sign-out) or clear `is_canary` on the synthetic tenants.
  Then drop `studio_invitees` from `crm_e2e_users.json` (AA-CIS-Infra), Terraform Apply, and delete the two
  partner-pool accounts (`crm_dev_identity.py --pool partner invitee-reset --invitee studio-viewer|studio-editor
  --apply`). Add a closing line here. The A10b removal list covers all of this as well.

##### A10b-2. Amendment: a read-only view-as session on synthetic tenants (05/11/2026, S268, AA-1035)

- **Decision (S268, orchestrator under the tech lead's standing approval and the dev-phase merge rule; root ADR 0019
  d5 "view as tenant"):** the A10b identity may start and end a read-only view-as session on a synthetic Dev tenant,
  so the orchestrator's admin-evidence run (AA-CIS-App Playwright project `admin-evidence`) can show the view-as
  banner, the partner reads and the audit rows without a person. Two more write routes:
  - POST `/admin/tenants/{tenant_id}/view-as` (open a session: reason, optional ticket, at most 60 minutes);
  - POST `/admin/view-as/sessions/{session_id}/end` (end it).
- **Scope, enforced by CIS (AA-CIS-App `api/core/e2e_staff.py` `E2E_VIEW_AS_WRITES`, `api/routers/admin_view_as.py`):**
  - **Two routes only.** They join `E2E_ALLOWED_WRITES` (route templates, `staff_authz`) and
    `E2E_ALLOWED_WRITE_PATHS` (concrete paths, UUIDs, full match, bearer middleware). Every other write still gets 403
    `e2e_read_only` before the route runs.
  - **Synthetic tenants only.** On both routes, for the A10b session, CIS reads `shared.tenants.is_canary` and refuses
    with 403 `e2e_read_only` unless it is exactly TRUE (the A10b-1 rule), before any session row, audit row or token.
  - **Its own sessions only (S268 follow-up).** The A10b identity holds the admin role, but its session list
    (`GET /admin/view-as/sessions`) is scoped to its own sessions, and another member's session is a 404 to it on
    read and end: the evidence run never lists, reads or revokes a real member's view.
  - **Read-only session.** A session opened by A10b is the same read-only view as any other (root ADR 0019 d5): only
    the allow-listed side-effect-free tenant reads, every request logged (`tenant.view_as_request`), the session ends
    with its expiry, its end, the tenant's offboarding or the member's sign-out, each with one
    `tenant.view_as_ended` row.
  - **Dev only.** Unchanged from A10b: the token exists only where the WORKFORCE flag is on (Terraform: dev), and CIS
    refuses the identity unless `ENVIRONMENT` is exactly `dev` (403 `e2e_not_allowed_here`).
- **Audit.** Every A10b write that passes the bearer cap gets the AA-884 `staff.request` row; a start writes
  `tenant.view_as_started`, an end `tenant.view_as_ended`, each read with the token `tenant.view_as_request`. A refusal
  by the route is logged `view_as_e2e_refused reason=tenant_not_synthetic`.
- **Exposure added.** Whoever reads an A10b code can read, for at most 60 minutes per session, what the partner's own
  API answers for a synthetic Dev tenant (the allow-listed reads). Synthetic tenants hold invented data only; no real
  tenant can be viewed.
- **Revoke (any time, without waiting for the A10 / A10a / A10b removal):** drop the two routes from
  `E2E_VIEW_AS_WRITES` and the route check (`_refuse_e2e`) in AA-CIS-App, update the guard test of the write
  allow-list, deploy. Faster stop on Dev: disable the A10b user (directory disable, which also ends its open view-as
  sessions) or clear `is_canary` on the synthetic tenants. Add a closing line here. The A10b removal list covers this
  as well.

##### A10b-3. Amendment: release a held piece on synthetic tenants (12/11/2026, S278, AA-1087)

- **Decision (tech lead, S278: build Dev-only write-capable E2E staff identities before the synthetic pilot rehearsal;
  system audit gap B2; designed by the orchestrated lane under the dev-phase merge rule, independent review before
  merge):** the A10b identity may call one more write route, the staff review "approve" of an agency's held content:
  - POST `/admin/tenant-qa/compliance/{flag_id}/release` (resolve an open subject_gate flag as released for the text
    the gate read, so exactly that text may publish).
  The Review Queue approve (`/admin/review-queue/{id}/approve`) is NOT added: it only claims rows of the AA master
  tenant and publishes AA master content, which no E2E identity may change.
- **Scope, enforced by CIS (AA-CIS-App `api/core/e2e_staff.py` `E2E_COMPLIANCE_RELEASE_WRITES`,
  `api/routers/admin_tenant_compliance.py`):** the route joins `E2E_ALLOWED_WRITES` and `E2E_ALLOWED_WRITE_PATHS`;
  for the A10b session the route reads the flag's tenant and refuses with 403 `e2e_read_only` unless it is synthetic
  (`is_canary IS TRUE` and not the pilot, the A10b-1 rule), before the flag is resolved or audited (log
  `compliance_release_e2e_refused reason=tenant_not_synthetic`); A10d and any other Dev-only E2E identity is refused
  outright. Dev only, unchanged from A10b.
- **Audit.** The AA-884 `staff.request` row (actor `admin:<A10b id>`) for every call that passes the bearer cap; an
  accepted release also writes `content_compliance.released`.
- **Exposure added.** Whoever reads an A10b code can let a synthetic Dev tenant's held text publish to that tenant's
  (test) channels. No real tenant, no pilot, no AA master content.
- **Revoke (any time):** drop the route from `E2E_COMPLIANCE_RELEASE_WRITES` and `_refuse_e2e` in AA-CIS-App, update
  the guard test of the write allow-list, deploy; faster on Dev: disable the A10b user or clear `is_canary`. Add a
  closing line here. The A10b removal list covers this as well.

##### A10b-4. Amendment: the TripPlanner add-on of a synthetic tenant (12/11/2026, S278, AA-1094)

- **Decision (S278 lane, orchestrator under the tech lead's standing approval and the dev-phase merge rule; the AA-1094
  live check needs a synthetic agency served by TripPlanner, and only a person could attach the add-on):** the A10b
  identity may call two more write routes, the `tenant_provision` saga behind Tenant 360 > Subscription "Add an add-on"
  / "Cancel":
  - POST `/admin/tenants/{tenant_id}/provision` (attach add-ons to an existing tenant, one job);
  - POST `/admin/tenants/{tenant_id}/provision/cancel` (cancel add-ons; the subscription row stays, `canceled`).
  The create route `POST /admin/tenants/provision` is NOT added: a new tenant is never an E2E write. The TripPlanner
  plans carry no price (CIS 355), so this is not a money write and needs no maker-checker.
- **Scope, enforced by CIS (AA-CIS-App `api/core/e2e_staff.py` `E2E_TRIPPLANNER_ADDON_WRITES` /
  `E2E_ADDON_PRODUCTS`, `api/routers/admin_tenant_provision.py` `_refuse_e2e`):** the two routes join
  `E2E_ALLOWED_WRITES` and `E2E_ALLOWED_WRITE_PATHS`; for the A10b session the route refuses with 403 `e2e_read_only`
  before a job is enqueued unless every product of the request is `tripplanner` (a CRM add-on carries seats, a licence
  count: never an E2E write) and the tenant is synthetic (`is_canary IS TRUE` and not the pilot, the A10b-1 rule); log
  `tenant_provision_e2e_refused` with `reason` (`not_allowlisted`, `product_not_allowed`, `tenant_not_synthetic`). A10d
  and any other Dev-only E2E identity is refused outright. Dev only, unchanged from A10b.
- **Audit.** The AA-884 `staff.request` row (actor `admin:<A10b id>`) for every call that passes the bearer cap; the job
  writes its `acp_shared.audit_log` row naming the request key and the CIS 353 triggers the `subscription.changed` /
  `entitlement.changed` feed rows (actor `job:tenant_provision:<job id>`), as for any admin.
- **Exposure added.** Whoever reads an A10b code can serve or stop serving a synthetic Dev agency's TripPlanner site.
  No real tenant, no pilot, no CRM seat, no content plan, no new tenant.
- **Revoke (any time):** drop the two routes from `E2E_TRIPPLANNER_ADDON_WRITES` and `_refuse_e2e` in AA-CIS-App, update
  the guard test of the write allow-list, deploy; faster on Dev: disable the A10b user or clear `is_canary`. Add a
  closing line here. The A10b removal list covers this as well.

##### A10b-5. Amendment: the erasure saga DRY RUN drill on a synthetic tenant (13/11/2026, S279, AA-1093)

- **Decision (S279 lane, orchestrator under the tech lead's standing approval and the dev-phase merge rule; the AA-1093
  done-when asks for a synthetic tenant offboarded end to end on Dev with every destructive step through DRY RUN, and
  the live drill could only be driven by a person because the five writes it needs answered 403 `e2e_read_only`):**
  the A10b identity may call five more write routes, the tenant offboarding erasure saga drill behind admin > Data
  erasure > Tenant offboarding:
  - POST `/admin/tenants/{tenant_id}/offboard` (soft offboard; T0 of the saga: one erasure request, nothing erased);
  - POST `/admin/tenants/{tenant_id}/restore` (undo the offboard; cancels the open erasure request, refused once an
    app may have erased its part);
  - POST `/admin/job-runner/erasure/requests/drill` (window 0 for every app, offboarded synthetic tenant only, as
    before for every admin);
  - POST `/admin/job-runner/erasure/requests/{request_id}/advance` (run the saga job now: DRY RUN steps, never an
    approval or an apply);
  - POST `/admin/job-runner/erasure/requests/{request_id}/stop` (the request stays failed for good).
  NOT added: `…/{request_id}/approve` (the only step after which the apps erase: a person, a Cognito administrator,
  always approves), `…/{request_id}/new-round` (the tech lead's decision) and the subject erasure
  `/admin/job-runner/erasure/run`. The apply switch `cis.erasure.saga_apply_enabled` stays off on Dev, so even an
  approval could not apply.
- **Scope, enforced by CIS (AA-CIS-App `api/core/e2e_staff.py` `E2E_ERASURE_DRILL_WRITES` /
  `synthetic_write_refusal`, `api/core/e2e_tenant_writes.py`):** the five routes join `E2E_ALLOWED_WRITES` and
  `E2E_ALLOWED_WRITE_PATHS`; for the A10b session each route refuses with 403 `e2e_read_only`, before any write, job or
  audit row, unless the tenant is synthetic (`is_canary IS TRUE` and not the pilot, the A10b-1 rule): the path
  tenant for offboard / restore (a route dependency), the body's tenant for drill, the request's tenant for advance /
  stop (after the 404 of an unknown request). Log `tenant_offboarding_e2e_refused` / `tenant_erasure_e2e_refused`
  with `reason` (`not_allowlisted`, `tenant_not_synthetic`). Approve and new-round refuse every Dev-only E2E identity
  inside the route as well (a third layer behind the middleware and `staff_authz`). A10d and any other Dev-only E2E
  identity is refused outright. Dev only, unchanged from A10b.
- **Audit.** The AA-884 `staff.request` row (actor `admin:<A10b id>`) for every call that passes the bearer cap; the
  routes write their own `acp_shared.audit_log` rows (`agency.offboard`, the restore, the drill, the stop) with that
  actor, and the saga job its step rows, as for any admin.
- **Exposure added.** Whoever reads an A10b code can offboard and restore a synthetic Dev tenant (soft: no data is
  deleted, restore brings it back whole) and run its erasure DRY RUNs across CIS, Booking, TripPlanner and the CRM
  (read-only plans and hashes). No real tenant, no pilot, no approval, no apply, nothing erased.
- **Revoke (any time):** drop the five routes from `E2E_ERASURE_DRILL_WRITES` and the route checks in AA-CIS-App,
  update the guard test of the write allow-list, deploy; faster on Dev: disable the A10b user or clear `is_canary`.
  Add a closing line here. The A10b removal list covers this as well.

#### A10c. Fourth E2E address: the AA-Partner staff console, Dev only, synthetic agencies only (01/11/2026, S262, AA-1019)

- **Decision (S262, orchestrator under the tech lead's standing approval and the dev-phase merge rule; the AA-1019
  issue asks for "a Dev E2E WORKFORCE user in crm-ops + crm-support, read-limited like the other E2E users"):** the
  orchestrating agent must sign itself in to the AA-Partner staff console (CRM web `/staff`, WORKFORCE `crm-staff`
  client, root ADR 0006b decision 6) to screenshot S-02 / S-04 and to run the live checks of AA-956 / AA-971 (open
  one release and see the agency's view count move; a support read refused after the owner revokes; break-glass mails
  the owner and raises the AA ops alarm). No E2E identity holds `crm-ops` or `crm-support` today. A fourth dedicated
  WORKFORCE identity, `e2e-crm-staff@e2e-mail.lumiguides.it.com`, signs in with the staff groups exactly `crm-ops` +
  `crm-support`, on Dev only. Temporary, like A10.
- **Groups (trigger):** one more entry in the Dev-only map of A10b, `workforce.E2E_DEV_ONLY_TEST_STAFF =
  {e2e-cis-admin@: ("cis-admin",), e2e-crm-staff@: ("crm-ops", "crm-support")}`, behind the same
  `E2E_DEV_ONLY_STAFF_ENABLED` flag (exactly `"true"` on dev only, a Terraform precondition elsewhere). Any other
  group set (one of the two alone, `crm-platform-admin`, any `cis-*` / `booking-*`) denies the token, never stripped.
  Same ASCII-only exact lookup. The other E2E addresses cannot borrow these groups (the map is per address).
- **Synthetic agencies only (AA-Partner, `api/app/auth/e2e_staff.py`):** the CRM recognises the identity by the access
  token's `email` claim (set by the pre token trigger, signed by the pool). The class guard refuses it outside
  `ENVIRONMENT` dev / test / local (403 `e2e_read_only`). Every staff context (`ops_tx`, `staff_tx`, `support_tx`)
  refuses an agency whose `crm.tenant.is_synthetic` is not true (403 `e2e_synthetic_only`), and the S-02 board and
  both agency lists leave such an agency out. On a synthetic agency it works like any `crm-ops` / `crm-support` member:
  it reads S-02, downloads a watermarked manifest, starts a support session inside the owner's grant, opens
  break-glass (the owners of that synthetic agency, E2E mailbox addresses, are mailed; the AA ops alarm fires, which is
  what the live check needs). It can never read, export or open a real agency. Unlike A10b this is not "read-only": the
  staff class has no write besides one's own session rows and the S-02 view / manifest records (AA-971, AA-956), and
  those are exactly what the checks exercise.
- **Mailbox isolation (Infra `e2e_mailbox.tf`):** the address is a second recipient of the A10b rule
  `e2e-cognito-admin` (dev only), so its codes land under `inbound-admin/`, which only the MFA admin role reads; it is
  never a recipient of `e2e-cognito` (the CI-readable `inbound/`).
- **Created outside the CIS directory**, like A10a's Booking address: AA-CIS-Infra
  `tools/identity/crm_dev_identity.py e2e-staff --apply` (AdminCreateUser with SUPPRESS and `email_verified=true`, no
  password, AdminAddUserToGroup for the two groups; refuses a user that holds any other group). The A8 alarm does not
  fire (no password). The CIS reconcile may list it as not in the directory, as it does the A10a user.
- **Exposure.** Code readers: the MFA admin role and whoever controls mail for `e2e-mail.lumiguides.it.com` (A10's
  domain dependency). What a code yields: S-02 and S-04 on synthetic Dev agencies only, including break-glass mails
  to E2E mailbox owners and the AA ops alarm. No CIS, Booking or `/crm/ops/v1` access (no `cis-*` / `booking-*` /
  `crm-platform-admin` group; `/crm/v1` refuses every WORKFORCE token).
- **Detection:** `workforce_e2e_test_token_issued` (with `email`), AA-Partner `route_guard_e2e_crm_staff_refused`
  (outside dev) and `crm_e2e_staff_refused tenant=...` (a real agency), plus every staff action in the synthetic
  agency's own access log (actor kinds `aa_ops`, `support`, `breakglass`).
- **Used only by the agent, locally**, with the MFA admin role reading the code (runbook in AA-CIS-Infra
  `tools/identity/README.md`). Never CI.
- **Removal (end of project code, with A10 / A10a / A10b):** `admin-delete-user` of the address; drop the trigger entry,
  the mailbox recipient, the `e2e-staff` command and the AA-Partner `E2E_CRM_STAFF_EMAIL` rule
  (`Caller.e2e_synthetic_only`); Terraform Apply; a closing line here. Faster stop on Dev: disable the user.

#### A10d. Fifth E2E address: a CIS customer_success member, Dev only, read-only with no write allow-list (05/11/2026, S270, AA-1035)

- **Decision (S270, orchestrator under the tech lead's standing approval and the dev-phase merge rule; AA-1035
  Done-when "Live on Dev: a customer_success E2E user sees only the assigned tenants (403 on another tenant)"):** the
  S267 probe proved the tenant-book scoping only through the header path in the container, without a Cognito session.
  A fifth dedicated WORKFORCE identity, `e2e-cis-cs@e2e-mail.lumiguides.it.com`, signs in with the staff groups
  exactly `cis-customer_success`, on Dev only, so the orchestrator's admin-evidence run proves the scoping end to end
  (AA-CIS-App Playwright `admin-evidence/cs-scope.spec.ts`). Temporary, like A10.
- **Groups (trigger):** one more entry in the Dev-only map of A10b, `workforce.E2E_DEV_ONLY_TEST_STAFF =
  {…, e2e-cis-cs@: ("cis-customer_success",)}`, behind the same `E2E_DEV_ONLY_STAFF_ENABLED` flag (exactly `"true"`
  on dev only, a Terraform precondition elsewhere). Any other group set (another `cis-*`, any `booking-*` or `crm-*`)
  denies the token, never stripped. Same ASCII-only exact lookup; no address can borrow another address's groups (the
  map is per address).
- **Environment guard (two layers), as A10b:** Terraform switches the trigger entry on for dev only; the CIS API creates,
  re-enables or syncs the account only where `ENVIRONMENT` is exactly `dev` and `staff_identity.resolve_staff` refuses
  its token with 403 `e2e_not_allowed_here` anywhere else (AA-CIS-App `api/core/e2e_staff.py`
  `DEV_ONLY_E2E_STAFF_ROLES`). Disabling it stays allowed everywhere.
- **Directory row:** `shared.admin_users`, `role = 'customer_success'`, `is_owner = false`, `password_hash IS NULL`, no
  `staff_app_grant` (no Booking role), no `staff_crm_grant` (no CRM role). CIS migration 378 extends
  `admin_users_email_chk` with exactly that tuple (the A10 and A10b clauses are unchanged); the directory refuses any
  other role, a Booking grant or a CRM role for the address (400 `e2e_test_scope`).
- **Read-only cap with NO write allow-list (CIS):** the identity carries `e2e_read_only` but not
  `e2e_allowlisted_writes`, a second identity flag that only the A10b address carries and that every A10b exception now
  keys on: the bearer middleware allow-list, `staff_authz.denial_reason`, the `docs.owner_read` `"e2e_dev"` branch and
  the route checks of the sentence-apply routes (A10b), the Content studio invitations (A10b-1) and view-as (A10b-2).
  So every method other than GET / HEAD / OPTIONS is refused with 403 `e2e_read_only` before the route runs: no
  sentence apply, no A10b-1 invitation, no A10b-2 view-as, no assignment change, nothing else. The route checks refuse
  it outright as a third layer. `/auth/verify-admin` returns `customer_success`, so the BFF opens the desk pages.
- **Synthetic tenants only in its book:** `PUT /admin/tenants/{id}/assignments/{staff}` answers 409 for a Dev-only E2E
  staff row (A10b or A10d) on a tenant that is not synthetic (`shared.tenants.is_canary IS TRUE` and not the pilot,
  the A10b-1 rule), before any row or audit write. The book therefore never holds a real tenant or the pilot, and the
  identity's reads stay on synthetic data.
- **Mailbox:** a third recipient of the A10b rule `e2e-cognito-admin` (dev only), so its codes land under
  `inbound-admin/`, which only the MFA admin role reads; it is never a recipient of `e2e-cognito` (the CI-readable
  `inbound/`).
- **Exposure.** Code readers: the MFA admin role and whoever controls mail for `e2e-mail.lumiguides.it.com` (A10's
  domain dependency applies: losing it removes every E2E address at once). What a code yields: the customer_success
  **reads** of the synthetic tenants in its book on Dev (Tenant 360, members, the Content quality lists of its book,
  the CRM desk reads CIS scopes). No write anywhere.
- **Cross-app:** no `booking-*` group, so Booking answers `no_booking_role`; the CIS to Booking bridge mints only from
  password sessions (A11). AA-Partner `/crm/ops/v1` accepts `cis-customer_success` as a desk caller whose reads CIS
  scopes (`tenant.membership.v1` staff-scope); the CRM flags this identity `Caller.e2e_no_write` (deliberately not
  `e2e_read_only`, which would open the A10b-1 invitation path), refuses it outside dev / test / local, and refuses the
  studio-invitation relay (its one reachable write) and every `crm-platform-admin` write with 403 `e2e_read_only`.
- **Created through the directory:** an S3-mediated ECS exec script on the CIS API calls `staff_directory.create_staff`
  with `role="customer_success"`, `booking_role=None`, no CRM roles, `send_invite=False`, the active owner row as the
  audited actor (`staff.created`), after the Infra trigger is applied. Then an admin assigns ONE synthetic tenant to it
  (the route above). `AdminCreateUser` is SUPPRESS with no password, so the A8 alarm does not fire.
- **Reconcile:** listed under the known E2E exceptions on Dev (clause `ADR 0006a A10d`), not counted as drift.
- **Detection:** `workforce_e2e_test_token_issued` (with `email`), `staff_identity_e2e_read_only`
  (`allowlisted_writes=false`), `staff_bearer_refused reason=e2e_read_only`, `tenant_assignment_e2e_refused`, AA-Partner
  `route_guard_e2e_cis_cs_refused` and `studio_invitation_e2e_no_write_refused`.
- **Used only by the agent, locally**, with the MFA admin role reading the code (`E2ECS=1`, no workflow sets it). Never
  CI.
- **Removal (end of project code, with A10 / A10a / A10b / A10c):** directory disable + global sign-out; delete the row
  and its assignments (DRY RUN procedure) and the Cognito user (console); the restore-247 migration (A10 step 3, which
  RAISEs while a row still uses an E2E address); drop the CIS constants and the `e2e_allowlisted_writes` split with the
  rest of `api/core/e2e_staff.py`, the assignment guard, the trigger entry, the receipt-rule recipient and the AA-Partner
  `E2E_CIS_CS_EMAIL` rule (`Caller.e2e_no_write`); Terraform Apply; a closing line here. Faster stop on Dev: disable the
  user. The full end-of-project removal list is therefore A10, A10a, A10b (with A10b-1, A10b-2, A10b-3, A10b-4 and A10b-5), A10c, A10d
  and A10e (with A10e-1 to A10e-14) (AA-1054).

#### A10e. Dev-only write-capable AA-Booking E2E addresses (12/11/2026, S278, AA-1087)

- **Decision (tech lead, S278; system audit gap B2; independent review before merge):** the synthetic pilot rehearsal
  must prove the Booking staff steps through the browser, and the A10a Booking E2E user is read-only (every POST is
  403, including dry runs). Three more WORKFORCE identities, Dev only, each with exactly one group:
  `e2e-booking-staff@e2e-mail.lumiguides.it.com` (`booking-sales`), `e2e-booking-maker@…` and
  `e2e-booking-checker@…` (both `booking-finance`). A10a is not widened: its codes sit in the CI-readable `inbound/`.
- **Groups (trigger):** three more entries of the Dev-only map of A10b (`workforce.E2E_DEV_ONLY_TEST_STAFF`), behind
  the same `E2E_DEV_ONLY_STAFF_ENABLED` flag (exactly `"true"` on dev only, a Terraform precondition elsewhere). Any
  other group set denies the token; same ASCII-only exact lookup. The maker and the checker share one tuple on purpose:
  AA-Booking separates them by address.
- **Scope, enforced by AA-Booking (`backend/app/auth/e2e_staff.py`, called from `current_staff`):**
  - **Dev only:** the process `ENVIRONMENT` must be exactly `dev`, else every request of the identity, reads included,
    is 403 `e2e_not_allowed_here` before any DB access.
  - **Exact groups:** else 403 `e2e_scope`.
  - **Its own writes only** (before any DB access, else 403 `e2e_read_only`): staff — POST
    `/booking/supplier-bookings/{id}/request` and `/confirm`; maker — POST `/booking/agency-invoices/{ref}/payments`;
    checker — POST `/booking/agency-payments/{id}/approve` and `/reject`. The maker never approves, the checker never
    records (and the `agency_payment_maker_checker_chk` CHECK refuses an approve by the recorder anyway).
  - **Synthetic agencies only:** an allowed write is refused 403 `e2e_synthetic_only`, before the staff row is synced
    or the route runs, unless the record (supplier booking -> trip case `party_tenant_id`; invoice; payment ->
    invoice) belongs to an agency whose `catalog.v_tenant_account_v1.is_synthetic` is true (CIS 401, contract
    tenant.entitlements.v1 1.6: `is_canary IS TRUE` and not the pilot, the A10b-1 rule). A record of no agency (a B2C
    case, a departure-owned supplier booking), an unknown id, a missing column or a database error count as real.
  - Reads keep the role's permissions (`sales`, `finance`), like A10a's admin reads.
- **Mailbox:** recipients of the A10b rule `e2e-cognito-admin` (dev only), so the codes land under `inbound-admin/`,
  which only the MFA admin role reads; never recipients of `e2e-cognito`.
- **Created outside the CIS directory,** like A10a / A10c: AA-CIS-Infra `tools/identity/crm_dev_identity.py
  e2e-booking-writers --apply` (AdminCreateUser SUPPRESS, `email_verified=true`, no password, exact groups; refuses a
  user in any other group). No secret: sign-in is the email code. The first sign-in creates each one's
  `booking.staff_users` row. The CIS staff directory reconcile (AA-816) lists each one under `known_e2e_exceptions`,
  not as drift, on Dev only and only with its exact group, as it does A10a / A10c.
- **Exposure.** Code readers: the MFA admin role and whoever controls mail for `e2e-mail.lumiguides.it.com` (A10's
  domain dependency). What a code yields: the role's reads of Dev Booking data and at most the writes above, on
  synthetic agencies only. A CIS admin who marks a real tenant `is_canary` widens the scope (the A10b-1 trust).
- **Audit and detection:** the routes run unchanged, so `booking.audit_logs` names the identity's staff key
  (`cog:<sub>`) as the actor; `workforce_e2e_test_token_issued`, Booking `booking_e2e_writer_refused identity=…
  reason=…` and `booking_e2e_write_allowed`.
- **Used only by the agent, locally** (AA-Booking Playwright project `e2e-writers`, `BOOKING_E2E_WRITERS=1`, dry run
  `BOOKING_E2E_WRITERS_DRY_RUN=1`; a unit test keeps every workflow from setting the switch). Never CI.
- **Removal (AA-1054, with A10 / A10a / A10b / A10c / A10d):** delete the three Cognito users; drop the trigger entries,
  the mailbox recipients and the `e2e-booking-writers` command (AA-CIS-Infra), Terraform Apply; drop
  `app/auth/e2e_staff.py` and its call (AA-Booking); drop the three A10e entries of the CIS staff directory reconcile
  (`KNOWN_E2E_STAFF` in `services/staff_reconcile.py` and their constants in `api/core/e2e_staff.py`, AA-CIS-App);
  deactivate the three staff rows; a closing line here. Faster stop on Dev: disable a user, or clear `is_canary` on
  the synthetic tenants. With A10e-1: its departure-cancel write and grant, AA-Booking `app/e2e_fixtures.py`, AA-CIS-App
  `services/tenant_account/e2e_fixtures.py` and the provisioning saga's `tenant_id` create field.

##### A10e-1. Amendment: the staff address cancels a synthetic departure (12/11/2026, S278, AA-1087 / AA-1070)

- **Decision (tech lead, S278: make the live E2E write checks runnable on Dev by fixing the system; designed by the
  orchestrated lane l18 under the dev-phase merge rule, independent review before merge because it widens auth):**
  the crm-13 check (AA cancels a departure, the agency CRM opens its `crm.aa_cancel_case`) needs one identity that may
  cancel a departure, and no A10 identity could (the S278 live verify: PATCH departure 403 `e2e_read_only`). The A10e
  staff address `e2e-booking-staff@` gets one more write:
  - PATCH `/booking/catalog/departures/{departure_id}` with a body of exactly `{"status": "cancelled"}`.
- **Scope, enforced by AA-Booking (`backend/app/auth/e2e_staff.py`, called from `current_staff`), on top of A10e:**
  - **Fixed body** (`BODY_RULES`): any other body (a capacity, a rule, another status, an extra key) is 403
    `e2e_read_only` before any DB access.
  - **Seeded, synthetic departure** (`DEPARTURE_SYNTHETIC_SQL`): the A10e staff address itself created the departure
    (`booking.departures.created_by` is its staff key: only the fixture seeder below makes such departures, so no
    catalogue departure staff made is in scope), at least one agency hold line is on it, and every agency tied to it in
    any departure-scoped table is synthetic in CIS (`catalog.v_tenant_account_v1.is_synthetic`, the A10b-1 rule): hold
    lines (any hold status), allotments (`booking.departure_allotments`, any state: a cancel ends every open one,
    pending included) and departure fees (`booking.departure_fees`, any status). A catalogue departure, an empty one,
    one a real agency has a hold, an allotment or a fee on, an unknown id, a missing column or a DB error: 403
    `e2e_synthetic_only`, before the staff row sync or the route.
  - **Route-scoped grant:** cancelling a departure needs `trip_plan.write` (admin, contracting), which the address's
    `sales` role lacks. Only after every check above passed does that one request hold `trip_plan.write`
    (`E2EWriter.grants` -> `Staff.e2e_grants`, never stored); no other request of the address, and no other address,
    holds it. A unit test pins it as the only grant.
- **Alternatives not taken:** a fourth address in `booking-contracting` (an Infra trigger entry, a Cognito user, the
  CIS reconcile list and a Terraform Apply for one write; contracting also holds pricing and bill approval) or moving
  the staff address to contracting (the same extra rights on every request).
- **Exposure added.** Whoever reads an A10e code can cancel a Dev departure that the seeder made and that only
  synthetic agencies have anything on (seats, allotments, fees): the cancel ends those allotments and fans
  `departure.cancelled` out to the agencies holding seats (their CRM opens a case, Booking charges no fee). No real
  agency's seats, allotment or fee, no pilot, no shared catalogue departure, no capacity or rule change.
- **Audit:** the route runs unchanged: `booking.audit_logs` row `departure.updated` with the address's staff key as
  actor; `booking_e2e_write_allowed identity=booking_staff`; refusals `booking_e2e_writer_refused reason=body /
  not_synthetic / not_allowlisted`.
- **Fixtures (no hand rows):** AA-Booking `python -m app.e2e_fixtures` (Dev only, DRY RUN first; default agency the
  CRM's E2E agency) makes per run a departure, that agency's booking on it, a pending supplier booking and an issued
  invoice through the services, as the A10e staff address; AA-CIS-App `python -m services.tenant_account.e2e_fixtures` registers the CRM E2E agency as a synthetic CIS
  tenant under its own id (tenant provisioning saga, Dev `demo` only) and opens a subject gate flag on a synthetic
  tenant by running the real gate. Both temporary like A10e.
- **Revoke (any time):** drop `DEPARTURE_CANCEL` from the staff writer, `BODY_RULES` and its grant, update the guard
  test, deploy; faster on Dev: disable the user. The A10e removal list (AA-1054) covers this, plus the two fixture
  modules and the saga's `tenant_id` field.

##### A10e-2. Amendment: a pricing maker / checker pair for the synthetic price check (14/11/2026, S279, AA-1091)

- **Decision (tech lead, S279: run the AA-1091 live check on Dev with SYNTHETIC prices and E2E identities, option G1
  of the AA-1091 runbook "identity gate"; designed by the orchestrated lane l29 under the dev-phase merge rule,
  independent review before merge because it widens auth):** the AA-1091 Done-when is signed in as a customer-service
  member holding only the "Pricing team" preset (CIS `customer_success` + Booking `contracting`), and price versions
  need a second person to approve. No E2E identity could do either: the directory refused any Booking grant for an E2E
  address, A10a is read-only, the A10e addresses are `booking-sales` / `booking-finance`. Two identities, Dev only:
  - **Maker:** the A10d address `e2e-cis-cs@e2e-mail.lumiguides.it.com` once an owner gives it the preset on the CIS
    Staff page (one audited `roles_changed` row). Its groups are then exactly `cis-customer_success` +
    `booking-contracting`. Its CIS session is unchanged (A10d: read-only, no write allow-list).
  - **Checker:** a new address `e2e-booking-pricing-checker@e2e-mail.lumiguides.it.com`, exactly
    `booking-contracting`, never in the CIS directory (like A10e).
- **Groups (trigger):** the checker is one more entry of the Dev-only map (`workforce.E2E_DEV_ONLY_TEST_STAFF`); the
  A10d address may hold exactly its own set or exactly the preset's pair (`E2E_DEV_ONLY_EXTRA_GROUP_SETS`, behind the
  same `E2E_DEV_ONLY_STAFF_ENABLED` flag), so it keeps signing in after the preset is removed. Any other set denies the
  token.
- **Directory (CIS):** `require_e2e_test_scope` lets the A10d address hold the one Booking grant `contracting`, only
  where `ENVIRONMENT` is exactly `dev` (`api/core/e2e_staff.e2e_booking_role_allowed`); every other E2E address keeps
  "no Booking role", and any other Booking role for A10d stays 400 `e2e_test_scope`. No migration: CIS 378's CHECK
  constrains `shared.admin_users` (address, CIS role, owner, password) and the preset keeps the CIS role
  `customer_success`; the Booking grant is a `shared.staff_app_grant` row, which carries no E2E rule. The reconcile
  lists both identities as known E2E exceptions (the checker under clause `ADR 0006a A10e-2`).
- **Scope, enforced by AA-Booking (`backend/app/auth/e2e_staff.py`, called from `current_staff`), on top of A10e**
  (Dev only, exact groups, its own writes only, all before any DB access):
  - **Maker writes:** PUT `/booking/catalog/trip-plans/{source_id}/components`; POST `/booking/catalog/price-import`
    (DRY RUN and import); POST `/booking/catalog/price-workbench/actions` with a body of exactly `{"action":
    "make_sellable" | "make_not_sellable", "tour_keys": [...]}`; PUT `/booking/catalog/price-versions/{id}` and POST
    its `/submit` and `/withdraw`; POST `/approve` and `/reject`, which reach only the maker's own versions, so the
    service refuses them (403 `maker_checker`) and the live probe exercises that rule.
  - **Checker writes:** POST `/booking/catalog/price-versions/{id}/approve`, `/reject` and `/withdraw`.
  - **Synthetic plans only** (403 `e2e_synthetic_only`, before the staff row sync or the route): the writes touch trip
    plans, so "synthetic" is per plan: no agency that CIS does not mark synthetic has a quote line on the plan, a hold
    line, an allotment or a departure fee on one of its departures. A price version also needs the E2E maker as its
    creator, so the checker never decides a real staff member's version. The workbench body's tour keys are checked
    in one query. The workbook import is checked inside the route (the guard cannot parse a workbook): every tour key
    of the parsed file must be a known synthetic plan, and a file with a Departures row is 403 `e2e_read_only`, before
    the DRY RUN preview or any write.
  - No route-scoped grant: `contracting` already holds `trip_plan.write` and `price_version.*`; the allow-list is what
    limits them. Reads keep the `contracting` permissions.
- **Exposure added.** Whoever reads a code of the pair can, on Dev, save components, import hand prices as draft
  versions, approve them as the second person and switch sellable, on plans no real agency has used. Prices are
  catalogue-wide while published: every agency tariff and the TripPlanner "From $X" show the synthetic seasons of those
  tours until the versions are withdrawn (the runbook withdraws them and switches sellable back at cleanup). Writes stay
  maker-checker: the maker never approves.
- **Mailbox:** the checker is a recipient of the A10b rule `e2e-cognito-admin` (codes under `inbound-admin/`, MFA admin
  role only); A10d already is.
- **Audit and detection:** the routes run unchanged (`booking.audit_logs` names each identity's staff key); CIS
  `roles_changed` with `details.preset` for the grant; `workforce_e2e_test_token_issued`; Booking
  `booking_e2e_writer_refused identity=pricing_maker|pricing_checker reason=…` and `booking_e2e_write_allowed`.
- **Used only by the agent, locally** (the AA-1091 runbook scripts), never CI.
- **Revoke and removal:** after the check the owner removes the grant (`PATCH /admin/platform/staff/{id}/roles
  {"booking_role": null}`; the CIS role stays `customer_success`). Removed with the A10 family (AA-1054): delete the
  checker's Cognito user; drop the trigger entry, the extra group set, the recipient and its `e2e-booking-writers` row
  (AA-CIS-Infra), Terraform Apply; drop the Booking-role exception and the reconcile entry (AA-CIS-App); drop the two
  writers, the plan / version SQL and the import check (AA-Booking); deactivate the staff rows; a closing line here.
  Faster stop on Dev: remove the grant, or disable the checker.

##### A10e-3. Amendment: the pricing pair loads a synthetic supplier for the price check (14/11/2026, S280, AA-1091)

- **Status:** Accepted (14/11/2026, tech lead, S280), together with the content-draft spend of about 0.42 USD (at most 14
  synthetic supply records).

- **Decision (tech lead, 14/11/2026, S280; designed by the orchestrated lane aa1091sup under the dev-phase merge
  rule, independent review before merge because it widens auth):** the S280 facts showed the A10e-2 run cannot start:
  of 892 Booking trip plans on Dev, 890 have no components and no supplier rate matches the CIS itineraries (component
  suggestions of every probed tour: 0 suggested). Only 2 plans are rate-complete: the rehearsal's Tour X (excluded from
  the check) and one Okinawa tour (all its items rated, not sellable: a usable spare). The check needs at least 3
  rate-complete tours plus one tour whose suggestions are all rated. Supplier rates exist only through the supply routes and
  the contract maker-checker, which the pair could not reach (403 `e2e_read_only`). Creating the synthetic data through
  the product is part of the check (lesson S278).
- **Scope, enforced by AA-Booking (`backend/app/auth/e2e_staff.py`), on top of A10e-2** (Dev only, exact groups, all
  before any DB access):
  - **Maker writes:** POST `/booking/suppliers` with a body of only `company_name` (starting `SYNTHETIC`),
    `categories`, `country_code`, `destination_id`; POST `/booking/hotels` and `/booking/services` (marked name or
    title, facts only: destination, country, type, unit, the CIS `source_id` of a service; never a contact, address,
    note, link or photo) and POST `/booking/hotels/{ref}/room-types` (name, occupancy, beds); POST
    `/booking/suppliers/{ref}/rate-sheets` (DRY RUN and import: one draft contract, the maker is its maker); POST
    `…/deactivate` of the supplier, its hotels and services (no reason body); PATCH `/booking/contracts/{id}` with
    exactly `{"status": "published" | "expired"}` (the service refuses to publish the maker's own draft: 403
    `maker_checker`, backed by the bk-008 CHECK).
  - **Checker writes:** PATCH `/booking/contracts/{id}` with exactly `{"status": "published" | "expired"}`.
  - **Synthetic supply only** (403 `e2e_synthetic_only`, before the staff row sync or the route): a supplier is
    synthetic only when the E2E maker created it and its name still starts with `SYNTHETIC`; its hotels, services and
    contracts follow it; a hotel or service create is checked by the supplier its body names. The supplier create has
    no record to check: its body check is the whole check.
- **Exposure added.** Whoever reads a code of the pair can, on Dev, create marked suppliers, hotels and services,
  load and publish their rates (still two people), and deactivate them. While active, a synthetic hotel is a suggestion
  candidate for every tour that overnights at its CIS destination, and its rates price any plan that uses it; each new
  hotel or service also queues one CIS supply-content LLM draft (capped by CIS at 20 calls and $1.00 a day, never
  published without a human). The runbook keeps the record count small and deactivates everything at cleanup.
- **Audit and detection:** unchanged routes and audit rows (`supplier.created`, `hotel.created`, `service.created`,
  `supplier_contract.published` naming each identity); `booking_e2e_write_allowed … new_record=true` for the supplier
  create.
- **Revoke and removal:** drop the nine maker writes, the checker's contract write, the supply SQL and body checks;
  removed with A10e-2 (AA-1054). Synthetic records are never deleted (Booking keeps supply rows); they stay inactive.

##### A10e-4. Amendment: the pricing maker imports synthetic activities for the add-on check (24/11/2026, S289, AA-1151)

- **Status:** Accepted under the dev-phase merge rule (24/11/2026, S289, orchestrated lane b-1151; it widens auth, so
  an independent review runs before merge). Recorded for the tech lead.
- **Decision:** the add-on Done-when ("import 5 activities, a second person publishes") must run with agent
  identities on Dev. The activity catalogue import (POST `/booking/suppliers/{ref}/activity-sheets`, DRY RUN and
  import: one activity service, one draft add-on offer and its rates per row, in one draft contract) was on no
  allow-list, so the pricing pair got 403 `e2e_read_only`. The E2E owner (A10h) cannot be both maker and publisher:
  it is never the business owner, so its own publish is 403 `maker_checker`.
- **Scope, enforced by AA-Booking (`backend/app/auth/e2e_staff.py`), on top of A10e-3:** one more maker write, the
  activity import, on the maker's synthetic supplier only (checked from the path like the rate sheet, 403
  `e2e_synthetic_only`). The route then checks the parsed file before any preview or write: at most 5 rows (the
  Done-when count), every activity title starts with `SYNTHETIC` and no row has inclusions text, else 403
  `e2e_read_only`. The other columns (the text after the mark, season, the contract block) stay free text, as in the
  A10e-3 rate sheet. No offer write is added: the checker publishes the draft contract (A10e-3) and the E2E owner
  (A10h), who wrote none of it, publishes the offers.
- **Exposure added.** Whoever reads the maker's code can, on Dev, create marked activity services and draft add-ons
  under the synthetic supplier; nothing sells until two other people publish the contract and each offer. Two side
  effects: (1) each new service queues one paid CIS `supply_content_draft` job (the free text after the mark reaches
  its prompt) and counts against the CIS daily draft cap; the 5-row cap bounds one import to about 5 drafts, and
  repeated imports are bounded by that daily cap (real drafts that day can end `stopped_budget`), so the agent runs
  the import once per check. (2) A published synthetic offer appears in `booking.v_place_addons` at a real CIS place,
  which the `tripplanner` role reads; the offer's title carries the mark, and the agent retires it after the check.
- **Revoke and removal:** drop the write, its SQL entry and the route check; removed with A10e-2 (AA-1054).

##### A10e-5. Amendment: the pricing maker links a second synthetic supplier and quotes a synthetic hotel (24/11/2026, S289, AA-1153)

- **Status:** Accepted (24/11/2026, tech lead, S289: "support the hotel-contract live check"); designed by the
  orchestrated lane h-1158-owner-approve under the dev-phase merge rule. It widens auth, so an independent review runs
  before merge.
- **Decision:** the hotel-contract Done-when ("one hotel with contracts from 2 suppliers; a 3-night half-board quote
  for 2 adults and a 7-year-old matches the cost") must run with agent identities on Dev. Two steps were on no
  allow-list: linking a hotel to a second supplier (POST `/booking/hotels/{ref}/suppliers`) and the quote. The agency
  quote API takes an agency machine token, which no staff identity holds; the staff path to the same quote is the B2B
  desk entry (POST `/booking/b2b-desk/entries`: quote, hold and confirm for a chosen agency), which needs
  `b2b_desk.book` (admin, sales), not held by the maker's `contracting` role.
- **Scope, enforced by AA-Booking on top of A10e-3** (Dev only, exact groups, all before the staff row sync or the
  route; allow-list in `backend/app/auth/e2e_staff.py`, body checks in `e2e_staff_bodies.py`, record checks in
  `e2e_staff_supply.py`):
  - **Hotel link (maker only):** body exactly `supplier_id`, optionally `supplier_hotel_code` and `is_preferred` (else
    403 `e2e_read_only`). The hotel from the path and the supplier from the body must both be the maker's synthetic
    supply (created by the maker, name still starting `SYNTHETIC`), else 403 `e2e_synthetic_only`.
  - **Desk entry (maker only):** body exactly `partner_id`, `agency_ref`, `currency`, `lines`; the agency reference
    starts `SYNTHETIC`; no price override; every line a room line (`rt:<room type>`) with no departure and no room's own
    room type (else 403 `e2e_read_only`). The agency must be synthetic in CIS
    (`catalog.v_tenant_account_v1.is_synthetic`, the A10b-1 rule) and every room type must sit on a hotel of the maker's synthetic supplier all of whose supplier
    links, active or not, are to synthetic suppliers, so no real supplier's rate prices the quote and no real supplier
    is booked (one query; an unknown id, a malformed id or a database error count as real: 403 `e2e_synthetic_only`).
  - **Route-scoped grant:** only after every check passed does that one request hold `b2b_desk.book` (the A10e-1
    mechanism, `E2EWriter.grants`); no other request or identity holds it. The checker gets neither write.
- **Exposure added.** Whoever reads the maker's code can, on Dev, link the maker's synthetic hotels to its synthetic
  suppliers (and mark one preferred), and book those hotels' rooms for a synthetic agency: a quote, a hold and a
  confirmed B2B booking (a trip case with the agency reference) that the agency's CRM imports (`booking.created_by_aa`).
  No real agency, supplier, hotel, rate or customer is reachable; no price override.
- **Audit and detection:** unchanged routes and audit rows (`hotel.supplier_linked`, `b2b_desk_booking.entered`,
  each naming the identity's staff key); `booking_e2e_write_allowed identity=pricing_maker route=…`, refusals
  `booking_e2e_writer_refused … reason=body | not_synthetic`.
- **Revoke and removal:** drop the two writes, their body checks, the record checks and the grant, update the
  allow-list test (`tests/unit/test_aa1087_e2e_writers.py`), deploy; faster on Dev: disable the maker or clear
  `is_canary` on the synthetic tenants. Removed with A10e-2 (AA-1054). The synthetic booking stays as Dev data (the
  agent cancels it at cleanup through the desk as an administrator).

##### A10e-6. Amendment: the pricing checker decides the E2E owner's band changes; the pair enters and approves synthetic supplier bills (24/11/2026, S290, AA-1175 / AA-1158)

- **Status:** Accepted (24/11/2026, tech lead, S290: close-out decisions D2(b) and D3(a), "the smallest fix");
  designed by the orchestrated lane e-e2e-a10e6 under the dev-phase merge rule. It widens auth, so an independent review
  runs before merge.
- **Why.** Two live checks could not run with agent identities on Dev:
  - **AA-1175 (group-size bands).** A Pricing › Policy change needs a second person (bk-050: the approver is never the
    maker, 403 `own_row`). The E2E owner (A10h) may only be the maker (D6), and no Pricing › Policy route was on any E2E
    writer allow-list, so the pricing checker got 403 `e2e_read_only`. Each band change waited for the tech lead.
  - **AA-1158 (supplier payouts).** The payout rules need three people: the bill's maker, its approver, and a payer who
    is neither (`payout.write` is admin only, and the bank-lock refusal is checked last, so only a third person reaches
    it). The agent had one admin (the E2E owner); entering and approving a bill was on no allow-list.
- **Scope, enforced by AA-Booking on top of A10e-3** (Dev only, exact groups, all before the staff row sync or the
  route; allow-list in `backend/app/auth/e2e_staff.py`, body checks in `e2e_staff_bodies.py`, record checks in
  `e2e_staff_finance.py`):
  - **Policy decision (checker only):** POST `/booking/pricing/policy/{version_id}/approve` (no body) and `/reject`
    (body exactly a `reason` that starts `SYNTHETIC`), only when the version is of the parameter `price_pax_bands` and
    its maker is the E2E owner's staff row (A10h). Another parameter, a band change of a real person or of any other
    identity, an unknown id or a database error: 403 `e2e_synthetic_only`. Propose, submit, withdraw and discard stay
    403 `e2e_read_only` for both identities, and the maker decides nothing.
  - **Bill entry (maker only):** POST `/booking/supplier-bills`, body: a bill number that starts `SYNTHETIC`, a trip
    case, no departure, no notes text, lines of exactly a supplier booking and an amount (else 403 `e2e_read_only`). The
    supplier must be the maker's synthetic supplier (created by the maker, name still starting `SYNTHETIC`, the A10e-3
    rule) and the trip case a case of an agency CIS marks synthetic (`catalog.v_tenant_account_v1.is_synthetic`, the
    A10b-1 rule; by UUID or `TC-` code), else 403 `e2e_synthetic_only`. The lines need no guard of their own: the bk-045
    trigger refuses a line whose supplier booking is of another supplier or another trip case than the bill.
  - **Bill approval (checker only):** POST `/booking/supplier-bills/{bill}/approve` (no body), only for a bill the maker
    entered and last edited (`created_by` and `facts_edited_by`), of the maker's synthetic supplier, on a synthetic
    agency's trip case (by UUID or `BIL-` code), else 403 `e2e_synthetic_only`.
  - Bill edit, cancel, payouts and payout void stay 403 `e2e_read_only` for both identities. No route-scoped grant:
    `contracting` already holds `bill.write`, `bill.approve` and `pricing_policy.approve` (the approver permission of
    the `pricing` group that `price_pax_bands` belongs to). The services keep their own maker-checker refusals.
- **Exposure added.** Whoever reads the checker's code can, on Dev, approve or reject a pending group-size band change
  that the E2E owner proposed. An approved change reprices every Dev plan with components at the next recompute, so
  the close-out run restores the earlier bands right after (a second owner proposal, approved the same way). Whoever
  reads the maker's code can enter received bills for the synthetic supplier on a synthetic agency's case, and the
  checker can approve them. No identity of the pair can pay a bill, and no real supplier, agency, bill or policy
  parameter is reachable.
- **Audit and detection:** unchanged routes and audit rows (`pricing_policy.approved` / `.rejected`,
  `supplier_bill.created`, the bill approval row, each naming the identity's staff key); `booking_e2e_write_allowed
  identity=pricing_checker|pricing_maker route=…`, refusals `booking_e2e_writer_refused … reason=body | not_synthetic
  | not_allowlisted`.
- **When it is removed.** Removed at go-live with the A10 family (AA-1054): drop the four writes, their body checks,
  `e2e_staff_finance.py` and the tests (`tests/unit/test_aa1087_e2e_writers.py` lists them), deploy. Faster stop on
  Dev: remove the "Pricing team" preset from the maker, disable the checker, or clear `is_canary` on the synthetic
  tenants. The synthetic bills stay as Dev data (approved, unpaid).

##### A10e-7. Amendment: the staff identity and the pricing maker record a synthetic supplier's answer (05/12/2026, S305)

- **Status:** Accepted (05/12/2026, tech lead, S305: "test the full E2E and verify it thoroughly"); built by the
  orchestrated lane l16 under the dev-phase merge rule. It widens auth, so an independent review runs before merge.
- **Why.** The full B2B pipeline E2E (quote with supplier requests, hold, a supplier answer at a new net, the final
  quote, the agency notice in the CRM, confirm or cancel) needs a supplier answer, which only staff record on the B2B
  desk. No E2E identity had that route on its allow-list, so every run waited for a person.
- **Scope, enforced by AA-Booking** (Dev only, exact groups, all before the staff row sync or the route; allow-list in
  `backend/app/auth/e2e_staff.py`, body check in `e2e_staff_bodies.py`, record check in `e2e_staff_supply.py`):
  POST `/booking/b2b-desk/supplier-requests/{ref}/answer` (id or `SR-` code) for the A10e staff identity
  (`booking-sales`) and the A10e-2 pricing maker (`contracting`). Body: the route's own fields only, a confirm with a
  `supplier_ref` starting `SYNTHETIC`, a decline with none (else 403 `e2e_read_only`). Record: the request's supplier
  is the maker's synthetic supply (created by the maker, name still starting `SYNTHETIC`, the A10e-3 rule) AND its
  agency is synthetic in CIS (`catalog.v_tenant_account_v1.is_synthetic`), one query; anything else, an unknown or
  malformed reference or a database error is 403 `e2e_synthetic_only`. No route-scoped grant (`sales` and
  `contracting` hold `b2b_desk.write`). Withdraw and remind stay 403 `e2e_read_only`.
- **Exposure added.** Whoever reads the code can, on Dev, record an answer (and so move the price of a synthetic
  agency's hold through the final quote) for the maker's synthetic supplier only. No real supplier, agency or price is
  reachable.
- **Audit and detection:** the route is unchanged: `supplier_requests.answered_by` and its audit row name the
  identity's staff key; `booking_e2e_write_allowed identity=booking_staff|pricing_maker route=…`, refusals
  `booking_e2e_writer_refused … reason=body | not_synthetic | not_allowlisted`.
- **When it is removed.** At go-live with the A10 family (AA-1054): drop the write from both allow-lists, its body and
  record checks and their tests, deploy. Faster stop on Dev: disable the identities or clear `is_canary` on the
  synthetic tenants.

##### A10e-8. Amendment: the staff identity withdraws a synthetic supplier request (06/12/2026, S306)

- **Status:** Accepted (06/12/2026, S306, lane l12 of the B2B pipeline rehearsal); built under the dev-phase merge
  rule. It widens auth, so an independent review runs before merge.
- **Why.** The rehearsal's first real run (06/12/2026) left two supplier requests of a synthetic DMC open: its
  cleanup withdrew the proposal and marked the trip Lost, which did not reach Booking, and the staff withdraw it then
  tried was 403 `e2e_read_only` (A10e-7 left withdraw out). The product now ends a hold's requests when the hold is
  released, runs out or its booking is cancelled, and the CRM releases a withdrawn version's hold, so the cleanup relies
  on that path; the staff withdraw is the fallback for requests whose hold end never reached Booking (that first run,
  or a release Booking did not answer).
- **Scope, enforced by AA-Booking** (Dev only, exact groups, all before the staff row sync or the route):
  POST `/booking/b2b-desk/supplier-requests/{ref}/withdraw` (id or `SR-` code) for the A10e staff identity
  (`booking-sales`) only, never the pricing maker. Body: none (else 403 `e2e_read_only`). Record: the A10e-7 check
  (the maker's synthetic supplier AND an agency synthetic in CIS, one query; else 403 `e2e_synthetic_only`). No
  route-scoped grant (`sales` holds `b2b_desk.write`). Remind stays 403 `e2e_read_only`.
- **Exposure added.** On Dev, whoever reads the code can cancel a supplier request of the maker's synthetic supplier on
  a synthetic agency. No real supplier, agency or request is reachable.
- **Audit and detection:** the route is unchanged: `cancelled_by` and its `supplier_request.withdrawn` audit row name
  the identity's staff key; `booking_e2e_write_allowed identity=booking_staff route=…`.
- **When it is removed.** At go-live with the A10 family (AA-1054), with A10e-7.

##### A10e-9. Amendment: the pricing maker quick-adds a synthetic DMC and saves its one-tour package price (07/12/2026, S307)

- **Status:** Accepted (07/12/2026, S307, AA-1381 live check); built under the dev-phase merge rule. It widens auth,
  so an independent review runs before merge.
- **Why.** AA-1381 (Booking #429) shipped Quick add DMC and the one-tour DMC package price form. The Dev live check
  runs them as the A10e-2 pricing maker, which got 403 `e2e_read_only` on both writes (not on its allow-list), so the
  check waited for a person.
- **Scope, enforced by AA-Booking** (Dev only, exact groups, all before the staff row sync or the route; allow-list in
  `backend/app/auth/e2e_staff.py`, body checks in `e2e_staff_bodies.py`, record check in `e2e_staff_supply.py`), for
  the pricing maker only (never the checker or another identity):
  - POST `/booking/suppliers/quick-add`. Body: exactly the route's five fields, `company_name` starting `SYNTHETIC`,
    `contact_email` on the reserved `example.invalid` domain (never delivered, never a person), `payment_terms` with
    only `basis`, `deposit_percent`, `due_days` (else 403 `e2e_read_only`). Record: a new one, as the A10e-3 supplier
    create, so the body check is the whole check. The pending DMC and its open package draft it makes are the maker's
    synthetic supply (created by the maker, marked name): its deactivate at cleanup (maker) and its activation
    (checker) follow the A10e-3 rule unchanged; the draft's publish or expire (checker) is checked as below.
  - POST `/booking/suppliers/{supplier_ref}/package-price`, `?dry_run=true` included (a rolled-back savepoint).
    Body: the route's fields with no `notes` (else 403 `e2e_read_only`). Record: the DMC of the path (UUID or a
    `SUP-` / `TEST-` code) is the maker's synthetic supply AND the body's `tour_key` is a synthetic trip plan by canonical UUID (the
    A10e-2 rule: no agency CIS does not mark synthetic has a quote line, hold line, allotment or departure fee on it)
    AND that plan has no component other than a package of the maker's synthetic supply (no other DMC's package, no
    hotel line, no non-package service). A CIS SKU, any other UUID spelling, an unknown plan, a plan another supplier
    prices, any other DMC or a database error is 403 `e2e_synthetic_only`. Stricter than the A10e-3 rate sheet import
    (supplier only) because the draft's publish relinks the tour (AA-1380: `package_rates._link` deletes the tour's
    old package component, links the new one and reprices the tour).
  - PATCH `/booking/contracts/{contract_id}` (the checker's A10e-3 status change) becomes a record check: the
    contract is the maker's synthetic supply's (A10e-3, unchanged) and, for `published` only, every tour the contract
    has a package rate for passes the same two plan rules at publish time (else 403 `e2e_synthetic_only`). That also
    covers a real DMC linking the tour after the maker's save and a `Package` / `Package grid` row of an A10e-3 rate
    sheet import, which names any tour key and is checked by supplier only (AA-1360 / AA-1379). `expired` (the
    cleanup) needs the contract only.
  No route-scoped grant (`contracting` holds `supply.write`).
- **Exposure added.** On Dev, whoever reads the code can create a pending DMC whose name starts `SYNTHETIC` with an
  `example.invalid` contact, and write package rates into such a DMC's open draft for a trip plan no real agency has
  used and no other supplier prices. Nothing goes live without the checker (activation, publish). Reachable on
  publish: a CIS catalog tour (real or test) with no agency use and no other supplier's component, which then gets a
  price from the synthetic DMC, as the A10e-2 catalogue-wide prices already can. Not reachable: a real supplier's or
  DMC's records or package links, a tour a real agency used, a real agency.
- **Audit and detection:** the routes are unchanged: the `supplier.created`, contract and rate audit rows name the
  maker's staff key; `booking_e2e_write_allowed identity=pricing_maker route=… [new_record=true]`, refusals
  `booking_e2e_writer_refused … reason=body | not_synthetic | not_allowlisted`.
- **When it is removed.** At go-live with the A10 family (AA-1054): drop the two writes from the maker's allow-list,
  their body and record checks and their tests, deploy. Faster stop on Dev: remove the "Pricing team" preset from the
  maker. The synthetic DMCs stay as Dev data (deactivated by the cleanup). The cleanup's contract expire does not
  unlink a synthetic package already linked to a tour by a publish: before reusing such a tour, find its
  `trip_plan.package_set` audit rows (actor the checker, `after.supplier_id` the synthetic DMC); publishing a real
  DMC's package for the tour replaces the link.

##### A10e-10. Amendment: the pricing pair on the price-version review sheet (12/12/2026, S312)

- **Status:** Accepted (12/12/2026, S312, the AA-1400 live check); built under the dev-phase merge rule. It widens
  auth, so an independent review runs before merge.
- **Why.** AA-1400 adds the review sheet of pending price versions (the checker approves the clean ones in one action,
  each still its own approval and audit row) and "Submit all drafts of this import file" for the maker. The Dev live
  check runs them as the A10e-2 pair, which would get 403 `e2e_read_only` on both new writes.
- **Scope, enforced by AA-Booking** (Dev only, exact groups, all before the staff row sync or the route; allow-list in
  `backend/app/auth/e2e_staff.py`, body checks in `e2e_staff_bodies.py`, record checks in `e2e_staff_pricing.py`):
  - POST `/booking/catalog/price-versions/approve-batch` for the checker, and for the maker as a probe the service
    refuses (403 `maker_checker`: a batch never approves the caller's own version, the business owner included).
    Body: exactly `{"items": [{"id", "diff_sha256"}, ...]}`, at least one item (else 403 `e2e_read_only`). Record:
    EVERY id is the E2E maker's version of a synthetic plan (the A10e-2 version rule, one query whose count must equal
    the distinct ids); one real id, an unknown id or a database error refuses the whole request (403
    `e2e_synthetic_only`).
  - POST `/booking/catalog/price-versions/{version_id}/submit-import-file` for the maker only. Body: exactly
    `{"reason": <text>}`. Record: the path's version is the maker's version of a synthetic plan AND every open draft
    of the same workbook file (same maker, `source = import`, same `source_sha256`) is on a synthetic plan.
  The reads (`GET …/review-sheet`, `GET …/{id}/import-file-drafts`) keep the identities' role permissions. No
  route-scoped grant (`contracting` holds `price_version.write` and `price_version.approve`).
- **Exposure added.** On Dev, whoever reads the code can approve several of the maker's pending versions of synthetic
  plans in one request, and submit several of the maker's import drafts of synthetic plans with one reason. Each is
  what A10e-2 already allows one at a time. Not reachable: a real person's version, a plan a real agency used.
- **Audit and detection:** the routes are unchanged: one `price_version.approved` audit row per version naming the
  checker, with `batch_id` and `batch_size`; `price_version.submitted` per draft; `booking_e2e_write_allowed
  identity=pricing_checker route=…`, refusals `booking_e2e_writer_refused … reason=body | not_synthetic |
  not_allowlisted`.
- **When it is removed.** At go-live with the A10 family (AA-1054): drop the two writes from the allow-lists, their
  body and record checks (`e2e_staff_pricing.py`) and their tests, deploy.

##### A10e-11. Amendment: the pricing maker makes and repeats a draft price version (19/12/2026, S316)

- **Status:** Accepted (tech lead 18/12/2026, confirmed 19/12/2026, S316, the AA-1446 live check); built under the
  dev-phase merge rule. It widens an agent fence, so an independent review runs before merge.
- **Why.** AA-1446 lets one price version cover up to two years and adds "Repeat for next year". Its live check (a
  synthetic two-year version made and repeated on Dev) runs as the A10e-2 maker, which got 403 `e2e_read_only` on
  both writes.
- **Scope, enforced by AA-Booking** (Dev only, exact groups, all before the staff row sync or the route; allow-list in
  `backend/app/auth/e2e_staff.py`, body check in `e2e_staff_bodies.py`), for the maker only (the checker holds
  neither):
  - POST `/booking/catalog/trip-plans/{source_id}/price-versions`. Record: the path's plan is synthetic (the A10e-2
    plan rule). Body: the route's own fields only, `copy_from` absent, `none` or `in_force` (never another version
    id); else 403 `e2e_read_only`.
  - POST `/booking/catalog/price-versions/{version_id}/repeat`. Record: the path's version is the maker's own version
    of a synthetic plan (the A10e-2 version rule). No body.
  A real plan, another person's version, an unknown record or a database error is 403 `e2e_synthetic_only`. No
  route-scoped grant (`contracting` holds `price_version.write`).
- **Exposure added.** On Dev, whoever reads the code can make draft versions of a plan no real agency used, and
  repeat the maker's own versions. Drafts only: publishing still needs the checker (A10e-2) and the service's
  maker-checker rule; the A10e-2 import write already makes such drafts. Not reachable: a plan a real agency used, a
  real person's version.
- **Audit and detection:** the routes are unchanged (`price_version.created` / `price_version.repeated` audit rows
  name the maker); `booking_e2e_write_allowed identity=pricing_maker route=…`, refusals
  `booking_e2e_writer_refused … reason=body | not_synthetic | not_allowlisted`.
- **When it is removed.** At go-live with the A10 family (AA-1054): drop the two writes from the allow-list, the body
  check and `tests/unit/test_aa1446_e2e_price_draft_repeat.py`, deploy.

##### A10e-12. Amendment: the pricing maker sets tour DMC and hotel choices on SYNTHETIC tours (21/12/2026, S318)

- **Status:** Accepted (tech lead, S317 after the session close: "approved now, no decision page, build it in S318";
  the AA-1457 live check); built under the dev-phase merge rule. It widens an agent fence, so an independent review
  runs before merge.
- **Why.** The S316 live checks of several DMCs per tour and of hotels like DMCs ran as the administrator-level E2E
  owner (A10h), because no fenced E2E identity held their writes. An unfenced administrator is wider than needed.
- **Scope, enforced by AA-Booking** (Dev only, exact groups, all before the staff row sync or the route; allow-list in
  `backend/app/auth/e2e_staff.py`, body checks in `e2e_staff_bodies.py`, record checks in `e2e_staff_tours.py`), for
  the A10e-2 maker only (every other E2E identity: 403 `e2e_read_only`):
  - PUT `/booking/pricing/tour-dmcs/{source_id}`: the path's tour is SYNTHETIC; a `supplier_id` is the maker's
    synthetic DMC.
  - PUT `/booking/pricing/tour-hotels/{source_id}`: the path's tour is SYNTHETIC.
  - PUT `/booking/pricing/tour-hotels/{source_id}/nights/{night_no}`: the path's tour is SYNTHETIC; the hotel is the
    maker's synthetic hotel, every DMC linked to it synthetic, and the room type is that hotel's.
  - PUT `/booking/pricing/partner-dmc-display` and PUT `/booking/pricing/partner-hotel-display`: the agency is
    synthetic in CIS, the override names one tour (never every tour) and that tour is SYNTHETIC; a DMC override's
    `supplier_id` is the maker's synthetic DMC.
  A **SYNTHETIC tour**: its key is a UUID in canonical form (the routes match it exactly); the A10e-2 plan rule holds
  (no real agency on it); it is priced, and only by the maker's marked synthetic supply (at least one component or
  DMC package; every component a room type of a synthetic hotel all of whose DMCs are synthetic, or a synthetic
  supplier's service; every DMC package of the tour a synthetic supplier's); its chosen DMC is none or synthetic. No
  note on any body (403 `e2e_read_only`). A real tour, agency, DMC or hotel, an unknown record or a database error is
  403 `e2e_synthetic_only`. No route-scoped grant (`contracting` holds `pricing.write`).
  - **Removals (S318, AA-1455 part B, Booking #519):** DELETE `/booking/pricing/tour-hotels/{source_id}/nights/{night_no}`,
    DELETE `/booking/pricing/partner-dmc-display/{override_id}` and DELETE `/booking/pricing/partner-hotel-display/{override_id}`
    (`TOUR_CHOICE_REMOVALS`), no body. Each checks the **stored row** as the matching PUT checks its body: the night's
    tour SYNTHETIC and its stored AA hotel synthetic with only synthetic DMCs; the override names one SYNTHETIC tour, a
    synthetic agency and (DMC override) no DMC or the maker's synthetic DMC. An unknown row, a night with no AA hotel, an
    every-tour override, a malformed id or a database error is 403 `e2e_synthetic_only`. Every other DELETE stays refused.
- **Exposure added.** On Dev, whoever reads the code can change which DMC and which hotel source agencies see for a
  tour that only the maker's synthetic supply prices, and the overrides of synthetic agencies. Not reachable: a tour a
  real supplier prices or a real agency used, a tour nothing prices yet, a real agency, a real DMC or hotel.
- **Audit and detection:** the routes are unchanged (`trip_plan.dmc_display_set`, `trip_plan.hotel_display_set`,
  `trip_plan.hotel_assigned`, `partner_dmc_display.set`, `partner_hotel_display.set` audit rows name the maker);
  `booking_e2e_write_allowed identity=pricing_maker route=…`, refusals `booking_e2e_writer_refused … reason=body |
  not_synthetic | not_allowlisted`.
- **When it is removed.** At go-live with the A10 family (AA-1054): drop the five writes and three removals from the allow-list, the body
  checks, `e2e_staff_tours.py` with its dispatch and `tests/unit/test_aa1457_e2e_tour_choices.py` /
  `tests/integration/test_aa1457_e2e_tour_choices.py`, deploy.

##### A10e-13. Amendment: simulated prices on the pilot rehearsal set, until the pilot data date (22/12/2026, S319)

- **Status:** Accepted (tech lead, 21/12/2026, S318: a narrow exception for the tours the business owner chooses for
  the pilot, AA-1471); built under the dev-phase merge rule. It changes an agent fence, so an independent review runs
  before merge.
- **Why.** The pilot rehearsal needs at least 10 sellable tours out of the 30 to 50 the business owner chooses; only a few
  SYNTHETIC tours exist, and real prices are the business owner's to enter.
- **The set.** `booking.settings` row `rehearsal_set`: trip plan ids, replaced as a whole by PUT
  `/booking/rehearsal-set` with a reason and an audit row (`rehearsal_set.updated`). `staff.admin` only: the pricing
  maker and checker never choose the plans. Plans are added on Dev only. At most `rehearsal_set_max` plans (Pricing >
  Policy, seeded 50, 1 to 100). On Dev the A10h owner session is an administrator, so an agent can write the set; it
  does so only for plans the tech lead approved, and the reason names that approval.
- **Scope, enforced by AA-Booking** for the A10e-2 maker (`backend/app/auth/e2e_staff_sql.py`, the plan's **reach**).
  Components, DMC packages and their publish, price versions (create, save, submit, repeat, approve), the workbook
  import and the workbench need a plan that is in reach:
  - every price source it has, and its operating DMC, is none or the maker's marked synthetic supply, and no price version
    of anyone else is on it, published, superseded or pending (the AA-1469 fence: a real price is never replaced and a
    rehearsal booking never reaches a real supplier); and
  - it is in the set, or it is a SYNTHETIC tour already (linked to that supply, no real agency on it).
  The items a component write or a workbook names (rooms, services, supplier codes) must be synthetic supply too.
  Anything else is 403 `e2e_synthetic_only`. The A10e-12 tour choices accept a set tour under the same supply rule.
- **Narrower than before outside the set.** Until now a tour no agency had used was open to the maker even when nothing
  priced it (A10e-2). It now needs the set. Rejecting or withdrawing the maker's own version stays possible.
- **The checker gains no write:** it still only decides the maker's versions and contracts, on plans in reach.
- **The label.** Every price the maker writes reads `simulated - rehearsal` (`simulated_label`): price versions, the
  tour's prices, the Price setup workbench and the DMC panel in the Booking admin; products, tariff rows and quote lines on
  the agency API (`booking.b2b.v1` 1.25), which still names no DMC. It is derived from who made the price, so it cannot
  be left out and does not depend on the set. A row or line that names its price version takes that version's label, and a
  quoted room or service its supplier's; a product says that the tour has a simulated price.
- **Exposure added.** On Dev, whoever reads the code and holds the maker's session can put a simulated price on a tour of
  the set that a real agency has used; that agency then sees the price with the label.
- **When it ends.** Before the pilot data date (go-live checklist GL-29): `backend/scripts/aa1471_remove_simulated_prices.py`,
  DRY RUN then `--apply`. It deletes the simulated price rows and components, withdraws the maker's versions, expires
  its suppliers' contracts, deactivates their services (Booking keeps those three as history and gives its role no
  DELETE on them) and empties the set. The code goes with the A10 family (AA-1054): the route, the setting, the reach
  rule and the label.

##### A10e-14. Amendment: a synthetic supplier bill paid by the finance maker, a synthetic case closed by the finance checker (24/12/2026, S321)

- **Status:** Accepted (tech lead, 24/12/2026, S321 13:00, option b of the AA-1364 live-proof question); built under the
  dev-phase merge rule. It widens an agent fence, so an independent review runs before merge.
- **Why.** The AA-1364 case close (Jira PR-33 step 10) must be proven live on its paid-bill branch: a completed case
  with an unpaid supplier bill cannot close, and closes once the bill is paid. No E2E identity could approve a bill the
  E2E owner (A10h) entered (A10e-6 covered only the pricing maker's bills, and the owner never self-approves), none
  could pay one without being its maker or approver (the three-person payout rule of A10e-6), and the finance pair
  held no close route.
- **Scope, enforced by AA-Booking on top of A10e and A10e-6** (Dev only, exact groups, all before the staff row sync or
  the route; allow-list in `backend/app/auth/e2e_staff.py` and `e2e_staff_routes.py`, body check in
  `e2e_staff_bodies.py`, record checks in `e2e_staff_finance.py`). Only these routes:
  - **Bill approval (pricing checker, wider record rule):** POST `/booking/supplier-bills/{bill}/approve` now also
    reaches a bill the E2E owner entered and last edited; still of the pricing maker's synthetic supplier (the A10e-3
    rule) on a trip case of an agency CIS marks synthetic. A bill another identity entered, or one whose facts two
    people wrote, stays 403 `e2e_synthetic_only`. The service still refuses the bill's maker (403 `maker_checker`).
  - **Bill payout (finance maker only):** POST `/booking/supplier-bills/{bill}/payouts`, body exactly `amount`,
    `method` `bank_transfer`, `paid_on` and a `reference` that starts `SYNTHETIC` (no note, no duplicate-reference
    override; else 403 `e2e_read_only`), only on a bill of the same rule as the approval (else 403
    `e2e_synthetic_only`). That one request holds `payout.write`, which stays admin only for every other session. The
    payer rule stays the service's and the DB's (`supplier_payouts_guard`): never the bill's creator, facts editor or
    approver, and an E2E session never self-approves, so the identity that entered or approved the bill never pays it.
    Early payout, payout void, bill edit and cancel stay 403 `e2e_read_only`.
  - **Case close (finance checker only):** POST `/booking/trip-cases/{case_ref}/close` (no body), only for a trip case
    of an agency CIS marks synthetic (the A10e-6 bill-entry case rule; by UUID or `TC-` code), else 403
    `e2e_synthetic_only`. No grant: `finance` holds `trip_case.approve_close`. Every settlement rule (bills paid, agency
    invoiced and paid, FX, the final margin) stays the close's own.
  - The pricing pair still never pays or closes; the finance pair still never enters or approves a bill.
- **Exposure added.** Whoever reads the finance maker's code can, on Dev, record a payout of an approved bill of the
  synthetic supplier on a synthetic agency's case; whoever reads the finance checker's code can close such a case once
  it is settled (a closure row is final). No real supplier, agency, bill or case is reachable.
- **Audit and detection:** unchanged routes and audit rows (the payout row and `trip_case.closed`, each naming the
  identity's staff key); `booking_e2e_write_allowed identity=finance_maker|finance_checker route=…`, refusals
  `booking_e2e_writer_refused … reason=body | not_synthetic | not_allowlisted`.
- **When it is removed.** At go-live with the A10 family (AA-1054): drop the two writes, the grant, the body check and
  the record checks with every `e2e_staff*.py` file, deploy. Faster stop on Dev: disable the finance maker or checker,
  or clear `is_canary` on the synthetic tenants. The synthetic payouts and closures stay as Dev data.

#### A10f. Dev-only CIS content_lead E2E address: the second person of content publishing (20/11/2026, S286, AA-1155)

- **Decision (tech lead, S285: D11 of the R3 permissions advisory and the AA-1155 scope "add the A10f E2E content_lead
  identity"):** a new Dev-only address `e2e-cis-content-lead@e2e-mail.lumiguides.it.com`, exactly `cis-content_lead`,
  no Booking or CRM group. It is the second person the agent needs to prove two-person content publishing (CIS 458
  switch `cis.content.publish_two_person`) without opening more writes to the A10b admin.
- **Groups (trigger):** one more entry of `workforce.E2E_DEV_ONLY_TEST_STAFF`, behind `E2E_DEV_ONLY_STAFF_ENABLED`
  (dev only); any other set denies the token. Codes in `inbound-admin/` (rule `e2e-cognito-admin`, MFA admin only).
- **Directory (CIS 462):** `admin_users_email_chk` allows the address as `content_lead`, no custom role, not an owner
  or the business owner, no password. The CIS code (AA-1155 spec task T8) adds it to the E2E roles of the directory,
  refuses it outside `ENVIRONMENT` dev and holds its writes to synthetic test tours (publish, review, the writes the
  two-person proof needs; reads stay `content_lead`).
- **As built (S287, CIS #1624):** the CIS side is read-only for now. CIS has no synthetic-tour marker, so the writes on
  synthetic test tours are not built and the address holds `content_lead` reads only. A later task adds the marker
  before the two-person publish proof runs.
- **Removal:** with the A10 family (trigger entry, recipient, CHECK branch, directory row, Cognito user).

#### A10g. Dev-only custom-role maker E2E address (20/11/2026, S286, AA-1155)

- **Decision (tech lead, S285, AA-1155 scope "one E2E maker identity that holds booking-custom, write-capable, not
  read-only"):** a new Dev-only address `e2e-custom-maker@e2e-mail.lumiguides.it.com`, exactly `cis-custom` +
  `booking-custom` (A14). It mirrors the real target person: a CIS custom "Content" role plus the Booking "Product, ops
  & accounting" role, so the Done-when of AA-1155 (200 on `/suppliers`, `/billing`, `/agency-billing`; 403 on every
  approve-class write) runs with a real session, not only CI integration tests.
- **Groups (trigger):** one entry of the Dev-only map, one exact set, no extra set. Created with AdminCreateUser +
  SUPPRESS, no password (AA-CIS-Infra `tools/identity/crm_dev_identity.py e2e-custom-maker`), so the token proof runs
  right after Terraform Apply; the CIS Staff page then links its directory row.
- **Directory (CIS 462):** `admin_users_email_chk` allows the address as `content_lead` (the `based_on` of the CIS
  custom role), with a custom role, never an owner or the business owner, no password. Its Booking grant is the
  custom code, a `shared.staff_app_grant` row.
- **Scope, enforced by the app code (AA-1155 spec tasks T6 / T8):** Booking refuses it outside `ENVIRONMENT` dev and
  on any write outside synthetic records (the A10e rule); CIS holds it to synthetic test tours. The approve-class
  refusals are what the identity proves, so no route-scoped grant is added.
- **As built (S287, Booking #294, CIS #1624):** Booking allows the maker only two writes: creating and deactivating its
  own synthetic supplier. Every approve-class write answers 403 `forbidden` from the role's capabilities before any
  record is read. That covers route gates of the approve class and the activate actions for suppliers, hotels and
  services. It also covers contract publish and stop-sale review. Live 21/11: 24 capabilities, reads 200, 13/13
  approve-class writes 403. CIS holds it to reads (no synthetic-tour marker yet, see A10f).
- **Removal:** with the A10 family (trigger entry, recipient, tool command, CHECK branch, directory row, Cognito user).

#### A10h. Dev-only E2E owner administrator for agent live checks (23/11/2026, S288, AA-1176)

- **Decision (tech lead, S288: "create an admin role like me for the three points and do it now"):** a new Dev-only
  address `e2e-owner@e2e-mail.lumiguides.it.com`, an administrator with the owner marker, so the orchestrating agent can
  run the live checks only an owner can run: the staff view-as in CIS and Booking, Platform › Compliance › Refresh,
  Staff › Add (one invite the tech lead asked for), a Booking sale exception on a synthetic plan. Every earlier E2E
  identity is read-only or not an owner. It is **never the business owner**.
- **Groups (trigger):** exactly `cis-admin` + `booking-admin`, one entry of `workforce.E2E_DEV_ONLY_TEST_STAFF` behind
  `E2E_DEV_ONLY_STAFF_ENABLED` (dev only, Terraform precondition); any other set denies the token. This is the tech
  lead's own set (S283 access review, row W2) without `crm-platform-admin`: in the CRM it is a `cis-admin` operations
  reader only. A10h-2 (S320, below) adds the one extra set with `crm-platform-admin`. Created with AdminCreateUser + SUPPRESS, no password
  (AA-CIS-Infra `tools/identity/crm_dev_identity.py e2e-owner`). Codes in `inbound-admin/` (rule `e2e-cognito-admin`),
  readable by the MFA admin role only; never a recipient of `e2e-cognito`.
- **Directory (CIS 473):** `admin_users_email_chk` allows the address as `admin`, no custom role, no password, never the
  business owner; `is_owner` is left free. The owner marker and the Booking `admin` grant are written by the reviewed
  master run-script AA-CIS-Infra `db/scripts/aa1176_e2e_owner_row.py` (DB Migrate `mode=run-script`, DRY RUN first,
  audited as `script:db-migrate-aa1176`), not by a migration seed (a seed would create an owner on every future
  environment) and not by a product route (none sets `is_owner`).
- **Not read-only, Dev only in every app.** Unlike A10b..A10g the session is a normal administrator (and owner) session
  in CIS and Booking. CIS (`api/core/staff_identity.py` rule 5f) and Booking (`app/auth/e2e_owner.py`) refuse it
  wherever `ENVIRONMENT` is not exactly `dev` (403 `e2e_not_allowed_here`, reads included), and refuse any other row or
  token shape (CIS 403 `e2e_owner_scope`, Booking 403 `e2e_scope`); the CRM (`app/auth/route_guard.py`) refuses it
  outside dev / test / local and with any other group set (403 `e2e_read_only`).
- **Administrator MFA:** CIS (`cis.platform.admin_mfa_required`), Booking (`staff_admin_mfa_required`) and the CRM
  (`crm.platform.admin_mfa_required`) exempt it, like the other Dev-only E2E identities. Reason: its e-mail code is
  readable only by the MFA admin IAM role, which is the second factor. This is the one real widening of this
  amendment; it holds only together with the Dev-only gates above.
- **Limits in code (D5):** on the CIS Staff page it never changes an owner, the business owner or its own row (403
  `e2e_owner_scope`), never sets or clears the business-owner marker, and never counts as "another active owner" (so
  the last real owner stays protected); it never approves a tenant erasure (A10b-5 rule "only a person approves an
  erasure"); in Booking it never self-approves. A real owner may disable it at any time.
- **Operating rules (D6, not enforced in code yet):** it acts on synthetic records only (synthetic tenants, synthetic
  trip plans and suppliers, the E2E mailbox), except the one invite the tech lead asked for. It may be the **maker** of
  a maker-checker flow, **never the checker** of a real person's work (CIS settings proposals, Booking price or Pricing
  › Policy versions, payments): an approval by it is not a second person. A code guard is a follow-up if wanted.
- **Recognisable:** its directory row and Booking staff row are named "E2E owner (agent, Dev only)", the run-script's
  audit rows carry `e2e_owner: true`, the CIS bearer log carries `e2e_owner`, and the CIS staff reconcile lists it as a
  known E2E identity (A10h) in the access review scope.
- **Removal:** at once, **only** Platform › Staff › Disable by a CIS owner (row inactive, AdminDisableUser, global
  sign-out; both Cognito steps must report no error). A database-only change is not a removal: Booking takes `admin`
  from the token's groups (and its own staff row), the CRM is token-only, so with the Cognito user still enabled the
  account stays an MFA-exempt Booking administrator and a CRM reader; only CIS would refuse it. The run-script's REMOVE
  mode (owner marker off, Booking grant deleted) is cleanup after Disable, never instead of it: it makes no Cognito
  call, refuses while the row is still active and prints that the Cognito user was not touched. With the A10 family
  (AA-1054): trigger entry, recipient, tool command, run-script, the CIS / Booking / CRM constants, guards and MFA
  exemptions, the spec, the row (DRY RUN) and the Cognito user, a CIS migration restoring the 462 CHECK.

#### A10h-2. The Dev-only E2E owner may also hold `crm-platform-admin` (23/12/2026, S320, AA-1467)

- **Decision (tech lead, S320, choice "give the group to the E2E owner on Dev"):** the AA-1467 rehearsal of
  `docs/ops/runbooks/pilot-agency-onboarding.md` on a synthetic tenant stopped at step 2 and step 3.2: creating the CRM
  agency and inviting its first owner answer 403 `missing_group` without `crm-platform-admin`, which only the tech lead
  held. The A10h E2E owner may now hold exactly `booking-admin` + `cis-admin` + `crm-platform-admin`, on Dev only, so
  the orchestrating agent can run the whole runbook end to end. Never on prod, never another identity.
- **Trigger:** one entry of `workforce.E2E_DEV_ONLY_EXTRA_GROUP_SETS` (AA-CIS-Infra
  `E2E_OWNER_CRM_ADMIN_TEST_STAFF_GROUPS`, same flag and precondition as A10h). The A10h set alone stays valid (the
  account signs in before the group is added and after it is removed); any other set still denies the token, and no
  other E2E address may hold `crm-platform-admin`. AA-CIS-Infra `tools/identity/crm_dev_identity.py e2e-owner` adds the
  missing group to the existing user (idempotent, Dev only). The AA-1185 admin-group alarm fires once when it does.
- **Apps:** CIS, AA-Booking and AA-Partner pin the A10h group set exactly today; each must also accept the A10h-2 set
  (and the CRM decide how far a platform-admin E2E owner reaches) before the group is added, or the E2E owner is
  refused everywhere.
- **The widening, and why it holds:** an identity whose second factor is the MFA-admin-only mailbox read, exempt from
  the administrator MFA switches, is now also CRM platform admin (agency create, owner invite, every `/crm/ops/v1`
  write) on Dev. It holds only with the A10h gates (Dev-only flag and precondition, every app's ENVIRONMENT check, the
  pilot fence A15) and the A10h operating rules (synthetic records only: here a synthetic rehearsal agency, never the
  pilot). Removal: as A10h; removing only the group returns it to A10h.

#### A10i. Dev-only Content Team E2E address: sends a synthetic tour for approval, never publishes (18/12/2026, S315, AA-1429)

- **Decision (tech lead, S315 list item AA-1429: "a Dev E2E account with the built-in Content Team role, owner-walks
  step, then Done"):** a new Dev-only address `e2e-cis-content@e2e-mail.lumiguides.it.com` with the built-in CIS role
  `content` ("Content Team": `review.act`, no `content.publish`), exactly `cis-content`, no Booking or CRM group. Since
  AA-1429 anyone without `content.publish` sends a tour for approval; the live proof needs a real session of that role
  that sends a synthetic tour and an administrator (A10h) who publishes it.
- **Why a new address, not a switched one.** A10 (`e2e@`, already `content`) is the CI Cognito sign-in account: not Dev
  only, a full session in every environment, its codes in `inbound/`, which the CI mailbox role reads, so writes on it
  would belong to anyone who can run that workflow. A10f holds `content_lead`, which publishes, and is the AA-1148
  second publisher. A10g proves the custom preset; switching it would lose that proof.
- **Groups (trigger):** one more entry of `workforce.E2E_DEV_ONLY_TEST_STAFF` behind `E2E_DEV_ONLY_STAFF_ENABLED` (dev
  only), one exact set, no extra set; any other set denies the token. It shares `cis-content` with A10 on purpose: the
  trigger and CIS key on the address. Codes in `inbound-admin/` (rule `e2e-cognito-admin`, MFA admin only), never a
  recipient of `e2e-cognito`.
- **Directory (a CIS migration of AA-1429):** `admin_users_email_chk` allows the address as `content`, no custom role,
  never an owner or the business owner, no password. The row is added by the E2E owner on Platform › Staff (the
  directory creates the Cognito user with AdminCreateUser, no password); no seed, no run-script.
- **Scope, enforced in CIS (`api/core/e2e_staff.py`):** read-only like A10d (`e2e_read_only`, 403
  `e2e_not_allowed_here` wherever `ENVIRONMENT` is not exactly `dev`) with its own two-route write allow-list,
  `E2E_CONTENT_TEAM_WRITES`: save a tour's wording draft (`PUT /admin/tours/{tour_id}/draft`) and send it for approval
  (`POST /admin/tours/{tour_id}/draft/send`). The flag that opens it (`e2e_content_team_writes`) needs the directory row
  and the token both to name the address, with role `content` and no custom role. Both routes refuse it (403
  `e2e_read_only`, before any write) unless the tour is synthetic: a hand-made tour (`raw_tours.entry_origin = 'manual'`)
  whose stored name starts with `SYNTHETIC`. Publish, discard, withdraw, the checks (a paid model call) and S1 runs stay
  refused by the cap, so its publish attempt never reaches the publish gate; the approval rule shows in the server's
  answer to that session (`publish_refusal = approval_required`). No A10b exception applies to it.
- **Walk:** `tools/uat/owner-walks.cjs` `content-save` → `publish-checks --paid` (the E2E owner) → `content-submit` →
  `content-publish-refused` → `owner-publish --paid` (the E2E owner), every write on the walk's allow-list and pinned to
  the synthetic tour it read. With `cis.content.publish_two_person` on, `owner-publish` works only when the E2E owner
  never edited the draft or its facts (else the server answers `same_person` and the step stops before the write, exit
  5): run it with the switch off, or publish as an administrator who never edited the draft.
- **Removal:** with the A10 family (trigger entry, recipient, CHECK branch by a new migration, CIS constants and
  guards, the directory row and the Cognito user).

#### A10j. Dev-only E2E business owner: adds and locks synthetic staff, never holds the marker (28/12/2026, S326, AA-1110)

- **Decision (tech lead, 28/12/2026: "a permanent test account"):** a new Dev-only address
  `e2e-business-owner@e2e-mail.lumiguides.it.com` exercises the business owner's add / lock right (A16) live. Exactly one
  account holds the business-owner marker and it stays with the real person, so no E2E session could reach the right.
- **What is widened.** The five `staff.add_lock` writes (add, lock, unlock, retry sync, resend the invitation) accept,
  besides a platform owner and the marker holder, this address on a verified Cognito session, on Dev. Nothing else.
- **What it is not.** Its directory row holds neither the owner flag nor the marker (the CHECK and the sign-in both refuse
  them). The unique index on the marker, `shared.v_staff_booking_grant` and AA-Booking do not change: Booking never sees
  a second business owner, and its staff routes do not accept a token of the CIS sign-in client.
- **Cross-app (AA-Partner must change first).** The CIS cap covers CIS only. The account's `cis-admin` token also reaches
  AA-Partner `/crm/ops/v1` directly, and the CRM caps the E2E identities by exact address. Until it knows this one, the
  account is a plain CIS admin there: `POST /crm/ops/v1/tenants/{id}/studio-invitations` would create or re-issue an
  invitation (an owner seat included) and mail it to any address. This is the A10b-1 gap for a new address. So:
  - AA-Partner recognises the address and gives it the A10d treatment: no CRM write at all (`e2e_no_write`, never
    `e2e_read_only`, which opens the A10b-1 invitation path), refused outside dev / test / local, exempt from the
    administrator MFA switch, never a studio invitee;
  - until that release runs on Dev the trigger holds the address: `E2E_BUSINESS_OWNER_ENABLED`
    (`var.identity_e2e_business_owner_enabled`, default false) must be exactly `"true"` besides
    `E2E_DEV_ONLY_STAFF_ENABLED`, or neither the user nor a token is issued;
  - order: AA-Partner live on Dev, then the switch on by its own Terraform change, then the directory row.
- **Groups (trigger):** one more entry of `workforce.E2E_DEV_ONLY_TEST_STAFF` behind `E2E_DEV_ONLY_STAFF_ENABLED` (dev
  only) and its own switch (above), exactly `cis-admin`; any other set denies the token. It shares `cis-admin` with A10b
  on purpose: the trigger and CIS key on the address. Codes in `inbound-admin/` (rule `e2e-cognito-admin`, MFA admin only),
  never a recipient of `e2e-cognito`.
- **Directory (a CIS migration of AA-1110):** `admin_users_email_chk` allows the address as `admin`, no custom role,
  never an owner or the business owner, no password. The row is added by the E2E owner (A10h) on Platform › Staff; no
  seed, no run-script.
- **Session (`api/core/e2e_staff.py`, `staff_identity.py`):** read-only like A10b (403 `e2e_not_allowed_here` wherever
  `ENVIRONMENT` is not exactly `dev`) with its own write allow-list, `E2E_ADD_LOCK_WRITES`. The flag that opens it
  (`e2e_add_lock`) needs the directory row and the token both to name the address, in the exact shape above; any other
  shape is refused 403 `e2e_business_owner_scope`. No A10b exception, no `docs.owner_read`, no view-as.
- **Same limits as the real right.** Its writes pass through the same code as the marker holder's
  (`api/services/staff_delegate.py`): the `cis.staff.delegate_roles` list, never a platform owner or itself, an
  administrator can be locked but not brought back. So the walk tests the real rules, not a copy.
- **Further limits, checked in the write's transaction on the locked row (`api/services/staff_e2e_business_owner.py`),
  before any write, Cognito call or audit row (403 `e2e_business_owner_scope`):**
  - it changes only the other read-only Dev-only E2E accounts (never the E2E owner) and synthetic staff;
  - synthetic means a display name that starts with `SYNTHETIC` **and** a `synthetic-…@adventure.asia` address. The name
    alone is not enough: the caller of an add types it, so the account could otherwise create a sign-in for a real
    colleague who is not in the directory yet;
  - an add needs such a pair and no invitation; it can never send an invitation.
- **Risk accepted.** Whoever reads its sign-in code (the MFA admin role) can lock the read-only E2E accounts, and only a
  platform owner brings `e2e-cis-admin@` back. A locked test account stops the agent's checks, never a person's work.
- **Walk:** `tools/uat/staff-add-lock-walk.cjs` `people`, then `admin-lock`; after it the E2E owner enables
  `e2e-cis-admin@`. The refusal on a real person is proven by CIS tests, never tried live.
- **Removal:** with the A10 family (trigger entry, recipient, CHECK branch by a new migration, CIS constants and
  guards, the directory row and the Cognito user, the synthetic staff rows the walk left locked).

### A11. Preview staff sign-in on one fixed host, capped at viewer (22/10/2026, S247; AA-911 D-1, AA-816 P6a)

> **Superseded by A13 (07/11/2026, S272).** The fixed Preview hosts, the Preview-only clients and the Vercel projects
> are retired. The text below is the record of what ran from S247 to S272.

Settles the Preview half of the A6 open item: previews get a Cognito sign-in instead of keeping the password form.

- **Host and client:** `aa-cis-preview.lumiguides.it.com` (a Vercel domain of `aa-cis-frontend`) is the only
  callback and sign-out URL of a Preview-only WORKFORCE client `cis-admin-preview` (AA-CIS-Infra). The production
  `cis-admin` client does not list it; break-glass stays production-only. Per-deployment `*.vercel.app` previews
  have no staff sign-in (Cognito allows no wildcard callbacks).
- **Which build uses which client:** a Vercel production build signs in with `cis-admin` on the production host
  only; a preview build with `cis-admin-preview` on the fixed host only, with its own Preview-only client secret.
  A preview build never reads the production client secret.
- **Cap:** the CIS API maps every `cis-admin-preview` token to role `viewer`, `is_owner` false, whatever its
  `cis-*` groups. Writes and admin-only reads are refused. The cap also relies on the Vercel Preview
  `ADMIN_SECRET` being the viewer-capped Preview credential (AA-816 C9).
- **Opt-in alias:** the Vercel Deploy workflow points the fixed host at a preview only on the PR label
  `preview-signin` or a dispatch from `main`.
- **Smoke split:** per-PR previews run only unauthenticated UI smoke; the signed-in smoke runs as the Cognito E2E
  user (A10 mailbox) on Production after each production deploy and, on dispatch, on the fixed Preview host
  (setup fails unless the role is `viewer`).
- **Not changed:** the CIS → Booking token bridge (`/auth/booking-token`) still mints only from an HS256 password
  session, so no Cognito session (the Preview one included) gets a Booking token. Its retirement is AA-911 P6b at
  the end of the project.

### A12. The legacy flag is off by default (cutover S2, 22/10/2026, S247; AA-816)

Supersedes the A6 values and closes its open cutover item.

- **Values:** `LEGACY_ADMIN_LOGIN_ENABLED` is off unless set to `1`, `true`, `yes` or `on` (case and spaces
  ignored). Unset, empty or a typo = off (fail closed). The API (`api/core/staff_identity.py`) and the BFF
  (`frontend/lib/staffSession.ts`) parse it the same way; a test keeps the two lists equal.
- **Where it is turned on:** nowhere. Vercel Production holds an explicit `false` (since S1) and the api task
  definition does not set it, so the code default (off) decides everywhere: the HS256 path of `/auth/verify-admin` answers 401 "Password
  sessions are switched off; sign in again", and the BFF password form and `/api/auth/login` (404) are off on every
  host.
- **Why a code default and not a Terraform env value:** a `false` only in the task definition would leave every
  other runtime (tests, a new task definition) on the old default. One reviewed code change fails closed.
- **Still not gated (unchanged from A6):** `/auth/admin-login` and `/auth/booking-token`. AA-Booking's legacy staff
  path (CIS password → booking-token) keeps working until AA-911 P6b; Booking's own Cognito sign-in
  (`booking-staff` client) is the primary way in.
- **Rollback:** revert the S2 commit (CIS #922) and deploy, or set the flag to `true` on the api task definition
  (AA-CIS-Infra) and on the Vercel target, then redeploy both. Runbook: `docs/ops/runbooks/legacy-login-flag.md`.
- **Accounts:** the legacy full-admin test accounts (`e2e-claude-code`, `e2e-claude-code-2`) are disabled; staff
  and agents sign in with Cognito only (agents through the E2E mailbox, A10).

### A13. The CIS -> Booking bridge is retired; the staff apps sign in on their own hosts (06/11/2026, S271; AA-911)

Supersedes the "not changed" line of A11 and the "still not gated" line of A12 for `/auth/booking-token`, and the
A11 Preview design as the way staff sign in outside Production.

- **Why now:** ADR 0019 d23 moves the CIS admin and the Booking admin from Vercel to one ECS task behind the shared
  ALB, on the same hosts (`aa-cis.`, `booking.`), and replaces per-PR Vercel previews with `next start` checks in CI.
  Every staff sign-in then happens on a registered host with the app's WORKFORCE client, so nothing needs the bridge.
- **Booking:** accepts the WORKFORCE issuer only (`booking-staff`, `breakglass`; roles, finance included, from the
  `booking-*` groups). A bridge token is 401. The legacy CIS password form and `/api/auth/login` are removed from the
  Booking admin; a leftover `bk_cis_session` cookie is cleared.
- **CIS:** `POST /auth/booking-token` and `GET /auth/.well-known/jwks.json` are removed (404); the signing-key secret
  `aa-cis/dev/booking-jwt-signing-key` is scheduled for deletion with a 7-day recovery window.
- **Bridge-era rows:** the three `booking.staff_users` rows keyed by a CIS id are linked to their Cognito identity or
  deactivated by a one-time DB Migrate run-script (AA-CIS-Infra `db/scripts/aa911_bridge_staff_rows.py`, DRY RUN
  first).
- **Order:** staff web cut-over (runbook `docs/ops/runbooks/staff-web-ecs-cutover.md`) -> Booking bridge off ->
  CIS routes removed -> staff rows script -> secret deletion.
- **Still open (A10 family):** the E2E mailbox exceptions stay until go-live, as decided in S265.
- **Follow-up:** the Booking endpoint tests still sign in with a test-only bridge issuer; moving them to WORKFORCE
  tokens lets the bridge profile code be deleted. **Done 29/12/2026 (S327, AA-1054):** the endpoint tests sign in with
  WORKFORCE tokens and the bridge login code is deleted from the Booking API (Booking PR 568, live on Dev). A
  bridge-style token is still 401. The shared verifier module keeps its generic `aud` profile.
- **Closing line (07/11/2026, S272, Vercel retirement; root runbook `staff-web-ecs-cutover.md` section 4):** the
  apex points at the shared ALB; the Vercel projects `aa-cis-frontend` and `aa-booking-admin`, their deploy workflows,
  the Preview hosts `aa-cis-preview.` / `booking-preview.`, the WORKFORCE clients `cis-admin-preview` /
  `booking-staff-preview` and the `aa-booking-admin.vercel.app` callback are removed. Both APIs accept no preview
  client by default (the viewer / read-only cap code stays for a client set through the env). Per-PR UI evidence is
  `Visual (next start)` in CI; the signed-in smoke runs on the production staff hosts after each `Deploy Admin Dev`.

### A14. Custom staff roles: roles as data, one combined role per person; Booking reads the grant through a CIS contract view (20/11/2026, S286, AA-1155)

Amends ADR 0006 decision 3 (one `<app>-<role>` group per role, the group is the role) and A1 (the CIS directory is
the only home of a person's Booking role and Booking reads it from the token).

- **Why:** Booking takes one built-in role from the first `booking-*` group and CIS roles are a code dict, so a person
  who does content and product, operations and accounting work cannot hold the one combined role the business needs,
  with make and read rights and no approve right. Tech lead S285: Q1 (no interim Booking `contracting` grant), Q2 =
  option A (below), Q3 (agency quote and booking rights), Q7 (CIS "Content"), Q11 (no CRM role editor).
- **Groups:** two WORKFORCE groups, `cis-custom` and `booking-custom`. A group only says "this person holds a custom
  role"; it grants nothing alone. Built-in roles keep their `<app>-<role>` groups and stay in code
  (CIS `staff_authz.ROLE_PERMS`, Booking `staff.PERMISSIONS`).
- **Roles as data:** CIS `shared.staff_role` / `shared.staff_role_capability` (CIS 462) and Booking
  `booking.staff_role` / `booking.staff_role_capability` (bk-062) hold **custom roles only**. A code matches
  `^custom_[a-z][a-z0-9_]{1,46}$`, so it never equals a built-in role. Each capability is checked against the code's
  capability set. The approve class is reserved for built-in roles and refused by the code (400) and by a table CHECK:
  `*.approve`, `supplier.activate`, `contract.publish`, `stop_sale.approve`, `payout.write`, `payment.verify`,
  `billing_config.write`, `staff.admin` (CIS: `*.approve`, `staff.write`).
  Since S286 (20/11/2026) these four are live in Booking: the AA-1150 Booking step (Booking #288: `supplier.activate`,
  `contract.publish`, `stop_sale.approve`) and spec task T4.1 (Booking #290: `pricing.approve`, `b2b_desk.approve`,
  hotel and service activate under `supplier.activate`; a maker creates inactive records and still withdraws its own
  pending rows) took every approval out of the write capabilities. The Booking resolver of `booking-custom` (T5) may now
  start; until it ships the group resolves to no role.
- **Transport (Q2 option A):** CIS publishes the key-only contract view `shared.v_staff_booking_grant(cognito_sub,
  booking_role_code, is_owner, is_business_owner)` over the active directory rows with a Cognito identity; SELECT (and
  USAGE on schema `shared`) to the `booking` role only, mirrored in AA-CIS-Infra `db/owners.yaml` `consumer_grants`
  and the isolation probe, which keeps `shared.admin_users`, `shared.staff_app_grant` and `shared.staff_role` closed to
  `booking`. Booking reads it only for a `booking-custom` holder and for the owner markers, with a 60-second cache.
  The CIS directory stays the source of truth (A1): the CIS Staff page writes the grant
  (`shared.staff_app_grant.role` = a built-in role or a Booking custom code) and Sync puts the person in
  `booking-custom`. Rejected: option B (Booking keeps `booking.staff_users.custom_role` on its own `/staff` page): two
  places to assign one person's roles. Not `catalog.*`: that schema is the content read model with its own owner role
  and recipe; this is a staff-directory contract for one consumer.
- **Reverse read:** CIS reads the Booking custom roles for its "Roles & permissions" page and the Staff page pickers
  through the key-only view `booking.v_staff_role_capability` (bk-062, `cis_app` only).
- **Business owner:** `shared.admin_users.is_business_owner`, held by at most one person (partial unique index), set
  only on the CIS Staff page by an `is_owner` user, audited. Approvals that need the business owner (AA-1158) read it
  server-side from the view, never from a request field. No `booking-business_owner` group.
- **Fail closed, for custom holders only:** a `booking-custom` / `cis-custom` holder is refused when the view, the role
  table or the role is unreadable, unknown or archived. Built-in holders never read the tables, so an outage of either
  never locks out an administrator.
- **Who edits:** Booking has a role editor (clone a built-in role, tick capabilities), `is_owner` staff only, every
  change audited before and after. CIS gets the same editor (spec task T13); S286 settings-rule audit: a business
  role must never need a code change or migration, so the earlier "no CIS editor until a second role" is withdrawn.
  The Staff page presets become editable data too (T14); only the preset guards stay in code.
  CRM staff groups have no editor (Q11) and show read-only on the matrix page.
- **E2E:** A10f (CIS `content_lead`) and A10g (the custom-role maker).
- **Order:** Infra (groups, trigger, E2E entries; Terraform Apply with MFA) -> CIS 462 + bk-062 (contract files,
  applied when every job table is idle) -> schema-reference PR -> CIS and Booking code -> hand step (the content +
  operations staff member moves to the custom roles). Spec: `.kiro/specs/AA-1155-custom-staff-roles/`.

### A15. Pilot fence: one CIS setting refuses every Dev-only E2E identity in CIS and Booking, and the E2E users are disabled on the pilot day (28/11/2026, S297; AA-1054)

Amends A10 ... A10h (every Dev-only E2E exception stays in the code until go-live; this adds the switch that turns them
all off at once).

- **Why:** tech lead S295 (sec-Q11): the Dev-only E2E identities are disabled on the day the pilot agency (ADR 0019
  d16) starts on Dev, not at go-live, behind one shared fence.
- **Switch:** the CIS platform setting `cis.platform.pilot_e2e_fence` (CIS 495; bool, default off, maker-checker,
  high impact, no env override), edited and audited on Platform › Settings. One switch for both apps, so they cannot
  disagree.
- **Who:** every row or token address of the E2E mailbox domain, any local part (A10 ... A10h, a future E2E address,
  a look-alike). Real staff never read the switch.
- **CIS:** `api/core/pilot_fence.py`; the resolver refuses such a session 403 `e2e_pilot_fence` before every other E2E
  rule, and `e2e_staff.dev_only_e2e_environment()` answers False, so the other E2E exceptions close too. The sign-in
  page shows `/login?error=pilot_fence`. Fail closed like Booking: while a task cannot read the switch (no settings
  snapshot yet or since start-up, or the stored value refused) the same identities get 403 `e2e_pilot_fence_unknown`
  and the exceptions stay closed. The academy (`/learn/v1`, the one staff token path outside the resolver) refuses
  them too.
- **Booking:** reads the value in force through the read-only contract view `catalog.v_pilot_fence_v1` (CIS 496,
  SELECT to `booking` only; the CIS 415 settings precedent, not a grant on the settings tables). Refused 403
  `e2e_pilot_fence`, or 403 `e2e_pilot_fence_unknown` when the view cannot be read (fail closed, E2E identities only).
- **Cognito:** AA-CIS-Infra `tools/identity/e2e_identity_fence.py` lists the E2E users by code (DRY RUN by default,
  no address printed) and, with `--apply`, disables and signs them out, then reads back. Pilot day only.
- **Order:** setting on, check the refusals, tool DRY RUN, `--apply`, read-back (runbook
  `docs/ops/runbooks/pilot-agency-onboarding.md`, "Pilot day"). The signed-in E2E suites are expected to fail or skip
  from then on.
- **CRM (S298, 29/11/2026):** the AA-Partner API reads the value in force over `catalog.http.v1` 1.6
  (`GET /catalog/v1/pilot-fence`, `state` on / off / unknown and the key's `cache_s`; the CRM holds no grant on any CIS
  schema) and refuses every WORKFORCE token of the E2E mailbox domain (A10b, A10c, A10d, A10h, any other local part)
  403 `e2e_pilot_fence`, or 403 `e2e_pilot_fence_unknown` while the state is unknown or CIS cannot be read (fail
  closed), right after its Dev-only lock. Real staff never read it. The Cognito disable still stops A10c too, on top of
  the CRM's own pilot exclusion (AA-1086).

### A16. The business owner may add staff, lock or unlock ordinary staff, and lock an administrator (28/12/2026, S326; AA-1110)

Amends decision 3 and section A1 (only a platform owner writes the staff directory). Approved by the tech lead on
28/12/2026. It changes nobody's account, role or marker.

- **Why:** when the tech lead is away, the business owner must be able to give a new colleague access and to stop
  access at once, without becoming a platform owner.
- **Right:** the CIS capability `staff.add_lock`. A platform owner passes it as before. The holder of the
  business-owner marker passes it on a verified Cognito session with the CIS admin role. It opens five writes: add,
  lock, unlock, retry sync and resend the invitation. A view-as, Preview or E2E session never holds the marker, and no
  custom role can hold the capability. One Dev-only test account passes it by its address, on synthetic staff only (A10j).
- **Roles she may give:** the CIS platform setting `cis.staff.delegate_roles` (`app:role` entries). Default: Content
  Lead, Content Team, Tenant Content QA, Customer Success and Support in CIS; sales and contracting in Booking;
  operations and support in the CRM.
- **Refused in code, whatever the setting says:** an administrator role of any app and every custom role; locking a
  platform owner, the break-glass row or herself; unlocking, syncing or inviting an administrator of any app or an account
  that holds a role outside the list. Such an account can be locked but only a platform owner brings it back.
- **Administrators (tech lead, 28/12/2026):** she can lock an administrator who is not a platform owner, so that a leaked
  administrator account is stopped while the tech lead is away.
- **Still platform owners only:** role changes, presets, the role editor, sign-out, reset sign-in, the business-owner
  marker and view-as.
- **Checked in the write:** her row, the target row and the setting are read again inside the transaction. A setting
  that cannot be read means no roles: no add, unlock, sync or invite. Locking does not depend on the setting.
- **She cannot widen it alone:** adding a role to the setting always needs a second administrator, also while two-person
  approval is off for other settings.
- **Cognito order for her writes:** the user is disabled, groups the directory does not grant are removed, then the user
  is enabled. A failed removal leaves the user disabled, so a leftover administrator group does not come back with an
  unlock.
- **One person, one account:** she cannot add an address with a plus sign (it reaches another account's mailbox).
- **Audit:** the same rows as a platform owner's write, with her as the actor.

## Phase 1 status (18/10/2026)

| Item | State |
|---|---|
| Phase 0 done-when (pools, email-code sign-in, no-group refusal, sign-up refusal, break-glass + alarm) | Done (`aa854-evidence.md`) |
| CIS 247, verifier, verify-admin + middleware, Cognito sign-in in the CIS admin, directory writes, reconcile job | Live on Dev |
| CIS task role grant, break-glass secret alert + policy, staff-auth custom domain + branding | Applied |
| Staff invitation email for directory-created users | In progress (follow-up) |
| Daily reconcile trigger (ops-probe Lambda path) | Follow-up (Infra one line) |
| Cutover (Stage S): every active row with an email + its own `cognito_sub`, managed-login break-glass test, principal-aware secret check (C9), `ADMIN_SECRET` rotation, flag off per A6, E2E mailbox (D2) | S1 done 19/10 (Production BFF flag off); S2 done 22/10 (flag off by default, A12). Update S248 |
| Booking Phase 2 (verifier copy, `booking-staff` sign-in, bridge retirement) | Not started |

## Consequences

- **Positive:**
  - CIS staff sign in with an email code on an Adventure Asia branded page on our own domain, with no shared
    password.
  - Offboarding is one owner action: disable, then global sign-out. The worst case is one live 15-minute
    access token.
  - Booking roles have a home in the directory before Booking reads them, and adding another app is a CHECK
    change, not a new column.
  - Break-glass is disabled at rest. Its secret is readable only by the MFA admin role, and every read, write or
    token issue alerts.
  - Roll-back stays cheap: the legacy flag, the prefix domain override, and the DB-first directory with retry.
- **Negative:**
  - Header trust and the shared admin secret remain until the cutover (C9 + rotation).
  - Two login paths coexist for the legacy-flag window (30 days after cutover, decision unchanged).
  - The reconcile job is a detective control only, and A8 remains a real gap until an alarm exists.
  - Break-glass depends on one IAM role name, so renaming that role makes the secret unreadable until the policy
    changes.
  - The apex domain depended on a Vercel project claim until S272 (an unclaimed apex A record to Vercel would have
    been a takeover risk); since the AA-911 Vercel retirement it is an alias to the shared ALB.

## Links

- `docs/adr/0006-ecosystem-identity.md` (amended ADR).
- `docs/audits/2026-10-18-S242-cognito-phase1/plan.md`, `aa854-evidence.md`, `reader-maps.md`.
- `docs/database/schema-ownership.md` (`shared.staff_app_grant` in the CIS row).
- AA-CIS-App: `CONTEXT.md` § "Staff roles and permissions"; `api/core/identity_verifier.py`,
  `api/core/identity_config.py`, `api/core/staff_identity.py`, `api/middleware/staff_bearer.py`,
  `api/services/staff_directory.py`, `services/staff_reconcile.py`, `frontend/lib/cognito.ts`,
  `api/migrations/247_admin_users_identity.sql`, `api/migrations/250_admin_users_e2e_test_email.sql` (A10),
  `api/migrations/283_admin_users_e2e_cis_admin_email.sql`, `api/core/e2e_staff.py`,
  `docs/implementation-notes/AA-816-e2e-cis-admin.md` (A10b).
- AA-CIS-Infra: `accounts/aa365/identity.tf`, `identity_alerts.tf`, `identity_iam.tf`, `identity_variables.tf`,
  `dns.tf`, `tools/identity/workforce_bootstrap.py`, `e2e_mailbox.tf` and
  `lambda_src/identity_triggers/workforce.py` (A10, A10a), `docs/implementation-notes/AA-910-booking-e2e-staff.md`
  (A10a); `e2e_mailbox.tf` rule `e2e-cognito-admin`, `docs/implementation-notes/AA-816-e2e-cis-admin.md` (A10b).
- AA-Booking: `backend/app/auth/staff.py` (A10a write cap, A11 preview cap), `frontend/e2e/SIGNED-IN-SMOKE.md` (A10a).
- A10h (AA-1176): AA-CIS-App `api/migrations/473_aa1176_admin_users_e2e_owner_email.sql`, `api/core/e2e_staff.py`,
  `api/services/staff_e2e_owner.py`, `docs/implementation-notes/AA-1176-e2e-owner.md`; AA-Booking
  `backend/app/auth/e2e_owner.py`; AA-Partner `api/app/auth/route_guard.py`; AA-CIS-Infra
  `db/scripts/aa1176_e2e_owner_row.py`, `docs/implementation-notes/AA-1176-e2e-owner.md`.
- A10e-6 (AA-1175 / AA-1158): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_bodies.py`,
  `e2e_staff_finance.py`, `docs/implementation-notes/AA-1175-e2e-a10e6.md`.
- A10e-7 (S305): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_bodies.py`, `e2e_staff_supply.py`,
  `docs/implementation-notes/AA-1355-e2e-supplier-answer.md`.
- A10e-8 (S306): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_supply.py`,
  `docs/implementation-notes/AA-1383-hold-end.md`.
- A10e-9 (S307): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_bodies.py`, `e2e_staff_supply.py`,
  `docs/implementation-notes/AA-1381.md`.
- A10e-10 (S312): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_bodies.py`, `e2e_staff_pricing.py`,
  `docs/implementation-notes/AA-1400.md`.
- A10e-11 (S316): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_bodies.py`,
  `docs/implementation-notes/AA-1446.md`.
- A10e-12 (S318): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_bodies.py`, `e2e_staff_tours.py`,
  `e2e_staff_supply.py`, `docs/implementation-notes/AA-1457.md`.
- All A10e entries (S319): the route list of AA-Booking `backend/app/auth/e2e_staff.py` is in `e2e_staff_routes.py`;
  remove every `backend/app/auth/e2e_staff*.py` file.
- A10e-13 (S319): AA-Booking `backend/app/auth/e2e_staff_sql.py`, `e2e_staff_pricing.py`, `backend/app/rehearsal_set.py`,
  `backend/app/simulated.py`, `backend/scripts/aa1471_remove_simulated_prices.py`,
  `docs/implementation-notes/AA-1471.md`.
- A10e-14 (S321): AA-Booking `backend/app/auth/e2e_staff.py`, `e2e_staff_routes.py`, `e2e_staff_bodies.py`,
  `e2e_staff_finance.py`, `docs/implementation-notes/AA-1364-e2e-close.md`.
- A10j (S326): AA-CIS-App `api/core/e2e_staff.py`, `api/services/staff_e2e_business_owner.py`,
  `docs/implementation-notes/AA-1110-l15-e2e-business-owner.md`; AA-CIS-Infra
  `docs/implementation-notes/AA-1110-l15-e2e-business-owner.md`; `tools/uat/staff-add-lock-walk.cjs`.
