---
id: OPS-08-s298-session
title: "S298 session evidence (29/11/2026)"
description: "Index of the S298 session-close evidence: live state snapshot, ops calendar checks, AA-873 trial counts, commercial site screenshots and the Jira drafts."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-29
review_every_days: 30
related: [OPS-08-s298-state-snapshot, AA-1004, AA-1061, AA-1186, AA-1187, AA-1192, AA-1194, AA-873]
---

# S298 session evidence, 29/11/2026

Session log: [`docs/sessions/2026-11-29-S298-billing-transfer-b2c-drop-sales-site.md`](../../sessions/2026-11-29-S298-billing-transfer-b2c-drop-sales-site.md).
The LLM failover drill (AA-1194) has its own folder: [`../2026-11-29-S298-llm-failover-drill/`](../2026-11-29-S298-llm-failover-drill/README.md).

| File | Content |
|---|---|
| [`state-snapshot.md`](state-snapshot.md) | Live state at the close: ECS revisions and builds, health and readiness, migrations, TripPlanner Lambdas, commercial site, repo heads, open PR counts, what is left on or off |
| [`ops-checks.md`](ops-checks.md) | Ops calendar lines closed in the session: OC-070 (scheduled CRM E2E), OC-060 (AA-873 trial counts and auto-off), OC-061 (weekly Prowler run and Critical triage) |
| [`aa873-trial-counts.txt`](aa873-trial-counts.txt) | Finding counts exported from the Security Hub, Inspector and Macie trial before the auto-off |
| [`website/`](website/) | Commercial site slice 1 (static v1): desktop and mobile, light and dark |
| [`website-v2/`](website-v2/) | Commercial site v2 (approved Mockup D) on `partners.lumiguides.it.com`: desktop and mobile, light and dark |
| [`jira-drafts.md`](jira-drafts.md) | Jira progress drafts for the tech lead to approve before posting |
