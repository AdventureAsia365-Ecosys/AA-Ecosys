# Nháp Jira S320 (thứ Tư 23/12/2026) — CHƯA ĐĂNG

Soạn tay theo skill `aa-jira-update` (đọc Jira bằng connector, chỉ đọc). Chưa đăng gì: Nghiệp duyệt nguyên văn rồi mới
đăng bằng `tools/jira/post_comment.py` (dry run mặc định, `--post` để đăng). Hôm nay thứ Tư: không có báo cáo tuần PR-20,
nên **không comment nào tag ai**.

Số liệu lấy trong phiên S320, ngày 23/12/2026 (giờ ghi ở bảng bằng chứng). Jira đọc lúc ~16:00 23/12.

## Tóm tắt lượt đăng đề xuất

| # | Issue | Nội dung | Comment thứ mấy | Ảnh |
|---|---|---|---|---|
| 1 | PR-25 (epic Booking) | Giữ chỗ giữ nguyên phương án đã bán; bảng giá đại lý "không có ngày kết thúc"; diễn tập bán trọn vòng 46/46 | 34 (epic đã 33) | 1 ảnh (tuỳ chọn) |
| 2 | PR-26 (epic CRM) | Trang AA prices hiện "no end date" | ~ (epic đã nhiều comment) | cần chụp lại |
| 3 | PR-36 (story CIS: nội dung, duyệt, ảnh, SKU) | Chọn ảnh bìa địa điểm; cổng lấy mẫu trước khi tour tự lên | 3 / tối đa 4 | 1 ảnh |

Lưu ý quy tắc: skill nói epic app không nhận comment tiến độ nữa (một tính năng = một story, ≤3–4 comment). Phiên S319
vẫn đăng lên epic PR-24/25/26 và anh đã duyệt, nên nháp 1–2 giữ cách đó. Nếu anh muốn theo đúng luật story: đề xuất tạo
story con dưới PR-25 "Booking: Bán an toàn trước thí điểm — giữ chỗ, bảng giá đại lý, diễn tập trọn vòng" (Xong khi:
diễn tập trọn vòng đạt trên bộ tour thí điểm) và chuyển nháp 1 sang đó. Chỉ tạo khi anh duyệt.

---

## 1. PR-25 — Booking — Hệ thống đặt tour

**Vì sao issue này:** cả ba việc (giữ chỗ, bảng giá đại lý, diễn tập bán) là luồng bán B2B của Booking. Không story PR
con nào khớp: PR-41 là việc sau khi xác nhận (đổi ngày, bớt khách), PR-42 là quy tắc duyệt. Comment gần nhất 22/12 nói
về DMC mặc định và 12 tour giá thử, không trùng.

**Mention:** không.

**Nội dung sẵn đăng:**

Dạ chị, cập nhật Booking 23/12 (bản Dev):

* **Giữ chỗ không làm đổi phần đã bán:** khi đại lý chọn một phương án giá, dòng báo giá ghi lại DMC vận hành của phương án đó. Lúc giữ chỗ và lúc xác nhận, hệ thống kiểm lại đúng DMC và gói đã ghi.
    * Gói của DMC đó ngừng hoạt động: giữ chỗ hoặc xác nhận bị chặn, đại lý chỉ nhận báo tour không vận hành được, không thấy tên DMC.
    * Đang có giữ chỗ thì không đổi được DMC của tour; hệ thống từ chối và nêu lý do.
    * Phương án giá bị rút trước khi giữ chỗ: không giữ chỗ được, báo giá lại yêu cầu đại lý chọn lại phương án. Giá không bao giờ tự chuyển sang phương án khác.
    * Đã kiểm trên tour thử: 22/22 phép kiểm đạt.
