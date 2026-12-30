// Unit tests of the B2B booking pipeline rehearsal (AA-1355, tools/uat/b2b-e2e.cjs, tools/uat/lib/b2b-e2e.cjs). No
// browser, no network, no AWS:   node --test tools/uat/tests/*.test.cjs
// Every name, id, code and amount below is invented.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');

const fs = require('fs');
const os = require('os');
const path = require('path');

const SCRATCH = fs.mkdtempSync(path.join(os.tmpdir(), 'b2b-e2e-test-'));
process.env.UAT_B2B_STATE_FILE = path.join(SCRATCH, 'state.json');
process.env.UAT_B2B_KEPT_FILE = path.join(SCRATCH, 'kept-case.json');
const L = require('../lib/b2b-e2e.cjs');
const { codeOf, findKey, Run, execute } = require('../b2b-e2e.cjs');

const P = 'https://portal.example-lumi.lumiguides.it.com';
const C = 'https://go.example-lumi.lumiguides.it.com';
const B = 'https://booking.example-lumi.lumiguides.it.com';
const PID = '0b9e7a3c-1f2d-4c5b-8a6e-7d8c9b0a1f2e';
const TRIP = '1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f';
const OPT_C = '2d3e4f5a-6b7c-4d8e-9f0a-1b2c3d4e5f60';
const OPT_H = '3e4f5a6b-7c8d-4e9f-8a1b-2c3d4e5f6071';
const SUP_C = '4f5a6b7c-8d9e-4f0a-9b2c-3d4e5f607182';
const SUP_H = '5a6b7c8d-9e0f-4a1b-8c3d-4e5f60718293';

const sr = (code, supplierId, name, extra = {}) => ({ code, proposal_ref: `crm-proposal:${PID}`, supplier_id: supplierId,
  supplier_name: name, status: 'open', mail_status: 'no_email', ...extra });
const item = (lineRef, net, cur = 'USD') => ({ line_ref: lineRef, net_amount: net, net_currency: cur, description: 'Lantern Ridge stay' });

test('parseArgs: one mode, two different tours, env and hand-off fallbacks, staff identities', () => {
  const a = L.parseArgs(['--run', '--contract-tour', 'tour-lantern-5d', '--hand-tour', 'tour-ember-4d'], {});
  assert.equal(a.mode, 'run');
  assert.equal(a.daysAhead, L.DEFAULTS.daysAhead);
  assert.equal(a.staff, 'booking-staff');
  assert.equal(L.parseArgs(['--check'], { UAT_B2B_CONTRACT_TOUR: 'tour-a', UAT_B2B_HAND_TOUR: 'tour-b' }).handTour, 'tour-b');
  assert.equal(L.parseArgs(['--check'], {}, { contract_tour: 'tour-a', hand_tour: 'tour-b' }).contractTour, 'tour-a');
  assert.equal(L.parseArgs(['--cleanup'], {}).mode, 'cleanup'); // cleanup needs no tour
  assert.throws(() => L.parseArgs([], {}), /usage/);
  assert.throws(() => L.parseArgs(['--run', '--check'], {}), /one mode/);
  assert.throws(() => L.parseArgs(['--run', '--hand-tour', 'tour-b'], {}), /--contract-tour is required/);
  assert.throws(() => L.parseArgs(['--run', '--contract-tour', 'x', '--hand-tour', 'x'], {}), /two different/);
  assert.throws(() => L.parseArgs(['--run', '--contract-tour', 'a b', '--hand-tour', 'x'], {}), /not a tour id/);
  assert.throws(() => L.parseArgs(['--cleanup', '--days-ahead', '5'], {}), /--days-ahead/);
  assert.throws(() => L.parseArgs(['--cleanup', '--days-ahead', '13'], {}), /between 14 and 330/);
  assert.equal(L.parseArgs(['--cleanup', '--days-ahead', '20'], {}).daysAhead, 20); // AA-1361: a late booking run
  assert.throws(() => L.parseArgs(['--cleanup', '--staff', 'cis-admin'], {}), /--staff/);
  assert.throws(() => L.parseArgs(['--cleanup', '--bogus'], {}), /unknown argument/);
  // AA-1411: the synthetic DMC e-mail step, by flag or by the link proof's env; never with a cleanup
  assert.equal(L.parseArgs(['--check'], { UAT_B2B_CONTRACT_TOUR: 'tour-a', UAT_B2B_HAND_TOUR: 'tour-b' }).dmcEmail, false);
  assert.equal(L.parseArgs(['--check', '--set-synthetic-dmc-email'], {}, { contract_tour: 'tour-a', hand_tour: 'tour-b' }).dmcEmail, true);
  assert.equal(L.parseArgs(['--run'], { AA1411_DMC_EMAIL: '1' }, { contract_tour: 'tour-a', hand_tour: 'tour-b' }).dmcEmail, true);
  assert.equal(L.parseArgs(['--run'], { AA1411_DMC_EMAIL: '0' }, { contract_tour: 'tour-a', hand_tour: 'tour-b' }).dmcEmail, false);
  assert.throws(() => L.parseArgs(['--cleanup', '--set-synthetic-dmc-email'], {}), /--run or --check/);
});

test('run tags count up per day; the lead is invented; the trip plan chains the two tours', () => {
  const day = new Date('2026-12-05T03:00:00Z');
  assert.equal(L.nextRun(null, day), 'b2b20261205-1');
  assert.equal(L.nextRun('b2b20261205-3', day), 'b2b20261205-4');
  assert.equal(L.nextRun('b2b20261204-9', day), 'b2b20261205-1');
  const t = L.traveller('b2b20261205-1');
  assert.ok(L.inventedAddress(t.email));
  assert.equal(t.phone, '+442079460000'); // Ofcom drama range 020 7946 0000-0999
  assert.equal(L.traveller('b2b20261205-1', 1007).phone, '+442079460007');
  assert.notEqual(L.traveller('b2b20261205-1', 1).email, t.email); // a retry is a new address too
  assert.ok(L.inventedPhone(t.phone) && L.inventedPhone(L.traveller('x', 999).phone));
  assert.ok(!L.inventedPhone('+442079461000') && !L.inventedPhone('+84912345678') && !L.inventedPhone(null));
  assert.equal(L.phoneSeed(41, 'b2b20261205-1'), 41);
  assert.equal(L.phoneSeed(1041, 'b2b20261205-1'), 41);
  const seeded = L.phoneSeed(undefined, 'b2b20261205-2');
  assert.ok(Number.isInteger(seeded) && seeded >= 0 && seeded < 1000);
  assert.equal(L.phoneSeed(null, 'b2b20261205-2'), seeded); // no state kept: the same run tag, the same seed
  assert.ok(!L.inventedAddress('someone@example.com'));
  assert.ok(!L.inventedAddress('a@b.invalid c@d.invalid'));
  assert.deepEqual(L.tripPlan('2026-12-05', 120, 5, 4), { start: '2027-04-04', end: '2027-04-12', contractDay: 1, handDay: 6, days: 9 });
  assert.throws(() => L.tripPlan('2026-12-05', 120, 0, 4), /number of days/);
  assert.equal(L.dayIn(new Date('2026-12-05T20:00:00Z')), '2026-12-06'); // ICT is UTC+7
});

test('checkProduct: FIT only, a trip plan component and a number of days', () => {
  const ok = { has_fixed_departures: false, components: [{ component_id: 'tp:abc', kind: 'trip_plan' }], tour: { duration_days: 5, title: 'Lantern Ridge' } };
  assert.deepEqual(L.checkProduct('t', ok), { componentId: 'tp:abc', days: 5, title: 'Lantern Ridge' });
  assert.throws(() => L.checkProduct('t', { ...ok, has_fixed_departures: true }), /FIT/);
  assert.throws(() => L.checkProduct('t', { ...ok, components: [{ component_id: 'rt:x', kind: 'hotel_room' }] }), /trip plan/);
  assert.throws(() => L.checkProduct('t', { ...ok, tour: {} }), /number of days/);
});

test('checkPlanSuppliers: only synthetic supply (components, DMC packages), a DMC for the hand-priced tour', () => {
  const synth = { id: SUP_H, code: 'SUP-000901', name: 'SYNTHETIC Ember DMC' };
  const real = { id: SUP_C, code: 'SUP-000902', name: 'Ember Valley Tours' };
  assert.ok(L.checkPlanSuppliers('hand', { supplier: synth }, null).ok);
  assert.match(L.checkPlanSuppliers('hand', { supplier: null }, null).reason, /no operating DMC/);
  assert.match(L.checkPlanSuppliers('hand', { supplier: real }, null).reason, /not a synthetic/);
  // Booking's trip plan read names the supplier company_name (live shape { id, code, company_name, status }, S306)
  const live = { id: SUP_H, code: 'SUP-000901', company_name: 'SYNTHETIC Ember DMC', status: 'active' };
  const hand = L.checkPlanSuppliers('hand', { supplier: live }, null);
  assert.ok(hand.ok);
  assert.deepEqual(hand.supplier, { id: SUP_H, code: 'SUP-000901', name: 'SYNTHETIC Ember DMC', status: 'active' });
  assert.match(L.checkPlanSuppliers('hand', { supplier: { ...live, company_name: 'Ember Valley Tours' } }, null).reason, /not a synthetic/);
  assert.match(L.checkPlanSuppliers('contract', { supplier: { ...live, company_name: 'Ember Valley Tours' } }, { items: [] }).reason, /not synthetic/);
  assert.equal(L.planSupplierOf(null), null);
  // the components answer labels each row with its record code first (live shape, S305)
  const comps = { items: [{ label: 'HTL-000901 SYNTHETIC Lantern Lodge · SYNTHETIC Double' }, { label: 'SVC-000902 SYNTHETIC river walk' }] };
  assert.equal(L.componentName(comps.items[0]), 'SYNTHETIC Lantern Lodge · SYNTHETIC Double');
  assert.equal(L.componentName({ hotel_name: 'SYNTHETIC Lodge' }), 'SYNTHETIC Lodge');
  assert.equal(L.componentName(null), null);
  assert.ok(L.checkPlanSuppliers('contract', { supplier: null }, comps).ok);
  assert.match(L.checkPlanSuppliers('contract', { supplier: null }, { items: [{ label: 'HTL-000903 Lantern Lodge' }] }).reason, /not on synthetic/);
  assert.match(L.checkPlanSuppliers('contract', { supplier: real }, comps).reason, /not synthetic/);
  assert.match(L.checkPlanSuppliers('contract', { supplier: null }, { items: [] }).reason, /neither/);
  // a DMC package tour: no component, one active package service of a synthetic DMC
  const services = { items: [
    { service_type: 'package', source_id: 'tour-lantern-5d', status: 'active', supplier_id: SUP_C, supplier_code: 'SUP-000904', supplier_name: 'SYNTHETIC Lantern DMC' },
    { service_type: 'package', source_id: 'tour-other', status: 'active', supplier_id: SUP_H, supplier_code: 'SUP-000905', supplier_name: 'Other DMC' },
    { service_type: 'activity', source_id: 'tour-lantern-5d', status: 'active', supplier_name: 'Other DMC' },
    { service_type: 'package', source_id: 'tour-lantern-5d', status: 'inactive', supplier_name: 'Old DMC' },
  ] };
  const pkgs = L.packagesOf(services, 'tour-lantern-5d');
  assert.equal(pkgs.length, 1);
  const pkg = L.checkPlanSuppliers('contract', { supplier: null }, { items: [] }, pkgs);
  assert.ok(pkg.ok);
  assert.equal(pkg.supplier.code, 'SUP-000904');
  assert.match(L.checkPlanSuppliers('contract', { supplier: null }, { items: [] }, [{ ...pkgs[0], supplier_name: 'Lantern DMC' }]).reason, /package/);
});

