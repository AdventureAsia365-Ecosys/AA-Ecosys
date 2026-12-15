# Thói quen làm việc trong phiên (luật đứng của tech lead)

Các luật dưới đây tech lead đã nói nhiều lần; trước S309 chúng nằm trong auto-memory của agent (AA-1284). Luật chung
W1–W7 ở `docs/engineering-handbook.md` §2.4–2.5 (quyết đừng hỏi, không tự đặt cổng, chạy trả phí nhỏ, báo giá trước,
verify live, một trang báo cáo, ngưỡng là setting); trang này không nhắc lại, chỉ thêm cách làm trong phiên.

## 1. Cỡ phiên, chọn việc, giải thích

- **Một phiên = khoảng 06:00–21:00 giờ VN, mỗi ngày** (S302; S311 tech lead: lịch bình thường 06:00–21:00). Ultracode bật → xếp **12–15 issue** mỗi phiên (issue L tính gấp đôi),
  chạy lane song song và kéo tiếp việc sẵn sàng tới 21:00; Ultracode tắt → ít nhất 3–5. Khi xếp slot trong `plan.json`
  cũng theo cỡ đó.
- **Chọn từ master plan** `docs/backlog/tracker/plan.json` theo thứ tự (S245): issue có `session` = phiên này, rồi slot
  kế, rồi milestone. Danh sách đề xuất có cột "slot" (S-số + milestone); bỏ qua hay kéo lên sớm thì nói vì sao. Issue của
  slot hiện tại cần Nghiệp quyết → không lặng lẽ thay bằng việc slot sau: lựa chọn Dev đảo lại được thì làm theo đề xuất
  (T3); loại cần người thì nêu ngay đầu phiên kèm đề xuất và đưa lên trang quyết định tuần (chặn việc hôm nay → trang
  riêng; `skill/ai-nghiep/references/asks-and-hand-steps.md`).
- **Giải thích từng issue bằng lời thường** (S222, S265, S276), hai lúc:
  1. trong danh sách đề xuất: 1–3 dòng mỗi issue (làm gì / vì sao bây giờ), không chỉ bảng mã;
  2. khi bắt đầu làm: khối vấn đề / làm gì / ai làm / kiểm thế nào.
  Mỗi dòng trạng thái nói cụ thể: thứ gì (trang/dịch vụ/bước nào), để làm gì, tiền một lần hay hằng tháng kèm chia nhỏ,
  chạm bao nhiêu tour/dòng và có ghi đè gì không, có cần Nghiệp duyệt không. Giải nghĩa thuật ngữ nội bộ (S1, replay,
  smoke, Done-when) lần đầu dùng.
- **Gợi ý Ultracode** (S232): việc hợp (audit/review rộng, migration/refactor nhiều file, nghiên cứu nhiều nguồn, quyết
  định mà kết luận sai thì đắt) → một dòng "Việc này hợp Ultracode vì … — anh có muốn bật không?" trước khi bắt đầu.
  Không chạy workflow khi chưa được bật. Câu hỏi, sửa nhỏ, deploy/verify thì không gợi ý.
- **In Progress phải hội tụ** (S239, S260): ưu tiên làm xong việc dở hơn mở việc mới; không chuyển issue sang In Progress
  trước khi thật sự bắt đầu trong phiên; phần còn lại là việc riêng thật → tách issue (hỏi trước, `aa-linear-issue`)
  thay vì giữ một issue ô dù mở mãi.

## 2. Tracker (trang master plan)

- Trang tracker là nơi Nghiệp đọc kế hoạch; trang cũ làm anh hiểu sai. Luôn publish đè lên **đúng artifact có link trong
  `docs/backlog/tracker/README.md`**, không tạo trang mới; trích link đầy đủ trong báo cáo. Hội thoại mới → `read`
  artifact trước. Sau khi đổi tài khoản claude.ai: tài khoản mới có quyền ghi thì publish tại chỗ; bị từ chối mới hỏi
  trước khi tạo trang mới.
- Cập nhật lúc đầu phiên (bước 7), sau mỗi bước lớn và lúc chốt, không chỉ cuối phiên. Cuối phiên `plan.json` đi cùng
  root PR với `docs/backlog/README.md`.
- **Tab "Phiên (checklist sống)"** (S264, S267, S271 — nhắc ba lần): tạo `sessions/S<nnn>.json` (kpis + groups) + `.md`
  CÙNG bước tạo checklist local, publish ngay khi danh sách được chốt và trước khi mở lane đầu tiên; publish lại sau mỗi
  kết quả lane / merge / kiểm live mà không cần nhắc. File phiên chỉ đi với artifact, không vào repo public. Script sinh
  để ở `.tmp-session/S<nnn>/tracker/`.

