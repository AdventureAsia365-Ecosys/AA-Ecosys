// The B2B booking pipeline, end to end on Dev, by one agent alone (AA-1355; Jira PR-33 pipeline steps 1-7; root
// docs/ops/runbooks/pilot-rehearsal.md "B2B pipeline rehearsal"). Synthetic data only, $0 (no LLM, no paid API).
//
//   node tools/uat/b2b-e2e.cjs --check   --contract-tour <id> --hand-tour <id>   sign-ins, guards and tour checks; no write
//   node tools/uat/b2b-e2e.cjs --run     --contract-tour <id> --hand-tour <id>   the whole pipeline, then the cleanup
//   node tools/uat/b2b-e2e.cjs --cleanup                                          clean every run still owing a cleanup
//   (tours: --tour <contract> --tour <hand>, env UAT_B2B_CONTRACT_TOUR / UAT_B2B_HAND_TOUR or
//   tools/uat/work/b2b-e2e/handoff.json)
//   Tour scope (AA-1467, every mode but --cleanup): each tour is a SYNTHETIC plan (the supplier guard) or a plan of the
//   pilot rehearsal set (AA-1471, the E2E administrator's read of /booking/rehearsal-set) that nothing blocks; an
//   unreadable set or a blocked plan of it refuses the run (exit 5). The preflight also checks the mail rule's first half
//   (every DMC of the run SYNTHETIC, every address it has on the E2E mail domain) and walks every JSON leaf the agency
//   read so far for the DMCs' names (as written and without the SYNTHETIC mark).
//   --set-synthetic-dmc-email (or env AA1411_DMC_EMAIL=1) with --run or --check: after the supplier guard, the E2E
//   administrator gives each of the two synthetic DMCs an e2e-mail address (dmc-sup<n>@e2e-mail.lumiguides.it.com) so
//   Booking mails their requests with the DMC link (AA-1411); the only write a preflight makes, refused by the guard
//   unless the supplier reads SYNTHETIC and the body is exactly { contact_email: <e2e-mail address> }
//   --crm-trip <uuid> --lead-email <address on .invalid> (with --run only; AA-1443, GL-28): step 1 makes no client; it
//   takes over the CRM trip a TripPlanner lead made (UAT REH-06), after the exact-address search proves that its one
//   traveller has this invented address. So one invented person runs from the planner to a confirmed Booking case.
//   --keep-case (with --run only; AA-1416): the run stops after step 9 (the booking confirmed, the deposit recorded,
//   Booking's invoice issued), skips steps 10 to 14 and its own cleanup, and hands the confirmed case over (report.json
//   kept_case and work/b2b-e2e/kept-case.json: the trip case id and code, the CRM trip id, the two DMC lines; ids
//   only). The run stays owed in the state, so the next --cleanup (or --run) cleans it, also after a walk cancelled it.
//
// On the synthetic agency "E2E Pilot Rehearsal Travel" (pilot-rehearsal-01; the pilot guard pins the owner's session
// to it) and synthetic suppliers only (Booking's SYNTHETIC mark), the run makes and checks, in order:
//   1  an agency lead and its trip (POST /bff/trips: an invented client on .invalid with an Ofcom drama phone number,
//      contact consent recorded);
//   2  a day-by-day proposal with two AA tours: a contract-priced one (its parts priced from supplier rates) and one
//      priced by hand with an operating DMC, published and sent (the client link is kept in a 600 file, never printed);
//   3  the hold (the client page's "Check availability", POST /crm/public/v1/proposal/hold: the B2B hold AA places for
//      the agency's proposal);
//   4  Booking's supplier requests: exactly one per DMC, every supplier synthetic, both tours asked, and no traveller
//      name, address or phone anywhere in a request or its items (the e-mail is built from the same fields);
//   5  the E2E staff writer records "confirmed" for the hand-priced tour's DMC and "confirmed at a new net" (+20 %) for
//      the contract tour's (POST /api/booking/b2b-desk/supplier-requests/<SR>/answer); the last answer makes a final
//      quote;
//   6  the CRM: AA's final price applied (provisional -> final, direction higher, the change = the contract line x 20 %:
//      same margin), the owner's bell, and the price update notice where the bell leads (the trip page's Quote tab, builder row)
//      and on the builder page of the version (screenshots); no free-cancel check (that guard is being removed, tech
//      lead decision of 05/12/2026);
//   7  no supplier name, id, code, request code, supplier reference, supplier net or Booking-internal field in ANY
//      agency-facing JSON the run received (every /bff/ and client-host answer, walked leaf by leaf) or on the
//      agency's and the client's pages;
//   8  the client accepts (UI, typing the lead's name), the agency raises, issues and records the deposit; the trip is
//      booked and crm_booking_sync confirms the hold (AA lines confirmed, the agency's AA bookings list says
//      confirmed); then the traveller filter again: no name, address or phone in any supplier request (every status)
//      or its items, the supplier gate's holds, or Booking's confirmation and vouchers of the booking;
//   9  Booking issued the per-booking deposit invoice today, with terms from the DMC contract or the AA default
//      (finance read; screenshot of the invoice and of the B2B desk's supplier requests, filter "All", the request
//      code in the tab's search box, with the answered request on it). A late run (--days-ahead 14 to 29, AA-1361):
//      ONE per-booking full invoice instead, no deposit or balance invoice next to it, due before the departure; the
//      hand-priced tour needs a published price on its day first: node tools/uat/b2b-fixture.cjs --price-window
//      (a late run's cleanup cancels inside the cancellation fee window: the synthetic agency's monthly settlement
//      draft may then carry the fee line, a draft finance never issues for a synthetic agency);
//  10  the supplier payout gate (AA-1362), on the run's own trip case: the E2E administrator (root ADR 0006a A10h)
//      generates the case's supplier bookings (one for the contract tour's DMC package, one for the hand-priced tour's
//      operating DMC, AA-Booking S307), the E2E staff writer requests and confirms one of the contract tour's DMC, the E2E pricing maker enters that synthetic supplier's bill (A10e-6), the E2E pricing checker approves it,
//      and the administrator tries to pay it while the agency has not paid AA: the bill's gate must say "blocked:
//      agency balance unpaid" and the payout attempt must be refused 409 with that reason (its paid-on day is one
//      Booking refuses after the gate, so even a wrong gate records nothing; screenshot of the bill's gate);
//  11  pre-trip reconfirm (AA-1363 T-7; AA-1467): the other DMC's booking requested and confirmed by the E2E staff
//      writer, then the E2E administrator records each DMC's reconfirmation; the case's readiness lists no blocker (a
//      reconfirmation before the window, start - supplier_reconfirm_days, is recorded and counts from then);
//  12  the voucher release (booking.b2b.v1 1.22): the agency paid AA a deposit only, so the staff preview says waiting
//      for the payment (and the date while it is early), never for the suppliers, and the download is refused 409;
//  13  the completion gates: the case is live and ready, every DMC booking reconfirmed, the CRM trip booked on the
//      plan's dates: only the travel dates are left before on_trip and completed (a rehearsal books months ahead,
//      so the moves themselves are not made);
//  14  the agency cancels for its client (AA-1416): the CRM cancel, Booking asks every DMC to cancel, the E2E
//      administrator records each DMC's confirmation with its contract fee; the agency is charged at least the DMC
//      fees, nothing is waived on AA's side and AA's net is 0 or more (AA absorbs nothing);
//      then the mail rule's live half: every supplier request and DMC cancel mail of the run went to the staff inbox
//      or to a SYNTHETIC supplier on E2E addresses only, and the final walks (step 7 and the DMC names) over every
//      agency-facing answer of the run;
//   C  the cleanup: the booked trip is cancelled (charge waived, nothing refunded twice) and its unpaid invoice voided;
//      a trip that never booked is marked Lost; any open supplier request is withdrawn; step 10's bill is cancelled
//      (a payout a wrong gate let through is voided first) and its confirmed supplier booking cancelled (the trip
//      cancel cancels the pending ones). A run that stopped half way is
//      cleaned the same way. Each step is best effort (one refused call does not skip the others) and each cleanup
//      counts its writes from zero. A run with leftovers stays owed in the state (`unclean`, with what is left) and
//      the next --run first retries it (safe to re-run); each run starts from a fresh state.
// Output: work/b2b-e2e/<UTC stamp>/report.json (one check per step, ids and amounts only) and its screenshots; the
// console prints the same checks. Exit 0 PASS | 2 FAIL | 5 REFUSED (a guard stopped it before any write) | 3 egress
// not VN | 4 RAM low | 1 usage / runner error.
// Before: bash tools/uat/setup.sh once; VPN off (the CloudFront WAF and the E2E allow-list refuse VPN IPs); an acc2
// AWS session (lib/aws-profile.cjs; the staff sign-in codes are read from the E2E mailbox). The supplier answer needs
// the E2E staff permission for synthetic suppliers (AA-Booking, root ADR 0006a A10e); --staff picks the writer
// (default booking-staff). Step 10 also signs in the E2E pricing maker and checker (A10e-6) and the E2E administrator
// (A10h), each with an e-mail code.
'use strict';
const { execFileSync } = require('child_process');
const { launch } = require('./lib/launch.cjs');
const fs = require('fs');
const path = require('path');
const L = require('./lib/b2b-e2e.cjs');

const HERE = __dirname;
const WORK = path.join(HERE, 'work', 'b2b-e2e');
// UAT_B2B_STATE_FILE: the unit tests' scratch state (never set on a real run).
const STATE = process.env.UAT_B2B_STATE_FILE || path.join(WORK, 'state.json');
const SECRETS = path.join(WORK, '.secrets.json');
const HANDOFF = path.join(WORK, 'handoff.json');
// --keep-case (AA-1416): the kept case for the walk (UAT_B2B_KEPT_FILE: the unit tests' scratch file).
const KEPT = process.env.UAT_B2B_KEPT_FILE || path.join(WORK, 'kept-case.json');
const BOOKING_API = (process.env.UAT_BOOKING_API || 'https://api-booking.lumiguides.it.com').replace(/\/+$/, '');
const DESKTOP = { width: 1440, height: 900 };
// How long the run waits for each asynchronous step (technical-constant: test timeouts, not product settings). The
// CRM's crm_booking_sync runs every minute and is nudged on most asks.
const WAIT = { requests: 120_000, final: 300_000, confirmed: 360_000, invoice: 300_000, cleanup: 360_000, holdEnd: 120_000,
  poll: 5_000 };

class Stop extends Error {
  constructor(message, { refused = false } = {}) {
    super(message);
    this.refused = refused;
  }
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function readJson(file) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch {
    return null;
  }
}

function ensureWork() {
  for (const dir of new Set([WORK, path.dirname(STATE)])) {
    fs.mkdirSync(dir, { recursive: true, mode: 0o700 });
    fs.chmodSync(dir, 0o700);
  }
}

/** Write the whole run state (ids, dates and amounts only; never a name, an address, a phone or a link). */
function writeState(state) {
  ensureWork();
  const s = { ...state, updated_at: new Date().toISOString() };
  fs.writeFileSync(STATE, JSON.stringify(s, null, 2));
  return s;
}

/** Merge `patch` into this run's state (a new run starts from L.startRunState, never from the earlier run's keys). */
function saveState(patch) {
  return writeState({ ...(readJson(STATE) || {}), ...patch });
}

function saveLink(link, proposalId) {
  ensureWork();
  fs.writeFileSync(SECRETS, JSON.stringify({ client_link: link, proposal_id: proposalId }), { mode: 0o600 });
  fs.chmodSync(SECRETS, 0o600);
}

function clientLink(proposalId) {
  const v = readJson(SECRETS) || {};
  return v.client_link && v.proposal_id === proposalId ? v.client_link : null;
}

