// Pure parts of the B2B booking pipeline rehearsal (AA-1355, tools/uat/b2b-e2e.cjs): arguments, the synthetic guards,
// the supplier request checks, the leak walkers over the agency-facing JSON, the final price ("same margin") check, the
// per-booking deposit invoice pick, the write allow-list and the report. No browser, no network, no AWS: unit tests in
// tools/uat/tests/b2b-e2e.test.cjs. Every name and amount the tests use is invented.
'use strict';

const UUID_SRC = '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}';
const UUID = new RegExp(`^${UUID_SRC}$`, 'i');
const TOUR_ID = /^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$/;
// Booking marks every synthetic supply record by its name (AA-Booking app/auth/e2e_staff_bodies.py
// SYNTHETIC_SUPPLY_MARK): the E2E staff may answer only for those suppliers, and this run asks no one else.
const SYNTHETIC_SUPPLY_MARK = 'SYNTHETIC';
// The E2E mail domain (root ADR 0006a A10): an address there never reaches a supplier, and on Dev every supplier request
// mail goes to the staff notify inbox anyway. --set-synthetic-dmc-email gives a synthetic DMC one, so Booking issues
// the request mail and its DMC link (a DMC with no address gets mail_status no_email and no link; AA-1411).
const E2E_MAIL_DOMAIN = 'e2e-mail.lumiguides.it.com';
const E2E_MAIL = /^[a-z0-9][a-z0-9._+-]{0,63}@e2e-mail\.lumiguides\.it\.com$/;
// Booking gives a test supplier a TEST- code and a real one SUP- (AA-1489, bk-115).
const SUPPLIER_CODE_SRC = '(?:SUP|TEST)-\\d{3,12}';
// The synthetic rehearsal agency (root docs/ops/runbooks/pilot-rehearsal.md, Fixtures; lib/rehearsal-admin.cjs).
const AGENCY = Object.freeze({ slug: 'pilot-rehearsal-01', name: 'E2E Pilot Rehearsal Travel', id: '41ea21ee-77ee-5474-bd6d-aa738d2da990' });
// The run's test parameters (not product settings: what this rehearsal records, never what the app enforces).
const DEFAULTS = Object.freeze({
  daysAhead: 120, // technical-constant: the trip starts this far out, so the deposit invoice is not a late "full" one
  // AA-1361 (S307): --days-ahead may go down to minDaysAhead; a run that starts before lateBelowDays (the AA default
  // terms' balance days, AA-Booking bk-041: 30) is a late booking: Booking issues ONE full invoice, no deposit.
  minDaysAhead: 14, // technical-constant: the shortest trip lead time the rehearsal plans (hold and answer windows fit)
  lateBelowDays: 30, // technical-constant: the AA default balance days the rehearsal's synthetic tours are billed on
  adults: 2,
  newNetPct: 20, // technical-constant: the "confirmed at a new net" answer is the request's priced net + 20 %
  sellMarkupPct: 25, // technical-constant: the agency's client price over AA's price in this rehearsal
  phoneTries: 4, // technical-constant: invented phones tried when the CRM already knows one (409 duplicate_traveler)
  staff: 'booking-staff', // the Booking E2E staff writer that records the supplier answers (root ADR 0006a A10e)
  finance: 'booking-maker', // the Booking E2E finance reader of the agency invoices (agency_billing.read)
  owner: 'crm-rehearsal', // the agency owner (lib/signin.cjs)
  // AA-1362 step 10, the supplier payout gate (root ADR 0006a A10e-6 and A10h; lib/signin.cjs identities):
  billMaker: 'booking-pricing-maker', // enters the synthetic supplier's bill on the synthetic agency's case
  billChecker: 'booking-pricing-checker', // approves that bill (the second person)
  payer: 'booking-owner', // the Dev-only E2E administrator: Generate, the payout attempt, the cleanup of both
  billDueDays: 14, // technical-constant: the synthetic bill's due date after its issue day (the E2E body names one)
  // technical-constant: the payout attempt names a paid-on day this far ahead. Booking checks the payout gate before
  // the day (no payout dated more than a day ahead), so a gate that wrongly let it through still records nothing.
  payoutProbeDaysAhead: 30,
});
const STAFF_IDENTITIES = ['booking-staff', 'booking-maker', 'booking-checker'];
const MODES = ['--run', '--check', '--cleanup'];

const USAGE = [
  'usage: node tools/uat/b2b-e2e.cjs --run|--check|--cleanup [--contract-tour <id>] [--hand-tour <id>]',
  '       [--days-ahead <n>] [--staff <identity>] [--finance <identity>] [--out <dir>] [--skip-egress-check]',
  '       [--set-synthetic-dmc-email]   (or env AA1411_DMC_EMAIL=1: the two DMCs get an e2e-mail address first)',
  '       [--keep-case]   (with --run only: stop after step 9, keep the confirmed case for a walk; --cleanup later)',
  '       [--crm-trip <uuid> --lead-email <x@y.invalid>]   (with --run only: take over the trip a TripPlanner lead made)',
  '       [--tour <id> --tour <id>]   (the contract tour, then the hand-priced tour; instead of the two flags above)',
  '  every tour must be a SYNTHETIC plan or a plan of the pilot rehearsal set that nothing blocks (AA-1467)',
  '  tours: env UAT_B2B_CONTRACT_TOUR / UAT_B2B_HAND_TOUR or tools/uat/work/b2b-e2e/handoff.json',
  '         { "contract_tour": "<id>", "hand_tour": "<id>" }',
].join('\n');

function parseArgs(argv, env = process.env, handoff = {}) {
  const out = { mode: null, contractTour: null, handTour: null, daysAhead: DEFAULTS.daysAhead, staff: DEFAULTS.staff,
    finance: DEFAULTS.finance, out: null, skipEgress: false, dmcEmail: false, keepCase: false, crmTrip: null, leadEmail: null };
  const tours = []; // --tour (AA-1467): the contract tour, then the hand-priced tour
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const val = () => {
      if (i + 1 >= argv.length) throw new Error(`${a} needs a value`);
      return argv[++i];
    };
    if (MODES.includes(a)) {
      if (out.mode) throw new Error(`one mode only (${MODES.join(', ')})`);
      out.mode = a.slice(2);
    } else if (a === '--contract-tour') out.contractTour = val().trim();
    else if (a === '--hand-tour') out.handTour = val().trim();
    else if (a === '--days-ahead') out.daysAhead = Number(val());
    else if (a === '--staff') out.staff = val();
    else if (a === '--finance') out.finance = val();
    else if (a === '--out') out.out = val();
    else if (a === '--skip-egress-check') out.skipEgress = true;
    else if (a === '--set-synthetic-dmc-email') out.dmcEmail = true;
    else if (a === '--keep-case') out.keepCase = true;
    else if (a === '--crm-trip') out.crmTrip = val().trim().toLowerCase();
    else if (a === '--lead-email') out.leadEmail = val().trim().toLowerCase();
    else if (a === '--tour') tours.push(val().trim());
    else throw new Error(`unknown argument ${a}\n${USAGE}`);
  }
  if (!out.mode) throw new Error(USAGE);
  // the AA-1411 link proof (its script sets this env) asks for the same step
  if (String(env.AA1411_DMC_EMAIL || '') === '1') out.dmcEmail = true;
  if (out.dmcEmail && out.mode === 'cleanup') throw new Error('--set-synthetic-dmc-email goes with --run or --check');
  // AA-1416 (S313): --keep-case keeps a run's confirmed case for a later walk; only a --run makes one, and a --cleanup
  // or a --check that kept something would contradict itself.
  if (out.keepCase && out.mode !== 'run') throw new Error(`--keep-case goes with --run only (not --${out.mode}): a later --cleanup cleans the kept case`);
  // AA-1443 (S325, GL-28): the run starts from the trip a planner lead made in the CRM, instead of making a client.
  if (out.crmTrip || out.leadEmail) {
    if (out.mode !== 'run') throw new Error('--crm-trip goes with --run only');
    if (!out.crmTrip || !out.leadEmail) throw new Error('--crm-trip and --lead-email go together');
    if (!new RegExp(`^${UUID_SRC}$`).test(out.crmTrip)) throw new Error('--crm-trip is not a trip id');
    if (!inventedAddress(out.leadEmail)) throw new Error('--lead-email must be an invented address on .invalid');
  }
  if (tours.length) {
    if (tours.length !== 2) throw new Error(`--tour goes twice: the contract tour, then the hand-priced tour\n${USAGE}`);
    if (out.contractTour || out.handTour) throw new Error('--tour replaces --contract-tour and --hand-tour: use one form');
    [out.contractTour, out.handTour] = tours;
  }
  out.contractTour = out.contractTour || String(env.UAT_B2B_CONTRACT_TOUR || handoff.contract_tour || '').trim() || null;
  out.handTour = out.handTour || String(env.UAT_B2B_HAND_TOUR || handoff.hand_tour || '').trim() || null;
  if (out.mode !== 'cleanup') {
    for (const [flag, v] of [['--contract-tour', out.contractTour], ['--hand-tour', out.handTour]]) {
      if (!v) throw new Error(`${flag} is required (a tour the synthetic agency can quote; see the usage)\n${USAGE}`);
      if (!TOUR_ID.test(v)) throw new Error(`${flag} is not a tour id`);
    }
    if (out.contractTour === out.handTour) throw new Error('--contract-tour and --hand-tour must be two different tours');
  }
  if (!(Number.isInteger(out.daysAhead) && out.daysAhead >= DEFAULTS.minDaysAhead && out.daysAhead <= 330)) {
    throw new Error(`--days-ahead must be a whole number of days between ${DEFAULTS.minDaysAhead} and 330`);
  }
  for (const [flag, v] of [['--staff', out.staff], ['--finance', out.finance]]) {
    if (!STAFF_IDENTITIES.includes(v)) throw new Error(`${flag} must be one of ${STAFF_IDENTITIES.join(', ')}`);
  }
  return out;
}