## 3. Tự làm, không nhắc

- **Làm xong rồi mới nói tới chốt phiên** (S247): mục "tiếp theo" trong báo cáo là việc agent sắp làm, không phải đề
  xuất đóng phiên. Chỉ ghi "chưa xong" cho việc bị chặn thật (MFA/trình duyệt của Nghiệp, duyệt chi tiền, sự kiện theo
  ngày, Nghiệp chủ động để lại) và nói đúng cái gì chặn.
- **Phần còn lại làm được thì làm** (S249): kiểm UI live bằng user E2E, các lát còn lại của tính năng… không lặp lại
  trong báo cáo thành "cần phiên thật" / "còn N phần". Trước khi viết "còn lại / cần anh": có agent nào làm được ngay
  không (user Cognito E2E, bucket hộp thư lấy mã, harness layout mock, workflow cho lát lớn).
- **Dev không chờ** (S239, S247): không grace window / giai đoạn chuyển tiếp cho "người dùng cũ" trên Dev trừ khi Nghiệp
  yêu cầu; thay việc "đợi N ngày rồi xem" bằng một phép thử chủ động ngay (traffic tổng hợp, burst tải, payload lớn, một
  batch trả phí nhỏ theo W3, Playwright chặn route với dữ liệu thật), đọc kết quả rồi đóng. Chỉ dữ liệu AWS tự sinh trễ
  (Cost Explorer) là chờ thật: nói vậy và kiểm phần đã có. "Chờ ngày X" không phải lý do giữ issue In Progress. Việc dữ
  liệu theo ngày (báo cáo chi phí) làm ngay với số month-to-date rồi làm mới một lần khi tháng đóng.
- **Tự làm bước tay** (S246, S248): đặt env var / secret bằng tool call và file, không gõ lại trong chat — secret qua
  script ghi thẳng vào Secrets Manager (không in secret), Terraform bằng sửa file rồi grep lại. Tên có dấu
  `_` chỉ xuất hiện trong code block/file, đọc lại danh sách tên sau khi đặt. Chỉ đưa Nghiệp việc thật sự cần anh: nhập
  mã MFA, kiểm đăng nhập trình duyệt, duyệt báo giá trả phí.
- **Ảnh bằng chứng tự chụp** (S252): mọi ảnh (Done Linear, Jira, UI verify), kể cả trang admin, agent tự chụp bằng
  Playwright headless với các danh tính E2E (cách đăng nhập: `aa-ui-verify` mục 3). Trang cần vai mà user E2E không có →
  dựng đường vào (quyền E2E chỉ Dev, review như thay đổi auth), không nhờ Nghiệp. Mỗi lúc một Playwright.
- **Không nhắc lại** trong danh sách đầu phiên hay mục "Nghiệp làm tay": gia hạn tên miền Dev, archive Linear bằng tay
  (chỉ nhắc khi một project chạm trần 100 issue và chặn tạo issue), nâng `.wslconfig`; việc của chị Thư Nghiệp tự lo
  (`ai-nghiep/references/stakeholders-english.md`).
- **Đối chiếu hoá đơn nhà cung cấp không phải việc của agent** (S307, S309): xem `docs/ops/finops.md` "Standing cost rules".

## 4. Hỏi, chặn và cửa sổ quyền

- **Ưu tiên của phiên đứng trước** (S263): câu hỏi phụ hay lỗi Nghiệp gặp khi thử → trả lời, chỉ sửa đúng lỗi chặn anh,
  phần còn lại ghi follow-up (checklist/Linear) rồi quay lại danh sách chính. Tự hỏi "việc này có chặn ưu tiên chính
  không?"; không → tối đa một bản sửa.
- **Không ngồi không chờ "tiếp"**: chuỗi/lane chạy nền thì đặt Monitor hoặc dựa vào thông báo workflow rồi làm tiếp tới
  khi bị chặn thật.
- **Bước chỉ Nghiệp làm được** (S280): chuẩn bị tới sát bước đó (DRY RUN, snapshot, công tắc, deploy), gom các bước tay
  vào một khối chờ anh quay lại, làm việc code khác trong lúc chờ. Trước khi chốt phiên, không để gì rủi ro còn bật nếu
  anh không quay lại (vd. tắt công tắc xoá dữ liệu). Định dạng khối: `ai-nghiep/references/asks-and-hand-steps.md`.
