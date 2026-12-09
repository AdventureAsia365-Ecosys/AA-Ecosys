# AA-Ecosys Workspace — Claude Code Context
# Updated: 09/12/2026 (S309, AA-1284: context diet; history moved to ADR 0001a, docs/onboarding.md and the skills)

## WORKSPACE STRUCTURE
~/projects/AA-Ecosys/            (repo gốc, PUBLIC — ADR 0014 amendment, default branch master)
├── apps/
│   ├── AA-CIS-App/          → FastAPI api (gồm Content studio API `/v1/*`) + job worker + CIS admin (ECS); bản copy portal cũ đã xoá (AA-979)
│   ├── AA-Booking/          → Booking back office: FastAPI + asyncpg + booking.job worker + staff admin (ECS, cùng cluster CIS)
│   ├── AA-TripPlanner-Web/  → trip planner map-first (Next.js FE trên ECS + 2 Lambda)
│   ├── AA-Partner/          → CRM đại lý: api (chạy crm.job worker trong process) + web (ECS ARM64); tenant portal / Content studio trong CRM web (AA-1036, host `portal.`)
│   └── AA-Website/          → trang thương mại Adventure Asia Partner (HTML/CSS/JS tĩnh, build Python stdlib, S3 + CloudFront, noindex; S298)
├── infra/
│   └── AA-CIS-Infra/        → Terraform ECS/RDS/Lambda/API GW/Cognito, DB Migrate, DB Schema Dump (see infra/AA-CIS-Infra/.claude/CLAUDE.md)
├── docs/                    → tài liệu cấp hệ; điểm vào: docs/README.md (catalog), docs/llms.txt (agent); trang cũ: docs/archive/
└── skill/

Mọi repo đều public. Org GitHub: AdventureAsia365-Ecosys. Repo app public → KHÔNG ghi account ID, ARN, SG/VPC ID,
inventory, báo cáo bảo mật vào repo app (DM-6.10, D-25); để ở repo gốc / Infra. Docs lint `llms-repos` đọc cây trên.

## AWS (bản đầy đủ + cách đăng nhập: docs/onboarding.md "Account map"; lịch sử acc1: root ADR 0001a)

| Vai trò | Account | Region | Profile |
|---|---|---|---|
| **acc2 — hạ tầng chính, DUY NHẤT chứa hạ tầng** (RDS/ECS/S3/Lambda) | 005097885195 | us-west-1 | `aa365-sso` hằng ngày (Identity Center AA-Admin, AA-1004 S305); `aa365-admin` (IAM user + MFA) chỉ dự phòng / break-glass |
| **acc1 — tài khoản CÁ NHÂN của Nghiệp**: phục vụ Bedrock LLM trước (S278, AA-1095) qua DUY NHẤT role `AA1-Bedrock-Invoker` (+ break-glass `AA-BreakGlass-Admin`); payer của org chứa acc3 | 867490540162 | us-west-1 | `pqnghiep-admin` (SSO); `acc1-admin` (break-glass, qua `aa365-admin`) |
| **acc3 — Bedrock dự phòng sau acc1** (AWS chặn 7 model ở cấp tài khoản) | 786888028788 | us-west-1 | `nghiep_aa365` (hoặc SSO `acc3-sso`) |
| **acc4 — aa-management** (org công ty, Identity Center, billing; KHÔNG workload) | xem onboarding | us-west-1 | `aa-mgmt` |

- Trên acc1 KHÔNG tạo resource, data, secret, compute hay route nào khác (ADR 0001a Note S278). acc1 đứng ngoài org acc4
  tới khi tech lead xem lại.
- Thứ tự route control v10/v11: Claude = Anthropic API → acc1 → acc3; GPT = acc1 → acc3 → OpenAI API; acc2 phục vụ các
  model Bedrock native (vd. Cohere Embed v4) và fallback judge/validate.
- **`default` CLI profile = acc2** (AA-517: `default` từng trỏ acc1 bằng static key → 2 lần ghi nhầm Secrets Manager).
  Không trỏ `default` về acc1; key cũ `[acc1-legacy-default]` Inactive, không dùng.
- Mọi tool đọc `AA_AWS_PROFILE` trước, mặc định `aa365-sso`. `aa365-admin` là đường DUY NHẤT tới các chỗ break-glass
  (secret break-glass WORKFORCE, `acc1-admin`, role break-glass CRM sau này).
- Luôn kiểm trước khi làm: `aws sts get-caller-identity --profile aa365-sso` (hết phiên: `aws sso login --sso-session aa-mgmt-sso --no-browser`).

## LIVE ENDPOINTS (Dev)
CIS API:       <https://api-cis.lumiguides.it.com>      (API Gateway REST → VPC link → ALB → ECS; `/health`)
CIS admin:     <https://aa-cis.lumiguides.it.com>
Booking API:   <https://api-booking.lumiguides.it.com>  (`/booking/health`)
Trang thương mại: <https://partners.lumiguides.it.com> (CloudFront → S3 private, noindex)
Staff sign-in: Cognito WORKFORCE, managed login <https://staff-auth.lumiguides.it.com> (ADR 0006/0006a)
ID của API Gateway / pool / SG: KHÔNG chép vào đây — tra bằng lệnh 1 dòng hoặc Terraform output.

