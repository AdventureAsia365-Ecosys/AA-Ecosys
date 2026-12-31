---
id: OPS-08-s329-capacity-review-2026-12
title: Capacity and cost review 2026-12
description: "December 2026 C8 review: the RDS memory trigger fired in four of five weeks, the CRM cohort report grew to its 5 s timeout, acc2 spend heads for about 287 of 300 USD."
type: report
status: draft
owner: nghiep
audience: [engineer, devops, cto, agent]
applies_to: [ecosystem, aa-cis-api, aa-booking, tripplanner-lambda, aa-partner, aa-cis-infra]
last_reviewed: 2026-12-31
review_every_days: 30
related: [OPS-08, FIN-02, OPS-08-s300-capacity-review-2026-11, ARCH-09, AA-838, AA-1460]
---

# Rà soát dung lượng và chi phí tháng 12/2026 (C8)

> [!NOTE]
> Bản **nháp, chờ tech lead duyệt**. Số đo lấy tới khoảng 30/12 23:40 UTC, nên ngày 31/12 (UTC) chưa có. Cost Explorer trễ
> khoảng một ngày: số tháng 12 là **tạm tính**, đọc lại sau 03/01. Số từ database do phiên điều phối đọc 31/12 khoảng
> 06:50 (+07) bằng SQL chỉ đọc (mục 6). Mọi số là môi trường **Dev**.

Ngày: 31/12/2026 (S329). Tác nhân: Claude Code (subagent; không vào database). Chi phí: 3 request Cost Explorer (0,03 USD),
CloudWatch `GetMetricData` và Logs Insights dưới 0,05 USD (ước tính). Không gọi LLM.

Cửa sổ: **01/12 00:00 → 30/12 khoảng 23:40 UTC** (cửa sổ yêu cầu tới hết 31/12). Bản trước:
[S300, 01/12](../2026-12-01-S300-capacity-review/README.md). Check C4.3 gần nhất:
[W53, S323](../2026-12-26-S323-session/c43-w53/README.md). Rà bảng chết (OC-123): [dead-table-review.md](dead-table-review.md).

## 1. Tóm tắt

- **Bộ nhớ RDS: trigger C3 `t4g.small → t4g.medium` ĐÃ BẬT ở 4 trên 5 tuần** (tuần 49, 50, 52, 53). Ba lần dưới 200 MB
  ngày 30/12 không phải cá biệt: alarm bộ nhớ bật **19 lần** trong tháng; thấp nhất tháng là **62 MB** (01/12), không phải 96.
  Chưa thấy hậu quả: không có lỗi hết bộ nhớ trong log, swap cao nhất 130 MB, CPU trung bình 5,9 %.
- **CRM `/reports/tiles` quá giờ: do câu lệnh, không do thiếu bộ nhớ.** Lượt chậm nhất tăng đều từ 2,0 s (06/12) lên 4,8 s
  (30/12), sát trần 5 s. Lúc bộ nhớ trống khoảng 440 MB nó vẫn mất 4,75 s. Dữ liệu còn tăng thì lỗi sẽ lặp lại thường xuyên.
- **Chi phí acc2:** 274,90 USD tới 30/12, ước cả tháng khoảng **287 / 300**. `identity` ước khoảng **10,1 / 10**, sẽ vượt.
- **Kết nối:** worst case 121 / 135; đo được cao nhất 57 / 181. **Lưu trữ:** còn 13,9 / 20 GB, tăng 0,026 GB/ngày.

## 2. Các mục C8b

### 2.1 CloudWatch RDS

