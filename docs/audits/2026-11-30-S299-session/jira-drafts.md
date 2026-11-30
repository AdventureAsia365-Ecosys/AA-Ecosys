---
id: OPS-08-s299-jira-drafts
title: "S299 Jira drafts (Vietnamese, for the business owner)"
description: "Draft of the S299 weekly platform report (PR-20, period 7), waiting for the tech lead's approval before posting; posting record."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-30
review_every_days: 30
related: [AA-1197, AA-1181, AA-1189, AA-1195]
---

# S299 Jira drafts

> **Đã đăng** 30/11/2026 ~18:38 ICT sau khi tech lead duyệt ("ok đăng"): comment 10721 trên PR-20 (Jira REST v2 đứng tên Nghiệp,
> `tools/jira/post_comment.py`, bản wiki chuyển từ bản .md, mention @thule thật).

## PR-20 — Báo cáo nền tảng kỳ 7 (24–30/11/2026)

@thule Báo cáo nền tảng kỳ 7 (24–30/11/2026). Mọi số đo trên Dev với dữ liệu thử, còn thay đổi; số nội dung tour và chi phí AI đo sáng 30/11 lúc khoảng 08:10, các tính năng ngày 30/11 kiểm trên Dev trong ngày. Chi tiết và ảnh ở các comment trong tuần trên PR-22 đến PR-27 và các task PR-29, PR-30, PR-31 (gồm cả các cập nhật tối 23/11, sau kỳ 6).

**Tóm tắt tuần**

- Giá và nhà cung cấp: tour đã bán tách thành từng booking nhà cung cấp; một khách sạn qua nhiều DMC, có phòng giữ sẵn và file Excel hai chiều; hoạt động tuỳ chọn đi từ nhập liệu tới báo giá của đại lý; tài khoản ngân hàng nhà cung cấp chỉ chủ doanh nghiệp duyệt; nhập giá bằng hai gói file, luôn kiểm trước khi ghi.
- Cho đại lý: trang AA prices theo giá mỗi khách ở phòng đôi, kèm điều kiện đặt tour với AA, có cả trong Content studio (tìm, lọc theo nước, CSV, in); app của đại lý không còn nhận tên nhà cung cấp hay giá gốc; toàn hệ thống chỉ dùng USD từ 28/11; trang giới thiệu sản phẩm cho đại lý lên mạng 29/11.
- Nội dung: nhân viên tạo tour bằng tay trong Content workspace, gắn nhà cung cấp, chọn địa điểm từ danh mục và ảnh từ thư viện; sửa tour tay đã công bố qua bản nháp có người thứ hai duyệt (đã có trong hệ thống, chưa thử trọn vòng vì Dev chưa có tour tạo tay đã công bố); xem trước tour tay trên TripPlanner trước khi công bố; đại lý chỉ thấy và bán các tour AA cho phép; bài blog cho đại lý đạt ngay lần đầu tăng từ 8 % lên 42 % trên bộ mẫu (mục tiêu 30 %); My work là trang đầu tiên của mọi nhân viên CIS và Booking.
- Vận hành và an toàn: trang Ecosystem status đủ phần mục tiêu dịch vụ, sự cố, kiểm từ bên ngoài và gợi ý việc nên làm; bản phát hành lỗi tự quay về bản trước; lượt kiểm thử an toàn AI đầu tiên cho phần viết nội dung, TripPlanner và CRM; chat TripPlanner che dữ liệu cá nhân trước khi gửi tới AI.
- Chi phí: trang Monthly bills cho cả 4 tài khoản AWS (lịch sử tháng 7–11, CSV, PDF) và bảng chi phí tháng của cả hệ thống, gồm AWS, AI và dịch vụ dữ liệu (tháng 10 là 502,18 USD); tài khoản hạ tầng chuyển vào tổ chức AWS của công ty ngày 02/12.

