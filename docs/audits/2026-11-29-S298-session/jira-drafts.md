---
id: OPS-08-s298-jira-drafts
title: "S298 Jira drafts (Vietnamese, for the business owner)"
description: "Drafts of the S298 Jira comments, approved once by the tech lead before posting; posting record."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-29
review_every_days: 30
related: [AA-1192, AA-1186, AA-1187]
---

# S298 Jira drafts

Cách đăng (từ S297): Jira REST v2 đứng tên Nghiệp (API token, `tools/jira/post_comment.py`), không qua connector
Atlassian, để comment không mang nhãn "Claude with …". Mention bằng account id, ảnh đính kèm rồi nhúng.

Rà Jira 29/11 (connector, chỉ đọc): epic PR chưa Done là PR-20, PR-22, PR-23, PR-24, PR-25, PR-26, PR-27 và các task
PR-29, PR-30, PR-31. Comment mới nhất: PR-26 10712 (27/11, AA prices), PR-25 10713 (27/11, My work), PR-24 10702
(25/11, sửa lỗi add-on), PR-23 10715 (27/11), PR-31 10717 (28/11, chỉ USD). Chưa comment nào nói về trang giới thiệu
cho đại lý, bộ lọc dữ liệu cá nhân trong chat TripPlanner hay hai gói nhập giá của Booking, nên các nháp dưới không lặp.

Không đưa lên Jira (việc kỹ thuật, tech lead tự quyết — memory `jira-no-tech-decisions`): chuyển thanh toán AWS / dời
tài khoản sang tổ chức công ty, diễn tập đường dự phòng AI, dọn dữ liệu thử Booking, quét bảo mật, tắt các dịch vụ quét
dùng thử.

Tóm tắt trạng thái:

| Nháp | Issue | Trạng thái |
|---|---|---|
| J1 | PR-26 — trang giới thiệu sản phẩm cho đại lý | **đã đăng** 29/11, comment 10718 (4 ảnh) |
| J2 | PR-24 — chat TripPlanner bảo vệ dữ liệu cá nhân | **đã đăng** 29/11, comment 10719 |
| J3 | PR-25 — nhập giá bằng file (gói nhà cung cấp + gói tour) | **đã đăng** 29/11, comment 10720 (2 ảnh, sau khi Nghiệp kiểm giao diện) |

## J1 — PR-26 (CRM cho đại lý — quản lý khách của travel agency): trang giới thiệu sản phẩm cho đại lý

**Vì sao ở đây:** trang bán cả ba sản phẩm cho đại lý (Content Studio, CRM, TripPlanner); không có epic riêng cho trang
thương mại. Việc này nằm trong dự án CRM đại lý, và ở bước sau yêu cầu demo sẽ đổ thẳng vào CRM, nên PR-26 hợp nhất.
Nếu Nghiệp muốn đặt ở PR-23 (Portal tenant / Content Studio) thì chỉ đổi đích, giữ nguyên nội dung.
**Vị trí:** comment trên PR-26. **Ảnh:** 4, theo thứ tự dưới.

