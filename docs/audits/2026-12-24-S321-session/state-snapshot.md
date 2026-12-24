# State snapshot — 24/12/2026 19:38 (giờ máy), 2026-12-24 12:38 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 24/12 19:38 (aa365-sso): 1 RED, 1 DRIFT, 3 WARN, 9 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-2fb880422a53)
OK      health     7 endpoints 200, git_sha = running image tag
WARN    migrations cis: schema reference says 562, health 565 (the DB Schema Dump PR is pending)
OK      jobs       3 job tables idle, no open wave
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 10, acc2 5, acc3 5, anthropic-direct 13, openai-direct 1, typesafe 1; 24h errors 5; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)
DRIFT   guards     1 red scheduled run(s), 2 RED start line(s): AA-CIS-App Nightly integration (random order) failure; [schedule] AA-Ecosys Contracts: its cron never fired (workflow added 2026-10-22); [dirty] main checko
WARN    calendar   4 DUE_SOON (OC-011, OC-040, OC-041, OC-115)
OK      plan       WIP 7 of cap 8 (5 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 10 warnings
OK      lanes      2 lane worktree(s), every commit pushed
OK      host       /mnt/d 151 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 1 alarm(s) fired since 23/12 10:47Z and are back in OK: aa-cis-dev-api-no-healthy-task x2
OK      alerts     guardduty: no finding updated since 23/12 10:47Z that is not archived
RED     alerts     eventbridge: 2 rule(s) matched since 23/12 10:47Z: aa-sec-dev-iam-change x3, aa-sec-dev-sso-admin-signin-aa-admin x16; events: AssumeRoleWithSAML x16, PutRolePolicy x2, DeleteRolePolicy x1
OK      alerts     alert-mail: no ops alert e-mail since 23/12 10:47Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 23/12 10:47Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 1.9 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-2fb880422a53)

```
aa-cis-dev-api: aa-cis-dev-api:1448 (latest 1448), image dev-2fb880422a533f63eedea96dd4ef97512bf18653, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1017 (latest 1017), image dev-2fb880422a533f63eedea96dd4ef97512bf18653, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:228 (latest 228), image dev-385c9d9ec7353557556b2547c98cf76302d83ecf, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:279 (latest 279), image 0a624f7665ed0aef551b343d192c5a16388d363c, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:182 (latest 182), image 677568be4e6a667ef13ca6708d2518b5216368bb, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:294 (latest 294), image 19cf56c<account>f20c882e10f8f923bcf32, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:310 (latest 310), image 069093a991f062d1bcb283ef988e740924ab9142, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:74 (latest 74), image ca39a432d68978649ae0ba5de8107676f9b9d578, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.9 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 2fb880422a53, schema_version 565
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 0a624f7665ed
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-109
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 19cf56c84464
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-109
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 069093a991f0
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha ca39a432d689
(section took 6.9 s)
```

## migrations — WARN

- **WARN** cis: schema reference says 562, health 565 (the DB Schema Dump PR is pending)
- **WARN** booking: schema reference says 108, health 109 (the DB Schema Dump PR is pending)

```
(section took 11.3 s)
cis: applied 565 (health), latest file on main 565
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-109 (health), latest file on main bk-109
crm: applied crm-109 (health), latest file on main crm-109
```

## jobs — OK

