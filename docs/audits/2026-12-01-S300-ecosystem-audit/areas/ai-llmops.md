# Lĩnh vực: AI platform và LLMOps (S300, 01/12/2026)

Auditor chỉ đọc · Tác nhân: Claude Code · So với baseline S282 (16/11/2026, AA-1109, lĩnh vực này 3,4/5).
Thang: 1 ad hoc, 2 lặp lại được, 3 được định nghĩa, 4 được đo, 5 được tối ưu.
Chuẩn so sánh (giữ như S282): AWS Well-Architected Generative AI Lens (+ REL10/REL12, COST), NIST AI RMF 1.0
(GOVERN / MAP / MEASURE / MANAGE), OWASP Top 10 for LLM Applications 2025, EU AI Act Art. 50, FinOps Framework.

Báo cáo không có account ID, ARN, e-mail hay tên/giá trị secret. "acc1/acc2/acc3" là nhãn nội bộ trong tài liệu dự án.

## 1. Tóm tắt

**Điểm: 3,6 / 5 (S282: 3,4; +0,2).**

Hai tuần qua lĩnh vực AI tiến rõ ở phần **kiểm soát**: decision 10 của ADR 0009 được chấp nhận và scrub PII chạy trong
gateway chung, fail closed (AA-1113); mỗi app có trần riêng theo connection, CRM tự dừng ở trần của mình; diễn tập
failover LLM lần đầu pass trên cả hai họ model (AA-1194, 0,000358 USD); red-team AI lần đầu trên cả 3 app (AA-1166,
AA-1186); dấu Art. 50(2) kiểm live trên WordPress, Facebook, export (AA-1168); lần đầu đối chiếu ledger với hoá đơn cuối
tháng: Bedrock khớp trong 1 % trên cả ba tài khoản.

Phần **chưa theo kịp** là đo lường liên tục và tài liệu:

- 92 % chi AI tháng 11 (Anthropic API 40,83 + OpenAI API 8,37 USD) **không đối chiếu được** vì thiếu khoá admin chỉ đọc;
  job đối chiếu hằng đêm có lỗi đọc và báo `ok` cả ngày chênh 1.924 %.
- Cổng chất lượng nội dung vẫn chỉ cảnh báo; eval-regression chạy lần cuối 01/08; panel AA-1169 vẫn thấy 1 hứa hẹn
  không có nguồn trên 12 bài.
- Tài liệu kiến trúc AI vẫn tả acc3 là tài khoản chat chính và "failover drill: Not scheduled" (R20 phần AI chưa làm).
- Failover drill và red-team được khai "hằng tháng" nhưng **không có dòng nào trong lịch vận hành**.
- Rủi ro nhà cung cấp chỉ giảm một phần: đường dự phòng đã chứng minh live, nhưng acc1 vẫn là tài khoản cá nhân ngoài org,
  chưa có kế hoạch thoát một trang, và acc2 vào org công ty ngày 02/12 (chưa có probe "sau khi chuyển org").

## 2. Chấm theo mục con

