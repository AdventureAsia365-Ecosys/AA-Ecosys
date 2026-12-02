# PR-33 — Quy trình B2B của AA: so với code hôm nay (gap analysis)

- Phiên: S302, 02/12/2026. Tác nhân: Claude Code (3 lane đọc code + 1 lane tổng hợp).
- Người đọc: tech lead. Bản tư vấn, tiếng Việt (ngoại lệ `docs/audits/`, language convention).
- Nguồn yêu cầu: Jira PR-33 "B2B business pipeline for AA" (chủ doanh nghiệp tạo 02/12) và bảng "AA B2B Booking
  Pipeline" (01/12) đính kèm.
- Phạm vi: chỉ đọc code. Không query DB, không ECS exec, không gọi dịch vụ trả tiền. Đường dẫn tính từ gốc workspace
  `AA-Ecosys/`. Chỗ nào ghi "không tìm thấy" là đã tìm mà không có, không phải đoán.

Ba quy tắc của PR-33:

- **R1.** Tour AA là tour FIT: không có giá đoàn, không có điều kiện số lượng khách.
- **R2.** Trước khi đại lý báo giá cho khách của họ, nhà cung cấp phải xác nhận giá và xác nhận tour chạy được.
- **R3.** Giá AA công bố chỉ là giá tham khảo. Giá cuối theo yêu cầu thật của khách.

Quy trình trên bảng: 0 nhận nhà cung cấp → 1 yêu cầu → 2 hỏi nhà cung cấp → 3 nhà cung cấp xác nhận → 4 AA xác nhận
cho đại lý → 5 đại lý đặt cọc → 6 AA cọc nhà cung cấp → 7 thu phần còn lại ~30 ngày trước đi → 8 trả nhà cung cấp +
voucher → 9 xác nhận lại T-7 → 10 đóng hồ sơ. Luật cứng: hệ thống chặn bước sau khi điều kiện bước trước chưa đủ.

---

## 1. Tóm tắt 5 dòng

1. Thứ tự hôm nay ngược với R2: đại lý báo giá, khách chấp nhận và đặt cọc trước; AA xác nhận cho đại lý ngay; nhà cung cấp chỉ được hỏi **sau** đó (bước 2–3 nằm sau bước 4).
2. Phần lớn "nguyên liệu" đã có (máy trạng thái đặt chỗ nhà cung cấp, mã xác nhận, nhắc việc, điều khoản thanh toán và huỷ của nhà cung cấp, hoá đơn đại lý, báo cáo lãi lỗ); cái thiếu là **cổng chặn** giữa các bước và **thứ tự**.
3. Tiền chưa đi đúng thứ tự: AA không có hoá đơn cọc khi xác nhận (chỉ có bản nháp theo tháng), trả nhà cung cấp và phát voucher không kiểm đại lý đã trả, không có bước T-7 và bước đóng hồ sơ.
4. Không có giá trọn gói của DMC (giá net cả tour), nên 840/893 tour vẫn kẹt ở "Add hotels & services"; giá nhập tay có thể thay tạm nhưng không sinh yêu cầu gửi nhà cung cấp.
5. R1 đụng 4 chỗ "đoàn/số lượng" (đoàn từ 9 khách bị ép on request, tour ghép đoàn, FOC, cọc đoàn) — sửa nhỏ; còn khung giá theo số khách là hợp lý cho FIT, chỉ cần đổi tên và để chủ doanh nghiệp chốt.

---

## 2. Bảng đối chiếu

Mức: **chặn pilot** = không đúng PR-33 thì không nên cho đại lý thật dùng; **nên sửa** = cần trước khi mở rộng;
**nhỏ** = dọn dẹp, đổi chữ.

### 2.1 R1 — tour FIT, không giá đoàn, không điều kiện số lượng

