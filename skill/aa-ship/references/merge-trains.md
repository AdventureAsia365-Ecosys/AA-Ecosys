# Merge train chạy nền

Một **train** = một chuỗi PR phụ thuộc nhau (migration → copy → DB Migrate → code → deploy, hoặc nhánh xếp chồng)
merge theo thứ tự bằng lệnh chạy nền. Chỉ agent điều phối chạy train (merge/push/`gh workflow run` bị hook chặn với
subagent, `SKILL.md` §0). Luật gate và cách merge từng repo: `SKILL.md` §1 "Cách merge"; guard job/wave: §2; verify
live: §3. Công cụ và mã thoát: `tools/github/README.md` (AA-1032).

## Dựng train

- **Cả wave = MỘT lệnh `tools/github/ship_wave.py`** (AA-1024) chạy bằng Bash `run_in_background`, output
  `> .tmp-session/S<nnn>/ship-<tên>.log 2>&1` và KHÔNG gì sau nó (PIPE-2, AA-1425 I: `| tail`, `; tail`, `|| ...` làm mã
  thoát của task thành của lệnh khác → hook từ chối); đọc log bằng `tools/github/ship_status.py` (MERGED chỉ khi log có
  dòng `{"exit": N}`). Mất phiên AWS giữa wave → tool in `WAIT`, chờ tối đa `--cred-wait` phút (mặc định 30) rồi thử lại
  PR/apply đó một lần. Nhánh xếp chồng trên PR cùng repo đã squash → tool tự restack (merge S^, `-s ours` S, main).
  Wave: PR độc lập song song, chuỗi khai báo bằng `'<Repo>#<n>>apply:<owner>/<NNN>'`
  (PR chỉ migration) và `'<Repo>#<n>@after=<owner>/<NNN>'` (PR code chờ migration), `--wait-deploy` chờ deploy một lần
  mỗi service mà diff của PR đụng tới (AA-1048: CIS api+worker / admin, Booking api / admin, CRM api / web theo `paths`
  của workflow deploy, `tools/github/ship_deploy.py`; PR chỉ docs/test → "no deploy expected"). PR CIS đụng api/worker
  bị từ chối khi đang có script `tools/ecs/ecsx.sh` chạy trong container (heartbeat còn tươi, in run id);
  `--allow-running-exec` là quyết định của tech lead (có ghi log). Không nối `ship_merge.py … && ship_copy_apply.py … && ship_merge.py …`, không vòng `for`, không script ship
  trong `.tmp-session/`: hook `aa_shell_guard` SHIP-1 chặn (S257, S263, S271: script tự viết merge tuần tự, merge PR có
  check đỏ không bắt buộc, đọc nhầm run DB Migrate của file khác).
- Công cụ (Python stdlib, `python3 tools/github/<tool>.py --help`):
  - `ship_merge.py '<Repo> <n>' …` — chờ check, **mọi** check phải xanh (không chỉ required), từ chối draft / base
    không phải nhánh mặc định / DIRTY / PR xoá file; repo queue qua `mergeq.sh`, repo khác squash
    `--match-head-commit`. Nhiều PR: queue chạy song song, cùng repo không queue thì lần lượt; `--serial` giữ thứ tự.
  - `ship_train.py <Repo> <worktree> <branch>:<pr>[:<own>] …` — nhánh xếp chồng (mục dưới).
  - `ship_copy_apply.py <owner> <NNN>` — PR copy Infra + DB Migrate + readiness (mục Migration).
  - `train-lib.sh` (source): còn dùng `waitdeploy <cis|booking|crm> <sha>` (chờ health báo `git_sha`) và `merged`;
    `gate`/`waitcopy`/`restack` cũ đã có bản tool ở trên.
- Train **dừng ở bước đỏ đầu tiên** (mã thoát khác 0) và báo; điều phối đọc `.txt`, sửa, chạy lại phần còn lại (tool
  bỏ qua PR đã merge). Mọi lần chờ có timeout; tool tự poll (≥ 30 s mỗi vòng), không `gh run watch` trần.
- Phiên MFA 12 h (role `nghiep-admin-12h`): tool cảnh báo khi còn < 30 phút (train: < 60 phút) vì `as-app.sh` cần MFA ở mỗi lần push/merge.

