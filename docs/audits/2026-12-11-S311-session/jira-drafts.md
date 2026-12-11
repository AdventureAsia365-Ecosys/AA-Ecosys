# Nháp Jira S311 (11/12/2026) — ĐÃ ĐĂNG sau khi Nghiệp duyệt ("ok đăng đi", ~20:45): PR-41 #10821, PR-42 #10822, PR-38 #10823, PR-20 #10824; PR-44 không comment

Khung soạn lúc 12:40; số liệu điền từ state-snapshot lúc chốt phiên. Chỉ việc đã ship + kiểm live.

## PR-41 — Booking: sau xác nhận (story dưới PR-25)
Nội dung sẵn đăng (comment thứ 2 trên PR-41):

Cập nhật 11/12:

* **Huỷ và đổi ngày:** khi đại lý huỷ, phí của nhà cung cấp tính theo bậc trong hợp đồng; màn hình hồ sơ cho AA thấy AA giữ lại hay phải bù bao nhiêu (thử trên Dev: phí NCC 216 USD, AA bù 216 USD). Đổi ngày tạo báo giá mới cho đại lý. Phí huỷ với đại lý giữ nguyên.
* **Xác nhận booking với nhà cung cấp:** mã xác nhận NCC đã trả lời được điền sẵn, ghi rõ lấy từ yêu cầu nào; nhân viên vẫn bấm xác nhận từng dòng. Dòng chưa có giá net được nhắc "nhập net trước khi đặt".
* **Dừng bán (stop-sale):** danh sách chờ người thứ hai xem chỉ còn các ngày đang hiệu lực; ngày đã qua nằm ở mục riêng. Người nhập vẫn không tự duyệt được.
* **Nhà cung cấp trả lời bằng một link:** mỗi email yêu cầu gửi nhà cung cấp có một link; nhà cung cấp mở trên điện thoại, không cần đăng nhập, chọn Xác nhận / Không làm được / Xác nhận với giá mới. Câu trả lời đi đúng đường như nhân viên nhập. Đã có trên Dev; phần trả lời trọn vòng sẽ thử thật khi tôi chạy kiểm tay (trên Dev email nhà cung cấp được chuyển về hộp thư nội bộ).

Câu → bằng chứng: TC-000057 walk (S311 l1, 216 USD); TC-000058 + 3 stop-sale thử (l10/evidence, audit đọc gộp 11/12 ~13:10).

## PR-42 — Booking: quy tắc duyệt đội 3 người (story dưới PR-25)
Nội dung sẵn đăng:

Cập nhật 11/12:

* **Vai nhập liệu cho người viết nội dung và chăm sóc B2B:** nhập bảng giá, mùa, nhà cung cấp; không có quyền duyệt, không xem tài khoản ngân hàng, hoá đơn hay lãi lỗ. Giá nhập vào vẫn chờ chị duyệt. Đã gắn cho tài khoản info@ và kiểm bằng chế độ xem dưới quyền: 4 trang nhập mở được, 5 trang tiền bị chặn.
* **Trước khi có đại lý trả tiền đầu tiên:** 3 quyền tự duyệt tiền của chủ doanh nghiệp sẽ tắt, đã ghi vào danh sách việc trước khi lên chạy thật.

Câu → bằng chứng: d2/apply_role.cjs --view-check 12:25 (22 quyền, 0 quyền duyệt; 200 ×4, 403 ×5); go-live GL-27.

## PR-38 — Portal đại lý: trang đầu cho đại lý (story dưới PR-23)
Nội dung sẵn đăng:

Cập nhật 11/12:

* **Trang "Hôm nay" của CRM theo vai:** chủ đại lý và trợ lý thấy đúng việc của mình; khi đại lý tắt hiển thị giá, trợ lý không thấy số tiền. Kiểm trên Dev: 34/34 mục đạt.
* **Mời thành viên:** khi hết ghế, nút mời báo rõ và không gửi được; lời mời cũ quá hạn tự thu hồi; đăng nhập lại sau khi bị gỡ khỏi đại lý bị chặn ngay. Kiểm trên Dev: 11/11 mục đạt.
* **Mật khẩu đầu tiên:** thành viên được mời tự chọn mật khẩu ngay trên trang mời, mật khẩu quá phổ biến bị từ chối, rồi đăng nhập và cài ứng dụng xác thực như cũ. Đã thử trọn vòng trên Dev: mời → đặt mật khẩu → vào đại lý với vai trợ lý.

Câu → bằng chứng: l8/verify_today.cjs 34/34; aa1399 two-context 11/11 (ảnh aa1399/).

## PR-44 — CRM M365/SMTP/lịch
- Hôm nay không có thay đổi ship → không comment.

## PR-20 — Báo cáo nền tảng kỳ 9 (08–11/12/2026), comment trên epic, tag @thule

@thule Báo cáo nền tảng kỳ 9 (08–11/12/2026). Mọi số đo trên Dev với dữ liệu thử; chi tiết và ảnh ở comment trong tuần trên PR-25, PR-26, PR-38, PR-41, PR-42.

**Tóm tắt tuần**

* **Cách làm việc:** hệ thống tự quyết các việc lặp lại theo luật, người chỉ xem ngoại lệ; mọi bước duyệt liên quan tiền, giá, pháp lý vẫn giữ hai người. Mỗi thứ Sáu có một trang quyết định tuần cho tech lead (trang đầu tiên hôm nay, 10 mục đã chốt).
* **Booking:** một kiểu duyệt cho mọi trang giá; voucher chỉ phát khi đã trả đủ và đã xác nhận đủ; huỷ và đổi ngày sau xác nhận tính phí nhà cung cấp theo bậc hợp đồng (phí huỷ với đại lý giữ nguyên); mã xác nhận nhà cung cấp điền sẵn; dừng bán chỉ còn ngày đang hiệu lực. Đã lên Dev, đang chờ thử trọn vòng: nhà cung cấp trả lời bằng link trong email; dòng "Hệ thống tự quyết" trên trang Hôm nay của chị.
* **CRM cho đại lý:** trang Hôm nay theo vai; mời thành viên có giới hạn ghế; thành viên mới tự chọn mật khẩu ngay trên trang mời, mật khẩu quá phổ biến bị từ chối; thùng rác giữ 30 ngày.
* **Nội dung (CIS):** tour có hoạt động cưỡi voi giờ giao cho người viết sửa vài chữ (45 tour đang chờ ở chị sẽ chuyển sang trong lượt chạy hằng ngày tới); bản cũ chưa sửa không duyệt nhầm được.
* **Vai trò đội 3 người:** tài khoản info@ có vai nhập giá, mùa, nhà cung cấp, không có quyền duyệt; giá nhập vẫn chờ chị duyệt.
* **An toàn:** diễn tập tài khoản khẩn cấp đạt; GuardDuty theo dõi tài khoản AWS từ 09/12, chưa có cảnh báo thật; tài liệu pháp lý viết trung tính, chờ chị ghi pháp nhân sau khi lên chạy thật.

**Tiếp theo:** cảnh báo cho chị khi đại lý huỷ mà AA phải trả phí nhà cung cấp; trang Quên mật khẩu riêng cho đại lý; duyệt bảng giá hàng loạt khi nhập giá lần đầu; nội dung chờ xuất bản hiện trên Hôm nay; giới hạn chi phí AI hằng ngày.

**Cần chị:** không có việc gấp. Khi lên chạy thật, ghi pháp nhân và nước đăng ký để cập nhật các trang pháp lý.

Câu → bằng chứng: các comment trong tuần + `docs/audits/2026-12-11-S311-session/` (decisions.md, trang-role-guide.md, wave1-verification.md).
