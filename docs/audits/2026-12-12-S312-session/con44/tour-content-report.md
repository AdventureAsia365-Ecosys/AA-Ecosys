# CON-44: so tour trong sheet của nhóm content với tour trong CIS, theo nước

Nguồn số liệu: `tours-<nước>.json` (11 file, đọc sheet chỉ đọc ngày 12/12) và `cis-tours.json`. File thứ hai là kiểm kê CIS Dev, chỉ dùng GET, gồm 534 bản ghi; bỏ 4 tour SYNTHETIC còn 530.
Script ghép: `/home/nghiep/projects/AA-Ecosys/.tmp-session/S312/con44/scripts/compare_sheets_cis.py`. Kết quả đầy đủ theo từng tour: `/home/nghiep/projects/AA-Ecosys/.tmp-session/S312/con44/cmp/compare.json`, danh sách tên: `cmp/lists.txt`.

**Cách ghép:**
- Chuẩn hoá tên tour: chữ thường, bỏ dấu, bỏ ký tự đặc biệt, "&" thành "and". Dùng thêm tên phụ của cùng tour, ví dụ ô "GB-01 …", tên ở file cũ, tên bản trùng trên website.
- Cộng điểm khi số ngày bằng nhau. Mỗi tour chỉ ghép một lần.
- Tin cậy cao: tên khớp hẳn. Tin cậy thấp: tên CIS là phần đầu của tên sheet, hoặc tên gần giống (≥ 0,75).
- Không so được nhà cung cấp vì route CIS không trả trường này (chưa rõ).

---

## 1. Bảng tổng

| Nước | Tour trong sheet (khác nhau) | Tour trong CIS (đang hoạt động / thùng rác) | Khớp với tour CIS đang hoạt động | Chỉ khớp với bản trong thùng rác | Có trong sheet, chưa có trong CIS | Có trong CIS, không có trong sheet (hoạt động / thùng rác) | Khớp tin cậy thấp |
|---|---|---|---|---|---|---|---|
| Bhutan | 33 | 32 / 7 | 32 | 1 | 0 | 0 / 6 | 0 |
| China | 121 | 121 / 0 | 121 | 0 | 0 | 0 / 0 | 0 |
| South Korea | 30 | 30 / 0 | 30 | 0 | 0 | 0 / 0 | 1 |
| Laos | 61 | 46 / 5 | 50 (46 nằm ở CIS Lào, 3 ở CIS Thái, 1 ở CIS Việt) | 5 | 6 | 0 / 0 | 4 (thêm 3 cặp cùng tên, xem mục 2) |
| Mongolia | 17 | 17 / 0 | 17 | 0 | 0 | 0 / 0 | 0 |
| Pakistan | 19 | 18 / 0 | 18 | 0 | 1 | 0 / 0 | 0 |
| Philippines | 72 | 46 / 1 | 46 | 1 | 25 | 0 / 0 | 0 |
| Sri Lanka | 222 | 126 / 0 | 125 | 0 | 97 | 1 / 0 | 4 |
| Taiwan | 43 | 36 / 0 | 35 | 0 | 8 | 1 / 0 (bản trùng của TW-09) | 0 |
| Thailand | 0 sheet riêng (4 tour đi qua Thái nằm trong sheet Lào) | 43 / 1 | (3, đã tính ở Lào) | – | (1, đã tính ở Lào) | 40 / 1 | 0 |
| Vietnam | 0 sheet riêng (7 tour Lào–Việt nằm trong sheet Lào) | 1 / 0 | (6, đã tính ở Lào) | – | (1, đã tính ở Lào) | 0 / 0 | 0 |
| **Tổng** | **618** | **516 / 14** | **474** | **7** | **137** | **42 / 7** | **9** |

Đọc bảng:
- 618 = 474 + 7 + 137: mọi tour trong sheet đều rơi vào đúng một nhóm.
- 516 tour đang hoạt động trong CIS = 474 khớp với sheet + 42 không có trong sheet:
  - 40 tour Thái lấy từ `THAILAND.xlsx`. File này không nằm trong thư mục CON-44 nào, nên nguồn của chúng **chưa rõ**;
  - 1 tour Sri Lanka chỉ có trong một file lẻ;
  - 1 bản trùng ở Taiwan.
- 14 tour CIS trong thùng rác = 7 khớp với tour trong sheet + 6 tour từ file thử `bluepoppy_test_upload.xlsx` (Bhutan) + 1 tour Thái (Southern Hua Hin).
- Route `GET /admin/tours` chỉ trả tour **có lịch trình**. Những tour sheet không có lịch trình, như 25 day trip Philippines và LK-019, LK-020, LK-140 của Sri Lanka, có thể đang nằm trong bảng gốc mà không hiện ra. Với các tour này, "chưa có trong CIS" nghĩa là **không thấy qua route; có nằm trong bảng gốc không thì chưa rõ**.

### Khớp tin cậy thấp (9) và các ca chưa phân định

| # | Tour trong sheet | Tour trong CIS | Lý do tin cậy thấp |
|---|---|---|---|
| 1 | KR-02 "Leisurely Bike Route Revised by Daniel Gray December 9, 2025" (8 ngày) | "Leisurely Bike Route Revised" (8), đang hoạt động | CIS cắt mất đuôi tên. Đuôi này là ghi chú sửa bài, không phải tên tour |
| 2 | LA-18 "CHICKEN RUN PHOU LUANG TAI" (1) | "CHICKEN RUN" (1), đang hoạt động | Tên CIS là phần đầu của tên sheet |
| 3 | LA-26 "Jurassic Loop A Cave & Karst Odyssey" (7) | "Jurassic Loop" (7), đang hoạt động | Như trên |
| 4 | LA-14 "IMPRESSIONS OF LAOS (LAOS - OVERLAND TOUR)" (10) | "IMPRESSIONS OF LAOS" (10), **thùng rác** | Như trên. LA-01 "IMPRESSIONS OF LAOS" 9 ngày đã khớp riêng với một tour đang hoạt động |
| 5 | LA-57 "Huay Fai Community Enterprise Bamboo Water Bottle Programme" (2) | "Huay Fai Community Enterprise" (2), **thùng rác** | Như trên |
| 6–7 | LK-034 và LK-036, cả hai bắt đầu bằng "Eco & Off the Beaten Adventure Tours in Sri Lanka", cả hai 5 ngày | 2 tour CIS: "… in Sri Lanka" và "… - 04 nights", cùng từ `SRI-LANDKA_TEST.xlsx` | Hai cặp có tên gần như nhau, **có thể đã ghép chéo** |
| 8 | LK-035 "… - 10 nights / Authentic Sri Lanka in Guest Houses and Homestays" (11) | "Eco & Off the Beaten Adventure Tours in Sri Lanka - 10 nights" (11) | Tên CIS là phần đầu |
| 9 | LK-096 "Photography Tours in Sri Lanka – 06 nights / Yala, Udawalawe and Bundala …" (7) | "Photography Tours in Sri Lanka – 06 nights" (7) | Tên CIS là phần đầu |