| Quy tắc / bước | Hệ thống làm gì hôm nay | Lệch | Mức | Bằng chứng |
|---|---|---|---|---|
| R1 — đoàn từ 9 khách | Dòng tour có từ 9 khách (người lớn + trẻ em) bị ép thành `on_request`. Bảng giá cho đại lý ghi "On request" cho mọi khung từ 9 khách trở lên và khung mở. CRM hiện ghi chú "Groups of {n} or more are priced on request". | Là điều kiện số lượng, trái R1. Khi R2 làm xong thì mọi dòng đều qua nhà cung cấp, quy tắc này thừa. | nên sửa | `apps/AA-Booking/backend/app/b2b/quotes.py:238-243`; `apps/AA-Booking/backend/app/pricing/policy_params.py:291-302`; `apps/AA-Booking/backend/app/b2b/tariff.py:67-70`, `:305-308`; `apps/AA-Partner/web/lib/aaTariff.ts:66-84`; `apps/AA-Partner/web/lib/i18n.ts:1576-1579`; `docs/adr/0005b-price-versions.md:369`, `:391` |
| R1 — tour ghép đoàn (fixed departure) | Có sản phẩm ghép đoàn: số chỗ, số khách tối thiểu để chạy, ngày quyết định, chi phí chia theo `priced_for_pax`, kênh giá riêng `fixed_departure`. Bảng chi phí vẫn ghi dòng giá cho kênh này khi có quy tắc giá. | Trái một danh mục chỉ FIT. Chưa kiểm số tour/chuyến ghép đoàn thật trên Dev (không query DB). | nên sửa | `apps/AA-Booking/backend/app/b2b/departures.py:1-17`, `:49-50`; `apps/AA-Booking/backend/app/catalog/cost_sheet.py:35-38`, `:87`; `docs/architecture/db-schema-reference.md:2023-2060`, `:2185-2208`, `:3051` |
| R1 — FOC, cọc đoàn | Tham số "1 suất miễn phí mỗi N khách", "% cọc đoàn" và "số ngày cọc đoàn" được lưu trong Pricing > Policy nhưng không dùng ở đâu. | Trái R1, gây nhiễu màn hình chính sách. | nhỏ | `apps/AA-Booking/backend/app/pricing/policy_params.py:304-317`, `:332-358`; `docs/adr/0005b-price-versions.md:368-369` |
| R1 — khung giá theo số khách | Bảng chi phí, bảng giá đại lý, phiên bản giá và file Excel có các khung 1, 2, 3, 4, 5-7, 8-10, 11+. Tên tham số là "Group size bands". Báo giá thật **không** dùng khung: nó tính đúng số khách từ từng phần (phòng, dịch vụ). | Với FIT, giá mỗi khách đổi theo số khách là đúng (xe, hướng dẫn viên chia đều; số lẻ trả phụ thu phòng đơn). Chính chủ doanh nghiệp chọn các khung này ngày 23/11. Vấn đề là **tên gọi** "group" dễ hiểu là giá đoàn. | nhỏ (cần chủ DN chốt, Câu 1) | `apps/AA-Booking/backend/app/pricing/pax_bands.py:24-45`; `apps/AA-Booking/backend/app/catalog/cost_sheet.py:5-11`, `:198-203`; `apps/AA-Booking/CONTEXT.md:734-736`, `:1126-1130`; `docs/adr/0005-pricing-and-supplier-rates.md:16-19`, `:56-59` |
| R1 — giá nhập tay | Tour giá nhập tay chỉ bán được cho số khách nằm trong khung đã nhập. Ngoài khung → 409 `price_not_published`. | Khung thành điều kiện số lượng trên thực tế. | nhỏ | `apps/AA-Booking/backend/app/b2b/hand_price.py:104-106`; `apps/AA-Booking/CONTEXT.md:1304-1305` |
| R1 — điều kiện của nhà cung cấp | Giá nhà cung cấp có `pax_min/pax_max`; add-on có `min_pax` (từ chối dòng `below_min_pax`); free sale có `max_pax`; `services.max_group_size` chỉ để hiển thị. | Đây là điều kiện vận hành của nhà cung cấp, hợp với R2 (tour có chạy được không). Giữ, nhưng ghi rõ là "điều kiện nhà cung cấp", không phải giá AA. | nhỏ | `apps/AA-Booking/backend/app/supply/rates.py:110-111`, `:233-234`; `apps/AA-Booking/backend/app/supply/addon_rules.py:63-64`; `apps/AA-Booking/backend/app/supply/restrictions.py:9`; `apps/AA-Booking/backend/app/b2b/addon_list.py:210` |
| R1 — CRM của đại lý | Đại lý tự đặt quy tắc giá bán lẻ theo số khách (`group_size`) và bậc giá dịch vụ riêng theo `min_pax..max_pax`. | Đây là giá bán lẻ của đại lý, không phải giá AA. Không trái R1. Chỉ ghi chú. | nhỏ | `apps/AA-Partner/api/app/proposals/pricing.py:14-16`, `:316-317`; `apps/AA-Partner/api/app/catalogue/service.py:7-8`, `:374` |
| R1 — giá tham khảo CIS kiểu `per_group` | Giữ nguyên chữ, không đổi ra giá mỗi khách. | Không dùng làm giá tạm được. Chưa đếm số tour như vậy. | nhỏ | `apps/AA-Booking/backend/app/catalog/trip_plan_sync.py:28`, `:214`; `apps/AA-Booking/CONTEXT.md:1197-1201` |

### 2.2 Bước 0–4 và R2 — nhà cung cấp xác nhận trước khi đại lý báo giá

