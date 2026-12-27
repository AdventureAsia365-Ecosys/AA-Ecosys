# State snapshot — 25/12/2026 17:50 (giờ máy), 2026-12-25 10:50 UTC

Sinh bởi `tools/session/snapshot.py` (AA-1418): chỉ tên và số, không account ID / ARN. Profile `aa365-sso`, region us-west-1, cluster `aa-cis-dev-cluster`.

## Tóm tắt

```
Session snapshot 25/12 17:50 (aa365-sso): 1 DRIFT, 4 WARN, 9 OK, 1 SKIP
OK      sts        aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
OK      ecs        8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-22be3641fa57)
OK      health     7 endpoints 200, git_sha = running image tag
OK      migrations applied = latest on main: 571, tp-037, bk-110, crm-110
WARN    jobs       busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
WARN    gateway    8 connection(s) ON; 24h ok calls by connection: acc1 156, acc2 5, acc3 5, anthropic-direct 10, openai-direct 1, typesafe 4; 24h errors 6; denied models on acc3; version 11
OK      repos      7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)
DRIFT   guards     1 red scheduled run(s), 1 RED start line(s): AA-Partner E2E Dev failure; [dirty] main checkout root (AA-Ecosys): 5 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/audits/2026-12-24-S321
WARN    calendar   6 DUE_SOON (OC-001, OC-011, OC-040, OC-041, OC-115, OC-012)
OK      plan       WIP 7 of cap 8 (5 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 9 warnings
OK      lanes      37 lane worktree(s), every commit pushed
OK      host       /mnt/d 151 GB free; gh version 2.103.3
SKIP    process    not run (pass --measure S<nnn>)
OK      sellable   sellable_today 13 of 952 live tours: Philippines 4/66, Sri Lanka 3/213, Japan 2/79, India 1/182, Laos 1/48, Taiwan 1/39, Thailand 1/37, 0 in 7 other countries
WARN    alerts     cloudwatch: 4 alarm(s) fired since 24/12 12:38Z and are back in OK: aa-cis-dev-api-service-short x1, aa-cis-dev-rds-freeable-memory-low x1, aa-cis-dev-service-short-silent x1, aa-crm-dev-api-p95-latenc
OK      alerts     guardduty: no finding updated since 24/12 12:38Z that is not archived
WARN    alerts     eventbridge: 1 rule(s) matched since 24/12 12:38Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x17; events: AssumeRoleWithSAML x17
OK      alerts     alert-mail: no ops alert e-mail since 24/12 12:38Z
OK      alerts     budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
SKIP    alerts     sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 24/12 12:38Z; fix or explain each, record.py evidence
```

## sts — OK

- **OK** aa365-sso -> acc2; SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)

```
identity: account ending 5195
SSO aa365-sso: signed in (the CLI renews the role credentials from the sign-in; no reminder)
(section took 2.2 s)
```

## ecs — OK

- **OK** 8 services running = desired, rollout COMPLETED, running = latest revision; CIS api = worker (dev-22be3641fa57)

```
aa-cis-dev-api: aa-cis-dev-api:1455 (latest 1455), image dev-22be3641fa5764de9f37deb54f1736f8307e905b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-worker: aa-cis-dev-worker:1024 (latest 1024), image dev-22be3641fa5764de9f37deb54f1736f8307e905b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-cis-dev-admin: aa-cis-dev-admin:233 (latest 233), image dev-22be3641fa5764de9f37deb54f1736f8307e905b, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-api: aa-booking-dev-api:282 (latest 282), image f7f8a7251512f1cfbaf259ba3b37f759e34b0912, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-booking-dev-admin: aa-booking-dev-admin:184 (latest 184), image 966c7efc8db76e2911eb3a5adb7997bc847df5fe, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-api: aa-crm-dev-api:295 (latest 295), image 48f06ae99fa3b4e566f40d820210d70ff79fedc0, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-crm-dev-web: aa-crm-dev-web:315 (latest 315), image b3e38d31609902bd68e65102830cad1b1369c7dc, 1/1 running, rollout COMPLETED, 1 deployment(s)
aa-tripplanner-dev-web: aa-tripplanner-dev-web:77 (latest 77), image 961ddb77d6746df067d5fa39f80a144d5806ff4a, 1/1 running, rollout COMPLETED, 1 deployment(s)
(section took 6.4 s)
```

## health — OK

- **OK** 7 endpoints 200, git_sha = running image tag

