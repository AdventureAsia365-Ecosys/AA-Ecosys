---
id: ARCH-08
title: "AA_Ecosys data standards"
description: "Index, golden rules, version and changelog of the binding data standards (Parts A, B and C) for the shared PostgreSQL RDS and every app that uses it."
type: reference
status: active
owner: nghiep
audience: [engineer, devops, cto, cio, agent]
applies_to: [ecosystem, aa-cis-dev-db]
last_reviewed: 2026-12-10
review_every_days: 90
related: [ARCH-08-engineering, ARCH-08-data-management, ARCH-08-scaling, ARCH-08-schema-ownership, ARCH-01, docs/adr/0008-new-app-integration-and-data-platform-rules.md]
---

# AA_Ecosys data standards

**Version 1.28** · S310 · 10/12/2026 · **v1.0 and v1.1 approved by the tech lead** (v1.0: S237 data-architecture review,
every recommendation approved, decisions E1–E11; v1.1: S243 N-1; v1.2: X1 close-out, the tech lead approves its root PR; v1.3:
partner CRM, classes and windows approved in S246 decision D6, the tech lead approves its root PR; v1.4: tour liveness rule
of ADR 0015, whose answers Q1–Q10 the tech lead decided in S248, root PR merged under DM-11.5 (dev phase); v1.5: enforcement
facts only (AA-853), no rule change, root PR under DM-11.5; v1.6: facts only from the first capacity review (AA-838), root PR
under DM-11.5; v1.7: the capacity review decisions D1–D13, approved by the tech lead in S256; v1.8: the C7.2c / C7.2d amendments of ADR 0012, accepted by the tech lead in S257; v1.9: the C7.2a / C7.2c / DM-9.6 amendments of ADR 0018, accepted by the tech lead in S262; v1.10: the DM-10.4 amendment of ADR 0009 decision 8, accepted by the tech lead on 31/10/2026; v1.11: the S263 alert diet (C4.1, C6, Part B §7), approved by the tech lead in S263; v1.12: the MIG-4 / DM-11.2 Dev exception of ADR 0017a, asked for by the tech lead in S263; v1.13: the DM-10.4 federated ledger read of ADR 0009 decision 8, decided by the tech lead in S263 (T-14); v1.14: facts only (AA-1104), root PR under DM-11.5; v1.15: the retention windows still marked "proposed" in Part B §7, approved by the tech lead on the S283 decision page, and the DM-7.3 archive format as built; v1.16: enforcement facts only (AA-1112), root PR under DM-11.5; v1.17: the S300 capacity review decisions D1 (C4.1) and D7 and the first live runs of the ops retention kinds (Part B §7), approved by the tech lead on 01/12/2026; v1.18: the backup ceiling of the erasure promise (DM-9.7, Part B §7 backup rows), AA-1265, approved by the tech lead with its root PR (DM-7.5); v1.19: C4.2a `pg_stat_statements.max` 20,000, scope item 3 of AA-1267 (ecosystem audit S300 risk #3, a tech lead decision), root PR under DM-11.5; v1.20: DM-6.11 and Part B §6.1, the B2B data filter policy, a tech lead decision of S305, root PR under DM-11.5; v1.21: the DM-6.11 voucher exception narrowed to the place of service, root ADR 0024 decision 13 accepted by the tech lead in S305, root PR under DM-11.5; v1.22: DM-11.5 names the risky-PR reviewer without the retired Kiro reviewer, a tech lead decision of S309, root PR under DM-11.5; v1.23: the DM-7.1 row of the cross-region RDS copies (14 days) and the DM-9.3 drill of the copy, tech lead decision S309 D7 (AA-1269), root PR under DM-11.5; see the changelog below) · Host ADR:
[ADR 0008 — New-app integration and data platform rules](../../adr/0008-new-app-integration-and-data-platform-rules.md)
(accepted 15/10/2026), with [ADR 0003a — one job table per owner](../../adr/0003a-per-owner-job-tables.md).

## Purpose

Binding rules for designing, changing, operating and scaling data on the shared PostgreSQL 15 RDS
(`aa-cis-dev-db`, acc2, us-west-1; account IDs: the account map in [onboarding](../../onboarding.md)) that
AA-CIS-App, AA-TripPlanner-Web, AA-Booking and AA-Partner (the partner CRM) share, so that:

- every schema has one owner in fact (permissions), not only in convention;
- one app's bug, burst or migration cannot take the other apps down or read their data;
- a new app joins through one gate and one playbook (the first one through it was the partner CRM, AA-Partner, AA-821);
- each scale step is taken on a measured trigger, cheapest lever first.

## Scope

- **Who:** anyone, human or agent (Claude Code and its subagents), who writes a table, migration, policy, grant,
  view, contract, query, pool setting, retention job or RDS/Terraform change in any AA_Ecosys repo.
- **What:** new and changed objects. Existing names stay; legacy objects that break a rule are listed
  once in [Part A §9](01-engineering.md#9-grandfathered-exceptions), each with the roadmap item that
  retires it. New code never copies a grandfathered pattern.
- **Where:** Dev today; the prod instance (in its own account `aa-prod`, ADR 0018; roadmap L9) inherits the same rules plus the
  prod rows of Part B §9 and Part C §C7.2.

## The three parts

| Part | File | Owns (single home of these rules and numbers) |
|---|---|---|
| A — Engineering | [`01-engineering.md`](01-engineering.md) | Naming and types (NAM), keys (KEY), migrations and the runner defaults (MIG), roles/grants/RLS template (SEC), views and contracts (CON), queries and indexes (QRY), testing (TST), the PR review checklist (§8), grandfathered exceptions (§9) |
| B — Data management | [`02-data-management.md`](02-data-management.md) | Ownership and stewards (DM-1), entity source of truth and canonical patterns (DM-2), catalog, dead-table registry and glossary (DM-3), quality (DM-4), lineage (DM-5), **PII classes** (DM-6), **retention windows** (DM-7), access (DM-8), backup/DR targets (DM-9), cost (DM-10), change management and approvals (DM-11) |
| C — Operations and scaling | [`03-scaling.md`](03-scaling.md) | SLOs (C1), **connection budget, pool sizes, connection limits, timeouts** (C2), scale triggers (C3), **alarms and thresholds** (C4), maintenance and batched deletes (C5), job runner and deploy guard (C6), environments and prod blueprint (C7), capacity review (C8), scale-up runbooks (C9) |

**Precedence:** an accepted ADR wins over these parts; the parts win over skills, steering summaries
and session notes. Each number lives in one part; the others cite it. A conflict found anywhere is
fixed by PR in the same session and reported to the tech lead.

## How the standard is enforced

Keywords: **MUST / MUST NOT** = the reviewer blocks the PR (an exception needs the tech lead's written
approval in the PR and the session log); **SHOULD** = default, a deviation is explained in the PR;
**MAY** = allowed. Every rule names its enforcement:

| Layer | Exists today | To build (roadmap id, Linear) |
|---|---|---|
| **CI** | Migration Copy Guard (`infra/AA-CIS-Infra/db/check_migration_copies.py`); DB Migrate exit 3 when a file did not register (`db/run_migration.py`); Booking migration guard (`apps/AA-Booking/backend/tests/migration_guard.py`); CIS and Booking migration replay on `postgres:15`; CIS RLS tests (`test_007_rls_isolation.py`, `test_tenant_rls.py`, `test_aa679_catalog_views.py`); CIS gateway seam test (`tests/unit/test_aa685_no_raw_model_calls.py`); CIS deploy job guard on `shared.job`; job-table template comparison (CIS + Booking) and the Booking deploy guard by GitHub OIDC (X6, AA-751, S240–S241); DB Migrate idle check on every `<schema>.job` (exit 7); DM-6.1 class lint on migration copies and the DM-7.1 retention-row check in the Migration Copy Guard (`db/check_migration_files.py`, `db/check_retention_rows.py`; `crm` tables since AA-929, every owner's new tables since AA-1112); MIG-6 ownership lint in the Migration Copy Guard (`db/check_migration_ownership.py`, AA-853, static: function bodies and dynamic SQL not read); MIG-5 drift report in DB Schema Dump (replay of every migration vs the live catalog, *Schema drift* section of the reference, AA-853, report only); runner defaults, `-- migrate:` headers, SQL lint and the destructive pre-apply snapshot (`db/run_migration.py`, N5); connection-budget check (`db/check_connection_budget.py`, workflow `connection-budget.yml`, N3, AA-824); RLS catalogue guard (`db/rls_catalogue_rules.py`, X2; findings in the schema reference; on the Dev dump its rule g allowlist also takes every contract grant of `owners.yaml`, `db/rls_grant_registry.py`, AA-1266) | MIG-5 drift gate that fails on unmanaged objects (after the AA-853 replay baseline and owner decisions); unique-number check (N5); grant allowlist against `owners.yaml` in the CIS CI replay (X2; the Dev dump uses it since AA-1266); consumer contract hash guard (X7, AA-826) |
| **Database** | `catalog_owner` + role-scoped policy pattern (CIS 225); `UNIQUE` idempotency keys; a `CONNECTION LIMIT` on every LOGIN role except the RDS master (N3, AA-824); NOLOGIN owner roles (`cis_owner`, `bk_owner`, `tp_owner`, `crm_owner`), runtime roles and `db_migrator`, defined in AA-CIS-Infra `db/migrations/roles/` (X1, done 19/10/2026) | — |
| **Alarm / in-app check** | Part C C4.1 RDS baseline in CloudWatch: connections > 60 % of `max_connections`, free storage, CPU (AA-824); in-app checks mailed on the alerts topic since the S263 alert diet (AA-1025): XID wraparound and per-role connections vs `CONNECTION LIMIT` (CIS ops sampler, AA-832), job backlog age and overdue jobs per owner (AA-751); per-app budgets (AA-828); account budget $250 | — |
| **Review** | the PR checklist in [Part A §8](01-engineering.md#8-review-checklist-for-any-pr-that-touches-sql) (copy into every PR that touches SQL); the new-app checklist (ADR 0008 / review §6.3, copy into the epic); the approval table in [Part B §11](02-data-management.md#11-change-management) | — |
| **Runbook** | DRY RUN for destructive work (`skill/aa-cis-schema/references/destructive-ops.md`); S3-mediated ECS exec; aa-ship job guard queries; aa817 isolation probe; PITR restore and single-schema restore runbooks (`docs/ops/runbooks/restore-rds-pitr.md`, `restore-schema.md`; drills 17/10 and 24/10/2026, X10, AA-829); CIS retention kinds that run as DRY RUN until a live run is approved (N4, AA-825); monthly capacity review (Part C C8; first run S255, AA-838) | — |

Until a *to build* control lands, the review checklist carries its check. The full map of rules to
roadmap items is [Part B §12](02-data-management.md#12-enforcement-still-to-build).

## Golden rules (one page)

1. **One instance per environment, one owner per schema, every schema liftable.** Only the owner repo
   migrates a schema and only the owner app writes its rows. (A §1–3, B DM-1.1, ADR 0008 d1)
2. **Schema changes only through D8:** migration-only PR → byte copy in Infra → Copy Guard → DB Migrate
   `check`/`apply` → code PR. Never DDL from a laptop, ECS exec or app start-up. Trust the generated
   schema reference; if an object is newer than its "Verified" line, introspect it live. (MIG-4, MIG-5)
3. **No foreign key between owners.** Cross-app references are indexed soft keys; a tour is
   `(source_system, source_id)`, never `tour_id`. (KEY-1–3, DM-2.2–2.3)
4. **Cross-app reads only through contract views** (`catalog.*`, a producer's `<schema>.v_<entity>`, or
   `<schema>.v_<event>_outbox`). New grants are `SELECT` on views only, per object, from the producer's
   migration; no default ACL to an app role; nothing to `PUBLIC`. (CON-1, SEC-3–5)
5. **Cross-app state changes only through outbox → pull job → inbox** with an idempotency key; writes
   into another app only through its HTTP API. (CON-7, DM-5.4)
6. **Contracts are versioned and append-only:** JSON Schema + registry row in the same PR as the view;
   additive = minor; breaking = a new major served in parallel ≥ 30 days. (CON-3–5)
7. **Every tenant table:** `tenant_id uuid NOT NULL`, ENABLE RLS, the one policy template
   (`app.tenant_id`, `NULLIF`, explicit `WITH CHECK`, `TO <runtime role>`); FORCE from day one for new
   apps, for CIS only after the role split (AA-817 D2). (SEC-6–9)
8. **The tenant context is set transaction-locally after a membership check;** a new app's tenant pool
   fails closed (503); no app sets the tenant GUC to read another owner's tables. (SEC-10, DM-8.4)
9. **Ownership is a permission:** NOLOGIN `<app>_owner`, LOGIN `<app>_app` with `CONNECTION LIMIT` and
   `application_name`, a separate `db_migrator` (in force for every app since X1, 19/10/2026);
   `aa_cis_admin` is break-glass only. Role attributes live in git, never by hand. (SEC-1, SEC-11,
   DM-8.1–8.2, ADR 0008 d6)
10. **The connection budget stays ≤ 75 % of `max_connections`** and lives in Part C C2.2; any PR that
    changes a pool, task count, Lambda concurrency or instance class updates it. Limits and reserved
    concurrency ship **before** the Lambda quota of 1000 is applied. (QRY-6, C2)
11. **Migrations are expand/contract, idempotent, self-registering and lock-safe:** wait ≥ 14 days
    before contract, `lock_timeout` / `statement_timeout` set, no down files, all job tables idle
    before `apply`; destructive work under DRY RUN with a snapshot. (MIG-2–14, C6.3b)
12. **Every log, event, outbox or job table ships with a retention row and a TTL index.** Owner-run,
    batched TTL jobs; archive to S3 (gzipped JSON Lines) before delete; never `VACUUM FULL`. Approved windows:
    `llm_call_log` 180 d + daily rollup, `tenant_api_usage` 90 d + monthly rollup, jobs succeeded 30 d /
    failed 90 d, outbox/inbox payload PII redacted after 90 d; the partner CRM rows of S246 D6 (v1.3); every other
    window of Part B §7, approved by the tech lead in S283 (v1.15). (NAM-15,
    DM-7, C5.4)
13. **`booking.customers` is the single customer master.** No parallel customer profile (a tenant CRM's
    travellers are the agency's own records, DM-6.8); PII columns tagged `pii:<class>`; payloads and logs
    carry ids, not personal details; no identifying data in prompts, Jev or LLM ledgers. (KEY-5, DM-6.1–6.4)
14. **Identity is Cognito `(iss, sub)`.** No password, OTP, session or clear-text token tables in a new
    schema; tokens are random and stored hashed. (NAM-13–14, DM-6.9, ADR 0006)
15. **One job table per owner** (`<schema>.job`) from the shared DDL template with the owner's kind
    prefix; no app enqueues into another owner's queue. (ADR 0003a, QRY-8, C6.1d)
16. **One canonical pattern per concept** — jobs, audit, notifications, places (`shared.destinations` +
    `geo.place_name`), photos (`catalog.v_*_photo`), countries (`shared.countries`); new objects never in
    `public`, no new CIS-private tables in `shared`. (DM-1.5, DM-2.4, NAM-2, KEY-9)
17. **Every paid call goes through its seam into its ledger** with `cost_usd` (LLM → gateway →
    `llm_call_log`; Jev → `decision_log`; DataForSEO → `dfs_call_log`; geocoder → `geo.geocode_call`);
    other apps read cost only through the rollup. (DM-10.4–10.5, CON-8)
18. **Queries are sargable and indexed, with `EXPLAIN (ANALYZE, BUFFERS)` in the PR;** no LLM, HTTP or
    S3 call inside a transaction or while holding a connection; never share one connection between
    concurrent tasks. (QRY-1–4, QRY-11)
19. **Scale only on a measured trigger, cheapest lever first** (query/index → retention → pool budget
    → materialized read model → resize → proxy → replica → split), cite the trigger row in the PR, and
    run the monthly capacity review. (C3, C8)
20. **A new app passes the ADR 0008 decision gate first;** a new domain follows the 12-step playbook and
    passes the isolation probe (0 cross-tenant rows) before its first tenant. (ADR 0008 d2–d3, DM-1.6,
    TST-4)

## Changing this standard

A PR to the root repo, approved by the tech lead. A rule change bumps the version below; steering
(`.kiro/steering/*.md`) and skills that restate a rule are updated in the same PR. A change to an
accepted decision (role order, retention windows, contract schema, customer master) also amends
ADR 0008.

| Version | Date | Session | Change |
|---|---|---|---|
| 1.0 | 15/10/2026 | S237 | First version: Parts A–C, ADR 0008, ADR 0003a. Approved by the tech lead. |
| 1.1 | 19/10/2026 | S243 | Approved by the tech lead (S243 N-1; the decisions are S241's, `docs/sessions/2026-10-17-S241-decisions.md`). **D-13:** DM-11.5 merge rights by phase (dev: agents merge after green CI; from prod / first paying tenant: the tech lead approves Terraform/IAM, migration, auth/security and data-deletion PRs), enforcement "subagent hook; review" instead of "Branch protection"; Part B §11 "Who approves what" note and rows (new table/column; role, RLS or default-ACL change). **D-12:** C2.3g, DM-8.4, Part A SEC-10 and §9: tenant-pool flags fail closed globally (unreadable flag = tenant pool, explicit `"false"` = admin pool for that route, emergency `TENANT_POOL_FORCE_ADMIN_FLAGS`), with the rollback path (CIS #792). **D-09 (AA-872):** DM-7 rows for CloudWatch security/audit logs (VPC flow, WAF, ECS Exec, Cognito triggers; `postgresql` already listed) 365 days and application logs 30 days; C4.2b 14 → 365 days. **Facts (AA-889):** DM-11.2 schema reference regenerated by `db-schema-dump.yml` (nightly + after every DB Migrate apply); DM-1.2 `owners.yaml` exists (X1 S1) and is the single registry, `docs/database/schema-ownership.md` explains it (Part A tooling table and MIG-1 follow); status moved to "Exists" after a Terraform read: C4.2a, C4.2b, C7.1 (class, storage, final snapshot, parameter group, restore drill), DM-9.1. |
| 1.2 | 19/10/2026 | S244 | X1 close-out (AA-852 / AA-860, X1 plan S23). **Exception (needs the tech lead's approval in the PR):** Part A §9 row XD3, default privileges `FOR ROLE cis_owner … TO cis_app` in the 11 CIS runtime schemas, also cited in DM-8.3. **Facts:** Part A §9 rows retired (`aa_cis_admin` as runtime + migrator + owner; bk-001 `FOR ROLE aa_cis_admin`; Booking/TP objects owned by the migrator) into a "Retired rows" table, the Booking/TP owner default privileges listed; SEC-6 note on the runtime role `cis_app` and its `<table>_cis_app_all` policy; DM-8.2 in force (`db_migrator`); DM-8.9 break-glass text (master only for `roles/`, `set-password`, `run-script`); C2.2 role column, `db_migrator` limit 5, `cis_app` connection sites. |
| 1.3 | 22/10/2026 | S247 | Partner CRM, AA-929 (card CRM-01b of the CRM design v3, `docs/audits/2026-10-21-S246-crm-design-v3/`; decision D6 = a in S246). **DM-6.1:** new classes `government_id`, `health`, `emergency_contact`; DM-6.4 keeps them out of prompts (`health` only as unidentified closed-list codes); DM-6.2 note that a CRM traveller is the agency's record. **DM-6.8 rewritten:** the CRM is a separate app, AA-Partner (ADR 0008a, AA-928); Booking never creates a customer for a CRM trip (B2B trip case with counts only); ops data stays in the CRM (`ops_release`, trip end + 90 days); AA access layers L1–L3; the threat model stated honestly. **DM-7:** CRM rows in the retention table with the DM-7.5 windows approved in D6 (backups and DEK copies ≤ 30 days, audit 12 months in the DB + Object Lock archive to 7 years, ops release + 90 days, trash 7 days, archive suggestion 36 months, scrubbed prompts 30 days), the signed-agreement (claim-period) exception trip end + 3 years (est., counsel confirms) and the accounting exception; DM-7.1 a new app's tables have rows from their first migration, CI-checked; DM-7.3 does not apply to agency data. **C2.2:** `crm_app` connection limit 6, pool 3 (planned), total ~132 of 135. **Enforcement:** Infra Migration Copy Guard (DM-6.1 class lint, DM-7.1 retention-row check). |
| 1.4 | 23/10/2026 | S248 | Tour liveness, AA-986 slice L7b ([ADR 0015](../../adr/0015-tour-liveness-and-retirement-propagation.md), accepted S248; the tech lead decided Q1–Q10; root PR under DM-11.5, dev phase). **DM-4.9 new:** once a CIS catalog key is no longer served (`retired` / `paused`, derived by `gold_aa_internal.v_tour_liveness`), its derivatives MUST NOT stay live in the catalog, AA-Booking or TripPlanner (sold departures, confirmed holds, open trip cases and drafts kept and flagged, Q4); never two active Masters per group, no active Master over a dead source; the lifecycle record, the L4 tombstone and an all-superseded group's `retired` record agree with the derived state. Enforced by the nightly AA-CIS-Infra **DB Tour Liveness Gate**; the CIS and tenant layers are not in the gate yet (follow-up slice). **DM-8.9** and the **C2.2** master row name the gate as an automated READ_ONLY run-script use of the master (inside the existing reserve, no budget change). |
| 1.5 | 25/10/2026 | S250 | Enforcement facts only, no rule change (AA-853; root PR under DM-11.5, dev phase). **MIG-6:** the Migration Copy Guard ownership lint (AA-CIS-Infra `db/check_migration_ownership.py`) fails an owner-dir copy that creates, alters, drops, comments on, grants on or writes to an object outside its owner's `owners.yaml` schemas; it is static (function bodies and dynamic SQL not read), the X1 owner-role switch stays the runtime boundary. **MIG-5:** DB Schema Dump replays every applied migration into a scratch PostgreSQL each night and writes the *Schema drift* section (unmanaged / missing / changed, owner decision or open) into `db-schema-reference.md`; report only, it fails nothing until the replay baseline (AA-ACP-Core lineage) and the owner decisions in `db/schema_drift_decisions.json` exist. Part A tooling table, MIG-5 / MIG-6 *Enforced* and the CI row above follow. |
| 1.6 | 28/10/2026 | S255 | Facts only, no rule change (AA-838, first monthly capacity review C8, `docs/audits/2026-10-28-S255-aa838-capacity/`; root PR under DM-11.5, dev phase). **C2.2:** TripPlanner reserved concurrency is 15 (browse) / 5 (assembly) in live Terraform, not 10 / 10; target total recomputed to 133 of 135 (`tripplanner` 20 of 30 unchanged); a dated re-check note records the paper worst case 168 with today's `cis-api` pool 10, accepted until 15/12/2026. |
| 1.7 | 28/10/2026 | S256 | Capacity review decisions D1–D13 (AA-838, `docs/audits/2026-10-28-S255-aa838-capacity/` §4 and §4a), approved by the tech lead in S256. **C3 Retention (rule wording):** the 1M-row hard stop applies to a log table without a retention job kind; a ledger with one is watched by the Partitioning row (D3). **C2.2:** the `cis-api` main pool stays 10 (its `aa859_main_pool_gauge` baseline does not support 5); api `max_capacity` 7 → 3; worst case 120 of 135, the two accepted overages removed (D2). **C1.1a:** `cis-job`, `cis-direct` (default of CIS `get_database_url()`) and `cis-exec` (ECS-exec scripts) added (D9). **C4.2a:** `pg_stat_statements.max = 10000`, pending the next planned reboot (D13). |
| 1.8 | 29/10/2026 | S257 | Amendments of [ADR 0012 — Environment model](../../adr/0012-environment-model.md) (AA-880), accepted by the tech lead in the S257 session plan; nothing is built, the prod build still waits for a go-live date (D-16). **C7.2c:** the prod Terraform root is `infra/AA-CIS-Infra/accounts/aa365-prod/` (not `envs/prod/`, which AA-841 removed), calling the same environment module as Dev, with its own state bucket; `accounts/aa365` keeps the account-wide layer and Dev (decision 5). **C7.2d:** the prod gate of decision 8 (manual dispatch on `main` by the tech lead, actor allow-list, prod-only IAM trust, never auto-applied) and the rename order of the GitHub environment `prod` → `dev` (decision 6). **C7.2b (fact):** the cross-region backup copy goes to us-west-2 (decision 10). |
| 1.9 | 31/10/2026 | S262 | Amendments of [ADR 0018 — Lean AWS account model](../../adr/0018-lean-aws-account-model.md) (AA-1004), accepted by the tech lead on 31/10/2026 (item TL-1 of the S261 architecture review, record `docs/audits/2026-10-31-S262-tl-decisions/README.md`); nothing is built, the prod build still waits for a go-live date (D-16). **C7.2a:** the prod RDS instance is in its own account `aa-prod` in us-west-1 (ADR 0018 decisions 3 and 7), no longer on acc2. **C7.2c:** the prod Terraform root is `infra/AA-CIS-Infra/accounts/prod/` in `aa-prod` (not `accounts/aa365-prod/`), with `allowed_account_ids` from a variable, its own state bucket and OIDC roles in that account; `accounts/aa365` keeps the nonprod layer and Dev, `accounts/management` the organization (decision 5). **DM-9.6:** the prod target names the `aa-prod` account and us-west-1. The *Where* line of the index and the Part B purpose follow. |
| 1.10 | 01/11/2026 | S263 | The DM-10.4 amendment of [ADR 0009](../../adr/0009-ai-platform-and-provider-gateway.md) decision 8 (accepted by the tech lead on 31/10/2026, S261), written as built (AA-1020): one ledger v2 contract for every paid AI and data call, one row per attempt including refused ones, CIS and TripPlanner in `shared.llm_call_log`, the CRM in `crm.llm_call`, Jev / DataForSEO / Geoapify domain ledgers linked to it, and `role` widened to embed, decide, data and guard (CIS 319, crm-032). No other rule changes. |
| 1.11 | 01/11/2026 | S263 | Alert diet (AA-1025, approved by the tech lead in S263; table `docs/audits/2026-11-01-S263-alerting-cost/diet.md`). **C4.1** becomes alarms *and in-app checks*: CloudWatch keeps service down, RDS CPU / free storage / connections and what only AWS sees; XID age, per-role connections and the job backlog become in-app checks mailed on the alerts topic; RDS memory, latency, disk queue and surplus credits alarms are removed on Dev; **C4.1a** adds the in-app rule and the ALARM-only e-mail for event alarms; **C4.1** also adds the free EventBridge rule on the shared RDS instance events (down, stopped, failed, low storage), which the removed sampling-stopped heartbeats used to cover by treating missing data as breaching. **C6:** no target-tracking autoscaling on Dev. **Part B §7:** VPC flow and WAF logs 30 days on Dev (REJECT / acted-on records only). |
| 1.12 | 01/11/2026 | S263 | Dev exception of [ADR 0017a](../../adr/0017a-dev-auto-applies-contract-migrations.md) (AA-1032, asked for by the tech lead in S263): **MIG-4** steps (3) and (4) and **DM-11.2** need no person on Dev; ci-bot merges the green contract copy PR and Migration Apply applies it after the all-job-tables-idle wait of **C6.3b** / **DM-11.4** (busy = deferred). Destructive files and prod keep the manual DB Migrate apply. |
| 1.13 | 02/11/2026 | S264 | The DM-10.4 amendment of [ADR 0009](../../adr/0009-ai-platform-and-provider-gateway.md) decision 8 (tech lead T-14, option b, S263; AA-1025 D3): the ledger contract is read federated. Jev calls are `llm_call_log` rows with role `decide`; DataForSEO and Geoapify keep their domain ledgers with the contract's status, latency, app and stage (`geo.geocode_call` gains them in CIS 346); the admin reads every ledger together. Part B §7 gains the retention row of `shared.llm_app_profile` (CIS 345, configuration). No other rule changes. |
| 1.14 | 14/11/2026 | S280 | Facts only, no rule change (AA-1104, gap G13 of the AA Academy research): **DM-11.1** names ADR 0009 as written and accepted (it said "not written yet"); **TST-1** records that Partner and TripPlanner CI now replay their migrations on PostgreSQL 15 (the TripPlanner gap row in Part A §9 is closed). Root PR under DM-11.5 (dev phase). |
| 1.15 | 17/11/2026 | S283 | Retention windows approved (AA-1112; the tech lead's decision `s283-dm71` on the S283 decision page, 17/11/2026: approve the groups as proposed; record `docs/audits/2026-11-17-S283-session/decisions/decisions.json`). **Part B §7 (DM-7.5 amendment):** every window still marked "proposed" in the retention table is approved as proposed, by group: CIS logs, ledgers and platform records, CRM platform configuration, CRM erasure record, TripPlanner, Booking operations and accounting rows; each such row ends with **Approved:**. `shared.decision_log` gets its window: 180 days for rows without a human outcome (the Jev verdict cache age, as the CIS kind `retention_decision_log` already runs it); the S3 archive lifecycle (Standard-IA after 90 days, no expiry yet) is recorded as built. Unchanged: the first live run of each TTL kind per app is a DRY RUN whose row count the tech lead approves (DM-7.2); the (est.) windows still wait for the accountant (the 10-year Booking money rows) or counsel / the business owner (the CRM ones); `tripplanner.sessions` and `tripplanner.trip_events` had no window to approve. **DM-7.3 / C5.4a (facts):** the archive is gzipped JSON Lines (`.jsonl.gz`, one `to_jsonb(row)` per line), not Parquet, as the CIS and Booking archivers write it; Part A QRY-9, Part C C3 and C5 and golden rule 12 follow, and C5.4a moves from "To build" to built. ADR 0008 decision 7 is amended to match. |
| 1.16 | 18/11/2026 | S284 | Enforcement facts only, no rule change (AA-1112): **DM-7.1** is checked by CI for every owner, not only `crm`: the Migration Copy Guard job (renamed "Retention rows and RLS allowlist") fails a copy that creates or renames a table with no row in Part B §7, for CIS from 448, Booking from bk-060 and TripPlanner from tp-035 (older tables stay grandfathered), naming the file, the table and the registry file to edit. The same job fails on a stale X2 RLS allowlist entry against the latest Dev dump (Infra `db/check_rls_allowlist.py`), and the CIS replay guard fails on a stale CIS-side entry; the 20 stale entries were removed. Root PR under DM-11.5. |
| 1.17 | 01/12/2026 | S300 | November 2026 capacity review decisions, approved by the tech lead on 01/12/2026 (`docs/audits/2026-12-01-S300-capacity-review/README.md` §4). **Part C C4.1 (D1):** the RDS `FreeableMemory` alarm is back on Dev (`rds-freeable-memory-low`, < 200 MiB averaged over 3 × 5 min, ticket, same topic as `rds-free-storage-low`, 0.10 USD a month), partly reversing the S263 "removed on Dev" row; the other removed RDS alarms stay removed. **Part B §7 (DM-7.2 / DM-7.5):** `shared.tenant_api_usage` (D7) and `acp_shared.ops_sample`, `ops_event`, `ops_external_check` record their first manual live run with the approved DRY RUN count (0 rows each, `docs/audits/2026-12-01-S300-session/hand-steps/`); their scheduled runs are live. No window changes. |
| 1.18 | 04/12/2026 | S304 | Backup ceiling of the erasure promise (AA-1265, ecosystem audit S300 risk #12; the tech lead approves this root PR, DM-7.5). **New DM-9.7:** every copy of tenant data outside the live tables (automated backups, manual snapshots, AWS Backup recovery points, older S3 object versions, a log group that may hold row values) is configured to go within 30 days, so erased data leaves every copy within 35 days (DPA 11.3 v0.6); a longer archive is an S3 export of the rows (DM-7.3), never a longer snapshot; explicit holds are tech lead decisions for a legal obligation or an incident only, told to the agencies concerned (the one exception of DPA 11.3; the CRM backup row aligned); a pre-drop S3 export of rows with tenant content joins the tenant erasure scan or carries an expiry within the ceiling, and the S3 `archive/` prefix is a listed exemption; enforced by AA-CIS-Infra `tools/terraform/backup_retention_guard.py` (Terraform Plan check) and the expiry function's ceiling on `aa:retain-until` tags. **DM-9.2:** the pre-destructive snapshot is the undo of the apply, kept at most 30 days; DB Migrate takes it (no longer "to build"). **DM-9.1:** Dev automated backups are 14 days (fact since 06/11/2026). **Part B §7 / Part C C4.2b:** `postgresql` log export 365 → **30 days** on Dev with `log_error_verbosity = terse`, superseding S241 D-09 (AA-872) for that group on Dev, a tech lead decision whose tradeoff is the database connection trail kept 30 days instead of a year (security baseline, CIO and DevOps guides, glossary and handbook D-09 row follow); RDS automated backups row corrected to 14 days; manual snapshot row gains the ceiling (the 180-day archive tags of ADR 0007 / S248 and of CIS 296 withdrawn); new row for S3 older object versions (30 days, rule `noncurrent-expire` on the six CIS buckets); ECS Exec and Cognito trigger logs stay 365 days as stated exemptions. |
| 1.19 | 05/12/2026 | S305 | **Part C C4.2a:** `pg_stat_statements.max` 10,000 → 20,000 (AA-1267 scope item 3, ecosystem audit S300 risk #3). The 10,000 table was full again on 30/11 (9,876 kept, most of them the RDS monitoring login's statements), so app statements were evicted between weekly C4.3 checks. Static parameter: applied at a planned reboot, then `pg_stat_statements_reset()`, so the next weekly probe measures new calls only. About 5 MB more shared memory. |
| 1.20 | 05/12/2026 | S305 | **New DM-6.11 and Part B §6.1, B2B data filter policy** (tech lead decision S305, with the root ADR 0023 Note S305): agency to DMC only party size, ages, dates, room set-up and services, never a traveller's identity or the agency's free text; DMC to agency never a supplier's name, code, contact, notes or answer reference, a net or AA's margin; the one reviewed exception is the service document after AA confirms. Enforced by the `booking.b2b.v1` field policy (CI) and AA-Booking / AA-Partner tests. Root PR under DM-11.5. |
| 1.21 | 08/12/2026 | S308 | **DM-6.11 and Part B §6.1, the voucher exception narrowed** (root ADR 0024 decision 13, accepted by the tech lead in S305; AA-1355): a traveller voucher names only the place of service (the hotel or service name, its address, the dates) and the venue's confirmation number, never the DMC company, its net, terms, contact or notes; the support contact and the main reference stay AA's. A voucher reaches the agency only once the booking is paid in full, every supplier confirmed and close to departure (Booking policy value `b2b_voucher_release_days_before`, default 7 days). Enforced by the `booking.b2b.v1` 1.22 field policy (`supplier` lost its exemption on `BookingVouchers`; the place's `address` is exempt there only) and AA-Booking `tests/unit/test_b2b_data_filter.py`. Root PR under DM-11.5. |
| 1.22 | 09/12/2026 | S309 | **DM-11.5 wording only, no change to who merges:** the risky-PR review is done by an independent reviewer subagent or lane that did not write the PR; the Kiro reviewer subagent and the kiro-cli mode are retired (tech lead decision S309, AA-1284 decision C). Root PR under DM-11.5. |
| 1.23 | 09/12/2026 | S309 | **DM-7.1 row "RDS cross-region DR copies" and DM-9.3 evidence** (AA-1269, tech lead decision S309 D7, option A, about 2 USD/month): a weekly AWS Backup copy of the shared RDS to us-west-2, each copy kept 14 days (two copies), the 1-day source point in us-west-1, within the backup ceiling (DM-9.7), no vault lock; the restore drill of the copy is a section of `docs/ops/runbooks/restore-rds-pitr.md`. Prod keeps its own target (DM-9.6, daily cross-region copy). |
| 1.24 | 09/12/2026 | S309 | **DM-7.1 proposed windows approved** (AA-1268; the tech lead's decision D2 = option A on the S309 decision page, 09/12/2026: approve all as proposed): every retention row still marked "proposed" (eleven CIS rows, four Booking rows, two TripPlanner rows, and the CIS route-config history rule) now ends with **Approved:**; the windows did not change (Part B §7, "S309 approval" note). The first live run of each TTL kind still goes through the DRY RUN procedure; the (est.) 10-year Booking money period still waits for the accountant; rows without a deletion job still get their TTL kind before prod. DM-7.2 "Exists" corrected: the CRM `crm_lifecycle` kind has no 2x stop yet, so its admin switch goes back on after each hand-approved live run until AA-Partner builds the stop. |
| 1.25 | 10/12/2026 | S310 | Enforcement facts only, no rule change (AA-1396): **DM-7.2** the CRM kinds `crm_lifecycle` (per agency) and `crm_audit_retention` now stop at 2x the previous run's count, with the rule and floor semantics of the CIS / Booking / TripPlanner kinds (`allowed = max(2 x previous, floor)`); the multiplier and the floors are CRM settings (maker-checker, crm-099) and the previous run is the newest recorded one, live or DRY RUN, so the first live run compares with the approved DRY RUN. The S309 interim rule (the lifecycle admin switch off for one hand-approved live run only) is dropped from DM-7.2 and the go-live note GL-20. |
| 1.26 | 10/12/2026 | S310 | Facts only, no rule change (AA-1397): the DM-7.1 row "CloudWatch security/audit logs" (365 days, exempt from the backup ceiling) also names the partner-pool forgot-password audit log `/aws/events/aa-identity-dev-partner-password-reset` (CloudTrail events: time, source IP, user agent, Cognito `sub`; no tenant content, no e-mail address), root ADR 0006b amendment A2. |
| 1.27 | 10/12/2026 | S310 | **DM-7.1 row "Trash rows" of the CRM, window changed** (AA-1268; tech lead decision S310, 10/12/2026, from the retention review `docs/audits/2026-12-10-S310-crm-retention-review/`): the trash keeps a deleted item **30 days** by default (was 7) and the agency owner may choose **7 to 30 days** (was 1 to 30); the platform settings are `crm.agency_defaults.trash_days` = 30, `crm.agency_defaults.trash_days_min` = 7 and `crm.agency_defaults.trash_days_max` = 30, changed by the tech lead in the CIS admin. An item keeps the removal date stamped at its delete. Erasure of a data subject and offboarding still skip the trash. New sentence: accounting records must not leave through the trash, AA-1398 (planned). ADR 0008 §7 Amendment S310; DPA Annex 1 v0.7 follows. |
| 1.28 | 10/12/2026 | S310 | **DM-7.1 CRM accounting exception enforced** (AA-1398, crm-100; tech lead yes S310, from the retention review `docs/audits/2026-12-10-S310-crm-retention-review/` sections 6.3 and 7.2): the `crm` money row names what an accounting record is (an invoice with a number and its lines, every payment row, an executed refund, a cancellation charge with an amount, a live partner commission, a claimed / received supplier commission, a supplier bill and its lines) and that a trip, booking line or supplier carrying one is never deleted through the trash (refused at the trash, never erased by the purge, refused by the database for every delete, a cascade included, but the agency erase at offboarding; invoice PDFs and billed supplier confirmations kept as vouchers); a client of a closed trip that keeps one is still erased on time, the trip staying without them and losing what names them, the accounting records with their free text and the invoice's bill-to name kept (crm-101); the owner's offboarding requires the agency's downloaded export still holding every record (an accounting digest, not a timestamp) and a written notice of the period, the CRM setting `crm.retention.accounting_years` (default and floor 10); the AA-driven erase after the exit window does not wait for a download and records in its audit whether the owner had one. The "Trash rows" row says the block is enforced. `crm.supplier_bill` moves from "goes with its supplier" to the accounting exception. The window itself (statutory period) is unchanged; the per-row `retain_until` is a planned follow-up. |

## Open items for the tech lead

Decisions the parts follow for now, which the tech lead may change by PR:

1. **N3 interim (resolved):** the `CONNECTION LIMIT` of `tripplanner`, `booking` and `aa_app_user` was set by one
   CIS migration (234, the single MIG-6 exception). The X1 Infra role bootstrap (`db/migrations/roles/`) now exists;
   new limits go there.
2. **TripPlanner traveller data:** the parts follow ADR 0006 decision 9 ("guest contact data only")
   over the E8 phrase "subject + consent".
3. **TripPlanner job runner:** `tripplanner.job` + a scheduled Lambda worker (ADR 0003a decision 4)
   before its first TTL kind; until then the TripPlanner outbox redaction waits.
4. **AA-751:** re-scope to X6 (recommended) or close.
5. **TripPlanner migration CI** (apply all `tp-NNN` on `postgres:15`) has no roadmap id: fold into X1
   or give it its own issue.
6. **No automated PII check** on prompts or logs is on the roadmap (DM-6.4 stays review-only).
7. **Proposed extensions** beyond the review's scope (marked `+` in Part B §12): orphan-rate query and
   dump-based quality measures (N1+), PII tag lint and kernel-list guard (X2+), read-only ops role (X1+).
8. **Proposed retention rows (resolved, v1.15):** the tech lead approved every window still marked "proposed" in
   Part B §7 on the S283 decision page (17/11/2026), `decision_log` included (180 days); the "stop at 2x the previous
   run" rule is built into the CIS retention kinds (DM-7.2). The rows added after S283 were approved the same way on
   the S309 decision page (09/12/2026, decision D2, v1.24). Still open: `tripplanner.sessions` and
   `tripplanner.trip_events` have no window yet (TripPlanner proposes one before prod), and the (est.) windows wait for
   the accountant or counsel.
9. **Facts checked during delivery (resolved):** Performance Insights runs on `db.t4g.small` (X9;
   `modules/rds/main.tf`); the parameter group sets `idle_in_transaction_session_timeout` (C2.3f, C4.2a); the real
   `max_connections` after the resize is 181 (measured 16/10/2026, C2.2 recomputed); the schema reference is
   regenerated nightly and after every DB Migrate apply (N1).
10. **Partner CRM follow-ups (v1.3):** Part A NAM-14 (no OTP tables in a new schema) needs the exception for
    `crm.otp_challenge` that ADR 0008a step 8 (AA-928) grants; cite it in NAM-14 and §9 once 0008a is accepted.
    The (est.) CRM windows are confirmed by counsel or the business owner before Go-real.
11. **Follow-up edits outside these files:** header pointers in ADR 0001 and ADR 0003. Done since v1.0:
    `schema-ownership.md` rule 2 (views only) and its `job` row (ADR 0003a); the Booking `deploy-dev.yml` job-guard
    comment; the [ADR index](../../adr/README.md).