| Quy tắc / bước | Hệ thống làm gì hôm nay | Lệch | Mức | Bằng chứng |
|---|---|---|---|---|
| Bước 0 — giá trọn gói DMC | Tour chỉ có giá khi tách từng ngày thành phòng khách sạn + dịch vụ, hoặc nhập giá tay. Không có loại giá "trọn gói cả tour" của DMC. `services.service_type` chỉ có activity/transfer/guide/entrance/meal. | Đây là lý do chính của 840 tour ở "Add hotels & services". Giá nhập tay có net mỗi khách nhưng **không gắn nhà cung cấp**, không sinh phần đặt chỗ, nên bước 2 không có gì để gửi; cũng bỏ qua kiểm "chạy được". | chặn pilot | `apps/AA-Booking/backend/app/b2b/hand_price.py:26-31`; `apps/AA-Booking/backend/app/b2b/quote_parts.py:1-8`; `apps/AA-Booking/CONTEXT.md:1302-1304`; `docs/architecture/db-schema-reference.md:2889-2915`, `:3214-3226`, `:4227-4238` |
| Bước 0 — tour gắn DMC | `trip_plans.supplier_id` (đơn vị chạy tour) đã có, điền từ "tour pack" của file giá. Không thấy code dùng nó để gửi yêu cầu cho tour giá tay. | Có sẵn chỗ gắn, chưa dùng. | nên sửa | `docs/architecture/db-schema-reference.md:4375`, `:4397`; `apps/AA-Booking/CONTEXT.md:1226-1228`; `apps/AA-Booking/backend/app/catalog/price_import_pack.py:107` |
| Bước 0 — nối nhà cung cấp Booking với nhà cung cấp tour của CIS | Không tìm thấy (grep `cis_provider`, `tour_provider`, `provider_id` trong `apps/AA-Booking/backend/app` không ra kết quả). | Đúng như bảng ghi. | nên sửa | — (không tìm thấy) |
| Bước 1 — yêu cầu từ CRM | Đại lý thêm dòng AA trong CRM, Booking tính giá ngay (`POST /quotes`). Dòng tour FIT không có ngày khởi hành cố định luôn là `on_request`. Kiểm "chạy được" (N1–N3) chỉ xem dữ liệu (có khách sạn mỗi đêm, có giá, nhà cung cấp còn hoạt động), không hỏi nhà cung cấp. | Yêu cầu có, nhưng không kích hoạt bước 2. | chặn pilot | `apps/AA-Booking/backend/app/b2b/quotes.py:19-22`, `:55-58`; `apps/AA-Booking/backend/app/b2b/departures.py:8-10`; `apps/AA-Booking/CONTEXT.md:1572-1588` |
| R2 — đại lý báo giá trước khi nhà cung cấp xác nhận | CRM gửi đề xuất cho khách với giá B2B + phần lời của đại lý. Trang khách ghi dòng on request là "confirmed by our partner within 1 business day". Khách chọn, giữ chỗ 48 h, chấp nhận, đặt cọc cho đại lý. CRM chỉ gửi xác nhận sang AA khi **khoản cọc của khách** đã trả. | Vi phạm R2 từ thiết kế. Không có bước "yêu cầu đã được nhà cung cấp xác nhận" trước khi đại lý báo giá. | chặn pilot | `apps/AA-Partner/api/app/proposals/client_page.py:13-15`, `:47-52`; `apps/AA-Partner/api/app/booking/proposal_lines.py:95-116`; `apps/AA-Partner/api/app/proposals/service.py:737-751`; `apps/AA-Booking/backend/app/b2b/desk.py:16-18` |
| Bước 2 — hỏi nhà cung cấp | Chỉ sau khi AA xác nhận, nhân viên bấm Generate (tay) để tạo đặt chỗ nhà cung cấp. Mỗi phần một đặt chỗ, khách sạn **mỗi đêm một dòng** (`nights = 1`). Đơn đặt hàng gom theo nhà cung cấp + tiền tệ + tháng, nhưng trả lời vẫn ghi từng dòng. | Bước 2 đến sau bước 4; không theo "mỗi nhà cung cấp một yêu cầu". | chặn pilot | `apps/AA-Booking/backend/app/ops/component_bookings.py:16-18`, `:98-112`; `apps/AA-Booking/backend/app/b2b/quote_parts.py:22-25`; `apps/AA-Booking/backend/app/ops/supplier_bookings.py:456-469`; `apps/AA-Booking/backend/app/finance/supplier_orders.py:3-14` |
| Bước 2 — hạn 24 h, nhắc việc | Đặt chỗ nhà cung cấp có ngày gửi (`requested_at`) nhưng không có cột hạn trả lời. Nhắc việc: một thông báo cho nhân viên sau 2 ngày (`supplier_answer_days`), không e-mail nhắc nhà cung cấp. Hạn 1 ngày làm việc chỉ có ở dòng phía đại lý (desk). | Không có hạn 24 h, không nhắc lặp, không nhắc nhà cung cấp. | nên sửa | `docs/architecture/db-schema-reference.md:3442-3486`; `apps/AA-Booking/backend/app/ops/lifecycle.py:37-41`, `:544-553`; `apps/AA-Booking/migrations/026_ops_supplier_bookings.sql:570`; `apps/AA-Booking/backend/app/b2b/desk.py:122-139` |
| Bước 3 — mã + tài liệu xác nhận | Xác nhận bắt buộc có mã của nhà cung cấp (`confirmation_ref`, `hotel_confirmation_ref`). Hồ sơ B2B **từ chối mọi file tải lên** (422 `document_not_allowed_b2b`, quy tắc DM-6.8), nên không lưu được văn bản xác nhận của nhà cung cấp. | Có mã, thiếu tài liệu. Đụng một quy tắc dữ liệu đã chốt (DM-6.8): cần tech lead quyết. | nên sửa | `docs/architecture/db-schema-reference.md:3505`, `:3519`; `apps/AA-Booking/backend/app/ops/files.py:361-366`; `apps/AA-Booking/backend/app/ops/supplier_bookings.py:712-715` |
| Bước 3 — từ chối → phương án khác | Dòng on request bị nhà cung cấp từ chối là **kết thúc**, đại lý nhận `line.declined`. Đổi nhà cung cấp cho một phần chỉ làm tay. CRM chỉ mở việc gấp và gợi ý "Lost". | Không có luồng đề xuất phương án thay thế. | nên sửa | `apps/AA-Booking/backend/app/ops/supplier_bookings.py:24-25`, `:509-510`; `apps/AA-Booking/backend/app/ops/component_bookings.py:245-260`; `apps/AA-Partner/api/app/booking/sync.py:39-40`, `:714` |
| Bước 4 — AA xác nhận cho đại lý chỉ khi mọi dòng đã xác nhận | Lệnh confirm tạo hồ sơ ở trạng thái `confirmed` ngay, đổi mọi dòng `available` thành `confirmed` (đại lý nhận `line.confirmed`), đưa dòng on request lên desk. Ở desk, nhân viên chấp nhận dòng tour mà **không cần** nhà cung cấp nào đã được hỏi. Chỗ duy nhất gộp đúng "nhà cung cấp xác nhận = đại lý được xác nhận" là dòng phòng/dịch vụ on request có đặt chỗ nhà cung cấp gắn kèm. | Không có luật cứng 3 → 4. | chặn pilot | `apps/AA-Booking/backend/app/b2b/holds.py:728-737`, `:848-851`; `apps/AA-Booking/backend/app/b2b/desk.py:328-391`; `apps/AA-Booking/backend/app/ops/supplier_bookings.py:19-26`, `:765-774` |
| Bước 4 — hoá đơn cọc khi xác nhận | Không có. AA thu đại lý bằng bản nháp quyết toán **theo tháng** (tháng trước), người bấm phát hành, hạn = ngày phát hành + 14. | Hoá đơn cọc không gắn với "mọi dòng đã xác nhận". | chặn pilot | `apps/AA-Booking/backend/app/agency_billing/drafts.py:1-8`, `:50-66`, `:313-345`; `apps/AA-Booking/backend/app/agency_billing/invoices.py:414-416` |

### 2.3 Bước 5–10 và R3 — tiền, giá cuối, đóng hồ sơ

