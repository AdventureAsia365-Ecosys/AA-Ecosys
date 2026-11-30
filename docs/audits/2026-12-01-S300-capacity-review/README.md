---
id: OPS-08-s300-capacity-review-2026-11
title: Capacity and cost review 2026-11
description: "November 2026 C8 review: the shared RDS and the eight ECS services have wide headroom (CPU 5.6 %, connections p95 16 of 181, storage +0.03 GB/day), no C3 trigger fired; acc2 used about 270 USD (estimate to 30/11), the LLM serving organization under 2 USD, and the ledger-vs-invoice reconcile per provider."
type: report
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [ecosystem, aa-cis-api, aa-booking, tripplanner-lambda, aa-partner, aa-cis-infra]
last_reviewed: 2026-12-01
review_every_days: 30
related: [OPS-08, FIN-02, FIN-02-2026-11-acc2-history-full, OPS-08-s265-capacity-review-2026-10, AA-838, AA-1197, AA-1026]
---

# Rà soát dung lượng và chi phí tháng 11/2026 (C8)

> [!NOTE]
> Bản **sơ bộ** của tháng 11: Cost Explorer đọc **30/11 23:41 UTC**, ngày 30/11 mới có khoảng 14 giờ dữ liệu, mọi số
> AWS tháng 11 là **ước tính**. Số chốt sau 03/12 (bill do job `aws_bill_refresh` lưu, OC-033). Mọi số là môi trường
> **Dev**, chưa có khách thật: dùng để xem xu hướng.

Ngày: 01/12/2026 (S300, lane lc8). Tác nhân: Claude Code (subagent). Chi phí của bản này: 14 request Cost Explorer
(0,14 USD: 10 trên acc2, 3 trên tổ chức LLM, 1 trên acc3) + 2 lệnh CloudWatch `GetMetricData` (82 metric, dưới 0,01 USD)
+ 1 lệnh Performance Insights (miễn phí ở mức 7 ngày). Không gọi LLM.

Cửa sổ: **01/11 00:00 → 01/12 00:00 UTC (30 ngày)**. Bản trước: dung lượng
[S255, 28/10](../2026-10-28-S255-aa838-capacity/README.md) và chi phí tháng 10
[S265](../2026-11-03-S265-capacity-review/README.md). Lịch sử chi phí acc2 chi tiết:
[S299](../2026-11-30-S299-acc2-cost-history/README.md) (S300 thêm 29–30/11, mục 0 của báo cáo đó).

Nguồn: CloudWatch ([`scripts/gen_cw_queries.py`](scripts/gen_cw_queries.py),
[`scripts/analyze_cw.py`](scripts/analyze_cw.py), kết quả [`data/cloudwatch-summary-2026-11.txt`](data/cloudwatch-summary-2026-11.txt));
Performance Insights 7 ngày ([`data/pi-7d-2026-11-24-30.txt`](data/pi-7d-2026-11-24-30.txt)); AA-CIS-Infra
`db/check_connection_budget.py` (main 23f43a6f, [`data/connection-budget-2026-12-01.txt`](data/connection-budget-2026-12-01.txt));
Cost Explorer ([`scripts/fetch_ce_s300.py`](scripts/fetch_ce_s300.py)); probe DB `aa838_capacity_probe.py` (DB Migrate
run-script, ⏳ **chờ phiên điều phối chạy**) và [`scripts/bills_ledger_probe.py`](scripts/bills_ledger_probe.py) (ECS exec
`cis_app`, ⏳ **chờ phiên điều phối chạy**).

## 1. Tóm tắt

- **Instance RDS (`db.t4g.small`, 2 vCPU, 2 GiB):** CPU trung bình 5,6 %, **0 giờ** trên mức nền 20 % của T4g; đỉnh theo
  giờ 87,8 % (17/11 06:00 UTC) trùng lúc Lambda `browse` của TripPlanner bị throttle. Không bị tính credit thặng dư
  (`CPUSurplusCreditsCharged` = 0, số dư credit thấp nhất 574/576). DB load (PI, 7 ngày) trung bình 0,015 trên 2 vCPU.
  Kết nối cao nhất 38 / 181 (p95 cửa sổ 16). Bộ nhớ trống thấp nhất 178 MB (30/11 05:00 UTC); 8 ngày có giờ dưới 300 MB
  nhưng chưa tuần nào đủ "3 ngày, mỗi ngày trên 1 giờ". **Không có trigger resize nào bật.**
