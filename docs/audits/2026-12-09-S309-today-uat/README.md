# UAT trang Today (CIS admin, Booking admin, route số đếm liên ứng dụng): S309, 09/12/2026

Tác nhân: Claude Code (lane UAT của phiên S309). Người đọc: tech lead. Issue: AA-1254, AA-1392 (kèm AA-1368, AA-1389,
AA-1393, AA-1394, AA-1324, AA-1325, AA-1326).

Runbook kiểm thử rút ra từ đợt này: [today-inbox-test-runbook.md](../../guides/today-inbox-test-runbook.md) (bản tiếng
Việt [today-inbox-test-runbook.vi.md](../../guides/today-inbox-test-runbook.vi.md)).

## 1. Phạm vi

- 34 ca: 14 ca CIS admin (CIS-01..14), 11 ca Booking admin (BK-01..11), 3 ca Booking bằng tài khoản quản trị có dấu chủ
  nền tảng (BO-01..03), 2 ca CRM (CRM-01..02), 4 ca HTTP không đăng nhập (API-01..04).
- Trang: CIS `/admin/today`, chuông + `/admin/notifications`, `/admin/overview`, Review Queue (bộ lọc người duyệt, liên
  kết thẳng, hộp thoại Assign / Reject), trình đọc tài liệu (hướng dẫn vai trò EN/VI), Staff & access + Roles &
  permissions (preset); Booking `/today`, `/today?view=owner`, Supplier 360, Hotels, Services, Add-ons, B2B desk; CRM
  `/staff`; route `workqueue/v1/counts` của cả ba ứng dụng.
- Chỉ đọc. Không bấm Approve / Reject / Publish / Assign / Save; mọi hộp thoại đều Cancel. Route guard của script ghi
  nhận 0 lệnh gọi API không phải GET.
- Không làm: các bước chỉ tech lead làm được (View as, áp preset, quyết định thật, công tắc, e-mail). Chúng nằm ở Phần B
  của runbook.

## 2. Danh tính và môi trường

| Danh tính (`tools/uat/lib/signin.cjs`) | Dùng cho | Ghi chú |
|---|---|---|
| `cis-admin` (E2E CIS admin, nhóm cis-admin) | CIS-01..14 | Chỉ đọc theo thiết kế (`403 e2e_read_only`) |
| `booking` (E2E Booking staff, booking-admin) | BK-01..11 | Chỉ đọc theo thiết kế |
| `booking-owner` (E2E owner: cis-admin + booking-admin, có dấu chủ nền tảng `is_owner`, KHÔNG phải chủ doanh nghiệp) | BO-01..03 | Chỉ dùng để đọc |
| `crm-staff` (E2E CRM staff, crm-ops + crm-support) | CRM-01..02 | Cookie phiên được niêm phong, không có token đọc được |
| không đăng nhập | API-01..04 | `curl` / `node fetch` |

Phiên bản đang chạy (đọc `/health` lúc khoảng 11:15 giờ Việt Nam, 09/12/2026):

