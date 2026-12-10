---
name: aa-linear-issue
description: Tạo, cập nhật và đóng issue Linear cho AA_Ecosys theo chuẩn của Nghiệp — hỏi trước khi tạo, kiểm trùng, template Problem/Scope/Done-when kiểm chứng được, đúng project và độ ưu tiên, xác minh số issue trước khi ghi, giữ quota gói Free (export + archive), và chỉ đóng khi có bằng chứng. Dùng khi tạo issue, comment, đổi trạng thái, giao issue cho lane Claude Code, hoặc dọn/archive issue Linear.
---

# aa-linear-issue

> Lớp AA (overlay) của skill generic [`project-issue`](../kit/project-issue/SKILL.md) (kit dự án mới, tiếng Anh, AA-1103): quy trình chung nằm ở đó; skill này chỉ thêm phần riêng của AA. Đổi quy tắc chung thì sửa skill generic trước.

Bản quy tắc chuẩn tiếng Anh: `docs/guides/working-rules/planning-and-issues.md`. Skill này giữ quy trình; sửa quy
tắc thì sửa cả hai trong cùng PR, lệch nhau thì áp bên chặt hơn.

Team: `AA_Ecosys` (key `AA`). Issue (title, description) và comment viết bằng **tiếng Anh**
(`.kiro/steering/language-convention.md`); trao đổi về issue với Nghiệp trong chat thì tiếng Việt.

## Trước khi tạo

1. **Hỏi Nghiệp trước khi tạo issue mới** (steering `session-workflow.md`). Đưa sẵn title + Problem/Scope đề xuất
   bằng lời dễ hiểu để Nghiệp chỉ cần đồng ý; nhiều issue thì gom một lần.
2. **Kiểm trùng:** `list_issues` với `query` là 2–3 từ khoá chính, kể cả Backlog. Có issue gần giống → comment hoặc mở
   rộng scope issue đó, không tạo mới.
3. **Chọn project** — mọi issue gắn đúng 1 project. Danh sách hiện có đọc bằng `list_projects` (team `AA_Ecosys`);
   chia việc theo phạm vi:
   - `CIS Core — Pipeline, LLM & Platform` — backend CIS: A/T pipeline, rerun/wave, review, LLM gateway, judge, Jev, eval, job runner CIS, CI, docs/skill
   - `CIS Portal — Admin & Tenant UI` — UI admin CIS, UI kit, design system
   - `TripPlanner & AA-Booking` — AA-TripPlanner-Web + AA-Booking
   - `Partner CRM — AA-Partner` — app AA-Partner (CRM api + web) và các lane đi kèm, kể cả việc chuyển portal tenant sang AA-Partner
   - `Data Platform — Schema, Ops & Scale` — RDS dùng chung, migration safety, drift, retention, FinOps/cost, bảo mật tài khoản, ops
4. **Ưu tiên:** Urgent = đang hỏng production hoặc mất dữ liệu; High = chặn wave/việc kế tiếp hoặc rủi ro bảo mật;
   Medium = cải tiến có ích; Low = để sau.

## Quota (Linear gói Free, không nâng gói — S245)

Trần 250 issue chưa lưu trữ cho cả workspace; mỗi project giữ dưới ~100 issue chưa lưu trữ (gần ngưỡng → báo Nghiệp).
UI không có nút Archive, nên:

1. **1 issue = 1 lát việc giao được** (~1 PR hoặc nhóm PR nhỏ). Việc chi tiết nằm trong plan/checklist local
   (`docs/backlog/tracker/plan.json`, file đợt). Chương trình lớn (CRM, Writing Memory) chỉ vài issue mỗi đợt.
2. **Cuối phiên: export rồi archive** bằng `tools/linear/linear_export.py` (cách dùng + các cờ `--archive`, `--apply`,
   `--only`, `--rescue-trash`, `--rescue-open-archived`: `tools/linear/README.md`). Export vào `docs/linear-export/`,
   commit trong root PR cùng phiên (script chỉ archive issue có file export khớp `updatedAt`); luôn đọc dry run trước `--apply`.