test('checkRequests: one per DMC, synthetic, both tours asked, the hand tour alone in its request', () => {
  const srs = [sr('SR-000101', SUP_C, 'SYNTHETIC Lantern Supply'), sr('SR-000102', SUP_H, 'SYNTHETIC Ember DMC')];
  const details = { 'SR-000101': { items: [item(OPT_C, '450.00')] }, 'SR-000102': { items: [item(OPT_H, null)] } };
  const ok = L.checkRequests(srs, details, { contractOptionId: OPT_C, handOptionId: OPT_H });
  assert.deepEqual(ok.problems, []);
  assert.equal(ok.hand.code, 'SR-000102');
  assert.deepEqual(ok.contract.map((r) => r.code), ['SR-000101']);
  const dup = L.checkRequests([...srs, sr('SR-000103', SUP_H, 'SYNTHETIC Ember DMC')], { ...details, 'SR-000103': { items: [] } },
    { contractOptionId: OPT_C, handOptionId: OPT_H });
  assert.ok(dup.problems.some((p) => /2 live requests/.test(p)));
  const realOne = L.checkRequests([sr('SR-000101', SUP_C, 'Lantern Supply'), srs[1]], details, { contractOptionId: OPT_C, handOptionId: OPT_H });
  assert.ok(realOne.problems.some((p) => /not synthetic/.test(p)));
  const mixed = L.checkRequests([srs[1]], { 'SR-000102': { items: [item(OPT_H, null), item(OPT_C, '450.00')] } },
    { contractOptionId: OPT_C, handOptionId: OPT_H });
  assert.ok(mixed.problems.some((p) => /asks both tours/.test(p)));
  assert.ok(L.checkRequests([], {}, { contractOptionId: OPT_C, handOptionId: OPT_H }).problems.some((p) => /no supplier request/.test(p)));
  // requestsFor keeps this proposal's live requests only
  const rows = [...srs, sr('SR-000104', SUP_C, 'x', { status: 'cancelled' }), { ...srs[0], code: 'SR-000105', proposal_ref: 'crm-proposal:other' }];
  assert.deepEqual(L.requestsFor(rows, PID).map((r) => r.code), ['SR-000101', 'SR-000102']);
});

test('newNet: +20 % of the priced nets, half up to cents, one currency', () => {
  assert.deepEqual(L.newNet([item(OPT_C, '450.00'), item(OPT_C, '120.55')]), { amount: '684.66', currency: 'USD', before: '570.55' });
  assert.equal(L.newNet([item(OPT_C, '100.00')], 15).amount, '115.00');
  assert.throws(() => L.newNet([item(OPT_C, null)]), /without a priced net/);
  assert.throws(() => L.newNet([item(OPT_C, '10.00'), item(OPT_C, '5.00', 'VND')]), /currencies/);
  assert.throws(() => L.newNet([]), /without a priced net/);
});

test('findLeaks: supplier names, ids, codes, refs, nets and Booking-internal keys, wherever they sit', () => {
  const requests = [sr('SR-000101', SUP_C, 'SYNTHETIC Lantern Supply', { supplier_ref: 'E2E-run-SR-000101', new_net_amount: '540.00' })];
  const details = { 'SR-000101': { items: [item(OPT_C, '450.00'), item(OPT_C, '0.40')] } };
  const f = L.forbiddenFrom({ requests, details, suppliers: [{ id: SUP_H, code: 'SUP-000901', name: 'SYNTHETIC Ember DMC' }, null], refs: ['E2E-run-SR-000101'] });
  assert.ok(f.amounts.includes(54000) && f.amounts.includes(45000));
  assert.ok(!f.amounts.includes(40)); // below 1.00: too common to mean anything
  const clean = { proposal: { option: { net_amount: '612.00', sell_amount: '765.00', margin_total: '153.00' } }, lines: [{ supplier_name: 'Adventure Asia' }] };
  assert.deepEqual(L.findLeaks(clean, f), []);
  const leaky = {
    a: { note: 'Booked with SYNTHETIC Lantern Supply' },
    b: [{ ref: 'SR-000101' }, { id: SUP_H }],
    c: { price: '540.00', unit: 450 },
    d: { aa: { supplier_ref: null } },
    e: { cost_amount: 450 },
  };
  const found = L.findLeaks(leaky, f);
  const at = (p) => found.find((x) => x.path === p);
  assert.equal(at('$.a.note').kind, 'text');
  assert.equal(at('$.b[0].ref').kind, 'text');
  assert.equal(at('$.b[1].id').kind, 'text');
  assert.equal(at('$.c.price').kind, 'amount');
  assert.equal(at('$.c.unit'), undefined); // a bare number under a key that is not money
  assert.equal(at('$.d.aa.supplier_ref').kind, 'key');
  assert.equal(at('$.e.cost_amount').kind, 'amount');
  assert.ok(found.every((x) => !('value' in x))); // the value itself is never reported
  assert.equal(L.findTextLeaks('AA updated the price after the supplier confirmed', f), 0);
  // the reference, the request code inside it and the DMC's name
  assert.equal(L.findTextLeaks('Ref E2E-run-SR-000101 from SYNTHETIC Ember DMC', f), 3);
});

test('findIdentity: the traveller in a supplier-side payload, case-insensitive, name / address / local part', () => {
  const person = L.traveller('b2b20261205-1');
  assert.deepEqual(L.findIdentity({ items: [{ description: '2 adults, 5 nights, Lantern Lodge' }] }, person), []);
  const hit = L.findIdentity({ items: [{ description: `Guest ${person.name.toUpperCase()}` }, { note: person.email.split('@')[0] }] }, person);
  assert.deepEqual(hit.map((h) => h.path), ['$.items[0].description', '$.items[1].note']);
  // the phone, whatever its formatting
  const phoned = L.findIdentity({ a: 'call +44 20 7946 0000', b: 'tel 020-7946-0000', c: 'ref 7946', d: 'pax 2' }, person);
  assert.deepEqual(phoned.map((h) => h.path), ['$.a', '$.b']);
  assert.deepEqual(L.findIdentity({ a: '+44 20 7946 0001' }, person), []);
});

test('checkFinal: applied, higher, change = contract line x 20 % (same margin), with the fallbacks', () => {
  const view = { status: 'applied', direction: 'higher', b2b_total: '1722.00', b2b_provisional_total: '1600.00', b2b_change: '122.00', currency: 'USD' };
  const ok = L.checkFinal(view, { contractLine: '610.00', handLine: '990.00' });
  assert.ok(ok.ok, ok.problems.join('; '));
  assert.equal(ok.expected, '122.00');
  assert.ok(ok.mapped);
  const off = L.checkFinal({ ...view, b2b_total: '1800.00', b2b_change: '200.00' }, { contractLine: '610.00', handLine: '990.00' });
  assert.ok(off.problems.some((p) => /not the contract line/.test(p)));
  const unmapped = L.checkFinal(view, { contractLine: '500.00', handLine: '500.00' });
  assert.ok(unmapped.ok && !unmapped.mapped);
  assert.ok(L.checkFinal({ ...view, direction: 'lower' }, { contractLine: '610.00', handLine: '990.00' }).problems.some((p) => /higher/.test(p)));
  assert.ok(L.checkFinal({ ...view, b2b_change: '100.00' }, { contractLine: '610.00', handLine: '990.00' }).problems.some((p) => /b2b_change/.test(p)));
  assert.ok(L.checkFinal({ status: null }, {}).problems.some((p) => /applied/.test(p)));
});

test('pickDepositInvoice and checkInvoice: the booking\'s deposit, issued today, with named terms', () => {
  const HOLD = '6b7c8d9e-0f1a-4b2c-9d4e-5f6071829304';
  const CASE = '7c8d9e0f-1a2b-4c3d-8e5f-607182930415';
  const inv = { number: 'AAT-2026-000123', source_hold_id: HOLD, booking_id: CASE, booking_role: 'deposit', status: 'issued',
    issued_on: '2026-12-05', due_date: '2026-12-10', terms_basis: { source: 'dmc', label: 'DMC terms' } };
  const rows = [{ ...inv, booking_role: 'balance', number: 'AAT-2026-000124' }, inv, { ...inv, booking_id: 'x', source_hold_id: 'y' }];
  assert.equal(L.pickDepositInvoice(rows, [CASE]).number, 'AAT-2026-000123');
  assert.equal(L.pickDepositInvoice(rows, [null, HOLD]).number, 'AAT-2026-000123');
  assert.equal(L.pickDepositInvoice([{ ...inv, status: 'void' }], [CASE]), null);
  assert.equal(L.pickDepositInvoice([{ ...inv, source_hold_id: null }], [CASE]), null); // a monthly draft line
  assert.deepEqual(L.checkInvoice(inv, ['2026-12-05']), []);
  assert.deepEqual(L.checkInvoice({ ...inv, terms_basis: { source: 'aa_default', label: 'AA default' } }, ['2026-12-05']), []);
  assert.ok(L.checkInvoice({ ...inv, issued_on: '2026-12-04' }, ['2026-12-05']).some((p) => /today/.test(p)));
  assert.ok(L.checkInvoice({ ...inv, terms_basis: null }, ['2026-12-05']).some((p) => /terms/.test(p)));
  assert.ok(L.checkInvoice({ ...inv, due_date: '2026-12-01' }, ['2026-12-05']).some((p) => /due date/.test(p)));
  assert.ok(L.checkInvoice({ ...inv, status: 'draft' }, ['2026-12-05']).some((p) => /status/.test(p)));
  assert.deepEqual(L.checkInvoice(null, []), ['no per-booking deposit invoice for the booking']);
});

