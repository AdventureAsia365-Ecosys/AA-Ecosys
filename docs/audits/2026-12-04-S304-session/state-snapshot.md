# S304: trạng thái kiểm cuối phiên (04/12/2026, ~17:45 ICT)

Kiểm bằng lệnh một dòng (profile aa365-admin, us-west-1), curl các health endpoint, ECS exec chỉ đếm (bảng job) và gh.
Chỉ ghi tên và số.

## AWS / ECS (cluster aa-cis-dev-cluster)

STS acc2 còn hạn (role nghiep-admin-12h). acc2 đã ở OU NonProd của org acc4 (AA-1004, chuyển sau họp).

| Service | Task definition đang chạy | Image | Running/desired | Rollout | Revision mới nhất |
|---|---|---|---|---|---|
| aa-cis-dev-api | aa-cis-dev-api:1361 | dev-157def50 | 1/1 | COMPLETED | 1361 |
| aa-cis-dev-worker | aa-cis-dev-worker:930 | dev-157def50 | 1/1 | COMPLETED | 930 |
| aa-cis-dev-admin | aa-cis-dev-admin:158 | dev-e577777d | 1/1 | COMPLETED | 158 |
| aa-booking-dev-api | aa-booking-dev-api:204 | 2a39e675 | 1/1 | COMPLETED | 204 |
| aa-booking-dev-admin | aa-booking-dev-admin:119 | 2a39e675 | 1/1 | COMPLETED | 119 |
| aa-crm-dev-api | aa-crm-dev-api:249 | 5d625fa7 | 1/1 | COMPLETED | 249 |
| aa-crm-dev-web | aa-crm-dev-web:240 | bf682636 | 1/1 | COMPLETED | 240 |
| aa-tripplanner-dev-web | aa-tripplanner-dev-web:51 | 8ad9b493 | 1/1 | COMPLETED | 51 |

CIS api và worker cùng SHA 157def50. Revision đang chạy = revision mới nhất ở cả 8 family. CIS admin chạy e577777d
(commit axe AA-1201, chỉ frontend). Booking admin :119 là lần deploy lại trong phiên (task :116 cũ cần secret WP đã gỡ).

## Endpoint

| Endpoint | Kết quả |
|---|---|
| CIS `/health/ready` | 200, git_sha 157def50, schema 521, db ok |
| Booking `/booking/health/ready` | 200, schema bk-082, db ok |
| CRM api `/crm/health/ready` | 200, schema crm-093, db ok |
| CRM web `/healthz` | 200, git_sha bf682636, version 0.18.0 |
| Booking admin `/api/healthz` | 200, sha 2a39e675 |
| TripPlanner `/api/health` | 200, git_sha 8ad9b493, version 0.21.0 |

## Migration mới nhất mỗi owner

CIS 521 · Booking bk-082 · CRM crm-093 (từ `/health/ready`). Chưa áp trong phiên: CIS 522 (#1816, Web Vitals),
bk-083 (#403), bk-084 (#407), crm-094 (#473).

## Bảng job

`shared.job`, `booking.job`, `crm.job`: 0 queued / 0 running (đếm trong container từng app, 17:40). Không wave mở.
Không cờ wave nào để BẬT.

## Repo (nhánh mặc định, PR mở)

| Repo | Head | PR còn mở |
|---|---|---|
| AA-Ecosys | 7c99bbc3 (+ PR chốt phiên) | #1142 schema bot, #1135 infra docs bot, #1138 (AA-1359 contract, nhánh local đã rebase, cần force-with-lease), #1141 (AA-1361 docs) |
| AA-CIS-App | e577777d | #1816 CIS 522 + #1817 Web Vitals (AA-1201), #1814 test durations bot, #1813 release 0.26.0 |
| AA-Booking | 2a39e675 | #403 bk-083, #404 code AA-1359, #405 code AA-1361, #407 bk-084 (AA-1361), #406 kit-sync, #401 release 0.21.1 |
| AA-Partner | 5d625fa7 | #473 crm-094 + #474 code AA-1359 (nhánh local đã rebase, cần force-with-lease), #475 kit-sync, #472 release 0.18.1 |
| AA-TripPlanner-Web | 8ad9b493 | #338 kit-sync, #336 release 0.21.1 |
| AA-CIS-Infra | 4e18a25c | #935 (WAF geo rule, chờ bật MFA admin) |
| AA-Website | b9ed633a | không |

## Lệch phát hiện lúc chốt

CI Terraform Plan của `accounts/aa365` đỏ từ khi acc2 vào OU NonProd: SCP 3 chặn `events:DescribeRule` của rule
us-east-2 `aa-sec-dev-root-forward`. Sửa ở Infra #1135 (ngoại lệ hẹp EventBridge us-east-2), apply root management.

## Secret (OC-084)

4 secret `aa-cis/dev/e2e-tenant/*` hết cửa sổ khôi phục lúc 17:26 ICT; lúc 17:35 AWS vẫn trả về chúng với
`DeletedDate` (AWS xoá hẳn trễ vài giờ). Sổ secret đã ghi `deleted` từ S296. Kiểm lại đầu S305.

## AI gateway

OpenAI direct tháng 12: 3,91 / 10 USD (không có lượt trả phí mới trong phiên; gán nhãn AA-1050 là agent panel 0 USD).

## Dữ liệu thử để lại trên Dev (cố ý, tổng hợp)

- Tour "Southern Laos … 4000 Islands" sellable (fixture, DMC tổng hợp SUP-000019), SR-000015 đã rút.
- Tour tổng hợp Chiang Mai → Chiang Rai: đêm 2 HB + dịch vụ dinner SVC-000021 (fixture cảnh báo double dinner);
  TC-000048 đã huỷ.
- Agency pilot-rehearsal-01: thành viên studio viewer (identity `studio-viewer` cần nó); duyệt agency đang BẬT (mặc định).
- `cis.billing.plan_fees_mode` = reference_only (v3).
