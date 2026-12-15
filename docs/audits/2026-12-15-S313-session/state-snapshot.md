# State snapshot — 15/12/2026 21:03 (giờ máy), 2026-12-15 14:03 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 15/12 21:03 (aa365-sso): 4 DRIFT, 1 UNKNOWN, 1 WARN, 6 OK
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-f20ca3e6d299)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 546, tp-037, bk-099, crm-106
UNKNOWN jobs       crm.job: not read (timed out after 900s)
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 439, acc2 74, acc3 5, anthropic-direct 321, openai-direct 1, typesafe 7893; 24h errors 6; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (3 repo(s) with bot PRs)
DRIFT   guards     3 red scheduled run(s), 1 RED start line(s): AA-Ecosys CI hygiene failure; AA-Ecosys Ops calendar failure; AA-Partner E2E Dev failure
DRIFT   calendar   1 OVERDUE (OC-024), 2 due soon
DRIFT   plan       WIP 11 of cap 8 (6 In Progress, 5 In Review); plan.json: 0 errors, 8 red, 0 warnings
DRIFT   lanes      1 of 3 lane worktree(s) with commits on no remote: s313-close (1, 5 hours ago)
OK      host       /mnt/d 105 GB free; gh version 2.103.3
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.1 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-f20ca3e6d299)

```
aa-cis-dev-api: aa-cis-dev-api:1408 (latest 1408), image dev-f20ca3e6d2997fa46c037377ec939f136cfa4f3b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:977 (latest 977), image dev-f20ca3e6d2997fa46c037377ec939f136cfa4f3b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:205 (latest 205), image dev-f20ca3e6d2997fa46c037377ec939f136cfa4f3b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:248 (latest 248), image 7f4d9aea4f93dd28022cd76854508093a6a4e1b6, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:170 (latest 170), image 7f4d9aea4f93dd28022cd76854508093a6a4e1b6, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:281 (latest 281), image 797275d0d1c882bb37c4f0ff1ee29f778d7abcfe, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:289 (latest 289), image 797275d0d1c882bb37c4f0ff1ee29f778d7abcfe, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:70 (latest 70), image a125b695df198444d32c9a85c31926a341a677ed, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 6.4 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha f20ca3e6d299, schema_version 546
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 7f4d9aea4f93
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-099
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 797275d0d1c8
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-106
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 797275d0d1c8
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha a125b695df19
(section took 7.2 s)
```

## migrations — OK

- **OK** applied = latest on main: 546, tp-037, bk-099, crm-106

```
cis: applied 546 (health), latest file on main 546
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-099 (health), latest file on main bk-099
crm: applied crm-106 (health), latest file on main crm-106
(section took 12.7 s)
```

## jobs — UNKNOWN

- **UNKNOWN** crm.job: not read (timed out after 900s)
- **WARN** busy (backend merge / deploy / contract apply wait): shared.job: queued 35, running 3 ([a3_atomize:queued=31, a3_atomize:running=1, place_extract:queued=1, place_extract:running=1, place_geocode:queued=1, recompute:queued=1, recompute:running=1, tour_graph_build:queued=1])

```
(section took 900.0 s)
shared.job: queued 35, running 3 ([a3_atomize:queued=31, a3_atomize:running=1, place_extract:queued=1, place_extract:running=1, place_geocode:queued=1, recompute:queued=1, recompute:running=1, tour_graph_build:queued=1])
booking.job: queued 0, running 0
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 439, acc2 74, acc3 5, anthropic-direct 321, openai-direct 1, typesafe 7893; 24h errors 6; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 15/12 05:03Z cap    90 USD  MTD 0.3765 USD  24h 439 ok / 3 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 15/12 05:03Z cap    20 USD  MTD 0.0145 USD  24h 74 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 15/12 05:03Z cap    95 USD  MTD 0.0058 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 15/12 05:03Z cap   150 USD  MTD 11.2050 USD  24h 321 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 15/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 15/12 05:03Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 15/12 05:03Z cap    10 USD  MTD 4.4978 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 15/12 06:22Z cap     - USD  MTD 0.2991 USD  24h 7893 ok / 0 err / 0 expected / 0 circuit-open
  acc2-usw2          off unknown        probe -            cap     0 USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  bedrock-guardrails off unknown        probe -            cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  bedrock-llm-org    off unknown        probe -            cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
== model deployments by connection (enabled only): ok / denied / other
  acc1               9 ok / 0 denied / 0 other  
  acc2               6 ok / 0 denied / 0 other  
  acc2-usw2          0 ok / 0 denied / 1 other  
  acc3               5 ok / 7 denied / 0 other  denied: gpt-5.6-luna,gpt-6-astra,gpt-6-luna,haiku-5-5,opus-5-5,sonnet-5,sonnet-5-5
  anthropic-direct   13 ok / 0 denied / 0 other  
  openai-direct      1 ok / 0 denied / 0 other  
== route control: version 11 (save) 12/11 11:41Z
== spend this month (all connections, excl. shadow): 16.3991 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  a3_atomize                 acc1             truncated          1
  adhoc_conn_test            acc1             truncated          1
  adhoc_conn_test            acc1             -                  1
  adhoc_conn_test            acc2             -                  1
  adhoc_conn_test            anthropic-direct truncated          1
  adhoc_conn_test            anthropic-direct -                  1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 23.0 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (3 repo(s) with bot PRs)

```
AA-Ecosys master 7ec7c1e 2026-12-15T12:39 "docs: regenerate db-schema-reference.md and ERD (live dump) (#1305)"; open PRs 0 + 1 bot; last CI Delivery metrics success
  bot PRs: #1280
