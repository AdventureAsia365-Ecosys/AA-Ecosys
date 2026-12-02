# S301 — nháp Jira (02/12/2026)

Trạng thái: **NHÁP, chưa đăng.** Chờ Nghiệp duyệt từng nháp. Khi đăng: `@thule` thành mention node
(`contentFormat: html`), bảng markdown đổi sang bảng HTML, ảnh đính bằng `uploadAttachmentToJiraIssue`.

Đã rà trước khi soạn (02/12, sáng): các issue PR chưa Done (PR-6, 9, 13, 14, 17, 18, 20, 22, 23, 24, 25, 26, 27, 31,
32) và comment mới nhất của PR-20, 22, 24, 25, 26, 27, 31, 32. Các comment 01/12 (chặn nước, giá tay thử, thẻ chuyến,
tìm kiếm TripPlanner, tương phản, bảng nhập giá) và comment USD-only ngày 28/11 trên PR-31 **không lặp lại** ở đây.
PR-32 chưa có comment nào.

Mục đánh dấu **CẦN KIỂM** = chưa có bằng chứng live trọn vòng trong phiên; kiểm xong mới đăng, hoặc bỏ câu đó.

---

## PR-25 — Booking — Hệ thống đặt tour (trip case, báo giá, thanh toán)

Vị trí đăng: comment trên epic PR-25.

Nội dung:

> [@thule] Booking 02/12 (Dev):
>
> - **Chọn nhà cung cấp không còn ra danh sách trống**: nhập hoạt động (Add-ons › Import activities) và thêm chi phí
>   chung cho một chuyến khởi hành (Finance › Departure costs) đều hiện đủ nhà cung cấp và dịch vụ.
> - **Hỏi lại trước các thao tác không quay lại được**: xuất hoá đơn cho đại lý, xoá một dòng hoá đơn, chấp nhận một dòng
>   "on request" ở bàn B2B, ngừng bán hoặc đưa add-on về nháp. Hộp xác nhận ghi rõ đối tượng và số tiền (ví dụ
>   "Issue tour settlement to … Total 877.69 USD"); bấm Cancel thì không có gì được ghi. Xuất hoá đơn đại lý vẫn chỉ
>   cho tiền tệ đang bật (USD). Bản nháp đề xuất đã đóng băng và bản đã duyệt hiện dòng "đã khoá", không sửa được.
> - **Tour có bản giá nhập tay đã công bố được tính là có giá**: công cụ giá không còn đòi "Add hotels & services" cho
>   tour đó, bước kế tiếp là "Make sellable".
> - **Bảng giá thật chị gửi (Bhutan Honeymoon 7 ngày)** đã nhập và công bố thành bản giá v1, áp dụng 20/01–31/03/2027:
>
>   | Cỡ đoàn | Giá mỗi khách (USD) |
>   |---|---|
>   | 2 khách | 2.190 |
>   | 4 khách | 1.770 |
>   | 5–7 khách | 1.745 |
>   | 8 khách | 1.550 |
>
>   Tour chưa bật mở bán. Bảng giá chưa có đoàn 1 hoặc 3 khách, phụ thu phòng đơn và giá trẻ em.
> - **Nhà cung cấp cho tour cũ**: tạo 55 hồ sơ nhà cung cấp theo tên provider trong sheet tour (đang chờ kích hoạt, chưa
>   bán, chưa có tài khoản ngân hàng) và nối 854/917 tour với nhà cung cấp. 64 tour chưa nối có lý do: 46 tour không ghi
>   provider trong file Excel, 18 tour là tour của chính Adventure Asia.
> - **Audit log dễ đọc**: ghi tên người và tên hồ sơ thay cho mã, giờ theo giờ địa phương, thay đổi có nhãn (ví dụ
>   "Status To approve → To pay").
> - **Đối chiếu màn hình Figma**: bảng đối chiếu đúng lại với app (120 khung: 92 đang dùng, 28 đã bỏ có ghi lý do); các
>   đường dẫn cũ tự chuyển về trang mới.
> - **Ô chọn tiền tệ bán chỉ còn USD** ở các màn hình Booking, theo cài đặt chung đã báo ngày 28/11; giá trị cũ bằng VND
>   vẫn giữ và được đánh dấu "Not enabled" (bản nháp hoá đơn VND không xuất được).
>
> Ảnh theo thứ tự: (1) hộp xác nhận xuất hoá đơn đại lý, (2) danh sách nhà cung cấp khi nhập hoạt động, (3) audit log.