Các ca chưa phân định:
- **Lào, cùng tên và cùng số ngày, CIS giữ ít bản hơn sheet.**
  - SOUTHERN LAOS 5 ngày: sheet có 3 bản (LA-02 join-in, LA-06 classic, LA-49 luxury), CIS có 2 (1 active, 1 master inactive).
  - CLASSIC LAOS 6 ngày: sheet có 2 bản (LA-08 classic, LA-51 luxury), CIS có 1.
  - LUXURIOUS LAOS 14 ngày: sheet có 2 bản (LA-16, LA-54), CIS có 1.
  - CIS đang giữ bản nào: **chưa rõ**. Trong bảng tổng, LA-49, LA-51, LA-54 được tính là "chưa có".
- **Taiwan TW-09 Dabajianshan Trek** khớp với "Dabajianshan Trek" trong CIS. CIS còn một bản nữa, "Dabajianshan Adventure Hike – 3-Day / 2-Night (Guided)". Đó là bản listing website của cùng tour, nên CIS đang có 2 bản.
- **Philippines CIRCUIT-01..04** chỉ khớp qua ô "CIRCUIT 0n: tên". Tên trong CIS có tiền tố mã, nên vẫn tính là khớp tin cậy cao.

---

## 2. Theo từng nước

### Bhutan
- **Sheet:** 33 tour (Wangchuk 21, Blue Poppy 12). Tour nào cũng có ở cả new template và sheet scrape của nhà cung cấp.
- **CIS:** 32 tour đang hoạt động, cả 32 published và master active, lấy từ 4 file .xlsx. 7 tour trong thùng rác.
- **Khớp:** 32 với tour đang hoạt động. 1 tour chỉ khớp bản trong thùng rác: **BT-WT-12 GLIMPSE OF BHUTAN** (bản gia đình). CIS đã trả về `hitl_rejected`, và đúng là ngày 2–4 của tour này trong sheet chép y chữ ngày 1.
- **Có trong sheet, chưa có trong CIS:** không có.
- **Có trong CIS, không có trong sheet:** 6 tour trong thùng rác, đều từ `bluepoppy_test_upload.xlsx`. Đó là Bumthang festival tour cheap, Druk Path Trek, Jomolhari Trek, Paro Festival, Punakha Festival và Yaksa Trek BEST DEAL, tên nào cũng có đuôi "[test file]".
- **Khác biệt ở các tour đã khớp:**
  - **Mùa đi (best time to go):** sheet có ở 33/33 tour, CIS có 0/33. Trường này mất ở cả 33 tour.
  - LAYA-GASA TREK: sheet đến Day 19, CIS đếm được 13 ngày. Sheet gộp ngày ("Days 5–6", "7–8", "13–14"), nên chênh lệch nhiều khả năng do cách đếm (chưa rõ).
  - Không tour nào lệch số ngày tour.

### China
- **Sheet:** 121 tour (China Adventure Travel 103, adventure.asia 18).
- **CIS:** 121 tour, tất cả published và active. 118 tour từ `CHINA.xlsx`, 3 tour từ `CHINA_missing.xlsx`.
- **Khớp:** 121/121, tin cậy cao. Không tour nào thiếu ở bên nào.
- **Khác biệt ở các tour đã khớp:**
  - **Cả 11 tour trong danh sách xoá vẫn published và active trong CIS.** Danh sách nằm ở tab xlsx "Trang tính1", tên "delete tours in adventure.asia". 11 tour đó là:
    - Geat Wall Hiking And Camping
    - Discover China Tour
    - Highlights Of China
    - Gourmet China
    - China Family Adventure
    - Highlights of Tibet Tour
    - Hong Kong To Beijing Bullet Train Journey
    - Exploring Beijing To Hong Kong Route
    - Tibet Encompassed
    - Tibet Adventure Tour
    - Essential China Tour
  - cat-355 China Golden Triangle: sheet có 10 khối ngày, CIS đếm 8. CIS đúng; ô Day 6 trong sheet chép lặp Day 7–8.
  - Sheet có mà CIS trống:
    - highlights: 2 tour, aa-208 Gourmet China và aa-209 China Family Adventure, cả hai thuộc danh sách xoá;
    - inclusions: 1 tour, cat-349 Cycle Beijing & Great Wall Trek. Tour này có 2 bản trong sheet;
    - exclusions: 1 tour, cat-354 7 Days Lhasa to Kathmandu. Ở TOURS và file xlsx, phần không bao gồm bị dồn vào ô inclusions.

### South Korea
- **Sheet:** 30 tour. **CIS:** 30 tour, published và active, từ `SOUTH_KOREA.xlsx` (27) và `SOUTH_KOREA_2_tour.xlsx` (3).
- **Khớp:** 30 tour, trong đó 1 tin cậy thấp (KR-02, CIS cắt tên). Không tour nào thiếu ở bên nào.
- **Khác biệt:** số ngày và số ngày lịch trình không lệch. Không trường nào có trong sheet mà CIS trống. CIS có cỡ nhóm ở 2 tour mà bản sheet đã gộp không có; sheet tự ghi lệch cỡ nhóm giữa Sanmani và Namhae.

### Laos
- **Sheet:** 61 tour. Theo dòng sản phẩm: join-in 2, classic 15, biking 30, luxury 7, student/village 4, tour mới 2026 có 3. Ngoài ra có 8 bản tiếng Đức, đây là bản dịch chứ không phải tour.
- **CIS:** 46 tour đang hoạt động và 5 trong thùng rác, tất cả từ `LAOS.xlsx`. Có 1 tour master inactive (SOUTHERN LAOS 5 ngày). `LAOS.xlsx` còn sinh ra 3 tour đang nằm dưới nước Thái (Northern Heights 10 ngày, Northern Heights 12 ngày, Country and Hidden Thailand Route) và 1 tour dưới nước Việt (Ride the Trail).
- **Khớp:** 50 tour với tour CIS đang hoạt động (4 nhẹ tin cậy thấp: LA-18, LA-26 và 2 tour thùng rác ở dưới). 5 tour chỉ khớp bản trong thùng rác, đều đang ở trạng thái `ingested`:
  - Spiritual Laos
  - 12 Day Jungle Jar Program
  - Huay Fai Community Workshop, Trekking and Kayaking.
  - IMPRESSIONS OF LAOS (LAOS - OVERLAND TOUR)
  - Huay Fai Community Enterprise Bamboo Water Bottle Programme

  Vì sao các tour này vào thùng rác: chưa rõ.
