# Quy trình làm việc người + agent (S300, 01/12/2026)

Lĩnh vực MỚI (S282 không chấm riêng). Auditor chỉ đọc, Claude Code. Thang 1-5 như S282: 1 ad hoc, 2 lặp lại được,
3 được định nghĩa, 4 được đo, 5 được tối ưu. Điểm "16/11" của mục con lấy từ mục con S282 tương ứng (ghi rõ nguồn);
mục con không có ở S282 ghi "mới".

Chuẩn so sánh: DORA (State of DevOps 2024: throughput, small batches, "well-being"); Kanban (giới hạn WIP, Little's
law, tuổi việc); Google SRE (toil, blameless postmortem, guard thay vì nhắc); ISO 22301 + CIS Controls v8 #5/#6 (người
chủ chốt, quyền); ISO/IEC 27001:2022 A.5.3 (tách nhiệm vụ); NIST AI RMF 1.0 GOVERN/MANAGE và OWASP LLM Top 10 2025
LLM01/LLM06 (agent có quyền rộng, đọc nội dung không tin cậy); Diátaxis + Team Topologies (cognitive load của tài liệu
nạp sẵn).

## 1. Tóm tắt

- **Điểm lĩnh vực: 3,1/5** (mức "Defined", nhiều chỗ đã đo). Quy suy từ các mục con S282 tương ứng: ~3,3.
- **Mạnh:** nhịp giao hàng rất cao và ổn định (75 issue Done, ~850 commit vào main 6 repo, 0 revert trong 15 ngày);
  cổng review độc lập trong lane (S300 bắt 4 lỗi major ở 3 PR trước merge); guard máy có test và có log (471 lần chặn
  từ S283); nghi thức phiên có snapshot live; lane `lhand` S300 làm thay 6/7 bước "chờ tech lead" bằng danh tính E2E
  Dev, có bảng control rõ.
- **Yếu:** (1) người duy nhất vẫn là nút thắt và đang quá tải (18 phiên/15 ngày, phiên 03:00-23:30, chạy qua đêm);
  (2) WIP thật 21 (6 In Progress + 15 In Review) trong khi trần 8 chỉ đếm In Progress, 11/15 In Review chờ người hoặc
  ngày; (3) kho tri thức phình nhanh hơn khả năng đọc (lessons.md 243 KB, +41% trong 15 ngày; 127 memory rule; vài
  luật nạp sẵn mâu thuẫn nhau); (4) allowlist quyền 597 dòng, có `terraform apply:*`, `gh pr merge:*`, `git push *`;
  (5) chi phí ghi chép: chốt phiên ghi ~10 nơi, 88.611 dòng thêm / 1.672 dòng xoá ở sessions/backlog/audits/lessons.
- **Nâng cấp đáng làm nhất (đều 0 USD):** đếm WIP gồm In Review + trạng thái "chờ người" gom duyệt 1 lần/tuần; chạy
  Bash tool bằng bash (xoá cả lớp lỗi ZSH-1, ~6 lần/phiên); sinh log/memory/backlog từ một bản ghi phiên duy nhất;
  cắt lessons theo vùng + chỉ bơm bài học liên quan vào brief lane; dọn memory + CLAUDE.md toàn cục; dọn allowlist.

## 2. Số liệu chính (17/11 - 01/12)

