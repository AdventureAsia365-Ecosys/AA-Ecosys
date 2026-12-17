# Drill khôi phục bản sao DR us-west-2 — 15/12/2026 (S313, OC-118, AA-1269)

Theo `docs/ops/runbooks/restore-rds-pitr.md` mục "Restore from the cross-region copy", bước C0–C5, profile
`aa365-sso`, chạy bằng script có bẫy dọn dẹp (C5 luôn chạy). Chỉ ghi giờ, trạng thái và số đếm; không ARN, ID hay dòng
dữ liệu.

| Bước | Giờ (UTC) | Kết quả |
|---|---|---|
| C0 | 00:02:53 | 1 recovery point COMPLETED trong vault `aa-cis-dev-rds-dr-copy`, tạo 13/12/2026 05:00 UTC (2 ngày tuổi, < 8 ngày) |
| C1 | 00:03:01 | Security group tạm `aa-cis-dev-db-drdrill-20261215`, chỉ mở 5432 cho IP của người chạy (/32) |
| C2 | 00:03:01 → 00:11:31 | Restore vào `db.t4g.micro` tạm: **available sau 8 phút 30 giây** |
| C3 | 00:12:43 | Mật khẩu master riêng do RDS giữ (Secrets Manager us-west-2), không dùng mật khẩu thật |
| C4 | 00:12:56 | Đếm dòng (bên dưới); **restore → kiểm xong: 9 phút** |
| C5 | 00:12:56 → 00:15:48 | Xoá instance (không final snapshot) + security group; kiểm: 0 instance ở us-west-2, 0 SG drill, vault vẫn 1 recovery point |

## Đếm dòng (C4)

| Bảng | Số dòng |
|---|---|
| shared.schema_versions | 757 |
| silver_aa_internal.raw_tours | 991 |
| gold_aa_internal.published_tours | 893 |
| booking.audit_logs | 2.055 |
| crm.fx_rate_platform | 1.071 |

Migration mới nhất trong bản sao: CIS 540 (12/12 12:38 UTC), 539, 538, crm-106 (12/12 06:35 UTC) — đều trước thời điểm
sao chép 13/12 05:00 UTC và khớp đầu migration live (CIS 540, crm-106) lúc kiểm đầu phiên S313.

## Kết luận

- Bản sao tuần dùng được: mở được, đủ schema của 4 app, số dòng > 0, RTO của bước restore ~8,5 phút (drill PITR
  us-west-1 trước đây 17–21 phút).
- Giới hạn đã biết (runbook): cột mã hoá CRM và tài khoản ngân hàng NCC dùng khoá KMS chỉ ở us-west-1; drill đếm dòng
  không chứng minh được giải mã khi mất cả region (follow-up multi-Region key trước mục tiêu prod DM-9.6).
- Chi phí: một `db.t4g.micro` ~13 phút, không đáng kể.

## Lặp lại 18/12/2026 (S315)

Dòng lịch OC-118 chưa được ghi ngày xong sau lượt 15/12 nên vẫn báo "sắp đến hạn"; S315 chạy lại đúng các bước C0–C5
trên cùng bản sao (13/12/2026 05:00 UTC, 5 ngày tuổi). Kết quả giống lượt đầu:

| Bước | Giờ (UTC, 17/12) | Kết quả |
|---|---|---|
| C2 | 23:33:18 → 23:40:15 | available sau **6 phút 57 giây** |
| C4 | 23:41:34 | đếm dòng giống hệt bảng trên (757 / 991 / 893 / 2.055 / 1.071); migration mới nhất trong bản sao: 540, crm-106 (12/12); **restore → kiểm xong: 8 phút 16 giây** |
| C5 | 23:41:34 → 23:43:22 | xoá instance + security group; 0 instance ở us-west-2, 0 SG drill, vault vẫn 1 recovery point |

Từ S315, `tools/ops/ops_calendar.py` cảnh báo (`UNRECORDED`) khi một bài viết trong `docs/audits/` chỉ nhắc đúng một
dòng lịch đang mở, để việc đã làm không bị chạy lại.