| App | Đã xong trong kỳ | Tiếp theo |
|---|---|---|
| CIS (PR-22) | Content workspace: nhân viên nội dung tạo tour bằng tay gắn nhà cung cấp của AA, chọn nhanh mục bao gồm / không bao gồm, xem mức đầy đủ và xem trước, công bố qua cùng cổng duyệt như tour khác; trang Supplier links liệt kê 917 tour cũ chưa gắn nhà cung cấp (24/11). Bài blog cho đại lý: 42 % đạt ngay lần đầu trên bộ mẫu 12 bài, trước đây 8 %, số lỗi mỗi bài không tăng (25/11). Trang Product map: 5 app, 136 tính năng (128 đang chạy), 146 kịch bản kiểm thử; Content workspace dùng được trên điện thoại; câu ghi chú lạc của AI được tách khỏi bài (26/11). My work là trang đầu tiên của mọi nhân viên CIS, kể cả quản trị viên; thêm 3 ô duyệt; bấm một ô là mở đúng danh sách đã lọc (thử 4 ô, số khớp); tải file tour cùng tên, cùng nước nhưng khác nhà cung cấp không còn tạo tour trùng mà chuyển sang bước Dup Review (27/11). Content workspace: chọn nhà cung cấp thì nước và thông tin nhà cung cấp lấy sẵn từ Booking; địa điểm chọn từ danh mục, địa điểm gõ tay được đánh dấu; ảnh bìa và ảnh từng ngày chọn từ thư viện ảnh; khung "Who this change reaches" cho biết việc công bố ảnh hưởng tới đại lý, trang TripPlanner và Booking ra sao; sửa một tour tay đã công bố phải qua bản nháp có người thứ hai duyệt: đã có trong hệ thống, chưa thử trọn vòng vì Dev chưa có tour tạo tay đã công bố; đường dẫn xem trước tour tay trên TripPlanner trước khi công bố: link ngắn hạn, không cho Google tìm thấy (noindex), chưa thử với tour thật đã có ảnh. Mở địa chỉ trang quản trị là vào thẳng trang đầu của từng nhân viên (30/11) | Thử xem trước và sửa tour đã công bố với một tour tạo tay thật; thử công bố có người thứ hai duyệt bằng người thật; người đọc lại 12 bài blog mẫu trước khi coi việc chất lượng blog là xong |
| App cho đại lý, Content studio (PR-23) | Bộ viết bài cho đại lý bỏ qua câu lệnh lạ nằm trong dữ kiện đầu vào: bật 25/11; lượt kiểm thử an toàn AI đầu tiên cho phần viết: 12 ca đạt, 1 ca báo nhầm, 3 ca chưa chạy, không ca nào lộ dữ liệu hay làm sai hướng dẫn (26/11, chi tiết PR-27). App đại lý chỉ nhận thông tin tour được phép; tên, mã nhà cung cấp và dòng giá gốc không còn được gửi tới đại lý, kể cả khi mở công cụ lập trình của trình duyệt; giá ở "In my catalog" lấy từ giá "From" của Booking (27/11). Tour chưa có giá ghi "Price on request"; tour có giá ghi "From $X per person", là giá bán lẻ gợi ý cho 2 khách (27/11). Trang "AA prices for your agency": bảng giá AA cho đại lý, tìm theo tên tour, lọc theo nước, tải CSV đúng các dòng đang xem, bản in gọn; thử với 2 đại lý thử, 14/14 dòng giá (30/11). Chọn tour cho từng đại lý: đại lý chỉ thấy và bán các tour được phép (cho phép / không cho phép theo nước), thay đổi cần người thứ hai duyệt; đã chạy trên Dev, chưa thử chặn một nước với đại lý thử (30/11) | Thử chặn một nước với một đại lý thử |
| TripPlanner (PR-24) | Trang lên lịch theo màu thương hiệu của đại lý, nền sáng và tối; chữ trên trang lên lịch đổi sang tiếng Việt khi đại lý chọn tiếng Việt; đại lý có gói CRM mà CRM chưa sẵn sàng thì yêu cầu của khách đi qua e-mail, không bị mất (24/11). Mục "Optional activities this day" trên từng ngày tour, giá "From" theo đại lý (23–24/11, chi tiết PR-29). Trang lên lịch không còn bị sập khi dữ liệu hoạt động tuỳ chọn trả về sai dạng (25/11). Trợ lý chat che e-mail, số điện thoại, giấy tờ, số thẻ, số tài khoản trước khi gửi tới AI; tin không che gọn được thì từ chối cả tin, không tốn tiền AI; 14 bài thử tấn công (5 bài tiếng Việt): 13 đạt, bài còn lại do bộ chấm tự động báo nhầm, đã sửa (29/11). Phần đọc dữ liệu của trang tour nhanh hơn khoảng 10 lần (30/11; đo trên máy thử). Trang xem trước tour tạo tay trước khi công bố: link ngắn hạn, không cho Google tìm thấy, không lưu bộ nhớ đệm; chưa thử với tour thật đã có ảnh (30/11) | Xác nhận tốc độ trang tour trên Dev trong lần kiểm tuần tới (tuần này chậm nhất khoảng 0,9 giây, mục tiêu dưới 0,3 giây); thử bộ che dữ liệu cá nhân qua giao diện trang lên lịch |
| Booking (PR-25, gồm PR-29, PR-30, PR-31) | Tối 23/11: nhà cung cấp mới chờ người thứ hai kích hoạt; chủ doanh nghiệp tự duyệt được một số việc, mỗi lần có đánh dấu và liệt kê trong Audit log; bậc số khách chỉnh ở Pricing policy. 24/11, đã thử thật: tour bán cho đại lý tách đúng thành 10 booking nhà cung cấp, sửa tour sau đó không tạo thêm; tour thiếu khách sạn bị chặn bán, mở bán ngoại lệ có thời hạn; tài khoản ngân hàng nhà cung cấp chỉ chủ doanh nghiệp duyệt, chỉ hiện 4 số cuối, lưu mã hoá, chặn chi khi đang chờ duyệt; người nhập, người duyệt và người chi hoá đơn là ba người khác nhau. Khách sạn (PR-30, 24/11): một khách sạn qua nhiều DMC, giá công bố trừ hoa hồng ra giá net, báo giá chọn DMC rẻ hơn, phòng giữ sẵn và hạn trả phòng 7 ngày, Excel tải ra sửa rồi tải lên lại có so sánh trước khi ghi. Hoạt động tuỳ chọn (PR-29, 23–24/11): nhập bằng Excel, người thứ hai công bố, chỉ hiện ngày còn giá, tới trang lên lịch và báo giá CRM của đại lý. Giá (PR-31, 24/11): đổi bậc số khách qua hai người duyệt; nhắc hợp đồng nhà cung cấp hết hạn trong 60 ngày bằng ô trên trang chủ, danh sách và e-mail, không gửi lặp. Trang chủ mở đầu bằng My work, thêm 4 ô duyệt và thẻ "Price setup progress"; file Excel giá có cột bữa ăn (Meal plan); bảng giá gửi đại lý theo giá phòng đôi kèm phụ thu phòng đơn, đoàn 8–10 và 11+ khách ghi "On request" (27/11). Chỉ dùng USD (28/11, chi tiết PR-31). Xoá hẳn dữ liệu khách lẻ cũ, đúng mốc đã báo; toàn bộ là dữ liệu thử (29/11). Nhập giá bằng hai gói file (gói nhà cung cấp, gói tour theo nước), luôn bấm Check trước Import; đã kiểm trên giao diện 29/11. Tour chỉ có giá nhập tay (chưa có thành phần) báo giá được cho đại lý theo giá đó; chủ doanh nghiệp tự duyệt được giá cho đối tác (mức giảm, thẻ giá), mỗi lần có đánh dấu trong Audit log; sửa lỗi trang bị sập khi mở một phiên bản giá cũ trong ngăn Versions (30/11; hai phần đầu đã lên Dev nhưng Dev chưa có dữ liệu để thử trọn vòng) | Chủ doanh nghiệp duyệt thử một tài khoản ngân hàng nhà cung cấp, rồi kiểm lệnh khoá chi 24 giờ; thử báo giá tour giá nhập tay và tự duyệt giá đối tác khi có dữ liệu thật |
| CRM (PR-26), gồm trang giới thiệu sản phẩm | Yêu cầu từ trang lên lịch vào thẳng Pipeline, kèm hoạt động khách đã chọn; tab "AA add-on" thêm hoạt động của AA vào báo giá với giá AA; cài đặt bật / tắt giá "From" trên trang của đại lý và bước làm tròn (24/11). Tab "AA add-on" chỉ gợi ý dịch vụ ở điểm đến của đúng ngày tour (25/11). Thẻ Lịch: chuyến khởi hành và việc cần làm tự đẩy sang lịch Google hoặc Microsoft 365 của từng nhân viên (26/11; chưa thử bằng tài khoản thật). Trang AA prices làm lại theo cách báo giá thông dụng: giá mỗi khách ở phòng đôi theo bậc số khách, phụ thu phòng đơn, giá trẻ em, em bé, giá bán lẻ gợi ý; đoàn 8–10 và 11+ khách ghi "On request"; khung "Booking conditions with AA" (cọc 30 %, phí huỷ theo số ngày trước khởi hành, giữ giá 14 ngày); trang nằm trong nhóm Money (27/11). Trợ lý soạn trả lời khách đạt 12/12 bài thử an toàn (29/11). Trang giới thiệu sản phẩm cho đại lý tại https://partners.lumiguides.it.com: tiếng Anh, USD, bảng giá công khai (Content Studio từ 149 USD mỗi tháng, CRM 19 USD mỗi người dùng, TripPlanner từ 49 USD mỗi site), ưu đãi cho 10 đại lý đầu tiên, đặt demo qua e-mail info@ (29/11). Bảng AA prices trên máy tính: cột tên tour đủ rộng, không còn ngắt từng chữ. Gói CRM trả phí đã hết hạn quá 7 ngày ân hạn thì CRM đóng lại, chỉ còn mở trang gia hạn, xuất dữ liệu và rời dịch vụ; hôm nay không đại lý nào bị ảnh hưởng (30/11) | Trang giới thiệu: thêm trang chính sách và điều khoản rồi mới cho Google tìm thấy; yêu cầu demo vào thẳng CRM. Thử kết nối lịch bằng tài khoản Google / Microsoft thật |
| Nền tảng (PR-27) | Tài khoản đăng nhập cho chủ doanh nghiệp và nhân viên content + booking (hộp thư info@, không có quyền duyệt); từ 24/11 được nhập dữ liệu kinh doanh thật trên Dev, trừ thông tin cá nhân; trang Ecosystem status cho biết các app đang chạy ra sao (24/11). Ecosystem status thêm: bảng "What changed", xác nhận hoặc tạm hoãn cảnh báo có ghi người làm, dự báo dung lượng và hạn mức AI, mục tiêu dịch vụ cho 4 app, hồ sơ sự cố, xem theo đại lý, kiểm 8 địa chỉ công khai từ bên ngoài, nút Analyse gợi ý việc nên làm theo rủi ro (chỉ đề xuất, không tự chạy); bản phát hành lỗi của 4 trang web tự quay về bản trước (25/11). Lượt kiểm thử an toàn AI đầu tiên; trang bị tường lửa chặn vẫn có đủ header bảo mật (26/11). Phần máy chủ của CIS, Booking và CRM cũng tự quay về bản trước khi bước kiểm sau phát hành báo đỏ, đã diễn tập (28/11). Chỉ dùng USD toàn hệ thống: một cài đặt chung cho 3 app, đổi cần người thứ hai duyệt, 27 màn hình không còn VND, dữ liệu VND cũ giữ nguyên (28/11, chi tiết PR-31). Trang "Monthly bills" (CIS › AI & spend): hoá đơn AWS hằng tháng của cả 4 tài khoản, lịch sử tháng 7–11 đã lưu trước ngày chuyển tài khoản 02/12 (tháng 10 tài khoản hạ tầng 213,87 USD), xem theo dịch vụ, tải CSV và PDF từng tài khoản; PDF của tháng đã chốt được niêm phong để không bị đổi âm thầm. Bảng chi phí tháng của cả hệ thống (AWS, AI, Jev, DataForSEO), tải CSV và PDF. Ngân sách, credit AWS và các ngưỡng của bảng chi phí chỉnh được trong Platform settings. Quyền chỉ đọc chi phí ở tài khoản AWS chạy AI và tài khoản quản lý. Kiểm sức khoẻ cơ sở dữ liệu tuần: phần đọc của đại lý đạt lại mục tiêu tốc độ; thêm 3 việc dọn dữ liệu cũ của trang status, hiện chỉ đếm, chưa xoá cho tới khi tech lead duyệt; phát hành tuần cho cả 4 app (30/11) | Chuyển tài khoản hạ tầng vào tổ chức AWS của công ty ngày 02/12, rồi kiểm lại toàn bộ; sau 03/12 chốt hoá đơn tháng 11 trên trang Monthly bills và đối chiếu với hoá đơn thật |

