# S317 — 20/12/2026: đọc + xử lý cảnh báo hệ thống từ nguồn, guard không code cứng xong, Booking gợi ý DMC (1 → 784 tour), Hôm nay theo vai, bảng địa điểm TripPlanner, 4 sửa DB W52, trang tour

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 20/12 ~11:54 → ~21:00 +07 (Chủ nhật)). Số liệu cuối phiên: `docs/audits/2026-12-20-S317-session/state-snapshot.md` (chụp 20/12 20:27 +07 (13:27 UTC)). **35 PR merge** trên 6 repo (gốc 11, CIS 12, Booking 5, Partner 4, TripPlanner 2, Infra 1). **3 issue Done**, 8 issue mới (AA-1454, AA-1455, AA-1456, AA-1457, AA-1458, AA-1459, AA-1460, AA-1461).

## Trạng thái kiểm cuối phiên

Không wave. Cuối phiên ECS 8/8 COMPLETED (CIS api = worker dev-97141d77, admin 0e3eac55, Booking api 53a32481, admin 7b031929, CRM api ab3fe419, web 04590b98, TP web 27769fc6). Bảng job: crm.job 3 job định kỳ queued. PR mở chỉ còn PR bot.

- ECS: 8/8 COMPLETED; CIS api = worker dev-97141d77; admin 0e3eac55; Booking api 53a32481, admin 7b031929; CRM api ab3fe419, web 04590b98; TripPlanner web 27769fc6 (Lambdas de9e6f41).
- Migration: CIS 558, bk-105, crm-108, tp-037.
- Bảng job: crm.job queued 3 (booking_sync, heartbeat, membership_pull; định kỳ).

## Quyết định của Nghiệp (theo giờ)

- 12:11 Tech lead: chốt cả danh sách 15 việc; cảnh báo hệ thống: agent tự đọc/theo dõi/xử lý từ nguồn AWS, GuardDuty, CIS checks, Sentry (không thêm kênh mail/Slack)
- 12:28 Tech lead: W52 DB fixes as 1 issue / 4 PRs (AA-1460); TripPlanner browse option 1 now: CIS per-tour place read model (AA-1461)
- 17:40 Tech lead: suggest and allow confirming pending DMCs too (not hidden, dmc category); selling stays blocked until the supplier is active (Booking operability N3). Dev: all 55 CIS-linked suppliers (783 tours) are pending, 1 DMC active
- 20:33 Tech lead approved posting the 4 S317 Jira drafts (PR-22, PR-24, PR-25, PR-27); PR-22 gets the tour page line if the tour workspace Visual is green

## Kết quả chính (theo issue)

