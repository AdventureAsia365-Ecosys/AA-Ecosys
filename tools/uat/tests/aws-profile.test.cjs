'use strict';
// AA-1004 (S305): the UAT tools' AWS profile (UAT_AWS_PROFILE > AA_AWS_PROFILE > aa365-sso) and the renew hint per
// profile kind. Invented config text only; no AWS call, no real config file read.
const test = require('node:test');
const assert = require('node:assert');
const { awsProfile, ssoSessionOf, renewHint, profileSection } = require('../lib/aws-profile.cjs');

const CONFIG = [
  '[sso-session example-sso]',
  'sso_start_url = https://example.invalid/start',
  '[profile team-sso]',
  'sso_session = example-sso',
  'sso_account_id = 111122223333',
  '[profile legacy-sso]',
  'sso_start_url = https://example.invalid/start',
  '[profile team-mfa]',
  'role_arn = arn:aws:iam::111122223333:role/example-admin',
  'mfa_serial = arn:aws:iam::111122223333:mfa/example',
  '[default]',
  'region = us-west-1',
].join('\n');

test('default is the Identity Center profile', () => {
  assert.strictEqual(awsProfile({}), 'aa365-sso');
  assert.strictEqual(awsProfile({ UAT_AWS_PROFILE: '  ', AA_AWS_PROFILE: '' }), 'aa365-sso');
});

test('UAT_AWS_PROFILE wins over AA_AWS_PROFILE', () => {
  assert.strictEqual(awsProfile({ AA_AWS_PROFILE: 'team-mfa' }), 'team-mfa');
  assert.strictEqual(awsProfile({ UAT_AWS_PROFILE: 'legacy-sso', AA_AWS_PROFILE: 'team-mfa' }), 'legacy-sso');
});

test('profile kind comes from the config', () => {
  assert.strictEqual(ssoSessionOf('team-sso', CONFIG), 'example-sso');
  assert.strictEqual(ssoSessionOf('legacy-sso', CONFIG), '');
  assert.strictEqual(ssoSessionOf('team-mfa', CONFIG), null);
  assert.deepStrictEqual(profileSection(CONFIG, 'default'), { region: 'us-west-1' });
  // Missing from the config: SSO only when the name says so (CI and tests have no config).
  assert.strictEqual(ssoSessionOf('aa365-sso', ''), 'aa-mgmt-sso');
  assert.strictEqual(ssoSessionOf('aa365-admin', ''), null);
});

test('renew hint names the right command', () => {
  assert.strictEqual(renewHint('team-sso', CONFIG), 'aws sso login --sso-session example-sso --no-browser');
  assert.strictEqual(renewHint('legacy-sso', CONFIG), 'aws sso login --profile legacy-sso --no-browser');
  assert.strictEqual(renewHint('team-mfa', CONFIG), 'aws sts get-caller-identity --profile team-mfa and enter the MFA code');
});

test('the UAT tools read the profile through the helper', () => {
  const fs = require('fs');
  const path = require('path');
  for (const rel of ['lib/mailbox.cjs', 'lib/crm-signin.cjs', 'tp-lead-proof.cjs']) {
    const text = fs.readFileSync(path.join(__dirname, '..', rel), 'utf8');
    assert.ok(!text.includes("'aa365-admin'"), rel);
    assert.match(text, /awsProfile\(\)/, rel);
  }
});
