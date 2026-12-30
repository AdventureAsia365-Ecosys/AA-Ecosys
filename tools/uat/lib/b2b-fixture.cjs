// Pure parts of the B2B rehearsal fixture tool (tools/uat/b2b-fixture.cjs; AA-1383 proof, AA-1355 rehearsal X5):
// arguments, the candidate hand-priced tours, the synthetic DMC pick, the price setup workbook, the price version
// state, the late price window (AA-1361: which dates of today+15 .. today+60 no published version prices), the write
// allow-list per identity and mode, the contract DMC's cancellation tiers (AA-1416: --cancel-tiers), and the tech lead's
// steps. No browser, no network, no AWS: unit tests in tools/uat/tests/b2b-fixture*.test.cjs. Every name, code and
// amount the tests use is invented.
'use strict';

const E2E = require('./b2b-e2e.cjs');

const UUID = E2E.UUID;
// Booking's synthetic supply mark: the E2E staff rules read the name with LIKE 'SYNTHETIC%' (case and spaces count),
// AA-Booking app/auth/e2e_staff.py SUPPLIER_SYNTHETIC_SQL.
const MARK = E2E.SYNTHETIC_SUPPLY_MARK;
// The tool's test parameters (not product settings: what this fixture writes on Dev, never what the app enforces).
const DEFAULTS = Object.freeze({
  // The contract-priced tour of runbook X5 (DMC package of the synthetic DMC below, sellable since S304).
  contractTour: '0323168d-ad63-4003-aff7-57d7b9f7c70d',
  contractDmc: 'TEST-000019',
  // The Booking E2E pricing maker (root ADR 0006a A10e-2/-3: drafts, imports, submits; never approves).
  identity: 'booking-pricing-maker',
  // The Booking E2E pricing checker (root ADR 0006a A10e-2: approves the maker's versions on synthetic plans only).
  // Signed in by --price-window only, and only when a version waits for its approval.
  checker: 'booking-pricing-checker',
  windowFromDays: 30, // technical-constant: the hand price version covers today + 30 days ...
  windowToDays: 180, // technical-constant: ... to today + 180 days (ICT calendar days)
  // The b2b-e2e trip the version must cover: it starts b2b-e2e DEFAULTS.daysAhead out and lasts at most 30 days.
  needFromDays: E2E.DEFAULTS.daysAhead,
  needToDays: E2E.DEFAULTS.daysAhead + 30,
  // AA-1361 late run (b2b-e2e --days-ahead 14..29): --price-window makes sure a published version prices every date of
  // today + 15 .. today + 60 days (the late run's hand-priced tour starts at most 29 + the contract tour's days out).
  lateFromDays: 15, // technical-constant
  lateToDays: 60, // technical-constant
  maxDaysOut: 330, // technical-constant: b2b-e2e plans no trip further out
  pageSize: 100, // technical-constant: GET /catalog/trip-plans page (Booking's MAX_PAGE)
  maxPages: 15, // technical-constant: at most 1500 catalogue tours scanned
  deepChecks: 12, // technical-constant: tours read in full (components, departures, versions) per run
  shown: 5, // technical-constant: candidates printed
  // Invented round USD amounts per person (b2b channel): one traveller, two or more, the single supplement.
  amounts: Object.freeze({ solo: '1500.00', group: '1200.00', singleSupplement: '300.00' }),
  dmcName: 'SYNTHETIC Rehearsal DMC Two', // invented; starts with the mark
  reason: 'Synthetic B2B pipeline rehearsal: hand prices of the hand-priced fixture tour (invented amounts)',
  lateReason: 'Synthetic B2B pipeline rehearsal: late-run hand prices of the hand-priced fixture tour (invented amounts)',
  // AA-1416 live walk (--cancel-tiers): the contract DMC's newest published contract in force on every date of
  // today + 15 .. today + 180 (ICT) carries these cancellation tiers (min_days:fee_pct; 60+ days out 0 %, 20..59 days
  // 40 %, 0..19 days 100 %); the walk cancels a case whose service day is today + 55 (a 40 % tier).
  cancelTiers: '60:0,20:40,0:100',
  cancelFromDays: 15, // technical-constant
  cancelToDays: 180, // technical-constant
  cancelWalkDays: 55, // technical-constant: the read-back day (Booking's TIERS_SQL on today + 55)
  // The Dev-only E2E owner (lib/signin.cjs booking-owner, root ADR 0006a A10h): a plain administrator session, the one
  // E2E identity Booking lets create a contract and write its terms (the E2E pricing maker's allow-list has neither).
  // Booking does not limit it to synthetic records: this tool does (the cancel-tiers guard, rule D6).
  owner: 'booking-owner',
  tiersTitleSuffix: ' (cancellation tiers)', // the draft's title: the copied contract's title + this
  tiersNote: 'Synthetic B2B pipeline rehearsal: copy of the in-force contract with cancellation tiers (fixture tool)',
});
const MODES = ['--plan', '--apply', '--price-window', '--cancel-tiers'];
const USAGE = [
  'usage: node tools/uat/b2b-fixture.cjs --plan|--apply [--hand-tour <id>] [--contract-tour <id>] [--contract-dmc <TEST-code>]',
  '       node tools/uat/b2b-fixture.cjs --price-window [--dry-run] [--hand-tour <id>] [--from-days <n>] [--to-days <n>]',
  '       [--skip-egress-check]',
  '  --plan          read only: candidate hand-priced tours, the synthetic DMCs, what is missing',
  '  --apply         as the Booking E2E pricing maker: the synthetic DMC, the operating DMC of the tour, a draft hand price',
  '                  version (today+30 .. today+180 days) submitted for approval; never approves, never makes a tour sellable',
  '  --price-window  the late run\'s prices (b2b-e2e --days-ahead 14..29): when a date of today+15 .. today+60 days has no',
  '                  published price, the maker imports and submits a hand price version for that window and the E2E',
  '                  pricing checker approves it (root ADR 0006a A10e-2); the hand tour is the hand-off\'s by default.',
  '                  --dry-run: reads only and prints what it would write',
  '       node tools/uat/b2b-fixture.cjs --cancel-tiers [--dry-run] [--contract-dmc TEST-000019] [--tiers 60:0,20:40,0:100]',
  '  --cancel-tiers  the contract DMC\'s newest published contract in force on every date of today+15 .. today+180 days',
  '                  carries the tiers (min_days:fee_pct): the E2E owner drafts a copy of the in-force contract (same',
  '                  validity, terms and commercial rules) with the tiers, and the E2E pricing checker publishes it; only',
  '                  for a SYNTHETIC DMC the E2E pricing maker made. Nothing is written when the tiers are already in force.',
].join('\n');

