# S306 — nháp Jira (chờ tech lead duyệt)

Số liệu lấy trên Dev ngày 06/12/2026. Mỗi comment tag chị Thư bằng mention node khi đăng. Trạng thái: **đã đăng 06/12/2026 ~21:30 ICT** (tech lead duyệt, đăng qua REST đứng tên tech lead, `tools/jira/post_comment.py`): PR-33 comment 10793, PR-24 comment 10794, PR-26 comment 10795, PR-22 comment 10796.

Sửa so với nháp khi đăng (sau khi kiểm lại số liệu trên Dev): PR-33 lấy lượt chạy cuối b2b20261206-5 (29/31 bước, kể tên 2 bước chưa đạt, thêm câu thông báo giá mới trên trang soạn đề xuất, ảnh 2 = trang soạn đề xuất; bỏ số hoá đơn vì hoá đơn lượt thử đã huỷ khi dọn dẹp); tự rút yêu cầu: chỉ Lost và huỷ booking là đã thử thật (run -2 Lost, run -3/-4/-5 huỷ), rút đề xuất và hết hạn giữ chỗ ghi "đã có, chưa thử thật" (PR-33 và PR-26); PR-22 thêm tỷ lệ 2/8 so với 3/8. Số đã kiểm lại 06/12 ~21:00 ICT: Nepal 82 tour (1440 và 390), My work "162 of 845 live tours have a cover", eval tuần s1 inconclusive 2/3, t2 và t9_blog non_inferior 3/3, CRM E2E Dev run 47622289364 success, A/B 3/8 vs 2/8 và 0,0538 vs 0,0141 USD.

---

## 1. PR-33 — Quy trình B2B (nối tiếp comment 05/12)

Vì sao: comment 05/12 hẹn thử trọn vòng mục 6 (đổi giá) và mục 8 (hoá đơn) trong buổi diễn tập; hôm nay đã chạy.

> @thule Quy trình B2B, diễn tập trọn vòng trên Dev ngày 06/12 (đại lý thử, hai DMC thử, không có khách thật).
>
> **Diễn tập (đạt 27/29 bước kiểm).** Đại lý báo giá 2 tour AA: một tour giá theo hợp đồng DMC, một tour định giá tay. Gửi đề xuất cho khách, khách bấm giữ chỗ. Hệ thống gửi đúng **một yêu cầu cho mỗi DMC**, không có tên, e-mail hay số điện thoại của khách. Nhân viên ghi câu trả lời của DMC: một DMC xác nhận, một DMC xác nhận với giá net mới cao hơn 20 % (1.800 → 2.160 USD). Giá của đại lý tự cập nhật **4.737,67 → 5.205,21 USD**, giữ đúng tỷ lệ của AA, và đại lý nhận thông báo ở chuông. Khách chấp nhận, đại lý ghi cọc 1.776,90 USD, trip chuyển sang đã đặt. Booking phát hành **hoá đơn cọc ngay trong ngày** (AAT-2026-000007, hạn 10/12, theo điều khoản mặc định của AA).
>
> **Mới: hết giữ chỗ thì tự rút yêu cầu gửi DMC (đã chạy).** Khi đại lý rút đề xuất, chuyển trip sang Lost, giữ chỗ hết hạn hoặc huỷ booking, các yêu cầu gửi DMC liên quan tự rút và ngừng nhắc. DMC chỉ nhận e-mail "đã rút" nếu trước đó đã nhận yêu cầu. Diễn tập đã kiểm: dọn dẹp xong thì 2 yêu cầu của lượt thử đều ghi "rút do hết giữ chỗ".
>
> **Mới: điều khoản riêng cho từng hợp đồng DMC (đã có trong hệ thống, đã đọc thử trên Dev).** Mỗi hợp đồng DMC đặt được 5 điều khoản: giờ phải trả lời, tự chấp nhận khi DMC xác nhận đủ, thời gian giữ giá, số ngày báo trước phụ thu, ngưỡng huỷ khi có phụ thu. Để trống thì theo mặc định ở Pricing › Policy. Nhân viên sửa trong hợp đồng (bản nháp); hệ thống cảnh báo khi điều khoản của DMC kém hơn điều khoản AA cam kết với đại lý. Chưa thử sửa trên một hợp đồng thật.
>
> **Chưa thử thật:** AA chỉ trả DMC sau khi đại lý đã trả (sẽ đưa vào diễn tập); hoá đơn một lần cho booking sát ngày đi (dưới 30 ngày).
>
> Ảnh: (1) hoá đơn cọc của booking diễn tập.

| Câu | Bằng chứng |
|---|---|
| 27/29 bước kiểm | `tools/uat/work/b2b-e2e/2026-12-06T10-43-46-960Z/report.json` (run b2b20261206-3) |
| một yêu cầu mỗi DMC, không thông tin khách | check `requests-one-per-dmc`, `requests-no-identity` (+ sau xác nhận) |
| net 1.800 → 2.160, giá 4.737,67 → 5.205,21 | check `answers`, `final-quote` |
| chuông | check `notice-bell` |
| cọc 1.776,90, hoá đơn AAT-2026-000007 hạn 10/12 | check `deposit`, `deposit-invoice`; ảnh `03-booking-deposit-invoice.png` |
| tự rút yêu cầu | check `cleanup-requests` "withdrawn by the hold end" (run -2, -3); Booking #422/#423, Partner #485 |
| điều khoản theo hợp đồng | `GET /booking/contracts/{id}/commercial-rules` 200 (06/12 15:55 ICT) |

