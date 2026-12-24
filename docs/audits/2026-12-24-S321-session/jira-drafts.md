# Nháp Jira S321 (24/12/2026) — CHƯA ĐĂNG, chờ Nghiệp duyệt

`tools/session/jira_drafts.py` không gắn được kết quả nào vào issue Jira (0 nháp), nên các nháp dưới đây soạn tay theo
mẫu S320, cho người đọc phía kinh doanh. Không tag ai. Đăng bằng `tools/jira/post_comment.py` sau khi Nghiệp nói "đăng".
Số liệu lấy từ snapshot 24/12 19:38 và bản ghi phiên.

## Quét Jira từ lần đóng trước (23/12 18:50, chỉ đọc)

- **KAN-100 "SKU system"** (chị Thư tạo 24/12 12:40, To Do): quy tắc SKU mới từ 12/2026 là `TH-BKK-26001` = nước 2 chữ
  (theo nơi ngày 1) + mã Amadeus của nơi ngày 1 + năm thu thập `26` + số thứ tự 3 chữ số (giữ số cũ khi được). Đây là
  việc mới cho CIS (định dạng SKU, nạp sheet, ghép thư mục ảnh). Chưa có issue Linear: hỏi Nghiệp trước khi tạo.
- CON-44 cập nhật 24/12 15:23 nhưng không có comment mới (chỉ đổi trường); comment cuối là của mình ngày 22/12.
- PR-25, PR-26, PR-36: comment cuối là lượt đăng S320 ngày 23/12, không có câu hỏi mới.

## 1. PR-25 — Booking — Hệ thống đặt tour

**Vì sao issue này:** cả hai việc là Booking (đóng hồ sơ chuyến đi, xoá dữ liệu khách theo yêu cầu). Không trùng lượt
23/12 (giữ chỗ, bảng giá, diễn tập bán).

**Nội dung sẵn đăng:**

Dạ chị, cập nhật Booking 24/12 (bản Dev):

* **Đóng hồ sơ chuyến đi:** hồ sơ chỉ đóng được khi chuyến đã hoàn thành, mọi hoá đơn của đại lý đã thu đủ và mọi khoản phải trả DMC đã duyệt và trả xong. Khi đóng, hệ thống lưu lại lợi nhuận và tỷ giá dùng để tính. Chỉ người có quyền xem lợi nhuận mới thấy các số này.
    * Trang hồ sơ có thêm tab "Chờ đóng": liệt kê các hồ sơ cần đóng kèm lý do còn thiếu.
    * Đã chạy thử trên một hồ sơ thử: báo giá, đặt DMC, xác nhận, hoá đơn đại lý đã thu đủ. Hệ thống chặn đóng đúng một lý do: chuyến chưa hoàn thành. Ngày 25/12 hồ sơ chuyển "hoàn thành", em sẽ chạy nốt phần còn lại: bill DMC, duyệt, trả DMC rồi đóng.
* **Xoá dữ liệu khách theo yêu cầu:** đã có lệnh xoá dữ liệu cá nhân của một khách cho Booking và cho trang lên lịch trình (trip planner). Mỗi lần xoá đều chạy thử trước để đếm số dòng, chỉ xoá đúng phần đã duyệt, rồi kiểm lại.
    * Đã thử trên Dev với dữ liệu thử: Booking xoá 10 dòng, trip planner xoá 5 dòng. Kiểm lại cả hai bên đều còn 0 dòng.
    * Hoá đơn và giữ chỗ vẫn được giữ lại theo quy định kế toán.
    * Trước khi có dữ liệu thật của khách, em sẽ diễn tập thêm một lần trọn vòng trên một khách, qua cả hai hệ thống.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| Điều kiện đóng, lưu lợi nhuận + tỷ giá sau quyền | AA-Booking #531 + #536 (mỗi tiền tệ theo tỷ giá riêng), live revision 279 |
| Tab "Chờ đóng" | AA-Booking #535 (merged 24/12 04:18), live trong Booking revision 279 (#537) |
| Hồ sơ thử chặn đúng 1 lý do | TC-000069: close GET can_close false, chỉ `case_not_completed`; `.tmp-session/S321/verify/aa1364-close-b/` |
| 25/12 chạy nốt | bk_case_lifecycle đặt completed lúc 25/12 01:00 UTC |
| Booking 10 dòng, trip planner 5 dòng, còn 0 | run 79e6fea4 / verify 1dad56b2; job bf4deeca / b31af4e9; root #1435 |
| Giữ hoá đơn, giữ chỗ | verify: kept versions 1, holds 1, agency invoices 2 |
| Diễn tập trọn vòng còn lại | GL-28 note (open) |

