# Jira PR: lượt gọn (phương án A, S309, nháp cho anh duyệt)

1. **10 comment:** 6 comment chốt epic (PR-22…PR-27) + 4 comment đóng (PR-14, PR-31, PR-33, PR-34).
2. **4 issue chuyển Done:** PR-14, PR-31, PR-33, PR-34. Epic giữ trạng thái hiện tại, PR-9 giữ nguyên.
3. **9 story mới**, chỉ cho việc đang làm / làm tiếp: CIS 2, Portal đại lý 1, TripPlanner 2, Booking 2, CRM 2, Nền tảng 0.
4. Nhóm đã xong KHÔNG tạo story: chỉ liệt kê trong comment chốt epic. Story mới không có comment tới khi có thứ ship.

Thay cho các nháp cũ: `jira-restructure.md` (54 story) và `jira-drafts.md` §1–§2 KHÔNG đăng. Không có gì được đăng; file này chỉ là nháp.

Khi đăng: thay `@thule` bằng mention node; thay `<key>` trong dòng cuối mỗi comment epic bằng key story vừa tạo; mô tả story = dòng "Xong khi" + phạm vi; mỗi story mới có issue Linear với dòng `Jira: <key>`.

---

## PR-22 — CIS

**Comment chốt epic**
```text
@thule Dạ chị, các phần CIS sau đã xong, mở được trên bản Dev:
- Nội dung tour Master (cả catalogue viết lại bằng bộ viết mới): CIS admin › AA Catalogue.
- Duyệt tour, có người duyệt và hạn cho từng tour: AA Catalogue › Review Queue.
- Địa điểm, bản đồ và thẻ địa điểm: CIS admin › Place cards.
- Dữ liệu tìm kiếm cho tour và blog, tự làm mới hằng tháng: SEO Intelligence › Research.
- Kiểm chất lượng viết AI mỗi tuần: CIS admin › Writing Lab.
- Chi phí AI, trần chi, ngưỡng, báo cáo, tài liệu: Spend, AI providers, Platform › Settings, Reports, Docs.
- E-mail trả lời về đúng hộp thư: chi tiết ở PR-34.
Từ nay cập nhật CIS đi vào hai story bên dưới: <key> Soạn tour bằng tay và ảnh tour; <key> Trang việc hằng ngày cho nhân viên.
```

**Story mới 1 — CIS: Soạn tour bằng tay và ảnh tour**
- Xong khi: nhân viên nội dung tạo một tour 3 ngày từ trang trắng và công bố qua người duyệt thứ hai; một nước được nhập ảnh bằng file mẫu và ảnh bìa nước, ảnh bìa tour, ảnh trong bài hiện trên catalogue.
- Phạm vi:
  - Tạo tour từ trang trắng, chọn nhà cung cấp, xem trước, công bố qua người duyệt thứ hai.
  - Sửa tour đã đăng thành bản nháp, có lịch sử sửa.
  - Ảnh tour: đồng bộ từ Drive, file nhập ảnh có chạy thử, ảnh bìa nước và tour.
  - Tải và cắt ảnh ngay trong trình soạn tour.

**Story mới 2 — CIS: Trang việc hằng ngày cho nhân viên nội dung và bàn B2B**
- Xong khi: một nhân viên đăng nhập bằng tài khoản riêng với vai trò Content + B2B desk, thấy đúng việc của mình trên Today, mở được trang nội dung và bàn B2B.
- Phạm vi:
  - Trang Today gom việc của từng người.
  - Vai trò Content + B2B desk gán cho tài khoản thật, chỉ thấy trang đúng vai trò.
  - Link "Your job here" mở hướng dẫn theo vai trò.

---

## PR-23 — Portal đại lý / Content studio

