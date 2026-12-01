# S300 precheck — trang quyết định cho chủ DN (`thu-page/decisions.json`)

Kiểm 01/12/2026, chỉ đọc. Không ghi repo, sheet, Jira, Linear, Dev hay AWS; không ECS exec; không gọi LLM trả tiền.
Nguồn live: curl `partners.lumiguides.it.com` + `portal.lumiguides.it.com/legal/*`; CIS admin API bằng phiên E2E
cis-admin (GET: `/admin/platform/staff`, `/admin/platform/compliance/obligations`, `/admin/my-work/summary`,
`/admin/review-queue`, `/admin/reference-prices`, `/admin/content-workspace/supplier-links`, `/admin/photos/summary`);
Cognito `aa-workforce-dev` (list-users / admin-get-user, chỉ đọc); sheet Tasks!A4:H26 (connector, chỉ đọc); repo
(ADR 0019, `docs/legal/*`, migrations Booking bk-044/bk-048, CIS 411/435/436, S282 pricing proposal, S300 aa1169
panel + l1169); `gh pr list` CIS. Kết quả lane `lprecheck` (khối `checks` trong `thu-decisions/decisions.json`) được
dùng lại cho các điều kiện đặt tour, không chạy lại (phiên E2E Booking đã hết hạn lúc kiểm). Lane song song `login.md`
(cùng thư mục) xác nhận độc lập phần đăng nhập bằng CloudTrail.

## Kết luận

**Chưa gửi được nguyên trạng.** 1 lỗi nặng (trạng thái đăng nhập, sai ở 3 chỗ), 6 lỗi số/sự thật cần sửa, 7 chỗ
diễn đạt dễ hiểu sai hoặc không kiểm được. Giọng văn đạt: không mã issue, không tên người, không "dạ/ạ/nha", mỗi lựa
chọn có hệ quả, quyền quyết vẫn của chị.

## A. Sai — phải sửa trước khi gửi

### A1. Chị đã đăng nhập; dấu chủ DN đã gắn (nặng)
- Trang ghi: system_overview "Duyệt và bảo mật": "Tài khoản quản trị của chị đã tạo, thư mời gửi lại 24/11, chưa đăng
  nhập"; `owner-access-session.context_vi`: "thư mời đã gửi lại ngày 24/11, nhưng chưa có lần đăng nhập đầu tiên. Sau
  khi chị đăng nhập, tài khoản được gắn dấu 'chủ doanh nghiệp'".
- Live: hàng staff CIS của chị `linked=true`, `last_login_at` 01/12 06:30 UTC (13:30 giờ VN), `is_business_owner=true`,
  thư mời gần nhất 26/11 04:11 UTC (lần gửi lại thứ hai, sau 24/11). Lane `login.md` (CloudTrail): lần đầu 26/11
  11:13 vào CIS và 11:14 vào Booking, dấu chủ DN gắn 26/11 11:16, hôm nay đăng nhập lại cả CIS lẫn Booking. Cognito:
  không có TOTP (`UserMFASettingList` rỗng), đăng nhập bằng mã gửi qua e-mail.
- Sửa (system_overview): "Tài khoản quản trị của chị đã dùng được: chị đăng nhập lần đầu ngày 26/11 (CIS và Booking),
  tài khoản đã có dấu 'chủ doanh nghiệp'. Chưa cài ứng dụng mã xác thực. Đã có: …"
- Sửa (`owner-access-session.context_vi`): "Chị đã đăng nhập CIS và Booking từ 26/11 và tài khoản đã có dấu 'chủ doanh
  nghiệp'. Còn hai việc cần chính chị: cài ứng dụng mã xác thực trên điện thoại (cần người phụ trách kỹ thuật ngồi
  cùng, khoảng 10 phút) và thử tự duyệt một bản giá cho đại lý thử. Chỉ tài khoản có dấu này mới được tự duyệt giá…"
  (giữ phần còn lại).
- Sửa lựa chọn: `full_session` thành "Một buổi khoảng 30 phút: cài mã xác thực, rồi thử tự duyệt giá"; `login_only`
  thành "Chỉ cài mã xác thực (khoảng 10 phút)"; `no_account` không còn hợp (tài khoản đã dùng) → đổi thành "Chưa cài
  mã xác thực lúc này" với hệ quả: yêu cầu mã xác thực chưa bật cho tài khoản quản trị (bật trước khi chị cài sẽ khoá
  chị ra). Đổi `effort_for_her` theo.