- **Có trong sheet, chưa có trong CIS (6):**
  - LA-59 Treasures of the North (13 ngày, đi qua Thái);
  - LA-60 Echoes of the Mekong (14 ngày);
  - LA-61 Karsts to Coast: The Laos & Vietnam Cycle Adventur (14 ngày, Lào–Việt).

    Ba tour trên chỉ có trong new template, nằm dưới dòng "2026".
  - LA-49 SOUTHERN LAOS (5), LA-51 CLASSIC LAOS (6), LA-54 LUXURIOUS LAOS (14): các bản luxury cùng tên và cùng số ngày với bản classic. Xem mục 1.
- **Có trong CIS, không có trong sheet:** không có.
- **Khác biệt ở các tour đã khớp:**
  - **Số ngày tour:** Ride the Trail sheet 12, CIS 14. Luang Prabang - Hoi An sheet 17, CIS 18. Lịch trình trong sheet xác nhận 12 và 17, nghĩa là CIS đang giữ số cũ.
  - Số ngày lịch trình: LA-42 Pakse to Siem Reap sheet 16, CIS 14.
  - Sheet có mà CIS trống:
    - **cỡ nhóm: 16 tour**;
    - giá: 4 tour (Luang Prabang - Vang Vieng, Luang Prabang - Vientiane, Vientiane Peaks and Paddyfield Loop, Wellbeing and Yoga);
    - mùa đi: 1 tour (NORTHERN LAOS IN STYLE 10 ngày);
    - tổng quan: 1 tour (CHICKEN RUN);
    - inclusions/exclusions: 1 tour (Jungle Jar, đang ở thùng rác).
  - Giá dạng chữ: 30 tour có giá khác nhau giữa new template và tab products. CIS đang giữ bản nào: chưa rõ, vì không so được nội dung chữ.

### Mongolia
- **Sheet:** 17 tour. **CIS:** 17 tour, published và active, từ `MONGOLIA.xlsx`. Khớp 17/17.
- **Khác biệt ở các tour đã khớp:**
  - **Trường bị lưu nhầm chỗ.** Cột HIGHLIGHTS của sheet thực ra là một đoạn tổng quan. CIS lưu đoạn đó vào highlights, nên 14 tour có highlights trong CIS nhưng tổng quan bằng 0. Sheet không có tour nào có highlights dạng gạch đầu dòng.
  - Giá: sheet không có giá tour thật. Ô PRICE duy nhất có chữ là giá dịch vụ thêm (biểu diễn dân gian 15 USD/khách). CIS lưu ô đó làm giá của 1 tour.
  - Số ngày không lệch.

### Pakistan
- **Sheet:** 19 tour. **CIS:** 18 tour, published và active, từ `PAKISTAN_tours.xlsx`. Khớp 18.
- **Có trong sheet, chưa có trong CIS:** PK-19 "PAKISTAN - CHINA TOUR" (5 ngày). Tour này chỉ có trong sheet cũ "pakistan (9)".
- **Khác biệt ở các tour đã khớp:**
  - **Mùa đi:** 15 tour có trong sheet, CIS có 0.
  - PK-10 K2 Base Camp Trek: sheet có inclusions, exclusions, giá và mùa đi; CIS trống cả 4 trường.
  - Số ngày không lệch.

### Philippines
- **Sheet:** 72 tour, 1 file, 1 tab.
- **CIS:** 46 tour đang hoạt động và 1 trong thùng rác, từ `PHILIPPINES_tours.xlsx`.
- **Khớp:** 46 tour đang hoạt động, trong đó 2 tour vẫn `ingested`, chưa published:
  - PLC-02 "Every Island, An Experience": trong sheet, ngày 4–6 mang nội dung Bicol, là chữ sai;
  - CIRCUIT-02.

  1 tour chỉ khớp bản trong thùng rác: TAP-10 BUTANDING (Whale Shark Interaction). Tour này trùng với BRC-02, nên việc nằm thùng rác là hợp lý.
- **Có trong sheet, chưa thấy trong CIS (25):** toàn bộ 25 day trip của T.R.I.P.S. Không tour nào có lịch trình theo ngày, nên route CIS không hiện chúng (chưa rõ có trong bảng gốc hay không).
  - GB-01 MANILA and SUBURBS
  - GB-02 MANILA HERITAGE
  - GB-03 MAKATI SKYLINE
  - GB-04 MANILA OCEAN PARK Plus INTRAMUROS
  - GB-05 HOP ON HOP OFF (số ngày trống)
  - GB-06 PASIG RIVER CRUISE (số ngày trống)
  - GB-08 SHOPPING GALORE
  - GB-09 BINONDO FOOD TRIP
  - GB-10 INTRAMUROS WALKING TOUR
  - GB-11 CORREGIDOR ISLAND
  - GB-12 CULTURENTERTAINMENT
  - GB-13 TAGAYTAY (số ngày trống)
  - GB-14 PAGSANJAN
  - GB-15 VILLA ESCUDERO
  - GB-16 HIDDEN VALLEY
  - GBC-01 CEBU HERITAGE TOUR
  - GBC-02 MACTAN ISLAND
  - GBC-03 TWIN CITY TOUR
  - GBC-04 COUNTRYSIDE (CARCAR)
  - GBC-05 ISLAND HOPPING TOUR
  - GBC-08 OLANGO ISLAND
  - GBC-09 BOHOL DAYTRIP
  - GBC-10 BEACH TOUR
  - GBC-11 GOLF TOUR
  - GBC-13 KAWASAN FALLS TOUR
- **Khác biệt ở các tour đã khớp:** CIRCUIT-04 có 24 ngày lịch trình trong sheet, CIS đếm 21. Không trường nào có trong sheet mà CIS trống.

### Sri Lanka
- **Sheet:** 222 tour (352 lần xuất hiện), gồm Best of Lanka 166 và Horizon Voyages 56.
  - Theo nước: Sri Lanka 204, Sri Lanka + Maldives 10, chỉ Maldives 8.
  - Chỉ có tab Best of Lanka nhiều ngày được chuyển sang new template (116 tour).
- **CIS:** 126 tour đang hoạt động, đến từ 16 file:
  - `SRI_LANKA_best_of_lanka.xlsx`: 106 tour;
  - `SRI-LANDKA_TEST.xlsx`: 6 tour. Đây là file thử, nhưng 6 tour này là tour thật và đã published;
  - 14 file lẻ, mỗi file 1 tour: HV-LK-001..006, SriLanka_*, tour_08 và tour_09.
- **Khớp:** 125 tour, trong đó 4 tin cậy thấp. 13 tour Horizon đã vào CIS qua các file lẻ.
  - 4 tour đã khớp nhưng chưa published: LK-001 Home Stay Tour with Locals (`ingested`), LK-004 Sri Lanka and Maldives Family Adventure Holiday (`ingested`), LK-007 Off the beaten Family Adventure Tour (`hitl_rejected`), LK-010 Luxury Family Holiday (`ingested`).
