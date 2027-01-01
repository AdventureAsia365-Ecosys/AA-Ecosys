# State snapshot — 01/01/2027 22:24 (giờ máy), 2027-01-01 15:24 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 01/01 22:24 (aa365-sso): 1 RED, 3 DRIFT, 2 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-94c1c5b80005)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 591, tp-037, bk-115, crm-119
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 929, acc2 143, acc3 5, anthropic-direct 364, openai-direct 1, typesafe 27090; 24h errors 9; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)
OK      guards     guard runs, start RED lines and CI hygiene green
DRIFT   calendar   2 OVERDUE (OC-040, OC-041), 3 due soon
DRIFT   plan       WIP 9 of cap 8 (7 In Progress, 2 In Review); plan.json: 0 errors, 1 red, 9 warnings
DRIFT   lanes      1 of 1 lane worktree(s) with commits on no remote: s330-root (11, 50 minutes ago)
OK      host       /mnt/d 151 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 1155 live tours: Philippines 4/66, Sri Lanka 3/237, Japan 2/79, India 1/267, Laos 1/142, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 2 alarm(s) fired since 31/12 09:00Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x9, aa-crm-dev-api-p95-latency x1
OK      alerts     guardduty: no finding updated since 31/12 09:00Z that is not archived
RED     alerts     eventbridge: 3 rule(s) matched since 31/12 09:00Z: aa-sec-dev-iam-change x2, aa-sec-dev-aws-health x2, aa-sec-dev-sso-admin-signin-aa-admin x20; events: AssumeRoleWithSAML x20, PutRolePolicy x2, AWS_BE
WARN    alerts     alert-mail: 3 ops alert e-mail(s): dfs_balance_low x1, provider_circuit_open x1, spend_budget x1 since 31/12 09:00Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-shared 3/120
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 31/12 09:00Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 7.9 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-94c1c5b80005)

```
aa-cis-dev-api: aa-cis-dev-api:1509 (latest 1509), image dev-94c1c5b8000589e66f345a354f75d739cef6064f, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1078 (latest 1078), image dev-94c1c5b8000589e66f345a354f75d739cef6064f, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:296 (latest 296), image dev-da145e34a92f87b1eb11cbe1ba8faae6522be911, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:300 (latest 300), image 37d294b75e3dd559cdf735b819bfaef3c8820c4d, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:223 (latest 223), image 996bd557d099a2086abd549b13cfba3f37c1c302, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:322 (latest 322), image fbfa0785406443cc90c74dfd5d6882b990aba272, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:366 (latest 366), image 00d5218956267b47afe1ba6af5419ed87e369230, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:86 (latest 86), image 44294f2152044420794eac7a0a9070c8f34ee8b7, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 14.5 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 94c1c5b80005, schema_version 591
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 37d294b75e3d
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-115
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha fbfa07854064
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-119
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 00d521895626
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 44294f215204
(section took 16.4 s)
```

## migrations — OK

- **OK** applied = latest on main: 591, tp-037, bk-115, crm-119

```
cis: applied 591 (health), latest file on main 591
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-115 (health), latest file on main bk-115
crm: applied crm-119 (health), latest file on main crm-119
(section took 19.9 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
(section took 66.7 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 929, acc2 143, acc3 5, anthropic-direct 364, openai-direct 1, typesafe 27090; 24h errors 9; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 01/01 05:02Z cap    90 USD  MTD 0.5442 USD  24h 929 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 01/01 05:02Z cap    20 USD  MTD 0.0044 USD  24h 143 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 01/01 05:02Z cap    95 USD  MTD 0.0004 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 01/01 05:02Z cap   150 USD  MTD 7.4510 USD  24h 364 ok / 6 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 01/01 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 01/01 05:02Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 01/01 05:02Z cap    10 USD  MTD 0.0000 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 01/01 06:22Z cap     - USD  MTD 0.5934 USD  24h 27090 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 8.5934 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  a3_place_days              anthropic-direct truncated          4
  adhoc_conn_test            anthropic-direct -                  2
  adhoc_conn_test            acc1             truncated          1
  adhoc_conn_test            acc1             -                  1
  adhoc_conn_test            acc2             -                  1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 28.4 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)

```
AA-Ecosys master 4062ceb 2027-01-01T10:27 "docs: the product catalogue and the Today test runbook know the CIS re"; open PRs 0 + 0 bot; last CI CI hygiene success
AA-CIS-App main da145e3 2027-01-01T13:23 "feat: the CIS admin uses the kit AppShell (#2084)"; open PRs 0 + 3 bot; last CI UX measurement success
  bot PRs: #2062, #2046, #2019
