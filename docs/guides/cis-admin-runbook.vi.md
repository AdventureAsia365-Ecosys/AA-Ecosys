---
id: GUIDE-12-cis-admin
title: Runbook CIS admin
description: Cách nhân sự Adventure Asia vào console CIS admin và giữ an toàn cho việc đăng nhập, mỗi vai trò nhân sự làm được gì, các luồng nội dung hằng ngày từ upload tới Master Content, quản lý nhân sự, tenant và đại lý, giá lúc ra mắt, và xem ở đâu khi có gì đó sai.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-cis-frontend, aa-cis-api]
last_reviewed: 2026-12-08
review_every_days: 90
related: [GUIDE-12, GUIDE-12-ai-reports, GUIDE-04, GUIDE-01, OPS-04, AA-1020]
lang: vi
translation_of: docs/guides/cis-admin-runbook.md
---

# Runbook CIS admin

Thuộc bộ [truy cập và vận hành các ứng dụng](app-access-and-operations.vi.md). Đây là bản tiếng Việt của
[cis-admin-runbook.md](cis-admin-runbook.md).

## Có gì mới (08/12/2026)

- **Today thay cho My work.** Sau khi đăng nhập, bạn vào **Today** (Home › Today): những việc đang chờ bạn, việc gấp
  nhất lên đầu, theo các nhóm **Late**, **Due today**, **Decide**, **Do** và **Keep an eye on**. Đường dẫn cũ tới My work
  mở Today. Xem mục 7, "Bắt đầu ngày làm việc ở Today".
- **Chuông nói dễ hiểu.** Mỗi thông báo là một câu và mở đúng trang xử lý nó. **View all** ở cuối danh sách chuông mở
  trang **Notifications** với mọi thông báo. Xem mục 8.
- **Đăng nhập giữ trang của bạn.** Một đường dẫn bạn mở khi chưa đăng nhập (ví dụ một dòng Review Queue ai đó gửi cho
  bạn) sẽ mở lại sau khi bạn đăng nhập, thay vì trang bắt đầu.

## Có gì mới (03/12/2026)

- **Trang Security (Bảo mật).** Mọi nhân sự giờ tự cài được ứng dụng xác thực bằng cách quét mã QR, đổi mật khẩu, thay
  ứng dụng xác thực khi đổi điện thoại, hoặc gỡ nó. Mở **Platform › Security** trên menu, hoặc **Security** trong menu
  tài khoản. Mỗi lần vào đều bắt đầu bằng **Confirm it's me**, và một nút hình con mắt hiện hoặc ẩn những gì bạn gõ
  trong ô mật khẩu. Xem mục 4.
- **Reset sign-in (Đặt lại đăng nhập).** Nếu ai đó mất điện thoại có ứng dụng xác thực, một chủ nền tảng khác bấm
  **Reset sign-in** ở **Platform › Staff & access**. Bạn không tự đặt lại đăng nhập của chính mình được. Xem mục 7,
  "Giúp người bị mất ứng dụng xác thực".
- **Giá lúc ra mắt.** Đại lý dùng sản phẩm miễn phí khi cài đặt **Plan fees: charged or reference only** là
  `reference_only` (mặc định). Bảng giá gói vẫn giữ làm giá tham khảo, tổng tiền hiện 0 và Tenant 360 hiện
  "Free at launch". Xem mục 7, "Phí gói lúc ra mắt".
- **Đại lý duyệt nội dung tour do AI viết.** Bật mặc định: trang TripPlanner của một đại lý chỉ hiện nội dung tour do AI
  viết sau khi một người của đại lý duyệt. Nội dung mà các bước kiểm của AA đang giữ không bao giờ tới tay đại lý. Xem
  mục 7.
- **Tour bị giữ trong Review Queue.** Tour bị giữ theo chính sách cưỡi voi có huy hiệu riêng, không được bán cho tới khi
  một người duyệt chấp thuận, và có bộ lọc riêng. Xem mục 7, "Duyệt và publish".
- **Tour tạo tay.** Thay đổi dữ kiện của một tour đã xuất bản giờ là một bản nháp do người khác xuất bản. Trình soạn còn
  có ảnh từ thư viện ảnh, ô chọn địa điểm từ danh mục, khung "Who this change reaches" và link xem trước trên
  TripPlanner. Xem mục 7, "Tạo một tour bằng tay".
- **Menu.** Menu giờ có tám nhóm (Home, Tenants, AA Catalogue, Tenant content QA, AI & spend, Writing Lab, Trade,
  Platform), và nhiều trang đã chuyển chỗ hoặc đổi tên. Xem mục 6.
- **Phiên chỉ đọc** không còn hiện những nút mà phiên đó không dùng được.
- **Cỡ chữ.** Trang admin giờ dùng một thang chung cho cỡ chữ và khoảng cách. Các trang trông gọn hơn một chút; không có
  gì hoạt động khác đi.

## 1. Ai dùng

Console CIS admin là website nhân sự của hệ thống nội dung. Nhân sự Adventure Asia dùng nó để đưa file tour vào, viết
lại và duyệt tour, giữ danh mục tour (Master Content), và chăm sóc tenant, đại lý đối tác, job và chi phí. Chủ doanh
nghiệp dùng nó để xem toàn bộ nền tảng. Đại lý đối tác không bao giờ dùng trang này.

## 2. Địa chỉ

| Trang | Địa chỉ Dev |
|---|---|
| Console admin | `https://aa-cis.lumiguides.it.com` (mở trang đăng nhập) |
| Trang đăng nhập nhân sự | `https://staff-auth.lumiguides.it.com` (bạn tới đây từ console; không lưu bookmark trang này) |
| Health của API, cho kỹ sư | `https://api-cis.lumiguides.it.com/health` |

## 3. Lấy tài khoản

