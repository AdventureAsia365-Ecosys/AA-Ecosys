---
name: aa-jira-update
description: Soạn và đăng cập nhật trên Jira của Adventure Asia cho chị Thư (các project PR, KAN, CON; epic theo app PR-22…PR-27, báo cáo tuần PR-20) — luôn nháp trước, chờ Nghiệp duyệt rồi mới đăng; tiếng Việt, bảng số liệu, ảnh nhúng; cập nhật tính năng mỗi phiên + một báo cáo tuần, chỉ báo cáo tuần mention @thule (mention node); câu hỏi cho chủ doanh nghiệp không qua Jira mà vào agenda chủ doanh nghiệp. Dùng khi cần trả lời hoặc báo tiến độ trên Jira, soạn báo cáo tuần, đọc yêu cầu mới từ Jira, hoặc đổi trạng thái issue Jira.
---

# aa-jira-update

> Lớp AA (overlay) của skill generic [`project-business-update`](../kit/project-business-update/SKILL.md) (kit dự án mới, tiếng Anh, AA-1103): quy trình chung nằm ở đó; skill này chỉ thêm phần riêng của AA. Đổi quy tắc chung thì sửa skill generic trước.

Bản quy tắc chuẩn tiếng Anh: `docs/guides/working-rules/stakeholder-communication.md`. Skill này giữ quy trình; sửa
quy tắc thì sửa cả hai trong cùng PR, lệch nhau thì áp bên chặt hơn.

Người đọc là phía nghiệp vụ, ngoài nhóm kỹ thuật. Một comment sai đi thẳng tới người ra quyết định, nên đây là chỗ cổng
duyệt luôn bắt buộc.

**Nhịp (tech lead S310, 10/12/2026):** Jira cập nhật **mỗi ngày** (mỗi phiên, nháp → duyệt → đăng như luật dưới)
**cộng một báo cáo tuần** PR-20 cho chủ doanh nghiệp (thứ Sáu, `aa-session` Kết thúc phiên bước 4a). **Chỉ báo cáo tuần
@mention chị Thư**; comment theo phiên không mention. Câu hỏi cho chủ doanh nghiệp không lên Jira: vào danh sách chờ →
agenda chủ doanh nghiệp tech lead mang vào buổi gặp tuần (`ai-nghiep/references/asks-and-hand-steps.md`).

## Luật

1. **Không bao giờ đăng thẳng.** Soạn nháp → đưa Nghiệp xem nguyên văn → chỉ đăng khi Nghiệp nói đăng. Áp dụng cho
   comment, sửa comment, đổi trạng thái. Câu kiểu "chưa vội đăng, làm xong rồi đăng luôn" nghĩa là *chờ làm xong*,
   không phải bỏ bước duyệt (PR-11 từng bị đăng trước khi duyệt).
2. **Không tự tạo issue Jira, không tự đổi trạng thái** khi báo tiến độ (steering `session-workflow.md`). Yêu cầu mới
   đặt dưới đúng epic app chỉ khi Nghiệp bảo.
3. **Chỉ báo khi việc đã ship.** Không comment kiểu "đã ghi nhận, sẽ làm". Nghiên cứu, tư vấn, hướng dự tính chưa
   làm (vd. bản tư vấn mobile app) KHÔNG lên Jira tới khi có thứ đã build và ship (S305); link yêu cầu do chính chị Thư
   đăng thì giữ nguyên. Mỗi câu "chạy được" chỉ cho đúng kênh đã thử thật trọn vòng, có ảnh (curl 200 không đủ cho câu
   hướng người dùng); kênh chưa thử ghi "đã có trong hệ thống, chưa thử thật vì …". Câu gộp ("WordPress và Facebook")
   tách theo kênh (S237: Facebook chưa từng thử mà comment ghi đã chạy). Trước nháp: liệt kê từng câu → bằng chứng (đường
   dẫn ảnh / lệnh kiểm), gửi ảnh cho Nghiệp cùng nháp (bài học `skill/aa-lessons/lessons.md` mục Verify và "Done").