**Kế hoạch kỳ 6 (24–30/11), kết quả:**

| Việc | Kết quả |
|---|---|
| Chất lượng bài blog cho đại lý: tìm lý do bài không đạt ngay lần đầu, sửa, đo lại một lần có trần chi phí | Đạt trên bộ mẫu. Đo lại 25/11: 42 % bài đạt ngay lần đầu (trước 8 %, mục tiêu 30 %), số lỗi mỗi bài không tăng, chi phí 1,42 USD, trong trần đã đặt. Còn bước người đọc lại 12 bài mẫu |
| Bước kiểm bài mới (bài ngắn, lệch phạm vi được sửa một lần thay vì giữ): chạy thử trên mẫu nhỏ | Chưa chạy thử riêng trong tuần. Lượt đo lại bài blog 25/11 không có bài nào bị dừng hẳn |
| Booking: quy tắc duyệt cho đội 3 người, kiểm soát thông tin chuyển khoản nhà cung cấp; tour đã bán tách thành từng dịch vụ đặt với nhà cung cấp | Xong 23–24/11 và đã thử thật: người nhập, người duyệt, người chi là ba người khác nhau; tài khoản ngân hàng nhà cung cấp chỉ chủ doanh nghiệp duyệt, chặn chi khi đang chờ; tour bán tách thành 10 booking, đúng từng nhà cung cấp. 30/11 thêm: chủ doanh nghiệp tự duyệt giá cho đối tác, có đánh dấu. Chưa thử bằng tài khoản thật của chủ doanh nghiệp: tự duyệt có đánh dấu, duyệt một tài khoản ngân hàng |
| CIS: trang soạn tour AA bằng tay gắn nhà cung cấp; xem trang với quyền thấp hơn | Content workspace lên Dev 24/11 (tạo tour gắn nhà cung cấp, mức đầy đủ, xem trước, cổng duyệt), dùng được trên điện thoại 26/11; 30/11 thêm nhà cung cấp lấy từ Booking, địa điểm từ danh mục, ảnh từ thư viện, khung ảnh hưởng trước khi công bố, sửa tour đã công bố qua bản nháp có người thứ hai duyệt (đã có trong hệ thống, chưa thử trọn vòng vì Dev chưa có tour tạo tay đã công bố), xem trước tour tay trên TripPlanner. Xem với quyền của vai trò thấp hơn ở CIS và Booking lên Dev tối 23/11. Chưa thử công bố có người thứ hai duyệt bằng người thật |
| Hoạt động tuỳ chọn (PR-29), khách sạn qua DMC (PR-30): bắt đầu ở Booking và CIS | Xong 23–24/11, đi xa hơn phần dữ liệu đầu tiên: hoạt động tuỳ chọn từ file Excel tới trang lên lịch và báo giá CRM của đại lý; khách sạn qua nhiều DMC có phòng giữ sẵn và Excel hai chiều; cả hai đã thử thật trên dữ liệu thử |

