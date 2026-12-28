# State snapshot — 28/12/2026 20:53 (giờ máy), 2026-12-28 13:53 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 28/12 20:53 (aa365-sso): 1 RED, 4 DRIFT, 3 WARN, 6 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-503543484a6f)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 579, tp-037, bk-112, crm-113
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 333, acc2 5, acc3 5, anthropic-direct 20, openai-direct 1, typesafe 40; 24h errors 5; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
WARN    calendar   4 DUE_SOON (OC-040, OC-041, OC-115, OC-012)
DRIFT   plan       WIP 10 of cap 8 (6 In Progress, 4 In Review); plan.json: 0 errors, 1 red, 20 warnings
DRIFT   lanes      1 of 21 lane worktree(s) with commits on no remote: s326-close-root (2, 71 minutes ago)
DRIFT   host       memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 62 entries, cap 60: merge 2 or more (fold settled decisions into the skills or one combined entry); this li
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 1 alarm(s) fired since 27/12 14:13Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x6
OK      alerts     guardduty: no finding updated since 27/12 14:13Z that is not archived
RED     alerts     eventbridge: 3 rule(s) matched since 27/12 14:13Z: aa-identity-dev-workforce-admin-membership x1, aa-identity-dev-workforce-enable-user x4, aa-sec-dev-sso-admin-signin-aa-admin x20; events: AssumeRoleW
WARN    alerts     alert-mail: 2 ops alert e-mail(s): setting_self_approved x2 since 27/12 14:13Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 9/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 27/12 14:13Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 1.9 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-503543484a6f)

```
aa-cis-dev-api: aa-cis-dev-api:1486 (latest 1486), image dev-503543484a6fb615f9fb0b37b3dafeecabf66aa6, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1054 (latest 1054), image dev-503543484a6fb615f9fb0b37b3dafeecabf66aa6, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:269 (latest 269), image dev-503543484a6fb615f9fb0b37b3dafeecabf66aa6, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:291 (latest 291), image 47dc504b89e89089b799f3029bd81fc8cc415f7c, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:200 (latest 200), image 47dc504b89e89089b799f3029bd81fc8cc415f7c, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:302 (latest 302), image 843a6d1ef89f18eba0ef0617a6a89e56e2a5b612, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:335 (latest 335), image 843a6d1ef89f18eba0ef0617a6a89e56e2a5b612, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:81 (latest 81), image b6a<account>aa64eb3da4668161ab067fe65, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.8 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 503543484a6f, schema_version 579
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 47dc504b89e8
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-112
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 843a6d1ef89f
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-113
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 843a6d1ef89f
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha b6a459529275
(section took 6.7 s)
```

## migrations — OK

- **OK** applied = latest on main: 579, tp-037, bk-112, crm-113

```
cis: applied 579 (health), latest file on main 579
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-112 (health), latest file on main bk-112
crm: applied crm-113 (health), latest file on main crm-113
(section took 11.1 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
(section took 64.1 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 333, acc2 5, acc3 5, anthropic-direct 20, openai-direct 1, typesafe 40; 24h errors 5; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 28/12 05:03Z cap    90 USD  MTD 2.7063 USD  24h 333 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 28/12 05:03Z cap    20 USD  MTD 0.0367 USD  24h 5 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 28/12 05:03Z cap    95 USD  MTD 0.0106 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 28/12 05:03Z cap   150 USD  MTD 20.3420 USD  24h 20 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 28/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 28/12 05:03Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 28/12 05:03Z cap    10 USD  MTD 4.4980 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 28/12 06:22Z cap     - USD  MTD 1.0846 USD  24h 40 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 28.6781 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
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
(section took 22.1 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)

```
AA-Ecosys master 4563b27 2026-12-28T11:30 "docs: retention check date, assistant catalogue entry and the scope re"; open PRs 0 + 1 bot; last CI CI hygiene success
  bot PRs: #1489
AA-CIS-App main 5035434 2026-12-28T11:21 "fix: the Places queue shows its last report at once and reads the next"; open PRs 0 + 2 bot; last CI Test Durations success
  bot PRs: #2034, #2019
AA-Booking main 47dc504 2026-12-28T10:30 "feat: publishing a supplier contract without cancellation tiers needs "; open PRs 0 + 2 bot; last CI Secret Scan (full history) success
  bot PRs: #557, #553
AA-Partner main 76eaf24 2026-12-28T13:47 "test: the counts limiter tests run on a fixed clock (#639)"; open PRs 0 + 1 bot; last CI Visual report skipped
  bot PRs: #629
AA-TripPlanner-Web main 803418c 2026-12-28T07:04 "fix: planning chat of an agency's planner speaks for the agency, never"; open PRs 0 + 2 bot; last CI Dependabot Updates success
  bot PRs: #398, #396
AA-CIS-Infra main 2afb0a8 2026-12-28T09:36 "chore: copy cis migration 579_aa1110_business_owner_hidden_tabs_settin"; open PRs 0 + 0 bot; last CI DB Tour Liveness Gate (shared RDS) success
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.7 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json

