# S303: nháp Jira cuối phiên (03/12/2026)

**Trạng thái: chưa đăng: chờ tech lead duyệt.** Không có comment nào được đăng lên Jira.

Soạn theo `skill/aa-jira-update/SKILL.md`. Đã rà Jira lúc 16:05 ICT 03/12/2026 bằng JQL
`project in (PR, KAN, CON) AND statusCategory != Done ORDER BY updated DESC` và đọc các comment mới nhất của PR-22, PR-23,
PR-24, PR-25, PR-26, PR-27, PR-31, PR-32, PR-33 để không lặp lại nội dung đã đăng (S302: PR-33 10753, PR-32 10751,
PR-27 10756, PR-25 10754, PR-26 10755, PR-22 10757). Không nháp nào nhắm KAN hay CON.

Khi đăng: `@thule` = mention node (REST v2 wiki `[~accountid:70121:5793bdd5-44b1-4623-97d4-43c35d440869]`); bảng
markdown đổi sang bảng wiki/HTML; ảnh đính kèm theo đúng thứ tự ghi ở dòng "Ảnh theo thứ tự". Trang chuẩn bị họp
04/12 chỉ dành cho tech lead, không đưa vào nháp nào.

Thứ tự đăng đề xuất: A (PR-27) → B (PR-23) → C (PR-32, dẫn link tới A và B) → D (PR-33).

---

## Nháp A: PR-27 (Nền tảng: đăng nhập, bảo mật, hạ tầng)

**Vì sao chọn:** trang Security là phần đăng nhập/bảo mật dùng chung cho staff, thuộc epic Nền tảng. Đây là câu trả lời
cho câu 3 của chị (trang 15 câu hỏi, PR-32). Thêm một dòng kết quả quét bảo mật hằng tháng, vì PR-27 đã nhắc bản quét
này (comment 10710, 26/11).

**Nội dung sẵn để đăng:**

> @thule Nền tảng 03/12 (Dev): trang **Security** cho nhân viên trong CIS admin.
>
> 1. Mỗi nhân viên tự đổi mật khẩu, tự cài ứng dụng xác thực (Google Authenticator, Microsoft Authenticator, 1Password…) bằng cách quét mã QR, và tự thay hoặc gỡ ứng dụng đó. Trước khi đổi, hệ thống bắt đăng nhập lại.
> 2. Nhập sai mã thì bị từ chối. Mọi thay đổi được ghi vào nhật ký kiểm tra (audit log).
> 3. Đã thử thật ngày 03/12: em cài ứng dụng xác thực cho tài khoản quản trị của em bằng mã QR, thử một mã sai (bị từ chối), rồi thay sang ứng dụng khác; mọi bước đều được ghi vào nhật ký. Tài khoản thử tự động chỉ được xem trang, không đổi được.
> 4. Security có trong menu bên trái; ô mật khẩu có nút hiện/ẩn.
>
> Tài khoản của chị cũng cài được ngay trên trang này. Trang tương tự cho Booking admin sẽ làm ở bước sau.
>
> Quét bảo mật tự động hằng tháng (03/12) trên 7 trang công khai (CIS, Booking, CRM, TripPlanner): không có lỗi mức cao.
>
> Ảnh: trang Security (tài khoản thử, chỉ xem).

**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Đổi mật khẩu, cài/thay/gỡ authenticator bằng QR, bắt đăng nhập lại | `aa1366-security-live/README.md` (step-up `prompt=login`, quay lại `/security`); checklist S303: tài khoản tech lead 11:31 mật khẩu + mã, quét QR thay authenticator 11:38 |
| Mã sai bị từ chối | Audit live 03/12: `staff.security.totp_code_refused` outcome refused lúc 11:45 (tài khoản tech lead), rồi `totp_reset ok` 11:46, `totp_enrolled ok` 12:02 |
| Mọi thay đổi vào audit log | README: 3 dòng `staff.security.step_up` (outcome ok); checklist: `totp_reset ok` của tài khoản tech lead lúc 11:38 |
| Tech lead cài bằng QR ngày 03/12 | Checklist S303 (11:31 / 11:38) |
| Tài khoản thử chỉ xem | Ảnh: "This is a test account: you can look at this page, but sign-in settings cannot be changed here." |
| Sidebar + hiện/ẩn mật khẩu | CIS #1808 đã merge + deploy (checklist) |
| Booking admin làm sau | README mục "Not tested live" |
| ZAP: không có lỗi mức cao | `zap-baseline.md`: run 47046606532, 7 target, FAIL-NEW 0 trên mọi target |

