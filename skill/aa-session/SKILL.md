---
name: aa-session
description: Nghi thức bắt đầu và kết thúc một phiên làm việc AA_Ecosys — đầu phiên đọc memory HOT + backlog sống + master plan, kiểm STS/ECS/bảng job, đề xuất danh sách issue theo slot; trong phiên giữ checklist sống và bài học chờ, chạy lane code song song (Ultracode); cuối phiên chụp snapshot trạng thái live, soạn draft Jira cho Nghiệp duyệt, rồi mới ghi log/memory/tracker, đóng gói skill đã đổi, để nguyên môi trường. Dùng khi Nghiệp nói "bắt đầu session mới", "dừng session này", "đầu phiên", "kết thúc/chốt phiên", "wrap up", nêu số phiên (ví dụ S251), hoặc khi một phiên AA bắt đầu mà chưa có bối cảnh.
---

# aa-session

> Lớp AA (overlay) của skill generic [`project-session`](../kit/project-session/SKILL.md) (kit dự án mới, tiếng Anh, AA-1103): quy trình chung nằm ở đó; skill này chỉ thêm phần riêng của AA. Đổi quy tắc chung thì sửa skill generic trước.

Bản quy tắc chuẩn tiếng Anh (người và bài học AA Academy đọc): `docs/guides/working-rules/sessions.md`. Skill này
giữ quy trình; sửa quy tắc thì sửa cả hai trong cùng PR, lệch nhau thì áp bên chặt hơn.

Thứ tự ưu tiên khi nguồn lệch: repo > Notion trang canonical > memory > skill. Lệch thì báo Nghiệp, không im lặng chọn.

Luật đứng của tech lead về cách làm trong phiên (cỡ phiên, giải thích issue, tracker, tự làm không nhắc, cửa sổ auto
mode, giờ VN, MFA dự phòng, lưu audit, repo gọn, xoay vòng Notion memory): `references/working-habits.md`. Đọc một lần
mỗi phiên.

## Bắt đầu phiên

1. **Đọc trạng thái đã ghi:** Notion `memory.md` HOT (Program Brain — chỉ workspace `AA_Ecosys`; mỗi phiên chỉ là
   khối trỏ ngắn (S310), chi tiết đọc ở log repo nó trỏ tới), log local mới nhất `docs/sessions/`, backlog sống
   `docs/backlog/README.md` (mục "Time-gated checks", "Waiting on Nghiệp") và master plan
   `docs/backlog/tracker/plan.json`. Không đọc archive trừ khi cần lịch sử cũ; không audit lại toàn Linear
   (chỉ khi backlog cũ hơn ~2 tuần).
   - Trước khi đọc plan: `python3 tools/linear/plan_sync.py --write` (cục bộ, không commit) để trạng thái/ưu tiên/hạn
     issue là số thật từ Linear; tóm tắt lệch (REMOVED / NEW / CHANGED / WARN) vào khối trạng thái đầu phiên.
   - **Jira — việc mới chị Thư giao (tech lead S308):** mỗi đầu phiên tìm issue và comment mới trên Jira từ lúc chốt
     phiên trước: `project in (PR, KAN, CON) AND (created >= "<ngày phiên trước>" OR updated >= "<giờ chốt phiên trước>")
     ORDER BY updated DESC` (Atlassian connector, `searchJiraIssuesUsingJql`). Đọc mô tả + comment của issue chị Thư
     (`thule`) tạo hoặc giao cho tech lead, bỏ qua lượt cập nhật do chính tech lead đăng và việc ảnh CON của nhân viên
     nội dung. Mỗi mục: đã có issue Linear (dẫn mã + trạng thái) hay là việc mới (đề xuất tạo issue, hỏi trước theo
     `aa-linear-issue`). Đưa thành mục "Jira mới" trong khối trạng thái đầu phiên và vào danh sách việc đề xuất.
   - Connector Notion/Linear/Jira lỗi (404, "not connected") mà `claude mcp list` báo Connected → registry của phiên đã
     cũ (hay gặp sau khi đổi tài khoản claude.ai): báo Nghiệp mở lại phiên, không debug. Không có Notion thì đọc HOT
     block từ log local.