- **Có trong CIS, không có trong sheet:** "Sri Lanka Highlights Express" (5 ngày), từ `HV-LK-006_Sri_Lanka_Highlights_Express.xlsx`, published và active.
- **Có trong sheet, chưa có trong CIS (97):**
  - **Best of Lanka, new template (4):**
    - LK-019 Cycling Tour of Sri Lanka from Hatton to Galle (5), không có lịch trình;
    - LK-020 Cycling Tour of Sri Lanka from Negombo to Sigiriya (6), không có lịch trình;
    - LK-042 Honeymoon Tours in Sri Lanka – 6 nights, / Option VI (7). CIS có Option I–V, VII và VIII, chỉ thiếu VI;
    - LK-049 Honeymoon Tours in Sri Lanka – 9 nights, / Option V (10). CIS có Option I–IV.
  - **Best of Lanka, chỉ có ở sheet cũ, tour trong ngày (31):**
    - Departing from Colombo (7): LK-117 Galle Day Tour, LK-118 Kitulgala White Water Rafting Day Tour, LK-119 Sigiriya Day Tour, LK-120 Kandy Day Tour, LK-121 Sinharaja Rain Forest Day Tour, LK-122 Udawalawe Safari Day Tour, LK-123 Mirissa Whale Watching Day Tour.
    - In Colombo (6): LK-124 Colombo City Tour by Jeep, LK-125 Colombo City Tour by Tuk Tuk, LK-126 Colombo Street Food Tour, LK-127 Colombo Tuk Tuk Sunset City Tour, LK-128 Cooking experience in Colombo, LK-129 Colombo City Walk.
    - Departing from and returning to Kandy (6): LK-130 Sigiriya Day Tour, LK-131 Polonnaruwa Day Tour, LK-132 Minneriya Safari Day Tour, LK-133 Anuradhapura Day Tour, LK-134 Horton Plains and Tea Estate Nuwara Eliya Day Trip, LK-135 Adventure Day Trip in Kitulgala with White Water Rafting, Stream Slides and lunch.
    - In Kandy (4): LK-136 Soft Adventure Trekking Tour in Knuckles Village, LK-137 Knuckles Mountains High Peak Day Trekking Tour, LK-138 Knuckles and Riverston Day Trekking Trip, LK-139 Kandyan Cultural Walk in Kandy.
    - In Galle (5): LK-140 Cook and Dine in Galle (không có lịch trình), LK-141 Afternoon Safari in Udawalawe National Park, LK-142 Afternoon Safari in Yala National Park, LK-143 Sinharaja Trekking Day Tour, LK-144 Lunuganga Day Tour.
    - By helicopter (3): LK-145 Anuradhapura, LK-146 Kandy và LK-147 Sigiriya day tour by Private Helicopter.
  - **Best of Lanka, Sri Lanka + Maldives (7):**
    - LK-148 Sri Lanka & Maldives Tours – 12 Days (12)
    - LK-149 Two Weeks Holiday in Sri Lanka and Maldives (14)
    - LK-150 Sri Lanka & Maldives Tours on a Budget – 16 Days (16). Đây là cùng một tour với LK-106 đã có trong CIS (độ giống 0,84).
    - LK-151 Sri Lanka & Maldives Honeymoon Tour (13)
    - LK-152 Family Holiday in Sri Lanka & Maldives (18)
    - LK-153 Wild side of Sri Lanka and Maldives (21)
    - LK-154 The Ultimate Indian Ocean Adventure – Sri Lanka & Maldives (26)
  - **Best of Lanka, chỉ Maldives (8):**
    - LK-155 Swim with Whale Sharks in Maldives (4)
    - LK-156 Maldives Islanders Experience (4)
    - LK-157 Maldives Culture and Beach break (5)
    - LK-158 South Male Island Hopping in Maldives (8)
    - LK-159 Maldives Deep North Island Hopping (8)
    - LK-160 Robinson Crusoe (8)
    - LK-161 Underwater Marvels of Maldives (8)
    - LK-162 Local & Luxury Combination (6)
  - **Best of Lanka, Beach and Wildlife bị new template bỏ (4), mỗi tour 8 ngày:**
    - LK-163 (Standard) Option III - 7 nights
    - LK-164 (Standard) Option IV - 7 nights
    - LK-165 (Luxury) Option I - 7 nights
    - LK-166 (Luxury) Option II - 7 nights
  - **Horizon Voyages (43):**
    - Budget tours: LK-172 Serene Escapes (14), LK-173 Lanka Discoveries (14).
    - Short tour: LK-176 Sri Lanka Wonders (4).
    - Classic tour: LK-178 Last Minute Sri Lanka (8), LK-179 Enchanted Escapes (8), LK-181 Sri Lanka Enchantment (8), LK-183 Enchanted Emerald Odyssey (9).
    - Long Tours: LK-184 Lanka Bliss (11), LK-186 Exquisite Escapes (12), LK-187 Nature trails (12), LK-188 Trail of Majesty (13), LK-189 Sri Lanka's UNESCO Treasures (14), LK-190 Nature Lovers Escapade (14), LK-191 Water, Culture & Nature (14), LK-194 Lanka Odyssey (14), LK-195 Luxury Teardrops Properties (14), LK-196 Luxury Uga Properties (14), LK-197 Culture Treasures and Shopping Odyssey (14), LK-198 Sri Lanka Hiking & Trekking Odyssey (15), LK-199 Hidden gem Discovery (15), LK-200 Exploring An Eco Tourist's Journey (15), LK-201 Sri-Lanka Slow Paced (21), LK-202 Enchanting Sri Lanka (21), LK-203 North & East Ceylon (22).
    - Private tour: LK-204 Family Adventure (7), LK-205 Family Holiday (số ngày trống), LK-206 Family Fun (14).
    - Group Tours: LK-207 Journey Through History & Culture (14), LK-208 Wilderness Odyssey (16).
    - Slow-Paced Tours: LK-209 Serene Harmony (13), LK-210 Sapphire Seas Scuba (14).
    - Ramayana Trails: LK-211 Ramayana Reverie (7), LK-212 Ramayana Pilgrimage (12).
    - Local Life Tours: LK-213 Local Life & Nature (11), LK-214 Immersive Home Stay Journey (14), LK-215 Embracing Local Life & Culture (14), LK-216 Landmarks To Village Life (số ngày trống), LK-217 Authentic Sri Lanka Journey (20), LK-218 Sri Lanka Village Immersion (9).
    - Adventure & Sport: LK-219 East Coast Surfing Adventure (12), LK-220 South Coast Surfing (12), LK-221 Aquatic Odyssey (12), LK-222 Aqua Adventures Sri Lanka (13).
