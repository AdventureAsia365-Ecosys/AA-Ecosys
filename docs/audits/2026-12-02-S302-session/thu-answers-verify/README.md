# Đối chiếu trả lời của chị Thư (02/12) với hệ thống hôm nay

Phiên S302, 02/12/2026. Rà soát chỉ đọc code trên `master`: không sửa code, không ECS exec, không gọi trả phí.
Nguồn trả lời: [`docs/research/business-owner/answers-2026-12-02.md`](../../../research/business-owner/answers-2026-12-02.md)
(13/15 câu đã trả lời). Pipeline 11 bước (bước 0 đến 10, sheet "AA B2B Booking Pipeline" gắn trên Jira PR-33):
[`docs/research/business-owner/pr33-b2b-pipeline.md`](../../../research/business-owner/pr33-b2b-pipeline.md), đã đối chiếu
code ở [`../pr33-b2b-pipeline-gap/README.md`](../pr33-b2b-pipeline-gap/README.md) và thành issue AA-1355 (epic) + AA-1356…1365.

Mọi dẫn chứng là `file:dòng` trên `master` ngày 02/12. Số liệu chưa kiểm live thì ghi "chưa kiểm live".

## 0. Đã rà tới đâu (trả lời thẳng câu "đã rà kỹ chưa")

Chưa phải cả 15 câu đều được đối chiếu với code. Tình trạng thật:

| Câu | Nội dung | Đã đối chiếu code? | Việc |
|---|---|---|---|
| 1 | Pilot đầu tiên | Không cần (chị chọn "chưa") | Không làm gì |
| **2** | Giá tour gồm khách sạn + bữa ăn, giá tham khảo | **Có, mục 1 dưới đây** | AA-1360, AA-1359 + 1 issue mới |
| 3 | Trang bảo mật / QR authenticator | Có ở bước trước (lập issue) | AA-1366 |
| 4, 5, 6 | Pháp nhân, luật sư, luật pháp lý | Không cần (chưa quyết / không trả lời, giữ mặc định) | Không làm gì |
| 7 | Hai điều khoản đoàn | Có, trong audit pipeline | AA-1356 |
| 8 | Nội dung đại lý và Jev | **Chưa đối chiếu code ở bước này** | Chỉ giải thích trên Jira; nên kiểm nhanh không có đường gửi nội dung đại lý sang Jev |
| **9** | Không áp bảng giá phần mềm lúc đầu | **Có, mục 2** | 1 issue mới |
| 10 | Điều kiện booking: dùng như đang chạy | Không cần (giữ, đưa vào bộ luật sư) | Không làm gì |
| **11** | CRM tính theo người dùng | **Có, mục 3** | 1 issue mới (nhỏ) |
| 12 | Tour bị giữ: giao 1 nhân viên | Có ở bước trước (lập issue) | AA-1368 |
| 13 | Ảnh tour: định dạng import | Có ở bước trước (lập issue) | AA-1367 |
| **14** | Ai duyệt chất lượng viết / giọng thương hiệu | **Có, mục 4** | 1 issue mới (chặn pilot nếu đại lý có TripPlanner) |
| 15 | Quản lý đại lý (treo, kết thúc, khôi phục) | **Chưa** (chị muốn xem demo live trước) | Làm demo ngắn rồi mới chốt |

Pipeline 11 bước: đã đối chiếu từng bước với code (audit `pr33-b2b-pipeline-gap`), các lệch đã thành AA-1356…1365.
Lưu ý số liệu: sheet của chị ghi "890 of 893 tours" chờ khách sạn và dịch vụ, audit S302 ghi 840/893. Hai số chưa được kiểm
live lại.

---

## 1. Câu 2: tour ưu tiên và giá đại lý

**Chị Thư nói.** Giá mỗi tour đã gồm khách sạn và bữa ăn; xem lại trong Booking. Giá là tham khảo cho người mua, không phải giá cuối.

**Hệ thống hôm nay.**
- Booking chỉ bán giá đại lý theo hai cách:
  - **Theo thành phần (mặc định):** cộng phòng khách sạn mỗi đêm (có loại bữa RO/BB/HB/FB/AI, mặc định BB) và các dịch vụ,
    gồm cả bữa ăn (`apps/AA-Booking/backend/app/b2b/components.py:1-32`; `apps/AA-Booking/CONTEXT.md:1744-1748`;
    `docs/architecture/db-schema-reference.md:4222-4236`).
  - **Giá nhập tay:** chỉ cho tour không có thành phần. Giá này không gắn nhà cung cấp (`net_cost_usd` = 0 nếu không nhập)
    (`apps/AA-Booking/backend/app/b2b/hand_price.py:3-9`, `:30-31`; `db-schema-reference.md:2929-2955`). Đặt chỗ nhà
    cung cấp chỉ sinh từ thành phần (`apps/AA-Booking/backend/app/b2b/quote_parts.py:1-8`).
