# S304: nháp Jira (04/12/2026) — tech lead giữ sang S305 (chưa đăng)

> Tech lead 04/12 ~18:10: "giữ nháp Jira sang phiên tiếp theo". S305 đọc lại comment mới nhất, cập nhật số liệu (AA-1359/1361 nếu đã ship, MFA admin) rồi đưa duyệt lại.

Nguồn: bản nháp C/D của S303 (giữ lại cho buổi họp), cộng kết quả live sáng 04/12. Sau họp: thêm quyết định D4b, D4c,
D11 (giá cuối, cọc) và trạng thái triển khai AA-1359 / AA-1361 vào PR-33; đọc lại comment mới nhất trên PR-32 / PR-33
trước khi đăng; đăng bằng REST với token của tech lead sau khi anh duyệt (không qua connector).

Bằng chứng mới 04/12:
- PR-33 mục 2: `docs/audits/2026-12-04-S304-session/aa1360-sellable/` (SR-000015, net 1.800 USD, ảnh desk + CRM).
- PR-33 mục 3: `docs/audits/2026-12-04-S304-session/aa1369-dw4/` (ảnh case Booking + builder CRM).

## Nháp A: PR-32 (Duyệt các quyết định trên trang tổng hợp)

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
> Ngày 04/12 đã thử bật thu phí rồi tắt lại (hai người duyệt): khi bật, hoá đơn nháp của đại lý thử ra đúng giá niêm yết 409,50 USD; khi tắt, về 0,00 USD. Không đại lý nào bị chuyển sang quá hạn.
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

## Nháp B: PR-33 (B2B business pipeline for AA)

**Vì sao chọn:** bốn phần việc đầu của kế hoạch 10 phần đã đăng ở PR-33 (comment 10753, 02/12): hỏi nhà cung cấp trước khi
báo giá, AA chỉ xác nhận khi mọi dòng đã được xác nhận, giá trọn gói DMC; cộng phần "giá tour gồm gì". Comment này báo
phần đã chạy, không nhắc lại 5 câu mặc định.

**Nội dung sẵn để đăng:**

> @thule Quy trình B2B 03/12 (Dev): các phần đầu của kế hoạch 02/12.
>
> **1. Hỏi nhà cung cấp trước khi đại lý báo giá (đã chạy).** Đại lý gửi yêu cầu thì hệ thống tạo ngay một yêu cầu cho mỗi nhà cung cấp; các đêm khách sạn của cùng nhà cung cấp gộp thành một yêu cầu. Nhà cung cấp có 24 giờ để trả lời, hệ thống tự nhắc. Nhân viên AA ghi câu trả lời ở Booking › B2B desk › Supplier requests: Confirm, giá net mới, hoặc Decline. Trong CRM, dòng của đại lý ghi "Waiting for supplier · due <giờ>", rồi "Supplier confirmed" khi nhà cung cấp đồng ý. Đã thử trọn vòng 03/12 với đại lý thử.
>
> **2. Giá trọn gói của DMC cho cả tour (đã chạy).** Một giá cho cả tour, không cần tách từng khách sạn và dịch vụ. Nhập bằng sheet trong file giá; bản nháp không làm đổi giá đang bán, phải có người thứ hai duyệt mới áp dụng. Tour thử (Southern Laos, 5 ngày): giá net 900 USD mỗi khách; sau khi duyệt, tour có giá và ở trạng thái chạy được, giá bán cho đại lý tính ra 1.170 USD mỗi khách. Ngày 04/12 tour này đã mở bán trên Dev: đại lý thử báo giá 2 khách, hệ thống ra đúng net 1.800 USD và gửi đúng một yêu cầu cho DMC.
>
> **3. Đại lý thấy giá tour AA gồm những gì (đã chạy).** Từ 04/12: khi một đêm khách sạn đã gồm bữa tối (HB/FB) mà ngày đó AA lại tính thêm một bữa tối, Booking và dòng báo giá trong CRM của đại lý đều hiện cảnh báo "Possible double dinner" (giá giữ nguyên, AA kiểm với nhà cung cấp). Trang AA prices trong CRM ghi ngay dưới tên tour, ví dụ "Includes: 4 nights BB". Nút "What's included" mở danh sách bao gồm / không bao gồm theo mô tả tour của AA; file CSV có thêm các cột này. Nhân viên AA có bộ lọc trong Price setup để thấy tour mà mô tả có bữa ăn hoặc khách sạn nhưng chưa dòng giá nào tính.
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

## Nháp C: PR-20 (báo cáo nền tảng) — trang thương mại là app thứ 6

**Vì sao chọn:** tech lead hỏi trong phiên 04/12 vì sao chỉ nói 4 app; trang thương mại (AA-Website) chạy từ 29/11 mà
chưa có dòng nào trên Jira. PR-20 là báo cáo nền tảng chung, không phải epic app.

**Nội dung sẵn để đăng:**

> @thule Cập nhật danh sách app đang chạy trên Dev: nền tảng có **6 app**.
>
> | App | Ai dùng | Địa chỉ |
> |---|---|---|
> | CIS admin | Nhân viên AA (nội dung, giá, cài đặt) | https://aa-cis.lumiguides.it.com |
> | Content studio | Đại lý (nội dung AI của đại lý) | https://portal.lumiguides.it.com |
> | CRM | Đại lý (khách, trip, báo giá) | https://portal.lumiguides.it.com |
> | Booking admin | Nhân viên AA (booking, nhà cung cấp, hoá đơn) | https://booking.lumiguides.it.com |
> | TripPlanner | Khách của đại lý (trang tour của đại lý) | https://tripplanner.lumiguides.it.com |
> | Trang thương mại | Đại lý tìm hiểu gói Adventure Asia Partner | https://partners.lumiguides.it.com |
>
> Trang thương mại: chỉ tiếng Anh, giá USD, giá ghi là giá tham khảo và phí gói miễn phí lúc ra mắt (khớp CIS). Trang
> chưa hiện trên Google cho tới khi chọn pháp nhân ký hợp đồng và luật sư đọc các trang pháp lý. Trang không thu dữ
> liệu, không có form; nút "Request a demo" gửi e-mail tới hộp thư công ty.

**Câu → bằng chứng:** `curl` 6 địa chỉ lúc ~17:45 ICT 04/12 (200; snapshot S304); runbook
`docs/guides/commercial-site-runbook.md` (root #1143); thẻ `noindex` và chữ "Reference prices … free at launch" kiểm S303.

**Ảnh đính kèm:** không.

---

Thứ tự đăng sau khi tech lead duyệt: đọc lại comment mới nhất trên PR-32 / PR-33 / PR-20 để không lặp; đăng bằng REST
với token của tech lead (không qua connector); ghi link comment vào `jira-posted.md`.
