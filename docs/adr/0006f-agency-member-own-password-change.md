# ADR 0006 — Amendment: agency members change their own password after a step-up sign-in (partner-web scope)

- **Status:** Accepted (2026-12-11, S311, tech lead decision D10 on the weekly decision page; proposed 2026-12-08,
  S308). AA-1276 (ASVS 5.0 L1, chapter V6 of the CRM) needs agency members to be able to change their own password; this
  page records how and the one ADR 0006 / 0006b rule it relaxes.
- **Scope:** AA-CIS-Infra (the `partner-web` client of the PARTNER pool), AA-Partner (the CRM web's Settings > Your
  password page, its routes and one audit route of the CRM API). The WORKFORCE, EXTERNAL and M2M pools, CIS, Booking
  and TripPlanner are not affected.
- **Amends:** [ADR 0006](0006-ecosystem-identity.md) decision 2 ("OAuth scopes = `openid email profile` on every
  client; `aws.cognito.signin.user.admin` is not allowed") and its review fix 2, for the `partner-web` client only, in
  the same form as [ADR 0006d](0006d-staff-self-service-security.md) did for `cis-admin` and `booking-staff`.
  [ADR 0006b](0006b-partner-pool-and-mfa.md) is unchanged (MFA required, admin-create only, recovery `admin_only`, the
  CRM API's partner-pool allow-list).
- **Related Linear:** AA-1276 (this), AA-1166 (first ASVS round), AA-1366 (staff Security page).
- **Amended by:** **A1** (2026-12-11, S311, tech lead decision D10 = a, section "Amendment A1" below: the invited
  member chooses the first password on the CRM join page, checked against the common-password list; the web may call
  `InitiateAuth` / `RespondToAuthChallenge` for that one step) and **A2** (2026-12-11, S311, tech lead extension
  "complete it and match commercial sites", section "Amendment A2" below: the CRM web's own "Forgot password" page; a
  re-issued invitation never e-mails a Cognito temporary password; managed login's own reset link is the one residual
  gap).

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

### Amendment A1 (2026-12-11, S311): the first password is chosen on the join page

- **Status:** Accepted (2026-12-11, S311, tech lead decision D10 = a on the weekly decision page).
- **Amends:** decision 3 of this page ("the web server calls only `ChangePassword`") and its first consequence (the
  first password unchecked, ASVS V6.2.4 partial). [ADR 0006b](0006b-partner-pool-and-mfa.md) is unchanged:
  admin-create only, MFA required, the CRM API's partner-pool allow-list (decision 5) and the admin-bypass alert
  (amendment A2) stay as they are.
- **Built in:** AA-Partner web only (`web/lib/firstPassword.ts`, `POST /join/password`, `GET /join/sign-in`, the join
  page, setting `WEB_FIRST_PASSWORD_CHECK`). No AA-CIS-Infra change, no IAM change.

**Context.** Until now the join page showed the one-time password of a new invitation and managed login asked for the
person's first own password, which the CRM never sees, so it could not be checked against the common-password list.
Cognito Plus threat protection (paid per monthly active user) and an `AdminSetUserPassword` call from the CRM API
(widens the decision 5 allow-list, blinds the alert) were the other options; the tech lead chose this one (D10 = a).

**Decision.**

1. **The join page asks for the first password (twice)** instead of showing the one-time password. A same-origin
   `POST /join/password` refuses two different fields, a password under the pool's minimum length and one of the 3,000
   most common passwords of 14+ characters **before** any Cognito call (`password_common`).
2. **The web may call the public Cognito API for this one step:** `InitiateAuth` (`USER_AUTH`,
   `PREFERRED_CHALLENGE=PASSWORD`, the `SECRET_HASH` of `partner-web`) with the one-time password sealed in the
   invitation's claim cookie, then `RespondToAuthChallenge` `NEW_PASSWORD_REQUIRED` with the chosen password. Cognito
   answers `MFA_SETUP` (MFA is required): the password is saved and the account is `CONFIRMED` (S311 spike on Dev,
   E2E invitee only). The web drops that session: it never sets up the authenticator and receives or keeps no token.
   No `Admin*` call; the web still calls only `ChangePassword` with a step-up token (decision 3 otherwise unchanged).
3. **Then managed login as before.** On success the claim cookie is resealed without the one-time password; "Continue
   to sign in" starts managed login with the invited address as `login_hint`; the person types the chosen password,
   sets up the authenticator app there and accepts the invitation. A second submit goes on to sign-in.
4. **Passwords only in the request's memory.** Never logged or stored; one log line `crm_web_first_password` with the
   outcome code only. Friendly refusals: an expired or replaced one-time password asks for a new invitation, the
   pool's policy refusal and Cognito throttling each have their own message.
5. **A deploy-time switch** `WEB_FIRST_PASSWORD_CHECK` on the CRM web (on when unset; `false` = the page shows the
   one-time password, as before, and `POST /join/password` is closed).

**Consequences.**

- ASVS V6.2.4 is met for invitations and for the change page.
- Residual gaps, accepted: (1) a RESEND of an invitation that was never completed e-mails a new one-time password from
  Cognito, and managed login then asks for the first password without the list; (2) managed login's "Forgot your
  password?" (ADR 0006b A2) sets a password the CRM never sees; (3) every first-password call leaves from the CRM web's
  one outbound address, so Cognito's per-IP limits (and the identity WAF per-IP rule, off by default) count all
  invitees together.
- The one-time password still exists for a few seconds (claim answer, sealed cookie, Cognito) but is never shown while
  the switch is on.

### Amendment A2 (2026-12-11, S311): every password path like a commercial site

- **Status:** Accepted (2026-12-11, S311, tech lead extension of D10: "complete it and match commercial sites").
- **Amends:** decision 3 of this page (the web may also call the public `ForgotPassword` / `ConfirmForgotPassword` with
  the `partner-web` `SECRET_HASH`), amendment A1's residual gaps (1) and (2), and
  [ADR 0006b](0006b-partner-pool-and-mfa.md) amendment A1 decision 2 (where the CRM API calls `AdminDeleteUser`) and
  A2 decision 1 ("the CRM web links to the reset page"). The partner-pool allow-list (0006b decision 5), MFA and the
  admin-bypass alert are unchanged; no IAM change.
- **Built in:** AA-Partner (web `/auth/forgot` and its two routes, `web/lib/passwordReset.ts`, setting
  `WEB_OWN_PASSWORD_RESET`; API throttle `POST /crm/public/v1/password-reset/attempt` with the settings of crm-106;
  `app/members/directory.py`). No AA-CIS-Infra change.

**Context.** After A1 two paths still set a password the CRM never checks: managed login's "Forgot your password?",
and a new invitation to an account that never finished its first sign-in, where the claim's `AdminCreateUser`
`RESEND` makes Cognito e-mail its own temporary password and managed login then asks for the first password. Commercial
sites own their reset page (e-mail, code, new password with a strength meter, no hint whether the address has an
account, throttled) and send invitation links, never passwords.

**Decision.**

1. **Own reset page.** "Forgot your password?" (join page, signed-out page, and `/auth/sign-in?forgot=1`, which now
   redirects there) opens `/auth/forgot` on the CRM web: the e-mail address -> Cognito `ForgotPassword` mails a
   one-hour code -> the code and the new password twice -> `ConfirmForgotPassword` -> "Sign in" on managed login with
   the new password and the authenticator. The same checks as A1 run before Cognito sees the password (pool minimum,
   the 3,000 most common passwords of 14+ characters); a strength meter shows under the field (display only). No token
   is issued; the second factor is never touched.
2. **No account enumeration.** The code step answers the same whether or not the address has an account: `partner-web`
   runs `PreventUserExistenceErrors`, every Cognito refusal of that step reads as "sent", and every request past the
   throttle makes exactly one Cognito call (no lookup of our own). On the confirm step an unknown address reads as a
   wrong code.
3. **Throttled per visitor and per e-mail address,** before Cognito (in memory, one-hour windows): settings
   `crm.rate.password_reset_per_ip_per_hour` (30, both steps) and `crm.rate.password_reset_per_address_per_hour` (5,
   per step), admin-editable on CIS Platform > Settings (CRM), maker-checker. The per-visitor count runs in the CRM
   web, keyed on the `CloudFront-Viewer-Address` of the browser's request: the web reaches the CRM API through
   CloudFront from one NAT address, so the API sees every visitor as that one address and cannot count them (review,
   S311). The API counts the address digest per step and states the per-visitor setting to the web in a response
   header on every answer. The API receives the SHA-256 of the lower-cased address, never the address. An API outage
   refuses the step (fail closed). Cognito's own per-account limits stay underneath.
4. **A re-issued invitation sends a link, never a password, when nothing else needs the account.** The claim of a
   new invitation to a never-signed-in (`FORCE_CHANGE_PASSWORD`) account first asks whether anything else still needs
   it (the partner-account clean-up's rules for that one identity: a member row, another live or accepted CRM
   invitation in any agency, a live Content studio invitation). If nothing does, it deletes that account
   (`AdminDeleteUser`) and creates it again with the first claim's `AdminCreateUser` `SUPPRESS` and a new temporary
   password, so Cognito mails nothing; the person came through the CRM's own invitation link, and the join page (A1)
   has them choose the first password. The new account has a new `sub`, which the claim binds. If another live
   invitation is bound to it (one person opened two agencies' invitations, or a CRM and a Content studio invitation,
   before the first sign-in), or the check cannot read, the account is kept: `AdminCreateUser` `RESEND` (as before)
   gives it a new temporary password with the same `sub`, so every claimed invitation stays acceptable after one
   sign-in (review, S311: a new `sub` would orphan the other invitation, whose accept compares the bound `sub`). All
   calls are on the allow-list, and the delete keeps to its contract (only an account no member, live invitation or
   Content studio invitation needs); a `CONFIRMED` account is never deleted or reset. This decision moves where
   `AdminDeleteUser` runs, it does not waive 0006b amendment A1 decision 2's record (re-review, S311): the claim's
   `invitation_claim` event says `account_made_again` for a deleted and re-made account (`account_password_reissued`
   stays the kept case), and the claim writes the clean-up's own `partner_account_delete` (invitation ids, reason
   `account_made_again`, never the address or the subject) in every agency whose ended invitation was bound to the
   deleted `sub`. The account is already gone when that record is written, so a failed write is logged and does not
   fail the claim, as for the clean-up's other agencies.
5. **Passwords and codes only in the request's memory;** one log line `crm_web_password_reset` per decided step (step
   and outcome code; for a code request Cognito refused but the page answered "sent", Cognito's error type),
   `crm_web_password_reset_throttled` from the web (per-visitor refusal) and `crm_password_reset_throttled` from the
   API (step and which limit, never the key).
6. **A deploy-time switch** `WEB_OWN_PASSWORD_RESET` (on when unset; `false` = every link goes back to managed login's
   page and the two routes answer 404).

**Research: managed login's own link (S311, AWS documentation).** The managed login branding editor and
`CreateManagedLoginBranding` / `UpdateManagedLoginBranding` change styles and assets only; AWS states that the text
of managed login pages cannot be modified (only localised), and no setting hides a link or sets its target. The only
way to remove "Forgot your password?" is to turn self-service account recovery off, and `ForgotPassword` then refuses
the CRM's own page as well ("your user pool must have self-service account recovery options set"). So the link stays.

**Consequences.**

- ASVS V6.2.4 is met for invitations, re-issued invitations, the change page and the CRM's reset page.
- **The one residual gap:** a person who opens managed login directly and uses its own "Forgot your password?" sets a
  password Cognito checks for length only, not against the common-password list. The second factor is still required.
- A second live invitation of one person, opened before the first sign-in, keeps the account: Cognito then e-mails
  its temporary password (the old RESEND behaviour) and the first page's one-time password is replaced by the second
  page's. Narrow residual: two different invitations of one address claimed in the same instant (the second reads
  before the first commits) can still make the account again under the first; that invitation then fails at accept
  (`invitation_identity_mismatch`) and is sent again.
- A caller who posts to the CRM API's throttle route directly is counted per e-mail address digest only (the API no
  longer counts client addresses on that route); restoring a per-caller count there needs a web-to-API shared secret
  (a follow-up).
- A reset does not end other sessions (Cognito `ConfirmForgotPassword` revokes nothing); the next sign-in still needs
  the authenticator. The reset leaves no agency access-log row (the person is in no agency yet); the AWS trail
  (CloudTrail `ForgotPassword`, the post-confirmation trigger's `password_reset_completed`) records it, as in 0006b A2.

## Consequences

- Agency members change their own password without an AA administrator. The first password, set on managed login after
  an invitation, is still not checked against the common-password list (ASVS V6.2.4 partial; Cognito threat
  protection on the Plus tier is a separate cost decision). Amendment A1 (S311) moves the first password onto the
  checked join page: V6.2.4 met for invitations, with the residual gaps it names.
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
