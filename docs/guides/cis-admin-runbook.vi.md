---
id: GUIDE-12-cis-admin
title: Runbook CIS admin
description: Cách nhân sự Adventure Asia vào console CIS admin, mỗi vai trò nhân sự làm được gì, các luồng nội dung hằng ngày từ upload tới Master Content, quản lý nhân sự, tenant và đại lý, và xem ở đâu khi có gì đó sai.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-cis-frontend, aa-cis-api]
last_reviewed: 2026-12-03
review_every_days: 90
related: [GUIDE-12, GUIDE-12-ai-reports, GUIDE-04, GUIDE-01, OPS-04, AA-1020]
known_issue: "Một số menu và bước đã đổi trong tháng 11/2026, trang này đang được sửa. Hỏi tech lead trước khi làm theo một bước."
lang: vi
translation_of: docs/guides/cis-admin-runbook.md
---

# Runbook CIS admin

Thuộc bộ [truy cập và vận hành các ứng dụng](app-access-and-operations.vi.md). Đây là bản tiếng Việt của
[cis-admin-runbook.md](cis-admin-runbook.md).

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
2. Chủ nền tảng mở **Platform › People & access › Staff**, chọn **Add staff**, nhập tên và e-mail công việc của bạn,
   chọn **CIS role**, chọn **Booking role** nếu bạn cũng làm việc trong Booking, và một hoặc nhiều **CRM role** nếu
   bạn chăm sóc đại lý đối tác trong CRM.
3. Bạn nhận được e-mail mời. Nếu sau vài phút chưa thấy, chủ nền tảng bấm **Resend invite** trên dòng của bạn.

Chỉ một chủ nền tảng đã đăng nhập bằng e-mail công ty mới thêm được tài khoản, đổi vai trò hoặc vô hiệu hoá tài khoản.
Khi nghỉ việc: chủ nền tảng vô hiệu hoá dòng đó (không bao giờ xoá, để giữ lịch sử).

## 4. Đăng nhập và đăng xuất

1. Mở `https://aa-cis.lumiguides.it.com`.
2. Chọn **Sign in with company email**.
3. Trên trang đăng nhập Adventure Asia, nhập địa chỉ e-mail công việc.
4. Nhập mã dùng một lần trong e-mail. Bạn vào **My work** (Home › My work): vai trò chỉ đọc (viewer) vào Review
   Queue, các vai trò tenant desk và AI vào trang đầu tiên của mình. Hãy bắt đầu ở My work: trang hiện việc đang chờ
   bạn theo từng nhóm (Needs your approval, Content work, Platform, Keep an eye on), mỗi ô mở đúng danh sách mà nó
   đếm. Hàng đợi không có việc được gộp thành một dòng.
5. Để đăng xuất, mở menu tài khoản (chữ cái đầu tên bạn, góc trên bên phải) và chọn **Sign out**. Lần đăng nhập sau
   sẽ hỏi mã mới.

Phiên tự gia hạn khi bạn đang làm việc và kết thúc sau khoảng 12 giờ. Không có mật khẩu.

## 5. Vai trò

| Vai trò | Làm được gì |
|---|---|
| **admin** | Mọi trang, gồm phần Platform (con người, ứng dụng, tenant, đại lý, job, AI và chi phí, báo cáo, tài liệu) và các trang chất lượng đầu ra của tenant. Chủ doanh nghiệp có vai trò này |
| **reviewer** | Việc nội dung: **Upload (S0)**, **Rewrite (S1)**, **Review Queue**, **Master Content**, **AA content (CRM)**, **Supply (Booking)**, **Facts** (chỉ đọc), **Settings** |
| **content** | Các trang nội dung giống reviewer |
| **viewer** | Chỉ đọc, dùng cho các bài kiểm tra tự động; không giao cho người thật |
| **Cờ owner** | Một admin có cờ owner thì quản lý thêm tài khoản nhân sự. Hiện có: tech lead và một tài khoản khẩn cấp bị khoá |

Một số nút cần nhiều quyền hơn bản thân trang: ví dụ sửa **Facts**, publish **AA content (CRM)** và mọi thiết lập
tenant chỉ dành cho admin. Máy chủ kiểm lại vai trò ở mỗi thay đổi.

Cùng tài khoản đó còn có một **Booking role** (Booking admin, Sales, Contracting, Content creator, hoặc không có) và
bao nhiêu **CRM role** tuỳ ý cho việc nhân sự CRM (mặc định không có):

| CRM role | Cho phép gì |
|---|---|
| **Agency admin** | Các nút ghi của **Agencies (CRM)**: **Create agency**, **Invite first owner**, **Lock**, **Unlock** |
| **Operations** | Console nhân sự CRM cho vận hành mặt đất của AA (thông tin khách được chia sẻ cho chuyến có dịch vụ AA đã xác nhận) |
| **Support** | Console nhân sự CRM cho phiên hỗ trợ; mỗi phiên còn cần chủ đại lý cấp quyền trong CRM |

