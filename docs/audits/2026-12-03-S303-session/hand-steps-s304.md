# Việc tay của tech lead sau S303 (làm ở S304 hoặc sau)

Mỗi việc dưới đây là phần cuối cùng còn thiếu để đóng một issue đã chạy trên Dev. Code đã xong; chỉ cần một thao tác mà
agent không được làm, vì cần quyền người thật, người thứ hai duyệt, hoặc trình duyệt + MFA. Agent làm phần còn lại
(chụp ảnh, kiểm API, comment Linear, đóng issue) ngay khi anh làm xong bước của mình.

| # | Issue | Anh làm gì (≈ thời gian) | Agent làm sau đó |
|---|---|---|---|
| 1 | AA-1373 Reset sign-in | CIS admin › **Platform › Staff & access** › mở dòng một tài khoản thử (đề xuất `e2e-cis-cs`, có hộp thư E2E) › **Manage access** › **Reset sign-in** › lý do ≥ 20 ký tự, ví dụ `S304 live test of the second-administrator reset` › xác nhận (2 phút) | Đăng nhập tài khoản đó bằng mã e-mail, cài lại authenticator, thử tự reset chính mình (phải bị từ chối), chụp 1440/390, đọc 2 dòng audit, đóng issue |
| 2 | AA-1370 Phí gói = 0 | CIS admin › **Platform › Settings** › `cis.billing.plan_fees_mode` đổi `reference_only` → `charge` (cần người thứ hai duyệt: chị Thư hoặc anh duyệt đề xuất của agent); sau khi agent báo xong, đổi lại `reference_only` (2 × 2 phút) | Giữa hai lần đổi: chạy bản nháp hoá đơn phần mềm, kiểm dòng giá niêm yết (không còn 0); sau khi trả lại: kiểm lại 0, đóng issue |
| 3 | AA-1372 Đại lý duyệt text AI | (a) CIS admin › **Tenants** › "E2E Pilot Rehearsal Travel" › tab **Members** › **Invite member**, người `studio-viewer` (secret `crm/dev/e2e-test-crm/pilot-rehearsal-01-agent`), vai **viewer**; (b) tắt rồi bật lại setting `cis.content.t2_requires_agency_approval` cho đại lý thử (maker-checker) (5 phút) | Nhận lời mời bằng tài khoản viewer, thử bấm duyệt (phải 403 `studio_role_forbidden`); khi setting tắt: bản AI hiện không cần bấm, dòng audit đổi setting; chụp ảnh, đóng issue |
| 4 | AA-1360 Giá trọn gói DMC | Booking › **Pricing › Price setup** › một tour thử chỉ có giá trọn gói (đề xuất tour SYNTHETIC, không dùng tour thật) › bật cho đại lý mua được (bước của người duyệt) rồi báo giá 2 người lớn (3 phút) | Kiểm giá net 1.800 USD, đúng **một** yêu cầu gửi tới DMC trong B2B desk › Supplier requests; chụp ảnh, đóng issue |
| 5 | AA-1183 Sổ secret | Tạo lại 2 token local hết hạn xoay: GitHub PAT cho MCP (github.com › Settings › Developer settings › Fine-grained tokens) và Notion integration token; dán vào chỗ cũ, khởi động lại Kiro / Claude (10 phút) | Ghi `last_rotated`, `last_tested` vào sổ secret, chạy rotation check, đóng issue |
| 6 | AA-1004 Mô hình AWS gọn | Chạy `aws sso login --sso-session aa-mgmt-sso --no-browser` và đăng nhập trên trình duyệt (2 phút); đăng nhập thử cổng Identity Center một lần (bước 6.6); quyết snapshot `db-migrate-296` (35 ngày, giữ tới 26/04/2027): giữ (tắt cảnh báo cho nó) hay xoá | Đọc phía management: vị trí OU, SCP đang áp, budget 350/450, vì sao anomaly monitor dừng sau 01/12; ghi note ADR 0001a về acc1/acc3; đóng hoặc ghi phần còn lại |

## Cần chị Thư (sau buổi họp 04/12)

| Issue | Cần gì | Agent làm sau đó |
|---|---|---|
| AA-1111 MFA cho admin | Chị cài authenticator trên trang **Security** (quét QR; không chụp màn hình mã QR) | Bật `cis.platform.admin_mfa_required` + Booking `staff_admin_mfa_required`, thử đăng nhập không mã phải bị từ chối, đóng issue |
| AA-1189 Giá theo đại lý | Chị tự duyệt một bản giá tay trong phiên Booking của chị (Pricing › Price setup) | Kiểm dòng tự duyệt ở tab self-approvals, đóng issue |

## Không chặn gì

- Thư mục `scripts/` trên S3 bucket bronze: để nguyên (tech lead quyết 03/12).
- `skill/dist/aa-lessons.zip`: upload lên claude.ai khi tiện.