test('AA-1361 late run: one full invoice, nothing next to it, due before departure; the balance date', () => {
  const HOLD = '6b7c8d9e-0f1a-4b2c-9d4e-5f6071829304';
  const CASE = '7c8d9e0f-1a2b-4c3d-8e5f-607182930415';
  const full = { number: 'AAT-2026-000130', source_hold_id: HOLD, booking_id: CASE, booking_role: 'full', status: 'issued',
    issued_on: '2026-12-07', due_date: '2026-12-10', terms_basis: { source: 'aa_default', label: 'AA default' } };
  assert.ok(L.lateRun(20) && L.lateRun(29) && !L.lateRun(30) && !L.lateRun(L.DEFAULTS.daysAhead));
  assert.deepEqual(L.pickBookingInvoice([full], [CASE], { late: true }), { invoice: full, problems: [] });
  assert.deepEqual(L.pickBookingInvoice([], [CASE], { late: true }), { invoice: null, problems: [] }); // not there yet
  const dep = { ...full, number: 'AAT-2026-000131', booking_role: 'deposit' };
  const split = L.pickBookingInvoice([dep], [CASE], { late: true });
  assert.equal(split.invoice, dep); // a deposit where one full invoice was expected stops the wait and fails
  assert.match(split.problems[0], /deposit AAT-2026-000131.*one full invoice only/);
  assert.match(L.pickBookingInvoice([full, dep], [CASE], { late: true }).problems[0], /deposit/);
  assert.match(L.pickBookingInvoice([full, { ...full, number: 'AAT-2026-000132' }], [HOLD], { late: true }).problems[0], /2 full/);
  assert.deepEqual(L.pickBookingInvoice([{ ...dep, status: 'void' }, full], [CASE], { late: true }).problems, []); // a voided one is gone
  assert.equal(L.pickBookingInvoice([full, dep], [CASE]).invoice, dep); // the usual run still takes the deposit
  // S313: a usual run that finds only a full invoice stops the wait and fails, naming --days-ahead
  const onlyFull = L.pickBookingInvoice([full], [CASE]);
  assert.equal(onlyFull.invoice, full);
  assert.match(onlyFull.problems[0], /full invoice AAT-2026-000130.*--days-ahead/);
  assert.deepEqual(L.pickBookingInvoice([{ ...full, status: 'void' }], [CASE]), { invoice: null, problems: [] });
  assert.deepEqual(L.checkFullInvoice(full, '2026-12-27'), []);
  assert.ok(L.checkFullInvoice({ ...full, due_date: '2026-12-27' }, '2026-12-27').some((p) => /not before the departure/.test(p)));
  assert.ok(L.checkFullInvoice(dep, '2026-12-27').some((p) => /expected full/.test(p)));
  assert.deepEqual(L.checkFullInvoice(null, '2026-12-27'), ['no per-booking full invoice for the late booking']);
  assert.equal(L.balanceDueOn('2026-12-07', '2027-04-06'), '2027-03-07'); // 30 days before the start
  assert.equal(L.balanceDueOn('2026-12-07', '2026-12-27'), '2026-12-14'); // late: a week from today
});

test('deskUrl: the Supplier requests tab, filter All, test data, the request code in the search box', () => {
  assert.equal(L.deskUrl('https://booking.example.test', 'SR-000059'),
    'https://booking.example.test/b2b-desk?tab=supplier-requests&requests=all&test=1&q=SR-000059');
  assert.match(L.deskUrl('https://b.test', 'SR 1&x'), /q=SR%201%26x$/);
});

test('decideWrite: reads pass, app writes only through a rule under its cap, third parties untouched', () => {
  const rules = L.writeRules({ partner: P, client: C, booking: B });
  const counts = {};
  assert.equal(L.decideWrite(rules, counts, 'GET', `${P}/bff/trips/${TRIP}`).allow, true);
  for (let i = 0; i < L.DEFAULTS.phoneTries; i++) assert.equal(L.decideWrite(rules, counts, 'POST', `${P}/bff/trips`).rule, 'trip');
  const again = L.decideWrite(rules, counts, 'POST', `${P}/bff/trips`);
  assert.equal(again.allow, false); // a retry only after a duplicate phone, never more
  assert.match(again.reason, /cap/);
  assert.equal(L.decideWrite(rules, counts, 'DELETE', `${P}/bff/trips/${TRIP}`).allow, false); // method matters
  assert.equal(L.decideWrite(rules, counts, 'POST', `${P}/bff/members`).allow, false);
  assert.equal(L.decideWrite(rules, counts, 'POST', `${C}/crm/public/v1/proposal/hold`).allow, true);
  assert.equal(L.decideWrite(rules, counts, 'POST', `${B}/api/booking/b2b-desk/supplier-requests/SR-000101/answer`).allow, true);
  assert.equal(L.decideWrite(rules, counts, 'POST', `${B}/api/booking/b2b-desk/supplier-requests/SR-000101/remind`).allow, false);
  assert.equal(L.decideWrite(rules, counts, 'POST', `${B}/api/booking/agency-invoices/AAT-2026-000123/void`).allow, false);
  assert.equal(L.decideWrite(rules, counts, 'POST', 'https://telemetry.example.net/collect').allow, true);
  assert.equal(L.decideWrite(rules, counts, 'POST', 'not a url').allow, false);
  assert.equal(L.decideWrite(rules, counts, 'PATCH', `${P}/bff/proposals/${PID}/options/${OPT_C}?x=1`).rule, 'option_sell');
});

test('rulesFor: each phase has its own rules, and caps counted from zero per phase', () => {
  const rules = L.writeRules({ partner: P, client: C, booking: B });
  rules.push({ name: 'session', method: 'POST', re: /^https:\/\/portal\.example-lumi\.lumiguides\.it\.com\/auth\/refresh$/, max: Infinity });
  const pre = L.rulesFor(rules, 'preflight');
  assert.deepEqual(pre.map((r) => r.name), ['dmc_email', 'session']); // the synthetic DMC e-mail only (AA-1411)
  assert.equal(L.decideWrite(pre, {}, 'POST', `${P}/bff/trips`).allow, false); // a preflight writes nothing else
  const clean = L.rulesFor(rules, 'cleanup');
  assert.deepEqual(clean.map((r) => r.name).sort(), [...L.CLEANUP_RULES].sort());
  assert.equal(L.decideWrite(clean, {}, 'POST', `${P}/bff/trips`).allow, false); // a cleanup never creates
  assert.equal(L.decideWrite(clean, {}, 'POST', `${P}/bff/invoices/${PID}/payments`).allow, false);
  assert.equal(L.rulesFor(rules, 'pipeline'), rules);
  // the cleanup of an earlier run used the one proposal withdraw; this run's own cleanup (a new phase) still has it
  const earlier = {};
  assert.equal(L.decideWrite(clean, earlier, 'POST', `${P}/bff/proposals/${PID}/withdraw`).allow, true);
  assert.equal(L.decideWrite(clean, earlier, 'POST', `${P}/bff/proposals/${PID}/withdraw`).allow, false);
  assert.equal(L.decideWrite(clean, {}, 'POST', `${P}/bff/proposals/${PID}/withdraw`).allow, true);
});

test('run state: a fresh state per run, earlier runs carried until clean, cleaned_at only without leftovers', () => {
  const prev = { run: 'b2b20261205-1', phone_seq: 12, trip_id: TRIP, proposal_id: PID, booking_invoice: 'AAT-2026-000123',
    crm_invoice_id: OPT_C, booking_id: SUP_C, requests: ['SR-000101'], answers: [{ code: 'SR-000101' }], options: {},
    cleaned_at: '2026-12-05T02:00:00Z', unclean: [], updated_at: '2026-12-05T02:00:01Z' };
  const fresh = L.startRunState(prev, { run: 'b2b20261205-2', booked: false });
  assert.deepEqual(fresh, { unclean: [], phone_seq: 12, run: 'b2b20261205-2', booked: false, cleaned_at: null, cleanup_leftovers: [] });
  // the earlier run was never cleaned: it is carried, with its own ids, and nothing of it sits at the top level
  const owed = L.startRunState({ ...prev, cleaned_at: null }, { run: 'b2b20261205-2' });
  assert.equal(owed.booking_invoice, undefined);
  assert.equal(owed.unclean.length, 1);
  assert.equal(owed.unclean[0].booking_invoice, 'AAT-2026-000123');
  assert.equal(owed.unclean[0].phone_seq, undefined);
  assert.deepEqual(L.cleanupQueue(owed).map((x) => x.run), ['b2b20261205-1', 'b2b20261205-2']);
  assert.deepEqual(L.cleanupQueue(fresh).map((x) => x.run), ['b2b20261205-2']);
  assert.deepEqual(L.cleanupQueue(null), []);
  // a cleanup with leftovers keeps the run owed; a clean one sets cleaned_at and drops it
  const now = '2026-12-05T05:00:00Z';
  const stuck = L.afterCleanup(owed, 'b2b20261205-2', ['SR-000102 still open'], now);
  assert.equal(stuck.cleaned_at, null);
  assert.deepEqual(stuck.cleanup_leftovers, ['SR-000102 still open']);
  assert.deepEqual(L.cleanupQueue(stuck).map((x) => x.run), ['b2b20261205-1', 'b2b20261205-2']);
  const earlierStuck = L.afterCleanup(stuck, 'b2b20261205-1', ['trip 1c2d3e4f still at proposal'], now);
  assert.deepEqual(earlierStuck.unclean[0].cleanup_leftovers, ['trip 1c2d3e4f still at proposal']);
  const done = L.afterCleanup(L.afterCleanup(earlierStuck, 'b2b20261205-1', [], now), 'b2b20261205-2', [], now);
  assert.equal(done.cleaned_at, now);
  assert.deepEqual(done.unclean, []);
  assert.deepEqual(L.cleanupQueue(done), []);
});

/**
 * A Run with stubbed app calls (no browser): `withdrawFails` makes the proposal withdraw throw like a guard abort;
 * `holdEnds` (AA-1383): a proposal withdraw that went through makes Booking withdraw the open request (hold_released).
 */
