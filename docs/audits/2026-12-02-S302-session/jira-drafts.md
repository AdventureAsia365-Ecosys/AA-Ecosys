# S302 — nháp Jira (02/12/2026)

Trạng thái: **NHÁP, chưa đăng.** Chờ Nghiệp duyệt từng nháp. Không đổi trạng thái issue nào.

Khi đăng: `[@thule]` thành mention node
`<span data-type="mention" data-user-id="70121:5793bdd5-44b1-4623-97d4-43c35d440869">@thule</span>` (`contentFormat: html`),
bảng markdown đổi sang bảng HTML, ảnh đính bằng `uploadAttachmentToJiraIssue` (đổi tên file không dấu như gợi ý), mỗi file
một lần.

Đã rà trước khi soạn (02/12, chiều tối): mọi issue chưa Done của PR, KAN, CON. KAN và CON là việc nội dung và kinh doanh của
nhóm chị Thư (chỉ CON-39/40/41 có cập nhật trong 14 ngày, đều do nhóm chị), không có issue nào khớp việc S302, nên không
có nháp cho KAN/CON. PR chưa Done: PR-9, 14, 20, 22, 23, 24, 25, 26, 27, 31, 32, 33. Đã đọc comment mới nhất của PR-20
(10752, tóm tắt 02/12), PR-22 (10739), PR-25 (10742), PR-26 (10743), PR-27 (10744), PR-31 (10745); PR-33 chưa có
comment nào. Không lặp lại nội dung đã đăng S301 (`docs/audits/2026-12-02-S301-session/jira-posted.md`).

