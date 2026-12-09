Decided 09/12/2026 by the tech lead: as proposed (see ADR 0012, [Note (S309, 2026-12-09): agent access in prod](../../adr/0012-environment-model.md#note-s309-2026-12-09-agent-access-in-prod)).

# Nháp quyết định GL-02: quyền của agent khi có prod (S309, chờ tech lead)

Dòng cổng go-live GL-02 hỏi: trước khi dựng prod, agent (Claude Code) chuyển từ quyền admin hiện nay sang một role chỉ
có quyền trên Dev, và tech lead ghi lại lần rà tài khoản management (ai ngoài công ty có thể vào acc2). Hôm nay agent
dùng profile `aa365-sso` (Identity Center, quyền AA-Admin) trên acc2; quyết định D3 của S286 giữ nguyên quyền này tới
prod vì đội nhỏ và agent phải tự làm được việc. Prod sẽ là một tài khoản AWS riêng (`aa-prod`, ADR 0018), nên câu hỏi
thật là: agent có được vào tài khoản prod không, và nếu có thì làm được gì.

**Đề xuất (em khuyên chọn):** agent **không có quyền ghi nào trên tài khoản prod**. Mọi thay đổi prod đi qua đường CI
đã có (Terraform Apply và DB Migrate chỉ chạy khi anh bấm tay, theo ADR 0012 quyết định 8); agent chỉ có một role
**chỉ đọc** trên prod (xem log, alarm, trạng thái ECS) để chẩn đoán sự cố, không đọc được secret và không ECS exec. Trên
Dev agent giữ quyền như bây giờ (D3 không đổi). Mỗi lần agent nhờ anh duyệt một việc trên prod thì việc đó được ghi nhãn
"agent đề nghị, tech lead duyệt" trong log phiên (ý của S300). Phần rà tài khoản management: anh đọc (chỉ đọc) các role
trên acc2 tin tài khoản management của nhà bán lại AWS trước đây và ghi kết quả vào bảng đăng ký nhà cung cấp; acc2 đã
vào org công ty từ 01/12 nên việc này nhỏ hơn trước. Chi phí: 0 USD. Phương án khác: cho agent quyền ghi giới hạn trên
prod (nhanh hơn khi sự cố, nhưng một lỗi của agent chạm thẳng dữ liệu thật) — em không khuyên. Khi anh chọn, em ghi
vào ADR 0012 (mục 4.4) và gắn trang đó làm bằng chứng cho GL-02.