function parseArgs(argv, env = process.env, handoff = {}) {
  const out = { mode: null, handTour: null, contractTour: null, contractDmc: DEFAULTS.contractDmc, skipEgress: false,
    dryRun: false, fromDays: null, toDays: null, tiers: null };
  const days = (a, v) => {
    if (!/^\d+$/.test(String(v))) throw new Error(`${a} is not a whole number of days`);
    return Number(v);
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const val = () => {
      if (i + 1 >= argv.length) throw new Error(`${a} needs a value`);
      return argv[++i];
    };
    if (MODES.includes(a)) {
      if (out.mode) throw new Error(`one mode only (${MODES.join(', ')})`);
      out.mode = a.slice(2);
    } else if (a === '--hand-tour') out.handTour = val().trim();
    else if (a === '--contract-tour') out.contractTour = val().trim();
    else if (a === '--contract-dmc') out.contractDmc = val().trim().toUpperCase();
    else if (a === '--skip-egress-check') out.skipEgress = true;
    else if (a === '--dry-run') out.dryRun = true;
    else if (a === '--from-days') out.fromDays = days(a, val());
    else if (a === '--to-days') out.toDays = days(a, val());
    else if (a === '--tiers') out.tiers = val();
    else throw new Error(`unknown argument ${a}\n${USAGE}`);
  }
  if (!out.mode) throw new Error(USAGE);
  if (out.mode !== 'price-window' && (out.fromDays !== null || out.toDays !== null)) {
    throw new Error('--from-days and --to-days go with --price-window only');
  }
  if (!['price-window', 'cancel-tiers'].includes(out.mode) && out.dryRun) {
    throw new Error('--dry-run goes with --price-window or --cancel-tiers only (--plan is the read-only run of --apply)');
  }
  if (out.mode !== 'cancel-tiers' && out.tiers !== null) throw new Error('--tiers goes with --cancel-tiers only');
  if (out.mode === 'cancel-tiers') out.tiers = parseTiers(out.tiers === null ? DEFAULTS.cancelTiers : out.tiers);
  if (out.mode === 'price-window') {
    out.fromDays = out.fromDays === null ? DEFAULTS.lateFromDays : out.fromDays;
    out.toDays = out.toDays === null ? DEFAULTS.lateToDays : out.toDays;
    if (!(out.fromDays >= 1 && out.fromDays <= out.toDays && out.toDays <= DEFAULTS.maxDaysOut)) {
      throw new Error(`the price window must satisfy 1 <= --from-days <= --to-days <= ${DEFAULTS.maxDaysOut}`);
    }
    out.handTour = out.handTour || String(env.UAT_B2B_HAND_TOUR || handoff.hand_tour || '').trim() || null;
    if (!out.handTour) throw new Error('--price-window needs the hand-priced tour: --hand-tour <id>, UAT_B2B_HAND_TOUR or the hand-off of --apply');
  }
  out.contractTour = out.contractTour || String(env.UAT_B2B_CONTRACT_TOUR || handoff.contract_tour || '').trim()
    || DEFAULTS.contractTour;
  if (!UUID.test(out.contractTour)) throw new Error('--contract-tour is not a tour key (a UUID)');
  if (out.handTour !== null && !UUID.test(out.handTour)) throw new Error('--hand-tour is not a tour key (a UUID)');
  if (out.handTour && out.handTour === out.contractTour) throw new Error('--hand-tour must differ from the contract tour');
  if (!/^(?:SUP|TEST)-\d+$/.test(out.contractDmc)) throw new Error('--contract-dmc is not a supplier code (TEST-<digits> or SUP-<digits>)');
  return out;
}

// ── dates (the ICT calendar day, like b2b-e2e) ──────────────────────────────────────────────────────────────────────

const todayIct = (now = new Date()) => E2E.dayIn(now);
const addDays = E2E.addDays;

/** The travel window the fixture writes and the one the b2b-e2e trip needs: { from, to } inclusive ISO dates. */
function windows(today) {
  return {
    write: { from: addDays(today, DEFAULTS.windowFromDays), to: addDays(today, DEFAULTS.windowToDays) },
    need: { from: addDays(today, DEFAULTS.needFromDays), to: addDays(today, DEFAULTS.needToDays) },
  };
}

/** The late run's price window (AA-1361): { from, to } inclusive ISO dates, today + fromDays .. today + toDays. */
function lateWindow(today, { fromDays = DEFAULTS.lateFromDays, toDays = DEFAULTS.lateToDays } = {}) {
  if (!(Number.isInteger(fromDays) && Number.isInteger(toDays) && fromDays >= 1 && fromDays <= toDays)) {
    throw new Error('the price window needs 1 <= fromDays <= toDays');
  }
  return { from: addDays(today, fromDays), to: addDays(today, toDays) };
}

const ISO = /^\d{4}-\d{2}-\d{2}$/;
const dayOf = (v) => (v === null || v === undefined ? null : String(v).slice(0, 10));

