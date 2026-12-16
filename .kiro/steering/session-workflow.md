# Session Workflow — AA-Ecosys (quy tắc bắt buộc)

Bản tóm tắt luôn-nạp của quy tắc vận hành phiên do Nghiệp chốt, áp dụng cho MỌI phiên. Chi tiết (nghi thức, mẫu, bẫy)
nằm trong `skill/`; khi lệch, skill thắng.

## Nguồn trạng thái (3 nơi, phải đồng bộ)
1. **Memory Notion** `Program Brain / memory.md` (workspace `AA_Ecosys`), đánh số `S<n>`, mới nhất ở ĐẦU; mỗi phiên một
   **khối trỏ ngắn** (tiêu đề, ≤ 5 ý, link log repo; S310), không chép lại log. Chỉ thao tác trong **Program Brain**;
   KHÔNG đụng QS-WS / QuanRobotics.
2. **Log session local** `docs/sessions/YYYY-MM-DD-<chu-de>.md` + index `docs/sessions/README.md` (tiếng Việt) — nguồn
   chi tiết của phiên.
3. **Linear**, workspace + team `AA_Ecosys`.

Lệch nhau: repo > Notion trang canonical > memory > skill. Báo lệch cho Nghiệp, không im lặng.

## Bắt đầu / kết thúc phiên → `skill/aa-session/SKILL.md`
- "bắt đầu session mới": đọc memory HOT + log local + **backlog sống `docs/backlog/README.md`** ("Time-gated checks",
  "Waiting on Nghiệp"); kiểm trạng thái thật (STS, ECS api/worker cùng SHA, bảng job queued/running); **đề xuất issue từ
  backlog sống / master plan** (Ultracode bật 12–15, tắt ít nhất 3–5, S302; Nghiệp có thể giao số khác), chờ Nghiệp chốt. KHÔNG audit
  lại toàn bộ Linear (S238), trừ khi file cũ > ~2 tuần.
- Quyết định (S310): việc Dev đảo lại được → làm theo đề xuất, ghi log (T3); chỉ loại cần người (chi tiền mới, prod,
  pháp lý, dữ liệu/tiền thật, không đảo lại được, đổi hàng rào của agent) → **trang quyết định tuần** (thứ Sáu từ
  12/12/2026, ≤ 10 lựa chọn; gấp thì trang riêng). Chi tiết: `skill/ai-nghiep/references/asks-and-hand-steps.md`.
- Rà soát định kỳ (AA-838): `pg_stat_statements` hằng tuần (C4.3), dung lượng + chi phí hằng tháng (C8), quyền hằng quý
  (DM-8.10); đến hạn thì đưa vào danh sách việc (cách tính hạn: `skill/aa-session` bước 6).
- Trong phiên: checklist sống `.tmp-session/S<nnn>-checklist.md`, cập nhật sau mỗi bước; bài học chờ ở
  `.tmp-session/S<nnn>-lessons-pending.md` (S247).
- "dừng session này", đúng thứ tự (S247): (1) chốt việc + đồng bộ Linear; (2) **kiểm nguồn thật** (task def + image SHA
  mỗi service, `/health` + `/health/ready`, migration mới nhất, Lambda, bảng job, PR còn mở) ghi `state-snapshot.md`;
  (3) lessons; (4) **draft Jira → Nghiệp duyệt → đăng** (S237, mỗi phiên); thứ Sáu thêm báo cáo tuần PR-20, trang
  quyết định tuần và agenda chủ doanh nghiệp (S310, skill bước 4a); (5) **rồi mới** ghi log local, prepend khối trỏ ngắn
  vào memory HOT (chỉ prepend), cập nhật `docs/backlog/README.md` (Status, issue mới; issue đã đóng rời backlog, bản
  export và archive giữ chúng) và tracker, mọi số lấy từ snapshot và kết quả Jira, rồi soạn sẵn lane phiên sau (slot
  `plan.json` + `.tmp-session/S<nnn+1>-lanes.json`, skill bước 6, S309 T5); (6) đưa **mọi repo (gốc + CIS, Booking,
  TripPlanner, Partner, Website, Infra) về main/master cây sạch**; root PR chờ thì agent điều phối tự merge
  (`python3 tools/github/ship_merge.py root#<n>`; tool đòi MỌI check xanh; `gh pr merge` trần bị hook `aa_shell_guard`
  SHIP-1 chặn, AA-1024).

