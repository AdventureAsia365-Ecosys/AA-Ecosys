# Nháp Jira S322 (25/12/2026) — tech lead đã duyệt, đã đăng: PR-40 bình luận 10907, PR-43 bình luận 10908

Quét Jira từ lần đóng trước: không có issue hay câu hỏi mới. Báo cáo tuần PR-20 đã đăng ở PR-45 lúc 11:01 (đã duyệt).
Hai nháp dưới chỉ nói phần lên Dev sau báo cáo tuần hoặc chưa nêu trong đó. Không tag ai.

## 1. PR-40 — TripPlanner (kèm ảnh trang mở đầu của đại lý thử)

Dạ chị, cập nhật trang lên lịch trình (TripPlanner) ngày 25/12, bản Dev:

* *Trang mở đầu riêng của từng đại lý:* khách của đại lý vào là thấy tên đại lý và các tour của chính đại lý đó, chọn một tour để bắt đầu hoặc bấm "Start from the map".
* *Chỉ hiện nước đại lý có bán:* bản đồ, danh sách nước và ô tìm kiếm không còn hiện nước khác. Mở đường dẫn tới một nước đại lý không bán thì trang báo rõ và gợi ý các tour đang có.
* *Trang chuyến đi chia sẻ:* câu chữ trên trang này đã có chỗ sửa trong phần cài đặt của CIS, chưa thử đổi trên trang thật.

Đã kiểm trên hai đại lý thử, ở máy tính và điện thoại.

*Chưa có:* logo và lời giới thiệu của đại lý, hiện trang dùng chữ cái đầu của tên. Trợ lý chat vẫn tìm trên toàn bộ tour của AA, chưa giới hạn theo đại lý.

## 2. PR-43 — CRM cho đại lý (kèm ảnh trang Cài đặt)

Dạ chị, cập nhật CRM cho đại lý ngày 25/12, bản Dev:

* *Khách hàng:* danh bạ khách dạng bảng. Trang của mỗi khách chia thành 4 tab. Khi sửa, thông tin đang bị che được giữ nguyên nếu không gõ giá trị mới. Lưu trữ nhầm thì hoàn tác được.
* *Tiền:* trang thanh toán đưa khoản hoàn tiền đang chờ lên đầu và xếp hoá đơn chưa trả theo số ngày quá hạn. Các dòng đặt dịch vụ gom theo chuyến. Các bước như ghi nhận đã thu, đã hoàn hay huỷ hoá đơn đều hỏi xác nhận trước.
* *Cài đặt:* chia thành 6 nhóm có menu bên cạnh, phần thanh toán tách thành 4 trang. Rời trang khi chưa lưu thì hệ thống nhắc. Nhân viên không mở được trang chỉ dành cho chủ đại lý.

Đã kiểm trên đại lý thử, ở máy tính và điện thoại. Riêng việc bấm lưu ở phần cài đặt và các bước ghi nhận tiền mới kiểm bằng test tự động, chưa thử trên trang thật.

## Câu → bằng chứng (nội bộ, không đăng)

| Câu | Bằng chứng |
|---|---|
| Trang mở đầu, chỉ nước có bán | TripPlanner #389 961ddb77; kiểm live hai đại lý thử ở 1440 và 390 |
| Câu chữ trang chia sẻ | TripPlanner #386, CIS #1974, migration 569 |
| Khách hàng | Partner #609 7ee14763; 43 mục kiểm trên trang thật đạt |
| Tiền | Partner #610, #611 d8e3164f; crm-110; 0 lỗi ở 1440 và 390 |
| Cài đặt | Partner #612 b3e38d31; chủ 25 trang, nhân viên 16 trang, 0 lỗi, không gửi lệnh ghi |
