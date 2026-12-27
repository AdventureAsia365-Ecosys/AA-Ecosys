# Nháp Jira S324 + S325 (27/12/2026) — đã duyệt và đăng 27/12

Quét Jira từ lần đăng trước (26/12 19:26): không có issue, comment hay câu hỏi mới. Ba nháp dưới chỉ nói phần đã lên Dev
ngày 26 và 27/12. Không tag ai.

## 1. PR-36 — CIS, sửa tour

Dạ chị, cập nhật CIS ngày 26 và 27/12 (bản Dev):

* *Viết lại nội dung tour chạy trên máy chủ:* bấm viết lại xong có thể đóng trang, việc vẫn chạy tới cuối. Mở lại trang là thấy tiến độ. Đã thử với 3 tour mẫu: đóng trang sau 2 giây, máy chủ vẫn làm xong cả 3.
* *Trang Độ phủ dữ liệu mở đầu bằng "Đang thiếu gì":* danh sách các chỗ còn thiếu có số đếm và đường dẫn, thay cho các con số tổng. Danh sách kiểm nội dung cũng khớp với số đếm của từng bước kiểm.
* *Không mất chữ đang gõ:* đóng một ô sửa khi chưa lưu thì hệ thống hỏi lại. Đã có ở các màn hình gói dịch vụ, tạo đại lý, tạo thông tin, báo sự cố và ngân sách AI.
* *Ảnh tour không phụ thuộc CIS:* đã thử tắt hẳn CIS trong hơn một phút, ảnh trên TripPlanner và Booking vẫn hiện đủ. Đây là phần còn nợ ở cập nhật trước.

## 2. PR-25 — Booking

Dạ chị, cập nhật Booking ngày 27/12 (bản Dev):

* *Chữ dễ đọc hơn:* mọi màn hình nhân viên dùng chung một bộ cỡ chữ, không còn chữ quá nhỏ.
* *Bảng rộng không còn tràn màn hình* ở các trang quy tắc giá, hồ sơ chuyến, kiểm tra chuyến và khách sạn.
* *Xoá dữ liệu khách theo yêu cầu:* đã diễn tập trọn quy trình trên dữ liệu mẫu, qua TripPlanner, Booking và CIS: tìm, duyệt, xoá, rồi tìm lại để xác nhận đã xoá.

## 3. PR-26 — CRM cho đại lý

Dạ chị, cập nhật CRM ngày 27/12 (bản Dev):

* *Không mất chữ đang gõ:* các ô nhập khách mới, tiền của từng dịch vụ, thanh toán, hoá đơn, báo giá và chiến dịch email đều hỏi lại trước khi đóng nếu chưa lưu.
* *Cài đặt nhóm và hộp thư:* mỗi trang một nút Lưu, ô nào sai thì báo ngay tại ô đó.
* *Trên điện thoại:* ô soạn chiến dịch vừa màn hình, không phải kéo ngang.

## Câu → bằng chứng (nội bộ, không đăng)

| Câu | Bằng chứng |
|---|---|
| Viết lại chạy trên máy chủ, 3 tour mẫu | CIS #2001 66239c2d; 12:56:04 bắt đầu, 12:56:06 đóng trang, 12:57:08 xong 3/3 |
| Độ phủ dữ liệu | CIS #2013 9bd040df; live 1440/390, EN/VI, "Đang thiếu gì (39)" |
| Danh sách kiểm khớp số đếm | CIS #1990; 25/25 khớp trên Dev |
| Không mất chữ (CIS) | CIS #2012; live 6 ô sửa ở 1440/390 |
| Tắt CIS, ảnh vẫn hiện | docs/audits/2026-12-26-S324-game-day-photos/ (82 giây) |
| Cỡ chữ Booking | Booking #548 1256ef3f; 8 màn hình, 0 chữ dưới 12 px |
| Bảng Booking | Booking #549; live, 0 tràn ngang |
| Diễn tập xoá | root #1479; lần tìm thứ ba báo đã xoá |
| Không mất chữ (CRM) | Partner #622, #624; live 1280/390 |
| Cài đặt nhóm, hộp thư | Partner #620; live 12:38 |
| Chiến dịch trên điện thoại | Partner #624; live 390, tràn ngang 0 |

## Đã đăng (27/12/2026, tech lead duyệt trong phiên)

- PR-36: comment 10914; kèm 2 ảnh lượt viết lại (đang chạy, đã xong).
- PR-25: comment 10912.
- PR-26: comment 10913.
