# Tư vấn: App mobile cho hệ sinh thái AA

> Trang đọc (artifact riêng tư): https://claude.ai/artifact/MYeUbGmrMfBrtdaE4FyJz8 · Nguồn: workflow nghiên cứu S305 (17 agent: đọc 6 app + bối cảnh, 3 hướng nghiên cứu web, 3 phương án, 3 giám khảo, tổng hợp); dữ liệu thô ở `raw.json`.

> Bản này đánh giá **đủ 6 app**: AA-CIS-App, AA-Booking, AA-Partner (CRM), Content Studio (chạy trong AA-Partner nhưng tính riêng vì người dùng và vai trò khác), AA-TripPlanner-Web và AA-Website. Repo gốc và AA-CIS-Infra không có người dùng cuối nên không xét như "app". Infra chỉ phải thêm 1 secret. Mỗi app đều có kết luận rõ ở mục 2.

---

## 1. Tóm tắt khuyến nghị

- **Chưa làm app native (App Store / Google Play) trong giai đoạn pilot.** Thay vào đó làm một phép thử rẻ: cho **agency web của AA-Partner** cài được lên màn hình chính (PWA) và gửi **thông báo đẩy qua trình duyệt (Web Push, chuẩn VAPID)** cho nhân viên đại lý. Thông báo gồm 6 loại: tin nhắn khách mới, task "trả lời trong 2 giờ" sắp trễ, hold sắp hết hạn, khách báo đã chuyển khoản, sự cố chuyến đi từ AA, DMC đổi giá trên quote hoặc hold.
- **Khi nào:** Phase 0 (đo hiện trạng + spike đăng nhập iOS) bắt đầu sau khi các mục M-PILOT đóng, không trùng tuần tách module Terraform của M5. Phase 1 xong trước hoặc trong tuần 1 của pilot. **Quyết định có làm native hay không** đưa ra lúc go-live + 8 tuần, dựa trên số đo.
- **Công nghệ:** Next.js 16 sẵn có, service worker chỉ để nhận push (không cache dữ liệu), thư viện mã nguồn mở pywebpush chạy trong worker `crm.job`. Không thêm dịch vụ AWS, không thêm Cognito client, không cần tài khoản store. Nếu sau này cần native thì dùng **Expo (React Native)**.
- **Chi phí:** 0 USD một lần. Khoảng **0,40 USD/tháng cho mỗi môi trường** (1 secret Secrets Manager), tức khoảng 0,80 USD khi có thêm prod. Công sức: ước tính 4–6 phiên agent kể cả các phần ghép thêm.
- **Vì sao:** 3/3 giám khảo chọn phương án này: rủi ro thấp nhất, không đụng auth, ít việc bảo trì nhất. Hiện chỉ có 1 đại lý rehearsal, chưa ai chứng minh được nhu cầu app, nên tiêu 15–60K USD (giá thị trường) cho native là quá sớm.
- **Điểm yếu nói thẳng:** một đại lý dùng 8 tuần chỉ cho ra *tín hiệu*, chưa phải thống kê. Push trên iPhone còn bắt người dùng "Thêm vào màn hình chính" trước. Vì vậy kế hoạch có sẵn kết quả "chưa kết luận được" và kênh dự phòng.

---

## 2. Bối cảnh hiện tại

**Mô hình:** chỉ bán B2B (ADR 0019). Content Studio là gói nền, CRM và TripPlanner là add-on. Đại lý là bên kiểm soát dữ liệu khách du lịch (controller), AA là bên xử lý (processor). Mọi thứ đang chạy trên Dev, chưa có `aa-prod`. Ngày go-live và ngày bắt đầu pilot đều **chưa đặt**. Hiện chỉ có đại lý rehearsal. Phí gói đang để 0 (`reference_only`).

**Đội:** 1 tech lead làm việc qua agent (Claude Code, Kiro), 1 business owner quyết phần thương mại và pháp lý.

**Hiện trạng mobile:** không có app native nào và không có hạ tầng push ở đâu cả. Các web admin đều đã responsive (kiểm ở 390 px). Thứ duy nhất "giống app" là PWA "My trip" của khách du lịch trên client host của CRM (AA-954): cài được, giữ bản lịch trình offline, chưa có push.

