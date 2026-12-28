---
id: SEC-05-access-register
title: Access register (key-holders)
description: Who holds each account that can stop or recover the platform - GitHub organization, AWS accounts, domain registrar, break-glass - with the narrow backup role of the business owner, registrar ownership and auto-renew, by role.
type: reference
status: draft
owner: nghiep
audience: [cto, owner, devops, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-29
review_every_days: 90
related: [SEC-05-index, SEC-02, SEC-01, OPS-01-no-agent, OPS-03-tabletop, OPS-10, AA-1110]
---

# Access register (key-holders)

One person, the tech lead, holds every access that can stop, recover or pay for the platform. This register lists each
of those accounts and who holds it, **by role**. It holds no password, no recovery code, no account ID and no personal
e-mail address: account IDs live only in the account map in [onboarding](../onboarding.md#account-map), and secrets only
in Secrets Manager or the holder's password manager.

> [!IMPORTANT]
> There is **no second key-holder** today (tech lead decision, 17/12/2026). The business owner is a **backup person with
> a narrow role**: they receive the "system down" mail and can add, lock and unlock staff accounts. They hold none of
> the GitHub, AWS, registrar or break-glass accounts below. Until somebody does, losing the tech lead's access means
> losing the platform's; that single-key-holder risk (R01) is to be accepted and signed in the risk register
> (AA-1166) and is not closed by the narrow role.

Review: with the quarterly access review ([security index](README.md#access-reviews-sec-05)) and after any change of
holder. A row is "tested" only when the person signed in and did the check themselves, with the date and the evidence
folder. The step-by-step test for a full second key-holder, should one be named, is the
[second key-holder checklist](second-key-holder-checklist.md).

## How to fill a row

- **Primary / second key-holder**: a role ("tech lead", "business owner", "engineer on duty"), never a name.
- **How held**: the kind of access (organization owner, Identity Center permission set, registrar account owner,
  sealed break-glass secret), not the credential.
- **MFA**: the factor kind (TOTP app, hardware key); "none" is a finding.
- **Tested**: the date the second key-holder last used it, and `docs/audits/<date>-S<nnn>-<slug>/`.
- **Status**: `not held` (nobody but the primary), `granted` (set up, not tested by that person), `tested`.

## Backup role of the business owner

| Right | How held | MFA | Proof check | Tested | Status |
|---|---|---|---|---|---|
| Add staff with ordinary roles; lock and unlock staff in the CIS admin. They may lock an administrator who is not a platform owner; only a platform owner brings that person back ([ADR 0006a](../adr/0006a-identity-phase1-amendments.md), A16) | the Business owner role in the CIS staff directory, their own staff login | TOTP | locks and unlocks a test account on Dev | 2026-12-28 with the Dev test account of this role ([evidence](../audits/2026-12-28-S326-session/state-snapshot.md)); not yet by the business owner | granted |
| Receives the page alerts ("system down") by mail | a recipient under **Alerts › Recipients** in the CIS admin | - | a test mail arrives | - | not held |

## Code and delivery

| Asset | Primary key-holder | Second key-holder | How held | MFA | Proof check | Tested | Status |
|---|---|---|---|---|---|---|---|
| GitHub organization `AdventureAsia365-Ecosys` | tech lead | none | organization owner | TOTP | opens organization **Settings**, sees **Member privileges** | - | not held |
| GitHub App `aa-agent` and `aa-ecosys-ci-bot` keys ([GitHub Apps](github-apps.md)) | tech lead | none | App settings in the organization | as above | opens the App settings page; does not create a key | - | not held |

## AWS

| Asset | Primary key-holder | Second key-holder | How held | MFA | Proof check | Tested | Status |
|---|---|---|---|---|---|---|---|
| Management account (`aa-management`): organization, Identity Center, billing | tech lead | none | Identity Center user with the admin permission set; root e-mail on a company mailbox | TOTP | signs in to the access portal, opens Billing | - | not held |
| acc2 (Dev workloads) | tech lead | none | Identity Center permission set into acc2, or the admin role with MFA | TOTP | `aws sts get-caller-identity` returns acc2 | - | not held |
| LLM account(s) (Bedrock) | tech lead | none | Identity Center or the account's own admin role | TOTP | `aws sts get-caller-identity` returns that account | - | not held |
| Root user of each account | tech lead | none | root e-mail mailbox access + root MFA device | hardware key or TOTP | knows where the root MFA device is; does not sign in as root | - | not held |

## Domains

| Domain | Registrar | Account owner (role) | Second key-holder | Auto-renew | Registrar lock | Expiry (date) | Tested | Status |
|---|---|---|---|---|---|---|---|---|
| `lumiguides.it.com` (Dev hostnames; DNS in Route 53) | Namecheap | tech lead | none | on / off (check) | on / off (check) | yyyy-mm-dd | - | to fill |
| `adventure.asia` (company site and mail; DNS outside AWS) | to confirm | business owner | tech lead | to confirm | to confirm | yyyy-mm-dd | - | to fill |

Ownership rule: a production domain is registered to the company account, not a personal one, with auto-renew on and a
payment card that does not expire before the renewal date.

## Break-glass

| Asset | Primary key-holder | Second key-holder | How held | Proof check | Tested | Status |
|---|---|---|---|---|---|---|
| Cognito break-glass admin ([break-glass](../ops/runbooks/break-glass.md), path A) | tech lead | none | password + TOTP in the break-glass secret; only the MFA admin role can read it, and every read alerts | runs the break-glass sign-in on Dev with the tech lead watching, then the password is rotated | - | not held |
| RDS master login (path B) | tech lead | none | Secrets Manager, master use is break-glass only | - | - | not held |

## Gaps to close

- The business owner is not yet a recipient of the page alerts, and has not yet locked and unlocked a test
  account themselves (AA-1110).
- R01, the single key-holder, is not yet signed as an accepted risk (AA-1166).
- The registrar rows miss their auto-renew, lock and expiry values.

Record the evidence of each test in the dated audit folder and change the row in the same root PR.