2. **Kiểm trạng thái thật**, so với memory (lệnh AWS một dòng, `--profile aa365-sso --region us-west-1`):
   - Phiên AWS sống: `aws sts get-caller-identity --profile aa365-sso` (Identity Center, AA-1004 S305; lệnh lỗi vì
     credentials → Nghiệp chạy `aws sso login --sso-session aa-mgmt-sso --no-browser`). Ghi một dòng "AWS: live" vào khối
     trạng thái; **không ghi giờ hết hạn, không đặt giờ nhắc** cho phiên SSO (tech lead S313: sign-in SSO 12 h từ S311,
     CLI tự gia hạn credential 1 h; giờ hết thật không đọc được nên mọi số phút là báo sai). `aa365-admin` (MFA, role
     `nghiep-admin-12h`) chỉ là dự phòng: khi dùng nó, `python3 tools/github/ship_common.py mfa aa365-admin` in giờ hết
     hạn và số phút còn lại (chỉ đọc trường hạn, không in key/token).
   - **Không nhắc trước khi hết hạn (tech lead S285, S313):** không đặt lời nhắc (CronCreate), không nhắc giờ hết hạn
     trong báo cáo tiến độ. Chỉ báo **một lần, khi đã hết hạn thật** (một lệnh AWS / `ecsx` / `as-app.sh` lỗi vì
     credentials), kèm đúng một lệnh để chạy. Tool ship chỉ cảnh báo số phút còn lại với profile MFA (`< 30′`, train
     `< 60′`); với profile SSO chúng chỉ kiểm phiên còn sống (AA-1420).
   - ECS cluster `aa-cis-dev-cluster`, 8 service `aa-cis-dev-api`, `aa-cis-dev-worker`, `aa-cis-dev-admin`,
     `aa-booking-dev-api`, `aa-booking-dev-admin`, `aa-crm-dev-api`, `aa-crm-dev-web` (CRM +
     Content studio), `aa-tripplanner-dev-web` (TripPlanner web, sau CloudFront): running = desired, rollout COMPLETED; api và worker CIS cùng image SHA.
     Service nào đang tắt → **không tự bật**; báo Nghiệp (agent không bao giờ tự bật/tắt hạ tầng).
   - Bảng job `shared.job`, `booking.job`, `crm.job`: queued/running (query không lọc thời gian). Truy vấn qua ECS exec
     chỉ phiên điều phối làm được (hook chặn subagent).
   - **AI gateway (tech lead S269):** `tools/ecs/ecsx.sh tools/llm/gateway_status.py` (chỉ đọc, $0) — mỗi connection
     enabled / `access_state` / lần probe cuối; deployment ok / denied (tên model bị từ chối); chi tiêu tháng này so với
     cap; 24 h ok / err; route control version + preset; top lỗi 24 h. Connection bật mà denied, chi tiêu sát cap hay
     err 24 h tăng → báo ngay trong khối trạng thái.
   - Jev canary `credit_ok` và số dư DFS, nếu phiên có chạy pipeline.
   - **Guard chạy theo lịch (AA-1024 G14):** `python3 tools/github/guard_runs.py` (chỉ đọc) — lượt schedule mới nhất của
     mọi workflow 6 repo (Secret Scan full history, nightly integration CIS, docs-lint sweep, probe/drift Infra), đỏ
     lên đầu. Có dòng RED → ghi vào khối trạng thái và checklist (một việc phải xử lý trong phiên, không để trôi).
   - **Dòng RED "đo mà chưa xử lý" (AA-1270, S306):** cùng lệnh `guard_runs.py` in tiếp khối của
     `tools/github/start_red.py` (chạy riêng được, `--only`): alarm CloudWatch ở ALARM > 24 h, workflow đỏ trên nhánh
     mặc định > 12 h, cron không bắn (lượt lịch cuối cũ hơn chu kỳ + 24 h, hoặc chưa từng chạy, hoặc GitHub tắt vì không
     hoạt động), migration đã merge > 12 h mà chưa áp, Terraform main chưa apply / drift tăng, drift schema tăng trong 7
     ngày, vi phạm RLS chưa allowlist, checkout chính bẩn / lệch nhánh / có commit chưa push, tuổi số liệu Delivery
     metrics (> 12 h đỏ), và một dòng `[skill]` so bản skill aa-session đã nạp (`~/.claude/skills/synced/*/`, bản mới
     nhất) với `skill/aa-session/SKILL.md` trên origin/master bằng sha256 (WARN khi lệch: theo bản của repo, upload zip
     mới; "not found" khi không có bản nạp; GRD-20, S311). Chạy sau `git fetch` của repo gốc (đọc reference trên
     origin/master). Mỗi dòng RED là một việc
     trong checklist phiên; dòng `???` = nguồn không đọc được (thường là phiên SSO hết hạn), ghi rõ "chưa kiểm".
   - **Vệ sinh CI (AA-1024, S273):** `python3 tools/github/ci_hygiene.py` (chỉ đọc), chạy cạnh `guard_runs.py` — cache
     Actions mỗi repo so với trần 10 GB (top key theo dung lượng, tách main / PR / merge queue), cache của PR không còn
     mở và của merge queue cũ > 2 h, và quét workflow + composite action tìm bước tải binary từ ngoài không có cache +
     sha256 pin. Dòng RED (repo > 8 GB hoặc tải ngoài chưa cache) → ghi vào khối trạng thái và checklist. Còn cache cũ →
     `--clean` (chỉ xoá cache PR không còn mở và queue cũ; cache main không bao giờ bị đụng). Cache CodeQL (default
     setup) chỉ báo dung lượng, không chỉnh được từ workflow.
   - **Sentry (tech lead S285):** mọi project (CIS, Booking, Partner/CRM, TripPlanner), môi trường `dev`: issue chưa
     resolve mới hoặc tăng từ phiên trước, xếp theo số event 24 h. Đọc qua connector claude.ai Sentry; connector bị từ
     chối → ghi "Sentry: chưa kiểm (cần đăng nhập lại connector)" vào khối trạng thái, không bỏ qua im lặng. Issue có
     stack trong file `ecsx-*` là lỗi của script tạm của agent, không phải lỗi app (từ S285 `ecsx_runner` tắt Sentry
     cho script, `ECSX_KEEP_SENTRY=1` mới bật lại): resolve kèm ghi chú. Lỗi app thật → một dòng trong checklist (sửa
     trong phiên hoặc follow-up có lý do).
