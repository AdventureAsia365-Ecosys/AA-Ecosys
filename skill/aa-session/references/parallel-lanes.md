# Lane code song song (Ultracode)

Một **lane** = một lát việc (~1 issue, 1 PR hoặc nhóm PR nhỏ) chạy trong một Workflow riêng. Trang này chỉ nói cách
chạy lane; luật hook subagent ở `SKILL.md` mục "Điều phối và subagent", mẫu brief ở
`ai-nghiep/references/handoff-prompt.md`, Definition of Ready ở `aa-linear-issue`, merge ở `aa-ship`.

## Khi nào

- Ultracode bật, phiên 12–15 issue (cỡ phiên: `SKILL.md` bước 3). Issue phải đủ Ready trước khi giao lane.
- Số lane cùng lúc theo RAM: tối đa 2 lane nặng (build/test/Playwright; tech lead chốt 10/12/2026), một `next build`
  mỗi lúc, chừa ≥ ~2 GB (`free -h` trước khi fan-out). Mỗi lane một thư mục scratch riêng. `lane_start_guard.py`
  (cổng 8) từ chối lane nặng thứ 3 khi 2 lane nặng còn chạy (mọi phiên trên máy; sổ `.tmp-session/lanes.json`, khoá
  `.tmp-session/lanes.lock`; lane thôi tính khi run workflow của nó kết thúc hoặc sau 4 giờ). Lane không build/test
  (docs, nghiên cứu) → `"heavy": "no: <lý do>"` trong `args` (bắt buộc có lý do; `false` trần vẫn tính là lane
  nặng; cờ `heavy` của file lane soạn sẵn không tự sang `args`); cố ý vượt trần → `"lane_cap": "skip: <lý do>"`; cả
  hai được ghi log. `"plan_gate": "skip: <lý do>"` chỉ bỏ cổng plan (2–3); cổng worktree, RAM và trần lane vẫn chạy.
- Cổng 3 (slot plan) chỉ kiểm issue của lane: mã `AA-<n>` đầu tiên trong goal cộng `"issues": ["AA-<n>", ...]` trong
  `args` (lane làm hai issue thì ghi issue thứ hai ở đây). Mã khác trong goal là ngữ cảnh (parked, follow-up phiên
  trước, "at go-live"): slot sai chỉ ghi log `LANE-WARN`, không chặn.
- **Bộ giao diện chung (UI kit core) — MỘT lane mỗi đợt (S309, T7).** Mọi thay đổi trong
  `frontend/app/_kit/core` ghi cùng một tệp mục lục (mã băm từng file) và cùng bộ ảnh mẫu, nên hai lane kit chạy song
  song gần như chắc chắn xung đột khi gộp, và mỗi lần đồng bộ sang 3 app thêm 3 PR + một vòng hàng chờ. Gom mọi việc
  kit của đợt (vd. Tabs, Callout, quy tắc tiền, filter/table) vào một lane, làm tuần tự bên trong lane, đồng bộ sang
  app một lần cuối đợt. `lane_start_guard.py` (cổng 7) từ chối lane thứ hai có goal chạm kit core (`_kit/core`, chữ
  "UI kit" / "kit core", `ui/core`, "kit sync"; bỏ qua khi từ NGAY trước là no/not/without/never (cho phép một từ
  đệm the/a/an/any/ui, không dấu câu) hoặc NGAY sau là "frozen" (từ riêng, không phải "frozen-columns");
  `"kit": true|false` trong args thì tin args; lane không bị tính là kit dù goal nhắc kit được ghi log `LANE-WARN`) khi lane kit khác của cùng phiên còn chạy (còn worktree, hoặc mới
  khởi động < 2 giờ chưa có worktree; ghi ở `.tmp-session/kit-lanes.json`). Cố ý chạy song song (component rời nhau,
  tech lead đồng ý) → `"kit_parallel": "skip: <lý do>"` trong args, được ghi log.

## Luồng một lane

