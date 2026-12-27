# State snapshot — 26/12/2026 18:19 (giờ máy), 2026-12-26 11:19 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 26/12 18:19 (aa365-sso): 1 RED, 2 DRIFT, 3 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-3c8d50248943)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 573, tp-037, bk-111, crm-110
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 195, acc2 33, acc3 7, anthropic-direct 24, openai-direct 3, typesafe 447; 24h errors 6; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 16 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/guides/devops.md, docs/linear-export/README.md ..
WARN    calendar   5 DUE_SOON (OC-011, OC-040, OC-041, OC-115, OC-012)
OK      plan       WIP 8 of cap 8 (5 In Progress, 3 In Review); plan.json: 0 errors, 0 red, 8 warnings
OK      lanes      2 lane worktree(s), every commit pushed
DRIFT   host       memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this li
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 1 alarm(s) fired since 25/12 10:50Z and are back in OK: aa-cis-dev-admin-service-short x1
OK      alerts     guardduty: no finding updated since 25/12 10:50Z that is not archived
RED     alerts     eventbridge: 2 rule(s) matched since 25/12 10:50Z: aa-sec-dev-iam-change x1, aa-sec-dev-sso-admin-signin-aa-admin x12; events: AssumeRoleWithSAML x12, CreatePolicyVersion x1
OK      alerts     alert-mail: no ops alert e-mail since 25/12 10:50Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 25/12 10:50Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 1.9 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-3c8d50248943)

```
aa-cis-dev-api: aa-cis-dev-api:1461 (latest 1461), image dev-3c8d50248943f4c5121e8facdbe05a1e0793cf96, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1029 (latest 1029), image dev-3c8d50248943f4c5121e8facdbe05a1e0793cf96, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:239 (latest 239), image dev-3c8d50248943f4c5121e8facdbe05a1e0793cf96, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:283 (latest 283), image 13756f596c009fdf401145d6be1a131694bb0337, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:187 (latest 187), image 498f0639159f6e542db000697d3818e57ab910ae, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:296 (latest 296), image 88b6cbdb47eecb8e0d375c16466fa98266e0de38, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:319 (latest 319), image 88b6cbdb47eecb8e0d375c16466fa98266e0de38, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:78 (latest 78), image 23140616a6437e28ae8708284e7f510d70b4362b, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.8 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 3c8d50248943, schema_version 573
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 13756f596c00
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-111
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 88b6cbdb47ee
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-110
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 88b6cbdb47ee
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 23140616a643
(section took 6.6 s)
```

## migrations — OK

- **OK** applied = latest on main: 573, tp-037, bk-111, crm-110

```
cis: applied 573 (health), latest file on main 573
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-111 (health), latest file on main bk-111
crm: applied crm-110 (health), latest file on main crm-110
(section took 10.2 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
(section took 63.7 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 195, acc2 33, acc3 7, anthropic-direct 24, openai-direct 3, typesafe 447; 24h errors 6; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 26/12 05:05Z cap    90 USD  MTD 2.4610 USD  24h 195 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 26/12 05:05Z cap    20 USD  MTD 0.0346 USD  24h 33 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 26/12 05:05Z cap    95 USD  MTD 0.0098 USD  24h 7 ok / 0 err / 0 expected / 1 circuit-open
  anthropic-direct   ON  ok             probe 26/12 05:05Z cap   150 USD  MTD 19.7007 USD  24h 24 ok / 3 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 26/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 26/12 05:05Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 26/12 05:05Z cap    10 USD  MTD 4.4980 USD  24h 3 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 26/12 06:22Z cap     - USD  MTD 1.0759 USD  24h 447 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 27.7801 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  adhoc_conn_test            anthropic-direct truncated          2
  adhoc_conn_test            acc1             truncated          1
  adhoc_conn_test            acc1             -                  1
  adhoc_conn_test            acc2             -                  1
  adhoc_conn_test            anthropic-direct -                  1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
  acc3               adhoc_aa1194               access_denied      1
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 22.4 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)

```
AA-Ecosys master 7bcd47c 2026-12-26T10:53 "docs: Content Trace is part of Content quality in the CIS admin guides"; open PRs 0 + 2 bot; last CI CI hygiene success
  bot PRs: #1394, #1315
AA-CIS-App main 3c8d502 2026-12-26T10:44 "feat: tenant content QA is one pieces workspace with a gate pivot and "; open PRs 0 + 3 bot; last CI UX measurement success
  bot PRs: #1955, #1952, #1904