attachments: `verify-booking/aa1216-issue-invoice-1440-light.png`, `verify-booking/aa1214-import-activities-supplier-1440-light.png`,
`verify-3/1226-audit-supplier_bill-1440.webp` (đổi tên không dấu khi tải lên)

| Câu | Bằng chứng |
|---|---|
| Chọn NCC hết trống | `verify-booking/README.md` (02/12, Booking `924d3022`): 3 picker PASS, 200, 5/12/10 mục |
| Hỏi lại trước thao tác + khoá nháp đóng băng | `verify-booking/README.md`: 5 thao tác PASS, TC-000008 V2 và TC-000041 V1 0 ô sửa được. Retire add-on **nháp** chưa kiểm live (Dev không có add-on nháp) → câu "ngừng bán" chỉ dựa trên add-on đã công bố |
| Xuất hoá đơn chỉ USD | `verify-4/README.md` (AA-1219): bản nháp hoá đơn VND có nút Issue bị khoá, ô "Drafts to issue" ghi "2 more in a currency that is not enabled" |
| Tour giá tay → "Make sellable" | Đọc live 02/12 (API price-workbench, tour Bhutan): `status=hand_priced`, `next_step=make_sellable`, `sellable=false` (Linear AA-1256) |
| Bhutan v1 công bố | Nháp 08:14 ICT, gửi duyệt 08:22 ICT, tech lead duyệt (ảnh tab Versions: "v1 2027 workbook import · Published", toast "Published: the tour's prices are updated") |
| Thiếu 1/3 khách, phòng đơn, trẻ em | Sheet "Nghiep's open asks to Thu", dòng 11 (02/12) |
| 55 NCC, 854/917, 64 còn lại | `l22-suppliers/README.md` + sheet dòng 17 (02/12) |
| Audit log | `verify-3/README.md` mục 5: 0 UUID, 0 ISO, 0 khoá thô, 1440 + 390 PASS |
| Figma | `verify-2/README.md` mục 1: 120 dòng, 92 live, 28 retired, redirect 307 PASS |
| Tiền tệ USD | `verify-4/README.md`: 8 ô bán ở Booking chỉ USD. Ô tiền tệ **chi phí net (phía NCC)** trong máy tính giá vẫn có BTN/EUR/VND → câu đã sửa thành "tiền tệ bán" |

---

## PR-31 — Price system (tuỳ chọn, ngắn)

Vị trí đăng: comment trên PR-31 (nơi chị gửi bảng giá). Chỉ đăng nếu câu Bhutan trên PR-25 đã kiểm xong.

Nội dung:

> [@thule] Bảng giá Bhutan Honeymoon 7 ngày chị gửi ở ticket này đã nhập vào Booking (bản giá v1, 20/01–31/03/2027,
> chưa bật mở bán). Chi tiết ở PR-25.

attachments: —

| Câu | Bằng chứng |
|---|---|
| Nhập v1 | Như dòng Bhutan của PR-25 (Published) |

---

## PR-26 — CRM cho đại lý — quản lý khách của travel agency (sản phẩm hoàn chỉnh)

Vị trí đăng: comment trên epic PR-26.

Nội dung:

> [@thule] CRM cho đại lý và Content studio 02/12 (Dev):
>
> - **Hỏi lại trước thao tác về tiền, pháp lý, đăng bài và xoá**: duyệt hoặc từ chối hoàn tiền, duyệt hoặc huỷ hoa hồng
>   đối tác, thu hồi liên kết đối tác, xoá hoặc đổi vai trò thành viên, yêu cầu viết lại tour, đăng bài, và hai nút
>   "Put back online" / "Move to draft" trong chuông thông báo của Content studio. Hộp xác nhận ghi rõ đối tượng và số
>   tiền (ví dụ "Approve the 540.00 USD refund?"); bấm Cancel thì không có gì được gửi.
> - **Thêm mối quan hệ giữa hai khách** (ví dụ "Friend") chạy lại bình thường, hồ sơ bên kia tự hiện chiều ngược lại.
> - **Trang "Please wait a moment"** có thương hiệu thay cho dòng chữ kỹ thuật khi có quá nhiều truy cập trong thời gian
>   ngắn; trang tự tải lại sau 60 giây.
> - **Màn hình nhân viên** gọi chuyến theo tên tour và ngày, không còn mã.
> - **Ô chọn tiền tệ chỉ còn USD**, theo cài đặt chung đã báo ngày 28/11.
>
> Ảnh theo thứ tự: (1) hộp xác nhận trong chuông thông báo, (2) thêm mối quan hệ, (3) trang "Please wait a moment".

