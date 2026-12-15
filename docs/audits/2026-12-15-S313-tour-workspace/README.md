# AA-1417: một chỗ làm việc cho nhân viên content + B2B, và một màn hình, một form cho mỗi tour

Nghiên cứu và thiết kế (chưa code app), S313, 15/12/2026, tác nhân: Claude Code (lane l5). Viết cho tech lead duyệt.
Tên màn hình và API giữ tiếng Anh.

| File | Nội dung |
|---|---|
| [README.md](README.md) | Tóm tắt, mô hình "tour đủ dữ liệu", số đo, thiết kế, issue liên quan, lát build đề xuất |
| [inventory.md](inventory.md) | Phần (1): kiểm kê mọi màn hình và API đọc / ghi một tour ở CIS, Booking, CRM / Content studio, kèm quyền |
| [prototype.html](prototype.html) | Màn hình mẫu tĩnh (mở bằng trình duyệt, không tải gì từ ngoài): Today, Tour workspace, form sửa, Agency & B2B case, báo cáo thiếu dữ liệu, tìm kiếm |
| [scripts/](scripts/) | Hai script đo chỉ đọc, chỉ ra số đếm (bản lưu; agent điều phối chạy bản ở `.tmp-session/S313/aa1417/`) |

## 0. Tóm tắt

- **Vấn đề đo được:** một tour chạm **22 trang CIS + 14 trang Booking + 7 bề mặt CRM / studio**. Chị nhân viên
  (preset **Content + B2B desk**) mở được 15 trang CIS và 12 trang Booking, sửa một tour qua **3 kiểu form** (nháp
  chữ ở Master Content, tour làm tay ở Content workspace, sửa ngày ở Review Queue), và **không có trang nào** cho việc
  "quản lý đại lý" (Tenants CIS cần `tenant.book.read`, đại lý B2B trong Booking cần `b2b.admin`, staff console CRM cần
  nhóm `crm-ops` / `crm-support`). Chi tiết: [inventory.md](inventory.md).
- **Mô hình "tour đủ dữ liệu":** 8 nhóm, 46 mục, mỗi mục có nguồn sự thật (bảng.cột), luật có / thiếu / cũ, và ai sửa
  / ai duyệt. 20 mục "bắt buộc" cho ra một **điểm đầy đủ 0–100** (mục 2).
- **Đo trên Dev:** 2 script chỉ đọc (CIS `cis_app`, Booking `booking`), chỉ ra số đếm theo nước và theo mục, đã chạy
  thử trên Postgres tạm với dữ liệu bịa và qua hook PII. Agent điều phối chạy và dán số vào mục 3.3. CON-44 đã có số
  (mục 3.4): 137 tour trong sheet chưa có trong CIS, 2.710 ảnh chưa nạp, 11 tour trong danh sách xoá vẫn live, "mùa đi"
  mất ở 48 tour đã khớp.
- **Khuyến nghị thiết kế (phương án B, mục 4):** không làm app mới. Hai "trung tâm" trên các app đang có: **Tour
  workspace ở CIS** (`/admin/tours/<catalog key>`: một header trạng thái + điểm đầy đủ, 8 mục, một form sửa tự chuyển từng
  thay đổi tới đúng người duyệt) và **Agency & B2B case workspace ở Booking**; mỗi bên đọc phần của bên kia qua view
  hợp đồng (chỉ số liệu, không chép dữ liệu), ghi vẫn ở app sở hữu bằng deep link có đường quay lại; trang Today của chị
  là CIS `/admin/today` có thêm dòng Booking theo `workqueue.counts.v1` (ADR 0025, đã có).
- **Issue UI đang mở:** của 35 issue dưới AA-1204 / 1205 / 1206 (30 còn mở), thiết kế này **gộp hẳn 2** (AA-1304,
  AA-1316), **thu hẹp 2** (AA-1314, AA-1319 thành lát của workspace), **dựa trên 3** (AA-1301, AA-1302, AA-1308);
  6 issue liên quan giữ nguyên, 17 không liên quan (mục 5).
- **Lát build đề xuất:** 10 lát, chưa tạo issue (mục 6). Hai lát đầu không cần migration.

### Cần anh duyệt (chỉ những gì cần người)

1. **Chọn phương án B** (hai trung tâm trên app cũ) thay vì một app staff mới (C). Mặc định nếu anh không trả lời: B.
2. **Việc "quản lý đại lý" của chị:** (a) thêm cho preset Content + B2B desk quyền đọc đại lý trong sổ của chị
   (`tenant.book.read` theo phạm vi được giao, như `customer_success` nhưng không có billing), hoặc (b) giữ việc đại lý
   ở tech lead và business owner. Đổi preset là đổi hàng rào quyền nên em không tự làm. Mặc định đề xuất: (a), chỉ đọc.
3. **Bộ 20 mục bắt buộc và trọng số của điểm đầy đủ** (mục 2.3): đề xuất đưa vào settings registry của CIS (admin sửa
   được, có duyệt), không viết cứng.

## 1. Kiểm kê (tóm tắt; bảng đầy đủ ở [inventory.md](inventory.md))

| App | Trang chạm tour | Chị mở được | Ghi được ngay | Gửi chờ duyệt | Không mở được |
|---|---|---|---|---|---|
| CIS admin | 22 | 15 | nháp chữ, dữ kiện tour chưa publish, ảnh, trạng thái place card, nhãn claim, S1 (bị giữ) | publish, dữ kiện tour đã publish, Replace / Restore / Set active tour đã publish, supply copy | atoms, SEO intelligence, Tenant QA, Tenants, Data coverage |
| Booking admin | 14 | 12 | B2B desk, đặt chỗ đại lý, trip case, allotment | (không có quyền "maker" giá nên không gửi được giá nào) | trường thương mại trip plan, điều khoản tour, billing |
| CRM / studio | 7 | 0 | – | – | staff console, mọi trang đại lý |

Ba điều rút ra:

1. **Dữ liệu một tour nằm ở 3 schema** với cùng một khoá: catalog key = `silver_aa_internal.raw_tours.source_key`
   (= `COALESCE(source_group_id, tour_id)`) = `booking.trip_plans.source_id` = `catalog.v_tour.source_id` =
   `silver_aa_internal.tour_reference_price.source_key` = `geo.tour_build.source_id`. Không cần bảng nối mới: khoá đã
   chung.
