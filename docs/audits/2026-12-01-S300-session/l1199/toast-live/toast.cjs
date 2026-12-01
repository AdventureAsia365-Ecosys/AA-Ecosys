// S300 AA-1199: live check of the sticky error toast. The write is answered 500 by the browser (page.route): nothing
// reaches the API, nothing is written.
const path = require('path');
const { chromium } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/playwright');
const { ensureState, CIS } = require('/home/nghiep/projects/AA-Ecosys/tools/uat/lib/signin.cjs');
(async () => {
  const state = (await ensureState('cis-admin')).file;
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ storageState: state, viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  let blocked = 0;
  await page.route('**/api/admin/**', (route) => {
    const m = route.request().method();
    if (m === 'GET' || m === 'HEAD') return route.continue();
    blocked++;
    return route.fulfill({ status: 500, contentType: 'application/json', body: JSON.stringify({ detail: 'S300 simulated failure' }) });
  });
  await page.goto(CIS + '/admin/reference-prices', { waitUntil: 'networkidle' });
  await page.locator('[data-testid^="refprice-accept-"]').first().click();
  await page.waitForTimeout(1500);
  const alert = page.locator('[data-kit-toast="error"]');
  const at2 = await alert.count(); console.log('at2', at2, 'toasts', await page.locator('[data-kit-toast]').count());
  await page.waitForTimeout(10000);
  const at12 = await alert.count();
  await page.screenshot({ path: path.join(__dirname, 'toast-error-after-12s-1440.png') });
  const close = alert.first().locator('button[aria-label]');
  const hasClose = await close.count();
  if (hasClose) await close.first().click();
  await page.waitForTimeout(800);
  const afterClose = await alert.count();
  const role = at12 ? await alert.first().getAttribute('role', { timeout: 2000 }).catch(() => 'n/a') : null;
  console.log(JSON.stringify({ role, blocked_writes: blocked, alerts_at_2s: at2, alerts_at_12s: at12, close_button: hasClose, alerts_after_close: afterClose }));
  await browser.close();
})().catch((e) => { console.error(e.message); process.exit(1); });
