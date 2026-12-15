# AA-1417 — Kiểm kê màn hình và API đọc / ghi một tour (CIS, Booking, CRM / Content studio)

Phần (1) của [README](README.md). Nguồn: code `origin/main` ngày 15/12/2026 (CIS `c762b6bb7`, Booking `98613035`,
Partner `797275d0`), đọc tại chỗ, không gọi API live:

- CIS: quyền trang `frontend/lib/rbac.ts` (`PAGE_RULES`), quyền route `api/core/staff_authz.py` (`POLICY`; GET không có
  dòng nào thì mặc định `content.read`), nhóm menu `frontend/lib/adminIa.ts`, quy định của nhân viên content
  `docs/context/content-role-charter.md`.
- Booking: `frontend/lib/rbac.ts` (`PAGE_RULES`), quyền theo route trong `backend/app/routers/*.py` (alias `Can*` =
  `require("<capability>")`), ma trận vai trò `frontend/lib/rbac.permissions.fixture.json`.
- CRM / Content studio: `docs/catalogue/features.yaml` (CRM-F013, F027, F042), `CONTEXT.md` của AA-Partner.

Cột **"Chị ấy (preset)"** là preset **Content + B2B desk** (`content_b2b_desk`): CIS `custom_content_writer` + Booking
`custom_b2b_desk` (Sales trừ `bill.read`), không có vai trò CRM. Ký hiệu: **W** ghi được, **R** chỉ đọc, **A** gửi đi
chờ duyệt (API trả 403 `approval_required` hoặc giữ bản chờ duyệt), **–** không mở được.

Quy ước vai trò CIS: `admin` (tech lead và business owner, preset `business_owner`), `content_lead`, `content`,
`tenant_qa`, `customer_success`, `support`, `finance`, `ai_ops`, `viewer`. Booking: `admin`, `sales`, `contracting`,
`content_creator`, `finance`.

## 1. CIS admin (`aa-cis.lumiguides.it.com`) — 22 trang chạm vào tour

