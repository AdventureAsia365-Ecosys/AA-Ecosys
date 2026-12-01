# Chị Thư đã từng đăng nhập chưa? (kiểm 01/12/2026, S300, chỉ đọc)

**Kết luận: CÓ, đã đăng nhập.** Lần đầu 26/11/2026 lúc 11:12–11:13 (giờ VN) vào CIS admin, rồi Booking lúc 11:14.
Hôm nay 01/12 đăng nhập lại 2 lần (10:59 và 13:09) vào CIS, và vào Booking lúc 11:00 và 13:25. Dấu "chủ doanh
nghiệp" đã gắn 26/11 lúc 11:16. **Chưa cài mã xác thực (TOTP)**, mỗi lần chỉ đăng nhập bằng mã gửi qua e-mail.

=> Câu "thư mời gửi lại 24/11, chưa đăng nhập" trên trang quyết định (mục #9 / `owner-access-session`, cả
`thu-page/decisions.json` lẫn `thu-decisions/decisions.json` + README dòng 25) và trong `lthu/review.md` #9 **đã lỗi
thời, phải sửa trước khi chia sẻ**. Câu "sau khi chị đăng nhập, tài khoản được gắn dấu chủ doanh nghiệp" cũng sai: dấu
đã gắn rồi.

## Bằng chứng theo từng hệ thống

| Hệ thống | Đã đăng nhập? | Lần gần nhất | Nguồn |
|---|---|---|---|
| Cognito WORKFORCE (`aa-workforce-dev`, acc2) | Có | 01/12 13:09 (mã e-mail, client CIS admin); phiên còn làm mới token tới 14:05 | `list-users`/`admin-get-user` + CloudTrail `lookup-events` (cognito-idp) |
| CIS admin | Có, lần đầu 26/11 11:13 | `last_login_at` = 01/12 13:30 (06:30 UTC) | CIS API `GET /api/admin/platform/staff` (phiên E2E cis-admin, chỉ đọc) + audit `staff.request` |
| Booking admin | Có, lần đầu 26/11 11:14 | 01/12 13:25 | CloudTrail: `OAuth2_Authorize_GET` + `Token_POST` 200 trên client `aa-workforce-dev-booking-staff`, mang `sub` của chị |
| CRM staff console (`/staff`) | Không, và không có quyền | — | Hàng staff có `crm_roles = []` |
| Tài khoản đại lý thử (pool `aa-partner-dev` / `aa-external-dev`) | Chưa có tài khoản | — | Không có user nào của chị trong 2 pool này (Part B của guide chưa làm) |
| Google Workspace | Ngoài phạm vi | — | — |

### Cognito WORKFORCE
- User của chị: `UserStatus = CONFIRMED`, Enabled, tạo 18/10/2026 18:20, `UserLastModifiedDate` vẫn 18/10 (không đổi gì
  từ đó), `email_verified = true`.
- MFA: `UserMFASettingList` rỗng, `PreferredMfaSetting` không có => **chưa có TOTP**. Pool để MFA `OPTIONAL`, cách
  đăng nhập đầu tiên cho phép `EMAIL_OTP` hoặc `PASSWORD`.
- `admin-list-user-auth-events` không dùng được: pool ở tier ESSENTIALS, chưa bật Advanced security
  (`UserPoolAddOnNotEnabledException`). Thay bằng CloudTrail.
- CloudTrail 26/11 (03:30–06:30 UTC): 11:12:31 authorize CIS admin → 11:12:39 `login_POST` → 11:13:06 `verifyCode_POST`
  (mã e-mail) → 11:13:07 `Token_POST` 200; 11:14:24 Booking authorize + token. Trình duyệt Mac. (Cùng lúc, tài khoản
  tech lead đăng nhập từ máy Windows bằng mật khẩu + TOTP lúc 11:04, nên phiên Mac không phải của tech lead.)
- CloudTrail 01/12: 10:51 nhập mã sai một lần (`verifyCode_POST` 400 lúc 10:58), 10:59 đăng nhập thành công; 11:00 Booking;
  13:07–13:08 đăng xuất cả hai; 13:09 đăng nhập CIS lại; 13:25 Booking. Cùng trình duyệt Mac.
