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
const SHA = 'ab'.repeat(32);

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
  assert.equal(a.contractDmc, 'TEST-000019');
  assert.equal(a.handTour, null);
  assert.equal(F.parseArgs(['--apply', '--hand-tour', T_FIT], {}).handTour, T_FIT);
  assert.equal(F.parseArgs(['--plan'], { UAT_B2B_CONTRACT_TOUR: T_COMP }).contractTour, T_COMP);
  assert.equal(F.parseArgs(['--plan'], {}, { contract_tour: T_DEP }).contractTour, T_DEP);
  assert.equal(F.parseArgs(['--plan', '--contract-dmc', 'sup-000777'], {}).contractDmc, 'SUP-000777');
  assert.equal(F.parseArgs(['--plan', '--contract-dmc', 'test-000777'], {}).contractDmc, 'TEST-000777'); // AA-1489
  assert.throws(() => F.parseArgs([], {}), /usage/);
  assert.throws(() => F.parseArgs(['--plan', '--apply'], {}), /one mode/);
  assert.throws(() => F.parseArgs(['--plan', '--hand-tour', 'tour-x'], {}), /not a tour key/);
  assert.throws(() => F.parseArgs(['--plan', '--hand-tour', CONTRACT], {}), /differ/);
  assert.throws(() => F.parseArgs(['--plan', '--contract-dmc', 'HTL-1'], {}), /supplier code/);
  assert.throws(() => F.parseArgs(['--plan', '--approve'], {}), /unknown argument/);
});

const supplier = (id, code, name, status, by = MAKER, categories = ['dmc']) => ({ id, code, company_name: name, status, created_by: by, categories });

