---
id: OPS-08-s300-capacity-review-2026-11
title: Capacity and cost review 2026-11
description: "November 2026 C8 review: wide RDS and ECS headroom, only the catalog read-model trigger fires; about 335 USD in total; Bedrock ledger matches the bills within 1 %, Anthropic and OpenAI not yet reconcilable."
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
> Bản **sơ bộ** của tháng 11. Cost Explorer đọc **30/11 23:41 UTC**, lúc ngày 30/11 mới có khoảng 14 giờ dữ liệu, nên mọi
> số AWS tháng 11 là **ước tính**. Bill lưu trong DB do job `aws_bill_refresh` (AA-1197) lấy lúc 30/11 02:40 UTC (tới
> khoảng 29/11). Số chốt: đọc lại sau 03/12, và bill của acc2 phải được lưu trước khi acc2 vào org mới (OC-033, 02/12).
> Mọi số là môi trường **Dev**, chưa có khách thật: dùng để xem xu hướng.

Ngày: 01/12/2026 (S300, lane lc8). Tác nhân: Claude Code (subagent; phần đọc DB do phiên điều phối chạy). Chi phí của bản
này: 14 request Cost Explorer (0,14 USD), 2 lệnh CloudWatch `GetMetricData` (82 metric, dưới 0,01 USD), 1 lệnh Performance
Insights (miễn phí ở mức 7 ngày), 1 DB Migrate run-script và 2 lần ECS exec chỉ đọc. Không gọi LLM.

Cửa sổ: **01/11 00:00 → 01/12 00:00 UTC (30 ngày)**. Bản trước: dung lượng
[S255, 28/10](../2026-10-28-S255-aa838-capacity/README.md), chi phí tháng 10
[S265](../2026-11-03-S265-capacity-review/README.md). Lịch sử chi phí acc2 chi tiết:
[S299](../2026-11-30-S299-acc2-cost-history/README.md) (S300 thêm 29–30/11 ở mục 0 của báo cáo đó). Check C4.3 tuần
gần nhất: [W49, S299](../2026-11-30-S299-session/c43-w49/README.md) (probe 29/11 23:49Z).

Nguồn:

- CloudWatch: [`scripts/gen_cw_queries.py`](scripts/gen_cw_queries.py), [`scripts/analyze_cw.py`](scripts/analyze_cw.py),
  kết quả [`data/cloudwatch-summary-2026-11.txt`](data/cloudwatch-summary-2026-11.txt).
- Performance Insights 7 ngày: [`data/pi-7d-2026-11-24-30.txt`](data/pi-7d-2026-11-24-30.txt).
- AA-CIS-Infra `db/check_connection_budget.py` (main 23f43a6f): [`data/connection-budget-2026-12-01.txt`](data/connection-budget-2026-12-01.txt).
- Probe DB `aa838_capacity_probe.py` (DB Migrate run-script, run 46540040691, login master, chỉ đọc, khoảng 30/11 23:50Z):
  [`data/probe-2026-11-30.txt`](data/probe-2026-11-30.txt).
- Bill và ledger: [`scripts/bills_ledger_probe.py`](scripts/bills_ledger_probe.py) (ECS exec `cis_app`, 30/11 23:49Z):
  [`data/bills-ledger-2026-11-30.txt`](data/bills-ledger-2026-11-30.txt).
- Cost Explorer: [`scripts/fetch_ce_s300.py`](scripts/fetch_ce_s300.py) (acc2, tổ chức LLM, acc3).
- `tools/finops/collect_month.py` PART=cis (không REFRESH, 30/11 23:52Z): bundle ra tháng 08–10 (lúc chạy, tháng UTC hiện
  tại vẫn là tháng 11, nên các tháng mặc định là 08–10 chứ không phải 10–11). Tháng 11 vì vậy lấy từ hai script trên; bundle
  không lưu lại vì không thêm gì so với bundle của S265.

## 1. Tóm tắt

- **Instance RDS (`db.t4g.small`, 2 vCPU, 2 GiB):** CPU trung bình 5,6 %, **0 giờ** trên mức nền 20 % của T4g. Đỉnh theo
  giờ 87,8 % (17/11 06:00 UTC) trùng lúc Lambda `browse` của TripPlanner bị throttle. Không bị tính credit thặng dư.
  DB load (PI, 7 ngày) trung bình 0,015 trên 2 vCPU. Kết nối cao nhất 38 / 181 (p95 16). Cache hit 99,72 %. Bộ nhớ trống
  thấp nhất 178 MB (30/11 05:00 UTC); 8 ngày có giờ dưới 300 MB nhưng chưa tuần nào đủ "3 ngày, mỗi ngày trên 1 giờ".
  **Không trigger resize nào bật.**
- **Lưu trữ:** DB 2.405 MB; ổ còn trống 14,70 / 20 GB; tăng **0,027 GB/ngày** (30 ngày) và 0,019 (7 ngày). Bước tăng lớn
  nhất là 0,34 GB ngày 09/11 (nạp `acp_contract.atom_embedding`, 456 MB). Alarm `FreeStorageSpace < 10 GB` còn khoảng 170
  ngày ở nhịp này; autoscale lưu trữ tới 100 GB.
