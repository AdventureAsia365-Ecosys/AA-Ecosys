---
id: GUIDE-12-booking
title: Runbook Booking admin
description: Cách nhân sự Adventure Asia vào Booking admin, mỗi vai trò Booking làm được gì, các luồng B2B hằng ngày từ yêu cầu của đại lý tới yêu cầu nhà cung cấp, xác nhận, đặt nhà cung cấp, thay đổi sau khi bán và hoá đơn cho đại lý, và xem ở đâu khi có gì đó sai.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-booking-admin, aa-booking-api]
last_reviewed: 2026-12-08
review_every_days: 90
related: [GUIDE-12, GUIDE-12-cis-admin, GUIDE-12-tripplanner, GUIDE-12-booking-pricing, GUIDE-04, OPS-04, AA-1020]
lang: vi
translation_of: docs/guides/booking-admin-runbook.md
---

# Runbook Booking admin

Thuộc bộ [truy cập và vận hành các ứng dụng](app-access-and-operations.vi.md). Đây là bản tiếng Việt của
[booking-admin-runbook.md](booking-admin-runbook.md).

## Có gì mới (03/12/2026)

- **Yêu cầu nhà cung cấp trước khi đại lý báo giá.** Khi đại lý hỏi một dòng cần nhà cung cấp đồng ý, Booking gửi
  e-mail cho nhà cung cấp ngay và yêu cầu hiện ở **B2B desk › Supplier requests**. Nhân sự ghi câu trả lời (đã xác
  nhận, xác nhận với giá net mới, từ chối), nhắc nhà cung cấp hoặc rút yêu cầu. Mặc định nhà cung cấp có 24 giờ để trả
  lời; các mốc thời gian nằm ở **Pricing policy**.
- **AA chỉ xác nhận khi mọi nhà cung cấp đã xác nhận.** Lệnh xác nhận của đại lý bị từ chối khi còn một dòng chờ nhà
  cung cấp. **B2B desk › Waiting for suppliers** liệt kê các booking đó theo từng dòng, có nút **Ask suppliers** cho
  booking chưa từng hỏi nhà cung cấp. Chỉ Booking admin được làm tiếp khi nhà cung cấp chưa đồng ý, và phải ghi lý do.
- **Giá trọn gói của DMC cho từng tour.** Một DMC có thể báo giá cả tour theo đầu người trên sheet **Package** mới của
  bảng giá. Giá đó chỉ dùng cho tour sau khi người thứ hai publish hợp đồng và gói đang hoạt động.
- **Giá tour AA đã gồm những gì.** Bảng giá cho đại lý giờ liệt kê các đêm khách sạn, chế độ ăn và bữa ăn mà giá đã
  tính, bên cạnh phần bao gồm của CIS. **Price setup** có thêm bước kiểm **Inclusions priced**, đánh dấu các tour mà
  CIS ghi một thứ chưa có giá nào tính (bộ lọc **Missing › Inclusions priced**).
- **Phí phần mềm miễn phí giai đoạn ra mắt.** Khi phí gói trong CIS ở chế độ ra mắt, bản nháp phí phần mềm hằng tháng
  của mỗi đại lý là 0.00 và dòng của nó ghi "launch, free" kèm giá niêm yết.
- **Không tìm thấy đại lý.** **Agency tiers › Commercial** mở bằng một liên kết đại lý sai giờ hiện "Agency not found"
  thay vì một bảng trống.
- **Chỉ tour riêng.** Tour AA được bán như tour riêng cho chính đoàn khách của một đại lý: không có giá đoàn, không có
  quy tắc theo số khách, và đại lý không được chào các chuyến khởi hành cố định (một công tắc trong **Pricing policy**,
  mặc định tắt).
- **Phần khách lẻ (B2C) đã bỏ.** Booking chỉ phục vụ đại lý đối tác: không còn khách hàng, hoá đơn khách hàng, yêu cầu
  từ TripPlanner hay **Send to customer**. Các case khách lẻ cũ được giữ làm lịch sử, chỉ đọc.

## 1. Ai dùng

