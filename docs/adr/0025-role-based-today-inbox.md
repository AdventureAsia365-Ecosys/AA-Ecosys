# ADR 0025: Role-based Today inbox across the apps (D5 IA by task)

- **Status:** **Accepted** 08/12/2026 (S308, tech lead). The tech lead read the S308 role-UX advisory (round 1: three
  concepts, three judges, six questions) and answered:
  1. D5 = concept A, "Today inbox", with the grafts from concepts B and C (decision 4).
  2. The business owner's home is Booking `/today`. CIS items show there as "CIS" rows with links. The Engineering
     group is hidden for her.
  3. Cross-app "what waits on me" counts are **built fully**, not deferred. They carry counts only (no money, no
     names), use the person's own WORKFORCE token, and the receiving app re-checks permission. A thorough security
     review is part of the work.
  4. The `content` role may open Photos, Place cards and Places, with a clear statement of what the role does.
  5. ADR 0019 d7 is **kept**: an agency lands on tour content first. Round-1 question 5 ("CRM first") is **rejected**.
     Every agency member reads AA tours and AA prices.
  6. The staff preset of the content + booking staff member: advise in depth (advice given in the S308 role guide;
     no code decision here, see decision 10).

  Nothing is built yet. Slices follow under the epics AA-1202 (CIS), AA-1205 (Booking) and AA-1206 (Partner).
  On the same day the tech lead approved every round-2 proposal and described the real three-person team: see
  "Note S308 (08/12/2026): decisions and the real team" at the end.
- **Origin:** the S308 role-UX advisory: round-1 memo (per-app inventories, a role catalogue of 14 roles across 4
  apps, concepts A/B/C with mock-ups, three independent judges) and three round-2 lanes (security design of the
  cross-app counts, content role and agency model, impact on the current pages). The advisory files are filed with
  the S308 session audits.
- **Amends:**
  - [ADR 0006](0006-ecosystem-identity.md) §8 rule 6: one new route class per staff API, `workqueue`, accepts the
    **other** apps' staff clients on exactly one GET route that returns counts only (decision 6). Rule 10 (resource
    binding) is switched on for that route class in Phase B.
  - [ADR 0019](0019-b2b-only-ecosystem-model.md) d7: kept and made concrete (decision 8); see its Note S308.
- **Respects, unchanged:**
  - ADR 0002 (only CIS writes content) and ADR 0019 invariant 4 (tenants see content only; QA, held items and flags
    stay in AA Admin).
  - ADR 0006b d4: a CIS event never grants a CRM role, and the CRM role is written only by the tenant owner or admin.
  - ADR 0006c: each staff API checks administrator MFA itself.
  - [ADR 0016](0016-one-design-system-guarded-kit-copies.md): new components are written once in the CIS canonical
    kit core and synced as guarded byte copies.
  - ADR 0003a (one job table per owner) and the My work rule of AA-1156 / AA-1159: a tile counts with the exact
    `WHERE` of its list page.
  - The standing rules "every threshold is editable in admin", "no issue IDs in the UI" and "every new paid service
    needs its own yes".
- **Scope:** AA-CIS-App, AA-Booking, AA-Partner, AA-TripPlanner-Web, AA-CIS-Infra and root.
- **Related Linear:** AA-1234 (kit NeedsYouNow, waiting on D5), AA-1202, AA-1205, AA-1206 (epics), AA-1254, AA-1318,
  AA-1340, AA-1261, AA-1240, AA-1241, AA-1296, AA-1343, AA-1347, AA-1386.

## Context

### About 215 pages, menus ordered by system

| App | Pages (routes) | Menu today | Real users today |
|---|---|---|---|
| CIS admin | 63 | 8 groups, 57 entries | tech lead; business owner rarely |
| Booking staff admin | 44 | 7 groups, 28 entries | tech lead, business owner |
| Partner staff console `/staff` | 7 | 2 tabs (Ops releases, Support) | E2E identities only |
| Partner CRM + Content studio | 85 (52 CRM, 28 studio, 5 entry pages) | CRM 22 entries + about 20 settings pages; studio 14 entries | E2E identities; first pilot agency soon |
| TripPlanner (travellers) | 16 | site menu + planner | no real travellers yet |

The apps already filter the menu by permission, so a 403 is rare. The problems are elsewhere:

- **The menu follows the system, not the work.** Every person sees the same groups in the same order (CIS: Home,
  Tenants, AA Catalogue, Tenant content QA, AI & spend, Writing Lab, Trade, Platform; Booking: B2B, Sales,
  Operations, Supply). Nothing says "this is your work".
- **The business owner and the tech lead share the role `admin`** (CIS preset `business_owner`, CIS migration 465;
  Booking `admin`). She sees all 57 CIS entries, including Infra limits, API Docs, Data model, UI kit, Delivery and Web
  Vitals, and 20 Booking tiles.
- **Only some roles have a "my work" page.** CIS: 4 of 9 roles land on `/admin/my-work`; `customer_success`, `support`
  and `finance` land on the tenant table, `ai_ops` on a 4,250 px AI gateway page. Booking: everyone lands on `/`.
  Partner `/staff` is a redirect. Agency people always land in the Content studio (`web/proxy.ts`).
- **Four different "needs me" numbers** for the tech lead (My work, status page, Alerts, bell) that do not link to each
  other. The bell shows raw event keys (`spend_budget_alert`), at most 10, with no "see all".
- **Business owner:** no business page; profit sits two clicks deep and shows a 54.7 % margin that includes cases
  with no cost yet; the decisions only she may take (pay a supplier, change a supplier's bank account, contract
  terms) are mixed into ops tiles.
- **Content:** 15 AA Catalogue entries named after pipeline steps (Upload (S0), Rewrite (S1)); Review Queue asks the
  reviewer's name with `prompt()` although the person is signed in; the `content` role cannot open Photos, Place
  cards or Places, although choosing a cover photo is part of making a tour.
- **Pricing:** approvals sit on 7 pages with 5 different "pending" designs; an agency tier change is written at once,
  with no second person.
- **B2B desk:** no inbox sorted by deadline; Accept on an on-request line posts to the agency CRM in one click, with
  no confirm; "Trip checks overdue" counts trips that already departed (16 of 23).
- **Finance:** one route under two menu names; "Issue invoice" takes a legal invoice number with no confirm.
- **Agency:** a consultant who uses only the CRM sees "No Content studio access" at each sign-in; the agency owner
  needs 9 steps (about 27 s) to reach the CRM; the CRM home is the same for owner, consultant and assistant.
- **Traveller:** the page promises "an advisor will do it" while the last button can only share (`410 b2b_only`); no
  "continue your trip".
- **Everywhere:** technical codes on screen (S0/S1/T9, account labels, UUIDs, UTC times), and hard-coded "late"
  thresholds (T-21; 14/30/60/120-day windows; break-glass 15–60 min).

### What already exists

- **My work** in CIS (`api/routers/admin_my_work.py`, 12 tiles) and Booking (`backend/app/my_work.py`, 20 tiles by
  capability, `available: false` per tile), each tile counted with the `WHERE` of its list page and pinned by parity
  tests. Partner `/staff` has no summary yet (AA-1340).
- **One WORKFORCE pool** with the staff clients `cis-admin`, `booking-staff`, `crm-staff`, `breakglass` and
  `academy-web`. Access tokens live 15 min, refresh tokens 12 h (break-glass 1 h), revocation is on. The pre token
  trigger is client-independent, so every staff access token carries the same filtered `cognito:groups` and e-mail.
- **Relay precedents:** CIS relays the person's own `cis-admin` token to Partner `/crm/ops/v1` (`crm_console.py`,
  allow-list of method and path, timeouts, no body logging, nothing relayed in view-as). Booking accepts `cis-admin`
  on `GET /booking/ops/checks` only (AA-1171). CIS keeps `academy-web` in its own route class `/learn/v1` (ADR 0022).
- **Tokens sit in httpOnly cookies** on each app's own host, so a browser cannot call a peer with credentials: any
  cross-app read must happen server side.
- **No edge cache** on the staff APIs (CRM edge `CachingDisabled`, no API Gateway cache cluster on CIS or Booking).

## Decision

### Decision 1 — Today inbox in every app (concept A)

Every app opens on a **Today** page: a list of named items that wait on **this person**, ordered in five bands:

**Late → Due today → Decide → Do → Watch.**

- Each row has an age ("waiting 3 days"), a due chip and **one** action.
- **Watch** rows never count toward the badge.
- A large backlog (for example 312 tours without a cover photo) is **one** folded row that opens the oldest item.
- KPI tiles (at most 4) sit **below** the list.
- A person who holds several roles sees all their work in one list; role chips filter it (decision 4).
- Today grows out of My work: same tiles, same `WHERE`, more fields. No parallel component and no second count.

