# State snapshot — 23/12/2026 17:47 (giờ máy), 2026-12-23 10:47 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 23/12 17:47 (aa365-sso): 1 RED, 1 DRIFT, 3 WARN, 9 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-0e5b0bc48392)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 562, tp-037, bk-107, crm-109
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 6, running 1 ([crm_booking_sync:queued=1, crm_booking_sync:running=1, crm_entitlement_pull:queued=1, crm_heartbeat:queued=1, crm_mem
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 12, acc2 10, acc3 5, anthropic-direct 23, openai-direct 1, typesafe 200; 24h errors 5; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)
DRIFT   guards     1 red scheduled run(s), 1 RED start line(s): AA-CIS-App Nightly integration (random order) failure; [dirty] main checkout root (AA-Ecosys): 5 changed/untracked file(s): docs/backlog/tracker/plan.json, 
WARN    calendar   3 DUE_SOON (OC-011, OC-040, OC-041)
OK      plan       WIP 3 of cap 8 (0 In Progress, 3 In Review); plan.json: 0 errors, 0 red, 9 warnings
OK      lanes      10 lane worktree(s), every commit pushed
OK      host       /mnt/d 151 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 1 alarm(s) fired since 22/12 09:07Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x1
OK      alerts     guardduty: no finding updated since 22/12 09:07Z that is not archived
RED     alerts     eventbridge: 3 rule(s) matched since 22/12 09:07Z: aa-identity-dev-workforce-admin-membership x1, aa-sec-dev-aws-health x2, aa-sec-dev-sso-admin-signin-aa-admin x15; events: AssumeRoleWithSAML x15, AWS
WARN    alerts     alert-mail: 1 ops alert e-mail(s): provider_circuit_open x1 since 22/12 09:07Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 7/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 22/12 09:07Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 1.9 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-0e5b0bc48392)

```
aa-cis-dev-api: aa-cis-dev-api:1446 (latest 1446), image dev-0e5b0bc483925f9bb66f8cd55c63f74f0e525a4b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1015 (latest 1015), image dev-0e5b0bc483925f9bb66f8cd55c63f74f0e525a4b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:227 (latest 227), image dev-420cb5b052d9e10fbde82c30ca2e5cfc188bf5e8, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:270 (latest 270), image 50631b8d23055a2b229e1c687c42d16d34fec4a3, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:180 (latest 180), image 39fdde0b9b295cc9c642e9bcdb91d8a3207cf30e, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:291 (latest 291), image 6edb66ee36017ff39923983aca9fee753ee85d24, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:309 (latest 309), image af3867253704f9d5a6fa21ac6b4e3f363a1f952a, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:74 (latest 74), image ca39a432d68978649ae0ba5de8107676f9b9d578, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 6.0 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 0e5b0bc48392, schema_version 562
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha 50631b8d2305
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-107
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 6edb66ee3601
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-109
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha af3867253704
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha ca39a432d689
(section took 6.8 s)
```

## migrations — OK

- **OK** applied = latest on main: 562, tp-037, bk-107, crm-109

```
cis: applied 562 (health), latest file on main 562
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-107 (health), latest file on main bk-107
crm: applied crm-109 (health), latest file on main crm-109
(section took 11.7 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 6, running 1 ([crm_booking_sync:queued=1, crm_booking_sync:running=1, crm_entitlement_pull:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1, crm_tenant_erase:queued=1, crm_tp_lead_pull:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 6, running 1 ([crm_booking_sync:queued=1, crm_booking_sync:running=1, crm_entitlement_pull:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1, crm_tenant_erase:queued=1, crm_tp_lead_pull:queued=1])
(section took 25.1 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 12, acc2 10, acc3 5, anthropic-direct 23, openai-direct 1, typesafe 200; 24h errors 5; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 23/12 05:03Z cap    90 USD  MTD 2.3594 USD  24h 12 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 23/12 05:03Z cap    20 USD  MTD 0.0313 USD  24h 10 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 23/12 05:03Z cap    95 USD  MTD 0.0087 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 23/12 05:03Z cap   150 USD  MTD 19.5715 USD  24h 23 ok / 2 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 23/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 23/12 05:03Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 23/12 05:03Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 23/12 06:22Z cap     - USD  MTD 1.0682 USD  24h 200 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 27.5370 USD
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
(section took 24.0 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)

```
AA-Ecosys master fffe25d 2026-12-23T10:46 "docs: onboarding runbook tested on Dev (S320): last_tested and the ste"; open PRs 0 + 2 bot; last CI Secret Scan (full history) success
  bot PRs: #1394, #1315
AA-CIS-App main 0e5b0bc 2026-12-23T10:05 "feat: the Dev-only E2E owner may also hold crm-platform-admin (A10h-2)"; open PRs 0 + 3 bot; last CI Test Durations success
  bot PRs: #1955, #1952, #1904
