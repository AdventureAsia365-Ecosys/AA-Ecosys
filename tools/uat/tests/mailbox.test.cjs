// node --test tools/uat/tests/mailbox.test.cjs   (no AWS call: a refused recipient throws before the first read)
'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const mailbox = require('../lib/mailbox.cjs');

const wait = (recipient, prefix) => mailbox.waitForMail({ recipient, prefix, before: new Set(), since: new Date(),
  timeoutMs: 60_000, extract: () => null, what: 'sign-in code' });

test('a generated address is refused at once, not waited for (S313 lesson 122)', async () => {
  const started = Date.now();
  await assert.rejects(wait('e2e-test-crm-aa1399-1734000000@e2e-mail.lumiguides.it.com', 'inbound/'), /SES bounces mail to it/);
  await assert.rejects(mailbox.waitForCode({ recipient: 'someone@example.invalid', prefix: 'inbound/', before: new Set(),
    since: new Date() }), /not an e2e-mail/);
  assert.ok(Date.now() - started < 5_000);
});

test('every identity of signin.cjs is accepted under its own prefix', () => {
  const fs = require('node:fs');
  const path = require('node:path');
  const text = fs.readFileSync(path.join(__dirname, '../lib/signin.cjs'), 'utf8');
  const pairs = [...text.matchAll(/email: '([^']+@e2e-mail[^']+)', prefix: '([^']+)'/g)];
  assert.ok(pairs.length >= 8, `${pairs.length} identities read`);
  for (const [, email, prefix] of pairs) assert.doesNotThrow(() => mailbox.assertAccepted(email, prefix), email);
  assert.doesNotThrow(() => mailbox.assertAccepted('E2E-Crm-Staff@e2e-mail.lumiguides.it.com', 'inbound-admin/'));
  assert.throws(() => mailbox.assertAccepted('e2e-crm-staff@e2e-mail.lumiguides.it.com', 'inbound/'), /lands under inbound-admin/);
});
