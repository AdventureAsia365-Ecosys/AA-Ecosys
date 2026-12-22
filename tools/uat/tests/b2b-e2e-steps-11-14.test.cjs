// Unit tests of the B2B rehearsal steps 11 to 14, the tour scope, the DMC-name walk and the mail-recipient rule
// (AA-1467; tools/uat/b2b-e2e.cjs, tools/uat/lib/b2b-e2e.cjs). No browser, no network, no AWS:
//   node --test tools/uat/tests/*.test.cjs
// Every name, id, code, address and amount below is invented.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');

const fs = require('fs');
const os = require('os');
const path = require('path');

const SCRATCH = fs.mkdtempSync(path.join(os.tmpdir(), 'b2b-e2e-1467-test-'));
process.env.UAT_B2B_STATE_FILE = path.join(SCRATCH, 'state.json');
process.env.UAT_B2B_KEPT_FILE = path.join(SCRATCH, 'kept-case.json');
const L = require('../lib/b2b-e2e.cjs');
const { Run } = require('../b2b-e2e.cjs');

const P = 'https://portal.example-lumi.lumiguides.it.com';
const C = 'https://go.example-lumi.lumiguides.it.com';
const B = 'https://booking.example-lumi.lumiguides.it.com';
const PID = '0b9e7a3c-1f2d-4c5b-8a6e-7d8c9b0a1f2e';
const TRIP = '1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f';
const SUP_C = '4f5a6b7c-8d9e-4f0a-9b2c-3d4e5f607182';
const SUP_H = '5a6b7c8d-9e0f-4a1b-8c3d-4e5f60718293';
const CASE = '6b7c8d9e-0f1a-4b2c-9d4e-5f6071829304';
const SB1 = '7c8d9e0f-1a2b-4c3d-8e5f-607182930415';
const SB2 = '8d9e0f1a-2b3c-4d4e-9f60-718293041526';
const PLAN_C = '9e0f1a2b-3c4d-4e5f-8a71-829304152637';
const SC1 = 'a0f1a2b3-c4d5-4e6f-9a82-930415263748';
const SC2 = 'b1a2b3c4-d5e6-4f70-8b93-041526374859';

const NAME_C = 'SYNTHETIC Lantern Valley DMC';
const NAME_H = 'SYNTHETIC Ember Coast DMC';
const TOURS = {
  contract: { id: 'tour-lantern-5d', supplier: { id: SUP_C, code: 'SUP-000041', name: NAME_C } },
  hand: { id: 'tour-ember-4d', supplier: { id: SUP_H, code: 'SUP-000042', name: NAME_H } },
};
const PLAN = { start: '2027-04-20', end: '2027-04-28', days: 9 };
const sb = (id, supplierId, status, extra = {}) => ({ id, code: `SB-${id.slice(0, 4)}`, supplier: { id: supplierId, code: 'SUP-1', name: 'x' }, status, ...extra });
const money = (amount, currency = 'USD') => ({ amount, currency });

async function quietly(fn) {
  const quiet = console.log;
  console.log = () => {};
  try {
    return await fn();
  } finally {
    console.log = quiet;
  }
}

const readState = () => JSON.parse(fs.readFileSync(process.env.UAT_B2B_STATE_FILE, 'utf8'));

// ── arguments and the tour scope ───────────────────────────────────────────────────────────────────────────────────

test('parseArgs --tour: twice, the contract tour then the hand-priced tour, never next to the two flags', () => {
  const a = L.parseArgs(['--check', '--tour', 'tour-lantern-5d', '--tour', 'tour-ember-4d'], {});
  assert.equal(a.contractTour, 'tour-lantern-5d');
  assert.equal(a.handTour, 'tour-ember-4d');
  assert.throws(() => L.parseArgs(['--check', '--tour', 'tour-a'], {}), /--tour goes twice/);
  assert.throws(() => L.parseArgs(['--check', '--tour', 'a', '--tour', 'b', '--tour', 'c'], {}), /--tour goes twice/);
  assert.throws(() => L.parseArgs(['--check', '--tour', 'a', '--tour', 'b', '--hand-tour', 'c'], {}), /use one form/);
  assert.throws(() => L.parseArgs(['--check', '--tour', 'a', '--tour', 'a'], {}), /two different/);
  assert.throws(() => L.parseArgs(['--check', '--tour', 'a b', '--tour', 'c'], {}), /not a tour id/);
  assert.match(L.USAGE, /--tour <id> --tour <id>/);
  assert.match(L.USAGE, /pilot rehearsal set/);
});