2. **Phần đọc chéo app đã có sẵn một nửa:** CIS (`cis_app`) đọc được `booking.v_ops_trip_plan_keys` (bán được),
   `booking.v_from_prices` (giá từ), `booking.v_tenant_assortment_v1` (đại lý được bán), `booking.v_supply_*`; Booking
   đọc được `catalog.v_tour`, `v_tour_day`, `v_tour_photo`, `v_tour_retired`. Hộp "ảnh hưởng" của Content workspace
   (`GET /admin/content-workspace/tours/{id}/impact`) đã ghép đại lý + TripPlanner + Booking cho một tour: đó là mầm của
   mục "Agencies & channels".
3. **Luật duyệt đã nằm ở server:** `content_publish_gate.py` (`publish_refusal` theo từng mục), `refuse_live_change`,
   `hold_for_approval` của S1, maker-checker giá của Booking. Form mới chỉ cần **hỏi server** "thay đổi này đi đâu, ai
   duyệt", không tự quyết.

## 2. Mô hình "tour đủ dữ liệu"

Đơn vị: một catalog key (một tour, mọi phiên bản nguồn). Bản đang tính là bản nguồn `source_status = 'active'`,
`deleted_at IS NULL` của tenant AA master, bỏ tour test synthetic (luật `catalog._live_tour`, CIS 516). "Live" = có
`gold_aa_internal.published_tours` với `master_status = 'active'`, `deleted_at IS NULL`.

Trạng thái mỗi mục: **có** / **thiếu** / **cũ** (có nhưng nguồn đã đổi sau, hoặc đã hết hạn). Cột "Script" là tên trường
trong kết quả đo (mục 3). "B" = thuộc 20 mục bắt buộc của điểm đầy đủ.

### 2.1 Các mục, nguồn sự thật và luật