// ── run identity and the invented traveller ─────────────────────────────────────────────────────────────────────────

/** yyyymmdd of a date in a time zone (the synthetic agency runs on Asia/Ho_Chi_Minh). */
function dayIn(date, tz = 'Asia/Ho_Chi_Minh') {
  return new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit' }).format(date);
}

/** The next run tag after `prev` ("b2b20261205-1", "b2b20261205-2", ...). */
function nextRun(prev, now = new Date()) {
  const day = dayIn(now).replace(/-/g, '');
  const m = /^b2b(\d{8})-(\d+)$/.exec(String(prev || ''));
  const n = m && m[1] === day ? Number(m[2]) + 1 : 1;
  return `b2b${day}-${n}`;
}

// Ofcom reserves the London numbers 020 7946 0000-0999 for drama: they reach nobody, and the CRM's phone check
// (libphonenumber is_valid_number) accepts them, unlike the 07700 900xxx drama mobiles.
const INVENTED_PHONE = /^\+442079460\d{3}$/;

/**
 * The invented lead of one run: a name nobody has, an address on the reserved .invalid domain and a drama phone
 * number (`seq` picks one of the 1000; the CRM refuses a phone or an address it already knows (409
 * duplicate_traveler), so each run takes the next and a refused create tries the one after).
 */
function traveller(run, seq = 0) {
  const n = ((Math.trunc(Number(seq) || 0) % 1000) + 1000) % 1000;
  // the index is in the address too: a state lost on the same day repeats the run tag, and a known address is a
  // duplicate as well
  const k = String(n).padStart(3, '0');
  return { name: `E2E Pipeline Lead ${run}`, email: `pipeline-lead.${run}.${k}@example.invalid`, phone: `+442079460${k}` };
}

/** True for one of the drama phone numbers traveller() hands out. */
function inventedPhone(phone) {
  return INVENTED_PHONE.test(String(phone || ''));
}

/** The first phone index of a run: the next after the last one used, or (no state kept) one derived from the run tag. */
function phoneSeed(prevSeq, run) {
  if (Number.isInteger(prevSeq) && prevSeq >= 0) return prevSeq % 1000;
  let h = 2166136261;
  for (const ch of String(run || '')) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0;
  return h % 1000;
}

/** True for one e-mail address on a domain that never reaches a person (*.invalid). */
function inventedAddress(addr) {
  const m = /^[^@\s]+@([^@\s]+)$/.exec(String(addr || '').trim().toLowerCase());
  return !!m && /(^|\.)invalid$/.test(m[1]);
}

/**
 * May the run take over this trip (GET /bff/trips/<id>)? It must be a TripPlanner lead still at Inquiry, on no other
 * owner, with one traveller: the lead whose address the exact-address search answered (`foundIds`). Returns
 * { ok, reason, lead, adults }.
 */
function plannerTripCheck(detail, { memberId, foundIds }) {
  const no = (reason) => ({ ok: false, reason, lead: null, adults: null });
  const trip = (detail && detail.trip) || null;
  const party = (detail && detail.party) || [];
  if (!trip) return no('the trip could not be read');
  if (trip.lead_source !== 'tripplanner') return no(`the trip came from ${trip.lead_source || 'an unknown source'}, not from the trip planner`);
  if (trip.stage !== 'inquiry') return no(`the trip is at ${trip.stage}, not at inquiry`);
  if (trip.owner_member_id && trip.owner_member_id !== memberId) return no('the trip belongs to another member');
  if (party.length !== 1) return no(`the trip has ${party.length} travellers, not one`);
  const lead = party[0];
  if (!lead.traveler_id || !(foundIds || []).includes(lead.traveler_id)) return no('the lead does not have the given address');
  if (!(Number(trip.party_adults) >= 1)) return no('the trip has no number of adults');
  return { ok: true, reason: null, lead, adults: Number(trip.party_adults) };
}

/** ISO date `n` days after `iso` (UTC arithmetic on a calendar date). */
function addDays(iso, n) {
  const d = new Date(`${iso}T12:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

/**
 * The trip plan: the contract-priced tour from day 1, the hand-priced tour the day after it ends.
 * { start, end, contractDay: 1, handDay, days } (days = the trip's day count).
 */
function tripPlan(todayIso, daysAhead, contractDays, handDays) {
  if (!(contractDays >= 1 && handDays >= 1)) throw new Error('a tour without a number of days cannot be planned');
  const start = addDays(todayIso, daysAhead);
  const days = contractDays + handDays;
  return { start, end: addDays(start, days - 1), contractDay: 1, handDay: contractDays + 1, days };
}

/**
 * The client's balance date the run writes on the proposal: 30 days before the start, or for a late run (that day
 * already passed) a week from today (S307, AA-1361 --days-ahead 14..29). YYYY-MM-DD.
 */
function balanceDueOn(todayIso, startIso) {
  const usual = addDays(startIso, -30);
  return usual > todayIso ? usual : addDays(todayIso, 7);
}

// ── synthetic guards ────────────────────────────────────────────────────────────────────────────────────────────────

const isSynthetic = (name) => typeof name === 'string' && name.trim().toUpperCase().startsWith(SYNTHETIC_SUPPLY_MARK);

/**
 * The AA product as the agency's CRM sees it (GET /bff/aa/products/<id>): FIT (no fixed departures), with a trip plan
 * component and a number of days. Returns { componentId, days, title } or throws the reason.
 */
function checkProduct(what, prod) {
  if (!prod || typeof prod !== 'object') throw new Error(`${what}: no AA product answer`);
  if (prod.has_fixed_departures) throw new Error(`${what}: the tour runs on fixed departures; this rehearsal needs a FIT tour (PR-33)`);
  const tp = (prod.components || []).find((c) => c && c.kind === 'trip_plan' && /^tp:/.test(String(c.component_id || '')));
  if (!tp) throw new Error(`${what}: the tour has no trip plan component`);
  const tour = prod.tour || {};
  const days = Number(tour.duration_days);
  if (!(days >= 1)) throw new Error(`${what}: the CRM's AA catalogue gives the tour no number of days`);
  return { componentId: tp.component_id, days, title: String(tour.title || '') };
}

/**
 * The name of a trip plan component (GET /booking/catalog/trip-plans/<id>/components item): its label without the
 * leading record code ("HTL-000002 SYNTHETIC Lodge · SYNTHETIC Double" -> "SYNTHETIC Lodge · SYNTHETIC Double").
 */
function componentName(c) {
  if (!c || typeof c !== 'object') return null;
  if (c.hotel_name || c.service_title) return c.hotel_name || c.service_title;
  return typeof c.label === 'string' ? c.label.replace(/^[A-Z]{3}-\d+\s+/, '') : null;
}

/** The ready DMC packages of a tour among GET /booking/services?q=<tour> rows (AA-1360: one service per DMC and tour). */
function packagesOf(services, tourId) {
  return ((services && services.items) || []).filter((x) => x && x.service_type === 'package' && x.source_id === tourId && x.status === 'active');
}

/**
 * A trip plan's supplier as { id, code, name }. Booking's trip plan read names it `company_name` ({ id, code,
 * company_name, status }, AA-Booking app/catalog/trip_plans.py _supplier); `name` is kept for older answers.
 */
function planSupplierOf(s) {
  if (!s || typeof s !== 'object') return null;
  const name = typeof s.company_name === 'string' ? s.company_name : typeof s.name === 'string' ? s.name : null;
  return { id: s.id || null, code: s.code || null, name, ...(s.status ? { status: s.status } : {}) };
}

/**
 * Booking's view of the tour's suppliers (staff reads: GET /booking/catalog/trip-plans/<id>, its /components and the
 * tour's DMC package services), before anything is asked. hand: the plan's operating DMC must be set and synthetic.
 * contract: the plan's supplier (if any), every hotel / service component and every DMC package must be synthetic,
 * and at least one must be known. Returns { ok, reason, supplier } (supplier: the DMC as { id, code, name }, or null
 * for a tour priced from several suppliers' components).
 */
function checkPlanSuppliers(kind, plan, components, packages = []) {
  const planSupplier = plan && plan.supplier && typeof plan.supplier === 'object' ? planSupplierOf(plan.supplier) : null;
  if (kind === 'hand') {
    if (!planSupplier) return { ok: false, reason: 'the hand-priced tour has no operating DMC in Booking (trip plan supplier)', supplier: null };
    if (!isSynthetic(planSupplier.name)) return { ok: false, reason: `the hand-priced tour's DMC ${planSupplier.code || '?'} is not a synthetic supplier`, supplier: planSupplier };
    return { ok: true, reason: null, supplier: planSupplier };
  }
  const items = (components && components.items) || [];
  const named = items.map(componentName);
  if (named.some((n) => !isSynthetic(n))) {
    return { ok: false, reason: `the contract tour has ${named.filter((n) => !isSynthetic(n)).length} component(s) not on synthetic supply`, supplier: planSupplier };
  }
  const pkgs = (packages || []).map((x) => ({ id: x.supplier_id, code: x.supplier_code, name: x.supplier_name }));
  const bad = pkgs.find((x) => !isSynthetic(x.name));
  if (bad) return { ok: false, reason: `the contract tour's DMC package is from ${bad.code || '?'}, not a synthetic supplier`, supplier: bad };
  if (planSupplier && !isSynthetic(planSupplier.name)) return { ok: false, reason: `the contract tour's supplier ${planSupplier.code || '?'} is not synthetic`, supplier: planSupplier };
  if (!planSupplier && !items.length && !pkgs.length) return { ok: false, reason: 'the contract tour has neither components nor a DMC package in Booking', supplier: null };
  return { ok: true, reason: null, supplier: pkgs.length === 1 ? pkgs[0] : planSupplier };
}

// ── supplier requests ───────────────────────────────────────────────────────────────────────────────────────────────

const proposalRef = (pid) => `crm-proposal:${pid}`;

/** What a supplier request may still be while someone needs it (Booking's LIVE statuses). */
const LIVE_REQUEST = ['open', 'confirmed', 'confirmed_new_net'];
/** AA-1383 (bk-088): the reasons Booking cancels a request with when the agency's hold ends (released, ran out, the
 * booking cancelled); `staff_withdrawn` is the desk's (the cleanup's fallback). */
const HOLD_END_REASONS = ['hold_released', 'hold_expired', 'booking_cancelled'];

/**
 * The cleanup's view of one proposal's supplier requests (AA-1383): `live` = still open or confirmed (a staff withdraw is
 * the fallback for those), `byHoldEnd` / `byStaff` = the codes Booking cancelled when the hold ended / a staff member
 * withdrew. Rows from GET /supplier-requests?status=all&include_test=true.
 */
function requestEnds(rows, pid) {
  const mine = (rows || []).filter((r) => r && r.proposal_ref === proposalRef(pid));
  const cancelled = (why) => mine.filter((r) => r.status === 'cancelled' && why(r.cancel_reason)).map((r) => r.code);
  return {
    live: mine.filter((r) => LIVE_REQUEST.includes(r.status)),
    byHoldEnd: cancelled((c) => HOLD_END_REASONS.includes(c)),
    byStaff: cancelled((c) => c === 'staff_withdrawn'),
  };
}

/** The live (not cancelled) supplier requests of one proposal from GET /supplier-requests?status=all rows. */
function requestsFor(rows, pid) {
  return (rows || []).filter((r) => r && r.proposal_ref === proposalRef(pid) && r.status !== 'cancelled');
}

/**
 * The checks of step "supplier requests created": exactly one live request per supplier, every supplier synthetic,
 * each AA option asked, and the hand-priced tour's request asks nothing of the contract tour (its one new net could not
 * be split). `details` = { <code>: GET /supplier-requests/<code> }. Returns { problems, hand, contract } where hand is
 * the request of the hand option and contract the requests that ask the contract option.
 */
function checkRequests(srs, details, { contractOptionId, handOptionId }) {
  const problems = [];
  const bySupplier = new Map();
  for (const r of srs) bySupplier.set(r.supplier_id, (bySupplier.get(r.supplier_id) || 0) + 1);
  for (const [sid, n] of bySupplier) if (n > 1) problems.push(`supplier ${String(sid).slice(0, 8)} has ${n} live requests (expected exactly one per DMC)`);
  for (const r of srs) if (!isSynthetic(r.supplier_name)) problems.push(`request ${r.code} is for a supplier that is not synthetic`);
  const asks = (r, opt) => ((details[r.code] && details[r.code].items) || []).some((it) => it.line_ref === opt);
  const hand = srs.filter((r) => asks(r, handOptionId));
  const contract = srs.filter((r) => asks(r, contractOptionId));
  if (!srs.length) problems.push('no supplier request was created for the proposal');
  if (!contract.length) problems.push('no supplier request asks the contract-priced tour');
  if (hand.length !== 1) problems.push(`the hand-priced tour is asked by ${hand.length} request(s) (expected exactly one, to its DMC)`);
  if (hand.length === 1 && contract.some((r) => r.code === hand[0].code)) {
    problems.push(`${hand[0].code} asks both tours (same DMC): pick tours with different DMCs`);
  }
  return { problems, hand: hand[0] || null, contract };
}

/** The "confirmed at a new net" amount: the request's priced nets + pct %, rounded half up to cents, one currency. */
function newNet(items, pct = DEFAULTS.newNetPct) {
  const priced = (items || []).filter((it) => it.net_amount !== null && it.net_amount !== undefined);
  if (!priced.length || priced.length !== (items || []).length) throw new Error('the contract request has an item without a priced net');
  const currencies = [...new Set(priced.map((it) => String(it.net_currency || '').toUpperCase()))];
  if (currencies.length !== 1 || !/^[A-Z]{3}$/.test(currencies[0])) throw new Error('the contract request mixes currencies or has none');
  const cents = priced.reduce((s, it) => s + Math.round(Number(it.net_amount) * 100), 0);
  const raised = Math.round((cents * (100 + pct)) / 100);
  return { amount: (raised / 100).toFixed(2), currency: currencies[0], before: (cents / 100).toFixed(2) };
}

// ── leak walkers ────────────────────────────────────────────────────────────────────────────────────────────────────

/** Every leaf of a JSON value: [{ path, key, value }]. */
function leaves(value, path = '$', key = null, out = []) {
  if (Array.isArray(value)) value.forEach((v, i) => leaves(v, `${path}[${i}]`, key, out));
  else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) leaves(v, `${path}.${k}`, k, out);
  else out.push({ path, key, value });
  return out;
}