3. **Đề xuất danh sách issue** theo master plan: trước hết issue có `session` = phiên này, rồi slot kế, rồi theo thứ tự
   milestone; mỗi dòng ghi slot (S-số + milestone); bỏ qua hay kéo lên sớm thì nói vì sao. Slot là **thứ tự, không
   phải cổng**: việc đủ điều kiện kỹ thuật thì kéo lên làm. Chỉ phụ thuộc thật mới chặn (migration phải áp trước, bảng
   job bận, MFA, tiền, quyết định chỉ Nghiệp/chị Thư đưa ra). Không tự đặt trần "≤ N việc mỗi lane".
   - Cỡ phiên (S302, phiên 06:00–21:00 giờ VN mỗi ngày, S311): Ultracode bật → 12–15 issue chạy liên tục bằng lane song song, kéo
     tiếp việc sẵn sàng tới 21:00; tắt → ít nhất 3–5. Mỗi issue 1–3 dòng lời thường (làm gì / vì sao bây giờ).
   - Liệt kê mọi issue **In Progress**: đủ Done-when → đóng ngay kèm bằng chứng (`aa-ship`); còn ít → làm xong trong
     phiên; bị chặn → ghi rõ cái gì chặn. Ưu tiên làm xong việc dở trước việc mới.
   - **Trần WIP (TL-3 phần đã duyệt, tech lead S262; AA-1283 S306 đếm cả In Review):** tối đa **8 issue In Progress +
     In Review toàn team** (Linear team `AA_Ecosys`, mọi project). Issue có session là mốc ngày còn phía trước
     (`≥dd/mm`, `mm/yyyy`), `at go-live`, `parked`, hoặc needs `waiting:date until YYYY-MM-DD` chưa tới → liệt kê riêng
     "chờ ngày", không đếm. Đọc bằng `python3 tools/linear/plan_sync.py --validate` sau `--write` (bước 7a): dòng RED
     (WIP quá trần; `waiting:human since …` > 21 ngày không có `until`) và WARN forecast milestone quá hạn → ghi vào khối
     trạng thái. Quá 8 → phiên mở bằng một lượt hội tụ: đóng (Done hoặc Done-with-scope, `aa-ship` §4), trả về Backlog
     kèm lý do, hoặc làm xong, tới khi ≤ 8, rồi mới chuyển issue mới sang In Progress. Đây là trần do tech lead đặt,
     không phải trần agent tự đặt; trần theo lane / theo cỡ (≤ 3 mỗi lane, ≤ 2 L/XL) chưa duyệt, không áp.
     Số WIP trong khối trạng thái lấy từ dòng `--validate`, không đếm tay (S310: đếm tay báo 13/8, thật là 20/8).
   - Mỗi issue `get_issue` để chắc title đúng.
   - **Việc cần quyết (S310):** lựa chọn Dev đảo lại được → làm theo đề xuất (T3), ghi "Đã làm theo đề xuất", không hỏi;
     chỉ loại cần người (chi tiền mới, prod, pháp lý, dữ liệu / tiền thật, không đảo lại được, đổi hàng rào của agent)
     lên trang quyết định tuần (`ai-nghiep/references/asks-and-hand-steps.md`); việc gấp mới mở trang riêng.
   - **Spec (AA-1137):** issue có migration/auth/nhiều repo mang feature spec, issue thường quick spec, chore không
     (`aa-linear-issue` mục Spec). Chốt danh sách = duyệt requirement của các spec đó; quyết định `Hard to reverse: yes`
     trong `design.md` đưa lên trang quyết định tuần để tech lead duyệt riêng (chặn lane thì trang riêng).
4. **Báo lệch:** state thật khác memory (revision, job treo, issue đã đóng, PR mở) → nói ngay trước khi làm.
4b. **Quét Jira hằng ngày (S312):** mọi issue đang mở `project in (PR, KAN, CON) AND statusCategory != Done AND
   updated >= -1d` (hoặc từ phiên trước), của Nghiệp **và của người khác** (chủ doanh nghiệp, Trang…): comment mới,
   đổi trạng thái/người nhận, issue mới. Cập nhật nào chạm việc của hệ thống → báo kèm **đề xuất kỹ thuật cụ thể** sau
   khi đã đọc/đếm đủ dữ liệu liên quan (không đề xuất từ mẫu; không đẩy việc thành yêu cầu quy trình cho người, không
   soạn comment cho việc chủ doanh nghiệp đã giao cho nhân viên). Lặp lại lúc chốt phiên. Không tự đăng/đổi gì trên Jira.
5. **Đọc bài học:** mục liên quan trong `aa-lessons/lessons.md`, và `.tmp-session/S<nnn-1>-lessons-pending.md` nếu
   phiên trước chưa chuyển hết.
