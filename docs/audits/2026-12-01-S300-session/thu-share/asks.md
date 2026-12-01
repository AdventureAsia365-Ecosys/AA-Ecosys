# S300 — Kiểm lại 22 mục trong sheet của chị Thư bằng bằng chứng gốc (01/12/2026, chỉ đọc)

Nguồn đọc trực tiếp hôm nay: sheet "Thu – Open asks from Nghiep (AA platform)" tab Tasks G5:H26; sheet "Jev review for
Ms. Thư (2026-09-30)" tab "Hoi chi Thu", "Da chot", "Hoc tu chi Thu"; Jira PR-13, PR-15, PR-18 (comment list); Cognito
pool workforce (acc2) + CloudTrail acc2 (Token_POST / login_POST / verifyCode_POST từ 18/10); curl trang live; code
`AA-Booking@origin/main f4cc720c`; repo gốc. Không ghi gì lên sheet, Jira, Linear, Dev hay AWS. Không in e-mail, số
điện thoại hay mã người dùng của chị.

## Chị Thư đã đăng nhập chưa? — CÓ (2 lần)

- Tài khoản của chị trong pool workforce: tạo 18/10, trạng thái CONFIRMED, nhóm `cis-admin` + `booking-admin`,
  **chưa đăng ký mã xác thực TOTP** (danh sách MFA rỗng). Pool đăng nhập bằng mã e-mail hoặc mật khẩu, MFA "optional".
- CloudTrail (`Token_POST` mang `sub` của tài khoản chị): **27 lần làm mới phiên thành công**, chỉ từ máy chủ CIS và
  Booking, ở hai đợt:
  - **26/11**: đăng nhập bằng mã e-mail lúc **11:12–11:13** (giờ VN) vào **CIS**, rồi **Booking** lúc 11:14–11:18;
    phiên giữ tới ~12:57. Trùng buổi họp chủ DN 26/11 11:00 (log S295).
  - **01/12 (hôm nay)**: 10:51–10:59 vào **CIS** (một lần nhập sai mã, lần sau đúng), rồi **Booking** 11:00; phiên còn
    chạy tới 14:19.
- Cả hai đợt dùng trình duyệt **Mac**; trong toàn bộ lịch sử pool (từ 18/10) chỉ có đúng hai ngày này có lượt đăng nhập
  từ Mac (tech lead dùng Windows, agent dùng Linux/headless). Kết luận: gần như chắc là chính chị đăng nhập.
- Dấu "chủ doanh nghiệp": lane song song (`login.md` cùng thư mục, đọc CIS API `GET /api/admin/platform/staff` hôm nay)
  ghi `is_business_owner = true`, gắn 26/11 11:16 (3 phút sau lần đăng nhập đầu), `last_login_at` 01/12 13:30, và một
  lần đăng nhập lại CIS 13:09 / Booking 13:25 hôm nay. Phần CloudTrail ở trên do lane này tự kiểm độc lập và khớp.
  Dấu chủ DN mình chưa tự đọc lại (không có DB/API trong lane này).
- => Ghi chú H13 trên sheet ("Chưa thấy lần đăng nhập đầu tiên") và trang quyết định ("chưa đăng nhập") **đang sai**.

## Bảng 22 mục