| App | Ai dùng | Luồng hợp với điện thoại | Mức sẵn sàng API cho mobile | Kết luận |
|---|---|---|---|---|
| **AA-Partner (CRM)** | Nhân viên đại lý (owner, agent, assistant), pool PARTNER có MFA | Inbox, task 2 giờ, hold, thanh toán, sự cố, duty-of-care | API `/crm/v1` có đủ. Bell item chỉ chứa id và mã nên hợp làm payload push. Thiếu: push, bảng lưu thiết bị. Pool DB nhỏ (3 kết nối) nên không được để client poll | **CÓ, Phase 1** (Web Push) |
| **Content Studio** (trong AA-Partner) | Owner, editor của đại lý | "Tour bị ngừng, trang của bạn vẫn đang hiện", duyệt nhanh, chọn hoặc bỏ slate | API CIS `/v1/*` có sẵn nhưng chỉ đi qua BFF. Notification hiện tính theo tenant, phải tự poll | **Phase 2** (cần CIS mở feed thông báo qua M2M) |
| **Cổng khách du lịch** `/c/t` (AA-Partner) | Khách của đại lý (link ký + mã e-mail) | Lịch trình offline, voucher, nhắc thanh toán | Đã là PWA nhưng chưa có push | **Đo trước.** Thêm nút liên hệ, .ics rẻ. Push để Phase 2, sau khi luật sư duyệt |
| **AA-CIS-App** | Vài nhân viên AA | Duyệt My work, ack sự cố | API có, nhưng chỉ nhận 2 client WORKFORCE. Cảnh báo đi qua SNS e-mail | **KHÔNG trong pilot.** Phase 3 tùy chọn, dùng lại module push |
| **AA-Booking** | Khoảng 3 nhân viên AA | Hộp duyệt maker-checker, cảnh báo on-request, chụp hóa đơn | Có `my-work/summary` nhưng chưa có danh sách item gộp. Máy staff hiển thị giá net nên mất máy là rủi ro | **KHÔNG trong pilot.** Phase 3 tùy chọn. Việc riêng: link ký để DMC tự trả lời |
| **AA-TripPlanner-Web** | Khách vãng lai, ẩn danh, chưa đặt tour | Lập kế hoạch trên điện thoại (web đã có layout phone) | WAF Challenge và edge secret chặn mọi client native. Sau khi khách gửi lead thì không thuộc phạm vi app này (d11) | **KHÔNG làm app.** Nên rà chất lượng mobile web |
| **AA-Website** | Đại lý tiềm năng, ẩn danh | Đọc giá, xin demo | Web tĩnh, không có dữ liệu | **KHÔNG.** Cấm đăng huy hiệu store khi chưa có app |

*Ghi chú lệch tài liệu (không chặn việc này):* README của TripPlanner, README của Partner và các dòng của Booking/Partner/TripPlanner trong `docs/ecosystem-architecture.md` đã cũ. Chúng vẫn ghi traveller sign-in, B2C, số migration cũ. `CONTEXT.md` của từng repo mới là bản đúng.

---

## 3. Các lựa chọn đã cân nhắc

Ba phương án, mỗi phương án đều xét cả 6 app:

- **A. MINIMUM-BET:** Web Push cho nhân viên đại lý trong AA-Partner, đo PWA khách du lịch, hẹn ngày quyết định native.
- **B. AGENCY-FIRST:** như A nhưng rộng hơn: màn hình "Today" trên điện thoại, trả lời nhanh, thao tác 1 chạm, 7 loại sự kiện, phần Studio.
- **C. TRAVELLER-FIRST:** "trip companion" mang thương hiệu đại lý cho khách: phiên đăng nhập nhớ thiết bị, bản đồ, voucher offline, push. Sau đó có thể làm app Expo "picker" trung lập.

Ba giám khảo chấm theo ba góc nhìn: GK1 nhìn doanh thu và khả năng bán, GK2 nhìn sức của 1 tech lead và việc bảo trì, GK3 nhìn rủi ro, quyền riêng tư và multi-tenant. Mỗi tiêu chí tối đa 10 điểm, tổng tối đa 50.

| Phương án | GK1 | GK2 | GK3 | **Tổng (/150)** |
|---|---|---|---|---|
| **A. MINIMUM-BET** | 42 | 41 | 41 | **124** |
| B. AGENCY-FIRST | 37 | 34 | 35 | 106 |
| C. TRAVELLER-FIRST | 34 | 30 | 30 | 94 |

Điểm trung bình theo tiêu chí:

| Phương án | Giá trị | Khả thi | Chi phí | Rủi ro (cao = an toàn) | Khớp kiến trúc |
|---|---|---|---|---|---|
| A | 6,0 | 9,0 | 9,3 | 8,0 | 9,0 |
| B | 6,7 | 6,3 | 8,3 | 6,0 | 8,0 |
| C | 6,7 | 5,3 | 8,0 | 4,3 | 7,0 |

**Ưu và nhược:**

