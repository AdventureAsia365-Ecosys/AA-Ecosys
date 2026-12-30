// Pure parts of the owner approval walks (tools/uat/owner-walks.cjs; AA-1158, AA-1189, AA-1148, AA-1429): the steps, the
// arguments, the write allow-list, the synthetic guards and the verdicts. No browser, no network, no file.
'use strict';
const E2E = require('./b2b-e2e.cjs');
const F = require('./b2b-fixture.cjs');

const MARK = E2E.SYNTHETIC_SUPPLY_MARK;
const UUID_SRC = E2E.UUID.source.slice(1, -1);
const SETTING = 'cis.content.publish_two_person';
const SETTING_PATH = `settings/registry/${SETTING}/proposals`;
// The same path as regular expression source (every special character escaped, backslash included).
const SETTING_PATH_SRC = SETTING_PATH.replace(/[\\^$.*+?()[\]{}|]/g, '\\$&');
// How a walk knows its own records again without the state file: the bill number (never that of tools/uat/b2b-e2e.cjs)
// and the supplier name, each with the identity that made it.
const WALK_RUN = 'WALK-'; // E2E.billBody puts it after `SYNTHETIC-E2E-`
const WALK_BILL = `${MARK}-E2E-${WALK_RUN}`;
const PENDING_NAME = `${MARK} AA-1158 pending check`;

const DEFAULTS = Object.freeze({
  // The SYNTHETIC hotel DMC of S290. Not TEST-000019 (the ground DMC AA-1158 names): the E2E owner changed its contact
  // e-mail on 15/12/2026 (AA-1411), so Booking refuses every approval of an account that identity enters until
  // 14/01/2027 (409 contacts_recently_changed), and its lock would also stop step 10 of tools/uat/b2b-e2e.cjs.
  supplier: 'TEST-000018',
  tripCase: 'TC-000040', // the SYNTHETIC agency's S290 trip case (E2E Pilot Rehearsal Travel) with bookings of both DMCs
  contentTour: 'b5637dc0-343f-4b4c-a85a-8fbb174bd85e', // the SYNTHETIC hand-made tour of AA-1148 (S294)
  contactDays: 30, // Booking's seeded supplier_bank_contact_change_days; after the entry Booking's own answer decides
  priceFromDays: 300, // the price version's travel window: far away, a fortnight
  priceDays: 14,
  jobTimeoutMs: 600_000, // technical-constant: the revalidate job's expected_seconds
});

// who -> the lib/signin.cjs identity and the BFF its calls go through.
const WHO = Object.freeze({
  owner: { identity: 'booking-owner', app: 'booking' }, // A10h: the maker, and an administrator
  money: { identity: 'booking-pricing-maker', app: 'booking' }, // contracting: no supplier_bank.read
  checker: { identity: 'booking-pricing-checker', app: 'booking' }, // A10e-6: approves the pricing maker's synthetic bill
  custom: { identity: 'booking-custom-maker', app: 'booking' }, // A10g: the content + operations custom role
  cis: { identity: 'cis-owner', app: 'cis' }, // A10h on the CIS admin: the maker
  second: { identity: 'cis-content-lead', app: 'cis' }, // A10f: the second person of content publishing
  content: { identity: 'cis-content', app: 'cis' }, // A10i: the built-in Content Team role (no content.publish)
});
const BASE = Object.freeze({ booking: '/api/booking/', cis: '/api/admin/' });

