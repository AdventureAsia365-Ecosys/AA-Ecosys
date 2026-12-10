# Rà soát cách làm việc hằng ngày — S310 (10/12/2026)

Tác nhân: Claude Code (workflow 5 góc nhìn + phản biện + tổng hợp). Phạm vi: phiên S300–S309, checklist S310, lessons,
skill, hook, tool ship, git log từ 25/11. Chỉ đọc, không đổi gì. Mọi số có nguồn; số do lệnh đếm ghi rõ lệnh.

## 1. Tóm tắt

- **Đánh giá chung:** nhịp giao hàng tốt. Khoảng 75% commit của agent ở repo app là code sản phẩm, sổ sách chỉ ~5% commit.
  Hệ guard + merge queue + định nghĩa "Done = live" đang giữ chất lượng. Giữ nguyên các thứ đó (mục 4).
- **Vấn đề 1 — An toàn dựa vào "lời dặn" hơn là "quyền":** shell của agent chạy bằng token GitHub quyền admin tổ chức.
  Allowlist toàn cục duyệt sẵn cả `aws rds *`, `aws secretsmanager *`. Terraform apply chạy local không qua plan_guard.
  Bối cảnh auto-mode vẫn mô tả chương trình cũ. Dữ liệu pilot thật sẽ nằm trên chính Dev này.
- **Vấn đề 2 — Một người là nút cổ chai:** danh sách chờ tech lead có 79 gạch đầu dòng (~49 KB). Ít nhất 14 mục đã xong
  mà vẫn treo. Chưa có người giữ khoá thứ hai (đã chờ 21 ngày). Câu hỏi gửi chủ doanh nghiệp qua Jira không được trả lời.
- **Vấn đề 3 — Máy 10 GB và lane song song:** trần "2 lane nặng" mới ghi trong log, code vẫn ghi 3. Brief lane còn bảo
  chạy cả bộ test mà hook từ chối (530 lần RAM-1). S309 OOM làm dừng mọi workflow. Thêm vào đó, skill Claude Code đang
  nạp là bản cũ.
- **Hướng sửa:** 5 việc agent tự làm ngay, chia phần ≤2 giờ (~14 giờ agent, 2–3 lane). 4 việc cần anh quyết (~1 buổi của anh). 3 việc lớn xếp lane
  trong 1–2 tuần. Không xây thêm công cụ quy trình ngoài danh sách này.

## 2. Số liệu nền

| Chỉ số | Giá trị | Nguồn |
|---|---|---|
| Phiên trong 10 ngày | 10 phiên (S300–S309, 01–09/12), ~5,4–13,2 giờ/phiên | `ls docs/sessions` (10 file 2026-12-0*); đầu log từng phiên |
| Phiên bị ngắt quãng | 9/10 (đổi tài khoản / chạm trần dùng: S301–S303, S305–S308; OOM: S300, S309) | đầu log các phiên |
| Commit merge từ 25/11 (6 repo) | 871; trong đó 369 chạm `risky_paths` (~23/ngày) | git log; `tools/github/change_control.json` |
| Commit repo gốc từ 01/12 | 126, trong đó 10 "session close" | `git log origin/master --since=2026-12-01` |
| Tỷ lệ sổ sách vs code | 22/431 commit agent 01–09/12 là sổ sách (~5%); app: CIS 91/119, Booking 72/84, Partner 55/65 là feat/fix | git log các repo |
| File chạm bởi 1 PR chốt phiên | 39 file (S309, 182bdb6b), ghi vào ~17 nơi | `git show --stat 182bdb6b`; aa-session SKILL.md:108,139-143,176-258 |
| Thời gian chốt phiên (snapshot → PR merge) | trung vị ~34 phút (10–68); 2–4 PR chốt/phiên ở 6/10 phiên | state-snapshot.md + mergedAt |
| Ship/wave chạy lần đầu thành công | 45/97 (46%); 13–14 lần lỗi vì SSO hết hạn giữa chừng | `.tmp-session/S30[5-9]/{wave,ship}*.log` |
| Mở → merge PR (p50 / p90) | CIS 27 / 162 phút; Booking 26 / 179; Partner 16 / 115; gốc 8 / 87 | gh pr list từ 30/11 |
| Deploy đỏ sau merge | 33/564 lần chạy; TP web 12/94 (~13%), đỏ chập chờn 13 ngày | gh run list từ 25/11 |
| Guard chặn | 1.238 dòng: RAM-1 530 (+52 override), ZSH-1 244, LANE-1 166, PKILL-1 122 | `.tmp-session/guard-hits.log` |
| Bài học có guard máy | 116/391 dòng Guard (30%); 57 "pending", 38 trong đó trỏ AA-1024 đã Done | `grep 'Guard:' skill/aa-lessons/lessons.md` |
| Sự cố lặp: trùng số migration | 9 dòng bài học, 8 phiên, luật mâu thuẫn nhau | lessons.md:24,59,60,80,89,106,181,452 |
| Sự cố lặp: chữ trong thân/tiêu đề PR | ~10 phiên, còn xảy ra ở S310 | lessons.md:98,165,439,455,500; S310-lessons-pending dòng 4 |
| WIP (In Progress + In Review, trần 8) | S306 12, S308 16, S309 19, S310 20 lúc mở | `.tmp-session/S30x-checklist.md`; S310-checklist dòng 9 |
| Danh sách chờ tech lead (backlog §2) | 79 gạch đầu dòng, 49 KB; 33/46 mục chờ cũ hơn 14 ngày | docs/backlog/README.md:25-106 |
| `plan.json` waiting | 65 dòng; 23 dòng trỏ issue đã đóng; 7 cách gọi cho 3 người | docs/backlog/tracker/plan.json |
| Backlog README | 1.058 dòng / 245 KB, ~78% là lịch sử (§5) | `wc -l docs/backlog/README.md` |
| Jira | 65 comment / 14 ngày (47 @mention), 0 trả lời từ chủ doanh nghiệp; nháp 2.232 dòng / 10 phiên | Jira project PR; `wc -l docs/audits/*S30*/jira-*.md` |
| Lịch vận hành có hạn | 84 dòng, 0 quá hạn | `ops_calendar.py status` |

