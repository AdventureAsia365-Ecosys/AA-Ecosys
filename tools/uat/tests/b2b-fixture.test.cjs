// Unit tests of the B2B rehearsal fixture tool (tools/uat/b2b-fixture.cjs, lib/b2b-fixture.cjs, lib/xlsx-mini.cjs).
// No browser, no network, no AWS: a fake Booking staff BFF answers the calls (mocked fetch).
//   node --test tools/uat/tests/*.test.cjs
// Every name, id, code and amount below is invented.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');

const SCRATCH = fs.mkdtempSync(path.join(os.tmpdir(), 'b2b-fixture-test-'));
process.env.UAT_B2B_HANDOFF_FILE = path.join(SCRATCH, 'handoff.json');
process.env.UAT_B2B_FIXTURE_OUT = SCRATCH;
const F = require('../lib/b2b-fixture.cjs');
const X = require('../lib/xlsx-mini.cjs');
const { Fixture, Stop, EXIT } = require('../b2b-fixture.cjs');

const B = 'https://booking.example-lumi.lumiguides.it.com';
const MAKER = '7a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d';
const OTHER = '8b2c3d4e-5f6a-4b7c-9d8e-0f1a2b3c4d5e';
const CONTRACT = '0323168d-ad63-4003-aff7-57d7b9f7c70d';
const T_FIT = '1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d';
const T_COMP = '2b3c4d5e-6f7a-4b8c-9d0e-1f2a3b4c5d6e';
const T_DEP = '3c4d5e6f-7a8b-4c9d-8e0f-2a3b4c5d6e7f';
const T_REAL = '4d5e6f7a-8b9c-4d0e-9f1a-3b4c5d6e7f80';
const SUP_C = '5e6f7a8b-9c0d-4e1f-8a2b-4c5d6e7f8091';
const SUP_A = '6f7a8b9c-0d1e-4f2a-9b3c-5d6e7f8091a2';
const SUP_N = '7a8b9c0d-1e2f-4a3b-8c4d-6e7f8091a2b3';
const V_NEW = '8b9c0d1e-2f3a-4b4c-9d5e-7f8091a2b3c4';
const NOW = () => new Date('2026-12-06T03:00:00Z'); // 2026-12-06 in ICT

test('xlsx-mini: CRC-32, column names, a stored zip holding the sheets, refused cells and names', () => {
  assert.equal(X.crc32(Buffer.from('123456789')), 0xcbf43926);
  assert.deepEqual([0, 25, 26, 27, 701, 702].map(X.colName), ['A', 'Z', 'AA', 'AB', 'ZZ', 'AAA']);
  const buf = X.workbook([{ name: 'Tours', rows: [['Tour key', 'Supplier code'], ['k1', 'SUP-000901']] }, { name: 'Prices', rows: [['A'], ['<b>&']] }]);
  assert.equal(buf.readUInt32LE(0), 0x04034b50); // a zip
  const text = buf.toString('latin1');
  for (const part of ['[Content_Types].xml', 'xl/workbook.xml', 'xl/worksheets/sheet1.xml', 'xl/worksheets/sheet2.xml', 'name="Prices"',
    '<c r="B2" t="inlineStr"><is><t xml:space="preserve">SUP-000901</t></is></c>', '&lt;b&gt;&amp;']) {
    assert.ok(text.includes(part), part);
  }
  assert.equal(X.workbook([{ name: 'A', rows: [['x']] }]).toString('hex'), X.workbook([{ name: 'A', rows: [['x']] }]).toString('hex')); // same bytes
  assert.throws(() => X.workbook([{ name: 'A', rows: [['=SUM(1)']] }]), /formula/);
  assert.ok(X.workbook([{ name: 'A', rows: [['-12.5']] }])); // a negative number is not a formula
  assert.throws(() => X.workbook([{ name: 'A/B', rows: [] }]), /sheet name/);
  assert.throws(() => X.workbook([{ name: 'A', rows: [] }, { name: 'a', rows: [] }]), /twice/);
  assert.throws(() => X.workbook([]), /at least one/);
});

