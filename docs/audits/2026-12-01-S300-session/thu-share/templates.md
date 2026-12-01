# S300 precheck — mẫu / form / file / trang đã làm cho chủ doanh nghiệp (Ms. Thư)

Ngày 01/12/2026, chỉ đọc (không ghi repo, sheet, Jira, Linear, Dev, AWS). Nguồn kiểm: repo gốc + AA-Booking, `.tmp-session/S295..S300`,
Google Drive + Sheets connector, Jira PR-13..PR-31 (connector, chỉ đọc), DB của các artifact (ArtifactData list), S3 `aws s3 ls`
(chỉ liệt kê). Không ghi e-mail, số điện thoại hay user id của chị trong file này ("tài khoản của chị").

## 1. Kết luận nhanh

- **Mẫu nhập giá tour (2 gói S298) KHÔNG phải file tĩnh**: Booking sinh ra lúc tải về, chỉ người có tài khoản staff vai Contracting
  tải được (`GET /supplier-packs/template`, `GET /price-import/template` trong AA-Booking). Chị chưa đăng nhập lần nào, nên ghi chú
  sheet #11 "điền vào file mẫu là đủ" đang trỏ tới một file chị **không mở được**. Không có bản nào trên Drive hay trong repo.
- **Bộ 13 template S295 trên Drive** ("Template bổ sung dữ liệu (27-11-2026)") đã **lỗi thời**: soạn cho nhân viên nhập liệu, ghi
  "chưa có importer" cho T03/T04/T05/T09/T10 trong khi S298 đã gộp chúng thành gói NCC + gói tour có importer. Không gửi chị.
- **Thư mời thí điểm** có bản nháp đầy đủ v0.1 (S296, 27/11) nhưng chỉ nằm ở `.tmp-session` (gitignore) và kho ISMS riêng trên S3;
  trang quyết định lại nói "chỉ còn trống tên đại lý, pháp nhân và số tiền AI" — bản nháp còn ~15 ô [BUSINESS OWNER]/[●] khác.
- **Thư mục Drive "Legal readiness packet (2026-10-22)"**: 7 Google Doc đóng băng ngày 21–22/10, tất cả cũ hơn repo (DPA ở Drive là
  `dpa-template` nay đã `superseded`; repo có DPA v0.5 + Annex 2 v0.7). Thư mục đang mở "anyone with link = commenter".
- **Các form chị đã điền**: (a) bảng 36 câu CRM S245 (artifact `SJD31VTYU1YNP98fyePMNT`): **36/36 trả lời ngày 20/10**, (b) tab "Hoi
  chi Thu" của sheet Jev: 6/6 trả lời 30/09–01/10. Hai bộ này có câu trả lời **mâu thuẫn với trang quyết định mới** (xem §3).
- **Các form chị chưa đụng**: Checklist chủ DN (`RTVCagR8fmGC8VASkFYViW`, gửi qua Zalo 27/11: collection `checklist` = 0 dòng),
  10 câu M-OD trên Jira PR-26 comment 10636 (0 trả lời), bảng phê duyệt ISMS S296 (chưa ký), trang quyết định mới
  (`1hTLr9gkjzHAojQYQsZHuK`, collection `answers` = 0 dòng — đúng, chưa gửi).

## 2. Bảng kiểm kê

Cột "Link từ trang QĐ?": có nên đặt đường dẫn trong trang quyết định mới không.