| # | Việc (cột E, rút gọn) | Sheet G | **Trạng thái thật** | Bằng chứng mạnh nhất |
|---|---|---|---|---|
| 1 | Chọn A/B/C cho điều khoản AI | Open | **Chờ chị** | Live 01/12 `portal.lumiguides.it.com/legal/partner-terms` 200: "Draft v0.7 · last updated 12 November 2026", banner "Draft — pending legal review". `docs/legal/register.md:317-321` §(c) Decisions log trống. |
| 2 | Trang chính sách & điều khoản trên partners trước khi cho Google index | Open | **Chưa làm (phía mình)**, chặn bởi #1/#3 | curl 01/12: `/privacy`, `/terms`, `/legal` = 404; header `x-robots-tag: noindex, nofollow` + meta robots noindex. |
| 3 | Pháp nhân ký hợp đồng; hỏi kế toán/luật sư Úc | Open | **Chờ chị** | `docs/legal/readiness-packet.md`: 32 chỗ "[to be confirmed]"; register §(c) trống. |
| 4 | Duyệt bộ quy tắc pháp lý khởi điểm | Open | **Chờ chị** | Như #3; DPA annex 3 dòng Jev `[To confirm]` (`docs/legal/dpa-annex-3-subprocessors.md:122`). |
| 5 | Xác nhận điều kiện đặt tour + API CRM riêng | Open | **Chờ chị** | Hệ thống chạy số mặc định (S299 Jira draft); không có trả lời của chị (Jira PR không có comment của chị sau 20/11). Không kiểm live (cần đăng nhập Booking). |
| 6 | Duyệt điều khoản phí đoàn / chỗ giữ không dùng | Open | **Chờ chị** | Seed bk-048/bk-044 ở trạng thái draft; **trạng thái live chưa kiểm** (cần đăng nhập Booking). |
| 7 | Bảng 29 nghĩa vụ cần luật sư | Open | **Chờ chị** (gộp vào #1) | Cùng quyết định thời điểm mời luật sư. |
| 8 | Ai liên hệ TypeSafe về DPA | Open | **Chờ chị** | Annex 3 dòng 122/221 "[To confirm]". Sheet Jev "Hoi chi Thu" câu 6 chị chỉ ghi "Cau tra loi o tren" (không nêu người); "Da chot" #6 chị ghi "Cần bàn". |
| 9 | Đăng nhập lần đầu CIS rồi Booking; sau đó tech lead bật dấu chủ DN | Open | **Done** (đúng như cột E). Việc tiếp (không thuộc cột E): cài TOTP | CloudTrail: CIS 26/11 11:12–11:13, Booking 26/11 11:14; lại CIS + Booking 01/12 10:59–11:00 (xem mục trên). Dấu chủ DN `is_business_owner = true` từ 26/11 11:16 (lane `login.md`, CIS staff API). Cognito: danh sách MFA rỗng → chưa có TOTP (A7 của guide onboarding). |
| 10 | Thử duyệt: (1) TK ngân hàng thử + khoá chi 24 h; (2) tự duyệt giá đại lý; (3) đăng tour với người thứ hai thật | Open | **Chưa làm**; (1) và (3) **làm được không cần chị**, (2) cần chị và **làm được ngay** (chị đã đăng nhập, dấu chủ DN đã có) | Code `backend/app/suppliers/bank_accounts.py:9-15, 213-225`: chỉ **chủ DN** (dấu `is_business_owner`) duyệt TK ngân hàng, **tech lead** (dấu `is_owner`) là người duyệt dự phòng; admin khác 403 `bank_approver_not_allowed`; E2E owner / Preview không được (`self_approval.eligible_session`). `backend/app/auth/self_approval.py:1-24`: tự duyệt giá đại lý chỉ chủ DN + 2 công tắc policy. (3): cần "a real second person", E2E không được làm checker (backlog §2 S290 (c)) — tech lead + nhân viên làm được. Ghi chú H14 trên sheet ("hệ thống không cho người khác làm thay") **sai** với (1) và (3). |
| 11 | 10–20 tour ưu tiên + giá thật + ngày khởi hành | Open | **Chờ chị** | S299 jira-drafts:88/153: đo 30/11 `trip_plans_sellable=3 / 892`, 2 ngày khởi hành mở. Mẫu file: xem mục "Mẫu điền thông tin" bên dưới. |
| 12 | Chốt bảng giá gói | Open | **Chờ chị** | Live partners 01/12: Content Studio 149/349/699 USD/tháng; CRM Core 19 / Pro 29 USD/người (tối thiểu 3); TripPlanner 49/99 USD/site; Enterprise từ 699. Khác bảng 04/11 (299/799/1.499). |
| 13 | Xác nhận số thương mại (hạn mức AI, 0/3/6 %, RRP +25 %, Powered by AA, trần 150 USD Anthropic) | Partly done | **Xong một phần** (đúng) | `docs/audits/2026-12-01-S300-session/oc025-after/gateway_status.txt:6`: anthropic-direct ON, cap 150 USD, MTD 0.0021. Trần trên console Anthropic **chưa kiểm**. Các số còn lại chạy mặc định, chưa được chị xác nhận. |
| 14 | Chọn đại lý pilot + hạn mức AI trong thư mời | Open | **Chờ chị** | Thư mời có ô `[●] USD` trống; chưa có đại lý thật. |
| 15 | Xem quản lý đại lý (tạm ngưng / ngừng / khôi phục) | Open | **Chờ chị** | Jira PR-18: 5 comment, mới nhất 06/11 của tech lead; chị chưa phản hồi. |
| 16 | Duyệt 48 tour cưỡi voi + 25 tour chờ duyệt | Open | **Chờ chị** (không hạn chót) | S299 Jira draft: 48 tour vẫn giữ (30/11). |
| 17 | Nối 917 tour cũ với nhà cung cấp | Open | **Chờ chị** | S290 log: 917 chưa nối, 0 gợi ý tự động; không có số mới hơn. |
| 18 | Ảnh bìa (730), giá tham chiếu (281), Kayak 9→10 ngày trong Excel | Open | **Chờ chị** (phía hệ thống Kayak đã 10 ngày) | Số 10/11 (PR-22 comment 10630); Kayak hệ thống 10 ngày (PR-22 comment 10641); ô Excel gốc chưa kiểm. |
| 19 | Người đọc 12 bài blog mẫu trước khi chốt chất lượng | Partly done | **Xong một phần**, nhưng **người đọc là AI** | `docs/audits/2026-12-01-S300-session/aa1169-panel/README.md`: **6 agent AI** (2 panel), không phải người; 0/12 chữ hợp đồng, 11/12 đạt, 1 bài (t9b-029) có lời hứa không có trong nguồn → chưa đạt tiêu chí; chưa đo lại. Ghi chú H23 "Nhóm đọc nội bộ" dễ hiểu nhầm là người — nên ghi "nhóm đọc bằng AI". |
| 20 | Đọc bài mẫu giọng thương hiệu | Open | **Chờ chị** | PR-17 Backlog, không có trả lời. |
| 21 | Dọn dữ liệu Nhật (24 dòng Gunma, 3 tour quá ngắn, 3 cặp trùng) | **Done** | **Xong một phần — không phải "theo câu trả lời của chị"** | Jira PR-15: câu hỏi 3 nhóm ở comment 10462 (07/10 17:58); **chị chưa từng trả lời** (comment của chị 10460 lúc 15:30 cùng ngày chỉ nói dùng file Japan newtemplate, trước khi có câu hỏi; sau đó không có comment nào của chị). Việc dọn do tech lead tự quyết 08/10 (S218 log mục "Quyết định của Nghiệp" dòng 14): Gunma loại (24), dòng SUP lặp không NCC bỏ, giữ cả cặp kayak và cặp "Great Places to Walk" (đổi tên theo sweep 26/10, **chưa kiểm live**). **3 tour quá ngắn không được bổ sung lịch trình** — đang là mục 1 ngày. Có thể có cặp trùng mới "Iriomote Mangrove Kayak and Waterfall Trek" ×2 (thấy 26/10, chưa kiểm lại). PR-15 Japan: 104 thô / 79 active / 78 Master (comment 10464, 08/10). |
| 22 | Trả lời 6 câu tab "Hoi chi Thu" | **Done** | **Xong một phần** | Đọc trực tiếp tab (sửa lần cuối 01/10): câu 1 (ngưỡng keyword theo 4 nấc), 2 (câu chung chung = visa, thời tiết theo mùa…), 3 (Bhutan > 50 % số ngày, dưới 2 ngày không tính), 5 (Jev chạy tốt ở local, production cần cách khác: Opus hoặc Luna) **có trả lời**; câu 4 chị ghi **"chua ro cau hoi nay"** (chưa hiểu câu hỏi); câu 6 chị ghi **"Cau tra loi o tren"** (không nêu ai liên hệ TypeSafe). Không có dấu vết trong repo/Jira là các câu trả lời đã được ghi nhận hay đưa vào hệ thống (PR-13 không có comment nào nhắc tới; S206 log ghi "chưa trả lời"; README quyết định S300 còn ghi "Chép 6 câu trả lời vào repo" là việc phải làm). Tab "Da chot" còn 2 câu chị hỏi lại ("21 nước định sẵn cho tenant hay 21 nước mình có tour?") chưa thấy phía mình trả lời. Ghi chú H26 "Các câu trả lời đã được đưa vào hệ thống… Không cần chị làm thêm" **nói quá**. |

## Đếm

| Trạng thái thật | Mục | Số |
|---|---|---|
| Done (đủ như cột E) | #9 | **1** |
| Xong một phần | #13, #19, #21, #22 | 4 |
| Chưa làm (phía mình) | #2 (chờ #1/#3), #10 ((1) và (3) làm được ngay, (2) cần chị) | 2 |
| Chờ chị | #1, #3, #4, #5, #6, #7, #8, #11, #12, #14, #15, #16, #17, #18, #20 | 15 |

## Mẫu điền thông tin lần trước (cho #11, #17)

Không phải file rời trong Drive/repo: mẫu được **tải từ trong Booking admin**, hướng dẫn ở
`docs/guides/booking-price-setup.md` (+ `.vi.md`) và `docs/guides/business-owner-onboarding-and-pricing.md` (+ `.vi.md`):

- **Tour pack / workbook giá**: Booking › **Price setup**, lọc tour (hoặc một nước) → **Download workbook** (điền sẵn
  tour + ngày khởi hành) → **Import workbook** › Check (`booking-price-setup.md:189-191, 235, 283`).
- **Supplier pack (bản trắng)**: Booking › Supply › Suppliers › **Import supplier pack** › **Download the blank pack**,
  sheet "Read me" giải thích từng cột (`booking-price-setup.md:86`); rate sheet từng NCC: **Import rate sheet** ›
  **Download the template** (`:78-79`).

## Phải sửa trước khi gửi trang quyết định cho chị (`thu-page/decisions.json`)

1. "Duyệt và bảo mật" + `owner-access-session.context_vi`: "chưa đăng nhập / chưa có lần đăng nhập đầu tiên" và "sau
   khi chị đăng nhập, tài khoản được gắn dấu chủ DN" → sai; chị đã vào CIS và Booking 26/11 và 01/12, dấu đã gắn 26/11.
   Câu hỏi nên đổi thành: cài TOTP (ngồi cùng tech lead) + thử tự duyệt giá. Sheet H13 cũng phải sửa, G13 → Done.
2. `closable_now` #21: bỏ "theo câu trả lời của chị"; "đang bán" mâu thuẫn với 3/892 tour bán được (nên ghi "đang có
   nội dung"); rename cặp kayak / đi bộ và số 79 nên ghi rõ là số đo 26/10 nếu chưa đo lại live.
3. `closable_now` #22: không ghi "đã trả lời đủ 6 câu"; câu 4 chị chưa hiểu câu hỏi, câu 6 chưa nêu người.
4. `closable_now` #10: duyệt TK ngân hàng là **tech lead** (người duyệt dự phòng), không phải "nhân viên nội dung".