Sau khi đổi vai trò, hãy bảo người đó đăng xuất rồi đăng nhập lại; trước đó phiên có thể giữ quyền cũ tối đa 15
phút.

## 6. Menu

Menu bên trái có hai phần.

- **Platform**: Overview (**Overview**, **Data coverage**, **Reports**); People & access (**Staff**, **Audit log**,
  **Alerts**); **Apps**; Tenants (**Tenants**, **Agencies (CRM)**); Jobs (**Jobs**, **Data erasure**);
  AI & spend (**AI providers**, **Cost Operations**, **Cost per app**, **Jev Decisions**); Developer (**API Docs**,
  **Data model**, **Docs**).
- **CIS Content**: Pipeline (**Upload (S0)**, **Content workspace**, **Rewrite (S1)**, **Review Queue**, **Master Content**); Assets
  (**Photos**, **Places**, **AA content (CRM)**, **Facts**, **Supply (Booking)**); Intelligence (**Social Content**,
  **SEO Intelligence**); Tenant output (**Content Trace**, **A4 Quality**, **Content Quality**, **Writing memory**).

**Settings** nằm ở cuối menu. Giao diện mở bằng tiếng Anh; đổi ngôn ngữ ở thanh trên cùng.

**Docs** (Platform › Developer) là trang đọc bộ tài liệu này: tìm hoặc lọc danh mục ở bên trái, đọc trang ở bên
phải, và chuyển giữa tiếng Anh và tiếng Việt khi trang có bản dịch.

![Trang Docs của CIS admin: danh mục tài liệu với ô tìm kiếm và bộ lọc ở bên trái, khung đọc ở bên phải](images/cis-admin-docs-reader.png)

Ảnh chụp: trang **Docs** trên Dev, chụp ngày 28/10/2026.

## 7. Việc hằng ngày

### Đưa tour mới vào

1. Mở **Upload (S0)**.
2. Làm theo các bước trên trang: **Select Files** (file Excel tour), **Upload to S3**, **Parse & Review**, **Commit**,
   rồi **Dup Review** cho các tour trông giống tour đã có trong danh mục.
3. Tour mới hiện ở **Tours Ready for Rewrite**. **Trash** bỏ một tour nguồn sai; **Show Trashed** cho phép khôi phục.

### Tạo một tour bằng tay

Dùng khi nhà cung cấp gửi một tour qua e-mail hoặc PDF thay vì file Excel.

1. Mở **Content workspace** (Khu làm nội dung) và bấm **New tour** (Tạo tour).
2. Điền **Thông tin cơ bản**: tên tour, nước và **nhà cung cấp AA** (chọn từ danh sách của Booking; tìm theo tên hoặc
   mã). Nhà cung cấp chưa có trong danh sách do bộ phận hợp đồng thêm trong Booking. Không nhập dữ liệu cá nhân (tên, số
   điện thoại hay e-mail của người).
3. Bấm **Tạo tour**. Từ đây form tự lưu khi bạn gõ ("Đã lưu 10:42" dưới tiêu đề).
4. Thêm một **thẻ ngày** cho mỗi ngày: tiêu đề, ít nhất một địa điểm, bữa ăn đã gồm, nơi ngủ và việc trong ngày. Rồi các
   mục **Bao gồm** và **Không bao gồm** (các nút thêm nhanh giúp nhập nhanh). Các loại tour và các nút thêm nhanh là danh
   sách quản trị viên sửa ở **Platform › Settings** (khu content).
5. Xem khung **Trước khi xuất bản** bên phải: mọi mục phải xanh. Các mức tối thiểu (số ngày, số mục bao gồm và không
   bao gồm) là cài đặt quản trị viên đổi ở **Platform › Settings**.
6. Mở **Câu chữ cho khách**: câu chữ bắt đầu từ dữ kiện của bạn. Viết lại, ghi lý do, **Save draft**, rồi **Run
   checks** và khi đạt thì **Publish**. Khi bật duyệt hai người, một trưởng nhóm nội dung không viết câu chữ **hay dữ
   kiện** của tour xuất bản. Danh sách bắt buộc được kiểm ở mọi lần xuất bản, kể cả khi một lượt Rewrite (S1) hay một
   lần duyệt ở Review Queue sắp xuất bản tour: tour tạo tay chưa đủ thì vẫn chưa xuất bản.
7. **Xem trước** hiện tour như khách đọc, ở bề rộng máy tính hoặc điện thoại. **Lịch sử** liệt kê mọi thay đổi dữ
   kiện.