function egress() {
  try {
    return execFileSync('curl', ['-s', '--max-time', '10', 'https://ipinfo.io/country'], { encoding: 'utf8' }).trim();
  } catch {
    return '';
  }
}

function availableMb() {
  const m = /MemAvailable:\s+(\d+) kB/.exec(fs.readFileSync('/proc/meminfo', 'utf8'));
  return m ? Math.floor(Number(m[1]) / 1024) : Infinity;
}

async function poll(fn, timeoutMs, what, every = WAIT.poll) {
  const until = Date.now() + timeoutMs;
  let last;
  for (;;) {
    last = await fn();
    if (last && last.done) return last.value;
    if (Date.now() > until) throw new Error(`${what}: not reached after ${Math.round(timeoutMs / 1000)} s (${last && last.why ? last.why : 'no answer'})`);
    await sleep(every);
  }
}

/** The error code of an app answer ({ detail: { error } }, { error }, or a string detail). */
function codeOf(data) {
  if (!data || typeof data !== 'object') return '';
  const d = data.detail;
  if (d && typeof d === 'object') return String(d.error || d.code || '');
  return String(data.error || (typeof d === 'string' ? d : '') || '');
}

/** The first value of `key` anywhere in a JSON answer (the 409 bodies nest their lists differently). */
function findKey(v, key) {
  if (Array.isArray(v)) {
    for (const x of v) {
      const f = findKey(x, key);
      if (f !== undefined) return f;
    }
  } else if (v && typeof v === 'object') {
    if (key in v) return v[key];
    for (const x of Object.values(v)) {
      const f = findKey(x, key);
      if (f !== undefined) return f;
    }
  }
  return undefined;
}

// ── the run ─────────────────────────────────────────────────────────────────────────────────────────────────────────

class Run {
  constructor(opts) {
    this.opts = opts;
    this.crm = require('./lib/crm-signin.cjs');
    this.checks = [];
    this.leftovers = [];
    this.blocked = [];
    this.counts = {};
    this.writes = []; // [{ phase, counts }]: each phase counts against the write caps from zero
    this.agencyPayloads = []; // every JSON answer of the agency host /bff/ and the client host public API
    this.pageTexts = []; // the text of the agency's and the client's screens the run opened
    this.screens = [];
    this.forbidden = { strings: [], amounts: [] };
    this.refs = [];
    this.pending = []; // the response captures still reading their body
    this.out = path.resolve(opts.out || path.join(WORK, new Date().toISOString().replace(/[:.]/g, '-')));
  }

  note(id, step, ok, detail, opts) {
    const c = L.check(id, step, ok, L.redact(detail), opts);
    this.checks.push(c);
    console.log(`${c.ok ? 'ok  ' : c.warn ? 'warn' : 'FAIL'} ${id} ${c.detail}`.trimEnd());
    return c.ok;
  }

  must(id, step, ok, detail) {
    if (!this.note(id, step, ok, detail)) throw new Stop(`${id}: ${L.redact(detail)}`);
  }

  /** Start a phase of writes: its own rules (L.rulesFor) and caps counted from zero. */
  setPhase(name, label = name) {
    this.activeRules = L.rulesFor(this.rules, name);
    this.counts = {};
    this.writes.push({ phase: label, counts: this.counts });
  }

  // ── browser ──
  async open() {
    const { chromium } = require('@playwright/test');
    if (availableMb() < 2000) {
      console.error(`RAM too low (${availableMb()} MB available)`);
      process.exit(4);
    }
    this.browser = await launch(chromium, { headless: true });
    this.rules = L.writeRules({ partner: this.crm.PARTNER, client: this.crm.CLIENT, booking: this.crm.BOOKING });
    // Session upkeep is not data: the shells' token refresh goes through (any number of times).
    const esc = (s) => s.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&');
    for (const host of [this.crm.PARTNER, this.crm.BOOKING]) {
      this.rules.push({ name: 'session', method: 'POST', re: new RegExp(`^${esc(host)}/(?:api/)?auth/refresh(?:[?#]|$)`), max: Infinity });
    }
    this.setPhase('preflight');
  }

  /**
   * The write guard's decision on one request of `ctx`. A proof rule (dmc_email) first reads the supplier of the path
   * through the context's own session (a read, never routed) and the request's JSON body; L.decideWrite judges both.
   */
  async decide(ctx, req) {
    const need = L.proofNeeded(this.activeRules, req.method(), req.url());
    let proof;
    if (need) {
      let body = null;
      try { body = JSON.parse(req.postData() || 'null'); } catch { /* not JSON: refused */ }
      let supplier = null;
      try {
        const res = await ctx.request.get(`${this.crm.BOOKING}/api/booking/suppliers/${encodeURIComponent(need.code)}`,
          { headers: { Accept: 'application/json' }, timeout: 30_000 });
        if (res.status() === 200) supplier = await res.json();
      } catch { /* unreadable: refused */ }
      proof = { body, supplier };
    }
    return L.decideWrite(this.activeRules, this.counts, req.method(), req.url(), proof);
  }

  async context(storageState) {
    const ctx = await this.browser.newContext({ viewport: DESKTOP, locale: 'en-US', ...(storageState ? { storageState } : {}) });
    await ctx.route('**/*', async (route) => {
      const req = route.request();
      const d = await this.decide(ctx, req);
      if (d.allow) return route.continue();
      if (!/web-?vitals|monitoring|_vercel|sentry/i.test(req.url())) this.blocked.push(`${req.method()} ${L.safeUrl(req.url())} (${d.reason})`);
      return route.abort('blockedbyclient');
    });
    const capture = async (res) => {
      const u = res.url();
      const agency = u.startsWith(`${this.crm.PARTNER}/bff/`) || u.startsWith(`${this.crm.CLIENT}/crm/public/v1/`);
      if (!agency || !/json/.test(res.headers()['content-type'] || '')) return;
      try {
        this.agencyPayloads.push({ url: L.safeUrl(u), body: await res.json() });
      } catch { /* a body already gone (redirect, aborted): nothing to walk */ }
    };
    ctx.on('response', (res) => { this.pending.push(capture(res)); });
    return ctx;
  }

  async signIn(who) {
    const { ensureState } = require('./lib/signin.cjs');
    return (await ensureState(who)).file;
  }

  async startOwner() {
    const pilotGuard = require('./lib/pilot-guard.cjs');
    const file = await this.signIn(L.DEFAULTS.owner);
    const v = await pilotGuard.checkState(file, pilotGuard.scopesFor({ id: 'b2b-e2e', identity: L.DEFAULTS.owner }, file));
    if (!v.ok) throw new Stop(`pilot guard: ${v.reason}`, { refused: true });
    this.ownerCtx = await this.context(file);
    this.owner = await this.ownerCtx.newPage();
    await this.owner.goto(`${this.crm.PARTNER}/pipeline`, { waitUntil: 'domcontentloaded' });
    const me = await this.bff('GET', 'me');
    if (me.tenant_id !== L.AGENCY.id) throw new Stop('pilot guard: the owner session is not on the synthetic rehearsal agency', { refused: true });
    if (me.member_role !== 'owner') throw new Stop(`the rehearsal identity is ${me.member_role}, not the owner`, { refused: true });
    this.me = me;
    this.note('guard-agency', 'pre', true, `${pilotGuard.describeVerdict(v)}; owner of ${L.AGENCY.slug}`);
  }

  async startStaff() {
    this.staffCtx = await this.context(await this.signIn(this.opts.staff));
    this.staff = await this.staffCtx.newPage();
    await this.staff.goto(`${this.crm.BOOKING}/`, { waitUntil: 'domcontentloaded' });
  }

  async startFinance() {
    this.financeCtx = await this.context(await this.signIn(this.opts.finance));
    this.finance = await this.financeCtx.newPage();
    await this.finance.goto(`${this.crm.BOOKING}/`, { waitUntil: 'domcontentloaded' });
  }

  /** A Booking admin page signed in as `who` (lib/signin.cjs identity), opened once per run. */
  async bookingPage(who) {
    this.bookingPages = this.bookingPages || {};
    if (!this.bookingPages[who]) {
      const ctx = await this.context(await this.signIn(who));
      const page = await ctx.newPage();
      await page.goto(`${this.crm.BOOKING}/`, { waitUntil: 'domcontentloaded' });
      this.bookingPages[who] = page;
    }
    return this.bookingPages[who];
  }

  async close() {
    await Promise.allSettled(this.pending || []);
    if (this.browser) await this.browser.close().catch(() => {});
  }

  // ── app calls ──
  async bffRaw(method, p, body) {
    return this.crm.bffCall(this.owner, method, p, body);
  }

  async bff(method, p, body, ok = (s) => s < 300) {
    const r = await this.bffRaw(method, p, body);
    if (!ok(r.status)) {
      throw new Error(`${method} /bff/${p.split('?')[0].replace(/[0-9a-f]{8}-[0-9a-f-]{27}/g, '<id>')} answered ${r.status} ${codeOf(r.data)}`.trim());
    }
    return r.data;
  }

  /** A staff call through the Booking admin's BFF (/api/booking/<p>) from a signed-in staff page. */
  async bk(page, method, p, body, extra = {}) {
    const r = await page.evaluate(async ({ method, p, body, extra }) => {
      const base = body === undefined ? { Accept: 'application/json' } : { Accept: 'application/json', 'Content-Type': 'application/json' };
      const res = await fetch(`/api/booking/${p}`, {
        method,
        headers: { ...base, ...extra },
        body: body === undefined ? undefined : JSON.stringify(body),
        credentials: 'same-origin',
      });
      const text = await res.text();
      let data = text;
      try { data = JSON.parse(text); } catch { /* not JSON */ }
      return { status: res.status, data };
    }, { method, p, body, extra });
    return r;
  }

  async bkOk(page, method, p, body, extra) {
    const r = await this.bk(page, method, p, body, extra);
    if (r.status >= 300) throw new Error(`${method} /api/booking/${p.split('?')[0]} answered ${r.status} ${codeOf(r.data)}`.trim());
    return r.data;
  }

  async view() {
    return this.bff('GET', `proposals/${this.s.proposal_id}/builder`);
  }

  async shot(page, name, locator) {
    fs.mkdirSync(this.out, { recursive: true });
    const file = path.join(this.out, `${name}.png`);
    if (locator) await locator.scrollIntoViewIfNeeded().catch(() => {});
    await page.screenshot({ path: file, fullPage: false });
    this.screens.push(path.relative(path.join(HERE, '..', '..'), file));
    return file;
  }

  async pageText(page, what) {
    const text = await page.evaluate(() => document.body.innerText).catch(() => '');
    this.pageTexts.push({ what, text });
    return text;
  }

  async health() {
    const out = {};
    for (const [app, url] of [['crm-api', `${this.crm.PARTNER}/crm/health`], ['booking-api', `${BOOKING_API}/booking/health`]]) {
      try {
        const res = await fetch(url, { signal: AbortSignal.timeout(15_000), headers: { Accept: 'application/json' } });
        out[app] = (await res.json()).git_sha || null;
      } catch {
        out[app] = null;
      }
    }
    return out;
  }