attachments: `verify-3/1218-bell-confirm-put-back-online-studio-0.webp`, `verify-2/aa1222-02-added-panel.webp`,
`l1222/edge-429-1440-light.png` (ảnh (3) là bản dựng local; bản live ở `verify-2` `aa1222-waf-429-body-1440-light.webp` nếu đã lưu)

| Câu | Bằng chứng |
|---|---|
| Hỏi lại trước thao tác | `verify-2/README.md` mục 3 (9 thao tác PASS, Cancel không gửi gì) + `verify-3/README.md` mục 2 (chuông: cả hai nút PASS). Xoá đối tác, ngắt hộp thư, công bố thoả thuận, gỡ legal hold: Dev không có dữ liệu → không nêu trong comment |
| Thêm mối quan hệ | `verify-2/README.md` mục 2: thêm, chiều ngược, gỡ lại đều PASS |
| Trang 429 | `verify-2/README.md` mục 2: đọc cấu hình tường lửa + nội dung trang PASS. Không thử dồn tải thật → câu chỉ nói trang hiện ra khi bị chặn, không nói "đã thử" |
| Tên chuyến theo tour + ngày | `verify-4/README.md` (AA-1220): ops board + release gọi chuyến theo tour và ngày PASS |
| Tiền tệ USD | `verify-4/README.md`: hoá đơn gõ tay, phí visa, AA prices, thêm mục AA, hoa hồng đối tác chỉ USD PASS |

---

## PR-24 — TripPlanner — Lên lịch trình trên bản đồ (khách B2C)

Vị trí đăng: comment trên epic PR-24.

Nội dung:

> [@thule] TripPlanner 02/12 (Dev):
>
> - **Tour thử của nhóm kỹ thuật không bao giờ hiện cho khách**: trang chủ, trang điểm đến, danh mục 844 tour, 21 nước và
>   sitemap đều không có tên tour thử.
> - **"Getting there" tính từ điểm dừng đầu tiên của tour** (tour Huế không còn ghi Siem Reap).
> - **Số ngày gõ tay được** (gõ 12 giữ 12). Khoảng cho phép 2–30 ngày chỉnh được trong CIS admin (Platform › Settings ›
>   TripPlanner), có lịch sử thay đổi; gõ ngoài khoảng thì app đưa về 2 hoặc 30 và ghi "Choose 2–30 days."
> - **Trang của đại lý không còn dấu Adventure Asia hay màu vàng AA**: biểu tượng trên tab và màu nhấn theo đại lý (đại lý
>   chưa chọn màu thì dùng màu trung tính), cả nền sáng và tối, kể cả trang Privacy và trang 404. Trang của Adventure
>   Asia giữ màu vàng và logo.
>
> Ảnh theo thứ tự: (1) ô số ngày gõ 12, (2) cài đặt 2–30 ngày trong CIS admin, (3) trang lên lịch của một đại lý.

attachments: `verify-3/1223-plan-days-12-1440.webp`, `verify-3/1223-cis-settings-planner-days.webp`, `verify-3/1224-agency-plan-light.webp`

| Câu | Bằng chứng |
|---|---|
| Tour thử không hiện | `verify-3/README.md` mục 3: home/destinations 1440 + 390, browse 844/844, 21 nước, sitemap 860 URL, 0 tên tour thử. Lưu ý: trước thay đổi cũng đã 0 → chứng minh luật giữ, không chứng minh sự thay đổi |
| "Getting there" Huế | `verify-3/1223-plan/` (orchestrator chạy script lane, 1 guest trip Dev): "Fly into Hue (Phu Bai)" PASS |
| Số ngày + khoảng 2–30 | `verify-3/README.md` mục 3: PASS (gõ 12, 45 → 30, 1 → 2, setting mặc định) |
| Trang đại lý | `verify-3/README.md` mục 4: 3 trang đại lý × sáng/tối PASS; trang AA giữ vàng PASS |

---

## PR-22 — CIS — Nội dung & pipeline (Master content, đăng bài, ảnh)

Vị trí đăng: comment trên epic PR-22.

Nội dung:

