# Critic liên lĩnh vực — Audit hệ sinh thái S300 (01/12/2026)

Tác nhân: Claude Code (subagent critic, chỉ đọc). Đầu vào: 7 file `areas/*.md` và kết quả của các skeptic đã kiểm
chứng (2 skeptic mỗi lĩnh vực cho Kiến trúc & dữ liệu, AI & LLMOps, Bảo mật, Hạ tầng & FinOps; 1 skeptic còn một phần
cho Giao hàng & vận hành; KHÔNG có skeptic cho Sản phẩm & tri thức và Quy trình người + agent). Mốc so sánh: audit S282
(16/11, chung 3,2/5). Thang giữ nguyên: 1 ad hoc, 2 lặp lại được, 3 được định nghĩa, 4 được đo, 5 được tối ưu.

Critic tự kiểm thêm ba điểm live lúc ~04:45Z ngày 01/12 (chỉ đọc):

- Infra #1099 (alarm RDS FreeableMemory) **đã apply**: Terraform Apply Dev run 46577064524 (04:37Z, success); live có
  38 alarm, alarm `…rds-freeable-memory-low` ở OK. Như vậy câu "merged, chưa apply" của hai skeptic Hạ tầng đúng lúc họ
  kiểm, nay đã hết. Khuyến nghị "merge/apply #1099" chuyển thành **xong**; còn lại phần tìm nguồn tải lúc 02:00Z.
- Alarm snapshot copy-age vẫn ALARM (từ 28/11 23:26Z).
- release-please Booking: run mới nhất 00:29Z vẫn failure; AA-Website: 0 ruleset.
- `tools/docs/aws_mask.py` không có trên `origin/master`: các lane đã che dữ liệu bằng tay. File này không chứa ID tài
  khoản, ARN, e-mail hay tên secret.

## 1. Quy tắc chấm thống nhất áp dụng cho mọi lĩnh vực

S282 đã dùng "mức chung cho tài liệu lệch". Lần này critic dùng bốn quy tắc, áp như nhau ở mọi lĩnh vực:

| # | Quy tắc | Áp vào |
|---|---|---|
| Q1 | **Một lần chạy, chưa có nhịp lặp thì không lên bậc.** Drill/red-team/rehearsal chạy một lần cho bằng chứng, nhưng mức 4 cần lặp có lịch. | AI gateway (giữ 4), red-team AI (3,5 → 3), Deploy an toàn (4,5 → 4) |
| Q2 | **Đo mà không xử lý thì trần 3,5.** Có số/alarm/verdict nhưng không ai hành động (alarm ALARM nhiều ngày, verdict drift không bao giờ sạch, reconcile báo ok khi lệch lớn) thì không đạt 4. | Schema ref & drift 3,5; Sizing 4 → 3,5; Đối soát ledger 3 → 2,5; Cost ledger AI 4 → 3,5; Phát hiện bảo mật giữ 3,5 |
| Q3 | **Cùng một sự thật, cùng một hướng điểm ở mọi lĩnh vực.** | AA-Website không rào (CI Giao hàng 4 → 3,5 cùng chuỗi cung ứng Bảo mật 4 → 3,5); sổ bài học phình (Guard bài học Giao hàng 4 → 3,5, cùng Quy trình "Công cụ và guard" 3,5) |
| Q4 | **Tiến bộ phải nằm sau mốc 16/11.** Việc đã làm trước mốc không tính delta. | Mạng (S3 endpoint 01/11) 3,5 → 3; Budget acc1 (13/11) không là delta; Note S279 (13/11) không là tiến bộ R05 |

## 2. Điểm cuối theo lĩnh vực

