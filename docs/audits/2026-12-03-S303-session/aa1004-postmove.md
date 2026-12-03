# AA-1004 — Gói kiểm sau khi tài khoản hạ tầng (nonprod) vào org công ty

Phiên S303, 03/12/2026, subagent, Dev. Chỉ đọc: không ghi AWS, không ECS exec, không DB, không chạy terraform,
không ghi Linear/Jira. Lệnh AWS một dòng, profile `aa365-admin`, giờ chạy ~17:10–17:45 ICT (10:10–10:45 UTC).
Public-safe: không account ID, không ARN (đã che bằng `<acct>` / `<arn>` trong file thô cạnh README này).

Nguồn danh sách kiểm: Linear AA-1004 comment "S300 audit scope addition" (probe + Cohere embed + Guardrail,
Terraform plan, 1 snapshot thử, Lambda snapshot-expiry, budget D5, ngày anomaly sống lại, addendum SEC-05; đóng
OC-025, OC-033), runbook Infra `docs/runbooks/org-move-day-of-checklist.md` mục "From 03/12", audit S300
(`docs/audits/2026-12-01-S300-ecosystem-audit/README.md` dòng 415, `…-capacity-review/README.md` D5).

## 1. Tóm tắt

| # | Kiểm | Kết quả | Bằng chứng (file trong thư mục này) |
|---|---|---|---|
| 1 | Org | `describe-organization` từ tài khoản nonprod trả về org công ty, feature set `ALL` | (lệnh trực tiếp) |
| 2 | Model Bedrock của nonprod (runbook 1.6) | 6/6 model `AVAILABLE` + `AUTHORIZED` (cohere.embed-v4, titan-embed-v2, nova-pro, nova-lite, llama4-maverick, palmyra-x5) — giống 29/11 và ngày chuyển. Claude Haiku 4.5: agreement `NOT_AVAILABLE` (như mong đợi, Anthropic không mở trên tài khoản này) | `bedrock-availability.txt` |
| 3 | Probe gateway hằng ngày (đường đọc có sẵn: log worker CloudWatch) | 02/12 05:04Z và 03/12 05:01Z: `probed 42, ok 35, failed 7`, chi phí 0,00849 / 0,008262 USD — y hệt smoke ngày chuyển (42/35/7). 7 lỗi đều là tài khoản dự phòng LLM `access_denied` (gpt-5.6-luna, gpt-6-astra, gpt-6-luna, haiku-5-5, opus-5-5, sonnet-5, sonnet-5-5) = chặn cấp tài khoản đã biết từ 29/10. acc1 (9 model), acc2 (llama4-maverick, llama4-scout, nova-2-lite, nova-lite), Anthropic API (11 model), OpenAI API đều `llm_success` | `probe-done.txt`, `probe-access-states.txt`, `probe-circuit-embed.txt` |
| 4 | Cohere Embed v4 (Marketplace, đổi payer) | CloudWatch `AWS/Bedrock` ModelId `global.cohere.embed-v4:0`: Invocations 28/11 1, 29/11 1, 30/11 2, 01/12 28, 02/12 1, 03/12 1; ClientErrors / ServerErrors / Throttles = 0 cả 6 ngày | `cohere-embed-metrics.txt` |
| 5 | Mọi model Bedrock trên nonprod sau chuyển (01/12 11:00Z → 03/12 10:30Z) | 6 model (cohere-embed-v4, nova-2-lite, nova-lite, llama4-maverick, llama4-scout, kimi-k3): mỗi model 2 lần gọi, 0 lỗi client/server, 0 throttle | `bedrock-metrics-postmove.txt` |
| 6 | Guardrail | `aa-crm-dev-scrub` tồn tại, `READY`, version `DRAFT` + `1`. `ApplyGuardrail` 260/ngày đều đặn (25/11–02/12, 30/11 = 520); sau chuyển ≥ 260 lần gọi, 0 ClientErrors, 0 ServerErrors, 0 Throttles | `guardrails.txt`, `guardrail-metrics.txt` |
| 7 | Terraform root aa365 không drift | Run Terraform Drift 47043016556 (schedule 03/12 05:30Z): `accounts/aa365` → `terraform plan exit code: 0` (`-detailed-exitcode`, nghĩa là không thay đổi); `accounts/management` → exit 0. Các run trước 02/12 00:12Z, 01/12 10:30Z cũng success | (gh run view) |
| 8 | Terraform Apply sau chuyển | Apply Dev 03/12 07:44Z **failure** vì `PutRolePolicy` 409 trên role task CIS (xung đột ghi đồng thời, không phải AccessDenied/SCP); chạy lại 07:53Z success; 09:01Z (management) success | (gh run view) |
| 9 | Snapshot RDS | Snapshot tự động chạy sau chuyển: 02/12 03:07Z và 03/12 03:07Z `available`; instance `available`, retention 14 ngày, LatestRestorableTime 03/12 10:17Z. 10 snapshot thủ công, mới nhất 29/11 (`db-migrate-bk-076…`). **Chưa có snapshot thủ công nào sau chuyển**: 4 lần DB Migrate apply ngày 03/12 (cis 520, 521; booking 081, 082) đều success nhưng không destructive nên workflow không chụp snapshot | `rds-snapshots.txt` |
| 10 | Lambda snapshot-expiry | `aa-cis-dev-rds-snapshot-expiry` Active; chạy mỗi ngày 22:19Z, gồm 01/12 và 02/12 (sau chuyển): `counts {keep: 10}`, không lỗi, không malformed tag. Alarm `…-errors` = OK. Alarm `…-copy-age-aa-cis-dev-db` = **ALARM từ 29/11 06:26 ICT** (trước chuyển): `copy_age_days` 35,45 > 30 do snapshot `db-migrate-296…` (28/10, tag `aa:retain-until=2027-04-26`) | (log Lambda) |
| 11 | Budgets | 7 budget của tài khoản đọc được và **đã > 0 sau khi lịch sử reset** (cập nhật 03/12 14:2x ICT): total 20,632/300; shared 7,944/120; cis 3,906/90; identity 2,247/10; crm 1,169/35; booking 0,858/25; tripplanner 0,409/10. Forecast = None (lịch sử mới). **D5 chưa áp** (cis 90, identity 10, shared 120 vẫn như cũ) | `budgets.txt` |
| 12 | Cost Anomaly Detection | Monitor `Default-Services-Monitor` còn đó, **LastEvaluatedDate 01/12 04:44Z, không chạy lại tới 03/12 10:19Z** (dừng đánh giá dưới Billing Transfer, đúng như runbook dự báo). 2 subscription (`aa-cis-dev-cost-anomaly-to-alerts` IMMEDIATE, `Default-Services-Subscription` DAILY). Anomaly cuối: 25/11 (S3 0,06 USD, ECR 0,09 USD) | `anomaly.txt` |
| 13 | Hiệu ứng SCP/RCP (AccessDenied) | CloudTrail us-west-1, sự kiện ghi từ 01/12 10:23Z: 9 068 sự kiện, **0 lần bị từ chối**. Sự kiện đọc us-west-1: 25 000 sự kiện gần nhất (03/12 12:00–17:4x ICT), 0 từ chối. us-east-1: 19 sự kiện ghi (0 từ chối) + 12 500 sự kiện đọc (02/12 15:11 → nay): chỉ 2 AccessDenied = lệnh `organizations:ListParents` / `DescribeAccount` của chính lượt kiểm này (tài khoản thành viên không được gọi API Organizations đó — bình thường, không phải SCP). Không thấy chuỗi "service control policy" / "resource control policy" nào | `cloudtrail-denied-*.txt`, `scripts/ct_denied.py` |
| 14 | ECS + health | 8/8 service running = desired, rollout `COMPLETED`; 7/7 endpoint health = 200 | `ecs.txt`, `health.txt` |
| 15 | CloudTrail | `aa-cis-dev-trail` và `aa-org-trail` đều logging, giao lần cuối 03/12 17:40 ICT, không lỗi giao | `trail.txt` |
| 16 | Access Analyzer | Analyzer `aa-sec-dev-external-access` (ACCOUNT): 2 finding ACTIVE `ExternalAccess` trên role `AWSReservedSSO_AA-Admin_…` và `AWSReservedSSO_AA-Developer_…`, tạo 01/12 17:24Z = 2 role Identity Center của org công ty (apply 3). Chưa về 0 ACTIVE | `access-analyzer.txt` |
| 17 | OC-025, OC-033 | `docs/ops/calendar.yaml`: cả hai đã `done: 2026-12-01` (OC-025 probe sau chuyển; OC-033 refresh bill trước accept). Không còn việc | — |

