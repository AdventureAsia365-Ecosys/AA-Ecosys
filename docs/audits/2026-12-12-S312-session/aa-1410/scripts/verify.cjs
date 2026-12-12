'use strict';
// S312 live verification of AA-1410 (CIS #1883, 9417aea8; Dev runs 493ae35d, CIS 538) on Dev. One browser (Chromium,
// --disable-gpu through the S311 preload).
//   cd /home/nghiep/projects/AA-Ecosys/tools/uat && NODE_OPTIONS="--require /home/nghiep/projects/AA-Ecosys/.tmp-session/S311/no-gpu-preload.cjs" \
//     node ../../.tmp-session/S312/aa1410/verify.cjs
// Who: the Dev-only E2E owner e2e-owner@ (admin) on the CIS admin. Phase A without View-as (GETs only), phase B with
// View-as "custom_content_writer" (started/ended through POST/DELETE /api/view-as/roles: the only non-GET allowed; the
// network guard aborts every other write, so the Change dialog can be opened but never submitted). No S1 run starts.
// Evidence: docs/audits/2026-12-12-S312-session/aa-1410/. Never prints or saves an e-mail, code, token or cookie
// value; staff ids are redacted from the JSON.
const path = require('path');
const fs = require('fs');
const UAT = '/home/nghiep/projects/AA-Ecosys/tools/uat';
const { chromium } = require(path.join(UAT, 'node_modules', '@playwright/test'));
const { ensureOwner, CIS } = require('./session.cjs');
const OUT = '/home/nghiep/projects/AA-Ecosys/docs/audits/2026-12-12-S312-session/aa-1410';
const ROLE = 'custom_content_writer';
const REASON = 'S312 live verification of the S1 daily AI limit, read only';
const KEYS = ['cis.content.s1.custom_role_max_tours', 'cis.content.s1.custom_role_daily_usd',
  'cis.content.s1.custom_role_auto_publish', 'cis.content.s1.custom_role_auto_publish_daily_max'];
const SWITCH = 'cis.content.s1.custom_role_auto_publish';

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const STAFF_KEY = /(author|assignee_id|assigned_to|reviewer|reviewed_by|actor|editor|user_id|staff|created_by|updated_by|claimed_by|proposed_by|approved_by|decided_by|by$|_by_)/i;
function scrub(v, key = '') {
  if (Array.isArray(v)) return v.map((x) => scrub(x, key));
  if (v && typeof v === 'object') return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, scrub(x, k)]));
  if (typeof v === 'string') {
    if (STAFF_KEY.test(key) && (UUID.test(v) || /^admin:/.test(v))) return '<staff-id>';
    return v.replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}/g, '<email>').replace(/eyJ[\w-]{10,}\.[\w-]+\.[\w-]*/g, '<jwt>');
  }
  return v;
}
const res = { at: new Date().toISOString(), host: CIS, identity: 'e2e-owner (E2E administrator, Dev only)', blocked: [], allowedNonGet: [],
  owner: {}, writer: {}, ui: {}, console: [] };

async function settle(page, ms = 2000) {
  await page.waitForLoadState('networkidle', { timeout: 25000 }).catch(() => {});
  await page.waitForFunction(() => document.querySelectorAll('[aria-busy="true"]').length === 0, null, { timeout: 15000 }).catch(() => {});
  await page.waitForTimeout(ms);
}
function guard(context, tag) {
  return context.route('**/*', (route) => {
    const r = route.request(); const m = r.method();
    if (['GET', 'HEAD', 'OPTIONS'].includes(m)) return route.continue();
    const u = r.url().split('?')[0];
    if ((/\/api\/view-as\/roles$/.test(u) && (m === 'POST' || m === 'DELETE')) || /sentry\.io|ingest\./.test(u) || /\/api\/auth\/refresh|web-vitals/.test(u)) {
      res.allowedNonGet.push(`${tag} ${m} ${u.replace(CIS, '')}`); return route.continue();
    }
    res.blocked.push(`${tag} ${m} ${u.replace(CIS, '')}`); return route.abort();
  });
}
async function get(page, url) {
  return page.evaluate(async (u) => {
    const r = await fetch(u, { credentials: 'same-origin' });
    const t = await r.text(); let b; try { b = JSON.parse(t); } catch { b = t.slice(0, 300); }
    return { status: r.status, body: b };
  }, url);
}
async function shot(page, name) {
  const file = path.join(OUT, name);
  await page.screenshot({ path: file, type: 'png' });
  return name;
}
async function viewApi(page) { return get(page, '/api/view-as/roles'); }
function findItems(body) {
  const out = {};
  const walk = (v) => {
    if (Array.isArray(v)) return v.forEach(walk);
    if (v && typeof v === 'object') {
      if (typeof v.key === 'string' && KEYS.includes(v.key)) out[v.key] = v;
      Object.values(v).forEach(walk);
    }
  };
  walk(body);
  return out;
}
async function dailyLimit(page) {
  const o = {};
  for (const n of [0, 1, 10, 11]) o[`tours_${n}`] = await get(page, `/api/admin/s1/daily-limit?tours=${n}`);
  return o;
}

