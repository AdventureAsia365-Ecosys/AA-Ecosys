---
id: FIN-02-s319-no-credit-scenario-showback
title: No-credit scenario and shared-cost showback, December 2026
description: "What the ecosystem costs per month once the AWS and AI credits end (OC-111), and the shared AWS costs split across the four apps by a written key (OC-112)."
type: report
status: draft
owner: nghiep
audience: [cto, engineer, devops, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-22
review_every_days: 90
related: [FIN-02, FIN-02-howto, OPS-08-s300-capacity-review-2026-11, AA-1184]
---

# Chi phí khi hết credit, và chia chi phí dùng chung cho từng app (tháng 12/2026)

Trả lời hai việc trong lịch vận hành: OC-111 (kịch bản không còn credit) và OC-112 (chia phần dùng chung).

## Kết luận

1. **Credit AWS hết hạn 31/12 gần như không làm tăng chi phí.** Tài khoản hạ tầng hiện không được trừ credit nào: tháng
   11 và 12 chỉ có dòng "Usage". Credit của tài khoản LLM chỉ trừ phần không phải model (0,06 USD trong tháng 11).
2. **Credit duy nhất đáng kể là của Anthropic API**: tháng 12 đang dùng khoảng 29 USD/tháng. Khi hết, Claude tự chuyển
   sang Bedrock và tính vào thẻ.
3. **Không còn credit, một tháng bình thường tốn khoảng 321 USD; tháng có viết lại cả catalogue khoảng 563 USD.**
4. Phần dùng chung chiếm 61 % chi phí AWS. Chia theo quy tắc ở mục 2: CIS 53 %, CRM 21 %, Booking 17 %, TripPlanner 9 %.

## 1. Kịch bản không còn credit (OC-111)

| Khoản (USD/tháng) | Tháng bình thường | Tháng viết lại catalogue | Hiện trả bằng gì |
|---|---:|---:|---|
| AWS hạ tầng | 272 | 272 | Tiền thật |
| Tài khoản quản lý AWS | 2 | 2 | Tiền thật |
| Claude (Anthropic API) | 29 | — | **Credit startup** |
| GPT, Bedrock, Jev | 12 | — | Tiền thật |
| Toàn bộ AI (mức tháng 10) | — | 269 | Bedrock qua thẻ, tại thời điểm đó |
| DataForSEO | 7 | 19 | Tiền thật |
| **Tổng** | **321** | **563** | |
| Trong đó tăng thêm vì hết credit | **29** | phần Claude trong 269 | |

Tổng cộng từ số chưa làm tròn. Cách tính:

- **AWS hạ tầng:** ngày 1–20/12 là 183,70 USD, nhân theo 31 ngày là 284,7. Trừ CloudTrail 12,04 (trail riêng đã gỡ
  10/12), tính GuardDuty đủ tháng 16 USD (mới bật 09/12), còn khoảng 272.
- **AI tháng bình thường:** sổ `shared.llm_call_log` ngày 1–21/12, nhân theo 31 ngày: Claude 28,7; GPT 6,6; Bedrock 3,5;
  Jev 1,6. Tháng này có 97 tour viết mới giữa tháng.
- **AI tháng viết lại:** số thật của tháng 10 (hai đợt viết lại cả catalogue): 269,3 USD, trong đó Bedrock dự phòng 248,3.
  Giá model đã đổi từ đó, nên đây là mức tham khảo, không phải dự báo.
- **DataForSEO:** 4,51 USD tới 21/12, nhân theo tháng là 6,7; tháng 10 là 19,30.

Chưa tính, vì không đọc được từ hệ thống: gói Claude Team, Vercel, tên miền, thuế, phí của bên bán lại AWS và môi trường prod.

**Đề xuất:** không cần cắt gì trước 31/12. Giữ trần 150 USD/tháng của kết nối Anthropic; khi log gateway báo hết credit
thì số tiền tăng thêm khoảng 29 USD/tháng ở mức dùng hiện tại. Mọi đợt viết lại lớn vẫn cần duyệt trần trước.

## 2. Chia phần dùng chung cho từng app (OC-112)

Số liệu 1–20/12/2026, tài khoản hạ tầng, 183,70 USD: 72,38 đã gắn tag app, 111,31 là dùng chung hoặc chưa gắn tag.

| Nhóm dùng chung | USD | Quy tắc chia | CIS | CRM | Booking | TripPlanner |
|---|---:|---|---:|---:|---:|---:|
| Database (RDS) | 26,34 | Thời gian chạy truy vấn của từng app, tuần W52 | 75,1 % | 12,9 % | 4,1 % | 7,9 % |
| Mạng: ALB, WAF, VPC, NAT | 54,60 | Số dịch vụ web sau ALB: 2 / 2 / 2 / 1 | 28,6 % | 28,6 % | 28,6 % | 14,3 % |
| Bảo mật, log, secret, khác | 30,37 | Chi phí ECS trực tiếp của từng app | 60,4 % | 15,2 % | 17,6 % | 6,7 % |

| App | Trực tiếp | Phần chia | Tổng 20 ngày | Tỷ lệ | Khoảng mỗi tháng |
|---|---:|---:|---:|---:|---:|
| CIS | 42,96 | 53,74 | **96,70** | 53 % | 150 |
| CRM (gồm Content studio) | 14,07 | 23,62 | **37,69** | 21 % | 58 |
| Booking | 10,09 | 22,02 | **32,11** | 17 % | 50 |
| TripPlanner | 5,26 | 11,93 | **17,19** | 9 % | 27 |

Lưu ý khi đọc:

- Đây là cách phân bổ để so sánh, không phải số tiết kiệm được khi tắt một app: ALB, WAF và database vẫn chạy.
- Tuần W52 có một đợt AI lớn của CIS, nên tỷ lệ database của CIS cao hơn tuần thường. Lần rà soát tháng dùng số của cả tháng.
- Cột "mỗi tháng" nhân thẳng theo 31 ngày (tổng 285), chưa chỉnh CloudTrail và GuardDuty như mục 1.
- Trang thương mại dưới 0,01 USD nên không chia.

**Đề xuất:** dùng ba quy tắc này trong rà soát chi phí hằng tháng (C8), kỳ đầu là báo cáo tháng 12.

## Nguồn

- Cost Explorer, đọc 22/12/2026 lúc 07:29 (+07): `App` × `SERVICE` và `RECORD_TYPE`, UnblendedCost, 01–20/12.
- `shared.llm_call_log` và `shared.dfs_call_log` trên Dev, tháng 10 tới 21/12.
- Thời gian truy vấn theo role: `docs/audits/2026-12-20-S317-session/c43-w52/README.md`, mục "DB time".
- Credit tài khoản LLM: báo cáo tháng 11 (`docs/audits/2026-12-01-S300-capacity-review/README.md`). Lần này không đọc lại
  hoá đơn của hai tài khoản LLM vì phiên đăng nhập của chúng đã hết; sổ gateway khớp hoá đơn trong 1 % ở tháng 11.
