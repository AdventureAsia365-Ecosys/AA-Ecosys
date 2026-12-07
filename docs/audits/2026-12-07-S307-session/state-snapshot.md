---
id: OPS-08-s307-state-snapshot
title: "S307 state snapshot (07/12/2026, ~11:25 ICT)"
description: "Live state at the S307 close: ECS revisions and images, health and readiness, migrations, Lambdas, job tables, repos and open PRs."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-07
review_every_days: 30
related: [AA-1355, AA-1362, AA-1379, AA-1380, AA-1381, AA-1382, AA-1385, AA-1386, AA-1173, AA-1209]
---

# S307 — snapshot trạng thái cuối phiên (07/12/2026, ~11:25 ICT)

Tác nhân: Claude Code. Tất cả lấy live lúc chốt phiên (STS acc2 OK qua `aa365-sso`).

## ECS (cluster aa-cis-dev-cluster; mọi service 1/1, rollout COMPLETED; revision đang chạy = revision mới nhất của family)

| Service | Task def | Image tag |
|---|---|---|
| aa-cis-dev-api | :1374 | dev-696af4bf |
| aa-cis-dev-worker | :943 | dev-696af4bf (cùng SHA với api) |
| aa-cis-dev-admin | :166 | dev-372fe5b0 |
| aa-booking-dev-api | :219 | feb4c34e — **root filesystem chỉ đọc** (canary AA-1173, tmpfs /tmp 64 MiB, volume SSM) |
| aa-booking-dev-admin | :135 | 3b0b3074 |
| aa-crm-dev-api | :258 | 613c7cf7 |
| aa-crm-dev-web | :253 | 613c7cf7 |
| aa-tripplanner-dev-web | :60 | 06a1803c |

## Endpoint

- CIS `/health` ok 696af4bf (0.26.0); `/health/ready` ok, schema 526.
- Booking `/booking/health` ok feb4c34e (0.23.0); `/booking/health/ready` ok, **bk-089**.
- CRM `/crm/health/ready` ok, crm-095; CRM web `/healthz` ok 613c7cf7 (0.20.0).
- TripPlanner web `/api/health` ok 06a1803c (0.22.0). Lambda browse + assembly deploy 07/12 01:41Z, CodeSha256 SK7xNQ0T…
- Trang thương mại: Deploy 889a2948 xanh, CSS mới live.

## Migration mới nhất mỗi owner

CIS 526 · Booking bk-089 (áp 07/12 qua DB Migrate run 47736547199) · CRM crm-095 · TripPlanner không đổi trong phiên.
PR schema dump root #1181 đã merge (1176fc72).

## Bảng job

`shared.job` rảnh · `booking.job` rảnh · `crm.job` 3 job định kỳ queued (crm_booking_sync, crm_heartbeat, crm_membership_pull).
Không có wave, không có cờ nào cố ý để BẬT.

## Hạ tầng thay đổi trong phiên

- Terraform Apply run 47726464119 (Infra #1155): 1 add / 0 change / 1 destroy — task def Booking api chỉ đọc. Nhánh stage 2
  (8 workload còn lại) đã push, chưa PR: `s307/mobile-infra-2-aa1173-readonly-rootfs-rest`.
- ElastiCache `aa-cis-dev-cache`: bản vá `elasticache-dec-patch-update-202612` áp xong 03:45Z (OC-117), replication group available.

## Repo (nhánh mặc định, PR mở)

| Repo | Head | PR mở |
|---|---|---|
| AA-Ecosys | c8cf03c1 (+ root PR phiên) | (root PR chốt phiên) |
| AA-CIS-App | 5557c36a | #1836 dependabot (actions) |
| AA-Booking | feb4c34e | #428 release-please (tuần sau) |
| AA-TripPlanner-Web | 17a3a5f0 | #352 release-please (tuần sau) |
| AA-Partner | 613c7cf7 | #490 release-please (tuần sau) |
| AA-CIS-Infra | 278bafe5 | — |
| AA-Website | 889a2948 | — |

Nhánh giữ lại (đã push, không PR): CIS `s307/perf-cis-crm-bk-1-cis-cost-rollup`, `s307/perf-cis-crm-bk-1b-spend-tree` (AA-1209,
chờ quyết sửa ngày rollup lệch); Infra `s307/mobile-infra-2-aa1173-readonly-rootfs-rest`.

## Dữ liệu thử tạo / đổi trong phiên (Dev, SYNTHETIC)

- 21 yêu cầu DMC thử quá hạn đã rút (7 còn gắn giữ chỗ thử giữ nguyên).
- SUP-000076 kích hoạt; hợp đồng a7100c70 (27 giá, 3 tour không bán) và 589540e5 (9 giá, tour 918f8083) đã publish; dịch vụ
  gói SVC-000022/23/24.
- SUP-000077 (Quick add) tạo rồi deactivate; bản nháp cba7af3e để nguyên.
- 5 lượt diễn tập B2B (b2b20261207-1, -2, -61, -62, -63) đều đã dọn.

## Chi phí trong phiên

AI theo sổ ghi tuần 01–07/12: 9,76 USD (tháng 11: 53,38 USD). Phiên không chạy lượt LLM trả phí nào có chủ đích.