test('synthetic DMCs: marked, made by the maker, not the contract tour\'s; active first; pick keeps, uses, waits or creates', () => {
  const excluded = F.excludedDmcs({ contractDmc: 'TEST-000019', contractPlan: { supplier: { id: SUP_C, code: 'SUP-000901', company_name: 'SYNTHETIC Lantern DMC' } },
    contractPackages: [{ supplier_id: SUP_C, supplier_code: 'SUP-000901' }] });
  assert.ok(excluded.codes.has('TEST-000019') && excluded.codes.has('SUP-000901') && excluded.ids.has(SUP_C));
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
  const excluded = F.excludedDmcs({ contractDmc: 'TEST-000019' });
  const rows = [
    planRow(T_COMP, { duration_days: 2, sellable: true }),
    planRow(T_FIT, { duration_days: 5 }),
    planRow(T_DEP, { supplier: { id: SUP_A, code: 'SUP-000903', company_name: 'SYNTHETIC Ember DMC' }, duration_days: 9 }),
    planRow(T_REAL, { supplier: { id: SUP_C, code: 'SUP-000902', company_name: 'Ember Valley Tours' } }),
    planRow(CONTRACT),
    planRow('c2f3a4b5-6d7e-4f8a-9b9c-b3c4d5e6f7a8', { plan_id: null }),
    planRow('d3a4b5c6-7e8f-4a9b-8cad-c4d5e6f7a8b9', { duration_days: null }),
    planRow('e4b5c6d7-8f9a-4bab-9cbe-d5e6f7a8b9ca', { supplier: { code: 'TEST-000019', company_name: 'SYNTHETIC Contract DMC' } }),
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

function fakeBooking({ suppliers = [], plans = {}, components = {}, departures = {}, versions = {}, importStatus = 200, importBody = null, noInForce = false,
  approveStatus = 200 } = {}) {
  const calls = [];
  const state = { suppliers: suppliers.map((s) => ({ ...s })), plans: JSON.parse(JSON.stringify(plans)), versions: JSON.parse(JSON.stringify(versions)), imports: [] };
  const ok = (data, status = 200) => ({ status, data });
  const api = async (method, p, body) => {
    calls.push({ method, p, body });
    const [route, query = ''] = p.split('?');
    const q = new URLSearchParams(query);
    let m;
    if (method === 'GET' && route === 'staff/me') return ok({ cis_user_id: MAKER, email: 'pricing-maker@example.invalid' });
    if (method === 'GET' && route === 'services') return ok({ items: [{ service_type: 'package', source_id: CONTRACT, status: 'active', supplier_id: SUP_C, supplier_code: 'TEST-000019', supplier_name: 'SYNTHETIC Lantern DMC' }] });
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
      if (m[2] === 'price-versions') {
        const items = state.versions[id] || [];
        // Booking's in_force: the dates the published versions price today (the fake: their travel windows)
        const inForce = items.filter((v) => v.status === 'published').map((v) => ({ version_id: v.id, version_no: v.version_no, from: v.travel_from, to: v.travel_to }));
        return ok({ source_id: id, items, ...(noInForce ? {} : { in_force: inForce }) });
      }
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
        const dates = (text.slice(text.indexOf('xl/worksheets/sheet2.xml')).match(/\d{4}-\d{2}-\d{2}/g) || []).sort();
        if (withPrices) (state.versions[key] = state.versions[key] || []).push({ id: V_NEW, version_no: 7, status: 'draft', travel_from: dates[0], travel_to: dates[dates.length - 1], created_by: { id: MAKER, name: 'Maker' } });
      }
      return ok({ dry_run: q.get('dry_run') === 'true', tours: [], price_drafts: withPrices && q.get('dry_run') === 'false' ? [{ tour_key: key, version_id: V_NEW, rows: 2, unchanged: false }] : [] });
    }
    if (method === 'POST' && (m = /^catalog\/price-versions\/([^/]+)\/submit$/.exec(route))) {
      for (const list of Object.values(state.versions)) for (const v of list) if (v.id === m[1]) { v.status = 'pending'; v.diff_sha256 = SHA; }
      return ok({ id: m[1], status: 'pending' });
    }
    const find = (vid) => Object.values(state.versions).flat().find((v) => v.id === vid);
    if (method === 'GET' && (m = /^catalog\/price-versions\/([^/]+)$/.exec(route))) return find(m[1]) ? ok(find(m[1])) : ok({ detail: 'price_version_not_found' }, 404);
    if (method === 'POST' && (m = /^catalog\/price-versions\/([^/]+)\/approve$/.exec(route))) {
      const v = find(m[1]);
      if (approveStatus !== 200) return ok({ detail: { error: 'e2e_synthetic_only' } }, approveStatus);
      if (!v || v.status !== 'pending') return ok({ detail: 'not_pending' }, 409);
      if (body.diff_sha256 !== v.diff_sha256) return ok({ detail: 'diff_changed' }, 409);
      v.status = 'published';
      return ok({ id: v.id, status: 'published' });
    }
    return ok({ detail: 'not_in_fake' }, 418);
  };
  return { api, calls, state };
}

const contractPlan = { source_id: CONTRACT, plan_id: 'plan-c', duration_days: 5, sellable: true, supplier: null };
const run = (opts, fake, log = [], extra = {}) => new Fixture({ mode: opts.mode, contractTour: CONTRACT, contractDmc: 'TEST-000019', handTour: opts.handTour || null,
  dryRun: !!opts.dryRun, fromDays: opts.fromDays || 15, toDays: opts.toDays || 60 },
  { api: fake.api, booking: B, now: NOW, log: (l) => log.push(l), handoffFile: process.env.UAT_B2B_HANDOFF_FILE, ...extra });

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
    suppliers: [supplier(SUP_A, 'SUP-000903', 'SYNTHETIC Ember DMC', 'active'), supplier(SUP_C, 'TEST-000019', 'SYNTHETIC Lantern DMC', 'active')],
    plans: { [CONTRACT]: contractPlan, [T_FIT]: planRow(T_FIT) },
  });
  const log = [];
  const r = await run({ mode: 'apply' }, fake, log).apply();
  assert.equal(r.code, EXIT.done);
  const writes = fake.calls.filter((c) => c.method !== 'GET').map((c) => c.p);
  assert.deepEqual(writes, ['catalog/price-import?dry_run=true', 'catalog/price-import?dry_run=false', `catalog/price-versions/${V_NEW}/submit`]);
  assert.ok(!fake.calls.some((c) => /approve|reject|sellable|commercial|workbench|activate/.test(c.p)));
  const sent = fake.state.imports[1].bytes.toString('latin1');
  assert.ok(sent.includes(T_FIT) && sent.includes('SUP-000903') && sent.includes('1200.00') && !sent.includes('TEST-000019'));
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

