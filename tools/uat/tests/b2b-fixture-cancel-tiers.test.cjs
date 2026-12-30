// Unit tests of the B2B rehearsal fixture's --cancel-tiers mode (AA-1416 live walk: the contract DMC's newest published
// contract in force carries cancellation tiers). No browser, no network, no AWS: a fake Booking staff BFF answers.
//   node --test tools/uat/tests/b2b-fixture-cancel-tiers.test.cjs
// Every name, id, code and amount below is invented.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

const SCRATCH = fs.mkdtempSync(path.join(os.tmpdir(), 'b2b-fixture-tiers-test-'));
process.env.UAT_B2B_HANDOFF_FILE = path.join(SCRATCH, 'handoff.json');
process.env.UAT_B2B_FIXTURE_OUT = SCRATCH;
const F = require('../lib/b2b-fixture.cjs');
const { Fixture, EXIT } = require('../b2b-fixture.cjs');

const B = 'https://booking.example-lumi.lumiguides.it.com';
const MAKER = '7a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d';
const OWNER = '9c0d1e2f-3a4b-4c5d-8e6f-7a8b9c0d1e2f';
const OTHER = '8b2c3d4e-5f6a-4b7c-9d8e-0f1a2b3c4d5e';
const SUP_C = '5e6f7a8b-9c0d-4e1f-8a2b-4c5d6e7f8091';
const SUP_X = '6f7a8b9c-0d1e-4f2a-9b3c-5d6e7f8091a2';
const K_OLD = '1d2e3f4a-5b6c-4d7e-8f9a-0b1c2d3e4f5a';
const K_NEW = 'aa0b1c2d-3e4f-4a5b-9c6d-7e8f9a0b1c2d';
const K_LATE = '2e3f4a5b-6c7d-4e8f-9a0b-1c2d3e4f5a6b';
const NOW = () => new Date('2026-12-15T03:00:00Z'); // 2026-12-15 in ICT
const WINDOW = { from: '2026-12-30', to: '2027-06-13' }; // today + 15 .. today + 180
const WALK = '2027-02-08'; // today + 55
const WANT = [{ min_days: 60, fee_pct: '0.00' }, { min_days: 20, fee_pct: '40.00' }, { min_days: 0, fee_pct: '100.00' }];
const BASE_TERMS = { cancellation_tiers: null, deposit_pct: '30.00', deposit_due_days: 7, balance_due_days_before: 21, credit_days_after: null, child_pct: '70.00' };
const BASE_RULES = { request_answer_hours: 24, auto_accept_full_confirm: true, price_hold_hours: null, surcharge_notice_days: null, surcharge_free_cancel_pct: '10.00' };
const EMPTY_TERMS = { cancellation_tiers: null, deposit_pct: null, deposit_due_days: null, balance_due_days_before: null, credit_days_after: null, child_pct: null };
const EMPTY_RULES = { request_answer_hours: null, auto_accept_full_confirm: null, price_hold_hours: null, surcharge_notice_days: null, surcharge_free_cancel_pct: null };

const contract = (id, extra = {}) => ({ id, supplier_id: SUP_C, title: 'Lantern package rates 2027', reference: 'LDMC-27', valid_from: '2026-10-01',
  valid_to: '2027-09-30', currency: 'USD', payment_terms: 'Deposit then balance', cancellation_policy: 'See the tiers', notes: null, status: 'published',
  published_at: '2026-10-02T04:05:06.123456Z', created_by: MAKER, ...extra });
const synthSupplier = (extra = {}) => ({ id: SUP_C, code: 'TEST-000019', company_name: 'SYNTHETIC Lantern DMC', status: 'active', created_by: MAKER, ...extra });