| Chỉ số | Tháng 12 | Tháng 11 | Ngưỡng / ghi chú |
|---|---|---|---|
| CPU (trung bình theo giờ) | avg 5,9 / p95 7,9 / max 11,1 % | 5,6 / 7,0 / 9,0 | Nền T4g 20 %: 0 / 720 giờ vượt |
| CPU (max theo giờ) | 59,6 % | 87,8 % | Alarm > 80 % / 15′: không bật |
| `CPUSurplusCreditsCharged` | 0 | 0 | |
| `FreeableMemory` (min theo giờ) | min **62** / avg 391 / p95 499 MB | 178 / 482 / 573 | Alarm < 200 MiB: bật 19 lần. Trigger C3: **bật** (2.1a) |
| `SwapUsage` max | 130 MB (01/12) | 31 MB | |
| `DatabaseConnections` | max 57, p95 32, p99 37 | 38 / 16 / 21 | `max_connections` 181; alarm > 108: không bật. p95 gấp đôi tháng 11 |
| `FreeStorageSpace` | 14,68 → 13,90 GB (min 13,69) | 15,51 → 14,70 | Alarm < 10 GB: còn khoảng 150 ngày ở nhịp này |
| Tăng lưu trữ | 0,026 GB/ngày; 7 ngày: 0,020 | 0,027 / 0,019 | Trigger > 1 GB/ngày: không |
| Read / Write IOPS | đọc avg 3,2, max 1.863; ghi avg 5,8, max 180 | 1,6 / 590; 4,9 / 276 | gp3 nền 3000 |
| Độ trễ đọc / ghi | avg 0,44 / 0,73 ms; max 59 / 79 ms | 0,39 / 0,85 | |
| `DiskQueueDepth` max | 10,1 (một giờ; p95 0,30) | 2,13 | |
| `MaximumUsedTransactionIDs` | 8,44 triệu | 5,32 triệu | Mức báo 1 tỷ |

Performance Insights (24–30/12): `db.load.avg` trung bình 0,035 (S300: 0,015), max theo giờ 0,184 trên 2 vCPU. Theo login:
`cis_app` 0,017, `crm_app` 0,008, `booking` 0,004, `aa_app_user` 0,003, `tripplanner` 0,001. Câu lệnh nặng nhất 7 ngày là
câu cohort của CRM, ngang với câu đếm Review Queue của CIS ([`data/pi-7d-2026-12-24-30.txt`](data/pi-7d-2026-12-24-30.txt)).
RDS khởi động lại một lần, 06/12 05:34 UTC. `crm_app` bị từ chối kết nối hai lần ngày 08/12 (hết giới hạn 6 của role).

### 2.1a Bộ nhớ trống thấp (30/12 và cả tháng)

Đo được, chu kỳ 5 phút ([`data/memory-by-day-2026-12.txt`](data/memory-by-day-2026-12.txt)):

| Tuần ISO | Ngày có hơn 60 phút dưới 300 MB (UTC; phút) | Trigger "3 ngày một tuần" |
|---|---|---|
| 49 | 01 (180), 02 (110), 03 (85), 05 (100) | **Bật** |
| 50 | 08 (95), 09 (140), 10 (80) | **Bật** |
| 51 | 16 (70) | Không |
| 52 | 25 (140), 26 (110), 27 (195) | **Bật** |
| 53 (mới 3 ngày) | 28 (285), 29 (185), 30 (105) | **Bật** |

- **30/12:** alarm bật 18:39, 19:29, 19:37 (+07). Điểm thấp nhất 96 MB lúc 18:33. Kết nối 24 → 39 trong đợt đầu, 46 lúc 19:32;
  về 505 MB lúc 19:58 khi kết nối còn 22. Từ 17:35 tới 18:35, page cache của hệ điều hành giảm từ 967 xuống 551 MB.
- **Bộ nhớ trống đi cùng số kết nối:** tương quan −0,80 trên 8.636 mẫu; 20–24 kết nối còn trung bình 508 MB, 35–39 còn 307 MB
  (khoảng 13 MB mỗi kết nối thêm).
- **Kết nối mới ngày 30/12:** `cis-direct` (kết nối mở một lần rồi đóng) 5.553 lượt, so với 260–1.445 lượt mỗi ngày trong
  20–29/12; `cis-job` 944.

- **Phiên đang mở 31/12 06:50 (+07):** 14 kết nối rảnh của `cis-worker`, kết nối cũ nhất rảnh gần 27 phút. Pool chưa trả kết nối về
  khi hết việc, đúng chỗ D2 (a) nhắm tới.

Suy luận, chưa chứng minh: bộ nhớ riêng của các phiên PostgreSQL chiếm phần page cache mất đi, và CIS (worker, job, `cis-direct`)
đóng góp nhiều nhất. Tương quan không tách được "nhiều kết nối" khỏi "nhiều việc cùng lúc"; các chỉ số đã đọc không cho bộ
nhớ theo từng phiên. Phần nào do 66 lượt đăng tour, E2E của CRM hay deploy thì chưa tách được.