// ── --price-window: the late run's prices (AA-1361) ─────────────────────────────────────────────────────────────────

test('parseArgs --price-window: the hand-off\'s tour, 15..60 days by default, --dry-run, bounds', () => {
  const a = F.parseArgs(['--price-window'], {}, { hand_tour: T_FIT });
  assert.deepEqual([a.mode, a.handTour, a.fromDays, a.toDays, a.dryRun], ['price-window', T_FIT, 15, 60, false]);
  assert.equal(F.parseArgs(['--price-window', '--dry-run'], { UAT_B2B_HAND_TOUR: T_DEP }).handTour, T_DEP);
  assert.equal(F.parseArgs(['--price-window', '--dry-run', '--hand-tour', T_COMP], {}, { hand_tour: T_FIT }).handTour, T_COMP);
  const b = F.parseArgs(['--price-window', '--from-days', '10', '--to-days', '10'], {}, { hand_tour: T_FIT });
  assert.deepEqual([b.fromDays, b.toDays], [10, 10]);
  assert.throws(() => F.parseArgs(['--price-window'], {}), /needs the hand-priced tour/);
  assert.throws(() => F.parseArgs(['--price-window', '--from-days', '0'], {}, { hand_tour: T_FIT }), /1 <= --from-days/);
  assert.throws(() => F.parseArgs(['--price-window', '--from-days', '61'], {}, { hand_tour: T_FIT }), /--from-days <= --to-days/);
  assert.throws(() => F.parseArgs(['--price-window', '--to-days', '331'], {}, { hand_tour: T_FIT }), /330/);
  assert.throws(() => F.parseArgs(['--price-window', '--from-days', '1.5'], {}, { hand_tour: T_FIT }), /whole number/);
  assert.throws(() => F.parseArgs(['--price-window', '--to-days', '-3'], {}, { hand_tour: T_FIT }), /whole number/);
  assert.throws(() => F.parseArgs(['--apply', '--dry-run'], {}), /--price-window or --cancel-tiers only/);
  assert.throws(() => F.parseArgs(['--plan', '--from-days', '15'], {}), /--price-window only/);
  assert.throws(() => F.parseArgs(['--price-window', '--plan'], {}), /one mode/);
});

test('late window: today + 15 .. today + 60 (ICT), across the year end', () => {
  assert.deepEqual(F.lateWindow('2026-12-06'), { from: '2026-12-21', to: '2027-02-04' });
  assert.deepEqual(F.lateWindow('2026-12-20'), { from: '2027-01-04', to: '2027-02-18' });
  assert.deepEqual(F.lateWindow('2027-02-13', { fromDays: 15, toDays: 16 }), { from: '2027-02-28', to: '2027-03-01' }); // not a leap year
  assert.deepEqual(F.lateWindow('2028-02-13', { fromDays: 15, toDays: 16 }), { from: '2028-02-28', to: '2028-02-29' });
  assert.equal(F.todayIct(new Date('2026-12-07T17:30:00Z')), '2026-12-08'); // 00:30 ICT is already the next day
  assert.throws(() => F.lateWindow('2026-12-06', { fromDays: 20, toDays: 10 }), /fromDays <= toDays/);
  assert.throws(() => F.lateWindow('2026-12-06', { fromDays: 0, toDays: 10 }), /1 <= fromDays/);
  // the b2b-e2e late runs it serves: --days-ahead 14..29, the hand tour starting after the contract tour's days
  const w = F.lateWindow('2026-12-08');
  for (const daysAhead of [14, 20, 29]) {
    const p = require('../lib/b2b-e2e.cjs').tripPlan('2026-12-08', daysAhead, 5, 1);
    const handDay = require('../lib/b2b-e2e.cjs').addDays(p.start, p.handDay - 1);
    assert.ok(handDay >= w.from && handDay <= w.to, `${daysAhead}: ${handDay}`);
  }
});