test('parseArgs: one mode, UUID tours, the runbook defaults and the hand-off', () => {
  const a = F.parseArgs(['--plan'], {});
  assert.equal(a.mode, 'plan');
  assert.equal(a.contractTour, F.DEFAULTS.contractTour);
  assert.equal(a.contractDmc, 'SUP-000019');
  assert.equal(a.handTour, null);
  assert.equal(F.parseArgs(['--apply', '--hand-tour', T_FIT], {}).handTour, T_FIT);
  assert.equal(F.parseArgs(['--plan'], { UAT_B2B_CONTRACT_TOUR: T_COMP }).contractTour, T_COMP);
  assert.equal(F.parseArgs(['--plan'], {}, { contract_tour: T_DEP }).contractTour, T_DEP);
  assert.equal(F.parseArgs(['--plan', '--contract-dmc', 'sup-000777'], {}).contractDmc, 'SUP-000777');
  assert.throws(() => F.parseArgs([], {}), /usage/);
  assert.throws(() => F.parseArgs(['--plan', '--apply'], {}), /one mode/);
  assert.throws(() => F.parseArgs(['--plan', '--hand-tour', 'tour-x'], {}), /not a tour key/);
  assert.throws(() => F.parseArgs(['--plan', '--hand-tour', CONTRACT], {}), /differ/);
  assert.throws(() => F.parseArgs(['--plan', '--contract-dmc', 'HTL-1'], {}), /supplier code/);
  assert.throws(() => F.parseArgs(['--plan', '--approve'], {}), /unknown argument/);
});

const supplier = (id, code, name, status, by = MAKER, categories = ['dmc']) => ({ id, code, company_name: name, status, created_by: by, categories });

test('synthetic DMCs: marked, made by the maker, not the contract tour\'s; active first; pick keeps, uses, waits or creates', () => {
  const excluded = F.excludedDmcs({ contractDmc: 'SUP-000019', contractPlan: { supplier: { id: SUP_C, code: 'SUP-000901', company_name: 'SYNTHETIC Lantern DMC' } },
    contractPackages: [{ supplier_id: SUP_C, supplier_code: 'SUP-000901' }] });
  assert.ok(excluded.codes.has('SUP-000019') && excluded.codes.has('SUP-000901') && excluded.ids.has(SUP_C));
  const rows = [
    supplier(SUP_C, 'SUP-000901', 'SYNTHETIC Lantern DMC', 'active'),
    supplier(SUP_A, 'SUP-000903', 'SYNTHETIC Ember DMC', 'active'),
    supplier(SUP_N, 'SUP-000904', 'SYNTHETIC Pending DMC', 'pending'),
    supplier('9c0d1e2f-3a4b-4c5d-8e6f-8091a2b3c4d5', 'SUP-000905', 'SYNTHETIC Other Maker', 'active', OTHER),
    supplier('a0d1e2f3-4b5c-4d6e-9f7a-91a2b3c4d5e6', 'SUP-000906', 'Synthetic lower case', 'active'),
    supplier('b1e2f3a4-5c6d-4e7f-8a8b-a2b3c4d5e6f7', 'SUP-000907', 'SYNTHETIC Gone', 'inactive'),
  ];
  const d = F.synthDmcs(rows, { makerId: MAKER, excluded });
  assert.deepEqual(d.active.map((x) => x.code), ['SUP-000903']);
  assert.deepEqual(d.pending.map((x) => x.code), ['SUP-000904']);
  assert.deepEqual(d.other.map((x) => x.code).sort(), ['SUP-000901', 'SUP-000905', 'SUP-000907']); // lower case is not marked at all
  assert.equal(F.pickDmc(d, { id: SUP_A, code: 'SUP-000903', company_name: 'SYNTHETIC Ember DMC' }).action, 'keep');
  assert.equal(F.pickDmc(d, null).action, 'use');
  assert.equal(F.pickDmc({ active: [], pending: d.pending, other: [] }, null).action, 'wait');
  assert.equal(F.pickDmc({ active: [], pending: [], other: [] }, null).action, 'create');
  assert.deepEqual(F.newDmcBody(), { company_name: 'SYNTHETIC Rehearsal DMC Two', categories: ['dmc'] });
  assert.ok(F.isMarked(F.newDmcBody().company_name));
});

