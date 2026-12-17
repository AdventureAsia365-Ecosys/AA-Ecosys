# State snapshot — 17/12/2026 19:31 (giờ máy), 2026-12-17 12:31 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 17/12 19:31 (aa365-sso): 2 DRIFT, 3 WARN, 7 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-6ec375af4bb5)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 552, tp-037, bk-099, crm-106
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 2327, acc2 299, acc3 5, anthropic-direct 407, openai-direct 1, typesafe 17052; 24h errors 12; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)
DRIFT   guards     2 red scheduled run(s), 1 RED start line(s): AA-CIS-Infra Image Scan (running images) failure; AA-Ecosys Ops calendar failure; [dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/
WARN    calendar   4 DUE_SOON (OC-118, OC-011, OC-040, OC-041)
OK      plan       WIP 7 of cap 8 (3 In Progress, 4 In Review); plan.json: 0 errors, 0 red, 0 warnings
DRIFT   lanes      6 of 17 lane worktree(s) with commits on no remote: s314-close-root (1, 29 minutes ago), s314-l16-subagent-guard-root-root (1, 12 minutes ago), s314-l9-tour-sync-cis-root-catalogue (2, 19 hours ago) ..
OK      host       /mnt/d 131 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 4.7 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-6ec375af4bb5)

```
aa-cis-dev-api: aa-cis-dev-api:1420 (latest 1420), image dev-6ec375af4bb52d95717c670ed833df9655c52391, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:989 (latest 989), image dev-6ec375af4bb52d95717c670ed833df9655c52391, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:211 (latest 211), image dev-6ec375af4bb52d95717c670ed833df9655c52391, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:249 (latest 249), image bfa67194895adec18834a32623f1b44cb8e098ff, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:172 (latest 172), image bfa67194895adec18834a32623f1b44cb8e098ff, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:282 (latest 282), image b19ed1082af77afff3585fdb81d0d0cab39d782c, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:292 (latest 292), image 02575a99fca8bd094566832d08c1d8470e491e18, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:72 (latest 72), image 6fe1adecc32eb3cb7179dc3196e52746804b97d3, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 8.9 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 6ec375af4bb5, schema_version 552
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha bfa67194895a
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-099
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha b19ed1082af7
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-106
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 02575a99fca8
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 6fe1adecc32e
(section took 9.7 s)
```

## migrations — OK

- **OK** applied = latest on main: 552, tp-037, bk-099, crm-106

```
cis: applied 552 (health), latest file on main 552
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-099 (health), latest file on main bk-099
crm: applied crm-106 (health), latest file on main crm-106
(section took 13.9 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
(section took 25.1 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 2327, acc2 299, acc3 5, anthropic-direct 407, openai-direct 1, typesafe 17052; 24h errors 12; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 17/12 05:02Z cap    90 USD  MTD 2.1769 USD  24h 2327 ok / 3 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 17/12 05:02Z cap    20 USD  MTD 0.0249 USD  24h 299 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 17/12 05:02Z cap    95 USD  MTD 0.0065 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 17/12 05:02Z cap   150 USD  MTD 18.8799 USD  24h 407 ok / 8 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 17/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 17/12 05:02Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 17/12 05:02Z cap    10 USD  MTD 4.4978 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 17/12 06:22Z cap     - USD  MTD 0.9724 USD  24h 17052 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 26.5584 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  a3_place_days              anthropic-direct truncated          5
  a3_place_locate            anthropic-direct truncated          1
  adhoc_conn_test            acc1             truncated          1
  adhoc_conn_test            acc1             -                  1
  adhoc_conn_test            acc2             -                  1
  adhoc_conn_test            anthropic-direct truncated          1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 24.9 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)

```
AA-Ecosys master 3636035 2026-12-17T12:01 "feat: safer ship with a credential wait, merged only from the exit lin"; open PRs 0 + 1 bot; last CI Delivery metrics success
  bot PRs: #1315
AA-CIS-App main 6ec375a 2026-12-17T12:10 "feat: anyone without content.publish sends tour content for approval a"; open PRs 0 + 3 bot; last CI UX measurement success
  bot PRs: #1915, #1904, #1893
AA-Booking main bfa6719 2026-12-17T10:39 "feat: waiting tour prices on the business owner's Today, and a preview"; open PRs 0 + 1 bot; last CI CodeQL success
  bot PRs: #485
AA-Partner main 02575a9 2026-12-17T09:54 "chore: update vite in the CRM web test tools (GHSA-p4f5-76q4-ffq7) (#5"; open PRs 0 + 2 bot; last CI Visual report success
  bot PRs: #567, #564
AA-TripPlanner-Web main a4abfaf 2026-12-16T16:28 "fix: a shared trip link follows stops whose id a CIS rebuild moved (#3"; open PRs 0 + 1 bot; last CI Cache cleanup success
  bot PRs: #371