| Nhóm | Mục | B | Nguồn sự thật (bảng.cột) | Thiếu khi | Cũ khi | Ai sửa → ai duyệt | Script |
|---|---|---|---|---|---|---|---|
| Dữ kiện nguồn (sheet) | Lịch trình theo ngày | B | `raw_tours.src_itineraries` | rỗng | – | content (tour chưa publish) / fact draft → người duyệt | `src_itinerary` |
| | Tổng quan | B | `raw_tours.src_summary` hoặc `src_description` | cả hai rỗng | – | như trên | `src_overview` |
| | Điểm nổi bật | B* | `raw_tours.src_highlights` (hoặc bản viết `published_tours.aa_highlights`) | cả hai rỗng | – | như trên | `src_highlights`, `gen_highlights` |
| | Bao gồm / không bao gồm | B, B | `raw_tours.inclusions`, `raw_tours.exclusions` | rỗng | – | như trên | `src_inclusions`, `src_exclusions` |
| | Thời lượng | B | `raw_tours.duration` | rỗng | – | như trên | `src_duration` |
| | Cỡ nhóm | B | `raw_tours.group_size` | rỗng | – | như trên | `src_group_size` |
| | Mùa đi | B | `raw_tours.best_time_to_go` (hoặc `period`) | cả hai rỗng | – | như trên | `src_best_time` |
| | Giá dạng chữ | B* | `raw_tours.price_raw` (hoặc giá tham khảo, dưới) | cả hai rỗng | – | như trên | `src_price_text` |
| | Nước | B | `raw_tours.country_iso2` (`country_raw_unresolved` = chưa nhận ra) | null | – | content | `country_unresolved` |
| | Nhà cung cấp (DMC) | B | `raw_tours.supplier_id` → `booking.suppliers` (qua `booking.v_supply_suppliers`) | null (chỉ có chữ `provider`) | nhà cung cấp không `active` | content nối (Content workspace › Supplier links) / áp gợi ý: `content.publish` | `supplier_linked`, `supplier_text_only` |
| | Link, hoạt động, SKU | | `raw_tours.links`, `activities`, `sku` | rỗng | – | content | `src_links`, `src_activities`, `sku` |
| | Nguồn của dòng (file / tab / dòng) | | chưa có cột (CON-44 đề xuất `raw_data`, AA-1415) | luôn thiếu | – | – | – |
| Nội dung sinh ra (master) | Đã publish | B | `published_tours` (`master_status`, `deleted_at`) | chưa có bản master | – | publish: `content.publish` (business owner, tech lead, content lead) | `live`, `never_published`, `master_not_live` |
| | Tổng quan, điểm nổi bật, lịch trình viết lại | | `published_tours.aa_summary` / `aa_description`, `aa_highlights`, `aa_itineraries` | rỗng | dữ kiện nguồn sửa sau lần publish: `max(raw_tour_revision.created_at) > published_tours.published_at` | content viết nháp (`PUT /admin/tours/{id}/draft`) → Send → người duyệt | `gen_*`, `stale_facts_after_publish` |
| | SEO title + meta | B | `published_tours.seo_title`, `seo_meta` | một trong hai rỗng | – | như trên | `gen_seo_title_meta` |
| | Chữ thẻ mobile | | `published_tours.mobile_card_text` | rỗng | – | như trên | `gen_card_text` |
| | Khoá tay | | `published_tours.human_lock_at` | – | – | `master.admin` mở khoá | `human_locked` |
| | Điểm chất lượng | | `published_tours.quality_score` (bản ghi `quality_scores` qua `quality_score_id`) | null | – | – | (trong API workspace) |
| | Atom | B | `acp_contract.v_active_tour_atoms` (không `deleted`, không `is_empty_marker`) | 0 atom | `max(updated_at) < published_at` | atomize: `atoms.write` | `atoms`, `atoms_older_than_publish` |
| SEO | Nghiên cứu từ khoá | B | `silver_aa_internal.seo_context` (một dòng / tour) | không có dòng | `expires_at < now()` | S1 prefetch (`content.write`) | `seo_context`, `seo_context_expired` |
| | People also ask | | `seo_context.people_also_ask` | null | – | `ops.write` (segment research) | `seo_people_also_ask` |
| Ảnh | Có ảnh | B | `shared.v_tour_photos` (ảnh `matched`, có bản lớn, gộp trùng sha256) | 0 | – | gán ảnh (`photos.write`, có hiệu lực ngay) | `photo_any`, `photo_quartiles` |
| | Ảnh bìa đã chọn | B | `shared.place_photo.photo_kind = 'tour_cover'` (một ảnh / tour); nếu không có, site lấy ảnh `position = 1` | không có `tour_cover` | – | hôm nay chỉ sheet nhập ảnh đặt được; đề xuất cho gán trong workspace | `photo_cover_chosen` |
| | Ảnh trong bài, ảnh có địa điểm | | `photo_kind = 'body'`; `destination_id` | 0 | – | `photos.write` | `photo_body`, `photo_with_place` |
| | Bản quyền | | `place_photo.licence`, `valid_until`, `identifiable_person` | `licence` null | `valid_until < current_date` | content khai | `photo_licence_unknown`, `photo_licence_expired`, `photo_no_reuse` |
| Địa điểm và geo | Đã dựng tuyến | B | `geo.tour_build.status` (khoá `source_id`) | không có dòng | `status` ∈ pending / partial / failed | job places (`ops.write`) | `places_built_ok`, `places_build_not_ok`, `places_never_built` |
| | Địa điểm nhận ra | | `geo.tour_place.destination_id` | null ở ≥ 1 dòng | – | content báo lỗi → content lead (`ops.write`) | `places_unlinked` |
| | Place card | | `geo.tour_place.place_card_id` → `acp_shared.place_card` | null ở ≥ 1 dòng | – | trạng thái thẻ: `place_cards.review` | `places_without_card` |
| Giá và DMC (Booking) | Trip plan | B | `booking.trip_plans` (`source_id` = catalog key) | không có dòng | trip plan còn mà tour không live (`catalog.v_tour_retired`) | `trip_plan.write` (contracting, admin) | `booking_trip_plan`, `plans_not_live` |
| | Bán được, kênh | | `trip_plans.sellable`, `default_channel` | false / null | – | `trip_plan.write` | `booking_sellable`, `default_channel` |
| | Giá từ (đại lý thấy) | B | `booking.v_from_prices` | không có dòng | – | maker giá → business owner | `booking_from_price` |
| | Bảng giá hiện hành | | `booking.trip_plan_prices` (`valid_to >= current_date`) | 0 dòng còn hiệu lực | chỉ còn dòng hết hạn | `trip_plan.write` | `price_rows_current`, `price_rows_expired_only` |
| | Phiên bản giá | | `booking.price_list_versions.status` | không có `published` còn hiệu lực | `pending` chờ duyệt; chỉ còn bản hết hạn | `price_version.write` → `price_version.approve` (business owner) | `price_version_*` |
| | Giá tham khảo (CIS) | B* | `silver_aa_internal.tour_reference_price` (`source_key`) | không có dòng | `needs_review` | `reference_price.write` (admin, customer_success) | `reference_price*` |
| | Thành phần từng ngày, lịch mùa, độ tuổi | | `booking.trip_plan_components`, `trip_plans.season_calendar_id`, `child_age_max` | không có | thành phần không phủ mọi ngày | `trip_plan.write`; lịch mùa `season.approve` | `components*`, `season_calendar*`, `age_bands` |
| | Khởi hành | | `booking.departures` (`start_date >= current_date`, không `cancelled`) | 0 | – | `trip_plan.write`; allotment `b2b_desk.*` | `future_departure` |
| Kênh và đại lý | AA site + TripPlanner | | `catalog.v_tour` (= live ở trên) | không live | – | – | `live` |
| | Đại lý đã chọn tour | | `gold_aa_internal.tenant_tour_versions` (tenant `kind <> 'internal'`) | – (thông tin) | đại lý tự sửa chữ (`edit_source = 'tenant_edit'`) | đại lý | `picked_by_agency` |
| | Trang web đại lý | | `acp_deliver.tenant_tour_pages` | – | – | đại lý | `agency_web_page` |
| | Đại lý được bán (Booking) | | `booking.partner_assortment_rules` / `booking.v_tenant_assortment_v1` | – | – | `pricing.write` → `pricing.approve` | `agency_allow_rule`, `agency_deny_rule` |
| | Đang dùng trong B2B | | `booking.trip_cases.source_id` | – | – | B2B desk | `used_in_trip_case` |
| Cờ và trạng thái duyệt | Chờ duyệt bản viết | | `silver_aa_internal.review_queue` (`review_status = 'pending'`) | – | – | người duyệt | `review_pending` |
| | Cờ chính sách (voi) | | `review_queue.escalate_detail @> [{"check_id": "policy:elephant_riding"}]` | – | – | business owner (giữ + người xem) | `policy_held` |
| | Bản nháp dữ kiện mở | | `silver_aa_internal.raw_tour_fact_draft.status = 'draft'` | – | – | người duyệt | `fact_draft_open` |
| | Vòng đời | | `raw_tours.lifecycle_stage`, `gold_aa_internal.v_tour_liveness` | – | `phasing_out` / `retired` | `master.admin` | `phasing_out_or_retired` |
| | Trùng tên cùng nước | | `raw_tours.src_name` + `country_iso2` (bản active) | – | > 1 tour | content + người duyệt (CON-44) | `duplicate_names` |

\* B có điều kiện "hoặc": điểm nổi bật = nguồn hoặc bản viết; giá = chữ trong sheet hoặc giá tham khảo.

### 2.2 Những gì mô hình này chưa phủ (cần dữ liệu mới, đã có issue)

- **Nguồn của từng dòng** (file / tab / dòng sheet) và **sheet có mà CIS chưa có**: chỉ đo được bằng đọc lại sheet
  (CON-44 làm tay ngày 12/12); hệ thống hoá ở AA-1415 (đọc mọi tab, đối chiếu sheet với CIS).
- **Thư mục ảnh chưa nạp / chưa ghép**: AA-1413 (danh sách nguồn Drive, đọc hết cây) và AA-1414 (ghép có điểm, hàng chờ).
- **CRM** (`crm.aa_catalog_tour`: bộ đệm tour của từng đại lý): không role nào của script đọc được schema `crm`; mục
  "đại lý đã chọn" lấy từ CIS là đủ cho thiết kế.

