# S308 — 08/12/2026: giao diện theo vai trò (Today), vai trò Content + B2B desk, hộp thư theo vai trò, B2B 1 khách, container chỉ đọc

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 08/12 ~06:15 → ~21:15 +07; đổi tài khoản Claude vài lần khi chạm trần, lane
resume từ cache). Số liệu cuối phiên: `docs/audits/2026-12-08-S308-session/state-snapshot.md`. 84+ PR merge trên 6 repo.

## Trạng thái

Phiên dài (06:15 → 21:15). 14 việc chốt đầu phiên + Sentry, rồi lane tư vấn giao diện theo vai trò (Nghiệp yêu cầu ~07:15),
rồi đợt 2 "kéo thêm việc làm đến 21h". Không wave, không cờ nào để BẬT. Việc còn dở có lý do ghi rõ bên dưới.

## Quyết định của Nghiệp (theo giờ)

- ~06:20 mỗi đầu phiên kiểm Jira (PR/KAN/CON) tìm việc mới chị Thư giao → đã thêm vào skill `aa-session` + memory.
- ~06:45 "ok hết list việc" (14 việc + kiểm Sentry) → tạo AA-1388.
- ~07:15 mở lane tư vấn giao diện làm việc theo vai trò, artifact xem trước, vài mẫu chọn rồi mới build.
- ~09:20 chốt 6 câu: D5 = phương án A "Today inbox" + ý ghép B/C; trang chủ của chủ doanh nghiệp = Booking /today; đếm chéo
  app làm đủ, review bảo mật kỹ để không lộ giữa các app; vai content mở Photos / Place cards / Places với định nghĩa vai rõ;
  GIỮ ADR 0019 d7 (đại lý luôn thấy nội dung tour + giá AA; CRM là công cụ bán, TripPlanner là kênh); tư vấn kỹ preset nhân
  viên. Thêm: trang tiếng Việt giải thích vai trò từng app, đánh giá ảnh hưởng ~215 trang, đồng bộ issue UI với master plan,
  màu sắc nhạt → đề xuất hướng mới.
- ~11:10 "Duyệt hết theo đề xuất" (màu A+, giá net mặc định bật cho trợ lý/viewer đại lý, đếm chéo Phase A trên Dev ngay +
  Phase B trước prod, preset "Content + B2B desk", 7 issue mới AA-1389…1395, huỷ AA-1231). Đội thật chỉ 3 người: tech lead kiêm
  admin; chủ doanh nghiệp duyệt giá + nội dung tour; một nhân viên viết tour/content + chăm sóc B2B booking.
- ~11:45 "ok làm theo đề xuất": duyệt 2 người khi đăng nội dung tour; vai Booking của bàn B2B không có bill.read. "Kéo thêm
  việc về làm đến 21h".
- ~14:35 dọn ổ C/D (D đầy làm máy dừng), kiểm OOM.
- ~20:25 Jira: đăng 4 comment (PR-35, PR-33, PR-26, PR-22), hoãn PR-34, bỏ nháp KAN-96; hỏi PR-22 đã có SKU chưa và CON.

## Done (bằng chứng live, comment trên Linear)

