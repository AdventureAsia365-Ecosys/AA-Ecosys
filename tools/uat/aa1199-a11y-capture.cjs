// AA-1199 (S300 audit Q3-Q8, Q11, Q14, Q15) — Done-when evidence for the kit accessibility quick wins, after the kit
// and app PRs are live on Dev. Read only: page loads and one keyboard Tab per page; no form submit, no write.
//
//   node tools/uat/aa1199-a11y-capture.cjs                 every app (cis, booking, crm, studio, tp)
//   node tools/uat/aa1199-a11y-capture.cjs cis crm         some apps
//   AA1199_OUT=/path node tools/uat/aa1199-a11y-capture.cjs   output folder (default
//                                                          docs/audits/2026-12-01-S300-session/l1199/run-<time>)
//
// For each audited page, at 1440 and 390 px, light and dark: a viewport screenshot (PNG; compress the ones kept for
// the repo with tools/docs/compress_images.py), then the checks the issue's Done-when names:
//   - axe-core (all rules; the `color-contrast` nodes are listed separately): no contrast failure from the gold text,
//     the sidebar group titles or the focus ring;
//   - the tab title (document.title): names the page ("<page> · <section> · <app>"), not the bare app name;
//   - one <h1>, and a "Skip to content" link as the first Tab stop;
//   - the focus ring of the first Tab stop (outline + box-shadow read from the computed style);
//   - no request to fonts.googleapis.com / fonts.gstatic.com, no CSP error in the console.
// results.json holds every row; summary.md is the table for the evidence README. The sticky error toast is checked by
// the kit unit test (lib/kitShellFrame.test.mjs "toasts") and by hand: it needs a failing write, which this script
// never makes.
//
// Sessions: tools/uat/lib/signin.cjs (cis-admin, booking: read-only E2E staff; crm: the review-set owner, page loads
// only; studio: the E2E tenant viewer); TripPlanner is public. axe-core is read from the CIS frontend's node_modules
// (AA1199_AXE overrides). Cost: $0 (page loads; Secrets Manager reads for the sign-ins).
'use strict';
const fs = require('fs');
const { launch } = require('./lib/launch.cjs');
const path = require('path');
const { chromium } = require('playwright');
const { ensureState, CIS, BOOKING, PARTNER } = require(path.join(__dirname, 'lib', 'signin.cjs'));

const ROOT = path.join(__dirname, '..', '..');
const TP = (process.env.UAT_TP || 'https://tripplanner.lumiguides.it.com').replace(/\/+$/, '');
const AXE = process.env.AA1199_AXE || path.join(ROOT, 'apps', 'AA-CIS-App', 'frontend', 'node_modules', 'axe-core', 'axe.min.js');
const STAMP = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
const OUT = process.env.AA1199_OUT || path.join(ROOT, 'docs', 'audits', '2026-12-01-S300-session', 'l1199', `run-${STAMP}`);

// The pages of the S300 audit (root docs/audits/2026-12-01-S300-uiux-advisory, audit/*.md). themeKey: the
// localStorage key of each app's theme store (kit core theme.ts), written before the first paint.
const APPS = {
  cis: {
    who: 'cis-admin', base: CIS, themeKey: 'cis_theme', app: 'CIS admin',
    routes: ['/admin/my-work', '/admin/overview', '/admin/spend', '/admin/spend?tab=bills', '/admin/ai-gateway',
      '/admin/content-workspace', '/admin/tenants', '/admin/lab', '/admin/platform/settings',
      '/admin/platform/compliance', '/admin/jobs'],
  },
  booking: {
    who: 'booking', base: BOOKING, themeKey: 'bk_theme', app: 'Booking',
    routes: ['/', '/pricing/workbench', '/pricing/agency-tiers', '/cases', '/suppliers', '/audit-log'],
  },
  crm: {
    who: 'crm', base: PARTNER, themeKey: 'cis_theme', app: 'Adventure Asia Partner',
    routes: ['/home', '/clients', '/pipeline', '/inbox', '/settings'],
  },
  studio: {
    who: 'studio', base: PARTNER, themeKey: 'cis_theme', app: 'Content studio',
    routes: ['/portal/dashboard', '/portal/content', '/portal/tours', '/portal/brand'],
  },
  tp: {
    who: 'public', base: TP, themeKey: 'tp_theme', app: null,
    routes: ['/', '/destinations/vietnam', '/plan?country=Vietnam'],
  },
};
const VIEWPORTS = [{ w: 1440, h: 900 }, { w: 390, h: 844 }];
const THEMES = ['light', 'dark'];
const FONT_HOSTS = /^https:\/\/fonts\.(googleapis|gstatic)\.com\//;

