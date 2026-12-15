# OC-108 — Terraform plan tay hằng tháng, root của tài khoản phục vụ LLM (S313, 15/12/2026)

Dòng lịch vận hành: OC-108 (`docs/ops/calendar.yaml`, hằng tháng; root này nằm ngoài lượt drift hằng đêm).
Tác nhân: Claude Code (subagent, lane đóng phiên S313). Chỉ `init` + `plan`; không `apply`, không ghi state
(`-lock=false`). Chạy bù cùng ngày với OC-109 sau khi tech lead đăng nhập SSO tài khoản này (xem
`docs/audits/2026-12-15-S313-manual-plan-llm-fallback/README.md`, mục OC-108).

## Cách chạy

- Root: AA-CIS-Infra `accounts/acc1-bedrock` (tài khoản phục vụ LLM), checkout `origin/main` tại `70e9244c`
  (worktree tạm, xoá sau khi chạy).
- Profile: profile SSO của tech lead cho tài khoản này trong bản đồ tài khoản (`docs/onboarding.md`), phiên còn hiệu
  lực; `sts get-caller-identity` trả đúng tài khoản đó trước khi chạy. Không dùng đường break-glass.
- `terraform.tfvars` không commit, theo header của `versions.tf` (`account_id`, `aws_profile`, `cost_alert_email`),
  đặt trong worktree và xoá ngay sau plan.
- Credential theo công thức `docs/onboarding.md`: `aws configure export-credentials ... --format env-no-export` rồi
  `env -u AWS_PROFILE ...` trong `bash -c`; không in env.
- Lệnh (một dòng mỗi lệnh):
  - `terraform -chdir=accounts/acc1-bedrock init -input=false -backend-config="bucket=aa-cis-tfstate-acc1-bedrock-<id>" -backend-config="profile=<profile>"` → thành công, provider `hashicorp/aws v6.75.0` (theo lock file), Terraform `v1.15.5`.
  - `terraform -chdir=accounts/acc1-bedrock plan -lock=false -input=false -detailed-exitcode` → exit 0.

## Kết quả: **No changes**

```
No changes. Your infrastructure matches the configuration.
```

7 resource được refresh (cộng data source `aws_caller_identity`), không resource nào lệch:

| Nhóm | Resource |
|---|---|
| Role gọi Bedrock | `aws_iam_role.bedrock_invoker`, `aws_iam_role_policy.bedrock_invoker_policy` |
| Đọc Cost Explorer | `aws_iam_role.cost_explorer_reader`, `aws_iam_role_policy.cost_explorer_reader_policy` |
| Cảnh báo chi phí (chỉ gửi e-mail) | `aws_budgets_budget.acc1_monthly`, `aws_ce_anomaly_monitor.acc1_spend`, `aws_ce_anomaly_subscription.acc1_daily` |

Kết luận: root khớp cấu hình trên `main`; không có thay đổi tay ngoài Terraform trong tháng; tài khoản vẫn chỉ giữ
role gọi Bedrock, role đọc chi phí và cảnh báo chi phí (đúng ADR 0001a). Lần sau: 15/01/2027.