**Comment chốt epic**
```text
@thule Dạ chị, các phần Portal đại lý sau đã xong, mở được trên bản Dev:
- Một app cho đại lý, đăng nhập một lần, Content studio và CRM theo gói, EN/VI, dùng được trên điện thoại: portal.lumiguides.it.com.
- Marketplace (lọc tour, giá "From $X per person", báo khi AA ngừng / bán lại tour): Content studio › Marketplace.
- Viết lại tour theo giọng thương hiệu: Content studio (chi tiết ở PR-17).
- Bài viết, đăng WordPress và Facebook (đã đăng thử trên site và Page thử), tải về: Content studio › Bài viết.
- Nhãn "AI-assisted" trên bài AI viết; Điều khoản và Quyền riêng tư: portal.lumiguides.it.com/legal/partner-terms.
- Đại lý duyệt tour trước khi lên trang của mình: Content studio › My Tours.
- Gói, hạn mức AI và hoá đơn tháng: CIS admin › Plans & add-ons; đại lý xem và xin thêm ở Account › Add-ons.
- AA quản lý đại lý (tạm ngưng, khôi phục, xem như đại lý): CIS admin › Platform › Tenants (chi tiết ở PR-18).
Từ nay cập nhật Portal đại lý đi vào story bên dưới: <key> Content studio theo vai trò và trang đầu cho đại lý.
```

**Story mới — Portal đại lý: Content studio theo vai trò và trang đầu cho đại lý**
- Xong khi: mỗi vai trong đại lý chỉ thấy nút mình được dùng; trang đầu của đại lý gom tour, giá AA và việc CRM; tạo và đăng bài ngay trong My Content.
- Phạm vi:
  - Nút và trang theo vai trong đại lý; vai chỉ xem không sửa được gì.
  - Trang đầu cho đại lý: tour, giá AA, việc CRM trên một trang.
  - Tạo và đăng bài ngay trong My Content.

---

## PR-24 — TripPlanner

**Comment chốt epic**
```text
@thule Dạ chị, các phần TripPlanner sau đã xong, mở được trên bản Dev:
- Trang chủ, 14 nước, trang từng nước và trang tour (lịch trình, bản đồ, ảnh): tripplanner.lumiguides.it.com.
- Trình lên lịch trên bản đồ, chia sẻ, in, tải lịch: tripplanner.lumiguides.it.com/plan.
- Trang của đại lý mang tên, màu, ngôn ngữ của đại lý; đại lý tự chỉnh ở trang "Trip planner" trong app đại lý.
- Yêu cầu của khách tới đúng đại lý qua CRM, e-mail hoặc hệ thống riêng; trang "Trip planner" ghi đã giao hay chưa.
- Nhãn AI, mục "Use of AI" trong điều khoản (tripplanner.lumiguides.it.com/terms), giới hạn lượt và nút tắt AI.
Từ nay cập nhật TripPlanner đi vào hai story bên dưới: <key> Trợ lý chat lên lịch trình; <key> Trang chia sẻ chuyến và trang bắt đầu của đại lý.
```

**Story mới 1 — TripPlanner: Trợ lý chat lên lịch trình và an toàn dữ liệu khách**
- Xong khi: trợ lý chat chỉ đề xuất tour và địa điểm của AA, che hoặc từ chối thông tin cá nhân trước khi tới AI, kiểm thử tấn công đạt, có công tắc bật/tắt theo từng đại lý, và lần dọn dữ liệu ghi tạm đầu tiên đã chạy thật.
- Phạm vi:
  - Chat lên lịch, đưa đề xuất vào chuyến đi bằng một nút.
  - Che hoặc từ chối thông tin cá nhân; kiểm thử tấn công.
  - Công tắc bật/tắt theo từng đại lý.
  - Dọn dữ liệu ghi tạm theo hạn.

**Story mới 2 — TripPlanner: Trang chia sẻ chuyến, trang bắt đầu của đại lý và trung tâm pháp lý**
- Xong khi: link chuyến chia sẻ có tên, bản đồ, ảnh xem trước và nút liên hệ đại lý; đại lý có trang bắt đầu riêng với planner chỉ gồm tour của mình; điều khoản và quyền riêng tư theo một bố cục chung có mục AI.
- Phạm vi:
  - Trang chia sẻ chuyến: tên, bản đồ, ảnh xem trước, nút liên hệ đại lý.
  - Trang bắt đầu riêng của đại lý, planner chỉ gồm tour của đại lý.
  - Trung tâm pháp lý một bố cục, có mục AI.

---

## PR-25 — Booking