- **Ledger và retention:** không bảng log nào gần 1 triệu dòng (`shared.decision_log` 670 nghìn, `shared.llm_call_log`
  506 nghìn, chỉ 1.646 dòng mới trong 7 ngày). Chưa dòng nào quá cửa sổ retention trừ `shared.job` (job retention chạy
  live). Mốc gần nhất: `shared.tenant_api_usage` có dòng đầu tiên quá 90 ngày từ **15/12**, lúc đó retention của nó vẫn
  đang `dry_run`.
- **Ngân sách kết nối C2.2:** worst case **121 / 135**, không còn overage; khớp bảng C2.2 trong `03-scaling.md`.
- **SLI C1.2:** đạt, trừ hai đọc của TripPlanner browse (p95 khoảng 392 ms và 942 ms, mục tiêu 300 ms). W49 ghi lần trượt
  đầu tiên; W50 quyết. Trigger C3 "read model catalog vật chất hoá" vẫn bật như các tháng trước (`catalog.v_tour_place`
  p95 khoảng 663 ms).
- **Giám sát:** RDS còn 3 alarm (CPU, kết nối, lưu trữ). Alarm `FreeableMemory` và độ trễ đã bị bỏ trên Dev có chủ đích
  (`03-scaling.md` C4.1, "never fired; the C4.3 weekly review covers them"); tháng này bộ nhớ là chỉ số gần ngưỡng nhất
  (quyết định D1).
- **Chi phí tháng 11 (ước tính):** khoảng **335 USD**: acc2 269,88 (90 % ngân sách 300), AI qua gateway ngoài acc2 52,91,
  DataForSEO 11,19, tài khoản quản lý 1,19. Tháng 10 là 482,77 (không tính DataForSEO). Tiền mặt thật thấp hơn khoảng
  41 USD vì Anthropic API trả bằng credit startup.
- **Đối chiếu ledger với hoá đơn (OC-030):** Bedrock khớp trong 1 % trên cả ba tài khoản. Anthropic API (40,83 USD) và
  OpenAI API (8,37) **chưa đối chiếu được**: job đối chiếu hằng đêm chưa được cấu hình cho hai nhà cung cấp này, và agent
  không vào được console của họ.

## 2. Chín mục C8b

### 2.1 CloudWatch RDS — 30 ngày

| Chỉ số | 01–30/11 | Ngưỡng / ghi chú |
|---|---|---|
| CPU (trung bình theo giờ) | min 4,6 / avg 5,6 / p95 7,0 / max 9,0 % | Mức nền T4g 20 %: **0 / 720 giờ** vượt (tháng 10: 0) |
| CPU (max theo giờ) | avg 12,2 / p95 19,2 / max **87,8 %** | Alarm > 80 % trong 3 × 5′: không bật. Ba đỉnh: 17/11 06:00Z (87,8), 25/11 17:00Z (86,3), 25/11 12:00Z (76,6) |
| `CPUSurplusCreditsCharged` | 0 | Trigger > ~10 USD/tháng: không |
| `CPUCreditBalance` (min) | 574,4 / 576 | Gần như luôn đầy |
| `FreeableMemory` (min theo giờ) | min **178 MB** / avg 482 / p95 573 MB | Không có alarm trên Dev (C4.1). Trigger C3 "< 300 MB > 1 h/ngày × 3 ngày/tuần": tuần 47 có 2 ngày (17/11: 2 h, 18/11: 3 h), tuần 48 có 1 ngày (24/11: 4 h), 30/11: 4 h. **Chưa bật**, nhưng là chỉ số gần ngưỡng nhất |
| `SwapUsage` max | 31 MB | Tháng 10 (trước resize) 271 MB |
| `DatabaseConnections` | max 38 (24/11), p95 cửa sổ 16,0, p99 21,3 | `max_connections` 181; alarm > 108: không bật |
| `FreeStorageSpace` | 15,51 → 14,70 GB (min 14,67) | Alarm < 10 GB; một lần giảm 0,34 GB lúc 09/11 17:00Z |
| Tăng lưu trữ | 0,027 GB/ngày | 7 ngày: 0,019 GB/ngày. Trigger > 1 GB/ngày: không |
| Read / Write IOPS | đọc avg 1,6 (max 590); ghi avg 4,9 (max 276) | gp3 nền 3000 |
| Độ trễ đọc / ghi | đọc avg 0,39 ms, p95 cửa sổ 1,6 ms, max 78 ms; ghi avg 0,85 ms, p95 3,4 ms, max **1.017 ms** (05/11 03:00Z, một lần) | Không có alarm trên Dev (C4.1) |
| `DiskQueueDepth` max | 2,13 | Không có alarm trên Dev (C4.1) |
| `MaximumUsedTransactionIDs` | 5,32 triệu | Mức báo 1 tỷ; tháng 10: 2,51 triệu |