test('tourScope: a SYNTHETIC plan outside the set, an unblocked plan of the set, a blocked one refused, no set refused', () => {
  const plan = { id: PLAN_C, source_id: 'tour-lantern-5d', simulated_label: null };
  const set = { items: [{ plan_id: PLAN_C, source_id: 'tour-lantern-5d', blocked_by: [], simulated_label: 'simulated - rehearsal' }] };
  assert.deepEqual(L.tourScope('tour-lantern-5d', plan, set), { ok: true, scope: 'rehearsal_set', reason: null, simulated: 'simulated - rehearsal' });
  // matched by the plan id too (a set read naming a different source id spelling)
  assert.equal(L.tourScope('tour-lantern-5d', plan, { items: [{ ...set.items[0], source_id: 'other' }] }).scope, 'rehearsal_set');
  const outside = L.tourScope('tour-ember-4d', { id: 'p2', simulated_label: null }, set);
  assert.deepEqual(outside, { ok: true, scope: 'synthetic', reason: null, simulated: null });
  const blocked = L.tourScope('tour-lantern-5d', plan, { items: [{ ...set.items[0], blocked_by: ['real_operating_dmc', 'real_price_version'] }] });
  assert.equal(blocked.ok, false);
  assert.match(blocked.reason, /in the rehearsal set but blocked \(real_operating_dmc, real_price_version\)/);
  for (const bad of [null, {}, { items: 'x' }]) assert.equal(L.tourScope('tour-lantern-5d', plan, bad).ok, false);
});

// ── the DMC-name walk ─────────────────────────────────────────────────────────────────────────────────────────────

test('dmcNameNeedles: each name as written and without the SYNTHETIC mark, lower case, short ones and the mark left out', () => {
  assert.deepEqual(L.dmcNameNeedles([NAME_C, '  SYNTHETIC   Ember  Coast DMC ', 'SYNTHETIC', 'SYNTHETIC Ox', null, 7]),
    ['synthetic lantern valley dmc', 'lantern valley dmc', 'synthetic ember coast dmc', 'ember coast dmc', 'synthetic ox']);
  assert.deepEqual(L.dmcNameNeedles([]), []);
});

test('findDmcNames: every leaf and key, any case and spacing, the mark-stripped name too; paths only', () => {
  const needles = L.dmcNameNeedles([NAME_C, NAME_H]);
  const payload = {
    trip: { title: 'Spring trip', lines: [{ label: 'Day 1 with lantern  VALLEY dmc' }, { label: 'AA tour' }] },
    notes: ['operated by Ember Coast DMC'],
    'synthetic ember coast dmc': true,
    amount: '120.00',
  };
  const found = L.findDmcNames(payload, needles).map((f) => f.path);
  assert.deepEqual(found.sort(), ['$.notes[0]', '$.synthetic ember coast dmc', '$.trip.lines[0].label'].sort());
  assert.ok(L.findDmcNames(payload, needles).every((f) => Object.keys(f).join() === 'path')); // never the value
  assert.deepEqual(L.findDmcNames({ a: 'Lantern Ridge stay' }, needles), []);
  assert.deepEqual(L.findDmcNames(payload, []), []);
});

// ── the mail-recipient rule ───────────────────────────────────────────────────────────────────────────────────────

test('supplierAddresses and dmcContactProblems: contact and role contacts; SYNTHETIC with E2E addresses or none', () => {
  const ok = { code: 'SUP-000041', company_name: NAME_C, contact_email: 'DMC-SUP41@e2e-mail.lumiguides.it.com',
    role_contacts: [{ role: 'reservations', email: 'dmc-sup41@e2e-mail.lumiguides.it.com' }, { role: 'accounts', email: '' }] };
  assert.deepEqual(L.supplierAddresses(ok), ['dmc-sup41@e2e-mail.lumiguides.it.com']);
  assert.deepEqual(L.supplierAddresses(null), []);
  assert.deepEqual(L.dmcContactProblems([ok, { code: 'SUP-000042', company_name: NAME_H, contact_email: null }]), []);
  const off = { code: 'SUP-000043', company_name: NAME_H, role_contacts: [{ role: 'reservations', email: 'desk@example.test' }] };
  assert.deepEqual(L.dmcContactProblems([off]), ['SUP-000043 has 1 address(es) off e2e-mail.lumiguides.it.com']);
  assert.deepEqual(L.dmcContactProblems([{ code: 'SUP-000044', company_name: 'Lantern Valley Travel' }]), ['SUP-000044 is not SYNTHETIC']);
});

