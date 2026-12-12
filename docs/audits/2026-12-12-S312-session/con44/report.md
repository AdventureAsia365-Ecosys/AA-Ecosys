# CON-44: toàn bộ dữ liệu Drive của content, hệ thống đang đọc được gì, và đề xuất đổ đủ dữ liệu, không code cứng

> **Đính chính sau bước kiểm (critic, đếm lại toàn bộ 12 thư mục bằng Drive API, md5):** tổng **5.942 ảnh** (7,43 GB), Lào **2.070 ảnh** (bảng dưới ghi 1.122 vì thiếu 37 thư mục), **2.588 ảnh khác nhau** trên toàn CON-44, 71 ảnh nằm ở thư mục của hơn một nước, **27 file bảng tính** (22 Google Sheet + 5 xlsx, không phải 29). PDF giá tour ngắn Lào: 79 tour có mã. Ảnh chưa vào hệ thống: 5.942 − 3.232 = **2.710**. Số chi tiết: `critic-verified-counts.json`.


Nguồn số liệu:
- 12 bản kiểm kê thư mục trong `.tmp-session/S312/con44/folder-01..12-*.json`, chỉ đọc, làm ngày 12/12.
- Bài khảo sát code CIS ở `origin/main` 493ae35d4.
- Số đo DB ngày 08/12 (`.tmp-session/ecsx/20261208T132129-…-aa1367_photo_sku_counts.out`).

Đối chiếu: DB đang có 3.232 ảnh. Con số này khớp đúng tổng ảnh của 7 thư mục đã đăng ký mà bản kiểm kê đếm được (753 + 1.156 + 360 + 230 + 113 + 54 + 566). Vậy số kiểm kê và số trong hệ thống nhất quán với nhau.

**Tóm tắt:**
- 12 thư mục chứa 4.994 ảnh đã đếm, khoảng 6,6 GB, chia vào 304 thư mục tour. Thêm 764 ảnh nằm trong kho ảnh theo địa điểm, không thuộc tour nào. Có 29 file bảng tính.
- Hệ thống mới vào được 3.232 ảnh từ 7 thư mục. Còn ít nhất 1.762 ảnh chưa vào, trong đó Lào còn 37 thư mục chưa đếm.
- Ở 7 thư mục đã vào, 43/211 thư mục tour chưa ghép được tour, 603 ảnh chưa có tour.
- Hệ thống không đọc trực tiếp Google Sheet nào. Với file .xlsx, hệ thống chỉ đọc tab đầu.
- Đề xuất: (1) danh sách nguồn Drive quản lý trong admin, thêm nước mới bằng cách dán link; (2) đọc hết cây thư mục; (3) ghép theo điểm tin cậy kèm hàng chờ duyệt; (4) đối chiếu sheet với CIS; (5) báo cáo độ phủ theo nước.

---

## 1. Thống kê đầy đủ CON-44

### 1.1 Theo thư mục

Ghi chú cho bảng:
- "Ảnh khác nhau" là ước tính theo kích thước byte trong từng thư mục.
- "Ảnh phẳng" là ảnh không nằm trong thư mục tour.
- Độ sâu tính từ thư mục gốc; ảnh nằm ở tầng sâu nhất.
- Cột "CIS" cho biết thư mục đã nằm trong `CON_FOLDERS` hay chưa.

