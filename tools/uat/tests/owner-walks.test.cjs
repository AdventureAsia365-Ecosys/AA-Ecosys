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
const E2E = require('../lib/b2b-e2e.cjs');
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
  for (const code of ['SUP-000777', 'TEST-000777']) assert.equal(W.parseArgs(['bank-enter', '--supplier', code]).supplier, code);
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

const MAKER = 'cog:maker';
const AGENCY_CASE = { channel: 'b2b', party_tenant_id: E2E.AGENCY.id };
const walkBill = (over = {}) => bill({ code: 'BIL-000903', bill_number: `${W.WALK_BILL}20261216030000`, status: 'received', supplier: { id: SUP },
  created_by: { id: MAKER }, facts_edited_by: { id: MAKER }, approved_by: null, ...over });

/** A Booking that remembers the bill; `bills` is what it holds before the step. */
function billRoutes(bills, over = {}) {
  return bankRoutes({
    'owner GET trip-cases/TC-000040': AGENCY_CASE,
    'money GET staff/me': { cis_user_id: MAKER },
    'checker GET staff/me': { cis_user_id: 'cog:checker' },
    'owner GET supplier-bills': (_, p) => ({ items: p.includes('status=open') ? bills.filter((b) => ['received', 'approved'].includes(b.status)) : bills }),
    'owner GET trip-cases/TC-000040/supplier-bookings': { trip_case: { channel: 'b2b' }, items: [{ id: SB, code: 'SB-000018', status: 'pending', supplier: { id: SUP } }] },
    [`owner POST supplier-bookings/${SB}/request`]: { status: 200, data: { id: SB, code: 'SB-000018', status: 'requested' } },
    [`owner POST supplier-bookings/${SB}/confirm`]: { status: 200, data: { id: SB, code: 'SB-000018', status: 'confirmed' } },
    'money GET supplier-bills/billable': { items: [{ id: SB, net_amount: '80.00', net_currency: 'USD' }] },
    'money POST supplier-bills': (b) => { bills.push(walkBill({ bill_number: b.bill_number })); return { status: 201, data: bills.at(-1) }; },
    'checker POST supplier-bills/BIL-000903/approve': () => { bills[0].status = 'approved'; return { status: 200, data: bills[0] }; },
    'owner POST supplier-bills/BIL-000903/cancel': () => { bills[0].status = 'cancelled'; return { status: 200, data: bills[0] }; },
    ...over,
  });
}

test('bank-bill then bank-cleanup: confirm, enter and approve by three identities; the bill is cancelled, the account withdrawn', async () => {
  const bills = [];
  const made = await walk(['bank-bill', '--run'], billRoutes(bills));
  assert.equal(made.code, W.EXIT.PASS, made.lines.join('\n'));
  assert.deepEqual(made.writes.map((c) => c.who), ['owner', 'owner', 'money', 'checker']);
  const firstWrite = made.calls.findIndex((c) => c.method !== 'GET');
  for (const who of ['money', 'checker']) assert.ok(made.calls.findIndex((c) => c.who === who) < firstWrite, `${who} signs in before the first write`);
  const clean = await walk(['bank-cleanup', '--run'], billRoutes(bills, {
    [`owner GET suppliers/${CODE}/bank-accounts`]: { items: [pendingRow()], payout_lock: { state: 'pending' } },
    [`owner POST supplier-bank-accounts/${ACC}/decision`]: (b) => ({ status: 200, data: { status: b.action === 'withdraw' ? 'withdrawn' : 'wrong' } }),
  }));
  assert.equal(clean.code, W.EXIT.PASS, clean.lines.join('\n'));
  assert.equal(clean.writes.length, 2);
  assert.equal(bills[0].status, 'cancelled');
});

