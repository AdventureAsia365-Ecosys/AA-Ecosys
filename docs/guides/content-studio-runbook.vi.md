---
id: GUIDE-12-content-studio
title: Runbook Content studio
description: Cách một thương hiệu đối tác (tenant) vào Content studio, các vai trò owner, editor và viewer làm được gì, các luồng hằng ngày từ chọn tour tới duyệt nội dung tour và đăng nội dung, hoá đơn giai đoạn ra mắt, và làm gì khi có gì đó sai.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [aa-crm-web, aa-cis-api]
last_reviewed: 2026-12-03
review_every_days: 90
related: [GUIDE-12, GUIDE-12-crm, GUIDE-12-cis-admin, GUIDE-12-ai-reports, GUIDE-04, AA-1020]
lang: vi
translation_of: docs/guides/content-studio-runbook.md
---

# Runbook Content studio

Thuộc bộ [truy cập và vận hành các ứng dụng](app-access-and-operations.vi.md). Đây là bản tiếng Việt của
[content-studio-runbook.md](content-studio-runbook.md).

## Có gì mới (03/12/2026)

- **Bạn duyệt nội dung tour do AI viết trước khi lên trang.** Trên trang TripPlanner của bạn, một tour do AI viết lại
  giờ sẽ chờ bạn duyệt. **My Tours** hiện mỗi phiên bản là **Live on my site**, **Waiting for my approval** hoặc
  **Not on my site**; mở một tour và chọn **Show on my site** hoặc **Reject**. Trang của bạn cập nhật trong vòng 30
  phút. Tour bạn đã từ chối và tour còn đang chờ duyệt không hiện trên trang của bạn. Xem
  [Duyệt nội dung tour cho trang TripPlanner](#duyệt-nội-dung-tour-cho-trang-tripplanner).
- **Chỉ owner và editor duyệt hoặc từ chối được.** Viewer thấy trạng thái nhưng không có nút.
- **Mọi quyết định đều có trong Activity.** **Account › Activity** có các dòng "Approved a tour for my site" và "Kept
  a tour off my site" (loại Tours), kèm người thực hiện và thời điểm.
- **Hoá đơn hiện giá tham khảo, miễn phí giai đoạn ra mắt.** **Billing** và **Dashboard** hiện giá các gói là giá tham
  khảo. Một dòng **Free at launch** trừ đi phần còn lại sau khi đã giảm giá (ví dụ "− $409.50"), nên **Monthly
  total** là **$0** trong suốt giai đoạn giá ra mắt. Xem [Theo dõi tài khoản](#theo-dõi-tài-khoản).
- **AA prices** (trong nhóm **Tours**) cho owner và editor xem giá Adventure Asia tính cho đại lý của bạn theo từng tour.

Lần cập nhật này cũng sửa các phần cũ của trang cho khớp: Adventure Asia giờ mời thành viên ngay từ CIS admin, studio
không còn trang API, và menu có thêm **AA prices** và **Add-ons**.

## 1. Ai dùng

Content studio (cổng tenant) là nơi một thương hiệu đối tác mua nội dung từ Adventure Asia chọn tour, viết lại tour
theo giọng thương hiệu của mình, duyệt nội dung tour mà trang TripPlanner của mình hiện, viết bài mạng xã hội và bài
viết, rồi đăng lên website hoặc Facebook Page của mình. Người dùng là thành viên của một **tenant**. Nhân sự Adventure
Asia thiết lập tenant từ CIS admin; họ không làm việc bên trong studio.

Studio dùng chung một host, một tài khoản và một lần đăng xuất với [CRM cho đại lý](crm-runbook.vi.md): một đại lý có
cả hai thì mở studio từ menu CRM (**Open Content studio**), và thanh bên của studio liệt kê các ứng dụng khác của đại
lý (**Open CRM** với người có quyền vào CRM).

## 2. Địa chỉ

| Trang | Địa chỉ Dev |
|---|---|
| Content studio | `https://portal.lumiguides.it.com/portal/dashboard` |
| Đăng nhập | Bắt đầu từ địa chỉ trên; trang đăng nhập đối tác tự mở |

## 3. Lấy tài khoản

<!-- learn-tier: staff -->

1. **Adventure Asia tạo tenant.** Một admin mở CIS admin › **Tenants**, chọn **New Tenant**, điền biểu mẫu và bấm
   **Create Tenant**.
2. **Adventure Asia mời thành viên đầu tiên.** Một administrator mở tenant trong CIS admin › **Tenants**, vào tab
   **Members** và chọn **Invite member**. Họ nhập địa chỉ e-mail, chọn vai trò (owner, editor hoặc viewer) và ngôn ngữ
   e-mail, rồi chọn **Send invitation**. CIS giữ vai trò nhưng không giữ địa chỉ; CRM gửi e-mail. Nếu trang báo e-mail
   chưa gửi được, dùng **Send invitation again…** ở dòng của thành viên đó.
3. **Thành viên mở e-mail mời** ("Invitation to the AA Partner Content studio"), bấm vào đường link trong đó và, ở
   trang **Your invitation to AA Partner**, chọn **Open invitation**.
4. Trang hiện địa chỉ để đăng nhập và một **mật khẩu dùng một lần**, chỉ hiện một lần. Giữ trang mở, chọn **Continue
   to sign in**, đăng nhập bằng mật khẩu đó, rồi tự chọn mật khẩu của mình.
5. Cài một **ứng dụng xác thực** trên điện thoại (Google Authenticator, Microsoft Authenticator, 1Password hoặc tương
   tự) và nhập mã của nó. Luôn bắt buộc đăng nhập hai bước.
6. Chọn **Accept invitation**. Trang báo **Your Content studio access is ready**; chọn **Open the Content studio**.

Nếu địa chỉ đó đã có tài khoản AA Partner (ví dụ từ CRM), người đó đăng nhập bằng tài khoản ấy và chỉ cần chấp nhận.
Nếu mất mật khẩu dùng một lần trước lần đăng nhập đầu, cần một lời mời mới (**Send invitation again…**; đường link cũ
hết dùng được).

## 4. Đăng nhập và đăng xuất

1. Mở `https://portal.lumiguides.it.com/portal/dashboard`.
2. Trên trang đăng nhập, nhập địa chỉ e-mail, mật khẩu và mã từ ứng dụng xác thực.
3. Nếu tài khoản của bạn thuộc nhiều studio, chọn một ở trang **Choose a Content studio**.
4. Để đăng xuất, mở menu tài khoản (tên của bạn, góc trên bên phải) và chọn **Sign out**, hoặc dùng **Account
   settings**. Thao tác này cũng đăng xuất bạn khỏi CRM trên cùng host.

Studio mở bằng tiếng Anh. Để chuyển sang tiếng Việt, mở menu tài khoản và dùng **Language and dates**.

Trang báo **No Content studio access** nghĩa là tài khoản chưa là thành viên studio nào: hãy đăng nhập bằng địa chỉ
đã nhận lời mời, hoặc xin Adventure Asia một lời mời.

## 5. Vai trò

| Vai trò | Làm được gì |
|---|---|
| **owner** | Mọi thứ trong studio, gồm **Integrations**, các trang tài khoản, yêu cầu tiện ích bổ sung (**Add-ons**) và cài đặt Trip planner |
| **editor** | Chọn tour và viết, sửa, đăng nội dung, duyệt hoặc từ chối nội dung tour cho trang TripPlanner, xem **AA prices**; không đổi được **Integrations**, tài khoản hay cài đặt Trip planner |
| **viewer** | Chỉ đọc: không duyệt hay từ chối được nội dung tour, và không xem được **AA prices** |

Vai trò do Adventure Asia đặt (CIS admin › **Tenants** › tab **Members**). Trang **Members** của studio liệt kê các
thành viên của tenant và vai trò của họ; **Request a change** soạn một e-mail gửi Adventure Asia để thêm, đổi hoặc xoá
thành viên.

## 6. Menu

- **Overview**: **Dashboard** (mức sử dụng, hoá đơn hằng tháng và các tour đang chờ bạn duyệt trong một màn hình).
- **Tours**: **Marketplace** (mọi tour bạn chọn được, và các tour bạn đã chọn), **My Tours** (các bản bạn đã viết
  lại và trạng thái của chúng trên trang của bạn), **AA prices** (giá Adventure Asia tính cho đại lý của bạn theo
  từng tour).
- **Brand**: **Brand Identity** (giọng văn, sắc thái, lời kêu gọi hành động, quy tắc), **Facts** (giá, mùa, visa, đưa
  đón và điều khoản mà bộ viết của bạn được trích dẫn).
- **Create**: **Social Posts**, **Articles**.
- **Content**: **My Content** (mọi thứ đã viết, sẵn sàng để duyệt và đăng).
- **Account**: **Billing**, **Activity**, **Account settings**, **Members**, **Add-ons**, **Integrations**.

Trên điện thoại, thanh dưới cùng có Dashboard, Tours, Create và Content; **More** mở phần còn lại. Bấm ⌘K (Ctrl+K)
để tìm bất kỳ trang nào. Chuông ở thanh trên cùng liệt kê thông báo (ví dụ một bản viết lại đã sẵn sàng để duyệt,
hoặc đã dùng hết hạn mức viết bằng AI).

## 7. Việc hằng ngày

### Thiết lập thương hiệu một lần

1. Mở **Brand Identity** và điền giọng văn, sắc thái, lời kêu gọi hành động và quy tắc.
2. Mở **Facts** và thêm các dữ kiện mà bài viết của bạn được dùng (giá, mùa, điều khoản), mỗi dữ kiện kèm nguồn.

### Chọn và viết lại tour

1. Mở **Marketplace**. Trang liệt kê các tour Adventure Asia cung cấp cho đại lý của bạn. Lọc theo tên, nước hoặc độ
   dài; tour mới có dấu "New" trong 14 ngày.
2. Mở một tour và chọn **Rewrite this tour** (hoặc chọn nhiều tour). Ghi chú hạn mức cho biết kỳ này còn bao nhiêu lượt
   viết lại.
3. Bản viết lại hiện ở **My Tours** và ở mục **In my catalog** của Marketplace. Bạn được đổi câu chữ; các dữ kiện của
   tour (số ngày, địa điểm, con số, dịch vụ bao gồm) do Adventure Asia cung cấp và không sửa được.

### Duyệt nội dung tour cho trang TripPlanner

Nội dung tour do AI viết chỉ hiện trên trang TripPlanner của bạn sau khi bạn duyệt (Adventure Asia có thể tắt bước này
cho đại lý của bạn khi bạn yêu cầu bằng văn bản). Bản bạn tự sửa và bản bạn đã duyệt luôn được hiện. Tour đang chờ bạn
duyệt, hoặc bạn đã từ chối, không hiện trên trang của bạn.

1. Ở **My Tours**, cột trạng thái cho biết mỗi phiên bản đang ở đâu: **Live on my site**, **Waiting for my approval**
   hoặc **Not on my site** (mở tour để xem lý do: chưa có trang TripPlanner, Adventure Asia tạm dừng tour, đã từ chối,
   trang đang hiện một phiên bản mới hơn, hoặc phiên bản chưa sẵn sàng để lên trang).
2. Mở một tour đang **Waiting for my approval** và đọc nội dung. Muốn đổi câu chữ thì sửa và lưu: khi duyệt, trang sẽ
   hiện nội dung đã lưu.
3. Ở khung **My TripPlanner site**, chọn **Show on my site** rồi xác nhận. Tour hiện trên trang lên kế hoạch và trang
   tour của bạn trong vòng 30 phút (trang của bạn làm mới danh sách tour mỗi 30 phút). **Reject** giữ một phiên bản
   khỏi trang (hoặc gỡ một bản đang hiện trong vòng 30 phút); bạn có thể cho hiện lại sau. Phiên bản chưa sẵn sàng để
   lên trang thì không có nút **Show on my site**.
4. Thẻ **My Tours** ở Dashboard đếm số tour chờ bạn duyệt. Chỉ owner và editor duyệt hoặc từ chối được; viewer thấy
   ghi chú "Only the account owner or an editor can approve text for your site".
5. Mỗi quyết định là một dòng trong **Account › Activity**: "Approved a tour for my site" hoặc "Kept a tour off my
   site", kèm người thực hiện và thời điểm. Lọc theo loại **Tours** để chỉ xem các dòng này.

### Xem giá AA

1. Mở **Tours › AA prices**. Trang hiện giá của Adventure Asia cho đại lý của bạn theo từng tour, mùa và số khách,
   bằng USD.
2. Dùng ô tìm kiếm và bộ lọc nước để thu hẹp danh sách. **Export CSV** lưu đúng các dòng đang hiện; **Print** in các
   dòng đó.
3. Owner và editor xem được giá. Viewer được nhắn liên hệ owner; đại lý mà Adventure Asia chưa thiết lập giá B2B thấy
   một ghi chú báo điều đó.

### Viết và đăng nội dung

1. Mở **Create › Social Posts** hoặc **Create › Articles**, chọn một tour hoặc một góc viết rồi chọn **Write**.
2. Duyệt bài trong **My Content**. **Write again** yêu cầu một phiên bản mới.
3. Kết nối các kênh một lần trong **Integrations** (**Connect WordPress**, **Connect your Facebook Page**) và chạy
   **Test connection**.
4. Mở **Publish** từ **My Content** và đăng bài. Bài hiện trạng thái **Published**.
5. Trang **Publish** còn liệt kê **Pages to put back online** (các trang WordPress đã chuyển về bản nháp khi tour tạm
   ngừng bán; chọn **Put back online** khi bạn sẵn sàng) và **Posts about tours no longer offered** (chọn **Move to
   draft**, viết lại bài, hoặc giữ nguyên). Tự động chuyển bản nháp cho tour đã ngừng mặc định tắt, trừ khi bạn bật
   trong **Account settings** (**Discontinued tours**).

### Theo dõi tài khoản

- **Billing**: gói của bạn, đồng hồ lượt viết lại (đã dùng, hạn mức, ngày đặt lại) và hoá đơn hằng tháng.
  - Trong giai đoạn giá ra mắt, giá gói ghi "reference price · free at launch" và **Compare plans** ghi "reference
    prices, free at launch".
  - **Your monthly bill** liệt kê từng sản phẩm theo giá tham khảo, rồi giảm giá (nếu có), rồi một dòng **Free at
    launch** với số tiền được miễn ghi dạng số trừ (ví dụ "− $409.50"). **Monthly total** là **$0**.
  - Dashboard hiện cùng hoá đơn đó ở dạng rút gọn, và ô phí gói ghi "reference price, free at launch".
- **Activity**: mọi việc đã xảy ra (đăng nhập, viết bài, đăng bài, duyệt tour, thay đổi tài khoản), có bộ lọc theo
  loại và ngày, và xuất CSV.
- **Add-ons**: đại lý của bạn đã có CRM và Trip planner chưa. Owner có thể yêu cầu một tiện ích bổ sung; Adventure Asia
  trả lời ngay trên trang đó. Khi đã có Trip planner, **Manage the Trip planner** mở phần cài đặt của nó (lead gửi về
  đâu, giao diện, các lead và mức dùng tháng này).
- **Integrations**: trang WordPress, Facebook Page của bạn và, với thành viên cũng làm việc trong CRM, một kết nối
  **Calendar** một chiều tới Google hoặc Microsoft 365.

## 8. Khi có gì đó sai

<!-- learn-tier: staff -->

| Bạn thấy | Sau đó |
|---|---|
| Trang tải lại hoặc yêu cầu đăng nhập lại | Phiên của bạn đã hết; đăng nhập lại |
| **Content studio unavailable** | Studio chưa kiểm được quyền của bạn; thử lại sau một phút |
| Một thẻ báo "Could not load …" | Lúc này chưa đọc được dữ liệu đó; chọn **Retry**. Nếu vẫn lỗi, báo Adventure Asia |
| Viết lại hoặc viết bài bị lỗi | Xem **Billing** (đã hết hạn mức?); sau đó báo Adventure Asia kèm trang, thời điểm và ảnh chụp màn hình |
| "Your plan's AI writing allowance for this month is used up" | Lượt viết lại và bài mới sẽ chờ tới khi hạn mức đặt lại vào tháng sau, hoặc xin Adventure Asia nâng gói từ **Billing** (**Change plan**) |
| "This edit changes a tour fact" | Chỉ được đổi câu chữ; dữ kiện của tour do Adventure Asia cung cấp |
| "Read this piece through once more before it goes live" | Đọc lại bài; nếu đúng, owner chọn **Publish anyway** ở trang **Publish** |
| Đăng bài bị lỗi | Chạy **Test connection** trong **Integrations**; kết nối lại kênh nếu kiểm tra lỗi |
| Một tour đã viết lại không hiện trên trang TripPlanner | Mở tour trong **My Tours**: **Waiting for my approval** nghĩa là chọn **Show on my site**; khung đó ghi rõ lý do khác nếu có. Ngay sau khi duyệt hoặc từ chối, chờ tối đa 30 phút |
| Không có nút **Show on my site** | Bạn là viewer (nhờ owner hoặc editor), hoặc phiên bản chưa sẵn sàng để lên trang |
| Mất điện thoại hoặc ứng dụng xác thực | Báo Adventure Asia; kỹ sư trực đặt lại bước thứ hai |

Thương hiệu đối tác liên hệ người phụ trách của họ ở Adventure Asia. Bên trong Adventure Asia, kỹ sư trực (trong giai
đoạn dev là tech lead) xem **Tenants** và **Content quality** trong CIS admin và theo quy tắc
[ứng phó sự cố](../ops/incident-response.md).

## 9. Lưu ý giai đoạn Dev

<!-- learn-tier: staff -->

- Trên Dev chỉ có tenant giả lập để thử.
- Viết bằng AI (viết lại tour, bài mạng xã hội, bài viết) đi qua cổng AI của Adventure Asia, có hạn mức chi tiêu trên
  Dev. Nếu việc viết lỗi hoặc phải chờ, kỹ sư trực kiểm tra cổng AI
  ([runbook nhà cung cấp AI và báo cáo](ai-providers-and-reports-runbook.vi.md)).
- **Billing** chưa có hoá đơn (trạng thái trống). **Terms** và **Privacy** là bản nháp đang chờ review pháp lý.
- Không còn khoá API của tenant: studio không có trang API, và người dùng chỉ đăng nhập bằng đăng nhập đối tác.

## Nguồn (cho người bảo trì)

<!-- learn-tier: staff -->

Đọc từ AA-Partner `main` ngày 01/11/2026, đọc lại ngày 03/12/2026: `web/app/_kit/local/studio/portalNav.tsx` và
`PortalTopbar.tsx` (menu, menu tài khoản, ngôn ngữ), `web/app/(studio)/portal-access/*`, `web/lib/i18n.ts` (các chuỗi
`join.*`), `api/app/members/mail.py` (e-mail mời), `CONTEXT.md` ("One agency app", "Tenant portal", "Content studio invitations"); AA-CIS-App `CONTEXT.md`
("Tenant membership directory": vai trò studio), `frontend/app/admin/tenants/messages.ts` và
`frontend/app/admin/tenants/_components/members.messages.ts` (Invite member). Quyết định: ADR gốc 0010, 0010a và 0019
(d6: không còn khoá API của tenant). Duyệt nội dung tour (03/12/2026): AA-Partner `web/lib/studio/siteState.ts`,
`_components/SiteState.tsx`, `siteState.messages.ts`, `web/lib/studio/activityLabels.messages.ts`; AA-CIS-App
`api/services/tenant_account.py` (các dòng Activity), `docs/implementation-notes/AA-1372.md`; ADR gốc 0019 d10 (sửa
đổi S303). Giá ra mắt (03/12/2026): AA-Partner `_components/QuoteCard.tsx`, `account.messages.ts` (`BILLING_MESSAGES`,
`QUOTE_MESSAGES`), `dashboard.messages.ts`; AA-CIS-App `docs/implementation-notes/AA-1370.md`. Giá AA:
`web/app/(studio)/portal/aa-prices/page.tsx`. Giữ trang này khớp với [content-studio-runbook.md](content-studio-runbook.md).