- **Khác biệt ở các tour đã khớp:**
  - Số ngày lịch trình lệch ở 17 tour, sheet luôn nhiều hơn. Ví dụ LK-001 sheet 5 / CIS 1, LK-007 21/13, LK-115 21/16. Sheet viết ngày gộp ("Days 1–2: …") còn CIS chỉ đếm dòng bắt đầu bằng "Day n". Vì vậy phần lớn chênh lệch nhiều khả năng do cách đếm; có mất nội dung thật hay không thì chưa rõ.
  - Sheet có mà CIS trống: inclusions 11 tour, exclusions 6 tour. Các tour này tập trung ở 13 tour vào CIS qua file lẻ:
    - LK-167..171 (HV-LK-001..005): thiếu cả hai trường;
    - LK-018, LK-105, LK-034, LK-035, LK-036, LK-096 (từ `SRI-LANDKA_TEST.xlsx`): thiếu inclusions;
    - LK-003: thiếu exclusions.

    Nghĩa là các file lẻ đã làm mất 2 trường này.

### Taiwan
- **Sheet:** 43 tour (Taiwanoutdoors 37, Taiwan Adventures 6). New template có 36 dòng.
- **CIS:** 36 tour, published và active, từ `TAIWAN.xlsx`. Con số này đúng bằng 36 dòng của new template.
- **Khớp:** 35 tour. Tour CIS còn lại là bản trùng "Dabajianshan Adventure Hike – 3-Day / 2-Night (Guided)" của TW-09.
- **Có trong sheet, chưa có trong CIS (8):**
  - TW-32 Wuling Sixiu Adventure Hike – 3-Days / 2-Nights (Guided) (3)
  - TW-33 Pingxi Historic Trail – Day Tour (Guided) (1)
  - TW-38 Dabajianshan (3)
  - TW-39 Jiaming Lake (3)
  - TW-40 Mt Qilai (3)
  - TW-41 Nanhudashan (4)
  - TW-42 The Holy Ridge (5)
  - TW-43 The Wuling Sixiu (số ngày trống)

  TW-32 và TW-33 chỉ có trong tab taiwanoutdoors. TW-38..43 nằm ở tab "2.", nhà cung cấp Taiwan Adventures. 4 tour trong số đó đi cùng tuyến với tour Taiwanoutdoors: Dabajianshan, Jiaming Lake, Nanhudashan, Wuling Sixiu.
- **Khác biệt ở các tour đã khớp:**
  - **Giá:** 9 tour trống giá trong CIS (TW-01, 02, 03, 04, 09, 10, 11, 12, 14). Giá của các tour này chỉ nằm ở bản listing website trùng với nó; CIS lấy bản brochure nên không có giá.
  - inclusions: 1 tour (TW-15 Cross-Mountain Spine Cycling Tour).
  - Cỡ nhóm: 1 tour (TW-19 Coast & Valley Cycling Tour).
  - Số ngày không lệch.

### Thailand
- **Sheet:** CON-44 không có sheet nào của Thái; thư mục Thái chỉ có 92 ảnh. Có 4 tour đi qua Thái, đều nằm trong `LAOS (new template)`:
  - Northern Heights 10 ngày
  - Northern Heights 12 ngày
  - Country and Hidden Thailand Route 12 ngày
  - Treasures of the North 13 ngày
- **CIS:** 43 tour đang hoạt động (37 master active, 6 master inactive) và 1 trong thùng rác.
- **Khớp:** 3 tour đầu khớp với tour CIS Thái lấy từ `LAOS.xlsx`. Treasures of the North chưa có trong CIS. Cả 4 đã được tính ở dòng Lào.
- **Có trong CIS, không có trong sheet:** 41 tour từ `THAILAND.xlsx`, 40 đang hoạt động và 1 trong thùng rác. **File này không nằm trong thư mục CON-44 nào, nên nguồn chưa rõ.**
  - 10 Nights Around North & Thai Gulf Island Hopping
  - 8 Nights Thailand Classic Journeys & Krabi Stay
  - 8 Nights Thailand Classic Journeys & Phuket Stay
  - 9 Nights Central & Northern Thailand Soft Adventure
  - Adventure itinerary to the Northern Thailand
  - Amphawa to Ban Krut *(master inactive)*
  - BANGKOK – PHUKET – KOH PHI PHI – KRABI – KHAO SOK – KOH SAMUI
  - Bangkok to the Golden Triangle: Thailand Adventure *(inactive)*
  - Cha Am Bike & *(tên bị cắt)*
  - Chiang Dao Trekking and Hidden Village Adventure
  - Chiang Mai – Mae Hong Sorn – Pai Discovery Tour *(inactive)*
  - Chiang Mai Private Bike Tour (Half Day)
  - Chiang Mai Soft Adventure Tour *(inactive)*
  - Cycle from Chiang Mai to Chiang Rai
  - Explore Northern Thailand
  - Great cycling day trip from Chiang Mai
  - Guided Classic Northern Thailand in Luxury Multi-Adventure Tour
  - High Mountain Trek - Mae Taeng Highlands
  - Highlights Of Thailand
  - Hmong Soft Adventure Tour *(inactive, hitl_rejected)*
  - Kayak and Hike Wild Thailand
  - Mae Taeng highlands Jungle Trek
  - Mountain-Biking Adventures
  - Northern Thailand & Laos Adventure *(inactive)*
  - Northern Thailand Hilltribes Trek
  - One Day Eco Soft Adventure
  - One Day the Hmong Hilltribers Expenditures
  - Overnight trek in Chiangdao Highlands
  - Premium: The Ultimate Adventure in Thailand
  - Thailand – Bangkok to Phuket by Bike (2026)
  - Thailand – Cambodia: Villages and Temples Cycle Tour (2026)
  - Thailand – Chiang Mai Kingdoms of the North E – Bike Tour (2026)
  - Thailand – Southern Coastal Cycle Tour (2026)
  - Thailand & Cambodia Multisport Adventure
  - Thailand Adventure
  - Thailand Discovery
  - Thailand hilltribe trek
  - Thailand Soft Adventure and Fun 13 Days
  - Thailand-Cambodia-Vietnam – Cycle Bangkok to Ho Chi Minh City (2026)
  - Trek and waterfalls in the Mae Taeng highlands
  - Southern Hua Hin *(thùng rác)*

  Vì sao 6 tour inactive: chưa rõ, route không trả lý do.
- **Khác biệt ở các tour đã khớp:** Northern Heights 10 ngày có cỡ nhóm "2-9" trong sheet nhưng trống trong CIS.