function slug(route) {
  return (route.replace(/^\/+/, '').replace(/[^a-z0-9]+/gi, '-').replace(/-+$/, '') || 'home').slice(0, 60);
}

async function axeRun(page, source) {
  // page.evaluate runs through the DevTools protocol, so the page's CSP (nonce, strict-dynamic) does not block axe.
  await page.evaluate(source);
  return page.evaluate(async () => {
    // eslint-disable-next-line no-undef
    const r = await axe.run(document, { resultTypes: ['violations'] });
    return r.violations.map((v) => ({
      id: v.id, impact: v.impact, nodes: v.nodes.length,
      targets: v.nodes.slice(0, 6).map((n) => n.target.join(' ')),
      summary: (v.nodes[0] && v.nodes[0].failureSummary || '').split('\n').slice(0, 2).join(' ').slice(0, 300),
    }));
  });
}

async function pageFacts(page) {
  return page.evaluate(() => {
    const skip = document.querySelector('[data-kit-shell="skip"], a.tp-skip');
    return {
      title: document.title,
      h1: [...document.querySelectorAll('h1')].map((x) => (x.textContent || '').trim().slice(0, 80)),
      skipLink: skip ? (skip.textContent || '').trim() : null,
      groupTitle: (() => {
        const el = document.querySelector('[data-nav-group] > button');
        if (!el) return null;
        const cs = getComputedStyle(el);
        return { fontSize: cs.fontSize, color: cs.color, letterSpacing: cs.letterSpacing };
      })(),
    };
  });
}

async function firstTabStop(page) {
  await page.keyboard.press('Tab');
  return page.evaluate(() => {
    const el = document.activeElement;
    if (!el || el === document.body) return null;
    const cs = getComputedStyle(el);
    return {
      tag: el.tagName.toLowerCase(),
      text: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 60),
      outline: `${cs.outlineStyle} ${cs.outlineWidth} ${cs.outlineColor}`,
      boxShadow: cs.boxShadow,
    };
  });
}

