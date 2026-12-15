---
id: SEC-04
title: Compliance and privacy register
description: Records of processing (RoPA), the sub-processor list and the legal decisions log for AA-Ecosys, each line tied to code or the live schema dump.
type: reference
status: draft
owner: nghiep
audience: [cio, owner, engineer]
applies_to: [ecosystem]
last_reviewed: 2026-12-02
review_every_days: 90
related: [AA-886, AA-877, AA-804, AA-839, AA-820, AA-1038, SEC-04-retention, SEC-04-dpa, SEC-04-dsar, SEC-04-packet, SEC-04-consent-query]
---

# Compliance and privacy register

This register lists what personal data AA-Ecosys processes, where it lives, who else receives it and which legal
decisions have been taken. It is the in-repo form of the RoPA, sub-processor list and decisions log asked for in
the legal packet. Business and legal calls belong to the business owner; this page records facts and open points.

Related pages: [retention log](retention-log.md), [DPA template](dpa-template.md),
[DSAR and erasure runbook](dsar-erasure-runbook.md), [readiness packet for the business owner](readiness-packet.md),
[consent capture check](consent-capture-query.md).

How to read it:

- **Evidence** cites `repo@main file:line`, read on 2026-10-21, or the live schema dump
  ([`db-schema-reference.md`](../architecture/db-schema-reference.md), Verified 2026-10-20 05:28 UTC). Repos:
  CIS = AA-CIS-App, BK = AA-Booking, TP = AA-TripPlanner-Web, INF = AA-CIS-Infra.
- **Live** means the control runs on Dev today. **Planned** means it does not run yet; the open work item is named.
- `[to be confirmed]` is a point for the business owner or counsel. AWS accounts are named acc2 and acc3 only; the
  account map is in [onboarding](../onboarding.md). acc1 (a personal account) was removed from the ecosystem on
  2026-10-28 (AA-998); since 2026-11-12 it serves the Amazon Bedrock chat models again as a billing-only exception
  (one invoker role, no AA data stored, no secret, no compute; ADR 0001a Notes S278 and S279, AA-1095; DPA Annex 3
  §1.2).

## (a) Records of processing (RoPA)