- Giá trong Excel nguồn của CIS chỉ là giá tham khảo. Booking lưu `reference_price_raw/amount/currency` và không bao giờ
  dùng để bán (`docs/adr/0005-pricing-and-supplier-rates.md:79-82`; `apps/AA-CIS-App/api/migrations/403_tour_price_reference_view_v2.sql:23-24`;
  `db-schema-reference.md:4377-4379`; `apps/AA-Booking/CONTEXT.md:1190-1195`).
- Bảng giá đại lý (Booking `GET /tariff` + CSV, trang "AA prices" của CRM) **không ghi giá gồm gì**: không khách sạn, loại bữa
  hay bữa ăn (`apps/AA-Booking/backend/app/b2b/tariff.py:158-179`, `:701-734`; `apps/AA-Partner/web/components/aaTariff/AaTariffView.tsx:167-184`).
  Chỉ đề xuất CRM gửi khách mới có danh sách Included/Not included lấy từ chữ CIS (`apps/AA-Partner/api/app/proposals/inclusions.py:12-13`, `:142-157`).
- CRM đang ghi "Indicative: a quote is the binding price" và "…the quote is the final price" (`apps/AA-Partner/web/lib/i18n.ts:1529`, `:1579`).
- Cảnh báo trùng bữa tối `double_dinner` chỉ là cảnh báo, giá không đổi (`components.py:28-31`, `:470-497`), và không màn hình nào hiện
  nó (grep `double_dinner` trong AA-Partner api/web và Booking frontend: không thấy).

**Đã khớp.** Giá nguồn chỉ là tham khảo. Trang AA prices đã ghi "Indicative". Giá theo thành phần có gồm khách sạn (kèm loại bữa) và bữa ăn.
Giá nhập tay và giá theo thành phần loại trừ nhau trên một tour, nên hiện không có chỗ nào tính trùng. Đại lý không tự thêm được khách sạn
hay bữa ăn (dịch vụ riêng của đại lý chỉ là flight/insurance/visa/fee, `db-schema-reference.md:6187`).

**Lệch.**

| Lệch | Mức | Đã có issue? |
|---|---|---|
| Chưa có "giá trọn gói DMC" đã gồm khách sạn + bữa và gắn nhà cung cấp, nên phần lớn tour kẹt ở "Add hotels & services" | chặn pilot | **AA-1360** |
| CRM gọi báo giá là "binding"/"final", ngược ý "giá tham khảo" | chặn pilot | **AA-1359** (gồm đổi chữ CRM) |
| Bảng giá đại lý không nói giá gồm khách sạn/bữa gì | nên sửa | Mới (issue A) |
| Không có bước so chữ "Inclusions" của CIS với khách sạn/bữa đã định giá (vd. CIS ghi "4 dinners" mà thành phần không có bữa tối) | nên sửa | Mới (issue A) |
| `double_dinner` không hiện ở đâu; AA-1360 chưa ghi luật "giá trọn gói và giá theo thành phần không cùng tính trên một tour" | nên sửa | Mới (issue A) cho phần hiển thị; luật loại trừ nên **thêm vào AA-1360** (comment), không tạo issue riêng |
| Booking bỏ `reference_basis` khi lưu giá tham khảo | nhỏ | Không tạo issue (giá tham khảo không bán) |

**Việc.** Comment vào AA-1360 thêm điều kiện loại trừ; tạo issue A (dưới) cho phần "giá gồm gì" và kiểm chữ Inclusions.

---

## 2. Câu 9: giá gói phần mềm cho đại lý

**Chị Thư nói.** Lúc đầu không áp bảng giá, để đại lý dùng và có số liệu dùng thật; giữ bảng giá 16/11 làm tham khảo.

**Hệ thống hôm nay.**
- Đường miễn phí duy nhất là cờ pilot: `bill_free = is_pilot AND pilot_free`
  (`apps/AA-CIS-App/api/migrations/444_aa1116_catalog_billing_discount.sql:88-91`; setting `cis.billing.pilot_free`, `436_aa1116_billing_policy_settings.sql:67`).
  Chỉ được **một** tenant pilot (`354_*.sql:144`, index `tenants_one_pilot_key`) và chỉ trên Dev (`apps/AA-CIS-App/services/tenant_account/dev_guard.py:43-45`).