| # | Tên / là gì | Ở đâu | Cho mục | Trạng thái điền | Còn đúng? | Link từ trang QĐ? |
|---|---|---|---|---|---|---|
| T1 | **Gói NCC** (supplier pack): 1 workbook / 1 NCC (NCC, khách sạn + phòng, dịch vụ, giá, điều khoản), Read me + Lists | Booking admin › Supply › Suppliers › **Import supplier pack** › **Download the blank pack** (sinh động; code `apps/AA-Booking/backend/app/suppliers/pack_template.py`, route `GET /supplier-packs/template`). Hướng dẫn `docs/guides/booking-price-setup.md` (+ `.vi.md`) mục "A new supplier in one file". Ảnh Jira PR-25 `supplier-pack-check.png` (29/11) | #11 (phương án `full`), #17 | Trống (mẫu) | Đúng (AA-1187 Done 29/11, tech lead đã thử) | **Không link trực tiếp cho chị** (cần đăng nhập staff + vai Contracting). Chỉ nêu trong phương án `full`: "nhân viên hợp đồng tải trong Booking" |
| T2 | **Gói tour theo nước** (price workbook = tour pack): Tours (+ cột gói tour), Components, Prices, Departures, Room boards, Departure meeting | Booking admin › **Price setup** › lọc Country › **Download workbook** (điền sẵn ≤300 tour) hoặc **Import workbook › Blank workbook** (`GET /price-import/template`, `backend/app/catalog/price_import_pack.py`). Hướng dẫn cùng guide mục 4 | #11 | Trống (mẫu) / file tải về điền sẵn dữ liệu hiện có | Đúng (Booking `a6c0a6b4`, 29/11) | **Không** cho phương án `quick`/`excel_prefill` (chị chỉ gửi danh sách + giá). Nếu muốn chị điền: tech lead tải bản điền sẵn cho shortlist rồi để lên Drive thư mục riêng, link bản đó |
| T3 | Bộ 13 template S295 `AA-template-T01..T13.xlsx` + `00 Huong dan bo template.md` | Drive "Template bổ sung dữ liệu (27-11-2026)" (`1KVFqaRs--2XX0ovAgXPXUyFyJjIK5QOb`, trong "03 Duyệt nội dung và dữ liệu"), anyone-with-link commenter; bản local `.tmp-session/S295/datacomp/` | #11, #17, #18 (T13 ảnh) | Trống (dòng ví dụ SYNTHETIC) | **Lỗi thời** từ S298: T03/T04/T05/T07/T10 → gói NCC; T08/T09 → gói tour (T08 trên Drive thiếu cột gói tour, Room boards, Departure meeting); `templates-simple.md` S295 đã đề xuất gộp. Viết cho nhân viên (Trang), không cho chị | **Không**. Nên đánh dấu "superseded" hoặc dời vào thư mục lưu trữ |
| T4 | Danh sách tour dễ làm giá (103 ứng viên, top 12) | `docs/audits/2026-11-26-S295-meeting-prep/demo-tour-candidates.txt` (đo 26/11) | #11 | Kết quả công cụ, không phải form | Số liệu cũ 5 ngày; dùng làm đầu vào cho trang shortlist | Không link file kỹ thuật; trang QĐ đã nói "công cụ lọc". Trang shortlist để chị tick **chưa có** (là việc sau câu trả lời) |
| T5 | **Thư mời thí điểm** bản nháp v0.1 "DRAFT FOR LEGAL REVIEW" | `.tmp-session/S296/isms/pilot-letter-draft.md` + S3 riêng `isms/owner-pack/2026-11-27-S296/pilot-letter-draft.md`. Điều khoản gốc: `docs/legal/pilot-contract-set.md` §2 (repo, draft, 09–13/11) | #14 (và #3, #1) | Còn trống: pháp nhân AA, tên/địa chỉ đại lý, ngày, TripPlanner có/không, AI bật/tắt, **[●] USD AI**, phí (miễn phí/[●]), mục tiêu dịch vụ, e-mail hỗ trợ, trần trách nhiệm, số ngày báo trước, luật áp dụng/toà án, người ký | Đúng nội dung (27/11). Không có bản tiếng Việt. Không có trong repo (gitignore) | **Có** — nhưng phải sửa câu "chỉ còn trống tên đại lý, pháp nhân và số tiền AI" trong `pilot-agency.context_vi`, và `tech_after_answer` nên lấy bản v0.1 này thay vì soạn lại từ `pilot-contract-set.md` |
| T6 | Gói ISMS cho chủ DN: `approval-record.md` (trang ký), `owner-pack-vi.md` (thư kèm), `lawyer-questions.md` (4 tài liệu + 8 câu), chính sách 01/02, checklist 09 | S3 riêng `isms/owner-pack/2026-11-27-S296/` + `isms/01..06`; local `.tmp-session/S296/isms/` | Không thuộc 22 mục (AA-1166); chạm #1/#7 (thời điểm luật sư), #3 | **Chưa ký** (backlog "Waiting after S296 (d)") | Đúng (27/11) | Có ở quyết định `legal-review-timing`: bộ hồ sơ luật sư nên dùng `lawyer-questions.md` S296 (8 câu luật VN) **cùng** 16 câu ở `tenant-ai-schedule.md` §7. Trang QĐ hiện chỉ nói "16 câu hỏi" |
| T7 | Thư mục Drive **"Legal readiness packet (2026-10-22)"**: 7 Doc (packet EN-VI, DPA template, register, Tenant Terms AI clause, DSAR runbook, consent check, retention log) | Drive `1705KPzD6Hd6HLSyFSb32HP6IJImKkyhz` trong "02 Báo cáo tiến độ…", anyone-with-link commenter | #1, #3, #4, #7 | Không có ô điền; nhiều "[to be confirmed]" | **Lỗi thời** (đóng băng 21/10). Repo mới hơn: `readiness-packet.md`/`.vi.md` 10/11 (27 chỗ "[to be confirmed]"), `dpa.md` v0.5 13/11, `dpa-template.md` nay `superseded`, Annex 2 v0.7 27/11, terms clause v0.3 09/11, register 24/11 | **Không link Drive**. Nếu cần link: xuất lại từ repo (bản `.vi.md` cho chị) hoặc link trang terms live v0.7 |
| T8 | Bộ DPA (DPA v0.5 + Annex 1–4, outline, template cũ) | Repo `docs/legal/dpa*.md` | #4, #8, #15 | Draft, ô [●]/[30]/[90] | Đúng trong repo (Annex 2 v0.7; `pilot-contract-set.md` §1 còn ghi Annex 2 v0.5 — lệch nhỏ) | Không cần cho chị; đi trong bộ hồ sơ luật sư |
| T9 | Trang điều khoản đối tác live (v0.7, "pending legal review") | `portal.lumiguides.it.com/legal/partner-terms`; snapshot `.tmp-session/S300/thu-decisions/partner-terms.txt` | #1, #7 | — | Đúng (12/11) | **Có** ở `legal-review-timing` (chị xem được không cần đăng nhập) |
| T10 | Sheet **"Jev review for Ms. Thư (2026-09-30)"**, tab "Hoi chi Thu" (6 câu) + "Da chot", "Hoc tu chi Thu" | Drive `1TufUXD3D-20pu0dk_CaN4A9B_gUNzg6v95lbwAVN1EY`; bản xlsx `docs/calib/jev-review-for-thu.xlsx`; Jira PR-13 3 ảnh PNG 30/09 | #22, #8 | **Đã điền 6/6** (cột D). Tab "Da chot": 2 mục "Cần bàn" (#6 DPA, #11 thứ tự) còn mở theo log S206 | Câu trả lời **chưa được ghi vào repo/hệ thống** (chỉ log S206 ghi "chưa trả lời") | Không cần link (đã trả lời). Sửa ghi chú sheet #22 (xem §3) |
| T11 | Bảng 36 câu CRM đại lý S245 (form có lựa chọn + ghi chú) | Artifact `SJD31VTYU1YNP98fyePMNT` (registry: archive); nguồn `docs/audits/2026-10-20-S245-tenant-crm/v2.1/thu-questions.md`, `thu-approval-page.html` | Liên quan #3, #5, #14, M-OD | **Đã điền 36/36 (20/10)** | Câu trả lời còn giá trị và **mâu thuẫn** vài giả định của trang QĐ mới (§3) | Không link; nhưng phải phản ánh câu trả lời vào trang QĐ |
| T12 | 10 câu chọn giá trị mặc định M-OD (cổng thanh toán, nút Đặt ngay, bảng phí huỷ mẫu CRM, giảm giá, hoa hồng CTV, ngày khởi hành cố định, giữ chỗ, AA nhập thay, danh sách khách, ai xem lãi) | Jira PR-26 comment 10636 (10/11) | **Không có trong 22 mục** | **Chưa trả lời** (PR-26 có 28 comment, tất cả của tech lead) | Hệ thống chạy theo đề xuất | Quyết: gộp vào trang QĐ (một câu "theo đề xuất cả bảng?") hoặc ghi rõ là đã chạy theo đề xuất. Lưu ý bảng phí huỷ mẫu CRM (30/14/7) khác thang huỷ AA↔đại lý ở #5 (60/30/15/7) — dễ lẫn |
| T13 | Bài mẫu giọng thương hiệu (Trail Pulse, Atlas & Hearth) | Jira PR-17 đính kèm `S238-tenant-voice-samples-Trail-Pulse-Atlas-Hearth.docx` (15/10) + ảnh `my-tours-atlas-hearth.png` | #20 | Chưa đánh dấu | Còn dùng được nếu chị chọn `read_voice` | **Có**, chỉ trong phương án `read_voice` của `writing-signoff` (link Jira PR-17) |
| T14 | **Checklist chủ doanh nghiệp** (A0–A5, ô tick lưu db) | Artifact `RTVCagR8fmGC8VASkFYViW`; nguồn S3 riêng `archive/advisory/2026-11-27-S295/bo-checklist.md`; gửi chị qua Zalo 27/11 | #9, #10, #13, #16… | **0 ô tick** (collection `checklist` rỗng) | Một phần cũ (soạn 27/11: hẹn 28–30/11, "chốt pilot Bhutan, Taiwan", nhắc TrueIDC trước 30/11 — đã qua) | Không link song song (hai trang cho cùng việc gây rối). Trang QĐ mới thay thế; nên cập nhật hoặc ghi "đã thay bằng trang quyết định 01/12" |
| T15 | Trang "Bắt đầu với hệ thống giá" (bản ngắn cho chủ DN: chuẩn bị, đăng nhập staff, đại lý thử, ví dụ giá PR-31) | Artifact `DaUxxoojMm4RzpswhdQB2J`; nguồn `docs/audits/2026-11-23-S288-session/owner-pricing-quickstart.html`. Bản đầy đủ `docs/guides/business-owner-onboarding-and-pricing.md` (+`.vi.md`, 28/11) | #9, #10, #11 | Đọc, không điền | Còn đúng phần đăng nhập (23/11); chưa nói 2 gói nhập file S298 | **Có**, ở `owner-access-session` (chuẩn bị buổi 60 phút) |
| T16 | Trang tư vấn S295 (34 quyết định, db `decisions`) | Artifact `AaSXbEqqRiir2478cj5GTq` (private, cho tech lead) | — | Tech lead ghi | — | Không (trang nội bộ) |
| T17 | Runbook họp 26/11 | Artifact `PLMXb7Y3Y471XHpLR1drQv` | — | — | Hết hạn (buổi họp đã qua) | Không |
| T18 | "Bộ hồ sơ pháp lý AA", "Đánh giá câu hỏi Jev" | Artifact `7rCi74LYtgacopJwNZTE2d`, `8QcPZJu7Ww5D5MEs35GdaP` (registry: archive) | #1, #22 | — | Cũ (archive) | Không |
| T19 | Sheet **"Thu – Open asks from Nghiep (AA platform)"** (Tasks #1–#22, Summary) | Drive `191pTSn1GuMLYZJ_FfexAQ9NZh5q1GnNqLCbdH7tqmVc`, chủ sở hữu tài khoản công ty, **anyone with link = writer**, sửa lần cuối 01/12 06:49 UTC | #1–#22 | Cột G/H đã ghi ngày 01/12: Done #21, #22; Partly done #13, #19; còn lại Open. Summary: 20 mục mở | Ghi chú cột H có 5 chỗ lệch với trang QĐ (§3) | **Có** (nên dẫn từ trang QĐ và ngược lại một dòng ở đầu sheet) |
| T20 | Trang quyết định mới (15 quyết định, db `answers`) | Artifact `1hTLr9gkjzHAojQYQsZHuK`; dữ liệu `.tmp-session/S300/thu-page/decisions.json` | #1–#22 | 0 câu trả lời (chưa gửi) | — | Chưa có trong `docs/artifacts/registry.json` (thêm khi chốt phiên). Trang hiện **không chứa đường dẫn nào** (grep 0 URL) |
| T21 | File Excel gốc tour (dòng "Kayak and Hike Wild Thailand"), Japan newtemplate | Không tìm thấy bản cụ thể trong repo/Drive bằng tìm tên; nằm ở thư mục nguồn của AA | #18, #21 | — | #21 đã xong | Không |

Jira PR-20..PR-31: đính kèm còn lại toàn là ảnh chụp màn hình báo tiến độ (PR-22 27 ảnh, PR-23 43, PR-25 49, PR-26 89, PR-27 28,
PR-29/30/31 vài ảnh); không có file mẫu để điền ngoài T13 (PR-17). PR-15, PR-20, PR-28 không có đính kèm.

## 3. Lệch / sai cần sửa trước khi gửi chị

1. **Pháp nhân (#3) — câu trả lời cũ của chị bị bỏ qua.** Bảng CRM S245 câu P2 (20/10): chị ghi sẽ gọi luật sư khi AA quyết dùng
   pháp nhân **Dubai hay Australia**; D4/V5: **AA không làm với đại lý ở Việt Nam / khách VN**. Trang QĐ `legal-entity` chỉ có
   `au_existing` / `vn_now` / `au_new` / `later`, không có Dubai, và đề xuất "dùng công ty VN cho thí điểm". Cần thêm lựa chọn Dubai
   (hoặc "công ty nước ngoài khác") và ghi rằng công ty VN chỉ là bên ký, đại lý vẫn ở ngoài VN. Sheet #3 note còn ghi "đề xuất: pháp
   nhân Úc" — khác trang QĐ.
2. **Ngày khởi hành (#11, M-OD).** S245 V1/V2: AA tập trung tour tailor-made, **không có lịch khởi hành cố định**, ops xác nhận
   36–48 giờ. Trang QĐ `priority-tours-prices` và sheet #11 vẫn xin "ngày khởi hành"; M-OD câu C đề xuất ngày khởi hành cố định
   tối thiểu 2 khách. Nên hỏi lại cho khớp (giá theo nhóm + xác nhận theo yêu cầu, ngày khởi hành là tuỳ chọn).
3. **Sheet #11 "điền vào file mẫu là đủ"**: chị không có file mẫu nào mở được (T1/T2 cần đăng nhập staff; T3 trên Drive đã cũ). Sửa
   ghi chú hoặc đưa một file thật (shortlist điền sẵn) lên Drive.
4. **Sheet #10** ghi "chỉ chủ doanh nghiệp làm được (hệ thống không cho người khác làm thay)" cho cả 3 việc; trang QĐ `closable_now`
   nói khoá chi ngân hàng + đăng hai người do kỹ thuật làm, chỉ phần tự duyệt giá cần chị. Hai văn bản mâu thuẫn.
5. **Sheet #22** ghi "Các câu trả lời đã được đưa vào hệ thống" — không đúng: repo chỉ có log S206 "chưa trả lời"; trang QĐ
   `jev-agency-content` còn ghi việc "chép 6 câu trả lời vào repo, so Q1 với a1_keyword 0.80/0.30" là việc **sắp làm**.
6. **Sheet #18** nêu 5 nước thiếu ảnh (India, Japan, Laos, **Philippines**, Thailand); trang QĐ `tour-photos` nêu 9 nước (India,
   Japan, Laos, Nepal, Pakistan, Thailand, Vietnam, Myanmar, Cambodia — không có Philippines). Chọn một số đo và ghi ngày đo.
7. **Thư mời (#14)**: trang QĐ nói thư mời "chỉ còn trống tên đại lý, tên pháp nhân và số tiền AI"; bản nháp v0.1 còn ~15 ô (xem T5).
   Sheet #14 nói "AI paragraph already drafted" — đúng.
8. **Bộ hồ sơ luật sư (#1/#7)**: trang QĐ nói "16 câu hỏi cho luật sư" (AI Schedule §7); đã có thêm `lawyer-questions.md` S296 (8 câu
   luật VN + 4 tài liệu). `tech_after_answer` của `legal-review-timing` nên gộp cả hai.
9. **Checklist 27/11 (T14)** vẫn sống, chưa tick, nội dung có hạn đã qua (28–30/11, TrueIDC trước 30/11, "pilot Bhutan, Taiwan").
   Gửi trang QĐ mới mà không xử lý trang cũ thì chị có hai danh sách việc khác nhau.
10. **M-OD 10 câu (T12)** không nằm trong 22 mục và chưa ai trả lời; trang QĐ không nhắc. Thang phí huỷ mẫu CRM khác thang #5.
11. **Chia sẻ**: sheet Open asks "anyone with link = **writer**"; Drive "Legal readiness packet" và "Template bổ sung dữ liệu" "anyone
    with link = commenter". Bản pháp lý cũ đang mở theo link — nên thu hẹp trước khi gửi link mới.

## 4. Đề xuất link trong trang quyết định

| Quyết định | Link nên thêm | Không link |
|---|---|---|
| `priority-tours-prices` (#11, #17) | Không cần mẫu cho `quick`/`excel_prefill` (chị gửi danh sách + giá). Nếu muốn có file: tech lead tải **Price setup › Download workbook** cho shortlist, để lên Drive thư mục mới, link file đó. Phương án `full`: ghi "nhân viên hợp đồng dùng Gói NCC + Gói tour trong Booking" (guide `booking-price-setup.vi.md`) | Drive "Template bổ sung dữ liệu (27-11-2026)" (T3) |
| `pilot-agency` (#14) | Bản nháp thư mời v0.1 (T5) — cần đưa lên chỗ chị mở được (Drive riêng hoặc S3 link có hạn), kèm ghi chú "nháp cho luật sư, không ký" | `pilot-contract-set.md` (bản kỹ thuật) |
| `legal-review-timing` (#1, #7) | Trang terms live v0.7 (T9); danh sách câu hỏi luật sư = AI Schedule §7 + `lawyer-questions.md` S296 | Drive "Legal readiness packet" (T7, cũ) |
| `legal-entity` (#3) | (không link) — thêm lựa chọn Dubai / nước ngoài khác theo câu P2 của chị | — |
| `owner-access-session` (#9, #10) | Trang "Bắt đầu với hệ thống giá" (T15) | Checklist 27/11 (T14) — thay bằng trang QĐ hoặc cập nhật |
| `writing-signoff` (#19, #20) | Jira PR-17 (file docx bài mẫu giọng văn) trong phương án `read_voice` | — |
| `jev-agency-content` (#8, #22) | (không cần) | — |
| `tenant-management-review` (#15) | Ảnh Jira PR-18 (đã có) nếu chị chọn `demo_first` | — |

## 5. Trạng thái 22 mục trên sheet lúc đọc (01/12, cột G)

- Done: **2** — #21 (dọn dữ liệu Nhật, làm 07–08/10), #22 (chị đã trả lời 6/6; phần ghi vào hệ thống chưa làm).
- Partly done: **2** — #13 (trần 150 USD trên gateway), #19 (panel AI đọc 12 bài, chưa đo lại).
- Open: **18** — #1–#12, #14–#18, #20. Tab Summary đếm 20 mục chưa Done.
