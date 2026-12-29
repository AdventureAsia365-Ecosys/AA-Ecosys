# State snapshot — 29/12/2026 20:35 (giờ máy), 2026-12-29 13:35 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 29/12 20:35 (aa365-sso): 3 DRIFT, 3 WARN, 8 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-1b37fd8e6370)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 583, tp-037, bk-113, crm-116
OK      jobs       3 job tables idle, no open wave
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 7, acc2 5, acc3 5, anthropic-direct 11, openai-direct 1, typesafe 7; 24h errors 5; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)
DRIFT   guards     1 red scheduled run(s), 1 RED start line(s): AA-Ecosys Catalogue failure; [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
WARN    calendar   6 DUE_SOON (OC-040, OC-041, OC-115, OC-003, OC-123, OC-012)
DRIFT   plan       WIP 11 of cap 8 (10 In Progress, 1 In Review); plan.json: 0 errors, 1 red, 8 warnings
DRIFT   lanes      1 of 8 lane worktree(s) with commits on no remote: s327-close-root (6, 40 minutes ago)
OK      host       /mnt/d 151 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 2 alarm(s) fired since 28/12 13:53Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x2, aa-crm-dev-api-p95-latency x1
OK      alerts     guardduty: no finding updated since 28/12 13:53Z that is not archived
WARN    alerts     eventbridge: 1 rule(s) matched since 28/12 13:53Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x17; events: AssumeRoleWithSAML x17
OK      alerts     alert-mail: no ops alert e-mail since 28/12 13:53Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 9/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 28/12 13:53Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.0 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-1b37fd8e6370)

```
aa-cis-dev-api: aa-cis-dev-api:1493 (latest 1493), image dev-1b37fd8e637099a44606067c3754fc18aed5656a, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1061 (latest 1061), image dev-1b37fd8e637099a44606067c3754fc18aed5656a, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:276 (latest 276), image dev-1b37fd8e637099a44606067c3754fc18aed5656a, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:295 (latest 295), image 933ae5db4c44818576b6362aa219ce3c44dba868, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:209 (latest 209), image 9af92b74ff48577c3f92b3a298e97523607e1a88, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:309 (latest 309), image 2f8f3cc333a22167c963cefe667f53d0afff3afe, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:345 (latest 345), image 1cc84adf7ccd6e2c4385e54d491d6cd25b9f868a, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:82 (latest 82), image ce8e76cb<account>cc1f5a69da30a1836746, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 5.9 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 1b37fd8e6370, schema_version 583
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 933ae5db4c44
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-113
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 2f8f3cc333a2
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-116
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha 1cc84adf7ccd
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha ce8e76cb2379
(section took 6.8 s)
```

## migrations — OK

- **OK** applied = latest on main: 583, tp-037, bk-113, crm-116

```
cis: applied 583 (health), latest file on main 583
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-113 (health), latest file on main bk-113
crm: applied crm-116 (health), latest file on main crm-116
(section took 10.8 s)
```

## jobs — OK