```
https://api-cis.lumiguides.it.com/health/ready -> 200 status ok, git_sha 22be3641fa57, schema_version 571
https://api-booking.lumiguides.it.com/booking/health -> 200 status ok, git_sha f7f8a7251512
https://api-booking.lumiguides.it.com/booking/health/ready -> 200 status ok, schema_version bk-110
https://portal.lumiguides.it.com/crm/health -> 200 status ok, git_sha 48f06ae99fa3
https://portal.lumiguides.it.com/crm/health/ready -> 200 status ok, schema_version crm-110
https://portal.lumiguides.it.com/healthz -> 200 status ok, git_sha b3e38d316099
https://tripplanner.lumiguides.it.com/api/health -> 200 status ok, git_sha 961ddb77d674
(section took 7.2 s)
```

## migrations — OK

- **OK** applied = latest on main: 571, tp-037, bk-110, crm-110

```
cis: applied 571 (health), latest file on main 571
tripplanner: applied tp-037 (schema reference), latest file on main tp-037
booking: applied bk-110 (health), latest file on main bk-110
crm: applied crm-110 (health), latest file on main crm-110
(section took 13.1 s)
```

## jobs — WARN

- **WARN** busy (backend merge / deploy / contract apply wait): crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])

```
shared.job: queued 0, running 0
booking.job: queued 0, running 0
crm.job: queued 3, running 0 ([crm_booking_sync:queued=1, crm_heartbeat:queued=1, crm_membership_pull:queued=1])
(section took 65.9 s)
```

## gateway — WARN

- **WARN** 8 connection(s) ON; 24h ok calls by connection: acc1 156, acc2 5, acc3 5, anthropic-direct 10, openai-direct 1, typesafe 4; 24h errors 6; denied models on acc3; version 11

```
== connections (enabled / access / last probe / cap / MTD spend / 24h calls ok-err-expected-circuit)
  acc1               ON  ok             probe 25/12 05:01Z cap    90 USD  MTD 2.3820 USD  24h 156 ok / 2 err / 0 expected / 0 circuit-open
  acc2               ON  ok             probe 25/12 05:01Z cap    20 USD  MTD 0.0332 USD  24h 5 ok / 1 err / 0 expected / 0 circuit-open
  acc3               ON  ok             probe 25/12 05:01Z cap    95 USD  MTD 0.0094 USD  24h 5 ok / 0 err / 0 expected / 0 circuit-open
  anthropic-direct   ON  ok             probe 25/12 05:01Z cap   150 USD  MTD 19.6695 USD  24h 10 ok / 3 err / 0 expected / 0 circuit-open
  dataforseo         ON  ok             probe 25/12 06:22Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  geoapify           ON  ok             probe 25/12 05:01Z cap     - USD  MTD 0.0000 USD  24h 0 ok / 0 err / 0 expected / 0 circuit-open
  openai-direct      ON  ok             probe 25/12 05:01Z cap    10 USD  MTD 4.4979 USD  24h 1 ok / 0 err / 0 expected / 0 circuit-open
  typesafe           ON  ok             probe 25/12 06:22Z cap     - USD  MTD 1.0683 USD  24h 4 ok / 0 err / 0 expected / 0 circuit-open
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
== spend this month (all connections, excl. shadow): 27.6603 USD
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
(section took 23.3 s)
```

## repos — OK

- **OK** 7 repos: no open human PR, last CI on the default branch green (6 repo(s) with bot PRs)

```
AA-Ecosys master c3700ea 2026-12-25T10:38 "docs: regenerate db-schema-reference.md and ERD (live dump) (#1458)"; open PRs 0 + 2 bot; last CI Delivery metrics success
  bot PRs: #1394, #1315
AA-CIS-App main 22be364 2026-12-25T10:13 "feat: the limits of the CIS admin pages are settings the API enforces "; open PRs 0 + 3 bot; last CI Test Durations success
  bot PRs: #1955, #1952, #1904
AA-Booking main f7f8a72 2026-12-25T04:52 "fix: a tour photo saved twice shows once in the trip plan gallery (#54"; open PRs 0 + 4 bot; last CI Cache cleanup success
  bot PRs: #516, #515, #514, #508
AA-Partner main 30aadeb 2026-12-25T10:43 "test: the heavy lifecycle spec lets the owner's request minute pass be"; open PRs 0 + 3 bot; last CI Release Please success
  bot PRs: #595, #590, #588
AA-TripPlanner-Web main 961ddb7 2026-12-25T10:21 "feat: an agency's planner opens on its own tours and countries (#389)"; open PRs 0 + 2 bot; last CI Deploy Lambdas success
  bot PRs: #382, #380
AA-CIS-Infra main 97592a7 2026-12-25T10:27 "chore: copy cis migration 571_aa1255_admin_page_limit_settings (#1281)"; open PRs 0 + 1 bot; last CI DB Isolation Probe (shared RDS) success
  bot PRs: #1249
AA-Website main 9b82cea 2026-12-09T02:00 "chore: pre-push hook and documented merge controls for the commercial "; open PRs 0 + 0 bot; last CI Secret Scan (full history) success
main checkout: .claude settings and hooks at origin/master
(section took 5.8 s)
```