- **A.** *Ưu:* chỉ đụng 1 repo, 1 component kit và 1 secret. Auth giữ nguyên. Service worker không cache gì nên không có PII trên máy. Phương án duy nhất ghi sẵn kết quả "chưa kết luận được". *Nhược:* giá trị trực tiếp thấp, khó đem ra demo bán hàng. Đang *giả định* đăng nhập trong app iOS đã cài vẫn chạy, chưa kiểm. Chưa tính tải lên pool DB.
- **B.** *Ưu:* đúng nhóm người trả tiền. Thiết kế kỹ thuật cẩn thận nhất: spike đăng nhập iOS, test 50 push dồn dập, khóa khi để lâu không dùng, kiểm MFA trước thao tác nhạy cảm. Có cảnh báo DMC đổi giá và cảnh báo Studio. *Nhược:* phạm vi thực tế khoảng 6–8 phiên chứ không phải 3–4, đụng 4 repo. Nếu đại lý không nối WhatsApp/SMS vào CRM thì inbox trên điện thoại trống trơn.
- **C.** *Ưu:* đây là thứ thị trường thật sự bán (mTrip, Vamoos, Travefy, YouLi). Lớn lên theo số đại lý × chuyến × khách. Dễ demo nhất. *Nhược:* nặng nhất về kỹ thuật và pháp lý: thêm dữ liệu cá nhân của khách, sửa contract Booking, nhiều manifest trên chung một origin dễ đụng nhau trên iOS. Link trong e-mail mở bằng Safari chứ không mở app đã cài. Không có giá trị gì cho tới khi có chuyến thật khởi hành.

**Người thắng: A, có ghép thêm ý hay của B và C** (chi tiết ở mục 4).

---

## 4. Phương án đề xuất chi tiết

### 4.1 Người dùng
- **Chính:** thành viên đại lý pilot (owner, agent, assistant) hay phải trả lời khách ngoài giờ.
- **Phụ, chỉ đo:** khách du lịch của đại lý đó, những người đã nhận link "My trip".
- **Không nhắm tới lúc này:** nhân viên AA (CIS, Booking), DMC, khách vãng lai TripPlanner, khách xem website.

### 4.2 Tính năng MVP (Phase 0–1)
1. **Đo trước khi làm (Phase 0):** bộ đếm không chứa PII cho PWA "My trip" (cài, mở ở chế độ standalone, xem bản offline). Rà giao diện 390 px cho 3 luồng phone: bell, trả lời hội thoại (kèm AI draft và AiNotice), đánh dấu task xong. Lấy số nền: thời gian trả lời đầu tiên (trung vị), số hold hết hạn mà không ai xử lý, tỉ lệ mở e-mail nhắc hiện tại nếu đo được.
2. **Cài agency web như app:** manifest trên host `portal.`, tên sản phẩm của AA. Thương hiệu đại lý hiện sau khi đăng nhập qua brand token của kit. Có hướng dẫn "Thêm vào màn hình chính" cho iOS.
3. **Service worker chỉ để nhận push:** phạm vi hẹp, **không có fetch handler, không dùng Cache Storage**. Có test khẳng định số cache bằng 0.
4. **Bật cảnh báo theo từng thiết bị:** chỉ hỏi quyền sau khi người dùng bấm (iOS bắt buộc). Có danh sách thiết bị kèm nút "Gỡ thiết bị này". Giới hạn số thiết bị mỗi người. Subscription bị xóa khi đăng xuất, khi bị gỡ khỏi đại lý, hoặc khi push service trả 404/410.
5. **6 loại cảnh báo, mỗi loại bật tắt riêng:** tin nhắn khách mới; task "trả lời trong 2 giờ" sắp trễ; hold sắp hết hạn; khách báo đã chuyển khoản; sự cố chuyến từ AA; **DMC đổi giá trên quote hoặc hold** (theo quyết định 04/12 là "áp dụng ngay và báo đại lý").
6. **Chữ trên màn hình khóa luôn chung chung** ("Có tin nhắn khách mới", "Hold sắp hết hạn trong 2 giờ"): không tên, không số tiền, **không mã chuyến, không tên kênh**. Payload chỉ có id và key thông điệp, chữ lấy từ catalogue EN/VI. Bấm vào thì mở trang bên trong, phải có phiên đăng nhập bình thường.
7. **Giờ im lặng và loại cảnh báo mặc định:** owner đại lý chỉnh trong Settings. Giá trị mặc định của nền tảng chỉnh trong admin (không hard-code).
8. **Endpoint nhẹ `GET /crm/v1/mobile/today`** (cache ngắn, key theo tenant + member) để nhiều điện thoại mở cùng lúc sau một đợt push không làm nghẽn pool `crm_app`.
9. **Sổ giao nhận không PII** (loại, đã gửi, lỗi, đã bấm) để tính chỉ số. Bell, task và e-mail vẫn là nguồn chính. Push chỉ là tiện ích, không cam kết SLA.
10. **Phần rẻ cho khách du lịch trên "My trip":** nút liên hệ đại lý 1 chạm (WhatsApp, Zalo, LINE, điện thoại, e-mail, lấy từ kênh BYO của đại lý) và nút "Thêm cả chuyến vào lịch" (.ics tạo ở client, không tên, không số tiền). Không thêm bảng, không thêm push.

