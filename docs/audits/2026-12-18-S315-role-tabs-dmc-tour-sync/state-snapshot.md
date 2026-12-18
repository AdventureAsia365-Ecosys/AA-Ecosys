# State snapshot — 18/12/2026 20:26 (giờ máy), 2026-12-18 13:26 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 18/12 20:26 (aa365-sso): 3 DRIFT, 2 WARN, 7 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-9293558f09c8)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 556, tp-037, bk-102, crm-108
OK      jobs       3 job tables idle, no open wave
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 54, acc2 12, acc3 5, anthropic-direct 23, openai-direct 1, typesafe 3863; 24h errors 6; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/audits/2026-12-18-S315-role-tabs-dmc-tour-sync/
WARN    calendar   3 DUE_SOON (OC-011, OC-040, OC-041)
DRIFT   plan       WIP 10 of cap 8 (3 In Progress, 7 In Review); plan.json: 0 errors, 1 red, 4 warnings
DRIFT   lanes      1 of 13 lane worktree(s) with commits on no remote: s314-l9-tour-sync-cis-cis-page (4, 2 days ago)
OK      host       /mnt/d 132 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 1.9 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-9293558f09c8)

```
aa-cis-dev-api: aa-cis-dev-api:1428 (latest 1428), image dev-9293558f09c84773afa53311311556a87553744e, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:997 (latest 997), image dev-9293558f09c84773afa53311311556a87553744e, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:218 (latest 218), image dev-9293558f09c84773afa53311311556a87553744e, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:252 (latest 252), image 534e6ebd7017700d0fcab6769aabf46f580b6471, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:175 (latest 175), image 534e6ebd7017700d0fcab6769aabf46f580b6471, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:284 (latest 284), image 18dea3698592ad96a5214e886a203744ed80c759, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:295 (latest 295), image 18dea3698592ad96a5214e886a203744ed80c759, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:73 (latest 73), image 27769fc6e987b05f0e178247490ce763a27c703a, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.7 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 9293558f09c8, schema_version 556
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 534e6ebd7017
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-102
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 18dea3698592
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-108
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 18dea3698592
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 27769fc6e987
(section took 6.6 s)
```

## migrations — OK

- **OK** applied = latest on main: 556, tp-037, bk-102, crm-108

```
cis: applied 556 (health), latest file on main 556
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-102 (health), latest file on main bk-102
crm: applied crm-108 (health), latest file on main crm-108
(section took 9.8 s)
```

## jobs — OK