1. **Gọi Workflow** với script `tools/workflows/lane.js`, `args` là JSON viết inline (không chuỗi giữ chỗ):
   `{"key": "<lane>", "goal": "AA-xxx: <lát việc + đường dẫn plan>", "session": "S<nnn>", "date": "<dd/mm/yyyy>",
   "tier": "S", "budget": 4, "migStart": {"cis": <N>}, "lenses": [...]}`. `migStart` (gợi ý số migration theo owner)
   và `lenses` không bắt buộc. **Tier + budget bắt buộc (AA-1425 I, S314):** `tier` ∈ XS / S / M / L (XS ≤ 2 file, ít
   rủi ro, thường điều phối tự làm; S một agent; M / L lane đầy đủ), `budget` = triệu W (đơn vị
   `tools/session/measure.py`, W = input + 2×cache write + 0,1×cache read + 5×output), số > 0 và ≤ 200;
   `lane_start_guard.py` (gate 11) từ chối lane thiếu một trong hai. Brief in "TIER …, BUDGET about …M W";
   `review_plan` trả lại tier + budget để cuối phiên so với W đo được. **`settings` bắt buộc (AA-1449, S317):** một
   dòng nói con số nào của lát việc là setting (`"hold window = cis.ops.hold_days (mới)"`, hoặc `"none: <lý do>"`);
   lane.js từ chối lane thiếu nó và in thành dòng `SETTINGS` của brief (luật tech lead S279: ngưỡng là setting).
   Issue có spec (AA-1137): thêm `"spec": ".kiro/specs/AA-<n>-<slug>"` (đường dẫn từ gốc workspace) và
   `"tasks": ["T1", "T2"]` (một nhóm task, thường của một repo). `lane_start_guard.py` khi đó kiểm spec `approved` /
   `in-progress`, task có và chưa tick, không lane khác trong phiên giữ task đó (`.tmp-session/spec-claims.json`);
   lane trả thêm `trace[]` và có thêm lens review `spec`. Spec ở repo gốc thì điều phối tick task trong root PR.
   **Context pack (AA-1425 A):** lưu issue (JSON của Linear `get_issue` + comment, hoặc bản export `.md`) vào
   `.tmp-session/S<nnn>/`, rồi `python3 tools/workflows/context_pack.py AA-<n> --issue-file <file> --repo <repo>...
   --paths <glob>... --out .tmp-session/S<nnn>/pack-<lane>.md` (trần 60 kB, `--max-bytes`; phần bị cắt ghi ở mục
   "Cut for size"); thêm `"context_pack": "<đường dẫn>"` vào `args`. Mọi bước (implement, fix, review, re-review) chỉ
   đọc pack thay cho issue / CONTEXT.md / lessons; reviewer nhận diff + dữ kiện Prep (file đổi, mức rủi ro) + pack,
   không tự đi tìm lại. Không có `context_pack` → lane chạy như cũ.
2. **Implement:** agent lane làm trong worktree đường dẫn tuyệt đối của riêng nó, chỉ commit local.
   **Prep (AA-1420):** một agent nhẹ (sonnet, effort low) đọc `git diff --name-only` thật của mỗi nhánh; danh sách
   dùng để tính số reviewer là HỢP của danh sách lane báo và danh sách git (chỉ thêm, không bớt), đường dẫn lane bỏ
   sót vào `review_plan.prep_missing`. Model theo bước: `args.models` đổi được `implement` / `prep` / `review` /
   `fix`; **model review theo tier (AA-1425 I):** sonnet cho XS, S và M ít rủi ro (`riskOf` = low), opus cho diff chạm
   mẫu đường dẫn rủi ro và cho L; `args.models.review` chỉ được mạnh hơn luật đó (yếu hơn thì lane nâng lên và ghi
   log; haiku, hoặc sonnet cho L, bị từ chối ngay lúc gọi). Re-review luôn opus (`args.models.rereview` bị từ chối);
   bảng loại agent ở `ai-nghiep` mục "Model theo lane".