4. **Tiếng Việt**, câu ngắn, đứng tên Nghiệp (không nhắc tên agent), không thuật ngữ nội bộ: không tên bảng, tên hàm,
   mã Linear (`AA-xxx`) hay mã quyết định nội bộ. Comment theo phiên mở "Dạ chị," (báo cáo tuần mở "@thule Dạ chị,")
   rồi gạch đầu dòng tính năng đã làm và chỗ xem; không "như đã hứa", không rải "ạ" (S238). **Không đặt câu hỏi cho chị
   Thư trên Jira** (S270, S310): số giá/biên lợi nhuận và lựa chọn còn mở giữ theo mặc định hệ thống, câu hỏi thật vào
   agenda chủ doanh nghiệp; bỏ luôn ảnh chỉ có nghĩa khi đi kèm câu hỏi.
5. **Chỉ báo cáo tuần tag chị Thư** (S310), và chỉ tag chị, trừ khi Nghiệp chỉ định thêm người — kể cả khi nội dung có
   nhắc tên người khác. Comment theo phiên không tag ai.
6. Số liệu đều phải lấy từ query/endpoint/snapshot trong phiên này, ghi ngày (và giờ) lấy số.
7. Không đưa vào: chi phí nội bộ chi tiết hay lỗi đã tự xử lý xong, trừ khi Nghiệp muốn.
8. Việc pháp lý/kinh doanh/chính sách: trước hết xem có thay đổi hệ thống nào bỏ được câu hỏi không; chỉ câu hỏi thật sự
   của chủ doanh nghiệp (giá, phí, hợp đồng, luật sư) mới đưa chị Thư, **qua agenda chủ doanh nghiệp** (S310, không qua
   Jira), dạng đề xuất nhẹ nhàng có phương án + khuyến nghị + giá trị mặc định hệ thống dùng tạm, không hạn chót gây áp
   lực. Trang/bảng hỏi cho chị Thư viết như form khảo sát trung tính (cách viết:
   `skill/ai-nghiep/references/stakeholders-english.md`).
9. **Không báo quyết định kỹ thuật / hạ tầng** (S258, "bỏ PR27 đây là việc kỹ thuật tôi quyết"): mô hình tài khoản AWS,
   Terraform, pipeline migration, thiết kế report engine, kiến trúc LLM gateway là việc tech lead quyết. Việc chỉ kỹ thuật
   thì bỏ khỏi lượt Jira; chỉ nhắc khi nó đổi một kết quả sản phẩm chủ doanh nghiệp thấy được.
10. **Mỗi mục Jira có một issue Linear** mang dòng `Jira: <key>` (mẫu issue của `aa-linear-issue`); liên kết chỉ một
    chiều Linear → Jira, không bao giờ ghi mã Linear lên Jira.

## Cấu trúc Jira (site `adventure-asia.atlassian.net`)

- Project: **PR** (Plans & Reports), **KAN**, **CON**.
- PR có một epic cho mỗi app: PR-22 CIS nội dung & pipeline (kể cả chi phí và dữ liệu DataForSEO), PR-23 Portal tenant,
  PR-24 TripPlanner, PR-25 Booking, PR-26 CRM cho đại lý, PR-27 Nền tảng (chỉ tính năng người dùng thấy: đăng nhập, bảo
  mật), PR-13 Jev. Tính năng là story con của epic tương ứng; comment vào story/epic khi tính năng ship.
- **Tiến độ luôn đăng lên epic PR đúng app, không lên KAN/CON** (S275), kể cả khi ticket KAN/CON là nơi chủ đề được nêu
  đầu tiên (vd. KAN-90 DataForSEO là chỗ sai): KAN/CON là bảng nội dung + marketing của nhóm AA. Không epic PR nào khớp →
  hỏi Nghiệp trước khi dùng KAN/CON.
- **Nháp tự sinh gắn epic theo app** (`tools/session/jira_drafts.py`, AA-1419 S317): app lấy từ project Linear của kết
  quả (`record.py add --project`), không có thì từ repo của PR; `--jira` chỉ ghi đè bằng story tính năng hoặc chủ đề
  (CON-44 ảnh theo SKU của CIS). `--jira` trỏ epic app khác → mục "Cảnh báo epic" trong nháp, kết quả về epic app của
  nó; đọc mục đó trước khi đưa duyệt.