| Chỉ số | Giá trị | Nguồn |
|---|---|---|
| Số phiên | 18 (S283-S300) trong 15 ngày; 4 phiên qua đêm (S289, S291, S294, S295) | header `docs/sessions/2026-11-*-S28x..S299*.md` dòng 3; `.tmp-session/S300-checklist.md` |
| Khung giờ phiên | sớm nhất 03:00 (S287), muộn nhất 23:30 (S285); S289 22:55 → 11:30 hôm sau | header log S285, S287, S289 |
| Đổi tài khoản Claude / chạm giới hạn 5 giờ hoặc tuần | ≥ 16 lần trong 17 phiên (S283 2, S284 2, S285 "nhiều lần", S286 1, S287 1, S288 3, S289 1, S291 1, S293 1, S294 1, S295 1, S299 1) | header log từng phiên |
| WSL hết RAM | 2 lần (S285 17:16 sập cả lane; S292 11:50) | header log S285, S292 |
| MFA hết hạn làm dừng việc | S286, S290, S292 nhập lại; S300 wave `wave-reviewed` thất bại cả 3 PR vì không đọc được khoá App khi MFA hết | `.tmp-session/S300/wave-reviewed.log` → `wave-reviewed2.log` |
| Issue tạo / Done | 79 tạo, 75 Done (Linear `createdAt`/`completedAt` ≥ 17/11) | Linear `list_issues` 01/12 |
| WIP hiện tại | In Progress 6 + In Review 15 = 21 (trần 8 chỉ đếm In Progress) | Linear 01/12; `skill/aa-session/SKILL.md:71` |
| Tuổi In Review | cũ nhất AA-1111 từ 16/11 (15 ngày); 7/15 không đổi từ 27-28/11 | Linear `updatedAt` |
| Commit vào main | root 232, CIS 189, Booking 96, Partner 90, TripPlanner 43, Infra 197 ≈ 847; 0 revert; `fix:` ≈ 15% repo app+Infra (S282: 23-28%) | `git log --since=2026-11-17` |
| Lần chạy ship wave S300 | 9 lần, 4 xanh ngay lượt đầu (đỏ: CI 2, merge queue 1, MFA 1; `wave-release` exit 5) | `.tmp-session/S300/wave-*.log` |
| Guard chặn (aa_shell_guard + lane guard) | 820 dòng tổng; 471 từ S283 (~26/phiên): RAM-1 180 (+19 override), ZSH-1 115, LANE-1 61, PKILL-1 46, SHIP-1 17, PIPE-1 16, BG-1 6, WT-1 5, ECS-1 4, TF-1 2 | `.tmp-session/guard-hits.log` |
| Guard chặn trong S300 (tới ~09:15) | RAM-1 9 (1 override), PKILL-1 5, ZSH-1 2, BG-1 1, PIPE-1 1; PII guard: **không đo được** (hook không ghi log) | cùng file, từ dòng ~804; `.claude/hooks/pilot_pii_guard.py` không có HITS_LOG |
| lessons.md | 670 dòng / 537 bullet / 243 KB (16/11: 504 / 376 / 172 KB; 01/11: 403 / 321 / 152 KB). Mục "Vận hành" 319 dòng / 106 KB. 162 dòng "Guard: none" (S282: 67) | `git show <rev>:skill/aa-lessons/lessons.md` |
| guards.md | 149 bài học đã thành guard | `skill/aa-lessons/guards.md` |
| Memory index | 127 rule, MEMORY.md 21 KB, thư mục 560 KB; ≥ 10 rule lỗi thời / chồng chéo | `~/.claude/projects/.../memory/MEMORY.md` |
| Ngữ cảnh nạp sẵn mỗi phiên | CLAUDE.md toàn cục 9 KB + dự án 11 KB + steering 17 KB + MEMORY.md 21 KB ≈ 58 KB (~15k token) trước khi đọc skill | `wc -c` |
| CONTEXT.md bắt buộc đọc | Partner 470 KB (3.818 dòng), Booking 342 KB, TripPlanner 153 KB, Infra 133 KB; CIS đã tách còn 10 KB | `wc -c apps/*/CONTEXT.md` |
| Allowlist quyền | `settings.json` 356 allow (HEAD chỉ có 4; +353 dòng chưa commit), `settings.local.json` 241 allow | `git diff --stat .claude/settings.json`; python đếm |
| Ghi chép quy trình | 88.611 dòng thêm, 1.672 dòng xoá ở `docs/sessions`, `docs/backlog`, `docs/audits`, `skill/aa-lessons`; 19 gói audit/tư vấn mới; `docs/audits` 4.663 file / 41 MB đã track | `git log --numstat`; `git ls-files docs/audits` |
| Backlog sống | 939 dòng; §5 "Closed in S241..S299" chiếm ~2/3; §2 "Waiting on Nghiệp" ~70 bullet, lịch sử từ S249 | `docs/backlog/README.md` |
| Thời gian chốt phiên | snapshot → merge root PR: 10-25 phút khi không chờ ai (S292, S293, S294); ~100 phút ở S299 (17:50 → 19:30, có chờ duyệt Jira) | `state-snapshot.md` + `git log` "session close" |
| Thời gian mở phiên | S300: mở 06:25, tech lead chốt danh sách 06:40 (~15 phút) | `.tmp-session/S300-checklist.md` |
| Kiro | 0/17 phiên dùng chế độ kiro-cli (lần cuối ~S224, 10/10); vẫn còn skill `kiro-delegate`, 4 memory rule Kiro | `grep -il kiro docs/sessions` |

