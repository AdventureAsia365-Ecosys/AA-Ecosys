# S305: Jira đã đăng (05/12/2026)

Tech lead duyệt "đăng hết" (~19:4x ICT). Đăng bằng REST v2 với token của tech lead (`tools/jira/post_comment.py`), không qua connector. Trước khi đăng đã kiểm: không issue nào được cập nhật sau 18:30.

| Issue | Nội dung | Ảnh | Comment |
|---|---|---|---|
| PR-33 | Quy trình B2B 03–05/12 (phần 1–8: hỏi NCC trước, giá trọn gói DMC, giá gồm gì, cổng xác nhận, giá cuối theo DMC, đổi giá đại lý tự quyết (chưa thử), không gửi danh tính khách + nhắc 12/20 h, hoá đơn theo booking) | 8 | <https://adventure-asia.atlassian.net/browse/PR-33?focusedCommentId=10760> |
| PR-22 | Review Queue theo ngày, trang toàn màn hình, cưỡi voi, Publish to Master | 3 | <https://adventure-asia.atlassian.net/browse/PR-22?focusedCommentId=10761> |
| PR-26 | CRM New trip (3 lần bấm, ô đồng ý) | 3 | <https://adventure-asia.atlassian.net/browse/PR-26?focusedCommentId=10762> |
| PR-32 | Giá ra mắt (câu 9), câu 3 → PR-27, câu 14 → PR-23 | 1 | <https://adventure-asia.atlassian.net/browse/PR-32?focusedCommentId=10763> |
| PR-20 | 6 app trên Dev, trang thương mại | 0 | <https://adventure-asia.atlassian.net/browse/PR-20?focusedCommentId=10764> |

Nội dung nguyên văn: bản nháp đã duyệt (gồm bảng câu → bằng chứng) ở dưới.

<!-- draft -->

Bằng chứng do workflow `s305-jira-drafts` gom và kiểm chéo (7 agent, 05/12 ~18:50 ICT). Một agent đọc comment Jira mới
nhất, ba agent gom bằng chứng, ba agent soát lại. Từ 03/12 19:14 chưa đăng gì mới. Chị Thư không còn câu hỏi nào chưa trả
lời (PR-33 tạo 02/12 đã được trả lời cùng ngày). Đăng bằng REST với token của tech lead sau khi duyệt, không qua connector.

---

## Nháp A: PR-32 (Duyệt các quyết định trên trang tổng hợp)

Giữ nguyên nháp S304. 05/12 18:48 đã kiểm lại trang bán hàng: vẫn ghi "free at launch", giá tham khảo USD, noindex.
Các dòng Content studio Billing và hoá đơn nháp lấy từ ảnh và lượt kiểm ngày 03–04/12.

> @thule Ba câu trả lời ngày 02/12 đã chạy trên Dev (03/12):
>
> **Câu 9: giá ra mắt, phí gói bằng 0 cho mọi đại lý.** Bảng giá 16/11 giữ làm giá tham khảo, các con số không đổi.
>
> | Chỗ | Đại lý / khách thấy |
> |---|---|
> | Trang bán hàng https://partners.lumiguides.it.com | "Reference prices in USD per month… Plan fees are free at launch." |
> | Content studio › Billing | Gói hiện "$349 / month reference price · free at launch"; bảng liệt kê giá tham khảo từng phần (Growth $349, CRM Core 3 người $57, TripPlanner $49, giảm combo 10 %), dòng "Free at launch − $409.50" (số tiền được miễn), **Monthly total $0** |
> | Hoá đơn phí phần mềm (bản nháp trong Booking) | Tổng 0.00, dòng hoá đơn vẫn ghi giá niêm yết của gói |
>
> Ngày 04/12 đã thử bật thu phí rồi tắt lại (hai người duyệt): khi bật, hoá đơn nháp của đại lý thử ra đúng giá niêm yết 409,50 USD; khi tắt, về 0,00 USD. Không đại lý nào bị chuyển sang quá hạn.
>
> Hạn mức AI theo gói giữ nguyên (ví dụ Growth vẫn 200 lượt viết lại mỗi tháng). Trên Dev hôm nay 22 đại lý được miễn phí gói; tài khoản nội bộ của AA không đổi.
>
> **Câu 3: trang bảo mật có mã QR:** xong, chi tiết ở https://adventure-asia.atlassian.net/browse/PR-27.
>
> **Câu 14: đại lý tự duyệt nội dung AI trước khi lên trang:** xong, chi tiết ở https://adventure-asia.atlassian.net/browse/PR-23.
>
> Ảnh: trang Billing của đại lý thử.