6. **Lịch vận hành (AA-1184) + rà soát định kỳ (AA-838, data standards C4.3 / C8 / DM-8.10)** — mọi việc có ngày
   nằm trong `docs/ops/calendar.yaml` (không còn ở backlog §1). Chạy `python3 tools/ops/ops_calendar.py status`
   (chỉ đọc, offline): dòng OVERDUE / DUE_SOON / OPEN → đưa vào khối trạng thái và danh sách việc của phiên (OVERDUE =
   việc phải xử lý trong phiên, hoặc dời ngày có lý do trong calendar). Workflow "Ops calendar" chạy thứ Hai đỏ khi có
   dòng quá hạn (`guard_runs.py` hiện nó); check `ops_calendar_overdue` đỏ trên CIS › Compliance readiness ngay hôm
   dòng quá hạn. Xong một việc → `done: <ngày>` trong calendar, rồi `render --write` + `ics --write` cùng PR.
   Hạn của ba rà soát dưới đây cũng do calendar tính (OC-001, OC-003 đọc folder audit mới nhất; OC-004 do check
   `last_access_review` chấm theo setting admin `cis.compliance.access_review_max_age_days`):
   - **Tuần (C4.3):** phiên đầu mỗi tuần ISO, và sau mỗi wave: `pg_stat_statements` top 20 theo role (tổng + mean),
     slow log > 500 ms, lock wait, PI top SQL. Ghi 1 đoạn trong log phiên ("C4.3 tuần W<nn>"); hạn = log phiên gần nhất
     có dòng đó cách ≥ 7 ngày. Mục tiêu C1.2 trượt 2 tuần liên tiếp → báo Nghiệp (C1.2a).
   - **Tháng (C8):** phiên đầu mỗi tháng: rà soát dung lượng + chi phí (9 mục C8b, danh sách quyết định C8c), lưu
     `docs/audits/<date>-S<nnn>-capacity-review/` qua root PR. Hạn = folder `*capacity*` mới nhất trong `docs/audits/`
     thuộc tháng trước. Mẫu `docs/templates/capacity-review.md`; cách làm + script: folder đầu tiên
     `docs/audits/2026-10-28-S255-aa838-capacity/`.
   - **Quý (DM-8.10):** phiên đầu mỗi quý: rà soát quyền (role, grant, default ACL, IAM đọc secret DB, user Cognito
     `aa-workforce`), lưu `docs/audits/<date>-S<nnn>-access-review/` theo mẫu `docs/templates/access-review.md` và liệt kê
     nó trong `docs/security/README.md`. Hạn = check `last_access_review` (ngày rà soát mới nhất trong README đó) quá
     setting `cis.compliance.access_review_max_age_days` (mặc định 100 ngày, sửa ở trang admin).
   - Không bao giờ chạy `pg_stat_statements_reset()` trừ ngay sau một rà soát tháng đã lưu snapshot top 50 (C4.3a).

7. **Ngay sau khi Nghiệp chốt danh sách — cập nhật master plan (BẮT BUỘC, tech lead nhắc S264 và S271):**
   (a) `python3 tools/linear/plan_sync.py --write` sau mọi đổi trạng thái Linear của lượt hội tụ; (b) sửa tay
   `plan.json`: `session` = phiên này, `next_session`, và `session` / `next` của mọi issue đã chốt (kể cả issue kéo lên
   sớm); `--validate`; spec của issue đã chốt: `status: approved` + `approved_at` (spec repo gốc trong root PR của phiên,
   spec repo con trong PR đầu của lane); (c) tạo checklist sống + `sessions/S<nnn>.json` (kpis + groups, `s` ∈ done/run/wait/warn/block)
   + thêm dòng vào `sessions/index.json` (lấy bản live bằng Artifact read, giữ các phiên cũ); (d) **publish tracker**
   theo `docs/backlog/tracker/README.md` bước 4. Làm xong bước này rồi mới mở lane / bắt đầu việc đầu tiên. Có
   `.tmp-session/S<nnn>-lanes.json` (soạn lúc chốt phiên trước, Kết thúc phiên bước 6) → launch đúng block `args` của
   từng lane đã duyệt, chỉ sửa `date` / `migStart` sau lượt kiểm nhanh.

Đầu ra: một khối ngắn gồm trạng thái (3–5 dòng), khối AI gateway (2–4 dòng từ `gateway_status.py`: connection bật,
deployment denied, chi tiêu / cap, lỗi 24 h, route version), lệch nếu có, danh sách việc kèm slot.

## Trong phiên

- **Checklist sống:** đầu phiên tạo `.tmp-session/S<nnn>-checklist.md` — issue gom theo nhóm, mỗi dòng `[x]` xong /
  `⏳` đang chạy / `⛔` bị chặn + lý do / `[ ]` chưa làm, cộng mục "Ràng buộc" và "Quyết định của Nghiệp". Báo
  Nghiệp mở bằng Markdown Preview (Ctrl+Shift+V). Cập nhật sau mỗi bước xong; lúc chốt phiên nó là nguồn cho log.
  Hook Stop nhắc một lần mỗi lượt khi lượt đó có làm việc (sửa file, commit, lane, ship / deploy) mà checklist chưa
  đổi (AA-1420, `.claude/hooks/stop_checklist.py`): đánh dấu xong / thêm dòng chờ rồi kết thúc lượt.
  **Publish checklist thành tab "Phiên" của trang tracker** (S264, `docs/backlog/tracker/README.md` mục Session tab):
  đầu phiên, sau mỗi bước lớn và lúc chốt (`sessions/S<nnn>.md` + `sessions/index.json`, chỉ đi kèm artifact, không commit).
- **Bài học chờ:** tìm ra nguyên nhân gốc → ghi ngay 1 dòng (mẫu `aa-lessons`) vào `.tmp-session/S<nnn>-lessons-pending.md`.
- **Mỗi issue khi bắt đầu:** 3–6 dòng tiếng Việt cho Nghiệp — vấn đề / làm gì / ai làm / kiểm thế nào. Việc rộng
  (audit, migration nhiều file, nghiên cứu nhiều nguồn) mà Ultracode đang tắt → một dòng gợi ý bật.