- **AA-1419:** jira_drafts.py maps each shipped result to its app epic (PR-22/24/25/26/27, CON-44 topic); shared TripPlanner & Booking project without an app repo warns and skips; merged ae288fda first pass. Close at session end after drafts pass review. PR: root#1371.
- **AA-838:** C4.3 weekly DB review W52 merged 4efc9482; OC-001 closed by its evidence path; findings became AA-1460 and AA-1461. PR: root#1372.
- **AA-1449:** GRD-24 lane recheck + full integration for Booking/Partner auth files; GRD-25 ship_fresh merges base when a migration/schema-reference dep merged after the PR's CI; drill_table in root pre-push; start_red clears main-red on a later green run of any event on the head; merged 0596a953. Parts b-d remain (lane l3). PR: root#1374.
- **AA-1454:** snapshot.py alerts section merged 933d841c; live run 12:36: cloudwatch OK, guardduty OK, eventbridge WARN (aws-health x1, sso-admin-signin x2), alert-mail OK (0 jobs), budgets OK. PR: root#1373.
- **AA-1454:** snapshot alerts names the security events of matched rules from the aa-sec-dev-security-events log group (string fields only, read cap reads the end of the window). PR: root#1376.
- **AA-1438:** CIS 557 catalog.v_tour_supplier_v1 applied on Dev (wave exit 0, contract root #1375 cf39d927); as booking: 952 live, 783 linked, 55 suppliers; cis_app refused (42501). Booking lane next after the DB Schema Dump PR merges. PR: cis#1940.
- **AA-1454:** CIS relay timeouts 5 s for /settings, history, /tenants/{id}; deployed f6c7623d (deploy-dev run 50589307115 success); Sentry AA-CIS-API-1H to resolve. PR: cis#1941.
- **AA-1460:** 4 DB fixes live: CRM reports window-first (Partner ab3fe419), CIS job cost one ledger read (#1943), status latest by index (#1944), breaker NOWAIT (#1945, c51a245a); In Review until the W53 review 27/12. PR: partner#581.
- **AA-1461:** Wave B done: CIS #1947 860afc7b deployed (deploy-dev success), TripPlanner #379 de9e6f41, root #1380 1d36d7ef; live checks of the read model next. PR: cis#1947.
- **AA-1438:** Pending DMCs are suggested and can be confirmed (SUGGESTABLE_STATUSES active+pending; N3 still blocks selling); merged 53a32481, deploy-dev success. PR: booking#511.
- **AA-1434:** CIS Today per role merged 0e3eac55 (role tabs via useRoleTabs, writer's queue first, place-card tile gone); Booking #512 7b031929; root #1384 33fc3be9; Partner #582 blocked by a main-red time-bomb test, fixed in Partner #583. PR: cis#1949.
- **AA-1434:** Partner #582 merged 9ca0b248 after Partner #583 (c001baaa) pinned the clock of the offline PWA test that turned main red at 10:00Z; all 4 AA-1434 PRs merged; live UI check per role running. PR: partner#582.
- **AA-1436:** Tour workspace opens a taken-down tour with no live source as retired (CIS #1951, 97141d77 deployed); earlier CIS #1948 7cc28b31 (workspace), #1950 3d86828a (older version id); visual rerun 50631122491 running. PR: cis#1951.
- **AA-1438:** Booking suggests each tour's DMC from CIS; bulk confirm. PR: booking#510.
- **AA-1434:** CIS Today per role. PR: cis#1949.
- **AA-1434:** Booking Today per role. PR: booking#512.
- **AA-1461:** TripPlanner country browse reads stored places. PR: tripplanner#379.
- **AA-1454:** System alerts read and handled from source. PR: root#1373.
- **AA-1460:** W52 DB fixes. PR: cis#1945.

## Bằng chứng verify

- Alert sources read live 12:00: 0 CloudWatch alarms in ALARM, 0 state changes since 17/12 (40 alarms); GuardDuty 1 finding Policy:IAMUser/RootCredentialUsage 19/12 10:47Z (root console read secret crm/dev/e2e-test-crm/pilot-rehearsal-01-owner, likely tech lead adding E2E GitHub secrets, awaiting confirmation); Budgets Dec 172/300 USD; Security Hub not subscribed.
- GuardDuty RootCredentialUsage 19/12 10:47Z confirmed by the tech lead (adding E2E GitHub secrets); finding archived; advice: use SSO aa365-sso instead of root.
- CIS Dev: 829 of 1011 published tours have raw_tours.supplier_id (55 distinct suppliers, 137 provider text only); lane l4 blocked: no CIS contract view granted to booking.
- Sentry AA-CIS-API-1H crm_unavailable: 7 relay failures since 21/11 all httpx ReadTimeout (GET /settings x? /ops-checks /tenants/{id}); CIS crm_console READ_TIMEOUT_S 2.0 s, /settings not in the 5 s slow list.
- OC-001 C4.3 weekly DB review W52: size +66 MB/day (pipeline wave), DB time 52 s/h, locks 0; 10 findings: TripPlanner COUNTRY_PLACES_SQL 278 ms 4th week, CRM reports ~800 ms, CIS job list cost 355 ms, status page LATEST_SQL 92% of temp, LLM breaker FOR UPDATE waits max 6 s, C3 trigger 8/5 on paper (no resize).
- eventbridge WARN handled: sso-admin-signin-aa-admin x2 = tech lead session sign-ins (routine); aws-health x1 content unreadable (SNS-only target, Health API needs Business support) -> Infra slice: CloudWatch Logs target for aa-sec rules.
- Terraform plan dev on Infra #1244: 24 to add, 0 to change, 0 to destroy (log group aa-sec-dev-security-events, resource policy, 22 event targets).
- Infra #1244 merged 1adf5876; Terraform Apply Dev run 50588869647 dispatched (no ECS/Lambda in plan, no idle gate needed).
- Terraform Apply Dev run 50588869647: Apply complete, 24 added, 0 changed, 0 destroyed; log group /aws/events/aa-sec-dev-security-events retention 365, 0 bytes; rule sso-admin-signin has 3 targets. Live proof waits for the next routine match (sign-in).
- Hourly alerts 14:26: cloudwatch OK, guardduty OK, eventbridge WARN routine (sso-admin-signin x3, events AssumeRoleWithSAML x2 = tech lead sign-ins, read from the new log group), alert-mail OK, budgets OK; Sentry dev: 0 unresolved in 3 h; evidence has no IP/e-mail/ARN/account id. AA-1454 In Review until S318 start.
- Wave A: root #1379 be4f20bf, CIS #1946 f469ca87, cis/558 applied, schema dump #1381/#1382 merged; wave B: TripPlanner #379 de9e6f41, root #1380 1d36d7ef (tour-sync check + hook kind); CIS #1947 first queue attempt failed on a pypi.org read timeout in Security Audit, re-shipping.
- Hourly alerts 17:55: cloudwatch OK, guardduty OK, eventbridge WARN routine (AssumeRoleWithSAML x4 = tech lead SSO sign-ins), alert-mail OK, budgets OK; Sentry dev 0 unresolved in 4 h.
- Read model live: gold_aa_internal.tour_place_read 13,206 rows / 923 tours (backfilled at the 558 apply); tour sync check PASS 16/16 incl. cis_tour_place_read_stale = 0 (recorded 10:56:46Z).
- Close snapshot 20:27 alerts: cloudwatch OK, guardduty OK, eventbridge WARN routine (aws-health x1 from 19/12 before the log target existed, sso-admin-signin x11 / AssumeRoleWithSAML x8 = tech lead sign-ins), alert-mail OK, budgets OK. DRIFT guards: Partner E2E Dev schedule run 09:15Z red on ux/studio-publish (07:08Z same SHA green) -> re-dispatched; dirty main checkout = tracker files for the close PR.

## Jira

Đã đăng — PR-24 #10886, PR-25 #10887, PR-27 #10888; chờ — PR-22 (approved; posted after the tour workspace Visual rerun (adds the tour page line if green)).
Nháp tự sinh (AA-1419) gắn đúng 4 epic theo app, không cảnh báo epic; anh duyệt nguyên văn cả 4. PR-22 đăng sau khi kiểm giao diện trang tour xong (thêm dòng trang tour nếu xanh).

## Còn lại

- **AA-1454** (In Review): snapshot alerts + log sự kiện bảo mật đã live, kiểm hằng giờ 3 lần; đóng đầu S318 khi dòng alerts hiện ở đầu phiên.
- **AA-1460** (In Review): 4 sửa DB live (CRM reports, job list, status page, breaker NOWAIT); đóng khi W53 (27/12) đo dưới ngưỡng.
- **AA-1461** (In Review): bảng địa điểm live (13.206 dòng / 923 tour), tour-sync PASS; còn đo < 50 ms ở W53 + 1 lần rewrite tour SYNTHETIC thấy job refresh.
- **AA-1436** (In Progress): trang tour live (CIS #1948, #1950, #1951); chờ kiểm giao diện chạy lại sau #1951 rồi đóng.
- **AA-1419** (In Progress): nháp Jira S317 tự gắn đúng 4 epic; đóng khi anh duyệt nháp với ít sửa.
- **AA-1425** (In Review): số đo S317: 12 lane, trung vị 29 phút / 6,0M W, W cả phiên 99,4M, W/PR ~2,8M.
- **AA-1158** (In Review): 2 bước người thật (anh duyệt TK thử; chị Thư kích hoạt NCC thử) — nay thêm: 55 NCC pending chờ kích hoạt để tour bán được.

## Việc cần làm đầu phiên sau (S318)

1. **AA-1454:** đầu phiên: dòng alerts hiện + ghi xử lý từng cảnh báo → đóng.
2. **AA-1436:** nếu kiểm giao diện sau #1951 xanh thì đóng; nếu không, sửa tiếp.
3. **AA-1455:** màn hình Booking cho DMC/khách sạn theo tour (dùng API gợi ý AA-1438).
4. **AA-1456:** CRM hiện phương án giá Booking cho đại lý.
5. guard từ bài học S317: lane_checks chạy code_health + unittest catalogue + integration của module test đã sửa; preflight ship không chặn PR MIG-4 trước bước merge base; lint test chống bom hẹn giờ.
6. **AA-1457:** đưa rào E2E ghi DMC/khách sạn trên tour SYNTHETIC lên trang quyết định tuần (thứ Sáu 25/12).

## Lưu ý kỹ thuật cho phiên sau

- Ship nhiều PR CIS cùng lúc: bài kiểm Visual sau deploy admin chạy với dữ liệu Dev thật; trang mới phải chịu được tour đã gỡ / bản nguồn đã xoá.
- Main Partner đỏ từ 10:00Z vì test offlinePwa dùng giờ thật với fixture hết hạn 20/12 (Partner #583 sửa); test có ngày tuyệt đối phải cố định giờ.
- Lane brief bắt buộc dòng settings (guard AA-1449 mới) — lane chạy lại sau giới hạn phải thêm args.settings.
- E2E cis-content-lead đang ở kiểu đăng nhập mật khẩu → kiểm UI vai content_lead bị chặn; cần đổi sang mã email hoặc lưu session.
- 55 NCC gắn với tour đều pending: Booking gợi ý cả DMC pending (anh chốt), N3 vẫn chặn bán tới khi kích hoạt.

## Số đo phiên (AA-1418)

- Bắt đầu phiên: 2026-12-20T11:54+0700
- Tổng lượt gọi tool của điều phối: 486
- Lượt gọi tool cho bước kiểm trạng thái đầu phiên: 3
- Phút từ đầu phiên tới PR đầu tiên: 22
- Số lần Nghiệp phải can thiệp: 6
- Đo từ transcript lúc 2026-12-20T20:29+0700 (W = input + 2×cache write + 0,1×cache read + 5×output)
- W cả phiên: 99,4M (điều phối 23,4M, subagent 76,0M); W mỗi PR: 2,8M
- Lane: 12, trung vị 29 phút và 6,0M W; vượt budget 4/12
- Tin nhắn Nghiệp gõ: 2

<!-- generated by tools/session/close_outputs.py from .tmp-session/S317-session.json; edit the record and run the tool again -->