## guards — DRIFT

- **DRIFT** 1 red scheduled run(s), 1 RED start line(s): AA-Partner E2E Dev failure; [dirty] main checkout root (AA-Ecosys): 5 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/audits/2026-12-24-S321-session/live/aa-1158/05-enter-account.json, docs/audits/2026-12-24-S321-session/live/aa-1158/15-approved.json ...

```
scheduled runs: 50, red 1
AA-Partner E2E Dev failure
[dirty] main checkout root (AA-Ecosys): 5 changed/untracked file(s): docs/backlog/tracker/plan.json, docs/audits/2026-12-24-S321-session/live/aa-1158/05-enter-account.json, docs/audits/2026-12-24-S321-session/live/aa-1158/15-approved.json ...
(section took 76.3 s)
```

## calendar — WARN

- **WARN** 6 DUE_SOON (OC-001, OC-011, OC-040, OC-041, OC-115, OC-012)

```
ops calendar 2026-12-25: 0 overdue, 6 due soon, 4 open, 88 lines
DUE_SOON   OC-001  2026-12-27  agent          Weekly database performance review (C4.3: top statements, slow log, locks)
DUE_SOON   OC-011  2026-12-31  tech lead      Open go-live gate lines reach their due dates  [0 past due, 14 within 14 days, of 22 dated rows]
DUE_SOON   OC-040  2026-12-31  tech lead      AWS Lift credits of the LLM serving organization expire (they never cover Claude on Bedrock)
DUE_SOON   OC-041  2026-12-31  tech lead      Kiro for Startups credit expires
DUE_SOON   OC-115  2026-12-31  tech lead      Tenant API usage retention: the live run is expected to be held (rows over the safety floor)
DUE_SOON   OC-012  2027-01-15  tech lead      Vulnerability exceptions reach their expiry  [0 past due, 12 within 21 days, of 31 dated rows]
OPEN       OC-029              tech lead      LLM serving account: company payment card, tax code, new root password and MFA held by the company  [open since 2026-12-03]
OPEN       OC-077              tech lead      Re-request Bedrock quotas on the infrastructure account in small steps  [open since 2026-11-15]
OPEN       OC-078              tech lead      Re-request batch inference on the fallback LLM account once it has some on-demand history  [open since 2026-12-01]
OPEN       OC-114              tech lead      Tighten the Dev mail domain's DMARC policy from none to quarantine  [open since 2026-12-18]
OK         OC-104  2026-12-29  agent          Monthly LLM failover drill: switch off each first provider, two calls per step, restore
OK         OC-003  2027-01-01  agent          Monthly capacity and cost review (C8)
OK         OC-123  2027-01-01  agent          Monthly Dead Table Registry review with C8: re-check each row's state against the schema dump
SCHEDULED  OC-002  2026-12-28  agent          Merge the weekly release PRs of the four app repos
SCHEDULED  OC-007  2026-12-28  agent          Weekly platform report for the business owner
(section took 1.0 s)
```

## plan — OK

- **OK** WIP 7 of cap 8 (5 In Progress, 2 In Review); plan.json: 0 errors, 0 red, 9 warnings

```
INFO  WIP 7 of cap 8 (5 In Progress, 2 In Review): AA-1158, AA-1255, AA-1334, AA-1335, AA-1470, AA-1480, AA-1482
INFO  waiting for a date, not counted (2): AA-1213 (01/2027), AA-1386 (01/2027)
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
plan.json: 0 errors, 0 red, 9 warnings
(section took 0.1 s)
```

## lanes — OK

- **OK** 37 lane worktree(s), every commit pushed