Booking admin là nơi nhân sự Adventure Asia xử lý những gì đại lý đối tác đặt: trip case, yêu cầu nhà cung cấp và
booking nhà cung cấp, thay đổi sau khi bán, các bước kiểm trước khởi hành, nguồn cung và giá, và hoá đơn gửi đại lý.
Nhân sự kinh doanh, sản phẩm và điều hành, và tài chính dùng trang này; chủ doanh nghiệp mở được khi có vai trò Booking.
Đại lý không bao giờ đăng nhập ở đây: họ làm việc trong CRM của họ, và CRM đó kết nối với Booking.

## 2. Địa chỉ

| Trang | Địa chỉ Dev |
|---|---|
| Booking admin | `https://booking.lumiguides.it.com` (mở trang đăng nhập) |
| Health của API, cho kỹ sư | `https://api-booking.lumiguides.it.com/booking/health` |

## 3. Lấy tài khoản

Booking admin dùng **cùng tài khoản nhân sự với CIS admin**.

1. Xin quyền từ một chủ nền tảng (hiện là tech lead).
2. Chủ nền tảng mở CIS admin › **Platform › Staff & access**, thêm bạn hoặc mở dòng của bạn (**Manage access**), và
   đặt **Booking role**: Booking admin, Sales, Product & operations, Finance, hoặc một vai trò tuỳ chỉnh.
3. Nếu bạn là người mới, bạn nhận được e-mail mời. Vai trò Booking được đọc lại ở mỗi lần đăng nhập, nên thay đổi có
   hiệu lực từ yêu cầu tiếp theo của bạn.

Trang **Staff** của Booking hiện cùng những người đó. Vai trò chỉ đổi trong CIS; một Booking admin có thể **Deactivate**
(ngưng) hoặc **Activate** (kích hoạt) một người trong Booking.

## 4. Đăng nhập và đăng xuất

1. Mở `https://booking.lumiguides.it.com`.
2. Chọn **Sign in with company email**, nhập e-mail công việc, rồi nhập mã được yêu cầu.
3. Đăng xuất từ menu tài khoản.

Một tài khoản không có vai trò Booking bị từ chối kèm thông báo; hãy xin chủ nền tảng một vai trò. Khi quy tắc đăng
nhập cho quản trị viên được bật (**Pricing policy**, mục "Staff sign-in"), Booking admin còn phải nhập mã từ ứng dụng
xác thực.

## 5. Vai trò

| Vai trò | Làm được gì |
|---|---|
| **Booking admin** | Mọi thứ, gồm **Staff**, **Roles**, **Audit Log**, chi trả cho nhà cung cấp, và làm tiếp khi nhà cung cấp chưa xác nhận (kèm lý do) |
| **Sales** | Trip case và B2B desk, booking nhập thay đại lý, huỷ và giảm số khách, booking nhà cung cấp và kiểm trước chuyến đi; đọc giá, nguồn cung và hoá đơn nhà cung cấp |
| **Product & operations** | Nhà cung cấp, khách sạn, dịch vụ, giá và hợp đồng, quy tắc giá và tỷ giá, phiên bản giá, mùa, dừng bán, dịch vụ thêm, hoá đơn nhà cung cấp; B2B desk, booking nhà cung cấp và kiểm trước chuyến đi; duyệt giá, hợp đồng và mức phí thấp hơn do người khác tạo |
| **Finance** | Hoá đơn cho đại lý (bản nháp, phát hành, thanh toán và việc duyệt thanh toán, cài đặt hoá đơn), chi phí và lợi nhuận; đọc trip case, giá, nguồn cung và hoá đơn nhà cung cấp |
| **Vai trò tuỳ chỉnh** | Bắt đầu từ bản sao của một vai trò có sẵn; chủ nền tảng tích chọn quyền của nó ở **Admin › Roles**. Vai trò tuỳ chỉnh không bao giờ duyệt gì |

Vai trò **Content creator** cũ đã bỏ. Mô tả khách sạn và dịch vụ là nội dung và được sửa trong CIS.

