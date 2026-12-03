# ADR 0006 — Amendment: a second administrator resets a staff member's lost authenticator from the Staff page

- **Status:** Accepted (2026-12-03, S303). AA-1373 (the tech lead's issue) asks for a "Reset sign-in" action on CIS
  Platform › Staff; this page records how it is built and the ADR 0006d rule it changes.
- **Scope:** AA-CIS-Infra (one IAM grant on the CIS task role, one alarm, the runbook), AA-CIS-App (the action, its API
  route, the audit row and the notice e-mail). AA-Booking links to the CIS page (no code). AA-Partner, TripPlanner, the
  PARTNER pool and the EXTERNAL pool are not affected.
- **Amends:** [ADR 0006a](0006a-identity-phase1-amendments.md) IAM bullet (the WORKFORCE Deny list), [ADR 0006d](0006d-staff-self-service-security.md), alternative "A CIS endpoint calling the admin APIs"
  (rejected there for self-service) and its context sentence "reopening them is not wanted", for
  `AdminSetUserMFAPreference` on the WORKFORCE pool only. [ADR 0006](0006-ecosystem-identity.md) §3 (the CIS task role's
  WORKFORCE allow-list) gains that one action. [ADR 0006c](0006c-staff-admin-mfa.md) is unchanged.
- **Related Linear:** AA-1373 (this), AA-1366 (Security page), AA-1111 (administrator MFA).

## Context

The WORKFORCE pool has no self-service recovery (account recovery `admin_only`, on purpose: a "Forgot password" link or
backup codes would let someone past the authenticator with the mailbox alone, ADR 0006d). A staff member who loses the
phone with the authenticator app therefore depends on the tech lead's terminal tool (`workforce_bootstrap.py
staff-totp-enroll --rotate`) or a raw `aws cognito-idp admin-set-user-mfa-preference`. On 2026-12-03 the tool failed (it
could not read the rotated client secret) and the tech lead had to unlock his own account by hand. One person with AWS
access is a single point of failure for every administrator's sign-in.

Two Cognito facts shape the design:

- An administrator can turn a user's TOTP off (`AdminSetUserMFAPreference`); the user then signs in with the e-mail
  code (choice-based sign-in, `EMAIL_OTP`).
- An administrator **cannot remove a password** ("You can't remove the password for a user who already has a password",
  AdminSetUserPassword API reference), and `AdminResetUserPassword` needs self-service account recovery, which the pool
  keeps off. The Security page's first enrolment calls `ChangePassword`, which needs the previous password whenever the
  user has one: a random unknown password set by an administrator would block re-enrolment (`password_unknown`).

## Decision

1. **"Reset sign-in" on CIS Platform › Staff** (manage panel), for a platform owner (`staff.write`: active owner with
   the CIS admin role on a company Cognito sign-in), the same people who already write the staff directory.
   `POST /admin/platform/staff/{id}/reset-sign-in` runs, with the CIS task role: `AdminSetUserMFAPreference`
   (`SoftwareTokenMfaSettings` `Enabled=false, PreferredMfa=false`), then `AdminUserGlobalSignOut`, and ends the
   person's open view-as sessions.
2. **Never oneself**: an owner cannot reset their own sign-in (403 `self_reset`), so a stolen administrator session
   cannot strip its own second factor; a second administrator does it. The break-glass account is never reset from the
   UI (403, its runbook only). The Dev-only E2E owner may not reset anybody; the E2E read-only admin and every
   read-only or view-as session are refused by the route policy. The target needs a work e-mail and an active account.
3. **A written reason** of at least 20 characters (the platform-wide minimum of audited changes), and **one audit row
   per attempt**, written after the Cognito calls with what happened: `acp_shared.audit_log` action
   `staff.security.reset_by_admin`, actor the owner, `resource_type` `staff_security` and `resource_id` the person (the
   same resource as their own Security page rows, so Platform › Audit shows the reset next to the new enrolment),
   details: reason, masked address, outcome (`ok` / `failed` / `not_configured`), steps, notice.
4. **The password is not touched**, and `AdminSetUserPassword` stays in the task role's explicit Deny. The person signs
   in with the e-mail code and enrols a new authenticator on `/security`, typing their current password there if they
   know it (the page's first-enrolment flow accepts it).
5. **IAM, least privilege**: `AdminSetUserMFAPreference` is allowed on the WORKFORCE pool ARN only (Terraform reference,
   own statement `WorkforceStaffSignInReset`), removed from the shared takeover Deny, and still denied on the EXTERNAL
   pool. Every WORKFORCE `AdminSetUserMFAPreference` call pages (`aa-identity-<env>-workforce-mfa-preference`, page
   severity, both topics); the Security page's own calls are `SetUserMFAPreference` and do not match.
6. **The person is told**: after a successful reset CIS queues one e-mail notice (job `staff_security_notice_email`, the
   staff invitation's SES path, company addresses only): what happened, by whom, and the next steps. It holds the
   sign-in link only and does not quote the reason.
7. **Until the grant is applied** Cognito answers AccessDenied and the API answers 503 `reset_not_configured`; nothing
   changes. A failed step answers 502 `reset_failed`; both steps are idempotent, so the owner presses the action again.
8. **Booking** keeps no staff writes: its staff detail page already links to the person's CIS Staff page.

## Consequences

- A lost phone no longer needs the tech lead or AWS access, only a second owner. The tech lead's tool stays for a
  person who **also forgot the password**, for the break-glass account, and when there is no second owner.
- **A compromised CIS API could turn off a staff member's authenticator.** It still cannot set a password, an e-mail or
  a session (those stay denied), so the account falls back to the e-mail code behind the person's mailbox. Every such
  call pages, and a call without a matching audit row is an incident (runbook).
- **Password-only window.** After a reset of someone who knows their password, until they enrol again, that password
  alone signs in (MFA is optional on the pool). The dialog and the notice tell the person to enrol at once; while the
  AA-1111 switch is on, an administrator session without `otp` is refused everywhere except the Security page. The
  follow-up already recommended in 0006d (refuse `pwd` without `otp` for every staff role) would close the window.
- **Forgot the password too** is not covered. Closing it needs either a server-held one-time password handed to the
  Security page (a stored credential) or deleting and re-creating the Cognito user (a new `sub`, the directory row must
  be unbound and re-linked). Both need their own decision.

## Alternatives considered

- **Also replace the password with a random one.** Rejected: the e-mail code still works, but the person can then never
  enrol again on the Security page (`password_unknown`), which defeats the recovery.
- **Let administrators reset themselves.** Rejected: a stolen session could remove its own second factor.
- **Self-service "Forgot password" or backup codes.** Rejected again (ADR 0006d): the mailbox alone would pass the
  authenticator.
- **Keep recovery in the terminal tool only.** Rejected: it failed on 2026-12-03 and depends on one person.