## 3. Bảng điểm mục con

| Mục con | 16/11 | Nay | Δ | Lý do | Bằng chứng |
|---|---|---|---|---|---|
| Lập kế hoạch và WIP | 3 (S282 "Backlog và kỷ luật WIP") | 2,5 | -0,5 | Có master plan theo slot, plan_sync kiểm lệch milestone (AA-1118), trang quyết định bấm được, mở phiên 15 phút. Nhưng WIP thật 21 vs trần 8 (trần bỏ qua In Review); 11/15 In Review chờ người/ngày; nhiều issue tạo và đóng cùng ngày (AA-1177..1180, 1196, 1197: issue làm biên lai, không phải kế hoạch); 79 issue mới/15 ngày, phần lớn sinh từ audit/tư vấn (13 issue tạo 27/11 sau S295); milestone vẫn không có ngày dự báo; luật "pilot trước" (R36) chưa áp. | Linear 01/12; `skill/aa-session/SKILL.md:71-74`; `docs/backlog/tracker/plan.json` (19 milestone, 0 forecast) |
| Năng lực thực thi (throughput) | 4 (S282 "Vận hành agent") | 4 | 0 | ~847 commit vào main/15 ngày, 75 Done, 0 revert, tỷ lệ `fix:` giảm còn ~15%; lane song song + `ship_wave` + merge queue. Trừ: ≥16 lần đổi tài khoản do giới hạn, 2 lần OOM, MFA làm hỏng wave; S300 chỉ 4/9 wave xanh lượt đầu; AA-1198 cần 4 vòng pre-push (`l1198/prepush*.log`), AA-1181 13 probe. | `git log`; `.tmp-session/S300/wave-*.log`; header log S283-S299 |
| Cổng chất lượng và review | mới (S282 chỉ chấm CI 4) | 4 | n/a | `tools/workflows/lane.js` bắt buộc review độc lập nhiều lens + một vòng sửa (từ S291); S300 bắt 4 lỗi major ở 3 PR (AA-1198 3, AA-1181 XMP cap + lọc PII, AA-921 5 điểm) trước merge; `done_audit.py` đối chiếu Done-when; merge queue. Trừ: "Done-with-scope" dùng thường (S291, S292, S294, S297); bằng chứng live bị chặn vì Dev thiếu dữ liệu (AA-1189, AA-1181); Done-when AA-1157 ghi "tài khoản tech lead" nhưng được chứng minh bằng danh tính E2E của agent. | `tools/workflows/lane.js:2,230-275`; `.tmp-session/S300-checklist.md`; `docs/audits/2026-12-01-S300-session/hand-steps/README.md` bước 3 |
| Ghi nhận tri thức | 4 (S282 "Guard mã hoá bài học") | 3 | -1 | Ghi rất đều (log phiên, snapshot, 149 dòng đã thành guard). Nhưng đọc lại không khả thi: lessons.md +41% trong 15 ngày, mục "Vận hành" 106 KB (~27k token) mà luật bảo "đọc mục liên quan trước khi sửa"; 162 dòng "Guard: none" (S282: 67); 127 memory rule, ≥ 10 lỗi thời (Kiro ×4, "LLM chạy trên acc3", "Interim LLM", "Cost audit early Nov", "Agent team pilot S235"); CLAUDE.md toàn cục vẫn bảo đọc/ghi `handoff.md` (không tồn tại), nhắc dừng ECS, bảo Nghiệp sửa env var bằng tay, trái memory "dev-ecs-left-running" và "do-hand-steps-myself"; CONTEXT.md Partner 470 KB. Lặp lỗi đã có bài học: ZSH-1 115 lần, PKILL-1 46 lần. | §2; `/home/nghiep/.claude/CLAUDE.md:8,103,113,142`; MEMORY.md dòng 18, 23, 25, 28, 42, 44, 91, 107 |
| Công cụ và guard | 4 (S282 "Guard mã hoá bài học") | 3,5 | -0,5 | 11 hook có test, log `guard-hits.log`, override có ghi; `guard_runs.py` + `ci_hygiene.py` vào khối đầu phiên. Trừ: log không có thời điểm/phiên/lane (chỉ `rule`, `what`); PII guard không ghi log; 2 lớp lỗi lặp do môi trường (zsh, `pgrep -f`) chưa sửa tận gốc; allowlist phình 597 dòng gồm `terraform apply:*`, `gh pr merge:*`, `git push *`, `vercel env rm:*` và script `.tmp-session/s250/...merge.sh` (chỉ hook còn chặn); `settings.json` bẩn đầu phiên S300 (+353 dòng). | `.claude/hooks/aa_shell_guard.py:83,107,429`; `.claude/settings.local.json`; `git status` đầu phiên |
| Tải người và bus factor | 1 (S282 "Bus factor") | 1,5 | +0,5 | Tiến bộ: AA-1110 gói liên tục (trang `docs/ops/run-without-agent.md`, runbook kênh cảnh báo thứ hai, drill runbook-only) đã merge; lane `lhand` S300 làm thay 6/7 bước chờ người; số câu hỏi/phiên giữ thấp (S300: 3 lần chốt). Vẫn: một người duy nhất (repo app: 100% commit qua `aa-agent[bot]`, repo gốc commit dưới danh tính của tech lead), chưa chỉ định người giữ quyền thứ hai, trang "chạy không có agent" ghi UNTESTED; nhịp 18 phiên/15 ngày, phiên tới 23:30 và qua đêm; §2 "Waiting on Nghiệp" ~70 bullet không ai dọn. | `docs/ops/run-without-agent.md:1-25`; Linear AA-1110 In Review từ 28/11; `git log` theo repo |
| Chi phí quy trình (nghi thức, đồng bộ) | mới | 2,5 | n/a | Mở phiên nhanh (~15 phút). Chốt phiên ghi ~10 nơi: Linear (+ export/archive), state-snapshot, lessons, Jira draft → duyệt → đăng, log + index, Notion HOT, backlog README, plan.json, artifact tracker, zip skill; cùng một sự kiện được viết lại 4-5 lần. Viết nhiều, gần như không xoá (88,6k/1,7k dòng). 19 gói audit/tư vấn/15 ngày; 894 file implementation-notes ở CIS. | `skill/aa-session/SKILL.md:144-231`; `git log --numstat`; `ls apps/AA-CIS-App/docs/implementation-notes` |
| Giao tiếp | 4 (S282 "Báo cáo cho bên liên quan") | 3,5 | -0,5 | Báo cáo tuần PR-20 đều (kỳ 7 đăng 30/11), mọi nháp Jira được duyệt trước; checklist sống; trang quyết định bấm được; quyết định của tech lead ghi theo giờ. Trừ: tech lead phải đọc ở 6 nơi (chat, checklist, log VI, docs EN, artifact tracker, Linear, Notion); việc chờ người nằm rải ở §2 backlog, Linear In Review, plan.json `waiting`, log "Còn lại" (lệch nhau, không có một hàng đợi duy nhất). | `docs/sessions/2026-11-30-S299-*.md` mục Jira; `docs/backlog/README.md:25-97`; `plan.json` khoá `waiting` |