/**
 * The dates of `window` ({ from, to } inclusive ISO) that no span of `spans` ([{ from, to }] inclusive ISO, in any
 * order, overlapping or not) covers, as inclusive spans in date order. A span with a missing or bad date is ignored.
 */
function uncovered(window, spans) {
  const list = (spans || []).map((s) => ({ from: dayOf(s && s.from), to: dayOf(s && s.to) }))
    .filter((s) => ISO.test(s.from || '') && ISO.test(s.to || '') && s.from <= s.to)
    .sort((a, b) => a.from.localeCompare(b.from) || a.to.localeCompare(b.to));
  const gaps = [];
  let cur = window.from;
  for (const s of list) {
    if (cur > window.to) break;
    if (s.to < cur) continue;
    if (s.from > window.to) break;
    if (s.from > cur) gaps.push({ from: cur, to: addDays(s.from, -1) });
    const next = addDays(s.to, 1);
    if (next > cur) cur = next;
  }
  if (cur <= window.to) gaps.push({ from: cur, to: window.to });
  return gaps;
}

/**
 * The dates the tour's published versions price for a quote made today, from GET …/price-versions: Booking's own
 * `in_force` spans (the overlap rule, sale windows included) when the answer has them, else the travel windows of the
 * published versions whose sale window (when set) holds `today`. [{ from, to }] inclusive ISO dates.
 */
function pricedSpans(resp, today) {
  if (resp && Array.isArray(resp.in_force)) return resp.in_force.map((s) => ({ from: dayOf(s.from), to: dayOf(s.to) }));
  return ((resp && resp.items) || [])
    .filter((v) => v && v.status === 'published' && (!v.sale_from || dayOf(v.sale_from) <= today) && (!v.sale_to || dayOf(v.sale_to) >= today))
    .map((v) => ({ from: dayOf(v.travel_from), to: dayOf(v.travel_to) }));
}

const overlapsWindow = (v, w) => !!v && !!v.travel_from && !!v.travel_to && dayOf(v.travel_from) <= w.to && dayOf(v.travel_to) >= w.from;

/**
 * What --price-window does for the tour (GET …/price-versions answer) on `today`:
 * { state, gaps, version } — covered: every date of the window is priced (nothing to write); blocked: another person's
 * version waits for approval on these dates (a submit would be refused 409 pending_exists, and the checker never
 * decides a real person's version); approve: the maker's own version waits on these dates (the checker approves it,
 * then the tool looks again); import: the maker imports a draft for the window, submits it and the checker approves it.
 */
function latePlan(resp, { today, makerId, window }) {
  const gaps = uncovered(window, pricedSpans(resp, today));
  if (!gaps.length) return { state: 'covered', gaps, version: null };
  const pending = ((resp && resp.items) || []).filter((v) => v && v.status === 'pending' && overlapsWindow(v, window));
  const other = pending.find((v) => !sameId(personId(v.created_by), makerId));
  if (other) return { state: 'blocked', gaps, version: other };
  const mine = pending.find((v) => sameId(personId(v.created_by), makerId));
  if (mine) return { state: 'approve', gaps, version: mine };
  return { state: 'import', gaps, version: null };
}

/**
 * The hand-priced tour --price-window may price (GET /catalog/trip-plans/<id>, its components and departures): no
 * component, no future fixed departure, sellable, its operating DMC set, synthetic and not inactive. { ok, problems,
 * dmc } (it never sets a DMC or the sellable switch: that is --apply and the tech lead's steps).
 */
function lateTourCheck(plan, { components, departures, today }) {
  const problems = [];
  const comps = (components && components.items) || [];
  if (comps.length) problems.push(`${comps.length} component(s): priced from supply, not by hand`);
  const deps = futureDepartures(departures, today);
  if (deps.length) problems.push(`${deps.length} fixed departure(s): not a FIT tour`);
  const dmc = plan && plan.supplier ? E2E.planSupplierOf(plan.supplier) : null;
  if (!dmc || !dmc.code) problems.push('no operating DMC: run --apply first');
  else if (!isMarked(dmc.name)) problems.push(`operating DMC ${dmc.code} is not synthetic: never priced by this tool`);
  else if (dmc.status && dmc.status !== 'active') problems.push(`operating DMC ${dmc.code} is ${dmc.status}`);
  if (!plan || !plan.sellable) problems.push('not sellable: run --apply and the tech lead\'s steps first');
  return { ok: !problems.length, problems, dmc };
}

/** The approve body of a pending version (GET /catalog/price-versions/<id>): the SHA-256 of its frozen diff. */
function approveBody(version) {
  const sha = String((version && version.diff_sha256) || '').toLowerCase();
  if (!/^[0-9a-f]{64}$/.test(sha)) throw new Error('the pending version has no diff SHA-256 to approve');
  return { diff_sha256: sha };
}

// ── suppliers ───────────────────────────────────────────────────────────────────────────────────────────────────────

const isMarked = (name) => typeof name === 'string' && name.startsWith(MARK);
const personId = (p) => (p && typeof p === 'object' ? p.id : p) || null;
const sameId = (a, b) => !!a && !!b && String(a).toLowerCase() === String(b).toLowerCase();

/**
 * The DMCs the hand-priced tour must NOT use: the contract tour's (its code from the runbook, its trip plan supplier
 * and the suppliers of its DMC package services). { codes: Set, ids: Set }.
 */
function excludedDmcs({ contractDmc, contractPlan, contractPackages = [] }) {
  const codes = new Set([contractDmc].filter(Boolean).map((c) => c.toUpperCase()));
  const ids = new Set();
  const plan = contractPlan && contractPlan.supplier ? E2E.planSupplierOf(contractPlan.supplier) : null;
  if (plan) {
    if (plan.code) codes.add(plan.code.toUpperCase());
    if (plan.id) ids.add(String(plan.id).toLowerCase());
  }
  for (const p of contractPackages) {
    if (p.supplier_code) codes.add(String(p.supplier_code).toUpperCase());
    if (p.supplier_id) ids.add(String(p.supplier_id).toLowerCase());
  }
  return { codes, ids };
}