```
s322-gd3-root [docs/game-day-3-cis-down] unpushed commits 0, changed files 0, last commit 10 hours ago
s322-l11-aa1307-import-tours-root [chore/aa-1307-catalogue-upload-limits] unpushed commits 0, changed files 0, last commit 4 hours ago
s322-l12-aa1310-spend-strip-root [docs/aa-1310-catalogue] unpushed commits 0, changed files 0, last commit 3 hours ago
s322-l13-aa1334-money-worklists-root [docs/aa-1334-money-catalogue] unpushed commits 0, changed files 0, last commit 2 hours ago
s322-l14-aa1255-page-limits-root [feat/aa-1255-catalogue] unpushed commits 0, changed files 0, last commit 26 minutes ago
s322-l15-aa1335-settings-panes-root [docs/aa-1335-settings-pages] unpushed commits 0, changed files 0, last commit 47 minutes ago
s322-l2-aa1482-sku-format-root [docs/aa1482-sku-retention] unpushed commits 0, changed files 0, last commit 11 hours ago
s322-l2-aa1482-sku-format-root-catalogue [docs/aa1482-sku-catalogue] unpushed commits 0, changed files 0, last commit 9 hours ago
s322-l3-aa1480-s2a-photo-url-root [docs/aa-1480-photo-host-setting] unpushed commits 0, changed files 0, last commit 11 hours ago
s322-l5-aa1338-studio-one-list-root [docs/aa1338-studio-one-list-catalogue] unpushed commits 0, changed files 0, last commit 8 hours ago
s322-l6-aa1480-s2b-photo-builders-root [docs/aa1480-s2b-photo-url-contracts] unpushed commits 0, changed files 0, last commit 9 hours ago
s322-root-docs [docs/s322-alarms-photo] unpushed commits 0, changed files 0, last commit 6 hours ago
s322-aa1347-seed-cis [feat/aa1347-shared-trip-wording] unpushed commits 0, changed files 0, last commit 9 hours ago
s322-fe-tests-cis [fix/frontend-unit-tests-in-ci] unpushed commits 0, changed files 0, last commit 5 hours ago
s322-l11-aa1307-import-tours-cis [feat/aa-1307-import-tours] unpushed commits 0, changed files 0, last commit 5 hours ago
s322-l12-aa1310-spend-strip-cis [feat/aa-1310-spend-strip] unpushed commits 0, changed files 0, last commit 3 hours ago
s322-l14-aa1255-page-limits-cis [feat/aa-1255-page-limits] unpushed commits 0, changed files 0, last commit 59 minutes ago
s322-l2-aa1482-sku-format-cis [feat/aa1482-sku-format] unpushed commits 0, changed files 0, last commit 10 hours ago
s322-l2-aa1482-sku-format-cis-migration [feat/aa1482-sku-tables] unpushed commits 0, changed files 0, last commit 10 hours ago
s322-l3-aa1480-s2a-photo-url-cis [feat/aa-1480-photo-public-url] unpushed commits 0, changed files 0, last commit 11 hours ago
s322-l6-aa1480-s2b-photo-builders-cis [feat/aa1480-s2b-photo-url-builder] unpushed commits 0, changed files 0, last commit 9 hours ago
s322-l7-aa1364-unbilled-blocks-close-booking [fix/aa1364-unbilled-blocks-close] unpushed commits 0, changed files 0, last commit 8 hours ago
s322-l7-aa1364-unbilled-blocks-close-booking-migration [feat/aa1364-cancel-fee-billable-migration] unpushed commits 0, changed files 0, last commit 9 hours ago
s322-l9-aa1480-s4-booking-booking [feat/aa-1480-s4-photo-urls] unpushed commits 0, changed files 0, last commit 7 hours ago
s322-photo-repeats-bk [fix/aa-1480-tour-photo-repeats] unpushed commits 0, changed files 0, last commit 6 hours ago
s322-aa1338-errors-partner [fix/aa1338-plain-publish-errors] unpushed commits 0, changed files 0, last commit 8 hours ago
s322-l10-aa1337-client-directory-partner [feat/aa-1337-client-directory] unpushed commits 0, changed files 0, last commit 6 hours ago
s322-l13-aa1334-money-worklists-partner [feat/aa-1334-money-worklists] unpushed commits 0, changed files 0, last commit 3 hours ago
s322-l13-aa1334-money-worklists-partner-api [feat/aa-1334-money-api] unpushed commits 0, changed files 0, last commit 4 hours ago
s322-l15-aa1335-settings-panes-partner [feat/aa-1335-settings-panes] unpushed commits 0, changed files 0, last commit 2 hours ago
s322-l5-aa1338-studio-one-list-partner [feat/aa1338-studio-one-list] unpushed commits 0, changed files 0, last commit 9 hours ago
s322-rate-window-partner [fix/aa-1470-rate-window] unpushed commits 0, changed files 0, last commit 15 minutes ago
s322-sync-flake-partner [test/booking-sync-own-agency] unpushed commits 0, changed files 0, last commit 82 minutes ago
s322-l16-aa1343-agency-start-tp [feat/aa-1343-agency-start] unpushed commits 0, changed files 0, last commit 40 minutes ago
s322-l4-aa1347-shared-trip-page-tp [feat/aa-1347-shared-trip-page] unpushed commits 0, changed files 0, last commit 10 hours ago
s322-l8-aa1480-s3-tripplanner-tp [feat/aa-1480-s3-photo-urls] unpushed commits 0, changed files 0, last commit 8 hours ago
s322-l1-aa1481-running-vs-desired-infra [feat/aa-1481-running-vs-desired] unpushed commits 0, changed files 0, last commit 11 hours ago
(section took 1.8 s)
```

