---
id: GUIDE-16
title: "Vai trò: ai làm gì, ở ứng dụng nào"
description: Với từng vai trò trong đội AA và ở đại lý đối tác - đăng nhập xong vào đâu, thấy gì trước tiên, việc hằng ngày và hằng tuần, ứng dụng nào cho từng việc và việc gì chỉ bạn duyệt - kèm quy tắc người lập, người duyệt cho giá và nội dung tour.
type: reference
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [ecosystem]
last_reviewed: 2026-12-12
review_every_days: 30
related: [GUIDE-12, GUIDE-12-owner-pricing, GUIDE-12-cis-admin, GUIDE-12-booking, GUIDE-12-booking-pricing, GUIDE-12-crm, GUIDE-12-content-studio, GUIDE-12-tripplanner, GUIDE-04]
nav: guides
nav_order: 1
lang: vi
translation_of: docs/guides/roles-who-does-what.md
---

# Vai trò: ai làm gì, ở ứng dụng nào

Trang này cho mỗi người biết vai trò của mình làm gì và bắt đầu từ đâu. Trang gọi theo vai trò, không gọi tên người.
Bản gốc tiếng Anh là [roles-who-does-what.md](roles-who-does-what.md).

Đội Adventure Asia hôm nay có ba người:

- **Tech lead** vận hành nền tảng và là quản trị viên của mọi ứng dụng nội bộ.
- **Chủ doanh nghiệp** duyệt giá và nội dung tour, quyết định các khoản chi trả, thay đổi tài khoản ngân hàng nhà
  cung cấp và điều khoản.
- **Nhân viên content + B2B** viết tour và nội dung, và chăm sóc booking B2B từ đại lý.

Đại lý đối tác có ba vai trò riêng (chủ đại lý, tư vấn viên, người xem studio). Khách du lịch dùng TripPlanner mà
không cần tài khoản.

> [!NOTE]
> "(có cùng Today)" đánh dấu một trang, một dải hoặc một quy tắc sẽ có cùng các trang Today mới và các thay đổi vai trò
> được duyệt ngày 08/12/2026. Trước lúc đó, dùng trang mà hướng dẫn này ghi là "hôm nay". Mọi thứ khác đã đúng trên Dev.

## Các ứng dụng

| Ứng dụng | Dùng để làm gì | Địa chỉ Dev | Ai đăng nhập |
|---|---|---|---|
| CIS admin | Nội dung tour AA, catalogue, AI, nền tảng, đại lý | <https://aa-cis.lumiguides.it.com> | Nhân sự AA (e-mail công ty) |
| Booking admin | Nhà cung cấp, giá, booking B2B từ đại lý, thanh toán | <https://booking.lumiguides.it.com> | Nhân sự AA (cùng tài khoản nhân sự với CIS) |
| Ứng dụng đại lý (Content studio và CRM) | Tour và giá AA cho đại lý, viết lại, bài viết, bán hàng | <https://portal.lumiguides.it.com> | Thành viên đại lý |
| TripPlanner | Kênh của đại lý tới khách du lịch | <https://tripplanner.lumiguides.it.com> | Không ai: khách du lịch là khách vãng lai |

Nhân sự đăng nhập ở <https://staff-auth.lumiguides.it.com> bằng e-mail công ty. Cách có từng tài khoản nằm ở
[App access and operations](app-access-and-operations.vi.md).

## Tóm tắt các vai trò