### 2.3 Điểm đầy đủ

`score = 5 × số mục B có mặt` (20 mục, 0–100). Đề xuất khi build:

- Bộ mục bắt buộc, trọng số, và các mốc "cũ" (ví dụ số ngày trước khi một bảng giá coi là sắp hết hạn) là **setting**
  `cis.content.completeness.*` trong settings registry của CIS (admin sửa, có duyệt, có audit), mặc định = bảng trên.
  Script đo hôm nay viết cứng bộ 20 mục chỉ để đo một lần; không mang sang code.
- Điểm chỉ là chỉ số sắp xếp hàng việc ("tour thiếu nhiều nhất trước"), không chặn publish. Chặn publish vẫn là các
  cổng đang có (AI gate, publish gate, luật duyệt).

## 3. Đo trên Dev

### 3.1 Script (chỉ đọc, chỉ số đếm)

| Script | Login | Đọc | Ra |
|---|---|---|---|
| `.tmp-session/S313/aa1417/cis_tour_completeness.py` | container CIS (`DATABASE_URL` = `cis_app`) | schema CIS + 3 view Booking đã cấp cho `cis_app` | 10 truy vấn: `key_check`, `by_country`, `total`, `score_bands`, `pipeline_state`, `photo_quartiles`, `duplicate_names`, `photo_status_by_country`, `trashed`, `booking_orphan_keys` |
| `.tmp-session/S313/aa1417/booking_tour_completeness.py` | container Booking (`DATABASE_URL` = `booking`) | schema `booking` + `catalog.v_tour`, `catalog.v_tour_retired` | 7 truy vấn: `by_country`, `total`, `plans_not_live`, `suppliers`, `partners`, `assortment_rules`, `price_versions_waiting` |

Đã kiểm: `python3 .claude/hooks/pilot_pii_guard.py --check` → OK cả hai; chạy trên Postgres 16 tạm với bảng dựng từ
`db-schema-reference.md` (Verified 12/12, CIS 540, bk-097) và dữ liệu bịa: mọi truy vấn chạy, số khớp dữ liệu bịa (tour
synthetic bị loại, tour đủ được 100, tour trống được 5, trip plan mồ côi được đếm). Mỗi script chạy trong một transaction
read-only, `statement_timeout` 120 s, mỗi truy vấn một savepoint (một truy vấn lỗi không che các truy vấn khác).

### 3.2 Bước cho agent điều phối

1. Chạy `cis_tour_completeness.py` qua runner ECS exec S3 của CIS (service `aa-cis-dev-api`), rồi
   `booking_tour_completeness.py` trên service `aa-booking-dev-api`; mỗi lần một script, sau khi không còn deploy đang
   chạy.
2. Đọc `key_check` trước: `differs` ≠ 0 nghĩa là `source_key` khác `COALESCE(source_group_id, tour_id)` ở vài tour; khi
   đó ghi số đó vào 3.3 và coi các cột Booking / geo của những tour đó là "chưa chắc".
3. Dán số vào các bảng 3.3 (một dòng mỗi nước; nước ghi theo ISO-2 ở CIS, theo tên ở Booking), bỏ dòng mẫu.
4. Cập nhật bảng mẫu của `prototype.html` mục "Tours missing data" bằng số thật nếu muốn bản artifact có số thật
   (không bắt buộc; prototype ghi rõ "sample numbers").

### 3.3 Kết quả (chờ số, agent điều phối dán)

**A. CIS, theo nước** (`by_country`; cột = số tour có mục đó)

| Nước | Tour | Live | Chưa publish | Mùa đi | Cỡ nhóm | Không bao gồm | Có ảnh | Đã chọn bìa | Tuyến OK | Atom | SEO còn hạn | Trip plan | Bán được | Giá từ | Đại lý chọn | Điểm trung vị |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BT | … | … | … | … | … | … | … | … | … | … | … | … | … | … | … | … |
| CN | … | | | | | | | | | | | | | | | |
| KR | … | | | | | | | | | | | | | | | |
| LA | … | | | | | | | | | | | | | | | |
| LK | … | | | | | | | | | | | | | | | |
| MN | … | | | | | | | | | | | | | | | |
| PH | … | | | | | | | | | | | | | | | |
| PK | … | | | | | | | | | | | | | | | |
| TH | … | | | | | | | | | | | | | | | |
| TW | … | | | | | | | | | | | | | | | |
| VN | … | | | | | | | | | | | | | | | |
| khác / ?? | … | | | | | | | | | | | | | | | |
| **Tổng** (`total`) | … | | | | | | | | | | | | | | | |

("SEO còn hạn" = `seo_context − seo_context_expired`.) Các cột còn lại của `by_country` (link, hoạt động, SKU, thẻ
mobile, khoá tay, dữ kiện cũ sau publish, ảnh trong bài / có địa điểm / bản quyền, địa điểm chưa nhận ra / chưa có
thẻ, chờ duyệt, cờ voi, fact draft, giá tham khảo, trang đại lý, luật đại lý) dán ở bảng phụ A2 nếu có giá trị khác 0.

**B. Booking, theo nước** (`by_country`)

| Nước | Tour live | Trip plan | Bán được | Có DMC | Giá còn hiệu lực | Phiên bản giá hiện hành | Chờ duyệt giá | Thành phần đủ ngày | Có khởi hành | Luật đại lý | Đang dùng trong case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| … | … | … | … | … | … | … | … | … | … | … | … |
| **Tổng** | | | | | | | | | | | |

**C. Các số khác**

| Truy vấn | Kết quả |
|---|---|
| `key_check` (active / không `source_key` / khác khoá nhóm) | … |
| `score_bands` (số tour theo dải điểm 0, 10, …, 100, mỗi nước) | … |
| `pipeline_state` (tour chưa live đang kẹt ở đâu) | … |
| `photo_quartiles` (số ảnh / tour live: p25, p50, p75, max) | … |
| `duplicate_names` (nhóm trùng tên cùng nước / số tour) | … |
| `trashed` (tour trong thùng rác theo nước) | … |
| `photo_status_by_country` (ảnh matched / unmatched / rejected / error, có tour / có địa điểm, theo nhãn nước Drive) | … |
| `booking_orphan_keys` (CIS) và `plans_not_live` (Booking): trip plan của tour không còn live | … |
| `suppliers`, `partners`, `assortment_rules` | … |
| `price_versions_waiting` (số bản giá chờ business owner, cũ nhất bao nhiêu ngày) | … |