## 3. Đề xuất xếp hạng (12 mục, đã qua phản biện, đã gộp trùng)

### Nhóm A — Làm ngay (agent tự làm, mỗi phần ≤ 2 giờ)

**A1. Máy và lane: một con số trần, bỏ lệnh "chạy cả bộ test" trong brief lane** — an toàn + hiệu quả, cao
- *Vấn đề:* sau OOM S309, log ghi "tối đa 2 lane nặng" (S309 log :133, :151; S310-checklist "RAM 9,7 GB → tối đa 2").
  Nhưng code và skill vẫn ghi 3: `tools/workflows/lane.js:81`, `parallel-lanes.md:10-11`, `aa-session/SKILL.md:252`,
  `shell_guard_core.py:57 MAX_HEAVY=3`. `lane_start_guard.py:77` chỉ xem RAM còn trống, không đếm số lane đang chạy.
  `lane.js:139` bảo lane Partner chạy cả `pytest tests/unit` có coverage, đúng thứ RAM-1 từ chối. Kết quả: 173 lần chặn
  trên worktree Partner, 38/52 lần override là Partner.
- *Làm gì:* (1) bỏ dòng `lane.js:139`, thay bằng "chạy test của file đã sửa + coverage module đã sửa". Ngưỡng 90% tổng để
  CI lo (5 phút, runner miễn phí). (2) Một hằng số trần duy nhất (2) mà `lane_start_guard` đọc. Guard đếm các lane đang
  chạy thật qua `.tmp-session/lanes-live.json` ghi lúc mở lane, rồi sửa 3 chỗ văn bản cho khớp. (3) Sửa chú thích cũ
  "5.000 unit test" ở `aa_shell_guard.py:38`. (4) Khi từ chối, in 5 tiến trình tốn RAM nhất (mọi tên), không chỉ
  "Heavy processes: none".
- *Được gì:* hết vòng "bị chặn → override", giảm nguy cơ OOM làm dừng cả phiên.
- *Chi phí / ai:* agent ~2,5 giờ. Thêm 15 phút của anh: gỡ extension VS Code phía WSL không dùng (kiro đã bỏ, gemini,
  codex, chatgpt, dotnet, aws-toolkit…). VS Code server đang chiếm ~1,36 GB, và có lúc ffmpeg render ~1 GB chạy song song.
- *Đo sau 2 tuần:* lần chặn RAM-1 trên worktree Partner = 0, override Partner = 0, OOM = 0, mở lane nặng thứ 3 bị từ chối
  kèm con số.
- *Rủi ro:* coverage Partner đỏ trên CI nhiều hơn một chút. Worktree cũ có thể bị đếm nhầm nên chỉ đếm lane có run id
  đang chạy.

**A2. Claude Code đọc skill từ repo, không đọc bản claude.ai cũ** — cả hai, cao
- *Vấn đề:* bản skill đang nạp lệch với repo ở mọi skill AA: aa-session 146 dòng, aa-ui-verify 108, aa-jira-update 75,
  aa-ship 73… Bản nạp có ngày 25/10–28/11, trong khi repo có 39 commit vào `skill/` từ 25/11. Không có `.claude/skills`.
  Hậu quả thật: S310 mở phiên báo WIP 13/8 thay vì 20/8 (S310-lessons-pending dòng 2).
- *Làm gì:* tạo symlink `.claude/skills/<tên>` → `../../skill/<tên>` cho 10 skill AA. Thêm một dòng kiểm đầu phiên
  (chỉ đọc) báo "STALE <skill> <n> dòng". Zip chỉ còn dùng cho Claude Chat.
- *Chi phí / ai:* agent 1 giờ. Anh 5 phút: tắt hoặc gỡ bản claude.ai trong Claude Code để không có 2 skill cùng tên.
- *Đo:* đầu phiên báo 0 skill lệch, không bài học nào do skill cũ từ S311.
- *Rủi ro:* nếu cả hai bản cùng hiện, agent vẫn có thể chọn bản cũ, nên bước gỡ của anh là bắt buộc.