const isExcluded = (s, ex) => !!s && ((s.code && ex.codes.has(String(s.code).toUpperCase())) || (s.id && ex.ids.has(String(s.id).toLowerCase())));

/**
 * The synthetic DMCs the hand-priced tour may use (GET /booking/suppliers rows): marked, made by the E2E pricing
 * maker (`makerId` = its cis_user_id; Booking's supplier answer route takes only that maker's supply, A10e-7), not
 * the contract tour's. Active first, then those with the "dmc" category, then by code.
 * Returns { active: [...], pending: [...], other: [{ code, why }] }.
 */
function synthDmcs(rows, { makerId, excluded }) {
  const active = [];
  const pending = [];
  const other = [];
  for (const s of rows || []) {
    if (!s || !isMarked(s.company_name)) continue;
    const brief = { id: s.id, code: s.code, name: s.company_name, status: s.status, dmc: (s.categories || []).includes('dmc') };
    if (isExcluded(s, excluded)) other.push({ code: s.code, why: 'the contract tour\'s DMC' });
    else if (!sameId(personId(s.created_by), makerId)) other.push({ code: s.code, why: 'not made by the E2E pricing maker' });
    else if (s.status === 'active') active.push(brief);
    else if (s.status === 'pending') pending.push(brief);
    else other.push({ code: s.code, why: s.status || 'unknown status' });
  }
  const order = (a, b) => Number(b.dmc) - Number(a.dmc) || String(a.code).localeCompare(String(b.code));
  return { active: active.sort(order), pending: pending.sort(order), other };
}

/**
 * Which DMC the tour gets: the tour's own when it already qualifies, else the first active one, else a pending one
 * (the tech lead activates it), else a new one is created. { action: 'keep'|'use'|'wait'|'create', dmc }.
 */
function pickDmc(dmcs, current) {
  const cur = current ? E2E.planSupplierOf(current) : null;
  if (cur && dmcs.active.some((d) => sameId(d.id, cur.id))) return { action: 'keep', dmc: dmcs.active.find((d) => sameId(d.id, cur.id)) };
  if (dmcs.active.length) return { action: 'use', dmc: dmcs.active[0] };
  if (dmcs.pending.length) return { action: 'wait', dmc: dmcs.pending[0] };
  return { action: 'create', dmc: null };
}

/** The create body of the synthetic DMC: the A10e-3 body rule (a marked name and the categories, nothing else). */
function newDmcBody() {
  return { company_name: DEFAULTS.dmcName, categories: ['dmc'] };
}

// ── candidate tours ─────────────────────────────────────────────────────────────────────────────────────────────────

/**
 * First pass over the catalogue rows (GET /booking/catalog/trip-plans items): a trip plan row exists, the tour has a
 * number of days, it is not the contract tour, and its operating DMC is unset or synthetic and not the contract
 * tour's (a real DMC is never replaced). Ranked: a synthetic DMC already set, then not sellable, then shorter tours.
 */
function prefilter(rows, { contractTour, excluded }) {
  const out = [];
  for (const r of rows || []) {
    if (!r || !r.source_id || r.source_id === contractTour || !r.plan_id) continue;
    if (!(Number(r.duration_days) >= 1)) continue;
    const sup = r.supplier ? E2E.planSupplierOf(r.supplier) : null;
    if (sup && (!isMarked(sup.name) || isExcluded(sup, excluded))) continue;
    out.push(r);
  }
  const rank = (r) => [r.supplier ? 0 : 1, r.sellable ? 1 : 0, Number(r.duration_days)];
  return out.sort((a, b) => {
    const x = rank(a);
    const y = rank(b);
    return x[0] - y[0] || x[1] - y[1] || x[2] - y[2] || String(a.source_id).localeCompare(String(b.source_id));
  });
}

/** True when an inclusive ISO window [from, to] covers [need.from, need.to]. */
const covers = (v, need) => !!v && !!v.travel_from && !!v.travel_to && String(v.travel_from) <= need.from && String(v.travel_to) >= need.to;

/**
 * The tour's price versions (GET …/price-versions items) against the b2b-e2e need:
 * { state: 'published' | 'pending' | 'blocked' | 'none', version } — published: a published version covers the
 * trip; pending: the maker's own version covering it waits for approval; blocked: someone else's pending version
 * overlaps the window the fixture writes (a submit would be refused 409 pending_exists).
 */
function versionState(items, { makerId, need, write }) {
  const list = items || [];
  const published = list.find((v) => v.status === 'published' && covers(v, need));
  if (published) return { state: 'published', version: published };
  const pending = list.filter((v) => v.status === 'pending');
  const mine = pending.find((v) => sameId(personId(v.created_by), makerId) && covers(v, need));
  if (mine) return { state: 'pending', version: mine };
  const overlap = pending.find((v) => String(v.travel_from) <= write.to && String(v.travel_to) >= write.from);
  if (overlap) return { state: 'blocked', version: overlap };
  return { state: 'none', version: null };
}

/** Future fixed departures (not cancelled, starting after `today`) of GET …/departures. */
const futureDepartures = (deps, today) => ((deps && deps.items) || []).filter((d) => d && d.status !== 'cancelled' && String(d.start_date) > today);

/**
 * The full check of one candidate: { ok, problems, notes, versions }. A hand-priced tour has no components (a tour
 * with components is priced, and asked, from its component suppliers), no fixed departures (FIT, PR-33 rule R1) and no
 * other person's version waiting on the window.
 */
