// AA-1405 live evidence, second pass (N = 2 after the AA-1412 proof run at 05:18 UTC 12/12). Derived from evidence.cjs.
// Read-only: GETs and page views only. Chromium with --disable-gpu (also preload .tmp-session/S311/no-gpu-preload.cjs).
// No secrets, no names or e-mails written (staff/me reduced to role + read_only; actors reduced to their system:* ref).
'use strict';
const fs = require('fs');
const { chromium } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/@playwright/test');
const W = '/home/nghiep/projects/AA-Ecosys/tools/uat/work/dryrun';
const OUT = '/home/nghiep/projects/AA-Ecosys/docs/audits/2026-12-12-S312-session/aa-1405';
const ORIGIN = 'https://booking.lumiguides.it.com';
const B = `${ORIGIN}/api/booking`;
const SFX = '-n2';
const VIEWS = { desktop: { width: 1440, height: 900 }, mobile: { width: 390, height: 844 } };
const LABEL_RE = { en: /Decided by rules since/, vi: /Hệ thống tự quyết từ/ };
const result = { as_of: new Date().toISOString(), pass: 'n2', owner: {}, staff: {}, ui: [] };

async function ctxFor(browser, who, lang, view) {
  const ctx = await browser.newContext({ storageState: `${W}/.state-${who}.json`, viewport: VIEWS[view], locale: 'en-US',
    ...(view === 'mobile' ? { isMobile: true, hasTouch: true, deviceScaleFactor: 1 } : {}) });
  await ctx.addCookies([{ name: 'bk_lang', value: lang, domain: 'booking.lumiguides.it.com', path: '/' }]);
  return ctx;
}
const shot = (page, name) => page.screenshot({ path: `${OUT}/${name}${SFX}.png`, fullPage: false });
async function settle(page) {
  await page.waitForLoadState('networkidle', { timeout: 20_000 }).catch(() => {});
  await page.waitForTimeout(1500);
}