  // ── preflight: no write ──
  async preflight() {
    const o = this.opts;
    this.tours = {};
    const plans = {};
    for (const [kind, id] of [['contract', o.contractTour], ['hand', o.handTour]]) {
      let prod;
      try {
        prod = await this.bff('GET', `aa/products/${encodeURIComponent(id)}?currency=USD`);
      } catch (e) {
        throw new Stop(`${kind} tour ${id}: the agency cannot quote it (${L.redact(e.message)})`, { refused: true });
      }
      let t;
      try {
        t = L.checkProduct(`${kind} tour ${id}`, prod);
      } catch (e) {
        throw new Stop(e.message, { refused: true });
      }
      const plan = await this.bk(this.staff, 'GET', `catalog/trip-plans/${encodeURIComponent(id)}`);
      if (plan.status !== 200) throw new Stop(`supplier guard: Booking's trip plan of ${id} could not be read (${plan.status} ${codeOf(plan.data)})`, { refused: true });
      const comps = await this.bk(this.staff, 'GET', `catalog/trip-plans/${encodeURIComponent(id)}/components`);
      const services = kind === 'contract' ? await this.bk(this.staff, 'GET', `services?q=${encodeURIComponent(id)}&limit=25`) : null;
      const packages = services && services.status === 200 ? L.packagesOf(services.data, id) : [];
      const verdict = L.checkPlanSuppliers(kind, plan.data, comps.status === 200 ? comps.data : { items: [] }, packages);
      if (!verdict.ok) throw new Stop(`supplier guard: ${verdict.reason}`, { refused: true });
      this.tours[kind] = { id, ...t, supplier: verdict.supplier };
      plans[kind] = plan.data;
      this.note(`tour-${kind}`, 'pre', true, `${id}: FIT, ${t.days} day(s), suppliers synthetic${verdict.supplier ? ` (DMC ${verdict.supplier.code || '?'})` : ''}`);
    }
    const hand = this.tours.hand.supplier;
    const contract = this.tours.contract.supplier;
    if (hand && contract && hand.id === contract.id) throw new Stop('the two tours have the same DMC: pick tours with different DMCs', { refused: true });
    await this.tourScope(plans);
    if (o.dmcEmail) await this.setSyntheticDmcEmails();
    await this.dmcContacts();
    // the DMC-name walk over what the agency read so far (its product answers of both tours)
    await this.dmcNameWalk('no-dmc-name-pre', 'pre');
  }

  /**
   * AA-1467: the tours of a rehearsal are SYNTHETIC plans or plans of the pilot rehearsal set (AA-1471) that nothing
   * blocks; the set is the E2E administrator's read (staff.admin). An unreadable set refuses the run (fail closed).
   */
  async tourScope(plans) {
    const admin = await this.bookingPage(L.DEFAULTS.payer);
    const r = await this.bk(admin, 'GET', 'rehearsal-set');
    const set = r.status === 200 ? r.data : null;
    for (const kind of ['contract', 'hand']) {
      const { id } = this.tours[kind];
      const sc = L.tourScope(id, plans[kind], set);
      if (!sc.ok) throw new Stop(`tour scope: ${sc.reason}${set ? '' : ` (${r.status} ${codeOf(r.data)})`}`, { refused: true });
      this.tours[kind].scope = sc.scope;
      this.note(`tour-scope-${kind}`, 'pre', true, `${id}: ${sc.scope === 'rehearsal_set' ? 'in the pilot rehearsal set, nothing blocks it' : 'a SYNTHETIC plan (outside the rehearsal set)'}${sc.simulated ? ` (${sc.simulated})` : ''}`);
    }
  }

  /** The run's DMCs as Booking's supplier reads ({ id: read }), read once by the E2E administrator (null: unreadable). */
  async dmcReadsOf() {
    if (this.dmcReads) return this.dmcReads;
    const admin = await this.bookingPage(L.DEFAULTS.payer);
    const out = {};
    for (const kind of ['contract', 'hand']) {
      const sup = this.tours[kind].supplier;
      if (!sup || !sup.id || out[sup.id] !== undefined) continue;
      const r = sup.code ? await this.bk(admin, 'GET', `suppliers/${encodeURIComponent(sup.code)}`) : { status: 0 };
      out[sup.id] = r.status === 200 && r.data && typeof r.data === 'object' ? r.data : null;
    }
    this.dmcReads = out;
    return out;
  }

  /** AA-1467 (mail rule, preflight half): every DMC of the run is SYNTHETIC and has no address off the E2E mail domain. */
  async dmcContacts() {
    const reads = await this.dmcReadsOf();
    const unread = Object.values(reads).filter((x) => !x).length;
    const problems = [...L.dmcContactProblems(Object.values(reads)), ...(unread ? [`${unread} DMC(s) could not be read`] : [])];
    this.must('mail-recipients-pre', 'pre', !problems.length, problems.length ? problems.join('; ')
      : `${Object.keys(reads).length} DMC(s) SYNTHETIC, every address on the E2E mail domain or none: a mail can reach no real supplier`);
  }

  /**
   * AA-1467: every JSON leaf (and key) of every agency-facing answer so far, walked for the run's DMC names (each as
   * written and without the SYNTHETIC mark, any case).
   */
  async dmcNameWalk(id, step) {
    await Promise.allSettled(this.pending);
    const names = [...(this.dmcNames || []), ...['contract', 'hand'].map((k) => this.tours[k] && this.tours[k].supplier && this.tours[k].supplier.name)];
    const needles = L.dmcNameNeedles(names);
    const found = [];
    for (const p of this.agencyPayloads) for (const f of L.findDmcNames(p.body, needles)) found.push(`${p.url} ${f.path}`);
    this.note(id, step, !found.length, found.length
      ? `${found.length} DMC name(s) in agency-facing JSON: ${found.slice(0, 5).join('; ')}${found.length > 5 ? ` (+${found.length - 5})` : ''}`
      : `0 DMC names in ${this.agencyPayloads.length} agency-facing answer(s) (${needles.length} name form(s) walked over every leaf)`);
  }

  /**
   * --set-synthetic-dmc-email (AA-1411): each tour's synthetic DMC gets its e2e-mail address (L.dmcE2eEmail), set by
   * the E2E administrator (root ADR 0006a A10h) unless it already has it. Booking then mails the supplier requests
   * (to the staff notify inbox on Dev) and issues the DMC link; a DMC with no address gets no link (mail no_email).
   */
  async setSyntheticDmcEmails() {
    const page = await this.bookingPage(L.DEFAULTS.payer);
    for (const kind of ['contract', 'hand']) {
      const code = this.tours[kind].supplier && this.tours[kind].supplier.code;
      const mail = L.dmcE2eEmail(code);
      if (!mail) throw new Stop(`--set-synthetic-dmc-email: the ${kind} tour has no single DMC with a code`, { refused: true });
      const cur = await this.bk(page, 'GET', `suppliers/${encodeURIComponent(code)}`);
      if (cur.status !== 200) throw new Stop(`--set-synthetic-dmc-email: ${code} could not be read (${cur.status} ${codeOf(cur.data)})`, { refused: true });
      if (!L.isSynthetic(cur.data && cur.data.company_name)) throw new Stop(`--set-synthetic-dmc-email: ${code} is not a synthetic supplier`, { refused: true });
      if (String(cur.data.contact_email || '').toLowerCase() === mail) {
        this.note(`dmc-email-${kind}`, 'pre', true, `${code} already has its e2e-mail address`);
        continue;
      }
      const r = await this.bk(page, 'PATCH', `suppliers/${encodeURIComponent(code)}`, { contact_email: mail });
      this.must(`dmc-email-${kind}`, 'pre', r.status < 300, `${code}: e2e-mail address set (${r.status} ${codeOf(r.data)})`.trim());
    }
  }

  // ── the pipeline ──
  /** Step 1: a new invented client and its trip (a drama phone the CRM knows answers 409 duplicate_traveler: next one). */
  async newTrip(plan, prev) {
    const { run } = this;
    let seq = L.phoneSeed(prev.phone_seq, run);
    let person;
    let trip;
    for (let attempt = 1; ; attempt++, seq++) {
      person = L.traveller(run, seq);
      if (!L.inventedAddress(person.email) || !L.inventedPhone(person.phone)) throw new Stop('the lead is not invented', { refused: true });
      const r = await this.bffRaw('POST', 'trips', {
        contact_consent: true, client: { display_name: person.name, email: person.email, phone: person.phone },
        title: `E2E B2B pipeline ${run}`, start_date: plan.start, end_date: plan.end, adults: L.DEFAULTS.adults, party_type: 'couple',
      });
      if (r.status < 300) { trip = r.data; break; }
      const dup = r.status === 409 && JSON.stringify(r.data || '').includes('duplicate_traveler');
      if (!dup || attempt >= L.DEFAULTS.phoneTries) throw new Error(`POST /bff/trips answered ${r.status} ${codeOf(r.data)}`.trim());
    }
    this.person = person;
    this.s = saveState({ trip_id: trip.trip_id, traveler_id: trip.traveler_id, phone_seq: (seq + 1) % 1000 });
    return trip;
  }

  /**
   * Step 1 with --crm-trip: the trip a TripPlanner lead made. Read and proved first (L.plannerTripCheck: from the
   * planner, at Inquiry, one traveller, and that traveller has the invented address); then the owner takes it and sets
   * the run's dates. The client's name is typed as the CRM holds it.
   */
  async takePlannerTrip(plan) {
    const { crmTrip: id, leadEmail } = this.opts;
    const found = await this.bff('POST', 'travelers/search', { q: leadEmail });
    const v = L.plannerTripCheck(await this.bff('GET', `trips/${id}`),
      { memberId: this.me.member_id, foundIds: (found.items || []).map((x) => x.traveler_id) });
    if (!v.ok) throw new Stop(`--crm-trip: ${v.reason}`, { refused: true });
    this.person = { name: v.lead.display_name, email: leadEmail, phone: null };
    this.s = saveState({ trip_id: id, traveler_id: v.lead.traveler_id });
    await this.bff('POST', `trips/${id}/owner`, { member_id: this.me.member_id });
    await this.bff('PATCH', `trips/${id}`, { start_date: plan.start, end_date: plan.end });
    this.note('planner-lead', '1', true, `trip ${id.slice(0, 8)} came from the trip planner, ${v.adults} adult(s); its one traveller has the given invented address`);
    return { trip_id: id, traveler_id: v.lead.traveler_id };
  }