**A3. Siết guard của subagent (kết nối MCP + biến override) và bớt chặn nhầm lệnh chỉ-đọc** — an toàn, trung bình
- *Vấn đề:* `subagent-mcp-guardrails.sh:13-19` chỉ chặn GitHub, Linear, Notion, Vercel, Atlassian. Subagent vẫn gọi được
  Drive `share_file`/`trash_file`, Sheets `update_values`, Claude Docs `update/delete`, Figma `use_figma`, Sentry
  `update_issue`, artifacts `publish/delete`, Notion `calendar-create`. Mặt khác, guard lệnh shell so khớp nguyên văn,
  nên chặn cả `grep`/`sed -n`/`git log` chỉ vì có nhắc tên tool ship. Lần rà soát này bị chặn 3 lần.
- *Làm gì:* (1) đảo luật MCP thành mặc định từ chối: subagent chỉ được động từ đọc (get_, list_, search, read, fetch,
  query, find, whoami, guide). (2) Thêm pattern để subagent không đặt được `AA_ECSX_BYPASS` và `AA_SKIP_GITLEAKS` (15
  phút). (3) Miễn chặn một lệnh chỉ khi MỌI đoạn pipe là chương trình chỉ-đọc (grep, rg, sed -n, cat, head, tail, wc,
  git log/show/diff) và không có `-exec`, `$(`, backtick, `| sh`, `xargs`. Không xoá chữ trong ngoặc kép, vì làm vậy sẽ
  để lọt `python3 -c "...git push..."`.
- *Chi phí / ai:* agent ~2,5 giờ. Đây là PR guard nên cần một subagent khác review độc lập.
- *Đo:* test có một ca cho mỗi connector ghi. Tool ghi của connector mới bị chặn mặc định. Lệnh chỉ-đọc không còn bị chặn
  nhầm, mọi ca red-team cũ vẫn bị chặn.
- *Rủi ro:* lane cần gọi MCP ghi sẽ bị chặn. Hiện không lane nào cần.

**A4. Nhìn thấy được: nhật ký guard có giờ/phiên, đỏ-sau-deploy hiện ra sớm, 3 con số mỗi phiên** — hiệu quả (gián tiếp an toàn), trung bình
- *Vấn đề:* `guard-hits.log` chỉ có `{rule, what}`, không có giờ, phiên hay agent. 7 dòng "ECS-1 override" là dữ liệu
  test lọt vào. Hook PII, subagent và kit không ghi gì. Audit S300 đã nêu (working-process.md:65), chưa làm. Vì vậy quyết
  định T10 của S309 ("đo 1 tuần rồi quyết RAM") hiện không đo được. Riêng deploy: TP web đỏ 12/94 lần, chập chờn 13 ngày,
  mà `start_red` chỉ báo khi lần chạy MỚI NHẤT đỏ quá 12 giờ.
- *Làm gì:* (1) một hàm ghi chung cho mọi hook: ts, session, agent_id, hook, rule, quyết định, 200 ký tự lệnh (che chuỗi
  giống token), RAM trống, swap, số lane. Test ghi ra đường dẫn tạm (`AA_GUARD_LOG`). (2) Một vòng lấy mẫu RAM 60 giây
  vào `.tmp-session/mem-samples.csv`. (3) `start_red` thêm dòng cho mỗi workflow deploy có ≥2 lần đỏ hoặc tỷ lệ đỏ >5%
  trong 7 ngày. Smoke/visual đỏ sau deploy cập nhật MỘT issue hygiene mỗi workflow, không mở mới mỗi lần. Spec đỏ quá 2
  deploy thì phải sửa hoặc cách ly, có người và ngày. (4) Bản ghi phiên có 3 số: phút chốt phiên, WIP lúc mở, tỷ lệ ship
  lần đầu thành công. Ghi thêm phút bị ngắt quãng.
- *Chi phí / ai:* agent ~4 giờ, chia 2 lane nhỏ.
- *Đo:* 17/12 có báo cáo 1 dòng (lần chặn mỗi phiên theo rule, số phút RAM dưới 4 GB) để quyết T10 bằng số. Tỷ lệ deploy
  đỏ/tuần <2%, đỏ chập chờn dài nhất <2 ngày.
- *Rủi ro:* quota Linear Free, nên chỉ cập nhật 1 issue mỗi workflow.