**Đề xuất:** chưa resize ngay. C3b bắt thử đòn bẩy rẻ trước, và chưa có hậu quả đo được. Làm D2 trước 15/01, đọc lại sau hai
tuần ISO đầy đủ; nếu trigger vẫn bật thì resize lên `db.t4g.medium` (D1).

### 2.2 `pg_stat_statements` / SLI C1.2

Số **cộng dồn từ 07/10/2026**, không phải riêng tháng 12. Bộ đếm đã loại 45.489 câu lệnh ít dùng, nên câu hiếm có thể thiếu.
Thời gian thực thi theo login: `cis_app` 29,8 %, `crm_app` 27,1 %, `aa_app_user` 23,4 %, `rdsadmin` 9,2 %, `booking` 6,0 %,
`tripplanner` 4,3 %.

| Login | Câu nặng nhất theo tổng thời gian | Lượt gọi | Tổng (s) | Mean (ms) | Max (ms) |
|---|---|---:|---:|---:|---:|
| `crm_app` | Đọc đề xuất đang giữ chỗ | 1.921.640 | 2.544 | 1,3 | 2.219 |
| `crm_app` | Dọn `crm.job` đã xong | 586.896 | 1.630 | 2,8 | 679 |
| `crm_app` | Câu cohort của báo cáo (2.3) | 14.087 | 662 | 47,0 | 4.814 |
| `cis_app` | Đọc atom của một tour | 50.890 | 1.595 | 31,3 | 228 |
| `cis_app` | Mẫu mới nhất của `ops_sample` | 24.291 | 1.141 | 47,0 | 438 |
| `cis_app` | Nhãn mới nhất của `decision_log` | 2.770 | 821 | 296,2 | 3.254 |
| `booking` | Tìm tour theo mã nguồn trong catalog | 32.938 | 344 | 10,4 | 58 |

Câu lệnh có ≥ 20 lần gọi và mean > 200 ms: **13** (CIS 7, Booking 4, CRM 2). W53 (26/12) ghi 8, và chỉ 2 câu vượt 200 ms trên
lượt gọi mới; bản này không tách lượt gọi mới. Hai câu của CRM là hai câu AA-1460 đã sửa, còn mang số cũ. Hai chỗ cần xem ở
check C4.3 kế tiếp: câu `ops_sample` ghi 5,3 triệu block tạm ra đĩa, và `pg_advisory_xact_lock` của CIS có một lượt chờ 45 s.

SLI W53 đạt, trừ TripPlanner browse (p95 cộng dồn khoảng 724 ms, trượt tuần thứ năm). Kết nối: p95 32 / 181 = 17,7 %, đạt.

Log PostgreSQL chỉ ghi câu lệnh trên 0,5 s. Cả tháng, tổng thời gian theo login: `cis_app` 2.736 s, `crm_app` 2.546 s,
`booking` 562 s. Hai nhóm lớn của CRM (đọc dòng đề xuất và nhả giữ chỗ, `proposal_lines.py`, `holds.py`) **không còn lượt
nào trên 0,5 s sau 07/12**. Cần theo dõi: câu ngân sách `BUDGET_SQL` của CIS (`services/quality/t2_follow.py`), 69 lượt từ
24/12, max 5,3 s, trong lúc đăng tour.

### 2.3 CRM `/crm/v1/reports/tiles` quá giờ (Sentry AA-PARTNER-API-C)

**Đo được:**

1. Hai lỗi `TimeoutError`: 29/12 08:02:07 và 30/12 11:25:07 UTC. Stack trace của lỗi 30/12 dừng ở
   `api/app/reports/service.py:116` (`COHORT_SQL`), gọi từ `service.py:304`. Log PostgreSQL có
   `canceling statement due to user request` của `crm_app` đúng hai giây đó.