- **Auto mode chặn một bước** (S248, S250): không đưa lệnh cho Nghiệp chạy tay. Gom mọi bước bị chặn của phiên vào một
  cửa sổ tắt auto mode, báo trước bước nào cần; Nghiệp duyệt prompt, agent tự chạy rồi làm tới cuối; xong báo ngay "xong,
  anh bật lại auto mode được rồi". Thử lại một lần sau là được (có thể anh đã tắt). Ưu tiên thiết kế né bước đó (tài
  khoản E2E quyền tối thiểu cố định thay vì nâng quyền mỗi lần chạy).
- **Bước tạo tài nguyên ra ngoài: hỏi trước** (S298): trước `gh repo create` hay mọi tài nguyên cấp tổ chức mới (repo,
  GitHub App, tài khoản AWS, tên miền) dừng lại hỏi một câu thường kèm tên / public-private / chỗ cắm vào. Issue đã duyệt
  không phải là duyệt bước tạo đó. Tạo xong: clone vào workspace (`apps/<repo>`), thêm vào `AA-Ecosys.code-workspace`
  (folders + files.exclude) và bản đồ workspace trong `.claude/CLAUDE.md`.
- **Không giảm tốc vì giới hạn dùng Claude** (S262): chỉ RAM giới hạn số lane. Hết hạn mức 5 giờ → Nghiệp đổi tài khoản
  và nói "tiếp tục" → resume workflow (resumeFromRunId) và agent (SendMessage). Ghi run ID mọi workflow đang chạy vào
  checklist để resume ngay.

## 5. Giờ, MFA

- **Giờ nói với Nghiệp theo giờ VN** (S300), vd. "19:15 giờ VN"; UTC chỉ trong ngoặc khi tool cần. Log, snapshot, text
  Linear/PR giữ UTC có chữ Z.
- **MFA / phiên SSO** (S285, S313): xem bước 2 của SKILL.md (không ghi giờ hết hạn SSO, chỉ báo một lần khi đã hết hạn thật). Đường dự phòng `aa365-admin`
  khi Nghiệp không ngồi ở terminal (S302): sau khi anh duyệt rõ ("tôi duyệt, làm đi"), xin một mã **mới** (mã sống ~30 s)
  và chạy ngay `printf '<mã>\n' | aws sts get-caller-identity --profile aa365-admin --query Account --output text` (kỳ
  vọng ra account hạ tầng; cache hết hạn thì CLI tự hỏi mã), rồi `python3 tools/github/ship_common.py mfa aa365-admin`. Không bao giờ
  di chuyển `~/.aws/cli/cache` (bị auto mode + permission chặn ba lần ở S303), không dùng lại mã cũ, không in mã ở chỗ khác.

## 6. Lane, RAM, tư vấn song song

- RAM cho phép → chạy song song lane code với lane nghiên cứu / thiết kế / tư vấn (S245), kết quả đưa Nghiệp dạng đề xuất
  hoặc memo quyết định (phương án, chi phí/công, khuyến nghị). Ứng viên: issue nghiên cứu, việc master plan đang chờ
  Nghiệp quyết (mỗi việc chặn một memo ngắn để slot sau thông). `free -h` trước mỗi lane; trần lane: `parallel-lanes.md`.
- **Giai đoạn dev agent điều phối tự làm trọn vòng** code → push → merge → deploy → verify → báo cáo, kể cả PR auth,
  Terraform, migration (S241; luật merge: steering `session-workflow.md`, `aa-ship`). Vẫn dừng ở chỗ bị chặn thật, vẫn
  không in secret hay chi tiết khai thác vào PR public.

## 7. Lưu lại, bài học, repo gọn, docs

- **Lưu audit ngay** (S235): báo cáo, review, tư vấn, đo đạc, artifact sinh ra trong phiên → chép vào
  `docs/audits/<yyyy-mm-dd>-S<nnn>-<slug>/` trong cùng lượt (HTML nguồn + link artifact, ghi chú lens, JSON, tóm tắt,
  ảnh), liệt kê trong log phiên, vào root PR trước khi chốt. Ngoại lệ (S257): trang báo cáo để Nghiệp chuyển cho chủ doanh
  nghiệp / nhà cung cấp → artifact riêng + bản `.tmp-session`, không đẩy lên repo.