1. Xin quyền từ một chủ nền tảng (hiện là tech lead), kèm địa chỉ `@adventure.asia` và công việc bạn làm.
2. Chủ nền tảng mở **Platform › Staff & access**, chọn **Add staff**, nhập tên và e-mail công việc của bạn, rồi chọn
   một mẫu vai trò (preset) hợp với công việc của bạn (ví dụ **Administrator**, **Business owner** hoặc
   **Content + Product & operations**). Một preset đặt vai trò CIS, Booking và CRM của bạn trong một lần. Muốn chọn
   từng **CIS role**, **Booking role** và **CRM role** riêng thì chủ nền tảng bấm **Show all roles**.
3. Bạn nhận được e-mail mời. Nếu sau vài phút chưa thấy, chủ nền tảng mở dòng của bạn, rồi **Manage access**, và bấm
   **Resend invite** (tối đa mười phút một lần và năm lần một ngày).

Chỉ một chủ nền tảng đã đăng nhập bằng e-mail công ty mới thêm được tài khoản, đổi vai trò hoặc vô hiệu hoá tài khoản.
Khi nghỉ việc: chủ nền tảng vô hiệu hoá dòng đó (không bao giờ xoá, để giữ lịch sử).

## 4. Đăng nhập và đăng xuất

1. Mở `https://aa-cis.lumiguides.it.com`.
2. Chọn **Sign in with company email**.
3. Trên trang đăng nhập Adventure Asia, nhập địa chỉ e-mail công việc.
4. Nếu chưa có ứng dụng xác thực, nhập mã dùng một lần trong e-mail. Nếu đã có, chọn cách đăng nhập bằng mật khẩu, nhập
   mật khẩu, rồi nhập mã 6 số từ ứng dụng; mã gửi qua e-mail không còn được đề nghị cho bạn nữa.
5. Bạn vào **Today** (Home › Today), hoặc vào trang bạn đã mở trước khi đăng nhập: vai trò chỉ đọc (viewer) vào
   Review Queue, các vai trò tenant desk và AI vào trang đầu tiên của mình. Hãy bắt đầu ở Today: trang liệt kê việc
   đang chờ bạn, việc gấp nhất lên đầu (mục 7, "Bắt đầu ngày làm việc ở Today").
6. Để đăng xuất, mở menu tài khoản (chữ cái đầu tên bạn, góc trên bên phải) và chọn **Sign out**.

Phiên tự gia hạn khi bạn đang làm việc và kết thúc sau khoảng 12 giờ.

Quản trị viên cần một ứng dụng xác thực khi công ty bật quy tắc đó. Nếu trang đăng nhập báo quản trị viên phải đăng nhập
bằng mật khẩu và mã từ ứng dụng xác thực, hãy chọn **No authenticator yet? Set one up** và làm theo các bước dưới đây.

### Bảo mật đăng nhập của bạn (trang Security)

Mọi vai trò nhân sự đều mở được trang Security: **Platform › Security** trên menu, hoặc **Security** trong menu tài
khoản.

1. Bấm **Confirm it's me** và đăng nhập thêm một lần trên trang Adventure Asia quen thuộc. Bạn quay lại trang Security
   trong vài phút; trang hiện phiên bảo mật còn bao lâu. Làm xong thì bấm **Done**.
2. Trang hiện lần đăng nhập này đã dùng gì (mã e-mail, mật khẩu, mã từ ứng dụng xác thực) và **Authenticator app** của
   bạn đang **On** (đã bật) hay **Not set up** (chưa cài).

Để cài ứng dụng xác thực:

1. Bấm **Set up authenticator**.
2. Trong ứng dụng xác thực (Google Authenticator, Microsoft Authenticator, 1Password hoặc tương tự), bấm **+** và quét
   mã QR. Ứng dụng thêm một mục tên "AA Staff". Nếu không quét được, bấm **Copy key** và nhập khoá cài đặt vào ứng dụng.
3. Nhập mã 6 số từ ứng dụng và bấm **Verify code**. Mã đổi sau mỗi 30 giây.
4. Chọn một mật khẩu dài và nhập hai lần. Chỉ điền **Current password (only if you have one)** nếu bạn đã có mật khẩu
   từ trước; nếu không thì để trống. Bấm **Turn on authenticator**.
5. Bấm **Sign out and sign in again**, rồi đăng nhập bằng mật khẩu và mã.

Các việc khác trên trang:

- **Replace (new phone)**: quét và kiểm mã trên điện thoại mới. Mục trên điện thoại cũ không còn dùng được.
- **Change password** (chỉ khi ứng dụng xác thực đang bật): nhập mật khẩu hiện tại và mật khẩu mới, rồi bấm
  **Save password**. Mật khẩu mới dùng từ lần đăng nhập sau.
- **Remove**: hỏi bạn xác nhận và hỏi mật khẩu hiện tại. Bạn quay lại đăng nhập bằng mã e-mail và mật khẩu không còn
  dùng được. Muốn cài lại ứng dụng xác thực sau này thì cần tech lead giúp, vì không ai biết mật khẩu đó.
- Mỗi ô mật khẩu có một nút hình con mắt (**Show password** / **Hide password**).

Mỗi thay đổi được ghi vào **Audit log**. Các tài khoản kiểm thử tự động mở được trang này nhưng không đổi được gì ở đó.

## 5. Vai trò

Mỗi người có một vai trò CIS. Các vai trò chính:

| Vai trò | Làm được gì |
|---|---|
| **Administrator** (Quản trị viên, `admin`) | Mọi trang, gồm nhóm Platform (nhân sự, vai trò, audit, job, cảnh báo, cài đặt, tài liệu) và mọi tenant. Chủ doanh nghiệp có vai trò này |
| **Content Lead** (Trưởng nhóm nội dung) | Việc nội dung, cộng thêm duyệt xuất bản, ảnh, atom, SEO, sửa Facts, QA nội dung tenant và Writing Lab |
| **Content Team** (Nhóm nội dung) | Việc nội dung: **Import tours**, **Content workspace**, **Rewrite (S1)**, **Review Queue**, **Master Content** và các trang danh mục mà vai trò này được đọc |
| **Tenant Content QA** (Kiểm duyệt nội dung tenant) | Các trang QA nội dung tenant, sửa Facts và Writing Lab; đọc các trang nội dung |
| **Customer Success** (Chăm sóc khách hàng) | Các đại lý được giao cho họ (danh sách Tenants và Tenant 360 kèm các tab tiền, thành viên, xem như tenant), **Assignments**, **CRM agencies** (chỉ đọc) và **Reference prices** (sửa được) |
| **Support** (Hỗ trợ) | Các đại lý được giao cho họ và nhóm đại lý chưa có người phụ trách: gửi lại lời mời, xem như tenant; không bao giờ thấy giá hay tiền |
| **Finance** (Tài chính) | Tab thanh toán và gói đăng ký của mọi tenant, **Plans & add-ons**, AI & spend |
| **AI Operations** (Vận hành AI) | AI & spend và Writing Lab; đọc các trang nội dung |
| **Viewer (read-only)** (Người xem, chỉ đọc) | Chỉ đọc, dùng cho các bài kiểm tra tự động; không giao cho người thật |
| **Cờ owner** | Một administrator có cờ owner thì quản lý thêm tài khoản nhân sự. Hiện có: tech lead và một tài khoản khẩn cấp bị khoá |

**Platform › Roles & permissions** (dành cho administrator) liệt kê chính xác mỗi vai trò làm được gì. Chủ nền tảng còn
tạo được một vai trò CIS tuỳ chỉnh bằng cách sao một vai trò có sẵn rồi đánh dấu các quyền của nó (phần
**CIS custom roles** trên trang Staff & access).

Một số nút cần nhiều quyền hơn bản thân trang: ví dụ sửa **Facts**, publish **AA content** và mọi thiết lập tenant. Máy
chủ kiểm lại vai trò ở mỗi thay đổi, và một phiên chỉ đọc không thấy nút nào mà nó không dùng được.

Cùng tài khoản đó còn có một **Booking role** (Booking admin, Sales, Product & operations, Finance, hoặc không có) và
bao nhiêu **CRM role** tuỳ ý cho việc nhân sự CRM (mặc định không có):

| CRM role | Cho phép gì |
|---|---|
| **Agency admin** | Các nút ghi của **CRM agencies**: **Create agency**, **Invite first owner**, **Lock**, **Unlock** |
| **Operations** | Console nhân sự CRM cho vận hành mặt đất của AA (thông tin khách được chia sẻ cho chuyến có dịch vụ AA đã xác nhận) |
| **Support** | Console nhân sự CRM cho phiên hỗ trợ; mỗi phiên còn cần chủ đại lý cấp quyền trong CRM |

Sau khi đổi vai trò, hãy bảo người đó đăng xuất rồi đăng nhập lại; trước đó phiên có thể giữ quyền cũ tối đa 15
phút.

## 6. Menu

Menu bên trái có tám nhóm. Mỗi nhóm tự thu gọn được, và bạn chỉ thấy những trang mà vai trò của bạn được mở.

| Nhóm | Các trang |
|---|---|
| **Home** | **Today**, **Overview**, **Reports**, **Data coverage** |
| **Tenants** | **Directory**, **Assignments**, **CRM agencies**, **Data erasure**, **Plans & add-ons** |
| **AA Catalogue** | **Import tours**, **Content workspace**, **Rewrite (S1)**, **Review Queue**, **Master Content**, **Tours missing data**, **Atoms & routes**, **Places**, **Place cards**, **Photos**, **Facts**, **Reference prices**, **Supply copy**, **AA content**, **SEO Intelligence**, **Catalogue settings** |
| **Tenant content QA** | **Content quality**, **Review log**, **Slate**, **Compliance** |
| **AI & spend** | **AI gateway**, **Spend**, **Usage explorer** |
| **Writing Lab** | **Stages**, **Writing memory**, **Eval runs**, **Jev Decisions** |
| **Trade** | Các trang của Booking admin: **Booking admin**, **Agency billing**, **Agency tiers**, **B2B desk** (mở trong cùng tab) |
| **Platform** | **Staff & access**, **Roles & permissions**, **Security**, **Audit log**, **Jobs**, **Alerts**, **Settings**, **Infra limits**, **Delivery**, **Compliance readiness**, **API Docs**, **Data model**, **Docs**, **Product map**, **UI kit** |

Địa chỉ cũ của các trang đã chuyển vẫn mở trang mới. Giao diện mở bằng tiếng Anh; đổi ngôn ngữ ở thanh trên cùng.

**Supply copy** và **Compliance** duyệt từng mục trong khung bên cạnh. Bấm **J** để sang mục kế, **K** để về mục trước;
sau khi quyết định, mục đang chờ kế tiếp tự mở ra.

**Docs** (Platform) là trang đọc bộ tài liệu này: tìm hoặc lọc danh mục ở bên trái, đọc trang ở bên phải, và chuyển
giữa tiếng Anh và tiếng Việt khi trang có bản dịch.

![Trang Docs của CIS admin: danh mục tài liệu với ô tìm kiếm và bộ lọc ở bên trái, khung đọc ở bên phải](images/cis-admin-docs-reader.png)

Ảnh chụp: trang **Docs** trên Dev, chụp ngày 28/10/2026, trước khi menu thay đổi.

## 7. Việc hằng ngày

### Bắt đầu ngày làm việc ở Today

**Today** (Home › Today, trang bạn vào sau khi đăng nhập) liệt kê việc đang chờ bạn, việc gấp nhất lên đầu:

| Nhóm | Gồm những gì |
|---|---|
| **Late** | Mục đã chờ lâu hơn thời gian hàng đợi của nó cho phép |
| **Due today** | Mục chạm hạn trước 23:59 (giờ Việt Nam) hôm nay |
| **Decide** | Việc duyệt bạn được làm: tour trong Review Queue chờ duyệt, setting, ngoại lệ tuân thủ, xoá dữ liệu |
| **Do** | Việc vai trò của bạn làm: bản nháp nội dung supply, khách sạn và dịch vụ chưa có mô tả, bản nháp nội dung AA, nội dung đại lý bị giữ, mục nền tảng |
| **Keep an eye on** | Việc tồn và cảnh báo chưa đọc; có hiện nhưng không bao giờ cộng vào tổng |

- Hàng đợi có từ năm mục trở xuống hiện từng mục theo tên, kèm thời gian đã chờ và hạn. Hàng đợi lớn hơn là một dòng
  với số lượng; **Open** mở danh sách với đúng bộ lọc đó, nên số ở đó khớp với số ở đây.
- Thời gian mỗi hàng đợi được chờ trước khi chuyển trễ là một setting: **Platform › Settings**, nhóm **today** (ví dụ
  48 giờ cho Review Queue, 168 giờ cho khách sạn và dịch vụ chưa có mô tả).
- Chip **CIS** cho biết trang được đọc lúc nào. **Refresh** đọc lại; trang không tự làm mới.
- Các dòng nền tảng lấy từ chính trang trạng thái **Overview**: Today hiện đúng con số "things need you" của trang đó,
  kèm chip riêng **Platform status**. Khi trang trạng thái chậm hoặc không đọc được, các dòng CIS vẫn hiện.
- Quản trị viên thấy chip **Deploys**: **Deploys: hold** khi có job CIS đang chờ hoặc đang chạy, hoặc một wave chạy lại
  đang mở (khi đó không merge hay deploy backend), **Deploys: clear (CIS)** khi không có, **Deploys: not checked** khi
  không đọc được deploy gate. Chip chỉ đọc CIS: bảng job của Booking và Partner không được kiểm ở đây, nên bước kiểm
  deploy riêng của chúng vẫn áp dụng.
- Số thông báo chưa đọc của chuông là dòng **Unread alerts** trong **Keep an eye on**; chuông có **Open Today** cạnh
  **View all**.
- Chủ doanh nghiệp không thấy các dòng kỹ thuật (mục nền tảng) hay chip Deploys; Today của CIS chỉ hiện việc CIS của
  chị. Trang Today riêng trong Booking cho chị đã có kế hoạch nhưng chưa làm.

### Đưa tour mới vào

1. Mở **Import tours**.
2. Làm theo các bước trên trang: **Choose files** (các file Excel tour), **Upload**, **Check**, **Save**, rồi
   **Duplicates** cho các tour trông giống tour đã có trong danh mục. Trang ghi rõ dung lượng file lớn nhất và số tour
   nhiều nhất mỗi file; quản trị viên đổi hai số này ở **Platform › Settings**.
3. Tour mới hiện ở **Rewrite (S1)**, mục **Tours ready for rewrite**. **Trash** bỏ một tour nguồn sai; **Show the
   trash** cho phép khôi phục.
4. Lịch sử nhập trên cùng trang liệt kê mọi lần nhập kèm các tab và người nhập. **Report** tải về mỗi dòng một hàng
   (CSV). **Undo** đếm trước, rồi gỡ các tour mới chưa ai làm gì; trang liệt kê các tour được giữ lại kèm lý do. Tour mà
   lần nhập đã thay thì không được đưa lại: mở bản cũ của nó từ danh sách đó. Quản trị viên đổi số ngày còn hoàn tác được
   ở **Platform › Settings**.

### Tạo một tour bằng tay

Dùng khi nhà cung cấp gửi một tour qua e-mail hoặc PDF thay vì file Excel.

1. Mở **Content workspace** (Khu làm nội dung) và bấm **New tour** (Tạo tour).
2. Điền **Thông tin cơ bản**: tên tour, nước và **nhà cung cấp AA** (chọn từ danh sách của Booking; tìm theo tên hoặc
   mã). Khi chọn nhà cung cấp, ô nước còn trống được điền từ hồ sơ Booking của nhà cung cấp đó, hồ sơ này hiện ở dưới
   dạng chỉ đọc. Nhà cung cấp chưa có trong danh sách do bộ phận hợp đồng thêm trong Booking. Không nhập dữ liệu cá nhân
   (tên, số điện thoại hay e-mail của người).
3. Bấm **Tạo tour**. Từ đây form tự lưu khi bạn gõ ("Đã lưu 10:42" dưới tiêu đề).
4. Thêm một **thẻ ngày** cho mỗi ngày: tiêu đề, ít nhất một địa điểm, bữa ăn đã gồm, nơi ngủ và việc trong ngày. Chọn
   từng địa điểm từ ô tìm trong danh mục; địa điểm bạn tự gõ được đánh dấu "gõ tay, không có trong danh mục" và chưa có trên
   bản đồ cho tới khi pipeline định vị được nó. Rồi thêm các mục **Bao gồm** và **Không bao gồm** (các nút thêm nhanh
   giúp nhập nhanh). Các loại tour và các nút thêm nhanh là danh sách quản trị viên sửa ở **Platform › Settings** (khu
   content).
5. Ở phần **Images**, bấm **Choose from the photo library** để chọn ảnh bìa, và **Add photos** ở mỗi ngày. Số ảnh tối
   đa mỗi ngày là một cài đặt ở **Platform › Settings**.
6. Xem khung **Trước khi xuất bản** bên phải: mọi mục phải xanh. Các mức tối thiểu (số ngày, số mục bao gồm và không
   bao gồm) là cài đặt quản trị viên đổi ở **Platform › Settings**. Khung **Who this change reaches** ngay dưới đếm số
   đại lý, trang TripPlanner và lịch trình Booking mà một lần xuất bản chạm tới. Khung này chỉ để tham khảo và không bao
   giờ chặn việc xuất bản.
