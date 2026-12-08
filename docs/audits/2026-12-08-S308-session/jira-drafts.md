# S308 — Jira drafts (08/12/2026) — CHƯA ĐĂNG, chờ tech lead duyệt

Soạn bởi subagent. Đọc Jira lúc ~17:30 ICT 08/12: PR-34, PR-35 chưa có comment nào; comment mới nhất của PR-33, PR-25,
PR-26, PR-24, PR-22 (07/12 hoặc 06/12) và PR-20 kỳ 8 (07/12) đã đọc, các nháp dưới đây không lặp lại nội dung đó.
Khi đăng: thay `@thule` bằng mention `[~accountid:70121:5793bdd5-44b1-4623-97d4-43c35d440869]` (post_comment.py, REST v2).

Không có nháp cho: PR-25 (việc Booking hôm nay là phía B2B, gom vào PR-33 cho khỏi lặp), PR-24 (TripPlanner hôm nay
chỉ có việc kỹ thuật), PR-20 (báo cáo tuần kỳ 8 đã đăng 07/12; kỳ 9 vào 14/12), PR-27 (kỹ thuật, tech lead tự quyết).

Cập nhật 19:20: bằng chứng trình duyệt lấy từ `.tmp-session/S308/live-ui/report.md` (5/5 PASS). PR-34 vẫn chưa kiểm một e-mail thật (Reply-To) → đề xuất hoãn PR-34 tới khi kiểm, hoặc đăng với câu "đã cấu hình".

