### KAN-102 (đã đăng, comment 10929)

Dạ chị, em đã đưa xong lượt đầu của *nước Lào* vào CIS (môi trường Dev, số lấy ngày 30/12/2026).

||Kết quả Lào||Số tour||
| Tour mới, đã viết bài và lên catalogue | 94 |
| Tour đã có, cùng chương trình: giữ bài đang bán, dùng SKU mới | 39 |
| Tour đã có, thay bằng chương trình mới của nhà cung cấp | 4 |
| Tour mới, đã viết bài, chờ hỏi nhà cung cấp | 1 |

* *39 tour giữ bài:* tour nào file mới có giá mới thì đã nhận giá mới, trong đó 13 tour có thêm mùa giá tới năm 2027 hoặc 2028. File mới ghi "không có bảng giá" cho 6 tour (LA-VTE-26071, LA-LPQ-26076, LA-LPQ-26077, LA-PKZ-26083, LA-LPQ-26091, LA-PKZ-26092) nên giá cũ, nếu có, được giữ lại.
* *Giá đại lý:* là giá nội bộ, không hiện cho khách và đại lý.

*Một tour chờ nhân viên hỏi nhà cung cấp, LA-VTE-26085:* file ghi 6 ngày, tài liệu của nhà cung cấp ghi 7 ngày và chỉ có một đợt khởi hành 3 đến 9 tháng 10 với giá khuyến mãi. Cần hỏi tour còn bán không và ngày khởi hành mới. Tour nằm ở trang Review Queue, câu hỏi ghi sẵn trong ô "Cần kiểm tra".

*30 dòng chưa nạp vì cần hỏi nhà cung cấp:*
* *5 dòng là chỗ ở hoặc địa điểm, chưa có chương trình:* LA-VTE-26001, 26002, 26005, 26006; LA-LPQ-26004.
* *21 dòng có link hỏng hoặc nội dung trang khác với file:* LA-LPQ-26098, 26103, 26104, 26105, 26108, 26109, 26110, 26120, 26121, 26126, 26135, 26138, 26142, 26145, 26152, 26154, 26169, 26174, 26178, 26181, 26182.
* *4 dòng có mùa giá đã hết:* LA-VTE-26043; LA-LPQ-26044, 26046, 26047.

*1 tour đã nạp cần bổ sung:* LA-PKZ-26003 (thiếu thời lượng, lịch trình chỉ một câu).

*Bước tiếp theo:* nhân viên hỏi nhà cung cấp về LA-VTE-26085 và bổ sung 30 dòng trên vào file để nhập lại; em làm tiếp 17 nước còn lại.

### KAN-101 (đã đăng 30/12/2026, comment 10926)
Dạ chị, em đã nhập **48 nhà cung cấp** vào Booking (môi trường Dev, ngày 30/12/2026), có đủ địa chỉ và điều khoản thanh toán như chị đã ghi.

* **Mã mới:** mọi nhà cung cấp thật có mã liền mạch từ SUP-000001 đến SUP-000103. Các nhà cung cấp thử nghiệm đã được ẩn, nhân viên không còn thấy lẫn trong danh sách.
* **Chưa nhập 2 dòng**, chờ nhân viên xác nhận thông tin (tên hai công ty chỉ ghi trong bản đăng Jira).

### PR-36 (đã đăng 30/12/2026, comment 10927)
Dạ chị, cập nhật CIS ngày 30/12 (bản Dev):

* **Nhập tour từ Excel an toàn hơn:** trước khi lưu, màn hình báo từng dòng còn thiếu gì. Dòng chưa đủ được giữ lại, sửa file rồi nhập lại dòng đó là được.
* **Tour trùng:** hệ thống đặt tour mới cạnh tour cũ để so, nhân viên quyết định được nhiều dòng một lần. Khi thay, ảnh, SKU và nhà cung cấp đi theo bản mới.
* **Giá nội bộ:** bài có ghi giá net, tên hoặc liên hệ nhà cung cấp sẽ bị giữ lại, không đăng. Em đã sửa 69 tour đang bán có thông tin này.

### PR-26 (đã đăng 30/12/2026, comment 10928)
Dạ chị, cập nhật CRM ngày 30/12 (bản Dev):

* **Soạn báo giá:** đại lý gõ tên là tìm và chọn được tour của Adventure Asia, dùng được trên điện thoại.
