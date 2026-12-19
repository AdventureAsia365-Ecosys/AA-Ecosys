# Nháp Jira S316 (19/12/2026) — ĐÃ ĐĂNG sau khi Nghiệp duyệt ("Đăng cả 5", 19/12)

Sinh bởi `tools/session/jira_drafts.py` từ bản ghi phiên, rồi sửa tay khi chốt phiên. Bản tự sinh gắn nhầm epic: Tour sync vào
PR-24 (TripPlanner), shell CRM vào PR-27, GL-12 bị loại. Bản dưới đã gắn lại theo epic từng app: PR-22 CIS, PR-25
Booking, PR-26 CRM, PR-27 Nền tảng; ảnh theo SKU vẫn ở CON-44. Không tag ai: chỉ báo cáo tuần PR-20 của thứ Sáu mới tag.
Mọi số liệu lấy từ snapshot cuối phiên (19/12 19:20) và từ các lượt kiểm live trong phiên.

---

## 1. PR-22 (CIS — Nội dung & pipeline)

Dạ chị, cập nhật CIS 19/12 (bản Dev):

* **Trang Tour sync** đã có trong Data coverage, kèm một dòng trên trang Hôm nay của quản trị viên. Trang cho biết dữ liệu tour ở các app có khớp với bản đã duyệt không, và lần kiểm gần nhất là lúc nào.
* **97 tour mới của đợt nạp sheet** đều đã qua bộ kiểm câu chữ (không nhắc tới "nguồn", không hứa bữa ăn bị loại trừ) và bộ kiểm ngày: 0 lỗi. Tour Wuling Sixiu đã được viết lại đúng ngày 3 theo lịch trình gốc.

## 2. CON-44 (Photo folder)

Dạ chị, cập nhật ảnh 19/12 (bản Dev):

* Hệ thống giờ tự ghép ảnh trong các kho ảnh địa điểm (Laos, Sri Lanka, Thái Lan, Việt Nam): 80% ảnh đã có địa điểm hoặc gợi ý địa điểm, số còn lại vào hàng chờ duyệt.
* Ảnh để nhầm nước được gắn cờ để người xem lại, ví dụ ảnh Campuchia nằm trong kho Thái Lan, ảnh Maldives nằm trong kho Sri Lanka. Ảnh bị gắn cờ không được dùng làm ảnh bìa cho tới khi duyệt.
* Thư mục ảnh tour chưa ghép được còn 11 trên 199. Philippines ghép được 17 trên 18.

## 3. PR-25 (Booking)

Dạ chị, cập nhật Booking 19/12 (bản Dev):

* **Bảng giá tour tới 2 năm:** một bản giá phủ được tối đa 2 năm, và lặp sang năm sau bằng một nút. Giới hạn 2 năm do quản trị viên chỉnh trong phần cài đặt.
* **Chỉ Admin được duyệt:** giá, nhà cung cấp, hợp đồng, hoá đơn và các mục cần duyệt khác giờ chỉ Admin duyệt được. Vai Sản phẩm & vận hành chỉ nhập liệu và không còn thấy nút duyệt.
* **Nhiều DMC cho một tour:** AA chọn cho đại lý thấy giá của một DMC hay của tất cả, và chỉnh riêng được cho từng đại lý. Đại lý không bao giờ thấy tên DMC.
* **Khách sạn theo từng đêm:** AA gán được khách sạn riêng cho một đêm của tour, chỉ khi khách sạn đúng điểm đến và đúng hạng sao. Sau đó AA chọn cho đại lý thấy khách sạn của DMC, khách sạn của AA hay cả hai. Đại lý không thấy tên khách sạn hay tên nhà cung cấp.

Cả bốn phần đã thử trọn vòng trên Dev, với tour thử và đại lý thử.

## 4. PR-26 (CRM cho đại lý)

Dạ chị, cập nhật CRM 19/12 (bản Dev):

* **Một thanh menu và một thanh trên cùng** chung cho CRM và Content studio. Đã kiểm trên máy tính và điện thoại, nền sáng và tối, không có lỗi truy cập. Người chỉ có một trong hai app thấy lời mời dùng app còn lại.
* **Đăng nhập vào CRM trước:** trang Hôm nay giờ có ngay dữ liệu Content studio, không còn báo "không trả lời".
* **Gỡ một thành viên đại lý:** hộp thư của người đó ngắt ngay, thư đang chờ gửi bị chặn, nhật ký truy cập ghi lại việc này.

## 5. PR-27 (Nền tảng)

Dạ chị, cập nhật Nền tảng 19/12 (bản Dev):

* **Đã chạy thử tải** hệ thống nội dung và trang lên lịch trình: 3.841 lượt gọi, 95% lượt phản hồi dưới 0,5 giây, 0 lỗi. Thêm một mục trong danh sách kiểm trước khi mở cho khách thật đã đạt (5/26 mục).

---

## Không lên Jira (việc kỹ thuật / nội bộ)

- Sửa guard làm bước Docs sync trên master đỏ.
- Guard chống giá trị cố định trong code (Booking, CIS).
- Quy tắc cho tài khoản thử tạo bản giá nháp (chỉ trên Dev).
- Bài học, guard ship và quy trình phiên.

## Kết quả đăng

Đăng 19/12 bằng `tools/jira/post_comment.py --post` (đứng tên tech lead), nguyên văn như trên:

- PR-22: comment 10853
- CON-44: comment 10854
- PR-25: comment 10855
- PR-26: comment 10856
- PR-27: comment 10857
