# S300 Jira drafts (01/12/2026) — NOT POSTED

Status: drafts only, waiting for the tech lead's review. Nothing was posted, edited or transitioned on Jira.

- Read before drafting (read only, Atlassian connector, 01/12): the 3 latest comments of PR-20, PR-22, PR-23, PR-24,
  PR-25, PR-26, PR-27, and PR-31. Latest posts: PR-20 weekly report period 7 (10721, 30/11), PR-25 10720 (29/11),
  PR-24 10719 (29/11), PR-26 10718 (29/11), PR-22 10714 (27/11), PR-23 10715 (27/11), PR-27 10710 (26/11). The S299
  updates of 30/11 went into the PR-20 weekly report; its "next" and "not yet tested" lists include three items
  this session proved live (hand-made tour preview and facts draft, block one country for a test agency, hand-price
  quote), so the drafts below report them as done and say what is still untested.
- Posting: `tools/jira/post_comment.py` (Jira REST v2, as the tech lead, memory `jira-no-claude-label`). In wiki markup
  the mention is `[~accountid:70121:5793bdd5-44b1-4623-97d4-43c35d440869]`; through the connector it is the HTML node
  `<span data-type="mention" data-user-id="70121:5793bdd5-44b1-4623-97d4-43c35d440869">@thule</span>`. Below, `@thule`
  stands for that mention. Image files: upload with plain ASCII names (suggested names given per draft).
- Screenshots that show internal issue numbers inside SYNTHETIC test-data names (for example a tour titled
  "SYNTHETIC S300 AA-1181 …" or an incident "SYNTHETIC AA-1198 …") are marked **[ID visible]**. The comment text has
  no internal IDs; the tech lead decides whether these shots go as they are (clearly labelled test data) or are cropped.

Order: J1 PR-22 · J2 PR-23 · J3 PR-24 · J4 PR-25 · J5 PR-26 · J6 PR-27 · J7 PR-31 · J8 PR-20.

---

## J1 — PR-22 (CIS content & pipeline)

Why: the hand-made tour flow and the reference prices page are CIS content features; the PR-20 weekly listed
"preview and facts draft with a real hand-made tour" as not yet tested.
Where: comment on PR-22.

**Draft**

@thule Cập nhật CIS ngày 01/12 (Dev):

1. **Sửa tour tạo tay đã công bố, qua bản nháp chờ duyệt: đã thử trọn vòng.** Tạo một tour thử bằng tay trong
   Content workspace (Đài Loan, 3 ngày, ảnh bìa và ảnh từng ngày chọn từ thư viện ảnh), công bố, rồi thêm "Tips" vào
   mục "What is not included".
   - Tour đã công bố thì nút lưu đổi thành "Save as draft for review". Lưu xong, đầu trang có khung "Draft pending
     review": ai sửa, lý do, bảng trước / sau, hai nút "Publish the draft" và "Discard the draft".
   - Trong lúc bản nháp chờ, trang tour trên TripPlanner vẫn hiện danh sách cũ (International flights, Travel insurance).
   - Bấm "Publish the draft": tab History ghi lần thay đổi thứ 3 kèm lý do. Trang khách hiện thêm "Tips" sau khi bộ
     nhớ đệm của trang làm mới (lần thử này khoảng 15 phút, tối đa 30 phút).
   - Chưa thử: bước người thứ hai duyệt bản nháp, vì trên Dev đang tắt yêu cầu hai người cho việc công bố, nên một
     người tự công bố. Khung bản nháp và tab History đang ghi người sửa bằng mã tài khoản thay vì tên.
2. **Xem trước tour tạo tay trên TripPlanner, với tour có ảnh:** trong trang soạn, khung "Preview on TripPlanner" ›
   "Make a preview link". Trang xem trước có dải "Preview — not published", đủ 6 ảnh, 3 ngày, 4 địa điểm, không có nút
   đặt tour; Google không lập chỉ mục trang này. Link hết hạn sau 30 phút, hoặc ngay khi tour được sửa (link cũ báo
   không tìm thấy). Đã xem trên máy tính và điện thoại, nền sáng và tối.
