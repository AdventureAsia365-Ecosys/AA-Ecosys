# AWS — AA_Ecosys

## Account map

| Vai trò | Account | Region | Profile |
|---|---|---|---|
| App chính: ECS, RDS, S3, Lambda, API Gateway, Cognito, mọi DB query | 005097885195 (acc2) | us-west-1 | `aa365-sso` (Identity Center AA-Admin, hằng ngày, chỉ Nghiệp); `aa365-admin` (MFA) = dự phòng / break-glass |
| Bedrock satellite (duy nhất) | 786888028788 (acc3) | us-west-1 | `nghiep_aa365` |

- Cả bốn app (CIS, TripPlanner, Booking, Partner) chạy trên acc2; prod sau này cũng ở acc2, không account mới.
- Các account AAA cũ của Quanskill (ap-southeast-1) không thuộc hệ sinh thái — không deploy ở đó.
- acc1 (867490540162, profile `pqnghiep-admin`) là tài khoản CÁ NHÂN của Nghiệp, **đã gỡ khỏi hệ sinh thái** (AA-998,
  S255, ADR 0001a): không tạo resource, không deploy, không ghi secret, không route LLM vào đó; không thêm lại acc1 vào
  code, Terraform hay catalog model. Trước đây nó là Bedrock satellite fallback (role `AA-Bedrock-Invoker`, AA-296).
- Profile `default` = acc2 (cùng role với `aa365-admin`, đường MFA). Profile hằng ngày từ AA-1004 S305: `aa365-sso`; tool đọc `AA_AWS_PROFILE` trước. Trước khi tạo tài nguyên: `aws sts get-caller-identity --profile <profile>`.
- Bucket script/runner: `aa-cis-bronze-005097885195`.
- Repo gốc và Infra đang public (ADR 0014 amendment): không ghi ARN, SG/VPC ID, inventory hay giá trị secret vào repo
  app; tên secret thì xem `docs/security/secrets-register.md`.

## Runtime trên acc2

- ECS cluster `aa-cis-dev-cluster`, 5 service:
  - `aa-cis-dev-api` (container `api`, uvicorn) và `aa-cis-dev-worker` (job runner `shared.job`, `python -m worker`) —
    cùng một image, mỗi deploy đăng ký task-def mới cho cả hai. `JOB_WORKER_IN_API` mặc định tắt; đọc giá trị thật
    trong task-def, đừng suy từ code.
  - `aa-booking-dev-api` — API Booking, worker `booking.job` chạy trong process.
  - `aa-crm-dev-api` (worker `crm.job` trong process), `aa-crm-dev-web` (CRM + Content studio; `aa-crm-dev-portal` đã gỡ ở AA-1036) — AA-Partner, Fargate ARM64.
- RDS `aa-cis-dev-db` dùng chung, mỗi app một schema và một DSN secret riêng. Secret `aa-cis/dev/rds` là master —
  task role CIS bị Deny đọc; api + worker dùng `DATABASE_URL` (`aa-cis/dev/rds-cis-app`, role `cis_app`: schema CIS,
  không `booking.*`/`tripplanner.*`, không DDL). Việc cần master → DB Migrate `mode=run-script` với script đã review
  trên main. RDS ở subnet riêng, CI không query thẳng được. Pattern: `aa-cis-schema/references/ecs-exec.md`.
- Domain và endpoint live: mục "LIVE ENDPOINTS" của root `.claude/CLAUDE.md`; host AA-Partner (`partner-dev.`,
  `portal.`) và TripPlanner trong bảng repo của `docs/ecosystem-architecture.md` (ID API Gateway / pool / SG không chép vào
  skill — tra bằng lệnh một dòng hoặc Terraform output).

## LLM routing

