---
name: aa-lessons
description: Sổ bài học (lesson log) của AA_Ecosys — ghi ngay một nguyên tắc khi tìm ra nguyên nhân gốc của lỗi do làm/code sai cách hoặc giả định sai, và đọc các bài học của vùng code trước khi sửa để không lặp lại lỗi cũ. Dùng khi Nghiệp nói "lỗi", "sai cách", "lại bị", "note lại bài học", khi review phát hiện lỗi pattern, khi tiền đề của một issue hoá ra sai, và trước khi sửa pipeline/gate/validator, job runner, migration/RLS, Terraform/ECS exec, trang list FE hoặc Playwright.
---

# aa-lessons

> Lớp AA (overlay) của skill generic [`project-lessons`](../kit/project-lessons/SKILL.md) (kit dự án mới, tiếng Anh, AA-1103): quy trình chung nằm ở đó; skill này chỉ thêm phần riêng của AA. Đổi quy tắc chung thì sửa skill generic trước.

Log: [`lessons.md`](lessons.md), chia theo mục; mỗi dòng mang thẻ vùng `[area:…]` (mục 3). Mỗi dòng là **một nguyên
tắc**, không phải nhật ký sự cố. Bài học đã có guard: [`guards.md`](guards.md); bài học một sự cố đã cũ:
[`archive/`](archive/2026H2.md) (mục 7). Mục tiêu sổ ≤ 300 dòng (AA-1425); sau triage đầu tiên còn 397, giảm tiếp
bằng cách biến dòng thành guard, không bằng cách lưu trữ bài học mới.

| Mục trong `lessons.md` | Đọc trước khi |
|---|---|
| Cách làm việc / Thái độ làm việc | lập kế hoạch, chạy nhiều lane/subagent song song, báo cáo cho Nghiệp |
| Verify và "Done" | báo xong, viết test, chuyển Done, soạn khẳng định cho Jira |
| Vận hành | merge/deploy, Terraform, ECS exec, Vercel, IAM/secret, Linear/GitHub tooling |
| Pipeline và chất lượng | sửa writer/judge/gate/validator, A/B, wave |
| Job runner | sửa `shared.job` / worker / cap / job có vòng lặp LLM |
| Dữ liệu | viết migration, RLS/role, view, script xoá/restore |
| Frontend | sửa trang admin/portal/CRM web, smoke Playwright |

## 1. Trước khi làm — đọc

- Trước khi sửa một vùng, đọc các dòng của vùng đó, không đọc cả sổ:
  `python3 tools/lessons/for_area.py --paths <đường dẫn sắp sửa…>` (hoặc `--repo cis --paths <đường dẫn trong repo>`,
  `--areas ship,ecs`); tool in các dòng có thẻ vùng khớp, có trần (`--max`, `--max-chars`). Context pack của lane
  (AA-1425 A) dùng chính tool này.
- Đầu phiên (`aa-session`): lướt các mục liên quan tới issue đã chốt, và file bài học chờ của phiên trước
  (`.tmp-session/S<nnn-1>-lessons-pending.md`) nếu còn.
- Bài học mâu thuẫn với yêu cầu đang làm → nêu với Nghiệp trước, không lặng lẽ bỏ qua.

## 2. Khi nào ghi — ghi ngay

Ghi **ngay lúc tìm ra nguyên nhân gốc**, không đợi cuối phiên. Ghi khi lỗi đến từ:

- làm sai cách hoặc dùng pattern sai (code chạy được nhưng sai thiết kế);
- giả định sai: tiền đề trong issue, trí nhớ, tên bảng/cột, "chắc là do…";
- một bước verify bị bỏ qua mà lẽ ra đã bắt được lỗi;
- thay đổi này phá một quyết định cũ mà không ai đối chiếu.

Không ghi: lỗi gõ đơn thuần, điều đã có guard (test/CI) bắt được, hay nhật ký phiên (thuộc log `docs/sessions/`).

Trong phiên, ghi vào `.tmp-session/S<nnn>-lessons-pending.md` (cùng mẫu dòng); cuối phiên mới chuyển vào
`lessons.md` (mục 5) — tránh nhiều lane cùng sửa một file. Subagent không sửa `lessons.md`: nêu bài học trong kết quả
trả về để điều phối ghi.

## 3. Ghi thế nào

Một dòng, đúng mục, theo mẫu (trường `Guard:` BẮT BUỘC, AA-1024):

```
- [area:<thẻ>[,<thẻ>]] **<Nguyên tắc, mệnh lệnh ngắn>** — <triệu chứng → nguyên nhân gốc> (S<nnn>, AA-xxx). Guard: <loại> <đích>.
```

Thẻ vùng (BẮT BUỘC, 1–3 thẻ; danh sách này khớp `AREAS` của `tools/lessons/for_area.py`, test
`tools/lessons/test_for_area.py` kiểm hai bên giống nhau và mọi dòng có thẻ hợp lệ):

