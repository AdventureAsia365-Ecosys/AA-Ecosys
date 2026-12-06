// The fixture of the B2B pipeline rehearsal's hand-priced tour (runbook docs/ops/runbooks/pilot-rehearsal.md X5;
// AA-1383: a tour priced by hand asks its operating DMC; AA-1361 / AA-1362 are proved by the same b2b-e2e run).
//
//   node tools/uat/b2b-fixture.cjs --plan    read only: candidate hand-priced tours, the synthetic DMCs, what is missing
//   node tools/uat/b2b-fixture.cjs --apply   writes, as the Booking E2E pricing maker only (see below)
//   [--hand-tour <id>] picks the tour (default: the hand-off's when it still qualifies, else the best candidate);
//   [--contract-tour <id>] [--contract-dmc <SUP-code>] (default: the runbook's contract tour and its DMC SUP-000019)
//
// --apply, through the Booking admin's staff BFF (/api/booking/...) as the E2E pricing maker (root ADR 0006a A10e-2 /
// A10e-3; identity booking-pricing-maker of lib/signin.cjs), in order, each step skipped when already done:
//   1  the synthetic DMC: an active SYNTHETIC supplier the maker made, not the contract tour's; none -> it creates one
//      ("SYNTHETIC Rehearsal DMC Two", category dmc). A new supplier starts pending: the tool stops (exit 6) and
//      prints the activation step for a second person, then --apply runs again;
//   2  one price setup workbook (POST /catalog/price-import, DRY RUN first): Tours = the tour's operating DMC
//      (Supplier code; Sellable empty = unchanged), Prices = a draft hand price version, b2b, USD, today+30 to
//      today+180 days, invented round amounts (only when no version covers the b2b-e2e trip yet);
//   3  it SUBMITS the draft for approval (POST /catalog/price-versions/<id>/submit, with a reason).
// It never approves or rejects a version, never activates a supplier, never makes a tour sellable: those are the tech
// lead's clicks, printed at the end with the page URL and the one value per field to check. Every write is checked
// against lib/b2b-fixture.cjs WRITES twice (the call itself and the browser route guard).
// Output: tools/uat/work/b2b-e2e/handoff.json { contract_tour, hand_tour } (read by b2b-e2e.cjs) and
// tools/uat/work/b2b-e2e/fixture-<UTC stamp>.json (ids, codes, states; no tour text). Exit 0 done | 5 REFUSED (no
// candidate, a guard) | 6 waiting for a person (the DMC activation) | 3 egress not VN | 4 not set up | 1 error.
// Before: bash tools/uat/setup.sh once; VPN off; an acc2 AWS session (the maker's sign-in code is read from the E2E
// mailbox, admin prefix). Cost 0 USD (no model, no paid API).
'use strict';
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const F = require('./lib/b2b-fixture.cjs');
const E2E = require('./lib/b2b-e2e.cjs');
const X = require('./lib/xlsx-mini.cjs');

const HERE = __dirname;
const WORK = path.join(HERE, 'work', 'b2b-e2e');
// UAT_B2B_HANDOFF_FILE / UAT_B2B_FIXTURE_OUT: the unit tests' scratch files (never set on a real run).
const HANDOFF = process.env.UAT_B2B_HANDOFF_FILE || path.join(WORK, 'handoff.json');
const OUT_DIR = process.env.UAT_B2B_FIXTURE_OUT || WORK;
const EXIT = Object.freeze({ done: 0, error: 1, egress: 3, setup: 4, refused: 5, waiting: 6 });

class Stop extends Error {
  constructor(message, code = EXIT.refused) {
    super(message);
    this.code = code;
  }
}

function readJson(file) {
  try {
    return JSON.parse(fs.readFileSync(file, 'utf8'));
  } catch {
    return null;
  }
}

function writeJson(file, value) {
  fs.mkdirSync(path.dirname(file), { recursive: true, mode: 0o700 });
  fs.writeFileSync(file, `${JSON.stringify(value, null, 2)}\n`);
}

/**
 * The fixture against one Booking staff session. `api(method, path, body)` answers { status, data } for
 * /api/booking/<path> (the browser's fetch on a real run, a fake in the unit tests).
 */