Quy tắc hai người (maker-checker): một nhà cung cấp, hợp đồng, quy tắc giá, tỷ giá, phiên bản giá hay thay đổi chính
sách giá được duyệt bởi người khác với người tạo; một khoản thanh toán của đại lý được duyệt bởi người khác với người đã
ghi nhận; một hoá đơn nhà cung cấp được duyệt bởi người khác với người đã nhập, và khoản chi trả do một Booking admin
ghi nhận. Một đội nhỏ có thể cho chủ doanh nghiệp tự duyệt một số việc của chính mình; mỗi lần tự duyệt như vậy được
đánh dấu trong **Audit Log**. Tài khoản ngân hàng của nhà cung cấp chỉ do chủ doanh nghiệp duyệt (tech lead là người dự
phòng) sau khi gọi lại xác minh.

## 6. Menu

- **Overview**: **Today** (Hôm nay, trang mở đầu; địa chỉ Dashboard cũ mở trang này): **Needs you now** liệt kê việc
  đang chờ bạn theo mức gấp (Late, Due today, Waiting, Keep an eye on), vài việc ghi rõ tên, mỗi hàng việc lớn hơn là
  một dòng mở danh sách đã lọc; sau đó tối đa bốn ô số (ô lợi nhuận nói rõ khi có hồ sơ chưa có chi phí), tiến độ thiết
  lập giá và khối bán hàng.
- **B2B**: **Partners**, **Settlement**, **B2B desk**, **Agency bookings**.
- **Sales**: **Trip Cases**, **Proposals**, **Pricing calculator**.
- **Operations**: **Supplier bills**, **Costs & profit**, **Departures**, **Trip Checks**.
- **Supply**: **Suppliers**, **Hotels**, **Services**, **Pricing rules & FX**, **Agency tiers**, **Price setup**,
  **Pricing policy**, **Seasons**, **Holiday events**, **Stop-sales**, **Add-ons**.
- **Catalog (from CIS)**: **Trip Plans**, **Destinations**, **Countries**.
- **Admin**: **Staff**, **Roles**, **Audit Log**.

**Settings** là mục cuối của menu và cũng có trong menu tài khoản. **Notifications** là chuông trên thanh trên cùng;
trên điện thoại là nút **Alerts** ở thanh dưới. Bạn chỉ thấy
các trang mà vai trò của bạn mở được.

**Trang Today của chủ doanh nghiệp.** Khi chủ doanh nghiệp đăng nhập, Today mở đầu bằng **Only you decide** (Chỉ bạn
quyết): khoản chi trả nhà cung cấp cần thực hiện, hoá đơn nhà cung cấp cần duyệt, thay đổi thông tin ngân hàng của nhà
cung cấp, điều khoản đại lý, giá đại lý và thay đổi thông tin thanh toán. Mỗi dòng cho biết dành cho ai, số tiền (USD,
theo tỷ giá ghi trên chính hoá đơn), đã chờ bao lâu và thay đổi là gì (tài khoản ngân hàng chỉ hiện tên ngân hàng và 4
số cuối). Bấm một dòng sẽ mở ngăn kéo (drawer), quyết định ở đó, không bao giờ ngay trên dòng; ngăn kéo kiểm tra y như
trang gốc của mục đó. Dưới dải này, dòng **Tour content to approve (CIS)** mở hàng duyệt nội dung của CIS (chưa có
số). Tiếp theo: các hàng việc khác của chị, **Money this month** (lợi nhuận kèm "N hồ sơ chưa có chi phí", doanh thu,
chi phí, hoá đơn đại lý quá hạn), **B2B funnel** của tháng, **Sellable tours by country** và **Pilot agencies** (giữ
chỗ, đặt chỗ, hoá đơn, liên kết tới Tenant 360 trong CIS). Mỗi con số mở đúng danh sách mà nó đếm. Menu của chị không
hiện **Staff** và **Roles** (vẫn mở được bằng địa chỉ hoặc Ctrl-K). Tech lead xem trang của chị bằng
**/today?view=owner** (có ghi chú "Preview" ở đầu trang).

## 7. Việc hằng ngày

### Có một booking của đại lý