- Ghi chú: không chứng minh được người ngồi máy là chị (chỉ biết đó là tài khoản của chị, trình duyệt khác máy tech lead).

### A2. Danh sách nước thiếu ảnh: 7 nước, không phải 9; Myanmar và Campuchia không có trong catalogue
- Trang ghi (`tour-photos.context_vi`): chưa có ảnh cho "Ấn Độ, Nhật, Lào, Nepal, Pakistan, Thái Lan, Việt Nam,
  Myanmar và Campuchia"; lựa chọn `all_missing` "cả 9 nước".
- Live `/admin/photos/summary`: catalogue có 14 nước (Bhutan, China, India, Japan, Laos, Mongolia, Nepal, Pakistan,
  Philippines, South Korea, Sri Lanka, Taiwan, Thailand, Vietnam). 0 ảnh và không có thư mục: India (181 tour), Japan
  (79), Laos (45), Nepal (81), Pakistan (18), Thailand (37), Vietnam (1). Philippines có thư mục (113 ảnh) nhưng 0 tour
  khớp ảnh; Sri Lanka 2/122. Myanmar, Campuchia: không có tour nào.
- Sửa: "Thư viện ảnh chưa có ảnh nào cho 7 nước: Ấn Độ, Nhật, Lào, Nepal, Pakistan, Thái Lan và Việt Nam (chưa có thư
  mục ảnh). Philippines đã có thư mục nhưng ảnh chưa khớp tour nào; Sri Lanka mới có ảnh cho 2/122 tour." Lựa chọn
  `all_missing` → "cả 7 nước còn thiếu".

### A3. "Khoảng 611 trong 892 tour có giá trong file Excel" là số cũ
- Trang ghi (`priority-tours-prices` lựa chọn `excel_prefill`): 611/892.
- Live `/admin/reference-prices`: 844 tour đang hiện, 539 có giá đọc được từ file Excel (gợi ý), 305 không có giá. 611
  suy từ số đo 10/11 (281 tour thiếu giá tham chiếu, trên 892).
- Sửa: "Khoảng 539 trong 844 tour đang hiện trong catalogue có giá trong file Excel (đo 01/12)." Khớp số 539 đã dùng
  ở system_overview và `tour-photos`.

### A4. Thư mời thí điểm chưa được viết; chỉ các điều khoản pháp lý đã soạn
- Trang ghi (`pilot-agency.context_vi`): "Thư mời thí điểm đã soạn sẵn các điều khoản (…); chỉ còn trống tên đại lý,
  tên pháp nhân của Adventure Asia và số tiền AI mỗi tháng." System_overview: "bộ thư mời thí điểm" trong mục "Đã soạn".
- Nguồn: `docs/legal/pilot-contract-set.md` §1 dòng 1: thư mời "Business owner's wording — To write; §2 gives its
  legal clauses". §2 còn trống thêm điều khoản bảo mật ("[COUNSEL: the pilot letter's confidentiality clause]"). Chính
  lựa chọn `growth` cũng nói phía kỹ thuật sẽ "soạn thư mời hoàn chỉnh".
- Sửa: "Các điều khoản pháp lý cho thư mời thí điểm đã soạn (môi trường thử, không cam kết mức dịch vụ, tối đa 8 tuần,
  kèm thoả thuận xử lý dữ liệu và quy tắc dùng AI); phần thân thư chưa viết. Còn trống tên đại lý, tên pháp nhân của
  Adventure Asia, số tiền AI mỗi tháng và một điều khoản bảo mật chờ luật sư." System_overview: "các điều khoản cho thư
  mời thí điểm".

### A5. Tiền AI tối đa cho 8 tuần bị tính thiếu
- Trang ghi: Growth "tối đa khoảng 80 USD cho 8 tuần"; Starter "khoảng 30 USD"; Business "khoảng 160 USD".
- Hạn mức AI là theo tháng lịch (UTC) và reset đầu tháng (ADR 0019 S282, CIS 436 `cis.billing.ai_*`). 8 tuần thường
  chạm 3 tháng lịch (ví dụ 15/12 → 09/02), nên trần thật là 2–3 lần hạn mức tháng; dùng TripPlanner còn cộng 10/25 USD
  mỗi tháng.
