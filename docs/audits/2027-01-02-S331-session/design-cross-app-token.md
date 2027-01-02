# Cross-app counts, slice B: audience-bound token and narrowed relays

Design of 02/01/2027 (session S331), kept for AA-1497. Slice A is live.

## Slice B: audience-bound token and narrowed relays

### 3.1 What is wrong today

A token the relay forwards is a full staff token. Anyone who obtained it on the receiving side could use it on the sender's
staff API for up to 15 minutes. Two older relays have the same property: CIS to CRM `/crm/ops/v1` (`relay_authorization`,
named in 29 CIS API files, writes included) and CIS to Booking `/booking/ops/checks`.

### 3.2 Options

| Option | For | Against |
|---|---|---|
| **B1. Cognito resource binding** (the ADR's choice) | Cognito signs; no new key or service; receivers verify as today; the refresh keeps `aud` | A second redirect at sign-in; one resource per request; must be tried first (3.4) |
| B2. Each app signs a 60 s token for its peer | No redirect; truly single use | Receivers trust an identity the sender claims, which ADR 0025 rejected for M2M; new keys |
| B3. Stay with Phase A | Nothing to build | Not allowed for prod or a paying agency |

**Recommended: B1.** B2 is the fallback if the trial in 3.4 fails; it then needs an ADR amendment.

### 3.3 Design of B1

**Verifier (CIS canonical copy, then three byte copies).** One new field on `IssuerConfig`: `resource: str = ""`.

- Empty (the default): a token with any `aud` claim is refused, 401. This is the ADR's `forbid_aud`, and every existing
  client-id config gets it without being edited, so none can be forgotten.
- Set: `aud` must be exactly that one value.
- Configs with `audience_claim="aud"` keep their own rule.
- AWS documents that client-credentials tokens cannot be resource-bound, so the M2M configs should not be affected.

**Serve routes.** `resource` set, and `scope` exactly the counts scope. Partner must get a **separate verifier** for the
`workqueue` class: today it shares one verifier with all classes (`workqueue_guard._verify`), and one issuer cannot hold both
rules. While `PHASE_B_LIVE` is false, Dev accepts the old or the narrow token; once true, only the narrow one. This is code,
not a setting: it is a security boundary.

**Minting, in each staff web app.** Right after the normal sign-in callback, one more authorize with the counts scope and
`resource`, its own state and PKCE. The BFF checks scope, `aud`, client and the same `sub`; anything else is discarded.

- The narrow access token goes in its own sealed cookie, limited to the peers path. Its refresh token goes in another,
  limited to the auth path.
- A failure never blocks sign-in: the counts show "did not answer" until the next sign-in.

**Relay.** The BFF sends the full token as today (its own API verifies it) plus `X-AA-Counts-Token`. The BFF always drops
that header from the browser. The API verifies the narrow token itself, compares `sub`, and forwards only that one. The
header is added to log and Sentry scrubbing.

**Older relays.** CIS to CRM needs its own resource and scope, hence a second extra redirect on the CIS sign-in only.
Booking `/booking/ops/checks` must not reuse either token; decide there between its own resource and a machine credential,
since it reads a registry and not a person's data. Separate PR set, same gate.

**Cognito / Terraform.** One resource server on the WORKFORCE pool, its scope added to `cis-admin`, `booking-staff` and
`crm-staff` only, callback URLs for the second step. No database migration. `workqueue` client ids and peer origins must be
set explicitly for any environment outside Dev.

**ADR wording to correct.** It names the resource server `https://workqueue.<zone>` and the scope `workqueue/counts.read`.
Cognito scopes are `<identifier>/<scope>`, so these do not match. Either the identifier is `workqueue` and the URL is used
only as `resource`, or the scope is `https://workqueue.<zone>/counts.read`. AWS's own example uses the first form. The trial
settles it.

### 3.4 Trial on Dev first (no resource server needed)

AWS lets `resource` be any URL, so an E2E sign-in with the normal scopes can answer:

1. Does the second authorize go through without a page? One AWS article says managed login asks the person to confirm the
   existing session. The session cookie lasts one hour and the WORKFORCE pool has no session tracking configured.
2. Does the second token keep the same `amr`? If not, every administrator gets `mfa_required` from the peers. This can
   stop B1.
3. Does a refresh with rotation keep `aud`?
4. Do the groups and e-mail still arrive through the pre-token trigger?

The same token is the probe for step 1 below: today a full staff route should accept it; afterwards it must answer 401.

### 3.5 Rollout order (mandatory, ADR 6.3)

| Step | Repos | Proof |
|---|---|---|
| 0. Trial | none | Results in the implementation notes |
| 1. Verifier rule | CIS, then Booking, Partner, TripPlanner | Copies identical; live probe with an `aud` token: 401 in all four |
| 2. Resource server and scope | Infra, linking the four probes | Plan reviewed |
| 3. Serve routes accept the narrow token too | CIS, Booking, Partner | Wrong scope, wrong `aud`, missing either: 401 |
| 4. Mint and relay the narrow token | CIS, Booking, Partner | Serve logs show narrow tokens only |
| 5. Refuse the full token; `PHASE_B_LIVE = True` | CIS, Booking, Partner | A full `crm-staff` token on a serve route: 401 |
| 6. Older relays | CIS, Partner, Booking, Infra | Full token refused there |

Each of steps 1 to 6 gets an independent security review against ADR 0025 6.8 and 6.9. Undo runs in reverse; never remove
step 1 while the resource server exists.

### 3.6 Now or later

Later is allowed: `PHASE_B_LIVE = False` keeps every edge off outside Dev whatever a setting says. Step 0 and step 1 are
worth doing early: small, no Terraform, and they show whether B1 works before a prod date depends on it.

### 3.7 Risks

- The trial fails on the prompt or on `amr`: B1 stops, and B2 needs a decision.
- The CIS sign-in gains up to two redirects.
- Step 1 touches every sign-in check in four apps. A mistake locks people out, so it ships one app at a time with a
  sign-in check after each.
- Larger cookies on the staff hosts; measure against the proxy's header limit.