function judge(row, { components, departures, versions, today, makerId }) {
  const w = windows(today);
  const problems = [];
  const notes = [];
  const comps = (components && components.items) || [];
  if (comps.length) problems.push(`${comps.length} component(s): priced and asked from supply, not by hand`);
  const deps = futureDepartures(departures, today);
  if (deps.length) problems.push(`${deps.length} fixed departure(s): not a FIT tour`);
  const vs = versionState(versions && versions.items, { makerId, need: w.need, write: w.write });
  if (vs.state === 'blocked') problems.push(`version ${vs.version.version_no} of another person waits for approval on these dates`);
  if (vs.state === 'published') notes.push(`version ${vs.version.version_no} is published and covers the trip`);
  if (vs.state === 'pending') notes.push(`version ${vs.version.version_no} (the maker's) waits for approval`);
  const sup = row.supplier ? E2E.planSupplierOf(row.supplier) : null;
  notes.push(sup ? `operating DMC ${sup.code}` : 'no operating DMC yet');
  notes.push(row.sellable ? 'sellable' : 'not sellable yet');
  return { ok: !problems.length, problems, notes, versions: vs };
}

// ── the price setup workbook ────────────────────────────────────────────────────────────────────────────────────────

/**
 * The sheets of the workbook the maker imports (AA-Booking app/catalog/price_import.py): Tours (the tour's operating
 * DMC; Sellable left empty = unchanged) and, when `withPrices`, Prices (b2b, USD, the write window or `window`, one
 * traveller and two or more, invented round amounts). No Components, Departures or meeting rows (the E2E rules refuse them).
 */
function workbookSheets({ tourKey, dmcCode, today, withPrices = true, window = null }) {
  if (!UUID.test(String(tourKey || ''))) throw new Error('the tour key is not a UUID');
  if (!/^(?:SUP|TEST)-\d+$/.test(String(dmcCode || ''))) throw new Error('the DMC code is not a supplier code');
  const w = window || windows(today).write;
  if (!ISO.test(w.from) || !ISO.test(w.to) || w.from > w.to) throw new Error('the price window is not two ISO dates in order');
  const a = DEFAULTS.amounts;
  const sheets = [{ name: 'Tours', rows: [['Tour key', 'Supplier code'], [tourKey, dmcCode]] }];
  if (withPrices) {
    sheets.push({ name: 'Prices', rows: [
      ['Tour key', 'Channel', 'Valid from', 'Valid to', 'Pax min', 'Pax max', 'Currency', 'Price per person', 'Single supplement'],
      [tourKey, 'b2b', w.from, w.to, '1', '1', 'USD', a.solo, null],
      [tourKey, 'b2b', w.from, w.to, '2', null, 'USD', a.group, a.singleSupplement],
    ] });
  }
  return sheets;
}

/** The import's verdict: 422 problems listed, the draft made for the tour. */
function importOutcome(status, data, tourKey) {
  if (status === 422) {
    // Booking's ServiceError body: { detail: "price_import_invalid", message, errors: [{ sheet, row, column, code, message }] }
    const problems = (data && (data.errors || data.problems)) || [];
    const lines = (Array.isArray(problems) ? problems : []).slice(0, 10)
      .map((p) => [p.sheet, p.row && `row ${p.row}`, p.column, p.code, p.message].filter(Boolean).join(' '));
    return { ok: false, reason: `the workbook was refused (422): ${lines.join('; ') || E2E.redact(JSON.stringify(data).slice(0, 300))}` };
  }
  if (status === 403) return { ok: false, reason: `the import was refused (403 ${codeOf(data)}): ${status403(codeOf(data))}` };
  if (status >= 300) return { ok: false, reason: `the import answered ${status} ${codeOf(data)}`.trim() };
  const draft = ((data && data.price_drafts) || []).find((d) => d.tour_key === tourKey) || null;
  return { ok: true, draft };
}

function status403(code) {
  if (code === 'e2e_synthetic_only') return 'an agency that is not synthetic has a quote, hold or departure on this tour: pick another one';
  if (code === 'e2e_read_only') return 'the E2E pricing maker may not make this write (is the session the maker?)';
  if (code === 'e2e_not_allowed_here') return 'the E2E identities work on Dev only';
  return 'see the code';
}

/** The error code of a Booking answer ({ detail: { error } }, { error } or a string detail). */
function codeOf(data) {
  if (!data || typeof data !== 'object') return '';
  const d = data.detail;
  if (d && typeof d === 'object') return String(d.error || d.code || '');
  return String(data.error || (typeof d === 'string' ? d : '') || '');
}

// ── the contract DMC's cancellation tiers (AA-1416, --cancel-tiers) ───────────────────────────────────────────────

const TIER_MAX = 20; // technical-constant: Booking's MAX_TIERS (app/b2b/cancellation.py parse_tiers)
const TIER_MAX_DAYS = 730; // technical-constant: Booking's MAX_DAYS of a tier

/** A fee % as Booking prints it (two decimals, e.g. "40.00"), or null when it is not 0..100 with at most 2 decimals. */
function pctText(v) {
  const t = String(v === null || v === undefined ? '' : v).trim();
  if (!/^\d{1,3}(\.\d{1,2})?$/.test(t)) return null;
  const n = Number(t);
  if (!(n >= 0 && n <= 100)) return null;
  return n.toFixed(2);
}

/**
 * Booking's tier rules (app/b2b/cancellation.py parse_tiers) on a list of { min_days, fee_pct }: 1..20 tiers, whole
 * min_days 0..730, unique, one of them 0, fee 0..100 with at most 2 decimals, never lower as the day gets closer.
 * Returns the tiers sorted by min_days descending, fee_pct as "40.00" text (Booking's tiers_out shape).
 */