- **OK** 3 job tables idle, no open wave

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 0, running 0
(section took 71.0 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 7, acc2 5, acc3 5, anthropic-direct 11, openai-direct 1, typesafe 7; 24h errors 5; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 29/12 05:05Z cap    90 USD  MTD 2.7082 USD  24h 7 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 29/12 05:05Z cap    20 USD  MTD 0.0376 USD  24h 5 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 29/12 05:05Z cap    95 USD  MTD 0.0109 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 29/12 05:05Z cap   150 USD  MTD 20.3470 USD  24h 11 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 29/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 29/12 05:05Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 29/12 05:05Z cap    10 USD  MTD 4.4980 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 29/12 06:22Z cap     - USD  MTD 1.0848 USD  24h 7 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 28.6866 USD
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
(section took 22.9 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (5 repo(s) with bot PRs)

```
AA-Ecosys master 36691bb 2026-12-29T13:26 "docs: regenerate db-schema-reference.md and ERD (live dump) (#1524)"; open PRs 0 + 1 bot; last CI Delivery metrics success
  bot PRs: #1525
AA-CIS-App main 1b37fd8 2026-12-29T12:58 "fix: an import loses no tour silently (#2047)"; open PRs 0 + 2 bot; last CI UX measurement success
  bot PRs: #2046, #2019
AA-Booking main 9af92b7 2026-12-29T11:51 "chore: sync UI kit core to AA-CIS-App 6a1b61a (#576)"; open PRs 0 + 1 bot; last CI Secret Scan (full history) success
  bot PRs: #553
AA-Partner main 1cc84ad 2026-12-29T11:51 "chore: sync UI kit core to AA-CIS-App 6a1b61a (#652)"; open PRs 0 + 1 bot; last CI Visual report success
  bot PRs: #629
AA-TripPlanner-Web main ce8e76c 2026-12-29T01:38 "feat: the agency planner's start page shows the agency's logo and intr"; open PRs 0 + 1 bot; last CI Cache cleanup success
  bot PRs: #396
AA-CIS-Infra main 113da27 2026-12-29T13:10 "chore: copy cis migration 583_aa1488_near_duplicate_settings (#1314)"; open PRs 0 + 0 bot; last CI DB Freshness Probe (shared RDS) success
AA-Website main a333aab 2026-12-26T06:05 "feat: the commercial site promises a reply within 2 working days (#9)"; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.1 s)
```

## guards — DRIFT

- **DRIFT** 1 red scheduled run(s), 1 RED start line(s): AA-Ecosys Catalogue failure; [dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json

```
scheduled runs: 51, red 1
AA-Ecosys Catalogue failure
[dirty] main checkout root (AA-Ecosys): 1 changed/untracked file(s): docs/backlog/tracker/plan.json
(section took 75.1 s)
```

## calendar — WARN

- **WARN** 6 DUE_SOON (OC-040, OC-041, OC-115, OC-003, OC-123, OC-012)

```
ops calendar 2026-12-29: 0 overdue, 6 due soon, 4 open, 89 lines
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-115  2026-12-31  tech lead      Tenant API usage retention: the live run is expected to be held (rows over the safety floor)
DUE_SOON   OC-003  2027-01-01  agent          Monthly capacity and cost review (C8)
DUE_SOON   OC-123  2027-01-01  agent          Monthly Dead Table Registry review with C8: re-check each row's state against the schema dump
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-125  2026-12-31  agent          Read the first scheduled retention run of the guest trips, travellers and booking text windows
OK         OC-001  2027-01-02  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
SCHEDULED  OC-002  2027-01-04  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2027-01-04  agent          Weekly platform report for the business owner
SCHEDULED  OC-110  2027-01-05  agent          Monthly AI red-team run of each app through the gateway (cap 1 USD a run)
(section took 0.9 s)
```

## plan — DRIFT

- **DRIFT** WIP 11 of cap 8 (10 In Progress, 1 In Review); plan.json: 0 errors, 1 red, 8 warnings

```
INFO  waiting for a date, not counted (3): AA-1182 (parked), AA-1213 (01/2027), AA-1386 (01/2027)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
RED   WIP 11 of cap 8 (10 In Progress, 1 In Review): AA-1110, AA-1054, AA-704, AA-1243, AA-1300, AA-1336, AA-1340, AA-1390, AA-1470, AA-1487, AA-1488 — converge before moving a new issue to In Progress
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S326: mở lại, làm trợ lý riêng, không dùng AWS Quick; lát 1 và 2 xong, đang tắt
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
plan.json: 0 errors, 1 red, 8 warnings
(section took 0.1 s)
```

## lanes — DRIFT

- **DRIFT** 1 of 8 lane worktree(s) with commits on no remote: s327-close-root (6, 40 minutes ago)

```
s327-close-root [docs/s327-close] unpushed commits 6, changed files 0, last commit 40 minutes ago
s327-l30-aa1390-pr1-relay-booking-root [docs/aa-1390-today-peers-catalogue] unpushed commits 0, changed files 0, last commit 4 hours ago
s327-l33-root-docs-pricing-catalogue-root [docs/aa-1340-today-pricing-docs-catalogue] unpushed commits 0, changed files 0, last commit 5 hours ago
s327-l34-aa1243-pr3-tour-lists-root [chore/aa-1243-tour-options-catalogue] unpushed commits 0, changed files 0, last commit 3 hours ago
s327-l36-aa1488-import-nothing-lost-root [chore/aa-1488-near-duplicate-settings-catalogue] unpushed commits 0, changed files 0, last commit 65 minutes ago
s327-l30-aa1390-pr1-relay-booking-booking [feat/aa-1390-today-peers-relay] unpushed commits 0, changed files 0, last commit 5 hours ago
s327-l32-aa1340-pr3-fast-counts-partner [feat/aa1340-fast-counts-code] unpushed commits 0, changed files 0, last commit 4 hours ago
s327-l32-aa1340-pr3-fast-counts-partner-mig [feat/aa1340-staff-today-counts-fn] unpushed commits 0, changed files 0, last commit 5 hours ago
(section took 0.4 s)
```

## host — OK

- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 13.8 GB, ~/.npm 3.4 GB; lane worktrees under .tmp-session/wt: 8
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 23.7 s)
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
(section took 37.4 s)
```

## alerts — WARN

- **WARN** cloudwatch: 2 alarm(s) fired since 28/12 13:53Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x2, aa-crm-dev-api-p95-latency x1
- **OK** guardduty: no finding updated since 28/12 13:53Z that is not archived
- **WARN** eventbridge: 1 rule(s) matched since 28/12 13:53Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x17; events: AssumeRoleWithSAML x17
- **OK** alert-mail: no ops alert e-mail since 28/12 13:53Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 9/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 28/12 13:53Z; fix or explain each, record.py evidence

```
window: 2026-12-28T13:53:00Z (S326 close) until 2026-12-29T13:35:34Z
cloudwatch 2026-12-29T14:54:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-29T14:49:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-29T10:45:59.094000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from ALARM to OK
cloudwatch 2026-12-29T10:44:59.095000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from OK to ALARM
cloudwatch 2026-12-29T09:13:39.372000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-29T09:04:39.372000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
(section took 21.9 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 17 match(es) since 2026-12-28T13:53:00Z
secevents: 17 event(s) read from /aws/events/aa-sec-dev-security-events; newest 17 of those read below
secevent 2026-12-29T13:30:22Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T12:27:37Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T11:08:49Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T10:22:57Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T09:37:55Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T08:42:56Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T07:14:14Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T06:25:28Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T05:39:36Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T04:52:20Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T04:05:06Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T03:15:14Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T02:29:52Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T01:44:06Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T00:58:12Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-29T00:13:06Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-28T23:26:36Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-28T13:53:00Z total=0 failed=0
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 9.19 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 260.00 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 98.55 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 7.47 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 62.80 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 20.21 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 14.32 / limit 25.00, no forecast
```