test('uncovered: the dates of the window no span prices, as inclusive spans', () => {
  const w = { from: '2026-12-21', to: '2027-02-04' };
  const s = (from, to) => ({ from, to });
  assert.deepEqual(F.uncovered(w, []), [w]);
  assert.deepEqual(F.uncovered(w, [s('2026-12-21', '2027-02-04')]), []);
  assert.deepEqual(F.uncovered(w, [s('2026-01-01', '2027-12-31')]), []);
  // the S307 case: the --apply version starts today + 30
  assert.deepEqual(F.uncovered(w, [s('2027-01-05', '2027-06-04')]), [s('2026-12-21', '2027-01-04')]);
  // a gap in the middle and at the end, spans unsorted and overlapping, a span touching the next day
  assert.deepEqual(F.uncovered(w, [s('2027-01-10', '2027-01-20'), s('2026-12-01', '2026-12-31'), s('2027-01-01', '2027-01-05'), s('2027-01-18', '2027-01-31')]),
    [s('2027-01-06', '2027-01-09'), s('2027-02-01', '2027-02-04')]);
  // one-day gaps, spans outside the window, a single-day window
  assert.deepEqual(F.uncovered(w, [s('2026-12-22', '2027-02-03')]), [s('2026-12-21', '2026-12-21'), s('2027-02-04', '2027-02-04')]);
  assert.deepEqual(F.uncovered(w, [s('2026-11-01', '2026-12-20'), s('2027-02-05', '2027-03-01')]), [w]);
  assert.deepEqual(F.uncovered({ from: '2027-01-01', to: '2027-01-01' }, [s('2027-01-01', '2027-01-01')]), []);
  // a bad span never counts as priced; a timestamp keeps its date
  assert.deepEqual(F.uncovered(w, [s(null, '2027-02-04'), s('2027-02-04', '2026-12-21'), s('soon', 'later'), {}, null]), [w]);
  assert.deepEqual(F.uncovered(w, [s('2026-12-21T00:00:00', '2027-02-04T00:00:00')]), []);
});

test('priced spans: Booking\'s in_force first, else the published versions selling today', () => {
  const today = '2026-12-06';
  const v = (status, from, to, extra = {}) => ({ id: 'v', version_no: 1, status, travel_from: from, travel_to: to, ...extra });
  assert.deepEqual(F.pricedSpans({ in_force: [{ version_id: 'a', from: '2027-01-05', to: '2027-02-01' }], items: [v('published', '2026-01-01', '2027-12-31')] }, today),
    [{ from: '2027-01-05', to: '2027-02-01' }]); // in_force wins (the overlap rule and sale windows already applied)
  assert.deepEqual(F.pricedSpans({ items: [v('published', '2027-01-05', '2027-06-04'), v('pending', '2026-12-21', '2027-02-04'),
    v('draft', '2026-12-21', '2027-02-04'), v('superseded', '2026-12-01', '2026-12-31'), v('published', '2026-12-21', '2026-12-31', { sale_to: '2026-12-05' }),
    v('published', '2026-12-21', '2026-12-31', { sale_from: '2026-12-07' }), v('published', '2027-02-01', '2027-02-10', { sale_from: '2026-12-06', sale_to: '2026-12-06' })] }, today),
  [{ from: '2027-01-05', to: '2027-06-04' }, { from: '2027-02-01', to: '2027-02-10' }]);
  assert.deepEqual(F.pricedSpans(null, today), []);
});