- Sửa: "tối đa 40 USD mỗi tháng; 8 tuần thường rơi vào 2–3 tháng lịch nên tối đa khoảng 80–120 USD (cộng 10 hoặc 25
  USD mỗi tháng nếu dùng thêm TripPlanner)". Starter "khoảng 30–45 USD", Business "khoảng 160–240 USD".

### A6. "Luật viết đã sửa" — bản sửa chưa vào hệ thống
- Trang ghi (`writing-signoff.context_vi`): "Luật viết đã sửa; lượt viết lại và đọc lại 12 bài chưa chạy".
- Live: CIS PR #1767 (`fix/aa1169-t9-claim-rule-background`, CIS 512) đang OPEN lúc kiểm; main chưa có migration 512.
  System_overview cùng trang lại ghi "đang sửa và đo lại", nên hai chỗ tự mâu thuẫn.
- Sửa: "Bản sửa luật viết đã soạn xong, đang chờ đưa vào hệ thống; sau đó mới viết lại và đọc lại 12 bài (tối đa khoảng
  6 USD)." (Nếu PR merge + deploy trước khi gửi, giữ "đã sửa".)

### A7. "Bảng 29 nghĩa vụ" gọi sai tên
- Trang ghi (`legal-review-timing`, `C_strict`, `A`): "bảng 29 nghĩa vụ pháp lý theo từng thị trường".
- Live `/admin/platform/compliance/obligations`: 29 là số **dòng áp dụng luật theo thị trường** (23 áp dụng, 4 dưới
  ngưỡng, 2 không áp dụng; cả 29 có nguồn chính thức và dấu cần luật sư — khớp system_overview). Danh sách **nghĩa vụ**
  là 60 mục theo 8 luật, 17 mục gắn dấu cần luật sư.
- Sửa: "bảng 29 dòng 'luật nào áp dụng ở thị trường nào' (kèm 60 việc phải làm theo từng luật)". Ở các lựa chọn: "bảng
  29 dòng áp dụng luật".

## B. Đúng một phần, dễ hiểu sai, hoặc không kiểm được — nên sửa