7. Mở **Câu chữ cho khách**: câu chữ bắt đầu từ dữ kiện của bạn. Viết lại, ghi lý do, **Save draft**, rồi **Run
   checks** và khi đạt thì **Publish**. Khi bật duyệt hai người, một trưởng nhóm nội dung không viết câu chữ **hay dữ
   kiện** của tour xuất bản. Danh sách bắt buộc được kiểm ở mọi lần xuất bản, kể cả khi một lượt Rewrite (S1) hay một
   lần duyệt ở Review Queue sắp xuất bản tour: tour tạo tay chưa đủ thì vẫn chưa xuất bản.
8. **Xem trước** hiện tour như khách đọc, ở bề rộng máy tính hoặc điện thoại. **Lịch sử** liệt kê mọi thay đổi dữ
   kiện.
9. Để xem tour trên TripPlanner trước khi xuất bản, bấm **Make a preview link**, rồi **Open the preview on
   TripPlanner** hoặc **Copy link**. Link dùng được trong một thời gian giới hạn (một cài đặt) và chỉ tới khi dữ kiện
   hoặc câu chữ thay đổi. Ai có link cũng mở được, nên chỉ gửi cho người duyệt.

Khi tour đã xuất bản, một thay đổi dữ kiện được lưu thành bản nháp: ghi lý do rồi bấm **Save as draft for review**.
Khách vẫn thấy dữ kiện đã xuất bản. Khung **Draft pending review** hiện từng thay đổi bên cạnh giá trị đang xuất bản. Khi
bật duyệt hai người, một trưởng nhóm nội dung hoặc quản trị viên không viết bản nháp bấm **Publish the draft**.
**Discard the draft** bỏ bản nháp và giữ nguyên dữ kiện đã xuất bản.

### Gắn tour cũ với nhà cung cấp AA

1. Mở **Content workspace › Supplier links** (Gắn nhà cung cấp). Trang liệt kê các tour đang bán có nhà cung cấp chỉ là
   chữ trong file Excel, kèm nhà cung cấp AA khi chữ đó khớp đúng một nhà cung cấp.
2. Bấm **Gắn với …** ở một dòng để nhận gợi ý, hoặc chọn nhiều dòng rồi bấm **Gắn … tour đã chọn** để tự chọn nhà cung
   cấp.
3. Trưởng nhóm nội dung và quản trị viên bấm được **Gắn theo gợi ý…**: chạy **Chạy thử** trước, rồi **Gắn**. Mỗi lần
   gắn tối đa số tour đặt ở **Platform › Settings** (mặc định 100); chạy lại cho phần còn lại.

### Viết lại tour

1. Mở **Rewrite (S1)**, lọc theo nước hoặc file, và chọn tour.
2. Kiểm **Brand Identity** và **SEO Mode** (Standard, Aggressive hoặc Minimal). Model được đặt ở
   **AI gateway › Routing**, không phải ở đây.
3. Bấm **Run Rewrite** rồi xác nhận. Hộp thoại cho biết bao nhiêu tour chạy cùng lúc và một lượt nhận tối đa bao nhiêu
   tour; cả hai đặt ở **Platform › Settings**. Hoặc mọi tour đã chọn đều bắt đầu, hoặc không tour nào: khi một tour
   không chạy được (ví dụ đang được viết lại), hộp thoại nêu tên tour đó và **Take them out of the selection** bỏ nó ra.
4. Theo dõi lượt chạy trong khung **Rewrite run**: mỗi tour đi qua Generating content, Validating & scoring, Brand audit
   và Final check, rồi hiện kết quả. **Có thể đóng trang**: lượt chạy vẫn tiếp tục, và đồng nghiệp nào mở **Rewrite
   (S1)** cũng thấy. Kết quả của lượt gần nhất vẫn ở đó.
5. **Stop the waiting tours** huỷ các tour chưa bắt đầu. Tour đang được viết lại luôn chạy xong. Người đã bắt đầu lượt
   chạy, hoặc người được publish không cần duyệt, dừng được lượt chạy.

> [!WARNING]
> Viết lại tour gọi model AI có trả phí. Bắt đầu với khoảng ba tour, sau đó tối đa khoảng năm mươi. Lượt chạy lớn hơn
> cần chủ doanh nghiệp duyệt kèm giá trước.

### Duyệt và publish

1. Mở **Review Queue** và giữ bộ lọc **Pending**. Cột **Reasons** cho biết vì sao mỗi tour bị giữ; màu của nó tách lỗi
   về tính đúng của sản phẩm hoặc cấu trúc (đỏ) khỏi lỗi thương hiệu, văn phong hoặc SEO (vàng cam).
2. Mở một tour. Chỉ các ngày cần sửa trong lịch trình được hiện, mỗi chỗ lỗi được tô kèm lý do (**Must fix**,
   **Confirm** hoặc **Check**); **Show all days** mở các ngày còn lại, và **Source day** hiện đoạn nguồn của ngày đó.
   Các dòng nền xám là dòng thông tin chép từ ngày trong nguồn (bữa ăn, nơi nghỉ, quãng đường): giữ nguyên như vậy.
   Sửa phần chữ dưới tiêu đề mỗi ngày (tiêu đề giữ nguyên), ghi lý do rồi bấm **Save edits**: bản sửa thành một bản
   sửa riêng, bản AI viết vẫn được giữ. Phần chữ trên Ngày 1 có ô riêng (**Before Day 1**); khi không đọc được tiêu đề
   ngày nào, cả lịch trình là một ô (**Whole itinerary**): bắt đầu mỗi ngày trên một dòng riêng, như
   "Day 1 — Arrival", rồi lưu.
3. Bấm **Publish to Master** để đưa bản sửa lên: chỉ chạy bước kiểm cấu trúc (không ngày nào trống, đủ các ngày của
   nguồn, tiêu đề đọc được, không hỏng mã trang, độ dài SEO), không chạy lại AI và không có điểm sàn. Tick các xác nhận
   trang yêu cầu (cưỡi voi, và từ cấm hoặc dòng bữa ăn, giờ cụ thể mà nguồn không ghi). Những điểm nào được xác nhận
   bằng tick là cài đặt **Points a person may confirm when publishing an edited tour**: điểm nào quản trị viên đã bỏ
   khỏi danh sách đó sẽ hiện là **Must fix**. Khi cài đặt **Publish a human-edited tour without AI re-validation** đang
   tắt, bấm **Run checks** trước.