3. **Reference prices (AA Catalogue › Reference prices): nút Accept cho giá gợi ý.** Hệ thống đọc giá từ chữ giá
   trong file nguồn (ví dụ "Starting from $3145 per person" thành 3145 USD, From per person); hiện có 539 tour có giá
   gợi ý. Dòng có gợi ý giờ có nút Accept để lưu ngay, hoặc sửa số rồi bấm Save. Kiểm 01/12: 37/50 dòng đầu có nút
   Accept, đúng bằng số dòng có gợi ý (13 dòng còn lại không có chữ giá nên không có gợi ý); trước đó 0/50. Giá tham
   chiếu chỉ để nhân viên đối chiếu, không phải giá bán cho đại lý hay khách.
4. Tour thử đã gỡ khỏi TripPlanner sau khi kiểm.

Ảnh theo thứ tự: (1) khung "Draft pending review", (2) tab History sau khi công bố bản nháp, (3) trang tour trên
TripPlanner sau khi bộ nhớ đệm làm mới, có "Tips", (4) trang xem trước trên điện thoại, (5) Reference prices với nút
Accept.

**Screenshots** (suggested upload names in brackets)

1. `docs/audits/2026-12-01-S300-session/aa1181/d2-draft-pending-review.png` [ban-nhap-cho-duyet.png] **[ID visible]**
2. `docs/audits/2026-12-01-S300-session/aa1181/d5-history-after-draft-publish.png` [lich-su-sau-cong-bo.png] (check for the tour title)
3. `docs/audits/2026-12-01-S300-session/aa1181/d6-public-page-after-cache-refresh.png` [trang-khach-co-tips.png] (check for the tour title)
4. `docs/audits/2026-12-01-S300-session/aa1181/b2-tripplanner-preview-390-light.png` [xem-truoc-dien-thoai.png] **[ID visible]**
5. `docs/audits/2026-12-01-S300-session/refprice-accept/refprices-suggested-1440.webp` [reference-prices-accept.webp]

**Claim → evidence**

| Claim | Evidence |
|---|---|
| Tour made by hand, Taiwan, 3 days, cover + day photos from the library, published | `aa1181/README.md` "Dev data created" + "(d)" steps |
| "Save as draft for review", panel "Draft pending review" with who/why/diff and the two buttons | `aa1181/README.md` (d) rows 1–2; `d1-published-editor.png`, `d2-draft-pending-review.png`, `d3-draft-panel.png` (viewed) |
| Public page keeps the old list while the draft waits | `aa1181/README.md` (d) row 4; `d4-public-page-keeps-published-facts.png` |
| History change 3 with the reason; "Tips" on the public page after ~15 min (max 30) | `aa1181/README.md` (d) rows 5–6 and finding F2; `d5-…`, `d6-…` |
| Two-person path not tested (switch off on Dev); author shown as account code | `aa1181/README.md` "Settings read before the run" (`two_person_publish: false`), "Not checked", finding O-1 |
| Preview link: banner, 6 photos, 3 days, 4 places, no booking, noindex, 30 min, dead after a change; desktop/phone, light/dark | `aa1181/README.md` (b) table; `b1-…-1440-light.png` (viewed), `b2-…-390-light.png`, `b3-…-1440-dark.webp`, `b4-cis-preview-panel.png` |
| 539 suggested; Accept on 37/50 (the 37 suggested rows), 0/50 before; never a selling price | `refprice-accept/README.md` (live 01/12 ~16:25, `check.cjs`); screenshot shows the "Suggested 539" tile and the page text "It is never a selling price" (viewed) |
| SYNTHETIC tour removed from TripPlanner | `.tmp-session/S300-checklist.md` line "Gỡ tour SYNTHETIC AA-1181 khỏi TripPlanner (410 sau 11 s; quét home/destinations sạch)" |

**Notes for the tech lead (not for the comment)**

- `b1-tripplanner-preview-1440-light.png` shows the "Where you go" map box **empty** (broken image) on the preview
  page; the lane README does not mention it. That is why the draft attaches the phone shot (b2); check b2 before
  posting, and decide whether the empty map needs a follow-up.
- Left out: photo credits (f) and "nearest photos first" (O8) — CIS #1757 is merged, but the README's "Live checks after
  the CIS PR deploys" (credit backfill DRY RUN/apply, `distance_km` order, "N km from the tour" captions) has no
  recorded result. Same for the "Run checks" fix on the article "a" (F1). Add a line only after those live checks.

---

## J2 — PR-23 (tenant portal / Content studio)

Why: two wording fixes on agency-facing Content studio pages, checked live.
Where: comment on PR-23.