* **Bảng giá cho đại lý:** giá không có ngày kết thúc giờ ghi "không có ngày kết thúc" trong bảng giá và file CSV, không còn hiện ngày 31/12/9999. Một tour có dữ liệu giá lỗi chỉ bị bỏ ra khỏi bảng, các tour khác vẫn hiện bình thường. Trên Dev: 88 dòng giá, 7 dòng không có ngày kết thúc; lượt cập nhật giá hằng giờ sang CRM chạy bình thường.
* **Diễn tập bán trọn vòng** với đại lý thử, tour thử và giá thử: 46/46 bước đạt. Chuỗi gồm báo giá, giữ chỗ, hỏi DMC (DMC báo giá mới cao hơn 20%, báo giá cuối cho đại lý tăng đúng phần đó, chuông báo đại lý), khách đồng ý, cọc và hoá đơn, đặt DMC, chặn trả tiền DMC khi đại lý chưa trả đủ, xác nhận lại trước ngày đi, chặn voucher khi chưa trả đủ, và đại lý huỷ.
    * Không câu trả lời nào gửi đại lý có tên nhà cung cấp (đã quét 90 câu trả lời và 4 màn hình).
    * Không thư nào tới nhà cung cấp thật: thư diễn tập chỉ đi tới nhà cung cấp thử và hộp thư nhân viên.

Ảnh: trang B2B desk của Booking trong lần diễn tập.

**Ảnh kèm (tuỳ chọn):** `tools/uat/work/b2b-e2e/2026-12-23T05-05-34-572Z/02-booking-b2b-desk-supplier-requests.png` → đổi tên `booking-dien-tap-b2b-desk.png`. Anh xem ảnh trước; nếu không ưng thì bỏ dòng "Ảnh:" và đăng không ảnh.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| Dòng báo giá ghi DMC vận hành; chặn khi gói ngừng (không tên DMC); chặn đổi DMC khi có giữ chỗ | kiểm live 23/12 10:49, tour thử: quote 201 lưu DMC, confirm 409 not_operable không có tên DMC, đổi DMC 409 dmc_change_blocked_by_hold |
| Phương án bị rút → không giữ chỗ, báo giá lại yêu cầu chọn lại; 22/22 | kiểm live 23/12 11:16, 22/22 PASS (price_option_withdrawn, lines_to_repick) |
| "không có ngày kết thúc" trong bảng giá + CSV; 88 dòng, 7 dòng; tour lỗi bị bỏ riêng | kiểm live 23/12 11:15: tariff 200, 88 dòng, 7 valid_to rỗng, không 9999; CSV 88 dòng không 9999 |
| Cập nhật giá hằng giờ bình thường | dữ kiện điều phối gửi: hourly price publish ok sau rollout Booking |
| 46/46, chuỗi bước, +20%, chuông | `.tmp-session/S320/b2b-e2e-run3.log`, report `tools/uat/work/b2b-e2e/2026-12-23T05-05-34-572Z/report.json` (run b2b20261223-2, 12:12) |
| 0 tên nhà cung cấp, 90 câu trả lời, 4 màn hình; 0 thư tới NCC thật | cùng report: no-leak-run, no-dmc-name-run, mail-recipients (4 thư: 2 hộp thư nhân viên, 2 NCC thử) |

Không đưa vào (cố ý): lỗi chuông CRM do chính lần diễn tập tìm ra và đã sửa trong ngày (luật 7); số tiền thử cụ thể; voucher
và kết thúc chuyến mới kiểm tới điều kiện chặn (còn chờ ngày), nên câu chỉ ghi "chặn voucher khi chưa trả đủ".

---

## 2. PR-26 — CRM cho đại lý

**Vì sao issue này:** trang "AA prices" nằm trong CRM của đại lý. Comment 22/12 nói về chọn phương án giá và nhãn giá thử,
không trùng. Không story CRM con nào khớp (PR-38 Content studio, PR-43 màn hình hằng ngày, đang Backlog).

**Mention:** không.

**Nội dung sẵn đăng:**

Dạ chị, cập nhật CRM 23/12 (bản Dev):

* Trang AA prices của đại lý: giá không có ngày kết thúc giờ ghi "no end date" ở cột ngày, không còn hiện 31/12/9999. File CSV tải về cũng vậy.

Ảnh: trang AA prices, dòng "no end date".