> [@thule] CIS nội dung 02/12 (Dev):
>
> - **Chất lượng bài blog cho đại lý**, đo lại trên cùng bộ 12 bài mẫu cố định:
>
>   | Chỉ số | Trước | Lượt đo 02/12 | Mục tiêu |
>   |---|---|---|---|
>   | Bài đạt ngay lần viết đầu | 25 % (01/12) | 33 % | ≥ 30 % |
>   | Câu nguồn không có, trung bình mỗi bài | 4,83 | 1,08 | giảm |
>
>   Lần đầu đạt mục tiêu bài đạt ngay. Nhóm đọc (hai người đọc độc lập cho mỗi bài) chấm cả 12 bài: **0 bài lộ chữ
>   nội bộ, 0 bài hứa điều nguồn tour không có** (lần đo trước còn 1 bài).
> - **Ảnh Philippines**: thư mục ảnh Philippines là tour tham quan nửa ngày/một ngày, không trùng tour nhiều ngày trong
>   danh mục, nên ảnh được gắn vào đúng địa điểm: 18 ảnh cho 11 địa điểm (ví dụ Fort Santiago, Intramuros, Tagaytay), dùng
>   lại được cho tour đi qua các nơi đó.

attachments: —

| Câu | Bằng chứng |
|---|---|
| 33 %, 1,08 vs 4,83 | Lượt đo w5-t9-r6 (run B 5aad090b, 12/12 cặp): first_pass_yield 0.333, fail_claims_per_item B 1.08 vs A (đối chứng) 4.83 (`ecsx` report 04:45Z). 25 % là r4 (01/12) |
| Panel đọc 12 bài | `aa1169-r6-panel/README.md`: contract 0/12, hứa hẹn rõ 0/12, 1 bài chấm khác nhau xử borderline |
| Philippines 18 ảnh / 11 địa điểm | ECS exec APPLY 02/12: `updated=18`, sau: `with_destination 18, destinations 11` |

---

## PR-27 — Nền tảng — Đăng nhập, bảo mật, hạ tầng (dùng chung các app)

Vị trí đăng: comment trên epic PR-27.

Nội dung:

> [@thule] Nền tảng 02/12 (Dev):
>
> - **Trang giới thiệu cho đại lý (partners.lumiguides.it.com)** có thêm 4 trang Privacy, Terms, Cookies, Security, link ở
>   chân mọi trang. Tên pháp nhân ghi "being confirmed"; Privacy/Terms/Cookies ghi "Draft – pending legal review". Trang
>   vẫn ẩn khỏi Google.
> - **Hoá đơn AWS hằng tháng**: CIS admin cho ghi hoá đơn của nhà phân phối làm con số chính thức của tháng (kèm file PDF),
>   hiện chênh lệch với số ước tính của AWS. Dùng thật lần đầu khi có hoá đơn tháng 11.
> - **Phiên chỉ xem** không còn thấy nút ghi (tạo đại lý, ngừng hợp tác, tạo gói, làm mới bằng chứng tuân thủ, tạo báo
>   cáo, người nhận cảnh báo, đổi cài đặt); hệ thống cũng từ chối lệnh ghi từ phiên chỉ xem.
> - **Bỏ nhãn nội bộ** trên màn hình nhân viên (mã việc, tên kỹ thuật).
> - **Nhật ký hệ thống (log) trên AWS**: cả 23 nhóm log đều có hạn lưu, không nhóm nào "lưu vĩnh viễn"; kiểm tra tự động
>   mới chặn mọi thay đổi hạ tầng tạo ra nhóm log không có hạn lưu.
>
> Ảnh theo thứ tự: (1) trang Privacy, (2) danh sách đại lý ở phiên chỉ xem.

attachments: `l22-pages/privacy-desktop-light.png`, `verify-3/1215-tenants-directory.webp`

| Câu | Bằng chứng |
|---|---|
| 4 trang pháp lý, noindex | curl live 02/12: /privacy, /terms, /cookies, /security đều 200, text/html, `x-robots-tag: noindex, nofollow` |
| Hoá đơn nhà phân phối | `verify-2/README.md` mục 4: ghi hoá đơn thử 0,01 USD, hiện chênh lệch, rút lại PASS; duyệt người thứ hai đang tắt trên Dev → không nêu |
| Phiên chỉ xem | `verify-3/README.md` mục 1: các trang 0 nút ghi, API trả 403 PASS. Ảnh "view-as viewer" chưa có (GAP) → câu nói "phiên chỉ xem", không nói vai trò viewer |
| Bỏ nhãn nội bộ | `verify-4/README.md` (AA-1220) PASS |
| 23 nhóm log | `.tmp-session/S301/logret/pr-infra.md` (đọc live 23 nhóm us-west-1, 0 us-east-1, đều có hạn lưu); AA-CIS-Infra #1109 merged `f4ecad2a` (`ship-logret.log`) |

---

## PR-32 — Duyệt các quyết định trên trang tổng hợp

