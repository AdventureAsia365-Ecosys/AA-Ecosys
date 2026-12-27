# State snapshot — 21/12/2026 19:40 (giờ máy), 2026-12-21 12:40 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 21/12 19:40 (aa365-sso): 1 RED, 2 DRIFT, 2 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-51d1f4a36c74)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 559, tp-037, bk-105, crm-109
OK      jobs       3 job tables idle, no open wave
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 370, acc2 5, acc3 5, anthropic-direct 21, openai-direct 1, typesafe 42; 24h errors 5; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 4 changed/untracked file(s): docs/backlog/README.md, docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
WARN    calendar   6 DUE_SOON (OC-011, OC-040, OC-041, OC-111, OC-112, OC-113)
OK      plan       WIP 6 of cap 8 (2 In Progress, 4 In Review); plan.json: 0 errors, 0 red, 12 warnings
OK      lanes      2 lane worktree(s), every commit pushed
DRIFT   host       memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this li
SKIP    process    not run (pass --measure S<nnn>)
OK      alerts     cloudwatch: no alarm in ALARM, none fired since 20/12 13:27Z
OK      alerts     guardduty: no finding updated since 20/12 13:27Z that is not archived
RED     alerts     eventbridge: 3 rule(s) matched since 20/12 13:27Z: aa-identity-dev-workforce-enable-user x1, aa-sec-dev-iam-change x1, aa-sec-dev-sso-admin-signin-aa-admin x19; events: AssumeRoleWithSAML x19, AdminEna
WARN    alerts     alert-mail: 1 ops alert e-mail(s): spend_budget x1 since 20/12 13:27Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 7/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 20/12 13:27Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.0 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-51d1f4a36c74)

```
aa-cis-dev-api: aa-cis-dev-api:1441 (latest 1441), image dev-51d1f4a36c74ac6a1edbf55900d3d2c04da44e4b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1010 (latest 1010), image dev-51d1f4a36c74ac6a1edbf55900d3d2c04da44e4b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:223 (latest 223), image dev-a614eb019adc511ae9caa7412a75ebb8569027cf, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:263 (latest 263), image dc18073c86ab080f57f8e363ebdc013a176fef5d, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:179 (latest 179), image de4560c66a1995444c95cc81d7dc577125aa3a19, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:287 (latest 287), image af6caef4ae1324df468423b11bcc4fcf15ebb8af, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:304 (latest 304), image 732a1bed60d79491e41aa451f3dda6bca91c43b0, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:73 (latest 73), image 27769fc6e987b05f0e178247490ce763a27c703a, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.6 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 51d1f4a36c74, schema_version 559
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha dc18073c86ab
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-105
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha af6caef4ae13
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-109
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 732a1bed60d7
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 27769fc6e987
(section took 6.5 s)
```

## migrations — OK

- **OK** applied = latest on main: 559, tp-037, bk-105, crm-109

```
cis: applied 559 (health), latest file on main 559
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-105 (health), latest file on main bk-105
crm: applied crm-109 (health), latest file on main crm-109
(section took 12.3 s)
```

## jobs — OK

