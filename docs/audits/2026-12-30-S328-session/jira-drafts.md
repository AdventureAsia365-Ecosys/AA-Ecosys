### KAN-102 (nháp)
Dạ chị, em đã đưa xong lượt đầu của **nước Lào** vào CIS (môi trường Dev, số lấy ngày 30/12/2026).

| Kết quả Lào | Số tour |
| --- | --- |
| Tour mới, đã viết lại và lên catalogue | 66 |
| Tour mới, đã viết lại, chờ nhân viên xem | 20 |
| Tour trùng, lịch trình giống bản đang bán: giữ bài đang có, đổi sang SKU mới | 31 |
| Tour trùng, đã thay bằng nội dung mới | 2 |
| Tour trùng, đã thay nội dung, chờ nhân viên xem (tạm chưa bán) | 1 |
| Dòng trùng chờ nhân viên chọn thay hay tạo tour mới | 18 |

* **Tour thiếu lịch trình:** phần lớn đã được bổ sung từ trang web của nhà cung cấp.
* **Lý do 20 tour chờ:** có hoạt động với voi, hoặc nguồn thiếu ngày hay ghi hai thông tin khác nhau.
* **Giá nội bộ, tên và liên hệ nhà cung cấp:** hệ thống tự kiểm trước khi đăng, không đưa ra trang cho khách và đại lý.
* **Khi thay tour cũ:** bản cũ ngừng bán, dữ liệu dùng để gợi ý lịch trình được dựng lại từ nội dung mới; ảnh bìa và nhà cung cấp đi theo bản mới.

**Bước tiếp theo:** nhân viên xem danh sách cần kiểm (đính kèm), rồi làm tiếp 17 nước còn lại.

### KAN-101 (nháp)
Dạ chị, em đã nhập **48 nhà cung cấp** vào Booking (môi trường Dev, ngày 30/12/2026), có đủ địa chỉ và điều khoản thanh toán như chị đã ghi.

* **Mã mới:** mọi nhà cung cấp thật có mã liền mạch từ SUP-000001 đến SUP-000103. Các nhà cung cấp thử nghiệm đã được ẩn, nhân viên không còn thấy lẫn trong danh sách.
* **Chưa nhập 2 dòng**, chờ nhân viên xác nhận thông tin (tên hai công ty chỉ ghi trong bản đăng Jira).

### PR-36 (nháp)
Dạ chị, cập nhật CIS ngày 30/12 (bản Dev):

* **Nhập tour từ Excel an toàn hơn:** trước khi lưu, màn hình báo từng dòng còn thiếu gì. Dòng chưa đủ được giữ lại, sửa file rồi nhập lại dòng đó là được.
* **Tour trùng:** hệ thống đặt tour mới cạnh tour cũ để so, nhân viên quyết định được nhiều dòng một lần. Khi thay, ảnh, SKU và nhà cung cấp đi theo bản mới.
* **Giá nội bộ:** bài có ghi giá net, tên hoặc liên hệ nhà cung cấp sẽ bị giữ lại, không đăng. Em đã sửa 69 tour đang bán có thông tin này.

### PR-26 (nháp)
Dạ chị, cập nhật CRM ngày 30/12 (bản Dev):

* **Soạn báo giá:** đại lý gõ tên là tìm và chọn được tour của Adventure Asia, dùng được trên điện thoại.
