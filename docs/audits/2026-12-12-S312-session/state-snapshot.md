# S312 — snapshot trạng thái cuối phiên (12/12/2026, 13:51–13:55 UTC)

Tác nhân: Claude Code. Chỉ tên và số; không account ID, ARN hay giá trị secret.

## ECS (cluster `aa-cis-dev-cluster`, acc2)

| Service | Task def | Image | Rollout | Running/desired |
|---|---|---|---|---|
| aa-cis-dev-api | :1399 | dev-1a4b5374 | COMPLETED (1 deployment) | 1/1 |
| aa-cis-dev-worker | :968 | dev-1a4b5374 (cùng api) | COMPLETED | 1/1 |
| aa-cis-dev-admin | :196 | dev-1a4b5374 | COMPLETED | 1/1 |
| aa-booking-dev-api | :243 | 3979e7a4 | COMPLETED | 1/1 |
| aa-booking-dev-admin | :166 | 3979e7a4 | COMPLETED | 1/1 |
| aa-crm-dev-api | :280 | f7fd4061 | COMPLETED | 1/1 |
| aa-crm-dev-web | :285 | f7fd4061 | COMPLETED | 1/1 |
| aa-tripplanner-dev-web | :69 | efcb461b | COMPLETED | 1/1 |

CIS api và worker cùng SHA `1a4b5374`. Booking #479 (7c4bfc40) và Partner #552/#553/#554 (985c464b) không đụng đường
deploy nên image không đổi.

## Endpoint

- CIS `/health/ready` ok, schema **540**, git_sha `1a4b5374`.
- Booking `/booking/health/ready` ok, schema **bk-097**, git_sha `3979e7a4`.
- CRM api `/crm/health/ready` ok, schema **crm-106**; web `/healthz` git_sha `f7fd4061`; `/auth/forgot` 200.
- TripPlanner web `/api/health` ok, `efcb461b` (không đổi trong phiên).

## Migration áp trong phiên

CIS 538 (AA-1410), 539 (AA-1273), 540 (AA-1406); crm-106 (AA-1276). Booking không có migration mới.

## Bảng job (13:52 UTC)

`shared.job` 0, `booking.job` 0, `crm.job` 3 (crm_booking_sync, crm_heartbeat, crm_membership_pull — lịch định kỳ).
Không wave. Không cờ nào cố ý để BẬT cho phiên sau ngoài các quyết định đã ghi (crm.retention.audit_dry_run giữ bật).

## PR còn mở

- Gốc: #1190 (bot infra docs, cũ), #1268 (bot schema reference — đang merge lúc chụp).
- CIS: #1881 release 0.29.0, #1860 bot test durations. Booking: #478 release 0.25.0. Partner: #550 release 0.22.0.
- TripPlanner, Website, Infra: không.
- Lane còn chạy sang phiên sau: l10 AA-1413 (worktree `s312-l10-aa1413-drive-source-registry-*`, chưa có PR).

## Head nhánh mặc định

gốc `6d1fbd96`, CIS `1a4b5374`, Booking `7c4bfc40`, Partner `985c464b`, TripPlanner `ee74ee50`, Website `9b82ceac`,
Infra `df4d28a0`.