function stubRun({ withdrawFails, holdEnds = true }) {
  const run = new Run({ mode: 'run', holdEndMs: 1, pollMs: 1 });
  let released = false;
  run.crm = { PARTNER: P, CLIENT: C, BOOKING: B };
  run.rules = L.writeRules({ partner: P, client: C, booking: B });
  run.setPhase('preflight');
  run.owner = {};
  run.staff = {};
  run.calls = [];
  run.bffRaw = async (method, p) => {
    run.calls.push(`${method} ${p}`);
    if (method === 'GET') return { status: 200, data: { trip: { stage: 'proposal' } } };
    if (p.endsWith('/withdraw') && withdrawFails) throw new TypeError('Failed to fetch');
    if (p.endsWith('/withdraw')) released = holdEnds;
    return { status: 200, data: {} };
  };
  const open = () => (released ? { status: 'cancelled', cancel_reason: 'hold_released' } : {});
  run.bkOk = async () => ({ items: [sr('SR-000101', SUP_C, 'SYNTHETIC Lantern DMC', open()),
    sr('SR-000102', SUP_H, 'SYNTHETIC Ember DMC', { status: 'declined' })] });
  run.bk = async (page, method, p) => { run.calls.push(`${method} ${p}`); return { status: 200, data: {} }; };
  return run;
}

test('cleanup: one refused call never skips the other steps; leftovers keep the run owed until a clean retry', async () => {
  const quiet = console.log;
  console.log = () => {};
  try {
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({ run: 'b2b20261205-1', trip_id: TRIP, proposal_id: PID, cleaned_at: null }));
    const first = stubRun({ withdrawFails: true });
    await first.cleanupAll();
    assert.ok(first.calls.includes(`POST trips/${TRIP}/stage`), 'the Lost move still runs');
    assert.ok(first.calls.includes('POST b2b-desk/supplier-requests/SR-000101/withdraw'), 'the open request is still withdrawn');
    assert.ok(!first.calls.includes('POST b2b-desk/supplier-requests/SR-000102/withdraw')); // declined: left alone
    assert.match(first.checks.find((c) => c.id === 'cleanup-requests').detail, /SR-000101 withdrawn by staff \(fallback\).*no hold end asked/);
    let st = JSON.parse(fs.readFileSync(process.env.UAT_B2B_STATE_FILE, 'utf8'));
    assert.equal(st.cleaned_at, null);
    assert.match(st.cleanup_leftovers[0], /withdraw the proposal/);
    assert.deepEqual(first.writes.map((w) => w.phase), ['preflight', 'cleanup b2b20261205-1']);
    // the retry (a later --run or --cleanup) finds the run still owed and closes it
    const second = stubRun({ withdrawFails: false });
    await second.cleanupAll();
    st = JSON.parse(fs.readFileSync(process.env.UAT_B2B_STATE_FILE, 'utf8'));
    assert.ok(st.cleaned_at);
    assert.deepEqual(L.cleanupQueue(st), []);
    assert.equal(second.checks.find((c) => c.id === 'cleanup-b2b20261205-1').ok, true);
    // AA-1383: the proposal withdraw released the hold, Booking withdrew the request: no staff withdraw
    assert.ok(!second.calls.some((c) => c.startsWith('POST b2b-desk/supplier-requests/')));
    const ended = second.checks.find((c) => c.id === 'cleanup-requests');
    assert.equal(ended.ok, true);
    assert.match(ended.detail, /SR-000101 withdrawn by the hold end/);
  } finally {
    console.log = quiet;
  }
});

test('cleanup: a hold end that leaves a request live falls back to a staff withdraw and fails the check', async () => {
  const quiet = console.log;
  console.log = () => {};
  try {
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({ run: 'b2b20261205-1', trip_id: TRIP, proposal_id: PID, cleaned_at: null }));
    const run = stubRun({ withdrawFails: false, holdEnds: false });
    await run.cleanupAll();
    assert.ok(run.calls.includes('POST b2b-desk/supplier-requests/SR-000101/withdraw'));
    const ended = run.checks.find((c) => c.id === 'cleanup-requests');
    assert.equal(ended.ok, false);
    assert.match(ended.detail, /SR-000101 withdrawn by staff \(fallback\)/);
  } finally {
    console.log = quiet;
  }
});

test('requestEnds: live requests and how the cancelled ones ended (AA-1383)', () => {
  const rows = [
    sr('SR-000201', SUP_C, 'x'),
    sr('SR-000202', SUP_C, 'x', { status: 'confirmed' }),
    sr('SR-000203', SUP_H, 'x', { status: 'cancelled', cancel_reason: 'hold_expired' }),
    sr('SR-000204', SUP_H, 'x', { status: 'cancelled', cancel_reason: 'staff_withdrawn' }),
    sr('SR-000205', SUP_H, 'x', { status: 'cancelled', cancel_reason: 'superseded' }),
    sr('SR-000206', SUP_H, 'x', { status: 'declined' }),
    { ...sr('SR-000207', SUP_C, 'x'), proposal_ref: 'crm-proposal:other' },
  ];
  const e = L.requestEnds(rows, PID);
  assert.deepEqual(e.live.map((r) => r.code), ['SR-000201', 'SR-000202']);
  assert.deepEqual(e.byHoldEnd, ['SR-000203']);
  assert.deepEqual(e.byStaff, ['SR-000204']);
  assert.deepEqual(L.requestEnds(null, PID), { live: [], byHoldEnd: [], byStaff: [] });
});

test('report helpers: verdict, summary, redaction and the error readers', () => {
  const checks = [L.check('a', '1', true, 'fine'), L.check('b', '4', false, 'mail', { warn: true })];
  assert.equal(L.verdict(checks, { finished: true }), 'PASS');
  assert.equal(L.verdict(checks, { finished: false }), 'FAIL');
  assert.equal(L.verdict([...checks, L.check('c', '6', false, 'x')], { finished: true }), 'FAIL');
  assert.equal(L.verdict([], { finished: false, refused: true }), 'REFUSED');
  assert.equal(L.EXIT.REFUSED, 5);
  const summary = L.renderSummary({ checks, verdict: 'PASS', run: 'b2b20261205-1' });
  assert.match(summary, /B2B E2E PASS: 1\/1 checks passed/);
  assert.match(summary, /^warn b /m);
  const red = L.redact(`lead pipeline-lead.x@example.invalid link /c/p/${'A'.repeat(43)} trip ${TRIP}\nsecond line`);
  assert.ok(!red.includes('@') && !red.includes('A'.repeat(43)) && !red.includes(TRIP) && !red.includes('second'));
  assert.equal(L.safeUrl(`${C}/c/p/${'B'.repeat(43)}?x=1`), 'go.example-lumi.lumiguides.it.com/c/p/<token>');
  assert.equal(L.safeUrl(`${P}/bff/trips/${TRIP}/stage`), 'portal.example-lumi.lumiguides.it.com/bff/trips/<id>/stage');
  assert.equal(codeOf({ detail: { error: 'gate_unmet' } }), 'gate_unmet');
  assert.equal(codeOf({ error: 'e2e_read_only' }), 'e2e_read_only');
  assert.equal(codeOf({ detail: 'trip_not_found' }), 'trip_not_found');
  assert.equal(codeOf(null), '');
  assert.deepEqual(findKey({ detail: { extra: [{ override_reasons: ['info_by_phone'] }] } }, 'override_reasons'), ['info_by_phone']);
  assert.equal(findKey({ a: 1 }, 'b'), undefined);
});

test.after(() => fs.rmSync(SCRATCH, { recursive: true, force: true }));

// ── AA-1362 step 10: the supplier payout gate; step 6: the notice where the bell leads and on the builder page ─────

const CASE = '6b7c8d9e-0f1a-4b2c-9d4e-5f6071829304';
const SB1 = '7c8d9e0f-1a2b-4c3d-8e5f-607182930415';
const SB2 = '8d9e0f1a-2b3c-4d4e-9f60-718293041526';
const sb = (id, supplierId, status, extra = {}) => ({ id, code: `SB-0000${id.slice(0, 2)}`, supplier_id: supplierId, status, ...extra });
// The fields Booking lets the E2E pricing maker send on a bill (AA-Booking app/auth/e2e_staff_bodies.py bill_body_ok,
// root ADR 0006a A10e-6): copied here so a body change that Booking would refuse (403 e2e_read_only) fails a test.
const BILL_FIELDS = ['amount', 'bill_number', 'currency', 'due_date', 'issue_date', 'lines', 'supplier_id', 'trip_case'];

test('pickBillable: the contract DMC first, a live booking, confirmed before requested before pending', () => {
  assert.equal(L.pickBillable([], [SUP_C, SUP_H]), null);
  assert.equal(L.pickBillable([sb(SB1, SUP_C, 'cancelled')], [SUP_C]), null);
  const items = [sb(SB1, SUP_H, 'pending'), sb(SB2, SUP_C, 'pending'), sb(CASE, SUP_C, 'requested')];
  assert.deepEqual(L.pickBillable(items, [SUP_C, SUP_H]), { supplierId: SUP_C, booking: items[2] });
  assert.deepEqual(L.pickBillable([items[0]], [SUP_C, SUP_H]), { supplierId: SUP_H, booking: items[0] }); // the hand DMC
  assert.equal(L.pickBillable(items, [null, undefined]), null);
  // S307: Booking's real answer names the supplier as an object (booking_out), with no supplier_id (run b2b20261206-5)
  const real = [{ id: SB1, code: 'SB-000071', status: 'pending', supplier: { id: SUP_H, code: 'SUP-000015', name: 'SYNTHETIC H' } },
    { id: SB2, code: 'SB-000070', status: 'pending', supplier: { id: SUP_C, code: 'SUP-000019', name: 'SYNTHETIC C' } }];
  assert.deepEqual(L.pickBillable(real, [SUP_C, SUP_H]), { supplierId: SUP_C, booking: real[1] });
  assert.equal(L.bookingSupplierId(real[0]), SUP_H);
  assert.equal(L.bookingSupplierId({ supplier_id: SUP_C }), SUP_C);
  assert.equal(L.bookingSupplierId({ supplier: null }), null);
  const why = L.whyNoBillable({ items: [sb(SB1, SUP_H, 'cancelled')], unbooked_items: [{ skip_reason: 'line_not_confirmed' }, { skip_reason: null }] });
  assert.match(why, /1 supplier booking\(s\), 0 live.*not booked: line_not_confirmed/);
});