test('parseTiers / --tiers: Booking\'s tier rules, sorted, two-decimal fees; the default is the walk\'s 20..59 days 40 %', () => {
  assert.deepEqual(F.parseTiers('60:0,20:40,0:100'), WANT);
  assert.deepEqual(F.parseTiers(' 0:100 , 30:25.5 '), [{ min_days: 30, fee_pct: '25.50' }, { min_days: 0, fee_pct: '100.00' }]);
  assert.deepEqual(F.parseTiers('0:0'), [{ min_days: 0, fee_pct: '0.00' }]);
  for (const [text, re] of [
    ['', /needs min_days:fee_pct/], ['20:40', /min_days 0 is required/], ['0:100,20:40,20:50', /once/],
    ['0:40,20:100', /must not fall/], ['0:101', /0 to 100/], ['0:10.555', /not min_days:fee_pct/], ['731:0,0:100', /0 to 730/],
    ['0-100', /not min_days:fee_pct/], ['a:1', /not min_days:fee_pct/],
    [Array.from({ length: 21 }, (_, i) => `${i}:100`).join(','), /1 to 20/],
  ]) assert.throws(() => F.parseTiers(text), re, text);
  const a = F.parseArgs(['--cancel-tiers'], {});
  assert.equal(a.mode, 'cancel-tiers');
  assert.equal(a.contractDmc, 'TEST-000019');
  assert.equal(a.dryRun, false);
  assert.deepEqual(a.tiers, WANT);
  const b = F.parseArgs(['--cancel-tiers', '--dry-run', '--contract-dmc', 'sup-000777', '--tiers', '30:50,0:100'], {});
  assert.equal(b.dryRun, true);
  assert.equal(b.contractDmc, 'SUP-000777');
  assert.deepEqual(b.tiers, [{ min_days: 30, fee_pct: '50.00' }, { min_days: 0, fee_pct: '100.00' }]);
  assert.throws(() => F.parseArgs(['--cancel-tiers', '--tiers', '20:40'], {}), /min_days 0/);
  assert.throws(() => F.parseArgs(['--plan', '--tiers', '0:100'], {}), /--cancel-tiers only/);
  assert.throws(() => F.parseArgs(['--cancel-tiers', '--from-days', '15'], {}), /--price-window only/);
  assert.throws(() => F.parseArgs(['--cancel-tiers', '--contract-dmc', 'HTL-1'], {}), /supplier code/);
  assert.throws(() => F.parseArgs(['--cancel-tiers', '--price-window'], {}), /one mode/);
  assert.match(F.USAGE, /--cancel-tiers \[--dry-run\]/);
});

test('tiersKey / feePctFor: one comparable form; the fee of the tier with the largest min_days <= days before', () => {
  assert.equal(F.tiersKey(WANT), '60:0.00,20:40.00,0:100.00');
  assert.equal(F.tiersKey([{ min_days: 0, fee_pct: '100' }, { min_days: 20, fee_pct: 40 }, { min_days: 60, fee_pct: '0.0' }]), F.tiersKey(WANT));
  assert.equal(F.tiersKey(null), '');
  assert.equal(F.tiersKey([{ min_days: 20, fee_pct: '40' }]), ''); // Booking would refuse it: never equal to a valid list
  assert.equal(F.feePctFor(WANT, 55), '40.00');
  assert.equal(F.feePctFor(WANT, 60), '0.00');
  assert.equal(F.feePctFor(WANT, 19), '100.00');
  assert.equal(F.feePctFor(WANT, -2), '100.00');
  assert.equal(F.feePctFor(null, 55), null);
});