| # | Trang | Việc làm với tour | Mở trang cần | Ghi cần (API chính) | Chị ấy |
|---|---|---|---|---|---|
| 1 | `/admin/today`, `/admin/today/to-publish` | Hàng việc: Review Queue, bản nháp gửi duyệt (`content_to_publish`), ảnh, place cards | một trong `MY_WORK_CAPS` | – (`GET /admin/my-work/summary`, `/admin/my-work/content-to-publish`) | R |
| 2 | `/admin/upload` | Nạp sheet, xem trước, Duplicate Review, thùng rác, khôi phục, đặt bản đang dùng | `content.write` | `POST /admin/upload-url`, `/admin/ingest-s3`, `/admin/upload-staging/{id}/decide`, `PATCH /admin/tours/{id}/trash`/`restore`, `POST /admin/raw-tours/{id}/set-active`, `DELETE /admin/raw-tours/{id}` (`content.write`; tour đã từng publish: `refuse_live_change`) | W tour chưa publish; A tour đã publish (Replace / Restore / Set active) |
| 3 | `/admin/s1-rewrite` | Chạy viết lại S1 một tour hoặc lô, đợt chạy lại (waves) | `content.write` | `POST /admin/run-tour`, `/admin/run-tour-async`, `/admin/s1-batch/submit`, `/admin/s1/seo-prefetch` (`content.write`); waves `wave.run` | W, kết quả luôn giữ chờ duyệt; giới hạn AI theo ngày; không chạy wave |
| 4 | `/admin/review`, `/admin/review/[id]` | Review Queue: xem bản viết, claim, sửa ngày, duyệt / từ chối | `content.read` | approve / publish / approve-batch `content.publish \| review.act`; reject, dismiss, supersede, claims/label, assign `review.act`; reopen `settings.write` | W (từ chối, gắn nhãn); A (duyệt, publish) |
| 5 | `/admin/master-content` (danh sách + chi tiết tour) | Mọi tour master; chi tiết: phiên bản, lịch sử, nguồn, SEO context, bản nháp chữ, bản nháp dữ kiện, khoá, vòng đời | `content.read` | `PUT/DELETE /admin/tours/{id}/draft`, `POST …/draft/send` (`content.write`); `…/draft/publish`, `…/fact-draft/publish`, `…/versions/{n}/promote` (`content.publish \| review.act`); `PATCH /admin/tours/{id}/raw`, `/country`, `/generated/{cid}` (`content.write`, tour đã publish: A); `PATCH /admin/master/{id}/activate`/`deactivate`/`status`/`trash`/`restore`, `POST …/unlock`, `GET …/lifecycle-preview` (`master.admin`) | W nháp + Send; A publish / sửa dữ kiện tour đã publish; – vòng đời |
| 6 | `/admin/content-workspace`, `/[tourId]`, `/new`, `/supplier-links` | Tour làm tay (dữ kiện, ngày, ảnh chọn từ thư viện), xem trước TripPlanner, hộp "ảnh hưởng tới ai", nối tour với nhà cung cấp | `content.read` | `POST /admin/content-workspace/tours`, `PUT …/tours/{id}/facts`, `POST …/tripplanner-preview`, `POST …/supplier-links` (`content.write`); `…/supplier-links/apply-suggestions` (`content.publish`); `GET …/tours/{id}/impact` | W; A áp gợi ý nối nhà cung cấp |
| 7 | `/admin/photos` | Thư viện ảnh, độ phủ ảnh theo tour, báo cáo SKU, gán ảnh / thư mục cho tour hoặc địa điểm, ảnh bìa | `photos.write` | `POST /admin/photos/{id}/assign` (`photos.write`); sync, lịch, import sheet, backfill, destination-match (`photos.bulk`) | W từng ảnh (ngoại lệ đã ghi: có hiệu lực ngay); – việc hàng loạt |
| 8 | `/admin/places` | Độ phủ, hợp lệ, tuyến, gộp trùng địa điểm | `ops.read \| places.read` | backfill, dedupe, relocate, shapes, validity/fix (`ops.write`) | R |
| 9 | `/admin/places/cards` | Place cards: xác minh / từ chối, gộp, dựng | `quality.write \| places.read` | `PATCH …/place-cards/{id}` (`quality.write \| place_cards.review`); merge, build, facts (`quality.write`) | W trạng thái thẻ |
| 10 | `/admin/atom-curation` | Atom của tour, atomize | `atoms.write` | `PATCH /admin/atoms/{id}`, `POST /admin/atoms/atomize` (`atoms.write`) | – (chỉ đọc atom qua API `catalog.read`) |
| 11 | `/admin/facts` | Platform facts (dữ kiện có nguồn mọi writer đại lý được dẫn) | `content.read` | `POST/PATCH/DELETE /admin/facts` (`quality.write`) | R |
| 12 | `/admin/reference-prices` | Giá tham khảo có cấu trúc của tour (sửa tại dòng, chấp nhận, nhập Excel) | `reference_price.read` | `PATCH/DELETE /admin/reference-prices/{key}`, `accept`, `parse`, `import` (`reference_price.write`: admin, customer_success) | R |
| 13 | `/admin/supply-content`, `/[id]` | Bài mô tả khách sạn / dịch vụ của Booking (DMC supply) | `content.read` | nháp, versions (`content.write`); publish, reject, unpublish (`review.act`, người gửi duyệt: A) | W nháp; A publish |
| 14 | `/admin/aa-content` | Nội dung AA cho đại lý (bài, hướng dẫn) | `content.read` | nháp (`content.write`); publish / retire / restore (`master.admin`) | W nháp; – publish |
| 15 | `/admin/seo-intelligence` | Nghiên cứu nhu cầu tìm kiếm, PAA theo tour | `content.settings.write` | `POST /admin/segment-research/*` (`ops.write`) | – |
| 16 | `/admin/settings` | Cấu hình SEO của catalogue | `content.read` | `PATCH /admin/settings/seo` (`content.settings.write`) | R |
| 17 | `/admin/tenant-qa/quality` | Bản viết lại tour của từng đại lý (T2), nhãn, sửa câu | `tenant_content.read \| tenant_content.book.read` | `quality.write` | – |
| 18 | `/admin/tenant-qa/trace`, `/review-log`, `/slate` | Dấu vết nội dung đại lý, nhật ký duyệt, slate | `tenant_content.read` | `quality.write` | – |
| 19 | `/admin/data-coverage` | Số đếm toàn hệ thống từ upload tới CRM (không theo từng tour) | `ops.read` | – | – |
| 20 | `/admin/tenants/agencies`, `/admin/tenants/[id]` (Tenant 360) | Đại lý (relay CRM ops), tour đại lý đã chọn | `tenant.book.read` / `tenant.read` | invitation, members (`tenant.*`) | – |
| 21 | ⌘K (mọi trang) | Tìm tour (8), tenant (`tenant.read`), job (`ops.read`) | mọi staff | `GET /admin/search` | R (chỉ tour) |
| 22 | `/admin/lab/*`, quality lineage | Tour sinh ra những gì ở đại lý (fan-out), kiểm lại | `lab.read` | `GET/POST /admin/quality/lineage/fanout/{tour_id}` (`ops.read \| lab.read` / `quality.write`) | – |

Trang ngoài CIS mà menu CIS trỏ tới (nhóm **Trade**, `external: "booking"`): Booking admin, Agency billing, Agency
tiers, B2B desk; chỉ hiện cho `billing.read` hoặc `tenant.book.account.read` (chị ấy không thấy nhóm này).

