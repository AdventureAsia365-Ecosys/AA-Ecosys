# State snapshot — 30/12/2026 19:52 (giờ máy), 2026-12-30 12:52 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 30/12 19:52 (aa365-sso): 3 DRIFT, 2 WARN, 9 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-f2216289727d)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 587, tp-037, bk-115, crm-117
OK      jobs       3 job tables idle, no open wave
DRIFT   gateway    8 connection(s) ON, access not ok: dataforseo; 24h ok calls by connection: acc1 180, acc2 83, acc3 5, anthropic-direct 311, typesafe 9228; 24h errors 8; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
WARN    calendar   5 DUE_SOON (OC-040, OC-041, OC-003, OC-123, OC-012)
DRIFT   plan       WIP 9 of cap 8 (8 In Progress, 1 In Review); plan.json: 0 errors, 1 red, 12 warnings
OK      lanes      1 lane worktree(s), every commit pushed
OK      host       /mnt/d 151 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 1017 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/113, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 1 alarm(s) fired since 29/12 13:35Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x3
OK      alerts     guardduty: no finding updated since 29/12 13:35Z that is not archived
WARN    alerts     eventbridge: 1 rule(s) matched since 29/12 13:35Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x15; events: AssumeRoleWithSAML x15
WARN    alerts     alert-mail: 1 ops alert e-mail(s): provider_circuit_open x1 since 29/12 13:35Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 10/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 29/12 13:35Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 3.0 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-f2216289727d)

```
aa-cis-dev-api: aa-cis-dev-api:1501 (latest 1501), image dev-f2216289727d61b218a369f91bcd178b42670063, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1069 (latest 1069), image dev-f2216289727d61b218a369f91bcd178b42670063, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:281 (latest 281), image dev-f2216289727d61b218a369f91bcd178b42670063, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:298 (latest 298), image 48a13292ccd9333548ec5999c3ac23e0716a6145, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:211 (latest 211), image 48a13292ccd9333548ec5999c3ac23e0716a6145, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:310 (latest 310), image 3bc41ca84016f4f2b5267d7753940ca34a5f82d3, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:347 (latest 347), image 3bc41ca84016f4f2b5267d7753940ca34a5f82d3, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:82 (latest 82), image ce8e76cb<account>cc1f5a69da30a1836746, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 9.2 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha f2216289727d, schema_version 587
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 48a13292ccd9
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-115
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 3bc41ca84016
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-117
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 3bc41ca84016
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha ce8e76cb2379
(section took 10.2 s)
```

## migrations — OK

- **OK** applied = latest on main: 587, tp-037, bk-115, crm-117

```
cis: applied 587 (health), latest file on main 587
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-115 (health), latest file on main bk-115
crm: applied crm-117 (health), latest file on main crm-117
(section took 14.5 s)
```

## jobs — OK

- **OK** 3 job tables idle, no open wave

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 0, running 0
(section took 70.8 s)
```

## gateway — DRIFT

- **DRIFT** 8 connection(s) ON, access not ok: dataforseo; 24h ok calls by connection: acc1 180, acc2 83, acc3 5, anthropic-direct 311, typesafe 9228; 24h errors 8; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 30/12 05:00Z cap    90 USD  MTD 2.8715 USD  24h 180 ok / 3 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 30/12 05:00Z cap    20 USD  MTD 0.0398 USD  24h 83 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 30/12 05:00Z cap    95 USD  MTD 0.0113 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 30/12 05:00Z cap   150 USD  MTD 24.7770 USD  24h 311 ok / 3 err / 0 expected / 0 circuit-open
  dataforseo         ON  access_denied  probe 30/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 30/12 05:00Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 30/12 05:00Z cap    10 USD  MTD 4.4980 USD  24h 0 ok / 1 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 30/12 06:22Z cap     - USD  MTD 1.3734 USD  24h 9228 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 33.5710 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  adhoc_conn_test            anthropic-direct -                  3
  adhoc_conn_test            acc1             -                  2
  adhoc_conn_test            acc1             truncated          1
  adhoc_conn_test            acc2             -                  1
  adhoc_conn_test            openai-direct    -                  1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 33.3 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)

```
AA-Ecosys master ed68eb1 2026-12-30T12:37 "docs: App health opens from the status page in the catalogue and the g"; open PRs 0 + 0 bot; last CI Delivery metrics success
AA-CIS-App main f221628 2026-12-30T12:19 "feat: retire the App health page and say a status reason in the page l"; open PRs 0 + 2 bot; last CI UX measurement success
  bot PRs: #2046, #2019
AA-Booking main b7de9ae 2026-12-30T11:39 "feat: supplier code series, TEST- for test suppliers and SUP- renumber"; open PRs 0 + 1 bot; last CI Migration sync wake-up success
  bot PRs: #553
AA-Partner main 3bc41ca 2026-12-30T11:49 "feat: the longest emergency access time is a platform setting (#654)"; open PRs 0 + 1 bot; last CI Visual report success
  bot PRs: #629
AA-TripPlanner-Web main ce8e76c 2026-12-29T01:38 "feat: the agency planner's start page shows the agency's logo and intr"; open PRs 0 + 1 bot; last CI Cache cleanup success
  bot PRs: #396
