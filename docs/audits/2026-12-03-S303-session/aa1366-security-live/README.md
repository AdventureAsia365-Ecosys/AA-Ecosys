# AA-1366 live evidence: staff Security page (S303, 03/12/2026)

Dev, CIS API and staff admin on `11904fa06` (CIS #1801), Infra scope change applied (Infra #1117, Terraform Apply
Dev run 47016452226: 0 added, 2 changed, 0 destroyed: the `cis-admin` and `booking-staff` WORKFORCE clients).

| Check | Result |
|---|---|
| `GET /health` | 200, `git_sha` 11904fa06 |
| `POST /auth/staff-security` without the BFF proof | 401 `bff_proof_required` |
| same with a forged `X-Staff-Security-Proof` | 403 `bff_proof_invalid` |
| `GET /security` (staff admin) | 200 |
| `GET /api/auth/security/start` | 303 to managed login, scope `openid email profile aws.cognito.signin.user.admin`, `prompt=login`, PKCE S256; cookie `cis_oauth_tx` sealed (`v1.`), HttpOnly, Secure, SameSite=Lax, Path `/api/auth/callback`, 5 min |
| Managed login accepts the new scope | 302 to `/login` (no `invalid_scope`) |
| Step-up round trip, E2E CIS admin (e-mail code) | back on `/security`: "This sign-in used: an e-mail code", "session ends in about 15 min", test-account notice (read only); 0 console errors |
| Step-up cookies | `cis_sec_at`, `cis_sec_rt`: sealed (`v1.`), HttpOnly, Path `/api/auth/security` |
| Audit rows | 3 × `acp_shared.audit_log` `staff.security.step_up`, actor_type staff, outcome ok, amr `email_otp`; detail keys amr, client_id, event, is_owner, outcome, role (no token, no code) |

Screenshots: [1440 px](security-after-step-up-1440.png), [390 px](security-after-step-up-390.png).

Not tested live:

- Authenticator enrolment and password change: the E2E admin is read only by design. The tech lead enrols his own
  administrator account (hand step).
- The "stale sign-in" refusal (step-up older than 5 minutes): covered by unit tests on both sides (BFF and API).
- The Booking admin Security page: a later slice.