- **AA-1384** hộp thư theo vai trò: Cognito Reply-To (Infra #1162), CIS #1846 (529/530), CRM #498 (crm-096), Booking #436 —
  mail hệ thống trả lời về admin@ / sales@ / info@ theo vai; đổi được ở Platform › Settings. Chưa kiểm một e-mail thật (Jira
  PR-34 hoãn tới khi kiểm).
- **PR-35 mục 1** báo giá 1 khách: root #1186/#1191 (hợp đồng booking.b2b.v1 1.21–1.22), Booking #435/#438, Partner #495/#497.
- **AA-1361** hoá đơn trọn gói booking còn 20 ngày: diễn tập b2b20261208-1 **35/35**, AAT-2026-000014 (5.205,21 USD, phát hành
  08/12, hạn 11/12, đi 28/12), lệnh chi bị chặn khi đại lý chưa trả đủ (root #1187 fixture).
- **AA-1275** đóng tự đăng ký pool EXTERNAL (Infra #1163, dry run 10 user).
- **AA-1322** Inbox bàn B2B + Agency bookings (Booking #439, bk-091 #441).
- **AA-1341** 19 ngưỡng CRM thành setting (Partner #500, crm-097; CIS #1841; root #1189).
- **AA-1388** memo tự làm CRM vs Salesforce vs HubSpot (root #1185) → trả lời PR-35 mục 2.
- **Kiểm UI live** 2 lượt (Playwright, chỉ đọc): 10/10 PASS (`.tmp-session/S308/live-ui*/`, ảnh chính trong audit).
- **Sentry**: 7 lỗi dev → resolve (3 đã sửa trên main, CIS #1839, 3 lỗi 503 tạm).
- **Định kỳ**: Dependabot (root #1184, CIS #1836/#1837, Booking #434, TP #353, Partner #493, Infra #1159); OpenAI direct 4,29/10 USD
  (3,81 là lượt adhoc 01–02/12); OC-028 giữ hẹn 14/12.

## Ship, còn thiếu một phần bằng chứng

- **AA-1393** vai Content + B2B desk (CIS #1852 mig 532 + #1853, Booking #444 bk-092; 4 vòng review bảo mật, vòng 4 approve):
  live, preset có trên Dev (0 người giữ). Còn: tech lead "View as" preset rồi gán cho tài khoản nhân viên; quyết khoá admin thứ ba
  (1 admin không đăng nhập 30 ngày). Cổng axe post-deploy đỏ vì vai content mở thêm Photos/Place cards → CIS #1859 sửa topbar +
  Photos, baseline thu nhỏ bằng tool.
- **AA-1254** CIS Today (#1849 mig 531, #1850, #1858): live, kiểm trình duyệt PASS; lần deploy admin đầu tự rollback vì smoke
  AA-656 đọc redirect `/admin/my-work` là trang vào được (không lộ gì) → #1858 bỏ đường cũ khỏi PAGE_RULES. Còn: script hành
  trình T1 (3 click).
- **AA-1394** Booking Today + Today của chủ doanh nghiệp (Booking #442, root #1198; kit #446): live, PASS; tràn tiền ở 390 px →
  Booking #448.
- **AA-1391 / AA-1234** màu A+ + NeedsYouNow/KpiTile v2 (CIS #1847/#1848/#1855, kit sync Booking #440/#446, Partner #499/#502/#504,
  TP #357): CIS dùng đủ; CRM /pipeline và TripPlanner home chưa dùng token elevation mới.
- **AA-1392** trang vai trò EN + `.vi.md` (root #1195): live trong `/admin/docs` (EN/VI); còn link từ các trang Today.
- **AA-1367** ảnh theo SKU + Import sheet (CIS #1842/#1843, mig 528): hệ thống xong; dữ liệu chưa: 6/918 tour có SKU, 0/211 thư
  mục đổi tên (CON-42 giao nhân viên content 07/12, chưa comment).
- **AA-1389** đếm chéo Phase A: root #1199, Infra #1176, Booking #447 (bk-093) + #445, CRM #503 (crm-098), CIS #1854 (534) — tất cả live; chưa gọi endpoint có token.
- **AA-1368** Review Queue người duyệt + hạn: CIS #1856 (533 applied); #1851 qua 3 vòng sửa + review (vòng bell scope approve) nhưng merge queue đỏ vì xung đột ngữ nghĩa với #1854 (ô `review_assigned_to_me` chưa có trong registry đếm chéo) → S309.
- **AA-1276** ASVS L1: root #1188 (tự đánh giá + ADR 0006f Proposed), Infra #1164, Partner #496 (đổi mật khẩu step-up, chặn mật
  khẩu phổ biến, scrypt; kiểm trình duyệt PASS). Chờ tech lead: chấp nhận ADR 0006f, chọn cách V6.2.4.
- **AA-1173** container chỉ đọc bước 1–5 live cho 8/9 workload (Infra #1160/#1161/#1165/#1166, TP #356), 0 dòng EROFS; còn bước 6
  (DB Migrate) sau khi mọi migration của phiên đã áp.
- **AA-1209** CIS #1844/#1845 (527) đọc chi phí từ rollup; dò 17/09: SHORT=1, STALE=0 → không cần sửa; còn đo tốc độ sau lượt
  rollup đầu.

## Lane tư vấn giao diện theo vai trò

Kiểm kê 5 app (~215 trang) → danh mục vai trò → 3 phương án (A "Today inbox", B, C) → 3 giám khảo (A 8,3 / B 6,5 / C 5,5) →
canvas 4 trang 13 artboard + trang tiếng Việt (artifact, link trong `docs/artifacts/registry.json`); ADR 0025 (root #1192, review
bảo mật 4 blocker đã sửa); memo `docs/audits/2026-12-08-S308-session/role-ux/`.

## Thay đổi hạ tầng

- Terraform: Infra #1160/#1161/#1165/#1166 (root filesystem chỉ đọc), #1162 (Reply-To Cognito), #1163 (đóng sign-up EXTERNAL),
  #1164 (scope self-service), #1176 (API GW `/workqueue/v1/counts` + throttle riêng).
- Migration: CIS 527–534, bk-090–093, crm-096–098 (copy Infra #1167–#1181, xem snapshot cái nào đã áp).
- Ổ đĩa: D đầy (vhdx 247 GB) làm máy dừng, không OOM; dọn cache uv/npm + 33 worktree (205 → 165 GB bên trong). Thu nhỏ vhdx:
  tech lead làm sau chốt phiên (fstrim → wsl --shutdown → diskpart compact).

## Jira

Đăng 08/12 ~20:30 (tech lead duyệt): PR-35 (10802), PR-33 (10803, 2 ảnh), PR-26 (10804, 1 ảnh), PR-22 (10805, 2 ảnh). Hoãn
PR-34 (chưa kiểm e-mail thật). KAN-96 (10806, link các app) đăng sau khi tech lead duyệt lại. Chi tiết: `docs/audits/2026-12-08-S308-session/jira-drafts.md`.

## Bài học (đã chuyển vào skill/aa-lessons)

node_modules không symlink trong worktree lane; push nhánh migration xếp chồng từ đúng worktree; giao số migration sau khi lane
xong; vhdx WSL chỉ phình; kit-sync chỉ sau khi kit fix lên CIS main và luôn `--ref`; review vai trò theo đường dữ liệu; gitleaks quét
từng commit (không dùng chú thích cho phép inline của gitleaks mới); sửa route/docstring CIS → sinh lại openapi.json; merge queue bắt xung đột ngữ nghĩa;
đường dẫn chỉ còn redirect rời PAGE_RULES; migration seed setting CIS tách được (module tên key).

## Việc đầu phiên sau (S309)

1. CIS #1851: quyết ô `review_assigned_to_me` trong registry `workqueue.counts.v1` (thêm vào contract + root registry, hay loại ô theo-người khỏi đếm chéo) → sửa, review, ship.
2. Tech lead: View as preset Content + B2B desk → gán; admin thứ ba; ADR 0006f + V6.2.4; thu nhỏ vhdx.
3. AA-1389 gọi endpoint đếm có token; AA-1173 bước 6; Booking #449 kiểm mobile.
4. Bằng chứng còn lại: AA-1254 (T1), AA-1394, AA-1392 (link Today), AA-1391 (thẻ CRM/TP), AA-1229 (đỏ→xanh), AA-1384 (e-mail thật → PR-34).

Chi tiết: `docs/backlog/README.md`.