| # | Nước | Cấu trúc | Độ sâu | Thư mục con | Thư mục tour | Ảnh | Ảnh khác nhau | Ảnh phẳng | Dung lượng | Loại file | Sheet (file) | CIS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 | Bhutan | Nước → 2 nhà cung cấp (Wangchuk 21, Blue Poppy 12) → tour → ảnh | 3 | 35 | 33 | 753 | 163 | 0 | 854,6 MB | jpg 657, jfif 24, jpeg 8, png 64 | 4 | Có |
| 02 | China | Nước → tour → ảnh (1 nhà cung cấp, không có tầng nhà cung cấp) | 2 | 76 | 76 | 1.156 | 419 | 0 | 1.254,5 MB | jpeg 1.131 (15 .jfif), png 19, webp 5, avif 1 | 3 (2 GSheet + 1 xlsx) | Có |
| 03 | South Korea | Nước → tour → ảnh | 2 | 18 | 18 | 360 | 193 | 0 | 354,8 MB | jpeg 335, png 11, avif 7, webp 7 | 2 | Có |
| 04 | Laos (Tiger Trail) | Hỗn hợp: PHOTOS OF LAOS (vùng → địa điểm), PHOTOS BY TOURS (nhóm → tour), PRODUCTS (loại → nhóm → tour mã TPX-3…), HOTELS/TRANSPORT | 4 | 118 | 75 (52 + 23 tour ngắn có mã) | **1.122 trong 81 thư mục; 37 thư mục chưa đếm** | 748 | 452 (408 kho địa điểm, 27 xe/thuyền, 17 ảnh xe đạp) | 2.764,2 MB (phần đã đếm) | Gần như toàn JPEG, có .jfif và vài PNG | 7 (3 GSheet + 4 xlsx), cùng 104 docx/pdf | **Không** |
| 05 | Mongolia (Jinchin) | Nước → tour → ảnh | 2 | 16 | 16 | 230 | 126 | 0 | 183,0 MB | jpeg 230 (11 file không có đuôi) | 2 | Có |
| 06 | Pakistan | Nước → "N days - tên tour" → ảnh (2 nhà cung cấp, chỉ phân biệt trong sheet) | 2 | 18 | 18 | 328 | 136 | 0 | 540,0 MB | jpg 302, jpeg 4, jfif 7, png 7, webp 8 | 2 | **Không** |
| 07 | Philippines | Nước → "GB-xx TÊN - N hours" → ảnh | 2 | 18 | 18 | 113 | 102 | 0 | 104,2 MB | jpeg 96, png 13, avif 2, webp 2 | 2 | Có |
| 08 | Sri Lanka (SRI-LANKA) | Nước → tour → ảnh | 2 | 4 | 4 | 54 | 38 | 0 | 19,8 MB | jpg 49, jfif 5 | 3 | Có |
| 09 | Sri Lanka (kho 25/11) | Kho phẳng theo địa điểm (104 nhóm địa điểm, 6 ảnh khách sạn) | 1 | 0 | 0 | 177 | 173 | 177 | 83,8 MB | jpg 176, jpeg 1 (+ desktop.ini) | 0 | **Không** |
| 10 | Taiwan | Nước → tour → ảnh (10 cặp thư mục cùng một tour) | 2 | 46 | 46 | 566 | 272 | 0 | 393,6 MB | jpeg 498 (18 .jfif), webp 57, avif 5, png 6 | 2 (gồm 1 file 4 tab) | Có |
| 11 | Thailand | Kho phẳng theo địa điểm (59 nhóm) | 1 | 0 | 0 | 92 | 90 | 92 | 40,0 MB | jpg 89, jfif 1, png 1, webp 1 | 0 | **Không** |
| 12 | Vietnam | Kho phẳng theo địa điểm (20 nhóm) | 1 | 0 | 0 | 43 | 43 | 43 | 20,3 MB | jpg 43 (+ desktop.ini) | 0 | **Không** |
| | **Tổng** | | tối đa 4 | **349** | **304** | **4.994 + 37 thư mục Lào** | **≈ 2.503** | **764** | **≈ 6,6 GB** | avif 15, webp ≥ 80, png ≥ 121, jfif ≥ 70, heic 0 | **29** | 7/12 |

Chất lượng dữ liệu, gặp ở mọi nước:
- Chỉ khoảng 50 % file là ảnh khác nhau. Cùng một ảnh địa điểm được chép vào nhiều thư mục tour, có ảnh có tới 24 bản.
- Có ảnh giống hệt nhau nhưng mang tên địa điểm khác nhau, ví dụ Khustai = Terelj, Fairy Meadows = Nanga Parbat.
- Có ảnh của nước khác:
  - Guwahati (Ấn Độ) trong Bhutan;
  - Olkhon (Nga) trong Mongolia;
  - Maldives trong Sri Lanka;
  - Campuchia ×8 và Việt Nam ×3 trong Thailand;
  - Ladakh trong Pakistan;
  - Wushan (Trung Quốc) trong Taiwan.
- Có ảnh không phải ảnh địa điểm: vé, sân bay.
- Đuôi file không khớp định dạng thật: China 6 file, Taiwan 3 file, Mongolia 11 file không có đuôi.
- Ảnh lớn nhất 32,6 MB (Lào). Không file nào vượt giới hạn 40 MB.
- Không thư mục nào có shortcut hay video.

### 1.2 Toàn bộ bảng tính (29 file)

Ghi chú cho bảng:
- "Bố cục khối": mỗi tour có 1 dòng tiêu đề, sau đó mỗi ngày lịch trình 1 dòng.
- "Mỗi tour 1 dòng": mẫu 19 cột (new template), lịch trình nằm gọn trong 1 ô.
- Không sheet nào có cột ảnh, tên file ảnh hay link thư mục ảnh. Cột link chỉ trỏ tới trang web của nhà cung cấp.

