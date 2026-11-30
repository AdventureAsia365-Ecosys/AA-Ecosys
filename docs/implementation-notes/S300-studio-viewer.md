# S300 — a dedicated Content studio viewer for the UAT harness (UI observation O2)

Source: S299 UI evidence (`docs/audits/2026-11-30-S299-session/ui/README.md`, O2): the `studio` identity
(`crm/dev/e2e-test-studio/viewer`, Atlas & Hearth) answers `content_studio_role: owner` since S256, so no identity
could check a viewer refusal (AA prices, 403 / "ask your owner").

## Decisions
- Keep `studio` as it is (an owner) and only correct its description: the AA-Partner portal smoke (GitHub
  `E2EPORTAL*`) signs in as the same person, needs the owner pages, and clicks the first studio option on the chooser.
  Turning it back into a viewer, or giving that person a second membership, would break that smoke.
- New identity `studio-viewer` = the pilot rehearsal agency's E2E **agent** person
  (`crm/dev/e2e-test-crm/pilot-rehearsal-01-agent`, partner pool, password + authenticator), given a Content studio
  `viewer` membership on "E2E Pilot Rehearsal Travel". An agency agent who may read the studio is the common real case.
  No new Cognito user, mailbox recipient, secret or Terraform change.
- `lib/signin.cjs` refuses the `studio-viewer` session unless `GET /api/tenant/me` says `content_studio_role` =
  `viewer`, so a future role drift fails loudly instead of silently testing as an owner (the O2 root cause).
- The pilot guard pins `studio-viewer` to `pilot-rehearsal-01`, like `studio-rehearsal`.
- `accept-owner-invite.cjs --identity studio-viewer` accepts the viewer invitation (same claim and accept as the owner;
  the person already has an account).
- New read-only dry-run scenario PRT-15: the viewer opens AA prices and sees the "ask your owner" line, no toolbar.

## Changed
- `tools/uat/lib/{rehearsal,signin,pilot-guard,dryrun-core,catalogue}.cjs`, `accept-owner-invite.cjs`,
  `scenarios/dryrun.cjs`, `scenarios/content-studio/prt-15.cjs`, `catalogue.json`, tests (owner-invite, rehearsal).
- Docs: the dry-run table of the S260 UAT plan, the identity table of `docs/ops/runbooks/pilot-rehearsal.md`.

## Tradeoffs
- The agent person now holds a studio membership on its own agency. Its CRM steps (REH-07) sign in on the CRM host and
  are not affected; the rehearsal Members tab lists one more member (REH-02 only checks the owner is active).
- A brand-new dedicated invitee (a third `studio_invitees` mailbox, a new secret at 0.40 USD a month, the phase 2
  enrolment) was weighed and not chosen: more moving parts for the same check.

## Should know
- Live steps (Dev, synthetic agency only): (1) invite the agent's E2E address as **Viewer** on CIS Tenant 360 ›
  `E2E Pilot Rehearsal Travel` › Members › Invite (the E2E CIS admin may send viewer invitations on synthetic tenants,
  ADR 0006a A10b-1; or the A10h E2E owner / tech lead); note the time just before; (2)
  `node tools/uat/accept-owner-invite.cjs --since <ISO> --identity studio-viewer`; (3)
  `node tools/uat/dryrun.cjs --only PRT-15`. If CIS answers that the person is already a member, change that member's
  role to Viewer on the same tab instead of inviting.
- Until step 1–2 run, PRT-15 fails at sign-in with "the studio user has no active Content studio membership" (or the
  role message): that is the intended signal.