  async pipeline() {
    const o = this.opts;
    const prev = readJson(STATE) || {};
    const run = L.nextRun(prev.run);
    // A fresh state: nothing of the earlier run (its invoices, requests, answers) can be mistaken for this run's; the
    // runs still owing a cleanup are carried in `unclean`.
    this.s = writeState(L.startRunState(prev, { run, created_at: new Date().toISOString(), contract_tour: o.contractTour,
      hand_tour: o.handTour, booked: false }));
    this.run = run;
    const todayIct = L.dayIn(new Date());
    const plan = L.tripPlan(todayIct, o.daysAhead, this.tours.contract.days, this.tours.hand.days);

    // 1. the agency lead and its trip: a new invented client, or (--crm-trip) the one a TripPlanner lead made
    const trip = o.crmTrip ? await this.takePlannerTrip(plan) : await this.newTrip(plan, prev);
    const t = await this.bff('GET', `trips/${trip.trip_id}`);
    const party = t.party || [];
    this.must('lead-trip', '1', t.trip && t.trip.stage === 'inquiry' && t.trip.owner_member_id === this.me.member_id && party.length === 1,
      `trip ${trip.trip_id.slice(0, 8)} at ${t.trip && t.trip.stage}, owned by the owner, ${party.length} traveller(s), ${plan.days} day(s) from ${plan.start}`);
    for (const to of ['qualifying', 'proposal']) await this.move(to);
    this.must('stage-proposal', '1', (await this.bff('GET', `trips/${trip.trip_id}`)).trip.stage === 'proposal', 'trip at Proposal');

    // 2. the proposal: two AA tours, priced, published and sent
    const created = await this.bff('POST', `trips/${trip.trip_id}/builder`, { currency: 'USD' });
    this.s = saveState({ proposal_id: created.proposal_id });
    const options = {};
    for (const [kind, dayNo] of [['contract', plan.contractDay], ['hand', plan.handDay]]) {
      let v = await this.view();
      const day = v.days.find((d) => d.day_no === dayNo);
      if (!day) throw new Error(`the builder has no day ${dayNo}`);
      await this.bff('POST', `proposals/${v.proposal_id}/days/${day.proposal_day_id}/blocks`,
        { seq: v.edit_seq, title: kind === 'contract' ? 'Adventure Asia tour (contract rates)' : 'Adventure Asia tour (priced by hand)', type: 'activity' });
      v = await this.view();
      const block = v.days.find((d) => d.day_no === dayNo).blocks.find((b) => b.type === 'activity' && !b.options.length);
      const tour = this.tours[kind];
      try {
        await this.bff('POST', `proposals/${v.proposal_id}/blocks/${block.option_block_id}/aa-options`,
          { seq: v.edit_seq, tour_source_id: tour.id, component_id: tour.componentId, component_kind: 'trip_plan' });
      } catch (e) {
        // AA-1361 (S307): a late run's hand-priced tour had no published price on its day; the fixture tool adds one.
        throw new Error(L.quoteRefusedHint(e.message, kind, L.addDays(plan.start, dayNo - 1)));
      }
      v = await this.view();
      const opt = v.days.flatMap((d) => d.blocks).find((b) => b.option_block_id === block.option_block_id).options[0];
      this.must(`quote-${kind}`, '2', opt && opt.source === 'aa' && opt.net_amount !== null && opt.net_amount !== undefined,
        `${tour.id}: AA quoted ${opt ? `${opt.net_amount} ${v.currency} (${opt.availability})` : 'nothing'}`);
      const sell = (Math.ceil(Number(opt.net_amount) * (100 + L.DEFAULTS.sellMarkupPct) / 100)).toFixed(2);
      await this.bff('PATCH', `proposals/${v.proposal_id}/options/${opt.option_id}`, { seq: v.edit_seq, sell_amount: sell });
      v = await this.view();
      const b = v.days.flatMap((d) => d.blocks).find((x) => x.option_block_id === block.option_block_id);
      if (!b.default_option_id) await this.bff('PATCH', `proposals/${v.proposal_id}/blocks/${b.option_block_id}`, { seq: v.edit_seq, default_option_id: opt.option_id });
      options[kind] = { option_id: opt.option_id, net: opt.net_amount, sell };
    }
    this.s = saveState({ options });
    let v = await this.view();
    if (v.checks.blocking.includes('balance_due_on_required')) {
      await this.bff('PATCH', `proposals/${v.proposal_id}/builder`, { seq: v.edit_seq, balance_due_on: L.balanceDueOn(todayIct, plan.start) });
      v = await this.view();
    }
    this.must('publishable', '2', v.checks.publishable, v.checks.blocking.length ? `blocking: ${v.checks.blocking.join(', ')}` : 'nothing blocks Publish');
    await this.bff('POST', `proposals/${v.proposal_id}/publish`, { seq: v.edit_seq });
    const sent = await this.bff('POST', `proposals/${v.proposal_id}/send`);
    if (!/^\/c\/p\/[A-Za-z0-9_-]{30,}$/.test(String(sent.link_path || ''))) throw new Error('the send gave no client link');
    saveLink(`${this.crm.CLIENT}${sent.link_path}`, v.proposal_id);
    this.must('sent', '2', sent.status === 'sent', `version ${v.version} published and sent; client link kept (600 file)`);

    // 3. the hold
    this.clientCtx = await this.context(null);
    this.client = await this.clientCtx.newPage();
    await this.client.goto(clientLink(v.proposal_id), { waitUntil: 'domcontentloaded' });
    await this.client.waitForURL(`${this.crm.CLIENT}/c/p`, { timeout: 30_000 });
    await this.crm.paceClientWrite();
    const hold = await this.clientFetch('POST', 'proposal/hold');
    this.must('hold', '3', hold.status === 200 && ['held', 'not_needed'].includes(hold.data && hold.data.outcome),
      `hold answered ${hold.status} ${(hold.data && hold.data.outcome) || codeOf(hold.data)}`);

    // 4. the supplier requests
    const pid = v.proposal_id;
    const srs = await poll(async () => {
      const list = await this.bkOk(this.staff, 'GET', 'b2b-desk/supplier-requests?status=all&limit=500&include_test=true');
      const mine = L.requestsFor(list.items, pid);
      return mine.length ? { done: true, value: mine } : { why: 'no request yet' };
    }, WAIT.requests, 'supplier requests');
    const details = {};
    for (const r of srs) details[r.code] = await this.bkOk(this.staff, 'GET', `b2b-desk/supplier-requests/${encodeURIComponent(r.code)}`);
    this.s = saveState({ requests: srs.map((r) => r.code) });
    const rq = L.checkRequests(srs, details, { contractOptionId: options.contract.option_id, handOptionId: options.hand.option_id });
    this.note('requests-one-per-dmc', '4', !rq.problems.length,
      rq.problems.length ? rq.problems.join('; ') : `${srs.length} request(s), one per DMC, all synthetic, both tours asked`);
    const identity = [...L.findIdentity(srs, this.person), ...L.findIdentity(details, this.person)];
    this.note('requests-no-identity', '4', !identity.length,
      identity.length ? `traveller identity at ${identity.slice(0, 5).map((x) => x.path).join(', ')}` : 'no traveller name, address or phone in the requests or their items (before acceptance)');
    const mail = [...new Set(srs.map((r) => r.mail_status))].join(', ');
    this.note('requests-mail', '4', true, `mail ${mail}; the e-mail carries the request code, the due time and these item texts only`, { warn: true });
    if (rq.problems.length) throw new Stop('the supplier requests are not as expected: nothing is answered');
    this.handRequest = rq.hand.code;

    // 5. the staff answers: hand confirmed, contract at a new net (the last answer makes the final quote)
    const last = rq.contract[0];
    const raise = L.newNet(details[last.code].items);
    const answers = [];
    for (const r of [...srs.filter((x) => x.code !== last.code), last]) {
      const ref = `SYNTHETIC-E2E-${run}-${r.code}`; // Booking A10e-7: an E2E answer's supplier_ref must start with SYNTHETIC
      this.refs.push(ref);
      const body = r.code === last.code
        ? { outcome: 'confirmed_new_net', supplier_ref: ref, new_net_amount: raise.amount, new_net_currency: raise.currency }
        : { outcome: 'confirmed', supplier_ref: ref };
      const a = await this.bk(this.staff, 'POST', `b2b-desk/supplier-requests/${encodeURIComponent(r.code)}/answer`, body);
      if (a.status >= 300) {
        throw new Stop(`the staff answer of ${r.code} answered ${a.status} ${codeOf(a.data)} (is the E2E permission for synthetic suppliers deployed?)`);
      }
      answers.push({ code: r.code, outcome: body.outcome, status: a.data.status, final_quotes: a.data.final_quotes });
    }
    this.s = saveState({ answers });
    const fin = answers[answers.length - 1];
    this.must('answers', '5', answers.every((a) => a.status === a.outcome) && fin.final_quotes >= 1,
      `${answers.map((a) => `${a.code} ${a.status}`).join(', ')}; new net ${raise.before} -> ${raise.amount} ${raise.currency} (+${L.DEFAULTS.newNetPct} %); final quotes made: ${fin.final_quotes}`);
    const after = L.requestsFor((await this.bkOk(this.staff, 'GET', 'b2b-desk/supplier-requests?status=all&limit=500&include_test=true')).items, pid);
    this.forbidden = L.forbiddenFrom({ requests: after, details, suppliers: [this.tours.hand.supplier, this.tours.contract.supplier], refs: this.refs });

    // 6. the final price in the CRM, the notice and the bell
    const finalView = await poll(async () => {
      const fq = await this.bff('GET', `proposals/${pid}/aa-final-quote`);
      return fq.status === 'applied' && fq.b2b_total ? { done: true, value: fq } : { why: `status ${fq.status}` };
    }, WAIT.final, 'AA final price in the CRM');
    const fc = L.checkFinal(finalView, { contractLine: options.contract.net, handLine: options.hand.net });
    this.note('final-quote', '6', fc.ok, fc.ok
      ? `provisional ${finalView.b2b_provisional_total} -> final ${finalView.b2b_total} ${finalView.currency} (${finalView.direction}, change ${finalView.b2b_change}${fc.expected ? `, expected ${fc.expected}: same margin` : ''})`
      : fc.problems.join('; '));
    const bell = await poll(async () => {
      const b = await this.bff('GET', 'bell');
      const item = (b.items || []).find((i) => i.name === 'proposal.aa_final_quote' && i.trip_id === this.s.trip_id);
      return item ? { done: true, value: item } : { why: 'no bell line yet' };
    }, 120_000, 'the owner bell').catch(() => null);
    this.note('notice-bell', '6', !!bell, bell ? 'the owner\'s bell has "AA updated the price" for the trip' : 'no bell line for the final price');
    // Where the bell leads (the trip page on its Quote tab: the builder section's version row; AA-1329 five tabs, the
    // bell opens the tab of its event since S320), then the version's builder page.
    const onTrip = await this.notice(`${this.crm.PARTNER}/pipeline/${this.s.trip_id}?tab=quote`, 'proposal-builder');
    await this.shot(this.owner, '01-crm-price-update-notice', onTrip.shown ? onTrip.locator : null);
    await this.pageText(this.owner, 'crm trip (builder row)');
    const nt = L.noticeVerdict(onTrip.shown, onTrip.state, "the trip's builder row");
    this.note('notice-builder', '6', nt.ok, nt.detail);
    const onPage = await this.notice(`${this.crm.PARTNER}/pipeline/${this.s.trip_id}/proposal/${pid}`, 'builder-header');
    await this.shot(this.owner, '04-crm-builder-price-update-notice', onPage.shown ? onPage.locator : null);
    await this.pageText(this.owner, 'crm builder');
    const np = L.noticeVerdict(onPage.shown, onPage.state, 'the builder page');
    this.note('notice-builder-page', '6', np.ok, np.detail);

    // 7. no supplier data reached the agency so far
    await this.leakCheck('no-leak-quote', '7');

    // 8. the client accepts; the deposit; the hold confirmed
    await poll(async () => {
      const cur = await this.view();
      const aa = cur.days.flatMap((d) => d.blocks).flatMap((b) => b.options).filter((x) => x.source === 'aa');
      return aa.length === 2 && aa.every((x) => x.availability === 'instant') ? { done: true, value: aa } : { why: aa.map((x) => x.availability).join('/') };
    }, WAIT.final, 'AA confirmed both tours to the agency');
    this.note('aa-confirmed-options', '8', true, 'both AA items are bookable (every supplier confirmed)');
    await this.accept();
    const life = await this.bff('GET', `trips/${this.s.trip_id}/lifecycle`);
    const dep = (life.schedule || []).find((x) => x.kind === 'deposit' && x.proposal_id === pid);
    if (!dep) throw new Error('the accepted version has no deposit row');
    const inv = await this.bff('POST', `trips/${this.s.trip_id}/invoices`, { schedule_id: dep.schedule_id });
    this.s = saveState({ crm_invoice_id: inv.invoice_id });
    let cur = await this.bff('GET', `invoices/${inv.invoice_id}`);
    if (cur.status === 'draft') await this.bff('POST', `invoices/${inv.invoice_id}/issue`);
    cur = await this.bff('GET', `invoices/${inv.invoice_id}`);
    const amount = cur.balance_amount && Number(cur.balance_amount) > 0 ? cur.balance_amount : cur.total_amount;
    await this.bff('POST', `invoices/${inv.invoice_id}/payments`, { amount, method: 'bank_transfer', received_on: todayIct, reference: `TRF-${run}` });
    cur = await this.bff('GET', `invoices/${inv.invoice_id}`);
    const stage = (await this.bff('GET', `trips/${this.s.trip_id}`)).trip.stage;
    this.s = saveState({ booked: ['booked', 'pre_departure'].includes(stage) });
    this.must('deposit', '8', cur.status === 'paid' && this.s.booked, `deposit ${amount} ${cur.currency} recorded, invoice ${cur.status}, trip ${stage}`);
    const lines = await poll(async () => {
      const r = await this.bff('GET', `trips/${this.s.trip_id}/lines`);
      const aa = (r.lines || []).filter((l) => l.supplier_kind === 'aa' || l.aa);
      return aa.length && aa.every((l) => l.status === 'confirmed') ? { done: true, value: aa } : { why: aa.map((l) => `${l.status}/${(l.aa && l.aa.sub_status) || '-'}`).join(', ') || 'no AA line yet' };
    }, WAIT.confirmed, 'AA confirms the hold (crm_booking_sync)');
    const bookings = await this.bff('GET', 'aa-bookings');
    const row = (bookings.bookings || []).find((b) => b.trip_id === this.s.trip_id) || null;
    this.s = saveState({ booking_id: row ? row.booking_id : null });
    this.must('hold-confirmed', '8', row && row.status === 'confirmed',
      `${lines.length} AA line(s) confirmed; the agency's AA bookings list says ${row ? row.status : 'nothing'}`);
    await this.identityAfterConfirm(pid, row.booking_id);
    await this.owner.goto(`${this.crm.PARTNER}/pipeline/${this.s.trip_id}`, { waitUntil: 'domcontentloaded' });
    await this.owner.waitForLoadState('networkidle', { timeout: 15_000 }).catch(() => {});
    await this.pageText(this.owner, 'crm trip');

    // 9. Booking's per-booking deposit invoice
    const holdId = (lines.find((l) => l.aa && (l.aa.hold_id || l.aa.bk_hold_id)) || { aa: {} }).aa;
    // AA-1361 (S307): a run that starts inside the balance window (--days-ahead below 30) is a late booking: ONE full
    // invoice, never a deposit and a balance.
    const late = L.lateRun(o.daysAhead);
    const kind = late ? 'full' : 'deposit';
    const ids = [this.s.booking_id, holdId.hold_id, holdId.bk_hold_id];
    const picked = await poll(async () => {
      const page = await this.bkOk(this.finance, 'GET', `agency-invoices?kind=settlement&status=all&tenant_id=${L.AGENCY.id}&limit=200`);
      const found = L.pickBookingInvoice(page.items, ids, { late });
      return found.invoice ? { done: true, value: found } : { why: `no per-booking ${kind} invoice yet` };
    }, WAIT.invoice, `the ${kind} invoice`);
    const invoice = picked.invoice;
    this.s = saveState({ booking_invoice: invoice.number });
    const now = new Date();
    const problems = [...picked.problems, ...L.checkInvoice(invoice, [now.toISOString().slice(0, 10), L.dayIn(now)]),
      ...(late ? L.checkFullInvoice(invoice, plan.start) : [])];
    this.note(late ? 'full-invoice' : 'deposit-invoice', '9', !problems.length, problems.length ? problems.join('; ')
      : `${invoice.number} (${invoice.booking_role}${late ? `, the only per-booking invoice, departure ${plan.start}` : ''}) issued ${invoice.issued_on}, due ${invoice.due_date}, ${invoice.total} ${invoice.currency}, terms: ${invoice.terms_basis.source === 'aa_default' ? 'AA default' : 'DMC contract'}`);
    await this.finance.goto(`${this.crm.BOOKING}/agency-billing/invoices/${encodeURIComponent(invoice.number)}`, { waitUntil: 'domcontentloaded' });
    await this.finance.waitForLoadState('networkidle', { timeout: 15_000 }).catch(() => {});
    await this.shot(this.finance, '03-booking-deposit-invoice', this.finance.getByText(invoice.number).first());
    // The tab lists open requests unless told otherwise (?requests=open|overdue|answered|all); both are answered now.
    // test=1 = the desk's "Show test data" switch: synthetic requests are hidden without it (S306 run b2b20261206-3).
    // S307: the tab's search box (q) holds the request code, so the row is found among any number of test rows.
    await this.staff.goto(L.deskUrl(this.crm.BOOKING, last.code), { waitUntil: 'domcontentloaded' });
    await this.staff.waitForLoadState('networkidle', { timeout: 15_000 }).catch(() => {});
    const deskRow = this.staff.getByText(last.code).first();
    const deskShown = await deskRow.waitFor({ state: 'visible', timeout: 20_000 }).then(() => true).catch(() => false);
    await this.shot(this.staff, '02-booking-b2b-desk-supplier-requests', deskShown ? deskRow : null);
    this.note('desk-row', '9', deskShown, deskShown ? `the B2B desk (filter All, search ${last.code}) lists ${last.code}` : `${last.code} is not on the B2B desk under the filter All with its code searched`);

    // 10. the supplier payout gate (AA-1362): a stop inside it fails its check, the rest of the run goes on. A kept
    // case (AA-1416) stops before it: no supplier booking, bill or payout on the case the walk cancels.
    if (o.keepCase) {
      this.note('payout-gate', '10', true, 'skipped: --keep-case keeps the confirmed case for a walk', { warn: true });
    } else {
      try {
        await this.payoutGate();
      } catch (e) {
        this.note('payout-gate', '10', false, `stopped: ${L.redact(e.message || e)}`);
      }
    }

    // 11-14 (AA-1467): reconfirm, the voucher release, the completion gates, the agency's cancel with the DMC fees
    // passed on. Each stop fails its own check and the next step still runs; a kept case (AA-1416) stops before them.
    if (o.keepCase) {
      for (const [id, n] of [['reconfirm', '11'], ['voucher-release', '12'], ['completion-gates', '13'], ['agency-cancel', '14']]) {
        this.note(id, n, true, 'skipped: --keep-case keeps the confirmed case for a walk', { warn: true });
      }
    } else {
      const reconfirm = await this.tryStep('reconfirm', '11', () => this.reconfirmStep());
      await this.tryStep('voucher-release', '12', () => this.voucherStep(plan, todayIct));
      await this.tryStep('completion-gates', '13', () => this.completionStep(plan, reconfirm));
      await this.tryStep('agency-cancel', '14', () => this.agencyCancelStep());
    }
    await this.tryStep('mail-recipients', 'mail', () => this.mailProbe());

    // 7 (again): every agency-facing answer of the whole run
    await this.leakCheck('no-leak-run', '7');
    await this.dmcNameWalk('no-dmc-name-run', '7');
    if (o.keepCase) await this.keepCase(plan);
    this.finished = true;
  }