test('mailRecipientProblems: redirected or to a SYNTHETIC supplier on E2E addresses only; never a real supplier', () => {
  const syn = { code: 'SUP-000041', company_name: NAME_C, contact_email: 'dmc-sup41@e2e-mail.lumiguides.it.com' };
  const good = L.mailRecipientProblems([
    { what: 'SR-000101', supplier: syn, mail_status: 'sent', redirected: true },
    { what: 'SR-000102', supplier: syn, mail_status: 'sent', redirected: false },
    { what: 'SR-000103', supplier: { code: 'SUP-000042', name: NAME_H }, unread: true, mail_status: 'no_email' },
  ]);
  assert.deepEqual(good, { problems: [], mails: 2, redirected: 1 });
  const real = { code: 'SUP-000050', company_name: 'Lantern Valley Travel', contact_email: 'desk@example.test' };
  const bad = L.mailRecipientProblems([
    { what: 'SR-000104', supplier: real, mail_status: 'no_email' }, // a real supplier on the run: refused, mail or not
    { what: 'SR-000105', supplier: { ...syn, contact_email: 'desk@example.test' }, mail_status: 'sent', redirected: false },
    { what: 'SR-000106', supplier: { code: 'SUP-000042', name: NAME_H }, unread: true, mail_status: 'sent' },
    { what: 'invoice', supplier: null, mail_status: 'sent', redirected: false },
    { what: 'SR-000107', supplier: { ...syn, contact_email: 'desk@example.test' }, mail_status: 'sent', redirected: true }, // staff inbox
  ]);
  assert.deepEqual(bad.problems, [
    'SR-000104: supplier SUP-000050 is not SYNTHETIC',
    'SR-000105: a mail went out to SUP-000041 at 1 address(es) off e2e-mail.lumiguides.it.com',
    'SR-000106: a mail went out, not to the staff inbox, to SUP-000042 whose addresses could not be read',
    'invoice: a mail went out, not to the staff inbox, with no supplier to check',
  ]);
  assert.equal(bad.mails, 4);
  assert.equal(bad.redirected, 1);
});

// ── steps 11 to 14, pure ──────────────────────────────────────────────────────────────────────────────────────────

test('runDmcBookings: the live booking furthest along of each run DMC, in DMC order', () => {
  const rows = [sb(SB1, SUP_C, 'pending'), sb(SB2, SUP_C, 'confirmed'), sb('9e0f1a2b-0000-4000-8000-000000000001', SUP_H, 'cancelled'),
    sb('9e0f1a2b-0000-4000-8000-000000000002', SUP_H, 'requested')];
  const got = L.runDmcBookings(rows, [SUP_C, SUP_H, SUP_C, null]);
  assert.deepEqual(got.map((x) => [x.supplierId, x.booking.status]), [[SUP_C, 'confirmed'], [SUP_H, 'requested']]);
  assert.deepEqual(L.runDmcBookings([], [SUP_C]), []);
});

test('checkReconfirm: both reconfirmed and the case ready; early reconfirmations recorded, inside the window counted', () => {
  const done = [sb(SB1, SUP_C, 'confirmed', { reconfirmed_at: '2026-12-23T03:00:00Z' }), sb(SB2, SUP_H, 'confirmed', { reconfirmed_at: '2026-12-23T03:01:00Z' })];
  const early = { ready: true, blockers: [], reconfirm: { days: 7, from_date: '2027-04-13', open: false, missing: [{ code: done[0].code }, { code: done[1].code }] } };
  const v = L.checkReconfirm(early, done, 2);
  assert.equal(v.ok, true);
  assert.match(v.window, /window opens 2027-04-13 \(7 days before the start\)/);
  const open = { ...early, reconfirm: { ...early.reconfirm, open: true } };
  assert.match(L.checkReconfirm(open, done, 2).problems.join(), /inside the window, still to reconfirm/);
  assert.equal(L.checkReconfirm({ ...open, reconfirm: { ...open.reconfirm, missing: [] } }, done, 2).ok, true);
  const notReady = L.checkReconfirm({ ...early, ready: false, blockers: [{ kind: 'booking_waiting' }] }, [done[0], sb(SB2, SUP_H, 'requested')], 2);
  assert.deepEqual(notReady.problems, [`${done[1].code} is requested, not confirmed`, `${done[1].code} carries no reconfirmation`,
    'the case is not ready: booking_waiting']);
  assert.deepEqual(L.checkReconfirm(early, [done[0]], 2).problems, ['1 of 2 DMC booking(s) reconfirmed']);
});

