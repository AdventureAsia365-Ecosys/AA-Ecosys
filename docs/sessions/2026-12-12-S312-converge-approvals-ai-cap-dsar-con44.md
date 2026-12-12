# S312 — 12/12/2026: hội tụ WIP (10 issue Done), hiển thị ai duyệt + Send for approval, trần chi AI S1, duyệt gộp giá, CRM quên mật khẩu, DSAR drill, CON-44 ảnh + nội dung tour

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 12/12 ~11:55 → ~21:00 +07; thứ Bảy; ~16:40 ba lane chết vì giới hạn 5 giờ của subagent (nối lại bằng resumeFromRunId); tech lead tắt auto mode ~17:50 để agent chạy script secret E2E bằng gh của anh). Số liệu cuối phiên: `docs/audits/2026-12-12-S312-session/state-snapshot.md` (chụp ~13:51 UTC). **28 PR merge** trên 6 repo (gốc 7, CIS 7, Partner 5, Infra 5, Booking 3, TripPlanner 1). **9 issue Done**, 3 issue mới (AA-1413, AA-1414, AA-1415).

## Trạng thái kiểm cuối phiên

Không wave. Cuối phiên ECS 8/8 COMPLETED, CIS api/worker cùng 1a4b5374, schema CIS 540 / bk-097 / crm-106. shared.job và booking.job rảnh, crm.job 3 job lịch định kỳ. Lane l10 (AA-1413) còn chạy, chưa có PR.

