// Unit tests of the owner approval walks (tools/uat/owner-walks.cjs, lib/owner-walks.cjs). No browser, no network, no AWS:
// a fake staff API answers the calls.   node --test tools/uat/tests/owner-walks.test.cjs
// Every id, code and amount below is invented.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

const SCRATCH = fs.mkdtempSync(path.join(os.tmpdir(), 'owner-walks-test-'));
const STATE = path.join(SCRATCH, 'state.json');
process.env.UAT_OWNER_WALKS_STATE = STATE;
const W = require('../lib/owner-walks.cjs');
const signin = require('../lib/signin.cjs');
const { Walk } = require('../owner-walks.cjs');

const NOW = new Date('2026-12-16T03:00:00Z');
const ME = 'cog:me';
const OTHER = 'cog:other';
const SUP = '11111111-2222-4333-8444-555555555555';
const ACC = '22222222-3333-4444-8555-666666666666';
const SB = '33333333-4444-4555-8666-777777777777';
const TOUR = W.DEFAULTS.contentTour;
const PLAN = '44444444-5555-4666-8777-888888888888';
const VER = '55555555-6666-4777-8888-999999999999';
const DRAFT = '66666666-7777-4888-8999-aaaaaaaaaaaa';
const CODE = W.DEFAULTS.supplier;
const bill = (over = {}) => ({ code: 'BIL-000902', status: 'approved', bill_number: 'SYNTHETIC-1', balance: '50.00', currency: 'USD',
  created_by: { id: OTHER }, facts_edited_by: { id: OTHER }, approved_by: { id: 'cog:third' }, actions: { pay: false, pay_blocker: 'bank_locked' }, ...over });

/** routes: { 'owner GET staff/me': answer | (body, path) => answer }; an answer is data (200) or { status, data }. */
function walk(argv, routes, extra = {}) {
  const calls = [];
  const lines = [];
  const api = async (who, method, p, body, headers) => {
    calls.push({ who, method, path: p, body, headers });
    const key = `${who} ${method} ${p.split('?')[0]}`;
    assert.ok(key in routes, `unexpected call ${key}`);
    const a = typeof routes[key] === 'function' ? routes[key](body, p) : routes[key];
    return a && Number.isInteger(a.status) ? a : { status: 200, data: a };
  };
  const wk = new Walk(W.parseArgs(argv), { api, now: () => NOW, digits: () => '12345678', sleep: async () => {}, log: (l) => lines.push(l), ...extra });
  return wk.runStep().then((r) => ({ ...r, calls, lines, writes: calls.filter((c) => c.method !== 'GET') }));
}

test('parseArgs: a step, a dry run by default, codes and UUIDs checked', () => {
  const a = W.parseArgs(['bank-enter']);
  assert.deepEqual([a.run, a.supplier, a.issue], [false, CODE, 'AA-1158']);
  assert.equal(W.parseArgs(['publish-on']).tour, TOUR);
  assert.throws(() => W.parseArgs([]), /usage/);
  assert.throws(() => W.parseArgs(['approve-all']), /usage/);
  assert.throws(() => W.parseArgs(['price-self']), /needs --tour/);
  assert.throws(() => W.parseArgs(['price-verify', '--version', VER, '--run']), /only reads/);
  assert.throws(() => W.parseArgs(['bank-enter', '--supplier', 'HTL-1']), /supplier code/);
  assert.throws(() => W.parseArgs(['bank-enter', '--bill', '--run']), /needs a value/);
  assert.throws(() => W.parseArgs(['bank-enter', '--force']), /unknown argument/);
});

test('every step has a method, every identity signs in, every write names a known step and identity', () => {
  for (const s of Object.keys(W.STEPS)) assert.equal(typeof Walk.prototype[s.replace(/-(\w)/g, (_, c) => c.toUpperCase())], 'function', s);
  for (const x of Object.values(W.WHO)) assert.ok(signin.STAFF[x.identity] && (signin.BOOKING_WRITERS.includes(x.identity) || signin.CIS_ROLES[x.identity]), x.identity);
  const pins = W.newPins();
  for (const r of W.WRITES) {
    assert.ok(W.STEPS[r.step] && !W.STEPS[r.step].readOnly && W.WHO[r.who], `${r.step} ${r.who}`);
    if (r.pin) assert.ok(pins[r.pin], r.pin);
  }
});