test('bank-bill that died before the approval: a rerun approves that same bill, and cleanup finds it without the state file', async () => {
  const bills = [];
  const died = await walk(['bank-bill', '--run'], billRoutes(bills, { 'checker POST supplier-bills/BIL-000903/approve': () => { throw new Error('browser closed'); } }));
  assert.equal(died.code, W.EXIT.ERROR);
  assert.equal(bills[0].status, 'received');
  const copy = [{ ...bills[0] }];
  const again = await walk(['bank-bill', '--run'], billRoutes(bills));
  assert.equal(again.code, W.EXIT.PASS, again.lines.join('\n'));
  assert.deepEqual(again.writes.map((c) => c.path), ['supplier-bills/BIL-000903/approve']);
  assert.equal(bills.length, 1);
  fs.rmSync(STATE, { force: true });
  const clean = await walk(['bank-cleanup', '--run'], billRoutes(copy));
  assert.equal(clean.code, W.EXIT.PASS, clean.lines.join('\n'));
  assert.deepEqual([clean.writes.length, copy[0].status], [1, 'cancelled']);
});

test('bank-cleanup leaves the bills of another run, maker or supplier alone', async () => {
  const others = [walkBill({ bill_number: 'SYNTHETIC-E2E-b2b20261206-5' }), walkBill({ created_by: { id: OTHER } }), walkBill({ supplier: { id: ACC } })];
  const r = await walk(['bank-cleanup', '--run'], billRoutes(others));
  assert.deepEqual([r.code, r.writes.length], [W.EXIT.PASS, 0], r.lines.join('\n'));
  assert.deepEqual(W.walkBills([walkBill({ created_by: null })], { supplierId: SUP, maker: null }), []);
});

