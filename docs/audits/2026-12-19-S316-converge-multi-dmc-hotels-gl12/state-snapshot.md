# State snapshot — 19/12/2026 19:20 (giờ máy), 2026-12-19 12:20 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 19/12 19:20 (aa365-sso): 2 DRIFT, 3 WARN, 7 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-500cb0321500)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 556, tp-037, bk-104, crm-108
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 7, acc2 7, acc3 5, anthropic-direct 14, openai-direct 1, typesafe 1475; 24h errors 6; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
WARN    calendar   3 DUE_SOON (OC-011, OC-040, OC-041)
OK      plan       WIP 7 of cap 8 (4 In Progress, 3 In Review); plan.json: 0 errors, 0 red, 1 warnings
DRIFT   lanes      1 of 6 lane worktree(s) with commits on no remote: s314-l9-tour-sync-cis-cis-page (4, 3 days ago)
OK      host       /mnt/d 132 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 1.8 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-500cb0321500)

```
aa-cis-dev-api: aa-cis-dev-api:1429 (latest 1429), image dev-500cb0321500c2d6a711f20afce08df9521cc9da, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:998 (latest 998), image dev-500cb0321500c2d6a711f20afce08df9521cc9da, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:219 (latest 219), image dev-0d736d2cc49fd8bcf66441a7f54c119f8410ce44, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:257 (latest 257), image 1907546ab605be8e9df214edea90a6fb5b351074, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:176 (latest 176), image 50a78f1971502d1501a75ffd45f42a6285226f41, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:284 (latest 284), image 18dea3698592ad96a5214e886a203744ed80c759, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:298 (latest 298), image 04590b9801d47333bca9c7ee2f602e3454c05691, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:73 (latest 73), image 27769fc6e987b05f0e178247490ce763a27c703a, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.7 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 500cb0321500, schema_version 556
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 1907546ab605
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-104
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 18dea3698592
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-108
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 04590b9801d4
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 27769fc6e987
(section took 6.5 s)
```

## migrations — OK

- **OK** applied = latest on main: 556, tp-037, bk-104, crm-108

```
cis: applied 556 (health), latest file on main 556
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-104 (health), latest file on main bk-104
crm: applied crm-108 (health), latest file on main crm-108
(section took 10.4 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
(section took 23.2 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 7, acc2 7, acc3 5, anthropic-direct 14, openai-direct 1, typesafe 1475; 24h errors 6; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 19/12 05:02Z cap    90 USD  MTD 2.1925 USD  24h 7 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 19/12 05:02Z cap    20 USD  MTD 0.0274 USD  24h 7 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 19/12 05:02Z cap    95 USD  MTD 0.0072 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 19/12 05:02Z cap   150 USD  MTD 18.9201 USD  24h 14 ok / 3 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 19/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 19/12 05:02Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 19/12 05:02Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 19/12 06:22Z cap     - USD  MTD 1.0600 USD  24h 1475 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 26.7052 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  adhoc_conn_test            anthropic-direct -                  2
  adhoc_conn_test            acc1             truncated          1
  adhoc_conn_test            acc1             -                  1
  adhoc_conn_test            acc2             -                  1
  adhoc_conn_test            anthropic-direct truncated          1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 21.8 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)

```
AA-Ecosys master 8573100 2026-12-19T11:19 "feat: tour sync check counts AA hotels on nights that left the itinera"; open PRs 0 + 1 bot; last CI Delivery metrics success
  bot PRs: #1315
AA-CIS-App main 500cb03 2026-12-19T06:29 "fix: the photo places part matches place-library sources and flags one"; open PRs 0 + 3 bot; last CI Test Durations success
  bot PRs: #1915, #1904, #1893
AA-Booking main 1907546 2026-12-19T11:06 "feat: AA can assign independent hotels to tour nights; per tour and pe"; open PRs 0 + 1 bot; last CI Secret Scan (full history) success
  bot PRs: #485
AA-Partner main d460936 2026-12-19T10:19 "fix: the CRM-first E2E spec signs in as a studio-seated owner and chec"; open PRs 0 + 1 bot; last CI E2E Dev success
  bot PRs: #564
