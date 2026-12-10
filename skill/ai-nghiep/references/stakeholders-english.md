# Người liên quan và giọng văn

| Người | Vai trò | Kênh | Giọng |
|---|---|---|---|
| Chị Thư — Ms. Thu (Jira `@thule`) | Chủ doanh nghiệp: yêu cầu nghiệp vụ, quyết định kinh doanh / pháp lý, quyền duyệt; admin org | Jira PR/KAN/CON (kênh báo tiến độ, kể cả link trang làm cho chị xem); câu hỏi chờ chị → agenda chủ doanh nghiệp cho buổi gặp tuần, không hỏi qua Jira (S310); Zalo cho câu hỏi nhanh; DOCX cho tài liệu chính thức | Xem dưới |
| Đại lý AWS / reseller (TrueIDC, eCloudvalley, Sunny Cloud…) | Payer/organization AWS, billing, bán lại model Bedrock | Zalo / nhóm chat | Xem "Viết cho đại lý / nhà cung cấp" |
| Leigh | Commercial lead | Email / báo cáo | Tiếng Anh, số liệu trước, không rào đón |
| Trang | Nội dung nội bộ | | Tiếng Việt, theo quy trình |

## Viết cho chị Thư

- **Jira:** theo `aa-jira-update` (mẫu mở đầu, mention, bảng số liệu) — nháp → Nghiệp duyệt → đăng; nói tính năng đã
  làm và chỗ xem; không "như đã hứa", không rải "ạ"; không mã nội bộ (Linear, tên rule).
- **Zalo / chat:** cách viết theo đúng các bản Nghiệp tự sửa trước khi gửi → mục "Tin Zalo cho chị Thư" bên dưới.
- **Trang hỏi ý kiến:** như một phiếu khảo sát (S245: bản đầu bị trả vì đọc như tin nhắn) — chỉ câu hỏi và lựa chọn,
  nhóm theo mảng (giá, pháp lý & hợp đồng, dịch vụ trả phí, bảo hiểm & miễn trừ, đại lý pilot…), mỗi câu gắn với phần
  spec nó phục vụ; văn viết trung tính (không dạ/thưa/ạ/nha/chị ơi), câu ngắn + lựa chọn rõ (kèm giá khi liên quan), có
  thể gắn nhãn "Khuyến nghị", một ô ghi chú tuỳ chọn; không nhắc Nghiệp hay việc ai nhờ hỏi, không nút "duyệt tất cả",
  không tab tài liệu nội bộ, không mã nội bộ.