- **Điều phối và subagent:** subagent không push, merge, `gh workflow run`, Terraform apply, DB Migrate, ECS exec
  (hook `.claude/hooks/subagent-guardrails.sh`; hook chỉ đọc dòng lệnh nên brief phải nói rõ, kể cả khi gọi qua
  script helper). Brief lane kết thúc bằng mục "bước live cho điều phối"; lane "verify live" chỉ chuẩn bị runbook/
  script, điều phối chạy. Mỗi lane một thư mục scratch riêng; script dùng lâu hơn một lượt để trong
  `.tmp-session/S<nnn>/`, không để trong scratchpad. Lane song song dưới Ultracode (Workflow `tools/workflows/lane.js`,
  RAM, resume) → `references/parallel-lanes.md`.
- **Push / PR / merge** chỉ điều phối, qua `tools/github/as-app.sh` (GitHub App `aa-agent`), theo `aa-ship`.
- **Bước auto mode chặn** (đổi quyền IAM/Cognito, ghi secret…) → gom vào một cửa sổ, báo trước bước nào cần, xong thì
  báo ngay "bật lại auto mode được rồi".
- **Câu hỏi cho Nghiệp:** bối cảnh bằng lời thường + đề xuất trả lời sẵn. Việc Dev đảo lại được → T3 (làm, ghi log);
  loại cần người → gom vào trang quyết định tuần (thứ Sáu, ≤ 10 lựa chọn; gấp thì trang riêng). Câu hỏi cho chủ doanh
  nghiệp → danh sách chờ, vào agenda chủ doanh nghiệp (Kết thúc phiên bước 4a), không hỏi qua Jira.
  Câu hỏi mở không phải lý do dừng: làm theo đề xuất, báo để Nghiệp đảo nếu muốn. Chỉ dừng vì chặn thật.
- **Dev không chờ:** không treo việc sau "đợi N ngày / cửa sổ đếm"; tự tạo traffic/bằng chứng ngay rồi đóng.
- **Không ngồi chờ CI / deploy (AA-1420):** sau push / merge chạy `tools/github/ci_watch.py` nền (`aa-ship` mục
  "Chờ CI / deploy") rồi làm issue khác; đọc kết quả khi có thông báo. Lane chọn model theo việc: tìm kiếm,
  chạy test, lint, chuẩn bị review → loại agent nhẹ (`.claude/agents/`); thiết kế, review → mạnh nhất
  (`ai-nghiep` mục "Model theo lane").
- **Audit/báo cáo/artifact** sinh ra trong phiên → lưu ngay vào `docs/audits/<yyyy-mm-dd>-S<nnn>-<slug>/` (kèm link
  artifact) để vào root PR cuối phiên.
- Quyết định kiến trúc → đề xuất ADR (`ai-nghiep/references/adr.md`). Issue xong → `aa-ship` (verify live rồi mới Done).
- Wave đang chạy → `aa-wave-rerun`; deploy backend CIS / DB Migrate chỉ trong khoảng nghỉ giữa wave.
- **Làm xong rồi mới nói tới chốt phiên:** còn việc tự làm được (In Progress, phát hiện phụ, bước kiểm live) thì làm
  tiếp, không liệt kê lại thành lời nhắc. Chốt phiên chỉ khi Nghiệp nói "dừng session này" hoặc mọi việc còn lại
  đều bị chặn thật (kèm cái gì chặn). Không chốt khi lane code của phiên còn chạy: chờ, gác cổng, mở PR rồi mới ghi log.

## Kết thúc phiên

Thứ tự bắt buộc: **chốt việc → kiểm nguồn thật → bài học → Jira duyệt + đăng → mới ghi log / memory / tracker**.
Log ghi sau cùng nên có cả kết quả Jira và số liệu đã kiểm, không chép từ trí nhớ của phiên.

1. **Chốt việc + Linear.** Issue đã verify → Done kèm comment bằng chứng; đang dở → In Progress kèm còn lại gì và cái gì
   chặn. Rồi `python3 tools/linear/done_audit.py --since <giờ bắt đầu phiên, UTC>` (AA-1024 G11, chỉ đọc): issue nào
   sang Done mà thiếu comment bằng chứng (mẫu `aa-ship` mục 4) hoặc thiếu gạch Done-when → mở lại (In Review) hoặc
   thêm comment, không để Done khống (Linear tự chuyển Done khi merge / DB Migrate).