## 2. Không chứng minh được (và vì sao)

- **Role Identity Center của reseller (AdministratorAccess) còn hay đã gỡ, số SAML provider**: lệnh `aws iam …` bị
  hook subagent chặn. Access Analyzer không liệt kê role của reseller là ACTIVE (có thể đã archive từ trước), nên
  không suy ra được. → Bước cho orchestrator (mục 4.1).
- **1 snapshot thử sau chuyển** (rủi ro SCP chặn `rds:CreateDBSnapshot`): là thao tác ghi, không làm. Gián tiếp:
  snapshot tự động 02/12, 03/12 thành công; OU Transitional chỉ có FullAWSAccess + deny-leave-close (theo hồ sơ S300),
  RCP chỉ ép TLS. → Mục 4.2.
- **Phía management account** (budget 350 USD cho nonprod, anomaly monitor mới tạo ở apply 3, tài khoản đang ở OU
  nào, SCP hiệu lực): tài khoản thành viên bị AccessDenied với `ListParents` / `DescribeAccount` (bình thường); task
  này giới hạn profile `aa365-admin`. → Mục 4.3.
- **Ngày anomaly detection "sống lại"**: không xác định được từ tài khoản thành viên; chỉ ghi được là đã dừng
  (01/12 04:44Z). Theo runbook, budgets là cảnh báo chi phí duy nhất của nonprod lúc này.