  /**
   * --keep-case (AA-1416): hand the confirmed case over to a walk. Reads (the staff's case read and the desk list) only;
   * the hand-off goes to the state (`kept_case`, so the run stays owed and --cleanup finds it), to the report and to
   * work/b2b-e2e/kept-case.json. An unreadable case read only warns: the ids the run already has still go out.
   */
  async keepCase(plan) {
    const ref = this.s.booking_id;
    let caseRead = null;
    if (ref) {
      const r = await this.bk(this.staff, 'GET', `trip-cases/${encodeURIComponent(ref)}/supplier-bookings`);
      if (r.status === 200 && r.data && typeof r.data === 'object') caseRead = r.data;
      else this.note('kept-case-read', 'keep', false, `the trip case read answered ${r.status} ${codeOf(r.data)}`.trim(), { warn: true });
    }
    const list = await this.bkOk(this.staff, 'GET', 'b2b-desk/supplier-requests?status=all&limit=500&include_test=true');
    const kept = L.keptCase({ run: this.run, state: this.s, plan, daysAhead: this.opts.daysAhead, caseRead,
      requests: list.items, tours: this.tours, handCode: this.handRequest });
    this.s = saveState({ kept_case: kept });
    ensureWork();
    fs.mkdirSync(path.dirname(KEPT), { recursive: true, mode: 0o700 });
    fs.writeFileSync(KEPT, `${JSON.stringify(kept, null, 2)}\n`, { mode: 0o600 });
    this.kept = kept;
    for (const line of L.keptCaseLines(kept)) console.log(line);
    this.must('kept-case', 'keep', !!kept.trip_case_id && kept.dmc_lines.length >= 2,
      `${kept.trip_case_code || kept.trip_case_id || 'no trip case'} kept with ${kept.dmc_lines.length} DMC line(s); hand-off ${path.relative(process.cwd(), KEPT)}`);
  }

  /**
   * The price update notice (test id builder-aa-final) inside `scope` on `url`: { shown, state, locator }. Its
   * data-state starts at "applied" and turns into the direction once its live read of the final quote answered.
   */
  async notice(url, scope) {
    await this.owner.goto(url, { waitUntil: 'domcontentloaded' });
    const locator = this.owner.getByTestId(scope).getByTestId('builder-aa-final').first();
    const shown = await locator.waitFor({ state: 'visible', timeout: 30_000 }).then(() => true).catch(() => false);
    if (!shown) return { shown, state: null, locator };
    const state = await poll(async () => {
      const st = await locator.getAttribute('data-state');
      return st && st !== 'applied' ? { done: true, value: st } : { why: `data-state ${st}` };
    }, 15_000, 'the notice reads the final quote', 1_000).catch(() => locator.getAttribute('data-state'));
    return { shown, state, locator };
  }

  /**
   * Step 10 (AA-1362): the supplier payout gate on the run's own synthetic case. Each write is that identity's own
   * (Booking checks the synthetic records of the E2E writers; the run's caps allow one of each) and each id lands in
   * the state at once, so the cleanup finds it even when the step stops half way.
   */
  async payoutGate() {
    const caseRef = this.s.booking_id;
    if (!caseRef) throw new Error('no AA booking (trip case) to bill');
    const today = L.dayIn(new Date());
    const owner = await this.bookingPage(L.DEFAULTS.payer);
    const caseRead = encodeURIComponent(caseRef);
    const before = await this.bkOk(owner, 'GET', `trip-cases/${caseRead}/supplier-bookings`);
    if (!before.trip_case || before.trip_case.channel !== 'b2b' || before.trip_case.id !== caseRef) {
      throw new Error('the trip case read is not the run\'s B2B booking');
    }
    const generated = await this.bkOk(owner, 'POST', `trip-cases/${caseRead}/supplier-bookings/generate`);
    const ids = (generated.items || []).filter((b) => L.LIVE_SUPPLIER_BOOKING.includes(b.status)).map((b) => b.id);
    this.s = saveState({ payout: { case: caseRef, bookings: ids } });
    const pick = L.pickBillable(generated.items, [this.tours.contract.supplier && this.tours.contract.supplier.id,
      this.tours.hand.supplier && this.tours.hand.supplier.id]);
    if (!pick) throw new Error(`no supplier booking of the run's DMCs after Generate (${L.whyNoBillable(generated)})`);
    let sb = pick.booking;
    this.s = saveState({ payout: { ...this.s.payout, booking_id: sb.id } });
    const ref = `SYNTHETIC-E2E-${this.run}-${sb.code}`;
    this.refs.push(ref);
    this.forbidden.strings.push(ref);
    if (sb.status === 'pending') sb = await this.bkOk(this.staff, 'POST', `supplier-bookings/${sb.id}/request`);
    if (sb.status === 'requested') sb = await this.bkOk(this.staff, 'POST', `supplier-bookings/${sb.id}/confirm`, { confirmation_ref: ref });
    this.note('payout-booking', '10', sb.status === 'confirmed',
      `Generate made ${generated.created} supplier booking(s); ${sb.code} of the ${pick.supplierId === (this.tours.contract.supplier || {}).id ? 'contract' : 'hand-priced'} tour's DMC is ${sb.status}`);
    if (sb.status !== 'confirmed') throw new Error(`${sb.code} is ${sb.status}, not confirmed`);

    const maker = await this.bookingPage(L.DEFAULTS.billMaker);
    const billable = await this.bkOk(maker, 'GET', `supplier-bills/billable?supplier_id=${encodeURIComponent(pick.supplierId)}&case=${caseRead}`);
    const line = (billable.items || []).find((x) => x.id === sb.id) || { id: sb.id, net_amount: null, net_currency: null };
    const body = L.billBody({ run: this.run, supplierId: pick.supplierId, caseRef, line, today });
    this.forbidden.strings.push(body.bill_number);
    const bill = await this.bkOk(maker, 'POST', 'supplier-bills', body, { 'Idempotency-Key': `b2b-e2e-${this.run}-bill` });
    this.s = saveState({ payout: { ...this.s.payout, bill: bill.code } });
    const checker = await this.bookingPage(L.DEFAULTS.billChecker);
    const approved = await this.bkOk(checker, 'POST', `supplier-bills/${encodeURIComponent(bill.code)}/approve`);
    this.note('payout-bill', '10', approved.status === 'approved',
      `${bill.code} (${body.amount} ${body.currency}, full) entered by the E2E pricing maker, ${approved.status} by the E2E pricing checker`);
    if (approved.status !== 'approved') throw new Error(`${bill.code} is ${approved.status}, not approved`);

    const detail = await this.bkOk(owner, 'GET', `supplier-bills/${encodeURIComponent(bill.code)}`);
    const probe = await this.bk(owner, 'POST', `supplier-bills/${encodeURIComponent(bill.code)}/payouts`,
      L.payoutProbe({ amount: body.amount, today }), { 'Idempotency-Key': `b2b-e2e-${this.run}-payout` });
    if (probe.status < 300) this.s = saveState({ payout: { ...this.s.payout, payout_recorded: true } });
    const verdict = L.checkPayoutGate(detail, { status: probe.status, code: codeOf(probe.data) });
    const gate = detail.payout_gate || {};
    this.note('payout-gate', '10', verdict.ok, verdict.ok
      ? `${bill.code}: gate blocked (${gate.reason}, needs the agency's ${gate.need}); the payout attempt was refused 409 ${codeOf(probe.data)}`
      : verdict.problems.join('; '));
    await owner.goto(`${this.crm.BOOKING}/billing?bill=${encodeURIComponent(bill.code)}`, { waitUntil: 'domcontentloaded' });
    const shownGate = owner.getByTestId('payout-gate').first();
    const seen = await shownGate.waitFor({ state: 'visible', timeout: 20_000 }).then(() => true).catch(() => false);
    await this.shot(owner, '05-booking-payout-gate', seen ? shownGate : null);
    if (!seen) this.note('payout-gate-screen', '10', false, `the bill drawer of ${bill.code} showed no payout gate`, { warn: true });
  }