### 4.3 Tính năng sau
- **Phase 2:** cảnh báo Studio ("tour ngừng, trang vẫn đang hiện", "đưa trang lên lại"); làm sớm nhất có thể vì Studio là gói *mọi* đại lý đều có. Cảnh báo lead mới đến nhanh hơn (webhook có ký, hoặc rút ngắn chu kỳ pull và cho chỉnh trong admin). Push cho khách du lịch (nhắc thanh toán, hạn ký, đổi lịch, sự cố) mang tên đại lý, chỉ bật khi luật sư đã duyệt và đại lý tự bật. Manifest riêng cho từng đại lý trên "My trip" (sau khi thử phạm vi URL để tránh đụng nhau trên iOS). Danh sách trường của voucher offline (không tên, không giá) và trường điểm đón từ Booking.
- **Phase 3 (chỉ khi staff yêu cầu):** push cho CIS My work và sự cố, cho duyệt Booking (thêm `GET /booking/my-work/items`). Việc riêng, không phải app: link ký có hạn để DMC tự xác nhận hoặc từ chối.
- **Cổng native:** một app Expo duy nhất mang tên AA cho thành viên đại lý (chọn đại lý sau khi đăng nhập). **Không bao giờ** làm app store white-label cho khách du lịch.

### 4.4 Kiến trúc
- **Auth:** giữ nguyên: confidential client `partner-web`, PKCE, MFA, cookie niêm phong, BFF. **Phải spike ở Phase 0:** đăng nhập managed-login của Cognito ngay trong app iOS đã cài (app này có kho cookie riêng). Phương án dự phòng: mở đăng nhập bằng trình duyệt hệ thống rồi deep-link quay lại. Thêm kiểm soát phiên trên điện thoại: tự khóa khi để lâu (thời gian chỉnh trong admin), kiểm lại độ mới của MFA trước khi đánh dấu đã nhận tiền hoặc xem thông tin liên hệ, nút "Đăng xuất mọi thiết bị" xóa luôn subscription.
- **API dùng lại:** nguồn sự kiện đã có sẵn: bell item trong `crm.metric_event`, tạo task (inquiry reply, `aa_incident` từ `booking.b2b.v1 departure.incident`), lịch hết hạn hold. Route mới: `POST/DELETE /crm/v1/push/subscriptions`, `GET/PUT /crm/v1/push/preferences`, `GET /crm/v1/mobile/today`. Mỗi route có 1 dòng trong BFF allow-list và test kèm theo. Tenant và member luôn lấy từ `tenant_tx`, không bao giờ lấy từ client.
- **Push:** job mới `push_fanout` trong `crm.job`. Job này: chống gửi trùng theo (sự kiện, member); áp giờ im lặng; gửi rải thời gian (jitter); có trần theo tenant và theo member; xóa subscription khi gặp 404/410, lùi lại khi gặp 429. **Allowlist host của push service** (FCM, Apple web push, Mozilla, Windows) và chặn dải IP nội bộ hoặc metadata, vì endpoint do client tự khai nên có nguy cơ SSRF. Payload mã hóa theo RFC 8291. Khóa VAPID nằm ở Secrets Manager theo từng môi trường, chỉ task CRM api được đọc. Không dùng SNS hay Pinpoint (Pinpoint đã hết hỗ trợ ngày 30/10/2026).
- **Offline:** phía đại lý không có offline (vì mô hình reveal có audit). "My trip" giữ nguyên quy tắc của AA-954.
- **White-label:** nhân viên đại lý dùng sản phẩm AA nên manifest mang tên AA là đúng. Phía khách du lịch giữ vỏ "My trip" chung, tiêu đề thông báo dùng tên đại lý, không có chữ AA.
- **UI kit (ADR 0016):** gợi ý cài đặt, nút "Bật cảnh báo", panel cài đặt thông báo và chuỗi EN/VI làm 1 lần trong kit core của CIS, rồi sync sang Partner (sau này sang Booking và CIS admin). Service worker và phần gửi push là code của app.
- **Quyền theo gói:** feature key `crm.agent_push` (sau này thêm `crm.traveller_push`) trong `tenant.entitlements.v1`. App kiểm key, không kiểm tên gói.
- **Quan sát:** số tổng hợp (chỉ đếm) ở `/crm/ops/v1` và một ô trong CIS Tenant 360.
- **Về sau:** nếu CIS và Booking cũng dùng push thì gom phần gửi push thành một "push core" vendored, có guard so khớp từng byte như AI gateway core, để sửa lỗi 1 lần thay vì 3 PR.