| Thẻ | Vùng |
|---|---|
| `process` | cách lane, điều phối và tech lead làm việc: brief, kế hoạch, báo cáo, bước tay |
| `test` | viết/chạy test, verify trước khi báo xong, test bấp bênh / phụ thuộc thời gian |
| `ship` | PR, merge queue, tool ship, thứ tự deploy, luật Done |
| `ci` | workflow GitHub Actions, pre-push, gitleaks, required check, runner |
| `ecs` | script ECS exec (ecsx), DB Migrate run-script, đọc dữ liệu live trên Dev |
| `db` | migration, role/RLS, SQL/asyncpg, owner schema, integration test trên Postgres |
| `jobs` | bảng job và worker (`shared.job`, `booking.job`, `crm.job`) |
| `infra` | Terraform, tài khoản và dịch vụ AWS, IAM, secret, chi phí |
| `llm` | LLM gateway, writer, judge, gate, panel, A/B, chất lượng pipeline |
| `frontend` | trang admin / portal / CRM web, UI kit, Vercel |
| `uat` | kiểm live bằng Playwright, danh tính E2E, video UAT, `tools/uat` |
| `docs` | trang docs, implementation notes, Jira, Linear, bản ghi phiên |
| `shell` | máy local: zsh, WSL, RAM, MFA và profile AWS, git worktree |
| `ops` | vận hành không thuộc vùng hẹp nào ở trên |
| `cis-api` | backend AA-CIS-App (api FastAPI, worker) |
| `booking` | AA-Booking |
| `partner` | AA-Partner (CRM api + web, tenant portal) |
| `tripplanner` | AA-TripPlanner-Web |

Thẻ vùng là một hoặc hai thẻ chức năng, cộng một thẻ app khi bài học chỉ đúng cho app đó. Đường dẫn nào ra thẻ nào:
`PATH_RULES` của `for_area.py` (`--list-areas`).

`Guard:` nói cái gì chặn lỗi lần sau (tech lead S271: "viết bài học không cải thiện được gì, lỗi vẫn lặp"):

| Dạng | Khi nào |
|---|---|
| `Guard: test\|hook\|tool\|ci\|lane <đường dẫn>` | đã có máy chặn: test, hook (`aa_shell_guard:<RULE>` cho rule của `.claude/hooks/aa_shell_guard.py`), tool, CI check, luật trong `tools/workflows/lane.js`; đường dẫn phải tồn tại |
| `Guard: pending GRD-<n>` (hoặc `AA-<n>`) | guard chưa làm: `GRD-<n>` phải là một dòng của bảng "Guards to build (GRD)" trong `docs/backlog/README.md`; `AA-<n>` chỉ hợp lệ khi issue còn MỞ (có trong `issues` của `docs/backlog/tracker/plan.json`; chỉ nhắc tên trong backlog không tính, S310) |
| `Guard: none: judgement\|external\|one-off <vì sao>` | không có máy chặn được (phán đoán, sự cố bên ngoài, chỉ một lần); lý do 3+ chữ |

- `tools/docs/check_lessons.py` (Docs lint) đỏ khi một dòng MỚI hoặc SỬA thiếu thẻ vùng hợp lệ, thiếu `Guard:`, đích không tồn tại, mã pending
  không phải dòng GRD của bảng hay issue đã đóng / không có, hoặc dòng nhắc 2+ phiên mà ghi `none: one-off`. File chờ:
  `--pending .tmp-session/S<nnn>-lessons-pending.md`. Dòng cũ không bị lint chặn, nhưng `--sweep` liệt kê mọi dòng (cũ
  lẫn mới) có mã pending đã đóng / không có: issue đóng thì trỏ dòng sang guard đã có hoặc thêm một dòng GRD.
- **Lặp lại → guard, không gộp dòng** (S271): trùng ý với dòng đã có và lỗi kiểm được bằng máy → làm guard ngay trong
  phiên (hoặc `pending GRD-<n>` xếp vào phiên kế), không chỉ thêm bằng chứng vào dòng cũ. Chỉ dòng `none:` mới gộp.
- Nguyên tắc chung cho mọi vùng → mục "Cách làm việc".
- Ghi bằng tiếng Việt (log nội bộ), tên code/bảng/lệnh giữ nguyên; `Guard:` giữ từ khoá tiếng Anh. Không ghi secret,
  account ID mới hay giá trị token.
- Đích của `Guard:` là thứ còn tồn tại trong repo, không phải helper trong `.tmp-session/` (bị dọn). "Bắt bằng: …" cũ
  chỉ còn là gợi ý cách phát hiện, không thay `Guard:`.

## 4. Biến bài học thành guard

**Luật của tech lead (S313, 15/12/2026):** bài học nào máy bắt được (rule, CI check, hook, lint, test, tool từ chối)
thì PHẢI thành guard đó, ở đúng repo xảy ra lỗi (repo gốc hay repo app), ngay trong phiên tìm ra nó. Để nguyên văn xuôi
thì không ai làm theo mà mỗi lane vẫn tốn token đọc. `lessons.md` chỉ giữ nguyên tắc cần người phán đoán, không máy nào
kiểm được. Dòng mới vào sổ phải kèm guard đã làm, hoặc `Guard: none: <lý do cụ thể vì sao máy không bắt được>`;
`Bắt bằng: (đề xuất)` là nợ có hạn (một GRD-n hoặc lát việc của issue đang mở), không phải chỗ đỗ lâu dài.