AA-TripPlanner-Web main 6bc7ebd 2026-12-18T06:11 "chore: accept the third Alpine arm64 busybox CVE on the web images unt"; open PRs 0 + 1 bot; last CI Cache cleanup success
  bot PRs: #371
AA-CIS-Infra main adefc41 2026-12-19T10:44 "chore: copy booking migration 104_tour_hotel_sources (#1243)"; open PRs 0 + 0 bot; last CI Terraform Drift success
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.8 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json

```
scheduled runs: 47, red 0
[dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
(section took 89.4 s)
```

## calendar — WARN

- **WARN** 3 DUE_SOON (OC-011, OC-040, OC-041)

```
ops calendar 2026-12-19: 0 overdue, 3 due soon, 5 open, 87 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 13 within 14 days, of 21 dated rows]
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-076              tech lead      Pilot rehearsal marker tenant: run its live erasure through the approved erasure flow  [open since 2026-12-14]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-001  2026-12-22  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2026-12-21  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-21  agent          Weekly platform report for the business owner
(section took 0.9 s)
```

## plan — OK

- **OK** WIP 7 of cap 8 (4 In Progress, 3 In Review); plan.json: 0 errors, 0 red, 1 warnings

```
INFO  WIP 7 of cap 8 (4 In Progress, 3 In Review): AA-1158, AA-1419, AA-1425, AA-1447, AA-1449, AA-1451, AA-1453
INFO  waiting for a date, not counted (1): AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
WARN  M-PILOT: criterion 12 is open but names only closed issues (AA-1414, AA-1428): tick it or say what is left
plan.json: 0 errors, 0 red, 1 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 1 of 6 lane worktree(s) with commits on no remote: s314-l9-tour-sync-cis-cis-page (4, 3 days ago)

```
s316-gl12-proof [docs/aa-1117-gl12-proof] unpushed commits 0, changed files 0, last commit 4 hours ago
s316-l11-hotel-sources-booking-root-check [feat/aa-1448-tour-sync-hotel-check] unpushed commits 0, changed files 0, last commit 66 minutes ago
s316-l2-e2e-fence-price-draft-repeat-booking-root [docs/aa-1446-adr-0006a-a10e-11] unpushed commits 0, changed files 0, last commit 7 hours ago
s316-l5-no-hardcode-guards-root [fix/aa-1449-learn-bundle-sha-guard] unpushed commits 0, changed files 0, last commit 7 hours ago
s316-l9-loadtest-precheck-root-root [fix/aa-1117-loadtest-precheck-grace] unpushed commits 0, changed files 0, last commit 5 hours ago
s314-l9-tour-sync-cis-cis-page [feat/aa-1428-tour-sync-page] unpushed commits 4, changed files 0, last commit 3 days ago
(section took 0.2 s)
```

## host — OK

- **OK** /mnt/d 132 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 4.1 GB, ~/.npm 2.0 GB; lane worktrees under .tmp-session/wt: 6
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 59 of 60 entries
gh version 2.103.3
(section took 8.3 s)
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## Added by hand (S316 close, 19/12 19:22)

- DRIFT guards (dirty main checkout): `docs/backlog/tracker/plan.json` and `index.html` carry the S316 slots, the M-PILOT ticks and the S316/S317 lane columns; they go into the S316 close root PR.
- DRIFT lanes: `s314-l9-tour-sync-cis-cis-page` holds the S314 integration branch. Its two page commits shipped through CIS #1937 (AA-1428, merged 0d736d2c); the worktree is removed in the close clean-up.
- TripPlanner: no TripPlanner PR in S316. Lambdas and web are unchanged (web 27769fc6, matching the morning snapshot).
- Left ON on purpose for S317: nothing. There is no wave or feature flag open; every live check restored its synthetic settings.
- Synthetic leftovers on Dev, inactive or expired, with no delete route:
  - Booking: `SUP-000081` (AA-1447 DMC B); `SUP-000082`, `HTL-000010` and `HTL-000011` (AA-1448).
  - Withdrawn price versions on plan `0160c564…`.
  - Two expiring E2E quotes.
  - CRM: the trashed Harbour Lights trip and client (purge 2027-01-18).
