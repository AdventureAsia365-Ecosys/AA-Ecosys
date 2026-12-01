---
id: FIN-02-2026-11-acc2-history-full
title: acc2 cost history July to November 2026, per service, per app and per day (S299)
description: "Full Cost Explorer export of acc2 before the payer change (18 views, monthly and daily), with the cause of every material change per service, the App tag split, daily steps, the inter-AZ traffic answer for AA-1195 and the savings worth doing; S300 added 29-30/11 (estimate)."
type: report
status: active
owner: nghiep
audience: [engineer, cto, pm]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
related: [FIN-02, FIN-02-2026-11-acc2-history, OPS-08-s300-capacity-review-2026-11, AA-1004, AA-1195, AA-1197]
---

# Lịch sử chi phí acc2, tháng 7 đến tháng 11/2026 (S299)

Báo cáo này viết cho tech lead, để theo dõi và đánh giá lượng dùng của từng dịch vụ trên acc2 (tài khoản hạ tầng
nonprod) thay đổi ra sao qua từng tháng. Mọi con số lấy từ các file CSV trong [`data/`](data/). Nguyên nhân nào cũng
kèm bằng chứng (commit, PR, log phiên); chỗ nào chưa có bằng chứng thì ghi "chưa rõ nguyên nhân". Mức độ chắc chắn ghi
theo ba bậc: cao, trung bình, thấp.

Cách làm: một nhóm 6 analyst đọc dữ liệu theo nhóm dịch vụ (compute, mạng, dữ liệu, vận hành, tag, theo ngày), 6
verifier tính lại từng số và kiểm từng bằng chứng. Báo cáo chỉ giữ những phát hiện đã qua kiểm, dùng số đã sửa khi
verifier sửa, và thêm các mục verifier tìm ra mà analyst bỏ sót.

## 0. Bổ sung S300 (01/12/2026): thêm 29–30/11

Phiên S300 (OC-032) đọc lại Cost Explorer lúc **30/11 23:41 UTC** (06:41 ngày 01/12 giờ Việt Nam), 10 request acc2
(0,10 USD), bằng [`scripts/extend_to_30_11.py`](scripts/extend_to_30_11.py) trên JSON của lệnh đọc trong
`.tmp-session/S300/lc8/` (không commit JSON). Mọi số tháng 11 vẫn là **ước tính** (`estimated=true`): ngày 30/11 mới có
khoảng 14 giờ dữ liệu, và Cost Explorer còn sửa số tới khoảng 48 giờ sau cuối ngày. Số chốt: đọc lại sau 03/12, hoặc
lấy bản bill mà job `aws_bill_refresh` (AA-1197) lưu trước khi acc2 vào org mới (OC-033, 02/12).

- **Tổng tháng 11 (01–30/11, ước tính):** **269,88 USD** (S299, 01–29/11: 259,82). Ngày 29/11 đủ số là **9,26 USD**
  (S299 có nửa ngày, 4,66). Ngày 30/11 mới có **5,46 USD** (một phần ngày). Nếu 30/11 đủ ngày ở mức 9,2 USD thì tháng 11
  vào khoảng **273,6 USD**, khớp dự báo cả tháng của AWS hôm 30/11 (273,71, p80 273,31–274,10).
- **Mức nền không đổi:** 22–29/11 trung bình 9,19 USD/ngày (ngày 29/11 có thêm 0,40 USD Cost Explorer: 40 request của
  chính lượt tải S299; bỏ khoản này thì 8,86 USD).
- **30/11 có tăng nhỏ chưa rõ nguồn** (một phần ngày mà đã cao hơn cả ngày thường): CloudFront 128.781 request và 1,86 GB
  ra ngoài (các ngày trước khoảng 33–37 nghìn request, 0,35–0,46 GB), API Gateway REST 36.397 request (các ngày trước
  15–19 nghìn). Tổng khoảng 0,3 USD. Nhiều khả năng do việc của phiên S300 (chạy E2E/visual, UAT) chứ không phải người
  dùng thật, nhưng **chưa rõ nguyên nhân**. Xem lại khi có số chốt.
- **Dự báo tháng 12 của AWS** (đọc 30/11 23:41 UTC): **304,25 USD** (p80 287,54–320,95), thấp hơn bản 30/11 sáng
  (328,13) và gần mức kỳ vọng 287–292 USD của mục 6.
- **Theo app (01–30/11):** shared 102,74; cis 68,74; chưa gắn tag 41,74; crm 24,84; booking 14,26; identity 10,09;
  tripplanner 7,03; ecosystem 0,44.

| Service | T11 S299 (01–29) | T11 S300 (01–30, ước tính) | Δ |
|---|---:|---:|---:|
| Amazon Elastic Container Service | 67,85 | 70,31 | +2,46 |
| Amazon Relational Database Service | 40,77 | 42,12 | +1,35 |
| Amazon Elastic Load Balancing | 35,65 | 36,96 | +1,31 |
| AWS WAF | 23,43 | 24,40 | +0,98 |
| AWS Secrets Manager | 20,73 | 21,49 | +0,76 |
| AmazonCloudWatch | 15,22 | 15,83 | +0,61 |
| Amazon ElastiCache | 12,06 | 12,48 | +0,42 |
| Amazon Virtual Private Cloud | 10,29 | 10,65 | +0,36 |
| Amazon EC2 Container Registry (ECR) | 4,28 | 4,44 | +0,16 |
| AWS Key Management Service | 4,04 | 4,22 | +0,18 |
| Amazon CloudFront | 3,44 | 3,79 | +0,34 |
| Amazon API Gateway | 3,52 | 3,74 | +0,22 |
| Amazon Elastic Compute Cloud - Compute | 3,55 | 3,67 | +0,12 |
| Amazon Simple Storage Service | 3,29 | 3,40 | +0,11 |
| EC2 - Other | 3,19 | 3,31 | +0,11 |
| Amazon Registrar | 3,00 | 3,00 | 0 |
| Amazon Cognito | 2,01 | 2,11 | +0,10 |
| Amazon Bedrock | 1,28 | 1,31 | +0,03 |
| Amazon Route 53 | 1,05 | 1,05 | 0 |
| AWS Cost Explorer | 0,60 | 1,03 | +0,43 |
| Khác (Location, SES, Cohere, Lambda) | 0,57 | 0,58 | +0,01 |
| **Tổng** | **259,82** | **269,88** | **+10,06** |

File đã cập nhật tới 30/11: `acc2-d-service.csv`, `acc2-d-nov-service-usage-type.csv`, `acc2-d-nov-tag-app.csv` (thay
dòng 29/11, thêm 30/11); `acc2-m-service.csv`, `acc2-m-service-usage-type.csv`, `acc2-m-tag-app.csv`,
`acc2-m-tag-app-service.csv`, `acc2-m-record-type.csv`, `acc2-m-service-purchase-type.csv` (dòng 2026-11 thay bằng
01–30/11); `acc2-forecast.csv` (dòng `forecast_dec`); hai file pivot (sinh lại bằng `summarize.py`, `NOV_DAYS = 30`).
**Vẫn là 01–29/11:** `acc2-m-service-region.csv`, `acc2-m-service-az.csv`, `acc2-m-service-operation.csv`, các file tag
`Component`, `Environment`, `Project`, `Name`. Các mục 1–9 bên dưới giữ nguyên số của S299 (01–29/11); số theo ngày ở đó
dùng 01–28/11 nên không đổi.

## 1. Tóm tắt

- **Tổng theo tháng:** tháng 7 là 105,68 USD (hạ tầng bắt đầu chạy 07/07), tháng 8 là 140,22 USD (4,52 USD/ngày),
  tháng 9 là 134,96 USD (4,50 USD/ngày), tháng 10 là 213,87 USD (6,90 USD/ngày), tháng 11 tính tới 29/11 là 259,82 USD
  (số ước tính; trung bình 01–28/11 là 9,11 USD/ngày).
- **Mức nền hiện tại:** 9,19 USD/ngày (trung bình 22–28/11), tức khoảng 276 USD cho 30 ngày. Mức này bằng mức cuối tháng
  10 (9,18 USD/ngày): phần giảm ngày 01/11 đã bị phần mới từ 06–09/11 bù lại.
- **Dự báo của AWS:** tháng 11 cả tháng 273,71 USD (p80 273,31–274,10). Tháng 12 là 328,13 USD (p80 310,42–345,84),
  cao hơn nhịp thật khoảng 43 USD mà không có sự kiện nào giải thích. Nếu không thêm dịch vụ, tháng 12 nên vào khoảng
  287–292 USD.
- **Thay đổi lớn nhất từ tháng 10 sang tháng 11 (theo USD/ngày):** ECS +0,61 (staff web và TripPlanner web lên ECS, CRM
  chạy đủ tháng); RDS +0,44 (db.t4g.small chạy đủ tháng, backup giữ 14 ngày và snapshot thủ công); WAF +0,43 (ACL
  Cognito, số rule từ 4 lên 14, request gấp 3); Secrets Manager +0,35 (từ khoảng 15 lên 56 secret). Chiều giảm: traffic
  liên AZ giảm khoảng 0,37 USD/ngày từ 01/11 nhờ S3 gateway endpoint; CloudWatch giảm nhờ đợt cắt alarm, log và
  dashboard S263.
- **Nên làm:** tắt detailed metrics của API Gateway stage CIS (khoảng 9,6 USD/tháng, chỉ đổi cấu hình); đóng AA-1195
  bằng bằng chứng ở mục 7; sau pilot đưa thời gian giữ backup RDS từ 14 ngày về mức cũ (khoảng 3,9 USD/tháng); sửa vài
  ghi chú chi phí đã sai; sau 03/12 kéo lại số chốt tháng 11; trong tháng 12 tự xem chi phí theo ngày vì Cost Anomaly
  Detection tạm không báo trong lúc Billing Transfer.