```
scheduled runs: 51, red 0
[dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
(section took 75.9 s)
```

## calendar — WARN

- **WARN** 4 DUE_SOON (OC-040, OC-041, OC-115, OC-012)

```
ops calendar 2026-12-28: 0 overdue, 4 due soon, 4 open, 89 lines
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-115  2026-12-31  tech lead      Tenant API usage retention: the live run is expected to be held (rows over the safety floor)
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-125  2026-12-31  agent          Read the first scheduled retention run of the guest trips, travellers and booking text windows
OK         OC-003  2027-01-01  agent          Monthly capacity and cost review (C8)
OK         OC-123  2027-01-01  agent          Monthly Dead Table Registry review with C8: re-check each row's state against the schema dump
OK         OC-001  2027-01-02  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2026-12-28  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-28  agent          Weekly platform report for the business owner
(section took 0.9 s)
```

## plan — DRIFT

- **DRIFT** WIP 10 of cap 8 (6 In Progress, 4 In Review); plan.json: 0 errors, 1 red, 20 warnings

```
INFO  waiting for a date, not counted (3): AA-1182 (parked), AA-1213 (01/2027), AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
RED   WIP 10 of cap 8 (6 In Progress, 4 In Review): AA-1158, AA-1110, AA-704, AA-1243, AA-1314, AA-1346, AA-1470, AA-1475, AA-1482, AA-1486 — converge before moving a new issue to In Progress
WARN  AA-1054: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1253: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1292: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1293: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1294: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1295: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1297: session 'S328' not in SES_ORDER (index.html)
WARN  AA-1298: session 'S328' not in SES_ORDER (index.html)
WARN  AA-1333: session 'S328' not in SES_ORDER (index.html)
WARN  AA-1336: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1390: session 'S327' not in SES_ORDER (index.html)
WARN  AA-1487: session 'S327' not in SES_ORDER (index.html)
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S314 D3: tạm dừng chờ GAPV/Quick
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
plan.json: 0 errors, 1 red, 20 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 1 of 21 lane worktree(s) with commits on no remote: s326-close-root (2, 71 minutes ago)

```
s326-close-root [docs/s326-close] unpushed commits 2, changed files 1, last commit 71 minutes ago
s326-close1-root [chore/s326-calendar-catalogue] unpushed commits 0, changed files 0, last commit 2 hours ago
s326-guard-root [chore/env-guard] unpushed commits 0, changed files 0, last commit 6 hours ago
s326-guides-root [docs/staff-lock-words] unpushed commits 0, changed files 0, last commit 6 hours ago
s326-l10-booking-retention-root [docs/aa-1475-booking-retention] unpushed commits 0, changed files 0, last commit 10 hours ago
s326-l12-cis-staff-add-lock-root [docs/aa-1110-staff-add-lock] unpushed commits 0, changed files 0, last commit 10 hours ago
s326-l14-assistant-s1-root [docs/aa704-assistant-adr] unpushed commits 0, changed files 0, last commit 8 hours ago
s326-flaky-wave-test-cis [fix/s326-wave-measure-test-clock] unpushed commits 0, changed files 0, last commit 13 hours ago
s326-l12-cis-staff-add-lock-cis [feat/aa-1110-staff-add-lock] unpushed commits 0, changed files 0, last commit 11 hours ago
s326-l3-cis-editors-rest-cis [nghiep/aa-1484-cis-editors-rest] unpushed commits 0, changed files 0, last commit 13 hours ago
s326-l5-kit-typed-fields-cis [feat/aa-1243-kit-typed-fields] unpushed commits 0, changed files 0, last commit 13 hours ago
s326-owner-menu-cis [feat/business-owner-menu] unpushed commits 0, changed files 0, last commit 5 hours ago
s326-owner-words-cis [fix/staff-form-owner-choice] unpushed commits 0, changed files 0, last commit 5 hours ago
s326-l2-booking-editors-rest-booking [feat/aa-1484-booking-unsaved-editors-rest] unpushed commits 0, changed files 0, last commit 14 hours ago
s326-l1-aa1470-e2e-queue-partner [ci/aa1470-e2e-queue] unpushed commits 0, changed files 0, last commit 14 hours ago
s326-l4-crm-editors-usd-partner [feat/aa-1484-crm-editors-usd] unpushed commits 0, changed files 0, last commit 13 hours ago
s326-aa1110-alarms-infra [feat/service-down-alarms-page] unpushed commits 0, changed files 0, last commit 14 hours ago
s326-aa1110-switch-infra [nghiep/aa-1110-e2e-owner-switch-on] unpushed commits 0, changed files 0, last commit 7 hours ago
s326-aa1475-counts-infra [chore/aa1475-tp-retention-counts] unpushed commits 0, changed files 0, last commit 14 hours ago
s326-bump-infra [chore/bump-aws-credentials-action] unpushed commits 0, changed files 0, last commit 14 hours ago
s326-l15-e2e-business-owner-infra [nghiep/aa-1110-e2e-business-owner] unpushed commits 0, changed files 0, last commit 9 hours ago
(section took 0.5 s)
```

## host — DRIFT

- **DRIFT** memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 62 entries, cap 60: merge 2 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
OVER /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 62 entries, cap 60: merge 2 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
(section took 20.9 s)
caches: ~/.cache/uv 13.3 GB, ~/.npm 3.4 GB; lane worktrees under .tmp-session/wt: 21
gh version 2.103.3
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## sellable — OK

- **OK** sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries

```
SELLABLE {"live_tours": 952, "sellable_today": 13, "plans": 1012, "missing": {"components": 937, "hotel_nights": 733, "price": 937, "supplier": 0, "operating_dmc": 0, "sell_switch": 938}, "operating_dmc_not_set": 168, "countries": [["Bhutan", 32, 0], ["China", 108, 0], ["India", 182, 1], ["Japan", 79, 2], ["Laos", 48, 1], ["Mongolia", 17, 0], ["Nepal", 82, 0], ["Pakistan", 18, 0], ["Philippines", 66, 4], ["South Korea", 30, 0], ["Sri Lanka", 213, 3], ["Taiwan", 39, 1], ["Thailand", 37, 1], ["Vietnam", 1, 0]], "degraded": []}
  Bhutan: 0 of 32
  China: 0 of 108
  India: 1 of 182
  Japan: 2 of 79
  Laos: 1 of 48
  Mongolia: 0 of 17
  Nepal: 0 of 82
  Pakistan: 0 of 18
  Philippines: 4 of 66
  South Korea: 0 of 30
  Sri Lanka: 3 of 213
  Taiwan: 1 of 39
  Thailand: 1 of 37
  Vietnam: 0 of 1
