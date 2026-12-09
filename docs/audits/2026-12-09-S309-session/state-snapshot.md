# S309 — Snapshot trạng thái live (chốt phiên)

Chụp lúc 09/12/2026 ~12:20 UTC, chỉ đọc (AWS CLI `aa365-sso` / us-west-1, gh, curl, git). Tác nhân: Claude Code
(subagent snapshot). Chỉ ghi tên và số; không account ID, ARN hay giá trị secret.

## STS

- Profile `aa365-sso` → **acc2** (ID đã che: `005******195`). Đúng tài khoản hạ tầng.

## ECS — cluster `aa-cis-dev-cluster`

| Service | Task def đang chạy | Revision mới nhất của family | Image tag | Rollout | Running/Desired |
|---|---|---|---|---|---|
| aa-cis-dev-api | aa-cis-dev-api:1391 | 1391 | `dev-00e7481a3d…` | COMPLETED | 1/1 |
| aa-cis-dev-worker | aa-cis-dev-worker:960 | 960 | `dev-00e7481a3d…` (repo aa-cis-dev-api) | COMPLETED | 1/1 |
| aa-cis-dev-admin | aa-cis-dev-admin:188 | 188 | `dev-04f5251311…` | COMPLETED | 1/1 |
| aa-booking-dev-api | aa-booking-dev-api:233 | 233 | `ce0aa1436c…` | COMPLETED | 1/1 |
| aa-booking-dev-admin | aa-booking-dev-admin:154 | 154 | `af068d1361…` | COMPLETED | 1/1 |
| aa-crm-dev-api | aa-crm-dev-api:268 | **269 (LỆCH)** | `396f39dfa2…` | COMPLETED | 1/1 |
| aa-crm-dev-web | aa-crm-dev-web:269 | 269 | `5fac1a284b…` | COMPLETED | 1/1 |
| aa-crm-dev-portal | — (MISSING: service không tồn tại, đúng theo AA-1036 portal gộp vào CRM web) | — | — | — | — |
| aa-tripplanner-dev-web | aa-tripplanner-dev-web:68 | 68 | `b16ac7df5b…` | COMPLETED | 1/1 |

