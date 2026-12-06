# AA-CIS-Infra

Nguồn sự thật: `infra/AA-CIS-Infra/.claude/CLAUDE.md` + `docs/`. Quy trình apply/merge/verify: skill `aa-ship`.

- Roots: `accounts/aa365` (acc2: `main.tf` ECS CIS + RDS + S3; `booking.tf`; `tripplanner.tf`; `crm_*.tf` AA-Partner;
  `identity*.tf` Cognito WORKFORCE / M2M / partner; `cicd*.tf` role CI; `db_migrator.tf`; `website_edge.tf` trang thương mại AA-Website
  (S3 private + CloudFront OAC, role `aa-website-dev-deploy`, host `partners.lumiguides.it.com` với ACM + alias A/AAAA trong zone Route 53 từ S298, AA-1192); observability, cost, SES, DNS…), `accounts/acc1-bedrock` (từ S278, AA-1095: role `AA1-Bedrock-Invoker` trên acc1, đường Bedrock LLM chính; từ S299, AA-1197: thêm role chỉ đọc chi phí
  `AA1-CostExplorer-Reader` (Cost Explorer + hoá đơn); AA-998 từng destroy root này, S278 dựng lại), `accounts/acc3-bedrock`
  (role Bedrock dự phòng sau acc1, `AA3-CostExplorer-Reader`), `accounts/management` (acc4: Organization, Identity Center,
  billing; từ S299 role chỉ đọc `AA4-CostExplorer-Reader`, apply local). Ba role Cost Explorer đều trust ECS task role
  CIS của acc2 + ExternalId riêng; policy assume ở `cost_explorer_satellite_assume.tf`. Module dùng chung ở `modules/`.
- KMS key do khách hàng quản lý: 3 key CRM (`crm_data.tf`), key CloudTrail (`security_cloudtrail.tf`) và từ S289 key
  tài khoản ngân hàng nhà cung cấp của Booking (`modules/environment/booking_supplier_bank.tf`, AA-1158). CI tạo / mô tả
  key theo tag `App`, không bao giờ dùng key, sửa policy hay xoá (boundary `DenyCrmKeyUseAndPolicyEdits` cho App = crm /
  booking); đổi policy là apply local có MFA. Cấp quyền tạo key cho một App mới = sửa `cicd_sec.tf` (bootstrap, apply
  local trước).
- Workflow: `terraform-plan.yml` chạy tự động trên PR; `terraform-apply.yml` **chỉ chạy bằng workflow_dispatch trên
  `main`**, có plan guard (AA-846: từ chối khi plan đổi secret version / `random_password` / RDS instance, trừ khi
  `allow_guarded` + lý do). Không apply tay bằng CLI, trừ object bootstrap mà role CI bị cấm đổi (role CI, boundary,
  OIDC provider) — người apply bằng admin MFA.
- Role CI theo việc (AA-806, `cicd_split.tf`): `aa-cis-dev-app-deploy` (deploy CIS), `aa-cis-infra-tf-plan` (chỉ đọc),
  `aa-cis-infra-tf-apply` (apply + DB Migrate, có permissions boundary); mỗi app khác một role deploy riêng
  (ví dụ `aa-booking-dev-app-deploy`, `aa-crm-dev-app-deploy`). Trust OIDC dùng subject bất biến dạng
  `repo:<org>@<org_id>/<repo>@<repo_id>:<context>` — đổi tên hoặc tạo lại repo thì role thôi tin (fail closed).
- State key vẫn là `dev/terraform.tfstate` dù environment GitHub tên `prod` — lệch tên, không phải lỗi.
- Hai plan/apply chạy cùng lúc tranh S3 state lock ("Error acquiring the state lock") — chạy lại sau khi run kia xong,
  không phải lỗi code.
- Apply chạm task definition ECS đăng ký một **revision template** (image placeholder/`bootstrap`, env theo template),
  và lần deploy kế của app chép revision mới nhất → env đặt tay trên revision đang chạy có thể mất. Sau mọi apply như
  vậy, so tên env của revision mới nhất với revision đang chạy (bài học S250 trong `aa-lessons`).
- IAM vừa cấp trong cùng lần apply → có thể cần apply lại lần 2 (eventual consistency); Deny mới cần vài phút mới ổn định.
- DB: `db/owners.yaml` (sổ đăng ký chủ schema, role, prefix key, bảng job), `db/migrations/<owner>/` (`cis`,
  `booking`, `tripplanner`, `crm` — copy byte-identical của migration app; Migration Copy Guard so với `main` của repo
  chủ, nên PR của repo chủ phải merge trước) + `db/migrations/roles/` (Infra-native, `rl-NNN`). Workflow DB Migrate
  (`check` → `apply`; `apply` chờ mọi bảng job rảnh), DB Schema Dump (hằng đêm + sau apply: mở PR
  `bot/db-schema-reference` trên repo gốc, báo verdict drift — AA-853), DB Isolation Probe, DB Tour Liveness Gate chạy
  task migrator (`db_migrator.tf`, login `db_migrator`); master chỉ đọc trong task cho `roles/`, `set-password`,
  `run-script` (`db/scripts/`). Runbook: `docs/ops/runbooks/db-migrate.md` (repo gốc).
- Terraform Apply không có guard job: apply roll ECS service / task def / Lambda → kiểm bảng job rảnh trước (`aa-ship`).
- Bedrock satellite IAM: role invoker và batch trên acc3 trust ECS task role (và role Lambda TripPlanner) của acc2;
  ExternalId riêng. Trên acc1 chỉ có role `AA1-Bedrock-Invoker` (S278): trust task role CIS, task role CRM (AA-1138) và
  role Lambda TripPlanner (AA-1280, `tripplanner_llm_acc1.tf`), mỗi bên một ExternalId; CRM và TripPlanner gọi qua
  profile `us.` (`crm_us_models`, `tp_us_models`), CIS qua `global.`. Policy assume ở `aa-cis-dev-ecs-assume-bedrock-invoker` (`bedrock_satellite_assume.tf`, khác
  `aa-cis-dev-ecs-task-policy`).
