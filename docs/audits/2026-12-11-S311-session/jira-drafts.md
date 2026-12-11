# Nháp Jira S311 (11/12/2026) — CHƯA ĐĂNG, chờ Nghiệp duyệt

Khung soạn lúc 12:40; số liệu điền từ state-snapshot lúc chốt phiên. Chỉ việc đã ship + kiểm live.

## PR-41 — Booking: sau xác nhận (story dưới PR-25)
Nội dung sẵn đăng (comment thứ 2 trên PR-41):

Cập nhật 11/12:

* **Huỷ và đổi ngày:** khi đại lý huỷ, phí của nhà cung cấp tính theo bậc trong hợp đồng; màn hình hồ sơ cho AA thấy AA giữ lại hay phải bù bao nhiêu (thử trên Dev: phí NCC 216 USD, AA bù 216 USD). Đổi ngày tạo báo giá mới cho đại lý. Phí huỷ với đại lý giữ nguyên.
* **Xác nhận booking với nhà cung cấp:** mã xác nhận NCC đã trả lời được điền sẵn, ghi rõ lấy từ yêu cầu nào; nhân viên vẫn bấm xác nhận từng dòng. Dòng chưa có giá net được nhắc "nhập net trước khi đặt".
* **Dừng bán (stop-sale):** danh sách chờ người thứ hai xem chỉ còn các ngày đang hiệu lực; ngày đã qua nằm ở mục riêng. Người nhập vẫn không tự duyệt được.
* <nếu link DMC ship + kiểm live: Nhà cung cấp trả lời yêu cầu bằng một link trong email (xác nhận / không làm được / giá mới), không cần đăng nhập; câu trả lời đi đúng đường như nhân viên nhập.>

Câu → bằng chứng: TC-000057 walk (S311 l1, 216 USD); TC-000058 + 3 stop-sale thử (l10/evidence, audit đọc gộp 11/12 ~13:10).

## PR-42 — Booking: quy tắc duyệt đội 3 người (story dưới PR-25)
Nội dung sẵn đăng:

Cập nhật 11/12:

* **Vai nhập liệu cho người viết nội dung và chăm sóc B2B:** nhập bảng giá, mùa, nhà cung cấp; không có quyền duyệt, không xem tài khoản ngân hàng, hoá đơn hay lãi lỗ. Giá nhập vào vẫn chờ chị duyệt. Đã gắn cho tài khoản info@ và kiểm bằng chế độ xem dưới quyền: 4 trang nhập mở được, 5 trang tiền bị chặn.
* **Trước khi có đại lý trả tiền đầu tiên:** 3 quyền tự duyệt tiền của chủ doanh nghiệp sẽ tắt, đã ghi vào danh sách việc trước khi lên chạy thật.

Câu → bằng chứng: d2/apply_role.cjs --view-check 12:25 (22 quyền, 0 quyền duyệt; 200 ×4, 403 ×5); go-live GL-27.

## PR-38 — Portal đại lý: trang đầu cho đại lý (story dưới PR-23)
Nội dung sẵn đăng:

Cập nhật 11/12:

* **Trang "Hôm nay" của CRM theo vai:** chủ đại lý và trợ lý thấy đúng việc của mình; khi đại lý tắt hiển thị giá, trợ lý không thấy số tiền. Kiểm trên Dev: 34/34 mục đạt.
* **Mời thành viên:** khi hết ghế, nút mời báo rõ và không gửi được; lời mời cũ quá hạn tự thu hồi; đăng nhập lại sau khi bị gỡ khỏi đại lý bị chặn ngay. Kiểm trên Dev: 11/11 mục đạt.
* <nếu D10 ship: Thành viên mới tự chọn mật khẩu ngay trên trang mời; mật khẩu quá phổ biến bị từ chối.>

Câu → bằng chứng: l8/verify_today.cjs 34/34; aa1399 two-context 11/11 (ảnh aa1399/).

## PR-44 — CRM M365/SMTP/lịch
- Hôm nay không có thay đổi ship → không comment.

## PR-20 — Báo cáo tuần (comment trên epic, tag @thule)
Theo app: đã xong / tiếp theo / rủi ro / chi phí. <điền lúc chốt>
