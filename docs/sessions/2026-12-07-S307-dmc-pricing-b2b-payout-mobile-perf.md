# S307 — 07/12/2026: giá DMC theo gói, cổng chi trả B2B, giữ giá 48 giờ, CRM mobile Phase 0, tối ưu DB W50

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 07/12 ~06:25 → ~11:50 +07; tài khoản Claude đổi 2 lần vì chạm trần 5 giờ,
lane resume từ cache không mất việc). Số liệu cuối phiên: `docs/audits/2026-12-07-S307-session/state-snapshot.md`.

## Trạng thái

Phiên ngắn (tạm ngừng 14:00 vì Nghiệp đi công việc). 14 việc chốt đầu phiên: phần lớn đã ship + verify live; còn lại có lý do
ghi rõ bên dưới. Không wave, không cờ nào để BẬT.

## Quyết định của Nghiệp (theo giờ)

- ~06:40 chốt danh sách 14 việc, "làm luôn".
- ~08:15 OC-100: bỏ hoá đơn tháng 11 của TrueIDC (hoá đơn gửi chị Thư, bộ phận tài chính), chốt luôn theo số hệ thống; tháng
  sau tự theo dõi từ hệ thống. Hỏi tư vấn anomaly monitor (OC-028) → đã giải thích, dời kiểm 14/12.
- ~08:30 tạm ngừng phiên lúc 14:00.
- ~09:40 đăng nhập lại SSO acc2.
- ~10:05 "ok publish": checker E2E publish hợp đồng SYNTHETIC của AA-1380; ~11:20 "ok publish, duyệt lúc nãy rồi mà" cho
  AA-1381.
- ~10:10 "ok áp patch": bản vá ElastiCache `elasticache-dec-patch-update-202612` cho cache CIS Dev.
- ~11:35 duyệt 5 nháp Jira kèm chỉnh: PR-20 chỉ báo việc đã làm và sắp làm (bỏ ba dòng go-live, bảng việc chờ chủ DN, việc
  của tech lead, rủi ro); các comment khác không nhắc việc chưa làm.

## Done (bằng chứng live, comment trên Linear)

- **Dòng đỏ TripPlanner** (gắn AA-1201): Visual đỏ 17 giờ vì bảng lọc mở sẵn che marker Day 1 → map engine chừa phần bị che
  (`framePadding`, `data-map-overlay-top`), TP #350; Deploy Web Dev run 47718594187 xanh cả Visual.