- Đại lý khác: hết 14 ngày dùng thử (hoặc ngay nếu tạo không có trial, `provision.py:11-12`, `:279`), worker Booking mỗi ngày soạn
  nháp hoá đơn phí phần mềm theo giá niêm yết (`apps/AA-Booking/backend/app/agency_billing/drafts.py:10`, `:229-240`, `:701-720`;
  `apps/AA-Booking/backend/app/main.py:180-181`). Nháp do người bấm phát hành; không trừ thẻ tự động (`drafts.py:1-4`; `invoices.py:392-445`).
- Hết trial mà chưa ghi nhận thanh toán thì chuyển `past_due` (`apps/AA-CIS-App/services/tenant_account/lifecycle.py:50-66`);
  hoá đơn đã phát hành quá hạn có thể dẫn tới treo tài khoản lý do `billing` (`billing.py:103-114`).
- Trang bán hàng ghi "Public prices, in USD", "Invoiced monthly or yearly", ưu đãi founding 30 %
  (`apps/AA-Website/site/index.html:9`, `:59`, `:441-509`, `:547-548`; `content/pricing.json:6-18`). Thẻ Billing trong
  Content studio ghi "Your monthly bill" với tổng theo giá niêm yết (`apps/AA-Partner/web/app/(studio)/portal/_components/account.messages.ts:432`, `:451`).
- Sổ pháp lý ghi ngày 02/12: bảng giá option B "là bảng giá lúc ra mắt" (`docs/legal/register.md:334`).

**Đã khớp.** Giá 16/11 là dữ liệu sửa được, có version và audit (`plans.py:412-424`). Không có trừ tiền tự động. Cơ chế "miễn phí
nhưng giữ giá niêm yết trong dòng hoá đơn" đã có cho pilot (`drafts.py:33-34`, `:244-249`; `quote.py:29`, `:109`, `:213`).
Hạn mức AI không phụ thuộc phí gói (`apps/AA-CIS-App/shared/cost_guard.py:603-617`). Trang điều khoản đã ghi giá trên site không
phải đề nghị ràng buộc (`apps/AA-Website/site/terms.html:50-51`).

**Lệch.**

| Lệch | Mức | Đã có issue? |
|---|---|---|
| Không có công tắc toàn nền tảng "phí gói = 0, giá chỉ để tham khảo" cho mọi đại lý; chỉ 1 pilot trên Dev được miễn | nên sửa (phải xong trước đại lý thứ hai hoặc go-live) | Mới (issue B) |
| Hết trial bị `past_due`, có thể treo vì "chưa trả" một khoản lẽ ra miễn phí | nên sửa | Mới (issue B) |
| Trang bán hàng và thẻ Billing trình bày bảng 16/11 như giá đang áp dụng | nên sửa | Mới (issue B) |
| Sổ pháp lý + ADR 0019 ghi ngược quyết định của chị | nhỏ | Mới (issue B, phần tài liệu) |
| Cách lách không cần code (giá thoả thuận 0 từng đại lý, hoặc sửa giá gói về 0) đều mất mát: Enterprise có giá sàn, ghế thêm vẫn tính, sửa về 0 thì mất giá tham khảo | nhỏ | Ghi chú trong issue B |

Ghi chú: Câu 1 chị chọn "chưa pilot", nên hôm nay chưa có đại lý thật nào bị tính tiền. Vì vậy mức là "nên sửa", không phải "chặn pilot".

---

## 3. Câu 11: đại lý tự nối CRM riêng; giá CRM theo người dùng

**Chị Thư nói.** Như hiện tại: chỉ mở khi đại lý yêu cầu. Xem Odoo; giá dùng CRM phải tính theo người dùng vì đại lý có thể có 1, 2 hoặc 3 người.

**Hệ thống hôm nay.**
- "Chỉ mở API khi đại lý hỏi" đã là luật (`docs/adr/0019-b2b-only-ecosystem-model.md:217`).
- CRM đã tính theo ghế (người dùng): Core 19, Pro 29 USD/ghế/tháng (`ADR 0019:318`, `:350-351`); `shared.plan.price_unit` có `seat`
  (`db-schema-reference.md:14344-14368`). CRM chặn mời quá số ghế, trả `member_limit_reached` (`apps/AA-Partner/api/app/members/team.py:90-95`, `:287-291`).
