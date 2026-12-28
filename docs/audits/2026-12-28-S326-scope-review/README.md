# S326 (28/12/2026): rà tính năng so với scope, việc sau họp 17/12, chatbot và Amazon Quick

Cách làm: 6 agent đọc (CIS, Booking, Partner + Website, TripPlanner + dùng chung, trợ lý AI, Amazon Quick), mỗi báo cáo có một agent khác phản biện. Chỉ đọc tài liệu, code và trang AWS; không thử lại hệ thống live. Mọi bằng chứng live là trên Dev với đại lý thử.

## Kết luận

- 99 năng lực được rà: 62 đã chạy trên Dev, 25 làm một phần, 2 có code nhưng chưa kiểm live, 5 tạm gác, 3 chưa bắt đầu, 2 đã bỏ theo quyết định (vài dòng trùng giữa các app; số trước khi tính các đính chính dưới đây).
- Thứ chặn đại lý thật đầu tiên chủ yếu là dữ liệu và quyết định: 13 trên 952 tour bán được (phần lớn giá giả lập), chưa có ngày thử nghiệm, chưa có đại lý đầu tiên, chưa ký thoả thuận dữ liệu.
- 12 việc sau họp 17/12 đã đóng ở Linear. Còn chờ người: KAN-98 (DMC thật), KAN-100 (quy tắc SKU), chủ doanh nghiệp tự duyệt lần đầu, người dự phòng (AA-1110), Quick.
- Chatbot hỏi đáp thật chỉ có ở TripPlanner. CRM có thiết kế đã duyệt (AA-704), chưa code, đang tạm dừng theo D3 ngày 17/12.

## Lỗ hổng code chưa có issue

1. Chat của TripPlanner trên trang đại lý tìm trong toàn bộ kho tour AA, không giới hạn theo đại lý. Đại lý không đánh dấu pilot đang bật chat mặc định.
2. Giá "từ" của đại lý lấy dòng giá thấp nhất, không phải phương án giá mặc định.
3. Trang bắt đầu của đại lý chưa có logo và lời giới thiệu (hợp đồng dữ liệu CIS chưa có hai trường này).
4. Booking cho đăng hợp đồng DMC không có bậc phí huỷ (BK-08 của đợt rà S318).
5. Trang tour công khai theo thương hiệu đại lý chỉ hiện chữ của AA, chưa hiện bản viết lại của đại lý.

Cần quyết định: ngoài môi trường chạy thật, mail gửi DMC và nhắc nợ đều về hộp thư nhân viên, và Booking chưa được nêu trong phạm vi thử nghiệm trên Dev (BK-02).

## Amazon Quick (đọc trang AWS ngày 28/12/2026)

- Không có ở us-west-1. Gần nhất là us-west-2.
- Tài liệu hiện ghi phần nhúng chat chỉ áp dụng cho chat agent đời cũ. Một bài blog AWS vẫn quảng bá việc nhúng, nên hai nguồn chưa khớp.
- Khách không đăng nhập: không có chat agent trong phần nhúng ẩn danh.
- Giá gói tổ chức: 3, 20 hoặc 40 USD mỗi người mỗi tháng, cộng 250 USD mỗi tài khoản mỗi tháng. Gói Plus 20-25 USD mỗi người, không có phí 250 USD, dùng trên web của Quick.
- Namespace tách người dùng, không tự tách tài nguyên dùng chung.

Nguồn: https://aws.amazon.com/quick/pricing/ ; https://docs.aws.amazon.com/quick/latest/userguide/regions-and-ip-ranges.html ; https://docs.aws.amazon.com/quick/latest/userguide/working-with-agents.html ; https://docs.aws.amazon.com/quicksight/latest/APIReference/API_AnonymousUserEmbeddingExperienceConfiguration.html ; https://docs.aws.amazon.com/quick/latest/userguide/supporting-multitenancy-with-isolated-namespaces.html

## Chưa kiểm

Mail của GAPV, bản ghi họp trên claude.ai, và chất lượng trả lời tiếng Việt của Quick (chưa mở tài khoản thử).

## Quyết định sau rà (tech lead, 28/12/2026)

Không dùng Amazon Quick; chỉ làm trợ lý của mình (AA-704 cho đại lý, AA-1487 cho nhân viên). Lỗ hổng 2 và 4 đã sửa và kiểm live cùng ngày (AA-1486).