const planRow = (id, extra = {}) => ({ source_id: id, plan_id: `plan-${id.slice(0, 4)}`, duration_days: 3, sellable: false, supplier: null, ...extra });

test('prefilter: a plan row, days, never the contract tour, never a real or the contract DMC; ranked', () => {
  const excluded = F.excludedDmcs({ contractDmc: 'SUP-000019' });
  const rows = [
    planRow(T_COMP, { duration_days: 2, sellable: true }),
    planRow(T_FIT, { duration_days: 5 }),
    planRow(T_DEP, { supplier: { id: SUP_A, code: 'SUP-000903', company_name: 'SYNTHETIC Ember DMC' }, duration_days: 9 }),
    planRow(T_REAL, { supplier: { id: SUP_C, code: 'SUP-000902', company_name: 'Ember Valley Tours' } }),
    planRow(CONTRACT),
    planRow('c2f3a4b5-6d7e-4f8a-9b9c-b3c4d5e6f7a8', { plan_id: null }),
    planRow('d3a4b5c6-7e8f-4a9b-8cad-c4d5e6f7a8b9', { duration_days: null }),
    planRow('e4b5c6d7-8f9a-4bab-9cbe-d5e6f7a8b9ca', { supplier: { code: 'SUP-000019', company_name: 'SYNTHETIC Contract DMC' } }),
  ];
  assert.deepEqual(F.prefilter(rows, { contractTour: CONTRACT, excluded }).map((r) => r.source_id), [T_DEP, T_FIT, T_COMP]);
});

test('versions and the full check of a candidate', () => {
  const today = '2026-12-06';
  const w = F.windows(today);
  assert.deepEqual(w.write, { from: '2027-01-05', to: '2027-06-04' });
  assert.deepEqual(w.need, { from: '2027-04-05', to: '2027-05-05' });
  const v = (no, status, from, to, by = MAKER) => ({ id: `v${no}`, version_no: no, status, travel_from: from, travel_to: to, created_by: { id: by, name: 'Someone' } });
  const opts = { makerId: MAKER, need: w.need, write: w.write };
  assert.equal(F.versionState([], opts).state, 'none');
  assert.equal(F.versionState([v(1, 'published', '2027-01-01', '2027-12-31')], opts).state, 'published');
  assert.equal(F.versionState([v(1, 'published', '2027-01-01', '2027-04-30')], opts).state, 'none'); // does not cover the trip
  assert.equal(F.versionState([v(2, 'pending', '2027-01-05', '2027-06-04')], opts).state, 'pending');
  assert.equal(F.versionState([v(2, 'pending', '2027-02-01', '2027-02-28', OTHER)], opts).state, 'blocked');
  assert.equal(F.versionState([v(2, 'pending', '2027-08-01', '2027-08-31', OTHER)], opts).state, 'none'); // no overlap
  assert.equal(F.versionState([v(3, 'draft', '2027-01-05', '2027-06-04')], opts).state, 'none'); // a draft is not submitted
  const ok = F.judge(planRow(T_FIT), { components: { items: [] }, departures: { items: [{ status: 'cancelled', start_date: '2027-03-01' }, { status: 'scheduled', start_date: '2026-11-01' }] },
    versions: { items: [] }, today, makerId: MAKER });
  assert.ok(ok.ok);
  assert.deepEqual(ok.notes, ['no operating DMC yet', 'not sellable yet']);
  const bad = F.judge(planRow(T_COMP), { components: { items: [{ label: 'HTL-000901 SYNTHETIC Lodge' }] }, departures: { items: [{ status: 'scheduled', start_date: '2027-03-01' }] },
    versions: { items: [v(4, 'pending', '2027-02-01', '2027-02-28', OTHER)] }, today, makerId: MAKER });
  assert.equal(bad.ok, false);
  assert.equal(bad.problems.length, 3);
});