**Ảnh kèm:** CẦN CHỤP LẠI. Ảnh hiện có `tools/uat/work/aa1477-tariff-page.png` chỉ thấy các dòng có ngày kết thúc (Philippines,
23 Dec 2026 – 21 Feb 2027), không thấy dòng "no end date". Chụp lại đúng một dòng "no end date" (đổi tên
`crm-bang-gia-no-end-date.png`), hoặc bỏ dòng "Ảnh:" và đăng không ảnh.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| "no end date" trên trang AA prices, không 9999 | kiểm live 23/12 11:15, CRM /aa-tariff vai chủ đại lý thử: 200, "no end date" x7, không 9999 |
| CSV cũng vậy | CSV 200 text/csv 88 dòng, không 9999 |

Đã bỏ câu về giữ chỗ / chọn lại phương án phía CRM: kiểm live mới qua API (22/22), chưa có ảnh màn hình CRM (luật 3); nội dung đó nằm ở PR-25.

---

## 3. PR-36 — CIS: Sửa tour thông suốt: nội dung, duyệt, ảnh, SKU

**Vì sao issue này:** story CIS đang mở về ảnh và duyệt, mới 2 comment (15/12, 17/12). Comment 17/12 có nói 4 địa điểm
trống ảnh bìa sau khi ẩn ảnh stock; việc chọn ảnh bìa trả lời đúng chỗ đó. Comment này là thứ 3/4; chưa đề xuất Done vì
phần SKU và duyệt nội dung còn chạy.

**Mention:** không.

**Nội dung sẵn đăng:**

Dạ chị, cập nhật CIS 23/12 (bản Dev):

* **Chọn ảnh bìa cho địa điểm:** ở CIS admin › AA Catalogue › Places, tab Covers, nhân viên bấm "Choose cover" để chọn ảnh bìa cho từng địa điểm, hoàn tác được. Lần đồng bộ ảnh tự động sau đó giữ nguyên ảnh đã chọn. Nếu ảnh bìa vừa bị người khác đổi, nút hoàn tác cũ không ghi đè. Các địa điểm còn trống ảnh bìa (báo ngày 17/12) giờ nhân viên tự chọn được ở đây.
* **Lấy mẫu trước khi tour tự lên:** mỗi đợt viết lại tour, hệ thống chọn ngẫu nhiên một phần tour ở mỗi nước, giữ lại trong Review Queue (tab Ready, nhãn "Sample check") cho người đọc trước; các tour còn lại tự lên như cũ. Người có quyền duyệt bấm duyệt thì tour lên. Tỉ lệ lấy mẫu (mặc định 5%) và 2 ngưỡng đi kèm là cài đặt chị chỉnh được trong CIS admin.
* Đã chạy thử một đợt 3 tour thử:

| Nước | Tour thử | Giữ lại để đọc | Tự lên |
|---|---|---|---|
| Việt Nam | 2 | 1 | 1 |
| Thái Lan | 1 | 1 | 0 |

  Tour giữ lại được duyệt rồi lên bình thường. Sau khi thử, 3 tour thử đã gỡ khỏi hệ thống.

Ảnh: tab Covers trong trang Places.

**Ảnh kèm:** `tools/uat/work/aa1452-covers-tab.png` → đổi tên `cis-chon-anh-bia-dia-diem.png`. Ảnh chụp lúc một số ô ảnh
phía dưới chưa tải (Dochula Pass, Dochu La Pass, Drukgyel Dzong để trống): nên cắt lấy 6 dòng đầu hoặc chụp lại.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| Tab Covers, "Choose cover", hoàn tác, đồng bộ giữ ảnh đã chọn, hoàn tác cũ không ghi đè | kiểm live 23/12 12:12 (CIS 420cb5b0): covers 200 (607 địa điểm), chọn ảnh Bumthang 200, hoàn tác trả ảnh tự động, hoàn tác cũ 409 cover_changed; ảnh tab Covers |
| Đường dẫn AA Catalogue › Places › Covers | ảnh `aa1452-covers-tab.png` (sidebar AA CATALOGUE › Places, tab Covers) |
| Mẫu ngẫu nhiên theo nước, Review Queue Ready, nhãn "Sample check", duyệt thì lên | đợt thử 116d3bae 23/12 12:27: 1 lên Master, 2 chờ duyệt, held_for_approval, tóm tắt "Sample check…"; vai chủ duyệt T-HOI 200 |
| 5% + 2 ngưỡng là cài đặt chỉnh được | kiểm live 10:45: 3 khoá mới trong settings registry, mặc định 5.0 / 0.7 / 30, có duyệt |
| Bảng 2+1, 1+1 giữ, 1 tự lên | đợt thử: T-HAN, T-HOI (VN), T-BKK (TH); T-HAN tự lên, T-HOI + T-BKK giữ |
| 3 tour thử đã gỡ | 23/12 15:47: DELETE raw-tours 200, retired, 0 dòng chờ duyệt |

