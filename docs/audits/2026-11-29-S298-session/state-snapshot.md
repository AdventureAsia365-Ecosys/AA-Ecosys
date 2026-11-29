---
id: OPS-08-s298-state-snapshot
title: "S298 state snapshot (29/11/2026, session close)"
description: "Live state read at the S298 close: ECS revisions and builds, health and readiness, migrations, TripPlanner Lambdas, the commercial site, repo heads and open PR counts, what is left switched on before the 02/12 org move."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-11-29
review_every_days: 30
related: [AA-1004, AA-1061, AA-1186, AA-1187, AA-1192, AA-1194, AA-873]
---

# S298 — snapshot trạng thái cuối phiên (29/11/2026, ~11:00 UTC)

Đọc live bằng `aws sts get-caller-identity`, `aws ecs describe-services`, `aws lambda get-function`, `curl` health/ready,
`gh`. Không ghi account ID, ARN hay giá trị secret. STS: role admin 12 giờ trên tài khoản hạ tầng (acc2).

## ECS (cluster aa-cis-dev-cluster) — 7/7 COMPLETED, 1/1

| Service | Revision đang chạy | Revision mới nhất | Build |
|---|---|---|---|
| aa-cis-dev-api | :1316 | :1316 | dev-41116bfb |
| aa-cis-dev-worker | :885 | :885 | dev-41116bfb (cùng image api) |
| aa-cis-dev-admin | :118 | :118 | dev-75e13731 |
| aa-booking-dev-api | :188 | :188 | a6c0a6b4 |
| aa-booking-dev-admin | :81 | :81 | a6c0a6b4 |
| aa-crm-dev-api | :235 | :235 | 7875b52d |
| aa-crm-dev-web | :203 | :203 | 1e49ce19 (không deploy trong phiên) |

Revision mới nhất = đang chạy cho mọi family. Service web TripPlanner không nằm trong lượt `describe-services` này;
`/api/health` của nó vẫn trả 6349be4c (như S297, phiên không deploy web TripPlanner).

## Endpoint