**Comment chốt epic**
```text
@thule Dạ chị, các phần Booking sau đã xong, mở được trên bản Dev:
- Hồ sơ chuyến đi và đề xuất cho đại lý: Booking › Trip cases.
- Nhà cung cấp và hợp đồng, nhập bằng Excel, dải Readiness: Supply › Suppliers.
- Khách sạn, dịch vụ, hoạt động tuỳ chọn, cột "Sellable": Supply › Hotels, Services, Add-ons.
- Giá tour, file giá trọn gói của DMC: Pricing › Price setup (chi tiết ở PR-31).
- Quy trình B2B từ lúc đại lý xin giá tới xác nhận và tiền cọc: Booking › B2B desk (chi tiết ở PR-33).
- Vận hành chuyến (booking nhà cung cấp, kiểm tra chuyến, ngày khởi hành): Booking › Operations.
- Tiền (hoá đơn đại lý, hoá đơn nhà cung cấp, chi phí và lãi): Agency billing, Costs & profit.
- Trang Today và My work: mở Booking là thấy ngay.
Từ nay cập nhật Booking đi vào hai story bên dưới: <key> Sau khi xác nhận; <key> Quy tắc duyệt cho đội 3 người.
```

**Story mới 1 — Booking: Sau khi xác nhận: đổi ngày, bớt khách, xác nhận lại và đóng hồ sơ**
- Xong khi: diễn tập trên Dev: đổi ngày hoặc bớt khách sau xác nhận tính phí đúng điều khoản; voucher chỉ phát sau khi trả đủ và xác nhận lại trước ngày đi; hồ sơ đóng khi đã thu đủ và trả đủ nhà cung cấp.
- Phạm vi:
  - Đổi ngày, bớt khách sau xác nhận, tính phí theo điều khoản.
  - Xác nhận lại với nhà cung cấp trước ngày đi, cảnh báo khi sát ngày.
  - Đóng hồ sơ khi đã thu đủ đại lý và trả đủ nhà cung cấp.

**Story mới 2 — Booking: Quy tắc duyệt cho đội 3 người và quyền tự duyệt của chủ doanh nghiệp**
- Xong khi: chủ doanh nghiệp đăng nhập bằng tài khoản của mình trên Dev, tự duyệt một nhà cung cấp và một tài khoản ngân hàng thử, và thấy hai dòng đó ở tab "Business-owner self-approvals" của Audit log.
- Phạm vi:
  - Người tạo khác người duyệt cho nhà cung cấp, hợp đồng, hoá đơn, chi trả.
  - Chủ doanh nghiệp tự duyệt khi đội không đủ người, có ghi nhật ký riêng.
  - Đổi tài khoản ngân hàng nhà cung cấp do chủ doanh nghiệp duyệt, tạm khoá chi trả 24 giờ.

---

## PR-26 — CRM đại lý

**Comment chốt epic**
```text
@thule Dạ chị, các phần CRM sau đã xong, mở được trên bản Dev (portal.lumiguides.it.com, mục CRM):
- Tạo đại lý có gói CRM một lần bấm: CIS admin › Platform › Tenants › New tenant; xuất / xoá dữ liệu khách ở CRM › Settings › Data.
- Nhận yêu cầu khách, Pipeline, Tasks, Automations, lịch, tìm nhanh Ctrl K: CRM › Pipeline.
- Báo giá với tour và giá AA, giữ chỗ với AA: CRM › Money › AA prices và đề xuất trên trang chuyến.
- Hoá đơn, thu tiền nhiều đợt, huỷ chuyến có tính phí, lãi lỗ, hoa hồng: thẻ Money trên chuyến, Bookings with AA, Commissions.
- Trang chuyến riêng cho khách, ký điện tử, danh sách khởi hành, khách, phòng, hộ chiếu, visa: trang chuyến trong CRM.
- Thư với khách bằng Gmail của đại lý, mẫu trả lời, nhập lịch sử thư cũ: trang chuyến; kết nối ở Settings.
- Trợ lý AI soạn nháp trả lời, đại lý tự bật và đặt ngân sách: CRM › Settings › AI assistant.
Từ nay cập nhật CRM đi vào hai story bên dưới: <key> Màn hình làm việc hằng ngày, trên máy tính và điện thoại; <key> Microsoft 365, SMTP và lịch cá nhân.
```

