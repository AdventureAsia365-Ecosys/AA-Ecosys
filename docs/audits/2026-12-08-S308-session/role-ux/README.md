---
id: PROD-08-s308-role-ux
title: Trang chủ theo vai trò — mỗi người mở app ra là biết việc của mình
description: "Tư vấn S308 cho tech lead: hôm nay menu xếp theo hệ thống, không theo việc; ba phương án (Today inbox, bàn làm việc theo vai trò, một hub chung), điểm của ba giám khảo, đề xuất chọn Today inbox kèm vài ý ghép, lộ trình theo lát và 6 câu cần chốt (D5)."
type: report
status: active
owner: nghiep
audience: [cto]
applies_to: [aa-cis-app, aa-booking, aa-partner, aa-tripplanner-web]
last_reviewed: 2026-12-08
related: [AA-1234, AA-1318, AA-1340, AA-1202, AA-1205, AA-1206, AA-1261, AA-1254, AA-1240, AA-1241, AA-1296, AA-1343, AA-1347, AA-1386]
---

# Trang chủ theo vai trò — mỗi người mở app ra là biết việc của mình

Bản tư vấn này viết cho anh (tech lead), phiên S308. Tài liệu nguồn:
- code trên `origin/main` của 4 app: CIS `0f5bc6a28`, Booking `a8ebab2c`, Partner `91321fac`, TripPlanner `2d41a98`;
- bộ audit UI S300: `docs/audits/2026-12-01-S300-uiux-advisory/`;
- các issue Linear AA-1234, AA-1318, AA-1340 và các epic AA-1202 / AA-1205 / AA-1206.

Ảnh dựng thử (mockup) cho từng phương án nằm trong `canvas/project/` cùng thư mục:
- `OptA-*`, `OptB-*`, `OptC-*`: mỗi phương án 4 màn, cho chủ doanh nghiệp, bàn B2B, người làm nội dung và tư vấn viên đại lý;
- `Overview-Roles.dc.html`: bảng 14 vai trò × 4 app.

Số liệu trong mockup đều là số mẫu.

**Tóm tắt một dòng:** em đề xuất chọn **phương án A, "Today inbox"**. Mỗi người mở app ra là thấy một danh sách việc đang chờ chính mình, việc trễ đứng đầu, mỗi dòng có một nút làm. Phương án này dựng tiếp trên trang "My work" đã có ở CIS và Booking, nên ít việc mới nhất. Em ghép thêm một số ý hay của B và C (xem mục 4). Việc đầu tiên anh cần làm là chốt quyết định D5. Hiện AA-1234 đang chờ đúng quyết định này.

---

## 1. Vấn đề hôm nay

### 1.1 Số trang mỗi app

| App | Số trang (route) | Menu hôm nay | Ai đang dùng thật |
|---|---|---|---|
| CIS admin (`aa-cis.lumiguides.it.com`) | 63 | 8 nhóm, 57 mục | tech lead; chủ DN dùng rất ít |
| Booking staff admin | 44 | 7 nhóm, 28 mục | tech lead, chủ DN; nhân viên content/booking (có lẽ) |
| Partner — bảng điều khiển nhân viên `/staff` | 7 | 2 tab ngang (Ops releases, Support) | chỉ có tài khoản E2E |
| Partner — CRM đại lý + Content studio | 85 (52 CRM, 28 studio, 5 cửa vào) | CRM: 22 mục + ~20 trang cài đặt; studio: 14 mục | chỉ có tài khoản E2E; đại lý pilot sắp vào |
| TripPlanner (khách du lịch) | 16 | menu site + màn lập lịch trình | chưa có khách thật |

Tổng cộng khoảng 215 trang. Cả đội hôm nay chỉ có 3 người thật: anh, chủ DN và một nhân viên content/booking.

### 1.2 Ai thấy gì

App **có** lọc menu theo quyền, nên một người không thấy trang mình không được mở và hiếm khi gặp màn 403. Nhưng:

- **Menu xếp theo hệ thống, không theo việc**, và thứ tự giống nhau cho mọi người. Ở CIS, ai cũng thấy các nhóm theo thứ tự Home → Tenants → AA Catalogue → Tenant content QA → AI & spend → Writing Lab → Trade → Platform. Ở Booking, ai cũng bắt đầu bằng B2B → Sales → Operations → Supply. Không có chỗ nào nói "đây là việc của bạn".
- **Chủ DN và tech lead là cùng một vai trò** (`admin`): preset `business_owner` ở migration CIS 465, và `admin` ở Booking. Vì vậy chủ DN cũng thấy đủ 57 mục CIS, kể cả Infra limits, API Docs, Data model, UI kit, Delivery và Web Vitals. Ở Booking chị thấy tới 20 ô việc.
- **Chỉ một số vai trò có trang "việc của tôi":**
  - CIS: 4 trên 9 vai trò vào `/admin/my-work`. `customer_success`, `support` và `finance` rơi vào bảng danh sách tenant; `ai_ops` rơi vào trang AI gateway dài ~4.250 px.
  - Booking: mọi người vào cùng `/`. Nội dung đổi theo quyền nhưng không theo việc.
  - Partner `/staff`: chỉ là một lệnh chuyển hướng, không có trang chủ.
  - Đại lý: ai đăng nhập cũng bị đưa vào Content studio trước (`web/proxy.ts:198`).
  - TripPlanner: khách quay lại không thấy "tiếp tục chuyến đi".