test('newestContractOn mirrors TIERS_SQL: published and valid on the day, newest published_at, none last, then the greatest id', () => {
  const list = [
    contract(K_OLD),
    contract(K_NEW, { published_at: '2026-12-01T00:00:00Z', valid_from: '2027-01-01', valid_to: null }),
    contract(K_LATE, { status: 'draft', published_at: null }),
    contract('ffffffff-0000-4000-8000-000000000000', { status: 'expired', published_at: '2026-12-10T00:00:00Z' }),
  ];
  assert.equal(F.newestContractOn(list, '2026-12-31').id, K_OLD); // the newer one starts later
  assert.equal(F.newestContractOn(list, '2027-01-01').id, K_NEW);
  assert.equal(F.newestContractOn(list, '2028-01-01').id, K_NEW); // open end
  assert.equal(F.newestContractOn(list, '2026-09-30'), null);
  const tie = [contract(K_OLD, { published_at: '2026-11-01T00:00:00Z' }), contract(K_NEW, { published_at: '2026-11-01T00:00:00Z' })];
  assert.equal(F.newestContractOn(tie, WALK).id, K_NEW); // 'aa…' > '1d…'
  const none = [contract(K_NEW, { published_at: null }), contract(K_OLD)];
  assert.equal(F.newestContractOn(none, WALK).id, K_OLD); // NULLS LAST
});

test('tiersPlan: covered, create (a copy of the walk day\'s contract, validity widened), resume, never another person\'s draft, refused', () => {
  const base = contract(K_OLD, { valid_from: '2027-01-10', valid_to: '2027-03-31' });
  const plan = F.tiersPlan({ contracts: [base], termsOf: { [K_OLD]: BASE_TERMS }, tiers: WANT, window: WINDOW, walkDay: WALK });
  assert.equal(plan.state, 'create');
  assert.equal(plan.base.id, K_OLD);
  assert.equal(plan.byDay.length, 166);
  assert.deepEqual(plan.gaps, [{ from: '2026-12-30', to: '2027-01-09' }, { from: '2027-04-01', to: '2027-06-13' }]);
  assert.equal(plan.wrong.length, 166);
  assert.deepEqual(plan.body, { title: 'Lantern package rates 2027 (cancellation tiers)', valid_from: '2026-12-30', valid_to: '2027-06-13', currency: 'USD',
    notes: F.DEFAULTS.tiersNote, reference: 'LDMC-27', payment_terms: 'Deposit then balance', cancellation_policy: 'See the tiers' });
  // the base's wider validity is kept; an open end stays open; the suffix is never doubled
  const wide = F.tiersPlan({ contracts: [contract(K_OLD, { valid_to: null, title: 'Lantern (cancellation tiers)', notes: 'Rates from the e-mail' })],
    termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK });
  assert.equal(wide.body.valid_from, '2026-10-01');
  assert.equal(wide.body.valid_to, null);
  assert.equal(wide.body.title, 'Lantern (cancellation tiers)');
  assert.equal(wide.body.notes, `${F.DEFAULTS.tiersNote}\n\nRates from the e-mail`);
  assert.equal(F.tiersPlan({ contracts: [contract(K_OLD, { title: 'x'.repeat(200) })], termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK }).body.title.length, 200);
  // covered: the newest contract of every date has the tiers (even when an older one lacks them)
  const both = [contract(K_OLD), contract(K_NEW, { published_at: '2026-12-01T00:00:00Z' })];
  const covered = F.tiersPlan({ contracts: both, termsOf: { [K_OLD]: BASE_TERMS, [K_NEW]: { ...BASE_TERMS, cancellation_tiers: WANT } }, tiers: WANT, window: WINDOW, walkDay: WALK });
  assert.equal(covered.state, 'covered');
  assert.equal(covered.base.id, K_NEW);
  // other tiers in force: create
  assert.equal(F.tiersPlan({ contracts: both, termsOf: { [K_NEW]: { ...BASE_TERMS, cancellation_tiers: [{ min_days: 0, fee_pct: '100.00' }] } }, tiers: WANT, window: WINDOW, walkDay: WALK }).state, 'create');
  // a draft of an earlier run (same title and dates, made by the owner) is resumed; another person's never
  const body = F.tiersPlan({ contracts: [contract(K_OLD)], termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK }).body;
  const draft = contract(K_LATE, { status: 'draft', published_at: null, title: body.title, valid_from: body.valid_from, valid_to: body.valid_to, created_by: OWNER });
  const resume = F.tiersPlan({ contracts: [contract(K_OLD), draft], termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK, ownerId: OWNER });
  assert.equal(resume.state, 'resume');
  assert.equal(resume.draft.id, K_LATE);
  const theirs = F.tiersPlan({ contracts: [contract(K_OLD), { ...draft, created_by: OTHER }], termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK, ownerId: OWNER });
  assert.equal(theirs.state, 'create');
  assert.deepEqual(theirs.others.map((k) => k.id), [K_LATE]);
  const dry = F.tiersPlan({ contracts: [contract(K_OLD), draft], termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK });
  assert.equal(dry.state, 'create'); // no owner id yet: named, never resumed
  assert.deepEqual(dry.others.map((k) => k.id), [K_LATE]);
  // nothing in force on the walk day: nothing to copy
  assert.equal(F.tiersPlan({ contracts: [contract(K_OLD, { valid_to: '2027-01-31' })], termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK }).state, 'refused');
  assert.equal(F.tiersPlan({ contracts: [], termsOf: {}, tiers: WANT, window: WINDOW, walkDay: WALK }).state, 'refused');
});

