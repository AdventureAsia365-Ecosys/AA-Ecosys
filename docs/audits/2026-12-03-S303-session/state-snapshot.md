# S303: trạng thái kiểm cuối phiên (03/12/2026, ~18:35 ICT)

Kiểm bằng lệnh một dòng (profile aa365-admin, us-west-1), curl các health endpoint và gh. Chỉ ghi tên và số.

## AWS / ECS (cluster aa-cis-dev-cluster)

STS acc2 còn hạn (role nghiep-admin-12h).

| Service | Task definition đang chạy | Image | Running/desired | Rollout | Revision mới nhất |
|---|---|---|---|---|---|
| aa-cis-dev-api | aa-cis-dev-api:1359 | dev-4bf8fd8c | 1/1 | COMPLETED | 1359 |
| aa-cis-dev-worker | aa-cis-dev-worker:928 | dev-4bf8fd8c | 1/1 | COMPLETED | 928 |
| aa-cis-dev-admin | aa-cis-dev-admin:155 | dev-4bf8fd8c | 1/1 | COMPLETED | 155 |
| aa-booking-dev-api | aa-booking-dev-api:204 | 2a39e675 | 1/1 | COMPLETED | 204 |
| aa-booking-dev-admin | aa-booking-dev-admin:114 | 2a39e675 | 1/1 | COMPLETED | 114 |
| aa-crm-dev-api | aa-crm-dev-api:248 | 438448c4 | 1/1 | COMPLETED | 248 |
| aa-crm-dev-web | aa-crm-dev-web:240 | bf682636 | 1/1 | COMPLETED | 240 |

CIS api và worker cùng SHA 4bf8fd8c. Revision đang chạy = revision mới nhất ở cả 7 family.

## Endpoint

| Endpoint | Kết quả |
|---|---|
| CIS `/health`, `/health/ready` | 200, git_sha 4bf8fd8c, version 0.24.0, schema 521, db ok |
| Booking `/booking/health`, `/booking/health/ready` | 200, git_sha 2a39e675, version 0.21.0, schema bk-082, db ok |
| CRM api `/crm/health`, `/crm/health/ready` | 200, git_sha 438448c4, version 0.17.0, schema crm-093, db ok |
| CRM web `/healthz` | 200, git_sha bf682636, version 0.18.0 |
| Booking admin `/api/healthz` | 200, sha 2a39e675 |
| TripPlanner `/api/health` | 200, git_sha 17da67a7 (commit code cuối trên main; release 0.21.0 sau đó chỉ đổi changelog), version 0.20.0 |

Ghi chú: release CIS 0.25.0 và Booking 0.21.0 không kích hoạt deploy (chỉ changelog/version), nên `/health` CIS vẫn ghi 0.24.0.

## Migration mới nhất mỗi owner

CIS 521 · Booking bk-082 · CRM crm-093 (từ `/health/ready`). TripPlanner: không có migration mới trong phiên.

## Bảng job

`shared.job`, `booking.job`, `crm.job`: 0 queued / 0 running (đọc trong container của từng app, 18:35). Không wave mở. Không cờ wave nào để BẬT.

## Repo (nhánh mặc định, PR mở)

| Repo | Head | PR còn mở |
|---|---|---|
| AA-Ecosys | dca9b596 (+ PR phiên `docs/s303-session`) | #1123 schema bot, #1130 infra docs bot (đang merge) |
| AA-CIS-App | ca37c245 release 0.25.0 | #1802 thời lượng test CI (đang merge) |
| AA-Booking | 2a39e675 (#402) | #401 release 0.21.1 (tuần sau) |
| AA-Partner | bf682636 release 0.18.0 | không |
| AA-TripPlanner-Web | d9655fc0 release 0.21.0 | không |
| AA-CIS-Infra | 0820453a | #935 (WAF geo rule, chờ bật MFA admin) |
| AA-Website | b9ed633a | không |

## AI gateway

OpenAI direct tháng 12: 3,91 / 10 USD, không có lượt trả phí mới hôm nay (thí nghiệm vẫn ghim OpenAI direct).

## Dữ liệu thử để lại trên Dev (cố ý, tổng hợp)

- CRM: proposal v2 thử trên trip rehearsal 421a1fc8 (đã gửi, link hết hạn 17/12, khách `.invalid`); Booking hold 0e4f214f chờ SR-000009, tự hết hạn 05/12 17:26.
- Content studio Atlas & Hearth: bản AI Galle v1 đã duyệt (live trên trang đại lý).
- Tenant demo e2e-lead-proof: subscription crm.core đã hết dùng thử → active.
- sen-vang: đã hoàn tác lapse (khớp mọi trường, mọi route 200).