const STEPS = Object.freeze({
  'bank-bill': { issue: 'AA-1158', needs: [] },
  'bank-enter': { issue: 'AA-1158', needs: [] },
  'bank-lock': { issue: 'AA-1158', needs: [] },
  'bank-cleanup': { issue: 'AA-1158', needs: [] },
  'supplier-pending': { issue: 'AA-1158', needs: [] },
  'supplier-cleanup': { issue: 'AA-1158', needs: [] },
  'price-self': { issue: 'AA-1189', needs: ['tour'] },
  'price-verify': { issue: 'AA-1189', needs: ['version'], readOnly: true },
  'publish-on': { issue: 'AA-1148', needs: [] },
  'publish-refused': { issue: 'AA-1148', needs: [] },
  'publish-checks': { issue: 'AA-1148', needs: [] },
  'publish-second': { issue: 'AA-1148', needs: [] },
  'publish-verify': { issue: 'AA-1148', needs: [], readOnly: true },
  'publish-cleanup': { issue: 'AA-1148', needs: [] },
  // AA-1429: the Content Team sends for approval, the E2E owner publishes (publish-checks runs the checks between)
  'content-save': { issue: 'AA-1429', needs: [] },
  'content-submit': { issue: 'AA-1429', needs: [] },
  'content-publish-refused': { issue: 'AA-1429', needs: [] },
  'owner-publish': { issue: 'AA-1429', needs: [] },
});
// The draft field content-save writes again, unchanged: the save itself is the proof (an audit row by the Content Team
// identity); a new text could fail the checks that a send needs.
const CONTENT_FIELD = 'aa_summary';

const EXIT = Object.freeze({ PASS: 0, ERROR: 1, FAIL: 2, REFUSED: 5, WAITING: 6 });

const USAGE = [
  'usage: node tools/uat/owner-walks.cjs <step> [--run] [options]   (no --run: dry run, reads only)',
  `steps: ${Object.keys(STEPS).join(', ')}`,
  '  --supplier <TEST-code>    bank steps: the SYNTHETIC supplier (default TEST-000018; see DEFAULTS)',
  '  --bill <BIL-code>        bank steps: the approved SYNTHETIC bill the refused payout is tried on (default: found)',
  '  --tour <id>              price-self: a tour not for sale; publish steps: the SYNTHETIC hand-made tour',
  '  --version <id>           price-verify: the version the business owner approved herself',
  '  --ack-person-turns-off   publish-on --run: an agent cannot turn the switch off again (a second administrator must)',
  '  --paid                   publish-checks --run: the checks call a paid model (validate + judge, one tour);',
  '                           publish-second --run: the publish queues a paid atomize job',
  '  --keep-tour              publish-cleanup: leave the synthetic tour as it is',
  '  (AA-1429: content-save, publish-checks --paid, content-submit, content-publish-refused, owner-publish --paid)',
  '  --out <file>             the evidence JSON (default tools/uat/work/owner-walks/<time>-<step>.json)',
].join('\n');

function parseArgs(argv) {
  const [step, ...rest] = argv;
  if (!step || !STEPS[step]) throw new Error(`the first argument is a step\n${USAGE}`);
  const o = { step, issue: STEPS[step].issue, run: false, supplier: DEFAULTS.supplier, bill: null, tour: null, version: null,
    ack: false, paid: false, keepTour: false, out: null };
  for (let i = 0; i < rest.length; i++) {
    const a = rest[i];
    const val = () => {
      if (i + 1 >= rest.length || rest[i + 1].startsWith('--')) throw new Error(`${a} needs a value`);
      return rest[++i];
    };
    if (a === '--run') o.run = true;
    else if (a === '--supplier') o.supplier = val().toUpperCase();
    else if (a === '--bill') o.bill = val().toUpperCase();
    else if (a === '--tour') o.tour = val().toLowerCase();
    else if (a === '--version') o.version = val().toLowerCase();
    else if (a === '--ack-person-turns-off') o.ack = true;
    else if (a === '--paid') o.paid = true;
    else if (a === '--keep-tour') o.keepTour = true;
    else if (a === '--out') o.out = val();
    else throw new Error(`unknown argument ${a}\n${USAGE}`);
  }
  if (!/^(?:SUP|TEST)-\d{3,12}$/.test(o.supplier)) throw new Error('--supplier is a supplier code (TEST-000019)');
  if (o.bill && !/^BIL-\d{3,12}$/.test(o.bill)) throw new Error('--bill is a bill code (BIL-000002)');
  for (const k of ['tour', 'version']) if (o[k] && !E2E.UUID.test(o[k])) throw new Error(`--${k} is a UUID`);
  for (const k of STEPS[step].needs) if (!o[k]) throw new Error(`${step} needs --${k} <id>`);
  if (o.run && STEPS[step].readOnly) throw new Error(`${step} only reads: run it without --run`);
  if (!o.tour && (step.startsWith('publish-') || step.startsWith('content-') || step === 'owner-publish')) o.tour = DEFAULTS.contentTour;
  return o;
}

