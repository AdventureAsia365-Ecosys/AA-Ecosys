# State snapshot — 27/12/2026 21:13 (giờ máy), 2026-12-27 14:13 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 27/12 21:13 (aa365-sso): 2 DRIFT, 4 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-85f193380ea2)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 575, tp-037, bk-111, crm-110
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 176, acc2 31, acc3 5, anthropic-direct 21, openai-direct 1, typesafe 233; 24h errors 6; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/backlog/tracker/plan.json, skill/aa-lessons/lessons.md, docs/audits/2026-12-27-S32
WARN    calendar   4 DUE_SOON (OC-040, OC-041, OC-115, OC-012)
OK      plan       WIP 7 of cap 8 (5 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 9 warnings
OK      lanes      no lane worktree under .tmp-session/wt/
DRIFT   host       memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this li
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
OK      alerts     cloudwatch: no alarm in ALARM, none fired since 27/12 14:10Z
OK      alerts     guardduty: no finding updated since 27/12 14:10Z that is not archived
WARN    alerts     eventbridge: 1 rule(s) matched since 27/12 14:10Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x1; events: AssumeRoleWithSAML x1
OK      alerts     alert-mail: no ops alert e-mail since 27/12 14:10Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 27/12 14:10Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.6 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-85f193380ea2)

```
aa-cis-dev-api: aa-cis-dev-api:1479 (latest 1479), image dev-85f193380ea2673a212e9f61b65bb30f5517232c, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1047 (latest 1047), image dev-85f193380ea2673a212e9f61b65bb30f5517232c, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:255 (latest 255), image dev-76eb2255d18472a8223de7e611e7642780d805b0, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:287 (latest 287), image e32560973d512b19dc33f7084410871fce3c7ffa, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:192 (latest 192), image edee51bd6dd6473d2f836d880003434ae3735fcb, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:296 (latest 296), image 88b6cbdb47eecb8e0d375c16466fa98266e0de38, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:326 (latest 326), image a09fac68d1e07f986f3fadc12477c9996c6d1302, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:80 (latest 80), image f56e04ebaaeca7f6bc6b39baa24221d0d9bef8d8, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 14.9 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 85f193380ea2, schema_version 575
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha e32560973d51
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-111
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 88b6cbdb47ee
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-110
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha a09fac68d1e0
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha f56e04ebaaec
(section took 15.8 s)
```

## migrations — OK

- **OK** applied = latest on main: 575, tp-037, bk-111, crm-110

```
cis: applied 575 (health), latest file on main 575
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-111 (health), latest file on main bk-111
crm: applied crm-110 (health), latest file on main crm-110
(section took 19.7 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
(section took 67.9 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 176, acc2 31, acc3 5, anthropic-direct 21, openai-direct 1, typesafe 233; 24h errors 6; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 27/12 05:00Z cap    90 USD  MTD 2.5338 USD  24h 176 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 27/12 05:00Z cap    20 USD  MTD 0.0357 USD  24h 31 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 27/12 05:00Z cap    95 USD  MTD 0.0102 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 27/12 05:00Z cap   150 USD  MTD 19.8158 USD  24h 21 ok / 3 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 27/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 27/12 05:00Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 27/12 05:00Z cap    10 USD  MTD 4.4980 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 27/12 06:22Z cap     - USD  MTD 1.0813 USD  24h 233 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 27.9748 USD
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
(section took 23.5 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)

```
AA-Ecosys master ff3616a 2026-12-27T11:17 "docs: measured photo delivery numbers and two runbook additions (#1481"; open PRs 0 + 2 bot; last CI Delivery metrics success
  bot PRs: #1394, #1315
AA-CIS-App main 85f1933 2026-12-27T12:19 "fix: listing studios no longer uses up the Content studio sign-ins (#2"; open PRs 0 + 3 bot; last CI UX measurement success
  bot PRs: #1955, #1952, #1904
AA-Booking main edee51b 2026-12-27T13:18 "feat: Booking editors ask before typed text is lost (#551)"; open PRs 0 + 3 bot; last CI Secret Scan (full history) success
  bot PRs: #515, #514, #508
AA-Partner main a09fac6 2026-12-27T12:46 "chore: sync UI kit core to AA-CIS-App 9bd040d (#625)"; open PRs 0 + 2 bot; last CI Visual report success
  bot PRs: #595, #588
