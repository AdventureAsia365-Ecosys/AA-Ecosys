# Code mode cho phiên AA trong Claude Code — S313 (15/12/2026)

Tác nhân: Claude Code (lane l1 của S313, AA-1418). Nghiên cứu ngắn cho tech lead: "code mode" là gì, Claude Code đang
cho gì, bước nào của phiên AA nên chuyển sang script, xếp hạng theo lợi ích. Số đo trong bài lấy từ lần chạy thử
`tools/session/snapshot.py` trên Dev ngày 15/12 (chỉ đọc).

## 1. Tóm tắt

- **Code mode** = agent không gọi từng tool rồi đọc kết quả thô, mà gọi (hoặc viết) **code** điều phối nhiều lệnh, lọc dữ
  liệu trong code, chỉ trả về bản tóm tắt. Lợi ích chính: ít lượt gọi tool, ít token rác trong context, kết quả tất định
  (code kiểm, không phải mô hình tự tổng hợp).
- Ở AA, phần lớn lợi ích lấy được **không cần hạ tầng mới**: script trong repo + lệnh slash + hook đã đủ. Không đề xuất
  dựng sandbox chạy code do agent tự viết cho bước live (rủi ro quyền, trái hook subagent).
- Đã làm trong lane này: (1) `tools/session/snapshot.py` — mọi kiểm đầu/cuối phiên trong **1 lệnh** thay ~30 lệnh tay,
  in 10–15 dòng OK/DRIFT, bằng chứng thô ghi file; (2) bản ghi phiên ghi dần + nháp Jira sinh tự động (AA-1419);
  (3) `/aa-start`, `/aa-end`; (4) vá lỗ hổng hook: bước ECS exec trong script bị từ chối khi chạy từ subagent.
- Đề xuất tiếp (cần tech lead duyệt tạo issue): helper query DB có giới hạn output, script đếm wave, gói kiểm cuối lane
  một lệnh, đọc Jira/Linear hàng loạt cuối phiên (mục 4).

## 2. Code mode là gì (nguồn gốc)

| Nguồn | Ý chính |
|---|---|
| Cloudflare, "Code Mode: the better way to use MCP" (blog, 26/09/2025) | Đổi các tool MCP thành một API TypeScript; mô hình viết code gọi API đó trong sandbox (V8 isolate), chỉ kết quả cuối quay lại mô hình. Lập luận: mô hình viết code tốt hơn là gọi tool, và chuỗi nhiều lệnh không phải đi qua context từng bước. |
| Anthropic Engineering, "Code execution with MCP: building more efficient agents" (11/2025) | Trình bày MCP server như file code trên filesystem; agent chỉ nạp định nghĩa tool cần dùng và lọc dữ liệu lớn trong code. Ví dụ trong bài: một luồng từ ~150.000 token còn ~2.000 token. Đổi lại cần môi trường chạy code an toàn (sandbox, giới hạn tài nguyên, theo dõi). |

Hai bài cùng một kết luận: **đưa phần "gọi nhiều lệnh + lọc dữ liệu" ra khỏi vòng hội thoại**. Cách làm cụ thể tuỳ nơi
tài nguyên nằm.

## 3. Claude Code đang cho gì, và AA dùng thế nào

| Cơ chế | Có sẵn | Dùng ở AA |
|---|---|---|
| Script trong repo gọi qua Bash | Có | Đã dùng nhiều (`guard_runs.py`, `ship_wave.py`, `close_outputs.py`); S313 thêm `snapshot.py`, `record.py`, `jira_drafts.py`. Đây là "code mode" rẻ nhất: code đã review, có test, chạy tất định. |
| Nạp schema tool MCP khi cần (deferred tools / ToolSearch) | Có | Phiên có hàng trăm tool connector nhưng chỉ tên nằm sẵn trong context; schema nạp khi gọi. Không cần làm thêm. |
| Lệnh slash `.claude/commands/` | Có | S313 thêm `/aa-start`, `/aa-end`: thứ tự cố định, ít bước nhớ. |
| Hook PreToolUse (biết subagent qua `agent_id`) | Có | `subagent-guardrails.sh` chỉ đọc **dòng lệnh** → script làm ECS exec bên trong lọt qua. S313: chặn thêm `snapshot.py --live`, và script tự từ chối khi chạy trong worktree lane hoặc có `AA_SUBAGENT`. |
| Subagent / Workflow lane | Có | Lane code song song (đã có). Không giao bước live cho lane. |
| Agent viết code tuỳ ý gọi MCP trong sandbox (đúng nghĩa Code Mode) | Không có sẵn cho connector claude.ai trong CLI | Không đề xuất: bước live cần kiểm soát quyền; script trong repo (có review, test) an toàn hơn code viết vội. |

