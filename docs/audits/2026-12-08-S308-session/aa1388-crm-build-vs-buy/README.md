---
id: ARCH-06-partner-s308-crm-build-vs-buy
title: "CRM cho đại lý: tự xây (AA-Partner) so với Salesforce và HubSpot"
description: "Bản tư vấn cho tech lead (S308, 08/12/2026): so sánh CRM tự xây với Salesforce (Sales Cloud + Partner Cloud) và HubSpot (Sales Hub + portal) theo luồng B2B, tích hợp, chi phí mỗi seat, thời gian tới pilot, dữ liệu, cách ly đại lý, AI, ngôn ngữ; khuyến nghị giữ CRM tự xây."
type: report
status: draft
owner: nghiep
audience: [cto, engineer, agent]
applies_to: [aa-partner, aa-booking, aa-cis-api, ecosystem]
last_reviewed: 2026-12-08
review_every_days: 90
related: [AA-1388, AA-1206, ARCH-06-partner, docs/research/partner-crm-spec.md, docs/adr/0010-aa-partner-app.md, docs/adr/0024-contract-driven-b2b-policies.md, docs/audits/2026-12-04-S304-session/meeting-decisions.md]
---

# CRM cho đại lý: tự xây hay mua Salesforce / HubSpot (S308, 08/12/2026)

Bản tư vấn cho tech lead. Nguồn yêu cầu: chị Thư hỏi trên Jira PR-35 (mục 2, ngày 07/12) có nên dựng CRM cho đại lý trên
Salesforce hoặc HubSpot không. Buổi họp 04/12 đã chốt "CRM tự xây từ đầu" nhưng chưa có bản so sánh viết ra; bản này bù
phần đó. Giá và giới hạn của hai hãng chỉ lấy từ trang công khai của hãng, đọc ngày **08/12/2026** (mục 9). Số nào hãng
không công bố thì ghi "không công bố".

## 1. Kết luận ngắn

**Khuyến nghị: giữ CRM tự xây (AA-Partner), không chuyển sang Salesforce hay HubSpot.** Lý do chính, theo thứ tự quan trọng:

1. **Hợp luồng B2B.** Báo giá AA, giữ chỗ 48 giờ, xác nhận sau cọc, hoá đơn cọc / số dư, giá AA theo đại lý, gói nội
   dung từ CIS và lớp lọc tự động giữa DMC và đại lý đều là luật riêng của AA. Cả hai hãng không có sẵn những thứ này; phải
   dựng lại bằng object tuỳ biến, luồng tự động và một dịch vụ trung gian. Dịch vụ trung gian đó vẫn chạy trên AWS của AA,
   nên mua hãng không bỏ được phần backend của mình.
2. **Quyền riêng tư theo kiến trúc.** Spec CRM hứa "AA không bao giờ thấy khách của đại lý là ai". AA-Partner làm điều đó
   bằng khoá mã hoá riêng từng đại lý và chặn ở tầng cơ sở dữ liệu. Trong một org Salesforce hay một tài khoản HubSpot do
   AA đứng tên, quản trị viên AA về nguyên tắc xem được mọi bản ghi; lời hứa đó khó giữ.
3. **Chi phí.** Ở quy mô 50 đại lý × 3 người, giá niêm yết là khoảng **47.000–50.000 USD/năm** (Salesforce Partner
   Cloud) hoặc **164.000–274.000 USD/năm** (HubSpot Sales Hub Pro / Enterprise, mọi người dùng chung một tài khoản AA).
   AA-Partner chủ yếu tốn hạ tầng AWS, ước **1.500–4.000 USD/năm** ở quy mô đó, cộng chi phí AI theo lượt dùng. Spec định
   vị CRM là **miễn phí cho đại lý**, nên phí seat của hãng sẽ là chi phí AA tự gánh.
4. **Thời gian tới pilot.** AA-Partner đã chạy trên Dev với cả luồng B2B. Đi đường hãng phải dựng lại từ đầu, ước
   **8–16 tuần**, và AA chưa có người quản trị hay lập trình Salesforce / HubSpot.

Việc đã bỏ công (khoảng 6,5 tuần, 623 commit) **không** phải lý do giữ. Lý do là phần **còn lại** để tới pilot nhỏ hơn
nhiều so với dựng lại trên nền hãng (mục 6).

## 2. Bảng tóm tắt