2. Trần 5 s là `command_timeout=PROBE_TIMEOUT_S` của pool (`api/app/db.py:131` và `:164`).
3. Lượt chậm nhất mỗi ngày ([`data/crm-cohort-slow-log-2026-12.txt`](data/crm-cohort-slow-log-2026-12.txt)):

   | Ngày (UTC) | 06/12 | 19 | 21 | 23 | 26 | 28 | 29 | 30 |
   |---|---:|---:|---:|---:|---:|---:|---:|---:|
   | Dài nhất (s) | 2,0 | 2,1 | 2,7 | 3,1 | 3,5 | 4,0 | 4,7 | 4,8 |

4. Dữ liệu tăng cùng chiều, 08/12 → 30/12: `crm.trip` khoảng 768 → 1.301 dòng, `crm.trip_stage_history` 2.786 → 5.420.
5. **Không phải do bộ nhớ:** 30/12 10:43 UTC câu lệnh mất 4,75 s khi bộ nhớ trống khoảng 440 MB. 29/12 08:02 CPU 36 % và gần như
   không đọc đĩa (1 IOPS). Các lượt cạnh nhau ổn định, 4,4–4,8 s.
6. Log ghi ba lượt chậm liền nhau, khoảng 4,8 + 0,6 + 3,8 s, tức trang chủ CRM chờ khoảng 9 s kể cả khi không lỗi.
7. `crm.trip_stage_history` không có index trên `undo_of`.

**Suy luận:** subquery ở `api/app/reports/queries.py:48-49` chạy lại cho từng trip, và `NOT EXISTS` ở dòng 25 quét lại lịch sử
của cả đại lý mỗi lần, nên chi phí tăng theo số trip × số dòng lịch sử. Đây cùng dạng với lỗi AA-1460 đã đo và sửa cho hai câu
khác cùng file (`CYCLE_SQL`: 37.114 → 346 buffer, 311 → 1,8 ms trên dữ liệu tổng hợp); câu cohort chưa được sửa. Ba lượt liền
nhau khớp chế độ `trend_3m` (`service.py:303-313`: 12 tháng rồi từng tháng); lượt thứ tư chắc dưới 0,5 s. Chưa có `EXPLAIN`
của câu này.

**Cách sửa đề xuất:** `api/app/reports/queries.py:39-53`, đọc lịch sử một lần rồi nối vào cohort:

```sql
WITH cohort AS MATERIALIZED (
    SELECT ...                          -- như dòng 41-44
), reached AS (
    SELECT h.trip_id, max(array_position($5::text[], h.to_stage)) AS max_rank
      FROM crm.trip_stage_history h
     WHERE h.trip_id IN (SELECT trip_id FROM cohort) AND {_NOT_UNDONE}
     GROUP BY h.trip_id
)
SELECT c.stage, c.owner_member_id, c.lead_source, c.has_budget,
       greatest(coalesce(array_position($5::text[], c.stage), 0), coalesce(r.max_rank, 0)) AS max_rank,
       count(*)::int AS n
  FROM cohort c LEFT JOIN reached r ON r.trip_id = c.trip_id
 GROUP BY 1, 2, 3, 4, 5
```

- Tham số và cột trả về giữ nguyên, nên `service.py:115-127` không đổi; không cần migration hay index.
- Test: theo mẫu `api/tests/integration/test_aa1460_report_first_booked.py`, giữ câu cũ làm đối chứng (trip lost sau
  proposal, bước bị undo, đại lý khác, lọc theo owner), kèm `EXPLAIN (ANALYZE, BUFFERS)` trước và sau.
- Không tăng `command_timeout`: pool chỉ có 3 kết nối, giữ lâu hơn sẽ làm nghẽn các trang khác.
- **Trước khi sửa, đọc trên Dev 31/12** (`09`, cộng dồn): 14.087 lượt, mean 47,0 ms, max 4.814 ms, 10.460 buffer mỗi lượt;
  `crm.trip` 1.307 dòng, lịch sử 5.510 dòng, 617 triệu dòng lịch sử đã đọc bằng seq scan.
- **Đã viết bản sửa** (AA-Partner PR 655). Khi đo trên dữ liệu tổng hợp (1.300 trip, 5.200 bước), SQL đề xuất ở trên vẫn chậm khi
  bảng chưa có thống kê, nên bản sửa đọc các bước bị undo bằng `NOT IN` thay cho `_NOT_UNDONE`: khoảng 280–750 ms còn 7–10 ms khi
  có thống kê, khoảng 3,5 s còn 0,9 s khi chưa có.