| Nước | File (tab) | Nội dung | Số dòng | Có danh sách tour | Tham chiếu ảnh |
|---|---|---|---|---|---|
| Bhutan | BHUTAN (new template) | Mỗi tour 1 dòng: 12 Blue Poppy + 21 Wangchuk | 33 | Có, 33 tour | Không |
| Bhutan | Wangchuk Tours & Trek | Bố cục khối, cột A ghi loại tour, có giá "from $X" | 183 | Có, 21 tour (trùng với template) | Không |
| Bhutan | bluepoppybhutan.com | Bố cục khối, cột A ghi vùng, phụ đề là chuỗi địa điểm, không có giá | 126 | Có, 12 tour (trùng với template) | Không |
| Bhutan | providers of bhutan | Liên hệ 2 nhà cung cấp | 2 | Không | Không |
| China | CHINA (TOURS / tổng hợp / Overlapping) | 101 tour China Adventure + 18 tour adventure.asia; giá theo bậc nhóm; thống kê số ngày; 14 cặp tour trùng | 866 | Có, 119 tour | Không |
| China | CHINA (NEW Template) (Tour Data / Copy) | 119 tour trên + 3 tour mới không có link; tab Copy chứa 38 tour 1 ngày | 989 + 38 | Có, 122 tour | Không |
| China | CHINA_overlapping_tours.xlsx (4 tab) | Bản xuất của CHINA, thêm tab "Trang tính1": 11 tour adventure.asia cần xoá | 866 | Có, 119 tour | Không |
| South Korea | SOUTH KOREA (tours / providers) | Bố cục khối, 11 nhà cung cấp, giá dạng chữ (USD, KRW, EUR) | 279 + 11 | Có, 30 tour | Không |
| South Korea | KOREA (new template) | 30 tour, mỗi tour 1 dòng | 30 | Có, 30 tour | Không |
| Laos | LAOS (new template) | Mỗi tour 1 dòng; giá là bảng dạng chữ | 62 (có 1 dòng ngăn "2026", 1 tour lặp) | Có | Không |
| Laos | tiger trail 's products (6 tab) | join-in 2, classic 15, biking 30, luxury 7, student/village 4, GERMAN 8; bố cục khối | 16 / 118 / 294 / 56 / 20 / 58 | Có, 66 tour (8 tour là bản tiếng Đức) | Không |
| Laos | join-in tours | Trùng với tab join-in | 16 | Có, 2 tour | Không |
| Laos | Transfer Rates…xlsx | Giá đưa đón net cho đại lý | 22 | Không | Không |
| Laos | Information - flight connections…xlsx | Đường bay | 44 | Không | Không |
| Laos | Facilities for Muslim travelers.xlsx (2 tab) | 5 nhà thờ Hồi giáo, 20 nhà hàng halal, có link bản đồ | 5 + 20 | Không | Không |
| Laos | Hotel Rates by Region.xlsx (6 tab) | Khoảng 95 khách sạn, giá net 2025–2027, 104 link web | ~95 | Không | Không |
| Mongolia | MONGOLIA (17) (TOURS / INFO) | Bố cục khối; cột HIGHLIGHTS thực ra chứa phần tóm tắt; không có giá | 94 + 1 | Có, 17 tour | Không |
| Mongolia | MONGOLIA (new template) | 17 tour; tiêu đề cột T là một câu lệnh LLM bị dán nhầm | 17 | Có, 17 tour | Không (cột links trống) |
| Pakistan | PAKISTAN (new template) | 18 tour; có giá ở 10/18 | 18 | Có, 18 tour | Không |
| Pakistan | pakistan (9) | Bố cục khối; thêm tour thứ 19 "PAKISTAN - CHINA TOUR" | 224 | Có, 19 tour | Không |
| Philippines | PHILIPPINES (NEW TEMPLATE | Nhà cung cấp T.R.I.P.S.: 15 tour GB, 10 GBC, 20 round trip, 18 TAP, 5 birding. Thêm 4 circuit của "STARTER PACK", trỏ tới một thư mục Drive khác | 72 (+3 dòng trống) | Có, 72 tour | Không (circuit trỏ tới thư mục Drive ngoài cây này) |
| Philippines | Philippines's PROVIDERS | 1 nhà cung cấp | 1 | Không | Không |
| Sri Lanka | SRI-LANDKA (new template) | 116 tour đa ngày của Best of Lanka | 116 | Có, 116 tour | Không |
| Sri Lanka | Sri Lanka - best of lanka (4 tab) | 120 tour đa ngày, 31 tour trong ngày, 15 tour Sri Lanka + Maldives, PROVIDERS 4 | 942 / 33 / 113 / 4 | Có, 166 tour | Không |
| Sri Lanka | Sri-lanka - horizon voyages (2 tab) | Horizon: 70 dòng tour (56 tour khác nhau), không có giá; PROVIDERS 4 | 879 / 4 | Có, 56 tour | Không |
| Taiwan | TAIWAN (new template) | 36 tour; tour 1–23 không có giá, tour 24–36 giá TWD dạng chữ | 37 | Có, 36 tour | Không (17 dòng trỏ tới brochure PDF 53,7 MB ngoài cây) |
| Taiwan | TAIWAN (taiwanoutdoors / Duplicates & Similar / PROVIDERS / 2.) | 46 tour Taiwan Outdoors (9 tour trùng tên khác); 12 nhóm trùng; 2 nhà cung cấp; tab "2." có 6 tour Taiwan Adventures | 171 / 62 / 3 / 22 | Có, 46 + 6 tour | Không |

Tổng hợp theo nước:
- Bhutan: 33 tour.
- China: 122 tour.
- Korea: 30 tour.
- Laos: khoảng 62 dòng template, 66 tour trong file products, và 23 tour ngắn chỉ có trong PDF.
- Mongolia: 17 tour.
- Pakistan: 19 tour.
- Philippines: 72 tour.
- Sri Lanka: 222 tour khác nhau (120 + 31 + 15 + 56).
- Taiwan: 52 tour.
- Thailand, Vietnam và kho Sri Lanka 25/11: không có sheet.

Kiểm kê thiếu:
- Lào: 37/118 thư mục chưa liệt kê (7 thư mục classic và 30 thư mục biking trong PHOTOS BY TOURS). Lý do: connector của Claude không gom được nhiều thư mục trong một lần gọi. 104 file docx/pdf mới chỉ ghi tên, chưa đọc nội dung.
- Korea: một số cột của sheet cũ chưa đọc hết, gồm E–G và J–K từ dòng 3 trở đi.
- Các thư mục khác: đếm đủ.

---

## 2. Hệ thống đang làm được gì, không làm được gì

**Làm được:**
- Mỗi ngày lúc 04:00 ICT, hệ thống đồng bộ ảnh từ Drive sang S3: tạo 3 cỡ WebP và giữ bản gốc, phục vụ qua CDN `img.lumiguides.it.com`.
- Ảnh không đổi thì không tải lại.
- Ảnh đã gán tay hoặc đã loại thì không bị ghi đè.
- Ghép thư mục tour vào tour theo 2 luật: tên thư mục bắt đầu bằng SKU, hoặc tên gần giống tên tour cùng nước (tỷ lệ ≥ 0,85).
- Ghép ảnh vào địa điểm theo tên file, nhưng chỉ trong các địa điểm của tour mà ảnh đã được ghép.
- Ảnh trùng được gộp khi hiển thị, theo sha256.
- Có màn sửa tay: gán cả thư mục cho một tour hoặc địa điểm.
- Excel: trang Upload nhận .xlsx, có xem trước, có bước Duplicate Review.

**Không làm được (giới hạn chính xác):**
1. **Danh sách thư mục viết cứng:** `CON_FOLDERS` có 7 dòng (`services/photos/sync.py:49-58`).
   - Nút đồng bộ, lịch chạy, phần tóm tắt và trạng thái đều đọc danh sách này (`admin_photos.py:186-194, 317-338`; `photo_sync_job.py:94-120, 159-163`).
   - Không thêm được thư mục từ giao diện hay DB.
   - Mỗi nước chỉ chạy được 1 thư mục mỗi ngày, vì khoá idempotency đặt theo nước (`photo_sync_job.py:117`). Sri Lanka có 2 thư mục sẽ va nhau.
2. **Độ sâu tối đa 3** (`drive.py:178`): bỏ qua im lặng, không có bộ đếm.
   - Ví dụ: 23 thư mục tour ngắn của Lào (204 ảnh) nằm ở tầng 4, sẽ không được đọc.
3. **Thư mục tour chỉ là thư mục cha trực tiếp của ảnh** (`sync.py:305`):
   - Tầng nhà cung cấp (Bhutan) không được dùng làm gợi ý.
   - Ảnh ở gốc thư mục thì không có tour.
   - Kho ảnh phẳng (Thailand, Vietnam, Sri Lanka 25/11, PHOTOS OF LAOS: 764 ảnh) sẽ thành `unmatched`. Lý do: luật ghép địa điểm chỉ tìm trong các địa điểm của tour (`sync.py:322-336`).
4. **Ghép tour chỉ theo tên**, không xét số ngày, nhà cung cấp hay mã tour của nhà cung cấp (GB-01, TPX-3, `id=NNN` của chinaadventureltd).
   - Thư mục mang tên đã viết lại sẽ trượt: Bhutan 7, China 11, Taiwan 13 thư mục, cùng Korea.
   - Quyết định gán tay chỉ lưu trên từng ảnh, không lưu cho thư mục. Ảnh mới thêm vào thư mục đó sau này sẽ không theo.
5. **Định dạng:**
   - Chỉ có Pillow, không có pillow-heif. Với HEIC và AVIF, chưa kiểm hệ thống xử lý thế nào.
   - Đuôi file được lấy từ tên, không theo nội dung file.
   - Video, Sheet, Doc và shortcut bị bỏ qua im lặng (`drive.py:185-188`).
6. **Xoá hoặc chuyển ảnh trên Drive không được phản ánh:**
   - Không đánh dấu ảnh đã xoá trên Drive.
   - `country` và `drive_root_id` không cập nhật khi trùng khoá (`sync.py:183-228`).
7. **Gán tay chỉ trong cùng nước** (`admin_photos.py:482-488`). Tour đi qua 2 nước (Lhasa–Kathmandu, Siberia) không gán tay được.
8. **Sheet:**
   - Không có code nào đọc Google Sheet. Nhân viên phải tải xuống .xlsx bằng tay.
   - Chỉ đọc tab đầu (`excel_parser.py:88`).
   - Cột không nhận ra bị bỏ, không báo lại (`column_mapper.py:157-163`).
   - Các cột region, trip_type, seo_* và dòng gốc của sheet được đọc nhưng không lưu.
   - Dòng không có lịch trình bị bỏ.
   - Tiêu đề cột phải nằm ở dòng 1 hoặc 2.
9. **Không có bản ghi nào nối** sheet nguồn, nhà cung cấp, nước và thư mục Drive với nhau. `raw_sources` không có những cột này. `place_photo.country` là chữ tự do, không có khoá ngoại.

---

## 3. Dữ liệu CON-44 chưa vào hệ thống

### 3.1 Ảnh

Số liệu đo ngày 08/12. Thư mục Drive không đổi kể từ đó.

| Nước | Ảnh trên Drive | Đã lưu trong CIS | Thư mục tour ghép được / tổng | Chưa vào hoặc chưa dùng được |
|---|---|---|---|---|
| Bhutan | 753 | 753 | 30/33 | 3 thư mục chưa có tour |
| China | 1.156 | 1.156 | 69/76 | 7 thư mục chưa có tour; 46/122 tour trong sheet không có thư mục ảnh |
| South Korea | 360 | 360 | 16/18 (4 tự động, 12 gán tay) | 2 thư mục; 12/30 tour trong sheet không có ảnh |
| Mongolia | 230 | 230 | 16/16 | 1/17 tour không có ảnh (Khovsgol and Gobi) |
| Philippines | 113 | 113 | **0/18** | Cả 18 thư mục. Có thể do mã GB-xx và đuôi "- N hours", chưa kiểm. 54/72 tour không có ảnh |
| Sri Lanka (SRI-LANKA) | 54 | 54 | 2/4 | 2 thư mục; 218/222 tour trong sheet không có ảnh |
| Taiwan | 566 | 566 | 35/46 | 11 thư mục; 1 tour trong template và 6 tour Taiwan Adventures không có ảnh |
| **Laos** | ≥ 1.122 (+37 thư mục) | **0** | 0/75 | Toàn bộ. Nếu chỉ thêm vào danh sách: 204 ảnh ở tầng 4 vẫn bị bỏ, 452 ảnh phẳng vẫn `unmatched` |
| **Pakistan** | 328 | **0** | 0/18 | Toàn bộ. Tên thư mục khớp tên tour trong sheet, nên ghép theo tên được |
| **Sri Lanka (kho 25/11)** | 177 | **0** | – | Toàn bộ, kho địa điểm |
| **Thailand** | 92 | **0** | – | Toàn bộ, kho địa điểm |
| **Vietnam** | 43 | **0** | – | Toàn bộ, kho địa điểm |
| **Tổng** | **4.994 + Lào chưa đếm** | **3.232** | **168/211** | **≥ 1.762 ảnh chưa vào; 603 ảnh đã vào nhưng chưa có tour** |

### 3.2 Dữ liệu sheet

Chưa đo số tour đang có trong CIS theo từng nước. Lý do: subagent không được chạy ECS exec. Bước 5.1 sẽ đo việc này.

Những gì chắc chắn chưa vào được bằng đường hiện tại, vì hệ thống không đọc Google Sheet và chỉ đọc tab đầu của file .xlsx:

| Nước | Dữ liệu ngoài tab đầu hoặc ngoài template | Số lượng |
|---|---|---|
| Bhutan | Danh mục tour (cột A của 2 sheet scrape), lộ trình dạng chuỗi địa điểm, liên hệ nhà cung cấp | 33 tour, 2 nhà cung cấp |
| China | 3 tour chỉ có trong template; danh sách 11 tour adventure.asia cần xoá; 14 cặp trùng; liên hệ nhà cung cấp; giá theo bậc nhóm | 3 + 11 + 14 |
| Korea | Tab providers | 11 nhà cung cấp (5 có liên hệ) |
| Laos | 6 tab products (66 tour, gồm 8 bản tiếng Đức), 23 tour ngắn chỉ có trong PDF, 4 file xlsx giá và tham khảo | ~95 khách sạn, 22 giá đưa đón, 44 đường bay, 25 điểm halal |
| Mongolia | Tab INFO | 1 nhà cung cấp |
| Pakistan | Tour "PAKISTAN - CHINA TOUR", chỉ có trong sheet cũ | 1 tour |
| Philippines | Cột A (loại tour) và cột U (khách sạn của circuit) nằm ngoài tiêu đề; nhà cung cấp | 72 dòng, 1 nhà cung cấp |
| Sri Lanka | Các tab chưa chuyển sang template: tour trong ngày, Sri Lanka + Maldives, toàn bộ Horizon; 4 tour bị bỏ ở template | 31 + 15 + 56 + 4 |
| Taiwan | 10 tour chỉ có trong tab taiwanoutdoors, tab "2." (Taiwan Adventures), tab Duplicates, PROVIDERS | 10 + 6 tour, 12 nhóm trùng, 2 nhà cung cấp |

---

## 4. Thiết kế đề xuất: không code cứng

### (a) Danh sách nguồn Drive trong admin. Đề xuất chọn cách này.

- **Bảng mới `shared.drive_source`** (CIS sở hữu), mỗi nguồn một dòng, gồm các cột:
  - `id`, `country_iso2` (khoá ngoại tới `shared.countries`);
  - `drive_id` (thư mục hoặc file), `label`;
  - `kind`: `auto` (mặc định), `tour_folders`, `place_library` hoặc `sheets`;
  - `supplier_hint` (khoá mềm tới `booking.v_supply_suppliers`), `active`;
  - `last_walk_at`, `last_ok_at`, `last_error`;
  - `counts` (jsonb, xem mục e), `created_by`.
- **Tạo dữ liệu ban đầu:** 7 dòng từ `CON_FOLDERS` và 12 link CON-44. Xoá `CON_FOLDERS` khỏi code.
- **Màn Admin → Photos → Nguồn:**
  - Nhân viên dán link, chọn nước, rồi bấm **Xem trước**. Hệ thống đọc thử bằng key và báo:
    - đọc được hay không (nếu không: "cần bật chia sẻ bằng link");
    - độ sâu, số thư mục, số ảnh, số sheet;
    - kiểu cấu trúc đoán được.
  - Bấm **Lưu** là xong. Không cần deploy.
  - Một nước có nhiều nguồn được (Sri Lanka 2, Philippines thêm STARTER PACK).
- **Lịch chạy:** mỗi nguồn một job, khoá `photo_sync:<source_id>:<ngày>`. Như vậy hết va khoá khi một nước có 2 thư mục.

| | Danh sách nguồn (đề xuất) | Tự dò dưới một thư mục gốc |
|---|---|---|
| Thêm nước mới | Dán link, khoảng 1 phút | Tạo thư mục con dưới gốc |
| Phải dời dữ liệu hiện có | Không. 12 link giữ nguyên chỗ | Có. Phải gom 12 thư mục, đang nằm trên Gmail cá nhân, vào một gốc |
| Nhận đúng nước | Người chọn nước từ danh sách ISO | Đoán theo tên ("SRI-LANKA", "LAOS - TIGER TRAIL TRAVEL", "KOREA") nên dễ sai |
| Nguồn ngoài cây (STARTER PACK, brochure) | Thêm được | Không thêm được |
| Rủi ro | Thấp | Một thư mục lạc dưới gốc sẽ bị đọc thành một nước |

Có thể làm sau, nếu cần: thêm `kind=root` để một dòng tự liệt kê các thư mục con, mỗi thư mục con cần người xác nhận nước. Hai cách vì thế không loại trừ nhau.

### (b) Đọc hết cây, không giới hạn độ sâu cố định

- Đệ quy hết cây, có giới hạn an toàn 12 tầng. Nếu chạm giới hạn thì đếm và báo.
- Theo shortcut tới đích thật, có chống vòng lặp.
- **Không bỏ gì im lặng.** Mọi thứ bị bỏ được đếm theo lý do, gồm video, doc, sheet, desktop.ini, file quá cỡ và lỗi giải mã.
- **Không cần khai báo kiểu thư mục.** Mỗi thư mục được xếp loại theo nội dung:
  - tên khớp một tour → thư mục tour;
  - tên trùng tên nhà cung cấp → gợi ý nhà cung cấp cho cả nhánh bên dưới (Bhutan, Lào);
  - tên là vùng hoặc địa điểm, hoặc không khớp tour nào → ảnh trong đó coi là ảnh kho địa điểm.
- Áp vào Lào: PHOTOS OF LAOS → kho địa điểm, PHOTOS BY TOURS → tour, PRODUCTS/…/TPX-3 → tour theo mã. Không cần cấu hình gì thêm.
- **Theo dõi xoá và chuyển:**
  - Sau một lần đọc trọn vẹn, file không còn thấy sẽ chuyển sang trạng thái `gone` (xoá mềm).
  - Khi trùng khoá, cập nhật lại `folder_path`, `drive_root_id` và `country`.

### (c) Ghép dữ liệu

**Thư mục → tour.** Hệ thống chấm điểm, rồi xử lý theo ngưỡng:
- Chuẩn hoá tên thư mục trước khi so:
  - bỏ phần số ngày ở cuối hoặc đầu tên: "- N days/DAYS/hours", "= N days", "N days -";
  - bỏ TAB, khoảng trắng thừa, U+200B;
  - đổi gạch dài (en dash) thành gạch thường.
- Ứng viên là các tour có nước bằng nước của nguồn, hoặc có nước đó trong lịch trình.
- Điểm cộng từ:
  - mức giống tên (so theo bộ từ);
  - **số ngày khớp**;
  - **nhà cung cấp khớp** (`provider` hoặc `supplier_id`, so với gợi ý từ tầng thư mục hoặc nguồn);
  - **mã của nhà cung cấp** có trong cả tên thư mục và tên hoặc link tour (GB-01, TPX-3, `id=NNN`);
  - mức trùng giữa tên file ảnh và địa điểm trong lịch trình.
- Luật SKU hiện có giữ làm luật đầu tiên, các luật mới không phụ thuộc SKU.
- Điểm cao và cách xa ứng viên thứ hai → tự ghép. Còn lại → **hàng chờ duyệt**: hiện 3 ứng viên, bấm một lần là chọn.
- **Lưu quyết định ở cấp thư mục**, trong bảng `photo_folder_link(drive_folder_id → tour_id, rule, score, decided_by)`.
  - Lần đồng bộ sau và ảnh thêm sau đều theo quyết định này.
  - Không cần bảng tên thay thế viết tay cho 7 thư mục Bhutan, 11 China và 13 Taiwan.

**Ảnh trong kho phẳng → địa điểm trong nước.**
- Chuẩn hoá tên file: bỏ số thứ tự, "- vietnam", "- Copy", "(1)", độ phân giải "1920x1080", slug web, đuôi file.
- So với **mọi địa điểm của nước đó**, kèm tên thay thế (aliases): Khuvsgul/Khovsgol, Adam's Peak.
- Ảnh trong thư mục tour cũng so với địa điểm cả nước, không chỉ địa điểm của tour.
- Điểm thấp, nhiều ứng viên, hoặc là ảnh khách sạn (6 ảnh Sri Lanka) → hàng chờ duyệt.
- Kết quả: tour nào đi qua địa điểm đó đều dùng được ảnh. Ảnh bìa dùng lại thứ tự sẵn có: địa điểm chính → ≤ 25 km → cùng nước.

**Ảnh trùng theo nội dung.**
- Drive trả `md5Checksum` cùng lúc liệt kê file. Nếu md5 đã có thì **không tải lại, không tạo ảnh 3 cỡ mới**, chỉ thêm một dòng trỏ về bản đã có.
- Ước tính bỏ được khoảng 50 % lượt tải (≈ 2.500/4.994).
- sha256 hiện có vẫn giữ để gộp ảnh khi hiển thị.
- Cùng nội dung nhưng tên địa điểm khác (Khustai = Terelj) → đưa vào hàng chờ duyệt, gắn cờ "nhãn mâu thuẫn".

**Kiểm sai nước theo địa điểm.**
- Nếu địa điểm khớp nằm ở nước khác (Guwahati, Olkhon, Maldives, Campuchia, Ladakh, Wushan):
  - ảnh lấy nước của địa điểm;
  - gắn cờ "sai nước so với nguồn";
  - chỉ tự gán cho tour nếu lịch trình tour có nước đó.
- Gán tay được mở rộng: cho phép mọi nước có trong lịch trình tour, không còn chỉ đúng một nước.

### (d) Sheet

Đọc sheet và file .xlsx trong nguồn:
- Google Sheet đọc bằng Sheets API `values.get`, dùng key, mọi tab. File .xlsx đọc bằng openpyxl, mọi sheet.
- Xếp loại từng tab theo dòng tiêu đề, rồi xử lý theo loại:

| Loại tab (theo tiêu đề) | Gặp ở đâu | Làm gì |
|---|---|---|
| Danh sách tour, mỗi tour 1 dòng (new template) | 9 nước | Đưa vào **báo cáo đối chiếu** với tour trong CIS. Khoá so: tên chuẩn hoá + số ngày + nhà cung cấp + link nhà cung cấp. Báo 3 nhóm: có trong CIS / **thiếu trong CIS** / lệch trường (số ngày, giá, link) |
| Danh sách tour bố cục khối | Bhutan ×2, China, Korea, Laos ×7 tab, Mongolia, Pakistan, Sri Lanka ×4, Taiwan | Gộp các dòng ngày vào tour phía trên, rồi đối chiếu như trên. Một tour có ở nhiều tab hoặc nhiều file thì gộp, và ghi lại nó đến từ đâu. Khi lệch, template thắng |
| Nhà cung cấp hoặc liên hệ | Bhutan, China, Korea, Mongolia, Philippines, Sri Lanka, Taiwan | So với `booking.v_supply_suppliers`, chỉ báo nhà cung cấp còn thiếu. CIS không ghi vào schema Booking |
| Tab phụ (trùng, cần xoá, thống kê) | China, Taiwan | Chỉ hiện trong báo cáo đối chiếu |
| Giá và tham khảo (khách sạn, đưa đón, đường bay, halal) | Laos | Liệt kê "không phải nội dung tour", không nhập. Giá đi theo luồng giá của Booking |

Đưa tour thiếu vào hệ thống:
- **Không làm đường nhập thứ hai.** Nút "Tạo file nhập" xuất các tour thiếu ra file .xlsx theo template, tab đầu, gắn nhà cung cấp và nước.
- File đó đi qua trang Upload sẵn có: xem trước → Duplicate Review → S1. Mọi kiểm tra hiện có vẫn áp dụng.

Sửa nhỏ ở đường Excel hiện tại để không mất dữ liệu:
- Cho chọn tab.
- Bản xem trước liệt kê các cột bị bỏ.
- Lưu dòng gốc vào `raw_data` (jsonb, cần migration) để không mất region, loại tour, cột U…

### (e) Báo cáo độ phủ theo nước, cho nhân viên content đọc

Trang Admin → Photos → Độ phủ, có xuất CSV. Mỗi nước và mỗi nguồn có các cột:
- số thư mục; số ảnh; số ảnh khác nhau;
- ghép tour (tự động / tay); ghép địa điểm; chưa ghép; sai nước; bị bỏ theo lý do;
- **số tour trong CIS; số tour có ≥ 1 ảnh; số tour có ảnh bìa; danh sách tour chưa có ảnh**;
- **tour có trong sheet nhưng thiếu trong CIS**;
- hàng chờ duyệt đang có bao nhiêu mục.

Đọc được với quyền `photos.read`. Có thể dùng lại AA-1315 (độ phủ ảnh, đang Backlog) cho phần này.

### (f) Định dạng

- Thêm `pillow-heif` cho HEIC/HEIF; CON-44 hiện có 0 file HEIC nhưng ảnh từ iPhone sẽ có.
- AVIF: kiểm Pillow 13 bằng 15 file AVIF thật (China, Korea, Philippines, Taiwan). Không đọc được thì dùng plugin.
- Nhận dạng định dạng theo nội dung file (magic bytes), không theo đuôi. Áp cho 9 file sai đuôi và 11 file không có đuôi.
- .jfif xử lý như JPEG.
- File RAW hoặc lỗi giải mã: ghi `error` kèm lý do và hiện trong báo cáo.

### (g) Quyền đọc

- Key hiện tại (`aa-cis/dev/gdrive-photo-reader`, API key) chỉ đọc được thư mục và sheet chia sẻ "Anyone with the link – Viewer". Thư mục con thừa hưởng quyền này.
- Bước Xem trước ở (a) kiểm quyền ngay khi dán link.
- Sheets API phải được bật trong project của key. Việc này cần kiểm, không tốn tiền.
- Cả 12 thư mục thuộc Gmail cá nhân của nhân viên content.
  - Ảnh đã chép sang S3 vẫn còn nếu Drive mất.
  - Báo cáo sẽ hiện chủ sở hữu và lần đọc thành công cuối cùng.
- Chỉ cần service account khi thư mục **không** được để chế độ chia sẻ bằng link. Code đã có sẵn; cần tạo service account (miễn phí) và chia sẻ thư mục cho email của nó.

---

## 5. Kế hoạch

### 5.1 Agent làm ngay, chỉ đọc, không cần code

1. Kiểm key đọc được cả 12 thư mục và cả Sheets API.
2. Đếm nốt 37 thư mục Lào bằng Drive API, chỉ đọc.
3. Kiểm Pillow 13 với AVIF bằng 15 file thật.
4. Đối chiếu sheet với CIS bằng ECS exec (agent điều phối chạy): số tour trong CIS theo nước, so với 9 bộ sheet. Kết quả là số chính xác cho mục 3.2.

### 5.2 Issue Linear, làm theo thứ tự

Em hỏi anh trước khi tạo. Tất cả gắn project Content.

| # | Tiêu đề | Phạm vi | Done khi | Cỡ |
|---|---|---|---|---|
| 1 | `feat: Drive source registry and full-tree photo walk (no hard-coded folders)` | Bảng `drive_source` + seed; màn Nguồn (dán link → xem trước → lưu); job theo nguồn; đọc đệ quy, theo shortcut, đếm mục bị bỏ; xoá mềm và cập nhật khi chuyển; bỏ trùng bằng md5 trước khi tải; nhận định dạng theo nội dung, thêm pillow-heif. Bỏ `CON_FOLDERS` | 12 nguồn CON-44 thêm được từ giao diện, không deploy. Đồng bộ xong thì tổng ảnh theo nguồn khớp số kiểm kê (4.994 + phần Lào). Mục bị bỏ = 0 hoặc có lý do. Thêm thử một nước mới bằng link, không đổi code | L (có migration → review độc lập) |
| 2 | `feat: scored folder-to-tour matching, country-wide place matching and a review queue` | Điểm tên + số ngày + nhà cung cấp + mã nhà cung cấp + địa điểm; `photo_folder_link`; ghép địa điểm toàn nước cho kho phẳng và ảnh tour; cờ sai nước theo địa điểm; hàng chờ duyệt; gán tay cho tour qua nhiều nước | Ở 211 thư mục cũ, số chưa ghép giảm từ 43 xuống dưới 10, phần còn lại nằm trong hàng chờ. Kho phẳng (764 ảnh) có ≥ 80 % ảnh ghép được địa điểm. Mọi ảnh sai nước kiểm kê đã nêu đều bị gắn cờ | L |
| 3 | Dùng lại AA-1315: `feat: per-country photo coverage report` | Trang Độ phủ + CSV như mục (e) | Nhân viên content mở được trang, thấy đủ cột cho 11 nước, và số liệu khớp DB | S–M |
| 4 | `feat: read every tab of source sheets and reconcile tours with CIS` | Đọc Google Sheet và .xlsx trong nguồn; xếp loại tab; gộp bố cục khối; báo cáo đối chiếu; xuất tour thiếu ra file nhập theo template; Upload cho chọn tab và báo cột bị bỏ; `raw_data` | Báo cáo hiện đủ 9 nước với số tour thiếu trong CIS. File xuất qua Upload nhập được ít nhất 1 nước tới bước Duplicate Review. Không còn cột nào bị bỏ im lặng | M–L (có migration) |

Thứ tự: 1 → 2. Issue 3 làm song song với 2. Issue 4 làm sau 1, vì cần bảng nguồn.

### 5.3 Chi phí

- Đọc Drive và Sheets API: 0 USD, trong hạn mức miễn phí.
- S3: thêm khoảng 3,5 GB ảnh gốc (Lào phần đã đếm 2,76 GB, Pakistan 0,54 GB, ba kho phẳng 0,14 GB) cộng ảnh WebP. Bỏ trùng xong còn khoảng 2–2,5 GB, tức dưới 0,1 USD/tháng.
- Worker: khoảng 1.000–1.800 lượt tải mới, mất khoảng 15–30 phút chạy job (0,5 s nghỉ giữa các lượt tải, cộng thời gian tạo ảnh), chia làm 1–2 đêm.
- LLM: không bắt buộc. Nếu dùng để gợi ý ứng viên cho khoảng 150 thư mục trong hàng chờ duyệt (chỉ dùng chữ), ước dưới 2 USD; chạy qua `LLMClient`, ghi `shared.llm_call_log` với `stage=adhoc_<issue>`.
- LLM nhìn ảnh để bắt ảnh vé, sân bay hay sai nơi: chưa đề xuất. Nếu làm thì vài chục USD cho khoảng 2.500 ảnh khác nhau; ước, cần kiểm giá trước.

### 5.4 Cần anh quyết (chỉ những việc thật sự cần người)

1. **Ảnh không rõ bản quyền:**
   - Tình trạng: nhiều ảnh tải từ web, stock, Flickr, Shutterstock, trang tour khác. Có ảnh ghi rõ "no DB use": Yonhap, Korea, `Bukhan River 3.jpg`.
   - Mặc định em đề xuất: vẫn nhập; ảnh có dấu hiệu nguồn ngoài gắn `licence=unknown` và không chọn làm ảnh bìa công khai cho tới khi có người xác nhận.
   - Anh chọn: giữ mặc định này, hoặc chặn hẳn.
2. **Bảng giá của Lào** (khách sạn, đưa đón):
   - Em đề xuất không nhập vào CIS.
   - Nếu cần thì chuyển sang luồng giá của Booking, chủ doanh nghiệp duyệt.
3. **Tạo 3 issue mới và dùng lại AA-1315.**