(async () => {
  const browser = await chromium.launch({ headless: true, args: ['--disable-gpu'] });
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
      result.owner.summary_meta = Object.fromEntries(Object.entries(sj).filter(([k]) => k !== 'tiles'));
      result.owner.tiles_watch = sj.tiles.filter((t) => t.band === 'watch').map((t) => ({ key: t.key, count: t.count, counts_toward_total: t.counts_toward_total, late: t.late, severity: t.severity }));
      const tile = sj.tiles.find((t) => t.key === 'rule_decisions');
      result.owner.tile = tile;
      const q = new URLSearchParams({ ...tile.filter, limit: '200' });
      let items = []; let before = null; let byRule = null; let pages = 0; let status = null;
      do {
        const qq = new URLSearchParams(q); if (before) qq.set('before', before);
        const a = await r.get(`${B}/audit-logs?${qq}`);
        const aj = await a.json();
        status = a.status();
        items = items.concat(aj.items || []); before = aj.next_before; byRule = byRule || aj.by_rule; pages++;
      } while (before && pages < 20);
      result.owner.audit_status = status;
      result.owner.audit_query = `/audit-logs?${q}`;
      result.owner.audit_rows = items.length;
      result.owner.audit_by_rule = byRule;
      result.owner.audit_rows_shape = items.map((i) => ({
        action: i.action, actor_ref: i.actor_ref || i.actor, entity_type: i.entity_type, entity_id: '<uuid>',
        at: i.at || i.created_at || i.occurred_at, auto_rule: i.after && i.after.auto_rule }));
      result.owner.all_rows_b2b_line_accepted_with_auto_rule =
        items.length > 0 && items.every((i) => i.action === 'b2b_line.accepted' && i.after && i.after.auto_rule);
      result.owner.count_equals_list = tile.count === items.length;
      const all = await (await r.get(`${B}/audit-logs?auto_decided=true&limit=200`)).json();
      result.owner.audit_auto_decided_all_time_rows = (all.items || []).length;
      await ctx.storageState({ path: `${W}/.state-booking-owner.json` });
      // Badge: the watch tile must not add to the total.
      result.owner.badge_total_fields = Object.fromEntries(Object.entries(sj).filter(([k]) => /total|badge|count/i.test(k)));
      await ctx.close();
    }
    // ---------- API, non-owner staff (sales) ----------
    {
      const ctx = await ctxFor(browser, 'booking-staff', 'en', 'desktop');
      const r = ctx.request;
      const me = await (await r.get(`${B}/staff/me`)).json();
      result.staff.me = { role: me.role, read_only: me.read_only, has_audit_read: (me.permissions || []).includes('audit.read') };
      const sj = await (await r.get(`${B}/my-work/summary`)).json();
      result.staff.has_rule_decisions_tile = sj.tiles.some((t) => t.key === 'rule_decisions');
      const a = await r.get(`${B}/audit-logs?auto_decided=true&limit=5`);
      result.staff.audit_status = a.status();
      await ctx.storageState({ path: `${W}/.state-booking-staff.json` });
      await ctx.close();
    }
    // ---------- UI, owner: Today row -> click -> audit list ----------
    for (const lang of ['en', 'vi']) {
      for (const view of ['desktop', 'mobile']) {
        const ctx = await ctxFor(browser, 'booking-owner', lang, view);
        const page = await ctx.newPage();
        const errors = [];
        page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
        await page.goto(`${ORIGIN}/today`, { waitUntil: 'domcontentloaded' }); await settle(page);
        const link = page.locator('a[href*="auto_decided=true"]').first();
        const hasLink = (await link.count()) > 0;
        const rec = { who: 'owner', lang, view, page: '/today', html_lang: await page.locator('html').getAttribute('lang'), tile_link_found: hasLink };
        if (hasLink) {
          await link.scrollIntoViewIfNeeded().catch(() => {});
          await page.waitForTimeout(400);
          rec.tile_href = await link.getAttribute('href');
          // The row text around the label: "<count>\n<label since date>\n<n waiting · oldest ...>".
          const body = (await page.locator('body').innerText());
          const i = body.search(LABEL_RE[lang]);
          rec.tile_row_text = i >= 0 ? body.slice(Math.max(0, i - 6), i + 90).replace(/\s+/g, ' ').trim() : null;
          rec.label_matches = i >= 0;
          const m = rec.tile_row_text && rec.tile_row_text.match(/(\d+)\s+(Decided by rules since|Hệ thống tự quyết từ)\s+(\S+)/);
          rec.tile_count_shown = m ? Number(m[1]) : null;
          rec.tile_since_shown = m ? m[3] : null;
        }
        await shot(page, `owner-today-${lang}-${view}`);
        if (hasLink) {
          await link.click(); await settle(page);
          rec.audit_url_after_click = page.url().replace(ORIGIN, '');
          await page.locator('[data-testid="audit-row"]').first().waitFor({ timeout: 15_000 }).catch(() => {});
          rec.audit_rows_rendered = await page.locator('[data-testid="audit-row"]').count();
          rec.audit_rows_with_rule_badge = await page.locator('[data-testid="audit-row"] [data-testid="audit-rule"]').count();
          rec.audit_rule_badges = (await page.locator('[data-testid="audit-rule"]').allInnerTexts()).map((x) => x.replace(/\s+/g, ' ').trim());
          rec.audit_by_rule_text = (await page.locator('[data-testid="audit-by-rule"]').allInnerTexts()).map((x) => x.replace(/\s+/g, ' ').trim());
          const ab = await page.locator('body').innerText();
          const sm = ab.match(/(Showing \d+ entr\w*|Đang hiện \d+ mục)/);
          rec.audit_footer = sm ? sm[1] : null;
          await shot(page, `owner-audit-decided-${lang}-${view}`);
        }
        rec.console_errors = errors.slice(0, 10);
        result.ui.push(rec);
        await ctx.storageState({ path: `${W}/.state-booking-owner.json` });
        await ctx.close();
      }
    }
    // ---------- UI, non-owner staff: Today has no row ----------
    {
      const ctx = await ctxFor(browser, 'booking-staff', 'en', 'desktop');
      const page = await ctx.newPage();
      await page.goto(`${ORIGIN}/today`, { waitUntil: 'domcontentloaded' }); await settle(page);
      const t = await page.locator('body').innerText();
      result.ui.push({ who: 'staff(sales)', lang: 'en', view: 'desktop', page: '/today', decided_by_rules_visible: /Decided by rules/i.test(t),
        tile_link_found: (await page.locator('a[href*="auto_decided=true"]').count()) > 0, url: page.url().replace(ORIGIN, '') });
      await shot(page, 'staff-today-en-desktop');
      await ctx.close();
    }
  } finally {
    await browser.close();
    fs.writeFileSync(`${OUT}/live-evidence-n2.json`, JSON.stringify(result, null, 2));
  }
  console.log(JSON.stringify(result, null, 1));
})().catch((e) => { console.error(String(e.message || e).split('\n')[0]); process.exit(1); });