test('bank-bill writes nothing when an identity cannot sign in or the case is not the rehearsal agency\'s', async () => {
  for (const who of ['money', 'checker']) {
    const r = await walk(['bank-bill', '--run'], billRoutes([], { [`${who} GET staff/me`]: { status: 401, data: {} } }));
    assert.deepEqual([r.code, r.writes.length], [W.EXIT.ERROR, 0]);
  }
  for (const tc of [{ ...AGENCY_CASE, party_tenant_id: ACC }, { channel: 'b2b' }, { ...AGENCY_CASE, channel: 'b2c' }]) {
    const r = await walk(['bank-bill', '--run'], billRoutes([walkBill()], { 'owner GET trip-cases/TC-000040': tc }));
    assert.deepEqual([r.code, r.writes.length], [W.EXIT.REFUSED, 0]);
  }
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

test('supplier-pending saves the code at once; supplier-cleanup switches the leftover off, and only its own', async () => {
  fs.rmSync(STATE, { force: true });
  const died = await walk(['supplier-pending', '--run'], {
    'custom GET staff/me': { role: 'custom_product_ops_accounting' },
    'custom POST suppliers': { status: 201, data: { code: 'SUP-000951', status: 'pending' } },
    'custom POST suppliers/SUP-000951/activate': () => { throw new Error('browser closed'); },
    'custom POST suppliers/SUP-000951/deactivate': () => { throw new Error('browser closed'); },
  });
  assert.equal(died.code, W.EXIT.ERROR);
  assert.equal(JSON.parse(fs.readFileSync(STATE, 'utf8')).pendingSupplier, 'SUP-000951');
  const own = (code, over = {}) => ({ code, company_name: `${W.PENDING_NAME} 1`, created_by: ME, status: 'pending', ...over });
  const routes = (listed) => ({
    'custom GET staff/me': { cis_user_id: ME },
    'owner GET suppliers/SUP-000951': { status: 200, data: own('SUP-000951') },
    'owner GET suppliers': (_, p) => ({ items: listed.filter((s) => p.includes(`status=${s.status}`)) }),
    'custom POST suppliers/SUP-000951/deactivate': { status: 200, data: { status: 'inactive' } },
    'custom POST suppliers/SUP-000952/deactivate': { status: 200, data: { status: 'inactive' } },
  });
  const dry = await walk(['supplier-cleanup'], routes([]));
  assert.deepEqual([dry.code, dry.writes.length], [W.EXIT.PASS, 0]);
  const listed = [own('SUP-000952', { status: 'active' }), own('SUP-000953', { created_by: OTHER }), own('SUP-000954', { company_name: 'SYNTHETIC hotel DMC' })];
  const r = await walk(['supplier-cleanup', '--run'], routes(listed));
  assert.equal(r.code, W.EXIT.PASS, r.lines.join('\n'));
  assert.deepEqual(r.writes.map((c) => c.path), ['suppliers/SUP-000951/deactivate', 'suppliers/SUP-000952/deactivate']);
  assert.equal(JSON.parse(fs.readFileSync(STATE, 'utf8')).pendingSupplier, null);
});

test('price-self: refused before any write for every session that is not the business owner; flagged for her', async () => {
  const no = await walk(['price-self', '--tour', PLAN, '--run'], { 'owner GET staff/me/self-approval': { is_business_owner: false, approve: false } });
  assert.deepEqual([no.code, no.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(no.lines.join('\n'), /self_approval\.py/);
  const version = { id: VER, label: 'SYNTHETIC x', status: 'published', owner_self_approved: true, created_by: { id: ME }, approved_by: { id: ME }, diff_sha256: 'ab'.repeat(32) };
  const real = await walk(['price-self', '--tour', PLAN, '--run'], {
    'owner GET staff/me/self-approval': { is_business_owner: true, approve: true },
    [`owner GET catalog/trip-plans/${PLAN}`]: { title: 'Hill tour', sellable: false },
    [`owner GET catalog/trip-plans/${PLAN}/price-versions`]: { items: [] },
  });
  assert.deepEqual([real.code, real.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(real.report.error, /SYNTHETIC/);
  const yes = await walk(['price-self', '--tour', PLAN, '--run'], {
    'owner GET staff/me/self-approval': { is_business_owner: true, approve: true },
    [`owner GET catalog/trip-plans/${PLAN}`]: { title: 'SYNTHETIC hill tour', sellable: false },
    [`owner GET catalog/trip-plans/${PLAN}/price-versions`]: { items: [{ status: 'withdrawn' }] },
    [`owner POST catalog/trip-plans/${PLAN}/price-versions`]: { status: 201, data: { id: VER } },
    [`owner PUT catalog/price-versions/${VER}`]: {},
    [`owner POST catalog/price-versions/${VER}/submit`]: {},
    [`owner GET catalog/price-versions/${VER}`]: { status: 200, data: version },
    [`owner POST catalog/price-versions/${VER}/approve`]: { status: 200, data: version },
    'owner GET audit-logs': { items: [{ entity_id: VER, action: 'price_version.approved', after: { owner_self_approved: true } }] },
  });
  assert.equal(yes.code, W.EXIT.WAITING, yes.lines.join('\n')); // a second person withdraws it
  assert.deepEqual(W.priceTourProblems({ title: 'SYNTHETIC x', sellable: true }, { items: [{ status: 'published' }] }).length, 2);
  assert.match(W.selfApprovalProblems({ ...version, owner_self_approved: false }, { items: [] }).join(), /not set.*does not list/);
});

const registry = (over = {}, two = false) => ({ two_person_approval: two, settings: [{ key: W.SETTING, value: false, approved_version: 3, proposals: [], ...over }] });
const workspace = (over = {}) => ({ entry_origin: 'manual', state: 'draft', has_draft: true, facts: { name: 'SYNTHETIC hill tour' }, published_at: null, ...over });
const WS = `cis GET content-workspace/tours/${TOUR}`;
const SETTINGS = 'cis GET settings/registry';

test('publish-on: needs the acknowledgement, a synthetic draft and one-person settings', async () => {
  const routes = (o = {}) => {
    let on = false;
    return { [WS]: workspace(), [SETTINGS]: () => registry({ value: on }), [`cis POST ${W.SETTING_PATH}`]: () => { on = true; return { status: 200, data: { status: 'approved', version: 4 } }; }, ...o };
  };
  const noAck = await walk(['publish-on', '--run'], routes());
  assert.deepEqual([noAck.code, noAck.writes.length], [W.EXIT.REFUSED, 0]);
  const ok = await walk(['publish-on', '--run', '--ack-person-turns-off'], routes());
  assert.equal(ok.code, W.EXIT.PASS, ok.lines.join('\n'));
  assert.equal(ok.writes[0].body.base_version, 3);
  assert.deepEqual(JSON.parse(fs.readFileSync(STATE, 'utf8')).publish, { tour: TOUR, previous: false, on_at: NOW.toISOString(), version: 4 });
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

test('publish-second --run needs --paid: the publish queues a paid atomize job', async () => {
  const routes = { [WS]: workspace(), 'second GET session': { role: 'content_lead', read_only: false },
    [`second GET tours/${TOUR}/draft`]: { draft: { id: DRAFT, checks_passed: true }, two_person_publish: true, publish_refusal: null },
    [`second POST tours/${TOUR}/draft/publish`]: { published: true } };
  const free = await walk(['publish-second', '--run'], routes);
  assert.deepEqual([free.code, free.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(free.report.error, /--paid/);
  const paid = await walk(['publish-second', '--run', '--paid'], routes);
  assert.deepEqual([paid.code, paid.writes.length], [W.EXIT.PASS, 1], paid.lines.join('\n'));
});

test('publish-verify and publish-cleanup: dated against the switch; retired, proposed off, then a person approves', async () => {
  fs.writeFileSync(STATE, JSON.stringify({ publish: { on_at: '2026-12-16T02:00:00Z', version: 3 } }));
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

test('publish-cleanup waits while the switch is in force, and proposes Off only for the version this walk approved', async () => {
  const routes = (over) => ({ [WS]: workspace({ state: 'retired' }), [SETTINGS]: registry({ value: true, ...over }), [`cis POST ${W.SETTING_PATH}`]: { status: 200, data: {} } });
  const save = (publish) => fs.writeFileSync(STATE, JSON.stringify({ publish }));
  const mine = { on_at: '2026-12-16T02:00:00Z', version: 3 };
  save(mine);
  const dry = await walk(['publish-cleanup'], routes());
  assert.deepEqual([dry.code, dry.writes.length], [W.EXIT.WAITING, 0]);
  const open = await walk(['publish-cleanup', '--run'], routes({ proposals: [{ status: 'proposed' }] }));
  assert.deepEqual([open.code, open.writes.length], [W.EXIT.WAITING, 0]);
  for (const other of [undefined, { on_at: mine.on_at }, { ...mine, version: 2 }]) { // no walk, an old state file, a later change by someone
    save(other);
    const r = await walk(['publish-cleanup', '--run'], routes());
    assert.deepEqual([r.code, r.writes.length], [W.EXIT.WAITING, 0]);
    assert.match(r.report.person[0], /not by this walk/);
  }
});

// ── AA-1429: the Content Team sends for approval, the E2E owner publishes ──

const CWS = `content GET content-workspace/tours/${TOUR}`;
const CD = `content GET tours/${TOUR}/draft`;
const TEAM_SESSION = { 'content GET session': { role: 'content', read_only: true, reason: 'e2e', content_publish: 'approval_required' } };
const openDraft = (over = {}, top = {}) => ({ draft: { id: DRAFT, checks_passed: null, sent_for_approval: null, fields: { aa_summary: 'An invented summary.' }, ...over },
  live: null, diff: [], publish_refusal: 'approval_required', two_person_publish: false, ...top });

test('content-save: the Content Team saves the draft text unchanged; refused before any write off its scope', async () => {
  const routes = (o = {}) => ({ ...TEAM_SESSION, [CWS]: workspace(), [CD]: openDraft(), [`content PUT tours/${TOUR}/draft`]: (b) => ({ status: 200, data: { saved: b } }), ...o });
  const dry = await walk(['content-save'], routes());
  assert.deepEqual([dry.code, dry.writes.length], [W.EXIT.PASS, 0]);
  const ok = await walk(['content-save', '--run'], routes());
  assert.equal(ok.code, W.EXIT.PASS, ok.lines.join('\n'));
  assert.deepEqual(ok.writes[0].body.fields, { aa_summary: 'An invented summary.' });
  assert.match(ok.writes[0].body.reason, /^SYNTHETIC AA-1429/);
  assert.equal(JSON.parse(fs.readFileSync(STATE, 'utf8')).content.saved_at, NOW.toISOString());
  for (const o of [
    { 'content GET session': { role: 'content_lead', content_publish: 'publishes' } },        // not the Content Team role
    { 'content GET session': { role: 'content', content_publish: null } },                     // not routed to approval
    { [CWS]: workspace({ facts: { name: 'Hill tour' } }) },                                     // not synthetic
    { [CWS]: workspace({ entry_origin: 'sheet' }) },
    { [CWS]: workspace({ state: 'retired' }) },
    { [CD]: { draft: null, live: null, diff: [] } },                                            // no open draft
    { [CD]: openDraft({}, { live: { id: 'x' }, diff: [] }) },                                   // equals the live version
  ]) {
    const r = await walk(['content-save', '--run'], routes(o));
    assert.deepEqual([r.code, r.writes.length], [W.EXIT.REFUSED, 0], JSON.stringify(o));
  }
});

test('content-submit: only after the checks passed; records the send', async () => {
  const P = `content POST tours/${TOUR}/draft/send`;
  const notYet = await walk(['content-submit', '--run'], { ...TEAM_SESSION, [CWS]: workspace(), [CD]: openDraft() });
  assert.deepEqual([notYet.code, notYet.writes.length], [W.EXIT.REFUSED, 0]);
  assert.match(notYet.lines.join('\n'), /publish-checks --run --paid/);
  let sent = false;
  const r = await walk(['content-submit', '--run'], { ...TEAM_SESSION, [CWS]: workspace(),
    [CD]: () => openDraft({ checks_passed: true, sent_for_approval: sent ? { by: 'admin:x', at: '2026-12-16T03:00:01Z', current: true } : null }),
    [P]: () => { sent = true; return { status: 200, data: { already_sent: false } }; } });
  assert.equal(r.code, W.EXIT.PASS, r.lines.join('\n'));
  assert.equal(JSON.parse(fs.readFileSync(STATE, 'utf8')).content.sent_at, '2026-12-16T03:00:01Z');
  const lost = await walk(['content-submit', '--run'], { ...TEAM_SESSION, [CWS]: workspace(), [CD]: openDraft({ checks_passed: true }), [P]: { status: 409, data: { detail: { code: 'checks_not_passed' } } } });
  assert.equal(lost.code, W.EXIT.FAIL);
});

test('content-publish-refused: the server says approval_required and the publish is refused 403; a publish fails loudly', async () => {
  const P = `content POST tours/${TOUR}/draft/publish`;
  for (const code of ['e2e_read_only', 'approval_required']) {
    const r = await walk(['content-publish-refused', '--run'], { ...TEAM_SESSION, [CWS]: workspace(), [CD]: openDraft(), [P]: { status: 403, data: { detail: code } } });
    assert.equal(r.code, W.EXIT.PASS, r.lines.join('\n'));
  }
  let live = false;
  const bad = await walk(['content-publish-refused', '--run'], { ...TEAM_SESSION, [CWS]: () => workspace(live ? { state: 'live', published_at: NOW.toISOString() } : {}), [CD]: openDraft(),
    [P]: () => { live = true; return { status: 200, data: { published: true } }; } });
  assert.equal(bad.code, W.EXIT.FAIL);
  assert.ok(bad.lines.some((l) => /FAIL content-team-publish-refused .*PUBLISHED/.test(l)));
  const other = await walk(['content-publish-refused', '--run'], { ...TEAM_SESSION, [CWS]: workspace(), [CD]: openDraft({}, { publish_refusal: null }), [P]: { status: 403, data: { detail: 'e2e_read_only' } } });
  assert.deepEqual([other.code, other.writes.length], [W.EXIT.REFUSED, 0]);   // the server would let it publish: never sent
});

test('owner-publish: only the send content-submit recorded, checks passed, --paid; then live', async () => {
  const D = `cis GET tours/${TOUR}/draft`;
  const P = `cis POST tours/${TOUR}/draft/publish`;
  const at = '2026-12-16T03:00:01Z';
  fs.writeFileSync(STATE, JSON.stringify({ content: { tour: TOUR, sent_at: at } }));
  const waiting = openDraft({ checks_passed: true, sent_for_approval: { by: 'admin:x', at, current: true } }, { publish_refusal: null });
  let live = false;
  const routes = (o = {}) => ({ [WS]: () => workspace(live ? { state: 'live' } : {}), [D]: waiting, [P]: () => { live = true; return { published: true }; }, ...o });
  const free = await walk(['owner-publish', '--run'], routes());
  assert.deepEqual([free.code, free.writes.length], [W.EXIT.REFUSED, 0]);
  const paid = await walk(['owner-publish', '--run', '--paid'], routes());
  assert.equal(paid.code, W.EXIT.PASS, paid.lines.join('\n'));
  for (const d of [
    openDraft({ checks_passed: true, sent_for_approval: { at, current: false } }, { publish_refusal: null }),   // saved since the send
    openDraft({ checks_passed: true, sent_for_approval: { at: '2026-12-16T01:00:00Z', current: true } }, { publish_refusal: null }),   // another send
    openDraft({ checks_passed: null, sent_for_approval: { at, current: true } }, { publish_refusal: null }),
    openDraft({ checks_passed: true, sent_for_approval: { at, current: true } }, { publish_refusal: 'same_person' }),
  ]) {
    live = false;
    const r = await walk(['owner-publish', '--run', '--paid'], routes({ [D]: d }));
    assert.deepEqual([r.code, r.writes.length], [W.EXIT.REFUSED, 0], JSON.stringify(d));
  }
  // The two-person switch on and the owner an editor: the reason names the switch, not only the code.
  const same = W.ownerPublishProblems(openDraft({ checks_passed: true, sent_for_approval: { at, current: true } }, { publish_refusal: 'same_person' }), { sent_at: at });
  assert.match(same.join(), /same_person \(cis\.content\.publish_two_person is on/);
});

test('the AA-1429 writes: the Content Team saves and sends only, the owner publishes; never the reverse', () => {
  const pins = W.newPins();
  pins.tour.add(TOUR);
  pins.refusedPublish.add(TOUR);
  const base = { run: true, pins, today: '2026-12-16' };
  const save = { ...base, step: 'content-save', who: 'content', method: 'PUT', path: `tours/${TOUR}/draft`, body: { fields: { aa_summary: 'x' }, reason: 'SYNTHETIC r' } };
  assert.notEqual(W.assertWrite(save), 'read');
  for (const bad of [{ body: { fields: { aa_name: 'x' }, reason: 'SYNTHETIC r' } }, { body: { fields: { aa_summary: 'x' }, reason: 'r' } },
    { body: { fields: { aa_summary: 'x' }, reason: 'SYNTHETIC r', expected: {} } }, { who: 'cis' }, { path: `tours/${DRAFT}/draft` }, { run: false }]) {
    assert.throws(() => W.assertWrite({ ...save, ...bad }), /refused/, JSON.stringify(bad));
  }
  const send = { ...base, step: 'content-submit', who: 'content', method: 'POST', path: `tours/${TOUR}/draft/send` };
  assert.notEqual(W.assertWrite(send), 'read');
  assert.throws(() => W.assertWrite({ ...send, path: `tours/${TOUR}/draft/publish` }), /refused/);
  assert.notEqual(W.assertWrite({ ...base, step: 'content-publish-refused', who: 'content', method: 'POST', path: `tours/${TOUR}/draft/publish` }), 'read');
  assert.notEqual(W.assertWrite({ ...base, step: 'owner-publish', who: 'cis', method: 'POST', path: `tours/${TOUR}/draft/publish` }), 'read');
  assert.throws(() => W.assertWrite({ ...base, step: 'owner-publish', who: 'content', method: 'POST', path: `tours/${TOUR}/draft/publish` }), /refused/);
  assert.throws(() => W.assertWrite({ ...base, step: 'content-submit', who: 'cis', method: 'POST', path: `tours/${TOUR}/draft/send` }), /refused/);
  assert.equal(signin.CIS_ROLES['cis-content'], 'content');
  assert.equal(signin.STAFF['cis-content'].prefix, 'inbound-admin/');
});

test('cisRoleAlive: the session must hold the role and be of the identity\'s own address', async () => {
  const jwt = (claims) => `h.${Buffer.from(JSON.stringify(claims)).toString('base64url')}.s`;
  const page = (role, token) => ({ goto: async () => {}, url: () => `${signin.CIS}/admin/today`, context: () => ({
    request: { get: async () => ({ status: () => 200, json: async () => ({ role }) }) },
    cookies: async () => (token ? [{ name: 'cis_admin_token', value: token }] : []) }) });
  const { email } = signin.STAFF['cis-owner'];
  const alive = (role, token) => signin.cisRoleAlive(page(role, token), 'admin', email);
  assert.equal(await alive('admin', jwt({ email: email.toUpperCase() })), true);
  assert.equal(await alive('content_lead', jwt({ email })), false);
  for (const token of [jwt({ email: 'someone.else@example.invalid' }), jwt({}), 'not-a-token', null]) assert.equal(await alive('admin', token), false);
});