## 2. Dữ liệu đã tải

- **Khi nào, ai, cách nào:** phiên S299, 30/11/2026, Claude Code, chỉ đọc. Script
  [`scripts/fetch_ce.py`](scripts/fetch_ce.py) gọi `aws ce get-cost-and-usage` (mỗi lệnh một dòng, profile
  `aa365-admin`, endpoint Cost Explorer ở `us-east-1`), metric `UnblendedCost`, `NetUnblendedCost`, `AmortizedCost`,
  `UsageQuantity`, theo trang tới hết; thêm hai lệnh `get-cost-forecast`. JSON thô nằm ngoài repo (`.tmp-session/`), chỉ
  CSV được lưu vào repo.
- **Khoảng thời gian:** các view theo tháng và view theo ngày `d-service` lấy từ 01/10/2025 tới 30/11/2026 (không tính
  ngày cuối), nhưng trước tháng 4/2026 không có dòng nào khác 0. View theo ngày theo usage type có hai bản: tháng 10 và
  tháng 11. Dòng có cả bốn metric bằng 0 bị bỏ.
- **Chi phí của lần tải:** tổng 36 request Cost Explorer trong phiên, gồm một lần tải lại sau lỗi `--group-by` (lệnh
  lặp lại cờ này chỉ giữ group cuối), khoảng 0,36 USD.
- **Không có account ID:** repo gốc đang public. [`scripts/to_csv.py`](scripts/to_csv.py) thay mọi dãy 12 chữ số (ví dụ
  trong tên bucket ở tag Name) bằng `<acct>` và dừng lại nếu còn sót.
- **Tháng 11 còn là số ước tính:** Cost Explorer gắn cờ `estimated=true` và còn sửa số của một ngày trong khoảng 48 giờ.
  Ngày 29/11 mới có nửa ngày dữ liệu (4,66 USD). Số chốt tháng 11 cần tải lại sau 03/12.
- **Từ 01/12 có Billing Transfer:** hoá đơn thật là của TrueIDC; acc4 (tài khoản quản lý của công ty) chỉ thấy bản pro
  forma. Số trong báo cáo này là lượng dùng theo giá niêm yết của Cost Explorer, không phải hoá đơn.

| File | Nội dung | Số dòng |
|---|---|---:|
| [`acc2-m-service.csv`](data/acc2-m-service.csv) | Tháng × service | 164 |
| [`acc2-m-service-usage-type.csv`](data/acc2-m-service-usage-type.csv) | Tháng × service × usage type (kèm lượng dùng và đơn vị) | 959 |
| [`acc2-m-service-operation.csv`](data/acc2-m-service-operation.csv) | Tháng × service × operation | 761 |
| [`acc2-m-service-region.csv`](data/acc2-m-service-region.csv) | Tháng × service × region | 290 |
| [`acc2-m-service-az.csv`](data/acc2-m-service-az.csv) | Tháng × service × AZ | 175 |
| [`acc2-m-service-purchase-type.csv`](data/acc2-m-service-purchase-type.csv) | Tháng × service × kiểu mua (On Demand, Spot) | 167 |
| [`acc2-m-record-type.csv`](data/acc2-m-record-type.csv) | Tháng × record type (Usage, Other) | 9 |
| [`acc2-m-tag-app.csv`](data/acc2-m-tag-app.csv) | Tháng × tag `App` | 24 |
| [`acc2-m-tag-app-service.csv`](data/acc2-m-tag-app-service.csv) | Tháng × tag `App` × service | 271 |
| [`acc2-m-tag-component.csv`](data/acc2-m-tag-component.csv) | Tháng × tag `Component` | 8 |
| [`acc2-m-tag-environment.csv`](data/acc2-m-tag-environment.csv) | Tháng × tag `Environment` | 13 |
| [`acc2-m-tag-project.csv`](data/acc2-m-tag-project.csv) | Tháng × tag `Project` | 28 |
| [`acc2-m-tag-name.csv`](data/acc2-m-tag-name.csv) | Tháng × tag `Name` | 176 |
| [`acc2-d-service.csv`](data/acc2-d-service.csv) | Ngày × service (20/04 tới 29/11) | 3321 |
| [`acc2-d-oct-service-usage-type.csv`](data/acc2-d-oct-service-usage-type.csv) | Ngày × service × usage type, tháng 10 | 2915 |
| [`acc2-d-nov-service-usage-type.csv`](data/acc2-d-nov-service-usage-type.csv) | Ngày × service × usage type, 01–29/11 | 4964 |
| [`acc2-d-nov-tag-app.csv`](data/acc2-d-nov-tag-app.csv) | Ngày × tag `App`, 01–29/11 | 233 |
| [`acc2-forecast.csv`](data/acc2-forecast.csv) | Dự báo tháng 11 (cả tháng) và tháng 12 | 2 |
| [`acc2-pivot-service-month.csv`](data/acc2-pivot-service-month.csv) | Bảng xoay service × tháng (sinh từ CSV) | 42 |
| [`acc2-pivot-usage-type-month.csv`](data/acc2-pivot-usage-type-month.csv) | Bảng xoay usage type × tháng, USD và lượng dùng | 394 |

Cột của các file thô: `period`, `key1`, `key2`, `estimated`, `unblended_usd`, `net_unblended_usd`, `amortized_usd`,
`usage_qty`, `usage_unit`. Hai file pivot do [`scripts/summarize.py`](scripts/summarize.py) sinh ra (chỉ đọc file local).

## 3. Tổng theo tháng

| Tháng | Tổng (USD) | Số ngày | USD/ngày | So tháng trước (USD/ngày) |
|---|---:|---:|---:|---:|
| 04 tới 06/2026 | 0,00 | | | Chỉ vài dòng dưới 0,01 USD |
| 07/2026 | 105,68 | 31 | 3,41 | Hạ tầng chạy từ 07/07; 10–31/07 trung bình 4,38 |
| 08/2026 | 140,22 | 31 | 4,52 | +33 % (chủ yếu do tháng 7 thiếu ngày) |
| 09/2026 | 134,96 | 30 | 4,50 | −1 % |
| 10/2026 | 213,87 | 31 | 6,90 | +53 % |
| 11/2026 (01–29, ước tính) | 259,82 | 29 | 8,96 (01–28: 9,11) | +30 % (dùng 01–28: +32 %) |
| **Tổng 04/2026 tới 29/11/2026** | **854,55** | | | |

`NetUnblendedCost` bằng `UnblendedCost` ở mọi tháng: acc2 không có dòng credit. Không có dòng Tax (reseller xuất thuế
ngoài Cost Explorer). Dòng `Other` duy nhất là 3,00 USD ngày 15/11 (Amazon Registrar, xem mục 4.15).

Theo tuần trong tháng 11: 01–07/11 là 8,45 USD/ngày, 08–14/11 là 9,18, 15–21/11 là 9,63 (có 3,00 USD Registrar),
22–28/11 là 9,19.

## 4. Theo service

USD theo tháng. Cột "T10/ngày" chia cho 31. Cột "T11/ngày" là trung bình 01–28/11 (bỏ ngày 29 chưa đủ số), lấy từ
`acc2-d-service.csv`; bảng trong `summarize.py` chia cho 29 nên thấp hơn khoảng 1–2 %.

| Service | T7 | T8 | T9 | T10 | T11 (01–29) | T10/ngày | T11/ngày | Δ/ngày | Δ % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Amazon Elastic Container Service | 16,33 | 21,54 | 21,13 | 54,92 | 67,85 | 1,772 | 2,378 | +0,606 | +34 % |
| Amazon Elastic Load Balancing | 28,37 | 37,61 | 36,41 | 37,82 | 35,65 | 1,220 | 1,250 | +0,030 | +2 % |
| Amazon Relational Database Service | 16,41 | 20,82 | 20,39 | 30,80 | 40,77 | 0,993 | 1,436 | +0,442 | +45 % |
| AWS WAF | 7,38 | 9,37 | 9,46 | 12,09 | 23,43 | 0,390 | 0,819 | +0,430 | +110 % |
| AWS Secrets Manager | 2,66 | 3,61 | 4,42 | 11,72 | 20,73 | 0,378 | 0,726 | +0,348 | +92 % |
| AmazonCloudWatch | 5,26 | 6,92 | 7,86 | 19,90 | 15,22 | 0,642 | 0,533 | −0,109 | −17 % |
| Amazon ElastiCache | 12,96 | 16,37 | 15,84 | 15,77 | 12,06 | 0,509 | 0,422 | −0,086 | −17 % |
| Amazon Virtual Private Cloud | 8,81 | 11,17 | 10,81 | 11,17 | 10,29 | 0,360 | 0,361 | 0,000 | 0 % |
| Amazon EC2 Container Registry (ECR) | 0,24 | 0,42 | 0,47 | 1,06 | 4,28 | 0,034 | 0,151 | +0,117 | +343 % |
| AWS Key Management Service | 0,00 | 0,00 | 0,00 | 1,00 | 4,04 | 0,032 | 0,141 | +0,109 | +339 % |
| Amazon Elastic Compute Cloud - Compute | 2,91 | 3,72 | 3,98 | 4,06 | 3,55 | 0,131 | 0,125 | −0,007 | −5 % |
| Amazon API Gateway | 0,07 | 0,12 | 0,38 | 2,43 | 3,52 | 0,079 | 0,124 | +0,046 | +58 % |
| Amazon CloudFront | 0,00 | 0,00 | 0,00 | 0,37 | 3,44 | 0,012 | 0,122 | +0,110 | +930 % |
| Amazon Simple Storage Service | 0,13 | 0,21 | 0,23 | 1,33 | 3,29 | 0,043 | 0,114 | +0,071 | +166 % |
| EC2 - Other | 3,31 | 3,21 | 3,44 | 7,37 | 3,19 | 0,238 | 0,112 | −0,125 | −53 % |
| Amazon Registrar | 0,00 | 0,00 | 0,00 | 0,00 | 3,00 | 0,000 | 0,107 | +0,107 | mới, một lần |
| Amazon Cognito | 0,00 | 0,00 | 0,00 | 0,56 | 2,01 | 0,018 | 0,069 | +0,051 | +283 % (xem 4.13) |
| Amazon Bedrock | 0,47 | 4,52 | 0,00 | 0,40 | 1,28 | 0,013 | 0,045 | +0,032 | +243 % |
| Amazon Route 53 | 0,00 | 0,00 | 0,00 | 0,22 | 1,05 | 0,007 | 0,037 | +0,030 | +427 % |
| AWS Cost Explorer | 0,00 | 0,02 | 0,08 | 0,68 | 0,60 | 0,022 | 0,020 | −0,002 | −7 % |
| Amazon Location Service | 0,00 | 0,00 | 0,00 | 0,00 | 0,32 | 0,000 | 0,012 | +0,012 | mới, một lần |
| Palmyra X5 (Amazon Bedrock Edition) | 0,37 | 0,58 | 0,00 | 0,00 | 0,00 | 0,000 | 0,000 | 0,000 | |
| Khác (SES, Cohere Embed 4, Lambda, SQS và các dòng 0 USD) | 0,00 | 0,00 | 0,03 | 0,21 | 0,25 | 0,007 | 0,009 | +0,002 | |
| **Tổng** | **105,68** | **140,22** | **134,96** | **213,87** | **259,82** | **6,899** | **9,113** | **+2,214** | **+32 %** |