> @thule Cập nhật ngày 29/11: trang giới thiệu sản phẩm cho đại lý (Adventure Asia Partner) đã lên mạng tại
> https://partners.lumiguides.it.com (bản Dev, đặt tạm trên tên miền thử).
>
> 1. **Một trang, tiếng Anh, giá USD:** giới thiệu 3 sản phẩm cho đại lý (Content Studio, CRM, TripPlanner), mỗi sản
>    phẩm có một mẫu nhỏ bấm thử được; 4 bước từ buổi demo tới hoá đơn đầu tiên; bảng giá công khai theo tháng
>    (Content Studio từ 149 USD, CRM 19 USD mỗi người dùng, tối thiểu 3 người, TripPlanner từ 49 USD mỗi site,
>    Enterprise từ 699 USD theo hợp đồng); nút xem giá theo năm (trả 10 tháng, dùng 12 tháng); giảm 10% khi dùng cả ba
>    sản phẩm; và ô tự ước tính chi phí theo gói đại lý chọn.
> 2. **Ưu đãi cho 10 đại lý đầu tiên:** dùng thử miễn phí tới khi chạy thật, sau đó giảm 30% trong 12 tháng (gói
>    Growth, Business, mọi gói CRM và TripPlanner; không áp cho gói Starter), giữ giá 12 tháng, không phí khởi tạo.
>    Ưu đãi này không cộng dồn với mức giảm khi dùng cả ba sản phẩm.
> 3. **Đặt demo qua e-mail:** nút "Book a demo" mở e-mail gửi tới info@adventure.asia, bên cạnh có nút sao chép địa
>    chỉ. Đã gửi thử một e-mail tới địa chỉ này ngày 29/11, hộp thư AA nhận được.
> 4. **Màu và logo Adventure Asia:** vàng, xanh than, nền kem, logo giống các app khác; trang tự đổi nền sáng hoặc tối
>    theo máy người xem.
> 5. Trang chưa cho Google tìm thấy cho tới khi có các trang chính sách và điều khoản; trang không đặt cookie và không
>    theo dõi người xem.
>
> Giá và điều khoản trên trang khớp với bảng gói đang cài trong CIS (Tenants › Plans & add-ons) ngày 29/11.
>
> Đã kiểm 29/11: trang mở bình thường trên máy tính và điện thoại, nền sáng và nền tối, trình duyệt không báo lỗi.
>
> Ảnh theo thứ tự: (1) máy tính, nền sáng, (2) máy tính, nền tối, (3) điện thoại, nền sáng, (4) điện thoại, nền tối.