  /** One of steps 11-14 (AA-1467): its answer, or null after a stop (the stop fails the step's check). */
  async tryStep(id, step, fn) {
    try {
      return await fn();
    } catch (e) {
      this.note(id, step, false, `stopped: ${L.redact(e.message || e)}`);
      return null;
    }
  }

  /**
   * Step 11, pre-trip reconfirm (AA-1363 T-7 gate): each DMC's booking of the run's case is confirmed (the E2E staff
   * writer requests and confirms the one step 10 left, a synthetic supplier's only) and the E2E administrator records
   * that the DMC reconfirmed it; then the case's readiness. Each booking id lands in the state first (the cleanup).
   */
  async reconfirmStep() {
    const caseRef = this.s.booking_id;
    if (!caseRef) throw new Error('no AA booking (trip case) to reconfirm');
    const admin = await this.bookingPage(L.DEFAULTS.payer);
    const ref = encodeURIComponent(caseRef);
    const read = await this.bkOk(admin, 'GET', `trip-cases/${ref}/supplier-bookings`);
    const dmcIds = ['contract', 'hand'].map((k) => this.tours[k].supplier && this.tours[k].supplier.id).filter(Boolean);
    const mine = L.runDmcBookings(read.items, dmcIds);
    const p0 = this.s.payout || {};
    const more = [...new Set([...(p0.more_bookings || []), ...mine.map((x) => x.booking.id)])].filter((id) => id !== p0.booking_id);
    this.s = saveState({ payout: { ...p0, case: p0.case || caseRef, more_bookings: more } });
    const done = [];
    for (const { booking } of mine) {
      let sb = booking;
      if (sb.status === 'pending') sb = await this.bkOk(this.staff, 'POST', `supplier-bookings/${sb.id}/request`);
      if (sb.status === 'requested') {
        const confirmation = `SYNTHETIC-E2E-${this.run}-${sb.code}`;
        this.refs.push(confirmation);
        this.forbidden.strings.push(confirmation);
        sb = await this.bkOk(this.staff, 'POST', `supplier-bookings/${sb.id}/confirm`, { confirmation_ref: confirmation });
      }
      if (sb.status === 'confirmed') sb = await this.bkOk(admin, 'POST', `supplier-bookings/${sb.id}/reconfirm`);
      done.push(sb);
    }
    const readiness = await this.bkOk(admin, 'GET', `trip-cases/${ref}/readiness`);
    const v = L.checkReconfirm(readiness, done, dmcIds.length);
    this.note('reconfirm', '11', v.ok, v.ok
      ? `${done.map((b) => b.code).join(', ')} confirmed and reconfirmed (E2E administrator); case ${readiness.trip_case && readiness.trip_case.code} ready; ${v.window}`
      : v.problems.join('; '));
    return v;
  }

  /**
   * Step 12, the voucher release (booking.b2b.v1 1.22): the staff preview's release state is what this run calls for
   * (L.checkVoucherRelease: waiting for the full payment, and for the date while it is early), the download is refused
   * while it waits, and the agency's vouchers read joins the walks.
   */
  async voucherStep(plan, today) {
    const ref = encodeURIComponent(this.s.booking_id || '');
    if (!this.s.booking_id) throw new Error('no AA booking (trip case) for vouchers');
    const admin = await this.bookingPage(L.DEFAULTS.payer);
    const doc = await this.bkOk(admin, 'GET', `b2b-desk/bookings/${ref}/vouchers?format=json&preview=true`);
    const download = await this.bk(admin, 'GET', `b2b-desk/bookings/${ref}/vouchers?format=json`);
    const agency = await this.bffRaw('GET', `trips/${this.s.trip_id}/vouchers`);
    const v = L.checkVoucherRelease(doc, { today, firstService: plan.start });
    const problems = [...v.problems];
    if (v.release && v.release.status === 'waiting' && download.status !== 409) problems.push(`the voucher download answered ${download.status}, not 409, while the release waits`);
    const rel = v.release || {};
    this.note('voucher-release', '12', !problems.length, problems.length ? problems.join('; ')
      : `vouchers ${rel.status} for ${rel.waiting_for.join(' + ')} (from ${rel.from_date}, ${rel.days_before} day(s) before the first service); the download is refused ${download.status} ${codeOf(download.data)}; the agency's vouchers read ${agency.status}`);
    return v;
  }

  /** Step 13, the completion gates (L.checkCompletionGates): nothing but the travel dates is left before "completed". */
  async completionStep(plan, reconfirm) {
    if (!this.s.booking_id) throw new Error('no AA booking (trip case)');
    const admin = await this.bookingPage(L.DEFAULTS.payer);
    const readiness = await this.bkOk(admin, 'GET', `trip-cases/${encodeURIComponent(this.s.booking_id)}/readiness`);
    const trip = (await this.bff('GET', `trips/${this.s.trip_id}`)).trip;
    const v = L.checkCompletionGates({ readiness, trip, plan, reconfirm });
    this.note('completion-gates', '13', v.ok, v.ok
      ? `only the dates are left: on_trip ${v.gates.on_trip}, completed ${v.gates.completed} (Booking's case lifecycle and the CRM date rule); reconfirmations count from ${v.gates.reconfirm_from}`
      : v.problems.join('; '));
    return v;
  }

  /**
   * Step 14, the agency cancels for its client (AA-1416): the agency owner cancels the booked trip (its own charge to
   * its client waived: that is the agency's business), Booking cancels the booking and asks every DMC to cancel; the
   * E2E administrator records each DMC's confirmation with its contract fee; then Booking's cancellation must charge
   * the agency at least the DMC fees with AA's net 0 or more (L.checkAgencyCancel). The cleanup finds the trip
   * cancelled.
   */
  async agencyCancelStep() {
    const s = this.s;
    if (!s.trip_id || !s.booking_id) throw new Error('no booked trip to cancel');
    this.s = saveState({ agency_cancelled_at: new Date().toISOString() });
    const body = await this.tripCancelBody(s, 'client_request', 'Synthetic B2B pipeline rehearsal: the agency cancels for its client');
    const stage = await this.cancelTrip(s.trip_id, body);
    if (stage !== 'cancelled') throw new Error(`the trip is ${stage}, not cancelled`);
    const admin = await this.bookingPage(L.DEFAULTS.payer);
    const ref = encodeURIComponent(s.booking_id);
    let read = await poll(async () => {
      const r = await this.bk(admin, 'GET', `b2b-desk/bookings/${ref}/cancellation`);
      const ok = r.status === 200 && r.data && r.data.cancellation && (r.data.supplier_cancels || []).length;
      return ok ? { done: true, value: r.data } : { why: `${r.status} ${codeOf(r.data)}`.trim() };
    }, WAIT.cleanup, 'Booking records the agency\'s cancel and asks the DMCs');
    const currency = read.aa_side && read.aa_side.fee ? read.aa_side.fee.currency : null;
    for (const row of (read.supplier_cancels || []).filter((x) => x && x.status !== 'confirmed')) {
      if (!L.isSynthetic(row.supplier)) throw new Error('a supplier asked to cancel is not SYNTHETIC: nothing recorded for it');
      await this.bkOk(admin, 'POST', `b2b-desk/bookings/${ref}/supplier-cancels/${encodeURIComponent(row.id)}/confirm`, L.cancelConfirmBody(row, currency));
    }
    read = await this.bkOk(admin, 'GET', `b2b-desk/bookings/${ref}/cancellation`);
    this.cancelRead = read;
    this.dmcNames = [...new Set([...(this.dmcNames || []), ...(read.supplier_cancels || []).map((x) => x && x.supplier).filter(Boolean)])];
    for (const n of this.dmcNames) this.forbidden.strings.push(n);
    await this.bffRaw('GET', `trips/${s.trip_id}/lines`); // the agency's cancelled lines join the walks
    const dmcNames = ['contract', 'hand'].map((k) => this.tours[k].supplier && this.tours[k].supplier.name).filter(Boolean);
    const v = L.checkAgencyCancel(read, { dmcNames });
    this.note('agency-cancel', '14', v.ok, v.ok ? `trip cancelled by the agency owner; ${v.summary}` : `${v.problems.join('; ')} (${v.summary})`);
    return v;
  }