- **OK** 3 job tables idle, no open wave

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 0, running 0
(section took 29.7 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 54, acc2 12, acc3 5, anthropic-direct 23, openai-direct 1, typesafe 3863; 24h errors 6; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 18/12 05:02Z cap    90 USD  MTD 2.1905 USD  24h 54 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 18/12 05:02Z cap    20 USD  MTD 0.0264 USD  24h 12 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 18/12 05:02Z cap    95 USD  MTD 0.0069 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 18/12 05:02Z cap   150 USD  MTD 18.9021 USD  24h 23 ok / 3 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 18/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 18/12 05:02Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 18/12 05:02Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 18/12 06:22Z cap     - USD  MTD 1.0356 USD  24h 3863 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 26.6593 USD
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
(section took 21.1 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)

```
AA-Ecosys master 572755d 2026-12-18T11:59 "docs: regenerate db-schema-reference.md and ERD (live dump) (#1359)"; open PRs 0 + 1 bot; last CI Ops calendar success
  bot PRs: #1315
AA-CIS-App main 9293558 2026-12-18T08:11 "feat: each standard staff role sees only its tabs in CIS admin, admini"; open PRs 0 + 3 bot; last CI Test Durations success
  bot PRs: #1915, #1904, #1893
AA-Booking main 534e6eb 2026-12-18T13:01 "feat: price versions up to two years, repeat for next year, gap warnin"; open PRs 0 + 1 bot; last CI Secret Scan (full history) success
  bot PRs: #485
AA-Partner main 18dea36 2026-12-18T08:12 "feat: each agency role sees only its tabs, and the owner sets the tabs"; open PRs 0 + 2 bot; last CI E2E Dev success
  bot PRs: #567, #564
AA-TripPlanner-Web main 6bc7ebd 2026-12-18T06:11 "chore: accept the third Alpine arm64 busybox CVE on the web images unt"; open PRs 0 + 1 bot; last CI Cache cleanup success
  bot PRs: #371
AA-CIS-Infra main 0370b97 2026-12-18T11:47 "chore: copy booking migration 102_price_version_spans (#1241)"; open PRs 0 + 0 bot; last CI DB Isolation Probe (shared RDS) success
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.5 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/audits/2026-12-18-S315-role-tabs-dmc-tour-sync/

```
scheduled runs: 48, red 0
[dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/audits/2026-12-18-S315-role-tabs-dmc-tour-sync/
(section took 71.5 s)
```

## calendar — WARN

- **WARN** 3 DUE_SOON (OC-011, OC-040, OC-041)

```
ops calendar 2026-12-18: 0 overdue, 3 due soon, 5 open, 87 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 14 within 14 days, of 22 dated rows]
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
(section took 0.7 s)
```

## plan — DRIFT

- **DRIFT** WIP 10 of cap 8 (3 In Progress, 7 In Review); plan.json: 0 errors, 1 red, 4 warnings

```
INFO  waiting for a date, not counted (1): AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
RED   WIP 10 of cap 8 (3 In Progress, 7 In Review): AA-1158, AA-1117, AA-1302, AA-1414, AA-1419, AA-1425, AA-1428, AA-1432, AA-1435, AA-1441 — converge before moving a new issue to In Progress
WARN  M-PILOT: criterion 1 is open but names only closed issues (AA-1429): tick it or say what is left
WARN  M-PILOT: criterion 2 is open but names only closed issues (AA-1427): tick it or say what is left
WARN  M-PILOT: criterion 3 is open but names only closed issues (AA-1430): tick it or say what is left
WARN  M-PILOT: criterion 11 is open but names only closed issues (AA-1439): tick it or say what is left
plan.json: 0 errors, 1 red, 4 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 1 of 13 lane worktree(s) with commits on no remote: s314-l9-tour-sync-cis-cis-page (4, 2 days ago)

```
s314-l9-tour-sync-cis-root-catalogue [docs/aa-1428-tour-sync-catalogue] unpushed commits 0, changed files 0, last commit 12 hours ago
s315-close-root [docs/s315-session-close] unpushed commits 0, changed files 1, last commit 2 hours ago
s315-root [chore/s315-session-root] unpushed commits 0, changed files 0, last commit 13 hours ago
s315-root3 [docs/aa-1430-import-batch-retention] unpushed commits 0, changed files 0, last commit 12 hours ago
s314-l11-review-source-check-cis-drop [feat/aa-1428-review-source-drop] unpushed commits 0, changed files 0, last commit 14 hours ago
s314-l9-tour-sync-cis-cis-page [feat/aa-1428-tour-sync-page] unpushed commits 4, changed files 0, last commit 2 days ago
s315-busybox-AA-CIS-App [chore/s315-busybox-cve3] unpushed commits 0, changed files 0, last commit 7 hours ago
s315-busybox-AA-Booking [chore/s315-busybox-cve3] unpushed commits 0, changed files 0, last commit 7 hours ago
s314-lt-partner [fix/s314-loadtest-client-secret] unpushed commits 0, changed files 0, last commit 31 hours ago
s315-busybox-AA-Partner [chore/s315-busybox-exception] unpushed commits 0, changed files 0, last commit 7 hours ago
s315-l5-removed-member-mailbox-crm-partner [fix/aa-1441-removed-member-mailbox] unpushed commits 0, changed files 0, last commit 13 hours ago
s315-busybox-AA-TripPlanner-Web [chore/s315-busybox-cve3] unpushed commits 0, changed files 0, last commit 7 hours ago
s315-l13-tp-day-count-tp [feat/aa-1439-tour-day-count] unpushed commits 0, changed files 0, last commit 11 hours ago
(section took 0.3 s)
```

## host — OK

- **OK** /mnt/d 132 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 4.1 GB, ~/.npm 1.9 GB; lane worktrees under .tmp-session/wt: 13
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 59 of 60 entries
gh version 2.103.3
(section took 8.0 s)
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```