class Fixture {
  constructor(opts, { api, booking, now = () => new Date(), log = console.log, handoffFile = HANDOFF }) {
    this.opts = opts;
    this.rawApi = api;
    this.booking = booking;
    this.now = now;
    this.log = log;
    this.handoffFile = handoffFile;
    this.writes = [];
  }

  async call(method, p, body) {
    const rule = F.assertWrite(method, p); // throws on any write that is not the fixture's
    const r = await this.rawApi(method, p, body);
    if (rule !== 'read') this.writes.push({ rule, status: r.status });
    return r;
  }

  async read(p) {
    const r = await this.call('GET', p);
    if (r.status !== 200) throw new Error(`GET /api/booking/${p.split('?')[0]} answered ${r.status} ${F.codeOf(r.data)}`.trim());
    return r.data;
  }

  async pages(base, max) {
    const items = [];
    for (let page = 0; page < max; page++) {
      const sep = base.includes('?') ? '&' : '?';
      const d = await this.read(`${base}${sep}limit=${F.DEFAULTS.pageSize}&offset=${page * F.DEFAULTS.pageSize}`);
      const got = (d && d.items) || [];
      items.push(...got);
      if (got.length < F.DEFAULTS.pageSize || (Number.isInteger(d.total) && items.length >= d.total)) break;
    }
    return items;
  }

  /** Everything --plan prints and --apply starts from; reads only. */
  async survey() {
    const o = this.opts;
    const today = F.todayIct(this.now());
    const me = await this.read('staff/me');
    if (!me || !me.cis_user_id) throw new Stop('staff/me gave no user id: the maker\'s session is not usable');
    const cPlan = await this.call('GET', `catalog/trip-plans/${encodeURIComponent(o.contractTour)}`);
    if (cPlan.status !== 200) throw new Stop(`the contract tour ${o.contractTour} has no trip plan in Booking (${cPlan.status})`);
    const services = await this.call('GET', `services?q=${encodeURIComponent(o.contractTour)}&limit=25`);
    const packages = services.status === 200 ? E2E.packagesOf(services.data, o.contractTour) : [];
    const excluded = F.excludedDmcs({ contractDmc: o.contractDmc, contractPlan: cPlan.data, contractPackages: packages });
    const suppliers = await this.pages(`suppliers?q=${encodeURIComponent(E2E.SYNTHETIC_SUPPLY_MARK)}`, 5);
    const dmcs = F.synthDmcs(suppliers, { makerId: me.cis_user_id, excluded });

    // the tours: the one asked for, else the hand-off's first (when it still qualifies), then the catalogue
    let rows;
    if (o.handTour) {
      const one = await this.call('GET', `catalog/trip-plans/${encodeURIComponent(o.handTour)}`);
      if (one.status !== 200) throw new Stop(`--hand-tour ${o.handTour}: no trip plan in Booking (${one.status} ${F.codeOf(one.data)})`);
      rows = [one.data];
    } else {
      rows = F.prefilter(await this.pages('catalog/trip-plans?sort=title', F.DEFAULTS.maxPages), { contractTour: o.contractTour, excluded });
      const prev = (readJson(this.handoffFile) || {}).hand_tour;
      const i = rows.findIndex((r) => r.source_id === prev);
      if (i > 0) rows.unshift(...rows.splice(i, 1));
    }
    const candidates = [];
    let ok = 0;
    for (const row of rows.slice(0, F.DEFAULTS.deepChecks)) {
      const id = encodeURIComponent(row.source_id);
      const [components, departures, versions] = await Promise.all([
        this.read(`catalog/trip-plans/${id}/components`),
        this.read(`catalog/trip-plans/${id}/departures?from=${today}`),
        this.read(`catalog/trip-plans/${id}/price-versions`),
      ]);
      const verdict = F.judge(row, { components, departures, versions, today, makerId: me.cis_user_id });
      if (o.handTour && !F.prefilter([row], { contractTour: o.contractTour, excluded }).length) {
        // the first pass the catalogue rows get: a trip plan row, a number of days, not the contract tour, and an
        // operating DMC that is unset or synthetic and not the contract tour's (a real DMC is never replaced)
        verdict.problems.push('no trip plan row or days, the contract tour, or a real / the contract tour\'s DMC: never changed by this tool');
        verdict.ok = false;
      }
      candidates.push({ row, verdict });
      if (verdict.ok && ++ok >= F.DEFAULTS.shown) break;
    }
    const pick = candidates.find((c) => c.verdict.ok) || null;
    const dmc = pick ? F.pickDmc(dmcs, pick.row.supplier) : F.pickDmc(dmcs, null);
    return { today, me: { cis_user_id: me.cis_user_id, email: me.email }, excluded, dmcs, candidates, pick, dmc, scanned: rows.length };
  }

