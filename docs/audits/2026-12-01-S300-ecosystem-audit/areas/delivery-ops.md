# Audit S300 — Giao hàng và vận hành

Ngày 01/12/2026 (ngày đầu Billing Transfer; tài khoản hạ tầng vào org công ty ngày 02/12). Môi trường Dev, chưa có
khách thật, chưa có prod. Auditor chỉ đọc. Tác nhân: Claude Code (subagent).

Chuẩn so sánh (giữ như S282): DORA four keys + rework rate (State of DevOps 2024), AWS Well-Architected OPS06/07/08/10/11
và REL06/08, Google SRE (golden signals, SLO / error budget, blameless postmortem), ITIL-lite, OpenSSF Scorecard. Thang
1-5: 1 ad hoc, 2 lặp lại được, 3 được định nghĩa, 4 được đo, 5 được tối ưu. Mốc so sánh: audit S282 (16/11), lĩnh vực
"Giao hàng & vận hành" **3,2/5**.

## 1. Kết luận ngắn

- Điểm **3,7/5** (16/11: 3,2). Bước tiến lớn nhất là **đo được**: DORA năm chỉ số theo từng app có định nghĩa đã duyệt
  (Platform › Delivery, AA-1108/1125/1135), **auto-rollback** khi kiểm sau deploy đỏ ở cả 8 workflow deploy ECS (AA-1119
  web, AA-1193 API, có drill), Ecosystem status đủ P0-P2 + SLO/burn rate + incident record (AA-1140/1141/1142) và hôm nay
  thêm đẩy SEV1/2 (AA-1198, CIS 509 live), lịch vận hành một nguồn có check tự động (AA-1184), release-please chạy đều
  hằng tuần.
- Số DORA 28 ngày (02/11-30/11, Dev): CFR **1,7-9,6 %**, khôi phục p50 **0,6-5,9 giờ**, lead time p50 **0,1-2,0 giờ**,
  deploy CIS ~91/tuần. Booking có CFR cao nhất (9,6 %, 5 deploy job hỏng + 6 hotfix).
- Phần chưa theo kịp: vẫn **một người trực, một kênh cảnh báo** (topic page có 0 người nhận, đẩy SEV của AA-1198 đi vào
  đúng kênh e-mail cũ); 11/28 runbook `untested`, mọi runbook trừ một vẫn `draft` (tech lead chưa đọc); drill
  runbook-only và tabletop (AA-1110) chưa chạy; vẫn 1 postmortem.