test('the workbook: Tours (DMC, sellable untouched) and Prices (b2b, USD, the window, invented round amounts)', () => {
  const s = F.workbookSheets({ tourKey: T_FIT, dmcCode: 'SUP-000903', today: '2026-12-06' });
  assert.deepEqual(s[0], { name: 'Tours', rows: [['Tour key', 'Supplier code'], [T_FIT, 'SUP-000903']] });
  assert.equal(s[1].name, 'Prices');
  assert.deepEqual(s[1].rows[1], [T_FIT, 'b2b', '2027-01-05', '2027-06-04', '1', '1', 'USD', '1500.00', null]);
  assert.deepEqual(s[1].rows[2], [T_FIT, 'b2b', '2027-01-05', '2027-06-04', '2', null, 'USD', '1200.00', '300.00']);
  assert.ok(!s.some((x) => /depart|component|meeting/i.test(x.name)));
  assert.equal(F.workbookSheets({ tourKey: T_FIT, dmcCode: 'SUP-000903', today: '2026-12-06', withPrices: false }).length, 1);
  assert.throws(() => F.workbookSheets({ tourKey: 'x', dmcCode: 'SUP-1', today: '2026-12-06' }), /UUID/);
  assert.throws(() => F.workbookSheets({ tourKey: T_FIT, dmcCode: 'HTL-1', today: '2026-12-06' }), /supplier code/);
  assert.ok(X.workbook(s).length > 500);
});

test('writes: only create a supplier, import a workbook, submit a version; never approve, sellable or activate', () => {
  assert.equal(F.assertWrite('GET', 'catalog/trip-plans?limit=100'), 'read');
  assert.equal(F.assertWrite('POST', 'suppliers'), 'supplier-create');
  assert.equal(F.assertWrite('POST', 'catalog/price-import?dry_run=true'), 'price-import');
  assert.equal(F.assertWrite('POST', 'catalog/price-import?dry_run=false'), 'price-import');
  assert.equal(F.assertWrite('POST', `catalog/price-versions/${V_NEW}/submit`), 'version-submit');
  for (const [m, p] of [
    ['POST', `catalog/price-versions/${V_NEW}/approve`], ['POST', `catalog/price-versions/${V_NEW}/reject`],
    ['POST', `catalog/price-versions/${V_NEW}/withdraw`], ['PUT', `catalog/price-versions/${V_NEW}`],
    ['POST', 'catalog/price-workbench/actions'], ['PUT', `catalog/trip-plans/${T_FIT}/commercial`],
    ['POST', `suppliers/${SUP_N}/activate`], ['POST', 'catalog/price-import'], ['PATCH', 'suppliers'],
    ['POST', `catalog/price-versions/${V_NEW}/submit/x`], ['POST', `catalog/trip-plans/${T_FIT}/price-versions`],
  ]) assert.throws(() => F.assertWrite(m, p), /refused/, `${m} ${p}`);
});

test('import outcomes and the tech lead steps', () => {
  assert.match(F.importOutcome(422, { detail: 'price_import_invalid', errors: [{ sheet: 'Tours', row: 2, column: 'Supplier code', code: 'supplier_inactive', message: 'not active' }] }, T_FIT).reason,
    /Tours row 2 Supplier code supplier_inactive/);
  assert.match(F.importOutcome(403, { detail: 'e2e_synthetic_only' }, T_FIT).reason, /not synthetic has a quote/);
  assert.deepEqual(F.importOutcome(200, { price_drafts: [{ tour_key: T_FIT, version_id: V_NEW, unchanged: false }] }, T_FIT).draft.version_id, V_NEW);
  const dmc = { id: SUP_A, code: 'SUP-000903', name: 'SYNTHETIC Ember DMC', status: 'active' };
  const steps = F.techLeadSteps({ booking: B, tourKey: T_FIT, dmc, version: { version_no: 2, status: 'pending' }, sellable: false, today: '2026-12-06' });
  assert.equal(steps.length, 2);
  assert.equal(steps[0].url, `${B}/pricing/workbench?tour=${T_FIT}&tab=versions`);
  assert.equal(steps[0].click, 'Approve');
  assert.ok(steps[0].check.includes('Travel dates: 2027-01-05 to 2027-06-04'));
  assert.equal(steps[1].url, `${B}/catalog/trip-plans/${T_FIT}`);
  const act = F.techLeadSteps({ booking: B, tourKey: T_FIT, dmc: { ...dmc, status: 'pending' }, version: null, sellable: false, today: '2026-12-06' });
  assert.equal(act.length, 1);
  assert.equal(act[0].url, `${B}/suppliers/${SUP_A}`);
  assert.deepEqual(F.renderSteps([]), ['tech lead: nothing to do (version published, tour sellable)']);
  assert.match(F.renderSteps(steps).join('\n'), /open: {2}https:\/\/booking\.example-lumi/);
  assert.deepEqual(F.handoff({ contractTour: CONTRACT, handTour: T_FIT }), { contract_tour: CONTRACT, hand_tour: T_FIT });
});