## CONTEXT.md là nguồn sự thật khi thiết kế (BẮT BUỘC)
Đọc `CONTEXT.md` của repo trước khi thiết kế/sửa code và bám sát (stack, ranh giới, ownership);
`docs/ecosystem-architecture.md` cho cả hệ. Đổi kiến trúc/ranh giới → cập nhật CONTEXT.md cùng phiên. Code lệch
CONTEXT.md là mâu thuẫn cần làm rõ. UI kit (ADR 0016): never edit a file under `**/_kit/core/**` or `**/ui/core/**`
outside `frontend/app/_kit/core/` of an AA-CIS-App checkout (main or worktree): edit the CIS canonical copy, then sync
(`tools/kit/kit-sync.sh`); Claude hook `kit-core-edit-guard.sh`.

## Bài học → `skill/aa-lessons/SKILL.md`
Lỗi do làm sai cách / giả định sai → **ghi ngay** một nguyên tắc vào `skill/aa-lessons/lessons.md` (nguyên tắc — triệu
chứng → nguyên nhân (phiên, issue). Bắt bằng: …). Đọc mục của vùng code trước khi sửa. Kiểm được bằng test/CI → làm
guard rồi xoá dòng.

## ADR đặt ở đâu → `skill/ai-nghiep/references/adr.md`
"Đảo ngược quyết định thì repo nào phải sửa?": ≥2 repo → `AA-Ecosys/docs/adr/`; chỉ hạ tầng →
`infra/AA-CIS-Infra/docs/adr/`; một app → `apps/<repo>/docs/adr/`. ADR con trích dẫn ADR hệ sinh thái nó triển khai.

## "XONG", merge, deploy → `skill/aa-ship/SKILL.md`
- Merge + CI xanh CHƯA đủ. Issue có code backend chỉ Done khi: merge + CI xanh + deploy Dev **rollout COMPLETED** +
  **verify endpoint live** (curl 200 + shape). Commit/PR dùng `Refs AA-xxx` (KHÔNG `[AA-xxx]`/`Fixes`/`Closes`).
- Không merge/deploy backend khi bảng job của app (`shared.job`, `booking.job`, `crm.job`) còn job hoặc đang có wave
  (CI tự chặn; override chỉ Nghiệp, ghi lý do).
- **Đổi dữ liệu tour (AA-1428):** mọi lần viết lại, sửa hàng loạt, nhập, live / gỡ tour chỉ xong khi kiểm đồng bộ qua
  (`python3 tools/tour-sync/check.py plan` → chạy từng lệnh → `record`). Hook `tour-change-guard.sh` tự ghi nợ và chặn đóng
  wave, chặn Done của issue liên quan cho tới khi qua.
- **Ai merge** (S241 D-13; DM-11.5 v1.1, Nghiệp duyệt S243 N-1):
  - **Giai đoạn dev (bây giờ):** agent điều phối tự code → push → merge khi CI xanh → deploy → verify → báo cáo, kể cả
    PR bảo mật/hạ tầng. Subagent không merge (hook chặn). PR rủi ro (auth/quyền, migration/schema, CI/workflow/secret,
    xoá dữ liệu) → review độc lập trước (một subagent/lane review không viết PR đó), không chờ người.
  - **Từ prod đầu tiên / tenant trả tiền đầu tiên:** Nghiệp duyệt trước khi merge PR Terraform/IAM, migration,
    auth/bảo mật, xoá dữ liệu; PR app khác vẫn agent merge khi CI xanh.
- Merge: AA-CIS-App / AA-Booking / AA-Partner / AA-TripPlanner-Web dùng GitHub merge queue (AA-889, AA-1119):
  `python3 tools/github/ship_merge.py <Repo>#<n>` (không `update-branch`); repo gốc: `ship_merge.py root#<n>`. Một wave
  nhiều PR: MỘT lệnh `tools/github/ship_wave.py` (độc lập song song; chỉ chuỗi migration → copy → apply → PR code tuần
  tự), không viết script ship tay (AA-1024).