| Tiêu chí | A. Tự xây (AA-Partner) | B. Salesforce (Sales Cloud + Partner Cloud) | C. HubSpot (Sales Hub + portal) |
|---|---|---|---|
| Hợp luồng B2B (báo giá, giữ 48 h, xác nhận, cọc / số dư, giá AA, nội dung CIS, lọc DMC ↔ đại lý) | **Có sẵn**, đang chạy trên Dev | Không có sẵn; dựng bằng object tuỳ biến + Flow / Apex + dịch vụ trung gian | Không có sẵn; object tuỳ biến chỉ có ở gói Enterprise (tối đa 10 object); portal của HubSpot chỉ hiện ticket |
| Công tích hợp với Booking / CIS | Đã xong (gọi API `booking.b2b.v1`, `catalog.http.v1` và các feed tenant) | Lớn: dịch vụ trung gian giữ token M2M, đọc feed sự kiện, chống gửi trùng, hàng đợi khi Booking lỗi | Lớn, như B; luồng tự động của HubSpot không thay được dịch vụ trung gian |
| Giá niêm yết, pilot (9 người đại lý), USD/năm | ~300 hạ tầng Dev hôm nay; ước 600–1.800 khi lên prod | 5.100–7.380 (+ phí triển khai, không công bố) | 13.380–14.700 (Pro, gồm phí onboarding) hoặc 23.300 (Enterprise) |
| Giá niêm yết, 50 đại lý (150 người), USD/năm | Ước 1.500–4.000 hạ tầng + AI theo lượt | 47.400–49.680 (PRM) hoặc ~92.400–94.680 (PEM) | 164.160–182.400 (Pro) hoặc 273.600 (Enterprise) |
| Thời gian tới pilot (riêng phần CRM) | ~0–2 tuần (làm nốt việc đang mở) | Ước 8–16 tuần + tuyển / thuê người biết Salesforce | Ước 8–16 tuần |
| Sở hữu dữ liệu, khoá chặt, xuất dữ liệu | Dữ liệu trong DB của AA; xuất ZIP theo đại lý / theo khách đã có | Dữ liệu ở hạ tầng Salesforce; xuất hằng tuần (Enterprise trở lên); logic tuỳ biến (Apex, Flow) không mang đi được | Dữ liệu ở trung tâm dữ liệu HubSpot (Mỹ, EU, Canada, Úc; **không có châu Á**); logic tuỳ biến không mang đi được |
| Cách ly giữa các đại lý | RLS FORCE theo tenant + khoá riêng từng đại lý; AA không đọc được danh tính khách | Chia quyền theo tài khoản đối tác: tách được giữa các đại lý, nhưng admin AA thấy hết | Chia theo team / người sở hữu bản ghi; super admin AA thấy hết |
| AI | AI gateway của AA, lọc dữ liệu cá nhân trước khi gọi model, sổ chi phí, trần chi phí sửa được trong admin | Agentforce: add-on 150 USD/người/tháng, hoặc Flex Credits 500 USD / 100.000 credit (~0,10 USD mỗi action) | Breeze: credit kèm gói (500 / 3.000 / 5.000 mỗi tháng), 0,01 USD/credit; Customer Agent 0,50 USD mỗi hội thoại giải quyết xong |
| Tiếng Việt / Anh | Có cả hai (EN mặc định, VI khi chọn) | Tiếng Việt là "end-user language" (dịch phần lớn màn hình người dùng, không dịch hết trang cài đặt); chưa đọc được trang help chính thức hôm nay | Giao diện HubSpot **không** có tiếng Việt; portal hỗ trợ chỉ một ngôn ngữ |
| Phần còn lại phải làm | Đợt sửa giao diện theo hành trình (13 issue con), các lát ADR 0024 phía Booking, gửi mail M365 | Gần như toàn bộ phần CRM, cộng dịch vụ trung gian | Như B |

## 3. Ba phương án được hiểu thế nào

- **A. Tự xây (hiện tại).** AA-Partner: API + worker + web trên ECS (cùng cluster với CIS), schema `crm` trên RDS chung,
  đăng nhập qua Cognito pool đối tác (MFA bắt buộc), nói chuyện với Booking và CIS qua hợp đồng API có phiên bản.
- **B. Salesforce.** Một org Salesforce của AA. Nhân viên AA dùng license Sales Cloud. Mỗi người của đại lý là một
  "member" Partner Cloud (Partner Relationship Management, PRM) đăng nhập vào một site Experience Cloud. Phương án phụ: mỗi
  đại lý tự mua Salesforce riêng và AA viết gói kết nối. Phương án phụ này khó với 50 org khác nhau và không còn là "CRM AA
  tặng đại lý".