### Vietnam
- **Sheet:** CON-44 không có sheet nào của Việt Nam; thư mục Việt Nam chỉ có 43 ảnh. Có 7 tour Lào–Việt của Tiger Trail(s), đều nằm trong file Lào. Không tour nào chỉ đi Việt Nam.
- **CIS:** 1 tour dưới nước Việt (Ride the Trail, từ `LAOS.xlsx`).
- **Khớp:** 6/7 tour, tất cả đã tính ở Lào:
  - 1 tour khớp với tour CIS Việt (Ride the Trail);
  - 5 tour khớp với tour CIS Lào: Laos-Vietnam Explorer 10, 12 và 16 ngày, Luang Prabang - Namet NP - Halong Bay, Luang Prabang - Hoi An.
- **Có trong sheet, chưa có trong CIS:** VN-X07 = LA-61, Karsts to Coast (14 ngày).
- **Khác biệt ở các tour đã khớp:**
  - Ride the Trail lệch 12/14 ngày, Luang Prabang - Hoi An lệch 17/18 ngày (như ở Lào).
  - Cỡ nhóm trống trong CIS ở 2 tour Laos-Vietnam Explorer.
  - CIS gắn các tour này nước Lào; riêng Ride the Trail được gắn Việt Nam. Thực tế các tour có 7–9 ngày ở Việt Nam, và CIS không gắn được nhiều nước cho một tour.

---

## 3. Nhóm content thực sự đã viết những gì (tỷ lệ % trường có dữ liệu trong sheet)

Mỗi ô là % số tour trong sheet của nước đó có trường đó. "–" nghĩa là sheet không có cột này, hoặc file JSON không đo.

| Nước (số tour) | Lịch trình | Ngày nào cũng có chữ | Điểm nổi bật | Tổng quan | Bao gồm | Không bao gồm | Giá (chữ) | Chỗ ở | Bữa ăn | Hoạt động / độ khó | Cỡ nhóm | Mùa đi | Link | Mã tour |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bhutan (33) | 100 | 100 | 3 | 64 | 64 | 64 | 61 | 100 | 82 | 91 / 0 | 0 | 100 | 97 | 0 |
| China (121) | 100 | 100 | 16,5 | 86,0 | 94,2 | 84,3 | 98,3 | 65,3 | 83,5 | 30,6 | 0 | 0 | 98,3 | 0 sku (98,3 có mã trong link) |
| South Korea (30) | 100 | 90 | 93,3 | 96,7 | 96,7 | 70 | 90 | 100 | 100 | 80 / 0 | 56,7 | 10 | 96,7 | 0 (sku là mã vùng) |
| Laos (61) | 100 | 96,7 | 42,6 | 49,2 | 100 | 96,7 | 90,2 | 88,5 | 90,2 | 98,4 / 44,3 | 86,9 | 1,6 | 14,8 | 0 |
| Mongolia (17) | 100 | 82 | 0 (cột HIGHLIGHTS là đoạn tổng quan) | 82 | 100 | 100 | 0 giá tour thật | 71 | 47 | 29 / 0 | – | 100 | 0 | 6 |
| Pakistan (19) | 94,7 | 94,7 | 42,1 | 100 | 84,2 | 84,2 | 57,9 | 94,7 | 84,2 | 0 | 84,2 | 78,9 | 63,2 | 0 |
| Philippines (72) | 65,3 | 65,3 | 29,2 | 11,1 | 66,7 | 33,3 | 5,6 | 63,9 | 72,2 | 2,8 | 6,9 | 0 | 86,1 | 93,1 (mã GB-01…) |
| Sri Lanka (222) | 98,6 | 98,6 (38 tour viết liền, không có tiêu đề ngày) | 72,5 | 63,1 | 99,5 | 39,6 | 74,3 | 62,6 | 77,5 | 5,0 | – | – | 99,5 | 0 |
| Taiwan (43) | 86,0 | 86,0 | 86,0 | 100 | 100 | 34,9 | 46,5 trên chính tour (67,4 nếu tính cả bản trùng) | 96,8 (tour nhiều ngày) | 100 | 23,3 | 55,8 | 0 | 90,7 | 0 |
| Thailand (4 xuyên biên giới) | 100 | 100 | 100 | 50 | 100 | 100 | 75 | 25 | 100 | 50 | 50 | 0 | 0 | 0 |
| Vietnam (7 Lào–Việt) | 71 | – | 100 | 43 | 100 | 100 | 71 | 100 | 100 | 71 / 71 | 71 | 0 | 0 | 0 |

Điểm chính:
- **Lịch trình theo ngày là thứ nhóm content viết đầy đủ nhất**, gần 100% ở mọi nước. Ngoại lệ là Philippines (25 day trip không có lịch trình) và Taiwan (6 tour không có lịch trình theo ngày).
- **Bao gồm** gần như luôn có (≥ 94% ở 6/9 nước). **Không bao gồm** yếu hơn: Sri Lanka 39,6%, Philippines 33,3%, Taiwan 34,9%.
- **Giá chỉ là chữ**, có nhiều dạng:
  - "From $X", "Starting from $X";
  - bảng theo cỡ nhóm (China 97 tour);
  - cột "chỉ Lào" và cột "Lào + Việt";
  - giá đã hết hạn (bảng luxury của Lào là giá 2024–25).

  Không có giá: Blue Poppy 12/12, Horizon Voyages 56/56, Mongolia 17/17, T.R.I.P.S 68/72.
- **Chỗ ở, bữa ăn, độ khó** hầu như không có cột riêng. Chúng nằm trong chữ của lịch trình: "Overnight in …", mã (B/L/D), km và độ cao.
- **Không nước nào có mã tour dùng được.** Cột sku trống, hoặc chỉ là mã vùng như ở Korea. Khoá ổn định duy nhất là mã trong link nhà cung cấp (China 98,3%) và mã của nhà cung cấp Philippines (93,1%).

---

## 4. Vấn đề trong sheet