Data classes are the DM-6.1 classes of [`02-data-management.md`](../architecture/data-standards/02-data-management.md):
`contact`, `name`, `address`, `profile`, `online_id`, `free_text`, `travel`, `payment`, `government_id`, `health`,
`emergency_contact` (the last three since v1.3, for the partner CRM; no column carries them yet), and
`conf:credential` for hashes and keys. Legal basis is `[to be confirmed]` on every row. Retention links the
[§7 retention table](../architecture/data-standards/02-data-management.md#7-retention-and-archival) (DM-7.1 is the registry).

| # | Purpose | Data subjects | Data classes | Tables and columns (dump 2026-10-20) | Retention | Recipients and sub-processors | Transfer |
|---|---|---|---|---|---|---|---|
| 1 | TripPlanner guest trip and inquiry to an advisor, with contact consent | Travellers (guests, no account) | `name`, `contact`, `travel`, `free_text` (traveller notes on custom days and `add_day` edits), `conf:credential` (guest token hash) | `tripplanner.customers` (`name`, `email`, `phone`, `contact_consent`, `contact_consent_at`); `tripplanner.outbox.payload` (copy of the inquiry, `inquiry.submitted`) and the view `tripplanner.v_inquiry_outbox.payload` over it; `tripplanner.sessions` (`guest_token_hash`, `customer_id`; plaintext `guest_token` retired by CHECK `sessions_guest_token_retired_chk`); `tripplanner.trip_drafts` (`itinerary`, `date_start`, `date_end`) and `tripplanner.trip_events.payload`, linked to a person through `session_id` → `sessions.customer_id` | Outbox payload: 90-day redaction approved (DM-6.6), **not built** (TripPlanner has no job table; AA-861 blocked on `tripplanner.job`). Customers, sessions, drafts, events: no window yet (proposed in L3) | AA advisors via AA-Booking; AWS acc2 (RDS, Lambda; the TripPlanner web on ECS behind CloudFront, whose BFF carries the form in transit); Bedrock on acc1, acc3 behind it (trip contents and search text, no identity: TP `/privacy` §5, DM-6.4); Mapbox (browser: IP, map area) | US (us-west-1); Bedrock `global.` inference profiles on acc3 may process prompts outside the US; CloudFront edge locations (in transit); Mapbox edge locations |
| 2 | Booking customer master and trip cases | Travellers who sent an inquiry or were entered by staff | `name`, `contact`, `address`, `profile`, `travel`, `free_text`, `conf:credential` | `booking.customers` (`name`, `email`, `phone`, `address`, `gender`, `marital_status`, `profession`, `profile_media_id`, `external_ref`, `contact_consent`, `contact_consent_at`, `source`); `booking.v_customer_summary` (`name`, `email`, `phone`, `address`: staff list view over `customers`); `booking.inbox_events` (`payload`: copy of the inquiry; `error`: may quote it; both redacted together, `redacted_at` column); `booking.trip_cases` (`notes`, `inquiry_snapshot`, `start_date`, `end_date`, `pax`, `pax_adults`, `pax_children`, `trip_style`); `booking.trip_case_status_history.note`; `booking.trip_case_versions` (`title`, `notes`, `approval_note`: the proposal staff send to the traveller); `booking.trip_case_version_itinerary.notes`; `booking.customer_otps.otp_hash`, `booking.customer_sessions.refresh_token_hash` (hashes only); `booking.media_files.s3_key` (S3 object of a profile photo, linked from `customers.profile_media_id`; nothing uploads to it yet) | Inbox payload: 90-day redaction (DM-6.6): job `bk_retention_inbox_redact` exists (BK `backend/app/retention/policy.py:9-15`, `:83-90`), **DRY RUN only**, no real run yet. OTP/sessions: proposed 7 days after expiry. Customers, trip cases: no window yet | AA staff (Booking admin); AWS acc2 (RDS, ECS, S3); SES (new-inquiry mail, row 3); the Booking admin on ECS (acc2) | US (us-west-1) |
| 3 | Booking notifications, staff e-mail and audit | Travellers named in a case; staff | `name`, `contact`, `free_text` | `booking.notifications` (`recipient_ref`, `title`, `message`, `data`); `booking.audit_logs` (`before`, `after` jsonb row snapshots, `summary` names the traveller of a manual lead, `entity_label` names staff; rule: redact, never delete, DM-6.7); the `bk_notify_email` message to the staff inbox carries the traveller's name, e-mail and phone (BK `backend/app/notifications/staff_email.py:174-190`) | Notifications: proposed (read 90 days, unread 180). Audit logs: kept, window set before prod | Staff inbox set by the Booking `STAFF_NOTIFY_EMAIL` setting (BK `backend/app/settings.py:30`); SES; the mail host of that inbox (DreamHost if it is an adventure.asia address, INF `accounts/aa365/identity.tf:22-23`) `[to be confirmed]` | US (SES us-west-1); mail host `[to be confirmed]` |
| 4 | Staff users and sign-in | AA staff | `name`, `contact`, `online_id`, `conf:credential` (legacy password hash) | Cognito WORKFORCE pool (INF `identity.tf:344`); `booking.staff_users` (`email`, `name`, `cis_user_id`: `cog:` plus the Cognito sub on WORKFORCE rows, `cognito_iss`, `cognito_sub`, `last_seen_at`); `shared.admin_users` (`email`, `display_name`, `username`, `cognito_iss`, `cognito_sub`, `password_hash`: legacy login, NULL for Cognito-only staff, `last_login_at`; e-mail CHECK limits it to `@adventure.asia` plus one e2e address); staff invitation mail (CIS `services/jobs/staff_invite_email_job.py:1-24`) | No window yet | AWS acc2 (Cognito, SES, RDS); Sentry (possible, see sub-processors) | US (us-west-1) |
| 5 | Tenant (partner business) accounts and channel connections | Tenant businesses; their staff only through shared credentials | business data, `conf:credential` | `shared.tenants` (`name`, `slug`, `country`, `api_key_hash`): **no individual contact column**. Portal sign-in is still one shared tenant key (AA-Partner `docs/context/tenant-portal-history.md`, section "Tenant portal"). `shared.tenant_members` (`cognito_iss`, `cognito_sub`) and `shared.tenant_membership_event` (`membership`) now exist for Content studio members (ADR 0010a); their retention and use are `[to be confirmed]`. Channel credentials: `shared.tenant_integrations` (`config`, `secret_key`) and Secrets Manager `acp/cms/*`, `acp/social/*` (`conf:credential`). `acp_shared.audit_log` (`actor`, `actor_type`, `route`, `details`) | Audit log: kept, window set before prod. Others: while the account is active, then `[to be confirmed]` | AA admins; AWS acc2 (the portal runs on ECS Fargate at `portal.lumiguides.it.com`; its Vercel project was removed on 2026-10-28); the tenant's own channels (WordPress, Meta) when the tenant publishes: those are the tenant's providers, not AA sub-processors | US (us-west-1) |
| 6 | AI content generation and review | None identified: no identifying PII may be sent (DM-6.4) | tour and tenant content; `travel` for TripPlanner narration; `free_text` (the cassette's raw replies and the FactSheet lines may quote tenant text) | `shared.llm_call_log` (no PII by rule, DM-6.4); prompts are not stored. `shared.llm_cassette` (`reply_text`: the raw model reply of each gateway attempt, tenant and AA content, kept for replay and audits, root ADR 0020 d8, CIS 385; prompts only as shas; no text for a stage of data class `pii`; CIS only, never read by a tenant route, never exported). `acp_shared.fact_sheet` (`lines`, `render_text`: the FactSheet a writer and its checks read, root ADR 0020, CIS 386; tour text and, on T2 / T9 sheets, the agency's own facts, brand and audience lines; no traveller data by construction; CIS only, never read by a tenant route, never exported). DM-6.4 is enforced by code review only: no automated PII check exists | `llm_call_log` 180 days (approved; retention kind scheduled, see the retention log). `llm_cassette` 30 days proposed (DM-7.1), no deletion job yet; tenant rows deleted with the tenant by the AA-839 `data_erasure` job (CIS `services/erasure/inventory.py`). `fact_sheet`: kept while a version or piece names it, an unreferenced row deleted after 90 days proposed (DM-7.1), no deletion job yet; erased with the tenant by the same job | Bedrock on acc2 (native: Cohere embeddings) and acc3 (Claude and GPT models; no cross-account fallback since AA-998); OpenAI API (last resort for some judges); Jev (content decisions, allowlisted tenants only) | US; `global.` profiles on acc3 may process outside the US |
| 7 | Operational alert mail | AA staff and operators | `contact` | `shared.alert_recipient` (`email`, `subscription_arn`, `note`); addresses are shape-checked only, no domain rule (CIS `shared/alert_recipients.py:98-108`) | No window yet | SNS e-mail subscriptions (INF `accounts/aa365/observability.tf:53`, CIS `api/services/alert_recipients.py`); SES ops mail (CIS `services/jobs/ops_alert_email_job.py:1-22`) | US (us-west-1) |
| 8 | Supplier contacts (hotels, transport, local partners) | Supplier staff | `name`, `contact`, `profile` (job title), `address` (business address, untagged) | `booking.suppliers` (`contact_name`, `contact_title`, `contact_email`, `contact_phone`, `address`; `company_name` is business data) | No window yet | AA staff (Booking admin); AWS acc2 (RDS; the Booking admin on ECS) | US (us-west-1) |
| 9 | Writing memory: what the writers learn from edits and labels (CIS app ADR 0010) | None identified: tenant and AA marketing text; an edit may quote a name the tenant typed | `free_text`, `online_id` (labeller ids) | `shared.writing_signal` (`before_text`, `after_text`, `problem`); `shared.writing_rule` (`rule_text`, `replacement`, `match_phrases`; tenant rules and preference summaries); `shared.writing_exemplar` (`masked_text`, numbers, prices, times, links and names masked); `shared.writing_memory_release` (`notes`, `retired_reason`, `rejected_reason`; ids, no text); `shared.writing_memory_shadow` (`output`); `shared.eval_golden_item` (`input`, `control_output`, `pipeline_verdict`, `label`); `shared.eval_item_result` (`output`); `shared.eval_golden_set` (`label_history`). `shared.eval_claim_label` (`claim_text`, `reason`: claim spans of golden items, pieces and versions with their labels, CIS 388, AA-1048). Labels on T2 versions and A1 rewrites: `acp_shared.content_label` (`reason`, CIS 315). Retention exception (D16): before/after text of admin and tenant edits written to `acp_shared.audit_log` before AA-916 stays there (append-only hash chain; the erasure keeps the audit row); new edits keep only ids and hashes in the audit log | Tenant rows: while the tenant account is active, then deleted with the tenant by the AA-839 `data_erasure` job (CIS `services/erasure/inventory.py`; proven per store by CIS `tests/integration/test_aa839_erasure_job.py`, AA-923 WM-33). Platform rows (no tenant): kept, no window yet. The D16 audit-log text: kept with the audit log, window set before prod; its wording in tenant terms is `[to be confirmed]` by the business owner (with AA-820) | AA admins (Writing memory and Content Quality pages); the writer and judge models of row 6 receive released rules and masked examples inside prompts | US (us-west-1) |

The consent chain of rows 1 and 2 was checked on Dev on 2026-10-20 (DM-6.5): see the
[consent capture check](consent-capture-query.md).

<!-- pii-inventory:start (generated by tools/data/gen_pii_inventory.py; do not edit by hand) -->

### Column inventory (from pii tags)

Generated from the *Personal and confidential data tags (DM-6.1)* section of [`db-schema-reference.md`](../architecture/db-schema-reference.md) (Verified 2026-10-30 10:59 UTC): 145 personal-data column(s) and 12 credential column(s) over every schema. `conf:commercial` columns are business data and are left out. "RoPA row" is the row of the table above that names the column; **none** marks a new processing line.

| Schema | Relation | Column | Tag | Also | RoPA row |
|---|---|---|---|---|---|
| `booking` | `audit_logs` | `before` | `pii:free_text` | `pii:name`, `pii:contact` | 3 |
| `booking` | `audit_logs` | `after` | `pii:free_text` | `pii:name`, `pii:contact` | 3 |
| `booking` | `audit_logs` | `entity_label` | `pii:free_text` | `pii:name` | 3 |
| `booking` | `audit_logs` | `summary` | `pii:free_text` | `pii:name` | 3 |
| `booking` | `customer_identities` | `iss` | `pii:online_id` |  | **none** |
| `booking` | `customer_identities` | `sub` | `pii:online_id` |  | **none** |
| `booking` | `customer_otps` | `otp_hash` | `conf:credential` |  | 2 |
| `booking` | `customer_sessions` | `refresh_token_hash` | `conf:credential` |  | 2 |
| `booking` | `customers` | `name` | `pii:name` |  | 2 |
| `booking` | `customers` | `email` | `pii:contact` |  | 2 |
| `booking` | `customers` | `phone` | `pii:contact` |  | 2 |
| `booking` | `customers` | `address` | `pii:address` |  | 2 |
| `booking` | `customers` | `gender` | `pii:profile` |  | 2 |
| `booking` | `customers` | `marital_status` | `pii:profile` |  | 2 |
| `booking` | `customers` | `profession` | `pii:profile` |  | 2 |
| `booking` | `customers` | `profile_media_id` | `pii:profile` |  | 2 |
| `booking` | `inbox_events` | `payload` | `pii:contact` | `pii:name`, `pii:free_text` | 2 |
| `booking` | `inbox_events` | `error` | `pii:free_text` |  | 2 |
| `booking` | `invoice_items` | `description` | `pii:free_text` |  | **none** |
| `booking` | `invoice_items` | `reason` | `pii:free_text` |  | **none** |
| `booking` | `invoices` | `bill_to_name` | `pii:name` |  | **none** |
| `booking` | `invoices` | `bill_to_email` | `pii:contact` |  | **none** |
| `booking` | `invoices` | `bill_to_address` | `pii:address` |  | **none** |
| `booking` | `invoices` | `notes` | `pii:free_text` |  | **none** |
| `booking` | `invoices` | `terms` | `pii:free_text` |  | **none** |
| `booking` | `invoices` | `cancel_reason` | `pii:free_text` |  | **none** |
| `booking` | `media_files` | `s3_key` | `pii:profile` |  | 2 |
| `booking` | `notifications` | `title` | `pii:free_text` |  | 3 |
| `booking` | `notifications` | `message` | `pii:free_text` | `pii:name` | 3 |
| `booking` | `notifications` | `data` | `pii:contact` |  | 3 |
| `booking` | `ops_files` | `s3_key` | `pii:payment` | `pii:name` | **none** |
| `booking` | `ops_files` | `file_name` | `pii:free_text` |  | **none** |
| `booking` | `ops_files` | `removed_reason` | `pii:free_text` |  | **none** |
| `booking` | `payments` | `reference` | `pii:payment` |  | **none** |
| `booking` | `payments` | `note` | `pii:free_text` |  | **none** |
| `booking` | `payments` | `void_reason` | `pii:free_text` |  | **none** |
| `booking` | `staff_users` | `cis_user_id` | `pii:online_id` |  | 4 |
| `booking` | `staff_users` | `email` | `pii:contact` |  | 4 |
| `booking` | `staff_users` | `name` | `pii:name` |  | 4 |
| `booking` | `staff_users` | `cognito_iss` | `pii:online_id` |  | 4 |
| `booking` | `staff_users` | `cognito_sub` | `pii:online_id` |  | 4 |
| `booking` | `supplier_bills` | `notes` | `pii:free_text` | `conf:commercial` | **none** |
| `booking` | `supplier_bills` | `cancel_reason` | `pii:free_text` |  | **none** |
| `booking` | `supplier_bookings` | `cancel_reason` | `pii:free_text` |  | **none** |
| `booking` | `supplier_bookings` | `notes` | `pii:free_text` | `conf:commercial` | **none** |
| `booking` | `supplier_payouts` | `note` | `pii:free_text` |  | **none** |
| `booking` | `supplier_payouts` | `void_reason` | `pii:free_text` |  | **none** |
| `booking` | `suppliers` | `contact_name` | `pii:name` |  | 8 |
| `booking` | `suppliers` | `contact_title` | `pii:profile` |  | 8 |
| `booking` | `suppliers` | `contact_email` | `pii:contact` |  | 8 |
| `booking` | `suppliers` | `contact_phone` | `pii:contact` |  | 8 |
| `booking` | `trip_case_checks` | `title` | `pii:free_text` |  | **none** |
| `booking` | `trip_case_checks` | `note` | `pii:free_text` |  | **none** |
| `booking` | `trip_case_checks` | `emergency_contact_name` | `pii:emergency_contact` | `pii:name` | **none** |
| `booking` | `trip_case_checks` | `emergency_contact_phone` | `pii:emergency_contact` | `pii:contact` | **none** |
| `booking` | `trip_case_status_history` | `note` | `pii:free_text` |  | 2 |
| `booking` | `trip_case_version_itinerary` | `notes` | `pii:free_text` |  | 2 |
| `booking` | `trip_case_versions` | `notes` | `pii:free_text` |  | 2 |
| `booking` | `trip_case_versions` | `title` | `pii:free_text` |  | 2 |
| `booking` | `trip_case_versions` | `approval_note` | `pii:free_text` |  | 2 |
| `booking` | `trip_cases` | `trip_style` | `pii:travel` |  | 2 |
| `booking` | `trip_cases` | `start_date` | `pii:travel` |  | 2 |
| `booking` | `trip_cases` | `end_date` | `pii:travel` |  | 2 |
| `booking` | `trip_cases` | `pax` | `pii:travel` |  | 2 |
| `booking` | `trip_cases` | `inquiry_snapshot` | `pii:travel` | `pii:free_text` | 2 |
| `booking` | `trip_cases` | `notes` | `pii:free_text` |  | 2 |
| `booking` | `trip_cases` | `pax_adults` | `pii:travel` |  | 2 |
| `booking` | `trip_cases` | `pax_children` | `pii:travel` |  | 2 |
| `booking` | `v_customer_summary` | `name` | `pii:name` |  | 2 |
| `booking` | `v_customer_summary` | `email` | `pii:contact` |  | 2 |
| `booking` | `v_customer_summary` | `phone` | `pii:contact` |  | 2 |
| `booking` | `v_customer_summary` | `address` | `pii:address` |  | 2 |
| `crm` | `agency_supplier` | `contact_name_enc` | `pii:name` |  | **none** |
| `crm` | `agency_supplier` | `contact_email_enc` | `pii:contact` |  | **none** |
| `crm` | `channel_account` | `address_enc` | `pii:contact` |  | **none** |
| `crm` | `client_link` | `token_hash` | `conf:credential` |  | **none** |
| `crm` | `document` | `filename_enc` | `pii:free_text` |  | **none** |
| `crm` | `form_submission` | `payload_enc` | `pii:contact` |  | **none** |
| `crm` | `ingest_address` | `forwarding_confirmation_enc` | `conf:credential` |  | **none** |
| `crm` | `integration_credential` | `account_ref` | `pii:contact` |  | **none** |
| `crm` | `integration_credential` | `secret_enc` | `conf:credential` |  | **none** |
| `crm` | `message` | `subject_enc` | `pii:free_text` |  | **none** |
| `crm` | `message` | `body_enc` | `pii:free_text` |  | **none** |
| `crm` | `message` | `body_html_enc` | `pii:free_text` |  | **none** |
| `crm` | `message` | `from_enc` | `pii:contact` |  | **none** |
| `crm` | `message` | `to_enc` | `pii:contact` |  | **none** |
| `crm` | `message` | `rfc_message_id_enc` | `pii:contact` |  | **none** |
| `crm` | `message_template` | `body_enc` | `pii:free_text` |  | **none** |
| `crm` | `note` | `body_enc` | `pii:free_text` |  | **none** |
| `crm` | `otp_challenge` | `code_hash` | `conf:credential` |  | **none** |
| `crm` | `otp_challenge` | `session_hash` | `conf:credential` |  | **none** |
| `crm` | `otp_challenge` | `code_enc` | `conf:credential` |  | **none** |
| `crm` | `placeholder_map` | `map_enc` | `pii:free_text` |  | **none** |
| `crm` | `proposal` | `body_enc` | `pii:free_text` |  | **none** |
| `crm` | `proposal` | `accepted_name_enc` | `pii:name` |  | **none** |
| `crm` | `proposal_day` | `notes_enc` | `pii:free_text` |  | **none** |
| `crm` | `saved_reply` | `body_enc` | `pii:free_text` |  | **none** |
| `crm` | `signature_request` | `signed_name_enc` | `pii:name` |  | **none** |
| `crm` | `studio_invitation` | `cognito_sub` | `pii:online_id` |  | **none** |
| `crm` | `tenant_key` | `wrapped_dek` | `conf:credential` |  | **none** |
| `crm` | `traveler` | `given_name_enc` | `pii:name` |  | **none** |
| `crm` | `traveler` | `family_name_enc` | `pii:name` |  | **none** |
| `crm` | `traveler` | `display_name_enc` | `pii:name` |  | **none** |
| `crm` | `traveler` | `email_enc` | `pii:contact` |  | **none** |
| `crm` | `traveler` | `phone_enc` | `pii:contact` |  | **none** |
| `crm` | `traveler` | `email_bidx` | `pii:contact` |  | **none** |
| `crm` | `traveler` | `phone_bidx` | `pii:contact` |  | **none** |
| `crm` | `traveler` | `name_bidx` | `pii:name` |  | **none** |
| `crm` | `traveler` | `name_token_bidx` | `pii:name` |  | **none** |
| `crm` | `traveler` | `dob_enc` | `pii:government_id` |  | **none** |
| `crm` | `traveler` | `nationality_enc` | `pii:government_id` |  | **none** |
| `crm` | `traveler` | `passport_no_enc` | `pii:government_id` |  | **none** |
| `crm` | `traveler` | `passport_expiry_enc` | `pii:government_id` |  | **none** |
| `crm` | `traveler` | `passport_country_enc` | `pii:government_id` |  | **none** |
| `crm` | `traveler` | `emergency_contact_enc` | `pii:emergency_contact` |  | **none** |
| `crm` | `traveler` | `profile_token_enc` | `pii:profile` |  | **none** |
| `crm` | `traveler_health` | `health_flags_enc` | `pii:health` |  | **none** |
| `crm` | `trip` | `title` | `pii:travel` |  | **none** |
| `shared` | `admin_users` | `username` | `pii:online_id` |  | 4 |
| `shared` | `admin_users` | `password_hash` | `conf:credential` |  | 4 |
| `shared` | `admin_users` | `email` | `pii:contact` |  | 4 |
| `shared` | `admin_users` | `display_name` | `pii:name` |  | 4 |
| `shared` | `admin_users` | `cognito_iss` | `pii:online_id` |  | 4 |
| `shared` | `admin_users` | `cognito_sub` | `pii:online_id` |  | 4 |
| `shared` | `alert_recipient` | `email` | `pii:contact` |  | 7 |
| `shared` | `eval_golden_item` | `input` | `pii:free_text` |  | 9 |
| `shared` | `eval_golden_item` | `control_output` | `pii:free_text` |  | 9 |
| `shared` | `eval_golden_item` | `pipeline_verdict` | `pii:free_text` |  | 9 |
| `shared` | `eval_golden_item` | `label` | `pii:free_text` |  | 9 |
| `shared` | `eval_golden_set` | `label_history` | `pii:online_id` |  | 9 |
| `shared` | `eval_item_result` | `output` | `pii:free_text` |  | 9 |
| `shared` | `tenant_members` | `cognito_iss` | `pii:online_id` |  | 5 |
| `shared` | `tenant_members` | `cognito_sub` | `pii:online_id` |  | 5 |
| `shared` | `tenant_membership_event` | `membership` | `pii:online_id` |  | 5 |
| `shared` | `writing_memory_release` | `retired_reason` | `pii:free_text` |  | 9 |
| `shared` | `writing_memory_release` | `rejected_reason` | `pii:free_text` |  | 9 |
| `shared` | `writing_memory_release` | `notes` | `pii:free_text` |  | 9 |
| `shared` | `writing_memory_shadow` | `output` | `pii:free_text` |  | 9 |
| `shared` | `writing_rule` | `rule_text` | `pii:free_text` |  | 9 |
| `shared` | `writing_rule` | `replacement` | `pii:free_text` |  | 9 |
| `shared` | `writing_rule` | `match_phrases` | `pii:free_text` |  | 9 |
| `shared` | `writing_signal` | `before_text` | `pii:free_text` |  | 9 |
| `shared` | `writing_signal` | `after_text` | `pii:free_text` |  | 9 |
| `shared` | `writing_signal` | `problem` | `pii:free_text` |  | 9 |
| `tripplanner` | `customers` | `name` | `pii:name` |  | 1 |
| `tripplanner` | `customers` | `phone` | `pii:contact` |  | 1 |
| `tripplanner` | `customers` | `email` | `pii:contact` |  | 1 |
| `tripplanner` | `outbox` | `payload` | `pii:contact` | `pii:name`, `pii:free_text`, `pii:travel` | 1 |
| `tripplanner` | `sessions` | `guest_token` | `conf:credential` |  | 1 |
| `tripplanner` | `sessions` | `guest_token_hash` | `conf:credential` |  | 1 |
| `tripplanner` | `traveller_accounts` | `iss` | `pii:online_id` |  | **none** |
| `tripplanner` | `traveller_accounts` | `sub` | `pii:online_id` |  | **none** |
| `tripplanner` | `trip_drafts` | `itinerary` | `pii:travel` | `pii:free_text` | 1 |
| `tripplanner` | `trip_drafts` | `date_start` | `pii:travel` |  | 1 |
| `tripplanner` | `trip_drafts` | `date_end` | `pii:travel` |  | 1 |
| `tripplanner` | `trip_events` | `payload` | `pii:free_text` | `pii:travel` | 1 |
| `tripplanner` | `v_inquiry_outbox` | `payload` | `pii:contact` | `pii:name`, `pii:free_text`, `pii:travel` | 1 |

<!-- pii-inventory:end -->

### How to regenerate this table

1. Owners tag a column that holds personal data in the migration that creates it: `COMMENT ON COLUMN … IS
   'pii:<class>; …'` (DM-6.1). The DB Schema Dump carries the tags into
   [`db-schema-reference.md`](../architecture/db-schema-reference.md), section *Personal and confidential data tags
   (DM-6.1)*, for every schema.
2. Run `python3 tools/data/gen_pii_inventory.py` from the repo root. It rewrites the generated "Column inventory
   (from pii tags)" block of this section (`pii:*` and `conf:credential` columns; `conf:commercial` is business data
   and is left out).
