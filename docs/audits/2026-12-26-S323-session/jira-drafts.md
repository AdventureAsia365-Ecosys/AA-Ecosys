# Nháp Jira S323 (26/12/2026) — đã duyệt và đăng

Quét Jira từ lần đóng trước: không có issue hay câu hỏi mới. Ba nháp dưới chỉ nói phần đã lên Dev ngày 26/12.
Không tag ai.

## 1. PR-36 — CIS, ảnh tour

Dạ chị, cập nhật ảnh tour ngày 26/12 (bản Dev):

* *Ảnh bị loại thì không xem được nữa:* khi nhân viên loại một ảnh trong CIS, đường dẫn của ảnh đó bị đóng sau vài giây, kể cả với người đã có sẵn đường dẫn. Loại nhầm thì hoàn tác được, ảnh hiện lại.
* 278 ảnh đã bị loại từ trước cũng đã được đóng.
* *Ảnh tải từ nơi riêng:* trang lên lịch trình (TripPlanner) và Booking giờ tải ảnh từ một địa chỉ riêng cho ảnh, không đi qua hệ thống nội dung (CIS).

*Chưa làm:* thử tắt hẳn CIS để chứng minh ảnh vẫn hiện.

## 2. PR-25 — Booking

Dạ chị, cập nhật Booking ngày 26/12 (bản Dev):

* *Tách dữ liệu giữa các đại lý ngay trong cơ sở dữ liệu:* mỗi đại lý chỉ đọc và sửa được dữ liệu của chính mình (báo giá, giữ chỗ, hoá đơn...). Trước đây việc này do phần mềm kiểm; giờ cơ sở dữ liệu chặn thêm một lớp. Đã kiểm: đại lý thử này đọc được 0 dòng của đại lý thử khác.
* *Diễn tập bán trọn vòng* chạy lại sau thay đổi trên: 46/46 bước đạt.
* *Trang nhà cung cấp:* bố cục mới, thông tin chính ở trên, hoạt động gần đây rút còn 5 dòng kèm đường dẫn tới nhật ký đầy đủ.

## 3. PR-26 — CRM cho đại lý, gồm trang giới thiệu sản phẩm

Dạ chị, cập nhật ngày 26/12:

* *CRM bán được cho đại lý 1 người:* gói CRM tính theo số người dùng, tối thiểu là 1. Đã thử với một đại lý thử: 1 người dùng, giá niêm yết 19 USD mỗi tháng (giai đoạn ra mắt vẫn miễn phí phí gói); mời người thứ hai thì hệ thống báo đã đủ số người.
* *Trang giới thiệu partners.lumiguides.it.com:* phần giá còn một bảng chọn duy nhất (số người dùng, gói, trả theo tháng hoặc năm). Khách bấm đặt lịch demo thì phần ước tính đi kèm trong email.
* Trang ghi rõ thời gian trả lời là 2 ngày làm việc. Thư của đại lý gửi về sales@, thư về bảo mật gửi về admin@.

## Đã đăng

Tech lead duyệt, đăng nguyên văn tối 26/12 (đầu S324): PR-36 comment 10909, PR-25 comment 10910, PR-26 comment 10911. Sau khi đăng, bước "tắt hẳn CIS" trong nháp PR-36 đã làm xong (docs/audits/2026-12-26-S324-game-day-photos/).

## Câu → bằng chứng (nội bộ, không đăng)

| Câu | Bằng chứng |
|---|---|
| Ảnh bị loại đóng sau vài giây, hoàn tác | CIS #1984 b4aac1c8; 200 → 403 sau 6 giây → 200 |
| 278 ảnh cũ | bản ghi phiên: 278/278 đã đóng, 0 lỗi |
| Ảnh tải từ nơi riêng | cài đặt host ảnh = cdn từ 15:38; kiểm TripPlanner và Booking; root #1467 |
| Tách dữ liệu đại lý | Booking #544 13756f59, bk-111; 15/15 bảng, 0 dòng |
| 46/46 | diễn tập B2B sau deploy, comment ở AA-1479 |
| Trang nhà cung cấp | Booking #542 ccd7ca27; kiểm live 1440 và 390 |
| CRM 1 người, 19 USD | AA-1371: báo giá 1 x 19.00; lời mời thứ hai bị từ chối |
| Trang giới thiệu | AA-Website #7, #9; kiểm live 1440 và 390 |