- **C. HubSpot.** HubSpot không có module quản lý đối tác (PRM) riêng; các bên thứ ba bán app PRM trên marketplace.
  Portal có sẵn của HubSpot (Service Hub Pro trở lên) chỉ hiện ticket và chỉ một ngôn ngữ, nên không làm được cổng đại lý.
  Còn hai cách: (C1) người của đại lý dùng seat trong tài khoản HubSpot của AA; (C2) mỗi đại lý tự dùng HubSpot riêng
  (Free / Starter) và AA viết app kết nối đẩy báo giá, giữ chỗ, hoá đơn vào đó. Bảng giá ở mục 5 tính cả C1 và C2.

## 4. So sánh theo tiêu chí

### 4.1 Hợp luồng B2B (ADR 0024, ADR 0023, nguyên tắc "lớp trung gian tự chuyển tiếp")

Những gì luồng B2B của AA cần, và phía CRM tự xây đang có (theo `apps/AA-Partner/CONTEXT.md`):

| Bước | AA-Partner hôm nay | Salesforce / HubSpot cần làm thêm |
|---|---|---|
| Lấy giá AA theo đại lý (`GET /tariff`, add-on, điều khoản) | Có (contract `booking.b2b.v1` tới 1.17) | Gọi API Booking từ server hãng hoặc từ dịch vụ trung gian; dựng object giá |
| Báo giá → giữ chỗ 48 h → xác nhận sau cọc | Có: dòng AA chỉ tạo từ quote / hold / feed, hàng đợi khi Booking lỗi, khoá chống gửi trùng | Dựng lại từ đầu: trạng thái, hẹn giờ hết hạn giữ chỗ, chống trùng, thử lại |
| Giá cuối từ DMC, giữ chỗ ≥ 48 h sau khi đổi giá, 409 `final_quote_changed` | Có (crm-094, Booking #415 / Partner #480) | Dựng lại |
| Hoá đơn cọc / số dư, link thanh toán, "tôi đã trả", gia hạn giữ chỗ | Có (crm-024, crm-028) | Dựng lại; HubSpot có invoice / payment ở Starter trở lên nhưng không theo luật giữ chỗ của AA |
| Gói nội dung AA (prep pack, template) từ CIS | Có (`catalog.http.v1` `/aa-content`) | Dựng lại |
| Lọc tự động hai chiều DMC ↔ đại lý | Lọc chủ yếu ở Booking (không đổi theo phương án); CRM chỉ đọc kết quả đã lọc | Như nhau, nhưng thêm một chỗ nữa có thể lộ dữ liệu: org / tài khoản của hãng |

Nhận xét: phần khó nhất của luồng B2B (giá, giữ chỗ, lọc DMC) nằm ở **Booking**, không phụ thuộc phương án CRM. Đổi CRM
sang hãng chỉ thay phần giao diện và quy trình phía đại lý, mà đó lại là phần AA-Partner đã có.

### 4.2 Công tích hợp với AA-Booking và AA-CIS

CRM hiện dùng 6 hợp đồng API: `booking.b2b.v1`, `catalog.http.v1`, `tenant.membership.v1`, `tenant.entitlements.v1`,
`tenant.addons.v1`, `tenant.erasure.v1`; xuất `crm.ops.v1` cho admin CIS. Token máy-với-máy qua pool `aa-m2m`, một scope
mỗi lần gọi.

Với Salesforce hoặc HubSpot, AA vẫn phải chạy một **dịch vụ trung gian** để: giữ token M2M, đọc feed sự kiện của Booking,
khoá chống gửi trùng, hàng đợi khi Booking lỗi, ánh xạ tenant AA ↔ tài khoản đối tác của hãng. Tức là AA vẫn có backend
riêng phải bảo trì, cộng thêm phần cấu hình bên hãng (object, Flow / Apex, quyền, site portal). Đăng nhập cũng thành hai
hệ: Cognito (CIS, Booking, TripPlanner) và tài khoản của hãng, nên phải dựng SSO hoặc chịu hai mật khẩu.

### 4.3 Chi phí: xem mục 5

### 4.4 Thời gian tới pilot

- **A:** CRM đã chạy trên Dev cùng luồng B2B (giá cuối từ DMC đã chạy live trên Dev: 584,42 → 701,31 USD, crm-094).
  Pilot đang chờ những việc **chung cho mọi
  phương án**: môi trường prod, bộ hợp đồng với đại lý, điều khoản ADR 0024. Phần riêng của CRM: đợt sửa giao diện theo
  hành trình (epic AA-1206, 13 issue con), ước 0–2 tuần nếu xếp vào phiên.
- **B / C:** ước 8–16 tuần (ước của tác nhân, không phải số của hãng): mô hình dữ liệu, dịch vụ trung gian, site portal,
  bản dịch tiếng Việt, rà soát bảo mật, chuyển dữ liệu thử. Thêm thời gian tìm người biết nền tảng hoặc đối tác triển khai
  (giá dịch vụ triển khai không công bố).

### 4.5 Sở hữu dữ liệu, khoá chặt (lock-in), xuất dữ liệu

- **A:** dữ liệu nằm trong DB của AA trên acc2. Đại lý là bên kiểm soát dữ liệu (controller), AA là bên xử lý
  (processor), theo ADR 0008a. Xuất ZIP theo đại lý hoặc theo một khách, xoá có biên nhận đã chạy thật (Module 18).
- **B:** dữ liệu ở hạ tầng Salesforce. Xuất dữ liệu hằng tuần có ở Enterprise, Performance, Unlimited; gói Professional chỉ
  mỗi 29 ngày (theo Trailhead). Logic viết bằng Apex / Flow chỉ chạy trên Salesforce.
- **C:** dữ liệu ở một trong năm vùng của HubSpot (EU, Canada, Úc, Mỹ Tây, Mỹ Đông); không có vùng châu Á. Xuất được qua
  giao diện và API; logic workflow chỉ chạy trên HubSpot.
- Cả B và C: giá năm sau do hãng quyết; trang giá của cả hai ghi "có thể thay đổi".

### 4.6 Cách ly giữa các đại lý (multi-tenant)

- **A:** mỗi bảng có RLS FORCE theo tenant; mọi truy vấn đi qua `tenant_tx()`; dữ liệu danh tính mã hoá bằng khoá riêng
  từng đại lý (KMS); quyền xem của nhân viên AA phải được chủ đại lý cấp, có ghi log; có kiểm thử cách ly chạy trong CI.
- **B:** người của đại lý chỉ thấy bản ghi của tài khoản đối tác mình (theo quyền chia sẻ); làm được nhưng phải cấu hình
  đúng từng object. Admin AA thấy hết; muốn mã hoá theo đại lý phải mua thêm sản phẩm bảo mật (giá không kiểm hôm nay).
- **C1:** chia theo team và người sở hữu bản ghi; super admin AA thấy hết. **C2:** cách ly tốt nhất (mỗi đại lý một tài
  khoản riêng), nhưng AA mất một luồng B2B chung và phải hỗ trợ 50 cấu hình khác nhau.

### 4.7 AI

- **A:** AI gateway v2 của AA: lọc dữ liệu cá nhân (giá trị đã biết → regex → Bedrock Guardrails) trước mọi lần gọi
  model, đóng lại nếu lọc lỗi; bản nháp chạy Claude Haiku trên acc1, dự phòng Nova Lite trên acc2; mỗi lần gọi ghi sổ chi
  phí; trần chi phí theo đại lý sửa được trong admin. "AI nháp, người gửi".
- **B:** Agentforce. Add-on cho Sales / Service 150 USD/người/tháng (dùng không giới hạn cho nhân viên), hoặc license
  5 USD/người/tháng kèm Flex Credits (500 USD / 100.000 credit; một action 20 credit ≈ 0,10 USD). Trang giá không nói người
  dùng đối tác (portal) có dùng agent được không. Agentforce có tiếng Việt từ 12/2025 (thông cáo của Salesforce).
- **C:** Breeze. Credit kèm gói mỗi tháng (Starter 500, Pro 3.000, Enterprise 5.000), credit thêm 0,01 USD; Customer
  Agent 0,50 USD mỗi hội thoại giải quyết xong, Prospecting Agent 1 USD mỗi lead được đề xuất (tin của HubSpot).
- Không trang nào của hai hãng nói về việc lọc danh tính khách trước khi gửi cho model, như bước F3 của AA (chưa kiểm sâu).

### 4.8 Tiếng Việt / tiếng Anh

- **A:** cả hai, theo luật "giao diện mở bằng tiếng Anh, tiếng Việt khi người dùng chọn"; ngày giờ theo locale.
- **B:** tiếng Việt thuộc nhóm "end-user language" của Salesforce (dịch màn hình người dùng chuẩn; trang cài đặt và trợ
  giúp có thể còn tiếng Anh). Trang help chính thức báo lỗi khi đọc hôm nay; số liệu từ bản sao bên thứ ba, cần kiểm lại.
- **C:** danh sách ngôn ngữ giao diện của HubSpot không có tiếng Việt (tiếng Việt chỉ có ở phần chép lời cuộc gọi và nội
  dung email/form mặc định). Portal hỗ trợ chỉ một ngôn ngữ.

### 4.9 Việc đã làm và việc còn lại

Đo trên `origin/main` của AA-Partner ngày 08/12/2026:

- 623 commit từ 23/10/2026 tới 07/12/2026; 232 commit trong 30 ngày gần nhất;
- 95 migration (`crm-001` … `crm-095`);
- khoảng 108.000 dòng Python API, 127.000 dòng test, 107.000 dòng TypeScript web.

Đây là chi phí đã bỏ ra; nó không làm nghiêng quyết định. Câu hỏi đúng là "còn bao nhiêu việc nữa":

- **A còn:** đợt sửa giao diện theo hành trình (AA-1206: 13 issue con); phần CRM của các lát ADR 0024 (hiện điều khoản
  theo từng đại lý; phần lớn việc nằm ở Booking); bước tay M365 cho gửi mail (AA-1011); chi phí vận hành và bảo trì lâu dài
  (bản vá bảo mật, nâng thư viện, sự cố) do đội AA tự gánh.
- **B / C còn:** gần như mọi thứ ở mục 4.1, cộng dịch vụ trung gian, cộng phần Booking (giống A). Phần bảo trì nền tảng
  (máy chủ, bản vá) do hãng lo, nhưng phần tuỳ biến và dịch vụ trung gian vẫn do AA lo.

## 5. Chi phí theo giá niêm yết (USD, trước thuế, chưa tính giảm giá)

Giả định:

- Pilot = 3 đại lý × 3 người = **9 người**; quy mô = 50 đại lý × 3 người = **150 người**.
- Với B và C1, AA cần thêm **2 người quản trị** của AA trong org / tài khoản của hãng.
- Không tính phí dịch vụ triển khai của đối tác hãng (không công bố).

| Phương án | Cách tính | Pilot / năm | 50 đại lý / năm | Mỗi người đại lý / năm |
|---|---|---:|---:|---:|
| **A. Tự xây** | Hạ tầng: CRM trên Dev tháng 11 tốn 24,84 USD (tag `App=crm`, báo cáo S299), chưa gồm phần dùng chung (RDS, ALB, WAF). Prod và quy mô là **ước tính** | ~300 (Dev hôm nay); ước 600–1.800 khi lên prod | ước 1.500–4.000 + AI theo lượt | ~10–27 ở quy mô |
| **B. Salesforce PRM** | 25 USD/member/tháng, trả năm × số người đại lý; + 2 license AA: Pro Suite 100 hoặc Core 195 USD/người/tháng (trang PRM chỉ ghi "cần license Sales Cloud hoặc CRM", không nói gói nào đủ) | 2.700 + 2.400…4.680 = **5.100–7.380** | 45.000 + 2.400…4.680 = **47.400–49.680** | 300 |
| B. Salesforce PEM (gói đối tác cao hơn) | 50 USD/member/tháng | 5.400 + 2.400…4.680 = 7.800–10.080 | 90.000 + 2.400…4.680 = 92.400–94.680 | 600 |
| B + Agentforce cho 2 người AA | + 150 USD/người/tháng | + 3.600 | + 3.600 | — |
| **C1. HubSpot Sales Hub Pro, một tài khoản AA** | 90 hoặc 100 USD/seat/tháng (trang ghi cả hai số, không ghi số nào cho kỳ nào) × 11 / 152 seat; + onboarding 1.500 USD một lần | 11.880–13.200 + 1.500 = **13.380–14.700** | **164.160–182.400** | 1.080–1.200 |
| C1. HubSpot Sales Hub Enterprise (cần cho object tuỳ biến) | 150 USD/seat/tháng; + onboarding 3.500 USD | 19.800 + 3.500 = **23.300** | **273.600** | 1.800 |
| C2. Mỗi đại lý tự dùng HubSpot Starter | 7 USD/seat/tháng (khách mới, trả năm) tới 20 USD (giá niêm yết); **đại lý trả**, AA trả công viết app kết nối | 756–2.160 | 12.600–36.000 | 84–240 |
| C2'. Mỗi đại lý dùng HubSpot Free | 0 USD, tối đa 2 người; không có automation, invoice, e-sign | 0 | 0 | 0 |

Đọc bảng:

- Phương án rẻ nhất của hãng (C2) chuyển tiền sang **đại lý trả**. Cách này trái với định vị "CRM miễn phí cho đại lý",
  và đại lý chỉ được một CRM chung chung; luồng B2B của AA vẫn phải dựng trong app kết nối.
- Salesforce PRM là lựa chọn "mua" hợp lý nhất về giá (~300 USD/người/năm). Nhưng nó được thiết kế cho **đối tác bán
  hàng cho hãng** (đăng ký deal, chia lead), không phải cho đại lý quản lý khách B2C riêng của họ.
- Chi phí lớn nhất của A là **công của đội** (tech lead + phiên agent), không tính bằng tiền trong bảng này. Công đó vẫn
  phải bỏ ra cho B / C ở dạng dịch vụ trung gian và cấu hình.

## 6. Khuyến nghị

1. **Giữ phương án A** (AA-Partner) cho pilot và sau pilot. Chi phí thấp nhất, hợp luồng B2B nhất, giữ được lời hứa
   riêng tư, không có thêm thời gian chờ.
2. **Hai việc nhỏ để không bị kẹt**, chỉ làm khi có nhu cầu thật:
   - Đại lý nào đang dùng HubSpot / Salesforce và không muốn bỏ thì AA cho **xuất** dữ liệu (ZIP đã có). Khi có một đại
     lý pilot yêu cầu thật thì làm thêm kết nối **một chiều** đẩy báo giá / booking AA sang CRM của họ. Không dựng trước.
   - Nhu cầu "đội AA quản lý danh sách đại lý tiềm năng" là việc khác với CRM tặng đại lý. Nếu cần, có thể dùng HubSpot
     Free (0 USD, 2 người) hoặc trang Tenant 360 sẵn có trong admin CIS. Việc này không thuộc quyết định này.
3. Ghi lại trên PR-35 cho chị Thư: giữ quyết định ngày 04/12, kèm lý do (bản nháp ở `jira-draft.md`).

## 7. Điều kiện làm đổi khuyến nghị

| Nếu xảy ra | Thì |
|---|---|
| Đại lý pilot nhất định giữ Salesforce / HubSpot của họ và không dùng CRM của AA | Không đổi CRM; làm kết nối một chiều sang CRM của đại lý đó (phương án phụ C2 / B) |
| AA không còn đủ người bảo trì AA-Partner (không còn phiên agent hoặc tech lead) | Xem lại: HubSpot theo từng đại lý (C2) + một app kết nối nhỏ là đường rút ít tốn nhất |
| Mô hình kinh doanh đổi sang "chương trình đối tác" (đại lý đăng ký deal, chia lead, hạng đối tác) thay vì cho đại lý CRM để quản lý khách riêng | Salesforce Partner Cloud hợp với mô hình đó; cần so sánh lại |
| Đại lý lớn đòi chứng chỉ (SOC 2, ISO 27001) mà AA chưa có, và CRM là chỗ thiếu duy nhất | Nền hãng giúp một phần, nhưng Booking và CIS vẫn trong phạm vi kiểm; xem lại khi có yêu cầu viết ra |
| Hãng đưa ra giá startup / đối tác giảm rất sâu (ví dụ dưới 50 USD/người/năm) | Chỉ đổi phần chi phí; các điểm 4.1, 4.6 không đổi, nên khuyến nghị vẫn giữ |

## 8. Giới hạn của bản này

- Ước thời gian (8–16 tuần) và chi phí hạ tầng prod của A là ước của tác nhân, không phải số đo.
- Không hỏi hãng; giá thật sau đàm phán thường thấp hơn giá niêm yết. Giá theo lượt đăng nhập (login) của Salesforce PRM
  không công bố.
- Chưa kiểm: gói Sales Cloud tối thiểu để dùng Partner Cloud; giới hạn API của HubSpot theo gói; giá sản phẩm mã hoá thêm
  của Salesforce; trang help chính thức về ngôn ngữ của Salesforce (báo lỗi khi đọc).

## 9. Nguồn (đọc ngày 08/12/2026)

Trang của hãng:

- Salesforce Sales Cloud pricing: <https://www.salesforce.com/sales/pricing/> (Starter 25, Pro 100, Core 195, Advanced 395,
  Max 550 USD/người/tháng; Pro trở lên chỉ trả theo năm; PRM "từ 10 USD/login/tháng" ghi ở mục add-on; Web Services API
  add-on 25 USD/người/tháng)
