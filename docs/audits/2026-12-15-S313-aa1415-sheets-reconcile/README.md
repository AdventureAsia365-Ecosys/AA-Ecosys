# AA-1415 giai đoạn 1 — đọc mọi tab của 27 file sheet và đối chiếu tour với CIS (S313, 15/12/2026)

Tác nhân: Claude Code (lane l6-aa1415-sheets-reconcile, chỉ đọc). Không ghi gì lên Drive, AWS hay DB.
Giai đoạn này chỉ có: phân loại tab, gộp tour, công cụ đối chiếu `tools/content/sheets_reconcile.py`, script export CIS
chỉ đọc, và bản giao việc cho lane sửa Upload của CIS (phạm vi 4–5 của AA-1415, làm sau).

Nguồn:
- 27 file (22 Google Sheet + 5 xlsx) trong 9 thư mục CON-44 có sheet (`docs/audits/2026-12-12-S312-session/con44/report.md`
  mục 1.2). Ngày 15/12 đã đọc lại bằng connector: tên và kích thước của cả 53 tab (`get_spreadsheet`), dòng tiêu đề của
  từng tab Google Sheet (`get_values`), và `modifiedTime` trên Drive của cả 27 file. **Không file nào đổi kể từ lượt đọc
  đầy đủ của S312 (12/12)**: file sửa gần nhất là LAOS (new template) và MONGOLIA (new template), ngày 02/11/2026.
  Vì thế nội dung từng dòng lấy từ bản trích S312 (`.tmp-session/S312/con44/tours-<nước>.json`, đọc hết mọi tab), được
  gộp lại thành một định dạng chung.
- Bản ghi tour đã chuẩn hoá: `.tmp-session/S313/aa1415/sheets.json` (schema `aa1415.sheets.v1`, **không commit**; chỉ giữ
  trường của tour, không có cột liên hệ nhà cung cấp). Script gộp: `.tmp-session/S313/aa1415/build_sheets_json.py`.
- Phía CIS: script export chỉ đọc `scripts/cis_tours_export.py` (bản trong thư mục này giống hệt
  `.tmp-session/S313/aa1415/cis_tours_export.py`). Agent điều phối chạy qua ECS exec; trong lúc chờ, bảng tạm ở mục 3.2
  dùng lượt đi route admin của S312.

---

## 1. Phân loại 53 tab của 27 file

Xếp loại theo **dòng tiêu đề và nội dung**, không theo tên tab. Ví dụ: tab "Tour Data" của *Philippines's PROVIDERS*
thực ra là danh bạ nhà cung cấp, không phải danh sách tour.

Loại tab:
- **template**: mẫu 19 cột, mỗi tour một dòng (`country, name, subtitle, duration, summary, highlights, itineraries,
  provider, activities, includes, excludes, sku, description, period, price, links, group_size, feature, best_time_to_go`).
- **khối**: bố cục khối, một dòng đầu cho mỗi tour (có NAME), sau đó mỗi ngày lịch trình một dòng.
- **giá**: bảng giá net (khách sạn, đưa đón). **tham khảo**: dữ liệu không phải tour (đường bay, điểm halal, thống kê).
- **NCC**: nhà cung cấp hoặc liên hệ. **trùng/xoá**: danh sách cặp trùng, nhóm tương tự, danh sách cần xoá.
- **bản chép**: chép lại tab khác (không thêm tour).