function checkTiers(list) {
  if (!Array.isArray(list) || list.length < 1 || list.length > TIER_MAX) throw new Error(`the tiers are 1 to ${TIER_MAX} min_days:fee_pct pairs`);
  const out = list.map((t) => {
    const days = t && t.min_days;
    if (!Number.isInteger(days) || days < 0 || days > TIER_MAX_DAYS) throw new Error(`a tier's min_days is a whole number 0 to ${TIER_MAX_DAYS}`);
    const pct = pctText(t.fee_pct);
    if (pct === null) throw new Error('a tier\'s fee_pct is a number 0 to 100 with at most 2 decimals');
    return { min_days: days, fee_pct: pct };
  }).sort((a, b) => b.min_days - a.min_days);
  if (new Set(out.map((t) => t.min_days)).size !== out.length) throw new Error('each min_days appears once');
  if (!out.some((t) => t.min_days === 0)) throw new Error('a tier with min_days 0 is required (a cancel on or after the service day)');
  for (let i = 1; i < out.length; i++) {
    if (Number(out[i - 1].fee_pct) > Number(out[i].fee_pct)) throw new Error('the fee must not fall as the service day gets closer');
  }
  return out;
}

/** --tiers "60:0,20:40,0:100" (min_days:fee_pct, comma separated) -> checkTiers' list. */
function parseTiers(text) {
  const parts = String(text || '').split(',').map((x) => x.trim()).filter(Boolean);
  if (!parts.length) throw new Error('--tiers needs min_days:fee_pct pairs, e.g. 60:0,20:40,0:100');
  return checkTiers(parts.map((p) => {
    const m = /^(\d{1,4}):(\d{1,3}(?:\.\d{1,2})?)$/.exec(p);
    if (!m) throw new Error(`--tiers: "${p}" is not min_days:fee_pct (e.g. 20:40)`);
    return { min_days: Number(m[1]), fee_pct: m[2] };
  }));
}

/** One comparable text of a tier list ("60:0.00,20:40.00,0:100.00"), or '' for none or a list Booking would refuse. */
function tiersKey(list) {
  if (!Array.isArray(list) || !list.length) return '';
  try {
    return checkTiers(list.map((t) => ({ min_days: t && t.min_days, fee_pct: t && t.fee_pct }))).map((t) => `${t.min_days}:${t.fee_pct}`).join(',');
  } catch {
    return '';
  }
}

/** The fee % for a cancel `daysBefore` the service under `tiers` (Booking's fee_pct_for), or null without tiers. */
function feePctFor(tiers, daysBefore) {
  if (!Array.isArray(tiers) || !tiers.length) return null;
  const d = Math.max(daysBefore, 0);
  const hit = tiers.filter((t) => t.min_days <= d).sort((a, b) => b.min_days - a.min_days)[0];
  return hit ? pctText(hit.fee_pct) : null;
}

const stamp = (v) => {
  const t = v ? Date.parse(String(v)) : NaN;
  return Number.isFinite(t) ? t : null;
};

/**
 * Booking's TIERS_SQL / dmc SUPPLIER_CONTRACT_SQL pick for one supplier and day: among its published contracts with
 * valid_from <= day <= valid_to (open end allowed), the newest published_at first (none last), then the greatest id
 * (app/supply/newest_contract.py NEWEST_CONTRACT_FIRST). `contracts` = GET /suppliers/<ref>/contracts items. Or null.
 */
function newestContractOn(contracts, day) {
  const live = (contracts || []).filter((k) => k && k.status === 'published' && dayOf(k.valid_from) && dayOf(k.valid_from) <= day
    && (!k.valid_to || dayOf(k.valid_to) >= day));
  live.sort((a, b) => {
    const x = stamp(a.published_at);
    const y = stamp(b.published_at);
    if (x !== y) return x === null ? 1 : y === null ? -1 : y - x;
    return String(b.id || '').toLowerCase().localeCompare(String(a.id || '').toLowerCase());
  });
  return live[0] || null;
}

/** The ISO dates from..to inclusive. */
function daysOf(window) {
  const out = [];
  for (let d = window.from; d <= window.to; d = addDays(d, 1)) out.push(d);
  return out;
}

/** The --cancel-tiers window and read-back day (ICT): { window: { from, to }, walkDay }. */
function tiersWindow(today) {
  return { window: { from: addDays(today, DEFAULTS.cancelFromDays), to: addDays(today, DEFAULTS.cancelToDays) },
    walkDay: addDays(today, DEFAULTS.cancelWalkDays) };
}

/**
 * Which contract answers each date of `window` (newestContractOn): { byDay: [{ day, id }], ids: [distinct ids], gaps:
 * [{ from, to }] (dates no published contract covers) }.
 */
function contractsByDay(contracts, window) {
  const byDay = daysOf(window).map((day) => ({ day, id: (newestContractOn(contracts, day) || {}).id || null }));
  const ids = [...new Set(byDay.map((d) => d.id).filter(Boolean))];
  const gaps = [];
  for (const d of byDay) {
    if (d.id) continue;
    const last = gaps[gaps.length - 1];
    if (last && addDays(last.to, 1) === d.day) last.to = d.day;
    else gaps.push({ from: d.day, to: d.day });
  }
  return { byDay, ids, gaps };
}

/**
 * The cancel-tiers guard (checked before the first write and again before the publish): the supplier reads SYNTHETIC
 * the way Booking's E2E rules read it (its name starts with the mark AND the E2E pricing maker created it, AA-Booking
 * app/auth/e2e_staff.py SUPPLIER_SYNTHETIC_SQL), it is active (a contract of an inactive supplier is never published),
 * and every contract named belongs to it. Returns the problems ([] = pass).
 */
function tiersGuard({ supplier, makerId, contracts = [] }) {
  const problems = [];
  if (!supplier || !supplier.id) return ['the supplier was not found'];
  if (!isMarked(supplier.company_name)) problems.push(`${supplier.code} is not synthetic (its name does not start with ${MARK}): never written by this tool`);
  if (!sameId(personId(supplier.created_by), makerId)) problems.push(`${supplier.code} was not made by the E2E pricing maker: Booking does not count it synthetic`);
  if (supplier.status !== 'active') problems.push(`${supplier.code} is ${supplier.status || 'not active'}`);
  for (const k of contracts) {
    if (!k || !sameId(k.supplier_id, supplier.id)) problems.push(`contract ${(k && k.id) || '?'} does not belong to ${supplier.code}`);
  }
  return problems;
}

