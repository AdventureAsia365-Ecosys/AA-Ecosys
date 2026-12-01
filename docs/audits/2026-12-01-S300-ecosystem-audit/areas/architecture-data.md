# Kiến trúc, ranh giới, nền tảng dữ liệu, mở rộng và độ tin cậy — audit S300 (01/12/2026)

Auditor chỉ đọc, lĩnh vực `architecture-data`. Tác nhân: Claude Code (subagent). Môi trường Dev, chưa có prod, chưa có
tenant trả tiền, mô hình chỉ B2B (ADR 0019). Mốc so sánh: audit S282 ngày 16/11
(`docs/audits/2026-11-16-S282-session/ecosystem-audit/README.md`, mục "Kiến trúc & dữ liệu" 3,5/5).

Thang 1-5: 1 ad hoc, 2 lặp lại được, 3 được định nghĩa, 4 được đo, 5 được tối ưu. Chuẩn so sánh giữ nguyên: AWS
Well-Architected (REL, PERF, COST), DAMA-DMBOK, Evolutionary Database Design (Parallel Change), data standards
DM-1..DM-11 và C1..C8.

Cách làm: đọc repo (root `origin/master` đã fetch, vì checkout local chậm 5 commit; Infra `origin/main`; CIS
`origin/main`), `gh run list` các workflow dữ liệu của AA-CIS-Infra từ 16/11, AWS chỉ đọc (`describe-db-instances`,
`describe-db-snapshots`, `backup list-backup-plans`, `cloudwatch describe-alarms`), curl `/health/ready` công khai. Không
ECS exec, không DB, không gọi LLM. Số liệu DB lấy từ bản dump live 30/11 14:31 UTC và rà soát dung lượng S300
(`docs/audits/2026-12-01-S300-capacity-review/README.md`, đã merge root #1095) cùng bằng chứng tay của S300
(`docs/audits/2026-12-01-S300-session/hand-steps/`, chưa commit lúc audit).

## 1. Tóm tắt

- Điểm lĩnh vực **3,6 / 5** (16/11: 3,5). Tăng nhờ retention: 67/137 dòng DM-7.1 "proposed" còn **11/183**, CI kiểm dòng
  retention cho mọi owner, 6 kind retention CIS chạy live (S300 bật thêm 3 kind ops và `tenant_api_usage`).
- Giảm ở **schema reference và drift**: verdict drift "open" tăng 14 → 17 finding và 2 → 3 file replay hỏng, để nguyên
  hơn 2 tuần; guard RLS có 1 vi phạm chưa allowlist từ 23/11 trong khi PR dump vẫn tự merge. Bản S282 chấm 4 mà không
  nhắc verdict đã "open" lúc đó; điểm 3,5 lần này một phần là hiệu chỉnh.
- **Mới và đang đỏ:** alarm `aa-cis-dev-rds-snapshot-expiry-copy-age-aa-cis-dev-db` ở trạng thái ALARM từ 28/11: một
  snapshot thủ công 34 ngày tuổi (pre-apply CIS 296, `aa:retain-until` 26/04/2027) trái cam kết "dữ liệu CRM đã xoá rời
  mọi bản sao trong 30 ngày" (AA-942 CRM-14). Không phiên nào ghi nhận.
- Năng lực: CPU RDS dư (TB 5,6 %), nhưng **FreeableMemory xuống 178 MB** (S282: ~252 MB) và chưa có alarm (D1 đã duyệt
  0,10 USD/tháng, chưa live lúc audit); Lambda `browse` của TripPlanner throttle 101 lần, SLI C1.2 browse trượt hai tuần
  liên tiếp (W49 + rà soát tháng), hai đợt trùng đỉnh CPU 77-88 %.
- DR không đổi: single-AZ, 0 AWS Backup plan, 0 bản sao us-west-2, PITR diễn tập lần cuối 24/10; Booking vẫn chưa có
  khôi phục theo partner (GL-11). Cổng go-live (AA-1117) nay gom các điều kiện dữ liệu (GL-04, GL-11, GL-12, GL-17,
  GL-22) nhưng 21/22 dòng chưa có proof.
- Tốc độ thay đổi chậm lại: 125 file migration / 15 ngày (trước: 323 / 30 ngày), bảng/view 533 → 584, DB 2,2 → 2,4 GB
  (0,027 GB/ngày). CONTEXT.md CIS đã tách còn 139 dòng (AA-1118); Booking 3.329 và Partner 3.858 dòng chưa tách.

## 2. Bảng điểm mục con

| Mục con | 16/11 | 01/12 | Δ | Vì sao | Bằng chứng |
|---|---|---|---|---|---|
| Quyền sở hữu app/schema và ranh giới DB | 4 | 4 | 0 | Mô hình owner NOLOGIN + runtime role giữ nguyên, thêm schema `compliance` (CIS); probe cô lập 155/156 xanh từ 16/11 (1 đỏ 29/11 do file rules chưa có trên main, xanh lại lượt sau). Trừ: 1 grant chéo owner chưa allowlist (`booking.v_place_addons` → role `tripplanner`) từ 23/11. | `gh run list db-isolation-probe.yml` (155 success / 1 failure run 46325463452, log "rls_catalogue_rules.py: not found on … main"); `db-schema-reference.md` §RLS catalogue guard; `infra/AA-CIS-Infra/db/owners.yaml` 11 commit từ 16/11; `docs/database/schema-ownership.md` 18 commit |
| Contract giữa các app và coupling | 3 | 3 | 0 | Contract có version, contract-copy-guard 15/15 xanh, 20 commit `docs/contracts` từ 16/11. CIS vẫn là hub (tenant master, gateway AI, catalog views, settings); thêm đường đọc thẳng Booking → TripPlanner qua view `booking.v_place_addons` (contract `supply.place_addons.v1`). Chưa có degraded mode được kiểm khi CIS/DB không trả lời. | `gh run list contract-copy-guard.yml`; `apps/AA-Booking/migrations/068_addon_offers.sql:354`; grep "degraded" trong CONTEXT (chỉ có degrade nội bộ: TP `narration_degraded`, Booking sync `outcome: degraded`) |
| ADR và nguồn sự thật kiến trúc | 3 | 3,5 | +0,5 | Tăng: CONTEXT.md CIS tách còn 139 dòng + 10 trang `docs/context/` (CIS #1672, 24/11); ADR 0006c accepted (19/11); cổng go-live có guard. Còn lệch: ADR 0011a vẫn "Proposed" dù chạy từ 28/10 (việc S282 nêu); 0005b, 0010a "Proposed"; ADR 0009 d5 vẫn mô tả acc3 là đường đầu (dòng 194-195, 223-229) chỉ sửa bằng amendment; CONTEXT CIS dòng 18-20 còn gọi TripPlanner là "B2C consumer trip planner"; `docs/ops/job-kinds.md` (sinh 25/11) thiếu `retention_llm_cassette`, `retention_ops_*`. | `git show origin/master:docs/adr/0011a-…md` dòng Status; `wc -l` CONTEXT; `git log -- docs/ops/job-kinds.md` (2c02642f, 25/11) so với `git grep '"retention_' origin/main` ở CIS |
| Migration expand/contract và pipeline | 4 | 4 | 0 | Migration Apply 167 success / 0 failure (6 cancelled) từ 16/11; destructive bk-076 (bỏ B2C) qua DRY RUN + snapshot, lần 1 dừng đúng do khung backup. DB Migrate 33 failure, phần lớn là dispatch lặp: 18/11 (15 lần, 3 file) và 19/11 (9 lần `crm/078`). Replay hỏng thêm `tp-034`. Tốc độ 125 file/15 ngày (CIS 77, Booking 21, CRM 21, TP 6). CIS live ở 509 (`/health/ready` 01/12), 510 đang trong PR. | `gh run list migration-apply.yml` / `db-migrate.yml`; `docs/sessions/2026-11-29-S298-*.md:44,99`; `git log --diff-filter=A db/migrations/*` (Infra); curl `/health/ready` CIS `schema_version` 509 |
| Schema reference và drift | 4 | 3,5 | −0,5 | Sinh rất đều (khoảng 60 lần regenerate từ 17/11, ERD kèm). Nhưng: verdict drift "open" 14 → 17 finding, file replay hỏng 2 → 3 (tp-021, tp-026, tp-034), thêm "changed" `booking.trip_cases_channel_chk`; 1 vi phạm RLS chưa allowlist 8 ngày; DM-6.1 untagged 68 → 70. Đo được nhưng không ai xử lý. | `db-schema-reference.md` dòng 5, 12, 19149-19155, 19259-19318 (Verified 30/11 14:31 UTC); lịch sử `git log -- docs/architecture/db-schema-reference.md` (drift 14 → 16 từ ~18/11, 17 từ 30/11) |
| Retention DM-7.1 và archive | 2,5 | 3,5 | +1 | 183 dòng (từ 137); S283 duyệt mọi dòng "proposed" (data standards v1.15, PR root #847); v1.16 CI kiểm dòng retention cho mọi owner (Infra #911). Còn 11 dòng "proposed" (ops ack/saved view/incident/assist run, docs_feedback, compliance ×3, TP sessions/trip_events) + 3 dòng ops chờ sửa chữ "pending the tech lead" (đã chạy live S300). Live CIS: `job`, `cost_explorer_snapshot`, `ops_sample`, `ops_event`, `ops_external_check`, `tenant_api_usage` (S300, 0 dòng xoá). `llm_call_log`/`decision_log` còn `dry_run` nhưng 0 ứng viên tới 03/2027. Khoảng 13 dòng đã duyệt mà chưa có job xoá. TP outbox redact và floor CRM vẫn dry-run (GL-17 mở). | `02-data-management.md` §7 (183 dòng `^\| \``); `docs/linear-export/…/AA-1112.md` (Done 18/11); `hand-steps/dm75-retention-dry-and-live.json`, `d7-tenant-api-usage.json`; capacity review §2.4; `docs/ops/calendar.yaml` OC-098 "trip planner retention (dry run)" |
| Chất lượng dữ liệu và RLS | 3,5 | 3,5 | 0 | RLS policy 325 → 329; stale allowlist 20 → 0 (CIS #1577, guard stale ở Infra #911); allowlisted 131 → 141 (rule a 36 → 37, mỗi dòng có lý do); 1 vi phạm mới (rule g). Freshness Probe 15/15 xanh từ 16/11. Soft-key orphan 0 %. | `db-schema-reference.md` §RLS catalogue guard, §Soft-key orphans; `gh run list db-freshness-probe.yml` |
| Sizing RDS, review query C4.3, capacity C8 | 4 | 4 | 0 | C4.3 đủ W46-W49, C8 tháng 11 có 10 trigger đo được, quyết định D1-D7. CPU TB 5,6 %, 0 giờ > 20 %; kết nối max 38/181; C2.2 121/135 (`crm_app` 6/6). Xấu đi: FreeableMemory min 178 MB (8 ngày có giờ < 300 MB), không alarm; browse TP throttle 101, SLI browse trượt; `catalog.v_tour_place` chiếm ~22 % thời gian DB. `pg_stat_statements`: churn savepoint đã sửa (dealloc ~94/h → 4-9/h) nhưng max vẫn 10.000, chưa reset. | `docs/audits/2026-12-01-S300-capacity-review/README.md` §1, 2.1, 2.2, 2.5, 2.7, 2.8; `docs/audits/2026-11-30-S299-session/c43-w49/README.md` finding 5; `modules/rds/main.tf` (max 10000); `cloudwatch describe-alarms` (không có alarm FreeableMemory) |
| Job runner và deploy an toàn | 3,5 | 3,5 | 0 | Bảng job rảnh đầu phiên S300 (`shared.job` 0, `booking.job` 0, `crm.job` 2 định kỳ); guard job/wave giữ nguyên; trang Ecosystem status (AA-1141/1142/1198) thêm quan sát. Hở giữ nguyên: load test chỉ CRM (GL-12 mở), metric `AA/Jobs/*` đã bỏ (không có chuỗi tuổi hàng đợi), `aa-booking-dev-worker-silent` và `aa-tripplanner-dev-jobs-not-run` mỗi cái bật 1 lần tháng 11. | `.tmp-session/S300-checklist.md` "Bảng job"; capacity review §2.6; `docs/ops/go-live/checklist.yaml` GL-12 |
| Backup, PITR, diễn tập khôi phục | 3 | 3 | 0 | Live 01/12: single-AZ, PITR 14 ngày, deletion protection, mã hoá; 10 snapshot thủ công; 0 backup plan; 0 snapshot/automated backup ở us-west-2. Không có diễn tập PITR mới từ 24/10; Booking per-partner restore chưa có (GL-11). WA S295: HRI REL "backup chưa tách khỏi quyền admin" (AA-873). Alarm copy-age ALARM từ 28/11. Thêm GL-22 (mục tiêu RPO/RTO pilot) là kế hoạch, chưa proof. | `aws rds describe-db-instances` (MultiAZ false, retention 14); `aws backup list-backup-plans` = []; `describe-db-snapshots --region us-west-2` = 0; `docs/ops/drills/README.md`; `docs/audits/2026-11-27-S295-well-architected/README.md` bảng điểm |

Trung bình 10 mục con: 35,5 / 10 = **3,55 → 3,6** (16/11: 34,5 / 10 = 3,45, báo cáo làm tròn 3,5).

## 3. Rủi ro và việc của S282 thuộc lĩnh vực này

| Mục S282 | Trạng thái | Bằng chứng |
|---|---|---|
| R02 Retention chưa thực thi (67/137 proposed, job TTL DRY RUN) | **partial** (CIS gần xong; TP, CRM, backup còn hở) | 11/183 dòng proposed; AA-1112 Done 18/11; 6 kind CIS live; TP outbox redact dry-run (OC-098); GL-17 chưa proof; snapshot 34 ngày trái cam kết 30 ngày |
| R04 RDS single-AZ 2 GB cho 4 app, DR một vùng | **partial** cho phần Dev (retention trước, quyết định không resize D2, alarm bộ nhớ D1 đã duyệt); **not started** cho phần prod (C7.2, AWS Backup, cross-region) | capacity review D1/D2; `describe-db-instances`; GL-01/GL-04 due 15/01/2027 chưa proof |
| R19 Schema và tốc độ thay đổi quá lớn | **partial** | CONTEXT CIS 5.194 → 139 dòng; dòng retention bắt buộc bằng CI; tốc độ migration giảm ~23 %/ngày; Booking/Partner CONTEXT vẫn > 3.300 dòng; Dead Table Registry không có lịch hằng tháng (không có dòng trong `calendar.yaml`, commit cuối 25/11) |
| R22 `pg_stat_statements` bị đẩy ra nhiều | **partial** | Nguồn churn (savepoint asyncpg) sửa ở CRM #389, Booking #331, CIS #1676; dealloc giảm mạnh; max vẫn 10.000, chưa reset `stats_reset` 07/10; `rdsadmin` giữ 7.941/9.888 entry (W49 finding 5) |
| R27 Gate dữ liệu đỏ không ai xử lý (Freshness Probe) | **done** cho Freshness (15/15 xanh) và nghi thức (`tools/github/guard_runs.py` đầu phiên, `skill/aa-session/SKILL.md:47-49`); nhưng cùng kiểu lỗi tái diễn ở guard RLS và drift (xem N2) | `gh run list db-freshness-probe.yml` |
| R38 Coupling về CIS, chưa có degraded mode | **not started** | Không có trang "khi CIS/DB không trả lời" hay game day scale CIS về 0 trong `docs/ops/drills/README.md` |
| R42 RLS allowlist (131 finding, 36 bảng, 20 entry cũ) | **partial** | stale 20 → 0 và guard stale chặn ở CI; rule a 37 bảng đều có lý do; 1 vi phạm mới chưa allowlist |
| R12 (phần dữ liệu) OPS-05 backup 7 ngày, drill index thiếu | **done** cho phần dữ liệu | `docs/ops/database-operations.md:39` ghi 14 ngày; drill index có S264/S279/S281/S298 |
| R20 (phần kiến trúc) ADR 0011a, 0009 d14 | **partial** | 0011a vẫn Proposed; 0009 có amendment theo route v10/v11 nhưng thân d5 vẫn tả acc3 là đường đầu |
| Now: buổi duyệt retention theo nhóm; chọn cách xử lý `pg_stat_statements` | retention **done** (S283, v1.15); `pg_stat_statements` **partial** | `docs/architecture/data-standards/README.md:160` |
| Next: retention live lần đầu mỗi kind; dọn allowlist RLS | **partial** | CIS: 6/9 kind live (3 còn lại không có ứng viên); Booking/CRM/TP chưa kiểm live; allowlist sạch stale, còn 1 vi phạm |
| Next: prod theo C7.2 (Multi-AZ, AWS Backup cross-region, đo RTO) | **not started** (đã thành dòng cổng GL-01, GL-04, GL-22) | `docs/ops/go-live/checklist.yaml` |
| Later: tách CONTEXT.md, rà Dead Table Registry hằng tháng | **partial** (CIS tách; registry không có nhịp) | như R19 |
| Later: degraded mode cho add-on | **not started** | như R38 |

## 4. Rủi ro mới

| # | Rủi ro | Tác động / khả năng | Bằng chứng | Hành động |
|---|---|---|---|---|
| N1 | Bản sao backup giữ quá 30 ngày, trái cam kết xoá dữ liệu CRM (AA-942 CRM-14) và mô tả trong DPA; alarm đang ALARM 3 ngày, không ai ghi nhận. | Trung bình (Dev chưa có PII thật) / Cao (đã xảy ra) | `cloudwatch describe-alarms` alarm copy-age: StateValue ALARM từ 28/11 23:26 UTC, giá trị 30,45 → 31,45 ngày; snapshot pre-apply `cis/296` tạo 28/10, tag `aa:retain-until` 26/04/2027 | Quyết định một luật: snapshot destructive giữ tối đa 30 ngày (hoặc 30 ngày kể từ lần xoá dữ liệu CRM cuối), hạ `aa:retain-until` của snapshot 296 (hoặc xoá sau khi xác nhận không còn cần); thêm alarm ALARM vào khối trạng thái đầu phiên; DB Migrate không gắn retain-until > 30 ngày khi schema có dữ liệu CRM. 0 USD |
| N2 | Gate dữ liệu "đo mà không xử lý": drift verdict open tăng 14 → 17, replay hỏng 3 file TP, 1 vi phạm RLS (rule g) từ 23/11, trong khi PR schema dump vẫn tự merge. Nguồn sự thật đúng nhưng cảnh báo trong nó bị bỏ qua; drift có thể che một thay đổi tay trên Dev. | Trung bình / Cao | `db-schema-reference.md` dòng 12, 19149-19155, 19261; lịch sử RLS guard (cc6086cd 23/11 → c4c8aff4 01/12) | Sửa replay TP (baseline file cho tp-021/026/034 hoặc sửa thứ tự), quyết định `crm.audit_event_p2026*` (partition do job tạo: thêm luật "keep" theo pattern), allowlist `booking.v_place_addons` với lý do contract; cho `guard_runs.py` / khối đầu phiên đọc "unallowlisted violation > 0" và "drift open tăng" như một dòng RED. 0 USD |
| N3 | Đọc catalog nặng làm DB nghẽn theo đợt: `catalog.v_tour_place` ~22 % thời gian DB (p95 ~663 ms), browse TP p95 392-942 ms (mục tiêu 300), 101 throttle, đợt 15 lần gọi song song đẩy CPU RDS lên 77-88 %. Với đại lý thật, trang TP của đại lý sẽ chậm/lỗi và kéo CIS/Booking/CRM cùng DB. | Cao / Trung bình | capacity review §2.2, §2.5, §2.8 (trigger read model bật nhiều tháng); W49 finding 2 | Làm D3 (đọc theo khoá, cache địa điểm theo nước) và D4 (nguồn burst) trước pilot; đo lại W50; giữ reserved concurrency 15 làm van an toàn. 0 USD |
| N4 | Bộ nhớ RDS là chỉ số gần ngưỡng nhất (min 178 MB, dưới 10 % RAM 1 giờ ngày 30/11) và không có alarm lẫn check tuần. | Cao / Trung bình | capacity review §2.1, R1; không có alarm `FreeableMemory` live 01/12 | Ship D1 (alarm < 200 MiB, 0,10 USD/tháng, đã duyệt) và thêm FreeableMemory 7 ngày vào C4.3; nếu trigger "3 ngày/tuần" bật → t4g.medium (~+30 USD/tháng) theo C3b |
| N5 | Retention sẽ cần người duyệt đúng lúc: `tenant_api_usage` dự kiến HELD ngày 31/12 (5.216 dòng > sàn 5.000), `llm_call_log`/`decision_log` lần live đầu cần DRY RUN được duyệt vào 03/2027; khoảng 13 dòng đã duyệt chưa có job xoá (view-as log 24 tháng, `ai_usage_hourly`, add-on request…). | Thấp / Cao | `d7-tenant-api-usage.json`; capacity review §2.4; §7 grep "no deletion job yet" | Ghi các mốc 31/12 và 16/03/2027 vào `docs/ops/calendar.yaml`; trước prod: một kind chung cho các dòng "approved, no job". 0 USD |
| N6 | Coupling mới ngoài hub: Booking cấp SELECT thẳng cho TripPlanner (`booking.v_place_addons`), ngoài allowlist; thêm một cạnh phụ thuộc DB giữa hai app không qua CIS. | Thấp / Trung bình | RLS guard rule g; `068_addon_offers.sql:354` | Ghi cạnh này vào `owners.yaml consumer_grants` và contract; nếu chấp nhận thì allowlist có lý do |
| N7 | Tài liệu sinh tự động chậm sau code: `job-kinds.md` thiếu 4 kind retention mới; CONTEXT CIS còn chữ "B2C". | Thấp / Cao | `git log -- docs/ops/job-kinds.md` 25/11; CONTEXT CIS dòng 18-20 | Cho docs-sync regenerate `gen:job-kinds-*` mỗi khi registry đổi; sửa câu B2C |

## 5. Khuyến nghị (cỡ startup, ưu tiên 0 USD)

Now (trước 15/12):

1. [S, agent + tech lead] Xử lý N1: hạ `aa:retain-until` snapshot 296 hoặc xoá sau DRY RUN, luật 30 ngày cho snapshot
   destructive, alarm ALARM vào khối đầu phiên. 0 USD.
2. [S, agent] Dọn gate dữ liệu (N2): sửa replay TP, quyết định partition CRM, allowlist `v_place_addons`; `guard_runs.py`
   báo RED khi drift tăng hoặc có vi phạm RLS. 0 USD.
3. [S, agent] Ship D1 alarm FreeableMemory (0,10 USD/tháng) + đọc bộ nhớ trong C4.3. 
4. [M, agent] D3/D4 cho browse TripPlanner (N3), xác nhận ở W50. 0 USD.
5. [S, agent] Root PR: sửa chữ DM-7.5 cho 3 dòng ops đã chạy live S300, thêm mốc 31/12 và 03/2027 vào calendar. 0 USD.

Next (trước pilot có dữ liệu thật):

6. [M, agent] Booking per-partner export/restore theo mẫu CIS/TP (GL-11); lặp lại PITR drill 1 lần (lần cuối 24/10). 0 USD.
7. [M, agent] Bật live TP outbox redact và floor CRM (GL-17) sau DRY RUN; quyết định 11 dòng "proposed" còn lại. 0 USD.
8. [S, tech lead] Đổi ADR 0011a sang Accepted, quyết 0005b/0010a; viết Note thân ADR 0009 d5 theo route v10/v11.
9. [S, tech lead] Ghi RPO/RTO pilot (GL-22). Phương án rẻ cho bản sao ngoài vùng: chép snapshot hằng tuần sang us-west-2
   (khoảng 2 USD/tháng cho ~20 GB snapshot) hoặc AWS Backup cross-region với Vault Lock (AA-873; vài USD/tháng) — cần
   duyệt chi phí riêng.
10. [S, agent] Nâng `pg_stat_statements.max` lên 20.000 ở lần reboot yên tĩnh kế tiếp (sau 02/12), reset sau mỗi review.

Later:

11. [M, agent] Degraded mode cho TP/CRM/Booking khi CIS/DB không trả lời, kiểm bằng game day (scale CIS api về 0 trong 10 phút).
12. [M, agent] Tách CONTEXT.md Booking/Partner như CIS; nhịp rà Dead Table Registry hằng tháng cùng C8.
13. [L, tech lead] Prod theo C7.2 (Multi-AZ, AWS Backup cross-region, đo RTO) — theo GL-01/GL-04; ước tính đã có ở ADR 0018.

## 6. Chưa kiểm

- Trạng thái live của các kind retention Booking (`bk_retention_*`), CRM (`crm_job_retention`, `crm_audit_retention`) và
  TP (`tp_retention_outbox_redact`): không ECS exec / không DB theo luật read-only; dựa vào tài liệu và GL-17.
- `retention_llm_cassette` (cửa sổ 30 ngày): chế độ live/dry_run và số dòng.
- Nội dung và người dùng của các đợt burst `browse` (D4); log Lambda không đọc.
- Bảng job Booking/CRM theo kind; tuổi hàng đợi (không còn metric).
- PR CIS 510 (AA-921) và lần apply của nó; trạng thái alarm FreeableMemory sau khi lane `lops` của S300 xong.
- Sao lưu state Terraform và bản sao ngoài tài khoản (thuộc lĩnh vực Hạ tầng).

Báo cáo không chứa ID tài khoản, ARN, e-mail hay tên/giá trị secret.
