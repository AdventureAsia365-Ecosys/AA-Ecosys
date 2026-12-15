// node --test tools/uat/tests/launch-args.test.cjs   (AA-1425, S313 lesson 334: every Chromium starts with --disable-gpu)
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { launch, launchOptions } = require('../lib/launch.cjs');

const UAT = path.join(__dirname, '..');
const SKIP = new Set(['node_modules', 'work', 'venv', 'venv-vi', 'models', 'out']);

function scripts(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) return SKIP.has(e.name) ? [] : scripts(p);
    return /\.(cjs|mjs|js)$/.test(e.name) ? [p] : [];
  });
}

test('launchOptions adds the flag once and keeps the caller options; UAT_GPU=1 keeps the GPU', async () => {
  assert.deepEqual(launchOptions({ headless: true }, {}), { headless: true, args: ['--disable-gpu'] });
  assert.deepEqual(launchOptions({ args: ['--disable-gpu', '--lang=vi'] }, {}).args, ['--disable-gpu', '--lang=vi']);
  assert.deepEqual(launchOptions({ args: ['--lang=vi'] }, { UAT_GPU: '1' }).args, ['--lang=vi']);
  const seen = [];
  await launch({ launch: async (o) => { seen.push(o); } });
  assert.ok(seen[0].args.includes('--disable-gpu'));
});

test('no script starts Chromium except through lib/launch.cjs', () => {
  // also launchPersistentContext, and a browser type taken under another name (pw.chromium.launch)
  const direct = /\b(?:chromium|browserType)\s*\.\s*launch(?:PersistentContext|Server)?\s*\(/;
  const files = scripts(UAT).filter((p) => !p.endsWith(path.join('lib', 'launch.cjs')) && p !== __filename);
  assert.ok(files.length > 30, `${files.length} scripts read`);
  const bad = files.filter((p) => direct.test(fs.readFileSync(p, 'utf8'))).map((p) => path.relative(UAT, p));
  assert.deepEqual(bad, [], 'use: const { launch } = require("./lib/launch.cjs"); await launch(chromium, {...})');
});