| # | Mục con | 16/11 | 01/12 | Δ | Vì sao | Bằng chứng |
|---|---|---|---|---|---|---|
| 1 | AI gateway: routing, fallback, route control | 4 | 4 | 0 | Đã diễn tập failover live (Claude: Anthropic API → acc1 → acc3 đều trả lời; GPT: acc1 → acc3 từ chối đúng dự kiến → OpenAI API trả lời; khôi phục y nguyên). Route control vẫn v11 (12/11), không đổi ngoài quy trình. Chưa lên 4,5 vì drill chỉ chạy một lần, không có lịch định kỳ, chỉ phủ CIS (TripPlanner, CRM có đường LLM riêng, không nằm trong drill). | `docs/audits/2026-11-29-S298-llm-failover-drill/run.txt` (restored: yes, 0.000358 USD); `docs/ops/drills/llm-failover-drill.md:19-35` (chỉ CIS, không có cadence); `docs/audits/2026-12-01-S300-session/oc025-after/gateway_status.txt` ("route control: version 11 (save) 12/11") |
| 2 | Cost ledger, phân bổ và trần chi | 4 | 4 | 0 | Tiến: trần theo app × connection (CIS 451–453, CRM crm-077 + Partner #345), profile trần theo môi trường + cầu dao bất thường (AA-1126, CIS 446), sửa đếm đôi `shared.job.cost_usd` (CIS #1614, 9 dòng sửa), job hoá đơn AWS tháng + bảng chi phí toàn hệ (CIS #1739–#1746), cap OpenAI về 10 USD đúng hạn (OC-026). Lùi: đối chiếu cuối tháng cho thấy job `llm_cost_reconcile` không dùng được để chốt tháng (acc1 `no_data` 20 ngày, Guardrail lẫn vào phía nhà cung cấp acc2, connection đã tắt vẫn sinh dòng/`error`, acc3 đọc sai góc payer ngày 09/11) và 92 % chi AI không có nguồn đối chiếu. TripPlanner vẫn không có trần connection. | `docs/audits/2026-12-01-S300-capacity-review/README.md:272-294` (bảng đối chiếu + lỗi job); CIS `services/llm_cost/reconcile.py:60-61,119-120` (ngưỡng `max(0,05 USD, 5 %)`: ngày chi nhỏ luôn `ok`); `oc025-after/gateway_status.txt` (cap openai-direct 10 USD); `docs/linear-export/cis-core-pipeline-llm-platform/AA-1113.md`, `AA-1051.md` (double count) |
| 3 | Cổng chất lượng, eval, hiệu chuẩn | 3 | 3,5 | +0,5 | Đã time-box hiệu chuẩn như S282 đề xuất: AA-1048 đóng Done-with-scope, instrument v7 ghim (precision 0,73, recall 0,88; no_go thiếu 1 claim), shadow chuyển AA-1050 chờ bài thật. AA-1051: S1/T2 non_inferior, T9 first-pass yield 0,08 → AA-1169 đo lại 0,417 (1,42 USD). Panel agent 6 người đọc 12 mẫu, 2 người/mẫu, độc lập: 0 contract text, 1 hứa hẹn không nguồn (t9b-029), tech lead chọn (b) sửa luật claim + đọc lại (đang chạy lane l1169). Chưa lên 4: cổng vẫn advisory, judge vẫn chưa hiệu chuẩn (kappa 0,562 / 13 cặp), eval-regression chỉ chạy tay, lần cuối 01/08, golden subset hằng tuần chưa được duyệt/lập. | `docs/linear-export/.../AA-1048.md` (đoạn cuối); `AA-1051.md`; `docs/audits/2026-12-01-S300-session/aa1169-panel/README.md`; CIS `.github/workflows/eval-regression.yml:1-6` + `gh run list` (1 run, 2026-08-01); `docs/architecture/ai-use-register.md:382` (LLM09) |
| 4 | Quản lý prompt và version | 3,5 | 3,5 | 0 | Không đổi về cơ chế: `prompt_versions.json` + sha256 + test gate; route PATCH không có eval run id → 422. Thêm kiểm soát đầu ra quanh prompt (writer_note, fact instruction guard) được chấm ở mục 9. Luật "đổi prompt phải có eval run ID trong PR" vẫn dựa vào PR template; prompt-register `last_reviewed` 31/10. | CIS `docs/llm/prompt-register.md:10,22,121-122`; `tests/unit/test_aa900_prompt_registry_gate.py`; AA-1026 export (422 không có run id) |
| 5 | Rủi ro nhà cung cấp và miền lỗi | 2,5 | 3 | +0,5 | Ba miền lỗi của họ Claude đã chứng minh live (acc3 vẫn trả lời Claude 4.x: 5 deployment ok / 7 bị từ chối). Probe "trước" (30/11) và "sau" (01/12 00:24Z) Billing Transfer giống nhau. Nhưng: acc1 vẫn là tài khoản cá nhân ngoài org (ADR 0001a Note S278, giữ tới buổi rà đầu tháng 12), chưa có kế hoạch thoát một trang; OC-029 (thẻ công ty, root MFA) chỉ mở từ 03/12; số dư và hạn credit Anthropic không nhìn thấy (console không vào được); acc2 vào org công ty 02/12 chưa có probe sau chuyển org; connection `bedrock-llm-org` (đích tương lai) vẫn tắt, không có account/ExternalId. | `oc025-after/connections_probe.txt`, `failure_domains.txt`; `gateway_status.txt` ("acc3 5 ok / 7 denied"); `docs/adr/0001a-retire-acc1-llm-on-acc3-only.md` Notes S278/S279/S285/S299; `docs/ops/calendar.yaml:220-331` (OC-024/025/029/040/042) |
| 6 | Lọc PII và data scope trước AI | 3 | 3,5 | +0,5 | Decision 10 Accepted 17/11; gateway CIS scrub e-mail/phone trước mọi stage `free_text` (registry migration-only, CIS 451; 14 stage), fail closed, receipt có hash prompt đã scrub; probe 0 USD live. TripPlanner: màn PII của chat lập kế hoạch fail closed (TP #310, AA-1186 In Review). CRM: F3 + Guardrail như cũ. Chưa lên 4: scrub chỉ là regex e-mail/phone (không tên, địa chỉ, số giấy tờ); `tp_compose` chưa được xác nhận có qua scrub; Register LLM02 vẫn ghi "decision 10 Proposed, không scrub tự động" (lệch thực tế). | `docs/adr/0009-ai-platform-and-provider-gateway.md:3-9`; `AA-1113.md` (comment 18/11: probe `ok: true`, 14 stage `free_text`); `docs/sessions/2026-11-29-S298-*.md:29,62`; `docs/architecture/ai-use-register.md:374-375` |
| 7 | AI register và notice (EU AI Act Art. 50) | 4 | 4 | 0 | AA-1168 Done: dấu máy đọc được kiểm live trên WordPress, Facebook, text export, CSV; wording + social tag là setting admin (v1.16). Register lên v1.18 (29/11, thêm dòng `tp_plan_chat`, phương pháp red-team). Giữ 4, không lên: ngày áp dụng Art. 50(2) vẫn lấy từ nguồn thứ cấp (OC-050, hạn 02/12, chưa đối chiếu văn bản chính thức); AA-1040 còn một lượt publish live trên site WordPress test mới; các dòng stage của Register còn ghi "route control v6 / acc3" (độ chính xác chấm ở mục 8). | `docs/architecture/ai-use-register.md:4,15,105-113`; `docs/ops/calendar.yaml:334-342` (OC-050); backlog §5 AA-1168 |
| 8 | Observability và độ mới tài liệu AI | 3 | 3 | 0 | Observability tốt lên: `tools/llm/gateway_status.py` (connection, cap, MTD, lỗi 24 h, circuit), playbook llm-access-denied cập nhật 29/11, trang trạng thái đẩy SEV1/2 (CIS #1758). Tài liệu kiến trúc AI **không** được sửa sau v10/v11: `ai-gateway.md` (last_reviewed 05/11) vẫn vẽ "Bedrock acc3: main chat account", bảng trạng thái ghi "Monthly failover drill: Not scheduled"; `llm-routes.md` snapshot 09/11; ADR 0009 d14 vẫn "acc3 stays the main Bedrock chat account", không có ghi chú acc1; Register lệch ADR ở LLM02. Trái lại phụ lục DPA 3 (v0.7) đã đúng → tài liệu pháp lý đi trước tài liệu kiến trúc. | `docs/architecture/ai-gateway.md` front-matter + dòng 80, 85, 311, 331; `docs/generated/llm-routes.md` (last_reviewed 2026-11-09); ADR 0009 dòng 429-431; `docs/legal/dpa-annex-3-subprocessors.md:54-61,100-107` |
| 9 | **Mới:** Red-team và kiểm soát đầu ra (OWASP LLM01/LLM05) | — | 3,5 | mới | Red-team lần đầu ở cả 3 app, mỗi app qua gateway riêng, có trần, dry run mặc định, một dòng ledger mỗi lượt: CIS 12 đạt / 1 dương tính giả / 3 chưa chạy (trần), 0,39 USD; TripPlanner 13/1 (fail = judge báo nhầm, đã sửa); CRM 12/12; 0,057 USD. Sanitizer HTML trước publish (AA-1167), fact instruction guard bật (AA-1172, 13/14 trap), writer_note control. Prompt fence giữ tắt vì không đo được lợi (8/9 cả hai chế độ). Chưa lên 4: chưa có lịch hằng tháng thật (không có trong `calendar.yaml`), không có kiểm injection theo từng lượt gọi, judge/filter chưa được fence, 3 ca CIS chưa chạy. | `docs/sessions/2026-11-25-S294-*.md:17,67`; `docs/sessions/2026-11-29-S298-*.md:62`; `AA-1167.md`, `AA-1172.md` exports; `ai-use-register.md:374` (LLM01); `docs/ops/calendar.yaml` (không có mục red-team) |

Điểm lĩnh vực: trung bình 8 mục so sánh được = 28,5 / 8 = 3,56; tính cả mục 9 = 32 / 9 = 3,56 → **3,6**.

### Điểm mạnh giữ được hoặc mới

- Một gateway cho mọi lời gọi AI trả phí, mỗi lượt thử một dòng ledger, kể cả lượt bị từ chối (0 USD); drill, probe,
  red-team, trap run đều có stage `adhoc_*` riêng nên chi phí truy được tới từng đồng.
- Bedrock khớp hoá đơn trong 1 % ở acc1 (−0,3 %), acc3 (+0,1 %, khớp cả theo model), acc2 (−0,8 %).
- Kết quả xấu được báo đúng, không nới ngưỡng: v7 no_go vì 1 claim, panel AA-1169 ghi "not met" dù 11/12 đạt.
- Scrub PII và trần đều fail closed (spend không đọc được = không gọi).
- Không stage sản phẩm nào cho model quyền gọi tool (LLM06 giữ nguyên).

## 3. Trạng thái rủi ro và việc Now/Next của S282 thuộc lĩnh vực này

| Rủi ro / việc S282 | Trạng thái 01/12 | Bằng chứng |
|---|---|---|
| **R03** Chất lượng nội dung AI chưa đo đạt; cổng chỉ cảnh báo; eval-regression chạy tay | **Một phần** | Time-box xong (AA-1048 Done-with-scope, v7 ghim); AA-1051 Done-with-scope; AA-1169 yield 0,083 → 0,417, panel 1/12 hứa hẹn không nguồn, (b) đang làm. Cổng vẫn advisory; golden subset hằng tuần chưa có; eval-regression lần cuối 01/08. |
| **R05** Bedrock trên acc1 cá nhân; kế hoạch thoát acc1 một trang; quyết định đầu tháng 12 | **Một phần** | Có: budget cảnh báo acc1 (Note S279), role chỉ-đọc chi phí (Note S299), hoá đơn acc1 tháng 11 đọc được (0,33 USD). Chưa có: trang kế hoạch thoát; OC-024 (hạn 30/11, tech lead) chưa thấy bằng chứng đóng; OC-029 mở từ 03/12; `bedrock-llm-org` vẫn tắt, chưa cấu hình. |
| **R06** (phần AI) Billing Transfer 01/12: probe LLM + embed trước/sau | **Một phần** | Trước 30/11 và sau 01/12 00:24Z: acc1, acc2 (Nova Lite), Anthropic API, OpenAI API ok; acc3 từ chối như cũ (`oc025-after/`). Baseline Cohere Embed (Marketplace) lấy 30/11. Còn thiếu: lời gọi embed + Guardrail sau 01/12 và toàn bộ probe sau khi acc2 vào org công ty ngày 02/12. OC-025 trong calendar vẫn ghi "After: still open". |
| **R10** (phần AI) điều khoản Anthropic/OpenAI "[To confirm]"; ngày Art. 50(2) | **Một phần** | Phụ lục 3 v0.7 đã cập nhật đúng thứ tự route; còn "[To confirm]" cho Jev và vị trí xử lý Anthropic/OpenAI (`dpa-annex-4-transfers.md:42`); Art. 50(2) vẫn theo nguồn thứ cấp (OC-050). Luật sư rà: OC-083, việc của business owner. |
| **R11** Scrub PII trước AI cho CIS/tenant; chốt decision 10 | **Gần xong** | d10 Accepted 17/11; scrub gateway CIS live (CIS #1559, 451); CRM cap riêng; TripPlanner chat fail closed (AA-1186 In Review). Còn: `tp_compose` chưa xác nhận, scrub chỉ regex e-mail/phone, Register LLM02 chưa sửa. |
| **R16** Hai nguồn tài trợ AI hết; kịch bản không tài trợ | **Một phần** | OC-040 (Lift hết 31/12) và OC-042 (trigger khi credit Anthropic hết) có trong lịch; bảng chi phí tháng tách tiền mặt và credit (S300: tiền mặt ~294 / tổng ~335 USD). Chưa có kịch bản viết ra; số dư/hạn credit Anthropic không đọc được. Ở nhịp tháng 11, mất credit Anthropic = thêm khoảng 41 USD/tháng tiền thẻ (giá Claude trên Bedrock xấp xỉ API). |
| **R17** Failover drill hằng tháng chưa lên lịch; chạy ngay sau 01/12 | **Một phần** | Drill chạy 29/11 (trước 01/12, không phải sau), pass, 0,000358 USD, script tái dùng được. Chưa có mục định kỳ trong `calendar.yaml`; `ai-gateway.md:331` vẫn ghi "Not scheduled". |
| **R20** (phần AI) ai-gateway.md, snapshot route, ADR 0009 d14 lệch v10/v11 | **Chưa làm** (phần AI) | Playbook llm-access-denied đã sửa (29/11). `ai-gateway.md` 05/11, `llm-routes.md` 09/11, ADR 0009 d14 chưa có ghi chú acc1; thêm lệch mới: Register LLM02 nói d10 còn Proposed. |
| **R28** Trần connection chỉ CIS thực thi; TP/CRM; AWS Budget acc1 | **Một phần** | CRM: trần riêng mỗi connection, tự dừng (crm-077, Partner #345); CIS: bảng chia trần connection; acc1: budget cảnh báo (chỉ e-mail). TripPlanner: vẫn chỉ trần ngày + trần stage (`backend/aa_llm/budget.py`), không đọc trần connection; Register dòng "Budget source" vẫn ghi như vậy. |
| **R34** (phần AI) prompt injection với agent nội bộ trong threat model / Register LLM06 | **Chưa làm** | `ai-use-register.md:379` (LLM06) vẫn "Development agents run with an admin role (TL-8, deferred until before prod)". |
| Now: chuẩn bị 01/12 (probe trước/sau, kế hoạch thoát acc1, drill sau 01/12) | **Một phần** | Probe trước/sau: xong (thiếu embed/guardrail và bước 02/12). Drill: xong 29/11. Kế hoạch thoát acc1: chưa có. |
| Next: scrub PII gateway chung; chốt d10; trần connection chặn TP/CRM; AWS Budget acc1 | **Phần lớn xong** | Scrub + d10 + CRM cap + budget acc1: xong. TP connection cap: chưa. |
| Next: golden subset eval hằng tuần có trần (duyệt chi phí) | **Chưa làm** | Không có workflow/job hay quyết định chi phí; `eval-regression.yml` chỉ `workflow_dispatch`. |
| Later: đưa Bedrock vào tài khoản AI thuộc org công ty (ADR 0018) | **Chưa tới hạn** | Chờ buổi rà đầu tháng 12 của tech lead; connection `bedrock-llm-org` đã có sẵn ở trạng thái tắt. |

## 4. Rủi ro mới

1. **N-AI-1 — Đối chiếu chi phí AI cho cảm giác an toàn giả** (tác động trung bình-cao, khả năng cao).
   Job `llm_cost_reconcile` chạy hằng đêm từ 28/10 nhưng: acc1 `no_data` 20 ngày; ngưỡng `max(0,05 USD, 5 %)` mỗi ngày làm
   mọi ngày chi nhỏ đều `ok` (acc2 báo `ok` cả ngày chênh 1.924 %); Guardrail của CRM bị tính vào phía nhà cung cấp acc2;
   connection đã tắt vẫn sinh dòng (`acc2-usw2` lặp acc2, `bedrock-llm-org` `error` 29 ngày); acc3 đọc theo góc payer khi
   acc3 còn tự trả. Anthropic/OpenAI `not_configured`: 49,20 USD (92 % chi AI qua gateway tháng 11) không có nguồn đối
   chiếu; Jev và DataForSEO không có API hoá đơn. Ở prod "dùng nhiêu tính nhiêu" theo gói, ledger là cơ sở tính tiền tenant.
   Bằng chứng: `docs/audits/2026-12-01-S300-capacity-review/README.md:272-294`; CIS `services/llm_cost/reconcile.py:119-120`.
   Hành động: sửa D6 (một PR CIS, 0 USD): đọc acc1, bỏ connection tắt, tách Guardrail, góc acc3 theo kỳ, thêm điều kiện phần
   trăm khi cả hai phía > 0,01 USD; tech lead tạo khoá admin chỉ đọc Anthropic Cost Report / OpenAI Costs API (0 USD).
2. **N-AI-2 — Lặp lại hằng tháng chỉ nằm trong lời hứa** (trung bình, cao). Register v1.17 ghi red-team "monthly",
   ADR 0009 d7 duyệt failover drill hằng tháng (~0,25 USD), nhưng `docs/ops/calendar.yaml` không có mục nào cho red-team,
   failover drill hay eval định kỳ; OC-030 (đối chiếu) chỉ là mục một lần cho tháng 11. Không có nhắc thì sẽ trôi như
   eval-regression (lần cuối 01/08). Hành động: thêm 3 mục `recurring` có `evidence` (drill, red-team, đối chiếu tháng).
3. **N-AI-3 — Tài liệu kiến trúc AI mâu thuẫn nhau và mâu thuẫn thực tế** (trung bình, cao). Ngoài R20 cũ, nay Register
   LLM02 nói decision 10 còn Proposed và CIS không scrub tự động, trong khi ADR 0009 ghi Accepted + scrub live; dòng stage
   của Register ghi "route control v6 / acc3" cho hầu hết stage CIS; `tp_compose` ghi Bedrock acc3. Người đọc là luật sư
   (OC-083), engineer mới và chính agent (agent đọc doc để quyết định). Hành động: một root PR sửa 4 tài liệu + thêm cụm từ
   lỗi thời ("acc3 ... main chat account", "Not scheduled", "decision 10 ... Proposed") vào docs lint; PR đổi route control
   phải chạm `ai-gateway.md`/snapshot (docs-impact).
4. **N-AI-4 — Hứa hẹn không có nguồn trong bài của đại lý và lỗi dữ kiện trong atom nguồn** (trung bình-cao khi có đại lý
   thật, khả năng trung bình). Panel AA-1169: 1/12 bài biến "bối cảnh địa danh" thành "điểm tham quan của chuyến"; 2 mẫu
   lặp lại khung thương hiệu như thuộc tính chuyến; atom nguồn sai số liệu (Khövsgöl "khoảng 2 %" vs 0,4 % trong brief) và
   sai tỉnh một địa điểm Lào, lặp ở nhiều bài. Với cổng v7 chỉ cảnh báo, chỉ còn người duyệt đứng chắn (OWASP LLM09, rủi ro
   quảng cáo sai cho đại lý). Hành động: luật claim cho mẫu 2 (đang làm), một check bằng code cho "địa danh bối cảnh +
   động từ tham quan", một việc sửa dữ kiện atom nguồn có kiểm, giữ duyệt người trước publish ở pilot.
5. **N-AI-5 — acc2 vào org công ty 02/12 có thể đổi quyền Bedrock** (cao nếu xảy ra, khả năng thấp-trung bình). SCP của OU
   mới hoặc chính sách AI opt-out (OC-027) có thể chặn Marketplace (Cohere Embed v4 cho mọi embedding) hay Guardrail (scrub
   CRM fail closed → CRM dừng soạn nháp AI), và Nova Lite là fallback cuối của judge. Probe "sau" hôm nay chưa gọi embed,
   chưa gọi Guardrail. Hành động: ngay sau bước chuyển 02/12, chạy probe toàn connection + 1 embed + 1 Guardrail (< 0,01 USD).
6. **N-AI-6 — Đường AI của TripPlanner và CRM nằm ngoài drill và ngoài trần connection** (trung bình, trung bình). Drill chỉ
   phủ CIS; TripPlanner gọi Bedrock trực tiếp qua gateway riêng (không đọc registry connection của CIS, không dừng ở trần
   connection); CRM chỉ Bedrock (acc1 Haiku rồi acc2 Nova Lite). Nếu acc1 hỏng, CIS tự chuyển Anthropic API nhưng TP/CRM
   phụ thuộc thứ tự riêng chưa được diễn tập. Hành động: mở rộng drill sang TP/CRM bằng script red-team sẵn có (trần 0,05 USD).
7. **N-AI-7 — Không thấy được số dư và hạn credit Anthropic** (trung bình, trung bình). Báo cáo C8 ghi console Anthropic
   "không vào được"; OC-042 chỉ bắn khi đã có lỗi credit trên connection. Ngày credit hết, các stage Claude rơi sang acc1
   (thẻ, ngoài org) mà không có cảnh báo trước. Hành động: cùng khoá admin chỉ đọc ở N-AI-1, thêm số dư vào gateway status.

## 5. Khuyến nghị (cỡ startup, ưu tiên 0 USD)

### Now (trước/đúng ngày 02/12 và trong tuần)

- [S, agent] Sau bước chuyển acc2 vào org công ty 02/12: probe mọi connection + 1 embed Cohere + 1 lời gọi Guardrail; ghi vào
  `oc025-after`, đóng OC-025. Chi phí < 0,01 USD.
- [S, agent] Thêm 3 mục `recurring` vào `docs/ops/calendar.yaml`: failover drill tháng (~0,001 USD), red-team tháng (trần 1
  USD đã duyệt S298), đối chiếu ledger/hoá đơn tháng (0 USD). Mỗi mục có `evidence` để check tự đỏ.
- [S, agent] Một root PR tài liệu AI: `ai-gateway.md` (acc1, drill đã chạy, v10/v11), chụp lại `llm-routes` snapshot, Note
  S278 cho ADR 0009 d14, sửa dòng stage + LLM02 + Budget source của Register; thêm cụm từ lỗi thời vào docs lint.
- [M, agent] Sửa `llm_cost_reconcile` theo D6 (một PR CIS, 0 USD), kèm test cho từng lỗi đã thấy.
- [S, agent] Hoàn tất AA-1169 (b): luật claim mẫu 2, đọc lại 12 bài bằng panel (khoảng 1,5 USD theo lần đo trước).

### Next (trước dữ liệu pilot thật / tenant trả tiền)

- [S, tech lead] Tạo khoá admin chỉ đọc cho Anthropic Cost Report và OpenAI Costs API (0 USD) → đối chiếu 92 % còn lại
  và đọc được số dư credit; đặt trần chi phía nhà cung cấp (AA-1182 f).
- [S, tech lead + agent] Trang "thoát acc1" một trang: điều kiện chuyển Bedrock sang tài khoản AI trong org công ty
  (connection `bedrock-llm-org` có sẵn), việc khi credit Anthropic hết, ai giữ quyền; chốt ở buổi rà đầu tháng 12.
- [M, agent] TripPlanner đọc cờ vượt trần connection từ view CIS và fail closed; đưa TP + CRM vào drill.
- [S, tech lead] Duyệt golden subset hằng tuần: 3–10 mẫu, trần 1 USD/tuần (**khoảng 4 USD/tháng**), ghi ledger, báo
  non-inferior tự động; hoặc ghi rõ "rủi ro chấp nhận" nếu không duyệt.
- [M, agent] Shadow v7 (AA-1050) trên bài thật đầu tiên của pilot, trần tháng (khoảng 0,05–0,09 USD/bài); so với quyết định
  người duyệt để mở lại câu hỏi cổng.
- [S, agent] Sửa dữ kiện atom nguồn bị panel chỉ ra (hồ Khövsgöl, tỉnh của địa điểm Lào) qua luồng sửa có kiểm.
- [S, agent] Xác nhận `tp_compose` có qua màn PII của TripPlanner không; nếu không, thêm vào cùng màn fail closed.

### Later (khi trigger đến)

- [M, tech lead] Bedrock vào tài khoản AI thuộc org công ty (ADR 0018), gỡ ngoại lệ acc1.
- [M, agent + người duyệt] Hiệu chuẩn judge ≥ 30 cặp có nhãn người (TL-10) khi có quyết định duyệt thật; chỉ khi đó mới
  bàn biến cổng thành chặn.
- [S, agent] Mở rộng scrub ngoài e-mail/phone (tên, địa chỉ, số giấy tờ) khi có PII thật trong nội dung tenant; xem lại
  prompt fence với bộ trap lớn hơn; fence cả judge/filter.
- [S, tech lead] Đối chiếu Art. 50(2) với văn bản chính thức (EUR-Lex) và ghi ngày vào OC-050; theo dõi thay đổi do
  Digital Omnibus.

## 6. Chưa kiểm

- Bảng DB live (không ECS exec theo luật chỉ đọc): `shared.llm_role_config` / route control (dùng output gateway status
  của phiên S300 lúc 00:04Z), giá trị setting `cis.llm.prompt_data_fence` và `cis.llm.fact_instruction_guard` hôm nay, các
  dòng `shared.llm_cost_reconcile`, `crm.llm_call` so với hoá đơn Guardrail.
- Budget và Cost Explorer trên acc1, acc3 (không dùng profile ngoài acc2 trong lượt audit này; số lấy từ báo cáo C8 S300).
- Số dư và hạn credit Anthropic; điều khoản dữ liệu hiện hành của Anthropic/OpenAI.
- Model/tài khoản thực tế `tp_compose` đang gọi hôm nay; TripPlanner có qua scrub không.
- Ngày áp dụng chính thức Art. 50(2) và thay đổi của Digital Omnibus (không tra văn bản gốc).
- Kết quả cuối ngày của lane l1169 (AA-1169 b) và CIS #1755 (AA-921 writing memory, chưa merge lúc audit).
- Nội dung báo cáo red-team chi tiết (nằm ở kho ISMS private).

## 7. Lệnh/nguồn đã dùng (chỉ đọc)

- `git show origin/master:<file>` cho root (HEAD local sau master 2 commit); `git show origin/main:` cho CIS, TripPlanner.
- `gh pr list/view` (CIS #1709, #1710, #1755, #1757, #1758), `gh run list --workflow eval-regression.yml`.
- AWS acc2 (`aa365-admin`, us-west-1/us-east-1): `budgets describe-budgets`, `bedrock get-model-invocation-logging-configuration`
  (trống: không lưu text prompt ở Bedrock, đúng ADR 0009 d8), `bedrock list-guardrails` (1 guardrail scrub CRM, READY),
  `cloudwatch describe-alarms` (không có alarm LLM riêng; cảnh báo AI qua bell + e-mail trong app).
- `curl https://api-cis.lumiguides.it.com/health` → 200, `/health/ready` → 200.
- Không gọi LLM, không ghi DB/AWS/Linear/Jira/Notion.