test('assertWrite: no write in a dry run, off the list, without the pin, or with another body', () => {
  const pins = W.newPins();
  const base = { step: 'bank-lock', who: 'owner', run: true, method: 'POST', path: 'supplier-bills/BIL-000902/payouts', pins, today: '2026-12-16',
    body: { amount: '50.00', method: 'bank_transfer', paid_on: '2027-01-15' } };
  assert.throws(() => W.assertWrite(base), /refused/); // not pinned
  pins.bill.add('BIL-000902');
  assert.equal(W.assertWrite(base).step, 'bank-lock');
  assert.throws(() => W.assertWrite({ ...base, run: false }), /dry run/);
  assert.throws(() => W.assertWrite({ ...base, body: { ...base.body, paid_on: '2026-12-16' } }), /refused/); // a payable day
  assert.throws(() => W.assertWrite({ ...base, who: 'money' }), /refused/);
  assert.throws(() => W.assertWrite({ ...base, path: 'supplier-bills/BIL-000902/payouts/x' }), /refused/);
  assert.equal(W.assertWrite({ ...base, method: 'GET', run: false }), 'read');
  const on = { step: 'publish-on', who: 'cis', run: true, method: 'POST', path: W.SETTING_PATH, pins, body: { value: true, apply: true } };
  assert.ok(W.assertWrite(on));
  assert.throws(() => W.assertWrite({ ...on, body: { value: false, apply: true } }), /refused/);
  assert.throws(() => W.assertWrite({ ...on, path: W.SETTING_PATH.replace('cis.content', 'cis.settings') }), /refused/);
  assert.throws(() => W.assertWrite({ ...on, step: 'publish-cleanup', body: { value: false, apply: true } }), /refused/); // never applied alone
});

const pendingRow = (over = {}) => ({ id: ACC, status: 'pending', bank_name: 'SYNTHETIC S314 Test Bank', account_masked: '•••• 5678', entered_by: { id: ME },
  approve_blocked: null, actions: { approve: false, reveal: false }, ...over });
function bankRoutes(over = {}) {
  let entered = false;
  const list = (reveal) => ({ items: entered ? [pendingRow()] : [], payout_lock: { state: entered ? 'pending' : 'none' }, can_read_details: reveal });
  return {
    'owner GET staff/me': { cis_user_id: ME },
    [`owner GET suppliers/${CODE}`]: { id: SUP, code: CODE, company_name: 'SYNTHETIC hotel DMC', status: 'active' },
    [`owner GET suppliers/${CODE}/bank-accounts`]: () => list(true),
    [`money GET suppliers/${CODE}/bank-accounts`]: () => list(false),
    'owner GET audit-logs': { items: [] },
    'owner GET supplier-bills': { items: [bill({ code: 'BIL-000901', approved_by: { id: ME } }), bill()] },
    'owner GET supplier-bills/BIL-000902': bill(),
    [`owner POST suppliers/${CODE}/bank-accounts`]: () => { entered = true; return { status: 201, data: pendingRow() }; },
    [`owner POST supplier-bank-accounts/${ACC}/decision`]: { status: 403, data: { detail: 'bank_approver_not_allowed' } },
    'owner POST supplier-bills/BIL-000902/payouts': { status: 409, data: { detail: 'bank_account_pending' } },
    ...over,
  };
}

test('bank-enter: dry run writes nothing; --run enters, is refused twice, then waits for a person; no number anywhere', async () => {
  const dry = await walk(['bank-enter'], bankRoutes());
  assert.deepEqual([dry.code, dry.writes.length], [W.EXIT.PASS, 0]);
  const r = await walk(['bank-enter', '--run'], bankRoutes());
  assert.equal(r.code, W.EXIT.WAITING, r.lines.join('\n'));
  assert.deepEqual(r.writes.map((c) => c.path), [`suppliers/${CODE}/bank-accounts`, `supplier-bank-accounts/${ACC}/decision`, 'supplier-bills/BIL-000902/payouts']);
  assert.equal(r.writes[2].body.paid_on, '2027-01-15');
  assert.ok(r.writes[2].headers['Idempotency-Key'].length >= 8);
  const number = r.writes[0].body.account_number;
  for (const text of [JSON.stringify(r.report), r.lines.join('\n'), fs.readFileSync(STATE, 'utf8')]) assert.ok(!text.includes(number));
});