Ảnh: `.tmp-session/S303/evidence2/shots/studio-billing-quote-1440-light.png` → `billing-free-at-launch.png`.

---

## Nháp B: PR-33 (B2B business pipeline for AA)

Nháp S304 (phần 1–4) cộng phần mới của 05/12 (phần 5–8). Gộp thành một comment vì PR-33 chưa có cập nhật nào kể từ kế
hoạch ngày 02/12.

> @thule Quy trình B2B trên Dev, 03–05/12.
>
> **1. Hỏi nhà cung cấp trước khi đại lý báo giá (đã chạy).** Đại lý gửi yêu cầu thì hệ thống tạo ngay một yêu cầu cho mỗi nhà cung cấp; các đêm khách sạn của cùng nhà cung cấp gộp thành một yêu cầu. Nhà cung cấp có 24 giờ để trả lời. Nhân viên AA ghi câu trả lời ở Booking › B2B desk › Supplier requests: Confirm, giá net mới, hoặc Decline. Trong CRM, dòng của đại lý ghi "Waiting for supplier · due <giờ>", rồi "Supplier confirmed" khi nhà cung cấp đồng ý. Đã thử trọn vòng 03/12 với đại lý thử.
>
> **2. Giá trọn gói của DMC cho cả tour (đã chạy).** Một giá cho cả tour, không cần tách từng khách sạn và dịch vụ. Nhập bằng sheet trong file giá; bản nháp không làm đổi giá đang bán, phải có người thứ hai duyệt mới áp dụng. Tour thử (Southern Laos, 5 ngày): net 900 USD mỗi khách, giá bán cho đại lý 1.170 USD mỗi khách. Ngày 04/12 đại lý thử báo giá 2 khách, hệ thống ra đúng net 1.800 USD và gửi đúng một yêu cầu cho DMC.
>
> **3. Đại lý thấy giá tour AA gồm những gì (đã chạy).** Khi một đêm khách sạn đã gồm bữa tối mà ngày đó AA lại tính thêm một bữa tối, Booking và dòng báo giá trong CRM đều hiện cảnh báo "Possible double dinner". Trang AA prices trong CRM ghi ngay dưới tên tour, ví dụ "Includes: 4 nights BB"; nút "What's included" mở danh sách bao gồm / không bao gồm theo mô tả tour của AA.
>
> **4. AA chỉ xác nhận booking khi mọi dòng cần hỏi nhà cung cấp đã được xác nhận (đã chạy).** Booking › B2B desk có tab "Waiting for suppliers". Trang đề xuất gửi khách ghi "AA is confirming availability (not bookable yet)"; khách giữ chỗ được nhưng chưa bấm chấp nhận được cho tới khi nhà cung cấp đồng ý. Đã thử 03/12.
>
> **5. Giá cuối theo giá DMC xác nhận (đã chạy, 05/12).** Khi DMC xác nhận với giá net mới, hệ thống tính lại giá AA cho đại lý với cùng tỷ lệ của AA và áp ngay vào đề xuất của đại lý. Đã thử với đại lý thử và nhà cung cấp thử: net 450 → 540 USD, giá đại lý 584,42 → 701,31 USD. Mới thử chiều giá tăng.
>
> **6. Đổi giá: đại lý tự quyết (đã có trong hệ thống từ 05/12, chưa thử thật).** Bỏ quy tắc "giá tăng quá 8 % thì đại lý được huỷ miễn phí". Khi DMC đổi giá, giá của đại lý tự cập nhật (giữ tỷ lệ của AA), đại lý được báo và tự quyết giữ hay huỷ theo điều khoản của mình. AA không chịu phần chênh. Sẽ thử trọn vòng trong buổi diễn tập B2B tuần sau.
>
> **7. Không gửi thông tin khách cho DMC; tự nhắc DMC (đã chạy).** Yêu cầu gửi DMC không có tên, e-mail, số điện thoại của khách (kiểm bằng test tự động; chưa mở một e-mail thật DMC nhận). Chiều ngược lại, đại lý không thấy tên công ty DMC, giá net hay tỷ lệ của AA (cũng kiểm bằng test). DMC chưa trả lời thì hệ thống nhắc ở giờ 12 và giờ 20, quá 24 giờ thì gắn "quá hạn": đã thử trên Dev với 3 yêu cầu thử, đạt 9/9 bước kiểm. Tour định giá tay cũng gửi một yêu cầu cho DMC vận hành tour: đã có trong hệ thống, chưa thử thật.
>
> **8. Hoá đơn cho từng booking (đã chạy một phần).** Hệ thống tự phát hành hoá đơn còn lại (balance) cho từng booking, ghi điều khoản trên hoá đơn: thử ngày 05/12 ra 3 hoá đơn, điều khoản mặc định của AA (cọc 30 %, phần còn lại trước ngày đi 30 ngày). Chưa thử thật: điều khoản lấy từ hợp đồng của DMC, hoá đơn cọc phát hành ngay khi xác nhận, và quy tắc AA chỉ trả DMC sau khi đại lý đã trả (trả sớm cần người thứ hai duyệt). Các phần này sẽ chạy trong cùng buổi diễn tập.
>
> Ảnh theo thứ tự: (1) Supplier requests trong Booking, (2) dòng "Waiting for supplier" trong CRM, (2b) cùng dòng sau khi nhà cung cấp đồng ý, (3) tour chỉ có giá trọn gói ở trạng thái Ready, (4) "What's included" trong AA prices, (5) tab Waiting for suppliers, (6) trang khách khi AA đang xác nhận, (7) hoá đơn còn lại của một booking.

