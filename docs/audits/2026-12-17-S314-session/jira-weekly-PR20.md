# Nháp báo cáo tuần PR-20 — tuần 14–18/12/2026 (chờ tech lead duyệt)

**Story mới dưới epic PR-20** (chỉ tạo khi anh duyệt): "Báo cáo tuần 14–18/12/2026"

**Comment (mention @thule, đăng bằng tools/jira/post_comment.py, không qua connector):**

@thule Báo cáo tuần 14–18/12.

**CIS — nội dung và ảnh tour** (chi tiết PR-36)
1. Toàn bộ dữ liệu trong các sheet nội dung đã vào hệ thống: 97 tour mới được viết lại và đăng; kiểm độc lập cả 97 tour: không giá bịa, không sai số ngày.
2. Ảnh: 12 nguồn Drive, 5.942 ảnh; thư mục ảnh tự khớp tour theo mã SKU ở đầu hoặc cuối tên; có trang duyệt ảnh và báo cáo độ phủ ảnh theo nước.
3. Theo buổi họp 17/12: 276 ảnh stock đã ẩn (khôi phục được), ảnh bìa địa điểm bị ảnh hưởng đã đặt lại.
4. Review Queue hiện đoạn gốc của nhà cung cấp ngay cạnh câu cần xem; số tour còn câu lộ quy trình nội bộ giảm từ 263 còn 2.
5. Mọi loại bản nháp đều gửi duyệt và rút lại được.
6. Việc 1 trong 12 việc đã lên Dev: ai không có quyền đăng bài thì luôn gửi duyệt; thử trọn vòng bằng tài khoản thử đầu tuần sau.

**Booking — đặt tour** (chi tiết PR-41, PR-42)
1. Đại lý huỷ thì mọi dịch vụ DMC huỷ theo, phí huỷ của DMC chuyển cho đại lý, AA không gánh; phí DMC xác nhận sau cao hơn cũng được thu bù.
2. DMC trả lời xác nhận qua link riêng trong thư, không cần đăng nhập.
3. Trang Hôm nay của chị hiện các giá tour đang chờ chị duyệt; giá theo khoảng ngày luôn nằm trong ngày đi của bản giá.

**CRM cho đại lý** (chi tiết PR-43)
1. Đã rà cách thư giữa khách và đại lý đi qua hệ thống: không bản sao nào về hộp thư của AA, thư lưu mã hoá. Hai điểm cần siết trước đại lý thật đã đưa vào kế hoạch.

**TripPlanner** (chi tiết PR-40)
1. Link chia sẻ chuyến cũ bị hỏng đã sửa; trang tour bỏ dòng cỡ đoàn tối thiểu.

**Nền tảng** (chi tiết PR-27)
1. Diễn tập khôi phục từ bản sao dự phòng ở vùng khác: dựng lại trong khoảng 8,5 phút, dữ liệu đủ.

**Tuần tới:** 12 việc theo thứ tự đã chốt ngày 17/12, mục tiêu xong trên Dev trước 31/12:
1. Ai chưa có quyền đăng bài thì luôn gửi duyệt.
2. Ô mã SKU ngay trong trang sửa tour.
3. Danh sách DMC thật: thêm trường, màn nhập cả danh sách, DMC cũ ẩn không xoá.
4. Mỗi vai chỉ thấy các mục của mình, quản trị thấy hết.
5. Mỗi người đăng nhập riêng từng app.
6. Trang Hôm nay gọn theo từng vai.
7. Review Queue ba tab.
8. Nút đặt ảnh bìa.
9. Một trang cho mỗi tour.
10. Trang chuyến CRM năm tab.
11. Booking lấy DMC của từng tour từ CIS.
12. TripPlanner hiện đúng số ngày của tour.

---
Ghi chú nội bộ (không đăng): cần kiểm lại từng dòng với Jira hiện tại trước khi đăng; thêm dòng việc 1 nếu AA-1429 lên Dev trước khi đăng.