## Thứ tự merge từng repo

- CIS, Booking, Partner, TripPlanner (AA-1119): `ship_merge.py` (gate mọi check → `mergeq.sh` → đọc lại state, kể cả khi `mergeq.sh` báo
  "not merged" mà queue vừa merge).
- Infra, repo gốc: `ship_merge.py` (squash thẳng khi mọi check xanh, đúng head đã gate).
- Có gì push vào PR sau lần gate trước (bot, restack, release-please) → chạy lại `ship_merge.py` ngay trước khi merge.

## Migration trong train (ADR 0017)

- **Expand:** `ship_merge.py` PR app → `ship_copy_apply.py <owner> <NNN>` (chờ PR copy ci-bot tự merge — hoặc gate +
  merge nếu còn mở — không dispatch, đợi key có trong `/health/ready`) → `waitdeploy` (job schema gate của Deploy Dev
  chờ apply).
- **Contract (Dev, ADR 0017a):** `ship_merge.py` PR chỉ migration → `ship_copy_apply.py <owner> <NNN>` (ci-bot tự merge
  PR copy xanh; Migration Apply do lần merge đó kích hoạt tự apply khi mọi bảng job rảnh; key đã đăng ký thì tool không
  dispatch) → mới tới PR code. Run báo `deferred` (bảng job bận / wave mở) → chờ lượt hằng giờ, không override; báo
  `manual` → `ship_copy_apply.py <owner> <NNN> --mode check` rồi apply (dispatch DB Migrate).
- **Destructive:** `ship_merge.py` PR chỉ migration → DRY RUN → `ship_copy_apply.py <owner> <NNN> --allow-destructive`
  (snapshot) → PR code.
- Tool `ship_copy_apply.py`:
  - tìm `bot/migration-copy/<owner>-<NNN>` ở **mọi** trạng thái (mở → gate + merge; đã merge → dùng luôn; đóng → bỏ);
  - theo **đúng run của mình**: khoá cục bộ, ghi các run có sẵn, dispatch, lấy run mới có tiêu đề
    `DB Migrate <mode> <owner>/<file>` (run-name của Infra); không bao giờ đọc "run mới nhất";
  - giữ thứ tự owner: từ chối (exit 4) khi còn PR copy số nhỏ hơn đang mở hoặc file số nhỏ hơn trên Infra main chưa
    có key trong `/health/ready` (AA-920); `--allow-out-of-order` chỉ khi chắc file độc lập;
  - run đỏ chỉ được chấp nhận khi log của chính nó có `exit code: 17` (khoá apply bị giữ, ví dụ Migration Apply đang
    chạy cùng file) và key xuất hiện; đỏ vì lý do khác → exit 1.
- **Số migration gán lúc ship (AA-1425 F):** trước khi gate bất cứ gì, `ship_wave.py` lấy kế hoạch của
  `tools/github/mig_number.py` cho mỗi PR thêm file migration: số phải là main max + 1, + 2, … của owner (tính bản
  copy Infra trên main + PR copy đang mở, và file của PR cùng owner đứng trước trong wave theo key `>apply:`). Số đã
  có trên main, số không liền kề, hay placeholder `NEXT_<owner>` → wave bị từ chối (exit 4), log in từng file
  `cũ -> mới`, lệnh `mig_number.py <worktree> --apply --reserve <floor>` và key `>apply:` mới, cùng
  `--map OLD:NEW` cho PR code `@after=` chờ nó. `--renumber`: tool tự làm trong worktree lane sạch đúng head (hoặc
  worktree tạm `.tmp-session/wt/ship-wave-mig-<repo>-<n>-<pid>`) — một commit `chore: renumber migration …` (đổi tên
  file, `schema_versions`, bảng tạm `mNNN_`, test đặt tên theo số, implementation notes, sinh lại
  `compiled_defaults.json` bằng generator của app), `pre-push.sh --integration` khi repo có, push qua `as-app.sh`
  (không force), rồi dời key trong wave; PR code chờ nó nhận commit `--map`. Key `>apply:` khai báo không khớp file
  PR thêm → exit 2. PR mở ngoài wave trùng số chỉ là ghi chú. `mig_number.py` không bao giờ push (lane dùng được,
  dry run mặc định). Trong code (file migration cũng vậy) chỉ đổi dạng tham chiếu đã biết (stem, `mNNN_`,
  `migration NNN`, `cis/NNN`, `bk-NNN`, `VALUES ('NNN'` của `schema_versions`, `version = 'NNN'`, `AA-x (NNN)`); comment
  của file migration và test theo số thì đổi mọi số. Literal trùng số (`varchar(NNN)`, `BETWEEN 0 AND NNN`, UUID) không
  bao giờ bị đổi mà được liệt kê; `--renumber` chạy `--strict` nên khi còn dòng như vậy tool từ chối (exit 4, không
  push gì) → renumber tay và đọc các dòng đó.