1. Đại lý báo giá, giữ chỗ và xác nhận tour AA từ CRM của họ. Một booking đã xác nhận tự trở thành một trip case.
2. Mở **Trip Cases** (các tab **All**, **Mine**, **Unassigned**, **Pre-sale**, **Closed**). Mở case.
3. Đặt **Sales rep** bằng **Assign** và kiểm thông tin chuyến đi. Các tab của case là **Overview**, **Proposals**,
   **Suppliers**, **Checks** và **Activity**; tab **Proposals** hiện phiên bản đại lý đã mua, và phiên bản đã gửi bị
   khoá.

Nhân sự không còn tạo trip case bằng tay. Một booking đại lý gửi qua e-mail hoặc chat được nhập ở trang **Agency
bookings** (bên dưới). Một case ghi **Traveller (B2C history)** là chuyến đi khách lẻ cũ: chỉ đọc.

### Bắt đầu từ Inbox của B2B desk

**B2B desk** mở ở tab **Inbox**: một danh sách mọi việc đại lý đang chờ AA, chờ lâu nhất lên đầu. Mỗi dòng hiện đại lý
đã chờ bao lâu, đại lý và mã case (hoặc mã của đại lý khi AA chưa xác nhận), việc liên quan, bước tiếp theo kèm hạn, và
**Open …**, tab hoặc trang nơi làm bước đó. Bấm vào một dòng để xem chi tiết.

- Các chip lọc theo loại, kèm số đếm: **Quote requested** (một yêu cầu nhà cung cấp cần giục, một booking chưa hỏi nhà
  cung cấp, một giá dưới mức sàn cần duyệt), **Supplier answered** (một dòng bị từ chối hoặc một giá giữ của nhà cung
  cấp đã hết hạn cần xử lý), **Price changed** (giá cuối tăng: báo lại đại lý), **Agency confirmed** (một dòng on-request
  cần trả lời, một booking nhà cung cấp cần gửi, một hoá đơn nháp cần phát hành), **Payment received** (một khoản thanh
  toán cần duyệt) và **Hold ends soon**.
- Thứ tự mặc định là **Waited longest**; **Due first** xếp theo hạn.
- Một giữ chỗ được coi là sắp hết khi còn dưới **Desk inbox: hold ends soon (hours)** ở **Pricing policy** (24 giờ nếu
  chưa đổi). Một booking sắp hết giữ chỗ mà đã có một dòng thì hiện thêm nhãn **Hold ends soon** thay vì một dòng mới.
  Số đếm là số việc, không phải số case: một booking có thể cần nhiều bước.
- Hoá đơn và thanh toán chỉ hiện với nhân sự xem được thanh toán đại lý, và chỉ các khoản trên hoá đơn quyết toán của
  một booking; mọi khoản chờ duyệt vẫn nằm ở **Settlement** (**Payments to approve**) và **My work**.
- Bật **Show test data** để xem cả đại lý thử nghiệm; liên kết **Open …** giữ nguyên lựa chọn đó.
- Một dòng không có liên kết **Open …** là booking không tab nào của desk liệt kê: liên hệ trực tiếp với đại lý.

### Trả lời yêu cầu nhà cung cấp (trước khi đại lý báo giá)

Khi đại lý hỏi AA một dòng cần nhà cung cấp đồng ý (khách sạn, dịch vụ hoặc phần tour theo yêu cầu, không nằm trong
allotment hay free sale), Booking gửi mỗi nhà cung cấp một yêu cầu qua e-mail và liệt kê nó ở **B2B desk › Supplier
requests**.

1. Lọc theo **Waiting for supplier**, **Overdue**, **Answered** hoặc **All**. Cột **Due** hiện hạn trả lời theo giờ
   Việt Nam.
2. Khi nhà cung cấp trả lời, chọn **Record answer** và chọn:
   - **Confirmed**, kèm mã tham chiếu của nhà cung cấp;
   - **Confirmed at a new net**, kèm mã tham chiếu, giá net mới và loại tiền;
   - **Declined**, kèm lý do (**Sold out**, **Supplier unavailable** hoặc **Other**).
   Rồi **Save answer**. Đại lý thấy câu trả lời trong CRM của họ ngay.