AA-CIS-Infra main 3fc2a2b 2026-12-17T07:06 "chore: copy cis migration 552_aa1428_tour_sync_run (#1231)"; open PRs 0 + 0 bot; last CI Terraform Drift success
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.5 s)
```

## guards — DRIFT

- **DRIFT** 2 red scheduled run(s), 1 RED start line(s): AA-CIS-Infra Image Scan (running images) failure; AA-Ecosys Ops calendar failure; [dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/artifacts/registry.json, docs/backlog/tracker/plan.json, docs/audits/2026-12-17-S314-session/

```
scheduled runs: 48, red 2
AA-CIS-Infra Image Scan (running images) failure
AA-Ecosys Ops calendar failure
[dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/artifacts/registry.json, docs/backlog/tracker/plan.json, docs/audits/2026-12-17-S314-session/
(section took 90.0 s)
```

## calendar — WARN

- **WARN** 4 DUE_SOON (OC-118, OC-011, OC-040, OC-041)

```
ops calendar 2026-12-17: 0 overdue, 4 due soon, 4 open, 87 lines
DUE_SOON   OC-118  2026-12-18  agent          Read the first weekly DR copy of the Dev database in the second region, then run the restore drill
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 14 within 14 days, of 22 dated rows]
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-076              tech lead      Pilot rehearsal marker tenant: run its live erasure through the approved erasure flow  [open since 2026-12-14]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OK         OC-001  2026-12-22  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2026-12-21  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-21  agent          Weekly platform report for the business owner
(section took 0.4 s)
```

## plan — OK

- **OK** WIP 7 of cap 8 (3 In Progress, 4 In Review); plan.json: 0 errors, 0 red, 0 warnings

```
INFO  WIP 7 of cap 8 (3 In Progress, 4 In Review): AA-1158, AA-1117, AA-1414, AA-1419, AA-1425, AA-1428, AA-1429
INFO  waiting for a date, not counted (1): AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
plan.json: 0 errors, 0 red, 0 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 6 of 17 lane worktree(s) with commits on no remote: s314-close-root (1, 29 minutes ago), s314-l16-subagent-guard-root-root (1, 12 minutes ago), s314-l9-tour-sync-cis-root-catalogue (2, 19 hours ago) ...

```
s314-aa1417-root [docs/s314-tour-workspace-counts] unpushed commits 0, changed files 0, last commit 2 days ago
s314-brief-root [feat/s314-linear-issue-brief] unpushed commits 0, changed files 0, last commit 2 days ago
s314-calendar-root [docs/s314-calendar-oc024] unpushed commits 0, changed files 0, last commit 2 days ago
s314-close-root [s314/close] unpushed commits 1, changed files 0, last commit 29 minutes ago
s314-golive-root [docs/s314-golive-drills] unpushed commits 0, changed files 0, last commit 2 days ago
s314-hygiene-root [fix/s314-pin-freshness-rate-limit] unpushed commits 0, changed files 0, last commit 2 days ago
s314-l16-subagent-guard-root-root [chore/aa-1425-j-subagent-guard-words] unpushed commits 1, changed files 0, last commit 12 minutes ago
s314-l9-tour-sync-cis-root-catalogue [docs/aa-1428-tour-sync-catalogue] unpushed commits 2, changed files 0, last commit 19 hours ago
s314-owner-walks-root [feat/s314-owner-approval-walks] unpushed commits 0, changed files 0, last commit 2 days ago
s314-probe-root [fix/s314-job-probe-retry] unpushed commits 0, changed files 0, last commit 35 hours ago
s314-snapfast-root [perf/s314-ci-hygiene-parallel] unpushed commits 0, changed files 0, last commit 2 days ago
s314-stuck-check [fix/s314-stuck-check] unpushed commits 0, changed files 0, last commit 32 hours ago
s314-l11-review-source-check-cis-drop [feat/aa-1428-review-source-drop] unpushed commits 8, changed files 0, last commit 3 hours ago
s314-l3-s1-copy-guards-cis-migration [chore/s314-aa1428-prompt-s1-generate-v5] unpushed commits 0, changed files 0, last commit 33 hours ago
s314-l9-tour-sync-cis-cis-check [feat/aa-1428-tour-sync-check] unpushed commits 5, changed files 0, last commit 19 hours ago
s314-l9-tour-sync-cis-cis-page [feat/aa-1428-tour-sync-page] unpushed commits 9, changed files 0, last commit 19 hours ago
s314-lt-partner [fix/s314-loadtest-client-secret] unpushed commits 0, changed files 0, last commit 6 hours ago
(section took 2.6 s)
```

## host — OK

- **OK** /mnt/d 131 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 3.4 GB, ~/.npm 1.6 GB; lane worktrees under .tmp-session/wt: 17
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 10.7 s)
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## Close notes (orchestrator, added by hand)

- **DRIFT guards, explained:** Image Scan (running images) red = busybox CVE-2026-38753/38754 (fixed 1.37.0-r33/r34) in the four Node web images (CIS admin, Booking admin, CRM web, TripPlanner web). The Alpine v3.24 main APKINDEX still serves 1.37.0-r32 (read 17/12 20:10 +07), so a rebuild cannot fix it yet; the rerun 50053888232 on the new CIS admin digest shows the same 24 findings. S315 first steps: recheck the index, redeploy the four images. Ops calendar red = the scheduled run of 14/12 (OC-024 overdue); OC-024 moved to 15/01 on 16/12 and every later run is green; the next weekly cron runs Monday.
- **DRIFT lanes, explained:** s314-close-root (this close PR), s314-l16-subagent-guard-root-root (lane l16 running at the snapshot), s314-l9-* and s314-l11-* (carry-over of AA-1428 to S315, listed in `.tmp-session/S315-lanes.json`).
- **Docs impact (warn only):** CIS cis-llm-gateway OPEN = the s1_generate v5 prompt and the copy guards (AA-1428); routing unchanged, ai-gateway.md / ai-use-register.md need no edit. CIS cis-api-migrations OPEN = 547–552; schema-ownership.md already lists the new tables of 548 and 552, the rest are settings rows. TripPlanner tp-deploy OPEN = the pipefail fix of tp#370; docs/guides/devops.md regenerated by gen_sections in this PR. docs-freshness: 0 pages to review.
- **AA-1429:** CIS #1922 live (6ec375af); kept In Progress for the live E2E content-role flow (no E2E identity holds the built-in content role yet).