**Story mới 1 — CRM: Màn hình làm việc hằng ngày, trên máy tính và điện thoại**
- Xong khi: đại lý có trang Hôm nay, hộp thư chung và trang chuyến có một nút việc chính; thành viên cài CRM lên màn hình chính điện thoại, nhận thông báo đẩy, và ba việc hay làm (mở chuyến từ chuông, trả lời khách, xem việc cần làm) gọn trên điện thoại thật.
- Phạm vi:
  - Trang Hôm nay, hộp thư chung mọi cuộc trò chuyện.
  - Trang chuyến một nút việc chính; Money dạng danh sách việc; danh bạ và hồ sơ khách mới; cài đặt hai cột.
  - Cài CRM lên màn hình chính điện thoại, thông báo đẩy.
  - Ba việc hay làm trên điện thoại thật.

**Story mới 2 — CRM: Microsoft 365, SMTP và lịch cá nhân của nhân viên**
- Xong khi: đại lý gửi thư cho khách qua Microsoft 365 hoặc SMTP, nhân viên kết nối lịch Google hoặc Microsoft 365 và nhận chuyến khởi hành, việc cần làm, đã thử bằng tài khoản thật.
- Phạm vi:
  - Gửi thư bằng Microsoft 365 hoặc SMTP của đại lý.
  - Kết nối lịch Google hoặc Microsoft 365 của từng nhân viên.
  - Thử trọn vòng bằng tài khoản thật.

---

## PR-27 — Nền tảng

**Comment chốt epic**
```text
@thule Dạ chị, các phần Nền tảng sau đã xong, mở được trên bản Dev:
- Đăng nhập nhân viên bằng mã e-mail, một lần cho CIS và Booking: chi tiết ở PR-14.
- Bảo mật tài khoản (ứng dụng xác thực, đổi mật khẩu): CIS admin › Security; "Reset sign-in" ở Platform › Staff.
- Vai trò, phân quyền và "View as" chỉ đọc: CIS › Platform › Roles & permissions.
- Dữ liệu tách theo từng đại lý, xoá có duyệt khi ngừng hợp tác, khôi phục đã diễn tập: chạy tự động, không cần thao tác.
- Tình trạng hệ thống: Ecosystem status, trang mở đầu của CIS admin.
- Mức sẵn sàng theo 6 bộ chuẩn và quét bảo mật hằng tháng: CIS › Platform › Compliance readiness.
- Giao diện chung dễ đọc, nút EN | VI trên thanh trên cùng của CIS admin.
- AA Academy (bài học, bài kiểm tra, chứng chỉ): academy.lumiguides.it.com.
Từ nay việc mới của Nền tảng mở story riêng dưới epic này khi có tính năng ship.
```

Không có story mới (việc còn lại là nội bộ, chỉ lên Jira khi có thứ chị nhìn thấy).

---

## Issue cũ chuyển Done (mỗi issue 1 comment rồi Done)

**PR-14 — Đăng nhập nhân viên**
```text
@thule Dạ chị, phần đăng nhập nhân viên đã xong (bản Dev):
- Mở aa-cis.lumiguides.it.com/login hoặc booking.lumiguides.it.com, bấm "Sign in with company email", nhập e-mail công ty và mã gửi về e-mail.
- Một lần đăng nhập dùng cho cả CIS và Booking.
- Thêm, khoá, đổi quyền nhân viên ở CIS › Platform › Staff; người mới nhận thư mời.
Đăng nhập của đại lý nằm trong app đại lý (PR-23). Em đóng ticket này.
```

**PR-31 — Hệ thống giá**
```text
@thule Dạ chị, hệ thống giá theo ticket này đã chạy (bản Dev), xem ở Booking › Pricing › Price setup:
- Giá mỗi khách phòng đôi theo cỡ đoàn, phụ thu phòng đơn, giá trẻ em.
- Thời hạn bảng giá, mùa cao và thấp điểm, ngày lễ.
- Một tour lấy giá từ nhiều nhà cung cấp, hoặc một giá trọn gói của DMC.
- Hợp đồng sắp hết hạn hiện ở ô "Contracts ending soon" trên trang chủ Booking.
Em đóng ticket này.
```