| Quy tắc / bước | Hệ thống làm gì hôm nay | Lệch | Mức | Bằng chứng |
|---|---|---|---|---|
| R3 — giá cuối theo yêu cầu thật | Báo giá B2B tính đúng ngày, số khách theo tuổi, cách xếp phòng, tuổi trẻ em — **nhưng** từ giá hợp đồng AA đã lưu, trước khi nhà cung cấp trả lời. Sau đó khoá bằng `price_hash` và `valid_until`; khác hash là 409 `price_changed`. Đặt chỗ nhà cung cấp tạo sau confirm, net "giữ như đã bán". Desk chỉ có chấp nhận/từ chối, không có "giá mới". Chênh lệch chỉ hiện sau ở báo cáo planned vs billed (AA chịu). | Không có bước tính lại giá từ phần nhà cung cấp đã xác nhận. | chặn pilot | `apps/AA-Booking/backend/app/b2b/quotes.py:1-15`, `:366-406`; `apps/AA-Booking/CONTEXT.md:990`, `:1069-1071`, `:1488-1502`, `:1911-1914` |
| R3 — cách gọi tên giá | Giá tham khảo đã tách và ghi rõ: giá nguồn CIS chỉ là tham khảo; giá "from" ghi "Suggested retail, not your agency's price"; bảng giá đại lý ghi "Indicative: a quote is the binding price". Nhưng báo giá được gọi là **giá chốt**, CRM báo lệch khi AA lập hoá đơn khác báo giá. | Thiếu khái niệm "báo giá tạm" và "báo giá cuối sau khi nhà cung cấp xác nhận". | nên sửa | `apps/AA-Booking/CONTEXT.md:1119`, `:1190-1196`; `apps/AA-Partner/web/lib/i18n.ts:1529`, `:1579`; `apps/AA-Partner/web/lib/studio/lib.messages.ts:98`; `apps/AA-Partner/CONTEXT.md:1285-1292`, `:2314-2315` |
| Bước 5 — đại lý đặt cọc cho AA | CRM gửi confirm sau khi **khách** cọc cho đại lý, không phải sau khi đại lý cọc cho AA. Booking confirm không kiểm tiền đại lý. Chặn duy nhất: không cho giữ chỗ mới khi đại lý đang nợ quá hạn. | Sai thứ tự, không có cổng tiền. | chặn pilot | `apps/AA-Partner/CONTEXT.md:2669-2675`; `apps/AA-Booking/CONTEXT.md:1107-1109`; `apps/AA-Booking/backend/app/b2b/holds.py:308-323` |
| Bước 6 — cọc nhà cung cấp sau khi đại lý cọc | Chi trả nhà cung cấp chỉ kiểm: hoá đơn đã duyệt, không vượt số dư, hai người duyệt, khoá đổi ngân hàng. Không kiểm đại lý đã trả. Hoá đơn nhà cung cấp chỉ nhận dòng đã xác nhận, không có loại "cọc / phần còn lại". | Không có luật cứng 5 → 6. | nên sửa | `apps/AA-Booking/backend/app/ops/supplier_bills.py:942-956`; `apps/AA-Booking/backend/app/ops/bill_approvals.py:43-61`; `apps/AA-Booking/CONTEXT.md:1862-1866` |
| Bước 6 — điều khoản thanh toán nhà cung cấp | Đã lưu trong hợp đồng: `deposit_pct`, `deposit_due_days`, `balance_due_days_before`, `credit_days_after`, `cancellation_tiers` (bk-060). Có thêm một bộ thứ hai trên hồ sơ nhà cung cấp (`payment_terms`). Code chỉ đọc `child_pct`. Hạn hoá đơn nhà cung cấp gõ tay. | Dữ liệu có, chưa nối; hai bộ trùng nhau. | nên sửa | `docs/architecture/db-schema-reference.md:3554-3566`; `apps/AA-Booking/backend/app/supply/contract_terms.py:1-19`, `:69`, `:161`; `apps/AA-Booking/backend/app/b2b/components.py:298`; `apps/AA-Booking/CONTEXT.md:882-889` |
| Bước 7 — thu phần còn lại ~30 ngày trước đi | Điều khoản đại lý có `balance_days_before_departure` = 30. Nhưng phần còn lại rơi vào bản nháp tháng, chờ người phát hành, hạn +14. Đặt muộn thì ra "full" ở bản nháp tháng sau, có thể đến hạn **sau** ngày đi. | Có điều khoản, không có lịch thu đúng hạn theo từng booking. | nên sửa | `apps/AA-Booking/backend/app/agency_billing/drafts.py:331-345`; `apps/AA-Booking/backend/app/agency_billing/invoices.py:414-416`; `docs/architecture/db-schema-reference.md:1905-1918` |
| Bước 8 — voucher và trả nhà cung cấp chỉ khi đã thu đủ | Voucher sinh cho mỗi đặt chỗ nhà cung cấp đã xác nhận, không kiểm tiền. Chi trả không kiểm tiền đại lý. | Không có luật cứng 7 → 8. | chặn pilot | `apps/AA-Booking/backend/app/b2b/vouchers.py:1-19`, `:44`; `apps/AA-Booking/backend/app/ops/supplier_bills.py:942-956` |
| Bước 9 — xác nhận lại T-7 | Chỉ có việc kiểm chuẩn `pre_trip_recheck`, hạn T-14 (không phải T-7), và việc kiểm mở không chặn đổi trạng thái. Đặt chỗ nhà cung cấp không có trạng thái "đã xác nhận lại". | Không có luật cứng bước 9. | nên sửa | `apps/AA-Booking/migrations/027_trip_checks_lifecycle.sql:202`; `apps/AA-Booking/backend/app/ops/lifecycle.py:19-20` |
| Chuyến sang "On trip" khi còn dòng mở | Cổng `pre_departure` đòi trạng thái cung ứng `booked` hoặc `none`. Lỗ hổng: (a) dòng tour còn trên desk, hoặc tour giá tay / bán trước khi tách không có phần, không tính vào cung ứng → đọc là `none` → qua cổng; (b) dòng phòng/dịch vụ `available` đã xác nhận tính là `booked` dù chưa bấm Generate; (c) sau `pre_departure` vẫn gửi lại / từ chối / thêm đặt chỗ được, và cổng `on_trip` chỉ kiểm ngày. | Có cổng nhưng thủng. | chặn pilot | `apps/AA-Booking/migrations/065_tour_split_operable.sql:419-463`; `apps/AA-Booking/migrations/076_aa1037_retire_b2c.sql:428-437`; `apps/AA-Booking/backend/app/ops/supplier_bookings.py:63-66`, `:878-886`; `apps/AA-Booking/backend/app/ops/component_bookings.py:77-87` |
| Cảnh báo dòng mở trong 14 ngày trước đi | Ở T-14, job gửi **một** thông báo `gate_blocked` khi cung ứng đang `confirming`. Bỏ sót khi cung ứng đọc là `none` hoặc dòng mở lại sau `pre_departure`. Không có cảnh báo theo dòng desk gần ngày đi. | Có một phần. | nên sửa | `apps/AA-Booking/backend/app/ops/lifecycle.py:174-200`; `apps/AA-Booking/migrations/026_ops_supplier_bookings.sql:571` |
| Không có cổng tiền cho hồ sơ B2B | `not_paid` chỉ áp cho B2C. Hồ sơ B2B đi `pre_departure` → `on_trip` → `completed` theo ngày dù đại lý chưa trả. | Thiếu. | nên sửa | `apps/AA-Booking/backend/app/ops/lifecycle.py:111-113`, `:188-191` |
| Bước 10 — đóng hồ sơ | `completed` tự đặt ngày sau ngày kết thúc. Không kiểm hoá đơn nhà cung cấp đã khớp và trả, hoá đơn đại lý đã thu, lãi đã chốt. `v_cost_variance`, `v_case_profit` chỉ là báo cáo. Không có trạng thái "closed". | Thiếu bước 10. | nên sửa | `apps/AA-Booking/CONTEXT.md:1456-1460`, `:1911-1921` |
| Thay đổi — đại lý huỷ: phí đại lý | Phí huỷ lấy từ `cancellation_policies` theo tour hoặc mặc định B2B, khoá lúc confirm, tính vào bản nháp tháng. Không theo điều khoản từng đại lý (`billing_terms` không có bậc huỷ). | Bảng nói "theo điều khoản đại lý"; hôm nay là "theo tour". | nhỏ (Câu 5) | `apps/AA-Booking/CONTEXT.md:1030-1043`; `docs/architecture/db-schema-reference.md:1905-1943`; `apps/AA-Booking/backend/app/agency_billing/drafts.py:325-329` |
| Thay đổi — đại lý huỷ: phí nhà cung cấp | Gõ tay trên từng đặt chỗ bị huỷ. `cancellation_tiers` và `Terms.fee_pct()` có nhưng không ai gọi. Bản chạy thử huỷ không cho thấy AA lỗ bao nhiêu. | Có dữ liệu, chưa nối. | nên sửa | `apps/AA-Booking/backend/app/supply/contract_terms.py:69`; `apps/AA-Booking/backend/app/ops/supplier_bookings.py:797-830` |
| Thay đổi — bớt khách / đổi ngày | Bớt khách chỉ cho dòng tính theo người (`reduce_line`); phòng, xe, hướng dẫn viên trả 422. Nhà cung cấp không được hỏi lại, chỉ nhắc nhân viên. Đổi ngày: không có đường, 409 `b2b_case_managed_by_partner_api`; chỉ còn huỷ (mất phí) rồi đặt lại. | Không quay lại bước 2–4. | nên sửa | `apps/AA-Booking/backend/app/b2b/amendments.py:13-23`; `apps/AA-Booking/CONTEXT.md:1011-1014`, `:1965-1973` |
| Số liệu sẵn sàng của 893 tour | Ô KPI ghi 890 "Need hotels and services"; thanh trạng thái ghi 840 + 49 chưa vào danh mục = 889. Lệch 1 tour chưa truy được. | Số không khớp. | nhỏ | `docs/audits/2026-12-02-S302-session/booking-pricing-live/README.md:30`, `:59-62` |