| # | Chỗ | Vấn đề | Đề xuất |
|---|---|---|---|
| B1 | Nhiều chỗ dùng "đang bán" (system_overview "844 tour", closable #21 "Nhật có 79 tour đang bán", "3 mục … đang bán dạng tour 1 ngày") trong khi cùng trang nói "chỉ khoảng 2 tour thật bán được" | Hai nghĩa của "bán" trên một trang: 79 tour Nhật đang **hiện trong catalogue**, nhưng không tour Nhật nào có giá bán cho đại lý. Chị dễ đọc thành mâu thuẫn | Dùng "đang hiện trong catalogue" cho 844/79; giữ "bán được (có giá cho đại lý)" cho 3/892 |
| B2 | `plan-package.recommendation_reason_vi` "vẫn có lãi từ khi có khoảng 10 đại lý" | Bảng tính S282 nói **lãi gộp** 35–72 % ở 10 đại lý, **chưa tính lương đội sản phẩm**; hoà vốn thật cần khoảng 7–8 đại lý dùng combo cho chi phí nền cộng một suất lương (`pricing-proposal/README.md` dòng 45, 234) | "có lãi gộp (chưa tính lương đội sản phẩm) khi có khoảng 10 đại lý" |
| B3 | closable #13 + system_overview "mức trần 150 USD … cho tài khoản Anthropic đã áp" | Đúng cho hệ thống của AA (gateway `anthropic-direct` cap 150 USD, đọc 01/12 07:04). Mức trần trên trang quản lý của chính Anthropic chưa kiểm (README §3 đã cảnh báo). Chị có thể hiểu là đã đặt trên tài khoản Anthropic | "Hệ thống của AA tự dừng gọi Anthropic khi chạm 150 USD mỗi tháng (đọc 01/12)" |
| B4 | `tenant-management-review` "dữ liệu CRM được xoá tự động khi hết 90 ngày, không hỏi lại đại lý" | Quy trình xoá (CIS 411, Partner 066) chạy theo vòng: chạy thử, rồi một quản trị viên AA duyệt; công tắc áp dụng `cis.erasure.saga_apply_enabled` mặc định tắt. "Không hỏi đại lý" đúng; "tự động" thì không | "Khi hết 90 ngày, Adventure Asia xoá dữ liệu CRM (sau một lần chạy thử và một lần duyệt của Adventure Asia), không cần chủ đại lý bấm xác nhận" |
| B5 | `own-crm-api` "phía kỹ thuật cần khoảng 1–2 ngày làm việc" | Nguồn (`commercial.md` §1.5) ước "1–2 sessions" cho: client riêng mỗi đại lý + quyền, bỏ tin header, tài liệu API, đón đại lý, xoay khoá. Đổi "phiên" thành "ngày làm việc" là quy đổi không có cơ sở | "khoảng 1–2 phiên làm việc của phía kỹ thuật (ước tính)" hoặc bỏ thời gian, giữ "phía kỹ thuật báo thời gian khi có đại lý hỏi" |
| B6 | `starting-legal-rules` (3) "tốn thêm khoảng 150–250 USD mỗi tháng" | Nguồn S265 BO-11: "ước tính, single-AZ, cộng công vận hành" | "ước tính 150–250 USD mỗi tháng, chưa gồm công vận hành" |
| B7 | `tour-photos` "khoảng một nửa số tour chỉ hiện ảnh chung theo điểm đến (đo 30/10)" | Số đo 30/10 (444/892 có ảnh bìa theo điểm đến), không đo lại được hôm nay; ảnh điểm đến live chỉ 334/8.241 điểm có ảnh bìa | Bỏ câu này, hoặc ghi rõ "số đo 30/10, chưa đo lại" |
| B8 | System_overview "điều khoản đối tác (bản nháp v0.7, đang hiện trên trang đối tác)" | Đúng (portal `/legal/partner-terms` 200, "Draft v0.7 · 12 November 2026", "pending legal review"), nhưng "trang đối tác" dễ lẫn với "trang giới thiệu" (partners.lumiguides.it.com) | "đang hiện trên cổng đại lý (portal)" |
| B9 | `trade-terms.recommendation_reason_vi` "các số khởi điểm thường gặp khi bán tour cho đại lý"; `tenant-management-review` "30 và 90 ngày là thời gian thường gặp" | Không có nguồn so sánh thị trường trong repo (README §5 đã bỏ câu "cách làm phổ biến" nhưng hai câu này còn) | Bỏ vế "thường gặp", giữ phần có bằng chứng (đã chạy thử, 36/36 bước giữ chỗ, sửa được không cần sửa phần mềm) |
| B10 | `booking-terms-clauses` "(1) Phí đoàn" | Câu chữ bk-048 nói về **chuyến khởi hành cố định** chưa đủ số chỗ tối thiểu, phí theo từng chỗ, "mức AA báo bằng văn bản cho chuyến đó". Bản tóm tắt bỏ chữ "khởi hành cố định" | "(1) Phí chuyến khởi hành cố định: khi booking hoặc chỗ giữ của đại lý làm một chuyến cố định không đủ số chỗ tối thiểu…" |
| B11 | `pilot-agency` "khoảng 2–3 ngày"; `priority-tours` "1–2 ngày"; `legal-review-timing` "khoảng 1 tuần"; `held-tours` "5 phút mỗi tour" | Ước tính của phía kỹ thuật, không có nguồn đo. Chấp nhận được nếu ghi là ước tính | Thêm "(ước tính)" một lần ở đầu trang hoặc cạnh từng số |
| B12 | closable #22 "ghi chú 'chưa có câu trả lời' trên sheet là nhầm" | Sheet hôm nay (H26) đã sửa thành "Ghi chú trước ghi nhầm…", nên câu trên trang lỗi thời. Ngược lại H26 lại ghi "Các câu trả lời đã được đưa vào hệ thống", trong khi trang (đúng) nói phía kỹ thuật **sẽ** ghi lại (repo chưa có, `content.md`) | Trang: "Chị đã trả lời đủ 6 câu… Phía kỹ thuật sẽ ghi lại các câu trả lời vào hệ thống". Sheet H26: sửa "đã được đưa vào" thành "sẽ được đưa vào" |

## C. Đã kiểm, đúng

| Nhận định trên trang | Bằng chứng |
|---|---|
| Sheet 22 mục; 15 quyết định / 4 phần (3+5+3+4); 6 mục đóng ngay (#2, #7, #10, #13, #21, #22) | Sheet Tasks!A5:H26; cấu trúc JSON |
| Bảng giá 149/349/699, Enterprise từ 699, CRM 19/29 mỗi người tối thiểu 3, TripPlanner 49/99, trả năm 12-cho-10, combo 10 %, sáng lập 30 % 12 tháng trừ Starter, không cộng dồn, khoá giá 12 tháng | curl partners.lumiguides.it.com (200, last-modified 29/11) + ADR 0019 S282 |
| Trang giới thiệu ẩn khỏi Google, không cookie, nút demo là mailto, chưa có trang chính sách | `x-robots-tag: noindex, nofollow`; "This site sets no cookies and uses no trackers"; 9 link mailto, không form; `/privacy` `/terms` `/legal` `/cookies` 404 |
| Bảng 04/11: 299/799/1.499, CRM 25–35, Enterprise không thấp hơn Business | ADR 0019 b2, b3 |
| Hạn mức AI 15/40/80 (+10/+25 TripPlanner), báo 80 %, dừng 100 %, không thu thêm | ADR 0019 S282; CIS 436 `ai_alert_pct_default 80`, `ai_hard_stop_default true` |
| 'Powered by AA' mặc định tắt; ưu đãi sáng lập từ Growth trở lên | ADR 0019 b8; S282 |
| 29 dòng (23/4/2), mỗi dòng có nguồn và dấu cần luật sư | live obligations API: 29/29 `counsel_review=true`, có `source_url` |
| 48 tour cưỡi voi rút khỏi bán từ 11/11; 25 tour chờ duyệt (Ấn Độ 18, Sri Lanka 4, Philippines 2, Nepal 1); trang việc hằng ngày hiện cả hai nhóm | `/admin/my-work/summary` (48 oldest 11/11, 25 oldest 08/10); `/admin/review-queue` 2 trang |
| 917 tour chưa nối nhà cung cấp, 0 gợi ý | `/admin/content-workspace/supplier-links`: unlinked 917, with_suggestion 0 |
| 162/844 tour có ảnh riêng; 539 giá gợi ý chờ chấp nhận; nút Accept lỗi | photos summary totals; reference-prices counts; S300 UI/UX advisory (`ReferencePricesConsole.tsx:382-391`) |
| Nhật 79 tour (đo 01/12) | photos summary `active_tours` Japan 79 (cũng là kết quả lprecheck) |
| 3/892 bán được đo 30/11, 1 là tour thử | S299 jira-drafts dòng 88, 153 |
| Điều kiện đặt tour: cọc 30 %, phí huỷ 6 mức, giữ chỗ 48 h + 72 h, 3 lần giữ lại mỗi ngày, báo giá 14 ngày (lễ 3), đoàn ≥ 9 theo yêu cầu, 0/3/6 %, RRP 25 %, phí thẻ ~3 % đã gồm, hoá đơn 14 ngày, tạm ngưng sau 30 ngày; ba điều kiện chưa tự áp | lprecheck 01/12 (API Booking chỉ đọc) + migrations bk-041/043/051 |
| Hai điều khoản (giá sai, phí đoàn) đang là bản nháp; giá sai: huỷ miễn phí trong 2 ngày, hoàn đủ; không thu khi AA tự huỷ | lprecheck (status draft, approved_by null); bk-044 (`free_cancel_days 2`), bk-048 |
| Quy tắc AI v1.0 đang áp dụng; DPA + 4 phụ lục; mẫu thông báo quyền riêng tư; hồ sơ chuyển dữ liệu (nháp); 16 câu hỏi cho luật sư | `tenant-ai-schedule.md` status active, §7; `dpa.md` + annex 1–4; pilot-contract-set §4; `vn-cross-border-transfer-dossier.md` draft |
| Từ 03/11 cách C; từ 26/11 thêm điều kiện không tiền / không dữ liệu thật; mốc 31/12 cho ký DPA | ADR 0019 b20; GL-16 (S295) trong `docs/ops/go-live/checklist.yaml` |
| Hoá đơn VAT điện tử Việt Nam do kế toán xuất | `booking.b2b.v1` `e_invoice_no` "legal VAT e-invoice AA's accountant issued" |
| Thí điểm tối đa 8 tuần hoặc tới khi có môi trường chính thức | pilot-contract-set §2 [●].4 |
| 12 bài blog, sáu trợ lý đọc độc lập, 3 đại lý thử, 0 chữ hợp đồng, 11/12 đạt (2 cần xem thêm), 1 bài biến thông tin nền công viên thành điểm tham quan; chi phí 1 + 4,8 USD | `aa1169-panel/README.md`; `l1169/README.md` |
| Chủ đại lý tự xuất dữ liệu CRM trong thời gian hợp tác; sau ngừng hợp tác thì chưa | DPA 11.1 + drafting note (planned); lprecheck (403 tenant_locked) |
| Giá được xem lại sau 12 tháng / sau 3 đại lý trả tiền | S282 (12 tháng); proposal mục 5 ("xem lại sau 3 đại lý trả tiền", theo b2) |

Không kiểm lại hôm nay (dựa vào lane trước, không thấy dấu hiệu sai): Jev ~0,00015 USD mỗi câu và lần chạy thử 10/11
(Jira PR-13, theo `legal.md`); nội dung 6 câu trả lời trong tab "Hoi chi Thu" (theo `content.md`); ~6 USD mỗi đại lý mỗi
tháng cho kết nối CRM riêng (Cognito machine-to-machine, theo AA-972, chưa đối chiếu trang giá AWS); 36/36 bước giữ chỗ
(AA-974).

## D. Giọng văn

- Không có mã issue (AA-/PR-/bk-/GL-/S###), ADR, Linear, Jira, E2E, SYNTHETIC, tên người, "agent", "dạ/ạ/nha". Đạt.
- "người phụ trách kỹ thuật" / "phía kỹ thuật" là vai trò, đạt. Tên tab "Hoi chi Thu" là tên file của chị, giữ được.
- Mỗi lựa chọn có hệ quả và chi phí; mỗi quyết định có lý do đề xuất; `legal-entity` có hai đề xuất có điều kiện, đúng
  vì phụ thuộc câu hỏi thật. Câu luật sư/pháp lý luôn ghi "lựa chọn của chị". Đạt.
- Từ tiếng Anh còn trong câu (booking, site, Approve, Enterprise, Content Studio, CRM): chấp nhận được với chị; có thể
  đổi "booking" → "đơn đặt tour" ở `booking-terms-clauses` và `trade-terms` cho đều.

## E. Ngoài trang nhưng nên biết trước khi chia sẻ

1. **Trang giới thiệu** có bản đồ "Sample tour routes … Each route is a tour from the catalogue" gồm Myanmar,
   Campuchia, Indonesia, Malaysia (Yangon–Bagan–Inle, Yogyakarta–Ubud–Labuan Bajo, Penang–KL–Kota Kinabalu,
   Hanoi–Ha Long–Hoi An–Siem Reap). Catalogue live không có tour nào ở 4 nước này và Việt Nam chỉ có 1 tour. Chị mở
   trang sẽ thấy; câu "mỗi tuyến là một tour trong catalogue" không đúng.
2. **Sheet, cột H** (viết sáng nay) lệch trang/live: H13 (#9) "chưa thấy lần đăng nhập… thư mời 24/11" sai (xem A1);
   H14 (#10) "chỉ chủ doanh nghiệp làm được (hệ thống không cho người khác làm thay)" mâu thuẫn với trang (duyệt tài
   khoản ngân hàng: chủ DN hoặc tech lead dự phòng; đăng nội dung hai người: tech lead + nhân viên); H22 (#18) "Philippines
   cần thư mục ảnh" sai (đã có thư mục, ảnh chưa khớp tour), thiếu Nepal/Pakistan/Việt Nam; H26 (#22) xem B12.
3. Nhân viên nội dung (tài khoản info@) **chưa đăng nhập lần nào** (`linked=false`, thư mời 24/11): các chỗ trên trang
   nói "nhân viên nội dung … duyệt" (`priority-tours` quick, `held-tours`, `tour-photos`, closable #10) đúng về quyền
   nhưng người đó chưa vào hệ thống.

## F. 22 mục — thực sự xong bao nhiêu (theo bằng chứng live hôm nay)

- **Xong:** #21 (dọn dữ liệu Nhật, 79 tour live), #22 (chị đã trả lời 6 câu; còn việc kỹ thuật chép vào repo).
- **Xong phần của chị, còn việc kỹ thuật:** #9 (đã đăng nhập CIS + Booking từ 26/11, dấu chủ DN đã gắn; chỉ còn cài mã
  xác thực).
- **Một phần:** #13 (trần 150 USD trong hệ thống AA), #19 (panel đọc 12 bài; bản sửa luật chưa merge, chưa đo lại),
  #10 (tự duyệt giá giờ chị làm được, chưa thử).
- **Còn mở (cần chị quyết):** #1, #3, #4, #5, #6, #11, #12, #14, #15, #16, #17, #18, #20; **gộp** #7 vào #1, #8 vào
  quyết định Jev; **việc kỹ thuật** #2.