async function runApp(browser, key, cfg, axeSource, rows) {
  let state = null;
  try {
    state = (await ensureState(cfg.who)).file;
  } catch (e) {
    rows.push({ app: key, blocked: String(e.message || e).split('\n')[0] });
    console.log(`${key}: BLOCKED ${String(e.message || e).split('\n')[0]}`);
    return;
  }
  for (const vp of VIEWPORTS) {
    for (const theme of THEMES) {
      const context = await browser.newContext({
        viewport: { width: vp.w, height: vp.h },
        colorScheme: theme,
        ...(state ? { storageState: state } : {}),
      });
      await context.addInitScript(([k, v]) => {
        try { localStorage.setItem(k, v); } catch { /* storage blocked: the colorScheme still drives "system" */ }
      }, [cfg.themeKey, theme]);
      const page = await context.newPage();
      for (const route of cfg.routes) {
        const fontRequests = [];
        const consoleErrors = [];
        const onReq = (r) => { if (FONT_HOSTS.test(r.url())) fontRequests.push(r.url().slice(0, 120)); };
        const onCons = (m) => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 200)); };
        page.on('request', onReq);
        page.on('console', onCons);
        const row = { app: key, route, viewport: vp.w, theme };
        try {
          await page.goto(cfg.base + route, { waitUntil: 'domcontentloaded', timeout: 45_000 });
          await page.waitForLoadState('networkidle', { timeout: 20_000 }).catch(() => {});
          await page.waitForTimeout(800);
          const file = `${key}-${slug(route)}-${vp.w}-${theme}.png`;
          await page.screenshot({ path: path.join(OUT, 'shots', file) });
          row.shot = `shots/${file}`;
          Object.assign(row, await pageFacts(page));
          const axe = await axeRun(page, axeSource);
          row.axe = axe;
          row.contrast = axe.filter((v) => v.id === 'color-contrast');
          row.firstTab = await firstTabStop(page);
        } catch (e) {
          row.error = String(e.message || e).split('\n')[0].slice(0, 200);
        }
        row.fontRequests = fontRequests;
        row.cspErrors = consoleErrors.filter((t) => /Content Security Policy|CSP/i.test(t));
        page.off('request', onReq);
        page.off('console', onCons);
        rows.push(row);
        const c = (row.contrast || []).reduce((n, v) => n + v.nodes, 0);
        console.log(`${key} ${route} ${vp.w} ${theme}: title="${row.title ?? ''}" h1=${(row.h1 || []).length} ` +
          `contrast=${c} fonts=${fontRequests.length} csp=${row.cspErrors.length}${row.error ? ` ERROR ${row.error}` : ''}`);
      }
      await context.close();
    }
  }
}

function summary(rows) {
  const lines = ['| App | Page | Size | Theme | Tab title | h1 | Skip link | Contrast nodes | Other axe | Font requests | CSP errors |',
    '|---|---|---|---|---|---|---|---|---|---|---|'];
  for (const r of rows) {
    if (r.blocked) { lines.push(`| ${r.app} | blocked: ${r.blocked} | | | | | | | | | |`); continue; }
    const contrast = (r.contrast || []).reduce((n, v) => n + v.nodes, 0);
    const other = (r.axe || []).filter((v) => v.id !== 'color-contrast').map((v) => `${v.id} (${v.nodes})`).join(', ');
    lines.push(`| ${r.app} | \`${r.route}\` | ${r.viewport} | ${r.theme} | ${(r.title || '').replace(/\|/g, '/')} | ` +
      `${(r.h1 || []).length} | ${r.skipLink ? 'yes' : 'no'} | ${contrast} | ${other || '-'} | ${(r.fontRequests || []).length} | ` +
      `${(r.cspErrors || []).length}${r.error ? ` (error: ${r.error})` : ''} |`);
  }
  return lines.join('\n') + '\n';
}

(async () => {
  const pick = process.argv.slice(2);
  const keys = pick.length ? pick : Object.keys(APPS);
  for (const k of keys) if (!APPS[k]) throw new Error(`unknown app ${k} (${Object.keys(APPS).join(', ')})`);
  if (!fs.existsSync(AXE)) throw new Error(`axe-core not found at ${AXE} (npm ci in apps/AA-CIS-App/frontend, or AA1199_AXE)`);
  const axeSource = fs.readFileSync(AXE, 'utf8');
  fs.mkdirSync(path.join(OUT, 'shots'), { recursive: true });
  const browser = await launch(chromium);
  const rows = [];
  try {
    for (const k of keys) await runApp(browser, k, APPS[k], axeSource, rows);
  } finally {
    await browser.close();
  }
  fs.writeFileSync(path.join(OUT, 'results.json'), JSON.stringify(rows, null, 1));
  fs.writeFileSync(path.join(OUT, 'summary.md'), summary(rows));
  const bad = rows.filter((r) => !r.blocked && ((r.contrast || []).length || (r.fontRequests || []).length));
  console.log(`\n${rows.length} rows -> ${OUT}\n${bad.length} rows with a contrast failure or a Google Fonts request`);
})().catch((e) => {
  console.error(String(e.message || e).split('\n')[0]);
  process.exit(1);
});