### 4.5 Việc backend theo từng repo
- **AA-Partner (phần lớn việc):** migration `crm-0NN` tạo `push_subscription` và `push_preference` (FORCE RLS, grant, có trong danh sách erase, có trong export portability, tự xóa sau 90 ngày không gửi thành công), áp qua DB Migrate trước khi merge code. Thêm route, job `push_fanout`, endpoint `mobile/today`, manifest và service worker, thẻ cài đặt, BFF allow-list, bộ đếm cho My trip, nút liên hệ và .ics. Test: RLS, payload không PII (lint trong CI), cache bằng 0, erase, E2E với **push service giả lập trong CI**. Cập nhật `CONTEXT.md` và implementation notes.
- **AA-CIS-App:** component kit core cùng key EN/VI rồi kit-sync. Feature key. Giá trị mặc định trong settings registry. Ô adoption trên Tenant 360. Phase 2: đọc thông báo tenant qua M2M (hoặc event outbox `tenant.notification.v1`) và trạng thái đã đọc theo từng member.
- **AA-Booking:** kiểm tra, thêm nếu thiếu, event trong `booking.b2b.v1` cho "DMC đổi net trên quote/hold của đại lý" và "hold sắp hết hạn". Chỉ là event, không có code mobile.
- **AA-TripPlanner-Web:** MVP không có việc gì. Phase 2: lead đến nhanh hơn (phần lớn cấu hình phía CRM). Nên có một đợt rà chất lượng mobile web cho planner.
- **AA-CIS-Infra:** 1 secret VAPID cho mỗi môi trường, IAM chỉ cho task CRM api, CloudFront `no-cache` cho file service worker. Module `aa-prod` có sẵn secret này.
- **AA-Website:** không có việc. Không được nhắc tới app.
- **Repo gốc:** ADR hệ sinh thái "Mobile: web trước, Web Push, native chỉ qua cổng đo đạc". Một dòng trong backlog và `plan.json`. Đoạn chữ về quyền riêng tư và sub-processor gửi luật sư. Thêm mục kiểm soát thiết bị cá nhân (BYOD) vào ISMS. Thêm bước cài lại và đăng ký lại push vào runbook Go-real. Runbook hỗ trợ cài đặt và gỡ thiết bị.

---

## 5. Tính khả thi

**Đội:** khả thi cao với 1 tech lead và agent. *Ước tính* (không phải số đo): Phase 0 khoảng 1 phiên, Phase 1 khoảng 3–4 phiên kể cả phần ghép thêm, tổng 4–6 phiên. Toàn bộ dùng mẫu CRM đã có: job kind, template RLS, dòng BFF, test service worker kiểu AA-954. Phần agent **không tự làm được**: thử push trên máy thật. Tech lead cần 1 iPhone (iOS 16.4 trở lên) và 1 Android, ước khoảng 1–2 giờ mỗi lần đổi service worker hoặc phần gửi push. Ngoài ra phải review PR migration và PR auth (thuộc loại rủi ro, cần agent review độc lập trước khi merge).

| Rủi ro | Giảm thế nào |
|---|---|
| **Store review** | Chưa nộp store. Nếu sau này làm thì chỉ 1 app mang tên AA cho thành viên đại lý, nên Apple 4.2.6/4.3 không áp dụng. Không làm app white-label cho khách (vùng xám 4.2.6) |
| **iPhone khó dùng** (phải thêm vào màn hình chính, khoảng 5 thao tác, không có nút gợi ý cài) | Đo Android và iOS riêng. Gợi ý cài đúng lúc cần (ngay sau lần đầu trễ task 2 giờ). Hỏi trước xem đại lý pilot dùng máy gì (ở Đông Nam Á có thể đa số là Android). "Người dùng iOS muốn mà không cài được" là một điều kiện mở cổng native |
| **Quyền riêng tư** | Push service (Apple, Google, Mozilla, trụ sở Mỹ) trở thành sub-processor mới. Payload chỉ có id, có test chặn. Phải báo đại lý (controller) trước khi thêm sub-processor theo DPA. Luật sư xem nghĩa vụ chuyển dữ liệu ra nước ngoài theo luật dữ liệu cá nhân Việt Nam và PDPA Thái Lan. Chữ trên màn hình khóa luôn chung chung |
| **Multi-tenant** | Tenant chỉ lấy từ `tenant_tx`. Cache `mobile/today` dùng key tenant + member, có test. Allowlist host push chống SSRF. Giới hạn số thiết bị mỗi member và ghi audit sự kiện đăng ký, hủy |
| **Mất hoặc dùng chung điện thoại** | Tự khóa khi để lâu, kiểm MFA trước thao tác nhạy cảm, đăng xuất mọi thiết bị, không cache dữ liệu. Thêm mục BYOD vào ISMS: khóa màn hình, phiên bản OS tối thiểu, quy trình khi mất máy |
| **Pool DB nhỏ** | Gửi có jitter và trần theo tenant. Endpoint `mobile/today` nhẹ. Cổng thoát Phase 1 là test 50 push dồn dập mà pool không nghẽn |
| **Bảo trì** | PWA không miễn phí: trình duyệt và OS đổi hành vi push, phải đánh version service worker, kit-sync. *Ước* 1–2 phiên/năm. Có test CI kèm checklist kiểm máy thật định kỳ |
| **Tín hiệu mỏng** | Ghi sẵn kết quả "chưa kết luận được". Kèm phỏng vấn có cấu trúc và ghi nguyên văn mọi yêu cầu "muốn có app" |
| **Chuyển từ Dev sang prod** | Lượt cài, subscription và passkey gắn với origin, nên khi lên prod mọi người phải cài lại và bật lại. Ghi vào runbook Go-real, thông báo trước cho đại lý. Coi số adoption bị reset là chuyện đã biết trước |
| **Tranh thời gian với M5 và M-PILOT** | Không chạy cùng tuần tách module Terraform. Không bao giờ để việc này chặn ngày 1 của pilot. Lưu ý: pilot dùng dữ liệu thật có thể kích hoạt quy tắc "tech lead duyệt trước mọi PR migration và auth" |
| **Hỗ trợ người dùng** | Runbook ngắn: hướng dẫn cài trên iOS, xử lý khi không nhận được push, gỡ thiết bị. Ai là người phụ trách hỗ trợ phải ghi rõ |

