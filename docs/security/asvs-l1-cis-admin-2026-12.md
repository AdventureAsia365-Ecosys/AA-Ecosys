---
id: SEC-08-cis-admin
title: "ASVS 5.0 L1 self-assessment - CIS admin (2026-12)"
description: OWASP ASVS 5.0 Level 1 self-assessment of the CIS staff admin and the CIS API behind it, per requirement, with evidence and follow-ups (AA-1276).
type: report
status: draft
owner: nghiep
audience: [engineer, cto, cio, agent]
applies_to: [aa-cis-api, aa-cis-admin]
last_reviewed: 2026-12-08
review_every_days: 90
related: [SEC-08, SEC-01, SEC-03, SEC-08-staff-sign-in]
---

# ASVS 5.0 L1 self-assessment - CIS admin (2026-12)

Scope: the CIS staff admin (`frontend/`, Next.js on ECS), the CIS API it calls (`api/`, FastAPI on ECS behind API Gateway) and the WORKFORCE identity configuration (AA-CIS-Infra). Read at AA-CIS-App `0f5bc6a2`, AA-CIS-Infra `51edd4ad`. The public tour API (`/v1/tours`, machine clients) and the tenant Content studio are out of scope.

Method: OWASP ASVS 5.0.0 Level 1 (70 requirements), code and configuration read at one commit, local checks only (`git grep`, the repo's own CI gates); no request was sent to a live host. Status per requirement: pass, fail or n.a.; a partly met requirement is a **fail** with "partial" in the gap line. Controls provided by Cognito managed login are marked "inherited". Requirement texts are shortened from the ASVS 5.0.0 release (CC BY-SA 4.0). The root repo is public (SEC-06), so a gap line names the control only; the detail of each open gap is in the private ISMS evidence store. Follow-up ids (F-nn) are listed on the [overview page](asvs-l1-2026-12.md).

## Counts

| Chapter | pass | fail | n.a. |
|---|---|---|---|
| V1 Encoding and Sanitization | 7 | 1 | 0 |
| V2 Validation and Business Logic | 3 | 1 | 0 |
| V3 Web Frontend Security | 6 | 1 | 1 |
| V4 API and Web Service | 0 | 1 | 1 |
| V5 File Handling | 1 | 3 | 0 |
| V6 Authentication | 11 | 2 | 0 |
| V7 Session Management | 3 | 2 | 1 |
| V8 Authorization | 4 | 0 | 0 |
| V9 Self-contained Tokens | 4 | 0 | 0 |
| V10 OAuth and OIDC | 4 | 0 | 1 |
| V11 Cryptography | 3 | 0 | 0 |
| V12 Secure Communication | 3 | 0 | 0 |
| V13 Configuration | 1 | 0 | 0 |
| V14 Data Protection | 1 | 1 | 0 |
| V15 Secure Coding and Architecture | 3 | 0 | 0 |
| **Total (70)** | **54** | **12** | **4** |

## Requirements

| ID | Requirement (shortened) | Status | Evidence | Gap or note | Follow-up |
|---|---|---|---|---|---|
| V1.2.1 | Output encoding for an HTTP response, HTML document, or XML document is relevant for the context required … | pass | React escaping in the admin; mail HTML escapes every value (`api/services/staff_invite.py:190`) |  |  |
| V1.2.2 | When dynamically building URLs, untrusted data is encoded according to its context (e.g., URL encoding or … | pass | `frontend/app/_kit/MarkdownView.tsx:7` (links: https / mailto only); React blocks `javascript:` URLs |  |  |
| V1.2.3 | Output encoding or escaping is used when dynamically building JavaScript content (including JSON), to avoid … | pass | `frontend/app/layout.tsx:37-46` fixed inline scripts with a nonce; JSON built by `JSON.stringify` / FastAPI |  |  |
| V1.2.4 | Data selection or database queries (e.g., SQL, HQL, NoSQL, Cypher) use parameterized queries, ORMs, entity … | pass | asyncpg `$n` parameters (e.g. `api/routers/admin_waves.py:100-102`); f-string SQL only with fixed identifiers (spot check) | note: no lint rule guards f-string SQL (Booking runs ruff S608) |  |
| V1.2.5 | The application protects against OS command injection and that operating system calls use parameterized OS … | pass | `api/services/delivery_range.py:217` `create_subprocess_exec` with a fixed argument list; no shell |  |  |
| V1.3.1 | All untrusted HTML input from WYSIWYG editors or similar is sanitized using a well-known and secure HTML … | fail | `frontend/app/_kit/MarkdownView.tsx:290` (`skipHtml`), `frontend/app/_kit/MermaidDiagram.tsx:97` (DOMPurify) | partial: AI-written HTML leaving the platform is cleaned by an in-house allow-list sanitizer, not a well-known library | F-12 |
| V1.3.2 | The application avoids the use of eval() or other dynamic code execution features such as Spring Expression … | pass | `git grep 'eval(\|exec(\|new Function('` over api, services, shared, worker, frontend: no hit |  |  |
| V1.5.1 | The application configures XML parsers to use a restrictive configuration and that unsafe features such as … | pass | `api/services/docs_reader.py:149` refuses entity declarations before `ET.fromstring` (`:278`); the stdlib parser fetches no external entity |  |  |
| V2.1.1 | The application's documentation defines input validation rules for how to check the validity of data items … | fail | Pydantic request models; `docs/context/staff-roles.md` | no input-validation document per data item (rules live in code) | F-03 |
| V2.2.1 | Input is validated to enforce business or functional expectations for that input. This should either use … | pass | Pydantic v2 request models and allow-lists (e.g. `api/routers/admin_waves.py:98` status allow-list) |  |  |
| V2.2.2 | The application is designed to enforce input validation at a trusted service layer. While client-side … | pass | all checks in the FastAPI API; the admin BFF only forwards |  |  |
| V2.3.1 | The application will only process business logic flows for the same user in the expected sequential step … | pass | state checked on the server: source liveness before a pipeline step (`api/routers/admin_pipeline/uploads.py:303`); the Security page flow order (root ADR 0006d decision 3, `frontend/lib/securityFlows.ts`) |  |  |
| V3.2.1 | Security controls are in place to prevent browsers from rendering content or functionality in HTTP responses … | pass | API `api/middleware/security_headers.py:23-25` (nosniff); admin `frontend/lib/securityHeaders.ts:25-27`; proxied files get a sandbox CSP (`frontend/lib/upstreamHeaders.ts:10`) |  |  |
| V3.2.2 | Content intended to be displayed as text, rather than rendered as HTML, is handled using safe rendering … | pass | React text rendering; Markdown without raw HTML (`MarkdownView.tsx:290`) |  |  |
| V3.3.1 | Cookies have the 'Secure' attribute set, and if the '\__Host-' prefix is not used for the cookie name, the … | fail | cookies are Secure, HttpOnly, SameSite=Lax (`frontend/lib/cognito.ts:523-527`) | partial: the staff session cookies have no `__Host-` / `__Secure-` name prefix | F-02 |
| V3.4.1 | A Strict-Transport-Security header field is included on all responses to enforce an HTTP Strict Transport … | pass | `Strict-Transport-Security: max-age=63072000; includeSubDomains` on the API (`api/middleware/security_headers.py:25`) and the admin (`frontend/lib/securityHeaders.ts:26`) |  |  |
| V3.4.2 | The Cross-Origin Resource Sharing (CORS) Access-Control-Allow-Origin header field is a fixed value by the … | pass | no CORS middleware on the deployed API (`api/main.py:300-317`: localhost origins only off ECS) |  |  |
| V3.5.1 | Verify that, if the application does not rely on the CORS preflight mechanism to prevent disallowed … | pass | `frontend/lib/crossSiteGuard.ts:8` on every BFF write; SameSite=Lax session cookies |  |  |
| V3.5.2 | Verify that, if the application relies on the CORS preflight mechanism to prevent disallowed cross-origin use … | n.a. | no reliance on CORS preflight (no CORS) |  |  |
| V3.5.3 | HTTP requests to sensitive functionality use appropriate HTTP methods such as POST, PUT, PATCH, or DELETE … | pass | writes are POST / PUT / PATCH / DELETE; GET routes read only (spot check of `api/routers/admin*.py`) |  |  |
| V4.1.1 | Every HTTP response with a message body contains a Content-Type header field that matches the actual content … | fail | FastAPI `JSONResponse` (`application/json`); admin HTML `text/html; charset=utf-8` | partial: API JSON responses carry no charset parameter | F-01 |
| V4.4.1 | WebSocket over TLS (WSS) is used for all WebSocket connections. | n.a. | no WebSocket |  |  |
| V5.2.1 | The application will only accept files of a size which it can process without causing a loss of performance … | fail | explicit 5 MB caps on brand files (`api/routers/admin_pipeline/brand_identity.py:365`, `:409`); API Gateway caps a request at 10 MB | partial: one upload path has no explicit size limit | F-10 |
| V5.2.2 | When the application accepts a file, either on its own or within an archive such as a zip file, it checks if … | fail | content-type allow-list on brand files (`brand_identity.py:366-369`); `.docx` suffix check on briefs | partial: an uploaded document's type is the declared one, not read from its bytes | F-10 |
| V5.3.1 | Files uploaded or generated by untrusted input and stored in a public folder, are not executed as server-side … | pass | uploads go to private S3 buckets and are never served from a web folder |  |  |
| V5.3.2 | When the application creates file paths for file operations, instead of user-submitted filenames, it uses … | fail | S3 keys from a UUID plus a sanitised file name (`uploads.py:24`, `brand_identity.py:412-413`) | partial: one admin route takes the storage location of the file it reads from the request | F-10 |
| V6.1.1 | Application documentation defines how controls such as rate limiting, anti-automation, and adaptive response … | pass | [Staff sign-in protections](staff-sign-in-protections.md) (this change) |  |  |
| V6.2.1 | User set passwords are at least 8 characters in length although a minimum of 15 characters is strongly … | pass | Infra `accounts/aa365/identity.tf:464` WORKFORCE `minimum_length = 16` |  |  |
| V6.2.2 | Users can change their password. | pass | Security page `/security` (`frontend/app/security/`, `frontend/lib/securityFlows.ts:230`; root ADR 0006d) |  |  |
| V6.2.3 | Password change functionality requires the user's current and new password. | pass | `ChangePassword` with `PreviousPassword` whenever the user has a password (`frontend/lib/securityFlows.ts:230-236`) |  |  |
| V6.2.4 | Passwords submitted during account registration or password change are checked against an available set of … | fail | user_pool_tier ESSENTIALS | no check against common passwords on the Security page or at first sign-in | F-05 |
| V6.2.5 | Passwords of any composition can be used, without rules limiting the type of characters permitted. There must … | fail | Infra `identity.tf:465-468` | the WORKFORCE policy still requires character classes (ASVS 5 asks for length only) | F-04 |
| V6.2.6 | Password input fields use type=password to mask the entry. Applications may allow the user to temporarily … | pass | Cognito managed login (inherited); Security page inputs `type=password` (`frontend/app/security/PasswordRules.tsx:126-133`) |  |  |
| V6.2.7 | "paste" functionality, browser password helpers, and external password managers are permitted. | pass | Cognito managed login (inherited); `autoComplete` current-password / new-password, no paste block |  |  |
| V6.2.8 | The application verifies the user's password exactly as received from the user, without any modifications … | pass | Cognito compares the password as entered; the page sends it untouched |  |  |
| V6.3.1 | Controls to prevent attacks such as credential stuffing and password brute force are implemented according to … | pass | as documented in [Staff sign-in protections](staff-sign-in-protections.md): Cognito lockout (inherited), authenticator for administrators (root ADR 0006c) |  |  |
| V6.3.2 | Default user accounts (e.g., "root", "admin", or "sa") are not present in the application or are disabled. | pass | admin-create only; no default account; break-glass is a named account with an authenticator (root ADR 0006) |  |  |
| V6.4.1 | System generated initial passwords or activation codes are securely randomly generated, follow the existing … | pass | staff are created with the temporary password suppressed (`docs/context/staff-roles.md:436-440`) and sign in with a short-lived e-mail code | note: the pool still allows 7-day temporary passwords (`identity.tf:469`); set 1 day with F-04 |  |
| V6.4.2 | Password hints or knowledge-based authentication (so-called "secret questions") are not present. | pass | no hints or secret questions (Cognito) |  |  |
| V7.2.1 | The application performs all session token verification using a trusted, backend service. | pass | `api/middleware/staff_bearer.py` verifies every staff request with `api/core/identity_verifier.py:280` |  |  |
| V7.2.2 | The application uses either self-contained or reference tokens that are dynamically generated for session … | fail | staff sessions are Cognito access tokens (15 min) and refresh tokens | partial: a shared viewer credential path for preview deployments is still in the code | F-11 |
| V7.2.3 | If reference tokens are used to represent user sessions, they are unique and generated using a … | n.a. | no reference tokens for staff sessions (Cognito tokens; view-as is a signed token) |  |  |
| V7.2.4 | The application generates a new session token on user authentication, including re-authentication, and … | pass | new Cognito tokens at every sign-in; the Security step-up gets its own tokens (root ADR 0006d) |  |  |
| V7.4.1 | When session termination is triggered (such as logout or expiration), the application disallows any further … | fail | sign-out revokes the refresh token and expires the cookies (`frontend/app/api/auth/admin-logout/route.ts:88-106`) | partial: the 15-minute access token stays valid at the API until it expires (no deny list) | F-07 |
| V7.4.2 | The application terminates all active sessions when a user account is disabled or deleted (such as an … | pass | Staff › Disable: row inactive, `AdminDisableUser`, `AdminUserGlobalSignOut` (`docs/context/staff-roles.md:436-440`); every request re-reads the row (`api/core/staff_identity.py:31`) |  |  |
| V8.1.1 | Authorization documentation defines rules for restricting function-level and data-specific access based on … | pass | `docs/context/staff-roles.md`; capability list `api/core/staff_authz.py:206` |  |  |
| V8.2.1 | The application ensures that function-level access is restricted to consumers with explicit permissions. | pass | `api/core/staff_authz.py:1041` `_enforce` per route capability |  |  |
| V8.2.2 | The application ensures that data-specific access is restricted to consumers with explicit permissions to … | pass | per-tenant book scope `api/core/tenant_scope.py:175`; RLS on the tenant tables |  |  |
| V8.3.1 | The application enforces authorization rules at a trusted service layer and doesn't rely on controls that an … | pass | decisions in the API; role headers rewritten from the verified token (`api/middleware/staff_bearer.py`) |  |  |
| V9.1.1 | Self-contained tokens are validated using their digital signature or MAC to protect against tampering before … | pass | `api/core/identity_verifier.py:280` (signature before claims) |  |  |
| V9.1.2 | Only algorithms on an allowlist can be used to create and verify self-contained tokens, for a given context. … | pass | RS256 only, `none` / `HS*` refused first (`identity_verifier.py:45`) |  |  |
| V9.1.3 | Key material that is used to validate self-contained tokens is from trusted pre-configured sources for the … | pass | keys only from the issuer's JWKS; `jku` / `x5u` / `jwk` / `x5c` never read (`identity_verifier.py:9-10`) |  |  |
| V9.2.1 | Verify that, if a validity time span is present in the token data, the token and its content are accepted … | pass | `exp` with bounded leeway (`identity_verifier.py:116-117`) |  |  |
| V10.4.1 | The authorization server validates redirect URIs based on a client-specific allowlist of pre-registered URIs … | pass | Cognito (inherited): exact `callback_urls` per client (Infra `identity.tf:688`) |  |  |
| V10.4.2 | Verify that, if the authorization server returns the authorization code in the authorization response, it can … | pass | Cognito (inherited): an authorization code is single use |  |  |
| V10.4.3 | The authorization code is short-lived. The maximum lifetime can be up to 10 minutes for L1 and L2 … | pass | Cognito (inherited): an authorization code lives 5 minutes |  |  |
| V10.4.4 | For a given client, the authorization server only allows the usage of grants that this client needs to use. … | pass | `allowed_oauth_flows = ["code"]` (Infra `identity.tf:683`) |  |  |
| V10.4.5 | The authorization server mitigates refresh token replay attacks for public clients, preferably using … | n.a. | confidential clients (client secret) with refresh-token rotation |  |  |
| V11.3.1 | Insecure block modes (e.g., ECB) and weak padding schemes (e.g., PKCS#1 v1.5) are not used. | pass | AES-256-GCM only (`frontend/lib/securitySeal.ts:40`) |  |  |
| V11.3.2 | Only approved ciphers and modes such as AES with GCM are used. | pass | AES-GCM only |  |  |
| V11.4.1 | Only approved hash functions are used for general cryptographic use cases, including digital signatures … | pass | SHA-256 / HMAC-SHA-256 for security uses; MD5 / SHA-1 only as non-security fingerprints (`api/routers/admin_decisions.py:351`, `api/routers/admin_content_quality.py:362`) |  |  |
| V12.1.1 | Only the latest recommended versions of the TLS protocol are enabled, such as TLS 1.2 and TLS 1.3. The latest … | pass | ALB `ELBSecurityPolicy-TLS13-1-2-2021-06` (Infra `modules/alb/main.tf:104`); API Gateway domains `TLS_1_2` |  |  |
| V12.2.1 | TLS is used for all connectivity between a client and external facing, HTTP-based services, and does not fall … | pass | the admin host has an HTTPS listener only; plain :80 is open to the VPC only (Infra `modules/alb/main.tf:78-92`) |  |  |
| V12.2.2 | External facing services use publicly trusted TLS certificates. | pass | ACM public certificates |  |  |
| V13.4.1 | The application is deployed either without any source control metadata, including the .git or .svn folders … | pass | `Dockerfile` copies `api/ shared/ services/ worker/` only; the admin image copies `.next/standalone`, static and public |  |  |
| V14.2.1 | Sensitive data is only sent to the server in the HTTP message body or header fields, and that the URL and … | fail | staff tokens travel in headers and cookies only | partial: hand-made tour preview links carry their capability token in the URL path by design | F-13 |
| V14.3.1 | Authenticated data is cleared from client storage, such as the browser DOM, after the client or session is … | pass | sign-out expires every session and view cookie (`admin-logout/route.ts:101-106`); localStorage holds UI preferences only |  |  |
| V15.1.1 | Application documentation defines risk based remediation time frames for 3rd party component versions with … | pass | root [vulnerability management](vulnerability-management.md) |  |  |
| V15.2.1 | The application only contains components which have not breached the documented update and remediation time … | pass | CI pip-audit gate and npm audit failing on high (`.github/workflows/ci.yml:164-188`) |  |  |
| V15.3.1 | The application only returns the required subset of fields from a data object. For example, it should not … | pass | rows mapped into explicit response shapes (e.g. `api/routers/admin_waves.py:103`) |  |  |