- **Lưu trữ:** trống 14,70 / 20 GB (dùng khoảng 5,3 GB), tăng **0,027 GB/ngày** (30 ngày) và 0,019 (7 ngày). Alarm
  `FreeStorageSpace < 10 GB` còn khoảng 170 ngày ở nhịp này; autoscale lưu trữ tới 100 GB.
- **Ledger và retention:** ⏳ chờ probe (mục 2.4).
- **Ngân sách kết nối C2.2:** worst case **121 / 135** (trần 75 % của 181), không còn overage được chấp nhận; khớp bảng
  C2.2 trong `03-scaling.md` (không cần sửa). Đo được: đỉnh 38.
- **SLI chậm:** ⏳ chờ probe (mục 2.2).
- **Thiếu giám sát:** RDS chỉ còn 3 alarm (CPU, kết nối, lưu trữ) sau đợt cắt alarm S263; **không có** alarm
  `FreeableMemory`, độ trễ đọc/ghi, `DiskQueueDepth`, `MaximumUsedTransactionIDs` mà C4.1 liệt kê. Bộ nhớ là chỉ số gần
  ngưỡng nhất (mục 3, R1).
- **Chi phí:** acc2 tháng 11 **269,88 USD** (ước tính 01–30/11; khoảng 273,6 nếu 30/11 đủ ngày) so với 213,87 tháng 10;
  **90 % ngân sách 300 USD** (đã qua mốc 80 %). Tổ chức LLM (acc1 + acc3) dưới 2 USD; chi phí LLM chủ yếu đi qua
  Anthropic API và OpenAI API (ngoài AWS). Bảng đối chiếu ledger với hoá đơn: mục 2.10.

## 2. Chín mục C8b

### 2.1 CloudWatch RDS — 30 ngày

| Chỉ số | 01–30/11 | Ngưỡng / ghi chú |
|---|---|---|
| CPU (trung bình theo giờ) | min 4,6 / avg 5,6 / p95 7,0 / max 9,0 % | Mức nền T4g 20 %: **0 / 720 giờ** vượt (tháng 10: 0) |
| CPU (max theo giờ) | avg 12,2 / p95 19,2 / max **87,8 %** | Alarm > 80 % trong 3 × 5′: không bật. Ba đỉnh: 17/11 06:00Z (87,8), 25/11 17:00Z (86,3), 25/11 12:00Z (76,6) |
| `CPUSurplusCreditsCharged` | 0 | Trigger > ~10 USD/tháng: không |
| `CPUCreditBalance` (min) | 574,4 / 576 | Gần như luôn đầy |
| `FreeableMemory` (min theo giờ) | min **178 MB** / avg 482 / p95 573 MB | Không có alarm (xem trên). Trigger C3 "< 300 MB > 1 h/ngày × 3 ngày/tuần": tuần 47 có 2 ngày (17/11: 2 h, 18/11: 3 h), tuần 48 có 1 ngày (24/11: 4 h), 30/11: 4 h. **Chưa bật**, nhưng là chỉ số gần ngưỡng nhất |
| `SwapUsage` max | 31 MB | Tháng 10 (trước resize) 271 MB |
| `DatabaseConnections` | max 38 (24/11), p95 cửa sổ 16,0, p99 21,3 | `max_connections` 181; alarm > 108: không bật |
| `FreeStorageSpace` | 15,51 → 14,70 GB (min 14,67) | Alarm < 10 GB; một lần giảm 0,34 GB lúc 09/11 17:00Z |
| Tăng lưu trữ | 0,027 GB/ngày | 7 ngày: 0,019 GB/ngày. Trigger > 1 GB/ngày: không |
| Read / Write IOPS | đọc avg 1,6 (max 590); ghi avg 4,9 (max 276) | gp3 nền 3000 |
| Độ trễ đọc / ghi | đọc avg 0,39 ms, p95 cửa sổ 1,6 ms, max 78 ms; ghi avg 0,85 ms, p95 3,4 ms, max **1.017 ms** (05/11 03:00Z, một lần) | Không có alarm (C4.1 muốn > 20 ms / 15′) |
| `DiskQueueDepth` max | 2,13 | Không có alarm (C4.1: > 10) |
| `MaximumUsedTransactionIDs` | 5,32 triệu | Mức báo 1 tỷ; tháng 10: 2,51 triệu |

