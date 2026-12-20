# State snapshot — 20/12/2026 20:27 (giờ máy), 2026-12-20 13:27 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 20/12 20:27 (aa365-sso): 1 DRIFT, 4 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-97141d77293f)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 558, tp-037, bk-105, crm-108
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 7, acc2 5, acc3 5, anthropic-direct 11, openai-direct 1, typesafe 1; 24h errors 5; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)
DRIFT   guards     1 red scheduled run(s), 1 RED start line(s): AA-Partner E2E Dev failure; [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.
WARN    calendar   3 DUE_SOON (OC-011, OC-040, OC-041)
OK      plan       WIP 4 of cap 8 (2 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 9 warnings
OK      lanes      no lane worktree under .tmp-session/wt/
OK      host       /mnt/d 131 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      alerts     cloudwatch: no alarm in ALARM, none fired since 19/12 12:20Z
OK      alerts     guardduty: no finding updated since 19/12 12:20Z that is not archived
WARN    alerts     eventbridge: 2 rule(s) matched since 19/12 12:20Z (routine only): aa-sec-dev-aws-health x1, aa-sec-dev-sso-admin-signin-aa-admin x11; events: AssumeRoleWithSAML x8
OK      alerts     alert-mail: no ops alert e-mail since 19/12 12:20Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 6/10
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.1 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-97141d77293f)

```
aa-cis-dev-api: aa-cis-dev-api:1438 (latest 1438), image dev-97141d77293f3c6a6b87ad43a743f84aad52c2f0, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1007 (latest 1007), image dev-97141d77293f3c6a6b87ad43a743f84aad52c2f0, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:221 (latest 221), image dev-0e3eac5516fb71a8cb5293cc366ce0bfaeb273ff, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:259 (latest 259), image 53a32481dbfcacaa9ebe78b49168c12d4daacfe1, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:178 (latest 178), image 7b0319295d78a41704a3d9a0191ed07496188063, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:285 (latest 285), image ab3fe41959e073310f8dc2fca3f3ceed0dfb9db3, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:298 (latest 298), image 04590b9801d47333bca9c7ee2f602e3454c05691, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:73 (latest 73), image 27769fc6e987b05f0e178247490ce763a27c703a, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 6.0 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 97141d77293f, schema_version 558
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 53a32481dbfc
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-105
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha ab3fe41959e0
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-108
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 04590b9801d4
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 27769fc6e987
(section took 6.8 s)
```

## migrations — OK

- **OK** applied = latest on main: 558, tp-037, bk-105, crm-108

```
cis: applied 558 (health), latest file on main 558
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-105 (health), latest file on main bk-105
crm: applied crm-108 (health), latest file on main crm-108
(section took 10.9 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
(section took 24.5 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 7, acc2 5, acc3 5, anthropic-direct 11, openai-direct 1, typesafe 1; 24h errors 5; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 20/12 05:03Z cap    90 USD  MTD 2.1945 USD  24h 7 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 20/12 05:03Z cap    20 USD  MTD 0.0284 USD  24h 5 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 20/12 05:03Z cap    95 USD  MTD 0.0076 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 20/12 05:03Z cap   150 USD  MTD 18.9248 USD  24h 11 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 20/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 20/12 05:03Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 20/12 05:03Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 20/12 06:22Z cap     - USD  MTD 1.0600 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 26.7132 USD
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
(section took 23.5 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)

```
AA-Ecosys master 44fa824 2026-12-20T12:25 "docs: catalogue maps the CIS tour workspace page and route to Master c"; open PRs 0 + 1 bot; last CI Delivery metrics success
  bot PRs: #1315
AA-CIS-App main 97141d7 2026-12-20T13:11 "fix: the tour workspace opens a taken-down tour whose source versions "; open PRs 0 + 3 bot; last CI Deploy Dev success
  bot PRs: #1915, #1904, #1893
AA-Booking main 53a3248 2026-12-20T11:36 "feat: tour DMC suggestions also name a DMC waiting for activation (#51"; open PRs 0 + 2 bot; last CI Secret Scan (full history) success
  bot PRs: #508, #485
AA-Partner main 9ca0b24 2026-12-20T12:44 "docs: workqueue registry copy drops the CIS place card review queue (#"; open PRs 0 + 1 bot; last CI Release Please success
  bot PRs: #564
AA-TripPlanner-Web main de9e6f4 2026-12-20T09:53 "feat: TripPlanner country browse reads the places CIS stores per tour "; open PRs 0 + 1 bot; last CI CodeQL success
  bot PRs: #371
AA-CIS-Infra main 584e584 2026-12-20T08:34 "chore: copy booking migration 105_tour_dmc_confirm_cap (#1247)"; open PRs 0 + 0 bot; last CI Image Scan (running images) success
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.9 s)
```

## guards — DRIFT

- **DRIFT** 1 red scheduled run(s), 1 RED start line(s): AA-Partner E2E Dev failure; [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json

```
scheduled runs: 47, red 1
AA-Partner E2E Dev failure
[dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
(section took 77.5 s)
```

## calendar — WARN

- **WARN** 3 DUE_SOON (OC-011, OC-040, OC-041)

```
ops calendar 2026-12-20: 0 overdue, 3 due soon, 5 open, 87 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 13 within 14 days, of 21 dated rows]
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-076              tech lead      Pilot rehearsal marker tenant: run its live erasure through the approved erasure flow  [open since 2026-12-14]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-001  2026-12-27  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2026-12-21  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-21  agent          Weekly platform report for the business owner
(section took 0.9 s)
```

## plan — OK

- **OK** WIP 4 of cap 8 (2 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 9 warnings

```
INFO  WIP 4 of cap 8 (2 In Progress, 2 In Review): AA-1158, AA-1419, AA-1425, AA-1449
INFO  waiting for a date, not counted (1): AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S314 D3: tạm dừng chờ GAPV/Quick
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-1186: next names a number with a unit and no 'setting': AI · S298: scrub PII chat TripPlanner (TP #310), kind giữ cassette 30 ngày (CIS 500), ca red-team tiếng Việt (Partner #416), runner root #1073, sửa judge (TP #311, Partner #417); red-team TripPlanner 13/1 (lượt fail = judge báo nhầm) + CRM 12/12, tổng 0,0573/1 USD; retention DRY RUN 0 dòng; còn: dòng Compliance retention_live_enabled xanh khi cassette đủ 30 ngày · ≥29/12: dòng retention_live_enabled xanh khi cassette đủ 30 ngày (kind từ S298)
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
plan.json: 0 errors, 0 red, 9 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** no lane worktree under .tmp-session/wt/

```
(section took 0.0 s)
```

## host — OK

- **OK** /mnt/d 131 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 4.3 GB, ~/.npm 2.0 GB; lane worktrees under .tmp-session/wt: 1
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 13.7 s)
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## alerts — WARN

- **OK** cloudwatch: no alarm in ALARM, none fired since 19/12 12:20Z
- **OK** guardduty: no finding updated since 19/12 12:20Z that is not archived
- **WARN** eventbridge: 2 rule(s) matched since 19/12 12:20Z (routine only): aa-sec-dev-aws-health x1, aa-sec-dev-sso-admin-signin-aa-admin x11; events: AssumeRoleWithSAML x8
- **OK** alert-mail: no ops alert e-mail since 19/12 12:20Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 6/10

```
window: 2026-12-19T12:20:00Z (S316 close) until 2026-12-20T13:27:14Z
(section took 22.4 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-aws-health: 1 match(es) since 2026-12-19T12:20:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 11 match(es) since 2026-12-19T12:20:00Z
secevents: 8 event(s) read from /aws/events/aa-sec-dev-security-events; newest 8 of those read below
secevent 2026-12-20T13:02:33Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-20T12:17:10Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-20T11:27:16Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-20T10:41:44Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-20T09:50:57Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-20T08:10:23Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-20T07:25:08Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-20T06:30:19Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-19T12:20:00Z total=0 failed=0
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 6.21 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 176.19 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 65.73 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 5.00 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 41.24 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 9.66 / limit 25.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 13.46 / limit 35.00, no forecast
```