2. **Kiểm nguồn thật (snapshot), trước khi viết bất cứ log nào.** Mọi con số trong log / memory / tracker lấy từ bước
   này (revision, SHA, migration hay lệch khi phiên dài):
   - STS acc2.
   - ECS: mỗi service trong 8 service ở trên → task definition đang chạy (family:revision), image tag, rollout,
     running/desired; api và worker CIS cùng SHA. Revision mới nhất của mỗi family phải là revision đang chạy — một
     Terraform apply chạm ECS để lại revision mẫu mà deploy kế tiếp sẽ chép (xem `aa-lessons`, mục Vận hành).
   - Endpoint: CIS `/health` + `/health/ready`; Booking `/booking/health` + `/booking/health/ready`; CRM api
     `/crm/health` + `/crm/health/ready`; CRM web `/healthz` (cả hai trên host `portal.`; `partner-dev.` chỉ còn `/crm*`); git_sha khớp ECS. Staff web: CIS admin
     `https://aa-cis.lumiguides.it.com`, Booking admin `https://booking.lumiguides.it.com` (image tag khớp commit deploy
     của `deploy-admin-dev.yml` mỗi repo). TripPlanner: web `https://tripplanner.lumiguides.it.com/api/health` (ECS
     `aa-tripplanner-dev-web` sau CloudFront, `Deploy Web Dev`; `git_sha` phải khớp image tag của task đang chạy); hai Lambda không có health → gọi một route browse (`/api/browse?resource=countries`) và đọc
     `CodeSha256` của `aa-tripplanner-dev-browse` / `-assembly`. Host: bảng repo của `docs/ecosystem-architecture.md`.
   - Migration mới nhất mỗi owner (CIS, `bk-`, `tp-`, `crm-`): `/health/ready` hoặc dòng "Verified" của
     `docs/architecture/db-schema-reference.md`.
   - Bảng job `shared.job` / `booking.job` / `crm.job` và wave: còn job / wave mở / cờ nào đang giữ?
   - Mỗi repo (gốc + 5 con: CIS, Booking, TripPlanner, Partner, Infra): head nhánh mặc định, PR còn mở, CI run cuối;
     soát commit lạ xoá nhiều file trên main (squash từ base cũ có thể revert âm thầm).
   - Ghi rõ thứ **cố ý để BẬT** cho phiên sau (cờ/route của wave đang dở).
   - **Docs (AA-1132):** sau khi `git fetch` 5 repo con, ở worktree root PR cuối phiên chạy
     `python3 tools/docs/gen_sections.py --write --repos-root /home/nghiep/projects/AA-Ecosys --repos-ref origin/main --github`
     (làm mới phiên bản app, job kind, required checks, số ngày backup trong các khối `gen:`; migration mới nhất đi theo
     PR bot schema dump) và `python3 tools/docs/docs_freshness.py report --deps-root /home/nghiep/projects/AA-Ecosys
     --deps-ref origin/main --out docs/audits/<date>-S<nnn>-<slug>/docs-freshness.md` (trang + file agent/`CONTEXT.md`
     cần đọc lại vì code đổi sau lần sửa cuối). Với mỗi repo có PR merge trong phiên (`D` = thư mục repo, vd.
     `apps/AA-CIS-App`, `infra/AA-CIS-Infra`; repo gốc dùng `origin/master`):
     `B=$(git -C /home/nghiep/projects/AA-Ecosys/$D rev-list -1 --before="<giờ bắt đầu phiên, UTC>" origin/main)` rồi
     `python3 tools/docs/doc_impact.py check --repo <Repo> --repo-dir /home/nghiep/projects/AA-Ecosys/$D --base "$B"
     --head origin/main` (diff đúng checkout của repo đó, tới main đã fetch, không cần reset checkout). Trang OPEN →
     một subagent đọc trang so với code vừa merge, sửa trong root PR hoặc ghi lệch vào snapshot. Chỉ cảnh báo, không
     chặn chốt phiên.
   - Lệch giữa snapshot và điều phiên tưởng → xử lý hoặc ghi rõ là lệch; không viết log theo điều tưởng.
   Ghi vào `docs/audits/<date>-S<nnn>-<slug>/state-snapshot.md` (tiếng Việt, chỉ tên/số, không account ID, ARN hay
   giá trị secret).
3. **Bài học:** chuyển `.tmp-session/S<nnn>-lessons-pending.md` vào `aa-lessons/lessons.md` (đúng mục, tiếng Việt), rà
   cái còn thiếu. Lưu ý kỹ thuật lặp lại ≥ 2 phiên → đưa vào skill phù hợp rồi xoá khỏi memory.
4. **Jira — nháp → Nghiệp duyệt → đăng, TRƯỚC khi ghi log** (`aa-jira-update`): rà **mọi issue Jira chưa Done**
   (`project in (PR, KAN, CON) AND statusCategory != Done`), đối chiếu commit/PR của phiên theo chủ đề, đọc comment
   gần nhất để không lặp. Soạn draft (số liệu từ snapshot; mỗi khẳng định có bằng chứng live + ảnh; chỉ báo việc đã
   ship). Dán **nguyên văn mọi draft** trong tin nhắn cuối phiên, đưa duyệt **một lần**; **không tự đăng** khi chưa
   duyệt. Đăng xong ghi link comment (hoặc "chưa đăng: lý do") vào `docs/audits/<date>-S<nnn>-<slug>/jira-drafts.md`.
   Ngoại lệ: tách phiên trong **cùng ngày**, hoặc phiên chạy qua nửa đêm sang ngày mới (S249, S252) → draft gom sang
   phiên sau, ghi rõ trong log.
   Nhịp (tech lead S310): comment tính năng **mỗi phiên** như trên (không @mention, không câu hỏi cho chủ doanh nghiệp)
   **cộng** báo cáo tuần PR-20 ở bước 4a — chỉ báo cáo tuần @mention chị Thư.
