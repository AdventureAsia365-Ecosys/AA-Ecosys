---
name: aa-ship
description: Quy trình từ PR tới "Done" cho các repo AA_Ecosys (CIS, Booking, Partner, TripPlanner, Infra, repo gốc) — kiểm trước merge, cách merge (App aa-agent, branch protection), guard deploy khi còn job hoặc wave, Terraform apply, luồng migration, verify live sau deploy và chỉ đánh Done trên Linear khi có bằng chứng. Dùng khi chuẩn bị merge PR, deploy, Terraform apply, DB Migrate, rollback, hoặc định chuyển issue sang Done. Kiểm giao diện chi tiết thuộc aa-ui-verify.
---

# aa-ship

> Lớp AA (overlay) của skill generic [`project-ship`](../kit/project-ship/SKILL.md) (kit dự án mới, tiếng Anh, AA-1103): quy trình chung nằm ở đó; skill này chỉ thêm phần riêng của AA. Đổi quy tắc chung thì sửa skill generic trước.

Bản quy tắc chuẩn tiếng Anh: `docs/guides/working-rules/planning-and-issues.md` (mục "When an issue is Done"). Skill này
giữ quy trình; sửa quy tắc thì sửa cả hai trong cùng PR, lệch nhau thì áp bên chặt hơn.

Mục tiêu: "Done" luôn nghĩa là đã chạy đúng trên môi trường thật, có bằng chứng.
Bài học của vùng này: `aa-lessons/lessons.md` mục "Verify và Done" + "Vận hành" — đọc trước khi merge/deploy.
Chi phí: PR thêm tài nguyên/dịch vụ trả phí ghi dòng chi phí và chờ "có" riêng cho mục đó; luật chi phí đứng (báo cáo
tiền mỗi wave, ổn định hơn tiết kiệm nhỏ, cap AI Dev/prod, không đòi hoá đơn) ở `docs/ops/finops.md` mục "Standing cost rules".

## 0. Ai làm bước nào

- **Agent điều phối** push, mở PR, merge, `gh workflow run` (deploy, DB Migrate, Terraform apply, probe), ECS exec.
- **Subagent** chỉ code, test, commit local. Hook `.claude/hooks/subagent-guardrails.sh` chặn push/merge/`gh workflow run`/
  Terraform apply/`aws ecs execute-command`, và mọi lệnh nhắc tới tool ship (`ship_*.py`, `mergeq.sh`, `dbmig.sh`,
  `train-lib.sh`, `as-app.sh`: chúng push/merge/dispatch bên trong, hook không thấy). Việc live (kiểm DB, verify)
  subagent giao lại dạng runbook/script kèm mục
  "post-merge steps cho orchestrator" — không lách qua script helper.

## 1. Trước khi mở/merge PR

- [ ] Branch `feat|fix|chore|docs/aa-xxx-<mô tả>` từ `origin/main` mới nhất (repo gốc: `master`).
- [ ] **Worktree luôn tạo bằng đường dẫn TUYỆT ĐỐI**: `/home/nghiep/projects/AA-Ecosys/.tmp-session/wt/<tên>`
  (đường dẫn tương đối với `git -C apps/<repo>` rơi vào trong repo con, không bị gitignore).
- [ ] Commit và PR body ghi **`Refs AA-xxx`**. Không `[AA-xxx]`, không `Fixes`/`Closes`, và tiêu đề PR không có mã
  issue (Linear đọc "fix: AA-xxx …" là câu đóng issue). PR docs/log nhắc issue khác thì ghi tên việc, không ghi mã.
  **Luật body (AA-1024 G11, check `PR title` ở cả 6 repo + PR opener):** mã AA-n chỉ được nằm trong danh sách đầu dòng
  `Refs AA-n[, AA-m] <chữ tự do>` (vd. `Refs AA-1040 (EU AI Act Art. 50(2)).`); mã nhắc ở chỗ khác của body / title
  (kể cả issue phụ thuộc, issue vừa thêm/đóng trong backlog) → CI đỏ: ghi bằng lời, hoặc thêm vào Refs nếu PR làm việc
  đó. Mã trong đường dẫn file (`docs/implementation-notes/AA-1024-x.md`) được bỏ qua. Không dùng closes/fixes/
  resolves/completes + mã ở bất kỳ đâu.