// ── the fixture against a fake Booking staff BFF ────────────────────────────────────────────────────────────────────

function fakeBooking({ suppliers = [], plans = {}, components = {}, departures = {}, versions = {}, importStatus = 200, importBody = null } = {}) {
  const calls = [];
  const state = { suppliers: suppliers.map((s) => ({ ...s })), plans: JSON.parse(JSON.stringify(plans)), versions: JSON.parse(JSON.stringify(versions)), imports: [] };
  const ok = (data, status = 200) => ({ status, data });
  const api = async (method, p, body) => {
    calls.push({ method, p, body });
    const [route, query = ''] = p.split('?');
    const q = new URLSearchParams(query);
    let m;
    if (method === 'GET' && route === 'staff/me') return ok({ cis_user_id: MAKER, email: 'pricing-maker@example.invalid' });
    if (method === 'GET' && route === 'services') return ok({ items: [{ service_type: 'package', source_id: CONTRACT, status: 'active', supplier_id: SUP_C, supplier_code: 'SUP-000019', supplier_name: 'SYNTHETIC Lantern DMC' }] });
    if (method === 'GET' && route === 'suppliers') {
      const items = state.suppliers.filter((s) => s.company_name.toUpperCase().includes(String(q.get('q') || '').toUpperCase()));
      return ok({ items: items.slice(Number(q.get('offset')), Number(q.get('offset')) + Number(q.get('limit'))), total: items.length });
    }
    if (method === 'GET' && route === 'catalog/trip-plans') {
      const items = Object.values(state.plans);
      return ok({ items: items.slice(Number(q.get('offset')), Number(q.get('offset')) + Number(q.get('limit'))), total: items.length });
    }
    if ((m = /^catalog\/trip-plans\/([^/]+)(?:\/(components|departures|price-versions))?$/.exec(route)) && method === 'GET') {
      const id = decodeURIComponent(m[1]);
      if (!state.plans[id]) return ok({ detail: 'trip_plan_not_found' }, 404);
      if (m[2] === 'components') return ok({ items: components[id] || [] });
      if (m[2] === 'departures') return ok({ items: departures[id] || [] });
      if (m[2] === 'price-versions') return ok({ source_id: id, items: state.versions[id] || [] });
      return ok(state.plans[id]);
    }
    if (method === 'POST' && route === 'suppliers') {
      const s = { id: SUP_N, code: 'SUP-000950', company_name: body.company_name, status: 'pending', created_by: MAKER, categories: body.categories };
      state.suppliers.push(s);
      return ok(s, 201);
    }
    if (method === 'POST' && route === 'catalog/price-import') {
      state.imports.push({ dryRun: q.get('dry_run'), bytes: Buffer.from(body.data_base64, 'base64') });
      if (importStatus !== 200) return ok(importBody, importStatus);
      const text = Buffer.from(body.data_base64, 'base64').toString('latin1');
      const key = Object.keys(state.plans).find((k) => text.includes(k));
      const code = /SUP-\d+/.exec(text)[0];
      const withPrices = text.includes('name="Prices"');
      if (q.get('dry_run') === 'false') {
        const sup = state.suppliers.find((s) => s.code === code);
        state.plans[key].supplier = { id: sup.id, code, company_name: sup.company_name, status: sup.status };
        if (withPrices) (state.versions[key] = state.versions[key] || []).push({ id: V_NEW, version_no: 7, status: 'draft', travel_from: '2027-01-05', travel_to: '2027-06-04', created_by: { id: MAKER, name: 'Maker' } });
      }
      return ok({ dry_run: q.get('dry_run') === 'true', tours: [], price_drafts: withPrices && q.get('dry_run') === 'false' ? [{ tour_key: key, version_id: V_NEW, rows: 2, unchanged: false }] : [] });
    }
    if (method === 'POST' && (m = /^catalog\/price-versions\/([^/]+)\/submit$/.exec(route))) {
      for (const list of Object.values(state.versions)) for (const v of list) if (v.id === m[1]) v.status = 'pending';
      return ok({ id: m[1], status: 'pending' });
    }
    return ok({ detail: 'not_in_fake' }, 418);
  };
  return { api, calls, state };
}

