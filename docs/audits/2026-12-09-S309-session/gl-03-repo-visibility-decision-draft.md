Decided 09/12/2026 by the tech lead: as proposed (see ADR 0014, [Amendment 4 (S309, 2026-12-09)](../../adr/0014-repo-visibility-and-github-plan.md#amendment-4-s309-2026-12-09-repo-visibility-at-prod-stay-public-with-compensating-controls)).

# Nháp quyết định GL-03: chế độ repo khi có prod (S309, chờ tech lead)

Dòng cổng go-live GL-03 nhắc lại quyết định 4 của ADR 0014: "khi có prod hoặc khách trả tiền đầu tiên, chọn lại cách
bảo vệ các repo". Bảng gốc của ADR 0014 có ba hướng: A là trả tiền GitHub Team để bật duyệt bắt buộc, B là ở gói miễn
phí và thêm biện pháp bù, C là để public. Từ S247 và S261 anh đã chốt: repo gốc và AA-CIS-Infra **để public, không trả
tiền GitHub** (CI miễn phí chỉ có trên repo public; private sẽ tốn khoảng 26.000 phút Actions mỗi tháng). Vì vậy ở mốc
prod câu hỏi chỉ còn là: giữ public thì cần thêm gì để an toàn.

**Đề xuất (em khuyên chọn):** **giữ mọi repo public, gói miễn phí, và chốt các biện pháp bù của hướng B** thay cho việc
chuyển private: (1) Terraform Apply và DB Migrate của prod chỉ chạy từ lệnh tay của anh trên `main`, có kiểm tên người
bấm (đã ghi trong chuẩn dữ liệu C7.2d); (2) công tắc "người duyệt" của cổng merge bật từ ngày có dữ liệu thật, anh là
người duyệt (dòng GL-15); (3) không ghi ID tài khoản prod, ARN hay danh sách tài nguyên prod vào repo — để ở thư mục S3
riêng tư trên tài khoản công ty (quyết định D8 của S286), như repo app vẫn làm; (4) quét secret (gitleaks) tiếp tục chặn
mọi PR như hôm nay. Chi phí: 0 USD. Khi có người thứ hai được quyền ghi, hoặc một khách hàng yêu cầu bằng chứng duyệt
bắt buộc, thì mới xem lại câu hỏi này. Khi anh chọn, em ghi một amendment vào ADR 0014 và gắn nó làm
bằng chứng cho GL-03.
