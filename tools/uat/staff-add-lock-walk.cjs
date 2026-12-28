// The business owner's add / lock right, live on Dev, with a Dev-only test account and SYNTHETIC staff only, $0 (AA-1110;
// root ADR 0006a A16 the right, A10j the account; docs/ops/runbooks/pilot-rehearsal.md X6). A dry run unless --run:
//
//   node tools/uat/staff-add-lock-walk.cjs people [--run] [--address synthetic-<name>@adventure.asia]
//   node tools/uat/staff-add-lock-walk.cjs admin-lock [--run]
//
//   people      signs in as e2e-business-owner@ (signin.cjs identity cis-business-owner), adds a SYNTHETIC Content Team
//               person without an invitation, locks, unlocks and locks that person again. The person stays, locked. A rerun
//               finds the person and goes on without the add (reported as SKIP); --address with a new name proves the add
//               again (each name leaves one locked account in the directory and in Cognito)
//   admin-lock  locks the E2E CIS administrator e2e-cis-admin@ and is refused to unlock it. From then on that identity
//               (cis-admin) cannot sign in until the E2E owner (e2e-owner@, signin.cjs cis-owner) enables it on
//               Platform > Staff: do that at once
//
// The account never touches a real person: CIS refuses it (403 e2e_business_owner_scope, proven by the CIS unit tests), so
// this walk never tries it live. Every write also passes the allow-list below, in the script and again in the browser.
// The evidence JSON holds check ids, states and times: never a name or an address.
// Exit 0 PASS | 1 error | 2 FAIL | 5 REFUSED (a guard, before any write).
// Before: bash tools/uat/setup.sh once, VPN off, an acc2 AWS session (lib/aws-profile.cjs reads the sign-in code).
'use strict';
const fs = require('fs');
const path = require('path');
const E2E = require('./lib/b2b-e2e.cjs');

const WORK = path.join(__dirname, 'work', 'staff-add-lock-walk');
const IDENTITY = 'cis-business-owner';
const ME = 'e2e-business-owner@e2e-mail.lumiguides.it.com';
const ADMIN = 'e2e-cis-admin@e2e-mail.lumiguides.it.com';
const BASE = '/api/admin/';
const NAME = 'SYNTHETIC add and lock walk';
const DEFAULT_ADDRESS = 'synthetic-add-lock-walk@adventure.asia';
// The shape CIS accepts for this account (AA-CIS-App api/core/e2e_staff.py SYNTHETIC_STAFF_EMAIL).
const ADDRESS = /^synthetic-[a-z0-9][a-z0-9.-]*@adventure\.asia$/;
const STEPS = ['people', 'admin-lock'];
const EXIT = Object.freeze({ PASS: 0, ERROR: 1, FAIL: 2, REFUSED: 5 });
const USAGE = 'usage: node tools/uat/staff-add-lock-walk.cjs people|admin-lock [--run] [--address synthetic-<name>@adventure.asia] '
  + '[--out <file>]   (no --run: dry run, reads only)';

class Refused extends Error {}

function parseArgs(argv) {
  const [step, ...rest] = argv;
  if (!STEPS.includes(step)) throw new Error(`the first argument is a step\n${USAGE}`);
  const o = { step, run: false, address: DEFAULT_ADDRESS, out: null };
  for (let i = 0; i < rest.length; i++) {
    const a = rest[i];
    const val = () => {
      if (i + 1 >= rest.length || rest[i + 1].startsWith('--')) throw new Error(`${a} needs a value`);
      return rest[++i];
    };
    if (a === '--run') o.run = true;
    else if (a === '--address' && step === 'people') o.address = val();
    else if (a === '--out') o.out = val();
    else throw new Error(`unknown argument ${a}\n${USAGE}`);
  }
  if (!ADDRESS.test(o.address)) throw new Error('--address is synthetic-<name>@adventure.asia, lower case');
  return o;
}

const addBody = (address) => ({ email: address, display_name: NAME, role: 'content', send_invite: false });

/** 'read', 'add' or 'state'; throws on every other call. `pins`: the ids the walk read and found to be its own target. */
function assertWrite({ run, step, method, path: p, body, pins, address }) {
  const m = String(method || '').toUpperCase();
  if (['GET', 'HEAD', 'OPTIONS'].includes(m)) return 'read';
  if (run && m === 'POST') {
    if (step === 'people' && p === 'platform/staff' && JSON.stringify(body) === JSON.stringify(addBody(address))) return 'add';
    const hit = /^platform\/staff\/([0-9a-f-]{36})\/(?:disable|enable)$/.exec(p);
    if (hit && pins.has(hit[1]) && (body === undefined || body === null)) return 'state';
  }
  throw new Error(`write refused by the walk: ${m} ${String(p).split('?')[0]}${run ? '' : ' (dry run)'}`);
}