AA-Booking main 996bd55 2027-01-01T14:32 "chore: sync UI kit core to AA-CIS-App da145e3 (#597)"; open PRs 0 + 2 bot; last CI Deploy Admin Dev success
  bot PRs: #582, #553
AA-Partner main 00d5218 2027-01-01T15:07 "chore: sync UI kit core to AA-CIS-App da145e3 (#682)"; open PRs 0 + 1 bot; last CI Visual report success
  bot PRs: #629
AA-TripPlanner-Web main 44294f2 2027-01-01T09:42 "chore: sync UI kit core to AA-CIS-App 4b5a0e6 (#406)"; open PRs 0 + 2 bot; last CI Cache cleanup success
  bot PRs: #404, #396
AA-CIS-Infra main 5b99607 2027-01-01T10:08 "feat: a read-only script that shows why two Dev reads are slow (#1330)"; open PRs 0 + 0 bot; last CI Image Scan (running images) success
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 5.3 s)
```

## guards — OK

- **OK** guard runs, start RED lines and CI hygiene green

```
scheduled runs: 51, red 0
(section took 76.4 s)
```

## calendar — DRIFT

- **DRIFT** 2 OVERDUE (OC-040, OC-041), 3 due soon

```
ops calendar 2027-01-01: 2 overdue, 3 due soon, 4 open, 89 lines
OVERDUE    OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
OVERDUE    OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-001  2027-01-02  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
DUE_SOON   OC-011  2027-01-15  tech lead      Open go-live gate lines reach their due dates  [0 past due, 8 within 14 days, of 20 dated rows]
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-105  2027-01-08  agent          Monthly cost ledger reconciliation against the previous month's provider invoices
SCHEDULED  OC-002  2027-01-04  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2027-01-04  agent          Weekly platform report for the business owner
SCHEDULED  OC-110  2027-01-05  agent          Monthly AI red-team run of each app through the gateway (cap 1 USD a run)
(section took 1.3 s)
```

## plan — DRIFT

- **DRIFT** WIP 9 of cap 8 (7 In Progress, 2 In Review); plan.json: 0 errors, 1 red, 9 warnings

```
INFO  waiting for a date, not counted (1): AA-1182 (parked)
INFO  M-PILOT: forecast 2027-01-31 is 57 days after the baseline 2026-12-05
RED   WIP 9 of cap 8 (7 In Progress, 2 In Review): AA-1110, AA-704, AA-1213, AA-1293, AA-1333, AA-1336, AA-1390, AA-1470, AA-1488 — converge before moving a new issue to In Progress
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S326: mở lại, làm trợ lý riêng, không dùng AWS Quick; lát 1 và 2 xong, đang tắt
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
WARN  AA-1488: next names a number with a unit and no 'setting': Ấn Độ: 3 tour thử, đo giá, rồi viết hết 95 tour (trần 8 USD), kèm bảng lan truyền từng tour như Sri Lanka
plan.json: 0 errors, 1 red, 9 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 1 of 1 lane worktree(s) with commits on no remote: s330-root (11, 50 minutes ago)

```
s330-root [docs/s330-session] unpushed commits 11, changed files 0, last commit 50 minutes ago
(section took 0.5 s)
```

## host — OK

- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 14.5 GB, ~/.npm 3.6 GB; lane worktrees under .tmp-session/wt: 1
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 38.5 s)
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## sellable — OK

- **OK** sellable_today 13 of 1155 live tours: Philippines 4/66, Sri Lanka 3/237, Japan 2/79, India 1/267, Laos 1/142, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries

```
SELLABLE {"live_tours": 1155, "sellable_today": 13, "plans": 1215, "missing": {"components": 1140, "hotel_nights": 885, "price": 1140, "supplier": 0, "operating_dmc": 0, "sell_switch": 1141}, "operating_dmc_not_set": 371, "countries": [["Bhutan", 32, 0], ["China", 108, 0], ["India", 267, 1], ["Japan", 79, 2], ["Laos", 142, 1], ["Mongolia", 17, 0], ["Nepal", 82, 0], ["Pakistan", 18, 0], ["Philippines", 66, 4], ["South Korea", 30, 0], ["Sri Lanka", 237, 3], ["Taiwan", 39, 1], ["Thailand", 37, 1], ["Vietnam", 1, 0]], "degraded": []}
  Bhutan: 0 of 32
  China: 0 of 108
  India: 1 of 267
  Japan: 2 of 79
  Laos: 1 of 142
  Mongolia: 0 of 17
  Nepal: 0 of 82
  Pakistan: 0 of 18
  Philippines: 4 of 66
  South Korea: 0 of 30
  Sri Lanka: 3 of 237
  Taiwan: 1 of 39
  Thailand: 1 of 37
  Vietnam: 0 of 1
(section took 34.2 s)
```