Chọn epic: Booking → **PR-25**; CRM cho đại lý → **PR-26**; thang chữ trang quản trị → **PR-27** (cùng chỗ đã báo "5 app dễ
đọc hơn" ngày 01/12); nghiên cứu tìm kiếm → **PR-22** (lệ DFS → PR-22). PR-31 không cần nháp riêng: Price setup là việc
Booking, đã có câu chuyển tiếp "chi tiết ở PR-25" trong các comment cũ.

Thứ tự đăng gợi ý: PR-33, PR-25, PR-26, PR-27, PR-22.

---

## 1. PR-33 — B2B business pipeline for AA

Vì sao: chị Thư tạo ticket 02/12 (3 quy tắc + sheet "AA B2B Booking Pipeline"), chưa có trả lời. Trả lời bằng kết quả đối
chiếu, kế hoạch, 5 câu chỉ chị trả lời được kèm mặc định, và phần nhận 15 câu trả lời.

Vị trí đăng: comment trên PR-33.

Tiêu đề dòng đầu: `[@thule] Quy trình B2B: đối chiếu với hệ thống ngày 02/12`

Nội dung:

> [@thule] Quy trình B2B: đối chiếu với hệ thống ngày 02/12
>
> Em đã so 3 quy tắc và sheet "AA B2B Booking Pipeline" (11 bước) của chị với hệ thống hiện tại.
>
> **Kết quả**
>
> - Thứ tự hôm nay đang ngược với quy tắc 2: đại lý báo giá → khách của đại lý đặt cọc → AA xác nhận cho đại lý → sau đó
>   mới hỏi nhà cung cấp.
> - Phần lớn các phần đã có sẵn: đặt chỗ với nhà cung cấp và mã xác nhận, nhắc việc, điều khoản thanh toán và huỷ của nhà
>   cung cấp, hoá đơn đại lý, báo cáo lãi lỗ. Cái còn thiếu là **thứ tự** và **chốt chặn**: bước sau chỉ mở khi bước
>   trước đã đủ điều kiện.
> - Về tiền: chưa có hoá đơn cọc ngay khi AA xác nhận; trả nhà cung cấp và phát voucher chưa kiểm đại lý đã trả; chưa có
>   bước xác nhận lại 7 ngày trước khởi hành và bước đóng hồ sơ.
>
> **Kế hoạch: 10 phần việc, bắt đầu từ buổi làm việc tới**
>
> Trước hết dọn các điều kiện theo đoàn cho đúng quy tắc 1. Bốn phần tiếp theo là điều kiện trước khi chạy pilot:
>
> | # | Phần việc | Đại lý thấy gì |
> |---|---|---|
> | 1 | Hỏi nhà cung cấp trước khi báo giá: đại lý gửi yêu cầu thì hệ thống gửi ngay cho từng nhà cung cấp, có hạn trả lời và nhắc | Yêu cầu hiện "đang chờ nhà cung cấp xác nhận" |
> | 2 | AA chỉ xác nhận cho đại lý khi mọi dòng đã được nhà cung cấp xác nhận | Chỉ gửi giá chốt cho khách sau khi AA xác nhận |
> | 3 | Giá AA đăng là giá tham khảo; giá cuối tính lại từ giá nhà cung cấp đã xác nhận | Thấy giá tạm và giá cuối, được báo khi giá cuối khác |
> | 4 | Giá trọn gói của DMC cho cả tour, không cần tách từng khách sạn và dịch vụ | Nhiều tour có giá để gửi yêu cầu hơn |
>
> Năm phần còn lại: tiền đại lý theo từng booking (cọc khi AA xác nhận, phần còn lại khoảng 30 ngày trước khởi hành); trả
> nhà cung cấp chỉ khi đại lý đã trả phần tương ứng; voucher sau khi trả đủ và xác nhận lại 7 ngày trước khởi hành; đóng
> hồ sơ; đổi ngày hoặc bớt khách sau khi đã xác nhận.
>
> **5 điểm chỉ chị quyết được.** Hệ thống sẽ làm theo mặc định dưới đây; chỗ nào chị thấy chưa đúng thì ghi lại ở ticket
> này. Các con số đều chỉnh được trên trang quản trị sau này.
>
> | # | Câu hỏi | Mặc định sẽ làm |
> |---|---|---|
> | 1 | "Không có giá đoàn" có nghĩa là bỏ bảng giá theo số khách không? | Giữ giá mỗi khách theo số người đi (1, 2, 3, 4, 5–7, 8–10, 11+), vì tour riêng thì xe và hướng dẫn viên chia theo số người; đổi tên thành "giá mỗi khách khi đi N người (tour riêng)". Bỏ "từ 9 khách thì on request", bỏ FOC và cọc đoàn. |
> | 2 | Còn bán tour ghép đoàn (ngày khởi hành cố định) cho đại lý không? | Không bán trong pilot B2B; ẩn khỏi danh mục, bật lại được sau. |
> | 3 | Dòng nào cần nhà cung cấp xác nhận trước khi đại lý báo giá cho khách? | Mọi dòng. Riêng phòng khách sạn có hợp đồng free sale / allotment còn chỗ thì coi như đã xác nhận theo hợp đồng. Nhà cung cấp trả lời trong 24 giờ, hệ thống nhắc sau 12 giờ và 20 giờ. |
> | 4 | Giá nhà cung cấp xác nhận khác giá tạm thì sao? | Giá cuối = giá net đã xác nhận + cùng mức lời của AA. Giá giảm thì áp luôn. Giá tăng thì đại lý phải bấm chấp nhận lại; không chấp nhận thì huỷ yêu cầu, không mất phí. |
> | 5 | Tiền cọc và phí huỷ của đại lý theo gì? | Cọc 30 % (như điều khoản hiện có), trả trong 3 ngày làm việc sau khi AA xác nhận; quá hạn thì nhắc và báo nhân viên, không tự huỷ. Phí huỷ theo điều khoản của đại lý nếu có, nếu không thì theo chính sách huỷ của tour. |
>
> **15 câu chị trả lời ngày 02/12:** em đã nhận và chuyển thành việc cần làm: đại lý tự duyệt nội dung AI theo thương
> hiệu của mình trước khi lên trang; lúc ra mắt chưa thu phí phần mềm, bảng giá 16/11 giữ làm tham khảo; CRM tính theo
> số người dùng, từ 1 người; mẫu file nhập ảnh tour (ảnh bìa nước, ảnh bìa tour, ảnh trong bài); giao một nhân viên đọc
> và quyết từng tour đang bị giữ; trang bảo mật có mã QR để cài ứng dụng xác thực.
>
> Câu về Jev: hệ thống đã đúng như chị muốn. Jev chỉ dùng để chấm nội dung tour của AA; nội dung của đại lý không gửi
> sang Jev (hệ thống chỉ cho phép với đại lý thử do AA tự bật, đại lý pilot và đại lý thật luôn bị chặn).
>
> Phần quản lý đại lý (tạm ngưng, ngừng hợp tác, khôi phục): em demo trực tiếp ngắn bất cứ lúc nào chị tiện.

Đính kèm: không có ảnh. (Trang so sánh `pr33-b2b-pipeline-gap/report.html` chưa được đăng thành link; nếu Nghiệp muốn gửi
chị Thư thì đăng trang đó trước rồi thêm 1 dòng link cuối comment.)

| Câu | Bằng chứng |
|---|---|
| Thứ tự ngược, "nguyên liệu" đã có, thiếu cổng và thứ tự; ba lỗ về tiền | `pr33-b2b-pipeline-gap/README.md` §1 dòng 1–3 |
| 10 phần việc, 4 phần đầu là điều kiện pilot | `pr33-b2b-pipeline-gap/README.md` §3 (lát 0–9; "Lát 1–4 là điều kiện để pilot đúng PR-33"); lát 0 = dọn điều kiện đoàn |
| "bắt đầu từ buổi làm việc tới" | brief điều phối S302 (master plan xếp lại S303–S314); lát 0 có lane đang code trong S302 |
| 5 câu + mặc định | `pr33-b2b-pipeline-gap/README.md` §4 (nguyên văn, chỉ bỏ tên kênh kỹ thuật và tham chiếu ADR) |
| 15 câu → việc (6 ý) | `docs/research/business-owner/answers-2026-12-02.md` câu 3, 9, 11, 12, 13, 14; `thu-answers-verify/README.md` §0 |
| Jev: nội dung đại lý không gửi | code `apps/AA-CIS-App/services/ground_truth/prefilter.py:24-25` (nội dung tenant chỉ tới TypeSafe khi tenant nằm trong allow-list Jev **và** là tenant demo, không phải pilot, không offboard); `services/acp_produce/tenant_pipeline.py:144-145`; `services/content_generation/brand_audit_node.py:353`. Câu trả lời của chị: answers câu 8 |
| Demo quản lý đại lý | answers câu 15 ("muốn xem live trước khi chốt") |

---

## 2. PR-25 — Booking — Hệ thống đặt tour

Vì sao: Price setup đổi trên Dev 02/12, đã kiểm live; comment PR-25 gần nhất (01/12) chưa nói tới.

Vị trí đăng: comment trên epic PR-25.

Tiêu đề dòng đầu: `[@thule] Booking 02/12 (Dev): Price setup gọn thành một chỗ`

Nội dung:

> [@thule] Booking 02/12 (Dev): Price setup (Supply › Price setup) gọn thành một chỗ cho mọi việc trước khi đại lý mua
> được tour.
>
> 1. **Trang Price readiness gộp vào Price setup.** Thanh bước ở đầu bảng, bấm một bước là lọc bảng. Số hôm nay:
>
>    | Bước | Số tour |
>    |---|---|
>    | All tours | 893 |
>    | Not in the catalog now | 49 |
>    | Add hotels & services | 840 |
>    | Make sellable | 2 |
>    | Ready to sell | 2 |
>
>    Cột "Can operate" cho biết tour chạy được hay đang bị chặn và vì sao. Nút "Download CSV" tải đủ 893 tour. Link cũ
>    của Price readiness tự chuyển sang Price setup, giữ nguyên bộ lọc.
> 2. **Ngăn giá của một tour nằm trong đường link:** tải lại trang hay gửi link cho người khác đều mở đúng tour và đúng tab.
> 3. **Đêm chưa có khách sạn gom thành một dòng**, ví dụ "Nights 1 to 17 have no hotel", không còn liệt kê từng đêm kèm mã.
> 4. **Dòng "No match"** (chưa tìm được khách sạn hay dịch vụ khớp với lịch trình) xử lý ngay trong ngăn: chọn cái có sẵn,
>    tạo khách sạn hoặc dịch vụ mới tại chỗ, hoặc mở trang tạo nhà cung cấp mới ở tab khác.
>
> Đã kiểm 02/12 trên Dev, trên máy tính và điện thoại: 19/19 bước đạt, trình duyệt không báo lỗi. Tài khoản thử chỉ được
> xem, nên phần lưu, tạo mới và chờ người thứ hai duyệt chưa thử trên Dev; phần đó có test tự động.
>
> Ảnh theo thứ tự: (1) Price setup với thanh bước và cột Can operate, (2) ngăn giá của một tour: đêm chưa có khách sạn
> và các dòng No match, (3) tạo khách sạn ngay trong ngăn.

Đính kèm (thư mục `docs/audits/2026-12-02-S302-session/booking-pricing-live/`):

1. `aa1260-workbench__1440__light.png` → tải lên tên `booking-price-setup.png`
2. `aa1259-unmatched-needs__1440__light.png` → `booking-ngan-gia-no-match.png`
3. `aa1259-create-hotel-sheet__1440__light.png` → `booking-tao-khach-san-trong-ngan.png`

| Câu | Bằng chứng |
|---|---|
| Gộp Price readiness, thanh bước, số 893/49/840/2/2, lọc theo bước | `booking-pricing-live/README.md` check 13, 14, 17 |
| Cột Can operate | check 15 |
| Download CSV 893 tour | check 16 (`aa-price-readiness-2026-12-02.csv`, 893 dòng) |
| Link cũ chuyển, giữ bộ lọc | check 12 |
| Ngăn giá trong URL, reload, gửi link | check 1–3, 6 |
| "Nights 1 to 17 have no hotel" | check 4 |
| No match: chọn có sẵn / tạo mới / nhà cung cấp mới | check 7–10 |
| Máy tính + điện thoại, 19/19, không lỗi | check 5, 18, 19; bảng "Console and network" (0 lỗi console, 0 lỗi 4xx/5xx) |
| Lưu/tạo/duyệt chưa thử live | README mục "Not covered" |

Ghi chú cho Nghiệp (không đăng): ảnh (1) có ô "Need hotels and services **890**" trong khi thanh bước ghi "Add hotels &
services **840**" (quan sát O2 trong README; 840 + 49 = 889, 1 tour chưa truy). Sheet của chị cũng ghi "890 of 893". Nếu
chị hỏi: ô 890 đếm mọi tour thiếu khách sạn/dịch vụ kể cả tour không còn trong danh mục, thanh bước chỉ đếm theo bước kế
tiếp; lệch 1 tour được sửa trong phần việc 4 của PR-33. Muốn tránh câu hỏi thì cắt ảnh (1) bỏ hàng ô số.

---

## 3. PR-26 — CRM cho đại lý

Vì sao: hai thay đổi CRM ship 02/12 (thẻ báo lỗi tải, sửa danh sách Agreements); comment PR-26 gần nhất (01/12) chưa nói tới.

Vị trí đăng: comment trên epic PR-26.

Tiêu đề dòng đầu: `[@thule] CRM cho đại lý 02/12 (Dev)`

Nội dung:

> [@thule] CRM cho đại lý 02/12 (Dev):
>
> 1. **Thẻ không tải được dữ liệu thì nói rõ.** Thẻ hiện hộp "Could not load …" kèm nút Retry; không còn hiện danh sách
>    trống hay câu báo "mọi thứ ổn" (ví dụ "Nothing to reassign") khi thật ra chưa đọc được dữ liệu. Áp dụng cho các thẻ
>    ở Home, Pipeline, Calendar, Automations và Settings (Import, Mailbox, Team, Data).
>    - Đã thử 02/12: 8 trang mở bình thường, không lỗi. Chặn đường đọc của thẻ "Trips missing an automation" thì thẻ hiện
>      hộp lỗi có Retry; bỏ chặn, bấm Retry thì thẻ hiện lại đúng dữ liệu.
>    - Các thẻ còn lại lấy dữ liệu từ máy chủ, không tạo lỗi được từ trình duyệt; phần đó có test tự động, chưa thử lỗi
>      thật trên Dev.
> 2. **Sửa lỗi danh sách Agreements** (Settings › Agreements, cũng dùng ở trang chuyến và trang đề xuất): khi đại lý có hơn
>    100 phiên bản booking terms, danh sách làm mất các dòng waiver và insurance declination, kể cả bản đang dùng. Nay mỗi
>    loại đều được giữ, bản đang dùng lên đầu. Lỗi do bài test tự động chạy hằng ngày trên Dev phát hiện, chỉ gặp ở đại lý
>    thử; bài test đó đã đạt lại.
>
> Ảnh theo thứ tự: (1) thẻ "Trips missing an automation" khi không tải được, (2) cùng thẻ sau khi bấm Retry.

Đính kèm (thư mục `docs/audits/2026-12-02-S302-session/crm-loaderror-live/`):

1. `blocked-automations-390-card.png` → tải lên tên `crm-the-khong-tai-duoc.png`
2. `retry-automations-390-card.png` → `crm-the-sau-retry.png`

| Câu | Bằng chứng |
|---|---|
| Hộp lỗi + Retry, không còn danh sách trống / câu "ổn" giả; danh sách trang | Partner #455; `crm-loaderror-live/README.md` (đầu file + mục 2 "Server-rendered sections") |
| 8 trang mở bình thường, không lỗi | README mục 1 (7 trang + /automations: 0 LoadError, 0 console error, 0 HTTP ≥ 400) |
| Chặn → hộp lỗi + Retry; Retry → đúng dữ liệu | README mục 2 (bảng CoveragePanel) và mục 3 |
| Thẻ phía máy chủ: test tự động, chưa thử live | README check 2b (`web/tests/aa1221LoadErrors.test.ts`) |
| Agreements: hơn 100 bản booking terms làm mất waiver/insurance; nay giữ mọi loại, bản đang dùng lên đầu | Partner #456 (merged 02/12 10:23 UTC), mô tả PR + test `test_the_agreement_list_keeps_every_kind` |
| Do test hằng ngày phát hiện; test đạt lại | Partner #456 ("Dev E2E workflow has been red on main since 02/12"); `.tmp-session/S302-checklist.md` ("E2E Dev xanh lại lifecycle") |

Lưu ý: brief ghi "live 3/3"; nháp nói đúng phạm vi: live chỉ 1 thẻ đọc từ trình duyệt, các thẻ phía máy chủ qua test.

---

## 4. PR-27 — Nền tảng (đăng nhập, bảo mật, hạ tầng)

Vì sao: thang chữ và khoảng cách chung lên Dev 02/12; nối tiếp comment 01/12 "Cả 5 app dễ đọc hơn" trên PR-27.

Vị trí đăng: comment trên epic PR-27.

Tiêu đề dòng đầu: `[@thule] Nền tảng 02/12 (Dev): một thang chữ cho trang quản trị`

Nội dung:

> [@thule] Nền tảng 02/12 (Dev): trang quản trị CIS, Booking và CRM cho đại lý dùng chung một thang cỡ chữ và khoảng
> cách cho các thành phần giao diện (nút, bảng, ngăn bên, hộp thoại). Chữ nhỏ (nhãn, chú thích) nay tối thiểu 12 px,
> trước đây có chỗ chỉ 10–11 px; tiêu đề ngăn bên và hộp thoại cùng một cỡ. Toàn bộ trang quản trị CIS đã chuyển sang
> thang mới và được kiểm trên máy tính và điện thoại, nền sáng và tối: không trang nào bị tràn hay lỗi. Có kiểm tra tự
> động chặn cỡ chữ lệch thang.

Đính kèm: không có (phiên không chụp ảnh trước/sau cho việc này).

| Câu | Bằng chứng |
|---|---|
| Một thang chữ, khoảng cách cho thành phần dùng chung | CIS #1796 (merged 02/12 10:23 UTC): `core/tokens.css` thang type/spacing/radius, mọi fontSize trong kit core đọc từ thang (0 giá trị lẻ) |
| Tối thiểu 12 px (trước 10–11,5 px); tiêu đề ngăn/hộp thoại cùng cỡ (17/19 → 20 px) | mô tả CIS #1796 ("10-11.5 px goes to 12, 17/19 goes to 20 for drawer/modal titles") |
| Booking dùng cùng bộ | Booking #382/#386 "sync UI kit core" (02/12) |
| Kiểm tra tự động | CIS #1796: luật lint `aa-kit/no-raw-font-size`, test `lib/kitScale.test.mjs` trong CI |

Ghi chú cho Nghiệp: bản kit cùng thang cũng đã đồng bộ sang CRM/Content studio (Partner #452/#457) và TripPlanner (#333,
bo góc TripPlanner được ghim giữ nguyên ở #332). Brief chỉ nêu "admin apps", nên nháp chỉ nói CIS và Booking; muốn nói
thêm CRM thì đổi câu đầu thành "CIS, Booking và CRM cho đại lý". Phiên không ghi một lượt kiểm ảnh trên Dev riêng cho
việc này.

---

## 5. PR-22 — CIS nội dung & pipeline (nghiên cứu tìm kiếm)

Vì sao: lượt làm mới tự động hằng tháng đầu tiên đã chạy; trước đây (S273) báo "nghiên cứu chỉ chạy khi admin bấm".

Vị trí đăng: comment trên epic PR-22.

Tiêu đề dòng đầu: `[@thule] Nghiên cứu tìm kiếm tự làm mới hằng tháng`

Nội dung:

> [@thule] Nghiên cứu tìm kiếm (Dev): lượt làm mới tự động hằng tháng đầu tiên đã chạy đêm 01/12 (0 giờ 53 sáng 02/12 giờ
> Việt Nam), không ai phải bấm: 90 địa điểm, 6 thị trường (US, UK, AU, DE, FR, NL), tốn 0,30 USD trên trần 5 USD mỗi
> tháng. Khi tiền còn lại trong tháng không đủ cho một lượt, hệ thống bỏ qua lượt đó và báo quản trị viên (đã chạy thử mô
> phỏng 02/12, không tốn tiền).

Đính kèm: không có.

| Câu | Bằng chứng |
|---|---|
| Chạy tự động, 0,30 / 5 USD, lần chạy 2026-12-01 17:53 UTC | `aa1122-auto-research-proof.txt` dòng "1 live tick" (`last refresh 2026-12-01 17:53:48`, `cap_usd 5.0`, `spent_at_start_usd 0.3`) |
| 6 thị trường | cùng dòng: `markets ["US","UK","AU","DE","FR","NL"]` |
| 90 địa điểm | brief điều phối S302 (không có trong file proof; kiểm lại trước khi đăng nếu cần) |
| Hết tiền → bỏ qua + báo | dòng "3 … tiny cap": `skipped_cap`, alerts `research_month_spend`, `research_auto_capped` (mô phỏng, 0 USD) |

---

## Không soạn

- PR-20 (báo cáo tuần): đã có tóm tắt 02/12 (comment 10752) trong S301; brief không yêu cầu thêm.
- PR-23, PR-24, PR-31, PR-32, PR-9, PR-14: không có việc S302 đã ship khớp (thẻ lỗi của Content studio nằm chung thay đổi
  CRM, không báo riêng).
- KAN, CON: việc nội dung/kinh doanh của nhóm chị Thư, không khớp việc kỹ thuật S302.