4a. **Thứ Sáu (không có phiên thứ Sáu thì phiên cuối tuần), từ 12/12/2026 — gói tuần**, cùng lượt duyệt với bước 4:
   - **Báo cáo tuần PR-20** (`aa-jira-update` mục Báo cáo nền tảng hằng tuần), một story mỗi tuần lịch.
   - **Trang quyết định tuần** (artifact, `ai-nghiep/references/asks-and-hand-steps.md` mục Trang quyết định tuần): ≤ 10
     lựa chọn, chỉ loại cần người; việc gấp giữa tuần vẫn được trang riêng. Lựa chọn Dev đảo lại được không lên trang,
     nằm ở mục "Đã làm theo đề xuất" của log (T3).
   - **Agenda chủ doanh nghiệp:** sinh từ danh sách chờ (backlog sống mục "Waiting on Nghiệp" + issue mang
     `waiting:human` chờ chủ doanh nghiệp), lấy **5 mục đầu** theo tuổi / mức chặn; mỗi mục một câu hỏi lời thường + giá
     trị mặc định hệ thống đang dùng tạm. Tech lead mang vào buổi gặp tuần; agent không đăng lên Jira, không nhắc lịch.
     Lưu `docs/audits/<date>-S<nnn>-<slug>/owner-agenda.md`; câu trả lời tech lead mang về → ghi vào issue / backlog.
5. **Rồi mới ghi**, tất cả từ snapshot (bước 2) + kết quả Jira (bước 4):
   - **Series nội dung riêng tư:** log, snapshot, backlog, tracker và memory ghi vào repo public chỉ nêu mã issue của series (vd. "AA-1021 (content series, details private)"), không tả tên, tập, kịch bản, giọng, nền tảng đăng; chi tiết để thư mục riêng / Drive.
   - **Ảnh trong root PR (AA-1161):** tối đa ~5–10 ảnh chính, đã nén (`tools/docs/compress_images.py`, ≤ 500 KiB/ảnh,
     ≤ ~10 MiB cả PR — lean guard chặn ở pre-push + CI); bộ đầy đủ/video lên S3 `audit-assets/<thư mục phiên>/` hoặc Drive,
     link trong `ASSETS.md`. Không commit build artifact hay binary.
   - **Một bản ghi phiên → 4 đầu ra (AA-1285, AA-1286):** điền `.tmp-session/S<nnn>-session.json` (schema
     `tools/session/session.schema.json`, mẫu từ S310: `tools/session/fixtures/S310-session.json`; mọi số từ snapshot
     bước 2 + kết quả Jira bước 4; `decisions` chỉ lời Nghiệp, `hot` ≤ 5 ý, `next_session` theo thứ tự, mỗi ý có
     `issue` thì issue đó được xếp slot phiên sau; ghi giờ bắt đầu chốt phiên). Sau `plan_sync.py --write --session
     S<nnn> --log-draft` (dưới đây), ở worktree root PR cuối phiên:
     `python3 tools/session/close_outputs.py --check .tmp-session/S<nnn>-session.json` → `--print` (đọc lại) →
     `--write`: ghi log phiên, dòng index, dòng `_Last updated_` của backlog (bỏ dòng bảng của issue đã đóng, trừ §2
     và bảng GRD) và `session` / `next_session` / `log[0]` / slot phiên sau của `plan.json` qua writer của
     `plan_sync`; in khối Notion HOT để điều phối prepend bằng connector (tool không gọi Notion). Sửa thì sửa bản ghi
     rồi chạy lại (log có dấu "generated", chạy lại ghi đè; log viết tay bị từ chối trừ khi `--force`). Ghi
     `close_minutes` (từ lúc bắt đầu chốt tới đầu ra cuối) vào bản ghi và chạy lại một lần để log có số đo.
     Phần dưới mô tả nội dung các đầu ra đó; chỉ sửa tay cái tool không sinh (bảng backlog, checks, waiting, milestone).
   - **Log local** `docs/sessions/<yyyy-mm-dd>-S<nnn>-<slug>.md` (ghi rõ tác nhân) + index `docs/sessions/README.md`
     (có mục Jira: đã đăng / chờ). Log repo là nguồn (repo > Notion) nên giữ đủ các mục: **Quyết định của Nghiệp** (chỉ
     điều Nghiệp nói, không phải đề xuất của agent), **Đã làm theo đề xuất** (T3), **Kết quả chính** (issue + PR + bằng
     chứng verify), **Trạng thái kiểm cuối phiên** (revision/SHA/migration từ snapshot), **Việc cần làm đầu phiên sau
     (S<nnn+1>)** (có thứ tự), **Lưu ý kỹ thuật** (chỉ điều mới, chưa có trong skill).
   - **Session block** prepend vào đầu Notion `memory.md` HOT — **khối trỏ ngắn, không chép lại log** (tech lead S310):
     ```
     ## S<nnn> (<dd/mm/yyyy>, <Claude Code|Claude Chat> — <môi trường>): <tiêu đề ngắn>
     - <tối đa 5 ý, mỗi ý một dòng: quyết định của Nghiệp, kết quả chính, trạng thái cuối, việc đầu phiên sau>
     Log: https://github.com/AdventureAsia365-Ecosys/AA-Ecosys/blob/master/docs/sessions/<file log>.md
     ```
     **Chỉ prepend.** Agent không cắt, không di chuyển, không xoá session block cũ; Nghiệp tự chuyển phiên cũ sang
     archive bằng tay. Không có connector Notion → để block trong log local cho phiên sau dán.
   - **Backlog sống** `docs/backlog/README.md` + `docs/backlog/tracker/plan.json`: issue đã đóng **rời backlog** (xoá
     dòng của nó; không chép sang mục nào — backlog chỉ trỏ tới `docs/linear-export/` + lịch sử git, export + archive
     giữ issue đóng, S310 AA-1209; từ S311 §5 là bảng GRD); trước hết
     `python3 tools/linear/plan_sync.py --write --session S<nnn> --log-draft` (trường Linear sở hữu + nháp `log[0]`),
     rồi `close_outputs.py --write` (session, `log[0]`, slot phiên sau), rồi mới sửa tay milestone/checks/waiting,
     `--validate`, publish lại trang tracker theo
     `docs/backlog/tracker/README.md` (link nằm ở đó). Artifact thuộc tài khoản claude.ai đã publish nó: sau khi đổi
     tài khoản, `read` trước; bị từ chối ghi → publish trang mới dưới tài khoản hiện tại và cập nhật link trong README.