- ECS: CIS api `:1399` / worker `:968` / admin `:196` cùng `dev-1a4b5374`; Booking api `:243` / admin `:166` `3979e7a4`; CRM api `:280` / web `:285` `f7fd4061`; TripPlanner web `:69` `efcb461b`.
- Migration: CIS 540, bk-097, crm-106, tp-037.
- Bảng job: shared.job 0, booking.job 0, crm.job 3 (lịch định kỳ).
- PR mở: chỉ PR bot/release (gốc #1190, CIS #1881/#1860, Booking #478, Partner #550).

**Cố ý để BẬT:** `crm.retention.audit_dry_run` giữ bật (tech lead 12/12, tới khi có ứng viên đầu tiên); `cis.content.s1.custom_role_auto_publish` = shadow (CIS 538); 24 dòng Review Queue thường hạn 31/12 (tech lead dời 12/12).

## Quyết định của Nghiệp (theo giờ)

- ~12:20 "ok làm hết" 13 mục; kéo AA-1400/1402/1406/1410 lên S312.
- ~13:20 Quy tắc mới: cuối mỗi lượt báo cáo 2 phần "Đã xong / Cần anh duyệt" cho Claude Duet.
- ~13:20 Duyệt cả 5 mặc định: thẻ CIS Delivery (AA-1273); giữ `crm.retention.audit_dry_run`; chạy DSAR drill; GL-18/19 vào agenda thứ Sáu; dời hạn 24 dòng Review Queue sang 31/12.
- ~13:45 Cho phép ignore Sentry AA-CIS-API-1V (một lần lúc deploy).
- ~17:50 Tắt auto mode, cho agent tự chạy script đặt secret E2E bằng gh của anh.
- ~18:05 Chốt phiên 20:15 → "cứ làm còn l6 rồi chốt ngày".
- ~18:40 Quy tắc mới: mỗi ngày quét mọi issue Jira đang mở (của anh và người khác); cập nhật liên quan việc hệ thống thì báo kèm đề xuất.
- ~19:00 CON-44: không đề xuất kiểu quy trình (đổi SKU, chuyển Drive, soạn comment cho Trang); việc là kỹ thuật: đổ đủ dữ liệu, không code cứng, đọc cả nội dung Excel.
- ~20:10 "Làm hết đầy đủ", có phương án scale-up / thêm nước → tạo AA-1413/1414/1415.

## Kết quả chính (theo issue)

- **AA-1412 / AA-1405 (Booking):** cảnh báo huỷ làm AA trả phí NCC (TC-000059, −216 USD, ô = list 1) và ô "Decided by rules" N=2 kiểm live; Done.
- **AA-1400 (Booking):** Review sheet duyệt gộp phiên bản giá (#477 3979e7a4, root #1269): batch 3, maker 403, highlighted 409, stale sha 409, rút lại về giá cũ; kiểm live đạt, Done khi PR chốt (bằng chứng) merge.
- **AA-1401 / AA-1407 / AA-1404 / AA-1409 (CIS duyệt):** #1880 Replace/Update chờ người duyệt (probe rollback: writer 403×2); #1882 hiển thị ai duyệt thay nút bị từ chối, sửa bug Approve của AA-1404; root #1271/#1272. AA-1401/1404/1409 Done; AA-1407 còn PR 2 (đã ship #1885, chờ kiểm live).
- **AA-1406 / AA-1410 (CIS Today + AI):** #1883 trần chi AI S1 (538) kiểm live; #1885 Send for approval + Today (540) + registry 4 repo; #1886 duyệt gộp "lẽ ra đã đăng" + dòng trần S1; kiểm live phần UI ở S313.
- **AA-1276 (CRM):** #547 Quên mật khẩu riêng + lời mời không mật khẩu Cognito (crm-106), CodeQL sửa không dismiss; #552/#553 sửa e2e; run 48969867725 xanh (invite→active 11 s, reset signed_in); Done.
- **AA-1273 / AA-1272 / AA-1268 (Ops/data):** thẻ Delivery tỷ lệ đỏ không do code (#1884, 539) + demo quarantine (#548 không merge); runbook lõi Done; retention + DSAR drill DRY RUN (Infra #1212, DB Migrate 48942608261, CIS job 135c9034) → GL-20 met (root #1271).
- **AA-1413 / AA-1414 / AA-1415 (CON-44):** kiểm kê đủ 12 thư mục (5.942 ảnh, 2.588 khác nhau, 27 sheet; 2.710 ảnh chưa vào) + nội dung tour (618 tour, 137 chưa có trong CIS, 11 tour Trung Quốc trong danh sách xoá vẫn bán, mất trường mùa đi) → 3 issue mới; lane l10 AA-1413 đang chạy.

## Thay đổi Hạ tầng

- DB Migrate run-script 48942608261 (DSAR lookup, read-only).
- Migration Apply cis/538, cis/539, cis/540, crm/106.

## Bằng chứng verify

- Comment Linear từng issue; `docs/audits/2026-12-12-S312-session/` (aa-xxxx, dsar-drill, con44, state-snapshot).

## Jira

Chờ — PR-41 (nháp chờ tech lead duyệt), PR-42 (nháp chờ tech lead duyệt), PR-37 (nháp chờ tech lead duyệt), PR-38 (nháp chờ tech lead duyệt).
Nháp `docs/audits/2026-12-12-S312-session/jira-drafts.md`, chờ tech lead duyệt. Không có báo cáo tuần (thứ Bảy).

## Còn lại

- **AA-1400** (In Review): Done khi PR chốt S312 (bằng chứng aa-1400/) merge.
- **AA-1407** (In Review): PR 2 (Send for review) đã ship trong #1885; kiểm live View-as writer + owner.
- **AA-1406** (In Review): #1885 (540) đã lên Dev; kiểm live ô "Sent for your approval", trang to-publish.
- **AA-1410** (In Progress): #1886 đã lên Dev; kiểm live + sửa 2 lỗi UI (tiêu đề hướng dẫn công tắc bị đảo; dialog cho tự duyệt khi nới).
- **AA-1413** (In Progress): lane l10 (wf_3bdb80ee-6c9) đang chạy: registry nguồn Drive + đọc hết cây, migration 541.
- **AA-1411** (In Review): chờ tech lead kiểm tay link DMC.
- **AA-1117** (In Review): chờ chủ doanh nghiệp chốt GL-18/19 (agenda thứ Sáu).

## Việc cần làm đầu phiên sau (S313)

1. **AA-1413:** nhận kết quả lane l10, ship (cis/541), nạp 19 nguồn, đồng bộ Pakistan/Thailand thử, so số với kiểm kê.
2. **AA-1406:** kiểm live #1885/#1886 (AA-1406, AA-1407 PR 2, AA-1410 UI) rồi Done; sửa 2 lỗi UI AA-1410.
3. **AA-1414:** lane ghép theo điểm + hàng chờ (sau AA-1413); AA-1415 đọc mọi tab + đối chiếu (137 tour thiếu, 11 tour cần xoá).
4. **AA-1402:** mẫu kiểm tuần thay ô 4.858 thẻ (chưa bắt đầu).
5. OC-001 rà pg_stat_statements W51 (đến hạn 14/12) + OC-002 release PR tuần.

## Lưu ý kỹ thuật cho phiên sau

- Visual merge-group bắt lỗi trang public mới mà check PR không chạy: dispatch Visual trên nhánh trước khi ship.
- Runbook dùng x-admin-secret + x-admin-role đã chết (staff_header_trust_disabled); DRY RUN CIS enqueue trong container.
- Không runtime role nào đọc `tripplanner.*`: lookup DSAR phải là run-script Infra đã review.
- Body PR chỉ được nhắc mã AA- trên dòng Refs (pr-title.yml đỏ 2 lần).

<!-- generated by tools/session/close_outputs.py from .tmp-session/S312-session.json; edit the record and run the tool again -->
