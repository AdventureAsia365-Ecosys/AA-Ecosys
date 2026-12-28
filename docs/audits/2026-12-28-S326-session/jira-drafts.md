# Nháp Jira S326 (28/12/2026) — đã duyệt và đăng 28/12

Quét Jira 28/12 19:33: từ lần đăng trước (27/12 21:07) không có issue, comment hay câu hỏi mới. Không tag ai.

## 1. PR-36 — CIS, sửa tour

Dạ chị, cập nhật CIS ngày 28/12 (bản Dev):

* *Địa điểm và thẻ địa điểm mở ra là thấy việc cần làm:* có số đếm cho từng loại lỗi, chọn nhiều thẻ để duyệt hoặc loại một lượt, tìm được trong toàn bộ danh sách. Danh sách tải trong chưa đến 1 giây, trước đó có lúc chờ khoảng 13 giây.
* *Hai trang duyệt nội dung dùng chung một khung:* nội dung nhà cung cấp và kiểm tuân thủ. Duyệt xong một mục thì tự mở mục kế tiếp, có phím tắt để chuyển mục.
* *Không mất chữ đang gõ:* các ô sửa còn lại của CIS, Booking và CRM giờ cũng hỏi lại trước khi đóng.

## 2. PR-25 — Booking

Dạ chị, cập nhật Booking ngày 28/12 (bản Dev):

* *Hồ sơ chuyến của đại lý chỉ rõ bước kế tiếp:* đầu trang ghi việc cần làm tiếp theo và tiến độ từng phần. Chọn được nhiều nhà cung cấp để ghi nhận đã gửi yêu cầu trong một lần bấm (hệ thống chỉ ghi nhận, không tự gửi email).
* *Hoá đơn đại lý thành hàng chờ:* có số đếm theo trạng thái, xuất nhiều hoá đơn nháp một lượt, và trang hoá đơn ghi tên người xuất và người duyệt thanh toán.
* *Hợp đồng nhà cung cấp chưa có mức phí huỷ:* muốn phát hành phải ghi lý do. Các hợp đồng đã phát hành mà còn thiếu được liệt kê riêng để bổ sung.

## 3. PR-26 — CRM cho đại lý

Dạ chị, cập nhật CRM ngày 28/12 (bản Dev):

* *Bảng theo dõi chuyến (Pipeline):* chuyển bước được bằng bàn phím hoặc nút bấm, không bắt buộc kéo thả. Có thêm dạng danh sách và tổng tiền USD của từng cột; trợ lý của đại lý không thấy số tiền.
* *Tiền của từng dịch vụ chỉ nhập bằng USD.*
* *Giá "từ" trên trang tour của đại lý* lấy đúng theo lựa chọn giá mặc định, không còn lấy mức thấp nhất của lựa chọn khác.

*Đang làm:* trợ lý AI trong CRM để đại lý hỏi về chuyến và khách của mình. Khung hỏi đáp đã có nhưng đang tắt, chưa mở cho đại lý.

## 4. PR-24 — TripPlanner

Dạ chị, cập nhật TripPlanner ngày 28/12 (bản Dev):

* *Trợ lý lên lịch trình nói đúng tên đại lý:* khách vào trang của đại lý nào thì trợ lý trả lời thay mặt đại lý đó, và chỉ gợi ý các nước và tour đại lý đó đang bán. Đã thử với một đại lý mẫu chỉ bán tour Việt Nam: hỏi Nhật Bản thì trợ lý từ chối.
* *Dọn dữ liệu cũ:* chuyến nháp chưa gửi được xoá khi quá thời hạn lưu. Lần xoá đầu tiên trên bản Dev đã chạy với 19 chuyến.

## 5. PR-27 — Nền tảng

Dạ chị, cập nhật ngày 28/12 (bản Dev):

* *Quyền cho chủ doanh nghiệp:* chị thêm nhân viên, khoá và mở khoá tài khoản nhân viên được ngay trong CIS. Tài khoản quản trị thì chị khoá được, mở lại do quản trị nền tảng làm.
* *Menu gọn hơn:* 8 trang kỹ thuật không còn hiện với vai chủ doanh nghiệp.

## Câu → bằng chứng (nội bộ, không đăng)

| Câu | Bằng chứng |
|---|---|
| Địa điểm, thẻ địa điểm, tốc độ | CIS #2028, #2031, #2033; live: 181 = API, 0,27 s |
| Khung duyệt chung | CIS #2026 08b0d8ce; live 1440/390 |
| Không mất chữ | CIS #2016, #2022; Booking #552; Partner #630; live 1440/390 |
| Hồ sơ chuyến | Booking #559, #560; live 1440/390 |
| Hoá đơn đại lý | Booking #558; live |
| Mức phí huỷ, giá "từ" | Booking #561, Partner #636; live |
| Pipeline | Partner #638 843a6d1e; live 1440/390: bàn phím, danh sách, tổng 1.180 USD, trợ lý không thấy tiền |
| Trợ lý CRM đang tắt | Partner #632, #635, #637 |
| Trợ lý TripPlanner | TripPlanner #395, #397; live với đại lý mẫu |
| Xoá 19 chuyến | tech lead duyệt 28/12; chạy thử sau = 0 |
| Quyền chủ doanh nghiệp, menu | CIS #2021, #2027, #2029, #2030, #2032; live |

## Đã đăng (28/12/2026, tech lead duyệt trong phiên)

- PR-36: comment 10915.
- PR-25: comment 10916.
- PR-26: comment 10917.
- PR-24: comment 10918.
- PR-27: comment 10919.