(section took 32.4 s)
```

## alerts — RED

- **WARN** cloudwatch: 1 alarm(s) fired since 27/12 14:13Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x6
- **OK** guardduty: no finding updated since 27/12 14:13Z that is not archived
- **RED** eventbridge: 3 rule(s) matched since 27/12 14:13Z: aa-identity-dev-workforce-admin-membership x1, aa-identity-dev-workforce-enable-user x4, aa-sec-dev-sso-admin-signin-aa-admin x20; events: AssumeRoleWithSAML x20, AdminEnableUser x4, AdminAddUserToGroup x1
- **WARN** alert-mail: 2 ops alert e-mail(s): setting_self_approved x2 since 27/12 14:13Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 9/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 27/12 14:13Z; fix or explain each, record.py evidence

```
window: 2026-12-27T14:13:00Z (S325 close) until 2026-12-28T13:53:38Z
cloudwatch 2026-12-28T18:12:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-28T18:07:39.375000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-28T16:52:39.372000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-28T16:47:39.371000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-28T09:09:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-28T08:58:39.372000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-28T08:32:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-28T08:30:39.372000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-28T07:59:39.371000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-28T07:49:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-28T07:16:39.371000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-28T07:14:39.372000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
(section took 21.9 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-identity-dev-workforce-admin-membership: 1 match(es) since 2026-12-27T14:13:00Z
eventbridge aa-identity-dev-workforce-enable-user: 4 match(es) since 2026-12-27T14:13:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 20 match(es) since 2026-12-27T14:13:00Z
secevents: 25 event(s) read from /aws/events/aa-sec-dev-security-events; newest 20 of those read below
secevent 2026-12-28T13:43:08Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T12:19:28Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T11:13:59Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T10:28:32Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T09:41:46Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T08:56:32Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T08:10:44Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T08:10:43Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T07:54:42Z AWS API Call via CloudTrail | cognito-idp AdminEnableUser | resource us-west-1_bCcFvbSOS | by aa-cis-dev-ecs-task-role
secevent 2026-12-28T07:26:57Z AWS API Call via CloudTrail | cognito-idp AdminEnableUser | resource us-west-1_bCcFvbSOS | by aa-cis-dev-ecs-task-role
secevent 2026-12-28T07:26:18Z AWS API Call via CloudTrail | cognito-idp AdminEnableUser | resource us-west-1_bCcFvbSOS | by aa-cis-dev-ecs-task-role
secevent 2026-12-28T07:24:40Z AWS API Call via CloudTrail | cognito-idp AdminEnableUser | resource us-west-1_bCcFvbSOS | by aa-cis-dev-ecs-task-role
secevent 2026-12-28T07:24:20Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T07:22:37Z AWS API Call via CloudTrail | cognito-idp AdminAddUserToGroup | resource us-west-1_bCcFvbSOS | by aa-cis-dev-ecs-task-role
secevent 2026-12-28T06:38:08Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T05:52:50Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T05:06:44Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T04:17:12Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T03:32:09Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T02:46:26Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-27T14:13:00Z total=2 failed=0 templates=[setting_self_approved:succeeded=2]
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 8.84 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 249.75 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 94.49 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 7.19 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 60.14 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 19.42 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 13.79 / limit 25.00, no forecast
```