- **AA-1362** cổng chi trả: Generate tạo booking DMC cho tour định giá tay (Booking #426), desk tìm yêu cầu theo mã, tool diễn
  tập sửa (root #1177); test múi giờ (Booking #425). Diễn tập b2b20261207-1 **37/37**.
- **AA-1379 / AA-1380** Package grid mỗi DMC + publish một bước (Booking #427, root #1178): check 27 giá 0 lỗi, import lại
  không trùng, maker publish 403, checker publish linked 3 / recomputed 3, 3 dòng audit `trip_plan.package_set`.
- **AA-1381** form giá một tour + Quick add DMC (Booking #429, #433 mở allow-list E2E A10e-9, root #1179, #1182): Quick add 201
  SUP-000077, 422 đúng ô, lưu 9 giá 200, checker publish 589540e5 (200, recomputed 0 — theo dõi tiếp).
- **AA-1382** template cũ: Read me + Lists + dropdown đủ 3 file, nhãn Advanced trên UI.
- **AA-1385** axe CI cho trang thương mại (Website #5): 24 biến thể trang, sửa contrast chip, baseline 0.
- **AA-1277 / OC-100** chốt tháng 11 theo hệ thống (quyết định Nghiệp).
- **Định kỳ:** OC-002 release tuần (CIS #1829, Booking #421, Partner #483, TP #345); OC-001 review DB W50
  (`docs/audits/2026-12-07-S307-session/c43-w50/`); OC-117 bản vá ElastiCache (complete 03:45Z, CIS ready 200 suốt).

## Ship, còn thiếu một phần bằng chứng

- **AA-1355** lát giữ giá 48 giờ sau khi giá đổi (Booking #430 bk-089 + #431, Partner #491, root #1180 hợp đồng 1.20 + ADR
  0024 Note S307): live đạt giữ 48 h, gia hạn +72 h không bị chặn sai, một mốc "giữ đến"; 409 `final_quote_changed` / 410 chỉ có
  integration test (CRM không giữ hash cũ khi xác nhận). Câu hỏi tech lead trong ADR Note S307 (DMC không nói giữ giá: a/b/c,
  mặc định c).
- **AA-1386** CRM mobile Phase 0 (Partner #489): đo điện thoại, sửa bell tràn, manifest + icon live, preview tắt mặc định; còn
  kiểm trên iPhone thật (tech lead).
- **AA-1173** container chỉ đọc: canary Booking api (Infra #1155, apply 1/0/1, rev 215+) đạt — ECS exec OK, /app EROFS, 0 lỗi
  log; 8 workload còn lại ở nhánh `-rest` (đã push) → phiên sau.
- **AA-1361** hoá đơn trọn gói cho booking còn 20 ngày: logic + test có; lượt diễn tập `--days-ahead 20` dừng ở báo giá vì tour
  thử không có giá cho ngày đó.
- **AA-1209** tối ưu W50: TP browse (#351), Booking tariff 236 → 47 ms (#432), CRM sync (#492) đã ship; CIS đọc chi phí (2 nhánh)
  hoãn: rollup lệch ngày 17/09 (2.676 vs 2.476) và bản mới chậm hơn khi rollup trống.
- **AA-1004** OC-028: 2 monitor custom chưa được AWS chấm → kiểm 14/12.

## Thay đổi hạ tầng

- Terraform Apply 47726464119 (Infra #1155): task def Booking api chỉ đọc.
- DB Migrate apply booking/089 (run 47736547199), Infra copy PR #1156; schema dump root #1181 merged.
- ElastiCache: bản vá tháng 12 áp xong.

## Jira

Đã đăng 5 comment (duyệt ~11:35): PR-20 kỳ 8 10797, PR-33 10798, PR-25 10799, PR-26 10800, PR-24 10801
(`docs/audits/2026-12-07-S307-session/jira-drafts.md`).

## Phát hiện trong phiên

- Booking E2E allow-list thiếu 2 route mới → verify bị 403 (đã mở ở #433).
- Publish hợp đồng gói mới cho tour đã gắn gói cùng DMC trả `recomputed 0` (theo dõi AA-1381 / slice sau).
- Builder page CRM hiện giờ giữ giá theo UTC (AA-1355 follow-up); Contracts tab hiện "—" ở Payment terms của DMC thêm nhanh.
- Isolation probe 23:40Z đỏ giả do run-script C4.3 dùng master cùng lúc.

## Còn lại → S308

1. AA-1173 stage 2 (8 workload chỉ đọc), từng app một, kiểm env CIS trước (bài học S250).
2. AA-1209: quyết sửa ngày rollup lệch (DRY RUN) rồi ship nhánh CIS cost rollup; spend tree cần rollup có cột riêng (CIS mig).
3. AA-1361: cho một tour thử giá phủ 20 ngày tới, chạy `--days-ahead 20`.
4. AA-1355 lát tiếp (phụ thu, voucher), sửa giờ UTC trên builder; câu hỏi DMC không nói giữ giá.
5. OC-028 kiểm 14/12; review DB W51 (TP browse, tariff, CRM sau sửa).

## Lưu ý kỹ thuật

- Lệnh Bash bị guard chặn thì không phần nào chạy (kể cả heredoc ghi file đầu lệnh).
- `zsh` không tách từ biến chưa trích dẫn: lệnh AWS dùng biến tham số phải chạy trong `bash -c`.
- Mô tả PR có mã issue ngoài dòng Refs → check PR title đỏ; sửa xong phải đẩy commit mới.
