# Trang quyết định tuần — 14–18/12/2026 (S315)

Chỉ việc cần người. Việc Dev đảo lại được đã làm theo đề xuất và ghi trong log phiên.

## Đã chốt trong tuần (để tra lại)

- Booking: quyền duyệt chỉ còn ở Admin; vai Product & operations chỉ nhập (AA-1451, đang làm).
- Ba tài khoản giữ vai tuỳ chỉnh được chuyển sang vai chuẩn ngay (đã làm).
- Ảnh bìa địa điểm tách thành issue riêng (AA-1452); AA-1435 đóng với phạm vi ảnh bìa tour.
- Image Scan: ngoại lệ có hạn tới 15/01/2027 cho 3 CVE busybox arm64 đang chờ bản vá Alpine.
- Không đăng số liệu DMC lên KAN-98: dữ liệu hệ thống là giả lập, chị Thư tự nhập dữ liệu thật.
- Trên Dev, agent tự chạy các bước duyệt bằng danh tính E2E; chỉ bước thật sự cần người mới gom lại hỏi một lần.

## D1 — Các bước cần người, gom làm một lần (AA-1158, AA-1189)

Code chỉ cho đúng tài khoản chủ doanh nghiệp tự duyệt, và quy tắc hai người chặn người nhập tự duyệt; mọi danh tính E2E
bị chặn có chủ ý. Ba bước còn lại:
1. Duyệt tài khoản ngân hàng thử ••••9792 trên SUP-000018 bằng vai duyệt dự phòng.
2. Chị Thư tự tạo và kích hoạt một nhà cung cấp thử.
3. Chị Thư tự duyệt một bản giá thử trên trang Hôm nay.

- **A (khuyến nghị):** làm cả ba trong một lần đăng nhập ở buổi gặp tuần (agenda mục 2; cần mã TOTP của chị).
  Sau đó agent kiểm khoá chi trả 24 giờ (409) và dòng "tự duyệt" trong nhật ký.
  - Chi phí: 0. Hoàn tác: rút lại duyệt (Withdraw), ẩn nhà cung cấp thử, rút lại bản giá thử.
- **B:** cho phép trên Dev một danh tính E2E finance nhập tài khoản ngân hàng SYNTHETIC để E2E owner duyệt bước 1
  (đổi hàng rào của agent); bước 2–3 vẫn chờ chị.
- **Giải thích trước.**

## D2 — AA-1117: ngày go-live và ngày bắt đầu dữ liệu pilot

Hai dòng GL-18 và GL-19 của cổng go-live là của chủ doanh nghiệp. Có ngày thì cần khoảng 3–4 tuần dựng prod.

- **Khuyến nghị:** hỏi chị trong buổi gặp tuần (agenda mục 1). Mặc định đang dùng: sẵn sàng pilot nội bộ 31/12/2026,
  chưa có ngày chạy thật.
  - Chi phí: 0 tới khi dựng prod. Hoàn tác: đổi ngày trong checklist go-live.
- **Giải thích trước.**