- Sau deploy PR 655 (31/12): lượt lâu nhất giảm từ 4.814 xuống 726 ms, buffer mỗi lượt từ khoảng 10.500 xuống 1.267, nhưng mean là
  142 ms (115 lượt). Nguyên nhân: driver dùng lại câu lệnh nên Postgres lập kế hoạch chung, đoán 1 chuyến và dựng lại phần lịch sử cho
  từng chuyến. Đo trên một đại lý 937 chuyến, cùng kết quả: kế hoạch thường 18 ms (câu cũ), 13 ms (PR 655); kế hoạch chung 19 ms (câu
  cũ), **850 ms** (PR 655). Bản vá là AA-Partner PR 660: 13 và 14 ms. Trên Dev sau PR 660: 97 lượt, trung bình 8,5 ms, lớn nhất 96 ms.

### 2.4 Bảng và index

Theo bản dump 30/12 12:25 UTC: DB **3,1 GB** (30/11: 2,3 GB), 617 bảng và view, 1.713 index, 169 index chưa dùng (lớn nhất
4,8 MB). Theo schema: `shared` 1,3 GB, `acp_contract` 825 MB, `geo` 401 MB, `crm` 302 MB, `acp_shared` 173 MB.
Đọc lại 31/12: DB 3.209 MB, cache hit 99,72 %, 0 deadlock, 0 bảng bloat. **File tạm: 15.434 file, 106,8 GB** từ lần khởi động
lại 06/12, với `work_mem` 4 MB; câu `ops_sample` ở 2.2 góp nhiều nhất trong các câu đã thấy. Thứ tự các bảng lớn không đổi:

| Bảng | ~dòng 30/12 | Kích thước | 30/11 |
|---|---:|---:|---:|
| `shared.decision_log` | 791 nghìn | 664 MB | 666 nghìn / 591 MB |
| `acp_contract.atom_embedding` | 33,8 nghìn | 561 MB | 28,7 nghìn / 456 MB |
| `shared.llm_call_log` | 610 nghìn | 375 MB | 540 nghìn / 319 MB |
| `geo.tour_place` | 15,0 nghìn | 245 MB | 13,4 nghìn / 221 MB |
| `crm.audit_event_p202612` | 213 nghìn | 143 MB | 0 (partition mới) |
| `shared.tenant_api_usage` | 379 nghìn | 93 MB | 245 nghìn / 59 MB |
| `acp_shared.ops_sample` | 120 nghìn | 77 MB | |
| `crm.audit_export_manifest` | 84 nghìn | 55 MB | |

### 2.5 Ledger so với retention

| Ledger | Số dòng | Thêm trong tháng 12 | 7 ngày | Dòng cũ nhất | Retention |
|---|---:|---:|---:|---|---|
| `shared.decision_log` | 812.161 | 141.545 | 34.147 | 29/09 | chạy thử |
| `shared.llm_call_log` | 620.852 | 81.233 | 20.823 | 17/09 | chạy thử |
| `shared.tenant_api_usage` | 383.622 | 146.448 | 58.841 | 01/10 | **chạy thật** |
| `acp_shared.ops_sample` | 120.753 | 117.009 | 27.306 | 30/11 | **chạy thật** |
| `shared.job` | 24.297 | 22.952 | 5.630 | 01/10 | **chạy thật** |

Mười retention của CIS đều chạy xong lúc 30/12 21:00 UTC: bảy chạy thật, ba chạy thử (`decision_log`, `llm_call_log`,
`web_vital_sample`). Không ledger nào tới 1 triệu dòng. `decision_log` thêm khoảng 142 nghìn dòng một tháng, nên qua 1 triệu vào
khoảng đầu tháng 2. Hạn giữ của `decision_log` và `llm_call_log` là 180 ngày, mà dòng cũ nhất mới từ tháng 9, nên bật chạy thật
lúc này chưa xoá dòng nào trước khoảng giữa tháng 3. Bảng đã có retention nên dòng Retention của C3 không bật.

### 2.6 Lambda (TripPlanner)

