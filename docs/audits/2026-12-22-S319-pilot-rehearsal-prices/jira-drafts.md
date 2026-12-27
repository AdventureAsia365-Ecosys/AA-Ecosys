# Nháp Jira S319 (22/12/2026) — ĐÃ ĐĂNG 22/12 17:01 (CON-44 #10896, PR-24 #10897, PR-25 #10898, PR-26 #10899)

Sinh bởi `tools/session/jira_drafts.py` từ bản ghi phiên (`.tmp-session/S319-session.json`) và snapshot cuối phiên. Không đăng gì: Nghiệp duyệt nguyên văn rồi mới đăng bằng `tools/jira/post_comment.py` (dry run mặc định, `--post` để đăng). Không tag ai (chỉ báo cáo tuần PR-20 thứ Sáu mới tag, soạn tay).

Số liệu lấy từ snapshot lúc 22/12/2026 16:07.

**Snapshot có dòng lệch — kiểm trước khi đăng:**

- DRIFT guards: 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 2 changed/untracked file(s): docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
- DRIFT host: memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this li


---

## 1. CON-44

**Nội dung sẵn đăng:**

Dạ chị, cập nhật ảnh và SKU# ngày 22/12 (bản Dev), theo sheet Trang gửi ngày 21/12:

* 88 tour được gắn thêm SKU#. Hiện 241 tour trên hệ thống đã có SKU#. Mã trong sheet viết lệch định dạng được hệ thống chỉnh lại khi nạp, Trang không cần sửa.
* Sau khi quét lại, 204 thư mục ảnh ghép tour bằng SKU# (trước đó 128).
* Còn 62 thư mục chưa ghép vào tour nào, trong đó 53 ở Lào. Phần lớn là ảnh theo địa điểm, ảnh xe thuyền và thư mục dùng mã tour cũ.
* 4 mã trong sheet đang dùng chung cho hai tour khác nhau: LA-LPQ-028, LA-PKZ-013, PK-ISB-002, KR-SEOA-010. Hệ thống giữ mã cho một tour, tour còn lại để trống SKU#.
* 2 thư mục Hàn Quốc (49 ảnh) chưa rõ thuộc tour nào nên nằm trong danh sách chờ nhân viên xác nhận ở trang ảnh của CIS. Ảnh giữ nguyên cho tới khi xác nhận.

**Ảnh kèm:** không

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| 88 tour thêm SKU#, 241 tour có SKU# | 84 + 3 + 1 mã nạp trong phiên; báo cáo SKU live 16:11: 241 |
| 204 / 128 / 62 / 53 | báo cáo SKU live 07:13 (trước) và 16:11 (sau) |
| 4 mã dùng chung, 2 thư mục Hàn Quốc 49 ảnh | quyết định 22/12 08:06 và 08:48 trong bản ghi phiên |

---

## 2. PR-24

**Nội dung sẵn đăng:**

Dạ chị, cập nhật TripPlanner 22/12 (bản Dev):

* AA bật hoặc tắt được trợ lý chat cho từng đại lý. Đại lý thí điểm mới mặc định tắt chat; các đại lý khác giữ nguyên.
* Khi tắt, khách vẫn thấy bản đồ, bộ lọc và phần ghép lịch trình, chỉ không có tab chat. Đã thử bật rồi tắt với một đại lý thử: trang của khách đổi theo trong vài giây, kể cả trang đang mở.

Ảnh 1: chat tắt. Ảnh 2: chat bật.

**Ảnh kèm:** tripplanner-chat-tat.png, tripplanner-chat-bat.png

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| bật / tắt theo đại lý, mặc định tắt | kiểm live với đại lý thử, 1440 và 390; ảnh 1, 2 |

---

## 3. PR-25

**Nội dung sẵn đăng:**

Dạ chị, cập nhật Booking 22/12 (bản Dev):

* Phần đặt DMC mặc định, ẩn DMC và chọn khách sạn AA cho một đêm (báo hôm 21/12 là còn chờ) đã kiểm trọn vòng trên màn hình nhân viên, với tour thử có 2 DMC.
* 12 tour ở 7 nước có giá thử để diễn tập bán từ đầu tới cuối. Giá này do hệ thống tự đặt, không phải giá thật của DMC. Mỗi tour mang nhãn "simulated - rehearsal", và toàn bộ giá thử sẽ được xoá trước khi nhập dữ liệu thật.

Ảnh: trang Price setup, tour có nhãn giá thử.

**Ảnh kèm:** booking-gia-thu-co-nhan.png

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| DMC mặc định, ẩn, khách sạn một đêm | 11/11 và 7/7 phép kiểm live |
| 12 tour giá thử, có nhãn | bảng giá đại lý 12/12 có nhãn; chạy thử lệnh xoá chỉ liệt kê giá thử; ảnh |

---

## 4. PR-26

**Nội dung sẵn đăng:**

Dạ chị, cập nhật CRM 22/12 (bản Dev):

* Đại lý chọn phương án giá khác với giá mặc định của AA (báo hôm 21/12 là còn chờ) đã kiểm trọn vòng với tour thử có 2 phương án: dòng tour giữ đúng phương án đã chọn sau khi tải lại, tiền tính đúng theo phương án đó, không hiện tên nhà cung cấp.
* Tour đang mang giá thử có nhãn "simulated - rehearsal" ngay trong bảng giá AA của đại lý, để không nhầm với giá thật.

Ảnh 1: chọn phương án giá. Ảnh 2: bảng giá AA có nhãn giá thử.

**Ảnh kèm:** crm-chon-phuong-an-gia.png, crm-gia-thu-co-nhan.png

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng |
|---|---|
| chọn phương án khác mặc định | kiểm live, 2.077,93 USD đúng phương án; ảnh 1 |
| nhãn giá thử trong bảng giá AA | 81/81 dòng có nhãn, máy tính và điện thoại; ảnh 2 |

---

## Không lên Jira

- Done: kill switch, one-bell exception, content policy and tour-sync 16/16 verified live — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Done: four fixed statements measured under their lines on Dev — không gắn issue Jira (việc kỹ thuật / nội bộ)
- OC-111 / OC-112 done: no-credit scenario about 321 USD in a normal month (credits ending 31/12 change almost nothing; only the Anthropic credit matters, about 29 USD/month), shared AWS costs split CIS 53 / CRM 21 / Booking 17 / TripPlanner 9 % — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Partner #596 merged: the two Today chips share one clock (E2E check), parse5 8.1.1 clears the Security Audit gate — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Done: Booking counts tours sellable today (4 of 952 live on Dev, equal to the price workbench), the session snapshot and weekly report print it, 45-tour pilot list generated — không gắn issue Jira (việc kỹ thuật / nội bộ)
- CIS #1958 live: Pillow built from the upstream fix commit (CVE-2026-137940), mammoth 1.12.3, pinned lint tools; checked in the running image — không gắn issue Jira (việc kỹ thuật / nội bộ)
- E2E staff route list split into its own module; live 07e2bbe2, fence unchanged (3 roles refused 403) — không gắn issue Jira (việc kỹ thuật / nội bộ)
- Open-ended price no longer breaks the agency tariff; live 178100eb, 12/12 rehearsal tours sellable, unfiltered tariff 200, no exception in the log — không gắn issue Jira (việc kỹ thuật / nội bộ)
