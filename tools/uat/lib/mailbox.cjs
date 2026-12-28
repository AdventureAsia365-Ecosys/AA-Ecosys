// E2E mailbox reader for staff sign-in codes (AA-1009 dry run; CommonJS copy of AA-CIS-App
// tests/e2e/helpers/mailbox.ts, as AA-Booking frontend/e2e/SIGNED-IN-SMOKE.md asks: copy, do not import across repos).
// Cognito mails a one-time code to an e2e address of the SES inbound test domain -> S3 bucket
// aa-cis-dev-e2e-mail-<account>, prefix inbound/ (CIS reviewer, Booking E2E staff) or inbound-admin/ (Dev-only E2E CIS
// admin, readable by the admin only: the MFA admin role or the Identity Center admin set). Read only (list + get through
// the AWS CLI, profile UAT_AWS_PROFILE, else AA_AWS_PROFILE, else aa365-sso: lib/aws-profile.cjs); the bucket lifecycle deletes. The code is a live credential: never logged, printed or written.
//   const mb = require('./mailbox.cjs');
//   const before = await mb.baseline('inbound/');  ...ask for a code...  const code = await mb.waitForCode({ ... });
'use strict';
const { execFile } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { promisify } = require('util');
const awsProfile = require('./aws-profile.cjs');

const run = promisify(execFile);
const PROFILE = awsProfile.awsProfile();
const REGION = 'us-west-1';
const BUCKET_PREFIX = 'aa-cis-dev-e2e-mail-';
const CLI_TIMEOUT_MS = 20_000;
const POLL_MS = 3_000;
const CLOCK_SKEW_MS = 60_000;
const MAX_BYTES = 1_000_000;
const RECIPIENT_HEADERS = ['to', 'cc', 'delivered-to', 'x-original-to', 'x-forwarded-to', 'envelope-to'];

/**
 * The error code of a failed AWS CLI call, never its text: the CLI's message names the caller's role ARN, the account
 * and the bucket (built from the account), and the error ends up in the dry-run report (public root repo).
 * "An error occurred (AccessDenied) when calling ..." -> AccessDenied; a timeout -> timeout; else "exit <n>".
 */
function awsErrorCode(e) {
  if (e && (e.killed || e.signal === 'SIGTERM')) return 'timeout';
  const m = /An error occurred \(([A-Za-z0-9.]+)\)/.exec(String((e && e.stderr) || ''));
  if (m) return m[1];
  if (/expired|sso|mfa|token/i.test(String((e && e.stderr) || ''))) return `credentials expired or missing (run ${awsProfile.renewHint(PROFILE)})`;
  if (e && e.code === 'ENOENT') return 'aws CLI not found';
  return `exit ${e && typeof e.code === 'number' ? e.code : '?'}`;
}

async function aws(args) {
  try {
    const { stdout } = await run('aws', [...args, '--profile', PROFILE, '--region', REGION, '--output', 'json'],
      { timeout: CLI_TIMEOUT_MS, maxBuffer: 16 * 1024 * 1024 });
    return stdout;
  } catch (e) {
    throw new Error(`aws ${args.slice(0, 2).join(' ')} failed: ${awsErrorCode(e)}`);
  }
}

let bucketName = null;
async function bucket() {
  if (!bucketName) {
    const account = String(JSON.parse(await aws(['sts', 'get-caller-identity'])).Account || '');
    if (!/^\d{12}$/.test(account)) throw new Error('sts get-caller-identity returned no account');
    bucketName = `${BUCKET_PREFIX}${account}`;
  }
  return bucketName;
}

async function list(prefix) {
  const out = await aws(['s3api', 'list-objects-v2', '--bucket', await bucket(), '--prefix', prefix]);
  return ((out.trim() ? JSON.parse(out) : {}).Contents || [])
    .map((o) => ({ key: o.Key, lastModified: new Date(o.LastModified), size: o.Size }));
}