- **Báo cáo nền tảng hằng tuần** (từ S245): mỗi **tuần lịch** một story dưới epic PR-20 (không phải mỗi phiên; S253
  Nghiệp từ chối bản kỳ 3 soạn sau kỳ 2 một ngày: "1 tuần mới báo cáo kỳ"), soạn **thứ Sáu** (S310; không có phiên thứ
  Sáu thì phiên cuối tuần), chia mục theo app, link tới các story tính năng vừa cập nhật; lúc báo cáo cập nhật luôn đoạn
  roadmap của mỗi epic. Đây là **chỗ duy nhất @mention chị Thư**. Comment theo story tính năng vẫn đăng mỗi phiên khi có
  tính năng ship (không mention).
  - **Chỉ việc đã làm và việc sắp làm (tech lead chốt S307):** không ba dòng go-live / M-PILOT / ngày dự kiến (khi chủ
    DN báo ngày thì mới tính), không bảng "Việc chờ người" của chủ DN (ghi nội bộ, không gửi Jira), không việc của tech
    lead, không mục rủi ro hay "chưa thử". `plan_sync.py --weekly-report` vẫn in khối đó cho nội bộ; KHÔNG dán lên Jira.
  - Comment theo app (PR-22…PR-33) cũng vậy: việc chưa làm không nhắc, nó đã nằm trong kế hoạch tuần.
- **Một tính năng (hoặc nhóm tính năng) của một app = một issue PR có điểm xong (tech lead chốt S309):** không kéo dài
  comment trên epic.
  - Mỗi issue **tối đa 3–4 comment cập nhật**: (1) đã có gì để xem, (2) thay đổi lớn nếu có, (3) xong: chỗ xem + ảnh.
    Đủ điều kiện → đề xuất chuyển **Done** trong cùng lượt nháp (vẫn qua Nghiệp duyệt, luật 1–2).
  - Tính năng mới của một app → đề xuất một story con dưới epic app (tiêu đề tiếng Việt, một dòng "Xong khi"); chỉ tạo
    khi Nghiệp duyệt danh sách. Epic app không nhận comment tiến độ nữa; epic chỉ có một comment tổng kết khi đóng.
  - Issue sắp vượt 4 comment mà chưa xong → tách phần còn lại thành story mới thay vì comment thêm.
  - Báo cáo tuần (PR-20) giữ nguyên: một story mỗi tuần, một comment.

## Kết nối

- **Đăng (ghi) bằng Jira REST v2 + API token của Nghiệp, KHÔNG qua connector** (Nghiệp chốt S297): connector Atlassian
  luôn gắn nhãn "Claude with …" lên comment. Token: `/home/nghiep/projects/secret_manager/Jira/jira-token` (dòng
  không trống thứ 1 = e-mail, thứ 2 = token; hỏi Nghiệp trước mỗi lần dùng, không in ra). Công cụ:
  `tools/jira/post_comment.py` (dry run mặc định, `--post` để đăng) — `GET /rest/api/2/myself` kiểm token, ảnh `POST /rest/api/2/issue/{key}/attachments`
  (header `X-Atlassian-Token: no-check`), comment `POST /rest/api/2/issue/{key}/comment` dạng wiki: mention
  `[~accountid:<id>]`, danh sách `# `, đậm `*…*`, ảnh `!tên-file.png|width=900!`. 401 → token hết hạn, nhờ Nghiệp tạo
  mới (id.atlassian.com → Security → API tokens). Đọc Jira vẫn dùng connector được.
- Atlassian MCP (claude.ai connector, endpoint v2). Lấy `cloudId` một lần mỗi phiên bằng `getAccessibleAtlassianResources`.
  Connector lỗi 404/"not connected" sau khi đổi tài khoản claude.ai → mở lại phiên, không tự debug (memory
  `mcp-after-account-switch`).
- Mention chị Thư (chỉ trong báo cáo tuần): `contentFormat: html` với
  `<span data-type="mention" data-user-id="70121:5793bdd5-44b1-4623-97d4-43c35d440869">@thule</span>` (markdown
  `@thule` không tạo mention thật). Bảng HTML render tốt trên Jira; bảng markdown trong nháp đổi sang HTML khi đăng.
