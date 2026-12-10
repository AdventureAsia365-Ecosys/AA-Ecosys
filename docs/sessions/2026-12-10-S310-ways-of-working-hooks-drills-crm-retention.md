# S310 — 10/12/2026: đánh giá cách làm việc, kiểm thử hook, diễn tập runbook lõi, CRM thùng rác 30 ngày + chứng từ kế toán, đăng xuất mọi nơi, Booking một kiểu duyệt + cổng trước chuyến đi

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 10/12 ~07:00 → ~21:30 +07; giữa phiên đổi tài khoản claude.ai hai lần,
một lần chạm giới hạn 5 giờ của subagent 13:00). Số liệu cuối phiên: `docs/audits/2026-12-10-S310-session/state-snapshot.md`
(chụp ~14:05 UTC). **60 PR merge** trên 5 repo (gốc 24, Partner 15, Infra 11, Booking 7, CIS 3). **16 issue Done**, 2
issue mới (AA-1398, AA-1399), AA-1276 trả về Backlog.

## Trạng thái

Không wave. Cuối phiên ECS 8/8 COMPLETED: CIS api `:1391` / worker `:960` cùng `00e7481a3d`, admin `:190` `dev-cb0e0128`;
Booking api `:234` / admin `:159` `889006c3e2`; CRM api `:276` / web `:280` `8fd6baa1de`; TripPlanner web `:68`
`b16ac7df5b`. Migration: CIS 535, **bk-094**, **crm-103**, tp-037. Bảng job 0/0 (dòng idle của DB Migrate ~12:55 UTC).
PR mở chỉ còn PR bot (gốc #1190, CIS #1860/#1840, release-please Booking/TripPlanner/Partner).

**Cố ý để BẬT:** CRM `crm.retention.lifecycle_dry_run` = Off (tech lead duyệt lượt xoá thật đầu tiên; lượt 19:00 UTC đêm
nay xoá thật thùng rác đến hạn của đại lý giả, cửa sổ 7 ngày của đại lý hiện có — tech lead chốt giữ 7 ngày cho lượt này,
21:15); `cis.llm.tracing_enabled` = On (đọc phí 16/12); GuardDuty acc2.

## Quyết định của Nghiệp (theo giờ)

- ~07:30 "Ok làm đi": lượt hội tụ WIP + 10 việc.
- ~09:00 "Kéo thêm việc, tăng tốc làm đến 22h"; yêu cầu đánh giá cách làm việc hằng ngày.
- ~10:30 trả lời đánh giá: (1) giữ trần **2 lane nặng**; (2) làm luôn A-series; (3) có, nói rõ hơn; (4) có; (5) chưa;
  "nên kiểm thêm các hooks".
- ~11:00 Jira: **cập nhật mỗi ngày + một báo cáo tổng hợp tuần**; dùng **agenda chủ doanh nghiệp**; **mỗi tuần một trang
  quyết định, bắt đầu thứ Sáu 12/12**. "Chạy thử hook kiểm tra kỹ đi".
- ~11:30 B1: tech lead tạo token GitHub chỉ đọc cho shell agent, tắt auto mode, duyệt và tự chạy script tách AWS config.
- ~12:00 **duyệt lượt xoá thật đầu tiên của CRM**; hỏi thời hạn và tính pháp lý → đồng ý **thùng rác 30 ngày** (sàn 7);
  tự đặt 3 setting (dry run Off, đại lý mới 30, ngắn nhất 7).
- ~12:30 AA-1398 "Tạo, ưu tiên High"; AA-704 nhận cả 5 đề xuất; PR-37 ↔ AA-1390.
- ~12:40 AA-1399 "Tạo, High, làm ngay".
- ~15:00 "còn sớm, kéo thêm việc" → kéo AA-1363 (High).
- ~18:00 máy nóng, RAM căng → không mở lane mới, AA-1365 sang S311.
- ~21:15 duyệt đăng 4 comment Jira; **giữ lượt xoá 7 ngày đêm nay**.

## Thay đổi Codebase (theo issue)

- **AA-1209 (hook, ops epic):** kiểm thử hook 817 ca (`docs/audits/2026-12-10-S310-hooks-test/`); đợt 1 root #1230–#1233
  (wrapper fail-closed qua stdin, UAT-1, MCP deny-by-default, trần 2 lane nặng); đợt 2 sau review độc lập: root #1239
  (override chỉ cho đúng một lệnh, OVR-1, subagent không có override, ECS bypass → ask, agent_id rỗng = subagent), #1240
  (regex subagent: dạng gập/bỏ ngoặc, alias, send-pack, `--target production`, rc file), #1241 (shell guard: script Python
  chỉ tính merge khi spawn process, bỏ quét bậc hai, RAM-1 `--co`, KIT-1 sau `cd`, stdin script, `-var`). Replay 34.864
  lệnh: không chặn nhầm mới. Kiểm tại chỗ 7/7. Root #1236 dọn backlog (1.058 → 281 dòng, waiting 65 → 9) + 37 lesson trỏ
  guard; #1237 lint lessons chỉ nhận pending còn mở.
- **AA-1272 (drill runbook lõi):** DRL-01 rollback ECS (174/156 s), DRL-02 PITR (RTO 17′16″, 491/491 bảng), DRL-03 DB
  Migrate, DRL-05 đổi mật khẩu `db_migrator` (4′50″), DRL-06 sự cố giả (khai báo < 1′). Root #1235, #1238: rollback-ecs,
  restore-rds-pitr, db-migrate, secret-rotation → active; secrets register cập nhật.
