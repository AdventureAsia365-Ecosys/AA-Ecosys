# S314 (16/12/2026): đọc chi phí tuần đầu của GuardDuty (OC-119) và ghi vết AI (OC-121) trên Dev

Nguồn: Cost Explorer của tài khoản hạ tầng (UnblendedCost theo ngày, USD), đọc sáng 16/12. Số ngày 15/12 chưa đủ ngày.

## GuardDuty (bật 09/12)

| Ngày | 09/12 | 10/12 | 11/12 | 12/12 | 13/12 | 14/12 | 15/12 (chưa đủ) |
|---|---|---|---|---|---|---|---|
| USD | 0,39 | 0,62 | 0,58 | 0,52 | 0,47 | 0,47 | 0,19 |

- **Trung bình 5 ngày đủ (10–14/12): 0,53 USD/ngày, khoảng 16 USD/tháng.** Ước tính lúc bật: 15–20 USD/tháng.
- Khoảng 2/3 là phần bảo vệ RDS (0,35 USD/ngày, cố định theo vCPU). Phần còn lại là sự kiện CloudTrail, S3 và log mạng.
- Finding đang có: 2 mức 8 và 1 mức 2. Ba finding thấy ở S311 đều do phép thử tạo ra; lần này chỉ đọc số đếm, chưa mở lại từng cái.
- **Đề xuất: giữ bật trên Dev** (tech lead quyết). Muốn giảm thì tắt riêng phần RDS, còn khoảng 5 USD/tháng.

## Ghi vết AI (bật 09/12)

- Log group `/ecs/aa-cis-dev/llm-spans`: 1,6 MB trong cả tuần, gần như toàn bộ là ngày 15/12 (97 tour viết mới).
- Không có dòng chi phí X-Ray. **Chi phí thực tế gần 0 USD**; ước tính lúc bật: dưới 1 USD/tháng.
- **Đề xuất: giữ bật trên Dev; trên prod bật đủ, không lấy mẫu**, và đọc lại sau tuần đầu có khách thật.

## Ghi chú

- CloudWatch tăng từ gần 0 lên khoảng 0,15 USD/ngày từ 08–09/12. Loại phí là `AlarmMonitorUsage` (số alarm vượt mức miễn phí), không phải do ghi vết.
- CloudTrail giảm từ khoảng 1,6 USD/ngày về 0 từ 10/12, sau khi gỡ trail riêng của tài khoản (OC-102).