- **OK** 3 job tables idle, no open wave

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 0, running 0
(section took 70.9 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 10, acc2 5, acc3 5, anthropic-direct 13, openai-direct 1, typesafe 1; 24h errors 5; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 24/12 05:01Z cap    90 USD  MTD 2.3627 USD  24h 10 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 24/12 05:01Z cap    20 USD  MTD 0.0323 USD  24h 5 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 24/12 05:01Z cap    95 USD  MTD 0.0090 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 24/12 05:01Z cap   150 USD  MTD 19.6643 USD  24h 13 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 24/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 24/12 05:01Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 24/12 05:01Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 24/12 06:22Z cap     - USD  MTD 1.0682 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 27.6344 USD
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
(section took 22.5 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)

```
AA-Ecosys master 546bff1 2026-12-24T12:35 "docs: CIS-down game day repeat 2 correction, the wall clock window was"; open PRs 0 + 3 bot; last CI Delivery metrics success
  bot PRs: #1424, #1394, #1315
AA-CIS-App main 65d7040 2026-12-24T10:15 "feat: CIS migration appends is_synthetic to the TripPlanner tenant vie"; open PRs 0 + 3 bot; last CI Test Durations success
  bot PRs: #1955, #1952, #1904
AA-Booking main 0a624f7 2026-12-24T09:11 "feat: Dev-only E2E finance pair may pay a synthetic supplier bill and "; open PRs 0 + 4 bot; last CI Release Please success
  bot PRs: #516, #515, #514, #508
AA-Partner main 19cf56c 2026-12-24T05:23 "feat: deploy registers the CRM one-off read task revision with the new"; open PRs 0 + 3 bot; last CI E2E Dev success
  bot PRs: #595, #590, #588
AA-TripPlanner-Web main 753ee38 2026-12-24T10:33 "feat: erase markers from the TripPlanner tenant view and a Dev-only sy"; open PRs 0 + 2 bot; last CI Secret Scan (full history) success
  bot PRs: #382, #380
AA-CIS-Infra main b7f110f 2026-12-24T12:25 "fix: service-down alarms drop the wall clock window that CloudWatch do"; open PRs 0 + 1 bot; last CI Terraform Apply Dev success
  bot PRs: #1249
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 5.3 s)
```

## guards — DRIFT

- **DRIFT** 1 red scheduled run(s), 2 RED start line(s): AA-CIS-App Nightly integration (random order) failure; [schedule] AA-Ecosys Contracts: its cron never fired (workflow added 2026-10-22); [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json

```
scheduled runs: 49, red 1
AA-CIS-App Nightly integration (random order) failure
[schedule] AA-Ecosys Contracts: its cron never fired (workflow added 2026-10-22)
[dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
(section took 74.9 s)
```

## calendar — WARN

- **WARN** 4 DUE_SOON (OC-011, OC-040, OC-041, OC-115)

```
ops calendar 2026-12-24: 0 overdue, 4 due soon, 4 open, 88 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 14 within 14 days, of 22 dated rows]
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-115  2026-12-31  tech lead      Tenant API usage retention: the live run is expected to be held (rows over the safety floor)
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-001  2026-12-27  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
OK         OC-104  2026-12-29  agent          Monthly LLM failover drill: switch off each first provider, two calls per step, restore
SCHEDULED  OC-002  2026-12-28  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-28  agent          Weekly platform report for the business owner
(section took 0.9 s)
```

## plan — OK

- **OK** WIP 7 of cap 8 (5 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 10 warnings

```
INFO  WIP 7 of cap 8 (5 In Progress, 2 In Review): AA-1158, AA-1349, AA-1364, AA-1458, AA-1476, AA-1478, AA-1481
INFO  waiting for a date, not counted (3): AA-1213 (01/2027), AA-1386 (01/2027), AA-1470 (waiting:date until 2026-12-25)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
WARN  M-PILOT: criterion 9 is open but names only closed issues (AA-1329, AA-1332, AA-1437): tick it or say what is left
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S314 D3: tạm dừng chờ GAPV/Quick
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
WARN  AA-1481: next names a number with a unit and no 'setting': S322 lane: running-vs-desired task count metric (approved ~2.10 USD/month) + alarms; wall clock window does not persist (Infra #1272 off); then game day repeat 3 (approval to scale CIS)
plan.json: 0 errors, 0 red, 10 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** 2 lane worktree(s), every commit pushed

```
s321-l6-check-register-root [feat/aa1473-check-register] unpushed commits 0, changed files 0, last commit 8 hours ago
s321-l5-booking-agency-isolation-booking [feat/aa-1476-agency-isolation] unpushed commits 0, changed files 1, last commit 11 hours ago
(section took 0.1 s)
```

## host — OK

- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 10.6 GB, ~/.npm 2.6 GB; lane worktrees under .tmp-session/wt: 2
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 18.9 s)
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
(section took 210.1 s)
```

## alerts — RED

- **WARN** cloudwatch: 1 alarm(s) fired since 23/12 10:47Z and are back in OK: aa-cis-dev-api-no-healthy-task x2
- **OK** guardduty: no finding updated since 23/12 10:47Z that is not archived
- **RED** eventbridge: 2 rule(s) matched since 23/12 10:47Z: aa-sec-dev-iam-change x3, aa-sec-dev-sso-admin-signin-aa-admin x16; events: AssumeRoleWithSAML x16, PutRolePolicy x2, DeleteRolePolicy x1
- **OK** alert-mail: no ops alert e-mail since 23/12 10:47Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 23/12 10:47Z; fix or explain each, record.py evidence

```
window: 2026-12-23T10:47:00Z (S320 close) until 2026-12-24T12:38:40Z
cloudwatch 2026-12-24T18:50:50.520000+07:00 aa-cis-dev-api-no-healthy-task: Alarm updated from ALARM to OK
cloudwatch 2026-12-24T18:42:50.519000+07:00 aa-cis-dev-api-no-healthy-task: Alarm updated from OK to ALARM
cloudwatch 2026-12-24T16:12:25.732000+07:00 aa-cis-dev-api-no-healthy-task: Alarm updated from ALARM to OK
cloudwatch 2026-12-24T16:08:25.731000+07:00 aa-cis-dev-api-no-healthy-task: Alarm updated from OK to ALARM
(section took 23.2 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-iam-change: 3 match(es) since 2026-12-23T10:47:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 16 match(es) since 2026-12-23T10:47:00Z
secevents: 19 event(s) read from /aws/events/aa-sec-dev-security-events; newest 19 of those read below
secevent 2026-12-24T12:18:26Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T11:32:35Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T10:47:15Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T10:01:34Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T09:11:16Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T08:34:43Z AWS API Call via CloudTrail | iam PutRolePolicy | resource aa-cis-dev-agent-session | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2026-12-24T08:34:42Z AWS API Call via CloudTrail | iam PutRolePolicy | resource aa-cis-dev-app-deploy | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2026-12-24T08:34:42Z AWS API Call via CloudTrail | iam DeleteRolePolicy | resource aa-crm-dev-web-ecs-task-role | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2026-12-24T08:26:08Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T07:40:55Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T06:01:45Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T05:16:41Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T04:31:37Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T03:46:35Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T02:59:25Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T02:11:48Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T23:20:06Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T23:20:05Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T12:04:59Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-23T10:47:00Z total=0 failed=0
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 7.50 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 211.67 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 79.57 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 6.07 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 50.30 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 16.36 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 11.68 / limit 25.00, no forecast
```

## Orchestrator notes (by hand, S321 close)

- **migrations WARN:** the schema reference lagged at 562 while the DB is at 565. Bot PR root #1424 merged at 24371148
  during the close, so the reference now matches.
- **guards DRIFT, CIS Nightly integration:** the runs of 22/12 and 23/12 failed on the two tests AA-1478 makes
  deterministic (aa1173 review check date, aa1410 parallel reservations). The 23/12 run started before the AA-1478
  fix merged. Tonight's scheduled run (24/12 about 23:50Z) is the proof, and AA-1478 waits for it.
- **guards, Contracts cron never fired:** a known start line, carried over (Contracts runs on push and on dispatch;
  run 51509745910 green today).
- **dirty main checkout:** `docs/backlog/tracker/plan.json` is local by design and not committed.
- **alerts RED, eventbridge:** `aa-sec-dev-iam-change` x3 (PutRolePolicy x2, DeleteRolePolicy x1) is the tech lead's
  3-target protected IAM apply for AA-1440 (24/12 afternoon). `aa-sec-dev-sso-admin-signin-aa-admin` x16
  (AssumeRoleWithSAML) is the tech lead's and the agent's SSO sessions of the day. All expected.
- **alerts WARN, cloudwatch:** `aa-cis-dev-api-no-healthy-task` x2 are the two approved CIS-down game days
  (09:08Z, 11:42Z), both back in OK.
- **sentry:** `is:unresolved environment:dev`, last seen within the window: 0 issues.
- **lanes:** the 2 lane worktrees left are removed in the clean-up step.
