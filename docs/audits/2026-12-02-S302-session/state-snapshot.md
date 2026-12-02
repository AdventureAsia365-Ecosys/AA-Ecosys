# S302 — snapshot trạng thái thật lúc chốt phiên (02/12/2026, ~19:15 ICT)

Chỉ tên và số; không account ID, ARN hay giá trị secret.

## ECS (cluster aa-cis-dev-cluster) — 8/8 COMPLETED, 1/1

| Service | Task definition | Image / health |
|---|---|---|
| aa-cis-dev-api | aa-cis-dev-api:1351 | `/health/ready` ok, schema **519**, git a5690d83 (revert r8 #1800 đang ship) |
| aa-cis-dev-worker | aa-cis-dev-worker:920 | cùng deploy với api |
| aa-cis-dev-admin | aa-cis-dev-admin:149 | `/api/healthz` 010303fe (AA-1288 codemod) |
| aa-booking-dev-api | aa-booking-dev-api:195 | ready bk-079 |
| aa-booking-dev-admin | aa-booking-dev-admin:103 | `/api/healthz` f215fede (kit sync #386) |
| aa-crm-dev-api | aa-crm-dev-api:244 | ready crm-092 (691daa78, agreements fix #456) |
| aa-crm-dev-web | aa-crm-dev-web:231 | `/healthz` f5cdcaec, v0.17.0 |
| aa-tripplanner-dev-web | aa-tripplanner-dev-web:48 | `/api/health` e9c3cfb4, v0.20.0 |

## Migration mới nhất

CIS **519** (517 gỡ route t10_claims, 518 ngưỡng judge R1, 519 dòng prompt t9_write v14 — v14 đã gỡ khỏi code ở #1800, dòng
DB giữ làm hồ sơ) · Booking bk-079 · CRM crm-092 · TripPlanner không đổi.

## Bảng job / wave

`shared.job` không còn job queued/running. Không wave. Không cờ nào cố ý để BẬT cho phiên sau.

## PR còn mở

- root #1114 (schema reference bot) — merge cùng root PR chốt phiên.
- CIS #1800 (revert prompt T9 về v13) — đang ship lúc chụp.
- Release-please: CIS 0.25.0 #1792, Booking 0.21.0 #384, Partner 0.18.0 #454, TripPlanner 0.21.0 #331 — tuần sau (OC-002).
- Infra #935 — chờ TOTP chủ DN (không đổi).
- Lane AA-1356 (FIT) còn đang code lúc chụp: PR mở ở phiên S303 nếu xong sau khi MFA hết hạn.

## Lệch / ghi chú

- MFA aa365-admin gia hạn lúc ~19:2x (tech lead duyệt, mã qua chat), hết hạn 07:13 ICT 03/12.
- Cost Explorer acc2 vẫn 0 USD (OC-101 dời 03/12).
- Chi tiêu LLM trả phí trong phiên: AA-921 R1 0,0696 USD; AA-1169 r8 1,4344 USD → **≈ 1,50 USD**.