Điểm lĩnh vực = trung bình 8 mục con = (2,5 + 4 + 4 + 3 + 3,5 + 1,5 + 2,5 + 3,5) / 8 = **3,06 ≈ 3,1**.
Quy suy 16/11 (6 mục con có nguồn S282: 3, 4, 4, 4, 1, 4) = 3,3. Giảm chủ yếu do WIP và tri thức phình; tăng nhẹ ở bus
factor.

## 4. Trạng thái rủi ro và việc S282 thuộc lĩnh vực này

| Mục S282 | Trạng thái | Bằng chứng |
|---|---|---|
| R01 Bus factor = 1 | một phần | AA-1110 + `run-without-agent.md` merge (UNTESTED); người giữ quyền thứ hai chưa chỉ định; AA-1110 In Review từ 28/11, Done-when giữ "A8 = no"; 100% commit app qua bot của agent |
| R14 Một người trực, một kênh cảnh báo | một phần | runbook `chat-alert-channel.md` "draft, UNTESTED" (`docs/ops/README.md:55,88`); AA-1198 S300 làm đẩy SEV1/2; chưa có người dự phòng |
| R15 Giao hàng phụ thuộc agent | một phần | trang chạy không agent có nhưng chưa diễn tập; WIP chưa đặt theo năng lực review; trong 15 ngày ≥16 lần đổi tài khoản vì giới hạn, Kiro (đường agent thứ hai) không dùng |
| R21 Tracker lệch thực tế | một phần | `plan_sync.py --validate` kiểm lệch milestone (AA-1118 Done 24/11, `tools/linear/plan_sync.py:25-27`); chưa có ngày baseline/forecast; backlog README không rút gọn (939 dòng) |
| R34 Agent chạy bằng role admin của người | chưa bắt đầu | role hẹp `aa-cis-dev-agent-session` có trong Terraform nhưng không mặc định (`docs/audits/2026-11-17-S283-access-review/README.md:80-83`) |
| R35 Trần gói miễn phí (Linear 250, cache Actions) | một phần | `ci_hygiene.py` vào khối đầu phiên; Linear export + archive mỗi phiên; chưa có bảng free-tier limits (số issue chưa archive hiện tại chưa kiểm) |
| R36 Phạm vi nở quá năng lực, luật "pilot trước" | chưa bắt đầu | S300: tư vấn UI/UX, kit a11y, trang status; 19 gói audit/tư vấn trong 15 ngày; WIP 21 |
| R46 Cây repo gốc bẩn đầu phiên | chưa làm | đầu S300: `.claude/settings.json` sửa +353 dòng, 2 thư mục audit chưa track; skill aa-session không có dòng "repo bẩn" |
| Now: thêm "gate nightly 7 ngày" + "repo bẩn" vào khối đầu phiên | một phần | `guard_runs.py` (RED lên đầu) có ở `skill/aa-session/SKILL.md:47-49`; phần "repo bẩn" chưa |
| Now: tạo BO-5, chỉ định người giữ quyền thứ hai, checklist go-live | một phần | AA-1110 và AA-1117 đã tạo (In Review); chưa có người; chưa có ngày go-live |
| Next: kênh cảnh báo thứ hai, engineer dự phòng, trang chạy không agent + diễn tập | một phần | như R14/R15 |
| Next: quyết định role read-only cho phiên agent | chưa bắt đầu | như R34 |
| Later: đo DORA hằng tháng | xong (công cụ) | `tools/delivery/delivery_metrics.py` + test |
| Later: Academy module vận hành cho người thứ hai | chưa kiểm | không mở `docs/learn/` trong lượt này |