test('billBody: exactly the shape Booking lets the E2E pricing maker send, marked, one line adding up', () => {
  const body = L.billBody({ run: 'b2b20261206-9', supplierId: SUP_C, caseRef: CASE, today: '2026-12-06',
    line: { id: SB1, net_amount: '2160.5', net_currency: 'usd' } });
  assert.deepEqual(Object.keys(body).sort(), BILL_FIELDS);
  assert.ok(body.bill_number.startsWith(L.SYNTHETIC_SUPPLY_MARK));
  assert.equal(body.bill_number, 'SYNTHETIC-E2E-b2b20261206-9');
  assert.deepEqual(body.lines, [{ supplier_booking_id: SB1, amount: '2160.50' }]);
  assert.equal(body.amount, '2160.50');
  assert.equal(body.currency, 'USD');
  assert.equal(body.due_date, L.addDays('2026-12-06', L.DEFAULTS.billDueDays));
  assert.ok(!('notes' in body) && !('bill_kind' in body)); // a full bill: the payout waits for the full agency payment
  assert.equal(L.billBody({ run: 'r', supplierId: SUP_C, caseRef: CASE, today: '2026-12-06', line: { id: SB1, net_amount: null } }).amount, '1.00');
  assert.equal(L.billBody({ run: 'r', supplierId: SUP_C, caseRef: CASE, today: '2026-12-06', line: { id: SB1, net_amount: '1500000.00', net_currency: 'VND' } }).amount, '1500000');
});

test('payoutProbe: the whole bill by transfer, dated past the day Booking accepts (refused after the gate)', () => {
  const p = L.payoutProbe({ amount: '10.00', today: '2026-12-30' });
  assert.deepEqual(Object.keys(p).sort(), ['amount', 'method', 'paid_on']);
  assert.equal(p.method, 'bank_transfer');
  assert.equal(p.paid_on, L.addDays('2026-12-30', L.DEFAULTS.payoutProbeDaysAhead));
  assert.ok(L.DEFAULTS.payoutProbeDaysAhead > 1); // AA-Booking app/ops/supplier_bills.py MAX_FUTURE_DAYS = 1
});

test('checkPayoutGate: blocked for the unpaid agency balance, Pay off, the attempt refused 409 with the reason', () => {
  const blocked = { payout_gate: { state: 'blocked', need: 'balance', reason: 'agency_balance_unpaid', holds: [{ hold_id: 'h1' }] }, actions: { pay: false } };
  assert.deepEqual(L.checkPayoutGate(blocked, { status: 409, code: 'agency_balance_unpaid' }), { ok: true, problems: [] });
  const open = { payout_gate: { state: 'open', need: 'balance', reason: null, holds: [{ hold_id: 'h1' }] }, actions: { pay: true } };
  const r = L.checkPayoutGate(open, { status: 422, code: 'invalid_paid_on' });
  assert.equal(r.ok, false);
  assert.match(r.problems.join('; '), /gate open.*reason -.*still offers Pay.*let the payout attempt through/);
  assert.match(L.checkPayoutGate(blocked, { status: 201, code: '' }).problems.join(), /RECORDED/);
  assert.match(L.checkPayoutGate(blocked, { status: 409, code: 'agency_deposit_unpaid' }).problems.join(), /409 agency_deposit_unpaid \(expected 409 agency_balance_unpaid\)/);
  assert.match(L.checkPayoutGate({ actions: {} }, null).problems.join('; '), /no payout gate.*answered nothing/);
  assert.match(L.checkPayoutGate({ ...blocked, payout_gate: { ...blocked.payout_gate, holds: [] } }, { status: 409, code: 'agency_balance_unpaid' }).problems.join(), /names no agency booking/);
});

test('noticeVerdict: shown with the direction its live read gave', () => {
  assert.deepEqual(L.noticeVerdict(true, 'higher', 'the builder page'), { ok: true, detail: 'the builder page shows the price update notice (higher)' });
  assert.equal(L.noticeVerdict(true, 'applied', 'x').ok, false); // the amounts were never read
  assert.deepEqual(L.noticeVerdict(false, null, "the trip's builder row"), { ok: false, detail: "no price update notice on the trip's builder row" });
});

test('decideWrite: step 10 makes one of each write on Booking, the cleanup only voids and cancels', () => {
  const rules = L.writeRules({ partner: P, client: C, booking: B });
  const counts = {};
  const bk = (p) => L.decideWrite(rules, counts, 'POST', `${B}/api/booking/${p}`);
  assert.equal(bk(`trip-cases/${CASE}/supplier-bookings/generate`).rule, 'sb_generate');
  assert.equal(bk(`trip-cases/${CASE}/supplier-bookings/generate`).allow, false); // once per run
  assert.equal(bk(`supplier-bookings/${SB1}/request`).rule, 'sb_request');
  assert.equal(bk(`supplier-bookings/${SB1}/confirm`).rule, 'sb_confirm');
  assert.equal(bk('supplier-bills').rule, 'bill');
  assert.equal(bk('supplier-bills').allow, false);
  assert.equal(bk('supplier-bills/BIL-000042/approve').rule, 'bill_approve');
  assert.equal(bk('supplier-bills/BIL-000042/payouts').rule, 'payout_probe');
  assert.equal(bk('supplier-bills/BIL-000042/payouts').allow, false); // one attempt
  assert.equal(bk('supplier-bills/BIL-000042/early-payout').allow, false);
  assert.equal(bk(`trip-cases/${CASE}/supplier-bookings`).allow, false); // no booking by hand
  assert.equal(bk(`supplier-bookings/${SB1}/decline`).allow, false);
  const clean = L.rulesFor(rules, 'cleanup');
  for (const name of ['payout_void', 'bill_cancel', 'sb_cancel']) assert.ok(clean.some((r) => r.name === name), name);
  for (const name of ['sb_generate', 'bill', 'bill_approve', 'payout_probe']) assert.ok(!clean.some((r) => r.name === name), name);
  assert.equal(L.decideWrite(clean, {}, 'POST', `${B}/api/booking/supplier-payouts/SPO-000007/void`).rule, 'payout_void');
});

/** A run whose Booking calls are answered by `answer(who, method, path, body, headers)`; every call is recorded. */
function stubBooking(answer) {
  const run = new Run({ mode: 'run' });
  run.crm = { PARTNER: P, CLIENT: C, BOOKING: B };
  run.run = 'b2b20261206-9';
  run.s = { run: run.run, booking_id: CASE };
  run.tours = { contract: { supplier: { id: SUP_C } }, hand: { supplier: { id: SUP_H } } };
  run.staff = { who: 'booking-staff', goto: async () => {}, getByTestId: () => ({ first: () => ({ waitFor: async () => { throw new Error('none'); } }) }) };
  run.shot = async () => {};
  run.calls = [];
  run.bookingPage = async (who) => ({ ...run.staff, who });
  run.bk = async (page, method, p, body, headers) => {
    run.calls.push({ who: page.who, method, p, body, headers });
    return answer(page.who, method, p, body, headers);
  };
  run.bkOk = async (page, method, p, body, headers) => {
    const r = await run.bk(page, method, p, body, headers);
    if (r.status >= 300) throw new Error(`${method} ${p} answered ${r.status}`);
    return r.data;
  };
  return run;
}

function bookingAnswers({ gate = 'blocked', probe = 409 } = {}) {
  return (who, method, p, body) => {
    const ok = (data, status = 200) => ({ status, data });
    if (p === `trip-cases/${CASE}/supplier-bookings`) return ok({ trip_case: { id: CASE, channel: 'b2b' }, items: [] });
    if (p.endsWith('/generate')) return ok({ created: 2, items: [sb(SB1, SUP_H, 'pending'), sb(SB2, SUP_C, 'pending')] });
    if (p.endsWith('/request')) return ok(sb(SB2, SUP_C, 'requested'));
    if (p.endsWith('/confirm')) return ok(sb(SB2, SUP_C, 'confirmed', { confirmation_ref: body.confirmation_ref }));
    if (p.startsWith('supplier-bills/billable')) return ok({ items: [{ id: SB2, net_amount: '2160.00', net_currency: 'USD' }] });
    if (p === 'supplier-bills') return ok({ code: 'BIL-000042', status: 'received' }, 201);
    if (p.endsWith('/approve')) return ok({ code: 'BIL-000042', status: 'approved' });
    if (p === 'supplier-bills/BIL-000042' && method === 'GET') {
      return ok({ code: 'BIL-000042', payout_gate: { state: gate, need: 'balance', reason: gate === 'blocked' ? 'agency_balance_unpaid' : null,
        holds: [{ hold_id: 'h1', trip_case_code: 'TC-000077' }] }, actions: { pay: gate !== 'blocked' } });
    }
    if (p.endsWith('/payouts')) {
      return probe === 409 ? { status: 409, data: { detail: { error: 'agency_balance_unpaid' } } }
        : { status: 422, data: { detail: { error: 'invalid_paid_on' } } };
    }
    return { status: 404, data: { detail: 'not stubbed' } };
  };
}

test('payoutGate: Generate, request + confirm, the maker\'s bill, the checker\'s approval, then the refused payout', async () => {
  const quiet = console.log;
  console.log = () => {};
  try {
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({ run: 'b2b20261206-9' }));
    const run = stubBooking(bookingAnswers());
    await run.payoutGate();
    const writes = run.calls.filter((c) => c.method === 'POST').map((c) => `${c.who} ${c.p}`);
    assert.deepEqual(writes, [
      `booking-owner trip-cases/${CASE}/supplier-bookings/generate`,
      `booking-staff supplier-bookings/${SB2}/request`,
      `booking-staff supplier-bookings/${SB2}/confirm`,
      'booking-pricing-maker supplier-bills',
      'booking-pricing-checker supplier-bills/BIL-000042/approve',
      'booking-owner supplier-bills/BIL-000042/payouts',
    ]);
    const bill = run.calls.find((c) => c.p === 'supplier-bills');
    assert.deepEqual(Object.keys(bill.body).sort(), BILL_FIELDS);
    assert.equal(bill.body.supplier_id, SUP_C); // the contract tour's DMC
    assert.deepEqual(bill.body.lines, [{ supplier_booking_id: SB2, amount: '2160.00' }]);
    assert.match(bill.headers['Idempotency-Key'], /^b2b-e2e-b2b20261206-9-bill$/);
    const confirm = run.calls.find((c) => c.p.endsWith('/confirm'));
    assert.ok(confirm.body.confirmation_ref.startsWith('SYNTHETIC-E2E-b2b20261206-9-'));
    assert.ok(run.forbidden.strings.includes(confirm.body.confirmation_ref) && run.forbidden.strings.includes(bill.body.bill_number));
    const ids = Object.fromEntries(run.checks.map((c) => [c.id, c]));
    assert.equal(ids['payout-booking'].ok, true);
    assert.equal(ids['payout-bill'].ok, true);
    assert.equal(ids['payout-gate'].ok, true);
    assert.match(ids['payout-gate'].detail, /BIL-000042: gate blocked \(agency_balance_unpaid, needs the agency's balance\); the payout attempt was refused 409 agency_balance_unpaid/);
    const st = JSON.parse(fs.readFileSync(process.env.UAT_B2B_STATE_FILE, 'utf8'));
    assert.deepEqual(st.payout, { case: CASE, bookings: [SB1, SB2], booking_id: SB2, bill: 'BIL-000042' });
  } finally {
    console.log = quiet;
  }
});

test('payoutGate: a gate that lets the payout through fails the check (the far paid-on day stops the payout)', async () => {
  const quiet = console.log;
  console.log = () => {};
  try {
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({ run: 'b2b20261206-9' }));
    const run = stubBooking(bookingAnswers({ gate: 'open', probe: 422 }));
    await run.payoutGate();
    const gate = run.checks.find((c) => c.id === 'payout-gate');
    assert.equal(gate.ok, false);
    assert.match(gate.detail, /gate open .*let the payout attempt through/);
  } finally {
    console.log = quiet;
  }
});