- **Nhưng** tối thiểu 3 ghế: `seats_min = 3` (`ADR 0019:351`; `apps/AA-Website/content/pricing.json:14`). Tạo đại lý xin ít hơn thì bị nâng lên 3
  (`apps/AA-CIS-App/services/tenant_account/provision.py:398-403`); tính tiền `max(seats, seats_min, 1)` (`drafts.py:185-189`; `quote.py:148-157`).
  Đại lý 1 người vẫn trả cho 3 ghế (57 USD/tháng trên Core thay vì 19). Giá trị `seats_min` live chưa kiểm (là dữ liệu trên trang Plans).

**Đã khớp.** Luật mở API theo yêu cầu; tính theo ghế; đếm và chặn ghế; giá và giới hạn đều sửa được trên trang admin; đã có số liệu dùng thật
để định giá sau (`apps/AA-Partner/api/app/ops/console.py:140-143`; KPI `K-CRM05-SEAT-USE`, `apps/AA-CIS-App/services/reports/registry/kpis.yaml:951-956`).

**Lệch.**

| Lệch | Mức | Đã có issue? |
|---|---|---|
| Tối thiểu 3 ghế, ngược "1, 2 hoặc 3 người" | nên sửa (không chặn pilot vì Câu 9: chưa thu phí) | Mới (issue C) |
| Ghế tính tiền là số staff đặt tay, không phải số người thật trong CRM | nhỏ | Ghi trong issue C (định nghĩa "người dùng") |
| Không tính theo ngày khi đổi số ghế giữa tháng | nhỏ | Không tạo issue |
| Chưa định nghĩa "người dùng" (assistant, lời mời đang chờ có tính không) | nhỏ | Trong issue C |
| CRM chỉ mua kèm gói Content, không mua riêng như Odoo | nhỏ (câu hỏi thiết kế gói) | Không tạo issue, đưa vào việc định giá sau |
| Repo chưa có số liệu giá Odoo (bản so sánh Odoo chỉ so tính năng plugin) | nhỏ | not found; không tạo issue |

---

## 4. Câu 14: ai duyệt chất lượng viết và giọng thương hiệu

**Chị Thư nói.** Ở production mỗi đại lý đọc và duyệt nội dung mang thương hiệu của mình; trên Dev chị test và đọc.

**Hệ thống hôm nay.**
- **Bài T9 (blog WordPress, post Facebook):** đại lý luôn tự bấm Publish, không tự đăng, không có tầng AA duyệt chen vào
  (`apps/AA-CIS-App/api/routers/v1_publish.py:6-9`, `:493-550`; `apps/AA-Partner/web/app/(studio)/portal/_components/PublishPendingList.tsx:113`).
  Chỉ owner/editor được đăng, viewer không (`apps/AA-CIS-App/api/middleware/tenant_role.py:7-12`, `:59-64`). Bài "held" chỉ owner được
  "Publish anyway" và có audit (`v1_publish.py:427-455`, `:588-599`).
- **Bài viết lại tour T2 (lên trang TripPlanner của đại lý):** bản `ai_generated` đã qua QA T3 thì **tự lên public** mang thương hiệu đại lý,
  không cần đại lý bấm gì (policy `catalog_owner_tenant_text_read`, `db-schema-reference.md:12196`;
  `apps/AA-CIS-App/api/migrations/404_tenant_tour_catalog_view.sql:17-27`; `apps/AA-TripPlanner-Web/backend/browse/tenant_tours.py:6`, `:31`).
  API có approve/reject (`apps/AA-CIS-App/api/routers/v1_tours.py:1282-1283`, `:1409-1418`) nhưng Content studio chỉ gửi `edit`
  (`apps/AA-Partner/web/app/(studio)/portal/_components/catalogApi.ts:99-106`), dù dashboard quảng cáo "approve, edit, export"
  (`dashboard.messages.ts:54`, `:110`). ADR 0019 (amendment S278) ghi câu này đang chờ tech lead chốt (`docs/adr/0019-b2b-only-ecosystem-model.md:131`;
  migration 404:50-52). Trả lời của chị chính là câu chốt.
- Không có setting từng đại lý "tự đăng hay bắt duyệt"; cột `shared.tenants.skip_hitl` có nhưng không code nào đọc (`db-schema-reference.md:15551`).
- Dev và production chạy cùng logic. Trên Dev chị đọc được bài qua Tenant QA / Writing Lab (`apps/AA-CIS-App/docs/context/staff-roles.md:67`).

**Đã khớp.** T9 đúng ý chị: đại lý đọc rồi tự đăng. Bản T2 cần xem lại / QA fail không bao giờ lên public (migration 404:24-29).
Bản đại lý tự sửa thắng bản AI mới hơn (404:20-21, `:33-35`). Nháp AI trong CRM do người gửi (`apps/AA-Partner/CONTEXT.md:759-761`, `:779-781`).