AA-CIS-Infra main 817339f 2026-12-30T12:01 "chore: copy crm migration 117_breakglass_max_setting (#1321)"; open PRs 0 + 0 bot; last CI DB Freshness Probe (shared RDS) success
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.8 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json

```
scheduled runs: 51, red 0
[dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
(section took 84.7 s)
```

## calendar — WARN

- **WARN** 5 DUE_SOON (OC-040, OC-041, OC-003, OC-123, OC-012)

```
ops calendar 2026-12-30: 0 overdue, 5 due soon, 4 open, 89 lines
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-003  2027-01-01  agent          Monthly capacity and cost review (C8)
DUE_SOON   OC-123  2027-01-01  agent          Monthly Dead Table Registry review with C8: re-check each row's state against the schema dump
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-001  2027-01-02  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2027-01-04  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2027-01-04  agent          Weekly platform report for the business owner
SCHEDULED  OC-110  2027-01-05  agent          Monthly AI red-team run of each app through the gateway (cap 1 USD a run)
(section took 1.2 s)
```

## plan — DRIFT

- **DRIFT** WIP 9 of cap 8 (8 In Progress, 1 In Review); plan.json: 0 errors, 1 red, 12 warnings

```
INFO  waiting for a date, not counted (2): AA-1182 (parked), AA-1213 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
RED   WIP 9 of cap 8 (8 In Progress, 1 In Review): AA-1110, AA-704, AA-1243, AA-1300, AA-1340, AA-1470, AA-1487, AA-1488, AA-1491 — converge before moving a new issue to In Progress
WARN  AA-1297: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1298: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1333: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1487: session 'S329' not in SES_ORDER (index.html)
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S326: mở lại, làm trợ lý riêng, không dùng AWS Quick; lát 1 và 2 xong, đang tắt
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
plan.json: 0 errors, 1 red, 12 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** 1 lane worktree(s), every commit pushed

```
s328-close [docs/s328-close] unpushed commits 0, changed files 1, last commit 29 minutes ago
(section took 1.5 s)
```

## host — OK

- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 14.4 GB, ~/.npm 3.4 GB; lane worktrees under .tmp-session/wt: 1
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 55.2 s)
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## sellable — OK

- **OK** sellable_today 13 of 1017 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/113, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries

```
SELLABLE {"live_tours": 1017, "sellable_today": 13, "plans": 1078, "missing": {"components": 1002, "hotel_nights": 757, "price": 1002, "supplier": 0, "operating_dmc": 0, "sell_switch": 1003}, "operating_dmc_not_set": 234, "countries": [["Bhutan", 32, 0], ["China", 108, 0], ["India", 182, 1], ["Japan", 79, 2], ["Laos", 113, 1], ["Mongolia", 17, 0], ["Nepal", 82, 0], ["Pakistan", 18, 0], ["Philippines", 66, 4], ["South Korea", 30, 0], ["Sri Lanka", 213, 3], ["Taiwan", 39, 1], ["Thailand", 37, 1], ["Vietnam", 1, 0]], "degraded": []}
  Bhutan: 0 of 32
  China: 0 of 108
  India: 1 of 182
  Japan: 2 of 79
  Laos: 1 of 113
  Mongolia: 0 of 17
  Nepal: 0 of 82
  Pakistan: 0 of 18
  Philippines: 4 of 66
  South Korea: 0 of 30
  Sri Lanka: 3 of 213
  Taiwan: 1 of 39
  Thailand: 1 of 37
  Vietnam: 0 of 1
(section took 42.9 s)
```

## alerts — WARN

- **WARN** cloudwatch: 1 alarm(s) fired since 29/12 13:35Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x3
- **OK** guardduty: no finding updated since 29/12 13:35Z that is not archived
- **WARN** eventbridge: 1 rule(s) matched since 29/12 13:35Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x15; events: AssumeRoleWithSAML x15
- **WARN** alert-mail: 1 ops alert e-mail(s): provider_circuit_open x1 since 29/12 13:35Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 10/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 29/12 13:35Z; fix or explain each, record.py evidence

```
window: 2026-12-29T13:35:00Z (S327 close) until 2026-12-30T12:52:42Z
cloudwatch 2026-12-30T19:38:48.132000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-30T19:37:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-30T19:33:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-30T19:29:48.132000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-30T18:47:48.132000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-30T18:39:32.627000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
(section took 29.3 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 15 match(es) since 2026-12-29T13:35:00Z
secevents: 15 event(s) read from /aws/events/aa-sec-dev-security-events; newest 15 of those read below
secevent 2026-12-30T12:08:57Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T11:23:30Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T10:34:08Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T09:48:57Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T09:00:59Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T08:15:13Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T07:28:13Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T06:37:24Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T05:51:33Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T05:01:40Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T04:16:09Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T03:19:19Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T02:24:57Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T23:24:31Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T23:24:31Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-29T13:35:00Z total=1 failed=0 templates=[provider_circuit_open:succeeded=1]
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 9.52 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 269.37 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 102.31 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 7.72 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 65.27 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 20.96 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 14.83 / limit 25.00, no forecast
```