Performance Insights (24–30/11): `db.load.avg` trung bình 0,015, p95 0,033, max 0,084 (2 vCPU). Chờ chủ yếu là CPU
(0,011), rồi `Client:ClientRead` (0,002), `IO:WALSync` (0,001). Theo login: `crm_app` 0,005, `cis_app` 0,004,
`tripplanner` 0,002, `aa_app_user` 0,002, `booking` 0,001. Theo `application_name`: `crm-api` 0,005 (lớn nhất tuần),
`cis-api` 0,002, `cis-tenant` 0,002, `aa-tripplanner-dev-browse` 0,001 (đỉnh 0,073). Phiên không có `application_name`
(C1.1a): chỉ của `rdsadmin` (công cụ của RDS), không phải app nào.

### 2.2 `pg_stat_statements` / SLI C1.2

Probe 30/11 khoảng 23:50Z, chỉ khoảng 24 giờ sau probe W49 nên các nhận xét chi tiết theo câu lệnh xem ở
[W49](../2026-11-30-S299-session/c43-w49/README.md). `pg_stat_statements`: 9.876 / 10.000 câu lệnh, `dealloc` 44.802
(W49: 44.695, tức khoảng 4–5 lần mỗi giờ, so với khoảng 94 lần mỗi giờ ở W48). Số cộng dồn tính từ `stats_reset` 07/10.

Phần thời gian thực thi theo role (cộng dồn): `crm_app` 33,2 % (158,8 triệu lần gọi, mean 0,03 ms), `aa_app_user` 32,4 %
(mean 2,79 ms), `rdsadmin` 13,3 %, `cis_app` 10,2 %, `booking` 5,4 %, `tripplanner` 5,1 %.

Câu lệnh có `calls ≥ 20` và mean > 200 ms: **2** (W49: 4; trigger C3 bật khi > 5):

- `aa_app_user` (pool `cis-tenant`), `SELECT ... FROM catalog.v_tour_place ...`: 14.772 lần gọi, mean 201,8 ms, p95 khoảng
  663 ms, tổng 2.981 s: **câu lệnh tốn nhiều thời gian DB nhất** (khoảng 22 % tổng thời gian), và cũng là nguồn
  temp file chính của role này.
- `cis_app`, tổng chi Jev theo provider trên `shared.llm_call_log` (`JEV_SPEND_SQL`, W49 finding 3): 318 lần gọi, mean
  302,5 ms, p95 khoảng 605 ms. Trong mục tiêu admin (< 1 s).

| SLI C1.2 | Mục tiêu Dev | Đo được (30/11) | Kết quả |
|---|---|---|---|
| CIS tenant reads p95 | < 150 ms | Mean 2,2 ms trên 131.604 lần gọi; p95 xấu nhất của nhóm khoảng 440 ms là phép đo của script AA-1179 bằng login master, không phải traffic tenant (W49 finding 1) | Đạt |
| CIS admin list / cost pages p95 | < 1 s | Xấu nhất khoảng 849 ms (`llm_call_log` aggregates) | Đạt |
| CIS job claim mean | < 20 ms | 0,4 ms (774.625 lần gọi) | Đạt |
| TripPlanner browse (`catalog.v_*`) p95 | < 300 ms | Đọc tour theo slug (`tripplanner`, 1.965 lần gọi) mean 197 ms, p95 khoảng 392 ms; đọc địa điểm theo nước p95 khoảng 942 ms (W49 finding 2) | **Trượt** (trượt lại, cùng tuần với W49; W49 coi đây là lần trượt đầu vì W48 chưa thấy hai câu này). Hướng sửa: W49 finding 2 |
| TripPlanner assembly + outbox p95 | < 500 ms | outbox p95 khoảng 0,2 ms | Đạt |
| Booking API p95 | < 100 ms | Trip case p95 khoảng 1,7 ms; đọc bảng giá đại lý mean 82–92 ms, p95 109–116 ms (sát ngưỡng, W49 finding 6) | Đạt (theo trip case) |
| Connection saturation p95 | < 60 % `max_connections`, mỗi role < 80 % giới hạn | p95 16 / 181 = 8,9 %; lúc probe `crm_app` 2/6 (33 %), các role khác ≤ 13 % | Đạt |

Lock chờ 0, phiên bị chặn 0, deadlock 0, transaction > 60 s 0.

### 2.3 Bảng và index

DB `aa_cis_dev` **2.405 MB** (W46 08/11: 1.630; W49: khoảng 2.380). Theo schema: `shared` 1.108 MB, `acp_contract` 674,
`geo` 357, `crm` 101, `acp_shared` 61, `silver_aa_internal` 31, `booking` 21, `tripplanner` 9, `gold_aa_internal` 9.

| Bảng | ~dòng | Kích thước | Ghi chú |
|---|---:|---:|---|
| `shared.decision_log` | 670 nghìn | 591 MB (index 361) | 0 dòng mới trong 7 ngày |
| `acp_contract.atom_embedding` | 28,7 nghìn | 456 MB (toast 227, index 226) | Nạp khoảng 09/11, khớp bước giảm 0,34 GB của ổ đĩa |
| `shared.llm_call_log` | 506 nghìn | 319 MB | 152,9 nghìn dòng trong 30 ngày |
| `geo.tour_place` | 13,4 nghìn | 221 MB (toast 115) | 7 % dead |
| `acp_contract.atom_ranking` | 88,7 nghìn | 67 MB | 16 triệu insert/update/delete cộng dồn, autovacuum 896 lần |
| `shared.tenant_api_usage` | 246 nghìn | 59 MB | |
| `geo.tour_leg`, `geo.tour_junction` | 76 / 163 nghìn | 59 / 53 MB | |