test('termsWithTiers keeps every other term; termsKey / rulesKey compare Booking\'s answers', () => {
  const t = F.termsWithTiers(BASE_TERMS, WANT);
  assert.deepEqual(t, { ...BASE_TERMS, cancellation_tiers: WANT });
  assert.deepEqual(F.termsWithTiers(undefined, WANT), { ...EMPTY_TERMS, cancellation_tiers: WANT });
  assert.equal(F.termsKey(t), F.termsKey({ ...BASE_TERMS, deposit_pct: '30', cancellation_tiers: [...WANT].reverse() }));
  assert.notEqual(F.termsKey(t), F.termsKey(BASE_TERMS));
  assert.notEqual(F.termsKey(t), F.termsKey({ ...t, child_pct: null }));
  assert.equal(F.rulesKey(EMPTY_RULES), '');
  assert.equal(F.rulesKey(BASE_RULES), F.rulesKey({ surcharge_free_cancel_pct: '10.00', auto_accept_full_confirm: true, request_answer_hours: 24 }));
  assert.notEqual(F.rulesKey(BASE_RULES), F.rulesKey(EMPTY_RULES));
});

test('tiersGuard: synthetic the way Booking reads it (mark AND made by the E2E pricing maker), active, the contracts its own', () => {
  assert.deepEqual(F.tiersGuard({ supplier: synthSupplier(), makerId: MAKER, contracts: [contract(K_OLD)] }), []);
  assert.deepEqual(F.tiersGuard({ supplier: synthSupplier({ created_by: { id: MAKER.toUpperCase() } }), makerId: MAKER }), []);
  const one = (supplier, contracts = []) => F.tiersGuard({ supplier, makerId: MAKER, contracts }).join('; ');
  assert.match(one(synthSupplier({ company_name: 'Golden Reed Travel' })), /not synthetic/);
  assert.match(one(synthSupplier({ company_name: 'Synthetic Lantern DMC' })), /not synthetic/); // the mark is case sensitive
  assert.match(one(synthSupplier({ created_by: OTHER })), /not made by the E2E pricing maker/);
  assert.match(one(synthSupplier({ status: 'inactive' })), /inactive/);
  assert.match(one(synthSupplier(), [contract(K_OLD, { supplier_id: SUP_X })]), new RegExp(`contract ${K_OLD} does not belong`));
  assert.match(one(null), /not found/);
  assert.match(F.tiersGuard({ supplier: synthSupplier(), makerId: null }).join(), /not made by/);
});