1. Có thể viết unit test, CI check, lint rule, hook hoặc assert → **làm luôn** trong PR đang sửa lỗi; ngoài scope của
   PR đó → làm trong một PR riêng cùng phiên (lane guard của repo đó), không để thành văn xuôi.
2. Cần thay đổi lớn hơn một phiên (công cụ mới, đổi kiến trúc) → hàng GRD-n trong `docs/backlog/README.md` hoặc lát việc
   của issue đang mở; issue mới thì hỏi tech lead trước khi tạo (`aa-linear-issue`).
3. Guard đã merge và chặn được **cả lớp lỗi** (không chỉ đúng một ca) → chuyển dòng sang [`guards.md`](guards.md)
   (cùng mục, kèm đường dẫn guard) trong cùng PR, ghi tên guard trong commit message. Guard chỉ ghim một ca → giữ dòng,
   ghi guard đó ở `Guard:`. `python3 tools/docs/check_lessons.py --sweep` liệt kê các dòng có guard để rà, và các dòng
   `pending` trỏ issue đã đóng / GRD không còn trong bảng.
4. Luật shell / quy trình (pkill, zsh, export, merge tuần tự, RAM, lane): thêm rule vào `.claude/hooks/aa_shell_guard.py`
   (một bảng rule, mỗi rule có test chặn + test gần-đúng-vẫn-cho-qua, chạy trong root CI), không viết thêm dòng văn xuôi.

## 5. Cuối phiên

Trong `aa-session` kết thúc phiên (bước "Bài học"): `python3 tools/docs/check_lessons.py --pending
.tmp-session/S<nnn>-lessons-pending.md` xanh, rồi chuyển vào `lessons.md` (đúng mục, thêm thẻ vùng; dòng lặp lại một dòng cũ → guard
hoặc `pending GRD-<n>`, xem mục 3), rà lại các lỗi đã gặp trong phiên còn thiếu dòng, rồi nêu trong session block:
"bài học: X mới, Y thành guard, Z chuyển sang guards.md". Sổ vượt ~300 dòng → triage theo mục 7. Subagent trả bài học dạng `{principle, guard_kind,
guard_target_or_reason}` (`tools/workflows/lane.js`) để điều phối ghi thẳng.

## 6. Nơi sửa và phát hành

`skill/` ở repo gốc là nguồn duy nhất. Sửa xong → PR repo gốc (điều phối merge sau khi Docs lint xanh, luật root PR
trong `aa-ship`), rồi đóng gói lại `tools/skills/package_skills.sh aa-lessons` → Nghiệp upload `skill/dist/aa-lessons.zip`
lên tài khoản claude.ai đang dùng (Settings → Capabilities → Skills, thay bản cùng tên). Kiro đọc trực tiếp từ repo.

## 7. Giữ sổ gọn: guard hoặc lưu trữ (AA-1425)

Sổ chỉ giữ bài học còn phải ĐỌC; mục tiêu ~300 dòng. Khi triage (cuối phiên hoặc khi sổ vượt trần):

1. Dòng có máy chặn đã tồn tại (test / CI / hook / lint / tool / luật `lane.js`, kiểm bằng grep hoặc chạy thử) → chuyển
   sang [`guards.md`](guards.md) (cùng mục, kèm đường dẫn guard), xoá khỏi `lessons.md`.
2. Dòng mà một mẫu hook rẻ hoặc một unit test bắt được → làm guard (hook: `.claude/hooks/aa_shell_guard.py` cho mọi phiên,
   `.claude/hooks/subagent-guardrails.d/*.txt` chỉ cho subagent), rồi như bước 1; chưa làm được → giữ dòng với
   `Bắt bằng: (đề xuất) …` và `Guard: pending GRD-<n>`.
3. Dòng còn lại mang thẻ vùng (mục 3).
4. Chuyển sang `archive/<năm>H<1|2>.md` (cùng mục, cuối dòng ghi lý do) CHỈ hai loại: dòng một sự cố (một lần, hay về
   code / công cụ đã gỡ) có phiên mới nhất cũ hơn 60 ngày, và dòng trùng ý một dòng còn giữ. Bài học trong 60 ngày ở lại
   (kể cả hành vi nền tảng / nhà cung cấp, `Guard: none: one-off`) dù sổ vượt ~300: báo số thật so với mục tiêu; nới
   luật lưu trữ cần tech lead duyệt. Lane không đọc archive; gặp lại đúng lỗi lần hai → đưa dòng về `lessons.md` kèm
   guard (mục 3, "lặp lại → guard").

Triage đầu tiên: AA-1425 (S313, 15/12/2026), 656 → 397 dòng (202 sang `guards.md`, 62 sang archive). Đợt hai cùng ngày
phân loại từng dòng (một agent phân loại, một agent phản biện): 128 bài học thành guard mới ở 6 repo, 82 đã có guard,
1 lỗi thời → 186 dòng. Còn lại: 127 dòng cần người phán đoán, số còn lại chờ guard lớn hơn (`GRD-<n>`, có slot).