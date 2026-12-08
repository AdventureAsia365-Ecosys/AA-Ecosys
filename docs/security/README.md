---
id: SEC-05-index
title: Security docs index
description: Index of the security pages and of the access-review records kept in docs/audits; start here for any security question.
type: reference
status: draft
owner: nghiep
audience: [engineer, devops, cto, cio, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-17
review_every_days: 90
related: [SEC-01, SEC-02, SEC-03, SEC-05, SEC-06, SEC-07, SEC-08]
---

# Security docs index

Security pages live in this root repo, never in an app repo (SEC-06, D-25). The root repo is public until the coding
phase ends (ADR 0014 amendment), so these pages name controls and issues but hold no exploitable detail (no step-by-step
privilege path, no open finding before its fix). They are not synced to the admin docs page unless the tech lead
decides who may read them there (N-3).

| ID | Page | What it answers |
|---|---|---|
| SEC-01 | [Security baseline](baseline.md) | Which controls exist, their live status, evidence and open issue |
| SEC-02 | `secrets-register.md` / `.yaml` (AA-878) | Every secret: owner, readers, rotation class |
| SEC-03 | [Vulnerability management](vulnerability-management.md) | Triage rule (KEV, EPSS, CVSS v4.0) and fix times, exception register `vuln-exceptions.toml`, monthly triage records ([2026-11](triage/2026-11.md)) |
| SEC-04 | [Compliance and privacy register](../legal/register.md) (draft, AA-886), with the [retention log](../legal/retention-log.md), [DPA template](../legal/dpa-template.md), [DSAR and erasure runbook](../legal/dsar-erasure-runbook.md), [readiness packet](../legal/readiness-packet.md) and [consent check](../legal/consent-capture-query.md) | Processing activities, sub-processors, retention runs, data-subject requests |
| SEC-05 | [Access register (key-holders)](access-register.md) (template, AA-1110) | Who holds the GitHub organization, each AWS account, the domains and break-glass, with the second key-holder, registrar ownership and auto-renew |
| SEC-06 | [Where a page may live](../STYLE.md#where-a-page-may-live-sec-06) | What may go into the public app repos |
| SEC-07 | [GitHub Apps for agents and bots](github-apps.md) (draft, AA-901) | How the `aa-agent` and `aa-ci-bot` Apps are created, installed, keyed, rotated and stopped |
| SEC-08 | [ASVS 5.0 L1 self-assessments (2026-12)](asvs-l1-2026-12.md) (draft, AA-1276): [CIS admin](asvs-l1-cis-admin-2026-12.md), [Booking](asvs-l1-booking-2026-12.md) | Each ASVS Level 1 requirement per app: pass / fail / n.a., evidence, follow-ups (the CRM and Trip Planner first round: AA-1166) |
| SEC-08-staff-sign-in | [Staff sign-in protections](staff-sign-in-protections.md) (draft, AA-1276), part of SEC-08 | What protects the WORKFORCE staff sign-in against credential stuffing, password guessing and malicious lockout |

## Access reviews (SEC-05)

Quarterly, in the first session of each quarter (DM-8.10). Each review is a dated folder
`docs/audits/<date>-S<nnn>-access-review/` with its evidence; this page only lists them.

| Quarter | Record | Notes |
|---|---|---|
| 2026-Q4 | [2026-10-20-S245-access-review](../audits/2026-10-20-S245-access-review/README.md) | First review (AA-878), 20/10/2026: 15 findings (F-1…F-15), 2 questions for the tech lead. Next: first session of 2027-Q1 (cadence AA-838) |
| 2026-Q4 (re-run) | [2026-11-17-S283-access-review](../audits/2026-11-17-S283-access-review/README.md) | Pre-pilot re-run (AA-1111, S282 audit R25), 17/11/2026: 24 findings (F-01…F-24), first live IAM and DB-reach measurement; S245 F-1, F-2, F-5, F-6, F-7, F-9, F-11, F-13 closed (F-8, F-10 in part); 3 questions for the tech lead. Next: first session of 2027-Q1 |