**Ảnh đính kèm:**

1. `/home/nghiep/projects/AA-Ecosys/.tmp-session/wt/s303-root-session/docs/audits/2026-12-03-S303-session/aa1366-security-live/security-after-step-up-1440.png` → đặt tên `trang-security-1440.png`
2. (tuỳ chọn, điện thoại) `.../aa1366-security-live/security-after-step-up-390.png`

Không có ảnh tài khoản thật của tech lead (cố ý: không chụp mã QR / secret).

---

## Nháp B: PR-23 (Portal tenant: Content studio)

**Vì sao chọn:** nút duyệt nằm trong Content studio của đại lý (My Tours, Activity), thuộc epic Portal tenant. Đây là
câu trả lời 14 của chị. Comment gần nhất của PR-23 (10740, 01/12) chưa nhắc tới tính năng này.

**Nội dung sẵn để đăng:**

> @thule Content studio 03/12 (Dev): đại lý duyệt nội dung tour do AI viết trước khi lên trang TripPlanner của họ.
>
> 1. My Tours ghi trạng thái từng tour: **Live on my site** / **Waiting for my approval** / **Not on my site**.
> 2. Mở một tour đang chờ: hai nút **Show on my site** và **Reject**. Trang của đại lý chỉ hiện bài AI viết sau khi đại lý bấm duyệt; thay đổi hiện trên trang trong vòng 30 phút.
> 3. Mỗi lần duyệt hay từ chối đều ghi ở Account › Activity ("Approved a tour for my site", "Kept a tour off my site").
> 4. Duyệt của đại lý là bước thêm, sau bước kiểm chất lượng của AA. Bài AA còn đang giữ để người xem xét (ví dụ tour theo chính sách cưỡi voi) không có nút duyệt.
> 5. Đại lý demo đang chạy trên Dev giữ nguyên như trước, tour vẫn hiện, không phải duyệt lại.
>
> Đã thử 03/12 với đại lý thử Atlas & Hearth: duyệt rồi từ chối một tour (hiện đúng trạng thái và đúng dòng trong Activity; tour bị từ chối không có trên trang của đại lý). Duyệt thêm tour Galle lúc 17:47: tới 18:22 trang TripPlanner của đại lý hiện bài AI viết, trang của AA vẫn giữ bài gốc.
>
> Ảnh theo thứ tự: (1) My Tours với cột trạng thái, (2) một tour đang chờ duyệt với hai nút, (3) Activity sau khi duyệt và từ chối, (4) trang TripPlanner của đại lý hiện bài đã duyệt.

**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Ba trạng thái | Ảnh `a1-my-tours-*` (Live on my site, Waiting for my approval); `a2-drawer-after-reject-*` (Not on my site) |
| Show on my site / Reject | `a2-drawer-waiting-*`, `a2-after-approve-toast`, `a2-after-reject-toast`, `a2-drawer-after-approve-*` |
| Ghi vào Activity | `a2-activity-after-reject-1440-light.png`: 13:13 "Approved a tour for my site", 13:14 "Kept a tour off my site" |
| Trong vòng 30 phút | Live 03/12: Galle duyệt 17:47, 18:22 `/atlas-hearth/tours/galle-…` 200 với tiêu đề AI, `/tours/galle-…` của AA giữ tiêu đề gốc (`aa-1372-tp/shots`); trước khi duyệt trang đó 404. |
| Bài AA đang giữ không có nút | Unit test (gate matrix, 409 `version_not_ready`), chưa thử live → câu viết dạng mô tả tính năng; nếu muốn chặt, thêm "(kiểm bằng test tự động)" |
| Đại lý demo giữ nguyên | Checklist S303: "grandfather 1 đại lý demo" (CIS 521 áp Dev) |

**Ảnh đính kèm** (`/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/studio-check/shots/`):