AA-CIS-App main f20ca3e 2026-12-15T12:19 "feat: Upload reads every tab, lists dropped columns and keeps the sour"; open PRs 0 + 1 bot; last CI UX measurement success
  bot PRs: #1893
AA-Booking main 7f4d9ae 2026-12-15T09:38 "feat: the agency's cancellation charge follows the fee a DMC confirms "; open PRs 0 + 1 bot; last CI Deploy Admin Dev success
  bot PRs: #485
AA-Partner main 42e5578 2026-12-15T06:11 "chore: lessons become guards in tests, pre-push, the PR title check an"; open PRs 0 + 0 bot; last CI Release Please success
AA-TripPlanner-Web main 7cf13ac 2026-12-15T06:10 "chore: lessons become guards in the visual run, pre-push, the PR title"; open PRs 0 + 0 bot; last CI Mapbox token probe success
AA-CIS-Infra main 76742f6 2026-12-15T12:29 "chore: copy cis migration 546_aa1415_upload_backfill_settings (#1225)"; open PRs 0 + 0 bot; last CI DB Isolation Probe (shared RDS) success
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 5.5 s)
```

## guards — DRIFT

- **DRIFT** 3 red scheduled run(s), 1 RED start line(s): AA-Ecosys CI hygiene failure; AA-Ecosys Ops calendar failure; AA-Partner E2E Dev failure

```
scheduled runs: 48, red 3
AA-Ecosys CI hygiene failure
AA-Ecosys Ops calendar failure
AA-Partner E2E Dev failure
[dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json, docs/audits/2026-12-15-S313-session/
(section took 260.3 s)
```

## calendar — DRIFT

- **DRIFT** 1 OVERDUE (OC-024), 2 due soon

```
ops calendar 2026-12-15: 1 overdue, 2 due soon, 4 open, 87 lines
OVERDUE    OC-024  2026-12-11  tech lead      LLM serving account: root e-mail moved to the company mailbox, company contact details
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-076              tech lead      Pilot rehearsal marker tenant: run its live erasure through the approved erasure flow  [open since 2026-12-14]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OK         OC-119  2026-12-16  agent          Read the GuardDuty usage and cost of the first week on the Dev account
OK         OC-121  2026-12-16  agent          Read the first-week cost of AI gateway tracing on Dev and propose the prod setting
OK         OC-118  2026-12-18  agent          Read the first weekly DR copy of the Dev database in the second region, then run the restore drill
OK         OC-108  2026-12-19  agent          Monthly manual Terraform plan of the LLM serving account root (outside the nightly drift run)
OK         OC-001  2026-12-22  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2026-12-21  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-21  agent          Weekly platform report for the business owner
(section took 0.6 s)
```

## plan — DRIFT

- **DRIFT** WIP 11 of cap 8 (6 In Progress, 5 In Review); plan.json: 0 errors, 8 red, 0 warnings

```
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
RED   WIP 11 of cap 8 (6 In Progress, 5 In Review): AA-1158, AA-1004, AA-1117, AA-1189, AA-1413, AA-1415, AA-1417, AA-1418, AA-1419, AA-1420, AA-1425 — converge before moving a new issue to In Progress
RED   waiting row 'Mở 09/12. Một lượt Disconnect rồi kết nối lại Google trên CR' names AA-1011, closed at the last sync: remove the row (or move it to the issue that is still open)
RED   waiting row 'Mở 08/12. CON-42: nhập SKU trong CIS và đổi tên thư mục ảnh ' names AA-1367, closed at the last sync: remove the row (or move it to the issue that is still open)
RED   checks row 'S309 OC-118: lần chép DR hằng tuần đầu tiên (Chủ nhật 05:00 ' names AA-1269, closed at the last sync: remove the row (or move it to the issue that is still open)
RED   AA-1148: needs still waits for AA-1366, closed at the last sync: clear it
RED   AA-1158: needs still waits for AA-1366, closed at the last sync: clear it
RED   AA-1189: needs still waits for AA-1366, closed at the last sync: clear it
RED   AA-1364: needs still waits for AA-1361, AA-1362, closed at the last sync: clear it
plan.json: 0 errors, 8 red, 0 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 1 of 3 lane worktree(s) with commits on no remote: s313-close (1, 5 hours ago)

```
s313-close [docs/s313-session-close] unpushed commits 1, changed files 0, last commit 5 hours ago
s313-l5-aa1417-tour-workspace-research-root [docs/aa1417-tour-workspace-research] unpushed commits 0, changed files 0, last commit 13 hours ago
s313-crm-web-mem-infra [fix/crm-web-memory] unpushed commits 0, changed files 0, last commit 13 hours ago
(section took 0.2 s)
```

## host — OK

- **OK** /mnt/d 105 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 2.1 GB, ~/.npm 0.5 GB; lane worktrees under .tmp-session/wt: 3
gh version 2.103.3
(section took 5.5 s)
```
