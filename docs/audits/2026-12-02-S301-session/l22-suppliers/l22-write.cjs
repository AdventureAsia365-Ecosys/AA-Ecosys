// S301 sheet row #17: create the pending Booking suppliers of plan.json and link the tours in CIS Supplier links.
// The E2E sessions are read-only (403 e2e_read_only on these writes), so the writes run on a REAL staff session of the
// tech lead, signed in once in a visible browser. Nothing secret is printed; the session files stay in this folder
// (chmod 600, .tmp-session is gitignored) and should be deleted after the run.
//
//   node l22-write.cjs signin booking        visible Chromium: sign in to the Booking admin (needs supply.write)
//   node l22-write.cjs signin cis            visible Chromium: sign in to the CIS admin (needs content.publish)
//   node l22-write.cjs create                DRY RUN: what would be created / skipped (writes nothing)
//   node l22-write.cjs create --apply        POST /booking/suppliers for each planned supplier not there yet
//   node l22-write.cjs link                  CIS apply-suggestions DRY RUN (writes nothing)
//   node l22-write.cjs link --apply          apply in batches of bulk_max until nothing remains (max 20 calls)
//   node l22-write.cjs measure               re-measure with the read-only E2E CIS admin session
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium, request } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/@playwright/test');

const DIR = __dirname;
const CIS = 'https://aa-cis.lumiguides.it.com';
const BOOKING = 'https://booking.lumiguides.it.com';
const STATE = { booking: path.join(DIR, '.state-booking-writer.json'), cis: path.join(DIR, '.state-cis-writer.json') };
const E2E_CIS = '/home/nghiep/projects/AA-Ecosys/tools/uat/work/dryrun/.state-cis-admin.json';
const REASON = 'S301 sheet row 17: link the old sheet tours to the pending supplier named by their provider text';
const apply = process.argv.includes('--apply');
const log = (...a) => console.log(...a);
const save = (f, j) => fs.writeFileSync(path.join(DIR, f), JSON.stringify(j, null, 1));

async function signin(app) {
  const start = app === 'booking' ? `${BOOKING}/` : `${CIS}/admin/overview`;
  const browser = await chromium.launch({ headless: false });
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  await page.goto(start);
  log(`Sign in in the browser window (${app}). Waiting up to 10 minutes...`);
  const deadline = Date.now() + 600_000;
  for (;;) {
    if (Date.now() > deadline) throw new Error('timed out waiting for the sign-in');
    await page.waitForTimeout(3000);
    const probe = app === 'booking' ? `${BOOKING}/api/booking/staff/me` : `${CIS}/api/admin/content-workspace/options`;
    const r = await ctx.request.get(probe, { timeout: 20_000 }).catch(() => null);
    if (r && r.status() === 200 && new URL(page.url()).origin === new URL(start).origin) break;
  }
  await ctx.storageState({ path: STATE[app] });
  fs.chmodSync(STATE[app], 0o600);
  log(`saved ${path.basename(STATE[app])}`);
  await browser.close();
}

async function ctxOf(file) {
  if (!fs.existsSync(file)) throw new Error(`no session ${path.basename(file)}: run "signin" first`);
  return request.newContext({ storageState: file });
}

