# Quyết định S309 (09/12/2026, tech lead duyệt trên trang quyết định)

Trang: https://claude.ai/artifact/VQLykVoKia6y776bkPd7Gg (artifact riêng của tech lead; lựa chọn lưu trong database của trang, đọc lại 08:12Z).

| Thẻ | Issue | Nội dung | Lựa chọn | Ghi chú của tech lead |
|---|---|---|---|---|
| D1 | AA-1261 | Đại lý vào app qua một cửa duy nhất | Đồng ý, một cửa vào |  |
| D2 | AA-1268 | Duyệt thời hạn lưu cho các bảng nhật ký nội bộ mới | Duyệt tất cả như đề xuất |  |
| D3 | AA-1272 | Đưa 6 runbook lõi vào dùng: em chạy thử thay vì anh đọc | Em chạy thử và tự kích hoạt |  |
| D4 | AA-1241 | Một kiểu 'đề xuất → duyệt' cho mọi thay đổi giá ở Booking | Đồng ý, một kiểu duy nhất |  |
| D6 | AA-1011 | Lịch và mail Outlook cho đại lý: làm ngay hay chờ | Google làm ngay, Microsoft chờ |  |
| D7 | AA-1269 | Sao lưu DB sang vùng AWS thứ hai (khoảng 2 USD/tháng) | Chép hằng tuần sang vùng thứ hai |  |
| D9 | AA-704 | Trợ lý hỏi đáp AI cho đại lý: chờ tới khi có đại lý thật | Làm bản đầu ngay (khác đề xuất) |  |
| D10 | AA-1351 | Thay máy NAT: để gộp vào lúc dựng prod | Gộp vào lúc dựng prod |  |
| D11 | AA-1299 | Đo độ dễ dùng: tự động ngay, phỏng vấn đại lý để sau | Tự động ngay, phỏng vấn để sau |  |
| G1 | AA-1117 (GL-18, GL-19), plan.json M-PILOT / M5 | Mốc go-live: đặt mục tiêu nội bộ "sẵn sàng pilot trước 31/12" | Mục tiêu nội bộ 31/12, ngày thật chờ chủ DN |  |
| G2 | AA-1117 | Làm trước trên Dev các dòng cổng go-live không cần ngày | Làm ngay trên Dev, xong trước 31/12 |  |
| G3 | AA-1182 | Đổi toàn bộ khóa một lượt ngay trong tháng 12, đặt hạn mức chi phía nhà cung cấp AI | Chờ ngày dữ liệu pilot (khác đề xuất) |  |
| G4 | AA-1110, AA-1166, AA-1148, AA-1158, AA-1189 | Gộp mọi việc cần chị Thư vào một buổi khoảng 90 phút | Gộp một buổi, em soạn sẵn ngay | cứ gom các việc cần chị Thư; hàng tuần nếu có họp với chị Thư tôi sẽ nhắc |
| G5 | AA-1186 | Chat TripPlanner và việc giữ bản ghi gọi AI: để tự xong ngày 29/12 | Chờ 29/12, tự đóng |  |
| G6 | AA-1054 | Tài khoản thử E2E: ngày pilot bật rào, tắt hẳn khi prod mở | Ngày pilot chỉ bật rào, tắt tài khoản thử lúc prod mở |  |
| G7 | AA-873 | Dịch vụ phát hiện xâm nhập của AWS và khóa backup: bật đúng ngày dữ liệu pilot | Bật ngay bây giờ (khác đề xuất) | giải thích thêm nó là gì, có đúng GuardDuty hay gì, hỏi tôi thêm lần nữa |
| G8 | AA-980 | CRM chạy thật ở prod: giữ dừng, nhưng bắt đầu sớm thủ tục có thời gian chờ bên ngoài | Giữ dừng hẳn tới ngày go-live (khác đề xuất) |  |
| G9 | AA-920, AA-1000, AA-921 | Bộ nhớ viết bài: giữ đóng băng tới khi đại lý pilot sửa bài thật | Giữ đóng băng tới khi có bài sửa thật |  |
| G10 | AA-855 | Video UAT: chỉ quay khi có dịp | Giữ, quay khi có đại lý pilot |  |
| G11 | AA-842 | Theo dõi chi tiết từng lời gọi AI: giữ tắt | Bật thử trong pilot (khác đề xuất) | chưa hiểu là gì, làm gì, có tốn tiền thế nào |
| G12 | AA-881 | Diễn tập nâng cấp phiên bản database: giữ lịch 05/2027 | Giữ 05/2027 |  |
| T3 | process: decide-don't-ask (handbook §2.4) | Lựa chọn đảo lại được: làm trước theo đề xuất, anh phủ quyết sau | Đồng ý, làm trước rồi báo |  |
| T8 | owner-session items (AA-1189, AA-1158 type) | Trên Dev, dùng tài khoản thử đóng vai chủ doanh nghiệp | Đồng ý, chỉ trên Dev |  |
| T10 | hardware / .wslconfig | Thêm bộ nhớ cho máy | Làm T2 trước, đo 1 tuần rồi quyết |  |
| T11 | Claude usage limit | Chạm trần lượt dùng Claude giữa phiên | Giữ, em làm bàn giao tự động |  |

Tự làm theo trang (không cần duyệt): T1, T2, T4, T5, T6, T7, T9. Chỉ để biết: D5 (thử iPhone, bước tay), D8 (token Mapbox, bước tay), D12, D13.

G7 và G11: tech lead chọn khác đề xuất nhưng ghi chú yêu cầu giải thích thêm và hỏi lại → chưa làm, hỏi lại trong phiên.