Khi tour đã xuất bản, thay đổi dữ kiện có hiệu lực ngay khi lưu: ghi lý do rồi bấm **Lưu thay đổi**. Khi bật duyệt hai
người, dữ kiện của tour tạo tay đã xuất bản chỉ xem ở đây, vì lưu như vậy sẽ có hiệu lực mà không có người thứ hai; câu
chữ thì sửa qua bản nháp.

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
   **AI providers › Routing**, không phải ở đây.
3. Chạy và theo dõi từng tour qua Generating content, Validating & scoring, Brand audit và Final check.

> [!WARNING]
> Viết lại tour gọi model AI có trả phí. Bắt đầu với khoảng ba tour, sau đó tối đa khoảng năm mươi. Lượt chạy lớn hơn
> cần chủ doanh nghiệp duyệt kèm giá trước.

### Duyệt và publish

1. Mở **Review Queue** và giữ bộ lọc **Pending**.
2. Mở một tour và đọc bản mới so với bản nguồn. Sửa chữ ngay tại chỗ rồi bấm **Save edits**; trang sẽ yêu cầu kiểm
   lại trước khi duyệt.
3. Chọn **Approve** để publish vào Master Content, **Reject** để không đưa vào, hoặc **Regenerate** để viết lại lần
   nữa (một lời gọi có trả phí).

### Đọc và xuất Master Content

1. Mở **Master Content** và tìm tour.
2. Dùng **+ Add Panel** để so các phiên bản cạnh nhau, **Export Comparison XLSX** hoặc **Export this version as
   DOCX** để chia sẻ một bản.

### Quản lý nhân sự (chỉ chủ nền tảng)

1. **Staff**: thêm, đổi vai trò, vô hiệu hoá hoặc đăng xuất một người. **Open in Booking** mở cùng người đó trong
   Booking admin. Danh sách hiện **CIS role**, **Booking role** và **CRM role** của mọi tài khoản (cả trong file CSV
   xuất ra).
   - Đổi vai trò: mở dòng đó, rồi **Manage access**. Chọn CIS role và Booking role, đánh dấu hoặc bỏ đánh dấu các CRM
     role, rồi bấm **Save roles**. Thay đổi được lưu trong CIS trước, sau đó trong hệ thống đăng nhập công ty, và ghi
     vào **Audit log**. Bạn không đổi được CIS role của chính mình; bạn tự cấp được Booking role hoặc CRM role.
   - **Platform owner preset**: trong **Manage access**, **Apply preset** cấp Quản trị viên CIS, Booking admin và CRM
     Agency admin trong một lần lưu (các CRM role khác giữ nguyên). Nó không biến người đó thành chủ sở hữu danh sách
     nhân sự; việc đó vẫn là một bước riêng, có ghi lại, do tech lead làm.
   - Nếu khi lưu báo đang chờ cập nhật đăng nhập, bấm **Retry Cognito** (hoặc **Retry Cognito sync**). Đồng bộ làm hệ
     thống đăng nhập công ty khớp đúng với dòng đó, nên một quyền CRM cấp tay ngoài trang này sẽ bị gỡ nếu dòng không
     có CRM role tương ứng: hãy đặt vai trò trên trang trước.
   - **Directory health** (đầu trang) so sánh các nhóm đăng nhập với danh sách mỗi ngày một lần hoặc khi bấm
     **Check now**; một CRM role lệch được liệt kê là một phát hiện. Các tài khoản kiểm thử tự động được phép trên Dev
     được liệt kê riêng.
2. **Audit log**: ai đã đổi gì và khi nào.
3. **Alerts**: tab **Catalogue** liệt kê mọi điều kiện cảnh báo của nền tảng (alarm, rule bảo mật và database, ngân
   sách, kiểm tra trong app của CIS, Booking và CRM) kèm mức độ, ngưỡng, nơi đổi ngưỡng và trạng thái live; tab
   **Recipients** đặt ai nhận e-mail cảnh báo và ngân sách ("All alerts" hoặc "Page alerts only").

### Tenant và đại lý đối tác

1. **Tenants**: **New Tenant**, rồi **Create Tenant**, tạo một thương hiệu đối tác cho Content studio. Mở một tenant
   để xem các tab (Tours, Pipeline, Activity, API Usage, Brand, Social Content, Usage & Billing, Cost, Quality,
   Markets, Audit, Settings). Mời thành viên tenant chưa có nút: xem
   [runbook Content studio](content-studio-runbook.vi.md), mục 3.
2. **Agencies (CRM)**: các đại lý đối tác của CRM. **Create agency**, **Invite first owner**, **Lock** và **Unlock**
   cần CRM role **Agency admin** (đặt ở trang Staff, rồi đăng nhập lại) và một mã ticket; các admin khác xem được
   danh sách và mức sử dụng. Chi tiết:
   [runbook CRM](crm-runbook.vi.md), mục 3.
