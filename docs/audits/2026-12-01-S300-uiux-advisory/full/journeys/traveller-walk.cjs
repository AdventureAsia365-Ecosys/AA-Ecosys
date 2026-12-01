// Traveller + prospective-agency journey walk (read-only). Usage: node tp.cjs <outdir> <desktop|mobile>
const path = require("path");
const fs = require("fs");
const { chromium } = require("/home/nghiep/projects/AA-Ecosys/tools/uat/node_modules/playwright");
const AXE = fs.readFileSync("/home/nghiep/projects/AA-Ecosys/apps/AA-TripPlanner-Web/frontend/node_modules/axe-core/axe.min.js", "utf8");
const OUT = process.argv[2];
const MODE = process.argv[3] || "desktop";
const TP = "https://tripplanner.lumiguides.it.com";
const SITE = "https://partners.lumiguides.it.com";
fs.mkdirSync(OUT, { recursive: true });
const log = [];
let clicks = 0;
const t0 = Date.now();
const note = (step, data) => { const r = { step, mode: MODE, t: Date.now() - t0, clicks, ...data }; log.push(r); console.log(JSON.stringify(r)); };

async function axe(page, label) {
  try {
    await page.addScriptTag({ content: AXE });
    const res = await page.evaluate(async () => {
      const r = await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"] } });
      return r.violations.map((v) => ({ id: v.id, impact: v.impact, n: v.nodes.length, sample: v.nodes.slice(0, 2).map((n) => n.target.join(" ")) }));
    });
    note("axe:" + label, { url: page.url(), violations: res });
  } catch (e) { note("axe-fail:" + label, { err: String(e).slice(0, 200) }); }
}
async function shot(page, name, full = false) {
  const f = path.join(OUT, `${MODE}-${name}.png`);
  await page.screenshot({ path: f, fullPage: full }).catch(() => {});
}
async function facts(page, label) {
  const f = await page.evaluate(() => {
    const vis = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0; };
    const btns = [...document.querySelectorAll("a,button")].filter(vis).map((e) => (e.innerText || e.getAttribute("aria-label") || "").trim().replace(/\s+/g, " ")).filter(Boolean).slice(0, 30);
    const h1 = [...document.querySelectorAll("h1")].map((h) => h.innerText.trim().slice(0, 120));
    const small = [...document.querySelectorAll("a,button,input,select")].filter(vis).filter((e) => { const r = e.getBoundingClientRect(); return r.height < 24 || r.width < 24; }).map((e) => (e.innerText || e.getAttribute("aria-label") || e.tagName).trim().slice(0, 40)).slice(0, 12);
    return { title: document.title, h1, aboveFold: btns, smallTargets: small, scrollH: document.documentElement.scrollHeight, overflowX: document.documentElement.scrollWidth > innerWidth };
  });
  note("facts:" + label, { url: page.url(), ...f });
  return f;
}
async function click(page, locator, label, opts = {}) {
  clicks++;
  const ts = Date.now();
  await locator.first().scrollIntoViewIfNeeded().catch(() => {});
  const before = page.url();
  const el = locator.first();
  const cover = await el.evaluate((e) => { const r = e.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2; const top = document.elementFromPoint(x, y); return top && !e.contains(top) && top !== e ? (top.outerHTML || "").slice(0, 200) : null; }).catch(() => null);
  await el.click({ timeout: 30000 });
  if (opts.nav) await page.waitForURL((u) => u.toString() !== before, { timeout: 30000 }).catch(() => {});
  if (opts.nav) await page.waitForLoadState("load").catch(() => {});
  note("click:" + label, { url: page.url(), ms: Date.now() - ts, coveredBy: cover });
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  const ctxOpts = MODE === "mobile"
    ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2, userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" }
    : { viewport: { width: 1440, height: 900 } };
  const ctx = await browser.newContext({ ...ctxOpts, colorScheme: "light", bypassCSP: true, permissions: ["clipboard-read", "clipboard-write"] });
  const page = await ctx.newPage();
  const consoleErr = [];
  page.on("console", (m) => { if (m.type() === "error") consoleErr.push(m.text().slice(0, 160)); });
  try {
    // ---- J1 traveller: home
    let ts = Date.now();
    await page.goto(TP + "/", { waitUntil: "load" });
    note("load:home", { ms: Date.now() - ts });
    await facts(page, "home");
    await shot(page, "01-home");
    await axe(page, "home");
    // ---- browse destinations
    if (MODE === "mobile") {
      const menu = page.getByRole("button", { name: /menu/i });
      if (await menu.count()) { await click(page, menu, "open-menu"); await shot(page, "02a-menu"); }
    }
    await click(page, page.getByRole("link", { name: /^Destinations$/ }), "nav-destinations", { nav: true });
    await page.waitForLoadState("load");
    await facts(page, "destinations");
    await shot(page, "02-destinations");
    await axe(page, "destinations");
    const tiles = await page.evaluate(() => [...document.querySelectorAll('a[href^="/destinations/"]')].map((a) => a.innerText.replace(/\s+/g, " ").trim().slice(0, 60)));
    note("tiles", { tiles });
    // ---- pick Vietnam
    await click(page, page.locator(`a[href="/destinations/${process.env.COUNTRY || "nepal"}"]`), "tile-country", { nav: true });
    await page.waitForLoadState("load");
    await facts(page, "country");
    await shot(page, "03-country");
    await axe(page, "country");
    const tourLinks = await page.evaluate(() => ({ n: new Set([...document.querySelectorAll('a[href^="/tours/"]')].map((a) => a.getAttribute("href"))).size, controls: [...document.querySelectorAll("select,input,[role=tablist] [role=tab],button[aria-pressed]")].map((e) => e.tagName + ":" + (e.getAttribute("aria-label") || e.getAttribute("name") || e.innerText || "").trim().slice(0, 30)), more: [...document.querySelectorAll("button,a")].filter((b) => /more|load|next|show all/i.test(b.innerText)).map((b) => b.innerText.trim().slice(0, 40)), cardText: [...document.querySelectorAll('a[href^="/tours/"]')].slice(0, 3).map((a) => a.innerText.replace(/\s+/g, " ").trim().slice(0, 160)) }));
    note("country-tours", tourLinks);
    await shot(page, "03b-country-full", true);
    // ---- open the first tour
    await click(page, page.locator('a[href^="/tours/"]'), "tour-card", { nav: true });
    await page.waitForLoadState("load");
    const tf = await facts(page, "tour");
    await shot(page, "04-tour");
    await axe(page, "tour");
    const tourInfo = await page.evaluate(() => {
      const txt = document.body.innerText;
      return {
        hasPrice: /USD|\$\s?\d|from\s+\d/i.test(txt),
        hasCancel: /cancel/i.test(txt),
        hasMeeting: /meeting point|pick-?up/i.test(txt),
        hasDuration: /\d+\s+days?/i.test(txt),
        hasShare: /share/i.test(txt),
        hasDates: /date|departure/i.test(txt),
        ctas: [...document.querySelectorAll('a[href^="/plan"]')].map((a) => a.innerText.trim() + " -> " + a.getAttribute("href")),
      };
    });
    note("tour-info", tourInfo);
    await shot(page, "04b-tour-full", true);
    const tourUrl = page.url();
    // ---- customise the trip -> planner
    ts = Date.now();
    await click(page, page.getByRole("link", { name: /Customise this trip/i }), "customise", { nav: true });
    const first202 = page.url();
    await page.waitForSelector('[data-testid="day"], [data-testid="trip-empty"], [data-testid="trip-load-error"]', { timeout: 60000 }).catch(() => {});
    note("plan-ready", { ms: Date.now() - ts, url: page.url(), first202 });
    await page.waitForTimeout(2500);
    await facts(page, "plan");
    await shot(page, "05-plan-from-tour");
    await axe(page, "plan");
    const planState = await page.evaluate(() => ({
      days: document.querySelectorAll('[data-testid="day"]').length,
      share: !!document.querySelector('[data-testid="share-copy"]'),
      shareVisible: (() => { const e = document.querySelector('[data-testid="share-copy"]'); if (!e) return null; const r = e.getBoundingClientRect(); return { top: Math.round(r.top), h: Math.round(r.height), inView: r.top < innerHeight && r.bottom > 0 }; })(),
      panelText: (document.querySelector('[data-testid="day-list"]')?.innerText || "").slice(0, 400),
      headerTrip: [...document.querySelectorAll("h2")].map((h) => h.innerText.trim()).slice(0, 6),
    }));
    note("plan-state", planState);
    // mobile: the trip is on the "Your trip" tab
    if (MODE === "mobile") {
      const tripTab = page.locator("button:visible", { hasText: /^\s*Your trip/ });
      if (await tripTab.count()) { await click(page, tripTab, "tab-your-trip"); await page.waitForTimeout(800); await shot(page, "05b-plan-trip-tab"); note("mobile-trip-tab", { shareVisible: await page.locator('[data-testid="share-copy"]').isVisible().catch(() => null), sendVisible: await page.getByRole("button", { name: /advisor/i }).first().isVisible().catch(() => null) }); }
    }
    // ---- share
    const shareBtn = page.locator('[data-testid="share-copy"]');
    let shared = null;
    if (await shareBtn.count()) {
      await click(page, shareBtn, "share-copy");
      await page.waitForTimeout(800);
      const status = await page.locator('[data-testid="share-trip"] [role="status"]').innerText().catch(() => "");
      shared = await page.evaluate(() => navigator.clipboard.readText()).catch(() => null);
      note("share-result", { status, urlLen: shared ? shared.length : null, sample: shared ? shared.slice(0, 80) : null });
      await shot(page, "06-share-copied");
      const openHref = await page.locator('[data-testid="share-open"]').getAttribute("href");
      note("share-open-href", { openHref: (openHref || "").slice(0, 60) });
      if (!shared && openHref) shared = new URL(openHref, page.url()).toString();
    } else note("share-missing", {});
    // ---- reload: is the trip kept?
    await page.reload({ waitUntil: "load" });
    await page.waitForSelector('[data-testid="day"], [data-testid="trip-empty"]', { timeout: 45000 }).catch(() => {});
    await page.waitForTimeout(1500);
    note("after-reload", { url: page.url(), days: await page.locator('[data-testid="day"]').count(), empty: await page.locator('[data-testid="trip-empty"]').count() });
    // ---- back to the tour
    await page.goBack({ waitUntil: "load" }).catch(() => {});
    note("after-back", { url: page.url(), backToTour: page.url() === tourUrl });
    // ---- the recipient opens the shared link (fresh context = another person)
    if (shared) {
      const ctx2 = await browser.newContext({ ...ctxOpts, colorScheme: "light" });
      const p2 = await ctx2.newPage();
      ts = Date.now();
      await p2.goto(shared, { waitUntil: "load" });
      await p2.waitForSelector('[data-testid="shared-trip"]', { timeout: 45000 }).catch(() => {});
      await p2.waitForTimeout(2000);
      note("shared-open", { ms: Date.now() - ts, url: p2.url().slice(0, 80) });
      await facts(p2, "shared");
      const sv = await p2.evaluate(() => ({
        text: (document.querySelector('[data-testid="shared-trip"]')?.innerText || document.body.innerText).slice(0, 700),
        ctas: [...document.querySelectorAll("a,button")].map((a) => (a.innerText || "").trim()).filter(Boolean).slice(0, 25),
        ogImage: document.querySelector('meta[property="og:image"]')?.content || null,
        ogTitle: document.querySelector('meta[property="og:title"]')?.content || null,
      }));
      note("shared-view", sv);
      await p2.screenshot({ path: path.join(OUT, `${MODE}-07-shared.png`) });
      await p2.screenshot({ path: path.join(OUT, `${MODE}-07b-shared-full.png`), fullPage: true });
      await axe(p2, "shared");
      await ctx2.close();
    }
    // ---- planner from scratch: open /plan, check the empty state + advisor button
    await page.goto(TP + "/plan", { waitUntil: "load" });
    await page.waitForSelector('[data-testid="trip-empty"], [data-testid="day"]', { timeout: 45000 }).catch(() => {});
    await page.waitForTimeout(3000);
    note("plan-bare", { days: await page.locator('[data-testid="day"]').count() });
    const adv = page.getByRole("button", { name: /advisor/i });
    note("advisor-buttons", { n: await adv.count() });
    if (await adv.count()) {
      await click(page, adv, "send-to-advisor");
      await page.waitForTimeout(800);
      const notice = await page.locator('[data-testid="advisor-demo-notice"]').innerText().catch(() => "");
      note("advisor-notice", { notice: notice.slice(0, 300) });
      await shot(page, "08-advisor-demo");
    }
    // ---- commercial site
    ts = Date.now();
    await page.goto(SITE + "/", { waitUntil: "load" });
    note("load:site", { ms: Date.now() - ts });
    await facts(page, "site-home");
    await shot(page, "10-site-home");
    await axe(page, "site");
    const siteLinks = await page.evaluate(() => ({
      mailto: [...document.querySelectorAll('a[href^="mailto:"]')].length,
      mailHref: document.querySelector('a[href^="mailto:"]')?.getAttribute("href"),
      external: [...document.querySelectorAll('a[href^="http"]')].map((a) => a.getAttribute("href")),
      demoLinkToProducts: [...document.querySelectorAll("a")].filter((a) => /tripplanner|lumiguides|demo/i.test(a.getAttribute("href") || "") && !/mailto/.test(a.getAttribute("href"))).map((a) => a.getAttribute("href")),
      forms: document.querySelectorAll("form").length,
      signup: [...document.querySelectorAll("a,button")].filter((a) => /sign ?up|start|trial|get started|register/i.test(a.innerText)).map((a) => a.innerText.trim()),
    }));
    note("site-links", siteLinks);
    if (MODE === "mobile") {
      await shot(page, "10b-site-mnav");
      await click(page, page.locator('.mnav a[href="#pricing"]'), "mnav-pricing");
    } else {
      await click(page, page.getByRole("link", { name: /See prices/i }), "see-prices");
    }
    await page.waitForTimeout(900);
    await shot(page, "11-site-pricing");
    // switch a tier, yearly, then the estimator
    await click(page, page.locator('.pass[data-product="content"] button[data-plan="Growth"]'), "tier-growth");
    await click(page, page.locator('#billing button[data-period="year"]'), "yearly");
    await page.waitForTimeout(400);
    await shot(page, "12-site-tier");
    const est = page.locator("#estimator");
    await est.scrollIntoViewIfNeeded();
    await click(page, page.locator("#e-plus"), "seat-plus");
    await click(page, page.locator("#e-founding"), "founding-check");
    await page.waitForTimeout(400);
    const estOut = await page.evaluate(() => ({ total: document.querySelector("#e-total")?.innerText, per: document.querySelector("#e-per")?.innerText, why: document.querySelector("#e-why")?.innerText, lines: document.querySelector("#e-lines")?.innerText, cta: document.querySelector('#estimator a')?.getAttribute("href") }));
    note("estimator", estOut);
    await est.screenshot({ path: path.join(OUT, `${MODE}-13-site-estimator.png`) }).catch(() => {});
    // founding + contact (stop at mailto)
    await page.locator("#founding").scrollIntoViewIfNeeded();
    await shot(page, "14-site-founding");
    await page.locator("#contact").scrollIntoViewIfNeeded();
    await shot(page, "15-site-contact");
    note("site-done", { scrollH: await page.evaluate(() => document.documentElement.scrollHeight) });
  } catch (e) {
    note("ERROR", { err: String(e).slice(0, 400), url: page.url() });
    await shot(page, "ZZ-error");
  }
  note("console-errors", { consoleErr: consoleErr.slice(0, 15) });
  fs.writeFileSync(path.join(OUT, `${MODE}-log.json`), JSON.stringify(log, null, 1));
  await browser.close();
})();
