# S300 — tech-lead hand steps done by the agent (lane lhand, 01/12/2026)

Tech lead, S300: "for the steps that wait on me, find a way to do them yourself". Every write below was made on Dev
as the Dev-only E2E owner `e2e-owner@e2e-mail.lumiguides.it.com` (root ADR 0006a A10h: CIS administrator with the
owner marker, Booking admin; its audit rows name it "E2E owner (agent, Dev only)"), signed in through the company
managed login with an e-mail code read from `inbound-admin/` under the MFA admin profile (never printed or stored).
No control that is human-only by design was bypassed (see the last column). Times are UTC (30/11 23:3x UTC =
01/12 06:3x Vietnam time). Account IDs are masked in the screenshots and absent from the JSON files.

| # | Step | Result | Control that applied | Evidence |
|---|---|---|---|---|
| 1 | AA-1197 Close month October 2026 + sealed PDF | **done** 23:38: all four accounts closed (infra 213.87 USD, LLM fallback 0.20, LLM serving 0.76, management 0.08; revision 1). Close answered `pdf_seal.state = sealed`; each October PDF now downloads with `X-Pdf-Seal: match` (before: `not_closed`), `X-Pdf-Sha256` = the stored seal hash = the hash of the bytes; a second download gives the same hash. A second close of infra → 409 `bill_closed` (frozen). | built-in admin role + verified company sign-in (`admin_aws_bills.close_bill`); not a two-person rule | `aa1197-close-and-seal.json`, `aa1197-monthly-bills-october-closed.png` |
| 2 | DM-7.5 / DM-7.2 first live run of `retention_ops_sample`, `retention_ops_event`, `retention_ops_external_check` | **done** 23:39–23:40. Latest scheduled DRY RUN (30/11 21:00) and a fresh manual DRY RUN (23:39): **0 candidates** for all three (windows 30 d / 30 d after end / 14 d; cutoffs 31/10, 31/10, 16/11; table sizes about 25.8k, 302 and 4.4k rows). Manual live run per kind with `max_rows` = 1 (the route's floor; approved count 0): mode `live`, **0 rows deleted**. Scheduled runs are now `live` for all three (they delete within the 2x growth rule, floor 5,000 rows, else HELD). Real deletions start when rows age past the windows: external checks within days (no row was older than 16/11 at the run), samples and events late December. | `ops.write` (admin) on `POST /admin/job-runner/retention/run`; the data standard names the tech lead as approver (DM-7.2 count, DM-7.5 window) — done on his S300 delegation; the window rows in data standards Part B §7 still say "pending the tech lead" (doc amendment below). Way back: change a window setting → the next scheduled run is a DRY RUN again. | `dm75-retention-dry-and-live.json` |
| 3 | AA-1157 view as a lower role (CIS Content, Booking Product, ops & accounting) | **done** 23:41–23:42. CIS: session `custom_content`, read only, banner "Viewing as Content · Read only … Ends in 14:06 · Back"; write probe 403 `view_as_read_only`; Platform › Roles API 403; Back (banner button) → `DELETE /api/view-as/roles` 200, session `admin` again. Booking: banner "Viewing as Product, ops & accounting · Read only …"; staff/me role `custom_product_ops_accounting`; write probe 403 `view_as_read_only`; Back 200, role `admin`, `view_as` null. Sign-in cookies identical (hashed) before and after in both apps. Audit: CIS `staff.view_as_started` (23:41:11, details: viewer admin, target `custom_content`, 18 capabilities) and `staff.view_as_ended` (23:42:07, `ended_by_staff`), same session id, hash-chained rows; Booking `staff.view_as_started` (23:41:13, 25 capabilities) and `staff.view_as_ended` (23:41:20). | owner marker (A10h E2E owner holds it on Dev); not a human-only control. Note: the Done-when asked for the tech lead's own account; this run is the agent's owner identity | `aa1157-view-as.json`, `aa1157-cis-view-as-content-banner.png`, `aa1157-cis-view-as-back.png`, `aa1157-booking-view-as-banner.png` |
| 4 | AA-1154 "I ran this" on one proposed card | **done** 23:40:31: card `check-research_month_spend:observe` ("Do nothing now and watch", R0) recorded, run 1, checkpoints +10 / +30 min. Every open Needs-attention item (6) offered only the observe card, which has no measure, so its checks end `unclear` by design and the "right n of m" line counts it as recorded, not checked. Checks: see the table below. | the card's own capability (`ops.write` for a step with no API); the business owner is refused; not human-only | `aa1154-assist-run.json` |
| 5 | AA-1169 read of the 12 samples of `w5-t9-r2` | **done as an agent panel**: contract text 0/12; unsupported trip promises 1 clear (t9b-029) → criterion not met as written; decision proposed to the tech lead | Lab tenant-text read (`tenant_content.read`), logged for ai_ops by the API; all items synthetic agencies | `../aa1169-panel/README.md` |
| 6 | OC-074 `cis.seo.research_auto_enabled` = true from 01/12 | **already set, no write**: value `true`, approved version 1, effective from 16/11/2026 13:42 UTC (proposed and self-approved by the tech lead, two-person approval off; reason "approved automatic research from 01/12 under the 5 USD monthly cap"). It has been in force since 16/11, not from 01/12; no automatic run happened yet because November research spend (12.53 USD) was over the 5 USD month cap (status page: `research_auto_capped`). The cap resets with the UTC month, so the first automatic run can start in the next nightly window. | maker-checker key; two-person approval is off on Dev | (settings read in the lane scratch; no change) |
| 7 | AA-1184 import `docs/ops/calendar.ics` into Google Calendar | **not done (hand step)**. The Google Calendar connector is not signed in for this session. The Notion Calendar connector reaches only the tech lead's personal Google account; creating the 43 events (8 recurring, 17 with reminders) one by one there would drop the .ics UIDs (a later re-import would duplicate them) and put company ops dates into a personal calendar, so it was left for the tech lead. | — | — |
| 8 | D7 (capacity review R5) first live run of `retention_tenant_api_usage` (90 days, monthly rollup, archive) | **done** 01:48–01:54 (lane lops). Latest scheduled DRY RUN (30/11 21:00) and a fresh manual DRY RUN (01:48): **0 candidates** (cutoff 02/09; oldest row 16/09; about 245k rows; rollup pending 0). Manual live run, `max_rows` = 1 (route floor; approved count 0): mode `live`, **0 rows deleted**, rollup rows 0. Scheduled runs now `live`. Forecast (override DRY RUNs, counts only): deletions start with the 16/12 run (rows of 16/09: 60) and stay under the 5,000-row floor until **31/12, the first expected HELD run** (rows of 01/10: 5,216 against an allowance of 5,000 after the 30/12 run's 729); after it, a DRY RUN and a manual live run with the approved count. | `ops.write` (admin) on the same route as step 2, tech lead's S300 approval of D7 | `d7-tenant-api-usage.json` |

## Step 4 checks (+10 / +30 min)

Read through `GET /api/admin/ops-assist/runs` and `/track` (status sampler, no model, $0):

| Checkpoint | Taken at (UTC) | Late | Verdict |
|---|---|---|---|
| +10 min | 30/11 23:51:46 | no | unclear (the card has no measure) |
| +30 min | 01/12 00:11:50 | no | unclear |

Run verdict `unclear`, checked 00:11:50. "Right n of m" (7 days): recorded 1, open 0, checked 0, hits 0, unclear 1 —
"In the last 7 days 1 action card(s) were marked as done; none has a clear checked outcome yet." The A2 path (record →
both checkpoints → verdict → track line) ran end to end; a counted "right n of m" needs a card with a measure, which
only the incident playbooks build (none was open on 01/12).

## Doc amendment to make with the root PR (DM-7.5)

Data standards Part B §7 (`docs/architecture/data-standards/02-data-management.md`), rows `acp_shared.ops_sample` ("Approval: pending the tech lead"),
`acp_shared.ops_event` and `acp_shared.ops_external_check` ("Nothing is deleted until the tech lead approves the window"): replace that wording with
"**Approved:** S300 (01/12/2026), first manual live run with the approved DRY RUN count (0 rows) on the tech lead's
delegation", and record it in the version table. The tech lead confirms the wording in the S300 review.

## Dev data and writes made

- Four October 2026 bills closed (irreversible by design; corrections become new revisions) and their PDFs sealed.
- Six retention jobs (three DRY RUN, three live, 0 rows deleted); scheduled runs of the three kinds now live.
- One `acp_shared.ops_assist_run` row (run 1).
- Step 8: 49 `retention_tenant_api_usage` jobs (one manual DRY RUN, 47 manual-override DRY RUNs for the forecast, counts
  only, one live run, 0 rows deleted); the kind's scheduled runs are now live.
- One CIS and one Booking view-as session (started and ended) with their audit rows; two refused write probes.
- Writing Lab item reads (12, logged for ai_ops). No model call, $0 for every step.
