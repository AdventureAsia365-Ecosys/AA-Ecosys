---
id: OPS-08-s307-jira-drafts
title: "S307 Jira drafts (Vietnamese, for the business owner)"
description: "Drafts of the S307 weekly platform report (PR-20, period 8) and the 07/12 comments on PR-33, PR-25, PR-26 and PR-24, waiting for the tech lead's approval before posting; posting record."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-07
review_every_days: 30
related: [AA-1355, AA-1361, AA-1362, AA-1379, AA-1380, AA-1381, AA-1382, AA-1386, AA-1201]
---

# S307 Jira drafts

> **NHÁP, CHƯA ĐĂNG.** Chờ tech lead duyệt từng nháp. Khi đăng: `@thule` thành mention thật
> (`[~accountid:70121:5793bdd5-44b1-4623-97d4-43c35d440869]` qua `tools/jira/post_comment.py`), bảng markdown đổi sang
> bảng của Jira, ảnh đính bằng REST.

Đã rà trước khi soạn (07/12, connector Atlassian, chỉ đọc): comment mới nhất của PR-20 (10764 ngày 05/12, 10752 ngày
02/12, 10746 ngày 01/12, kỳ 7 là 10721 ngày 30/11), PR-33 (10793 ngày 06/12), PR-25 (10754 ngày 02/12), PR-26 (10795
ngày 06/12), PR-24 (10794 ngày 06/12), PR-22 (10796 ngày 06/12), PR-23 (10759 ngày 03/12), PR-27 (10758 ngày 03/12),
PR-32 (10763 ngày 05/12). Các nháp 07/12 bên dưới chỉ nói việc mới của 07/12; PR-33 nói lại ngắn hai bước 06/12 chưa
đạt vì nay đã đạt.

Chỗ đánh dấu **[CHỜ: …]** do điều phối điền hoặc xoá trước khi đăng.

Thứ tự: J1 PR-20 · J2 PR-33 · J3 PR-25 · J4 PR-26 · J5 PR-24.

---

## J1 — PR-20 — Báo cáo nền tảng kỳ 8 (01–07/12/2026)

Vì sao: báo cáo tuần đến hạn 07/12 (OC-007). Vị trí: comment trên PR-20.