- **OK** 3 job tables idle, no open wave

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 0, running 0
(section took 30.1 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 370, acc2 5, acc3 5, anthropic-direct 21, openai-direct 1, typesafe 42; 24h errors 5; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 21/12 05:00Z cap    90 USD  MTD 2.3431 USD  24h 370 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 21/12 05:00Z cap    20 USD  MTD 0.0294 USD  24h 5 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 21/12 05:00Z cap    95 USD  MTD 0.0079 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 21/12 05:00Z cap   150 USD  MTD 19.4393 USD  24h 21 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 21/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 21/12 05:00Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 21/12 05:00Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 21/12 06:22Z cap     - USD  MTD 1.0634 USD  24h 42 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 27.3810 USD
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
(section took 22.3 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)

```
AA-Ecosys master 09003ad 2026-12-21T12:31 "docs: regenerate db-schema-reference.md and ERD (live dump) (#1392)"; open PRs 0 + 1 bot; last CI Delivery metrics success
  bot PRs: #1315
AA-CIS-App main 51d1f4a 2026-12-21T12:04 "feat: CIS weekly stratified place card sample with sampled verdicts, o"; open PRs 0 + 4 bot; last CI Migration sync wake-up success
  bot PRs: #1955, #1952, #1915, #1904
AA-Booking main dc18073 2026-12-21T11:03 "fix: E2E pricing maker may remove a synthetic tour's night hotel and a"; open PRs 0 + 4 bot; last CI Deploy Dev success
  bot PRs: #516, #515, #514, #508
AA-Partner main 732a1be 2026-12-21T12:11 "feat: the CRM trip Overview places its side cards in three column stac"; open PRs 0 + 2 bot; last CI E2E Dev success
  bot PRs: #590, #588
AA-TripPlanner-Web main c9cf694 2026-12-21T02:03 "chore(main): release 0.25.0 (#371)"; open PRs 0 + 1 bot; last CI Dependabot Updates success
  bot PRs: #380
AA-CIS-Infra main 76213eb 2026-12-21T12:16 "chore: copy cis migration 559_aa1402_place_card_sample_settings (#1251"; open PRs 0 + 1 bot; last CI DB Schema Dump (shared RDS) success
  bot PRs: #1249
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.7 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 4 changed/untracked file(s): docs/backlog/README.md, docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json ...

```
scheduled runs: 49, red 0
[dirty] main checkout root (AA-Ecosys): 4 changed/untracked file(s): docs/backlog/README.md, docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json ...
(section took 75.2 s)
```

## calendar — WARN

- **WARN** 6 DUE_SOON (OC-011, OC-040, OC-041, OC-111, OC-112, OC-113)

```
ops calendar 2026-12-21: 0 overdue, 6 due soon, 5 open, 87 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 13 within 14 days, of 21 dated rows]
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-111  2026-12-31  agent          Cost review: write the no-sponsorship scenario (AI and AWS costs once the credits end)
DUE_SOON   OC-112  2026-12-31  agent          Cost review: showback of the shared costs to each app
DUE_SOON   OC-113  2026-12-31  agent          Cost review: tag the remaining untagged resources and secrets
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

- **OK** WIP 6 of cap 8 (2 In Progress, 4 In Review); plan.json: 0 errors, 0 red, 12 warnings

```
INFO  WIP 6 of cap 8 (2 In Progress, 4 In Review): AA-1158, AA-1402, AA-1460, AA-1461, AA-1463, AA-1464
INFO  waiting for a date, not counted (1): AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
WARN  M-PILOT: criterion 5 is open but names only closed issues (AA-1434): tick it or say what is left
WARN  M-PILOT: criterion 8 is open but names only closed issues (AA-1436): tick it or say what is left
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S314 D3: tạm dừng chờ GAPV/Quick
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
WARN  AA-1460: next names a number with a unit and no 'setting': S319: probe live, ngưỡng ≤ 50% thời gian W52 mỗi truy vấn đã sửa → Done
WARN  AA-1468: next names a number with a unit and no 'setting': S321 lane nặng: cổng chất lượng rẻ; PR tự thân 0 USD; wave mẫu live 3 tour SYNTHETIC trần 1 USD (anh duyệt 21/12)
plan.json: 0 errors, 0 red, 12 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** 2 lane worktree(s), every commit pushed

```
s318-l11-place-card-sample-cis-mig [feat/aa-1402-place-card-sample-migration] unpushed commits 0, changed files 0, last commit 2 hours ago
s318-l5-finops-tags-infra [chore/aa-1463-finops-tags] unpushed commits 0, changed files 0, last commit 6 hours ago
(section took 0.1 s)
```

## host — DRIFT

- **DRIFT** memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
- **OK** /mnt/d 131 GB free; gh version 2.103.3

```
OVER /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
(section took 10.7 s)
caches: ~/.cache/uv 4.4 GB, ~/.npm 2.1 GB; lane worktrees under .tmp-session/wt: 2
gh version 2.103.3
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## alerts — RED

