'use strict';
// AA-1004 (S305): the acc2 AWS profile of the UAT tools and the one command that renews its session.
// Order: UAT_AWS_PROFILE > AA_AWS_PROFILE > aa365-sso (Identity Center, permission set AA-Admin; the tech lead's daily
// profile). aa365-admin (IAM user + MFA) still works as an override, it is the fallback.
// Same rules as tools/github/ship_common.py (aws_profile, sso_session_of, renew_hint): the kind of a profile comes from
// the CLI config (AWS_CONFIG_FILE, default ~/.aws/config): sso_session -> that session, sso_start_url -> legacy SSO,
// anything else -> MFA. A profile missing from the config counts as SSO when its name ends in "-sso".
// Reads only the config file (no credential, no cache file).

const fs = require('fs');
const os = require('os');
const path = require('path');

const DEFAULT_PROFILE = 'aa365-sso';
const DEFAULT_SSO_SESSION = 'aa-mgmt-sso';

function awsProfile(env = process.env) {
  for (const name of ['UAT_AWS_PROFILE', 'AA_AWS_PROFILE']) {
    const v = String(env[name] || '').trim();
    if (v) return v;
  }
  return DEFAULT_PROFILE;
}

/** Key/value pairs of [profile <name>] (or [<name>]) in an AWS CLI config text; null when the section is absent. */
function profileSection(text, profile) {
  let current = null;
  let found = null;
  for (const raw of String(text || '').split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#') || line.startsWith(';')) continue;
    const head = line.match(/^\[(.+)\]$/);
    if (head) {
      const name = head[1].trim();
      current = (name === `profile ${profile}` || name === profile) ? {} : null;
      if (current) found = current;
      continue;
    }
    const kv = line.match(/^([^=]+?)\s*=\s*(.*)$/);
    if (current && kv) current[kv[1].trim()] = kv[2].trim();
  }
  return found;
}

function readConfig(env = process.env) {
  const file = env.AWS_CONFIG_FILE || path.join(os.homedir(), '.aws', 'config');
  try {
    return fs.readFileSync(file, 'utf8');
  } catch {
    return '';
  }
}

/** The sso-session of an Identity Center profile ('' for a legacy sso_start_url profile); null for any other. */
function ssoSessionOf(profile, configText) {
  const sec = profileSection(configText, profile);
  if (!sec) return profile.endsWith('-sso') ? DEFAULT_SSO_SESSION : null;
  if (sec.sso_session) return sec.sso_session;
  if (sec.sso_start_url) return '';
  return null;
}

/** The one command the tech lead runs when the session of <profile> is over. */
function renewHint(profile, configText = readConfig()) {
  const session = ssoSessionOf(profile, configText);
  if (session === null) return `aws sts get-caller-identity --profile ${profile} and enter the MFA code`;
  if (session) return `aws sso login --sso-session ${session} --no-browser`;
  return `aws sso login --profile ${profile} --no-browser`;
}

module.exports = { DEFAULT_PROFILE, DEFAULT_SSO_SESSION, awsProfile, profileSection, ssoSessionOf, renewHint };
