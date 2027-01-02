# State snapshot — 02/01/2027 17:44 (giờ máy), 2027-01-02 10:44 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 02/01 17:44 (aa365-sso): 1 RED, 3 DRIFT, 2 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-c40363ccb959)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 593, tp-037, bk-115, crm-120
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
DRIFT   gateway    8 connection(s) ON, access not ok: dataforseo; 24h ok calls by connection: acc1 938, acc2 216, acc3 5, anthropic-direct 741, openai-direct 1, typesafe 31903; 24h errors 24; denied models on acc3; versi
OK      repos      7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
WARN    calendar   3 DUE_SOON (OC-124, OC-011, OC-012)
OK      plan       WIP 7 of cap 8 (6 In Progress, 1 In Review); plan.json: 0 errors, 0 red, 8 warnings
DRIFT   lanes      2 of 5 lane worktree(s) with commits on no remote: s331-close-root (2, 26 minutes ago), s331-l8-aa1495-hint-conflict-root (1, 4 hours ago)
OK      host       /mnt/d 151 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 1325 live tours: Philippines 4/66, Sri Lanka 3/237, Japan 2/79, India 1/267, Laos 1/142, Taiwan 1/39, Thailand 1/37, 0 in 8 other countries
WARN    alerts     cloudwatch: 1 alarm(s) fired since 01/01 15:24Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x3
OK      alerts     guardduty: no finding updated since 01/01 15:24Z that is not archived
RED     alerts     eventbridge: 2 rule(s) matched since 01/01 15:24Z: aa-sec-dev-iam-change x2, aa-sec-dev-sso-admin-signin-aa-admin x12; events: AssumeRoleWithSAML x12, PutRolePolicy x2
WARN    alerts     alert-mail: 2 ops alert e-mail(s): dfs_balance_low x1, provider_circuit_open x1 since 01/01 15:24Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-shared 5/120
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 01/01 15:24Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.4 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-c40363ccb959)

```
aa-cis-dev-api: aa-cis-dev-api:1511 (latest 1511), image dev-c40363ccb9597ee6ed247556ab259c5e6a887321, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1080 (latest 1080), image dev-c40363ccb9597ee6ed247556ab259c5e6a887321, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:300 (latest 300), image dev-c40363ccb9597ee6ed247556ab259c5e6a887321, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:300 (latest 300), image 37d294b75e3dd559cdf735b819bfaef3c8820c4d, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:226 (latest 226), image 1655a140910131ba7579746be9eb3941d33e193e, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:324 (latest 324), image e35cafb5e1600cc9727d0e1d493a23b58aca6544, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:369 (latest 369), image d82b2b38764e4b8113696840abc4144492a370a3, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:87 (latest 87), image 09a3e23c0a3b55df84a910436fc90ff25fdc4bb6, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 10.5 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha c40363ccb959, schema_version 593
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 37d294b75e3d
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-115
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha e35cafb5e160
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-120
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha d82b2b38764e
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 09a3e23c0a3b
(section took 12.0 s)
```

## migrations — OK

- **OK** applied = latest on main: 593, tp-037, bk-115, crm-120

```
cis: applied 593 (health), latest file on main 593
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-115 (health), latest file on main bk-115
crm: applied crm-120 (health), latest file on main crm-120
(section took 16.4 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 2, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1])
(section took 62.7 s)
```

## gateway — DRIFT

- **DRIFT** 8 connection(s) ON, access not ok: dataforseo; 24h ok calls by connection: acc1 938, acc2 216, acc3 5, anthropic-direct 741, openai-direct 1, typesafe 31903; 24h errors 24; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 02/01 05:00Z cap    90 USD  MTD 1.2372 USD  24h 938 ok / 5 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 02/01 05:00Z cap    20 USD  MTD 0.0101 USD  24h 216 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 02/01 05:00Z cap    95 USD  MTD 0.0007 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 02/01 05:00Z cap   150 USD  MTD 19.1001 USD  24h 741 ok / 18 err / 0 expected / 0 circuit-open
  dataforseo         ON  access_denied  probe 02/01 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 02/01 05:00Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 02/01 05:00Z cap    10 USD  MTD 0.0000 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 02/01 06:22Z cap     - USD  MTD 1.4414 USD  24h 31903 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 21.7896 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  a3_place_days              anthropic-direct truncated          10
  a3_atomize                 acc1             truncated          3
  a3_place_days              anthropic-direct -                  3
  adhoc_conn_test            anthropic-direct -                  2
  a3_place_locate            anthropic-direct truncated          2
  adhoc_conn_test            acc1             -                  1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 25.2 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)

