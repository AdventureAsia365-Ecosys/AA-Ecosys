# ADR 0006 — Amendment: staff change their own password and authenticator on a Security page (step-up scope)

- **Status:** Accepted (2026-12-03, S303). AA-1366 asks for a self-service Security page in the staff apps; this page
  records how it is built and the one ADR 0006 rule it relaxes.
- **Scope:** AA-CIS-Infra (two WORKFORCE app clients), AA-CIS-App (the first Security page, its BFF routes and an audit
  endpoint), AA-Booking (the same page in the Booking staff app, next slice). AA-Partner, TripPlanner, the PARTNER pool
  and the EXTERNAL pool are not affected.
- **Amends:** [ADR 0006](0006-ecosystem-identity.md) decision 2 ("OAuth scopes = `openid email profile` on every client;
  `aws.cognito.signin.user.admin` is not allowed") and its review fix 2 ("self-service scope removed"), for the
  `cis-admin` and `booking-staff` clients only. Builds on [ADR 0006c](0006c-staff-admin-mfa.md) (administrators sign in
  with password + TOTP); the pool rules and the per-app MFA switches of 0006c are unchanged.
- **Related Linear:** AA-1366 (Security page), AA-1111 (administrator MFA).
- **Amended by:** [ADR 0006e](0006e-staff-sign-in-reset-by-admin.md) (AA-1373): a second administrator turns off a
  lost authenticator from CIS Platform › Staff, so the CIS task role may call `AdminSetUserMFAPreference` on WORKFORCE
  (the Deny on `AdminSetUserPassword` stays).

## Context

ADR 0006c makes administrators enrol an authenticator app, today only through the tech lead's terminal tool
(`workforce_bootstrap.py staff-totp-enroll`, needs AWS admin access and the person at the keyboard). Staff cannot
change their own password either. The Cognito user APIs that do this with the person's own token
(AssociateSoftwareToken, VerifySoftwareToken, SetUserMFAPreference, ChangePassword, GetUser) need an access token with
the `aws.cognito.signin.user.admin` scope, which no client allows (ADR 0006 decision 2). The admin equivalents
(AdminSetUserPassword, AdminSetUserMFAPreference) are closed to the CIS task role by an explicit Deny, so a compromised
CIS API cannot take over a staff account; reopening them is not wanted. Managed login offers TOTP set-up only when MFA
is required for the pool, which it is not (0006c decision 1).

## Decision

1. **Two clients may hand out the scope.** In `accounts/aa365/identity.tf` each WORKFORCE client states
   `self_service`; only `cis-admin` and `booking-staff` set it, and a precondition refuses it on any other client.
   `breakglass`, `crm-staff`, `academy-web` and every EXTERNAL client keep `openid email profile`. The CIS task role's
   Deny on the admin APIs stays.
2. **Asked for only on a fresh step-up.** The everyday staff session keeps `openid email profile`. The Security page
   starts its own authorization code + PKCE sign-in with `prompt=login` and the extra scope; the callback checks the
   scope matches the purpose both ways (an everyday session holding it is refused). `prompt=login` is only a request to
   Cognito, so freshness is enforced on the server: the callback refuses a step-up whose ID token `auth_time` is older
   than the sign-in transaction can live (5 minutes), and the app's API refuses a step-up token whose `auth_time` is
   older than 20 minutes. The transaction cookie (state, nonce, PKCE verifier, purpose) is sealed with a server-only
   key, so it can be neither read nor forged. The step-up tokens live only in httpOnly, SameSite=Strict cookies on the
   BFF path `/api/auth/security`, **sealed** (AES-256-GCM, keys derived with HKDF from the client secret the server
   already holds): the person's browser holds an opaque value, not a bearer token. The access token's cookie lives 15
   minutes; the refresh token's cookie lives as long as the refresh token (12 hours) but is used only to revoke it:
   "Done", or the next visit after the access token expired, revokes it in Cognito. The tokens never reach a page, the
   generic admin proxy or the everyday API routes. Both clients are confidential (client secret on the server), so no
   browser can redeem a code for a scoped token on its own.
3. **Never a usable password without an authenticator.** MFA stays optional on the pool, so a password alone would sign
   in. First enrolment: verify a code → set the chosen password → turn TOTP on (if that fails, the password becomes a
   random unknown one). Password change only while TOTP is on. Removal: the current password is replaced by a random
   unknown one, then TOTP goes off (if that fails, the old password is put back). Same rule as the terminal tool.
   Set up vs replace is decided once, when the set-up starts, from the state before anything changed. A replace is
   complete, and audited, the moment its first code is verified, because Cognito drops the old authenticator then.
4. **One audit row per change, through the app's own API.** CIS: `POST /auth/staff-security` accepts only calls from
   the app server: each carries an HMAC proof over a timestamp and the exact body, keyed from the secret the server and
   the API already share, so a person holding a step-up token cannot post their own rows. It verifies the step-up token,
   including its `aws.cognito.signin.user.admin` scope and a recent `auth_time`, so the everyday session token gets 403
   `step_up_required`. It skips the administrator MFA check, so an administrator refused with `mfa_required` can still
   enrol. It writes
   `acp_shared.audit_log` rows `staff.security.<event>` (`step_up`, `totp_enrolled`, `totp_reset`, `totp_removed`,
   `password_changed`, `totp_code_refused`, `password_refused`) with the outcome and short labels only: never a
   password, code or setup key. Booking writes `booking.audit_logs` the same way in its slice.
5. **The page sits outside the admin shell** (`/security`), linked from the account menu and from the `mfa_required`
   notice on the sign-in page. The QR code is drawn on the app server (no QR web service). The Dev-only E2E identities
   and preview sessions can open it but not change anything (their e-mail-code automation would stop).

## Consequences

- Administrators (and any staff member) enrol, replace or remove their authenticator and change their password
  without the tech lead. The terminal tool stays for a lost phone (`--rotate`) and for anyone without a working sign-in.
- **Setting up again after a removal is not self-service.** A removal (and a rolled-back set-up, or the tool's undo)
  leaves a random password nobody knows. Cognito's ChangePassword then needs the previous password, and the pool keeps
  account recovery `admin_only`, so no self-service reset exists. A self-service e-mail reset would let a staff member
  without TOTP set a password that signs in alone. The page answers `password_unknown`, changes nothing, and points to
  the tech lead's `staff-totp-enroll`. The Remove dialog warns about this before the removal.
- **What a step-up token holder can and cannot do.** A step-up access token can call every self-service Cognito API
  on its own user for its 15 minutes: the five above, `UpdateUserAttributes` (limited by the clients'
  `write_attributes` to `name`), `DeleteUser` on oneself, and `SetUserMFAPreference` with TOTP off, which with a known
  password would leave a password-only sign-in against decision 3. The tokens are therefore never handed to the
  browser in usable form: the cookies are sealed, so neither the person nor malware reading their browser profile can
  replay them, and only the app server, which calls only the five operations above through the flows of decision 3,
  ever holds them in clear. What remains is the app server itself (a compromised frontend task holds the tokens of
  step-ups in progress) and a person who obtains a token some other way (for example by intercepting the server's
  traffic). Recovery from a deleted staff user is the usual invite.
- **Residual freshness window.** A sign-in made within the 5 minutes before the step-up click passes the callback's
  check even without `prompt=login`; someone at an unlocked browser in those minutes could open the page. Accepted:
  the window is the sign-in transaction's own lifetime.
- **Recommended follow-up, not part of this decision:** the app APIs could refuse a staff token whose `amr` has `pwd`
  without `otp` for every staff role. That would close a password-only sign-in even if a password were ever left
  without an authenticator. It changes every staff sign-in, so it needs its own decision.
- Order: the Terraform change must be applied before the page is used (otherwise managed login answers
  `invalid_scope`); the app code can merge first. The AA-1111 MFA switches are not touched by this change.

## Alternatives considered

- **A CIS endpoint calling the admin APIs.** Rejected: needs the Deny on the CIS task role lifted, so a compromised
  CIS API could reset any staff password or MFA.
- **The scope on the everyday session.** Rejected: every page request would carry a token able to change sign-in
  settings for hours (refresh), instead of 15 minutes after a fresh sign-in.
- **MFA required on the pool so managed login offers TOTP set-up.** Rejected for the reasons in 0006c (desk staff and
  E2E accounts forced onto TOTP).
- **A third-party QR service.** Rejected: the setup key would leave our servers.
