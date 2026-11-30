---
id: OPS-08-s299-state-snapshot
title: S299 state snapshot at the session close
description: "Live state at the S299 close (30/11/2026, ~17:50 ICT): ECS revisions and images, readiness, health, job tables, repo heads and open PRs."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-30
review_every_days: 30
related: [AA-1197, AA-1181, AA-1189, AA-1004]
---

# Snapshot cuối phiên S299 (30/11/2026, ~10:50Z / 17:50 ICT)

Đọc trực tiếp (CLI một dòng, profile acc2, curl), không chép từ trí nhớ phiên.

## STS

acc2: role `nghiep-admin-12h` còn hạn.

## ECS (cluster aa-cis-dev-cluster): 8/8 running = desired, rollout COMPLETED, revision mới nhất = đang chạy

| Service | Revision | Image |
|---|---|---|
| aa-cis-dev-api | 1330 | dev-4a7cdc82 |
| aa-cis-dev-worker | 899 | dev-4a7cdc82 (cùng SHA với api) |
| aa-cis-dev-admin | 128 | dev-4a7cdc82 |
| aa-booking-dev-api | 190 | 47b3e542 |
| aa-booking-dev-admin | 84 | 47b3e542 |
| aa-crm-dev-api | 239 | f24c0ce0 |
| aa-crm-dev-web | 209 | f24c0ce0 |
| aa-tripplanner-dev-web | 34 | 3cb99ccc |

Lambda `aa-tripplanner-dev-browse`: Active / Successful, sửa lần cuối 04:04Z 30/11 (TripPlanner #312).

## Readiness và health

- CIS `/health/ready`: ok, schema 508, git 4a7cdc82.
- Booking `/booking/health/ready`: ok, bk-079.
- CRM `/crm/health/ready`: ok, crm-092.
- 200: CIS admin `/api/healthz`, Booking admin `/api/healthz`, portal `/healthz`, TripPlanner `/api/health`, trang bán hàng `partners.`.

## Migration áp trong phiên

CIS 501–508; Booking bk-078, bk-079; CRM crm-091, crm-092. Mỗi cái qua DB Migrate apply (ship_wave), readiness đã nhận.

## Bảng job

`shared.job` 0, `booking.job` 0, `crm.job` 2 job định kỳ tự xếp (`crm_booking_sync`, `crm_heartbeat`). Không có wave.

## Repo: head nhánh mặc định và PR còn mở

| Repo | Head | PR còn mở |
|---|---|---|
| AA-Ecosys | 6a1dae7b (sau #1070, #1048) | PR chốt phiên S299 |
| AA-CIS-App | 4a7cdc82 | #1741 dependabot, #1738 release 0.23.0, #1709/#1710 nháp (chờ AA-1169), #1467 bot |
| AA-Booking | 47b3e542 | #358 dependabot, #354 release 0.19.0 |
| AA-TripPlanner-Web | 3cb99ccc | #313 release 0.19.0 |
| AA-Partner | f24c0ce0 | #419 release 0.16.0 |
| AA-CIS-Infra | 23f43a6f | #1093, #1092 dependabot; #935 (chờ TOTP chủ DN) |
| AA-Website | 6ec225dc | — |

Release PR và dependabot mới sinh sau các merge hôm nay → để lượt định kỳ tuần sau (OC-002).

## Cố ý để BẬT / ghi nhớ cho phiên sau

- 3 kind dọn dữ liệu mới (`retention_ops_sample`, `retention_ops_event`, `retention_ops_external_check`) chạy DRY RUN theo lịch; lần chạy thật đầu tiên chờ tech lead duyệt cửa sổ (DM-7.5).
- Job `aws_bill_refresh` chạy hằng ngày cho cả 4 tài khoản; chốt chặn "không ghi đè tháng đã lưu bằng câu trả lời yếu" đang bật (ngưỡng 0,5).
- 01/12 (OC-032): kiểm lại bill tháng 11 sau khi đủ 30/11 UTC. 02/12 (OC-033): refresh lần cuối trước khi acc2 chấp nhận lời mời vào org acc4.
