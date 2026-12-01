# Audit S300 — Bảo mật, danh tính và tuân thủ

Ngày 01/12/2026 (ngày đầu Billing Transfer; tài khoản hạ tầng vào org công ty ngày 02/12). Môi trường Dev, chưa có
dữ liệu thật của đại lý, chưa có tenant trả tiền. Auditor chỉ đọc (aws describe/list/get, gh api, curl health công khai,
đọc repo). Tác nhân: Claude Code (subagent). Báo cáo không chứa ID tài khoản, ARN, e-mail hay tên/giá trị secret.

Chuẩn so sánh (giữ như S282): OWASP ASVS 4.0.3/5.0 L2 + Top 10, CIS AWS Foundations v3, NIST CSF 2.0, NIST SP 800-61r3,
ISO/IEC 27001:2022 và 42001 ở mức "lite", PDPL (Luật 91/2025) + NĐ 356/2025. Thang 1-5: 1 ad hoc, 2 lặp lại được,
3 được định nghĩa, 4 được đo, 5 được tối ưu. Mốc so sánh: audit S282 (16/11), lĩnh vực này **3,1/5** (trước critic 3,2).

## 1. Kết luận ngắn

- Điểm **3,3/5** (16/11: 3,1). Hai tuần qua làm nhiều việc kỹ thuật thật, đa số 0 USD: sổ secret v2 + kiểm xoay hằng
  tuần, master RDS chuyển sang RDS tự quản (xoay 180 ngày), xoay thật 7 client secret Cognito / khoá TripPlanner / key CI
  bot / key IAM user gốc, khoá state Terraform, Prowler hằng tuần + kiểm AWS hằng đêm niêm phong vào bucket Object Lock,
  ZAP hằng tháng, quét image hằng đêm, CodeQL đủ 6 repo, 0 Dependabot / 0 secret alert, trang Compliance readiness
  (48 control ↔ 253 yêu cầu), cổng go-live có CI, rà quyền lần 2 (17/11).