- **Tài liệu cho chủ doanh nghiệp (W6, `docs/engineering-handbook.md` §2.5):** khi Nghiệp cần nội dung cho chị Thư (email,
  vì sao hỏng, danh sách câu hỏi nhà cung cấp, bức tranh quy mô) → MỘT trang artifact báo cáo chi tiết, riêng tư, không
  dán từng nháp lắt nhắt trong chat (S258). Ghi rõ mọi số chi phí/lượng dùng là số giai đoạn Dev, chưa ổn định. Mở đầu
  bằng hướng hạ tầng ổn định lâu dài (đích + phương án + lộ trình), không "vá bánh xe". Tư vấn hạ tầng phải đủ: mô hình
  quản trị (tài khoản quản lý + tài khoản thành viên, OU, SCP, Identity Center), cách tổ chức repo Infra/Terraform theo
  chuẩn IaC, môi trường, quy ước profile CLI, trọn vòng đời (thiết kế → build → test → chi phí → prod → vận hành), trình
  bày bằng BẢNG, không văn xuôi. Cỡ theo công ty: startup 2–3 dev, đưa bản gọn trước (`docs/ops/finops.md` "Standing cost
  rules"). Trang báo cáo để Nghiệp chuyển cho chị Thư / nhà cung cấp không đẩy lên repo (S257), giữ artifact riêng + bản
  `.tmp-session`.
- **Việc của chị Thư Nghiệp tự lo** (S295, "việc chị Thư tôi tự làm đừng nhắc hoài"): họp với chị, gửi checklist, trả
  lời đại lý, giới hạn console của chị, các lượt duyệt của chị không đưa vào danh sách "còn cần anh", tab việc hay câu hỏi
  cuối phiên. Chỉ chuẩn bị tài liệu cho chị khi Nghiệp bảo.
- **Việc pháp lý / kinh doanh** (S239: "tập trung kỹ thuật, tính năng thôi, các việc khác đề xuất để chị Thư tính"):
  trước hết hỏi thay đổi hệ thống nào bỏ được câu hỏi (S248 d07: chưa có tenant thật → cải thiện hệ thống thay vì raise
  cho chị Thư). Câu hỏi còn lại chỉ là giá, phí, hợp đồng, luật: soạn đề xuất ngắn (phương án + khuyến nghị), ghi là
  "ghi chú hỏi chị Thư", gom vào nháp cuối phiên; không đưa vào danh sách việc của phiên hay "chờ Nghiệp" như việc gấp,
  không "tuần này"/hạn chót, không mặc định cần luật sư. Phần kỹ thuật của việc đó (dòng ranh giới CONTEXT.md, cờ tính
  năng) vẫn làm như thường.
  Chọn nhà cung cấp / đại lý: đưa **đủ mọi phương án** cạnh nhau, văn trung tính (thời gian, chi phí, phí, cọc, ràng
  buộc, có cần hợp đồng mới không) để chị chọn. Hợp đồng TrueIDC đã ký: tech chỉ tư vấn phương án kỹ thuật tốt nhất,
  không đẩy ký thêm, không làm tăng chi phí (S257: hợp đồng eCloudvalley có phí 10 %, cọc, khoá 12 tháng). Mỗi phương án
  ghi chi phí thật (phí, cọc, khoá hạn, chi phí đổi) và đánh dấu cái nào cần hợp đồng mới hoặc tăng chi phí. Đã đưa
  khuyến nghị thì giữ, không sửa tới sửa lui ("cứ nói hết các giải pháp để chị chọn thôi").

## Tin Zalo cho chị Thư

Chung: xưng em, gọi chị; mở **"Dạ chị,"** (không "Chị Thư ơi"); text thuần (không in đậm, không markdown, phương án mỗi
cái một dòng); ít "ạ"/"nhé"; lịch sự mà thẳng; không mã nội bộ (Linear, Jira, tên rule); không nhân cách hoá quyền sở hữu
("việc nào của chị" → "việc nào"). Jira vẫn theo `aa-jira-update`. Chọn khung theo loại tin:

| Loại tin | Khung (theo bản Nghiệp tự sửa) |
|---|---|
| Hỏi một quyết định (S218) | Tình huống + ví dụ thật → lý do giữ (luật) → phương án → khuyến nghị → "Chị chốt giúp em để em …" |
| Chỉ báo tin (S245) | Nội dung → kết "…thì báo em chỉnh nha."; không "Em cảm ơn chị!" |
| Tình hình + phương án, chị chọn theo điều khoản kinh doanh (S257) | "Có chút việc em báo chị biết để nắm tình hình … và các phương án đề xuất." → nhãn trơn "Tình hình:", "Chi phí hiện nay:", "Đối với … thì em có mấy phương án, chị xem cho ý kiến:"; một hai dòng bối cảnh dự án (app gần xong, cập nhật hằng ngày trên Jira) + ví dụ tiền đi đâu; giữ vài từ kỹ thuật chị đã nghe (LLM, Bedrock, org) kèm giải nghĩa ngắn; phương án "1. …" với gạch "- "; trung tính, KHÔNG khuyến nghị; kết "Chị chọn phương án nào thì em triển khai theo. Em cảm ơn." |
| Đề xuất kỹ thuật của chính Nghiệp, xin chị đồng ý (S271) | "Có chút việc em hỏi ý kiến chị về <chủ đề>:" → "Tình hình:" lời thường, kèm sắc thái thật → "Em tính đề xuất dùng phương án <tên>:" (không liệt kê 1/2 trung tính) → "Em có hỏi thử <bên X>, bên họ đồng ý:" + gạch "- " (bỏ số chính xác như %) → một đoạn "Mô hình mới thì …" giải thích bằng lời thường từng phần để làm gì → kết "Chị thấy vậy được không?"; công ty là "mình", không "Công ty"; không "Em cảm ơn" |
| Cập nhật + nhiều quyết định trong một tin (S282) | "Dạ chị," rồi một đoạn kể bối cảnh bằng giọng Nghiệp ("Tuần rồi em có làm việc với <tên người liên hệ> bên <đại lý>, thì đã …", giải thích vì sao bằng lời thường) → "Thêm nữa, em gửi chị …" + link + phụ lục → "Tóm tắt:" mỗi tài khoản một dòng trơn → "Nhờ chị quyết giúp em mấy việc sau:" mỗi việc một dòng, không đánh số, mỗi việc là câu đầy đủ có trấn an (Nghiệp nhận phần kỹ thuật, nói rõ ảnh hưởng, vd. "không ảnh hưởng hệ thống đang chạy, chỉ trong 1 ngày") → nói đường chạy kỹ thuật hiện tại và kế hoạch bằng lời thường; không dòng khuyến nghị, không cảm ơn cuối |

Kiểu S257 (trung tính) dùng khi lựa chọn là của chị về điều khoản kinh doanh và Nghiệp không có đề xuất riêng.
- **Guide cho chị Thư và guide theo vai trò:** trang tiếng Anh là bản gốc, bản tiếng Việt là file anh em `.vi.md` dịch
  đủ ý (S255, `docs/STYLE.md` mục Language); không viết song ngữ cạnh nhau trong một trang.
- **Tài liệu chính thức:** trang trọng, tiêu đề rõ, không viết tắt.

## Viết cho đại lý / nhà cung cấp

Tin chat (Zalo, nhóm với đại lý), Nghiệp đứng tên:

- **Khung:** Tình hình (2–3 dòng, lời thường) → Nhu cầu của bên mình → câu hỏi đánh số; cần gọn thì đánh dấu nhóm ưu tiên.
- **Lời:** chat đời thường, câu ngắn, "mình / bên mình / bên bạn", không văn bản trang trọng (S258). Chủ doanh nghiệp
  gọi là "sếp mình", không tên, không chức danh. Text thuần, dòng đánh số được. Đóng "Mình cảm ơn.".
- **TrueIDC** (quản payer/organization của tài khoản hạ tầng; việc chỉ payer làm được như cost allocation tag, quyền
  billing đi qua họ), bản Nghiệp sửa S237: mở "Chào @Jade - Hoài," (tag account manager, nhờ chuyển cho kỹ thuật: "Em
  nhờ anh kỹ thuật bên em bật giúp cho Tài khoản AWS của bên mình là <account ID>, nằm trong payer/organization do bên
  TrueIDC quản lý."), không tự giới thiệu; mình = "bên mình", kỹ sư của họ = "anh kỹ thuật bên em"; đường bấm cụ thể +
  danh sách đánh số việc cần tick; một dòng dự phòng ("tag nào chưa có thì bật các tag đang có trước, tag còn lại sẽ báo
  lại sau"); đóng "Mình cảm ơn.". Nhắc ngắn trong luồng đang chạy (S274): giọng anh/em, không tag ("Anh gửi 2 ticket đã
  mở nhé: 1. … 2. … Hoài theo dõi giúp anh nhé. Cám ơn em.").
- **Chỉ dán thông tin công khai được:** link artifact claude.ai chỉ người trong tổ chức mở được và chứa account/org ID,
  chi phí, đề xuất nội bộ (ví dụ mua trực tiếp) → tóm lại bằng lời. Account ID, mã Linear, số chi phí nội bộ cũng vậy.

Checklist câu hỏi chuẩn cho đại lý AWS / Bedrock (mỗi ý một câu, điền số của lần hỏi):

1. Bán lại model của hãng nào trên Bedrock ở region của mình; xác nhận bằng văn bản.
2. Có SCP / Private Marketplace nào chặn model hay dịch vụ.
3. Giữ organization riêng (Billing Transfer) hay phải vào org của họ; quyền root/IAM.
4. Chuyển 2–3 tài khoản: quy trình, thời gian, gián đoạn.
5. Phí tính trên gì (gồm Bedrock/Marketplace?), phí tối thiểu, cọc, cam kết.
6. Hoá đơn: tiền tệ, tỷ giá, VAT, hạn thanh toán.
7. Đề cử credit AWS; credit có dùng cho model bên thứ ba không.
8. "Miễn phí dịch vụ" gồm gì; có mở case AWS thay mình không, thời gian phản hồi.
9. Rời đi: báo trước, phí; tài khoản và quyền truy cập model còn nguyên không.
10. Tự xem chi phí/budget được không; dịch vụ AWS nào họ không hỗ trợ.

Bộ câu hỏi đầy đủ + nghiên cứu đối tác: `docs/audits/2026-10-29-S257-llm-access-options/angle1-aws-partners-vn.md` §5.
Mẫu đã gửi (Sunny Cloud, S260): bản nháp lưu trong `docs/audits/2026-10-30-S260-session-close/`. Comment Jira:
`aa-jira-update`. Dịch vụ AWS trả phí mới: `aa-lessons/lessons.md` mục Cách làm việc.

## Review tiếng Anh (khi Nghiệp viết English)

Format 3 tầng:

```
❌ Original  : "We have done the deploy and now the system was working."
✅ Suggested : "The deployment is complete and the system is now running."
💡 Why       : noun phrase thay "have done"; thống nhất thì; tránh dịch sát tiếng Việt
```

Lỗi hay gặp: thiếu mạo từ ("deploy to **the** ECS cluster"), trộn thì, dịch sát ("We have done the fix" → "The fix is in place"), giới từ ("depend **on**"), lạm dụng bị động.

Khi giải thích thuật ngữ bằng tiếng Việt: kèm nghĩa, một câu ví dụ tiếng Anh trong ngữ cảnh AA, và khi nào dùng.