## Linear → `skill/aa-linear-issue/SKILL.md`
HỎI Nghiệp trước khi tạo issue mới. MỌI issue gắn 1 project (tối đa 100 issue chưa lưu trữ mỗi project; gần ngưỡng →
hỏi). Gói Free (250 chưa lưu trữ, KHÔNG nâng gói, S245): **1 issue = 1 lát việc giao được**, chi tiết ở plan/checklist
local; cuối phiên xuất issue đóng ra `docs/linear-export/` rồi archive (`python3 tools/linear/linear_export.py --archive --apply`).
KHÔNG xoá issue để trống chỗ. Đổi trạng thái chỉ khi có tiến độ thật + bằng chứng.

## Jira (chị Thư / người ngoài team) → `skill/aa-jira-update/SKILL.md`
Nháp → Nghiệp duyệt → mới đăng. Cập nhật mỗi phiên (mỗi issue tính năng ≤ 3–4 comment) + một báo cáo tuần PR-20 (S310);
chỉ báo cáo tuần tag `@thule` bằng mention node. Câu hỏi cho chủ doanh nghiệp không lên Jira: vào agenda chủ doanh nghiệp
(5 mục đầu danh sách chờ, kèm mặc định đang dùng) cho buổi gặp tuần. Ngắn gọn, đứng tên Nghiệp (không nhắc agent), không
mã Linear nội bộ. KHÔNG tự tạo issue Jira, KHÔNG tự đổi trạng thái khi báo tiến độ.

## Quyền MCP (Nghiệp đã cấp)
Notion: đọc + ghi (memory, comment). Linear: đọc + cập nhật trạng thái + tạo issue + comment.

## Ngôn ngữ → `.kiro/steering/language-convention.md`; DB → `.kiro/steering/db-schema.md` + `skill/aa-cis-schema/SKILL.md`
Không đoán tên bảng-cột: đọc `docs/architecture/db-schema-reference.md`. Xoá dữ liệu vĩnh viễn theo DRY RUN
(`skill/aa-cis-schema/references/destructive-ops.md`).

## Script gọi LLM chạy tay — PHẢI ghi cost
Script adhoc gọi Bedrock/OpenAI (A/B, threshold, backfill…) phải qua `LLMClient.generate()` và ghi `shared.llm_call_log`
(`record_call_sync`/`record_call_with_pool`, `stage="adhoc_<issue>"`, `role` ∈ `writer`/`judge`/`validate`/`embed`/
`decide`/`data`/`guard` theo DM-10.4 v1.10 + CHECK CIS 319; một dòng mỗi lần gọi, kể cả bị từ chối / lỗi; truyền
`**billed_fields(resp)`). Không gọi thẳng boto3 (AA-635: không log thì không truy được tiền).

## Chờ CI/deploy — KHÔNG poll liên tục
Chờ một khoảng đủ dài (CI ~3–5′, ECS ~2–5′) rồi kiểm một lần; ưu tiên `gh pr checks <n> --watch`. Không chồng nhiều
lệnh `sleep N; check` hay terminal song song.

## Môi trường
- git/terraform chạy từ đường dẫn WSL `/home/nghiep/...` (KHÔNG UNC `\\wsl.localhost`).
- Credential cho terraform/boto3 (profile acc2 = `aa365-sso`): KHÔNG `export $(…)` trần (lệnh lỗi/rỗng in toàn bộ env,
  lộ token, S244). Dùng công thức `aws configure export-credentials ... | env -u AWS_PROFILE` trong `bash -c` ở
  docs/onboarding.md (mục Account map / Terraform). Hết phiên SSO → Nghiệp chạy
  `aws sso login --sso-session aa-mgmt-sso --no-browser`; `aa365-admin` (MFA) chỉ dự phòng / break-glass.
- File tạm TRONG workspace `/home/nghiep/projects/AA-Ecosys/.tmp-session/` (gitignore), KHÔNG ra `~/`; dọn sau khi dùng.
- MCP Notion/Linear: connector claude.ai (`.claude/CLAUDE.md`); Linear endpoint `/mcp` (KHÔNG `/sse`).
- Google API key `aa-cis/dev/gdrive-photo-reader` KHÔNG cần đổi (Nghiệp chốt 02/10/2026).

## Đánh số phiên
Tiếp nối chuỗi trong memory Notion (nguồn chuẩn). Ghi rõ tác nhân (Claude Code / Claude Chat) mỗi entry.