- [ ] **Danh tính GitHub (ADR 0011):** push/PR/merge bằng App `aa-agent`:
  `/home/nghiep/projects/AA-Ecosys/tools/github/as-app.sh --repos <Repo> -- <git -C <worktree> push … | gh pr create …>`;
  merge CHỈ qua `ship_merge.py` / `ship_wave.py` (AA-1024: `as-app.sh` từ chối `gh pr merge` chưa qua gate, hook SHIP-1 chặn lệnh trần).
  Cần phiên AWS còn hạn (`aa365-sso`, Identity Center, AA-1004 S305; `AA_AWS_PROFILE` đổi được; script đọc key từ Secrets Manager) và `tools/github/apps.env` của repo gốc;
  `git push` cần `gh auth setup-git` một lần. Kiểm `gh pr view <n> --json author` ra `app/aa-agent`. App
  `aa-ecosys-ci-bot` chỉ cho release-please và PR bot của Infra. Hướng dẫn: `docs/security/github-apps.md`.
- [ ] **PR rủi ro → vòng review trước merge** (auth/quyền, migration/RLS, CI/workflow/secret, xoá dữ liệu, middleware
  trên đường request): commit local → subagent review độc lập (chỉ đọc, nhiệm vụ "phá nó") → sửa mọi blocker/should-fix
  → điều phối push, chờ CI, merge.
- [ ] **Bằng chứng review trên PR rủi ro (AA-1162):** mở PR xong, điều phối đăng verdict của review độc lập lên PR
  bằng App (review nằm trên PR, không chỉ trong journal):
  `tools/github/as-app.sh --repos <Repo> -- python3 tools/github/post_agent_review.py <Repo>#<n> --review <wf_id |
  journal.jsonl | lane-result.json> --lenses "<lens 1>,<lens 2>,..."` (lens đúng thứ tự lane chạy; mặc định của
  `tools/workflows/lane.js`: correctness + spec fit, security + data safety, settings, thêm spec khi lane có spec).
  App là tác giả PR nên GitHub từ chối APPROVE/REQUEST_CHANGES: review luôn là COMMENT, dòng đầu
  `Agent review: approve | request changes | blocking`, kèm lens, đếm + bảng finding, run id reviewer, head đã review.
  Chạy lại trên cùng head → sửa review cũ (marker ẩn theo head), không nhân bản; head mới → review mới. Review lại
  sau pass sửa → đăng lại bằng run review mới. `--dry-run` in body, không đăng; thiếu `GH_TOKEN` (chạy ngoài
  `as-app.sh`) → từ chối, để review không bao giờ mang tên người. Agent review **không** phải approval của người.
- [ ] **Trigger change control (tech lead, S286 D4):** từ **pilot đầu tiên có dữ liệu thật** (muộn nhất: prod đầu tiên
  hoặc tenant trả tiền đầu tiên) điều phối mở root PR đặt `"require_human_approval_for_risky": true` trong
  `tools/github/change_control.json` (bước này phải có trong go-live checklist pilot, AA-1166). Bật rồi thì `ship_merge.py` và
  `ship_wave.py` (cùng gate) từ chối, exit 4, PR rủi ro: nhãn `risky` / `change-control: risky`, hoặc file đổi khớp
  `risky_paths` (migration, Terraform/IAM, workflow/CI/secret/hook, auth/quyền, erasure/retention, chính các tool
  merge `tools/github/*` + `tools/workflows/*`; file đổi tên tính cả đường cũ; file `.md` không tính; PR copy của
  ci-bot được miễn vì file đã duyệt ở PR app), khi chưa có review **APPROVED** của một người (user GitHub loại User,
  không phải bot, không phải tác giả, có tên trong `approvers` — PR bật switch phải điền login GitHub của tech lead,
  để rỗng thì tool từ chối exit 2 — và có quyền repo: OWNER/MEMBER/COLLABORATOR, vì repo public ai cũng review được)
  trên **đúng head đã gate**; người trong danh sách còn "changes requested" cũng chặn. Review agent đăng lên PR được
  che account ID, ARN, ID mạng, e-mail, key/token trước khi đăng (repo public). Không có cờ override: tắt lại là
  một root PR, tự nó là PR rủi ro khi đang bật. Hôm nay TẮT: gate chạy y như trước, không đọc thêm gì. Logic +
  test: `tools/github/change_control.py`, `test_change_control.py`.
- [ ] **Gate mọi check:** chỉ merge khi không còn check nào đỏ hoặc pending trong `gh pr checks <n>` (đọc đủ, không chỉ
  `--required`; Infra và repo gốc không có required check) — `ship_merge.py` làm đúng việc này. Có gì push vào PR (bot, restack, release-please) → gate lại,
  lần xanh trước không còn tính. `Deploy Admin Dev` (ECS) + UI smoke sau deploy → PR frontend kiểm thêm `aa-ui-verify`.