| Lĩnh vực | 16/11 | Lane báo | Sau critic | Δ so 16/11 |
|---|---:|---:|---:|---:|
| Kiến trúc & dữ liệu | 3,5 | 3,6 | **3,5** | 0 |
| AI & LLMOps | 3,4 | 3,6 | **3,3** | −0,1 (8 mục so sánh được: 3,4, đi ngang) |
| Bảo mật & tuân thủ | 3,1 | 3,3 | **3,2** | +0,1 |
| Hạ tầng & FinOps | 3,3 | 3,4 | **3,2** | −0,1 (9 mục so sánh được: 3,3, đi ngang) |
| Giao hàng & vận hành | 3,2 | 3,7 | **3,5** | +0,3 |
| Sản phẩm & tri thức | 3,0 | 3,1 | **3,1** | +0,1 |
| Quy trình người + agent (mới) | (≈3,3 quy suy) | 3,1 | **3,1** | n/a |
| **Chung (7 lĩnh vực)** | **3,2** | 3,4 | **3,3** | **+0,1** |

Cách tính: mỗi lĩnh vực là trung bình mọi mục con (kể cả mục mới), làm tròn 1 chữ số. Chung = trung bình 7 lĩnh vực =
22,9 / 7 = 3,27 → 3,3. So sánh với S282 theo 6 lĩnh vực (gộp Sản phẩm + Quy trình = 3,1): 19,8 / 6 = 3,3.

Kết luận một câu: **trong 15 ngày hệ thống thêm nhiều kiểm soát (go-live gate, auto-rollback, DORA, scrub PII, retention
policy, red-team, ops calendar), nhưng điểm chỉ nhích 0,1 vì phần lớn kiểm soát mới đang ở dạng "đo mà chưa xử lý" hoặc
"chạy một lần", và nút thắt con người (bus factor, hàng chờ duyệt) không đổi.**

## 3. Điều chỉnh từng lĩnh vực (có lý do)

### 3.1 Kiến trúc & dữ liệu: 3,6 → 3,5

| Mục con | Lane | Critic | Lý do |
|---|---:|---:|---|
| Retention DM-7.1 và archive | 3,5 | **3** | Chấp nhận skeptic: chính sách đã duyệt ~94 % dòng + CI là mức 3. Xoá thật chỉ chứng minh ở 2/6 kind CIS live (4 kind live với 0 ứng viên); đường PII (TP outbox redact, sàn CRM) vẫn dry-run; Booking/CRM/TP chưa kiểm live; cam kết 30 ngày cho bản sao đang vỡ (alarm copy-age). Cổng đúng là **GL-20**, không phải GL-17. |
| Sizing RDS, C4.3, C8 | 4 | **3,5** | Q2. Trigger C3 (read model catalog) bật từ S255 chưa xử lý; câu lệnh tốn nhất `v_tour_place` (~22 % thời gian DB) thuộc **pool cis-tenant của CIS**, không phải TripPlanner, nên D3 không chạm tới; FreeableMemory xuống **67 MiB lúc 02:00Z 01/12** (skeptic Hạ tầng, live). SLI browse: lần trượt **đầu tiên** (W49), không phải "hai tuần liên tiếp". |
| Các mục còn lại | — | giữ | Quyền sở hữu 4 (lưu ý: guard rule g chỉ chạy ở CI CIS; owners.yaml và allowlist rule g là hai registry đồng bộ tay); Migration 4 (lưu ý: 27/33 failure DB Migrate là dispatch lặp không chẩn đoán); Schema ref 3,5; RLS 3,5; Job runner 3,5; Backup 3; ADR 3,5 (docs/context có **13** trang, không phải 10). |