// ── the write allow-list ────────────────────────────────────────────────────────────────────────────────────────────

const only = (b, keys) => !!b && typeof b === 'object' && !Array.isArray(b) && Object.keys(b).every((k) => keys.includes(k));
const marked = (v) => typeof v === 'string' && v.startsWith(MARK);
const noBody = (b) => b === undefined || b === null;
const isWalkNumber = (v) => typeof v === 'string' && v.startsWith(WALK_BILL);
const isPendingName = (v) => typeof v === 'string' && v.startsWith(PENDING_NAME);

/** A payout attempt that can never be recorded: Booking refuses a paid-on day more than a day ahead. */
function farPayout(b, today) {
  return only(b, ['amount', 'method', 'paid_on']) && /^\d{4}-\d{2}-\d{2}$/.test(b.paid_on || '') && b.paid_on > E2E.addDays(today, 2);
}

/** AA-1429: the one save content-save sends: the one field, a string, the walk's reason. */
function contentSaveBody(b) {
  return only(b, ['fields', 'reason']) && only(b.fields, [CONTENT_FIELD]) && typeof b.fields[CONTENT_FIELD] === 'string'
    && marked(b.reason);
}

// Every write of the walks: the step, who sends it, the path below the app's BFF and, for a record, the pin its captured
// id or code must be in. A step pins a record only after it read it and found it synthetic.
const REF = `(${UUID_SRC}|(?:TEST|[A-Z]{2,3})-\\d{3,12})`;
const w = (step, who, method, path, extra = {}) => ({ step, who, method, re: new RegExp(`^${path}$`, 'i'), ...extra });
const WRITES = Object.freeze([
  w('bank-bill', 'owner', 'POST', `supplier-bookings/${REF}/request`, { pin: 'booking', body: noBody }),
  w('bank-bill', 'owner', 'POST', `supplier-bookings/${REF}/confirm`, { pin: 'booking', body: (b) => only(b, ['confirmation_ref']) && marked(b.confirmation_ref) }),
  w('bank-bill', 'money', 'POST', 'supplier-bills', { body: (b) => !!b && isWalkNumber(b.bill_number) && b.trip_case === DEFAULTS.tripCase }),
  w('bank-bill', 'checker', 'POST', `supplier-bills/${REF}/approve`, { pin: 'bill', body: noBody }),
  w('bank-cleanup', 'owner', 'POST', `supplier-bills/${REF}/cancel`, { pin: 'bill', body: (b) => only(b, ['reason']) }),
  w('bank-enter', 'owner', 'POST', `suppliers/${REF}/bank-accounts`, { pin: 'supplier', body: (b) => !!b && marked(b.account_holder) && marked(b.bank_name) && marked(b.reason) }),
  w('bank-enter', 'owner', 'POST', `supplier-bank-accounts/${REF}/decision`, { pin: 'refusedApprove', body: (b) => only(b, ['action', 'note']) && b.action === 'approve' }),
  ...['bank-enter', 'bank-lock'].map((s) => w(s, 'owner', 'POST', `supplier-bills/${REF}/payouts`, { pin: 'bill', body: farPayout })),
  w('bank-cleanup', 'owner', 'POST', `supplier-bank-accounts/${REF}/decision`, { pin: 'account', body: (b) => only(b, ['action', 'note']) && b.action === 'withdraw' }),
  w('supplier-pending', 'custom', 'POST', 'suppliers', { body: (b) => only(b, ['company_name', 'categories']) && isPendingName(b.company_name) }),
  w('supplier-pending', 'custom', 'POST', `suppliers/${REF}/(?:activate|deactivate)`, { pin: 'supplier', body: noBody }),
  w('supplier-pending', 'owner', 'POST', `suppliers/${REF}/activate`, { pin: 'supplier', body: noBody }),
  w('supplier-cleanup', 'custom', 'POST', `suppliers/${REF}/deactivate`, { pin: 'supplier', body: noBody }),
  w('price-self', 'owner', 'POST', `catalog/trip-plans/${REF}/price-versions`, { pin: 'tour', body: (b) => !!b && marked(b.label) }),
  w('price-self', 'owner', 'PUT', `catalog/price-versions/${REF}`, { pin: 'version', body: (b) => !!b && marked(b.label) }),
  w('price-self', 'owner', 'POST', `catalog/price-versions/${REF}/(?:submit|approve|withdraw)`, { pin: 'version' }),
  w('publish-on', 'cis', 'POST', SETTING_PATH_SRC, { body: (b) => !!b && b.value === true && b.apply === true }),
  w('publish-refused', 'cis', 'POST', `tours/${REF}/draft/publish`, { pin: 'refusedPublish', body: noBody }),
  w('publish-checks', 'cis', 'POST', `tours/${REF}/generated/${UUID_SRC}/revalidate`, { pin: 'tour', body: noBody }),
  w('publish-second', 'second', 'POST', `tours/${REF}/draft/publish`, { pin: 'tour', body: noBody }),
  w('publish-cleanup', 'cis', 'PATCH', `tours/${REF}/trash`, { pin: 'tour', body: noBody }),
  w('publish-cleanup', 'cis', 'POST', SETTING_PATH_SRC, { body: (b) => !!b && b.value === false && !b.apply }),
  w('content-save', 'content', 'PUT', `tours/${REF}/draft`, { pin: 'tour', body: contentSaveBody }),
  w('content-submit', 'content', 'POST', `tours/${REF}/draft/send`, { pin: 'tour', body: noBody }),
  w('content-publish-refused', 'content', 'POST', `tours/${REF}/draft/publish`, { pin: 'refusedPublish', body: noBody }),
  w('owner-publish', 'cis', 'POST', `tours/${REF}/draft/publish`, { pin: 'tour', body: noBody }),
]);

