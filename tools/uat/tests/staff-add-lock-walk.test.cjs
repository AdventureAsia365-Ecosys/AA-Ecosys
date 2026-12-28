// Unit tests of the add / lock walk (tools/uat/staff-add-lock-walk.cjs, AA-1110). No browser, no network, no AWS: a fake
// staff directory answers the calls.   node --test tools/uat/tests/staff-add-lock-walk.test.cjs   Every id is invented.
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const W = require('../staff-add-lock-walk.cjs');
const signin = require('../lib/signin.cjs');
const mailbox = require('../lib/mailbox.cjs');

const id = (n) => `${String(n).repeat(8)}-0000-4000-8000-000000000000`;
const person = (n, email, role, over = {}) => ({ id: id(n), email, role, display_name: 'SYNTHETIC person', is_active: true, is_owner: false,
  is_business_owner: false, booking_role: null, crm_roles: [], custom_role: null, ...over });

/** A fake of the CIS staff routes with the real refusals this walk meets. */
function directory(extra = [], { viewer = {}, me = {} } = {}) {
  const staff = [person(1, W.ME, 'admin', me), person(2, W.ADMIN, 'admin'), person(3, 'someone.real@adventure.asia', 'content', { display_name: 'A colleague' }), ...extra];
  const calls = [];
  const api = async (method, p, body) => {
    calls.push({ method, p, body });
    if (method === 'GET') {
      return { status: 200, data: { staff: staff.map((s) => ({ ...s })), viewer: { admin_id: id(1), can_add_lock: true, can_write: false, is_owner: false, delegate_roles: { cis: ['content'] }, ...viewer } } };
    }
    if (p === 'platform/staff') {
      const row = person(9, body.email, body.role, { display_name: body.display_name });
      staff.push(row);
      return { status: 201, data: { staff: { ...row } } };
    }
    const [, , sid, action] = p.split('/');
    const row = staff.find((s) => s.id === sid);
    if (action === 'enable' && row.role === 'admin') return { status: 403, data: { detail: 'You can lock an administrator, but only a platform owner can enable, sync or invite one' } };
    row.is_active = action === 'enable';
    return { status: 200, data: { staff: { ...row } } };
  };
  return { staff, calls, api };
}

async function run(argv, dir) {
  const lines = [];
  const r = await new W.Walk(W.parseArgs(argv), { api: dir.api, log: (l) => lines.push(l) }).runStep();
  return { ...r, lines, writes: dir.calls.filter((c) => c.method !== 'GET') };
}

test('the identity: a CIS administrator session of its own address, its code under the admin-only prefix', () => {
  assert.deepEqual(signin.STAFF[W.IDENTITY], { origin: signin.CIS, email: W.ME, prefix: 'inbound-admin/' });
  assert.equal(signin.CIS_ROLES[W.IDENTITY], 'admin');
  assert.doesNotThrow(() => mailbox.assertAccepted(W.ME, 'inbound-admin/'));
  assert.throws(() => mailbox.assertAccepted(W.ME, 'inbound/'), /lands under/);
});

test('parseArgs: a dry run by default, a synthetic address only', () => {
  assert.deepEqual(W.parseArgs(['people']), { step: 'people', run: false, address: W.DEFAULT_ADDRESS, out: null });
  assert.throws(() => W.parseArgs([]), /usage/);
  assert.throws(() => W.parseArgs(['people', '--force']), /unknown argument/);
  assert.throws(() => W.parseArgs(['admin-lock', '--address', 'synthetic-a@adventure.asia']), /unknown argument/);
  for (const a of ['someone.real@adventure.asia', 'synthetic-a@example.com', 'synthetic-a+b@adventure.asia', 'Synthetic-a@adventure.asia', 'synthetic-@adventure.asia']) {
    assert.throws(() => W.parseArgs(['people', '--address', a]), /--address/, a);
  }
});

test('a dry run writes nothing', async () => {
  for (const step of ['people', 'admin-lock']) {
    const r = await run([step], directory());
    assert.deepEqual([r.code, r.writes], [0, []], step);
    assert.match(r.lines.join('\n'), /dry run, would/);
  }
});