| Function | Reserved | Invocations | Throttles | Errors | Concurrency max | Duration p95 (max theo giờ) |
|---|---:|---:|---:|---:|---:|---:|
| `browse` | 15 | 24.353 | **151** | 0 | **15** | 3.046 ms |
| `assembly` | 5 | 181.264 | 0 | 0 | 3 | 146 ms |
| `jobs` | 1 | 8.693 | 0 | 0 | 1 | 3.687 ms |

Throttle của `browse` nằm trong 6 giờ riêng lẻ, nhiều nhất 03/12 06:00 UTC (87); từ 16/12 không còn. Nguồn các đợt chưa tìm.

### 2.7 Job tồn đọng và thời gian chạy

Tháng 12, đọc 31/12. Các kind dài nhất hoặc có lỗi:

| App | Kind | Job | Lỗi | p50 (s) | p95 (s) |
|---|---|---:|---:|---:|---:|
| CIS | `recompute` | 48 | 3 | 700 | **5.227** |
| CIS | `writing_memory_r2` | 8 | 0 | 2.847 | 3.445 |
| CIS | `place_shape` | 13 | 0 | 116 | 2.603 |
| CIS | `place_dedupe` | 36 | 1 | 435 | 899 |
| CIS | `s1_rewrite` | 295 | 0 | 94 | 231 |
| CIS | `a3_atomize` | 566 | 0 | 51 | 182 |
| CIS | `photo_sync` | 335 | 3 | 7 | 66 |
| CRM | `crm_audit_retention` | 30 | 0 | 190 | 211 |
| CRM | `crm_calendar_push` | 175 | 6 | 0,8 | 1,0 |
| Booking | mọi kind đã liệt kê | | 0 | ≤ 1,9 | ≤ 2,7 |

Không kind nào trong bảng còn job đang mở lúc đọc. Deploy backend CIS phải chờ job xong, nên một `recompute` dài có thể giữ một
lần deploy hơn một giờ.

### 2.8 Ngân sách kết nối C2.2

`check_connection_budget.py` (AA-CIS-Infra main 817339f4): **121 / trần 135**, không đổi, khớp bảng C2.2. Theo role: `cis_app`
60/90, `tripplanner` 21/30, `booking` 10/15, `aa_app_user` 6/15, `crm_app` **6/6**, `db_migrator` 3/5. Không cần sửa `03-scaling.md`.

### 2.9 Trigger C3

| Dòng C3 | Đo được | Kết quả |
|---|---|---|
| t4g.small → t4g.medium | CPU 0 giờ > 20 %; credit 0; C2.2 121/135; bộ nhớ < 300 MB quá 1 giờ ở ≥ 3 ngày trong 4 tuần | **BẬT (bộ nhớ)** |
| t4g.medium → m7g.large | W53: 8 câu cộng dồn, 2 câu trên lượt gọi mới; 31/12: 13 câu cộng dồn | Không áp dụng khi còn ở t4g.small |
| m7g → r7g | Cache hit W53 99,73 %; bộ nhớ dưới 10 % RAM từng đợt | Không áp dụng (chưa ở m7g) |
| Lưu trữ | khoảng 6 % của 100 GB; 0,026 GB/ngày | Không |
| Retention | Ledger lớn nhất 791 nghìn dòng, có retention; trống 13,9 GB | Không |
| RDS Proxy | TripPlanner tổng 21 (> 20 vì có thêm `jobs`); kết nối p95 17,7 % | Không (ghi nhận 21, như S300) |
| Read model catalog | W53: đọc địa điểm theo nước p95 cộng dồn khoảng 724 ms (> 500) | **BẬT** (như các tháng trước) |
| Read replica | CPU 5,9 % | Không |
| Partitioning | Lớn nhất 664 MB, < 1 triệu dòng; 0 bảng bloat | Không theo kích thước |
| Tách app | 3,1 GB; kết nối p95 17,7 % | Không |

### 2.10 Chi phí và ngân sách

Cost Explorer 30/12 khoảng 23:45 UTC: **274,90 USD**, trong đó ngày 30/12 mới có một phần (6,96). AWS Budgets cùng lúc: 271,49.
Ước cả tháng = số hiện có + phần còn lại của 30/12 và ngày 31/12 theo trung bình 7 ngày đủ gần nhất (9,44 USD/ngày).