/** Every key of a JSON value with its path: [{ path, key }]. */
function keys(value, path = '$', out = []) {
  if (Array.isArray(value)) value.forEach((v, i) => keys(v, `${path}[${i}]`, out));
  else if (value && typeof value === 'object') {
    for (const [k, v] of Object.entries(value)) {
      out.push({ path: `${path}.${k}`, key: k });
      keys(v, `${path}.${k}`, out);
    }
  }
  return out;
}

// Booking-internal field names that never belong in an agency-facing answer (booking.b2b.v1: "never to the agency:
// a net, a margin or a supplier"). Agency-side names (the agency's own margin, its own suppliers) are not here.
const AGENCY_FORBIDDEN_KEYS = ['supplier_ref', 'supplier_code', 'new_net_amount', 'new_net_currency', 'net_cost_usd',
  'supplier_rate_ids', 'card_fee', 'terms_basis', 'first_quote_id', 'aa_margin', 'markup_pct'];
const MONEY = /^-?\d+\.\d{2,4}$/;
const MONEY_KEY = /(amount|price|total|net|sell|cost|deposit|balance|change)/i;

/** A leaf that carries a money value: a decimal string, or a number under a money-like key. */
function moneyOf(leaf) {
  if (typeof leaf.value === 'string' && MONEY.test(leaf.value.trim())) return Math.round(Number(leaf.value) * 100);
  if (typeof leaf.value === 'number' && Number.isFinite(leaf.value) && leaf.key && MONEY_KEY.test(leaf.key)) return Math.round(leaf.value * 100);
  return null;
}

/**
 * What an agency-facing payload must never carry, from the supplier side of this run: the suppliers' ids, names and
 * codes, the request codes, the supplier references typed in, and the supplier nets (asked and new). Amounts below
 * 1.00 are left out (too common to mean anything).
 */
function forbiddenFrom({ requests = [], details = {}, suppliers = [], refs = [] }) {
  const strings = new Set();
  const amounts = new Set();
  const add = (s) => { if (typeof s === 'string' && s.trim().length >= 4) strings.add(s.trim()); };
  const money = (v) => {
    if (v === null || v === undefined || v === '') return;
    const c = Math.round(Number(v) * 100);
    if (Number.isFinite(c) && c >= 100) amounts.add(c);
  };
  for (const r of requests) {
    add(r.supplier_id); add(r.supplier_name); add(r.code); add(r.supplier_ref); money(r.new_net_amount);
    for (const it of (details[r.code] && details[r.code].items) || []) money(it.net_amount);
  }
  for (const s of suppliers) if (s) { add(s.id); add(s.code); add(s.name); }
  for (const x of refs) add(x);
  return { strings: [...strings], amounts: [...amounts] };
}

/**
 * The supplier-side data found in one agency-facing payload: [{ path, kind }] (kind: key | text | amount). The value
 * itself is never returned (it may be a supplier's name): the path and the kind are enough to look it up.
 */
function findLeaks(payload, forbidden) {
  const found = [];
  for (const k of keys(payload)) if (AGENCY_FORBIDDEN_KEYS.includes(k.key)) found.push({ path: k.path, kind: 'key' });
  for (const leaf of leaves(payload)) {
    if (typeof leaf.value === 'string') {
      if (forbidden.strings.some((s) => leaf.value.includes(s))) found.push({ path: leaf.path, kind: 'text' });
    }
    const m = moneyOf(leaf);
    if (m !== null && forbidden.amounts.includes(m)) found.push({ path: leaf.path, kind: 'amount' });
  }
  return found;
}

/** findLeaks() over page text (a CRM or client screen): the strings only (amounts on screen are formatted). */
function findTextLeaks(text, forbidden) {
  return forbidden.strings.filter((s) => String(text || '').includes(s)).length;
}

/**
 * The traveller's identity in a supplier-side payload (a request, its items, the e-mail text, a voucher): [{ path }].
 * Matched case-insensitively on the name, the address and the address's local part, and on the phone's last ten
 * digits whatever its formatting ("+44 20 7946 0123", "020-7946-0123").
 */
function findIdentity(payload, person) {
  const needles = [person.name, person.email, String(person.email || '').split('@')[0], person.phone]
    .filter((s) => typeof s === 'string' && s.trim().length >= 4).map((s) => s.toLowerCase());
  const digits = String(person.phone || '').replace(/\D/g, '');
  const national = digits.length >= 10 ? digits.slice(-10) : null;
  return leaves(payload).filter((l) => typeof l.value === 'string'
    && (needles.some((n) => l.value.toLowerCase().includes(n)) || (national && l.value.replace(/\D/g, '').includes(national))))
    .map((l) => ({ path: l.path }));
}

// ── the final price ─────────────────────────────────────────────────────────────────────────────────────────────────

const cents = (v) => (v === null || v === undefined || v === '' ? null : Math.round(Number(v) * 100));

