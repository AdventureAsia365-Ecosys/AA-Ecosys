# S306 — ảnh chụp trạng thái cuối phiên (06/12/2026 ~20:30 +07)

Lấy bằng lệnh đọc trực tiếp lúc chốt phiên (SSO `aa365-sso`). Chỉ tên và số, không account ID, ARN hay secret.

## ECS (cluster `aa-cis-dev-cluster`, mọi service 1/1, rollout COMPLETED)

| Service | Task definition | Image tag |
|---|---|---|
| aa-cis-dev-api | :1374 | dev-696af4bf |
| aa-cis-dev-worker | :943 | dev-696af4bf (cùng api) |
| aa-cis-dev-admin | :166 | dev-372fe5b0 |
| aa-booking-dev-api | :213 | 4650b30d |
| aa-booking-dev-admin | :132 | 4650b30d |
| aa-crm-dev-api | :256 | 1aa45bd5 |
| aa-crm-dev-web | :250 | 1aa45bd5 |
| aa-tripplanner-dev-web | :58 | 65700611 |

## Endpoint và migration

- CIS `/health/ready` ok, schema **526**, git 696af4bf.
- Booking `/booking/health/ready` ok, **bk-088**.
- CRM `/crm/health/ready` ok, **crm-095**.
- TripPlanner `/api/health` ok, 0.22.0, git 65700611.
- RDS `aa-cis-dev-db` available, parameter group in-sync (`pg_stat_statements.max` 20000 sau reboot 05:33:48Z).

## Bảng job

- `shared.job` rảnh; `booking.job` rảnh; `crm.job` 3 queued định kỳ (crm_booking_sync, crm_heartbeat, crm_membership_pull).
- Không có wave mở, không có cờ wave nào để BẬT cho phiên sau.

## Repo (head nhánh mặc định lúc chụp)

| Repo | Head | PR mở |
|---|---|---|
| AA-Ecosys (master) | f60d423c | bot #1168 schema dump, #1165 infra docs (đang ship) + root PR chốt phiên |
| AA-CIS-App | 372fe5b0 | bot #1835 test durations (đang ship); release #1829 (OC-002, 07/12) |
| AA-Booking | 4650b30d | release #421 (OC-002) |
| AA-Partner | 1aa45bd5 | release #483 (OC-002) |
| AA-TripPlanner-Web | 65700611 | dependabot #346 (đang ship); release #345 (OC-002) |
| AA-CIS-Infra | 69ee1dd5 | — |

## Tổ chức và hạ tầng thay đổi trong phiên

- RCP: OU NonProd có `aa-rcp-enforce-tls` (9 dịch vụ) + `aa-rcp-org-identity`; OU Transitional chỉ TLS. CloudTrail 0 lượt bị
  RCP chặn từ 06:15:40Z (kiểm 07:19Z và 13:2xZ, cả us-west-1 và us-east-1).
- acc1 root `acc1-bedrock` apply local (0/2/0): trust Lambda TripPlanner + profile `us.`; Lambda assembly có `BEDROCK_ACCT_PAYER`.
- Access Analyzer acc2: 0 finding ACTIVE.

## Chi AI trong phiên (ledger)

- `golden_weekly_eval` 0,769 USD (lượt tuần W49 tự chạy).
- `adhoc_aa782` 0,617 USD (A/B blog).
- Drill failover: CIS 0,000171 + TripPlanner 0,000112 USD.
- Không có lượt trả phí nào khác của agent.

## Lệch / còn mở

- Chuyến B2B diễn tập lượt 5: 29/31 — `desk-row` (tool chưa tìm theo mã trên desk 58 dòng thử) và `payout-gate` (Generate
  không tạo booking nhà cung cấp cho DMC của case B2B: `sold_before_split`) → S307.
- 28 yêu cầu DMC thử cũ (SYNTHETIC S248) đang "Supplier overdue" trên desk khi bật dữ liệu thử — dọn ở S307.