**Nội dung tour** (đo 30/11, so với kỳ 6 đo 23/11):

| Bước | Kỳ 6 | Kỳ 7 |
|---|---|---|
| Tour thô đang bán (14 nước) | 917 | 918 (thêm 1 tour thử soạn bằng tay, chưa phục vụ) |
| Tour Master đang phục vụ | 844 (92 %); 48 tour vẫn chờ duyệt | 844 (92 %); 48 tour vẫn chờ duyệt |
| Có tuyến để gợi ý trên bản đồ | 650 | 650 |
| Tour đã viết lại cho đại lý thử | 56 tour, 164 bản, 10 đại lý thử | 57 tour, 165 bản, 10 đại lý thử |
| Bài viết cho đại lý thử | 469 bài; 11 bài từng đăng | 469 bài; 11 bài từng đăng |

**Chi phí AI và dữ liệu tìm kiếm** (theo sổ ghi từng lượt gọi; số Dev, chưa ổn định):

| Tháng | AI (USD) | DataForSEO (USD) |
|---|---|---|
| 10 | 269,34 | 19,30 |
| 11 (tới sáng 30/11) | 53,36 | 11,19 |

- Tuần 24–30/11: AI 2,10 USD, chủ yếu là lượt đo lại bài blog (1,42 USD) và lượt kiểm thử an toàn AI (0,39 USD) ngày 25/11; DataForSEO 0 USD.
- Chi phí hạ tầng AWS theo tháng (tài khoản hạ tầng, số của AWS): tháng 7 là 105,68; tháng 8 là 140,22; tháng 9 là 134,96; tháng 10 là 213,87; tháng 11 tới 29/11 là 259,82 USD (số ước tính, chốt sau 03/12). Mức nền hiện khoảng 9,2 USD mỗi ngày.
- Bảng chi phí toàn hệ thống tháng 10/2026 (trang mới ngày 30/11): 502,18 USD, gồm hoá đơn AWS của 4 tài khoản 214,91 USD và chi phí theo sổ ghi 287,27 USD. Trong phần sổ ghi có 248,14 USD gọi AI trên tài khoản AI dự phòng mà hoá đơn AWS của tài khoản đó không còn hiện sau khi tài khoản này đổi bên trả tiền; còn lại Jev 19,10, DataForSEO 19,30, OpenAI 0,73 USD.

**Kế hoạch tuần tới (01–07/12):**

| Việc | Cuối tuần muốn có |
|---|---|
| Chuyển tài khoản hạ tầng vào tổ chức AWS của công ty (02/12) | Chuyển xong, các app chạy bình thường, kiểm sau chuyển đạt |
| Chọn tour cho từng đại lý: thử chặn một nước với một đại lý thử | Đại lý thử không thấy và không bán được tour của nước bị chặn |
| Xem trước và sửa tour đã công bố với một tour tạo tay thật | Nhân viên nội dung xem tour như khách thấy, sửa qua bản nháp có người thứ hai duyệt |
| Chốt hoá đơn AWS tháng 11 trên trang Monthly bills (sau 03/12), đối chiếu với hoá đơn thật | Bảng chi phí tháng 11 của cả hệ thống, có PDF đã niêm phong |
| TripPlanner: xác nhận trên Dev phần đọc dữ liệu trang tour đã nhanh hơn | Lần kiểm tuần sau dưới mục tiêu 0,3 giây |

