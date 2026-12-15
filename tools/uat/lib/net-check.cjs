// Network checks before a live sign-in from this machine (AA-1425, S313 lesson 154). A VPN exit IP is refused by the AWS
// WAF (geo rule GeoBlockNonAllowed: 403 with `server: awselb`) and by the E2E allow-list, and that 403 was debugged as
// an app error twice (S252, S284). Same rule as run.sh / dryrun.cjs: the exit country must be VN. UAT_ANY_EGRESS=1 skips
// the country check (a location the WAF allows); the geo-block message stays. Never run on CI (its own allow-list path).
'use strict';
const { execFileSync } = require('child_process');

const HOME_COUNTRY = 'VN';
const GEO_MESSAGE = 'network geo block from this machine (VPN?), not an app error: turn the VPN off, then retry';

function ipCountry() {
  try {
    return execFileSync('curl', ['-s', '--max-time', '10', 'https://ipinfo.io/country'], { encoding: 'utf8' }).trim();
  } catch {
    return '';
  }
}

let checked = false; // one lookup per process: ipinfo has a daily limit
/** Throws when this machine's exit IP is not in the home country. An unreadable country passes (geoBlocked still reports). */
function assertEgress({ country = ipCountry, env = process.env } = {}) {
  if (checked || env.CI || env.UAT_ANY_EGRESS === '1') return;
  const c = country();
  if (c && c !== HOME_COUNTRY) {
    throw new Error(`public IP country is '${c}', not ${HOME_COUNTRY}: the WAF and the E2E allow-list refuse it (VPN on?). `
      + 'Turn the VPN off, or UAT_ANY_EGRESS=1 when the location is allowed');
  }
  checked = Boolean(c);
}

/** Is this answer the load balancer's own 403 (the WAF refused it before any app)? An app 403 is JSON from the app. */
function geoBlocked({ status, headers }) {
  const h = Object.fromEntries(Object.entries(headers || {}).map(([k, v]) => [k.toLowerCase(), String(v)]));
  return status === 403 && /^awselb/i.test(h.server || '') && !/json/i.test(h['content-type'] || '');
}

/** Watches the page's own navigations; the returned function gives the geo-block reason once one was refused, else null. */
function watchGeoBlock(page) {
  let hit = null;
  page.on('response', (r) => {
    if (hit || !r.request().isNavigationRequest()) return;
    if (geoBlocked({ status: r.status(), headers: r.headers() })) hit = `${GEO_MESSAGE} (${new URL(r.url()).host})`;
  });
  return () => hit;
}

module.exports = { assertEgress, geoBlocked, watchGeoBlock, GEO_MESSAGE, resetForTest: () => { checked = false; } };
