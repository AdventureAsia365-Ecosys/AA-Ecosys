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
const L = require('../lib/b2b-e2e.cjs');
const { codeOf, findKey, Run } = require('../b2b-e2e.cjs');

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
  assert.throws(() => L.parseArgs(['--cleanup', '--staff', 'cis-admin'], {}), /--staff/);
  assert.throws(() => L.parseArgs(['--cleanup', '--bogus'], {}), /unknown argument/);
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
  assert.deepEqual(pre.map((r) => r.name), ['session']);
  assert.equal(L.decideWrite(pre, {}, 'POST', `${P}/bff/trips`).allow, false); // a preflight writes nothing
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
