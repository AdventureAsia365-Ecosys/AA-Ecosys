# S304 — CIS hand steps 1–3 tried with the Dev-only E2E identities

Lane `hand-steps-cis` (Claude Code, 04/12/2026, times UTC; ICT = UTC+7). Source list:
`docs/audits/2026-12-03-S303-session/hand-steps-s304.md` rows 1, 2, 3. Rule for this lane: only the Dev-only E2E
identities of root ADR 0006a (never the tech lead's or the business owner's account); no IAM / Cognito / group change,
no SQL write, no ECS exec, no guard edit.

Identities used:

| Identity | ADR 0006a | Used for |
|---|---|---|
| `e2e-owner@` "E2E owner (agent, Dev only)" | A10h | AA-1373 refusal probe, AA-1370 proposal (maker only), AA-1372 (b) tenant value on the synthetic agency, Booking draft reads |
| `e2e-cis-admin@` "E2E CIS admin" | A10b / A10b-1 | AA-1372 (a) the studio viewer invitation (synthetic tenant, E2E mailbox address, role viewer) |
| studio viewer (rehearsal agency agent, secret `crm/dev/e2e-test-crm/pilot-rehearsal-01-agent`) | runbook "Studio viewer (S300)" | AA-1372 (a) accept + approve attempt |

Test agency everywhere: **E2E Pilot Rehearsal Travel** (`pilot-rehearsal-01`, tenant
`41ea21ee-77ee-5474-bd6d-aa738d2da990`, synthetic). Raw statuses and ids: `evidence.json`.

## Result per item

| Issue | Result | Why |
|---|---|---|
| AA-1373 Reset sign-in | **Needs the tech lead** (by design) | ADR 0006e d2: the E2E owner may not reset anybody (403 `e2e_owner_scope`, proved live); the other E2E admins are read-only. The re-enrol step is also closed to every E2E account (Security page `test_account`) |
| AA-1370 Plan fees mode | **Half done: proposal waiting for the tech lead's approval** | Maker-checker key; ADR 0006a A10h D6: the E2E owner may be the maker, never the checker |
| AA-1372 (a) Viewer cannot approve | **Done** | Invited by A10b, accepted by the viewer, approve → 403 `studio_role_forbidden` |
| AA-1372 (b) Agency approval off/on | **Done** | Single-approval key (CIS 521), tenant value on the synthetic agency only; off → AI text live on the site, on → back to waiting; 4 audit rows |

## AA-1373 — Reset sign-in

What was done (E2E owner, 00:09 UTC): Platform › Staff & access › "E2E Customer Success (Dev)" › Manage access ›
Reset sign-in, reason `S304 live test of the second-administrator reset (E2E owner refusal probe)` › Reset sign-in.

- API `POST /admin/platform/staff/{id}/reset-sign-in` → **403** "The E2E owner account may not reset anybody's sign-in".
  The refusal comes before any Cognito call and writes no audit row (`staff_sign_in_reset.check_actor`).
- Shots: `aa1373-manage-panel.webp` (the panel with the Reset sign-in button), `aa1373-refused.webp` (dialog + refusal).
  Cropped to the drawer / dialog so no real staff address shows.

Why the rest is impossible with E2E accounts (by design, not a gap to work around):

- The reset itself needs a real owner on a company sign-in other than the target: only the tech lead's account is a
  real owner on Dev.
- "Re-enrol the authenticator" for `e2e-cis-cs`: the Security page refuses every Dev-only E2E identity
  (`staff_security.may_change` → `test_account`), and `e2e-cis-cs` has no password and no authenticator (it signs in
  with the e-mail code only). So after the reset the agent can only show that the account still signs in by e-mail
  code; the re-enrolment and its second audit row cannot be produced by an E2E account.
- "Self-reset is refused" (`403 self_reset`): reachable only by a real owner on their own row. The E2E owner is
  stopped earlier by `e2e_owner_scope`. The UI also disables the button on one's own row.
- The notice e-mail is not queued for an E2E mailbox address (`not_applicable`), although the dialog text says "They
  get an e-mail at …" (small wording gap for E2E targets only).
- Not checked here: whether the AA-CIS-Infra grant `WorkforceStaffSignInReset` is applied (the IAM read is blocked
  for subagents). Without it the tech lead's reset answers 503 `reset_not_configured` and changes nothing.

