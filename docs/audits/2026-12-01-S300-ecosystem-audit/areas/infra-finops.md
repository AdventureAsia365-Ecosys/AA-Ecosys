# Audit S300 — Hạ tầng và FinOps

Ngày 01/12/2026 (ngày đầu Billing Transfer; tài khoản hạ tầng vào org công ty ngày 02/12). Môi trường Dev, chưa có
khách thật. Auditor chỉ đọc. Tác nhân: Claude Code (subagent).

Chuẩn so sánh (giữ như S282): AWS Well-Architected (OPS05, REL09/10/13, COST01-07), CIS AWS Foundations, FinOps
Foundation Framework (Inform / Optimize / Operate), ADR 0018. Thang 1-5: 1 ad hoc, 2 lặp lại được, 3 được định nghĩa,
4 được đo, 5 được tối ưu. Mốc so sánh: audit S282 (16/11), lĩnh vực "Hạ tầng và FinOps" **3,3/5**.

## 1. Kết luận ngắn

- Điểm **3,4/5** (16/11: 3,3). Phần đo lường tiến rõ: báo cáo lịch sử chi phí acc2 giải thích từng bước nhảy có bằng
  chứng (S299), rà soát C8 tháng 11 có đối chiếu ledger với hoá đơn Bedrock trong 1 %, hoá đơn AWS 4 tài khoản được lưu
  và niêm phong trong CIS (AA-1197), traffic liên AZ đã tìm ra nguồn và đóng (AA-1195), detailed metrics API Gateway tắt
  ngay trong ngày phát hiện (Infra #1096, apply run 46545330289, live `metricsEnabled = False`).
- Kết quả chi phí chưa theo kịp đo lường: acc2 tháng 11 **269,88 USD** (ước tính, +26 % so với 213,87 tháng 10), dự báo
  tháng 12 của AWS **304,25 USD** vượt budget tổng 300; budget `identity` 101 %, `shared` 86 %. Tổng hệ sinh thái giảm
  còn khoảng **335 USD** (tháng 10: 482,77) chỉ nhờ AI không chạy lại cả catalogue.
- Mô hình tài khoản: Billing Transfer chạy đúng hạn (start 01/12 00:00 UTC) với runbook ngày chuyển, kiểm sẵn sàng và
  đường lui. Nhưng role quản trị org trong acc2 vẫn tắt (hoãn có chủ đích tới sau khi vào OU Transitional), phụ lục hợp
  đồng reseller (OC-021) và việc đổi e-mail root tài khoản LLM (OC-024) quá hạn 30/11 chưa ghi xong, và tài khoản cá
  nhân acc1 **nhận thêm** vai trò (CRM assume invoker S285, role đọc chi phí S299) thay vì có kế hoạch thoát.
- DR không đổi (0 AWS Backup plan, 0 bản sao us-west-2, single-AZ). Thêm: alarm `snapshot-expiry-copy-age` đang ALARM
  từ 29/11 (snapshot thủ công 34 ngày tuổi) chưa ai xử lý, đụng nghĩa vụ xoá dữ liệu CRM trong 30 ngày.

## 2. Bảng điểm mục con

| Mục con | 16/11 | 01/12 | Δ | Lý do | Bằng chứng |
|---|---:|---:|---:|---|---|
| Độ phủ Terraform và drift | 4 | 4 | 0 | `allowed_account_ids` nay có ở **mọi** root (AA-1111, S283) kèm test; state bucket khoá cho role Terraform (AA-1182, S296). Drift nightly bắt đúng thay đổi ngoài Terraform 4 lần (18/11, 19/11 x3, 26/11: "7 changed outside", "15 changed outside") và được sửa trong 1-2 ngày (S286 SES `delivery_options` không hội tụ; S295 WAF). Apply Dev 35/36 xanh từ 16/11. Còn hở: root acc1/acc3 vẫn ngoài drift CI, không có lịch plan tay; root acc1 tăng thêm file (`cost_guard.tf`, `cost_explorer_reader.tf`). | `accounts/*/versions.tf` (aa365 dòng 60-80); `tfstate_protection.tf`; `gh run list terraform-drift.yml` (runs 44324678711, 44545994113, 45851344473 đỏ; 46472272913 xanh 30/11); `terraform-drift.yml` dòng 31; sessions S285 dòng 62, S286 dòng 17 |
| Cấu hình ECS/RDS/S3/Lambda/CloudFront/WAF | 3,5 | 3,5 | 0 | 8 service ECS chạy 1/1; api/worker CIS, Booking api, CRM api có base 1 FARGATE + Spot; admin/web chỉ Spot. RDS t4g.small mã hoá, deletion protection, PITR 14 ngày, autoscale 100 GB. WAF 2 ACL / 14 rule. Cộng: API GW detailed metrics tắt. Trừ: alarm snapshot copy-age ALARM 3 ngày không xử lý; Lambda TP `browse` throttle 101 lần, kéo CPU RDS lên 88 %; CRM web bộ nhớ max 93 % (14 ngày). | `describe-services`, `describe-task-definition`, `describe-db-instances` 01/12; `get-stage` (`*/*`: metricsEnabled False); `describe-alarms --state-value ALARM`; capacity review S300 §2.5; CloudWatch ECS 17/11-01/12 |
| Mạng | 3 | 3,5 | +0,5 | 449 GB liên AZ tháng 10 đã có lời giải: task Fargate gọi S3 qua NAT ở AZ khác; S3 gateway endpoint (01/11) đưa về khoảng 1,2 USD/tháng; AA-1195 đóng S299. Thiết kế allow-list cho NAT đã merge (Infra #1051). Vẫn: NAT instance t4g.nano một AZ là điểm lỗi đơn, ổ root 30 GB từ AMI ECS-optimized, 3 IPv4 public (~11 USD/tháng). | S299 acc2 cost history §7, §4.6, §4.16; `describe-instances` (1 NAT t4g.nano 1a), `describe-nat-gateways` = 0, `describe-vpc-endpoints` (chỉ S3 Gateway) |
| Mô hình tài khoản và Billing Transfer 01/12 | 3 | 3 | 0 | Cộng: Billing Transfer ACCEPTED, start đúng 01/12; runbook ngày chuyển 184 dòng (freeze, 3 bước WRITE do tech lead, apply 3, đường lui), kiểm sẵn sàng, tag allocation bật sẵn ở acc4 (S298). Trừ: role quản trị org trong acc2 vẫn `false` (hạn S282 là 20/11; nay hoãn tới "From 03/12, in Transitional"); OC-021 (phụ lục reseller) và OC-024 (e-mail root tài khoản LLM) hạn 30/11 chưa có `done`; acc1 cá nhân thêm 2 ngoại lệ (CRM S285, cost role S299); acc3 vẫn bị chặn. | `accounts/aa365/terraform.tfvars` dòng 133-140; Infra `docs/runbooks/org-move-day-of-checklist.md` (dòng 10-14, 130-184); `docs/ops/calendar.yaml` OC-021/024/029; ADR 0001a Note S285, S299; backlog README dòng 36 |
| Tag và phân bổ chi phí | 3 | 3,5 | +0,5 | Phần chưa gắn tag giảm từ ~50 % (tháng 10) xuống **41,74/269,88 = 15,5 %** (tháng 11); ~26 USD trong đó là dòng tag không chạm tới được (IPv4, metric, Registrar, Cognito M2M). 5 tag đã bật trong acc4, hiệu lực cho acc2 từ 02/12. Còn: ~18 secret thiếu tag `App`, snapshot thủ công không tag, chưa viết quy tắc showback cho `shared` (38 % chi). | S299 §5 (bảng theo app, "Phần chưa gắn tag"); S300 §0 theo app; finops.md §Tags |
| Ngân sách và cảnh báo | 4 | 4 | 0 | Cộng: acc1 có budget 100 USD + anomaly monitor (AA-1096, Infra #804); bill 4 tài khoản lưu hằng ngày trong CIS. Trừ (tạm thời): Cost Anomaly Detection của acc2 ngừng đánh giá dưới Billing Transfer, lịch sử budget reset khi vào org; budget `identity` 10,09/10, `shared` 102,74/120 chưa dời (D5). Monitor còn đánh giá lần cuối 30/11 20:25Z. | `describe-budgets` 01/12 (7 budget); `get-anomaly-monitors` (LastEvaluated 2026-11-30T20:25Z); `accounts/acc1-bedrock/cost_guard.tf`; day-of checklist "Spend alarm" |
| Xu hướng chi phí và chi phí đơn vị | 3 | 3,5 | +0,5 | Đo: lịch sử T7-T11 theo service/usage type/ngày, mỗi bước có commit; dự báo tự tính (287-292 USD) đối chiếu dự báo AWS; chi phí đơn vị đổi sang USD/tour live/tháng (0,14) khi tháng 11 không xuất bản tour nào. Kết quả: acc2 3,41 → 4,52 → 4,50 → 6,90 → ~9,0 USD/ngày, tăng theo số service luôn bật, chưa có khách; mục tiêu S282 "≤ 250 USD" không đạt. | S299 §1, §3, §4; capacity review S300 §2.10; `describe-budgets` (actual 269,88; forecast 273,46) |
| Chiến lược môi trường | 3 | 3 | 0 | Không đổi: chỉ Dev; `deploy-prod.yml` là khung có guard (prod account/root chưa có); chưa ghi cấu hình prod cho Spot (R39). | `.github/workflows/deploy-prod.yml` dòng 1-20; `grep prod_capacity modules/environment` = rỗng |
| Tư thế DR | 3 | 3 | 0 | Cộng: state bucket khoá (AA-1182). Không đổi: 0 backup plan, 0 snapshot us-west-2, Multi-AZ False, 10 snapshot thủ công. Mới trừ: alarm copy-age đỏ (snapshot `db-migrate-296-*` tạo 28/10, 34 ngày). | `backup list-backup-plans` = 0; `describe-db-snapshots` us-west-2 = 0; `describe-db-instances` MultiAZ False; alarm `...snapshot-expiry-copy-age...` ALARM từ 29/11 |
| Đối soát ledger với hoá đơn (mục mới) | — | 3 | mới | Bedrock 3 tài khoản khớp trong 1 % (acc1 −0,3 %, acc3 +0,1 %, acc2 −0,8 %); hoá đơn tháng 10 đóng và niêm phong (AA-1197). Nhưng Anthropic API + OpenAI API (49,20 USD, 92 % chi AI qua gateway) không đối soát được; job `llm_cost_reconcile` báo `no_data` cho acc1 20 ngày, `ok` cả ngày lệch 1.924 %. | capacity review S300 §2.10 (bảng đối chiếu, danh sách lỗi job); S300 hand-steps bước 1 |

Điểm lĩnh vực = trung bình 10 mục con = **3,4** (9 mục cũ: 3,44; 16/11: 3,28 → 3,3).

## 3. Trạng thái rủi ro và kế hoạch S282 thuộc lĩnh vực này

| Rủi ro / việc S282 | Trạng thái | Bằng chứng |
|---|---|---|
| R04 (phần hạ tầng): RDS single-AZ, DR một vùng, bộ nhớ thấp | **Một phần.** Dev: bộ nhớ đã đo trong C8 (min 178 MB, 8 ngày có giờ < 300 MB, chưa bật trigger), PR alarm `FreeableMemory < 200 MiB` đang mở (Infra #1099). DR cho prod (Multi-AZ, Backup cross-region): chưa bắt đầu, gắn với prod. | capacity review S300 §2.1, D1; `gh pr list` Infra #1099; live MultiAZ False, backup plans 0 |
| R05: Bedrock trên acc1 cá nhân, chưa có kế hoạch thoát | **Một phần, rủi ro tăng.** Hướng đã chọn là chuyển quyền sở hữu acc1 sang công ty (OC-024 hạn 30/11 chưa ghi xong; OC-029 từ 03/12, kèm câu hỏi có cho acc1 vào org không). Chưa có trang kế hoạch thoát. acc1 nhận thêm CRM assume invoker (S285) và role đọc chi phí (S299). Chi tiền thật nhỏ (0,33 USD tháng 11). | `calendar.yaml` OC-024, OC-029; ADR 0001a Note S285, S299; capacity review §2.10 |
| R06: Billing Transfer đổi payer, mất lịch sử, đổi quyền model | **Phần lớn xong.** Lịch sử chi phí xuất (OC-022 done 25/11, OC-023 done 30/11, S294 + S299 CSV); bill 4 tài khoản lưu + niêm phong (AA-1197); tag bật ở acc4 (S298); probe LLM "trước" done 30/11 (OC-025). Còn: probe "sau", OC-033 (refresh bill cuối trước accept 02/12), kiểm tag/budget từ 03/12. | `calendar.yaml` OC-022/023/025/033; S299 session log dòng 27, 129 |
| R07: role truy cập org trong acc2 trước 20/11 | **Chưa làm (hoãn có chủ đích).** `org_access_role_enabled = false`; quyết định giữ tới khi phụ lục reseller ký; kế hoạch mới làm sau khi acc2 vào OU Transitional; đường quản trị sau chuyển là 2 assignment Identity Center trong apply 3. | `terraform.tfvars` dòng 140; backlog README dòng 36; day-of checklist §6 bước 4 và "From 03/12" |
| R16: hết tài trợ AI, chưa có kịch bản | **Một phần.** Hạn Lift 31/12 có trong lịch vận hành và plan.json; C8 tách tiền mặt (~294 USD) khỏi credit Anthropic (40,83). Chưa có kịch bản "không tài trợ" viết riêng; hạn credit Anthropic vẫn chưa rõ. | `plan.json` dòng 714-716; capacity review §2.10 "Tiền mặt" |
| R18: acc2 tăng dù chưa có khách, mục tiêu ≤ 250 USD | **Một phần.** Đã làm: S3 endpoint (−~11 USD/tháng so với cuối tháng 10), API GW detailed metrics tắt (−~9,6). Chưa đạt: tháng 11 269,88; dự báo tháng 12 304,25 > 300. | Infra #1096; S299 §4.5, §7; `describe-budgets` 01/12 |
| R28 (phần hạ tầng): AWS Budget trên acc1 | **Xong.** Budget 100 USD alert-only + anomaly ≥ 10 USD. | `accounts/acc1-bedrock/cost_guard.tf` (Infra #804, 13/11); finops.md dòng 117-118 |
| R33: phân bổ chi phí, tag ở payer mới | **Phần lớn xong.** 5 tag bật ở acc4 (S298); untagged 15,5 %. Còn: gắn tag ~18 secret, showback `shared`, kiểm `Component` từ 03/12. | S299 §5; day-of checklist dòng 13 |
| R35: bảng giới hạn gói miễn phí | **Một phần.** Bảng free tier AWS có trong finops.md (AA-1118) nhưng dòng "Data transfer out … Inside it" sai với acc2 (không có free tier, S299 §4.17); chưa có GitHub Actions cache, Linear, Sentry. | finops.md dòng 61-89; S299 §4.17 |
| R39: cấu hình prod cho Spot (base FARGATE, ≥ 2 task) | **Chưa bắt đầu.** | `grep` modules/environment không có biến prod capacity |
| R44: `allowed_account_ids`, acc1/acc3 ngoài drift | **Phần lớn xong.** Guard có ở mọi root + test `test_aa1111_account_guards.py`; acc1/acc3 vẫn ngoài drift CI, chưa có lịch plan tay hằng tháng. | `accounts/*/versions.tf`; `terraform-drift.yml` dòng 31 |
| Now: bật role org trước 20/11 | Chưa làm (như R07). | như trên |
| Now: chuẩn bị 01/12 (xuất CE, probe trước/sau, kế hoạch thoát acc1, drill failover) | **Phần lớn xong**: xuất CE, probe trước, drill failover 29/11 (S298, AA-1194). Thiếu: kế hoạch thoát acc1, probe sau. | `docs/audits/2026-11-29-S298-llm-failover-drill/`; OC-025 note |
| Now: kịch bản không tài trợ + rà acc2 ≤ 250 USD | Một phần (như R16, R18). | |
| Next: AWS Budget acc1 | Xong (như R28). | |
| Next: prod C7.2 | Chưa bắt đầu. | |
| Later: Bedrock vào tài khoản AI của org công ty | Đang theo hướng khác: chuyển quyền sở hữu acc1 (OC-024/029). | |
| Later: allowed_account_ids; prod Spot; bảng free-tier | Xong / chưa / một phần (xem R44, R39, R35). | |

## 4. Rủi ro mới

1. **Khoảng mù cảnh báo chi phí 01/12 → ~03/12+ (tác động trung bình, khả năng cao).** Cost Anomaly Detection của acc2
   ngừng đánh giá dưới Billing Transfer, lịch sử budget reset khi vào org, dự báo tháng 12 (304,25) đã vượt budget 300,
   budget `identity` 101 %. Hành động (0 USD): trong tuần chuyển, khối trạng thái đầu phiên đọc chi phí theo ngày từ bill
   job đã có (AA-1197) với ngưỡng 10,5 USD/ngày (S299 §8); dời budget theo D5 (cis 90→80, identity 10→12, shared
   120→128) ngay ở lần re-set sau khi vào org; ghi ngày anomaly monitor đánh giá lại.
   Bằng chứng: `get-anomaly-monitors` (LastEvaluated 30/11 20:25Z); day-of checklist "Spend alarm"; `describe-budgets`.
2. **Ngoại lệ trên acc1 cá nhân tăng dần (tác động cao, khả năng trung bình).** Luật "chỉ một role" nay có invoker
   (CIS + CRM), break-glass, role đọc chi phí, budget + anomaly; mỗi lần đều có Note ADR nhưng tổng thể khó tách hơn khi
   thoát. OC-024 quá hạn chưa ghi xong. Hành động (0 USD): đóng băng "không thêm gì lên acc1" tới khi OC-029 xong; quyết
   một trong hai ở buổi rà đầu tháng 12: acc1 vào org công ty (OU riêng, SCP chỉ Bedrock) hoặc một tài khoản AI mới
   thuộc org (ADR 0018); ghi vào ADR 0001a.
   Bằng chứng: ADR 0001a Note S285, Note S299; `calendar.yaml` OC-024/029.
3. **Alarm snapshot copy-age đỏ 3 ngày không ai xử lý (tác động trung bình, khả năng cao).** Snapshot thủ công
   `db-migrate-296-*` tạo 28/10 (34 ngày) vượt cửa sổ 30 ngày mà dữ liệu CRM đã xoá phải rời mọi bản sao (CRM-14).
   Hành động (0 USD, tiết kiệm nhẹ): xoá hoặc gắn lại tag theo `database-operations.md`; thêm dòng "alarm đang ALARM"
   vào khối trạng thái đầu phiên (37 alarm, 1 ALARM hôm nay).
   Bằng chứng: `describe-alarms --state-value ALARM` (StateUpdated 29/11 06:26 +07); `describe-db-snapshots`.
4. **92 % chi AI qua gateway không đối soát được với hoá đơn (tác động trung bình, khả năng cao).** Anthropic 40,83 +
   OpenAI 8,37 USD tháng 11 chỉ có số ledger; job `llm_cost_reconcile` báo sai (acc1 `no_data`, acc2 `ok` khi lệch
   1.924 %, kết nối đã tắt vẫn báo `error`). Hành động: D6 của C8 (sửa job, khoá admin chỉ đọc cho Cost Report /
   Costs API do tech lead tạo, 0 USD).
   Bằng chứng: capacity review S300 §2.10.
5. **Tài liệu FinOps lệch thực tế (tác động thấp, khả năng cao).** finops.md ghi data transfer out "Inside it" (acc2 bị
   tính từ GB đầu); §Tags còn ghi "member account cannot activate… ask the payer" trong khi tag đã bật ở acc4. Hành động:
   sửa trong root PR kế tiếp, thêm bảng giới hạn gói miễn phí ngoài AWS.
   Bằng chứng: finops.md dòng 85, 99-103; S299 §4.17, §5.
6. **ECS: ô nhỏ chạy sát trần bộ nhớ, ô lớn dư (tác động thấp, khả năng trung bình).** CRM web 0,25 vCPU / 512 MB bộ nhớ
   max 93 % (rủi ro OOM khi tải tăng); TripPlanner web 0,5 vCPU / 1 GB trung bình 7 % bộ nhớ, 1,3 % CPU. Theo chủ trương
   "ổn định hơn tiết kiệm nhỏ": không hạ TP (chỉ ~2,4 USD/tháng), nhưng thêm bộ nhớ ECS vào check C4.3 và cân nhắc
   CRM web 1 GB khi lên pilot (+~1,2 USD/tháng trên Spot ARM).
   Bằng chứng: CloudWatch `AWS/ECS` MemoryUtilization 17/11-01/12.

## 5. Khuyến nghị

| # | Việc | Horizon | Effort | Chi phí |
|---|---|---|---|---|
| 1 | Xử lý alarm snapshot copy-age (xoá/gắn tag snapshot 28/10), thêm "alarm ALARM" + "drift 7 đêm" vào khối trạng thái đầu phiên | now | S | 0 USD (bớt ~0,1 USD/tháng snapshot) |
| 2 | Tuần chuyển org: theo dõi chi phí ngày từ bill job (ngưỡng 10,5 USD/ngày), dời budget D5, ghi ngày anomaly monitor sống lại; OC-033 trước accept 02/12 | now | S | 0 USD |
| 3 | Ghi xong OC-024 (e-mail root tài khoản LLM) và OC-021 (phụ lục reseller) hoặc dời hạn có lý do; sau đó bật role org theo "From 03/12" | now | S | 0 USD |
| 4 | Đóng băng ngoại lệ acc1; trang 1 trang "acc1: vào org công ty hay tài khoản AI mới", quyết ở buổi rà đầu tháng 12, Note ADR 0001a | now | S | 0 USD |
| 5 | Merge Infra #1099 (alarm FreeableMemory) hoặc đưa đọc bộ nhớ 7 ngày vào C4.3 | now | S | ~0,10 USD/tháng |
| 6 | D6: sửa `llm_cost_reconcile`, khoá admin chỉ đọc Anthropic/OpenAI để đối soát 92 % chi AI còn lại | next | M | 0 USD |
| 7 | Kịch bản "không tài trợ" 1 bảng trong C8 tháng 12 (Lift hết 31/12; credit Anthropic hết ngày chưa rõ) | next | S | 0 USD |
| 8 | Showback `shared` + gắn tag ~18 secret + snapshot thủ công tag ngay khi tạo; sửa finops.md (free tier, tags) | next | S | 0 USD |
| 9 | Mục tiêu acc2 tháng 12 ≤ 290 USD với các việc đã duyệt (API GW metrics: −9,6); không đổi kiến trúc vì vài USD (S284). Gộp secret E2E chỉ khi đụng E2E (−3,6) | next | S | 0 USD |
| 10 | Plan tay hằng tháng cho root acc1/acc3 (ghi vào calendar.yaml), vì ngoài drift CI | next | S | 0 USD |
| 11 | Prod theo C7.2 (Multi-AZ, AWS Backup cross-region, đo RTO) + cấu hình prod Spot (base FARGATE, ≥ 2 task) trong module environment | later | L | Prod ước 280-410 USD/tháng (ADR 0018); Multi-AZ RDS thêm ~30 USD/tháng với t4g.small |
| 12 | Thay NAT có chủ đích (allow-list #1051): ổ root 8 GB, cân nhắc t4g.micro | later | M | −2,1 USD/tháng ổ; +3 USD/tháng nếu t4g.micro |

## 6. Chưa kiểm

- Tài khoản quản lý (acc4) và acc1: phiên SSO `aa-mgmt` và `pqnghiep-admin` đã hết hạn; budget/anomaly/tag ở acc4 và
  bill acc1 chỉ lấy từ báo cáo C8 S300, không đọc live.
- Trạng thái Billing Transfer từ phía acc4 và phụ lục hợp đồng reseller (OC-021).
- Role `OrganizationAccountAccessRole` live trong acc2: hook subagent chặn mọi lệnh `aws iam`; chỉ suy ra từ tfvars.
- Nội dung thay đổi ngoài Terraform trong các đêm drift đỏ (chỉ có trong job summary, không có trong log; nguyên nhân
  lấy từ log phiên S286, S295).
- Chi phí Vercel, GitHub Actions, Route 53 Registrar (tên miền thử AA-1090 đã tắt auto-renew chưa), hoá đơn reseller.
- Spot interruption thực tế của các service chỉ Spot; Lambda TripPlanner chi tiết ngoài số của C8.
- Số chốt tháng 11 (Cost Explorer còn sửa tới ~48 giờ; đọc lại sau 03/12).

## 7. Phương pháp

Đọc: audit S282 (baseline), capacity review S300 (worktree `docs/s300-lc8-capacity-review`, commit 907da768, chưa
merge), S299 acc2 cost history (kể cả mục 0 bổ sung S300), S300 hand-steps, finops.md, calendar.yaml, backlog README,
plan.json, ADR 0001a, runbook ngày chuyển org (Infra), Terraform roots (`accounts/*`), workflow drift/apply/deploy-prod,
log phiên S285-S299.

Lệnh live chỉ đọc (profile `aa365-admin`, us-west-1 / us-east-1, mỗi lệnh một dòng): `sts get-caller-identity`,
`budgets describe-budgets`, `ce get-anomaly-monitors` + `get-anomaly-subscriptions` (2 request Cost Explorer, ~0,02 USD),
`ecs describe-services` / `describe-task-definition`, `rds describe-db-instances` / `describe-db-snapshots` (us-west-1,
us-west-2), `backup list-backup-plans`, `ec2 describe-instances` / `describe-nat-gateways` / `describe-vpc-endpoints` /
`describe-addresses` / `describe-network-interfaces`, `elbv2 describe-load-balancers`, `cloudwatch describe-alarms` +
`get-metric-statistics` (16 lệnh ECS, trong 1 triệu request miễn phí), `apigateway get-rest-apis` / `get-stages` /
`get-stage`, `organizations describe-organization`, `cloudtrail describe-trails`; `gh run list/view` và `gh pr list/view`
trên AA-CIS-Infra. Không gọi LLM. Ghi duy nhất: file này. Ghi chú: checkout local của AA-CIS-Infra đã được fast-forward
một commit lên `origin/main` để đọc bản mới nhất (không sửa file, không push).

Không có account ID, ARN, e-mail hay tên/giá trị secret trong file này.