- **Cost Explorer pro forma tháng 12**: không gọi `ce get-cost-and-usage` (0,01 USD/lần). Gián tiếp: budgets đã có
  ActualSpend tháng 12 > 0, tức dữ liệu billing của tài khoản đã chảy lại.
- **Dòng `shared.llm_call_log` của probe** (Cohere embed role `embed`, status từng dòng): cần DB. Log + metric
  CloudWatch ở trên đã đủ cho kết luận; script tổng hợp có sẵn ở mục 4.4 nếu cần bằng chứng DB.
- **Addendum SEC-05** (rà lại IAM 4.3 + role/trust ngoài account): cần `aws iam` (bị chặn) và chờ gỡ role reseller.

## 3. Việc còn lại

1. **Tech lead — bước 6.6**: đăng nhập access portal của org công ty với quyền AA-Admin vào tài khoản nonprod một lần
   (hồ sơ S300 ghi còn chờ). Không agent nào làm thay được.
2. **Ghi vị trí acc1 / acc3 vào ADR** (Done-when của AA-1004): ADR 0001a đã có "Note — 02/12/2026 (S302)" cho acc1,
   nhưng chưa ghi acc3 (aa-ai), dòng Status ở đầu ADR chưa nhắc S302, đoạn "Reversal" của Note S278 chưa được
   "thực hiện hoặc bỏ", và câu "only the Bedrock invoker role and the break-glass role" lệch với danh sách thật trên
   acc1 (Note S279 + S299). Văn bản đề xuất ở mục 5 (chưa sửa file).
3. **Budget D5** (PR Infra, `accounts/aa365/variables.tf` `per_app_monthly_budgets`): đề xuất S300 cis 90→80,
   identity 10→12, shared 120→128 (tổng giữ ≤ 300). Số đầu tháng: identity đã 2,247/10 (22 %) sau ~2,4 ngày (~8 % tháng)
   — nếu tuyến tính ~29 USD/tháng (có thể do phí tháng tính đầu kỳ, cần xem lại sau vài ngày), nên identity 12 có thể
   vẫn thấp; quyết định số là việc của tech lead.
4. **Gỡ role reseller + addendum SEC-05** (sau khi reseller trả lời R3 theo runbook), rồi chạy lại readiness 1.6.
5. **Access Analyzer**: 2 finding ACTIVE của role Identity Center công ty → archive (hoặc archive rule cho
   `AWSReservedSSO_AA-*` qua Terraform) để về 0 ACTIVE như mục tiêu N5 của audit S300.
6. **Alarm copy-age** (có từ 29/11, không liên quan chuyển org): snapshot `db-migrate-296…` giữ tới 2027-04-26 làm
   metric AA-942 > 30 ngày. Cần tech lead quyết: rút `aa:retain-until` / xoá snapshot, hay chấp nhận và chỉnh ngưỡng
   / đánh dấu snapshot không chứa CRM. Ghi chú: `db-migrate-tp-024…` có `aa:retain-until=2026-12-03` → Lambda sẽ xoá ở
   lượt 03/12 22:19Z.
