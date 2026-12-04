# S304 — 04/12/2026: họp chủ doanh nghiệp, giá cuối + cọc theo DMC, đóng loạt In Review, MFA admin

- **Tác nhân:** Claude Code (VSCode/WSL, Ultracode), 04/12 06:3x → ~18:30 +07.
- **Trạng thái kiểm cuối phiên:** `docs/audits/2026-12-04-S304-session/state-snapshot.md`.
- **Checklist sống:** `.tmp-session/S304-checklist.md` (tab Phiên của tracker).

## Quyết định của Nghiệp (theo giờ)

- 06:4x "Ok" danh sách 13 việc; ~07:00 "Tự làm hết đi báo kết quả đầy đủ" (bước tay làm bằng tài khoản E2E khi được).
- ~08:10 OC-050 mở cửa sổ WP thử; AA-1265 xoá snapshot db-migrate-296; AA-1360 cho tour Southern Laos bán; DNS
  adventure.asia: anh không có quyền quản trị.
- ~08:30 tạo GitHub PAT (read-only, mọi repo) + làm mới Notion token → em cài, thử, ghi sổ secret (AA-1183).
- ~11:25 AA-1004: chuyển acc2 Transitional → NonProd **sau họp** (đã làm); tạo profile aa365-sso.
- Sau họp (15:4x): AA chỉ bán tour **FIT**; CRM tự xây từ đầu.
- Họp chị Thư 14:00–15:34: 32 mục (chi tiết `meeting-decisions.md`): **D4b = C** (DMC đổi giá → áp ngay, báo đại lý cả
  tăng lẫn giảm), **D4c = hạn cọc theo DMC** áp lại cho đại lý, D4a A+C (lọc thông tin khách, tự gửi mọi DMC), D6/D7 ảnh
  khớp theo SKU, D10 chị cài authenticator trong buổi, D12/D13 gửi template, D16 hộp thư theo vai, Jev còn 11 USD.
- ~17:2x "Đã duyệt xong" trang đề xuất sau họp → tạo 11 issue AA-1375…AA-1385.
- ~18:10 giữ nháp Jira sang S305; cho phép push `--force-with-lease`; bật MFA admin (chị Thư đã cài authenticator).

## Done (bằng chứng live, comment Done-evidence trên Linear)

| Issue | Kết quả |
|---|---|
| AA-1374 | Infra #1127, apply local 2 bước: inline 10.015 → 3.255 ký tự, 153 = 153 atom, simulate allowed |
| AA-1050 | Done-with-scope: 23 ca gán nhãn (0 USD), shadow đúng 16/23 = 70 % < 80 % → không enforce |
| AA-1360 | Tour Southern Laos sellable, báo giá 2 khách net 1.800 USD, đúng 1 yêu cầu NCC (SR-000015, đã rút) |
| AA-1369 | Cảnh báo double dinner ở Booking (TC-000048) và CRM (sau Partner #471: CRM đọc sai vỏ `quote`) |
| AA-1372 | Cache TripPlanner sửa (root #1139, TP #335, CIS #1811): bật lại duyệt → trang 404 sau 6 s (trước 78+ phút) |
| AA-1373 | Done-with-scope: tech lead reset sign-in 09:11, audit `staff.security.reset_by_admin`; chưa thử bước đăng ký lại |
| AA-1370 | Bật thu phí 409,50 USD → tắt về 0,00 (maker E2E, checker tech lead), 0 đại lý past_due |
| AA-1183 | 2 token MCP đổi (PAT org read-only, Notion), sổ secret cập nhật |
| OC-050 | Đăng thử WP, verify PASS 32/0, gỡ bài; cửa sổ đóng (Infra #1132, root #1137) |

Sửa phụ: CIS #1812 dompurify 3.5.0 (GHSA-hrxw-jjj6-2g2j chặn mọi PR CIS); Booking admin deploy lại (:116 kẹt vì secret WP
đã gỡ → :119); quy định mật khẩu hiển thị rõ + lỗi rõ trên trang Security (Infra #1134 cho API đọc policy pool); root
#1143 runbook trang thương mại (EN + VI, app thứ 6); kit axe ratchet CIS #1815 (AA-1201, ReDoS-safe), TP #337.

## Đang dở → S305

- **AA-1359 (D4b = C)**: lane l1 làm lại xong, kiểm local xanh; đã push Booking #403 (bk-083) / #404, Partner #473
  (crm-094) / #474, root #1138 (force-with-lease sau khi anh cho phép); body PR cập nhật. **Chưa có** điều khoản "tăng
  > 8 % (chỉnh được) thì đại lý huỷ miễn phí" của trang đề xuất → thêm trước khi ship. Ship: root #1138 → bk-083 +
  crm-094 → Migration Apply → #404 + #474.
- **AA-1361 (D4c)**: lane l2 xong: điều khoản cọc lấy từ hợp đồng DMC (bk-060 có sẵn cột), chặt nhất khi nhiều DMC,
  mặc định AA 3 ngày làm việc; bk-084 thêm `agency_invoice.terms_basis`. PR: Booking #407 (bk-084, đỏ preflight tới khi
  bk-083 lên main), #405, root #1141. Ship sau bk-083 (một batch Migration Apply 083–084).
- **AA-1111 MFA admin**: mọi admin thật đã có TOTP (tech lead 03/12, chủ DN 14:55 hôm nay, break-glass); switch CRM đã
  bật từ trước (log: chủ DN refused ×3 rồi satisfied); E2E owner đã đề xuất bật CIS (`cis.platform.admin_mfa_required`
  v1) và Booking (`staff_admin_mfa_required` v2) → **chờ tech lead Approve**, rồi kiểm log, merge Infra #935 (staff
  host ra khỏi geo rule; đã merge main, 27 test xanh) + Terraform Apply.
- **Phát hiện cuối phiên (AA-1004):** SCP 3 (vùng) gắn khi chuyển acc2 sang NonProd chặn rule EventBridge us-east-2
  (chuyển tiếp đăng nhập root) → mọi CI Terraform Plan của aa365 đỏ từ chiều 04/12. Sửa: Infra #1135 (chỉ các action
  rule/target EventBridge ở us-east-2, mọi service khác vẫn chặn; test guard mới; review độc lập: ship). Apply qua
  `terraform-apply.yml root=management` (tech lead duyệt môi trường `org`), rồi chạy lại plan Infra #935.