test('writes of --cancel-tiers: owner create / terms / rules and checker publish, each pinned to the guarded ids; nothing else', () => {
  const pins = F.newPins();
  const ct = { mode: 'cancel-tiers' };
  const pub = { status: 'published' };
  // no pins yet: refused
  assert.throws(() => F.assertWrite('POST', 'suppliers/TEST-000019/contracts', { who: 'owner', ...ct, pins }), /refused/);
  assert.throws(() => F.assertWrite('PUT', `contracts/${K_NEW}/terms`, { who: 'owner', ...ct }), /refused/);
  pins.suppliers.add('TEST-000019');
  pins.suppliers.add(SUP_C);
  pins.contracts.add(K_NEW);
  assert.equal(F.assertWrite('POST', 'suppliers/TEST-000019/contracts', { who: 'owner', ...ct, pins }), 'contract-create');
  assert.equal(F.assertWrite('POST', `suppliers/${SUP_C.toUpperCase()}/contracts`, { who: 'owner', ...ct, pins }), 'contract-create');
  assert.equal(F.assertWrite('PUT', `contracts/${K_NEW}/terms`, { who: 'owner', ...ct, pins }), 'contract-terms');
  assert.equal(F.assertWrite('PUT', `contracts/${K_NEW}/commercial-rules`, { who: 'owner', ...ct, pins }), 'contract-rules');
  assert.equal(F.assertWrite('PATCH', `contracts/${K_NEW}`, { who: 'checker', ...ct, pins, body: pub }), 'contract-publish');
  assert.equal(F.assertWrite('GET', `contracts/${K_OLD}/terms`, { who: 'maker', mode: 'plan' }), 'read');
  for (const [m, p, who, mode, body] of [
    ['POST', 'suppliers/SUP-000020/contracts', 'owner', 'cancel-tiers'], // not the guarded supplier
    ['PUT', `contracts/${K_OLD}/terms`, 'owner', 'cancel-tiers'], // not the guarded draft
    ['PATCH', `contracts/${K_OLD}`, 'checker', 'cancel-tiers', pub],
    ['PATCH', `contracts/${K_NEW}`, 'checker', 'cancel-tiers', { status: 'expired' }],
    ['PATCH', `contracts/${K_NEW}`, 'checker', 'cancel-tiers', { status: 'published', acknowledge_checks: true }],
    ['PATCH', `contracts/${K_NEW}`, 'checker', 'cancel-tiers', undefined],
    ['PATCH', `contracts/${K_NEW}`, 'owner', 'cancel-tiers', pub], // the writer never publishes
    ['PATCH', `contracts/${K_NEW}`, 'checker', 'cancel-tiers', { title: 'x' }],
    ['PUT', `contracts/${K_NEW}/terms`, 'maker', 'cancel-tiers'],
    ['PUT', `contracts/${K_NEW}/terms`, 'checker', 'cancel-tiers'],
    ['POST', 'suppliers/TEST-000019/contracts', 'maker', 'cancel-tiers'],
    ['POST', 'suppliers/TEST-000019/contracts', 'owner', 'plan'], // a dry run writes nothing
    ['PUT', `contracts/${K_NEW}/terms`, 'owner', 'price-window'],
    ['PATCH', `contracts/${K_NEW}`, 'checker', 'price-window', pub],
    ['POST', 'suppliers/TEST-000019/activate', 'owner', 'cancel-tiers'],
    ['POST', `contracts/${K_NEW}/restrictions`, 'owner', 'cancel-tiers'],
    ['PATCH', 'suppliers/TEST-000019', 'owner', 'cancel-tiers'],
    ['POST', 'suppliers/TEST-000019/rate-sheets', 'owner', 'cancel-tiers'],
    ['POST', 'catalog/price-import?dry_run=false', 'owner', 'cancel-tiers'],
    ['POST', 'suppliers', 'owner', 'cancel-tiers'],
  ]) assert.throws(() => F.assertWrite(m, p, { who, mode, pins, body }), /refused/, `${who} ${mode} ${m} ${p}`);
});