---

## 6. Chi phí (USD)

| Khoản | Một lần | Hằng tháng | Cần tech lead duyệt riêng? |
|---|---|---|---|
| Secret VAPID trong Secrets Manager (Dev, sau thêm prod) | 0 | khoảng 0,40 mỗi môi trường (khoảng 0,80 khi có prod) | **Có**: khoản AWS trả phí mới, duyệt từng khoản |
| Push qua Apple, Google, Mozilla | 0 | 0 | **Có** (không tốn tiền, nhưng là bên xử lý dữ liệu mới) |
| pywebpush, service worker | 0 | 0 | Không |
| ECS, RDS | 0 | không đổi đáng kể ở quy mô pilot (*ước tính*) | Không |
| Máy test (chỉ khi chưa có sẵn) | khoảng 300–600 (*ước tính*: 1 iPhone cũ và 1 Android tầm trung) | 0 | Có, nếu phải mua |
| Kênh dự phòng gửi cảnh báo qua WhatsApp (BYO Twilio của đại lý) | 0 cho AA | đại lý trả | Đại lý quyết |
| Zalo OA/ZNS cho cảnh báo | **chưa đánh giá** (có phí, phải duyệt template) | ? | Có, nếu muốn xét |

**Nếu sau này mở cổng native** (chỉ khi được duyệt): Apple Developer 99 USD/năm (cần số D-U-N-S miễn phí), Google Play 25 USD một lần, EAS miễn phí hoặc 19 USD/tháng cộng phí dùng (gói Production 199 USD/tháng), Expo push miễn phí, Mapbox mobile miễn phí dưới 25k MAU. Năm đầu khoảng 124–352 USD tiền mặt. Chi phí chính nằm ở công bảo trì: cập nhật OS hằng năm, Android bắt target API 36 từ 31/08/2026. Tài khoản Apple/Google là tài nguyên mới cấp tổ chức, **phải hỏi trước**. Để so sánh: các agency báo giá MVP đa nền tảng khoảng 25–60K USD và phí bảo trì 15–25%/năm. Đây là số từ chính người bán dịch vụ.

---

## 7. Kế hoạch dự kiến theo giai đoạn

Ngày pilot và ngày go-live chưa đặt, nên các mốc dưới đây tính tương đối.

| Giai đoạn | Thời gian | Bàn giao | Tiêu chí qua cổng |
|---|---|---|---|
| **Phase 0: Đo và spike** | Tuần 1–2 (sớm nhất khoảng 07/12–18/12, sau khi M-PILOT đóng) | Bộ đếm cho My trip. Rà 390 px cho 3 luồng. Số nền (thời gian trả lời đầu tiên, hold trễ, e-mail nhắc). **Spike đăng nhập trong app iOS đã cài** và test push trên 1 iPhone, 1 Android. Hỏi máy và thói quen chat của đại lý pilot. Kịch bản phỏng vấn, kể cả câu "có sẵn lòng trả tiền không, ở gói nào". Nháp ADR. Đưa 2 khoản cần duyệt | Push thử đến trong 60 giây trên 2 máy. Đăng nhập iOS chạy được, hoặc phương án dự phòng chạy được. ADR đã merge. Có câu trả lời về secret và sub-processor. *Nếu iOS hỏng hẳn thì lập lại kế hoạch trước khi viết code MVP* |
| **Phase 1: Cảnh báo cho đại lý** | Tuần 3–5, xong trước hoặc trong tuần 1 của pilot, không trùng tuần tách Terraform | Migration, route, `push_fanout` với 6 loại cảnh báo, `mobile/today`, service worker không cache, manifest, component kit, secret qua Infra, nút liên hệ và .ics trên My trip, ô adoption, feature key, test (kể cả mock push trong CI), docs | Deploy Dev, rollout COMPLETED, verify live. Thành viên đại lý rehearsal nhận đủ 6 loại trên Android và iPhone đã cài. Bấm vào mở đúng trang. Đăng xuất hoặc bị gỡ khỏi đại lý thì subscription bị xóa. 50 push dồn dập không làm nghẽn pool. CI xanh (không PII, cache bằng 0, SSRF allowlist) |
| **Đo trong pilot** | Tuần 2–8 của pilot (tối đa 8 tuần theo d16) | Onboarding: **nối kênh WhatsApp/SMS/mailbox vào CRM**, cài và bật trên máy từng người. Mỗi tuần 1 dòng tổng hợp chỉ số. Phỏng vấn ở tuần 4 và cuối pilot. Bật kênh dự phòng WhatsApp nếu đến tuần 4 tỉ lệ bật dưới 30% | Ghi vào `plan.json` một trong ba kết quả: **THÀNH CÔNG / CHƯA KẾT LUẬN / KHÔNG CÓ NHU CẦU** |
| **Mang lên prod** | Song song với việc dựng `aa-prod` (bắt đầu muộn nhất tuần 3 của pilot) | Khóa VAPID riêng cho prod, migration trong baseline prod, bước cài lại và đăng ký lại trong runbook Go-real, chữ sub-processor trong DPA | Checklist go-live có các mục push. Smoke test prod gửi đủ các loại. Không dùng lại khóa Dev |
| **Phase 2** (khi THÀNH CÔNG hoặc CHƯA KẾT LUẬN) | Go-live → +6 tuần | Cảnh báo Studio. Lead đến nhanh hơn. Push cho khách (sau khi luật sư duyệt, đại lý tự bật). Manifest riêng từng đại lý. Thiết kế voucher offline | Cảnh báo Studio chạy end-to-end với một tour ngừng giả lập. Push cho khách chỉ chạy ở đại lý đã bật và đã có chữ quyền riêng tư được duyệt |
| **Cổng native** | Go-live + 8 tuần | Memo 1 trang có số đo. Native chỉ làm khi đạt **≥ 2** điều kiện: ≥ 3 đại lý live với ≥ 40% thành viên dùng cảnh báo hằng tuần; ≥ 2 đại lý báo bước "thêm vào màn hình chính" trên iOS là rào cản; có nhu cầu thiết bị mà web không đáp ứng được; đại lý ra quyết định mua dựa trên việc có app store | Quyết định ghi vào ADR và `plan.json`. Không tạo tài khoản Apple/Google trước khi có quyết định và có cái gật đầu về chi phí |