async function create() {
  const plan = JSON.parse(fs.readFileSync(path.join(DIR, 'plan.json'), 'utf8'));
  const ctx = await ctxOf(STATE.booking);
  const me = await ctx.get(`${BOOKING}/api/booking/staff/me`);
  if (me.status() !== 200) throw new Error(`Booking session not valid (${me.status()})`);
  const out = [];
  for (const s of plan.new_suppliers) {
    const q = await ctx.get(`${BOOKING}/api/booking/suppliers?limit=100&q=${encodeURIComponent(s.company_name)}`);
    if (q.status() !== 200) throw new Error(`list ${q.status()}`);
    const hit = ((await q.json()).items || []).find((x) => x.company_name.trim().toLowerCase() === s.company_name.toLowerCase()
      && (x.country_code || null) === (s.country_code || null));
    if (hit) { out.push({ name: s.company_name, result: 'exists', code: hit.code, status: hit.status }); continue; }
    if (!apply) { out.push({ name: s.company_name, result: 'would_create', country_code: s.country_code }); continue; }
    const body = { company_name: s.company_name, categories: s.categories, internal_notes: s.internal_notes };
    if (s.country_code) body.country_code = s.country_code;
    const r = await ctx.post(`${BOOKING}/api/booking/suppliers`, { data: body, headers: { origin: BOOKING }, timeout: 60_000 });
    const j = await r.json().catch(() => ({}));
    out.push({ name: s.company_name, result: r.status() === 201 ? 'created' : `error ${r.status()}`, code: j.code,
      status: j.status, error: r.status() === 201 ? undefined : JSON.stringify(j).slice(0, 200) });
    log(out[out.length - 1].result, j.code || '', s.company_name);
  }
  const tally = out.reduce((a, x) => ((a[x.result] = (a[x.result] || 0) + 1), a), {});
  save(apply ? 'create-result.json' : 'create-dryrun.json', { apply, tally, items: out });
  log('create', apply ? 'APPLY' : 'DRY RUN', JSON.stringify(tally));
  await ctx.dispose();
}

async function link() {
  const ctx = await ctxOf(STATE.cis);
  const url = `${CIS}/api/admin/content-workspace/supplier-links/apply-suggestions`;
  const call = async (dry) => {
    const r = await ctx.post(url, { data: { dry_run: dry, reason: REASON }, headers: { origin: CIS }, timeout: 300_000 });
    const j = await r.json().catch(() => ({}));
    if (r.status() !== 200) throw new Error(`apply-suggestions ${r.status()} ${JSON.stringify(j).slice(0, 200)}`);
    return j;
  };
  const dry = await call(true);
  save('link-dryrun.json', dry);
  log('DRY RUN matches', dry.matches, 'would_link (one call)', dry.would_link, 'bulk_max', dry.bulk_max,
    'suppliers', (dry.by_supplier || []).length);
  if (!apply) { await ctx.dispose(); return; }
  const runs = [];
  for (let i = 0; i < 20; i++) {
    const j = await call(false);
    runs.push({ linked: j.linked, remaining: j.remaining });
    log('applied', j.linked, 'remaining', j.remaining);
    if (!j.remaining || !j.linked) break;
  }
  save('link-result.json', { runs, total_linked: runs.reduce((a, r) => a + r.linked, 0) });
  await ctx.dispose();
}

async function measure() {
  const ctx = await request.newContext({ storageState: E2E_CIS });
  let off = 0, items = [], meta;
  for (;;) {
    const r = await ctx.get(`${CIS}/api/admin/content-workspace/supplier-links?limit=200&offset=${off}`, { timeout: 120_000 });
    if (r.status() !== 200) throw new Error(`supplier-links ${r.status()}`);
    const j = await r.json();
    if (!meta) meta = { unlinked: j.unlinked, with_suggestion: j.with_suggestion, linked: j.linked };
    items = items.concat(j.items); off += 200; if (off >= j.total) break;
  }
  const left = {};
  for (const t of items) { const k = (t.provider || '').trim() || '(empty provider)'; left[k] = (left[k] || 0) + 1; }
  save('measure-after.json', { meta, left_by_provider: left });
  log('after', JSON.stringify(meta), JSON.stringify(left));
  await ctx.dispose();
}

(async () => {
  const [cmd, arg] = process.argv.slice(2);
  if (cmd === 'signin' && STATE[arg]) return signin(arg);
  if (cmd === 'create') return create();
  if (cmd === 'link') return link();
  if (cmd === 'measure') return measure();
  log('usage: signin booking|cis | create [--apply] | link [--apply] | measure');
  process.exit(2);
})().catch((e) => { console.error('ERR', e.message); process.exit(1); });