- CIS api và worker **cùng SHA** `00e7481a3d` (= head `main` AA-CIS-App, PR #1873).
- **Lệch revision `aa-crm-dev-api`:** :269 đăng ký 09/12 11:58 UTC (ngay sau Terraform Apply Dev run 48296562356,
  Infra PR #1190 "CRM deletion and audit retention floors as variables, off on Dev") là **revision mẫu Terraform**,
  image `:bootstrap`. So với :268 đang chạy, khác đúng 2 biến môi trường:
  `AUDIT_RETENTION_DRY_RUN` true → **false** và `LIFECYCLE_DRY_RUN` true → **false** (các biến khác, CPU/RAM, số secret
  giống hệt). Deploy CRM api kế tiếp sẽ chép :269 → hai job dọn audit / lifecycle chạy **thật, không dry run** trên Dev.
  Điều phối cần xác nhận đây là chủ ý (sàn retention "off" trong Terraform + công tắc admin) hay phải sửa biến trước
  deploy kế tiếp (bài học `aa-lessons` mục Vận hành: Terraform chạm ECS để lại revision mẫu).

## Endpoint

| Endpoint | HTTP | Nội dung chính | Khớp ECS |
|---|---|---|---|
| CIS `api-cis…/health` | 200 | version 0.27.0, git_sha `00e7481a3d` | khớp |
| CIS `/health/ready` | 200 | db ok, schema_version **535**, required_schema 322, keys_baseline 263, 272 key đăng ký (cuối 533/534/535) | khớp |
| Booking `/booking/health` | 200 | version 0.23.0, git_sha `ce0aa1436c` | khớp |
| Booking `/booking/health/ready` | 200 | db ok, schema_version **bk-093**, storage supply_media / ops_docs / supplier_bank_key = configured | — |
| CRM api `portal.…/crm/health` | 200 | version 0.20.0, git_sha `396f39dfa2` | khớp |
| CRM api `/crm/health/ready` | 200 | db ok, schema_version **crm-098**, membership_feed ok, entitlement_feed ok, keys kms | — |
| CRM web `portal.…/healthz` | 200 | version 0.20.0, git_sha `5fac1a284b`, env dev, auth / staff_auth / academy_auth configured | khớp |
| CIS admin `aa-cis…/api/healthz` | 200 | cis-admin, sha `04f5251311` (= run cuối `deploy-admin-dev.yml` CIS, 10:55 UTC) | khớp |
| Booking admin `booking…/api/healthz` | 200 | booking-admin, sha `af068d1361` (= run cuối `deploy-admin-dev.yml` Booking, 11:25 UTC) | khớp |
| TripPlanner web `tripplanner…/api/health` | 200 | version 0.23.0, git_sha `b16ac7df5b` | khớp |
| TripPlanner `/api/browse?resource=countries` | 200 | ~2,4 s | — |

- Lambda `aa-tripplanner-dev-browse` và `aa-tripplanner-dev-assembly`: cùng CodeSha256
  `2c+RYyQeb2n9tp7dTJ07vKtb8O+i0lpoWxEzq/XZvmA=`, LastModified 08/12 01:39 UTC, Active / Successful.

## Migration mới nhất mỗi owner

| Owner | Live | `db-schema-reference.md` trên origin/master (Verified 08/12 14:57 UTC) |
|---|---|---|
| CIS | **535** (`/health/ready`) | 534 → **lỗi thời 1 bản**; PR bot root #1214 (Verified 09/12 11:16 UTC) đã ghi CIS 535, tổng 740 version |
| Booking | **bk-093** | bk-093 |
| TripPlanner | tp-037 (không có `/health/ready` cho tp; lấy từ file reference) | tp-037 |
| CRM | **crm-098** | crm-098 |

## Bảng job

- Bảng job (ECS exec, 12:09–12:12 UTC, chỉ đếm): `shared.job` queued 0 / running 0; `booking.job` 0 / 0; `crm.job` queued 3 / running 0 (job theo lịch của CRM, không có job đang chạy) (`shared.job` / `booking.job` / `crm.job`, wave mở, cờ giữ — cần ECS exec).

## Repo — nhánh mặc định, PR mở, CI

| Repo | Head (nhánh mặc định) | PR mở | CI cuối trên nhánh mặc định |
|---|---|---|---|
| AA-Ecosys (master) | `2630e51d59` docs: approve the proposed DM-7.1 retention windows (S309 decision D2) (#1216) | #1214 docs: regenerate db-schema-reference.md and ERD (live dump) — `aa-ecosys-ci-bot`, check 10 xanh / 4 skip, merge state UNKNOWN; #1190 docs: regenerate infra docs (alarms, network, inventory, IAM, env config) — `aa-ecosys-ci-bot`, CLEAN | Xanh (Docs sync, CodeQL, Secret Scan, Delivery metrics 11:47 UTC) |
| AA-CIS-App (main) | `00e7481a3d` feat: OpenTelemetry gen_ai spans of the AI gateway, exported to X-Ray (Dev pilot, off by default) (#1873) | #1860 chore: refresh the CI test durations (bot); #1840 chore(main): release 0.28.0 (bot) | Xanh (Deploy Dev 11:32 UTC success, Cache warm 11:42) |
| AA-Booking (main) | `ce0aa1436c` feat: per-partner restore drill for the go-live gate (#460) | #428 chore(main): release 0.24.0 (bot) | Xanh (Deploy Dev 11:37 UTC success) |
| AA-TripPlanner-Web (main) | `b16ac7df5b` chore: sync UI kit core to AA-CIS-App 04f5251 (#364) | #352 chore(main): release 0.24.0 (bot) | Xanh (CI + Deploy Web Dev 11:15 UTC) |
| AA-Partner (main) | `6f479be18f` feat: the load-test token helper can sign in the E2E Content studio user (#515) | #490 chore(main): release 0.21.0 (bot) | Xanh (Secret Scan / CodeQL / Release Please 12:08; Deploy Web Dev 5fac1a 11:46; E2E Dev + Visual 5fac1a xanh). Head #515 chỉ đổi `loadtest/`, test, notes → không deploy (đúng) |
| AA-CIS-Infra (main) | `4d120ea3fe` feat: CRM deletion and audit retention floors as variables, off on Dev (#1190) | không | Xanh (Terraform Apply Dev 11:57, Docs Gen 11:58) |
| AA-Website (main) | `9b82ceac30` chore: pre-push hook and documented merge controls for the commercial site (#6) | không | Xanh (CI + Deploy 02:00, Secret Scan 04:20) |

- PR mở đều của bot (release-please / CI durations / docs regen); không còn PR người/agent nào mở.
- CRM api chạy `396f39dfa2` (#503, Deploy Dev 00:07 UTC); các commit Partner sau đó chỉ chạm web/docs/loadtest (CRM web đã
  deploy `5fac1a284b`).
- Partner: Visual từng đỏ ở `feee8c59b5` (10:44 UTC), đã xanh lại ở `5fac1a284b` và `6f479be18f`.

### Commit xoá nhiều file trên nhánh mặc định hôm nay (09/12 UTC)

| Repo | Commit hôm nay | Xoá file nhiều nhất / dòng xoá nhiều nhất |
|---|---|---|
| AA-Ecosys | 14 | 8 file / 681 dòng — `58f5aadbf8` chore: retire the kiro-cli mode, Claude Code writes all code (#1206) → **chủ ý** (S309, gỡ kiro-cli) |
| AA-CIS-App | 13 | 1 file / 704 dòng |
| AA-Booking | 11 | 0 / 778 dòng |
| AA-TripPlanner-Web | 7 | 0 / 56 dòng |
| AA-Partner | 10 | 0 / 781 dòng |
| AA-CIS-Infra | 8 | 0 / 30 dòng |
| AA-Website | 1 | 0 / 2 dòng |

Không thấy commit lạ (squash từ base cũ) xoá hàng loạt.

## Infra — Terraform

- Terraform Apply Dev: run **48296562356**, workflow_dispatch, **success**, head `4d120ea3fe`, 09/12 11:57 UTC (trước đó
  48284592354 success, 10:46 UTC).
- Terraform Drift: run cuối **48113995158** (schedule 08/12 17:05 UTC) → **failure**: `accounts/aa365` plan không rỗng
  (10 thay đổi, 9 đổi ngoài Terraform); `accounts/management` xanh. Hai lần apply 09/12 có thể đã khép một phần; lần drift
  kế tiếp (schedule đêm 09/12) cần xem lại. Run trước đó 47879076433 (07/12) success.

## Bảo mật / sao lưu

- GuardDuty us-west-1: **1 detector**, ENABLED, publish FIFTEEN_MINUTES, tạo 09/12 08:36 UTC (bật trong S309).
- AWS Backup: plan `aa-cis-dev-rds-dr-weekly` có (us-west-1), rule `weekly-copy-to-us-west-2`, cron `0 5 ? * SUN *` UTC,
  1 copy action, selection `aa-cis-dev-rds-dr-db`, chưa chạy lần nào (LastExecutionDate trống).
- Vault `aa-cis-dev-rds-dr-copy` (us-west-2): có, 0 recovery point, không lock.

## Cố ý để BẬT / TẮT cho phiên sau

- **GuardDuty BẬT** (acc2 us-west-1) — kiểm chi phí ngày **16/12**.
- **`cis.llm.tracing_enabled`**: đã đề xuất, **chờ tech lead duyệt** (code OTel gen_ai spans #1873 đã deploy, mặc định tắt).
- **Sàn retention CRM**: TẮT trong Terraform (Infra #1190), công tắc admin BẬT ở chế độ dry run. **Lưu ý lệch** ở mục ECS:
  revision mẫu `aa-crm-dev-api:269` đặt `AUDIT_RETENTION_DRY_RUN=false` và `LIFECYCLE_DRY_RUN=false`; revision đang chạy
  :268 vẫn `true`. Deploy CRM api kế tiếp sẽ tắt dry run nếu không xử lý.
- **DR weekly copy** sang us-west-2: lần chạy đầu **Chủ nhật 13/12 05:00 UTC** — phiên sau kiểm vault có recovery point.

## Lệch cần xử lý

1. `aa-crm-dev-api` chạy :268, mới nhất :269 (revision mẫu Terraform, `:bootstrap`, hai cờ DRY_RUN = false).
2. `docs/architecture/db-schema-reference.md` trên master ghi CIS 534, live 535 → merge PR bot root #1214.
3. Terraform Drift 08/12 đỏ (aa365: 10 thay đổi, 9 ngoài Terraform) — chưa có run drift sau hai lần apply 09/12.


## Ghi chú của điều phối về `aa-crm-dev-api` :269

:269 là bản mẫu Terraform sau apply #1190: `LIFECYCLE_DRY_RUN` và `AUDIT_RETENTION_DRY_RUN` = `false` là **chủ ý** (sàn Terraform tắt trên Dev, quyết định D2 + GL-20). Việc xoá chỉ chạy khi CẢ sàn Terraform VÀ công tắc admin maker-checker cùng tắt; hai công tắc `crm.retention.lifecycle_dry_run` / `crm.retention.audit_dry_run` chưa có dòng nào được duyệt đổi (đọc 11:34 UTC, dùng mặc định dry run bật). Lần deploy CRM api tới chép :269 là đúng ý, vẫn không xoá gì. Luật tạm: chưa có chặn 2× (DM-7.2) thì công tắc lifecycle chỉ tắt cho một lần chạy đã duyệt số DRY RUN rồi bật lại.
