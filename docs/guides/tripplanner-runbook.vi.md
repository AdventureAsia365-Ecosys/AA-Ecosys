---
id: GUIDE-12-tripplanner
title: Runbook TripPlanner
description: TripPlanner hoạt động thế nào trên các trang của chính Adventure Asia và trên trang của từng đại lý đối tác, trang của đại lý hiện tour và giá nào, yêu cầu chuyến đi của khách du lịch đi đâu, nhân sự đại lý và nhân sự Adventure Asia kiểm gì, và làm gì khi có gì đó sai.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [tripplanner-web, tripplanner-lambda]
last_reviewed: 2026-12-03
review_every_days: 90
related: [GUIDE-12, GUIDE-12-content-studio, GUIDE-12-crm, GUIDE-12-cis-admin, GUIDE-04, OPS-04, AA-1020]
lang: vi
translation_of: docs/guides/tripplanner-runbook.md
---

# Runbook TripPlanner

Thuộc bộ [truy cập và vận hành các ứng dụng](app-access-and-operations.vi.md). Đây là bản tiếng Việt của
[tripplanner-runbook.md](tripplanner-runbook.md).

## Có gì mới (03/12/2026)

- **Trang của đại lý chỉ hiện nội dung tour mà đại lý đã duyệt hoặc đã tự sửa.** Nội dung tour do AI viết chỉ lên trang
  của đại lý sau khi đại lý duyệt nó trong Content studio. Bản đại lý tự sửa luôn được hiện. Một tour không có bản nào
  đã duyệt hoặc đã sửa thì không có trên bản đồ lên kế hoạch của đại lý, và trang tour của nó báo "We couldn't find
  that tour". Một lần duyệt hoặc từ chối tới trang trong vòng 30 phút. Xem
  [Tour trên trang của đại lý](#5-tour-trên-trang-của-đại-lý).
- **Các trang của chính Adventure Asia không đổi.** Chúng giữ nội dung tour gốc của Adventure Asia từ Master Content
  của CIS.
- **Giá chỉ để tham khảo.** Trang tour và thẻ ngày của đại lý hiện giá "From … per person" của chính đại lý kèm ghi chú
  "Indicative price; your final price is in <agency>'s quote." Giá cuối cùng luôn nằm trong báo giá của đại lý. Bảng
  giá gói TripPlanner mà đại lý thấy là giá tham khảo: đại lý dùng planner miễn phí khi ra mắt.
- **Trang của đại lý chỉ mang thương hiệu của đại lý.** Không logo Adventure Asia, không màu vàng, không hình núi: màu
  của đại lý (một màu xám xanh trung tính khi đại lý chưa đặt màu) và biểu tượng tab trình duyệt có chữ cái đầu tên
  đại lý.
- **Xem trước tour làm tay.** Người viết nội dung có thể mở một tour làm tay trên TripPlanner trước khi xuất bản, bằng
  đường link xem trước tạo trong CIS.
- **Sửa lỗi bản đồ lên kế hoạch.** Tìm kiếm không có kết quả phù hợp sẽ báo rõ và gợi ý các nút loại hoạt động. Ô số
  ngày giữ nguyên điều bạn gõ và, khi con số nằm ngoài khoảng cho phép (mặc định từ 2 đến 30 ngày, một thiết lập của
  CIS), báo rõ khoảng đó. "Getting there" nêu một sân bay ở quốc gia của điểm dừng đầu
  tiên. Add-on thử nghiệm không bao giờ hiện trên thẻ ngày. Kéo nhanh một điểm dừng bằng cảm ứng sẽ đặt nó đúng chỗ ngón
  tay thả ra. Đường link "Skip to the planner" giúp người dùng bàn phím.
- **Khung chat lên kế hoạch bật hoặc tắt được cho từng đại lý.** Quản trị viên đặt trong CIS admin, Platform › Settings ›
  TripPlanner › "Planning chat on the trip planner", cho một đại lý hoặc cho tất cả. Đại lý đang chạy thử (pilot) không
  có khung chat cho tới khi được bật riêng cho đại lý đó. Khi tắt, planner không hiện tab chat; mọi thứ khác vẫn hoạt
  động như trước.
- **Quyền riêng tư trong khung chat lên kế hoạch.** Số điện thoại, địa chỉ e-mail và số giấy tờ tuỳ thân, hộ chiếu,
  thẻ hoặc tài khoản ngân hàng được xoá khỏi tin nhắn trước khi AI đọc. Khi không xoá gọn được thông tin cá nhân (ví
  dụ tài khoản mạng xã hội hay địa chỉ nhà), khung chat không trả lời tin nhắn đó và đề nghị khách du lịch gửi lại câu
  hỏi mà không kèm các thông tin đó.
- **Report AI content.** Các trang của chính Adventure Asia có đường link **Report AI content** dưới nhãn AI. Trang của
  đại lý không có đường link này.

## 1. Ai dùng

TripPlanner là công cụ lên kế hoạch chuyến đi trên bản đồ. Adventure Asia bán nó cho các đại lý đối tác, và mỗi đại lý
cung cấp nó cho khách du lịch của mình dưới thương hiệu riêng.

| Ai | Làm gì |
|---|---|
| Khách du lịch trên trang của đại lý | Khám phá tour của đại lý, dựng chuyến đi trên bản đồ và gửi nó cho đại lý |
| Khách du lịch trên các trang của chính Adventure Asia | Khám phá toàn bộ danh mục Adventure Asia và lên kế hoạch chuyến đi. Ở đây **Send to an advisor** chỉ là bản demo: không gửi gì đi và không thu thông tin liên hệ |
| Chủ đại lý và biên tập viên | Duyệt nội dung tour trong Content studio, chọn nơi nhận yêu cầu chuyến đi, theo dõi các yêu cầu và mức dùng tháng này |
| Nhân sự Adventure Asia | Thiết lập planner cho đại lý, theo dõi chi phí AI và các thiết lập của planner trong CIS admin |

Khách du lịch không bao giờ đăng nhập. Đăng nhập và **My trips** đã bị gỡ: `/sign-in` và `/trips` hiện trang "not
found".

## 2. Địa chỉ

| Trang | Địa chỉ Dev |
|---|---|
| Trang chủ Adventure Asia | `https://tripplanner.lumiguides.it.com` |
| Bản đồ lên kế hoạch của Adventure Asia | `https://tripplanner.lumiguides.it.com/plan` |
| Điểm đến | `https://tripplanner.lumiguides.it.com/destinations` |
| Bản đồ lên kế hoạch của một đại lý | `https://tripplanner.lumiguides.it.com/<agency>/plan`, hoặc tên miền riêng của đại lý khi đã hoạt động |
| Trang tour của một đại lý | `https://tripplanner.lumiguides.it.com/<agency>/tours/<tour>` |
| Bản xem trước tour làm tay | Đường link người viết nội dung tạo trong CIS (`/preview/tours/...`); link có hạn dùng |

Đại lý tìm địa chỉ chính xác của mình ở mục **Planner address** trên trang Trip planner (mục 7).

## 3. Lấy quyền truy cập

- **Khách du lịch** không cần tài khoản.
- **Một đại lý** có planner khi Adventure Asia thêm add-on TripPlanner vào tài khoản của đại lý và xuất bản trang. Trước
  đó trang Trip planner của đại lý báo "The planner is not published yet. Adventure Asia sets it up with you."
- **Nhân sự đại lý** dùng đăng nhập Content studio hoặc CRM của mình ([runbook Content studio](content-studio-runbook.vi.md),
  [runbook CRM](crm-runbook.vi.md)).

## 4. Trang của Adventure Asia và trang của đại lý

| | Các trang của chính Adventure Asia | Các trang của một đại lý |
|---|---|---|
| Thương hiệu | Adventure Asia | Chỉ tên, màu và biểu tượng của đại lý |
| Tour | Toàn bộ danh mục Adventure Asia | Chỉ các tour của đại lý có bản đã duyệt hoặc đại lý đã sửa |
| Nội dung tour | Nội dung riêng của Adventure Asia (Master Content của CIS) | Bản đại lý đã duyệt hoặc đã sửa |
| Giá | "From … per person" khi Adventure Asia có giá | "From … per person" của chính đại lý, ghi rõ là giá tham khảo |
| Gửi chuyến đi | Thông báo demo "This planner is a demo"; không gửi gì đi | Gửi cho đại lý (mục 6) |
| Ngôn ngữ | Tiếng Anh | Planner mở bằng ngôn ngữ planner của đại lý (tiếng Anh hoặc tiếng Việt) |
| Privacy và Terms | Các trang nháp của Adventure Asia | Các trang nháp riêng của đại lý |

## 5. Tour trên trang của đại lý

1. Mặc định trang của đại lý chỉ hiện nội dung tour do AI viết sau khi đại lý duyệt nó. Trong Content studio, mục
   **My Tours**, đại lý mở một tour đang ở trạng thái **Waiting for my approval** và chọn **Show on my site**
   ([runbook Content studio](content-studio-runbook.vi.md#duyệt-nội-dung-tour-cho-trang-tripplanner)).
2. Bản đại lý tự sửa và các bản đại lý đã duyệt luôn được hiện.
3. Trang làm mới danh sách tour mỗi 30 phút. Sau khi duyệt hoặc từ chối, hãy chờ tối đa 30 phút.
4. Một tour không có bản nào đã duyệt hoặc đã sửa thì không có trên bản đồ lên kế hoạch của đại lý. Trang tour của nó
   báo "We couldn't find that tour".
5. Nội dung mà bước kiểm tra chất lượng của Adventure Asia đang giữ lại không bao giờ lên trang, dù đã duyệt hay chưa.
6. Một tour mà Adventure Asia tạm dừng hoặc ngừng bán cũng rời khỏi trang của đại lý.
7. Theo yêu cầu bằng văn bản của đại lý, quản trị viên có thể tắt bước duyệt cho đại lý đó trong CIS admin
   ([runbook CIS admin](cis-admin-runbook.vi.md)). Khi đó trang của đại lý hiện cả nội dung AI đã qua kiểm tra chất
   lượng.

## 6. Sử dụng hằng ngày (khách du lịch)

### Lên kế hoạch chuyến đi

1. Ở trang chủ, điền **Where to**, **How long** và **Travellers**, rồi **Plan my trip**. Hoặc mở một trang tour và chọn
   **Customise this trip**, **Ask an advisor** hoặc **Make it yours**.
2. Trên bản đồ lên kế hoạch, bấm vào một điểm đánh dấu và **+ Add to trip**. Chuyển qua lại giữa **Map** và **List of
   tours**. Tìm kiếm không có kết quả phù hợp sẽ hiện "No experiences match" kèm các nút loại hoạt động để thử.
3. Dùng **Reorder & send** để sắp xếp ngày và điểm dừng: kéo tay nắm, hoặc dùng phím mũi tên trên tay nắm. Có thể thêm
   ngày phụ và ngày tự do.
4. Mỗi thẻ ngày liệt kê các add-on của Adventure Asia cho các địa điểm trong ngày. Add-on được đánh dấu sẽ đi kèm yêu
   cầu chuyến đi.
5. Chế độ xem chia sẻ in chuyến đi (**Print or save as PDF**) và tạo tệp lịch (**Add to calendar (.ics)**).

### Gửi cho đại lý (chỉ trên trang của đại lý)

1. Mở bảng chuyến đi và chọn **Send to <agency>**.
2. Điền **Full name**, **Email**, số người đi, và tuỳ chọn số điện thoại (có `+` và mã quốc gia), ngày khởi hành, ngân
   sách và lời nhắn.
3. Đánh dấu "<agency> may contact me about this trip." (bắt buộc) và chọn **Send my request**.
4. Trang báo "Sent to <agency>. They will contact you about this trip."

Trên các trang của chính Adventure Asia, cùng nút đó hiện thông báo demo thay vào.

## 7. Nhân sự làm gì

### Chủ đại lý và biên tập viên

- **Duyệt nội dung tour**: mục 5.
- **Trang Trip planner**: trong CRM, **Settings › Add-ons › Trip planner**; với đại lý không có CRM, **Account › Trip
  planner** trong Content studio. Chỉ chủ đại lý thay đổi được thiết lập; agent trong CRM và biên tập viên trong Content studio được xem.
  - **Planner address**: địa chỉ để chia sẻ, và các tên miền riêng của đại lý cùng trạng thái của chúng.
  - **Where leads go**: khi có CRM, yêu cầu tới CRM dưới dạng inquiry mới (biểu mẫu "Trip planner") trên **Pipeline**,
    cột **Inquiry**. Khi CRM không nhận yêu cầu từ planner, chúng đi tới e-mail hoặc webhook của đại lý thay vào. Yêu
    cầu gửi qua e-mail hiện tên đại lý ở người gửi; trả lời thư sẽ tới khách du lịch.
  - **Look and language**: màu thương hiệu và ngôn ngữ planner.
  - **This month**: số phiên AI đã dùng so với hạn mức của gói, và số yêu cầu trong 24 giờ qua và trong tháng này. Khi
    hết phiên AI, khách du lịch mới lên kế hoạch không có AI tới tháng sau, và chuông Content studio của đại lý hiện một
    thông báo.
  - **Leads**: các yêu cầu mới nhất và tình trạng chuyển: **Waiting**, **Retrying**, **Delivered**, **Refused** hoặc
    **Expired**. Mở một yêu cầu đã chuyển ở nơi nó được chuyển tới.
- Giá "From" của đại lý trên planner đến từ CRM của đại lý. Khi đại lý tắt giá, hoặc CRM của đại lý không công bố giá
  trong 6 giờ (một thiết lập của CIS), không có giá nào được hiện.

### Nhân sự Adventure Asia

- **CIS admin › Platform › Apps** có thẻ TripPlanner với chi phí AI hôm nay so với trần ngày và trần theo từng bước. Khi
  không đọc được chi phí, TripPlanner tạm dừng AI và phục vụ planner không có chữ do AI viết.
- **CIS admin › Platform › Settings**, tab **TripPlanner**, chứa các thiết lập của planner (ví dụ ngưỡng phù hợp của
  tìm kiếm, khoảng số ngày và độ cũ tối đa của bảng giá đại lý). Bước duyệt của đại lý là một thiết lập nội dung của
  CIS (mục 5).
- **Xem trước tour làm tay**: trong content workspace của CIS cho một tour làm tay, khung **Preview on TripPlanner**,
  chọn **Make a preview link**. Trang hiện "Preview — not published", không được lập chỉ mục và đường link có hạn dùng.
- Các trang tour trên trang của Adventure Asia được dựng từ Master Content của CIS. Một tour mà Adventure Asia ngừng bán
  sẽ biến mất khỏi danh sách trong vài phút và trang của nó báo "gone".

## 8. Khi có gì đó sai

| Khách du lịch hoặc nhân sự thấy | Sau đó |
|---|---|
| Một tour không có trên trang của đại lý, hoặc trang tour của nó báo "We couldn't find that tour" | Trong Content studio, mục **My Tours**: **Waiting for my approval** nghĩa là chọn **Show on my site**; khung bên nêu mọi lý do khác. Sau một quyết định, hãy chờ tối đa 30 phút |
| Trang của đại lý hiện nội dung mà đại lý chưa duyệt | Kiểm xem bước duyệt có đang tắt cho đại lý đó không (CIS admin › Platform › Settings); nếu không, báo kỹ sư trực |
| "<agency> cannot take requests from the planner right now" | Đại lý không có đường nhận yêu cầu hoạt động: chủ đại lý kiểm **Where leads go** trên trang Trip planner |
| "<agency> has received many requests from the planner today" | Đại lý đã chạm trần yêu cầu trong ngày; trần tính lại theo 24 giờ. Quản trị viên có thể đổi trần trong Platform › Settings |
| "You have sent several requests already" | Khách du lịch chờ một chút rồi gửi lại |
| "We could not confirm this request came from a browser" | Khách du lịch tải lại trang và thử lại |
| Một yêu cầu hiện **Refused** hoặc **Expired** trong **Leads** | Sửa đường nhận qua CRM, e-mail hoặc webhook; yêu cầu đã hết hạn không còn được giữ, nên nhờ khách du lịch gửi lại nếu cần |
| Không có giá "From" trên trang của đại lý | Đại lý đã tắt giá, hoặc CRM của đại lý không công bố bảng giá trong 6 giờ qua |
| "We could not open this trip planner" | Chọn **Try again**; nếu vẫn vậy, báo kỹ sư trực |
| Phần chữ AI hoặc khung chat bị tạm dừng | Đã chạm một trần chi phí hoặc hết hạn mức AI của đại lý, hoặc không đọc được chi phí; lên kế hoạch, bản đồ và gửi đi vẫn hoạt động |
| Một thông báo nói trình duyệt không giữ cookie của bản đồ lên kế hoạch | Cho phép cookie với trang này; không có cookie thì không lưu được thay đổi của chuyến đi |
| Một trang tour của Adventure Asia báo "not found" | Tour có thể đang tạm dừng hoặc không còn bán; kiểm trong CIS admin › **Master Content** |

Khi báo lỗi, ghi lại thời điểm và địa chỉ trang. Trong giai đoạn dev, tech lead là kỹ sư trực. Rollback dành cho kỹ
sư: [rollback TripPlanner Lambda](../ops/runbooks/rollback-tp-lambda.md) và, với web app trên ECS,
[rollback ECS](../ops/runbooks/rollback-ecs.md) (service `aa-tripplanner-dev-web`).

## 9. Lưu ý giai đoạn Dev

- Trang web là bản **xem trước**: công cụ tìm kiếm được yêu cầu không lập chỉ mục, và chân trang ghi "Preview site".
- **Terms** và **Privacy**, của Adventure Asia và của từng đại lý, là bản nháp đang chờ review pháp lý.
- Dữ liệu trên Dev là dữ liệu thử; chưa mời khách du lịch thật.

## Nguồn (cho người bảo trì)

Đọc từ AA-TripPlanner-Web `main` ngày 03/12/2026 (release 0.21.0): `CONTEXT.md` (các mục "Pages", "An agency's own
domain", "The /{slug} path", "Leads, brand and the per-tenant AI cap", "Contracts with other apps"), git log từ
18/11/2026, `frontend/lib/planner.messages.ts`, `lib/advisorDemo.ts`, `components/site/AgencyFromPrice.tsx`,
`components/TenantNotFound.tsx` và các tệp not-found của `app/[tenant]`, `backend/assembly/chat_pii.py`. AA-Partner
`main`: `web/lib/i18nTripPlanner.ts` (trang Trip planner) và `CONTEXT.md` (job `crm_tp_lead_pull`). AA-CIS-App `main`:
`frontend/app/admin/content-workspace/messages.ts` (link xem trước) và `frontend/app/admin/platform/apps/`. Quyết định:
ADR gốc 0019 (bổ sung d10 S303, bước duyệt của đại lý; ghi chú S303, phí gói bằng 0), contract
`catalog.tenant_tour.v1.1`, `docs/implementation-notes/AA-1372.md` ở repo gốc. Giữ trang này khớp với
[tripplanner-runbook.md](tripplanner-runbook.md).