### 3.4 Kết quả CON-44 (đã có, đo tay ngày 12/12; nguồn `docs/audits/2026-12-12-S312-session/con44/`)

| Chỉ số | Số | Ghi chú |
|---|---|---|
| Tour trong 11 nước của sheet | 618 | Bhutan 33, China 121, Korea 30, Laos 61, Mongolia 17, Pakistan 19, Philippines 72, Sri Lanka 222, Taiwan 43 (+ tour Thái / Việt nằm trong sheet Lào) |
| Khớp với tour CIS đang hoạt động | 474 | + 7 chỉ khớp bản trong thùng rác |
| **Có trong sheet, chưa có trong CIS** | **137** | Sri Lanka 97, Philippines 25, Taiwan 8, Laos 6, Pakistan 1; 86 chắc chắn nhập, 51 cần người chốt |
| Có trong CIS, không có trong sheet | 42 | 40 tour Thái từ `THAILAND.xlsx` chưa rõ nguồn |
| **Tour trong danh sách xoá vẫn live** | **11** | China (adventure.asia) |
| **Mùa đi mất** | Bhutan 33/33, Pakistan 15 | cột `best_time_to_go` có trong `raw_tours` nhưng không được map khi nhập |
| Bao gồm / không bao gồm mất | 11 / 6 tour | nhập qua file lẻ |
| Cỡ nhóm mất | Laos 16 tour | |
| Tên tour bị cắt | 5 tour | |
| Ảnh trên Drive (12 thư mục, đếm lại bằng API) | 5.942 | 2.588 ảnh khác nhau |
| Ảnh đã vào CIS | 3.232 | 7/12 thư mục |
| **Ảnh chưa nạp** | **2.710** | Laos, Pakistan, 3 kho ảnh địa điểm (Sri Lanka, Thailand, Vietnam) |
| Thư mục tour chưa ghép tour | 43/211 | 603 ảnh đã vào mà chưa có tour; Philippines 0/18 thư mục |

Ba chỗ số CON-44 nói thẳng với thiết kế:

- "Có trong sheet, chưa có trong CIS" và "nguồn của dòng" không thể là một mục của tour (tour chưa tồn tại): chúng là
  **một hàng việc theo nước** trong báo cáo thiếu dữ liệu, nút "Tạo file nhập" đưa qua Upload sẵn có (AA-1415).
- "11 tour trong danh sách xoá vẫn live" là **việc của người duyệt** (retire cần `master.admin`): mục Today của approver,
  không phải của chị.
- "Mùa đi mất" là **lỗi nhập**, không phải nội dung thiếu: sửa bộ map cột (AA-1415) rồi chạy lại đúng 48 tour; trong
  workspace nó hiện "Missing (the sheet has it: lost at import)".

## 4. Thiết kế chỗ làm việc

### 4.1 Ba phương án

| | A. Một vỏ chung trên 3 app | **B. Hai trung tâm + panel đọc chéo (đề xuất)** | C. Một app staff mới |
|---|---|---|---|
| Là gì | Giữ mọi trang; thêm thanh trên chung (Today, tìm kiếm, chuyển app), deep link có "quay lại" | Tour workspace trong CIS, Agency & B2B case workspace trong Booking; mỗi bên có panel chỉ đọc của bên kia qua view hợp đồng; ghi ở app sở hữu | Next.js mới gọi API của CIS, Booking, CRM bằng token của người dùng; một vỏ, một form |
| Giải quyết "một màn hình một tour" | Không (vẫn 9 trang / tour) | Có, cho tour và cho đại lý / case | Có |
| Giải quyết "nhiều app" | Một phần (chuyển nhanh hơn) | Gần hết: việc tour ở CIS, việc đại lý / case ở Booking, mỗi bên thấy bên kia | Hết |
| Hạ tầng mới | Không | 2 view hợp đồng (1 Booking, 1 CIS), không service mới | Service ECS, client Cognito, Terraform, CSP, BFF tới 3 API, review bảo mật cho một audience token mới |
| Ảnh hưởng ADR | Không | Đúng ADR 0002 (chỉ CIS ghi nội dung), 0025 (Today theo app, đếm chéo), 0016 (kit) | Cần ADR mới; 2 giao diện cho cùng dữ liệu (app cũ vẫn phục vụ vai trò khác) |
| Cỡ | 3 lát S–M | 8–10 lát M (mục 6) | 20+ lát, L–XL, và bảo trì đôi về sau |
| Rủi ro | Thấp, giá trị thấp | Thấp–vừa | Cao |

Đã loại: **iframe** nhúng trang app khác (cookie theo host, `frame-ancestors`, focus trap của kit, hai thanh cuộn) và
**chép dữ liệu** Booking sang CIS (trái ADR 0002 theo chiều ngược, lệch số như S300 đã thấy 25 / 73 / 80).

### 4.2 Đề xuất: B, làm theo thứ tự

1. Mô hình đầy đủ + API theo tour + báo cáo theo nước (không migration).
2. Tour workspace chỉ đọc (header, 8 mục, deep link ra ngoài).
3. Form sửa duy nhất có định tuyến duyệt.
4. View hợp đồng Booking cho panel "Prices & DMCs" chi tiết.
5. Today của chị + Agency & B2B case workspace + tìm kiếm.

Mỗi bước dùng được ngay; dừng ở bước nào cũng không để lại nửa vời.

### 4.3 Today: một danh sách cho cả 3 việc

Nhà của chị: CIS `/admin/today` (ADR 0025 decision 5, role Content), dạng NeedsYouNow 5 dải **Late → Due today →
Decide → Do → Watch**, chip nguồn có giờ kiểm ("Booking · checked 08:12 ICT").