### 2.4 Những "lỗ hổng" trên bảng đã cũ (một phần đã làm)

| Bảng ghi | Thực tế hôm nay | Bằng chứng |
|---|---|---|
| "Dòng tách theo đêm, không có ngày gửi / hạn / tài liệu" | **Ngày gửi đã có** (`requested_at`, `requested_by`). Thiếu hạn và tài liệu là đúng. Tách theo đêm là đúng. | `docs/architecture/db-schema-reference.md:3442-3486`, `:3519` |
| "Không có điều khoản thanh toán nhà cung cấp (hợp đồng)" | **Điều khoản đã lưu** trong hợp đồng (bk-060: cọc %, hạn cọc, hạn phần còn lại, ngày công nợ, bậc huỷ), thêm một bộ trên hồ sơ nhà cung cấp. Thiếu là **nối vào** lịch trả tiền và cổng chi. | `docs/architecture/db-schema-reference.md:3554-3566`; `apps/AA-Booking/backend/app/supply/contract_terms.py:1-19`; `apps/AA-Booking/CONTEXT.md:882-889` |
| "Chuyến tới On trip khi còn dòng nhà cung cấp mở" | **Đã có cổng** ở `pre_departure` (DB chặn khi cung ứng chưa `booked`/`none`) và thông báo T-14. Lỗi đúng là cổng **thủng** (xem 2.3), không phải không có. | `apps/AA-Booking/migrations/076_aa1037_retire_b2c.sql:428-437`; `apps/AA-Booking/backend/app/ops/lifecycle.py:174-200` |
| "890/893 tour chờ khách sạn và dịch vụ" | Số live S302: 840 ở "Add hotels & services", 49 chưa vào danh mục, 2 "Make sellable", 2 "Ready". 890 là số của ô KPI và của S270. | `docs/audits/2026-12-02-S302-session/booking-pricing-live/README.md:30`, `:59-62` |
| Nhắc nhà cung cấp | Đã có một lần nhắc nội bộ sau 2 ngày + đơn đặt hàng gửi e-mail theo nhà cung cấp. Thiếu hạn 24 h và nhắc lặp. | `apps/AA-Booking/backend/app/ops/lifecycle.py:37-41`; `apps/AA-Booking/backend/app/finance/supplier_orders.py:3-14` |
| Tour gắn DMC | `trip_plans.supplier_id` (đơn vị chạy tour) đã có từ tour pack AA-1187. Thiếu là dùng nó để gửi yêu cầu và để gắn giá trọn gói. | `apps/AA-Booking/CONTEXT.md:1226-1228` |