| Ngân sách | Hạn mức | Đã dùng (Budgets) | % | Ước cả tháng |
|---|---:|---:|---:|---:|
| **Tổng** | 300 | 271,49 | 90 % | khoảng **287** (96 %) |
| shared | 120 | 104,34 | 87 % | khoảng 108 |
| cis | 90 | 66,75 | 74 % | khoảng 69 |
| crm | 35 | 21,43 | 61 % | khoảng 22 |
| booking | 25 | 15,17 | 61 % | khoảng 16 |
| **identity** | 10 | **9,71** | 97 % | khoảng **10,1, sẽ vượt** |
| tripplanner | 10 | 7,97 | 80 % | khoảng 8,3 |

- **`identity`:** 9,60 lúc giao việc, 9,71 lúc đọc. WAF chiếm 8,56, Secrets Manager 1,15; tháng 11 cũng 10,09.
- **CloudTrail 12,04 USD:** gần như toàn bộ rơi vào 02–08/12. Nguyên nhân chưa tra.
- **Nền tháng 1:** 9,44 × 31 = khoảng **293 USD**, đã sát 300 trước mọi khoản mới.
- **Theo dịch vụ:** ECS 71,45; RDS 39,64; ELB 37,24; WAF 28,23; Secrets Manager 21,52; ElastiCache 12,41; GuardDuty 12,09.
- **RDS 39,64** (S300: 42,12): instance 30,32, backup vượt miễn phí 6,18, lưu trữ 2,61.
- **Giá resize:** `db.t4g.medium` 0,085 USD/giờ (bảng giá AWS, us-west-1), gấp đôi hiện tại; thêm khoảng **31 USD/tháng**. Khi đó
  tổng khoảng 324 và `shared` khoảng 139, đều vượt hạn mức hiện tại.
- **AI qua gateway** (số tháng tới đầu S329, tính riêng với acc2 trừ 0,04): khoảng 34,7 USD, gồm Anthropic 25,63, OpenAI 4,50,
  acc1 3,01, Jev 1,55. Chưa đối chiếu với hoá đơn trong bản này.

### 2.11 Chi tiêu chưa gắn tag

49,11 USD (18 %) không có tag `App`: GuardDuty 12,09, CloudTrail 12,04, VPC 10,59, Secrets Manager 4,64, CloudWatch 3,55, Cognito
2,79, Cost Explorer 1,61, RDS 1,44. Danh sách tài nguyên thiếu tag (`untagged_report.py`) **chưa chạy** trong bản này.

### 2.12 ECS services

| Service | CPU avg | Mem avg | Mem max | Ghi chú |
|---|---:|---:|---:|---|
| `aa-cis-dev-api` | 3,1 % | 39,6 % | 89,9 % | |
| `aa-cis-dev-worker` | 4,9 % | 55,5 % | **99,8 %** | 15/12 02:00–03:00 UTC, và nhiều giờ trên 85 % trong 16–17/12, trên task 1 GB |
| `aa-cis-dev-admin` | 4,5 % | 22,6 % | 69,7 % | |
| `aa-booking-dev-api` | 8,5 % | 35,0 % | 60,1 % | |
| `aa-booking-dev-admin` | 3,2 % | 16,9 % | 36,5 % | |
| `aa-crm-dev-api` | 14,5 % | 42,4 % | 70,9 % | |
| `aa-crm-dev-web` | 7,2 % | 22,0 % | 94,7 % | vài giờ riêng lẻ |
| `aa-tripplanner-dev-web` | 1,4 % | 7,0 % | 34,7 % | |

## 3. Rủi ro (xếp hạng)

1. **R1 — Trang chủ CRM sẽ quá giờ thường xuyên.** Câu cohort đã ở 4,8 / 5,0 s và tăng theo dữ liệu.
2. **R2 — Bộ nhớ RDS.** Trigger bật 4 / 5 tuần. Nếu instance hết bộ nhớ thì mọi app dùng chung database đều bị ảnh hưởng.
3. **R3 — Ngân sách tháng 1 gần như không còn chỗ:** nền khoảng 293 / 300, chưa có resize.
4. **R4 — Worker CIS chạm trần bộ nhớ 1 GB** ngày 15/12.

## 4. Danh sách quyết định (C8c) — đề xuất, chờ tech lead