test('checkVoucherRelease: a deposit-only booking waits for the payment, and for the date while it is early', () => {
  const doc = (release) => ({ status: 'confirmed', release, vouchers: [] });
  const early = L.checkVoucherRelease(doc({ status: 'waiting', waiting_for: ['payment', 'date'], from_date: '2027-04-13', days_before: 7 }),
    { today: '2026-12-23', firstService: PLAN.start });
  assert.equal(early.ok, true);
  assert.deepEqual(early.release.waiting_for, ['payment', 'date']);
  // inside the release window only the payment is left
  assert.equal(L.checkVoucherRelease(doc({ status: 'waiting', waiting_for: ['payment'], from_date: '2027-04-13', days_before: 7 }),
    { today: '2027-04-15', firstService: PLAN.start }).ok, true);
  const issued = L.checkVoucherRelease(doc({ status: 'issued', waiting_for: [], from_date: '2027-04-13', days_before: 7 }),
    { today: '2026-12-23', firstService: PLAN.start });
  assert.deepEqual(issued.problems, ['release is issued: a booking paid only its deposit gets no voucher', 'not waiting for payment', 'not waiting for date']);
  const extra = L.checkVoucherRelease(doc({ status: 'waiting', waiting_for: ['payment', 'suppliers', 'date', 'moon'], from_date: '2027-04-12', days_before: 7 }),
    { today: '2026-12-23', firstService: PLAN.start });
  assert.deepEqual(extra.problems, ['also waiting for suppliers', 'also waiting for moon (unknown reason)', 'from_date 2027-04-12, expected 2027-04-13']);
  assert.equal(L.checkVoucherRelease({}, { today: '2026-12-23', firstService: PLAN.start }).ok, false);
  assert.deepEqual(L.VOUCHER_WAITING, ['cancelled', 'payment', 'suppliers', 'date']);
});

test('checkCompletionGates: live and ready, reconfirmed, the CRM trip booked on the plan dates; the gates named', () => {
  const readiness = { trip_case: { id: CASE, code: 'TC-000077', status: 'confirmed' }, ready: true, reconfirm: { from_date: '2027-04-13' } };
  const trip = { stage: 'booked', start_date: '2027-04-20', end_date: '2027-04-28T00:00:00' };
  const v = L.checkCompletionGates({ readiness, trip, plan: PLAN, reconfirm: { ok: true } });
  assert.equal(v.ok, true);
  assert.deepEqual(v.gates, { on_trip: '2027-04-20', completed: '2027-04-29', reconfirm_from: '2027-04-13' });
  const bad = L.checkCompletionGates({ readiness: { ...readiness, trip_case: { status: 'cancelled' }, ready: false },
    trip: { stage: 'cancelled', start_date: '2027-04-21' }, plan: PLAN, reconfirm: null });
  assert.deepEqual(bad.problems, ['the trip case is cancelled, not a live sold case', 'the case has a blocker left',
    'step 11 did not reconfirm every DMC booking', 'the CRM trip is cancelled, not booked', 'the CRM trip starts 2027-04-21, the plan 2027-04-20',
    'the CRM trip ends ?, the plan 2027-04-28']);
});

test('cancelConfirmBody: the contract fee, else 0 in the cancellation currency', () => {
  assert.deepEqual(L.cancelConfirmBody({ contract_fee: money('35.5', 'EUR') }, 'USD'), { fee: '35.50', currency: 'EUR' });
  assert.deepEqual(L.cancelConfirmBody({ contract_fee: null }, 'USD'), { fee: '0.00', currency: 'USD' });
  assert.deepEqual(L.cancelConfirmBody({ contract_fee: money(null, 'EUR') }, null), { fee: '0.00', currency: 'USD' });
});

test('checkAgencyCancel: every DMC asked and confirmed; the agency carries the DMC fees; AA net 0 or more', () => {
  const read = {
    cancellation: { fee: money('120.00') },
    supplier_cancels: [{ id: SC1, supplier: NAME_C, status: 'confirmed' }, { id: SC2, supplier: NAME_H, status: 'confirmed' }],
    aa_side: { fee: money('120.00'), adjusted: money('0.00'), charged: money('120.00'), supplier_fees: money('80.00'), aa_net: money('40.00'), complete: true, waived: null },
  };
  const ok = L.checkAgencyCancel(read, { dmcNames: [NAME_C, NAME_H] });
  assert.equal(ok.ok, true);
  assert.equal(ok.summary, 'agency charged 120.00 USD, DMC fees 80.00 USD, AA net 40.00 USD; 2 DMC(s) asked');
  // a zero fee cancel far ahead passes the same rule (0 >= 0)
  const zero = { ...read, aa_side: { ...read.aa_side, charged: money('0.00'), supplier_fees: money('0.00'), aa_net: money('0.00') } };
  assert.equal(L.checkAgencyCancel(zero, { dmcNames: [NAME_C, NAME_H] }).ok, true);
  const absorbs = { ...read, aa_side: { ...read.aa_side, charged: money('60.00'), aa_net: money('-20.00'), waived: money('60.00') } };
  assert.deepEqual(L.checkAgencyCancel(absorbs, { dmcNames: [NAME_C] }).problems, ['the agency is charged less than the DMC fees',
    'AA\'s net on the cancel is below zero', 'AA waived part of the charge']);
  const open = { cancellation: null, supplier_cancels: [{ id: SC1, supplier: 'Lantern Valley Travel', status: 'asked' }],
    aa_side: { ...read.aa_side, complete: false, aa_net: null } };
  assert.deepEqual(L.checkAgencyCancel(open, { dmcNames: [NAME_H] }).problems, ['Booking has no cancellation of the booking',
    'a DMC of the run was not asked to cancel', 'a supplier asked to cancel is not SYNTHETIC', '1 DMC cancel(s) not confirmed',
    'AA\'s side is not complete (a DMC fee is still unknown)', 'AA\'s net on the cancel is below zero']);
  assert.match(L.checkAgencyCancel({}, {}).problems.join(), /no AA side of the cancellation/);
});