/**
 * AA's final price of the hold (GET /bff/proposals/<id>/aa-final-quote) against the provisional line prices the
 * builder showed: applied, higher, and the change is the contract line's price x pct % (same margin: each line keeps
 * its price / net ratio, AA-Booking app/b2b/final_quote.py), within the rounding of one line. When the provisional
 * total does not split into the two lines, only the direction and a change of at most pct % of the total are checked.
 * Returns { ok, problems, expected, mapped }.
 */
function checkFinal(view, { contractLine, handLine, pct = DEFAULTS.newNetPct }) {
  const problems = [];
  if (!view || view.status !== 'applied') problems.push(`final quote status ${view ? view.status : 'none'} (expected applied)`);
  if (view && view.direction !== 'higher') problems.push(`direction ${view ? view.direction : '-'} (expected higher)`);
  const total = cents(view && view.b2b_total);
  const first = cents(view && view.b2b_provisional_total);
  const change = cents(view && view.b2b_change);
  if (total === null || first === null || change === null) {
    problems.push('the final quote answer has no totals (owner read expected)');
    return { ok: false, problems, expected: null, mapped: false };
  }
  if (total - first !== change) problems.push('b2b_change is not b2b_total - b2b_provisional_total');
  const c = cents(contractLine);
  const h = cents(handLine);
  const mapped = c !== null && h !== null && Math.abs(c + h - first) <= 100;
  let expected = null;
  if (mapped) {
    expected = Math.round((c * pct) / 100);
    const tolerance = Math.max(100, Math.round(c * 0.005)); // technical-constant: one line rounded up (round_line)
    if (Math.abs(change - expected) > tolerance) {
      problems.push(`change ${(change / 100).toFixed(2)} is not the contract line x ${pct} % (${(expected / 100).toFixed(2)} +/- ${(tolerance / 100).toFixed(2)})`);
    }
  } else if (!(change > 0 && change <= Math.ceil((first * pct) / 100) + 100)) {
    problems.push(`change ${(change / 100).toFixed(2)} is outside (0, ${pct} % of the provisional total]`);
  }
  return { ok: !problems.length, problems, expected: expected === null ? null : (expected / 100).toFixed(2), mapped };
}

// ── the per-booking deposit invoice ─────────────────────────────────────────────────────────────────────────────────

/**
 * The per-booking deposit invoice of the booking among GET /booking/agency-invoices rows (null when none). `ids` = the
 * ids the agency side knows the booking by (its AA booking id, the hold id): an invoice matches on its booking id
 * (the trip case) or its source hold.
 */
function bookingInvoices(items, ids) {
  // the live (not void) per-booking invoices of the booking; a monthly draft line has no source hold
  const want = new Set((ids || []).filter(Boolean).map((x) => String(x).toLowerCase()));
  return (items || []).filter((i) => i && i.source_hold_id && i.status !== 'void'
    && (want.has(String(i.booking_id || '').toLowerCase()) || want.has(String(i.source_hold_id).toLowerCase())));
}

function pickDepositInvoice(items, ids) {
  return bookingInvoices(items, ids).find((i) => i.booking_role === 'deposit') || null;
}

/**
 * The error of a refused AA quote in step 2, with the fixture step that fixes it when it is the hand-priced tour's
 * (AA-1361: 422 aa_quote_refused when no published price list version covers the tour's day). Other errors unchanged.
 */
function quoteRefusedHint(message, kind, day) {
  const text = String(message || '');
  if (kind !== 'hand' || !text.includes('aa_quote_refused')) return text;
  return `${text}: the hand-priced tour has no published price on ${day}? `
    + 'run node tools/uat/b2b-fixture.cjs --price-window --dry-run, then without --dry-run (late runs: today+15..today+60)';
}

/** AA-1361 (S307): is a run that starts `daysAhead` days out a late booking (one full invoice, no deposit)? */
const lateRun = (daysAhead) => Number(daysAhead) < DEFAULTS.lateBelowDays;

/**
 * The per-booking invoice step 9 waits for: the deposit invoice, or for a late run the one full invoice. A late run
 * also refuses a deposit or a balance invoice next to it (the Linear "done when": ONE full invoice). A usual run that
 * finds only a full invoice stops the wait at once (S313: Booking counts a booking as late when its balance invoice
 * would be issued on the confirmation day, i.e. a departure inside the terms' balance days PLUS their invoice due
 * days, both settings; a --days-ahead 40 run got a full invoice while the rehearsal waited 300 s for a deposit).
 * Returns { invoice, problems } (invoice null = not there yet; problems = what is wrong with what is there).
 */
function pickBookingInvoice(items, ids, { late = false } = {}) {
  const mine = bookingInvoices(items, ids);
  if (!late) {
    const deposit = mine.find((i) => i.booking_role === 'deposit');
    if (deposit) return { invoice: deposit, problems: [] };
    const full = mine.find((i) => i.booking_role === 'full');
    if (!full) return { invoice: null, problems: [] };
    return { invoice: full, problems: [`Booking issued one full invoice ${full.number} (a late booking by its terms: `
      + 'the departure falls inside the balance days plus the invoice due days); run with a larger --days-ahead '
      + 'for a deposit, or with the late run\'s range for a full invoice'] };
  }
  const full = mine.filter((i) => i.booking_role === 'full');
  const split = mine.filter((i) => i.booking_role !== 'full').map((i) => `${i.booking_role} ${i.number}`);
  const problems = [];
  if (split.length) problems.push(`a late booking got ${split.join(', ')} (expected one full invoice only)`);
  if (full.length > 1) problems.push(`${full.length} full invoices (expected one)`);
  return { invoice: full[0] || (split.length ? mine[0] : null), problems };
}

/** The late run's extra check: the full invoice falls due before the departure (YYYY-MM-DD strings). */
function checkFullInvoice(inv, departure) {
  if (!inv) return ['no per-booking full invoice for the late booking'];
  const problems = [];
  if (inv.booking_role !== 'full') problems.push(`the invoice is a ${inv.booking_role || '?'} invoice (expected full)`);
  if (!inv.due_date || String(inv.due_date) >= String(departure)) problems.push(`due ${inv.due_date || '-'}, not before the departure ${departure}`);
  return problems;
}

/**
 * The B2B desk's Supplier requests tab narrowed to one request (S307): filter All, test data shown, and the tab's
 * search box (`q`, AA-Booking AA-1362) holding the request code, so the row is found among any number of test rows
 * instead of only on the first page (S306: ~58 rows, run b2b20261206-5).
 */
function deskUrl(bookingBase, code) {
  return `${bookingBase}/b2b-desk?tab=supplier-requests&requests=all&test=1&q=${encodeURIComponent(code)}`;
}

/**
 * The checks of a per-booking deposit invoice: issued, today (UTC or the ops day), terms from the DMC contract or
 * the AA default, a due date not before the issue day. Returns the problems ([] = fine).
 */
function checkInvoice(inv, todays) {
  if (!inv) return ['no per-booking deposit invoice for the booking'];
  const problems = [];
  if (inv.status !== 'issued' && inv.status !== 'paid') problems.push(`status ${inv.status} (expected issued)`);
  if (!todays.includes(String(inv.issued_on || ''))) problems.push(`issued on ${inv.issued_on || '-'} (expected today)`);
  const basis = inv.terms_basis || null;
  if (!basis || !['dmc', 'aa_default', 'mixed'].includes(basis.source) || !String(basis.label || '').trim()) {
    problems.push('the invoice names no terms (DMC contract or AA default)');
  }
  if (!inv.due_date || String(inv.due_date) < String(inv.issued_on || '')) problems.push('the due date is before the issue day');
  if (!/^AAT-\d{4}-\d{6}$/.test(String(inv.number || ''))) problems.push('the invoice has no tour settlement number');
  return problems;
}

// ── step 10: the supplier payout gate (AA-1362) ────────────────────────────────────────────────────────────────────

const LIVE_SUPPLIER_BOOKING = ['pending', 'requested', 'confirmed'];
const ZERO_DECIMAL = ['VND', 'JPY', 'KRW']; // AA-Booking app/b2b/cancellation.py ZERO_DECIMAL_CURRENCIES

/**
 * The supplier booking step 10 bills: among the case's bookings (GET /booking/trip-cases/<case>/supplier-bookings
 * items), the first live one of the first supplier in `supplierIds` (the contract tour's DMC, then the hand tour's),
 * a confirmed one before a requested one before a pending one. { supplierId, booking } or null.
 */
function pickBillable(bookings, supplierIds) {
  for (const sid of (supplierIds || []).filter(Boolean)) {
    const mine = (bookings || []).filter((b) => b && bookingSupplierId(b) === sid && LIVE_SUPPLIER_BOOKING.includes(b.status));
    if (!mine.length) continue;
    for (const st of ['confirmed', 'requested', 'pending']) {
      const b = mine.find((x) => x.status === st);
      if (b) return { supplierId: sid, booking: b };
    }
  }
  return null;
}

/**
 * The supplier of a supplier booking row. Booking answers `supplier: { id, code, name }` (AA-Booking
 * app/ops/supplier_bookings.py booking_out); S306 read `supplier_id`, which that answer never has, so the DMC's
 * booking Generate made was never found (run b2b20261206-5). `supplier_id` stays as a fallback.
 */
function bookingSupplierId(b) {
  return (b && b.supplier && typeof b.supplier === 'object' && b.supplier.id) || (b && b.supplier_id) || null;
}

/** Why no booking could be billed, from the case read: the bookings per supplier and status, the skip reasons. */
function whyNoBillable(caseRead) {
  const items = (caseRead && caseRead.items) || [];
  const skips = [...new Set(((caseRead && caseRead.unbooked_items) || []).map((x) => x && x.skip_reason).filter(Boolean))];
  const live = items.filter((b) => LIVE_SUPPLIER_BOOKING.includes(b.status)).length;
  return `${items.length} supplier booking(s), ${live} live, none of the run's DMCs${skips.length ? `; not booked: ${skips.join(', ')}` : ''}`;
}