---

## 8. Chỉ số thành công và điểm dừng

**Lưu ý:** mẫu chỉ có 1 đại lý với vài người, nên các con số dưới đây là *tín hiệu*, không có ý nghĩa thống kê. Mỗi chỉ số đi kèm ghi chép định tính.

**Chỉ số:**
- **Bật cảnh báo:** ≥ 60% thành viên đang hoạt động bật trên ít nhất 1 máy trong vòng 2 tuần (Android ≥ 70%; iOS ≥ 40% là "dùng được").
- **Tốc độ:** thời gian trả lời đầu tiên (trung vị) giảm ≥ 30% so với số nền. Tỉ lệ task 2 giờ xong đúng hạn tăng ≥ 20 điểm.
- **Không lỡ hạn:** 0 hold hết hạn mà không ai xử lý trong lúc cảnh báo đang bật.
- **Thu kênh (phép thử của cả giả thuyết):** ≥ 70% tin nhắn của khách vào được inbox CRM chứ không nằm trong WhatsApp cá nhân của agent.
- **Sức khỏe push:** gửi thành công ≥ 95%, từ lúc có sự kiện đến lúc máy nhận < 60 giây (trung vị), tỉ lệ tắt cảnh báo < 20% sau 4 tuần, tỉ lệ bấm ≥ 25% với cảnh báo tin nhắn và sự cố.
- **Khách du lịch (chỉ đo):** ≥ 25% khách đã đặt chuyến cài "My trip". Bản offline được xem ở ít nhất một nửa số chuyến đang diễn ra.
- **Thương mại:** ít nhất 1 đại lý pilot hoặc tiềm năng nêu tính năng này là lý do chọn CRM. Có câu trả lời ghi lại về mức sẵn lòng trả tiền.
- **An toàn và chi phí:** 0 PII trong payload hoặc cache (CI kiểm). 0 lần nghẽn pool do push. Chi phí tăng thêm ≤ 1 USD/tháng.

**Điểm dừng:**
- **KHÔNG CÓ NHU CẦU:** tỉ lệ bật < 20%, hoặc thời gian trả lời không đổi. Để push ở mức bảo trì, **không làm native**.
- **Thu kênh < 30%:** push cho tin nhắn gần như vô nghĩa. Chuyển sang kênh WhatsApp của chính agent, hoặc dừng mở rộng.
- **Spike iOS thất bại ở Phase 0:** chỉ làm cho Android, hoặc mở lại đánh giá Expo, trước khi viết code.
- **Pilot không bắt đầu trong khung thời gian:** giữ code trên Dev, không mở rộng, đo lại với 3 đại lý đầu tiên sau go-live.
- **Job push gây sự cố:** tắt bằng feature key, quay về bell và e-mail.

---

## 9. Quyết định cần tech lead chọn