test('writeRules (AA-1467): reconfirm and the DMC cancel confirmations in the pipeline only, capped', () => {
  const rules = L.writeRules({ partner: P, client: C, booking: B });
  const cap = (name) => rules.find((r) => r.name === name).max;
  assert.deepEqual(['sb_request', 'sb_confirm', 'sb_reconfirm', 'sb_cancel', 'sc_confirm'].map(cap), [2, 2, 2, 2, 4]);
  const counts = {};
  const reconfirm = `${B}/api/booking/supplier-bookings/${SB1}/reconfirm`;
  assert.equal(L.decideWrite(rules, counts, 'POST', reconfirm).rule, 'sb_reconfirm');
  assert.equal(L.decideWrite(rules, counts, 'POST', reconfirm).allow, true);
  assert.equal(L.decideWrite(rules, counts, 'POST', reconfirm).allow, false); // a third: over the cap
  const confirm = `${B}/api/booking/b2b-desk/bookings/${CASE}/supplier-cancels/${SC1}/confirm`;
  assert.equal(L.decideWrite(rules, {}, 'POST', confirm).rule, 'sc_confirm');
  assert.equal(L.decideWrite(rules, {}, 'POST', `${B}/api/booking/b2b-desk/bookings/${CASE}/supplier-cancels/${SC1}/confirm/x`).allow, false);
  for (const phase of ['cleanup', 'preflight']) {
    const only = L.rulesFor(rules, phase);
    assert.equal(L.decideWrite(only, {}, 'POST', reconfirm).allow, false);
    assert.equal(L.decideWrite(only, {}, 'POST', confirm).allow, false);
  }
});

// ── the Run, Booking and the CRM stubbed ───────────────────────────────────────────────────────────────────────────

/** A pipeline Run with Booking (`booking(who, method, p, body)`) and the CRM (`crm(method, p, body)`) stubbed. */
function stubRun({ booking, crm = () => ({ status: 200, data: {} }), state = {} }) {
  fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({ run: 'b2b20261223-1', trip_id: TRIP, proposal_id: PID, booking_id: CASE, ...state }));
  const run = new Run({ mode: 'run', daysAhead: 120 });
  run.run = 'b2b20261223-1';
  run.s = readState();
  run.tours = TOURS;
  run.staff = { who: 'booking-staff' };
  run.calls = [];
  run.bookingPage = async (who) => ({ who });
  run.bk = async (page, method, p, body) => {
    run.calls.push({ who: page.who, method, p, body });
    return booking(page.who, method, p, body);
  };
  run.bkOk = async (page, method, p, body) => {
    const r = await run.bk(page, method, p, body);
    if (r.status >= 300) throw new Error(`${method} ${p} answered ${r.status}`);
    return r.data;
  };
  run.bffRaw = async (method, p, body) => {
    run.calls.push({ who: 'crm', method, p, body });
    return crm(method, p, body);
  };
  run.bff = async (method, p, body) => {
    const r = await run.bffRaw(method, p, body);
    if (r.status >= 300) throw new Error(`${method} /bff/${p} answered ${r.status}`);
    return r.data;
  };
  return run;
}