### Decision 2 — `open_items.v1`: the shape of one app's own Today

Each app's Today reads its **own** API, as an additive extension of the existing My work summary
(`GET /admin/my-work/summary`, `GET /booking/my-work/summary`, a new `GET /crm/staff/v1/today` and `GET /crm/v1/today`).
The kit component NeedsYouNow renders it.

```json
{
  "contract": "open_items.v1",
  "app": "booking",
  "as_of": "2026-12-08T01:12:00Z",
  "queues": [
    {
      "key": "b2b_on_request",
      "band": "late",
      "severity": "warn",
      "counted": 3,
      "late": 1,
      "due_today": 0,
      "due_at": "2026-12-08T10:00:00Z",
      "counts_toward_total": true,
      "href": "/b2b-desk?tab=on-request&sort=deadline",
      "available": true,
      "items": [{"id": "…", "label": "…", "href": "…", "age_s": 259200, "due_at": "…"}]
    }
  ]
}
```

Rules:

1. **Same app only.** `items[]`, labels, ids and hrefs never leave the app that owns them. Cross-app data is
   decision 6, counts only.
2. `items[]` holds at most 5 entries per queue and is returned only when asked (`?items=N`), so the existing callers
   are unchanged.
3. `counted`, `late` and `due_today` use the list page's `WHERE` helper (the My work parity rule extends to `items[]`).
4. `late` and `due_today` come from the owning app's own due column. `due_today` = due by 23:59 ICT today and not
   late. `null` means the queue has no due date, never 0.
5. Every threshold that colours "late" or sets a window comes from settings (CIS settings registry, Booking pricing
   policy, Partner ops settings, maker-checker), with today's values as defaults.
6. Existing tile keys and counts stay. Two count meanings are fixed on purpose and documented in the PR: Booking
   `trip_checks_overdue` counts future departures only, and `my_open_cases` is not shown to a caller without
   `trip_case.write`.
7. Times on screen are ICT. No UUIDs, pipeline codes or issue IDs in labels.

### Decision 3 — Navigation: Today, Your work, More, Engineering, Approvals

- Menu order in every staff app: **Today** first, then a pinned **Your work** group (4–8 entries chosen from the
  person's capability set), then **More**, folded, holding every existing group with its current labels and order.
- **No page is removed or renamed.** Ctrl-K still lists every page the person may open. A "moved to More" hint shows
  for 2 weeks. A menu lint requires every entry to sit in Your work or More.
- The six technical CIS pages (Infra limits, API Docs, Data model, UI kit, Delivery, Web Vitals) move to an
  **Engineering** group. It shows only with `ops.write` **and** without the business-owner marker. `ops.write` alone
  cannot hide it: the business owner is `admin`, and `admin` holds `ops.write`. `GET /admin/session` exposes the
  existing `is_business_owner` marker additively.
- Each staff app gets an **Approvals** page built on the kit ApprovalInbox (decision 4). Approval happens only inside
  the drawer: no row button, no bulk approve in v1.
- Area roots that only redirect today (`/admin/platform`, `/admin/lab`, `/admin/tenant-qa`, Partner `/staff`) become
  real pages at the same URL.

### Decision 4 — Grafts from concepts C and B

From C ("one AA hub"):

1. **Source chip with check time** ("Booking · checked 08:12 ICT"). Each source has its own timeout and keeps its last
   good number with its age, so one slow app never blanks the page. **"0 waiting" shows only when every source
   answered fresh.**
2. **The owning app counts.** A relay never recounts, refilters or sums (S300 found 25 / 73 / 80 for one queue).
3. A first-visit **"Your roles here"** card built from the person's full permission set, labelled per app. It
   replaces per-role cards when the person holds 3 roles or more.
4. The greeting names the next deadline, or splits "you approve" from "you made".
5. Role chips are built on the kit `savedViews.ts` and remember the last filter (AA-1296).
6. A **readable event-label registry** for the bell (`spend_budget_alert` becomes a sentence) and a "See all" page.
   Each app does its own; no cross-app bell.
7. Hosts and deep links come from configuration, never hard-coded Dev hosts.

From B ("role desks"):

1. **ApprovalInbox** as a kit component: DataTable + ChangeDiff + ProposeDrawer, tabs "To approve | My submissions
   waiting". It is the body of every Approvals page and replaces the 5 pending designs in Booking.
2. Role chips carry desk-style names ("Pricing", "B2B desk", "Finance").
3. Later, when a dedicated person holds one desk, a `workspaces[]` / `default_workspace` field on the staff preset
   can store the work profile, editable on Staff & access. **Not now.**
4. Empty states point to the next useful work ("Content has 25 items waiting"). A new agency consultant gets a
   3-step card: create a trip, find an AA tour, send a proposal.

### Decision 5 — Home per role

| Role | Home |
|---|---|
| Tech lead | CIS `/admin/today`: open problems, firing alerts, failed or held jobs, approvals, open break-glass sessions, a "Deploys: hold" chip while a job table is busy or a wave is open |
| Business owner | **Booking `/today`** (tech lead decision 2): band "Only you decide" (owner self-approvals, supplier bank changes, bills to pay, partner-terms clauses, billing changes), money this month (USD), Booking-own pilot agency table, "CIS" rows with links. In CIS she also lands on Today, with Engineering hidden |
| Content | CIS `/admin/today` |
| Pricing, B2B desk, finance | Booking `/today` |
| Customer success, support, tenant QA, AI ops | CIS `/admin/today` (they no longer land on a table) |
| Ops / support (CRM staff) | Partner `/staff` as a real Today page (AA-1340) |
| Agency owner, consultant, assistant | studio `/portal/today` first (decision 8), CRM `/home` one click away; CRM home becomes role-aware |
| Studio editor / viewer | studio `/portal/today` |
| Traveller | a "Continue your trip" card on TripPlanner |

The business-owner pilot agency table uses **Booking's own data** (B2B partners flagged pilot, holds, bookings,
invoices) plus a link to CIS Tenant 360. Per-agency CRM activity does not flow to Booking (decision 6). Platform cost
is a link to CIS spend; no amount crosses apps.

### Decision 6 — Cross-app counts: contract `workqueue.counts.v1` (built fully)

A person who works in several apps sees, on each app's Today and in the app switcher, how many items wait for them in
the other apps. The design below is the security baseline. An independent security review runs before each merge
(auth change, dev-phase rule).

#### 6.1 Shape

- `GET` only, no body, no query string. Any query parameter gives `400 no_params`; any other method `405` (CIS API
  Gateway answers 403, only GET exists).
- Response `200`, `Cache-Control: no-store`, strict model (extra fields forbidden):

```json
{
  "contract": "workqueue.counts.v1",
  "app": "booking",
  "checked_at": "2026-12-08T01:12:00Z",
  "access": "granted",
  "queues": [
    {"key": "b2b_on_request", "band": "late", "counted": 3, "late": 1, "due_today": 0, "available": true}
  ]
}
```

- `access` ∈ `granted`, `none`, `link_required`, `mfa_required`. `none` (no role, inactive, no group, unknown) returns
  `queues: []` and the chip is hidden. `link_required`: a valid group but never signed in to that app; the chip says
  "Open Booking once". `mfa_required`: the owning app's administrator MFA rule refused the session.
- `band` ∈ `late`, `due_today`, `decide`, `do`, `watch`. `counted`, `late`, `due_today` are integers 0–100000 or
  `null` (no due-date concept).
- `key` comes from a **closed enum per app** in the root registry `docs/contracts/rules/workqueue.registry.v1.json`
  (app → key → band, `counts_toward_total`, label, path, static query, `due`; in the rules folder like the traveller
  rules of `lead.submitted.v1`, because the contract checker reads every top-level JSON file as a JSON Schema
  contract; AA-1389). Each app holds a byte-identical copy. **Peers never send
  hrefs:** the page builds the link from the configured peer host + registry path + static query. Unknown keys are
  dropped.
- **No money, names, ids, `oldest_at`, filters or free text.** A contract lint refuses schema fields such as
  `amount`, `price`, `total_usd`, `name`, `email`, `id`, `tenant`, `agency`, `url`, `href`.

#### 6.2 Routes (six edges, each with its own switch)

Serve routes (the receiving side):

| App | Route | Accepts (WORKFORCE ×) |
|---|---|---|
| CIS | `GET /workqueue/v1/counts` (new top-level path, own guard, outside the staff path prefixes, like `/learn/v1`) | `booking-staff`, `crm-staff` |
| Booking | `GET /booking/workqueue/v1/counts` | `cis-admin`, `crm-staff` |
| Partner | `GET /crm/workqueue/v1/counts`, new route class `WORKQUEUE` | `cis-admin`, `booking-staff` |

