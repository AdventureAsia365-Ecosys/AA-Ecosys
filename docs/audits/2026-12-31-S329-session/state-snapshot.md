# State snapshot — 31/12/2026 16:00 (giờ máy), 2026-12-31 09:00 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 31/12 16:00 (aa365-sso): 3 DRIFT, 4 WARN, 7 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-01891c12b368)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 589, tp-037, bk-115, crm-119
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 6, running 1 ([crm_booking_sync:queued=1, crm_calendar_push:queued=1, crm_campaign_tick:queued=1, crm_heartbeat:queued=1, crm_member
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 638, acc2 161, acc3 5, anthropic-direct 482, openai-direct 1, typesafe 23240; 24h errors 7; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)
DRIFT   guards     0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
WARN    calendar   6 DUE_SOON (OC-040, OC-041, OC-003, OC-123, OC-001, OC-012)
OK      plan       WIP 5 of cap 8 (4 In Progress, 1 In Review); plan.json: 0 errors, 0 red, 21 warnings
DRIFT   lanes      1 of 1 lane worktree(s) with commits on no remote: s329-root-docs (2, 40 minutes ago)
DRIFT   host       memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this li
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 1070 live tours: Philippines 4/66, Sri Lanka 3/237, Japan 2/79, India 1/182, Laos 1/142, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
OK      alerts     cloudwatch: no alarm in ALARM, none fired since 30/12 15:08Z
OK      alerts     guardduty: no finding updated since 30/12 15:08Z that is not archived
WARN    alerts     eventbridge: 2 rule(s) matched since 30/12 15:08Z (routine only): aa-sec-dev-aws-health x1, aa-sec-dev-sso-admin-signin-aa-admin x15; events: AssumeRoleWithSAML x15, AWS_ECS_TASK_PATCHING_RETIREMENT x1
WARN    alerts     alert-mail: 1 ops alert e-mail(s): dfs_balance_low x1 since 30/12 15:08Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-total 275/300
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 30/12 15:08Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.2 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-01891c12b368)

```
aa-cis-dev-api: aa-cis-dev-api:1505 (latest 1505), image dev-01891c12b36816b8a0fa5c55fad31b7909a3c271, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1073 (latest 1073), image dev-01891c12b36816b8a0fa5c55fad31b7909a3c271, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:289 (latest 289), image dev-cdb27cb7882e6dadec8ca7053fc955ca124f6aa9, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:298 (latest 298), image 48a13292ccd9333548ec5999c3ac23e0716a6145, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:217 (latest 217), image e1b27bc067a268ff23c7d9e00c1975228886d599, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:317 (latest 317), image adccab0a19a0a16d2ef7f80fe179c16fb3833712, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:356 (latest 356), image adccab0a19a0a16d2ef7f80fe179c16fb3833712, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:84 (latest 84), image 4528308c7b90a3e5adaacb1598f79baee683b2d3, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 6.9 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 01891c12b368, schema_version 589
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 48a13292ccd9
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-115
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha adccab0a19a0
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-119
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha adccab0a19a0
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 4528308c7b90
(section took 8.0 s)
```

## migrations — OK

- **OK** applied = latest on main: 589, tp-037, bk-115, crm-119