Câu → bằng chứng (phần mới):

| Câu | Bằng chứng |
|---|---|
| 5: 450 → 540, 584,42 → 701,31 | Linear AA-1359 Done-with-scope (05/12 08:09Z): SR-000009 confirmed at 540.00, final quote applied; CRM `aa-final-quote` 200, b2b_total 701.31 |
| 6: bỏ 8 %, chưa thử | Booking #415 (17:33 ICT) + Partner #480 (17:05 ICT) đã deploy (là tổ tiên của f338b43d / 5cf193c8 đang chạy); không có lượt chạy live sau deploy |
| 7: nhắc 12/20 h, quá hạn | Kết quả chạy trong container `cadence_proof_types.out` 15:23 ICT: ok, 9/9, SR-000032..034 |
| 7: không danh tính / lọc 2 chiều | Test Booking #411, #415 (`test_b2b_data_filter.py`), Partner #480, CI xanh; chỉ là test |
| 8: 3 hoá đơn balance | Linear AA-1361 (10:51Z): job 13:37 ICT phát hành AAT-2026-000004..006; ảnh AA-1361/02 (AAT-2026-000006, 180.00 USD) |
| 8: phần chưa thử | Linear AA-1361 / AA-1362: "live proof pending" |

Ảnh: 1–6 như nháp S304 (`.tmp-session/S303/...`). Ảnh 7: `.tmp-session/S305/evidence/AA-1361/02-per-booking-balance-invoice.png` → `hoa-don-con-lai-theo-booking.png`.
Không đính ảnh AA-1359/AA-1359b vì các ảnh này chụp trước khi bỏ câu huỷ miễn phí và vẫn hiện "may cancel at no charge".