**Lệch.**

| Lệch | Mức | Đã có issue? |
|---|---|---|
| Bài T2 của AI lên trang TripPlanner của đại lý mà đại lý chưa duyệt | chặn pilot (với đại lý có add-on TripPlanner) | Mới (issue D) |
| Content studio không có nút Duyệt / Từ chối cho T2; dashboard ghi sai "approve" | chặn pilot (cùng điều kiện) | Mới (issue D) |
| Không có setting từng đại lý; `skip_hitl` bỏ không | nên sửa | Mới (issue D) |
| Đại lý không thấy bản T2 nào đang live (badge gộp mọi trạng thái thành "done", `workStatus.tsx:41-48`, `:69-75`) | nên sửa | Mới (issue D) |
| Không có maker-checker trong đại lý (editor đăng T9 không cần owner) | nhỏ | Không tạo issue (chị nói "mỗi đại lý duyệt", hiện chấp nhận được) |
| Dev và production cùng luật | nhỏ | Không cần code (là quy trình) |

---

## 5. Bản nháp issue Linear (chỉ lệch thật, chưa tạo)

Đối chiếu trùng với AA-1355…1368 (AA-1355 epic PR-33; AA-1356…1365 các lát pipeline; AA-1366 trang Security; AA-1367 ảnh tour;
AA-1368 Review Queue):

| # | Issue nháp | Project | Ưu tiên | Trùng với issue có sẵn? |
|---|---|---|---|---|
| A | [Booking + CRM] Show what an AA tour price includes; check CIS inclusions against priced hotels and meals | TripPlanner & AA-Booking | 3 | **Chồng một phần** AA-1360 (giá trọn gói) và AA-1359 (chữ "binding/final"). Issue A chỉ giữ phần không nằm trong hai issue đó. Luật "giá trọn gói và giá thành phần loại trừ nhau" → **comment vào AA-1360**, không tạo mới. |
| B | Launch pricing: plan fees at zero (reference only) for every agency, keep the list and AI caps | CIS Core — Pipeline, LLM & Platform | 2 | Không trùng |
| C | CRM per-user pricing: allow 1 or 2 seats (drop the 3-seat minimum) | Partner CRM — AA-Partner | 4 | Không trùng |
| D | Agency approval before AI tour text goes live on its TripPlanner site | CIS Portal — Admin & Tenant UI | 2 | Không trùng |

Không tạo issue cho: Câu 2 (giá trọn gói → AA-1360; chữ báo giá → AA-1359), Câu 3 (AA-1366), Câu 7 (AA-1356), Câu 12 (AA-1368),
Câu 13 (AA-1367). Câu 8 và Câu 15 chưa đối chiếu code ở bước này (xem mục 0).

Nội dung đầy đủ (Problem / Scope / Done when / Related, tiếng Anh) nằm trong khối JSON mà bước này trả về cho phiên điều phối.
Tóm tắt "Done when" kiểm được live:

- **A:** `GET /booking/b2b/v1/tariff` cho đại lý E2E trả khối `includes` (vd. "4 nights BB, 2 dinners") và CSV có cột tương ứng; trang
  /aa-tariff của CRM hiện tóm tắt đó; price workbench trên Dev liệt kê ít nhất một tour bị gắn cờ "inclusions not priced"; báo giá live có
  đêm HB + dịch vụ bữa tối hiện cảnh báo double-dinner ở Booking staff và dòng báo giá CRM.
- **B:** setting `reference_only` trên Dev qua maker-checker; lượt chạy SaaS cho tenant demo cho nháp tổng 0.00 và vẫn ghi giá niêm yết trong dòng;
  `GET /v1/billing` trả `monthly_total = "0.00"`; tenant demo hết trial thành `active` chứ không `past_due`; trang bán hàng ghi "reference prices";
  sổ pháp lý + ADR 0019 ghi quyết định 02/12.
- **C:** tenant tổng hợp có CRM Core 1 ghế: báo giá 1 × 19.00 USD, nháp Booking đúng 1 ghế, lời mời thứ hai bị từ chối `member_limit_reached`;
  trang bán hàng không còn "at least 3 seats", bộ tính xuống được 1 ghế.
- **D:** trên Dev, bản T2 mới (`ai_generated` + QA pass) của đại lý bật duyệt không hiện trên `/{slug}/plan`; bấm Approve trong studio thì hiện,
  Reject thì ẩn, viewer nhận 403; tắt setting thì tự hiện và có audit.