```
cis: applied 589 (health), latest file on main 589
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-115 (health), latest file on main bk-115
crm: applied crm-119 (health), latest file on main crm-119
(section took 12.2 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 6, running 1 ([crm_booking_sync:queued=1, crm_calendar_push:queued=1, crm_campaign_tick:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1, crm_tenant_erase:queued=1, crm_tp_price_publish:running=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 6, running 1 ([crm_booking_sync:queued=1, crm_calendar_push:queued=1, crm_campaign_tick:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1, crm_tenant_erase:queued=1, crm_tp_price_publish:running=1])
(section took 67.2 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 638, acc2 161, acc3 5, anthropic-direct 482, openai-direct 1, typesafe 23240; 24h errors 7; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 31/12 05:01Z cap    90 USD  MTD 3.1372 USD  24h 638 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 31/12 05:01Z cap    20 USD  MTD 0.0430 USD  24h 161 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 31/12 05:01Z cap    95 USD  MTD 0.0116 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 31/12 05:01Z cap   150 USD  MTD 27.3108 USD  24h 482 ok / 4 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 31/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 31/12 05:01Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 31/12 05:01Z cap    10 USD  MTD 4.4980 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 31/12 06:22Z cap     - USD  MTD 1.7043 USD  24h 23240 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 36.7050 USD
== top stages by 24h errors (expected and circuit-open refusals left out)
  a3_place_days              anthropic-direct -                  1
  a3_place_locate            anthropic-direct truncated          1
  adhoc_conn_test            acc1             truncated          1
  adhoc_conn_test            acc1             -                  1
  adhoc_conn_test            acc2             -                  1
  adhoc_conn_test            anthropic-direct truncated          1
== 24h expected refusals (no access yet; the route moves on, not errors)
== 24h circuit-open refusals (nothing sent; class = what opened the circuit; not errors)
== vendor cost reports (read-only admin keys; credit on the vendor's own figures)
  anthropic-direct   not connected (no read-only admin key named)
  openai-direct      not connected (no read-only admin key named)
(section took 25.5 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (4 repo(s) with bot PRs)

```
AA-Ecosys master c56926a 2026-12-31T07:09 "docs: regenerate db-schema-reference.md and ERD (live dump) (#1555)"; open PRs 0 + 0 bot; last CI Delivery metrics success
AA-CIS-App main 07669bc 2026-12-31T08:08 "docs: the Booking staff admin uses the kit command palette (#2074)"; open PRs 0 + 3 bot; last CI UX measurement success
  bot PRs: #2062, #2046, #2019
AA-Booking main e1b27bc 2026-12-31T07:37 "feat: the staff admin uses the kit command palette and shortcut regist"; open PRs 0 + 2 bot; last CI Deploy Admin Dev success
  bot PRs: #582, #553
AA-Partner main adccab0 2026-12-31T08:17 "feat: the inbox lists every conversation and answers beside the list ("; open PRs 0 + 1 bot; last CI Visual report skipped
  bot PRs: #629
AA-TripPlanner-Web main 4528308 2026-12-31T00:15 "fix: move js-yaml to 4.3.3 for a published advisory (#403)"; open PRs 0 + 2 bot; last CI Secret Scan (full history) success
  bot PRs: #404, #396
