# Kiến trúc chatbot của AA (đề xuất, 28/12/2026)

Quyết định của tech lead 28/12/2026: không dùng AWS Quick, chỉ làm chatbot của mình.

## Một khuôn, ba trợ lý

| Trợ lý | Người dùng | Đặt ở | Máy trả lời | Trạng thái |
|---|---|---|---|---|
| Đại lý | thành viên đại lý | CRM, Content studio | API của CRM, gateway AI của CRM | AA-704, lát 1/3 đang code |
| Khách | khách lên kế hoạch | TripPlanner | backend TripPlanner | đã chạy; phạm vi tour theo đại lý là AA-1485 |
| Nhân viên AA | nhân viên | CIS admin, Booking admin | API của CIS | chưa có hỏi đáp (AA-1487); trợ lý vận hành AA-1154 chỉ chạy theo luật, không gọi AI |

Ba trợ lý vì dữ liệu, sổ chi phí và quyền của ba nhóm phải tách nhau: CRM có gateway và sổ riêng (ADR 0008a mục 5), Booking không tự gọi AI (ADR 0009 quyết định 13).

## Phần dùng chung
- Khung chat của bộ giao diện chung.
- Tài liệu hướng dẫn trong repo gốc, chia theo người đọc. Trợ lý đại lý không bao giờ có tài liệu nội bộ.
- Khuôn trả lời: AI chọn công cụ trong danh sách đóng; code kiểm và gọi API bằng phiên của chính người hỏi; AI viết câu trả lời; code kiểm nguồn và đường dẫn.
- Bộ câu hỏi chấm điểm (15 câu đã dùng thử Quick, thêm câu cho nhân viên).

## Luật
- Chỉ đọc. Muốn làm gì thì trợ lý đưa đường dẫn tới đúng trang.
- Không đọc thẳng database. Vai nào không xem được trên trang thì trợ lý cũng không trả lời được.
- Mỗi trợ lý có công tắc và trần chi phí tháng riêng.

## Thứ tự
1. Đại lý lát 1, 2, 3 (AA-704).
2. TripPlanner: giới hạn tour theo đại lý (AA-1485).
3. Nhân viên: hỏi hướng dẫn trước, rồi công cụ đọc của CIS và Booking. Issue AA-1487 (tạo 28/12/2026), làm ADR trước.