const PINS = ['supplier', 'booking', 'bill', 'account', 'refusedApprove', 'tour', 'version', 'refusedPublish'];
const newPins = () => Object.fromEntries(PINS.map((k) => [k, new Set()]));

/** 'read', or the matching rule; throws on every other call (and on any write of a dry run). */
function assertWrite({ step, who, run, method, path, body, pins, today }) {
  const m = String(method || '').toUpperCase();
  if (['GET', 'HEAD', 'OPTIONS'].includes(m)) return 'read';
  const rule = run && WRITES.find((r) => {
    if (r.step !== step || r.who !== who || r.method !== m) return false;
    const hit = r.re.exec(String(path || ''));
    if (!hit) return false;
    if (r.pin && ![...((pins || {})[r.pin] || [])].some((x) => String(x).toLowerCase() === String(hit[1]).toLowerCase())) return false;
    return !r.body || r.body(body, today);
  });
  if (!rule) throw new Error(`write refused by the walk: ${m} ${String(path || '').split('?')[0]} (${who}, ${step}${run ? '' : ', dry run'})`);
  return rule;
}

// ── Booking: the supplier bank account (AA-1158) ────────────────────────────────────────────────────────────────────

/** An invented account. The number exists in memory only: never printed, never written. `digits` = 8 random digits. */
function bankBody(digits) {
  if (!/^\d{8}$/.test(digits)) throw new Error('8 digits');
  return { account_holder: `${MARK} S314 test holder`, account_number: `SYNTH${digits}`, bank_name: `${MARK} S314 Test Bank`,
    currency: 'USD', reason: `${MARK} AA-1158 payout lock walk: not a real account` };
}