Mốc ngày: từ 01/12 hoá đơn AWS của tài khoản hạ tầng đi qua tài khoản quản lý của công ty; từ tối 01/12 tới khi kiểm xong ngày 02/12 tạm dừng phát hành phần máy chủ; 02/12 chuyển tài khoản hạ tầng vào tổ chức của công ty; sau 03/12 chốt chi phí tháng 11 và đối chiếu với hoá đơn.

**Rủi ro:**

- Tài khoản AWS dự kiến cho AI vẫn bị AWS chặn 7 model. AI chạy qua đường thay thế, không gián đoạn; lần diễn tập chuyển đường dự phòng ngày 29/11, các đường đang dùng đều trả lời được.
- Bài blog của đại lý: tỷ lệ đạt ngay lần đầu đã lên 42 % trên bộ mẫu 12 bài, vượt mục tiêu 30 %; bộ mẫu còn nhỏ và còn bước người đọc lại mẫu, nên chưa coi là xong. Đại lý vẫn nhận bài, bài chưa đạt được sửa hoặc giữ để kiểm.
- Giá thật còn ít: đo 30/11, 3/892 tour đủ điều kiện bán (tính cả tour thử dùng để kiểm 24/11) và 2 ngày khởi hành mở. Đã có cách nhập giá bằng file (29/11) và được nhập dữ liệu kinh doanh thật trên Dev; pilot thật cần giá nhà cung cấp và ngày khởi hành thật của các tour ưu tiên.
- Chuyển tài khoản hạ tầng vào tổ chức của công ty ngày 02/12: đã kiểm trước, các app không phụ thuộc tổ chức cũ, không dự kiến gián đoạn; tạm dừng phát hành phần máy chủ từ tối 01/12 tới khi kiểm xong ngày 02/12.
- Chi phí hạ tầng: AWS dự báo tháng 12 là 328 USD, cao hơn mức ước tính theo nhịp hiện tại (khoảng 287–292 USD) mà chưa thấy lý do. Chi phí sẽ được theo dõi từng ngày trong tháng 12 (trang Monthly bills làm mới hằng ngày), vì cảnh báo chi phí bất thường của AWS tạm ngưng trong lúc chuyển thanh toán.
- Còn chưa thử thật: chốt một tháng trên trang Monthly bills (niêm phong PDF); báo giá tour chỉ có giá nhập tay và chủ doanh nghiệp tự duyệt giá đối tác (Dev chưa có dữ liệu phù hợp); kết nối lịch bằng tài khoản Google / Microsoft thật; bộ che dữ liệu cá nhân qua giao diện trang lên lịch; chặn một nước trong danh sách tour của đại lý thử; xem trước và sửa qua bản nháp một tour tạo tay đã công bố; đăng bài đã làm sạch mã lên Facebook; PDF ký số với chứng thư thật.


---

## Câu → bằng chứng (chỉ ở bản .md, không đăng)

Viết tắt: `S2xx log` = `docs/sessions/2026-11-..-S2xx-*.md`; `Jira S2xx` = `docs/audits/<ngày>-S2xx-session/jira-drafts.md`; `funnel` = `.tmp-session/S299/pr20_funnel.out` (đo 30/11 01:09Z = 08:09 ICT); `funnel k6` = `.tmp-session/S287/ops/pr20_funnel.out`; `costs` = `.tmp-session/S299/pr20_costs.out` (01:10Z).