1. **Làm bản web trước, chưa làm app trên App Store/Google Play?** Nhân viên đại lý nhận thông báo qua trình duyệt trên điện thoại, chưa tốn tiền tài khoản store. *Đề xuất: đồng ý.*
2. **Duyệt khoản khoảng 0,40 USD/tháng mỗi môi trường, và cho phép thông báo đi qua máy chủ push của Apple/Google/Mozilla?** Nội dung gửi qua đó chỉ là mã, không có tên hay số tiền của khách. *Đề xuất: đồng ý.*
3. **Thời điểm bắt đầu:** sau khi xong các việc pilot đang dở (MFA, ISMS, key ceremony) và tránh tuần tách module Terraform cho prod? *Đề xuất: đồng ý, Phase 0 sớm nhất khoảng 07/12.*
4. **Thêm luôn vài thứ nhỏ cho khách du lịch trên trang "My trip"** (nút nhắn đại lý qua WhatsApp/Zalo/LINE, nút thêm chuyến vào lịch)? Gần như không tốn công, có cái để demo. *Đề xuất: có. Push cho khách thì chờ luật sư duyệt.*
5. **Chỉ xét làm app store sau go-live 8 tuần**, khi có số đo và đạt ít nhất 2 điều kiện ở mục 7. Trước đó không tạo tài khoản Apple/Google. *Đề xuất: đồng ý.*

---

## 10. Nguồn tham khảo

**Thị trường và vendor** (phần lớn là tài liệu marketing của vendor, chưa kiểm chứng độc lập):
- https://www.mtrip.com/best-travel-agency-apps-2026/
- https://www.mtrip.com/best-tour-operator-app-2026/
- https://amadeus.com/en/travel-sellers/products/hey-mobile-app
- https://www.vamoos.com/for-travel-companies/pricing
- https://go.youli.io/mobile-app
- https://www.kuonitumlare.com/about-us/digital-tools/partners-mobile-application

**Tín hiệu ngược (người dùng chuộng kênh nhắn tin hơn app):**
- https://www.destination.com/news/hotels-abandon-app-first-strategy-low-adoption-rates
- https://www.phocuswire.com/whatsapp-travel-brands-meta-communication
- https://eviivo.com/blog/eviivo-survey-communication-preferences/
- https://www.ttgmedia.com/business-advice/how-can-travel-agents-offer-247-whatsapp-service-without-burning-out
- https://chartmogul.com/blog/desktop-still-king-mobile-b2b-saas
- https://e.vnexpress.net/news/tech/tech-news/whatsapp-viber-emerge-as-vietnam-s-two-most-downloaded-applications-5001483.html
- https://www.lycorp.co.jp/en/story/20251205/line_thailand.html

**PWA, push, store:**
- https://webkit.org/?p=13878 (web push trên iOS 16.4)
- https://webkit.org/blog/14403/updates-to-storage-policy/
- https://developer.apple.com/app-store/review/guidelines/ (4.2, 4.2.6, 4.3, 4.8, 5.1.1(v))
- https://developer.apple.com/support/offering-account-deletion-in-your-app/
- https://support.google.com/googleplay/android-developer/answer/13327111
- https://developer.android.com/google/play/requirements/target-sdk
- https://docs.aws.amazon.com/pinpoint/latest/userguide/migrate.html (Pinpoint hết hỗ trợ)

**Native (nếu mở cổng):**
- https://docs.expo.dev/guides/dom-components/
- https://docs.expo.dev/tutorial/eas/multiple-app-variants/
- https://expo.dev/pricing
- https://docs.expo.dev/guides/authentication/
- https://docs.aws.amazon.com/cognito/latest/developerguide/using-pkce-in-authorization-code.html
- https://ionic.io/blog/announcing-capacitor-8
- https://www.mapbox.com/pricing
- https://maplibre.org/maplibre-react-native/docs/setup/expo

**Chi phí và bảo trì** (số do các agency bán dịch vụ đưa ra):
- https://www.tekrevol.com/blogs/mvp-development-cost/
- https://kolonell.com/en/blog/native-app-vs-web-app-cost-b2b-2026
- https://www.cmarix.com/blog/app-maintenance-cost/

**Tài liệu nội bộ đã đọc** (trong workspace): `docs/adr/0019-b2b-only-ecosystem-model.md`, `docs/adr/0016-one-design-system-guarded-kit-copies.md`, `docs/ecosystem-architecture.md`, `docs/research/partner-crm-spec.md`, `docs/ops/go-live/checklist.yaml`, `apps/AA-Partner/CONTEXT.md` (mục CRM-24b offline PWA), cùng `CONTEXT.md` của từng app.

---

## Quyết định của tech lead (05/12/2026, S305)

Đồng ý cả 5 quyết định ở mục 9: (1) web trước, chưa làm app store; (2) duyệt khoảng 0,40 USD/tháng mỗi môi trường và push service của Apple/Google/Mozilla làm bên xử lý (payload chỉ có mã); (3) Phase 0 sau các việc pilot đang dở, sớm nhất khoảng 07/12; (4) thêm nút liên hệ đại lý và nút thêm vào lịch trên "My trip", push cho khách chờ luật sư; (5) chỉ xét app store sau go-live + 8 tuần.