| Nước | Tour trùng / chồng nhau | Danh sách xoá | Bản tiếng Đức | Chỉ có trong PDF / tài liệu khác | Lỗi nội dung đáng chú ý |
|---|---|---|---|---|---|
| Bhutan | Mỗi tour có 2 bản (template + scrape). WESTERN HIGHLIGHTS (PHOBJIKHA) có lịch trình trùng hẳn với BEST OF BHUTAN (độ giống 1,0). Có 4 cặp cùng tuyến giữa 2 nhà cung cấp | Không có | Không có | Không có | GLIMPSE OF BHUTAN (gia đình): ngày 2–4 chép ngày 1. JOMOLHARI ghi 14 ngày nhưng lịch trình đến Day 15. URA FESTIVAL bị chép lặp ở sheet scrape. Blue Poppy không có giá, tổng quan, inclusions, exclusions |
| China | 3 tab/file chép nhau (TOURS, Tour Data, xlsx). Có 14 cặp trùng (adventure.asia ↔ China Adventure Travel), 5 tên tour lặp, cat-349 có 2 bản | **11 tour adventure.asia** (tab xlsx "Trang tính1"), vẫn còn trong CIS | Không có | Không có | Golden Triangle chép lặp ngày. 7 Days Lhasa–Kathmandu có exclusions nằm trong ô inclusions. 3 tour viết lại không có link và không có inclusions. 24 tour đi ra ngoài Trung Quốc đại lục |
| South Korea | Mỗi tour có 2 bản. Uncover Korea và Korea to Japan trùng ngày 1–9. Có 3 cặp cùng tuyến khác nhà cung cấp | Không có | Không có | Không có | Một tên tour là ghi chú sửa bài. Sunset Road: 14 ngày chỉ có tiêu đề. 12 Day Life & Culture bắt đầu bằng chuyến bay từ Mỹ. Korea to Japan có ngày 10–15 ở Nhật |
| Laos | 10 nhóm cùng tên (SOUTHERN LAOS ×4, CLASSIC LAOS ×5…). Bản classic và luxury giống nhau 0,94–0,99. File "join-in tours" chép y tab join-in | Không có. Màu dòng của template không có chú thích | **8** (tab GERMAN) | **79 tour ngắn có mã chỉ có trong PDF** "Short Excursions Agent Rates". Có khoảng 95 file docx/pdf và 8 add-on chưa đọc | 30 giá lệch giữa template và products. Tên nhà cung cấp viết 4 kiểu. 5 tour có hoạt động voi cần duyệt theo chính sách. Pakse to Siem Reap nhắc nhầm Việt Nam |
| Mongolia | 2 file có cùng 17 tour. Nhiều tour chung đoạn ngày (Khuvsgul, Gobi, Kharkhorin) | Không có | Không có. 2 tour Siberian Railway đọc như dịch máy | Không có | New template làm mất Day 6 và highlights của Khovsgol and Gobi. Tiêu đề cột T là một prompt LLM |
| Pakistan | 18 tour có ở cả 2 file. 5 tour dùng chung một khối 17 dòng inclusions | Không có | Không có | Không có | PK-01 bắt đầu từ Trung Quốc. PK-19 chỉ có trong sheet cũ |
| Philippines | BRC-02 và TAP-10 là cùng một tour. 7 cặp chép chung ngày | Không có | Không có | Nguồn 4 circuit là PDF trong PH_STARTER, chưa đọc | PLC-02: ngày 4–6 mang chữ Bicol. 15 day trip GB dùng chung một link. NLC-02 ghi 3 ngày nhưng nội dung 7 ngày. 5 tour birding không có mã |
| Sri Lanka | 352 lần xuất hiện → 222 tour. 13 tour Horizon lặp 2–3 lần (70 dòng → 56). LK-106 và LK-150 cùng một tour. 2 Sigiriya Day Tour khác nhau | Không có | Không có | Không có | LK-072 và LK-092 mang lịch trình của bản khác. LK-149 đánh số ngày sai. LK-063 có "Day 14" hai lần. Link Honeymoon III trỏ tới trang IV. 18 tour là Maldives hoặc Maldives + Sri Lanka |
| Taiwan | 9 cặp brochure ↔ listing website cùng nhà cung cấp. 4 cặp cùng tuyến khác nhà cung cấp. New template vẫn giữ bản trùng Dabajianshan | Tab "Duplicates & Similar" ghi mỗi cặp trùng "One should be removed", không nói bỏ bản nào | Không có | 17 tour có link trỏ tới cùng một PDF brochure trên Drive | Subtitle chép nhầm từ tour khác. 14 tour không có giá ở đâu cả. 6 tour không có lịch trình theo ngày |
| Thailand / Vietnam | – | – | – | – | Không có sheet riêng. Nội dung nằm trong file Lào và được gắn nước LAOS |

---

## 5. Ý nghĩa cho AA-1415 (đọc mọi tab sheet, đối chiếu, nhập tour còn thiếu)

### 5.1 Số tour cần nhập hoặc xử lý theo nước

| Nước | Tour mới chắc chắn | Cần người chốt trước khi nhập | Sửa trên tour CIS đã có |
|---|---|---|---|
| Bhutan | 0 | GLIMPSE OF BHUTAN (gia đình): sửa ngày 2–4 trong sheet rồi nhập lại | Mùa đi cho 33 tour |
| China | 0 | **Gỡ 11 tour trong danh sách xoá** (đang published) | highlights 2, inclusions 1, exclusions 1 |
| South Korea | 0 | – | Tên KR-02 |
| Laos | 3 (LA-59, 60, 61) | 3 bản luxury cùng tên (LA-49, 51, 54). 5 tour trong thùng rác | Số ngày 2 tour, cỡ nhóm 16, giá 4 |
| Mongolia | 0 | – | Chuyển "highlights" sang tổng quan cho 14 tour; bỏ giá dịch vụ thêm |
| Pakistan | 1 (PK-19) | – | Mùa đi 15; PK-10 thiếu 4 trường |
| Philippines | 0 | **25 day trip không có lịch trình**: nhập dạng tour ngắn hay bỏ | PLC-02 (chữ sai ngày 4–6), CIRCUIT-02 đang `ingested` |
| Sri Lanka | 74 | 8 tour chỉ Maldives (nước khác); LK-150 (trùng LK-106); LK-019, LK-020, LK-140 không có lịch trình. Tổng 12 | inclusions 11, exclusions 6 (các file lẻ) |
| Taiwan | 8 (4 trùng tuyến với tour đã có, cần gắn nhà cung cấp riêng) | Gỡ bản trùng Dabajianshan Adventure Hike | Giá 9 (lấy từ listing website) |
| Thailand | (1, tính ở Lào) | Nguồn của 40 tour từ `THAILAND.xlsx` chưa rõ; 6 tour inactive chưa rõ lý do | Cỡ nhóm 1 |
| Vietnam | (1, tính ở Lào) | – | Gắn nhiều nước cho 7 tour Lào–Việt |
| **Tổng** | **86** | **51 tour sheet** (25 + 3 + 12 + 3 Lào cùng tên + 5 Lào thùng rác + 1 Bhutan + 1 bản trùng Taiwan + 1 PK… xem các dòng trên); 11 tour China cần gỡ | |

Cách tính dòng tổng: 137 tour chưa có trong CIS = 86 chắc chắn (Lào 3, Pakistan 1, Sri Lanka 74, Taiwan 8) + 51 cần chốt (Philippines 25, Sri Lanka 12, Lào 3 bản cùng tên). Ngoài 137 tour đó, còn phải chốt 5 tour Lào và 1 tour Bhutan đang nằm thùng rác, cùng bản trùng ở Taiwan.

### 5.2 Đọc tab nào

