# ADR 0006 — Amendment: agency members change their own password after a step-up sign-in (partner-web scope)

- **Status:** Proposed (2026-12-08, S308). AA-1276 (ASVS 5.0 L1, chapter V6 of the CRM) needs agency members to be able
  to change their own password; this page records how and the one ADR 0006 / 0006b rule it relaxes. Accepted when the
  tech lead reads it (dev phase: the change may merge before, as ADR 0006d did).
- **Scope:** AA-CIS-Infra (the `partner-web` client of the PARTNER pool), AA-Partner (the CRM web's Settings > Your
  password page, its routes and one audit route of the CRM API). The WORKFORCE, EXTERNAL and M2M pools, CIS, Booking
  and TripPlanner are not affected.
- **Amends:** [ADR 0006](0006-ecosystem-identity.md) decision 2 ("OAuth scopes = `openid email profile` on every
  client; `aws.cognito.signin.user.admin` is not allowed") and its review fix 2, for the `partner-web` client only, in
  the same form as [ADR 0006d](0006d-staff-self-service-security.md) did for `cis-admin` and `booking-staff`.
  [ADR 0006b](0006b-partner-pool-and-mfa.md) is unchanged (MFA required, admin-create only, recovery `admin_only`, the
  CRM API's partner-pool allow-list).
- **Related Linear:** AA-1276 (this), AA-1166 (first ASVS round), AA-1366 (staff Security page).

## Context

ASVS 5.0 V6.2.2 asks that users can change their password and V6.2.3 that the change needs the current and the new
one. On the partner pool nobody can: managed login offers no change page for a signed-in user, recovery is `admin_only`
(a self-service e-mail reset would let a code from the inbox replace a password), and Cognito's `ChangePassword` needs an
access token with the `aws.cognito.signin.user.admin` scope, which ADR 0006 keeps off every client. The admin
equivalent (`AdminSetUserPassword`) is outside the CRM API's allow-list on purpose (ADR 0006b decision 5) and raises an
alert. ADR 0006d solved the same problem for staff with a step-up sign-in.

## Decision

1. **One client may hand out the scope.** `partner-web` states `self_service = true` in `identity_partner.tf`; a
   precondition refuses the flag on any other partner-pool client. The CRM API task role gains nothing.
2. **Asked for only on a fresh step-up, never on the everyday session.** "Confirm it's you" on Settings > Your password
   starts its own authorization code + PKCE sign-in with `prompt=login` and the scope; the sealed attempt cookie marks
   it as a step-up and holds the moment it started, and its OAuth state carries a step-up prefix. The callback accepts
   it only when the token carries the scope, belongs to the same person as the live everyday session and comes from a
   sign-in at most 5 minutes old AND made after the step-up started (`auth_time`, 60 s clock skew, as on the staff
   page: `prompt=login` is only a request, so a code issued silently from an older managed-login session must not
   pass); it never replaces the everyday session, and it revokes the tokens of a refused step-up. Correction (AA-1399,
   S311): a code issued silently from a managed-login session carries a **fresh** `auth_time`, so a browser that
   stripped `prompt=login` from the redirect could pass the `auth_time` rule within the managed-login hour. The
   partner pool now runs Cognito session management and `partner-web` never answers silently (SSO reuse 0 minutes,
   [ADR 0006b](0006b-partner-pool-and-mfa.md) amendment A2 correction), so `auth_time` is a real sign-in; the
   callback also refuses a step-up token without the Cognito session id `sid` (session tracking off). Every refused step-up
   (Cognito's `error`, a missing or expired attempt, a state mismatch, a refused token) goes back to the password page
   with the person still signed in. An everyday token that carries the scope is refused.
3. **The tokens stay on the server.** One sealed cookie (AES-256-GCM, the web's session key), httpOnly, SameSite=Strict,
   Path `/auth/password`, at most 15 minutes and never past its access token. A change, "Done" and a refused step-up
   revoke the step-up refresh token. The web server calls only `ChangePassword` with it.
4. **Current and new password, common passwords refused.** The web refuses the same password and one of the 3,000 most
   common passwords of 14+ characters, then Cognito checks the current password and the policy and throttles.
5. **One audit row per decided attempt**, through the CRM API (`password_change`, outcome only, never a password), like
   the sign-in event; one log line with the outcome code. The change needs an agency picked (so there is an agency
   log to write to), and the audit route stays open on a lapsed plan, like the sign-in record: changing one's own
   password is security upkeep and is not blocked when the CRM plan has ended.

Simpler than ADR 0006d: the partner pool requires MFA, so a password change can never leave a password-only sign-in,
and the authenticator stays with managed login; the page changes only the password.

## Consequences

- Agency members change their own password without an AA administrator. The first password, set on managed login after
  an invitation, is still not checked against the common-password list (ASVS V6.2.4 partial; Cognito threat
  protection on the Plus tier is a separate cost decision).
- What a step-up token could do: for at most 15 minutes, every self-service Cognito call on its own user
  (`SetUserMFAPreference`, `UpdateUserAttributes` limited to `name`, `DeleteUser` on oneself). Only the web server holds
  it in clear. With MFA required, turning TOTP off makes Cognito ask for a new authenticator at the next sign-in, not
  a password-only sign-in. A deleted member is invited again.
- Sign-out cannot revoke the step-up refresh token: its cookie is sent only to `/auth/password`, so `/auth/sign-out`
  never receives it and only expires it. If the person signs out without "Done" or a change, that refresh token stays
  valid in Cognito until its own expiry (the client's refresh lifetime), held only inside the expired, sealed cookie:
  nothing outside the web server can use it. Accepted; "Done" and a change revoke it.
- A step-up refused because another person signed in revokes that person's tokens, but managed login keeps its own
  browser session for them, so the member's next everyday sign-in on that browser may go straight in as that person.
  Accepted: the other person had to type their own password and authenticator code on this browser. Ending it would
  need a managed-login logout redirect with a registered logout URL for the password page (an Infra change).
- Order: the Terraform change is applied before members use the page (until then managed login answers
  `invalid_scope` and the page says the sign-in could not be confirmed, with the member still signed in); the web can
  deploy first.

## Alternatives considered

- **The scope on the everyday session** (the S294 draft). Rejected, as in ADR 0006d: every page request would carry a
  token able to change sign-in settings for 7 days of refresh.
- **A CRM API endpoint with `AdminSetUserPassword`** after checking the current password and a TOTP code. Rejected:
  widens the CRM API's allow-list (ADR 0006b decision 5) and blinds the admin-password alert.
- **A written exception** (password changes stay admin-only). Rejected: ASVS L1 asks for the function, and the step-up
  pattern already exists.