- **AA-1230 / AA-1240 / AA-1241 / AA-1248 / AA-1237 / AA-1236 / AA-1242 / AA-1229 / AA-1235 (UI kit):** đợt kit hoàn
  tất; Partner #519/#523/#529 (tên nút khớp chữ, TourCard), CIS #1875/#1876, Booking #461/#464/#465 (một kiểu duyệt giá,
  price list versions và dòng nháp policy vào band).
- **AA-1397 → AA-1399 (tài khoản thành viên):** Partner #524/#525/#528 + Infra #1194 (đổi mật khẩu, quên mật khẩu, reset
  authenticator); AA-1399: Infra #1195 (trigger post-confirmation), crm-102 `crm.session_revocation`, Partner #533 (401
  `session_revoked`, `prompt=login`, hỗ trợ thành viên đã bị gỡ, trang mời nêu đại lý + vai trò), root #1244.
- **AA-1396 / AA-1398 (CRM retention):** Partner #517 (dừng khi > 2× lượt trước, crm-099); review pháp lý thùng rác
  (`docs/audits/2026-12-10-S310-crm-retention-review/`, root #1234: 30 ngày); AA-1398: crm-100 (chặn xoá chứng từ kế toán
  mọi ngữ cảnh trừ xoá đại lý lúc offboarding, guard TRUNCATE, digest bản xuất), crm-101 (xoá khách của chuyến đã đóng, xoá
  nội dung cấp chuyến, niêm phong tên người mua), crm-103 (setting `crm.retention.accounting_years`), Partner #531/#532,
  root #1243. Hai vòng review độc lập (1 lỗi chặn + 3 major đã sửa).
- **AA-1363 (cổng trước chuyến đi):** bk-094 (reconfirmed_at, view `v_trip_case_supply_blockers`, guard pre_departure +
  on_trip, 2 tham số), Booking #466/#467, Infra #1196 (allowlist PII), root #1245.
- **AA-1011 (lịch CRM):** Partner #516 + #530 (Cài đặt › Lịch của bạn, kiểm scope lúc connect), root #1242.
- **AA-842, AA-1282, AA-1299:** đóng đầu phiên (tracing bật, sweep docs, đo UX).

## Thay đổi Hạ tầng

Terraform Apply 48495443992 (6/10/0). Migration Dev: bk-094 (DB Migrate 48525257522), crm-100/101/102 (Infra copy
#1198–#1200, Migration Apply), crm-103 (DB Migrate 48549502951). DRL-02 tạo rồi xoá bản copy PITR. DRL-05 đổi secret
`aa-cis/dev/db-migrator`. Infra #1191 (GuardDuty bỏ qua additional_configuration). B1: token GitHub chỉ đọc cho shell agent
(`GH_TOKEN` khi `CLAUDECODE=1`), helper `store` gỡ, AWS config tách profile cũ (tech lead chạy).

## Bằng chứng verify

Comment Linear của từng issue (mẫu "Done-evidence:"); `done_audit` đã bổ sung đủ. Kiểm live: axe 45 trang CRM + 21 trang
studio × 2 khổ × 2 vai (0 label-in-name); drill giá Booking đề xuất → từ chối trong band; 3/3 Done-when AA-1363 qua ECS exec
chỉ đọc; lịch CRM 2 vai ALL PASS; AA-1398 từ chối `has_money` + đếm 0 chứng từ trong mục đến hạn (64 đại lý).

## Jira

Đã đăng (duyệt 21:15): PR-42 #10817, PR-38 #10818, PR-44 #10819, PR-41 #10820. Báo cáo tuần PR-20 + trang quyết định +
agenda chủ DN: thứ Sáu 12/12 (`docs/audits/2026-12-10-S310-session/decision-page-items.md` có 5 mục sẵn).

## Còn lại

- **AA-1398** (In Review): ảnh từ chối xoá nhà cung cấp có hoá đơn và dòng booking có hoá đơn (cần tạo dữ liệu qua web);
  kế toán/luật sư xác nhận 5/10 năm trước Go-real.
- **AA-1399** (In Review): test hai trình duyệt bị chặn bởi đại lý giả "Sen Vàng" hết chỗ (gói core 3, đang 7) → giải
  phóng một chỗ (không đụng danh tính E2E A/B) rồi chạy lại.
- **AA-1268:** đọc kết quả lượt `crm_lifecycle` 19:00 UTC; migration đổi `trash_days` hàng cũ 7 → 30 + default cột.
- **AA-1272:** DRL-04 (11/12, MFA tech lead), DRL-07 (15/12).
- **AA-1365:** lane l19 soạn sẵn (`.tmp-session/S310/l19-args.json`).
- Booking: route voucher phía đại lý giữ contract 1.22 (200 + waiting_for); booking cấp departure chưa vào kiểm T-7.
- Upload lên claude.ai các zip skill đổi trong S309–S310 (bản nạp còn ghi 9 service, repo đã đúng 8).

## Lưu ý kỹ thuật cho phiên sau

- PR migration-only chỉ chứa file contract; bảng `crm` mới không có dòng theo đại lý vẫn là contract (cần RLS mới là
  expand); seed setting đi cùng code đọc nó (crm-099/103). Chạy `migration_preflight.py --infra-tools` + classify ở máy.
- ship_wave push sau merge main có trần 900 s; Booking pre-push đầy đủ ~20 phút → push tay khi timeout.
- Script ECS exec phải qua PII guard: không đọc `start_date`, `title`…; ghi script và chạy ở hai lệnh Bash riêng.
- GitHub 503 thoáng qua làm Migration Sync đỏ → `gh run rerun` qua as-app rồi chạy lại chuỗi apply.
- Phiên SSO: cổng ~8 giờ; quyền AA-Admin `PT1H` CLI tự gia hạn (đề xuất 12 giờ trên trang quyết định).