test('late plan: covered, blocked by another person, approve the maker\'s waiting version, or import', () => {
  const today = '2026-12-06';
  const window = F.lateWindow(today);
  const ctx = { today, makerId: MAKER, window };
  const v = (no, status, from, to, by = MAKER) => ({ id: `v${no}`, version_no: no, status, travel_from: from, travel_to: to, created_by: { id: by, name: 'Someone' } });
  const inForce = (...spans) => spans.map(([from, to]) => ({ from, to }));
  assert.equal(F.latePlan({ items: [], in_force: inForce(['2026-12-01', '2027-03-01']) }, ctx).state, 'covered');
  const apply = { items: [v(1, 'published', '2027-01-05', '2027-06-04', OTHER)], in_force: inForce(['2027-01-05', '2027-06-04']) };
  const imp = F.latePlan(apply, ctx);
  assert.equal(imp.state, 'import');
  assert.deepEqual(imp.gaps, [{ from: '2026-12-21', to: '2027-01-04' }]);
  assert.equal(F.latePlan({ ...apply, items: [...apply.items, v(2, 'pending', '2026-12-20', '2027-02-03')] }, ctx).state, 'approve');
  assert.equal(F.latePlan({ ...apply, items: [...apply.items, v(2, 'pending', '2027-01-20', '2027-01-25', OTHER)] }, ctx).state, 'blocked');
  // another person's pending version outside the window, or the maker's draft, changes nothing
  assert.equal(F.latePlan({ ...apply, items: [...apply.items, v(2, 'pending', '2027-03-01', '2027-03-31', OTHER), v(3, 'draft', '2026-12-21', '2027-02-04')] }, ctx).state, 'import');
  // a covered window never looks at waiting versions
  assert.equal(F.latePlan({ items: [v(2, 'pending', '2026-12-21', '2027-02-04', OTHER)], in_force: inForce(['2026-12-21', '2027-02-04']) }, ctx).state, 'covered');
});

test('late tour check and the approve body', () => {
  const today = '2026-12-06';
  const dmc = { id: SUP_A, code: 'SUP-000903', company_name: 'SYNTHETIC Ember DMC', status: 'active' };
  const good = F.lateTourCheck(planRow(T_FIT, { sellable: true, supplier: dmc }), { components: { items: [] }, departures: { items: [] }, today });
  assert.deepEqual([good.ok, good.dmc.code], [true, 'SUP-000903']);
  const bad = F.lateTourCheck(planRow(T_FIT, { supplier: { ...dmc, company_name: 'Ember Valley Tours' } }),
    { components: { items: [{ label: 'x' }] }, departures: { items: [{ status: 'scheduled', start_date: '2027-01-10' }] }, today });
  assert.equal(bad.ok, false);
  assert.equal(bad.problems.length, 4);
  assert.match(F.lateTourCheck(planRow(T_FIT, { sellable: true }), { today }).problems.join(), /no operating DMC/);
  assert.match(F.lateTourCheck(planRow(T_FIT, { sellable: true, supplier: { ...dmc, status: 'inactive' } }), { today }).problems.join(), /inactive/);
  assert.deepEqual(F.approveBody({ diff_sha256: SHA.toUpperCase() }), { diff_sha256: SHA });
  assert.throws(() => F.approveBody({ diff_sha256: null }), /SHA-256/);
  assert.throws(() => F.approveBody({ diff_sha256: 'abc' }), /SHA-256/);
});

test('writes per identity and mode: the checker only approves, only in --price-window; the maker never approves', () => {
  const pw = { mode: 'price-window' };
  assert.equal(F.assertWrite('POST', `catalog/price-versions/${V_NEW}/approve`, { who: 'checker', ...pw }), 'version-approve');
  assert.equal(F.assertWrite('POST', 'catalog/price-import?dry_run=false', { who: 'maker', ...pw }), 'price-import');
  assert.equal(F.assertWrite('POST', `catalog/price-versions/${V_NEW}/submit`, { who: 'maker', ...pw }), 'version-submit');
  assert.equal(F.assertWrite('GET', 'catalog/trip-plans', { who: 'checker', mode: 'plan' }), 'read');
  for (const [m, p, who, mode] of [
    ['POST', `catalog/price-versions/${V_NEW}/approve`, 'maker', 'price-window'],
    ['POST', `catalog/price-versions/${V_NEW}/approve`, 'checker', 'apply'],
    ['POST', `catalog/price-versions/${V_NEW}/approve`, 'checker', 'plan'],
    ['POST', `catalog/price-versions/${V_NEW}/reject`, 'checker', 'price-window'],
    ['POST', `catalog/price-versions/${V_NEW}/withdraw`, 'checker', 'price-window'],
    ['POST', `catalog/price-versions/${V_NEW}/submit`, 'checker', 'price-window'],
    ['POST', 'catalog/price-import?dry_run=false', 'checker', 'price-window'],
    ['POST', 'suppliers', 'maker', 'price-window'],
    ['POST', 'catalog/price-import?dry_run=true', 'maker', 'plan'],
    ['POST', 'catalog/price-workbench/actions', 'maker', 'price-window'],
  ]) assert.throws(() => F.assertWrite(m, p, { who, mode }), /refused/, `${who} ${mode} ${m} ${p}`);
});

