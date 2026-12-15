# OC-109 — Terraform plan tay hằng tháng, root của tài khoản LLM dự phòng (S313, 15/12/2026)

Dòng lịch vận hành: OC-109 (`docs/ops/calendar.yaml`, hằng tháng; root này nằm ngoài lượt drift hằng đêm).
Tác nhân: Claude Code (lane l3-ops-calendar-due-1512). Chỉ `init` + `plan`; không `apply`, không ghi state
(`-lock=false`).

## Cách chạy

- Root: AA-CIS-Infra `accounts/acc3-bedrock` (tài khoản LLM dự phòng), checkout `origin/main` tại `df4d28a0`
  (worktree tạm, xoá sau khi chạy).
- Profile: profile của tài khoản LLM dự phòng trong bản đồ tài khoản (`docs/onboarding.md`), phiên còn hiệu lực;
  `sts get-caller-identity` trả đúng tài khoản đó trước khi chạy.
- `terraform.tfvars` không commit, tạo theo header của `versions.tf` (`account_id` + `aws_profile`), xoá ngay sau plan.
- Credential theo công thức `docs/onboarding.md`: `aws configure export-credentials ... --format env-no-export` rồi
  `env -u AWS_PROFILE ...` trong `bash -c`; không in env.
- Lệnh (một dòng mỗi lệnh):
  - `terraform -chdir=accounts/acc3-bedrock init -input=false -backend-config="bucket=aa-cis-tfstate-acc3-bedrock-<id>" -backend-config="profile=<profile>"` → thành công, provider `hashicorp/aws v6.75.0`, Terraform `v1.15.5`.
  - `terraform -chdir=accounts/acc3-bedrock plan -lock=false -input=false -detailed-exitcode` → exit 0.

## Kết quả: **No changes**

```
No changes. Your infrastructure matches the configuration.
```

13 resource được refresh, không resource nào lệch:

| Nhóm | Resource |
|---|---|
| Role gọi Bedrock | `aws_iam_role.bedrock_invoker`, `aws_iam_role_policy.bedrock_invoker_policy` |
| Batch inference | `aws_iam_role.bedrock_batch_inference`, `aws_iam_role_policy.bedrock_batch_s3_access`, `aws_iam_role_policy.bedrock_batch_model_access` |
| Đọc Cost Explorer | `aws_iam_role.cost_explorer_reader`, `aws_iam_role_policy.cost_explorer_reader_policy` |
| Chặn chi phí | `aws_budgets_budget.acc3_monthly`, `aws_sns_topic.acc3_cost_alerts`, `aws_sns_topic_policy.acc3_cost_alerts`, `aws_sns_topic_subscription.acc3_cost_alerts_email`, `aws_ce_anomaly_subscription.acc3_daily`, `aws_ce_anomaly_subscription.acc3_immediate` |

Kết luận: root khớp cấu hình trên `main`; không có thay đổi tay ngoài Terraform trong tháng. Lần sau: 15/01/2027.

## OC-108 (root của tài khoản phục vụ LLM) — không chạy, chờ tech lead đăng nhập

OC-108 cùng ngày (15/12) cần phiên SSO của tech lead vào tài khoản phục vụ LLM; profile đó hôm nay **không có phiên
SSO** (`Error loading SSO Token: Token ... does not exist`). Không dùng đường break-glass cho một plan định kỳ.
Dòng OC-108 được dời mốc (anchor) sang 19/12/2026 trong `docs/ops/calendar.yaml`; khi tech lead đăng nhập profile đó,
orchestrator chạy plan y như trên (root `accounts/acc1-bedrock`) và ghi bằng chứng vào
`docs/audits/<ngày>-S<nnn>-manual-plan-llm-serving/`.