3. **Đại lý duyệt nội dung tour do AI viết**: mặc định trang TripPlanner của một đại lý chỉ hiện nội dung tour do AI
   viết sau khi đại lý duyệt trong Content studio. Muốn tắt bước này cho một đại lý (khi đại lý yêu cầu bằng văn bản),
   mở **Platform › Settings**, khoá `cis.content.t2_requires_agency_approval`, **Applies to: One tenant**, giá trị tắt,
   kèm lý do; thay đổi được ghi audit và trang của đại lý cập nhật trong vòng 30 phút (bộ nhớ đệm catalogue của
   TripPlanner). Nội dung đã duyệt hoặc do đại lý sửa luôn được hiện. Tắt bước duyệt không bao giờ đưa lên trang nội
   dung mà QA của AA đang giữ.

### Một người yêu cầu xoá dữ liệu của họ

1. Mở **Data erasure**. Chạy DRY RUN trước và đọc những gì sẽ bị xoá.
2. Chỉ apply sau khi đã kiểm, theo [runbook yêu cầu dữ liệu và xoá dữ liệu](../legal/dsar-erasure-runbook.md). Chỉ
   phần CIS có nút; các ứng dụng khác làm tay theo runbook đó.

### Theo dõi nền tảng

- **Overview**: một màn hình cho trạng thái hệ thống. **Data coverage**: số tour đếm từ lúc upload tới TripPlanner,
  Booking và CRM.
- **Apps**: từng ứng dụng có chạy không, đang chạy commit nào (**Same commit** hay **Mismatch**), và **Deploy gate**
  (**Safe to deploy** hay **Deploy waits**).
- **Jobs**: việc chạy nền, đang chờ, đang chạy và lỗi, mỗi job có một ngăn chi tiết.
- Chi phí và báo cáo: xem [runbook nhà cung cấp AI và báo cáo](ai-providers-and-reports-runbook.vi.md).

## 8. Khi có gì đó sai

| Bạn thấy | Xem ở | Sau đó |
|---|---|---|
| Chấm đỏ trên chuông (thanh trên cùng) | Danh sách chuông: các thông báo mới nhất | Mở trang mà thông báo nêu |
| Một trang báo lỗi hoặc trống | **Apps**: CIS có chạy không, commit của API và worker có giống nhau không? | Chụp màn hình và gửi kèm thời điểm |
| Viết lại hoặc duyệt không tiến triển | **Jobs** (job lỗi) và **AI providers** (một nhà cung cấp không OK) | Nếu một nhà cung cấp từ chối lời gọi, báo kỹ sư trực; các job bị từ chối được đưa lại vào hàng đợi khi nhà cung cấp trả lời lại |
| Mã đăng nhập không tới hoặc trang mã từ chối bạn | Thư mục spam; chờ hai phút rồi xin mã mới | Vẫn lỗi: kỹ sư trực làm theo [playbook đăng nhập nhân sự](../ops/playbooks/cognito-login.md) |
| Một e-mail cảnh báo | Tên cảnh báo trong tiêu đề | Chuyển cho kỹ sư trực nếu nó vẫn ở trạng thái ALARM |

Trong giai đoạn dev, tech lead là kỹ sư trực. Lỗi thông thường gửi qua Jira; lỗi khẩn nhắn trực tiếp.

## 9. Lưu ý giai đoạn Dev

- Chỉ có dữ liệu thử. Tour, tenant và đại lý trên Dev là để thử nghiệm.
- Tài khoản model chính từ chối model chat từ 29/10/2026, nên **Rewrite (S1)**, **Regenerate** và các bước kiểm tra
  bằng AI sẽ lỗi hoặc chờ cho tới khi có lại đường gọi model. Các job bị từ chối được đưa lại vào hàng đợi từ
  **AI providers** khi nhà cung cấp trả lời lại.

## Nguồn (cho người bảo trì)

Đọc từ AA-CIS-App `main` ngày 01/11/2026: `frontend/app/_kit/adminNav.tsx` (menu), `frontend/lib/rbac.ts` (vai trò),
`frontend/app/login/page.tsx`, các file `messages.ts` của `admin/platform/staff`, `upload`, `s1-rewrite`, `review`,
`master-content`, `platform/apps`, `tenants`, `platform/agencies`, `_kit/Topbar.tsx` (chuông), và `CONTEXT.md`
("Staff roles and permissions"). Thiết kế đăng nhập: ADR gốc 0006, 0006a và 0006b (nhóm nhân sự CRM). Giữ trang này
khớp với [cis-admin-runbook.md](cis-admin-runbook.md).