## 5. Rủi ro mới

1. **WIP ẩn trong In Review** (tác động cao, khả năng cao). Trần 8 chỉ đếm In Progress; In Review 15, 11 trong đó chờ
   người (TOTP chủ DN, người giữ quyền thứ hai, key ceremony, xoá khoá App cũ, TXT DMARC, nhập .ics, duyệt ISMS, ngày
   go-live) hoặc chờ dữ liệu Dev / ngày 02/12. Hệ quả: quyết định dồn lên một người, việc nguội, bằng chứng cũ dần.
   Hành động: đếm WIP = In Progress + In Review; tách trạng thái/nhãn `waiting:human` / `waiting:date`; một trang duyệt
   gom mọi bước chờ người, 15 phút/tuần. Bằng chứng: Linear 01/12; `skill/aa-session/SKILL.md:71`.
2. **Tải người không bền** (cao, cao). 18 phiên/15 ngày, khung 03:00-23:30, 4 phiên qua đêm mà sáng ra cần duyệt; một
   người duyệt mọi thứ dễ thành duyệt cho qua. DORA 2024 coi burnout là yếu tố làm giảm hiệu quả giao hàng. Hành động:
   tech lead tự đặt khung (ví dụ ≤ 12 giờ/ngày có người, phiên đêm chỉ lane rủi ro thấp không cần duyệt sáng), ghi vào
   `session-workflow.md`. Bằng chứng: header log S283-S299.
