---
id: OPS-08-s300-ecosystem-audit
title: Audit hệ sinh thái tháng 12/2026 (S300)
description: "December 2026 ecosystem audit against the S282 baseline: overall 3.3/5 (+0.1), seven areas, status of every S282 risk and plan item, top 15 risks, Now/Next/Later plan and proposed issues."
type: report
status: draft
owner: nghiep
audience: [cto, engineer, devops, owner, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 30
related: [OPS-08, OPS-08-s300-capacity-review-2026-11, docs/audits/2026-11-16-S282-session/ecosystem-audit/README.md, AA-1109, AA-1117, AA-1110, AA-1004]
---

# Audit hệ sinh thái tháng 12/2026 (S300)

Ngày 01/12/2026 · Môi trường Dev · Viết cho tech lead. Ngày đầu Billing Transfer sang tài khoản quản lý của công ty
(00:00 UTC); tài khoản hạ tầng vào org công ty ngày 02/12. Chưa có prod, chưa có tenant trả tiền, mô hình chỉ B2B
(ADR 0019). Nhóm: tech lead + agent AI.

Đọc song song với [audit S282 ngày 16/11](../2026-11-16-S282-session/ecosystem-audit/README.md) (AA-1109, chung 3,2/5).
Thang giữ nguyên: 1 ad hoc, 2 lặp lại được, 3 được định nghĩa, 4 được đo, 5 được tối ưu. Chuẩn công khai giữ nguyên
(liệt kê ở §8). Chi tiết từng lĩnh vực: [`areas/`](areas/); thẩm định chéo: [`critic.md`](critic.md).

## 1. Tóm tắt điều hành

- Điểm chung **3,3 / 5** (16/11: 3,2; **+0,1**). Tính 7 lĩnh vực: 22,9 / 7 = 3,27. Tính 6 lĩnh vực so sánh được với
  S282 (gộp Sản phẩm + Quy trình như cách chấm cũ): 3,3. Các lane tự chấm 3,4; critic hạ lại theo 4 quy tắc chung (§2).
- **Hệ thống thêm nhiều kiểm soát trong 15 ngày** (cổng go-live có CI, auto-rollback sau deploy, đo DORA theo app, scrub
  PII trong gateway, retention được duyệt gần hết, red-team AI lần đầu, lịch vận hành một nguồn, sổ secret v2) **nhưng
  điểm chỉ nhích 0,1**: phần lớn kiểm soát mới đang ở dạng "đo mà chưa xử lý" hoặc "chạy một lần", và nút thắt con người
  không đổi.
- **"Đo mà không xử lý" thành kiểu lỗi chung**: alarm snapshot copy-age ở ALARM 3 ngày, drift schema "open" không bao giờ
  sạch, 22 PR schema dump merge khi guard RLS còn vi phạm, job đối chiếu chi phí AI báo `ok` khi lệch 1.924 %, 1.309
  finding High của Prowler chưa triage, release-please Booking đỏ không có issue.
- **Pilot thiếu hàng hơn thiếu code**: 3/892 tour bán được, cổng go-live 1/20 dòng đạt, ngày go-live (GL-18) và ngày
  dữ liệu pilot (GL-19) chưa đặt, chưa có thị trường hay đại lý pilot.
- **Bus factor vẫn 1, và thêm hàng chờ người**: WIP thật 21 (6 In Progress + 15 In Review; trần 8 chỉ đếm In Progress),
  18 phiên trong 15 ngày, phiên từ 03:00 tới 23:30; mọi dòng access register còn `template`; chỉ 1 người đang hoạt động
  có TOTP ở pool staff.
- **RDS dùng chung là chỉ số gần trần nhất**: FreeableMemory xuống 67 MiB lúc 02:00Z hôm nay; view `catalog.v_tour_place`
  của pool cis-tenant chiếm ~22 % thời gian DB; Lambda browse TripPlanner bị throttle 101 lần. Alarm bộ nhớ đã live từ
  04:37Z (Infra #1099).
- **Nhà cung cấp AI còn tập trung**: CIS có ba miền lỗi đã diễn tập, nhưng TripPlanner chỉ chạy trên acc3 (đang bị chặn 7
  model), CRM chỉ trên acc1 (tài khoản cá nhân); chưa có kế hoạch thoát acc1; 92 % chi AI (Anthropic + OpenAI API) chưa
  đối soát được với hoá đơn. Tháng 11 acc2 ≈ 273,6 USD (+28 %), Lift hết hạn 31/12.

**Ba việc quan trọng nhất (2 tuần tới):**

1. **Business owner chốt pilot** trong một buổi 30 phút: 2-3 thị trường, 30-50 tour có nhà cung cấp, đặt GL-19 (pilot
   data date); cùng buổi cài TOTP để bật MFA admin CIS + Booking. 0 USD. Không có hai thứ này thì cổng go-live không thể
   đỏ đúng lúc và mọi việc khác không có hạn.
2. **Gói kiểm sau khi chuyển org (02-03/12)**: probe mọi connection LLM + 1 embed + 1 Guardrail, Terraform plan, 1 snapshot
   thử, Lambda snapshot-expiry, budget/anomaly, gỡ role của reseller có AdministratorAccess, addendum rà quyền SEC-05.
   < 0,01 USD.
3. **Biến "đo" thành "xử lý"**: khối đầu phiên báo RED khi alarm ALARM > 24 giờ, workflow `main` đỏ > 12 giờ, merge mà
   chưa apply, drift tăng, vi phạm RLS > 0, lịch chạy trễ; đồng thời xử lý các đốm đỏ đang có (snapshot giữ quá 30 ngày,
   bộ nhớ RDS và `v_tour_place`, job đối chiếu chi phí). 0 USD.

## 2. Bảng điểm

### 2.1 Tổng hợp

| Lĩnh vực | 16/11 | Lane báo | 12/2026 (sau critic) | Δ |
|---|---:|---:|---:|---:|
| Kiến trúc & dữ liệu | 3,5 | 3,6 | **3,5** | 0 |
| AI & LLMOps | 3,4 | 3,6 | **3,3** | −0,1 (8 mục so sánh được: 3,4, đi ngang) |
| Bảo mật & tuân thủ | 3,1 | 3,3 | **3,2** | +0,1 |
| Hạ tầng & FinOps | 3,3 | 3,4 | **3,2** | −0,1 (9 mục so sánh được: 3,3, đi ngang) |
| Giao hàng & vận hành | 3,2 | 3,7 | **3,5** | +0,3 |
| Sản phẩm & tri thức | 3,0 | 3,1 | **3,1** | +0,1 |
| Quy trình người + agent (mới) | (≈3,3 quy suy) | 3,1 | **3,1** | n/a |
| **Chung** | **3,2** | 3,4 | **3,3** | **+0,1** |

Cách tính: mỗi lĩnh vực = trung bình mọi mục con (kể cả mục mới), làm tròn 1 chữ số; chung = trung bình 7 lĩnh vực.
Lĩnh vực có mục mới (AI, Bảo mật, Hạ tầng, Sản phẩm) có thể "giảm" chỉ vì mục mới thấp; cột Δ ghi thêm số so sánh được.

**Quy tắc chấm thống nhất (critic áp cho mọi lĩnh vực):**

| # | Quy tắc | Áp vào |
|---|---|---|
| Q1 | Chạy một lần, chưa có nhịp lặp có lịch thì không lên bậc 4+. | Red-team AI 3,5 → 3; Deploy an toàn 4,5 → 4; AI gateway giữ 4 |
| Q2 | Đo mà không xử lý thì trần 3,5. | Sizing RDS 4 → 3,5; Cost ledger AI 4 → 3,5; Đối soát ledger 3 → 2,5; Schema ref 3,5; Phát hiện bảo mật 3,5 |
| Q3 | Cùng một sự thật thì mọi lĩnh vực chấm cùng hướng. | AA-Website không rào: CI 4 → 3,5 và Chuỗi cung ứng 4 → 3,5; sổ bài học phình: Guard bài học 4 → 3,5 cùng "Công cụ và guard" |
| Q4 | Chỉ tính tiến bộ sau mốc 16/11. | Mạng 3,5 → 3 (S3 endpoint 01/11); budget acc1 (13/11) không là delta |

### 2.2 Kiến trúc, ranh giới, nền tảng dữ liệu, mở rộng và độ tin cậy: 3,5/5 (16/11: 3,5)

Chuẩn: AWS Well-Architected (REL, PERF, COST); DAMA-DMBOK; Evolutionary Database Design (Parallel Change); data
standards DM-1..DM-11, C1..C8. Chi tiết: [areas/architecture-data.md](areas/architecture-data.md).

Đứng yên về tổng: retention tiến mạnh về chính sách (67/137 dòng "proposed" còn 11/183) nhưng xoá thật mới chứng minh
ở 2/6 kind; đổi lại, các gate dữ liệu đo rất đều mà không ai xử lý (drift, RLS, alarm copy-age) và bộ nhớ RDS xấu đi.
Tốc độ thay đổi chậm lại: 121-125 file migration / 15 ngày (trước 322 / 30 ngày), DB 2,2 → 2,4 GB.

| Mục con | 16/11 | 12/2026 | Δ | Chuẩn | Hiện trạng và lý do | Bằng chứng |
|---|---:|---:|---:|---|---|---|
| Quyền sở hữu app/schema và ranh giới DB | 4 | 4 | 0 | DAMA Governance; WA REL03 | Owner NOLOGIN + runtime role giữ nguyên; thêm schema `compliance`; probe cô lập 155/156 xanh từ 16/11. Lưu ý: guard rule g chỉ chạy ở CI CIS; owners.yaml và allowlist rule g là hai registry đồng bộ tay; `booking.v_place_addons` đã đăng ký trong owners.yaml (Infra #983) nhưng thiếu dòng allowlist. | `gh run list db-isolation-probe.yml` (1 đỏ: run 46325463452, file rules chưa có trên main); `infra/AA-CIS-Infra/db/owners.yaml` |
| Contract giữa các app và coupling | 3 | 3 | 0 | WA REL03/REL05; ADR 0001/0002/0019 | contract-copy-guard 15/15 xanh, 20 commit contract. CIS vẫn là hub; thêm cạnh Booking → TripPlanner qua view (contract `supply.place_addons.v1`). Chưa có degraded mode được kiểm. | `apps/AA-Booking/migrations/068_addon_offers.sql:354`; `docs/contracts/` |
| ADR và nguồn sự thật kiến trúc | 3 | 3,5 | +0,5 | Nygard ADR; ISO/IEC/IEEE 42010 | CONTEXT CIS 5.194 → 139 dòng + 13 trang `docs/context/` (CIS #1672); ADR 0006c Accepted. Còn: 0011a vẫn Proposed; thân ADR 0009 d5/d14 vẫn tả acc3 là đường đầu; `job-kinds.md` thiếu 4 kind retention mới; CONTEXT CIS còn chữ "B2C". | `docs/adr/0011a-*.md` Status; `docs/ops/job-kinds.md` (25/11) |
| Migration expand/contract và pipeline | 4 | 4 | 0 | Parallel Change; DORA CFR | Migration Apply 167 success / 0 failure từ 16/11; bk-076 (bỏ B2C) qua DRY RUN + snapshot. 27/33 failure DB Migrate là dispatch lặp không chẩn đoán; replay hỏng thêm tp-034. | `gh run list migration-apply.yml`, `db-migrate.yml`; `/health/ready` CIS schema 509 |
| Schema reference và drift | 4 | 3,5 | −0,5 | DAMA Metadata; DM-3.1 | Sinh rất đều (~60 lần từ 17/11). Nhưng (Q2) drift "open" 14 → 17 (15/17 do replay tp-021 lỗi quyền harness, 1 partition CRM, 1 CHECK bk-076 có timestamp): verdict không bao giờ sạch nên thay đổi tay thật sẽ chìm; 22 PR dump merge khi còn vi phạm RLS từ 23/11. | `docs/architecture/db-schema-reference.md` dòng 12, 19149-19155 (Verified 30/11) |
| Retention DM-7.1 và archive | 2,5 | 3 | +0,5 | DAMA Lifecycle; GDPR 5(1)(e) | Chính sách duyệt ~94 % dòng (v1.15, root #847) + CI kiểm mọi owner (Infra #911). Xoá thật chỉ chứng minh ở 2/6 kind CIS live (4 kind live có 0 ứng viên); đường PII (TP outbox redact, sàn CRM) vẫn dry-run; Booking/CRM/TP chưa kiểm live; bản sao giữ quá 30 ngày. Cổng đúng là **GL-20**. | `docs/architecture/data-standards/02-data-management.md` §7; `docs/audits/2026-12-01-S300-session/hand-steps/`; checklist GL-20 |
| Chất lượng dữ liệu và RLS | 3,5 | 3,5 | 0 | ASVS L2 V4/V8; DAMA DQ | RLS 325 → 329 policy; allowlist stale 20 → 0 có guard; 1 vi phạm rule g mới; Freshness Probe 15/15 xanh. | `db-schema-reference.md` §RLS catalogue guard; `db-freshness-probe.yml` |
| Sizing RDS, review query C4.3, capacity C8 | 4 | 3,5 | −0,5 | WA PERF + COST; C1.2/C2.2/C4.3/C8 | C4.3 đủ W46-W49, C8 tháng 11 có quyết định D1-D7. Nhưng (Q2) trigger read model catalog bật từ S255 chưa xử lý; `v_tour_place` (pool cis-tenant, không phải TripPlanner) ~22 % thời gian DB; FreeableMemory 67 MiB lúc 02:00Z 01/12; SLI browse trượt lần đầu ở W49. | `docs/audits/2026-12-01-S300-capacity-review/README.md` §2.1-2.8; Terraform Apply run 46577064524 (alarm, 04:37Z) |
| Job runner và deploy an toàn | 3,5 | 3,5 | 0 | WA REL05/REL08; ADR 0003a | Bảng job rảnh đầu phiên; guard job/wave giữ. Load test chỉ CRM (GL-12 mở); không còn metric tuổi hàng đợi. | capacity review §2.6; checklist GL-12 |
| Backup, PITR, diễn tập khôi phục | 3 | 3 | 0 | WA REL09/REL13; C7.2b | Single-AZ, PITR 14 ngày, 0 backup plan, 0 bản sao us-west-2; PITR drill lần cuối 24/10; Booking per-partner restore chưa có (GL-11); alarm copy-age ALARM từ 28/11. | `describe-db-instances`; `backup list-backup-plans` = []; `docs/ops/drills/README.md` |

### 2.3 AI platform và LLMOps: 3,3/5 (16/11: 3,4)

Chuẩn: AWS WA Generative AI Lens (+ REL10/REL12, COST); NIST AI RMF 1.0; OWASP LLM Top 10 2025; EU AI Act Art. 50;
FinOps Framework. Chi tiết: [areas/ai-llmops.md](areas/ai-llmops.md).

Tiến rõ ở kiểm soát (decision 10 Accepted, scrub PII fail closed trong gateway, trần theo app × connection, drill
failover lần đầu, red-team ba app, dấu Art. 50(2) live). Không lên điểm vì đo lường liên tục lùi (đối chiếu chi phí sai,
eval đo pipeline cũ) và rủi ro nhà cung cấp nằm ở TripPlanner/CRM, ngoài drill.

| Mục con | 16/11 | 12/2026 | Δ | Chuẩn | Hiện trạng và lý do | Bằng chứng |
|---|---:|---:|---:|---|---|---|
| AI gateway: routing, fallback, route control | 4 | 4 | 0 | WA GenAI + REL10/REL12; ADR 0009 d5/d7 | Drill failover live pass ở cả họ Claude và GPT, khôi phục y nguyên, 0,000358 USD. Route control v11 không đổi ngoài quy trình. Q1: chạy một lần, không lịch, chỉ CIS; là probe đổi hop, không phải route-trace 3 tour sau 01/12 như S282 yêu cầu. | `docs/audits/2026-11-29-S298-llm-failover-drill/run.txt`; `docs/ops/drills/llm-failover-drill.md:19-35` |
| Cost ledger, phân bổ và trần chi | 4 | 3,5 | −0,5 | FinOps; WA COST; ADR 0009 d6/d8 | Tiến: trần app × connection (CIS 451-453, crm-077), profile trần + cầu dao bất thường (AA-1126), sửa đếm đôi (CIS #1614), AA-1143. Lùi (Q2): `llm_cost_reconcile` báo `ok` khi lệch 1.924 %, acc1 `no_data` 20 ngày, 92 % chi AI không đối chiếu. | capacity review S300 dòng 272-294; CIS `services/llm_cost/reconcile.py:119-120` |
| Cổng chất lượng, eval, hiệu chuẩn | 3 | 3 | 0 | NIST AI RMF MEASURE 2.x; ADR 0020 | Time-box hiệu chuẩn xong (AA-1048 v7 ghim, no_go thiếu 1 claim); AA-1169 yield 0,083 → 0,417; panel 1/12 bài có hứa hẹn không nguồn. Mọi lý do chấm 3 của S282 còn: cổng advisory, kappa 0,562/13 cặp, eval-regression lần cuối 01/08 và chỉ có pipeline `s1_old` (writer Haiku), không đo writer đang chạy. | `docs/audits/2026-12-01-S300-session/aa1169-panel/README.md`; CIS `eval-regression.yml:1-6` |
| Quản lý prompt và version | 3,5 | 3,5 | 0 | NIST AI RMF MANAGE 2; OWASP LLM03 | Cơ chế giữ (sha256, PATCH route không eval run id → 422). prompt-register `last_reviewed` 31/10 đã quá hạn rà. | CIS `docs/llm/prompt-register.md` |
| Rủi ro nhà cung cấp và miền lỗi | 2,5 | 2,5 | 0 | WA REL10; NIST AI RMF GOVERN 6 | Ba miền lỗi chỉ chứng minh cho CIS và Claude 4.x. TripPlanner chỉ có một miền (acc3, đang chặn 7 model, ngoài route control và drill); CRM chỉ acc1 cá nhân. Chưa có kế hoạch thoát acc1; OC-024 quá hạn 30/11; số dư credit Anthropic không đọc được. | `docs/audits/2026-12-01-S300-session/oc025-after/`; ADR 0001a Notes S278-S299; `docs/ops/calendar.yaml` OC-024/029 |
| Lọc PII và data scope trước AI | 3 | 3,5 | +0,5 | OWASP LLM02; ASVS L2 V8; DM-6.4 | d10 Accepted 17/11; scrub gateway CIS fail closed cho 14 stage `free_text` (rộng hơn e-mail/phone: JWT, thẻ, CCCD, hộ chiếu, OTP); TP chat fail closed (TP #310). Hở thật: tên và địa chỉ tự do. `tp_compose` không mang chữ tự do của khách; Register LLM01/LLM02 lệch thực tế. | `docs/adr/0009-*.md:3-9`; AA-1113 export; `docs/architecture/ai-use-register.md:374-375` |
| AI register và notice (Art. 50) | 4 | 4 | 0 | EU AI Act Art. 50; NIST AI RMF GOVERN 1/MAP 1 | AA-1168 Done: dấu máy đọc được kiểm live trên WordPress, Facebook, export; Register v1.18. Ngày Art. 50(2) vẫn theo nguồn thứ cấp (OC-050). | `docs/architecture/ai-use-register.md:4,15` |
| Observability và độ mới tài liệu AI | 3 | 3 | 0 | WA OPS 8; ITIL-lite | Tốt lên: `tools/llm/gateway_status.py`, playbook llm-access-denied sửa 29/11, đẩy SEV1/2. Không sửa: `ai-gateway.md` (05/11) vẫn vẽ acc3 là tài khoản chat chính và "failover drill: Not scheduled"; `llm-routes.md` 09/11; ADR 0009 d14 0 nhắc acc1. Phụ lục DPA 3 v0.7 lại đúng → tài liệu pháp lý đi trước kiến trúc. | `docs/architecture/ai-gateway.md` dòng 80, 85, 331; `docs/generated/llm-routes.md` |
| **Mới:** Red-team và kiểm soát đầu ra (LLM01/LLM05) | — | 3 | mới | OWASP LLM Top 10 2025 | Red-team lần đầu ở 3 app qua gateway, có trần (CIS 12/1/3 chưa chạy, 0,39 USD; TP 13/1; CRM 12/12, 0,0035 USD); sanitizer HTML trước publish, fact instruction guard. Q1: chạy một lần, không dòng lịch, prompt fence tắt (không đo được lợi). | `docs/sessions/2026-11-25-S294-*.md`; AA-1167, AA-1172 exports |

Trung bình 9 mục = 30 / 9 = 3,33 → **3,3**; 8 mục so sánh được = 27 / 8 = 3,4.

### 2.4 Bảo mật, danh tính và tuân thủ: 3,2/5 (16/11: 3,1)

Chuẩn: OWASP ASVS 4.0.3/5.0 L2 + Top 10; CIS AWS Foundations v3; NIST CSF 2.0; NIST SP 800-61r3; ISO/IEC 27001:2022 và
42001 mức "lite"; PDPL (Luật 91/2025) + NĐ 356/2025. Chi tiết: [areas/security-compliance.md](areas/security-compliance.md).

Nhiều việc kỹ thuật thật, đa số 0 USD (sổ secret v2, master RDS tự xoay, xoay 7 client secret, khoá state, Prowler
hằng tuần, bằng chứng Object Lock, ZAP, CodeQL 6 repo, rà quyền lần 2). Rủi ro gốc về con người và quản trị gần như
đứng yên: staff một yếu tố, ISMS chưa ký, pháp lý draft, chưa tabletop, chưa người giữ quyền thứ hai.

| Mục con | 16/11 | 12/2026 | Δ | Chuẩn | Hiện trạng và lý do | Bằng chứng |
|---|---:|---:|---:|---|---|---|
| Danh tính staff, phiên và MFA | 2 | 2,5 | +0,5 | ASVS L2 V2; CIS AWS MFA; ADR 0006/0006c | ADR 0006c Accepted (amends 0006 d4); công tắc MFA admin ở 3 staff API, CRM đã bắt buộc. Thực tế CIS/Booking vẫn một yếu tố: pool `MFA=OPTIONAL`, PASSWORD là yếu tố đầu (tier ESSENTIALS), chỉ 1 người đang hoạt động có TOTP (2/15 kể cả user disabled); Infra #935 mở từ 19/11. Không có dòng MFA trong cổng go-live. | live 01/12 `get-user-pool-mfa-config`; `gh pr view 935`; `grep -i mfa docs/ops/go-live/checklist.yaml` = 0 |
| Danh tính tenant / partner / M2M | 4 | 3,5 | −0,5 | ASVS L2 V2/V3; ADR 0006b | Pool partner MFA ON, mật khẩu siết (Infra #1041). Nhưng pool external vẫn live: 2 client, self sign-up bật trong tfvars, MFA OFF, 10 user enabled gồm 1 địa chỉ Gmail cá nhân; CONTEXT TripPlanner ghi client đã bỏ. ASVS L1 Partner V6: 6 pass / 6 fail. | live `describe-user-pool` 4 pool; `docs/implementation-notes/AA-1166.md` |
| Phân quyền và cô lập tenant | 4 | 4 | 0 | OWASP A01 / ASVS V4; DM-8.4 | Probe cô lập xanh tới 01/12 02:04Z; vai trò tuỳ chỉnh (AA-1155) kiểm 13 thao tác bị từ chối; ASVS V8 4/0 Partner + TripPlanner. | Infra runs 46558339201, 46447937243 |
| Quản lý và xoay secret | 3 | 3,5 | +0,5 | WA SEC02/SEC08; DM-8.6/8.9 | Sổ secret v2 + kiểm xoay hằng tuần (root #1061); xoay thật master RDS (RDS-managed, 180 ngày), 7 client Cognito, khoá TripPlanner, key CI bot, key IAM user. Trừ: crm-keys + key-ceremony `untested`; runbook secret-rotation `last_tested` 18/10 dù xoay 27-28/11; 1/56 secret tự xoay; 2 issue RED; 18/56 thiếu tag. | `docs/security/secrets-register.md`; `gh issue list --label secret-rotation` |
| Bảo vệ PII và mã hoá | 3 | 3,5 | +0,5 | ASVS L2 V6/V8; PDPL + NĐ 356 | Phạm vi PII thu nhỏ (bảng B2C Booking xoá, bk-076); TP chat fail closed; 4 CMK có rotation; EBS mặc định mã hoá; S3 BPA 4/4. Khớp lĩnh vực Dữ liệu và AI: retention phần lớn được duyệt, scrub gateway live; công tắc xoá/crypto-shred pilot vẫn tắt (GL-20). | live `kms get-key-rotation-status`; checklist GL-20 |
| An toàn repo public và chuỗi cung ứng | 3,5 | 3,5 | 0 | OWASP A06/A08; OpenSSF Scorecard; ADR 0021 | CodeQL `configured` 6 repo; 0 Dependabot / 0 secret alert; ruleset chặn xoá + force-push 6 repo; quét image hằng đêm; SBOM image có (syft/Trivy). Q3: AA-Website (public, có deploy) 0 ruleset, không CodeQL; 2 alert CIS (#50, #61) không có trong `vuln-exceptions.toml` (19/21 có); thiếu provenance và SBOM cho Lambda zip. | `gh api .../code-scanning/default-setup`; `docs/security/vuln-exceptions.toml` |
| Phát hiện, log và audit trail | 3 | 3,5 | +0,5 | CIS AWS v3 §3-4; WA SEC04; NIST CSF DE | Prowler hằng tuần niêm phong; kiểm AWS hằng đêm; bằng chứng compliance vào bucket Object Lock; Access Analyzer `ValidatePolicy` trong plan. GuardDuty tắt theo quyết định. Q2: 1.309 High Prowler chưa có vòng triage; lịch Prowler 29/11 không chạy. | live `guardduty list-detectors` = 0; Infra `compliance-aws.yml`, run 46434972960 |
| Rà quyền và quản trị bảo mật | 2,5 | 3 | +0,5 | ISO 27001 A.5.18; CIS Controls v8 #5-6 | Rà quyền lần 2 (17/11), F-15 xong, env `dev` có branch policy; change control xây xong (công tắc duyệt người tắt tới pilot). Trừ: bus factor 1; baseline SEC-01 lỗi thời mà GL-07 dựa vào; agent vẫn chạy role admin 12 giờ. | `docs/audits/2026-11-17-S283-access-review/README.md`; `docs/security/baseline.md` dòng 9, 40, 67-71 |
| Sẵn sàng pháp lý | 3 | 3 | 0 | PDPL; GDPR 28/33; EU AI Act 50 | Annex 2 v0.7, nghĩa vụ quyền riêng tư theo thị trường (AA-1174), GL-16 "không dữ liệu thật trước DPA". 17 file `docs/legal/`: 15 draft, 1 active, 1 superseded; Annex 3 còn 4 `[To confirm]`; chưa ngày luật sư. | `grep '^status:' docs/legal/*.md`; checklist GL-16 |
| Ứng phó sự cố và diễn tập bảo mật | 2,5 | 2,5 | 0 | NIST SP 800-61r3; ITIL-lite | Kịch bản tabletop, checklist người giữ quyền thứ hai, trang chạy không agent đã viết; red-team AI. Tabletop, thử break-glass, xoay DEK CRM, key ceremony: chưa chạy. | `docs/ops/drills/README.md` (2 dòng "to fill"); runbooks break-glass/crm-keys/key-ceremony |
| **Mới:** ISMS/AIMS-lite và cổng go-live | — | 2,5 | mới | ISO 27001/42001 lite | Gói 12 tài liệu v0.2 (kho riêng tư), ASVS 5.0 L1 lần đầu, cổng 22 dòng có CI. Chưa ký (chờ business owner từ 26/11); 1/20 dòng có proof; GL-18/19 null; trang Compliance 8/48 control đạt. | `docs/ops/go-live/checklist.yaml`; `.github/workflows/golive-gate.yml` run 46410415443 |

Trung bình 11 mục = 35 / 11 = 3,18 → **3,2**.

### 2.5 Hạ tầng và FinOps: 3,2/5 (16/11: 3,3)

Chuẩn: AWS WA (OPS05, REL09/10/13, COST01-07); CIS AWS Foundations; FinOps Framework (Inform/Optimize/Operate);
ADR 0018. Chi tiết: [areas/infra-finops.md](areas/infra-finops.md).

Đo lường tiến rõ (lịch sử chi phí giải thích từng bước nhảy, bill 4 tài khoản lưu và niêm phong, Bedrock khớp hoá đơn
trong 1 %, traffic liên AZ tìm ra nguồn), nhưng kết quả chi phí xấu đi và phần lớn cải tiến mạng/tag nằm trước mốc hoặc
là hiệu ứng đo.

| Mục con | 16/11 | 12/2026 | Δ | Chuẩn | Hiện trạng và lý do | Bằng chứng |
|---|---:|---:|---:|---|---|---|
| Độ phủ Terraform và drift | 4 | 4 | 0 | WA OPS05; ADR 0018 d5 | `allowed_account_ids` ở mọi root + test (AA-1111); state bucket khoá (AA-1182). Drift bắt đúng thay đổi ngoài Terraform 4 lần, sửa trong 1-2 ngày; 5 run đỏ trong 3 đêm; cron trễ 8-12 giờ. acc1/acc3 ngoài drift CI. | `gh run list terraform-drift.yml`; `accounts/*/versions.tf` |
| Cấu hình ECS/RDS/S3/Lambda/CloudFront/WAF | 3,5 | 3,5 | 0 | WA SEC + REL; CIS AWS | 8 service 1/1; WAF 2 ACL / 14 rule; API GW detailed metrics tắt (Infra #1096). Alarm FreeableMemory live 04:37Z. Trừ: copy-age ALARM, browse throttle, CRM web bộ nhớ max 93 %. Nếu sau tuần này còn đợt < 100 MiB thì hạ 3. | `describe-services`; `get-stage`; run 46577064524 |
| Mạng | 3 | 3 | 0 | WA REL10/COST07 | Q4: S3 gateway endpoint apply 01/11 (#579), trước mốc; AA-1195 chỉ là giải thích; #1051 là note thiết kế. NAT t4g.nano một AZ vẫn là SPOF. | S299 acc2 cost history §7; `describe-vpc-endpoints` |
| Mô hình tài khoản và Billing Transfer | 3 | 3 | 0 | AWS multi-account; ADR 0018 | Billing Transfer start đúng 01/12, runbook ngày chuyển 184 dòng có đường lui. Role quản trị org trong acc2 vẫn tắt (hoãn tới sau 03/12); OC-021, OC-024 quá hạn 30/11; acc1 nhận thêm 2 ngoại lệ (CRM invoker S285, role đọc chi phí S299); rủi ro SCP khi vào OU Transitional chưa đánh giá. | `accounts/aa365/terraform.tfvars` dòng 133-140; Infra `docs/runbooks/org-move-day-of-checklist.md` |
| Tag và phân bổ chi phí | 3 | 3 | 0 | FinOps Allocation; WA COST03 | Untagged 50 % → 15,5 % chủ yếu là hiệu ứng đo (tag App chỉ tính từ 15/10); untagged + shared chưa showback ≈ 54 %. 5 tag bật ở acc4. | S299 §5 |
| Ngân sách và cảnh báo | 4 | 4 | 0 | WA COST02/03; FinOps Anomaly | Giữ, đổi lý do: anomaly monitor acc2 vẫn chạy lúc 04:06Z (khoảng mù bắt đầu từ 02/12); delta thật là role đọc chi phí acc1 + bill 4 tài khoản. Budget `identity` 101 %, `shared` 86 % (số chốt tháng 11). | `describe-budgets`; `get-anomaly-monitors` |
| Xu hướng chi phí và chi phí đơn vị | 3 | 3 | 0 | FinOps Unit Economics; WA COST01 | Báo cáo S299 là năng lực đã chấm ở S282; chỉ số đơn vị đổi định nghĩa (gãy xu hướng). Kết quả xấu: tháng 11 ≈ 273,6 USD (+28 %); dự báo tháng 12 của AWS 304,25 (p80 287,5-321,0), ước tính riêng 287-292. Mục tiêu ≤ 250 không đạt. | S299 acc2 cost history; capacity review §2.10 |
| Chiến lược môi trường | 3 | 3 | 0 | ADR 0018 d2/d3/d5 | Chỉ Dev; `deploy-prod.yml` là khung; chưa có cấu hình prod Spot. | `.github/workflows/deploy-prod.yml` |
| Tư thế DR | 3 | 3 | 0 | WA REL09/REL13; C7.2b | 0 backup plan, 0 snapshot us-west-2, single-AZ; state bucket khoá. Alarm copy-age đỏ. | `backup list-backup-plans`; `describe-db-snapshots --region us-west-2` |
| **Mới:** Đối soát ledger với hoá đơn | — | 2,5 | mới | FinOps Inform | Q2: Bedrock khớp 1 % chỉ nhờ script tay trong C8; job tự động cho kết quả sai; 92 % chi AI không có nguồn đối chiếu. | capacity review §2.10 |

Trung bình 10 mục = 32 / 10 = **3,2**; 9 mục so sánh được = 3,3. Bổ sung của critic: CloudTrail ghi hai bản trong tháng 12
(≈ 4-12 USD thêm); GuardDuty dự kiến bật cùng bước Organizations là dịch vụ trả phí mới, phải nêu giá và hỏi trước; hành
động R18 cũ (hẹn giờ tắt admin/web, gom secret) ghi là "bỏ theo chủ trương ổn định S284".

### 2.6 Giao hàng và vận hành: 3,5/5 (16/11: 3,2)

Chuẩn: DORA four keys + rework rate (State of DevOps 2024); AWS WA OPS06/07/08/10/11, REL06/08; Google SRE; ITIL-lite;
OpenSSF Scorecard. Chi tiết: [areas/delivery-ops.md](areas/delivery-ops.md).

Lĩnh vực tiến nhiều nhất: DORA đo thật theo app, auto-rollback khi kiểm sau deploy đỏ, Ecosystem status có SLO/burn
rate và khai báo sự cố, release hằng tuần, nightly xanh. Số DORA 28 ngày (Dev): CFR 1,7-9,6 %, khôi phục p50 0,6-5,9
giờ, lead time p50 0,1-2,0 giờ.

| Mục con | 16/11 | 12/2026 | Δ | Chuẩn | Hiện trạng và lý do | Bằng chứng |
|---|---:|---:|---:|---|---|---|
| CI pipeline và kiểm soát merge | 4 | 3,5 | −0,5 | DORA CI; OpenSSF Scorecard | 4/4 repo app có merge queue (TP thêm, AA-1119), strict, pre-push 6 repo, ship tools 310 test. Q3: AA-Website (push `main` = deploy site công khai) 0 ruleset, không protection, không pre-push, 3/5 commit đầu đẩy thẳng `main`; `enforce_admins=false` mọi repo. | `gh api .../rulesets` (Website `[]`); `gh api .../branches/*/protection` |
| Deploy an toàn | 4 | 4 | 0 | WA OPS06/REL08 | Kiểm sau deploy đỏ → tự rollback + issue ở **7** workflow ECS; drill thật S297 (Booking #346, Partner #412, CIS #1732). Q1: drill một lần; TP Lambdas không có rollback; visual đỏ trên `main` không mở issue. | `grep "Roll back after a red" .github/workflows/deploy-*.yml`; TP run 46401477162 |
| Luồng kiểu DORA | 3 | 4 | +1 | DORA four keys | Collector lưu sự kiện 400 ngày, 5 chỉ số + rework theo định nghĩa đã duyệt. CIS CFR 2,45 % (9/367), Booking 9,57 %; ~2.046 PR / 28 ngày. Trừ: cron "hằng giờ" thực tế ~3 lần/ngày; AA-Website ngoài `apps.json`. | Delivery `summary.json` (30/11 15:25Z); `gh run list -w delivery-metrics.yml` |
| Chiến lược test và coverage | 3 | 3,5 | +0,5 | Test pyramid; DORA | TP sàn coverage 90 %; nightly integration xanh 14 run / 13 ngày; admin smoke 71 route. Rò singleton test CIS đã sửa (#1759 merge 04:37Z), còn thiếu guard chung; ratchet CIS đứng 85 %; Partner E2E đỏ 16,7 %. | `gh run list -w nightly-integration.yml`; `coverage-ratchet.json` |
| Observability | 3 | 3,5 | +0,5 | WA OPS08/REL06; SRE | 38 alarm + 22 rule EventBridge, mọi runbook link resolve; SLO 99,5 % cho 4 app, burn drill; external checks 8/8 host; đẩy SEV1/2 (AA-1198). Trừ: topic alerts 1 người nhận, topic page 0; copy-age ALARM 3 ngày; chưa tracing xuyên app. | `describe-alarms`; `sns list-subscriptions-by-topic`; `docs/audits/2026-12-01-S300-session/aa1198/README.md` |
| Vận hành: runbook, drill, sự cố, người trực | 2,5 | 3 | +0,5 | ITIL-lite; WA OPS07/10/11 | Lịch vận hành một nguồn (AA-1184), cổng go-live có check, trang chạy không agent, drill LLM, playbook theo route v10/v11, lint cụm từ lỗi thời. Trừ: 11/28 runbook `untested`, chỉ 1 runbook `active`; drill index thiếu S292/S297/S300; runbook-only drill và tabletop chưa chạy; 1 postmortem; một người trực. | `grep last_tested docs/ops/runbooks/*.md`; `python3 tools/ops/ops_calendar.py status` |
| Guard mã hoá bài học | 4 | 3,5 | −0,5 | SRE postmortem actions | `guards.md` 149 guard; hook 192 test, ship tools 310 test. Q3: `lessons.md` 495 → 670 dòng, "Guard: none" 67 → 162: sổ phình nhanh hơn tốc độ thành guard. | `wc -l skill/aa-lessons/*.md`; `grep -c "Guard: none"` |
| Release và truy vết | 2 | 3 | +1 | SemVer + Conventional Commits | Release PR merge mỗi tuần ở 4 app (OC-002), `/health` CIS 0.23.0 khớp tag. Release-please Booking đỏ từ 01/12 00:29Z, không có tag v0.19.0, không có issue tự động. Nguyên nhân **không** phải bump action v3.4.0 (3 repo khác dùng v3.4.0 vẫn release 30/11); nghi vấn là #354 và #358 cùng một lô merge queue. | `gh run view 46545588517 -R .../AA-Booking`; `gh release list` |

Trung bình 8 mục = 28 / 8 = **3,5**.

### 2.7 Sản phẩm và tri thức: 3,1/5 (16/11: 3,0)

Chuẩn: ADR 0019 + plan.json; AWS SaaS Lens; Kanban/DORA; Diátaxis; ISO 22301; ISTQB/ITIL 4 service validation; PRINCE2
highlight report; WCAG 2.2 AA và NN/g cho UI/UX. Chi tiết: [areas/product-knowledge.md](areas/product-knowledge.md).
Lĩnh vực này không có skeptic độc lập.

| Mục con | 16/11 | 12/2026 | Δ | Chuẩn | Hiện trạng và lý do | Bằng chứng |
|---|---:|---:|---:|---|---|---|
| Độ đầy đủ sản phẩm so với ADR 0019 | 3 | 3,5 | +0,5 | ADR 0019; SaaS Lens | R0-R4, R6 xong; R5 live; thêm nguồn cung AA, giá theo đại lý, USD only, Monthly bills, trang thương mại. Catalogue 136 dòng, trường `proven` chỉ 15/132. Thiếu R7, R8, M5 P0. | `docs/catalogue/features.yaml`; plan.json M-R7, M5 |
| Sẵn sàng pilot | 3 | 3 | 0 | ISTQB acceptance; ITIL 4 transition | Được định nghĩa tốt hơn (cổng 22 dòng, rào `is_pilot`, M-PILOT 9 tiêu chí) nhưng 1/20 dòng đạt, 3/892 tour bán được, chưa thị trường/đại lý, M-PILOT 1/9; runbook pilot-rehearsal và onboarding `untested`. | `python3 tools/ops/golive_gate.py check`; run 46410415443 |
| Backlog và kỷ luật WIP | 3 | 2,5 | −0,5 | Kanban WIP; DORA small batches | 15 In Review + 6 In Progress; trần 8 chỉ đếm In Progress; waiting 51 dòng (36 ở 16/11); backlog README 939 dòng; M-P2 vẫn 'later'; Plan sync CI chưa chạy lần nào. | Linear 01/12; `skill/aa-session/SKILL.md:71-74` |
| Vận hành agent | 4 | 4 | 0 | NIST AI RMF; DORA CD | ~950 PR merge 16-30/11, 17 phiên, ship_wave, ops calendar. Một người duyệt cho nhịp này. | `gh pr list --state merged`; `docs/sessions/` S283-S299 |
| Chất lượng và độ mới tài liệu | 3 | 3,5 | +0,5 | Diátaxis | Docs audit 401 bản ghi → AA-1118/AA-1134 Done; lint retired-phrases; freshness theo sự kiện; doc-impact trên PR. Còn: `docs/README.md` quá hạn rà và sai route Claude; `docs/llms.txt` thiếu Partner, Website; 209/254 trang `draft`. | `tools/docs/check_docs_text.py`; `docs/llms.txt:3` |
| AA Academy và kit dự án mới | 2 | 2 | 0 | DORA learning culture | Thêm L8 (playbook dự án mới); Fundamentals vẫn 1/6; chưa có module vận hành cho người thứ hai. | `docs/learn/paths/fundamentals.yaml` |
| Báo cáo cho bên liên quan | 4 | 4 | 0 | PRINCE2 highlight report | PR-20 đều tuần (kỳ 6, kỳ 7), kế hoạch-kết quả, chi phí, câu → bằng chứng. Chưa có ngày go-live dự báo, RAG, số dòng cổng đạt. | `docs/audits/2026-11-30-S299-session/jira-drafts.md` |
| UAT và bằng chứng | 4 | 4 | 0 | ISTQB; ITIL 4 validation | State-snapshot + verify mỗi phiên; audit UI/UX live S300. Vòng UAT người dùng nghiệp vụ chưa có. | `docs/audits/2026-12-01-S300-uiux-advisory/README.md` |
| **Mới:** UI/UX (dẫn lại tư vấn S300) | — | 3,2 | mới | WCAG 2.2 AA; NN/g | CIS 3,2 · Booking 3,1 · CRM 2,9 · TripPlanner 3,5 (trang thương mại 4,1 không tính). Yếu ở accessibility (tương phản 2,3-2,5:1, nav 9,5-10 px); 3 lỗi mất tin cậy trước demo. | `docs/audits/2026-12-01-S300-uiux-advisory/README.md` |
| Bus factor và người chủ chốt | 1 | 1,5 | +0,5 | ISO 22301; CIS Controls v8 #5/#6 | Đã định nghĩa (business owner là người giữ quyền thứ hai, register, checklist, AA-1110). Chưa thực hiện: mọi dòng register `template`, TOTP chưa cài, drill runbook-only chưa làm, một danh tính người ở mọi repo. | `docs/security/access-register.md:38-66` |

Trung bình 10 mục = 31,2 / 10 = **3,1**.

### 2.8 Quy trình làm việc người + agent (lĩnh vực mới): 3,1/5

Chuẩn: DORA 2024 (throughput, small batches, well-being); Kanban (WIP, Little's law); Google SRE (toil); ISO 22301 + CIS
Controls v8 #5/#6; ISO/IEC 27001:2022 A.5.3; NIST AI RMF GOVERN/MANAGE; OWASP LLM01/LLM06; Diátaxis + Team Topologies
(cognitive load). Chi tiết và số liệu: [areas/working-process.md](areas/working-process.md). Không có skeptic độc lập.
Điểm "16/11" quy từ mục con S282 tương ứng.

| Mục con | 16/11 | 12/2026 | Δ | Chuẩn | Hiện trạng và lý do | Bằng chứng |
|---|---:|---:|---:|---|---|---|
| Lập kế hoạch và WIP | 3 | 2,5 | −0,5 | Kanban WIP | WIP thật 21; 11/15 In Review chờ người hoặc ngày; 79 issue tạo / 15 ngày, phần lớn sinh từ audit/tư vấn; issue tạo-đóng cùng ngày làm biên lai; milestone không có forecast. | Linear 01/12; plan.json (19 milestone, 0 forecast) |
| Năng lực thực thi | 4 | 4 | 0 | DORA throughput | ~847 commit vào main / 15 ngày, 75 Done, 0 revert, `fix:` ~15 % (S282: 23-28 %). Trừ: ≥ 16 lần đổi tài khoản Claude vì giới hạn, 2 lần hết RAM, MFA hết làm hỏng wave; S300 4/9 wave xanh lượt đầu. | `git log --since=2026-11-17`; `.tmp-session/S300/wave-*.log` |
| Cổng chất lượng và review | mới | 4 | n/a | DORA; ISO 27001 A.8.32 | Review độc lập nhiều lens trong lane (`tools/workflows/lane.js`), S300 bắt 4 lỗi major ở 3 PR trước merge; `done_audit.py`. Trừ: "Done-with-scope" dùng thường; một Done-when ghi tài khoản tech lead nhưng chứng minh bằng danh tính E2E của agent. | `tools/workflows/lane.js:230-275` |
| Ghi nhận tri thức | 4 | 3 | −1 | SRE; Diátaxis | Ghi đều, nhưng đọc lại không khả thi: lessons 243 KB (+41 %), mục Vận hành 106 KB; 127 memory rule, ≥ 10 lỗi thời; CLAUDE.md toàn cục còn luật đã bị thay; CONTEXT Partner 470 KB. Lỗi lặp dù có bài học: ZSH-1 115 lần, PKILL-1 46 lần. | `skill/aa-lessons/lessons.md`; `.tmp-session/guard-hits.log` |
| Công cụ và guard | 4 | 3,5 | −0,5 | SRE "guard thay vì nhắc" | 11 hook có test, `guard-hits.log`, `guard_runs.py` đầu phiên. Trừ: log không có thời điểm/phiên/lane; PII guard không ghi log; allowlist 597 dòng có `terraform apply:*`, `gh pr merge:*`, `git push *`; `settings.json` bẩn đầu phiên (+353 dòng). | `.claude/hooks/aa_shell_guard.py`; `.claude/settings*.json` |
| Tải người và bus factor | 1 | 1,5 | +0,5 | ISO 22301; DORA well-being | AA-1110 gói liên tục merge; lane S300 làm thay 6/7 bước chờ người. Vẫn: một người, 18 phiên / 15 ngày, phiên tới 23:30 và qua đêm; §2 "Waiting" ~70 bullet. | header log S283-S299; `docs/ops/run-without-agent.md` |
| Chi phí quy trình (nghi thức, đồng bộ) | mới | 2,5 | n/a | Lean (waste) | Mở phiên ~15 phút; chốt phiên ghi ~10 nơi, cùng một sự kiện viết 4-5 lần; 88.611 dòng thêm / 1.672 dòng xoá ở sessions/backlog/audits/lessons; 19 gói audit/tư vấn / 15 ngày. | `skill/aa-session/SKILL.md:144-231`; `git log --numstat` |
| Giao tiếp | 4 | 3,5 | −0,5 | PRINCE2 | PR-20 đều; trang quyết định bấm được. Trừ: tech lead đọc ở 6-7 nơi; việc chờ người rải ở §2 backlog, Linear In Review, plan.json `waiting`, log "Còn lại". | `docs/backlog/README.md:25-97` |

Trung bình 8 mục = 24,5 / 8 = 3,06 → **3,1** (quy suy 16/11 ≈ 3,3).

## 3. Theo dõi rủi ro và kế hoạch S282

Trạng thái: **xong** · **phần lớn xong** · **một phần** · **chưa** · **không còn liên quan / đổi hướng**.

### 3.1 46 rủi ro S282

| S282 | Rủi ro (rút gọn) | Trạng thái 01/12 | Bằng chứng / ghi chú |
|---|---|---|---|
| R01 | Bus factor = 1 | một phần | AA-1110 In Review từ 28/11; business owner được chỉ định nhưng chưa cấp/thử quyền; register `template`; checklist người giữ quyền thứ hai có |
| R02 | Retention chưa thực thi | một phần | 11/183 proposed; xoá thật 2/6 kind CIS; TP outbox redact + sàn CRM dry-run (GL-20); snapshot giữ quá 30 ngày |
| R03 | Chất lượng nội dung AI chưa đo đạt | một phần | AA-1048 time-box xong (v7 no_go); AA-1169 yield 0,417, (b) đang làm; cổng advisory; eval-regression lần cuối 01/08 |
| R04 | RDS single-AZ, DR một vùng | một phần (Dev) / chưa (prod) | Alarm bộ nhớ live 04:37Z (#1099); bộ nhớ 67 MiB lúc 02:00Z; C7.2 = GL-01/04/22 chưa proof |
| R05 | Bedrock trên acc1 cá nhân | chưa (phần hành động) | Budget acc1 có từ 13/11 (trước mốc); chưa trang thoát acc1; OC-024 quá hạn; acc1 thêm 2 ngoại lệ |
| R06 | Billing Transfer đổi payer | phần lớn xong | CE xuất (OC-022/023), bill 4 tài khoản niêm phong (AA-1197), tag acc4, probe trước 30/11 và sau 01/12 00:24Z; còn embed + Guardrail + probe sau 02/12 |
| R07 | Role truy cập org trong acc2 trước 20/11 | chưa (hoãn có chủ đích) | `org_access_role_enabled = false`; kế hoạch mới "từ 03/12, trong OU Transitional" |
| R08 | Staff một yếu tố | một phần | ADR 0006c Accepted, CRM bắt buộc; CIS/Booking Off; 1 người hoạt động có TOTP; Infra #935 mở |
| R09 | Không có một cổng go-live | một phần | Cổng 22 dòng + CI (AA-1117); 1/20 đạt; GL-18/19 chưa đặt; MFA staff không có dòng |
| R10 | Pháp lý draft | một phần | GL-16 chốt; Annex 2 v0.7; Art. 50 live; 15/17 draft, 4 `[To confirm]`, chưa ngày luật sư |
| R11 | Scrub PII trước AI | phần lớn xong | d10 Accepted 17/11; scrub gateway CIS live; TP chat fail closed (#310); Register LLM02 chưa sửa |
| R12 | Runbook/playbook lệch | một phần | Playbook LLM, ops README, OPS-05 đã sửa; 11/28 `untested`; bảng ops README trái front-matter; drill index thiếu S292/S297/S300 |
| R13 | Ứng phó sự cố bảo mật chưa diễn tập | một phần | Xoay secret thật xong; tabletop, break-glass, xoay DEK chưa |
| R14 | Một người trực, một kênh | chưa (hoãn có chủ đích) | Topic page 0 người nhận; kênh Slack trong Terraform nhưng tắt; GL-05 |
| R15 | Phụ thuộc agent | một phần | `docs/ops/run-without-agent.md` có, UNTESTED; Kiro 0/17 phiên |
| R16 | Hết tài trợ AI | một phần | OC-040, OC-042 trong lịch; chưa kịch bản viết ra; số dư Anthropic không đọc được |
| R17 | Failover drill chưa lên lịch | một phần | Drill 29/11 pass (trước 01/12, chỉ CIS); không dòng lịch; `ai-gateway.md` vẫn "Not scheduled" |
| R18 | Chi phí acc2 tăng | một phần, kết quả xấu hơn | S3 endpoint, API GW metrics tắt; tháng 11 ≈ 273,6 USD; dự báo tháng 12 > 300; hẹn giờ tắt / gom secret: bỏ theo chủ trương ổn định S284 |
| R19 | Schema và tốc độ thay đổi | một phần | CONTEXT CIS 139 dòng; CI bắt dòng retention; tốc độ giảm; Booking/Partner CONTEXT > 3.300 dòng; Dead Table Registry không có nhịp |
| R20 | Tài liệu kiến trúc lệch | một phần | Trang vào cửa sửa phần lớn; AI docs (`ai-gateway.md`, llm-routes, ADR 0009 d14) chưa; `docs/README.md`, `llms.txt` còn sai |
| R21 | Tracker lệch | một phần | Validator drift milestone (AA-1118); M-OD done; M-P2 vẫn 'later'; chưa forecast date |
| R22 | `pg_stat_statements` bị đẩy | một phần | Nguồn churn savepoint sửa (CRM #389, Booking #331, CIS #1676); max vẫn 10.000, chưa reset |
| R23 | Nightly integration flaky | xong | 14 run xanh / 13 ngày; lớp lỗi singleton mới đã sửa (#1759) |
| R24 | Chưa đo DORA, ít postmortem | phần lớn xong | DORA theo app; postmortem vẫn 1 bản |
| R25 | Rà quyền cũ, F-15, baseline | phần lớn xong | Rà quyền 17/11, key IAM xoay; baseline SEC-01 vẫn lệch |
| R26 | ID ALB/TG trong `alarms.md` | xong | Generator che ID + lint (root #1051) |
| R27 | Gate dữ liệu đỏ không ai xử lý | xong (Freshness) / tái diễn | Freshness 15/15 xanh; cùng kiểu lỗi ở drift, RLS, alarm copy-age |
| R28 | Trần connection chỉ CIS | một phần | CRM trần riêng (crm-077); TP đọc view (AA-1143, TP #284) nhưng enforce tắt và fail open; budget acc1 có |
| R29 | Partner chưa CodeQL; 2 ReDoS | xong | Partner `configured` (AA-1114); ReDoS sửa; 2 alert CIS khác (#50, #61) chưa có dòng ngoại lệ |
| R30 | Biên public chưa rate limit | phần lớn xong | AA-1165 rule theo người xem, TP rate rule, StaffWebRateLimit; web ACL CloudFront prod = GL-13 |
| R31 | TripPlanner kém chuẩn CI | xong | Merge queue, strict, coverage 90 % (AA-1119) |
| R32 | Smoke/visual đỏ vẫn để bản lỗi | xong (verify/release) | 7 workflow auto-rollback; visual report-only không mở issue; TP Lambdas chưa |
| R33 | Phân bổ chi phí | phần lớn xong | 5 tag bật ở acc4; showback `shared` chưa; 18 secret thiếu tag |
| R34 | Agent chạy role admin | một phần (giảm thiểu) / lõi chưa | `gh` bỏ `admin:org`, token MCP ra khỏi shell profile; role hẹp = GL-02 hạn 31/12; STS 01/12 vẫn role admin 12 giờ |
| R35 | Trần gói miễn phí | một phần | `ci_hygiene.py` đầu phiên; bảng free tier AWS có nhưng sai dòng data transfer; Actions cache chạm 10 GB |
| R36 | Phạm vi nở quá năng lực | xấu đi | Không có luật "≥ 70 % slot cho pilot"; thêm AA-Website, Monthly bills, compliance; 19 gói audit/tư vấn |
| R37 | Catalogue không tách "đã chứng minh" | một phần | Trường `proven` + test; 15/132 dòng có |
| R38 | Coupling về CIS, chưa degraded mode | chưa | Không có trang/game day "khi CIS/DB không trả lời" |
| R39 | Prod Spot config | chưa | `modules/environment` không có biến prod capacity; GL-21 ghi CRM web base on-demand |
| R40 | release-please bỏ quên | xong (nhịp) / lỗi mới | Merge hằng tuần (OC-002); Booking đỏ 01/12, thiếu tag v0.19.0 |
| R41 | Academy 1/6 module | chưa | Thêm L8 thay vì module vận hành |
| R42 | RLS allowlist nợ | một phần | Stale 20 → 0; 1 vi phạm rule g mới |
| R43 | Không GuardDuty / DAST | một phần (theo kế hoạch) | Prowler hằng tuần; ZAP chạy tay 25/11, lượt cron đầu 03/12; GuardDuty bật đúng ngày dữ liệu pilot (OC-063) |
| R44 | `allowed_account_ids` | phần lớn xong | Mọi root + test; acc1/acc3 ngoài drift CI, chưa lịch plan tay; root acc3 thiếu `use_lockfile`/`encrypt` |
| R45 | Tên miền Dev chở staff sign-in | một phần | RDAP trong kiểm xoay; tên miền Dev hết hạn 04/04/2027 (OC-081); tên miền prod chưa quyết |
| R46 | Cây repo gốc bẩn đầu phiên | chưa | Đầu S300: `.claude/settings.json` +353 dòng chưa commit |

Tổng 46: xong 7 (R23, R26, R29, R31, R32 phần verify, R40 phần nhịp, R27 phần Freshness); phần lớn xong 7; một phần
24; chưa 7; xấu đi 1 (R36).

### 3.2 Kế hoạch Now / Next / Later của S282

| Horizon | Việc S282 | Trạng thái | Bằng chứng |
|---|---|---|---|
| Now | Bật role truy cập org trong acc2 trước 20/11 | chưa (hoãn) | như R07 |
| Now | Chuẩn bị 01/12: xuất CE, probe trước/sau, trang thoát acc1, drill sau 01/12 | phần lớn xong | CE, probe trước/sau, drill 29/11 xong; trang thoát acc1 chưa; probe sau 02/12 chưa |
| Now | Root PR sửa tài liệu lệch + lint cụm từ lỗi thời | phần lớn xong | AA-1118, AA-1134; còn tài liệu AI, `docs/README.md`, `llms.txt` |
| Now | Generator `alarms.md` che ID + lint | xong | R26 |
| Now | CodeQL Partner, 2 ReDoS CIS | xong | R29 |
| Now | Sửa nightly flaky; khối đầu phiên "gate 7 ngày" và "repo bẩn" | phần lớn xong | `guard_runs.py` có; dòng "repo bẩn" chưa |
| Now | Buổi duyệt retention; cách xử lý `pg_stat_statements` | xong / một phần | v1.15 (root #847); max chưa nâng |
| Now | Issue BO-5, người giữ quyền thứ hai, checklist go-live, sửa milestone | một phần | AA-1110, AA-1117 In Review; chưa người; M-P2 sai |
| Now | Kịch bản "không tài trợ"; acc2 ≤ 250 USD | một phần / không đạt | R16, R18 |
| Next | MFA bắt buộc cho staff + amendment ADR 0006 | một phần | ADR 0006c xong; bật chưa |
| Next | DPA ký, luật sư, `[To confirm]`, Art. 50 | một phần | Art. 50 live; còn lại chưa |
| Next | Scrub PII gateway chung, d10, trần TP/CRM, budget acc1 | phần lớn xong | TP cap enforce chưa |
| Next | Kênh cảnh báo 2, engineer dự phòng, chạy không agent + diễn tập | một phần | Trang có; kênh, người, diễn tập chưa |
| Next | Tabletop, xoay 1 secret + 1 DEK, break-glass, 4 runbook | một phần | Xoay secret xong; còn lại chưa |
| Next | Retention live mỗi kind; dọn allowlist RLS | một phần | CIS 6/9 kind live; Booking/CRM/TP chưa kiểm |
| Next | Prod C7.2, M5 P0, ngày go-live, độ phủ giá/ảnh | chưa | GL-01/04/09/18/19 |
| Next | TP chuẩn CI; smoke đỏ rollback; golden subset eval | xong / xong / chưa | AA-1119, AA-1193; eval chưa |
| Next | Rate limit biên; quyết định role agent read-only | xong (quyết định) | AA-1165; role hoãn tới GL-02 |
| Next | Rà quyền bổ sung, registrar, tên miền prod | phần lớn xong | Registrar/prod domain chưa |
| Later | GuardDuty khi có PII; ZAP định kỳ | trigger ghi (OC-063) / một phần | ZAP cron đầu 03/12 |
| Later | DORA hằng tháng; postmortem 1 trang | xong (làm sớm) / chưa | |
| Later | Bedrock vào tài khoản AI của org | đổi hướng | Hướng mới: chuyển quyền sở hữu acc1 (OC-024/029), chưa quyết |
| Later | Tách CONTEXT, Dead Table Registry hằng tháng, `proven`, forecast milestone | một phần | CIS tách; `proven` có; registry và forecast chưa |
| Later | Degraded mode add-on | chưa | R38 |
| Later | `allowed_account_ids`, prod Spot, bảng free-tier | xong / chưa / một phần | R44, R39, R35 |
| Later | Academy module vận hành; giữ hay tắt release-please | chưa / xong (giữ) | OC-002 |

## 4. Rủi ro xếp hạng tháng 12

Điểm = khả năng × tác động (1-5 mỗi trục). Owner theo vai trò. Effort: S < 1 ngày, M vài ngày, L một sprint trở lên.

| # | Rủi ro (gộp liên lĩnh vực) | K×T | S282 | Owner | Hành động chính | Chi phí |
|---|---|---:|---|---|---|---|
| 1 | **Pilot không có hàng bán, không có ngày**: 3/892 tour bán được, cổng 1/20, GL-18/19 chưa đặt, bộ tour pilot chờ từ S297. | 5×4=20 | R09 | business owner | Buổi 30 phút chốt 2-3 thị trường + 30-50 tour + pilot data date; GL-09 đo hằng tuần trong PR-20 | 0 USD, S |
| 2 | **Bus factor 1 + hàng chờ người**: WIP thật 21 (15 In Review), 18 phiên / 15 ngày, register `template`, chạy không agent UNTESTED. | 4×5=20 | R01, R15 | tech lead + business owner | WIP tính In Review (≤ 6 chờ người); một trang duyệt tuần; chạy checklist người giữ quyền thứ hai + drill runbook-only | 0 USD, S-M |
| 3 | **RDS dùng chung sát trần bộ nhớ**: 67 MiB lúc 02:00Z; `v_tour_place` (cis-tenant) ~22 % thời gian DB; browse TP throttle 101, đỉnh CPU 77-88 %. | 4×4=16 | R04 | agent | Tìm tải 02:00Z; sửa đường đọc CIS tenant + D3/D4; trigger t4g.medium nếu 3 ngày/tuần < 200 MiB | 0 USD; resize ~+30 USD/tháng |
| 4 | **"Đo mà không xử lý" mang tính hệ thống**: alarm ALARM 3 ngày, drift không sạch, 22 PR dump khi còn vi phạm RLS, reconcile `ok` khi lệch 1.924 %, Prowler High chưa triage, release-please/visual đỏ không issue. | 5×3=15 | R27 | tech lead (luật) + agent | Khối đầu phiên báo RED: ALARM > 24 h, `main` đỏ > 12 h, merged-chưa-apply, drift tăng, RLS > 0, lịch chạy trễ | 0 USD, S |
| 5 | **acc2 vào org công ty 02/12**: SCP/OU có thể chặn CI apply, Lambda snapshot-expiry, snapshot DB Migrate, Cohere Embed (Marketplace), Guardrail, Nova Lite; budget/anomaly reset; role reseller AdministratorAccess. | 3×4=12 (khẩn) | R06, R07 | tech lead + agent | Gói kiểm 03/12: probe + embed + Guardrail, plan Terraform, 1 snapshot thử, Lambda expiry, gỡ role reseller, addendum SEC-05 | < 0,01 USD, S |
| 6 | **AI tập trung nhà cung cấp**: TP chỉ acc3 (chặn 7 model), CRM chỉ acc1 cá nhân, OC-024 quá hạn, chưa kế hoạch thoát acc1, không thấy số dư credit Anthropic. | 3×4=12 | R05, R17, R28 | tech lead | Trang 1 trang "acc1 vào org hay tài khoản AI mới"; đóng băng ngoại lệ acc1; hop acc1 cho TP; đưa TP/CRM vào drill | 0 USD, S-M |
| 7 | **Danh tính staff/khách yếu trước pilot**: 1 người có TOTP, PASSWORD là yếu tố đầu, 11 danh tính E2E enabled, pool external còn self sign-up + 1 Gmail. | 3×4=12 | R08 | business owner + agent | Cài TOTP → bật MFA admin CIS/Booking + apply Infra #935; GL-23 + GL-24; dọn pool external sau DRY RUN | 0 USD, S |
| 8 | **Chi phí mù và vách tài trợ**: 92 % chi AI chưa đối soát; tháng 11 ≈ 273,6 USD (+28 %); Lift hết 31/12; CloudTrail hai bản tháng 12; GuardDuty sắp bật. | 4×3=12 | R16, R18 | tech lead | Sửa D6 + khoá admin chỉ đọc Anthropic/OpenAI; kịch bản "không tài trợ" trong C8 tháng 12; nêu giá GuardDuty trước khi bật | 0 USD; CloudTrail ≈ 4-12 USD tháng 12 |
| 9 | **Chất lượng nội dung tenant**: 1/12 bài hứa hẹn không nguồn, lỗi dữ kiện atom lặp, cổng advisory, eval đo pipeline cũ. | 3×4=12 | R03 | agent (duyệt: tech lead) | Hoàn tất AA-1169 (b); golden subset hằng tuần cho s1_generate/T2/T9; giữ người duyệt ở pilot | ~4 USD/tháng (cần duyệt) |
| 10 | **Nguồn sự thật lệch**: `ai-gateway.md`, ADR 0009, Register LLM01/02, `docs/README.md`, `llms.txt`, ngày OC-025, `job-kinds.md`, Dead Table Registry, baseline SEC-01, finops.md. | 4×3=12 | R20 | agent | Một root PR + thêm cụm từ vào lint; PR đổi route control phải chạm `ai-gateway.md` | 0 USD, S |
| 11 | **Quá tải tri thức agent**: lessons 243 KB (162 "Guard: none"), 127 memory rule mâu thuẫn, CONTEXT Partner 470 KB, CLAUDE.md toàn cục lỗi thời. | 4×3=12 | R19 | tech lead + agent | Tách lessons theo vùng + bơm theo lane; dọn memory/CLAUDE.md; tách CONTEXT Booking/Partner/TP | 0 USD, M |
| 12 | **Cam kết xoá 30 ngày vỡ ở bản sao**: snapshot 296 giữ 180 ngày trái CRM-14 (hai luật đã duyệt mâu thuẫn: ADR 0007 archive bảng chết vs CRM-14); log PostgreSQL 365 ngày có thể chứa dòng dữ liệu trong `DETAIL`; GL-20 dry-run. | 5×2=10 (tăng khi có PII thật) | R02 | tech lead (quyết luật) | Điều hoà ADR 0007/DM-9.2 với CRM-14 (archive bảng drop sang S3 thay vì snapshot); đếm log DETAIL; thêm đường log vào saga xoá | 0 USD, S |
| 13 | **Agent có quyền rộng**: role admin 12 h + allowlist 597 dòng có apply/merge/push; đọc nội dung không tin cậy (OWASP LLM01/LLM06). | 2×5=10 | R34 | tech lead | Dọn allowlist + test CI chặn mẫu nguy hiểm; role agent hẹp mặc định trước GL-02 (31/12) | 0 USD, S-M |
| 14 | **Repo/env không rào**: AA-Website deploy site công khai không ruleset/CodeQL; project-template chưa CodeQL; env `staging` Infra không branch policy. | 3×3=9 | mới | agent | Ruleset + required checks + pre-push; thêm vào apps.json/guard_runs/ci_hygiene; xoá env staging hoặc thêm policy | 0 USD, S |
| 15 | **Lịch lặp không đáng tin**: cron GitHub trễ/thiếu (Delivery ~3 lần/ngày, Prowler 29/11 không chạy, ZAP chưa từng chạy theo lịch, drift trễ 8-12 h); failover drill và red-team không có dòng lịch. | 4×2=8 | R17 | agent | Khối đầu phiên báo "lượt cuối > N ngày"; thêm dòng recurring vào `calendar.yaml`; kích collector bằng `workflow_run` | 0 USD, S |

Ngoài top 15 (theo dõi): DR một vùng + single-AZ (1×5); release-please Booking (thấp); Actions cache chạm 10 GB ở repo
gốc và CIS; DMARC tên miền công ty chưa có (2×3); token cục bộ của agent ngày xoay không rõ (2 issue RED); deploy web
flaky (Partner 18,4 %, TP 15,9 %); CRM web bộ nhớ max 93 %; agent đóng vai business owner bằng danh tính E2E (bằng chứng
duyệt không còn là của người, ISO 27001 A.5.3); khuếch đại ghi chép (88,6k dòng thêm / 1,7k xoá); địa chỉ e-mail E2E
trong README hand-steps S300 chưa track (phải che trước khi root PR S300 merge).

## 5. Quy trình làm việc người + agent: phát hiện và nâng cấp đề xuất

### 5.1 Phát hiện chính

- **Nhịp giao hàng rất cao và ổn**: ~847 commit vào main / 15 ngày, 75 issue Done, 0 revert, `fix:` giảm còn ~15 %; review
  độc lập trong lane bắt lỗi major trước merge. Đây là thế mạnh cần giữ, không phải chỗ cần sửa.
- **Nút thắt dời từ "làm" sang "duyệt"**: 15 In Review, 11 chờ người hoặc ngày (TOTP, ký ISMS, DMARC, người giữ quyền thứ
  hai, ngày go-live...). Trần WIP 8 không thấy chúng.
- **Tải người không bền**: 18 phiên / 15 ngày, khung 03:00-23:30, 4 phiên qua đêm mà sáng ra cần duyệt. DORA 2024 coi
  burnout là yếu tố làm giảm hiệu quả giao hàng.
- **Tri thức viết nhiều, đọc ít**: lessons +41 % trong 15 ngày, 162 dòng "Guard: none", 127 memory rule; ngữ cảnh nạp sẵn
  ~58 KB mỗi phiên trước khi đọc skill. Lỗi lặp dù có bài học (ZSH-1 115 lần, PKILL-1 46 lần) cho thấy sửa môi trường rẻ
  hơn viết thêm bài học.
- **Chốt phiên đắt**: ghi ~10 nơi, cùng sự kiện viết 4-5 lần; backlog README 939 dòng, §5 lặp lại Linear export.
- **Lớp duyệt của người bị bào mòn**: allowlist 597 dòng có lệnh ghi; agent dùng danh tính E2E để làm thay bước của tech
  lead/business owner trên Dev (ghi trung thực, nhưng thói quen dễ mang sang prod).
- **Năng lực agent mong manh theo phiên**: ≥ 16 lần đổi tài khoản Claude vì giới hạn, 2 lần hết RAM, MFA hết làm hỏng
  wave; đường agent dự phòng (Kiro) 0/17 phiên.

### 5.2 Nâng cấp đề xuất (đều 0 USD)

| # | Nâng cấp | Loại | Lợi ích kỳ vọng | Effort |
|---|---|---|---|---|
| P1 | WIP = In Progress + In Review; trạng thái/nhãn `waiting:human` / `waiting:date`; `plan_sync --validate` đỏ khi vượt trần; **một trang duyệt tuần** gom mọi bước chờ người (mẫu hand-step: link + giá trị + thời lượng), 15 phút cố định | tự động hoá + sửa skill aa-session | In Review 15 → ≤ 6; tech lead xử lý theo lô thay vì rải 6 nơi | S |
| P2 | `guard-hits.log` thêm `ts`, `session`, `lane`, `override`; PII guard ghi cùng log; dòng "guard 24 h" ở khối đầu phiên | sửa hook | đo được tác dụng guard, thấy lặp để sửa gốc | S |
| P3 | Chạy Bash tool bằng bash thay zsh + helper chờ PID thay `pgrep -f` | sửa môi trường | xoá lớp ZSH-1 và phần lớn PKILL-1 (~9 lượt thử lại/phiên) | S |
| P4 | Tách `lessons.md` theo vùng (≤ ~40 KB/file); `lane.js` chỉ bơm bài học khớp vùng; "Guard: none" > 30 ngày không lặp → archive | viết lại skill aa-lessons | chi phí đọc bài học mỗi lane ~60k → ~5k token | M |
| P5 | Dọn ngữ cảnh nạp sẵn: CLAUDE.md toàn cục bỏ luật đã bị thay (file handoff không tồn tại, nhắc dừng ECS, sửa env var bằng tay, ghi task def vào CLAUDE.md repo); CLAUDE.md dự án bỏ đoạn lịch sử acc1 mâu thuẫn; memory 127 → ~60 (gộp ~20 rule văn phong Jira vào skill `aa-jira-update`) | viết lại CLAUDE.md + memory | bớt 15-20 KB ngữ cảnh mỗi phiên; hết luật mâu thuẫn | S |
| P6 | Một bản ghi phiên `session.json` → script sinh log VI, khối Notion HOT, dòng backlog, `plan.json`; backlog README bỏ §5, §2 chỉ giữ việc chờ thật có hạn | gộp + tự động hoá | chốt phiên 60-100 → 20-30 phút; backlog 939 → ~250 dòng | M |
| P7 | Reset allowlist; `settings.json` chỉ giữ mẫu chung đã duyệt; test CI chặn `.tmp-session/`, `apply`, `merge`, `push`, `rm -rf`, `env rm` trong allowlist; dòng "repo bẩn" đầu phiên | guard | khôi phục lớp duyệt của người; cây repo gốc sạch | S |
| P8 | Preflight `ship_wave`: STS còn ≥ 60 phút, RAM ≥ 4 GiB, check xanh trước khi xếp hàng; báo "first-pass ship rate" | tool | wave xanh lượt đầu 4/9 → ≥ 7/9 | S |
| P9 | Role agent hẹp mặc định, assume role ghi khi cần; audit row của danh tính E2E gắn nhãn `agent-delegated`, không tính là duyệt của người; Done-when có cột "chỉ người" | quyết định tech lead + hook | tách nhiệm vụ rõ trước pilot (A.5.3, LLM01/LLM06) | M |
| P10 | Kiểm soát đầu vào: ≤ 1 gói audit/tư vấn mỗi tuần, ≤ 5 issue mới mỗi gói; cảnh báo khi < 70 % slot phiên thuộc M-PILOT/M5; việc làm-ngay ghi bằng comment issue mẹ | luật + validate | backlog không tăng nhanh hơn năng lực duyệt; tập trung pilot | S |
| P11 | Kiro: (a) diễn tập tháng 1 lần một issue nhỏ, hoặc (b) gỡ chế độ kiro-cli, 4 memory rule, archive skill | quyết định tech lead | (a) có đường agent dự phòng; (b) bớt ngữ cảnh chết | S |
| P12 | Khung giờ có người (đề xuất ≤ 12 giờ/ngày); phiên qua đêm chỉ lane không cần duyệt sáng; một ngày/tuần không mở phiên mới | luật tech lead tự đặt | giảm mệt, duyệt có chất lượng | S |
| P13 | `implementation-notes` chỉ bắt buộc cho issue có migration/auth/nhiều repo; còn lại trong thân PR | bỏ bớt | bớt ~50 % file ghi chú trùng PR (894 file ở CIS) | S |
| P14 | Diễn tập "chạy không agent" 60 phút với người giữ quyền thứ hai (deploy + rollback Booking), bỏ nhãn UNTESTED | việc người | đóng R01/R15 một phần thật | M |

**Giảm tải cho tech lead:** P1 + P6 + P12 cắt phần lớn việc đọc/ghi rải rác; P10 chặn đầu vào; theo memory "làm thay bước
tay", các bước tay còn lại nên gom vào trang duyệt tuần ở dạng link + giá trị điền sẵn. **Bus factor:** P14 + AA-1110 +
chuyển mọi dòng access register sang `tested` là con đường duy nhất làm điểm 1,5 lên 2-3; tài liệu đã đủ, thiếu là
người và một buổi diễn tập.

## 6. Kế hoạch

Startup scale, 0 USD trước. Effort: XS < 1 giờ, S < 1 ngày, M vài ngày, L một sprint trở lên. Việc đụng backend chờ sau
giờ đóng băng chuyển org 02/12.

### Now: 2 tuần (01-14/12)

| # | Việc | Owner | Effort | Chi phí | Rủi ro |
|---|---|---|---|---|---|
| 1 | Gói kiểm sau chuyển org 02-03/12 (probe + embed + Guardrail, plan, snapshot thử, Lambda expiry, budget D5, ngày anomaly sống lại, gỡ role reseller, addendum SEC-05); đóng OC-025, OC-033 | tech lead + agent | S | < 0,01 USD | #5 |
| 2 | Buổi 30 phút: thị trường + 30-50 tour + GL-19; cài TOTP → bật MFA admin CIS/Booking, apply Infra #935 | business owner + tech lead | S | 0 | #1, #7 |
| 3 | Khối đầu phiên báo RED (ALARM > 24 h, `main` đỏ > 12 h, merged-chưa-apply, drift tăng, RLS > 0, lịch trễ, repo bẩn); Delivery metrics kích theo `workflow_run` | agent | S | 0 | #4, #15 |
| 4 | Quyết định snapshot 296 + luật trần 30 ngày cho snapshot destructive khi DB có dữ liệu CRM; alarm copy-age về OK | tech lead + agent | S | 0 (bớt ~0,1 USD/tháng) | #12 |
| 5 | Dọn gate dữ liệu: replay TP, luật keep partition CRM, allowlist `v_place_addons` (hoặc sinh allowlist rule g từ owners.yaml) | agent | S | 0 | #4 |
| 6 | Tìm tải RDS 02:00Z; sửa `v_tour_place` (cis-tenant) + D3/D4 browse; đo lại W50 | agent | M | 0 | #3 |
| 7 | Sửa `llm_cost_reconcile` (D6); tech lead tạo khoá admin chỉ đọc Anthropic/OpenAI | agent + tech lead | M | 0 | #8 |
| 8 | Root PR tài liệu: AI docs, `docs/README.md`, `llms.txt`, OC-025, `job-kinds.md`, Dead Table Registry, baseline SEC-01, finops.md, drill index; thêm lint cụm từ + kiểm repo trong `llms.txt` | agent | S | 0 | #10 |
| 9 | AA-Website ruleset + required checks + pre-push; thêm vào 3 danh sách repo; tag Booking v0.19.0 + release-please đỏ mở issue | agent (tech lead bật ruleset nếu thiếu quyền) | S | 0 | #14 |
| 10 | GL-23 (MFA staff) + GL-24 (fence E2E); chốt quyết định MFA thay S286 D1 | agent + tech lead | S | 0 | #7 |
| 11 | WIP tính In Review + trang duyệt tuần (P1); dọn waiting/§2 | agent | S | 0 | #2 |
| 12 | Dọn allowlist + test CI (P7); dọn CLAUDE.md/memory (P5) | tech lead + agent | S | 0 | #11, #13 |
| 13 | Thêm dòng recurring vào `calendar.yaml`: drill failover tháng, red-team tháng, đối chiếu ledger tháng, drill rollback quý, rà runbook `untested` tháng | agent | S | ~0,25 USD/drill; red-team trần 1 USD | #15 |
| 14 | Hai TXT DMARC; xoay 2 token cục bộ RED; bản ghi review bảo mật tháng đầu (OC-005) | tech lead | XS | 0 | ngoài top 15 |
| 15 | Sửa 3 lỗi mất tin cậy UI trước demo (Commercial Booking RBAC, tour SYNTHETIC trên trang chủ TP, tìm kiếm planner) | agent | S-M | 0 | ngoài top 15 |

### Next: trước pilot có PII thật / tenant trả tiền

| # | Việc | Owner | Effort | Chi phí |
|---|---|---|---|---|
| 1 | Trang "thoát acc1" (acc1 vào org công ty, OU riêng + SCP chỉ Bedrock, hay tài khoản AI mới), đóng băng ngoại lệ acc1, Note ADR 0001a | tech lead | S | 0 |
| 2 | TripPlanner: hop acc1, bật enforce trần connection fail closed; TP/CRM vào drill failover | agent | M | ~0,05 USD/drill |
| 3 | Golden subset eval hằng tuần (3-10 mẫu, trần 1 USD/tuần) cho s1_generate/T2/T9; shadow v7 trên bài pilot đầu | tech lead duyệt + agent | M | **~4 USD/tháng**; shadow ~0,05-0,09 USD/bài |
| 4 | Retention live cho TP outbox redact + sàn CRM (GL-20) sau DRY RUN; kiểm live Booking/CRM/TP; quyết 11 dòng proposed | agent | M | 0 |
| 5 | Booking per-partner restore drill (GL-11); lặp PITR drill | agent | M | 0 |
| 6 | Dọn pool Cognito external (client + self sign-up) sau DRY RUN | agent | S | 0 |
| 7 | Tabletop 60 phút, thử break-glass, xoay DEK, key ceremony (GL-06); người giữ quyền thứ hai + drill runbook-only (P14) | tech lead + business owner | S-M | 0 |
| 8 | Kênh cảnh báo thứ hai (Slack qua Amazon Q Developer đã có trong Terraform, hoặc hộp thư thứ hai), đăng ký topic page | tech lead | S | 0 |
| 9 | Tech lead đọc và đổi `draft → active` 6 runbook lõi; chạy rollback-booking + rollback-terraform | tech lead + agent | M | 0 |
| 10 | Ký ISMS; chọn ngày luật sư (GL-16); đặt GL-18 | business owner | S | phí luật sư (business owner quyết) |
| 11 | Kịch bản "không tài trợ" + showback `shared` + tag 18 secret trong C8 tháng 12 | agent | S | 0 |
| 12 | ASVS 5.0 L1 cho CIS admin và Booking; sửa 6 fail V6 Partner | agent | M | 0 |
| 13 | Role agent hẹp mặc định (GL-02, 31/12); nhãn `agent-delegated` (P9) | tech lead | M | 0 |
| 14 | Một bản ghi phiên (P6); tách lessons theo vùng (P4); guard telemetry (P2); preflight ship_wave (P8) | agent | M | 0 |
| 15 | Ngân sách flaky + quarantine cho deploy web, Partner E2E; visual đỏ trên `main` mở issue | agent | M | 0 |
| 16 | Nâng `pg_stat_statements.max` 20.000 ở lần reboot yên tĩnh sau 02/12, reset sau mỗi review | agent | S | 0 |
| 17 | Milestone baseline/forecast; PR-20 thêm 3 dòng (cổng x/20, M-PILOT x/9, ngày dự kiến) | agent | S | 0 |
| 18 | Bản sao snapshot ngoài vùng hằng tuần sang us-west-2, hoặc AWS Backup cross-region + Vault Lock | tech lead duyệt | S | **~2 USD/tháng** (copy) hoặc **~1-3 USD/tháng** (Vault Lock, đã duyệt cho ngày pilot) |
| 19 | Ngày dữ liệu pilot: GuardDuty foundational + S3 (đã duyệt, bật đúng ngày), CRM web base on-demand (GL-21) | tech lead | XS | **~15-20 USD/tháng** + **~5,5 USD/tháng** |
| 20 | Nếu trigger RDS bật: t4g.medium | tech lead duyệt | XS | **~+30 USD/tháng** |

### Later: sau go-live hoặc khi trigger đến

- [L, tech lead] Prod theo C7.2 (Multi-AZ, AWS Backup cross-region, đo RTO) + prod Spot base FARGATE, ≥ 2 task (GL-01/04,
  M5). Prod ước 280-410 USD/tháng (ADR 0018); Multi-AZ RDS thêm ~30 USD/tháng.
- [M, agent] Degraded mode cho TP/CRM/Booking khi CIS/DB không trả lời, kiểm bằng game day (scale CIS api về 0 trong 10
  phút). 0 USD.
- [M, agent] Tách CONTEXT.md Booking/Partner/TripPlanner theo mẫu CIS; rà Dead Table Registry hằng tháng cùng C8. 0 USD.
- [M, agent] Academy: module vận hành (deploy, rollback, sự cố) cho người thứ hai trước module khác. 0 USD.
- [M, agent] SBOM cho Lambda zip + build provenance (GitHub artifact attestation, miễn phí trên repo public). 0 USD.
- [S, agent] Luật trạng thái tài liệu: trang owner/legal `draft` > 60 ngày thì lint cảnh báo. 0 USD.
- [S, agent] Mở rộng scrub PII (tên, địa chỉ, số giấy tờ) và fence judge/filter khi có PII thật trong nội dung tenant.
- [M, agent] Thay NAT theo thiết kế allow-list (#1051): ổ root 8 GB (−2,1 USD/tháng), cân nhắc t4g.micro (+3 USD/tháng).
- [S, tech lead] Cognito threat protection (gói Plus, theo MAU), web ACL CloudFront prod (~5-6 USD/tháng, GL-13), lịch
  trực 2 người (0-20 USD/người/tháng) khi có prod; tracing OTel khi có prod (đang giữ off).

## 7. Danh sách issue đề xuất

**Không tạo trên Linear**: đây chỉ là đề xuất; theo luật Linear, tech lead duyệt trước khi tạo. Đã tra Linear chỉ đọc
ngày 01/12 (20 issue started, 3 unstarted, 14 backlog) để tách việc đã có issue mở.

### 7.1 Issue mới

| # | Tiêu đề (EN) | Phạm vi | Done-when | Lĩnh vực | Horizon |
|---|---|---|---|---|---|
| N1 | [Data] Reconcile backup retention with the 30-day erasure promise | Snapshot 296; trần 30 ngày cho snapshot destructive khi DB có dữ liệu CRM; điều hoà ADR 0007/DM-9.2 với CRM-14; đếm dòng `DETAIL` trong log PostgreSQL và cửa sổ log | Alarm copy-age OK; luật ghi trong ADR/DM; DB Migrate không gắn retain-until > 30 ngày; quyết định log PG có bằng chứng | Kiến trúc, Bảo mật | Now |
| N2 | [Ops] Session-start RED lines for measured-but-unhandled signals | `guard_runs.py`/khối đầu phiên: ALARM > 24 h, `main` đỏ > 12 h, merged-not-applied, drift tăng, RLS unallowlisted > 0, lượt lịch cuối > N ngày, repo bẩn; Delivery metrics kích bằng `workflow_run` + hiện tuổi số liệu | Mỗi điều kiện có test; một lượt chạy thật hiện đúng các đốm đỏ hôm nay | Giao hàng, Quy trình | Now |
| N3 | [Data] Clean the schema dump gates: TripPlanner replay, CRM partition keep rule, rule-g allowlist from owners.yaml | Baseline/thứ tự cho tp-021/026/034; luật keep partition `crm.audit_event_p*`; sinh allowlist rule g từ owners.yaml | Drift verdict sạch hoặc chỉ còn dòng đã chấp nhận; RLS unallowlisted = 0 | Kiến trúc | Now |
| N4 | [Data] RDS memory headroom: find the 02:00Z load, fix the cis-tenant catalog read, TripPlanner browse D3/D4 | Nguồn tải 02:00Z; đường đọc `v_tour_place`; D3 đọc theo khoá + cache, D4 nguồn burst; `pg_stat_statements.max` 20.000 + reset | FreeableMemory min > 200 MiB 7 ngày; `v_tour_place` < 10 % thời gian DB; browse p95 < 300 ms, 0 throttle ở W50 | Kiến trúc, Hạ tầng | Now |
| N5 | [LLM] Make AI cost reconciliation trustworthy (D6) and cover Anthropic and OpenAI | Sửa `llm_cost_reconcile` (acc1, connection tắt, Guardrail, góc acc3, ngưỡng %); đọc Cost Report/Costs API bằng khoá admin chỉ đọc; số dư credit trong gateway status | Ngày lệch 1.924 % bị gắn cờ; ≥ 90 % chi AI tháng 11 đối soát; có test cho từng lỗi đã thấy | AI, Hạ tầng | Now |
| N6 | [Docs] Source-of-truth sweep: AI architecture, entry pages, ops and security baseline | `ai-gateway.md`, llm-routes snapshot, Note ADR 0009 d5/d14, Register LLM01/02/budget, `docs/README.md`, `llms.txt`, OC-025, `job-kinds.md`, Dead Table Registry, finops.md, baseline SEC-01, drill index; lint cụm từ + kiểm repo trong `llms.txt` | Docs lint xanh với cụm từ mới; mọi trang trên có `last_reviewed` 12/2026; PR đổi route control buộc chạm `ai-gateway.md` | Liên lĩnh vực | Now |
| N7 | [DevOps] Repo guardrails for AA-Website and release-please hygiene | Ruleset, required checks, squash-only, pre-push cho AA-Website; thêm vào apps.json/guard_runs/ci_hygiene; CodeQL project-template; env `staging` Infra; tag Booking v0.19.0; release-please đỏ mở issue | Ruleset live; push thẳng `main` bị từ chối; tag v0.19.0 tồn tại; lỗi release-please tạo issue | Giao hàng, Bảo mật | Now |
| N8 | [Process] Count In Review in WIP and run one weekly human-review page | Trạng thái/nhãn `waiting:human`/`waiting:date`; `plan_sync --validate` đỏ khi vượt trần; trang duyệt tuần; dọn waiting/§2 với hạn | WIP (gồm In Review) ≤ trần; ≤ 6 chờ người; waiting không có dòng > 21 ngày không hạn | Quy trình, Sản phẩm | Now |
| N9 | [Process] Agent context diet: global and project CLAUDE.md, memory, Kiro decision | P5 + P11 | Không còn luật mâu thuẫn; memory ≤ ~60 rule; ngữ cảnh nạp sẵn giảm ≥ 15 KB; quyết định Kiro ghi lại | Quy trình | Now |
| N10 | [Security] Reset the permission allowlist and test it in CI | P7: reset `settings.local.json`, mẫu chung trong `settings.json`, test chặn lệnh ghi và `.tmp-session/`; commit hoặc bỏ thay đổi đầu phiên | Test CI xanh; 0 mẫu apply/merge/push/rm trong allowlist; repo gốc sạch đầu phiên | Bảo mật, Quy trình | Now |
| N11 | [UI] Fix trust-breaking defects before the first agency demo | Commercial Booking không mở được (RBAC); tour SYNTHETIC trên trang chủ TripPlanner công khai (tìm kiếm planner đã có ở AA-1200) | Hai lỗi không tái hiện trên Dev, có screenshot desktop/mobile | Sản phẩm | Now |
| X1 | [AI] TripPlanner and CRM provider resilience | Hop acc1 cho TripPlanner; bật enforce trần connection fail closed + dòng trần riêng cho TP; đưa TP/CRM vào drill failover | TP trả lời khi acc3 từ chối; vượt trần thì dừng; drill có kết quả cho 3 app | AI | Next |
| X2 | [Quality] Weekly golden-subset eval for s1_generate, T2 and T9 under a cost cap | 3-10 mẫu, trần 1 USD/tuần, ghi ledger, báo non-inferior tự động (cần duyệt ~4 USD/tháng) | 4 lượt tuần liên tiếp có kết quả + chi phí trong ledger | AI | Next |
| X3 | [Data] Pilot retention live: TripPlanner outbox redact, CRM floors, Booking/CRM/TP live check | GL-20; DRY RUN rồi live; quyết 11 dòng proposed | Bằng chứng xoá thật cho mỗi kind có ứng viên; GL-20 có proof | Kiến trúc, Bảo mật | Next |
| X4 | [Identity] Close the external Cognito pool after a dry run | Gỡ client không dùng, tắt self sign-up, rà 10 user (gồm 1 Gmail) | Pool không còn sign-up; CONTEXT TripPlanner khớp live | Bảo mật | Next |
| X5 | [FinOps] December C8: no-sponsorship scenario, shared showback, remaining tags | Bảng chi phí khi hết Lift + credit Anthropic; quy tắc showback `shared`; tag 18 secret; sửa free tier trong finops.md | C8 tháng 12 có bảng kịch bản; untagged + shared chưa showback < 30 % | Hạ tầng | Next |
| X6 | [Security] ASVS 5.0 L1 for CIS admin and Booking; fix Partner V6 | Tự đánh giá bằng đọc code; sửa 6 fail V6 Partner | Hai báo cáo ASVS; Partner V6 0 fail | Bảo mật | Next |
| X7 | [Process] One session record that generates the log, memory block, backlog line and tracker | P6; backlog README bỏ §5 | Chốt phiên ≤ 30 phút đo ở 3 phiên; backlog ≤ ~250 dòng | Quy trình | Next |
| X8 | [Ops] Activate core runbooks and close the drill index gap | Tech lead đọc 6 runbook lõi (`draft → active`); chạy rollback-booking + rollback-terraform; bảng ops README sinh từ front-matter | 6 runbook `active`; 2 runbook có `last_tested` + bằng chứng | Giao hàng | Next |
| X9 | [Security] Narrow agent role by default and label agent-delegated approvals | P9, GL-02 | STS phiên agent là role hẹp; audit row E2E có nhãn; Done-when có cột "chỉ người" | Bảo mật, Quy trình | Next |
| X10 | [Delivery] Flaky budget and quarantine for deploy-web and Partner E2E | Mục tiêu < 5 % đỏ không do code; nhãn quarantine có hạn; visual đỏ trên `main` mở issue; guard chung cho singleton test CIS | Tỷ lệ đỏ không do code < 5 % trong 28 ngày | Giao hàng | Next |
| X11 | [Process] Guard telemetry and ship-wave preflight | P2 + P8 | Log có ts/phiên/lane; PII guard có log; first-pass ship rate ≥ 7/9 | Quy trình | Next |
| X12 | [Product] Milestone forecasts and fixed pilot lines in the weekly report | baseline/forecast trong plan.json + tracker; PR-20 thêm cổng x/20, M-PILOT x/9, ngày dự kiến; sửa M-P2 | Validator cảnh báo forecast quá hạn; 2 kỳ PR-20 có 3 dòng | Sản phẩm | Next |
| X13 | [DR] Off-region copy of RDS snapshots | Copy hằng tuần sang us-west-2 (~2 USD/tháng) hoặc AWS Backup cross-region + Vault Lock; cần duyệt chi phí | Bản sao mới nhất < 8 ngày tuổi ở vùng thứ hai; restore thử một lần | Hạ tầng, Kiến trúc | Next |
| L1 | [Architecture] Degraded mode for add-ons when CIS or the database is down | Mỗi add-on 3-5 dòng hành vi; game day scale CIS api về 0 trong 10 phút | Game day ghi kết quả từng app | Kiến trúc | Later |
| L2 | [Docs] Split Booking, Partner and TripPlanner CONTEXT.md into a core page plus details | Theo mẫu CIS; nhịp Dead Table Registry hằng tháng | Mỗi lõi ≤ 300 dòng; dòng lịch registry | Sản phẩm, Kiến trúc | Later |
| L3 | [Academy] Operations module for the second key holder | Deploy, rollback, sự cố từ runbook | Module active, một người hoàn thành | Sản phẩm | Later |
| L4 | [Security] SBOM for Lambda zips and build provenance | syft cho zip TripPlanner; GitHub artifact attestation | Attestation trên release kế tiếp | Bảo mật | Later |
| L5 | [Infra] Replace the NAT instance per the allow-list design | Ổ root 8 GB, cân nhắc t4g.micro | NAT mới live, drift sạch | Hạ tầng | Later |
| L6 | [Docs] Doc status hygiene for owner and legal pages | Lint cảnh báo `draft` > 60 ngày ở audience owner/legal; đổi trang đã rà sang `active` | Số trang draft owner/legal giảm có số đo | Sản phẩm | Later |
| L7 | [AI] Broader PII scrub and judge/filter fences for real tenant content | Tên, địa chỉ, số giấy tờ; fence judge/filter; bộ trap lớn hơn | Trap set pass; chi phí trong ledger | AI | Later |

**Số issue mới đề xuất: Now 11 · Next 13 · Later 7 · tổng 31.**

### 7.2 Gộp vào issue đang mở (không tạo mới)

| Issue mở | Trạng thái | Thêm vào phạm vi / Done-when |
|---|---|---|
| AA-1004 (lean AWS model, Bedrock path) | In Review | Gói kiểm sau chuyển org 02-03/12; gỡ role reseller; addendum SEC-05; trang thoát acc1; role org sau 03/12; prod C7.2 khi tới go-live |
| AA-1117 (go-live gate) | In Review | GL-23 MFA staff, GL-24 fence E2E; GL-18/GL-19 được đặt; Booking restore drill GL-11 |
| AA-1111 (pre-pilot identity hardening) | In Review | Bật MFA admin CIS/Booking sau TOTP; apply Infra #935; chốt quyết định thay S286 D1 |
| AA-1110 (continuity pack) | In Review | Người giữ quyền thứ hai thử quyền thật, register `tested`; drill runbook-only; tabletop; kênh cảnh báo 2 |
| AA-1184 (ops calendar) | In Review | Dòng recurring: drill failover, red-team, đối chiếu ledger, drill rollback quý, rà runbook `untested`; mốc retention 31/12 và 03/2027; plan tay acc1/acc3 |
| AA-1185 (S295 audit sweep: mail) | In Review | DMARC tên miền công ty + TXT uỷ quyền báo cáo |
| AA-1183 (secrets register v2) | In Review | Xoay 2 token cục bộ RED; `last_tested` runbook secret-rotation |
| AA-1182 (state lock, RDS master, key ceremony) | In Review | Key ceremony trước dữ liệu pilot (GL-06); `use_lockfile`/`encrypt` cho root acc3 |
| AA-1173 (compliance readiness) | In Review | Bản ghi review bảo mật tháng đầu (OC-005); vòng triage 1.309 High Prowler |
| AA-1166 (ISMS/AIMS-lite) | In Review | Business owner ký gói; ngày luật sư |
| AA-1054 (gỡ ngoại lệ E2E ở go-live) | In Review | Fence E2E DRY RUN hằng tuần; `--apply` gắn GL-24 |
| AA-873 (detection baseline) | In Progress | Nêu giá GuardDuty trước khi bật cùng bước Organizations; CloudTrail hai bản tháng 12 |
| AA-1169 (T9 yield) | Todo | Hoàn tất (b); sửa dữ kiện atom nguồn bị panel chỉ ra |
| AA-1050 (claim instrument shadow) | Backlog | Shadow v7 trên bài pilot đầu, trần tháng |
| AA-1200 (planner search empty state) | In Progress | Tìm kiếm planner khớp chuỗi vô nghĩa (lỗi tin cậy M12a) |
| AA-1199 / AA-1201 (UI kit a11y, tokens) | In Progress / Backlog | Tương phản chữ, cỡ nav theo tư vấn UI/UX S300 |
| AA-881 (PG15 upgrade rehearsal) | Backlog | Giữ trigger 05/2027; không đổi |

## 8. Chưa kiểm và phương pháp

### 8.1 Chưa kiểm

- **Không có skeptic** cho Sản phẩm & tri thức và Quy trình người + agent; skeptic Giao hàng chỉ chạy một phần. Điểm hai
  lĩnh vực đầu chưa được thẩm định độc lập.
- **DB live** (không ECS exec theo luật chỉ đọc): retention Booking/CRM/TP, `retention_llm_cassette`, route control và
  setting prompt fence / fact guard hôm nay, dòng `shared.llm_cost_reconcile`, công tắc MFA admin và fence pilot từng app.
- **Tài khoản ngoài acc2** (acc1, acc3, acc4): budget, SCP, Identity Center, Billing Transfer phía payer; acc1 có hard stop
  ở trần hay không (ADR 0001a Note S279 nói không, AA-1126 nói Dev hard_stop: mâu thuẫn chưa giải).
- Lambda snapshot-expiry có xoá đúng hạn 08-11/12 các snapshot không tag hay không.
- PII trong log PostgreSQL (`DETAIL` của lỗi ràng buộc): truy vấn đếm bị timeout.
- Nguồn tải RDS lúc 02:00Z 01/12 và nguồn burst Lambda browse TripPlanner.
- Sentry live (connector chưa xác thực), giá trị SLO/burn live, tần suất `--no-verify` và override cổng; rollback TP Lambdas.
- Các cell SCRIPT lỗi trong run isolation probe đỏ 29/11 (pins, tp_pins_served...): chưa xác minh cùng nguyên nhân với
  file rules thiếu.
- Điều khoản dữ liệu Anthropic/OpenAI hiện hành, ngày áp dụng Art. 50(2) theo văn bản gốc, số dư và hạn credit Anthropic.
- Kết quả cuối ngày của lane AA-1169 (b) và CIS #1755 (AA-921); nội dung gói ISMS và báo cáo red-team (kho riêng tư).
- **Số tháng 11 chốt**: Cost Explorer còn sửa ~48 giờ; mọi số tháng 11 là ước tính, đọc lại sau 03/12.

### 8.2 Phương pháp

Bảy auditor chỉ đọc (mỗi lane một lĩnh vực, lĩnh vực "Quy trình người + agent" mới), skeptic kiểm lại khẳng định chính
(2 skeptic mỗi lĩnh vực cho Kiến trúc, AI, Bảo mật, Hạ tầng; 1 skeptic một phần cho Giao hàng), rồi một critic hợp nhất,
áp 4 quy tắc Q1-Q4 và kiểm live thêm lúc ~04:45Z 01/12: Infra #1099 đã apply (Terraform Apply Dev run 46577064524,
04:37Z), 38 alarm, alarm FreeableMemory OK; alarm snapshot copy-age vẫn ALARM; release-please Booking vẫn đỏ (run 00:29Z);
AA-Website 0 ruleset.

Không ghi repo ngoài thư mục audit này, không push/merge/deploy, không ECS exec, không Terraform apply, không ghi DB,
không ghi Linear/Jira/Notion, không gọi LLM trả phí. Linear chỉ đọc (list issues, 01/12). Chi phí đọc: 2 request Cost
Explorer (~0,02 USD), CloudWatch trong hạn mức miễn phí.

Lệnh và nguồn: `aws` describe/list/get (profile hạ tầng, us-west-1/us-east-1/us-west-2, lệnh một dòng); `gh api`
(branch protection, rulesets, environments, code-scanning, dependabot, secret-scanning, cache usage), `gh run/pr/release/
issue list|view`; `curl` `/health` + `/health/ready` công khai; chạy offline `tools/github` (310 test), `.claude/hooks`
(192 test), `ops_calendar.py status`, `golive_gate.py check`, `check_alarm_runbooks.py`, `check_docs_text.py`,
`check_frontmatter.py`, `plan_sync.py --validate`; `dig` TXT. Đọc: `docs/README.md`, `docs/ecosystem-architecture.md`,
`docs/adr/`, `docs/architecture/data-standards/`, `docs/architecture/db-schema-reference.md`, CONTEXT.md từng repo,
`docs/ops/` (calendar.yaml, go-live, runbooks, drills), `docs/security/`, `docs/legal/`, `docs/backlog/README.md` +
`tracker/plan.json`, `docs/audits/` S283-S300 (gồm capacity review S300, S299 cost history, S295 Well-Architected, S300
UI/UX advisory), `docs/sessions/` S283-S299, `skill/` (aa-session, aa-ship, aa-lessons + guards.md), `.claude/hooks/`,
`tools/`, `.github/workflows` của từng repo.

Chuẩn công khai: AWS Well-Architected (6 trụ, Generative AI Lens, SaaS Lens), DORA (State of DevOps 2024), OWASP ASVS
4.0.3/5.0 + Top 10 + LLM Top 10 2025, CIS AWS Foundations v3, CIS Controls v8, DAMA-DMBOK, NIST AI RMF 1.0, NIST CSF 2.0,
NIST SP 800-61r3, ISO/IEC 27001:2022 + 42001 (lite), ISO 22301, EU AI Act Art. 50, PDPL + NĐ 356/2025, FinOps Framework,
ITIL-lite, Google SRE, Kanban, Diátaxis, WCAG 2.2 AA, OpenSSF Scorecard.

**Điều chỉnh chính của critic** (lane → sau critic): Retention 3,5 → 3 (xoá thật 2/6 kind, cổng đúng là GL-20); Sizing
4 → 3,5 (Q2); Cost ledger AI 4 → 3,5 (Q2); Eval 3,5 → 3; Nhà cung cấp 3 → 2,5 (TP chỉ acc3, CRM chỉ acc1); Red-team
3,5 → 3 (Q1); Staff MFA 2 → 2,5 (ADR 0006c Accepted, CRM bắt buộc); Tenant 4 → 3,5 (pool external còn live); Secret
4 → 3,5; Chuỗi cung ứng 4 → 3,5 (Q3); Mạng 3,5 → 3 (Q4); Tag 3,5 → 3; Xu hướng chi phí 3,5 → 3; Đối soát ledger
3 → 2,5 (Q2); Budget giữ 4 nhưng đổi lý do; CI 4 → 3,5 (Q3); Deploy 4,5 → 4 (Q1, 7 workflow chứ không phải 8); Guard
bài học 4 → 3,5 (Q3). Sửa sự thật: #1759 đã merge; lỗi release-please Booking không do v3.4.0; nightly xanh 14 run / 13
ngày; `v_tour_place` thuộc pool cis-tenant; SLI browse trượt lần đầu ở W49; pháp lý 15 draft / 1 active / 1 superseded.

`tools/docs/aws_mask.py` không có trên `origin/master`; các lane và bản tổng hợp đã che tay. Báo cáo không chứa ID tài
khoản, ARN, e-mail hay tên/giá trị secret.

Tác nhân: Claude Code (subagent tổng hợp, chỉ đọc).