### 1.3 Điểm đau cụ thể

**Tech lead (anh):**
- Có 4 con số "cần tôi" khác nhau và không dẫn về nhau: My work 1, trang trạng thái 6, Alerts 5, chuông 7. Nguồn: S300 `journeys/tech-lead-ops.md` F1.
- Chuông chỉ hiện tên sự kiện thô như `spend_budget_alert`, tối đa 10 mục, không có "Xem tất cả" (`app/_kit/Topbar.tsx:168-266`).
- `/admin/overview` dài ~16.000 px. Câu trả lời về chi phí AI rải trên 5 trang.

**Chủ doanh nghiệp:**
- Không có trang kinh doanh.
- Ô phễu B2B bị giấu trong App health (`AppsBoard.tsx` dùng `BookingFunnelCard.tsx`).
- Lợi nhuận nằm sâu 2 lần bấm ở `/finance`, tab Profit, và hiện **biên lãi 54,7 % tính cả các ca chưa có chi phí**, nên số này gây hiểu sai (`ProfitTab.tsx:91-96`).
- Hoá đơn đại lý quá hạn nằm ở trang khác (`/agency-billing`), số tour bán được ở trang thứ ba (`/pricing/workbench`).
- Những việc chỉ chị được duyệt (trả tiền nhà cung cấp, đổi tài khoản ngân hàng NCC, điều khoản) trộn lẫn với các ô việc vận hành.

**Người làm nội dung:**
- 15 mục AA Catalogue đặt tên theo bước của pipeline (Upload (S0), Rewrite (S1), Atoms & routes…).
- Review Queue hỏi tên người duyệt bằng `prompt()` dù đã đăng nhập Cognito (`review/page.tsx:63-73`).
- Bảng tour mở ra ở tab bảng gốc của nhà cung cấp; nội dung cho khách nằm ở tab thứ 5 (`TourDetailPanelV2.tsx:383`).
- Vai trò `content` không mở được Photos, Place cards, Places (`rbac.ts` PAGE_RULES), dù chọn ảnh là một phần việc làm tour.
- Trang Supplier links (917 tour) không có mục nào trong menu.

**Người lập/duyệt giá:**
- Việc rải trên 11 mục Supply cộng trang commercial của trip plan.
- Mỗi lượt duyệt nằm ở trang riêng: 7 trang với 5 kiểu giao diện "chờ duyệt" khác nhau.
- Đổi hạng đại lý thì ghi ngay, không cần người thứ hai duyệt (`AgencyTiersView.tsx:236-241`).
- Pricing policy dài 13.503 px, có 15 bảng.
- Vào CIS thì rơi vào bảng danh sách tenant, không phải việc giá.

**Bàn B2B / điều hành:**
- Bàn B2B có 5 tab, nhưng không có hộp việc sắp theo hạn chót.
- Nút Accept chỉ một lần bấm là đăng sang CRM đại lý, không hỏi lại, không hoàn tác (`B2BDeskView.tsx:292-297`).
- Từ trip case tới yêu cầu NCC đầu tiên mất 5 màn, 9 lần bấm.
- Ô "Trip checks overdue" bị thổi phồng: 16/23 mục là chuyến đã khởi hành.

**Tài chính:**
- Cùng một route mà có 2 tên menu (Partners / Settlement).
- Việc nằm ở 3 trang thuộc 2 nhóm menu.
- Bấm "phát hành hoá đơn" là lấy số hoá đơn pháp lý ngay, không hỏi lại.
- Trang chủ vẫn hiện "My open cases", không phải việc của tài chính.

**Đại lý:**
- Tư vấn viên chỉ dùng CRM nhưng mỗi lần đăng nhập đều thấy "No Content studio access".
- Chủ đại lý phải qua 9 bước, khoảng 27 giây (chọn studio → dashboard tiền → mở nhóm Apps) mới tới CRM.
- Trang Home CRM giống hệt nhau cho chủ, tư vấn viên và trợ lý. Ô KPI 12 tháng đứng trên phần "Needs you", và phần đó chỉ có 4 loại tín hiệu.

**Khách du lịch:**
- Chữ trên trang hứa "advisor sẽ làm giúp", nhưng nút cuối chỉ còn "Share this trip": API trả `410 b2b_only`.
- Không có thẻ "Continue your trip".
- Trang đại lý `/{slug}` nhảy thẳng vào bản đồ, không có màn chào.