4. Với tour không sửa, chọn **Approve** để publish nguyên bản vào Master Content, **Reject** để không đưa vào, hoặc
   **Regenerate** để viết lại lần nữa (một lời gọi có trả phí). **Dismiss** bỏ một phiên bản lỗi đã cũ khỏi hàng đợi
   mà không sửa hay publish nó. **Regenerate** bị từ chối, kèm lý do trên màn hình, khi tour đang nằm trong một lượt
   Rewrite (S1) chưa xong: hãy chờ lượt đó, không có lời gọi thứ hai nào bị tính tiền.

Tour bị giữ theo chính sách cưỡi voi mang huy hiệu **Elephant riding policy** và **Off sale until approved**, kèm các
trường có nhắc tới cưỡi voi. Bộ lọc **Elephant riding policy (n)** chỉ liệt kê các tour này. **Approve** đưa tour lên
bán đúng như hiện có (giữ nguyên hoạt động cưỡi voi, không bao giờ viết lại để bỏ đi); **Reject** giữ tour không bán.
Tour bị giữ chờ người duyệt: đại lý không bao giờ thấy nội dung như vậy trong danh sách chờ duyệt của mình, và nội dung
đó không bao giờ hiện trên trang của đại lý.

### Tìm các tour đang live còn thiếu dữ liệu

1. Mở **Tours missing data**, ngay cạnh **Master Content**. Ai có Master Content thì có trang này.
2. Đọc bảng theo nước: số tour đang live, số tour có chỗ thiếu, và mục nào thiếu nhiều nhất.
3. Chọn nước hoặc một mục ở ô **Missing**. Tour thiếu nhiều nhất đứng đầu; đường link giữ nguyên bộ lọc.
4. Mở một tour để xem trang riêng của tour đó, hoặc bấm **Export CSV** để lấy mọi tour của bộ lọc.

"Not known" nghĩa là lúc này chưa đọc được một phép kiểm; mục đó không tính là thiếu. Số thiếu ở **Data coverage** mở
trang này theo đúng mục, và **Reference prices** mở sẵn các tour cần xử lý.
Có chỗ thiếu được chấp nhận có chủ đích: các tour đó không nằm trong danh sách, và danh sách ghi rõ có bao nhiêu tour như
vậy. **Data coverage** đếm cả các tour này, nên số ở đó có thể cao hơn danh sách.

### Đọc và xuất Master Content

1. Mở **Master Content** và tìm tour.
2. Dùng **+ Add Panel** để so các phiên bản cạnh nhau, **Export Comparison XLSX** hoặc **Export this version as
   DOCX** để chia sẻ một bản.

### Quản lý nhân sự (chỉ chủ nền tảng)

1. **Staff & access**: thêm, đổi vai trò, vô hiệu hoá hoặc đăng xuất một người. **Open in Booking** mở cùng người đó
   trong Booking admin. Danh sách hiện **CIS role**, **Booking role** và **CRM role** của mọi tài khoản (cả trong file
   CSV xuất ra).
   - Đổi vai trò: mở dòng đó, rồi **Manage access**. Bấm **Apply** ở một preset, hoặc bấm **Show all roles**, chọn CIS
     role và Booking role, đánh dấu hoặc bỏ đánh dấu các CRM role, rồi bấm **Save roles**. Thay đổi được lưu trong CIS
     trước, sau đó trong hệ thống đăng nhập công ty, và ghi vào **Audit log**. Bạn không đổi được CIS role của chính
     mình; bạn tự cấp được Booking role hoặc CRM role.
   - **Preset**: **Administrator** cấp CIS Administrator, Booking admin và CRM Agency admin trong một lần lưu (các CRM
     role khác giữ nguyên); **Business owner** cấp CIS Administrator và Booking admin. Không preset nào biến người đó
     thành chủ sở hữu danh sách nhân sự; việc đó vẫn là một bước riêng, có ghi lại, do tech lead làm. Chủ nền tảng sửa
     các preset ở phần **People-role presets**.
   - Nếu khi lưu báo đang chờ cập nhật đăng nhập, bấm **Update sign-in again** (Cập nhật lại đăng nhập). Đồng bộ làm hệ
     thống đăng nhập công ty khớp đúng với dòng đó, nên một quyền CRM cấp tay ngoài trang này sẽ bị gỡ nếu dòng không
     có CRM role tương ứng: hãy đặt vai trò trên trang trước.
   - **Directory health** (đầu trang) so sánh các nhóm đăng nhập với danh sách mỗi ngày một lần hoặc khi bấm
     **Check now**; một CRM role lệch được liệt kê là một phát hiện. Các tài khoản kiểm thử tự động được phép trên Dev
     được liệt kê riêng.
2. **Audit log**: ai đã đổi gì và khi nào. Lọc theo `staff.security.` để xem các thay đổi trên trang Security và các
   lần đặt lại đăng nhập.
3. **Alerts**: tab **Catalogue** liệt kê mọi điều kiện cảnh báo của nền tảng (alarm, rule bảo mật và database, ngân
   sách, kiểm tra trong app của CIS, Booking và CRM) kèm mức độ, ngưỡng, nơi đổi ngưỡng và trạng thái live; tab
   **Recipients** đặt ai nhận e-mail cảnh báo và ngân sách ("All alerts" hoặc "Page alerts only").

### Giúp người bị mất ứng dụng xác thực

Dùng khi một nhân sự mất điện thoại có ứng dụng xác thực, hoặc ứng dụng không còn chạy. Một chủ nền tảng làm việc này,
và không bao giờ cho chính mình: hãy nhờ một chủ nền tảng khác.