## 2. PR-26 — CRM cho đại lý

**Vì sao issue này:** chọn tour AA trong trình soạn đề xuất và xem trước giá là luồng bán của CRM đại lý.

**Nội dung sẵn đăng:**

Dạ chị, cập nhật CRM 24/12 (bản Dev):

* **Chọn tour AA khi soạn đề xuất:** ô chọn tour tìm ngay khi gõ. Chọn xong, đại lý thấy các phần của tour và bảng giá ngay trong trình soạn.
* **Xem trước giá trước khi thêm vào đề xuất:** chủ đại lý thấy giá net, giá bán gợi ý, lợi nhuận và tình trạng còn chỗ. Trợ lý của đại lý chỉ thấy giá bán, không thấy giá net và lợi nhuận. Bước xem trước không lưu gì vào đề xuất.
* **An toàn máy chủ CRM:** đã khoá đường chạy lệnh trực tiếp vào máy chủ CRM trước khi có đại lý thật. Các phép kiểm định kỳ giờ chạy bằng một tác vụ chỉ đọc riêng.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| Ô chọn tìm khi gõ, panel giá | AA-Partner #604 (069093a9), E2E proposal-builder bước 6 xanh (51494766768, 51495296270) |
| Chủ thấy net/sell/margin, trợ lý không; không lưu | kiểm live 24/12: aa-quote-preview, edit_seq không đổi |
| Khoá chạy lệnh, kiểm qua tác vụ chỉ đọc | AA-1440: enableExecuteCommand False, IAM explicitDeny; CRM check task mode PASS |

## 3. PR-36 — CIS: Sửa tour thông suốt

**Vì sao issue này:** sửa một thông tin tour rồi các bản tour của đại lý tự theo là đúng mục "sửa tour thông suốt".

**Nội dung sẵn đăng:**

Dạ chị, cập nhật CIS 24/12 (bản Dev):

* **Sửa thông tin tour, bản của đại lý tự cập nhật theo:** khi nhân viên sửa một thông tin của tour đã duyệt (ví dụ số khách tối đa) rồi lưu, các bản tour mà đại lý đang dùng tự viết lại theo bản mới.
    * Bản đại lý đã tự sửa tay được giữ nguyên, và đại lý nhận thông báo.
    * Số lần viết lại tự động có giới hạn trong cài đặt.
    * Đã thử trên Dev: sửa số khách tối đa của một tour, bản đại lý được viết lại, mỗi lần hết khoảng 0,04 USD. Đổi lại giá trị cũ thì bản đại lý cũng quay về theo.
* **Bảo vệ dữ liệu cá nhân khi AI chấm nội dung:** trước khi gửi nội dung của đại lý cho AI chấm, hệ thống che tên, địa chỉ, số hộ chiếu và giấy tờ tuỳ thân. Lượt chấm nào còn sót dữ liệu cá nhân sẽ bị dừng trước khi gửi.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| Sửa → bản đại lý viết lại; bản sửa tay giữ + thông báo; giới hạn cài đặt | CIS #1968 (821bbcb7); job 7edccee5 → follow 089f81d7 → t2_rewrite 5f1dc7a2 (0.043755 USD); revert d789f50b → cbccab71 |
| Che tên, địa chỉ, hộ chiếu; dừng trước khi gửi | CIS #1970 (2fb88042), 2 lượt bẫy bị từ chối, 0 USD |

## 4. KAN-100 — SKU system (tuỳ chọn, chỉ đăng nếu Nghiệp muốn nhận việc ngay)

**Nội dung sẵn đăng:**

Dạ chị, em đã nhận quy tắc SKU mới (ví dụ TH-BKK-26001). Em sẽ cập nhật hệ thống theo quy tắc này và báo lại chị khi xong, kèm danh sách tour nào phải đổi mã.

## Không lên Jira (lý do)

- Alarm báo CIS ngừng (2 lần diễn tập), CDN ảnh PriceClass_200, sửa lỗi test nightly, sổ kiểm tra: việc kỹ thuật nội bộ.
- Thanh toán DMC sau khi duyệt tài khoản ngân hàng (mở 25/12 15:11): chưa chạy, báo khi xong.