| Dải | Hàng việc | Nguồn | Có sẵn? |
|---|---|---|---|
| Late / Due today | Dòng on-request của đại lý, sửa đổi, huỷ, báo giá đến hạn | Booking `my-work` qua `workqueue.counts.v1` (đếm) + link mở Booking | có (đếm); cần thêm hàng của B2B desk cho role chị |
| Due today | Bản nháp bị trả lại ("changes asked") | CIS `review_queue` / draft | một phần (AA-1406 có "Sent for approval: yours") |
| Do | **Tours missing data** (một dòng gập, mở tour thiếu nhiều nhất) | CIS completeness (lát 1) | mới |
| Do | Ảnh chờ gán tour (theo thư mục), place card chờ xác minh, nhãn claim | CIS my-work | có |
| Do | Sheet có mà CIS chưa có (theo nước) | AA-1415 | mới (sau AA-1415) |
| Watch | Bản của chị đang chờ duyệt, giá chờ business owner của tour chị theo | CIS, Booking | có / đếm |

Quy tắc giữ nguyên của ADR 0025: tên, id, link của Booking không sang CIS, chỉ số đếm; mỗi app tự đếm bằng đúng
`WHERE` của trang danh sách; "0 waiting" chỉ hiện khi mọi nguồn trả lời mới.

### 4.4 Tour workspace (CIS `/admin/tours/<catalog key>`)

URL theo **catalog key** chứ không theo `tour_id`: key không đổi khi có bản nguồn mới, Booking và CRM đã có nó
(`source_id`), nên deep link từ app nào cũng trỏ đúng một trang.

**Header:** tên, nước, số ngày, nhà cung cấp, key, ngày publish cuối; chip trạng thái từng kênh (AA site / Booking
bán được / giá chờ duyệt / số đại lý bán / TripPlanner / "facts changed after publish"); vòng **điểm đầy đủ**; dãy chip
"Missing: …" bấm vào nhảy tới mục; nút **Edit this tour**, Rewrite (S1), Preview, **Start a B2B case with this tour**.

**8 mục** (mỗi mục có chip trạng thái ở cột trái, chip nguồn ở góc):

| Mục | Hiện gì | Đọc từ (API có sẵn / mới) | Gộp trang nào hôm nay |
|---|---|---|---|
| Content | Bản master: tổng quan, điểm nổi bật, SEO, thẻ mobile, nghiên cứu SEO | `GET /admin/tours/{id}/detail`, `/seo-context` | Master Content (chi tiết) |
| Facts | Dữ kiện nguồn từng trường + nguồn của dòng + có / thiếu / cũ | `/source`, `/raw-revisions`, `/fact-draft` | Master Content, Upload (merge preview) |
| Itinerary | Ngày, địa điểm mỗi ngày, ảnh mỗi ngày, số atom | `/versions/{n}`, `/admin/atoms?tour_id=`, geo | Review workspace (DaysTab), Atoms (đọc) |
| Photos | Ảnh của tour, ảnh bìa, ngày thiếu ảnh, bản quyền | `/admin/photos/tours`, `tour-coverage` | Photos (theo tour) |
| Places | Địa điểm, chưa nhận ra, chưa có thẻ; "Report a problem" | `/admin/places/*` theo key | Places, Place cards (theo tour) |
| Prices & DMCs | Bán được, DMC, phiên bản giá, giá từ, khởi hành, giá tham khảo | `booking.v_ops_trip_plan_keys`, `v_from_prices` (có); view mới `booking.v_trip_plan_readiness_v1` (lát 4); `/admin/reference-prices?key=` | Reference prices, Booking trip plan detail (đọc) |
| Agencies & channels | AA site, TripPlanner, đại lý đã chọn (đại lý tự sửa chữ?), đại lý được bán, case B2B đang mở | `GET /admin/content-workspace/tours/{id}/impact` (mở rộng), `v_tenant_assortment_v1` | hộp Impact, Tenant 360 (một phần) |
| History & approvals | Dòng thời gian: publish, nháp gửi / trả, fact draft, giá gửi / duyệt, vòng đời; quyết định duyệt ngay tại đây cho người duyệt | `/history`, `/review-queue?tour=`, `tour_lifecycle_event`; Booking `price-versions` (đếm) | Review Queue (theo tour), AA-1304 |

### 4.5 Một form sửa, tự chuyển tới đúng người duyệt

Form mở dạng drawer (kit ProposeDrawer + PendingBand), các trường xếp như 8 mục. Trước khi lưu, form gọi một API mới
**`POST /admin/tours/{key}/changes:preview`** (lát 3): server trả cho từng thay đổi `route` ∈ `saves_now` /
`for_approval` / `request` / `read_only`, **tên vai trò người duyệt** (và người cụ thể nếu Review Queue gán), lý do.
Server dùng đúng các luật đang chặn hôm nay, nên form không bao giờ hứa điều server sẽ từ chối.

| Thay đổi | Với chị | Đi đâu (API có sẵn / mới) | Người duyệt |
|---|---|---|---|
| Chữ: tổng quan, điểm nổi bật, lịch trình chữ, SEO, thẻ | gửi duyệt | `PUT /admin/tours/{id}/draft` → `POST …/draft/send` (có) | `content.publish`: business owner, tech lead, content lead |
| Dữ kiện, tour chưa từng publish | lưu ngay | `PATCH /admin/tours/{id}/raw` (có) | – |
| Dữ kiện, tour đã publish | gửi duyệt | **mới:** `POST /admin/tours/{id}/fact-draft` (hôm nay fact draft chỉ sinh từ Upload › Merge) → `…/fact-draft/publish` (có) | như trên |
| Gán ảnh, bỏ ảnh | lưu ngay (ngoại lệ đã ghi) | `POST /admin/photos/{id}/assign` (có) | – (người duyệt hoàn tác được) |
| Chọn ảnh bìa | lưu ngay | **mới:** `assign` nhận `photo_kind = tour_cover` (index một bìa / tour đã có) | – |
| Trạng thái place card | lưu ngay | `PATCH …/place-cards/{id}` (có) | – |
| Địa điểm sai | yêu cầu | **mới:** báo lỗi địa điểm (ADR 0025 d7 "Report a problem") → hàng việc content lead | content lead / tech lead (`ops.write`) |
| Giá, DMC, khởi hành, kênh, đại lý được bán | yêu cầu | **mới:** yêu cầu giá trong Booking (một dòng hàng việc của maker giá) | maker giá → business owner (`price_version.approve`) |
| Giá tham khảo CIS | chỉ đọc (hoặc yêu cầu) | `reference_price.write` | admin, customer_success |
| Ngừng bán, retire, mở khoá | yêu cầu | vòng đời `master.admin` | business owner, tech lead, content lead |