/** Does the answer carry the account number anywhere? */
const leaks = (data, number) => JSON.stringify(data === undefined ? null : data).toUpperCase().includes(String(number).toUpperCase());

const personId = (p) => (p && typeof p === 'object' ? p.id : p) || null;

/** The approved SYNTHETIC bill a third person could pay: not entered, changed or approved by `me`, balance left. */
function pickBill(items, me, code = null) {
  const why = (b) => {
    if (b.status !== 'approved') return b.status;
    if (!marked(b.bill_number)) return 'the bill number is not SYNTHETIC';
    if (!(Number(b.balance) > 0)) return 'nothing left to pay';
    if ([b.created_by, b.facts_edited_by, b.approved_by].some((p) => personId(p) === me)) return 'entered, changed or approved by the payer';
    return null;
  };
  const rows = (items || []).filter((b) => !code || b.code === code);
  const bill = rows.find((b) => !why(b)) || null;
  return { bill, why: rows.length ? rows.slice(0, 5).map((b) => `${b.code}: ${why(b) || 'usable'}`).join('; ') : 'no such bill' };
}

/** The open bills bank-bill itself entered: this supplier, the walk's bill number, its own maker identity. */
function walkBills(items, { supplierId, maker }) {
  return (items || []).filter((b) => !!maker && isWalkNumber(b.bill_number) && personId(b.created_by) === maker
    && (b.supplier || {}).id === supplierId && ['received', 'approved'].includes(b.status));
}

/** The trip case must be the synthetic rehearsal agency's (the pin of tools/uat/b2b-e2e.cjs: the tenant id). */
function caseProblems(tc) {
  const out = [];
  if (!tc || tc.channel !== 'b2b') out.push('the trip case is not a B2B case');
  if (!tc || tc.party_tenant_id !== E2E.AGENCY.id) out.push(`the trip case is not of the synthetic rehearsal agency ${E2E.AGENCY.slug}`);
  return out;
}

/** A supplier supplier-pending left behind: its name, its maker, not switched off yet. */
const isPendingLeftover = (s, maker) => !!s && !!maker && isPendingName(s.company_name) && personId(s.created_by) === maker && s.status !== 'inactive';

const CONTACT_FIELDS = ['contact_name', 'contact_email', 'contact_phone', 'role_contacts'];

/** Did `me` change the supplier's contacts (audit rows supplier.updated)? Booking then refuses every approval. */
function contactsChangedBy(items, me) {
  return (items || []).some((l) => personId(l.actor) === me && l.after && typeof l.after === 'object' && CONTACT_FIELDS.some((f) => f in l.after));
}

/** The masked view of a reader without supplier_bank.read: the bank and the last 4 only. */
function maskProblems(list) {
  const out = [];
  if (!list || list.can_read_details !== false) out.push('this identity may read the full details');
  const items = (list && list.items) || [];
  if (!items.length) out.push('no bank account in the list');
  for (const a of items) {
    if (!/^•{4} [0-9A-Z]{2,4}$/.test(a.account_masked || '')) out.push('an account is not masked');
    if (a.actions && a.actions.reveal) out.push('the list offers "reveal"');
    if ('account_number' in a || 'ciphertext' in a) out.push('the list carries the number or its ciphertext');
  }
  return out;
}

/** The refused payout: 409 `want`, and nothing recorded. */
function payoutProblems(probe, want) {
  if (probe.status === 409 && probe.code === want) return [];
  if (probe.status >= 200 && probe.status < 300) return ['the payout was RECORDED: void it now'];
  if (probe.code === 'invalid_paid_on' || String(probe.code).startsWith('agency_')) {
    return [`the bank lock let the payout through (${probe.status} ${probe.code}; nothing was recorded)`];
  }
  return [`answered ${probe.status} ${probe.code || '-'}, expected 409 ${want}`];
}