| App | Kết quả |
|---|---|
| CIS `/health`, `/health/ready` | ok, git_sha 41116bfb, schema **500** |
| Booking `/booking/health`, `/booking/health/ready` | ok, git_sha a6c0a6b4, migration **bk-077** |
| CRM `/crm/health`, `/crm/health/ready` | ok, git_sha 7875b52d, migration crm-090 |
| TripPlanner web `/api/health` | ok, git_sha 6349be4c |
| TripPlanner Lambda browse / assembly | cùng một CodeSha256, cập nhật 29/11 06:41Z (màn lọc dữ liệu cá nhân của chat, TripPlanner #310) |
| Trang thương mại `https://partners.lumiguides.it.com` | 200 (v2, noindex, CSP chặt, 0 lỗi console) |

Migration mới nhất mỗi owner (đọc qua `/health/ready`): CIS **500** (499 mô tả không mã issue, 500 kind dọn cassette),
Booking **bk-077** (bk-076 xoá bảng B2C, bk-077 quyền cho import), CRM crm-090 (không đổi). tp-* không đọc trong lượt này
(S297: tp-037; phiên không có migration TripPlanner).

## Hạ tầng thay đổi trong phiên

- **Billing Transfer:** tech lead Accept trong acc4; trạng thái ACCEPTED, bắt đầu 01/12 00:00 UTC. acc4 bật 5 cost
  allocation tag (App, Component, Environment, Project, CostCenter). acc2 có liên hệ phụ SECURITY + OPERATIONS = hộp thư
  chung info@. Chuyển acc2 vào org acc4: **02/12** (giờ VN) theo checklist ngày chuyển của Infra.
- **Trang thương mại:** Infra #1067 (S3 private + CloudFront OAC + response headers + role OIDC deploy; 13 add, 1 change),
  Infra #1076 (ACM + bản ghi xác thực Route 53 + A/AAAA cho `partners.`; run 46239120142).
- **Lambda TripPlanner:** xoá permission `FunctionURLAllowPublicAccess` mồ côi trên cả hai Lambda (~10:55Z, cửa sổ tắt
  auto mode); mỗi Lambda chỉ còn permission của API Gateway; browse 200 sau đó.
- **AA-873 (trial máy quét):** 4 lịch tự tắt đã chạy và tự xoá; Macie, Inspector, Security Hub CSPM, Security Hub v2 tắt;
  analyzer unused-access v2 (trả phí) đã xoá; quét ECR về BASIC; role trial đã xoá; 4 service-linked role đã gửi yêu cầu
  xoá. Cost Explorer 27–29/11: 0 USD.
- **DB Migrate:** bk-076 (destructive; lần đầu dừng ở bước snapshot vì khung backup RDS 03:00–04:00Z, lần hai run
  46219265876 ok, chạy dưới bk_owner); bk-077; CIS 499; CIS 500.
- **Run-script Infra:** bật AI cho đại lý red-team tổng hợp (run 46238480136) rồi tắt lại (run 46239389992).

## Bảng job

- Kiểm đầu phiên (~09:08 +07): `shared.job`, `booking.job`, `crm.job` rảnh, không wave mở. Các apply DB Migrate trong
  phiên chờ bảng job rảnh như luật DM-11.4. Không đọc lại lúc đóng phiên; phiên không để lại job nào xếp hàng.

## Repo (head nhánh mặc định, số PR mở)

| Repo | Head | PR mở |
|---|---|---|
| AA-Ecosys | 85e5ad8b | 2 |
| AA-CIS-App | 41116bfb | 5 |
| AA-Booking | a6c0a6b4 | 2 |
| AA-Partner | 7875b52d | 1 |
| AA-TripPlanner-Web | 4167bcf9 | 1 |
| AA-CIS-Infra | f8cf0aa4 | 1 |
| AA-Website (mới) | 6ec225dc | 0 |

Snapshot chỉ đếm PR mở, không liệt kê từng PR. Head TripPlanner (4167bcf9, sửa judge red-team #311, chỉ script) khác
build web đang chạy (6349be4c) là đúng: #310/#311 không đổi web.

## Cố ý để BẬT / TẮT cho phiên sau

- Billing Transfer ACCEPTED, có hiệu lực 01/12 00:00 UTC; Cost Anomaly Detection ngừng báo trong chế độ billing transfer.
- **Đóng băng** từ tối 01/12 tới sau smoke ngày 02/12: không merge/deploy backend.
- AI của đại lý red-team tổng hợp: **tắt** lại (Infra #1077).
- Dọn cassette (`retention_llm_cassette`): DRY RUN 0 ứng viên; lượt live với `max_rows 0` bị từ chối đúng thiết kế; dòng
  Compliance `retention_live_enabled` vẫn fail tới khi dòng cassette đủ 30 ngày tuổi.
- Rào pilot `cis.platform.pilot_e2e_fence` = tắt (CRM giờ đọc rào này qua catalog.http.v1 1.6); `cis.billing.enabled_currencies` = `["USD"]`.
- GuardDuty vẫn hoãn (observability trả phí); máy quét trial AA-873 đã tắt hết.

## Lệch so với điều phiên tưởng

- Apply bk-076 lần đầu rơi vào khung backup tự động của RDS → `create-db-snapshot` lỗi trạng thái, run đỏ; chạy lại sau 04:00Z ok.
- Lượt Prowler theo lịch chủ nhật 04:47Z không chạy → chạy tay (run 46236910909).
- Infra #1073 bị `ship_merge` chặn vì xoá 6 file script (cần `--allow-deletes` có chủ đích); lượt ship đầu của Infra #1043 bị từ chối (Migration Copy Guard đỏ), merge ở lượt sau.
- Bước Live check của AA-Website deploy đỏ dù site đã lên (`curl | grep -q` dưới `pipefail`) → sửa ở AA-Website #2.
