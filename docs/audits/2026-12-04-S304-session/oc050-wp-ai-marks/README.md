# OC-050 — machine-readable AI marks on a live WordPress publish (S304, 04/12/2026)

Phiên S304, Claude Code. Tech lead chọn mở cửa sổ WordPress thử trong ngày (phương án A, ngoại lệ libzstd1 tới 05/12).

## Cửa sổ thử (mở → đóng trong ngày)

| Bước | PR / run | Kết quả |
|---|---|---|
| Ngoại lệ image (root) | root #1134 | merged |
| Mở (`test_wp_enabled`) | Infra #1129, Terraform Apply 47244589229 | success |
| Deploy Booking admin (sidecar) | AA-Booking deploy-admin-dev 47248113179 | task `booking-admin` + `test-wp` |
| Gắn target group | Infra #1130, Terraform Apply 47249182293 | success |
| Kiểm host | curl | `/wp-json/` 200, `/xmlrpc.php/` 403, `/wp-json/wp/v2/users` 404 |
| Đóng (cả hai công tắc false) | Infra #1132 + root #1137, Terraform Apply 47251644646 | xem cuối trang |

## Đăng thử qua đường publish của CIS

- Danh tính: chủ đại lý E2E của "E2E Pilot Rehearsal Travel" (pilot-rehearsal-01), Content studio BFF.
- Kết nối WordPress của đại lý: test-connection 200, success.
- Publish piece `7e07c0c0-…` ("A Plan You Can Trust: The First Five Days Around the Palace"): 200, `status=published`,
  `replayed=false`, WordPress post id 4.

## Kiểm nhãn AI (`verify_ai_marks.py`, chỉ đọc) — **PASS 32 / fail 0**

Trên trang công khai và trên `/wp-json/wp/v2/posts/4` `content.rendered`:

- A1–A5: `<article data-ai-generated="true">`, `data-ai-generator` = "Adventure Asia Content studio",
  `data-ai-generated-at` (ISO 8601), `data-ai-human-edited`, `data-ai-model`.
- B1–B2: đoạn hiển thị `<p class="ai-disclosure" data-ai-disclosure="true">` là đoạn cuối của bài
  ("This content was created with the help of AI.").
- C1–C6: các thẻ `<meta name="ai-*">` khớp thuộc tính, `digital-source-type` = IPTC `trainedAlgorithmicMedia`.
- INFO (không phải lỗi): post meta `ai_*` không lưu vì site thử không đăng ký khoá; header `X-AI-*` chỉ có ở file tải về;
  bài blog không gửi ảnh nên không có IPTC trên ảnh.

Bằng chứng: `verify-live.json`, `wp-post-ai-disclosure__1440.png`.

## Gỡ bài

Unpublish `2b840d28-…`: 200, `status=unpublished`, `remote=trashed`. Kiểm lại: trang 404, REST 401 (PASS 2/0).

## Ghi chú

- Script đăng thử dùng `ensureState()` của tools/uat như một đường dẫn file, trong khi hàm trả `{file, reused}`; sửa
  thành `state.file` (lỗi của script tạm, không phải của app).
- Lượt dọn snapshot đêm và Image Scan sáng 05/12 phải không còn digest WordPress (dòng ngoại lệ đã bỏ ở root #1137).