## RESOURCES
ECS cluster `aa-cis-dev-cluster`: aa-cis-dev-api, aa-cis-dev-worker, aa-cis-dev-admin, aa-booking-dev-api, aa-booking-dev-admin, aa-crm-dev-api, aa-crm-dev-web.
ECR: tag `dev-<git sha>` (CIS) / git SHA (Booking), IMMUTABLE; không dùng `:latest`.
RDS `aa-cis-dev-db` (PostgreSQL 15). Master `aa-cis/dev/rds` KHÔNG là login runtime CIS (task role CIS bị Deny); mỗi app
một secret riêng: docs/security/secrets-register.md.
DB từ ECS exec: script dùng `DATABASE_URL` của container (= `cis_app`, schema CIS, không `booking.*`/`tripplanner.*`,
không DDL); việc cần master → DB Migrate `mode=run-script` (docs/ops/runbooks/ecs-exec-s3-mediated.md).
S3 scripts bucket: aa-cis-bronze-005097885195.

## ACTIVE WORK
Năm app trên acc2 (CIS, TripPlanner, Booking, Partner, Website) + Infra. Kiến trúc: docs/ecosystem-architecture.md,
docs/adr/README.md, data standards docs/architecture/data-standards/; backlog sống docs/backlog/README.md.
Trạng thái phiên: memory Notion (Program Brain/memory.md) + docs/sessions/. Không ghi số ECS/issue cứng ở đây.

## Git Rules — NON-NEGOTIABLE (ai merge, Done, merge queue: steering session-workflow.md + skill `aa-ship`)
- Trunk-based (ADR-2026-023): không có `develop`. Branch/worktree từ `origin/main` mới nhất (repo gốc: `master`) → PR →
  CI → squash merge. Không sửa trên checkout chính.
- Agent điều phối push / mở PR / merge bằng GitHub App `aa-agent` qua `tools/github/as-app.sh` (ADR 0011). Subagent KHÔNG
  push, KHÔNG merge (hook `.claude/hooks/subagent-guardrails.sh` chặn, không phụ thuộc danh tính).
- Repo gọn (AA-1161): git chỉ giữ code, test, config, docs chữ và vài ảnh chính đã nén (≤ 500 KiB/ảnh, ≤ 10 MiB/PR;
  `tools/docs/compress_images.py`). Bộ ảnh đầy đủ → S3 private acc2 `archive/repo-media/` (docs/ops/repo-media-archive.md),
  bằng chứng ngắn hạn → S3 `audit-assets/`; build artifact và binary → CI/Terraform/S3. `tools/repo/lean_guard.py` chặn ở
  pre-push + CI mọi repo.

## KIRO STEERING RULES — BẮT BUỘC (import, added 24/09/2026)
Nguồn sự thật duy nhất là `.kiro/steering/` (dùng chung Kiro + Claude Code) — import trực tiếp để
không lệch nhau; sửa quy tắc thì sửa file steering, KHÔNG chép lại vào đây.

@../.kiro/steering/session-workflow.md
@../.kiro/steering/language-convention.md
@../.kiro/steering/db-schema.md

### Chế độ "dùng kiro-cli" (Nghiệp chốt 09/10/2026, S219)
- Chỉ bật khi Nghiệp mở phiên bằng **"bắt đầu session mới, dùng kiro-cli"** (hoặc bảo bật rõ giữa phiên). Không có câu đó → Claude tự viết code như thường, không gọi Kiro.
- Bật thì: chạy preflight (`.claude/skills/kiro-delegate/kiro-preflight.sh`) ngay đầu phiên và trước mỗi task; báo credit Kiro trong khối trạng thái đầu phiên. Preflight lỗi / credit thấp → **báo Nghiệp** và **chuyển về Claude viết code** cho phần còn lại của phiên.
- Quy trình chi tiết (v3, S221 — phân việc Kiro/Claude, brief ngắn trỏ Linear, Kiro tự lặp tới khi CI + UI smoke trên preview xanh, Claude gác cổng, reviewer chỉ khi rủi ro; S222: mỗi phiên 3–5 issue): skill `kiro-delegate`.

### Điều chỉnh khi chạy trong Claude Code (thay phần đặc thù Kiro)
- Notion/Linear: dùng connector **claude.ai Notion / claude.ai Linear** (không phải `.kiro/settings/mcp.json`).
  Nếu connector không có trong phiên → nói rõ với Nghiệp, không tự đoán state.
- `control_bash_process` / `get_process_output` (Kiro) → Bash `run_in_background` / Monitor; vẫn giữ quy tắc
  "chờ 1 khoảng dài, kiểm 1 lần" khi chờ CI/deploy.
- File scratch: dùng `.tmp-session/` trong workspace hoặc scratchpad của Claude Code — không ghi ra `~/`.
- Git từ PowerShell/UNC path báo "dubious ownership" → chạy git qua WSL (`wsl -- bash script.sh`).
- Session log ghi rõ **Tác nhân: Claude Code**.