1. `a1-my-tours-1440-light.png` → `my-tours-trang-thai.png`
2. `a2-drawer-waiting-1440-light.png` → `tour-cho-duyet.png`
3. `a2-activity-after-reject-1440-light.png` → `activity-duyet-tu-choi.png`

4. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1372-tp/shots/` ảnh `tp-agency-galle-approved-1440-light.png` (nếu có; tên theo script orch_check_galle_tp.cjs) → `tripplanner-tour-da-duyet.png`

Dự phòng (không cần đính): `a2-drawer-after-approve-1440-light.png`, `a2-drawer-after-reject-1440-light.png`, bản 390 px và nền tối cùng thư mục.

---

## Nháp C: PR-32 (Duyệt các quyết định trên trang tổng hợp)

**Vì sao chọn:** câu 3, 9, 14 là câu hỏi trên trang quyết định của PR-32 (comment 10751). Giá ra mắt chạm 3 app và trang
bán hàng nên đặt ở đây thay vì một epic app. Hai câu còn lại chỉ dẫn link sang PR-27 / PR-23, không chép lại.

**Nội dung sẵn để đăng:**

> @thule Ba câu trả lời ngày 02/12 đã chạy trên Dev (03/12):
>
> **Câu 9: giá ra mắt, phí gói bằng 0 cho mọi đại lý.** Bảng giá 16/11 giữ làm giá tham khảo, các con số không đổi.
>
> | Chỗ | Đại lý / khách thấy |
> |---|---|
> | Trang bán hàng https://partners.lumiguides.it.com | "Reference prices in USD per month… Plan fees are free at launch." |
> | Content studio › Billing | Gói hiện "$349 / month reference price · free at launch"; bảng liệt kê giá tham khảo từng phần (Growth $349, CRM Core 3 người $57, TripPlanner $49, giảm combo 10 %), dòng "Free at launch − $409.50" (số tiền được miễn), **Monthly total $0** |
> | Hoá đơn phí phần mềm (bản nháp trong Booking) | Tổng 0.00, dòng hoá đơn vẫn ghi giá niêm yết của gói |
>
> Hạn mức AI theo gói giữ nguyên (ví dụ Growth vẫn 200 lượt viết lại mỗi tháng). Trên Dev hôm nay 22 đại lý được miễn phí gói; tài khoản nội bộ của AA không đổi.
>
> **Câu 3: trang bảo mật có mã QR:** xong, chi tiết ở https://adventure-asia.atlassian.net/browse/PR-27.
>
> **Câu 14: đại lý tự duyệt nội dung AI trước khi lên trang:** xong, chi tiết ở https://adventure-asia.atlassian.net/browse/PR-23.
>
> Ảnh: trang Billing của đại lý thử.

**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Trang bán hàng | `curl https://partners.lumiguides.it.com/` lúc 16:0x ICT 03/12: "Reference prices in USD per month, excluding taxes. Plan fees are free at launch.", "Free at launch." |
| Studio Billing | Ảnh `b-billing-1440-light.png`: "$349 / month reference price · free at launch", Subtotal $455, Combo discount −$45.50, "Free at launch", Monthly total $0. Ảnh mới `evidence2/shots/studio-billing-quote-1440-light.png`: dòng "Free at launch − $409.50", 455 − 45.50 − 409.50 = 0 |
| Hoá đơn nháp 0.00 kèm giá niêm yết | Checklist S303 (AA-1370 live: 6 PR merge + deploy); lane AA-1370: dòng "launch, free (list 349.00 USD)". Không có ảnh hoá đơn. |
| AI không đổi | Ảnh Billing: "200 rewrites"; test tích hợp CIS (hạn mức AI giống nhau ở cả hai chế độ) |
| 22 đại lý miễn phí, nội bộ tính phí | Checklist S303: "22 đại lý launch-free, nội bộ tính phí" |
| Câu 3 / câu 14 | Nháp A / Nháp B |

**Ảnh đính kèm:**

1. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/evidence2/shots/studio-billing-quote-1440-light.png` → `billing-free-at-launch.png` (dự phòng: `studio-check/shots/b-billing-1440-light.png`)

---

## Nháp D: PR-33 (B2B business pipeline for AA)

**Vì sao chọn:** bốn phần việc đầu của kế hoạch 10 phần đã đăng ở PR-33 (comment 10753, 02/12): hỏi nhà cung cấp trước khi
báo giá, AA chỉ xác nhận khi mọi dòng đã được xác nhận, giá trọn gói DMC; cộng phần "giá tour gồm gì". Comment này báo
phần đã chạy, không nhắc lại 5 câu mặc định.

**Nội dung sẵn để đăng:**

> @thule Quy trình B2B 03/12 (Dev): các phần đầu của kế hoạch 02/12.
>
> **1. Hỏi nhà cung cấp trước khi đại lý báo giá (đã chạy).** Đại lý gửi yêu cầu thì hệ thống tạo ngay một yêu cầu cho mỗi nhà cung cấp; các đêm khách sạn của cùng nhà cung cấp gộp thành một yêu cầu. Nhà cung cấp có 24 giờ để trả lời, hệ thống tự nhắc. Nhân viên AA ghi câu trả lời ở Booking › B2B desk › Supplier requests: Confirm, giá net mới, hoặc Decline. Trong CRM, dòng của đại lý ghi "Waiting for supplier · due <giờ>", rồi "Supplier confirmed" khi nhà cung cấp đồng ý. Đã thử trọn vòng 03/12 với đại lý thử.
>
> **2. Giá trọn gói của DMC cho cả tour (đã chạy).** Một giá cho cả tour, không cần tách từng khách sạn và dịch vụ. Nhập bằng sheet trong file giá; bản nháp không làm đổi giá đang bán, phải có người thứ hai duyệt mới áp dụng. Tour thử (Southern Laos, 5 ngày): giá net 900 USD mỗi khách; sau khi duyệt, tour có giá và ở trạng thái chạy được, giá bán cho đại lý tính ra 1.170 USD mỗi khách.
>
> **3. Đại lý thấy giá tour AA gồm những gì (đã chạy).** Trang AA prices trong CRM ghi ngay dưới tên tour, ví dụ "Includes: 4 nights BB". Nút "What's included" mở danh sách bao gồm / không bao gồm theo mô tả tour của AA; file CSV có thêm các cột này. Nhân viên AA có bộ lọc trong Price setup để thấy tour mà mô tả có bữa ăn hoặc khách sạn nhưng chưa dòng giá nào tính.
>
> **4. AA chỉ xác nhận booking khi mọi dòng cần hỏi nhà cung cấp đã được xác nhận (đã chạy).** Booking › B2B desk có tab "Waiting for suppliers" liệt kê các booking còn chờ nhà cung cấp, ghi tên tour, ngày đi và dòng nào đang chờ. Trang đề xuất gửi khách ghi "AA is confirming availability (not bookable yet)" cho mục AA chưa được xác nhận; khách giữ chỗ được nhưng chưa bấm chấp nhận được cho tới khi nhà cung cấp đồng ý. Đã thử 03/12 với đại lý thử.
>
> Ảnh theo thứ tự: (1) Supplier requests trong Booking, (2) dòng "Waiting for supplier" trong CRM của đại lý, (2b) cùng dòng sau khi nhà cung cấp đồng ý: "Supplier confirmed", (3) tour chỉ có giá trọn gói ở trạng thái Ready, (4) "What's included" trong AA prices, (5) tab Waiting for suppliers, (6) trang khách khi AA đang xác nhận.

**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Một yêu cầu / nhà cung cấp, gộp đêm | Checklist S303: "SR-000002 gộp 5 đêm"; ảnh `bk-01-supplier-requests-1440-light.png` (SR-000001…000003) |
| 24 giờ | `aa-1357/ui/bk-step2.json`: SR-000002 sent 05:4x Z → due 04/12 cùng giờ; ảnh "Due 4 Dec 2026, 12:43" |
| Tự nhắc | `bk-step2.json`: `next_reminder_at` = gửi + 12 giờ (lịch nhắc đã đặt). **Lưu ý:** nút "Remind now" bằng tài khoản thử bị chặn 403 (chỉ xem); ảnh `bk-03-after-remind` có toast lỗi nên KHÔNG đính. Câu chỉ nói "hệ thống tự nhắc" (lịch nhắc tự động). |
| Confirm / net mới / Decline | Nút "Record answer" trong ảnh; tóm tắt agent điều phối: thử trọn vòng 03/12 |
| CRM "Waiting for supplier · due …" | `aa-1357/ui/crm-step1.json`: "Waiting for supplier · due 4 Dec 2026, 12:43 pm GMT+7"; ảnh `crm-02-bookings-1440-light.png` |
| "Supplier confirmed" | Ảnh mới 03/12 `evidence2/shots/crm-aa-supplier-note-1440-light.png` (CRM, đại lý thử: dòng Tropical Jewels "Supplier confirmed", API `supplier.state=confirmed`); Booking `booking-sr-000002-row-1440-light.png`: SR-000002 Confirmed, trả lời 15:06 ICT |
| Package: nháp không đổi giá, cần người thứ hai | Ảnh `p3-after-draft-price-setup-1440.png` / `p3-after-draft-trip-plan-1440.png` (sau import nháp); checklist: "người thứ hai publish draft (anh)" |
| Net 900, bán 1.170, chạy được | `aa-1360/ui2/out/prices.txt` (03/12): `net_amount` 900.00, `amount` 1170.00 USD, b2b, `priced` true; ảnh `s1-price-setup-components-drawer-1440.png`: "Can agencies buy it? Ready", chưa có khách sạn/dịch vụ |
| "Includes: 4 nights BB", What's included, CSV | `aa-1369/ui/crm-tariff.json`: `includes_1440`, nội dung drawer, header CSV có `includes,cis_inclusions,cis_exclusions`; ảnh `crm-02-aa-tariff-drawer-1440.png` |
| Bộ lọc nhân viên (bỏ câu "0 tour bị cờ": tour trọn gói thử thêm sau đó có thể bị gắn cờ, số đổi theo dữ liệu) | `aa-1369/ui/bk-workbench.json`: `by_missing.inclusions` 0, `flagged` []; ảnh `bk-01-workbench-missing-inclusions-1440.png` (bộ lọc "Inclusions priced (0)") |
| Câu 4 đã chạy | Booking #399 + #400 (dbf56752, rồi 2a39e675), Partner #469 (438448c4) deploy xong; live 03/12: tab Waiting for suppliers (`aa-1358-live/shots/booking-supplier-gate-waiting-*`), trang khách confirming + accept 409 `aa_not_confirmed` (`aa-1358-crm/shots/`). Booking tự trả 409 khi xác nhận: chỉ có test tự động, nên câu không nói về lệnh xác nhận của Booking. |

**Ảnh đính kèm:**

1. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1357/shots/bk-01-supplier-requests-1440-light.png` → `booking-supplier-requests.png`
2. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1357/shots/crm-02-bookings-1440-light.png` → `crm-waiting-for-supplier.png`
2b. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/evidence2/shots/crm-aa-supplier-note-1440-light.png` → `crm-supplier-confirmed.png`
3. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1360/shots2/s1-price-setup-components-drawer-1440.png` → `gia-tron-goi-ready.png`
4. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1369/shots/crm-02-aa-tariff-drawer-1440.png` → `aa-prices-whats-included.png`
5. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1358-live/shots/booking-supplier-gate-waiting-section-1440-light.png` → `booking-waiting-for-suppliers.png`
6. `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1358-crm/shots/client-2-confirming-1440-light-option.png` → `client-page-confirming.png` (không đính `client-3-accept-refused-*`: ảnh đó dựng bằng cách đổi câu trả lời GET trong trình duyệt thử)

Không đính: `aa-1357/shots/bk-02-remind-now-result-*`, `bk-03-after-remind-*` (toast "You do not have access"),
`aa-1360/shots2/s1-price-versions-drawer-1440.png` (ghi "No published version", dễ hiểu nhầm),
`aa-1360/shots2/s3-calculator-*` (tài khoản thử không chạy được báo giá).

---

## Không soạn nháp

- PR-22, PR-24, PR-25, PR-26, PR-31: không có tính năng S303 riêng cần báo ngoài các nháp trên (giá DMC và yêu cầu nhà cung cấp
  đã nằm ở PR-33, tránh đăng hai nơi).
- PR-20 (báo cáo tuần): không thuộc yêu cầu lần này.
- KAN / CON: không dùng cho báo tiến độ.

## Sau khi đăng

Ghi comment id / link từng nháp vào đây và vào log phiên (hoặc "chưa đăng: lý do").