3. **Remind now** gửi nhà cung cấp thêm một lần nhắc. **Withdraw** báo nhà cung cấp rằng yêu cầu không còn cần; dòng
   của đại lý thôi chờ nhà cung cấp đó.

Giá net mới không tự được dùng để tính giá: hãy publish giá mới của nhà cung cấp trong một hợp đồng mới, và báo giá kế
tiếp sẽ dùng nó. Các lần nhắc và thông báo quá hạn cũng tới chuông. Các mốc thời gian nằm ở **Pricing policy**, mục
"Operations reminders": số giờ để trả lời (24), nhắc lần đầu sau (12 giờ), nhắc lại mỗi (8 giờ) và số lần nhắc tối đa
(6). Đổi số giờ để trả lời chỉ áp dụng cho các yêu cầu mới.

### Đại lý xác nhận: chờ nhà cung cấp

AA chỉ xác nhận một booking của đại lý khi mọi dòng cần nhà cung cấp đã được chính nhà cung cấp đó xác nhận (xác nhận
với giá net mới cũng tính). Trước đó, lệnh xác nhận của đại lý bị từ chối và CRM của họ cho thấy dòng nào còn chờ.

1. Mở **B2B desk › Waiting for suppliers**. Mỗi booking hiện tour, ngày, giờ giữ chỗ hết hạn và các dòng, mỗi dòng có
   trạng thái: **Supplier confirmed**, **Waiting for supplier**, **Supplier declined**, **Supplier not asked**, hoặc là
   dòng không cần nhà cung cấp (**AA's contracted space**, **AA departure (on-request desk)**, **Nothing to ask
   (on-request desk)**).
2. Với booking chưa từng hỏi nhà cung cấp, chọn **Ask suppliers**, rồi ghi câu trả lời của họ ở tab **Supplier
   requests**.
3. Khi mọi dòng cần nhà cung cấp đã được xác nhận, booking ghi **Ready for AA to confirm**, và lệnh xác nhận của đại lý
   đi qua.

### Dòng theo yêu cầu (on request)

Sau khi xác nhận, các dòng AA còn phải chấp nhận hiện ở **B2B desk › On request**, hạn một ngày làm việc (thứ Hai tới
thứ Sáu, giờ Việt Nam).

1. Một dòng có booking nhà cung cấp được trả lời ở tab **Suppliers** của case: xác nhận hoặc từ chối booking nhà cung
   cấp, và dòng của đại lý cập nhật theo.
2. Nếu không, chọn **Accept** hoặc **Decline** (từ chối cần lý do và trả lại chỗ). **Accept** chỉ dùng được sau khi
   nhà cung cấp đã đồng ý, hoặc với một dòng trên chuyến khởi hành của AA. **Accept** hỏi xác nhận trước và cảnh báo khi
   ngày dịch vụ của dòng đã qua; không có hoàn tác, vì đại lý được báo ngay.
3. Chỉ Booking admin được chấp nhận khi nhà cung cấp chưa xác nhận: điền **Accept without the supplier's
   confirmation** với lý do ít nhất 20 ký tự. Lý do được lưu trong **Audit Log**, và các yêu cầu nhà cung cấp vẫn tiếp
   tục.

Một dòng ghi **Possible double dinner** có một đêm khách sạn kèm bữa tối và một dịch vụ bữa tối hoặc bữa ăn trong cùng
ngày: hỏi nhà cung cấp xem khách được bữa tối nào. Giá giữ nguyên như đã báo.

### Nhập booking thay đại lý (e-mail hoặc chat)

1. **Agency bookings** › **New agency booking**. Chọn đại lý, nhập mã của đại lý và tour, ngày và số khách
   (không bao giờ nhập tên).
2. Nếu một dòng cần nhà cung cấp, chọn **Ask suppliers first**, ghi câu trả lời ở **Supplier requests**, rồi đặt với
   cùng mã của đại lý. Chỉ Booking admin được đặt khi chưa đủ xác nhận của nhà cung cấp (**Book before every supplier
   confirmed**, kèm lý do).