API đọc tour khác của CIS (không có trang riêng): `GET /admin/tours`, `/tours-ready`, `/tours-trashed`,
`/tours/export`, `/tours/{id}/detail`, `/history`, `/versions`, `/versions/{n}`, `/source`, `/seo-context`,
`/raw-revisions`, `/draft`, `/fact-draft`, `/upload-history`, `/upload-staging/{batch}`, `/review-queue/*`,
`/photos/tour-coverage`, `/photos/tours`, `/content-workspace/tours/{id}/impact`, `/atoms?tour_id=`,
`/catalog` (admin), `/v1/tours/*` (Content studio của đại lý), `/catalog/tours`, `/catalog/tours/{system}/{id}`
(hợp đồng cho app khác), `/content/tour-previews/{token}` (TripPlanner xem trước).

## 2. Booking staff admin — 14 trang chạm vào tour (khoá chung: `catalog key` = `source_id`)

| # | Trang | Việc làm với tour | Mở trang cần | Ghi cần (API chính) | Chị ấy |
|---|---|---|---|---|---|
| 1 | `/today` | Hàng việc Booking (B2B on-request, trip checks, giá chờ duyệt…) | mọi staff | – (`GET /booking/my-work/summary`) | R |
| 2 | `/catalog/trip-plans` | Danh sách tour CIS đã thành trip plan: bán được hay không, kênh, giá gợi ý | `catalog.read` | – | R |
| 3 | `/catalog/trip-plans/[sourceId]` | Chi tiết: dữ kiện CIS (đọc `catalog.v_tour`), giá, phiên bản giá, lịch mùa, thành phần (khách sạn / dịch vụ từng ngày), khởi hành, allotment, khả năng vận hành, đêm không khách sạn, mở trip case | `catalog.read` | giá `PUT …/prices`, `…/recompute`, thành phần `PUT …/components`, khởi hành `POST …/departures`, `:generate`, `PATCH /departures/{id}`, `PUT …/age-bands`, `…/no-hotel-nights`, `…/reference/review` (`trip_plan.write`); phiên bản giá (`price_version.write` / `.approve`); lịch mùa (`season.write` / `.approve`); allotment (`b2b_desk.write` / `.approve`); ngoại lệ bán (`operable_exception.approve`); mở case `POST …/trip-cases` (`trip_case.write`) | R; W mở trip case, allotment (B2B desk) |
| 4 | `/catalog/trip-plans/[sourceId]/commercial` | Trường thương mại: bán được, kênh mặc định, nhà cung cấp, ghi chú, giá gợi ý | `trip_plan.write` | `PUT …/commercial` (`trip_plan.write`) | – |
| 5 | `/pricing/workbench` | Bàn giá: tour nào sẵn sàng giá, hành động hàng loạt, nhập workbook | `pricing.read` | `POST /booking/catalog/price-workbench/actions`, `/price-import` (`trip_plan.write`) | R |
| 6 | `/pricing/agency-tiers`, `/tariff`, `/commercial` | Hạng đại lý, bảng giá đại lý, assortment (đại lý được bán tour / nước nào) | `pricing.read` | `POST /booking/pricing/partner-assortment` (`pricing.write`), `…/{row}/approve` (`pricing.approve`) | R |
| 7 | `/pricing/seasons`, `/holiday-events`, `/rules`, `/policy`, `/calculator` | Lịch mùa, sự kiện, luật giá, chính sách | `pricing.read` (rules: `pricing.write`) | `season.*`, `pricing.*`, `pricing_policy.*` | R (trừ rules: –) |
| 8 | `/b2b-desk`, `/agency-bookings` | Dòng on-request của đại lý, sự cố khởi hành, đặt chỗ của đại lý | `b2b_desk.read` | `b2b_desk.write`, `.book`, `.approve` | W (trừ approve) |
| 9 | `/departures`, `/b2b-desk/manifest/[id]` | Bảng khởi hành mọi trip plan, manifest | `b2b_desk.read` / `ops.read` | – | R |
| 10 | `/cases`, `/cases/[code]`, `/proposals` | Trip case và đề xuất (tour CIS được chép vào item, "Refresh from CIS") | `trip_case.read` | `trip_case.write`, `version.write` | W |
| 11 | `/suppliers`, `/suppliers/[id]`, `/hotels/*`, `/services/*` | DMC / nhà cung cấp, khách sạn, dịch vụ; bảng giá gói theo nhà cung cấp; "Edit in CIS" của bài mô tả | `supply.read` | `supply.write`, `package-price` | R (không thấy tab Bills, Bank) |
| 12 | `/stop-sales` | Ngừng bán trên hợp đồng nhà cung cấp | `supply.read` | `stop_sale.write` / `.approve` | R |
| 13 | `/add-ons` | Dịch vụ thêm gắn địa điểm | `addon.read` | `addon.write` / `.approve` | R |
| 14 | `/agency-billing/*` (tour terms) | Điều khoản thanh toán theo tour (cọc, hạn trả) | `agency_billing.read` | `PUT/DELETE /booking/tour-terms/{key}` (`billing_config.write`) | – |