- **OK** cloudwatch: no alarm in ALARM, none fired since 20/12 13:27Z
- **OK** guardduty: no finding updated since 20/12 13:27Z that is not archived
- **RED** eventbridge: 3 rule(s) matched since 20/12 13:27Z: aa-identity-dev-workforce-enable-user x1, aa-sec-dev-iam-change x1, aa-sec-dev-sso-admin-signin-aa-admin x19; events: AssumeRoleWithSAML x19, AdminEnableUser x1, CreatePolicyVersion x1
- **WARN** alert-mail: 1 ops alert e-mail(s): spend_budget x1 since 20/12 13:27Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 7/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 20/12 13:27Z; fix or explain each, record.py evidence

```
window: 2026-12-20T13:27:00Z (S317 close) until 2026-12-21T12:40:50Z
(section took 22.8 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-identity-dev-workforce-enable-user: 1 match(es) since 2026-12-20T13:27:00Z
eventbridge aa-sec-dev-iam-change: 1 match(es) since 2026-12-20T13:27:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 19 match(es) since 2026-12-20T13:27:00Z
secevents: 21 event(s) read from /aws/events/aa-sec-dev-security-events; newest 20 of those read below
secevent 2026-12-21T12:11:43Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T11:25:42Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T10:39:46Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T09:53:38Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T09:08:00Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T08:21:21Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T07:36:12Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T07:16:02Z AWS API Call via CloudTrail | iam CreatePolicyVersion | resource aa-cis-dev-ecs-task-policy | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2026-12-21T06:51:02Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T06:51:02Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T06:51:02Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T06:51:02Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T06:51:02Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T03:03:28Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T01:56:43Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T01:45:34Z AWS API Call via CloudTrail | cognito-idp AdminEnableUser | resource us-west-1_bCcFvbSOS | by aa-cis-dev-ecs-task-role
secevent 2026-12-21T01:36:52Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T01:36:38Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T01:10:53Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-21T01:10:53Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-20T13:27:00Z total=1 failed=0 templates=[spend_budget:succeeded=1]
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 6.51 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 184.65 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 68.90 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 5.27 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 43.26 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 10.14 / limit 25.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 14.15 / limit 35.00, no forecast
```

## Read by hand at close (orchestrator, 21/12 19:45 +07)

- **Sentry (dev):** `is:unresolved environment:dev`, last 24 h: 0 issues.
- **EventBridge RED, explained:** all matches are this session's own work. Nothing unknown.
  - `aa-sec-dev-sso-admin-signin-aa-admin` ×19 (AssumeRoleWithSAML): the tech lead's and the agent's SSO role sessions for `aa365-sso`.
  - `aa-sec-dev-iam-change` ×1: the AA-1463 targeted Terraform apply of the ECS task policy (Infra #1248, approved 21/12). The CI re-plan shows "No changes".
  - `aa-identity-dev-workforce-enable-user` ×1: the content-lead E2E identity ensure (AdminEnableUser) during the S318 checks.
- **alert-mail spend_budget ×1:** the acc2-usw2 bell from before CIS #1954. AA-1464 switched that alert off for a disabled connection, and S319 checks that no new one arrives.
- **guards DRIFT:** the dirty root checkout is the S318 close-PR material (plan.json, tracker, backlog README, this audit folder). It goes in the close PR.
- **memory index:** merged `sso-no-expiry-reminders` into `aws-account-map`. The index is at 60 of 60.
- **tour-sync:** check PASS 16/16 at 12:25Z, 0 changes owed.
- **Lane worktrees left:** 2, every commit pushed. They are the merged-branch worktrees of l11 (migration branch folded into the code PR) and l13. They are removed at the clean-repos step.