test('cleanupPayout: a live payout voided, the bill cancelled, the confirmed supplier booking cancelled', async () => {
  const quiet = console.log;
  console.log = () => {};
  try {
    const bill = { code: 'BIL-000042', status: 'approved', payouts: [{ code: 'SPO-000007', state: 'live' }, { code: 'SPO-000006', state: 'void' }] };
    const run = stubBooking((who, method, p) => {
      if (p === 'supplier-bills/BIL-000042') return { status: 200, data: bill };
      if (p.endsWith('/void')) return { status: 200, data: {} };
      if (p === 'supplier-bills/BIL-000042/cancel') return { status: 200, data: { ...bill, status: 'cancelled' } };
      if (p === `supplier-bookings/${SB2}` && method === 'GET') return { status: 200, data: sb(SB2, SUP_C, 'confirmed') };
      if (p === `supplier-bookings/${SB2}/cancel`) return { status: 200, data: sb(SB2, SUP_C, 'cancelled') };
      return { status: 404, data: {} };
    });
    const left = [];
    const step = async (what, fn) => { try { return await fn(); } catch (e) { left.push(`${what}: ${e.message}`); return undefined; } };
    await run.cleanupPayout({ run: 'b2b20261206-9', payout: { case: CASE, booking_id: SB2, bill: 'BIL-000042' } }, step);
    assert.deepEqual(left, []);
    const writes = run.calls.filter((c) => c.method === 'POST').map((c) => `${c.who} ${c.p}`);
    assert.deepEqual(writes, ['booking-owner supplier-payouts/SPO-000007/void', 'booking-owner supplier-bills/BIL-000042/cancel',
      `booking-owner supplier-bookings/${SB2}/cancel`]);
    assert.ok(run.calls.filter((c) => c.method === 'POST').every((c) => /^Synthetic B2B pipeline rehearsal/.test(c.body.reason)));
    assert.match(run.checks.find((c) => c.id === 'cleanup-bill').detail, /payout SPO-000007 voided, BIL-000042 cancelled/);
    assert.equal(run.checks.find((c) => c.id === 'cleanup-supplier-booking').ok, true);
  } finally {
    console.log = quiet;
  }
});

// ── AA-1411: the synthetic DMC e-mail (one narrow write, proved synthetic first) ─────────────────────────────────────

const SUP_URL = `${B}/api/booking/suppliers/SUP-000042`;
const SYN_SUP = { id: SUP_H, code: 'SUP-000042', company_name: 'SYNTHETIC Ember DMC', contact_email: null };
const GOOD_BODY = { contact_email: 'dmc-sup42@e2e-mail.lumiguides.it.com' };

test('dmcE2eEmail: one e2e-mail address per supplier code, none without a code', () => {
  assert.equal(L.dmcE2eEmail('SUP-000042'), 'dmc-sup42@e2e-mail.lumiguides.it.com');
  assert.equal(L.dmcE2eEmail('TEST-000042'), 'dmc-sup42@e2e-mail.lumiguides.it.com'); // AA-1489: the digits stayed, so the address did
  assert.equal(L.dmcE2eEmail('SUP-1234567'), 'dmc-sup1234567@e2e-mail.lumiguides.it.com');
  for (const bad of [null, '', 'HTL-000042', 'SUP-42', 'TEST-42', 'sup-000042', 'SUP-000042x']) assert.equal(L.dmcE2eEmail(bad), null);
});

test('decideWrite dmc_email: allowed for a synthetic supplier, one key, an e2e-mail address', () => {
  const rules = L.rulesFor(L.writeRules({ partner: P, client: C, booking: B }), 'preflight');
  assert.deepEqual(L.proofNeeded(rules, 'patch', SUP_URL), { rule: 'dmc_email', kind: 'synthetic_supplier', code: 'SUP-000042' });
  const counts = {};
  const d = L.decideWrite(rules, counts, 'PATCH', SUP_URL, { body: GOOD_BODY, supplier: SYN_SUP });
  assert.deepEqual(d, { allow: true, rule: 'dmc_email', reason: 'allowed' });
  assert.equal(counts.dmc_email, 1);
  const upper = { contact_email: 'DMC-SUP42@E2E-MAIL.LUMIGUIDES.IT.COM' };
  assert.equal(L.decideWrite(rules, {}, 'PATCH', SUP_URL, { body: upper, supplier: SYN_SUP }).allow, true);
  // its cap: two DMCs, each set by the step and once more by a caller
  const capped = {};
  for (let i = 0; i < 4; i++) assert.equal(L.decideWrite(rules, capped, 'PATCH', SUP_URL, { body: GOOD_BODY, supplier: SYN_SUP }).allow, true);
  assert.match(L.decideWrite(rules, capped, 'PATCH', SUP_URL, { body: GOOD_BODY, supplier: SYN_SUP }).reason, /cap/);
});

test('decideWrite dmc_email: refused without proof, for a real supplier, an extra key or another domain', () => {
  const rules = L.writeRules({ partner: P, client: C, booking: B });
  const refused = (proof, url = SUP_URL, method = 'PATCH') => {
    const counts = {};
    const d = L.decideWrite(rules, counts, method, url, proof);
    assert.equal(d.allow, false, JSON.stringify(proof));
    assert.equal(counts.dmc_email, undefined); // a refused write never counts
    return d.reason;
  };
  // no proof at all (a caller that never read the supplier, e.g. a context without the guard's read)
  assert.match(refused(undefined), /could not be read/);
  assert.match(refused({ body: GOOD_BODY, supplier: null }), /could not be read/);
  // the supplier is not synthetic, or is another supplier than the path's
  assert.match(refused({ body: GOOD_BODY, supplier: { ...SYN_SUP, company_name: 'Lantern Ridge Travel' } }), /not synthetic/);
  assert.match(refused({ body: GOOD_BODY, supplier: { ...SYN_SUP, company_name: 'Lantern SYNTHETIC Travel' } }), /not synthetic/);
  assert.match(refused({ body: GOOD_BODY, supplier: { ...SYN_SUP, company_name: null } }), /not synthetic/);
  assert.match(refused({ body: GOOD_BODY, supplier: { ...SYN_SUP, code: 'SUP-000043' } }), /not the one written/);
  // the body: exactly one key, contact_email
  assert.match(refused({ body: { ...GOOD_BODY, company_name: 'SYNTHETIC Ember DMC' }, supplier: SYN_SUP }), /only set contact_email/);
  assert.match(refused({ body: { contact_name: 'Ember Desk' }, supplier: SYN_SUP }), /only set contact_email/);
  assert.match(refused({ body: {}, supplier: SYN_SUP }), /only set contact_email/);
  assert.match(refused({ body: null, supplier: SYN_SUP }), /not a JSON object/);
  assert.match(refused({ body: [GOOD_BODY], supplier: SYN_SUP }), /not a JSON object/);
  // the address: on the e2e-mail domain only
  for (const addr of ['ops@ember-dmc.example.com', 'dmc@e2e-mail.lumiguides.it.com.example.com', 'dmc@sub.e2e-mail.lumiguides.it.com',
    'dmc@lumiguides.it.com', 'a@b@e2e-mail.lumiguides.it.com', '@e2e-mail.lumiguides.it.com', ' dmc@e2e-mail.lumiguides.it.com', null, 42]) {
    assert.match(refused({ body: { contact_email: addr }, supplier: SYN_SUP }), /not an address on e2e-mail/, String(addr));
  }
  // another method or another path stays off the list, even with a good proof
  const proof = { body: GOOD_BODY, supplier: SYN_SUP };
  assert.match(refused(proof, SUP_URL, 'PUT'), /not on the allow-list/);
  assert.match(refused(proof, SUP_URL, 'POST'), /not on the allow-list/);
  assert.match(refused(proof, SUP_URL, 'DELETE'), /not on the allow-list/);
  assert.match(refused(proof, `${B}/api/booking/suppliers/SUP-000042/deactivate`, 'POST'), /not on the allow-list/);
  assert.match(refused(proof, `${B}/api/booking/suppliers/SUP-000042/contracts`), /not on the allow-list/);
  assert.match(refused(proof, `${B}/api/booking/suppliers/${SUP_H}`), /not on the allow-list/); // codes only, not ids
  assert.match(refused(proof, `${B}/api/booking/hotels/HTL-000042`), /not on the allow-list/);
  assert.match(refused(proof, `${P}/api/booking/suppliers/SUP-000042`), /not on the allow-list/);
  // never in a cleanup
  assert.equal(L.decideWrite(L.rulesFor(rules, 'cleanup'), {}, 'PATCH', SUP_URL, proof).allow, false);
  assert.equal(L.proofNeeded(L.rulesFor(rules, 'cleanup'), 'PATCH', SUP_URL), null);
  assert.equal(L.proofNeeded(rules, 'GET', SUP_URL), null);
});