Tech lead clicks (2 minutes):

1. https://aa-cis.lumiguides.it.com/admin/platform/staff › row **E2E Customer Success (Dev)** › panel **Manage
   access** › **Reset sign-in**.
2. Reason: `S304 live test of the second-administrator reset` › **Reset sign-in**. Expect "done" (no e-mail line).
3. Optional, self-reset: open your own row: the **Reset sign-in** button is greyed out with "You cannot reset your own
   sign-in".

Agent after that: Platform › Audit log, filter resource `staff_security` / action `staff.security.reset_by_admin`
(one row, outcome `ok`, notice `not_applicable`); sign in as `e2e-cis-cs` by e-mail code. A re-enrolment proof needs a
real staff target (outside this lane's rule).

## AA-1370 — Plan fees mode charge / reference_only

Before (E2E owner reads, 00:10 UTC): `cis.billing.plan_fees_mode` = `reference_only`, version 1, maker-checker, impact
high, two-person approval **off**. Booking SaaS draft of the rehearsal agency for 2026-12 (invoice `26a049fa…`):
total **0.00**, lines "Growth (Content), December 2026: launch, free (list 349.00 USD)", "CRM Core (CRM), December 2026,
3 seats: launch, free (list 57.00 USD)", "TripPlanner Hosted (Trip planner), December 2026: launch, free (list 49.00
USD)".

Done (E2E owner, 00:11:27 UTC): proposal `f621f4e5-8fc1-4db6-9f5f-a7a2b7f7324d`, value `charge`, version 2, status
`proposed`, `apply: false`. Shot `aa1370-proposal-pending.webp` (row shows "Proposal pending", button Review). Audit row
`settings.value_proposed` by "E2E owner (agent, Dev only)".

Not done: the approval. With two-person approval off the E2E owner could approve its own proposal (the code allows it),
but ADR 0006a A10h D6 says it is never the checker, so a person approves.

Tech lead clicks (1 minute, twice):

1. https://aa-cis.lumiguides.it.com/admin/platform/settings?app=cis&key=cis.billing.plan_fees_mode › **Review** ›
   **Approve**. Tell the agent.
2. Agent runs `node .tmp-session/S304/hand-steps-cis/aa1370_followup.cjs charge`: checks the value in force is
   `charge`, runs the SaaS draft for the rehearsal agency only (Booking, as the E2E owner), expects list prices (not
   0), then proposes `reference_only` (version 3).
3. Same page › **Review** › **Approve** again. Agent runs `aa1370_followup.cjs revert`: draft total 0.00 again.

Keep the window between 1 and 3 short: while `charge` is in force, the hourly CIS tick moves any ended trial without a
recorded payment to `past_due` (not back by itself), and every agency's Billing card / quote shows list totals.
If the step is dropped, reject the open proposal (same page › Review › Reject) so it does not stay pending.

## AA-1372 (a) — a viewer cannot approve AI text

1. A10b E2E CIS admin (00:12:38 UTC): `POST /admin/tenants/41ea21ee…/members/invitations`, role `viewer`, address from
   the secret (E2E mailbox domain, never printed) → **201**, membership `7fff1306-b169-4c25-b877-61a8b4d26873`,
   delivery `sent` (CRM 202). Audit row `tenant.member_invited` by "E2E CIS admin".
2. Viewer: `node tools/uat/accept-owner-invite.cjs --since 2026-12-04T00:12:29Z --identity studio-viewer` →
   `owner_invite_accepted`, `studio_status activated`, studio opens on "E2E Pilot Rehearsal Travel";
   `GET /api/tenant/me` → `content_studio_role: viewer`.
3. Viewer: `PATCH /api/tenant/v1/tours/versions/27d163ed-2f16-40d3-bb5a-2514584d4d34 {"action":"approve"}` (a version
   `ai_generated` / `waiting_approval`) → **403** `{"detail":"studio_role_forbidden","message":"Your Content studio role
   (viewer) cannot make this change."}`.
4. Shots: `aa1372a-viewer-my-tours.webp` (1 live, 4 "Waiting for my approval"), `aa1372a-viewer-drawer.webp` (no "Show
   on my site" button; "Only the account owner or an editor can approve text for your site").

UI note: the viewer's drawer still shows the field Edit / + Add / remove controls (writes are refused by the API; the
approve control is correctly hidden).

The viewer membership stays (the runbook identity `studio-viewer` needs it). Revert if wanted: CIS Tenant 360 › E2E
Pilot Rehearsal Travel › Members › the viewer row › Remove.

## AA-1372 (b) — agency approval off, then on, for the test agency

`cis.content.t2_requires_agency_approval` is a **single-approval** key (CIS 521: impact high, scope platform+tenant,
`approval: single`), not maker-checker: one administrator applies a change with a reason. The E2E owner set a tenant
value on the synthetic agency only (A10h D6: synthetic records).

| Step (UTC) | Value for the agency | Studio site state (viewer) | TripPlanner `/pilot-rehearsal-01/tours/galle-…-e5506b2d` |
|---|---|---|---|
| before | default `true` (on) | 1 live, 4 waiting_approval | 404 |
| 00:15:56 off | `false`, v1 (`3b56cb93-…`) | 00:16:07: **5 live** | 00:16:20: **200**, AI title "Galle Cycling Tour: Cinnamon, Tea Gardens & Villages" |
| 00:17:00 on | `true`, v2 (`f38d493b-…`) | 00:17:03: 1 live, 4 waiting_approval | **still 200 with the AI title at 01:35:17** (78 min, 75 polls, every minute); the 3 other waiting tours, never opened while off, answer 404 at 01:36:47 |

Audit (Platform › Audit log, resource `setting`): four rows by "E2E owner (agent, Dev only)": `settings.value_proposed`
+ `settings.value_approved` for v1 (reason "S304 AA-1372 live check on the synthetic rehearsal agency: …") and for v2
(reason "S304 AA-1372 live check done: …").

Shots: `aa1372b-studio-off.webp`, `aa1372b-studio-on.webp`, `aa1372b-tp-off-1440.webp`, `aa1372b-tp-off-390.webp`,
`aa1372b-setting-row.webp` ("2 tenant values").

**Finding (TripPlanner cache, for the orchestrator).** Switching approval back on hides the text in CIS at once
(studio states, and the agency's other waiting tours 404 on the site), but the one tour page that was opened while the
value was off kept serving the AI text for at least 78 minutes, well past the 30 minutes the setting guide and CIS 521
promise. `lib/catalog.ts` caches the browse read for 1800 s (tag `CATALOG_CACHE_TAG`) on top of the browse Lambda's own
CDN TTL; a page polled every minute (stale-while-revalidate) apparently never gets a fresh copy. Not fixed in this lane
(TripPlanner code, read only here). Likely fixes: purge the catalogue tag when this setting changes (as a tour lifecycle
event does), or make the "30 minutes" promise match the stacked caches. Poll log: `evidence.json` → `tripplanner_on`.

Side observation: the hero image of that TripPlanner page is the Seema Malaka temple in Colombo, not Galle (image
choice, not part of this check).

Revert: none needed: the agency is back on (value `true` = the platform default). The tenant value row v2 stays as the
history.

## Files

- `evidence.json`: statuses, ids, audit rows (no address, no token).
- Scripts (not committed, `.tmp-session/S304/hand-steps-cis/`): `session.cjs` (E2E sign-ins), `api.cjs` / `bapi.cjs`
  (CIS / Booking BFF calls), `invite_viewer.cjs`, `viewer_probe.cjs`, `viewer_states.cjs`, `tp_shot.cjs`,
  `aa1370_followup.cjs` (the AA-1370 steps after each approval).

## AA-1372 — fix shipped and re-checked (S304, 10:4x ICT)

Root cause (lane l7): the agency tour page renders per request; Next 16 returns a stale cached 200 and refreshes in the
background, but stores only a refresh that answers 200, so after the tour leaves the agency's view (404) the old AI
text was never replaced. Fix: root #1139 (`catalog.tour.lifecycle.v1` 1.1, tenant_text notice), TripPlanner #335
(`85328b52`, per-tenant cache tag + a real 30-minute bound), CIS #1811 (`8745544f`, purge notice on approval decisions
and on an approved change of the setting). CIS Security Audit needed CIS #1812 first (dompurify 3.5.0, GHSA-hrxw-jjj6-2g2j).

Live re-check as the E2E owner on the synthetic agency (`aa1372_purge_live.cjs`): page 404 before; approval off (v3)
→ page 200; approval on (v4) → **page 404 after 6 s**. Final state: on (the default).