- [ ] **Repo gọn (AA-1161):** `tools/repo/lean_guard.py` (pre-push + CI, 6 repo) chặn ảnh > 500 KiB, ảnh > 10 MiB mỗi
  PR, `dist/**/*.zip`, file thực thi ELF/Mach-O/PE, file > 5 MiB ngoài `.lean-allow` (có lý do). Nén trước:
  `apps/AA-CIS-App/.venv/bin/python tools/docs/compress_images.py <file|thư mục>`; bộ ảnh đầy đủ/video → Drive hoặc S3 `audit-assets/`, build artifact → CI/Terraform.
- [ ] Test xanh local, đỏ CI → so package đã cài (`pip list` local vs CI/image) trước khi sửa code.
- [ ] Khẳng định "check xanh khi khớp / đỏ khi lệch" → chứng minh bằng nhánh thử hoặc draft PR có cài sẵn chỗ lệch rồi
  đóng không merge; không merge thứ sai để thử.
- [ ] **PR có migration (ADR 0017; chủ schema `docs/database/schema-ownership.md`):** file **expand** (`-- migrate:
  expand`) → một PR app (file + code + bump readiness); PR copy ci-bot sang Infra tự merge, Migration Apply tự chạy, job
  schema gate của Deploy Dev chờ nó (cửa sổ chờ = biến repo `SCHEMA_GATE_TIMEOUT_S`, mặc định 2400 s, tối đa 2580 s —
  `.github/scripts/schema_gate.py`; quá cửa sổ thì chạy lại Deploy Dev sau khi migration đã áp). File **contract** (không header) giữ THỨ TỰ MIG-4 (PR chỉ migration → review →
  PR code), nhưng trên **Dev** không còn bước tay (ADR 0017a, S263, AA-1032): PR copy ci-bot tự merge khi xanh, Migration
  Apply tự apply khi MỌI bảng job rảnh + không wave mở (bận → `deferred`, lượt hằng giờ / lượt copy kế chạy lại). Kiểm
  bằng summary run `migration-apply.yml` (dòng `applied`, class `contract`) hoặc `python3 tools/github/ship_copy_apply.py
  <owner> <NNN>` (key đã có trong `/health/ready` thì không dispatch), rồi mới merge PR code. Chỉ dispatch DB Migrate
  (`ship_copy_apply.py <owner> <NNN> --mode check` rồi không `--mode`, hoặc `tools/github/dbmig.sh <owner>/<NNN>
  check|apply` với file đã trên Infra main) khi run báo dừng `manual` (kill switch `DB_AUTO_APPLY_CONTRACT=false`, lỗi
  replay/lint, hoặc kind `delete`: file contract có `DELETE` mà thiếu header destructive) hoặc cần override bận (chỉ
  Nghiệp). File **destructive** luôn tay: DRY RUN → `ship_copy_apply.py … --allow-destructive` (snapshot). Nhiều
  migration cùng owner trong một wave → gộp (một PR chỉ migration số liên tiếp, hoặc merge liền nhau) để một vòng copy +
  apply phủ hết. Bước, idle check, log `ran as: <owner>`, Schema Dump/Isolation Probe: `docs/ops/runbooks/db-migrate.md`.
  PR code dựng từ `origin/main`, không xếp chồng lên nhánh migration; nhánh lỡ xếp chồng thì `ship_wave.py` tự merge
  main vào trước gate (không force; xung đột → dừng PR đó) — `references/merge-trains.md` mục Migration (AA-1084).
  - **Số migration gán lúc ship, không lúc lane bắt đầu (AA-1425 F, S313: hai lane cùng lấy CIS 542).** Lane ghi số
    đoán hoặc placeholder `NEXT_<owner>_<slug>.sql` (`NEXT_cis`, `NEXT_bk`, `NEXT_crm`, `NEXT_tp`; file thứ hai
    `NEXT_cis2`); trong file và test, token `NEXT_<owner>` đứng thay số (`'NEXT_cis'`, `'bk-NEXT_bk'`). Trước gate,
    `ship_wave.py` đối chiếu mọi PR có file migration với main max + 1 của owner (tính cả bản copy Infra và PR cùng
    owner đứng trước trong wave): lệch / placeholder → từ chối cả wave (exit 4, chưa merge gì) kèm lệnh sửa
    `python3 tools/github/mig_number.py <worktree> --apply` + key `>apply:` mới (+ `--map OLD:NEW` cho PR code chờ nó);
    `--renumber` làm luôn (một commit, push bằng App, dời key `>apply:` / `@after=`). PR mở khác cùng số chỉ là ghi chú
    (ai ship trước giữ số). Chạy tay trước khi ship: `python3 tools/github/mig_number.py <worktree>` (dry run).
    Tool chỉ đổi dạng tham chiếu đã biết trong code; literal trùng số (`varchar(NNN)`) được liệt kê, `--renumber`
    (`--strict`) khi đó từ chối, không push → renumber tay.
  - Migration đổi bảng/khoá/FK của schema có trang ERD thiết kế `enforce=true`
    (`docs/architecture/erd/design/<schema>.md`, repo gốc) → sửa trang đó trong cùng đợt thay đổi, không thì DB Schema
    Dump đêm đó đỏ bước drift.