Đã đúng với PR-33, không cần làm lại: giá trẻ em / em bé / phụ thu phòng đơn có ở mọi lớp; phòng tính theo đêm và
kiểu phòng (FIT); báo giá thật tính đúng số khách, không dùng khung (`apps/AA-Booking/CONTEXT.md:734-736`); dòng báo
giá luôn `per_line`; giá "from" là giá mỗi khách khi đi 2 người
(`apps/AA-Booking/backend/app/catalog/trip_plan_prices.py:57`); máy trạng thái đặt chỗ nhà cung cấp có DB kiểm; huỷ
có bản chạy thử và hai người duyệt khi đổi phí; báo cáo lãi theo hồ sơ.

---

## 3. Các lát giao hàng đề xuất (theo thứ tự)

Nguyên tắc: làm cổng và thứ tự trước, tiền sau, dọn dẹp xen vào. Lát 1–4 là điều kiện để pilot đúng PR-33. Lát 4 chạy
song song với 1–3 được (khác vùng code). Mỗi lát có migration thì đi chuỗi migration → copy sang Infra → DB Migrate
apply → PR code (skill `aa-ship`), và cần review độc lập (migration/schema) trước merge.

| # | Lát | Đại lý thấy gì khác | Nhân viên AA thấy gì khác | Migration | Cỡ |
|---|---|---|---|---|---|
| 0 | **Dọn R1 (FIT)**: bỏ "đoàn từ 9 khách → on request", ẩn FOC và cọc đoàn, đổi tên "Group size bands" thành "Giá mỗi khách theo số khách (tour riêng)" trong Booking và CRM; ẩn kênh ghép đoàn khỏi danh mục B2B nếu Câu 2 theo mặc định. | Bảng giá không còn ghi "Groups of 9+ on request". | Pricing > Policy gọn hơn; tham số cũ đánh dấu "không áp dụng cho FIT". | Có, nhỏ (gỡ/ngừng seed tham số) | S |
| 1 | **Yêu cầu nhà cung cấp trước báo giá (bước 1–3)**: khi đại lý gửi yêu cầu (dòng AA trong CRM), Booking tạo ngay yêu cầu gửi nhà cung cấp từ các phần của báo giá, **gom mỗi nhà cung cấp một yêu cầu** (khách sạn gộp các đêm liền), có ngày gửi, hạn 24 h, nhắc lặp (nội bộ + e-mail nhà cung cấp), mã xác nhận. Nhà cung cấp trả lời: xác nhận / xác nhận với giá khác / từ chối. | Dòng AA có trạng thái mới "Đang chờ nhà cung cấp xác nhận" (hạn hiển thị). | Desk mới: mỗi nhà cung cấp một thẻ, đếm giờ 24 h, nút gửi lại / nhắc; không còn bấm Generate sau confirm. | Có (hạn trả lời, số lần nhắc, nhóm yêu cầu theo nhà cung cấp, đặt chỗ trước confirm) | L |
| 2 | **Cổng 3 → 4 và đổi luồng CRM**: Booking chỉ cho "AA xác nhận cho đại lý" khi mọi dòng đã có nhà cung cấp xác nhận; bỏ việc tự đổi `available` → `confirmed`; desk không chấp nhận dòng tour khi chưa có xác nhận nhà cung cấp. CRM: đại lý chỉ gửi đề xuất có giá "đã xác nhận" cho khách khi AA đã trả "đã xác nhận"; bỏ chữ "confirmed by our partner within 1 business day". | Đề xuất gửi khách chỉ khi AA xác nhận xong; nếu gửi sớm thì ghi rõ "giá tạm, chưa xác nhận". | Không còn hồ sơ "confirmed" mà nhà cung cấp chưa ai biết. | Có, nhỏ (trạng thái yêu cầu/hồ sơ) | M |
| 3 | **Giá cuối từ nhà cung cấp (R3)**: báo giá ban đầu gọi là "báo giá tạm"; khi mọi dòng xác nhận, Booking tính lại từ net đã xác nhận + cùng quy tắc lời → "báo giá cuối" có hash mới; đại lý phải chấp nhận lại nếu giá tăng (Câu 4). CRM đổi chữ "binding price" và cờ lệch giá. | Thấy hai mức: tạm và cuối; được thông báo khi giá cuối khác. | Chênh lệch giá nhà cung cấp không còn bị AA "nuốt" âm thầm. | Có, nhỏ (loại báo giá / net đã xác nhận) | M |
| 4 | **Giá trọn gói DMC (bước 0)**: loại giá mới "package" cho một tour, gắn nhà cung cấp (DMC, mặc định `trip_plans.supplier_id`), giá net mỗi khách theo cách ở phòng (đôi/đơn), trẻ em, em bé, phụ thu phòng đơn, thời hạn và mùa; nhập qua file giá hiện có. Báo giá sinh **một phần cho mỗi dòng** gửi DMC, nên đi được lát 1. Readiness coi "có giá trọn gói" là đủ. Sửa luôn lệch 1 tour ở ô KPI. | Nhiều tour hơn có giá để yêu cầu. | File giá có sheet "Package rates"; 840 tour có đường thoát không cần tách từng ngày. | Có | L |
| 5 | **Tiền đại lý theo từng booking (bước 4, 5, 7)**: khi AA xác nhận, tự phát hành hoá đơn cọc theo điều khoản đại lý (không chờ bản nháp tháng); hoá đơn phần còn lại tự lập ở T-30 (hoặc ngay nếu đặt muộn); hạn trả cọc theo Câu 5. Bản nháp tháng chỉ giữ phí SaaS và phí huỷ. | Nhận hoá đơn cọc ngay khi được xác nhận, phần còn lại đúng ~30 ngày trước đi. | Không phải đợi đầu tháng để thu cọc. | Có (lịch thu theo booking) | M |
| 6 | **Tiền nhà cung cấp (bước 6, 8 phần trả tiền)**: hợp nhất hai bộ điều khoản thanh toán nhà cung cấp về hợp đồng; lập lịch cọc/phần còn lại cho nhà cung cấp từ điều khoản; chi trả bị chặn khi đại lý chưa trả khoản tương ứng (cọc trước cọc, đủ trước đủ); hoá đơn nhà cung cấp có loại cọc/phần còn lại. | Không đổi. | Màn chi trả báo rõ "chờ đại lý trả cọc"; hạn trả nhà cung cấp tự tính. | Có | M |
| 7 | **Cổng trước chuyến đi (bước 8 voucher, 9, cảnh báo 14 ngày)**: voucher chỉ phát khi đại lý trả đủ và mọi dòng đã xác nhận; trạng thái "đã xác nhận lại" trên đặt chỗ nhà cung cấp, việc xác nhận lại ở T-7 chặn `on_trip`; tính dòng tour không có phần và dòng desk mở vào trạng thái cung ứng; cổng `on_trip` kiểm lại cung ứng; khoá thêm/gửi lại đặt chỗ sau `pre_departure` (trừ thay thế có lý do); cảnh báo mỗi ngày cho dòng mở trong 14 ngày trước đi. | Voucher đến sau khi trả đủ. | Danh sách "cần xác nhận lại T-7" và "dòng mở < 14 ngày". | Có (view cung ứng + guard DB) | M |
| 8 | **Đóng hồ sơ (bước 10)**: trạng thái "closed" sau `completed`, chỉ vào được khi hoá đơn nhà cung cấp khớp và đã trả, hoá đơn đại lý đã thu, lãi đã chốt (ghi số lãi cuối). | Không đổi. | Danh sách "chờ đóng" với lý do còn thiếu. | Có | M |
| 9 | **Thay đổi sau xác nhận**: phí huỷ nhà cung cấp tính từ `cancellation_tiers` (gọi `Terms.fee_pct`), bản chạy thử huỷ hiện "phí đại lý − phí nhà cung cấp"; phí huỷ đại lý lấy theo Câu 5; bớt khách / đổi ngày → tạo yêu cầu sửa, quay lại bước 2–4 với nhà cung cấp, báo giá cuối mới; nhà cung cấp từ chối → desk gợi ý nhà cung cấp/khách sạn thay thế cùng hạng, gửi đại lý chọn. | Có nút "đổi ngày / bớt khách" thay vì chỉ có huỷ; nhận phương án thay thế khi bị từ chối. | Không còn gõ tay phí huỷ nhà cung cấp. | Có | L |