test('reconfirmStep: the other DMC requested and confirmed by the staff writer, both reconfirmed by the administrator', async () => {
  await quietly(async () => {
    const st = { [SB1]: 'confirmed', [SB2]: 'pending' };
    const booking = (who, method, p) => {
      if (p === `trip-cases/${CASE}/supplier-bookings`) return { status: 200, data: { items: [sb(SB1, SUP_C, st[SB1]), sb(SB2, SUP_H, st[SB2])] } };
      const m = /^supplier-bookings\/([0-9a-f-]{36})\/(request|confirm|reconfirm)$/.exec(p);
      if (m && method === 'POST') {
        const next = { request: 'requested', confirm: 'confirmed', reconfirm: 'confirmed' }[m[2]];
        st[m[1]] = next;
        return { status: 200, data: sb(m[1], m[1] === SB1 ? SUP_C : SUP_H, next, m[2] === 'reconfirm' ? { reconfirmed_at: '2026-12-23T03:00:00Z' } : {}) };
      }
      if (p === `trip-cases/${CASE}/readiness`) return { status: 200, data: { trip_case: { code: 'TC-000077', status: 'confirmed' }, ready: true, blockers: [], reconfirm: { days: 7, from_date: '2027-04-13', open: false, missing: [] } } };
      return { status: 404, data: {} };
    };
    const run = stubRun({ booking, state: { payout: { case: CASE, booking_id: SB1, bill: 'BIL-000042' } } });
    const v = await run.reconfirmStep();
    assert.equal(v.ok, true);
    const writes = run.calls.filter((c) => c.method === 'POST').map((c) => `${c.who} ${c.p.replace(/[0-9a-f-]{36}/, (id) => (id === SB1 ? 'SB1' : 'SB2'))}`);
    assert.deepEqual(writes, ['booking-owner supplier-bookings/SB1/reconfirm', 'booking-staff supplier-bookings/SB2/request',
      'booking-staff supplier-bookings/SB2/confirm', 'booking-owner supplier-bookings/SB2/reconfirm']);
    assert.match(run.calls.find((c) => c.p.endsWith('/confirm')).body.confirmation_ref, /^SYNTHETIC-E2E-b2b20261223-1-SB-/);
    const saved = readState().payout;
    assert.deepEqual(saved, { case: CASE, booking_id: SB1, bill: 'BIL-000042', more_bookings: [SB2] }); // step 10's kept, SB2 owed
    assert.equal(run.checks.find((c) => c.id === 'reconfirm').ok, true);
  });
});

test('voucherStep: the release waits for the payment and the date, the download is refused, the agency read is walked', async () => {
  await quietly(async () => {
    const release = { status: 'waiting', waiting_for: ['payment', 'date'], from_date: '2027-04-13', days_before: 7 };
    const booking = (who, method, p) => {
      if (p === `b2b-desk/bookings/${CASE}/vouchers?format=json&preview=true`) return { status: 200, data: { release, vouchers: [] } };
      if (p === `b2b-desk/bookings/${CASE}/vouchers?format=json`) return { status: 409, data: { detail: { error: 'voucher_unpaid' } } };
      return { status: 404, data: {} };
    };
    const run = stubRun({ booking });
    await run.voucherStep(PLAN, '2026-12-23');
    const c = run.checks.find((x) => x.id === 'voucher-release');
    assert.equal(c.ok, true);
    assert.match(c.detail, /waiting for payment \+ date .*refused 409 voucher_unpaid/);
    assert.ok(run.calls.some((x) => x.who === 'crm' && x.p === `trips/${TRIP}/vouchers`));
    // a download that goes through while the release waits fails the step
    const leaky = stubRun({ booking: (w, m, p) => (p.endsWith('preview=true') ? { status: 200, data: { release } } : { status: 200, data: {} }) });
    await leaky.voucherStep(PLAN, '2026-12-23');
    assert.match(leaky.checks.find((x) => x.id === 'voucher-release').detail, /download answered 200, not 409/);
  });
});

test('agencyCancelStep: the CRM cancel, each DMC cancel confirmed with its contract fee, the AA side checked', async () => {
  await quietly(async () => {
    const rows = [{ id: SC1, ref: 'SB-1', supplier: NAME_C, status: 'asked', contract_fee: money('30.00'), told_via: 'request_mail' },
      { id: SC2, ref: 'SB-2', supplier: NAME_H, status: 'asked', contract_fee: null, told_via: 'staff' }];
    let confirmed = 0;
    const booking = (who, method, p) => {
      if (p === `b2b-desk/bookings/${CASE}/cancellation`) {
        const done = confirmed === 2;
        return { status: 200, data: { cancellation: { fee: money('30.00') }, supplier_cancels: rows.map((r) => ({ ...r, status: done ? 'confirmed' : r.status })),
          aa_side: { fee: money('30.00'), charged: money('30.00'), supplier_fees: money(done ? '30.00' : '0.00'), aa_net: done ? money('0.00') : null, complete: done } } };
      }
      if (/supplier-cancels\/.+\/confirm$/.test(p) && method === 'POST') { confirmed += 1; return { status: 200, data: {} }; }
      return { status: 404, data: {} };
    };
    const run = stubRun({ booking, state: { crm_invoice_id: null } });
    let cancelled = null;
    run.cancelTrip = async (tripId, body) => { cancelled = { tripId, body }; return 'cancelled'; };
    const v = await run.agencyCancelStep();
    assert.equal(v.ok, true, JSON.stringify(v.problems));
    assert.equal(cancelled.tripId, TRIP);
    assert.equal(cancelled.body.cancel_reason_code, 'client_request');
    assert.equal(cancelled.body.charge.mode, 'waive');
    const bodies = run.calls.filter((c) => c.method === 'POST').map((c) => [c.who, c.body]);
    assert.deepEqual(bodies, [['booking-owner', { fee: '30.00', currency: 'USD' }], ['booking-owner', { fee: '0.00', currency: 'USD' }]]);
    assert.ok(readState().agency_cancelled_at); // the cleanup finds the trip cancelled by step 14
    assert.ok(run.forbidden.strings.includes(NAME_C) && run.forbidden.strings.includes(NAME_H)); // the walks look for both
    assert.match(run.checks.find((c) => c.id === 'agency-cancel').detail, /AA net 0.00 USD; 2 DMC\(s\) asked/);
  });
});

