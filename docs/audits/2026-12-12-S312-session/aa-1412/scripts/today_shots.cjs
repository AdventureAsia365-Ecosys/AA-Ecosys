// S312 AA-1412: screenshots of the Booking Today page (watch band, "Cancellations where AA pays supplier fees") as the
// E2E owner, EN and VI, desktop 1440 and mobile 390, plus the audit list the tile opens. Reuses the saved Playwright
// storage state of .tmp-session/S311/l1/session.cjs (never printed). One browser, closed at the end.
// Run: NODE_OPTIONS="--require /home/nghiep/projects/AA-Ecosys/.tmp-session/S311/no-gpu-preload.cjs" node today_shots.cjs <outdir> <tag>
'use strict';
const path = require('path');
const fs = require('fs');
const UAT = '/home/nghiep/projects/AA-Ecosys/tools/uat';
const { chromium } = require(path.join(UAT, 'node_modules/@playwright/test'));
const STATE = '/home/nghiep/projects/AA-Ecosys/.tmp-session/S311/l1/.state-booking-owner.json';
const HOST = 'https://booking.lumiguides.it.com';
const [outdir, tag = 'after'] = process.argv.slice(2);

(async () => {
  const browser = await chromium.launch({ args: ['--disable-gpu'] });
  const res = [];
  try {
    for (const lang of ['en', 'vi']) {
      for (const [vp, size] of [['desktop', { width: 1440, height: 1000 }], ['mobile', { width: 390, height: 844 }]]) {
        const ctx = await browser.newContext({ storageState: STATE, viewport: size });
        if (lang === 'vi') await ctx.addCookies([{ name: 'bk_lang', value: 'vi', domain: 'booking.lumiguides.it.com', path: '/' }]);
        const page = await ctx.newPage();
        const errors = [];
        page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text().slice(0, 200)); });
        await page.goto(`${HOST}/today`, { waitUntil: 'networkidle', timeout: 60000 });
        await page.waitForTimeout(1500);
        const body = await page.locator('body').innerText();
        const line = body.split('\n').filter((l) => /supplier fee|phí nhà cung cấp|Cancelled booking|TC-0/i.test(l)).slice(0, 6);
        // scroll the watch row into view when found
        const hit = page.getByText(/Cancelled booking ·|Đặt chỗ đã huỷ ·|Cancellations where AA pays supplier fees|Huỷ đặt chỗ khiến AA/i).first();
        const found = await hit.count();
        if (found) { await hit.scrollIntoViewIfNeeded().catch(() => {}); await page.evaluate(() => window.scrollBy(0, 200)); }
        if (found) await hit.locator('xpath=ancestor::*[self::li or self::div][3]').screenshot({ path: path.join(outdir, `${tag}-watch-row-${lang}-${vp}.png`) }).catch(() => {});
        const file = path.join(outdir, `${tag}-today-${lang}-${vp}.png`);
        await page.screenshot({ path: file, fullPage: vp === 'mobile' ? false : true });
        res.push({ lang, vp, url: page.url(), file: path.basename(file), lines: line, console_errors: errors.length });
        if (vp === 'desktop') {
          // open the list the tile links to
          const href = process.env.LIST_URL || '';
          if (href) {
            await page.goto(new URL(href, HOST).toString(), { waitUntil: 'networkidle', timeout: 60000 });
            await page.waitForTimeout(1500);
            const f2 = path.join(outdir, `${tag}-audit-list-${lang}-${vp}.png`);
            await page.screenshot({ path: f2, fullPage: true });
            res.push({ lang, vp, url: page.url(), file: path.basename(f2), what: 'tile link target' });
          } else {
            res.push({ lang, vp, what: 'no tile link found' });
          }
        }
        await ctx.close();
      }
    }
  } finally {
    await browser.close();
  }
  fs.writeFileSync(path.join(outdir, `${tag}-shots.json`), JSON.stringify(res, null, 1));
  console.log(JSON.stringify(res, null, 1));
})().catch((e) => { console.error('ERR', e.message); process.exit(1); });
