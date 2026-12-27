# State snapshot — 22/12/2026 16:07 (giờ máy), 2026-12-22 09:07 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 22/12 16:07 (aa365-sso): 2 DRIFT, 4 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-76e54f25e6b3)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 560, tp-037, bk-106, crm-109
WARN    jobs       busy (backend merge / deploy / contract apply wait): shared.job: queued 0, running 1 ([ops_status_sample:running=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 9, acc2 5, acc3 5, anthropic-direct 12, openai-direct 1, typesafe 1; 24h errors 5; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
WARN    calendar   3 DUE_SOON (OC-011, OC-040, OC-041)
OK      plan       WIP 7 of cap 8 (3 In Progress, 4 In Review); plan.json: 0 errors, 0 red, 9 warnings
OK      lanes      no lane worktree under .tmp-session/wt/
DRIFT   host       memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this li
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
OK      alerts     cloudwatch: no alarm in ALARM, none fired since 21/12 12:40Z
OK      alerts     guardduty: no finding updated since 21/12 12:40Z that is not archived
WARN    alerts     eventbridge: 1 rule(s) matched since 21/12 12:40Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x12; events: AssumeRoleWithSAML x12
OK      alerts     alert-mail: no ops alert e-mail since 21/12 12:40Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 7/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 21/12 12:40Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 1.8 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-76e54f25e6b3)

```
aa-cis-dev-api: aa-cis-dev-api:1443 (latest 1443), image dev-76e54f25e6b34032ee52c6873fa80aeb54c09719, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1012 (latest 1012), image dev-76e54f25e6b34032ee52c6873fa80aeb54c09719, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:224 (latest 224), image dev-a581d211ee7a4a6c1f4a84ccaa7626e24b81dd5e, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:267 (latest 267), image 178100eb6e23fcc9547ee551cffad4c39c0ced60, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:180 (latest 180), image 39fdde0b9b295cc9c642e9bcdb91d8a3207cf30e, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:288 (latest 288), image 8af852b775898acbc5f4e72556fec5f1e22ed716, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:306 (latest 306), image 8af852b775898acbc5f4e72556fec5f1e22ed716, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:74 (latest 74), image ca39a432d68978649ae0ba5de8107676f9b9d578, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.9 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 76e54f25e6b3, schema_version 560
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 178100eb6e23
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-106
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 8af852b77589
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-109
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 8af852b77589
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha ca39a432d689
(section took 6.7 s)
```

## migrations — OK

- **OK** applied = latest on main: 560, tp-037, bk-106, crm-109

```
cis: applied 560 (health), latest file on main 560
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-106 (health), latest file on main bk-106
crm: applied crm-109 (health), latest file on main crm-109
(section took 9.8 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): shared.job: queued 0, running 1 ([ops_status_sample:running=1])

```
shared.job: queued 0, running 1 ([ops_status_sample:running=1])
booking.job: queued 0, running 0
crm.job: queued 0, running 0
(section took 30.1 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 9, acc2 5, acc3 5, anthropic-direct 12, openai-direct 1, typesafe 1; 24h errors 5; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 22/12 05:04Z cap    90 USD  MTD 2.3543 USD  24h 9 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 22/12 05:04Z cap    20 USD  MTD 0.0303 USD  24h 5 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 22/12 05:04Z cap    95 USD  MTD 0.0083 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 22/12 05:04Z cap   150 USD  MTD 19.4469 USD  24h 12 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 22/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 22/12 05:04Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 22/12 05:04Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 22/12 06:22Z cap     - USD  MTD 1.0634 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 27.4011 USD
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

- **OK** 7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)

```
AA-Ecosys master ed35ebe 2026-12-22T07:07 "docs: planning chat switch in the catalogue, E2E route module in the r"; open PRs 0 + 2 bot; last CI Delivery metrics success
  bot PRs: #1394, #1315
AA-CIS-App main 76e54f2 2026-12-22T05:18 "feat: planning chat switch per agency and the pilot marker on the Trip"; open PRs 0 + 4 bot; last CI Kit Sync success
  bot PRs: #1955, #1952, #1915, #1904
AA-Booking main 178100e 2026-12-22T07:29 "fix: a price without an end date no longer breaks the agency tariff (#"; open PRs 0 + 4 bot; last CI Release Please success
  bot PRs: #516, #515, #514, #508
AA-Partner main 8af852b 2026-12-22T08:20 "feat: show the simulated price label on AA tours (#597)"; open PRs 0 + 3 bot; last CI Visual report success
  bot PRs: #595, #590, #588
AA-TripPlanner-Web main ca39a43 2026-12-22T05:40 "feat: planning chat switch per agency, off for a pilot until it is tur"; open PRs 0 + 2 bot; last CI Deploy Lambdas success
  bot PRs: #382, #380
AA-CIS-Infra main 1ca8949 2026-12-22T05:32 "chore: copy cis migration 560_aa1186_plan_chat_switch (#1253)"; open PRs 0 + 1 bot; last CI Migration Copy Guard success
  bot PRs: #1249
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.1 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json

```
scheduled runs: 49, red 0
[dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
(section took 66.0 s)
```

## calendar — WARN

- **WARN** 3 DUE_SOON (OC-011, OC-040, OC-041)

```
ops calendar 2026-12-22: 0 overdue, 3 due soon, 5 open, 88 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 13 within 14 days, of 21 dated rows]
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-076              tech lead      Pilot rehearsal marker tenant: run its live erasure through the approved erasure flow  [open since 2026-12-14]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-001  2026-12-27  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
OK         OC-104  2026-12-29  agent          Monthly LLM failover drill: switch off each first provider, two calls per step, restore
OK         OC-120  2026-12-29  agent          Check the TripPlanner chat cassette retention job ran and close the chat record issue
SCHEDULED  OC-002  2026-12-28  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-28  agent          Weekly platform report for the business owner
(section took 0.7 s)
```

## plan — OK

- **OK** WIP 7 of cap 8 (3 In Progress, 4 In Review); plan.json: 0 errors, 0 red, 9 warnings

```
INFO  WIP 7 of cap 8 (3 In Progress, 4 In Review): AA-1158, AA-1402, AA-1455, AA-1456, AA-1460, AA-1461, AA-1470
INFO  waiting for a date, not counted (1): AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S314 D3: tạm dừng chờ GAPV/Quick
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
WARN  AA-1468: next names a number with a unit and no 'setting': S321 lane nặng: cổng chất lượng rẻ; PR tự thân 0 USD; wave mẫu live 3 tour SYNTHETIC trần 1 USD (anh duyệt 21/12)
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
- **OK** /mnt/d 131 GB free; gh version 2.103.3

```
OVER /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
(section took 12.4 s)
caches: ~/.cache/uv 5.2 GB, ~/.npm 2.1 GB; lane worktrees under .tmp-session/wt: 0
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
(section took 35.6 s)
```

## alerts — WARN

- **OK** cloudwatch: no alarm in ALARM, none fired since 21/12 12:40Z
- **OK** guardduty: no finding updated since 21/12 12:40Z that is not archived
- **WARN** eventbridge: 1 rule(s) matched since 21/12 12:40Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x12; events: AssumeRoleWithSAML x12
- **OK** alert-mail: no ops alert e-mail since 21/12 12:40Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 7/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 21/12 12:40Z; fix or explain each, record.py evidence

```
window: 2026-12-21T12:40:00Z (S318 close) until 2026-12-22T09:07:45Z
(section took 21.4 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 12 match(es) since 2026-12-21T12:40:00Z
secevents: 12 event(s) read from /aws/events/aa-sec-dev-security-events; newest 12 of those read below
secevent 2026-12-22T09:04:56Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T08:06:26Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T07:02:34Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T06:17:31Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T05:32:29Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T04:45:49Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T01:41:11Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T00:53:23Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T00:06:18Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T23:20:51Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T23:20:51Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T14:09:05Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-21T12:40:00Z total=0 failed=0
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 6.83 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 193.38 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 72.37 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 5.52 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 45.51 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 10.63 / limit 25.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 14.86 / limit 35.00, no forecast
```

## Read by hand at close (orchestrator, 22/12 16:20 +07)

- **Sentry (dev):** 1 unresolved issue in 24 h, AA-BOOKING-API-6 (OverflowError, 4 events 06:54-06:56Z, all from our own live checks of the rehearsal prices). Fixed by Booking #524, resolved in Sentry with that reason.
- **TripPlanner Lambdas:** `aa-tripplanner-dev-browse` and `-assembly` share CodeSha256 `lV3zJ6yxWGZvXeKrT8DRseCJTNFZzBGNnegf+VniHZo=`, Active, updated 22/12 05:44Z (after TripPlanner #383). `/api/browse?resource=countries` -> 200 (1412 bytes).
- **Web images against the last web commit on main:** CIS admin a581d211, Booking admin 39fdde0b, CRM web 8af852b7, TripPlanner web ca39a432: all equal.
- **EventBridge WARN:** 12 matches of the SSO sign-in rule, the role sessions of `aa365-sso`. Nothing unknown.
- **jobs WARN:** one `ops_status_sample` job running at the moment of the snapshot (routine).
- **guards DRIFT:** the dirty root checkout is material of the close PR (tracker files, this folder).
- **host DRIFT:** two memory notes about staff data merged into one; the index is back at 60 of 60.
- **docs impact:** `docs/contracts/README.md` and the TripPlanner skill reference were updated in this session's root PRs, `docs/ops/job-kinds.md` by the generated sections of the close PR. Read and left as they are: `docs/database/schema-ownership.md` (no new owner or key range), `skill/aa-ecosys-repos/SKILL.md` (no new job owner), `docs/security/vulnerability-management.md` (a pinned pre-release fix is not an exception; the move back is OC-124). Two agent files are flagged for review: TripPlanner `.claude/CLAUDE.md` and Infra `CONTEXT.md`.
- **Mass deletes on main:** none; every commit of the day comes from the agent app or the CI bot.
- **tour-sync:** PASS 16/16 as of 06:13Z, 0 changes owed.
- **Left ON on purpose (Dev, simulated):** the pilot rehearsal set of 12 tours with simulated prices, synthetic DMCs SUP-000085 and SUP-000086 (for the 31/12 rehearsal; removed by GL-29), and the invented pilot marker agency (until the backup check on 23/12).