  /** What is still missing for b2b-e2e --check, in order. */
  missing(s) {
    const out = [];
    if (!s.pick) return ['no candidate tour: every tour read has components, fixed departures, a real DMC or another person\'s pending version'];
    const sup = s.pick.row.supplier ? E2E.planSupplierOf(s.pick.row.supplier) : null;
    if (s.dmc.action === 'create') out.push('a synthetic DMC made by the E2E pricing maker (--apply creates it; a second person activates it)');
    if (s.dmc.action === 'wait') out.push(`the synthetic DMC ${s.dmc.dmc.code} is pending: a second person activates it`);
    if (!sup || !s.dmc.dmc || sup.code !== s.dmc.dmc.code) out.push('the tour\'s operating DMC (--apply sets it through the price setup workbook)');
    const v = s.pick.verdict.versions;
    if (v.state === 'none') out.push('a hand price version covering the trip (--apply drafts and submits it)');
    if (v.state === 'none' || v.state === 'pending') out.push('the approval of that version (tech lead)');
    if (!s.pick.row.sellable) out.push('the tour made sellable after the approval (tech lead)');
    return out;
  }

  render(s) {
    const lines = [`today (ICT) ${s.today}; tours scanned ${s.scanned}; contract tour ${this.opts.contractTour}, DMC(s) not to use: ${[...s.excluded.codes].join(', ')}`];
    lines.push(`synthetic DMCs of the E2E pricing maker: active ${s.dmcs.active.map((d) => d.code).join(', ') || 'none'}; pending ${s.dmcs.pending.map((d) => d.code).join(', ') || 'none'}`);
    for (const x of s.dmcs.other.slice(0, 10)) lines.push(`  not usable: ${x.code} (${x.why})`);
    lines.push('candidate hand-priced tours (FIT, no components, not the contract tour):');
    for (const c of s.candidates) {
      const r = c.row;
      lines.push(`  ${c.verdict.ok ? 'ok  ' : 'skip'} ${r.source_id} ${r.duration_days} day(s): ${[...c.verdict.problems, ...c.verdict.notes].join('; ')}`);
    }
    lines.push(`pick: ${s.pick ? s.pick.row.source_id : 'none'}; DMC: ${s.dmc.action}${s.dmc.dmc ? ` ${s.dmc.dmc.code}` : ''}`);
    const miss = this.missing(s);
    lines.push(miss.length ? 'missing:' : 'missing: nothing (run b2b-e2e --check)');
    for (const m of miss) lines.push(`  - ${m}`);
    return lines;
  }

  report(mode, s, extra = {}) {
    return { mode, at: this.now().toISOString(), today: s.today, contract_tour: this.opts.contractTour,
      hand_tour: s.pick ? s.pick.row.source_id : null, dmc: s.dmc.dmc ? { code: s.dmc.dmc.code, status: s.dmc.dmc.status } : null,
      dmc_action: s.dmc.action, candidates: s.candidates.map((c) => ({ id: c.row.source_id, ok: c.verdict.ok, problems: c.verdict.problems,
        notes: c.verdict.notes })), missing: this.missing(s), writes: this.writes, ...extra };
  }

  async plan() {
    const s = await this.survey();
    for (const l of this.render(s)) this.log(l);
    if (this.writes.length) throw new Error('the plan made a write'); // cannot happen: WRITES refuse it first
    return { code: s.pick ? EXIT.done : EXIT.refused, report: this.report('plan', s) };
  }