  /**
   * AA-1467 (mail rule, live half): each supplier request of the run and each DMC cancel told by e-mail went only to
   * the staff inbox (redirected) or to a SYNTHETIC supplier with E2E addresses only (L.mailRecipientProblems).
   */
  async mailProbe() {
    if (!this.s.proposal_id) throw new Error('no proposal: no supplier request to probe');
    const list = await this.bkOk(this.staff, 'GET', 'b2b-desk/supplier-requests?status=all&limit=500&include_test=true');
    const mine = (list.items || []).filter((r) => r && r.proposal_ref === L.proposalRef(this.s.proposal_id));
    const reads = await this.dmcReadsOf();
    const admin = await this.bookingPage(L.DEFAULTS.payer);
    const byId = { ...reads };
    const entries = [];
    for (const r of mine) {
      const d = 'redirected' in r ? r : await this.bkOk(this.staff, 'GET', `b2b-desk/supplier-requests/${encodeURIComponent(r.code)}`);
      if (byId[r.supplier_id] === undefined) {
        const code = d.supplier_code || r.supplier_code;
        const sr = code ? await this.bk(admin, 'GET', `suppliers/${encodeURIComponent(code)}`) : { status: 0 };
        byId[r.supplier_id] = sr.status === 200 && sr.data && typeof sr.data === 'object' ? sr.data : null;
      }
      const sup = byId[r.supplier_id];
      entries.push({ what: r.code, supplier: sup || { code: d.supplier_code || null, name: d.supplier_name || r.supplier_name }, unread: !sup,
        mail_status: d.mail_status, redirected: d.redirected });
    }
    for (const c of (this.cancelRead && this.cancelRead.supplier_cancels) || []) {
      if (!c || c.told_via !== 'request_mail') continue;
      const sup = Object.values(byId).find((x) => x && x.company_name === c.supplier) || null;
      entries.push({ what: `cancel ${c.ref || ''}`.trim(), supplier: sup || { name: c.supplier }, unread: !sup, mail_status: 'sent', redirected: undefined });
    }
    const v = L.mailRecipientProblems(entries);
    this.note('mail-recipients', 'mail', !v.problems.length, v.problems.length ? v.problems.join('; ')
      : `${entries.length} supplier mail record(s): ${v.mails} sent, ${v.redirected} to the staff inbox, the rest to SYNTHETIC suppliers on E2E addresses; 0 to a real supplier`);
    return v;
  }

  /**
   * The customer-data filter after the client accepted (the lead's name typed) and AA confirmed the hold: the run's
   * invented name, address and phone must be nowhere on the supplier side. Every supplier request (all statuses) and
   * each of this proposal's request details decide; the supplier gate's holds and Booking's confirmation and vouchers
   * of the booking decide when readable (an unreadable one is a warning naming it).
   */
  async identityAfterConfirm(pid, bookingId) {
    const sources = [];
    const unread = [];
    const all = await this.bkOk(this.staff, 'GET', 'b2b-desk/supplier-requests?status=all&limit=500&include_test=true');
    sources.push({ what: 'supplier requests', body: all });
    for (const r of (all.items || []).filter((x) => x && x.proposal_ref === L.proposalRef(pid))) {
      sources.push({ what: r.code, body: await this.bkOk(this.staff, 'GET', `b2b-desk/supplier-requests/${encodeURIComponent(r.code)}`) });
    }
    const more = [['supplier gate', 'b2b-desk/supplier-gate?blocked=false']];
    if (bookingId) {
      const ref = encodeURIComponent(bookingId);
      more.push(['booking confirmation', `b2b-desk/bookings/${ref}/confirmation?format=json`], ['vouchers', `b2b-desk/bookings/${ref}/vouchers?format=json`]);
    } else {
      unread.push('booking confirmation and vouchers (no AA booking id)');
    }
    for (const [what, p] of more) {
      const r = await this.bk(this.staff, 'GET', p);
      if (r.status === 200 && r.data && typeof r.data === 'object') sources.push({ what, body: r.data });
      else unread.push(`${what} (${r.status} ${codeOf(r.data)})`.replace(' )', ')'));
    }
    const hits = sources.flatMap((x) => L.findIdentity(x.body, this.person).map((h) => `${x.what} ${h.path}`));
    if (unread.length) this.note('identity-sources-unread', '8', false, `not read: ${unread.join(', ')}`, { warn: true });
    this.must('requests-no-identity-after-confirm', '8', !hits.length, hits.length
      ? `traveller identity on the supplier side: ${hits.slice(0, 5).join(', ')}${hits.length > 5 ? ` (+${hits.length - 5})` : ''}`
      : `no traveller name, address or phone in ${sources.map((x) => x.what).join(', ')}`);
  }

  async move(to) {
    let r = await this.bffRaw('POST', `trips/${this.s.trip_id}/stage`, { to });
    if (r.status === 409) {
      const reasons = findKey(r.data, 'override_reasons');
      if (Array.isArray(reasons) && reasons.length) {
        const pick = reasons.includes('info_by_phone') ? 'info_by_phone' : reasons[0];
        r = await this.bffRaw('POST', `trips/${this.s.trip_id}/stage`, { to, override_reason: pick });
      }
    }
    if (r.status >= 300) throw new Error(`the move to ${to} answered ${r.status} ${codeOf(r.data)}`);
  }

  async clientFetch(method, p) {
    return this.client.evaluate(async ({ method, p }) => {
      const res = await fetch(`/crm/public/v1/${p}`, { method, headers: { Accept: 'application/json' }, credentials: 'same-origin' });
      let data = null;
      try { data = await res.json(); } catch { /* not JSON */ }
      return { status: res.status, data };
    }, { method, p });
  }

  /** The client accepts on the client page, as a person would: rooms, terms (when the agency has them), name. */
  async accept() {
    const page = this.client;
    await poll(async () => {
      await page.goto(`${this.crm.CLIENT}/c/p`, { waitUntil: 'domcontentloaded' });
      const box = page.getByTestId('client-hold');
      await box.waitFor({ state: 'attached', timeout: 20_000 }).catch(() => {});
      const st = await box.getAttribute('data-status').catch(() => null);
      return st === 'active' ? { done: true, value: st } : { why: `hold box ${st}` };
    }, WAIT.final, 'the client page offers the acceptance', 15_000); // client-host reads are rate limited per address
    await this.pageText(page, 'client page');
    const form = page.getByTestId('client-accept-form');
    await form.scrollIntoViewIfNeeded();
    const rooms = form.getByTestId('client-rooms').locator('input');
    if (await rooms.count()) await rooms.first().check();
    const terms = form.locator('input[name="accept_terms"]');
    if (await terms.count()) await terms.check();
    await form.locator('input[name="full_name"]').fill(this.person.name);
    await this.crm.paceClientWrite();
    await page.getByTestId('client-accept').click();
    const ok = await page.getByTestId('client-accepted').waitFor({ state: 'visible', timeout: 30_000 }).then(() => true).catch(() => false);
    const err = ok ? '' : await page.getByTestId('client-error').textContent().catch(() => '');
    this.must('client-accept', '8', ok, ok ? 'the client accepted the proposal' : `not accepted: ${String(err || '').trim().slice(0, 120)}`);
  }

  async leakCheck(id, step) {
    await Promise.allSettled(this.pending);
    const found = [];
    for (const p of this.agencyPayloads) for (const f of L.findLeaks(p.body, this.forbidden)) found.push(`${p.url} ${f.path} (${f.kind})`);
    for (const t of this.pageTexts) {
      const n = L.findTextLeaks(t.text, this.forbidden);
      if (n) found.push(`${t.what}: ${n} supplier value(s) on screen`);
    }
    const kinds = `${this.forbidden.strings.length} supplier value(s), ${this.forbidden.amounts.length} supplier net(s)`;
    this.note(id, step, !found.length, found.length
      ? `supplier data reached the agency: ${found.slice(0, 6).join('; ')}${found.length > 6 ? ` (+${found.length - 6})` : ''}`
      : `${this.agencyPayloads.length} agency-facing answer(s) and ${this.pageTexts.length} screen(s) walked: none of ${kinds}`);
  }

  // ── cleanup: whatever the run (or an earlier one) made ──

  /**
   * Clean every run still owing a cleanup (`only`: that run alone), each in its own write phase. The state records the
   * outcome: cleaned_at only when nothing is left; otherwise the run stays owed with its leftovers.
   */
  async cleanupAll({ only = null } = {}) {
    for (const s of L.cleanupQueue(readJson(STATE))) {
      if (only && s.run !== only) continue;
      // This run's cleanup (or a --cleanup) decides the verdict; an earlier run's leftovers on a --run only warn (they
      // stay owed and are retried), so one stuck leftover does not fail every later rehearsal.
      const deciding = s.run === this.run || this.opts.mode === 'cleanup';
      this.cleanupWarn = !deciding;
      let left;
      try {
        left = await this.cleanup(s);
      } catch (e) { // cleanup() catches its own steps; this is the last net
        left = [`cleanup stopped: ${L.redact(e.message || e)}`];
        this.leftovers.push(`${s.run}: ${left[0]}`);
      }
      writeState(L.afterCleanup(readJson(STATE), s.run, left, new Date().toISOString()));
      // a kept case (AA-1416) that is now clean leaves no hand-off behind for a walk to pick up by mistake
      if (!left.length && (readJson(KEPT) || {}).run === s.run) fs.rmSync(KEPT, { force: true });
      this.note(s.run === this.run ? 'cleanup' : `cleanup-${s.run}`, 'C', !left.length,
        left.length ? `${s.run}: left ${left.join('; ')} (the next --run or --cleanup retries it)` : `${s.run} cleaned`,
        { warn: !deciding });
    }
  }

  /** Clean one run; returns what is left ([] = clean). One failed or refused call never skips the other steps. */
  async cleanup(s) {
    if (!s || !s.run || s.cleaned_at) return [];
    console.log(`cleanup of ${s.run}`);
    this.setPhase('cleanup', `cleanup ${s.run}`);
    const left = [];
    const keep = (msg) => {
      const m = L.redact(msg);
      left.push(m);
      this.leftovers.push(`${s.run}: ${m}`);
    };
    const step = async (what, fn) => {
      try {
        return await fn();
      } catch (e) {
        keep(`${what}: ${e.message || e}`);
        return undefined;
      }
    };
    if (!this.owner) await this.startOwner();
    let stage = null;
    let holdEndAsked = false; // a step that ends the agency's Booking hold ran (AA-1383: that withdraws its requests)
    if (s.trip_id) {
      const t = await step('read the trip', () => this.bffRaw('GET', `trips/${s.trip_id}`));
      if (t && t.status === 200) stage = t.data.trip.stage;
      else if (t && t.status !== 404) keep(`trip ${s.trip_id.slice(0, 8)} not readable (${t.status} ${codeOf(t.data)})`);
    }
    if (stage && ['booked', 'pre_departure'].includes(stage)) {
      const body = await this.tripCancelBody(s, 'other', 'Synthetic B2B pipeline rehearsal: cleanup');
      holdEndAsked = true; // AA-1383: Booking's booking cancel withdraws the hold's supplier requests
      stage = await step('cancel the trip', () => this.cancelTrip(s.trip_id, body)) || 'cancelling';
      this.note('cleanup-cancel', 'C', stage === 'cancelled', `${s.run}: trip ${stage}`, { warn: this.cleanupWarn });
    } else if (stage === 'cancelled') {
      // AA-1416: a kept case the walk (or anyone) already cancelled: nothing to cancel, the rest still runs. AA-1467:
      // step 14's agency cancel cancelled it, so Booking's cancel withdrew the hold's supplier requests (checked below).
      holdEndAsked = !!s.agency_cancelled_at;
      this.note('cleanup-cancel', 'C', true, `${s.run}: trip already cancelled${s.kept_case ? ' (kept case)' : s.agency_cancelled_at ? ' (step 14)' : ''}`, { warn: this.cleanupWarn });
    } else if (stage && stage !== 'lost') {
      if (s.proposal_id) {
        await step('withdraw the proposal', async () => {
          const w = await this.bffRaw('POST', `proposals/${s.proposal_id}/withdraw`);
          // 404/409: nothing sent to withdraw (a draft) or already withdrawn
          if (w.status >= 300 && ![404, 409].includes(w.status)) throw new Error(`answered ${w.status} ${codeOf(w.data)}`);
          if (w.status < 300) holdEndAsked = true; // AA-1383: the CRM releases the version's Booking hold
        });
      }
      const r = await step('mark the trip Lost', () => this.bffRaw('POST', `trips/${s.trip_id}/stage`, { to: 'lost', lost_reason: 'other' }));
      const ok = !!r && r.status < 300;
      this.note('cleanup-lost', 'C', ok, `${s.run}: ${ok ? 'trip marked Lost' : r ? `the Lost move answered ${r.status} ${codeOf(r.data)}` : 'the Lost move did not go through'}`,
        { warn: this.cleanupWarn });
      if (r && r.status >= 300) keep(`trip ${s.trip_id.slice(0, 8)} still at ${stage}`);
    }
    if (s.proposal_id) {
      if (!this.staff) await step('staff sign-in', () => this.startStaff());
      if (this.staff) await this.cleanupRequests(s, holdEndAsked, step);
    }
    if (s.payout) await this.cleanupPayout(s, step);
    if (s.booking_invoice) {
      if (!this.finance) await step('finance sign-in', () => this.startFinance());
      const voided = this.finance ? await poll(async () => {
        const inv = await this.bkOk(this.finance, 'GET', `agency-invoices/${encodeURIComponent(s.booking_invoice)}`);
        return inv.status === 'void' ? { done: true, value: true } : { why: inv.status };
      }, WAIT.cleanup, 'the deposit invoice voided').catch((e) => { keep(e.message); return false; }) : false;
      this.note('cleanup-invoice', 'C', voided, voided ? `${s.booking_invoice} voided by the cancellation` : `${s.booking_invoice} is not void`,
        { warn: this.cleanupWarn });
    }
    return left;
  }

