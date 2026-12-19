---
id: OPS-08-loadtest-cis-tp
title: Run the bounded load test of CIS and TripPlanner
description: The go-live load test of the CIS API and the TripPlanner browse path on Dev with no model call - limits, pre-checks, the guarded runner, how to read the result against the C1.3 latency objectives, and where to record it.
type: how-to
status: draft
owner: nghiep
audience: [engineer, devops, agent]
applies_to: [aa-cis-api, tripplanner-lambda, tripplanner-frontend, aa-cis-dev-db]
last_reviewed: 2026-12-09
review_every_days: 90
last_tested: 2026-12-19
tested_where: dev-acc2
tested_evidence: docs/audits/2026-12-19-S316-loadtest-cis-tp/k6-summary.json (S316, GL-12)
related: [OPS-08, ARCH-08-scaling, PROD-01-go-live-gate, AA-1117]
---

# Run the bounded load test of CIS and TripPlanner

> [!NOTE]
> Tested on Dev on 2026-12-19 (S316): precheck, run and SLO read end to end; summary in
> `docs/audits/2026-12-19-S316-loadtest-cis-tp/k6-summary.json`. Check each step again before a prod run.

Go-live gate line GL-12 asks for a bounded load test of CIS and TripPlanner with no model call, its results and the
read of the objectives recorded. The CRM has its own test (AA-Partner `loadtest/`, run in S269); this one copies its
method. Only the orchestrating agent or the tech lead runs it, never CI, never a lane.