1. Kiểm tra trước rằng yêu cầu thật sự đến từ người này: gọi điện hoặc gặp trực tiếp, không chỉ qua e-mail hay tin
   nhắn.
2. Mở **Platform › Staff & access**, mở dòng của người đó, rồi **Manage access**.
3. Bấm **Reset sign-in**. Nhập lý do (ô nhập ghi rõ độ dài, mặc định 20 ký tự); lý do được lưu vào audit log cùng tên bạn.
4. Bấm **Reset sign-in** trong hộp thoại. Ứng dụng xác thực của họ bị tắt và họ bị đăng xuất trên mọi thiết bị. Mật khẩu
   của họ không đổi.
5. Người đó nhận một e-mail báo việc đã xảy ra. Nếu trang báo không có e-mail nào được gửi, hãy tự báo cho họ.
6. Người đó đăng nhập bằng mã e-mail và cài ứng dụng xác thực mới trên trang Security (mục 4), nhập mật khẩu hiện tại ở
   đó nếu còn nhớ. Nếu họ quên cả mật khẩu, tech lead cài lại cùng họ.

Nút bị mờ với tài khoản của chính bạn, tài khoản đã vô hiệu hoá và tài khoản không có e-mail công việc. Tài khoản khẩn
cấp (break-glass) chỉ được quản lý theo runbook riêng của nó. Nếu hộp thoại báo máy chủ này chưa được thiết lập để đặt
lại đăng nhập, chưa có gì thay đổi: hãy báo tech lead. Nếu hộp thoại báo việc đặt lại chưa xong, bấm
**Reset sign-in** lần nữa.

### Tenant và đại lý đối tác

1. **Tenants › Directory**: **New Tenant**, rồi **Create Tenant**, tạo một thương hiệu đối tác cho Content studio.
   Các tab phía trên danh sách lọc theo trạng thái; menu ở mỗi dòng tạm dừng, khôi phục hoặc ngừng hẳn một tenant.
   Mở một tenant để vào trang Tenant 360 với năm tab: **Content** (Tours, Activity hoặc Pipeline, Social Content,
   Quality), **Usage & money** (Usage & Billing, Subscription, Cost, API Usage, Settings), **Brand & markets** (Brand &
   voice, Markets), **People** (Members) và **Audit**; mỗi vai trò chỉ thấy các mục của mình. Link tab cũ vẫn mở đúng
   mục. **Members** mời thành viên Content studio, gửi lại lời mời, đổi vai trò hoặc gỡ một thành viên.
   **Tenants › Assignments** cho biết ai phụ trách đại lý nào; chỉ administrator giao việc.
2. **Tenants › CRM agencies**: các đại lý đối tác của CRM. **Create agency**, **Invite first owner**, **Lock** và
   **Unlock** cần CRM role **Agency admin** (đặt ở trang Staff & access, rồi đăng nhập lại) và một mã ticket; các admin
   khác xem được danh sách và mức sử dụng. Chi tiết: [runbook CRM](crm-runbook.vi.md), mục 3.
3. **Đại lý duyệt nội dung tour do AI viết**: mặc định trang TripPlanner của một đại lý chỉ hiện nội dung tour do AI
   viết sau khi một người của đại lý (chủ tài khoản hoặc biên tập viên) duyệt trong Content studio. Ở đó đại lý thấy
   tour ở trạng thái "Waiting for my approval" và bấm "Show on my site". Các màn hình CIS admin không có gì thay đổi.
   Nội dung mà các bước kiểm của AA đang giữ (ví dụ trong Review Queue) không bao giờ chờ đại lý duyệt: đại lý thấy nó
   là chưa sẵn sàng. Muốn tắt bước duyệt cho một đại lý (khi đại lý yêu cầu bằng văn bản, hoặc cho một đại lý demo), mở
   **Platform › Settings**, cài đặt **Agency approval before AI tour text goes live**, **Applies to: One tenant**, giá
   trị tắt, kèm lý do. Thay đổi được ghi audit, và trang của đại lý cập nhật trong vòng 30 phút (bộ nhớ đệm catalogue
   của TripPlanner). Nội dung đã duyệt hoặc do đại lý sửa luôn được hiện. Tắt bước duyệt không bao giờ đưa lên trang
   nội dung mà các bước kiểm của AA đang giữ.

### Phí gói lúc ra mắt

Không thu phí gói lúc ra mắt (quyết định của chủ doanh nghiệp ngày 02/12/2026). Cài đặt **Plan fees: charged or
reference only** ở **Platform › Settings** (khu billing) quyết định việc này:

| Giá trị | Điều xảy ra |
|---|---|
| `reference_only` (mặc định) | Mọi đại lý dùng sản phẩm miễn phí. Bảng giá gói giữ làm giá tham khảo: báo giá vẫn giữ các dòng, tổng là 0, và Tenant 360 › Subscription hiện "Free at launch: list prices are reference only". Hoá đơn phần mềm nháp hằng tháng của Booking có tổng 0, mỗi dòng ghi giá niêm yết. Gói dùng thử hết hạn sẽ chuyển sang đang hoạt động, không bao giờ thành quá hạn |
| `charge` | Bảng giá được tính tiền trở lại: hoá đơn phần mềm nháp tháng tới của mọi đại lý tính tiền gói, và gói dùng thử hết hạn mà chưa ghi nhận thanh toán sẽ thành quá hạn |

Ngân sách AI và giới hạn của gói không bao giờ phụ thuộc vào cài đặt này. Chỉ chuyển sang `charge` khi chủ doanh nghiệp
quyết định áp dụng bảng giá, và báo cho các đại lý trước. Thay đổi được đề xuất kèm lý do và được một nhân sự thứ hai
duyệt khi chế độ duyệt hai người đang bật.

### Một người yêu cầu xoá dữ liệu của họ

