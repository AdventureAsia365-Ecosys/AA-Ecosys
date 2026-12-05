# Chính sách theo hợp đồng từng DMC và đại lý: tóm tắt cho tech lead

- **Trả lời câu 1:** DMC tăng giá trước khi AA xác nhận thì chưa có hợp đồng nào để hủy. Giá mới áp ngay và đại lý được báo. Hold giữ thêm ít nhất 48h để đại lý hỏi khách: đồng ý thì xác nhận theo giá mới, không đồng ý thì nhả hold miễn phí. Hệ thống buộc đại lý thấy giá mới mới cho xác nhận. Sau khi AA đã xác nhận thì chỉ áp điều khoản phụ thu: báo trước 20 ngày, tăng trên 8% thì đại lý được hủy miễn phí. Hợp đồng DMC phải cho AA quyền tương đương.
- **Giá AA bán đại lý đã có sẵn:** giá net của DMC + biên lợi nhuận AA theo kênh b2b − chiết khấu theo hạng (0/3/6%) hoặc bảng giá riêng của đại lý. Khi giá đổi, biên lợi nhuận giữ nguyên %. Biên lợi nhuận là số nội bộ, không ghi vào hợp đồng.
- **Thay đổi chính:** mỗi quy tắc chuyển vào điều khoản riêng của từng đại lý và từng hợp đồng DMC. Pricing > Policy chỉ còn là "mặc định của AA", dùng khi hợp đồng để trống. Code chỉ giữ mặc định và giới hạn min/max.
- **Theo hợp đồng đại lý:** thời gian hold, gia hạn, số lần hold lại; giữ ≥48h sau khi đổi giá; hiệu lực báo giá; cọc, hạn thanh toán, số ngày trả phần còn lại; lịch phí hủy riêng; mức phụ thu sau xác nhận (20 ngày / 8%).
- **Theo hợp đồng DMC:** thời gian DMC phải trả lời; tự nhận dòng khi DMC xác nhận đủ (mặc định bật); DMC giữ giá mới bao lâu; điều khoản phụ thu của DMC; cọc, phí hủy, trẻ em (đã có sẵn). Biên lợi nhuận, nhịp nhắc, làm tròn vẫn là quy tắc nội bộ AA.
- **Nhân viên sẽ thấy:** thẻ "Commercial rules" ở trang hợp đồng DMC. Bảng "Agreement terms" ở trang đại lý: mỗi dòng ghi nguồn (Agreement hay AA default), sửa thì phải ghi điều khoản hợp đồng và người thứ hai duyệt. Pricing > Policy hiện "đang bị N đại lý / hợp đồng ghi đè". Trang "đại lý X nhận gì cho tour Y" và cảnh báo khi hợp đồng DMC yếu hơn quyền AA đã cho đại lý.
- **Mỗi booking giữ nguyên điều khoản lúc tạo hold:** đổi hợp đồng sau đó chỉ áp cho hold mới. Đại lý thấy đúng điều khoản của mình trong CRM, không bao giờ thấy điều khoản DMC hay biên lợi nhuận.
- **Thứ tự làm (≈13 ngày công, khoảng 3–4 phiên):**
  - Phiên 1: ADR này + 0023a, migration bk-086, bộ tính quy tắc (resolver) + snapshot.
  - Phiên 2: hành vi ngày 05/12 (giữ 48h, nhả miễn phí, bỏ quyền hủy 8% trước xác nhận, buộc thấy giá mới, tự nhận dòng) + luồng duyệt thay đổi.
  - Phiên 3: giao diện nhân viên + hợp đồng b2b.v1 1.19 + CRM.
  - Phiên 4: mẫu Phụ lục thương mại cho đại lý và mẫu hợp đồng DMC.
- **Cần anh quyết (đề xuất kèm theo):**
  1. Tạm chưa cho hạng đại lý mang điều khoản riêng (hạng chỉ giữ chiết khấu)? Đề xuất: đúng, để sau.
  2. Sau khi giá tăng, đại lý phải xác nhận lại theo giá mới mới đặt được? Đề xuất: có.
  3. DMC giữ giá mới ít hơn 48h: đại lý vẫn được 48h, AA chịu phần chênh và nhân viên được cảnh báo? Đề xuất: có, mẫu hợp đồng DMC yêu cầu ≥48h.
  4. Giai đoạn pilot cho chủ doanh nghiệp tự duyệt thay đổi của mình (có đánh dấu), bỏ khi có đại lý trả tiền đầu tiên? Đề xuất: có.

(Chỉ đọc: không sửa file, không push, không gọi AWS hay dịch vụ trả phí. Bản nháp ADR là đoạn văn bản ở trên, chưa ghi file nào; số ADR trống kế tiếp là 0024 theo docs/adr/README.md trên origin/master. Đã kiểm tên bảng và cột trong /home/nghiep/projects/AA-Ecosys/docs/architecture/db-schema-reference.md, gồm b2b_holds_extend_chk, b2b_holds_extended_chk, cancellation_policies_scope_uq, các grant của billing_terms và partner_tiers. Riêng b2b_final_quotes là bk-083, chưa có trong dump.)

ADR nháp (tiếng Anh): `adr-0024-draft.md`.