/** A Run whose guard reads `supplier` (status `status`) for any supplier, with a stubbed request of `method` `url`. */
function guardRun({ supplier, status = 200 }) {
  const run = new Run({ mode: 'run' });
  run.crm = { PARTNER: P, CLIENT: C, BOOKING: B };
  run.rules = L.writeRules({ partner: P, client: C, booking: B });
  run.setPhase('preflight');
  const gets = [];
  const ctx = { request: { get: async (url) => {
    gets.push(url);
    return { status: () => status, json: async () => supplier };
  } } };
  const req = (method, url, body) => ({ method: () => method, url: () => url, postData: () => (body === undefined ? null : typeof body === 'string' ? body : JSON.stringify(body)) });
  return { run, ctx, req, gets };
}

test('Run.decide: the guard reads the supplier itself before the PATCH and judges the body', async () => {
  const ok = guardRun({ supplier: SYN_SUP });
  assert.equal((await ok.run.decide(ok.ctx, ok.req('PATCH', SUP_URL, GOOD_BODY))).allow, true);
  assert.deepEqual(ok.gets, [`${B}/api/booking/suppliers/SUP-000042`]);
  assert.match((await ok.run.decide(ok.ctx, ok.req('PATCH', SUP_URL, 'contact_email=x'))).reason, /not a JSON object/);
  assert.match((await ok.run.decide(ok.ctx, ok.req('PATCH', SUP_URL, { contact_email: 'ops@ember-dmc.example.com' }))).reason, /e2e-mail/);
  // reads and other writes never trigger the supplier read
  ok.gets.length = 0;
  assert.equal((await ok.run.decide(ok.ctx, ok.req('GET', SUP_URL))).allow, true);
  assert.equal((await ok.run.decide(ok.ctx, ok.req('POST', `${P}/bff/trips`, {}))).allow, false); // preflight
  assert.deepEqual(ok.gets, []);
  const real = guardRun({ supplier: { ...SYN_SUP, company_name: 'Lantern Ridge Travel' } });
  assert.match((await real.run.decide(real.ctx, real.req('PATCH', SUP_URL, GOOD_BODY))).reason, /not synthetic/);
  const gone = guardRun({ supplier: SYN_SUP, status: 404 });
  assert.match((await gone.run.decide(gone.ctx, gone.req('PATCH', SUP_URL, GOOD_BODY))).reason, /could not be read/);
  const broken = guardRun({ supplier: SYN_SUP });
  broken.ctx.request.get = async () => { throw new Error('socket hang up'); };
  assert.match((await broken.run.decide(broken.ctx, broken.req('PATCH', SUP_URL, GOOD_BODY))).reason, /could not be read/);
});

test('setSyntheticDmcEmails: each DMC gets its address once, a real supplier stops the run before any write', async () => {
  const make = (suppliers) => {
    const run = new Run({ mode: 'check', dmcEmail: true });
    run.tours = { contract: { supplier: { id: SUP_C, code: 'SUP-000041' } }, hand: { supplier: { id: SUP_H, code: 'SUP-000042' } } };
    run.bookingPage = async (who) => { run.who = who; return {}; };
    run.calls = [];
    run.bk = async (page, method, p, body) => {
      run.calls.push(`${method} ${p}${body ? ` ${JSON.stringify(body)}` : ''}`);
      if (method === 'GET') return { status: 200, data: suppliers[p.split('/')[1]] };
      return { status: 200, data: {} };
    };
    return run;
  };
  const run = make({
    'SUP-000041': { code: 'SUP-000041', company_name: 'SYNTHETIC Lantern DMC', contact_email: null },
    'SUP-000042': { code: 'SUP-000042', company_name: 'SYNTHETIC Ember DMC', contact_email: 'DMC-SUP42@e2e-mail.lumiguides.it.com' },
  });
  await run.setSyntheticDmcEmails();
  assert.equal(run.who, L.DEFAULTS.payer); // the E2E administrator
  assert.deepEqual(run.calls, ['GET suppliers/SUP-000041', 'PATCH suppliers/SUP-000041 {"contact_email":"dmc-sup41@e2e-mail.lumiguides.it.com"}',
    'GET suppliers/SUP-000042']);
  assert.deepEqual(run.checks.map((c) => [c.id, c.ok]), [['dmc-email-contract', true], ['dmc-email-hand', true]]);
  const real = make({ 'SUP-000041': { code: 'SUP-000041', company_name: 'Lantern Ridge Travel', contact_email: null } });
  await assert.rejects(real.setSyntheticDmcEmails(), /not a synthetic supplier/);
  assert.deepEqual(real.calls, ['GET suppliers/SUP-000041']);
  const noCode = make({});
  noCode.tours.hand.supplier = null;
  noCode.tours.contract.supplier = null;
  await assert.rejects(noCode.setSyntheticDmcEmails(), /no single DMC/);
});

// ── AA-1416: --keep-case (a confirmed case kept for the walk, cleaned by a later --cleanup) ─────────────────────────

const KEPT_FILE = process.env.UAT_B2B_KEPT_FILE;
const readState = () => JSON.parse(fs.readFileSync(process.env.UAT_B2B_STATE_FILE, 'utf8'));
const TOURS = { contract: { id: 'tour-lantern-5d', supplier: { id: SUP_C, code: 'SUP-000041' } },
  hand: { id: 'tour-ember-4d', supplier: { id: SUP_H, code: 'SUP-000042' } } };

async function quietly(fn) {
  const quiet = console.log;
  console.log = () => {};
  try {
    return await fn();
  } finally {
    console.log = quiet;
  }
}

test('parseArgs --keep-case: with --run only, never with --cleanup or --check', () => {
  const tours = { contract_tour: 'tour-a', hand_tour: 'tour-b' };
  assert.equal(L.parseArgs(['--run'], {}, tours).keepCase, false);
  const a = L.parseArgs(['--run', '--keep-case', '--days-ahead', '40'], {}, tours);
  assert.equal(a.keepCase, true);
  assert.equal(a.daysAhead, 40);
  assert.throws(() => L.parseArgs(['--cleanup', '--keep-case'], {}), /--keep-case goes with --run only \(not --cleanup\)/);
  assert.throws(() => L.parseArgs(['--check', '--keep-case'], {}, tours), /--keep-case goes with --run only \(not --check\)/);
  assert.match(L.USAGE, /--keep-case/);
});

test('keptCase: the trip case, the CRM trip and one line per DMC (contract first); ids only', () => {
  const state = { trip_id: TRIP, proposal_id: PID, booking_id: CASE, booking_invoice: 'AAT-2026-000123' };
  const requests = [sr('SR-000102', SUP_H, 'SYNTHETIC Ember DMC', { status: 'confirmed' }),
    sr('SR-000101', SUP_C, 'SYNTHETIC Lantern DMC', { status: 'confirmed_new_net' }),
    { ...sr('SR-000199', SUP_C, 'x'), proposal_ref: 'crm-proposal:other' }];
  const caseRead = { trip_case: { id: CASE, code: 'TC-000077', status: 'confirmed', channel: 'b2b' }, items: [] };
  const k = L.keptCase({ run: 'b2b20261215-1', state, plan: { start: '2027-01-24' }, daysAhead: 40, caseRead, requests,
    tours: TOURS, handCode: 'SR-000102' });
  assert.equal(k.trip_case_id, CASE);
  assert.equal(k.trip_case_code, 'TC-000077');
  assert.equal(k.crm_trip_id, TRIP);
  assert.equal(k.departure, '2027-01-24');
  assert.deepEqual(k.dmc_lines, [
    { kind: 'contract', tour: 'tour-lantern-5d', supplier_id: SUP_C, supplier_code: 'SUP-000041', request_code: 'SR-000101', request_status: 'confirmed_new_net' },
    { kind: 'hand', tour: 'tour-ember-4d', supplier_id: SUP_H, supplier_code: 'SUP-000042', request_code: 'SR-000102', request_status: 'confirmed' },
  ]);
  assert.deepEqual(k.supplier_bookings, []);
  assert.equal(k.cleanup, 'node tools/uat/b2b-e2e.cjs --cleanup');
  assert.ok(!JSON.stringify(k).includes('SYNTHETIC Ember DMC')); // no supplier name, no person
  const lines = L.keptCaseLines(k).join('\n');
  assert.match(lines, /kept case TC-000077/);
  assert.match(lines, /supplier bookings: none/);
  // supplier bookings Generate made, when there are some, are listed with their supplier
  const withSb = L.keptCase({ run: 'r', state, caseRead: { ...caseRead, items: [{ id: SB1, code: 'SB-000011', supplier: { id: SUP_C }, status: 'pending' }] } });
  assert.deepEqual(withSb.supplier_bookings, [{ id: SB1, code: 'SB-000011', supplier_id: SUP_C, status: 'pending' }]);
  // no case read: the run's own ids still go out
  assert.equal(L.keptCase({ run: 'r', state }).trip_case_id, CASE);
});

/** A Run on stubbed Booking reads for keepCase(): the case read and the desk list of the run's proposal. */
function keepStub(run) {
  run.staff = {};
  run.tours = TOURS;
  run.handRequest = 'SR-000102';
  run.bk = async (page, method, p) => (p === `trip-cases/${CASE}/supplier-bookings`
    ? { status: 200, data: { trip_case: { id: CASE, code: 'TC-000077', status: 'confirmed', channel: 'b2b' }, items: [] } }
    : { status: 404, data: {} });
  run.bkOk = async () => ({ items: [sr('SR-000101', SUP_C, 'SYNTHETIC Lantern DMC', { status: 'confirmed_new_net' }),
    sr('SR-000102', SUP_H, 'SYNTHETIC Ember DMC', { status: 'confirmed' })] });
  return run;
}

test('keepCase: the hand-off goes to the state, the report and kept-case.json; the run stays owed', async () => {
  await quietly(async () => {
    fs.rmSync(KEPT_FILE, { force: true });
    const st = L.startRunState({}, { run: 'b2b20261215-1', trip_id: TRIP, proposal_id: PID, booking_id: CASE, booked: true });
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify(st));
    const run = keepStub(new Run({ mode: 'run', keepCase: true, daysAhead: 40, out: path.join(SCRATCH, 'out-keep') }));
    run.run = 'b2b20261215-1';
    run.s = st;
    await run.keepCase({ start: '2027-01-24' });
    const file = JSON.parse(fs.readFileSync(KEPT_FILE, 'utf8'));
    assert.equal(file.trip_case_code, 'TC-000077');
    assert.deepEqual(file.dmc_lines.map((l) => l.request_code), ['SR-000101', 'SR-000102']);
    assert.equal((fs.statSync(KEPT_FILE).mode & 0o777).toString(8), '600');
    const saved = readState();
    assert.equal(saved.kept_case.trip_case_id, CASE);
    assert.deepEqual(L.cleanupQueue(saved).map((x) => x.run), ['b2b20261215-1']); // owed: --cleanup finds it
    assert.equal(run.checks.find((c) => c.id === 'kept-case').ok, true);
    const report = run.report('PASS');
    assert.equal(report.kept_case.trip_case_code, 'TC-000077');
    assert.equal(JSON.parse(fs.readFileSync(path.join(SCRATCH, 'out-keep', 'report.json'), 'utf8')).kept_case.crm_trip_id, TRIP);
  });
});