const TERM_FIELDS = ['cancellation_tiers', 'deposit_pct', 'deposit_due_days', 'balance_due_days_before', 'credit_days_after', 'child_pct'];

/** The full terms body (PUT /contracts/<id>/terms, every field; a field left out is cleared) = `base` with `tiers`. */
function termsWithTiers(base, tiers) {
  const out = {};
  for (const f of TERM_FIELDS) out[f] = base && base[f] !== undefined ? base[f] : null;
  out.cancellation_tiers = tiers.map((t) => ({ min_days: t.min_days, fee_pct: t.fee_pct }));
  return out;
}

/** One comparable text of a terms object (TERM_FIELDS, tiers normalized, % as two-decimal text). */
function termsKey(terms) {
  const t = terms || {};
  return TERM_FIELDS.map((f) => {
    if (f === 'cancellation_tiers') return tiersKey(t[f]);
    const v = t[f];
    if (v === null || v === undefined) return '';
    return /_pct$/.test(f) ? (pctText(v) || String(v)) : String(v);
  }).join('|');
}

/** One comparable text of the DMC commercial rules (GET …/commercial-rules `rules`; null values dropped). */
function rulesKey(rules) {
  const r = rules || {};
  return Object.keys(r).filter((k) => r[k] !== null && r[k] !== undefined).sort().map((k) => `${k}=${String(r[k])}`).join('|');
}

/** The draft contract's create body (POST /suppliers/<ref>/contracts): the base's fields, its validity widened to the window. */
function draftBody(base, window) {
  const suffix = DEFAULTS.tiersTitleSuffix;
  const title = String(base.title || 'Contract').replace(/ \(cancellation tiers\)$/, '');
  const from = dayOf(base.valid_from) < window.from ? dayOf(base.valid_from) : window.from;
  const to = base.valid_to ? (dayOf(base.valid_to) > window.to ? dayOf(base.valid_to) : window.to) : null;
  const notes = [DEFAULTS.tiersNote, base.notes].filter(Boolean).join('\n\n').slice(0, 5000);
  const body = { title: `${title.slice(0, 200 - suffix.length)}${suffix}`, valid_from: from, valid_to: to, currency: base.currency, notes };
  for (const f of ['reference', 'payment_terms', 'cancellation_policy']) if (base[f]) body[f] = base[f];
  return body;
}

/**
 * What --cancel-tiers does (pure): `contracts` = the supplier's contracts, `termsOf` = { <contract id>: terms } of
 * the contracts that answer a date of the window, `tiers` = the wanted tiers.
 * { state, base, byDay, gaps, wrong, draft, body } — covered: every date's contract already has the tiers (nothing
 * to write); refused: no published contract on the walk day (nothing to copy); create: a new draft copy of `base`
 * (the walk day's contract) with the tiers; resume: `draft`, a draft of an earlier run (the copy's title and
 * validity, made by `ownerId`), is completed and published instead of a second one. `wrong` = the dates whose
 * contract lacks the tiers.
 */
function tiersPlan({ contracts, termsOf, tiers, window, walkDay, ownerId = null }) {
  const want = tiersKey(tiers);
  const { byDay, gaps } = contractsByDay(contracts, window);
  const has = (id) => !!id && tiersKey(((termsOf || {})[id] || {}).cancellation_tiers) === want;
  const wrong = byDay.filter((d) => !has(d.id)).map((d) => d.day);
  const base = newestContractOn(contracts, walkDay);
  if (!wrong.length) return { state: 'covered', base, byDay, gaps, wrong, draft: null, body: null, others: [] };
  if (!base) return { state: 'refused', base: null, byDay, gaps, wrong, draft: null, body: null, others: [] };
  const body = draftBody(base, window);
  const copies = (contracts || []).filter((k) => k && k.status === 'draft' && k.title === body.title
    && dayOf(k.valid_from) === body.valid_from && (dayOf(k.valid_to) || null) === body.valid_to);
  const draft = ownerId ? copies.find((k) => sameId(personId(k.created_by), ownerId)) || null : null;
  // copies made by someone else are never touched; without the owner's id (a dry run) a copy may still be the owner's
  const others = copies.filter((k) => k !== draft && (!ownerId || !sameId(personId(k.created_by), ownerId)));
  return { state: draft ? 'resume' : 'create', base, byDay, gaps, wrong, draft, body, others };
}

// ── writes ──────────────────────────────────────────────────────────────────────────────────────────────────────────