**Draft**

@thule Cập nhật Content studio ngày 01/12 (Dev, đại lý thử Atlas & Hearth):

- **Trang Dashboard:** thẻ gói ghi "Rewrites per month 200", thẻ hạn mức chỉ còn "Rewrites used 0 / 200". Đại lý không
  dùng API thì không còn thấy "API Calls", "Rate limit" hay "RPM" ở Dashboard và trang Billing; các dòng này chỉ còn
  trong bảng so sánh gói. Trường hợp đại lý có dùng API trong tháng chưa xem được trên Dev (đại lý thử không có lượt
  API nào), mới kiểm bằng test tự động.
- **Tên nước thay cho mã nước:** mục "Search data for your markets" ở trang Brand ghi "UAE, Saudi Arabia, Singapore,
  Hong Kong" thay vì AE, SA, SG, HK; cảnh báo ở Create › Social Posts cũng dùng tên nước.

Ảnh: Dashboard (trên) và cảnh báo ở Social Posts (dưới).

**Screenshots**

1. `docs/audits/2026-12-01-S300-session/l1200/live/6-studio-usage-and-country-names.webp` [content-studio-dashboard-ten-nuoc.webp]

**Claim → evidence**

| Claim | Evidence |
|---|---|
| Dashboard "Rewrites per month 200", "Rewrites used 0 / 200", no API Calls / Rate limit / RPM; billing page none; plan comparison keeps them | `l1200/live/README.md` §4 "Content studio" |
| The API-usage branch not seen live, unit tests only | same section, "Not seen live" |
| Country names in Brand and in the Social Posts warning | same section, "Country names"; screenshot 6 |

---

## J3 — PR-24 (TripPlanner)

Why: the planner search now shows a clear "no match" state, with its threshold editable in admin.
Where: comment on PR-24.

**Draft**

@thule Cập nhật TripPlanner ngày 01/12 (Dev): ô tìm kiếm trên trang lên lịch không còn trả về các địa điểm không liên
quan khi khách gõ từ vô nghĩa.

1. Gõ một chuỗi vô nghĩa (ví dụ "zqxwvkjhg"): trang ghi "No experiences match “zqxwvkjhg”.", gợi ý "Try other words,
   or start from an activity" với 4 hoạt động (Trekking, Cultural Heritage, Wildlife Nature, Water Activities), nút
   "Search all countries" và "Back to map". Đã thử trên máy tính và điện thoại.
2. Từ khoá thật vẫn ra kết quả: "Hoi An" (Việt Nam) ra 1 địa điểm; "temples" (Nepal) 15; "trekking" (Nepal) 60;
   "temples" (Thái Lan) 4.
3. **Mức điểm khớp tối thiểu chỉnh được trong CIS admin:** Platform › Settings › TripPlanner › Search, hai dòng:
   tiếng Anh 0,35 và tiếng Việt 0,30 (khoảng cho phép 0 – 0,9), có nút Change và History. Mức tiếng Việt đặt thấp hơn
   để một từ khoá tiếng Việt thật không bao giờ bị báo "không khớp".
4. Lưu ý trên Dev: khi lọc riêng Việt Nam, nhiều từ khoá thật (ví dụ "street food", "Mekong Delta") cũng ra trang
   "không khớp", vì dữ liệu địa điểm Việt Nam trên Dev còn thiếu; bỏ lọc nước thì các từ này ra 11–60 địa điểm. Phần
   dữ liệu này đang được kiểm tiếp.

Ảnh theo thứ tự: (1) từ vô nghĩa trên máy tính, (2) trên điện thoại, (3) từ khoá "Hoi An", (4) hai dòng cài đặt trong
CIS admin.

**Screenshots**

1. `docs/audits/2026-12-01-S300-session/l1200/live/1a-tp-nonsense-1440-light.webp` [tim-kiem-khong-khop-may-tinh.webp]
2. `docs/audits/2026-12-01-S300-session/l1200/live/1c-tp-nonsense-390-light.webp` [tim-kiem-khong-khop-dien-thoai.webp]
3. `docs/audits/2026-12-01-S300-session/l1200/live/1b-tp-real-hoian-1440-light.webp` [tim-kiem-hoi-an.webp]
4. `docs/audits/2026-12-01-S300-session/l1200/live/2-cis-settings-min-similarity.webp` [cai-dat-diem-khop.webp]

**Claim → evidence**