  /**
   * The CRM cancel body of the run's trip: the agency's own charge to its client waived with `reason` and a refund of 0
   * asked on each payment the client made (the rehearsal moves no money back); `code` is the CRM cancel reason.
   */
  async tripCancelBody(s, code, reason) {
    const payments = [];
    if (s.crm_invoice_id) {
      const inv = await this.bff('GET', `invoices/${s.crm_invoice_id}`).catch(() => null);
      for (const p of (inv && inv.payments) || []) if (p.payment_id && (!p.entry_kind || p.entry_kind === 'payment')) payments.push(p.payment_id);
    }
    return { cancel_reason_code: code, charge: { mode: 'waive', reason }, refunds: payments.map((id) => ({ payment_id: id, amount: '0' })) };
  }

  /**
   * Cancel the trip through the CRM (dry run, then the run) and wait until it reads cancelled; while Booking has not
   * cancelled every AA booking the cancel is asked again every 90 s (card R), never on every poll. Answers the stage.
   */
  async cancelTrip(tripId, body) {
    await this.bff('POST', `trips/${tripId}/cancel?dry_run=true`, body);
    await this.bff('POST', `trips/${tripId}/cancel?dry_run=false`, body);
    let asked = Date.now();
    return poll(async () => {
      const st = (await this.bff('GET', `trips/${tripId}`)).trip.stage;
      if (st === 'cancelled') return { done: true, value: st };
      if (Date.now() - asked > 90_000) {
        asked = Date.now();
        await this.bffRaw('POST', `trips/${tripId}/cancel?dry_run=false`, body).catch(() => null);
      }
      return { why: st };
    }, WAIT.cleanup, 'the trip cancelled');
  }

  /**
   * AA-1383: the supplier requests of the run end with the agency's hold (the proposal withdraw releases it, a booking
   * cancel cancels it; Booking then withdraws the requests only that hold needed). Wait for that when a step asked for
   * it, then fall back to a staff withdraw of what is still live (the A10e-8 synthetic-only write) and say which path
   * closed what. A fallback after the hold end was asked fails this run's check (the product path did not work).
   */
  async cleanupRequests(s, holdEndAsked, step) {
    const path = 'b2b-desk/supplier-requests?status=all&limit=500&include_test=true';
    const read = async () => L.requestEnds((await this.bkOk(this.staff, 'GET', path)).items, s.proposal_id);
    let ends = holdEndAsked
      ? await poll(async () => {
        const e = await read();
        return e.live.length ? { why: `${e.live.map((r) => r.code).join(', ')} still ${e.live.map((r) => r.status).join(', ')}` } : { done: true, value: e };
      }, this.opts.holdEndMs || WAIT.holdEnd, 'the hold end withdraws the supplier requests', this.opts.pollMs || WAIT.poll).catch(() => null)
      : null;
    if (!ends) ends = await step('list the supplier requests', read);
    if (!ends) return;
    const fallback = [];
    const ended = [];
    for (const r of ends.live) {
      const done = await step(`withdraw ${r.code}`, async () => {
        const w = await this.bk(this.staff, 'POST', `b2b-desk/supplier-requests/${encodeURIComponent(r.code)}/withdraw`);
        if (w.status < 300) return 'withdrawn';
        // AA-1416: the request may have ended meanwhile (a walk's booking cancel withdraws it): read before keeping it
        const again = await read().catch(() => null);
        if (again && !again.live.some((x) => x.code === r.code)) return 'ended';
        throw new Error(`${r.code} still ${r.status} (withdraw answered ${w.status} ${codeOf(w.data)}): a staff member withdraws it`);
      });
      if (done === 'withdrawn') fallback.push(r.code);
      else if (done === 'ended') ended.push(r.code);
    }
    const parts = [];
    if (ends.byHoldEnd.length) parts.push(`${ends.byHoldEnd.join(', ')} withdrawn by the hold end`);
    if (fallback.length) parts.push(`${fallback.join(', ')} withdrawn by staff (fallback)`);
    if (ended.length) parts.push(`${ended.join(', ')} already ended`);
    const ok = !(holdEndAsked && ends.live.some((r) => !ended.includes(r.code)));
    this.note('cleanup-requests', 'C', ok, `${s.run}: ${parts.join('; ') || 'no live supplier request'}${holdEndAsked ? '' : ' (no hold end asked: the proposal was already closed)'}`,
      { warn: this.cleanupWarn });
  }

  /**
   * Step 10's records (AA-1362), as the E2E administrator: a payout a wrong gate let through is voided, the bill is
   * cancelled, and the confirmed supplier booking is cancelled (the trip cancel already cancelled the pending ones;
   * Booking keeps a confirmed one for staff to cancel with the supplier).
   */
  async cleanupPayout(s, step) {
    const p = s.payout || {};
    const reason = { reason: 'Synthetic B2B pipeline rehearsal: cleanup' };
    const owner = await step('administrator sign-in', () => this.bookingPage(L.DEFAULTS.payer));
    if (!owner) return;
    const done = [];
    if (p.bill) {
      const ok = await step(`cancel ${p.bill}`, async () => {
        const ref = encodeURIComponent(p.bill);
        let bill = await this.bkOk(owner, 'GET', `supplier-bills/${ref}`);
        for (const x of (bill.payouts || []).filter((o) => o.state === 'live')) {
          await this.bkOk(owner, 'POST', `supplier-payouts/${encodeURIComponent(x.code || x.id)}/void`, reason);
          done.push(`payout ${x.code || 'of the bill'} voided`);
        }
        if (bill.status !== 'cancelled') bill = await this.bkOk(owner, 'POST', `supplier-bills/${ref}/cancel`, reason);
        if (bill.status !== 'cancelled') throw new Error(`${p.bill} is ${bill.status}`);
        done.push(`${p.bill} cancelled`);
        return true;
      });
      this.note('cleanup-bill', 'C', !!ok, `${s.run}: ${ok ? done.join(', ') : `${p.bill} not cancelled`}`, { warn: this.cleanupWarn });
    }
    // step 10's booking, then the other DMC's booking step 11 confirmed (AA-1467; step 14's DMC confirmations usually
    // cancelled both already)
    for (const id of [...new Set([p.booking_id, ...(p.more_bookings || [])].filter(Boolean))]) {
      const st = await step('cancel the supplier booking', async () => {
        let sb = await this.bkOk(owner, 'GET', `supplier-bookings/${id}`);
        if (L.LIVE_SUPPLIER_BOOKING.includes(sb.status)) sb = await this.bkOk(owner, 'POST', `supplier-bookings/${id}/cancel`, reason);
        if (sb.status !== 'cancelled') throw new Error(`${sb.code} is ${sb.status}`);
        return sb;
      });
      this.note('cleanup-supplier-booking', 'C', !!st, `${s.run}: ${st ? `${st.code} cancelled` : 'a supplier booking is still live'}`, { warn: this.cleanupWarn });
    }
  }

  report(verdict, extra = {}) {
    fs.mkdirSync(this.out, { recursive: true });
    const r = { run: this.run || (readJson(STATE) || {}).run || null, mode: this.opts.mode, verdict, started_at: this.startedAt,
      finished_at: new Date().toISOString(), tours: { contract: this.opts.contractTour, hand: this.opts.handTour },
      shas: this.shas, checks: this.checks, screenshots: this.screens, blocked_writes: this.blocked, leftovers: this.leftovers,
      writes: this.writes, ...(this.kept ? { kept_case: this.kept } : {}), ...extra };
    fs.writeFileSync(path.join(this.out, 'report.json'), `${JSON.stringify(r, null, 2)}\n`);
    console.log(L.renderSummary(r));
    console.log(`report: ${path.relative(process.cwd(), path.join(this.out, 'report.json'))}`);
    return r;
  }
}

async function main() {
  const opts = L.parseArgs(process.argv.slice(2), process.env, readJson(HANDOFF) || {});
  if (!fs.existsSync(path.join(HERE, 'node_modules', '@playwright', 'test'))) {
    console.error('STOP: run bash tools/uat/setup.sh first');
    return 1;
  }
  if (!opts.skipEgress) {
    const country = egress();
    if (country !== 'VN') {
      console.error(`STOP: public IP country is '${country}', not VN (the CloudFront WAF and the E2E allow-list refuse VPN IPs). Turn the VPN off.`);
      return 3;
    }
  }
  const run = new Run(opts);
  const { verdict, error } = await execute(run, opts);
  if (run.blocked.length) console.log(`writes the guard refused: ${run.blocked.join(', ')}`);
  run.report(verdict, error ? { error } : {});
  return L.EXIT[verdict];
}

/**
 * One mode on a Run: { verdict, error }. A --run cleans its own run at the end, unless --keep-case kept it (AA-1416:
 * the hand-off was written; a kept run that stopped before its hand-off has nothing worth keeping and is cleaned).
 */
async function execute(run, opts) {
  run.startedAt = new Date().toISOString();
  let verdict = 'FAIL';
  let error = null;
  try {
    await run.open();
    run.shas = { start: await run.health() };
    await run.startOwner();
    if (opts.mode === 'cleanup') {
      await run.cleanupAll();
      run.finished = true;
    } else {
      await run.startStaff();
      await run.startFinance();
      await run.preflight();
      if (opts.mode === 'check') {
        run.finished = true;
      } else {
        await run.cleanupAll(); // the earlier runs still owing a cleanup, each with its own write caps
        run.setPhase('pipeline');
        try {
          await run.pipeline();
        } finally {
          if (run.run && !(opts.keepCase && run.kept)) await run.cleanupAll({ only: run.run });
          else if (run.kept) console.log(`${run.run} kept (not cleaned): node tools/uat/b2b-e2e.cjs --cleanup after the walk`);
        }
      }
    }
    run.shas.end = await run.health();
    if (run.shas.start && run.shas.end && JSON.stringify(run.shas.start) !== JSON.stringify(run.shas.end)) {
      run.note('no-deploy-during-run', 'post', false, 'an app was deployed during the run: run it again');
    }
    verdict = L.verdict(run.checks, { finished: run.finished });
  } catch (e) {
    error = L.redact(e.message || e);
    verdict = L.verdict(run.checks, { finished: false, refused: e instanceof Stop && e.refused });
    console.error(`stopped: ${error}`);
  } finally {
    await run.close();
  }
  return { verdict, error };
}

if (require.main === module) {
  main().then((rc) => { process.exitCode = rc; }).catch((e) => {
    console.error(L.redact(e.message || e));
    process.exitCode = 1;
  });
}

module.exports = { codeOf, findKey, Run, execute };