test('bank-enter refuses before any write: a real supplier, a contact change of the enterer, no usable bill', async () => {
  const real = await walk(['bank-enter', '--run'], bankRoutes({ [`owner GET suppliers/${CODE}`]: { id: SUP, company_name: 'Lantern Travel', status: 'active' } }));
  const contact = await walk(['bank-enter', '--run'], bankRoutes({ 'owner GET audit-logs': { items: [{ actor: { id: ME }, after: { contact_email: 'x' } }] } }));
  const none = await walk(['bank-enter', '--run'], bankRoutes({ 'owner GET supplier-bills': { items: [bill({ bill_number: 'INV-7' })] } }));
  for (const r of [real, contact, none]) assert.deepEqual([r.code, r.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(contact.report.error, /contacts/);
  assert.match(none.report.error, /bank-bill/);
});

test('bank-enter fails when the number comes back or the payout is recorded', async () => {
  const leak = await walk(['bank-enter', '--run'], bankRoutes({ [`owner POST suppliers/${CODE}/bank-accounts`]: (b) => ({ status: 201, data: pendingRow({ note: b.account_number }) }) }));
  assert.equal(leak.report.checks.find((c) => c.id === 'number-never-returned').ok, false);
  assert.equal(leak.code, W.EXIT.FAIL);
  const paid = await walk(['bank-enter', '--run'], bankRoutes({ 'owner POST supplier-bills/BIL-000902/payouts': { status: 201, data: {} } }));
  assert.match(paid.report.checks.find((c) => c.id === 'payout-refused-pending').detail, /RECORDED/);
});

test('bank-lock: the refusal inside the lock; refused while nobody approved', async () => {
  const approved = pendingRow({ status: 'approved', approved_at: '2026-12-16T01:00:00+00:00', approved_by: { id: OTHER }, callback_note: 'SYNTHETIC test account', owner_self_approved: false });
  const lock = { state: 'locked', until: '2026-12-17T01:00:00+00:00', hours: 24 };
  const r = await walk(['bank-lock', '--run'], bankRoutes({
    [`owner GET suppliers/${CODE}/bank-accounts`]: { items: [approved], payout_lock: lock, can_read_details: true },
    [`money GET suppliers/${CODE}/bank-accounts`]: { items: [approved], payout_lock: lock, can_read_details: false },
    'owner POST supplier-bills/BIL-000902/payouts': { status: 409, data: { detail: 'bank_payout_locked', until: lock.until } },
  }));
  assert.equal(r.code, W.EXIT.PASS, r.lines.join('\n'));
  assert.equal(r.writes.length, 1);
  const early = await walk(['bank-lock', '--run'], bankRoutes());
  assert.deepEqual([early.code, early.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(W.lockProblems({ items: [approved], payout_lock: { ...lock, until: '2026-12-16T02:00:00+00:00' } }, NOW).problems.join(), /does not end/);
  assert.deepEqual(W.payoutProblems({ status: 422, code: 'invalid_paid_on' }, 'bank_payout_locked').length, 1);
});

test('bank-bill then bank-cleanup: confirm, enter and approve by three identities; the bill is cancelled, the account withdrawn', async () => {
  fs.rmSync(STATE, { force: true });
  const made = await walk(['bank-bill', '--run'], bankRoutes({
    'owner GET supplier-bills': { items: [] },
    'owner GET trip-cases/TC-000040/supplier-bookings': { trip_case: { channel: 'b2b' }, items: [{ id: SB, code: 'SB-000018', status: 'pending', supplier: { id: SUP } }] },
    [`owner POST supplier-bookings/${SB}/request`]: { id: SB, code: 'SB-000018', status: 'requested' },
    [`owner POST supplier-bookings/${SB}/confirm`]: { id: SB, code: 'SB-000018', status: 'confirmed' },
    'money GET supplier-bills/billable': { items: [{ id: SB, net_amount: '80.00', net_currency: 'USD' }] },
    'money POST supplier-bills': { status: 201, data: { code: 'BIL-000903', status: 'received' } },
    'checker POST supplier-bills/BIL-000903/approve': { status: 'approved', data: null, code: 'BIL-000903' },
  }));
  assert.equal(made.code, W.EXIT.PASS, made.lines.join('\n'));
  assert.deepEqual(made.writes.map((c) => c.who), ['owner', 'owner', 'money', 'checker']);
  const clean = await walk(['bank-cleanup', '--run'], bankRoutes({
    [`owner GET suppliers/${CODE}/bank-accounts`]: { items: [pendingRow()], payout_lock: { state: 'pending' } },
    'owner GET supplier-bills/BIL-000903': bill({ code: 'BIL-000903' }),
    'owner POST supplier-bills/BIL-000903/cancel': { code: 'BIL-000903', status: 'cancelled' },
    [`owner POST supplier-bank-accounts/${ACC}/decision`]: (b) => ({ status: 200, data: { status: b.action === 'withdraw' ? 'withdrawn' : 'wrong' } }),
  }));
  assert.equal(clean.code, W.EXIT.PASS, clean.lines.join('\n'));
  assert.equal(clean.writes.length, 2);
});

test('supplier-pending: the maker is refused, a second person activates, and it is switched off even after a failure', async () => {
  const routes = (secondStatus) => {
    let status = 'pending';
    return {
      'custom GET staff/me': { role: 'custom_product_ops_accounting' },
      'custom POST suppliers': { status: 201, data: { code: 'SUP-000950', status: 'pending' } },
      'custom POST suppliers/SUP-000950/activate': { status: 403, data: { detail: 'forbidden' } },
      'owner GET suppliers/SUP-000950': () => ({ status: 200, data: { status, owner_self_approved: false } }),
      'owner POST suppliers/SUP-000950/activate': () => { if (secondStatus === 200) status = 'active'; return { status: secondStatus, data: {} }; },
      'custom POST suppliers/SUP-000950/deactivate': { status: 200, data: { status: 'inactive' } },
    };
  };
  assert.equal((await walk(['supplier-pending', '--run'], routes(200))).code, W.EXIT.PASS);
  const bad = await walk(['supplier-pending', '--run'], routes(500));
  assert.equal(bad.code, W.EXIT.FAIL);
  assert.match(bad.writes.at(-1).path, /deactivate/);
});

test('price-self: refused before any write for every session that is not the business owner; flagged for her', async () => {
  const no = await walk(['price-self', '--tour', PLAN, '--run'], { 'owner GET staff/me/self-approval': { is_business_owner: false, approve: false } });
  assert.deepEqual([no.code, no.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(no.lines.join('\n'), /self_approval\.py/);
  const version = { id: VER, label: 'SYNTHETIC x', status: 'published', owner_self_approved: true, created_by: { id: ME }, approved_by: { id: ME }, diff_sha256: 'ab'.repeat(32) };
  const yes = await walk(['price-self', '--tour', PLAN, '--run'], {
    'owner GET staff/me/self-approval': { is_business_owner: true, approve: true },
    [`owner GET catalog/trip-plans/${PLAN}`]: { sellable: false },
    [`owner GET catalog/trip-plans/${PLAN}/price-versions`]: { items: [{ status: 'withdrawn' }] },
    [`owner POST catalog/trip-plans/${PLAN}/price-versions`]: { status: 201, data: { id: VER } },
    [`owner PUT catalog/price-versions/${VER}`]: {},
    [`owner POST catalog/price-versions/${VER}/submit`]: {},
    [`owner GET catalog/price-versions/${VER}`]: { status: 200, data: version },
    [`owner POST catalog/price-versions/${VER}/approve`]: { status: 200, data: version },
    'owner GET audit-logs': { items: [{ entity_id: VER, action: 'price_version.approved', after: { owner_self_approved: true } }] },
  });
  assert.equal(yes.code, W.EXIT.WAITING, yes.lines.join('\n')); // a second person withdraws it
  assert.deepEqual(W.priceTourProblems({ sellable: true }, { items: [{ status: 'published' }] }).length, 2);
  assert.match(W.selfApprovalProblems({ ...version, owner_self_approved: false }, { items: [] }).join(), /not set.*does not list/);
});

const registry = (over = {}, two = false) => ({ two_person_approval: two, settings: [{ key: W.SETTING, value: false, approved_version: 3, proposals: [], ...over }] });
const workspace = (over = {}) => ({ entry_origin: 'manual', state: 'draft', has_draft: true, facts: { name: 'SYNTHETIC hill tour' }, published_at: null, ...over });
const WS = `cis GET content-workspace/tours/${TOUR}`;
const SETTINGS = 'cis GET settings/registry';

test('publish-on: needs the acknowledgement, a synthetic draft and one-person settings', async () => {
  const routes = (o = {}) => {
    let on = false;
    return { [WS]: workspace(), [SETTINGS]: () => registry({ value: on }), [`cis POST ${W.SETTING_PATH}`]: () => { on = true; return { status: 200, data: {} }; }, ...o };
  };
  const noAck = await walk(['publish-on', '--run'], routes());
  assert.deepEqual([noAck.code, noAck.writes.length], [W.EXIT.REFUSED, 0]);
  const ok = await walk(['publish-on', '--run', '--ack-person-turns-off'], routes());
  assert.equal(ok.code, W.EXIT.PASS, ok.lines.join('\n'));
  assert.equal(ok.writes[0].body.base_version, 3);
  for (const o of [{ [WS]: workspace({ facts: { name: 'Hill tour' } }) }, { [WS]: workspace({ entry_origin: 'sheet' }) }, { [SETTINGS]: registry({}, true) }]) {
    const r = await walk(['publish-on', '--run', '--ack-person-turns-off'], routes(o));
    assert.deepEqual([r.code, r.writes.length], [W.EXIT.REFUSED, 0]);
  }
});

test('publish-refused: sent only when the server says same_person', async () => {
  const D = `cis GET tours/${TOUR}/draft`;
  const P = `cis POST tours/${TOUR}/draft/publish`;
  for (const d of [{ draft: { id: DRAFT }, two_person_publish: false, publish_refusal: null }, { draft: { id: DRAFT }, two_person_publish: true, publish_refusal: null }]) {
    const r = await walk(['publish-refused', '--run'], { [WS]: workspace(), [D]: d });
    assert.deepEqual([r.code, r.writes.length], [W.EXIT.REFUSED, 0]);
  }
  const r = await walk(['publish-refused', '--run'], { [WS]: workspace(), [D]: { draft: { id: DRAFT }, two_person_publish: true, publish_refusal: 'same_person' },
    [P]: { status: 403, data: { detail: { code: 'same_person' } } } });
  assert.equal(r.code, W.EXIT.PASS, r.lines.join('\n'));
});

test('publish-checks needs --paid; publish-second stops on a read-only identity and names the missing entry', async () => {
  const D = { draft: { id: DRAFT, checks_passed: null } };
  const free = await walk(['publish-checks', '--run'], { [WS]: workspace(), [`cis GET tours/${TOUR}/draft`]: D });
  assert.deepEqual([free.code, free.writes.length], [W.EXIT.REFUSED, 0]);
  const ro = await walk(['publish-second', '--run'], { [WS]: workspace(), 'second GET session': { role: 'content_lead', read_only: true, reason: 'e2e' } });
  assert.deepEqual([ro.code, ro.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(ro.lines.join('\n'), /E2E_CIS_CONTENT_LEAD_TEST_STAFF_EMAIL/);
});

test('publish-verify and publish-cleanup: dated against the switch; retired, proposed off, then a person approves', async () => {
  fs.writeFileSync(STATE, JSON.stringify({ publish: { on_at: '2026-12-16T02:00:00Z' } }));
  const live = (at) => ({ [WS]: workspace({ state: 'live', published_at: at }), [SETTINGS]: registry({ value: true }) });
  assert.equal((await walk(['publish-verify'], live('2026-12-16T02:30:00Z'))).code, W.EXIT.PASS);
  assert.equal((await walk(['publish-verify'], live('2026-12-16T01:30:00Z'))).code, W.EXIT.FAIL);
  let state = 'live';
  const r = await walk(['publish-cleanup', '--run'], { [WS]: () => ({ status: 200, data: workspace({ state }) }), [SETTINGS]: registry({ value: true }),
    [`cis PATCH tours/${TOUR}/trash`]: () => { state = 'retired'; return { status: 200, data: {} }; }, [`cis POST ${W.SETTING_PATH}`]: { status: 200, data: {} } });
  assert.equal(r.code, W.EXIT.WAITING, r.lines.join('\n'));
  assert.deepEqual([r.writes[1].body.value, r.writes[1].body.apply], [false, undefined]);
  const done = await walk(['publish-cleanup'], { [WS]: workspace({ state: 'retired' }), [SETTINGS]: registry() });
  assert.equal(done.code, W.EXIT.PASS);
});