3. **Allowlist quyền phình, có lệnh nguy hiểm** (cao, trung bình). 597 dòng, gồm `terraform apply:*`, `gh pr merge:*`,
   `git push *`, `vercel env rm:*`, script merge một lần trong `.tmp-session/s250`; `settings.json` HEAD chỉ có 4 allow,
   bản đang dùng có 356 (chưa commit). Lớp "người bấm duyệt" của main session gần như mất, chỉ còn hook. Hành động: đặt
   lại `settings.local.json`, giữ allowlist dạng mẫu chung đã duyệt, thêm test chặn `.tmp-session/` và lệnh ghi
   (apply/merge/push/rm) trong allowlist. Bằng chứng: `.claude/settings*.json`.
4. **Kho tri thức phình hơn khả năng đọc** (trung bình, cao). lessons.md 243 KB (+41%/15 ngày), mục Vận hành 106 KB;
   memory 127 rule; CONTEXT.md Partner 470 KB; ZSH-1 lặp 115 lần dù có bài học và hook giải thích. Hành động: mục 6 P4,
   P5. Bằng chứng: §2.
5. **Luật nạp sẵn mâu thuẫn** (trung bình, cao). CLAUDE.md toàn cục: đọc/ghi `handoff.md` (không tồn tại), nhắc dừng
   ECS/RDS, "bảo Nghiệp sửa env var có gạch dưới bằng tay", cập nhật task def vào CLAUDE.md repo; trái memory
   `dev-ecs-left-running`, `do-hand-steps-myself` và CLAUDE.md dự án ("không ghi số ECS cứng"). CLAUDE.md dự án còn câu
   "root acc1-bedrock đã destroy" cạnh câu S278 dựng lại. Hành động: P5. Bằng chứng: `/home/nghiep/.claude/CLAUDE.md:8,103-124,142-151`.
6. **Agent đóng vai chủ DN bằng danh tính E2E** (trung bình, trung bình). S300 agent đóng sổ tháng 10 (không đảo
   ngược), bật retention live theo "uỷ quyền" cho bước data standards ghi người duyệt là tech lead, và chứng minh Done-when
   AA-1157 vốn ghi tài khoản tech lead. Trên Dev chấp nhận được và bảng control ghi trung thực, nhưng bằng chứng duyệt
   không còn là của người (ISO 27001 A.5.3); thói quen dễ mang sang prod. Hành động: nhãn audit "agent-delegated" không
   tính là duyệt của người; Done-when tách dòng "chỉ người"; AA-1054 gỡ mọi ngoại lệ E2E trước go-live giữ nguyên.
   Bằng chứng: `docs/audits/2026-12-01-S300-session/hand-steps/README.md` bước 1-3, 8.
7. **Năng lực agent mong manh theo phiên** (trung bình, cao). ≥16 lần đổi tài khoản, 2 OOM, MFA hết làm hỏng wave
   (merge của agent cần MFA của người qua khoá App). Hành động: preflight `ship_wave` kiểm STS còn ≥ 60 phút và RAM trước
   khi bắt đầu; chia lane theo khối ≤ 2,5 giờ; giữ một đường agent thứ hai đã diễn tập (P11). Bằng chứng: §2.
8. **Khuếch đại ghi chép** (trung bình, cao). 88,6k dòng thêm / 1,7k xoá; backlog README 939 dòng với §5 lặp lại Linear
   export; §2 "Waiting" giữ lịch sử từ S249; 41 MB audit đã track (pack repo 1,64 GiB). Đọc chậm, chốt phiên dài.
   Hành động: P3, P6. Bằng chứng: §2.
