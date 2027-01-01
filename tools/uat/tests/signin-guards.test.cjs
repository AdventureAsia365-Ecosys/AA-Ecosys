// node --test tools/uat/tests/signin-guards.test.cjs   (no browser, no network: fake pages and injected reads)
// AA-1425: S313 lessons 154 (VPN exit / WAF geo block), 244 (E2E Dev running), 265 (stale saved session), 473 (run state).
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const net = require('../lib/net-check.cjs');
const crm = require('../lib/crm-signin.cjs');
const signin = require('../lib/signin.cjs');

const gitEnv = () => Object.fromEntries(Object.entries(process.env).filter(([k]) => !k.startsWith('GIT_')));

test('an exit IP outside VN is refused; VN, an unknown country, CI and the override pass', () => {
  const check = (country, env = {}) => { net.resetForTest(); return () => net.assertEgress({ country: () => country, env }); };
  assert.throws(check('RO'), /public IP country is 'RO', not VN.*VPN/);
  assert.doesNotThrow(check('VN'));
  assert.doesNotThrow(check(''));
  assert.doesNotThrow(check('US', { CI: 'true' }));
  assert.doesNotThrow(check('SG', { UAT_ANY_EGRESS: '1' }));
  net.resetForTest();
});

test('the load balancer 403 is a geo block; an app 403 JSON and a 200 are not', () => {
  assert.ok(net.geoBlocked({ status: 403, headers: { Server: 'awselb/2.0', 'content-type': 'text/html' } }));
  assert.ok(!net.geoBlocked({ status: 403, headers: { server: 'uvicorn', 'content-type': 'application/json' } }));
  assert.ok(!net.geoBlocked({ status: 200, headers: { server: 'awselb/2.0' } }));
  const listeners = [];
  const reason = net.watchGeoBlock({ on: (_e, f) => listeners.push(f) });
  const answer = (nav, status) => ({ status: () => status, headers: () => ({ server: 'awselb/2.0' }), url: () => 'https://app.example.invalid/login',
    request: () => ({ isNavigationRequest: () => nav }) });
  listeners[0](answer(false, 403)); // an image or a fetch: not the page
  assert.equal(reason(), null);
  listeners[0](answer(true, 403));
  assert.match(reason(), /network geo block from this machine \(VPN\?\), not an app error/);
});

test('no sign-in as an account E2E Dev also uses while it runs; idle, unreadable and the override pass', () => {
  for (const who of ['A', 'B', 'RO', 'not-listed', undefined]) {
    assert.throws(() => crm.assertE2eIdle(who, { runs: () => [4242], env: {} }), /E2E Dev is running \(run 4242\)/, String(who));
  }
  assert.doesNotThrow(() => crm.assertE2eIdle('A', { runs: () => [], env: {} }));
  assert.doesNotThrow(() => crm.assertE2eIdle('A', { runs: () => [4242], env: { UAT_DURING_E2E: '1' } }));
  const warn = console.warn;
  const said = [];
  console.warn = (m) => said.push(m);
  try { crm.assertE2eIdle('A', { runs: () => null, env: {} }); } finally { console.warn = warn; }
  assert.match(said[0], /cannot read the E2E Dev runs/);
});

test('an account E2E Dev never uses signs in at any time, without asking for the runs (AA-1470)', () => {
  const runs = () => { throw new Error('must not be read'); };
  for (const who of ['SC', 'RA']) assert.doesNotThrow(() => crm.assertE2eIdle(who, { runs, env: {} }), who);
  const free = Object.keys(crm.IDENTITIES).filter((who) => !crm.IDENTITIES[who].e2eDev);
  assert.deepEqual(free.sort(), ['RA', 'SC']);
  assert.equal(crm.IDENTITIES.SC.secret, 'crm/dev/e2e-test-crm/southern-cross-owner');
  assert.equal(crm.IDENTITIES.SC.role, 'owner');
});

test('crm-sc is the harness name of SC, with a state file of its own', () => {
  const src = fs.readFileSync(path.join(__dirname, '../lib/signin.cjs'), 'utf8');
  assert.match(src, /CRM_OWN_STATE = \{ \.\.\.CRM_REHEARSAL, 'crm-sc': 'SC' \}/);
  assert.match(signin.statePath('crm-sc'), /\.state-crm-sc\.json$/);
});

test('a stale saved session is deleted and the sign-in runs once more; other failures are not retried', async () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'uat-signin-'));
  const warn = console.warn;
  console.warn = () => {};
  try {
    const file = path.join(dir, '.state-booking-checker.json');
    const stuck = { waitForURL: async () => { throw new Error('page.waitForURL: Timeout 30000ms exceeded'); } };
    const calls = [];
    const attempt = async (saved) => {
      calls.push(saved);
      if (saved) await signin.toStaffAuth(stuck);
      return 'signed in';
    };
    fs.writeFileSync(file, '{}');
    assert.equal(await signin.withFreshRetry(file, attempt), 'signed in');
    assert.deepEqual(calls, [true, false]);
    assert.ok(!fs.existsSync(file));

    // without a saved file the same timeout is a real failure, and it is not retried
    let n = 0;
    await assert.rejects(signin.withFreshRetry(file, async () => { n += 1; await signin.toStaffAuth(stuck); }), /Timeout 30000ms/);
    assert.equal(n, 1);
    // a failure later in the flow keeps the saved file
    fs.writeFileSync(file, '{}');
    await assert.rejects(signin.withFreshRetry(file, async () => { n += 1; throw new Error('no sign-in code'); }), /no sign-in code/);
    assert.equal(n, 2);
    assert.ok(fs.existsSync(file));
  } finally {
    console.warn = warn;
    fs.rmSync(dir, { recursive: true, force: true });
  }
});

test('the CRM review run state is one file for the main checkout and every worktree', () => {
  const dir = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'uat-state-')));
  const git = (cwd, ...args) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@example.invalid', ...args], { cwd, env: gitEnv(), stdio: 'pipe' });
  try {
    const main = path.join(dir, 'main');
    fs.mkdirSync(path.join(main, 'tools/uat/lib'), { recursive: true });
    fs.copyFileSync(path.join(__dirname, '../lib/crm-state.cjs'), path.join(main, 'tools/uat/lib/crm-state.cjs'));
    git(dir, 'init', '-q', '-b', 'master', 'main');
    git(main, 'add', '-A');
    git(main, 'commit', '-qm', 'start');
    git(main, 'worktree', 'add', '-q', path.join(dir, 'lane'), '-b', 'lane');
    const state = (root) => execFileSync(process.execPath, ['-p', 'require(process.argv[1]).STATE', path.join(root, 'tools/uat/lib/crm-state.cjs')],
      { encoding: 'utf8', env: gitEnv() }).trim();
    const want = path.join(main, 'tools/uat/work/crm/state.json');
    assert.equal(state(main), want);
    assert.equal(state(path.join(dir, 'lane')), want); // not <lane>/tools/uat/work/crm
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