Vai trò Booking giữ các quyền trên (ma trận `rbac.permissions.fixture.json`):

| Quyền | admin | sales | contracting | content_creator | finance | Chị ấy (`custom_b2b_desk`) |
|---|---|---|---|---|---|---|
| `catalog.read` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `trip_plan.write` | ✓ | | ✓ | | | |
| `pricing.read` / `.write` / `.approve` | ✓/✓/✓ | ✓/–/– | ✓/✓/✓ | | ✓/–/– | ✓/–/– |
| `price_version.write` / `.approve` | ✓/✓ | | ✓/✓ | | | |
| `b2b_desk.read` / `.write` / `.book` / `.approve` | ✓ | ✓/✓/✓/– | ✓/✓/–/✓ | | | ✓/✓/✓/– |
| `trip_case.read` / `.write` | ✓ | ✓ | ✓/– | | ✓/– | ✓ |
| `supply.read` / `.write` | ✓ | ✓/– | ✓ | | ✓/– | ✓/– |
| `b2b.admin` (đại lý B2B) | ✓ | | | | | |

## 3. CRM và Content studio (AA-Partner, host `portal.` và CRM) — phía đại lý và staff console

| # | Trang | Việc làm với tour | Ai | Chị ấy |
|---|---|---|---|---|
| 1 | `/portal/tours` (Marketplace + My tours) | Đại lý chọn tour AA, viết lại thành bản của mình (`gold_aa_internal.tenant_tour_versions` qua CIS `/v1/tours/pool`, `/my-versions`, `/versions/{id}`) | studio-owner, editor, viewer | – |
| 2 | `/portal/content`, `/portal/create/*` | Bài, social của đại lý từ tour (T9 pieces) | studio | – |
| 3 | `/portal/aa-prices`, `/aa-tariff` | Giá AA cho đại lý (Booking `booking.b2b.v1 /tariff`) | thành viên đại lý | – |
| 4 | `/trip/[tourId]` | Trang tour công khai của đại lý, từ bộ đệm `crm.aa_catalog_tour` | khách của đại lý | – |
| 5 | `/pipeline/[tripId]/proposal/*`, `/aa-bookings` | Đưa tour AA vào đề xuất (TourPicker), đặt với AA | owner, agent | – |
| 6 | `/staff`, `/staff/ops`, `/staff/support/*` | Staff console của AA: mở đại lý được cấp quyền, chuyến được bàn giao cho điều hành | nhóm `crm-ops`, `crm-support` | – (preset không có vai trò CRM) |
| 7 | (CIS) `/admin/tenants/agencies` | Console đại lý của CIS (relay `/crm/ops/v1`) | admin, customer_success, support | – |

TripPlanner chỉ đọc (`/tours/[slug]`, `/[tenant]/tours/[tour]`, `/preview/tours/[token]`): `catalog.v_tour`,
`v_tour_day`, `v_tour_photo`, `v_tenant_tour_v1`, không ghi gì về tour.

## 4. Đọc nhanh: một ngày của chị ấy chạm bao nhiêu chỗ

| Việc | Nơi làm hôm nay | Số màn hình / app |
|---|---|---|
| Sửa nội dung một tour | Master Content (chi tiết) → nháp → Send; hoặc Content workspace (tour làm tay); hoặc Review Queue (bản S1) | 3 trang CIS, 3 kiểu form |
| Làm tour "đủ" | Photos (độ phủ, gán ảnh), Place cards, Places (đọc), Reference prices (đọc), SEO (không mở được) | 4–5 trang CIS |
| Biết tour có giá / DMC / khởi hành chưa | Booking trip plan detail, Pricing workbench | 2 trang Booking (app khác, đăng nhập khác host) |
| Biết đại lý nào bán / chọn tour | CIS Tenant 360 hoặc CRM agencies (chị ấy không mở được); Booking agency tiers (đọc) | không có đường đầy đủ |
| Báo giá, đặt chỗ, đổi, huỷ cho đại lý | Booking B2B desk, Agency bookings, Cases, Departures | 4 trang Booking |
| Quản lý đại lý | CIS Tenants (không quyền), Booking `b2b_partners` (chỉ admin), CRM staff console (không quyền) | không có đường |

Tổng: 22 trang CIS + 14 trang Booking + 7 bề mặt CRM / studio chạm vào một tour; chị ấy mở được 15 trang CIS và 12
trang Booking; việc "quản lý đại lý" hôm nay không có trang nào chị ấy mở được.
