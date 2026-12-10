# S310 — trạng thái cuối phiên (chụp 10/12/2026 ~14:05 UTC)

Chụp bằng lệnh một dòng (acc2, `aa365-sso`, us-west-1) và `curl` các endpoint. Không account ID, ARN hay giá trị secret.

## ECS `aa-cis-dev-cluster` (running = desired = 1, rollout COMPLETED)

| Service | Task definition | Image / SHA (health) |
|---|---|---|
| aa-cis-dev-api | `:1391` | `00e7481a3d` (`/health` + `/health/ready` ok, migration CIS **535**) |
| aa-cis-dev-worker | `:960` | cùng image với api (`00e7481a3d`) |
| aa-cis-dev-admin | `:190` | `dev-cb0e0128` |
| aa-booking-dev-api | `:234` | `889006c3e2` (`/booking/health/ready` ok, **bk-094**) |
| aa-booking-dev-admin | `:159` | `889006c3e2` |
| aa-crm-dev-api | `:276` | `8fd6baa1de` (`/crm/health/ready` ok, **crm-103**) |
| aa-crm-dev-web | `:280` | `8fd6baa1de` (`/healthz` ok, host `portal.`) |
| aa-tripplanner-dev-web | `:68` | `b16ac7df5b` (`/api/health` ok) |

`aa-crm-dev-portal` không còn là service (đã gộp vào CRM web, AA-1036); skill aa-session trong repo đã ghi 8 service, chỉ bản skill nạp từ claude.ai còn cũ (cần upload zip).

## Migration mới nhất

CIS 535 · Booking bk-094 (hôm nay, contract, DB Migrate 48525257522) · CRM crm-103 (hôm nay: crm-100/101/102 qua Infra copy #1198–#1200 + Migration Apply; crm-103 DB Migrate 48549502951) · TripPlanner tp-037.

## Bảng job (dòng "MIGRATE idle" của DB Migrate 48549502951, ~12:55 UTC)

`booking.job` 0/0, `crm.job` 0/0 (trừ kind lịch được miễn), `shared.job` 0/0, `tripplanner.job` 0/0, `shared.rerun_wave` open 0.
Không wave. Không lane còn chạy.

## Hạ tầng hôm nay

- Terraform Apply 48495443992 (Infra #1195, AA-1399): 6 thêm, 10 đổi, 0 xoá — trigger post-confirmation của pool partner (alias `live` v1).
- DRL-02: bản copy PITR `aa-cis-dev-db-drill-20261023` đã xoá; chỉ còn `aa-cis-dev-db`.
- DRL-05: secret `aa-cis/dev/db-migrator` đổi mật khẩu (set-password 48485040282; check sau đó xanh).

## PR còn mở (chỉ bot)

Gốc #1190 (infra docs bot); CIS #1860 (durations bot), #1840 (release); Booking #428, TripPlanner #352, Partner #490 (release-please). Gốc #1224 (schema reference bot) merge lúc chốt phiên.

## Cố ý để BẬT / lưu ý cho phiên sau

- CRM `crm.retention.lifecycle_dry_run` = **Off** (tech lead duyệt lượt xoá thật đầu tiên, S310). Lượt `crm_lifecycle` 19:00 UTC đêm nay xoá thật các mục thùng rác đến hạn của đại lý giả trên Dev (đếm đọc-chỉ lúc 13:06 UTC: 140 trip, 140 traveler, 76 agency_supplier, 48 relation, 3 document, 1 booking_line; 0 mục mang chứng từ kế toán). Cửa sổ của các đại lý hiện có vẫn là **7 ngày** (cột `crm.tenant_settings.trash_days`); migration đổi hàng cũ 7 → 30 chưa làm (phiên sau).
- `cis.llm.tracing_enabled` = On (S309); đọc chi phí 16/12 (OC-121).
- GuardDuty acc2 bật (đọc phí 16/12).