// ── the mode against a fake Booking staff BFF ───────────────────────────────────────────────────────────────────────

function fakeBooking({ supplier = synthSupplier(), contracts = [contract(K_OLD)], terms = { [K_OLD]: BASE_TERMS }, rules = { [K_OLD]: BASE_RULES },
  publishStatus = 200 } = {}) {
  const calls = [];
  const state = { supplier: { ...supplier }, contracts: contracts.map((k) => ({ ...k })), terms: { ...terms }, rules: { ...rules } };
  const ok = (data, status = 200) => ({ status, data });
  const make = (who) => async (method, p, body) => {
    calls.push({ who, method, p, body });
    let m;
    const find = (id) => state.contracts.find((k) => k.id === id);
    if (method === 'GET' && p === 'staff/me') return ok({ cis_user_id: who === 'owner' ? OWNER : who === 'checker' ? OTHER : MAKER });
    if (method === 'GET' && p === `suppliers/${state.supplier.code}`) return ok(state.supplier);
    if (method === 'GET' && p === `suppliers/${state.supplier.code}/contracts`) return ok({ items: state.contracts });
    if ((m = /^contracts\/([^/]+)(?:\/(terms|commercial-rules))?$/.exec(p))) {
      const k = find(m[1]);
      if (!k) return ok({ detail: 'contract_not_found' }, 404);
      if (method === 'GET' && !m[2]) return ok(k);
      if (method === 'GET' && m[2] === 'terms') return ok({ contract_id: k.id, contract_status: k.status, terms: state.terms[k.id] || EMPTY_TERMS });
      if (method === 'GET') return ok({ contract_id: k.id, rules: state.rules[k.id] || EMPTY_RULES });
      if (k.status !== 'draft' && method === 'PUT') return ok({ detail: 'contract_locked' }, 409);
      if (method === 'PUT' && m[2] === 'terms') { state.terms[k.id] = { ...EMPTY_TERMS, ...body }; k.writers = [...(k.writers || []), who]; return ok({}); }
      if (method === 'PUT') { state.rules[k.id] = { ...EMPTY_RULES, ...body }; k.writers = [...(k.writers || []), who]; return ok({}); }
      if (method === 'PATCH') {
        if (publishStatus !== 200) return ok({ detail: { error: 'maker_checker' } }, publishStatus);
        if ((k.writers || []).includes(who)) return ok({ detail: 'maker_checker' }, 403);
        Object.assign(k, { status: 'published', published_at: '2026-12-15T03:01:02.000001Z' });
        return ok(k);
      }
    }
    if (method === 'POST' && p === `suppliers/${state.supplier.code}/contracts`) {
      const k = { ...body, id: K_NEW, supplier_id: state.supplier.id, status: 'draft', published_at: null, created_by: OWNER, writers: [who] };
      state.contracts.push(k);
      return ok(k, 201);
    }
    return ok({ detail: 'not_in_fake' }, 418);
  };
  return { api: make('maker'), owner: async () => make('owner'), checker: async () => make('checker'), calls, state };
}

const tiersRun = (opts, fake, log = [], extra = {}) => new Fixture({ mode: 'cancel-tiers', contractTour: '0323168d-ad63-4003-aff7-57d7b9f7c70d',
  contractDmc: 'TEST-000019', handTour: null, dryRun: !!opts.dryRun, tiers: opts.tiers || WANT },
  { api: fake.api, owner: fake.owner, checker: fake.checker, booking: B, now: NOW, log: (l) => log.push(l), handoffFile: process.env.UAT_B2B_HANDOFF_FILE, ...extra });