const contractPlan = { source_id: CONTRACT, plan_id: 'plan-c', duration_days: 5, sellable: true, supplier: null };
const run = (opts, fake, log = []) => new Fixture({ mode: opts.mode, contractTour: CONTRACT, contractDmc: 'SUP-000019', handTour: opts.handTour || null },
  { api: fake.api, booking: B, now: NOW, log: (l) => log.push(l), handoffFile: process.env.UAT_B2B_HANDOFF_FILE });

test('--plan reads only and names what is missing', async () => {
  const fake = fakeBooking({
    suppliers: [supplier(SUP_A, 'SUP-000903', 'SYNTHETIC Ember DMC', 'active')],
    plans: { [CONTRACT]: contractPlan, [T_COMP]: planRow(T_COMP), [T_DEP]: planRow(T_DEP), [T_FIT]: planRow(T_FIT, { duration_days: 4 }) },
    components: { [T_COMP]: [{ label: 'HTL-000901 SYNTHETIC Lodge' }] },
    departures: { [T_DEP]: [{ status: 'scheduled', start_date: '2027-02-01' }] },
  });
  const log = [];
  const r = await run({ mode: 'plan' }, fake, log).plan();
  assert.equal(r.code, EXIT.done);
  assert.equal(r.report.hand_tour, T_FIT);
  assert.equal(r.report.dmc_action, 'use');
  assert.deepEqual(r.report.writes, []);
  assert.ok(fake.calls.every((c) => c.method === 'GET'));
  assert.ok(r.report.missing.some((m) => /operating DMC/.test(m)) && r.report.missing.some((m) => /approval/.test(m)));
  assert.match(log.join('\n'), /skip 2b3c4d5e.*component/);
  assert.match(log.join('\n'), /skip 3c4d5e6f.*fixed departure/);
});

test('--apply with no usable DMC creates one (pending) and waits for the second person; nothing else is written', async () => {
  const fake = fakeBooking({ plans: { [CONTRACT]: contractPlan, [T_FIT]: planRow(T_FIT) } });
  const log = [];
  const r = await run({ mode: 'apply' }, fake, log).apply();
  assert.equal(r.code, EXIT.waiting);
  const writes = fake.calls.filter((c) => c.method !== 'GET');
  assert.deepEqual(writes.map((c) => c.p), ['suppliers']);
  assert.deepEqual(writes[0].body, { company_name: 'SYNTHETIC Rehearsal DMC Two', categories: ['dmc'] });
  assert.ok(log.join('\n').includes(`open:  ${B}/suppliers/${SUP_N}`), 'the activation link is printed');
  assert.match(log.join('\n'), /click: Activate/);
  // run again while still pending: no second supplier
  const again = await run({ mode: 'apply' }, { ...fake, api: fake.api }, []).apply();
  assert.equal(again.code, EXIT.waiting);
  assert.equal(fake.calls.filter((c) => c.method === 'POST' && c.p === 'suppliers').length, 1);
});