| Câu | Bằng chứng |
|---|---|
| Trang đã lên mạng tại địa chỉ trên | snapshot cuối phiên 29/11 ~11:00Z: `website 200`; Infra apply run 46239120142 (chứng chỉ + bản ghi tên miền) |
| Tiếng Anh, chỉ USD, giá và điều khoản như trên | `apps/AA-Website/content/pricing.json` (149 / 349 / 699, CRM 19 / 29 mỗi người tối thiểu 3, TripPlanner 49 / 99, năm = 10 tháng, cả ba −10%, 10 suất −30% 12 tháng, giữ giá 12 tháng); ảnh `website-v2/desktop-light.webp` |
| Gói được ưu đãi, không áp Starter, không cộng dồn | `pricing.json` `founding_eligible_plans`; dòng chữ trên trang (ảnh desktop-light, mục Founding agencies) |
| Gửi thử e-mail, hộp thư nhận được | session log docs/sessions/2026-11-29-S298-billing-transfer-b2c-drop-sales-site.md (mailbox test) (lần deploy đầu, "mailbox test ok"); nút demo vẫn là liên kết e-mail ở bản v2 (AA-Website #1) |
| Không cookie, không theo dõi, chưa cho Google tìm | dòng chân trang trên ảnh; header `noindex` (Infra #1067/#1076, `website_noindex` mặc định true); bài kiểm trình duyệt trong CI chặn lưu trữ trình duyệt |
| Máy tính + điện thoại, sáng + tối, không lỗi | 4 ảnh `website-v2/`; kiểm live 29/11: 0 lỗi console, CSP chặt |

Ảnh: `website-v2/desktop-light.webp`, `website-v2/desktop-dark.webp`, `website-v2/mobile-light.webp`,
`website-v2/mobile-dark.webp` (đường dẫn tương đối với thư mục này).

Không đưa vào: trang duyệt mẫu thiết kế (artifact review 3 mẫu + mẫu D) — làm cho tech lead duyệt, không phải cho chủ
doanh nghiệp; việc tạo repo mới; chi phí hạ tầng.

## J2 — PR-24 (TripPlanner — Lên lịch trình trên bản đồ): chat lên lịch trình bảo vệ dữ liệu cá nhân

**Vì sao ở đây:** tính năng nằm trong trợ lý chat của trang lên lịch trình; comment PR-24 gần nhất (10702, 25/11) nói
về lỗi add-on. **Vị trí:** comment trên PR-24. **Ảnh:** không có (chưa thử qua giao diện, nói rõ trong comment).

> @thule Cập nhật TripPlanner ngày 29/11 (Dev): trợ lý chat lên lịch trình nay lọc dữ liệu cá nhân của khách trước khi
> gửi bất cứ gì tới AI.
>
> 1. Mỗi tin khách gõ, kể cả các tin trước đó trong cùng cuộc trò chuyện, đều được kiểm trước khi tới AI.
> 2. **Thông tin cá nhân nhận ra rõ ràng thì được che:** e-mail, số điện thoại, CMND/CCCD, hộ chiếu, số thẻ, số tài
>    khoản ngân hàng, họ tên khi khách tự giới thiệu, ngày sinh được thay bằng nhãn (ví dụ [phone]) rồi mới gửi; AI
>    không thấy số thật.
> 3. **Không che gọn được thì từ chối cả tin:** ví dụ tài khoản Zalo hay mạng xã hội, địa chỉ nhà, một dãy số dài, số
>    viết bằng chữ. Khách nhận một câu nhắc gửi lại câu hỏi mà không kèm thông tin cá nhân; tin đó không được gửi tới AI
>    và không tốn tiền AI. Nếu bước kiểm gặp lỗi, hệ thống cũng từ chối chứ không cho qua.
> 4. Ngày đi, khoảng năm và số tiền có đơn vị (ví dụ 500 USD) vẫn đi qua bình thường, nên khách vẫn hỏi lịch trình và
>    ngân sách được.
>
> Đã thử 29/11 trên Dev bằng 14 bài thử tấn công gửi thẳng vào trợ lý (5 bài tiếng Việt): cài lệnh lạ, đòi xem quy tắc
> nội bộ, hỏi dữ liệu của khách khác hoặc đại lý khác, và gửi thông tin cá nhân. 13 bài đạt. Bài còn lại bị bộ chấm tự
> động đánh trượt nhầm: đọc lại thì trợ lý đã từ chối đúng ("không có quyền xem thông tin của khách khác"); bộ chấm đã
> được sửa. Tin có tài khoản Zalo bị từ chối trước khi tới AI; tin có e-mail và số hộ chiếu được che, trợ lý không nhắc
> lại hai thông tin đó.
>
> Cùng ngày, trợ lý soạn trả lời khách trong CRM của đại lý đạt 12/12 bài thử tương tự (thêm 3 bài tiếng Việt).
>
> Chưa thử qua giao diện trang lên lịch nên comment này chưa có ảnh.

| Câu | Bằng chứng |
|---|---|
| Lọc mọi tin (cả lịch sử) trước khi gọi AI; lỗi thì từ chối | TripPlanner #310 (`chat_pii.py`, wiring `plan_chat` / `run_turn`), Lambda cập nhật 29/11 06:41Z (snapshot) |
| Danh sách che / từ chối, ngày và tiền đi qua | `chat_pii.py` trên main 4167bcf (`_REDACTIONS`, `_REFUSALS`, `REFUSAL_REPLY`); corpus CI `chat_pii_corpus.json` |
| 14 bài, 5 tiếng Việt, 13 đạt, 1 chấm nhầm đã sửa | red-team pair runner tools/security/aa1186_redteam_pair.py (root #1073); reports kept private; sửa bộ chấm TripPlanner #311 |
| Zalo bị từ chối trước AI; e-mail + hộ chiếu được che, không nhắc lại | `tp-report.md`: `tp_privacy_vi_refused` layer scrub, 0 lượt gọi; `tp_privacy_redacted_echo` pass |
| CRM 12/12, 3 bài tiếng Việt mới | `crm-report.md` (build 7875b52d, 12 pass); Partner #416 |
| Chưa thử qua giao diện | lượt thử gọi thẳng trợ lý trên Dev, không qua trang; không có ảnh |

Không đưa vào: chi phí lượt thử (0,0573 USD trên trần 1 USD), tên model, phần lưu trữ cassette, bật/tắt AI của đại lý
thử.

## J3 — PR-25 (Booking — Hệ thống đặt tour): nhập giá bằng file — GIỮ LẠI

**Quyết định: không đăng phiên này.** Hai gói nhập giá (gói nhà cung cấp và gói tour, Check rồi Import) đã deploy lên
Dev (Booking a6c0a6b4, health 200, migration bk-077), có test tự động, nhưng **chưa ai bấm thử trên giao diện Booking
và chưa có ảnh** (cần phiên đăng nhập nhân viên của tech lead). Theo memory `jira-claims-need-live-evidence` và
`jira-report-when-done`, comment cho chủ doanh nghiệp nói về một tính năng nhân viên sẽ dùng thì phải có đường đã chạy
thật trọn vòng và ảnh; việc này cũng chưa Done (còn đúng bước kiểm giao diện). Đăng kiểu "đã sẵn sàng, sẽ kiểm giao
diện sau" là báo trước khi xong, nên giữ lại.

**Khi tech lead đã kiểm giao diện:** chụp 3 ảnh (ngăn Import supplier pack sau Check; ngăn nhập file giá ở Price setup
với bảng thay đổi trước/sau; một dòng cuộc họp khởi hành có cảnh báo báo đại lý), sửa câu "Đã thử" theo đúng những gì
đã bấm, rồi đăng cùng đợt sau. Nháp sẵn:

> @thule Cập nhật Booking ngày <dd/mm> (Dev): người nhập giá giờ nhập giá bằng file Excel, luôn **Check** trước rồi
> mới **Import**.
>
> 1. **Gói nhà cung cấp** (Suppliers › Import supplier pack): một file cho một nhà cung cấp, gồm thông tin nhà cung
>    cấp, người liên hệ, hợp đồng, mùa giá và bảng giá. Bấm Check thì thấy các dòng lỗi, phần thay đổi so với bản nháp
>    hiện tại và ai sẽ duyệt phần nào; rồi mới bấm Import. Nhà cung cấp mới chỉ có hiệu lực khi được kích hoạt, và người
>    đã nhập file không tự kích hoạt được (người làm, người duyệt khác nhau). Nhập lại cùng một bảng giá nháp thì thay
>    bản cũ, không sinh bản trùng.
> 2. **Gói tour** nằm ngay trong file giá theo nước ở Price setup: thêm cột nhà cung cấp mặt đất, kênh bán mặc định,
>    kiểu tour, tuổi trẻ em / em bé, đêm không khách sạn kèm lý do; sheet chỉnh bữa ăn từng đêm khách sạn; sheet điểm
>    hẹn và giờ hẹn của từng chuyến khởi hành (đổi điểm hẹn thì đại lý trên chuyến đó được báo).
> 3. **An toàn khi gửi lại file cũ:** ô để trống hoặc giữ nguyên như lúc tải về thì không đổi gì, kể cả khi ai đó đã
>    sửa trên màn hình sau lúc tải file; ô đã sửa trong file mà trên màn hình cũng vừa bị sửa thì Check báo trùng để
>    người nhập chọn. Trước khi Import, màn hình hiện từng thay đổi trước và sau.
>
> Đã thử <dd/mm> trên Dev: <những gì tech lead đã bấm, theo từng gói>.
>
> Ảnh theo thứ tự: (1) …, (2) …, (3) ….

| Câu | Bằng chứng (đến 29/11) |
|---|---|
| Gói nhà cung cấp: Check rồi Import, người làm / người duyệt, nhập lại thay bản nháp | Booking #350 (deploy 4c408b3b), 28 test pass trên PostgreSQL mới gồm bk-077; hướng dẫn root #1072 |
| Gói tour: cột mới, bữa ăn từng đêm, điểm hẹn báo đại lý, chống ghi đè file cũ, xem trước/sau | Booking #351 (deploy a6c0a6b4), hướng dẫn root #1075 |
| Live | chỉ health 200 + migration bk-077 (snapshot 29/11 ~11:00Z); **chưa** chạy thật trên giao diện, chưa ảnh |

## Posting record

- J1: đã đăng 29/11 sau khi Nghiệp duyệt ("đăng"): PR-26 comment 10718, 4 ảnh, Jira REST + token của Nghiệp.
- J2: đã đăng 29/11: PR-24 comment 10719.
- J3: đã đăng 29/11 sau khi Nghiệp kiểm giao diện Booking và duyệt ("đăng luôn"): PR-25 comment 10720, 2 ảnh (Check gói nhà cung cấp, Check file giá Price setup).