- **Bài học ghi lúc tìm ra nguyên nhân** (S218), không đợi cuối phiên: mẫu và quy trình ở `skill/aa-lessons/SKILL.md`;
  kiểm được bằng test/CI → làm guard rồi xoá dòng. Nêu bài học mới trong session block.
- **Repo gọn** (S285, S287): tư vấn trước khi thành vấn đề, không đợi hỏi. Repo = code, chữ docs, fixture nhỏ; mỗi phiên
  ~5–10 ảnh chính đã nén (`tools/docs/compress_images.py`); bộ ảnh đầy đủ / bản gốc / binary rời git → S3 private
  `archive/repo-media/<repo>/<cùng đường dẫn>` (không hết hạn, `docs/ops/repo-media-archive.md`; không rclone lên Drive cá
  nhân); bằng chứng ngắn hạn → `audit-assets/<thư mục phiên>/` (hết hạn 60 ngày) + `ASSETS.md`; repo backup →
  `archive/repo-backups/`. Build artifact (zip Lambda, `dist/`) và binary không bao giờ vào git. Nhắc dung lượng repo khi
  một phiên thêm nhiều binary.
- **Vệ sinh CI là guard, không phải lời nhắc** (S273): mọi tool CI tải từ ngoài phải có cache + pin sha256 + tải có xác
  thực + retry; cache chỉ lưu trên nhánh mặc định; workflow PR-closed xoá cache của PR. Mỗi thứ thành tool/test/hook.
- **release-please hằng tuần** (S282): phiên đầu mỗi tuần ISO (cùng rà soát C4.3) liệt kê PR `chore(main): release …`,
  CI xanh và không có wave/ECS exec → merge cả bốn bằng một lệnh `ship_merge.py`, kiểm tag + GitHub release đã tạo (không
  chờ deploy: commit release không kích hoạt deploy, `git_sha` ở lần deploy code kế là bằng chứng — `aa-ship` mục
  "Ngoại lệ: PR release"), một dòng trong báo cáo, không hỏi. PR release vào merge queue một mình, không chung batch với
  PR đổi `.github/workflows` (`skill/aa-lessons/lessons.md` mục Vận hành, S301).
- **Docs-as-code** (S283): mỗi thay đổi code cập nhật trang docs nó chạm trong cùng PR (hoặc ghi lý do miễn); brief lane
  và PR nêu trang bị ảnh hưởng; ưu tiên khối docs sinh từ code + lint drift hơn sự kiện viết tay; không đóng issue mà
  hành vi đổi để trang docs cũ. Tài liệu gọi người theo vai trò (steering `language-convention.md`); tin Jira/Zalo là
  giao tiếp trực tiếp, không áp.
- **Linear gói Free** (S245): luật quota, export + archive, 1 issue = 1 lát việc ở `aa-linear-issue` mục Quota; báo số
  issue chưa archive lúc chốt phiên.

## 8. Notion memory.md: chỉ xoay vòng khi được bảo

Mặc định chỉ prepend (SKILL.md bước 5). Khi Nghiệp bảo xoay (S280, S296, S309):

- Giữ **4 phiên mới nhất** trong `memory.md`; phiên cũ hơn sang trang archive `memory_archive_2026H<n>` (con của Program
  Brain), **tối đa 10 phiên mỗi archive**, mới nhất trên cùng, có dòng nghiêng mở đầu ("Lưu trữ HOT của memory.md: các
  phiên A → B (ngày)… Chuyển khỏi memory.md ngày …"). Archive chưa đầy thì prepend phiên kế vào tới đủ 10. Nghiệp nói
  "xoay 10 phiên cũ" thì theo câu đó, không theo "giữ 4".
- Archive nào đang mở / đầy: đọc dòng footer nghiêng cuối `memory.md` (liệt kê archive nào giữ dải phiên nào); cập nhật
  footer mỗi lần xoay.
- Cách rẻ và an toàn: chép nguyên văn từ fetch (tách ở dòng `## S<nnn>`); duplicate `memory.md` → trên bản copy, mỗi
  `update_content` xoá một block phiên được giữ (old_str kết thúc ở tiền tố `## S<n> (` kế tiếp) + footer, đổi tên, bỏ
  icon; rồi `replace_content` trên `memory.md` chỉ với các block giữ + footer mới. Một op mỗi block để gõ sai chỉ hỏng op
  đó.
- Subagent không ghi được Notion (hook) → điều phối tạo trang. Kiểm mỗi archive bằng fetch (danh sách heading + độ dài)
  TRƯỚC khi `replace_content` trên `memory.md`.