/**
 * A Run for execute(): the sign-ins, the preflight and the browser stubbed; the pipeline stub starts a fresh run state
 * (as pipeline() does) and, with --keep-case, hands the case over through the real keepCase(). `cleaned` records every
 * run a cleanup was asked for (the real cleanupAll walks the queue).
 */
function executeStub(opts) {
  const run = keepStub(new Run({ ...opts, out: path.join(SCRATCH, `out-${opts.keepCase ? 'keep' : 'plain'}`) }));
  run.cleaned = [];
  for (const m of ['open', 'startOwner', 'startStaff', 'startFinance', 'preflight', 'close']) run[m] = async () => {};
  run.health = async () => ({ 'crm-api': 'abc', 'booking-api': 'def' });
  run.cleanup = async (s) => { run.cleaned.push(s.run); return []; };
  run.pipeline = async function pipeline() {
    this.run = 'b2b20261215-2';
    this.s = L.startRunState(readState(), { run: this.run, trip_id: TRIP, proposal_id: PID, booking_id: CASE, booked: true });
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify(this.s));
    if (this.opts.keepCase) await this.keepCase({ start: '2027-01-24' });
    this.finished = true;
  };
  return run;
}

test('execute --run --keep-case: the earlier owed run is cleaned, the kept run is not and stays owed', async () => {
  await quietly(async () => {
    const earlier = { run: 'b2b20261215-1', trip_id: TRIP, proposal_id: PID, cleaned_at: null };
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify(earlier));
    const run = executeStub({ mode: 'run', keepCase: true, daysAhead: 40 });
    const { verdict } = await execute(run, run.opts);
    assert.equal(verdict, 'PASS');
    assert.deepEqual(run.cleaned, ['b2b20261215-1']); // never the kept run
    const st = readState();
    assert.equal(st.run, 'b2b20261215-2');
    assert.equal(st.cleaned_at, null);
    assert.deepEqual(L.cleanupQueue(st).map((x) => x.run), ['b2b20261215-2']);
    assert.equal(JSON.parse(fs.readFileSync(KEPT_FILE, 'utf8')).run, 'b2b20261215-2');
    // without --keep-case the same run is cleaned at its end, as before
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify(earlier));
    const plain = executeStub({ mode: 'run', keepCase: false, daysAhead: 40 });
    await execute(plain, plain.opts);
    assert.deepEqual(plain.cleaned, ['b2b20261215-1', 'b2b20261215-2']);
    assert.deepEqual(L.cleanupQueue(readState()), []);
  });
});

test('execute --run --keep-case: a run that stopped before its hand-off is cleaned (nothing worth keeping)', async () => {
  await quietly(async () => {
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({}));
    const run = executeStub({ mode: 'run', keepCase: true, daysAhead: 40 });
    run.pipeline = async function pipeline() {
      this.run = 'b2b20261215-3';
      fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify(L.startRunState({}, { run: this.run })));
      throw new Error('the hold was not confirmed');
    };
    const { verdict, error } = await execute(run, run.opts);
    assert.equal(verdict, 'FAIL');
    assert.match(error, /not confirmed/);
    assert.deepEqual(run.cleaned, ['b2b20261215-3']);
  });
});

test('cleanup of a kept case the walk already cancelled: no write, every check ok, the hand-off removed', async () => {
  await quietly(async () => {
    const kept = { run: 'b2b20261215-2', trip_id: TRIP, proposal_id: PID, booking_id: CASE, booking_invoice: 'AAT-2026-000123',
      crm_invoice_id: OPT_C, booked: true, kept_case: { run: 'b2b20261215-2', trip_case_id: CASE }, cleaned_at: null };
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify(kept));
    fs.writeFileSync(KEPT_FILE, JSON.stringify(kept.kept_case));
    const run = new Run({ mode: 'cleanup', holdEndMs: 1, pollMs: 1 });
    run.crm = { PARTNER: P, CLIENT: C, BOOKING: B };
    run.rules = L.writeRules({ partner: P, client: C, booking: B });
    run.owner = {};
    run.staff = {};
    run.finance = {};
    run.calls = [];
    run.bffRaw = async (method, p) => { run.calls.push(`${method} ${p}`); return { status: 200, data: { trip: { stage: 'cancelled' } } }; };
    run.bff = async (method, p) => { run.calls.push(`${method} ${p}`); return {}; };
    run.bk = async (page, method, p) => { run.calls.push(`${method} ${p}`); return { status: 409, data: { detail: { error: 'invalid' } } }; };
    run.bkOk = async (page, method, p) => {
      run.calls.push(`${method} ${p}`);
      if (p.startsWith('agency-invoices/')) return { number: 'AAT-2026-000123', status: 'void' };
      return { items: [sr('SR-000101', SUP_C, 'x', { status: 'cancelled', cancel_reason: 'booking_cancelled' }),
        sr('SR-000102', SUP_H, 'x', { status: 'cancelled', cancel_reason: 'booking_cancelled' })] };
    };
    await run.cleanupAll();
    assert.deepEqual(run.calls.filter((c) => !c.startsWith('GET ')), []); // nothing written
    const ids = Object.fromEntries(run.checks.map((c) => [c.id, c]));
    assert.match(ids['cleanup-cancel'].detail, /trip already cancelled \(kept case\)/);
    assert.equal(ids['cleanup-cancel'].ok, true);
    assert.equal(ids['cleanup-requests'].ok, true);
    assert.match(ids['cleanup-requests'].detail, /SR-000101, SR-000102 withdrawn by the hold end/);
    assert.equal(ids['cleanup-invoice'].ok, true);
    assert.equal(run.checks.every((c) => c.ok), true);
    const st = readState();
    assert.ok(st.cleaned_at);
    assert.deepEqual(L.cleanupQueue(st), []);
    assert.ok(!fs.existsSync(KEPT_FILE));
    // a second --cleanup has nothing left to do
    const again = new Run({ mode: 'cleanup' });
    await again.cleanupAll();
    assert.deepEqual(again.checks, []);
  });
});

test('cleanup: a request the walk withdrew between the read and the withdraw is not a leftover', async () => {
  await quietly(async () => {
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({ run: 'b2b20261215-4', trip_id: TRIP, proposal_id: PID, cleaned_at: null }));
    const run = stubRun({ withdrawFails: false, holdEnds: false });
    let reads = 0;
    // the first read sees SR-000101 open; by the time the staff withdraw goes, a booking cancel had ended it
    run.bffRaw = async (method, p) => { run.calls.push(`${method} ${p}`); return { status: 200, data: { trip: { stage: 'lost' } } }; };
    run.bkOk = async () => {
      reads += 1;
      return { items: [sr('SR-000101', SUP_C, 'x', reads > 1 ? { status: 'cancelled', cancel_reason: 'booking_cancelled' } : {})] };
    };
    run.bk = async (page, method, p) => { run.calls.push(`${method} ${p}`); return { status: 409, data: { detail: { error: 'not_live' } } }; };
    await run.cleanupAll();
    assert.ok(run.calls.includes('POST b2b-desk/supplier-requests/SR-000101/withdraw'));
    const ended = run.checks.find((c) => c.id === 'cleanup-requests');
    assert.equal(ended.ok, true);
    assert.match(ended.detail, /SR-000101 already ended/);
    assert.ok(readState().cleaned_at);
  });
});

// AA-1443 (S325, GL-28): the run takes over the trip a TripPlanner lead made.
test('--crm-trip needs --run, a trip id and an invented address', () => {
  const T1 = '11111111-1111-4111-8111-111111111111';
  const T2 = '22222222-2222-4222-8222-222222222222';
  const TRIP = '33333333-3333-4333-8333-333333333333';
  const tours = ['--tour', T1, '--tour', T2];
  const o = L.parseArgs(['--run', ...tours, '--keep-case', '--crm-trip', TRIP, '--lead-email', 'A@example.invalid'], {});
  assert.equal(o.crmTrip, TRIP);
  assert.equal(o.leadEmail, 'a@example.invalid');
  assert.throws(() => L.parseArgs(['--check', ...tours, '--crm-trip', TRIP, '--lead-email', 'a@example.invalid'], {}), /--run only/);
  assert.throws(() => L.parseArgs(['--run', ...tours, '--crm-trip', TRIP], {}), /go together/);
  assert.throws(() => L.parseArgs(['--run', ...tours, '--crm-trip', 'x', '--lead-email', 'a@example.invalid'], {}), /not a trip id/);
  assert.throws(() => L.parseArgs(['--run', ...tours, '--crm-trip', TRIP, '--lead-email', 'a@gmail.com'], {}), /invented address/);
});

test('plannerTripCheck takes only an untouched planner lead whose one traveller has the address', () => {
  const trip = { lead_source: 'tripplanner', stage: 'inquiry', owner_member_id: null, party_adults: 2 };
  const party = [{ traveler_id: 't1', display_name: 'GL28 Drill' }];
  const by = { memberId: 'm1', foundIds: ['t1'] };
  const good = L.plannerTripCheck({ trip, party }, by);
  assert.deepEqual([good.ok, good.adults, good.lead.traveler_id], [true, 2, 't1']);
  assert.equal(L.plannerTripCheck({ trip: { ...trip, owner_member_id: 'm1' }, party }, by).ok, true);
  for (const [detail, why] of [
    [null, /could not be read/],
    [{ trip: { ...trip, lead_source: 'manual' }, party }, /not from the trip planner/],
    [{ trip: { ...trip, stage: 'proposal' }, party }, /not at inquiry/],
    [{ trip: { ...trip, owner_member_id: 'm2' }, party }, /another member/],
    [{ trip, party: [...party, { traveler_id: 't2' }] }, /2 travellers/],
    [{ trip, party: [{ traveler_id: 't9' }] }, /given address/],
    [{ trip: { ...trip, party_adults: null }, party }, /number of adults/],
  ]) {
    const v = L.plannerTripCheck(detail, by);
    assert.equal(v.ok, false);
    assert.match(v.reason, why);
  }
});