Một lần "Save and send" có thể sinh nhiều thứ (một thay đổi lưu ngay, một fact draft, một nháp chữ, một yêu cầu
Booking). Lý do là bắt buộc khi có mục gửi duyệt (cột `reason` của fact draft đã bắt buộc 3–500 ký tự).

### 4.6 Agency & B2B case workspace (Booking)

- **Trang đại lý** (`/agencies/<partner>` mới; hôm nay đại lý B2B chỉ có API `b2b_partners` cho `b2b.admin`): header
  (trạng thái, hạng, đại lý được bán gì, tiền tệ), tab **Requests & cases** (mọi case / dòng on-request / sửa đổi / huỷ
  của đại lý, sắp theo hạn), **Bookings**, **Tours they sell** (assortment + tour đại lý đã chọn trong studio: view CIS
  mới, chỉ khoá), **Prices & tier** (đọc), **Account (CIS) ↗** (Tenant 360, cho ai có quyền).
- **Trang case** (`/cases/[code]` có sẵn) thêm: bước kế tiếp và một hành động chính (AA-1319), dải bước Request → Quote
  → Booked → Change → Travel → Closed, dòng nhà cung cấp, **panel tour đọc từ CIS** (`catalog.v_tour`) với dữ liệu thiếu
  đánh dấu "ask content" (thành một dòng Today của content, tức chính chị). Luật huỷ: huỷ của đại lý huỷ dòng nhà
  cung cấp và chuyển phí cho đại lý, AA không gánh (AA-1416); phí thấp hơn là một yêu cầu duyệt.

### 4.7 Tìm kiếm chung

- Mỗi app tìm bản ghi của mình (không tên nào đi chéo app, đúng ADR 0025). CIS ⌘K (`GET /admin/search`) thêm tìm tour
  theo SKU, mã nhà cung cấp, catalog key, và nhóm "In Booking" là một link mở Booking với chuỗi đã gõ. Booking thêm
  ô tìm chung (case, đại lý, trip plan) với nhóm "In CIS" ngược lại.
- Gõ catalog key ở bất kỳ app nào mở đúng trang của key đó ở app đó.

### 4.8 Deep link giữ ngữ cảnh

- Dạng link: CIS `/admin/tours/<key>?section=prices`, Booking `/catalog/trip-plans/<key>`, `/cases/<code>`,
  `/agencies/<partner>`; tham số `return=<url cùng hệ>` để nút "Back to tour" quay lại đúng mục. Host lấy từ cấu hình
  (`lib/apps.ts appPageUrl`), không viết cứng.
- Phụ thuộc AA-1301 (giữ trang được yêu cầu qua đăng nhập): một link từ CIS sang Booking khi phiên Booking hết hạn
  phải quay lại đúng trang sau đăng nhập.

### 4.9 Trang nào được thay, gộp, giữ

| Trang hôm nay | Sau thiết kế |
|---|---|
| Master Content (chi tiết tour) | **Thay** bằng Tour workspace (danh sách Master Content giữ, mỗi dòng mở workspace) |
| Content workspace `/[tourId]` | **Gộp** (tour làm tay mở cùng workspace; `/new` giữ làm điểm tạo) |
| Review Queue `/[id]` | **Gộp** cho người duyệt vào mục History & approvals (danh sách Review Queue giữ làm hàng việc) |
| Photos (theo tour), Places / Place cards (theo tour), Reference prices (một dòng), hộp Impact | **Gộp** thành các mục |
| Data coverage (dòng tour), độ phủ ảnh theo nước | **Gộp** vào báo cáo "Tours missing data" |
| Upload + Duplicate Review, S1 lô, waves, thư viện ảnh hàng loạt, công cụ Places, Place cards (hàng việc), Atoms, Tenant QA, Booking pricing workbench / approvals / suppliers | **Giữ** (công cụ hàng loạt hoặc việc của vai trò khác); workspace chỉ link tới |
| Booking trip plan detail | **Giữ** cho maker giá; panel đọc trong workspace thay cho việc chị phải mở nó |

### 4.10 Quyền và an toàn

- Không vai trò nào được thêm quyền ghi. Workspace chỉ gom; mỗi ghi vẫn qua route và POLICY đang có. Kit RoleGate
  hiện "chỉ <vai trò> làm được" thay vì giấu.
- Panel Booking trong CIS chỉ đọc view chỉ có khoá, cờ, số đếm, trạng thái, mã nhà cung cấp; không tiền, không tên
  người (`booking.v_trip_plan_readiness_v1`, lát 4, grant cho `cis_app`). Panel CIS trong Booking dùng view đã cấp.
- Thêm view CIS "đại lý đã chọn tour" cho Booking (chỉ `tenant_id`, `source_id`, `servable`) là đổi hợp đồng: cần
  contract doc mới và review độc lập (PR migration).

## 5. Issue UI đang mở dưới AA-1204, AA-1205, AA-1206 (đọc Linear 15/12, chỉ đọc)