- Salesforce Partner Cloud pricing: <https://www.salesforce.com/sales/partner-relationship-management/pricing/> (PRM
  25 USD/member/tháng trả năm, 10 object tuỳ biến, 200 lần gọi API/member/ngày; PEM 50 USD/member/tháng, 100 object; "cần
  license Sales Cloud hoặc CRM"; giá theo login không ghi số)
- Salesforce Agentforce pricing: <https://www.salesforce.com/agentforce/pricing/> (add-on 150 USD/người/tháng; license
  5 USD/người/tháng; Flex Credits 500 USD / 100.000; Conversations 2 USD/hội thoại)
- Salesforce, Agentforce tiếng Việt (thông cáo 11/12/2025):
  <https://www.salesforce.com/ap/news/press-releases/2025/12/11/salesforce-ra-mat-agentforce-phien-ban-tieng-viet-mo-ra-ky-nguyen-moi-cho-cac-doanh-nghiep-ung-dung-tac-nhan-ai/>
- Salesforce Trailhead, xuất dữ liệu:
  <https://trailhead.salesforce.com/content/learn/modules/lex_implementation_data_management/lex_implementation_data_export>
- Salesforce help về ngôn ngữ: <https://help.salesforce.com/s/articleView?id=sf.faq_getstart_what_languages_does.htm&type=5>
  (trang lỗi khi đọc; mức "end-user language" của tiếng Việt lấy từ bản sao bên thứ ba
  <https://help-people.sage.com/Content/SP_Platform/Localization/Localization_SalesforceSupportedLanguages.htm>)
- HubSpot Sales Hub pricing: <https://www.hubspot.com/pricing/sales> (Free 0 tới 2 người; Starter 7 / 20; Professional
  90 / 100 + onboarding 1.500; Enterprise 150 + onboarding 3.500 USD/seat/tháng; credit 500 / 3.000 / 5.000; 0,01 USD/credit)