test('people: add without an invitation, lock, unlock, lock; the person stays locked', async () => {
  const dir = directory();
  const r = await run(['people', '--run'], dir);
  assert.equal(r.code, 0);
  assert.deepEqual(r.writes.map((c) => c.p.split('/').pop()), ['staff', 'disable', 'enable', 'disable']);
  assert.deepEqual(r.writes[0].body, { email: W.DEFAULT_ADDRESS, display_name: 'SYNTHETIC add and lock walk', role: 'content', send_invite: false });
  assert.equal(dir.staff.find((s) => s.email === W.DEFAULT_ADDRESS).is_active, false);
  assert.doesNotMatch(JSON.stringify(r.report), /@/);
});

test('people again: the add is reported as skipped, never as passed', async () => {
  const r = await run(['people', '--run'], directory([person(9, W.DEFAULT_ADDRESS, 'content', { is_active: false })]));
  assert.equal(r.code, 0);
  assert.deepEqual(r.report.skipped, ['add']);
  assert.ok(!r.report.checks.some((c) => c.id === 'add'));
  assert.deepEqual(r.writes.map((c) => c.p.split('/').pop()), ['enable', 'disable']);
});

test('people: an address of another kind of account is refused before any write', async () => {
  for (const over of [{ display_name: 'A colleague' }, { role: 'admin' }, { booking_role: 'sales' }, { crm_roles: ['ops'] }]) {
    const r = await run(['people', '--run'], directory([person(9, W.DEFAULT_ADDRESS, 'content', over)]));
    assert.deepEqual([r.code, r.writes], [5, []], JSON.stringify(over));
  }
});

test('people: a failed last lock is a FAIL and says what to do', async () => {
  const dir = directory();
  const real = dir.api;
  let locks = 0;
  dir.api = (m, p, b) => (p.endsWith('/disable') && ++locks === 2 ? { status: 502, data: {} } : real(m, p, b));
  const r = await run(['people', '--run'], dir);
  assert.equal(r.code, 2);
  assert.match(r.lines.join('\n'), /next: .*may still be active/);
});

test('admin-lock: the lock holds, the unlock is refused, the E2E owner is named', async () => {
  const dir = directory();
  const r = await run(['admin-lock', '--run'], dir);
  assert.equal(r.code, 0);
  assert.deepEqual(r.writes.map((c) => c.p), [`platform/staff/${id(2)}/disable`, `platform/staff/${id(2)}/enable`]);
  assert.match(r.lines.join('\n'), /next: Sign in as the E2E owner/);
  assert.equal((await run(['admin-lock', '--run'], dir)).code, 5); // locked already
});

test('a session of another shape is refused before any write', async () => {
  for (const o of [{ viewer: { admin_id: id(3) } }, { viewer: { can_add_lock: false } }, { viewer: { can_write: true } },
    { viewer: { delegate_roles: { cis: [] } } }, { me: { is_business_owner: true } }, { me: { is_owner: true } }]) {
    const r = await run(['people', '--run'], directory([], o));
    assert.deepEqual([r.code, r.writes], [5, []], JSON.stringify(o));
  }
});

test('the write allow-list: the exact add body, pinned ids, two actions, nothing on a dry run', () => {
  const ok = { run: true, step: 'people', address: W.DEFAULT_ADDRESS, pins: new Set([id(9)]), method: 'POST' };
  assert.equal(W.assertWrite({ ...ok, path: 'platform/staff', body: W.addBody(W.DEFAULT_ADDRESS) }), 'add');
  assert.equal(W.assertWrite({ ...ok, path: `platform/staff/${id(9)}/disable` }), 'state');
  for (const bad of [
    { ...ok, run: false, path: `platform/staff/${id(9)}/disable` },
    { ...ok, path: `platform/staff/${id(3)}/disable` },
    { ...ok, path: `platform/staff/${id(9)}/invite` },
    { ...ok, path: `platform/staff/${id(9)}/sign-out` },
    { ...ok, method: 'PATCH', path: `platform/staff/${id(9)}/roles`, body: { role: 'admin' } },
    { ...ok, path: 'platform/staff', body: { ...W.addBody(W.DEFAULT_ADDRESS), send_invite: true } },
    { ...ok, path: 'platform/staff', body: { ...W.addBody(W.DEFAULT_ADDRESS), role: 'admin' } },
    { ...ok, step: 'admin-lock', path: 'platform/staff', body: W.addBody(W.DEFAULT_ADDRESS) },
  ]) assert.throws(() => W.assertWrite(bad), /refused by the walk/, JSON.stringify(bad.path));
});
