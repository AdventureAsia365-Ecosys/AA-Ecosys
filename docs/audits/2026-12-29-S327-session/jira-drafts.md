# Nháp Jira S327 (29/12/2026) — ĐÃ ĐĂNG 19:55, tech lead duyệt 29/12

Quét Jira 29/12 18:50: hai việc mới của chị Thư (KAN-101, KAN-102), chưa có comment nào. Không tag ai.

## 1. KAN-102 — Nội dung tour mới

Dạ chị, em đã đọc hết file và so từng tour với toàn bộ tour đang có trong CIS. *Chưa đưa tour nào vào hệ thống.*

| Kết quả | Số dòng |
|---|---|
| Tổng số dòng trong file (18 nước) | 1.222 |
| Trùng với tour đang có (đều của một nhà cung cấp Lào) | 47 |
| Trùng với tour đã xoá khỏi CIS | 4 |
| Lặp lại một dòng khác trong chính file | 20 |
| Không phải tour (khách sạn, vé, thông báo lễ hội) | 32 |
| Còn lại, xem là sản phẩm mới | khoảng 1.119 |

* *Tour trùng:* 42 tour sẽ lấy nội dung mới thay nội dung cũ như chị dặn. 5 tour em tạm giữ bản cũ, vì lịch trình mới ngắn hơn nhiều: TH-CEI-26029, TH-CNX-26066, LA-PKZ-26072, LA-LPQ-26081, LA-LPQ-26087.
* *Thiếu lịch trình:* khoảng 200 tour có ô lịch trình trống hoặc chỉ ghi "xem link", riêng Lào 93 tour. Các tour này chưa viết lại được.
* *Giá nội bộ và thông tin liên hệ:* một số ô có ghi giá net, giá đại lý, email hoặc số điện thoại. Em sẽ lọc ra trước khi nhập, không để lộ ra trang cho khách và đại lý.

*Bước tiếp theo:* bổ sung phần kiểm tra tự động khi nhập file, rồi nhập thử nước Lào trước. Lào ổn thì làm tiếp 17 nước còn lại.

*Nhờ chị giúp:*
# Xin nhà cung cấp lịch trình của các tour đang thiếu, ưu tiên Lào.
# Xem 5 tour ở trên: chị có bản đầy đủ hơn không, hay giữ bản cũ?
# 4 tour trùng với tour đã xoá (LA-LPQ-26050, LA-LPQ-26051, LA-LPQ-26055, LA-VTE-26028): chị có muốn bán lại không?

## 2. KAN-101 — Danh sách nhà cung cấp

Dạ chị, em đã chuyển danh sách sang mẫu nhập của Booking và cho hệ thống đếm thử. *Chưa nhập vào hệ thống.*

* Danh sách có 50 dòng: 49 nhà cung cấp mới, 1 dòng có lỗi cần sửa.
* Mẫu nhập hiện chưa có cột địa chỉ và điều khoản thanh toán. Em sẽ thêm hai cột này để không mất thông tin chị đã ghi.

*Bước tiếp theo:* thêm cột, đếm lại, rồi mới nhập.

## 3. PR-36 — CIS, sửa tour

Dạ chị, cập nhật CIS ngày 29/12 (bản Dev):

* *Đăng nhập xong là vào trang Hôm nay,* thấy ngay việc cần làm của mình.
* *Chọn tour bằng tên:* ở các trang có danh sách tour, gõ tên rồi chọn, không phải dán mã.
* *Bảng danh sách dễ dùng hơn:* chọn tất cả được trên điện thoại, sắp xếp cột được bằng bàn phím.

## 4. PR-25 — Booking

Dạ chị, cập nhật Booking ngày 29/12 (bản Dev):

* *Trang chính sách giá dễ đọc hơn:* chia theo từng phần, mỗi quy định có ô nhập riêng và ghi bằng lời.
* *Mùa giá có trang riêng:* xem theo dòng thời gian trong năm.
* *Ngày lễ chép được từ năm trước:* không phải nhập lại từng ngày.

## 5. PR-26 — CRM cho đại lý

Dạ chị, cập nhật CRM ngày 29/12 (bản Dev):

* *Trang Hôm nay của nhân viên mở nhanh hơn:* số liệu tải trong khoảng 0,3 giây, trước đó 2,5 đến 3 giây.
* *Tên nhân viên và giờ:* các trang quản lý hiện tên người thay cho mã, giờ theo múi giờ của người xem.

*Trợ lý AI trong CRM:* đã có trang theo dõi cho nhân viên. Trợ lý vẫn đang tắt, chưa mở cho đại lý.

## 6. PR-24 — TripPlanner

Dạ chị, cập nhật TripPlanner ngày 29/12 (bản Dev):

* *Trang lên lịch trình mang thương hiệu của đại lý:* đại lý tự thêm logo và lời giới thiệu.
* *Trang tour hiện tên tour và phần viết riêng của đại lý,* nếu đại lý đã viết.

## Câu → bằng chứng (nội bộ, không đăng)

| Câu | Bằng chứng |
|---|---|
| Số liệu KAN-102 | hai cách so độc lập + một lượt phản biện 29/12; 1.222 dòng với 1.127 tour CIS (65 đã xoá) |
| KAN-101: 49 mới, 1 lỗi | đếm thử trên Booking Dev, không ghi |
| Trang Hôm nay | CIS #2038; live |
| Chọn tour bằng tên, chọn tất cả, sắp xếp | CIS #2040, #2042, #2045; live 1440/390 (thao tác chọn: trang chạy đánh giá) |
| Chính sách giá, mùa cao điểm | Booking #562, #564, #569, #570, #571, #574; live EN/VI |
| CRM trang Hôm nay, tên, giờ | Partner #641, #648, #650, #651; live 244–298 ms |
| Trợ lý đang tắt | Partner #640; live |
| Logo, lời giới thiệu, trang tour của đại lý | CIS #2037, #2039, TripPlanner #399, Partner #643, #647; live |

## Đã đăng

| Issue | Comment |
|---|---|
| KAN-102 | 10920 |
| KAN-101 | 10921 |
| PR-36 | 10922 |
| PR-25 | 10923 |
| PR-26 | 10924 |
| PR-24 | 10925 |
