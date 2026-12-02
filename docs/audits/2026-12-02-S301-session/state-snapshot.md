# S301 — Snapshot trạng thái cuối phiên (02/12/2026)

Kiểm live bằng lệnh chỉ đọc (workflow `s301-close-snapshot`, 3 agent, ~13:25–13:35 ICT) + điều phối kiểm thêm. Chỉ tên và số,
không account ID / ARN / secret.

## STS
- acc2 (`aa365-admin`): ok. acc2 thuộc org công ty (acc4) từ 17:23 ICT 01/12.

## ECS (cluster aa-cis-dev-cluster) — 7/7 COMPLETED, 1/1, revision chạy = revision mới nhất

| Service | Task def | Image | Health |
|---|---|---|---|
| aa-cis-dev-api | aa-cis-dev-api:1348 | dev-8a474336 | `/health` 200, `/health/ready` ok, schema 516 |
| aa-cis-dev-worker | aa-cis-dev-worker:917 | dev-8a474336 (cùng SHA với api) | — |
| aa-cis-dev-admin | aa-cis-dev-admin:145 | dev-c4b4e4a9 | `/api/healthz` 200, c4b4e4a9 |
| aa-booking-dev-api | aa-booking-dev-api:194 | f1b6984a | `/booking/health` 200, ready bk-079 |
| aa-booking-dev-admin | aa-booking-dev-admin:101 | 3a8c9640 | `/api/healthz` 200, 3a8c9640 |
| aa-crm-dev-api | aa-crm-dev-api:243 | 8ad0c09c | `/crm/health` 200, ready crm-092 |
| aa-crm-dev-web | aa-crm-dev-web:227 | 2429548c | `/healthz` 200, 2429548c |

Ghi chú: Partner #450 chỉ đổi `e2e/` nên web vẫn ở 2429548c (đúng). TripPlanner web chạy trên ECS từ S272: `/api/health`
200, 052ba0b6 (= head main).

## Migration mới nhất mỗi owner
CIS 516 · Booking bk-079 · CRM crm-092 · TripPlanner: không đổi trong phiên.

## TripPlanner Lambda
`aa-tripplanner-dev-browse` và `-assembly`: cập nhật 10:08 ICT 02/12, cùng bundle; `/api/browse?resource=countries` 200.

## Vercel
Không app nào còn chạy trên Vercel (CIS admin, Booking admin, TripPlanner đã chuyển ECS từ S272); bản Production cuối
trên Vercel đều từ 07–08/11.

## Trang thương mại
`partners.lumiguides.it.com` 200; `/privacy` 200 (trang Privacy notice), `/terms` 200; đường lạ 404.

## Bảng job và wave
- `shared.job`: 0 queued / running sau khi job r7 `604c7cc2` (writing_memory_r2) xong 13:29 ICT; job định kỳ
  `ops_status_sample` chạy theo lịch. `booking.job` / `crm.job`: không đọc trực tiếp (role `cis_app` không có quyền);
  không deploy backend Booking/CRM nào bị chặn trong ngày. Không wave.

## Repo (head nhánh chính, PR mở)

| Repo | Head | PR mở |
|---|---|---|
| AA-Ecosys | 43f6a9eb (#1108) | #1103 bot db-schema-reference (ci-bot) |
| AA-CIS-App | 8a474336 (#1787) | #1756 release 0.24.0; #1710, #1709 draft (S294 claim-extraction); #1467 test durations (ci-bot, ~20 ngày) |
| AA-Booking | 3a8c9640 (#379) | không |
| AA-Partner | 87425c1d (#450) | #430 release 0.17.0 |
| AA-TripPlanner-Web | 052ba0b6 (#328) | #319 release 0.20.0 |
| AA-CIS-Infra | f4ecad2a (#1109) | #1093, #1092 dependabot (hoãn ≥ 03/12); #935 WAF geo staff host (chờ MFA admin) |
| AA-Website | 67ed3dd2 (#3) | không |

Không commit nào hôm nay xoá > 5 file (Booking 88870a93 xoá 3 file — route cũ của AA-1225, có chủ đích).

## CI đỏ trên nhánh chính lúc chụp
| Repo | Workflow | Nguyên nhân | Xử lý |
|---|---|---|---|
| AA-TripPlanner-Web | Deploy Web Dev (job Visual) | lỗi thật, chập chờn từ 01/12: kéo nhanh điểm dừng → lưu lệch 1 ô | TP #329 (42fb776b): `DayList.tsx` đọc drag từ ref; test tái hiện race |
| AA-Partner | E2E Dev | spec chưa bấm xác nhận sau AA-1218; 429 do client khác cùng identity E2E | Partner #451 (chỉ spec) |
| AA-CIS-Infra | Migration Sync | 2 run chồng nhau, run sau đọc main cũ → 422 | Infra #1110 (45d9403f); run mới 46827691682 xanh |
| AA-Booking | Release Please | release v0.19.0 kẹt (PR release chung batch với PR đổi workflow → 403) | nhánh tạm trỏ commit release + chạy lại → release v0.19.0 + OpenAPI, nhánh tạm đã xoá |

## Cố ý để BẬT cho phiên sau
- Không có wave. Preset "Pricing team" của e2e-cis-cs giữ (tech lead S301). Các mặc định tạm (OC-103 / GL-23) giữ tới
  buổi xem lại trước prod.