| Claim | Evidence |
|---|---|
| Nonsense query → "No experiences match …", 4 activity chips, "Search all countries", "Back to map", 1440 and 390 | `l1200/live/README.md` §1; screenshot 1a (viewed), 1c |
| Real queries: Hoi An 1, temples Nepal 15, trekking Nepal 60, temples Thailand 4 | same §1 "Real queries" |
| Settings: TripPlanner › Search, 0.35 EN / 0.30 VI, range 0–0.9, Change + History | `l1200/live/README.md` §2; screenshot 2 |
| VI floor lower so a real Vietnamese query never gets the empty state | `l1200/README.md` "Defaults chosen (CIS 511)" |
| Vietnam filter caveat: "street food", "Mekong Delta" … → none; without a country 11–60 | `l1200/live/README.md` §1 "Caveat" |

---

## J4 — PR-25 (Booking)

Why: the PR-20 weekly listed "block one country for a test agency" and "quote a hand-priced tour" as not yet tested;
both ran end to end on 01/12, plus small wording fixes in the Booking admin.
Where: comment on PR-25.

**Draft**

@thule Cập nhật Booking ngày 01/12 (Dev, đại lý thử "E2E Pilot Rehearsal Travel"):

1. **Chặn một nước cho một đại lý: đã thử trọn vòng.** Ở Booking › Agency tiers › (đại lý) › Commercial, tạo quy tắc
   chặn Thái Lan cho đại lý thử; người tạo không tự duyệt được, người thứ hai duyệt thì quy tắc có hiệu lực.
   - Booking: "Catalog tours offered" từ 844 xuống 807 trên 844.
   - Phía đại lý (CRM, tài khoản chủ đại lý thử): tìm tour AA theo "Thailand" từ 37 xuống 0, "Bangkok" từ 8 xuống 0
     ("No AA tour matches this search."); trang AA prices bớt đúng 7 dòng giá của tour Thái Lan.
   - Gỡ quy tắc (cũng qua người thứ hai duyệt): trở lại 844/844, "Thailand" 37, "Bangkok" 8.
2. **Tour chỉ có giá nhập tay báo giá được cho đại lý: đã thử trọn vòng.** Tour thử "Luang Prabang Temples, Kuang Si
   and Pak Ou Caves — 4 Days" (Lào), bản giá v1 cho đại lý theo cỡ đoàn: 1 khách 610, 2–4 khách 480, 5–8 khách 420
   USD mỗi người, phụ thu phòng đơn 150 USD.
   - Bản giá do một người tạo, người thứ hai duyệt mới có hiệu lực; bật mở bán ở trang Commercial của tour.
   - Trang AA prices của đại lý hiện tour này theo bản giá v1.
   - Đại lý hỏi giá AA cho chuyến 2 người lớn trong CRM: dòng báo giá 960 USD (2 × 480, đúng bậc 2–4 khách), giữ giá
     tới 15/12, trạng thái chờ AA xác nhận. Kiểm trong dữ liệu: dòng báo giá gắn đúng bản giá v1. Phần này chưa có
     ảnh màn hình báo giá.
   - Sau khi kiểm: tour ngừng bán lại, bản giá v1 được rút, dòng báo giá thử đã huỷ.
3. **Chủ doanh nghiệp tự duyệt giá:** chỉ phiên đăng nhập của chính tài khoản chủ doanh nghiệp mới tự duyệt được; các
   tài khoản thử đều bị từ chối, đúng thiết kế. Hai cài đặt cho phép tự duyệt đang bật. Phần này chưa thử trọn vòng.
4. **Chữ trên trang quản trị Booking:** banner Agency tiers có dấu cách giữa hai câu; cột "Waiting for approval" thay
   "Pending rows"; Audit log ghi "By System" (trước là "BySystem"); ô chữ viết tắt tên chỉ còn chữ cái.

Ảnh theo thứ tự: (1) trang Commercial khi đang chặn Thái Lan, 807/844, (2) đại lý tìm "Bangkok" khi đang chặn,
(3) sau khi gỡ chặn, (4) trang AA prices của đại lý có tour Lào theo giá nhập tay, (5) banner Agency tiers và Audit log.

**Screenshots**