- Chưa quét CloudTrail khoảng 18/10–25/11 (quá nhiều sự kiện E2E); audit CIS `staff.request` của chị bắt đầu từ 26/11,
  khớp với việc lần đầu là 26/11.

### CIS staff directory (hàng staff của chị)
- Role CIS `admin`, Booking `admin`, CRM: không có. `is_active = true`, `is_owner = false` (không phải chủ nền tảng; chỉ
  tech lead là owner), `is_business_owner = true`, `linked = true` (đã gắn danh tính Cognito ở lần đăng nhập đầu).
- `invite_status = sent`. Ba lần gửi thư mời (audit `staff.invite_sent`, SES nhận):
  1. 18/10/2026 19:27 (giờ VN), lúc tạo tài khoản;
  2. 24/11/2026 12:29, gửi lại;
  3. 26/11/2026 11:11, gửi lại (2 phút trước lần đăng nhập đầu).
- Tiêu đề thư mời: **"You've been added to Adventure Asia staff admin"** (tiếng Anh, nút trên trang /login: "Sign in
  with company email", thư ghi "There is no password").
- Lịch sử khác trên hàng: 18/10 tạo (CIS admin + Booking admin), 18/10 tạm bỏ Booking admin; 23/11 áp preset
  `business_owner` (Booking admin lại); 26/11 11:16 tech lead gắn dấu chủ doanh nghiệp.

## Chị cần làm gì bây giờ
1. **Không cần đăng nhập lần đầu nữa**: Part A1–A6 của `docs/guides/business-owner-onboarding-and-pricing.md` đã xong
   (tạo hàng, preset, thư mời, CIS, dấu chủ DN, Booking).
2. **Còn A7 – cài mã xác thực (khoảng 10 phút, cần tech lead ngồi cùng)**: tech lead chạy `staff-totp-enroll` cho địa
   chỉ của chị (runbook Infra `docs/runbooks/staff-admin-mfa.md`), chị thêm setup key vào app authenticator trên điện
   thoại (tên `AA Staff (dev)`, Time based), nhập mã 6 số; tech lead chạy `staff-totp-check`. Sau đó mới bật được công
   tắc bắt buộc MFA cho admin (Infra #935, AA-1111). Lưu ý: bật công tắc trước khi chị có TOTP sẽ khoá chị ra.
3. **Các bước thử chỉ chị làm được (mục #10)**: chủ DN tự duyệt giá cho đại lý thử — làm được ngay vì dấu đã có và chị
   đăng nhập được Booking.
4. **Part B (tài khoản đại lý thử của chị)**: chưa bắt đầu; chưa có user của chị trong pool partner/external.

## Việc phải sửa trên trang quyết định trước khi chia sẻ
- `has_vi` và `context_vi` của mục owner-access: bỏ "chưa đăng nhập", ghi "đã đăng nhập CIS và Booking từ 26/11; dấu chủ
  doanh nghiệp đã gắn; còn cài mã xác thực".
- Hai lựa chọn "đăng nhập, cài mã xác thực..." nên đổi thành "cài mã xác thực (10 phút) + thử tự duyệt giá" và "chỉ cài
  mã xác thực"; thời lượng giảm (không còn bước đăng nhập lần đầu).
- `README.md` dòng 25 (#9) và `lthu/review.md` #9: đổi trạng thái thành Done (đăng nhập) / Open (TOTP).

## Cách kiểm (chỉ đọc, 0 USD)
`aws cognito-idp list-user-pools / list-users / admin-get-user / describe-user-pool / list-user-pool-clients`,
`aws cloudtrail lookup-events` (EventSource cognito-idp, 30/11–01/12 và 26/11 03:30–06:30 UTC), CIS admin API qua phiên
E2E cis-admin đã lưu (`GET /api/admin/platform/staff`, `GET /api/admin/platform/audit?scope=all&actor=…` và
`&resource_id=…`). Không ghi gì vào Cognito, DB, repo hay sheet. Không in e-mail, số điện thoại, sub hay id của chị.
