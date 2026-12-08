---
id: SEC-08-booking
title: "ASVS 5.0 L1 self-assessment - Booking (2026-12)"
description: OWASP ASVS 5.0 Level 1 self-assessment of the AA-Booking API and staff admin, per requirement, with evidence and follow-ups (AA-1276).
type: report
status: draft
owner: nghiep
audience: [engineer, cto, cio, agent]
applies_to: [aa-booking]
last_reviewed: 2026-12-08
review_every_days: 90
related: [SEC-08, SEC-01, SEC-03, SEC-08-staff-sign-in]
---

# ASVS 5.0 L1 self-assessment - Booking (2026-12)

Scope: the Booking API (`backend/`, FastAPI on ECS behind API Gateway, staff routes and the B2B routes) and the staff admin (`frontend/`, Next.js on ECS), with the WORKFORCE and M2M identity configuration (AA-CIS-Infra). Read at AA-Booking `a8ebab2c`, AA-CIS-Infra `51edd4ad`.

Method: OWASP ASVS 5.0.0 Level 1 (70 requirements), code and configuration read at one commit, local checks only (`git grep`, the repo's own CI gates); no request was sent to a live host. Status per requirement: pass, fail or n.a.; a partly met requirement is a **fail** with "partial" in the gap line. Controls provided by Cognito managed login are marked "inherited". Requirement texts are shortened from the ASVS 5.0.0 release (CC BY-SA 4.0). The root repo is public (SEC-06), so a gap line names the control only; the detail of each open gap is in the private ISMS evidence store. Follow-up ids (F-nn) are listed on the [overview page](asvs-l1-2026-12.md).

## Counts

| Chapter | pass | fail | n.a. |
|---|---|---|---|
| V1 Encoding and Sanitization | 6 | 0 | 2 |
| V2 Validation and Business Logic | 3 | 1 | 0 |
| V3 Web Frontend Security | 6 | 1 | 1 |
| V4 API and Web Service | 0 | 1 | 1 |
| V5 File Handling | 4 | 0 | 0 |
| V6 Authentication | 9 | 3 | 1 |
| V7 Session Management | 3 | 3 | 0 |
| V8 Authorization | 4 | 0 | 0 |
| V9 Self-contained Tokens | 4 | 0 | 0 |
| V10 OAuth and OIDC | 4 | 0 | 1 |
| V11 Cryptography | 3 | 0 | 0 |
| V12 Secure Communication | 3 | 0 | 0 |
| V13 Configuration | 1 | 0 | 0 |
| V14 Data Protection | 2 | 0 | 0 |
| V15 Secure Coding and Architecture | 3 | 0 | 0 |
| **Total (70)** | **55** | **9** | **6** |

## Requirements

| ID | Requirement (shortened) | Status | Evidence | Gap or note | Follow-up |
|---|---|---|---|---|---|
| V1.2.1 | Output encoding for an HTTP response, HTML document, or XML document is relevant for the context required … | pass | React escaping; mail HTML escapes every value (`backend/app/supply/contract_expiry_mail.py:203`) |  |  |
| V1.2.2 | When dynamically building URLs, untrusted data is encoded according to its context (e.g., URL encoding or … | pass | React; no URL built from untrusted text in the staff admin |  |  |
| V1.2.3 | Output encoding or escaping is used when dynamically building JavaScript content (including JSON), to avoid … | pass | `frontend/app/layout.tsx:51-52` fixed inline scripts with a nonce |  |  |
| V1.2.4 | Data selection or database queries (e.g., SQL, HQL, NoSQL, Cypher) use parameterized queries, ORMs, entity … | pass | asyncpg `$n` parameters; ruff `S` rules (S608) on the backend (`backend/pyproject.toml:19`) |  |  |
| V1.2.5 | The application protects against OS command injection and that operating system calls use parameterized OS … | pass | no `subprocess` / `os.system` in `backend/app` (git grep); ruff `S` rules |  |  |
| V1.3.1 | All untrusted HTML input from WYSIWYG editors or similar is sanitized using a well-known and secure HTML … | n.a. | no HTML input is accepted (plain-text fields only) |  |  |
| V1.3.2 | The application avoids the use of eval() or other dynamic code execution features such as Spring Expression … | pass | no `eval` / `exec` / `new Function` (git grep) |  |  |
| V1.5.1 | The application configures XML parsers to use a restrictive configuration and that unsafe features such as … | n.a. | no XML parsing |  |  |
| V2.1.1 | The application's documentation defines input validation rules for how to check the validity of data items … | fail | Pydantic request models; `CONTEXT.md` | no input-validation document per data item (rules live in code) | F-03 |
| V2.2.1 | Input is validated to enforce business or functional expectations for that input. This should either use … | pass | Pydantic v2 models and closed code lists |  |  |
| V2.2.2 | The application is designed to enforce input validation at a trusted service layer. While client-side … | pass | all checks in the FastAPI API; the staff BFF only forwards |  |  |
| V2.3.1 | The application will only process business logic flows for the same user in the expected sequential step … | pass | states checked in the transaction (supplier bill received → approved → paid, 409 `document_locked`: `backend/app/ops/files.py` header; self-approval rule `backend/app/auth/self_approval.py`) |  |  |
| V3.2.1 | Security controls are in place to prevent browsers from rendering content or functionality in HTTP responses … | pass | API `backend/app/observability/security_headers.py:23` (nosniff); staff admin `frontend/lib/securityHeaders.ts` |  |  |
| V3.2.2 | Content intended to be displayed as text, rather than rendered as HTML, is handled using safe rendering … | pass | React text rendering |  |  |
| V3.3.1 | Cookies have the 'Secure' attribute set, and if the '\__Host-' prefix is not used for the cookie name, the … | fail | cookies are HttpOnly, Secure in production, SameSite=Lax / Strict (`frontend/lib/session.ts:27-37`) | partial: the staff session cookies have no `__Host-` / `__Secure-` name prefix | F-02 |
| V3.4.1 | A Strict-Transport-Security header field is included on all responses to enforce an HTTP Strict Transport … | pass | HSTS two years on the API and the staff admin |  |  |
| V3.4.2 | The Cross-Origin Resource Sharing (CORS) Access-Control-Allow-Origin header field is a fixed value by the … | pass | no CORS middleware |  |  |
| V3.5.1 | Verify that, if the application does not rely on the CORS preflight mechanism to prevent disallowed … | pass | `frontend/app/api/booking/[...path]/route.ts:67` refuses a cross-site write; SameSite=Lax |  |  |
| V3.5.2 | Verify that, if the application relies on the CORS preflight mechanism to prevent disallowed cross-origin use … | n.a. | no reliance on CORS preflight (no CORS) |  |  |
| V3.5.3 | HTTP requests to sensitive functionality use appropriate HTTP methods such as POST, PUT, PATCH, or DELETE … | pass | writes are POST / PUT / PATCH / DELETE; GET routes read only (spot check) |  |  |
| V4.1.1 | Every HTTP response with a message body contains a Content-Type header field that matches the actual content … | fail | FastAPI JSON responses | partial: API JSON responses carry no charset parameter | F-01 |
| V4.4.1 | WebSocket over TLS (WSS) is used for all WebSocket connections. | n.a. | no WebSocket |  |  |
| V5.2.1 | The application will only accept files of a size which it can process without causing a loss of performance … | pass | 3 MiB cap (`backend/app/ops/files.py:63`, `backend/app/supply/media.py:55`) |  |  |
| V5.2.2 | When the application accepts a file, either on its own or within an archive such as a zip file, it checks if … | pass | type read from the bytes and matched with the declared one (`ops/files.py:118`, `supply/media.py:142`) |  |  |
| V5.3.1 | Files uploaded or generated by untrusted input and stored in a public folder, are not executed as server-side … | pass | private bucket, downloads by presigned URL as attachment (`ops/files.py` header) |  |  |
| V5.3.2 | When the application creates file paths for file operations, instead of user-submitted filenames, it uses … | pass | object keys built from row ids (`ops/files.py` `object_key`) |  |  |
| V6.1.1 | Application documentation defines how controls such as rate limiting, anti-automation, and adaptive response … | pass | [Staff sign-in protections](staff-sign-in-protections.md) (this change) |  |  |
| V6.2.1 | User set passwords are at least 8 characters in length although a minimum of 15 characters is strongly … | pass | WORKFORCE `minimum_length = 16` (Infra `identity.tf:464`) |  |  |
| V6.2.2 | Users can change their password. | fail | staff who also hold CIS access can use the CIS Security page (same WORKFORCE account) | no own page to change the password in the Booking staff admin | F-06 |
| V6.2.3 | Password change functionality requires the user's current and new password. | n.a. | no password change function in Booking (see V6.2.2); same method as the November round. Becomes a requirement once F-06 adds the page, so the next round counts it pass or fail |  | F-06 |
| V6.2.4 | Passwords submitted during account registration or password change are checked against an available set of … | fail | user_pool_tier ESSENTIALS | no check against common passwords | F-05 |
| V6.2.5 | Passwords of any composition can be used, without rules limiting the type of characters permitted. There must … | fail | Infra `identity.tf:465-468` | the WORKFORCE policy still requires character classes (ASVS 5 asks for length only) | F-04 |
| V6.2.6 | Password input fields use type=password to mask the entry. Applications may allow the user to temporarily … | pass | Cognito managed login (inherited) |  |  |
| V6.2.7 | "paste" functionality, browser password helpers, and external password managers are permitted. | pass | Cognito managed login (inherited) |  |  |
| V6.2.8 | The application verifies the user's password exactly as received from the user, without any modifications … | pass | Cognito compares the password as entered |  |  |
| V6.3.1 | Controls to prevent attacks such as credential stuffing and password brute force are implemented according to … | pass | as documented in [Staff sign-in protections](staff-sign-in-protections.md) |  |  |
| V6.3.2 | Default user accounts (e.g., "root", "admin", or "sa") are not present in the application or are disabled. | pass | admin-create only WORKFORCE pool; no default account |  |  |
| V6.4.1 | System generated initial passwords or activation codes are securely randomly generated, follow the existing … | pass | staff are created by CIS with the temporary password suppressed and sign in with a short-lived e-mail code | note: 7-day temporary passwords on the pool; set 1 day with F-04 |  |
| V6.4.2 | Password hints or knowledge-based authentication (so-called "secret questions") are not present. | pass | no hints or secret questions (Cognito) |  |  |
| V7.2.1 | The application performs all session token verification using a trusted, backend service. | pass | `backend/app/auth/staff.py:693-707` verifies every bearer token |  |  |
| V7.2.2 | The application uses either self-contained or reference tokens that are dynamically generated for session … | pass | Cognito access tokens; no static shared secret opens a staff route |  |  |
| V7.2.3 | If reference tokens are used to represent user sessions, they are unique and generated using a … | fail | the view-as session is a random reference id checked on every request | partial: the view-as session id has 122 random bits (ASVS asks for 128) | F-09 |
| V7.2.4 | The application generates a new session token on user authentication, including re-authentication, and … | pass | new Cognito tokens at every sign-in |  |  |
| V7.4.1 | When session termination is triggered (such as logout or expiration), the application disallows any further … | fail | logout revokes the refresh token and clears the cookies (`frontend/app/api/auth/logout/route.ts:3-9`, `frontend/lib/session.ts:77-79`) | partial: the 15-minute access token stays valid at the API until it expires (no deny list) | F-07 |
| V7.4.2 | The application terminates all active sessions when a user account is disabled or deleted (such as an … | fail | a Booking row switched off is refused at once (`backend/app/auth/staff.py:11`, `:768`) | partial: a staff disable made in CIS reaches Booking only when the access token expires | F-08 |
| V8.1.1 | Authorization documentation defines rules for restricting function-level and data-specific access based on … | pass | `CONTEXT.md` section "Staff authentication and permissions"; `backend/app/auth/staff.py:145` `PERMISSIONS` |  |  |
| V8.2.1 | The application ensures that function-level access is restricted to consumers with explicit permissions. | pass | `require(permission)` on every route (`backend/app/auth/staff.py:772`) |  |  |
| V8.2.2 | The application ensures that data-specific access is restricted to consumers with explicit permissions to … | pass | B2B data limited to the agency of the service token (`backend/app/auth/m2m.py`); custom roles per record kind |  |  |
| V8.3.1 | The application enforces authorization rules at a trusted service layer and doesn't rely on controls that an … | pass | every decision in the API; the BFF only forwards |  |  |
| V9.1.1 | Self-contained tokens are validated using their digital signature or MAC to protect against tampering before … | pass | `backend/app/auth/identity_verifier.py` (byte copy of the CIS verifier) |  |  |
| V9.1.2 | Only algorithms on an allowlist can be used to create and verify self-contained tokens, for a given context. … | pass | RS256 only (`identity_verifier.py:45`, `:308`) |  |  |
| V9.1.3 | Key material that is used to validate self-contained tokens is from trusted pre-configured sources for the … | pass | keys only from the issuer's JWKS |  |  |
| V9.2.1 | Verify that, if a validity time span is present in the token data, the token and its content are accepted … | pass | `exp` with bounded leeway |  |  |
| V10.4.1 | The authorization server validates redirect URIs based on a client-specific allowlist of pre-registered URIs … | pass | Cognito (inherited): exact `callback_urls` per client |  |  |
| V10.4.2 | Verify that, if the authorization server returns the authorization code in the authorization response, it can … | pass | Cognito (inherited) |  |  |
| V10.4.3 | The authorization code is short-lived. The maximum lifetime can be up to 10 minutes for L1 and L2 … | pass | Cognito (inherited) |  |  |
| V10.4.4 | For a given client, the authorization server only allows the usage of grants that this client needs to use. … | pass | `allowed_oauth_flows = ["code"]` |  |  |
| V10.4.5 | The authorization server mitigates refresh token replay attacks for public clients, preferably using … | n.a. | confidential client with refresh-token rotation |  |  |
| V11.3.1 | Insecure block modes (e.g., ECB) and weak padding schemes (e.g., PKCS#1 v1.5) are not used. | pass | AES-256-GCM envelope encryption of supplier bank details (`backend/app/suppliers/bank_crypto.py:3-5`) |  |  |
| V11.3.2 | Only approved ciphers and modes such as AES with GCM are used. | pass | AES-GCM only |  |  |
| V11.4.1 | Only approved hash functions are used for general cryptographic use cases, including digital signatures … | pass | no MD5 / SHA-1 in `backend/app` (git grep) |  |  |
| V12.1.1 | Only the latest recommended versions of the TLS protocol are enabled, such as TLS 1.2 and TLS 1.3. The latest … | pass | API Gateway domain `TLS_1_2` (Infra `custom_domains.tf:125`); ALB TLS 1.3 / 1.2 policy for the staff admin |  |  |
| V12.2.1 | TLS is used for all connectivity between a client and external facing, HTTP-based services, and does not fall … | pass | HTTPS only on the public listeners |  |  |
| V12.2.2 | External facing services use publicly trusted TLS certificates. | pass | ACM public certificates |  |  |
| V13.4.1 | The application is deployed either without any source control metadata, including the .git or .svn folders … | pass | `backend/Dockerfile` copies `app/` only; the admin image copies `.next/standalone`, static and public |  |  |
| V14.2.1 | Sensitive data is only sent to the server in the HTTP message body or header fields, and that the URL and … | pass | no token or secret in a URL (git grep of the routes and the BFF) |  |  |
| V14.3.1 | Authenticated data is cleared from client storage, such as the browser DOM, after the client or session is … | pass | logout clears every session cookie (`frontend/lib/session.ts:77-79`); localStorage holds the theme only |  |  |
| V15.1.1 | Application documentation defines risk based remediation time frames for 3rd party component versions with … | pass | root [vulnerability management](vulnerability-management.md) |  |  |
| V15.2.1 | The application only contains components which have not breached the documented update and remediation time … | pass | CI pip-audit (failing) and npm audit (failing on high) (`.github/workflows/ci.yml:146-159`) |  |  |
| V15.3.1 | The application only returns the required subset of fields from a data object. For example, it should not … | pass | explicit column lists (`SELECT *` only over explicit sub-selects, e.g. `backend/app/b2b/reads.py:113`) |  |  |