/**
 * The bill body step 10 sends as the E2E pricing maker. It is exactly the shape Booking lets that identity send (root
 * ADR 0006a A10e-6, AA-Booking e2e_staff_bodies.bill_body_ok): a bill number marked SYNTHETIC, the trip case, issue
 * and due dates, one line, no notes and no bill kind (so the bill is "full": its payout waits for the agency's full
 * payment). The amount is the booking's net when the read showed it, else a token 1.
 */
function billBody({ run, supplierId, caseRef, line, today, dueDays = DEFAULTS.billDueDays }) {
  const currency = String((line && line.net_currency) || 'USD').trim().toUpperCase();
  const net = Number(line && line.net_amount);
  const zero = ZERO_DECIMAL.includes(currency);
  const amount = Number.isFinite(net) && net > 0 ? (zero ? String(Math.round(net)) : net.toFixed(2)) : (zero ? '1' : '1.00');
  return {
    supplier_id: supplierId,
    trip_case: caseRef,
    bill_number: `${SYNTHETIC_SUPPLY_MARK}-E2E-${run}`,
    currency,
    amount,
    issue_date: today,
    due_date: addDays(today, dueDays),
    lines: [{ supplier_booking_id: line.id, amount }],
  };
}

/** The payout attempt's body: the whole bill, by bank transfer, on a day Booking refuses after the gate (see DEFAULTS). */
function payoutProbe({ amount, today, aheadDays = DEFAULTS.payoutProbeDaysAhead }) {
  return { amount, method: 'bank_transfer', paid_on: addDays(today, aheadDays) };
}

/**
 * Step 10's verdict: the bill detail's gate (GET /booking/supplier-bills/<bill>, read by an administrator) says
 * blocked, agency balance unpaid, with the run's agency booking among its holds, Pay is off; and the payout attempt
 * was refused 409 with the same reason. `probe` = { status, code }. Returns { ok, problems }.
 */
function checkPayoutGate(detail, probe, want = 'agency_balance_unpaid') {
  const problems = [];
  const gate = detail && detail.payout_gate;
  if (!gate) {
    problems.push('the bill detail has no payout gate');
  } else {
    if (gate.state !== 'blocked') problems.push(`gate ${gate.state} (expected blocked)`);
    if (gate.reason !== want) problems.push(`gate reason ${gate.reason || '-'} (expected ${want})`);
    if (!Array.isArray(gate.holds) || !gate.holds.length) problems.push("the gate names no agency booking");
  }
  if (!(detail && detail.actions && detail.actions.pay === false)) problems.push('the bill still offers Pay');
  const st = probe ? probe.status : null;
  if (st === 409 && probe.code === want) return { ok: !problems.length, problems };
  if (st >= 200 && st < 300) problems.push('the payout attempt was RECORDED (the gate let it through; the cleanup voids it)');
  else if (st === 422 && probe.code === 'invalid_paid_on') problems.push('the gate let the payout attempt through (only its far paid-on day stopped it: nothing was paid)');
  else problems.push(`the payout attempt answered ${st === null ? 'nothing' : st} ${(probe && probe.code) || ''} (expected 409 ${want})`.trim());
  return { ok: false, problems };
}

/** The builder notice check (step 6): shown, and its live read says the price went up. */
function noticeVerdict(shown, state, where) {
  if (!shown) return { ok: false, detail: `no price update notice on ${where}` };
  return { ok: state === 'higher', detail: `${where} shows the price update notice (${state || 'no amounts read'})` };
}

// ── AA-1467: the tour scope, the DMC-name walk, the mail recipients, steps 11 to 14 ───────────────────────────────────

/**
 * The tour scope of a run (AA-1467): a tour is a SYNTHETIC plan (the supplier guard, checkPlanSuppliers, passed) or a
 * plan of the pilot rehearsal set (AA-1471, AA-Booking GET /booking/rehearsal-set, admin read) that nothing blocks.
 * A plan of the set that its fence still blocks (a real operating DMC, component, package or price version of someone
 * else) is refused even when its names read SYNTHETIC: a rehearsal booking never rides on a real price or supplier.
 * `set` = the rehearsal set answer ({ items: [{ plan_id, source_id, blocked_by, simulated_label }] }), null when it
 * could not be read (refused: fail closed). Returns { ok, scope: 'rehearsal_set' | 'synthetic', reason, simulated }.
 */
function tourScope(id, plan, set) {
  if (!set || !Array.isArray(set.items)) return { ok: false, scope: null, reason: 'the pilot rehearsal set could not be read', simulated: null };
  const planId = plan && typeof plan === 'object' ? plan.id : null;
  const item = set.items.find((x) => x && (x.source_id === id || (planId && x.plan_id === planId)));
  if (!item) return { ok: true, scope: 'synthetic', reason: null, simulated: (plan && plan.simulated_label) || null };
  const blocked = Array.isArray(item.blocked_by) ? item.blocked_by.filter(Boolean) : [];
  if (blocked.length) return { ok: false, scope: 'rehearsal_set', reason: `${id} is in the rehearsal set but blocked (${blocked.join(', ')})`, simulated: item.simulated_label || null };
  return { ok: true, scope: 'rehearsal_set', reason: null, simulated: item.simulated_label || null };
}

// A DMC name shorter than this is not searched for (too common to mean a leak); technical-constant of the walk.
const MIN_NAME_NEEDLE = 6;

/**
 * What the DMC-name walk looks for: each DMC name as it is, and without the SYNTHETIC mark ("SYNTHETIC Lantern DMC" ->
 * "Lantern DMC"), lower case, each at least MIN_NAME_NEEDLE characters. The bare mark alone is never a needle.
 */
function dmcNameNeedles(names) {
  const out = new Set();
  for (const n of names || []) {
    if (typeof n !== 'string') continue;
    const full = n.trim().replace(/\s+/g, ' ').toLowerCase();
    const bare = full.replace(new RegExp(`^${SYNTHETIC_SUPPLY_MARK.toLowerCase()}[\\s:_-]*`), '').trim();
    for (const s of [full, bare]) if (s.length >= MIN_NAME_NEEDLE && s !== SYNTHETIC_SUPPLY_MARK.toLowerCase()) out.add(s);
  }
  return [...out];
}

/** Every JSON leaf (keys included) of an agency-facing payload that carries a DMC name: [{ path }] (never the value). */
function findDmcNames(payload, needles) {
  if (!needles || !needles.length) return [];
  const found = [];
  const hit = (s) => needles.some((n) => s.replace(/\s+/g, ' ').toLowerCase().includes(n));
  for (const k of keys(payload)) if (hit(k.key)) found.push({ path: k.path });
  for (const leaf of leaves(payload)) if (typeof leaf.value === 'string' && hit(leaf.value)) found.push({ path: leaf.path });
  return found;
}

/** Every address a supplier's mail could go to: its contact e-mail and each role contact's (AA-Booking role_contacts). */
function supplierAddresses(s) {
  if (!s || typeof s !== 'object') return [];
  const out = [];
  if (typeof s.contact_email === 'string' && s.contact_email.trim()) out.push(s.contact_email.trim().toLowerCase());
  for (const c of Array.isArray(s.role_contacts) ? s.role_contacts : []) {
    if (c && typeof c.email === 'string' && c.email.trim()) out.push(c.email.trim().toLowerCase());
  }
  return [...new Set(out)];
}

// A supplier request e-mail that went out (AA-Booking supplier_requests.mail_status).
const MAIL_SENT = ['sent'];

/**
 * The mail-recipient rule of a rehearsal (AA-1467 scope 3): a DMC request, invoice or voucher mail of the run reaches
 * only a SYNTHETIC supplier or the non-prod staff inbox. `entries` = [{ what, supplier, mail_status, redirected, unread }]:
 * `supplier` = the supplier read ({ code, company_name | name, contact_email, role_contacts }) or null for a mail with
 * no supplier (an agency invoice); `redirected` true = Booking sent it to its staff inbox (STAFF_NOTIFY_EMAIL, outside
 * prod); `unread` true = the supplier's addresses could not be read (only its name is known). A problem: a supplier
 * that is not SYNTHETIC (whatever the mail did), or a mail that went out not redirected to an address off the E2E mail
 * domain or to addresses nobody could read. Returns { problems, mails, redirected }.
 */
function mailRecipientProblems(entries) {
  const problems = [];
  let mails = 0;
  let redirected = 0;
  for (const e of entries || []) {
    if (!e) continue;
    const s = e.supplier;
    const name = s ? (typeof s.company_name === 'string' ? s.company_name : s.name) : null;
    const code = (s && s.code) || '?';
    if (s && !isSynthetic(name)) problems.push(`${e.what}: supplier ${code} is not SYNTHETIC`);
    const sent = MAIL_SENT.includes(String(e.mail_status || ''));
    if (!sent) continue;
    mails += 1;
    if (e.redirected === true) {
      redirected += 1;
      continue;
    }
    const off = supplierAddresses(s).filter((a) => !E2E_MAIL.test(a));
    if (!s) problems.push(`${e.what}: a mail went out, not to the staff inbox, with no supplier to check`);
    else if (e.unread) problems.push(`${e.what}: a mail went out, not to the staff inbox, to ${code} whose addresses could not be read`);
    else if (off.length) problems.push(`${e.what}: a mail went out to ${code} at ${off.length} address(es) off ${E2E_MAIL_DOMAIN}`);
  }
  return { problems, mails, redirected };
}

/**
 * The preflight half of the mail rule: each of the run's DMCs (supplier reads) is SYNTHETIC and every address it has
 * is on the E2E mail domain (or it has none), so even a mail the Dev redirect missed reaches nobody real.
 */