**PR-33 — Tour FIT, nhà cung cấp xác nhận trước, giá cuối**
```text
@thule Dạ chị, ba quy tắc của ticket này đã chạy (bản Dev), xem ở Booking › B2B desk:
- Tour FIT báo giá được từ 1 khách, không còn số khách tối thiểu.
- Mỗi DMC nhận một yêu cầu riêng; AA chỉ xác nhận cho đại lý khi mọi DMC đã xác nhận.
- DMC báo giá mới thì giá của đại lý tự tính lại và đại lý được báo.
Diễn tập trọn vòng với đại lý thử và hai DMC thử đạt 37/37 bước (07/12) và 35/35 với booking sát ngày đi (08/12). Em đóng ticket này.
```

**PR-34 — E-mail trả lời về đúng hộp thư**
```text
@thule Dạ chị, e-mail của hệ thống giờ trả lời về đúng ba hộp thư chị giao (bản Dev):
- Thư gửi nhà cung cấp và DMC: về info@adventure.asia.
- Thư gửi đại lý: về sales@adventure.asia.
- Thư kỹ thuật (mã đăng nhập nhân viên, cảnh báo, báo cáo): về admin@adventure.asia.
Ngày 09/12 em đã gửi thật và kiểm từng loại. Ba địa chỉ đổi được ở CIS admin › Platform › Settings. Em đóng ticket này.
```

---

## Ghi chú cho anh (không đăng)

- **PR-9:** giữ nguyên, không comment, không đổi trạng thái (việc của Trang).
- **PR-34** do chị Thư tạo: nếu anh muốn để chị tự đóng thì bỏ câu "Em đóng ticket này." và không chuyển Done.
- **PR-14:** tiêu đề còn hứa đăng nhập Google/Facebook và đăng nhập không mật khẩu cho đại lý (không làm); nên đổi tên trước khi đóng.
- **PR-31, PR-33** chưa có parent: có thể đưa về dưới PR-25 khi đóng.
- **PR-23** đang ở Backlog dù phần lớn đã ship; đổi trạng thái epic là quyết định của anh.
- Comment chốt TripPlanner nói về trang của đại lý: nên mở lại bằng đại lý thử (hoặc chụp ảnh mới) trước khi đăng.
- Cố ý bỏ khỏi comment: WhatsApp/SMS, chiến dịch e-mail, VNPay tài khoản thật (chưa thử thật); "Duyệt tour" không nói đã có người duyệt thật đăng trên trang mới; vai trò B2B desk không nói bị chặn trang hoá đơn / ngân hàng.

## Đã đăng (09/12/2026, tech lead duyệt)

Story mới: PR-36 (CIS: Soạn tour bằng tay và ảnh tour), PR-37 (CIS: Trang việc hằng ngày cho nhân viên nội dung và bàn B2B), PR-38 (Portal đại lý: Content studio theo vai trò và trang đầu cho đại lý), PR-39 (TripPlanner: Trợ lý chat lên lịch trình và an toàn dữ liệu khách), PR-40 (TripPlanner: Trang chia sẻ chuyến, trang bắt đầu của đại lý và trung tâm pháp lý), PR-41 (Booking: Sau khi xác nhận: đổi ngày, bớt khách, xác nhận lại và đóng hồ sơ), PR-42 (Booking: Quy tắc duyệt cho đội 3 người và quyền tự duyệt của chủ doanh nghiệp), PR-43 (CRM: Màn hình làm việc hằng ngày, trên máy tính và điện thoại), PR-44 (CRM: Microsoft 365, SMTP và lịch cá nhân của nhân viên)

Comment id: PR-22 #10807, PR-23 #10808, PR-24 #10809, PR-25 #10810, PR-26 #10811, PR-27 #10812, PR-14 #10813, PR-31 #10814, PR-33 #10815, PR-34 #10816

Chuyển Done: PR-14, PR-31, PR-33. PR-34 giữ mở cho chị Thư tự đóng (comment không có câu đóng).