**Chung:**
- Mã kỹ thuật lộ ra màn hình: S0/S1/T9, acc1/acc2/acc3, UUID (`Locked by admin:0059…`), giờ UTC.
- Ngưỡng tô màu "trễ" viết cứng trong code (T-21, cửa sổ 14/30/60/120 ngày, break-glass 15–60 phút). Điều này trái quy tắc "mọi ngưỡng sửa được trong admin".

---

## 2. Các vai trò và việc của từng vai trò

Ngoài anh và chủ DN, mọi vai trò khác hôm nay chỉ có tài khoản E2E dùng. Một người (anh, hoặc nhân viên content/booking) đang giữ nhiều vai trò cùng lúc. Vì vậy trang chủ phải **ghép các phần theo bộ quyền** người đó có, không được giả định một người = một vai trò.

| Vai trò | Ai giữ hôm nay | App | Việc hằng ngày | Phải thấy đầu tiên |
|---|---|---|---|---|
| Tech lead / chủ nền tảng | anh (owner duy nhất); đang kiêm ai_ops, tenant QA, CRM platform admin, crm-ops | CIS, Booking, Partner `/staff`, TripPlanner (qua thẻ ở CIS) | kiểm hỏng/chờ sáng sớm trên 4 app; duyệt việc cần người thứ hai; theo dõi chi phí AI; gỡ tắc pipeline nội dung trước khi deploy | **một** con số "cần tôi" gom cảnh báo + job lỗi + vấn đề mở + chuông; việc chờ duyệt (cũ nhất trước); dải AI; có job/wave đang chạy hay không (chặn deploy) |
| Chủ doanh nghiệp (CEO) | chị Thư (cùng role `admin`) | Booking, CIS (đọc) | duyệt việc chỉ chị được làm (trả tiền NCC, đổi tài khoản ngân hàng NCC, điều khoản); xem tiền | "Quyết định chỉ chị làm được" (có số tiền, tuổi, phần thay đổi); tiền tháng này; phễu B2B; số tour bán được theo nước; đại lý pilot |
| Người làm nội dung | nhân viên content/booking (có lẽ preset `content_ops`, chưa kiểm DB) | CIS, Booking (add-ons), TripPlanner (xem trước) | duyệt bản viết lại trong Review Queue; làm và đăng tour thủ công; chọn ảnh; kiểm địa điểm | Review Queue chờ (cũ nhất), bản nháp của tôi, tour thiếu ảnh bìa, liên kết NCC chưa khớp |
| Lập / duyệt giá (Product & operations) | chưa có người riêng; anh và chủ DN đang kiêm | Booking (`contracting`), CIS (Reference prices) | đưa tour tới trạng thái bán được; duyệt giá/mùa/stop-sale của người khác | một hộp duyệt (mình là người duyệt); tiến độ Price setup; hợp đồng sắp hết hạn; giá gợi ý cần nhận |
| Bàn B2B & điều hành | nhân viên (có lẽ); E2E | Booking (`sales`), Partner `/staff` (`crm-ops`) | trả lời dòng on-request trước hạn; gửi và đôn yêu cầu NCC; chạy trip case; nhắc đại lý bổ sung thông tin khách | hộp việc theo hạn chót; NCC chưa trả lời; ca của tôi theo bước tiếp; chuyến đi trong 21 ngày còn thiếu thông tin khách |
| Tài chính | chưa có; chủ DN đang kiêm | Booking (`finance`), CIS (Spend, hoá đơn AWS) | ghi nhận và duyệt thanh toán đại lý; đôn hoá đơn quá hạn; theo dõi hoá đơn NCC | hoá đơn đại lý quá hạn; thanh toán chờ tôi duyệt; hoá đơn NCC tới hạn; nháp sẵn sàng phát hành (chỉ USD) |
| Chăm sóc & hỗ trợ đại lý | chưa có; E2E | CIS (Tenants, View as), Partner `/staff/support` | chăm đại lý trong "sổ" của mình; mở phiên hỗ trợ khi đại lý cho phép | quyền hỗ trợ mới/sắp hết; đại lý cần xử lý (chưa có owner, bị khoá); tiến độ onboarding pilot |
| Kiểm duyệt nội dung đại lý (tenant QA) | chưa có, không có E2E | CIS | thả hoặc giữ bài bị chặn; sửa câu; xử lý leo thang | bài bị giữ, leo thang đang chờ (7), lỗi cổng kiểm theo đại lý |
| Vận hành AI | anh kiêm | CIS | xem nhà cung cấp, circuit, trần ngày, ngân sách tháng | đường gọi theo lời thường, chi tiêu so với trần, bất thường chi phí |
| Chủ đại lý | chưa có; E2E | Partner CRM + studio, TripPlanner (cấu hình) | duyệt hoàn tiền, giảm giá, hoa hồng; theo dõi giữ chỗ AA | việc chờ duyệt; sự kiện AA (giá đổi, giữ chỗ sắp hết); tiền có rủi ro; lead mới |
| Tư vấn viên đại lý | chưa có; E2E | Partner CRM | tạo chuyến từ cuộc gọi; làm và gửi đề xuất; đôn đặt cọc | chuyến của tôi theo bước tiếp; khách vừa trả lời; nút New trip |
| Trợ lý đại lý | chưa có; E2E | Partner CRM | thu giấy tờ, hộ chiếu, rooming | việc được giao quá hạn/hôm nay; giấy tờ còn thiếu |
| Biên tập / người xem studio | chưa có; E2E | Content studio | viết, duyệt, đăng bài | bài chờ tôi duyệt, bài sẵn sàng đăng (không phải gói cước và tiền) |
| Khách du lịch | chưa có khách thật | TripPlanner | tìm ý tưởng, chỉnh lịch trình, chia sẻ/gửi đại lý | "Continue your trip"; lời hứa đúng sự thật về bước tiếp theo |