test('agencyCancelStep: a supplier asked to cancel that is not SYNTHETIC stops the step before any confirmation', async () => {
  await quietly(async () => {
    const booking = (who, method, p) => (p.endsWith('/cancellation')
      ? { status: 200, data: { cancellation: {}, supplier_cancels: [{ id: SC1, supplier: 'Lantern Valley Travel', status: 'asked' }], aa_side: {} } }
      : { status: 404, data: {} });
    const run = stubRun({ booking });
    run.cancelTrip = async () => 'cancelled';
    const got = await run.tryStep('agency-cancel', '14', () => run.agencyCancelStep());
    assert.equal(got, null);
    assert.match(run.checks.find((c) => c.id === 'agency-cancel').detail, /stopped: a supplier asked to cancel is not SYNTHETIC/);
    assert.equal(run.calls.filter((c) => c.method === 'POST').length, 0);
  });
});

test('mailProbe: the run\'s requests and the DMC cancel mails go to the staff inbox or E2E addresses only', async () => {
  await quietly(async () => {
    const syn = { id: SUP_C, code: 'SUP-000041', company_name: NAME_C, contact_email: 'dmc-sup41@e2e-mail.lumiguides.it.com' };
    const booking = (who, method, p) => {
      if (p.startsWith('b2b-desk/supplier-requests?')) {
        return { status: 200, data: { items: [
          { code: 'SR-000101', proposal_ref: `crm-proposal:${PID}`, supplier_id: SUP_C, supplier_name: NAME_C, mail_status: 'sent', redirected: true },
          { code: 'SR-000102', proposal_ref: `crm-proposal:${PID}`, supplier_id: SUP_H, supplier_name: NAME_H, mail_status: 'sent', redirected: true },
          { code: 'SR-000999', proposal_ref: 'crm-proposal:other', supplier_id: 'x', supplier_name: 'Lantern Valley Travel', mail_status: 'sent', redirected: false },
        ] } };
      }
      if (p === 'suppliers/SUP-000041') return { status: 200, data: syn };
      if (p === 'suppliers/SUP-000042') return { status: 200, data: { id: SUP_H, code: 'SUP-000042', company_name: NAME_H, contact_email: null } };
      return { status: 404, data: {} };
    };
    const run = stubRun({ booking });
    run.cancelRead = { supplier_cancels: [{ ref: 'SB-1', supplier: NAME_C, told_via: 'request_mail' }, { ref: 'SB-2', supplier: NAME_H, told_via: 'staff' }] };
    const v = await run.mailProbe();
    assert.deepEqual(v, { problems: [], mails: 3, redirected: 2 });
    assert.match(run.checks.find((c) => c.id === 'mail-recipients').detail, /3 supplier mail record\(s\): 3 sent, 2 to the staff inbox/);
    // the same run with the DMC's address changed to a real-looking one fails it
    const real = stubRun({ booking: (w, m, p) => (p === 'suppliers/SUP-000041' ? { status: 200, data: { ...syn, contact_email: 'desk@example.test' } } : booking(w, m, p)) });
    real.cancelRead = run.cancelRead;
    const bad = await real.mailProbe();
    assert.deepEqual(bad.problems, ['cancel SB-1: a mail went out to SUP-000041 at 1 address(es) off e2e-mail.lumiguides.it.com']);
  });
});

