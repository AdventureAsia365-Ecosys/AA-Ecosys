'use strict';
const fs = require('fs');
const { chromium } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/@playwright/test');
const OUT = '/home/nghiep/projects/AA-Ecosys/docs/audits/2026-12-12-S312-session/aa-1405';
(async () => {
  const b = await chromium.launch({ headless: true });
  try {
    const ctx = await b.newContext({ storageState: '/home/nghiep/projects/AA-Ecosys/tools/uat/work/dryrun/.state-booking-owner.json', viewport: { width: 1440, height: 900 } });
    await ctx.addCookies([{ name: 'bk_lang', value: 'en', domain: 'booking.lumiguides.it.com', path: '/' }]);
    const p = await ctx.newPage();
    await p.goto('https://booking.lumiguides.it.com/today', { waitUntil: 'domcontentloaded' });
    await p.waitForLoadState('networkidle', { timeout: 20000 }).catch(() => {});
    const fold = p.getByRole('button', { name: /Nothing waiting in/i }).first();
    await fold.click({ timeout: 15000 });
    await p.waitForTimeout(1000);
    const box = p.locator('text=/Nothing waiting in/i').first();
    await box.scrollIntoViewIfNeeded();
    const label = await fold.innerText();
    const text = await p.locator('body').innerText();
    const r = { fold_label: label, fold_lists_decided_by_rules: /Decided by rules/i.test(text),
      fold_lists_owner_self_approvals: /self-approv|approved (her|their) own/i.test(text) };
    await p.screenshot({ path: `${OUT}/owner-today-fold-open-en-desktop.png` });
    fs.writeFileSync(`${OUT}/today-fold.json`, JSON.stringify(r, null, 2));
    console.log(JSON.stringify(r));
  } finally { await b.close(); }
})().catch((e) => { console.error(String(e.message || e).split('\n')[0]); process.exit(1); });
