# S311 — trạng thái cuối phiên (chụp 11/12/2026 13:11–13:13 UTC)

Chụp bằng lệnh một dòng (acc2, `aa365-sso`, us-west-1) và `curl` các endpoint. Không account ID, ARN hay giá trị secret.

## ECS `aa-cis-dev-cluster` (8 service; running = desired = 1, rollout COMPLETED, mỗi service một deployment)

| Service | Task definition | Image tag | Health |
|---|---|---|---|
| aa-cis-dev-api | `:1393` | `dev-46d4b3c1bc3e` | `/health` + `/health/ready` ok, `git_sha` `46d4b3c1bc`, migration CIS **537** |
| aa-cis-dev-worker | `:962` | `dev-46d4b3c1bc3e` (cùng SHA với api) | — |
| aa-cis-dev-admin | `:191` | `dev-46d4b3c1bc3e` | `aa-cis.` `/api/healthz` ok, `46d4b3c1bc` |
| aa-booking-dev-api | `:241` | `5823dfc832` | `/booking/health/ready` ok, **bk-097** |
| aa-booking-dev-admin | `:164` | `5823dfc832` | `booking.` `/api/healthz` ok, `5823dfc832` |
| aa-crm-dev-api | `:279` | `178add2520` | `partner-dev.` `/crm/health/ready` ok, **crm-105** (membership/entitlement feed ok) |
| aa-crm-dev-web | `:283` | `afa5ccf135` | `portal.` `/healthz` ok, `afa5ccf135` |
| aa-tripplanner-dev-web | `:69` | `efcb461b36` | `tripplanner.` `/api/health` ok, `efcb461b36` |

So với S310: api `:1391→:1393`, worker `:960→:962`, admin `:190→:191` (admin nay cùng image với api), Booking api
`:234→:241`, Booking admin `:159→:164`, CRM api `:276→:279`, CRM web `:280→:283`, TripPlanner `:68→:69`.

CRM api và web khác SHA là bình thường: từ `178add2520` tới main không đổi file nào dưới `api/` (deploy lọc theo đường
dẫn). Main CIS có thêm #1879 (chỉ `docs/contracts/rules/workqueue.registry.v1.json`, không cần deploy). Booking và
TripPlanner: image = main.

## Migration mới nhất