// The only writes the tool makes, through the Booking admin's BFF (/api/booking/<path>), each held to one identity
// and the modes that make it. The maker never approves; the checker only approves, and only in --price-window (a
// version of the late run's window, A10e-2). Reject, withdraw, sellable switches, commercial PUTs, workbench actions
// and supplier activation are never on it.
// --cancel-tiers (AA-1416): the E2E owner creates one draft contract for the pinned supplier and writes its terms and
// commercial rules (the pinned draft only); the E2E pricing checker publishes it (body exactly {"status":"published"},
// the pinned draft only). `pin` = the captured id must be in the caller's pins (the supplier or the contracts that
// passed the cancel-tiers guard); no pins, no such write.
const VERSION_ID = UUID.source.slice(1, -1);
const SUPPLIER_REF = `((?:SUP|TEST)-\\d{1,12}|${VERSION_ID})`;
const isPublishBody = (b) => !!b && typeof b === 'object' && !Array.isArray(b) && Object.keys(b).length === 1 && b.status === 'published';
const WRITES = Object.freeze([
  { name: 'supplier-create', who: 'maker', modes: ['apply'], method: 'POST', re: /^suppliers$/ },
  { name: 'price-import', who: 'maker', modes: ['apply', 'price-window'], method: 'POST', re: /^catalog\/price-import\?dry_run=(true|false)$/ },
  { name: 'version-submit', who: 'maker', modes: ['apply', 'price-window'], method: 'POST', re: new RegExp(`^catalog/price-versions/${VERSION_ID}/submit$`, 'i') },
  { name: 'version-approve', who: 'checker', modes: ['price-window'], method: 'POST', re: new RegExp(`^catalog/price-versions/${VERSION_ID}/approve$`, 'i') },
  { name: 'contract-create', who: 'owner', modes: ['cancel-tiers'], method: 'POST', re: new RegExp(`^suppliers/${SUPPLIER_REF}/contracts$`, 'i'), pin: 'suppliers' },
  { name: 'contract-terms', who: 'owner', modes: ['cancel-tiers'], method: 'PUT', re: new RegExp(`^contracts/(${VERSION_ID})/terms$`, 'i'), pin: 'contracts' },
  { name: 'contract-rules', who: 'owner', modes: ['cancel-tiers'], method: 'PUT', re: new RegExp(`^contracts/(${VERSION_ID})/commercial-rules$`, 'i'), pin: 'contracts' },
  { name: 'contract-publish', who: 'checker', modes: ['cancel-tiers'], method: 'PATCH', re: new RegExp(`^contracts/(${VERSION_ID})$`, 'i'), pin: 'contracts', body: isPublishBody },
]);

/** Empty pins (the ids a pinned write may name), shared by the tool's call() and the browser route guards. */
const newPins = () => ({ suppliers: new Set(), contracts: new Set() });

/**
 * Throws unless (method, path) is one of WRITES for that identity (`who`: maker | checker | owner) and mode (a read
 * passes); a pinned rule also needs its captured id in `pins`, a rule with a body check the exact `body`. Returns the
 * rule name or 'read'. --plan and a --dry-run make no write at all (the caller passes mode 'plan').
 */
function assertWrite(method, p, { who = 'maker', mode = 'apply', pins = null, body } = {}) {
  const m = String(method || '').toUpperCase();
  if (['GET', 'HEAD', 'OPTIONS'].includes(m)) return 'read';
  const path = String(p || '');
  const rule = WRITES.find((w) => {
    if (w.method !== m || w.who !== who || !w.modes.includes(mode)) return false;
    const hit = w.re.exec(path);
    if (!hit) return false;
    if (w.pin && !(pins && pins[w.pin] && [...pins[w.pin]].some((x) => String(x).toLowerCase() === String(hit[1]).toLowerCase()))) return false;
    return !w.body || w.body(body);
  });
  if (!rule) throw new Error(`write refused by the fixture tool: ${m} /api/booking/${path.split('?')[0]} (${who}, ${mode})`);
  return rule.name;
}

// ── output ──────────────────────────────────────────────────────────────────────────────────────────────────────────

function handoff({ contractTour, handTour }) {
  return { contract_tour: contractTour, hand_tour: handTour };
}

/**
 * The tech lead's steps after --apply, one value per field. `booking` = the Booking admin origin.
 * Each: { step, url, check: [...], click }.
 */
function techLeadSteps({ booking, tourKey, dmc, version, sellable, today }) {
  const w = windows(today).write;
  const a = DEFAULTS.amounts;
  const steps = [];
  if (dmc && dmc.status === 'pending') {
    steps.push({ step: 'Activate the synthetic DMC (a second person; the maker may not)', url: `${booking}/suppliers/${dmc.id}`,
      check: [`Code: ${dmc.code}`, `Name: ${dmc.name}`, 'Status: Pending'], click: 'Activate, then confirm; then run --apply again' });
    return steps;
  }
  if (version && version.status === 'pending') {
    steps.push({ step: 'Approve the hand price version', url: `${booking}/pricing/workbench?tour=${encodeURIComponent(tourKey)}&tab=versions`,
      check: [`Version: ${version.version_no} (Waiting for approval, made by the E2E pricing maker)`,
        `Travel dates: ${w.from} to ${w.to}`, 'Rows: 2, channel b2b, USD',
        `Pax 1: ${a.solo} per person`, `Pax 2+: ${a.group} per person, single supplement ${a.singleSupplement}`,
        `Operating DMC of the tour: ${dmc ? dmc.code : '?'}`],
      click: 'Approve' });
  }
  if (!sellable) {
    steps.push({ step: 'Make the tour sellable (after the approval)', url: `${booking}/catalog/trip-plans/${encodeURIComponent(tourKey)}`,
      check: ['Badge: Not for sale', `Operating DMC: ${dmc ? dmc.code : '?'}`], click: 'Make sellable, then confirm in the dialog' });
  }
  return steps;
}

function renderSteps(steps) {
  if (!steps.length) return ['tech lead: nothing to do (version published, tour sellable)'];
  const out = ['tech lead steps:'];
  steps.forEach((s, i) => {
    out.push(`  ${i + 1}. ${s.step}`);
    out.push(`     open:  ${s.url}`);
    for (const c of s.check) out.push(`     check: ${c}`);
    out.push(`     click: ${s.click}`);
  });
  return out;
}

module.exports = {
  DEFAULTS, USAGE, MODES, parseArgs, todayIct, windows, lateWindow, uncovered, pricedSpans, latePlan, lateTourCheck,
  approveBody, isMarked, excludedDmcs, synthDmcs, pickDmc, newDmcBody,
  prefilter, covers, versionState, futureDepartures, judge, workbookSheets, importOutcome, codeOf, WRITES, assertWrite,
  newPins, handoff, techLeadSteps, renderSteps,
  parseTiers, checkTiers, tiersKey, feePctFor, newestContractOn, tiersWindow, contractsByDay, tiersGuard, termsWithTiers,
  termsKey, rulesKey, draftBody, tiersPlan,
};