| File | What |
|---|---|
| [`tools/ops/loadtest_cis_tp.py`](../../../tools/ops/loadtest_cis_tp.py) | the runner: pre-checks, starts k6, re-checks the guards every 30 s, stops k6 on any abort condition |
| [`tools/ops/loadtest/cis_tp_load.js`](../../../tools/ops/loadtest/cis_tp_load.js) | the k6 script: scenario `cis` (Content studio pool and version list of one synthetic agency) and `tp` (the planner web's browse reads), each at a constant rate |

## Why it is safe on the shared database

- **Reads only, no model call.** CIS: `GET /v1/tours/pool` (pages, with and without a country filter) and
  `GET /v1/tours/my-versions`. TripPlanner: `GET /api/browse?resource=countries|catalog-tours|by-country` on the
  planner web, which calls the browse Lambda. `search` (an embedding call), narration, chat and every `/api/trip` path
  are never called; a unit test holds it. The one write is the sign-in itself: the session exchange records one
  `tenant.login` audit row on the E2E tenant per run.
- **Small, fixed load.** At most 3 requests a second to CIS and 9 to TripPlanner for 4 to 10 minutes. Those ceilings
  are the per-address edge rate rules (1000 requests per 5 minutes on `api-cis`, 3000 on the planner host): above them
  one workstation would measure WAF blocks, not the service. A higher load needs several source addresses or a
  temporary edge exemption, both a tech lead decision.
- **Connections.** The load reaches the database only through the CIS API pools and the browse Lambda (reserved
  concurrency 15, pool size 1): the C2.2 connection budget holds whatever the test does.
- **Hard stops,** before the start and every 30 s: the account is Dev; CIS `/health/ready` and the planner web
  `/api/health` answer 200; `shared.job`, `booking.job` and `crm.job` idle by their newest sampler lines (a missing or
  stale line stops the run; the CIS due/running and starved conditions need two lines in a row, as in the CRM test,
  and a due row or starved kind counts only once it waited past `--due-grace-seconds`, see "Before the run");
  no CIS, Booking, CRM or TripPlanner alarm in ALARM; an error rate above 1 % on either side (k6 `abortOnFail`); the
  Content studio session valid for the run + 2 minutes; a wall clock of the duration + 2 minutes.

## How the CIS side signs in

CIS `/v1/tours/*` accepts only a Content studio **tenant session** (a CIS JWT from `POST /auth/tenant-session`), not a
partner-pool access token, and that session lives at most **15 minutes** (never past the partner token's own expiry).
So the runner does the exchange itself:

- `precheck` reads `GET /auth/tenant-memberships` with the partner token (no write) and refuses unless the identity
  holds an active Content studio membership on `--tenant-id`; on a refusal it lists the identity's tenants (names and
  ids) so the right synthetic tenant can be picked.
- `run` calls `POST /auth/tenant-session` with `{"tenant_id": <--tenant-id>}` right before k6 starts, checks the
  session outlives the run + 2 minutes, writes it to a `0600` session file (`--session-file`, default
  `<partner token file>.cis-session`) and deletes that file when the run ends. The longest run (10 minutes) + 2
  minutes fits one session; there is no refresh during a run.
- The identity is the **E2E Content studio user** (`get_token.py --identity studio`, an owner of the E2E Content
  studio tenant, used by the read-only UAT scenarios). The CRM load-test identity `lt-agent` has no Content studio
  membership: CIS answers 403 `no_membership`. Never an identity of the pilot agency.

## Before the run (orchestrator)

1. No wave open, no DB Migrate / Migration Apply / Terraform Apply running, no deploy in progress (any repo).
2. Every job table idle by the Infra idle gate:
   `gh workflow run terraform-apply.yml -R AdventureAsia365-Ecosys/AA-CIS-Infra --ref main -f idle_gate_check=true`,
   then wait for the run: green = idle, red = stop here.
3. A partner-pool access token of the E2E Content studio user, written to a `0600` file under `.tmp-session/`:
   `python3 apps/AA-Partner/loadtest/get_token.py --identity studio --out .tmp-session/lt-cis-partner-token` (the
   `--identity` option ships with AA-1117 in AA-Partner; the token lives 30 minutes; the runner wants the run + 3 minutes left, so sign in just before `precheck` and `run`).
4. The synthetic tenant id: run `precheck` once with any UUID as `--tenant-id`; the refusal lists the identity's
   tenants. Take the E2E tenant's id (an invented name, never the pilot agency).
5. Two or three country names from `https://tripplanner.<zone>/api/browse?resource=countries`.
6. k6 v0.57 or newer on the PATH (or `--k6 <path>`), and an AWS session of the Dev account (`aa365-sso`).
7. What "idle" means for CIS. The CIS sampler line always shows a few due rows: the scheduler's recurring kinds and the
   sampler's own next run (`ops_status_sample`) become due on every tick, so a quiet Dev reads `queued_due` 1 to 4,
   `running` 0, `oldest_queued_age_seconds` 0 and those kinds under `starved` with `age_s` 0. The runner therefore
   counts a due row as busy only when it has waited longer than `--due-grace-seconds` (default 120, at most 300: one
   sampler interval), ignores a starved kind whose `age_s` is below the grace, and never counts `ops_status_sample`.
   It counts rows, not only ages: every due row that the `starved` map does not show as such a fresh tick is busy, so
   rows of a kind the capacity backpressure or the bulk pause holds (`held_kinds` on the line) always refuse.
   A running row is always busy; a missing, stale or unreadable line (or a `starved` entry without a readable `age_s`)
   still refuses. Leave the grace at its default; a refusal that names a kind past the grace is a real backlog: wait for
   it or find why it is stuck, do not raise the grace to get past it.

## Run

`precheck` checks everything and starts nothing (exit 0 = ready, 2 = refused with the reasons printed):

```bash
python3 tools/ops/loadtest_cis_tp.py precheck --cis-origin https://api-cis.lumiguides.it.com --tp-origin https://tripplanner.lumiguides.it.com --partner-token-file .tmp-session/lt-cis-partner-token --tenant-id <E2E tenant id> --tp-country <name> --tp-country <name> --expect-account <Dev account id>
```

Then the run (default 8 minutes, CIS 2 and TripPlanner 6 requests a second):

```bash
python3 tools/ops/loadtest_cis_tp.py run --cis-origin https://api-cis.lumiguides.it.com --tp-origin https://tripplanner.lumiguides.it.com --partner-token-file .tmp-session/lt-cis-partner-token --tenant-id <E2E tenant id> --tp-country <name> --tp-country <name> --expect-account <Dev account id> --summary-file .tmp-session/lt-cis-tp-summary.json
```

Exit codes: 0 every threshold held; 4 k6 finished but a threshold (an objective) failed; 3 aborted by a guard (the
reasons are printed); 2 refused before the start (a precheck failure, or the session exchange refused or too short:
sign in again and rerun).

## Read the result

The summary file holds k6's metrics only (no token, no response body). Against data standards C1.3:

- `http_req_duration{side:cis}` p(95) below 800 ms and `http_req_duration{side:tp}` p(95) below 800 ms;
- `cis_errors` and `tp_errors` rates below 1 %. A 403 on CIS means the edge rate rule blocked the address: lower
  `--cis-rps`, never raise the ceiling in the script;
- the CIS status page (Ecosystem status) shows the availability burn of the window, and the capacity review query
  (C8) shows the `cis_app` and `tripplanner` connection peaks of the window.

## Record it

Put the summary's `http_req_duration` (per side), the error rates, the request counts and the date in
`docs/audits/<date>-S<nnn>-loadtest-cis-tp/k6-summary.json` (numbers only), update `last_tested`, `tested_where` and
`tested_evidence` of this page, and give go-live gate line GL-12 the file as its proof
(`python3 tools/ops/golive_gate.py render --write`, then `check`). Nothing to clean on AWS: the test wrote nothing.
Delete the partner token file (the runner already deleted the session file).