3. Run `python3 tools/data/gen_pii_inventory.py --check`. It exits 1 when the block is stale or when a tagged column
   is named by no row: a new processing line, to add to the right row (or a new row) with its purpose, retention and
   recipients. It also prints tagging gaps: columns of `booking.*` / `tripplanner.*` named here without a tag. The
   consent flags, `external_ref`, `source`, `recipient_ref`, `last_seen_at`, `redacted_at`, `sessions.customer_id` and
   the supplier business fields are untagged on purpose; any other gap goes to the owner repo as a tag migration.
4. Name columns in the "Tables and columns" cells as `` `schema.relation.column` `` or
   `` `schema.relation` (`column`, …) ``, so the check can see them. Plain words are not read.
5. Bump `last_reviewed`.

## (b) Sub-processors

Contract and DPA status is `[to be confirmed]` for every vendor: no DPA has been signed or checked in this repo.
The agency-facing list, by app and with the AI gateway providers of CIS 366, is
[DPA Annex 3](dpa-annex-3-subprocessors.md) (draft v0.5, 2026-11-13); a vendor change updates both.

| Vendor | Service | Data | PII | Region | Contract / DPA | Evidence |
|---|---|---|---|---|---|---|
| Amazon Web Services, acc2, billed through the reseller TrueIDC | Hosting: RDS, ECS (every frontend since 2026-11-08), Lambda, S3, Secrets Manager, CloudWatch, API Gateway, load balancer, CloudFront, WAF | Every schema of rows 1-8 | Yes | us-west-1 | `[to be confirmed]`. The reseller's management account has privileged access to acc2 (S241 review P0-12) | Account map in [onboarding](../onboarding.md); `docs/audits/2026-10-17-S241-sdlc-review/README.md:323` |
| TrueIDC (AWS reseller for acc2) | Billing and account management | Account-level access, no data processing by design | Possible (privileged access) | `[to be confirmed]` | Whether a reseller is a sub-processor: for counsel | S241 review P0-12; CRM research `04-economics-compliance-security.md:167` |
| AWS Bedrock: acc2 (native, Cohere embeddings) and acc3 (LLM account, billed through the reseller eCloudvalley) | AI models: Claude (Anthropic) and GPT models on Bedrock | Tour and tenant content; TripPlanner trip contents and search text (the narration prompt carries place names and text extracts, no customer identifier) | No identifying PII (DM-6.4) | API calls to us-west-1. Inference profiles as seeded: `us.` on acc2, `global.` on acc3; a `global.` profile can route a prompt to a region outside the US. Live routing `[to be confirmed]` (`shared.llm_model_catalog`) | `[to be confirmed]`; reseller question as above | TP `backend/config.py` (`BEDROCK_ACCT_PRIMARY`, acc3 alone from TP #174 until acc1 took the first rung in S278), `backend/shared/llm_gateway.py` (`_SONNET` on acc3, `_COHERE` on acc2), `backend/assembly/agent.py` (narration prompt); CIS `api/migrations/169_llm_model_catalog.sql:57-66`, `:72-77`; CIS `CONTEXT.md:160-176` |
| Anthropic, OpenAI as model makers on Bedrock | Models served by Bedrock | Per the S245 CRM research, Anthropic receives no data according to AWS documentation (CRM research `04-…md:268`) | No | — | For counsel to confirm whether they are listed | CRM research `04-economics-compliance-security.md:152-167`, `:268` |
| Anthropic API (Anthropic, PBC; one key in the AA company name) | Claude models: the **first** path of every Claude model since 2026-11-05 (route control version 6), Bedrock second; capped at 150 USD a month with a hard stop | Writer, repair and check prompts on tour and tenant content (Content studio, AA content); TripPlanner and the CRM do not call it yet | No (DM-6.4) | `[to be confirmed]` | `[to be confirmed]`; data retention and zero-retention options; whether the terms allow serving tenants from AA's account | [AI gateway](../architecture/ai-gateway.md) §4.1; runbook [llm-anthropic-api-key](../ops/runbooks/llm-anthropic-api-key.md); [DPA Annex 3](dpa-annex-3-subprocessors.md) §1.2 |
| OpenAI API (platform) | GPT-6 Luna right behind its Bedrock deployment on the scoring, audit, check and extraction stages (it answers them while Bedrock refuses). No longer a writer: CIS 383 (route control version 7, 2026-11-06) removed it from every writer route | Judge, audit and check prompts on tour and tenant content | No (DM-6.4) | US `[to be confirmed]` | `[to be confirmed]`; abuse-monitoring logs kept up to 30 days unless zero retention is approved | CIS `CONTEXT.md:160-176`; secret `aa-cis/dev/openai-key` ([secrets register](../security/secrets-register.md)); CRM research `04-…md:162-165` |
| Jev (Typesafe API) | Content decisions | Tour text; tenant text only for tenants on `shared.jev_tenant_allowlist` | No (DM-6.4) | `[to be confirmed]` | **Open contract item:** DM-6.4 requires a DPA / zero-retention agreement before tenant content is sent (ADR 0001) | CIS `shared/secrets.py:70-86`; secret `aa-cis/dev/typesafe` ([secrets register](../security/secrets-register.md)); CIS `CONTEXT.md:197-210` |
| Sentry | Error tracking for CIS api and worker (live, AA-870); CIS admin UI SDK present | Error events: stack traces, redacted URLs, allowlisted headers; no bodies, no cookies, no default PII | Should be none; see note 1 | US (organisation region `us.sentry.io`, read 2026-11-05) | `[to be confirmed]` | CIS `shared/sentry_init.py:6-9`, `:66-79`, `:96-108`; `api/main.py:77`; `worker/__main__.py:17`; `frontend/package.json:12`; portal has none (`CONTEXT.md:119`); TP and BK: no SDK |
| Amazon SES (acc2) | E-mail: Booking new-inquiry mail to staff; CIS staff invitations; CIS ops alerts; Cognito sign-in codes | Traveller name, e-mail, phone (Booking mail); staff addresses | Yes | us-west-1 | Part of AWS | BK `backend/app/mailer.py:1-9`, `notifications/staff_email.py:1-16`; CIS `shared/aws_client/ses_mailer.py:1-26`; INF `identity.tf:34` |
| Amazon SNS (acc2) | Alarm e-mail subscriptions | Alert-recipient addresses | Yes (staff) | us-west-1 | Part of AWS | INF `observability.tf:53`; CIS `api/services/alert_recipients.py` |
| Amazon Cognito (acc2) | Staff sign-in (WORKFORCE, live); EXTERNAL pool defined for future customer and tenant sign-in, with Google and Facebook identity providers created only when their client variables are set | Staff e-mail, `sub`, sign-in events | Yes (staff) | us-west-1 | Part of AWS | INF `identity.tf:344`, `:421`, `:524`, `:545`; EXTERNAL native sign-up refused until a flag is set (`identity.tf:36-38`, `:45`); no live app signs travellers in through EXTERNAL yet (no Cognito reference in TripPlanner on main) |
| Vercel (Hobby plan): **left on 2026-11-08** | None any more. Hosted the tenant portal (moved to ECS 2026-10-28), the CIS admin and the Booking admin (moved to ECS 2026-11-07) and TripPlanner (moved to ECS behind CloudFront 2026-11-08); every project deleted. Until then it saw page requests and IP, and the TripPlanner BFF carried the inquiry form in transit | — | No (since 2026-11-08) | — | None needed; plan decision D-18 is moot | [TripPlanner cut-over runbook](../ops/runbooks/tripplanner-web-ecs-cutover.md) §4; [DPA Annex 3](dpa-annex-3-subprocessors.md) §4 |
| Mapbox | Map tiles and directions in the TripPlanner browser | IP address, map area viewed | IP only | Global | `[to be confirmed]` | TP `frontend/lib/mapbox.ts:119`; TP `/privacy` §6 |
| Geoapify | Geocoding of place names (CIS worker) | Place names | No | `[to be confirmed]` | `[to be confirmed]` | CIS `shared/secrets.py:89-106` |
| DataForSEO | SEO search demand (CIS api and worker) | Keywords | No | `[to be confirmed]` | `[to be confirmed]` | [Secrets register](../security/secrets-register.md) row `aa-cis/dev/dataforseo` |
| Google (Drive API key) | Reads tour photo originals | Photos | No | Google | — | Secrets register row `aa-cis/dev/gdrive-photo-reader` |
| DreamHost | Mail host of adventure.asia: staff mailboxes, the published contact `info@adventure.asia`, possibly the Booking new-inquiry inbox | Traveller contact data if the inquiry inbox or a privacy request lands there | `[to be confirmed]` | `[to be confirmed]` | `[to be confirmed]` | INF `identity.tf:22-23`; TP `frontend/lib/legal.ts` (`LEGAL_CONTACT_EMAIL`) |
| Zoho | Mail / business tooling (secrets register vendor row `vendor:zoho`); which company mailbox it holds is not recorded | Only if an agency, a traveller or a privacy request writes to a mailbox it hosts | `[to be confirmed]` | `[to be confirmed]` | `[to be confirmed]` | [Secrets register](../security/secrets-register.md), "Vendors and accounts"; [DPA Annex 3](dpa-annex-3-subprocessors.md) §1.3 |
| GitHub (Free plan) | Code and CI | Code, CI logs | No traveller PII | US | — | CIO guide vendor table |
| Namecheap | Domain registrar (DNS records are in Route 53) | Domain registration | No | — | — | ADR 0006a `:163` |
| Linear, Notion, Atlassian Jira | Work tracking and notes | Work items | Staff names only. Linear would hold traveller PII if `support@` mail were routed into it (packet domain 9) | — | — | CIO guide vendor table |

**Not AA sub-processors:** the tenant's own channels (WordPress sites, Facebook Pages through Meta). AA publishes
there only on the tenant's instruction with credentials the tenant supplies; the tenant chose those providers
(AA-820 draft §1 "Who publishes"; portal `/privacy` §6 "Your channels").

**Not active:** Langfuse (LLM tracing) is commented out in Terraform (INF `modules/secrets/main.tf:55`); not a sub-processor today.

**Analytics:** none. No analytics or tag SDK is on main in the three app repos (grep for `@vercel/analytics`,
`speed-insights`, `gtag`, `googletagmanager`, `posthog`, `mixpanel`, `plausible`, `hotjar`, `clarity`, `amplitude`:
0 hits, 2026-10-21). AA-Partner, created after that check: the same grep on `main` `923e206` (2026-10-25) has only
false positives ("plausible" in two code comments, `has-tostringtag` in the lockfiles, one integrity hash). Both privacy pages say "no advertising or analytics cookies", which matches.

Notes:

1. **Sentry and personal data.** `send_default_pii=False`, request bodies and cookies dropped, headers reduced to an
   allowlist, key-like query values redacted (CIS `shared/sentry_init.py`). The init does not set
   `include_local_variables`; the Python SDK's default attaches stack-frame local variables, which can hold a staff
   e-mail or tenant text. To confirm against the SDK docs and decide (CIS code follow-up). The admin UI SDK
   (`frontend/sentry.client.config.ts:3-8`) sends only when its DSN variable is set in the admin's environment (the ECS task since 2026-11-07); not checked here.
2. **TripPlanner and CIS.** TripPlanner photo URLs point at the CIS public API (TP `backend/config.py:45`), so a
   traveller's browser sends requests to a Sentry-instrumented process. Sentry collects no IP by default.

### Page copy follow-ups (app PR, not this register)

The live draft pages were compared with this list on 2026-10-21 (TP `c497489`, CIS `6e00458d`):

| # | Page | Gap | Owner repo |
|---|---|---|---|
| 1 | TripPlanner and portal `/privacy` §6 | Sentry is not named (portal requests reach the CIS api; TripPlanner photos load from it) | TP, CIS |
| 2 | Portal `/privacy` §5 | "The full list of AI providers is [to be confirmed]": the list is above (Bedrock with Claude and GPT models, OpenAI API last resort, Jev) | CIS |
| 3 | TripPlanner `/privacy` §6 | The mail host of the staff inquiry inbox (DreamHost, if adventure.asia) is not named `[to be confirmed]` | TP |
| 4 | TripPlanner `/privacy` §6 | "The full list of service providers will be kept in a register [to be confirmed]": the register exists (private); the page could offer the list on request | TP |
| 5 | CIS code, not copy | Sentry `include_local_variables` (note 1) | CIS |

### Tenant CRM (open)

The partner CRM (AA-Partner, schema `crm`) runs on Dev and holds tagged personal data: travellers (identity,
passport, emergency contact), health flags, messages, proposals, signatures and sign-in codes. Those columns appear
in the column inventory above with RoPA row **none**. The CRM legal track (DM-6.8) adds its RoPA rows and its
providers (messaging, e-signature, payments, calendars). Agencies bring their own vendor accounts, so whether each
provider is an AA sub-processor is `[to be confirmed]` with counsel. Until then this register does not cover the CRM.

## (c) Decisions log

The business owner's decisions on the [readiness packet](readiness-packet.md) are recorded here, one row each. A row
marked **interim default** is a choice the tech lead adopted in place of an answer the business owner has not given
yet; it is how the system runs today, and **the business owner can change it** at any time on the decision page.

| Date | Decision | Who | Evidence |
|---|---|---|---|
| 2026-12-08 | **No minimum number of travellers: AA runs a tour for any party, one traveller included.** AA sells FIT only (2026-12-04), so no AA rule, term or fee depends on the party size: a request for 1 traveller is quoted, priced and confirmed like any other. A supplier (DMC) may still state its own minimum; AA records it, prices a smaller party from that supplier's smallest group size (with the single supplement for a traveller alone in a room), asks the supplier to confirm, and passes a different price on as the final price. The agency never sees a supplier minimum as a condition. The 2026-12-02 row "group size on request" no longer applies. | Business owner (Jira PR-35 item 1, 2026-12-07); tech lead (record) | [ADR 0024](../adr/0024-contract-driven-b2b-policies.md) Note S308; contract booking.b2b.v1 1.21; AA-Booking `docs/implementation-notes/AA-1355-fit-any-party.md` (inventory) |
| 2026-12-04 | **Superseded on 2026-12-05 (next row): the legal guard (free cancel above 8 %) is removed; kept as history.** **Supplier price changes after AA's provisional quote apply at once, with a legal guard (decision D4b = C).** Every AA quote to an agency is provisional until AA confirms with its suppliers. When a supplier (DMC) confirms at a new net, AA prices the agency's hold again with the same margin and **applies the new price at once, up or down, and tells the agency** in both cases. Legal guard: while the agency has not held the quote yet, the new price is simply the price it holds at. Once the agency holds it, a rise of **more than 8 %** over the price it held at still applies, but gives the agency a **right to cancel the booking at no charge**; AA records the right on the booking, tells the agency and charges no cancellation fee for that booking. The 8 % is a Booking policy value (Pricing > Policy, changed only by the administrator with a second person's approval, audited), so counsel's advice per market lowers it without code; it can never be set above 8 %, the legal maximum (the same bound as the surcharge free-cancel value). Why 8 %: the EU Package Travel Directive (2015/2302) and the UK Package Travel Regulations 2018 let the traveller withdraw free of charge when the package price rises by more than 8 %; the agency is the organiser towards its traveller (ADR 0019), and the guard keeps the agency from paying AA a fee for a booking its traveller may leave free. Open points for counsel `[to be confirmed]`: (1) whether 8 % is right for each market AA sells to, and whether a lower figure is needed anywhere; (2) the right has no response window today (it lasts until the trip), so whether the agency contract should set one; (3) a partial cancellation (fewer travellers) is not covered by the right; (4) the agency contract wording: "AA prices are provisional until AA confirms with its suppliers; a confirmed change applies at once and AA informs the agency; a rise of more than the stated percentage after the hold allows the agency to cancel without a fee"; (5) AA's own exposure: the supplier's cancellation terms still bind AA when the agency cancels free. | Business owner (D4b = C, meeting of 2026-12-04); tech lead (legal guard and 8 %, approved 2026-12-04) | [Meeting record](../audits/2026-12-04-S304-session/meeting-decisions.md) D4b; S304 advisory item "meeting-plan" (option C with the legal guard); [ADR 0023](../adr/0023-provisional-and-final-b2b-quote.md) decisions 3 and 7; contract booking.b2b.v1 1.18 (`FinalQuote.free_cancel`, `fee_basis.free_cancel`); Booking policy value `final_quote_free_cancel_increase_pct` (seeded by migration bk-083); AA-Booking and AA-Partner `docs/implementation-notes/AA-1359.md` |
| 2026-12-05 | **Supplier price changes after AA's provisional quote apply at once and the agency decides; no free-cancel right (replaces the legal guard of 2026-12-04).** When a supplier (DMC) confirms at a new net, AA still prices the agency's hold again with the same margin and applies the new price at once, up or down, and tells the agency in the CRM with the first quote and the new price. The agency then decides what to do; there is no percentage rule and no right to cancel at no charge: a cancellation after a change follows the booking's normal cancellation policy and fees. The Booking policy value of 8 % is retired (its records stay as history) and the contract fields that carried the right are deprecated (never sent). Why: the tech lead prefers the agency to decide on clear, immediate information; the agency is the organiser towards its traveller under the EU Package Travel Directive and the UK Package Travel Regulations (ADR 0019), and AA's duty is to report every change at once and clearly. Open points for counsel `[to be confirmed]`: (1) the agency contract wording: "AA prices are provisional until AA confirms with its suppliers; a confirmed change applies at once and AA informs the agency, who decides; a cancellation follows AA's cancellation terms"; (2) whether any market requires AA to offer the agency more than its normal cancellation terms after a price rise. Data filter, both ways (data standards, "B2B data filter policy"): no traveller identity goes from the agency to a supplier, and no supplier identity, contact, notes, answer reference, net or margin comes back to the agency (a service voucher names the provider and its confirmation number for the traveller). | Tech lead (05/12/2026, S305) | [ADR 0023](../adr/0023-provisional-and-final-b2b-quote.md) Note S305; contract booking.b2b.v1 1.19 (`FinalQuote.free_cancel`, `fee_basis.free_cancel` deprecated); [data standards](../architecture/data-standards/02-data-management.md) "B2B data filter policy"; AA-Booking and AA-Partner `docs/implementation-notes/AA-1355-no-free-cancel.md` |
| 2026-12-02 | **Agency content and Jev (TypeSafe): not now.** No agency's content is sent to Jev, so no DPA or zero-retention agreement with TypeSafe is needed today. Jev reads AA's own catalogue content and, at most, AA's own test agencies; a real agency is put on the allowlist only after such an agreement. Proposed again when a Jev check of agency drafts is worth running in production. **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Agency content and Jev", recommended option; `shared.jev_tenant_allowlist` empty on Dev (CIS admin Decisions, read 2026-12-02); [DPA Annex 3](dpa-annex-3-subprocessors.md) §1.2 Jev row; CIS `docs/calibration/owner-answers-jev-review.md` Q5, Q6 |
| 2026-12-02 | **Agency management (suspend, offboard, restore) accepted as built**, including the exit windows of [DPA](dpa.md) 11.1: 30 days for the Content studio, Booking B2B and the Trip Planner, 90 days for the CRM, then deletion by a dry-run, approved process. Known gap kept open: the agency owner cannot download the CRM export during the exit window yet (AA-1093), so AA asks the owner to export before offboarding. Counsel still reviews the windows (DPA counsel point C7). **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Agency management"; Jira PR-18 screenshots; [DPA](dpa.md) 11.1, counsel point C7 |
| 2026-12-02 | **Elephant-riding tours stay held** under the business owner's own policy of 2026-10-08: content kept as is, off sale (48 tours since 2026-11-11) until a reviewer reads each one, no deadline. The other tours waiting in the Review Queue (25 on 2026-12-02) wait the same way. Nothing changes in the system. **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Held tours"; root ADR 0020 D8 |
| 2026-12-02 | **Writing quality sign-off by the AI reader panel.** The business owner does not need to read the sample agency blog posts or the brand-voice samples (both written for AA's fictional test brands); the AI reader panel is the sign-off step, and brand voice is tuned from the first real agency's own edits. The blog item closes only when the re-measure passes: 0 of 12 posts with an unsupported promise and at least 30 % passing on the first draft (AA-1169). **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Writing quality sign-off"; AA-1169 re-measure |
| 2026-12-02 | **The business owner's answers to the Jev review (2026-10-01) recorded** as a reviewed calibration input, with the gaps against the live floors and follow-up proposals (keyword baskets, generic questions, country by day share). Question 4 dropped (not clear); question 6 answered by the first row of this table. | Business owner (answers); tech lead (record) | CIS `docs/calibration/owner-answers-jev-review.md` |
| 2026-12-02 | **Legal review timing, option C as it runs: use the drafts now, one counsel review of the whole set before the first agency puts real data in or pays.** The drafts in use are the partner terms (v0.7 on the agency portal), the [AI Schedule](tenant-ai-schedule.md) v1.0, the [DPA](dpa.md) v0.5 with its annexes and the privacy obligations table on CIS Compliance readiness (29 market rows, 60 obligations under 8 laws, 17 marked for counsel). The obligations-table ask is merged into this row. Until counsel has read them, the app pages keep "pending legal review", and no real agency data and no payment come in (go-live gate GL-16). Open: the business owner chooses counsel and timing (counsel's country follows the contracting entity, still open); the tech lead assembles one counsel pack about a week after that choice. A DPA is signed with an agency before its real data in every case. **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Legal review timing", recommended option; ADR 0019 b20; [pilot contract set](pilot-contract-set.md) §1; go-live gate GL-16 |
| 2026-12-02 | **The five starting legal rules kept as they run:** (1) the commitment "AA sells only to partner agencies, never directly to travellers, and never uses agency customer data for marketing"; (2) the agency is the controller of its customers' data and AA the processor ([DPA](dpa.md)); (3) data hosted in the United States with standard contractual clauses, EU hosting only when a contract requires it, at a price; (4) the agency stays the tour organiser, AA provides tour and supplier information; (5) a tax question page to the accountant before the first invoice to a foreign agency, contracts say "prices exclude tax", and software fees and tour settlements go on two kinds of invoice. Open: counsel reviews the wording in the common pack (row above); the tax question page goes to the accountant; the information pack for EU agencies is written before the first EU agency. **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Five starting legal rules", recommended option; ADR 0019 b1, b9, b11, b12, b17 |
| 2026-12-02 | **Booking terms and agency prices confirmed as they run:** deposit and balance, cancellation fees, holds and their extension, quote validity, group size on request, invoice and overdue terms, as set in Booking (policy and pricing-rule screens, second-person approval, versioned) and shown to agencies in the CRM box "Booking conditions with AA". This page does not copy the numbers; Booking's settings are the source. They go into the commercial schedule of the agency contract. Open: three approved settings the system does not enforce yet (no refund for festive bookings close to departure, the exchange-rate surcharge, the group deposit) stay contract-only until enforcement is built, and which deposit applies to a group booking is still to settle; counsel reads the schedule with the contract. **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Booking terms and agency prices", recommended option; ADR 0019 b15, b16; Booking agency price tiers (bk-043); [business owner guide](../guides/business-owner-onboarding-and-pricing.md) Part C |
| 2026-12-02 | **Agency's own CRM connection: only on demand.** Agencies use AA's CRM or the Content studio price pages for prices, quotes and holds; a direct connection from an agency's own CRM is built only when a named agency asks, with its own cost approval (about 6 USD a month per connected agency plus a small per-call amount). Nothing is built or spent today. **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page item "Agency's own CRM connection", recommended option; ADR 0019 d6 (agency machine API deferred) |
| 2026-12-02 | **Plan prices: the price list that runs today** (the tech lead's option B of 2026-11-16) is the price list at launch, with its AI allowance per plan and its offers; the public sales page already shows it. The values live in CIS Plans & add-ons and Platform Settings (versioned, audited), listed in the ADR 0019 S282 amendment; this page does not copy them. Prices are reviewed after 12 months or after the first 3 paying agencies; the earlier higher list stays a reference for Enterprise talks. **Amended 2026-12-02 by the business owner: no plan fees at launch.** Every agency that is not internal uses the products free so that real usage data can be collected; the list above is a reference price only (shown as such on the Content studio Billing card and the public sales page). It is the CIS Platform › Settings value `cis.billing.plan_fees_mode` = `reference_only` (maker-checker, audited); switching it to `charge` bills the list again. The AI allowance per plan is unchanged. | Business owner (plan fees at zero, 2026-12-02); tech lead (the list, interim default) | Decision page item "Plan price list", recommended option; ADR 0019 amendment S282 and note S303; AA-1370; AA-Website `content/pricing.json` (`plan_fees_mode`) |
| 2026-12-02 | **Commercial numbers kept as they run:** AI allowance per plan with a soft stop and no overage billing; agency tiers with 0 / 3 / 6 % discounts; suggested retail price = agency net price + 25 %; "Powered by AA" optional and off by default. The 150 USD monthly cap on the Anthropic account is already applied in the AI gateway. All are data an administrator changes without code. **Interim default; the business owner can change it.** | Tech lead (interim default) | Decision page items "Plan price list" and "Booking terms and agency prices"; ADR 0019 b8, b15, b19 and the S282 amendment |

## (d) Data-subject requests log

One row per access, correction, deletion, objection or consent-withdrawal request, written the day it arrives
([DSAR and erasure runbook](dsar-erasure-runbook.md) step 1.2). **No name, e-mail or phone here:** refer to the mail
thread by its date and subject.

| Received | Type | Mail thread (date, subject) | Identity checked | Answered | Erasure run (retention log row) |
|---|---|---|---|---|---|
| | | | | | |