async function read(key) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'uat-mail-'));
  try {
    const file = path.join(dir, 'm.eml');
    await aws(['s3api', 'get-object', '--bucket', await bucket(), '--key', key, file]);
    return fs.readFileSync(file, 'utf8');
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

// ── MIME (just enough for a Cognito code mail) ──
function splitHeadBody(raw) {
  const m = /\r?\n\r?\n/.exec(raw);
  return m ? { head: raw.slice(0, m.index), body: raw.slice(m.index + m[0].length) } : { head: raw, body: '' };
}

function parseHeaders(head) {
  const h = new Map();
  for (const line of head.replace(/\r?\n[ \t]+/g, ' ').split(/\r?\n/)) {
    const i = line.indexOf(':');
    if (i <= 0) continue;
    const k = line.slice(0, i).trim().toLowerCase();
    h.set(k, [...(h.get(k) || []), line.slice(i + 1).trim()]);
  }
  return h;
}

function param(v, name) {
  const m = new RegExp(`(?:^|;)\\s*${name}\\s*=\\s*(?:"([^"]*)"|([^;\\s]+))`, 'i').exec(v);
  return m ? (m[1] !== undefined ? m[1] : m[2]) : undefined;
}

function decode(body, cte, charset) {
  const enc = (cte || '').toLowerCase();
  let buf;
  if (enc === 'base64') buf = Buffer.from(body.replace(/\s+/g, ''), 'base64');
  else if (enc === 'quoted-printable') {
    const soft = body.replace(/=\r?\n/g, '');
    const bytes = [];
    for (let i = 0; i < soft.length; i++) {
      if (soft[i] === '=' && /^[0-9A-Fa-f]{2}$/.test(soft.slice(i + 1, i + 3))) { bytes.push(parseInt(soft.slice(i + 1, i + 3), 16)); i += 2; } else bytes.push(...Buffer.from(soft[i], 'utf8'));
    }
    buf = Buffer.from(bytes);
  } else return body;
  const cs = (charset || 'utf-8').toLowerCase();
  return buf.toString(['iso-8859-1', 'latin1', 'us-ascii'].includes(cs) ? 'latin1' : 'utf8');
}

function htmlToText(html) {
  const ent = { nbsp: ' ', amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", '#39': "'" };
  return html.replace(/<(style|script|head)\b[\s\S]*?<\/\1>/gi, ' ')
    .replace(/<br\s*\/?>|<\/(p|div|tr|td|h\d|li)>/gi, '\n')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&(#\d+|#x[0-9a-f]+|[a-z]+);/gi, (w, e) => {
      const k = e.toLowerCase();
      if (k in ent) return ent[k];
      const cp = k.startsWith('#x') ? parseInt(k.slice(2), 16) : k.startsWith('#') ? parseInt(k.slice(1), 10) : NaN;
      return cp >= 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : w;
    })
    .replace(/[ \t ]+/g, ' ');
}

/** Decoded text bodies: plain parts first, HTML parts (as text, or as decoded HTML with keepHtml) after. */
function textBodies(raw, { keepHtml = false } = {}) {
  const plain = [];
  const html = [];
  const walk = (part, depth) => {
    if (depth > 8) return;
    const { head, body } = splitHeadBody(part);
    const h = parseHeaders(head);
    const ct = (h.get('content-type') || ['text/plain'])[0];
    const type = ct.split(';')[0].trim().toLowerCase();
    if (type.startsWith('multipart/')) {
      const b = param(ct, 'boundary');
      if (!b) return;
      for (const chunk of body.split(`--${b}`).slice(1)) {
        if (chunk.startsWith('--')) break;
        walk(chunk.replace(/^[ \t]*\r?\n/, ''), depth + 1);
      }
      return;
    }
    if (type === 'message/rfc822') { walk(body, depth + 1); return; }
    if (!type.startsWith('text/')) return;
    const text = decode(body, (h.get('content-transfer-encoding') || ['7bit'])[0], param(ct, 'charset'));
    if (type === 'text/html') html.push(keepHtml ? text : htmlToText(text)); else plain.push(text);
  };
  walk(raw, 0);
  return [...plain, ...html];
}

/** True when a recipient-carrying header of the top-level message names `address`. */
function isAddressedTo(raw, address) {
  const h = parseHeaders(splitHeadBody(raw).head);
  const needle = address.toLowerCase();
  return RECIPIENT_HEADERS.some((k) => (h.get(k) || []).some((v) => v.toLowerCase().includes(needle)));
}

/**
 * The 6-8 digit code in the bodies (never the headers): a number shortly after the word "code", else the single
 * distinct standalone 6-8 digit number (a # before it is a CSS colour). Null when ambiguous.
 */
function extractCode(raw) {
  const bodies = textBodies(raw);
  for (const t of bodies) {
    const m = /\bcode\b[^0-9]{0,80}?(?<![\d#])(\d{6,8})(?!\d)/i.exec(t);
    if (m) return m[1];
  }
  for (const t of bodies) {
    const all = new Set([...t.matchAll(/(?<![\d#\w])(\d{6,8})(?![\d\w])/g)].map((x) => x[1]));
    if (all.size === 1) return [...all][0];
  }
  return null;
}

/** The keys under `prefix` before the code is asked for (never read again). */
async function baseline(prefix) {
  return new Set((await list(prefix)).map((o) => o.key));
}

/**
 * The invitation link of a studio / CRM invitation mail (AA-Partner sends https://<partner host>/join?t=<43-char token>),
 * from the decoded bodies (quoted-printable soft breaks and =3D undone), or null. The link is a live credential: never
 * logged, printed or written.
 */
function extractInviteLink(raw) {
  // The HTML part is kept as HTML: the link may sit in an href only (the visible text is "Open invitation").
  for (const t of textBodies(raw, { keepHtml: true })) {
    const m = /(https:\/\/[^\s"'<>]+\/join\?t=[A-Za-z0-9_-]{43})(?![A-Za-z0-9_-])/.exec(t);
    if (m) return m[1];
  }
  return null;
}

// The only addresses SES accepts for the sub-domain (receipt rules e2e-cognito -> inbound/ and e2e-cognito-admin ->
// inbound-admin/, AA-CIS-Infra accounts/aa365/e2e_mailbox.tf and tools/identity/crm_e2e_users.json). Anything else bounces,
// so a wait on it can only time out (S310: a sign-up with a time-stamped address waited 3 minutes for a code that SES had
// refused; S313 lesson 122). A new E2E identity is added to the Terraform rule first, then here.
const E2E_DOMAIN = 'e2e-mail.lumiguides.it.com';
const ACCEPTED = {
  'inbound/': ['e2e', 'e2e-booking', 'e2e-test-traveller', 'e2e-test-traveller-2', 'e2e-test-traveller-3',
    'e2e-test-studio-viewer', 'e2e-test-studio-editor',
    ...['sen-vang-owner', 'sen-vang-agent', 'sen-vang-assistant', 'southern-cross-owner', 'southern-cross-agent',
      'harbour-lights-owner', 'harbour-lights-assistant', 'lt-agent', 'pilot-rehearsal-01-owner',
      'pilot-rehearsal-01-agent'].map((u) => `e2e-test-crm-${u}`)],
  'inbound-admin/': ['e2e-cis-admin', 'e2e-crm-staff', 'e2e-cis-cs', 'e2e-booking-staff', 'e2e-booking-maker',
    'e2e-booking-checker', 'e2e-booking-pricing-checker', 'e2e-cis-content-lead', 'e2e-custom-maker', 'e2e-owner',
    'e2e-cis-content', // AA-1429 A10i: the Content Team (Infra e2e_mail_content_team_recipient)
    'e2e-business-owner'], // AA-1110 A10j: the E2E business owner (Infra e2e_mail_business_owner_recipient)
};

/** Throws at once for an address (or an address / prefix pair) no mail can arrive for. */
function assertAccepted(recipient, prefix) {
  const [local, domain] = String(recipient || '').trim().toLowerCase().split('@');
  if (domain !== E2E_DOMAIN) throw new Error(`${recipient} is not an ${E2E_DOMAIN} address: no mail to it reaches the test mailbox`);
  const home = Object.keys(ACCEPTED).find((p) => ACCEPTED[p].includes(local));
  if (!home) {
    throw new Error(`${recipient}: SES bounces mail to it (not in the e2e-cognito receipt rules, AA-CIS-Infra e2e_mailbox.tf); `
      + 'use a listed E2E identity, never a generated address');
  }
  if (prefix !== home) throw new Error(`${recipient}: its mail lands under ${home}, not ${prefix}`);
}

/**
 * Poll `prefix` until a NEW message (not in `before`, written after `since`) to `recipient` yields `extract(raw)`.
 * Hard cap `timeoutMs`. The error never carries mail content.
 */
async function waitForMail({ recipient, prefix, before, since, timeoutMs, extract, what }) {
  assertAccepted(recipient, prefix);
  const deadline = Date.now() + timeoutMs;
  const notBefore = since.getTime() - CLOCK_SKEW_MS;
  const checked = new Set(before);
  let lastError = '';
  while (Date.now() < deadline) {
    try {
      const fresh = (await list(prefix))
        .filter((o) => !checked.has(o.key) && o.lastModified.getTime() >= notBefore && o.size <= MAX_BYTES)
        .sort((a, b) => b.lastModified - a.lastModified);
      for (const o of fresh) {
        const raw = await read(o.key);
        checked.add(o.key);
        if (!isAddressedTo(raw, recipient)) continue;
        const hit = extract(raw);
        if (hit) return hit;
      }
      lastError = '';
    } catch (e) {
      lastError = String(e.message || e);
    }
    await new Promise((r) => setTimeout(r, Math.min(POLL_MS, Math.max(0, deadline - Date.now()))));
  }
  throw new Error(`no ${what} for ${recipient} under ${prefix} within ${Math.round(timeoutMs / 1000)} s${lastError ? ` (${lastError})` : ''}`);
}

/** The sign-in code of a NEW mail to `recipient` (default cap 90 s). */
function waitForCode({ recipient, prefix, before, since, timeoutMs = 90_000 }) {
  return waitForMail({ recipient, prefix, before, since, timeoutMs, extract: extractCode, what: 'sign-in code' });
}

/** The invitation link of a NEW mail to `recipient` (default cap 3 min). `before` may be an empty Set with `since`. */
function waitForInviteLink({ recipient, prefix = 'inbound/', before = new Set(), since, timeoutMs = 180_000 }) {
  return waitForMail({ recipient, prefix, before, since, timeoutMs, extract: extractInviteLink, what: 'invitation link' });
}

module.exports = { assertAccepted, baseline, waitForCode, waitForInviteLink, waitForMail, extractCode, extractInviteLink, isAddressedTo, textBodies,
  parseHeaders, splitHeadBody, awsErrorCode };