3. **Review theo mức rủi ro (S309, T6):** lane trả `changed_files` cho mỗi PR; `lane.js` (`riskOf`, danh sách mẫu
   đường dẫn rủi ro ở MỘT chỗ, test trong `tools/workflows/test_lane.cjs`) xếp lane:
   - **ít rủi ro** — mọi file là tài liệu (markdown; trong `docs/` chỉ file chữ/dữ liệu/ảnh), test, file chữ hiển thị
     dạng dữ liệu (`.json`/`.yaml`/`.po`… trong `messages/`, `locales/`, `i18n/`, `copy/`; code trong các thư mục đó
     vẫn là code), hoặc tool repo gốc thuộc danh sách cho phép (`tools/docs`, `catalogue`, `adr`, `spec`, `contracts`,
     `project-kit`, `delivery`, `finops`, `uat`) →
     **1 reviewer** độc lập giữ mọi lens (và phải xác nhận diff chỉ gồm các file đó, không thì finding blocking
     "risk class understated");
   - **còn lại** (CI/workflow, hook agent, tool ship/guard/ops/security/llm/kit/skills/data/workflows (kể cả `lane.js`),
     UI kit core, secret/password/key, AWS/ECS/rollback/deploy, IAM/Terraform, migration/schema, auth/quyền/tenant,
     tiền, xoá dữ liệu/retention, dependency, code app; PR đánh `risky`; thiếu `changed_files`) → bộ lens đầy đủ như
     cũ: (a) đúng + khớp spec, (b) bảo mật + an toàn dữ liệu, cộng lens luôn bật (settings, spec).
   `"reviewers": 1 | 2` trong args ép số reviewer. Đổi `lenses` khi lane có rủi ro khác (ví dụ UI kit, hiệu năng).
   Kết quả workflow có `review_plan` (số reviewer, mức rủi ro, lý do).
4. **Fix:** một lượt sửa cho finding blocking/major; finding bị bác phải có lý do. Tiêu đề / thân PR mà
   `pr-title.yml` của repo gốc sẽ từ chối (tiêu đề không `<type>: ...` hoặc có mã issue, từ khoá đóng issue, mã issue
   không nằm trên dòng `Refs`, thiếu dòng `Refs`) là finding major của cùng lượt sửa (S310 C3 mục 1, AA-1420); còn
   sót sau lượt sửa → `pr_text` trong kết quả, điều phối sửa trước khi mở PR.
   Kết quả có `needs_review` (S327) = lỗi nặng đã sửa mà chưa ai xem lại bản sửa: điều phối gửi một reviewer độc lập
   đọc bản sửa **trước khi merge**, dù `ready` là true.
5. **Kết quả ngắn (AA-1425 B):** workflow trả JSON gọn: `prs[]` (repo, branch, worktree, title, `changed_files_count`,
   risk, `live_steps` ≤ 8 dòng), `notes_vi` ≤ 6 dòng, `followups`, số finding, `review_plan`, `pr_text`, và
   `detail_file` = `.tmp-session/<phiên>/lane-<key>-detail.json` (thân PR, test, `changed_files` đủ, finding, trace;
   do bước Record — agent nhẹ — ghi rồi kiểm số ký tự). Chỉ mở `detail_file` khi cần. Ghi file hỏng hoặc lệch →
   `detail_file: null` và toàn bộ chi tiết trả kèm trong `detail`.
6. **Điều phối** mở PR bằng `python3 tools/github/ship_open_prs.py <wf_id | detail_file>` (tiêu đề, body, branch,
   ready lấy từ `prs[]` đầy đủ cuối cùng của journal — bỏ qua `prs[]` của bước Prep; `detail_file` chỉ bổ sung
   changed_files khi bước Record báo `written: true`, đúng số ký tự và khớp body, nếu không thì bỏ qua kèm cảnh báo; kiểm
   worktree/tiêu đề/`Refs` trước khi push, push không force, in `live_steps`; `--dry-run` để xem trước),
   merge bằng `ship_merge.py` / train (`aa-ship`, `references/merge-trains.md`), rồi chạy `live_steps`. PR cố ý xoá
   file (S309, T9): đánh dấu riêng PR đó `'<repo>#<n>@allow-deletes=<đường dẫn>[,<glob>]'` (liệt kê đúng file xoá;
   `**` qua nhiều thư mục) hoặc `'<repo>#<n>@allow-deletes'` (mọi file của PR đó); các PR khác trong đợt vẫn bị chặn
   xoá. `--allow-deletes` cả đợt vẫn còn nhưng tránh dùng.