AA-CIS-Infra main 87cd2c5 2026-12-31T06:51 "chore: copy cis migration 589_aa1488_preview_keep_setting (#1326)"; open PRs 0 + 0 bot; last CI Migration Apply (expand auto-apply) success
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.5 s)
```

## guards — DRIFT

- **DRIFT** 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json

```
scheduled runs: 51, red 0
[dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
(section took 83.1 s)
```

## calendar — WARN

- **WARN** 6 DUE_SOON (OC-040, OC-041, OC-003, OC-123, OC-001, OC-012)

```
ops calendar 2026-12-31: 0 overdue, 6 due soon, 4 open, 89 lines
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-003  2027-01-01  agent          Monthly capacity and cost review (C8)
DUE_SOON   OC-123  2027-01-01  agent          Monthly Dead Table Registry review with C8: re-check each row's state against the schema dump
DUE_SOON   OC-001  2027-01-02  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
SCHEDULED  OC-002  2027-01-04  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2027-01-04  agent          Weekly platform report for the business owner
SCHEDULED  OC-110  2027-01-05  agent          Monthly AI red-team run of each app through the gateway (cap 1 USD a run)
(section took 0.8 s)
```

## plan — OK

- **OK** WIP 5 of cap 8 (4 In Progress, 1 In Review); plan.json: 0 errors, 0 red, 21 warnings

```
INFO  WIP 5 of cap 8 (4 In Progress, 1 In Review): AA-1110, AA-704, AA-1470, AA-1487, AA-1488
INFO  waiting for a date, not counted (2): AA-1182 (parked), AA-1213 (01/2027)
INFO  M-PILOT: forecast 2027-01-31 is 57 days after the baseline 2026-12-05
WARN  AA-1110: session 'S329' not in SES_ORDER (index.html)
WARN  AA-704: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1293: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1294: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1297: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1298: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1333: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1336: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1390: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1470: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1487: session 'S330' not in SES_ORDER (index.html)
WARN  AA-1488: session 'S329' not in SES_ORDER (index.html)
WARN  AA-1494: session 'S329' not in SES_ORDER (index.html)
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S326: mở lại, làm trợ lý riêng, không dùng AWS Quick; lát 1 và 2 xong, đang tắt
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
plan.json: 0 errors, 0 red, 21 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 1 of 1 lane worktree(s) with commits on no remote: s329-root-docs (2, 40 minutes ago)

```
s329-root-docs [docs/s329-close] unpushed commits 2, changed files 1, last commit 40 minutes ago
(section took 0.1 s)
```

## host — DRIFT

- **DRIFT** memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
OVER /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this lint never edits the file
(section took 28.3 s)
caches: ~/.cache/uv 14.4 GB, ~/.npm 3.5 GB; lane worktrees under .tmp-session/wt: 1
gh version 2.103.3
```

## process — SKIP

- **SKIP** not run (pass --measure S<nnn>)

```
(section took 0.0 s)
```

## sellable — OK

- **OK** sellable_today 13 of 1070 live tours: Philippines 4/66, Sri Lanka 3/237, Japan 2/79, India 1/182, Laos 1/142, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries

```
SELLABLE {"live_tours": 1070, "sellable_today": 13, "plans": 1130, "missing": {"components": 1055, "hotel_nights": 800, "price": 1055, "supplier": 0, "operating_dmc": 0, "sell_switch": 1056}, "operating_dmc_not_set": 286, "countries": [["Bhutan", 32, 0], ["China", 108, 0], ["India", 182, 1], ["Japan", 79, 2], ["Laos", 142, 1], ["Mongolia", 17, 0], ["Nepal", 82, 0], ["Pakistan", 18, 0], ["Philippines", 66, 4], ["South Korea", 30, 0], ["Sri Lanka", 237, 3], ["Taiwan", 39, 1], ["Thailand", 37, 1], ["Vietnam", 1, 0]], "degraded": []}
  Bhutan: 0 of 32
  China: 0 of 108
  India: 1 of 182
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
(section took 41.7 s)
```

## alerts — WARN

- **OK** cloudwatch: no alarm in ALARM, none fired since 30/12 15:08Z
- **OK** guardduty: no finding updated since 30/12 15:08Z that is not archived
- **WARN** eventbridge: 2 rule(s) matched since 30/12 15:08Z (routine only): aa-sec-dev-aws-health x1, aa-sec-dev-sso-admin-signin-aa-admin x15; events: AssumeRoleWithSAML x15, AWS_ECS_TASK_PATCHING_RETIREMENT x1
- **WARN** alert-mail: 1 ops alert e-mail(s): dfs_balance_low x1 since 30/12 15:08Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-total 275/300
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 30/12 15:08Z; fix or explain each, record.py evidence

```
window: 2026-12-30T15:08:00Z (S328 close) until 2026-12-31T09:00:23Z
(section took 23.5 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-aws-health: 1 match(es) since 2026-12-30T15:08:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 15 match(es) since 2026-12-30T15:08:00Z
secevents: 16 event(s) read from /aws/events/aa-sec-dev-security-events; newest 16 of those read below
secevent 2026-12-31T08:46:26Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T08:01:14Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T07:14:23Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T06:28:15Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T05:41:31Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T04:53:37Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T04:06:49Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T03:21:44Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T02:29:05Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T01:43:52Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T00:53:09Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-31T00:08:03Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T23:21:54Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T23:21:54Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-30T22:12:44Z AWS Health Event | ECS AWS_ECS_TASK_PATCHING_RETIREMENT | resource aa-cis-dev-cluster|aa-cis-dev-api
secevent 2026-12-30T15:43:36Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-30T15:08:00Z total=1 failed=0 templates=[dfs_balance_low:succeeded=1]
budget aa-cis-dev-monthly-total (MONTHLY): actual 274.90 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 104.34 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 9.71 / limit 12.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 7.97 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 66.75 / limit 88.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 21.43 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 15.17 / limit 25.00, no forecast
```
