---
id: OPS-08-s308-state-snapshot
title: "S308 state snapshot (08/12/2026, ~21:00 ICT)"
description: "Live state at the S308 close: ECS revisions and images, health and readiness, migrations, job tables, repos and open PRs."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-08
review_every_days: 30
related: [AA-1393, AA-1254, AA-1394, AA-1389, AA-1368, AA-1384, AA-1367, AA-1173, AA-1209, AA-1276]
---

# S308 — snapshot trạng thái cuối phiên (08/12/2026, ~21:00 ICT)

Tác nhân: Claude Code. Tất cả lấy live lúc chốt phiên (STS acc2 OK qua `aa365-sso`, permission set AA-Admin).

## ECS (cluster aa-cis-dev-cluster; mọi service 1/1, rollout COMPLETED; revision đang chạy = revision mới nhất của family)

| Service | Task def | Image tag |
|---|---|---|
| aa-cis-dev-api | :1385 | dev-90ea176a |
| aa-cis-dev-worker | :954 | dev-90ea176a (cùng SHA với api) |
| aa-cis-dev-admin | :178 | dev-075ae402 (#1859 axe) |
| aa-booking-dev-api | :226 | 846886de (#445) |
| aa-booking-dev-admin | :146 | 846886de |
| aa-crm-dev-api | :266 | 396f39df (#503) |
| aa-crm-dev-web | :263 | ffc2db4c (kit #504) |
| aa-tripplanner-dev-web | :64 | 177486f5 (kit #357) |

Root filesystem chỉ đọc (AA-1173 bước 1–5): 8/9 workload; 0 dòng EROFS trong log.

## Endpoint

- CIS `/health` ok 90ea176a (0.27.0); `/health/ready` ok, **schema 533**.
- Booking `/booking/health` ok 846886de (0.23.0); `/booking/health/ready` ok, **bk-093**.
- CRM `/crm/health` ok 396f39df (0.20.0); `/crm/health/ready` ok, **crm-098**; CRM web `/healthz` ok ffc2db4c (0.20.0).
- TripPlanner web `/api/health` ok 177486f5 (0.23.0).
- Kiểm trình duyệt (chỉ đọc) 3 lượt: lane 1 5/5, lane 2 5/5 (1 phát hiện tràn mobile), lane 3 CLS 0 — `live-ui/report-lane*.md`.

## Migration mới nhất mỗi owner

- CIS: **534** applied (527–534 trong phiên; `/health/ready` schema 534 lúc ~21:02, api 389e8704 sau #1854).
- Booking: bk-093 (bk-090 → bk-093 trong phiên).
- CRM: crm-098 (crm-096 → crm-098 trong phiên).
- TripPlanner: không đổi.

## Bảng job (~20:58 ICT)

- `shared.job` 0 queued/running; `booking.job` 0; `crm.job` 2 (crm_booking_sync running, crm_heartbeat queued — định kỳ).
- Không wave, không cờ nào để BẬT.

## Repo (head nhánh mặc định)

| Repo | Head |
|---|---|
| AA-Ecosys | 897bf724 (#1199) + root PR chốt phiên |
| AA-CIS-App | 075ae402 (#1859) |
| AA-Booking | 846886de (#445) |
| AA-Partner | 396f39df (#503) |
| AA-TripPlanner-Web | 177486f (#357) |
| AA-CIS-Infra | 9e7f9ee8 (#1181 copy crm-098) |

PR còn mở lúc chụp: CIS #1854 (đếm chéo, 534) + #1851 (Review Queue) trong merge queue; Booking #449 (tiền một cột trên phone); release-please (CIS #1840, Booking #428, Partner #490, TP #352 — gộp theo tuần); root bot #1194 (schema reference) + #1190 (infra docs).

## Cập nhật ~21:10

- CIS #1854 MERGED 389e8704, CIS 534 applied (Infra copy #1182), api deploy 389e8704.
- CIS #1851 (Review Queue) **chưa merge**: merge queue đỏ vì xung đột ngữ nghĩa với #1854 — ô `review_assigned_to_me` (theo từng người) chưa có trong registry đếm chéo `workqueue.counts.v1` (test parity + unit counts). Cần quyết thiết kế + review → S309. CIS 533 (cột của nó) đã áp, vô hại khi code chưa lên.
- Booking #449 (tiền một cột trên phone) trong merge queue lúc chốt.
- Endpoint đếm chéo: không token → CIS/Booking API host 403 "Missing Authentication Token", CRM 307 sign-in; chưa gọi có token (AA-1389, S309).

## Lệch / ghi chú

- Booking `test_bk005_w1` + `test_bk013_schema` đỏ khi chạy chung một lệnh pytest trên main (thứ tự test), mỗi file chạy riêng xanh — có từ trước phiên.
- CIS axe post-deploy: #1859 sửa 7 lỗi (topbar + Photos), baseline thu nhỏ bằng tool; `/admin/upload` giữ entry cũ tới lượt production kế tiếp.
- Kit pixel gate (AA-1229): bắt buộc nhưng chưa có lượt đỏ → xanh thật.