/** Why this session is not the A10j account in its exact shape ([] = it is). */
function sessionProblems(list) {
  const v = (list && list.viewer) || {};
  const me = ((list && list.staff) || []).find((s) => s.id === v.admin_id);
  return [
    (!me || me.email !== ME) && 'the session is not the E2E business owner',
    me && (me.is_owner || me.is_business_owner) && 'the test account holds the owner flag or the business-owner marker',
    !v.can_add_lock && 'the session has no add / lock right',
    (v.can_write || v.is_owner) && 'the session has the rights of a platform owner',
    !(((v.delegate_roles || {}).cis) || []).includes('content') && 'Content Team is not in cis.staff.delegate_roles',
  ].filter(Boolean);
}

class Walk {
  /** `api(method, path, body)` answers { status, data }: the browser's fetch on a real run, a fake in the unit tests. */
  constructor(opts, { api, pins = new Set(), now = () => new Date(), log = console.log }) {
    Object.assign(this, { opts, api, pins, now, log });
    this.checks = [];
    this.skipped = [];
    this.next = [];
    this.writes = [];
  }

  note(id, ok, detail = '') {
    const c = { id, ok: !!ok, detail: E2E.redact(detail) };
    this.checks.push(c);
    this.log(`${c.ok ? 'PASS' : 'FAIL'} ${id} ${c.detail}`.trimEnd());
    return c.ok;
  }

  must(id, problems) {
    const list = [].concat(problems).filter(Boolean);
    this.note(id, !list.length, list.join('; '));
    if (list.length) throw new Refused(`${id}: ${list[0]}`);
  }

  async call(method, p, body) {
    const kind = assertWrite({ ...this.opts, method, path: p, body, pins: this.pins });
    const { status, data } = await this.api(method, p, body);
    if (kind !== 'read') this.writes.push({ call: `${method} ${p}`, status });
    return { status, data: data || {} };
  }

  async staff() {
    const r = await this.call('GET', 'platform/staff');
    if (r.status !== 200) throw new Error(`GET platform/staff answered ${r.status}`);
    return r.data;
  }

  /** Lock (`disable`) or unlock (`enable`): both the directory and Cognito must have finished (200, not 502). */
  async set(id, action, checkId) {
    const r = await this.call('POST', `platform/staff/${id}/${action}`);
    const active = !!(r.data.staff && r.data.staff.is_active);
    return this.note(checkId, r.status === 200 && active === (action === 'enable'), `${r.status} ${active ? 'active' : 'locked'}`);
  }

  dry(...what) {
    for (const x of what) this.log(`  dry run, would: ${x}`);
  }

  async people() {
    const list = await this.staff();
    this.must('session', sessionProblems(list));
    let row = list.staff.find((s) => s.email === this.opts.address);
    this.must('person-is-synthetic', row && (!String(row.display_name).startsWith('SYNTHETIC') || row.role !== 'content'
      || row.booking_role || (row.crm_roles || []).length || row.custom_role) && 'the address belongs to another kind of account');
    if (!this.opts.run) {
      this.dry(...(row ? [] : ['add the SYNTHETIC Content Team person, no invitation']), 'lock, unlock and lock the SYNTHETIC person');
      return;
    }
    if (row) {
      this.skipped.push('add');
      this.log('SKIP add: the person exists from an earlier run (--address with a new name proves the add again)');
    } else {
      const r = await this.call('POST', 'platform/staff', addBody(this.opts.address));
      row = r.data.staff;
      this.note('add', r.status === 201 && row && row.is_active && row.role === 'content' && !r.data.invite_job_id
        && !row.last_invite_requested_at, `${r.status}${r.data.invite_job_id ? ', an invitation was queued' : ''}`);
      if (!row || row.email !== this.opts.address) return;
    }
    this.pins.add(row.id);
    if (row.is_active) await this.set(row.id, 'disable', 'lock');
    await this.set(row.id, 'enable', 'unlock');
    if (!await this.set(row.id, 'disable', 'lock-again')) this.next.push('The SYNTHETIC person may still be active: run this step again, or lock it on Platform > Staff');
    const after = (await this.staff()).staff.find((s) => s.id === row.id);
    this.note('left-locked', after && !after.is_active, after && after.is_active ? 'still active' : 'locked');
  }