CIS **537** (từ `/health/ready`; 536 + 537 hôm nay qua Infra #1209/#1210) · Booking **bk-097** (từ ready; bk-095/096/097
hôm nay qua Infra #1203/#1207/#1208) · CRM **crm-105** (từ `/crm/health/ready`; crm-104/105 hôm nay qua Infra
#1202/#1206) · TripPlanner **tp-037** (theo bản copy Infra `origin/main`, không có route ready đọc được; không đổi).

## Lambda (11 hàm `aa-`, tất cả Active / Successful)

| Hàm | Sửa lần cuối (UTC) |
|---|---|
| aa-cis-dev-dfs-balance-check | 06/11 06:12 |
| aa-cis-dev-rds-snapshot-expiry | 04/12 01:37 |
| aa-identity-dev-external-pre-sign-up | 10/12 07:26 |
| aa-identity-dev-external-pre-token | 10/12 07:26 |
| aa-identity-dev-partner-post-confirmation | 10/12 07:26 |
| aa-identity-dev-workforce-pre-sign-up | 10/12 07:26 |
| aa-identity-dev-workforce-pre-token | 10/12 07:27 |
| aa-sec-dev-admin-session-digest | 06/11 06:12 |
| aa-tripplanner-dev-assembly | 08/12 01:39 |
| aa-tripplanner-dev-browse | 08/12 01:39 |
| aa-tripplanner-dev-jobs | 08/12 01:39 |

Không hàm nào đổi trong ngày 11/12.

## Bảng job

Bảng job: điều phối đọc riêng (`/admin/job-runner/summary` trả 403 khi không đăng nhập; không có route đọc-chỉ công khai).

## PR còn mở (13:12 UTC)

| Repo | PR | Tác giả | Ghi chú |
|---|---|---|---|
| Gốc | #1265 `docs/aa-1276-password-paths` (ADR 0006f amendment A2) | aa-agent (app) | PR của phiên, chưa merge |
| Gốc | #1252 `bot/db-schema-reference` | ci-bot | schema reference sau migration hôm nay |
| Gốc | #1190 `bot/generated-infra-docs` | ci-bot | |
| CIS | #1860 test durations, #1840 release 0.28.0 | ci-bot | |
| Booking | #476 `feat/aa-1412-aa-loss-watch` (AA trả phí hủy NCC → Today) | aa-agent (app) | PR của phiên, chưa merge |
| Booking | #428 release 0.24.0 | ci-bot | |
| Partner | #547 `feat/aa-1276-password-paths` (trang Quên mật khẩu riêng của CRM) | aa-agent (app) | PR của phiên, chưa merge |
| Partner | #490 release 0.21.0 | ci-bot | |
| TripPlanner | #352 release 0.24.0 | ci-bot | |
| Infra, Website | — | | không có PR mở |

## PR merge hôm nay (từ 10/12 23:00 UTC): 45

- **Gốc 15:** #1249 ship-wave preflight; #1250 preflight nhận phiên SSO live; #1251 đóng lỗ hook S310; #1253 sinh đầu ra
  chốt phiên từ một session record; #1254 DM-7.1 cho bk-095; #1255 tỉ lệ đỏ không do code của workflow deploy; #1256 ADR
  0006b A2 + 0006f; #1257 catalogue CRM Today → Home; #1258 chặn đường vòng ECS exec cho Claude; #1259 bỏ chữ Vercel còn
  sót; #1260 trang pháp lý/vận hành không gọi luật nước nào là luật của AA; #1261 DM-7.1 cho bk-096; #1262 catalogue CIS
  536/537; #1263 ADR 0006f amendment A1; #1264 workqueue registry thêm hàng chờ AA chịu phí hủy.
- **CIS 3:** #1877 Review Queue đóng hàng cũ + chuyển hàng cưỡi voi cho người viết; #1878 langgraph-sdk 0.4.16 (orjson
  PYSEC); #1879 bản copy workqueue registry.
- **Booking 8:** #468 bk-095; #469 thay đổi sau xác nhận; #470 điền sẵn mã yêu cầu NCC; #471 review stop-sale; #472
  bk-096; #473 link trả lời cho DMC; #474 bk-097; #475 Today hiện quyết định tự động của rule.
- **Partner 9:** #536 crm-104 (thùng rác 30 ngày, sàn 7); #537 sửa đếm purge; #538 cách ly test E2E/Visual có hạn; #539
  CODEOWNERS file cách ly; #540 token bị thu hồi + step-up cần Cognito session id; #543 crm-105; #544 Today đại lý trên
  Home + công tắc giá AA; #545 mật khẩu đầu tiên trên trang join; #546 bản copy workqueue registry.
- **TripPlanner 1:** #365 Visual đỏ sau deploy giữ một issue.
- **Infra 9:** #1202 copy crm-104; #1203 copy bk-095; #1204 pool partner kết thúc phiên managed-login khi reset
  authenticator; #1205 role apply đọc schema session Cognito; #1206 copy crm-105; #1207 copy bk-096; #1208 copy bk-097;
  #1209 copy CIS 536; #1210 copy CIS 537.
- **Website 0.**

## Lệch / bất thường

- Không service nào lệch: 8/8 COMPLETED, 1/1, api và worker CIS cùng SHA `46d4b3c1bc`, mọi health/ready trả 200 `ok`.
- Ba PR của phiên còn mở (gốc #1265, Booking #476, Partner #547): điều phối quyết merge hay để lại trước khi đưa repo về
  main sạch.
- Gốc #1252 (schema reference bot) còn mở sau 5 migration hôm nay: merge khi chốt phiên.
