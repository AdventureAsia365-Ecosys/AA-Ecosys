// AA-1405 live evidence (read-only: GETs and page views). Writes JSON + PNG to the evidence dir.
// No secrets, no names or e-mails written (staff/me reduced to role + read_only).
'use strict';
const fs = require('fs');
const { chromium } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/@playwright/test');
const W = '/home/nghiep/projects/AA-Ecosys/tools/uat/work/dryrun';
const OUT = '/home/nghiep/projects/AA-Ecosys/docs/audits/2026-12-12-S312-session/aa-1405';
const ORIGIN = 'https://booking.lumiguides.it.com';
const B = `${ORIGIN}/api/booking`;
const KEYS = ['rule_decisions_window_days', 'cancellation_aa_loss_window_days', 'b2b_auto_accept_full_confirm'];
const VIEWS = { desktop: { width: 1440, height: 900 }, mobile: { width: 390, height: 844 } };
const ver = (v) => v && { version_no: v.version_no, value: v.value, status: v.status, effective_from: v.effective_from };
const result = { as_of: new Date().toISOString(), owner: {}, staff: {}, ui: [] };

async function ctxFor(browser, who, lang, view) {
  const ctx = await browser.newContext({ storageState: `${W}/.state-${who}.json`, viewport: VIEWS[view], locale: 'en-US',
    ...(view === 'mobile' ? { isMobile: true, hasTouch: true, deviceScaleFactor: 1 } : {}) });
  await ctx.addCookies([{ name: 'bk_lang', value: lang, domain: 'booking.lumiguides.it.com', path: '/' }]);
  return ctx;
}

async function shot(page, name) {
  await page.screenshot({ path: `${OUT}/${name}.png`, fullPage: false });
}