3. Một giá thấp hơn mức sàn chờ người thứ hai **Approve** hoặc **Reject** (hiện ở **Inbox** của desk); chỗ được giữ
   trong lúc đó. Một tour nằm
   ngoài danh mục tour của đại lý vẫn đặt được; booking được đánh dấu trong **Audit Log**.

### Đặt nhà cung cấp

1. Trong case, tab **Suppliers**, chọn **Generate from approved version** (mỗi phòng, dịch vụ hoặc phần tour một
   booking), hoặc **Add booking**.
2. **Mark as requested**, rồi **Confirm…** kèm mã tham chiếu của nhà cung cấp khi họ xác nhận, hoặc **Declined by
   supplier…**. Điền **Voucher details…** (giờ, điểm đón): voucher của đại lý in các thông tin này.
3. Khi mọi booking đã xác nhận, case hiện **Confirmed & Booked**.

### Thay đổi sau khi bán

Trong case, mục **Agency booking**:

- **Vouchers** mở một voucher cho mỗi booking nhà cung cấp đã xác nhận. Voucher ghi nơi cung cấp dịch vụ (khách sạn
  và địa chỉ) cùng số xác nhận của nơi đó, không bao giờ ghi tên DMC. Đại lý chỉ tải được voucher khi booking đã
  trả đủ, mọi nhà cung cấp đã xác nhận và dịch vụ đầu tiên đủ gần (Pricing > Policy, **Traveller vouchers issued**,
  mặc định 7 ngày). Trước đó trang ghi "Preview: not yet issued to the agency" và nói đang chờ điều gì.
- **Fewer travellers** bớt khách khỏi một dòng; phí theo chính sách huỷ đã khoá trên booking.
- **Cancel for the agency** huỷ cả booking; bấm **Preview the fee** trước. Muốn thu ít hơn, dùng **Ask for a lower fee
  or a waiver**: người thứ hai duyệt. Sau khi huỷ, báo các nhà cung cấp có booking đã xác nhận, và ghi phí của nhà cung
  cấp (nếu có) bằng **Supplier's cancellation fee…** ở tab **Suppliers**.

### Trước khởi hành

1. Mở **Trip Checks** (hoặc tab **Checks** của case). Mỗi chuyến đi đã xác nhận có các bước kiểm chuẩn cộng các bước
   bạn thêm bằng **Add check**. Với chuyến đi của đại lý, bước người liên hệ khẩn cấp luôn là không áp dụng: AA không
   giữ thông tin liên hệ của khách.
2. Đánh dấu từng bước đã xong hoặc không áp dụng. Case tự chuyển sang chuẩn bị khởi hành, đang đi và hoàn tất khi nhà
   cung cấp đã được đặt; một lần chuyển bị chặn sẽ tạo thông báo.

### Hoá đơn cho đại lý (tài chính)

1. **Settlement** liệt kê mọi hoá đơn AA gửi đại lý: **Software fee** (phí phần mềm) và **Tour settlement** (quyết
   toán tour). Bản nháp đến từ các job hằng tháng, hoặc từ **Run drafts**.
2. Tài chính phát hành bản nháp và ghi nhận thanh toán; một người tài chính khác hoặc một Booking admin duyệt từng khoản
   thanh toán (**Payments to approve**). **Export for accountant** xuất file cho kế toán.
3. **Partners** hiện trạng thái hoá đơn của từng đại lý.

Khi phí gói trong CIS ở chế độ ra mắt, dòng phí phần mềm của mọi đại lý là 0.00 và ghi "<plan>: launch, free (list
<price>)". Hoá đơn 0.00 không bao giờ quá hạn, nên không đại lý nào bị tạm ngưng vì nó. Khi phí gói trong CIS chuyển lại
sang thu tiền, lần chạy kế tiếp thay các dòng đó bằng dòng theo giá niêm yết.

### Nguồn cung và giá (sản phẩm và điều hành)