Gateway định tuyến theo stage (`shared.llm_role_config`): model Bedrock chat chạy trên acc3 (satellite duy nhất),
embed native acc2 giữ như hiện tại; fallback chỉ trong cùng account (model khác trên acc3) hoặc job retry, rồi model
ngoài (OpenAI API) nếu stage có. Không còn fallback chéo account (AA-998, Nghiệp chấp nhận mất đường dự phòng acc1).
Vendor rule: stage **writer** chạy Anthropic, stage **judge** chạy vendor khác (không tự chấm văn của hãng mình);
stage **validate** (trích xuất / kiểm mà judge không chấm) được dùng bất kỳ model nào trong catalog (CIS ADR 0008).
Đọc route thật trong DB, không ghi model vào skill (đổi theo A/B). Script adhoc gọi LLM phải qua `LLMClient` và ghi
`shared.llm_call_log` (steering `session-workflow.md`).
LLM bị từ chối (`llm_access_denied`, "Error 002") → playbook `docs/ops/playbooks/llm-access-denied.md` (tìm nguyên nhân cấp account trước).

## Môi trường — CHẠY LIÊN TỤC

- **Hệ thống Dev chạy liên tục. Agent TUYỆT ĐỐI KHÔNG tự bật/tắt hạ tầng:** không `cis-start`/`cis-stop`, không
  `aws ecs update-service --desired-count`, không `rds stop/start-db-instance`, không `ec2 start/stop-instances`.
  Muốn bật/tắt → hỏi Nghiệp, chỉ làm khi Nghiệp yêu cầu rõ. Cuối phiên không nhắc lệnh tắt.
- Kiểm trạng thái chỉ bằng lệnh đọc (`aws ecs describe-services …`, `cis-status` = trạng thái NAT instance).
- Profile `aa365-admin` / `default` assume role `nghiep-admin-12h` (Terraform `admin_role.tf`, AA-1004, thay role tạo tay
  `nghiep-admin-8h-session`); STS hết hạn sau 12h → Nghiệp chạy `aws sts get-caller-identity --profile aa365-admin` và nhập MFA.
  Từ S305 đó là đường dự phòng và đường break-glass (secret break-glass WORKFORCE, `acc1-admin`). Hằng ngày: `aa365-sso`
  (Identity Center, permission set AA-Admin), hết phiên → `aws sso login --sso-session aa-mgmt-sso --no-browser`.
- Terraform/boto3 cần credential trong env: dùng mẫu `env-no-export` trong steering `session-workflow.md`
  (không `export $(…)` trần — lệnh rỗng thì in toàn bộ env, lộ token).

## CLI rules

- Một dòng, luôn ghi `--profile` và `--region`.
- zsh không word-split biến chứa nhiều flag → dùng `bash -c` hoặc flag rời.
- **ECS exec** (chỉ phiên điều phối; hook chặn subagent):
  - Lệnh > ~100s dễ timeout → chạy nền, ghi kết quả ra S3, poll.
  - Output dài / JSON một dòng lớn làm rớt phiên SSM (`Cannot perform start session: EOF`) và bị cắt im lặng → in dòng
    ngắn, flush, LIMIT nhỏ; container CIS: ghi file rồi upload lên bucket bronze và tải về. Task role CRM không ghi được
    bucket bronze → probe CRM chỉ in vài dòng ngắn.
- **Terraform:** apply chỉ qua workflow `terraform-apply.yml` (workflow_dispatch, `--ref main`) của AA-CIS-Infra; plan
  guard (AA-846) từ chối thay đổi loại tài nguyên được bảo vệ trừ khi đặt `allow_guarded` + `allow_reason`. Plan của
  nhiều PR chạy cùng lúc có thể fail "Error acquiring the state lock" — chạy lại, không phải lỗi code. Apply chạm task
  definition ECS đăng ký một revision mẫu mà deploy kế tiếp sẽ chép → sau apply đó, so tên env giữa revision mới nhất
  và revision đang chạy. Chi tiết và cách sửa: `aa-lessons/lessons.md` (mục Vận hành).