7. **CloudTrail bản thứ hai**: sau 7 ngày `aa-org-trail` giao sạch (tức từ ~08/12), gỡ `aa-cis-dev-trail` qua CI.
8. **Apply 4** (Transitional → NonProd) sau một tuần yên (~08–09/12).

## 4. Steps for the orchestrator

Mọi lệnh một dòng; thay `<…>` trước khi chạy. Đầu ra chỉ tổng hợp, không ID/ARN.

### 4.1 IAM (subagent bị chặn) — role reseller, SAML provider, trust ngoài account

```bash
aws iam list-roles --path-prefix /aws-reserved/sso.amazonaws.com/ --profile aa365-admin --query "Roles[].[RoleName,RoleLastUsed.LastUsedDate]" --output text | sed -E 's/_[0-9a-f]{16}\b/_<suffix>/'
aws iam list-saml-providers --profile aa365-admin --query "length(SAMLProviderList)" --output text
aws iam get-role --role-name OrganizationAccountAccessRole --profile aa365-admin --query "Role.[RoleName,RoleLastUsed.LastUsedDate]" --output text
```
Kỳ vọng: AA-Admin + AA-Developer (org công ty); nếu còn role reseller có `AdministratorAccess` → ghi vào addendum
SEC-05 và chờ R3 trước khi gỡ (runbook "Reseller access"). `list-roles` cho role thường không nằm trong lệnh này.

### 4.2 Một snapshot thử (ghi, ~vài cent lưu trữ, tự hết hạn)

```bash
aws rds create-db-snapshot --db-instance-identifier aa-cis-dev-db --db-snapshot-identifier s303-postmove-test-20261203 --tags Key=aa:retain-until,Value=2026-12-04 Key=App,Value=shared Key=Component,Value=db Key=Issue,Value=AA-1004 --profile aa365-admin --region us-west-1 --query "DBSnapshot.Status" --output text
aws rds wait db-snapshot-available --db-snapshot-identifier s303-postmove-test-20261203 --profile aa365-admin --region us-west-1 && echo available
```
Kỳ vọng: `creating` rồi `available`, không AccessDenied. Lambda expiry tự xoá sau 04/12 (tag `aa:retain-until`), lượt
22:19Z kế tiếp ghi `decision: delete`. Nếu muốn khỏi phải chờ: xoá tay
`aws rds delete-db-snapshot --db-snapshot-identifier s303-postmove-test-20261203 --profile aa365-admin --region us-west-1`.

### 4.3 Phía management account (cần `aws sso login --sso-session aa-mgmt-sso --no-browser` nếu hết hạn)

```bash
NP=$(aws sts get-caller-identity --profile aa365-admin --query Account --output text); aws organizations list-parents --child-id $NP --profile aa-mgmt --region us-east-1 --query "Parents[].Type" --output text; aws organizations list-policies-for-target --target-id $NP --filter SERVICE_CONTROL_POLICY --profile aa-mgmt --region us-east-1 --query "Policies[].Name" --output text
MG=$(aws sts get-caller-identity --profile aa-mgmt --query Account --output text); aws budgets describe-budgets --account-id $MG --profile aa-mgmt --region us-east-1 --query "Budgets[].[BudgetName,BudgetLimit.Amount,CalculatedSpend.ActualSpend.Amount]" --output text
aws ce get-anomaly-monitors --profile aa-mgmt --region us-east-1 --query "AnomalyMonitors[].[MonitorName,MonitorType,LastEvaluatedDate]" --output text
```
Kỳ vọng: OU (tên OU đọc riêng bằng `describe-organizational-unit` nếu cần), SCP `FullAWSAccess` + `aa-scp-deny-leave-close`;
budget nonprod 350 + org 450; monitor của management đang đánh giá (LastEvaluatedDate hôm nay/hôm qua) = cảnh báo
anomaly thay thế cho monitor đã dừng ở nonprod.

### 4.4 DB (tuỳ chọn) — dòng probe trong `shared.llm_call_log` sau chuyển

Script: `/home/nghiep/projects/AA-Ecosys/.tmp-session/S303/aa-1004-postmove/scripts/postmove_llm_log.py` (asyncpg,
`DATABASE_URL` = cis_app, ssl require, chỉ đếm theo ngày / connection / role / status / error_class).
```bash
tools/ecs/ecsx.sh .tmp-session/S303/aa-1004-postmove/scripts/postmove_llm_log.py
```
Kỳ vọng: mỗi ngày 02/12, 03/12 có dòng `role=embed` ok cho cohere trên acc2; 7 dòng `access_denied` của tài khoản
dự phòng; mọi dòng `account='acc2'` ok.