1. **Suppliers** › **Add supplier** (người thứ hai kích hoạt), rồi hợp đồng và giá; **Hotels** (loại phòng) và
   **Services**. Bảng giá được nạp bằng **Import rate sheet** trên trang nhà cung cấp: việc nhập tạo một hợp đồng nháp
   và người thứ hai publish nó.
2. **Giá trọn gói của DMC**: sheet **Package** (không bắt buộc) của bảng giá cho giá net của DMC cho cả một tour, theo
   mã tour: giá người lớn theo đầu người ở phòng đôi, **single supplement** (phụ thu phòng đơn) cho mỗi khách ở phòng
   đơn, và giá trẻ em, em bé nếu có. **Check the sheet** hiện từng gói (**New package**, **New rates for the existing
   package**, **Replaces another DMC's package once published**, **Inactive until approved**). Gói chỉ dùng để tính giá
   tour sau khi hợp đồng được publish và dịch vụ gói đang hoạt động; trước đó tour giữ giá cũ. Một tour được tính giá
   theo gói thì không cộng thêm giá khách sạn và dịch vụ của nó.
3. Mô tả khách sạn và dịch vụ là nội dung: **Edit in CIS** mở chúng trong CIS admin (**Supply copy**).
4. **Pricing rules & FX**: **New rule**, **New FX rate**. Một người khác duyệt dòng đó.
5. **Agency tiers**: hạng, bảng giá theo hợp đồng và danh mục tour (đại lý thấy những tour AA nào) của từng đại lý. Nút
   **Assortment** trên một đại lý mở bảng **Commercial** của đại lý đó. Một liên kết tới đại lý không tồn tại hiện
   **Agency not found** kèm **Back to agencies**.
6. **Pricing policy**: các quy tắc kinh doanh mà giá và báo giá tuân theo, ví dụ hạn báo giá, quy tắc phụ thu sau xác
   nhận, đặt cọc, các mốc thời gian của yêu cầu nhà cung cấp và việc có chào chuyến khởi hành cố định cho đại lý hay
   không (mặc định tắt). Không giá trị nào được cố định trong code. Để đổi một giá trị: bấm **Change** trên dòng đó,
   nhập giá trị mới, ngày có hiệu lực (hôm nay hoặc sau đó) và lý do, rồi **Save** (có đánh dấu = gửi duyệt, không đánh
   dấu = lưu nháp để gửi sau). Không có gì thay đổi cho tới khi người thứ hai duyệt: trưởng sản phẩm/giá duyệt các tham
   số giá, tài chính duyệt các tham số tỷ giá, thuế, phụ thu và thanh toán. Người duyệt thấy **Approve** và **Reject**
   (từ chối phải có lý do); người tạo có thể **Withdraw** bản nháp hoặc thay đổi đang chờ. **History** cho thấy mọi giá
   trị cùng người đề xuất và người duyệt. Thay đổi chỉ áp dụng cho báo giá, phiên bản và bảng giá mới, không bao giờ cho
   booking đã xác nhận. Margin, tỷ giá, phí huỷ, hạng đại lý và điều khoản đặt cọc vẫn ở trang riêng, có liên kết ở cuối
   trang chính sách ("Other policy data").
7. Hoá đơn nhà cung cấp: **Supplier bills** › **Enter bill**; một người khác duyệt; một Booking admin ghi nhận khoản
   chi trả.
8. Giá tour (**Price setup**, file Excel nhập giá, phiên bản giá, mùa) và bước kiểm **Inclusions priced**: từng bước
   trong [hướng dẫn thiết lập giá trong Booking](booking-price-setup.vi.md). Giá tour là giá theo đầu người cho một
   tour riêng; các mức theo số khách chỉ là bậc giá, không bao giờ là quy tắc đoàn.

## 8. Khi có gì đó sai

| Bạn thấy | Sau đó |
|---|---|
| Chuông có thông báo, ví dụ một lần chuyển trạng thái chuyến đi bị chặn hoặc một yêu cầu nhà cung cấp quá hạn | Mở thông báo; nó nêu case hoặc yêu cầu và lý do |
| **No supplier e-mail: phone the supplier** hoặc **Not sent: phone the supplier** trên một yêu cầu nhà cung cấp | Gọi điện cho nhà cung cấp, rồi **Record answer**. Nhờ bộ phận sản phẩm và điều hành thêm e-mail đặt chỗ của nhà cung cấp |
| **Remind now** bị từ chối | Yêu cầu đã được nhắc đủ số lần tối đa chính sách cho phép: gọi điện cho nhà cung cấp |
| Đại lý báo lệnh xác nhận của họ bị từ chối | Mở **B2B desk › Waiting for suppliers**: còn một dòng chờ nhà cung cấp. Giục nhà cung cấp hoặc bấm **Ask suppliers** |
| **Accept** trên một dòng theo yêu cầu bị từ chối | Nhà cung cấp chưa đồng ý. Chờ, hoặc nhờ một Booking admin chấp nhận kèm lý do |
| **Possible double dinner** trên một dòng | Hỏi nhà cung cấp xem khách được bữa tối nào |
| Gói của DMC không tính giá cho tour | Kiểm xem hợp đồng đã được publish và dịch vụ gói đang hoạt động chưa |
| **Agency not found** trên bảng Commercial | Liên kết không trỏ tới đại lý nào; bấm **Back to agencies** và mở đại lý từ danh sách |
| Một trang không tải được dữ liệu | Kiểm `https://api-booking.lumiguides.it.com/booking/health`, hoặc CIS admin › **Overview**, dòng **Booking** của bảng **Apps**; gửi ảnh chụp màn hình kèm thời điểm |
| Một thông báo quyền | Vai trò của bạn không bao gồm việc đó; hãy hỏi chủ nền tảng |

Trong giai đoạn dev, tech lead là kỹ sư trực: Jira cho lỗi thông thường, nhắn trực tiếp khi khẩn. Rollback dành cho kỹ
sư: [rollback Booking](../ops/runbooks/rollback-booking.md).

## 9. Lưu ý giai đoạn Dev

- Chỉ có dữ liệu thử: đại lý và case trên Dev là được tạo ra. Ngoài môi trường production, e-mail yêu cầu nhà cung cấp
  được gửi vào hộp thư nhân viên kèm ghi chú thử, không tới nhà cung cấp thật.
- Không có thanh toán thẻ: thanh toán của đại lý được ghi nhận và duyệt bằng tay. Hoá đơn là yêu cầu thanh toán; hoá
  đơn VAT hợp pháp nằm ngoài Booking.
- Giá net mới của nhà cung cấp chưa tự được dùng để tính giá: hãy publish giá mới.
- Trang **Staff** chỉ phản chiếu CIS; đổi vai trò trong CIS.

## Nguồn (cho người bảo trì)

Đọc từ AA-Booking `main` ngày 03/12/2026: `frontend/ui/local/nav.tsx` (menu), `frontend/lib/rbac.ts` và
`backend/app/auth/staff.py` (vai trò và quyền), các thư mục route `(staff)` và file nhãn của chúng (`b2b-desk`,
`cases`, `agency-billing`, `pricing/workbench`, `pricing/policy`, `pricing/agency-tiers`, `suppliers`), `CONTEXT.md`
("The B2C part is retired", "Staff authentication and permissions", "Approval rules for a three-person team",
"Supplier requests before the agency quotes", "AA confirms only once the suppliers confirmed", "Agency booking
operations", "Agency assortment", "Trip checks and the case lifecycle", "Supplier bookings"),
`backend/app/pricing/policy_params_supplier_requests.py` và `docs/implementation-notes/` (các ghi chú về yêu cầu nhà
cung cấp, cổng xác nhận, giá trọn gói của DMC, phần bao gồm, giá ra mắt và tour riêng); AA-CIS-App
`frontend/app/admin/platform/staff/messages.ts` (vai trò Booking) và `frontend/lib/adminIa.ts` (tên menu CIS).
Quyết định: ADR gốc 0004, 0005, 0006, 0006a và 0019. Giữ trang này khớp với
[booking-admin-runbook.md](booking-admin-runbook.md).