async function settle(page) {
  await page.waitForLoadState('networkidle', { timeout: 20_000 }).catch(() => {});
  await page.waitForTimeout(1500);
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  try {
    // ---------- API, owner ----------
    {
      const ctx = await ctxFor(browser, 'booking-owner', 'en', 'desktop');
      const r = ctx.request;
      const me = await (await r.get(`${B}/staff/me`)).json();
      result.owner.me = { role: me.role, read_only: me.read_only, has_audit_read: (me.permissions || []).includes('audit.read') };
      const s = await r.get(`${B}/my-work/summary`);
      const sj = await s.json();
      result.owner.summary_status = s.status();
      result.owner.summary_total = Object.fromEntries(Object.entries(sj).filter(([k]) => k !== 'tiles'));
      result.owner.tiles_watch = sj.tiles.filter((t) => t.band === 'watch').map((t) => ({ key: t.key, count: t.count, counts_toward_total: t.counts_toward_total, late: t.late }));
      const tile = sj.tiles.find((t) => t.key === 'rule_decisions');
      result.owner.tile = tile;
      const q = new URLSearchParams({ ...tile.filter, limit: '200' });
      let items = []; let before = null; let byRule = null; let pages = 0;
      do {
        const qq = new URLSearchParams(q); if (before) qq.set('before', before);
        const a = await r.get(`${B}/audit-logs?${qq}`);
        const aj = await a.json();
        result.owner.audit_status = a.status();
        items = items.concat(aj.items || []); before = aj.next_before; byRule = byRule || aj.by_rule; pages++;
      } while (before && pages < 20);
      result.owner.audit_query = `/audit-logs?${q}`;
      result.owner.audit_rows = items.length;
      result.owner.audit_by_rule = byRule;
      result.owner.audit_rows_shape = items.map((i) => ({ action: i.action, actor_ref: i.actor_ref || i.actor, auto_rule: i.after && i.after.auto_rule }));
      const all = await (await r.get(`${B}/audit-logs?auto_decided=true&limit=200`)).json();
      result.owner.audit_auto_decided_all_time_rows = (all.items || []).length;
      result.owner.count_equals_list = tile.count === items.length;
      const p = await (await r.get(`${B}/pricing/policy`)).json();
      result.owner.policy = p.items.filter((i) => KEYS.includes(i.key)).map((i) => ({ key: i.key, label: i.label, section: i.section,
        approver: i.approver, in_use: i.in_use, minimum: i.minimum, maximum: i.maximum, current: ver(i.current), open: ver(i.open) }));
      await ctx.close();
    }
    // ---------- API, non-owner staff (sales) ----------
    {
      const ctx = await ctxFor(browser, 'booking-staff', 'en', 'desktop');
      const r = ctx.request;
      const me = await (await r.get(`${B}/staff/me`)).json();
      result.staff.me = { role: me.role, read_only: me.read_only, has_audit_read: (me.permissions || []).includes('audit.read') };
      const sj = await (await r.get(`${B}/my-work/summary`)).json();
      result.staff.tile_keys = sj.tiles.map((t) => t.key);
      result.staff.has_rule_decisions_tile = sj.tiles.some((t) => t.key === 'rule_decisions');
      const a = await r.get(`${B}/audit-logs?auto_decided=true&limit=5`);
      result.staff.audit_status = a.status();
      await ctx.close();
    }
    const from = result.owner.tile.filter.from;
    const auditPath = `/audit-log?auto_decided=true&from=${from}&ops_days=true`;
    // ---------- UI ----------
    for (const lang of ['en', 'vi']) {
      for (const view of ['desktop', 'mobile']) {
        const ctx = await ctxFor(browser, 'booking-owner', lang, view);
        const page = await ctx.newPage();
        const errors = [];
        page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
        // Today
        await page.goto(`${ORIGIN}/today`, { waitUntil: 'domcontentloaded' }); await settle(page);
        const todayText = await page.locator('body').innerText();
        result.ui.push({ who: 'owner', lang, view, page: '/today', url: page.url(), html_lang: await page.locator('html').getAttribute('lang'),
          decided_by_rules_visible: /Decided by rules|Quy tắc tự quyết|tự quyết/i.test(todayText) });
        await shot(page, `owner-today-${lang}-${view}`);
        // Audit list the tile opens
        await page.goto(`${ORIGIN}${auditPath}`, { waitUntil: 'domcontentloaded' }); await settle(page);
        result.ui.push({ who: 'owner', lang, view, page: auditPath, url: page.url() });
        await shot(page, `owner-audit-decided-${lang}-${view}`);
        // Pricing > Policy: the two windows
        await page.goto(`${ORIGIN}/pricing/policy`, { waitUntil: 'domcontentloaded' }); await settle(page);
        const polText = await page.locator('body').innerText();
        const found = {};
        for (const [k, re] of [['rule_decisions_window_days', /Decided by rules: days shown on Today|rule_decisions_window_days/],
          ['cancellation_aa_loss_window_days', /Cancellations where AA pays supplier fees: days shown on Today|cancellation_aa_loss_window_days/]]) {
          found[k] = re.test(polText);
        }
        result.ui.push({ who: 'owner', lang, view, page: '/pricing/policy', url: page.url(), labels_found_en_text: found });
        // Scroll to the first window setting (EN label, the key, or the security section) for the screenshot.
        const target = page.getByText(/Decided by rules: days shown on Today|rule_decisions_window_days/).first();
        if (await target.count()) await target.scrollIntoViewIfNeeded().catch(() => {});
        await page.waitForTimeout(500);
        await shot(page, `owner-policy-windows-${lang}-${view}`);
        result.ui.push({ who: 'owner', lang, view, console_errors: errors.slice(0, 10) });
        await ctx.close();
      }
    }
    // Non-owner staff: Today (EN desktop + mobile) and the audit page.
    for (const view of ['desktop', 'mobile']) {
      const ctx = await ctxFor(browser, 'booking-staff', 'en', view);
      const page = await ctx.newPage();
      await page.goto(`${ORIGIN}/today`, { waitUntil: 'domcontentloaded' }); await settle(page);
      const t = await page.locator('body').innerText();
      result.ui.push({ who: 'staff(sales)', lang: 'en', view, page: '/today', url: page.url(), decided_by_rules_visible: /Decided by rules/i.test(t) });
      await shot(page, `staff-today-en-${view}`);
      if (view === 'desktop') {
        await page.goto(`${ORIGIN}${auditPath}`, { waitUntil: 'domcontentloaded' }); await settle(page);
        result.ui.push({ who: 'staff(sales)', lang: 'en', view, page: auditPath, url: page.url() });
        await shot(page, `staff-audit-decided-en-${view}`);
      }
      await ctx.close();
    }
  } finally {
    await browser.close();
    fs.writeFileSync(`${OUT}/live-evidence.json`, JSON.stringify(result, null, 2));
  }
  console.log(JSON.stringify(result, null, 1));
})().catch((e) => { console.error(String(e.message || e).split('\n')[0]); process.exit(1); });