test('--cancel-tiers --dry-run reads only (as the maker), never signs the owner or the checker in, and names the plan', async () => {
  const fake = fakeBooking();
  let signedIn = 0;
  const log = [];
  const r = await tiersRun({ dryRun: true }, fake, log, { owner: async () => { signedIn++; return fake.owner(); }, checker: async () => { signedIn++; return fake.checker(); } }).cancelTiers();
  assert.equal(r.code, EXIT.done);
  assert.equal(signedIn, 0);
  assert.ok(fake.calls.every((c) => c.method === 'GET' && c.who === 'maker'));
  assert.deepEqual(r.report.writes, []);
  assert.equal(r.report.state_before, 'create');
  assert.equal(r.report.base, K_OLD);
  assert.equal(r.report.dates_without_tiers, 166);
  const text = log.join('\n');
  assert.match(text, /window 2026-12-30\.\.2027-06-13; walk day 2027-02-08; tiers 60:0\.00,20:40\.00,0:100\.00/);
  assert.match(text, /dry run, would: the E2E owner drafts "Lantern package rates 2027 \(cancellation tiers\)" \(2026-10-01\.\.2027-09-30, USD/);
});

test('--cancel-tiers: owner drafts the copy (terms kept + tiers, rules copied), checker publishes, read back on today+55; again: nothing', async () => {
  const fake = fakeBooking();
  const log = [];
  const r = await tiersRun({}, fake, log).cancelTiers();
  assert.equal(r.code, EXIT.done, log.join('\n'));
  assert.deepEqual(fake.calls.filter((c) => c.method !== 'GET').map((c) => `${c.who} ${c.method} ${c.p}`), [
    'owner POST suppliers/TEST-000019/contracts', `owner PUT contracts/${K_NEW}/terms`, `owner PUT contracts/${K_NEW}/commercial-rules`,
    `checker PATCH contracts/${K_NEW}`]);
  const create = fake.calls.find((c) => c.method === 'POST');
  assert.equal(create.body.title, 'Lantern package rates 2027 (cancellation tiers)');
  assert.equal(create.body.valid_from, '2026-10-01');
  assert.equal(create.body.valid_to, '2027-09-30');
  assert.deepEqual(fake.calls.find((c) => c.p.endsWith('/terms') && c.method === 'PUT').body, { ...BASE_TERMS, cancellation_tiers: WANT });
  assert.deepEqual(fake.calls.find((c) => c.p.endsWith('/commercial-rules') && c.method === 'PUT').body, BASE_RULES);
  assert.deepEqual(fake.calls.find((c) => c.method === 'PATCH').body, { status: 'published' });
  assert.deepEqual(r.report.writes.map((w) => `${w.who} ${w.rule}`), ['owner contract-create', 'owner contract-terms', 'owner contract-rules', 'checker contract-publish']);
  assert.equal(r.report.contract, K_NEW);
  assert.equal(r.report.read_back.contract, K_NEW);
  assert.deepEqual(r.report.read_back.tiers, WANT);
  assert.equal(r.report.state_after, 'covered');
  assert.equal(fake.state.contracts.find((k) => k.id === K_OLD).status, 'published'); // the older contract keeps its rates
  assert.match(log.join('\n'), new RegExp(`read back: TEST-000019 on 2027-02-08: contract ${K_NEW}, tiers 60\\+ days 0\\.00 %, 20\\+ days 40\\.00 %, 0\\+ days 100\\.00 % \\(fee 40\\.00 %`));
  const n = fake.calls.length;
  const again = await tiersRun({}, fake, []).cancelTiers();
  assert.equal(again.code, EXIT.done);
  assert.equal(again.report.state_before, 'covered');
  assert.ok(fake.calls.slice(n).every((c) => c.method === 'GET' && c.who === 'maker'));
});

test('--cancel-tiers resumes the owner\'s draft of an earlier run (no second draft) and skips the writes already done', async () => {
  const body = F.draftBody(contract(K_OLD), WINDOW);
  const draft = { ...body, id: K_NEW, supplier_id: SUP_C, status: 'draft', published_at: null, created_by: OWNER, writers: ['owner'] };
  const fake = fakeBooking({ contracts: [contract(K_OLD), draft], terms: { [K_OLD]: BASE_TERMS, [K_NEW]: { ...BASE_TERMS, cancellation_tiers: WANT } } });
  const log = [];
  const r = await tiersRun({}, fake, log).cancelTiers();
  assert.equal(r.code, EXIT.done, log.join('\n'));
  assert.deepEqual(fake.calls.filter((c) => c.method !== 'GET').map((c) => `${c.who} ${c.method} ${c.p}`), [
    `owner PUT contracts/${K_NEW}/commercial-rules`, `checker PATCH contracts/${K_NEW}`]);
  assert.match(log.join('\n'), new RegExp(`resumed the draft ${K_NEW}`));
});

test('--cancel-tiers refuses (exit 5, nothing written): a real DMC, another maker\'s, an inactive one, no contract in force', async () => {
  for (const [supplier, re] of [
    [synthSupplier({ company_name: 'Golden Reed Travel' }), /not synthetic/],
    [synthSupplier({ created_by: OTHER }), /not made by the E2E pricing maker/],
    [synthSupplier({ status: 'inactive' }), /inactive/],
  ]) {
    for (const dryRun of [true, false]) {
      const fake = fakeBooking({ supplier });
      const r = tiersRun({ dryRun }, fake).cancelTiers();
      await assert.rejects(r, (e) => e.code === EXIT.refused && re.test(e.message));
      assert.ok(fake.calls.every((c) => c.method === 'GET' && c.who === 'maker'));
    }
  }
  const fake = fakeBooking({ contracts: [contract(K_OLD, { valid_to: '2027-01-31' })] });
  await assert.rejects(tiersRun({}, fake).cancelTiers(), (e) => e.code === EXIT.refused && /no published contract in force on 2027-02-08/.test(e.message));
  assert.ok(fake.calls.every((c) => c.method === 'GET'));
  // the walk day's contract belongs to another supplier (a bad answer): refused before any write
  const odd = fakeBooking({ contracts: [contract(K_OLD, { supplier_id: SUP_X })] });
  await assert.rejects(tiersRun({}, odd).cancelTiers(), (e) => e.code === EXIT.refused && /does not belong/.test(e.message));
  assert.ok(odd.calls.every((c) => c.method === 'GET'));
});

test('--cancel-tiers stops when the publish is refused, and when the supplier changed before the publish (guard 2)', async () => {
  const fake = fakeBooking({ publishStatus: 403 });
  await assert.rejects(tiersRun({}, fake).cancelTiers(), (e) => e.code === EXIT.refused && /publish .* answered 403 maker_checker/.test(e.message));
  assert.equal(fake.state.contracts.find((k) => k.id === K_NEW).status, 'draft');
  const late = fakeBooking();
  const owner = late.owner;
  const ownerFn = async () => {
    const api = await owner();
    return async (method, p, body) => {
      const r = await api(method, p, body);
      if (method === 'PUT' && p.endsWith('/commercial-rules')) late.state.supplier.company_name = 'Golden Reed Travel'; // renamed meanwhile
      return r;
    };
  };
  await assert.rejects(tiersRun({}, late, [], { owner: ownerFn }).cancelTiers(), (e) => e.code === EXIT.refused && /not synthetic/.test(e.message));
  assert.ok(!late.calls.some((c) => c.method === 'PATCH'));
});

test('the fixture refuses a --cancel-tiers write to an id its guard did not pin, before it reaches the API', async () => {
  const fake = fakeBooking();
  const fx = tiersRun({}, fake);
  await assert.rejects(fx.call('PUT', `contracts/${K_OLD}/terms`, BASE_TERMS, 'owner'), /refused/);
  await assert.rejects(fx.call('PATCH', `contracts/${K_OLD}`, { status: 'published' }, 'checker'), /refused/);
  assert.equal(fake.calls.length, 0);
});