## alerts — RED

- **WARN** cloudwatch: 2 alarm(s) fired since 31/12 09:00Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x9, aa-crm-dev-api-p95-latency x1
- **OK** guardduty: no finding updated since 31/12 09:00Z that is not archived
- **RED** eventbridge: 3 rule(s) matched since 31/12 09:00Z: aa-sec-dev-iam-change x2, aa-sec-dev-aws-health x2, aa-sec-dev-sso-admin-signin-aa-admin x20; events: AssumeRoleWithSAML x20, PutRolePolicy x2, AWS_BEDROCK_PLANNED_LIFECYCLE_EVENT x1, AWS_ECS_TASK_PATCHING_RETIREMENT x1
- **WARN** alert-mail: 3 ops alert e-mail(s): dfs_balance_low x1, provider_circuit_open x1, spend_budget x1 since 31/12 09:00Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-shared 3/120
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 31/12 09:00Z; fix or explain each, record.py evidence

```
window: 2026-12-31T09:00:00Z (S329 close) until 2027-01-01T15:24:48Z
cloudwatch 2027-01-01T17:31:48.129000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T17:23:48.131000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T13:23:52.540000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T13:06:52.541000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T12:25:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T12:23:48.131000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T11:39:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T11:22:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T11:21:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T11:17:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T11:16:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T11:12:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T11:11:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T10:57:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T10:37:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T10:22:48.129000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T10:05:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T10:01:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-01T09:58:48.131000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-01T09:57:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
(section took 26.0 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-aws-health: 2 match(es) since 2026-12-31T09:00:00Z
eventbridge aa-sec-dev-iam-change: 2 match(es) since 2026-12-31T09:00:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 20 match(es) since 2026-12-31T09:00:00Z
secevents: 24 event(s) read from /aws/events/aa-sec-dev-security-events; newest 20 of those read below
secevent 2027-01-01T14:30:58Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T13:09:37Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T12:23:35Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T11:16:09Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T11:16:09Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T10:25:00Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T09:37:03Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T07:40:21Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T06:53:38Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T06:18:16Z AWS API Call via CloudTrail | iam PutRolePolicy | resource aa-crm-dev-ecs-task-role | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2027-01-01T06:08:38Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T05:51:20Z AWS API Call via CloudTrail | iam PutRolePolicy | resource aa-crm-dev-ecs-task-role | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2027-01-01T05:23:34Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T04:38:01Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T03:49:54Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T03:02:07Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T02:10:24Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T01:24:15Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T01:24:14Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T01:24:14Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-31T09:00:00Z total=3 failed=0 templates=[dfs_balance_low:succeeded=1, provider_circuit_open:succeeded=1, spend_budget:succeeded=1]
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 2.81 / limit 120.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 5.40 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 1.23 / limit 88.00, no forecast
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 0.15 / limit 12.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 0.33 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 0.20 / limit 25.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 0.06 / limit 10.00, no forecast
```

## Kiểm thêm bằng tay

- TripPlanner: hai Lambda `aa-tripplanner-dev-browse` và `-assembly` cùng `CodeSha256` `uGriXmPB…`, sửa lần cuối 29/12/2026; route `/api/browse?resource=countries` trả 200.
- Bảng job CRM có 2 việc định kỳ đang chờ (đồng bộ Booking, nhịp kiểm); không có wave mở.
- Cảnh báo: bộ nhớ trống của RDS xuống thấp 9 lần trong lúc viết tour Ấn Độ và lúc đo câu truy vấn, nay bình thường; độ trễ CRM tăng một lần trong lúc thử trợ lý trả phí; 2 sự kiện đổi quyền IAM là lúc mở và đóng cửa sổ exec CRM đã duyệt; Sentry `dev` không có lỗi mở.
- Lịch: OC-040 và OC-041 báo quá hạn trên bản master; PR chốt phiên này đóng cả hai.
- Để BẬT: trợ lý AI của CRM cho một đại lý mẫu (Southern Cross, trần 10 USD mỗi tháng); đọc số đếm Booking trên trang Hôm nay của CIS.
- Snapshot RDS `aa-cis-dev-s330-india-20270101` còn giữ.
