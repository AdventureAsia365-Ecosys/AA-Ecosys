# Kiểm trước khi chia sẻ trang quyết định cho chị Thư (01/12/2026, chỉ đọc)
Chi tiết: login.md, templates.md, asks.md, page.md (cùng thư mục). Đã đối chiếu kết quả skeptic. Không in e-mail/id của chị.

## 1. Chị Thư đã đăng nhập chưa: ĐÃ đăng nhập (CloudTrail acc2 + Cognito + CIS staff API)
- **CIS admin:** lần đầu 26/11 lúc 11:12–11:13 (mã e-mail, trình duyệt Mac). Hôm nay 01/12: 10:59, đăng xuất 13:07, vào lại 13:09; last_login_at 13:30. Quét hết 2.302 lượt authorize + 1.881 login từ 18/10: không có lượt nào trước 26/11 → 26/11 đúng là lần đầu.
- **Booking admin:** 26/11 11:14; 01/12 11:00 và 13:25 (sự kiện mang mã tài khoản của chị); phiên còn làm mới tới 14:19.
- **CRM:** không có quyền (crm_roles rỗng), chưa vào. **Tài khoản đại lý thử (Part B):** chưa có.
- **Dấu chủ doanh nghiệp:** đã gắn 26/11 11:16 (tech lead). Lane page đọc lại staff API hôm nay: vẫn true.
- **Thư mời:** gửi 3 lần: 18/10 19:27 (1 giờ sau khi tạo TK), 24/11 12:29, 26/11 11:11. Tiêu đề "You've been added to Adventure Asia staff admin".
- **Chưa cài TOTP** (danh sách MFA rỗng). Lỗi 400 lúc 10:58 hôm nay nhiều khả năng do mã hết hạn (8 phút), đừng nói chị "nhập sai".
- Giới hạn: chỉ chứng minh được *tài khoản của chị* trên một máy Mac khác máy tech lead, không chứng minh người ngồi máy. A8 (staff.cognito_synced, Booking "Last seen") chưa xác minh.
- **Việc chị còn làm:** (1) A7 cài TOTP ngồi cùng tech lead: đặt **mật khẩu mới ≥16 ký tự** + thêm key "AA Staff (dev)"; sau đó đăng nhập bằng mật khẩu + mã 6 số, hết mã e-mail. Phải xong TRƯỚC khi bật MFA bắt buộc (Infra #935) kẻo khoá chị. (2) #10 thử tự duyệt giá đại lý: làm được ngay. (3) Part B nếu cần.

## 2. Mẫu/template đã có cho chị
| Tên | Ở đâu | Mục | Đã điền? | Còn dùng? | Gắn vào câu nào trên trang |
|---|---|---|---|---|---|
| Gói tour / price workbook (S298) | Booking › Price setup › Download workbook (sinh lúc tải) | #11 | Chưa | Còn | priority-tours-prices, lựa chọn "full" (chưa kiểm vai admin của chị tải được không) |
| Gói nhà cung cấp trống (S298) | Booking › Supply › Suppliers › Import supplier pack | #17 | Chưa | Còn | supplier-links (cần vai Contracting) |
| **13 mẫu T01–T13 "Template bổ sung dữ liệu (27-11-2026)"** = "mẫu lần trước" | Drive (S295), link ai cũng xem | #11/#17 | Chưa | **Lỗi thời** (S298 gộp thành 2 gói trên), soạn cho nhân viên | Không gắn; đánh dấu superseded, tắt chia sẻ link |
| Bảng giá thật chị tự gửi | Jira PR-31 (23/11) | #11 | **Chị đã điền** 1 tour | Còn, chưa nhập thử trên Dev | priority-tours-prices: ghi nhận đã nhận |
| Thư mời thí điểm nháp v0.1 | .tmp-session/S296 + S3 ISMS (ngoài repo) | #14 | Còn ~15 ô trống | Dùng làm nền | pilot-agency (tech_after_answer dùng v0.1, không soạn lại) |
| Bộ "Legal readiness packet" 7 Docs | Drive, đóng băng 21/10 | #1/#3/#4 | — | **Lỗi thời** (repo mới hơn) | Không gắn |
| Câu hỏi luật sư S296 (8 câu + 4 tài liệu) | S3 ISMS owner pack (chưa ký) | ngoài 22 | — | Còn | legal-review-timing |
| Tab "Hoi chi Thu" (sheet Jev) | Google Sheets | #22, #8 | 4/6 có nội dung | Còn | jev-agency-content |
| Bảng hỏi CRM 36 câu (S245) | Artifact SJD31… | — | 36/36 (20/10) | Còn, **mâu thuẫn** trang mới | legal-entity, priority-tours (xem mục 4) |
| Mẫu giọng thương hiệu .docx | Jira PR-17 | #20 | Chưa đọc | Còn | writing-signoff, lựa chọn "read_voice" |
| Trang trả lời quy tắc AI 0.7 | portal …/legal/partner-terms | #1 | — | Còn (chờ luật sư) | legal-review-timing |
| Quickstart giá cho chủ DN (S288) | Artifact DaUxx… | #9/#10 | — | Còn phần đăng nhập | owner-access-session |
| Checklist chủ DN (Zalo 27/11) | Artifact RTVC… | trùng trang mới | 0 ô | Lỗi thời một phần | Thay bằng trang mới (tránh 2 danh sách việc) |
| 10 câu M-OD | Jira PR-26 comment 10636 | ngoài 22 | Chưa trả lời | Chạy mặc định | Không bắt buộc |

## 3. 22 mục: trạng thái thật (sheet hiện ghi Done #21 #22, Partly #13 #19, còn lại Open)
- **Done thật sự: 1 mục — #9 Đăng nhập lần đầu CIS rồi Booking + dấu chủ DN** (TOTP là bước tiếp, ngoài nội dung mục).
- **Xong một phần (4):** #13 Số thương mại (trần 150 USD chỉ phía gateway AA) · #19 12 bài blog mẫu (người đọc là 6 agent AI, 11/12 đạt, chưa có người) · #21 Dọn dữ liệu Nhật (đã dọn nhưng theo quyết định tech lead 08/10, không có câu trả lời ghi lại của chị; 3 tour quá ngắn vẫn là tour 1 ngày) · #22 6 câu "Hoi chi Thu" (4/6 có nội dung; câu 4 "chưa rõ", câu 6 trỏ lên trên; chưa ghi vào hệ thống).
- **Chưa làm, phía mình (2):** #2 Trang chính sách/điều khoản trên partners (404, chặn bởi #1/#3) · #10 Thử duyệt (bank + đăng 2 người: tech lead làm được; tự duyệt giá: chị, làm ngay).
- **Chờ chị (15):** #1 Điều khoản AI A/B/C · #3 Pháp nhân · #4 Quy tắc pháp lý khởi điểm · #5 Điều kiện đặt tour + API CRM · #6 Phí đoàn · #7 Bảng nghĩa vụ (gộp #1) · #8 Ai liên hệ TypeSafe · #11 10–20 tour + giá (đã có 1 bảng giá PR-31) · #12 Giá gói · #14 Đại lý pilot + hạn mức AI · #15 Quản lý đại lý · #16 48 tour voi + 25 tour chờ · #17 Nối 917 tour với NCC · #18 Ảnh/giá tham chiếu/Kayak · #20 Giọng thương hiệu.

## 4. Sai sót phải sửa trước khi chia sẻ
Trang (thu-page/decisions.json; sửa cả thu-decisions/decisions.json, README dòng 25, lthu/review.md #9):
1. Mục "Duyệt và bảo mật" + quyết định owner-access-session ("chưa đăng nhập", "sau khi chị đăng nhập… gắn dấu", tiêu đề "Buổi đầu vào hệ thống", "vào lần đầu", 60/20 phút, login_only, no_account) → "Tài khoản dùng từ 26/11 (CIS + Booking), dấu chủ DN đã gắn; còn cài mã xác thực (đặt mật khẩu mới ≥16 ký tự) và thử tự duyệt giá"; bỏ lựa chọn no_account.
2. #21 "theo câu trả lời của chị", "đang bán dạng 1 ngày" → "phía kỹ thuật đã dọn, chưa có câu trả lời ghi lại của chị; 3 tour ngắn đang hiện dạng 1 ngày, chưa có lịch trình".
3. #22 + jev-agency-content "đủ 6 câu" → "4/6 có nội dung, câu 4 chị chưa rõ, câu 6 chưa nêu người; sẽ ghi lại".
4. #10 "nhân viên nội dung" → bank: chỉ chủ DN hoặc tech lead; đăng 2 người: tech lead + một người thật (TK nhân viên nội dung chưa từng đăng nhập); chỉ tự duyệt giá cần chị.
5. "Nhật 79 tour đang bán" → "đang hiện trong catalogue" (79 khớp số live 01/12); bán được (có giá) chỉ 3/892.
6. tour-photos 9 nước → **7 nước** (Ấn Độ, Nhật, Lào, Nepal, Pakistan, Thái Lan, Việt Nam); bỏ Myanmar/Campuchia; bỏ câu "một nửa ảnh chung (30/10)".
7. Giá Excel 611/892 → **539/844**. 8. Thư mời "chỉ thiếu 3 ô" → "thân thư còn ~15 ô trống, điều khoản bảo mật chờ luật sư".
9. Tiền AI 8 tuần 80/30/160 → **80–120 / 30–45 / 160–240 USD** (tính theo tháng lịch) + TripPlanner 10/25/tháng.
10. "Luật viết đã sửa" → "đang sửa" (CIS #1767 chưa merge). 11. "Bảng 29 nghĩa vụ" → "29 dòng áp dụng theo thị trường; 60 việc, 17 cần luật sư".
12. legal-entity: thêm lựa chọn Dubai/nước khác (chị trả lời 20/10: Dubai hoặc Úc); lưu ý chị nói AA không làm với đại lý VN. priority-tours: bỏ "ngày khởi hành" (chị: tour tailor-made), ghi nhận bảng giá PR-31.
13. Nhỏ: "có lãi từ ~10 đại lý" → biên gộp 35–72%, chưa tính lương; 150 USD → "hệ thống AA tự dừng"; CRM "xoá tự động" → "xoá theo lịch, mỗi vòng có duyệt"; "1–2 ngày" → bỏ; EU hosting thêm "ước tính"; bỏ "thường gặp"; legal-review-timing thêm 8 câu luật sư S296.
14. Trang chưa có link nào và chưa có trong docs/artifacts/registry.json → thêm link theo cột cuối bảng mục 2.
Sheet (tab Tasks): G13/H13 #9 → Done, bỏ "chưa thấy đăng nhập" · H14 #10 sửa như ý 4 · H18 #14 "đã có bản nháp" → như ý 8 · H22 #18 số 10/11 → 7 nước, 162/844 tour có ảnh · H23 #19 → "6 agent AI đọc, chưa có người" · G25/H25 #21 + G26/H26 #22 → Partly done, sửa như ý 2–3 · ghi chú #11 "điền file mẫu là đủ" → trỏ gói Booking + ghi nhận PR-31. Chia sẻ: sheet đang "ai có link đều sửa được" → chỉ chị; tắt link 2 thư mục Drive cũ.

## 5. Kết luận
**Chưa chia sẻ được nguyên trạng.** Lỗi nặng là trang nói chị chưa đăng nhập; cộng 6 số sai (ý 5–11) và 4 câu nói quá (ý 1–4). Sửa ý 1–12 + sheet (G13, G25, G26, H13/H14/H18/H22/H23/H25/H26), thêm link, rút trang checklist 27/11 → rồi chia sẻ. Không bật MFA bắt buộc trước buổi A7 của chị.