**A5. Dọn sổ sách bước 1: danh sách chờ, backlog, bài học "pending" trỏ issue đã đóng** — cả hai, cao
- *Vấn đề:* backlog §2 có 79 mục, ít nhất 14 mục đã xong vẫn treo. Ví dụ: S309 (a) bật tracing đã làm ở #1219, S309 (b)
  GL-02/03 đã làm ở #1218, GuardDuty đã bật theo G7. `plan.json waiting` có 23/65 dòng trỏ issue đã đóng, và cùng một
  người được gọi bằng nhiều tên. Công cụ báo đỏ khi chờ người quá 21 ngày đã có (`plan_sync.py:36-39`, AA-1283) nhưng 0
  issue gắn tag nên không bao giờ đỏ. 38 bài học ghi "Guard: pending AA-1024" trong khi AA-1024 đã Done, và lint
  `check_lessons.py:146-151` không phát hiện được. Ngoài ra, sửa tay plan.json bằng `json.dump` đã làm Docs lint đỏ
  (#1219).
- *Làm gì (bước 1, làm ngay):* (1) một PR gốc: xoá §5 (đã có `linear-export/` + git), thay §2 bằng bảng sinh từ
  `plan.json.waiting`. Mỗi dòng gồm: id, vai trò (enum: tech lead / chủ doanh nghiệp / nhân viên nội dung / bên ngoài),
  ngày mở, mặc định nếu không trả lời, trigger. Lịch sử "đã chốt" chuyển sang decisions log. Docs lint đặt ngân sách
  README ≤300 dòng. (2) Validator báo lỗi khi `needs` có tên người mà thiếu tag `waiting:human since` /
  `waiting:date until`; gắn tag lại cho 32 issue. Mục owner-session (G4) gắn `waiting:human` không có ngày và không đưa
  vào đề xuất phiên. (3) `check_lessons.py`: id pending phải còn mở. Trỏ lại 38 dòng sang hàng `GRD-n` (cơ chế GRD đã có,
  chưa dùng). (4) Pre-commit gốc chạy `plan_sync.py --format` (chỉ định dạng, không gọi Linear).
- *Bước 2 (để sau, gộp AA-1285/1286):* một script "chốt phiên cơ học" chạy snapshot, linear_export, log-draft, render
  lịch và các bảng sinh. Phần cần suy nghĩ (lessons, decisions, Jira) để riêng. Dữ kiện phát sinh sau khi chốt phiên đưa
  vào PR đầu của phiên sau, không mở PR "addendum".
- *Chi phí / ai:* bước 1 agent ~4 giờ (2 lane) + anh 15 phút lướt danh sách đã tỉa. Bước 2 ~3 giờ.
- *Đo:* §2 ≤15 dòng và <6.000 ký tự. 0 dòng trỏ issue đã đóng. 0 pending trỏ issue đóng. README ≤300 dòng giữ 5 phiên.
  Sau bước 2: 1 PR chốt/phiên, ≤20 phút, ≤15 file.
- *Rủi ro:* tỉa nhầm một mục còn mở, nên anh lướt lại. Link vào anchor §5 phải chạy link check trong cùng PR.

### Nhóm B — Cần anh quyết

**B1. Quyền thật của agent: để quyền là hàng rào, hook chỉ là lời nhắc** — an toàn, cao
- *Vấn đề:* `gh auth status` cho thấy token cá nhân có scope repo, workflow, gist và vai trò admin tổ chức.
  `~/.gitconfig` dùng nó làm credential helper, kèm `helper = store` (lưu mật khẩu dạng chữ). CIS: `enforce_admins=false`,
  nên merge kiểu admin vẫn bỏ qua check. Push thẳng `main` có lẽ bị ruleset merge queue chặn. `~/.claude/settings.json`
  có 171 dòng allow, gồm `aws rds *`, `aws secretsmanager *`, `aws ec2 *`, `gh api *`, `gh pr *`, và
  `skipDangerousModePermissionPrompt=true`. `settings_allowlist.py` chỉ kiểm file dự án. `autoMode.environment` còn mô
  tả org, đường dẫn và tài khoản PROD/STG của chương trình cũ, không nhắc acc1 cá nhân, management, dữ liệu pilot. Từ
  25/11 phiên chính đã chạy: rds 5 lệnh (xoá snapshot, modify, reboot), iam 7, secretsmanager delete-secret 2,
  cognito admin-delete-user. Hook toàn cục `~/.claude/hooks/pre_bash.sh` "BLOCKED" thoát mã 1 nên thật ra không chặn gì
  (chỉ mã 2 mới chặn). `post_bash.sh` còn nhắc "stop ECS + RDS", trái với quyết định để Dev chạy.
- *Làm gì:* (a) shell agent dùng `GH_TOKEN` chỉ đọc (fine-grained: contents/actions/pulls read). Mọi thao tác ghi đã đi
  qua `as-app.sh`. Bỏ `credential.helper=store`. Trước đó agent kiểm kê các lệnh ghi còn dùng token cá nhân (rerun,
  workflow run, label) để chuyển sang App. (b) Gỡ các profile cũ (prod/stg/dev chương trình cũ, `acc1-admin`) khỏi config
  AWS mà shell agent nạp, hoặc tách sang `AWS_CONFIG_FILE` riêng của anh. (c) Chạy `settings_allowlist.py` cho cả file
  user, mỗi đầu phiên. Bỏ wildcard `aws <dịch vụ> *`, `gh workflow run`, `gh pr *`, `gh api *`. Viết lại
  `autoMode.environment` theo "Account map" của onboarding.md. (d) Thêm rule AWS-1 hẹp trả về "ask" (cần anh bấm) cho
  delete-*, terminate-*, put-secret-value, update-assume-role-policy, rds modify/reboot/delete, và mọi `--profile`
  aa-mgmt/acc1/prod. Rule hẹp để phiên 06:30–22:00 không bị kẹt (~16 lệnh như vậy / 2 tuần). (e) `pre_bash.sh` đổi exit 1
  → 2, xoá nhắc nhở ở `post_bash.sh`. (f) Tuỳ anh: `enforce_admins=true` cho riêng status check (không trái quyết định
  S295 về review bắt buộc). Tách phiên SSO cho management sẽ thêm 1 lần đăng nhập mỗi ngày.
- *Chi phí / ai:* anh ~3 giờ (GitHub, PAT, profile, settings user). Agent ~3 giờ (kiểm kê, rule AWS-1, test, docs).
- *Đo:* từ shell agent, `gh auth status` thấy token chỉ đọc. Push thử vào bản clone nháp bị GitHub từ chối (không phải
  hook). `aws configure list-profiles` không còn profile prod/acc1-admin. `settings_allowlist.py ~/.claude/settings.json`
  thoát 0. Quét transcript hằng tháng: 0 lệnh AWS phá huỷ không có "ask" trước.
- *Rủi ro:* vài thao tác ghi quen tay sẽ gãy trong tuần đầu, nên kiểm kê trước.

**B2. Trước ngày dữ liệu pilot thật: cổng tự động, không dựa vào trí nhớ** — an toàn, cao
- *Vấn đề:* ADR 0019 d16 cho pilot chạy trên Dev với dữ liệu thật. GL-02 chỉ giới hạn agent ở PROD, còn trên Dev agent vẫn
  có quyền AA-Admin. Maker-checker (`change_control.json`) tắt theo quyết định tới GL-15. `golive_gate.py` có kiểm
  `pilot_data`, nhưng giá trị đó đang null (GL-19). Vì vậy nếu dữ liệu thật vào trước khi đặt ngày thì không gì báo. Bật
  công tắc với `risky_paths` hiện tại sẽ đổ ~23 PR rủi ro/ngày lên anh. Agent tự sửa và tự merge guard của chính nó: 6
  commit hooks/settings từ 25/11, và ruleset gốc chỉ bắt buộc "Catalogue guard".
- *Làm gì:* (1) `golive_gate` báo đỏ khi có tenant đánh dấu pilot có dữ liệu mà `pilot_data` còn null. Cùng luật cho G3
  (xoay khoá) và GL-24 (rào E2E). (2) Thu hẹp `risky_paths` trước khi bật: miễn cho .tf thuần nếu plan_guard báo 0
  destroy và không đổi IAM/SG/KMS. Giữ migration, IAM, auth, workflow, hook, xoá dữ liệu. Thêm trang duyệt gộp theo ngày.
  (3) Từ ngày pilot, agent dùng permission set Dev không có `rds:Delete*`, `secretsmanager:Delete*/PutSecretValue`,
  `kms:ScheduleKeyDeletion`, `iam:*`. AA-Admin chỉ còn là break-glass. (4) Thêm required check "guard tests"
  (`test_*guard*`, `test_settings_hooks`) vào ruleset gốc. Đây là check máy, không cần người duyệt, nên không đảo quyết
  định S295. (5) Một bảng 3 dải trong engineering-handbook §2.4: agent tự quyết rồi báo; agent chuẩn bị, người bấm một
  lần; chỉ người (đổi chính hàng rào của agent, break-glass, dữ liệu/tiền prod, pháp lý). Giai đoạn đầu chỉ ghi log,
  chưa chặn.
- *Chi phí / ai:* agent ~6 giờ. Anh ~1 giờ (permission set, duyệt bảng dải).
- *Đo:* đặt `pilot_data` = hôm qua trong fixture thì `start_red` báo ĐỎ và `ship_merge --check-only` từ chối PR
  migration. Sau khi bật: ≤8 PR cần duyệt/ngày.
- *Câu hỏi cho anh:* có muốn bật duyệt người cho riêng "lõi guard" sớm hơn ngày pilot không (mục 5)?

**B3. Phụ thuộc một người: người giữ khoá thứ hai, kịch bản "tech lead vắng >48 giờ", cửa sổ bước tay hằng tuần** — an toàn, cao
- *Vấn đề:* AA-1110 (kênh cảnh báo thứ 2 + người giữ khoá thứ 2) chờ từ 19/11 (backlog :43), đã gộp vào buổi G4.
  `aa365-admin` là đường DUY NHẤT tới break-glass. Runbook break-glass chỉ mục A đã diễn tập (19/10), B–D chưa
  (break-glass.md:22-23). Các bước tay bảo mật treo nhiều tuần: thu hồi 3–4 PAT cũ (từ ~S249), xoá khoá cũ của ci-bot
  App (AA-1183, từ S296), DMARC (S296), branch protection H3 (AA-1008, từ 03/11), App đọc compliance (S290). Ngược lại,
  việc có ngày trong lịch thì được làm: 84 dòng, 0 quá hạn.
- *Làm gì:* (1) gắn AA-1110 vào một dòng go-live gate theo `pilot_data`, để gate tự ép qua ngày anh đặt. Agent không tự
  đặt ngày cho buổi G4. (2) Agent viết runbook "tech lead vắng >48 giờ": dừng mọi merge, deploy và lần chạy tốn tiền; Dev
  vẫn chạy; danh sách liên hệ. (3) Nếu anh đồng ý: một dòng lịch "cửa sổ bước tay" 30 phút/tuần. Agent chuẩn bị tối đa 6
  bước dạng wizard có sẵn giá trị dán, ưu tiên bảo mật trước. Bước tay không có ngày thì chuyển thành dòng lịch.
- *Chi phí / ai:* agent ~3 giờ. Anh 30 phút/tuần. Chủ doanh nghiệp ~30 phút trong buổi G4 (MFA + phong bì break-glass).
- *Đo:* AA-1110 Done trước 31/12. Kênh cảnh báo thứ 2 nhận được báo động thử. Bước tay quá 14 ngày = 0. PAT cũ, khoá cũ,
  H3 đóng trong 2 cửa sổ.

**B4. Nhịp quyết định và báo cáo: trang quyết định theo tuần, Jira theo tuần, WIP đếm thật rồi mới chặn** — hiệu quả, cao
- *Vấn đề:* trang quyết định S309 có 25 lựa chọn. 5 lựa chọn anh chọn ngược đề xuất, 2 lựa chọn ghi "chưa hiểu là gì"
  (G7, G11). 7 lựa chọn là việc Dev đảo ngược được, đáng lẽ theo T3 thì agent tự làm rồi báo. Trước đó: S303 24+25,
  S285 32+13+12, S265 44+52. Jira: 65 comment/14 ngày, 47 lần @mention chủ doanh nghiệp, 0 trả lời. Các câu hỏi chờ chị
  lâu: AA-820 điều khoản AI 37 ngày (quá hạn 29 ngày), AA-1066 30 ngày, AA-1110 21 ngày. Nháp Jira: 2.232 dòng anh phải
  đọc trong 10 phiên. WIP lúc mở phiên: 12 → 16 → 19 → 20 trên trần 8, lane vẫn mở. Một phần vì In Review đang chờ
  ngày/người mà không có tag.
- *Làm gì:* (1) mỗi tuần một trang quyết định, ≤10 lựa chọn, chỉ gồm loại cần người: chi tiền mới, prod, pháp lý, dữ liệu
  hoặc tiền thật, không đảo ngược được, đổi hàng rào của agent. Mỗi thẻ phải ghi rõ anh sẽ thấy gì, tốn bao nhiêu/tháng,
  hoàn tác thế nào; thiếu thì trang không render. Có nút "giải thích trước", thẻ giữ mở và chưa làm. Việc gấp vẫn được mở
  trang riêng. (2) Jira theo tuần: báo cáo tuần PR-20 (chỉ báo cáo này @mention) và tối đa 1 comment "xong: xem ở đâu +
  ảnh" mỗi feature, ≤8 dòng. Anh duyệt 1 lần/tuần, vẫn nháp trước rồi duyệt. Không hỏi chủ doanh nghiệp qua Jira nữa: thay
  bằng "agenda chủ doanh nghiệp" sinh từ danh sách chờ, anh mang 5 mục đầu vào buổi gặp tuần. Mỗi mục có giá trị mặc định
  hệ thống dùng tạm và dòng gate ép câu trả lời thật. Trước khi thêm gate cho AA-820, kiểm xem gate "không dữ liệu cá nhân
  thật trước khi ký DPA" đã phủ chưa. AA-1158, AA-1189 (T8 đã phủ trên Dev) chuyển sang danh sách "làm lại trên prod".
  (3) WIP: đếm thật trước, gồm tag chờ (A5) và cờ "In Review quá 2 phiên" trong `done_audit`. Sau đó mới thêm chặn ở
  `lane.js` có `wip_override` ghi lý do; lời "tăng tốc" của anh là một lý do hợp lệ.
- *Chi phí / ai:* agent ~5 giờ. Anh duyệt đổi luật S237 (Jira theo phiên) và danh sách loại quyết định một lần.
- *Đo:* ≤10 lựa chọn/tuần, 0 ghi chú "chưa hiểu", thời gian trả lời trung vị ≤7 ngày. Jira ≤8 comment/tuần, ≤2
  @mention/tuần. Câu hỏi chủ doanh nghiệp còn mở ≤7, tuổi trung vị <14 ngày. WIP lúc mở ≤8 trong 5 phiên liền; override
  ≤1/phiên.
- *Rủi ro:* đổi luật đang có (S237) nên cần anh duyệt. Lô Jira tuần có thể dài hơn, vì vậy giữ trần 8 dòng/comment.

### Nhóm C — Để sau (lớn hơn 2 giờ, xếp lane trong 1–2 tuần, theo thứ tự)

**C1. Terraform chạy local phải qua cùng kiểm tra như CI; PR Infra merge mà chưa apply phải đỏ** — an toàn, cao
- *Vấn đề:* từ 25/11, phiên chính chạy 53 lệnh `terraform apply|destroy`. 5 lệnh có `-target`, 5 lệnh `-auto-approve`,
  chỉ 25 lệnh apply từ file plan đã lưu (S304:25, S306:47,78, S309:125,127). `plan_guard.py` chỉ chạy trong CI. TF-1 chỉ
  kiểm nhánh. tfvars local từng lệch CI và suýt chuyển acc2 sang OU khác (lessons.md:522); apply local IAM/KMS làm gãy CI
  (:383, :450). Infra #1176 merge ở S308 nhưng chưa apply, endpoint trả 403, phiên sau tưởng đã live (:534). Guard còn báo
  "migration chưa apply" sai vì đọc `db-schema-reference.md` cũ (:535).
- *Làm gì:* `tools/terraform/local_apply.sh`: plan -out, `show -json`, plan_guard + tag_guard + iam_policy_validate, in
  số add/change/destroy, so sha256 tfvars với biến repo CI ghi (không lộ bí mật), rồi ghi dấu `.ok`. TF-2 từ chối apply
  không có file plan + dấu `.ok`. Vẫn cho `-target` có file plan, cho bootstrap. Snapshot chốt phiên liệt kê PR Infra đã
  merge mà chưa có lần apply là ĐỎ. `guard_runs`/`start_red` đọc migration head từ `/health/ready`.
- *Chi phí / ai:* agent ~5–6 giờ, review độc lập.
- *Đo:* log phiên có dòng "plan_guard ok, tfvars sha match" cho mọi apply local. 0 PR Infra "merge mà chưa apply" lúc
  chốt phiên. 0 báo đỏ giả về migration. Drift đỏ ≤1 ngày.

**C2. Số migration gán lúc ship, không gán lúc mở lane** — hiệu quả, cao
- *Vấn đề:* 9 dòng bài học, 8 phiên, luật mâu thuẫn: gán lúc mở (59/80/181), gán lúc ship (89), gán sau khi lane xong (log
  S308). Chỉ preflight CI bắt được, sau khi PR đã mở. Ngoài ra, PR code dùng lại tiêu đề "(migration only)" của PR
  migration: CIS #1850 có 70 file, +2.917 dòng mà vẫn mang tiêu đề đó, gây nhầm khi điều tra sự cố.
- *Làm gì:* lane viết migration với số tạm `NNN_<slug>.sql`. `tools/db/mig_number.py` (do tool wave gọi lúc ship) đổi tên
  file và mọi tham chiếu (conftest, readiness, bản copy Infra, dòng chain trong PR) thành `main max+1` theo đúng thứ tự
  merge. Có chế độ dry-run, và từ chối khi không tìm thấy tham chiếu. `lane_start_guard` bỏ `migStart`. `ship_open_prs`
  từ chối tiêu đề "migration only" nếu diff có file ngoài thư mục migration. Gom 9 dòng bài học về guards.md.
- *Chi phí / ai:* agent 6–8 giờ, PR rủi ro nên review độc lập.
- *Đo:* 10 phiên: 0 commit "renumber", 0 preflight đỏ vì trùng số, 0 bài học mới loại này.

**C3. Đường ship và CI nhanh hơn, ít vòng lặp hơn** — hiệu quả, trung bình
- *Vấn đề:* ship/wave thành công lần đầu 46%. 13–14 lần dừng vì SSO hết hạn giữa chừng. Chữ trong thân PR bị từ chối sau
  khi lane đã trả về (còn xảy ra S310). Booking Visual chạy Playwright 1 worker cả trên CI (`playwright.config.ts:76-77`,
  559 giây, trung vị 11,2 phút trong merge queue). Visual bị bỏ qua trên mọi PR vì lý do "phút CI" (`visual.yml:89`),
  trong khi repo public nên runner miễn phí; T4 vẫn mở. "Vendored CIS copies" làm đỏ 5/7 lần lỗi Partner do CIS thay đổi,
  và `ship_merge` chờ mọi check. Lane chạy pre-push fast rồi lúc push lại chạy lại (55 lần RAM-1 khi push/ship). Hai lane
  trùng một issue hoặc file (S309 AA-1117 vs AA-1268, lessons.md:179). ECS exec local của Booking/CRM tool ship không thấy
  (`tools/github/README.md:76-78`).
- *Làm gì (theo thứ tự):* (1) `lane.js` kiểm `pr_body`/tiêu đề bằng đúng code của pr-title.yml + lean_guard trước khi
  lane trả về (1 giờ). (2) Tool ship từ chối bắt đầu khi SSO còn ít hơn thời gian ước tính của đợt, token App tạo lại khi
  cần; ghi CSV start/end/lý do (2 giờ). (3) Visual: 2–3 worker trên CI cho project visual (API mock), thử vài lần dispatch
  trước (1,5 giờ), rồi chạy Visual trên PR khi có file frontend đổi (1 giờ). (4) Lỗi "Vendored CIS copies" chỉ là WARN khi
  PR không chạm file vendored, đọc danh sách cặp file của chính check. Wave tự kèm PR kit-sync khi PR CIS chạm kit (2,5
  giờ). (5) Stamp cho pre-push fast mode, dùng chung khoá với stamp integration (3 giờ). (6) `issues` bắt buộc trong args
  lane, từ chối lane trùng issue với lane đang chạy; trùng glob file chỉ cảnh báo (1,5 giờ). (7) ecsx local ghi heartbeat
  có TTL từ phía wrapper để ship_merge thấy (1,5 giờ). (8) Ảnh nền kit: workflow `update` chỉ upload artifact; người điều
  phối tải về, xem, rồi commit. CI không bao giờ tự commit baseline (3 giờ).
- *Chi phí / ai:* agent ~16 giờ, chia 3–4 lane qua 2 tuần.
- *Đo:* ship lần đầu thành công ≥75%. 0 lần dừng vì khoá App/SSO mỗi tuần. CIS p90 mở→merge <90 phút. Booking Visual
  merge queue <6 phút. 0 PR chờ "Vendored" do PR khác gây ra. Lỗi visual chỉ còn bắt ở PR, 0 ở merge queue.
- *Rủi ro:* nhiều worker có thể làm ảnh chụp chập chờn, nên thử trước. WARN vendored phải đọc danh sách của check, không
  dùng danh sách giữ tay. Heartbeat kẹt sẽ chặn merge, nên cần TTL.

**Đã cân nhắc và bỏ (phản biện không giữ):** hook PreToolUse riêng cho chữ PR (trùng C3-1). Phân loại CI đỏ tự động (giá
trị thấp; chỉ thêm 1 dòng vào aa-ship: đọc junit trước khi rerun). Luật eslint cho lỗi CodeQL (2 lần, CodeQL đã bắt;
chỉ thêm helper `stripTagsUntilStable`). Cron 06:00 kiểm đầu phiên (SSO chưa có lúc đó; thay bằng chạy nền lúc "bắt đầu
session mới"). Hardlink `node_modules` (có thể làm hỏng checkout chính). Drift acc1/acc3 hằng tuần (cần MFA tay; chỉ
chạy plan sau mỗi lần apply local). Tăng SSO lên 12 giờ (đưa vào trang quyết định, không phải việc agent).

## 4. Những gì KHÔNG nên đổi

- **Trunk-based + merge queue + `ship_merge` chờ MỌI check xanh.** Đây là lý do 871 commit trong 16 ngày vẫn giữ được chất
  lượng. Đừng nới để đi nhanh.
- **Subagent không push / merge / ECS exec / DB Migrate / apply.** Ranh giới rõ, chỉ cần vá lỗ MCP (A3).
- **"Done = merge + CI + deploy COMPLETED + verify live".** `done_audit` + `ship_wave --wait-deploy` (so git_sha) đã làm
  đúng. Không cần thêm luật Done mới, chỉ cần vá ca Infra (C1).
- **Lịch vận hành có ngày (`calendar.yaml`):** 84 dòng, 0 quá hạn. Đây là cơ chế chạy tốt nhất, nên nhân rộng cho bước tay
  (B3) thay vì đặt thêm nhắc nhở.
- **Nháp Jira → anh duyệt → mới đăng.** Văn bản tới người ra quyết định. Chỉ đổi nhịp (B4), không bỏ bước duyệt.
- **T3 (việc Dev đảo ngược được thì làm rồi báo) và T8 (tài khoản thử đóng vai chủ doanh nghiệp trên Dev).** Đúng hướng,
  chỉ cần áp chặt hơn vào trang quyết định.
- **Bài học → guard.** 116 bài học đã thành guard máy. Giữ thói quen, chỉ sửa lint để "pending" không trỏ vào issue đã
  đóng (A5).
- **Maker-checker tắt tới ngày dữ liệu pilot (GL-15) và repo public dùng runner miễn phí.** Quyết định đã chốt. Đề xuất ở
  đây chỉ làm cho việc bật tự động và nhẹ hơn (B2), không bật sớm.
- **Dev ECS để chạy, AI gateway route v11.** Không đụng.
- **Không xây thêm công cụ quy trình ngoài danh sách trên.** Sổ sách chỉ ~5% commit. Giới hạn chính là ngắt quãng (9/10
  phiên) và máy 10 GB, không phải nghi thức.

## 5. Câu hỏi cho anh

1. **Trần lane nặng là 2 hay 3?** Đề xuất: giữ 2 tới 17/12. Có số đo RAM 1 tuần (A4) thì quyết 3 lane hoặc nâng WSL lên
   12 GB (T10).
2. **Đổi shell agent sang token GitHub chỉ đọc và gỡ profile AWS cũ khỏi máy agent (B1) trong tuần này?** Đề xuất: có. Anh
   dành ~3 giờ, agent kiểm kê trước các lệnh ghi còn dùng token cá nhân để không gãy giữa phiên.
3. **Đổi luật S237: Jira theo tuần (PR-20 + 1 comment/feature) và trang quyết định tuần ≤10 lựa chọn (B4)?** Đề xuất: có.
   Anh duyệt 1 lần/tuần thay vì mỗi phiên, việc gấp vẫn mở trang riêng.
4. **Memory Notion HOT chỉ còn một khối trỏ ngắn (tiêu đề, 5 ý, link log repo), không chép lại toàn bộ log?** Đề xuất:
   có, vì repo đã là nguồn gốc ("repo > Notion"). Việc này đổi luật "3 nơi đồng bộ" trong session-workflow.md nên cần anh
   duyệt.
5. **Bật duyệt người cho riêng "lõi guard" (`.claude/hooks/**`, `.claude/settings.json`, gate của tool ship, plan_guard)
   sớm hơn ngày pilot?** Đề xuất: chưa. Trước mắt chỉ thêm required check máy "guard tests" (B2-4) và đưa danh sách đường
   dẫn lõi guard vào lần bật GL-15. Xem lại khi có ngày `pilot_data`.