const handPlan = () => planRow(T_FIT, { duration_days: 1, sellable: true, supplier: { id: SUP_A, code: 'SUP-000903', company_name: 'SYNTHETIC Ember DMC', status: 'active' } });
const applyVersion = { id: 'v1', version_no: 1, status: 'published', travel_from: '2027-01-05', travel_to: '2027-06-04', created_by: { id: MAKER } };
const lateFake = (extra = {}) => {
  const fake = fakeBooking({ suppliers: [supplier(SUP_A, 'SUP-000903', 'SYNTHETIC Ember DMC', 'active')], plans: { [CONTRACT]: contractPlan, [T_FIT]: handPlan() },
    versions: { [T_FIT]: [{ ...applyVersion }] }, ...extra });
  const checkerCalls = [];
  const checker = async () => async (method, p, body) => { checkerCalls.push({ method, p, body }); return fake.api(method, p, body); };
  return { fake, checker, checkerCalls };
};

test('--price-window --dry-run reads only, never signs the checker in, and names the gap and the plan', async () => {
  const { fake, checker, checkerCalls } = lateFake();
  let signedIn = 0;
  const log = [];
  const r = await run({ mode: 'price-window', handTour: T_FIT, dryRun: true }, fake, log, { checker: async () => { signedIn++; return checker(); } }).priceWindow();
  assert.equal(r.code, EXIT.done);
  assert.ok(fake.calls.every((c) => c.method === 'GET'));
  assert.equal(signedIn, 0);
  assert.equal(checkerCalls.length, 0);
  assert.deepEqual(r.report.writes, []);
  assert.equal(r.report.dry_run, true);
  assert.equal(r.report.state_before, 'import');
  assert.deepEqual(r.report.gaps_before, [{ from: '2026-12-21', to: '2027-01-04' }]);
  assert.match(log.join('\n'), /late price window 2026-12-21\.\.2027-02-04: not priced 2026-12-21\.\.2027-01-04/);
  assert.match(log.join('\n'), /dry run, would: the maker imports a draft .*2026-12-21\.\.2027-02-04.*checker approves it/);
});

test('--price-window: maker imports (dry run first) and submits, the checker approves, read back covered; again: nothing written', async () => {
  const { fake, checker, checkerCalls } = lateFake();
  const log = [];
  const r = await run({ mode: 'price-window', handTour: T_FIT }, fake, log, { checker }).priceWindow();
  assert.equal(r.code, EXIT.done);
  assert.deepEqual(fake.calls.filter((c) => c.method !== 'GET').map((c) => c.p),
    ['catalog/price-import?dry_run=true', 'catalog/price-import?dry_run=false', `catalog/price-versions/${V_NEW}/submit`, `catalog/price-versions/${V_NEW}/approve`]);
  assert.deepEqual(checkerCalls.map((c) => `${c.method} ${c.p}`), [`POST catalog/price-versions/${V_NEW}/approve`]);
  assert.deepEqual(checkerCalls[0].body, { diff_sha256: SHA });
  assert.equal(fake.calls.find((c) => c.p.endsWith('/submit')).body.reason, F.DEFAULTS.lateReason);
  const sent = fake.state.imports[1].bytes.toString('latin1');
  assert.ok(sent.includes('2026-12-21') && sent.includes('2027-02-04') && sent.includes('SUP-000903') && sent.includes('1500.00'));
  assert.deepEqual(r.report.writes.map((w) => `${w.who} ${w.rule}`), ['maker price-import', 'maker price-import', 'maker version-submit', 'checker version-approve']);
  assert.equal(r.report.state_after, 'covered');
  assert.equal(fake.state.versions[T_FIT].find((v) => v.id === V_NEW).status, 'published');
  assert.equal(fake.state.versions[T_FIT].find((v) => v.id === 'v1').status, 'published'); // the --apply version keeps its later dates
  assert.match(log.join('\n'), /read back: every date of 2026-12-21\.\.2027-02-04 is priced/);
  const n = fake.calls.length;
  const again = await run({ mode: 'price-window', handTour: T_FIT }, fake, [], { checker }).priceWindow();
  assert.equal(again.code, EXIT.done);
  assert.equal(again.report.state_before, 'covered');
  assert.ok(fake.calls.slice(n).every((c) => c.method === 'GET'));
  assert.equal(checkerCalls.length, 1);
});

