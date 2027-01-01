// Sign-in per identity for the UAT dry run (AA-1009, skill aa-uat-video §2.5): each identity signs in ONCE, in its own
// unrecorded headless Chromium, and the scenarios start from the saved storageState (UAT_STORAGE_STATE). A saved state
// is reused while the app still accepts it, so a run asks for at most one code per identity. Cost $0 (AWS reads only).
//
//   node tools/uat/lib/signin.cjs cis-admin booking studio crm    sign in (or check the saved session) from the shell
//   const { ensureState } = require('./signin.cjs'); const file = await ensureState('booking');
//
// Identities (skill aa-ui-verify §3 / §3a; plan docs/audits/2026-10-30-S260-uat-video-plan §1):
//   public     no sign-in.
//   cis-admin  Dev-only E2E CIS admin e2e-cis-admin@e2e-mail… on the CIS admin production host: managed login with an
//              e-mail code read from the e2e mailbox prefix inbound-admin/ (admin profile only: aa365-sso or the MFA fallback). Read-only session
//              (the API refuses writes with 403 e2e_read_only).
//   booking    WORKFORCE E2E staff e2e-booking@e2e-mail… (booking-admin) on the Booking admin: e-mail code from inbound/.
//              Read-only session (403 e2e_read_only on every write).
//   studio     the E2E studio user of the E2E tenant Atlas & Hearth (partner pool, password + authenticator), secret
//              crm/dev/e2e-test-studio/viewer (UAT_STUDIO_SECRET overrides). Despite the secret's name it is an OWNER
//              since S256 (the AA-Partner portal smoke signs in as the same person and needs the owner pages); the
//              read-only scenarios do not depend on the role. Role checks use studio-viewer.
//   studio-viewer  the Content studio VIEWER (S300, observation O2): the pilot rehearsal agency's E2E agent person
//              (secret crm/dev/e2e-test-crm/pilot-rehearsal-01-agent, UAT_STUDIO_VIEWER_SECRET overrides; lib/rehearsal.cjs)
//              with a studio viewer membership on "E2E Pilot Rehearsal Travel" (runbook: invite it as Viewer on
//              Tenant 360 > Members, then accept-owner-invite.cjs --identity studio-viewer). The sign-in is refused
//              unless GET /api/tenant/me answers content_studio_role "viewer", so a role drift fails loudly.
//   studio-editor  Content studio EDITOR of the E2E tenant (AA-855; the A10b-1 invitee e2e-test-studio-editor@), same
//              flow, secret crm/dev/e2e-test-studio/editor (UAT_STUDIO_EDITOR_SECRET overrides). It CAN write: only
//              write scenarios use it (PRT-02, PRT-06). No secret yet = BLOCKED with that reason, not a crash.
//   studio-audit  the partner E2E person who is an EDITOR in the four synthetic audit tenants (AA-855 W-01..W-04;
//              lib/studio-audit.cjs): secret crm/dev/e2e-test-crm/harbour-lights-owner (UAT_STUDIO_AUDIT_SECRET), same
//              partner flow; the studio opens on THIS run's audit tenant (env UAT_STUDIO_TENANT, default
//              audit-atlas-hearth), chosen on the studio chooser by its invented display name and checked through
//              GET /api/tenant/me. One state file per audit tenant. It CAN write: only the write scenarios use it.
//   booking-staff / booking-maker / booking-checker  the Dev-only Booking E2E writers (root ADR 0006a A10e):
//              e2e-booking-staff@ (booking-sales: supplier booking request + confirm), e2e-booking-maker@ (booking-finance:
//              record an agency payment), e2e-booking-checker@ (booking-finance: approve or reject it), each held by
//              Booking to its own writes on synthetic agencies. Same managed login as booking; their codes land under
//              inbound-admin/ (admin profile only: aa365-sso or the MFA fallback). They CAN write: only write-set scenarios use them. The saved
//              session is kept only while staff/me answers for that same address.
//   booking-pricing-maker  the Booking E2E pricing maker e2e-cis-cs@ (cis-customer_success + booking-contracting, root
//              ADR 0006a A10e-2 / A10e-3): synthetic suppliers, price workbook imports, version submits on synthetic
//              plans; never approves. Same managed login, code under inbound-admin/. Only tools/uat/b2b-fixture.cjs
//              uses it (not a scenario identity).
//   booking-pricing-checker  the Booking E2E pricing checker e2e-booking-pricing-checker@ (booking-contracting, root ADR
//              0006a A10e-2 / A10e-6): approves the pricing maker's synthetic bills and versions, never a person's.
//              Only tools/uat/b2b-e2e.cjs step 10 uses it (the supplier bill's second person).
//   booking-owner  the Dev-only E2E administrator e2e-owner@ (cis-admin + booking-admin, root ADR 0006a A10h) on the
//              Booking admin: a plain administrator session (NOT an E2E writer: Booking does not limit it to synthetic
//              records, the caller does, rule D6). Only tools/uat/b2b-e2e.cjs step 10 uses it, on the run's own
//              synthetic trip case (Generate, the payout attempt, the cleanup), every write capped by the run's guard.
//   booking-custom-maker  the Dev-only custom-role maker e2e-custom-maker@ (root ADR 0006a A10g) on the Booking admin: the
//              content + operations custom role; Booking lets it make and switch off its own SYNTHETIC supplier only.
//   cis-owner / cis-content-lead / cis-content  the Dev-only E2E administrator e2e-owner@ (A10h), the content lead
//              e2e-cis-content-lead@ (A10f, read-only in CIS today) and the Content Team e2e-cis-content@ (A10i: saves
//              and sends a synthetic tour's draft for approval, never publishes) on the CIS admin. Used only by
//              tools/uat/owner-walks.cjs (AA-1158, AA-1148, AA-1429), whose write allow-list holds them to synthetic records.
//   cis-business-owner  the Dev-only E2E business owner e2e-business-owner@ (root ADR 0006a A10j) on the CIS admin: an
//              administrator session, read-only apart from adding and locking SYNTHETIC staff and E2E accounts. Only
//              tools/uat/staff-add-lock-walk.cjs (AA-1110) uses it.
//   studio-rehearsal  the E2E OWNER of the synthetic pilot rehearsal agency pilot-rehearsal-01 (AA-1086 REH-*;
//              lib/rehearsal.cjs): secret crm/dev/e2e-test-crm/pilot-rehearsal-01-owner (UAT_STUDIO_REHEARSAL_SECRET), same
//              partner flow; the studio opens on "E2E Pilot Rehearsal Travel". Needs the owner's Content studio
//              membership (runbook step 2: the tech lead's owner invitation, accepted from the e2e inbox by
//              tools/uat/accept-owner-invite.cjs). It CAN write and pay: only the REH write scenarios use it.
//   crm        Owner of the invented agency of the CRM review set: lib/crm-signin.cjs identity A, with its own state
//              file (work/dryrun/.state-crm.json, never the review set's). This account CAN write (the CRM has no
//              read-only role yet): the runner leaves its scenarios out unless --include-writable (dryrun-core.cjs).
//   crm-sc     Owner of the synthetic agency Southern Cross Journeys: lib/crm-signin.cjs identity SC. E2E Dev never signs
//              in as it, so a live check of the CRM may use it while that suite runs (AA-1470). It CAN write; no dry-run
//              scenario uses it.
//   crm-rehearsal, crm-rehearsal-agent  Owner and agent of the pilot rehearsal agency pilot-rehearsal-01 (runbook
//              docs/ops/runbooks/pilot-rehearsal.md): lib/crm-signin.cjs identities RO and RA, secrets
//              crm/dev/e2e-test-crm/pilot-rehearsal-01-owner / -agent. They CAN write; the pilot guard pins every
//              scenario of theirs to that agency. Only the rehearsal write set (scenarios/crm/reh-*.cjs) uses them.
//   crm-staff  The AA staff console's E2E user e2e-crm-staff@e2e-mail… (root ADR 0006a A10c, WORKFORCE groups crm-ops +
//              crm-support) on the CRM web /staff: managed login with an e-mail code from inbound-admin/ (admin profile
//              profile only). The CRM keeps it to synthetic agencies (403 e2e_synthetic_only elsewhere).
// Secrets and codes are read at run time and never printed, logged or written; the state files go to
// work/dryrun/.state-<identity>.json (chmod 600, gitignored). No screenshot or trace is ever taken here.
'use strict';
const fs = require('fs');
const { launch } = require('./launch.cjs');
const path = require('path');
const crm = require('./crm-signin.cjs');
const mailbox = require('./mailbox.cjs');
const { redact } = require('./dryrun-core.cjs');
const studioAudit = require('./studio-audit.cjs');
const rehearsal = require('./rehearsal.cjs');
const net = require('./net-check.cjs');

