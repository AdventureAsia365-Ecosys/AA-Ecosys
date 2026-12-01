// S300: live check of the reference prices Accept button (read only: counts buttons, takes one screenshot, no click).
const path = require('path');
const { chromium } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/playwright');
const { ensureState, CIS } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/lib/signin.cjs');
(async () => {
  const state = (await ensureState('cis-admin')).file;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ storageState: state, viewport: { width: 1440, height: 1000 } });
  const page = await ctx.newPage();
  await page.goto(CIS + '/admin/reference-prices?status=suggested', { waitUntil: 'networkidle' });
  await page.waitForTimeout(3000);
  const accept = await page.locator('[data-testid^="refprice-accept-"]').count();
  const save = await page.locator('[data-testid^="refprice-save-"]').count();
  const saveEnabled = await page.locator('[data-testid^="refprice-save-"]:not([disabled])').count();
  await page.screenshot({ path: path.join(__dirname, 'refprices-suggested-1440.png') });
  console.log(JSON.stringify({ url: page.url(), accept_buttons: accept, save_buttons: save, save_enabled: saveEnabled }));
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