/** The newest approved account and the lock it must have opened. */
function lockProblems(list, now) {
  const a = ((list && list.items) || []).find((x) => x.status === 'approved');
  if (!a) return { account: null, problems: ['no approved bank account: the business owner (or the tech lead) approves it first'] };
  const problems = [];
  if (!marked(a.bank_name)) problems.push('the approved account is not SYNTHETIC');
  if (personId(a.approved_by) === personId(a.entered_by) && !a.owner_self_approved) problems.push('approved by the person who entered it, not flagged');
  if (!String(a.callback_note || '').trim()) problems.push('no call-back note');
  const lock = list.payout_lock || {};
  if (lock.state !== 'locked') problems.push(`payout lock ${lock.state || '-'} (expected locked; after the lock hours it is open)`);
  else if (Math.abs(Date.parse(lock.until) - Date.parse(a.approved_at) - Number(lock.hours) * 3_600_000) > 1000) problems.push('the lock does not end approved_at + the policy hours');
  else if (Date.parse(lock.until) <= now.getTime()) problems.push('the lock already ended');
  return { account: a, problems };
}

// ── Booking: the business owner's own price version (AA-1189) ───────────────────────────────────────────────────────

const MISSING_BUSINESS_OWNER = [
  'no E2E identity can be the business owner (by design; each line is an auth change with its own review):',
  '  AA-CIS-App api/migrations/473_aa1176_admin_users_e2e_owner_email.sql: admin_users_email_chk, every E2E branch says NOT is_business_owner (a new CIS migration)',
  '  AA-CIS-App api/services/staff_custom_roles.py: set_business_owner refuses an E2E address; at most one person holds the marker (admin_users_one_business_owner_key)',
  '  AA-Booking backend/app/auth/self_approval.py: eligible_session() answers False for e2e_owner.is_e2e_owner_like (and every E2E writer)',
  '  root docs/adr/0006a-identity-phase1-amendments.md A10h: "never the business owner" (the decision to amend first)',
];

/** May this session approve its own price version now (GET /booking/staff/me/self-approval)? */
const maySelfApprove = (s) => !!s && s.is_business_owner === true && s.approve === true;

/** A SYNTHETIC tour whose published test price reaches nobody: not for sale, nothing in force, nothing waiting. */
function priceTourProblems(plan, versions) {
  const out = [];
  if (!plan || !marked(plan.title)) out.push('the tour title does not start with SYNTHETIC');
  if (!plan || plan.sellable !== false) out.push('the tour is for sale (or unknown): pick one that is not');
  const open = ((versions && versions.items) || []).filter((v) => ['draft', 'pending', 'published'].includes(v.status));
  if (open.length) out.push(`the tour has ${open.length} open or published price version(s)`);
  return out;
}

function priceBodies(today) {
  const travel_from = E2E.addDays(today, DEFAULTS.priceFromDays);
  const travel_to = E2E.addDays(travel_from, DEFAULTS.priceDays);
  const facts = { label: `${MARK} AA-1189 owner self-approval`, travel_from, travel_to, reason: `${MARK} AA-1189 walk: not a real price` };
  return { draft: { copy_from: 'none', ...facts },
    save: { ...facts, items: [{ channel: 'b2b', valid_from: travel_from, valid_to: travel_to, pax_min: 1, pax_max: null, currency: 'USD', amount: '500.00' }] } };
}

/** A flagged self-approval: the version and its row in the audit filter "Business-owner self-approvals". */
function selfApprovalProblems(version, audit) {
  const out = [];
  if (!version || !marked(version.label)) out.push('the version is not SYNTHETIC');
  if (!version || version.status !== 'published') out.push(`the version is ${version ? version.status : 'unknown'}, not published`);
  if (!version || version.owner_self_approved !== true) out.push('owner_self_approved is not set');
  if (version && personId(version.created_by) !== personId(version.approved_by)) out.push('approved by another person: not a self-approval');
  const row = ((audit && audit.items) || []).find((l) => version && l.entity_id === version.id && l.action === 'price_version.approved');
  if (!row) out.push('the self-approvals filter does not list it');
  else if (!row.after || row.after.owner_self_approved !== true) out.push('its audit row is not flagged');
  return out;
}