test('tourScope (Run): the set read by the E2E administrator; a blocked plan of the set refuses the run', async () => {
  await quietly(async () => {
    const set = { items: [{ plan_id: PLAN_C, source_id: 'tour-lantern-5d', blocked_by: [], simulated_label: 'simulated - rehearsal' }] };
    const run = stubRun({ booking: (who, method, p) => (p === 'rehearsal-set' ? { status: 200, data: set } : { status: 404, data: {} }) });
    run.tours = JSON.parse(JSON.stringify(TOURS));
    await run.tourScope({ contract: { id: PLAN_C }, hand: { id: 'p2' } });
    assert.equal(run.calls[0].who, 'booking-owner');
    assert.deepEqual([run.tours.contract.scope, run.tours.hand.scope], ['rehearsal_set', 'synthetic']);
    assert.match(run.checks.find((c) => c.id === 'tour-scope-contract').detail, /in the pilot rehearsal set.*simulated - rehearsal/);
    const blocked = stubRun({ booking: () => ({ status: 200, data: { items: [{ ...set.items[0], blocked_by: ['real_package'] }] } }) });
    blocked.tours = JSON.parse(JSON.stringify(TOURS));
    await assert.rejects(blocked.tourScope({ contract: { id: PLAN_C }, hand: {} }), (e) => e.refused === true && /blocked \(real_package\)/.test(e.message));
    const unread = stubRun({ booking: () => ({ status: 403, data: { detail: { error: 'forbidden' } } }) });
    unread.tours = JSON.parse(JSON.stringify(TOURS));
    await assert.rejects(unread.tourScope({ contract: {}, hand: {} }), (e) => e.refused === true && /could not be read \(403 forbidden\)/.test(e.message));
  });
});

test('dmcContacts and dmcNameWalk (Run): the preflight halves of the mail rule and of the walk', async () => {
  await quietly(async () => {
    const booking = (who, method, p) => ({ status: 200, data: p === 'suppliers/SUP-000041'
      ? { code: 'SUP-000041', company_name: NAME_C, contact_email: 'dmc-sup41@e2e-mail.lumiguides.it.com' }
      : { code: 'SUP-000042', company_name: NAME_H, role_contacts: [{ email: 'desk@example.test' }] } });
    const run = stubRun({ booking });
    await assert.rejects(run.dmcContacts(), /mail-recipients-pre: SUP-000042 has 1 address\(es\) off/);
    run.agencyPayloads = [{ url: 'portal/bff/aa/products/<id>', body: { tour: { title: 'Spring trip', notes: 'with ember coast dmc' } } },
      { url: 'portal/bff/me', body: { tenant: 'E2E Pilot Rehearsal Travel' } }];
    await run.dmcNameWalk('no-dmc-name-pre', 'pre');
    const c = run.checks.find((x) => x.id === 'no-dmc-name-pre');
    assert.equal(c.ok, false);
    assert.match(c.detail, /1 DMC name\(s\) in agency-facing JSON: portal\/bff\/aa\/products\/<id> \$\.tour\.notes/);
    run.agencyPayloads = [run.agencyPayloads[1]];
    await run.dmcNameWalk('no-dmc-name-run', '7');
    assert.match(run.checks.find((x) => x.id === 'no-dmc-name-run').detail, /^0 DMC names in 1 agency-facing answer\(s\) \(4 name form\(s\)/);
  });
});

test('cleanup after step 14: the trip already cancelled, the hold end awaited, both DMC bookings checked', async () => {
  await quietly(async () => {
    fs.writeFileSync(process.env.UAT_B2B_STATE_FILE, JSON.stringify({ run: 'b2b20261223-2', trip_id: TRIP, proposal_id: PID, booking_id: CASE,
      booked: true, agency_cancelled_at: '2026-12-23T04:00:00Z', payout: { case: CASE, booking_id: SB1, more_bookings: [SB2] }, cleaned_at: null }));
    const run = new Run({ mode: 'cleanup', holdEndMs: 1, pollMs: 1 });
    run.crm = { PARTNER: P, CLIENT: C, BOOKING: B };
    run.rules = L.writeRules({ partner: P, client: C, booking: B });
    run.owner = {};
    run.staff = {};
    run.calls = [];
    run.bookingPage = async () => ({});
    run.bffRaw = async (method, p) => { run.calls.push(`${method} ${p}`); return { status: 200, data: { trip: { stage: 'cancelled' } } }; };
    run.bk = async (page, method, p) => { run.calls.push(`${method} ${p}`); return { status: 404, data: {} }; };
    run.bkOk = async (page, method, p) => {
      run.calls.push(`${method} ${p}`);
      if (p.startsWith('supplier-bookings/')) return sb(p.split('/')[1], SUP_C, 'cancelled');
      return { items: [{ code: 'SR-000101', proposal_ref: `crm-proposal:${PID}`, supplier_id: SUP_C, status: 'cancelled', cancel_reason: 'booking_cancelled' }] };
    };
    await run.cleanupAll();
    assert.deepEqual(run.calls.filter((c) => !c.startsWith('GET ')), []); // nothing left to write
    const ids = run.checks.filter((c) => c.id === 'cleanup-supplier-booking');
    assert.equal(ids.length, 2);
    assert.match(run.checks.find((c) => c.id === 'cleanup-cancel').detail, /trip already cancelled \(step 14\)/);
    const req = run.checks.find((c) => c.id === 'cleanup-requests');
    assert.equal(req.ok, true);
    assert.match(req.detail, /withdrawn by the hold end/);
    assert.ok(readState().cleaned_at);
  });
});