AA-TripPlanner-Web main f56e04e 2026-12-27T09:41 "chore: sync UI kit core to AA-CIS-App e5a6e5a (#393)"; open PRs 0 + 2 bot; last CI Deploy Web Dev success
  bot PRs: #382, #380
AA-CIS-Infra main c97d085 2026-12-27T05:13 "docs: the Redis token rotation ends with a CLI call, never a Terraform"; open PRs 0 + 1 bot; last CI Migration Apply (expand auto-apply) success
  bot PRs: #1249
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.4 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/backlog/tracker/plan.json, skill/aa-lessons/lessons.md, docs/audits/2026-12-27-S325-session/jira-drafts.md

```
scheduled runs: 49, red 0
[dirty] main checkout root (AA-Ecosys): 3 changed/untracked file(s): docs/backlog/tracker/plan.json, skill/aa-lessons/lessons.md, docs/audits/2026-12-27-S325-session/jira-drafts.md
(section took 74.5 s)
```

## calendar — WARN

- **WARN** 4 DUE_SOON (OC-040, OC-041, OC-115, OC-012)

```
ops calendar 2026-12-27: 0 overdue, 4 due soon, 4 open, 88 lines
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-115  2026-12-31  tech lead      Tenant API usage retention: the live run is expected to be held (rows over the safety floor)
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-003  2027-01-01  agent          Monthly capacity and cost review (C8)
OK         OC-123  2027-01-01  agent          Monthly Dead Table Registry review with C8: re-check each row's state against the schema dump
OK         OC-001  2027-01-02  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2026-12-28  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-28  agent          Weekly platform report for the business owner
(section took 0.8 s)
```

## plan — OK

- **OK** WIP 7 of cap 8 (5 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 9 warnings

```
INFO  WIP 7 of cap 8 (5 In Progress, 2 In Review): AA-1158, AA-1311, AA-1346, AA-1470, AA-1474, AA-1480, AA-1482
INFO  waiting for a date, not counted (2): AA-1213 (01/2027), AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S314 D3: tạm dừng chờ GAPV/Quick
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
WARN  AA-1474: next names a number with a unit and no 'setting': S325: Đo lại 2 vòng, đã duyệt khoảng 0,12 USD.
plan.json: 0 errors, 0 red, 9 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** no lane worktree under .tmp-session/wt/

```
(section took 0.0 s)
```

## host — DRIFT

- **DRIFT** memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
OVER /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
(section took 24.2 s)
caches: ~/.cache/uv 10.7 GB, ~/.npm 3.0 GB; lane worktrees under .tmp-session/wt: 0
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
(section took 47.5 s)
```

## alerts — WARN

- **OK** cloudwatch: no alarm in ALARM, none fired since 27/12 14:10Z
- **OK** guardduty: no finding updated since 27/12 14:10Z that is not archived
- **WARN** eventbridge: 1 rule(s) matched since 27/12 14:10Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x1; events: AssumeRoleWithSAML x1
- **OK** alert-mail: no ops alert e-mail since 27/12 14:10Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 27/12 14:10Z; fix or explain each, record.py evidence

```
window: 2026-12-27T14:10:00Z (S325 close) until 2026-12-27T14:13:00Z
(section took 200.9 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 1 match(es) since 2026-12-27T14:10:00Z
secevents: 1 event(s) read from /aws/events/aa-sec-dev-security-events; newest 1 of those read below
secevent 2026-12-27T14:12:52Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AA-Admin (SSO) | by SAMLUser
ALERTJOBS since=2026-12-27T14:10:00Z total=0 failed=0
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 8.50 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 239.26 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 90.30 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 6.90 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 57.45 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 18.59 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 13.24 / limit 25.00, no forecast
```

## TripPlanner Lambdas (đọc tay)

- `aa-tripplanner-dev-browse` và `aa-tripplanner-dev-assembly`: Active, cùng một bản code, cập nhật lần cuối 26/12/2026 05:33 UTC.

## Đọc các dòng DRIFT / WARN

- `guards` DRIFT: ba file của chính lượt chốt phiên chưa commit lúc chụp; vào PR gốc cuối phiên.
- `host` DRIFT: chỉ mục memory của agent có 61 dòng, trần 60; gộp ngay trong lượt chốt.
- `jobs` WARN: hai job định kỳ của CRM đang xếp hàng.
- `sentry` SKIP: đọc qua connector, 24 giờ qua không có issue mở trên Dev.
