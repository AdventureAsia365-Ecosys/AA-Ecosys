---
id: SEC-08-staff-sign-in
title: "Staff sign-in protections (WORKFORCE pool)"
description: What protects the staff sign-in of the CIS admin, the Booking staff admin and the CRM staff console against credential stuffing, password guessing and malicious lockout, and where each control is configured.
type: reference
status: draft
owner: nghiep
audience: [engineer, devops, cto, cio, agent]
applies_to: [aa-cis-admin, aa-cis-api, aa-booking, aa-partner, aa-cis-infra]
last_reviewed: 2026-12-08
review_every_days: 90
related: [SEC-01, SEC-08, SEC-08-cis-admin, SEC-08-booking]
---

# Staff sign-in protections (WORKFORCE pool)

Staff of every app (CIS admin, Booking staff admin, CRM staff console, Academy) sign in through the Cognito managed
login of the WORKFORCE pool (root ADR 0006, 0006a, 0006c). No app sees a sign-in password; the apps receive tokens
only. This page is the written statement of the controls against credential stuffing and password guessing that OWASP
ASVS 5.0 V6.1.1 asks for. Agency members sign in on the separate partner pool: their page is AA-Partner
`docs/operations/security-controls.md`.

| Control | What it does | Configured in |
|---|---|---|
| E-mail code sign-in | most staff sign in with a one-time code sent to their company address, not a password; accounts are created with the temporary password suppressed, so nobody knows one | AA-CIS-Infra `accounts/aa365/identity.tf` (`allowed_first_auth_factors`); CIS Staff page (`AdminCreateUser` with `SUPPRESS`) |
| Authenticator for administrators | an administrator signs in with a password and an authenticator code; the apps refuse an administrator token without the second factor while the per-app switch is on | root ADR 0006c; pool MFA `OPTIONAL` with TOTP; the switch in each app's settings |
| Password rules | at least 16 characters (character classes still required: see SEC-08 follow-up F-04) | `identity.tf` `password_policy` |
| Lockout on repeated failures | Cognito counts failed sign-ins per user: after 5 failures each further failure locks the user out for 2^(n−5) seconds, capped at about 15 minutes; attempts during a lockout are refused and do not lengthen it; the count resets after a successful sign-in or 15 minutes without attempts. Built into every Cognito user pool whatever its tier, with no setting to change it; AWS notes the behaviour "is subject to change". | AWS (inherited); AWS Cognito developer guide, "Authentication flow things to know" |
| No permanent lockout | the lockout is temporary and capped, so someone who knows a staff address can delay that person's sign-in by at most about 15 minutes at a time, never disable the account. | AWS (inherited) |
| Request rate limits per address | a web ACL in front of the pools blocks an address that sends more than 100 sign-in calls or managed-login form posts, or 1,000 requests of any kind, in 5 minutes (Dev values); Cognito's own API quotas throttle on top | `identity.tf` web ACL `<prefix>-pools` (`identity_waf_enabled`, `identity_waf_signup_rate_limit`, `identity_waf_global_rate_limit`) |
| No account discovery | every app client answers the same way for an unknown user and a wrong password | `prevent_user_existence_errors = "ENABLED"` on the WORKFORCE clients |
| No self sign-up, no self-service reset | staff are created only from the CIS Staff page; a lost factor is reset by another administrator (root ADR 0006e) or the tech lead | `allow_admin_create_user_only`, `account_recovery_setting` `admin_only` |
| Alerts | an admin call that sets a temporary password, adds someone to an admin group, enables a user or changes a staff authenticator raises an alert; the break-glass account's secret is watched | `identity_alerts.tf` |
| Session end on disable | CIS Staff › Disable switches off the row, disables the Cognito user and signs out every session (`AdminUserGlobalSignOut`) | AA-CIS-App `docs/context/staff-roles.md` |

## Gaps

The open gaps are listed on the ASVS overview page ([SEC-08](asvs-l1-2026-12.md)): the character-class rule and the
7-day temporary password setting (F-04), no common-password check (F-05), and access tokens that stay valid for their
15 minutes after a sign-out or a disable (F-07, F-08).