- HubSpot Service Hub pricing: <https://www.hubspot.com/pricing/service>
- HubSpot CRM pricing (Starter 7 USD trả năm hoặc 10 USD trả tháng cho khách mới): <https://www.hubspot.com/pricing/crm>
- HubSpot support portal (chỉ ticket, một ngôn ngữ, Service Hub Pro / Enterprise):
  <https://knowledge.hubspot.com/inbox/set-up-a-support-portal>
- HubSpot custom objects (chỉ Enterprise): <https://knowledge.hubspot.com/crm-setup/create-a-custom-object>
- HubSpot ngôn ngữ giao diện: <https://knowledge.hubspot.com/help-and-resources/hubspot-language-offerings>
- HubSpot trung tâm dữ liệu: <https://www.hubspot.com/data-centers>
- HubSpot giá agent theo kết quả:
  <https://www.hubspot.com/company-news/hubspots-customer-agent-and-prospecting-agent-now-you-pay-when-the-task-is-complete>
- HubSpot không có PRM riêng (marketplace chỉ có app PRM bên thứ ba): <https://ecosystem.hubspot.com/marketplace/listing/introw>

Tài liệu trong repo:

- `apps/AA-Partner/CONTEXT.md` (luồng B2B, hợp đồng API, cách ly, AI gateway, xuất / xoá dữ liệu)
- `docs/research/partner-crm-spec.md` (định vị "miễn phí cho đại lý", nguyên tắc riêng tư)
- `docs/adr/0010-aa-partner-app.md`, `docs/adr/0024-contract-driven-b2b-policies.md`
- `docs/ecosystem-architecture.md`
- `docs/audits/2026-12-04-S304-session/meeting-decisions.md` (chốt "CRM tự xây" ngày 04/12)
- `docs/audits/2026-11-30-S299-acc2-cost-history/README.md` (CRM 24,84 USD tháng 11 theo tag)
- `docs/audits/2026-10-20-S245-tenant-crm/README.md` (so sánh thị trường cũ, 20/10/2026)
