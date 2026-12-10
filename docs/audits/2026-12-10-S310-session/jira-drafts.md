# S310 — Jira (đã duyệt và đăng 10/12)

## PR-42 — Booking: Quy tắc duyệt cho đội 3 người và quyền tự duyệt của chủ doanh nghiệp

Cập nhật 10/12: mọi trang giá của Booking giờ dùng **một kiểu duyệt** (trước có 5 kiểu khác nhau).

- Người đề xuất mở một ngăn "Đề xuất thay đổi": nêu thay đổi, lý do, ai duyệt, rồi bấm Gửi duyệt.
- Người duyệt thấy mọi thay đổi đang chờ ở một dải "Chờ duyệt" đầu mỗi mục và bấm Duyệt hoặc Từ chối ngay tại đó. Dòng trong bảng không còn nút duyệt riêng.
- Chủ doanh nghiệp có nút "Duyệt (tự duyệt)" khi đội không đủ người; việc tự duyệt được ghi lại.
- Áp dụng cho: quy tắc giá, tỷ giá, giảm giá theo hạng, bảng giá hợp đồng, phí huỷ, tham số chính sách giá, mùa và ngày lễ, lịch mùa của tour, bảng giá theo phiên bản.
- Đã thử trên Dev: một đề xuất thử được gửi, hiện trong dải "Chờ duyệt", rồi bị từ chối kèm lý do (ảnh đính kèm).

Còn lại của mục này: chủ doanh nghiệp tự duyệt nhà cung cấp và tài khoản ngân hàng thử trên tài khoản của mình (Xong khi).

## PR-38 — Portal đại lý: Content studio theo vai trò và trang đầu cho đại lý

Cập nhật 10/12:

- **Theo vai:** trong CRM và Content studio, người không có quyền sửa thấy câu "Chỉ chủ đại lý mới đổi được mục này. Bạn xem được." thay cho các nút. Không còn nút ghi nào bật cho vai chỉ xem. Đã kiểm trên Dev: 21 trang cài đặt CRM với vai trợ lý, và trang Nội dung của Content studio với vai người xem (ảnh đính kèm).
- **Truy cập cho người dùng trình đọc màn hình:** tên các nút trên CRM, Content studio và trang tải tour đã khớp với chữ hiển thị. Lần quét tự động trên Dev không còn lỗi nào ở 45 trang CRM và 21 trang Content studio, trên cả máy tính và điện thoại.

Còn lại: trang đầu gom tour, giá AA, việc CRM; tạo và đăng bài trong My Content.

## PR-44 — CRM: Microsoft 365, SMTP và lịch cá nhân của nhân viên

Cập nhật 10/12:

- Mỗi nhân viên đại lý giờ kết nối lịch Google của mình ngay trong CRM, tại Cài đặt › Lịch của bạn, kể cả người chỉ dùng CRM. Trước đây việc này chỉ làm được trong Content studio.
- Lịch Google đã chạy trên Dev bằng tài khoản thật: kết nối, nhận việc cần làm, ngắt kết nối thì sự kiện biến mất.
- Khi kết nối mà chưa tích quyền lịch, CRM báo rõ cần tích quyền rồi kết nối lại, không lưu gì.

Còn lại: Microsoft 365 và SMTP chờ đại lý đầu tiên dùng Outlook hoặc SMTP; xác minh ứng dụng với Google trước khi đại lý thật kết nối.

## PR-41 — Booking: Sau khi xác nhận: đổi ngày, bớt khách, xác nhận lại và đóng hồ sơ
(đã live 10/12, kiểm trên Dev bằng hồ sơ thử)

Cập nhật 10/12:

- Voucher chỉ phát khi đại lý đã trả đủ và mọi dịch vụ đã xác nhận. Bản xem trước có dấu "XEM TRƯỚC – KHÔNG CÓ GIÁ TRỊ" và ẩn số xác nhận.
- Trước ngày đi phải xác nhận lại với nhà cung cấp trong 7 ngày; thiếu thì hồ sơ không chuyển sang "đang đi".
- Dòng còn chờ nhà cung cấp hoặc tour chưa đủ phần sẽ chặn việc chuyển trạng thái, và màn hình nêu rõ dòng nào.
- Mỗi ngày hệ thống báo các dòng còn mở trong 14 ngày trước ngày đi. Số ngày chỉnh được trong chính sách giá.

Còn lại: đổi ngày, bớt khách tính phí theo điều khoản; đóng hồ sơ khi đã thu đủ và trả đủ.

## Câu hỏi cho Nghiệp

- Khôi phục tài khoản thành viên đại lý, đăng xuất mọi nơi khi đặt lại xác thực, diễn tập runbook, và chứng từ kế toán khi xoá dữ liệu CRM: chưa có story Jira riêng. Đưa vào báo cáo tuần PR-20 thứ Sáu, hay anh tạo story?

## Đã đăng (tech lead duyệt 10/12 ~21:15, đăng nguyên văn, bỏ cụm "(ảnh đính kèm)" vì không gửi ảnh)

- PR-42 comment 10817 · PR-38 comment 10818 · PR-44 comment 10819 · PR-41 comment 10820.
- Câu hỏi story cho khôi phục tài khoản / diễn tập runbook / chứng từ kế toán: gộp vào báo cáo tuần PR-20 thứ Sáu 12/12.
