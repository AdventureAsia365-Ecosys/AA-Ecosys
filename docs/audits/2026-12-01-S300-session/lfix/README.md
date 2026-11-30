---
id: OPS-08-s300-lfix
title: "S300 lane lfix: cost notes, UI observations O2 / O7 / O9, AA-1183 check"
description: "What the S300 fix lane changed and checked on 01/12/2026: API Gateway detailed metrics off, wrong cost notes corrected, three S299 UI observations, and the AA-1183 secrets register follow-up."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 30
related: [AA-1004, AA-1197, AA-1189, AA-855, AA-1183]
---

# S300 lane lfix (01/12/2026)

## 1. Cost (S299 acc2 cost history)

- AA-CIS-Infra: `metrics_enabled` of the CIS REST API stage defaults (and the optional `/content` GET override) now
  follows a new `enable_detailed_metrics` variable, default `false`; execution logging stays on. Before, it followed
  the AA-272 logging flag. About 9.6 USD a month, and the line no longer grows with each route.
- Nothing reads per-method metrics: no alarm uses `AWS/ApiGateway` (the CIS 5xx alarm reads ALB metrics), there are
  no dashboards since S263, and the CIS ops pages read only the free `ApiName` + `Stage` metrics.
- Wrong cost notes corrected: `image-scan.yml` (no data-transfer-out free tier on this account), ECR lifecycle comment
  and AA-869 notes (measured 27–48 GB, not ~13 GB), RDS backup comment and ADR 0019 d16 (about 3.9 USD a month, not
  "under 1 USD"), S248 report line 100 (first task on-demand, not all Spot), S294 report ("renewal" was a new test
  domain).

## 2. UI observations

- O7 (`/plan-ended` "open again"): already fixed by AA-Partner #423 and live (CRM web image `f24c0ce0`); only the
  stale comment in `e2e/visual/pages.ts` was corrected.
- O9 (forecast footnote): CIS Spend › Forecast footnote now names Platform › Settings, AWS budget per account.
- O2 (no studio viewer): new UAT identity `studio-viewer` (the rehearsal agency's E2E agent person, with a Content studio
  viewer membership on that agency), role checked as viewer at sign-in, dry-run scenario PRT-15 (AA prices, no access).
  `studio` stays the Atlas & Hearth owner (the AA-Partner portal smoke needs it). Live invite + accept steps in
  `docs/implementation-notes/S300-studio-viewer.md`.

## 3. AA-1183

- `python3 -m unittest discover -s tools/security -p 'test_*.py'`: 186 tests OK, including the `rds!db-<id>` placeholder
  cases of the rotation check and the register (S298).
- `secrets_register.py validate`: 216 rows, 0 errors.
- Scheduled run 46432850817 (30/11): 175 rows, every source ok (AWS, six GitHub repos, RDAP), 2 red, 0 amber; the
  RDS-managed master matched its placeholder row (no "unregistered" finding). Open issues: the two agent-machine tokens
  with `last_rotated: unknown` (#1087, #1088), real findings.
- `sec_alert_check.py` (read-only `test-event-pattern` on the live rules): the 15 ACM expiry checks pass in both rules
  (us-west-1 rule and the us-east-1 forward rule). A real `aws.acm` event cannot be put by a caller (reserved source).
- Left, not agent-doable: the tech lead deletes the old App private key (2026-10-22); the two local tokens get a
  rotation date or are rotated; after 05/12 the `aa-cis/dev/rds` row flips to deleted once Secrets Manager removed it.