---

## 3. Ba phương án

Ba phương án dùng chung một nền:
- một dạng dữ liệu "việc đang chờ" cho mỗi app, mọc ra từ My work hiện có (`api/routers/admin_my_work.py`, `backend/app/my_work.py`);
- component kit **NeedsYouNow** và **KpiTile v2** (AA-1234);
- ngưỡng "trễ" đọc từ settings.

Ba phương án khác nhau ở **cách vào** và **chỗ đặt trang chủ**.

### Phương án A — "Today inbox" (hộp việc hôm nay)

**Ý chính:** trong mỗi app, ai cũng vào trang **Today** trước. Trang này là một danh sách việc **có tên** đang chờ chính mình (một tour, một hoá đơn, một đại lý…), xếp theo dải:

**Late → Due today → Decide → Do → Watch.**

Mỗi dòng có tuổi ("chờ 3 ngày"), chip hạn và **một** nút. Dòng Watch không bao giờ cộng vào số trên huy hiệu. Hàng tồn lớn (312 tour thiếu ảnh bìa) hiện thành **một** dòng mở mục cũ nhất, không phải 312 dòng. KPI (tối đa 4 ô) đặt dưới danh sách.

**Điều hướng:**
- Thứ tự menu: "Today" đứng đầu, rồi nhóm ghim "Your work" (4–8 trang của việc mình), rồi "More" gập lại chứa toàn bộ menu cũ. Không mất trang nào.
- Các trang kỹ thuật (Infra limits, API Docs, Data model, UI kit, Delivery, Web Vitals) gom vào nhóm "Engineering", chỉ hiện với quyền `ops.write`. Như vậy chủ DN không thấy các trang này mà **không phải đổi phân quyền**.
- Mỗi app có một trang "Approvals" gom mọi việc chờ mình duyệt.
- Chip vai trò ("hat chips", ví dụ All 9 / Approvals 3 / Desk 4) lọc danh sách khi một người giữ nhiều vai trò. Người chỉ có một vai trò thì chip ẩn.

**Trang chủ từng vai trò:**

| Vai trò | Trang chủ |
|---|---|
| Tech lead | CIS `/admin/today`: cảnh báo, job lỗi, việc chờ duyệt, phiên khẩn cấp, chip "Deploys: hold" |
| Chủ DN | Booking `/today`: "4 quyết định chỉ chị làm được — $5.050 phải trả tuần này", rồi rủi ro, tiền tháng này, đại lý pilot |
| Người làm nội dung | CIS `/admin/today` |
| Lập giá, bàn B2B, tài chính | Booking `/today` |
| Chăm sóc đại lý, tenant QA, AI | CIS `/admin/today` |
| Điều hành / hỗ trợ | Partner `/staff` thành trang thật (AA-1340) |
| Chủ đại lý, tư vấn viên, trợ lý | CRM `/home` |
| Biên tập studio | `/portal/today` |
| Khách du lịch | thẻ "Continue your trip" |

**Ưu:**
- Trả lời "việc gì, làm gì trước" trong 5 giây.
- Người giữ nhiều vai trò không bị sót việc, vì mọi việc nằm chung một danh sách.
- Dựng tiếp trên code My work đã có test đối chiếu "đếm bằng đúng điều kiện WHERE của trang danh sách".
- Mỗi app ra mắt độc lập được.

**Nhược:**
- Anh vẫn có hai trang Today (CIS và Partner `/staff`).
- Nếu bật hết vai trò, danh sách của anh dài, phải nhờ chip để lọc.
- Truy vấn My work nặng hơn khi trả thêm từng mục.

**Công build:** khoảng 13 lát, phần lớn cỡ M. Gần như lát nào cũng khớp một issue đã có.