Performance Insights (24–30/11): `db.load.avg` trung bình 0,015, p95 0,033, max 0,084 (2 vCPU). Chờ chủ yếu là CPU
(0,011), rồi `Client:ClientRead` (0,002), `IO:WALSync` (0,001). Theo login: `crm_app` 0,005, `cis_app` 0,004,
`tripplanner` 0,002, `aa_app_user` 0,002, `booking` 0,001. Theo `application_name`: `crm-api` 0,005 (lớn nhất tuần),
`cis-api` 0,002, `cis-tenant` 0,002, `aa-tripplanner-dev-browse` 0,001 (đỉnh 0,073). Phiên không có
`application_name` (C1.1a): "Unknown" 0,001 (tháng 10 cũng có; nguồn cụ thể ⏳ chờ probe `[conn_app]`).

### 2.2 `pg_stat_statements` / SLI C1.2

⏳ Chờ probe `aa838_capacity_probe.py` (DB Migrate run-script). Tuần đo gần nhất là W46 (08/11,
[S273](../2026-11-09-S273-c43-w46/README.md)): không SLI nào trượt, 0 câu lệnh mean > 200 ms, `pg_stat_statements` đã
`dealloc` 9.122 lần với `max = 10000` (số cộng dồn chỉ phủ một khoảng ngắn). Từ W47 tới W49 **chưa có check C4.3 hằng
tuần** nào được lưu (3 tuần bị bỏ lỡ).

| SLI C1.2 | Mục tiêu Dev | Đo được | Kết quả |
|---|---|---|---|
| CIS tenant reads p95 | < 150 ms | ⏳ | |
| CIS admin list / cost pages p95 | < 1 s | ⏳ | |
| CIS job claim mean | < 20 ms | ⏳ | |
| TripPlanner browse (`catalog.v_*`) p95 | < 300 ms | ⏳ | |
| TripPlanner assembly + outbox p95 | < 500 ms | ⏳ | |
| Booking API p95 | < 100 ms | ⏳ | |
| Connection saturation p95 | < 60 % `max_connections`, mỗi role < 80 % giới hạn | p95 16 / 181 = 8,9 % | Đạt (theo role: ⏳ probe `[conn_role]`) |

### 2.3 Bảng và index

⏳ Chờ probe (`[database]`, `[schema]`, `[table_size]`, `[bloat]`, `[unused_index]`). Số gần nhất: DB 1.629,6 MB ngày
08/11 (W46), `shared.llm_call_log` khoảng 539,5 nghìn dòng / 319 MB theo bản dump schema 30/11.

### 2.4 Ledger so với retention (C5.4 / DM-7)

⏳ Chờ probe (`[ledger]`, `[retention]`). Cần xem: `shared.llm_call_log` (S265 dự báo qua 1 triệu dòng trong khoảng
25/11–30/12; dump 30/11 cho thấy khoảng 540 nghìn, nên mốc này lùi xa), `shared.decision_log`, `shared.tenant_api_usage`
(cửa sổ 90 ngày đầu tiên chạm ngày 15/12), retention `shared.job` còn dry run hay đã live.

### 2.5 Lambda (TripPlanner)

| Function | Reserved | Invocations | Throttles | Errors | Concurrency max | Duration p95 (max theo giờ) |
|---|---:|---:|---:|---:|---:|---:|
| `aa-tripplanner-dev-browse` | 15 | 14.534 | **101** | 4 | **15** | 3.027 ms |
| `aa-tripplanner-dev-assembly` | 5 | 152.173 | 0 | 0 | 3 | 2.052 ms |
| `aa-tripplanner-dev-jobs` | 1 | 5.086 | 0 | 0 | 1 | 4.271 ms |