// ── CIS: two-person publishing (AA-1148) ────────────────────────────────────────────────────────────────────────────

const MISSING_SECOND_PUBLISHER = [
  'no second E2E identity can publish (each line is an auth change with its own review):',
  '  AA-CIS-App api/core/e2e_staff.py: E2E_CIS_CONTENT_LEAD_TEST_STAFF_EMAIL is read-only; a new allow-list for it with',
  '    ("POST", "/admin/tours/{tour_id}/draft/publish") in the route templates and the path patterns (today E2E_ALLOWED_WRITES / E2E_ALLOWED_WRITE_PATHS belong to the A10b identity alone)',
  '  AA-CIS-App api/core/staff_identity.py, api/core/staff_authz.py denial_reason and api/middleware/staff_bearer.py: they open the allow-list on e2e_allowlisted_writes (A10b only)',
  '  AA-CIS-App api/routers/admin_pipeline/drafts.py publish_tour_draft: a synthetic-tour check for that session (CIS has no synthetic-tour marker yet)',
  '  root docs/adr/0006a-identity-phase1-amendments.md A10f "As built": reads only (the decision to amend first)',
];

/** The hand-made tour must be the SYNTHETIC one. */
function contentTourProblems(view) {
  const out = [];
  if (!view || view.entry_origin !== 'manual') out.push('not a hand-made tour');
  if (!view || !view.facts || !marked(view.facts.name)) out.push('the tour name does not start with SYNTHETIC');
  return out;
}

/** The registry row of the switch: { row, inForce, open, selfApprovable }. */
function switchState(registry) {
  const row = ((registry && registry.settings) || []).find((s) => s.key === SETTING);
  if (!row) throw new Error(`the settings registry has no ${SETTING}`);
  return { row, inForce: row.value === true, version: row.approved_version || 0, open: (row.proposals || []).filter((p) => p.status === 'proposed'),
    fixedByEnv: !!row.overridden_by_env, twoPersonSettings: registry.two_person_approval !== false };
}

/** Why the switch cannot be turned on by this walk now; [] = it can. */
function switchOnProblems(s) {
  const out = [];
  if (s.inForce) out.push('the switch is already on');
  if (s.open.length) out.push('the switch already has an open proposal: decide it first');
  if (s.fixedByEnv) out.push('an environment variable fixes the value');
  if (s.twoPersonSettings) out.push('cis.settings.two_person_approval is on: a second administrator approves this change (Platform > Settings)');
  return out;
}

/** Did this walk turn the switch on, and is that value still the one in force? `saved` = the state file's publish part. */
const switchIsOurs = (saved, s) => s.inForce && !!saved && !!saved.on_at && Number.isInteger(saved.version) && saved.version === s.version;

/** The maker's publish is sent only when the server itself says it would be refused: else it could go live. */
function refusedPublishProblems(draft) {
  const out = [];
  if (!draft || !draft.draft) out.push('the tour has no open draft');
  if (!draft || draft.two_person_publish !== true) out.push('two-person publishing is off: run publish-on first');
  else if (draft.publish_refusal !== 'same_person') out.push(`the server would answer ${draft.publish_refusal || 'no refusal'} to this person, not same_person`);
  return out;
}

// ── CIS: the Content Team sends for approval (AA-1429) ──────────────────────────────────────────────────────────────

/** GET /admin/session of the Content Team identity: the built-in content role, routed to approval. */
function contentSessionProblems(s) {
  const out = [];
  if (!s || s.role !== 'content') out.push(`the session is ${s ? s.role : 'unknown'}, not the built-in content role`);
  if (!s || s.content_publish !== 'approval_required') out.push(`content_publish is ${s ? s.content_publish : '-'}, not approval_required`);
  return out;
}