> @thule Báo cáo nền tảng kỳ 8 (01–07/12/2026). Mọi số đo trên Dev với dữ liệu thử, còn thay đổi; mỗi số ghi ngày đo.
> Chi tiết và ảnh ở các comment trong tuần trên PR-22 đến PR-27, PR-32 và PR-33.
>
> **Ba dòng cố định** (sinh tự động ngày 07/12/2026)
>
> - Cổng go-live: **1/21** dòng đạt; ngày go-live: chưa đặt; ngày dữ liệu pilot: chưa đặt
> - M-PILOT (mở khoá pilot): **2/10** tiêu chí đạt
> - Ngày dự kiến xong: chưa đặt (kế hoạch đầu 05/12/2026)
>
> **Việc chờ người** (31)
>
> | Ai | Việc | Trạng thái | Cần gì |
> |---|---|---|---|
> | Business owner | [Ops] Continuity pack: second key-holder, runbook-only deploy/rollback drill, security tabletop and a second alert channel | In Review | Chủ DN: có mặt ~1 giờ cho tabletop + đăng ký topic |
> | Business owner | [Go-live] One dated go-live gate: checklist with CI guard and the proofs it needs (price coverage, Booking restore drill, load test, edge rate limits) | In Review | Chủ DN: ngày go-live |
> | Business owner | [Booking + Infra] Approval rules for a three-person team, business-owner self-approval, supplier profile and bank-detail controls | In Review | Buổi ~30 phút: mã xác thực trên điện thoại, tự duyệt giá, người duyệt thứ hai |
> | Business owner | [Security] ISMS-lite and AIMS-lite: policy, scope, risk register, SoA, AI impact assessments and a pilot go-live checklist | In Review | Chủ DN: ký ISMS + rủi ro pilot, quyết thời điểm luật sư (chưa nhận tiền / dữ liệu thật trước luật sư) |
> | Business owner | [Pricing] Per-agency commercial control — AA prices in the Content plan, assortment, hand price versions as agency price, owner self-approval | In Review | Buổi ~30 phút: mã xác thực trên điện thoại, tự duyệt giá, người duyệt thứ hai |
> | Business owner | [CRM] Go-real | Backlog | Chủ DN: ngày go-live + đại lý thật đầu tiên |
> | Business owner | [CIS] Content workspace: create and edit tours by hand, tied to an AA supplier, with preview and change review | Todo | Buổi ~30 phút: mã xác thực trên điện thoại, tự duyệt giá, người duyệt thứ hai |
> | Business owner | [CI] Build a UX measurement harness | Backlog | Quyết định: business owner (pilot agency for SUS sessions) |
> | Business owner | [CIS] Review Queue: an assigned reviewer and a due date for held tours | Backlog | Chủ DN: tên nhân viên duyệt (tạm giao tech lead) |
>
> Ngoài ra 22 việc chờ tech lead (quyết định kỹ thuật, tech lead tự xử lý).
>
> **Tóm tắt tuần**
>
> - Quy trình B2B (FIT): chạy trọn vòng trên Dev từ yêu cầu của đại lý tới khi AA trả DMC. Hỏi DMC trước khi báo giá,
>   AA chỉ xác nhận khi mọi DMC đồng ý, giá cuối tính lại từ giá net DMC xác nhận, hoá đơn cọc theo từng booking, AA chỉ
>   trả DMC sau khi đại lý đã trả. Diễn tập sáng 07/12 đạt 37/37 bước kiểm.
> - Giá: giá trọn gói của DMC cho cả tour; từ 07/12 nhập bằng một file Excel cho mỗi DMC, người thứ hai công bố là giá
>   áp dụng ngay. Price setup gộp mọi việc trước khi đại lý mua được tour vào một trang.
> - Nội dung: Review Queue kiểm từng ngày của tour mà không tốn tiền AI, đăng lên Master bằng một nút; hệ thống tự kiểm
>   chất lượng viết mỗi tuần; bài blog cho đại lý đạt mục tiêu hai lượt đo liên tiếp.
> - Cho đại lý: đại lý tự duyệt nội dung AI trước khi lên trang của mình; phí gói bằng 0 lúc ra mắt; tạo trip trong CRM
>   bằng 3 lần bấm; bước đầu dùng CRM trên điện thoại.
> - TripPlanner: trang quốc gia hiện đủ tour, chia sẻ chuyến là nút chính, form gửi đại lý rõ ràng hơn.
> - Nền tảng: 5 app dễ đọc hơn (độ tương phản, cỡ chữ chung); trang Security cho nhân viên tự cài ứng dụng xác thực.
>
> | App | Đã xong trong kỳ | Tiếp theo |
> |---|---|---|
> | CIS (PR-22) | Sửa tour tạo tay đã công bố qua bản nháp chờ duyệt, khách vẫn thấy bản cũ tới khi công bố bản nháp: đã thử trọn vòng với một tour thử; xem trước tour tạo tay trên TripPlanner bằng link 30 phút; thư viện ảnh xếp ảnh gần tour lên trước; Reference prices có nút Accept cho 539 tour có giá gợi ý (01/12). Nghiên cứu tìm kiếm tự làm mới hằng tháng lần đầu, không ai phải bấm: 90 địa điểm, 6 thị trường, 0,30 USD trên trần 5 USD (02/12). Bài blog cho đại lý đạt mục tiêu hai lượt đo liên tiếp: 33 % rồi 42 % bài đạt ngay lần đầu (mục tiêu 30 %), 0/12 bài hứa điều nguồn không có (02/12). Review Queue: kiểm từng ngày trên bản hiện tại, không gọi AI; 70 tour chờ duyệt mở được hết, 665 chỗ cần xem được tô; trang sửa rộng toàn màn hình chỉ hiện ngày cần sửa; "Publish to Master" một nút, đã đăng thật một tour Nepal (05/12). Kiểm chất lượng viết tự động mỗi tuần trong hạn mức chi phí nhỏ; thử model viết blog rẻ hơn: chưa dùng vì ít bài đạt hơn; My work có ô tour chưa có ảnh bìa, 162/845 tour đang bán có ảnh bìa (06/12) | Thử lưu nháp và đăng trên trang Review Queue mới bằng một tour thật; cải thiện bản nháp đầu của bài blog |
> | Content studio (PR-23) | Dashboard ghi hạn mức viết lại theo gói, đại lý không dùng API thì không còn thấy các dòng API; tên nước thay cho mã nước (01/12). Hỏi lại trước các thao tác về tiền, pháp lý, đăng bài, xoá (02/12). Đại lý duyệt nội dung tour do AI viết trước khi lên trang TripPlanner của mình: thử 03/12, tour Galle duyệt 17:47, hiện trên trang của đại lý lúc 18:22, trang của AA giữ bài gốc. Phí gói bằng 0 lúc ra mắt: trang Billing ghi giá tham khảo và "Monthly total $0"; 04/12 thử bật thu phí (hoá đơn nháp 409,50 USD) rồi tắt về 0, hai người duyệt, không đại lý nào bị quá hạn (chi tiết PR-32) | Không có việc mới trong tuần tới |
> | TripPlanner (PR-24) | Ô tìm kiếm trên trang lên lịch báo "No experiences match" khi gõ từ vô nghĩa, mức khớp tối thiểu chỉnh được trong CIS admin (01/12). Tour thử không bao giờ hiện cho khách; "Getting there" tính từ điểm dừng đầu; số ngày gõ tay được; trang của đại lý không còn dấu Adventure Asia (02/12). Trang quốc gia hiện đủ tour (Nepal 82, trước 12) có lọc và chia trang; "Share this trip" là nút chính, 4 lần bấm từ trang chủ tới lúc chia sẻ trên máy tính và điện thoại; form gửi đại lý có nhãn và báo lỗi rõ; danh sách "Included" sạch, ảnh dự phòng cố định cho mỗi tour (06/12). Bản đồ chuyến đi canh khung các điểm dừng phía dưới bảng lọc; trang duyệt tour nhanh hơn (07/12, chi tiết PR-24) | Đo lại tốc độ trang quốc gia trong lần kiểm tuần tới (mục tiêu dưới 0,3 giây) |
> | Booking (PR-25, PR-33) | Chặn một nước cho một đại lý: chặn Thái Lan thì đại lý tìm "Bangkok" 8 → 0, gỡ chặn trở lại đủ; tour chỉ có giá nhập tay báo giá được, 2 khách ra 960 USD (01/12). Price setup gộp Price readiness, thanh bước lọc bảng, cột "Can operate", xử lý dòng "No match" ngay trong ngăn, kiểm 19/19 bước; hỏi lại trước thao tác không quay lại được; bảng giá Bhutan Honeymoon chị gửi đã nhập và công bố, chưa mở bán (02/12). Quy trình B2B (PR-33): hỏi DMC trước khi báo giá, các đêm khách sạn của cùng DMC gộp một yêu cầu (03/12); AA chỉ xác nhận khi mọi dòng DMC đồng ý (03/12); giá trọn gói của DMC cho cả tour, tour Southern Laos báo giá 2 khách ra đúng net 1.800 USD (04/12); giá cuối tính lại từ giá net DMC xác nhận, đổi giá thì đại lý được báo và tự quyết (05/12); mỗi DMC đúng một yêu cầu, không có thông tin khách, tự nhắc DMC ở giờ 12 và 20 (05/12); hết giữ chỗ thì tự rút yêu cầu gửi DMC; điều khoản riêng cho từng hợp đồng DMC; hoá đơn cọc ngay khi khách chấp nhận (06/12). Diễn tập 07/12 đạt 37/37 bước, gồm booking nhà cung cấp cho cả hai tour và chặn trả DMC khi đại lý chưa trả. "DMC package prices": một file Excel cho mỗi DMC, thử với DMC thử 3 tour, 27 giá, 0 lỗi (07/12, chi tiết PR-25) | Thử hoá đơn một lần cho booking còn 20 ngày tới ngày đi; thử trên giao diện form giá gói cho một tour và "Quick add DMC"; bàn B2B có việc tiếp theo cho từng hồ sơ |
> | CRM (PR-26), gồm trang giới thiệu sản phẩm | Thẻ không tải được dữ liệu hiện hộp lỗi có nút Retry, không còn danh sách trống giả; sửa danh sách Agreements khi đại lý có hơn 100 phiên bản (02/12). Trang giới thiệu có đủ Privacy, Terms, Cookies, Security, vẫn ẩn khỏi Google (02/12), ghi giá tham khảo và phí gói miễn phí lúc ra mắt (03/12). Dòng báo giá của đại lý ghi "Waiting for supplier" rồi "Supplier confirmed" (03/12); AA prices ghi tour gồm gì, nút "What's included", cảnh báo "Possible double dinner" (04/12). "+ New trip" trong Pipeline: tạo trip bằng 3 lần bấm, có ô ghi lời đồng ý của khách (05/12). Bảng Pipeline mở được khi đại lý có trên 200 trip; trip chuyển sang Lost thì nhả chỗ AA đang giữ (06/12). Bước đầu dùng CRM trên điện thoại: đo ba việc hay làm, sửa bảng thông báo bị tràn mép, cài CRM lên màn hình chính như một app (bản xem trước, mặc định tắt) (07/12, chi tiết PR-26) | Thử cài CRM lên màn hình chính trên một iPhone thật; thử kết nối lịch bằng tài khoản Google / Microsoft thật |
> | Nền tảng (PR-27) | Cả 5 app dễ đọc hơn: 116 tổ hợp trang × màn hình × nền sáng/tối, chữ khó đọc từ 43 chỗ còn 0; thông báo lỗi khi lưu không tự biến mất (01/12). Trang quản trị CIS, Booking và CRM dùng chung một thang cỡ chữ, chữ nhỏ tối thiểu 12 px (02/12). Trang Security trong CIS admin: mỗi nhân viên tự đổi mật khẩu và tự cài ứng dụng xác thực bằng mã QR; quét bảo mật hằng tháng 7 trang công khai không có lỗi mức cao (03/12). Phát hành hằng tuần cho cả 4 app và kiểm sức khoẻ cơ sở dữ liệu tuần đã làm (07/12) | Kiểm sức khoẻ cơ sở dữ liệu tuần tới |
>
> **Kế hoạch kỳ 7 (01–07/12), kết quả:**
>
> | Việc | Kết quả |
> |---|---|
> | Chuyển tài khoản hạ tầng vào tổ chức AWS của công ty (02/12) | Xong sớm một ngày, tối 01/12. Bộ kiểm sau chuyển ngày 03/12: các app chạy bình thường, không có gì hỏng |
> | Chọn tour cho từng đại lý: thử chặn một nước với một đại lý thử | Xong 01/12: chặn Thái Lan thì đại lý thử không tìm thấy và không thấy giá tour Thái Lan ("Bangkok" 8 → 0); gỡ chặn thì trở lại đủ |
> | Xem trước và sửa tour đã công bố với một tour tạo tay thật | Xong 01/12 với một tour thử có ảnh: bản nháp chờ duyệt, khách thấy bản cũ tới khi công bố bản nháp; link xem trước đủ 6 ảnh. Chưa thử bước người thứ hai duyệt, vì trên Dev đang tắt yêu cầu hai người cho việc công bố |
> | Chốt hoá đơn AWS tháng 11 trên trang Monthly bills, đối chiếu với hoá đơn thật | Một phần. Tháng 11 của 3 tài khoản phụ đã chốt trong hệ thống; tài khoản hạ tầng giữ số ước tính đọc trước ngày chuyển (269,88 USD), vì hoá đơn của nhà phân phối gửi về bộ phận tài chính. Từ tháng 12 số của tài khoản hạ tầng lấy thẳng từ tổ chức AWS của công ty |
> | TripPlanner: xác nhận trên Dev phần đọc dữ liệu trang tour đã nhanh hơn | Đạt: trang tour khoảng 0,12 giây (mục tiêu dưới 0,3 giây). Trang quốc gia vẫn chậm tuần thứ hai (khoảng 0,8 giây); đã sửa 07/12, đo lại tuần tới |
>
> **Nội dung tour** (tuần này không đo lại toàn bộ; các số dưới đây lấy từ các trang trong tuần, ghi ngày đo):
>
> | Mục | Kỳ 7 (30/11) | Kỳ 8 |
> |---|---|---|
> | Tour đang phục vụ | 844 | 845 (06/12) |
> | Tour đang bán có ảnh bìa | — | 162/845 (06/12) |
> | Tour chờ duyệt trong Review Queue | — | 70, trong đó 48 tour có ít nhất một ngày cần sửa (05/12) |
> | Tour cũ đã nối nhà cung cấp | 0/917 | 854/917 (02/12) |
> | Tour đủ điều kiện bán | 3/892 | 2/893 (02/12); sau đó mở bán thêm tour Southern Laos (04/12) và một tour thử dùng cho diễn tập (06/12) |
>
> **Chi phí** (số Dev, chưa ổn định):
>
> | Mục | USD | Ngày đo |
> |---|---|---|
> | AWS tháng 11, tài khoản hạ tầng (ước tính, đọc trước ngày chuyển) | 269,88 | 01/12 |
> | AWS tháng 11, ba tài khoản còn lại (quản lý, AI, AI dự phòng; đã chốt) | 1,31 + 0,34 + 1,24 | 02/12 |
> | Tổng hệ thống tháng 11 (AWS, AI, dữ liệu tìm kiếm; ước tính) | khoảng 335 | 01/12 |
> | AWS tháng 12, tài khoản hạ tầng | khoảng 10 mỗi ngày (01–06/12) | 07/12 |
> | AI theo sổ ghi từng lượt gọi, tuần 01–07/12 (gồm đo lại bài blog, kiểm chất lượng tuần, thử model rẻ hơn) | 9,76 | đo 07/12 ~09:55 |
> | AI theo sổ ghi, cả tháng 11 | 53,38 | đo 07/12 |
> | Nghiên cứu tìm kiếm tự động hằng tháng | 0,30 (trần 5 mỗi tháng) | 02/12 |
>
>
> **Kế hoạch tuần tới (08–14/12):**
>
> | Việc | Cuối tuần muốn có |
> |---|---|
> | Quy trình B2B: phần còn lại phía đại lý (phụ thu, voucher) và hoá đơn một lần cho booking sát ngày đi | Diễn tập trọn vòng có cả booking còn 20 ngày tới ngày đi |
> | Booking: bàn B2B có việc tiếp theo cho từng hồ sơ, gửi yêu cầu nhà cung cấp hàng loạt, hàng chờ hoá đơn đại lý | Nhân viên thấy ngay hồ sơ nào đang chờ gì |
> | Giá trọn gói DMC: thử trên giao diện form một tour và "Quick add DMC" | Nhập giá một tour mới của một DMC mới mà không cần file Excel |
> | CRM và Content studio: danh bạ và hồ sơ khách làm lại; Create và Publish nằm trong My Content | Đại lý thử làm được các việc này trên máy tính và điện thoại |
> | TripPlanner: đo lại tốc độ trang quốc gia | Dưới 0,3 giây trong lần kiểm tuần tới |
>
> **Rủi ro:**
>
> - Giá thật còn ít: Dev mới có vài tour đủ điều kiện bán. Từ 07/12 mỗi DMC nhập giá trọn gói cho mọi tour của mình bằng
>   một file; pilot thật vẫn cần giá DMC thật cho các tour ưu tiên.
> - Tài khoản AWS dự phòng cho AI vẫn bị AWS chặn 7 model. AI chạy đường chính không gián đoạn; diễn tập chuyển sang
>   đường dự phòng cho CIS, TripPlanner và CRM đạt ngày 06/12.
> - Trang quốc gia của TripPlanner chậm hai tuần liền; bản sửa lên Dev 07/12, chưa có số đo sau sửa.
> - Còn chưa thử thật: hoá đơn một lần cho booking sát ngày đi; người thứ hai duyệt bản nháp tour tạo tay; lưu nháp và
>   đăng trên trang Review Queue mới; form giá gói một tour và "Quick add DMC" trên giao diện; CRM cài lên màn hình chính
>   trên iPhone thật; kết nối lịch bằng tài khoản Google / Microsoft thật; bộ che dữ liệu cá nhân qua giao diện trang lên
>   lịch; đăng bài đã làm sạch mã lên Facebook; PDF ký số với chứng thư thật.