- **Ảnh kèm comment** — đính thẳng vào Jira, không thay bằng link GitHub:
  1. `executeWrite` `uploadAttachmentToJiraIssue` (issueIdOrKey + `filePath`, mỗi file 1 lần) → trả `uploadCommand`
     (curl tới api.media.atlassian.com, token sống ngắn) + `collection`;
  2. chạy curl, lấy `data.id` (fileId);
  3. `addOrEditJiraIssueComment` với `contentFormat: html`, `inlineFileId: [ids…]`, `inlineFileCollection: [collection]`,
     `inlineFileName: [tên…]` → ảnh nhúng ở cuối comment, đúng thứ tự.

  KHÔNG chạy phase 2 (gọi lại với `fileId` để attach riêng) cho cùng file (bị trùng). Đặt tên file tiếng Việt không dấu,
  và thêm 1 dòng chú thích thứ tự ảnh trong comment.
- **Atlassian MCP hay timeout.** Sau một lần đăng bị timeout, kiểm bằng JQL `updated >= -Nm` hoặc đọc comment mới nhất
  trước khi đăng lại, để không đăng trùng.
- Sửa comment đã có ảnh: truyền đủ thân mới ở `contentFormat: html` (markdown làm rơi ảnh).

## Mẫu báo tiến độ rerun

```
Dạ chị, cập nhật <nước> ngày <dd/mm>:

<table> Nước | Tổng tour raw | Lên Master | Đang chờ duyệt (lý do) | Bỏ (raw không đủ) </table>

- Điểm chính: <1–2 câu>
- Bước tiếp: <nước kế tiếp, dự kiến>
```

Câu cần chị quyết (nếu có) không ghi ở đây: thêm vào danh sách chờ để lên agenda chủ doanh nghiệp (S310).

Báo theo bản phát hành (tag `vX.Y.Z` của một app): soạn từ mục CHANGELOG theo mẫu `docs/templates/release-note.md`
(phần "Jira draft (VI)").

## Quy trình

0. **Đầu phiên:** tìm việc mới chị Thư giao trên Jira (JQL và cách map sang Linear: `aa-session` bước 1, S308).
1. Rà issue Jira: các issue khớp việc của phiên và mọi issue chưa Done
   (`project in (PR, KAN, CON) AND statusCategory != Done`); đọc comment gần nhất để không lặp lại nội dung đã đăng.
2. Lấy số liệu (query, endpoint, báo cáo wave, snapshot cuối phiên).
3. Soạn nháp: mỗi issue ghi tên issue, vì sao chọn, vị trí sẽ đăng, nội dung sẵn để đăng, và bảng "câu → bằng chứng".
   Link trang/artifact/file Drive làm cho chị Thư đưa vào đúng nháp của issue đó, không gửi lẻ qua Zalo (S246); trong
   phiên ghi một danh sách chạy "link cho chị Thư" vào checklist để cuối phiên không sót (file Excel/review: memory
   `gdrive-adventureasia-folder`; quyền chia sẻ do Nghiệp mở, artifact phải đã share cho org của chị).
4. **Gom nháp, đưa Nghiệp một lần ở cuối phiên** (thứ Sáu thêm nháp báo cáo tuần PR-20 vào cùng lượt), dán nguyên
   văn trong tin nhắn, không chỉ đưa đường dẫn file (S238, S241: "làm hết đi rồi cuối phiên mới nháp hoàn chỉnh"; không đưa nháp hay hỏi duyệt lắt nhắt giữa phiên). Nháp đã
   duyệt ở phiên trước mà đăng ở phiên này (vd. báo cáo tuần để tới thứ Hai) → làm mới số, dán lại nguyên văn, chỉ đăng
   khi Nghiệp nói "đăng" **trong phiên này** (S288: classifier chặn đăng theo lần duyệt của phiên cũ). Tách phiên cùng ngày
   hoặc phiên chạy qua nửa đêm → nháp gom sang phiên sau (`aa-session`). Bản lưu: `docs/audits/<date>-S<nnn>-…/jira-drafts.md` (theo `aa-session`); repo gốc
   đang public nên bản lưu không chứa account ID AWS, secret hay link Drive riêng (DM-6.10).
5. Nghiệp duyệt hoặc sửa → đăng → ghi comment id/link (hoặc "chưa đăng: lý do") vào file nháp và log phiên.