## 4. Ứng viên trong phiên AA, xếp hạng

Số lượt gọi "hiện tại" là ước lượng (mô tả của AA-1418: ~30 kiểm mỗi đầu/cuối phiên; các dòng khác đếm theo skill),
chưa đếm từ log; số "sau" đo trong lần chạy thử 15/12. Số đo thật từng phiên bắt đầu từ S313 (mục 6).

| # | Bước | Hiện tại | Sau khi chuyển sang script | Trạng thái |
|---|---|---|---|---|
| 1 | Kiểm trạng thái đầu + cuối phiên | ~30 lệnh tay mỗi lần (STS, 8 service + revision, 7 health, migration 4 owner, 3 bảng job, gateway, 7 repo, guard, lịch, WIP, lane), vài chục KB output thô vào context | **1 lệnh**, 10–15 dòng tóm tắt; bằng chứng thô ghi file. Đo 15/12: sts+ecs+health 9 s; guards ~5,5 phút khi chạy tuần tự, nay chạy song song với các section khác | Xong (AA-1418) |
| 2 | Chốt phiên: bản ghi + nháp Jira | Viết bản ghi cuối phiên từ trí nhớ; nháp Jira viết tay theo chủ đề commit | Ghi dần 1 lệnh mỗi kết quả (`record.py add`); nháp Jira sinh từ bản ghi + snapshot (`jira_drafts.py`), chỉ việc đã ship, gỡ mã nội bộ | Xong (AA-1419) |
| 3 | Gói kiểm cuối lane (pre-push, gitleaks, change guard, doc impact, catalogue) | Mỗi lane 6–10 lệnh, mỗi lệnh một lượt đọc output | Một lệnh `tools/workflows/lane_checks.py <worktree>` in 1 dòng mỗi check | Đề xuất |
| 4 | Query DB qua ECS exec + S3 | Agent viết script tạm, chạy `ecsx.sh`, đọc output dài | `tools/db/q.sh` (orchestrator) với giới hạn dòng / cột, đếm thay vì liệt kê | Đề xuất (đã nêu trong AA-1418) |
| 5 | Đếm wave (rerun) | Nhiều query đếm tay mỗi wave | Một script đếm theo wave object, in bảng ngắn | Đề xuất |
| 6 | Rà Jira / Linear cuối phiên | Hàng chục lượt MCP đọc issue + comment | Script đọc hàng loạt (read-only) ra file, agent đọc tóm tắt | Đề xuất |
| 7 | Đóng gói skill, export Linear | Đã là script | Giữ | Không đổi |

Khuyến nghị: làm #3 trước (mọi lane đều hưởng, không đụng AWS), rồi #4 (rủi ro dữ liệu cá nhân → giữ hook PII, chỉ
điều phối chạy), #6, #5.

## 5. Hàng rào cho script có bước live

- Script chỉ đọc được gọi tự do; bước live (ECS exec, ghi AWS) tách sau cờ `--live` và **ba lớp**: (1) không có cờ thì
  in "not run (live step...)"; (2) có cờ mà chạy từ worktree lane `.tmp-session/wt/` hoặc có `AA_SUBAGENT` → "not run
  (subagent)"; (3) dòng mới trong `.claude/hooks/subagent-guardrails.d/50-aa.txt` chặn lệnh subagent có `snapshot.py ...
  --live`. Test: `tools/session/test_snapshot.py` (SubagentGuardTest) + `test_subagent_guardrails.sh`.
- Áp cùng mẫu cho script mới có bước live (#4): tên script vào file pattern của hook, script tự từ chối trong worktree.

## 6. Số đo để so sánh các phiên sau

Từ S313 bản ghi phiên có `metrics` (log in mục "Số đo phiên"): tổng lượt gọi tool của điều phối, lượt gọi cho bước kiểm
đầu phiên (mục tiêu 1), phút từ đầu phiên tới PR đầu tiên, số lần tech lead phải can thiệp. S313 là phiên mốc; so sánh
sau 3 phiên dùng `/aa-start` + `/aa-end`.

## Nguồn

- Cloudflare blog: <https://blog.cloudflare.com/code-mode/>
- Anthropic Engineering: <https://www.anthropic.com/engineering/code-execution-with-mcp>
- Claude Code docs: lệnh slash, hook, subagent — <https://docs.claude.com/en/docs/claude-code/overview>