Bloat (dead > 20 % và ≥ 1.000 dead): 0 bảng. Index chưa dùng lần nào (C5.2d): 193 index, tổng 8,8 MB, lớn nhất 2,9 MB;
chỉ xoá sau 30 ngày ở 0 lần quét, không đáng làm ở cỡ này. Cache hit 99,72 % (cộng dồn từ 28/10). Temp file 9.041 file,
54,6 GB cộng dồn từ 28/10, phần lớn từ truy vấn theo dõi của `rdsadmin`, phần còn lại từ `catalog.v_tour_place`.

### 2.4 Ledger so với retention (C5.4 / DM-7)

| Ledger | Dòng | Dòng 30 ngày / 7 ngày | Cũ nhất | Cửa sổ | Chế độ retention, lần chạy gần nhất |
|---|---:|---|---|---|---|
| `shared.llm_call_log` | 505.744 | 152.912 / 1.646 | 17/09 | 180 ngày | `dry_run`, 30/11 21:00Z, 0 ứng viên |
| `shared.decision_log` | 669.765 | 236.422 / 0 | 29/09 | 180 ngày | `dry_run`, 0 ứng viên |
| `shared.tenant_api_usage` | 246.458 | 83.674 / 26.079 | 16/09 | 90 ngày | `dry_run`, 0 ứng viên; **dòng đầu tiên quá cửa sổ ngày 15/12** |
| `shared.job` | 11.345 | 10.854 / 4.481 | 01/10 | 30 ngày (lỗi 90) | **live**, xoá 74 / 74 |
| `booking.job` | 14.060 | | | 30 ngày | Retention của Booking (không đo trong probe) |
| `crm.job` | 20.568 | | | 30 ngày | CRM tự xoá trong worker |

Kind retention đang chạy live: `cost_explorer_snapshot`, `job`, `ops_event`, `ops_external_check`, `ops_sample`.
Dự báo: với nhịp tháng 11 (khoảng 150 nghìn dòng/tháng, nhưng chỉ 1,6 nghìn trong tuần cuối), `llm_call_log` qua 1 triệu
dòng sớm nhất khoảng tháng 3/2027; dòng đầu tiên của nó quá 180 ngày ngày 16/03/2027. `decision_log` dừng ghi từ cuối
tháng 11. Không trigger retention nào bật.

### 2.5 Lambda (TripPlanner)

| Function | Reserved | Invocations | Throttles | Errors | Concurrency max | Duration p95 (max theo giờ) |
|---|---:|---:|---:|---:|---:|---:|
| `aa-tripplanner-dev-browse` | 15 | 14.534 | **101** | 4 | **15** | 3.027 ms |
| `aa-tripplanner-dev-assembly` | 5 | 152.173 | 0 | 0 | 3 | 2.052 ms |
| `aa-tripplanner-dev-jobs` | 1 | 5.086 | 0 | 0 | 1 | 4.271 ms |

`browse` chạm trần 15 và bị throttle theo từng đợt: 17/11 06:00Z (46), 25/11 12:00Z (33), và 4 lần mỗi lần ở 17, 19,
20, 21, 24/11, cùng 2 lần lúc 30/11 17:00Z. Hai đợt lớn trùng hai đỉnh CPU RDS (87,8 % và 76,6 %). Tháng 10 cũng có 99
throttle. Lời giải thích hợp lý nhất: mỗi lần gọi `browse` chạy một trong hai câu lệnh nặng của W49 finding 2 (khoảng
15.000 buffer cho một tour, khoảng 38.000 buffer cho một trang nước), nên 15 lần gọi song song đủ đẩy CPU của DB lên cao.
Nguồn traffic của các đợt (bot, E2E, visual test hay người dùng thử) **chưa rõ**. Với Dev, throttle là cơ chế bảo vệ DB
đúng thiết kế.

### 2.6 Job tồn đọng và thời gian chạy

Lúc probe, `shared.job` không còn job queued hay running (11.316 succeeded, 22 failed, 7 cancelled trong bảng). Trong 30
ngày, kind chạy lâu nhất: `t7_slate` p50 8,2 s / p95 761,5 s, `a3_atomize` 94 / 216 s, `t9_write` 129 / 209 s (1 lỗi),
`s1_rewrite` 130 / 196 s, `t2_rewrite` 41 / 160 s; `t8_angles` có 4 lỗi trên 112 lần. Các kind định kỳ (route watch, AI
usage rollup, ops sample, external check, `llm_cost_reconcile`) đều dưới 3,5 s ở p95. Probe không đo `booking.job` và
`crm.job` theo kind. Custom metric `AA/Jobs/*` đã bị bỏ trong đợt cắt alarm S263, nên không còn chuỗi CloudWatch 30 ngày
cho tuổi hàng đợi. Trong tháng 11, alarm `aa-booking-dev-worker-silent` và `aa-tripplanner-dev-jobs-not-run` mỗi cái bật
1 lần.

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