- [ ] **Cờ fail-closed (thiếu key = BẬT) + migration:** đặt cờ TẮT rõ ràng trước khi deploy code → apply migration →
  BẬT cờ + verify lật cờ.
- [ ] PR frontend → `npm run build` đầy đủ local (Node 22 qua nvm), rồi `aa-ui-verify`.
- [ ] PR xoá bảng/dữ liệu → quy trình DRY RUN (`aa-cis-schema/references/destructive-ops.md`).
- [ ] **Docs:** "Docs impact" của issue làm trong cùng PR (CONTEXT.md / ADR / runbook / contract / trang catalog
  `docs/README.md`), hoặc ghi "N/A". Trang catalog theo `docs/STYLE.md`; chỉ bump `last_reviewed` khi đã kiểm với hệ thật,
  kèm dòng `Verified: <đã kiểm gì với code/live nào>` trong thân PR (docs lint cảnh báo khi thiếu, AA-1132 A5).
  Trước khi mở PR (mọi repo), trong worktree của PR: `python3 /home/nghiep/projects/AA-Ecosys/tools/docs/doc_impact.py
  check --repo <Repo> --base origin/main` (chạy chỗ khác thì thêm `--repo-dir <worktree>`; repo gốc: `origin/master`;
  bản đồ `docs/catalogue/doc-map.yaml`). Trang OPEN cùng repo → sửa
  trong PR này; trang repo gốc → root PR riêng (link vào thân PR) hoặc ghi lý do. Thân PR có một dòng
  `Docs-impact: <link root PR> | updated-here | none: <lý do>` (check Docs impact chỉ cảnh báo, không chặn merge).
  Sự thật sinh tự động (khối `<!-- gen:... -->`: account, route LLM, service ECS, migration mới nhất, phiên bản app, job
  kind, required checks, số ngày backup) không sửa tay: `python3 tools/docs/gen_sections.py --write` ở repo gốc.
- [ ] **Changelog:** PR `feat`/`fix` người dùng thấy → tiêu đề PR đọc được như một dòng CHANGELOG (release-please lấy từ đây).
- [ ] **LLM:** đổi prompt/model/route → điền mục "LLM change" của mẫu PR CIS (id prompt trong sổ đăng ký
  `docs/llm/prompt-register.md`, loại eval); eval chạy tay theo runbook CIS `docs/llm/eval-runbook.md` (R2 trên golden
  set AA-729, `--stage adhoc_aa900`, trần mỗi lần chạy) — run ID + chi phí ghi vào PR (D-23, handbook §5.7).
  `prompt_version` chỉ khi ledger v2 (AA-804) đã có. Đổi route/model → chụp lại bảng route
  (`tools/docs/gen_llm_routes.py`, root `docs/generated/llm-routes.md`).
- [ ] **Cost:** thêm resource AWS hoặc lượt chạy trả phí → ước tính USD/tháng trong PR body (DM-10.7); resource mới có tag `App` (DM-10.1).

### Cách merge