- **Nhiều migration một owner trong một wave:** gộp thành một PR chỉ migration (số liên tiếp) hoặc merge liền nhau
  theo đúng thứ tự số, rồi một lần chờ copy + apply cho cả nhóm (Migration Apply chạy hết theo thứ tự trong một task).
  Bước, idle check và output của DB Migrate: `docs/ops/runbooks/db-migrate.md` (không chép vào train).
- **PR code `@after=` lỡ xếp chồng lên nhánh migration (AA-1084):** PR migration squash-merge → main có file migration
  dưới commit khác, nhánh code vẫn mang commit cũ → Migration preflight đỏ. `ship_wave.py` tự xử lý: sau khi migration
  apply và **trước** gate PR đó, nếu head còn đổi một `migrations/*.sql` mà main đã có, tool `git merge --no-edit
  origin/<default>` (không rebase, không force) trong worktree lane sạch đúng head hoặc worktree tạm
  `.tmp-session/wt/ship-wave-<repo>-<n>-<pid>`, chạy `scripts/pre-push.sh --integration` khi repo có mode này (CIS),
  push qua `as-app.sh` với pre-push của repo (như `ship_open_prs.py`, `AA_PREPUSH_PYTHON` /
  `AA_PREPUSH_SKIP_INTEGRATION` giữ nguyên nghĩa), rồi gate đúng head mới. Mỗi bước in một dòng log. Xung đột merge,
  file migration vẫn khác main sau merge, integration hay push lỗi → dừng **riêng PR đó** (exit 4, giữ merge trong
  worktree để giải tay), không bao giờ tự giải xung đột. `--check-only` không đụng nhánh. Lane mới không còn tạo nhánh
  xếp chồng (luật COMMON `tools/workflows/lane.js`): nhánh code dựng từ `origin/main`, không chứa file migration,
  pr_body ghi `chain: <owner>/<NNN> applied before this PR`.

## Nhánh xếp chồng (stacked)

- `ship_train.py <Repo> <worktree> <A>:<prA> <B>:<prB>` (dưới cùng trước). Số commit riêng của mỗi nhánh đếm **một
  lần trước khi đụng gì** (`<nhánh dưới>..<nhánh>`; ghi `:<n>` để ép), rồi mỗi nhánh:
  `git rebase --onto origin/main <nhánh>~<n> <nhánh>` — chỉ commit riêng di chuyển, commit của nhánh dưới đã squash
  không bị replay (lesson S243) → đổi base PR về `main` + `gh pr ready` nếu cần → push
  `--force-with-lease=<nhánh>:<SHA remote>` qua `as-app.sh` → gate + merge như `ship_merge.py`.
- Tool từ chối khi đang rebase dở, có file tracked bị sửa, hoặc `origin/<nhánh>` có commit mà nhánh local thiếu
  (bot/người khác đã push). Xung đột → abort rebase, train dừng, điều phối giải tay (`resolving-merge-conflicts`).
- `--dry-run` in kế hoạch rebase, không đụng gì.

## Deploy và kết thúc

- Chờ deploy bằng `waitdeploy <app> "$MERGED_SHA"` (SHA merge cuối nếu queue gộp nhóm), không bằng "run Deploy Dev
  mới nhất". Sau đó điều phối chạy `live_steps` của lane và verify §3 cho từng PR.
- Train xong → ghi kết quả (PR, SHA, run DB Migrate, deploy) vào checklist phiên.