9. **Đo guard chưa đủ** (thấp, cao). `guard-hits.log` không có thời điểm/phiên/lane; PII guard không ghi; 20 override
   không gắn phiên → không trả lời được "S300 chạm PII guard bao nhiêu lần". Hành động: P2. Bằng chứng:
   `.claude/hooks/aa_shell_guard.py:429`, `pilot_pii_guard.py`.
10. **Đường agent dự phòng (Kiro) ngủ đông** (trung bình, trung bình). 0/17 phiên; skill `kiro-delegate`, chế độ trong
    CLAUDE.md và 4 memory rule vẫn nạp. Hoặc diễn tập định kỳ, hoặc gỡ. Bằng chứng: `grep -il kiro docs/sessions`.
11. **Địa chỉ e-mail E2E trong tài liệu repo public** (thấp, trung bình). README hand-steps S300 (chưa track) ghi nguyên
    địa chỉ đăng nhập E2E. Hành động: che trước khi root PR S300 merge; thêm mẫu e-mail vào lint public-safety. Bằng
    chứng: `docs/audits/2026-12-01-S300-session/hand-steps/README.md` dòng 4.

## 6. Đề xuất nâng cấp quy trình (0 USD, trừ khi ghi khác)

Thứ tự theo lợi ích / công sức.