**Rủi ro:**
- Đếm ở hộp việc lệch với trang danh sách. Giữ được nhờ test đối chiếu.
- Tải trang và CLS. Đổi route `/admin/my-work` sẽ ảnh hưởng spec E2E hiện có (`my-work-tile-links.spec.ts`).
- Đếm chéo app mở ra một ranh giới tin cậy mới. Phần này làm sau cùng.

### Phương án B — "Role workspaces / desks" (bàn làm việc theo vai trò)

**Ý chính:** mỗi người vào một "bàn" có tên: Platform desk, Owner overview, Content desk, Pricing desk, B2B desk, Finance desk… Mỗi bàn có trang chủ riêng và menu ngắn đặt tên theo việc. Mọi trang khác nằm trong "All pages" gập lại. Người giữ nhiều bàn đổi bàn ở thanh trên; mỗi bàn có huy hiệu số việc.

**Điều hướng:**
- Route mới `/admin/w/<bàn>` (CIS) và `/w/<bàn>` (Booking).
- Mỗi bàn có 3–5 nhóm việc. Trang của app khác có chip "opens in Booking".
- Bảng preset nhân viên thêm `workspaces[]` và `default_workspace` (cần migration).
- Đăng nhập vào bàn dùng gần nhất.

**Trang chủ từng vai trò:** giống A về nội dung, nhưng mỗi bàn có 4–6 vùng (ví dụ Owner overview: Quyết định → Tiền → Phễu → Danh mục bán được → Đại lý pilot → Rủi ro). Có một bảng duyệt chung "ApprovalInbox" với hai tab "To approve | My submissions waiting".

**Ưu:**
- Người chỉ có một vai trò nhìn tên bàn là biết ngay việc mình.
- Hợp nhất khi sau này có nhân viên chuyên trách.
- Anh chỉnh bàn cho từng preset được mà không cần deploy.

**Nhược:**
- Hôm nay gần như ai thật cũng giữ nhiều bàn. Đăng nhập vào "bàn gần nhất" có thể đặt người dùng ở chỗ không có việc, trong khi việc trễ nằm ở bàn khác.
- Có khoảng 13 trang chủ bàn phải dựng và giữ cho cả 4 app.
- Danh mục bàn ở 4 app dễ lệch nhau.

**Công build:** khoảng 14 lát, có migration CIS và viết lại shell/sidebar cả ở CIS lẫn Booking. Nặng hơn A rõ.

**Rủi ro:**
- Trang bị dời vào "All pages" gây cảm giác mất trang ("Seasons đâu rồi?").
- Migration và thay đổi phân quyền cần review.
- Duyệt ngay trên dòng bảng dễ thành duyệt cho xong.

### Phương án C — "One AA hub" (một hub chung)

**Ý chính:** mọi nhân viên AA vào **một** trang `aa-cis.lumiguides.it.com/hub`. Trang này gom việc chờ từ cả CIS, Booking, `/staff` và TripPlanner. Hub chỉ đọc và chỉ đường; mọi thao tác mở sang app sở hữu. Có một Ctrl+K và một chuông chung cho mọi app. Phía đại lý, CRM Home là hub riêng.

**Điều hướng:**
- "Lens" chip (Business, Content, Pricing, Desk, Money…) lọc hub.
- Nút chuyển app ở mọi thanh trên, kèm số việc từng app.
- Đi giữa các host bằng SSO Cognito.
- Trung tâm thông báo chung, có trang `/hub/notifications`.

**Trang chủ từng vai trò:** mỗi vai trò là một lens trên cùng một hub. Tech lead: "9 việc chờ bạn trên 4 app", chip nguồn kèm giờ kiểm ("Booking · checked 08:12 ICT"). Chủ DN: lens Business.

**Ưu:**
- Một con số tổng cho người giữ nhiều vai trò trên 4 app. Đúng hoàn cảnh của anh và nhân viên hôm nay.
- Thẻ "Your roles here" lần đầu đăng nhập rất rõ.

**Nhược:**
- Mọi nút đều nhảy sang host khác. Ví dụ việc của chủ DN nằm ở Booking nhưng chị lại vào từ CIS.
- Vào thẳng Booking thì vẫn gặp trang chủ cũ, nên có hai cửa vào.
- Hub sống hay chết phụ thuộc 4 API.

**Công build:** lớn nhất:
- đường đọc chéo app mới (client M2M mới trong Terraform, chuyển danh tính, từng app tự kiểm quyền lại);
- SSO chéo host;
- migration trạng thái "đã đọc" theo từng người cho chuông (hôm nay `shared.notifications.is_read` là chung cho mọi người);
- registry nhãn sự kiện đồng bộ 3 app.

**Rủi ro:**
- Tạo ranh giới tin cậy mới lớn nhất. CIS thành điểm đọc được mọi app.
- Hub có thể "thêm" một trang chủ chứ không "thay" trang cũ, thành ra 4 trang chủ phải giữ.
- Trên điện thoại, mỗi thao tác đều phải nhảy host.

---

## 4. Điểm của 3 giám khảo và đề xuất