`browse` chạm trần 15 và bị throttle theo từng đợt: 17/11 06:00Z (46), 25/11 12:00Z (33), và 4 lần mỗi lần ở 17, 19,
20, 21, 24/11, cùng 2 lần lúc 30/11 17:00Z. Hai đợt lớn trùng hai đỉnh CPU RDS (87,8 % và 76,6 %). Tháng 10 cũng có 99
throttle. Nguồn traffic của các đợt (bot, E2E, visual test hay người dùng thử) **chưa rõ**; với Dev, throttle là cơ chế
bảo vệ DB đúng thiết kế (C2.2 tính `browse` = 15 kết nối).

### 2.6 Job tồn đọng và thời gian chạy

⏳ Chờ probe (`[job_cis]`, `[job_cis_kind_30d]`). Lưu ý: probe chỉ đo `shared.job`; `booking.job` và `crm.job` chỉ
thấy số dòng (`[ledger]`). Custom metric `AA/Jobs/*` (OldestQueuedAgeSeconds) đã bị bỏ trong đợt cắt S263, nên không
còn chuỗi CloudWatch 30 ngày cho tuổi hàng đợi. Tháng 11 có alarm `aa-booking-dev-worker-silent` bật 1 lần,
`aa-tripplanner-dev-jobs-not-run` 1 lần (lịch sử alarm).

### 2.7 Ngân sách kết nối C2.2 từ Terraform live

`python3 db/check_connection_budget.py` (AA-CIS-Infra main 23f43a6f):

| Pool | Role | max_size × process | Worst case |
|---|---|---|---:|
| cis-api | `cis_app` | 10 × 3 | 30 |
| cis-tenant | `aa_app_user` | 2 × 3 | 6 |
| cis-worker | `cis_app` | 10 × 3 | 30 |
| tp-browse / tp-assembly / tp-jobs | `tripplanner` | 1 × 15 / 1 × 5 / 1 × 1 | 21 |
| booking-api | `booking` | 5 × 2 | 10 |
| crm-api | `crm_app` | 3 × 2 | 6 |
| db-migrate / schema dump / probe | `db_migrator` | 1 × 3 | 3 |
| Dự phòng `aa_cis_admin` + `rdsadmin` / superuser | | | 15 |
| **Tổng** | | | **121 / trần 135** |

Theo role: `cis_app` 60/90, `tripplanner` 21/30, `booking` 10/15, `aa_app_user` 6/15, `crm_app` **6/6** (đúng bằng
giới hạn), `db_migrator` 3/5. `accepted_overages` rỗng (overage `cis-api` hết hạn 15/12 đã được gỡ bằng D2 S256). Khớp
bảng C2.2 trong `03-scaling.md`, không cần sửa. Đo được: đỉnh instance 38; theo role ⏳ probe.

### 2.8 Trigger C3 — đo được, bật hay không

