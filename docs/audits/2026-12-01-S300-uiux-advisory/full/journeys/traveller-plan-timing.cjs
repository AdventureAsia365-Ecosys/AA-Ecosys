const { chromium } = require("/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/playwright");
const URL = "https://tripplanner.lumiguides.it.com/plan?tour=f98bfa02-9609-4753-a958-605829329205&source=de1eea74-286f-4c12-b075-bc8a7609779e&country=Nepal&days=15";
(async () => {
  const b = await chromium.launch();
  for (const mode of ["mobile", "desktop", "mobile"]) {
    const ctx = await b.newContext(mode === "mobile" ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } : { viewport: { width: 1440, height: 900 } });
    const p = await ctx.newPage();
    const statuses = [];
    p.on("response", (r) => { if (r.request().resourceType() === "document") statuses.push(r.status()); });
    const t = Date.now();
    await p.goto(URL, { waitUntil: "commit" });
    const res = {};
    const mark = async (k, sel, state) => { await p.waitForSelector(sel, { state, timeout: 90000 }).then(() => (res[k] = Date.now() - t)).catch(() => (res[k] = "timeout")); };
    await mark("dayAttached", '[data-testid="day"]', "attached");
    await mark("mapLoadingGone", '[data-testid="map-loading"]', "detached");
    await p.waitForTimeout(3000);
    const cls = await p.evaluate(() => new Promise((r) => { let v = 0; new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) v += e.value; }).observe({ type: "layout-shift", buffered: true }); setTimeout(() => r(v), 300); }));
    const js = await p.evaluate(() => performance.getEntriesByType("resource").filter((e) => e.initiatorType === "script").reduce((a, e) => a + (e.transferSize || 0), 0));
    console.log(JSON.stringify({ mode, statuses, ...res, cls: +cls.toFixed(3), jsKB: Math.round(js / 1024) }));
    await ctx.close();
  }
  await b.close();
})();
