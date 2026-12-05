# S305: trạng thái kiểm cuối phiên (05/12/2026, ~19:30 ICT)

Kiểm bằng lệnh một dòng (profile `aa365-sso`, Identity Center AA-Admin, us-west-1), curl các health endpoint, ECS exec
chỉ đếm (bảng job) và gh. Chỉ ghi tên và số.

## AWS / ECS (cluster aa-cis-dev-cluster)

STS acc2 qua SSO (assumed-role AWSReservedSSO_AA-Admin, người dùng tech lead). Identity Center acc4: MFA luôn bật.

| Service | Task definition đang chạy | Image | Running/desired | Rollout | Revision mới nhất |
|---|---|---|---|---|---|
| aa-cis-dev-api | aa-cis-dev-api:1369 | dev-044a1260 | 1/1 | COMPLETED | 1369 |
| aa-cis-dev-worker | aa-cis-dev-worker:938 | dev-044a1260 | 1/1 | COMPLETED | 938 |
| aa-cis-dev-admin | aa-cis-dev-admin:163 | dev-259404b8 | 1/1 | COMPLETED | 163 |
| aa-booking-dev-api | aa-booking-dev-api:211 | f338b43d | 1/1 | COMPLETED | 211 |
| aa-booking-dev-admin | aa-booking-dev-admin:128 | 163a4f5d | 1/1 | COMPLETED | 128 |
| aa-crm-dev-api | aa-crm-dev-api:252 | 5cf193c8 | 1/1 | COMPLETED | 252 |
| aa-crm-dev-web | aa-crm-dev-web:247 | 1bf3cfe2 | 1/1 | COMPLETED | 247 |
| aa-tripplanner-dev-web | aa-tripplanner-dev-web:55 | 6c1c2c99 | 1/1 | COMPLETED | 55 |

CIS api và worker cùng SHA 044a1260 (CIS #1826). Ở cả 8 family, revision đang chạy là revision mới nhất. Bốn PR release
(CIS 0.26.0, Booking 0.22.0, TP 0.22.0, Partner 0.19.0) đã merge. Ba PR release đầu chỉ đổi version/changelog nên không
deploy, `/health` vẫn báo version cũ. CRM web deploy lại với 1bf3cfe2 (0.19.0).

TripPlanner Lambda browse + assembly: cùng CodeSha256 `O3ixw0Pv…`, sửa lần cuối 05/12 12:01 ICT (TP #339/#341, AA-1267).

## Endpoint

| Endpoint | Kết quả |
|---|---|
| CIS `/health` + `/health/ready` | 200, git_sha 044a1260, version 0.25.0, schema 524 |
| Booking `/booking/health` + `/ready` | 200, git_sha f338b43d, version 0.21.0, schema bk-086 |
| CRM api `/crm/health` + `/ready` | 200, git_sha 5cf193c8, version 0.18.0, schema crm-095 |
| CRM web / portal `/healthz` | 200, git_sha 1bf3cfe2, version 0.19.0 |
| TripPlanner `/api/health` | 200, git_sha 6c1c2c99, version 0.21.0; `/api/browse?resource=countries` 200 |

## Migration (từ `/health/ready`)

CIS 524 · Booking bk-086 · CRM crm-095 · TripPlanner tp-037 (dòng Verified của db-schema-reference trước bản dump mới;
root #1142 bản dump mới đã merge). Áp trong phiên: CIS 522, 523, 524; bk-083, 084, 085, 086; crm-094, 095.

## Bảng job / wave

`shared.job` rảnh, `booking.job` rảnh (đếm trong container, ~18:05). `crm.job`: 3 job định kỳ (membership pull,
booking sync, heartbeat) xếp hàng với `run_after` vài giây sau, là lịch bình thường. Không wave mở, không cờ wave nào bật.

## Cảnh báo

CloudWatch còn đúng 1 alarm ALARM: `aa-cis-dev-rds-snapshot-expiry-copy-age-aa-cis-dev-db` (từ 29/11, AA-1265). Bản sao
db-migrate-369 đã xoá, tuổi bản sao cũ nhất còn 26,5 ngày < 30 → chờ datapoint đêm 05/12 để về OK.

## Repo (nhánh mặc định, PR mở)

| Repo | Head | PR mở |
|---|---|---|
| AA-Ecosys | d74ceaa7+ (sau #1142/#1135) | chỉ root PR phiên S305 (mở lúc chốt) |
| AA-CIS-App | db7e7890 (#1814) | 0 |
| AA-Booking | f57dca57 (0.22.0) | 0 |
| AA-TripPlanner-Web | 13a49c4f (0.22.0) | 0 |
| AA-Partner | 1bf3cfe2 (0.19.0) | 0 |
| AA-CIS-Infra | 5b5218c0 | 0 |

Checkout chính của 5 repo con nằm ở main, cây sạch. Đã dọn mọi worktree của S304/S305 (nhánh local vẫn giữ). Trong ngày
không có commit lạ xoá nhiều file trên main. CIS #1825 có `--allow-deletes`, đó là chủ đích: bỏ trang Review Queue cũ.

## Cố ý để BẬT cho phiên sau

Không có. Route LLM giữ nguyên thiết kế v11: GPT chạy acc1 → acc3 → OpenAI API, Claude chạy Anthropic API → acc1 → acc3.
`pg_stat_statements.max` = 20000 đang chờ lần reboot bảo trì RDS.