| Vai trò | Ứng dụng chính | Bắt đầu ngày ở đâu | Việc chỉ bạn duyệt |
|---|---|---|---|
| [Tech lead (quản trị)](#tech-lead-quản-trị) | CIS admin | CIS **Home › My work**; CIS **Today** (có cùng Today) | Tài khoản và vai trò nhân sự, các thao tác đại lý cấp nền tảng |
| [Chủ doanh nghiệp](#chủ-doanh-nghiệp) | Booking admin | Booking **Dashboard**; Booking **Today** (có cùng Today) | Giá và nội dung tour, chi trả nhà cung cấp, đổi tài khoản ngân hàng nhà cung cấp, điều khoản |
| [Nhân viên content + B2B](#nhân-viên-content--b2b) | Booking admin và CIS admin | Booking **Dashboard**; Booking **Today** (có cùng Today) | Không gì một mình: giá và nội dung tour của bạn chuyển tới chủ doanh nghiệp |
| [Chủ đại lý](#chủ-đại-lý) | Ứng dụng đại lý | Dashboard của Content studio; **Today** của đại lý (có cùng Today) | Hoàn tiền, giảm giá, hoa hồng, đội ngũ, cài đặt thanh toán, điều khoản |
| [Tư vấn viên đại lý](#tư-vấn-viên-đại-lý) | Ứng dụng đại lý (CRM trước) | Dashboard của Content studio; **Today** của đại lý (có cùng Today) | Xác nhận dòng AA, hoàn tiền dưới ngưỡng của chủ đại lý |
| [Người xem studio](#người-xem-studio) | Ứng dụng đại lý (Content studio) | Dashboard của Content studio; **Today** của đại lý (có cùng Today) | Không |
| [Khách du lịch](#khách-du-lịch) | TripPlanner | Trang TripPlanner của đại lý | Không |

## Tech lead (quản trị)

Vai trò của bạn: Administrator trong CIS kèm dấu chủ nền tảng (platform owner), Admin trong Booking, và quản trị nền
tảng CRM.

### Đăng nhập xong vào đâu và thấy gì trước tiên

- Hôm nay: CIS mở ở **Home › My work**. **Needs your approval** liệt kê thay đổi cài đặt, ngoại lệ tuân thủ và yêu
  cầu xoá dữ liệu do người khác lập.
- Có cùng Today: **Today** của CIS (`/admin/today`) thay cho My work; địa chỉ cũ tự chuyển hướng. Trang có các dải
  Late, Due today, Decide, Do và Watch, và các chip lọc All, Approvals, Platform, Content và AI.
  - Một con số "cần tôi": vấn đề đang mở, cảnh báo đang bắn, job lỗi hoặc bị giữ, và thông báo.
  - Chip **Deploys: hold** khi một bảng job còn job hoặc đang có wave chạy.
  - Một chip đếm cho mỗi ứng dụng khác, ví dụ "Booking · 3 · checked 08:12 ICT". Chip chỉ hiện con số.
  - Dải AI: chi tiêu so với trần ngày và ngân sách tháng, và đường đi của model bằng lời thường.
  - Các dòng chỉ chủ doanh nghiệp quyết định nằm ở dải Watch của bạn và không cộng vào con số của bạn.
- Bạn thấy mọi nhóm menu của CIS. Trang ít mở gập vào **More**; nhóm Engineering gồm Infra limits, API Docs, Data
  model, UI kit, Delivery và Web Vitals.

### Việc hằng ngày và hằng tuần

| Khi nào | Việc |
|---|---|
| Hằng ngày | Xử lý Late và Due today: cảnh báo, job lỗi, vấn đề đang mở. Kiểm chip giữ deploy trước khi merge hoặc deploy backend. |
| Hằng ngày | Làm người thứ hai: duyệt cài đặt CIS, ngoại lệ tuân thủ và yêu cầu xoá dữ liệu; duyệt trong Booking các giá do chủ doanh nghiệp lập. |
| Hằng ngày | Liếc dải AI và chuông thông báo. Gỡ tắc pipeline nội dung (wave, viết lại, Review Queue tồn lâu) khi Today báo. |
| Hằng tuần | Rà truy vấn cơ sở dữ liệu, PR release và ngân sách CI. Chi phí AI và AWS (CIS Spend và Usage explorer). |
| Hằng tuần | **Staff & access**: xem ai đã đăng nhập, khoá tài khoản không ai dùng. Xem việc của bạn đang chờ chủ doanh nghiệp: **My submissions waiting** của Booking (có cùng Today); hôm nay là dải **To approve or pay** trên Dashboard của Booking và các trang giá, mùa, stop-sale. |

### Ứng dụng nào cho từng việc

| Việc | Ứng dụng và trang |
|---|---|
| Thứ gì hỏng hoặc đang chờ, AI, chi phí nền tảng | CIS |
| Tài khoản nhân sự, preset, vai trò tuỳ biến CIS | CIS **Platform › Staff & access** |
| Vai trò tuỳ biến Booking | Booking **Roles** |
| Đại lý: mời chủ đại lý đầu tiên, khoá hoặc mở khoá, khôi phục chủ đại lý, job CRM lỗi | CIS **Tenants › Agencies (CRM)** |
| Duyệt giá, mùa, stop-sale, allotment | Booking **Approvals** (có cùng Today); hôm nay là dải **To approve or pay** trên Dashboard của Booking và các trang giá, mùa, stop-sale |
| Bảng release và đường break-glass của CRM | Partner `/staff`, chỉ khi bạn tự thêm mình vào nhóm vận hành của nó. `/staff` là trang Today của nhân sự (có cùng Today): trang đếm việc đang chờ ở mọi đại lý và dẫn tới trang của từng mục |
| Tình trạng TripPlanner | Thẻ TripPlanner ở CIS Overview và Web Vitals |

### Việc chỉ bạn duyệt

- Cấp hoặc thu vai trò nhân sự, sửa preset và tạo vai trò tuỳ biến CIS. Chỉ chủ nền tảng được làm việc này.
- **View as role** trong CIS và Booking, để xem màn hình của người khác.
- Trình sửa **Roles** của Booking.
- Các thao tác đại lý cấp nền tảng ở CIS **Tenants › Agencies (CRM)**. Chủ doanh nghiệp chỉ đọc trang này.
- Các trang chỉ dành cho chủ nền tảng trong trình đọc tài liệu.

## Chủ doanh nghiệp

Vai trò của bạn: Administrator trong CIS và Admin trong Booking, cả hai kèm dấu chủ doanh nghiệp (business owner).

### Đăng nhập xong vào đâu và thấy gì trước tiên

- Hôm nay: Booking mở ở **Dashboard** với dải My work; **To approve or pay** liệt kê hoá đơn nhà cung cấp, thanh
  toán của đại lý, stop-sale, nhà cung cấp, thay đổi thông tin thanh toán và ngân hàng, phiên bản giá, add-on, thay
  đổi mùa và sự kiện lễ. CIS mở ở **Home › My work**.
- Có cùng Today: **Today** của Booking (`/today`) là trang nhà của bạn. Dòng đầu tiên có dạng "4 decisions only you
  can make - 5,050 USD to pay this week" (4 quyết định chỉ bạn làm được - 5.050 USD phải trả tuần này). Tiếp theo:
  1. Dải **Only you decide**: hoá đơn nhà cung cấp cần trả, thay đổi tài khoản ngân hàng nhà cung cấp, điều khoản và
     giá đại lý. Mỗi dòng có số tiền, tuổi và phần thay đổi. Bạn duyệt trong ngăn kéo (drawer); trên dòng không có
     nút Approve.
  2. Rủi ro: booking on-request sắp tới hạn, hoá đơn đại lý quá hạn.
  3. Tiền tháng này, con số lợi nhuận được gắn cờ cho tới khi chi phí đã được ghi.
  4. Phễu B2B, tour bán được theo nước, và các đại lý pilot (số đếm).
  5. Các dòng gắn nhãn "CIS" kèm link: nội dung tour cần duyệt, cài đặt cần duyệt, hoá đơn AWS cần duyệt, yêu cầu xoá
     dữ liệu cần duyệt.
- Nếu bạn mở CIS (có cùng Today), bạn vào **Today** của CIS với nhóm Engineering bị ẩn. Đây là bộ lọc hiển thị, không
  đổi quyền.

### Việc hằng ngày và hằng tuần

| Khi nào | Việc |
|---|---|
| Hằng ngày | Xử lý dải quyết định: chi trả nhà cung cấp, đổi tài khoản ngân hàng nhà cung cấp, điều khoản, giá đại lý. |
| Hằng ngày | Duyệt giá và nội dung tour do nhân viên lập (xem [Lập và duyệt](#lập-và-duyệt-maker-checker)). |
| Hằng ngày | Theo dõi rủi ro: booking on-request sắp tới hạn, hoá đơn đại lý quá hạn. |
| Hằng tuần | Lợi nhuận theo lượt khởi hành, chuyến và đại lý ở Booking **Costs & profit › Profit**. Chỉ tin con số khi cờ "costs recorded" (đã có chi phí) bật. |
| Hằng tuần | Tiến độ đại lý pilot và tour bán được theo nước. Xem lại các thay đổi giá do tech lead lập. |

### Ứng dụng nào cho từng việc

| Việc | Ứng dụng và trang |
|---|---|
| Tiền vào và ra, giá, nhà cung cấp, hoá đơn đại lý | Booking |
| Duyệt nội dung tour | CIS (Review Queue và Content workspace); một dòng "CIS" trên Today của Booking (có cùng Today) |
| Duyệt cài đặt, xoá dữ liệu của tenant, hoá đơn AWS và chi phí tháng | CIS (Spend › Monthly bills, Needs your approval) |
| Xem các đại lý | CIS **Tenants › Agencies (CRM)**, chỉ đọc |
| Mọi bước của hệ thống giá | [Đưa chủ doanh nghiệp vào hệ thống và làm việc với hệ thống giá](business-owner-onboarding-and-pricing.vi.md), Phần C |

### Việc chỉ bạn duyệt

- Giá và nội dung tour do nhân viên lập.
- Chi trả nhà cung cấp, đổi tài khoản ngân hàng nhà cung cấp và điều khoản. Đây là quy tắc của đội: code cho mọi admin
  Booking thao tác, nên Today đặt các dòng này ở dải Decide của bạn và ở dải Watch của tech lead.
- Việc chính bạn lập, khi công tắc tự duyệt của chủ doanh nghiệp đang bật. Công tắc này không bao giờ áp cho stop-sale
  hay việc xoá. Booking liệt kê mọi lần tự duyệt để kiểm lại sau.
- Trả tiền một hoá đơn nhà cung cấp bạn đã tự duyệt, và chiết khấu hạng đại lý hoặc bảng giá (rate card) do bạn lập,
  khi các công tắc tương ứng đang bật. Công tắc bảng giá tắt trước khi có hệ thống production đầu tiên hoặc đại lý trả
  tiền đầu tiên.

## Nhân viên content + B2B

Vai trò của bạn: preset **Content + B2B desk** (có cùng Today). Preset này cho vai trò tuỳ biến "Content writer" trong
CIS và vai trò Sales trong Booking. Bạn không bao giờ ghi nhận chi trả (chỉ admin làm), không bao giờ duyệt hoá đơn nhà
cung cấp và không bao giờ đọc đầy đủ thông tin ngân hàng (chỉ admin và finance). Sales đọc được hoá đơn nhà cung cấp
và lịch chi trả, và thấy tên ngân hàng cùng 4 số cuối tài khoản của nhà cung cấp.

> [!IMPORTANT]
> Tech lead áp preset trước lần đăng nhập đầu tiên của bạn. Trước lúc đó, Booking từ chối tài khoản với thông báo "no
> Booking role" (chưa có vai trò Booking).

### Đăng nhập xong vào đâu và thấy gì trước tiên

- Hôm nay: Booking mở ở **Dashboard**; CIS mở ở **Home › My work** với tour chưa có ảnh bìa, thẻ địa điểm cần kiểm,
  tour đang chờ trong Review Queue và bản nháp supply.
- Có cùng Today: bắt đầu buổi sáng ở **Today** của Booking, việc B2B có hạn chót lên trước:
  1. Booking on-request, theo hạn chót.
  2. Yêu cầu gửi nhà cung cấp chưa có trả lời.
  3. Chuyến khởi hành trong 21 ngày mà còn thiếu thông tin khách.
  4. Một chip dạng "CIS · Review Queue 25" mở **Today** của CIS cho phần việc nội dung.
  5. Các chip lọc All, B2B desk và Content.

Những gì bạn thấy:

- Booking: **B2B desk** (on-request, yêu cầu nhà cung cấp, booking của đại lý, lượt khởi hành), Trip cases,
  Proposals, Pricing calculator, Departures, Trip checks. Supply chỉ đọc.
- CIS **AA Catalogue**: Upload, Content workspace, Rewrite, Review Queue, Master Content, Atoms & routes, Photos,
  Place cards, Facts, Reference prices (chỉ đọc), Supply copy, AA content. Places mở ở chế độ chỉ đọc (có cùng Today).

Những gì bị ẩn: Booking Admin (Staff, Roles, Audit), hoá đơn và quyết toán đại lý, tab Profit và mọi nút Approve; CIS
Tenants, AI & spend và phần lớn Platform.

### Việc hằng ngày và hằng tuần

| Khi nào | Việc |
|---|---|
| Hằng ngày | Booking **B2B desk › On-request**: trả lời trước hạn chót. |
| Hằng ngày | Gửi và đôn yêu cầu tới nhà cung cấp. Nhập các booking đại lý gửi qua e-mail hoặc chat. Chạy Trip checks cho các chuyến sắp đi. |
| Hằng ngày | CIS **Review Queue**: đọc tour đã viết lại và đề xuất chấp nhận hoặc từ chối. Chủ doanh nghiệp chấp nhận: chấp nhận là đăng tour. |
| Hằng ngày | CIS **Content workspace**: làm hoặc sửa tour, mở bản xem trước trên TripPlanner, rồi gửi chủ doanh nghiệp duyệt. |
| Hằng ngày | CIS **Photos**: chọn ảnh bìa cho tour chưa có. |
| Hằng tuần | Supply copy cho khách sạn và dịch vụ của Booking. AA content: bộ tài liệu chuẩn bị (prep pack) và mẫu tin nhắn cho CRM. |
| Hằng tuần | CIS **Place cards**: đánh dấu thẻ địa điểm verified hoặc rejected (chỉ trạng thái). Các thẻ cần kiểm nay đến dưới dạng một mẫu nhỏ hằng tuần; cho tới khi trang Place cards hiện mẫu đó, tech lead gắn nhãn các thẻ trong mẫu (khi reject ghi rõ sai chính địa điểm hay sai một thông tin). Không dựng lại thẻ: nhóm có quá nhiều thẻ sai được báo cho tech lead thành một ngoại lệ. |
| Hằng tuần | Chạy viết lại tour theo nước khi tech lead yêu cầu. |

### Ứng dụng nào cho từng việc

| Việc | Ứng dụng |
|---|---|
| Trả lời đại lý, trip case, nhà cung cấp, chuyến sắp đi | Booking |
| Viết, kiểm và chuẩn bị tour, ảnh, thẻ địa điểm | CIS |
| Xem tour trông thế nào với khách du lịch | Link xem trước TripPlanner trong CIS Content workspace |

### Việc chỉ bạn duyệt

Không có việc nào bạn duyệt một mình. Giá và nội dung tour của bạn chờ chủ doanh nghiệp. Xem mục tiếp theo.

## Lập và duyệt (maker-checker)

Một người lập, một người khác duyệt. Booking từ chối một giá khi chính người lập định duyệt nó (`maker_checker`). Khi
có Today, người duyệt thấy việc trong một hộp duyệt (**To approve** trên trang mới **Approvals** của Booking) và người
lập thấy nó ở **My submissions waiting**. Hôm nay người duyệt tìm việc ở dải **To approve or pay** trên Dashboard của
Booking và trên các trang giá, mùa, stop-sale.

| Việc | Người lập | Người duyệt | Ở đâu |
|---|---|---|---|
| Nội dung tour: tour mới hoặc tour viết lại, trước khi đăng | Nhân viên | Chủ doanh nghiệp (bắt buộc) | CIS Content workspace và Review Queue |
| Giá, mùa, stop-sale, add-on | Nhân viên (khi đã được phép nhập giá, xem bên dưới), tech lead hoặc chủ doanh nghiệp | Chủ doanh nghiệp, hoặc tech lead với việc chính chủ doanh nghiệp lập | Booking **Approvals** (có cùng Today); hôm nay là dải **To approve or pay** trên Dashboard của Booking và các trang giá, mùa, stop-sale |
| Booking dưới biên lợi nhuận sàn, phí huỷ thấp hơn, allotment | Nhân viên ở bàn B2B | Chủ doanh nghiệp (tech lead dự phòng) | Hộp duyệt của Booking (có cùng Today) |
| Cài đặt CIS, ngoại lệ tuân thủ, xoá dữ liệu | Một admin | Admin còn lại | CIS **Needs your approval** |
| Chi trả nhà cung cấp, đổi tài khoản ngân hàng nhà cung cấp, điều khoản | - | Chỉ chủ doanh nghiệp | Booking (dải Decide, có cùng Today) |

Điều đang đúng trong code hôm nay:

- **Nội dung tour.** Đã bắt buộc. Vai trò tuỳ biến CIS "Content writer" của nhân viên giữ `review.act` và
  `content.write` nhưng không giữ `content.publish`, và một vai trò tuỳ biến không có `content.publish` không bao giờ
  đăng được, dù setting `cis.content.publish_two_person` bật hay tắt. Trong CIS nhân viên không thấy Publish, Approve,
  Make current hay Unpublish: ở chỗ đó mỗi trang cho biết ai duyệt ("Đang chờ duyệt: quản trị viên hoặc trưởng nhóm
  nội dung sẽ đăng nội dung này"), và mỗi dòng Review Queue cho biết đang chờ ai và hạn khi nào. Một lượt viết lại do
  nhân viên khởi chạy sẽ chờ trong Review Queue. Trên bản nháp chữ của tour đã lưu, nhân viên bấm **Send for
  approval** (Gửi duyệt); bản nháp khi đó chờ trên CIS Today của chủ doanh nghiệp ở ô "Sent for your approval", cạnh
  mọi bản nháp dữ kiện đang mở (bản nháp dữ kiện không cần bước gửi). Lưu lại bản nháp là rút lại cho tới khi gửi lại.
  Không có chuông hay e-mail: chủ doanh nghiệp thấy khi mở Today. Một lượt viết lại mà công tắc tự đăng (chạy bóng)
  lẽ ra đã đăng được đánh dấu "Would have published" trong Review Queue, nơi chủ doanh nghiệp duyệt cùng lúc nhiều dòng
  như vậy.
- **Thay một tour đã đăng bằng bảng tính nhà cung cấp.** Trong CIS **Upload › Duplicate Review**, nhân viên không được
  chọn Replace cho tour đã từng đăng (đang bán, tạm dừng hoặc đã gỡ); dòng đó ghi rõ lý do. Nhân viên chọn Merge (thay
  đổi chờ chủ doanh nghiệp duyệt thành một bản nháp) hoặc Keep both (bảng tính được giữ thành một phiên bản phụ). Quản
  trị viên hoặc trưởng nhóm nội dung mới thay thế tour.
- **Giá.** Vai trò Sales trong Booking không nhập được giá. Khi nhân viên bắt đầu nhập giá hoặc add-on, tech lead cấp
  một vai trò tuỳ biến Booking nhân bản từ Sales. Vai trò tuỳ biến không bao giờ giữ được quyền duyệt, nên mọi giá
  nhân viên lập đều chờ chủ doanh nghiệp.
- **Tự duyệt** chỉ áp cho việc chủ doanh nghiệp lập, không bao giờ cho việc của nhân viên.

## Phía đại lý

Mọi thành viên đại lý đều thấy tour AA và giá net AA. Biên lợi nhuận luôn ẩn với trợ lý và người xem. Chủ đại lý và
biên tập viên viết lại tour và viết bài trong Content studio; thành viên CRM dùng CRM làm công cụ bán hàng. TripPlanner
là kênh của đại lý tới khách du lịch: một tour hiện ở đó khi đại lý có một phiên bản của tour được phép đăng. Đại lý
luôn vào Content trước.

> [!NOTE]
> Hôm nay một thành viên CRM chỉ có thành viên Content studio qua một lời mời riêng, và chỉ chủ đại lý, biên tập viên
> và tư vấn viên thấy giá net AA. Có cùng Today: mỗi thành viên CRM đều có thêm thành viên studio (chủ đại lý → owner,
> tư vấn viên → editor, trợ lý → viewer), và giá net AA bật sẵn cho trợ lý và người xem. Chủ đại lý tắt được cho từng
> đại lý.

### Chủ đại lý

Vai trò của bạn: owner trong Content studio và trong CRM; bạn cũng quản lý TripPlanner của đại lý.

- **Đăng nhập xong vào đâu.** Hôm nay: dashboard của Content studio. Có cùng Today: **Today** của đại lý
  (`/portal/today`):
  1. Dải việc (Late, Due today, Decide): hoàn tiền, giảm giá và hoa hồng đối tác cần duyệt, giữ chỗ AA sắp hết hạn,
     báo giá cuối đã đổi, lead mới từ TripPlanner.
  2. Khung cố định **What you sell**: tìm tour AA, tour mới hoặc đổi giá tuần này, link tới giá AA.
  3. Việc nội dung: bài viết chờ duyệt, bài sẵn sàng đăng.
  4. Tối đa bốn chỉ số KPI. Gói cước và hoá đơn dời vào **Account › Plan & bill**.
- **Những gì bạn thấy.** Tour AA (Marketplace) và giá AA của bạn (net B2B theo hạng hoặc hợp đồng); My Tours,
  Articles, Social posts và đăng lên WordPress hoặc Facebook; toàn bộ CRM với biên lợi nhuận, giá net và chi phí; lead
  TripPlanner. Bạn không bao giờ thấy dữ liệu của đại lý khác.
- **Hằng ngày.** Duyệt hoàn tiền vượt ngưỡng, giảm giá và hoa hồng đối tác. Theo dõi giữ chỗ AA sắp hết hạn và giá AA
  thay đổi. Giao lead TripPlanner mới cho một tư vấn viên.
- **Hằng tuần.** Chọn tour AA vào catalogue của bạn và duyệt bản viết lại, để chúng lên TripPlanner của bạn. Duyệt và
  đăng bài viết. Xem doanh số, tỉ lệ chốt, các hoá đơn AA bạn phải trả, đội ngũ và gói cước.
- **Chỉ bạn duyệt.** Hoàn tiền ở mọi mức, giảm giá, hoa hồng đối tác; lời mời và vai trò trong đội; cài đặt thanh
  toán; điều khoản; giao lại, xoá hoặc xuất dữ liệu khách; xuất dữ liệu đại lý; quyền hỗ trợ của AA vào đại lý của bạn;
  cài đặt TripPlanner; yêu cầu add-on; kênh đăng, thành viên và thanh toán của studio.

| Việc | Ứng dụng |
|---|---|
| Bán gì và giá bao nhiêu | Content studio (Marketplace, AA prices) |
| Viết lại tour, viết bài | Content studio |
| Bán, báo giá, giữ chỗ và xác nhận với AA, thu tiền | CRM |
| Tiếp cận khách du lịch | TripPlanner (trang của bạn hoặc tên miền riêng); lead về CRM |

### Tư vấn viên đại lý

Vai trò của bạn: agent trong CRM. Trong Content studio: hôm nay không có nếu không được mời; mặc định là editor (có
cùng Today), và chủ đại lý có thể hạ xuống viewer. Bạn đọc được cài đặt TripPlanner.

- **Đăng nhập xong vào đâu.** Hôm nay: dashboard của Content studio nếu bạn có thành viên studio; nếu không, bạn thấy
  "No Content studio access", nên hãy xin chủ đại lý một lời mời studio. Có cùng Today: **Today** của đại lý với "my
  trips" (chuyến của tôi) theo bước tiếp theo (khách vừa trả lời, đặt cọc tới hạn, thiếu giấy tờ), nút **New trip**,
  khung **What you sell** và, với người mới, ba bước: tạo chuyến, tìm tour AA, gửi đề xuất.
- **Những gì bạn thấy.** Tour AA, giá net AA và điều kiện đặt với AA; toàn bộ CRM; phần lớn Settings chỉ đọc; My
  Tours và Articles khi bạn là editor. Bị ẩn: đội ngũ, gói cước và hoá đơn của đại lý, xuất dữ liệu, nhập và gộp khách,
  thay đổi cài đặt.
- **Hằng ngày.** Tạo chuyến từ cuộc gọi, WhatsApp và e-mail; làm đề xuất từ tour AA; giữ chỗ và xác nhận với AA. Trả
  lời khách, đôn đặt cọc và thu giấy tờ trước ngày đi. Nhận lead TripPlanner.
- **Hằng tuần.** Viết lại một hoặc hai tour hoặc một bài cho trang của đại lý (khi là editor). Xem tour AA mới hoặc
  đổi giá.
- **Việc bạn duyệt.** Xác nhận một dòng AA (cùng chủ đại lý): việc này tạo một booking thật ở AA. Hoàn tiền dưới ngưỡng
  của chủ đại lý.

| Việc | Ứng dụng |
|---|---|
| Tour và giá | Content studio, hoặc tab AA trong trình dựng chuyến của CRM |
| Bán, báo giá, giữ chỗ và xác nhận với AA | CRM |
| Viết lại tour, viết bài | Content studio |
| Khách du lịch tự lên kế hoạch | TripPlanner; lead về CRM |

### Người xem studio

Vai trò của bạn: viewer trong Content studio (chỉ đọc). Một trợ lý CRM mặc định có thành viên này (có cùng Today).

- **Đăng nhập xong vào đâu.** Hôm nay: dashboard của Content studio. Có cùng Today: **Today** của đại lý với khung
  **What you sell** và nội dung đại lý đã đăng.
- **Những gì bạn thấy.** Tour AA, giá "from" (giá từ), và giá net AA (bật sẵn, có cùng Today; hôm nay trang giá AA bảo
  bạn hỏi chủ đại lý). Nội dung đã đăng, thương hiệu và dữ kiện.
- **Những gì bị ẩn.** Biên lợi nhuận; gói cước và hoá đơn (chỉ chủ đại lý, có cùng Today). Hôm nay một số nút ghi vẫn
  hiện và việc lưu bị từ chối; có cùng Today các nút này bị ẩn.
- **Hằng ngày.** Đọc và sao chép nội dung đã đăng.
- **Việc bạn duyệt.** Không có.

Nếu bạn cũng là trợ lý CRM: CRM ẩn biên lợi nhuận, việc sửa các trường tiền, việc xác nhận với AA, giá AA trong CRM,
việc đăng đề xuất và marketing, và bạn chỉ nhắn tin cho khách trên các chuyến được giao. Việc hằng ngày của bạn là hộ
chiếu, danh sách phòng (rooming list) và voucher trên các chuyến được giao.

## Khách du lịch

TripPlanner, với tư cách khách vãng lai. Không có tài khoản: một cookie trình duyệt chứng minh chuyến là của bạn, và bạn
quay lại qua link đại lý gửi từ CRM của họ.

- **Những gì bạn thấy.** Trên trang demo của AA: catalogue AA. Trên trang của một đại lý (`/{agency}` hoặc tên miền
  riêng của đại lý): chỉ tour của đại lý đó với giá "from" của đại lý. Trình lập kế hoạch trên bản đồ, trợ lý AI, chia
  sẻ, in và xuất lịch.
- **Những gì bị ẩn.** Chuyến của người khác, giá net. Trang AA trên tên miền của đại lý trả về "not found".
- **Gửi kế hoạch.** Trên trang của đại lý, **Send to {agency}** biến chuyến của bạn thành một lead trong CRM của đại lý
  đó. Trang demo của AA chỉ có **Share this trip**.
- Có cùng Today: thẻ **Continue your trip** khi trình duyệt đã có một chuyến, và màn chào của đại lý có tour của đại lý
  trước khi vào bản đồ.

## Các vai trò khác trong code (hôm nay chưa dùng)

Các vai trò này có trong ứng dụng nhưng chưa ai giữ. Ba người trong đội kiêm phần việc của chúng.

| Vai trò (ứng dụng) | Mục đích | Hôm nay ai kiêm |
|---|---|---|
| Content Team, Tenant content QA (CIS) | Viết nội dung AA; kiểm nội dung của đại lý | Nhân viên (vai trò tuỳ biến "Content"); tech lead với việc kiểm nội dung đại lý |
| Product & operations (Booking) | Lập và duyệt giá và hợp đồng | Chủ doanh nghiệp và tech lead |
| Finance (CIS, Booking) | Hoá đơn và thanh toán của đại lý, cài đặt thanh toán | Chủ doanh nghiệp |
| AI Operations (CIS) | Nhà cung cấp AI, trần, chi tiêu AI | Tech lead |
| Support, Customer Success (CIS, Partner `/staff`) | Hỗ trợ các đại lý trong danh sách phụ trách, phiên hỗ trợ | Tech lead |

## Đọc thêm

- [App access and operations](app-access-and-operations.vi.md): tài khoản và đăng nhập cho từng ứng dụng.
- [Đưa chủ doanh nghiệp vào hệ thống và làm việc với hệ thống giá](business-owner-onboarding-and-pricing.vi.md): hệ
  thống giá từng bước.
- Runbook: [CIS admin](cis-admin-runbook.vi.md), [Booking admin](booking-admin-runbook.vi.md),
  [Booking price setup](booking-price-setup.vi.md), [CRM](crm-runbook.vi.md),
  [Content studio](content-studio-runbook.vi.md), [TripPlanner](tripplanner-runbook.vi.md).