- Sáu lỗi mới tìm thấy hôm nay: repo **AA-Website không có branch protection / ruleset / pre-push** dù push lên `main` là
  deploy site công khai; cron GitHub ở repo gốc chỉ chạy **~3 lần/ngày** thay vì mỗi giờ (trang Delivery cũ tới ~13 giờ);
  **release-please Booking đỏ** từ 01/12 00:29Z (0.19.0 merge nhưng không tag); test CIS **rò trạng thái** giữa test
  (PR sửa #1759 còn mở); TP `main` visual đỏ ~18 giờ không có issue; Actions cache repo gốc và CIS chạm trần 10 GB.

## 2. Bảng điểm mục con

| Mục con | 16/11 | 01/12 | Δ | Lý do | Bằng chứng |
|---|---:|---:|---:|---|---|
| CI pipeline và kiểm soát merge | 4 | 4 | 0 | Cộng: TripPlanner có merge queue + `strict=true` (AA-1119), giờ 4/4 repo app có merge queue (CIS 476 lượt vào hàng / 7 lần bị đẩy ra; Booking 184/2; Partner 217/4; TP 13/0), required checks 6-11 mỗi repo; pre-push ở 6 repo; ship tools 310 test xanh offline. Trừ: repo mới **AA-Website** (29/11) không branch protection, không ruleset, không pre-push, cho phép merge commit, 3/5 commit đầu đẩy thẳng `main`; `enforce_admins=false` ở mọi repo; Infra cho OrganizationAdmin bypass (mode pull_request); repo gốc không có CI bắt buộc ngoài Catalogue guard. | `gh api .../branches/<default>/protection` (CIS 10 check, Booking 9, Partner 11, TP 6, tất cả strict); `gh api .../rulesets` (Website `[]`); `git -C apps/AA-Website config core.hooksPath` rỗng; `python3 -m unittest discover` trong `tools/github` (310 OK); summary Delivery `merge_queue` |
| Deploy an toàn | 4 | 4,5 | +0,5 | Kiểm sau deploy (verify/release) đỏ → **tự rollback** về revision trước + mở issue, ở 8 workflow deploy ECS (CIS api/admin, Booking api/admin, Partner api/web, TP web); drill thật S297: Booking, CRM, CIS đều `ROLLED BACK`, health trả commit cũ, issue mở rồi đóng (Booking #346, Partner #412, CIS #1732). Pass rate verify 98,4-100 %. Còn hở: visual là report-only theo thiết kế, nên TP `main` đỏ visual từ 30/11 10:35Z không rollback và **không mở issue** (job report chỉ đọc verify/release); TP Lambdas chưa kiểm có rollback tự động. | `grep "Roll back after a red"` trong `.github/workflows/deploy-*.yml` của 4 repo; TP `deploy-web-dev.yml` dòng 372-379, 423-436; run TP 46401477162 (Visual failure, rollback skipped); session S297 dòng 29, 36; summary `verify.pass_rate` |
| Luồng kiểu DORA | 3 | 4 | +1 | Đo thật: collector root lưu sự kiện thô 400 ngày, tính 5 chỉ số + rework theo định nghĩa tech lead duyệt S282, hiển thị kèm n, báo DEV-01/DEV-03 cùng nguồn. 28 ngày: CIS CFR 2,45 % (9/367), khôi phục p50 1,26 h; Booking 9,57 % (11/115), 0,91 h; Partner 4,0 %, 3,72 h; TP 8,33 %, 5,89 h; Infra 8,11 %, 4,93 h; root 1,74 %, 0,60 h. ~2.046 PR merge / 28 ngày (S282: ~2.800 / 30 ngày). Trừ: cron "mỗi giờ" thực tế ~3 lần/ngày (bản tóm tắt đọc lúc 04:30Z 01/12 là của 30/11 15:25Z); AA-Website ngoài `apps.json`; DEV-01/03 `status: partial`; mọi số là Dev. | `s3 .../docs-reader/delivery/summary.json` (generated_at 2026-11-30T15:25:37Z, window 28 ngày); `gh run list -w delivery-metrics.yml` (3 run/ngày 24-30/11); `delivery-metrics.yml` dòng 38; `docs/guides/delivery-metrics.md` §3; `tools/delivery/apps.json`; `docs/reports/catalog.yaml` DEV-01 dòng 1831-1845 |
| Chiến lược test và coverage | 3 | 3,5 | +0,5 | Cộng: TP có sàn coverage 90 % (đo 90,31 %); nightly integration random-order CIS **xanh 15 đêm liền** từ 17/11 (sửa CIS #1551 S283); smoke vai admin trong CI (CIS #1682, 71 route); admin route check nay render dữ liệu thật thay vì 503 (AA-1198) và đã chứng minh bắt lỗi render cài sẵn. Trừ: test CIS `test_aa859_main_pool_gauge` rò `READER._pool` làm đỏ merge queue của #1757 (sửa ở #1759, còn mở); test kéo-thả cảm ứng 390 px của TP planner vẫn flaky; sàn ratchet CIS đứng 85 % từ 22/10 (goal 90 chỉ cảnh báo); flaky theo collector: CIS "Deploy Dev result" 6 lần lật, Partner "Studio UI smoke" 4; Partner E2E Dev 16,7 % đỏ. | `gh run list -w nightly-integration.yml` (17/11-30/11 success); `.tmp-session/S300/l1181/pr-body-testfix.md`; PR CIS #1759 OPEN; TP `backend/.coveragerc` `fail_under = 90.0`; `apps/AA-CIS-App/.github/coverage-ratchet.json`; summary `flaky`, `ci.workflows` |
| Observability | 3 | 3,5 | +0,5 | Cộng: 37 alarm + 22 rule EventBridge live (58 dòng trong alarms.md, mọi link runbook resolve), tag Severity page/ticket + topic page + alarm "SNS giao thất bại" (AA-1171); Ecosystem status P0-P2: SLO 99,5 % cho 4 app, burn 1 h × 14,4 / 6 h × 6, burn drill 300×503 bắt `slo-fast-cis` 38,5×; external checks 8/8 host (chạy từ worker từ S293, cron Actions chỉ là phụ); incident record; hôm nay AA-1198: đẩy SEV1/2 vào chuông admin + e-mail, nguồn Actions cache, khai báo sự cố live (incident #1 SYNTHETIC, 14 dòng timeline). Trừ: topic alerts **1** người nhận e-mail, topic page **0**; đẩy SEV đi cùng kênh đó; alarm `snapshot-expiry-copy-age` ở ALARM từ 29/11 chưa ai xử lý; chưa tracing xuyên app (OTel giữ off theo quyết định chi phí). | `aws cloudwatch describe-alarms` (36 OK, 1 ALARM); `aws events list-rules` (22); `aws sns list-subscriptions-by-topic` (alerts: 1 email, page: 0); `infra/AA-CIS-Infra/accounts/aa365/alert_severity.tf` dòng 1-40, 140-175; `tools/docs/check_alarm_runbooks.py` ("58 alarm rows, every runbook link resolves"); `docs/linear-export/.../AA-1142.md` dòng 57-58; `docs/audits/2026-12-01-S300-session/aa1198/README.md`; `/health/ready` CIS schema 509, git_sha 23c73bc8 (= #1758) |
| Vận hành: runbook, drill, sự cố, người trực | 2,5 | 3 | +0,5 | Cộng: lịch vận hành một nguồn 63 dòng, `check` + chuông đỏ trên Compliance + .ics (AA-1184; `status` hôm nay: 2 quá hạn, 10 sắp tới); cổng go-live 20 dòng có check hằng tuần (AA-1117, 1/20 đạt, chưa có ngày); trang "chạy không có agent" 223 dòng + kịch bản drill runbook-only + tabletop (AA-1110 gói liên tục, S297); drill failover LLM 29/11 PASS (AA-1194); playbook LLM theo route v10/v11 (last_tested 29/11); ops README hết câu "LLM trên acc3"; lint cụm từ lỗi thời. Trừ: 11/28 runbook `untested` (rollback-booking, rollback-terraform, crm-keys, chat-alert-channel...), chỉ rollback-cis `active`, còn lại `draft` (tech lead chưa đọc); bảng runbook trong ops README nói rollback-ecs "draft, UNTESTED" trái front-matter `last_tested: 2026-11-02`; drill index thiếu 3 drill auto-rollback S297, burn drill S292, khai báo sự cố S300; runbook-only drill và tabletop chưa chạy; một người trực; 1 postmortem (29/10); lịch vận hành không có dòng drill failover hằng tháng hay tabletop. | `grep last_tested docs/ops/runbooks/*.md`; `docs/ops/README.md` dòng 17, 62-95; `docs/ops/drills/README.md` (bảng + "Not drilled yet"); `python3 tools/ops/ops_calendar.py status`; `python3 tools/ops/golive_gate.py check`; `docs/ops/incident-response.md` dòng 17; `docs/ops/postmortems/README.md`; `docs/backlog/README.md` dòng 29, 208 |
| Guard mã hoá bài học | 4 | 4 | 0 | Cộng: `guards.md` 178 dòng (bài học đã thành guard, tách khỏi sổ); hook 192 test xanh, ship tools 310 test xanh; ship tool thêm khoá theo PR, guard nhánh đã merge, đợi PR (root #1028); change guard warn ở 5 repo app (AA-1136, OC-065 quyết block/warn từ 02/12). Trừ: `lessons.md` 495 → **670** dòng, dòng "Guard: none" 67 → **162**: sổ phình nhanh hơn tốc độ chuyển thành guard. | `wc -l skill/aa-lessons/{lessons,guards}.md`; `grep -c "Guard: none"`; `python3 -m unittest discover` trong `.claude/hooks` (192 OK); `git log tools/github` từ 16/11 |
| Release và truy vết | 2 | 3 | +1 | Cộng: release PR merge mỗi tuần ở 4 app (W47 17/11, W48 22/11, W49 29/11, W49b 30/11; CIS 0.19 → 0.23, Booking 0.15 → 0.19, Partner 0.12 → 0.16, TP 0.15 → 0.19), là dòng lịch OC-002; `/health` CIS 0.23.0 khớp tag mới nhất. Trừ: release-please **Booking đỏ** 01/12 00:29Z ("Resource not accessible by integration" khi tạo release) ngay sau bump `create-github-app-token` v3.3.0 → v3.4.0 (#358): PR 0.19.0 (#354) merge nhưng giữ nhãn `autorelease: pending`, không có tag v0.19.0; không có cảnh báo nào ngoài khối đầu phiên; release notes cho người ngoài kỹ thuật vẫn là CHANGELOG. | `gh pr list --label "autorelease: tagged"` 4 repo; `gh release list`; `gh run view 46545588517 -R .../AA-Booking --log-failed`; `git show ccfafcb9 -- .github/workflows/release-please.yml`; `curl /health` (CIS 0.23.0, Booking 0.18.0) |

Điểm lĩnh vực = trung bình 8 mục con = 29,5 / 8 = **3,69 → 3,7** (16/11: 3,2).

## 3. Trạng thái rủi ro và kế hoạch S282 thuộc lĩnh vực này

| Rủi ro / việc S282 | Trạng thái | Bằng chứng |
|---|---|---|
| R12: runbook/playbook lệch thực tế (12/25 null, playbook không có acc1, ops README "acc3", drill index thiếu) | **Một phần.** Đã sửa: playbook llm-access-denied (route v10/v11, last_tested 29/11), ops README dòng 17, lint cụm từ lỗi thời (`check_docs_text.check_retired_phrases`), rollback-ecs/tp-lambda/vercel có last_tested 02/11. Còn: 11/28 `untested`; bảng trong ops README trái front-matter; drill index thiếu S292/S297/S300; 4 runbook quan trọng chưa ai chạy thử theo trang (rollback-booking, rollback-terraform vẫn untested; secret-rotation last_tested 18/10 dù S297 có xoay key). | `docs/ops/README.md` dòng 17, 64-87; `docs/ops/runbooks/*.md` front-matter; `tools/docs/check_docs_text.py` dòng 241 |
| R14: một người trực, một kênh cảnh báo | **Chưa làm (hoãn có chủ đích).** Tech lead hoãn kênh thứ hai (S294: "sau dùng một hộp thư công ty"). Đã có nền 0 USD: topic page (0 người nhận), kênh Slack qua Amazon Q Developer trong Terraform nhưng tắt (Infra S297), runbook chat-alert-channel `untested`, dòng GL-05 trong cổng go-live. | `aws sns list-subscriptions-by-topic` (1 / 0); `docs/backlog/README.md` dòng 34, 305; `docs/ops/go-live/checklist.yaml` GL-05 |
| R15: phụ thuộc agent, chưa có trang "chạy không có agent" | **Một phần.** Trang `run-without-agent.md` (223 dòng, draft) + kịch bản drill runbook-only; chưa có lượt chạy nào của người khác agent. | `docs/ops/run-without-agent.md`; drill index hàng "yyyy-mm-dd (to fill)" |
| R23: nightly integration flaky | **Xong** cho nightly (15 đêm xanh liên tiếp từ 17/11). Lớp lỗi cùng họ mới xuất hiện ở unit shard (rò trạng thái, #1759 mở). | `gh run list -w nightly-integration.yml`; PR CIS #1759 |
| R24: chưa đo DORA, hầu như không postmortem | **Phần lớn xong.** DORA đo theo app (5 chỉ số + rework), có định nghĩa và guide; postmortem vẫn 1 bản (29/10), chưa có sự cố Dev nào > 30 phút được viết lại; DEV-01 `partial`. | `docs/guides/delivery-metrics.md`; summary.json; `docs/ops/postmortems/README.md` |
| R31: TripPlanner kém chuẩn CI | **Xong.** Merge queue (ruleset AA-1119), strict, coverage 90 %. Còn visual planner flaky (đỏ `main` 30/11). | `gh api .../AA-TripPlanner-Web/rulesets`; `.coveragerc`; run 46401477162 |
| R32: smoke/visual sau deploy đỏ vẫn để bản lỗi chạy | **Xong cho verify/release** (8 workflow, có drill); visual chủ ý report-only và hiện không mở issue. | như mục "Deploy an toàn" |
| R40: release-please bỏ quên | **Xong về nhịp** (4 vòng merge, OC-002 hằng tuần); **lỗi mới**: Booking release-please đỏ 01/12, thiếu tag v0.19.0. | `gh release list`; run Booking 46545588517 |
| R13 (phần drill): tabletop bảo mật, thử break-glass bởi người thứ hai | **Chưa làm.** Kịch bản tabletop đã viết (`drills/security-tabletop.md`), chờ buổi với chủ doanh nghiệp (AA-1110 In Review). | drill index "Not drilled yet"; backlog dòng 29 (e) |
| Now: sửa nightly flaky; thêm dòng "gate nightly 7 ngày" và "repo bẩn" vào khối đầu phiên | **Phần lớn xong.** Nightly xanh; `guard_runs.py` + `ci_hygiene.py` + `ops_calendar.py status` trong khối đầu phiên (skill aa-session dòng 48-54, 83-86). Nhưng `guard_runs.py` / `ci_hygiene.py` chưa có AA-Website. | `skill/aa-session/SKILL.md`; `tools/github/guard_runs.py` dòng 29 |
| Now (phần giao hàng): một root PR sửa tài liệu lệch + lint cụm từ lỗi thời | **Phần lớn xong** (xem R12). | như R12 |
| Next: kênh cảnh báo thứ hai, engineer dự phòng, trang chạy không có agent + diễn tập | **Một phần** (trang có, kênh và diễn tập chưa). | như R14, R15 |
| Next: chạy thử 4 runbook quan trọng | **Một phần.** rollback-ecs chạy qua game day + auto-rollback drill; rollback-booking, rollback-terraform, secret-rotation chưa chạy theo trang. | front-matter runbook |
| Next: TripPlanner lên chuẩn CI; smoke đỏ thì rollback hoặc báo | **Xong** (AA-1119, AA-1193). | như R31, R32 |
| Later: đo DORA hằng tháng bằng script 0 USD; postmortem 1 trang | DORA **làm sớm, xong** (theo giờ, 0 USD); postmortem chưa. | như R24 |
| Later: quyết định giữ hay tắt release-please | **Đã quyết giữ**, merge hằng tuần (memory release-please weekly, OC-002). | `docs/ops/calendar.yaml` OC-002 |

## 4. Rủi ro mới

1. **AA-Website không có kiểm soát merge** (tác động trung bình, khả năng trung bình). Repo public tạo 29/11, `main`
   không branch protection, ruleset rỗng, không `core.hooksPath`, cho phép merge commit; mỗi push lên `main` chạy
   Deploy (S3 sync `--delete` + invalidation) cho site thương mại công khai. CI tốt (site rules, CSP headless, lean,
   gitleaks) nhưng không bắt buộc; header CI ghi "Required checks are the tech lead's branch-protection call". Repo cũng
   nằm ngoài `apps.json` (DORA), `guard_runs.py`, `ci_hygiene.py` REPOS.
   Hành động (0 USD, S): ruleset "no force-push, no deletion" + required checks `site`, `browser`, `lean`, gitleaks;
   chỉ squash; `.githooks/pre-push`; thêm vào 3 danh sách repo.
2. **Cron GitHub ở repo gốc bị bỏ phần lớn** (tác động trung bình, khả năng cao). Delivery metrics cron `17 * * * *`
   chỉ chạy 3 lần/ngày (24-30/11), External checks cron mỗi 15 phút cũng 3-4 lần/ngày. Trang Delivery cũ tới ~13 giờ
   trong một ngày deploy dày (S300). External checks đã có đường chạy từ worker (S293) nên ít ảnh hưởng; Delivery
   metrics không có đường dự phòng.
   Hành động (0 USD, S): kích collector bằng `workflow_run` khi các workflow deploy hoàn tất (hoặc `repository_dispatch`
   từ job CIS), giữ cron làm lưới; guard so số run thực tế với cron khai báo; sửa chữ "hourly" trong guide.
3. **release-please Booking hỏng sau bump Dependabot** (tác động thấp, khả năng cao). `create-github-app-token`
   v3.4.0 (#358) rồi lần tạo release 0.19.0 trả "Resource not accessible by integration"; ba repo còn lại chưa chạy tạo
   release dưới v3.4.0 nên có thể hỏng ở vòng sau (CIS #1756 0.24.0 đang mở). Không có issue tự động.
   Hành động (S): xem lại quyền token v3.4.0 (`permission-contents: write`, có thể cần thêm quyền), chạy lại để tag
   v0.19.0; workflow release-please đỏ → mở issue như nightly-red.
4. **Rò trạng thái giữa test unit CIS** (tác động trung bình, khả năng trung bình). Singleton tiến trình
   (`READER._pool`) không được trả lại sau test lifespan; chỉ lộ khi chia shard đặt hai file cùng worker → merge queue
   đỏ ngẫu nhiên. PR #1759 sửa + autouse fixture cho đúng singleton này.
   Hành động (S): merge #1759; thêm một test meta chạy cặp file ngẫu nhiên / kiểm mọi singleton module-level đã biết
   được khôi phục; ghi bài học có Guard.
5. **Vòng "cảnh báo → hành động" lỏng cho mức ticket** (tác động trung bình, khả năng trung bình). Alarm snapshot
   copy-age ở ALARM từ 29/11 (3 ngày), TP `main` visual đỏ ~18 giờ không có issue, issue #699 (cache > 8 GB) mở 20 ngày.
   Hành động (0 USD, S): alarm ticket ở ALARM > 24 giờ và workflow `main` đỏ > 12 giờ thành dòng đỏ trong khối đầu phiên
   và mục SEV3 trên Ecosystem status; job report của deploy web cũng mở issue khi visual đỏ trên `main`.
6. **Actions cache chạm trần** (tác động thấp, khả năng cao). Repo gốc 10,0 GB / 171 cache, CIS 9,97 GB / 92 cache;
   GitHub xoá cache cũ nhất, kể cả kho sự kiện của Delivery metrics (khi mất thì collector tải lại toàn bộ ngày).
   Hành động (S): rà key cache lớn nhất ở repo gốc (`ci_hygiene.py` top key), dọn cache PR/queue, giảm cache main trùng.
7. **Deploy web flaky** (tác động thấp, khả năng cao). Tỷ lệ đỏ 28 ngày: Partner Deploy Web Dev 18,4 %, TP Deploy Web Dev
   15,9 %, CIS Deploy Admin Dev 11,3 %; CIS "Pre-deploy job guard" lật 4 lần; workflow CIS "Llm Core Consumers" đỏ 26,7 %.
   Mỗi lần đỏ giả tốn một lượt điều tra và làm nhiễu CFR.
   Hành động (M): ngân sách flaky (mục tiêu < 5 % đỏ không do code), nhãn quarantine có hạn, theo dõi bằng cột flaky
   sẵn có trên trang Delivery.
8. **Nợ bài học tăng** (tác động thấp, khả năng cao). "Guard: none" 67 → 162 trong 15 ngày.
   Hành động (S): mỗi tháng chọn 10 dòng "Guard: none" lặp lại nhiều nhất để biến thành guard hoặc xoá vì lỗi thời.

## 5. Khuyến nghị

**Now (tuần này, 0 USD; sau giờ đóng băng 02/12 với phần đụng backend)**

- Merge CIS #1759 và thêm guard chung cho singleton tiến trình trong test (S, agent).
- Sửa token release-please Booking, tạo lại tag v0.19.0; release-please đỏ → issue tự động (S, agent).
- Ruleset + required checks + pre-push cho AA-Website; thêm repo vào `apps.json`, `guard_runs.py`, `ci_hygiene.py`
  (S, agent; tech lead bật ruleset nếu agent không có quyền admin).
- Delivery metrics kích theo `workflow_run` của deploy; trang hiện tuổi số liệu (S, agent).
- Một root PR đồng bộ: drill index thêm S292 burn drill, S297 auto-rollback ×3, S300 khai báo sự cố; bảng runbook trong
  ops README sinh từ front-matter (một nguồn); last_tested cho secret-rotation/rollback-booking nếu đúng là đã chạy
  (S, agent).
- Xử lý alarm snapshot copy-age (thuộc Infra) và test kéo-thả cảm ứng TP; job report mở issue khi visual đỏ (S, agent).

**Next (trước pilot có PII thật / tenant trả tiền)**

- AA-1110: bật kênh thứ hai 0 USD (Slack qua Amazon Q Developer đã có sẵn trong Terraform, hoặc thêm hộp thư thứ hai),
  đăng ký topic page, chạy drill runbook-only với người giữ quyền thứ hai, tabletop 60 phút (S, tech lead + chủ DN).
- Tech lead đọc và đổi `draft → active` 6 runbook lõi (rollback-ecs, rollback-booking, rollback-terraform, db-migrate,
  secret-rotation, break-glass); chạy rollback-booking + rollback-terraform một lần (M, tech lead + agent; 0 USD).
- Ngân sách flaky + quarantine cho deploy web và E2E Partner (M, agent).
- Thêm dòng lịch vận hành: drill failover LLM hằng tháng (~0,25 USD/lần, đã duyệt S282), drill rollback hằng quý, rà
  runbook `untested` hằng tháng (S, agent).
- Nâng sàn ratchet CIS lên 86-87 % hoặc sửa goal cho khớp thực tế (S, agent).
- Ra bản DEV-01 đầu tiên (tháng 11) từ summary sẵn có (S, agent).

**Later (sau go-live hoặc khi có người thứ hai)**

- Lịch trực 2 người, page qua công cụ trực (chi phí: thường 0-20 USD/người/tháng; quyết khi có prod).
- `enforce_admins` / merge queue cho repo gốc và Infra khi có người thứ hai duyệt.
- Postmortem cho mọi SEV1/2 prod và SEV3 Dev > 30 phút; incident vào thời gian khôi phục DORA (định nghĩa đã chừa
  chiều `prod`).
- Tracing xuyên app (OTel) khi có prod (đang giữ off theo quyết định chi phí S257).

## 6. Chưa kiểm

- Sentry live (connector chưa xác thực); số sự kiện lỗi theo app.
- Giá trị SLO / burn live trên Ecosystem status (cần đăng nhập admin; chỉ đọc bằng chứng S292/S300).
- Tần suất `git push --no-verify` và số lần override cổng deploy/migration trong 15 ngày.
- Đường rollback tự động của TP Lambdas; health host TP và CRM (chỉ curl CIS, Booking, site thương mại).
- Nguồn check "Vercel Deploy" còn chạy trên Booking (48 lượt / 28 ngày) dù không còn workflow cùng tên.
- Nguyên nhân Catalogue `master` đỏ theo lịch 27/11 và 30/11 ("Surface snapshot is current").
- Lý do chính xác của lỗi quyền release-please v3.4.0 (chỉ đọc log, không chạy lại).

## 7. Phương pháp

Chỉ đọc: `gh api` (branch protection, rulesets, environments, cache usage), `gh run list/view`, `gh pr/release/issue
list`; `aws cloudwatch describe-alarms`, `aws events list-rules`, `aws sns list-*`, `aws s3 cp` bản tóm tắt Delivery
(chỉ đọc) vào scratchpad; `curl` `/health`, `/health/ready` và trang site thương mại; chạy offline test của
`tools/github` (310) và `.claude/hooks` (192), `ops_calendar.py status`, `golive_gate.py check`,
`check_alarm_runbooks.py`. Đọc session log S283-S299, checklist S300, `docs/ops/**`, `docs/guides/delivery-metrics.md`,
`skill/aa-lessons`. Không ECS exec, không ghi DB/Linear/Jira/Notion, không gọi LLM trả phí.