---

## 4. Câu hỏi chỉ chủ doanh nghiệp trả lời được (tối đa 5)

Mỗi câu có mặc định để đội bắt đầu làm luôn; chủ doanh nghiệp đổi sau được (mọi giá trị là tham số sửa trên trang
admin, theo nguyên tắc "thresholds editable in admin").

1. **"Không giá đoàn" có nghĩa là bỏ khung giá theo số khách không?**
   Mặc định: **giữ** giá mỗi khách theo số khách (1, 2, 3, 4, 5-7, 8-10, 11+) vì tour riêng thì xe và hướng dẫn viên
   chia cho số người đi; chỉ đổi tên thành "giá mỗi khách khi đi N người (tour riêng)". Bỏ "từ 9 khách thì on
   request", bỏ FOC và cọc đoàn. (Chính chủ DN chọn các khung này ngày 23/11, `docs/adr/0005-pricing-and-supplier-rates.md:16-19`.)
2. **Còn bán tour ghép đoàn (ngày khởi hành cố định) cho đại lý không?**
   Mặc định: **không** trong pilot B2B; ẩn kênh `fixed_departure` khỏi danh mục, giữ code ngủ để bật lại sau.
3. **Dòng nào cần nhà cung cấp trả lời trước khi đại lý báo giá cho khách?**
   Mặc định: **mọi dòng**. Riêng phòng khách sạn có hợp đồng free sale / allotment còn chỗ được coi là "nhà cung cấp
   đã xác nhận theo hợp đồng" (xác nhận ngay, vẫn lưu đặt chỗ và mã sau). Hạn trả lời 24 h, nhắc sau 12 h và 20 h.
4. **Giá nhà cung cấp xác nhận khác giá tạm thì sao?**
   Mặc định: giá cuối = net đã xác nhận + cùng mức lời AA. Giá **giảm** thì áp luôn. Giá **tăng** bất kỳ thì đại lý
   phải bấm chấp nhận lại trước khi AA xác nhận; không chấp nhận thì huỷ yêu cầu, không mất phí.
5. **Tiền cọc và phí huỷ của đại lý theo gì?**
   Mặc định: cọc 30 % (điều khoản hiện có), hạn trả 3 ngày làm việc sau khi AA xác nhận; quá hạn thì nhắc và báo
   nhân viên, **không** tự huỷ. Phí huỷ của đại lý: lấy theo điều khoản đại lý nếu có, nếu không thì theo chính sách
   huỷ của tour như hôm nay.

Không hỏi chủ DN (việc của tech lead): lưu văn bản xác nhận của nhà cung cấp có trái DM-6.8 không (gợi ý: văn bản
nhà cung cấp không chứa dữ liệu cá nhân khách thì cho phép, kèm kiểm tra loại file và quét nội dung); ADR 0005b
(Q8, Q9) cần sửa đổi theo R1; ADR hệ sinh thái cho luồng "báo giá tạm → báo giá cuối" vì đụng hai repo (Booking + CRM).