- **AA-1201**: Kit Sync bot PR (Booking #406, Partner #475, TP #338) + 3 PR axe app; chuỗi Web Vitals CIS #1816
  (mig 522) → copy Infra → apply → #1817 → Kit Sync → 3 PR app.
- **Kiểm theo mốc**: OC-084 (4 secret e2e-tenant còn trong AWS lúc 17:35 dù hết hạn 17:26), AA-1265 snapshot 296 (05/12),
  AA-1185 báo cáo DMARC đầu tiên (≥ 05/12), AA-1004 anomaly monitor (≥ 08/12).
- AA-790 trả về (TL-11 + đo rubric cần gọi trả phí).
- 11 issue mới (Backlog): AA-1375/1376/1377 Review Queue theo ngày (sửa tại chỗ, Publish to Master không chạy lại AI),
  AA-1378–1382 nhập giá DMC dễ hơn, AA-1383 không gửi danh tính khách cho DMC, AA-1384 hộp thư theo vai, AA-1385 axe
  cho trang thương mại.

## Jira

Chưa đăng: 3 nháp (PR-32 giá ra mắt, PR-33 quy trình B2B, PR-20 sáu app) giữ sang S305 theo lời tech lead
(`docs/audits/2026-12-04-S304-session/jira-drafts.md`).

## Artifact

- Trang họp: https://claude.ai/artifact/GFUpbZYPJjyjGNrWxeZV4e (32 quyết định trong database `meeting0412`).
- Trang đề xuất sau họp: https://claude.ai/artifact/RXqzPuPGGL2VfYJKiPpqoS (nguồn `advisory/`).

## Lưu ý kỹ thuật

- Comment bằng chứng Done phải mở đầu đúng `Done-evidence:` / `Done-with-scope:` và nhắc từng gạch Done-when
  (`done_audit.py`), đã ghi vào lessons.
- Lane đã rebase nhánh PR thì điều phối cần `--force-with-lease` (auto mode chặn tới khi tech lead cho); brief lane nên
  merge origin/main thay vì rebase.
- Secret Manager hết cửa sổ khôi phục vẫn còn vài giờ: kiểm "đã mất" ở phiên sau.
- `tools/catalogue/surface.py` chỉ đọc `policy_params.py`, bỏ sót module tách `policy_params_*.py` (lane l2 phát hiện):
  cần sửa tool.