### 4.5 PR / quyết định

- PR Infra budget D5 (`accounts/aa365/variables.tf`, map `per_app_monthly_budgets`), số do tech lead chốt (mục 3.3).
- Access Analyzer: archive 2 finding Identity Center (ghi) hoặc archive rule Terraform.
- Alarm copy-age: tech lead chọn hướng (mục 3.6).
- Ghi Note ADR 0001a (mục 5) trong root PR cuối phiên; cập nhật Linear AA-1004 với bảng mục 1.

## 5. Đề xuất văn bản ghi vị trí acc1 / acc3 (ADR 0001a — chưa sửa file)

File: `docs/adr/0001a-retire-acc1-llm-on-acc3-only.md`. Note S302 hiện có giữ nguyên; thêm hai chỗ dưới đây.
Phần acc3 ghi lại hiện trạng (S302 chọn option 3 nên câu hỏi 5 "đóng acc3" của trang quyết định không áp dụng) —
**cần tech lead xác nhận** trước khi merge, vì trang S302 chỉ ghi rõ quyết định cho acc1.

**(a) Dòng Status ở đầu ADR — nối vào cuối gạch đầu dòng Status:**

```markdown
  The Note S302 (02/12/2026, AA-1291) keeps acc1 standalone after the early-December review; the Note S303
  (03/12/2026, AA-1004) records where acc1 and acc3 sit after the infrastructure account joined the company
  organization.
```

**(b) Note mới ở cuối file:**

```markdown
## Note — 03/12/2026 (S303): where acc1 and acc3 sit after the organization move (AA-1004)

The infrastructure account (acc2) joined the company organization on 01/12/2026 (S300) under the reseller's Billing
Transfer. This note records the placement of the two LLM accounts, as the tech lead decided on 02/12/2026 (Note
S302), so that AA-1004 can close.

- **acc1** stays a standalone account outside the company organization, paid by card. It serves the gateway's
  Bedrock chat models to the infrastructure account through the cross-account invoker role (CIS and CRM task roles,
  each with its own ExternalId). It is still the management (payer) account of the separate organization that holds
  acc3 (Note S277).
- **acc3** stays a member of acc1's organization. It remains the fallback behind acc1 in the route order of Note S278
  (Claude: Anthropic API, acc1, acc3; GPT: acc1, acc3, OpenAI API) and keeps its configuration. AWS still refuses
  seven chat models on it at account level (daily probe of 03/12/2026: 7 refusals, all on acc3; every acc1 and
  acc2 deployment answered). It does not join the company organization.
- **Scope on acc1, as it stands.** The Bedrock invoker role, the read-only cost role (Note S299), the break-glass
  admin role, the Terraform state bucket and the free budget, anomaly monitor and subscription (Note S279). Note S302's
  phrase "only the Bedrock invoker role and the break-glass role" means this list; nothing is added without a new
  note here. Still no data, secret, compute or other workload on acc1.
- **The Note S278 reversal** is kept, not carried out: it runs only if acc3 answers every gateway model again. It is
  not retired, because acc3 is still configured as the fallback.
- **Looked at again** when production is built (a company AI account, ADR 0018 `aa-ai` row), or earlier if the
  reseller can sell the Bedrock models the gateway needs. Until then, ADR 0018's `aa-ai` row ("joins by invitation
  if the billing model allows it") reads: not invited; acc3 stays in acc1's organization.
```

Gợi ý kèm (tuỳ tech lead): một dòng tương ứng trong ADR 0018 cạnh hàng `aa-ai` trỏ về Note S303 này, vì ADR 0018 là
nơi định nghĩa mô hình tài khoản.

## Bổ sung của điều phối (03/12, ~18:00 ICT, chỉ đọc)

- IAM role SSO trong tài khoản nonprod: chỉ còn `AWSReservedSSO_AA-Admin` và `AWSReservedSSO_AA-Developer` (Identity Center của công ty); không còn role AdministratorAccess của reseller.
- SAML provider: 1 (của Identity Center công ty).
- `OrganizationAccountAccessRole`: không có trong tài khoản (tài khoản được mời vào org, không tạo từ org).
- Không chụp snapshot thử bằng tay: snapshot tự động 02/12 và 03/12 đã chứng minh RDS snapshot vẫn chạy sau khi chuyển org.