1. Mở **Tenants › Data erasure**. Chạy DRY RUN trước và đọc những gì sẽ bị xoá.
2. Chỉ apply sau khi đã kiểm, theo [runbook yêu cầu dữ liệu và xoá dữ liệu](../legal/dsar-erasure-runbook.md). Chỉ
   phần CIS có nút; các ứng dụng khác làm tay theo runbook đó.

### Theo dõi nền tảng

- **Overview**: một màn hình cho trạng thái hệ thống. **Data coverage**: số tour đếm từ lúc upload tới TripPlanner,
  Booking và CRM.
- **App health**: mở dòng của một ứng dụng ở **Overview** (tab **Now**, bảng **Apps**): ứng dụng có chạy không và vì sao,
  đang chạy commit nào; với CIS còn có worker (**Same commit** hay **Mismatch**) và **Deploy gate** (**Safe to deploy** hay
  **Deploy waits**).
- **Jobs** (Platform): việc chạy nền, đang chờ, đang chạy và lỗi, mỗi job có một ngăn chi tiết.
- **Notifications** (**View all** của chuông): mọi thông báo vai trò của bạn được đọc, mới nhất trước, 50 thông báo một
  trang, có **Unread only** và **Mark all read**.
- Chi phí và báo cáo: xem [runbook nhà cung cấp AI và báo cáo](ai-providers-and-reports-runbook.vi.md).

## 8. Khi có gì đó sai

| Bạn thấy | Xem ở | Sau đó |
|---|---|---|
| Chấm đỏ trên chuông (thanh trên cùng) | Danh sách chuông: các thông báo mới nhất, mỗi thông báo là một câu | Chọn thông báo để mở trang xử lý nó; **View all** liệt kê mọi thông báo |
| Một trang báo lỗi hoặc trống | **Overview**, dòng **CIS** của bảng **Apps**: CIS có chạy không, commit của API và worker có giống nhau không? | Chụp màn hình và gửi kèm thời điểm |
| Viết lại hoặc duyệt không tiến triển | **Jobs** (job lỗi) và **AI gateway** (một nhà cung cấp không OK) | Nếu một nhà cung cấp từ chối lời gọi, báo kỹ sư trực; các job bị từ chối được đưa lại vào hàng đợi khi nhà cung cấp trả lời lại |
| Mã đăng nhập không tới hoặc trang mã từ chối bạn | Thư mục spam; chờ hai phút rồi xin mã mới | Vẫn lỗi: kỹ sư trực làm theo [playbook đăng nhập nhân sự](../ops/playbooks/cognito-login.md) |
| Trang đăng nhập báo quản trị viên phải dùng mật khẩu và mã từ ứng dụng xác thực | Bạn chưa có ứng dụng xác thực, hoặc bạn đã dùng mã e-mail | Chọn **No authenticator yet? Set one up**, hoặc đăng nhập lại bằng cách dùng mật khẩu |
| Bạn mất điện thoại có ứng dụng xác thực | Không cần kiểm gì | Nhờ một chủ nền tảng khác dùng **Reset sign-in** (mục 7); nếu bạn quên cả mật khẩu, nhờ tech lead |
| Trang Security báo tài khoản của bạn có mật khẩu không ai biết | Bạn có nhớ mật khẩu hiện tại không? | Nhập nó vào ô mật khẩu hiện tại; nếu không, nhờ tech lead cài ứng dụng xác thực cùng bạn |
| Một e-mail cảnh báo | Tên cảnh báo trong tiêu đề | Chuyển cho kỹ sư trực nếu nó vẫn ở trạng thái ALARM |

Trong giai đoạn dev, tech lead là kỹ sư trực. Lỗi thông thường gửi qua Jira; lỗi khẩn nhắn trực tiếp.

## 9. Lưu ý giai đoạn Dev

- Chỉ có dữ liệu thử. Tour, tenant và đại lý trên Dev là để thử nghiệm.
- **Rewrite (S1)**, **Regenerate** và các bước kiểm tra bằng AI phụ thuộc vào các nhà cung cấp AI. Khi một nhà cung cấp
  từ chối lời gọi, các bước này lỗi hoặc phải chờ; các job bị từ chối được đưa lại vào hàng đợi từ **AI gateway** khi
  nhà cung cấp trả lời lại.

## Nguồn (cho người bảo trì)

Đọc từ AA-CIS-App `main` ngày 03/12/2026 (phần Today, chuông và đăng nhập ngày 08/12/2026: `frontend/app/admin/today/messages.ts`, `frontend/app/admin/notifications/messages.ts`, `frontend/app/_kit/NotificationsBell.tsx`, `api/services/notification_labels.py`, các setting `cis.today.*`, ADR gốc 0025): `frontend/lib/adminIa.ts` và `frontend/app/_kit/adminNav.tsx` (menu),
`frontend/lib/rbac.ts` (vai trò và quyền), `frontend/app/login/messages.ts`, `frontend/app/security/messages.ts`,
`frontend/app/_kit/passwordField.messages.ts`, `frontend/app/_kit/Topbar.tsx` (menu tài khoản, chuông), các file
`messages.ts` của `admin/platform/staff` (cùng `reset.messages.ts`), `content-workspace`, `upload`, `s1-rewrite`,
`review`, `master-content`, `platform/apps`, `platform/settings`, `tenants` (cùng
`_components/commercial.messages.ts`), định nghĩa cài đặt trong `shared/settings/compiled_defaults.json`
(`cis.billing.plan_fees_mode`, `cis.content.t2_requires_agency_approval`), `CONTEXT.md` cùng các trang
chi tiết của nó về vai trò nhân sự và về tenancy. Câu chữ của Content studio lấy từ AA-Partner
`web/app/(studio)/portal/_components/siteState.messages.ts`. Thiết kế đăng nhập: ADR gốc 0006, 0006a, 0006b (nhóm nhân sự
CRM), 0006c (MFA cho quản trị viên), 0006d (trang Security) và 0006e (Reset sign-in). Giữ trang này khớp với
[cis-admin-runbook.md](cis-admin-runbook.md).