1. `docs/audits/2026-12-01-S300-session/aa1189/2-booking-commercial-deny-th-in-force.png` [booking-chan-thai-lan.png] (the "Tour left out" table shows raw tour keys; a fix showing titles is in Booking #364, not shot live)
2. `docs/audits/2026-12-01-S300-session/aa1189/2-crm-search-bangkok-after-deny.png` [crm-bangkok-khi-chan.png]
3. `docs/audits/2026-12-01-S300-session/aa1189/3-crm-search-bangkok-restored.png` [crm-bangkok-sau-go-chan.png]
4. `docs/audits/2026-12-01-S300-session/aa1189/3-crm-aa-tariff-restored.png` [crm-aa-prices-tour-gia-tay.png] (check whether a "SYNTHETIC … AA-1189" label is visible)
5. `docs/audits/2026-12-01-S300-session/l1200/live/4-booking-banner-and-audit-by.webp` [booking-chu-va-audit-log.webp]

**Claim → evidence**

| Claim | Evidence |
|---|---|
| Deny TH: maker cannot approve own rule; second person approves | `aa1189/README.md` "Results so far" row 0 (403 `own_row`), "Second pass" header (tech lead approved) |
| 844 → 807 of 844; CRM Thailand 37 → 0, Bangkok 8 → 0; AA prices 14 → 10 (7 TH rows gone) | `aa1189/README.md` "Second pass" row 3; screenshots `2-booking-commercial-deny-th-in-force.png`, `2-crm-search-bangkok-after-deny.png` (both viewed), `2-crm-aa-tariff-no-th-hand-rows.png` |
| Restore via second person → 844/844, 37, 8 | `aa1189/README.md` "Third pass"; `3-booking-commercial-restored.png`, `3-crm-search-bangkok-restored.png` |
| Hand price v1 values; second-person approval; sellable on the commercial form; AA prices lists the Laos tour | `aa1189/README.md` "Data used", row 1a; `3-crm-aa-tariff-restored.png` (17 rows incl. 3 Laos) |
| Quote 960 USD for 2 adults, valid to 15/12, on request; pinned to v1 | `aa1189/README.md` row 1b; `aa1189/pin-check.txt` (`b2b_price=960.00`, `availability=on_request`, `verdict pinned=true`) |
| Clean-up: off sale, v1 withdrawn, quote line released | `aa1189/README.md` "Clean-up" |
| Owner self-approval only from the owner's own session; test identities refused; both switches on; not tested end to end | `aa1189/README.md` row 2 + Verdict row 2 |
| Booking copy fixes (banner, "Waiting for approval", "By System", initials) | `l1200/live/README.md` §4 "Booking admin"; screenshot 4 |

---

## J5 — PR-26 (CRM for agencies)

Why: one agency-facing wording fix in CRM, checked live; the agency side of the country block is reported in J4.
Where: comment on PR-26.

**Draft**

@thule Cập nhật CRM ngày 01/12 (Dev):

- **Lý do gắn thẻ trên chuyến ghi tên tour AA** thay vì mã: ví dụ "From the AA tour Tropical Jewels: Bohol, Dumaguete
  and Siquijor — 6 Days". Đã kiểm toàn bộ 122 chuyến của đại lý thử: 33 chuyến có thẻ hệ thống, 165/165 lý do có tên
  tour, không còn mã.
- Trang Settings có câu giới thiệu mới: "Everything about your agency account, grouped."
- Đại lý thử bị chặn một nước thì không tìm thấy và không thấy giá các tour của nước đó trong CRM; chi tiết lần thử ở
  PR-25.

Ảnh: thẻ trên một chuyến, lý do ghi tên tour AA.

**Screenshots**

1. `docs/audits/2026-12-01-S300-session/l1200/live/5-crm-trip-tag-reasons-tour-titles.webp` [crm-the-ten-tour.webp]

**Claim → evidence**

| Claim | Evidence |
|---|---|
| Tag reasons with tour titles; 122 trips read, 33 with system tags, 165/165 titled; example text | `l1200/live/README.md` §4 "CRM web" |
| Settings intro text | same section |
| Agency side of the block | `aa1189/README.md` "Second pass" row 3 (CRM search and AA prices) |

---

## J6 — PR-27 (platform)

Why: the accessibility pass touches the shared interface of all five web apps (one comment instead of one per app),
and the Ecosystem status page (reported on PR-27 on 25/11) gained alert e-mails and incident declaring. Both are
user-visible features, not infrastructure decisions; nothing about the AWS organization move, policies or costs.
Where: comment on PR-27.

**Draft**

@thule Cập nhật nền tảng ngày 01/12 (Dev):

1. **Dễ đọc và dễ dùng hơn trên cả 5 app** (CIS, Booking, CRM, Content studio, TripPlanner), kiểm 116 tổ hợp trang ×
   cỡ màn hình (máy tính, điện thoại) × nền sáng/tối:

   | App | Số tổ hợp | Có chữ khó đọc (độ tương phản thấp) trước | Sau |
   |---|---|---|---|
   | CIS | 44 | 26 | 0 |
   | Booking | 24 | 2 | 0 |
   | CRM | 20 | 15 | 0 |
   | Content studio | 16 | 0 | 0 |
   | TripPlanner | 12 | 0 | 0 |
   | Tổng | 116 | 43 | 0 |

   - Mỗi trang có tên riêng trên tab trình duyệt (ví dụ "Spend · CIS admin", "Clients · Adventure Asia Partner",
     "Trip planner · Adventure Asia"), nên mở nhiều tab vẫn phân biệt được.
   - Người dùng bàn phím có nút bỏ qua menu để vào thẳng nội dung, trên cả 116 tổ hợp.
   - Font chữ tải từ chính app, không gọi máy chủ font bên ngoài (0 lượt ở cả 116 tổ hợp).
   - Thông báo lỗi khi lưu không tự biến mất: đã thử trên CIS (giả lập lỗi máy chủ khi bấm Accept ở Reference prices),
     thông báo vẫn còn sau 12 giây và chỉ tắt khi bấm nút đóng. Các app khác dùng chung phần này, đã kiểm bằng test
     tự động.
2. **Ecosystem status: cảnh báo nặng tự gửi e-mail.** Cảnh báo mức SEV1 và SEV2 được gửi e-mail ngay; cảnh báo đã
   được tạm hoãn thì không gửi. Diễn tập 01/12 với hai cảnh báo SEV2 thử: cảnh báo đang mở được ghi "Notified" và hệ
   thống ghi đã gửi 1 e-mail; cảnh báo đã tạm hoãn chỉ ghi "Watching", không gửi. Chưa kiểm hộp thư người nhận.
3. **Ecosystem status: khai báo sự cố ngay trên trang** (nút "Declare incident" ở Overview). Đã thử 01/12: khai báo một
   sự cố thử mức SEV3, cập nhật lần lượt investigating → identified → monitoring → resolved. Hồ sơ sự cố tự gom diễn
   biến (14 dòng): các bước và ghi chú, các lần phát hành trong khoảng giờ đó, và các cảnh báo đã gửi.

Ảnh theo thứ tự: (1) thông báo lỗi vẫn còn sau 12 giây, (2) trang chủ CRM sau khi chỉnh độ tương phản, (3) khai báo
sự cố, (4) hồ sơ sự cố với diễn biến.

**Screenshots**

1. `docs/audits/2026-12-01-S300-session/l1199/toast-live/toast-error-after-12s-1440.webp` [thong-bao-loi-12-giay.webp]
2. `docs/audits/2026-12-01-S300-session/l1199/run-2026-12-01T09-43-49/shots/crm-home-1440-light.png` [crm-trang-chu-tuong-phan.png]
3. `docs/audits/2026-12-01-S300-session/aa1198/incident-live-2-declared.webp` [khai-bao-su-co.webp] **[ID visible]**
4. `docs/audits/2026-12-01-S300-session/aa1198/incident-live-3-timeline.webp` [ho-so-su-co.webp] **[ID visible]** (title and timeline lines name the test with its issue number)

**Claim → evidence**

| Claim | Evidence |
|---|---|
| 116 combinations; contrast failures before 43 (CIS 26, Booking 2, CRM 15, studio 0, TP 0), after 0 | `l1199/run-2026-12-01T07-16-04/results.json` (before: 43 rows with contrast nodes); `l1199/run-2026-12-01T09-09-59/results.json` (CIS, Booking, studio, TP 0; CRM 10 left); `l1199/run-2026-12-01T09-43-49/results.json` (CRM + studio 36 rows, 0). Counted with a short Python read of the three files |
| Tab titles (examples) | `summary.md` of the runs, column "Tab title" |
| Skip link on all 116; 0 font requests; 0 CSP errors | `results.json` of the runs: `skipLink` true and `fontRequests` 0 on every row |
| Error message stays at 2 s and 12 s, closes only with the button; other apps via unit test | `l1199/toast-live/README.md`; `l1199/README.md` ("covered by the kit unit test") |
| SEV1/SEV2 push, floor sev2; open drill notified + e-mail sent, snoozed drill not | `aa1198/drill-check-1.json`, `drill-check-2.txt` (`floor: sev2`, drill A `notifications: 1`, `email: sent`; drill B `snoozed`, no bell) |
| E-mail inbox not checked | no inbox evidence in the folder |
| Incident declared via the UI, SEV3, statuses to resolved, 14 timeline rows incl. deploys and drill markers | `aa1198/README.md` "Live incident declare"; `incident-live.json`; `incident-live-3-timeline.webp` (viewed) |

Left out on purpose: the Actions cache row of the capacity forecast (internal build tooling, tech lead's area) and the
admin route check proof (CI tooling).

---

## J7 — PR-31 (Price system, the business owner's own ticket)

Why this target and not PR-25: PR-31 is the ticket where the business owner posted her price table (20/01–31/03/2027,
2 / 4 / 5–7 / 8 pax); the intake workbook answers that ticket directly and keeps the price thread in one place. It is a
PR task, not KAN/CON (memory `jira-post-to-pr-epics`). If the tech lead prefers the epic, the same text fits under J4
on PR-25.
Where: comment on PR-31. The xlsx goes separately (tech lead sends it; not in git per lean-repo rule). Check before
posting that the file is attached or linked from a location she can open.

**Draft**

@thule Bảng nhập giá tour cho Booking ("Bảng dữ liệu tour cần bổ sung", file Excel gửi kèm):

- Lấy từ trang Price setup của Booking ngày 01/12: 844 tour trên danh mục, 3 tour đã có giá, 841 tour chưa có giá;
  593 tour trong số đó có một đoạn giá chép từ trang tour gốc, ghi sẵn để tham khảo.
- Sheet "Từng tour": mỗi dòng một tour, xếp theo nước rồi theo tên. Cột xám hệ thống điền sẵn (nước, tên tour, số
  ngày, đang bán chưa, đang thiếu gì, giá tham khảo). Cột vàng để điền: giá áp dụng từ / đến ngày, tiền tệ (mặc định
  USD), giá vốn hay giá bán cho đại lý, giá mỗi người ở phòng đôi theo cỡ đoàn 1, 2, 3, 4, 5–7, 8–10, 11+ (cỡ nào
  không có giá thì để trống). Không bắt buộc: nhà cung cấp, phụ thu phòng đơn, giá trẻ em, giá đã gồm / chưa gồm,
  điều kiện huỷ, ghi chú. Mỗi mùa giá một dòng. Tour đã có giá tô xanh, ghi "Không cần điền".
- Không hỏi ngày khởi hành (tour thiết kế riêng) và không hỏi mã khách sạn hay mã dịch vụ.
- Bảng giá ở ticket này đã đúng dạng hệ thống cần (khoảng ngày áp dụng, giá mỗi người ở phòng đôi theo cỡ đoàn).
- Sau khi nhận file, AA nhập giá vào Booking, một người thứ hai duyệt, rồi bật mở bán từng tour; từ đó đại lý thấy
  giá và gửi yêu cầu, mọi yêu cầu ở trạng thái chờ AA xác nhận. Cách này đã chạy thử trọn vòng ngày 01/12 với một
  tour thử (chi tiết ở PR-25).
- Sheet "Hướng dẫn" giải thích từng màu và có một dòng ví dụ; sheet "Ví dụ" có 2 dòng mẫu (thấp điểm, cao điểm), số
  liệu bịa, có ghi rõ.

**Screenshots**: none (the workbook itself is the attachment).

**Claim → evidence**

| Claim | Evidence |
|---|---|
| Source: Price setup workbench read 01/12; 844 in catalogue, 3 priced, 841 without price, 593 with a reference snippet | `price-intake/README.md`; `price-intake/explain-vi.md` §(b) table |
| Sheet layout, grey/yellow columns, 7 group-size bands, optional columns, one row per season, priced rows green | `price-intake/explain-vi.md` §(c); `price-intake/build_intake.py` |
| Not asked: departure dates, hotel/service codes | `explain-vi.md` §(c) last line, §(b) note on departures |
| Her PR-31 table already has the needed shape | `explain-vi.md` §(a) "Bảng giá chị đã gửi trên Jira (PR-31)" |
| Path: import → second-person approval → sellable per tour → agency quotes, on request; proven with one test tour 01/12 | `explain-vi.md` §(d) Đường A; `aa1189/README.md` rows 1a/1b and `pin-check.txt` |
| "Hướng dẫn" and "Ví dụ" sheets | `explain-vi.md` §(c) |

**Notes for the tech lead**: the workbook says sale currency for agencies is USD or EUR only; VND/BTN only for
supplier cost (explain-vi §(c)). Not mentioned in the comment to keep it short (USD is the default and the company
currency). Turning on sale per tour is a click per tour on its Commercial page (explain-vi §(d) step 3); not in the
comment.

---

## J8 — PR-20 (periodic platform reports)

Why this target: the decision page gathers the business owner's 22-item task sheet into 15 decisions across pilot
start, legal, pricing and catalogue, so it spans every app; PR-20 is the cross-app epic she reads for overall status.
PR-27 is the platform epic and the tech lead keeps it free of business asks (memory `jira-no-tech-decisions`). Posted
as its own short comment so the link is not buried in the next weekly report (period 8, 07/12).
Where: comment on PR-20. Before posting: confirm the artifact is shared with her account/organisation (sharing is set
by the tech lead, memory `thu-links-via-jira`); the page is version 2, corrected after the pre-share check
(`thu-share/README.md` §4–5, checklist "Trang quyết định v2 (14 chỗ sửa + 7 link)").

**Draft**

@thule Trang tổng hợp các mục trong sheet công việc: https://claude.ai/artifact/1hTLr9gkjzHAojQYQsZHuK

- 22 mục trong sheet được gom thành 15 quyết định, chia 4 phần: bắt đầu thí điểm với đại lý đầu tiên; pháp lý trước
  khi ký với đại lý; giá bán và điều kiện thương mại; nội dung, catalogue và quản lý đại lý.
- Mỗi quyết định ghi hệ thống đã có gì, các lựa chọn và điều xảy ra sau mỗi lựa chọn, kèm một lựa chọn đề xuất. Phần
  lớn số liệu và quy tắc đã chạy trong hệ thống từ tháng 11.
- 7 mục đã xong, đã gộp vào một quyết định khác, hoặc xong một phần, được ghi riêng ở cuối trang.
- Chọn trực tiếp trên trang; lựa chọn được lưu lại.

**Claim → evidence**

| Claim | Evidence |
|---|---|
| 22 items → 15 decisions in 4 sections (section names) | `thu-share/page/decisions.json` (`intro_vi`, `sections`: 3 + 5 + 3 + 4) |
| Each decision: what exists, options + consequences, a proposed option; most numbers/rules running since November | `decisions.json` `intro_vi` |
| 7 items closable, listed at the end | `decisions.json` `intro_vi` + `closable_now` |
| Answers saved on the page | `.tmp-session/S300-checklist.md` "Cập nhật chiều 01/12" ("db answers trống": the page stores answers in its database) |
| Page corrected before sharing (v2) | `thu-share/README.md` §4–5; `thu-share/INDEX.md` ("version 2, 01/12, after the pre-share check") |

---

## Not drafted, and why

| Item | Reason |
|---|---|
| AWS organization move, RCP / tag policies | tech lead's area (memory `jira-no-tech-decisions`; task brief) |
| Cost and billing numbers (October bill close and seal, API Gateway metrics cost, openai cap) | excluded by the brief; cost goes to the weekly report only when the tech lead wants it |
| Blog quality re-measure (claim rule fix) | not done (re-measure and apply 512 still in flight per checklist) |
| Photo credits, nearest photos first, "Run checks" fix for the article "a" | merged (CIS #1757) but no recorded live check after deploy |
| CIS Jobs "By" column relabel, kit copy-check CI | internal tooling, not visible to the business owner |
| Ecosystem status Actions cache source, admin route check | internal build/CI tooling |
| View as a lower role (live-tested this session, `hand-steps/README.md` row 3) | not in the brief's list; could be added to J6 if the tech lead wants (evidence and screenshots exist: `hand-steps/aa1157-*.png`) |
| Booking rate sheet page 500 fix (Sentry) | self-fixed error (skill rule 7) |
| Commercial page "Tour left out" showing titles (Booking #364) | not shot live |
