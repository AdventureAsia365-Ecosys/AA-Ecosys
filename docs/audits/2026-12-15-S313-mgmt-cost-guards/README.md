# OC-028 — Cost allocation tag, budget và anomaly monitor của tài khoản management (S313, 15/12/2026)

Dòng lịch vận hành: OC-028 (`docs/ops/calendar.yaml`), nguồn AA-1004, AA-873, kiểm sau chuyển S303
(`docs/audits/2026-12-03-S303-session/aa1004-postmove.md`). Tác nhân: Claude Code (lane l3-ops-calendar-due-1512),
profile `aa-mgmt`, **chỉ đọc**, không ghi console.

## Lệnh (một dòng mỗi lệnh)

```bash
aws ce list-cost-allocation-tags --profile aa-mgmt --region us-east-1 --query 'CostAllocationTags[].[TagKey,Type,Status,LastUpdatedDate]' --output text
aws budgets describe-budgets --account-id <management account> --profile aa-mgmt --region us-east-1 --query 'Budgets[].[BudgetName,BudgetLimit.Amount,CalculatedSpend.ActualSpend.Amount]' --output text
aws ce get-anomaly-monitors --profile aa-mgmt --region us-east-1 --query 'AnomalyMonitors[].[MonitorName,MonitorType,LastEvaluatedDate]' --output text
aws ce get-anomaly-subscriptions --profile aa-mgmt --region us-east-1 --query 'AnomalySubscriptions[].[SubscriptionName,Frequency]' --output text
```

## Kết quả so với yêu cầu

| Hạng mục | OC-028 / chuẩn yêu cầu | Đọc được 15/12 | Đánh giá |
|---|---|---|---|
| Cost allocation tag | 5 tag Active theo FIN-03 (`docs/architecture/tagging-standard.md`): App, Environment, Component, Project, CostCenter; Owner, ManagedBy, DataClassification, Name, Issue không cần | Đúng 5 tag đó **Active** (kích hoạt 29/11/2026 02:54Z); mọi tag khác Inactive | Đạt |
| Budget | Budget tổ chức + mỗi tài khoản (budgets.tf) | `aa-org-monthly` 450 USD (thực chi tháng 12: 128,47), `aa-nonprod-monthly` 350 USD (127,55), `aa-management-monthly` 10 USD (0,92); cả 3 COST, MONTHLY | Đạt |
| Anomaly monitor | Monitor đã đánh giá sau 01/12, subscription có mặt | 3 monitor: `aa-management-spend` (CUSTOM, LINKED_ACCOUNT, tạo 30/10) và `aa-nonprod-spend` (CUSTOM, tạo 01/12) **LastEvaluatedDate vẫn rỗng**; `Default-Services-Monitor` lần chạy cuối 02/12/2026 04:02Z. 3 subscription DAILY e-mail (ngưỡng 15 USD; mặc định 100 USD + 40 %) có mặt | Không đánh giá — xem dưới |

## Vì sao monitor không chạy, và vì sao không viết Terraform mới

Tài liệu AWS ("Detecting unusual spend with AWS Cost Anomaly Detection" và "Transfer billing management to external
accounts", mục Important impacts) nói rõ: **Cost Anomaly Detection không hỗ trợ tài khoản bill-source dùng Billing
Transfer; monitor có sẵn và monitor tạo mới đều không sinh cảnh báo.** Tổ chức công ty là bill source từ 02/12/2026
(Billing Transfer sang đơn vị bán lại), khớp ngày `Default-Services-Monitor` ngừng chạy (02/12) và việc hai monitor
CUSTOM chưa bao giờ được đánh giá.

Vì vậy hướng "tạo lại monitor nonprod hoặc chuyển sang monitor linked-account do AWS quản lý" (ghi chú dời ngày S307)
**không có tác dụng** dưới Billing Transfer; cũng không bật `app_tag_anomaly_monitors_enabled` (README management đã
ghi giữ tắt vì lý do này). **Không mở PR Infra.** Lớp cảnh báo chi phí đang có hiệu lực cho nonprod là budget (đạt ở
trên) và các budget/alarm trong tài khoản thành viên.

Theo dõi: khi tổ chức thôi là bill source (hết Billing Transfer, hoặc tài khoản prod được thanh toán trực tiếp), đọc
lại `LastEvaluatedDate`; các monitor + subscription vẫn để nguyên trong Terraform để tự chạy lại lúc đó.
