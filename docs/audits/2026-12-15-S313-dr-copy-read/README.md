# OC-118 — Đọc bản sao DR hằng tuần đầu tiên của DB Dev ở vùng thứ hai (S313, 15/12/2026)

Dòng lịch vận hành: OC-118 (`docs/ops/calendar.yaml`), nguồn AA-1269 (quyết định D7 S309, Infra #1187, root #1211).
Tác nhân: Claude Code (lane l3-ops-calendar-due-1512), profile `aa365-sso`, **chỉ đọc**. Phần restore drill là bước
của orchestrator (runbook `docs/ops/runbooks/restore-rds-pitr.md`, mục "Restore from the cross-region copy", C1-C5).

## Bước C0 của runbook (chỉ đọc)

```bash
aws backup list-recovery-points-by-backup-vault --backup-vault-name aa-cis-dev-rds-dr-copy --profile aa365-sso --region us-west-2 --query "reverse(sort_by(RecoveryPoints[?Status=='COMPLETED'],&CreationDate))[].[CreationDate,RecoveryPointArn]" --output text
aws backup list-recovery-points-by-backup-vault --backup-vault-name aa-cis-dev-rds-dr-source --profile aa365-sso --region us-west-1
aws rds describe-db-snapshots --snapshot-type awsbackup --profile aa365-sso --region us-west-2
aws backup list-backup-jobs --by-backup-vault-name aa-cis-dev-rds-dr-source --profile aa365-sso --region us-west-1
aws backup list-copy-jobs --by-destination-vault-arn <copy vault> --profile aa365-sso --region us-west-1
aws kms describe-key --key-id <key of the copy> --profile aa365-sso --region us-west-2
```

## Kết quả

| Mục | Giá trị |
|---|---|
| Vault đích `aa-cis-dev-rds-dr-copy` (us-west-2) | **1 recovery point**, `COMPLETED`, loại RDS, nguồn `aa-cis-dev-db` (us-west-1) |
| Thời điểm | Lịch chạy CN 13/12/2026 05:00 UTC (12:00 ICT); job snapshot 05:00 → 05:29 UTC; job copy 05:32 → 05:36 UTC; snapshot ở us-west-2 tạo 05:36 UTC |
| Tuổi bản sao hôm nay | 2 ngày (< 8 ngày, đạt Done-when AA-1269) |
| Kích thước | Snapshot RDS `available`, 100 %, AllocatedStorage 20 GB (gp3), PostgreSQL 15.17 — giống instance nguồn (db.t4g.small, 20 GB, 15.17). AWS Backup báo `BackupSizeInBytes` 0 (với RDS, AWS Backup không báo dung lượng dùng thật) |
| Mã hoá | `IsEncrypted` true; khoá = `alias/aws/rds` của us-west-2, KeyManager AWS, Enabled, **không multi-Region** (đúng thiết kế, header `rds_backup_dr.tf`) |
| Lưu giữ | `DeleteAfterDays` 14 → tự xoá 27/12/2026 12:00 ICT (trong trần backup DM-9.7, ≤ 30 ngày) |
| Vault nguồn `aa-cis-dev-rds-dr-source` (us-west-1) | 0 recovery point: snapshot nguồn giữ 1 ngày rồi tự hết hạn, đúng thiết kế |
| Job lỗi | Không: job backup và job copy đều `COMPLETED`, không StatusMessage |
| Vùng us-west-2 trước drill | Chỉ có VPC mặc định; 0 DB subnet group; 0 instance RDS (C1-C2 của runbook dùng VPC mặc định, đúng) |

Giới hạn đã biết (không đổi): cột mã hoá trường của CRM và tài khoản ngân hàng nhà cung cấp Booking dùng khoá KMS chỉ
có ở us-west-1; khi mất cả vùng, bản sao chỉ bảo vệ phần dữ liệu không mã hoá trường (follow-up trước mục tiêu prod
DM-9.6, ghi trong runbook).

## Restore drill — bước của orchestrator

Lane chỉ đọc nên không chạy drill. Orchestrator chạy C1-C5 của runbook (`<yyyymmdd>` = ngày chạy), ghi thời gian
C2 (bắt đầu, available), C4 (số dòng, head migration) và RTO vào `docs/audits/<ngày>-S313-dr-copy-restore-drill/`,
rồi đặt `done:` cho OC-118. Dòng OC-118 trong lịch được dời ngày tới 18/12/2026 để giữ xanh tới khi drill xong.