test('--apply with an active DMC: dry run, import (DMC + draft prices), submit, read back, hand-off; never approves', async () => {
  fs.rmSync(process.env.UAT_B2B_HANDOFF_FILE, { force: true });
  const fake = fakeBooking({
    suppliers: [supplier(SUP_A, 'SUP-000903', 'SYNTHETIC Ember DMC', 'active'), supplier(SUP_C, 'SUP-000019', 'SYNTHETIC Lantern DMC', 'active')],
    plans: { [CONTRACT]: contractPlan, [T_FIT]: planRow(T_FIT) },
  });
  const log = [];
  const r = await run({ mode: 'apply' }, fake, log).apply();
  assert.equal(r.code, EXIT.done);
  const writes = fake.calls.filter((c) => c.method !== 'GET').map((c) => c.p);
  assert.deepEqual(writes, ['catalog/price-import?dry_run=true', 'catalog/price-import?dry_run=false', `catalog/price-versions/${V_NEW}/submit`]);
  assert.ok(!fake.calls.some((c) => /approve|reject|sellable|commercial|workbench|activate/.test(c.p)));
  const sent = fake.state.imports[1].bytes.toString('latin1');
  assert.ok(sent.includes(T_FIT) && sent.includes('SUP-000903') && sent.includes('1200.00') && !sent.includes('SUP-000019'));
  assert.equal(fake.calls.find((c) => c.p.endsWith('/submit')).body.reason, F.DEFAULTS.reason);
  assert.deepEqual(JSON.parse(fs.readFileSync(process.env.UAT_B2B_HANDOFF_FILE, 'utf8')), { contract_tour: CONTRACT, hand_tour: T_FIT });
  assert.equal(r.report.version.status, 'pending');
  const out = log.join('\n');
  assert.match(out, /tab=versions/);
  assert.match(out, /click: Approve/);
  assert.match(out, /click: Make sellable/);
  // the next run finds the maker's pending version: nothing written again
  const n = fake.calls.length;
  const again = await run({ mode: 'apply' }, fake, []).apply();
  assert.equal(again.code, EXIT.done);
  assert.ok(fake.calls.slice(n).every((c) => c.method === 'GET'));
});

test('--apply stops on a refused import and on a tour with a real DMC; a published version only needs the DMC', async () => {
  const base = { suppliers: [supplier(SUP_A, 'SUP-000903', 'SYNTHETIC Ember DMC', 'active')], plans: { [CONTRACT]: contractPlan, [T_FIT]: planRow(T_FIT) } };
  const refused = fakeBooking({ ...base, importStatus: 403, importBody: { detail: 'e2e_synthetic_only' } });
  await assert.rejects(run({ mode: 'apply' }, refused).apply(), (e) => e instanceof Stop && e.code === EXIT.refused && /not synthetic has a quote/.test(e.message));
  assert.ok(!refused.calls.some((c) => c.p.includes('dry_run=false')));

  const real = fakeBooking({ ...base, plans: { ...base.plans, [T_REAL]: planRow(T_REAL, { supplier: { id: SUP_C, code: 'SUP-000902', company_name: 'Ember Valley Tours' } }) } });
  await assert.rejects(run({ mode: 'apply', handTour: T_REAL }, real).apply(), (e) => e instanceof Stop && /no candidate/.test(e.message));
  assert.ok(real.calls.every((c) => c.method === 'GET'));

  const published = fakeBooking({ ...base, versions: { [T_FIT]: [{ id: 'v1', version_no: 1, status: 'published', travel_from: '2027-01-01', travel_to: '2027-12-31', created_by: { id: OTHER } }] } });
  const r = await run({ mode: 'apply' }, published).apply();
  assert.equal(r.code, EXIT.done);
  const imp = published.state.imports.map((x) => x.bytes.toString('latin1'));
  assert.equal(imp.length, 2);
  assert.ok(imp.every((t) => !t.includes('name="Prices"'))); // the DMC only
  assert.ok(!published.calls.some((c) => c.p.endsWith('/submit')));
});

test('the fixture refuses a write outside its list before it reaches the API', async () => {
  const fake = fakeBooking({ plans: { [CONTRACT]: contractPlan } });
  const fx = run({ mode: 'apply' }, fake);
  await assert.rejects(fx.call('POST', `catalog/price-versions/${V_NEW}/approve`, {}), /refused/);
  assert.equal(fake.calls.length, 0);
});