## host — OK

- **OK** /mnt/d 151 GB free; gh version 2.103.3

```
caches: ~/.cache/uv 10.7 GB, ~/.npm 2.7 GB; lane worktrees under .tmp-session/wt: 37
OK /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 60 of 60 entries
gh version 2.103.3
(section took 21.9 s)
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
(section took 38.2 s)
```

## alerts — WARN

- **WARN** cloudwatch: 4 alarm(s) fired since 24/12 12:38Z and are back in OK: aa-cis-dev-api-service-short x1, aa-cis-dev-rds-freeable-memory-low x1, aa-cis-dev-service-short-silent x1, aa-crm-dev-api-p95-latency x2
- **OK** guardduty: no finding updated since 24/12 12:38Z that is not archived
- **WARN** eventbridge: 1 rule(s) matched since 24/12 12:38Z (routine only): aa-sec-dev-sso-admin-signin-aa-admin x17; events: AssumeRoleWithSAML x17
- **OK** alert-mail: no ops alert e-mail since 24/12 12:38Z
- **OK** budgets: 7 under the limit, forecast too; highest aa-cis-dev-monthly-app-identity 8/10
- **SKIP** sentry: read by the orchestrator now: Sentry connector, query 'is:unresolved environment:dev', issues seen since 24/12 12:38Z; fix or explain each, record.py evidence