  async apply() {
    const s = await this.survey();
    for (const l of this.render(s)) this.log(l);
    if (!s.pick) throw new Stop('no candidate tour qualifies: nothing written');
    const tourKey = s.pick.row.source_id;
    const id = encodeURIComponent(tourKey);
    const done = [];

    // 1. the synthetic DMC
    let dmc = s.dmc.dmc;
    if (s.dmc.action === 'create') {
      const body = F.newDmcBody();
      const r = await this.call('POST', 'suppliers', body);
      if (r.status !== 201 && r.status !== 200) throw new Stop(`creating the synthetic DMC answered ${r.status} ${F.codeOf(r.data)}`.trim());
      dmc = { id: r.data.id, code: r.data.code, name: r.data.company_name, status: r.data.status };
      done.push(`created the synthetic DMC ${dmc.code} (${dmc.status})`);
    }
    if (dmc.status !== 'active') {
      const steps = F.techLeadSteps({ booking: this.booking, tourKey, dmc, version: null, sellable: s.pick.row.sellable, today: s.today });
      for (const l of [...done, ...F.renderSteps(steps)]) this.log(l);
      return { code: EXIT.waiting, report: this.report('apply', s, { done, steps, dmc: { code: dmc.code, status: dmc.status } }) };
    }

    // 2. one workbook: the operating DMC, and the draft prices when no version covers the trip
    const current = s.pick.row.supplier ? E2E.planSupplierOf(s.pick.row.supplier) : null;
    const needDmc = !current || current.code !== dmc.code;
    const needPrices = s.pick.verdict.versions.state === 'none';
    let draft = null;
    if (needDmc || needPrices) {
      const sheets = F.workbookSheets({ tourKey, dmcCode: dmc.code, today: s.today, withPrices: needPrices });
      const body = { data_base64: X.workbook(sheets).toString('base64'), filename: `b2b-fixture-${s.today}.xlsx` };
      const d = await this.call('POST', 'catalog/price-import?dry_run=true', body);
      const dry = F.importOutcome(d.status, d.data, tourKey);
      if (!dry.ok) throw new Stop(`dry run: ${dry.reason}`);
      const w2 = await this.call('POST', 'catalog/price-import?dry_run=false', body);
      const real = F.importOutcome(w2.status, w2.data, tourKey);
      if (!real.ok) throw new Stop(real.reason);
      draft = real.draft;
      done.push(`imported the workbook (${needDmc ? `operating DMC ${dmc.code}` : 'DMC unchanged'}${needPrices ? `, draft version ${draft && draft.version_id ? draft.version_id.slice(0, 8) : 'unchanged'}` : ''})`);
    }

    // 3. submit the maker's draft (never approve)
    let versions = await this.read(`catalog/trip-plans/${id}/price-versions`);
    const w = F.windows(s.today);
    const target = draft && draft.version_id ? (versions.items || []).find((v) => v.id === draft.version_id) : null;
    if (target && target.status === 'draft') {
      const r = await this.call('POST', `catalog/price-versions/${target.id}/submit`, { reason: F.DEFAULTS.reason });
      if (r.status !== 200) throw new Stop(`submitting version ${target.version_no} answered ${r.status} ${F.codeOf(r.data)}`.trim());
      done.push(`submitted version ${target.version_no} for approval`);
      versions = await this.read(`catalog/trip-plans/${id}/price-versions`);
    }

    // read back
    const plan = await this.read(`catalog/trip-plans/${id}`);
    const sup = plan.supplier ? E2E.planSupplierOf(plan.supplier) : null;
    if (!sup || sup.code !== dmc.code) throw new Stop(`read back: the tour's operating DMC is ${sup ? sup.code : 'not set'}, not ${dmc.code}`, EXIT.error);
    const vs = F.versionState(versions.items, { makerId: s.me.cis_user_id, need: w.need, write: w.write });
    if (!['pending', 'published'].includes(vs.state)) throw new Stop(`read back: no submitted or published version covers ${w.need.from}..${w.need.to} (${vs.state})`, EXIT.error);
    writeJson(this.handoffFile, F.handoff({ contractTour: this.opts.contractTour, handTour: tourKey }));
    done.push(`hand-off written: contract ${this.opts.contractTour}, hand ${tourKey}`);
    const steps = F.techLeadSteps({ booking: this.booking, tourKey, dmc, version: vs.version, sellable: !!plan.sellable, today: s.today });
    for (const l of [...done, ...F.renderSteps(steps)]) this.log(l);
    return { code: EXIT.done, report: this.report('apply', s, { done, steps, version: vs.version ? { id: vs.version.id, no: vs.version.version_no, status: vs.version.status } : null }) };
  }
}