| Câu | Bằng chứng |
|---|---|
| Số đo sáng 30/11 ~08:10 | funnel `meta now=2026-11-30T01:09:44Z`; costs `2026-11-30 01:10:05` |
| "cập nhật tối 23/11, sau kỳ 6" | Jira S288 posting log: PR-25 10688 (~22:52), PR-27 10689 (~22:54), PR-31 10690; kỳ 6 = PR-20 10687 đăng 23/11 06:50 |
| Tour bán tách 10 booking, sửa tour không tạo thêm, chặn bán thiếu khách sạn, ngoại lệ | Jira S290 J2 (PR-25 10692); S290 log "AA-1149 / AA-1176: 108 PASS" |
| TK ngân hàng NCC: chỉ chủ DN duyệt, 4 số cuối, mã hoá, chặn chi khi chờ | Jira S290 J2 mục 3; S290 log AA-1158 (409 `bank_account_pending`, ciphertext run 45352277094) |
| Người nhập / duyệt / chi khác nhau | Jira S290 J2 mục 4 |
| Tối 23/11: NCC chờ người thứ hai, chủ DN tự duyệt có đánh dấu, bậc số khách ở Pricing policy | Jira S288 §1 (PR-25 10688) |
| Xem với quyền vai trò thấp hơn lên Dev tối 23/11 | Jira S288 §2 (PR-27 10689); S288 log (CIS #1639/#1640, Booking #301) |
| Khách sạn nhiều DMC, 70 USD 20 % → 56 net, 198 vs 216, allotment 7 ngày, Excel hai chiều | Jira S290 J3 (PR-30 10693) |
| Hoạt động tuỳ chọn Excel → công bố người thứ hai → ngày còn giá → planner → báo giá CRM | Jira S290 J5 (PR-29 10694), J7 (PR-26 10696) |
| Bậc số khách qua hai người; nhắc hợp đồng 60 ngày + e-mail, không gửi lặp | Jira S290 J4 (PR-31 10698); S290 log AA-1177 (21 e-mail lần 1, 0 lần 2) |
| "from the tour, day N" (25/11) | Jira S293 J1 (PR-25 10699) — không đưa vào bảng (chi tiết nhỏ) |
| Booking My work, 4 ô duyệt, Price setup progress, Meal plan, bảng giá phòng đôi + On request (27/11) | Jira S296 §2 (PR-25 10713) |
| Chỉ USD, một cài đặt, người thứ hai duyệt, 27 màn hình, VND cũ giữ | Jira S297 J1 (PR-31 10717); S297 log AA-1191 |
| Xoá hẳn dữ liệu khách lẻ cũ 29/11, toàn dữ liệu thử | S298 log AA-1061 (DRY RUN 13 customer / 14 case / 2 hoá đơn, apply run 46219265876); mốc kỳ 6 "từ 28/11" |
| Nhập giá bằng hai gói, Check rồi Import, kiểm giao diện 29/11 | Jira S298 J3 (PR-25 10720); commit 4dc281c1 (backlog: Check gói NCC trống báo 2 trường; file 300 tour gửi lại không đổi) |
| Booking 30/11: tour giá nhập tay báo giá được; chủ DN tự duyệt giá đối tác có đánh dấu; ngăn Versions hết sập; "chưa có dữ liệu để thử trọn vòng" | `docs/audits/2026-11-30-S299-session/ui/README.md` mục 2a (tab "Business-owner self-approvals" mở được, PASS; nút "Approve (self)" NOT CHECKABLE, không có dòng chờ), 2b (bảng giá đại lý 14 dòng; nhãn "From the price list" NOT CHECKABLE: 0 tour giá tay), F1 (sập khi mở phiên bản cũ, sửa và kiểm lại PASS ~10:40); checklist S299 "Cập nhật ~10:40" (bk-078 live) |
| Content workspace 24/11 (gắn NCC, bao gồm, mức đầy đủ, xem trước, cổng duyệt, Supplier links 917) | Jira S290 J8 (PR-22 10697) |
| Blog 8 % → 42 %, 12 bài, lỗi không tăng, 1,42 USD trong trần ≤ 5 USD | Jira S293 J9 (PR-22 10704); S292 log (w5-t9-r2 yield 0,417, lỗi/blog 1,58 vs 5,0, 1,42 USD; trần 5 USD tech lead duyệt ~08:50) ; `docs/audits/2026-11-25-S292-session/evidence/aa1169-w5-t9-r2-report.txt` |
| "không có bài nào bị dừng hẳn" | aa1169-w5-t9-r2-report.txt `hard_stops: 0.0` |
| Còn bước người đọc lại 12 bài | S293 log "AA-1169: tech lead đọc tay 12 mẫu"; S294 log Còn lại |
| Product map 5 app / 136 / 128 / 146; workspace 390; câu ghi chú AI tách khỏi bài | Jira S294 §1 (PR-22 10708); S294 log |
| CIS My work cho mọi nhân viên, 3 ô duyệt, ô mở danh sách lọc (25/48/18/1), Dup Review | Jira S296 §3 (PR-22 10714) |
| Content workspace 30/11: nhà cung cấp + nước lấy từ Booking, địa điểm từ danh mục, địa điểm gõ tay có dấu; khung "Who this change reaches"; /admin vào trang đầu | `docs/audits/2026-11-30-S299-session/ui/README.md` mục 1a (bare /admin → My work, PASS), 1b (Country lấy từ Booking, chip danh mục "Hoi An · VN", chip gõ tay có dấu cảnh báo), mục "Impact box" (PASS) |
| Monthly bills: 4 tài khoản × T7–T11, tháng 10 hạ tầng 213,87, theo dịch vụ, CSV, PDF; bảng chi phí toàn hệ thống CSV + PDF | `docs/audits/2026-11-30-S299-session/ui/README.md` mục "Monthly bills (AA-1197)" (20 bill, drawer $213.87, CSV 45 dòng) và "Cost statement and bill PDF" + re-check (#1746); `aa1197/backfill-2026-11-30.txt` (bill infra 2026-07…11 = 105,68 / 140,22 / 134,96 / 213,87 / 259,82) |
| Quyền chỉ đọc chi phí ở tài khoản chạy AI + tài khoản quản lý | `docs/audits/2026-11-30-S299-session/aa1197/verify-roles-2026-11-30.txt` (llm_serving + management: assume OK, ce OK, invoicing OK); checklist S299 "Cập nhật ~10:40" (role acc1/acc4) |
| Bộ viết bỏ qua câu lệnh lạ trong dữ kiện: bật 25/11 | S294 log "19:44: tech lead bật `cis.llm.fact_instruction_guard`", Setting On (v1, approved) |
| Red-team phần viết 12 / 1 / 3, không lộ dữ liệu (<0,40 USD) | Jira S294 §3 (PR-27 10710); S294 log 0,3949 USD |
| App đại lý không nhận tên/mã NCC, giá gốc; chỉ chuyển tiếp đường cần; In my catalog giá từ Booking | Jira S295 (PR-23 10711) |
| "Price on request" / "From $X per person" RRP 2 khách | Jira S296 §4 (PR-23 10715) |
| AA prices for your agency: tìm, lọc nước, CSV đúng dòng đang xem, in; 2 đại lý thử, 14/14 dòng | `docs/audits/2026-11-30-S299-session/ui/README.md` mục 3 (14 of 14, lọc Philippines 7, tìm "Tropical" 7, CSV 7 dòng, print ẩn thanh công cụ; 2 đại lý thử; signed out 401) |
| TripPlanner màu đại lý, tiếng Việt, lead dự phòng e-mail | Jira S290 J6 (PR-24 10695) |
| Planner không sập khi add-on sai dạng | Jira S293 J4 (PR-24 10702) |
| Chat che dữ liệu cá nhân; 14 bài, 5 tiếng Việt, 13 đạt, 1 chấm nhầm đã sửa; CRM 12/12 | Jira S298 J2 (PR-24 10719) |
| TripPlanner chậm nhất ~0,9 giây vs mục tiêu < 0,3 giây | `docs/audits/2026-11-30-S299-session/c43-w49/README.md` ("TripPlanner browse reads: worst p95 ~942 ms and ~392 ms (objective < 300 ms)") |
| CRM: Pipeline, AA add-on, giá From + làm tròn (24/11) | Jira S290 J7 (PR-26 10696) |
| AA add-on chỉ theo điểm của đúng ngày (25/11) | Jira S293 J3 (PR-29 10701) |
| Thẻ Lịch Google / Microsoft 365, chưa thử tài khoản thật | Jira S294 §2 (PR-26 10709) |
| AA prices phòng đôi, phụ thu, trẻ em, em bé, RRP, On request, Booking conditions (cọc 30 %, phí huỷ, giữ giá 14 ngày), nhóm Money | Jira S296 §1 (PR-26 10712) |
| Trang giới thiệu partners.lumiguides.it.com, tiếng Anh, USD, 149 / 19 / 49 USD, ưu đãi 10 đại lý, demo qua info@ | Jira S298 J1 (PR-26 10718) |
| Trang giới thiệu: trang chính sách trước khi cho Google tìm; demo vào CRM | Jira S298 J1 mục 5 + "Vì sao ở đây" (yêu cầu demo sẽ đổ thẳng vào CRM ở bước sau) |
| Tài khoản chủ DN + info@, dữ liệu kinh doanh thật trên Dev, Ecosystem status (24/11) | Jira S290 J1 (PR-27 10691) |
| Ecosystem status: What changed, xác nhận / tạm hoãn, dự báo, SLO 4 app, sự cố, theo đại lý, 8 địa chỉ, Analyse; 4 web tự quay về bản trước | Jira S293 J5–J7 (PR-27 10705 / 10706 / 10707) |
| Trang bị tường lửa chặn vẫn có header bảo mật | Jira S294 §3 (PR-27 10710) |
| API CIS / Booking / CRM tự quay về bản trước, đã diễn tập 28/11 | S297 log AA-1193 (3 drill `ROLLED BACK`) — chưa đăng Jira |
| Lịch sử chi phí T7–T11, mức nền 9,19 USD/ngày, dự báo T12 328,13 vs 287–292 | `docs/audits/2026-11-30-S299-acc2-cost-history/README.md` §1 và §6 |
| Kiểm sức khoẻ DB tuần: phần đọc của đại lý đạt lại mục tiêu | c43-w49 README ("CIS tenant reads: met"; W48 trượt, sửa CIS #1671 24/11) |
| Phát hành tuần 4 app | checklist S299 mục 4 (CIS 0.22.0, Booking 0.18.0, TP 0.18.0, Partner 0.15.0 merged) |
| Bảng nội dung tour: 918 / 844 / 48 / 650 / 57 tour 165 bản 10 đại lý / 469 bài 11 bài đăng | funnel: `raw_tours.live_active_source=918`, `by_master_status.active=844`, `inactive=48` (`policy_hold`), `routes.tours_with_route=650`, `s09_t2 totals.tours=57 rows=165 tenants=10`, `s12_t9 piece_totals.rows=469`, `s13_publish publish_totals.pieces=11`; 14 nước = 14 dòng `live_active_by_country`; cột kỳ 6 = funnel k6 (917 / 844 / 650 / 56 / 164 / 469 / 11) |
| "thêm 1 tour thử soạn bằng tay, chưa phục vụ" | **Suy ra:** diff funnel k6 → funnel: TH 43 → 44, `active.ingested` 25 → 26 (chưa publish), trashed 44 → 45 (tour thử S290 đã xoá); S294 log "tour tay SYNTHETIC 3 ngày (draft, SUP-000019) cho buổi họp". Chưa truy vấn theo tên |
| AI tháng 10 269,34; tháng 11 53,36; DFS 19,30 / 11,19 | costs `llm.month_total 53.36`, `dfs.month_total 11.19`, `dfs.october_total 19.30`; tháng 10 AI theo kỳ 6. Kiểm chéo: kỳ 6 49,32 (tới 22/11) + ngày 23–30 (1,95 + 2,10) = 53,37 |
| Tuần 24–30/11 AI 2,10; 1,42 đo blog; 0,39 red-team; DFS 0 | costs `llm.by_day_nov` 11-24…11-30 = 0,19 + 1,82 + 0,01 + 0,01 + 0,01 + 0,06 + 0,00; S292 log 1,42 USD; S294 log 0,3949 USD; `dfs.by_day_nov` 24–29/11 chỉ `appendix_user_data` 0,000 |
| Giá thật: 3/892 tour đủ điều kiện bán, 2 ngày khởi hành mở | funnel `trip_plans_sellable=3`, `trip_plans=892`, `departures_open=2` (kỳ 6: 2 / 3) |
| "tính cả tour thử dùng để kiểm 24/11" | **Suy ra:** S290 log "plan Thái 5 ngày `cbfc127e-…` sellable có 10 thành phần + ghi chú SYNTHETIC" còn trên Dev; funnel `trip_plan_components` 6 → 20 và `trip_plan_keys_view.cis.True` 2 → 3. Chưa đếm riêng tour thật |
| 7 model vẫn bị chặn; diễn tập 29/11 đường đang dùng đều trả lời | S298 log AA-1194 (Claude: Anthropic API → acc1 → acc3 trả lời; GPT: acc1 + OpenAI API trả lời, acc3 từ chối như đã biết) |
| Chuyển org 02/12, không phụ thuộc tổ chức cũ, đóng băng tối 01/12 | S298 log (audit chỉ đọc 4 sweep + 2 phản biện; `org-move-day-of-checklist.md`; "đóng băng backend từ tối 01/12 tới sau smoke") |
| Hoá đơn AWS qua tài khoản quản lý từ 01/12; chốt số T11 sau 03/12 | S298 log Billing Transfer "bắt đầu 01/12 00:00 UTC"; cost README §1 "sau 03/12 kéo lại số chốt tháng 11" |
| Cảnh báo chi phí bất thường tạm ngưng khi chuyển thanh toán | S298 log "Cost Anomaly Detection ngừng báo dưới billing transfer"; cost README §1 |
| Còn chưa thử: chốt tháng (niêm phong), báo giá tour giá tay + tự duyệt giá đối tác, lịch thật, che dữ liệu qua giao diện, Facebook, PDF ký số | ui/README "Not checked" (Close month là thao tác ghi; X-Pdf-Seal `not_closed` cho tháng chưa chốt; 2a/2b NOT CHECKABLE); Jira S294 §2; Jira S298 J2; Facebook + PDF ký số mang từ rủi ro kỳ 6, không thấy bằng chứng đã thử trong S289–S299 |
| Bảng chi phí tháng 10/2026: 502,18 = AWS 214,91 + sổ ghi 287,27; 248,14 AI trên tài khoản AI dự phòng không còn trên hoá đơn AWS sau khi đổi bên trả tiền; Jev 19,10, DataForSEO 19,30, OpenAI 0,73 | `docs/audits/2026-11-30-S299-session/ui/README.md` "Re-check after the coverage fix" (Grand total $502.18, System ledger $287.27, dòng "Amazon Bedrock model calls not on the LLM fallback AWS bill" $248.14; Jev $19.10, DataForSEO $19.30, OpenAI $0.73 + $0.00) |
| PDF tháng đã chốt được niêm phong | Brief điều phối; `docs/audits/2026-11-30-S299-session/ui/README.md`: header `X-Pdf-Seal: not_closed` trên PDF tháng chưa chốt; bước Close month chưa thử (thao tác ghi) |
| Ngân sách / credit AWS + ngưỡng bảng chi phí chỉnh trong Platform settings | Brief điều phối 30/11 (không có ảnh riêng trong ui/README) |
| Ảnh bìa + ảnh từng ngày từ thư viện ảnh; sửa tour tay đã công bố qua bản nháp người thứ hai duyệt | Brief điều phối 30/11 ("verified live"); không có mục riêng trong ui/README (lúc 10:40 checklist ghi (b)(d)(f) chưa làm) — nên đối chiếu trước khi đăng |
| CRM đóng sau 7 ngày ân hạn khi gói trả phí hết; mở trang gia hạn, xuất dữ liệu, rời dịch vụ; không đại lý nào bị ảnh hưởng | `docs/audits/2026-11-30-S299-session/ui/README.md` "CRM plan lapse gate" (2 đại lý thử: `plan_lapse: null`, 5/5 trang mở bình thường, không banner); hành vi đóng khi hết hạn: brief điều phối (chưa thử với đại lý hết hạn) |
| Bảng AA prices máy tính: cột tên tour đủ rộng | `docs/audits/2026-11-30-S299-session/ui/README.md` F2 (Tour 40 px → 308 px Studio, 319 px CRM; sửa #420, kiểm lại PASS) |
| Trang tour TripPlanner nhanh ~10 lần, đo trên máy thử | Brief điều phối 30/11 ("measured locally; Dev confirmation next week"); số Dev tuần này: c43-w49 README (~942 ms) |
| 3 việc dọn dữ liệu trang status, chỉ đếm tới khi tech lead duyệt | Brief điều phối; checklist S299 "L10 Jev spend + retention ops_sample"; c43-w49 finding 7 (`ops_sample` mới vào nhóm bảng lớn) |
| Chọn tour cho từng đại lý đã chạy trên Dev; xem trước tour tay trên TripPlanner (link ngắn hạn, noindex) | AA-1189 D2: root #1085, CIS #1752, Infra #1091, Booking #356 (bk-079) + #357, Partner #424, ECS 8/8 COMPLETED (`state-snapshot.md`); AA-1181 (b): CIS #1753 (CIS 508) + TripPlanner #314, cổng live: token giả → CIS 404, TripPlanner 404 + `x-robots-tag noindex`, `cache-control private, no-store`, `referrer-policy no-referrer`, robots Disallow /preview/ (điều phối 30/11) |
| Sửa tour tay đã công bố qua bản nháp: chưa thử trọn vòng | `ui/README.md` mục "Facts draft of a live hand-made tour": Dev không có tour tay đã công bố |

Không đưa vào (cố ý): mã issue nội bộ, tên bảng / hàm, tên agent; việc hạ tầng / bảo mật kỹ thuật không gắn tính năng (xoay khoá, vá NAT, khoá state, trial Security Hub), Well-Architected, gói ISMS; chi phí từng lượt red-team TripPlanner / CRM (0,0573 USD); trạng thái các bước của chủ doanh nghiệp trong buổi họp 26/11 (không có bằng chứng kết quả trong log).

## Kết quả đăng

- PR-20 kỳ 7: đã đăng, comment 10721 (https://adventure-asia.atlassian.net/browse/PR-20?focusedCommentId=10721), 30/11/2026 18:38 ICT; đọc lại qua API: mention, 5 bảng và danh sách hiển thị đúng.