Ba giám khảo chấm độc lập, mỗi người theo một góc:
- **G1 — Rõ ràng lần đầu:** mở ra 5 giây có biết việc mình không.
- **G2 — Công build và nhất quán:** dùng lại được bao nhiêu, cần bao nhiêu issue mới, có giống nhau ở 4 app không.
- **G3 — Mở rộng, phân quyền, điện thoại:** đội lớn lên có ổn không, có lộ dữ liệu qua app khác không, dùng trên phone ra sao.

| Phương án | G1 Rõ ràng | G2 Công build | G3 Mở rộng / quyền / mobile | Trung bình |
|---|---|---|---|---|
| **A — Today inbox** | **8,5** | **8** | **8,5** | **8,3** |
| B — Desks | 6,5 | 6 | 7 | 6,5 |
| C — One AA hub | 7,5 | 4 | 5 | 5,5 |

Cả ba giám khảo đều chọn **A**. Lý do:
- Mỗi vai trò có một câu đầu trang và một danh sách có thứ tự.
- Người nhiều vai trò thấy mọi việc chung một chỗ.
- Phương án này đúng phạm vi AA-1234 đã viết ("mở rộng My work, không làm component song song").
- Phần lõi không cần migration hay đổi phân quyền.

### Đề xuất của em: chọn A, ghép thêm các ý sau

**Lấy từ C:**
1. Chip nguồn kèm giờ kiểm ("Booking · checked 08:12 ICT"). Mỗi nguồn có thời hạn chờ riêng và giữ số lần đọc trước kèm tuổi của số, để một app chậm không làm trắng cả trang. Số 0 chỉ được tin khi mọi nguồn đã trả lời.
2. App sở hữu tự đếm. Lớp chuyển số không được tính lại, lọc lại hay gộp lại, để tránh lặp lại chuyện 25/73/80 cho cùng một hàng đợi mà S300 đã thấy.
3. Thẻ "Your roles here" lần đầu: dựng từ toàn bộ quyền của người dùng, gắn nhãn app. Thẻ này thay cho mỗi vai trò một thẻ khi người đó giữ từ 3 vai trò trở lên.
4. Câu chào nêu hạn chót kế tiếp, hoặc tách "mình là người duyệt" với "mình là người lập".
5. Chip vai trò dựng trên `savedViews.ts` có sẵn trong kit, và nhớ lần lọc cuối (AA-1296).
6. Registry nhãn sự kiện cho chuông, để `spend_budget_alert` thành câu đọc được, cộng trang "Xem tất cả". Mỗi app làm phần của mình, không gộp chéo app.
7. Host và link sâu lấy từ cấu hình, không viết cứng host Dev.

**Lấy từ B:**
1. **ApprovalInbox** là một component kit: DataTable + ChangeDiff + ProposeDrawer, hai tab "To approve | My submissions waiting". Component này làm thân trang Approvals của A và thay 7 kiểu "chờ duyệt" ở Booking. Duyệt chỉ trong drawer, **không** có nút Approve ngay trên dòng bảng, không duyệt hàng loạt ở v1.
2. Đặt tên chip theo kiểu bàn ("Pricing", "B2B desk", "Finance") cho dễ hiểu.
3. Sau này, khi có nhân viên chuyên trách, dùng `workspaces[]` / `default_workspace` trên preset làm chỗ lưu "work profile" của A, để anh sửa được trong Staff & access. Chưa làm ngay.
4. Lint menu: mỗi mục phải thuộc "Your work" hoặc "More". Có gợi ý "đã dời vào More" trong 2 tuần sau khi gập menu.
5. Trạng thái trống chỉ sang việc có ích kế tiếp ("Content có 25 việc đang chờ"). Tư vấn viên đại lý mới có thẻ 3 bước: tạo chuyến → tìm tour AA → gửi đề xuất.

**Quy tắc an toàn em thêm** (từ G3):
- Giữa các app **chỉ đi số đếm**: không tiền, không tên đại lý, không nội dung mục. Ví dụ dòng "quyền hỗ trợ" có tên đại lý thì nằm ở Partner `/staff`; CIS chỉ hiện chip số.
- **Web Push không ghi số tiền, tên khách hay tên đại lý trên màn hình khoá.** Chỉ báo "Bạn có 2 việc mới" và một link; chi tiết xem sau khi đăng nhập.
- Thao tác không quay lại được phải qua ConfirmModal nêu rõ đối tượng và số tiền: phát hành hoá đơn, Accept on-request, trả tiền, tạm ngưng tenant.

**Không làm:**
- bàn/registry, route `/w/*`, migration preset của B (để sau);
- hub trung tâm, đọc chéo app có kèm nhãn mục, Agency 360 gom ở CIS, migration chuông theo người của C.

Chỉ xem lại các phần này khi người dùng thật thấy hộp việc của A quá ồn.

---

## 5. Lộ trình build theo lát

