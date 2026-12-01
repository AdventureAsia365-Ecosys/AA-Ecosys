# Lĩnh vực: Sản phẩm, quy trình và tri thức (S300, 01/12/2026)

Auditor chỉ đọc (Claude Code, lane product-knowledge). Không push, merge, deploy, ECS exec, ghi DB, Linear, Jira hay
Notion; không gọi LLM trả phí. Nguồn: repo gốc tại `07c917e4` (30/11 19:30 +07), Linear đọc trực tiếp 01/12 (team
AA_Ecosys, chỉ đọc), `gh` (PR, run), chạy offline các tool kiểm tài liệu. So với baseline
[S282 ecosystem audit](../../2026-11-16-S282-session/ecosystem-audit/README.md) (16/11, mục "Sản phẩm, quy trình và tri
thức" 3/5). Thang 1-5 giữ nguyên: 1 ad hoc, 2 lặp lại được, 3 được định nghĩa, 4 được đo, 5 được tối ưu.

Chuẩn so sánh (như S282): ADR 0019 + plan.json; AWS SaaS Lens; Kanban/DORA (WIP, small batches); Diátaxis; ISO 22301
(người chủ chốt); ISTQB acceptance / ITIL 4 service validation; PRINCE2 highlight report. Thêm cho UI/UX: WCAG 2.2 AA,
NN/g (theo báo cáo tư vấn S300).

## 1. Tóm tắt

- Điểm lĩnh vực **3,1 / 5** (16/11: 3,0). Tăng nhờ tài liệu (docs audit 401 bản ghi, lint cụm từ lỗi thời, freshness
  theo sự kiện, doc-impact trên PR, CONTEXT.md CIS từ 5.194 xuống 135 dòng) và nhờ cổng go-live có CI. Giảm ở kỷ luật
  backlog: hàng chờ người tăng mạnh.
- **Sản phẩm đã đủ code cho pilot hơn là dữ liệu cho pilot.** Cổng go-live 1/20 dòng đạt, cả hai ngày cổng (go-live,
  pilot data) chưa đặt; chỉ 3/892 tour đủ điều kiện bán (đo 30/11), chưa có thị trường hay đại lý pilot được nêu tên;
  bộ 30-50 tour pilot (gia-D8) chờ business owner từ S297.
- **Hàng chờ người là nút cổ chai mới:** Linear 15 issue In Review (16/11: 3), 6 In Progress; trần WIP 8 chỉ đếm In
  Progress nên 21 issue đã bắt đầu vẫn "trong trần". Danh sách waiting của tracker 51 dòng (16/11: 36), 29 dòng có từ
  S282 trở về trước.
- Tracker vẫn lệch ở chỗ khác: M-P2 vẫn 'later' dù R5 đã live với FORCE RLS; backlog §2 ghi PR-20 kỳ 7 "chưa đăng" trong
  khi log S299 ghi đã đăng (comment 10721).
- Bus factor vẫn là rủi ro số 1: đã có access register, checklist người giữ quyền thứ hai, continuity pack (AA-1110),
  nhưng mọi dòng register còn `template`; chỉ một danh tính người ở mọi repo (PR do `aa-agent[bot]` merge).
- Báo cáo tuần PR-20 giữ nhịp (kỳ 6 ngày 23/11, kỳ 7 ngày 30/11), có bảng kế hoạch-kết quả và bảng câu → bằng chứng;
  vẫn chưa có ngày go-live dự kiến hay trạng thái RAG theo milestone.
- UI/UX (tư vấn S300): CIS 3,2 · Booking 3,1 · CRM 2,9 · TripPlanner 3,5 · trang thương mại 4,1. Ba lỗi mất tin cậy cần
  sửa trước khi demo cho đại lý. Audit chi tiết từng trang chạy riêng; ở đây chỉ dẫn lại.

## 2. Bảng điểm mục con

| Mục con | 16/11 | 01/12 | Δ | Lý do | Bằng chứng |
|---|---|---|---|---|---|
| Độ đầy đủ sản phẩm so với ADR 0019 | 3 | 3,5 | +0,5 | R0-R4, R6 xong; R5 live (tp-025…tp-028, FORCE RLS, lead.submitted.v1); thêm mảng ngoài pha ADR: nguồn cung AA, giá theo đại lý, vai trò lean + My work, USD only, Monthly bills, trang thương mại (AA-Website). Catalogue 136 dòng (128 ở commit 16/11): 128 live, 4 beta, 3 planned, 1 retired; có trường `proven` nhưng chỉ 15/132 dòng live/beta mang bằng chứng. Còn thiếu: R7 (UX TripPlanner, slot S277-S280 đã qua), R8, M5 P0, AA-1148 (Content workspace CIS) Todo. | `docs/adr/0019-b2b-only-ecosystem-model.md:178-189`; `apps/AA-TripPlanner-Web/CONTEXT.md:734-749`; `docs/catalogue/features.yaml`; `docs/catalogue/README.md:45`; plan.json M-R7, M5, M-SUP |
| Sẵn sàng pilot | 3 | 3 | 0 | Được định nghĩa tốt hơn: cổng go-live 22 dòng (20 dòng + 2 ngày) với guard CI chạy mỗi thứ Hai và trên PR, runbook onboarding đại lý pilot + rào `is_pilot`, M-PILOT 9 tiêu chí. Nhưng tiến độ thật thấp: 1/20 dòng đạt (GL-10), GL-18/GL-19 chưa đặt nên guard chỉ cảnh báo; 3/892 tour bán được; chưa thị trường/đại lý pilot; M-PILOT 1/9; runbook `pilot-rehearsal` và `pilot-agency-onboarding` vẫn `untested`. | `python3 tools/ops/golive_gate.py check` 01/12: "1 of 20 lines met … go-live date not set, pilot data date not set"; Go-live gate run 46410415443 (30/11, schedule, success); `docs/ops/go-live/checklist.yaml`; `docs/ops/runbooks/pilot-rehearsal.md` (last_tested: untested); PR-20 kỳ 7 mục Rủi ro (3/892) |
| Backlog và kỷ luật WIP | 3 | 2,5 | -0,5 | Có cải tiến: validator drift milestone (AA-1118) trong Docs lint, ops calendar gom mọi việc có ngày (AA-1184), M-OD đã chuyển done. Nhưng: 15 In Review + 6 In Progress = 21 issue đã bắt đầu; trần 8 chỉ áp In Progress; In Review cũ nhất AA-1111 từ 16/11; waiting 51 dòng (36 ở 16/11), 29 dòng từ ≤ S282; backlog README 939 dòng (762 ở 16/11), §2 còn mục từ S259-S269; M-P2 vẫn 'later'; Plan sync workflow chưa từng chạy trong CI (chỉ dispatch, chờ key). | Linear `list_issues` 01/12 (In Review 15, In Progress 6, Todo 3, Backlog 14); `skill/aa-session/SKILL.md:71-74`; `python3 tools/linear/plan_sync.py --validate` = 0 lỗi (không bắt M-P2); `gh run list --workflow plan-sync.yml` rỗng; `wc -l docs/backlog/README.md` |
| Vận hành agent | 4 | 4 | 0 | Năng suất rất cao và có công cụ: ~950 PR merge 16-30/11 (root 268, CIS 216, Infra 221, Booking 98, Partner 98, TP 47, Website 2), 17 phiên S283-S299, delivery-metrics chạy lịch, ship_wave, ops calendar, re-assessment có cấu trúc (S294 ranked.json: pull_now 8, needs_tech_lead 10, blocked 21). Rủi ro cũ còn nguyên: một người duyệt cho nhịp này; danh sách "blocked" chủ yếu chặn bởi người. | `gh pr list --state merged --search merged:2026-11-16..2026-11-30`; `docs/sessions/` S283-S299; `docs/audits/2026-11-25-S294-session/reassessment/ranked.json` |
| Chất lượng và độ mới tài liệu | 3 | 3,5 | +0,5 | Docs audit S283 (401 bản ghi, 908 claim lỗi thời) → AA-1118, AA-1134 Done; lint `retired-phrases` (0 lỗi, 21 cảnh báo ở file agent); freshness theo sự kiện (AA-1132); doc-impact chạy trên PR; front-matter 360 trang 0 lỗi; 59 cặp `.vi.md`; CIS CONTEXT.md 135 dòng. Còn: `docs/README.md` quá hạn rà (28/10 + 30 ngày) và câu route LLM không đúng cho Claude (Anthropic API đi trước); `docs/llms.txt` chỉ nêu 3 app, thiếu AA-Partner và AA-Website; 209/254 trang `status: draft`; CONTEXT.md Booking 3.251 và Partner 3.818 dòng. | `python3 tools/docs/check_docs_text.py retired-phrases --mode warn`; `python3 tools/docs/check_frontmatter.py`; `docs/README.md:10,17-19`; `docs/llms.txt:3`; `wc -l apps/*/CONTEXT.md`; Docs lint/Docs impact runs 01/12 success |
| AA Academy và kit dự án mới | 2 | 2 | 0 | Thêm module L8 (playbook dự án mới, active 25/11). Đường Fundamentals vẫn 1/6 module (F3; F1, F2, F4, F5, F6 'planned'); chưa có module vận hành cho người thứ hai như S282 khuyến nghị. | `docs/learn/paths/fundamentals.yaml`; `docs/learn/modules/`; commit dc85883f (#1029) |
| Báo cáo cho bên liên quan | 4 | 4 | 0 | PR-20 đều tuần: kỳ 6 đăng 23/11 (comment 10687), kỳ 7 đăng 30/11 (comment 10721); có kế hoạch-kết quả, rủi ro, chi phí theo tháng, bảng câu → bằng chứng; đăng qua REST đứng tên tech lead sau duyệt. Chưa có: ngày go-live dự báo, RAG theo milestone, số dòng cổng go-live đạt. | `docs/audits/2026-11-30-S299-session/jira-drafts.md:17-20,41-90`; `docs/sessions/2026-11-23-S288-*.md:9,72` |
| UAT và bằng chứng | 4 | 4 | 0 | Mỗi phiên có state-snapshot, verify, jira-drafts kèm truy vết bằng chứng; S300 có audit UI/UX live (axe, LCP/CLS). AA-855 (UAT ghi hình) chuyển In Progress nhưng vòng UAT với người dùng nghiệp vụ thật chưa có; Booking admin không audit live được (phiên E2E hết hạn, cần MFA). | `docs/audits/2026-11-30-S299-session/`; `docs/audits/2026-12-01-S300-uiux-advisory/README.md:22-30`; Linear AA-855 In Progress |
| UI/UX (mới, chỉ dẫn lại) | - | 3,2 | mới | Trung bình 4 app (CIS 3,2, Booking 3,1, CRM 2,9, TripPlanner 3,5; trang thương mại 4,1 không tính). Nền tảng token/lint tốt; yếu ở accessibility (chữ vàng 2,3-2,5:1, nav 9,5-10 px), cỡ chữ không theo token, trang đầu quá dày; 3 lỗi mất tin cậy (Commercial Booking không mở được, tour SYNTHETIC đầu trang chủ TP công khai, tìm kiếm planner trả kết quả cho chuỗi vô nghĩa). Audit từng trang chạy riêng. | `docs/audits/2026-12-01-S300-uiux-advisory/README.md:34-56,196,265` |
| Bus factor và người chủ chốt | 1 | 1,5 | +0,5 | Đã định nghĩa: business owner là người giữ quyền thứ hai; access register (SEC-05), checklist người giữ quyền thứ hai, AA-1110 continuity pack. Chưa thực hiện: mọi dòng register `template` (GitHub org, management account, acc2, tài khoản LLM, root, tên miền, break-glass); TOTP của business owner chưa cài (AA-1111 chờ); diễn tập deploy/rollback chỉ bằng runbook chưa làm; commit 01/11-30/11 ở 7 repo chỉ có bot + một danh tính người. | `docs/security/access-register.md:38-66`; `docs/security/second-key-holder-checklist.md`; Linear AA-1110 In Review từ 28/11; `git log --since=2026-11-01 --format=%an` từng repo |

Điểm lĩnh vực: trung bình 9 mục con cũ = 28/9 = 3,11; tính cả mục UI/UX mới = 31,2/10 = 3,12. Làm tròn **3,1**.

## 3. Trạng thái rủi ro S282 thuộc lĩnh vực

| Rủi ro S282 | Trạng thái | Bằng chứng |
|---|---|---|
| R01 Bus factor = 1 | partial | BO-5 thành AA-1110 (In Review); business owner được chỉ định; register + checklist có; 0 dòng `tested`; TOTP business owner chưa cài; không có người commit thứ hai. `docs/security/access-register.md`; plan.json waiting (AA-1110, AA-1111) |
| R09 Không có cổng go-live duy nhất | partial | Cổng có: `docs/ops/go-live/checklist.yaml` 22 dòng, guard `tools/ops/golive_gate.py` + workflow Go-live gate (weekly + PR). Chưa: ngày go-live/pilot data; 1/20 đạt; GL-09 (giá/ảnh theo thị trường) không đo được vì chưa có thị trường pilot; M5 P0 chưa. |
| R15 Giao hàng phụ thuộc agent | not started | Trang "chạy không có agent" + diễn tập runbook-only nằm trong AA-1110 nhưng chưa làm; nhịp tăng lên ~950 PR/15 ngày. |
| R20 Tài liệu lệch | partial (phần lớn xong) | AA-1124 audit, AA-1118 + AA-1134 Done, lint retired-phrases; 0011a, 0009 d14, trang vào cửa đã sửa phần lớn. Còn `docs/README.md` (route Claude, quá hạn rà) và `docs/llms.txt` (thiếu Partner, Website). |
| R21 Tracker lệch | partial | Validator drift milestone trong Docs lint (AA-1118), M-OD done. Còn M-P2 'later'; chưa có baseline/forecast date (plan.json milestones không có trường nào ngoài id/name/window/status/criteria/risks); waiting/§2 lệch log (PR-20 kỳ 7); Plan sync CI chưa chạy lần nào. |
| R36 Phạm vi nở quá năng lực | worse | Không có luật "≥ 70 % slot cho tiêu chí pilot/prod" trong skill hay backlog (grep rỗng). Thêm app thứ năm (AA-Website), Monthly bills, compliance readiness, catalogue +8 dòng; M-PILOT/M-PRICE có hướng pilot, nhưng R7 và M5 P0 chưa bắt đầu. |
| R37 Catalogue không tách live Dev với đã chứng minh | partial | Trường `proven` (ngày + bằng chứng) có, test có (`tools/catalogue/test_catalogue.py:220-235`); 15/132 dòng live/beta mang nó. |
| R41 Academy 1/6 module | not started (cho mục tiêu khuyến nghị) | Thêm L8 (playbook dự án mới) thay vì module vận hành cho người thứ hai; Fundamentals vẫn 1/6. |

### Việc Now/Next/Later của S282 thuộc lĩnh vực

| Việc | Hạn | Trạng thái | Bằng chứng |
|---|---|---|---|
| Root PR sửa tài liệu lệch + lint cụm từ lỗi thời | Now | done (dư nhỏ) | AA-1118, AA-1134 Done; `check_docs_text.py retired-phrases` |
| Tạo issue BO-5; chỉ định người giữ quyền thứ hai | Now | partial | AA-1110 In Review; người được chỉ định nhưng chưa cấp/thử quyền |
| Nháp checklist go-live ~15 dòng làm tiêu chí M5 | Now | done | 22 dòng, guard CI; AA-1117 In Review |
| Sửa milestone plan.json | Now | partial | M-OD done; M-P2 vẫn 'later' |
| Một ngày go-live dự kiến (business owner) | Next | not started | GL-18/GL-19 "not set" |
| Độ phủ giá/ảnh cho thị trường pilot | Next | not started | GL-09 open; 3/892 tour bán được; gia-D8 chờ |
| M5 P0 (moved block, Deploy Prod, DB Migrate env prod) | Next | not started | plan.json M5 tiêu chí 1 `done: false` |
| Trang "chạy không có agent" + diễn tập với người thứ hai | Next | not started | AA-1110 |
| Trường proven cho catalogue | Later | partial (đã làm sớm) | 15/132 |
| Ngày baseline/forecast cho milestone | Later | not started | plan.json milestones |
| Academy: module vận hành cho người thứ hai | Later | not started | `fundamentals.yaml` |

## 4. Rủi ro mới

1. **Pilot không có hàng để bán** (tác động cao, khả năng cao). 3/892 tour đủ điều kiện bán (30/11); bộ tour pilot
   (gia-D8, 30-50 tour, 2-3 nước, nhà cung cấp thật) chờ business owner từ S297; chưa thị trường/đại lý pilot; ngày
   cổng chưa đặt nên guard không thể đỏ đúng lúc. Từ 15/12 cổng tự đỏ hằng tuần nếu GL-09/11/12/15 chưa đóng hoặc dời.
   Bằng chứng: PR-20 kỳ 7 mục Rủi ro; checklist GL-09 note; plan.json M-PRICE tiêu chí 3; waiting "Chủ doanh nghiệp | AA-1187".
2. **Hàng chờ người vượt trần WIP bằng đường vòng In Review** (cao, cao). 15 In Review (5 lần so với 16/11) phần lớn
   chờ bước tay của tech lead/business owner (TOTP, đăng nhập lần đầu, ký ISMS, duyệt TK ngân hàng thử, DMARC, MFA
   window). Trần 8 chỉ đếm In Progress. Hệ quả: việc "xong code" không thành Done, bằng chứng nguội, ngữ cảnh mất.
   Bằng chứng: Linear 01/12; `skill/aa-session/SKILL.md:71-74`; S294 ranked.json `blocked` 21 mục.
3. **Danh sách chờ và backlog §2 thành kho tồn** (trung bình, cao). 51 dòng waiting, 29 dòng ≤ S282 (ví dụ câu hỏi
   Sunny Cloud S260, video TripPlanner lên Drive, nháp Jira S262 đã đăng); §2 có mục S259-S269; checks dùng định dạng
   ngày lẫn lộn (`dd/mm` và ISO), còn dòng hạn 04/11, 18/11. Người đọc không biết việc nào còn thật.
   Bằng chứng: plan.json `waiting`, `checks`; `docs/backlog/README.md` §2.
4. **Tài liệu vào cửa cho agent sai** (trung bình, trung bình). `docs/llms.txt` (điểm vào agent) mô tả 3 app, không có
   AA-Partner và AA-Website; `docs/README.md` nói "chat model chạy Bedrock acc1 trước" (Claude đi Anthropic API trước)
   và quá hạn rà; lint retired-phrases không bắt "thiếu app". Effort S.
5. **CONTEXT.md của Booking (3.251 dòng) và Partner (3.818 dòng) quá dài** (trung bình, trung bình): tốn ngữ cảnh agent,
   khó rà, dễ lệch; CIS đã chứng minh cách tách (135 dòng).
6. **Trạng thái tài liệu mất nghĩa** (thấp, cao): 209/254 trang `status: draft`, kể cả trang business owner và pháp lý
   dùng; không phân biệt được trang đã duyệt.
7. **Lỗi UI làm mất tin cậy trước demo** (trung bình, cao): trang Commercial Booking không mở được (RBAC), tour test
   SYNTHETIC đứng đầu trang chủ TripPlanner công khai, tìm kiếm planner khớp chuỗi vô nghĩa. Nguồn: tư vấn UI/UX S300 Q1, Q2, M12a.

## 5. Khuyến nghị (cỡ startup, ưu tiên 0 USD)

### Now (01/12 - 14/12)

- [S, business owner + agent] Một buổi 30 phút: agent đề xuất sẵn 2-3 thị trường + 30-50 tour có nhà cung cấp; business
  owner chốt và đặt **pilot data date** (GL-19). Từ đó GL-09 đo theo thị trường mỗi tuần và vào PR-20. 0 USD.
- [S, agent] Đếm In Review vào trần WIP (hoặc trần riêng "chờ người" ≤ 6); một trang bước tay duy nhất gom mọi bước
  người của 15 issue In Review, mỗi bước có link + giá trị + thời lượng (theo mẫu hand-step); phiên mở bằng lượt hội tụ.
- [S, agent] Dọn waiting/§2: dòng đã xong → xoá kèm link bằng chứng; dòng còn thật → chuyển thành dòng ops calendar có
  owner + hạn. Thêm vào `plan_sync.py --validate`: waiting không có hạn và > 21 ngày là lỗi; checks chỉ nhận ISO date.
- [S, agent] Sửa M-P2 theo bằng chứng R5 (tp-025…tp-028, lead.submitted.v1) và tách phần còn lại (AA-855 vòng 2, trần AI
  theo tenant) thành tiêu chí riêng.
- [S, agent] Sửa `docs/llms.txt` và `docs/README.md` (5 repo app + Infra, route Claude/GPT đúng v10/v11, rà lại ngày);
  thêm kiểm "mọi repo trong `.claude/CLAUDE.md` WORKSPACE STRUCTURE xuất hiện trong llms.txt".
- [S, agent] Sửa 3 lỗi tin cậy UI (Q1, Q2 ≤ 1 ngày; M12a 2-3 ngày) trước buổi demo đại lý đầu tiên.

### Next (trước pilot data date)

- [S, business owner + tech lead] Thực hiện checklist người giữ quyền thứ hai: TOTP, GitHub org owner, Identity Center
  acc4, registrar; mỗi dòng register sang `tested`. Diễn tập deploy + rollback chỉ bằng runbook (AA-1110).
- [S, agent] PR-20 thêm 3 dòng cố định: cổng go-live x/20, M-PILOT x/9, ngày dự kiến (hoặc "chưa đặt, owner").
- [M, agent] Thêm `baseline`/`forecast` cho milestone trong plan.json, hiện trên tracker; validator cảnh báo khi forecast qua.
- [M, agent] Kit accessibility PR (CIS canonical rồi kit-sync) theo tư vấn S300.
- [S, agent] Chạy thật `pilot-rehearsal` và `pilot-agency-onboarding` trên đại lý thử, ghi `last_tested`.

### Later (khi có đại lý thật / theo trigger)

- [M, agent] Tách CONTEXT.md Booking và Partner thành lõi ≤ 300 dòng + trang chi tiết (theo mẫu CIS).
- [S, agent] Luật trạng thái tài liệu: trang có audience owner/legal để `draft` > 60 ngày thì lint cảnh báo; đổi các
  trang đã rà sang `active`.
- [M, agent] Academy: module vận hành (deploy, rollback, sự cố) từ runbook cho người thứ hai trước khi thêm module khác.
- [S, tech lead] Luật "pilot trước": ≥ 70 % slot mỗi phiên cho tiêu chí M-PILOT/M-PRICE/M5 tới đại lý thật đầu tiên;
  R7 (UX TripPlanner) sau pilot.
- [S, agent] Đẩy độ phủ `proven` cho các tính năng nằm trong luồng pilot (J-01..J-04) trước khi gửi thư pilot.

## 6. Chưa kiểm

- Nội dung comment Jira đã đăng (chỉ đọc bản nháp và log phiên); giao diện `/admin/docs` live.
- Từng issue In Review đã đủ Done-when hay chưa (chỉ đọc trạng thái và ngày cập nhật, không đọc comment Linear).
- Memory Notion; thời gian rảnh thực tế của business owner cho các bước tay.
- Độ phủ ảnh theo nước; tiêu chí M-R7 so với code.
- Người dùng nghiệp vụ thật (UAT vòng người dùng chưa diễn ra); Booking admin live (cần MFA, theo tư vấn UI/UX).
- `docs_freshness.py report` chạy local báo "Repos checked: none" (cần môi trường CI), nên không xác minh số trang cần rà
  theo sự kiện; chỉ đếm theo `review_every_days` (4 trang quá hạn).

Tác nhân: Claude Code. Không chứa ID tài khoản, ARN, e-mail hay tên/giá trị secret.