| Issue | Tiêu đề (rút gọn) | Quan hệ với thiết kế |
|---|---|---|
| **AA-1304** | Put review decisions inside the tour editor (3/3) | **Gộp hẳn:** là mục History & approvals của Tour workspace (lát 5) |
| **AA-1316** | Reference prices and Data coverage into gaps-first queues (3/3) | **Gộp hẳn:** báo cáo "Tours missing data" + mục Prices (lát 1, 2) |
| AA-1314 | Places and Place cards into work queues (1/3) | **Thu hẹp:** phần theo tour vào mục Places; còn lại hàng việc toàn nước |
| AA-1319 | Next-step action and bulk supplier requests in the B2B case workspace | **Thu hẹp / thành lát 8:** bước kế tiếp là một phần của case workspace |
| AA-1301 | Keep the requested page through sign-in | **Dựa trên** (deep link 4.8) |
| AA-1302 | Review inbox with a kit ReviewPanel (1/3) | **Dựa trên** (ReviewPanel dùng trong History & approvals) |
| AA-1308 | Tenant list and Tenant 360 on RecordLayout | **Dựa trên** (tab Account của trang đại lý trỏ về đây) |
| AA-1303 | Compliance and Supply copy review onto the ReviewPanel (2/3) | Liên quan (cùng ReviewPanel), không đổi |
| AA-1305 | Tour rewrites as a server-side job with caps from settings (1/2) | Liên quan (nút Rewrite trong workspace dùng nó), không đổi |
| AA-1307 | Rebuild Import tours with ImportFlow | Liên quan (đường nhập "sheet có, CIS chưa có"), không đổi |
| AA-1332 | TourPicker in the proposal builder, agency net before Add AA item | Liên quan phía đại lý (cùng TourPicker), không đổi |
| AA-1339 | One Plan and billing page and one AA price source | Liên quan ("một nguồn giá AA" = mục Prices), không đổi |
| AA-1340 | Staff console Today page, named ops queue, local times | Không đổi (vai trò CRM ops, không phải chị) |
| AA-1255, 1300, 1309, 1310, 1311, 1317 (AA-1204) | Giới hạn trang, Ecosystem status, Tenant QA, Spend, Alerts, Docs reader | Không liên quan |
| AA-1257, 1320, 1321 (AA-1205) | Workbook export, pricing policy, agency billing | Không liên quan |
| AA-1329, 1331, 1333, 1334, 1335, 1336, 1337, 1338 (AA-1206) | Trang trip CRM, board, inbox, Money, settings, privacy, client directory, studio | Không liên quan (phía đại lý) |
| AA-1306, 1312, 1313, 1315 (AA-1204), AA-1330 (AA-1206) | – | Đã là Duplicate trên Linear |

Đếm: AA-1204 có 19 issue con (15 mở, 4 Duplicate), AA-1205 có 4, AA-1206 có 12 (11 mở, 1 Duplicate): 35 issue, 30 mở.
Thiết kế **làm thừa 2** (AA-1304, AA-1316: đóng khi lát tương ứng ship), **thu hẹp 2** (AA-1314, AA-1319), **dựa trên
3** (AA-1301, AA-1302, AA-1308), liên quan không đổi 6 (AA-1303, 1305, 1307, 1332, 1339, 1340), không liên quan 17.

## 6. Lát build đề xuất (chưa tạo issue; hỏi anh trước khi tạo)

| # | Tiêu đề | Phạm vi một dòng | Repo | Migration | Cỡ |
|---|---|---|---|---|---|
| 1 | `feat: tour completeness model, per-tour API and per-country gap report` | Service tính 46 mục từ mục 2 cho một key và cho cả catalogue; `GET /admin/tours/{key}/completeness`; trang "Tours missing data" + CSV; bộ mục / trọng số / mốc là setting `cis.content.completeness.*` (seed) | CIS | setting seed (contract, MIG-4) | M |
| 2 | `feat: read-only tour workspace at /admin/tours/<catalog key>` | Header + 8 mục đọc từ API có sẵn, deep link ra Booking / Photos / Review; Master Content mở workspace | CIS | không | M |
| 3 | `feat: one tour edit form with per-change approval routing` | `POST /admin/tours/{key}/changes:preview` (route + người duyệt theo luật server), drawer ProposeDrawer, Save gom nháp chữ / fact change / thay đổi lưu ngay | CIS | không | M |
| 4 | `feat: propose a fact change and choose the cover from the tour workspace` | `POST /admin/tours/{id}/fact-draft` (ngoài Upload Merge), `assign` nhận `tour_cover`; audit; review độc lập (đụng đường publish) | CIS | không | S–M |
| 5 | `feat: review decisions inside the tour workspace` (AA-1304 làm lại theo thiết kế này) | Mục History & approvals với ReviewPanel cho người duyệt | CIS | không | M |
| 6 | `feat: trip plan readiness contract view for CIS` | `booking.v_trip_plan_readiness_v1` (key, bán được, mã DMC, trạng thái phiên bản giá, số khởi hành tương lai, đủ ngày) + grant `cis_app` + contract doc; panel Prices & DMCs đọc nó | Booking + CIS + root contract | bk expand (view mới) | S–M |
| 7 | `feat: content + B2B desk Today with Booking rows and a missing-data row` | Hàng việc B2B desk trong `workqueue.counts.v1` cho preset của chị, dòng gập "Tours missing data", "changes asked" | CIS + Booking | không | M |
| 8 | `feat: agency page and case next step in Booking` (gồm AA-1319) | `/agencies/<partner>` (requests, bookings, tours they sell, prices & tier), case bước kế tiếp, panel tour CIS | Booking (+ CIS view "tour đại lý đã chọn") | CIS expand (view) | M–L |
| 9 | `feat: cross-app search hand-off and catalogue-key deep links` | ⌘K CIS: SKU / mã nhà cung cấp / key + "Search in Booking"; ô tìm Booking + "In CIS"; `return=` | CIS + Booking | không | S |
| 10 | `chore: content + B2B desk preset reads the agencies she looks after` | Chỉ khi anh chọn (a) ở mục 0: `tenant.book.read` theo phạm vi cho custom role, không billing | CIS | preset rows (contract) | S |

Thứ tự: 1 → 2 → 3 / 4 → 5; 6 song song với 2; 7 sau 1; 8 sau 6; 9 bất kỳ lúc nào; 10 theo quyết định. Dữ liệu
CON-44 (AA-1413, AA-1414, AA-1415) chạy song song và làm điểm đầy đủ tăng thật.

## 7. Giới hạn của nghiên cứu này

- Chưa có số Dev (mục 3.3 chờ agent điều phối chạy script). Số trong `prototype.html` là số mẫu.
- Kiểm kê đọc code `origin/main` 15/12, không mở từng trang live; số trang tính theo route có trong snapshot catalogue.
- Không đọc được schema `crm` (không login nào của script có quyền); mục kênh đại lý lấy từ CIS và Booking.
- Thiết kế không đổi luật duyệt nào; câu hỏi còn mở của charter (wave chạy lại tour mà chị đã sửa nguồn có phải chờ
  duyệt không) vẫn là của tech lead.