function dmcContactProblems(suppliers) {
  const problems = [];
  for (const s of suppliers || []) {
    if (!s) continue;
    const name = typeof s.company_name === 'string' ? s.company_name : s.name;
    if (!isSynthetic(name)) problems.push(`${s.code || '?'} is not SYNTHETIC`);
    const off = supplierAddresses(s).filter((a) => !E2E_MAIL.test(a));
    if (off.length) problems.push(`${s.code || '?'} has ${off.length} address(es) off ${E2E_MAIL_DOMAIN}`);
  }
  return problems;
}

/**
 * Step 11: the run's DMC bookings of the case (Booking's supplier bookings read), each the live one of its DMC that is
 * furthest along: [{ supplierId, booking }] in the order of `supplierIds`.
 */
function runDmcBookings(bookings, supplierIds) {
  const out = [];
  for (const sid of [...new Set((supplierIds || []).filter(Boolean))]) {
    const one = pickBillable(bookings, [sid]);
    if (one) out.push(one);
  }
  return out;
}

/**
 * Step 11, pre-trip reconfirm (AA-1363 T-7 gate): each of the run's DMC bookings is confirmed and carries the
 * reconfirmation the run recorded, and the case's readiness (GET /booking/trip-cases/<ref>/readiness) lists no blocker.
 * A reconfirmation before the window (`reconfirm.from_date`, start date - supplier_reconfirm_days) is recorded but does
 * not count yet: then the gate still lists the bookings (expected); inside the window it must list none of them.
 * `reconfirmed` = the reconfirm answers. Returns { ok, problems, window }.
 */
function checkReconfirm(readiness, reconfirmed, expected = 2) {
  const problems = [];
  const r = readiness && typeof readiness === 'object' ? readiness : {};
  const rows = (reconfirmed || []).filter(Boolean);
  if (rows.length < expected) problems.push(`${rows.length} of ${expected} DMC booking(s) reconfirmed`);
  for (const b of rows) {
    if (b.status !== 'confirmed') problems.push(`${b.code || '?'} is ${b.status}, not confirmed`);
    if (!b.reconfirmed_at) problems.push(`${b.code || '?'} carries no reconfirmation`);
  }
  if (r.ready !== true) problems.push(`the case is not ready: ${((r.blockers || []).map((x) => x && x.kind).filter(Boolean).join(', ')) || 'no readiness answer'}`);
  const rc = r.reconfirm || {};
  const missing = (rc.missing || []).map((x) => x && x.code).filter(Boolean);
  const mine = rows.map((b) => b.code);
  if (rc.open === true && missing.some((c) => mine.includes(c))) problems.push(`inside the window, still to reconfirm: ${missing.join(', ')}`);
  const window = rc.open === true ? 'window open: counted' : `window opens ${rc.from_date || '?'} (${rc.days ?? '?'} days before the start): recorded, counted from then`;
  return { ok: !problems.length, problems, window };
}

// What keeps vouchers from the agency (AA-Booking app/b2b/vouchers.py WAITING).
const VOUCHER_WAITING = ['cancelled', 'payment', 'suppliers', 'date'];

/**
 * Step 12, the voucher release (booking.b2b.v1 1.22, AA-Booking app/b2b/vouchers.release_state): what the release must
 * say for this run. The run's agency pays AA a deposit only (never in full), so the vouchers wait for the payment, and
 * for the date while today is before the first service day - days_before; every DMC confirmed (step 11), so never for
 * the suppliers; the booking is live, so never cancelled. `doc` = the staff preview (b2b-desk/bookings/<ref>/vouchers
 * ?format=json&preview=true). Returns { ok, problems, release }.
 */
function checkVoucherRelease(doc, { today, firstService }) {
  const problems = [];
  const rel = doc && typeof doc === 'object' && doc.release && typeof doc.release === 'object' ? doc.release : null;
  if (!rel) return { ok: false, problems: ['the vouchers answer has no release state'], release: null };
  const waiting = Array.isArray(rel.waiting_for) ? rel.waiting_for : [];
  const days = Number(rel.days_before);
  const from = firstService && Number.isInteger(days) ? addDays(firstService, -days) : null;
  const want = ['payment', ...(from === null || today < from ? ['date'] : [])];
  if (rel.status !== 'waiting') problems.push(`release is ${rel.status}: a booking paid only its deposit gets no voucher`);
  for (const w of want) if (!waiting.includes(w)) problems.push(`not waiting for ${w}`);
  for (const w of waiting) if (!want.includes(w)) problems.push(`also waiting for ${w}${VOUCHER_WAITING.includes(w) ? '' : ' (unknown reason)'}`);
  if (from && rel.from_date && String(rel.from_date).slice(0, 10) !== from) problems.push(`from_date ${rel.from_date}, expected ${from}`);
  return { ok: !problems.length, problems, release: { status: rel.status, waiting_for: waiting, from_date: rel.from_date || null, days_before: rel.days_before ?? null } };
}

// The Booking trip case statuses of a live sold B2B case before the trip (AA-Booking bk-026 edges).
const CASE_LIVE = ['confirmed', 'supplier_confirming', 'pre_departure'];

/**
 * Step 13, the trip completion gates (AA-Booking app/ops/travel_gates.py; the CRM's date rule): the case moves
 * pre_departure -> on_trip -> completed and the CRM trip travelling -> completed on the travel dates only. A rehearsal
 * books months ahead, so it proves that nothing but the dates is left: the case is live and ready (no blocker), every
 * DMC booking is reconfirmed (step 11), and the CRM trip is booked with the plan's start and end dates (the date rule's
 * input). Returns { ok, problems, gates } (gates: the dates each move waits for).
 */
function checkCompletionGates({ readiness, trip, plan, reconfirm }) {
  const problems = [];
  const r = readiness && typeof readiness === 'object' ? readiness : {};
  const status = r.trip_case && r.trip_case.status;
  if (!CASE_LIVE.includes(status)) problems.push(`the trip case is ${status || 'unread'}, not a live sold case`);
  if (r.ready !== true) problems.push('the case has a blocker left');
  if (!reconfirm || !reconfirm.ok) problems.push('step 11 did not reconfirm every DMC booking');
  const t = trip && typeof trip === 'object' ? trip : {};
  if (!['booked', 'pre_departure'].includes(t.stage)) problems.push(`the CRM trip is ${t.stage || 'unread'}, not booked`);
  const day = (v) => (v ? String(v).slice(0, 10) : null);
  if (day(t.start_date) !== plan.start) problems.push(`the CRM trip starts ${day(t.start_date) || '?'}, the plan ${plan.start}`);
  if (day(t.end_date) !== plan.end) problems.push(`the CRM trip ends ${day(t.end_date) || '?'}, the plan ${plan.end}`);
  const gates = { on_trip: plan.start, completed: addDays(plan.end, 1), reconfirm_from: (r.reconfirm && r.reconfirm.from_date) || null };
  return { ok: !problems.length, problems, gates };
}

const moneyCents = (m) => (m && typeof m === 'object' && m.amount !== null && m.amount !== undefined ? Math.round(Number(m.amount) * 100) : null);

/**
 * The fee a DMC confirms for the agency's cancel in step 14: the fee its contract tiers gave (`contract_fee`), else 0
 * in the cancellation's currency (a fee the contract could not give is Booking's contract mismatch, never AA's cost).
 */
function cancelConfirmBody(row, currency) {
  const c = row && row.contract_fee;
  if (c && c.amount !== null && c.amount !== undefined && /^[A-Z]{3}$/.test(String(c.currency || ''))) {
    return { fee: Number(c.amount).toFixed(2), currency: c.currency };
  }
  return { fee: '0.00', currency: String(currency || 'USD') };
}

/**
 * Step 14, the agency cancel with the DMC fees passed on (AA-1416; AA-Booking app/b2b/cancel_charge.py): Booking's
 * staff read of the cancellation (b2b-desk/bookings/<ref>/cancellation) after every DMC confirmed its fee. Every DMC of
 * the run was asked to cancel (`dmcNames`), each SYNTHETIC; the agency is charged at least the DMC fees, nothing is
 * waived on AA's side and AA's net is 0 or more (AA absorbs nothing). Returns { ok, problems, summary }.
 */
function checkAgencyCancel(read, { dmcNames = [] } = {}) {
  const problems = [];
  const r = read && typeof read === 'object' ? read : {};
  if (!r.cancellation) problems.push('Booking has no cancellation of the booking');
  const rows = Array.isArray(r.supplier_cancels) ? r.supplier_cancels : [];
  const asked = rows.map((x) => x && x.supplier).filter((x) => typeof x === 'string');
  for (const n of dmcNames.filter(Boolean)) if (!asked.includes(n)) problems.push('a DMC of the run was not asked to cancel');
  if (asked.some((n) => !isSynthetic(n))) problems.push('a supplier asked to cancel is not SYNTHETIC');
  const open = rows.filter((x) => x && x.status !== 'confirmed').length;
  if (open) problems.push(`${open} DMC cancel(s) not confirmed`);
  const aa = r.aa_side && typeof r.aa_side === 'object' ? r.aa_side : null;
  if (!aa) problems.push('no AA side of the cancellation');
  else {
    const charged = moneyCents(aa.charged);
    const fees = moneyCents(aa.supplier_fees);
    const net = moneyCents(aa.aa_net);
    if (aa.complete !== true) problems.push('AA\'s side is not complete (a DMC fee is still unknown)');
    if (charged === null || fees === null || charged < fees) problems.push('the agency is charged less than the DMC fees');
    if (net === null || net < 0) problems.push('AA\'s net on the cancel is below zero');
    if (aa.waived) problems.push('AA waived part of the charge');
  }
  const money = (m) => (m ? `${m.amount} ${m.currency}` : '-');
  const summary = aa ? `agency charged ${money(aa.charged)}, DMC fees ${money(aa.supplier_fees)}, AA net ${money(aa.aa_net)}; ${rows.length} DMC(s) asked`
    : `${rows.length} DMC(s) asked`;
  return { ok: !problems.length, problems, summary };
}