const CIS = (process.env.UAT_CIS_ADMIN || 'https://aa-cis.lumiguides.it.com').replace(/\/+$/, '');
const BOOKING = crm.BOOKING;
const PARTNER = crm.PARTNER;
const STAFF_AUTH_HOST = 'staff-auth.lumiguides.it.com';
const WORK = path.join(__dirname, '..', 'work', 'dryrun');
const STUDIO_SECRETS = {
  studio: process.env.UAT_STUDIO_SECRET || 'crm/dev/e2e-test-studio/viewer',
  'studio-editor': process.env.UAT_STUDIO_EDITOR_SECRET || 'crm/dev/e2e-test-studio/editor',
  'studio-audit': studioAudit.secretId(),
  'studio-rehearsal': rehearsal.secretId(),
  'studio-viewer': rehearsal.viewerSecretId(),
};
// The studio role an identity must hold on its tenant (GET /api/tenant/me content_studio_role); checked after every
// sign-in or session reuse.
const STUDIO_ROLES = { 'studio-viewer': 'viewer' };
const STUDIO_IDENTITIES = Object.keys(STUDIO_SECRETS);

const STAFF = {
  'cis-admin': { origin: CIS, email: 'e2e-cis-admin@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  booking: { origin: BOOKING, email: 'e2e-booking@e2e-mail.lumiguides.it.com', prefix: 'inbound/' },
  // A10e writers (AA-Booking app/auth/e2e_staff.py E2E_WRITERS); codes in the admin-only prefix.
  'booking-staff': { origin: BOOKING, email: 'e2e-booking-staff@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  'booking-maker': { origin: BOOKING, email: 'e2e-booking-maker@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  'booking-checker': { origin: BOOKING, email: 'e2e-booking-checker@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  // A10e-2 / A10e-3 pricing maker (the CIS A10d address with the "Pricing team" preset): synthetic suppliers, price
  // workbook imports and version submits; never approves (AA-Booking app/auth/e2e_staff.py E2E_PRICING_MAKER_EMAIL).
  'booking-pricing-maker': { origin: BOOKING, email: 'e2e-cis-cs@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  // A10e-6 pricing checker (AA-Booking app/auth/e2e_staff.py E2E_PRICING_CHECKER_EMAIL) and the A10h E2E administrator
  // (AA-Booking app/auth/e2e_owner.py E2E_OWNER_EMAIL); codes in the admin-only prefix.
  'booking-pricing-checker': { origin: BOOKING, email: 'e2e-booking-pricing-checker@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  'booking-owner': { origin: BOOKING, email: 'e2e-owner@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  'booking-custom-maker': { origin: BOOKING, email: 'e2e-custom-maker@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  'cis-owner': { origin: CIS, email: 'e2e-owner@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  'cis-content-lead': { origin: CIS, email: 'e2e-cis-content-lead@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  // AA-1429 A10i: the Dev-only Content Team (built-in content role); saves and sends a synthetic tour's draft only.
  'cis-content': { origin: CIS, email: 'e2e-cis-content@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  // AA-1110 A10j: the Dev-only E2E business owner; adds and locks synthetic staff only.
  'cis-business-owner': { origin: CIS, email: 'e2e-business-owner@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
  'crm-staff': { origin: PARTNER, email: 'e2e-crm-staff@e2e-mail.lumiguides.it.com', prefix: 'inbound-admin/' },
};
// The Booking staff sessions kept only while staff/me names their own address (the A10e writers and the A10h
// administrator).
const BOOKING_WRITERS = ['booking-staff', 'booking-maker', 'booking-checker', 'booking-pricing-maker', 'booking-pricing-checker',
  'booking-owner', 'booking-custom-maker'];
// The CIS staff sessions of the owner walks and the add / lock walk: the role GET /admin/session must answer for each
// (their address is checked too, cisRoleAlive).
const CIS_ROLES = { 'cis-owner': 'admin', 'cis-content-lead': 'content_lead', 'cis-content': 'content',
  'cis-business-owner': 'admin' };
// The CRM identities of the pilot rehearsal: lib/crm-signin.cjs identity per harness identity.
const CRM_REHEARSAL = { 'crm-rehearsal': 'RO', 'crm-rehearsal-agent': 'RA' };
// Every CRM identity with a state file of its own here: the two above and the spare owner for live checks (AA-1470).
const CRM_OWN_STATE = { ...CRM_REHEARSAL, 'crm-sc': 'SC' };

function statePath(who) {
  // studio-audit: one session per audit tenant (the studio cookies name the tenant they were exchanged for).
  if (who === 'studio-audit') return path.join(WORK, `.state-studio-audit-${studioAudit.auditTenant().slug}.json`);
  return path.join(WORK, `.state-${who}.json`);
}

/** Fill a managed-login field once its page settled; refill until the value is kept (lesson S253, AA-979). */
async function fillSettled(page, loc, value) {
  const { expect } = require('@playwright/test');
  await expect(loc).toBeVisible({ timeout: 30_000 });
  await page.waitForLoadState('load', { timeout: 15_000 }).catch(() => {});
  await expect(async () => {
    await loc.fill(value);
    await page.waitForTimeout(250);
    await expect(loc).toHaveValue(value, { timeout: 1_000 });
  }).toPass({ timeout: 15_000 });
}

/** After "Next": the code field directly (passwordless user) or the method choice first (pick the e-mail code). */
async function reachCodeStep(page) {
  const { expect } = require('@playwright/test');
  const code = page.getByLabel(/verification code|sign-in code|^code$/i).first();
  await expect.poll(async () => {
    if (await code.isVisible().catch(() => false)) return 'code';
    const choice = page.getByRole('button', { name: /email|one-time code/i }).or(page.getByRole('radio', { name: /email/i })).first();
    if (await choice.isVisible().catch(() => false)) {
      await choice.click({ timeout: 5_000 }).catch(() => {});
      const next = page.getByRole('button', { name: /^(next|continue)$/i }).first();
      if (await next.isVisible().catch(() => false)) await next.click({ timeout: 5_000 }).catch(() => {});
    }
    return 'waiting';
  }, { timeout: 30_000, intervals: [500, 1000, 2000] }).toBe('code');
  return code;
}

/** The hop to the managed login. A timeout here is marked: with a saved session it is usually that stale session. */
async function toStaffAuth(page) {
  try {
    await page.waitForURL((u) => u.host === STAFF_AUTH_HOST, { timeout: 30_000, waitUntil: 'commit' });
  } catch (e) {
    e.cognitoHop = true;
    throw e;
  }
}

/**
 * Runs `attempt(withSavedState)`. When it fails at the hop to the managed login while a saved session file was loaded, the
 * file is deleted and the sign-in runs once more in a fresh context (S280, S313 lesson 265: a stale saved session kept
 * the app from redirecting to Cognito, and the timeout looked like a broken login).
 */
async function withFreshRetry(file, attempt) {
  const saved = fs.existsSync(file);
  try {
    return await attempt(saved);
  } catch (e) {
    if (!saved || !e.cognitoHop) throw e;
    fs.rmSync(file, { force: true });
    console.warn('signin: the saved session was stale (no redirect to the managed login); deleted it, signing in again once');
    return attempt(false);
  }
}

/** Staff app (CIS admin or Booking admin): /login -> "Sign in with company email" -> e-mail code -> back on the app. */
async function staffLogin(page, cfg) {
  await page.goto(`${cfg.origin}/login`, { waitUntil: 'domcontentloaded' });
  const go = page.getByRole('link', { name: /sign in with company email/i })
    .or(page.getByRole('button', { name: /sign in with company email/i })).first();
  await go.waitFor({ state: 'visible', timeout: 20_000 });
  await go.click();
  await toStaffAuth(page);
  await fillSettled(page, page.getByLabel(/email/i).first(), cfg.email);
  const before = await mailbox.baseline(cfg.prefix);
  const since = new Date();
  await page.getByRole('button', { name: /^next$/i }).click({ timeout: 10_000 });
  const field = await reachCodeStep(page);
  const code = await mailbox.waitForCode({ recipient: cfg.email, prefix: cfg.prefix, before, since });
  await field.fill(code);
  await page.getByRole('button', { name: /^(continue|sign in|next)$/i }).first().click({ timeout: 10_000 });
  await page.waitForURL((u) => u.origin === cfg.origin && !u.pathname.startsWith('/login'), { timeout: 45_000, waitUntil: 'commit' });
}

/**
 * AA staff console of the CRM web (/staff, WORKFORCE crm-staff client): its own sign-in route goes straight to the
 * managed login (no "Sign in with company email" page), then the e-mail code, then back on /staff.
 */
async function crmStaffLogin(page, cfg) {
  await page.goto(`${cfg.origin}/staff/auth/sign-in?next=${encodeURIComponent('/staff/ops')}`, { waitUntil: 'domcontentloaded' });
  await toStaffAuth(page);
  await fillSettled(page, page.getByLabel(/email/i).first(), cfg.email);
  const before = await mailbox.baseline(cfg.prefix);
  const since = new Date();
  await page.getByRole('button', { name: /^next$/i }).click({ timeout: 10_000 });
  const field = await reachCodeStep(page);
  const code = await mailbox.waitForCode({ recipient: cfg.email, prefix: cfg.prefix, before, since });
  await field.fill(code);
  await page.getByRole('button', { name: /^(continue|sign in|next)$/i }).first().click({ timeout: 10_000 });
  await page.waitForURL((u) => u.origin === cfg.origin && u.pathname.startsWith('/staff/') && !u.pathname.startsWith('/staff/auth')
    && !u.pathname.startsWith('/staff/signed-out'), { timeout: 45_000, waitUntil: 'commit' });
}

/** Is the staff console session alive, with the crm-ops group? The S-02 board renders on /staff/ops. */
async function crmStaffAlive(page) {
  await page.goto(`${PARTNER}/staff/ops`, { waitUntil: 'domcontentloaded' });
  await page.waitForLoadState('networkidle', { timeout: 15_000 }).catch(() => {});
  const u = new URL(page.url());
  if (u.origin !== PARTNER || u.pathname !== '/staff/ops') return false;
  return page.getByTestId('staff-ops-board').isVisible({ timeout: 15_000 }).catch(() => false);
}

/** Is the CIS admin session alive? /admin/overview opens (admin only) without a bounce to /login. */
async function cisAlive(page) {
  await page.goto(`${CIS}/admin/overview`, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1_500);
  const u = new URL(page.url());
  if (u.origin !== CIS || u.pathname !== '/admin/overview') return false;
  return page.getByRole('button', { name: 'Account menu' }).isVisible({ timeout: 15_000 }).catch(() => false);
}

/** The `email` claim of a staff access token (the WORKFORCE trigger adds it, CIS binds the staff row by it), or null. */
function tokenEmail(token) {
  try {
    const { email } = JSON.parse(Buffer.from(String(token).split('.')[1], 'base64url').toString('utf8'));
    return typeof email === 'string' ? email.trim().toLowerCase() : null;
  } catch {
    return null;
  }
}

/**
 * Is the CIS session alive with `role` and of `email`? Today opens for every staff role; /api/admin/session names the
 * role but no address, so the address is read from the access token that answer was given for: an administrator's own
 * saved session has the same role and must not pass as the E2E owner. The token is never printed.
 */
async function cisRoleAlive(page, role, email) {
  await page.goto(`${CIS}/admin/today`, { waitUntil: 'domcontentloaded' });
  if (new URL(page.url()).pathname.startsWith('/login')) return false;
  const res = await page.context().request.get(`${CIS}/api/admin/session`, { timeout: 20_000 });
  if (res.status() !== 200) return false;
  const hint = await res.json().catch(() => null);
  if (!hint || hint.role !== role) return false;
  const cookie = (await page.context().cookies(CIS)).find((c) => c.name === 'cis_admin_token');
  return !!email && !!cookie && tokenEmail(cookie.value) === email;
}

/**
 * Is the Booking session alive? The BFF's staff/me answers 200 for the E2E staff. With `email` (the A10e writers) the
 * answer must also name that address, so a writer's run never goes on with another person's session.
 */
async function bookingAlive(page, email = null) {
  await page.goto(`${BOOKING}/`, { waitUntil: 'domcontentloaded' });
  if (new URL(page.url()).pathname.startsWith('/login')) return false;
  const res = await page.context().request.get(`${BOOKING}/api/booking/staff/me`, { timeout: 20_000 });
  if (res.status() !== 200) return false;
  if (!email) return true;
  const me = await res.json().catch(() => null);
  return !!me && typeof me.email === 'string' && me.email.trim().toLowerCase() === email;
}

/** Partner pool managed login with password + authenticator code (the studio user; never logged). */
async function partnerLogin(page, c) {
  const { expect } = require('@playwright/test');
  const next = () => page.getByRole('button', { name: /^(next|sign in|continue|submit|verify)$/i }).first().click();
  await fillSettled(page, page.getByLabel(/email/i).first(), c.email);
  const password = page.getByLabel(/^password$/i).first();
  if (!(await password.isVisible().catch(() => false))) await next();
  await expect(password).toBeVisible({ timeout: 30_000 });
  await password.fill(c.password);
  await next();
  const code = page.getByLabel(/code/i).first();
  await expect(code).toBeVisible({ timeout: 30_000 });
  await code.fill(await crm.freshTotp(c.totpSecret));
  await next();
  const skip = page.getByRole('button', { name: /skip|not now|later/i }).first();
  if (await skip.isVisible({ timeout: 5_000 }).catch(() => false)) await skip.click();
}

/** The option of `tenantName` on the one agency chooser (/select-agency, AA-1261), never just the first one. */
async function chooseStudio(page, tenantName) {
  if (!tenantName) {
    await page.getByTestId('agency-option').first().getByRole('button').click();
    return;
  }
  const option = page.getByTestId('agency-option').filter({ has: page.getByText(tenantName, { exact: true }) });
  await option.first().waitFor({ state: 'visible', timeout: 30_000 });
  if ((await option.count()) !== 1) throw new Error('the studio chooser does not list the audit tenant exactly once');
  await option.getByRole('button').click();
}

/** The studio flow of AA-Partner e2e/smoke-portal/auth.setup.ts: hop until the studio dashboard renders. */
async function studioLogin(page, alreadyThere, creds, tenantName = null) {
  const origin = PARTNER;
  let signedIn = false;
  if (!alreadyThere) await page.goto(`${origin}/portal/dashboard`, { waitUntil: 'domcontentloaded' });
  for (let hops = 0; hops < 30; hops++) {
    await page.waitForLoadState('domcontentloaded');
    const u = new URL(page.url());
    if (u.origin !== origin) {
      if (signedIn) throw new Error(`sent to the sign-in again (${u.host}): check the studio user's password and authenticator`);
      await partnerLogin(page, creds);
      signedIn = true;
      await page.waitForURL((x) => x.origin === origin, { timeout: 60_000 });
      continue;
    }
    if (u.pathname.startsWith('/portal/')) {
      await page.getByTestId('portal-sidebar').waitFor({ state: 'visible', timeout: 30_000 });
      return;
    }
    if (u.pathname === '/portal-access/none') throw new Error('the studio user has no active Content studio membership');
    if (u.pathname === '/select-agency') {
      await chooseStudio(page, tenantName);
      await page.waitForURL((x) => x.pathname !== '/select-agency', { timeout: 30_000 });
      continue;
    }
    if (signedIn && !u.pathname.startsWith('/auth/')) {
      await page.goto(`${origin}/portal/dashboard`, { waitUntil: 'domcontentloaded' });
      continue;
    }
    await page.waitForURL((x) => x.href !== u.href, { timeout: 30_000 });
  }
  throw new Error('too many hops on the way to the studio');
}

/** GET /api/tenant/me of the active studio session (the pilot guard's own read), or null. */
async function studioMe(page) {
  const res = await page.context().request.get(`${PARTNER}/api/tenant/me`, { headers: { Accept: 'application/json' }, timeout: 20_000, maxRedirects: 0 });
  if (res.status() !== 200) return null;
  return res.json().catch(() => null);
}

/** The active studio tenant's display name, or null. */
async function studioTenantName(page) {
  const body = await studioMe(page);
  return body && typeof body.tenant_name === 'string' ? body.tenant_name : null;
}

/** Throws unless the active studio session holds `role` (content_studio_role of GET /api/tenant/me). */
async function ensureStudioRole(page, role) {
  const body = await studioMe(page);
  const got = body && typeof body.content_studio_role === 'string' ? body.content_studio_role : 'unknown';
  if (got !== role) throw new Error(`the studio role on this tenant is ${got}, not ${role}`);
}

/**
 * Put the signed-in studio on `tenantName`: nothing when it is already there, else the chooser (the person holds
 * several studio memberships; the chooser exchanges the partner session for the chosen tenant). Throws when the
 * studio does not land on it.
 */
async function ensureStudioTenant(page, tenantName) {
  if ((await studioTenantName(page)) === tenantName) return;
  await page.goto(`${PARTNER}/select-agency?manual=1&next=${encodeURIComponent('/portal/dashboard')}`, { waitUntil: 'domcontentloaded' });
  if (new URL(page.url()).pathname !== '/select-agency') throw new Error('the studio chooser did not open (one membership only?)');
  await chooseStudio(page, tenantName);
  await page.waitForURL((x) => x.pathname.startsWith('/portal/'), { timeout: 30_000 });
  await page.getByTestId('portal-sidebar').waitFor({ state: 'visible', timeout: 30_000 });
  if ((await studioTenantName(page)) !== tenantName) throw new Error('the studio did not open on the audit tenant');
}

async function studioAlive(page) {
  await page.goto(`${PARTNER}/portal/dashboard`, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(1_500);
  const u = new URL(page.url());
  if (u.origin !== PARTNER || !u.pathname.startsWith('/portal/')) return false;
  return page.getByTestId('portal-sidebar').isVisible({ timeout: 15_000 }).catch(() => false);
}

/**
 * A valid storageState file for `who` (null for public): the saved one when the app still accepts it, else a fresh
 * sign-in. Returns { file, reused }. Throws with a one-line, redacted reason.
 */
async function ensureState(who) {
  if (who === 'public' || who === 'traveller') return { file: null, reused: true }; // guests: no session
  if (who === 'crm') {
    const target = statePath('crm');
    const existed = fs.existsSync(target);
    let file;
    try {
      file = await crm.ensureState('A', target);
    } catch (e) {
      throw new Error(`crm: ${redact(String(e.message || e).split('\n')[0])}`);
    }
    return { file, reused: existed };
  }
  if (CRM_OWN_STATE[who]) {
    const target = statePath(who);
    const existed = fs.existsSync(target);
    let file;
    try {
      file = await crm.ensureState(CRM_OWN_STATE[who], target);
    } catch (e) {
      throw new Error(`${who}: ${redact(String(e.message || e).split('\n')[0])}`);
    }
    return { file, reused: existed };
  }
  if (!['cis-admin', 'booking', 'crm-staff', ...Object.keys(CIS_ROLES), ...BOOKING_WRITERS, ...STUDIO_IDENTITIES].includes(who)) throw new Error(`unknown identity ${who}`);
  // A studio identity's secret is read before any browser starts: a missing one (the editor not enrolled yet) is a
  // clear BLOCKED reason, not a crash half-way through a sign-in. Never printed.
  let studioCreds = null;
  if (STUDIO_IDENTITIES.includes(who) && !fs.existsSync(statePath(who))) {
    try {
      studioCreds = crm.secretCreds(STUDIO_SECRETS[who]);
    } catch (e) {
      throw new Error(`${who}: BLOCKED: ${redact(String(e.message || e).split('\n')[0])}`);
    }
  }
  net.assertEgress();
  const { chromium } = require('@playwright/test');
  fs.mkdirSync(WORK, { recursive: true, mode: 0o700 });
  fs.chmodSync(WORK, 0o700);
  const file = statePath(who);
  return withFreshRetry(file, (saved) => signInOnce(who, chromium, file, saved, studioCreds));
}

/** One sign-in (or session check) of ensureState in its own browser. */
async function signInOnce(who, chromium, file, saved, studioCreds) {
  const browser = await launch(chromium, { headless: true });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'en-US',
      ...(saved ? { storageState: file } : {}) });
    const page = await context.newPage();
    const geo = net.watchGeoBlock(page);
    let reused = false;
    try {
      if (who === 'cis-admin') {
        reused = await cisAlive(page);
        if (!reused) {
          await staffLogin(page, STAFF['cis-admin']);
          if (!(await cisAlive(page))) throw new Error('signed in, but /admin/overview did not open (is the user still cis-admin?)');
        }
      } else if (CIS_ROLES[who]) {
        reused = await cisRoleAlive(page, CIS_ROLES[who], STAFF[who].email);
        if (!reused) {
          await context.clearCookies();
          await staffLogin(page, STAFF[who]);
          if (!(await cisRoleAlive(page, CIS_ROLES[who], STAFF[who].email))) throw new Error(`signed in, but the CIS session is not ${CIS_ROLES[who]} with this identity's address`);
        }
      } else if (who === 'crm-staff') {
        reused = await crmStaffAlive(page);
        if (!reused) {
          await crmStaffLogin(page, STAFF['crm-staff']);
          if (!(await crmStaffAlive(page))) throw new Error('signed in, but the S-02 board did not render (is the user still in crm-ops?)');
        }
      } else if (who === 'booking') {
        reused = await bookingAlive(page);
        if (!reused) {
          await staffLogin(page, STAFF.booking);
          if (!(await bookingAlive(page))) throw new Error('signed in, but /api/booking/staff/me did not answer 200');
        }
      } else if (BOOKING_WRITERS.includes(who)) {
        const cfg = STAFF[who];
        reused = await bookingAlive(page, cfg.email);
        if (!reused) {
          // A stale session of the same browser profile must not survive into the new sign-in.
          await context.clearCookies();
          await staffLogin(page, cfg);
          if (!(await bookingAlive(page, cfg.email))) throw new Error('signed in, but /api/booking/staff/me did not answer 200 for this address');
        }
      } else {
        const tenantName = who === 'studio-audit' ? studioAudit.auditTenant().name
          : who === 'studio-rehearsal' || who === 'studio-viewer' ? rehearsal.TENANT.name : null;
        reused = await studioAlive(page);
        if (!reused) {
          if (!studioCreds) studioCreds = crm.secretCreds(STUDIO_SECRETS[who]);
          await studioLogin(page, true, studioCreds, tenantName);
          if (!(await studioAlive(page))) throw new Error('signed in, but the studio dashboard did not render');
        }
        if (tenantName) await ensureStudioTenant(page, tenantName);
        if (STUDIO_ROLES[who]) await ensureStudioRole(page, STUDIO_ROLES[who]);
      }
    } catch (e) {
      const where = (() => { try { const u = new URL(page.url()); return `${u.host}${u.pathname}`; } catch { return '?'; } })();
      if (geo()) throw new Error(`${who}: ${geo()}`);
      const err = new Error(`${who}: ${redact(String(e.message || e).split('\n')[0])} (at ${redact(where)})`);
      err.cognitoHop = Boolean(e.cognitoHop);
      throw err;
    }
    // Written by us with mode 600 from the first byte.
    fs.writeFileSync(file, JSON.stringify(await context.storageState()), { mode: 0o600 });
    fs.chmodSync(file, 0o600);
    await context.close();
    return { file, reused };
  } finally {
    await browser.close();
  }
}

module.exports = { ensureState, statePath, partnerLogin, toStaffAuth, withFreshRetry, cisRoleAlive, CIS, BOOKING, PARTNER, STAFF_AUTH_HOST, STUDIO_SECRETS, STUDIO_ROLES, STAFF, BOOKING_WRITERS, CIS_ROLES };

if (require.main === module) {
  (async () => {
    const who = process.argv.slice(2);
    for (const w of who.length ? who : ['cis-admin', 'booking', 'studio', 'crm']) {
      const r = await ensureState(w);
      console.log(`signin: ${w} ${r.reused ? 'saved session still valid' : 'signed in'}`);
    }
  })().catch((e) => { console.error(String(e.message || e).split('\n')[0]); process.exit(1); });
}