**Câu → bằng chứng (chỉ ở bản .md, không đăng)**

| Câu | Bằng chứng |
|---|---|
| Khối ba dòng + Việc chờ người | `python3 tools/linear/plan_sync.py --weekly-report --today 2026-12-07` chạy trong worktree root 07/12, dán nguyên văn |
| CIS 01/12 (bản nháp, xem trước, ảnh gần tour, Accept 539) | Jira PR-22 10739; S300 log (AA-1181, refprice-accept) |
| Nghiên cứu tìm kiếm 90 / 6 / 0,30 trên 5 USD | Jira PR-22 10757; S302 log AA-1122 |
| Blog 33 % rồi 42 %, 0/12 hứa hẹn | S301 log: r6 FPY 0,333, r7 0,417, panel r7 0/12 hứa hẹn, "lần thứ hai liên tiếp"; Jira PR-20 10752 (đã đăng "33 %") |
| Review Queue 70 / 665 / Publish to Master / tour Nepal | Jira PR-22 10761; S305 log AA-1375/1376/1377 |
| Kiểm chất lượng tuần, model rẻ hơn chưa dùng, 162/845 | Jira PR-22 10796; S306 log AA-1281, AA-782, AA-1345 |
| Content studio 01/12, 03/12; phí gói 0, 409,50 | Jira PR-23 10740, 10759; PR-32 10763; S304 log AA-1370 |
| Hỏi lại trước thao tác (CRM + studio) 02/12 | Jira PR-20 10752; S301 log AA-1218 |
| TripPlanner 01/12, 02/12, 06/12 | Jira PR-24 10741; PR-20 10752; PR-24 10794 |
| TripPlanner 07/12 bản đồ + tốc độ | S307 checklist mục A (TP #350, Deploy Web Dev run 47718594187 xanh cả Visual); facts điều phối (live 08:41) |
| Booking 01/12 chặn nước, 960 USD | Jira PR-25 10742 |
| Price setup 19/19, Bhutan, 893 / 2 / 2 | Jira PR-25 10754, PR-20 10752 |
| B2B 03–06/12 | Jira PR-33 10760, 10793; S303–S306 log |
| Diễn tập 07/12 37/37 | `docs/audits/2026-12-07-S307-session/b2b-rehearsal-run1.txt` (rc=0, run b2b20261207-1) |
| CRM 02–06/12 | Jira PR-26 10755, 10762, 10795; PR-33 10760 mục 1, 3 |
| Trang giới thiệu Privacy/Terms, giá tham khảo, miễn phí lúc ra mắt | Jira PR-20 10752, 10764; PR-32 10763 |
| Nền tảng 01–03/12 | Jira PR-27 10744, 10756, 10758 |
| Phát hành tuần + kiểm DB tuần 07/12 | S307 checklist mục A (OC-002, OC-001); `c43-w50/README.md` |
| Chuyển org sớm 1 ngày, kiểm 03/12 không hỏng | S300 log "acc2 vào org công ty, sớm 1 ngày"; S303 log AA-1004 "bộ kiểm sau chuyển org — không có gì hỏng" |
| Chặn Thái Lan, Bangkok 8 → 0 | Jira PR-25 10742; S300 log AA-1189 proof 3 |
| Tour tay: 6 ảnh, người thứ hai chưa thử | S300 log AA-1181 (b) 6 ảnh; Jira S300 J1 note (`two_person_publish: false`) |
| Tháng 11: 269,88 ước tính; 1,31 / 0,34 / 1,24 chốt | `docs/ops/calendar.yaml` OC-100 note (S307); S301 log "Bill tháng 11" |
| Tổng hệ thống T11 ~335 | S300 log "Chi phí (OC-032/031/030/003)" |
| Tháng 12 ~10 USD/ngày (01–06/12) | `docs/ops/calendar.yaml` OC-028 note (S307) |
| Trang tour ~0,12 s, trang quốc gia ~0,8 s tuần 2 | `c43-w50/README.md`: `TOUR_BY_SLUG_SQL` p95 ~115 ms; `COUNTRY_PLACES_SQL` p95 ~795 ms, "missed, second consecutive week" |
| 845 tour đang phục vụ, 162/845 | Jira PR-22 10796 ("162 of 845 live tours have a cover"); S306 log AA-1378 (839/845) — **suy ra**: "live tours" = tour Master đang phục vụ |
| 70 chờ duyệt, 48 có ngày cần sửa | Jira PR-22 10761 |
| 854/917 nối NCC | S301 log; Jira PR-20 10752 |
| 2/893 đủ điều kiện bán; Southern Laos 04/12; tour thử 06/12 | Jira PR-25 10754; S304 log AA-1360; S306 log (Okinawa fixture) |
| AI tuần 9,76 USD; tháng 11 53,38 USD | `shared.llm_call_log` sum(cost_usd), ECS exec read-only 07/12 (01/12 00:00 ICT → now; 2026-11 UTC month) |
| 7 model bị chặn; diễn tập 3 app 06/12 | S306 log AA-1280 (CIS, TripPlanner, CRM drill pass sau Infra #1154) |

---

## J2 — PR-33 — Quy trình B2B (07/12)

Vì sao: comment 06/12 (10793) ghi 29/31, hai bước chưa đạt (cổng chi trả DMC, tìm dòng trên bàn B2B); hôm nay đã đạt
37/37. Vị trí: comment trên PR-33.

> @thule Quy trình B2B, diễn tập lại trọn vòng trên Dev sáng 07/12 (đại lý thử, hai DMC thử, không có khách thật):
> **đạt 37/37 bước kiểm**, gồm cả hai bước chưa đạt hôm 06/12.
>
> - **Chuỗi chính như hôm qua:** đại lý đề xuất 2 tour AA, khách giữ chỗ; mỗi DMC nhận đúng một yêu cầu, không có tên,
>   địa chỉ hay số điện thoại của khách; một DMC xác nhận, một DMC xác nhận với giá net cao hơn 20 %; giá của đại lý tự
>   cập nhật 4.737,67 → 5.205,21 USD, đại lý thấy thông báo ở chuông và trên trang soạn đề xuất; khách chấp nhận, hoá
>   đơn cọc phát hành ngay, AA xác nhận.
> - **Mới: booking nhà cung cấp cho cả hai tour.** Sau khi AA xác nhận, hệ thống tạo booking nhà cung cấp cho cả tour
>   giá theo hợp đồng lẫn tour định giá tay. Trước đây DMC của tour định giá tay không nhận được booking.
> - **Mới: AA chỉ trả DMC sau khi đại lý đã trả (đã chạy).** Hoá đơn của DMC do một người nhập, một người khác duyệt.
>   Lệnh chi bị từ chối vì đại lý chưa trả phần còn lại.
> - **Bàn B2B của nhân viên:** tìm yêu cầu gửi DMC theo mã yêu cầu.
> - **Dọn dữ liệu thử:** rút 21 yêu cầu DMC thử cũ đang báo quá hạn; 7 yêu cầu còn lại giữ nguyên vì còn gắn với giữ
>   chỗ thử đang hiệu lực.
> - [CHỜ: giữ giá 48 giờ sau khi giá đổi + chặn xác nhận khi giá tăng chưa xem — điền sau khi lên Dev]
>
> **Chưa thử thật:** hoá đơn một lần cho booking còn 20 ngày tới ngày đi. Lượt diễn tập cho trường hợp này dừng ở bước
> báo giá vì tour thử chưa có giá cho ngày đó; phần tính hoá đơn đã có test tự động.

| Câu | Bằng chứng |
|---|---|
| 37/37, sáng 07/12 | `b2b-rehearsal-run1.txt` (run b2b20261207-1, rc=0; facts điều phối ~08:40) |
| một yêu cầu mỗi DMC, không danh tính | check `requests-one-per-dmc`, `requests-no-identity`, `requests-no-identity-after-confirm` |
| +20 %, 4.737,67 → 5.205,21, chuông + trang soạn | check `answers`, `final-quote`, `notice-bell`, `notice-builder`, `notice-builder-page` |
| hoá đơn cọc, AA xác nhận | check `deposit-invoice`, `hold-confirmed`, `aa-confirmed-options` |
| booking NCC cả hai tour | check `payout-booking` ("Generate made 2 supplier booking(s)"); facts điều phối ("before it did not") |
| hoá đơn DMC một người nhập, người khác duyệt; chi bị từ chối | check `payout-bill` (maker / checker E2E), `payout-gate` (409 `agency_balance_unpaid`) |
| tìm theo mã trên bàn B2B | check `desk-row` (search SR-000065) |
| 21 rút, 7 giữ | S307 checklist "Dọn dữ liệu thử: 28 quá hạn đều synthetic; 21 rút, 7 còn gắn hold hiệu lực" |
| 20 ngày: dừng ở báo giá | `b2b-rehearsal-run20.txt` (run b2b20261207-2: dừng `422 aa_quote_refused` ở bước tour giá tay) |

Ảnh: chưa có ảnh trong thư mục audit S307 cho lượt này (công cụ không lưu ảnh màn hình) — đăng không ảnh, hoặc điều phối
chụp trang bàn B2B / hoá đơn DMC trước khi đăng.

---

## J3 — PR-25 — Booking (07/12)

Vì sao: tính năng nhập giá trọn gói của DMC theo từng DMC đã lên Dev và thử thật hôm nay. Vị trí: comment trên PR-25.

> @thule Booking 07/12 (Dev): nhập giá trọn gói của DMC gọn hơn, trong Price setup.
>
> 1. **"DMC package prices": một file Excel cho mỗi DMC.** File tải về đã điền sẵn các tour của DMC đó, mỗi tour một
>    dòng: giá net mỗi khách cho 7 cỡ đoàn, phụ thu phòng đơn, giá trẻ em. Bấm Check: hệ thống báo lỗi theo từng ô và
>    chưa ghi gì. Bấm "Import as draft": tạo một hợp đồng nháp; nhập lại lần nữa thì thay bản nháp đó, không tạo bản trùng.
> 2. **Người thứ hai công bố là giá áp dụng ngay.** Đã thử với một DMC thử: 3 tour, 27 giá, 0 lỗi. Sau khi người thứ hai
>    công bố, cả 3 tour có giá từ gói, Audit log ghi theo từng gói. Người đã nhập giá không tự công bố được (hệ thống từ chối).
> 3. **Đã lên Dev, chưa thử trên giao diện:** form giá gói cho một tour, mở ngay từ Price setup; "Quick add DMC" tạo DMC
>    mới với 5 ô; các file Excel cũ có danh sách chọn ở mọi cột mã và trang "Read me", nay ghi là "Advanced".
> 4. Hướng dẫn Price setup (tiếng Anh và tiếng Việt) đã cập nhật theo các bước trên.
>
> Ảnh theo thứ tự: (1) Check báo lỗi từng ô, (2) sau khi Import as draft, (3) người thứ hai công bố.

| Câu | Bằng chứng |
|---|---|
| một file mỗi DMC, điền sẵn tour, 7 cỡ đoàn, phụ thu, trẻ em; Check không ghi; Import thay bản nháp | facts điều phối (Booking #427, AA-1379/1380); ảnh `.tmp-session/S307/verify-1379/02a-check.png`, `02b-imported.png`, `02c-check.png`, `02c-imported.png` |
| 3 tour, 27 giá, 0 lỗi; công bố bật giá ngay; Audit log theo gói; người nhập không tự công bố | facts điều phối; ảnh `verify-1379/03-maker-menu.png`, `04-checker-dialog.png`, `04-checker-published.png`; `.tmp-session/S307/audit_1380.py` |
| form một tour, Quick add DMC 5 ô, dropdown + Read me, "Advanced" | facts điều phối (AA-1381/1382, merged 07/12, deployed; chưa kiểm UI) |
| hướng dẫn EN/VI | root #1178, #1179 |

Ảnh đề xuất: `.tmp-session/S307/verify-1379/02a-check.png` [booking-dmc-package-check.png], `02b-imported.png`
[booking-dmc-package-import.png], `04-checker-published.png` [booking-dmc-package-published.png] — điều phối xem trước
(chưa mở ảnh khi soạn; kiểm không có mã issue trong tên dữ liệu thử).

---

## J4 — PR-26 — CRM (07/12)

Vì sao: bước đầu của CRM trên điện thoại cho thành viên đại lý đã lên Dev. Vị trí: comment trên PR-26.

> @thule CRM 07/12 (Dev, đại lý thử): bước đầu dùng CRM trên điện thoại cho thành viên đại lý.
>
> - **Đo ba việc hay làm** bằng trình duyệt ở cỡ màn hình iPhone và Android: từ chuông mở trip mất 2 lần bấm; trả lời
>   khách thì ô e-mail nằm khá xa phía dưới trang trip; mở danh sách việc cần làm mất 3 lần bấm. Mỗi lần bấm phản hồi
>   khoảng 60 ms.
> - **Sửa:** bảng thông báo của chuông bị tràn ra mép trái màn hình điện thoại. Đo lại sau khi lên Dev: hết tràn.
> - **Cài CRM lên màn hình chính của điện thoại như một app (bản xem trước).** Mặc định tắt, bật riêng cho từng đại lý.
>   Chưa thử trên một iPhone thật.
> - [CHỜ: thời gian giữ giá hiện cho đại lý và các thay đổi phía đại lý của lát giữ giá 48 giờ — chỉ giữ nếu lát đó đã lên Dev; không thì xoá dòng]

| Câu | Bằng chứng |
|---|---|
| đo iPhone / Android, 2 lần bấm, e-mail xa, 3 lần bấm, ~60 ms | facts điều phối (AA-1386 Phase 0); `.tmp-session/S307/mobile-after.log` (iphone-13, pixel-7, 2 passed) |
| bảng chuông tràn, đo lại hết tràn | S307 checklist "Ship ~08:45": Partner #489 merged, "bell không còn tràn (2 passed)" |
| cài lên màn hình chính, tắt mặc định, theo đại lý; chưa thử iPhone thật | facts điều phối; S307 checklist (manifest/icons live, client host 404) |

---

## J5 — PR-24 — TripPlanner (07/12)

Vì sao: sửa bản đồ và tốc độ trang duyệt tour lên Dev hôm nay. Vị trí: comment trên PR-24.

> @thule TripPlanner 07/12 (Dev):
>
> - **Bản đồ chuyến đi canh khung đúng.** Bản đồ giờ canh các điểm dừng vào phần nằm dưới bảng lọc; trước đó điểm dừng
>   của Ngày 1 có lúc bị bảng lọc che. Bộ kiểm giao diện tự động sau mỗi lần phát hành đã xanh lại.
> - **Trang duyệt tour nhanh hơn.** Phần đọc điểm dừng chỉ dựng những điểm đến cần dùng; địa điểm của trang quốc gia
>   được lưu sẵn theo từng nước. Lên Dev lúc 08:41; chưa có số đo sau sửa, số đo sẽ có trong lần kiểm cơ sở dữ liệu tuần tới.

| Câu | Bằng chứng |
|---|---|
| bảng lọc che marker Day 1, canh khung, Visual xanh | S307 checklist mục A (TP #350 merged 06a1803c; Deploy Web Dev run 47718594187 xanh cả Visual); lessons-pending (fitBounds padding 80 px) |
| điểm dừng chỉ dựng điểm đến cần; cache theo nước; live 08:41 | facts điều phối (TP #351); `c43-w50/README.md` C1.2a (COUNTRY_PLACES_SQL, STOPS_SQL) |

---

## Không soạn

- PR-27 riêng: phần nền tảng của 07/12 (phát hành tuần, kiểm DB tuần, kiểm accessibility trang thương mại trong CI, chốt
  hoá đơn tháng 11) chỉ có một dòng trung tính trong PR-20 (việc của tech lead).
- PR-22, PR-23, PR-32: không có việc mới ngày 07/12.

## Kết quả đăng

- Chưa đăng.