test('--price-window works without in_force (published windows), approves the maker\'s waiting version instead of importing', async () => {
  const waiting = { id: V_NEW, version_no: 2, status: 'pending', travel_from: '2026-12-20', travel_to: '2027-02-03', created_by: { id: MAKER }, diff_sha256: SHA };
  const { fake, checker } = lateFake({ noInForce: true, versions: { [T_FIT]: [{ ...applyVersion }, waiting] } });
  const r = await run({ mode: 'price-window', handTour: T_FIT }, fake, [], { checker }).priceWindow();
  assert.equal(r.code, EXIT.done);
  assert.equal(r.report.state_before, 'approve');
  assert.deepEqual(fake.calls.filter((c) => c.method !== 'GET').map((c) => c.p), [`catalog/price-versions/${V_NEW}/approve`]);
  assert.equal(fake.state.imports.length, 0);
});

test('--price-window stops: another person\'s waiting version, a tour not ready, a refused approval, a gap left', async () => {
  const other = { id: 'v9', version_no: 9, status: 'pending', travel_from: '2026-12-25', travel_to: '2027-01-02', created_by: { id: OTHER } };
  const blocked = lateFake({ versions: { [T_FIT]: [{ ...applyVersion }, other] } });
  await assert.rejects(run({ mode: 'price-window', handTour: T_FIT }, blocked.fake, [], { checker: blocked.checker }).priceWindow(),
    (e) => e instanceof Stop && e.code === EXIT.refused && /version 9 of another person/.test(e.message));
  assert.ok(blocked.fake.calls.every((c) => c.method === 'GET'));

  const notSellable = lateFake({ plans: { [T_FIT]: { ...handPlan(), sellable: false } } });
  await assert.rejects(run({ mode: 'price-window', handTour: T_FIT }, notSellable.fake, [], { checker: notSellable.checker }).priceWindow(),
    (e) => e instanceof Stop && /not sellable/.test(e.message));
  assert.ok(notSellable.fake.calls.every((c) => c.method === 'GET'));

  const refused = lateFake({ approveStatus: 403 });
  await assert.rejects(run({ mode: 'price-window', handTour: T_FIT }, refused.fake, [], { checker: refused.checker }).priceWindow(),
    (e) => e instanceof Stop && /approval of version 7 answered 403 e2e_synthetic_only/.test(e.message));

  // the import writes a narrower window than asked (a fake bug): the read back names the gap left
  const narrow = lateFake();
  const api = narrow.fake.api;
  const shrink = async (method, p, body) => {
    const res = await api(method, p, body);
    if (method === 'POST' && p === 'catalog/price-import?dry_run=false') narrow.fake.state.versions[T_FIT].find((v) => v.id === V_NEW).travel_from = '2026-12-23';
    return res;
  };
  await assert.rejects(run({ mode: 'price-window', handTour: T_FIT }, { ...narrow.fake, api: shrink }, [], { checker: narrow.checker }).priceWindow(),
    (e) => e instanceof Stop && e.code === EXIT.error && /still not priced 2026-12-21\.\.2026-12-22/.test(e.message));
});

test('b2b-e2e: a refused hand quote names the fixture step; other errors stay as they are', () => {
  const E = require('../lib/b2b-e2e.cjs');
  const msg = 'POST /bff/proposals/<id>/blocks/<id>/aa-options answered 422 aa_quote_refused';
  assert.match(E.quoteRefusedHint(msg, 'hand', '2027-01-01'), /no published price on 2027-01-01\? run node tools\/uat\/b2b-fixture\.cjs --price-window --dry-run/);
  assert.equal(E.quoteRefusedHint(msg, 'contract', '2027-01-01'), msg);
  assert.equal(E.quoteRefusedHint('answered 500', 'hand', '2027-01-01'), 'answered 500');
});