Các mục dưới đây đi theo thứ tự số tiền thay đổi. Mỗi mục: thay đổi (USD và lượng dùng), vì sao (bằng chứng), mức độ
chắc chắn, nên làm gì.

### 4.1 Amazon Elastic Container Service (ECS)

- **Tháng 9 sang tháng 10: 0,704 lên 1,772 USD/ngày (+152 %).** Fargate x86 on-demand tăng từ 362,5 lên 818,1 vCPU-giờ;
  có thêm ARM on-demand 53,5 vCPU-giờ và Spot ARM 82,3 vCPU-giờ. Mỗi bậc theo ngày khớp với một service mới chạy 24/7:
  - 05/10: worker CIS, 0,5 vCPU / 1 GB on-demand, thêm 12 vCPU-giờ/ngày (Infra 75e79406, #80, AA-651; log S210).
  - 14/10: Booking api, 0,25 vCPU (Infra cd2cf4da, #96; log S235 "Booking live").
  - 23/10: CRM api ARM64 0,25 vCPU on-demand (Infra cf5cf2df, #303).
  - 24/10: CRM web, Fargate Spot ARM64 (Infra 4ed6fedd, #335).
  - 26/10: service Content studio, thêm một task Spot ARM (Infra 74df0ec0, #407).
- **Tháng 10 sang tháng 11: 1,772 lên 2,378 USD/ngày (+34 %).** Spot ARM tăng từ 82,3 lên 725,0 vCPU-giờ (1,12 lên
  10,00 USD); ARM on-demand từ 53,5 lên 171,8 vCPU-giờ; x86 on-demand chỉ nhích từ 818 lên 869 vCPU-giờ. Các bậc:
  - 04/11: gỡ service Content studio riêng, gộp vào CRM web (Infra 7b0dce71, #659, AA-1036).
  - 06/11: staff web (CIS admin, Booking admin) lên ECS, mỗi app 0,25 vCPU Spot ARM, thay Vercel (Infra 965fb4cf, #698;
    AA-911; log S272).
  - 08/11: TripPlanner web lên ECS, 0,5 vCPU / 1 GB Spot ARM (Infra f055682e, #722).
  - Từ 09/11 Spot ARM đứng ở 30 vCPU-giờ/ngày, đúng bằng 1,25 vCPU (CRM web 0,25 + hai staff web 0,5 + TripPlanner
    web 0,5). Mức 20–28/11 là 2,41–2,47 USD/ngày, tức khoảng 73 USD cho 30 ngày.
- **On-demand và Spot:** tháng 11 phần On Demand là 57,85 USD, Spot là 10,01 USD. Phần x86 on-demand (CIS api, CIS worker,
  Booking api) khoảng 1,72 USD/ngày, tức khoảng 52 USD/tháng. Báo cáo S248 (dòng 100) viết "Tất cả trên Fargate Spot,
  x86": câu này sai. Terraform đặt task đầu tiên trên FARGATE on-demand, chỉ task dư mới lên Spot (`modules/ecs/main.tf`
  phần capacity provider của api và worker; `modules/environment/booking.tf` dòng 471).
- **Chắc chắn:** cao.
- **Nên làm:** không đổi gì. Đây là mức nền mới theo kế hoạch (dời Vercel sang ECS). Không đổi x86 on-demand sang ARM
  hay Spot, theo chủ trương ổn định hơn khoản tiết kiệm nhỏ (S284).

### 4.2 AWS WAF

- **Thay đổi:** 12,09 USD tháng 10 (0,390 USD/ngày) lên 23,43 USD tháng 11 (0,819 USD/ngày, +110 %). Web ACL từ 1,23
  lên 1,90 ACL-tháng (2 ACL cả tháng 11). Rule từ 5,24 lên 11,75 rule-tháng; theo ngày: 4 rule tới 21/10, 9 rule từ
  25/10, 10 từ 06/11, 12–13 từ 08–09/11, 14 từ 22/11. Request từ 1,15 triệu lên 3,56 triệu (0,69 lên 2,13 USD); từ
  10/11 các ngày làm việc có 105–256 nghìn request/ngày.
- **Vì sao:**
  - ACL thứ hai `aa-identity-dev-pools` cho Cognito bật ngày 25/10 (Infra c15732e2, #360; log S250). Tháng 11 ACL này
    tốn 8,57 USD (tag `identity`).
  - Rule tăng theo từng commit: 06/11 rate rule cho staff web (Infra 965fb4cf, #698); 08/11 dời rule TripPlanner web vào
    ACL của ALB (Infra 5d85390b, #726); 21/11 rate rule theo viewer trên đường CloudFront của host CRM (Infra 90efefa0,
    #954). Hai commit #774 (11/11) và #790 (12/11) không làm đổi số rule tính tiền; #774 chỉ khớp với 1.708 lượt
    ChallengeServed.
  - Request tăng: nhiều khả năng do staff web và TripPlanner web giờ đi qua ALB/WAF thay vì Vercel, nhưng staff web đã
    sau ALB từ 06/11 còn request chỉ nhảy từ 10/11, nên phần này chưa chứng minh được.
- **Chắc chắn:** cao cho ACL và rule; trung bình cho request.
- **Nên làm:** theo dõi. Phí cố định khoảng 24 USD/tháng cho 2 ACL và 14 rule, cộng khoảng 0,6 USD mỗi triệu request.
  Không gộp hay bớt rule: mỗi rule 1 USD/tháng và là lớp bảo mật đã duyệt. Xem số request trong báo cáo tháng.

### 4.3 Amazon Relational Database Service (RDS)

**Instance.** Ngày 15/10 đổi db.t3.micro (0,576 USD/ngày) sang db.t4g.small (1,032 USD/ngày), tức +0,456 USD/ngày,
khoảng +13,7 USD/tháng. Ngày 15/10 có 7,7 giờ t3.micro và 16,3 giờ t4g.small (đổi khoảng 14:44 giờ Việt Nam). Tháng 11
có 684 giờ t4g.small, 29,41 USD. Đây là quyết định E5 trong đợt review dữ liệu S237
(`docs/audits/2026-10-14-S237-lane-backlog/00-orchestrator-journal.md` dòng 53), AA-824 reboot để có max_connections
181 cho các app dùng chung DB (log S237 dòng 17 và 102; Infra 67f4038a, #121). Thêm 11,2 giờ db.t4g.micro (0,23 USD)
là instance tạm của các lần diễn tập restore: 17/10 (S241 D-10) và 23–24/10 (AA-829, log S249). Chắc chắn: cao. Nên
làm: không, size đã duyệt.

**Backup (RDS:ChargedBackupUsage, phần backup vượt mức miễn phí bằng dung lượng DB).**

| | Tháng 9 | Tháng 10 | Tháng 11 |
|---|---:|---:|---:|
| GB-tháng tính phí | 3,67 | 24,27 | 91,93 |
| USD | 0,35 | 2,31 | 8,73 |

Theo ngày: 0,045 USD (22/10), 0,228 (31/10), 0,246 (06/11), 0,375 (13/11), đỉnh 0,386 (24/11, khoảng 122 GB tính phí),
rồi về 0,228 USD/ngày (khoảng 72 GB) từ 27/11. Mức hiện tại khoảng 6,8 USD/tháng, lúc đỉnh khoảng 11,6 USD/tháng.

- **Vì sao:**
  - Retention backup tự động tăng từ 7 lên 14 ngày ngày 06/11 cho đợt pilot (Infra 5670046e, #694; ADR 0019 d16). Lượng
    tính phí tăng từ 2,586 (06/11) lên 3,952 GB-tháng/ngày (13/11) rồi đi ngang từ 14/11, đúng 7 ngày thêm. Phần này
    khoảng +41 GB, tức khoảng +0,13 USD/ngày, khoảng 3,9 USD/tháng. Commit ghi ước tính "under 1 USD a month": ước tính
    đó sai.
  - Snapshot thủ công giữ 30 ngày: snapshot trước mỗi wave S1 (`aa-cis-dev-db-pre-s1-*`, khoảng 20 bản từ 24/10; log
    S249, S250), snapshot trước migration destructive của DB Migrate (`db-migrate.yml` gắn `aa:retain-until` 30 ngày),
    snapshot trước khi xoá dữ liệu (AA-991 ngày 27/10, erasure 14–15/11). Bước tăng 24–31/10 nhiều khả năng do snapshot
    wave S1, nhưng chưa tách được.
  - Giảm 25–26/11 sau khi xoá snapshot: S290 (24/11) xoá 22 bản pre-s1, S292 (25/11) xoá `db-migrate-tp-018` và
    `aa-cis-dev-db-pre-s253-aa991-cleanup`, Lambda hết hạn tự xoá `db-migrate-281`. Mức giảm 0,158 USD/ngày.
- **Chắc chắn:** cao cho phần retention 14 ngày và phần giảm sau khi xoá; trung bình cho phần snapshot wave.
- **Nên làm:** sau pilot, đưa retention về như trước, tiết kiệm khoảng 3,9 USD/tháng (trần thô 5,7 USD nếu về mức tháng
  10). Tuỳ chọn: rút hạn snapshot thủ công từ 30 xuống 14 ngày vì PITR đã giữ 14 ngày (ước thô 3–5 USD/tháng). Sửa ước
  tính chi phí trong ADR 0019 d16 / ghi chú #694 thành khoảng 4–12 USD/tháng.

### 4.4 AWS Secrets Manager

- **Thay đổi:** số secret trung bình theo tháng: 11,0 (tháng 9, 4,40 USD), 28,7 (tháng 10, 11,48 USD), khoảng 52,6
  (tháng 11, 20,36 USD cho 29 ngày). Theo ngày: khoảng 15 secret (01–11/10), khoảng 31 (18/10), khoảng 50 (26/10),
  48–51 đầu tháng 11, 56 từ 14/11 (0,747 USD/ngày, khoảng 22,4 USD/tháng). API request: 4.332, 47.898 rồi 75.382 (0,02,
  0,24 rồi 0,38 USD).
- **Vì sao:** mỗi app và mỗi role có secret riêng theo chủ trương tách quyền (X1 S18/S19, AA-860; register AA-878). Sổ
  `docs/security/secrets-register.md` ghi 29 secret live ngày 19/10 (S244), 49 live ngày 25/10 (S250); hiện có 54 secret
  `keep` + 2 `open-item` = 56, khớp với 56 secret suy từ chi phí ngày. Trong đó 15 secret tài khoản E2E (10 cái
  `crm/dev/e2e-test-*`, 5 cái `aa-cis/dev/e2e-*`), khoảng 6 USD/tháng. Cuối tháng 11: S297 tạo secret do RDS tự quản
  (28/11) và lên lịch xoá secret DSN master cũ (cửa sổ xoá tới 05/12), nên số secret không tăng.
- **Chắc chắn:** cao (số secret khớp sổ register). Riêng đợt tăng 12–17/10 (khoảng +13 secret) chưa gắn được với commit cụ
  thể.
- **Nên làm:** không gấp. Tuỳ chọn: gộp 10 secret `crm/dev/e2e-test-*` thành 1 secret JSON, tiết kiệm khoảng 3,6
  USD/tháng, chỉ làm khi tiện đụng tới E2E. Không xoá secret E2E. Ý S7 của S248 (chuyển secret tĩnh sang SSM) chưa nên
  làm vì mất rotation.

### 4.5 AmazonCloudWatch

| Usage type / operation | T9 | T10 | T11 |
|---|---:|---:|---:|
| CW:MetricMonitorUsage (custom metric) | 2,25 | 8,22 | 9,87 |
| trong đó MetricStorage:AWS/ApiGateway | 1,95 | 5,08 | 9,26 |
| trong đó MetricStorage (AA/*) | 0,00 | 2,74 | 0,02 |
| CW:AlarmMonitorUsage | 1,68 | 5,08 | 3,27 |
| DashboardsUsageHour-Basic | 2,40 | 2,32 | 0,00 |
| VendedLog-Bytes (VPC flow log) | 0,87 | 1,79 | 0,38 |
| VendedLog-Bytes-WAFLogs | 0,56 | 1,19 | 0,21 |
| DataProcessing-Bytes | 0,10 | 0,98 | 1,42 |
| DataScanned-Bytes (Logs Insights) | 0,00 | 0,27 | 0,00 |

- **Tháng 9 sang tháng 10: 0,262 lên 0,642 USD/ngày (+145 %).** Alarm tăng từ 18 lên 51,9 alarm-tháng (101 alarm ngày
  01/11) theo các lane CRM, identity, Booking, TripPlanner (ví dụ Infra 87034f30, cfe98b89, d024a49a; báo cáo S248
  dòng 104). Custom metric tăng 5,97 USD, trong đó 3,14 USD là detailed metrics của API Gateway và chỉ 2,74 USD là metric
  AA/*. Log tăng vì flow log và WAF log ghi mọi request, giữ 365 ngày. 40 GB Logs Insights là các lượt điều tra log; đỉnh
  22,8 GB ngày 16/10 chưa rõ nguyên nhân (một lượt quét log WAF 30 ngày không ra được 22,8 GB).
- **Ngày 01/11, đợt cắt S263 (Infra dcbca607, #586):** còn 27 alarm, 0 dashboard, flow log chỉ ghi REJECT, WAF log chỉ
  giữ BLOCK/COUNT/CAPTCHA/CHALLENGE, cả hai giữ 30 ngày. Kết quả: alarm 5,08 xuống 3,27 USD; log vended (flow + WAF) từ
  0,096 xuống 0,020 USD/ngày (khoảng −2,3 USD/tháng); dashboard `aa-cis-dev-pipeline` −2,3 USD/tháng. Chắc chắn: cao.
- **Alarm đang tăng lại:** 0,100 USD/ngày (03/11), 0,117 (từ 09/11), 0,133 (21/11), 0,143 (22–28/11), tức khoảng 4,3
  USD/tháng, cao hơn mục tiêu 3,00 USD của đợt cắt. Bậc tăng khớp các commit thêm alarm: #675 (05/11, CRM SLO), #829
  (13/11, TripPlanner not-run), #961 và #968 (21/11, 5 alarm severity/coverage). Chắc chắn: cao.
- **Khoản lớn nhất: detailed metrics của API Gateway stage CIS.** MetricStorage:AWS/ApiGateway tăng đều: 0,74 (tháng 7),
  1,35 (tháng 8), 1,95 (tháng 9), 5,08 (tháng 10), 9,26 USD (tháng 11, 30,9 metric-tháng), bằng 61 % CloudWatch tháng
  11. Nguyên nhân: `accounts/aa365/main.tf` dòng 408 đặt `enable_execution_logging = true # AA-272 diagnostic only` (Infra
  1eed1a45, 10/07, #11), và `modules/api_gateway/main.tf` dòng 754 dùng cờ này cho `metrics_enabled` của mọi
  resource-method. Mỗi route mới có traffic thêm khoảng 5 metric (comment ở dòng 765), nên khoản này tăng theo số route
  (#209, #247, #333, #358, #635, #841). Đợt cắt S263 chỉ tính metric AA/* và bỏ sót namespace này. Alarm 5xx dùng metric
  ALB (`alert_severity.tf` dòng 302), trang ops trong CIS chỉ đọc metric cấp API (ApiName + Stage, miễn phí). Chắc chắn:
  cao.
- **DataProcessing-Bytes** (phí ingest log group thường) tăng từ 0,98 lên 1,42 USD (1,47 lên 2,12 GB), đều theo ngày,
  không có đỉnh: chưa rõ nguyên nhân (có thể log ECS của service mới cộng execution log INFO của API Gateway).
- **Tháng 7 sang tháng 8** (+1,6 USD/tháng): phần metric khớp cờ detailed metrics nói trên; alarm tăng gấp đôi trong tháng
  8 (8,9 lên 17,0 alarm-tháng): chưa rõ nguyên nhân.
- **Nên làm:** đặt `metrics_enabled = false` cho stage CIS (stage defaults và override content), vẫn giữ execution
  logging. Tiết kiệm khoảng 9,6 USD/tháng (9,26 USD trong 29 ngày) và chặn khoản này tăng tiếp theo số route. Đây là đổi
  cấu hình, không đổi kiến trúc, không ảnh hưởng alarm hay trang ops. Khi thêm alarm mới, ghi chi phí 0,10 USD mỗi alarm
  vào PR.

### 4.6 EC2 - Other và Amazon Elastic Compute Cloud - Compute (NAT instance)

- **EC2 - Other:** 3,44 USD (tháng 9), 7,37 (tháng 10), 3,19 (tháng 11); 0,238 xuống 0,112 USD/ngày. Gần như toàn bộ phần
  tăng giảm là traffic liên AZ phía NAT instance (USW1-DataTransfer-Regional-Bytes 4,49 USD tháng 10, 0,46 USD tháng 11),
  xem mục 7. Tag Name `aa-cis-dev-nat-instance`: 4,13 (tháng 9), 8,55 (tháng 10), 4,01 USD (tháng 11).
- **Ổ EBS gp3 30 GB** (ổ root của NAT instance, tag `nat-instance-root`): phẳng 2,88 USD/tháng. Ổ lớn vì instance NAT đang
  chạy được dựng từ image ECS-optimized (`modules/vpc/main.tf` dòng 71–73) và `ignore_changes = [ami]` giữ instance cũ.
  Nên làm: khi nào thay NAT có chủ đích (đợt allow-list, Infra 4b17f5d9, #1051) thì cho ổ root khoảng 8 GB, tiết kiệm
  khoảng 2,1 USD/tháng. Không thay NAT riêng vì khoản này (mất mạng ra ngoài trong lúc thay).
- **NAT Gateway 20 giờ trong tháng 7** (0,96 USD, tag `aa-cis-dev-nat`): khoản một lần lúc dựng hạ tầng 07–08/07. Commit
  dựng hạ tầng 8a31ac36 không có NAT Gateway, nên nguồn gốc 20 giờ này chưa rõ. Từ tháng 8 không còn.
- **EC2 - Compute:** NAT instance t4g.nano phẳng 744 giờ/tháng (3,72 USD); tháng 11 là 683,6 giờ chỉ vì ngày 29 chưa đủ.
  Tháng 9 thêm 30 giờ t3.micro (0,37 USD) là bastion tạm cho audit G0, đã terminate 17/09 (AA-602, log S186). Data out
  của NAT 3,81 GB (tháng 10) và 1,42 GB (tháng 11). Chắc chắn: cao. Nên làm: không.

### 4.7 Amazon ElastiCache

- **Thay đổi:** giờ node vẫn đủ 24 giờ/ngày, không ngày nào tắt. Giá giờ giảm từ 0,022 xuống 0,0176 USD từ 26/10: 0,528
  USD/ngày (tháng 9 và 01–23/10) xuống 0,422 USD/ngày (26/10 tới 28/11), khoảng −3,2 USD/tháng. Ngày 24/10 tính 28 giờ,
  25/10 tính 27 giờ vì node cũ và group mới chạy chồng vài giờ.
- **Vì sao:** AA-874 (S250) thay node Redis thường bằng replication group Valkey (TLS, AUTH, mã hoá at-rest), vẫn
  cache.t3.micro; Valkey rẻ hơn khoảng 20 % mỗi giờ node (Infra 902fb8ff #354, 05b35a76 #372, 99cb15ad #373).
- **Chắc chắn:** cao. **Nên làm:** không. Không đổi sang cache.t4g.micro (chỉ 2–3 USD/tháng).

### 4.8 Amazon EC2 Container Registry (ECR)

- **Tổng:** 0,47 (tháng 9), 1,06 (tháng 10), 4,28 USD (tháng 11); 0,034 lên 0,151 USD/ngày.
- **Lưu trữ:** 4,74, 10,57 rồi 36,83 GB-tháng (0,47, 1,06 rồi 3,68 USD). Theo ngày: khoảng 6 GB đầu tháng 10, khoảng
  37 GB ngày 31/10, đỉnh khoảng 48 GB ngày 02/11, rồi khoảng 27 GB ngày 28/11. Gần như toàn bộ là repo CIS (tag `cis`).
  Infra 8bce037f (17/10, #171) đổi lifecycle sang giữ 30 image `dev-<sha>` (trước đó 10 image); commit ước "+0,7
  USD/month" và comment ghi "~13 GB", thực tế 27–48 GB. Dung lượng bắt đầu leo từ 18–19/10, sau commit này. Kích thước
  mỗi image chưa đo; lý do bước tăng 28–31/10 và lý do giảm từ 02/11 tới 28/11 chưa rõ. Chắc chắn: trung bình.
- **Data out từ 21/11:** 6,18 GB ra internet (0,556 USD) + 2,04 GB sang us-west-2 và us-east-1 (0,041 USD), tổng 0,597
  USD cho 21–28/11, tức 0,075 USD/ngày, khoảng 2,2 USD/tháng. Nguyên nhân: job quét image hằng đêm (Infra 057ffdd5,
  #960, AA-1164; log S287) kéo image về runner GitHub nằm ngoài AWS. Workflow đã chỉ kéo digest mới (24/11 và 28/11
  không có data out ra internet), nên "chỉ quét digest mới" không tiết kiệm thêm. Comment chi phí ở
  `infra/AA-CIS-Infra/.github/workflows/image-scan.yml` dòng 35–37 giả định nằm trong free tier 100 GB nên 0 USD: sai trên
  acc2 (xem 4.17). Nguồn 2,04 GB sang region khác: chưa rõ nguyên nhân. Chắc chắn: cao cho data out ra internet.
- **Nên làm:** sửa comment chi phí trong `image-scan.yml` (khoảng 2 USD/tháng, không có free tier) và chấp nhận mức này.
  Tuỳ chọn: giữ 15 thay vì 30 image CIS, tiết kiệm khoảng 1,5–2 USD/tháng nhưng ít bản rollback hơn; không ưu tiên.

### 4.9 AWS Key Management Service (KMS)

- **Thay đổi:** 0 khoá tới 22/10, 3 khoá từ 24/10, 4 từ 29/10, 5 từ 25/11. Tháng 10 là 0,97 key-tháng (1,00 USD cả
  service), tháng 11 là 3,98 key-tháng (4,04 USD); request từ 7.848 lên 22.045. Từ 25/11 mức nền khoảng 5 USD/tháng.
- **Vì sao:** ba khoá CRM data/ingest/seal (Infra ac25d9a6, #294, 23/10); khoá CloudTrail (Infra 8527dd25, #468, 28/10,
  tag `shared`); khoá tài khoản ngân hàng nhà cung cấp của Booking (Infra de617246, #984, 24/11). Request tăng vì vault
  CRM bọc data key theo tenant (log S249).
- **Chắc chắn:** cao. **Nên làm:** không, khoá là phần bắt buộc của thiết kế mã hoá.

### 4.10 Amazon CloudFront

- **Thay đổi:** bắt đầu có phí từ 21/10. 0,37 USD (tháng 10) lên 3,44 USD (tháng 11); 0,041 USD/ngày (21/10–07/11) lên
  0,145 USD/ngày (08–28/11). Request HTTPS vùng US từ 130 nghìn lên 1,26 triệu; data out vùng US từ 1,17 lên 22,72 GB
  (1,93 USD); CloudFront Functions từ 24,5 nghìn lên 520 nghìn lần chạy. Ngày làm việc có đỉnh (11/11 là 0,34 USD với 141
  nghìn request), cuối tuần chỉ 0,01–0,02 USD.
- **Vì sao:** 7 distribution: CDN ảnh `img.lumiguides.it.com` (Infra f5a75d57, 21/10), host CRM partner (Infra 110236b1,
  22/10), host CRM client (82472851, 24/10), host CRM agency (74df0ec0, 26/10), TripPlanner web (f055682e, 08/11),
  TripPlanner agency (cb37dd5a, 15/11), trang thương mại (7e9db437, 29/11). 82 % tiền tháng 11 thuộc tag `crm` (2,83 USD,
  chủ yếu `aa-crm-dev-agency-cdn` 2,60 USD). Request CRM gấp 9 lần (187 nghìn lên 1,70 triệu): chưa rõ nguyên nhân (có
  thể traffic kiểm thử, smoke hoặc bot; chưa đo theo distribution).
- **Chắc chắn:** cao cho ngày bắt đầu của từng distribution; thấp cho lý do request tăng.
- **Nên làm:** theo dõi; khoảng 3,6–4,5 USD/tháng, tăng theo mức dùng.

### 4.11 Amazon Simple Storage Service (S3)

- **Thay đổi:** 0,23 (tháng 9), 1,33 (tháng 10), 3,29 USD (tháng 11); 0,043 lên 0,114 USD/ngày. Tháng 11 gồm:
  Requests-Tier1 1,78 USD (323 nghìn request, gấp 3,7 lần 88 nghìn của tháng 10; PutObject 74 nghìn lên 275 nghìn),
  DataTransfer-Out 0,70 USD (7,75 GB), TimedStorage 0,63 USD (24,4 GB-tháng, tháng 10 là 10,1), Tier2 0,17 USD. Dung lượng
  khoảng 15,5 GB (31/10) lên 34,3 GB (29/11), có bước +3,2 GB ngày 22/11. Tier1 mỗi ngày: 1–2 nghìn đầu tháng 10, 5,9 nghìn
  ngày 28/10, 7–20 nghìn trong tháng 11.
- **Vì sao:**
  - Bucket bronze của CIS là nguồn lớn nhất: 0,43 lên 1,30 USD. Bước +3,2 GB ngày 22/11 khớp lần lưu `archive/repo-media/`
    và `archive/repo-backups/` ngày 21/11 (AA-1161, log S287). Ai ghi khoảng 200 nghìn request mỗi tháng vào bucket
    này: chưa rõ nguyên nhân.
  - Hai bucket audit CRM (Object Lock, versioned) mỗi cái 0,008 lên 0,23 USD, ghi theo cặp, sau khi có audit export CRM-07
    (Infra 8d517bd6, #342, 24/10).
  - Trail CloudTrail đổi sang đa vùng ngày 28/10 (Infra 8527dd25, #468) trùng bước nhảy Tier1 28–29/10, nhưng S3 tag
    `shared` chỉ tăng 0,13 lên 0,32 USD, nên chỉ giải thích được nhiều nhất khoảng 0,2 USD.
- **Chắc chắn:** trung bình cho dung lượng; thấp cho request.
- **Nên làm:** theo dõi. Nếu tháng 12 Tier1 vẫn tăng, lấy số request theo bucket bằng cách miễn phí (Storage Lens bản
  free, hoặc đọc log sẵn có) để biết bucket nào ghi nhiều.

### 4.12 Amazon API Gateway

- **Thay đổi:** 0,38 (tháng 9), 2,43 (tháng 10, 0,079 USD/ngày), 3,52 USD (tháng 11, 0,124 USD/ngày). Request REST:
  51 nghìn, 349 nghìn rồi 707 nghìn (0,18, 1,22 rồi 2,48 USD). Theo ngày: khoảng 15 nghìn/ngày đều đặn trong 01–04/11, rồi
  25–45 nghìn vào ngày làm việc từ 10/11. Data out 13,13 GB (tháng 10, 1,18 USD) xuống 9,51 GB (tháng 11, 0,86 USD). HTTP
  API (TripPlanner) 154 nghìn, 28 nghìn rồi 158 nghìn request; tăng dần từ 09/11 rồi ổn định 5,6–8,6 nghìn/ngày từ 13/11.
  85 % tiền tháng 11 thuộc tag `cis`.
- **Vì sao:** data out tháng 10 có đỉnh ở các ngày chạy lại pipeline (03, 08, 10, 13/10; trùng ngày, xem mục 6). Mức nền
  khoảng 15 nghìn request/ngày từ 25/10: S265 nghi CRM gọi CIS API server-to-server qua host public ("likely but not
  proven"); Content studio gộp vào CRM web từ 04/11 vẫn gọi CIS API `/v1/*`. Bước tăng ngày làm việc từ 10/11 (cùng ngày
  với WAF request): chưa rõ nguyên nhân. Mức HTTP API của TripPlanner từ 09/11: chưa rõ nguyên nhân.
- **Chắc chắn:** trung bình cho mức nền; thấp cho bước 10/11.
- **Nên làm:** theo dõi, khoảng 3,6 USD/tháng. Nếu cần chốt nguồn thì đọc execution log sẵn có theo route trong một ngày
  (gần 0 USD).

### 4.13 Amazon Cognito

- **Thay đổi:** phí token M2M bắt đầu từ 23/10: 248 token (0,56 USD) trong tháng 10, 892 token (2,01 USD) trong tháng 11,
  12–56 token/ngày. Theo tháng là +260 %, nhưng tháng 10 chỉ có 9 ngày chạy: theo ngày có hoạt động là khoảng 0,062
  USD/ngày (23–31/10) lên 0,069–0,075 USD/ngày, chỉ +12–20 %. MAU 29 lên 40, vẫn 0 USD.
- **Vì sao:** pool M2M tạo ở S248 (Infra #293/#300/#302, 23/10) cho CRM lấy token gọi CIS. Client trong
  `apps/AA-Partner/api/app/cis/m2m.py` cache token theo scope và làm mới trước hạn 300 giây, nên số token tăng theo số
  scope (cis.catalog/read #333, cis.tenant/read #358, cis.tenant/addons #677, tripplanner.leads/deliver #721…) và số lần
  restart. Ở S278 tech lead đồng ý mức khoảng 1 USD/tháng; thực tế khoảng 2 USD/tháng. Chưa có số đếm token theo scope.
- **Chắc chắn:** trung bình. **Nên làm:** theo dõi; dưới 2 USD/tháng, không ưu tiên.

### 4.14 Amazon Bedrock trên acc2

- **Tháng 8 sang tháng 9:** Bedrock từ 4,52 USD (Nova Pro 2,88 USD cho 2,80 triệu token vào + 1,64 USD cho 398 nghìn token
  ra) và Palmyra X5 0,58 USD về 0, khi mọi lời gọi LLM chuyển sang acc3 (AA-296/AA-397; báo cáo S248 dòng 91 và 95). Từ
  S278, LLM chạy trên acc1, acc3 xếp sau. Chắc chắn: cao.
- **Tháng 10 sang tháng 11:** 0,40 lên 1,28 USD. Guardrail dò thông tin nhạy cảm 3.662 lên 8.654 text unit (0,37 lên 0,87
  USD): mức đều 260 unit/ngày khớp job scrub corpus hằng đêm của AA-Partner (`scrub-corpus.yml` cron hằng đêm), các ngày
  520/780 unit là lượt chạy lại (ví dụ 20/11, log S286). Llama 4 Maverick 0,34 USD chỉ trong ngày 12/11, trùng ngày đo
  AA-1048 R1 (log S278; trùng ngày, chưa chắc). Nova Lite 0,04 USD (bậc dự phòng judge, mig 333). Cohere Embed 4 giảm từ
  0,14 xuống 0,05 USD. Chắc chắn: trung bình.
- **Nên làm:** không; khoảng 1,3 USD/tháng.

### 4.15 Amazon Route 53, Amazon Registrar, Amazon Location Service

- **Route 53:** 0,22 USD (tháng 10) lên 1,05 USD (tháng 11). 2 hosted zone: public `lumiguides.it.com` (Infra 82b798e8,
  #113, 15/10) và private `db.dev.internal` (Infra 53f98f2a, #308, 23/10). Tháng 11 là tháng đầu tính đủ 1,00 USD, trừ
  vào ngày 01 mỗi tháng. DNS query 99,9 nghìn lên 181,7 nghìn. Chắc chắn: cao. Phí cố định.
- **Amazon Registrar:** 3,00 USD ngày 15/11 (1 tên miền), dòng record type `Other` duy nhất. Đây là tên miền thử mua mới
  cho test sub-domain của AA-1090 (log S281 dòng 31 và 133, cùng ngày 15/11), không phải gia hạn như báo cáo S294 ghi.
  Tên miền chính vẫn ở Namecheap. Chắc chắn: cao. Nên làm: sửa chữ "renewal" trong báo cáo S294; kiểm tên miền thử đã tắt
  auto-renew chưa (3 USD/năm).
- **Amazon Location Service:** 0,32 USD ngày 04/11 cho 81 lượt (Places-Stored, us-west-2). Đây là phép thử AA-1043 so
  Amazon Location với Geoapify, kết luận giữ Geoapify (log S267 dòng 47; `docs/audits/2026-11-04-S267-geo-location-trial/`).
  Tháng 10 có 79 lượt nhưng 0 USD (14/10). Chắc chắn: cao. Nên làm: không; lần thử sau nên gắn tag App cho bên gọi.

### 4.16 Elastic Load Balancing và Amazon Virtual Private Cloud (IPv4): đối chứng, không đổi

- **ELB:** 1,220 USD/ngày (tháng 10) và 1,250 USD/ngày (tháng 11), 48 giờ load balancer mỗi ngày: ALB public và NLB nội bộ
  cho VPC link của REST API (Infra d6d24609, 10/07). LCU tăng từ 42 lên 95 LCU-giờ (0,30 lên 0,68 USD) và data out của
  ELB từ 0,16 lên 4,47 GB (0,40 USD) kể từ 06/11, khi staff web chạy sau ALB (Infra 965fb4cf, #698).
- **IPv4 public:** 0,36 USD/ngày, 72 giờ địa chỉ mỗi ngày, tức 3 địa chỉ (2 node ALB public + EIP của NAT instance; mọi
  service ECS đều `assign_public_ip = false`). Khoảng 11 USD/tháng.
- **Chắc chắn:** cao. **Nên làm:** giữ nguyên (khoảng 37 + 11 USD/tháng). Ý S4 của S248 (ALB internal) không còn dùng được
  vì ALB giờ phục vụ staff host; ý S8 (bỏ NLB) S248 đã ghi "không khuyến nghị".

### 4.17 Các khoản nhỏ và một điểm chung

- **Data out ra internet không thấy free tier trên acc2.** Tháng 11, mọi dịch vụ đều bị tính phí từ GB đầu: ECR 0,556 USD
  / 6,18 GB; CloudFront US 1,931 / 22,72 GB; API Gateway 0,856 / 9,51 GB; S3 0,697 / 7,75 GB; ELB 0,402 / 4,47 GB, cộng lại
  khoảng 4,4 USD. Từng dòng nhỏ, nhưng ghi chú chi phí trong PR sau không nên giả định free tier 100 GB. Vì sao acc2 không
  có free tier này: chưa rõ nguyên nhân.
- **AWS Cost Explorer:** 68 request (0,68 USD) trong tháng 10, 60 request (0,60 USD) trong tháng 11, 1–7 request/ngày.
  Một phần là các audit chi phí tự gọi (S248 18 request, S263, S265); phần gọi đều hằng ngày chưa rõ nguồn. Dưới 1
  USD/tháng.
- **Amazon Simple Email Service:** 0,06 lên 0,17 USD (259 lên 705 email gửi, 216 lên 586 email nhận). SES là email ứng
  dụng (S263 §4.4). Vì sao số email tăng: chưa rõ nguyên nhân. Dưới 1 USD/tháng.
- **AWS Lambda:** dưới 0,03 USD/tháng (vẫn trong free tier GB-second). Request 70,8 nghìn (tháng 9), 23,2 nghìn (tháng
  10), 162,6 nghìn (tháng 11): chưa rõ nguyên nhân (lịch 5 phút của TripPlanner jobs từ 13/11 chỉ giải thích khoảng 3 %).
- **Security Hub, Inspector, Macie, GuardDuty, CloudTrail:** 0,00 USD. Đợt thử Security Hub/Inspector/Macie (AA-873,
  S296) chỉ có usage type miễn phí và đã tắt ngày 29/11 (log S298). CloudTrail chỉ có FreeEventsRecorded. Không có dòng
  AWS Config, AWS Backup hay Access Analyzer; AWS Glue 0 USD mọi tháng.

## 5. Theo app (tag `App`)

Tag `App` chỉ được tính từ khoảng sáng 15/10 (UTC) vì Cost Explorer không gắn tag lại cho usage cũ. Vì vậy tháng 7–9 và
nửa đầu tháng 10 đều là `(untagged)`. Cột "T10/ngày" chia số tháng 10 cho 16 ngày; nếu tính cửa sổ khoảng 16,6 ngày thì
mỗi số thấp hơn khoảng 4 %. Cột "T11/ngày" là trung bình 01–28/11 từ `acc2-d-nov-tag-app.csv`.

| App | T10 (từ ~15/10) | T10/ngày | T11 (01–29) | T11/ngày | Phần T11 |
|---|---:|---:|---:|---:|---:|
| shared | 55,21 | 3,45 | 99,14 | 3,48 | 38,2 % |
| cis | 36,01 | 2,25 | 66,30 | 2,33 | 25,5 % |
| (untagged) | 106,51 | (gồm 01–14/10) | 39,99 | 1,40 | 15,4 % |
| crm | 6,63 | 0,41 | 23,76 | 0,83 | 9,1 % |
| booking | 6,11 | 0,38 | 13,71 | 0,48 | 5,3 % |
| identity | 2,46 | 0,15 | 9,75 | 0,34 | 3,8 % |
| tripplanner | 0,79 | 0,05 | 6,74 | 0,24 | 2,6 % |
| ecosystem | 0,15 | 0,01 | 0,43 | 0,02 | 0,2 % |
| platform / website | 0,01 | | 0,002 | | |

- **crm** 0,41 lên 0,83 USD/ngày: chủ yếu do chạy đủ tháng. Tháng 10 CRM chỉ chạy khoảng 8 ngày trong cửa sổ có tag (KMS và
  api từ 23/10, web từ 24/10); chia cho 8 ngày thì cũng 0,83 USD/ngày. Bên trong: ECS 3,66 lên 10,71, Secrets 1,28 lên
  5,42, KMS 0,88 lên 2,89, CloudFront 0,32 lên 2,83 (request gấp 9, chưa rõ nguyên nhân, xem 4.10). Chắc chắn: cao cho
  phần chạy đủ tháng.
- **booking** có ba bậc trong tháng 11: 0,381 (01–05/11), 0,492 (06–23/11), 0,536 USD/ngày (24–28/11). Bậc 06/11 là staff
  admin Booking lên ECS (Infra 965fb4cf #698, ba6ca697 #699; log S271). Bậc 24/11: chưa rõ nguyên nhân (khoá KMS supplier
  bank từ 24/11 chỉ góp khoảng 0,03 USD/ngày).
- **tripplanner** 0,052 (01–07/11) lên 0,297 USD/ngày (08–28/11): TripPlanner web lên ECS sau CloudFront (Infra f055682e
  #722, 344ae431 #727), thêm 2 secret (#721 webhook key, #789 tenant assertion key). Chắc chắn: cao.
- **identity** 0,15 lên 0,34 USD/ngày: WAF Cognito bật 25/10 nên tháng 10 chỉ có khoảng 7 ngày (2,08/7 ≈ 0,30 USD/ngày,
  bằng tháng 11). Không phải tăng mới. Giá trị `identity` nay nằm trong danh sách tag cho phép, nên F6 của S248 coi như
  xong.
- **cis** gần như phẳng (2,25 lên 2,33 USD/ngày): ECR (0,05 lên 0,135 USD/ngày) và API Gateway (0,05 lên 0,10 USD/ngày)
  tăng, ECS và ElastiCache giảm nhẹ theo ngày.
- **shared** phẳng theo trung bình tháng (3,45 lên 3,48) nhưng tăng trong tháng 11: 3,20 USD/ngày (02–07/11) lên 3,53
  (09–28/11), do rule WAF (06, 08, 21/11) và backup RDS (xem 4.2 và 4.3). Shared là RDS dùng chung, ALB + NLB, WAF, NAT,
  Route 53, đúng theo DM-10.3 (một RDS không mang được tag theo schema).
- **Phần chưa gắn tag tháng 11: 39,99 USD (15,4 %).** Khoảng 26,3 USD là dòng không gắn tag được: IPv4 public 10,29,
  CloudWatch metric 9,94, Registrar 3,00, Cognito M2M 2,01 (pool có tag `App=identity` mà phí vẫn untagged), Cost
  Explorer 0,60, Bedrock + Cohere 0,46. Khoảng 13,7 USD có thể là gap: Secrets Manager 7,05 (khoảng 18 secret chưa có tag
  `App`, phần lớn tạo ngoài Terraform), CloudWatch alarm 3,27, RDS 2,05 (snapshot thủ công không tag), S3 0,59, ECS 0,33
  (task chạy một lần), Location 0,32, SES 0,06. Phí alarm nằm 100 % ở untagged dù sổ tagging-standard ghi alarm có tag:
  nhiều khả năng đây cũng là dòng Cost Explorer không gắn tag, cần kiểm trước khi coi là gap.
- **Độ phủ tốt ở phần trực tiếp:** ECS được tag 99,5 %; ElastiCache, ECR, CloudFront, KMS đều đúng app.
- **Tag `Component`** trống 100 % mọi tháng: chưa được kích hoạt làm cost allocation tag. S298 đã bật 5 tag (App,
  Component, Environment, Project, CostCenter) trong acc4; có hiệu lực cho acc2 sau khi acc2 vào org acc4 ngày 02/12, không
  có lịch sử trước đó.
- **Tag `Project`** tháng 11 còn 40,05 USD giá trị cũ (AA-CIS, AA-Partner…), gần bằng tổng chi 01–05/11: giai đoạn chuyển
  tiếp trước tagging standard ngày 06/11 (Infra 8df6234e, #703), không phải lỗi còn tồn. **Tag `Name`** được tính từ ít
  nhất tháng 8, nên dùng được để so trọn tháng 10 với tháng 11 cho các resource có tên.
- **Nên làm (0 USD):** viết quy tắc showback cho phần shared vào `docs/ops/finops.md` (ví dụ chia RDS, ALB/NLB, WAF theo
  tỉ lệ chi ECS trực tiếp của từng app) để báo cáo theo app cộng lại đúng bằng tổng; chạy `tools/finops/untagged_report.py`
  để liệt kê khoảng 18 secret thiếu tag rồi gắn tag; thêm "Cognito M2M token requests" (và alarm, sau khi kiểm) vào mục
  "What tags cannot reach" của tagging-standard; snapshot thủ công sau này gắn tag ngay khi tạo.

## 6. Bất thường theo ngày

| Ngày | Tổng ngày (USD) | Chuyện gì | Bằng chứng | Chắc chắn |
|---|---|---|---|---|
| 07/07 | 2,15 | Bắt đầu có chi phí; NAT Gateway chạy 20 giờ | Infra 8a31ac36 (dựng hạ tầng acc2) | cao (nguồn NAT Gateway chưa rõ) |
| 10/07 | ELB 0,66 lên 1,21/ngày | Load balancer thứ hai (NLB cho VPC link) | Infra d6d24609 | cao |
| 15–17/08 | 6,19 và 6,67 (median 4,40) | Bedrock Nova Pro 1,68 + 2,12 + 0,33 USD trên acc2 | Nova Pro là backend judge (AA-493); việc cụ thể ngày đó chưa rõ (log phiên chỉ có từ 15/09) | thấp |
| 16–17/09 | EC2 0,31 và 0,30 (median 0,12) | Bastion t3.micro cho audit G0 | log S183, AA-602 | cao |
| 03/10 | 5,24 (04/10: 4,32) | Log và data out API Gateway tăng | Trùng ngày chạy lại China 121 tour (log S209) | thấp (chỉ trùng ngày) |
| 05/10 | 4,32 lên 5,38 | Worker CIS lên ECS | Infra 75e79406 | cao |
| 08, 10, 13/10 | API Gateway 0,20–0,27 (median 0,08) | Ngày chạy wave/pipeline | log S218, S223, S233 (trùng ngày) | thấp |
| 14/10 | 6,00 lên 6,40 | Booking api lên ECS; traffic liên AZ từ 13,1 lên 41,3 GB/ngày | Infra cd2cf4da; nguồn traffic tăng: chưa rõ nguyên nhân | cao / chưa rõ |
| 15/10 | 6,96 | RDS db.t4g.small | AA-824, Infra 67f4038a | cao |
| 23–26/10 | 7,33 lên 8,35, 8,63, 8,76, 8,98 | CRM api và web, 3 khoá KMS, WAF Cognito, Valkey chạy chồng, snapshot wave, alarm, secret | Infra #294, #303, #335, #360, #372/#373 | cao |
| 31/10 | 9,73 (đỉnh tháng 10) | Mức cao nhất trước đợt cắt | | |
| 01–02/11 | 9,31 rồi 8,04 | 01/11 có phí tháng Route 53 1,00 USD; từ 01/11 đợt cắt CloudWatch S263 và S3 gateway endpoint, cộng lại giảm khoảng 0,9 USD/ngày | Infra dcbca607, 63586997 | cao |
| 04/11 | 8,44 | Gỡ service Content studio riêng; Location 0,32 USD | Infra 7b0dce71; AA-1043 | cao |
| 06–09/11 | 8,35 lên 8,61 rồi 9,05 (10/11) | Staff web và TripPlanner web lên ECS sau WAF/CloudFront; mức nền mới khoảng 9,2 | Infra 965fb4cf, f055682e | cao |
| 12/11 | 9,62 (median 7 ngày trước 8,61) | Bedrock Llama 0,37 USD cộng đà tăng chung (backup RDS, API Gateway, WAF, CloudFront); không phải sự cố | log S278 | trung bình |
| 15/11 | 11,72 | Registrar 3,00 USD (tên miền thử AA-1090) | log S281 | cao |
| 24–26/11 | 9,54, 9,80 rồi 8,65 | Thêm khoá KMS Booking (24/11); backup RDS giảm sau khi xoá snapshot | Infra de617246; log S290, S292 | cao |
| 29/11 | 4,66 | Chỉ có nửa ngày dữ liệu (ước tính), không phải giảm thật | | |

Nhận xét: từ 09/11 tới 28/11 không còn bước nhảy lớn; trung bình 22–28/11 so với 01–28/11 của từng dịch vụ chỉ lệch
khoảng ±0,06 USD/ngày. Khoản một lần thật trong tháng 11 là Registrar 3,00 và Location 0,32 USD (thêm Llama 0,34 USD ngày
12/11). Route 53 1,00 USD ngày 01/11 là phí tháng lặp lại.

**Dự báo tháng 12.** AWS dự báo 328,13 USD (p80 310,42–345,84), tức 10,58 USD/ngày, cao hơn nhịp 7 ngày gần nhất (9,19
USD/ngày) khoảng 1,39 USD/ngày, tức khoảng 43 USD. Các sự kiện đã biết cho tháng 12 chỉ cộng vài USD: Route 53 1,00 USD
ngày 01/12; trail CloudTrail thứ hai khi chuyển org tốn khoảng 17–53 USD/30 ngày, đề xuất chạy chồng 3 ngày nên khoảng
1,7–5,3 USD (log S298). Không thấy sự kiện nào thêm 1,4 USD/ngày, nên nhiều khả năng AWS đang ngoại suy đà tăng từ tháng
10 sang tháng 11 (giả thuyết, chưa chứng minh). Mức kỳ vọng: 9,19 × 31 ≈ 285 USD, cộng các khoản trên thành khoảng
287–292 USD, nếu không thêm dịch vụ mới.

## 7. Traffic liên AZ (AA-1195)

| | Tháng 9 | Tháng 10 | Tháng 11 (01–29) |
|---|---:|---:|---:|
| GB (ECS + EC2 - Other, USW1-DataTransfer-Regional-Bytes) | 107,7 | 913,7 | 113,6 |
| USD | 1,07 | 9,14 | 1,14 |
| USD/ngày | 0,036 | 0,295 | 0,039 |

Theo ngày: 13,1 GB/ngày trong 01–13/10 (0,13 USD/ngày), 41,3 GB/ngày trong 14–31/10 (7,44 USD cho 18 ngày, 0,413
USD/ngày), 50,7 GB ngày 31/10, rồi 3,6 GB ngày 01/11 và 3,9 GB/ngày (0,039 USD/ngày) trong 02–29/11.

**Kết luận.**

- **Tháng 10 có khoảng 7,4 USD** (14–31/10) do task Fargate gọi S3 (layer image ECR vốn nằm trên S3, bucket bronze, ảnh,
  code Lambda) phải đi qua NAT instance t4g.nano đặt ở một AZ, trong khi một phần task chạy ở AZ kia; mỗi GB bị tính hai
  phía. Dòng ECS và dòng EC2 - Other gần bằng nhau mỗi ngày (31/10: 25,6 và 25,1 GB), đúng kiểu traffic giữa task Fargate
  và một instance EC2 ở AZ khác. Bằng chứng: `infra/AA-CIS-Infra/docs/implementation-notes/AA-1022.md` dòng 9–16 ("No
  endpoint existed before", route table private đi qua NAT instance, endpoint gồm cả bucket layer ECR); NAT ở subnet
  public đầu tiên (`modules/vpc/main.tf`), NAT ở 1a còn worker/admin CIS và CRM web ở 1c (S282). Vì sao lượng này tăng
  gấp 3 từ 14/10: chưa rõ nguyên nhân (trùng ngày Booking live; giả thuyết "deploy nhiều hơn" yếu vì 01–13/10 cũng đã có
  20–25 merge/ngày).
- **Từ 01/11 gần như về 0** nhờ S3 gateway endpoint miễn phí trên route table private (Infra 63586997, #579, AA-1022, apply
  01/11 05:39 UTC; log S263 dòng 54 "S3 endpoint available"). Mức giảm rơi đúng ngày 01/11. Chắc chắn: cao.
- **Giả định khoảng 12–13 USD/tháng của AA-1195 đã cũ:** đó là mức 14–31/10 (0,413 × 30 ≈ 12,4 USD). Hiện còn khoảng 1,2
  USD/tháng. Tiết kiệm đã đạt khoảng 11,2 USD/tháng so với cuối tháng 10, hoặc khoảng 7,7 USD/tháng so với trung bình cả
  tháng 10. Báo cáo S265 (03/11) ghi "nguồn chưa rõ" và viết như thể endpoint đã có suốt tháng 10: nay đã có câu trả lời.
  F5 của S248 cũng có câu trả lời.
- **Phần còn lại** khoảng 3,9 GB/ngày nhiều khả năng là truy vấn RDS chéo AZ (RDS ở 1c, các api ở 1a theo S282) và API
  AWS khác vẫn đi qua NAT. Chưa đo được theo byte: từ 01/11 flow log chỉ ghi REJECT nên không truy được traffic ACCEPT.

**Đề xuất:** đóng AA-1195 với bằng chứng ở mục này. Không cần bật flow log ACCEPT 24 giờ như kế hoạch cũ, và không cần
ghim task về cùng AZ với RDS: tối đa chỉ tiết kiệm thêm khoảng 1,2 USD/tháng, không đáng đổi lấy rủi ro ổn định.

## 8. Việc nên làm và theo dõi

Theo chủ trương: ổn định hơn tiết kiệm nhỏ (không đổi ARM/Spot/node chỉ vì 10–45 USD, S284), và không bật dịch vụ trả phí
mới khi chưa nêu giá và hỏi.

| Việc | Tiết kiệm ước tính (USD/tháng) | Rủi ro | Đề xuất |
|---|---:|---|---|
| Tắt detailed metrics của API Gateway stage CIS (`metrics_enabled = false`), giữ execution logging | ~9,6, và chặn tăng theo số route | Thấp: alarm dùng metric ALB, trang ops dùng metric cấp API | Làm (PR Infra nhỏ) |
| Đóng AA-1195 với bằng chứng mục 7 | 0 (đã tiết kiệm ~11 so với cuối tháng 10) | Không | Làm |
| Sau pilot, đưa retention backup RDS từ 14 ngày về như trước | ~3,9 (trần 5,7) | Mất 7 ngày PITR cũ hơn | Làm khi pilot xong, tech lead quyết |
| Rút hạn snapshot thủ công từ 30 xuống 14 ngày | ~3–5 (ước thô) | Ít điểm khôi phục cũ | Cân nhắc |
| Sửa các ghi chú chi phí sai: `image-scan.yml` (free tier), #694/ADR 0019 d16 ("under 1 USD"), comment ECR "~13 GB", S248 dòng 100 (Spot), S294 ("renewal") | 0 | Không | Đã sửa S300 (Infra + repo gốc) |
| Showback cho shared, gắn tag ~18 secret, ghi Cognito M2M (và alarm sau khi kiểm) vào "What tags cannot reach" | 0 | Không | Làm |
| Gộp 10 secret `crm/dev/e2e-test-*` thành 1 secret JSON | ~3,6 | Phải sửa test E2E | Chỉ khi tiện đụng E2E |
| Giữ 15 thay vì 30 image CIS trên ECR | ~1,5–2 | Ít bản rollback | Không ưu tiên |
| Ổ root NAT 30 GB xuống ~8 GB, chỉ khi thay NAT có chủ đích (#1051) | ~2,1 | Mất mạng ra ngoài lúc thay | Gộp vào đợt allow-list |
| Đổi ECS x86 on-demand sang ARM/Spot, ElastiCache sang t4g, bỏ NLB, ALB internal, gộp rule WAF | 2–18 mỗi ý | Giảm ổn định / mất lớp bảo mật | Không làm |
| Kiểm tên miền thử AA-1090 đã tắt auto-renew | 3 USD/năm | Không | Làm |
| Đọc nguồn còn chưa rõ (chỉ đọc, 0 USD): ai ghi ~275 nghìn PutObject/tháng vào bronze; request CloudFront CRM gấp 9; bước request REST từ 10/11; DataProcessing CloudWatch | chưa biết | Không | Khi rảnh, hoặc nếu tháng 12 còn tăng |

**Theo dõi trong tháng 12:**

- Sau 03/12 kéo lại số chốt tháng 11 (mục 9).
- Security Hub, Inspector, Macie phải 0 USD sau 29/11. GuardDuty định bật lại cùng bước Organizations sau 01/12: đó là
  dịch vụ trả phí mới, phải nêu giá và hỏi trước khi bật.
- Trail CloudTrail thứ hai trong lúc chuyển org: khoảng 1,7–5,3 USD nếu chỉ chồng 3 ngày; nhớ tắt trail riêng của acc2
  đúng hẹn.
- Cost Anomaly Detection tạm không báo trong lúc Billing Transfer: tự xem chi phí theo ngày (mức kỳ vọng khoảng 9,2
  USD/ngày; ngày nào trên khoảng 10,5 USD mà không có khoản một lần thì tìm nguyên nhân).
- Từ 03/12 kiểm Cost Explorer group by `Component` cho acc2 có giá trị, và `App` vẫn còn sau khi đổi payer.
- Alarm CloudWatch (đang khoảng 4,3 USD/tháng) và request WAF (3,56 triệu trong tháng 11).

## 9. Cách đọc lại hằng tháng

Chạy từ thư mục gốc repo, mỗi lệnh một dòng (luật WSL2). Cần MFA còn hạn cho profile `aa365-admin`. Ví dụ cho số chốt
tháng 11 sau 03/12:

```bash
python3 docs/audits/2026-11-30-S299-acc2-cost-history/scripts/fetch_ce.py 2026-12-01 .tmp-session/ce-raw-2026-11
python3 docs/audits/2026-11-30-S299-acc2-cost-history/scripts/to_csv.py .tmp-session/ce-raw-2026-11 docs/audits/<ngày>-S<nnn>-acc2-cost-history/data
python3 docs/audits/2026-11-30-S299-acc2-cost-history/scripts/summarize.py docs/audits/<ngày>-S<nnn>-acc2-cost-history/data .tmp-session/pivots.md
```

- Tham số thứ ba (tuỳ chọn) của `fetch_ce.py` giới hạn số view, ví dụ `m_service,m_service_usage_type,d_service`, để chỉ
  tốn vài request (mỗi request 0,01 USD; script in số request ở cuối).
- Cho tháng sau, sửa các mốc đang ghi cứng: view theo ngày `d_oct`/`d_nov` và hai mốc dự báo trong `fetch_ce.py`;
  `NOV_DAYS`, `DAYS` và cặp tháng so sánh trong `summarize.py`.
- So sánh theo USD/ngày, không theo tổng tháng, khi tháng chưa đủ ngày; bỏ ngày cuối nếu nó chưa đủ số.
- Từ 01/12 số Cost Explorer là bản pro forma theo giá niêm yết; hoá đơn thật do TrueIDC xuất.
- Sau này trang admin **Spend › Monthly bills** (AA-1197) sẽ lưu bill từng tháng, khi đó không cần chạy tay các lệnh trên
  để giữ lịch sử.