- Nhưng **các rủi ro gốc về con người và quản trị gần như đứng yên**: staff vẫn đăng nhập một yếu tố (pool WORKFORCE
  `MFA=OPTIONAL`, **2/15 user có TOTP**, công tắc MFA admin CIS + Booking vẫn Off, Infra #935 mở từ 19/11); gói ISMS chưa
  ký; bộ pháp lý vẫn 100 % `draft`; chưa tabletop, chưa người giữ quyền thứ hai; key ceremony và runbook xoay khoá CRM
  chưa thử.
- Phát hiện mới đáng chú ý nhất: **MFA staff không có dòng nào trong cổng go-live** (`docs/ops/go-live/checklist.yaml`
  22 dòng, `grep -i mfa` = 0) và trang baseline bảo mật SEC-01 (cổng GL-07 dựa vào nó) đã lỗi thời (last_reviewed
  01/11, nhiều dòng trái thực tế). Tức là kiểm soát quan trọng nhất của R08 có thể trượt qua ngày pilot mà CI không đỏ.
- Mới: tên miền công ty `adventure.asia` không có bản ghi DMARC; TXT uỷ quyền nhận báo cáo DMARC cho tên miền Dev vẫn
  chưa thêm (chờ từ S296) nên báo cáo `rua` không tới, chưa thể siết `p=none`.

## 2. Bảng điểm mục con

| Mục con | 16/11 | 01/12 | Δ | Lý do | Bằng chứng |
|---|---:|---:|---:|---|---|
| Danh tính staff, phiên và MFA | 2 | 2 | 0 | Cơ chế đã xây: công tắc "bắt buộc MFA admin" ở cả 3 app (Booking #286, TripPlanner #286, Infra #934, crm-082), CRM = On; công cụ fence tắt 11 danh tính E2E sẵn sàng (Infra `tools/identity/e2e_identity_fence.py`). Kết quả không đổi: pool `MFA=OPTIONAL`, first factor `EMAIL_OTP` + `PASSWORD`, 0 IdP ngoài, **2/15 user có TOTP**; CIS + Booking Off vì chủ DN chưa cài TOTP ("để sau", S285). Nhóm `cis-admin` 5 người, `booking-admin` 5 (gồm user E2E). Không có dòng MFA trong cổng go-live. | live 01/12: `describe-user-pool` / `get-user-pool-mfa-config` (OPTIONAL, TOTP bật, email MFA tắt), `admin-get-user` đếm `UserMFASettingList` = 2/15, `list-users-in-group`; `gh pr view 935` OPEN từ 19/11; session S285 dòng 46-47, 140 |
| Danh tính tenant / partner / M2M | 4 | 4 | 0 | Pool partner `MFA=ON`, admin-only create, deletion protection; luật mật khẩu pool partner siết (Infra #1041, S295); pool M2M 0 user, 1 client credentials. Pool khách (external) `MFA=OFF` nhưng traveller sign-in đã bỏ (ADR 0019 B2B-only). Còn hở: threat protection (Cognito Plus) tắt ở mọi pool (`UserPoolTier=ESSENTIALS`). | live 01/12 `describe-user-pool` 4 pool; S295 session dòng 23; AA-1166 notes (TripPlanner V6 12 n.a.) |
| Phân quyền và cô lập tenant | 4 | 4 | 0 | Probe cô lập chạy lịch + sau mỗi apply, xanh tới 01/12 02:04Z; vai trò tuỳ chỉnh (AA-1155) có kiểm 13 thao tác duyệt/chi bị từ chối; ASVS L1 V8 Authorization 4/0 cả Partner và TripPlanner. Không thay đổi về chất. | Infra `db-isolation-probe.yml` runs 46558339201, 46447937243 (success); `docs/implementation-notes/AA-1166.md` dòng 25-45; S287 jira-drafts dòng 140 |
| Quản lý và xoay secret | 3 | 4 | +1 | Sổ secret v2: khối rotation mỗi dòng, 57 dòng thêm (Cognito, KMS, ACM, IAM, tên miền, máy agent); kiểm xoay hằng tuần chỉ đọc metadata, mở issue theo mức RED/AMBER (root #1061, run lịch 46432850817 30/11). Xoay thật: master RDS sang RDS-managed (`SecretStatus=active`, xoay 180 ngày, master cũ bị từ chối), 7 client secret Cognito, mật khẩu DB TripPlanner, 3 khoá TripPlanner, key CI bot (6 env `ci-bot`), key IAM user gốc (132 ngày → mới); PAT cũ + token Vercel + key acc1 cũ đã thu hồi. State bucket khoá (`tfstate_protection.tf`: chỉ Terraform đọc/ghi, plan role chỉ ghi `*.tflock`). Live: 56 secret, 1 có rotation tự động, 2 secret đổi > 90 ngày (trong chu kỳ sổ cho phép), 18 secret thiếu tag. Trừ: 2 issue RED mở (token cục bộ trên máy agent, ngày xoay không rõ); key LLM vendor không xoay đợt này (quyết định S295); runbook `secret-rotation.md` vẫn `last_tested: 2026-10-18` dù đã xoay thật 27-28/11; `crm-keys.md` và `key-ceremony.md` `untested`. | `docs/security/secrets-register.md` dòng 9-14; `tools/security/rotation_check.py`; `gh issue list --label secret-rotation` = 2 RED; live `list-secrets` (metadata) + `describe-db-instances` MasterUserSecret active; S297 session dòng 26-34; Infra `accounts/aa365/versions.tf:37` `use_lockfile = true` |
| Bảo vệ PII và mã hoá | 3 | 3,5 | +0,5 | Phạm vi PII thu nhỏ: bảng B2C của Booking đã xoá (bk-076, S298) kèm probe PII trên bảng còn lại; chat TripPlanner có màn lọc dữ liệu cá nhân fail-closed + red-team (AA-1186); 4 CMK đối xứng đều bật rotation; EBS mã hoá mặc định + snapshot BPA; S3 account BPA 4/4. Vẫn trừ: công tắc xoá / crypto-shred trên môi trường pilot đang tắt trong khi DPA mô tả là "live" (GL-20 chưa có bằng chứng); retention chính phần lớn mới DRY RUN (xem lĩnh vực Kiến trúc & dữ liệu). | live 01/12 `kms get-key-rotation-status` 4/4, `get-ebs-encryption-by-default` True, `s3control get-public-access-block` 4×True; backlog README dòng 161 (AA-1186); checklist.yaml GL-20 |
| An toàn repo public và chuỗi cung ứng | 3,5 | 4 | +0,5 | CodeQL default setup `configured` ở 6 repo chính (Partner bật, AA-1114); 2 ReDoS CIS đã sửa; Dependabot open = 0 và secret-scanning open = 0 ở 7 repo; ruleset chặn xoá + force-push nhánh mặc định cả 6 repo (thử force-push bị từ chối 21/11); org: `members_can_create_repositories=false`, 2FA bắt buộc, 2 member, App Vercel gỡ; quét image đang chạy hằng đêm (Infra `image-scan.yml` 4 run xanh tới 30/11) + Node base pin digest; triage lỗ hổng v2 (KEV/EPSS/CVSS v4, SLA), biên bản 11/2026: 0 P0 / 6 P1 / 44 P2; mọi alert code-scanning đang mở (root 16, Partner 2, CIS 2, Infra 1) đều có dòng ngoại lệ có hạn hoặc nằm trong SLA. `alarms.md` đã che ID ALB/TG. Còn hở: repo thứ 7 `AA-Website` chưa bật CodeQL (trang tĩnh, rủi ro thấp); 15 alert ở root là script throw-away trong `docs/audits/` được miễn trừ thay vì loại khỏi phạm vi quét; chưa có SBOM / build provenance. | `gh api code-scanning/default-setup` 7 repo; `gh api …/code-scanning/alerts?state=open`; `docs/security/vuln-exceptions.toml` (19 dòng, hạn 2027-02-23); `docs/security/triage/2026-11.md` dòng 47-48, 86-114; `gh api orgs/…` |
| Phát hiện, log và audit trail | 3 | 3,5 | +0,5 | Thêm: Prowler 5.48.0 hằng tuần (niêm phong riêng tư; lượt 29/11: 10.651 check, 4 Critical đã phân loại, 2 permission Lambda public mồ côi đã gỡ); kiểm AWS chỉ đọc hằng đêm; bằng chứng compliance hằng ngày vào bucket Object Lock GOVERNANCE 365 ngày (thử sửa bị AccessDenied); IAM Access Analyzer `ValidatePolicy` trong plan; rule AWS Health, nhóm admin, enable-user, alarm KMS, alarm WAF. Trial Security Hub / Inspector / Macie chạy 1 lần rồi tắt (0 USD). Không đổi: GuardDuty tắt theo quyết định (bật đúng ngày dữ liệu pilot thật); CloudTrail đa vùng + validation + KMS; Access Analyzer 0 finding ACTIVE. Trừ: lịch GitHub của Prowler Chủ nhật không chạy (29/11 phải dispatch tay). | live 01/12: `guardduty list-detectors` = 0, `securityhub describe-hub` = not subscribed, `inspector2` DISABLED, `accessanalyzer` ACCOUNT ACTIVE / 0 finding, `cloudtrail describe-trails` True/True/KMS; Infra `compliance-aws.yml` dòng 34-35, run 46434972960; `docs/audits/2026-11-29-S298-session/ops-checks.md` dòng 7 |
| Rà quyền và quản trị bảo mật | 2,5 | 3 | +0,5 | Rà quyền lần 2 (17/11, SEC-05-2026q4b): GitHub, Vercel (0 project), IAM (1 IAM user, root MFA, 0 root key, 0 role > 90 ngày không dùng), Cognito, DB role, secret; F-15 xong (key xoay); env `dev` của Infra nay có branch policy (F-03). Change control (AA-1162) đã xây, công tắc duyệt người tắt tới pilot. Trang Compliance readiness + lịch ops có kiểm quá hạn (OC-004 quý, OC-005 tháng). Vẫn trừ: bus factor 1 (2 member GitHub đều là tech lead + break-glass; chưa chỉ định người giữ quyền thứ hai); rà quyền chưa có chữ ký đồng của chủ DN; bản ghi review bảo mật tháng đầu tiên (OC-005, mốc 01/12) chưa thấy; baseline SEC-01 lỗi thời; phiên agent vẫn chạy bằng role admin của người (STS 01/12: role admin 12 giờ). | `docs/audits/2026-11-17-S283-access-review/README.md` §2, §4.3, §5; `gh api orgs/AdventureAsia365-Ecosys` + `…/environments` 01/12; `docs/ops/calendar.yaml` dòng 82-101; `sts get-caller-identity` |
| Sẵn sàng pháp lý | 3 | 3 | 0 | Thêm: DPA Annex 2 v0.7 (S296), trang nghĩa vụ quyền riêng tư theo thị trường (AA-1174 Done), dấu AI Art. 50(2) live trên WordPress / Facebook / export (AA-1168), quyết định "không thu tiền, không dữ liệu thật trước khi luật sư duyệt" (S295 Q1 → GL-16). Không đổi: 16/17 file `docs/legal/` `draft` (1 `active`, 1 `superseded`), Annex 3 còn 4 chỗ `[To confirm]`, thời điểm luật sư chưa quyết (chủ DN), hồ sơ chuyển dữ liệu ra nước ngoài + DPIA theo PDPL/NĐ 356 vẫn bản nháp; NĐ ngành công nghệ số hiệu lực 22/12 (OC-051) chưa có ý kiến luật sư. | `grep '^status:' docs/legal/*.md`; `grep -c 'To confirm'`; checklist.yaml GL-16; calendar OC-051, OC-083 |
| Ứng phó sự cố và diễn tập bảo mật | 2,5 | 2,5 | 0 | Thêm: kịch bản tabletop, checklist người giữ quyền thứ hai, trang chạy không cần agent, runbook kênh cảnh báo 2 (root #1057, #846); red-team AI lần đầu (CIS 12/1/3; TripPlanner 13/1; CRM 12/12, tổng < 0,5 USD); drill failover LLM (S298). Không đổi về thực hành: drill index vẫn 2 dòng "to fill" (runbook-only, tabletop với chủ DN); break-glass `last_tested` 19/10; xoay DEK CRM và key ceremony chưa thử; không có kênh cảnh báo / người trực thứ hai. | `docs/ops/drills/README.md` (2 dòng `yyyy-mm-dd (to fill)`); `docs/ops/runbooks/{break-glass,crm-keys,key-ceremony}.md` front-matter; backlog README dòng 29 (e), dòng 208 |
| **Hệ quản lý (ISMS/AIMS-lite) và cổng go-live** (mục mới) | — | 2,5 | mới | Đã có: gói ISMS/AIMS-lite 12 tài liệu (policy, scope, risk register, SoA, AI impact) v0.2 trong kho S3 riêng tư; ASVS 5.0 L1 tự đánh giá lần đầu (Partner 51 pass / 15 fail / 4 n.a.; TripPlanner 32/3/35); cổng go-live 22 dòng với tool + workflow hằng tuần (run lịch 46410415443 xanh 30/11). Chưa đạt: gói ISMS **chưa ký** (chờ chủ DN từ 26/11); cổng go-live **1/20 dòng gate có proof** (GL-10), ngày go-live (GL-18) và ngày dữ liệu pilot (GL-19) đều `null`; 13 dòng hạn 31/12; MFA staff và fence E2E không có dòng; GL-07 dựa vào baseline lỗi thời; trang Compliance đo 21/11 chỉ 8/48 control đạt (ISO 27001 chặt 2,4 %). CIS và Booking chưa có ASVS. | `docs/ops/go-live/checklist.yaml` (đếm proof); `.github/workflows/golive-gate.yml`; S292 session dòng 43; `docs/implementation-notes/AA-1166.md`; S287 jira-drafts dòng 150-157; plan.json `waiting` AA-1166 |

Điểm lĩnh vực = trung bình 11 mục con = 36/11 = **3,27 → 3,3** (10 mục cũ: 33,5/10 = 3,35; 16/11: 3,1).
Ghi chú critic: giữ "Danh tính staff" ở 2 dù cơ chế đã xây, vì thang đo chấm thực hành (kết quả một yếu tố không đổi);
giữ "Ứng phó sự cố" ở 2,5 vì tabletop, break-glass và xoay DEK — ba hành động S282 nêu — chưa chạy.

## 3. Trạng thái rủi ro và kế hoạch S282 thuộc lĩnh vực này

| Rủi ro / việc S282 | Trạng thái | Bằng chứng |
|---|---|---|
| R08: staff (kể cả admin) đăng nhập một yếu tố | **Chưa xong (bị chặn bởi một bước người).** Cơ chế bắt buộc MFA admin có ở 3 app; CRM On; CIS + Booking Off chờ chủ DN cài TOTP; Infra #935 (bỏ geo-rule WAF cho host staff) mở 12 ngày; pool vẫn OPTIONAL, 2/15 có TOTP. Quyết định lệch nhau: S286 D1 "MFA admin tắt tới prod" vs S285/S296 "bật khi chủ DN có TOTP" (plan.json `waiting` AA-1111). | live `get-user-pool-mfa-config`; `gh pr view 935`; S286 session dòng 92; plan.json waiting AA-1111 |
| R10: bộ pháp lý draft, chưa quyết luật sư, `[To confirm]` | **Một phần.** Đã chốt cổng cứng "không tiền / không dữ liệu thật trước luật sư" (GL-16); Annex 2 v0.7; Art. 50 live. Còn: toàn bộ draft, 4 `[To confirm]`, chưa có ngày luật sư. | `docs/legal/*` front-matter; GL-16 |
| R13: ứng phó sự cố bảo mật chưa diễn tập | **Một phần.** Xoay thật secret ít rủi ro: xong (Cognito, TripPlanner, master RDS, CI bot). Tabletop, thử break-glass qua managed login, xoay DEK trên đại lý tổng hợp: chưa. | drills README; `crm-keys.md last_tested: untested`; `break-glass.md last_tested: 2026-10-19`; S296 dòng 29, S297 dòng 26-34 |
| R25: rà quyền cũ, F-15 chưa kiểm, baseline lệch | **Phần lớn xong.** Rà quyền 17/11 đủ 6 nguồn + IAM live; key IAM gốc xoay; F-03 env `dev` có rule. Còn: baseline SEC-01 vẫn lệch (xem rủi ro mới N2), chưa chữ ký chủ DN. | S283 access-review §4.3 "Update 17/11"; `gh api …/environments` |
| R26: repo public chứa ID ALB/TG | **Xong.** `alarms.md` che `targetgroup/<name>/{masked}`; lint resource-ID trong docs public (root #1051). | `grep targetgroup/ docs/generated/alarms.md`; commit e5990808 |
| R29: Partner chưa bật CodeQL; CIS 2 ReDoS high | **Xong.** Partner `configured` (AA-1114, S283); ReDoS sửa; 2 alert Partner còn mở là ngoại lệ có lý do (HMAC-SHA1 của webhook nhà cung cấp; `pull_request_target` chỉ checkout làm dữ liệu). | `gh api code-scanning`; `vuln-exceptions.toml` dòng 193-240 |
| R30: biên public chưa có rate limit chung | **Phần lớn xong.** Rule theo người xem trên đường CloudFront của CRM (AA-1165, COUNT 10.647 → BLOCK 10.205 × 429), rule rate TripPlanner theo IP / theo path model / challenge, `StaffWebRateLimit`, ACL trên ALB + 2 stage REST API + 4 pool Cognito; endpoint execute-api mặc định tắt. Còn: web ACL CloudFront cho prod (GL-13, ~5-6 USD/tháng). | live `wafv2 get-web-acl` (10 rule), `list-resources-for-web-acl` (ALB 1, API GW 2, Cognito 4); checklist GL-13 |
| R34: agent chạy bằng role admin của người, prompt injection chưa trong threat model | **Một phần (giữ theo quyết định D3 tới prod).** Giảm thiểu: `gh` bỏ `admin:org`, break-glass GitHub đăng xuất khỏi máy agent, token MCP ra khỏi `~/.zshrc`; hook subagent; red-team AI có kịch bản injection. Role agent chỉ đọc là GL-02 (hạn 31/12). STS 01/12 vẫn là role admin 12 giờ. | S295 session dòng 32; checklist GL-02; `sts get-caller-identity` |
| R43: không có GuardDuty / Security Hub, chưa DAST | **Một phần theo kế hoạch.** ZAP baseline hằng tháng (ngày 3), 0 High lượt 25/11; Prowler hằng tuần miễn phí thay Security Hub; trial Security Hub / Inspector / Macie đã chạy và tắt. GuardDuty foundational + S3 (~15-20 USD/tháng) đã được "có" nhưng chỉ bật đúng ngày dữ liệu pilot (OC-063). | live guardduty = 0; root `zap-baseline.yml` dòng 29-32; calendar OC-063, OC-094 |
| R01 (phần bảo mật): bus factor 1 | **Chưa xong.** Checklist người giữ quyền thứ hai có (`docs/security/second-key-holder-checklist.md`), chưa chỉ định người; AA-1110 In Review; chủ DN được đề xuất làm người trực thứ hai (sec-Q16). | plan.json waiting AA-1110; GitHub org 2 member |
| R11 (phần bảo mật): scrub PII trước AI | **Một phần** (chi tiết ở lĩnh vực AI): TripPlanner chat fail-closed (AA-1186); báo cáo S295 xác nhận gateway có scrub. | backlog README dòng 161 |
| R45: tên miền Dev chở staff sign-in, chưa rõ registrar / gia hạn / prod | **Một phần.** Kiểm xoay hằng tuần đọc hạn tên miền qua RDAP; quyết định để tên miền Dev hết hạn 04/04/2027 (OC-081: không service nào được phụ thuộc). Tên miền prod và nơi đặt staff sign-in prod: chưa thấy quyết định (không kiểm sâu). | `rotation_check.py` docstring (Domains); calendar OC-081 |
| Now: generator `alarms.md` che ID + lint | Xong (như R26). | |
| Now: CodeQL Partner + sửa 2 ReDoS | Xong (như R29). | |
| Now: tạo BO-5, chỉ định người giữ quyền thứ hai, nháp checklist go-live | **Một phần.** Checklist go-live có (22 dòng + CI); người giữ quyền thứ hai chưa có. | `docs/ops/go-live/` |
| Next: MFA bắt buộc cho staff + amendment ADR 0006 | **Chưa xong** (như R08). | |
| Next: DPA ký, quyết luật sư, điền `[To confirm]`, đối chiếu Art. 50 | **Một phần** (Art. 50 xong; còn lại chưa). | |
| Next: tabletop 60 phút, xoay 1 secret + 1 DEK, thử break-glass, 4 runbook | **Một phần** (xoay secret xong; phần còn lại chưa). | |
| Next: rate limit biên + quyết định role agent chỉ đọc | **Xong phần quyết định**: rate limit làm (AA-1165, ~0,10 USD/tháng alarm); role agent giữ tới prod (D3), gắn GL-02. | |
| Next: rà quyền bổ sung (12 user, IAM user/key), registrar, tên miền prod | **Phần lớn xong** (rà quyền + IAM); registrar/tên miền prod chưa kiểm. | |
| Later: GuardDuty khi có PII thật; ZAP định kỳ | GuardDuty: trigger đã ghi (OC-063). ZAP: **xong** (hằng tháng). | |

## 4. Rủi ro mới

| # | Rủi ro | Tác động | Khả năng | Bằng chứng | Hành động |
|---|---|---|---|---|---|
| N1 | MFA staff và fence E2E không nằm trong cổng go-live: cổng có 22 dòng, không dòng nào đòi "MFA admin bắt buộc ở CIS/Booking" hay "11 danh tính E2E đã tắt"; ngày pilot có thể tới mà CI vẫn xanh trong khi admin đọc dữ liệu mọi đại lý bằng một yếu tố. Hai quyết định lệch (S286 D1 vs S296 sec-Q2). | cao | trung bình | `grep -i mfa docs/ops/go-live/checklist.yaml` = 0; baseline SEC-01 không đánh dấu MFA staff "before prod"; S286 session dòng 92 | Thêm GL-23 (gate_date `pilot_data`): MFA admin On ở CIS + Booking + CRM, Infra #935 apply, pool admin có TOTP; GL-24: `e2e_identity_fence.py --apply` read-back = 0 enabled. Ghi một dòng chốt quyết định (thay D1). 0 USD, S. |
| N2 | Baseline bảo mật SEC-01 lỗi thời nhưng là nguồn của GL-07: front-matter `last_reviewed: 2026-11-01`; còn ghi "Cognito cutover AA-816 partial" (AA-816 Done), "legacy admin login still on", env apply tên `prod` sẽ đổi (đã đổi `dev`), "apply role đọc mọi secret" (boundary đã Deny), "TripPlanner has no image gate" (đã có quét đêm). | trung bình | cao | `docs/security/baseline.md` dòng 9, 40, 67, 69, 71; `docs/linear-export/…/AA-816.md` state Done; S283 access-review §4.2 | Một root PR làm mới baseline theo live 01/12, đánh dấu rõ dòng "before pilot"/"before prod"; lint: trang có `review_every_days` mà commit sửa nội dung thì phải đổi `last_reviewed`. 0 USD, S. |
| N3 | Tên miền công ty không có DMARC; uỷ quyền báo cáo DMARC chéo tên miền vẫn thiếu: `_dmarc.adventure.asia` rỗng (SPF `-all` có); bản ghi `…_report._dmarc.adventure.asia` chưa có nên báo cáo `rua` của tên miền Dev bị bên nhận bỏ, `p=none` không siết được. Thư mời staff / mã đăng nhập / mail giả mạo chủ DN dễ bị giả. | trung bình | trung bình | `dig TXT` 01/12 (1.1.1.1 và 8.8.8.8); backlog README dòng 29 (a), 30 (a) | Tech lead thêm 2 TXT trên Cloudflare: DMARC `p=none; rua=…` cho tên miền công ty và TXT uỷ quyền; sau 2-4 tuần đọc báo cáo rồi lên `quarantine`. 0 USD, 10 phút. |
| N4 | Danh tính E2E chiếm 11/15 user của pool staff, đều enabled, một yếu tố, một số có quyền ghi (A10b, A10e, A10g, A10h); phụ thuộc hộp thư trên tên miền Dev. Chỉ tắt vào ngày pilot. | trung bình | thấp | live `list-users --filter email ^= "e2e"` = 11 / 11 enabled; ADR 0006a A10…A10h; `e2e_identity_fence.py` docstring | Giữ kế hoạch, nhưng: (a) chạy `e2e_identity_fence.py` DRY RUN mỗi tuần trong lịch ops (đếm unmapped = 0); (b) đưa `--apply` vào cổng (N1). 0 USD. |
| N5 | Quyền quản trị của bên thứ ba còn trong tài khoản hạ tầng: role Identity Center của reseller gắn `AdministratorAccess` (Prowler Critical #3), kế hoạch gỡ "sau 02/12". Trong cửa sổ chuyển org có thêm principal mới (role org, assignment Identity Center) mà rà quyền 17/11 chưa phủ. | cao | thấp | `docs/audits/2026-11-29-S298-session/ops-checks.md` dòng 7 | Ngày 03/12: gỡ role reseller, chạy lại phần IAM của rà quyền (4.3) và ghi addendum SEC-05 (danh sách role + trust ngoài account); Access Analyzer phải về 0 ACTIVE. 0 USD, S. |
| N6 | Lịch GitHub không tin được cho kiểm bảo mật: Prowler Chủ nhật 29/11 không chạy, phải dispatch tay; ZAP, kiểm xoay, evidence cùng cơ chế. Một lượt bị bỏ sẽ làm bằng chứng Compliance hết hạn âm thầm. | thấp | trung bình | S298 session dòng 103; ops-checks dòng 7 | Kiểm quá hạn của lịch ops (`ops_calendar.py`) đã có: thêm "lượt Prowler/ZAP/rotation cuối cùng > N ngày" thành dòng RED trong khối trạng thái đầu phiên. 0 USD, S. |
| N7 | Bằng chứng tài liệu lệch với thực hành: runbook `secret-rotation.md` `last_tested` 18/10 dù xoay thật 27-28/11; drill index không ghi lượt xoay. Auditor bên ngoài (đại lý lớn, ISO) sẽ đọc là "chưa thử". | thấp | cao | front-matter runbook; S296/S297 session | Ghi `last_tested` + link bằng chứng S295-S297; thêm dòng vào drill index. 0 USD, XS. |
| N8 | Token cục bộ của agent có ngày xoay không rõ (2 issue RED: token tích hợp Notion MCP, PAT của plugin GitHub MCP) trên cùng máy chạy role admin 12 giờ (cộng hưởng R34). | trung bình | thấp | `gh issue list --label secret-rotation` | Tech lead xoay 2 token (scope tối thiểu, hạn ≤ 90 ngày), ghi `last_rotated`; issue tự đóng ở lượt kiểm sau. 0 USD. |
| N9 | Root Terraform của acc3 không bật `use_lockfile` / `encrypt` trong backend (acc1, management, aa365 đều bật). | thấp | thấp | Infra `accounts/acc3-bedrock/versions.tf` dòng 31-34 | Thêm `encrypt = true`, `use_lockfile = true` trong PR nhỏ kế tiếp chạm root này. 0 USD, XS. |

## 5. Khuyến nghị (cỡ startup, ưu tiên 0 USD)

### Now (tuần này)
- [XS, chủ DN + tech lead] Chủ DN cài TOTP (10 phút) → bật MFA admin CIS + Booking → merge + apply Infra #935. Nếu chủ
  DN chưa rảnh: bật bắt buộc cho mọi admin khác ngay, cho tài khoản chủ DN một ngoại lệ có hạn (≤ 14 ngày) ghi trong
  sổ ngoại lệ Compliance. 0 USD.
- [S, agent] Thêm GL-23 (MFA staff) và GL-24 (fence E2E) vào cổng go-live; chốt lại quyết định MFA (thay D1 S286). 0 USD.
- [S, agent] Làm mới baseline SEC-01 theo live; lint `last_reviewed`; ghi `last_tested` cho runbook xoay secret. 0 USD.
- [XS, tech lead] Hai TXT DMARC trên Cloudflare (N3). 0 USD.
- [S, tech lead] Bản ghi review bảo mật tháng đầu tiên trên Compliance readiness › Reviews (OC-005, mốc 01/12). 0 USD.
- [S, tech lead + agent] 03/12: gỡ role reseller `AdministratorAccess`, addendum rà quyền IAM (N5). 0 USD.
- [XS, tech lead] Xoay 2 token cục bộ RED (N8). 0 USD.

### Next (trước ngày dữ liệu pilot thật, GL-19)
- [S, chủ DN] Ký gói ISMS + chấp nhận rủi ro 8 tuần; chọn ngày luật sư (GL-16); đặt GL-18/GL-19 để cổng có hạn thật.
- [S, tech lead + chủ DN] Tabletop 60 phút (kịch bản đã viết), thử break-glass qua managed login, xoay DEK trên đại lý
  tổng hợp, chạy key ceremony (GL-06); chỉ định người giữ quyền thứ hai. 0 USD.
- [S, tech lead] Ngày pilot: công tắc duyệt người của change control (GL-15), fence E2E `--apply`, GuardDuty foundational
  + S3 (**~15-20 USD/tháng**, đã duyệt) và Backup Vault Lock (**~1-3 USD/tháng**, đã duyệt).
- [M, agent] ASVS 5.0 L1 cho CIS admin và Booking (0 USD, đọc code); sửa 6 fail V6 Authentication của Partner.
- [XS, agent] `use_lockfile` cho root acc3 (N9).

### Later (sau go-live hoặc khi có trigger)
- [M, agent] ASVS L2 tự đánh giá; SBOM + build provenance (GitHub artifact attestation miễn phí trên repo public).
- [S, tech lead] Cognito threat protection (gói Plus, tính theo MAU) và web ACL CloudFront prod (~5-6 USD/tháng, GL-13)
  khi dựng prod; pentest khi đại lý lớn / EU yêu cầu (D5).
- [S, tech lead] Role agent chỉ đọc mặc định (GL-02) khi có prod hoặc người thứ hai; chứng nhận ISO chỉ khi khách đòi.

## 6. Chưa kiểm

- Giá trị công tắc MFA admin và fence pilot trong DB của từng app (không ECS exec theo luật read-only); dựa vào log S285/S296.
- Nội dung gói ISMS, chi tiết ASVS và báo cáo red-team (kho S3 riêng tư); điểm Compliance readiness hiện tại (trang sau đăng nhập).
- IAM live của acc2 (list-users, tuổi key) sau 17/11; acc1, acc3, tài khoản quản lý (SCP, Identity Center, role org) — ngoài profile.
- Kết quả lượt Prowler 30/11 trở đi và chi tiết 1.309 High (bằng chứng niêm phong riêng tư).
- Thành viên/2SV Google Workspace, sở hữu registrar và MFA tài khoản Cloudflare; tên miền prod.
- Scrub log Sentry; retention/redaction live từng kind (thuộc lĩnh vực Kiến trúc & dữ liệu).
- Văn bản PDPL, NĐ 356, NĐ ngành công nghệ số không tải lại; dùng trích dẫn của dự án.

## 7. Nguồn

`docs/audits/2026-11-16-S282-session/ecosystem-audit/README.md` (mốc); `docs/security/` (baseline, secrets-register,
vuln-exceptions, triage/2026-11); `docs/audits/2026-11-17-S283-access-review/`, `2026-11-20-S286-devsecops-standards/`,
`2026-11-21-S287-compliance-tracking/`, `2026-11-27-S295-advisory/security-audit-public-summary.md`,
`2026-11-29-S298-session/ops-checks.md`; `docs/ops/go-live/checklist.yaml`, `docs/ops/calendar.yaml`,
`docs/ops/drills/README.md`, `docs/ops/runbooks/`; `docs/legal/`; `docs/backlog/README.md`, `docs/backlog/tracker/plan.json`;
`docs/sessions/` S283-S299; `docs/implementation-notes/AA-1166.md`; Infra `tfstate_protection.tf`, `versions.tf`,
`tools/identity/e2e_identity_fence.py`, `.github/workflows/compliance-aws.yml`; lệnh chỉ đọc 01/12/2026: `cognito-idp`,
`wafv2`, `guardduty`, `securityhub`, `inspector2`, `accessanalyzer`, `cloudtrail`, `rds`, `kms`, `ecr`, `ec2`, `s3control`,
`secretsmanager list-secrets` (metadata), `gh api` (org, code-scanning, dependabot, secret-scanning, environments, runs),
`dig`, `curl` health công khai.