| # | Nước | File | Loại file | Tab | Loại tab | Nội dung |
|---|---|---|---|---|---|---|
| 1 | Bhutan | BHUTAN (new template) | GSheet | Tour Data | template | 33 tour (Blue Poppy 12, Wangchuk 21) |
| 2 | Bhutan | Wangchuk Tours & Trek | GSheet | tours | khối | 21 tour; cột A **không tiêu đề** ghi loại tour |
| 3 | Bhutan | bluepoppybhutan.com | GSheet | tours | khối | 12 tour; cột A "Region" |
| 4 | Bhutan | providers of bhutan | GSheet | info | NCC | 2 nhà cung cấp |
| 5 | China | CHINA ( NEW Template) | GSheet | Tour Data | template | 119 + 3 tour viết lại |
| 6 | China | CHINA ( NEW Template) | GSheet | Copy of Tour Data | bản chép | 38 dòng chép từ Tour Data |
| 7 | China | CHINA | GSheet | TOURS | khối | 119 tour |
| 8 | China | CHINA | GSheet | tổng hợp | tham khảo | thống kê số ngày theo nhà cung cấp |
| 9 | China | CHINA | GSheet | Bản sao của Overlapping Tours | trùng/xoá | 14 cặp trùng (Tour 1 / Tour 2 / Overlap Type) |
| 10 | China | CHINA_overlapping_tours.xlsx | xlsx | tours | bản chép | bản xuất của TOURS |
| 11 | China | CHINA_overlapping_tours.xlsx | xlsx | tổng hợp | tham khảo | như tab 8 |
| 12 | China | CHINA_overlapping_tours.xlsx | xlsx | Overlapping Tours | trùng/xoá | như tab 9 |
| 13 | China | CHINA_overlapping_tours.xlsx | xlsx | Trang tính1 | trùng/xoá | **danh sách xoá**: 11 tour adventure.asia |
| 14 | South Korea | KOREA (new template) | GSheet | Tour Data | template | 30 tour |
| 15 | South Korea | SOUTH KOREA | GSheet | tours | khối | 30 tour |
| 16 | South Korea | SOUTH KOREA | GSheet | providers | NCC | 11 nhà cung cấp |
| 17 | Laos | LAOS (new template) | GSheet | Tour Data | template | 61 tour + 1 dòng ngăn "2026" |
| 18 | Laos | tiger trail 's products | GSheet | join-in (2) | khối | 2 tour |
| 19 | Laos | tiger trail 's products | GSheet | classic tour (15) | khối | 15 tour |
| 20 | Laos | tiger trail 's products | GSheet | BIKING/CYCLING (30) | khối | 30 tour |
| 21 | Laos | tiger trail 's products | GSheet | LUXURY (7) | khối | 7 tour |
| 22 | Laos | tiger trail 's products | GSheet | student/village (4) | khối | 4 chương trình |
| 23 | Laos | tiger trail 's products | GSheet | GERMAN (8) | khối | 8 bản tiếng Đức của tour có sẵn (không phải tour mới) |
| 24 | Laos | join-in tours | GSheet | Trang tính1 | bản chép | chép tab 18 |
| 25 | Laos | Transfer Rates Airport and Train Stations.xlsx | xlsx | (1 tab) | giá | 22 giá đưa đón net |
| 26 | Laos | Information - flight connections May 2024.xlsx | xlsx | Sheet1 | tham khảo | 44 đường bay |
| 27 | Laos | Facilities for Muslim travelers.xlsx | xlsx | Mosques | tham khảo | 5 nhà thờ Hồi giáo |
| 28 | Laos | Facilities for Muslim travelers.xlsx | xlsx | Halal Restaurants | tham khảo | 20 nhà hàng halal |
| 29–34 | Laos | Hotel Rates by Region.xlsx | xlsx | Vientiane, Luang Prabang, Vang Vieng, Northern Laos, Central Laos, Southern Laos Pakse | giá | khoảng 95 khách sạn, giá net 2025–2027 |
| 35 | Mongolia | MONGOLIA (new template) | GSheet | Tour Data | template | 17 tour; tiêu đề cột T là một câu lệnh LLM dán nhầm |
| 36 | Mongolia | MONGOLIA (17) | GSheet | TOURS (17) | khối | 17 tour |
| 37 | Mongolia | MONGOLIA (17) | GSheet | INFO | NCC | 1 nhà cung cấp (không có dòng tiêu đề) |
| 38 | Pakistan | PAKISTAN (new template) | GSheet | Tour Data | template | 18 tour |
| 39 | Pakistan | pakistan (9) | GSheet | Trang tính1 | khối | 19 tour (PK-19 chỉ có ở đây) |
| 40 | Philippines | PHILIPPINES (NEW TEMPLATE | GSheet | Tour Data | template | 72 tour; thêm cột A **không tiêu đề** (loại tour) và cột U ngoài tiêu đề |
| 41 | Philippines | Philippines's PROVIDERS | GSheet | Tour Data | NCC | 1 nhà cung cấp |
| 42 | Sri Lanka | Sri Lanka - best of lanka | GSheet | Tours in Sri Lanka | khối | 120 tour nhiều ngày |
| 43 | Sri Lanka | Sri Lanka - best of lanka | GSheet | Day Tours & Excursions in Sri Lanka | khối | 31 tour trong ngày |
| 44 | Sri Lanka | Sri Lanka - best of lanka | GSheet | Sri Lanka & Maldives Tours & Holidays | khối | 15 tour Sri Lanka + Maldives / chỉ Maldives |
| 45 | Sri Lanka | Sri Lanka - best of lanka | GSheet | PROVIDERS | NCC | 4 dòng |
| 46 | Sri Lanka | SRI-LANDKA (new template) | GSheet | Tour Data | template | 116 tour |
| 47 | Sri Lanka | Sri-lanka - horizon voyages | GSheet | horizon voyages | khối | 70 dòng tour → 56 tour khác nhau |
| 48 | Sri Lanka | Sri-lanka - horizon voyages | GSheet | PROVIDERS | NCC | 4 dòng |
| 49 | Taiwan | TAIWAN (new template) | GSheet | Tour Data | template | 36 tour |
| 50 | Taiwan | TAIWAN | GSheet | taiwanoutdoors | khối | 46 lần đăng (37 tour, 9 bản listing website trùng) |
| 51 | Taiwan | TAIWAN | GSheet | Duplicates & Similar | trùng/xoá | 12 nhóm trùng, ghi "One should be removed" nhưng không nói bỏ bản nào |
| 52 | Taiwan | TAIWAN | GSheet | PROVIDERS | NCC | 2 nhà cung cấp |
| 53 | Taiwan | TAIWAN | GSheet | 2. | khối | 6 tour Taiwan Adventures |

Tổng: template 9 tab, khối 18 tab, bản chép 3, trùng/xoá 4, NCC 7, giá 7, tham khảo 5 (53 tab).
Thailand, Vietnam, kho ảnh Sri Lanka 25/11: không có sheet. Tour đi qua Thái (4) và Việt (7) nằm trong file Lào.
Ngoài 27 file: 79 tour ngắn có mã của Lào chỉ có trong PDF "Short Excursions Agent Rates", không có trong sheet nào,
nên không nằm trong phép đối chiếu này.

---

## 2. Gộp tour (phía sheet)

Mỗi tour một bản ghi. Tour có ở template và ở tab khối được gộp làm một; nguồn chính là dòng template (hoặc dòng đầu khối
nếu tour không có trong template), các nơi khác ghi ở `also_in` (file, tab, dòng).

| Nước | Tour | Không có lịch trình | Có highlights | Có inclusions | Có exclusions | Có mùa đi | Có giá (chữ) | Danh sách xoá | Qua nước khác | Cặp trùng / chồng |
|---|---|---|---|---|---|---|---|---|---|---|
| Bhutan | 33 | 0 | 1 | 21 | 21 | 33 | 20 | 0 | 0 | 18 |
| China | 121 | 0 | 20 | 114 | 102 | 0 | 119 | 11 | 0 | 18 |
| Laos | 61 | 0 | 26 | 61 | 59 | 1 | 55 | 0 | 11 (Thái 4, Việt 7) | 33 |
| Mongolia | 17 | 0 | 0 | 17 | 17 | 17 | 0 | 0 | 0 | 13 |
| Pakistan | 19 | 1 | 8 | 16 | 16 | 15 | 11 | 0 | 0 | 16 |
| Philippines | 72 | 25 | 21 | 48 | 24 | 0 | 4 | 0 | 0 | 11 |
| South Korea | 30 | 0 | 28 | 29 | 21 | 3 | 27 | 0 | 0 | 9 |
| Sri Lanka | 222 | 3 | 161 | 221 | 88 | 0 | 165 | 0 | 18 (Maldives) | 89 |
| Taiwan | 43 | 6 | 37 | 43 | 15 | 0 | 29 | 0 | 0 | 8 |
| **Tổng** | **618** | **35** | | | | | | **11** | **29** | **215** |

Ghi chú:
- China 121 tour: 122 dòng template trừ 1 tour viết lại gộp vào cat-349 (S312).
- Mongolia "highlights = 0": cột HIGHLIGHTS của sheet là đoạn tổng quan, không phải gạch đầu dòng.
- Mongolia giá = 0: ô PRICE duy nhất là giá dịch vụ thêm, không phải giá tour.
- Cặp trùng / chồng: cặp nhóm content tự ghi (tab Overlapping, Duplicates & Similar) và cặp S312 đo được (cùng tên,
  giống lịch trình). 3 cặp Mongolia ghi theo nhóm ngày, không trỏ về một tour, nên chỉ giữ làm ghi chú.

---

## 3. Đối chiếu với CIS

### 3.1 Bảng chính (export CIS thật, ECS exec cis_app, 15/12/2026 08:24 +07, 991 tour)

Phía CIS từ `cis_tours_export.py` (COUNT=991); phía sheet như mục 2. Chạy `tools/content/sheets_reconcile.py`.

| Country | In sheets | CIS active | CIS phasing out | CIS retired / inactive | CIS trashed | Matched (active) | Only in CIS retired | Only in CIS trash | Sheet, not in CIS | CIS active, not in sheets | Matched, differing | Low confidence | Removal list, still active | Removal list, phasing out |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bhutan | 33 | 32 | 0 | 0 | 7 | 32 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| China | 121 | 121 | 0 | 0 | 0 | 121 | 0 | 0 | 0 | 0 | 3 | 0 | 11 | 0 |
| India | 0 | 199 | 0 | 37 | 4 | 0 | 0 | 0 | 0 | 199 | 0 | 0 | 0 | 0 |
| Japan | 0 | 79 | 0 | 0 | 25 | 0 | 0 | 0 | 0 | 79 | 0 | 0 | 0 | 0 |
| Laos | 61 | 45 | 0 | 1 | 5 | 49 | 1 | 5 | 6 | 0 | 14 | 6 | 0 | 0 |
| Mongolia | 17 | 17 | 0 | 0 | 0 | 17 | 0 | 0 | 0 | 0 | 17 | 0 | 0 | 0 |
| Nepal | 0 | 83 | 0 | 3 | 1 | 0 | 0 | 0 | 0 | 83 | 0 | 0 | 0 | 0 |
| Pakistan | 19 | 18 | 0 | 0 | 0 | 18 | 0 | 0 | 1 | 0 | 3 | 0 | 0 | 0 |
| Philippines | 72 | 46 | 0 | 0 | 1 | 46 | 0 | 1 | 25 | 0 | 0 | 0 | 0 | 0 |
| South Korea | 30 | 30 | 0 | 0 | 0 | 30 | 0 | 0 | 0 | 0 | 4 | 1 | 0 | 0 |
| Sri Lanka | 222 | 126 | 0 | 0 | 0 | 125 | 0 | 0 | 97 | 1 | 41 | 6 | 0 | 0 |
| Taiwan | 43 | 36 | 0 | 0 | 2 | 35 | 0 | 0 | 8 | 1 | 21 | 0 | 0 | 0 |
| Thailand | 0 | 38 | 0 | 6 | 2 | 0 | 0 | 0 | 0 | 35 | 0 | 0 | 0 | 0 |
| Vietnam | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **618** | **871** | **0** | **47** | **47** | **473** | **1** | **7** | **137** | **398** | **103** | **13** | **11** | **0** |

Field differences of matched tours (count of tours):

- China: exclusions (sheet only) 1; highlights (CIS only) 1; inclusions (sheet only) 1; itinerary days (differs) 1
- Laos: best_time_to_go (sheet only) 1; days (differs) 2; exclusions (sheet only) 1; inclusions (sheet only) 1; itinerary (sheet only) 1; itinerary days (differs) 1; price_text (CIS only) 1; price_text (sheet only) 4; title (differs) 4
- Mongolia: best_time_to_go (sheet only) 17; highlights (CIS only) 14; itinerary days (differs) 5; price_text (CIS only) 1
- Pakistan: best_time_to_go (sheet only) 2; exclusions (sheet only) 1; inclusions (sheet only) 1; price_text (sheet only) 1
- South Korea: best_time_to_go (sheet only) 3; title (differs) 1
- Sri Lanka: best_time_to_go (CIS only) 1; exclusions (sheet only) 6; inclusions (sheet only) 11; itinerary days (differs) 33; price_text (CIS only) 5; title (differs) 4
- Taiwan: inclusions (sheet only) 1; itinerary days (differs) 11; price_text (sheet only) 9

Removal-list tours still active in CIS: 11
- China aa-210 Geat Wall Hiking And Camping (published: yes)
- China aa-53 Discover China Tour (published: yes)
- China aa-158 Highlights Of China (published: yes)
- China aa-208 Gourmet China (published: yes)
- China aa-209 China Family Adventure (published: yes)
- China aa-52 Highlights of Tibet Tour (published: yes)
- China aa-103 Hong Kong To Beijing Bullet Train Journey (published: yes)
- China aa-105 Exploring Beijing To Hong Kong Route (published: yes)
- China aa-157 Tibet Encompassed (published: yes)
- China aa-51 Tibet Adventure Tour (published: yes)
- China aa-156 Essential China Tour (published: yes)

Removal-list tours already phasing out in CIS: 0

Overlap pairs with both tours live in CIS: 164
- Bhutan, name_or_text: 17
- China, content_similarity: 4
- China, overlap_tab: 14
- Laos, itinerary_similarity: 2
- Laos, same_title: 16
- Mongolia, itinerary_overlap: 10
- Pakistan, route_overlap: 16
- Philippines, content_overlap: 10
- South Korea, route_overlap: 9
- Sri Lanka, itinerary_overlap: 63
- Taiwan, similar: 3

### 3.2 Bảng tạm: cùng script, phía CIS lấy từ lượt đi route admin của S312 (12/12)

Dữ liệu CIS ở đây là `cis-tours.json` của S312 (`GET /admin/tours`), đổi sang định dạng export bằng
`.tmp-session/S313/aa1415/s312_route_to_cis.py`. Giới hạn của bảng tạm:
- route chỉ trả tour **có lịch trình**: tour không có lịch trình trong bảng gốc không hiện ra;
- route không có cờ `best_time_to_go`, nên bảng tạm dùng cờ `period` thay. **Cột "mùa đi: chỉ sheet có" (Bhutan 33,
  Pakistan 15) vì thế có thể là do route, chưa chắc CIS mất thật**; export DB đọc đúng cột `best_time_to_go`.
- route đếm ngày lịch trình theo dòng "Day n"; export DB đếm cả "Days 5–6", "DAY 01 |", "Day One".

| Nước | Trong sheet | CIS đang hoạt động | CIS đang phase out | CIS đã retire / inactive | CIS thùng rác | Khớp (đang hoạt động) | Chỉ khớp bản đã retire | Chỉ khớp bản thùng rác | Sheet có, CIS chưa có | CIS có, sheet không có | Khớp nhưng lệch | Tin cậy thấp | Danh sách xoá còn hoạt động | Danh sách xoá đang phase out |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bhutan | 33 | 32 | 0 | 0 | 7 | 32 | 0 | 1 | 0 | 0 | 33 | 0 | 0 | 0 |
| China | 121 | 121 | 0 | 0 | 0 | 121 | 0 | 0 | 0 | 0 | 3 | 0 | 11 | 0 |
| Laos | 61 | 45 | 0 | 1 | 5 | 49 | 1 | 5 | 6 | 0 | 14 | 6 | 0 | 0 |
| Mongolia | 17 | 17 | 0 | 0 | 0 | 17 | 0 | 0 | 0 | 0 | 14 | 0 | 0 | 0 |
| Pakistan | 19 | 18 | 0 | 0 | 0 | 18 | 0 | 0 | 1 | 0 | 15 | 0 | 0 | 0 |
| Philippines | 72 | 46 | 0 | 0 | 1 | 46 | 0 | 1 | 25 | 0 | 1 | 0 | 0 | 0 |
| South Korea | 30 | 30 | 0 | 0 | 0 | 30 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| Sri Lanka | 222 | 126 | 0 | 0 | 0 | 125 | 0 | 0 | 97 | 1 | 42 | 6 | 0 | 0 |
| Taiwan | 43 | 36 | 0 | 0 | 0 | 35 | 0 | 0 | 8 | 1 | 21 | 0 | 0 | 0 |
| Thailand | 0 | 37 | 0 | 6 | 1 | 0 | 0 | 0 | 0 | 34 | 0 | 0 | 0 | 0 |
| Vietnam | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Tổng** | **618** | **509** | **0** | **7** | **14** | **473** | **1** | **7** | **137** | **36** | **144** | **13** | **11** | **0** |

Trước khi tách trạng thái retire, bảng này **khớp từng số** với bảng tổng của S312 (`tour-content-report.md` mục 1:
618 / 516 / 14 / 474 / 7 / 137 / 42), dù script S312 và script mới viết riêng. Khác biệt:
- tin cậy thấp 13 so với 9, vì script mới coi cả tour cùng tên nhưng lệch số ngày là tin cậy thấp (Ride the Trail
  12/14, Luang Prabang - Hoi An 17/18, LK-032, LK-106);
- script giờ tách trạng thái CIS thành đang hoạt động / đã retire / thùng rác: tour có `lifecycle_stage = retired` hoặc
  bản master `inactive` (đã ngưng bán nhưng chưa vào thùng rác) là "đã retire", không tính vào "đang hoạt động", "CIS
  có, sheet không có", "danh sách xoá còn hoạt động" hay cặp trùng còn sống. Tour `phasing_out` vẫn tính là đang hoạt
  động (còn bán) nhưng có cột riêng, và tour trong danh sách xoá đang phase out được tách khỏi cột "còn hoạt động".
  Route admin S312 trả `master_status` (7 tour `inactive`: 1 Lào, 6 Thái) nhưng không có `lifecycle_stage`, nên cột
  phase out ở bảng tạm là 0; export DB mới đọc được cột đó.

Đọc bảng:
- 137 tour sheet chưa có trong CIS: Philippines 25 day trip (không có lịch trình theo ngày), Sri Lanka 97 (tour trong ngày
  31, Sri Lanka + Maldives 7, chỉ Maldives 8, Horizon 43, 4 tour template, 4 tour Beach and Wildlife), Taiwan 8, Lào 6,
  Pakistan 1. 35 trong số đó không có lịch trình, nên đường Upload hiện tại sẽ bỏ chúng (mục 4).
- 36 tour CIS đang hoạt động không có trong sheet: 34 tour Thái từ `THAILAND.xlsx` (file không nằm trong thư mục CON-44
  nào), "Sri Lanka Highlights Express" (file lẻ `HV-LK-006_…xlsx`) và bản listing website trùng của Dabajianshan
  (Taiwan). Thêm 6 tour Thái cùng file đã `inactive` (S312 đếm chung thành 42).
- 1 tour chỉ khớp bản đã retire: SOUTHERN LAOS (LA-06, master `inactive`; S312 đếm là khớp đang hoạt động).
- 7 tour chỉ khớp bản trong thùng rác: GLIMPSE OF BHUTAN (BT-WT-12), 5 tour Lào (LA-14, LA-55, LA-56, LA-57, LA-58),
  BUTANDING (TAP-10, trùng BRC-02).
- **11 tour trong danh sách xoá của China vẫn đang published**: aa-210, aa-53, aa-158, aa-208, aa-209, aa-52, aa-103,
  aa-105, aa-157, aa-51, aa-156 (tên ở `tour-content-report.md` mục 2 China).
- 164 cặp trùng / chồng có cả hai tour đang hoạt động trong CIS (Sri Lanka 63, Laos 18, Bhutan 17, Pakistan 16,
  China 18, Mongolia 10, Philippines 10, South Korea 9, Taiwan 3; S312 đếm 166 vì gồm 2 cặp Lào có LA-06 đã inactive). Phần lớn là cặp cùng tuyến khác nhà cung cấp hoặc
  bản classic/luxury, không phải lỗi; danh sách để nhân viên content xem, không tự gỡ.

Khác biệt trường ở tour đã khớp (số tour; "chỉ sheet có" = CIS mất trường đó):
- Bhutan: mùa đi chỉ sheet có 33 (xem giới hạn ở trên); số ngày lịch trình lệch 1 (LAYA-GASA).
- China: inclusions 1, exclusions 1 chỉ sheet có; highlights chỉ CIS có 1; số ngày lịch trình lệch 1.
- Laos: tên lệch 4 (CIS cắt tên), số ngày lệch 2 (Ride the Trail, Luang Prabang - Hoi An), giá chỉ sheet có 4,
  inclusions / exclusions / mùa đi chỉ sheet có 1.
- Mongolia: highlights chỉ CIS có 14 (CIS lưu đoạn tổng quan vào highlights), số ngày lịch trình lệch 5.
- Pakistan: mùa đi chỉ sheet có 15; PK-10 thiếu inclusions, exclusions, giá.
- Sri Lanka: inclusions chỉ sheet có 11, exclusions 6 (các file lẻ); số ngày lịch trình lệch 35 (phần lớn do cách đếm);
  tên lệch 4.
- Taiwan: giá chỉ sheet có 9 (giá nằm ở bản listing website trùng); số ngày lịch trình lệch 11; inclusions 1.

---

## 4. Cột và dòng CIS sẽ mất nếu nhập các sheet này qua Upload hiện tại

Đối chiếu dòng tiêu đề thật (mục 1) với `COLUMN_MAP` (`services/ingestion/excel_parser.py:12-53`) sau khi chuẩn hoá tên
cột (`shared/llm_client/column_mapper.py:125-129`, AA-690), và với câu INSERT vào `raw_tours`
(`shared/repository/raw_tour_repository.py:32-50`, `services/tour_lifecycle/service.py:425-447`). CIS `origin/main`
95506a5de.

**a. Cột không có trong `COLUMN_MAP`: bị bỏ, chỉ ghi một dòng log `column_map_unmatched` (`column_mapper.py:157-163`)**

| Cột (tiêu đề thật) | Ở đâu | CIS mất gì |
|---|---|---|
| `INCLUSIONS & EXCLUSIONS` | Lào: 6 tab products + join-in tours | **toàn bộ inclusions và exclusions** của các tab này (tên chuẩn hoá "inclusions & exclusions" không khớp mục nào) |
| cột không tiêu đề ngay sau `PRICE (USD)` | Lào: classic, biking, luxury | cột giá thứ hai |
| `TYPE` | Sri Lanka: 3 tab best of lanka + horizon voyages | loại tour / nhóm (Day Tours in Colombo, Long Tours, Ramayana Trails…) |
| cột A không tiêu đề | Bhutan Wangchuk (loại tour), Philippines template (DAY TRIP, ROUND TRIP…), Taiwan (cột A, B) | loại tour, dấu đánh của nhóm content |
| cột U ngoài dòng tiêu đề | Philippines template | khách sạn của 4 circuit |
| `LINK TO WEDSITE` | Taiwan taiwanoutdoors, tab "2." | link nhà cung cấp (không khớp `links`) |
| `WHAT TO TAKE` | Taiwan tab "2." | đồ cần mang |
| tiêu đề cột T (một câu lệnh LLM) | Mongolia template | không có dữ liệu thật; nên bỏ nhưng phải báo |

**b. Cột đọc được nhưng không có chỗ lưu**: `region` (Blue Poppy "Region"), `trip_type`, `seo_title`, `seo_meta`, và
`raw_data` (cả dòng gốc, `excel_parser.py:178`). `raw_tours` không có các cột này; câu INSERT không ghi chúng.
Sheet, tab và số dòng nguồn cũng không được lưu (chỉ có tên file qua `raw_sources.filename`).

**c. Dòng bị bỏ**
- Chỉ đọc **tab đầu**: `pd.read_excel(..., header=0)` không truyền `sheet_name` (`excel_parser.py:88`). Ở 27 file, 11 file
  có nhiều tab; tab tour thứ hai trở đi (vd. China "Copy of Tour Data", Lào 5 tab products sau join-in, Sri Lanka 2 tab
  tour sau tab đầu, Taiwan tab "2.") không bao giờ được đọc.
- Dòng tiêu đề phải ở dòng 1, hoặc dòng 2 khi dòng 1 là nhãn nhóm của file xuất (`excel_parser.py:87-92`).
- Dòng nối (không có NAME) chỉ được nối **cột lịch trình** (`excel_parser.py:179-185`); ô khác ở dòng nối bị bỏ
  (vd. dòng phụ "INCLUSIONS / EXCLUSIONS" của Lào, highlights viết nhiều dòng).
- Tour không có lịch trình bị bỏ ở bước commit với lý do `empty_itinerary` (`services/ingestion/handler.py:206-218`):
  35 tour sheet (Philippines 25 day trip, Taiwan 6, Sri Lanka 3, Pakistan 1).
- Khi dưới 30 % cột khớp bảng tĩnh, parser gọi LLM để đoán cột (`column_mapper.py:157`, ngưỡng 0,3 viết cứng; có trả
  phí). Tab NCC hoặc tab trùng mà bị upload nhầm sẽ đi đường này.

**d. Đã sửa từ trước**: `best_time_to_go` và `group_size` (tiêu đề có gạch dưới) khớp được từ AA-690 (S206) nhờ chuẩn hoá
tên cột. Tour nhập trước S206 có thể vẫn trống hai trường này; export DB (mục 3.1) sẽ cho số thật.

---

## 5. Giao việc cho lane sửa CIS (phạm vi 4–5 của AA-1415)

Thứ tự: migration trước (MIG-4), rồi PR code. Số migration: lấy số kế tiếp trên `origin/main` của CIS lúc làm
(hiện mới nhất là 541, của AA-1413 drive source registry).

1. **Đọc mọi tab** (`excel_parser.py:88`): đọc tất cả sheet (`sheet_name=None` hoặc openpyxl), xếp loại từng tab theo dòng
   tiêu đề như mục 1 (template / khối / giá / NCC / tham khảo / trùng-xoá / bản chép). Upload preview liệt kê các tab,
   loại, số dòng; người dùng chọn tab tour cần nhập (mặc định: các tab template và khối). Tab giá / tham khảo / NCC
   không bao giờ nhập thành tour, chỉ liệt kê.
2. **Tìm dòng tiêu đề** trong vài dòng đầu (dòng có nhiều tên cột đã biết nhất), không chỉ dòng 1–2. Số dòng quét là
   setting có giá trị mặc định (không viết cứng).
3. **Không bỏ cột im lặng** (`column_mapper.py:157-163`): `build_dynamic_column_map` trả thêm danh sách cột không khớp;
   preview hiện "Các cột sẽ không được nhập" kèm tab. Thêm tên cột: `inclusions & exclusions` (tách theo dòng phụ
   INCLUSIONS / EXCLUSIONS, không tách được thì giữ cả khối ở inclusions và gắn cờ), `type` → loại tour,
   `link to website` / `link to wedsite` / `link / website` → `links`. Ngưỡng 0,3 của đường LLM chuyển thành setting.
4. **Gộp khối đủ cột** (`excel_parser.py:136-185`): dòng nối gộp mọi cột có chữ (không chỉ lịch trình); ghi lại dải dòng
   của tour.
5. **Lưu dòng gốc** (migration CIS, contract vì ALTER bảng có sẵn): thêm `raw_tours.raw_data jsonb` (dòng gốc, cột không
   khớp, region, trip_type, seo_*) và nguồn (`source_tab text`, `source_row_from int`, `source_row_to int`), rồi mở rộng
   hai câu INSERT (`raw_tour_repository.py:32-50`, `tour_lifecycle/service.py:425-447`). Cột mới phải có trong
   `db-schema-reference.md` (PR bot sau khi apply) trước khi PR code dùng nó.
6. **Tour không có lịch trình** (`handler.py:206-218`): preview đếm và liệt kê chúng theo tab, thay vì chỉ ghi vào
   `ingest_details`. Nhập day trip không lịch trình hay không là quyết định sản phẩm (25 day trip Philippines): mặc định
   giữ như hiện nay (không nhập), đưa lên trang quyết định tuần.
7. **Xuất tour còn thiếu** (phạm vi 4): từ kết quả `sheets_reconcile.py` (`missing_in_cis`), tạo file .xlsx theo template,
   tab đầu, gắn nhà cung cấp và nước, rồi đi qua Upload › Dup Review như hiện nay. Không ghi thẳng vào `raw_tours`.
8. **Báo cáo đối chiếu trên admin** (phạm vi 3): chuyển logic của `tools/content/sheets_reconcile.py` vào CIS (đọc nguồn
   `kind=sheets` của drive source registry), hai ngưỡng điểm thành setting admin, xuất CSV.
9. Test với file xlsx nhiều tab tự tạo (tên và nơi chốn bịa), gồm: tab NCC đứng đầu, tiêu đề ở dòng 3, cột
   `INCLUSIONS & EXCLUSIONS`, dòng nối có highlights, tour không lịch trình.

---

## 6. Cách chạy lại (agent điều phối)

1. Chạy `scripts/cis_tours_export.py` qua ECS exec trên `aa-cis-dev-api` (vai `cis_app`, chỉ đọc, một câu SELECT; đã qua
   `python3 .claude/hooks/pilot_pii_guard.py --check`). Lưu output vào `.tmp-session/S313/aa1415/cis.json` (file output
   ecsx nguyên bản cũng được: script đọc các dòng `TOUR_JSON=` và từ chối output bị cắt, dựa vào dòng `COUNT=`).
2. `python3 tools/content/sheets_reconcile.py --sheets .tmp-session/S313/aa1415/sheets.json --cis .tmp-session/S313/aa1415/cis.json --out-md .tmp-session/S313/aa1415/reconcile.md --out-json .tmp-session/S313/aa1415/reconcile.json --out-csv .tmp-session/S313/aa1415/reconcile.csv`
3. Dán bảng của `reconcile.md` vào mục 3.1, sửa các câu ở mục 3.2 và mục 4.d nếu số khác bảng tạm (nhất là mùa đi
   của Bhutan / Pakistan).

Giới hạn còn lại: so có hay không có dữ liệu, không so nội dung chữ; nhà cung cấp chưa dùng trong điểm ghép.