```
window: 2026-12-24T12:38:00Z (S321 close) until 2026-12-25T10:50:45Z
cloudwatch 2026-12-25T10:16:39.373000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from ALARM to OK
cloudwatch 2026-12-25T10:13:39.376000+07:00 aa-cis-dev-rds-freeable-memory-low: Alarm updated from OK to ALARM
cloudwatch 2026-12-25T07:36:48.276000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from ALARM to OK
cloudwatch 2026-12-25T07:33:48.276000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from OK to ALARM
cloudwatch 2026-12-25T07:31:48.275000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from ALARM to OK
cloudwatch 2026-12-25T07:29:03.173000+07:00 aa-cis-dev-api-service-short: Alarm updated from ALARM to OK
cloudwatch 2026-12-25T07:28:48.277000+07:00 aa-crm-dev-api-p95-latency: Alarm updated from OK to ALARM
cloudwatch 2026-12-25T07:26:03.176000+07:00 aa-cis-dev-api-service-short: Alarm updated from OK to ALARM
cloudwatch 2026-12-25T07:02:55.403000+07:00 aa-tripplanner-dev-web-service-short: Alarm updated from INSUFFICIENT_DATA to OK
cloudwatch 2026-12-25T07:02:50.044000+07:00 aa-cis-dev-service-short-silent: Alarm updated from ALARM to OK
cloudwatch 2026-12-25T07:02:42.861000+07:00 aa-booking-dev-admin-service-short: Alarm updated from INSUFFICIENT_DATA to OK
cloudwatch 2026-12-25T07:02:26.671000+07:00 aa-cis-dev-admin-service-short: Alarm updated from INSUFFICIENT_DATA to OK
cloudwatch 2026-12-25T07:02:24.046000+07:00 aa-booking-dev-api-service-short: Alarm updated from INSUFFICIENT_DATA to OK
cloudwatch 2026-12-25T07:02:21.200000+07:00 aa-crm-dev-api-service-short: Alarm updated from INSUFFICIENT_DATA to OK
cloudwatch 2026-12-25T07:02:18.064000+07:00 aa-crm-dev-web-service-short: Alarm updated from INSUFFICIENT_DATA to OK
cloudwatch 2026-12-25T07:02:03.175000+07:00 aa-cis-dev-api-service-short: Alarm updated from INSUFFICIENT_DATA to OK
cloudwatch 2026-12-25T07:01:50.044000+07:00 aa-cis-dev-service-short-silent: Alarm updated from INSUFFICIENT_DATA to ALARM
(section took 22.7 s)
eventbridge rules read: 23 (aa-sec-dev-access-analyzer-finding, aa-sec-dev-acm-expiry, aa-sec-dev-aws-health, aa-sec-dev-booking-kms-foreign-use, aa-sec-dev-booking-kms-key-admin, aa-sec-dev-cloudtrail-tamper, aa-sec-dev-guardduty-finding, aa-sec-dev-iam-change, aa-sec-dev-rds-dr-failed, aa-sec-dev-rds-instance-event, aa-sec-dev-root-activity, aa-sec-dev-security-group-change, aa-sec-dev-sso-admin-signin-aa-admin, aa-sec-dev-sso-admin-signin-administratoraccess, aa-identity-dev-breakglass-secret-access, aa-identity-dev-denied-secret-read, aa-identity-dev-partner-admin-bypass, aa-identity-dev-partner-password-reset, aa-identity-dev-partner-pool-config, aa-identity-dev-workforce-admin-membership, aa-identity-dev-workforce-admincreateuser-password, aa-identity-dev-workforce-enable-user, aa-identity-dev-workforce-mfa-preference)
eventbridge aa-sec-dev-sso-admin-signin-aa-admin: 17 match(es) since 2026-12-24T12:38:00Z
secevents: 17 event(s) read from /aws/events/aa-sec-dev-security-events; newest 17 of those read below
secevent 2026-12-25T10:46:55Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T09:59:07Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T09:06:42Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T08:17:39Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T07:25:13Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T06:38:35Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T05:34:57Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T05:34:56Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T04:49:02Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T04:03:58Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T03:18:20Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T02:33:16Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T01:47:54Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T01:02:31Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-25T00:16:06Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T23:29:35Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
secevent 2026-12-24T13:03:42Z AWS API Call via CloudTrail | sts AssumeRoleWithSAML | resource AWSReservedSSO_AA-Admin_e81b35f2e27792e3 | by SAMLUser
ALERTJOBS since=2026-12-24T12:38:00Z total=0 failed=0
budget aa-cis-dev-monthly-app-identity (MONTHLY): actual 7.86 / limit 10.00, no forecast
budget aa-cis-dev-monthly-total (MONTHLY): actual 221.80 / limit 300.00, no forecast
budget aa-cis-dev-monthly-app-shared (MONTHLY): actual 83.40 / limit 120.00, no forecast
budget aa-cis-dev-monthly-app-tripplanner (MONTHLY): actual 6.38 / limit 10.00, no forecast
budget aa-cis-dev-monthly-app-cis (MONTHLY): actual 52.88 / limit 90.00, no forecast
budget aa-cis-dev-monthly-app-crm (MONTHLY): actual 17.17 / limit 35.00, no forecast
budget aa-cis-dev-monthly-app-booking (MONTHLY): actual 12.26 / limit 25.00, no forecast
```

## Bổ sung tay (sau lượt chụp)

- **Sentry** (`is:unresolved environment:dev`, 24 giờ): 4 lỗi, 9 lần xảy ra, đều từ 00:23:01Z đến 00:23:38Z ngày 25/12, trong lúc game day tắt CIS API (AA-PARTNER-API-5, AA-PARTNER-WEB-3, AA-PARTNER-WEB-4, AA-TRIPPLANNER-WEB-5). Không có lỗi ngoài khung đó.
- **DRIFT guards:** Partner E2E theo lịch đỏ vì chạm 600 lượt gọi/phút của danh tính dùng chung; sửa ở Partner #615, chờ lượt lịch kế tiếp.
- **Checkout gốc bẩn:** các file bản ghi phiên, đi cùng PR đóng phiên.