Theo role: `cis_app` 60/90, `tripplanner` 21/30, `booking` 10/15, `aa_app_user` 6/15, `crm_app` **6/6** (đúng bằng giới
hạn), `db_migrator` 3/5. `accepted_overages` rỗng. Khớp bảng C2.2 trong `03-scaling.md`, không cần sửa. Đo được: đỉnh
instance 38; lúc probe 21 phiên client.

### 2.8 Trigger C3 — đo được, bật hay không

| Dòng C3 | Trigger | Đo được | Kết quả |
|---|---|---|---|
| t4g.small → t4g.medium | CPU / credit / bộ nhớ / tổng C2.2 | CPU 0 giờ > 20 %; credit charged 0; bộ nhớ < 300 MB > 1 h tối đa 2 ngày/tuần; C2.2 121/135 | Không bật (bộ nhớ gần nhất) |
| t4g.medium → m7g.large | > 5 câu lệnh đường chính mean > 200 ms | 2 | Không |
| m7g → r7g | cache hit < 99 % một tuần; `FreeableMemory` < 10 % RAM | cache hit 99,72 %; bộ nhớ dưới 205 MB (10 %) trong 1 giờ ngày 30/11 | Không (một giờ, không phải kéo dài) |
| Lưu trữ | > 80 % `max_allocated_storage`, hoặc > 1 GB/ngày một tuần | khoảng 5 % của 100 GB; 0,027 GB/ngày | Không |
| Retention | bảng log **không có** kind retention > 1 triệu dòng, hoặc trống < 10 GB trước khi có retention | bảng lớn nhất 670 nghìn dòng, mọi ledger đã có kind; trống 14,7 GB | Không |
| RDS Proxy | Lambda cần > 20; `DatabaseConnections` p95 > 60 % một tuần | TP tổng 21 (do có thêm `jobs` = 1); p95 8,9 % | Không (ghi nhận 21 > 20) |
| Read model catalog vật chất hoá | view `catalog.*` p95 > 500 ms | `catalog.v_tour_place` p95 khoảng 663 ms (`aa_app_user`), đọc địa điểm theo nước của TripPlanner khoảng 942 ms | **Bật** (như S255 D12 và các tuần trước) |
| Read replica | đọc > 30 % CPU primary, hoặc CPU > 60 % kéo dài | CPU 5,6 % | Không |
| Partitioning | bảng > 10 triệu dòng / > 5 GB; DELETE retention > 5′; dead > 20 % | lớn nhất 591 MB; bloat 0 | Không |
| Tách app | DB > 200 GB; conn p95 > 70 %; Booking p95 × 2 trong wave hai lần một tháng | 2,4 GB; 8,9 % | Không |

### 2.9 Chi phí RDS so với ngân sách

