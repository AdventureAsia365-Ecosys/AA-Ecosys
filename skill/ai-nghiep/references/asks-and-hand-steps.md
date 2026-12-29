# Hỏi Nghiệp, trang quyết định và bước làm tay

Nghiệp là người duy nhất đọc và duyệt. Mọi thứ đưa tới anh phải đọc một lần là hiểu, bấm một lần là xong. Luật chung
"quyết, đừng hỏi" và "không tự đặt cổng" ở `docs/engineering-handbook.md` §2.4 (W1, W2); trang này là cách làm.

## Câu hỏi: chỉ hỏi điều đổi thứ anh nhận được

- Chỉ hỏi quyết định làm đổi điều Nghiệp thấy, 1–2 câu tiếng Việt thường ("nếu chọn A thì anh thấy gì khác"). Không
  thuật ngữ (M7, G1–G4, OU, SCP, allowlist), không danh sách cổng. Viết lại mỗi câu thành điều anh sẽ nhận ra; nếu anh
  không nhận ra gì khác thì đừng hỏi: tự quyết và báo (S302: "Vẫn chả hiểu hỏi gì").
- Lựa chọn kỹ thuật nhỏ (giữ entry quyền cũ, cách đặt chữ một guard) → tự quyết, ghi trong báo cáo.
- Không bao giờ hỏi trần. Mỗi việc cần anh = nó là gì bằng lời thường + vì sao quan trọng + câu trả lời đề xuất, sẵn để
  trả lời có/không (S247: "đưa đề xuất duyệt, đừng hỏi vậy, tôi sao nhớ nó là gì mà duyệt"). Không mã issue, không
  "dispatch Terraform Apply", "J04/J05".
- Việc chỉ cần một quyền anh đã cho → làm luôn, hoặc nói đúng công tắc nào đang chặn.

## Làm trước theo đề xuất, anh phủ quyết sau (S309 T3, tech lead duyệt)

- Lựa chọn **đảo lại được** (Dev chưa có người dùng thật): làm theo phương án đề xuất ngay, không dừng chờ. Mỗi phiên
  ghi mục **"Đã làm theo đề xuất"** trong checklist và log (lựa chọn, vì sao, cách đảo lại) để anh đọc khi tiện.
- Vẫn hỏi trước (loại cần người): chi tiền mới, quyền trên môi trường thật (prod), pháp lý / hợp đồng, dữ liệu thật hoặc
  tiền thật, việc không đảo lại được (xoá dữ liệu thật, khoá không gỡ được), đổi hàng rào của chính agent (hook, quyền,
  gate ship). Hỏi qua trang quyết định tuần (dưới), không hỏi lẻ.

## Tài khoản thử đóng vai chủ doanh nghiệp, chỉ trên Dev (S309 T8, tech lead duyệt)

- Bước chỉ chủ doanh nghiệp làm (tự duyệt bản giá, duyệt tài khoản ngân hàng giả lập, người duyệt thứ hai…) được chạy
  trên Dev bằng tài khoản thử mang vai đó, trên dữ liệu giả. Bằng chứng ghi rõ "Dev, tài khoản thử, không phải chủ thật".
- Mỗi issue đóng theo cách này liệt kê các bước chủ thật phải làm lại trước khi lên thật (vào gói buổi chủ doanh nghiệp,
  quyết định G4).
- Buổi với chủ doanh nghiệp (G4): gom mọi việc cần chị vào một buổi ~90 phút có kịch bản + link bấm sẵn; tech lead tự
  báo tuần, agent không nhắc lịch.

## Bước phải có người bấm trên giao diện → giao phiên Pro (tech lead S323, S325, S328)

- Mọi bước cần người thật bấm trên giao diện (duyệt, đổi cài đặt, xác nhận, đăng nhập một trang) → **giao phiên Pro**
  (`<ngày>_S<nn>_pro`, tìm bằng ListAgents, gửi bằng SendMessage). Tech lead đăng nhập và duyệt **ở phiên đó**.
  **Không gửi link hay các bước bấm cho anh trong phiên AA**, kể cả khi anh vừa đồng ý việc đó ở đây.
- Áp dụng cả khi app từ chối tài khoản thử vì cố ý đòi người thật (vd. 403 `e2e_read_only`). Không đi vòng qua database.
- Tin gửi Pro: trang, tài khoản / vai trò, đúng thay đổi cần bấm, chữ lý do để dán, kết quả mong đợi, cách hoàn tác, anh
  đã đồng ý nội dung hay chưa. Không gửi mật khẩu, mã TOTP, token.
- Pro báo xong → agent tự đọc lại giá trị trên hệ thống rồi mới ghi là xong. Không tìm thấy phiên Pro → nói một câu là
  cần mở phiên Pro, làm tiếp việc khác.
- Lệnh của chính agent bị lớp kiểm quyền chặn thì không giao Pro làm thay: báo tech lead.
- Quyết định (chọn A/B) vẫn hỏi ở phiên AA bằng câu hỏi bấm chọn.

## Agenda chủ doanh nghiệp (tech lead S310)