(async () => {
  const b = await chromium.launch({ headless: true });
  let main;
  try {
    const s = await ensureOwner(b);
    res.sessionReused = s.reused;
    main = await b.newContext({ storageState: s.state, viewport: { width: 1440, height: 900 }, locale: 'en-US', timezoneId: 'Asia/Ho_Chi_Minh' });
    await guard(main, 'main');
    const page = await main.newPage();
    page.on('console', (m) => { if (m.type() === 'error') res.console.push(scrub(m.text()).slice(0, 200)); });
    await page.goto(`${CIS}/admin/today`, { waitUntil: 'domcontentloaded' });
    await settle(page, 1500);
    let va = await viewApi(page);
    if (va.body && va.body.active) { await page.evaluate(async () => { await fetch('/api/view-as/roles', { method: 'DELETE' }); }); res.endedStaleView = true; await page.reload(); await settle(page, 1500); }

    // ── Phase A: owner, no View-as ──
    const ses = await get(page, '/api/admin/session');
    res.owner.session = { status: ses.status, role: ses.body && ses.body.role };
    const reg = await get(page, '/api/admin/settings/registry?app=cis');
    const items = findItems(reg.body);
    res.owner.registry = { status: reg.status, found: Object.keys(items), items };
    res.owner.history = {};
    for (const k of KEYS) {
      const h = await get(page, `/api/admin/settings/registry/${encodeURIComponent(k)}/history`);
      res.owner.history[k] = { status: h.status, body: h.body };
    }
    res.owner.dailyLimit = await dailyLimit(page);

    // Settings UI: the four keys, EN + VI, desktop + mobile
    for (const lang of ['en', 'vi']) {
      await main.addCookies([{ name: 'cis_lang', value: lang, domain: new URL(CIS).hostname, path: '/' }]);
      for (const vp of [{ n: 'desktop', w: 1440, h: 900 }, { n: 'mobile', w: 390, h: 844 }]) {
        await page.setViewportSize({ width: vp.w, height: vp.h });
        await page.goto(`${CIS}/admin/platform/settings?app=cis&key=cis.content.s1.custom_role`, { waitUntil: 'domcontentloaded' });
        await settle(page, 3000);
        const ui = { count: await page.getByTestId('settings-search-count').innerText().catch(() => null), what: {}, change: {} };
        for (const k of KEYS) {
          ui.what[k] = await page.getByTestId(`settings-what-${k}`).first().innerText().catch(() => null);
          ui.change[k] = await page.getByTestId(`settings-change-${k}`).count();
        }
        ui.overflow = await page.evaluate(() => { const m = document.querySelector('main') || document.documentElement; return { main: m.scrollWidth - m.clientWidth, doc: document.documentElement.scrollWidth - document.documentElement.clientWidth }; });
        ui.shot = await shot(page, `settings-s1-keys-${lang}-${vp.n}.png`);
        res.ui[`settings_${lang}_${vp.n}`] = ui;
      }
      // the switch's Change dialog (guide on top, allowed values); never submitted (the guard aborts any write)
      await page.setViewportSize({ width: 1440, height: 900 });
      await page.goto(`${CIS}/admin/platform/settings?app=cis&key=${SWITCH}`, { waitUntil: 'domcontentloaded' });
      await settle(page, 3000);
      const btn = page.getByTestId(`settings-change-${SWITCH}`).first();
      if (await btn.count()) {
        await btn.click();
        await page.waitForTimeout(2000);
        const dlg = page.getByRole('dialog').first();
        const d = { open: await dlg.isVisible().catch(() => false) };
        d.text = (await dlg.innerText().catch(() => '')).slice(0, 2500);
        d.options = await dlg.locator('option').allInnerTexts().catch(() => []);
        d.shot = await shot(page, `settings-switch-dialog-${lang}-desktop.png`);
        res.ui[`switch_dialog_${lang}`] = d;
        await page.keyboard.press('Escape');
        await page.waitForTimeout(800);
      } else res.ui[`switch_dialog_${lang}`] = { open: false, reason: 'no Change button' };
    }
    await main.addCookies([{ name: 'cis_lang', value: 'en', domain: new URL(CIS).hostname, path: '/' }]);

    // ── Start View-as Content writer (roles page) ──
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto(`${CIS}/admin/platform/roles`, { waitUntil: 'domcontentloaded' });
    await settle(page, 3000);
    const wrap = page.getByTestId(`role-view-as-${ROLE}`);
    if (!(await wrap.count())) throw new Error(`no View as button for ${ROLE}`);
    await wrap.scrollIntoViewIfNeeded();
    await wrap.getByRole('button').click();
    const modal = page.getByTestId('role-view-as-modal');
    await modal.waitFor({ state: 'visible', timeout: 15000 });
    await modal.locator('textarea').first().fill(REASON);
    await modal.getByRole('button', { name: /^Start/ }).click();
    await page.waitForURL((u) => !/\/admin\/platform\/roles/.test(u.pathname), { timeout: 30000 }).catch(() => {});
    await settle(page, 3000);
    va = await viewApi(page);
    res.viewAs = { status: va.status, active: !!(va.body && va.body.active), banner: await page.getByTestId('staff-view-as-banner').innerText().catch(() => null) };
    if (!res.viewAs.active) throw new Error('View-as did not start');

    // ── Phase B: View-as Content writer ──
    const ws = await get(page, '/api/admin/session');
    res.writer.session = { status: ws.status, role: ws.body && ws.body.role, content_publish: ws.body && ws.body.content_publish };
    res.writer.dailyLimit = await dailyLimit(page);
    const wreg = await get(page, '/api/admin/settings/registry?app=cis');
    res.writer.registry = { status: wreg.status, found: Object.keys(findItems(wreg.body)) };
    for (const vp of [{ n: 'desktop', w: 1440, h: 900 }, { n: 'mobile', w: 390, h: 844 }]) {
      await page.setViewportSize({ width: vp.w, height: vp.h });
      await page.goto(`${CIS}/admin/s1-rewrite`, { waitUntil: 'domcontentloaded' });
      await settle(page, 4000);
      const txt = await page.evaluate(() => (document.querySelector('main') || document.body).innerText);
      res.ui[`s1_writer_${vp.n}`] = { url: page.url().replace(CIS, ''), limitLine: (txt.match(/[^\n]*(limit|giới hạn|tours left|resets)[^\n]*/gi) || []).slice(0, 5),
        shot: await shot(page, `s1-page-writer-view-en-${vp.n}.png`) };
    }

    // ── End the view ──
    await page.evaluate(async () => { await fetch('/api/view-as/roles', { method: 'DELETE' }); });
    await page.waitForTimeout(1500);
    va = await viewApi(page);
    res.afterEnd = { active: !!(va.body && va.body.active) };
    const s2 = await get(page, '/api/admin/session');
    res.afterEnd.session = { role: s2.body && s2.body.role };
  } catch (e) {
    res.error = scrub(String((e && e.message) || e)).split('\n')[0].slice(0, 300);
  } finally {
    if (main) {
      try {
        const p = main.pages()[0];
        const st = await p.evaluate(async () => { const r = await fetch('/api/view-as/roles'); return (await r.json().catch(() => ({}))).active; });
        if (st) { await p.evaluate(async () => { await fetch('/api/view-as/roles', { method: 'DELETE' }); }); res.safetyEnd = true; }
      } catch { /* */ }
      await main.close();
    }
    await b.close();
    fs.writeFileSync(path.join(OUT, 'live-verify.json'), JSON.stringify(scrub(res), null, 2));
    console.log(JSON.stringify({ error: res.error || null, blocked: res.blocked, allowed: res.allowedNonGet.length }, null, 0));
  }
})();