Thứ tự: lát 0 trước. Sau đó lát 1. Rồi lát 2, 4 và 6 chạy song song. Lát 3 và 5 theo sau. Đại lý (7–8) đi sau AA-1261. Đếm chéo app (11) để cuối cùng.

Cỡ: S ≈ 1 PR nhỏ, M ≈ 1–2 PR, L = tách 2–3 PR. Các PR đụng quyền, auth hay migration phải có review độc lập trước khi merge (luật giai đoạn dev).

| # | Lát | Repo | Cỡ | Issue gộp vào |
|---|---|---|---|---|
| 0 | Ghi D5 = "IA by task: Today inbox" thành ADR gốc. Nội dung: dạng `open_items.v1` (band, severity, due, `items[]` tối đa 5 mục mỗi hàng đợi), luật "chỉ số đếm qua app, không tiền", luật "đếm bằng đúng WHERE của trang danh sách", luật ngưỡng từ settings | repo gốc `docs/adr/` | S | mở khoá AA-1234 (không cần issue mới) |
| 1 | Kit **NeedsYouNow** (Row, QueueRow, các dải, dòng gập, LoadError theo nguồn, skeleton chiều cao cố định) + **KpiTile v2** (href, nhóm số `4,859`, delta, mục tiêu sửa trong admin, sparkline, trạng thái "dữ liệu chưa đủ"). Đồng bộ kit sang Booking và Partner | CIS `_kit/core` + kit-sync | M | **AA-1234** (epic AA-1202) |
| 1b | Kit **ApprovalInbox** trên ProposeDrawer/PendingBand + **RoleGate** + ConfirmModal | CIS kit + sync | M | **AA-1241**, **AA-1240** (epic AA-1202) |
| 2 | CIS: My work summary v2 (severity, due, top mục) + nguồn cho tech lead (vấn đề mở, cảnh báo đang bắn, job lỗi/hold, chuông). `/admin/today`, với `/admin/my-work` chuyển hướng sang đây. Sửa luôn lỗi đăng nhập luôn về `/admin/dashboard` làm mất link sâu (`lib/cognitoRoutes.ts:87`) | AA-CIS-App | M | **AA-1254** (một nguồn việc sau My work, chuông, Alerts) |
| 3 | CIS menu: nhóm ghim "Your work", "More" gập lại, nhóm "Engineering" chỉ hiện với `ops.write`, trang "area today" thay các gốc chỉ chuyển hướng (`/admin/platform`, `/admin/lab`, `/admin/tenant-qa`). **PR riêng có review:** cho vai trò content mở Photos, Place cards, Places | AA-CIS-App | S–M | AA-1296 (nhớ trang vào), con của epic CIS |
| 4 | Booking: My work v2 (20 ô thêm severity, due, mục), `/today` thành trang vào, on-request xếp theo hạn, dòng Price setup dùng một cách gọi "ready to make sellable of N served", KPI lợi nhuận kèm cờ "đã có chi phí", CLS < 0.1 | AA-Booking | M | **AA-1318** (epic AA-1205) |
| 5 | Booking: menu "Your work" (Supply gập lại với sales và finance), trang `/approvals` dùng ApprovalInbox, ConfirmModal cho B2B Accept / Issue invoice / Pay, chọn hạng đại lý chuyển sang lập–duyệt | AA-Booking | M | con của AA-1205 |
| 6 | Partner `/staff` thành trang Today: release còn thiếu thông tin khách ("2 of 3 travellers missing"), đêm khách sạn thêm, quyền hỗ trợ, phiên khẩn cấp; tên thay UUID, giờ ICT; mặc định/tối đa break-glass và cửa sổ bảng chuyển vào settings | AA-Partner | M | **AA-1340** (epic AA-1206) |
| 7 | Đại lý một cửa: `/` vào CRM Today cho thành viên CRM, một trang chọn đại lý | AA-Partner | M | **AA-1261** |
| 8 | CRM Today theo vai trò: `/crm/v1/today` gom agenda + chuông + hoàn tiền + sự kiện AA (giữ chỗ sắp hết, `final_quote_changed`, NCC chưa xác nhận) + lead TripPlanner. Chủ đại lý có dải duyệt; tư vấn viên có "chuyến của tôi"; trợ lý có việc được giao. KPI dời xuống dưới. Thêm thanh dưới cho phone. Studio `/portal/today` và RoleGate cho viewer | AA-Partner | L (tách 3) | con của AA-1206; AA-1240 phần studio |
| 9 | Trang Today của chủ DN ở Booking: dải "chỉ chị duyệt", tiền tháng này, bảng đại lý pilot (số đếm chuyển từ CRM ops), ô chi phí nền tảng link sang CIS | AA-Booking (+ CIS S) | M | con của AA-1205 (sau lát 4) |
| 10 | TripPlanner: thẻ "Continue your trip", màn chào đại lý, thanh 3 bước giữ nút kết thúc luôn hiện, sửa chữ cho khớp sự thật (bỏ lời hứa advisor), trang chia sẻ có tên và bản đồ | AA-TripPlanner-Web | M | **AA-1343**, **AA-1347** (+ 1 issue nhỏ cho phần sửa chữ) |
| 11 | Đếm chéo app + nút chuyển app: một route chỉ trả `{counted, late}`. BFF chuyển **token WORKFORCE của chính người dùng**, theo mẫu `crm_console.py` có sẵn; app nhận tự kiểm quyền lại. Có review bảo mật | CIS, Booking, Partner (+ Infra nếu cần) | S–M mỗi app | issue mới (hỏi anh trước khi tạo) |
| 12 | Hướng dẫn: thẻ "Your job here", chữ cho trạng thái trống theo từng loại dòng, thẻ "New for you" khi đổi vai trò, mục trong `guide.ts`, "View as role" mở Today trước | mọi app | S | gộp vào từng lát trên |
| 13 | Web Push cho dòng Late / Due today mới, nội dung trung tính trên màn khoá | AA-Partner | M | **AA-1386** Phase 1 (Phase 0 đang In Progress) |