3. **Không xoá issue** để trống chỗ: issue xoá mất hẳn sau 30 ngày cùng comment bằng chứng.
4. **Không gắn issue kế hoạch làm sub-issue của một issue sẽ đóng sớm** — archive cha là archive luôn mọi con đang mở;
   dùng `relatedTo` (bài học trong `skill/aa-lessons/lessons.md`, mục Vận hành).

## Template

```markdown
## Problem
What happens, where, evidence (session S<nnn>, PR, numbers). No "might".

## Scope
1. … (down to file/table/endpoint when known)
Out of scope: …

## Done when
- Checkable on the real environment (curl/query/screenshot), not "code merged".

## Related
AA-xxx (why related) · Jira: <key> when the issue serves a Jira request
```

Title: `[Area] <việc cần làm> — <chi tiết chính>`, ví dụ `[Admin] Apps page — health, version, links`,
`[CRM W3] CRM-16 Agency-line ledger + suppliers`. Không ghi mã Jira trong title.

**Liên kết Jira:** issue làm cho một yêu cầu Jira (PR, KAN, CON) ghi `Jira: <key>` ở mục Related. Chiều ngược lại
không có: comment Jira không bao giờ chứa mã Linear (`aa-jira-update`).

## Spec (AA-1137, tech lead S284)

Spec theo định dạng Kiro, ở repo chủ của việc: `.kiro/specs/AA-<n>-<slug>/` (việc nhiều repo: repo gốc, mỗi task ghi
`repo:`). Mẫu: `templates/spec/` (`feature`, `bugfix`, `quick`); luật định dạng + kiểm: `tools/spec/trace_check.py`.

- **Spec theo rủi ro:** feature spec (`requirements.md` + `design.md` + `tasks.md`) cho issue có migration/schema,
  auth/quyền hoặc nhiều repo; quick spec (`requirements.md` + `tasks.md`) cho issue thường; bugfix spec (`bugfix.md` +
  `tasks.md`) cho lỗi; chore nhỏ không cần spec.
- **Requirement:** EARS, mỗi dòng một mã `R1.1 WHEN … THE SYSTEM SHALL …`, dòng sau `Verify:` là test (đường dẫn)
  hoặc `live: …`. **Task:** `- [ ] T1 … - repo: … - lane: …`, dòng sau `_Requirements: R1.1_`; `[x]` xong,
  `[~] … carried -> AA-<n> (lý do)`, `[-] … dropped: <lý do>`.
- **Duyệt:** tech lead chốt danh sách issue đầu phiên = duyệt requirement (điều phối đặt `status: approved` +
  `approved_at`). Tech lead chỉ duyệt riêng quyết định thiết kế agent đánh `Hard to reverse: yes` (ranh giới, grant,
  xoá dữ liệu, mức ADR) trên trang quyết định tuần (chặn lane thì trang riêng; S310), ghi `Approved: <ngày>, <nơi>` dưới quyết định đó. Task không
  cần duyệt.
- **Linear:** issue giữ Problem + Scope; Done when = danh sách mã R + đường dẫn spec, không chép lại chữ của R. Đổi
  tiêu chí sau khi bắt đầu: `R1.1 (amended S<nnn>: …)`, một dòng Changed trong implementation note, một comment Linear.
- **Vòng đời:** `draft` → `approved` → `in-progress` (lane đầu) → `implemented` (PR cuối merge, mọi task `[x]`/`[~]`/`[-]`)
  → `archived` (cuối phiên, chuyển vào `.kiro/specs/_archive/`). Sau `implemented` spec đóng băng (CI Spec trace báo
  `frozen`); đổi hành vi về sau → spec mới với `supersedes: spec-AA-<n>`.
- Kiểm: `python3 tools/spec/trace_check.py check .kiro/specs/AA-<n>-<slug>`; CI `.github/workflows/spec-trace.yml`
  chỉ chặn PR có issue mang spec.

## Definition of Ready (trước khi giao subagent/lane)