Không đưa vào (cố ý): chi phí đợt thử (~0,1 USD, luật 7); 2 ảnh bìa Sri Lanka lệch cũ do bộ kiểm mới tìm ra và đã sửa
(lỗi đã tự xử lý, luật 7); 2 ngưỡng 0,7 / 30 mẫu là ngưỡng kỹ thuật nên chỉ ghi "2 ngưỡng đi kèm".

---

## Không lên Jira (lý do)

- **Diễn tập quy trình nhận đại lý mới** trên đại lý thử: nửa CIS đạt, nửa CRM đang chờ cấp quyền trên Dev hôm nay. Chưa
  trọn vòng (luật 3) và là quy trình vận hành nội bộ. Khi nửa CRM xong có thể gộp một dòng vào lượt sau.
- **Diễn tập sao lưu / đại lý thí điểm** (sao lưu hằng đêm có đại lý thử, kết thúc thí điểm, đưa vào hàng chờ xoá dữ liệu):
  việc hạ tầng/vận hành (luật 9). Issue Jira gắn với việc này là PR-39, đã Done từ 17/12 và đã gộp sang PR-40; công tắc chat
  theo đại lý (phần còn lại của PR-39) đã báo trên PR-24 ngày 22/12. Câu nháp tự sinh trong bản ghi phiên ("Trợ lý chat
  TripPlanner cho đại lý thí điểm đã hoàn tất…") KHÔNG dùng.
- **Sửa chuông CRM** "AA updated the price" mở sai tab chuyến đi (lỗi có từ 21/12, tìm ra và sửa trong ngày 23/12): lỗi đã tự
  xử lý (luật 7). Nếu anh muốn đưa vào PR-26, câu sẵn: "Chuông 'AA updated the price' giờ mở thẳng tab Báo giá của chuyến,
  nơi có thông báo giá mới."
- Việc kỹ thuật trong phiên (merge, migration, deploy, cảnh báo hệ thống): không lên Jira.

## Việc dọn Jira (gợi ý, không gấp)

- PR-40 (Backlog) là "thẻ TripPlanner duy nhất" nhận phần công tắc chat từ PR-39, nhưng cập nhật 22/12 lại đăng ở epic PR-24.
  Có thể thêm một dòng trỏ trên PR-40 ở lượt sau; không đưa vào lượt này.

## Quét Jira mới từ 22/12 (chỉ đọc)

JQL `project in (PR, KAN, CON) AND updated >= "2026-12-22"`: 4 issue (PR-24, PR-25, PR-26, CON-44), cập nhật cuối đều là
4 comment đóng phiên S319 của anh lúc 22/12 17:01. Không có issue hay comment mới nào từ chị Thư, Trang hay người khác từ
22/12 đến lúc quét (~16:00 23/12). **Không có gì cần trả lời.**

Tham chiếu: comment cuối của người khác là của Trang trên CON-44 ngày 21/12 (link sheet SKU), đã được trả lời bằng comment
22/12 17:01 (88 tour thêm SKU#, 241 tour có SKU#).

## Posted (23/12/2026 ~18:50 +07)

Approved by the tech lead (clickable choice "Đăng cả 3"), posted with `tools/jira/post_comment.py` (REST v2, the tech
lead's token, Jira wiki markup):

| Issue | Comment | Attachment |
|---|---|---|
| PR-25 | 10900 | none: the optional B2B desk screenshot was dropped because it shows an internal issue code in a synthetic supplier name |
| PR-26 | 10901 | `crm-bang-gia-no-end-date.png` (re-taken, shows "23 Dec 2026 – no end date") |
| PR-36 | 10902 | `cis-chon-anh-bia-dia-diem.png` (cropped to the first rows) |
