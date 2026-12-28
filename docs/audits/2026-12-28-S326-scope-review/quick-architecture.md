# AWS Quick cùng hệ thống AA: phương án kiến trúc (đề xuất, 28/12/2026)

Trạng thái: KHÔNG CHỌN. Tech lead quyết ngày 28/12/2026: không dùng Quick, chỉ làm chatbot của mình. Kiến trúc thay thế: [chatbot-architecture.md](chatbot-architecture.md). Trang này giữ lại làm lý do.

## Quick nối được vào hệ thống bằng ba cách

| Cách | Quick nhận gì | Giới hạn AWS ghi |
|---|---|---|
| Tài liệu (Space, knowledge base S3) | file hướng dẫn, danh mục tour | bản chép, phải đồng bộ lại; S3 có phân quyền theo tài liệu nếu bật ngay lúc tạo |
| Công cụ (MCP) | dữ liệu sống qua API của mình, theo từng câu hỏi | cần tài khoản Enterprise; tối đa 100 công cụ; hành động trên web chạy ngay, không hỏi lại |
| Nhúng khung chat vào app | giao diện Quick trong app của mình | tài liệu ghi chỉ agent đời cũ nhúng được; mỗi người dùng phải là một tài khoản Quick |

## Đề xuất (hướng B)

1. Đại lý và khách dùng chatbot trong app của mình (AA-704, chat TripPlanner). Không qua Quick.
2. Nhân viên AA dùng Quick để hỏi xuyên app.
3. Giữa Quick và các app có MỘT cổng công cụ (máy chủ MCP) của mình, chỉ đọc.

Quy tắc của cổng:
- Người dùng đăng nhập bằng tài khoản nhân viên (OAuth từng người, Cognito WORKFORCE), không dùng khoá chung.
- Cổng gọi API của từng app và áp lại vai trò của người đó; không đọc thẳng database; Quick không có mật khẩu database.
- Danh sách công cụ đóng, trả về ít trường. Dữ liệu khách, mail, giá nhà cung cấp và tiền không đi qua (S314 D4) cho tới khi có quyết định mới.
- Mọi lần gọi có dòng nhật ký: ai, công cụ nào, lúc nào.
- Cổng tắt được bằng một cài đặt.

## Việc phải thử trước khi tin
- Đăng nhập OAuth của Quick với Cognito WORKFORCE. Quick tự đăng ký client nếu máy chủ hỗ trợ; nếu không thì nhập tay client ID.
- Gói nào của từng nhân viên được DÙNG công cụ MCP: trang MCP ghi cần Enterprise, bảng giá ghi gói Free cũng cấu hình được action.
- Quick không có ở us-west-1; vùng gần nhất là us-west-2, nên câu hỏi và câu trả lời nằm ngoài vùng hiện tại.

## Nguồn (đọc 28/12/2026)
https://docs.aws.amazon.com/quick/latest/userguide/mcp-integration.html ; https://docs.aws.amazon.com/quick/latest/userguide/embed-chat-agents.html ; https://docs.aws.amazon.com/quick/latest/userguide/ai-and-agent-security.html ; https://docs.aws.amazon.com/quick/latest/userguide/regions-and-ip-ranges.html ; https://docs.aws.amazon.com/quick/latest/userguide/supporting-multitenancy-with-isolated-namespaces.html ; https://aws.amazon.com/quick/pricing/