```
AA-Ecosys master abdde36 2027-01-02T10:36 "docs: regenerate db-schema-reference.md and ERD (live dump) (#1567)"; open PRs 0 + 0 bot; last CI Delivery metrics success
AA-CIS-App main c40363c 2027-01-02T10:06 "feat: a located place must agree with the lookup's hint (#2088)"; open PRs 0 + 2 bot; last CI Test Durations success
  bot PRs: #2046, #2019
AA-Booking main 1655a14 2027-01-02T06:43 "chore: sync UI kit core to AA-CIS-App 81e92f0 (#600)"; open PRs 0 + 1 bot; last CI Cache cleanup success
  bot PRs: #553
AA-Partner main d82b2b3 2027-01-02T06:42 "chore: sync UI kit core to AA-CIS-App 81e92f0 (#685)"; open PRs 0 + 1 bot; last CI E2E Dev success
  bot PRs: #629
AA-TripPlanner-Web main 09a3e23 2027-01-02T01:01 "chore(deps): bump minimatch from 11.0.10 to 11.0.31 in /frontend in th"; open PRs 0 + 1 bot; last CI Cache cleanup success
  bot PRs: #396
AA-CIS-Infra main 38593b5 2027-01-02T10:25 "chore: copy cis migration 593_aa1495_hint_conflict_setting (#1335)"; open PRs 0 + 0 bot; last CI Compliance AWS success
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.4 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json

```
scheduled runs: 50, red 0
[dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
(section took 78.6 s)
```

## calendar — WARN

- **WARN** 3 DUE_SOON (OC-124, OC-011, OC-012)

```
ops calendar 2027-01-02: 0 overdue, 3 due soon, 4 open, 89 lines
DUE_SOON   OC-124  2027-01-09  agent          Move the image library of the content app back to its official release
DUE_SOON   OC-011  2027-01-15  tech lead      Open go-live gate lines reach their due dates  [0 past due, 8 within 14 days, of 20 dated rows]
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-001  2027-01-08  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
OK         OC-105  2027-01-08  agent          Monthly cost ledger reconciliation against the previous month's provider invoices
SCHEDULED  OC-002  2027-01-04  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2027-01-04  agent          Weekly platform report for the business owner
SCHEDULED  OC-110  2027-01-05  agent          Monthly AI red-team run of each app through the gateway (cap 1 USD a run)
(section took 1.1 s)
```

## plan — OK

- **OK** WIP 7 of cap 8 (6 In Progress, 1 In Review); plan.json: 0 errors, 0 red, 8 warnings

```
INFO  WIP 7 of cap 8 (6 In Progress, 1 In Review): AA-704, AA-1295, AA-1297, AA-1390, AA-1470, AA-1488, AA-1496
INFO  waiting for a date, not counted (1): AA-1182 (parked)
INFO  M-PILOT: forecast 2027-01-31 is 57 days after the baseline 2026-12-05
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S326: mở lại, làm trợ lý riêng, không dùng AWS Quick; lát 1 và 2 xong, đang tắt
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
plan.json: 0 errors, 0 red, 8 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 2 of 5 lane worktree(s) with commits on no remote: s331-close-root (2, 26 minutes ago), s331-l8-aa1495-hint-conflict-root (1, 4 hours ago)

```
s331-close-root [docs/s331-close] unpushed commits 2, changed files 0, last commit 26 minutes ago
s331-l6-aa1495-relookup-root [docs/aa1495-place-lookup-settings] unpushed commits 0, changed files 0, last commit 5 hours ago
s331-l8-aa1495-hint-conflict-root [docs/aa1495-hint-catalogue] unpushed commits 1, changed files 0, last commit 4 hours ago
S331-l0-test-dates [fix/aa-1297-test-dates] unpushed commits 0, changed files 0, last commit 9 hours ago
s331-l5-aa1390-crm-infra [feat/aa-1390-crm-web-admin-urls] unpushed commits 0, changed files 0, last commit 9 hours ago
(section took 0.2 s)
```

## host — OK

- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 14.5 GB, ~/.npm 3.6 GB; lane worktrees under .tmp-session/wt: 5
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 32.7 s)
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## sellable — OK

- **OK** sellable_today 13 of 1325 live tours: Philippines 4/66, Sri Lanka 3/237, Japan 2/79, India 1/267, Laos 1/142, Taiwan 1/39, Thailand 1/37, 0 in 8 other countries