---

## Nháp C: PR-20 (báo cáo nền tảng): trang thương mại là app thứ 6

Đã sửa so với S304: tên nút là "Book a demo"; ba trang có đăng nhập mở ra trang đăng nhập.

> @thule Cập nhật danh sách app đang chạy trên Dev: nền tảng có **6 app**.
>
> | App | Ai dùng | Địa chỉ |
> |---|---|---|
> | CIS admin | Nhân viên AA (nội dung, giá, cài đặt) | https://aa-cis.lumiguides.it.com |
> | Content studio | Đại lý (nội dung AI của đại lý) | https://portal.lumiguides.it.com |
> | CRM | Đại lý (khách, trip, báo giá) | https://portal.lumiguides.it.com |
> | Booking admin | Nhân viên AA (booking, nhà cung cấp, hoá đơn) | https://booking.lumiguides.it.com |
> | TripPlanner | Khách của đại lý (trang tour của đại lý) | https://tripplanner.lumiguides.it.com |
> | Trang thương mại | Đại lý tìm hiểu gói Adventure Asia Partner | https://partners.lumiguides.it.com |
>
> Trang thương mại: chỉ tiếng Anh, giá USD, giá ghi là giá tham khảo và phí gói miễn phí lúc ra mắt (khớp CIS). Trang chưa hiện trên Google cho tới khi chọn pháp nhân ký hợp đồng và luật sư đọc các trang pháp lý. Trang không thu dữ liệu, không có form; nút "Book a demo" mở e-mail tới hộp thư công ty.

Bằng chứng: curl 05/12 18:48–18:54 ICT. TripPlanner và trang thương mại trả 200. CIS admin, portal và Booking admin trả 307
về trang đăng nhập, trang đăng nhập 200. Trang thương mại có noindex (meta + header) và 0 form. Ảnh: không.

---

## Nháp D (mới): PR-22 CIS: Review Queue sửa theo ngày, đăng lên Master bằng một nút

**Vì sao chọn:** buổi họp 04/12 chốt cách duyệt tour mới (chỉ hiện ngày cần sửa, sửa tại chỗ, người sửa xong đăng lên
Master không chạy lại AI). Việc này thuộc CIS nên đăng ở PR-22.

> @thule CIS 05/12: Review Queue đổi cách duyệt tour theo buổi họp 04/12.
>
> - **Kiểm từng ngày, không tốn tiền AI.** Mỗi tour đang chờ duyệt được kiểm theo từng ngày trên bản hiện tại, chữ cần xem được tô đúng chỗ. Không gọi AI. Hôm nay 70 tour chờ duyệt mở được hết, tổng 665 chỗ được tô; 48 tour có ít nhất một ngày cần sửa.
> - **Chỉ hiện ngày cần sửa.** Mở một tour là trang rộng toàn màn hình: ngày gốc của nhà cung cấp bên trái, ô sửa bên phải có chỗ tô, nút chuyển tới chỗ cần xem tiếp theo, thanh bước Sửa → Lưu nháp → Xác nhận → Đăng. Ví dụ tour Bhutan, Nepal và Tibet 22 ngày: "11 days to fix · 13 findings".
> - **Cưỡi voi.** Chữ về cưỡi voi được gắn "cần người xác nhận" cả trong tiêu đề ngày và nội dung. Hệ thống không tự sửa, tour giữ nguyên chờ người duyệt như chính sách.
> - **Đăng lên Master bằng một nút.** Tour do người sửa thì bấm "Publish to Master" là xong. Chỉ kiểm cấu trúc, không chạy lại AI, không cần điểm tối thiểu, và lưu lại bản trước và sau khi sửa. Đã đăng thật một tour Nepal ngày 05/12.
>
> Chưa thử thật trên trang mới: lưu nháp và đăng. Tour Nepal đăng qua màn hình cũ, trước khi trang toàn màn hình lên lúc 16:10. Tour đó còn một chữ thừa ở cuối ngày 4, sẽ gỡ trong tuần.
>
> Ảnh theo thứ tự: (1) tour Nepal mở trong trang mới, (2) tour Thái có chữ cưỡi voi được tô, (3) nút đăng lên Master.