| Dòng C3 | Trigger | Đo được | Kết quả |
|---|---|---|---|
| t4g.small → t4g.medium | CPU / credit / bộ nhớ / tổng C2.2 | CPU 0 giờ > 20 %; credit charged 0; bộ nhớ < 300 MB > 1 h tối đa 2 ngày/tuần; C2.2 121/135 | Không bật (bộ nhớ gần nhất) |
| t4g.medium → m7g.large | > 5 câu lệnh đường chính mean > 200 ms | ⏳ probe (W46: 0) | ⏳ |
| m7g → r7g | cache hit < 99 % một tuần; `FreeableMemory` < 10 % RAM | cache hit ⏳ (W46 99,31 %); bộ nhớ dưới 205 MB (10 %) trong 1 giờ ngày 30/11 | Không bật (một giờ, không phải một tuần) |
| Lưu trữ | > 80 % `max_allocated_storage`, hoặc > 1 GB/ngày một tuần | khoảng 5 % của 100 GB; 0,027 GB/ngày | Không |
| Retention | bảng log **không có** kind retention > 1 triệu dòng, hoặc trống < 10 GB trước khi có retention | ⏳ probe; trống 14,7 GB | ⏳ |
| RDS Proxy | Lambda cần > 20; `DatabaseConnections` p95 > 60 % một tuần | TP tổng 21 (browse 15 chạm trần); p95 8,9 % | Không (TP 21 > 20 chỉ vì có thêm `jobs` = 1, ghi nhận) |
| Read model catalog vật chất hoá | view `catalog.*` p95 > 500 ms | ⏳ probe (W46 ~666 ms, W45 ~4,9 s) | ⏳ |
| Read replica | đọc > 30 % CPU primary, hoặc CPU > 60 % kéo dài | CPU 5,6 % | Không |
| Partitioning | bảng > 10 triệu dòng / > 5 GB; DELETE retention > 5′; dead > 20 % | ⏳ probe (bảng lớn nhất cỡ vài trăm MB) | ⏳ |
| Tách app | DB > 200 GB; conn p95 > 70 %; Booking p95 × 2 trong wave hai lần một tháng | khoảng 1,7 GB; 8,9 % | Không |

### 2.9 Chi phí RDS so với ngân sách