| Ứng dụng | `/health` | git SHA đang chạy | `origin/main` lúc kiểm |
|---|---|---|---|
| CIS API | `https://api-cis.lumiguides.it.com/health` | `650f8eafc` (v0.27.0, #1851 Review Queue reviewer + due date) | `a1adaa6f1` (#1862); bản admin live đã có #1862 ("Your job here") |
| Booking API | `https://api-booking.lumiguides.it.com/booking/health` | `280a9c64` (v0.23.0, #456) | `280a9c64` |
| CRM API | `https://portal.lumiguides.it.com/crm/health` (partner-dev trả cùng kết quả) | `396f39df` (v0.20.0, #503 workqueue counts) | `6f592a7b` (#510) |

Màn hình: 1440 × 900 và 390 × 844, sáng và tối. Một trình duyệt Playwright tại một thời điểm. axe-core với bộ luật mặc
định, cộng luật thử nghiệm `label-content-name-mismatch` chạy riêng.

## 3. Bảng kết quả

Cột "Kết luận cuối" là kết quả sau bước xác minh lỗi (mục 4 và 5). Ảnh chụp nằm ở `.tmp-session/S309/uat/shots/` (không
đưa vào git); ảnh có dấu `*` được nén và đưa vào `docs/guides/images/today-test/` để runbook dùng.

| ID | App | Trang | Trạng thái chạy | Kết luận cuối | Bằng chứng chính | Ảnh |
|---|---|---|---|---|---|---|
| CIS-01 | CIS admin | `/admin/today` | pass | pass | Vào `/admin/today`; LATE 45, KEEP AN EYE ON 5622; "Deploys: clear (CIS)"; Refresh đổi 09:58 → 10:00 không tải lại trang; 0 lỗi console | `CIS-01-1440-light.png`* |
| CIS-02 | CIS admin | `/admin/today` | fail | **lỗi thật (nhỏ)** | 6/7 dòng khác 0 khớp trang đích; "Live tours without a cover photo 683" mở `/admin/photos` không lọc, trang chỉ hiện "162 of 845" | `CIS-02-photos-1440-light.png` |
| CIS-03 | CIS admin | Today → `/admin/overview` | pass | pass | verdict.open = 0 cả hai trang; không có ô "Platform problems open"; chip "checking…" khi đang đọc | `CIS-03-1440-light.png` |
| CIS-04 | CIS admin | chuông → `/admin/notifications` | pass | pass | Chuông 36 = dòng Unread alerts 36 = 36 dòng chưa đọc; View all + Open Today có; ≤ 3 lần bấm | `CIS-04-1440-light.png`* |
| CIS-05 | CIS admin | Today, Notifications | pass | pass | 390: scrollWidth = clientWidth; axe 0 serious / 0 critical (8 lượt); label-content-name-mismatch 0 | `CIS-05-today-390-dark.png` |
| CIS-06 | CIS admin | `/admin/today` | pass | pass | "Nothing waiting in 6 queues"; dải rỗng không vẽ; không NaN / undefined | `CIS-06-1440-light.png` |
| CIS-07 | CIS admin | `/admin/review` | pass | pass | 70 dòng chờ đều có người duyệt + chip "Due 12 Dec 2026"; bộ lọc gửi đúng `assignee` / `due`; đổi trạng thái → bộ lọc về all | `CIS-07-1440-light.png` (có tên người duyệt, không đưa vào git) |
| CIS-08 | CIS admin | `/admin/review?assignee=me` … | pass | pass | Liên kết thẳng chọn sẵn bộ lọc; tổng 0 = ô Today 0 | `CIS-08-1440-light.png`* |
| CIS-09 | CIS admin | `/admin/review` (hộp thoại) | pass | pass | Assign unassigned ẩn/hiện đúng; ngày min hôm nay, max +365; Reject có ô ghi chú; chỉ Cancel | `CIS-09-assign-unassigned-1440-light.png` |
| CIS-10 | CIS admin | Today → `/admin/docs` | pass | pass (kèm phát hiện F1) | href EN đúng `#doc-tech-lead-admin`; VI mở `.vi.md` ở "Tech lead (quản trị)" | `CIS-10-1440-light.png`*, `CIS-10-en-after-vi-1440-light.png` |
| CIS-11 | CIS admin | `/admin/docs` | pass | pass | Đủ 10 mục H2 EN/VI, không tên người; runbook CIS mục 7 và Booking mục 6 khớp UI; 1 lần 503 tạm của chỉ mục tìm kiếm | `CIS-11-1440-light.png` |
| CIS-12 | CIS admin | Staff & access, Roles & permissions | pass | pass | Preset "Content + B2B desk" = CIS custom_content_writer + Booking custom_b2b_desk + không CRM; 12 quyền, không có quyền cấm nào | `CIS-12-roles-1440-light.png` |
| CIS-13 | CIS/Booking/CRM API | `workqueue/v1/counts` | pass | pass | CIS 403 wrong_audience; Booking 200 access none; CRM 200 access granted, queues [] | (HTTP) |
| CIS-14 | CIS admin | `/admin/today` (dòng ứng dụng khác) | blocked | chưa phát hành | Chỉ 2 chip nguồn; `/admin/today/peers` 404; phần relay thuộc giai đoạn sau | (không) |
| BK-01 | Booking admin | `/today` | fail | **không phải lỗi** (kỳ vọng sai) | `/` → `/today`; LATE 7, WAITING 56; 4 ô số; "Contracts ending soon" là một dòng vì hàng việc này không gửi mục | `BK-01-1440-light.png`*, `BK-01-390-light.png`* |
| BK-02 | Booking admin | `/today` | fail | **lỗi thật (nhỏ)** | 20/20 hàng việc khớp; ô "Supplier answers pending" = 0 nhưng mở danh sách 9 hồ sơ | (số liệu `bk-02-counts.json`) |
| BK-03 | Booking admin | `/today` | pass | pass | 390 không tràn; lưới KPI 2 cột; axe 0 serious / 0 critical | `BK-03-390-light.png` |
| BK-04 | Booking → CIS | "Your job here" | pass | pass (kèm quan sát O9) | href đúng, `target=_blank`, `data-section=tech_lead`; VI trỏ `.vi.md`; ẩn khi đang chờ đọc chủ sở hữu | `BK-04-1440-light-vi.png` |
| BK-05 | Booking admin | `/today?view=owner` | pass | pass | viewer null → Today thường, không ghi chú Preview, không lỗi | `BK-05-1440-light.png` |
| BK-06 | Booking admin | `/suppliers/[ref]` | pass | pass | Dải sẵn sàng y 306–392 (trên màn hình đầu); 5 dòng hoạt động; có tab Bills + Bank | `BK-06-1440-light.png`* |
| BK-07 | Booking admin | `/hotels`, `/hotels/[code]` | pass | pass | Cột Sellable; ngăn kéo không cuộn trong (771/771); trang khách sạn cùng kết luận | `BK-07-drawer-1440-light.png`* |
| BK-08 | Booking admin | `/services`, `/add-ons` | pass | pass | Dịch vụ 0 giá = "Not sellable · No rate in force"; add-ons "5 add-ons · 0 sellable" | `BK-08-services-1440-light.png` |
| BK-09 | Booking admin | `/b2b-desk` | pass | pass | Chip = số dòng (37/27/5/5); mặc định Waited longest; test=1 giữ qua Open | `BK-09-1440-light-test.png`* |
| BK-10 | Booking/CIS/CRM API | `workqueue/v1/counts` | pass | pass | Booking 403 wrong_audience; CIS 200 access none; CRM 200 access none | (HTTP) |
| BK-11 | Booking admin | `/today` (dòng ứng dụng khác) | blocked | chưa phát hành (ca trỏ nhầm issue) | `/booking/today/peers` 404; không có mã peer trên main | (không) |
| BO-01 | CIS API (token Booking) | `/workqueue/v1/counts` | pass | pass | 200 access granted; 13 khoá registry; 13 số khớp CIS-02; chỉ `review_assigned_to_me` có late/due_today là số nguyên | (HTTP) |
| BO-02 | Booking admin | `/today?view=owner`, menu | fail | **không phải lỗi** (kỳ vọng sai) | e2e-owner có `is_owner` nên thấy Preview + Only you decide (đúng thiết kế ADR 0006a A10h); menu có Staff + Roles | `BO-02-1440-light.png`* |
| BO-03 | Booking admin | tab Bills, Bank accounts | pass | pass | Cả hai tab 200 cho quản trị viên; số tài khoản bị che (•••• 4920) | `BO-03-bank-1440-light.png` |
| CRM-01 | CRM/CIS/Booking API | `workqueue/v1/counts` | blocked | **không phải lỗi** (bước kiểm không chạy được theo thiết kế) | Cookie CRM niêm phong AES-GCM, không có token trên trình duyệt; mọi đối chứng không token = 401 missing_bearer_token | (HTTP) |
| CRM-02 | CRM web | `/staff` | pass | pass (kèm quan sát O10) | `/staff` → `/staff/ops`; 0 lỗi, 0 response ≥ 400; không tràn ở 390 | `CRM-02-1440-light.png` |
| API-01 | 3 API | `workqueue/v1/counts` | pass | pass | Không token → 401 missing_bearer_token, `Cache-Control: no-store` cả ba | (HTTP) |
| API-02 | 3 API | `workqueue/v1/counts` | pass | pass | Có query string → 400 no_params trước khi kiểm token | (HTTP) |
| API-03 | 3 API | `workqueue/v1/counts` | pass | pass | Token giả → 401 invalid_token; kèm header view-as → 403 view_as_refused | (HTTP) |
| API-04 | CIS admin | `/admin/my-work`, liên kết thẳng | pass | pass | `/admin/my-work?x=1` → 307 `/admin/today?x=1`; `?assignee=me` → `/login?next=...`; không lộ nội dung | (HTTP) |

Tổng: 27 pass (BO-01 kèm lưu ý thời điểm), 4 fail khi chạy (2 lỗi thật, 2 kỳ vọng sai), 3 blocked (2 chưa phát hành,
1 bước kiểm không chạy được). Theo kết luận cuối: **2 lỗi thật, 0 lỗi nghiêm trọng**.

## 4. Lỗi thật đã xác nhận

### D1 (CIS-02): dòng "Live tours without a cover photo" mở trang không hiện con số của nó (nhỏ)

- Hiện tượng: Today ghi 683, nút Open mở `/admin/photos` không bộ lọc; trang chỉ hiện "Tours with photos 19% · 162 of 845
  live tours". Số 683 không xuất hiện ở đâu, chỉ suy ra được bằng 845 − 162.
- Nguyên nhân gốc: ô `tours_without_cover` (AA-1345) là ô tỉ lệ: `count = live − covered`, `filter = {}`, đường dẫn
  `/admin/photos`. Số liệu đúng (cùng `admin_photos.cover_coverage()`), nhưng trang Photos không có danh sách tour thiếu
  ảnh bìa và không đọc tham số lọc. Vi phạm ba cam kết: docstring `admin_my_work.py` ("a tile equals the total its target
  page shows for the same filter"), chú thích `admin_photos.py:105-109`, và ADR 0025 quyết định 1 + mục 6. Test đơn vị
  chỉ ghim `filter == {}` nên lỗ hổng không bị bắt.
- File: `apps/AA-CIS-App/api/routers/admin_my_work.py` (dòng ~214), `frontend/lib/myWork.ts:49`,
  `frontend/app/admin/photos/page.tsx`.
- Gợi ý sửa: thêm bộ lọc trên trang Photos, ví dụ `/admin/photos?tab=tours&cover=missing`, liệt kê tour đang phục vụ chưa
  có ảnh vị trí 1, cùng một helper WHERE với `COVER_COVERAGE_SQL`; đặt filter của ô là `{"cover": "missing"}` và thêm test
  parity (count == tổng danh sách). Cách tối thiểu: khi URL có `cover=missing`, KPI ghi thêm "683 live tours without a
  cover". Cân nhắc đổi chữ "683 waiting" thành "683 of 845 live tours". Kèm theo: thêm `unread_only` vào href của dòng
  Unread alerts để trang Notifications mở ở chế độ chưa đọc.

### D2 (BK-02): ô KPI "Supplier answers pending" đếm một thứ, mở danh sách thứ khác (nhỏ)

- Hiện tượng: ô ghi 0 (gợi ý "7 still to request") nhưng mở `/cases?status=confirmed,supplier_confirming` có 9 hồ sơ.
- Nguyên nhân gốc: giá trị là `d.requested` (số supplier booking ở trạng thái `requested`, từ
  `GET /booking/supplier-bookings/summary`), còn liên kết là `casesHref(["confirmed","supplier_confirming"])`. Hai đơn vị
  khác nhau (booking nhà cung cấp và hồ sơ chuyến đi), nên chỉ khớp khi trùng hợp. Trái nguyên tắc "cùng WHERE, không
  đếm hai lần" của ADR 0025 và bước kiểm số của AA-1394.
- File: `apps/AA-Booking/frontend/app/(staff)/today/_parts/TodayKpis.tsx` (dòng 182 href, 187 value).
- Gợi ý sửa: (a) giữ giá trị và trỏ liên kết tới danh sách supplier booking `status=requested` trên mọi nhà cung cấp
  (API đã có, cần một view, ví dụ một tab dưới `/suppliers`); hoặc (b) giữ liên kết và đổi giá trị + nhãn thành số hồ sơ
  ở `supplier_confirming` (lấy từ `by_status` của trip-cases summary như ô In progress), giữ requested/overdue làm gợi ý.
  Thêm test parity ô = tổng danh sách nó mở.

## 5. Không phải lỗi, và vì sao

| ID | Vì sao không phải lỗi | Việc cần làm với ca kiểm |
|---|---|---|
| BK-01 | Thiết kế AA-1318 chỉ gửi mục theo tên cho 9/20 hàng việc (`my_work_open_items.ITEMS` + 4 hàng hoá đơn nhà cung cấp); `contracts_ending_soon` không có hàm items nên `items=[]`, frontend (`todayRows.ts:57`) vẽ một dòng đếm. Đúng như implementation note AA-1318 (Tradeoffs). | Sửa kỳ vọng: "hàng việc gửi mục và có ≤ 5 mục thì hiện theo tên; hàng không gửi mục là một dòng". Dòng hợp đồng theo tên là tính năng mới, không phải sửa lỗi. |
| BO-02 | ADR 0006a A10h: e2e-owner là "an administrator with the owner marker", đứng thay tech lead, không bao giờ là chủ doanh nghiệp. `owner_today/access.py` cho viewer `preview` với `?preview=true` + `is_owner`. Không có preview thì viewer null. | Sửa kỳ vọng: "/today?view=owner hiện ghi chú Preview + Only you decide vì e2e-owner có is_owner". Ca "quản trị viên không có dấu thì không có preview" cần một danh tính khác (chưa có) hoặc test đơn vị. |
| CRM-01 | Cookie phiên `__Secure-aa_crm_staff_s` được niêm phong bằng `STAFF_SESSION_SECRET`; BFF gắn token phía máy chủ và client crm-staff là confidential (ADR 0006b quyết định 6). Trình duyệt không bao giờ có token, đúng thiết kế. Phía CRM từ chối crm-staff với 403 wrong_audience đã có trong mã (`workqueue_guard.py`) và test đơn vị. | Không mở secret `crm/dev/web`. Cần một đường lấy token crm-staff được duyệt (ví dụ thêm danh tính vào `signin.cjs` trả token trong bộ nhớ) để kiểm nửa CIS + Booking; tới lúc đó coi là lỗ hổng phủ kiểm, không phải lỗi. |
| CIS-14 | Relay và chip liên ứng dụng chưa được xây (chỉ #1854 route số đếm trên main); `/admin/today/peers` trả 404. Ca tự dặn ghi BLOCKED. | Chạy lại khi giai đoạn sau lên main và live. |
| BK-11 | Giống CIS-14. Đường dẫn `/booking/today/peers` là đoán của ca kiểm. Phần dòng trên Today là AA-1390 (Backlog, dự kiến S311), không phải AA-1389. | Đổi issue của ca thành AA-1390; đọc tên route thật khi có mã. |

## 6. Phát hiện khác (chưa qua bước xác minh, cần tech lead phân loại)

| # | Ca | Phát hiện | Mức đề xuất |
|---|---|---|---|
| F1 | CIS-10 | Đi theo liên kết VI một lần thì trình đọc lưu `aa_docs_lang=vi` vĩnh viễn (`docs/page.tsx` `writeDocLang` trên đường `.vi.md`). Quay về EN, "Your job here" (`#doc-tech-lead-admin`) mở trang tiếng Việt, không có tiêu đề nào mang anchor đó nên đứng ở đầu trang. Tái hiện live (`cis-10b.json`, ảnh `CIS-10-en-after-vi-1440-light.png`). Gợi ý: liên kết mang `lang=en|vi`, hoặc trình đọc không lưu lựa chọn khi đi theo liên kết bản dịch. | Nhỏ, nhiều khả năng là lỗi thật |
| F2 | CIS-02/07 | Today đánh dấu 25 dòng Review Queue là "59 d late" (theo thời gian chờ của hàng việc), còn Review Queue ghi cùng các dòng "Due 12 Dec 2026" và `?due=late` = 0 (theo hạn của người duyệt). Hai trang dùng hai định nghĩa "late". | Cần quyết định thiết kế |
| F3 | CIS-03 | `/admin/overview` ở 390 px cuộn ngang: scrollWidth 401 / clientWidth 390, do các span của dải uptime. | Nhỏ |
| F4 | CIS-03 | Chuông còn giữ thông báo SEV1 "0 of 1 tasks running" ngày 7–8/12 ghi "Needs attention on the status page", trong khi trang trạng thái hiện 0 cảnh báo mở. | Quan sát |
| F5 | CIS-04 | Thân thông báo "replies cut at their token ceiling" hiện khoá cài đặt `cis.ops.reply_cut_alert_pct`. | Rất nhỏ |
| F6 | CIS-08 | Trạng thái rỗng của `?assignee=me` ghi chung "Review queue is empty", không nói "không có gì giao cho bạn". | Rất nhỏ |
| F7 | CIS-09 | Ngày hạn ngoài khoảng chỉ làm nút Assign bị khoá, không có thông báo lỗi tại chỗ. Danh sách người duyệt có một tài khoản break-glass như người duyệt thường. | Nhỏ / cần xem |
| F8 | BK-01 | LATE 7 chỉ là 4 bản ghi: BIL-000002 và BIL-000003 mỗi cái hiện hai lần (quá hạn + cần trả), hai dòng giống hệt, không ghi thuộc hàng việc nào. | Nhỏ (UX) |
| F9 | BK-04 | Mở hướng dẫn CIS khi chưa đăng nhập CIS: trang đăng nhập chỉ giữ hash `#doc-tech-lead-admin`, mất `/admin/docs?path=...`; đăng nhập xong có thể không quay lại hướng dẫn. Chưa kiểm tiếp. | Cần kiểm |
| F10 | CRM-02 | axe: chữ thương hiệu "AA staff console" #db9628 trên #ffffff, tỉ lệ 2.49:1 (cần 4.5:1), mọi trang `/staff`, có từ trước AA-1389. | Nhỏ (kit / brand) |
| F11 | BK-03 | axe moderate `skip-link`: liên kết bỏ qua trỏ `#main` không có đích. | Rất nhỏ |
| F12 | CIS-11, BO-03 | Sự cố tạm: 1 lần 503 "search index is being updated"; 404 chunk `/_next/static` trong lúc Booking admin đang rolling deploy (ổn định sau 1 phút). | Không cần làm |
| F13 | BO-01 | Cửa sổ ±2 phút giữa CIS-02 (10:01) và lệnh đếm (10:59) không đạt; 13/13 số vẫn khớp trên Dev yên tĩnh. | Lưu ý phương pháp |

## 7. Việc còn lại cho tech lead

1. Chạy Phần B của runbook (bước B1–B12): View as "Content + B2B desk" ở CIS và Booking; áp preset cho tài khoản thật
   rồi chạy `staff_preset_check.py` qua ECS exec qua S3 (`presets.content_b2b_desk = 1`); quyết định tài khoản quản trị
   thứ ba (đăng nhập cuối 19/10); kiểm trang của chủ doanh nghiệp bằng phiên của chị; `/today?view=owner` (ảnh desktop +
   mobile vào bằng chứng runbook Booking); một quyết định thật trong ngăn kéo Only you decide; một tour thật ở Review
   Queue (một dòng `review.decided`); Assign unassigned; lời nhắc duyệt 08:00; công tắc workqueue (503
   `workqueue_disabled` + dòng nhật ký) và cài đặt SLA vùng `today`; Reply-To của hộp thư vai trò; kết luận rà soát bảo
   mật trên PR AA-1389 và quyết định Phase B (`forbid_aud`) trước prod / đại lý trả tiền đầu tiên.
2. Mở việc sửa D1 (CIS, ô ảnh bìa + bộ lọc unread) và D2 (Booking, ô Supplier answers pending), mỗi việc kèm test parity.
3. Phân loại F1–F11; F1 và F2 nên quyết định sớm vì ảnh hưởng trực tiếp tới hai trang Today.
4. Sửa các ca kiểm BK-01, BO-02, BK-11 (issue AA-1390) và CRM-01 (đường lấy token crm-staff) trước lần UAT sau.
5. Chạy lại CIS-14 và BK-11 khi phần relay liên ứng dụng lên main và live.

## 8. Ảnh chụp

Đưa vào git (nén bằng `tools/docs/compress_images.py`, tổng ~550 KiB) tại `docs/guides/images/today-test/`:
`cis-today-1440-light.png` (CIS-01), `cis-bell-1440-light.png` (CIS-04), `cis-review-assigned-to-me-1440-light.png`
(CIS-08), `cis-role-guide-1440-light.png` (CIS-10), `booking-today-1440-light.png` và `booking-today-390-light.png`
(BK-01), `booking-supplier-360-1440-light.png` (BK-06), `booking-hotel-drawer-1440-light.png` (BK-07),
`booking-b2b-desk-1440-light.png` (BK-09), `booking-owner-preview-1440-light.png` (BO-02). Ảnh Review Queue đầy đủ
(CIS-07) không đưa vào vì hiện tên người duyệt.

Không đưa vào git (118 file trong `.tmp-session/S309/uat/shots/`):

- CIS: `CIS-01-*` (4), `CIS-02-*` (4) + `CIS-02-photos-1440-light.png`, `CIS-03-*` (4), `CIS-04-*` (4),
  `CIS-05-today-*` (4), `CIS-05-notif-*` (4), `CIS-06-*` (4), `CIS-07-*` (4), `CIS-08-*` (4),
  `CIS-09-assign-unassigned-1440-light.png`, `CIS-09-reject-1440-light.png`, `CIS-10-*` (4) +
  `CIS-10-vi-1440-light.png` + `CIS-10-en-after-vi-1440-light.png`, `CIS-11-*` (4), `CIS-12-*` (4), `CIS-12-roles-*` (4).
- Booking: `BK-01-*` (4), `BK-03-*` (4) + `BK-03-*-full.png` (4), `BK-04-1440-light-vi.png`,
  `BK-04-popup-1440-light.png`, `BK-05-1440-light.png`, `BK-06-1440-light.png`, `BK-06-1440-dark.png`,
  `BK-06-390-light.png`, `BK-07-*` (4), `BK-07-drawer-*` (4), `BK-07-page-*` (4), `BK-08-1440-light.png`,
  `BK-08-390-light.png`, `BK-08-services-1440-light.png`, `BK-08-services-390-light.png`, `BK-09-1440-light.png`,
  `BK-09-1440-light-test.png`, `BK-09-1440-dark.png`, `BK-09-390-light.png`, `BK-09-390-dark.png`,
  `BK-09-on-request-1440-light.png`, `BK-09-supplier-gate-1440-light.png`, `BK-09-supplier-requests-1440-light.png`.
- Owner: `BO-02-*` (4) + `BO-02-sidebar-admin-1440-light.png`, `BO-03-bank-*` (4), `BO-03-bills-*` (4).
- CRM: `CRM-02-*` (4), `CRM-02-ops-1440-light.png`, `CRM-02-support-1440-light.png`.

Số liệu thô (JSON, không có token) nằm ở `.tmp-session/S309/uat/scripts/` (`cis-01.json`, `cis-02-counts.json`,
`cis-03-04.json`, `cis-05*.json`, `cis-07-09.json`, `cis-10-11.json`, `cis-10b.json`, `cis-12.json`, `cis-13.json`,
`bk-0102.json`, `bk-02-counts.json`, `bk-0708b.json`, `bk-10.json`, `bo-bo01.json`, `bo-bo02.json`, `bo-bo03*.json`,
`crm-01-02b.json`, `crm-02.json`, `g5_api_probes.mjs`).