// ── the real run: a signed-in Booking admin page ────────────────────────────────────────────────────────────────────

function egress() {
  try {
    return execFileSync('curl', ['-s', '--max-time', '10', 'https://ipinfo.io/country'], { encoding: 'utf8' }).trim();
  } catch {
    return '';
  }
}

async function main() {
  let opts;
  try {
    opts = F.parseArgs(process.argv.slice(2), process.env, readJson(HANDOFF) || {});
  } catch (e) {
    console.error(e.message);
    return EXIT.error;
  }
  if (!fs.existsSync(path.join(HERE, 'node_modules', '@playwright', 'test'))) {
    console.error('STOP: run bash tools/uat/setup.sh first');
    return EXIT.setup;
  }
  if (!opts.skipEgress) {
    const country = egress();
    if (country !== 'VN') {
      console.error(`STOP: public IP country is '${country}', not VN (Vercel blocks VPN IPs). Turn the VPN off.`);
      return EXIT.egress;
    }
  }
  const { chromium } = require('@playwright/test');
  const signin = require('./lib/signin.cjs');
  const booking = signin.BOOKING;
  const state = await signin.ensureState(F.DEFAULTS.identity); // { file, reused } (lesson S304)
  const browser = await chromium.launch({ headless: true });
  let result = { code: EXIT.error, report: null };
  try {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'en-US', storageState: state.file });
    // The browser's own guard: the admin shell may refresh its session; any other write that is not the fixture's
    // (in --plan: any write at all) is aborted before it leaves the browser.
    await ctx.route('**/*', (route) => {
      const req = route.request();
      const u = new URL(req.url());
      const m = req.method();
      if (['GET', 'HEAD', 'OPTIONS'].includes(m)) return route.continue();
      if (u.origin === booking && /^\/api\/auth\/refresh$/.test(u.pathname)) return route.continue();
      if (opts.mode === 'apply' && u.origin === booking && u.pathname.startsWith('/api/booking/')) {
        try {
          F.assertWrite(m, `${u.pathname.slice('/api/booking/'.length)}${u.search}`);
          return route.continue();
        } catch { /* refused below */ }
      }
      return route.abort('blockedbyclient');
    });
    const page = await ctx.newPage();
    await page.goto(`${booking}/`, { waitUntil: 'domcontentloaded' });
    const api = (method, p, body) => page.evaluate(async ({ method, p, body }) => {
      const res = await fetch(`/api/booking/${p}`, {
        method,
        headers: body === undefined ? { Accept: 'application/json' } : { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: body === undefined ? undefined : JSON.stringify(body),
        credentials: 'same-origin',
      });
      const text = await res.text();
      let data = text;
      try { data = JSON.parse(text); } catch { /* not JSON */ }
      return { status: res.status, data };
    }, { method, p, body });
    const fx = new Fixture(opts, { api, booking });
    try {
      result = opts.mode === 'plan' ? await fx.plan() : await fx.apply();
    } catch (e) {
      console.error(`stopped: ${E2E.redact(e.message || e)}`);
      result = { code: e instanceof Stop ? e.code : EXIT.error, report: { mode: opts.mode, error: E2E.redact(e.message || e), writes: fx.writes } };
    }
  } finally {
    await browser.close();
  }
  const file = path.join(OUT_DIR, `fixture-${new Date().toISOString().replace(/[:.]/g, '-')}.json`);
  writeJson(file, result.report);
  console.log(`report: ${path.relative(process.cwd(), file)}`);
  return result.code;
}

if (require.main === module) {
  main().then((rc) => { process.exitCode = rc; }).catch((e) => {
    console.error(E2E.redact(e.message || e));
    process.exitCode = EXIT.error;
  });
}

module.exports = { Fixture, Stop, EXIT };