// ── writes this run may make ────────────────────────────────────────────────────────────────────────────────────────

const esc = (s) => String(s).replace(/[.*+?^${}()|[\]\\/]/g, '\\$&');

/**
 * The write allow-list of a run: [{ name, method, re, max }]. Any other write to an app host is aborted by the browser
 * guard; a rule's max is per run (a retry never creates, sends or pays twice).
 */
function writeRules({ partner, client, booking }) {
  const U = UUID_SRC;
  const bff = (name, method, p, max) => ({ name, method, re: new RegExp(`^${esc(partner)}/bff/${p}(?:[?#]|$)`), max });
  const pub = (name, p, max) => ({ name, method: 'POST', re: new RegExp(`^${esc(client)}/crm/public/v1/${p}(?:[?#]|$)`), max });
  const bk = (name, p, max) => ({ name, method: 'POST', re: new RegExp(`^${esc(booking)}/api/booking/${p}(?:[?#]|$)`), max });
  return [
    // --set-synthetic-dmc-email (AA-1411): a synthetic DMC's contact e-mail set to an e2e-mail address, and nothing
    // else. The guard reads the supplier first (its company name must start with SYNTHETIC) and the body must be
    // exactly { contact_email: <e2e-mail address> } (dmcEmailProblem); without that proof the write is refused.
    { name: 'dmc_email', method: 'PATCH', re: new RegExp(`^${esc(booking)}/api/booking/suppliers/(${SUPPLIER_CODE_SRC})(?:[?#]|$)`),
      max: 4, proof: 'synthetic_supplier' }, // technical-constant: two DMCs, each set by the step and once by a caller
    // a second try only after a 409 duplicate_traveler (the invented phone already on file): nothing was created
    bff('trip', 'POST', 'trips', DEFAULTS.phoneTries),
    // --crm-trip (AA-1443): the planner lead's trip taken by the owner and given the run's dates; the search writes nothing
    bff('search', 'POST', 'travelers/search', 2),
    bff('trip_owner', 'POST', `trips/${U}/owner`, 1),
    bff('trip_dates', 'PATCH', `trips/${U}`, 1),
    bff('stage', 'POST', `trips/${U}/stage`, 6),
    bff('builder', 'POST', `trips/${U}/builder`, 1),
    bff('settings', 'PATCH', `proposals/${U}/builder`, 3),
    bff('block', 'POST', `proposals/${U}/days/${U}/blocks`, 2),
    bff('block_default', 'PATCH', `proposals/${U}/blocks/${U}`, 2),
    bff('aa_option', 'POST', `proposals/${U}/blocks/${U}/aa-options`, 2),
    bff('option_sell', 'PATCH', `proposals/${U}/options/${U}`, 2),
    bff('publish', 'POST', `proposals/${U}/publish`, 1),
    bff('send', 'POST', `proposals/${U}/send`, 1),
    bff('withdraw', 'POST', `proposals/${U}/withdraw`, 1),
    bff('invoice', 'POST', `trips/${U}/invoices`, 1),
    bff('issue', 'POST', `invoices/${U}/issue`, 1),
    bff('payment', 'POST', `invoices/${U}/payments`, 1),
    bff('cancel', 'POST', `trips/${U}/cancel`, 8), // dry run, run, and a re-ask every 90 s while Booking cancels
    pub('hold', 'proposal/hold', 2),
    pub('accept', 'proposal/accept', 1),
    bk('answer', 'b2b-desk/supplier-requests/SR-\\d{3,9}/answer', 6),
    bk('sr_withdraw', 'b2b-desk/supplier-requests/SR-\\d{3,9}/withdraw', 6),
    // AA-1362 step 10, on the run's own trip case only: one Generate, one supplier booking requested and confirmed,
    // one bill entered and approved, one payout attempt (refused by the gate; its paid-on day is refused after it).
    bk('sb_generate', `trip-cases/(?:${U}|TC-\\d{3,12})/supplier-bookings/generate`, 1),
    // AA-1467 step 11: the other DMC's booking requested and confirmed too (2 = one per DMC of the run), then the
    // administrator records each DMC's reconfirmation
    bk('sb_request', `supplier-bookings/${U}/request`, 2),
    bk('sb_confirm', `supplier-bookings/${U}/confirm`, 2),
    bk('sb_reconfirm', `supplier-bookings/${U}/reconfirm`, 2),
    bk('bill', 'supplier-bills', 1),
    bk('bill_approve', `supplier-bills/(?:${U}|BIL-\\d{3,12})/approve`, 1),
    bk('payout_probe', `supplier-bills/(?:${U}|BIL-\\d{3,12})/payouts`, 1),
    // its cleanup: a payout the gate wrongly let through is voided, then the bill and the booking are cancelled
    bk('payout_void', `supplier-payouts/(?:${U}|SPO-\\d{3,12})/void`, 1),
    bk('bill_cancel', `supplier-bills/(?:${U}|BIL-\\d{3,12})/cancel`, 1),
    bk('sb_cancel', `supplier-bookings/${U}/cancel`, 2),
    // AA-1467 step 14: the administrator records each DMC's confirmation of the agency's cancel with its contract fee
    // (technical-constant 4: one per DMC exposure, a booking and a confirmed request of each of the two DMCs)
    bk('sc_confirm', `b2b-desk/bookings/(?:${U}|TC-\\d{3,12})/supplier-cancels/${U}/confirm`, 4),
  ];
}

// The writes a cleanup may make (plus the session refresh); a preflight makes only the synthetic DMC e-mail of
// --set-synthetic-dmc-email (proved synthetic first). Each phase (the preflight, the pipeline, the cleanup of one run)
// counts against the caps from zero, so the cleanup of an earlier run never eats the caps of this run's pipeline or of
// its own cleanup.
const CLEANUP_RULES = ['stage', 'withdraw', 'cancel', 'sr_withdraw', 'payout_void', 'bill_cancel', 'sb_cancel', 'session'];
const PREFLIGHT_RULES = ['dmc_email', 'session'];

/** The rules of one phase: 'preflight' (PREFLIGHT_RULES), 'cleanup' (CLEANUP_RULES) or 'pipeline' (all). */
function rulesFor(rules, phase) {
  if (phase === 'pipeline') return rules;
  const names = phase === 'cleanup' ? CLEANUP_RULES : PREFLIGHT_RULES;
  return rules.filter((r) => names.includes(r.name));
}

/** The e2e-mail address of a synthetic DMC: "TEST-000015" (once "SUP-000015": the digits stayed, so the address did
 *  too) -> "dmc-sup15@e2e-mail.lumiguides.it.com"; null for no code. */
function dmcE2eEmail(code) {
  const m = /^(?:SUP|TEST)-(\d{3,12})$/.exec(String(code || ''));
  return m ? `dmc-sup${Number(m[1])}@${E2E_MAIL_DOMAIN}` : null;
}

/**
 * What a write of a proof rule still needs before the guard lets it through: { rule, code } (the supplier the guard
 * must read first), or null when the request matches no proof rule of the phase.
 */
function proofNeeded(rules, method, url) {
  const m = String(method || '').toUpperCase();
  const rule = rules.find((r) => r.proof && r.method === m && r.re.test(url));
  if (!rule) return null;
  return { rule: rule.name, kind: rule.proof, code: rule.re.exec(url)[1] };
}

/**
 * Why the dmc_email write is refused, or null: `proof` = { body, supplier } (the request's JSON body and the guard's
 * own GET of the supplier in the path). Allowed only for a supplier whose code is the path's and whose company name
 * starts with SYNTHETIC, with a body of exactly one key, contact_email, an address on the e2e-mail domain.
 */
function dmcEmailProblem(code, proof) {
  const { body, supplier } = proof || {};
  if (!supplier || typeof supplier !== 'object') return 'the supplier could not be read before the write';
  if (supplier.code !== code) return 'the supplier read is not the one written';
  if (!isSynthetic(supplier.company_name)) return 'the supplier is not synthetic';
  if (!body || typeof body !== 'object' || Array.isArray(body)) return 'the body is not a JSON object';
  const keys = Object.keys(body);
  if (keys.length !== 1 || keys[0] !== 'contact_email') return 'the body may only set contact_email';
  if (typeof body.contact_email !== 'string' || !E2E_MAIL.test(body.contact_email.toLowerCase())) {
    return `contact_email is not an address on ${E2E_MAIL_DOMAIN}`;
  }
  return null;
}

const READS = ['GET', 'HEAD', 'OPTIONS'];
const FIRST_PARTY = /(^|\.)lumiguides\.it\.com$/;

/**
 * The guard's decision on one browser request: { allow, rule, reason }. Reads pass; a write to a non-app host passes
 * (third-party beacons are not this run's data); a write to an app host passes only through a rule under its max,
 * and counts against it (`counts` is mutated). A proof rule (dmc_email) also needs `proof` ({ body, supplier }, read by
 * the caller before the write): without it, or with a proof that fails, the write is refused (fail closed).
 */
function decideWrite(rules, counts, method, url, proof) {
  const m = String(method || 'GET').toUpperCase();
  if (READS.includes(m)) return { allow: true, rule: null, reason: 'read' };
  let host;
  try { host = new URL(url).hostname; } catch { return { allow: false, rule: null, reason: 'unparsable url' }; }
  if (!FIRST_PARTY.test(host)) return { allow: true, rule: null, reason: 'third party' };
  const rule = rules.find((r) => r.method === m && r.re.test(url));
  if (!rule) return { allow: false, rule: null, reason: 'not on the allow-list' };
  if (rule.proof) {
    const why = rule.proof === 'synthetic_supplier' ? dmcEmailProblem(rule.re.exec(url)[1], proof) : 'unknown proof';
    if (why) return { allow: false, rule: rule.name, reason: why };
  }
  const n = (counts[rule.name] || 0) + 1;
  if (n > rule.max) return { allow: false, rule: rule.name, reason: `over the run's cap (${rule.max})` };
  counts[rule.name] = n;
  return { allow: true, rule: rule.name, reason: 'allowed' };
}