Đã bỏ vì chưa live/chưa đo: đọc chi phí nhanh hơn (CIS #1844 live nhưng chưa đo); trang Today (CIS #1850, Booking #442 chưa merge). Đã bỏ vì là lỗi tự xử lý xong (luật 7): Review Queue trả 422 cho bộ lọc lạ (CIS #1839).

---

## 1. PR-35 — Meeting with Nghiep on Dec 4th (trả lời 5 mục)

**Why:** chị Thư ghi 5 mục của buổi họp 04/12 (07/12), chưa có trả lời; mục 1 và 3 đã ship hôm nay, mục 2 là bản so
sánh CRM (memo root #1185), mục 4 đã xong 05/12, mục 5 ghi nhận để sau.

```
@thule Dạ chị, em trả lời 5 mục của buổi họp 04/12 (đã làm trên Dev):

1. Không còn điều kiện số khách tối thiểu. Đại lý báo giá được cho 1 khách: hệ thống lấy giá theo mức đoàn nhỏ nhất mà DMC có và ghi chú để nhân viên bàn B2B xem lại; trong CRM, dòng tour AA không còn ghi số khách tối thiểu. Diễn tập trọn vòng chiều 08/12 dùng một trip 1 khách, đạt hết các bước (chi tiết PR-33).
2. CRM tự làm hay dùng Salesforce / HubSpot: em đã so sánh kỹ ba cách và đề xuất giữ CRM tự làm như đã chốt ngày 04/12.
   - Cách đại lý báo giá, giữ chỗ 48 giờ, đặt cọc và trả phần còn lại là cách làm riêng của AA. Hai bên kia không có sẵn, phải làm lại từ đầu mất khoảng 2–4 tháng, trong khi bản của mình đã chạy được.
   - Chi phí: với 50 đại lý, mỗi đại lý 3 người, Salesforce khoảng 47.000–50.000 USD/năm, HubSpot từ 164.000 USD/năm theo giá công bố. Bản tự làm chủ yếu tốn tiền máy chủ, ước vài nghìn USD/năm, nên vẫn miễn phí cho đại lý được.
   - Thông tin khách của đại lý chỉ đại lý xem được, AA không xem được. Trên Salesforce hay HubSpot, người quản trị phía AA về nguyên tắc xem được hết, nên khó giữ lời hứa này với đại lý.
   - Đại lý nào đang dùng Salesforce hoặc HubSpot và muốn giữ, mình làm thêm phần chuyển dữ liệu sang hệ của họ, không cần đổi cả hệ thống.
   Bản so sánh chi tiết em lưu lại, chị cần xem thì em gửi.
3. Ảnh theo mã SKU: hệ thống đã ghép thư mục ảnh trên Drive với tour theo mã SKU ở đầu tên thư mục; thư mục còn tên cũ vẫn ghép theo tên tour như trước. Hiện 918 tour đang bán mới có 6 tour có mã SKU, nên để đổi tên thư mục có tác dụng, mỗi tour cần có mã SKU trước (em đề xuất Trang nhập SKU khi đổi tên thư mục của tour đó). Hiện 211 thư mục: 168 đã ghép (theo tên cũ hoặc gán tay), 43 chưa ghép; báo cáo trong Content › Photos cho biết thư mục nào chưa ghép (chi tiết PR-22).
4. Review Queue chỉ hiện những ngày cần sửa, sửa và lưu chồng, không viết lại cả tour: đã làm ngày 05/12 (comment trên PR-22).
5. Điều khoản và luật: em để sau, khi AA có giấy phép từ Dubai.
```

| Câu | Bằng chứng |
|---|---|
| Báo giá 1 khách, ghi chú cho bàn B2B | Booking #435/#438 live (api+admin b8644a53 → 1795c320, 08/12) |
| CRM không ghi số khách tối thiểu | Partner #495/#497 live (web c26f61ae, 08/12) |
| Diễn tập trip 1 khách đạt hết | b2b-e2e run b2b20261208-1, 13:29 ICT 08/12: "lead-trip … 1 traveller(s)", PASS 35/35 |
| Mục 2 (số tiền, 2–4 tháng, quyền xem) | memo root #1185; nháp `docs/audits/2026-12-08-S308-session/aa1388-crm-build-vs-buy/jira-draft.md` (bỏ chữ "ạ" cuối theo memory jira-draft-tone) |
| Ghép ảnh theo SKU + báo cáo đổi tên | CIS #1842/#1843 (mig 528 + code) live trên api 08/12. Đếm live 08/12 (ecsx aa1367_photo_sku_counts): tours active 918, with_sku 6; folders 211, name_starts_with_sku 0, matched_auto 156, by hand 12, unmatched 43 |
| Mục 4 | comment PR-22 ngày 05/12 (id 10761) |

---

## 2. PR-34 — Email forward cho hệ thống CIS (hộp thư theo vai trò)

**Why:** chị Thư giao 07/12 ba địa chỉ (kỹ thuật admin@, đại lý sales@, nhà cung cấp info@); code đã lên Dev ở cả
CIS, Booking, CRM và cấu hình đăng nhập.

```
@thule Dạ chị, e-mail của hệ thống giờ trả lời về đúng hộp thư theo vai trò (Dev, 08/12):

- admin@adventure.asia: e-mail đăng nhập của nhân viên, thư mời và thông báo bảo mật cho nhân viên, cảnh báo vận hành và báo cáo, nhắc hợp đồng nhà cung cấp sắp hết hạn.
- sales@adventure.asia: e-mail gửi đại lý: đăng nhập và thông báo của CRM, nhắc hoá đơn của đại lý, thông báo tour ngừng bán.
- info@adventure.asia: e-mail gửi nhà cung cấp: yêu cầu xác nhận dịch vụ, nhắc trả lời, thông báo rút yêu cầu, đơn đặt dịch vụ.

Địa chỉ gửi đi vẫn là địa chỉ no-reply của hệ thống; người nhận bấm Trả lời thì thư về hộp thư ở trên. Ba địa chỉ này đổi được trong CIS admin, Platform › Settings.
```

| Câu | Bằng chứng |
|---|---|
| E-mail đăng nhập nhân viên → admin@, đại lý → sales@ | Infra #1162 applied (Cognito WORKFORCE / PARTNER reply-to) |
| CIS mail (cảnh báo, báo cáo, mời, bảo mật → admin@; tour ngừng bán → sales@) + setting | CIS #1846 + mig 529/530 applied, api live (health/ready schema 531) |
| Booking mail (nhà cung cấp → info@, nhắc hoá đơn đại lý → sales@, hết hạn hợp đồng → admin@) | Booking #436 live b9a6341f (08/12) |
| CRM mail → sales@ | Partner #498 + crm-096 applied, api/web live 7137c0fc |
| **Chưa có** | chưa thấy một e-mail thật nào được kiểm header Reply-To (checklist AA-1384 còn ⏳). Đề xuất: bấm "remind now" một yêu cầu DMC thử trên bàn B2B, xem Reply-To = info@ rồi mới đăng |

---

## 3. PR-33 — B2B business pipeline (Booking)

**Why:** comment 07/12 (37/37) đã đăng; hôm nay thêm báo giá 1 khách, diễn tập booking còn 20 ngày (hoá đơn trọn gói,
mục "Tiếp theo" của PR-20 kỳ 8) và Inbox của bàn B2B. Gom vào PR-33 thay vì PR-25 để không đăng hai nơi.

```
@thule Quy trình B2B 08/12 (Dev):

- Báo giá cho 1 khách: không còn số khách tối thiểu. Giá lấy theo mức đoàn nhỏ nhất của DMC, nhân viên bàn B2B thấy ghi chú để xem lại.
- Diễn tập booking còn 20 ngày tới ngày đi (chiều 08/12, trip 1 khách, đi 28/12): đạt 35/35 bước kiểm. Booking sát ngày đi nhận một hoá đơn trọn gói duy nhất 5.205,21 USD, phát hành 08/12, hạn 11/12. AA vẫn chỉ trả DMC sau khi đại lý trả đủ: lệnh chi bị từ chối khi đại lý chưa trả phần còn lại.
- Bàn B2B có trang Inbox: một danh sách các hồ sơ đại lý đang chờ AA làm bước tiếp theo (đại lý xin báo giá, DMC đã trả lời, giá đổi, đại lý xác nhận, đã nhận tiền, giữ chỗ sắp hết hạn). Hồ sơ chờ lâu nhất lên đầu; mỗi dòng ghi đại lý, mã hồ sơ, việc cần làm, hạn và link mở thẳng. Mốc "sắp hết hạn" chỉnh trong Pricing › Policy.
- Dòng dịch vụ "on request" đã qua ngày sử dụng được đánh dấu, bấm Accept thì hệ thống cảnh báo. Danh sách booking của đại lý chuyển sang trang riêng "Agency bookings".
- Voucher cho khách: chỉ ghi nơi cung cấp dịch vụ (khách sạn, điểm đón, giờ), không ghi tên DMC; đại lý chỉ nhận voucher khi booking đã xác nhận và đã trả đủ, mặc định 7 ngày trước ngày đi (chỉnh trong Pricing › Policy).
- Trang Today cho chị trong Booking: mở Booking là thấy ngay "Chỉ chị quyết" (duyệt chi, điều khoản, nội dung tour chờ duyệt), tiền của các trip đi trong tháng (doanh thu, chi phí, lợi nhuận), phễu B2B, số tour bán được theo nước và các đại lý thử nghiệm.
```

| Câu | Bằng chứng |
|---|---|
| Báo giá 1 khách | Booking #435/#438 live; diễn tập trip 1 khách: quote 2.337,67 + 2.400,00 USD |
| Diễn tập 35/35, hoá đơn AAT-2026-000014 trọn gói 5.205,21 USD, phát hành 08/12, hạn 11/12, đi 28/12; chặn chi | `.tmp-session/S308/b2b-e2e-days20.log` (run b2b20261208-1, report 2026-12-08T06-29-36Z = 13:29 ICT): full-invoice, payout-gate 409 agency_balance_unpaid |
| Voucher: chỉ nơi dịch vụ, phát khi trả đủ, 7 ngày trước | Booking #437 (bk-090 applied) + #438 live 1795c320; hợp đồng booking.b2b.v1 1.22 (root #1191) |
| Today của chủ doanh nghiệp | Booking #442 live (api+admin 77292731); kiểm trình duyệt PASS (live-ui-2 mục 3, ảnh 03-booking-owner-preview-today-*.png): Only you decide, Money this month, funnel 410/156/9. Lỗi tràn ngang ở 390 px đã sửa (PR fix money tiles) |
| Inbox, đã qua ngày sử dụng, Agency bookings | Booking #439 live api+admin 63404a31 (08/12), mốc policy bk-091 applied, health/ready bk-091. Kiểm trình duyệt PASS (live-ui 1a/1b, ảnh 01-booking-b2b-desk-inbox-desktop.png, 02-booking-agency-bookings-desktop.png) |

---

## 4. PR-26 — CRM cho đại lý

**Why:** comment 07/12 (điện thoại, giữ giá) đã đăng; hôm nay thêm ngưỡng chỉnh được trong admin (đúng hướng "giá trị
chính sách chỉnh được") và đổi mật khẩu có xác nhận lại.

```
@thule CRM 08/12 (Dev):

- Các ngưỡng, chỉ tiêu, khoảng thời gian và giới hạn của CRM (19 giá trị trước đây cố định trong chương trình) giờ chỉnh được trong CIS admin, Platform › Settings, tab CRM; mỗi giá trị có tên và đơn vị. Giá trị ban đầu giữ như cũ nên đại lý không thấy gì thay đổi.
- Thành viên đại lý tự đổi mật khẩu trong CRM: trước khi đổi phải đăng nhập lại để xác nhận đúng người; mật khẩu quá phổ biến bị từ chối.
- Dòng tour AA trong đề xuất không còn ghi số khách tối thiểu (mục 1 của buổi họp 04/12).
- Giờ hết hạn giữ chỗ hiện theo múi giờ của đại lý (kèm tên múi giờ); điều khoản thanh toán của DMC thêm nhanh ghi rõ "AA default".
```

| Câu | Bằng chứng |
|---|---|
| 19 ngưỡng thành cài đặt, tab CRM có tên + đơn vị | Partner #500 + crm-097 applied, api/web live 7137c0fc; CIS #1841 live. Kiểm trình duyệt PASS: 19 giá trị trong 5 nhóm, có tên + đơn vị (live-ui 2, ảnh 03-*.png) |
| Đổi mật khẩu có xác nhận lại, chặn mật khẩu phổ biến | Partner #496 live 2d69599a + Infra #1164 applied. Kiểm trình duyệt PASS: "Confirm it's you" → đăng nhập lại với prompt=login (live-ui 5, ảnh 07-*.png) |
| Không ghi số khách tối thiểu | Partner #495/#497 live |
| Giờ giữ chỗ theo múi giờ đại lý, "AA default" | Partner #497 live 58897613 (08/12) |

---

## 5. PR-22 — CIS nội dung & pipeline

**Why:** chi tiết cho mục 3 của PR-35 (ảnh theo SKU) + file nhập ảnh mới; e-mail theo vai trò chỉ một dòng trỏ PR-34.

```
@thule CIS 08/12 (Dev):

- Ảnh tour ghép theo mã SKU: khi đồng bộ ảnh từ Drive, thư mục có tên bắt đầu bằng mã SKU của tour được ghép đúng tour đó; mã SKU mà hai tour đang bán dùng chung thì không ghép. Trong lúc đổi tên, thư mục tên cũ vẫn được ghép theo tên tour (tắt trong cài đặt khi đổi tên xong). Báo cáo đổi tên liệt kê thư mục ghép theo SKU, theo tên, ghép tay, chưa ghép, và tour đang bán chưa có SKU.
- Content › Photos › Import sheet: tải file Excel điền sẵn cho từng nước, ghi ảnh bìa của nước, ảnh bìa tour và ảnh trong bài (thứ tự, chú thích, địa điểm, nguồn, tác giả, giấy phép, hạn dùng, có người nhận ra được hay không). Bấm kiểm tra là chạy thử, chưa ghi gì; còn dòng lỗi thì không nhập được; nhập lại lần hai không tạo trùng.
- E-mail của hệ thống trả lời về admin@ / sales@ / info@ theo vai trò (chi tiết PR-34).
- Trang Today trong CIS: đăng nhập là thấy một danh sách việc cần làm theo vai trò (Review Queue, bản nháp, tour đang bán chưa có ảnh bìa…), việc trễ hạn lên đầu, bấm là mở đúng trang.
- Đã có vai trò mới "Content + B2B desk" cho Trang: mở được Photos, Place cards, Places (chỉ xem) và bàn B2B, không thấy hoá đơn hay tài khoản ngân hàng của nhà cung cấp; nội dung tour Trang sửa vẫn chờ chị duyệt mới lên. Em xem thử vai trò này xong rồi mới gán cho tài khoản Trang.
```

| Câu | Bằng chứng |
|---|---|
| Ghép theo SKU, chặn SKU trùng, ghép theo tên khi đang đổi tên, báo cáo | CIS #1843 (code) + mig 528 live (PR body). Đếm live 08/12 (ecsx aa1367_photo_sku_counts): 918 tour active, 6 có SKU; 211 thư mục, 168 đã ghép, 43 chưa ghép; trang Import sheet hiện "912 active tours have no SKU" (live-ui 3). Chưa có lượt đồng bộ thật theo tên SKU (chưa thư mục nào đổi tên) |
| Import sheet | CIS #1843 live. Kiểm trình duyệt PASS: bảng theo nước, nút tải mẫu + chạy thử (live-ui 3, ảnh 05-*.png); chưa nhập file thật |
| Dòng e-mail | như PR-34 |
| Today CIS | CIS #1850 + #1858 live 9c37ecd6; kiểm trình duyệt PASS (live-ui-2 mục 1, 7 dòng, /admin/my-work chuyển sang /admin/today) |
| Vai trò nội dung | CIS #1853/#1852 + 532 live; kiểm trình duyệt PASS bằng tài khoản vai content (live-ui-2 mục 2); duyệt 2 người cho nội dung tour |

---

## 6. KAN-96 — AA-app platforms (chị Thư tạo 12:31, link Booking ghi nhầm)

**Why:** ghi chú link của chị: dòng booking đang trỏ về trang đăng nhập CIS; bổ sung link đúng và hai app còn thiếu.

```
@thule Dạ chị, em bổ sung link các app (bản Dev):

- AA CIS (nội dung, tour): https://aa-cis.lumiguides.it.com/login
- Booking (giá, NCC, bàn B2B, hoá đơn): https://booking.lumiguides.it.com
- CRM cho đại lý + Content studio: https://portal.lumiguides.it.com
- TripPlanner (khách lên lịch trình trên bản đồ): https://tripplanner.lumiguides.it.com
- Trang giới thiệu bán hàng: https://partners.lumiguides.it.com/
```

| Câu | Bằng chứng |
|---|---|
| Hosts | Booking admin /api/healthz 200 (booking.lumiguides.it.com), CRM web /healthz 200 (portal.), TripPlanner /api/health 200, CIS admin live |

---

## Ghi chú cho tech lead (không đăng)

- KAN-96 "AA-app platforms" (chị Thư tạo 12:31 ICT 08/12) ghi link Booking là `aa-cis.lumiguides.it.com/login` (trùng
  link CIS); Booking admin thật là `booking.lumiguides.it.com`. KAN-95 trống. Anh xem có muốn nhắn chị sửa không
  (Jira KAN là bảng của đội, không thuộc nháp tiến độ).
- Các câu có đánh dấu **Chưa có / Chưa kiểm** ở trên: nên kiểm live (hoặc bỏ câu) trước khi đăng, theo luật "chỉ báo
  đúng kênh đã thử thật".

## Kết quả đăng (08/12 ~20:30 ICT, tech lead duyệt: đăng 4, hoãn PR-34, bỏ KAN-96)
- PR-35: https://adventure-asia.atlassian.net/browse/PR-35?focusedCommentId=10802 (mục 3 viết lại: phần hệ thống xong, dữ liệu SKU chưa có — 6/918 tour có SKU, 0/211 thư mục đổi tên, CON-42)
- PR-33: https://adventure-asia.atlassian.net/browse/PR-33?focusedCommentId=10803 (2 ảnh: Inbox, Today chủ doanh nghiệp)
- PR-26: https://adventure-asia.atlassian.net/browse/PR-26?focusedCommentId=10804 (1 ảnh: Settings tab CRM)
- PR-22: https://adventure-asia.atlassian.net/browse/PR-22?focusedCommentId=10805 (2 ảnh: Import sheet, Today CIS; bỏ dòng e-mail)
- PR-34: chưa đăng — chờ kiểm một e-mail thật có Reply-To.
- KAN-96: https://adventure-asia.atlassian.net/browse/KAN-96?focusedCommentId=10806 (tech lead duyệt lại ~20:35)