6. **Chuẩn bị sẵn lane của phiên sau (S309, T5)** — để sáng hôm sau tech lead chỉ cần duyệt danh sách là lane đầu
   tiên chạy trong khoảng 10 phút (không mất 30–45 phút đọc trạng thái, chuyển kế hoạch, viết tham số):
   - (a) **Slot phiên sau trong `plan.json`** (cùng lượt sửa tay ở bước 5): `next_session` = `S<nnn+1>`; mỗi issue đề
     xuất cho phiên sau có `session` chứa `S<nnn+1>` và `next` là một dòng việc đầu tiên; đề xuất theo đúng luật bước
     3 Bắt đầu phiên (việc dở trước, cỡ phiên, trần WIP); `plan_sync.py --validate` xanh.
   - (b) **Tham số lane sẵn chạy** `.tmp-session/S<nnn+1>-lanes.json` (gitignored, không commit):
     `{"session": "S<nnn+1>", "prepared_in": "S<nnn>", "lanes": [{"issue": "AA-n", "ready": "<đủ Ready / thiếu gì>",
     "depends": ["<migration hoặc PR phải merge trước>"], "heavy": true|false, "args": {...}}]}`, theo thứ tự chạy.
     `args` là block dán thẳng vào Workflow `tools/workflows/lane.js`: `key`, `goal` (mã issue đầu tiên + lát việc +
     đường dẫn plan/spec), `session: "S<nnn+1>"`, `date` (ngày dự kiến), `migStart` cho MỌI owner lane có thể chạm
     (dải không chồng nhau giữa các lane), và `lenses` / `spec` + `tasks` / `reviewers` khi cần; lane làm thêm issue
     thứ hai → `issues: ["AA-m"]`; lane `heavy: false` → `"heavy": "no: <lý do>"` trong `args`. Mọi việc UI kit core
     của đợt gom vào MỘT lane (`references/parallel-lanes.md`); lane `heavy` xếp theo RAM (tối đa 2 lane nặng).
   - (c) **Đầu phiên sau** (Bắt đầu phiên bước 3 và 7): đọc file đó, kiểm nhanh cái có thể đổi qua đêm (bảng job,
     PR bot / PR merge mới, số migration mới nhất mỗi owner → chỉnh `migStart`, issue đổi trạng thái), sửa `date`;
     tech lead duyệt danh sách → bước 7 (plan.json `session`, tracker) → launch lane theo đúng `args` đã soạn.
7. **Skill đổi trong phiên → đóng gói cho claude.ai:** `tools/skills/package_skills.sh --changed <commit đầu phiên>` →
   `skill/dist/<tên>.zip` (mỗi zip một skill); báo Nghiệp danh sách zip cần upload (`skill/README.md`).
8. **Linear export + archive:** `python3 tools/linear/linear_export.py --archive` (dry run) rồi thêm `--apply`; tool
   tự quét gitleaks mọi file xuất của lượt chạy (cả file không đổi) (cần `GITLEAKS_BIN` hoặc `gitleaks` trên PATH, exit 2/3 thì không archive). Root PR
   gom log / audit / backlog / lessons → chờ Docs lint xanh → điều phối tự merge. Mọi repo (gốc + 5 con) về
   `main`/`master` cây sạch; dọn worktree và file tạm (S3 scripts, `.tmp-session` của phiên): worktree lane đã merge
   → `python3 tools/github/wt_clean.py` (dry run) rồi `--apply` (chỉ xoá cây sạch có PR MERGED). Trước khi dọn worktree:
   `python3 tools/uat/check_takes_uploaded.py .tmp-session/wt/<lane>` phải xanh (take UAT PASS đã đóng gói + `rclone
   check` 0 differences); hook `aa_shell_guard` UAT-1 chặn `git worktree remove` / `rm -r` khi còn take chưa upload.
   Root PR viết tay cũng qua check `PR title` (AA-1024 G11): title không mã AA-n; body chỉ nêu mã trong dòng
   `Refs AA-n[, AA-m] <chữ tự do>` (issue đóng / thêm trong backlog → ghi bằng lời, không ghi mã ngoài dòng Refs;
   mã trong đường dẫn file được bỏ qua) — sai thì merge bị chặn vì root đòi MỌI check xanh.
9. **KHÔNG dừng môi trường.** Agent không tự `cis-stop`/`cis-start`, scale ECS, stop RDS/NAT — chỉ Nghiệp làm hoặc yêu
   cầu rõ. Tách phiên cùng ngày khi wave đang dở → giữ nguyên cờ/route wave, ghi trong handoff cái gì đang BẬT và wave
   kế tiếp; chỉ trả cờ khi chuỗi wave xong hoặc gặp điều kiện dừng.
10. **Tóm tắt 3 dòng** cho Nghiệp: đã làm / còn lại (và cái gì chặn) / phiên sau bắt đầu từ đâu.