  async adminLock() {
    const list = await this.staff();
    this.must('session', sessionProblems(list));
    const row = list.staff.find((s) => s.email === ADMIN);
    this.must('admin-ready', !row ? 'the E2E CIS administrator is not in the directory'
      : row.role !== 'admin' || row.is_owner ? 'the E2E CIS administrator is not a plain administrator'
        : !row.is_active && 'the E2E CIS administrator is locked already: the E2E owner enables it first');
    if (!this.opts.run) { this.dry('lock the E2E CIS administrator', 'try to unlock it (refused)'); return; }
    this.pins.add(row.id);
    this.next.push('Sign in as the E2E owner (cis-owner) and enable the E2E CIS administrator on Platform > Staff: only a platform owner can');
    await this.set(row.id, 'disable', 'lock-administrator');
    const r = await this.call('POST', `platform/staff/${row.id}/enable`);
    this.note('unlock-refused', r.status === 403 && /only a platform owner can enable/i.test(String(r.data.detail)), `${r.status}`);
    const after = (await this.staff()).staff.find((s) => s.id === row.id);
    this.note('administrator-stays-locked', after && !after.is_active, after && after.is_active ? 'active' : 'locked');
  }

  async runStep() {
    let verdict;
    try {
      await (this.opts.step === 'people' ? this.people() : this.adminLock());
      verdict = this.checks.some((c) => !c.ok) ? 'FAIL' : 'PASS';
    } catch (e) {
      this.error = E2E.redact(e.message || e);
      verdict = !(e instanceof Refused) ? 'ERROR' : this.writes.length ? 'FAIL' : 'REFUSED';
      this.log(`stopped: ${this.error}`);
    }
    for (const x of this.next) this.log(`next: ${x}`);
    return { code: EXIT[verdict], report: { tool: 'staff-add-lock-walk', issue: 'AA-1110', step: this.opts.step, run: this.opts.run,
      at: this.now().toISOString(), verdict, checks: this.checks, skipped: this.skipped, writes: this.writes, next: this.next,
      ...(this.error ? { error: this.error } : {}) } };
  }
}

/** One signed-in page; the browser refuses every write the allow-list does not hold. */
async function browserApi(opts, pins) {
  const { chromium } = require('@playwright/test');
  const { launch } = require('./lib/launch.cjs');
  const signin = require('./lib/signin.cjs');
  const { file } = await signin.ensureState(IDENTITY);
  const browser = await launch(chromium, { headless: true });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'en-US', storageState: file });
    await ctx.route('**/*', (route) => {
      const req = route.request();
      const u = new URL(req.url());
      if (['GET', 'HEAD', 'OPTIONS'].includes(req.method())) return route.continue();
      if (u.origin === signin.CIS && u.pathname === '/api/auth/refresh') return route.continue();
      if (u.origin === signin.CIS && u.pathname.startsWith(BASE)) {
        try {
          const text = req.postData();
          assertWrite({ ...opts, method: req.method(), path: `${u.pathname.slice(BASE.length)}${u.search}`, body: text ? JSON.parse(text) : undefined, pins });
          return route.continue();
        } catch { /* refused below */ }
      }
      return route.abort('blockedbyclient');
    });
    const page = await ctx.newPage();
    await page.goto(`${signin.CIS}/admin/today`, { waitUntil: 'domcontentloaded' });
    const api = (method, p, body) => page.evaluate(async ({ url, method, body }) => {
      const res = await fetch(url, { method, credentials: 'same-origin', body: body === undefined ? undefined : JSON.stringify(body),
        headers: { Accept: 'application/json', ...(body === undefined ? {} : { 'Content-Type': 'application/json' }) } });
      const text = await res.text();
      let data = null;
      try { data = JSON.parse(text); } catch { /* not JSON */ }
      return { status: res.status, data };
    }, { url: `${BASE}${p}`, method, body });
    return { api, close: () => browser.close().catch(() => {}) };
  } catch (e) {
    await browser.close().catch(() => {});
    throw e;
  }
}

async function main(argv = process.argv.slice(2)) {
  const opts = parseArgs(argv);
  const pins = new Set();
  const { api, close } = await browserApi(opts, pins);
  let result;
  try {
    result = await new Walk(opts, { api, pins }).runStep();
  } finally {
    await close();
  }
  const { report, code } = result;
  const file = path.resolve(opts.out || path.join(WORK, `${report.at.replace(/[:.]/g, '-')}-${opts.step}.json`));
  fs.mkdirSync(path.dirname(file), { recursive: true, mode: 0o700 });
  fs.writeFileSync(file, `${JSON.stringify(report, null, 2)}\n`);
  console.log(`${report.verdict} ${report.issue} ${report.step}${report.run ? '' : ' (dry run)'}: ${report.checks.filter((c) => c.ok).length}/${report.checks.length} checks passed`);
  console.log(`evidence: ${path.relative(process.cwd(), file)}`);
  return code;
}

if (require.main === module) {
  main().then((rc) => { process.exitCode = rc; }).catch((e) => {
    console.error(/\nusage: /.test(e.message || '') ? e.message : E2E.redact(e.message || e));
    process.exitCode = EXIT.ERROR;
  });
}

module.exports = { Walk, parseArgs, assertWrite, sessionProblems, addBody, IDENTITY, ME, ADMIN, DEFAULT_ADDRESS, EXIT };