Every serve route **refuses** the app's own client (its own pages use My work), `breakglass`, `academy-web`, every
preview client, the bridge, the PARTNER, EXTERNAL and M2M pools, and ID tokens.

Relay routes (called only by the app's own BFF): CIS `GET /admin/today/peers`, Booking `GET /booking/today/peers`,
Partner `GET /crm/staff/v1/today/peers`. Each returns `{peers: [{app, state, checked_at, age_s, queues}]}`. The relay
lives in the API next to the verifier (the `crm_console` precedent), so the Next.js BFF never forwards a token it has
not verified. Peer origins come from configuration; the path is a fixed constant per peer; no user input reaches the
URL.

#### 6.3 Authentication

**Phase A (Dev now, behind the switches).**

- The token is the person's own WORKFORCE access token, verified by the relaying app for this request. No new M2M
  client, no new secret, no change to the secrets register.
- **Token source.** The relay does **not** reuse CIS `platform_apps.relay_authorization`: that helper falls back to the
  raw request `Authorization` header when the middleware did not verify the request. The workqueue relay takes the
  token only from the verified request state (CIS `scope.state[STAFF_ACCESS_TOKEN]`, Booking `request.state`,
  Partner the guard's verified token) **together with** the verified `Principal`, and asserts inside the relay
  function that `principal.client_id` is the app's own staff client (`cis-admin`, `booking-staff`, `crm-staff`). No
  verified token or a different client: state `unavailable`, zero outbound calls. T2 therefore does not depend on the
  route under which the relay is mounted.
- The relay forwards nothing for view-as sessions, legacy password or preview credentials, break-glass and preview
  clients. The peer state is then `view_as` or `unavailable`, with zero outbound calls.
- **Self-service scope is never forwarded or accepted.** `cis-admin` and `booking-staff` allow the scope
  `aws.cognito.signin.user.admin` (`self_service = true` in the WORKFORCE clients of `identity.tf`), used by the
  step-up Security pages. Cognito's self-service APIs (`AssociateSoftwareToken`, `VerifySoftwareToken`,
  `SetUserMFAPreference`, `UpdateUserAttributes`, `GetUser`) check the scope, not `aud`, so a token holding that scope
  lets its holder enrol an authenticator on the person. In Phase A as in Phase B, the relay **refuses to forward**
  and every serve route **refuses** (`403 scope_refused`) any token whose `scope` contains
  `aws.cognito.signin.user.admin`. This also covers a step-up token that reaches the API by mistake.
- The token travels as one request-scoped value with its cache key, never in a module or global holder. https only,
  `follow_redirects=False`, only `Authorization`, `Accept` and a constant `User-Agent` (see the Note 29/12/2026 on the
  relay headers), never logged, never in a URL. Sentry's httpx integration would add `sentry-trace` and `baggage` to
  outbound calls: each app sets `trace_propagation_targets` so that the peer origins are excluded, and the header test
  asserts exactly those three.
- Each serve route has its **own verifier instance** with the exact pairs above. Peer clients are never added to the
  app's staff issuers; tests prove it. A configured peer client id equal to a staff client id fails closed (503), as
  in the CIS learn identity.
- The forwarded token carries the person's e-mail (the pre token trigger adds it for every client). Receivers never
  log `principal.email` on the serve path (log-capture test on the receiving side, 6.9).

**Phase B (part of "fully"; required before the first prod environment or the first paid tenant).** Cognito resource
binding (ADR 0006 rule 10): a WORKFORCE resource server `https://workqueue.<zone>` with the custom scope
`workqueue/counts.read`.

- **Scope pinned.** The second `/oauth2/authorize` sends exactly `scope=workqueue/counts.read` and
  `resource=https://workqueue.<zone>`: no `openid`, `email`, `profile` or `aws.cognito.signin.user.admin`. If `scope`
  were left out, Cognito would grant every scope the client allows, and the narrow token would carry the self-service
  scope (more dangerous than the Phase A token). The BFF checks the returned token: `scope` equals exactly
  `workqueue/counts.read` and `aud` equals the resource, otherwise it discards the token and the chips show
  `unavailable`.
- **Serve routes require both** `aud` = the workqueue resource **and** `scope` containing `workqueue/counts.read`, and
  keep refusing the self-service scope.
- **Every full staff route class refuses any token that carries an `aud` claim** (`forbid_aud`, a new per-`IssuerConfig`
  rule in the byte-identical shared verifier, CIS canonical copy first). The rule is set per `IssuerConfig`, so
  Booking's BRIDGE config (`audience_claim = "aud"`) keeps working.
  **Note 29/12/2026:** the BRIDGE config no longer exists; see the note of that date at the end.
- **Rollout order (mandatory).** Today the verifier ignores `aud` for the Cognito profile (`verify_aud=False` when
  `audience_claim == "client_id"`), and a narrow token keeps `client_id` = `cis-admin` / `booking-staff` /
  `crm-staff`: without `forbid_aud`, every full staff route in all four verifier copies would accept a narrow token
  as full power. Therefore:
  1. `forbid_aud` is merged **and live** in CIS, Booking, Partner **and** TripPlanner, proved by the vendored-copy test
     (all four copies byte-identical with the rule) and a live probe per app (a test token with an `aud` claim gets
     401 on a full staff route).
  2. Only then is the resource server and scope applied in Infra.
  3. Only then does any BFF mint a narrow token, and only then does a relay switch from the full token to the narrow
     one.
  The Infra PR that adds the resource server links the four live probes as a precondition.
- **Feasibility check before Phase B is built** (a Dev spike, recorded in the slice-11 notes): AWS documents that
  resource binding works only through managed login, takes one resource per request, and that a refresh grant keeps
  the `aud`. The "silent" second authorize is a top-level redirect that relies on the managed-login session cookie;
  confirm on Dev that it does not prompt again. If it prompts, Phase B is redesigned before prod; Phase A stays
  behind its switches.
- The second refresh token is **sealed server side and path-scoped**, like the step-up tokens of ADR 0006d; it never
  reaches the browser in clear.
- **What Phase B closes, and what it does not.** After Phase B, a token forwarded by a **workqueue relay** cannot be
  replayed on any full staff API. It does **not** cover the two older relays that still forward the full `cis-admin`
  token: `crm_console` (`platform_apps.relay_authorization` → Partner `/crm/ops/v1`) and Booking
  `GET /booking/ops/checks` (`ops_checks.platform_reader` accepting `cis-admin`). Those tokens carry `amr` with `otp`
  and pass CIS staff MFA. They stay listed as a residual risk under T1 (6.8), tracked as a follow-up (bring both under
  their own resource and `aud`, with the full routes refusing `aud`) to be done before the first prod environment,
  in the same slice-11 Phase B PR set or a child issue of AA-1202.

#### 6.4 Authorization (the receiving app recomputes, read-only)

- **Refusal codes.** A failed token verification (signature, expiry, issuer, client pair, `aud` / scope rule) gives
  `401`, and a `401` is what makes the relay drop its cache entry. A token for the wrong audience or route class gives
  `403 wrong_audience`. A valid token whose person has no group, no row or an inactive row in this app is **not** an
  error: the handler answers `200` with `access: none`. So a Booking-only or CIS-only person's normal Today load never
  produces a refusal, and the refused-spike alarm (6.6) watches real refusals only.
- **CIS:** `resolve_staff(..., bind=False)`: a bound-only lookup by `(iss, sub)`, never the first-link by e-mail,
  no `last_login` touch, its own cache namespace with no negative entries. Then pilot fence, E2E caps, custom role and
  staff MFA. The queue list comes from the same `tiles_for` as My work, so the business owner never gets
  `ops_open_problems` (Engineering stays hidden on her Booking Today). On the serve path the existing
  `403 no_cis_group` and `401 inactive_or_unknown` of `resolve_staff` are mapped inside the handler to `200`
  `access: none`; only a token-verification failure stays `401`. **CIS cannot tell "unknown" from "never signed in
  to CIS"** with `bind=False`: a staff row without `cognito_sub` is found only through the first-link lookup by
  e-mail, which the serve path never runs. CIS therefore answers `none`, not `link_required`, for a never-linked
  admin. No e-mail lookup is added to the serve path.
- **Booking:** `current_staff` is split into `resolve_session(principal, request, mode)`. Mode `serve` runs every
  refusal step in the same order (E2E rules, role or custom role, pilot fence, admin MFA), then reads
  `booking.staff_users` by `(cognito_iss, cognito_sub)` without INSERT, sync or `last_seen`. No row gives
  `link_required`; an inactive row gives `none`; a view-as header gives 403. Queues come from `my_work.tiles_for`.
- **Partner:** the `WORKQUEUE` route class drops `groups_any` from its `guard_for` entry (today `guard_for` raises
  `403 missing_group` before the handler); the guard keeps the issuer, client pair, pilot fence, admin MFA and E2E
  flags, and the handler maps "no Partner group" to `access: none`. Queues per group: `crm-ops` / `crm-support` get the
  staff queues; `cis-admin` / `crm-platform-admin` the ops queues; `cis-customer_success` / `cis-support` only the
  queues filtered by their staff scope.
- **Counters run in one read-only transaction** (`SET TRANSACTION READ ONLY`, `statement_timeout` 1500 ms). The
  identity steps run before it on their own pooled connections (Booking `pilot_fence.check`, custom roles,
  `admin_mfa`; CIS `_cached_row`); none of them writes today, and that is **enforced by a test**, not by convention:
  a spy wraps every connection acquired during a serve request (identity steps and counters) and fails on any
  `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `COPY … FROM` or DDL. A peer read never writes: no provisioning, no binding,
  no audit row.
- A parity test per role fixture: serve keys = My work keys for the same person, and each count = the list total for
  the same filter.

#### 6.5 Caching, limits and load

- Serve side: no response cache.
- **Relay cache key.** The relay keeps an in-process map, fresh for 60 s, with coalescing of concurrent loads. The
  key is the verified `(iss, sub, client_id, amr set, E2E flag, preview flag)`. The `amr` set is in the key because the
  owning apps' MFA checks (CIS `staff_mfa.check`, Booking `admin_mfa.check_session`) decide from the token's `amr`,
  not from the identity: an e-mail-code session and a TOTP session of the same admin must never share one cache entry
  or one in-flight call, or the e-mail-code session would see counts the peer answers with `mfa_required`.
- **Order of checks.** The view-as, client and scope checks of 6.3 run **before any cache read**. A view-as session
  gets `view_as` without reading the cache, so an owner who loaded peers and then opens "view as" never sees their own
  cached counts inside the lower-role view.
- A stale answer is served only after a peer timeout, 5xx or bad body, for at most 15 min, labelled with its age. A
  401 or 403 drops the entry at once. An unavailable peer is never shown as 0.
- Next.js BFF routes are `force-dynamic` with `fetch` `cache: "no-store"` (tested: a shared data cache would mix
  people).
- Serve limits: 30 requests per minute per `(iss, sub)` and 300 per minute per peer client, `429` with `Retry-After`.
  The window is in memory **per ECS task**, so the effective limit is N tasks × the setting; the settings page says so.
- CIS API Gateway method throttle on the serve resource: 20 rps, burst 40. It is one shared bucket that unauthenticated
  junk requests can drain, which would make every CIS chip `unavailable` for a while (accepted, T12).
- Relay: one outbound call per peer per person per fresh window, 8 concurrent calls per peer, 2 s timeout, peers in
  parallel. Today loads its own queues first and the peer chips in a separate lazy call. No polling: load on open
  and on Refresh. Web Push (slice 13) uses each app's own events, not this route.

#### 6.6 Logging, alerts and browser rules

- Relay log line: app, state, HTTP status, ms, queue count, stale flag, staff key. Serve log line: caller client kind,
  `sub`, access, queue count, ms, reason code. Never a token, e-mail (`principal.email` is never logged on the serve
  path), name, count value or body.
- Sentry scrubs the `Authorization` header and request data in all three apps; frame locals are dropped in relay
  modules; `trace_propagation_targets` excludes the peer origins (6.3). Peer error bodies never reach the page
  (unlike `crm_console`, which passes bodies through).
- No DB audit row per read (counts are not personal data). CloudWatch metric filters on `workqueue_counts_refused`
  by reason, one alarm per app to the alerts topic. **The alarm thresholds and periods are settings in each app's ops
  check registry** (owned by the tech lead, editable in admin like every threshold); Terraform reads them as
  variables fed from those settings and never hard-codes them. Normal "no access" answers (`access: none`) are not
  refusals and never reach the metric (6.4).
- The browser never calls a peer: `connect-src` stays `'self'` (plus Sentry) in all three apps; serve routes send no
  `Access-Control-Allow-*` headers (lint). Deep links are plain navigations with `rel="noopener"`.

#### 6.7 Chip states and switches

- Chip states: `ok` (counts + "Booking · checked 08:12 ICT"), `stale` (grey, "as of 08:05"), `unavailable` ("Booking
  did not answer" + link, never 0), `partial` (`n/a` per queue), `none` (hidden), `link_required`, `mfa_required`,
  `view_as` ("Not available while viewing as a role"), `disabled` (hidden), `rate_limited` (shown as stale or
  unavailable).
- Switches are admin-editable settings, never constants: per app `serve_enabled`, `relay_enabled`, `relay_fresh_s`,
  `relay_stale_max_s`, `serve_per_minute` (CIS `cis.platform.workqueue.*`, Partner `crm.ops.workqueue.*`, Booking a
  dedicated workqueue settings row, **not** the maker-checker pricing policy params).
- **Off is one action, at once.** Turning an edge OFF (`serve_enabled` or `relay_enabled` = false) is a single admin
  action with immediate effect, no second approver and no `effective_from` (Booking's pricing params are
  maker-checker with `effective_from`, which fits only because two approvers exist today, so the switches do not live
  there). Serve off gives `503 workqueue_disabled`; relay off gives zero outbound calls. The tech lead cuts any one
  edge without a deploy.
- **On is admin only, audited.** Only an admin may turn an edge ON or change a value; every change writes the app's
  settings audit row (who, when, old, new).
- **Values are clamped in code:** `relay_fresh_s` 10–300, `relay_stale_max_s` 0–900 (stale at most 15 min),
  `serve_per_minute` 1–120. A settings edit cannot make stale answers unbounded or remove the limit.
- **Peer origins are not settings.** They stay code constants or task-definition env vars (as in `app_registry.py`
  today), https only, with the host checked against a code allow-list of the ecosystem's zones at start-up (fail
  closed). They are never runtime-editable.

#### 6.8 Threats and controls

| Threat | Control |
|---|---|
| T1 Replay of the forwarded full token on the sender's API (log, Sentry or memory on the peer) | Forward only a token taken from the verified request state with the verified Principal and the app's own client; https, configured origin, fixed path, no redirects, never stored or logged; 15 min lifetime; never a token with the self-service scope; Phase B narrow token (exact scope `workqueue/counts.read`, `aud`-bound) with `forbid_aud` live on every full route first (required before prod or a paid tenant). **Residual risk after Phase B:** `crm_console` (→ Partner `/crm/ops/v1`) and Booking `/booking/ops/checks` still receive the full `cis-admin` token (with `amr` `otp`); tracked as a follow-up to bring both under their own resource and `aud` before prod (6.3) |
| T1b Self-service scope abuse (`aws.cognito.signin.user.admin`: enrol an authenticator, change attributes) | Phase B authorize pins `scope=workqueue/counts.read`; the BFF discards a narrow token with any other scope; in both phases the relay never forwards, and serve routes refuse (`403 scope_refused`), a token whose `scope` contains `aws.cognito.signin.user.admin` |
| T2 Transitive relay to a third app | Serve handlers have no outbound HTTP; the relay function itself asserts the app's own staff client and a verified token (independent of the mount route) and refuses to run under the `workqueue` route class; test patches httpx and asserts zero calls. **Accepted exception (AA-1389):** on the Partner serve path, for an E2E mailbox address only, the pilot fence may read CIS's fence switch over the CRM's own M2M client (its own token, cached); it never forwards the peer token and never calls another app's workqueue, and real staff never trigger it |
| T3 Confused deputy / SSRF / trusted identity headers | Constant peer list; peer origins from code or env only, https, allow-listed host, never runtime settings; serve routes ignore `x-admin-*`, view-as and forwarding headers and build identity from the token only |
| T4 Audience mix-up or widening | One verifier per serve route with exact pairs; peer clients kept out of every staff issuer list (tests); route-coverage test lists `WORKQUEUE` as the only class with `booking-staff` in Partner; Phase B: serve requires `aud` **and** scope; full routes refuse `aud` tokens (`forbid_aud` per `IssuerConfig`, BRIDGE unchanged), live in all four apps before Infra applies the resource server |
| T5 Authorization drift from the owning app's pages | One code path per app (`tiles_for` + the same refusal steps); parity test per role fixture; no-group maps to `access: none` inside the handler, never a skipped check |
| T6 Inference through counts | Counters reuse the list `WHERE` (incl. `approvable=me` and tenant scope); counts only; coarse access codes; no request parameters |
| T7 Side effects of a peer read | Counters in a read-only transaction; connection spy test over every connection of a serve request (identity steps included) fails on any write; no provisioning, binding, `last_seen` / `last_login` or audit row |
| T8 Cache poisoning between people or sessions | Relay key = verified `(iss, sub, client_id, amr set, E2E flag, preview flag)`; view-as, client and scope checks before any cache read; drop on 401/403; separate CIS cache namespace without misses; `no-store` everywhere; Infra test asserts no edge or API Gateway cache |
| T9 Token mix-up under concurrency | Token and cache key passed together explicitly; 50-person concurrency test on a mock transport |
| T10 View-as escalation | No relay and no cache read in a view-as session; serve routes refuse view-as headers |
| T11 Timing side channel | Accepted and documented: no input targets another person; coarse access codes |
| T12 Load / amplification on the shared RDS | Per-person and per-client limits (in memory per ECS task, so effective limit = N tasks × setting), API Gateway throttle, coalescing, semaphore, 2 s timeout, lazy chips, no polling, statement timeout. **Accepted:** the CIS API Gateway method throttle (20 rps, burst 40) is one shared bucket that unauthenticated junk can drain, making CIS chips `unavailable` for a while (low impact, no data exposure) |
| T13 Malicious or broken peer answer | Strict schema, registry keys only, integers 0–100000 or null, NaN refused, extra fields dropped and logged, HTML gives `unavailable`, links built locally |
| T14 PII or secrets in logs | Fixed log fields; `principal.email` never logged on the serve path; Sentry scrubbing and `trace_propagation_targets`; log-capture test (relay **and** receiving side) asserts no JWT, no `@`, no display name |
| T15 Stale identity after revocation | Receivers re-read the staff row each request (within the existing 60 s caches); group change applies at the next token (≤ 15 min), as on every staff route |
| T16 Browser cross-origin reads | No CORS on serve routes (lint); `connect-src 'self'` pinned by tests |
| T17 Switch abuse or unbounded staleness | Off = one immediate admin action; on = admin only, audited; `relay_fresh_s` / `relay_stale_max_s` / `serve_per_minute` clamped in code (stale ≤ 15 min) |

#### 6.9 Required tests

Each serve or relay PR carries the tests for its side; the review before merge checks this list.

1. **Self-service scope:** the relay does not forward, and each serve route answers `403 scope_refused` for, a
   token whose `scope` contains `aws.cognito.signin.user.admin` (Phase A and Phase B).
2. **Phase B scope pin:** the BFF's authorize URL carries exactly `scope=workqueue/counts.read` and the `resource`;
   a returned token with any other scope or `aud` is discarded (chip `unavailable`).
3. **Phase B serve:** a token with the right `aud` but no `workqueue/counts.read` scope gets 401; the right scope with
   no or the wrong `aud` gets 401.
4. **`forbid_aud`:** in all four verifier copies a token with an `aud` claim gets 401 on every full staff route class;
   Booking BRIDGE (`audience_claim = "aud"`) still accepts its tokens; the vendored-copy test proves the four copies
   are byte-identical. A live probe per app is run and linked before the Infra resource-server PR is applied.
   **Note 29/12/2026:** the BRIDGE config no longer exists; see the note of that date at the end.
5. **Relay token source:** with no verified token in the request state (only a raw `Authorization` header) the relay
   makes zero outbound calls; with a verified Principal of another client (e.g. `academy-web`, a preview client) it
   makes zero calls, whatever route it is mounted under.
6. **Cache key:** two sessions of one person, `amr` = e-mail code and `amr` = TOTP, never share an entry or an
   in-flight call (the e-mail-code session gets `mfa_required`, not the TOTP counts); E2E and preview flags likewise.
7. **View-as before cache:** an owner loads peers, then opens view-as: state `view_as`, zero outbound calls and zero
   cache reads (spy on the cache).
8. **No-group is `none`:** a valid peer token for a person with no group in Partner (or no CIS group, inactive or
   unknown in CIS) gets `200 access: none`, no `route_guard_missing_group` log and no refusal metric; a bad signature
   still gets 401. CIS returns `none` (not `link_required`) for a never-linked admin.
9. **No writes:** the connection spy over every connection of a serve request fails on any write statement.
10. **Outbound headers:** with Sentry initialised and tracing on, the MockTransport sees exactly `Authorization`,
    `Accept` and the constant `User-Agent` on peer calls (no `sentry-trace`, no `baggage`).
11. **Logs:** the log-capture test runs on the receiving side as well as on the relay: no JWT, no `@`, no display
    name.
12. **Switches:** off takes effect on the next request with one action; a non-admin cannot turn an edge on; out-of-range
    values are clamped; a peer origin with http or a host outside the allow-list fails start-up.

### Decision 7 — What the `content` role does (tech lead decision 4)

**The `content` role writes and edits AA's own catalogue.** It does not touch agency content, prices, large pipeline
runs or paid provider spend.

Jobs:

1. Review Queue: approve or reject S1 rewrites (`review.act`). The reviewer is the signed-in person, never a typed
   name.
2. Content workspace: make and edit tours by hand, open the TripPlanner preview link. Publishing stays with Content
   Lead and admin (`content.publish`): `content` is the maker.
3. Upload and rewrite one tour at a time. Running a whole wave stays `wave.run` (Content Lead).
4. Supply copy (hotel and service descriptions for Booking) and AA content (prep packs, CRM message templates).
5. **New — Photos:** browse the library, assign photos to a tour or a day, choose the cover.
6. **New — Place cards:** list and detail, mark a card verified or rejected (status change only, audited). Place
   cards are AA shared data (`acp_shared.place_card`), not agency data.
7. **New — Places:** read only (map, coverage, places suspected wrong), with a "Report a problem" action to the Content
   Lead.
8. Read Facts, Master content, Reference prices and Catalogue settings.

Not allowed: publish, unpublish or change the master lifecycle; write atoms and routes, SEO or catalogue settings;
run waves; edit Facts; Photos Drive sync, medium backfill or destination match; place-card build, rebuild (paid LLM
calls), merge (hard to undo) or fact edits; any Places fix, backfill, dedupe, relocate or shape change (geocoder
credit); agency content (Tenant content QA, Content Trace, Writing Lab), tenants, prices or AI settings.

How (one separate PR with independent review, because it changes permissions):

- **Never** grant `quality.write` or `tenant_content.read` to `content`: they open agency text (Tenant QA, Content
  Trace, piece labels), compliance release and sentence edits, which would break the tenant boundary of ADR 0019.
- Add three narrow capabilities:
  - `photos.assign`: `POST /admin/photos/{photo_id}/assign`; page `/admin/photos` = any of (`photos.write`,
    `photos.assign`); bulk jobs stay `photos.write`.
  - `place_cards.review`: the place-card GETs = any of (`tenant_content.read`, `place_cards.review`); the status PATCH
    = any of (`quality.write`, `place_cards.review`); build, rebuild, merge and facts stay `quality.write`.
  - `places.read`: page `/admin/places` = any of (`ops.read`, `places.read`); write buttons follow `ops.write`, and
    the backend still refuses.
- Grant them to `content`, `content_lead` and `admin`; add them to the custom preset `custom_content` on Staff &
  access (data, no migration). Policy entries accept the old **or** the new capability, so no current holder loses
  access.
- **Precondition:** the PR proves that the place-card GETs return no tenant text; otherwise `content` would gain a
  tenant read.
- Tests: frontend rules = backend policy (existing parity tests); a new test proves `content` still gets 403 on
  `/admin/content-quality/pieces/*`, the Tenant QA routes and the Places fix routes.

### Decision 8 — Agency stays content-first; every member reads tours and AA prices (tech lead decision 5)

The tech lead's principle: an agency member always sees AA's tour content and prices, learns to rewrite tours for the
agency, writes articles, uses the CRM as a sales-support tool, and sells to travellers through TripPlanner. **No
agency member sees only the CRM without the tours**: they must know what they sell and at what price. ADR 0019 d7 is
kept, and "CRM first" is rejected.

What each member sees:

| Agency role | Reads | Writes |
|---|---|---|
| Every member (owner, agent, assistant, editor, viewer) | AA tours (read-only catalogue), "from" price (RRP), AA booking terms, the agency's published content, **AA prices to the agency** (decision 5) | per role, below |
| Owner, agent, editor | as above | rewrite tours, write articles (owner, editor); CRM per the existing matrix |
| Assistant, viewer | as above; never the agency's own margin or commission (`VIEW_MARGIN` stays denied) | CRM per the existing matrix; no studio writes |

- AA prices for assistant and viewer follow the tech lead's "tours + AA prices for every member". The owner may switch
  them off per agency with a tenant setting; the API re-checks the setting server side, and every read keeps the
  `aa_tariff_view` audit.
- **Minimum studio membership.** Every CRM member also holds a studio membership. The owner's invitation form (the
  role-map invitation of d7) creates both: the CRM invitation through the Partner API and the studio invitation
  through CIS with the **owner's own** studio token. Defaults: owner → owner, agent → editor (the owner may lower it),
  assistant → viewer. Removing a member from the form removes both. No new M2M path. A one-off backfill covers
  existing CRM members (today only E2E identities and the synthetic agency).
- **`/portal-access/none` is no longer a dead end:** with no studio membership, it shows a minimal "What you sell"
  view from the CRM's own `/crm/v1/aa/catalog` and `/aa/products`, plus a CRM link. When CIS does not answer, it says
  "Content is unavailable right now", plus a CRM link.
- **A CRM page "AA tours"** (every CRM role) reads the same two CRM routes. It is the fallback when CIS is down and the
  place a consultant searches tours inside the CRM.
- **Studio Today** (`/portal/today`, renamed from `/portal/dashboard`, still in the studio area so d7 holds): (a) the
  Late / Due today / Decide band, with CRM rows from `/crm/v1/today` (same app, same partner session) and studio rows
  from CIS `/v1` with the person's own studio token; (b) a fixed "What you sell" block (search AA tours, tours new or
  re-priced this week, AA prices link); (c) content work (articles to approve, ready to publish); (d) at most 4 KPI
  tiles. Plan and invoices move to Account › Plan & bill, owner only. A "CRM" link is always on the shell (≤ 3 clicks,
  AA-1261).
- **TripPlanner** lists only tours with an agency version allowed for publishing, so rewriting a tour in the studio
  is what puts it on the agency's sales channel.

Security review, required before the minimum membership is switched on:

- CIS today lets **every** studio role read `GET /v1/billing` and the money parts of `/v1/account`. An automatic
  viewer seat would let an assistant read the agency's plan and invoices, while the CRM keeps `PLAN_VIEW` owner-only.
  Fix first: owner-only read prefixes in the CIS tenant-role middleware, tests that viewer and editor get 403, and the
  studio dashboard drops money tiles for non-owners.
- RoleGate for viewers (AA-1240) hides write buttons; CIS still refuses writes (`studio_role_forbidden`).
- No CRM permission is granted from a CIS event (ADR 0006b d4). Studio invitations stay owner-signed.
- Web Push never carries an amount or a traveller or agency name (slice 13).

### Decision 9 — Safety rules for actions

- Irreversible actions go through the kit ConfirmModal naming the object and the amount: Booking Issue invoice
  (legal number), Accept an on-request line (posts to the agency CRM), Pay a supplier bill, suspend a tenant.
- The Booking agency tier change becomes propose → approve (maker-checker). `PATCH /booking/partner-terms/{id}` answers
  `409 tier_change_needs_approval` for a tier change; the internal frontend changes in the same PR (not part of
  `booking.b2b.v1`).
- Web Push lock-screen text is neutral ("You have 2 new tasks" + a link).
- Deep links survive sign-in in every app (the CIS callback no longer always lands on the old dashboard).

### Decision 10 — Staff presets are data, not code (tech lead decision 6)

A person's Today is the union of the queues their permission set opens. The preset that sets it is a Staff & access
row (CIS `shared.staff_role_preset`), edited by an owner and audited. Today the content + booking staff member holds
CIS `content_lead` with preset `custom_content`, which clears the Booking grant: that person has no B2B desk in Booking
and gets `access: none` from the Booking counts until the preset changes. The preset choice is advised in the S308
role guide; it needs no code and no migration, and it changes no page or endpoint.

## Impact on the ~215 pages and the APIs

The change is **additive**. No page is deleted or renamed; every URL keeps working.

| | CIS (63) | Booking (44) | Partner staff (7) | Partner CRM + studio (85) | TripPlanner (16) | Total |
|---|---|---|---|---|---|---|
| New pages | `/admin/today`, `/admin/notifications`, optional `/admin/approvals` | `/today`, `/approvals` | — | `/portal/today`, CRM "AA tours", optional CRM `/notifications` | — | 6–8 |
| Body or behaviour changes | 7 | 9 | 4 | 9 | 6 | about 36 |
| Buttons or an optional pending band only | — | 7 | — | 16 | — | about 23 |
| Unchanged URL, body and API (menu position may move) | | | | | | about 156 (73 %) |
| Removed | 0 | 0 | 0 | 0 | 0 | 0 |

- **Redirects (307, query string kept):** `/admin/my-work` → `/admin/today`; the retired CIS dashboard →
  `landingPage()`; Booking `/` → `/today`; studio root → `/portal/today` (`/portal/dashboard` stays as "Account
  overview"); `/select-agency` and `/portal-access/select` merge into one chooser.
- **APIs are additive:** My work summaries gain `band`, `severity`, `due_at`, `items[]`; Booking price setup gains
  `served_total`; Booking profit gains `costed` and `margin_costed_only`. New: Booking `/booking/approvals`, the
  tier change routes, `/booking/owner/pilot-agencies`, Partner `/crm/staff/v1/today` and `/crm/v1/today`, the six
  `workqueue` routes and three `today/peers` relays.
- **Contracts:** new `workqueue.counts.v1` + `workqueue.registry.v1.json` (root `docs/contracts/`, contract CI in CIS,
  Booking and Partner). Unchanged: `booking.b2b.v1`, `crm.ops.v1`, `staff.roles.v1`, `ops.overview.v1`, `catalog.*`,
  `lead.submitted.v1`. `tenant.membership.v1` changes only if the studio invitation route needs a new field (checked in
  slice 7).
- **Migrations (expand only, reviewed):** CIS settings seeds for the workqueue switches; Booking `bk-NNN` for the
  agency tier change table and the workqueue settings row (not a maker-checker policy param, 6.7); Partner `crm-NNN`
  for staff console settings, workqueue settings and (slice 13) push subscriptions. Permission changes for `content`
  need no migration.
- **Infra:** API Gateway resources `/workqueue/v1/counts` (GET only, method throttle); task-definition env vars with
  the peer client ids and peer API bases (public values, no secret); three CloudWatch alarms whose thresholds come
  from the apps' ops check registry settings (6.6); in Phase B a WORKFORCE resource server and scope, applied only
  after `forbid_aud` is live in all four apps (6.3 rollout order).
- **Tests that pin landings** are updated in the same PR as the route change (CIS my-work tile links and smoke, admin
  IA and RBAC tests; Booking RBAC every-page; Partner portal smoke, portal host, empty states, phase 2).

## Slices

Order: slice 0, then 1 and 1b, then 2, 4 and 6 in parallel, then 3 and 5, then 7–9, then 11; 10, 12 and 13 fit in
between. PRs that touch auth, permissions or migrations get an independent review before merge.

| # | Slice | Repo | Size | Issue |
|---|---|---|---|---|
| 0 | This ADR, ADR 0006 pointer, ADR 0019 Note S308 | root | S | AA-1234 unblocked |
| 1 | Kit NeedsYouNow (rows, bands, folded row, per-source LoadError, fixed-height skeleton) + KpiTile v2 (additive props) + PeerChip; kit-sync | CIS kit | M | AA-1234 (AA-1202) |
| 1b | Kit ApprovalInbox + RoleGate + ConfirmModal props | CIS kit | M | AA-1241, AA-1240 |
| 2 | CIS My work v2 (`open_items.v1`), `/admin/today`, readable bell + See all, deep link after sign-in, tech-lead sources | CIS | M | AA-1254 |
| 3 | CIS menu (Your work / More / Engineering by marker), area pages; **separate reviewed PR:** content capabilities (decision 7) | CIS | S–M | AA-1296, child of AA-1202 |
| 4 | Booking My work v2, `/today` landing, deadline sort, costed profit flag, count fixes | Booking | M | AA-1318 (AA-1205) |
| 5 | Booking menu, `/approvals`, ConfirmModals, agency tier maker-checker (migration) | Booking | M | child of AA-1205 |
| 6 | Partner `/staff` Today (`/crm/staff/v1/today`), names instead of UUIDs, ICT, settings for windows | Partner | M | AA-1340 (AA-1206) |
| 7 | Agency: content-first kept, minimum studio membership through the role-map invitation, billing reads owner-only (security fix first), `/portal-access/none` fallback, CRM "AA tours", AA prices for every member, one chooser | Partner + CIS | L (2–3 PRs) | AA-1261 |
| 8 | CRM Today by role (`/crm/v1/today`), studio `/portal/today`, studio RoleGate, phone bottom bar | Partner | L (3 PRs) | child of AA-1206, AA-1240 |
| 9 | Business owner Booking `/today` (Only you decide, money, pilot agencies from Booking data, CIS rows) | Booking | M | child of AA-1205 |
| 10 | TripPlanner continue card, agency welcome, honest copy, named share page | TripPlanner | M | AA-1343, AA-1347 |
| 11 | Cross-app counts Phase A (decision 6): contract + registry + CI, serve routes, relays, chips, switches, alarms, Infra resources, the tests of 6.9; then Phase B in order: Dev feasibility spike, `forbid_aud` live in CIS, Booking, Partner and TripPlanner, Infra resource server, BFF narrow token; plus the `crm_console` / ops-checks follow-up, all before prod or a paid tenant | root, CIS, Booking, Partner, Infra | M per app | one new issue, created only after the tech lead says yes (Linear quota), or children of AA-1202 / AA-1205 / AA-1206 |
| 12 | Guidance: "Your job here", empty states, "New for you", guide entries, View as opens Today; root role guide EN + `.vi.md` | all | S | folded into each slice |
| 13 | Web Push for new Late / Due today, neutral text | Partner | M | AA-1386 Phase 1 |

Each slice ships with its real page and an `/admin/docs` page (AA-1202 rule). After slice 4, check Booking and CIS
Today with the content + booking staff member; after slice 8, with the first pilot agency owner: row order and wording
are still guesses, because most roles have only E2E identities.

## Consequences

- (+) Each person answers "what do I do first" in about 5 seconds, in every app, even with several roles.
- (+) Built on My work and its parity tests: the core needs no migration and no permission change.
- (+) Each app ships its Today independently; a slow or broken peer never blanks a page.
- (+) The business owner sees her decisions first, in the app where she acts, without the technical pages.
- (+) The agency always knows what it sells and at what price; the studio is the path to the TripPlanner channel.
- (−) A **new trust boundary**: staff tokens cross apps. Phase A forwards a full-power token (the same risk that
  `crm_console` and the Booking ops checks already carry), never one with the self-service scope. Phase B removes it
  **for the workqueue relays** and is required before prod; it depends on `forbid_aud` being live in all four apps
  first. `crm_console` and the Booking ops checks still forward the full `cis-admin` token after Phase B: a residual
  risk tracked as a follow-up before prod (6.3, T1).
- (−) The tech lead still has two Today pages (CIS and Partner `/staff`); with every role on, the list is long and
  needs the chips.
- (−) My work queries get heavier with `items[]` (asked for only by Today, with a limit of 5).
- (−) More code paths to keep in parity (serve vs My work, per role fixture), and a byte-identical registry in three
  apps.
- (−) Two count meanings in Booking drop on purpose (departed trips, finance cases) and need release notes.
- (=) Cost: no new paid service. Three CloudWatch alarms (about 0.30 USD a month) and a negligible number of extra
  API Gateway and NAT requests.
- (=) Visual direction: the Today components use the ADR 0016 token set. A change to the colour depth of the apps
  (the tech lead finds them pale and flat) is a token-level decision under ADR 0016 and is picked up by these
  components without code changes here.

## Alternatives considered

- **B — Role workspaces / desks** (judges 6.5 / 10). Each person enters a named desk with its own home and short menu.
  Rejected: almost every real person holds several desks today, so "the last desk used" can land them where nothing
  waits while late work sits on another desk; about 13 desk homes to build and keep across 4 apps; a CIS migration and
  a shell rewrite in CIS and Booking; pages folded into "All pages" feel lost. Kept from B: ApprovalInbox, desk-style
  chip names, empty states, the menu lint, and `workspaces[]` for later.
- **C — One AA hub** (judges 5.5 / 10). Every staff member enters one CIS hub that reads every app. Rejected: every
  action jumps to another host (the business owner's work is in Booking); a direct visit to Booking still shows the
  old home, so two front doors; the hub lives or dies with four APIs; it needs a new M2M client, cross-host SSO, a
  per-person read-state migration for the bell and an event-label registry across apps; CIS would become one point
  that reads every app. Kept from C: source chips with check time, "owner counts", "Your roles here", greeting,
  saved views, readable bell per app, hosts from configuration.
- **CRM first for agency members** (round-1 question 5). Rejected by the tech lead: an agency member who sees only
  the CRM does not know what AA sells or at what price. The "No Content studio access" problem is fixed the other way
  (decision 8).
- **A new M2M client for cross-app counts.** Rejected: the receiving app would have to trust an identity claim sent by
  the caller instead of verifying the person; a new secret; and C's widest trust boundary. The person's own token,
  re-checked by the receiver, keeps each app's own permission model in charge.
- **Each serve route also accepting the app's own client.** Rejected: the app's own pages use My work; leaving it out
  keeps the route surface minimal.
- **A CIS seat sync over M2M for CRM members** (a "crm seat" route on `tenant.membership.v1`). Not chosen: the
  owner-signed role-map invitation already creates both memberships without a new scope or trust path. Revisit only if
  the owner flow proves unreliable.
- **Gating Engineering on `ops.write`.** Rejected: the business owner is `admin` and holds `ops.write`.
- **Granting `quality.write` / `tenant_content.read` to `content`.** Rejected: it opens agency text and compliance
  release (decision 7).

## Open questions

Answered on 08/12/2026: see "Note S308 (08/12/2026): decisions and the real team" at the end.

1. **Phase B timing:** recommendation is Phase A on Dev now behind the switches, Phase B before the first prod
   environment or paid tenant (recorded as the decision; the tech lead may move it earlier). Phase B starts with the
   Dev feasibility spike (silent second authorize) and the `forbid_aud` rollout in all four apps (6.3).
2. **AA prices for assistant and viewer:** decision 5 gives them to every member, with an owner switch per agency.
   The default is **on**; the content-role lane suggested **off** (the CRM matrix hides margins from the assistant).
   Confirm the default.
3. **Partner relay:** build all six edges and switch them on in Dev, or keep the Partner relay off until a real
   `crm-ops` holder exists? Recommendation: build all, switch on in Dev.
4. **Registry order:** ship the CIS and Booking keys first and add the Partner keys with AA-1340?
5. **Slice 11 issue:** one new Linear issue (ask first, Free plan quota) or children of AA-1202 / AA-1205 / AA-1206.
6. **Content + booking preset:** which preset the staff member gets (S308 role guide); until it changes, no Booking
   chip for that person.

## Amendments made with this ADR

- ADR 0006: a pointer line in its header for the `workqueue` route class (rule 6) and Phase B resource binding
  (rule 10).
- ADR 0019: "Note S308 — 08/12/2026: d7 reaffirmed" at its end.
- `docs/adr/README.md`: the row for 0025, the 0006 and 0019 status cells, next free number 0026.

## Note S308 (08/12/2026): decisions and the real team

The tech lead approved **every proposal** of the S308 round-2 advisory on 08/12/2026, and described the real team the
Today design is built for. This note answers open questions 1, 2, 3, 5 and 6; question 4 (registry order) is settled
inside the Phase A work. Where this note and an earlier section differ, this note wins.

### The real team

AA staff is **three people**. The Today design is built and tested for them first.

| Role | Does | Access | Home |
|---|---|---|---|
| Tech lead | administers the platform and leads the technical work | CIS admin and owner, Booking admin, CRM platform admin | CIS `/admin/today` |
| Business owner | approves prices and tour content, decides payouts, supplier bank changes and terms | CIS admin with the business-owner marker, Booking admin | Booking `/today`: "Only you decide" band, money this month, and CIS rows "tour content to approve" |
| Content + B2B staff member | writes tours and content, looks after B2B bookings (B2B desk, supplier requests, trip cases) | new preset **"Content + B2B desk"** = CIS `custom_content` + Booking Sales | Booking `/today` (B2B items with deadlines first) with a CIS content row |

- The staff member **never** records payouts (`payout.write` is admin only), never approves supplier bills, and never
  reads full bank details (`supplier_bank.read` is admin and finance). Booking Sales holds `bill.read`, so she still
  reads the supplier bills, the payout schedule and summary, and the masked bank row (bank name and last 4 digits);
  a Booking custom role without `bill.read` removes that if the business owner wants it.
- Prices she enters wait for the business owner's approval (maker-checker, through the ApprovalInbox of decision 4;
  Booking `custom_roles.py` already refuses every approve-class capability on a custom role).
- Tour content she wants published waits for the business owner **only after two changes**, which are not made yet;
  until then it is a team rule, not an enforced one. The access as seeded can publish: CIS `custom_content` (CIS 462)
  holds `content.publish` and `review.act`, and while `cis.content.publish_two_person` is off (the Dev default),
  a `review.act` holder publishes through Review Queue approve (`api/services/content_publish_gate.py`). The changes,
  made by the tech lead before her first sign-in (AA-1393):
  1. switch `cis.content.publish_two_person` on (CIS Platform > Settings; a maker-checker setting, so the business
     owner approves the tech lead's proposal);
  2. remove `content.publish` from `custom_content` in the CIS role editor (and `a4.unpublish` and `master.admin` if
     wanted), or point the preset at a new custom role made from `content_lead` without them.

  A preset cannot do the second change: a `shared.staff_role_preset` row (CIS 465) names roles per app and keep lists,
  never capabilities. With both in place her Review Queue approve answers `two_person_required` and the draft waits
  for the business owner (or the tech lead) to publish it.
- Her account has never signed in. Her current preset clears the Booking grant (decision 10), so the new preset is
  applied before her first sign-in. It is a Staff & access row (data, no migration); the `content_ops` preset is
  relabelled "Content only".
- Agency side: owner, consultant, studio viewer. Every member always sees AA tour content and AA net prices, rewrites
  tours, writes articles and uses the CRM as a sales tool; TripPlanner is the agency's channel to travellers.
- Traveller: TripPlanner, no account.
- The code roles `content`, `tenant_qa`, `finance`, `ai_ops`, `support` and `customer_success` exist but nobody holds
  them: they **stay in code** (their rows in decision 5 remain valid) and are **not part of the Today design**.

### Decisions approved

1. **D5 = concept A**, the Today inbox, with the grafts from concepts B and C (decisions 1 to 4), confirmed.
2. **Business owner's home is Booking `/today`** with the CIS content-approval rows (decision 5).
3. **Cross-app counts (decision 6):** Phase A goes to Dev now, all six edges built and switched on in Dev. Phase B
   (audience-bound token, and the `crm_console` and Booking ops-checks relays narrowed) is **required before the first
   prod environment or the first paying tenant**. Slice 11 becomes two issues, one per phase.
4. **The `content` role opens Photos, Place cards and Places** as in decision 7. The "Content + B2B desk" preset gets
   them through `custom_content`.
5. **Visual direction A+ "Warm depth"**, replacing S300 D4: direction A as the base, with the status chips of B
   (tinted fill, 1px strong border, icon; recessed sentence-case table headers; input borders at least 3:1) and the
   KpiTile of C (tabular numerals, toned icon cell, 3px tone edge on top), a thin identity token per app, and warning
   colours split from the brand gold. It is a token-level change under ADR 0016, made before the Today pages so each
   page is built once. Gold primary button, warm paper and agency runtime themes stay.
6. **AA net prices are on by default for agency assistants and studio viewers** (decision 8). The owner can switch
   them off per agency, the agency's margin and commission stay hidden (`VIEW_MARGIN` denied), and every read keeps
   the `aa_tariff_view` audit.
7. **The agency stays content-first** (ADR 0019 d7, decision 8).
8. **Unused code roles stay in code** but are not part of the Today design (see the team above).

### Phase A serve slice as built (AA-1389, S308 wave 2)

The first AA-1389 PR set builds the three **serve** routes (6.1 to 6.4, the serve half of 6.5 to 6.9) and the contract.
What it settles, and what stays open:

- **Switches are settings, as 6.7 says.** CIS `cis.platform.workqueue.serve_enabled`, `.serve_per_minute`,
  `.serve_per_client_per_minute` (CIS 534, Platform > Settings, single approval; only the admin role holds
  `settings.write`). Partner `crm.ops.workqueue.*` (crm-098, the same three, single approval; only
  `crm-platform-admin` may change a CRM setting). Booking: the dedicated row `booking.settings` key `workqueue`
  (bk-093), changed on Settings > General through `PUT /booking/workqueue-settings` (capability `workqueue.approve`,
  admin only and never a custom role), one `booking.audit_logs` row per change; role `booking` may update that row
  only. Off is one action. It applies on the next request in the task that saved it and within one cache window
  elsewhere (30 s for CIS and CRM, 10 s for Booking). An unreadable switch is off. Values are clamped in code
  (per person 1 to 120, per peer client 10 to 3000).
- **Phase B fence in code.** Each app holds `PHASE_B_LIVE = False`: outside dev, test and local the serve switch reads
  as off whatever the setting says. Only the Phase B PR set (AA-1390), after `forbid_aud` is live in all four
  verifier copies, sets it to true. A setting alone can therefore never open a serve route in a prod environment.
- **Peer client ids** have Dev defaults only while `ENVIRONMENT` is dev, test or local; any other environment sets them
  in its task definition (Booking `COGNITO_CRM_STAFF_CLIENT_ID` and the CRM `COGNITO_BOOKING_STAFF_CLIENT_ID` come
  from AA-CIS-Infra; CIS needs `COGNITO_BOOKING_STAFF_CLIENT_ID` and `COGNITO_CRM_STAFF_CLIENT_ID` before it runs
  outside Dev), or the route answers 503.
- **Limits and load.** The person window is checked before the peer-client window and a refused request counts in
  neither, so one person cannot spend a peer client's budget. The counters of one request share one 1.8 s deadline;
  each statement's timeout is the time left, and a counter that would start late answers `available: false`.
- **T8 Infra.** The CIS method `GET /workqueue/v1/counts` has caching off in its method settings and a plan-time
  precondition that the stage has no cache cluster; no CloudFront sits in front of the CIS API.
- **Still open under AA-1389** (Note S308 decision 3 makes slice 11 two issues: AA-1389 is Phase A, AA-1390 Phase B
  only): the three relays, the chips, the `workqueue_counts_refused` metric filters and their alarms (thresholds as
  settings), and the relay-side tests of 6.9 (2, 5, 6, 7, 10 and the relay half of 11). AA-1389 is done only when
  they are live.
- **CRM queues** answer `[]` until the CRM staff Today (AA-1340, slice 6) has its counters; the per-group mapping of
  6.4 is built with them. Until then the CIS and Booking Today show no CRM counts, also for the tech lead.
  **Note 29/12/2026:** the counters exist, the mapping does not; see the note below.

### Note 29/12/2026 (S327): the CRM staff counters exist; the Booking bridge config is gone

- **CRM staff Today API (AA-1340, slice 6).** `GET /crm/staff/v1/today` is live on Dev (Partner PR 646, contract
  `crm.staff_today.v1`). It answers counts, times and links per group (`crm-ops`, `crm-support`), with no agency name,
  trip or person, and writes no audit event. The web page is live since AA-Partner PR 648.
- **Still open under AA-1389:** the CRM block of `workqueue.registry.v1.json` is empty, so
  `GET /crm/workqueue/v1/counts` still answers `queues: []`. The registry keys and their mapping per group (6.4) are
  not built, so the CIS and Booking Today still show no CRM counts.
- **Booking BRIDGE (6.3, threat T4, test 4 of 6.9).** Booking refuses bridge tokens since 06/11/2026 (ADR 0006a A13),
  and AA-1054 deleted the BRIDGE config (Booking PR 568). The `forbid_aud` slice therefore has no BRIDGE exception to
  keep: that half of test 4 becomes "a bridge-style token gets 401". The rest of 6.3 and of test 4 stands.

### Note 29/12/2026 (S327): the relay headers include a constant User-Agent

- **What changed (6.3, test 10 of 6.9).** Both said "only `Authorization` and `Accept`". A relay now also sends one
  constant `User-Agent`, for Booking `aa-booking-relay`. It carries no version, person or environment.
- **Why.** The web ACL on the CIS API Gateway stage enforces `AWSManagedRulesCommonRuleSet`. Its sub-rule
  `NoUserAgent_HEADER` answers 403 at the edge to a request without that header, so CIS never sees the call and every
  person reads `unavailable`. Checked live: no user agent gives the WAF's 403, any user agent gives the app's 401.
- **The CIS and CRM relays** follow the same rule, each with its own constant. The WAF rule is not weakened.
- **Unit tests cannot see this** (MockTransport has no web ACL): each relay is checked after deploy with one real load
  that logs status 200.

Refs:

- AA-1389 (cross-app counts Phase A)
- AA-1390 (cross-app counts Phase B)
- AA-1391 (visual refresh v2)
- AA-1392 (role guide)
- AA-1393 (content + B2B staff role)
- AA-1394 (business-owner Today)
- AA-1395 (agency Today)
- AA-1231 merged into AA-1227
