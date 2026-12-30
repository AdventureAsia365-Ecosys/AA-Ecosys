// The fixture of the B2B pipeline rehearsal's hand-priced tour (runbook docs/ops/runbooks/pilot-rehearsal.md X5;
// AA-1383: a tour priced by hand asks its operating DMC; AA-1361 / AA-1362 are proved by the same b2b-e2e run).
//
//   node tools/uat/b2b-fixture.cjs --plan    read only: candidate hand-priced tours, the synthetic DMCs, what is missing
//   node tools/uat/b2b-fixture.cjs --apply   writes, as the Booking E2E pricing maker only (see below)
//   [--hand-tour <id>] picks the tour (default: the hand-off's when it still qualifies, else the best candidate);
//   [--contract-tour <id>] [--contract-dmc <TEST-code>] (default: the runbook's contract tour and its DMC TEST-000019)
//   node tools/uat/b2b-fixture.cjs --price-window [--dry-run] [--hand-tour <id>] [--from-days 15] [--to-days 60]
//            the late run's prices (AA-1361, b2b-e2e --days-ahead 14..29), see below; --dry-run reads only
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
// --price-window (the hand-off's hand tour by default; it must already be sellable with a synthetic operating DMC, the
// result of --apply): when a date of today+15 .. today+60 days (ICT) has no published price (Booking's `in_force` of
// the tour's versions), the maker imports a workbook whose Prices sheet covers that window (DRY RUN first; Tours keeps
// the same operating DMC), submits the draft, and the E2E pricing checker (lib/signin.cjs booking-pricing-checker,
// root ADR 0006a A10e-2: approves the maker's versions on synthetic plans) approves it with the diff SHA-256 it read;
// a version of the maker already waiting on the window is approved instead of a new import. Then it reads back: every
// date of the window must be priced. Run again: nothing is written when the window is covered (idempotent); another
// person's version waiting on those dates stops it (exit 5). The newer version wins only on its own dates (Booking's
// overlap rule), so the --apply version keeps pricing the later dates. The checker signs in only when it approves.
// --cancel-tiers [--dry-run] [--contract-dmc TEST-000019] [--tiers 60:0,20:40,0:100] (AA-1416 live walk: the agency
// cancel passes each DMC's contract fee on): makes the contract DMC's newest published contract in force on every date
// of today+15 .. today+180 days (ICT) carry the cancellation tiers (min_days:fee_pct), the pick Booking's TIERS_SQL
// (app/b2b/cancel_costs.py) and the DMC commercial rules make. A published contract is fixed, so it adds a contract:
// the E2E owner (lib/signin.cjs booking-owner, root ADR 0006a A10h; the E2E pricing maker may neither create a contract
// nor write its terms) creates a draft copy of the contract in force on today+55 (its title + " (cancellation tiers)",
// its validity widened to the window, currency, wording), PUTs its full terms (every value of the copied contract,
// the tiers replaced) and its DMC commercial rules, and the E2E pricing checker (A10e-3: publishes contracts of the
// maker's synthetic supplier; the owner wrote the draft, so the checker is the second person) publishes it. The older
// contract keeps pricing (the new one has no rates); the newest published one answers the tiers and rules. Guard
// (before the first write and again before the publish; exit 5): the DMC reads SYNTHETIC (name with the mark, made
// by the E2E pricing maker), is active, and every contract written belongs to it; each write is pinned to those ids
// in the call and in the browser route guard. Idempotent: no write when every date already has the tiers; a draft of
// an earlier run (same title and dates, the owner's) is completed instead of a second one. --dry-run reads only (as
// the maker; the owner and the checker never sign in). Read back: the walk day's contract id and tiers.
// Output: tools/uat/work/b2b-e2e/handoff.json { contract_tour, hand_tour } (read by b2b-e2e.cjs) and
// tools/uat/work/b2b-e2e/fixture-<UTC stamp>.json (ids, codes, states; no tour text). Exit 0 done | 5 REFUSED (no
// candidate, a guard) | 6 waiting for a person (the DMC activation) | 3 egress not VN | 4 not set up | 1 error.
// Before: bash tools/uat/setup.sh once; VPN off; an acc2 AWS session (the maker's sign-in code is read from the E2E
// mailbox, admin prefix). Cost 0 USD (no model, no paid API).
'use strict';
const { execFileSync } = require('child_process');
const { launch } = require('./lib/launch.cjs');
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
  constructor(opts, { api, checker = null, owner = null, booking, now = () => new Date(), log = console.log, handoffFile = HANDOFF,
    pins = F.newPins() }) {
    this.opts = opts;
    this.rawApi = api;
    this.checker = checker; // async () => the checker's api (signed in on first use), --price-window / --cancel-tiers
    this.owner = owner; // async () => the E2E owner's api (signed in on first use), --cancel-tiers only
    this.booking = booking;
    this.now = now;
    this.log = log;
    this.handoffFile = handoffFile;
    this.pins = pins; // the ids a pinned write may name (shared with the browser route guards)
    this.writes = [];
  }

  /**
   * One call as the maker (or `who` = 'checker' | 'owner'); throws on any write that is not the fixture's for that
   * identity, mode, pinned ids and body.
   */
  async call(method, p, body, who = 'maker') {
    const mode = this.opts.mode === 'plan' || this.opts.dryRun ? 'plan' : this.opts.mode;
    const rule = F.assertWrite(method, p, { who, mode, pins: this.pins, body });
    let api = this.rawApi;
    if (who === 'checker' || who === 'owner') {
      if (!this[who]) throw new Error(`no ${who} session`);
      api = await this[who]();
    }
    const r = await api(method, p, body);
    if (rule !== 'read') this.writes.push({ who, rule, status: r.status });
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

  // ── --price-window: the late run's prices (AA-1361) ──

  async lateState(id, ctx) {
    const versions = await this.read(`catalog/trip-plans/${id}/price-versions`);
    return F.latePlan(versions, ctx);
  }

  /** The maker imports a draft for the window (DRY RUN first) and returns its version id. */
  async lateImport(tourKey, dmcCode, today, window) {
    const sheets = F.workbookSheets({ tourKey, dmcCode, today, window });
    const body = { data_base64: X.workbook(sheets).toString('base64'), filename: `b2b-fixture-late-${today}.xlsx` };
    const d = await this.call('POST', 'catalog/price-import?dry_run=true', body);
    const dry = F.importOutcome(d.status, d.data, tourKey);
    if (!dry.ok) throw new Stop(`dry run: ${dry.reason}`);
    const w = await this.call('POST', 'catalog/price-import?dry_run=false', body);
    const real = F.importOutcome(w.status, w.data, tourKey);
    if (!real.ok) throw new Stop(real.reason);
    if (!real.draft || !real.draft.version_id) {
      throw new Stop('the import made no draft version (its rows equal the prices in force, yet dates are unpriced): look at the tour\'s Versions tab', EXIT.error);
    }
    return real.draft.version_id;
  }

  async priceWindow() {
    const o = this.opts;
    const today = F.todayIct(this.now());
    const window = F.lateWindow(today, { fromDays: o.fromDays, toDays: o.toDays });
    const me = await this.read('staff/me');
    if (!me || !me.cis_user_id) throw new Stop('staff/me gave no user id: the maker\'s session is not usable');
    const tourKey = o.handTour;
    const id = encodeURIComponent(tourKey);
    const p = await this.call('GET', `catalog/trip-plans/${id}`);
    if (p.status !== 200) throw new Stop(`the hand tour ${tourKey} has no trip plan in Booking (${p.status} ${F.codeOf(p.data)})`.trim());
    const [components, departures] = await Promise.all([
      this.read(`catalog/trip-plans/${id}/components`),
      this.read(`catalog/trip-plans/${id}/departures?from=${today}`),
    ]);
    const tour = F.lateTourCheck(p.data, { components, departures, today });
    const ctx = { today, makerId: me.cis_user_id, window };
    const before = await this.lateState(id, ctx);
    const span = (g) => (g.from === g.to ? g.from : `${g.from}..${g.to}`);
    this.log(`today (ICT) ${today}; hand tour ${tourKey}; operating DMC ${tour.dmc ? tour.dmc.code : 'none'}`);
    this.log(`late price window ${window.from}..${window.to}: ${before.gaps.length ? `not priced ${before.gaps.map(span).join(', ')}` : 'every date priced'}`);
    const report = (extra) => ({ mode: 'price-window', dry_run: !!o.dryRun, at: this.now().toISOString(), today, hand_tour: tourKey,
      window, dmc: tour.dmc ? { code: tour.dmc.code } : null, state_before: before.state, gaps_before: before.gaps,
      tour_problems: tour.problems, writes: this.writes, ...extra });
    if (!tour.ok) throw new Stop(`the hand tour cannot be priced by this tool: ${tour.problems.join('; ')}`);
    if (before.state === 'blocked') {
      throw new Stop(`version ${before.version.version_no} of another person waits for approval on these dates: it is decided first, never by this tool`);
    }
    const plan = {
      covered: 'nothing to write',
      approve: `the E2E pricing checker approves the maker's waiting version ${before.version && before.version.version_no}, then the tool looks again`,
      import: `the maker imports a draft (b2b, USD, ${window.from}..${window.to}, invented amounts; DMC ${tour.dmc.code} unchanged), submits it, and the E2E pricing checker approves it`,
    }[before.state];
    this.log(`${o.dryRun ? 'dry run, would' : 'plan'}: ${plan}`);
    if (o.dryRun || before.state === 'covered') return { code: EXIT.done, report: report({ done: [], state_after: before.state }) };

    const done = [];
    let st = before;
    let imported = false;
    // at most: approve the maker's waiting version, then one import (each round re-reads the versions)
    for (let round = 0; round < 2 && st.state !== 'covered' && !(st.state === 'import' && imported); round++) {
      if (st.state === 'blocked') throw new Stop(`version ${st.version.version_no} of another person now waits on these dates`);
      let vid = st.state === 'approve' ? st.version.id : null;
      if (st.state === 'import') {
        imported = true;
        vid = await this.lateImport(tourKey, tour.dmc.code, today, window);
        done.push(`imported a draft for ${window.from}..${window.to} (version ${vid.slice(0, 8)})`);
      }
      let v = await this.read(`catalog/price-versions/${encodeURIComponent(vid)}`);
      if (v.status === 'draft') {
        const r = await this.call('POST', `catalog/price-versions/${vid}/submit`, { reason: F.DEFAULTS.lateReason });
        if (r.status !== 200) throw new Stop(`submitting version ${v.version_no} answered ${r.status} ${F.codeOf(r.data)}`.trim());
        done.push(`submitted version ${v.version_no}`);
        v = await this.read(`catalog/price-versions/${encodeURIComponent(vid)}`);
      }
      if (v.status !== 'pending') throw new Stop(`version ${v.version_no} is ${v.status}, not waiting for approval`, EXIT.error);
      const r = await this.call('POST', `catalog/price-versions/${vid}/approve`, F.approveBody(v), 'checker');
      if (r.status !== 200) throw new Stop(`the checker's approval of version ${v.version_no} answered ${r.status} ${F.codeOf(r.data)}`.trim());
      done.push(`the E2E pricing checker approved version ${v.version_no} (${r.data && r.data.status})`);
      st = await this.lateState(id, ctx);
    }
    if (st.state !== 'covered') throw new Stop(`read back: still not priced ${st.gaps.map(span).join(', ')} (${st.state})`, EXIT.error);
    for (const l of [...done, `read back: every date of ${window.from}..${window.to} is priced`]) this.log(l);
    return { code: EXIT.done, report: report({ done, state_after: st.state }) };
  }

  // ── --cancel-tiers: the contract DMC's cancellation tiers (AA-1416 live walk) ──

  async readAs(who, p) {
    const r = await this.call('GET', p, undefined, who);
    if (r.status !== 200) throw new Error(`GET /api/booking/${p.split('?')[0]} answered ${r.status} ${F.codeOf(r.data)}`.trim());
    return r.data;
  }

  /** The supplier, its contracts and the terms of every contract that answers a date of the window (as `who`). */
  async tiersState(who, ctx) {
    const code = encodeURIComponent(this.opts.contractDmc);
    const supplier = await this.readAs(who, `suppliers/${code}`);
    const contracts = ((await this.readAs(who, `suppliers/${code}/contracts`)) || {}).items || [];
    const { ids } = F.contractsByDay(contracts, ctx.window);
    const termsOf = {};
    for (const id of ids) termsOf[id] = ((await this.readAs(who, `contracts/${encodeURIComponent(id)}/terms`)) || {}).terms || {};
    const plan = F.tiersPlan({ contracts, termsOf, tiers: this.opts.tiers, window: ctx.window, walkDay: ctx.walkDay, ownerId: ctx.ownerId || null });
    return { supplier, contracts, termsOf, plan };
  }

  /** Throws Stop (exit 5) when the cancel-tiers guard fails for the supplier and the contracts named. */
  guard(supplier, makerId, contracts) {
    const problems = F.tiersGuard({ supplier, makerId, contracts });
    if (problems.length) throw new Stop(`refused: ${problems.join('; ')}`);
  }

  /** The read back: Booking's TIERS_SQL pick on the walk day, and every date of the window. */
  tiersReadBack(st, ctx) {
    const k = F.newestContractOn(st.contracts, ctx.walkDay);
    const tiers = k ? (st.termsOf[k.id] || {}).cancellation_tiers : null;
    const fmt = (list) => (list || []).map((t) => `${t.min_days}+ days ${t.fee_pct} %`).join(', ');
    return { contract: k ? k.id : null, tiers: tiers || null, ok: st.plan.state === 'covered',
      line: `read back: ${this.opts.contractDmc} on ${ctx.walkDay}: contract ${k ? k.id : 'none'}, tiers ${tiers ? fmt(tiers) : 'none'}`
        + ` (fee ${F.feePctFor(tiers, F.DEFAULTS.cancelWalkDays) || '?'} % for a cancel today)` };
  }

  async cancelTiers() {
    const o = this.opts;
    const today = F.todayIct(this.now());
    const { window, walkDay } = F.tiersWindow(today);
    const me = await this.read('staff/me');
    if (!me || !me.cis_user_id) throw new Stop('staff/me gave no user id: the maker\'s session is not usable');
    const want = F.tiersKey(o.tiers);
    let ctx = { window, walkDay, ownerId: null };
    let st = await this.tiersState('maker', ctx);
    const st0 = st;
    const span = (g) => (g.from === g.to ? g.from : `${g.from}..${g.to}`);
    this.log(`today (ICT) ${today}; DMC ${o.contractDmc} (${st.supplier.id}); window ${window.from}..${window.to}; walk day ${walkDay}; tiers ${want}`);
    this.log(`contracts answering the window: ${st.plan.byDay.length ? [...new Set(st.plan.byDay.map((d) => d.id || 'none'))].join(', ') : 'none'}`
      + `${st.plan.gaps.length ? `; no contract on ${st.plan.gaps.map(span).join(', ')}` : ''}`);
    const report = (extra) => ({ mode: 'cancel-tiers', dry_run: !!o.dryRun, at: this.now().toISOString(), today, dmc: o.contractDmc,
      window, walk_day: walkDay, tiers: o.tiers, state_before: st0.plan.state, base: st0.plan.base ? st0.plan.base.id : null,
      dates_without_tiers: st0.plan.wrong.length, writes: this.writes, ...extra });
    // guard 1: before anything else, even a dry run (the supplier and the contract that would be copied)
    this.guard(st.supplier, me.cis_user_id, st.plan.base ? [st.plan.base] : []);
    if (st.plan.state === 'covered') {
      const rb = this.tiersReadBack(st, ctx);
      for (const l of [`nothing to write: every date of ${window.from}..${window.to} already has the tiers`, rb.line]) this.log(l);
      return { code: EXIT.done, report: report({ done: [], state_after: 'covered', read_back: rb }) };
    }
    if (st.plan.state === 'refused') {
      throw new Stop(`${o.contractDmc} has no published contract in force on ${walkDay}: nothing to copy the tiers onto`);
    }
    const b = st.plan.body;
    const plan = `the E2E owner drafts "${b.title}" (${b.valid_from}..${b.valid_to || 'open'}, ${b.currency}; the terms and commercial rules`
      + ` of contract ${st.plan.base.id} with tiers ${want}), and the E2E pricing checker publishes it`;
    this.log(`${o.dryRun ? 'dry run, would' : 'plan'}: ${plan}`);
    for (const k of st.plan.others) this.log(`  a draft ${k.id} with the same title and dates exists (not the E2E owner's, or the owner is not signed in yet): never touched`);
    if (o.dryRun) return { code: EXIT.done, report: report({ done: [], state_after: st.plan.state, plan }) };

    const done = [];
    const ownerMe = await this.readAs('owner', 'staff/me');
    if (!ownerMe || !ownerMe.cis_user_id) throw new Stop('staff/me gave no user id: the E2E owner\'s session is not usable');
    ctx = { ...ctx, ownerId: ownerMe.cis_user_id };
    st = await this.tiersState('maker', ctx);
    if (st.plan.state === 'covered') throw new Stop('the tiers came into force meanwhile: run again to read back', EXIT.error);
    if (st.plan.state === 'refused') throw new Stop(`${o.contractDmc} has no published contract in force on ${walkDay} any more`);
    this.guard(st.supplier, me.cis_user_id, [st.plan.base, ...(st.plan.draft ? [st.plan.draft] : [])]);
    this.pins.suppliers.add(st.supplier.code);
    this.pins.suppliers.add(st.supplier.id);
    const base = st.plan.base;
    let draft = st.plan.draft;
    if (draft) {
      done.push(`resumed the draft ${draft.id} of an earlier run`);
    } else {
      const r = await this.call('POST', `suppliers/${encodeURIComponent(st.supplier.code)}/contracts`, st.plan.body, 'owner');
      if (r.status !== 201 && r.status !== 200) throw new Stop(`creating the draft contract answered ${r.status} ${F.codeOf(r.data)}`.trim());
      draft = r.data;
      if (!draft || !draft.id || draft.status !== 'draft') throw new Stop('the new contract is not a draft', EXIT.error);
      done.push(`the E2E owner created the draft ${draft.id}`);
    }
    this.guard(st.supplier, me.cis_user_id, [draft]);
    this.pins.contracts.add(draft.id);
    const did = encodeURIComponent(draft.id);
    const baseTerms = st.termsOf[base.id] || (((await this.readAs('maker', `contracts/${encodeURIComponent(base.id)}/terms`)) || {}).terms) || {};
    const terms = F.termsWithTiers(baseTerms, o.tiers);
    const haveTerms = ((await this.readAs('maker', `contracts/${did}/terms`)) || {}).terms || {};
    if (F.termsKey(haveTerms) !== F.termsKey(terms)) {
      const r = await this.call('PUT', `contracts/${draft.id}/terms`, terms, 'owner');
      if (r.status !== 200) throw new Stop(`writing the draft's terms answered ${r.status} ${F.codeOf(r.data)}`.trim());
      done.push('the E2E owner wrote the terms (the copied contract\'s, with the tiers)');
    }
    const baseRules = ((await this.readAs('maker', `contracts/${encodeURIComponent(base.id)}/commercial-rules`)) || {}).rules || {};
    const haveRules = ((await this.readAs('maker', `contracts/${did}/commercial-rules`)) || {}).rules || {};
    if (F.rulesKey(haveRules) !== F.rulesKey(baseRules)) {
      const r = await this.call('PUT', `contracts/${draft.id}/commercial-rules`, baseRules, 'owner');
      if (r.status !== 200) throw new Stop(`writing the draft's commercial rules answered ${r.status} ${F.codeOf(r.data)}`.trim());
      done.push('the E2E owner wrote the commercial rules (the copied contract\'s)');
    }

    // guard 2: read again right before the publish (supplier, draft, its terms)
    const supplier2 = await this.readAs('maker', `suppliers/${encodeURIComponent(o.contractDmc)}`);
    const draft2 = await this.readAs('maker', `contracts/${did}`);
    this.guard(supplier2, me.cis_user_id, [draft2]);
    if (draft2.status !== 'draft') throw new Stop(`the draft ${draft.id} is ${draft2.status}, not a draft`, EXIT.error);
    const check = ((await this.readAs('maker', `contracts/${did}/terms`)) || {}).terms || {};
    if (F.termsKey(check) !== F.termsKey(terms)) throw new Stop(`the draft ${draft.id}'s terms differ from the ones written: not published`, EXIT.error);
    const r = await this.call('PATCH', `contracts/${draft.id}`, { status: 'published' }, 'checker');
    if (r.status !== 200) throw new Stop(`the checker's publish of ${draft.id} answered ${r.status} ${F.codeOf(r.data)}`.trim());
    done.push(`the E2E pricing checker published ${draft.id} (${r.data && r.data.status})`);

    st = await this.tiersState('maker', ctx);
    const rb = this.tiersReadBack(st, ctx);
    for (const l of [...done, rb.line]) this.log(l);
    if (!rb.ok || rb.contract !== draft.id) {
      throw new Stop(`read back: ${st.plan.wrong.length} date(s) of ${window.from}..${window.to} still lack the tiers (walk day contract ${rb.contract || 'none'})`, EXIT.error);
    }
    return { code: EXIT.done, report: report({ done, state_after: st.plan.state, contract: draft.id, read_back: rb }) };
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
      console.error(`STOP: public IP country is '${country}', not VN (the CloudFront WAF and the E2E allow-list refuse VPN IPs). Turn the VPN off.`);
      return EXIT.egress;
    }
  }
  const { chromium } = require('@playwright/test');
  const signin = require('./lib/signin.cjs');
  const booking = signin.BOOKING;
  const state = await signin.ensureState(F.DEFAULTS.identity); // { file, reused } (lesson S304)
  const browser = await launch(chromium, { headless: true });
  const writeMode = opts.mode === 'plan' || opts.dryRun ? 'plan' : opts.mode;
  let result = { code: EXIT.error, report: null };
  const pins = F.newPins(); // the ids a pinned write may name: filled by the tool after its guard, read by every route guard
  // One signed-in Booking admin page per identity, its api through the page's own fetch.
  const session = async (who, file) => {
    const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, locale: 'en-US', storageState: file });
    // The browser's own guard: the admin shell may refresh its session; any other write that is not the fixture's
    // for this identity and mode (in --plan and a --dry-run: any write at all) is aborted before it leaves the browser.
    await ctx.route('**/*', (route) => {
      const req = route.request();
      const u = new URL(req.url());
      const m = req.method();
      if (['GET', 'HEAD', 'OPTIONS'].includes(m)) return route.continue();
      if (u.origin === booking && /^\/api\/auth\/refresh$/.test(u.pathname)) return route.continue();
      if (writeMode !== 'plan' && u.origin === booking && u.pathname.startsWith('/api/booking/')) {
        try {
          let body;
          try { body = req.postDataJSON(); } catch { body = undefined; }
          F.assertWrite(m, `${u.pathname.slice('/api/booking/'.length)}${u.search}`, { who, mode: writeMode, pins, body: body === null ? undefined : body });
          return route.continue();
        } catch { /* refused below */ }
      }
      return route.abort('blockedbyclient');
    });
    const page = await ctx.newPage();
    await page.goto(`${booking}/`, { waitUntil: 'domcontentloaded' });
    return (method, p, body) => page.evaluate(async ({ method, p, body }) => {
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
  };
  try {
    const api = await session('maker', state.file);
    let checkerApi = null;
    const checker = async () => {
      if (!checkerApi) checkerApi = await session('checker', (await signin.ensureState(F.DEFAULTS.checker)).file);
      return checkerApi;
    };
    let ownerApi = null;
    const owner = async () => {
      if (!ownerApi) ownerApi = await session('owner', (await signin.ensureState(F.DEFAULTS.owner)).file);
      return ownerApi;
    };
    const fx = new Fixture(opts, { api, checker, owner, booking, pins });
    try {
      if (opts.mode === 'plan') result = await fx.plan();
      else if (opts.mode === 'price-window') result = await fx.priceWindow();
      else if (opts.mode === 'cancel-tiers') result = await fx.cancelTiers();
      else result = await fx.apply();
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