| Câu | Bằng chứng |
|---|---|
| 70 tour, 665 chỗ, 48 tour | `review-ux/findings-counts.json` (lượt sau khi Nepal rời hàng chờ; trước đó 71/71 theo Linear AA-1375) |
| Trang mới, "11 days to fix · 13 findings" | Ảnh `review-ux/nepal-e8a8-1440-light-top.png`; CIS #1825 deploy 16:10 ICT; Linear AA-1376 Done-evidence (chỉ xem, tài khoản thử chỉ đọc) |
| Cưỡi voi | Ảnh `review-ux/thailand-elephant-a242-1440-light-top.png` (tô "Elephant Trek" ở tiêu đề Day 1) |
| Đăng Master, không chạy lại AI | Linear AA-1377 Done-evidence: Master v3 active, human lock, human_attest, revalidate trống, audit draft_saved + published; ảnh `AA-1377/drawer-publish-desktop-light.png` |
| Chữ thừa | Linear AA-1376 ghi chú dữ liệu "gentle" cuối Day 4 |

Ảnh: `.tmp-session/S305/evidence/review-ux/nepal-e8a8-1440-light-top.png` → `review-queue-trang-moi.png`;
`.../review-ux/thailand-elephant-a242-1440-light-top.png` → `review-queue-cuoi-voi.png`;
`.../AA-1377/drawer-publish-desktop-light.png` → `publish-to-master.png`.

---

## Nháp E (mới): PR-26 CRM: thành viên đại lý tạo trip từ CRM

> @thule CRM 05/12: thành viên đại lý tạo trip ngay trong CRM. Ở Pipeline bấm "+ New trip", một khung bên phải mở ra để ghi yêu cầu của khách gọi điện, đến tận nơi, gửi e-mail hay WhatsApp. Trip mở ở giai đoạn Inquiry với đúng nguồn khách đã chọn.
>
> Tạo một trip mất 3 lần bấm: "New trip", tích "The client agreed that we contact them about this trip", rồi "Create trip". Ô đồng ý cố ý để trống vì nó ghi lại lời đồng ý của khách dưới tên người nhập; không tích thì trip không được lưu. Đã thử thật với đại lý thử ngày 05/12, trên máy tính và điện thoại.
>
> Ảnh: (1) khung New trip, (2) thông báo khi chưa tích ô đồng ý, (3) trip vừa tạo.

| Câu | Bằng chứng |
|---|---|
| Tạo trip, Inquiry, nguồn khách | Linear AA-1262 Done-with-scope (05/12 07:13Z): POST /bff/trips 201, Inquiry, "Phone call"; 5 nguồn |
| 3 lần bấm, ô đồng ý | Cùng comment; 422 consent_required khi không tích; ảnh 02 |
| Máy tính + điện thoại | Ảnh 01 (desktop), 04 (mobile) |

Ảnh: `.tmp-session/S305/evidence/AA-1262/01-new-trip-drawer-desktop.png` → `crm-new-trip.png`;
`.../AA-1262/02-new-trip-consent-message-desktop.png` → `crm-new-trip-dong-y.png`;
`.../AA-1262/03-trip-workspace-after-create-desktop.png` → `crm-trip-vua-tao.png`.

---

Đăng theo thứ tự PR-33, PR-22, PR-26, PR-32, PR-20. Trước khi đăng, đọc lại comment mới nhất (comment cuối được kiểm
lúc 05/12 18:50). Ghi link comment vào `docs/audits/2026-12-05-S305-session/jira-drafts.md`.