| Nước | Đọc (nguồn chính) | Đọc để đối chiếu hoặc bổ sung | Không nhập như tour |
|---|---|---|---|
| Bhutan | BHUTAN (new template) / Tour Data | 2 sheet scrape (dòng lộ trình của Blue Poppy) | providers of bhutan / info → nhà cung cấp |
| China | CHINA (NEW Template) / Tour Data, gộp bản viết lại ở dòng 868 vào cat-349 | xlsx "Trang tính1" = danh sách xoá; tab Overlapping = chỉ báo cáo | "Copy of Tour Data", TOURS, tab xlsx "tours" (đều là bản chép); "tổng hợp" |
| South Korea | KOREA (new template) / Tour Data | SOUTH KOREA / tours | providers → nhà cung cấp |
| Laos | LAOS (new template) / Tour Data, bỏ dòng "2026" | tiger trail's products: 5 tab tiếng Anh (link, cỡ nhóm cũ, inclusions/exclusions của Jungle Jar) | GERMAN (bản dịch, gắn vào tour gốc); join-in tours (bản chép); 4 file xlsx khách sạn, đưa đón, đường bay, halal; **79 tour ngắn trong PDF cần một nguồn riêng** |
| Mongolia | MONGOLIA (new template) / Tour Data | MONGOLIA (17) / TOURS (17) để lấy Day 6 và highlights của Khovsgol and Gobi | INFO → nhà cung cấp |
| Pakistan | PAKISTAN (new template) / Tour Data | pakistan (9) / Trang tính1 (PK-19 chỉ có ở đây) | – |
| Philippines | PHILIPPINES (NEW TEMPLATE) / Tour Data, đọc cả cột A (loại tour) và cột U (khách sạn); bỏ các dòng 70, 75–77 | – | PROVIDERS |
| Sri Lanka | SRI-LANDKA (new template) / Tour Data + 3 tab tour của "best of lanka" + tab "horizon voyages" (gộp 70 dòng → 56 tour) | – | PROVIDERS (2 file) |
| Taiwan | TAIWAN (new template) / Tour Data + tab taiwanoutdoors (TW-32, TW-33, giá của listing website) + tab "2." (Taiwan Adventures) | Duplicates & Similar = báo cáo | PROVIDERS |
| Thailand / Vietnam | Không có sheet; tour nằm trong file Lào | – | – |

### 5.3 Các trường bản nhập phải mang theo (theo những chỗ CIS đang mất)

1. **Khoá tour:** tên + nhà cung cấp + số ngày + dòng sản phẩm hoặc loại tour. Lào có 10 nhóm trùng tên, Sri Lanka có tên trùng giữa các nhóm. Thêm mã trong link (China) hoặc mã nhà cung cấp (Philippines) nếu có. Không dựa vào sku.
2. **Tên đầy đủ**, không cắt. CIS đang cắt tên ở 5 tour, ví dụ KR-02, CHICKEN RUN, Jurassic Loop.
3. **Lịch trình theo ngày, hiểu được ngày gộp** ("Days 5–6", "Days 1–2"). Phải nhận cả tour không có tiêu đề ngày (38 tour Sri Lanka) và tour không có lịch trình (25 tour Philippines, 3 tour Sri Lanka); importer hiện tại bỏ các dòng này.
4. **Highlights và tổng quan map theo nội dung, không theo tên cột:**
   - cột HIGHLIGHTS của Mongolia là đoạn tổng quan;
   - highlights của Sri Lanka thường chứa tổng quan;
   - tổng quan của Lào và Việt nằm ở cột summary.
5. **Inclusions và exclusions:** 11 + 6 tour vào CIS qua file lẻ đã mất hai trường này.
6. **Giá dạng chữ kèm hiệu lực và bậc nhóm.** Đánh dấu giá đã hết hạn và giá không phải giá tour (Mongolia). CIS chưa có giá dạng số.
7. **Cỡ nhóm** (Lào mất 16 tour) và **mùa đi / best time to go** (Bhutan mất 33, Pakistan mất 15). Mongolia ghi cột "period" thì CIS lưu được, nên nhiều khả năng cột `best_time_to_go` chưa được map (chưa kiểm code).
8. **Nhiều nước cho một tour:** Lào→Thái 4, Lào→Việt 7, China ra ngoài đại lục 24, Sri Lanka + Maldives 10, chỉ Maldives 8, Korea→Japan 1.
9. **Nguồn của từng tour** (file/tab/dòng), **cờ xoá** (China 11) và **ngôn ngữ** (8 bản tiếng Đức của Lào gắn vào tour gốc).
10. Chỗ ở, bữa ăn, độ khó: hầu hết chỉ có trong chữ lịch trình. Route CIS đọc ở đây không cho biết CIS có các trường này hay không (chưa rõ).

### 5.4 Khi thêm nước mới (phần sheet)

- Xếp loại tab theo dòng tiêu đề: danh sách tour 1 dòng/tour, bố cục khối, nhà cung cấp, tab phụ (trùng, xoá), giá tham khảo. Không dựa vào tên tab, vì 11 nước dùng 6 kiểu đặt tên khác nhau.
- Gộp cùng một tour xuất hiện ở nhiều tab hoặc file, ghi lại nguồn. Khi lệch nhau thì new template thắng, nhưng lấy bù những trường template bỏ trống. Lào, Mongolia và Taiwan đều có trường chỉ nằm ở bản cũ.
- Lấy nước theo lịch trình, không theo thư mục. Nước Thái và Việt trong CON-44 chỉ có ảnh; tour của hai nước nằm trong file Lào.
- Mỗi lần chạy, xuất lại đúng bảng ở mục 1 cho nước mới: có/thiếu/lệch, thùng rác, tin cậy thấp. Phần thiếu xuất ra file nhập theo template, rồi đi qua trang Upload sẵn có.
- File thử (`*_TEST*`, `*test_upload*`) phải được đánh dấu. Hiện 6 tour thật của Sri Lanka đã published từ `SRI-LANDKA_TEST.xlsx`.

---

## 6. Giới hạn của phép so

- **Nhà cung cấp:** route CIS không trả, nên chưa so được (chưa rõ).
- **Tour không có lịch trình:** CIS chỉ liệt kê tour có lịch trình. Tour sheet không có lịch trình có nằm trong bảng gốc CIS hay không thì chưa rõ.
- **Số ngày lịch trình:** CIS đếm dòng bắt đầu bằng "Day n". Lệch số ngày ở tour có ngày gộp (17 tour Sri Lanka, LAYA-GASA) có thể chỉ do cách đếm.
- **Các trường đã so:** highlights gốc, tổng quan (summary/description), inclusions, exclusions, giá dạng chữ, cỡ nhóm, mùa đi. Chỉ so có hay không có dữ liệu, không so nội dung chữ. Chỗ ở, bữa ăn, hoạt động, link và mã tour: CIS không trả qua các route này (chưa rõ).
- **Lý do** tour vào thùng rác và lý do master inactive: chưa rõ.