---

## 5. Nháp issue Linear (CHƯA tạo)

Theo `skill/aa-linear-issue`: hỏi Nghiệp trước khi tạo; mỗi issue gắn một project; Linear gói Free.

**Slice 0 — Retire group rules from FIT pricing (PR-33 R1)**
- Problem: Parties of 9+ are forced to on request, and FOC, group deposit and "Group size bands" read as group pricing, which PR-33 R1 rules out.
- Scope: Retire `group_on_request_min_pax`, `foc_one_per_pax`, `group_deposit_*`; relabel pax bands as per-person price for N travellers (private tour) in Booking and CRM; hide the `fixed_departure` channel from the B2B catalog.
- Done when: A live B2B quote for 10 travellers is `available`/`on_request` by data only; tariff and CRM show no group wording; Pricing > Policy lists no group params.

**Slice 1 — Request suppliers before the agency quotes (pipeline steps 1-3)**
- Problem: Supplier bookings are created only after AA confirms the agency, so no supplier confirms price or operability before the client is quoted.
- Scope: On an AA line request from the CRM, create one supplier request per supplier from the quote parts (consecutive hotel nights merged), with sent date, 24 h due time, repeated reminders (staff + supplier e-mail), ref, and answers confirm / confirm at new net / decline.
- Done when: A live CRM request creates supplier requests before any hold confirm; overdue requests raise reminders; the agency line shows "Waiting for supplier" with the due time.

**Slice 2 — Gate AA confirmation on all supplier lines (step 3 to 4)**
- Problem: AA confirms the case to the agency (and flips available lines) before any supplier answer; the desk accepts tour lines with no supplier booking.
- Scope: Booking confirm and desk accept refuse until every line has a confirmed supplier request; remove the auto flip of available lines; CRM sends the client a final proposal only after AA confirms and drops the "confirmed by our partner within 1 business day" copy.
- Done when: A live confirm with one unconfirmed supplier line returns a 409 with the open lines; the CRM client page shows no unconfirmed AA line as bookable.

**Slice 3 — Final quote from confirmed supplier nets (PR-33 R3)**
- Problem: The B2B quote is locked as the binding price from stored contract rates; a supplier price change is absorbed as variance.
- Scope: Mark the first quote as an estimate; when all supplier lines confirm, re-price from confirmed nets with the same rule; require agency re-acceptance on any increase; update CRM wording and the price-mismatch flag.
- Done when: A live request whose supplier confirms a higher net produces a final quote with a new hash that the agency must accept before AA confirms.

**Slice 4 — DMC package rate (pipeline step 0)**
- Problem: A tour priced by a DMC as a whole package cannot be sold without a day-by-day breakdown; 840 of 893 tours sit at "Add hotels & services".
- Scope: Package rate per tour and supplier (default `trip_plans.supplier_id`): per-person net by room basis, child, infant, single supplement, validity and seasons; workbook sheet; one quote part per line routed to the DMC; readiness counts it; fix the 890 vs 889 KPI gap.
- Done when: A tour with only a package rate quotes live, creates one supplier request to the DMC, and shows as Ready.

**Slice 5 — Per-booking agency deposit and balance invoices (steps 4, 5, 7)**
- Problem: AA bills the agency through a monthly draft, so there is no deposit invoice at confirmation and the balance can fall due after departure.
- Scope: Issue the deposit invoice on AA confirm from the agency terms; issue the balance invoice at departure minus `balance_days_before_departure` (or at once for late bookings); configurable due days; monthly draft keeps SaaS and fees only.
- Done when: A live confirm issues a deposit invoice the same day; a booking 20 days out gets one full invoice due before departure.

**Slice 6 — Supplier payment schedule and payout gate (steps 6, 8)**
- Problem: Supplier contract payment terms are stored but unused, two term sets overlap, and payouts never check the agency has paid.
- Scope: Merge supplier payment terms into the contract terms; derive supplier deposit/balance due dates; add deposit/balance bill kinds; block a supplier payout until the matching agency payment is recorded.
- Done when: A live payout for a case with an unpaid agency deposit is refused with a clear reason; supplier due dates come from the contract.

**Slice 7 — Pre-travel hard gates (steps 8 voucher, 9, 14-day alert)**
- Problem: Vouchers ignore payment, there is no T-7 reconfirm, and tour lines without parts or open desk lines let a case pass pre_departure and on_trip.
- Scope: Vouchers only when agency fully paid and all lines confirmed; reconfirmed state on supplier bookings with a T-7 gate on on_trip; supply state counts part-less tour lines and open desk lines; on_trip guard re-checks supply; daily alert for open lines within 14 days of travel.
- Done when: Live tests show a case with an open tour line blocked at pre_departure, a case without T-7 reconfirm blocked at on_trip, and voucher download refused while unpaid.

**Slice 8 — Case close and settlement (step 10)**
- Problem: A case becomes completed by date only; nothing checks bills matched, payments in, or margin settled.
- Scope: Add a closed state after completed, entered only when supplier bills are matched and paid, agency invoices are paid, and final margin is recorded; staff list of cases waiting to close with reasons.
- Done when: A live completed case with an unpaid supplier bill cannot close, and closes once the bill is paid, storing the final margin.

**Slice 9 — Changes after confirmation (cancel fees, pax/date amend, decline alternatives)**
- Problem: Supplier cancel fees are typed by hand, fewer travellers or new dates have no path back through suppliers, and a supplier decline is final.
- Scope: Compute supplier fees from `cancellation_tiers` (wire `Terms.fee_pct`) and show AA net loss in the cancel dry run; agency fee from agency terms with tour fallback; amend request (pax/dates) that re-runs steps 2-4 and issues a new final quote; on decline, offer same-class alternatives for the agency to choose.
- Done when: A live amend for new dates re-requests suppliers and yields a new final quote; a live cancel dry run shows agency fee, supplier fee and AA net.