AA-Booking main 498f063 2026-12-26T10:47 "chore: sync UI kit core to AA-CIS-App dddc92d (#545)"; open PRs 0 + 3 bot; last CI Release Please success
  bot PRs: #515, #514, #508
AA-Partner main 88b6cbd 2026-12-26T11:00 "feat: legal pages on the kit LegalDocument with the AI features of the"; open PRs 0 + 2 bot; last CI E2E Dev cancelled
  bot PRs: #595, #588
AA-TripPlanner-Web main 2314061 2026-12-26T10:42 "chore: sync UI kit core to AA-CIS-App dddc92d (#391)"; open PRs 0 + 3 bot; last CI Secret Scan (full history) success
  bot PRs: #392, #382, #380
AA-CIS-Infra main 18d6482 2026-12-26T08:03 "chore: copy booking migration 111_agency_row_level_security (#1285)"; open PRs 0 + 1 bot; last CI DB Tour Liveness Gate (shared RDS) success
  bot PRs: #1249
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 5.2 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 16 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/guides/devops.md, docs/linear-export/README.md ...

```
scheduled runs: 49, red 0
[dirty] main checkout root (AA-Ecosys): 16 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/guides/devops.md, docs/linear-export/README.md ...
(section took 75.7 s)
```

## calendar — WARN

- **WARN** 5 DUE_SOON (OC-011, OC-040, OC-041, OC-115, OC-012)

```
ops calendar 2026-12-26: 0 overdue, 5 due soon, 4 open, 88 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 14 within 14 days, of 22 dated rows]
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
(section took 0.7 s)
```

## plan — OK

- **OK** WIP 8 of cap 8 (5 In Progress, 3 In Review); plan.json: 0 errors, 0 red, 8 warnings

```
INFO  WIP 8 of cap 8 (5 In Progress, 3 In Review): AA-1158, AA-1309, AA-1311, AA-1346, AA-1470, AA-1474, AA-1480, AA-1482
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
plan.json: 0 errors, 0 red, 8 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** 2 lane worktree(s), every commit pushed

```
s323-l11-aa1309-tenant-qa-root [docs/aa-1309-surface-snapshot] unpushed commits 0, changed files 0, last commit 2 hours ago
s323-l10-aa1346-legal-document-tp [feat/aa-1346-legal-document] unpushed commits 0, changed files 0, last commit 25 minutes ago
(section took 0.2 s)
```

## host — DRIFT

- **DRIFT** memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
OVER /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
(section took 20.6 s)
caches: ~/.cache/uv 10.7 GB, ~/.npm 2.9 GB; lane worktrees under .tmp-session/wt: 2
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
(section took 43.2 s)
```

## alerts — RED

- **WARN** cloudwatch: 1 alarm(s) fired since 25/12 10:50Z and are back in OK: aa-cis-dev-admin-service-short x1
- **OK** guardduty: no finding updated since 25/12 10:50Z that is not archived
- **RED** eventbridge: 2 rule(s) matched since 25/12 10:50Z: aa-sec-dev-iam-change x1, aa-sec-dev-sso-admin-signin-aa-admin x12; events: AssumeRoleWithSAML x12, CreatePolicyVersion x1
- **OK** alert-mail: no ops alert e-mail since 25/12 10:50Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 25/12 10:50Z; fix or explain each, record.py evidence

```
window: 2026-12-25T10:50:00Z (S322 close) until 2026-12-26T11:19:59Z
cloudwatch 2026-12-26T16:34:26.672000+07:00 aa-cis-dev-admin-service-short: Alarm updated from ALARM to OK
cloudwatch 2026-12-26T16:33:26.672000+07:00 aa-cis-dev-admin-service-short: Alarm updated from OK to ALARM
(section took 22.0 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-iam-change: 1 match(es) since 2026-12-25T10:50:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 12 match(es) since 2026-12-25T10:50:00Z
secevents: 13 event(s) read from /aws/events/aa-sec-dev-security-events; newest 13 of those read below
secevent 2026-12-26T10:58:47Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T10:13:17Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T09:28:10Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T08:40:13Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T07:55:11Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T07:09:32Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T06:46:07Z AWS API Call via CloudTrail | iam CreatePolicyVersion | resource aa-cis-dev-ecs-task-data-access | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2026-12-26T06:23:04Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T05:35:18Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T04:50:17Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T04:50:17Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-26T04:50:17Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T11:38:28Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-25T10:50:00Z total=0 failed=0
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 8.17 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 230.01 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 86.66 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 6.64 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 55.04 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 17.84 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 12.73 / limit 25.00, no forecast
```