```
SELLABLE {"live_tours": 1325, "sellable_today": 13, "plans": 1385, "missing": {"components": 1310, "hotel_nights": 1017, "price": 1310, "supplier": 0, "operating_dmc": 0, "sell_switch": 1311}, "operating_dmc_not_set": 541, "countries": [["Bhutan", 32, 0], ["China", 108, 0], ["India", 267, 1], ["Indonesia", 170, 0], ["Japan", 79, 2], ["Laos", 142, 1], ["Mongolia", 17, 0], ["Nepal", 82, 0], ["Pakistan", 18, 0], ["Philippines", 66, 4], ["South Korea", 30, 0], ["Sri Lanka", 237, 3], ["Taiwan", 39, 1], ["Thailand", 37, 1], ["Vietnam", 1, 0]], "degraded": []}
  Bhutan: 0 of 32
  China: 0 of 108
  India: 1 of 267
  Indonesia: 0 of 170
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
(section took 36.1 s)
```

## alerts — RED

- **WARN** cloudwatch: 1 alarm(s) fired since 01/01 15:24Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x3
- **OK** guardduty: no finding updated since 01/01 15:24Z that is not archived
- **RED** eventbridge: 2 rule(s) matched since 01/01 15:24Z: aa-sec-dev-iam-change x2, aa-sec-dev-sso-admin-signin-aa-admin x12; events: AssumeRoleWithSAML x12, PutRolePolicy x2
- **WARN** alert-mail: 2 ops alert e-mail(s): dfs_balance_low x1, provider_circuit_open x1 since 01/01 15:24Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-shared 5/120
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 01/01 15:24Z; fix or explain each, record.py evidence

```
window: 2027-01-01T15:24:00Z (S330 close) until 2027-01-02T10:44:52Z
cloudwatch 2027-01-02T14:29:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-02T14:08:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-02T13:47:48.131000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-02T13:46:48.131000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2027-01-02T13:15:48.130000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2027-01-02T13:14:48.131000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
(section took 23.2 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-iam-change: 2 match(es) since 2027-01-01T15:24:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 12 match(es) since 2027-01-01T15:24:00Z
secevents: 14 event(s) read from /aws/events/aa-sec-dev-security-events; newest 14 of those read below
secevent 2027-01-02T10:17:41Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T09:23:15Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T09:14:33Z AWS API Call via CloudTrail | iam PutRolePolicy | resource aa-crm-dev-ecs-task-role | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2027-01-02T08:48:45Z AWS API Call via CloudTrail | iam PutRolePolicy | resource aa-crm-dev-ecs-task-role | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2027-01-02T08:38:01Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T06:06:38Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T05:21:37Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T04:35:06Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T02:30:13Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T01:43:32Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T00:51:51Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-02T00:51:50Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T15:24:53Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2027-01-01T15:24:53Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2027-01-01T15:24:00Z total=2 failed=0 templates=[dfs_balance_low:succeeded=1, provider_circuit_open:succeeded=1]
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 5.34 / limit 120.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 11.70 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 3.02 / limit 88.00, no forecast
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 0.37 / limit 12.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 0.27 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 0.85 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 0.56 / limit 25.00, no forecast
```

## Thêm bằng tay (ngoài phần công cụ đọc)

- TripPlanner: hai Lambda `aa-tripplanner-dev-browse` và `-assembly` cùng `CodeSha256` `uGriXmPB…`, sửa lần cuối 29/12/2026; route `/api/browse?resource=countries` trả 200.
- EventBridge: 2 lượt `PutRolePolicy` là cửa sổ exec CRM đã duyệt (mở 08:48, đóng 09:16 UTC); 12 lượt đăng nhập SSO là phiên làm việc hằng ngày.
- CloudWatch: báo động bộ nhớ RDS đã về OK (gần nhất 14:08–14:29 UTC+7 trong đợt viết tour).
- Sentry (đọc khoảng 17:05 UTC+7): 0 lỗi chưa xử lý.
- DataForSEO: số dư 3,22 USD (4,25 lúc 13:22 trừ 1,03 mua từ khoá đợt 2, tính từ sổ chi). `provider_circuit_open` do mã 40101 bị hiểu sai, đã sửa ở CIS #2087.
- Cố ý để BẬT: trợ lý AI của CRM cho một đại lý mẫu, trần 10 USD mỗi tháng.
- Tài liệu: 3 nhóm trang được báo cần xem lại, không trang nào sai sau thay đổi của phiên: CIS 592 và 593 chỉ thêm setting (chủ sở hữu schema không đổi); Partner đồng bộ kit (menu tài khoản); Infra chỉ thêm địa chỉ trang quản trị CIS và Booking cho web CRM.