Vị trí đăng: comment đầu tiên trên PR-32 (con của PR-20). Ticket quyết định: được hỏi.

Nội dung:

> [@thule] Các việc còn cần chị, tính tới 02/12.
>
> Trang 15 câu hỏi (https://claude.ai/artifact/1hTLr9gkjzHAojQYQsZHuK) hiện chưa có câu trả lời nào được lưu. Mỗi câu chỉ
> cần bấm chọn một phương án.
>
> **Phía kỹ thuật đã làm xong hôm nay, chị không cần làm gì:**
>
> 1. Trang giới thiệu cho đại lý có đủ Privacy, Terms, Cookies, Security; vẫn ẩn khỏi Google tới khi có tên pháp nhân.
> 2. Nối tour cũ với nhà cung cấp: 55 hồ sơ nhà cung cấp, 854/917 tour đã nối (chi tiết ở PR-25).
> 3. Câu trả lời của chị trong sheet Jev ("Hoi chi Thu") đã ghi vào tài liệu hiệu chỉnh của hệ thống.
> 4. Chất lượng bài blog đã đạt (chi tiết ở PR-22), nên chị không cần tự đọc bài mẫu.
>
> **Đang dùng mặc định tạm, chị đổi được bất cứ lúc nào trên trang:**
>
> 5. Nội dung của đại lý chưa gửi qua Jev, nên chưa cần thoả thuận xử lý dữ liệu với TypeSafe.
> 6. Quản lý đại lý (tạm ngưng, ngừng hợp tác, khôi phục) giữ như hiện có; dữ liệu giữ 30 ngày sau khi ngừng hợp tác
>    (CRM 90 ngày).
> 7. 48 tour cưỡi voi và 25 tour chờ duyệt giữ nguyên theo chính sách ngày 08/10, không có hạn chót.
>
> **Việc chỉ chị làm được:**
>
> 8. Pháp nhân ký hợp đồng và xuất hoá đơn cho đại lý: tên, địa chỉ, mã số (câu 4 trên trang).
> 9. Điều khoản phí với đoàn dưới số khách tối thiểu hoặc chỗ giữ không dùng, đang ẩn với đại lý (câu 7).
> 10. Một buổi khoảng 30 phút cùng phía kỹ thuật: cài mã xác thực cho tài khoản của chị và thử tự duyệt một bảng giá
>    (câu 3).
> 11. Đánh dấu khoảng 15 tour ưu tiên trong file đính kèm (cột "Pick?" = Yes) và điền giá cho các tour đó (câu 2). File
>     có 15 tour gợi ý (Trung Quốc 5, Bhutan 7, Hàn Quốc 3), đã có ảnh và giá tham khảo.
> 12. Đại lý thí điểm đầu tiên, rồi đọc và duyệt thư mời (khoảng 20 phút) (câu 1).
> 13. Ai gửi thư mục ảnh đặt theo tên tour cho 7 nước chưa có ảnh: Ấn Độ, Nhật, Lào, Nepal, Pakistan, Thái Lan, Việt Nam
>     (câu 13).
>
> Các câu còn lại trên trang (điều khoản AI, năm quy tắc pháp lý khởi điểm, điều kiện đặt tour, bảng giá gói, chiết khấu)
> chỉ cần bấm chọn, không có việc làm thêm.

attachments: `docs/audits/2026-12-02-S301-session/l22-prep/candidate-priority-tours.xlsx` (tên khi tải lên:
`tour-uu-tien-goi-y.xlsx`)

| Câu | Bằng chứng |
|---|---|
| 0 câu trả lời được lưu | `.tmp-session/S301-checklist.md` (06:50: bảng `answers` rỗng) + sheet dòng 2 tiêu đề ("Tới sáng 02/12 trang chưa có câu trả lời nào"). Kiểm lại 12:10 ICT: vẫn 0 |
| Mục 1–4 (sheet #2, #17, #22, #19–20) | Sheet "Nghiep's open asks to Thu", tab Tasks, cột Status = Done, ghi chú 02/12 |
| Mục 5–7 (sheet #8, #15, #16) | Sheet, Status = Done, ghi chú "Mặc định tạm (chị đổi được)" |
| Mục 8–13 (sheet #3, #6, #10, #11, #14, #18) | Sheet, Status Open / Partly done, cột Notes (câu số trên trang) |
| File 15 tour | `l22-prep/README.md` + `candidate-priority-tours.xlsx` (China 5, Bhutan 7, South Korea 3) |

Ghi chú: sheet dòng 19 và 20 (bài blog) đã chuyển Done 02/12 sau lượt đo r6 + panel.