7. **Dọn worktree (S309, T2):** `ship_wave.py` tự `git worktree remove` worktree lane của mỗi PR vừa merge khi cây
   sạch, HEAD đúng head đã merge và không còn take UAT chưa upload (in ra từng worktree đã xoá / giữ + lý do;
   `--keep-worktrees` để giữ). Worktree của các đợt trước: `python3 tools/github/wt_clean.py` (dry run, liệt kê mọi
   worktree dưới `.tmp-session/wt/` + trạng thái PR) rồi `--apply`. Branch local được giữ.

## Luật trong brief

Khối `COMMON` của `lane.js` là dạng workflow của mẫu brief giao việc. Mỗi dòng trong đó là guard cho một bài học
(`aa-lessons`): fixture tên hư cấu, `**billed_fields`, số migration + `git grep '<số cũ>_'`, `openapi.json` theo bản
CI, nhãn model chứa "api" mỗi dòng một nhãn, test integration `cis_app` cấp quyền tạm + đọc theo tên cột, RAM, cấm
push/merge/ECS exec. Thêm luật mới → sửa `COMMON` trong `lane.js` (một nguồn), không chép vào brief từng lane.
Khi một dòng `COMMON` đã là guard, dòng bài học tương ứng trong `lessons.md` có thể rút gọn (`aa-lessons` §4).
Dòng `COMMON` có điều kiện (AA-1425; mỗi dòng chỉ áp dụng khi tool đã có, xem `--help`): kiểm cuối lane một lệnh
`tools/workflows/lane_checks.py <worktree>...` (thay pre-push, gitleaks, change guard, doc impact, catalogue,
migration preflight chạy lẻ; thêm `ci-parity`: các suite CI mà pre-push nhanh bỏ sót, theo
`tools/workflows/lane_parity.json`, chỉ chạy khi diff chạm đầu vào của chúng; lane CIS sửa router truyền `--integration`
để chạy các file integration nêu route đó); migration mới đặt số `NEXT_<owner>` khi có `tools/github/mig_number.py` (điều phối gán
số lúc ship); `tools/db/q.sh` chỉ điều phối chạy. Điều phối xem trạng thái ship / PR / CI / rollout bằng
`tools/github/ship_status.py` thay cho nhiều lệnh lẻ. Bảng tool: `tools/workflows/README.md`.
Docs impact (AA-1132 A6): `COMMON` bắt mỗi lane chạy `tools/docs/doc_impact.py check` trong từng worktree trước khi trả
kết quả, sửa trang OPEN cùng repo trong cùng PR, đưa trang repo gốc chưa sửa vào `followups` và ghi dòng `Docs-impact:`
trong `pr_body`; điều phối gom các trang repo gốc đó vào root PR cuối phiên (`SKILL.md`, Kết thúc phiên bước 2).

## Sau rate limit / usage limit

- Lane chết giữa chừng → chạy lại Workflow với `resumeFromRunId` của run cũ: lane đã xong giữ kết quả, chỉ lane chết
  chạy lại.
- Run không resume được → launch lại lane với `"resume": true` trong args: agent mới tiếp từ trạng thái worktree
  (`git status`, `git log`, implementation notes) và báo `resumed_state` trước khi sửa gì, không làm lại từ đầu.
  `lane_start_guard.py` từ chối launch mới (không `resumeFromRunId`) khi worktree của lane đã có mà thiếu `resume: true`.
- **Bàn giao tự động (S309 T11, tech lead duyệt):** cứ ~30 phút, và ngay khi mở hay xong một lane, ghi vào checklist
  mục "Nối lại" gồm: mỗi lane (key, run id, scriptPath, worktree, trạng thái); mỗi lệnh ship / nền đang chạy; bước kế.
  Chạm trần lượt dùng → đổi tài khoản, đọc mục đó, nối lại trong ~5 phút, không phải tìm lại trong transcript.

## Điều phối kiểm trước khi tin review

- Worktree trong `prs[]` có thật và có commit vượt base (`git -C <wt> log --oneline <base>..HEAD`). Review "approve"
  trên nhánh rỗng là review không có gì.
- Lane trả `ready=false` → đọc `blocked_reason`, quyết định làm tiếp bằng tay hay đưa vào checklist là chặn thật.