- **Công cụ (AA-1032, `tools/github/README.md`)** — dùng thay script tự viết trong `.tmp-session/`:
  - mở PR của lane: `python3 tools/github/ship_open_prs.py <wf_id | journal.jsonl> [--only <Repo>] [--dry-run]`
    (lấy `prs[]` của result cuối, kiểm tiêu đề/`Refs`/worktree trước khi push, push không force, in `live_steps`);
  - merge: `python3 tools/github/ship_merge.py '<Repo> <n>' <Repo>#<n> …` — **từ chối khi BẤT KỲ check nào đỏ**
    (không chỉ required; S263 CIS #1225 vào queue với "Migration preflight" đỏ), draft, base không phải nhánh mặc
    định, DIRTY, PR xoá file (`--allow-deletes` khi chủ ý); repo queue đi qua `mergeq.sh`, repo khác squash
    `--match-head-commit`. `--check-only` để chỉ gate;
  - nhánh xếp chồng: `ship_train.py`; migration copy + DB Migrate: `ship_copy_apply.py` (`references/merge-trains.md`);
  - review agent lên PR rủi ro: `post_agent_review.py` qua `as-app.sh` (§1 trên); change control: `change_control.json`.
- Squash chỉ sau `git fetch`; gộp commit bằng `git reset --soft $(git merge-base HEAD origin/main)`, không bằng
  `origin/main` trần. Trước mọi merge: `gh pr diff <n> --name-only` — có file bị xoá/đổi ngoài phạm vi PR thì dừng
  (`ship_merge.py` tự từ chối PR xoá file; file đổi ngoài phạm vi vẫn phải đọc).
- **CIS, Booking, Partner, TripPlanner (từ AA-1119): merge queue (AA-889).** Không `update-branch` nữa: `ship_merge.py` gate mọi check rồi gọi
  `tools/github/mergeq.sh <Repo> <n>` — xếp hàng (`gh pr merge --squash --auto` qua `as-app.sh`), chờ tới merged, in
  SHA. Gọi `mergeq.sh` trần thì nó chỉ đọc check **required**. Queue chạy lại required check trên commit tạm
  `gh-readonly-queue/main/*` (PR đi trước + `main` mới nhất) rồi tự squash vào `main`. Guard §2 (bảng job, wave) kiểm
  **trước khi** xếp hàng vì queue merge tự động. Rút PR khỏi hàng: `tools/github/mergeq.sh <Repo> <n> --dequeue`
  (GraphQL `dequeuePullRequest`, hoặc "Remove from queue" trên UI). `gh pr merge --disable-auto` chỉ huỷ được khi
  check của PR còn chạy; PR đã xanh thì đã vào thẳng hàng, lệnh đó không rút được. Check không báo → queue loại PR sau
  `check_response_timeout`; xem `gh run list --event merge_group`.
- AA-CIS-Infra, repo gốc: `ship_merge.py` (squash thẳng khi mọi check xanh, không `--auto`: PR đã CLEAN
  thì `--auto` báo lỗi).
- Nhiều PR backend cùng repo: **MẶC ĐỊNH xếp hàng cùng lúc** (S271): mọi PR chỉ có code đã xanh → `mergeq.sh` song song
  ngay, mỗi PR một tiến trình nền (`mergeq.sh` chờ tới merged nên vòng `for` tuần tự = chạy từng cái). Queue CIS kiểm
  tới 4 nhóm song song và merge 5 một lượt (`maximumEntriesToBuild` / `ToMerge`). CHỈ chuỗi có phụ thuộc mới tuần tự:
  migration → copy → apply → PR code dùng migration đó. Không viết script "đợi PR trước deploy xong rồi mới xếp PR sau"
  cho PR không phụ thuộc nhau (S271: 7 PR W0 tuần tự ước ~4 giờ, xếp song song còn ~1 giờ). Queue có thể đẩy cả nhóm
  trong một push → một Deploy Dev cho cả nhóm, verify live (§3) cho từng PR của nhóm theo `git_sha` cuối. Deploy đỏ →
  tìm PR gây lỗi trong nhóm trước khi xếp tiếp.
- **Chờ CI / deploy — không ngồi chờ (AA-1420, S313):** chạy `python3 tools/github/ci_watch.py <đích> ...` bằng Bash
  `run_in_background` rồi **làm việc khác ngay** (issue tiếp theo, review lane, draft Jira); khi tool thoát, thông báo
  nền mang dòng `GREEN` / `RED` / `WAIT` từng đích + mã thoát (0 xanh, 1 đỏ, 3 còn chờ quá `--max-minutes`, 2 lỗi đọc).
  Đích: `cis#1234` (mọi check của PR), `run:cis:<id>` (một run, `gh run watch`), `commit:cis:<sha>` (mọi run trên một
  commit, chờ thêm `--settle` giây cho deploy do `workflow_run` khởi), `main:cis` (commit mới nhất của nhánh mặc định:
  CI + Deploy Dev sau merge). Nhiều đích một lệnh = theo dõi song song. Tool chỉ đọc (`gh pr view/checks`, `gh run
  list/view/watch`, `gh api` GET). Chỉ đọc kết quả khi có thông báo; không chồng `sleep; check`. Gom PR nhỏ của một
  wave vào một lượt merge/deploy ở khoảng nghỉ wave (một `ship_wave.py`), rồi một `ci_watch.py main:<repo>` cho deploy.
  Nhiều PR phụ thuộc nhau (migration → copy → code, nhánh xếp chồng) → merge train chạy nền: `references/merge-trains.md`.

### Ngoại lệ: PR release (release-please, AA-891)

- PR `chore(main): release x.y.z` ở cả 4 repo app, do `aa-ecosys-ci-bot` mở và tự cập nhật; chỉ đổi `CHANGELOG.md` +
  manifest + file version (CIS `api/version.py`, Booking `backend/pyproject.toml`, Partner `api/pyproject.toml`,
  TripPlanner chỉ manifest).
- **Không có `Refs AA-xxx`** — ngoại lệ duy nhất của luật Refs; không sửa tay title/body. Mỗi dòng CHANGELOG link tới
  commit/PR gốc, PR đó có `Refs`.
- Agent điều phối merge như mọi PR. Commit release **không** kích hoạt deploy; field `version` trên health (`/health`,
  `/booking/health`, `/crm/health`, TripPlanner `/api/health`) báo bản trước tới lần deploy kế; `git_sha` mới là bằng chứng.
- Sau khi tag: release note theo `docs/templates/release-note.md` (chỉ tính năng đã verify live) → draft Jira (`aa-jira-update`).

## 2. Guard trước merge backend, DB Migrate, Terraform apply

- Deploy Dev của 3 app có ECS worker tự chặn (AA-993 G5, C6.3a), nhưng **chỉ** khi: CIS có wave mở
  (`shared.rerun_wave.status = 'open'`) hoặc đang **chạy** một job kind `deploy_blocking` (`data_erasure`,
  `s1_batch_ingest`) — `/admin/job-runner/deploy-gate`; Booking đang chạy job retention (`bk_retention_job`,
  `bk_retention_inbox_redact`) — `/booking/ops/deploy-gate`; Partner đang chạy `crm_dispatch` — `/crm/ci/deploy-gate`
  (CRM web không có worker nên không có guard). "Đang chạy" gồm cả job kind đó **queued đến hạn trong 15 phút**
  (`blocking_due`: preflight chạy trước khi build, task cũ sẽ claim nó trước SIGTERM). Job queued/running loại khác
  **không** chặn nữa: worker drain khi
  SIGTERM, job còn chạy được release và task mới claim lại (G1–G4). Lý do bị chặn nằm ở `blocked_by` trong log
  preflight. Override chỉ Nghiệp, ghi lý do (`docs/ops/runbooks/deploy-gate-override.md`). Bị chặn → chờ job đó xong
  / đóng wave, hoặc hỏi Nghiệp nếu job treo, không tự override.
- **Không chạy job dài trên một app khi app đó đang ship (S313: hai job `photo_sync` Laos + Sri Lanka chết lúc deploy
  CIS thay worker; job thường không thuộc kind `deploy_blocking` nên deploy gate không chặn).** Photo sync, "Sync now",
  backfill, script ECS exec dài → xếp sau đợt ship của app đó (hoặc ship trước rồi mới chạy). `ship_wave.py` đọc lại
  bảng job của app (như snapshot: `tools/session/job_tables.py` qua ECS exec, chỉ đếm kind/status) **ngay trước merge**
  mỗi PR backend (sau gate, không chỉ lúc xếp hàng): còn job running hoặc wave mở → chờ (`--job-wait N`, 5 phút/lần)
  rồi giữ PR (exit 7, chạy lại được); không đọc được → từ chối; `--override-jobs '<lý do>'` là quyết định của tech
  lead (ghi log). Run ECS exec phiên này mở sau khi wave bắt đầu (`.tmp-session/ecsx/<run id>.out`) → WARN trước mỗi
  merge backend và trong SUMMARY; preflight cảnh báo run mở trong 1 giờ qua. Job bấm từ UI/API thì tool không thấy:
  điều phối tự giữ luật này.
- **Wave đang chạy** → không merge PR backend/pipeline CIS, không DB Migrate (PR chỉ FE thì được); Deploy Dev CIS tự
  chặn khi wave mở. Booking/Partner không đọc wave CIS (design Q4). Driver wave có cờ tạm dừng trước wave kế: đặt cờ →
  chờ wave đang chạy đóng → deploy → verify → gỡ cờ (`aa-wave-rerun`). DB Migrate `apply` vẫn chờ **mọi** bảng job rảnh
  (C6.3b, không đổi).
- Kiểm tay mọi bảng job một lần: DB Migrate `mode=check` (input `migration` = một file đã apply, ví dụ
  `cis/<NNN>_<tên>.sql`; check chỉ báo cáo) liệt kê từng bảng job owner (`<schema>.job`) busy và wave mở.
- **Terraform:** plan trên PR (`terraform-plan.yml`) phải đọc; apply chỉ qua workflow (`terraform-apply.yml`, từ `main`).
  - Apply không có guard job. Trước apply đụng `aws_ecs_service`, `aws_ecs_task_definition` hoặc `aws_lambda_function`
    → idle gate tay (DB Migrate `check` không bảng nào busy, không wave), dán vào session log. Apply chỉ đổi
    alarm/IAM/secret metadata thì không cần gate. `main` của Infra không được có thay đổi đã merge mà chưa apply.
  - Plan guard (AA-846) từ chối thay đổi secret version / `random_password` / RDS instance; `allow_guarded` +
    `allow_reason` chỉ khi PR chủ ý đổi đúng thứ đó.
  - Plan/apply đỏ "Error acquiring the state lock" là tranh lock giữa các run, không phải lỗi code → chờ run kia xong, chạy lại.
  - Apply chạm task def ECS đăng ký revision mới từ template, và Deploy Dev lần sau chép revision ACTIVE mới nhất →
    sau apply, so tên env của revision mới nhất với revision đang chạy; lệch thì sửa trước lần deploy kế.
  - IAM vừa cấp mà apply lỗi → chạy lại lần 2 (eventual consistency).

## 3. Sau deploy — verify live

1. **Revision:** service đã đổi rollout COMPLETED; CIS api và worker cùng image SHA.

   ```bash
   aws ecs describe-services --cluster aa-cis-dev-cluster --services aa-cis-dev-api aa-cis-dev-worker aa-booking-dev-api aa-crm-dev-api aa-crm-dev-web --profile aa365-sso --region us-west-1 --query "services[].{n:serviceName,td:taskDefinition,r:deployments[0].rolloutState}"
   ```

2. **Health:** `git_sha` = commit vừa merge và `/health/ready` 200 — CIS `api-cis…/health`, Booking
   `api-booking…/booking/health`, Partner `partner-dev…/crm/health` (CRM web `/healthz`), TripPlanner web
   `tripplanner…/api/health` (host đủ: root `.claude/CLAUDE.md` mục LIVE ENDPOINTS + bảng repo của
   `docs/ecosystem-architecture.md`).
3. **Worker:** CIS log worker có `job_worker_started` đủ mọi kind. Booking và CRM chạy worker trong process api.
4. **API:** curl **từng endpoint đã đổi** trên domain thật → 200 + đúng shape (field chính, số dòng > 0 khi phải có dữ liệu).
5. **UI:** trang đã đổi → `aa-ui-verify`.
6. **Infra:** apply `gh workflow run terraform-apply.yml --repo AdventureAsia365-Ecosys/AA-CIS-Infra --ref main` xanh;
   plan lại không còn thay đổi ngoài dự kiến.
7. **DB (PR có migration, role, grant, RLS, secret DB hoặc task def DB):** DB Migrate `apply` exit 0 với `ran as: <owner>`;
   PR schema dump đã merge; **DB Isolation Probe** xanh (dán tóm tắt pass / pending / fail), đặc biệt
   `rls.enable_only_has_cis_app_policy`, `rls.force_parity.cis_app`, `sessions.master_break_glass_only`. Đổi
   `DATABASE_URL` / task def → bảng Connections của dump: `cis-api` / `cis-worker` là `cis_app`, `db-migrate` là `db_migrator`.
   Kiểm DB qua ECS exec là việc của điều phối: in dòng ngắn có flush hoặc ghi ra S3 (`aa-cis-schema/references/ecs-exec.md`).
8. **LLM (PR đổi prompt/model/route, AA-900):** sau deploy chạy eval theo runbook CIS `docs/llm/eval-runbook.md`
   (DRY RUN rồi `--enqueue`, job `writing_memory_r2` chạy trên worker — chặn deploy khi đang chạy), đọc kết quả bằng
   `scripts/llm_ops/eval_run_report.py`, rồi comment vào PR: id prompt, run ID, verdict, chi phí log được. Verdict `fail`
   → revert PR.

## 4. Đánh Done

Chỉ khi mục 3 pass và từng gạch "Done when" của issue có bằng chứng. Issue đã đổi dữ liệu tour (viết lại, sửa hàng loạt,
nhập, live / gỡ): thêm một lần kiểm đồng bộ qua, `python3 tools/tour-sync/check.py plan` rồi `record` (AA-1428; hook
`tour-change-guard.sh` chặn Done khi còn nợ), và chép dòng kết quả vào comment. Comment vào issue theo mẫu:

```text
Verified live <dd/mm>:
- PR: #<n> (merged <sha>), ECS <service> :<rev>
- <endpoint> → 200, <tóm tắt shape/số dòng>
- UI: <trang> — screenshot đính kèm / link
- Docs: <file/ID catalog đã sửa, hoặc N/A> · Cost: <0 USD / ước tính USD/tháng>
- Ghi chú: <giới hạn còn lại, issue tách ra nếu có>
```

**Done-when đóng băng (TL-4, tech lead duyệt S262):** khi issue sang In Progress, các gạch "Done when" giữ nguyên tới
lúc đóng. Phát hiện phạm vi mới giữa chừng → mở issue mới (hoặc ghi vào issue đích đã có), không nâng mức Done của
issue đang làm. Sửa câu chữ cho rõ thì được, đổi nghĩa thì không.

**Done-with-scope (TL-4, S262):** một issue được đóng Done khi chỉ một phần phạm vi đã giao, nếu đủ cả hai:

1. phần đã giao được **verify live** như mục 3 (bằng chứng theo mẫu trên);
2. **mọi** phần còn lại có **issue follow-up riêng** (link) **hoặc** một **trigger đã ghi** (điều kiện / ngày sẽ làm, ví
   dụ "khi có ngày go-live", "geocoder trả phí chỉ khi pin ẩn làm hại sản phẩm").

Comment đóng ghi cả hai danh sách, thêm vào mẫu trên:

```text
Done-with-scope:
- Đã giao (verify live): <gạch Done-when đạt, bằng chứng>
- Còn lại: <gạch> → AA-<n> | trigger: <điều kiện/ngày>
```

Thiếu link hoặc trigger cho dù một phần còn lại → không phải Done-with-scope: để In Progress / In Review.

Thiếu bằng chứng nào → để In Review và ghi rõ còn thiếu gì. Linear có thể tự chuyển Done khi merge/deploy dù chỉ có
`Refs` → sau mỗi merge/apply của issue còn mở, `get_issue` kiểm trạng thái, mở lại nếu đóng nhầm.

## 5. Rollback

Deploy hỏng mà circuit breaker ECS không tự lùi → lùi app trước, sửa sau. DB không lùi theo app (migration chỉ tiến).

- Tự lùi (AA-1119 web, AA-1193 API): post-deploy verify đỏ trên `main` → job `rollback` của workflow deploy tự lùi về
  revision chạy trước deploy (API: hỏi lại deploy gate trước, CIS lùi api + worker cùng lúc, kiểm `/health` ra commit
  cũ, gửi alert lên topic alerts kèm check đỏ) và giữ issue `deploy-smoke-red`. Gate giữ / refused / FAILED → lùi tay
  theo runbook bên dưới. Drill API: dispatch Deploy Dev với `drill_force_smoke_fail` khi `main` đi trước bản Dev đang
  chạy (merge một commit không deploy trước).
- Visual đỏ trên `main` (AA-1273) không lùi (chỉ báo cáo) mà giữ một issue `visual-red` mỗi workflow (TripPlanner sau
  deploy web, Partner trên host agency), như E2E Dev giữ `e2e-dev-red`: tối đa một comment mỗi ngày, lượt xanh kế tiếp
  đóng issue (Partner: workflow riêng `visual-report.yml`, chỉ đóng khi lượt xanh chụp đủ mọi trang: sau khi sửa,
  dispatch Visual từ main với `base_url` và `pages=all`). Test Partner chập chờn → cách ly tối đa 30 ngày + issue chủ
  trong `e2e/quarantine.json` của AA-Partner (hết hạn thì lượt chạy đỏ), không chạy lại cho qua.

- Mọi service ECS (CIS api/worker, Booking, CRM api/web/portal): runbook có tham số `docs/ops/runbooks/rollback-ecs.md`
  + helper `tools/ops/ecs_rollback.sh <service> --list | --previous | --to <rev> | --to-sha <sha>` (mặc định DRY RUN, in
  lệnh 1 dòng; `--apply` mới ghi, rồi chờ stable + so SHA ở health). Bỏ qua revision template Terraform (`bootstrap`).
- CIS api + worker: `docs/ops/runbooks/rollback-cis.md` (hai service cùng image). Booking: `rollback-booking.md`.
- Game day $0 (Booking, CRM, ECS web TripPlanner `aa-tripplanner-dev-web`, TP Lambda, gate job-idle của terraform-apply): `docs/ops/drills/rollback-game-day.md`.
- Không còn project Vercel nào (AA-911, AA-1038, S272): admin CIS / Booking và web TripPlanner chạy ECS, rollback bằng `docs/ops/runbooks/rollback-ecs.md` trên `aa-cis-dev-admin` / `aa-booking-dev-admin` / `aa-tripplanner-dev-web` (`rollback-vercel.md` đã superseded).
- Lambda TripPlanner: `docs/ops/runbooks/rollback-tp-lambda.md`; bước Attest của `Deploy Lambdas` đỏ = chưa có gì lên Dev, chạy lại workflow (AA-1350). Terraform: `docs/ops/runbooks/rollback-terraform.md`.
- Mục lục + playbook sự cố: `docs/ops/README.md`. Sự cố ảnh hưởng người dùng → `docs/ops/incident-response.md`.