/** The open draft content-save may write: one exists, its field is text, and it differs from the live version (or none). */
function contentDraftProblems(d) {
  const out = [];
  const draft = d && d.draft;
  if (!draft) out.push('the tour has no open draft: the E2E owner opens one on the content workspace first');
  else if (typeof (draft.fields || {})[CONTENT_FIELD] !== 'string') out.push(`the draft has no ${CONTENT_FIELD} text`);
  if (draft && d.live && !(d.diff || []).length) out.push('the draft equals the live version: a send would answer no_changes');
  return out;
}

/** The save content-save sends: the draft's own text again, with the walk's reason. */
function contentSaveOf(d, stamp) {
  return { fields: { [CONTENT_FIELD]: d.draft.fields[CONTENT_FIELD] }, reason: `${MARK} AA-1429 Content Team walk ${stamp}: saved unchanged` };
}

/** content-submit: the checks passed on the saved text and it is not sent yet. */
function submitProblems(d) {
  const draft = d && d.draft;
  if (!draft) return ['the tour has no open draft'];
  const out = [];
  if (draft.checks_passed !== true) out.push('the checks have not passed on the saved text: run publish-checks --run --paid');
  return out;
}

/** The refusal content-publish-refused expects: 403, from the read-only cap or the approval rule; nothing published. */
const CONTENT_PUBLISH_REFUSALS = ['e2e_read_only', 'approval_required'];
function contentRefusalProblems(probe) {
  if (probe.status === 403 && CONTENT_PUBLISH_REFUSALS.includes(probe.code)) return [];
  if (probe.status >= 200 && probe.status < 300) return ['the Content Team identity PUBLISHED the tour'];
  return [`answered ${probe.status} ${probe.code || '-'}, expected 403 ${CONTENT_PUBLISH_REFUSALS.join(' or ')}`];
}

/** owner-publish: the draft waits for approval (sent by content-submit, not saved since) and the owner may publish it. */
function ownerPublishProblems(d, saved) {
  const draft = d && d.draft;
  if (!draft) return ['the tour has no open draft'];
  const sent = draft.sent_for_approval;
  const out = [];
  if (!sent || sent.current !== true) out.push('the draft is not waiting for approval (content-submit first; a save since takes the send back)');
  else if (!saved || !saved.sent_at || sent.at !== saved.sent_at) out.push('the send is not the one content-submit recorded (state file)');
  if (draft.checks_passed !== true) out.push('the checks have not passed');
  if (d.publish_refusal === 'same_person') {
    out.push('the server would refuse the owner: same_person (cis.content.publish_two_person is on and the E2E owner edited '
      + 'this draft or its facts; publish with the switch off, or as an administrator who never edited it)');
  } else if (d.publish_refusal) out.push(`the server would refuse the owner: ${d.publish_refusal}`);
  return out;
}

module.exports = {
  MARK, WALK_RUN, WALK_BILL, PENDING_NAME, SETTING, SETTING_PATH, DEFAULTS, WHO, BASE, STEPS, EXIT, USAGE, parseArgs, WRITES, newPins, assertWrite, farPayout,
  bankBody, leaks, personId, pickBill, walkBills, caseProblems, isPendingLeftover, contactsChangedBy, maskProblems, payoutProblems, lockProblems,
  MISSING_BUSINESS_OWNER, maySelfApprove, priceTourProblems, priceBodies, selfApprovalProblems,
  MISSING_SECOND_PUBLISHER, contentTourProblems, switchState, switchOnProblems, switchIsOurs, refusedPublishProblems,
  CONTENT_FIELD, contentSaveBody, contentSessionProblems, contentDraftProblems, contentSaveOf, submitProblems, CONTENT_PUBLISH_REFUSALS,
  contentRefusalProblems, ownerPublishProblems,
  codeOf: F.codeOf, marked,
};