/** A URL for a log line: ids and link tokens folded ("<id>", "<token>"), no query string. */
function safeUrl(url) {
  try {
    const u = new URL(url);
    return `${u.host}${u.pathname}`.replace(new RegExp(UUID_SRC, 'gi'), '<id>').replace(/[A-Za-z0-9_-]{40,}/g, '<token>');
  } catch {
    return '<url>';
  }
}

// ── run state (tools/uat/work/b2b-e2e/state.json: ids, dates and amounts only) ─────────────────────────────────────

// Kept from one run to the next; every other key belongs to one run and starts empty.
const PERSISTENT_KEYS = ['phone_seq'];

/** The per-run part of a state (no list of earlier runs, no persistent key). */
function perRunOf(state) {
  const out = { ...(state || {}) };
  for (const k of ['unclean', 'updated_at', ...PERSISTENT_KEYS]) delete out[k];
  return out;
}

/** The runs a cleanup still owes: the earlier runs left with leftovers, then the last run if it was never cleaned. */
function cleanupQueue(state) {
  const s = state || {};
  const q = (s.unclean || []).filter((x) => x && x.run);
  if (s.run && !s.cleaned_at && !q.some((x) => x.run === s.run)) q.push(perRunOf(s));
  return q;
}

/**
 * The state a new run starts from: the persistent keys, the runs still owing a cleanup (carried, so a later run retries
 * them) and this run's own fields; nothing else of the earlier run survives.
 */
function startRunState(prev, fields) {
  const p = prev || {};
  const out = { unclean: cleanupQueue(p) };
  for (const k of PERSISTENT_KEYS) if (p[k] !== undefined) out[k] = p[k];
  return { ...out, ...fields, cleaned_at: null, cleanup_leftovers: [] };
}

/**
 * The state after one run's cleanup: clean (no leftover) -> cleaned_at set and the run dropped from `unclean`;
 * leftovers -> the run stays owed, with what is left, so the next --run or --cleanup retries it.
 */
function afterCleanup(state, run, leftovers, nowIso) {
  const s = { ...(state || {}) };
  const clean = !leftovers.length;
  if (s.run === run) {
    s.cleaned_at = clean ? nowIso : null;
    s.cleanup_leftovers = leftovers;
  }
  s.unclean = (s.unclean || []).flatMap((x) => {
    if (x.run !== run) return [x];
    return clean ? [] : [{ ...x, cleanup_leftovers: leftovers, cleanup_tried_at: nowIso }];
  });
  return s;
}

// ── --keep-case (AA-1416): the confirmed case a later walk uses ─────────────────────────────────────────────────────

/**
 * The hand-off of a kept case (written to the run's report.json and to work/b2b-e2e/kept-case.json; ids, codes, dates
 * and statuses only, never a name, an address, a phone or a link). `caseRead` = Booking's GET
 * /trip-cases/<id>/supplier-bookings ({ trip_case: { id, code, status }, items }); `requests` = the desk rows of the
 * proposal; `tours` = { contract, hand } each with its DMC { id, code }; `handCode` = the hand-priced tour's request.
 * The DMC lines of the case are its confirmed supplier requests (one per DMC); its supplier bookings exist only once
 * someone runs Generate (step 10, which a kept run skips), so `supplier_bookings` is usually empty.
 */
function keptCase({ run, state = {}, plan = {}, daysAhead = null, caseRead = null, requests = [], tours = {}, handCode = null }) {
  const tc = (caseRead && caseRead.trip_case) || {};
  const dmc = (kind) => (tours[kind] && tours[kind].supplier) || {};
  const lines = (requests || []).filter((r) => r && r.proposal_ref === proposalRef(state.proposal_id)).map((r) => {
    const kind = r.code === handCode ? 'hand' : 'contract';
    return { kind, tour: (tours[kind] && tours[kind].id) || null, supplier_id: r.supplier_id || dmc(kind).id || null,
      supplier_code: dmc(kind).code || null, request_code: r.code, request_status: r.status };
  }).sort((a, b) => (a.kind === b.kind ? a.request_code.localeCompare(b.request_code) : a.kind === 'contract' ? -1 : 1));
  const bookings = ((caseRead && caseRead.items) || []).map((b) => ({ id: b.id, code: b.code || null,
    supplier_id: bookingSupplierId(b), status: b.status }));
  return {
    run,
    trip_case_id: tc.id || state.booking_id || null,
    trip_case_code: tc.code || null,
    trip_case_status: tc.status || null,
    crm_trip_id: state.trip_id || null,
    proposal_id: state.proposal_id || null,
    departure: plan.start || null,
    days_ahead: daysAhead,
    booking_invoice: state.booking_invoice || null,
    dmc_lines: lines,
    supplier_bookings: bookings,
    cleanup: 'node tools/uat/b2b-e2e.cjs --cleanup',
  };
}

/** The console lines of a kept case (the same ids as the hand-off; no personal data). */
function keptCaseLines(k) {
  const out = [`kept case ${k.trip_case_code || '-'} (trip case ${k.trip_case_id || '-'}, ${k.trip_case_status || '?'}), CRM trip ${k.crm_trip_id || '-'}, departure ${k.departure || '-'}`];
  for (const l of k.dmc_lines) out.push(`  DMC line ${l.kind}: ${l.supplier_code || '?'} (supplier ${l.supplier_id || '-'}), request ${l.request_code} ${l.request_status}`);
  if (k.supplier_bookings.length) {
    for (const b of k.supplier_bookings) out.push(`  supplier booking ${b.code || '-'} ${b.id} (supplier ${b.supplier_id || '-'}) ${b.status}`);
  } else {
    out.push('  supplier bookings: none (Generate is step 10, which --keep-case skips; the DMC lines are the confirmed requests)');
  }
  out.push(`  clean it after the walk: ${k.cleanup}`);
  return out;
}

// ── report ──────────────────────────────────────────────────────────────────────────────────────────────────────────

/** One check row: { id, step, ok, detail, warn }. `warn` marks a check that does not decide the verdict. */
function check(id, step, ok, detail = '', { warn = false } = {}) {
  return { id, step, ok: !!ok, warn: !!warn, detail: String(detail || '') };
}

/** PASS when every deciding check passed and the run reached its end; else FAIL (or REFUSED for a guard stop). */
function verdict(checks, { finished, refused = false }) {
  if (refused) return 'REFUSED';
  const failed = checks.filter((c) => !c.ok && !c.warn);
  return finished && !failed.length ? 'PASS' : 'FAIL';
}

const EXIT = { PASS: 0, FAIL: 2, REFUSED: 5 };

/** The console summary: one line per check, then the verdict. Never a name, an address or a token. */
function renderSummary(report) {
  const lines = report.checks.map((c) => `${c.ok ? 'ok  ' : c.warn ? 'warn' : 'FAIL'} ${c.id.padEnd(28)} ${c.detail}`.trimEnd());
  const n = report.checks.filter((c) => !c.warn).length;
  const passed = report.checks.filter((c) => c.ok && !c.warn).length;
  lines.push(`B2B E2E ${report.verdict}: ${passed}/${n} checks passed (run ${report.run || '-'})`);
  return lines.join('\n');
}

/** A one-line error text with addresses, link tokens and ids folded (safe for the console and the report). */
function redact(text) {
  return String(text || '').split('\n')[0]
    .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, '<address>')
    .replace(/[A-Za-z0-9_-]{40,}/g, '<token>')
    .replace(new RegExp(UUID_SRC, 'gi'), (m) => `${m.slice(0, 8)}…`)
    .slice(0, 300);
}

module.exports = {
  UUID, AGENCY, DEFAULTS, SYNTHETIC_SUPPLY_MARK, E2E_MAIL_DOMAIN, AGENCY_FORBIDDEN_KEYS, EXIT, USAGE,
  parseArgs, dayIn, nextRun, traveller, inventedAddress, inventedPhone, phoneSeed, addDays, tripPlan, isSynthetic, checkProduct, componentName, packagesOf,
  checkPlanSuppliers, planSupplierOf,
  proposalRef, requestsFor, requestEnds, LIVE_REQUEST, HOLD_END_REASONS, checkRequests, newNet, leaves, keys, forbiddenFrom, findLeaks, findTextLeaks, findIdentity,
  checkFinal, pickDepositInvoice, checkInvoice, balanceDueOn, lateRun, pickBookingInvoice, checkFullInvoice, quoteRefusedHint, deskUrl, LIVE_SUPPLIER_BOOKING,
  bookingSupplierId, pickBillable, whyNoBillable, billBody, payoutProbe,
  checkPayoutGate, noticeVerdict, tourScope, dmcNameNeedles, findDmcNames, supplierAddresses, mailRecipientProblems,
  dmcContactProblems, runDmcBookings, checkReconfirm, checkVoucherRelease, checkCompletionGates, cancelConfirmBody,
  plannerTripCheck, checkAgencyCancel, VOUCHER_WAITING, writeRules, CLEANUP_RULES, PREFLIGHT_RULES, rulesFor, dmcE2eEmail, proofNeeded, dmcEmailProblem,
  decideWrite, safeUrl,
  PERSISTENT_KEYS, perRunOf, cleanupQueue, startRunState, afterCleanup, keptCase, keptCaseLines, check, verdict, renderSummary, redact,
};