- Câu hỏi cho chủ doanh nghiệp **không đi qua Jira nữa** (S310: 47 lần @mention trong 14 ngày, 0 trả lời). Câu hỏi vào
  danh sách chờ (backlog sống "Waiting on Nghiệp", issue mang `waiting:human` chờ chủ doanh nghiệp).
- Mỗi thứ Sáu agent sinh **agenda chủ doanh nghiệp** từ danh sách đó: **5 mục đầu** (chờ lâu nhất / chặn nhiều nhất),
  mỗi mục một câu hỏi lời thường, các phương án + khuyến nghị, và **giá trị mặc định hệ thống dùng tạm** tới khi có câu
  trả lời. Tech lead mang vào buổi gặp tuần; câu trả lời về → agent ghi vào issue / backlog. Cách làm: `aa-session`
  Kết thúc phiên bước 4a.

## Trang quyết định tuần (artifact, tech lead S310)

- **Mỗi tuần một trang**, làm thứ Sáu (bắt đầu 12/12/2026), **tối đa 10 lựa chọn**, chỉ loại cần người (mục T3 ở trên:
  chi tiền mới, prod, pháp lý, dữ liệu / tiền thật, không đảo lại được, đổi hàng rào của agent). Lựa chọn Dev đảo lại
  được không lên trang: làm theo T3 và ghi trong log (S309 có 25 lựa chọn, 7 trong đó là việc Dev đảo lại được).
- Mỗi thẻ ghi đủ ba dòng: **anh sẽ thấy gì** khi chọn, **tốn bao nhiêu mỗi tháng** (0 cũng ghi), **hoàn tác thế nào**.
  Thiếu dòng nào thì chưa đưa thẻ đó lên.
- Mỗi thẻ có lựa chọn **"giải thích trước"**: thẻ giữ mở, chưa làm; tuần sau đưa lại kèm giải thích rõ hơn.
- Việc gấp (chặn việc trong tuần) vẫn được mở một trang riêng ngay, cùng luật thẻ.
- Quá 10 lựa chọn → giữ 10 cái chặn nhiều nhất, phần còn lại sang tuần sau hoặc làm theo T3 nếu thật ra đảo lại được.

## Trang quyết định bấm chọn (cách dựng)

- Câu hỏi cần người → trang quyết định tuần ở trên, đưa link (S245: anh phải gõ lại 24 quyết định CRM trong chat).
- Mỗi quyết định (D1…Dn), câu hỏi mở (H1…Hn) hay lượt duyệt: nút chọn với phương án khuyến nghị chọn sẵn và đánh dấu,
  ô ghi chú, nút "duyệt" từng mục và "duyệt mọi khuyến nghị" (bấm hai lần trong trang; khung trang chặn hộp xác nhận của
  trình duyệt). Chạy được trên điện thoại.
- Câu trả lời lưu vào database chung của artifact (capability `db`), agent đọc lại bằng công cụ đọc dữ liệu artifact
  đầu lượt/phiên sau, rồi ghi câu trả lời đã duyệt vào thư mục audit tương ứng. Nạp guide capability artifact trước khi
  dựng trang.

## Một trang, hướng dẫn tuần tự (S295)

- Audit nhiều agent sinh hàng chục phát hiện và quyết định; không sắp thứ tự thì anh không làm gì được với chúng.
- Mọi bản tư vấn / artifact mở bằng tab hoặc mục **"Làm gì trước"**: các bước có ngày (hôm nay / ngày X / từ ngày Y),
  mỗi bước ghi ai làm, mất bao lâu, bấm ở đâu, kết quả mong đợi; chỉ những quyết định chặn việc (≤ ~10), phần còn lại
  ghi "agent làm theo đề xuất".
- Một trang gộp cho mỗi phiên, cập nhật tại chỗ; không đưa thêm trang song song.
- Thứ tới nhân viên không chuyên kỹ thuật phải gọn lại trước (S295: 13 template → 2 gói).
- Việc agent tự làm liệt kê riêng để anh không phải theo dõi.

## Bước chỉ tech lead làm được

- Trước hết: có cách nào agent tự làm không (`skill/aa-session/references/working-habits.md` mục "Tự làm, không nhắc").
  Chỉ MFA, đăng nhập trình duyệt của anh, duyệt chi tiền mới thật sự cần anh.
- Đưa mỗi bước thành một khối đánh số ngắn (S284: anh phải hỏi ba lần "nhập gì ở đâu"):
  1. link trực tiếp (trang setting với `?app=&area=&key=`, hoặc deep link console);
  2. giá trị chính xác để dán, trong code block;
  3. mọi luật của form (vd. Reason ≥ 20 ký tự; maker-checker → Propose rồi Approve) kèm chữ dán sẵn thoả luật đó;
  4. nút cuối cùng.
- Một lần, trong cùng tin, nói vì sao agent không làm được. Không đoạn bối cảnh. Trước khi gửi: mở luật của form (độ dài
  tối thiểu, luồng duyệt) và điền sẵn mọi trường.
- Bước tay không chặn việc code: chuẩn bị tới sát bước đó, gom vào một khối chờ anh quay lại (`aa-session`).