Mỗi lát ra mắt cùng một trang thật và một trang `/admin/docs` (luật của AA-1202).

Sau lát 4, em đề nghị kiểm nhanh Booking/CIS Today với nhân viên content/booking. Sau lát 8, kiểm với chủ đại lý pilot đầu tiên. Lý do: thứ tự dòng và chữ hiện mới là đoán, vì phần lớn vai trò chỉ có tài khoản E2E.

---

## 6. Câu hỏi cần anh chốt

**Câu 1 — Chốt D5 theo phương án A (kèm các ý ghép ở mục 4)?**
Bối cảnh: AA-1234, AA-1318 và AA-1340 đều đang chờ quyết định "IA by task". A là phương án duy nhất không cần migration hay đổi quyền ở phần lõi.
*Đề xuất:* **Đồng ý A.** Em ghi ADR gốc (lát 0) rồi bắt đầu AA-1234.

**Câu 2 — Trang chủ của chủ doanh nghiệp đặt ở Booking hay CIS?**
Bối cảnh: các quyết định của chị (trả tiền NCC, đổi tài khoản ngân hàng NCC, điều khoản, hoá đơn) đều là thao tác trong Booking. CIS chỉ có duyệt xoá dữ liệu và chi phí AI/AWS.
*Đề xuất:* **Booking `/today`**. Việc ở CIS hiện thành dòng có nhãn "CIS" kèm link. Ở CIS, chị vẫn vào Today nhưng nhóm Engineering ẩn đi.

**Câu 3 — Đếm việc chéo app đi đường nào?**
Bối cảnh: trên `origin/main` không có đường M2M từ CIS sang Booking cho nhân viên. Booking chỉ nhận token WORKFORCE của client `booking-staff`. Pool M2M chỉ có client CRM.
*Đề xuất:* làm **sau cùng (lát 11)**, theo mẫu `crm_console.py`: chuyển token của chính người dùng tới một route chỉ trả số đếm, không tiền, không tên. Có review bảo mật. Trước đó, mỗi app chỉ hiện việc của mình cộng link.

**Câu 4 — Có cho vai trò `content` mở Photos, Place cards, Places không?**
Bối cảnh: chọn ảnh bìa và kiểm địa điểm là một phần việc làm tour, nhưng hôm nay vai trò này bị chặn. Audit S300 ghi T4/T5 là fail hoặc partial.
*Đề xuất:* **Có.** Content được đọc và ghi ảnh, đọc và đánh dấu thẻ địa điểm. Làm thành PR riêng có review vì đụng phân quyền.

**Câu 5 — Đại lý đăng nhập vào CRM trước, studio thành một mục menu?**
Bối cảnh: ADR 0019 d7 hôm nay nói "tenant luôn vào Content trước". Vì vậy tư vấn viên chỉ dùng CRM thấy "No Content studio access" mỗi lần, và chủ đại lý mất 9 bước mới tới CRM.
*Đề xuất:* **Đổi.** Thành viên CRM vào CRM Today; người chỉ có studio thì vào studio Today; chỉ còn một trang chọn đại lý (AA-1261). Em ghi phần sửa ADR 0019 cùng ADR D5.

**Câu 6 — Nhân viên content/booking đang giữ những vai trò nào, và có cho em mặc định trang vào theo bộ vai trò đó không?**
Bối cảnh: em chưa kiểm preset thật trong DB (lane này chỉ đọc). Trang Today của người đó sẽ là phần ghép của content, bàn B2B và có thể lập giá.
*Đề xuất:* anh xác nhận preset hiện tại. Với nhân viên đó, chip vai trò mặc định là **All**, menu ghim theo việc nội dung + bàn B2B. Khi có người chuyên trách, mới thêm `workspaces[]` vào preset (ý của B).