Sửa sự thật khác (không đổi điểm): N6 `booking.v_place_addons` **đã** đăng ký trong owners.yaml (status contract, Infra
#983) + contract `supply.place_addons.v1`; chỉ thiếu dòng allowlist rule g → đây là lệch hai registry, không phải coupling
chưa ghi. N2: 15/17 finding drift do replay tp-021 lỗi quyền harness (kéo tp-026/034), 1 do partition CRM, 1 do CHECK
bk-076 nhúng timestamp; rủi ro thật là verdict **không bao giờ sạch** nên thay đổi tay thật sẽ chìm trong nhiễu. Từ 23/11
có 22 PR dump merge khi còn vi phạm RLS (13 ci-bot, 9 agent điều phối). N1: DB Migrate đã tự gắn +30 ngày; hạn 180 ngày
của snapshot 296 đến từ luật archive bảng chết (ADR 0007:303, dead-table-registry) — đây là **hai luật đã duyệt mâu thuẫn
nhau**, cần một quyết định. Dead Table Registry lỗi thời so với live (wave 1 đã drop, 2 bảng đã sang schema `retired`).
Số migration từ 16/11: 121 file (CIS 76, Booking 21, CRM 18, TP 6).

### 3.2 AI & LLMOps: 3,6 → 3,3

| Mục con | Lane | Critic | Lý do |
|---|---:|---:|---|
| Cost ledger, phân bổ, trần | 4 | **3,5** | Q2. `llm_cost_reconcile` báo ok khi lệch 1.924 %, acc1 no_data 20 ngày, 92 % chi AI (Anthropic + OpenAI) không đối chiếu được. Trần cứng CIS/CRM và AA-1143 (một nguồn trần connection) giữ mục này trên 3. |
| Cổng chất lượng, eval | 3,5 | **3** | Mọi lý do S282 chấm 3 còn nguyên: v7 vẫn no_go, judge chưa hiệu chuẩn (kappa 0,562/13 cặp), cổng advisory; eval-regression chạy lần cuối 01/08 và **chỉ có pipeline `s1_old` với writer Haiku**, không đo writer đang chạy (S1 v2 Sonnet 5.5, T2, T9). Time-box đóng là một quyết định, không phải một bậc. |
| Rủi ro nhà cung cấp, miền lỗi | 3 | **2,5** | Ba miền lỗi chỉ chứng minh cho CIS và cho Claude 4.x (Claude 5.x có hai miền rồi hạ model). **TripPlanner chỉ có một miền lỗi là acc3** (tài khoản AWS đang chặn 7 model; không có hop acc1/Anthropic/OpenAI, nằm ngoài route control và drill); CRM chỉ có acc1 cá nhân. Kế hoạch thoát acc1 chưa có; OC-024 quá hạn 30/11. |
| Red-team, kiểm soát đầu ra (mới) | 3,5 | **3** | Q1: chạy một lần mỗi app, 3 case CIS chưa chạy, không có dòng lịch, prompt fence tắt. CRM tốn 0,0035 USD (0,057 là tổng TP + CRM). |
| Các mục còn lại | — | giữ | Gateway 4 (drill 29/11 là probe đổi hop, không phải route-trace 3 tour sau 01/12 như S282 yêu cầu); Prompt 3,5 (prompt-register last_reviewed 31/10 đã quá hạn rà); PII 3,5 (scrub CIS rộng hơn e-mail/phone: JWT, thẻ, CCCD, hộ chiếu, OTP…; hở thật là tên và địa chỉ tự do); Register 4; Observability & tài liệu AI 3. |

Sửa sự thật: TripPlanner **đã** đọc phần trần connection từ view CIS (AA-1143, TP #284) nhưng enforce mặc định tắt
và fail open → khuyến nghị đúng là "bật enforce + cấp dòng trần riêng cho TP", không phải "xây đọc view". tp_compose
không mang chữ tự do của khách (agent._build_body chỉ gửi tên + text_extract); tp_plan_chat có màn PII fail closed
(TP #310 MERGED 29/11). Register LLM01 và module scrub CIS mâu thuẫn nhau về tp_compose → sửa Register. Đã có một lời gọi
Cohere Embed thành công ngày 01/12 (lane l1200); phần thiếu là Guardrail và bộ probe **sau 02/12**. R05 = "chưa làm phần
hành động", không phải "một phần" (budget acc1 có từ 13/11, trước mốc). OC-003 (C8 hằng tháng) đã là mục lặp; chỗ hở
là template capacity-review không có mục đối chiếu ledger/hoá đơn. acc1 "không hard stop" (ADR 0001a Note S279) mâu thuẫn
với "Dev hard_stop" (AA-1126) — chưa kiểm.

### 3.3 Bảo mật & tuân thủ: 3,3 → 3,2

Hai skeptic đề xuất khác nhau; critic hợp nhất:

| Mục con | Lane | Critic | Lý do |
|---|---:|---:|---|
| Danh tính staff, MFA | 2 | **2,5** | ADR 0006c **Accepted** (amends ADR 0006 d4), cơ chế ở 3 staff API, CRM đã bắt buộc: kiểm soát đã được định nghĩa và có một phần thực hành. Thực tế CIS/Booking vẫn một yếu tố: **chỉ 1 người đang hoạt động có TOTP** (2/15 tính cả user đã disabled), pool cho phép PASSWORD làm yếu tố đầu ở tier ESSENTIALS. Bị chặn cả bởi TOTP của business owner lẫn quyết định S286 D1 chưa bãi bỏ. |
| Danh tính tenant/partner/M2M | 4 | **3,5** | Hai skeptic đồng ý. Pool external vẫn live: 2 client (TripPlanner OAuth code, booking-customer), native self sign-up bật trong tfvars, MFA OFF, 10 user enabled gồm 1 địa chỉ Gmail cá nhân; CONTEXT TripPlanner ghi client đã bỏ. ASVS L1 Partner: V6 6 pass / 6 fail. |
| Quản lý và xoay secret | 4 | **3,5** | Đã xoay thật nhiều loại khoá và có kiểm hằng tuần, nhưng crm-keys + key-ceremony untested, runbook secret-rotation last_tested 18/10, 1/56 secret tự xoay, 2 issue RED, 18/56 secret thiếu tag. |
| An toàn repo public, chuỗi cung ứng | 4 | **3,5** | Q3. AA-Website (public, có deploy) 0 ruleset, không branch protection, không CodeQL; 2 alert CIS (#50, #61) **không** có trong vuln-exceptions (chỉ P2 trong triage) → 19/21, không phải "mọi alert". SBOM **đã có** cho image (syft/Trivy); thiếu thật là provenance/attestation và SBOM cho Lambda zip TripPlanner. |
| Các mục còn lại | — | giữ | Phân quyền 4; PII 3,5 (đổi lý do: retention phần lớn đã live/được duyệt, scrub gateway CIS live — khớp lĩnh vực Dữ liệu và AI); Phát hiện 3,5 (lưu ý: 1.309 High Prowler chưa có vòng triage, Q2 giữ ở 3,5); Quản trị 3 (OC-005 đến hạn hôm nay, không tính trừ); Pháp lý 3 (**15 draft, 1 active, 1 superseded** trên 17 file, không phải "100 % draft"); Ứng phó sự cố 2,5; ISMS/cổng go-live 2,5. |

Trạng thái sửa: R08 và Next "MFA bắt buộc + amendment ADR 0006" = **một phần** (amendment xong). ZAP hằng tháng =
**một phần** (chỉ dispatch tay 25/11, lượt cron đầu là 03/12). N9: `use_lockfile` có ở acc1/aa365/management,
`encrypt` chỉ ở management; acc3 không có cả hai.

### 3.4 Hạ tầng & FinOps: 3,4 → 3,2

| Mục con | Lane | Critic | Lý do |
|---|---:|---:|---|
| Mạng | 3,5 | **3** | Q4, hai skeptic đồng ý: S3 gateway endpoint apply 01/11 (#579), trước mốc; #1051 chỉ là note thiết kế; NAT t4g.nano một AZ vẫn là SPOF. |
| Tag và phân bổ chi phí | 3,5 | **3** | Mức giảm 50 % → 15,5 % chủ yếu là hiệu ứng đo (tag App chỉ tính từ 15/10). Untagged + shared chưa showback ≈ 54 %, không tốt hơn S282. Snapshot: 7/10 có tag; DB Migrate mới đã gắn tag khi tạo, chỉ 3 snapshot cũ thiếu. |
| Xu hướng chi phí, chi phí đơn vị | 3,5 | **3** | Báo cáo S299 là năng lực S282 đã chấm, áp lại; chỉ số đơn vị đổi định nghĩa (gãy đường xu hướng); kết quả xấu đi: tháng 11 ≈ 273,6 USD đủ ngày (+28 %). Dự báo tháng 12 304,25 là của AWS (p80 287,5-321,0); ước tính riêng S299 là 287-292. |
| Đối soát ledger với hoá đơn (mới) | 3 | **2,5** | Q2: kiểm soát tự động cho kết quả sai; mức khớp 1 % của Bedrock chỉ có nhờ script tay trong C8. Thống nhất với AI "Cost ledger" 3,5 (AI chấm cả trần cứng, mục này chỉ chấm đối soát). |
| Ngân sách và cảnh báo | 4 | 4 | Giữ nhưng đổi lý do: anomaly monitor acc2 **vẫn chạy** lúc 01/12 04:06Z (khoảng mù bắt đầu từ 02/12, không phải đang xảy ra); budget acc1 có từ 13/11 (không là delta); delta thật là role đọc chi phí acc1 + lưu bill 4 tài khoản. Số "101 % / 86 %" là số chốt tháng 11. |
| Cấu hình ECS/RDS… | 3,5 | 3,5 | Giữ. Alarm FreeableMemory nay đã live (apply 04:37Z). Nếu sau tuần này còn đợt < 100 MiB thì hạ 3. |
| Các mục còn lại | — | giữ | Terraform & drift 4 (5 run đỏ trong 3 đêm, sửa 1-2 ngày; acc1-bedrock không được ghi ở mục "roots not here"); Mô hình tài khoản 3; Môi trường 3; DR 3. |

Bổ sung bỏ sót: CloudTrail ghi hai bản trong tháng 12 (≈ 4-12 USD thêm) và GuardDuty dự kiến bật lại cùng bước
Organizations là dịch vụ trả phí mới, phải nêu giá và hỏi trước. Rủi ro SCP (vùng cho phép, role CI) khi vào OU
Transitional chưa được đánh giá. Hành động R18 cũ (hẹn giờ tắt admin/web Dev, gom secret) cần ghi là "bỏ theo chủ trương
ổn định S284" thay vì để trống. Drift cron chạy trễ 8-12 giờ, có thể trùng apply ban ngày.

### 3.5 Giao hàng & vận hành: 3,7 → 3,5

Skeptic Giao hàng chỉ đến được một phần; critic áp Q1/Q3 và các bác bỏ đã có:

| Mục con | Lane | Critic | Lý do |
|---|---:|---:|---|
| CI pipeline và kiểm soát merge | 4 | **3,5** | Q3: AA-Website (repo public, push `main` = deploy site công khai) 0 ruleset, không protection, không pre-push — cùng sự thật đã hạ Bảo mật. `enforce_admins=false` mọi repo. |
| Deploy an toàn | 4,5 | **4** | Q1: auto-rollback ở **7** workflow (không phải 8; TP Lambdas không có), drill thật một lần (S297); visual đỏ trên `main` không mở issue. Mức 4 vững, 4,5 cần nhịp drill và phủ Lambda. |
| Guard mã hoá bài học | 4 | **3,5** | Q3: cùng sự thật Quy trình đã chấm ("Guard: none" 67 → 162, lessons +41 %). |
| Các mục còn lại | — | giữ | DORA 4 (đo thật; cron "hourly" thực tế ~3 lần/ngày); Test 3,5 (#1759 **đã merge** 04:37Z, chỉ còn guard meta cho singleton; nightly xanh **14 run / 13 ngày**, không phải 15 đêm); Observability 3,5 (38 alarm hiện tại; topic page 0 người nhận; copy-age ALARM 3 ngày); Vận hành 3; Release 3. |

Sửa sự thật: lỗi release-please Booking **không** do `create-github-app-token` v3.4.0 — Partner/TP/CIS chạy v3.4.0 từ
24-29/11 và vẫn tạo release 30/11. Lỗi chỉ ở Booking; điểm đáng ngờ là merge queue squash #354 (release 0.19.0) và #358
cùng một lô nên release-please không chạy trên commit release. Bỏ câu "3 repo còn lại có thể hỏng".

### 3.6 Sản phẩm & tri thức: 3,1 (giữ)

Không có skeptic. Critic chỉ kiểm nhất quán: "Backlog và WIP" 2,5 = Quy trình "Lập kế hoạch và WIP" 2,5; "Bus factor"
1,5 ở cả hai; "Vận hành agent" 4 = "Năng lực thực thi" 4. "Chất lượng tài liệu" 3,5 hợp lý vì lint + docs audit là
toàn cục, còn tài liệu AI riêng (chấm 3 ở AI) vẫn lệch — hai điểm không mâu thuẫn. Lưu ý: CONTEXT CIS ghi 135 dòng ở
đây, 139 ở Dữ liệu (khác commit đo); CONTEXT TripPlanner 1.461 dòng cũng chưa tách.

### 3.7 Quy trình người + agent: 3,1 (giữ, lĩnh vực mới)

Không có skeptic. Không đổi điểm. Lưu ý chồng lấn với Bảo mật R34: allowlist 597 dòng có `terraform apply:*`,
`gh pr merge:*`, `git push *` + agent chạy role admin 12 giờ là cùng một rủi ro (xếp hạng chung ở §4, mục 13).
CLAUDE.md toàn cục chứa luật đã bị memory thay thế (`handoff.md`, nhắc dừng ECS, sửa env var bằng tay) — là ví dụ cụ thể
của "nguồn sự thật nạp sẵn mâu thuẫn".

## 4. Top 15 rủi ro (xếp theo khả năng × tác động, 1-5 mỗi trục)

| # | Rủi ro (gộp liên lĩnh vực) | K×T | Owner | Hành động chính |
|---|---|---:|---|---|
| 1 | **Pilot không có hàng để bán, không có ngày**: 3/892 tour bán được, cổng go-live 1/20, GL-18/GL-19 chưa đặt, bộ tour gia-D8 chờ từ S297 | 5×4=20 | business owner | Buổi 30 phút chốt 2-3 thị trường + 30-50 tour + pilot data date; GL-09 đo hằng tuần trong PR-20 |
| 2 | **Bus factor 1 + hàng chờ người**: 1 người giữ mọi quyền, WIP thật 21 (15 In Review), 18 phiên/15 ngày tới 23:30, register `template`, run-without-agent UNTESTED | 4×5=20 | tech lead + business owner | WIP tính cả In Review (≤ 6 chờ người); một trang duyệt tuần; chạy checklist người giữ quyền thứ hai + drill runbook-only |
| 3 | **RDS dùng chung sát trần bộ nhớ**: FreeableMemory 67 MiB lúc 02:00Z hôm nay; `v_tour_place` của pool cis-tenant ~22 % thời gian DB; browse TP 101 throttle, đỉnh CPU 77-88 % | 4×4=16 | engineer on duty (agent) | Alarm đã live (#1099); tìm tải 02:00Z; hành động riêng cho câu lệnh CIS tenant + D3/D4; trigger t4g.medium (~+30 USD/tháng) nếu 3 ngày/tuần dưới 200 MiB |
| 4 | **"Đo mà không xử lý" mang tính hệ thống**: alarm copy-age ALARM 3 ngày, drift không bao giờ sạch, 22 PR dump merge khi còn vi phạm RLS, reconcile ok khi lệch 1.924 %, 1.309 High Prowler chưa triage, visual/release-please đỏ không issue | 5×3=15 | tech lead (luật) + agent | `guard_runs.py`/khối đầu phiên báo RED khi: alarm ALARM > 24 h, workflow main đỏ > 12 h, merged-chưa-apply, drift tăng, vi phạm RLS > 0. 0 USD |
| 5 | **Chuyển acc2 vào org công ty 02/12**: SCP/OU có thể chặn CI apply, Lambda snapshot-expiry, snapshot DB Migrate, Cohere Embed (Marketplace), Guardrail, Nova Lite; budget/anomaly reset; role reseller AdministratorAccess | 3×4=12 (khẩn, ngày mai) | tech lead + agent | Gói kiểm sau chuyển 03/12: probe mọi connection + 1 embed + 1 Guardrail (< 0,01 USD), plan Terraform, 1 snapshot thử, Lambda expiry, gỡ role reseller, addendum SEC-05 |
| 6 | **AI tập trung nhà cung cấp**: TripPlanner chỉ chạy trên acc3 (đang chặn 7 model), CRM chỉ acc1 cá nhân, OC-024 quá hạn, chưa có kế hoạch thoát acc1, không thấy số dư credit Anthropic | 3×4=12 | tech lead | Trang 1 trang "thoát acc1 / acc1 vào org"; cho TP hop acc1 (như CRM AA-1138) hoặc ghi rủi ro chấp nhận; đưa TP/CRM vào drill |
| 7 | **Danh tính staff/khách yếu trước pilot**: 1 người hoạt động có TOTP, PASSWORD là yếu tố đầu, 11 danh tính E2E enabled, pool external còn sign-up + 1 Gmail cá nhân | 3×4=12 | business owner (TOTP) + agent | Bật MFA admin CIS/Booking + apply Infra #935; GL-23 (MFA) + GL-24 (fence E2E); gỡ client/self sign-up pool external sau DRY RUN |
| 8 | **Chi phí mù và vách tài trợ**: 92 % chi AI không đối soát, tháng 11 ≈ 273,6 USD (+28 %), Lift hết 31/12, CloudTrail hai bản tháng 12, GuardDuty sắp bật lại | 4×3=12 | tech lead | Sửa D6 + khoá admin chỉ đọc Anthropic/OpenAI; kịch bản "không tài trợ" trong C8 tháng 12; nêu giá GuardDuty trước khi bật |
| 9 | **Chất lượng nội dung tenant**: 1/12 bài có hứa hẹn không nguồn, lỗi dữ kiện atom lặp, cổng advisory, eval-regression đo pipeline cũ | 3×4=12 | agent (duyệt: tech lead) | Hoàn tất AA-1169 (b); golden subset hằng tuần nhắm s1_generate/T2/T9 (≈ 4 USD/tháng); giữ người duyệt ở pilot |
| 10 | **Nguồn sự thật lệch**: ai-gateway.md, ADR 0009 (0 nhắc acc1), Register LLM01/LLM02, docs/README, llms.txt (thiếu Partner/Website), runbook OC-025 ghi 01/12 thay vì 02/12, job-kinds.md, Dead Table Registry | 4×3=12 | agent | Một root PR tài liệu + thêm cụm từ vào lint retired-phrases; PR đổi route control bắt buộc chạm ai-gateway.md |
| 11 | **Quá tải tri thức/ngữ cảnh agent**: lessons 243 KB (162 "Guard: none"), 127 memory rule có mâu thuẫn, CONTEXT Partner 470 KB, CLAUDE.md toàn cục lỗi thời | 4×3=12 | tech lead + agent | Tách lessons theo vùng + bơm theo lane; dọn memory/CLAUDE.md; tách CONTEXT Booking/Partner/TP |
| 12 | **Cam kết xoá 30 ngày vỡ ở bản sao**: snapshot 296 (180 ngày) vs CRM-14; log PostgreSQL 365 ngày có thể chứa `Failing row contains (...)`; TP outbox redact + sàn CRM dry-run (GL-20) | 5×2=10 (tăng khi có PII thật) | tech lead (quyết luật) | Điều hoà ADR 0007/DM-9.2 với CRM-14 (archive bảng drop sang S3 thay vì snapshot); đếm log DETAIL; thêm đường log vào saga xoá |
| 13 | **Agent có quyền rộng**: role admin 12 h + allowlist 597 dòng có apply/merge/push, đọc nội dung không tin cậy (OWASP LLM01/LLM06) | 2×5=10 | tech lead | Dọn allowlist + test CI chặn mẫu nguy hiểm; role agent hẹp mặc định trước GL-02 (31/12) |
| 14 | **Repo/env không rào**: AA-Website deploy site công khai không ruleset/CodeQL; project-template chưa CodeQL; env `staging` Infra không branch policy | 3×3=9 | agent | Ruleset + required checks + pre-push cho Website; thêm vào apps.json/guard_runs/ci_hygiene; xoá env staging hoặc thêm policy. 0 USD |
| 15 | **Lịch lặp không đáng tin**: cron GitHub trễ/thiếu (delivery ~3 lần/ngày, Prowler 29/11 không chạy, ZAP chưa từng chạy theo lịch, drift trễ 8-12 h); failover drill + red-team không có dòng lịch | 4×2=8 | agent | Khối đầu phiên báo "lượt cuối > N ngày"; thêm 3 dòng recurring vào calendar.yaml; kích collector bằng `workflow_run` |

Ngoài top 15 (theo dõi): DR một vùng, single-AZ (1×5); Booking release-please (thấp); Actions cache chạm 10 GB.

## 5. Việc làm ngay (Now, 01/12-14/12), gộp từ các lĩnh vực, đều 0 USD trừ khi ghi

1. 02-03/12: gói kiểm sau chuyển org (rủi ro 5). < 0,01 USD.
2. Một quyết định cho snapshot 296 + luật trần 30 ngày cho snapshot destructive khi DB có dữ liệu CRM (rủi ro 12).
3. Khối đầu phiên báo RED cho alarm ALARM > 24 h, main đỏ > 12 h, merged-chưa-apply, drift tăng, RLS > 0 (rủi ro 4);
   kèm sửa replay tp-021, luật keep partition CRM, allowlist `v_place_addons` (hoặc sinh allowlist rule g từ owners.yaml).
4. Tìm tải RDS lúc 02:00Z; hành động cho `v_tour_place` (cis-tenant) và D3/D4 (rủi ro 3).
5. Business owner chốt thị trường + pilot data date; cài TOTP để bật MFA admin (rủi ro 1, 7).
6. WIP tính In Review + trang duyệt tuần (rủi ro 2).
7. AA-Website ruleset; release-please Booking tag v0.19.0 (rủi ro 14).
8. Root PR tài liệu AI/ops + lint (rủi ro 10).

## 6. Những gì vẫn chưa kiểm

- **Không có skeptic** cho Sản phẩm & tri thức và Quy trình người + agent; skeptic Giao hàng chỉ một phần. Điểm hai
  lĩnh vực đầu chưa được thẩm định độc lập.
- DB live (không ECS exec): retention Booking/CRM/TP, `retention_llm_cassette`, route control và setting prompt fence /
  fact guard hôm nay, `shared.llm_cost_reconcile`, công tắc MFA admin và pilot fence từng app.
- Tài khoản ngoài acc2 (acc1, acc3, acc4): budget, SCP, Identity Center, Billing Transfer phía payer; acc1 có thật sự
  hard stop ở trần hay không (ADR 0001a Note S279 vs AA-1126).
- Lambda snapshot-expiry có xoá được 6 snapshot không tag (08-11/11) đúng hạn 08-11/12 không; chi tiết 1.309 High
  Prowler; log PostgreSQL có PII trong `DETAIL` không (truy vấn đếm bị timeout).
- Nguồn tải lúc 02:00Z ngày 01/12 trên RDS và nguồn burst Lambda browse TP.
- Sentry, giá trị SLO/burn live, tần suất `--no-verify` và override cổng; rollback TP Lambdas.
- Isolation probe đỏ 29/11 có các cell SCRIPT RuntimeError (pins, tp_pins_served…) — chưa xác minh cùng nguyên nhân.
- Điều khoản dữ liệu Anthropic/OpenAI, ngày áp dụng Art. 50(2) theo văn bản gốc, số dư credit Anthropic.
- Kết quả cuối ngày của lane l1169 và CIS #1755; số tháng 11 chốt (Cost Explorer còn sửa ~48 giờ, đọc lại sau 03/12).