Issue chỉ được giao khi đủ các mục dưới (thêm vào template trên; mẫu đầy đủ + checklist: `docs/templates/definition-of-ready.md`).
Thiếu → bổ sung trước, chưa giao.

- [ ] **Goal** — 1–2 câu kết quả nghiệp vụ.
- [ ] **Path** — fix | small | feature | risky. Path quyết định các bước, lens review và artifact (playbook, Build):
      `fix` ghi test fail sẽ chứng minh bản sửa; `feature`/`risky` có mục Plan trong implementation note; `risky` thêm
      review agent độc lập theo Risk class.
- [ ] **Appetite** — việc này đáng bao nhiêu: 0.25 | 0.5 | 1 | 2 phiên, kèm trần USD nếu có chạy trả phí. Vượt appetite
      → dừng, cắt lại hoặc tách issue; không làm tiếp (circuit breaker).
- [ ] **Scope** ghi repo/schema/file và phần out of scope.
- [ ] **Done when** 3–6 tiêu chí kiểm được trên Dev (không phải "code merged"); issue có spec: mã R + đường dẫn spec.
- [ ] **Verify** — lệnh curl/trang/query/workflow cụ thể chứng minh live. Bước cần ECS exec / DB live là việc của
      agent điều phối (hook chặn subagent); subagent chỉ chuẩn bị runbook/script.
- [ ] **Risk class** — none | auth | migration | IAM/secret | delete | cost | LLM; lớp rủi ro → review độc lập (subagent/lane không viết PR đó) trên PR.
- [ ] **Dependencies** — issue/PR/migration phải xong trước (`blocks`/`blockedBy`).
- [ ] **Docs impact** — CONTEXT.md | ADR | runbook | contract | ERD thiết kế | ID trong catalog `docs/README.md` | none.
- [ ] **Cost** — 0 USD, hoặc ước tính USD/tháng cho resource AWS mới / chạy trả phí (DM-10.7; LLM: subset + `stage=adhoc_<issue>`).

## Cập nhật

- **Trước khi ghi vào issue nào: `get_issue` và kiểm title khớp nội dung.** Từng gọi nhầm số issue 3 lần trong một phiên.
- Phát hiện mới trong lúc làm → comment vào issue (ngày + bằng chứng), không sửa lặng lẽ description.
- Việc phát sinh ngoài scope → issue mới (hỏi Nghiệp) + `relatedTo`, không nhồi vào issue hiện tại.
- Dùng `blocks` / `blockedBy` khi thứ tự là bắt buộc (ví dụ migration phải apply trước code đọc cột mới).
- **In Progress không được đọng:** issue đã đạt Done-when → đóng có bằng chứng; phần còn lại nhỏ → làm xong; bị chặn →
  ghi rõ cái gì chặn và trả về Backlog/Todo nếu không ai làm (`aa-session` bước 3 + `references/working-habits.md` mục 1).

## Đóng

- Commit/PR ghi `Refs AA-xxx` trong thân. Tiêu đề PR không chứa mã issue (kể cả dạng `fix: AA-123 …` — Linear đọc
  thành câu đóng issue). Thân PR chỉ nhắc mã của issue mà PR thật sự làm. CI `pr-title` chạy ở cả 6 repo (AA-1024 G11):
  chặn mã issue trong tiêu đề, mã nằm ngoài dòng `Refs` và từ khoá đóng issue trong thân. Luật đầy đủ: `skill/aa-ship`
  mục kiểm trước merge (nguồn duy nhất, skill này chỉ trỏ tới).
- Linear vẫn có thể tự chuyển Done khi merge/deploy/DB Migrate dù chỉ có `Refs`: sau mỗi merge/apply/deploy của issue
  còn mở, `get_issue` kiểm status và mở lại nếu bị đóng nhầm (bài học trong `lessons.md`, mục Verify và "Done").
- Chỉ chuyển Done khi `aa-ship` (verify live + Đánh Done) pass, kèm comment "Verified live …" có bằng chứng.
- Thiếu bằng chứng → In Review, ghi rõ còn thiếu gì.
