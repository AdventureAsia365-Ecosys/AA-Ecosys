---
id: OPS-08-s300-state-snapshot
title: S300 state snapshot at the session close
description: "Live state at the S300 close (01/12/2026, ~21:00 ICT): ECS revisions and images, readiness, health, RDS, Lambdas, Bedrock, job tables, repo heads and open PRs, AWS organization after the nonprod account move."
type: report
status: active
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 30
related: [AA-1004, AA-1169, AA-1181, AA-1189, AA-1199, AA-1200]
---

# Snapshot cuối phiên S300 (01/12/2026, 13:58Z / 20:58 ICT)

Đọc trực tiếp (CLI một dòng, profile acc2 và profile management chỉ đọc, curl, `gh`), không chép từ trí nhớ phiên.
Nguồn: `.tmp-session/S300/snapshot.out` + `snapshot2.out` (20:58 ICT); TripPlanner web ECS và trạng thái org đọc bổ
sung lúc ~21:01 ICT (hai script snapshot không có hai mục này).

## STS

acc2: role `nghiep-admin-12h` còn hạn (MFA nạp lại 07:50 ICT).

## ECS (cluster aa-cis-dev-cluster): 8/8 running = desired, rollout COMPLETED, revision mới nhất = đang chạy

| Service | Revision (đang chạy = mới nhất) | Image | S299 → S300 |
|---|---|---|---|
| aa-cis-dev-api | 1338 | dev-db1bc1c4 | 1330 → 1338 |
| aa-cis-dev-worker | 907 | dev-db1bc1c4 (cùng SHA với api) | 899 → 907 |
| aa-cis-dev-admin | 137 | dev-7a3efa24 (CIS #1769; #1770, #1771 không đụng `frontend/`) | 128 → 137 |
| aa-booking-dev-api | 191 | 0d0582b2 (Booking #364; các merge sau chỉ frontend / CI) | 190 → 191 |
| aa-booking-dev-admin | 92 | fdf4fcdb (Booking #368; #369 chỉ CI copy check) | 84 → 92 |
| aa-crm-dev-api | 241 | 55eff7f8 (Partner #428) | 239 → 241 |
| aa-crm-dev-web | 218 | e6840358 (Partner #437 = head) | 209 → 218 |
| aa-tripplanner-dev-web | 40 | 4a7bd9cc (TripPlanner #322 = head) | 34 → 40 |

## Readiness và health (đều 200)

| Endpoint | Kết quả |
|---|---|
| CIS `/health` | ok, 0.23.0, git db1bc1c4 |
| CIS `/health/ready` | ok, db ok, schema **513** (required 322), git db1bc1c4 |
| Booking `/booking/health` | ok, 0.19.0, git 0d0582b2 |
| Booking `/booking/health/ready` | ok, db ok, **bk-079** |
| CRM `/crm/health` | ok, 0.16.0, git 55eff7f8 |
| CRM `/crm/health/ready` | ok, db ok, **crm-092** |
| Portal / CRM web `/healthz` | ok, 0.16.0, git e6840358, auth / staff auth / academy auth configured |
| TripPlanner `/api/health` | ok, 0.19.0, git 4a7bd9cc |

git_sha mỗi endpoint khớp image ECS ở bảng trên.

## Migration áp trong phiên

CIS 509 (AA-1198), 510 (AA-921), 511 (AA-1200), 512 (AA-1169 r3), 513 (AA-1169 r4); bản copy Infra #1098, #1100,
#1101, #1102, #1104. Mỗi cái qua DB Migrate apply (ship_wave), readiness đã nhận. Booking (bk-079) và CRM (crm-092):
không đổi từ S299.

## RDS, Lambda, Bedrock

- RDS `aa-cis-dev-db`: available.
- Lambda TripPlanner `aa-tripplanner-dev-browse`, `-assembly`, `-jobs`: cả 3 Active / Successful, cùng một CodeSha256
  (`N8RhqjI6…`).
- Bedrock acc2, 6 model: `cohere.embed-v4:0`, `amazon.titan-embed-text-v2:0`, `amazon.nova-pro-v1:0`,
  `amazon.nova-lite-v1:0`, `meta.llama4-maverick-17b-instruct-v1:0`, `writer.palmyra-x5-v1:0` — đều AVAILABLE +
  AUTHORIZED.

## Bảng job

| Bảng | Trạng thái |
|---|---|
| `shared.job` | Lúc snapshot: 1 job đang chạy, eval run AA-1169 r4 (job `c429d1fd`, CIS 513, prereg `w5-t9-r4`). Xong 21:59 ICT (succeeded, 1,38 USD); sau đó bảng job rảnh |
| `booking.job` | chỉ job định kỳ tự xếp |
| `crm.job` | chỉ job định kỳ tự xếp (`crm_booking_sync`, `crm_heartbeat`) |

Không có wave mở.

## Repo: head nhánh mặc định và PR còn mở

| Repo | Head | PR còn mở | Vì sao còn mở |
|---|---|---|---|
| AA-Ecosys | 521d43e5 (#1100) | #1098 regen tài liệu infra (bot), #1093 regen db-schema-reference + ERD (bot); + PR chốt phiên S300 | PR bot merge cùng lúc chốt phiên |
| AA-CIS-App | db1bc1c4 (#1771) | #1756 release 0.24.0; #1709 / #1710 nháp; #1467 bot | release: lượt định kỳ tuần (OC-002); #1709/#1710 chờ AA-1169 xong; #1467 bot thời lượng test |
| AA-Booking | f601a55b (#369) | — | — |
| AA-TripPlanner-Web | 4a7bd9cc (#322) | #319 release 0.20.0 | lượt release định kỳ tuần |
| AA-Partner | e6840358 (#437) | #430 release 0.17.0 | lượt release định kỳ tuần |
| AA-CIS-Infra | c55c5940 (#1104) | #1093, #1092 dependabot; #935 | dependabot: bump provider root acc1 / acc3 / management, 2 check đỏ → để từ 03/12 (sau chuyển org); #935 chờ chủ DN cài TOTP trước khi bật MFA bắt buộc |
| AA-Website | 6ec225dc | — | — |

Release PR mới sinh sau các merge hôm nay → để lượt định kỳ tuần sau (OC-002), như S299.

## AWS Organization (đọc lúc ~21:01 ICT)

- Billing Transfer: **ACCEPTED**, bắt đầu 01/12 07:00 ICT, không ngày kết thúc.
- Tài khoản nonprod (acc2) đã vào org AA (acc4) ngày 01/12 (sớm một ngày so với lịch 02/12), nằm ở OU
  **Transitional**.
- SCP gắn trên OU: `FullAWSAccess`, `aa-scp-deny-leave-close`.
- RCP gắn trên OU: `aa-rcp-enforce-tls` (Transitional + NonProd), `RCPFullAWSAccess` (mặc định). Đã thử: HTTP bị chặn,
  HTTPS ok; log ALB / CloudTrail vẫn về đều sau 1 h.
- Tag policy `aa-tag-policy-core` ở root, chỉ báo cáo (report only).
- Budget tài khoản 350 USD, budget org 300 → 450 USD (tech lead), anomaly monitor + subscription. Chi tiết:
  `org-move/README.md`.

## Cố ý để BẬT / ghi nhớ cho phiên sau

- Không có wave mode / cờ wave nào đang bật.
- Job AA-1169 r4 (`c429d1fd`) xong 21:59 ICT; panel đã đọc 12 mẫu (kết quả: `aa1169-panel/README.md`, mục r4)
  điền sau.
- Công tắc refresh Cost Explorer hằng ngày để mặc định (bật). Số tháng 11 của acc2 giữ ước tính CIS 269,88 USD (chốt
  chặn "câu trả lời yếu") tới khi có hoá đơn reseller (OC-100).
- Retention: 3 kind DM-7.5 đã chạy live lần đầu (0 dòng xoá); `retention_tenant_api_usage` chạy live lần đầu (0 dòng
  xoá), từ nay theo lịch; alarm RDS FreeableMemory bật lại (Infra #1099).
- Việc từ 03/12 theo README org-move: pro forma billing view, anomaly monitor cũ dừng, bản CloudTrail thứ hai sau 7
  ngày, quyền reseller sau R3, apply 4 sau một tuần yên. Tech lead: một lần đăng nhập access portal AA-Admin vào
  nonprod (bước 6.6).

## Lệch phát hiện trong phiên

- **ship_wave báo "live" sai:** `ship_wave --wait-deploy` in "live" và exit 0 cho AA-Partner #434 / #435 trong khi
  Deploy Web Dev của commit đó đỏ ở Studio UI smoke và service web đã rollback (tool đọc `/healthz` trong khoảng giữa
  deploy và rollback). Sửa ở root #1100 (merged 521d43e5): chờ thêm run deploy workflow của đúng commit, exit 6 khi
  run đỏ / health quay về.
- **Deploy Web Dev của Partner chạy lại bằng tay:** sau Partner #437 (sửa smoke h1), chạy tay Deploy Web Dev → mọi
  bước xanh (deploy ECS, post-deploy verify, Studio UI smoke); `/healthz` = e6840358.
- Hai script snapshot không đọc `aa-tripplanner-dev-web` và org → đã đọc bổ sung (bảng trên); thêm vào script snapshot
  phiên sau.