---

## 2. PR-24 — TripPlanner

> @thule TripPlanner 06/12 (Dev):
>
> - **Trang quốc gia hiện đủ tour.** Ví dụ Nepal: đủ 82 tour (trước chỉ 12), có lọc theo độ dài, hoạt động, tháng đi, sắp xếp và chia trang 12 tour.
> - **Chia sẻ là nút chính.** Trên bản demo của AA, nút "Share this trip" là nút chính ở cuối hành trình; trên điện thoại mở tour là vào thẳng phần chuyến đi. Từ trang chủ tới lúc chia sẻ một chuyến: 4 lần bấm trên cả máy tính và điện thoại.
> - **Form gửi đại lý dễ dùng hơn.** Mọi ô có nhãn; gửi thiếu thì hiện "3 answers need a look before sending", từng ô báo lỗi rõ và con trỏ nhảy về ô đầu tiên cần sửa (đọc được bằng trình đọc màn hình).
> - **Nội dung tour sạch hơn.** Danh sách "Included" không còn dòng tiêu đề kiểu "Included:" như một mục. Tour chưa có ảnh riêng thì dùng ảnh một địa điểm trong tour, cố định cho mỗi tour; ảnh của địa điểm ở nước khác thì ghi đúng nước của ảnh.
>
> Ảnh: (1) trang Nepal với bộ lọc, (2) form gửi đại lý khi còn thiếu thông tin.

| Câu | Bằng chứng |
|---|---|
| 82 tour, lọc, chia trang | ảnh `tp-nepal-1440.png` ("82 tours", "Showing 1 to 12 of 82") |
| 4 lần bấm | journey J1 live 1440 + 390: 4 taps (e2e/visual journey.config.ts, 4 passed) |
| form | ảnh `tp-agency-lead-errors.png` (3 aria-invalid, alert) |
| Included sạch | trang Everest Base Camp 15 ngày: mục đầu "All arrival and departure arrangements" |

---

## 3. PR-26 — CRM cho đại lý

> @thule CRM 06/12: sửa lỗi bảng Pipeline không mở được khi đại lý có trên 200 trip (lỗi gặp trên đại lý thử từ 05/12; đại lý thật đông trip cũng sẽ gặp). Bảng giờ mở bình thường, bộ kiểm tự động của CRM trên Dev chạy xanh lại. Ngoài ra, đại lý rút một đề xuất đã gửi hoặc chuyển trip sang Lost thì chỗ AA đang giữ cho đề xuất đó được nhả, nhà cung cấp không còn bị hỏi.

| Câu | Bằng chứng |
|---|---|
| bảng >200 trip | Partner #482; log CRM 270 lỗi `object_ids are ids` trước sửa; E2E Dev run 47622289364 success |
| rút đề xuất / Lost nhả giữ chỗ | Partner #485 + diễn tập B2B cleanup |

---

## 4. PR-22 — CIS nội dung và pipeline

> @thule CIS 06/12:
>
> - **Kiểm chất lượng viết tự động mỗi tuần.** Mỗi thứ Hai hệ thống tự chạy lại vài tour và bài mẫu cố định qua các bộ viết hiện tại, so với mốc đã duyệt, trong một hạn mức chi phí nhỏ mỗi tuần (chỉnh được trong admin). Lượt đầu (06/12): viết tour cho đại lý và viết blog không kém mốc; viết lại tour của AA chưa đủ mẫu để kết luận (2/3).
> - **Thử model viết blog rẻ hơn: chưa dùng.** Thử 8 bài so sánh mù: model rẻ hơn khoảng 4 lần nhưng ít bài đạt "chỉ cần sửa nhẹ" hơn, nên giữ model hiện tại. Lượt thử cho thấy chất lượng blog hiện nay nhờ vòng tự sửa sau bản nháp đầu; bước tiếp theo là cải thiện bản nháp đầu.
> - **My work có ô "tour chưa có ảnh bìa".** Hôm nay 162/845 tour đang bán có ảnh bìa; bấm vào mở trang ảnh.
>
> Ảnh: (1) My work với ô ảnh bìa.

| Câu | Bằng chứng |
|---|---|
| kiểm tuần, kết quả | job golden_weekly_eval 06/12 09:12–09:27Z; t2 + t9_blog non_inferior, s1 inconclusive |
| A/B blog | run 0b4157c26ec3: light 3 vs 2, cost/blog 0.054 vs 0.014; held 8/8, 7/8 |
| 162/845 | ảnh `cis-mywork-cover.png` |

---

Không soạn: PR-27 (hạ tầng: RCP, Prowler, acc1 — việc của tech lead, memory `jira-no-tech-decisions`); PR-20 báo cáo tuần (đến hạn 07/12, OC-007).
