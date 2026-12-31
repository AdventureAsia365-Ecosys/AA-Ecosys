# Jira, phiên 31/12/2026 (đã duyệt và đăng 31/12/2026: KAN-102 10930, PR-36 10931, PR-25 10932, PR-26 10933)

### KAN-102
Dạ chị, em đã đưa xong lượt đầu của **Sri Lanka** vào CIS và kiểm trước hai nước tiếp theo (môi trường Dev, số lấy ngày 31/12/2026).

| Nước | Số dòng | Kết quả |
| --- | --- | --- |
| Sri Lanka | 26 | Đã viết bài cả 26 tour: 24 tour đã lên catalogue, 2 tour chờ nhân viên đọc duyệt |
| Ấn Độ | 97 | Mới kiểm, chưa lưu: 95 dòng đủ thông tin, 2 dòng trùng tour đang có |
| Indonesia | 344 | Mới kiểm, chưa lưu: 291 dòng đủ thông tin, 53 dòng còn thiếu |

* **2 tour Sri Lanka chờ đọc duyệt:** LK-CMB-26011 và LK-CMB-26021, nằm ở trang Review Queue.
* **53 dòng Indonesia:** 42 dòng thiếu hoặc quá ít lịch trình, 6 dòng có kỳ bán đã qua, 5 dòng có ô quá dài. Khi chọn file ở trang Import tours, hệ thống ghi rõ từng dòng thiếu gì.
* **Ảnh:** 24 tour Sri Lanka chưa có ảnh riêng, vì thư mục ảnh trên Drive chưa có ảnh của các tour này. Hiện 23 tour dùng ảnh địa điểm.

**Bước tiếp theo:** nhân viên đọc duyệt 2 tour Sri Lanka và bổ sung 53 dòng Indonesia; em viết bài cho Ấn Độ trước, rồi tới Indonesia.

### PR-36
Dạ chị, cập nhật CIS ngày 31/12 (bản Dev):

* **Nhập file lớn:** trang Import tours kiểm được cả file 1.222 dòng trong khoảng 1 phút, có hiện tiến độ. Tải lại trang không mất kết quả.
* **Hoàn tác một lần nhập:** nhập nhầm file thì gỡ lại được các tour vừa nhập. Tour nào nhân viên đã sửa sau đó thì được giữ lại.
* **Tìm nhanh:** bấm Ctrl K để tìm trang hoặc tour, bấm phím ? để xem các phím tắt.

### PR-25
Dạ chị, cập nhật Booking ngày 31/12 (bản Dev):

* **Trang Hôm nay:** người có quyền ở cả Booking và CIS thấy luôn số việc đang chờ bên CIS, không phải mở từng nơi để xem.
* **Tìm nhanh:** bấm Ctrl K rồi gõ mã hồ sơ là mở được hồ sơ đó.

### PR-26
Dạ chị, cập nhật CRM ngày 31/12 (bản Dev):

* **Hộp thư chung:** đại lý thấy mọi cuộc trò chuyện (e-mail, WhatsApp, SMS) ở một trang, biết cuộc nào đang chờ trả lời và trả lời ngay tại đó.
* **An toàn khi trả lời:** thư đang viết đi theo đúng khách của cuộc trò chuyện đó, và có 10 giây để hoàn tác sau khi gửi.
* **Tour mới của Adventure Asia:** CRM cập nhật toàn bộ catalogue mỗi giờ, trước đây tour mới có thể chậm tới 3 giờ.