RDS tháng 11: **42,12 USD** (ước tính 01–30/11; tháng 10: 30,80). Gồm `db.t4g.small` 708 giờ (30,44 USD), lưu trữ
gp3 20 GB (2,71) và backup vượt mức miễn phí (8,96 USD, 94,3 GB-tháng; đỉnh 24/11 rồi giảm sau khi xoá snapshot ngày 24–25/11;
retention backup tự động 14 ngày từ 06/11). Chi tiết: [S299 mục 4.3](../2026-11-30-S299-acc2-cost-history/README.md#43-amazon-relational-database-service-rds).
Hiện còn 10 snapshot thủ công. RDS nằm trong ngân sách app `shared` (120 USD): `shared` tháng 11 là **102,74 USD (86 %)**,
đã qua mốc 80 % như S265 dự báo (P6).

### 2.10 Chi phí tháng 11 và đối chiếu ledger LLM với hoá đơn (OC-030, OC-031)

**Theo tài khoản (ước tính, đọc 30/11 23:41 UTC):**

| Tài khoản | Tháng 10 | Tháng 11 | Ghi chú |
|---|---:|---:|---|
| acc2 (hạ tầng) | 213,87 | **269,88** | 01–30/11, 30/11 thiếu khoảng 10 giờ. Ngân sách 300: 90 %. Dự báo tháng 12 của AWS 304,25 (p80 287,54–320,95) |
| acc1 (phục vụ LLM, payer của tổ chức LLM) | 1,30 gộp, −0,61 credit, +0,07 thuế | 0,41 gộp, −0,11 credit, +0,03 thuế → **0,33** | Model Bedrock tháng 11: GPT-6 Luna 0,16, GPT-5.6 Luna 0,10, Claude Opus 5.5 0,02, GPT-6 Astra 0,01, Claude Sonnet 5.5 0,01, các model khác dưới 0,005 (tổng model 0,30). Credit chỉ phủ các dịch vụ không phải model (Cost Explorer, S3, KMS…). Ngân sách acc1 100 USD: dưới 1 % |
| acc3 (LLM dự phòng) trong tổ chức acc1 (11–30/11) | — | 0,33 gộp, −0,17 credit, +0,02 thuế → **0,18** | Claude Sonnet 4.6 0,15, Haiku 4.5 0,002 |
| acc3 trước khi vào tổ chức (01–10/11, tự trả) | — | **0,97** (chưa thuế) | Đọc ở Cost Explorer của chính acc3: 0,93 ngày 09/11. Không thấy được từ góc payer acc1 |
| acc4 (quản lý) | 0,04 | ⏳ | Đọc từ bill job lưu (`management`), ⏳ chờ script |
| LLM ngoài AWS (Anthropic API, OpenAI API, Jev/typesafe) | 268,85 (gồm Bedrock acc3) | ⏳ | Từ ledger `shared.llm_call_log`, ⏳ chờ script |

**Frontend TripPlanner (ghi chú lịch tháng 12 của OC-003).** Từ 08/11 TripPlanner web chạy trên ECS (0,5 vCPU / 1 GB,
Fargate Spot ARM) sau CloudFront, thay Vercel. Tag `tripplanner` tháng 11 (01–30/11, ước tính): **7,03 USD**, gồm ECS
3,69 (23 ngày, khoảng 0,16 USD/ngày, tức khoảng 4,8 USD cho 30 ngày), Secrets Manager 2,12, CloudFront 0,46, S3 0,36,
API Gateway 0,23, CloudWatch 0,08, ECR 0,04, Lambda 0,02, WAF 0,02. Nhịp từ 08/11 là khoảng 0,30 USD/ngày (S299 mục 5),
tức khoảng **9 USD/tháng**, dưới ngân sách app 10 USD. Rule WAF của TripPlanner web nằm trên ACL của ALB (tag `shared`,
khoảng 1 USD/tháng mỗi rule). Không còn khoản Vercel nào cho TripPlanner trên hoá đơn AWS (Vercel tính riêng, agent
không đọc được hoá đơn Vercel).

Bill mà job `aws_bill_refresh` (AA-1197) lưu cho 4 tài khoản (`infra`, `llm_serving`, `llm_fallback`, `management`):
⏳ chờ [`scripts/bills_ledger_probe.py`](scripts/bills_ledger_probe.py) (mục `bill_month`, `bill_line`, `bill_jobs`). Dữ
liệu CE tổ chức LLM: [`data/llm-org-m-account-service.csv`](data/llm-org-m-account-service.csv),
[`data/llm-org-m-account-record-type.csv`](data/llm-org-m-account-record-type.csv),
[`data/acc3-own-d-total-2026-11.csv`](data/acc3-own-d-total-2026-11.csv).

**Đối chiếu ledger với hoá đơn, tháng 11 (mục tiêu chênh ≤ 5 %):**

| Nhà cung cấp / kết nối | Ledger (USD) | Hoá đơn / nguồn phía nhà cung cấp (USD) | Chênh | Kết quả |
|---|---:|---:|---:|---|
| Bedrock acc1 | ⏳ | 0,30 (CE acc1, model, chưa thuế, ước tính) | ⏳ | ⏳ |
| Bedrock acc3 | ⏳ | 1,13 (CE acc3, 01–30/11, chưa thuế) | ⏳ | ⏳ |
| Bedrock acc2 (gồm Cohere Embed) | ⏳ | 1,36 (CE acc2: Amazon Bedrock 1,31 + Cohere 0,05; có cả Guardrail, không phải model) | ⏳ | ⏳ |
| Anthropic API | ⏳ | ⏳ `llm_cost_reconcile` nguồn `anthropic_cost_report` nếu đã cấu hình | ⏳ | ⏳ |
| OpenAI API | ⏳ | ⏳ `llm_cost_reconcile` nguồn `openai_costs` nếu đã cấu hình | ⏳ | ⏳ |
| Jev (typesafe), DataForSEO, Geoapify | ⏳ | Không có hoá đơn agent đọc được | — | Không đối chiếu được |

## 3. Rủi ro (xếp hạng)

1. **R1 — Bộ nhớ RDS không có alarm.** `FreeableMemory` xuống 178 MB (dưới 10 % RAM) trong 1 giờ ngày 30/11, 8 ngày
   có giờ dưới 300 MB; chưa có alarm nào báo. Hậu quả nếu tăng tiếp: swap và độ trễ tăng mà không ai biết trước.
2. **R2 — Ba tuần thiếu check C4.3 (W47–W49) và `pg_stat_statements` bị đẩy ra liên tục.** Số tổng không còn đủ để
   bắt câu lệnh chậm mới.
3. **R3 — `browse` TripPlanner chạm trần 15 và kéo CPU RDS lên 77–88 % trong các đợt burst.** Bảo vệ DB đúng thiết kế,
   nhưng nguồn burst chưa rõ.
4. **R4 — acc2 đã dùng 90 % ngân sách 300 USD; dự báo tháng 12 của AWS 304 USD.** Billing Transfer từ 01/12 làm Cost
   Anomaly Detection tạm im (S299 mục 8).

## 4. Danh sách quyết định (C8c) — đề xuất, chờ tech lead

| # | Đề xuất | Loại | Dòng C3 / quy tắc | Ai / cỡ / chi phí |
|---|---|---|---|---|
| D1 | Thêm lại một alarm `FreeableMemory < 200 MiB` trong 3 × 5′ cho RDS (alarm thứ 4 của RDS) | tune | C4.1, R1 | Infra PR nhỏ; khoảng 0,10 USD/tháng |
| D2 | Không resize: giữ `db.t4g.small`; đọc lại bộ nhớ ở rà soát tháng 12 | no action | t4g.small → medium | 0 |
| D3 | Chạy lại check C4.3 hằng tuần (W49 bằng probe của bản này); cân nhắc nâng `pg_stat_statements.max` lên 20.000 trong một lần reboot có chủ đích (đề xuất từ W46) | tune / investigate | C4.3 | 0; reboot khoảng 1–2′ |
| D4 | Tìm nguồn các đợt burst `browse` (log Lambda / API Gateway access log theo route, 17/11 06:00Z và 25/11 12:00Z) trước khi đổi reserved concurrency | investigate | RDS Proxy (chưa) | 0 |
| D5 | Ngân sách: `identity` 10,09 / 10 (101 %, gần hết là WAF Cognito 8,87), `shared` 86 %; đề xuất dời trong tổng 300 (ví dụ cis 90 → 80, identity 10 → 12, shared 120 → 128) như P6 của S265 | tune | FIN-02 | 0 |
| D6 | ⏳ (sau khi có probe và ledger) | | | |

Đòn bẩy rẻ trước (C3b): câu lệnh / index → retention → ngân sách pool → read model → resize → proxy → replica → tách.
Không tạo issue Linear khi chưa hỏi tech lead.

## 5. Check hằng tuần của tuần này (C4.3)

⏳ Chờ probe: "C4.3 tuần W49" sẽ ghi top câu lệnh theo role, câu lệnh mean > 200 ms, từng SLI C1.2 đạt hay trượt,
lock và transaction dài.

## 6. Cách làm lại / việc cho phiên điều phối

- CloudWatch (đã chạy, chỉ đọc):
  `python3 scripts/gen_cw_queries.py` rồi
  `aws cloudwatch get-metric-data --cli-input-json file://q1.json --profile aa365-admin --region us-west-1 --output json > out1.json`
  (tương tự `q2.json`), rồi `python3 scripts/analyze_cw.py`.
- Performance Insights: `aws pi get-resource-metrics --service-type RDS --identifier <DbiResourceId> ...` (một lệnh, 7 ngày,
  nhóm theo `db.wait_event`, `db.user`, `db.application`); ID tài nguyên không ghi vào repo.
- Cost Explorer: `python3 scripts/fetch_ce_s300.py <raw dir>` (14 request), rồi
  `docs/audits/2026-11-30-S299-acc2-cost-history/scripts/extend_to_30_11.py`.
- Probe DB (phiên điều phối): DB Migrate `mode=run-script`, `script=db/scripts/aa838_capacity_probe.py` (READ_ONLY);
  ECS exec `scripts/bills_ledger_probe.py` trên `aa-cis-dev-api`.

## 7. Phụ lục — dữ liệu

- [`data/cloudwatch-summary-2026-11.txt`](data/cloudwatch-summary-2026-11.txt), [`data/pi-7d-2026-11-24-30.txt`](data/pi-7d-2026-11-24-30.txt),
  [`data/connection-budget-2026-12-01.txt`](data/connection-budget-2026-12-01.txt), ba file CSV của tổ chức LLM và acc3.
- ⏳ `data/probe-2026-12-01.txt`, `data/bills-ledger-2026-12-01.txt`.
- Đã kiểm trước khi commit: không có dãy 12 chữ số, không ARN, không ID tài nguyên trong thư mục này.