AA-Booking main 50631b8 2026-12-23T10:03 "feat: Booking accepts the Dev-only E2E owner with crm-platform-admin ("; open PRs 0 + 4 bot; last CI Deploy Dev success
  bot PRs: #516, #515, #514, #508
AA-Partner main 6edb66e 2026-12-23T10:06 "feat: CRM lets the Dev-only E2E owner with crm-platform-admin create a"; open PRs 0 + 3 bot; last CI E2E Dev success
  bot PRs: #595, #590, #588
AA-TripPlanner-Web main ca39a43 2026-12-22T05:40 "feat: planning chat switch per agency, off for a pilot until it is tur"; open PRs 0 + 2 bot; last CI Cache cleanup success
  bot PRs: #382, #380
AA-CIS-Infra main 28bdd9e 2026-12-23T09:12 "feat: the Dev-only E2E owner may also hold crm-platform-admin (trigger"; open PRs 0 + 1 bot; last CI Compliance AWS success
  bot PRs: #1249
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 4.9 s)
```

## guards — DRIFT

- **DRIFT** 1 red scheduled run(s), 1 RED start line(s): AA-CIS-App Nightly integration (random order) failure; [dirty] main checkout root (AA-Ecosys): 5 changed/untracked file(s): docs/backlog/tracker/plan.json, skill/aa-lessons/guards.md, skill/aa-lessons/lessons.md ...

```
scheduled runs: 49, red 1
AA-CIS-App Nightly integration (random order) failure
[dirty] main checkout root (AA-Ecosys): 5 changed/untracked file(s): docs/backlog/tracker/plan.json, skill/aa-lessons/guards.md, skill/aa-lessons/lessons.md ...
(section took 74.3 s)
```

## calendar — WARN

- **WARN** 3 DUE_SOON (OC-011, OC-040, OC-041)

```
ops calendar 2026-12-23: 0 overdue, 3 due soon, 5 open, 88 lines
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 14 within 14 days, of 22 dated rows]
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
(section took 0.8 s)
```

## plan — OK

- **OK** WIP 3 of cap 8 (0 In Progress, 3 In Review); plan.json: 0 errors, 0 red, 9 warnings

```
INFO  WIP 3 of cap 8 (0 In Progress, 3 In Review): AA-1158, AA-1186, AA-1461
INFO  waiting for a date, not counted (3): AA-1213 (01/2027), AA-1386 (01/2027), AA-1470 (waiting:date until 2026-12-25)
INFO  M-PILOT: forecast 2026-12-31 is 26 days after the baseline 2026-12-05
WARN  M5: criterion names a number with a unit and no 'setting': P0: tách module môi trường bằng moved block, workflow Deploy Prod, DB Migrate environment=prod (0 USD, plan không đổi gì trên Dev)
WARN  M-PILOT: criterion names a number with a unit and no 'setting': Chủ DN tự duyệt 1 lần (TK ••••9792 + 1 bản giá, cần TOTP GL-25) rồi thử khoá chi trả 24 giờ (AA-1158, AA-1189)
WARN  M-PRICE: criterion names a number with a unit and no 'setting': Price setup assistant trần 10 USD/tháng (AA-704; ai-A1); Ask AA phase 2 chỉ khi đủ ngưỡng ai-A3 — S314 D3: tạm dừng chờ GAPV/Quick
WARN  AA-1182: next names a number with a unit and no 'setting': Pilot · S297: RDS tự quản mật khẩu master 180 ngày live, runbook key ceremony (root #1060); còn: hạn mức chi phía vendor LLM (console) + ngày ceremony trước dữ liệu pilot thật · xếp at go-live: hạn mức vendor + key ceremony trước dữ liệu pilot thật
WARN  AA-1166: next names a number with a unit and no 'setting': Pilot · S296: chỗ ghi phê duyệt ISMS + gửi gói cho chủ DN ký (kèm chấp nhận rủi ro 8 tuần, sec-Q18; R-06 acc1 vì sec-Q7 bác), danh sách câu hỏi luật sư một lần (sec-Q15), dòng A9 key ceremony vào ISMS-09; tech lead tải AWS Artifact · xếp at go-live: chủ DN ký ISMS + chấp nhận rủi ro trước dữ liệu pilot thật
WARN  AA-1173: next names a number with a unit and no 'setting': S315 (S313 reorder #30): The tech lead creates the read-only aa-compliance-reader GitHub App (15 min) and writes the November posture review. Bundle both into a 30-min weekly manual-ste
WARN  AA-790: next names a number with a unit and no 'setting': M2a · S299: phần 0 USD (nhãn brand, kappa ≥ 0,6 trên ≥ 40 cặp mỗi writer); TL-11 gỡ khi AA-1169 qua lượt đọc tay (D5) · S304: trả về (TL-11 + đo rubric cần gọi trả phí)
WARN  AA-1213: next names a number with a unit and no 'setting': S313 (S313 reorder #10): Keep as the process epic. Re-parent AA-1418/1419/1420 here so its Done-when (close <=30 min, <=6 waiting items) is measured by the AA-1418 metrics. Close it whe
WARN  AA-1468: next names a number with a unit and no 'setting': Lane nặng thứ hai (kéo từ S321, chỗ trống vì AA-1329 xong sớm): cổng chất lượng rẻ, PR 0 USD; wave mẫu đóng luôn AA-1461.
plan.json: 0 errors, 0 red, 9 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** 10 lane worktree(s), every commit pushed

```
s320-l0-hold-keeps-the-sale-root [docs/aa-1466-contract-1-26] unpushed commits 0, changed files 0, last commit 10 hours ago
s320-l1-cheap-publish-gate-root [docs/aa-1468-catalogue] unpushed commits 0, changed files 0, last commit 11 hours ago
s320-l2-b2b-e2e-steps-11-14-root [feat/aa-1467-b2b-e2e-steps-11-14] unpushed commits 0, changed files 0, last commit 11 hours ago
s320-l3-sturdy-agency-tariff-root [docs/aa-1477-contract-1-27] unpushed commits 0, changed files 0, last commit 8 hours ago
s320-l4-place-cover-choice-root [docs/aa-1452-place-cover-catalogue] unpushed commits 0, changed files 0, last commit 6 hours ago
s320-runbook-root [docs/onboarding-runbook-s320] unpushed commits 0, changed files 0, last commit 7 minutes ago
s320-l4-place-cover-choice-cis [feat/aa-1452-place-cover-migration] unpushed commits 0, changed files 0, last commit 7 hours ago
s320-npm-audit-cis [chore/npm-audit-axios-es-toolkit] unpushed commits 0, changed files 0, last commit 9 hours ago
s320-l0-hold-keeps-the-sale-booking-mig [feat/aa-1466-quote-line-dmc-migration] unpushed commits 0, changed files 0, last commit 11 hours ago
s320-l0-hold-keeps-the-sale-partner [feat/aa-1466-price-option-withdrawn] unpushed commits 0, changed files 0, last commit 10 hours ago
(section took 1.1 s)
```

## host — OK

- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 5.3 GB, ~/.npm 2.4 GB; lane worktrees under .tmp-session/wt: 10
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 14.3 s)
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
(section took 31.8 s)
```

## alerts — RED

- **WARN** cloudwatch: 1 alarm(s) fired since 22/12 09:07Z and are back in OK: aa-cis-dev-rds-freeable-memory-low x1
- **OK** guardduty: no finding updated since 22/12 09:07Z that is not archived
- **RED** eventbridge: 3 rule(s) matched since 22/12 09:07Z: aa-identity-dev-workforce-admin-membership x1, aa-sec-dev-aws-health x2, aa-sec-dev-sso-admin-signin-aa-admin x15; events: AssumeRoleWithSAML x15, AWS_ECS_TASK_PATCHING_RETIREMENT x2, AdminAddUserToGroup x1
- **WARN** alert-mail: 1 ops alert e-mail(s): provider_circuit_open x1 since 22/12 09:07Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 7/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 22/12 09:07Z; fix or explain each, record.py evidence

```
window: 2026-12-22T09:07:00Z (S319 close) until 2026-12-23T10:47:42Z
cloudwatch 2026-12-23T12:16:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-23T12:14:39.375000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
(section took 22.4 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-identity-dev-workforce-admin-membership: 1 match(es) since 2026-12-22T09:07:00Z
eventbridge aa-sec-dev-aws-health: 2 match(es) since 2026-12-22T09:07:00Z
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 15 match(es) since 2026-12-22T09:07:00Z
secevents: 18 event(s) read from /aws/events/aa-sec-dev-security-events; newest 18 of those read below
secevent 2026-12-23T10:39:38Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T10:23:42Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T10:23:40Z AWS API Call via CloudTrail | cognito-idp AdminAddUserToGroup | resource us-west-1_bCcFvbSOS | by AWSReservedSSO_AA-Admin_e81b35f2e27792e3
secevent 2026-12-23T10:23:38Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T10:23:30Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T09:53:40Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T09:10:13Z AWS Health Event | ECS AWS_ECS_TASK_PATCHING_RETIREMENT | resource aa-cis-dev-cluster|aa-booking-dev-admin
secevent 2026-12-23T08:42:26Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T06:34:37Z AWS Health Event | ECS AWS_ECS_TASK_PATCHING_RETIREMENT | resource aa-cis-dev-cluster|aa-crm-dev-web
secevent 2026-12-23T05:12:19Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T04:21:47Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T03:33:50Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T02:48:40Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T02:03:10Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-23T01:14:57Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T23:30:07Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T23:30:06Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-22T10:01:32Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-22T09:07:00Z total=1 failed=0 templates=[provider_circuit_open:succeeded=1]
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 7.19 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 203.19 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 76.24 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 5.81 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 48.07 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 11.19 / limit 25.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 15.65 / limit 35.00, no forecast
```