| # | Đề xuất | Loại | Dòng C3 / quy tắc | Ai / chi phí |
|---|---|---|---|---|
| **D1** | **Cần quyết (tiền):** chưa resize; duyệt trước điều kiện: nếu sau D2 trigger còn bật trong hai tuần ISO đầy đủ thì lên `db.t4g.medium` và nâng ngân sách tổng 300 → 335, `shared` 120 → 145. Phương án khác: resize ngay | scale | t4g.small → t4g.medium | Infra; **+31 USD/tháng** |
| D2 | Đòn bẩy rẻ trước 15/01: (a) đóng kết nối rảnh sau 60 s ở pool `cis-api` và worker, như `cis-tenant` đang làm (mặc định asyncpg 300 s); (b) tìm nơi mở `cis-direct` nhiều nhất và dùng chung pool; (c) duyệt tour theo đợt nhỏ, không chạy cùng E2E và deploy | tune | C3b | CIS, 1–2 PR; 0 |
| D3 | Sửa `COHORT_SQL` theo mục 2.3, làm ngay | tune | C3b (câu lệnh trước) | AA-Partner, 1 PR nhỏ; 0 |
| **D4** | **Cần quyết (ngân sách):** `identity` 10 → 12, bù bằng `cis` 90 → 88, tổng giữ 300 | tune | FIN-02 | Infra; 0 |
| D5 | Đọc bộ nhớ worker CIS ở đợt AI kế tiếp trước khi đổi cỡ task | investigate | — | 0 |
| D6 | Bảng chết: xoá hai bảng đang cách ly, xem [dead-table-review.md](dead-table-review.md) | tune | DM-3.9 | CIS; DRY RUN trước |

Không tạo issue Linear khi chưa hỏi tech lead.

## 5. Check hằng tuần (C4.3)

W53 đã có (S323, 26/12). Kỳ sau hạn 02/01/2027. Bản này trả lời W53 finding 2: mean cộng dồn của câu cohort thấp (23 ms) nhưng
các lượt chậm đã tới trần 5 s, nên cần sửa ngay thay vì chờ mean vượt 50 ms.

## 6. Cách làm lại / việc cho phiên điều phối

- CloudWatch: `scripts/gen_cw_queries.py` → `aws cloudwatch get-metric-data --cli-input-json file://q1.json` (tương tự `q2.json`) →
  `scripts/analyze_cw.py`. Bộ nhớ: cùng lệnh với `scripts/mem-query.json`, ghi ra `mem.out` → `scripts/analyze_mem.py`.
- Log: `scripts/logs-queries.txt`. Cost Explorer: `scripts/fetch_ce.sh <thư mục>` (3 request).
- SQL chỉ đọc, phiên điều phối đã chạy 31/12, trong `.tmp-session/S329/capacity/sql/` (không commit):

| File | Service | Điền vào |
|---|---|---|
| `01-cis-role-share.sql` | cis | 2.2 |
| `02-own-top-statements.sql`, `03-own-slow-statements.sql` | cis, booking, crm (mỗi login chỉ đọc câu lệnh của mình) | 2.2, 2.9 |
| `04-cis-database.sql`, `05-cis-top-tables.sql` | cis | 2.4, 2.9 |
| `06-cis-ledgers.sql`, `07-cis-retention-runs.sql` | cis | 2.5 |
| `08-cis-jobs-december.sql`, `08-booking-jobs-december.sql`, `08-crm-jobs-december.sql` | cis, booking, crm | 2.7 |
| `09-crm-cohort.sql` | crm | 2.3 |
| `10-cis-dead-columns-and-retired.sql` | cis | dead-table-review |
| `11-cis-sessions.sql` | cis | 2.1a (phiên theo app) |

## 7. Chưa kiểm được

- Kế hoạch thực thi thật của câu cohort trên Dev; tháng 12 tách riêng trong `pg_stat_statements` (bộ đếm cộng dồn từ 07/10).
- Bộ nhớ theo từng kết nối, và phần đóng góp của từng việc chạy chồng ngày 30/12.
- Hoá đơn acc1, acc3, Anthropic, OpenAI; Cost Explorer không trả số tháng 11 của acc2 trong lần đọc này.
- Ngày 31/12 (UTC) và số chốt tháng 12.
