---
id: GUIDE-12-crm
title: Runbook CRM
description: Cách đại lý đối tác và nhân sự Adventure Asia vào CRM cho đại lý (AA Partner), các vai trò owner, agent và assistant làm được gì, các luồng hằng ngày từ yêu cầu tới thanh toán, console nhân sự AA và trang admin Agencies (CRM), và làm gì khi có gì đó sai.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-crm-web, aa-crm-api, aa-cis-frontend]
last_reviewed: 2026-12-10
review_every_days: 90
related: [GUIDE-12, GUIDE-12-content-studio, GUIDE-12-cis-admin, GUIDE-04, OPS-04, AA-1020]
lang: vi
translation_of: docs/guides/crm-runbook.md
---

# Runbook CRM

Thuộc bộ [truy cập và vận hành các ứng dụng](app-access-and-operations.vi.md). Đây là bản tiếng Việt của
[crm-runbook.md](crm-runbook.md).

## Có gì thay đổi (03/12/2026)

Mới trong khoảng 30/11 tới 03/12/2026:

- **Dòng AA chờ nhà cung cấp của AA.** Trên khung **Bookings** của một chuyến đi, dòng AA mà AA đang hỏi nhà cung cấp
  của mình hiện "Waiting for supplier · due <time>", rồi "Supplier confirmed". **Confirm with AA** chỉ thực hiện được
  sau khi nhà cung cấp đã xác nhận. Xem [Mục AA và nhà cung cấp của AA](#mục-aa-và-nhà-cung-cấp-của-aa).
- **Trang của khách không cho đặt mục nào trước khi AA xác nhận.** Một mục AA mà AA chưa xác nhận hiện "AA is
  confirming availability (not bookable yet)". Khách vẫn giữ chỗ được, nhưng chỉ chấp nhận được khi AA đã xác nhận.
- **Giá AA cho biết mỗi giá đã gồm những gì.** Mỗi tour trên **AA prices** hiện "Includes: ..." (đêm khách sạn và bữa
  ăn) và một khung **What's included**; file CSV có các cột tương ứng. Trình dựng báo giá cảnh báo khả năng trùng bữa
  tối. Xem [Giá AA](#giá-aa-owner-và-agent).
- **Tour AA là tour riêng.** Giá AA mỗi người phụ thuộc số khách đặt cùng nhau; không còn quy tắc theo quy mô đoàn.
- **Khi gói CRM kết thúc.** Một dải thông báo cho biết ngày cuối CRM còn mở; sau ngày đó phần lớn trang CRM đóng lại
  kèm thông báo gia hạn. Việc lấy dữ liệu ra, rời AA Partner và xin gia hạn vẫn mở. Xem
  [Khi gói CRM kết thúc](#khi-gói-crm-kết-thúc).

Cũng thay đổi từ lần rà soát trước của trang này (01/11/2026): các mục menu mới (**Departures**, **My account with AA**,
**AA prices**, **Partners**, **Services**), mục riêng của đại lý trên một chuyến đi chỉ còn vé máy bay, visa, bảo hiểm du
lịch và phí dịch vụ của đại lý, tìm kiếm trên toàn đại lý, bước xác nhận hoặc **Undo** cho các thao tác về tiền, pháp
lý, xuất bản và xoá, USD là tiền tệ mặc định, và nháp trả lời bằng AI từ một model AI thật.

## 1. Ai dùng

CRM cho đại lý (người dùng thấy tên **AA Partner**) là ứng dụng Adventure Asia cấp cho các đại lý du lịch đối tác để
quản lý khách hàng của chính họ, có sẵn tour Adventure Asia bên trong. Bốn nhóm sử dụng:

| Nhóm | Ở đâu | Để làm gì |
|---|---|---|
| **Đội ngũ đại lý**: owner, agent, assistant | Ứng dụng đại lý | Yêu cầu, khách hàng, báo giá, thanh toán, đặt chỗ, đội ngũ và cài đặt |
| **Khách du lịch của đại lý** | Các trang mở từ đường link đại lý gửi | Biểu mẫu yêu cầu, báo giá, cổng khách du lịch. Họ không bao giờ có tài khoản |
| **Bộ phận hỗ trợ và điều hành mặt đất của Adventure Asia** | Console nhân sự AA (`/staff`) | Đọc dữ liệu của một đại lý khi owner cho phép; xem những gì khách du lịch chia sẻ cho các tour Adventure Asia đã xác nhận |
| **Admin của Adventure Asia** | CIS admin › **Agencies (CRM)** | Tạo đại lý, mời owner đầu tiên, khoá và mở khoá, mức sử dụng |

Đại lý sở hữu dữ liệu khách hàng của mình; Adventure Asia chỉ xử lý dữ liệu đó. Vì vậy nhân sự Adventure Asia chỉ
thấy số liệu sử dụng, không bao giờ thấy chuyến đi hay doanh thu, trừ khi owner cho phép truy cập hỗ trợ.

## 2. Địa chỉ

| Trang | Địa chỉ Dev |
|---|---|
| Ứng dụng đại lý (CRM, và Content studio trên cùng host) | `https://portal.lumiguides.it.com` |
| Trang cho khách du lịch (biểu mẫu, báo giá, cổng khách du lịch) | `https://go-dev.lumiguides.it.com/c/...` (chỉ qua đường link đại lý gửi; mở host trần không thấy gì) |
| Console nhân sự AA | `https://portal.lumiguides.it.com/staff` |
| Trang health của CRM | `https://portal.lumiguides.it.com/health` |
| Trang admin Đại lý CRM (Tenant › Đại lý CRM) | `https://aa-cis.lumiguides.it.com/admin/tenants/agencies` |

Host cũ `partner-dev.lumiguides.it.com` chuyển tiếp sang `portal.lumiguides.it.com`.

## 3. Lấy tài khoản

### Một đại lý mới (Adventure Asia)

1. Một admin Adventure Asia thuộc nhóm nhân sự CRM platform-admin mở CIS admin › **Agencies (CRM)**.
2. **Create agency**: chọn nguồn đại lý (**For a CIS tenant**, hoặc **New synthetic agency (test)**), rồi **Agency
   name**, **Default language and region** và ticket hỗ trợ hoặc Jira mà đại lý thuộc về (ví dụ `SUP-1024`; ticket được
   ghi vào nhật ký truy cập của đại lý). Chưa có thành viên nào được tạo.
3. Mở ngăn chi tiết của đại lý và chọn **Invite first owner** với địa chỉ e-mail của owner. Địa chỉ không bao giờ được
   lưu dạng đọc được hay hiện lại.

Một đại lý mới nhận số chỗ theo gói CRM của nó trong CIS. CRM tính phí theo người dùng, từ một người dùng (mức tối
thiểu của gói, sửa ở CIS Tenants › Plans & add-ons); mỗi thành viên đang hoạt động và mỗi lời mời còn mở giữ một chỗ.

### Tham gia một đại lý (mọi thành viên)

1. Mở e-mail "Your invitation to AA Partner" và chọn **Open invitation**.
2. Trang hiện địa chỉ để đăng nhập và một **mật khẩu dùng một lần**, chỉ hiện một lần. Giữ trang mở và chọn **Continue
   to sign in**.
3. Đăng nhập bằng mật khẩu dùng một lần, rồi tự chọn mật khẩu của mình.
4. Cài một **ứng dụng xác thực** trên điện thoại và nhập mã của nó. Luôn bắt buộc đăng nhập hai bước.
5. Chọn **Accept invitation**, rồi **Go to AA Partner**.

Nếu mất mật khẩu dùng một lần trước lần đăng nhập đầu, hãy xin owner một lời mời mới.

### Owner mời đội ngũ

1. **Settings › Team & roles › Team, roles and plan**.
2. **Invite someone**: địa chỉ e-mail và vai trò (owner, agent hoặc assistant), rồi **Send invitation**.
3. Lời mời hiện trạng thái **Invited** cho tới khi người đó chấp nhận. Owner đổi vai trò hoặc gỡ một thành viên tại
   đây; chuyến đi và khách hàng đang mở của thành viên bị gỡ chuyển vào hàng đợi giao lại trên cùng trang.

### Console nhân sự Adventure Asia

Console dùng kiểu đăng nhập nhân sự (e-mail công ty và mã dùng một lần). Tech lead thêm tài khoản nhân sự của bạn vào
nhóm **điều hành mặt đất**, nhóm **hỗ trợ đại lý**, hoặc cả hai. Không có nhóm nào thì console đăng xuất bạn kèm một
thông báo.

## 4. Đăng nhập và đăng xuất

### Đội ngũ đại lý

1. Mở `https://portal.lumiguides.it.com` và chọn **Sign in**.
2. Nhập e-mail, mật khẩu và mã từ ứng dụng xác thực.
3. Nếu bạn thuộc nhiều đại lý, chọn một. Một đại lý bị khoá hiện "This agency is locked by AA".
4. Để đăng xuất, chọn **Sign out** trong menu. Thao tác này cũng đăng xuất bạn khỏi Content studio.

### Nhân sự Adventure Asia

Mở `https://portal.lumiguides.it.com/staff` và chọn **Sign in with your AA staff
account**. Đăng xuất khỏi console (**Sign out of the staff console**) không ảnh hưởng phiên đại lý nào.

### Khách du lịch

Khách du lịch mở đường link đại lý gửi. Cổng khách du lịch hỏi một mã gửi tới e-mail của họ.

## 5. Vai trò

| Vai trò | Làm được gì |
|---|---|
| **Owner** | Mọi thứ: đội ngũ và gói, cài đặt thanh toán, nhập dữ liệu, dữ liệu và quyền riêng tư, nhật ký truy cập, cho phép hỗ trợ AA, danh sách việc bắt đầu |
| **Agent** | Việc bán hàng trên chuyến đi và khách hàng, báo giá, thanh toán và đặt chỗ; thấy biên lợi nhuận và **Commissions**; không có cài đặt đội ngũ hay cài đặt của owner |
| **Assistant** | Việc hằng ngày của đội, không có **Commissions**, **Marketing** hay bất kỳ số biên lợi nhuận, giá net hoặc hoa hồng nào |

Ẩn một mục menu chỉ để tiện: máy chủ kiểm vai trò ở mọi thao tác.

Nhóm nhân sự AA: **hỗ trợ đại lý** chỉ được đọc một đại lý khi owner của đại lý đó cho phép hỗ trợ; **điều hành mặt
đất** đọc các ops release và có thể mở truy cập khẩn cấp; nhóm **CRM platform-admin** thực hiện thay đổi trên
**Agencies (CRM)**. Mỗi lần nhân sự xem một trang được ghi vào nhật ký truy cập của đại lý, owner đọc được.

## 6. Menu (ứng dụng đại lý)

- **Home**: việc cần bạn xử lý, danh sách việc bắt đầu, 12 tháng qua.
- **CRM**: **Pipeline**, **Clients**, **Inbox**, **Tasks**, **Travelling now**, **Calendar**, **Departures**.
- **Money**: **Payments**, **Bookings**, **My account with AA** (owner và agent: các đặt chỗ AA của bạn, hoá đơn AA gửi
  bạn và tình trạng thanh toán của bạn với AA), **AA prices** (owner và agent), **Commissions** (owner và agent),
  **Partners** (đại lý con, người giới thiệu và đại lý trực tuyến mang khách tới cho bạn, và hoa hồng bạn trả họ).
- **Grow**: **Reports**, **Marketing**, **Suppliers**, **Services** (các dịch vụ thêm của riêng bạn kèm giá, sẵn sàng
  thêm vào chuyến đi), **Library**, **Automations**.
- **Apps**: **Open Content studio** (khi đại lý cũng là tenant) và, với owner, **Trip planner: request add-on**.
- **Settings** và **Help & what's new**.

Ứng dụng mở bằng tiếng Anh. Đổi ngôn ngữ và định dạng ngày ở **Settings › Language and dates**.

**Search** tìm khách hàng theo nguyên địa chỉ e-mail, nguyên số điện thoại có dấu + và mã quốc gia, hoặc nguyên các từ
trong tên, và cả chuyến đi, đặt chỗ, nhà cung cấp và dịch vụ (khi tìm kiếm đã được bật cho đại lý của bạn). Số tiền dùng
các loại tiền tệ Adventure Asia đã bật, mặc định là USD. Các thao tác chuyển tiền, xuất bản một văn bản pháp lý hoặc xoá
một thứ gì đó sẽ hỏi bạn xác nhận trước; một số thao tác hiện **Undo** trong vài giây sau đó.

## 7. Việc hằng ngày

### Ngày đầu tiên (owner)

1. Mở **Home** và danh sách **Get started**. Ba bước là bắt buộc; các bước khác có thể để sau (**Later**).
2. Đọc và chấp nhận **Shared responsibility** (một lần, chỉ owner).
3. **Settings › Getting started › Connections and privacy**: kết nối hộp thư riêng, thanh toán thẻ hoặc chuyển khoản,
   SMS và WhatsApp. Đây là tài khoản của chính đại lý bạn; Adventure Asia không cung cấp chúng.
4. **Settings › Getting started › Import clients** (owner): tải lên một file CSV hoặc Excel. Một lần chạy thử cho thấy
   kết quả trước khi lưu bất cứ thứ gì.

### Nhận yêu cầu

1. **Settings › Inquiry forms › Inquiry forms and embed code**, rồi **New form**.
2. **Copy** mã nhúng vào website của bạn, hoặc chia sẻ đường link biểu mẫu.
3. Mỗi yêu cầu hiện trên **Pipeline** ở cột **Inquiry**. Yêu cầu lặp lại từ cùng một người được gộp vào chuyến đi đang
   mở.
4. Với yêu cầu qua điện thoại, gặp trực tiếp hoặc tin nhắn, chọn **New trip** ở đầu **Home** hoặc **Pipeline**, chọn
   **New client** hoặc **Existing client**, rồi **Create trip**. Với tin nhắn ở mục **Not matched** trong **Inbox**,
   chọn **New client and trip**.

### Xử lý một chuyến đi từ yêu cầu tới đặt chỗ

1. Trên **Pipeline**, mở thẻ chuyến đi. Chuyển nó qua **Qualifying**, **Proposal**, **Booked**, **Pre-departure**,
   **Travelling**, **Completed** (hoặc **Lost** / **Cancelled**).
2. Dựng báo giá trong chuyến đi: các ngày và các mục Adventure Asia (tour, khách sạn và đêm thêm, đưa đón, hướng dẫn
   viên, vé, bữa ăn và hoạt động, có giá thực và giữ chỗ). Mục riêng của bạn là vé máy bay, visa, bảo hiểm du lịch và
   phí dịch vụ của bạn, đặt trên một khối **Other**; bạn tự đặt chúng và chúng không bao giờ được gửi tới Adventure
   Asia. Với đêm khách sạn trước hoặc sau một tour, dùng **Ask AA for extra nights**.
3. **Send to the client**. Khách mở đường link báo giá, chọn phương án và chấp nhận. Muốn đổi sau khi đã gửi thì cần
   **New version**. Khách không chấp nhận được một mục AA mà AA chưa xác nhận (xem
   [Mục AA và nhà cung cấp của AA](#mục-aa-và-nhà-cung-cấp-của-aa)).
4. Khi khách thanh toán: **Record payment**. Các dòng tour Adventure Asia được xác nhận sau khi có tiền cọc.
5. **Send portal link** cấp cho khách du lịch cổng của họ: giấy tờ, chuyến bay, thoả thuận cần ký, và lịch trình
   chuyến đi, xem được cả khi không có mạng trên điện thoại.

### Mục AA và nhà cung cấp của AA

Khi bạn báo giá một mục AA, và một lần nữa khi khách giữ chỗ, Adventure Asia hỏi các nhà cung cấp của mình (khách sạn,
vận chuyển, hướng dẫn viên) để xác nhận. Trên khung **Bookings** của chuyến đi, dòng AA hiện câu trả lời dưới trạng thái của nó:

| Dòng hiện | Ý nghĩa |
|---|---|
| "Waiting for supplier · due <time>" | AA đã hỏi nhà cung cấp; thời điểm (theo múi giờ của đại lý) là hạn nhà cung cấp phải trả lời |
| "Supplier confirmed" | Nhà cung cấp đã xác nhận; AA có thể xác nhận dòng này |
| "Supplier confirmed at a new price: AA will update the quote" | Chờ báo giá mới của AA; chưa cần làm gì |
| "Supplier declined: ask AA for another option" | Hỏi người phụ trách của bạn ở Adventure Asia một phương án khác, rồi báo giá phương án đó |

- **Confirm with AA** chỉ hiện khi nhà cung cấp đã xác nhận (kể cả xác nhận với giá mới). Nếu AA vẫn từ chối, khung
  báo "AA confirms once its suppliers have confirmed this line."
- Trên trang báo giá của khách, một mục AA mà AA chưa xác nhận hiện "AA is confirming availability (not bookable
  yet)". Khách vẫn chọn được **Check availability and continue** để giữ chỗ; khi đó khung giữ chỗ báo AA đang xác nhận
  chỗ với nhà cung cấp và khách chấp nhận được khi AA đã xác nhận xong. Nếu khách thử chấp nhận sớm hơn, trang báo AA
  vẫn đang xác nhận. Trang báo khách "Your agent will let you know", vì vậy hãy báo khách khi AA đã xác nhận: lúc đó mục
  hiện "Confirmed when you pay".
- Một mục AA mà AA không hỏi nhà cung cấp được (ví dụ một tour AA tính giá bằng tay) vẫn không đặt được trên trang của
  khách. Hãy đặt giúp khách từ khung **Bookings** của chuyến đi.

### Giá AA (owner và agent)

1. **Money › AA prices** liệt kê giá Adventure Asia dành cho đại lý của bạn theo tour, mùa và số khách (tour riêng), kèm
   chiết khấu của đại lý và giá bán lẻ gợi ý. Giá mỗi người là giá ở phòng đôi, có phụ thu phòng đơn, giá trẻ em và em
   bé bên cạnh. Giá chỉ để tham khảo: báo giá mới là giá ràng buộc. Điều kiện đặt chỗ của AA (tiền cọc, phần còn lại,
   phí huỷ) nằm dưới bảng.
2. Tour AA là tour riêng: giá mỗi người phụ thuộc số khách đặt cùng nhau. Không có giá đoàn và không có quy tắc theo quy
   mô đoàn.
3. Dưới mỗi tour, "Includes: 4 nights BB, 2 dinners" (ví dụ) cho biết giá đã gồm những đêm khách sạn nào, kèm chế độ ăn,
   và những bữa ăn nào. **What's included** mở phần chi tiết: từng chế độ ăn viết đầy đủ (BB = phòng và bữa sáng, HB =
   bữa sáng và bữa tối, v.v.), các bữa ăn, và danh sách "Included" và "Not included" của AA. Tour không có dòng này vẫn
   hiện giá như trước; hãy hỏi Adventure Asia giá đó gồm những gì.
4. **Download CSV** lưu cùng danh sách thành một file. Các cột `includes`, `cis_inclusions` và `cis_exclusions` ghi
   những gì mỗi giá đã gồm và các dòng đã gồm / không gồm của AA (nhiều dòng nối bằng " | "). **Print** in bảng.
5. Trong trình dựng báo giá, khi bạn thêm một mục AA hoặc chọn **Refresh AA prices**, dòng trạng thái có thể báo
   "Possible double dinner (...)": đêm khách sạn đã gồm bữa tối và AA cũng tính một bữa tối trong ngày đó. Giá giữ nguyên
   như đã báo và AA kiểm tra lại với nhà cung cấp. Cảnh báo không được lưu: tải lại trang thì không hiện nữa.

### Khách hàng

1. **Clients** chỉ liệt kê tên. **New client** thêm một khách bằng tay.
2. Thông tin liên lạc, giấy tờ tuỳ thân và thông tin sức khoẻ chỉ mở khi bấm **Reveal**, kèm lý do. Mỗi lần mở được ghi
   vào nhật ký truy cập.

### Tiền và theo dõi

- **Payments** và **Bookings**: đã trả, còn nợ và đã đặt. **Commissions** (owner và agent).
- **My account with AA**: các đặt chỗ AA của bạn, hoá đơn AA gửi bạn và tình trạng thanh toán của bạn với AA (owner và
  agent).
- **Travelling now**, **Departures** và **Calendar**: ai đang đi hôm nay, các đoàn khởi hành mà chuyến đi của bạn tham
  gia, và việc sắp tới; lịch có thể đồng bộ sang Google, Outlook hoặc Apple Calendar qua một đường link riêng. Mỗi thành
  viên cũng có thể để CRM thêm đoàn khởi hành và công việc của mình vào lịch Google hoặc Microsoft 365 riêng: kết nối ở
  **Settings › Your calendar** (mọi vai trò; trang **Calendar** có đường dẫn tới đó), hoặc ở Content studio,
  **Account › Integrations**. Trên trang xin quyền của Google, hãy đánh dấu quyền xem và sửa sự kiện trong lịch của
  bạn: thiếu quyền này thì không có gì được kết nối và trang sẽ đề nghị bạn kết nối lại. Trạng thái hiện **Up to date**
  (đã cập nhật), **Needs a reconnect** (cần đăng nhập lại bằng **Reconnect**) hoặc **Adventure Asia is finishing the
  setup** (Adventure Asia đang hoàn tất thiết lập, bạn không cần làm gì). **Disconnect** hỏi lại trước, rồi gỡ các sự
  kiện CRM đã thêm.
- **Reports**: số liệu riêng của đại lý.

### Cho phép bộ phận hỗ trợ Adventure Asia (owner)

1. **Settings › Data and privacy › AA support access**.
2. **Allow AA support** trong 1 tới 7 ngày, chỉ đọc. Việc hiện tên vẫn tắt trừ khi bạn bật.
3. Một dải màu hổ phách hiện trên mọi trang khi đang cho phép hỗ trợ. **End now** dừng ngay lập tức.

Dải màu đỏ nghĩa là **truy cập khẩn cấp**: Adventure Asia mở nó mà không cần bạn cho phép, vì lý do bảo mật, dữ liệu
hoặc pháp lý, trong tối đa 60 phút. Owner nhận một e-mail và dải này tự đóng.

### Khi gói CRM kết thúc

Nếu gói CRM của đại lý kết thúc (bị huỷ hoặc không gia hạn), CRM vẫn mở thêm vài ngày ân hạn:

1. Mọi trang hiện một dải thông báo: "Your agency's CRM plan has ended. The CRM stays open until <date>.", kèm cách gia
   hạn.
2. Sau ngày đó các trang CRM đóng lại và hiện "Your CRM plan has ended". Đóng CRM không xoá gì: dữ liệu của đại lý giữ
   nguyên. Các lượt gửi theo lịch và việc cập nhật lịch dừng lại.
3. Trên trang đó owner thấy **Renew the CRM** (xin lại CRM; yêu cầu được gửi tới Adventure Asia), **Take your data out**
   (bản xuất dữ liệu đại lý), và các bước rời AA Partner. Mỗi thành viên có thể ngắt kết nối lịch Google hoặc Microsoft
   365 của chính mình tại đó. Các thành viên khác đọc "Ask your agency owner". **Open Content studio** và **Switch
   agency** vẫn dùng được.
4. Đường link báo giá và biểu mẫu yêu cầu của khách vẫn hoạt động. Yêu cầu xoá dữ liệu của một khách vẫn được trả lời.

Khi gói hoạt động lại, CRM mở lại như trước.

### Rời đi hoặc xoá dữ liệu (owner)

**Chứng từ kế toán được giữ lại.** Chuyến đi, dịch vụ đặt chỗ hoặc nhà cung cấp có hoá đơn đã phát hành (mọi hoá đơn đã
có số), thanh toán đã ghi nhận, hoa hồng hoặc hoá đơn nhà cung cấp thì không xoá được: đây là chứng từ kế toán đại lý phải
lưu (theo thời hạn luật kế toán của nước đại lý quy định, thường 5 đến 7 năm kể từ khi kết thúc năm tài chính; CRM giữ
10 năm và nêu thời hạn do AA đặt, không bao giờ ngắn hơn). Trang
chuyến đi nêu lý do thay cho nút **Delete**; hãy huỷ chuyến (hoặc huỷ dịch vụ). Khách của chuyến đã xong, đã mất hoặc đã
huỷ mà chuyến có chứng từ như vậy (hoặc thoả thuận đã ký, hoặc đặt chỗ Adventure Asia) vẫn xoá được: chuyến được giữ lại
nhưng không còn khách đó, cùng chứng từ kế toán (và tên người được xuất trên từng hoá đơn). Bản ghi riêng của khách bị
xoá. Nếu khách đi một mình, mọi thứ khác đã ghi trên chuyến cũng bị xoá. Nếu chuyến còn khách khác, chỉ tệp PDF báo
giá, xác nhận và voucher, danh sách gửi nhà cung cấp, bản nháp AI và chi tiết voucher bị xoá; tên chuyến, ghi chú, việc
cần làm, tin nhắn, các tài liệu khác của chuyến (như vé, thư mời visa hay bản miễn trừ), nội dung báo giá và ghi chú
từng ngày, cùng biểu mẫu, lịch hẹn, lượt gửi đã lên lịch và quy trình của chuyến được giữ cho họ, và biên nhận xoá liệt
kê chúng để bạn rà soát. Chuyến đã xong, đã mất hoặc đã huỷ mà không có gì phải giữ thì phải xoá chuyến trước; chuyến đang mở thì
hoàn tất hoặc huỷ trước. Tệp PDF hoá đơn và xác nhận nhà cung cấp đứng sau hoá đơn nhà cung cấp cũng không xoá được. Khi rời AA Partner, hãy tải bản xuất dữ liệu đại lý trước
(tải bản mới nếu bạn phát hành hoá đơn hoặc ghi nhận thanh toán sau khi bản xuất được chuẩn bị): bản xuất chứa các chứng
từ này và bạn lưu giữ nó trong thời hạn đó. Nếu bạn không tự rời đi, AA xoá đại lý sau thời hạn rời đi ghi trên trang hết
gói, dù bạn đã lấy bản xuất hay chưa.

**Settings › Data and privacy** mở đầu bằng bốn thẻ, mỗi thẻ dẫn tới trang của nó: **Open data requests** (nhật ký khách
yêu cầu gì, kèm việc xoá dữ liệu khách hàng), **Items in the trash** (và các khách được lưu trữ do không hoạt động),
**Last export** và **Retention rules** (kèm lưu giữ pháp lý và các lần dọn dẹp gần nhất). Yêu cầu và bản xuất chỉ dành cho
owner. Dưới các thẻ là hai thời hạn owner đặt, quyền hỗ trợ của AA và việc rời AA Partner. Một yêu cầu do Adventure Asia
nêu ra hiện ở đây với **Confirm** hoặc **Decline**.

Một mục đã xoá nằm trong thùng rác **30 ngày** theo mặc định; owner chọn được từ 7 tới 30 ngày trên Data and privacy.
Trong thời gian đó owner, hoặc thành viên đã xoá mục đó, khôi phục được; sau đó mục bị xoá hẳn. Con số mới áp cho các
mục bị xoá sau khi đổi. Xoá dữ liệu của một khách hàng và rời AA Partner không đi qua thùng rác: chúng xoá ngay.

### Nhân sự Adventure Asia

- **Agencies (CRM)** trong CIS admin: danh sách kèm mức sử dụng (chỗ, thành viên hoạt động, dung lượng, chi phí AI, job
  lỗi); **Lock** / **Unlock**; chạy lại một job lỗi; mở khôi phục owner khi một đại lý mất owner duy nhất (hoàn tất sau
  14 ngày, và mọi thành viên đều thấy và huỷ được).
- **Console nhân sự › Ops releases**: thông tin khách du lịch mà đại lý chia sẻ cho các tour Adventure Asia đã xác
  nhận, mức tối thiểu đội mặt đất cần, bị xoá 90 ngày sau ngày về.
- **Console nhân sự › Support access**: các đại lý đang cho phép hỗ trợ; bắt đầu một phiên kèm ticket (mỗi lúc một
  nhân sự; phiên kết thúc khi owner thu hồi quyền hoặc sau 8 giờ). Nhân sự điều hành mặt đất có thể mở truy cập khẩn
  cấp kèm lý do, ticket và 15 tới 60 phút; ở đó không bao giờ hiện tên.
- **Kết thúc gói CRM** (CIS admin › **Platform › Settings**): `crm.plan.lapse_grace_days` là số ngày một đại lý còn giữ
  CRM sau khi gói CRM kết thúc (mặc định 7, từ 0 tới 90; 0 đóng CRM ngay). Đây là cài đặt có tác động cao, nên mỗi thay
  đổi cần một admin thứ hai duyệt; nó cũng đặt được cho riêng một đại lý, ví dụ trong lúc đang thoả thuận gia hạn.
  `crm.plan.renew_message` là câu hướng dẫn gia hạn trên dải thông báo và trang đã đóng, bằng tiếng Anh và tiếng Việt.
  Đại lý pilot, và đại lý chưa từng có gói CRM đang hoạt động, không bao giờ mất CRM.
- **Thời hạn thùng rác CRM** (CIS admin › **Platform › Settings**): `crm.agency_defaults.trash_days` là thời hạn thùng
  rác một đại lý mới bắt đầu với (mặc định 30 ngày); `crm.agency_defaults.trash_days_min` và
  `crm.agency_defaults.trash_days_max` (7 và 30) giới hạn khoảng owner được chọn. Mỗi thay đổi cần một admin thứ hai duyệt.
- **Ngưỡng và mục tiêu của CRM** (CIS admin › **Platform › Settings**, tab CRM; mỗi khoá có hướng dẫn riêng ở đó). Phần
  lớn đặt được cho riêng một đại lý; các trang hiện con số đang áp dụng, nên đổi một giá trị không cần phát hành lại.
  - **Pipeline**: `crm.pipeline.quiet_days` (mặc định 3: chuyến đang mở không có hoạt động lâu hơn là "im lặng"),
    `crm.pipeline.stalled_days` (14: Báo cáo coi chuyến nằm ở một bước lâu hơn là bị kẹt),
    `crm.pipeline.first_reply_hours` (2: hạn của việc "Reply to the new inquiry"),
    `crm.pipeline.digest_hour` (7: giờ của đại lý gửi thư việc buổi sáng).
  - **Báo cáo**: `crm.reports.success_targets` (mục tiêu của "How the CRM is working for you"),
    `crm.reports.ready_again_months` (9: khi nào một khách thành "Ready to travel again").
  - **An toàn cho khách**: `crm.duty.reveal_reason_threshold` (5: mở nhiều khách hơn cùng lúc cần lý do) và
    `crm.duty.reveal_hourly_limit` (60 mỗi thành viên mỗi giờ, cho mọi đại lý; cả hai cần admin thứ hai duyệt khi bật
    duyệt hai người), `crm.duty.window_choices_days` / `crm.duty.window_default_days` (Travelling now: 1, 7 và 14
    ngày, mở sẵn 7). Các lựa chọn khung ngày là nút chọn trên trang; một liên kết với khung khác trong 1 đến 31 ngày
    vẫn mở được. Số "lượt mở còn lại trong giờ này" do mỗi tác vụ API tự đếm, nên chỉ chính xác khi chạy một tác vụ.
  - **Giới hạn**: `crm.limits.price_rules_max` (50), `crm.limits.inclusion_lines_max` (60 mỗi phiên bản đề xuất),
    `crm.limits.inclusion_library_max` (200), `crm.limits.visa_documents_max` (40). Giảm giới hạn không bao giờ xoá gì;
    chỉ chặn thêm mới.
  - **Console nhân sự** (mọi đại lý): các khoảng thời gian của bảng ops (14, 30, 60, 120 ngày, mở sẵn 60), số ngày còn
    giữ chuyến đã bắt đầu và lượt rút lại (14), khi nào bộ đếm "Deleted in" chuyển màu hổ phách (7 ngày), và số phút
    break-glass mà form điền sẵn (60, trong khoảng cố định 15 tới 60).
  - Cố định theo thiết kế, không phải cài đặt: ngưỡng thông tin kế hoạch để sang Đề xuất (80 %), các mức cảnh báo
    ngân sách AI (75, 90, 100 %), việc xoá thông tin khách đã chia sẻ 90 ngày sau ngày về, mốc kiểm tra 21 ngày trước
    ngày đi và khoảng 15 tới 60 phút của break-glass.

## 8. Khi có gì đó sai

| Bạn thấy | Sau đó |
|---|---|
| Một trang báo dịch vụ CRM không trả lời | Mở trang health của CRM; thử lại sau một phút |
| "This agency is locked by AA" | Owner liên hệ Adventure Asia; một admin mở khoá ở **Agencies (CRM)** |
| Mất điện thoại hoặc ứng dụng xác thực | Owner đặt lại: **Settings › Team & roles** › thành viên › **Reset authenticator** (mọi phiên của thành viên kết thúc; họ đăng nhập bằng mật khẩu và cài ứng dụng mới). Owner duy nhất, hoặc thành viên đã bị đại lý xoá khỏi nhóm, nhờ bộ phận hỗ trợ Adventure Asia (runbook khôi phục thành viên trong AA-Partner) |
| Lời mời không tới | Xem thư mục spam; owner gửi một lời mời mới |
| Console nhân sự báo tài khoản của bạn không có quyền | Nhờ tech lead thêm bạn vào nhóm hỗ trợ hoặc điều hành mặt đất |
| Job lỗi ở **Agencies (CRM)** hoặc ở CIS admin › **Apps** (CRM jobs) | Chạy lại từ ngăn chi tiết của đại lý; nếu lại lỗi, báo kỹ sư trực |
| Một dòng AA vẫn hiện "Waiting for supplier" sau hạn | Bộ phận đặt chỗ của Adventure Asia theo dõi với nhà cung cấp; đại lý hỏi người phụ trách của họ ở Adventure Asia |
| "Supplier declined: ask AA for another option" | Đại lý hỏi Adventure Asia một phương án khác và báo giá phương án đó |
| Khách không chấp nhận được: "AA is still confirming availability" | Bình thường cho tới khi nhà cung cấp của AA xác nhận; đại lý báo khách khi mục hiện "Confirmed when you pay" |
| "Possible double dinner" trong trình dựng báo giá | Không cần đổi gì: giá giữ nguyên như đã báo và AA kiểm tra lại với nhà cung cấp |
| AA prices: "AA cannot be reached right now" | Thử lại sau một phút; nếu vẫn vậy, báo kỹ sư trực |
| Dải thông báo ân hạn, hoặc "Your CRM plan has ended" | Owner xin lại CRM ở **Renew the CRM**, hoặc liên hệ Adventure Asia; một admin có thể cho đại lý đó thêm ngày ân hạn ở **Platform › Settings** |

Đại lý liên hệ người phụ trách của họ ở Adventure Asia. Bên trong Adventure Asia, kỹ sư trực (trong giai đoạn dev là
tech lead) theo [ứng phó sự cố](../ops/incident-response.md); runbook khoá mã hoá của CRM là
[CRM keys](../ops/runbooks/crm-keys.md).

## 9. Lưu ý giai đoạn Dev

- Trên Dev, bạn tạo được bao nhiêu đại lý cũng được (để trình diễn, để đào tạo): **Create agency** tự đánh dấu mọi đại lý tạo trên Dev là **synthetic** (dữ liệu thử), và đại lý đó dùng được đầy đủ chức năng CRM. Nhãn này để tách dữ liệu thử khỏi dữ liệu thật: bản production sẽ từ chối đại lý mang nhãn thử, và Dev không bao giờ được chứa dữ liệu khách thật (tên, số điện thoại, hộ chiếu của khách hàng thật). Để trình diễn, mời e-mail của chính bạn làm owner, hoặc dùng đại lý thử có sẵn đã có chuyến, đề xuất, hoá đơn và tin nhắn WhatsApp mẫu.
- Nháp trả lời bằng AI đến từ một model AI thật, trong ngân sách AI hằng tháng của đại lý (có mức trần theo gói).
- SMS và WhatsApp dùng một nhà cung cấp sandbox không gửi gì. Thanh toán trực tuyến chạy trên tài khoản VNPay của chính
  đại lý (**Settings › How clients pay › Online payment (VNPay)**); trên Dev nó có thể chạy ở chế độ thử, không chuyển tiền
  thật. Thanh toán thẻ qua Stripe đang tạm dừng. Các khoản thanh toán khác được ghi bằng tay.
- `portal.lumiguides.it.com` và host cho khách du lịch `go-dev.lumiguides.it.com` là địa chỉ Dev; tên host production
  có khi go-live.

## Nguồn (cho người bảo trì)

Đọc từ AA-Partner `main` ngày 01/11/2026, và đọc lại ngày 03/12/2026 (bản phát hành 0.18.0): `web/lib/nav.ts` (menu
và vai trò thấy gì), `web/app/_kit/local/CrmShell.tsx` (nhóm Apps), `web/lib/i18n.ts`, `web/lib/i18nStaff.ts`,
`web/lib/i18nAgencyItems.ts`, `web/lib/i18nSearch.ts` và `web/lib/i18nConfirm.ts` (nhãn),
`web/app/(crm)/settings/page.tsx`, `web/components/ledger/LinesPanel.tsx` (khung Bookings của chuyến đi),
`web/lib/aaTariff.ts`, `web/lib/calendarSync.ts`, `api/app/plan_lapse.py`,
`api/app/platform_settings/compiled_defaults.json` (các cài đặt kết thúc gói), `CONTEXT.md` (các mục "Web", "Tenant
portal", "F4 roles and team", "L1 console", "AA support access L2 + break-glass L3", "AA staff console", "Domain
terms", "AA prices", "Booking conditions with AA") và ghi chú triển khai của các thay đổi từ 30/11 tới 03/12; AA-Booking
`backend/app/b2b/tariff.py` (các cột CSV của giá AA); AA-CIS-App `frontend/app/admin/tenants/agencies/messages.ts`.
Từ AA-1353 (S313), các mục đó, trừ "Domain terms", nằm ở các trang `docs/context/` của AA-Partner: `web.md` ("Web"),
`tenant-portal-history.md` ("Tenant portal"), `foundations-roles-audit.md` ("F4 roles and team", "L1 console"),
`support-access-and-hosts.md` ("AA support access L2 + break-glass L3", "AA staff console") và `b2b-client-aa-lines.md`
("AA prices", "Booking conditions with AA").
Quyết định: ADR gốc 0010, 0006b, 0008a. Giữ trang này
khớp với [crm-runbook.md](crm-runbook.md).