RDS tháng 11: **42,12 USD** (ước tính 01–30/11; tháng 10: 30,80). Gồm `db.t4g.small` 708 giờ (30,44 USD), lưu trữ gp3
20 GB (2,71) và backup vượt mức miễn phí (8,96 USD, 94,3 GB-tháng; đỉnh 24/11 rồi giảm sau khi xoá snapshot ngày
24–25/11; retention backup tự động 14 ngày từ 06/11). Chi tiết:
[S299 mục 4.3](../2026-11-30-S299-acc2-cost-history/README.md#43-amazon-relational-database-service-rds). Hiện còn 10
snapshot thủ công. RDS nằm trong ngân sách app `shared` (120 USD): `shared` tháng 11 là **102,74 USD (86 %)**, đã qua mốc
80 % như S265 dự báo (P6).

### 2.10 Chi phí tháng 11 và đối chiếu ledger với hoá đơn (OC-030, OC-031)

**Tổng theo nguồn (USD, ước tính):**

| Dòng | Tháng 10 | Tháng 11 | Ghi chú |
|---|---:|---:|---|
| acc2 (hạ tầng, mọi tag `App`) | 213,87 | **269,88** | 01–30/11, Cost Explorer 30/11 23:41Z (bill job lưu 259,82 tới khoảng 29/11). 90 % ngân sách 300. Dự báo tháng 12 của AWS 304,25 (p80 287,54–320,95) |
| AI qua gateway ngoài acc2 (`shared.llm_call_log`) | 268,85 | **52,91** | Anthropic API 40,83; OpenAI API 8,37; Jev 2,27; Bedrock acc3 1,13; Bedrock acc1 0,30 |
| DataForSEO (`shared.dfs_call_log`) | 19,30 ¹ | **11,19** | Tháng 10 chưa tính vào tổng của S265 (P8) |
| Geoapify / Overpass (`geo.geocode_call`) | 0 | 0 | Gói miễn phí: 2.261 request Geoapify tháng 11 |
| Tài khoản quản lý (acc4) | 0,04 | **1,19** | Bill job lưu: KMS 0,95, S3 0,09, Cost Explorer 0,04, thuế 0,11 |
| **Tổng** | **482,77** ¹ | **khoảng 335,17** | Cùng cách tính tháng 10 (không DataForSEO): 323,98, tức **−33 %** |

¹ Tổng tháng 10 của S265 không có DataForSEO; nếu tính thì là 502,07.

- **Tiền mặt:** Anthropic API (40,83) trả bằng credit startup của tài khoản Anthropic, nên tiền mặt khoảng 294 USD.
- **Vì sao giảm:** không còn đợt viết lại cả catalogue (tháng 10: hai đợt, Bedrock acc3 248 USD); AI tháng 11 chủ yếu là
  viết bài tenant và thử nghiệm, chi nhiều nhất 06/11 (8,27 USD Anthropic) và 10/11 (7,67). Đổi lại, acc2 tăng 56 USD
  (staff web và TripPlanner web lên ECS, WAF, secret, backup RDS; S299 mục 4).
- **Chi phí mỗi tour:** tháng 11 **không có tour nào được xuất bản hay xuất bản lại** (`published_at` trong tháng 11: 0;
  892 tour đang live), nên "USD mỗi tour xuất bản" không tính được (tháng 10: 0,34). Thay bằng USD mỗi tour live mỗi
  tháng: tag `cis` 68,74 + AI gateway 53,37 (mọi app, chặn trên) = 122,11 / 892 = **0,14 USD** (riêng AI 0,06; cả acc2
  chia cho tour live: 0,30).
- **TripPlanner frontend (ghi chú lịch tháng 12 của OC-003).** Từ 08/11 TripPlanner web chạy trên ECS (0,5 vCPU / 1 GB,
  Fargate Spot ARM) sau CloudFront, thay Vercel. Tag `tripplanner` tháng 11: **7,03 USD**, gồm ECS 3,69 (23 ngày, khoảng
  0,16 USD/ngày, tức khoảng 4,8 USD cho 30 ngày), Secrets Manager 2,12, CloudFront 0,46, S3 0,36, API Gateway 0,23,
  CloudWatch 0,08, ECR 0,04, Lambda 0,02, WAF 0,02. Nhịp từ 08/11 khoảng 0,30 USD/ngày (S299 mục 5), tức khoảng **9
  USD/tháng**, dưới ngân sách app 10 USD. Rule WAF của TripPlanner web nằm trên ACL của ALB (tag `shared`). Vercel tính
  riêng, agent không đọc được hoá đơn Vercel.

**Hoá đơn tổ chức LLM (OC-031):** đọc bằng Cost Explorer góc payer (acc1) và góc acc3, khớp với bill job lưu.

| Tài khoản | Tháng 10 | Tháng 11 | Ghi chú |
|---|---:|---:|---|
| acc1 (phục vụ LLM, payer) | 0,76 | **0,33** | Dùng 0,36 (model 0,30 + Cost Explorer 0,06), credit −0,06, thuế 0,03. Model: GPT-6 Luna 0,16, GPT-5.6 Luna 0,10, Claude Opus 5.5 0,01, GPT-6 Astra 0,01, Claude Sonnet 5.5 0,01. Credit chỉ trừ phần không phải model. Ngân sách acc1 100 USD: dưới 1 % |
| acc3 (LLM dự phòng) | 0,20 | **1,24** | Model 1,13 (Claude Haiku 4.5 0,97, phần lớn ngày 09/11, khi acc3 còn tự trả; Sonnet 4.6 0,16), Cost Explorer 0,16 trừ hết bằng credit, thuế 0,11. Từ 11/11 acc3 nằm trong tổ chức của acc1 |

**Đối chiếu ledger với hoá đơn, tháng 11 (mục tiêu chênh ≤ 5 %):**

| Nhà cung cấp / kết nối | Ledger (USD) | Hoá đơn / nguồn phía nhà cung cấp (USD) | Chênh | Kết quả |
|---|---:|---:|---:|---|
| Bedrock acc1 | 0,3019 (435 lần gọi) | 0,3027 (CE acc1, model, 30/11 23:41Z); bill job 0,3011 (30/11 02:40Z) | −0,3 % | **Đạt** |
| Bedrock acc3 | 1,1267 (932 lần gọi; 468 lần bị từ chối, 0 USD) | 1,1254 (bill job: Haiku 4.5 0,9692 + Sonnet 4.6 0,1562); CE acc3 1,1258 | +0,1 % | **Đạt**, khớp cả theo model |
| Bedrock acc2 (model) | 0,4645 (Llama 4 Maverick 0,34, Cohere Embed 0,05, Nova Lite 0,03, Kimi 0,03) | 0,4683 (CE acc2: Bedrock 1,31 trừ Guardrail 0,89, cộng Cohere 0,05) | −0,8 % | **Đạt** |
| Bedrock Guardrail (CRM scrub, acc2) | Ở sổ riêng của CRM (`crm.llm_usage_daily`), không đọc trong lane này | 0,89 | — | Chưa đối chiếu (đọc bằng `collect_month.py` PART=crm) |
| Anthropic API | 40,83 (2.235 lần gọi) | Không có: job đối chiếu báo `not_configured` (chưa có khoá admin cho Cost Report); console không vào được | — | **Không đối chiếu được** |
| OpenAI API | 8,37 (18.896 lần gọi; 240 lần shadow 0,12) | Không có: `not_configured` (chưa có khoá admin cho Costs API) | — | **Không đối chiếu được** |
| Jev (typesafe) | 2,27 (128.338 lần gọi, 123.318 tính giá ước tính) | Nhà cung cấp không có API chi phí; không có hoá đơn | — | Không đối chiếu được |
| DataForSEO | 11,19 | Không có hoá đơn; có Lambda kiểm số dư `aa-cis-dev-dfs-balance-check` (chưa dùng để đối chiếu) | — | Không đối chiếu được |

**Job đối chiếu hằng đêm `llm_cost_reconcile` (AA-1026 D6)** chạy từ 28/10 (216 dòng, lần cuối 30/11 02:04Z), nhưng số của
nó chưa dùng được cho việc chốt tháng:

- acc1 báo `no_data` cả 20 ngày (10–29/11), dù Cost Explorer có số: job chưa đọc được phần acc1.
- acc2 báo `ok` cả những ngày chênh 1.924 %, và phía nhà cung cấp gồm cả Guardrail (không phải gọi qua gateway).
- `acc2-usw2` (kết nối đã tắt) lặp lại đúng các dòng của `acc2`; `bedrock-llm-org` (kết nối đã tắt) báo `error` 29 ngày.
- acc3 ngày 09/11 báo `mismatch` (ledger 0,928, nhà cung cấp 0,0004): đọc theo góc payer trong khi acc3 lúc đó tự trả.
- Anthropic và OpenAI: `not_configured`.

So theo tháng (bảng trên) thì Bedrock khớp; các lỗi trên là lỗi của cách job đọc, không phải lỗi ledger (đề xuất D6).

## 3. Rủi ro (xếp hạng)

1. **R1 — Bộ nhớ RDS là chỉ số gần ngưỡng nhất và không có alarm trên Dev.** `FreeableMemory` xuống 178 MB (dưới 10 %
   RAM) trong 1 giờ ngày 30/11, 8 ngày có giờ dưới 300 MB. Check C4.3 hằng tuần không đọc chỉ số này (chỉ đọc
   `pg_stat_*`), nên thực tế chỉ rà soát tháng này thấy được.
2. **R2 — Đọc catalog nặng (`catalog.v_tour_place` của `cis-tenant`, đọc tour theo slug và trang nước của TripPlanner).**
   Chiếm khoảng 22 % thời gian DB, giữ trigger "read model vật chất hoá" bật, và gây các đợt CPU 77–88 % khi `browse`
   chạy đủ 15 song song.
3. **R3 — Chưa đối chiếu được 49,20 USD AI của tháng 11** (Anthropic + OpenAI, 92 % chi AI qua gateway) vì job đối
   chiếu chưa có khoá admin của hai nhà cung cấp.
4. **R4 — acc2 đã dùng 90 % ngân sách 300 USD; dự báo tháng 12 là 304 USD; ngân sách app `identity` 101 %.** Billing
   Transfer từ 01/12 làm Cost Anomaly Detection tạm im (S299 mục 8).
5. **R5 — `shared.tenant_api_usage` có dòng đầu tiên quá 90 ngày ngày 15/12** trong khi retention của nó vẫn `dry_run`.
   Không nguy hiểm về dung lượng (59 MB), nhưng khác chính sách DM-7 nếu để quá cửa sổ.

## 4. Danh sách quyết định (C8c) — đề xuất, chờ tech lead

| # | Đề xuất | Loại | Dòng C3 / quy tắc | Ai / cỡ / chi phí |
|---|---|---|---|---|
| D1 | Thêm lại **một** alarm RDS `FreeableMemory < 200 MiB` trung bình 3 × 5′, gửi vào topic cảnh báo hiện có (Infra `accounts/aa365/observability_ecosys.tf`, cạnh `rds-free-storage-low`). Phương án khác: giữ quyết định C4.1 hiện tại và thêm việc đọc `FreeableMemory` 7 ngày vào check C4.3 hằng tuần (0 USD) | tune | C4.1 (đảo một phần quyết định "Removed on Dev"), R1 | PR Infra nhỏ; **0,10 USD/tháng** (acc2 không có free tier CloudWatch, S263) |
| D2 | Không resize: giữ `db.t4g.small`; đọc lại bộ nhớ ở rà soát tháng 12 | no action | t4g.small → medium | 0 |
| D3 | Sửa hai đọc của TripPlanner browse theo W49 finding 2 (đọc tour theo khoá thay vì slug tính trong view; cache địa điểm theo nước) trước khi bàn read model vật chất hoá; W50 xác nhận | tune | Read model catalog (C3b: sửa câu lệnh trước) | TripPlanner, 1 PR; 0 USD |
| D4 | Tìm nguồn các đợt burst `browse` (log Lambda / access log API Gateway theo route, 17/11 06:00Z và 25/11 12:00Z) trước khi đổi reserved concurrency | investigate | RDS Proxy (chưa bật) | 0 |
| D5 | Ngân sách: `identity` 10,09 / 10 (101 %, gần hết là WAF Cognito 8,87), `shared` 86 %; dời trong tổng 300 (ví dụ cis 90 → 80, identity 10 → 12, shared 120 → 128) như P6 của S265 | tune | FIN-02 | 0 |
| D6 | Sửa job `llm_cost_reconcile`: đọc được acc1, bỏ Guardrail khỏi phía nhà cung cấp acc2, bỏ qua kết nối đã tắt, đọc acc3 theo góc của chính acc3 khi acc3 tự trả; và cấp khoá admin chỉ đọc cho Anthropic Cost Report / OpenAI Costs API để đối chiếu được 92 % còn lại | investigate / tune | OC-030, AA-1026 D6 | CIS 1 PR; khoá admin do tech lead tạo trong console |
| D7 | Bật live retention `tenant_api_usage` (90 ngày) trước 15/12, hoặc ghi rõ lý do giữ `dry_run` | tune | DM-7 | CIS, đổi setting; 0 |

Đòn bẩy rẻ trước (C3b): câu lệnh / index → retention → ngân sách pool → read model → resize → proxy → replica → tách.
Không tạo issue Linear khi chưa hỏi tech lead.

## 5. Check hằng tuần của tuần này (C4.3)

**C4.3 tuần W49** đã có: [S299, probe 29/11 23:49Z](../2026-11-30-S299-session/c43-w49/README.md). Probe của bản này
(khoảng 24 giờ sau) không đổi kết luận: 2 câu lệnh mean > 200 ms (W49: 4), lock và transaction dài 0, `dealloc` chỉ thêm
107. SLI: mọi mục tiêu đạt trừ TripPlanner browse (mục 2.2); theo W49 đây là lần trượt đầu, W50 quyết có báo lên tech lead
(C1.2a) hay không. Slow log > 500 ms: không đọc trong bản này.

Bằng chứng C4.3 của tháng 11 đầy đủ, nằm trong thư mục của từng phiên:

- W46: [`2026-11-09-S273-c43-w46/`](../2026-11-09-S273-c43-w46/README.md) và [`2026-11-14-S280-session/c43-w46/`](../2026-11-14-S280-session/c43-w46/README.md)
- W47: [`2026-11-16-S282-session/c43-w47/`](../2026-11-16-S282-session/c43-w47/README.md)
- W48: [`2026-11-24-S290-session/c43-w48/`](../2026-11-24-S290-session/c43-w48/README.md)
- W49: [`2026-11-30-S299-session/c43-w49/`](../2026-11-30-S299-session/c43-w49/README.md)

Glob bằng chứng của lịch (`OC-001`, `docs/audits/**/*c43-w*`) khớp cả bốn. Bản nháp đầu của lane này chỉ tìm
`docs/audits/*c43*` ở cấp trên cùng nên tưởng thiếu W47–W49; đó là lỗi tìm kiếm, không phải thiếu bằng chứng.

## 6. Cách làm lại / việc cho phiên điều phối

- CloudWatch (chỉ đọc): `python3 scripts/gen_cw_queries.py`, rồi
  `aws cloudwatch get-metric-data --cli-input-json file://q1.json --profile aa365-admin --region us-west-1 --output json > out1.json`
  (tương tự `q2.json` ra `out2.json`), rồi `python3 scripts/analyze_cw.py`.
- Performance Insights: `aws pi get-resource-metrics --service-type RDS --identifier <DbiResourceId> ...` (một lệnh, 7 ngày,
  nhóm theo `db.wait_event`, `db.user`, `db.application`); ID tài nguyên không ghi vào repo.
- Cost Explorer: `python3 scripts/fetch_ce_s300.py <raw dir>` (13 request), một lệnh acc3 theo ngày, rồi
  `docs/audits/2026-11-30-S299-acc2-cost-history/scripts/extend_to_30_11.py`.
- Probe DB: DB Migrate `mode=run-script`, `script=db/scripts/aa838_capacity_probe.py` (READ_ONLY); ECS exec
  `scripts/bills_ledger_probe.py` trên `aa-cis-dev-api`.
- `collect_month.py`: chạy sau 00:00Z ngày 01 của tháng sau, hoặc truyền `MONTHS` rõ ràng, để bundle có tháng cần báo cáo.

## 7. Phụ lục — dữ liệu

- [`data/cloudwatch-summary-2026-11.txt`](data/cloudwatch-summary-2026-11.txt), [`data/pi-7d-2026-11-24-30.txt`](data/pi-7d-2026-11-24-30.txt),
  [`data/connection-budget-2026-12-01.txt`](data/connection-budget-2026-12-01.txt).
- [`data/probe-2026-11-30.txt`](data/probe-2026-11-30.txt): các dòng `PROBE` của run 46540040691.
- [`data/bills-ledger-2026-11-30.txt`](data/bills-ledger-2026-11-30.txt): các dòng `LC8` (bill 4 tài khoản, ledger theo
  provider / model / ngày, `llm_cost_reconcile`, DataForSEO, geocoder, số tour).
- [`data/llm-org-m-account-service.csv`](data/llm-org-m-account-service.csv),
  [`data/llm-org-m-account-record-type.csv`](data/llm-org-m-account-record-type.csv),
  [`data/acc3-own-d-total-2026-11.csv`](data/acc3-own-d-total-2026-11.csv).
- Đã kiểm trước khi commit: không có dãy 12 chữ số, không ARN, không ID tài nguyên trong thư mục này.