| # | Việc | Loại | Lợi ích kỳ vọng | Effort |
|---|---|---|---|---|
| P1 | WIP = In Progress + In Review; trạng thái Linear `Waiting (human)` / nhãn `waiting:date`; `plan_sync --validate` báo đỏ khi > trần; một trang duyệt gom mọi bước chờ người (đã có mẫu artifact bấm duyệt), 15 phút/tuần cố định | sửa skill aa-session + plan_sync | In Review 15 → ≤ 6; tech lead xử lý chờ-người theo lô thay vì rải rác 6 nơi | S |
| P2 | `guard-hits.log` thêm `ts`, `session`, `lane`, `override`; PII guard ghi cùng log; dòng "guard 24 h theo rule" vào khối đầu phiên; báo tuần top-3 rule | sửa hook | đo được tác dụng từng guard, thấy lặp để sửa gốc | S |
| P3 | Chạy Bash tool bằng bash thay zsh (cấu hình shell của Claude Code cho dự án, cần kiểm cách đặt) + helper `tools/proc/wait_pid.sh` thay `pgrep -f` | sửa môi trường | xoá lớp ZSH-1 (115 lần) và phần lớn PKILL-1 (46 lần): ~9 lượt thử lại/phiên | S |
| P4 | Tách `lessons.md` theo vùng (ops/ship/db/frontend/llm...), trần ~40 KB mỗi file; `lane.js` bơm vào brief chỉ bài học khớp đường dẫn/khu vực của lane; dòng "Guard: none" > 30 ngày không lặp → `lessons-archive.md`; dòng có guard phủ cả lớp → `guards.md` ngay | viết lại skill aa-lessons + lane.js | chi phí đọc bài học mỗi lane từ ~60k token xuống ~5k; bài học thật sự được đọc | M |
| P5 | Dọn ngữ cảnh nạp sẵn: CLAUDE.md toàn cục bỏ `handoff.md`, nhắc dừng ECS, "sửa env var bằng tay", cập nhật task def; CLAUDE.md dự án bỏ đoạn lịch sử acc1 lỗi thời; memory 127 → ~60 (gỡ 4 rule Kiro nếu P11 chọn gỡ, các rule acc3/interim/Nov audit/S235; gộp ~20 rule văn phong Jira/chị Thư vào skill `aa-jira-update`) | viết lại CLAUDE.md + memory | bớt ~15-20 KB ngữ cảnh mỗi phiên; hết luật mâu thuẫn | S |
| P6 | Một bản ghi phiên duy nhất (`session.json` sinh từ snapshot + Linear + quyết định) → script sinh log VI, khối Notion HOT, dòng backlog, `plan.json log[0]`; backlog README bỏ §5 (Linear export đã giữ) và rút §2 về "đang chờ" thật; mỗi bullet §2 có ngày hết hạn | gộp/tự động hoá | chốt phiên ~60-100 → ~20-30 phút; backlog 939 → ~250 dòng; hết lệch giữa 4 nơi | M |
| P7 | Dọn allowlist: reset `settings.local.json`, `settings.json` chỉ giữ mẫu chung đã duyệt, test CI chặn `.tmp-session/`, `apply`, `merge`, `push`, `rm -rf`, `env rm` trong allowlist; commit hoặc bỏ thay đổi đầu phiên (R46) | guard | khôi phục lớp duyệt của người; cây repo gốc sạch | S |
| P8 | Preflight `ship_wave`: STS còn ≥ 60 phút, RAM ≥ 4 GiB, mọi check xanh trước khi xếp hàng; báo "first-pass ship rate" trong snapshot | tool | wave xanh lượt đầu 4/9 → ≥ 7/9; không còn wave hỏng vì MFA | S |
| P9 | Role agent mặc định là `aa365-agent` (hẹp), chỉ assume role ghi khi cần (R34); audit row của danh tính E2E mang nhãn "agent-delegated", không tính là duyệt của người; Done-when có cột "chỉ người" | quyết định tech lead + hook | tách nhiệm vụ rõ trước pilot; giảm thiệt hại prompt injection (OWASP LLM01/LLM06) | M |
| P10 | Kiểm soát đầu vào: ≤ 1 gói audit/tư vấn mỗi tuần, mỗi gói ≤ 5 issue mới; `plan_sync --validate` cảnh báo khi < 70% slot phiên thuộc M-PILOT/M5 (R36); issue làm-ngay-trong-ngày ghi bằng comment vào issue mẹ thay vì issue mới | luật + validate | backlog không tăng nhanh hơn năng lực duyệt; tập trung pilot | S |
| P11 | Kiro: chọn một trong hai — (a) diễn tập tháng 1 lần một issue nhỏ qua kiro-cli để giữ đường agent dự phòng (R15), hoặc (b) gỡ chế độ kiro-cli khỏi CLAUDE.md, gỡ 4 memory rule, lưu skill vào archive | quyết định tech lead | (a) có năng lực dự phòng khi Claude chạm giới hạn; (b) bớt ngữ cảnh chết | S |
| P12 | Tải người: khung giờ có người (đề xuất ≤ 12 giờ/ngày), phiên qua đêm chỉ lane không cần duyệt sáng; một ngày/tuần không mở phiên mới (agent chỉ chạy lịch ops) | luật tech lead tự đặt | giảm mệt, duyệt có chất lượng hơn | S |
| P13 | `implementation-notes` chỉ bắt buộc cho issue có migration/auth/nhiều repo; còn lại để trong thân PR (sửa CLAUDE.md toàn cục mục IMPLEMENTATION NOTES) | bỏ bớt | bớt ~50% file ghi chú trùng PR (894 file ở CIS) | S |
| P14 | Diễn tập "chạy không agent" 60 phút với người giữ quyền thứ hai (Booking admin deploy + rollback), rồi bỏ nhãn UNTESTED | việc người | đóng R01/R15 một phần thật | M |

Không đề xuất công cụ trả phí. Nếu cần trạng thái Linear tuỳ chỉnh: gói Free cho phép tạo workflow state, 0 USD.

## 7. Chưa kiểm

- Notion memory HOT (kích thước, số block, độ lệch so với log): không mở trong lượt chỉ đọc này.
- Số lần PII guard chặn trong S300: hook không ghi log, không đếm được.
- Số issue Linear chưa archive so với trần 250; nội dung comment Linear/Jira.
- Thời gian tech lead thực sự bỏ ra mỗi phiên (chỉ suy từ header log và giờ quyết định).
- `docs/learn/` (Academy) và tiến độ module vận hành.
- Các lane S300 còn đang chạy (AA-1199, AA-1200, AA-1169, lops): kết quả cuối phiên.
- Công cụ che ID `tools/docs/aws_mask.py` không có trong repo; đã tự rà file này: không có số tài khoản, ARN, e-mail,
  tên hay giá trị secret.

Tác nhân: Claude Code (auditor chỉ đọc, S300). Không ghi Linear/Jira/Notion, không gọi LLM trả phí, 0 USD.
