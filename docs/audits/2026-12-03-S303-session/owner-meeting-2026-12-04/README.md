# Chuẩn bị họp với chị Thư — thứ Sáu 04/12/2026, 14:00 ICT

> Trang chuẩn bị cho tech lead. Soạn ngày 03/12/2026 (S303, tác nhân: Claude Code), chỉ đọc repo, không kiểm live.
> Số liệu lấy từ file trong repo tại thời điểm soạn; chỗ nào repo không nói thì ghi "chưa rõ".
> Rà chéo cùng ngày 03/12 (đối chiếu từng nguồn với `origin/master` của repo gốc và `origin/main` của các app): đã sửa
> các chỗ lệch nguồn, thêm câu 6 chưa trả lời (5 quy tắc pháp lý khởi điểm) vào phụ lục A, cập nhật các việc S303 đã
> merge. "Đã merge" không có nghĩa là đã kiểm live.

## 1. Thông tin buổi họp

| | |
|---|---|
| Thời gian | Thứ Sáu 04/12/2026, 14:00 ICT |
| Địa điểm | Chỗ cũ |
| Người họp | Anh (tech lead), chị Thư (chủ doanh nghiệp) |
| Chương trình (theo Zalo của chị) | 1/ Pháp lý trong booking với đại lý. 2/ Những vấn đề pháp lý nào làm chậm tiến độ (AI agent cần câu trả lời để viết bước tiếp theo). 3/ Ảnh tour trên CIS: cấu trúc và cách quản lý. |
| Mục tiêu | Chị chốt được tối đa 10 quyết định ở mục 7 (hoặc hẹn ngày chốt). Chị hiểu rằng hôm nay **không có việc code nào bị chặn cứng**: mọi chỗ chưa có câu trả lời đang chạy theo "mặc định tạm" anh đặt. Cái đang bị chặn là các mốc lớn: dữ liệu thật của đại lý, thu tiền, mở website cho Google và go-live. |

## 2. Anh làm gì trong buổi họp

1. **04/12 sáng:** mở Jira PR-33 xem chị đã trả lời 5 câu mặc định chưa (repo chưa ghi); kiểm live các việc S303 đã merge vào main: công tắc "đại lý duyệt bài AI" (CIS #1805, CIS 521), phí phần mềm = 0 (CIS #1803, #1804, Partner #461), hỏi nhà cung cấp trước báo giá (Booking #392, Partner #464), giá trọn gói DMC (Booking #393). Nút duyệt / từ chối bài AI trong Content studio **chưa merge** (còn ở nhánh `feat/aa-1372-studio-approve` của AA-Partner), nên đừng demo phần này nếu sáng 04/12 vẫn chưa lên.
2. **Đã xong 03/12:** anh đã tự quét QR trên trang Security bằng tài khoản admin CIS của anh (audit: `totp_reset` 11:38–11:46, nhập sai mã bị từ chối 11:45, `totp_enrolled` 12:02). Trang đã chạy thật, có thể đưa chị quét. Nhắc chị **không chụp màn hình QR / setup key**.
3. **04/12 sáng:** Booking tự duyệt bản giá: trên `main` code tự duyệt **chưa đòi mã xác thực** (`apps/AA-Booking/backend/app/auth/self_approval.py` không đọc yếu tố đăng nhập; việc này vẫn nằm trong bước tiếp của AA-1158 ở `plan.json`). Booking chỉ có công tắc chung "Staff sign-in" (Pricing › Policy) bắt vai trò admin dùng mã xác thực, đang tắt (`apps/AA-Booking/CONTEXT.md`, mục Administrator MFA). Đếm lại số tour kẹt ở bước khách sạn/dịch vụ sau khi giá trọn gói DMC lên (sheet chị 890/893, audit S302 840/893).
4. **14:00:** mở đầu 2 phút: "không việc nào bị chặn cứng, hệ thống chạy theo mặc định tạm; hôm nay cần chị chốt để không phải sửa lại".
5. **14:05:** Mục 3 (pháp lý booking với đại lý), chốt Quyết định 1, 2, 3.
6. **14:25:** Mục 4 (vướng pháp lý làm chậm), chốt Quyết định 4, 5 — ưu tiên Quyết định 4 vì AI agent đang code theo nó tuần này.
7. **14:40:** Mục 5 (ảnh tour), chốt Quyết định 6, 7.
8. **14:55:** Mục 6, demo 5 phút quản lý đại lý (treo / kết thúc / khôi phục) rồi chốt Quyết định 8, 9, 10; đọc nhanh phụ lục A, chị gật hoặc sửa.
9. **15:10:** nếu chị đồng ý Quyết định 10: làm luôn buổi 30 phút (chị quét QR cài ứng dụng xác thực, tự duyệt một bản giá, duyệt tài khoản ngân hàng thử); chuyển thư mục Drive nghiên cứu sang "chỉ người được mời".
10. **Trong buổi:** ghi cột "Chị chọn" và "Ghi chú" ở bảng mục 7 ngay khi chị trả lời.
11. **04/12 sau họp:** cập nhật `docs/legal/register.md` mục (c) (mặc định tạm → quyết định của chị), comment kết quả lên Jira PR-33, báo AI agent các lát bị ảnh hưởng.

---

## 3. Mục 1 — Pháp lý trong booking với đại lý

### Tình trạng hiện tại

- **Ai đứng tên bán:** đại lý. AA chỉ xuất hoá đơn cho đại lý theo giá B2B; khách của đại lý trả tiền vào tài khoản riêng của đại lý (Stripe, VNPay của đại lý), không qua AA. Đại lý là bên tổ chức tour, AA cung cấp tour và thông tin nhà cung cấp. — `docs/adr/0019-b2b-only-ecosystem-model.md` (b5, b12); `docs/adr/0010-aa-partner-app.md` (quyết định 9); `apps/AA-Partner/CONTEXT.md`
- **Chỉ B2B:** AA không bán thẳng cho khách du lịch và không dùng dữ liệu khách của đại lý để làm marketing. Booking đã tắt phần B2C (mọi lệnh ghi B2C trả `410 b2b_only`); bảng khách B2C đã xoá trên Dev ngày 29/11. — `docs/adr/0019-b2b-only-ecosystem-model.md` (bất biến 1); `docs/architecture/data-standards/02-data-management.md` (DM-6.2, DM-6.5)
- **Hợp đồng đều là bản nháp, ghi "pending legal review":** điều khoản đối tác v0.7 (chỉ nói về phần mềm; phí, trách nhiệm, luật áp dụng, quyền nội dung, thời hạn báo trước còn "[to be confirmed]"), AI Schedule v1.0, DPA v0.5 cùng 4 phụ lục. — `docs/legal/register.md` mục (c); `docs/legal/pilot-contract-set.md` §1; `apps/AA-Partner/web/app/(studio)/legal/partner-terms/terms.messages.ts`
- **Chưa có hợp đồng mẫu cho phần bán tour với đại lý** ("there is no partner agreement template in this repository yet"). Thư pilot là văn bản của chị, chưa viết. Điều khoản booking (cọc, phí huỷ, giữ chỗ, hạn báo giá, hoá đơn, quá hạn) nằm trong cài đặt Booking, hiện cho đại lý trong ô "Booking conditions with AA" của CRM, và sẽ thành phụ lục thương mại của hợp đồng. — `docs/legal/pilot-contract-set.md` §2; `docs/legal/register.md` mục (c)
- **Cọc và thanh toán đang chạy là mặc định tạm:** cọc 30 % khi xác nhận, phần còn lại 30 ngày trước khởi hành, hạn hoá đơn 14 ngày, nhắc từ ngày 1, treo ở ngày 30, tiền USD. Chị trả lời câu 10: "dùng như đang chạy, luật sư đọc cùng hợp đồng". — `docs/adr/0019-b2b-only-ecosystem-model.md` (b16); `apps/AA-Booking/CONTEXT.md`; `docs/research/business-owner/answers-2026-12-02.md`
- **Ba điều khoản đã duyệt mà hệ thống chưa chặn được,** hiện chỉ ghi trong hợp đồng: không hoàn tiền booking dịp lễ sát ngày đi, phụ thu tỷ giá, cọc đoàn. Cọc đoàn không còn áp dụng từ khi chuyển sang chỉ bán FIT (02/12). — `docs/legal/register.md` mục (c); `docs/backlog/README.md`
- **Hoá đơn:** Booking xuất 2 loại cho đại lý (phí phần mềm và tiền tour), không trộn trên một hoá đơn, số liên tục không khoảng trống, hoá đơn đã phát hành bị khoá. Pháp nhân phát hành và quy tắc thuế lưu dạng dữ liệu nhưng **chưa điền**. Chưa có nhà cung cấp hoá đơn điện tử, chưa có dòng VAT tự động, chưa có PDF; số hoá đơn điện tử nhập tay. Mặc định tạm: hợp đồng ghi "giá chưa gồm thuế", gửi trang câu hỏi thuế cho kế toán trước hoá đơn đầu tiên cho đại lý nước ngoài (repo chưa có trang đó). — `docs/adr/0019-b2b-only-ecosystem-model.md` (d9, b17); `apps/AA-Booking/CONTEXT.md`; `docs/legal/register.md` mục (c)
- **Tiền tệ:** phí phần mềm chỉ USD; hoá đơn AA để USD trừ khi hợp đồng ghi khác; báo giá tour B2B bằng VND vẫn có. — `apps/AA-Booking/CONTEXT.md`; `docs/adr/0019-b2b-only-ecosystem-model.md` (d22)
- **Dữ liệu khách du lịch:** đại lý là bên kiểm soát dữ liệu, AA là bên xử lý. Booking B2B không bao giờ nhận tên, liên hệ hay hộ chiếu khách (CI chặn nếu mẫu API chứa dữ liệu cá nhân). Thông tin vận hành tour (tên, nhóm tuổi, chuyến bay, ăn uống) nằm trong CRM, mã hoá theo khoá riêng từng đại lý, xoá 90 ngày sau ngày kết thúc chuyến. — `docs/legal/dpa.md` 1.3–1.4; `docs/legal/dpa-annex-1-processing.md`; DM-6.8
- **Đại lý tự mang tài khoản dịch vụ** (Twilio, Stripe, hộp thư, chữ ký điện tử) và tự chịu nghĩa vụ của bên kiểm soát dữ liệu; xác nhận bản "trách nhiệm chung" khi bắt đầu dùng CRM. — `docs/adr/0010-aa-partner-app.md` (quyết định 9); `docs/legal/dpa.md` 1.5
- **Quy định nước ngoài:** đại lý EU — mặc định lưu ở Mỹ kèm điều khoản hợp đồng mẫu, chỉ host EU khi hợp đồng đòi và có tính phí. Việt Nam — repo đọc theo Luật 91/2025/QH15 và Nghị định 356/2025 (chưa luật sư kiểm): dữ liệu thu ở Việt Nam lưu ở Mỹ là chuyển ra nước ngoài, phải nộp hồ sơ trong 60 ngày từ lần chuyển đầu; chưa có dữ liệu thật nên đồng hồ chưa chạy. — `docs/adr/0019-b2b-only-ecosystem-model.md` (b11); `docs/legal/vn-cross-border-transfer-dossier.md`
- **Luật du lịch trọn gói EU/UK** ràng buộc đại lý EU/UK, và đại lý có thể đòi lại từ AA, nên giá đã xác nhận chỉ được tăng qua dòng phụ thu có điều khoản, báo trước, cho huỷ miễn phí khi tăng quá ngưỡng. — `docs/adr/0005b-price-versions.md` (d11)
- **Những gì code Booking đã chặn:** chỉ B2B, không lưu tên khách; hoá đơn tách 2 loại và khoá sau phát hành; ghi nhận thanh toán cần người thứ hai duyệt và chứng từ, không trừ thẻ tự động; đại lý quá hạn bị chặn giữ chỗ mới; chính sách huỷ hiện trên mọi báo giá và khoá khi xác nhận; báo giá khoá giá và hạn hiệu lực; tour chỉ bán khi có giá đã duyệt; tham số chính sách có version và cần người thứ hai duyệt; điều khoản đại lý chỉ tới đại lý khi đã duyệt (hiện 1 điều khoản "lỗi giá" đang nháp, chờ chị duyệt); phiếu xác nhận không có tên khách, không có giá. — `apps/AA-Booking/CONTEXT.md`

### Rủi ro / chỗ trống

- Chưa có hợp đồng mẫu cho phần bán tour với đại lý; điều khoản đối tác v0.7 mới nói phần mềm. — `docs/legal/pilot-contract-set.md` §2
- **Thứ tự booking hôm nay ngược với PR-33:** đại lý báo giá, khách cọc, AA xác nhận cho đại lý, rồi mới hỏi nhà cung cấp. Chưa có hoá đơn cọc lúc xác nhận; trả nhà cung cấp và phát voucher không kiểm đại lý đã trả. Cho đại lý thật dùng trước khi xong 4 lát đầu của PR-33 là rủi ro hợp đồng và rủi ro tiền. — `docs/audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md` §1, §2
- **Chữ trong CRM gọi báo giá là "binding" / "final"**, ngược với nguyên tắc "giá nguồn chỉ tham khảo". Đại lý chuyển chữ này cho khách thì AA có thể bị coi là đã cam kết giá. — `apps/AA-Partner/web/lib/i18n.ts`; `docs/adr/0005-pricing-and-supplier-rates.md`
- Chưa ký và chưa kiểm DPA với nhà cung cấp nào (AWS qua reseller, Anthropic API, OpenAI API, Sentry, Mapbox…); còn câu hỏi điều khoản Anthropic có cho dùng tài khoản AA để phục vụ đại lý không. — `docs/legal/register.md` mục (b)
- Sổ pháp lý có chỗ cũ: bảng cột vẫn liệt kê bảng khách B2C đã xoá (Booking bk-076 xoá trên Dev 29/11); CRM chưa có dòng RoPA; dòng AI (RoPA dòng 6) vẫn ghi "không có đường dự phòng chéo tài khoản từ AA-998" trong khi từ S278 đã có. Cần sửa trước khi gửi luật sư. — `docs/legal/register.md`; `docs/architecture/data-standards/02-data-management.md`
- Đại lý chưa tự tải được dữ liệu CRM trong thời gian rời đi: sổ pháp lý và DPA 11.1 đều ghi phần này là "planned" (AA-1093). Issue AA-1093 đã đóng ở S281 với bằng chứng xoá dữ liệu, không phải phần tải về này — nên cần một việc riêng nếu muốn làm. — `docs/legal/register.md` mục (c); `docs/legal/dpa.md` 11.1; `docs/backlog/tracker/plan.json` (S281)
- Chưa có thời hạn lưu cho các bảng thương mại B2B trong Booking ("no window is set yet"); đường xoá dữ liệu cho pilot (GL-20) chưa xong — cổng này cho phép thay bằng việc chị chấp nhận bằng văn bản là chưa có. — `docs/legal/dpa-annex-1-processing.md` §4; `docs/ops/go-live/checklist.yaml` (GL-20)
- **Phía nhà cung cấp (khách sạn, DMC) chưa có hợp đồng mẫu:** repo chỉ có cách lưu hợp đồng giá (`docs/adr/0005-pricing-and-supplier-rates.md` mục 2), không có mẫu hợp đồng AA ↔ nhà cung cấp nói về trách nhiệm, huỷ, và việc AA chuyển tên khách cho nhà cung cấp. Đưa vào bộ luật sư hay không: chưa ai quyết (xem Quyết định 2).
- Tên khách đi từ CRM tới khách sạn / DMC ở bước xác nhận lại trước 7 ngày bằng đường nào, theo vai trò pháp lý nào: **chưa rõ**.
- Kiểm tra đại lý ở mức nhẹ (đăng ký kinh doanh, giấy phép lữ hành, danh sách trừng phạt) đã quyết (b21), nhưng tìm trong code CIS / Booking / CRM trên `main` (03/12) không thấy bước này; làm tay hay chưa: **chưa rõ**. — `docs/adr/0019-b2b-only-ecosystem-model.md` (b21)
- 21 quyết định kinh doanh b1–b21 của ADR 0019 (cọc 30 %, chỉ cho nợ sau ~6 tháng, điều khoản bán lại: cảnh báo rồi treo sau 7 ngày, kiểm tra đại lý…) là anh chọn thay chị ở S265; ADR ghi rõ chị được xem lại. Không cần đọc hết trong buổi, nhưng nên nói cho chị biết là có danh sách này. — `docs/adr/0019-b2b-only-ecosystem-model.md` (Status, bảng b1–b21)
- Phân tích luật bảo vệ người tiêu dùng Việt Nam hay thị trường ngoài EU/UK: **chưa rõ** (repo không có).

### Câu hỏi cần chị Thư quyết

**Quyết định 1 — Công ty nào đứng tên ký hợp đồng với đại lý và xuất hoá đơn? Kế toán nào trả lời câu hỏi thuế?**
- *Vì sao:* tên công ty phải có trong điều khoản đối tác, DPA, hoá đơn và hồ sơ chuyển dữ liệu Việt Nam. Công ty ở nước nào thì chọn luật sư nước đó, và quyết định có cần giấy phép Việt Nam hay đại diện EU không. Hợp đồng ghi "giá chưa gồm thuế" nhưng chưa ai kiểm cách tính VAT và hoá đơn điện tử.
- *Phương án:* A. Công ty đang vận hành adventure.asia. B. Một công ty khác trong nhóm (ví dụ lập riêng cho nền tảng). C. Chưa quyết, các trang tiếp tục ghi "legal entity being confirmed".
- *Đề xuất:* A, nếu không có lý do thuế hay giấy phép để tách. Chị cho anh tên đầy đủ, địa chỉ đăng ký và tên kế toán; anh viết trang câu hỏi thuế dựa trên thiết kế hoá đơn đang chạy.
- *Chặn việc gì:* hoá đơn đầu tiên cho đại lý; chọn luật sư; website bỏ chế độ ẩn khỏi Google và gỡ dòng "legal entity being confirmed"; form hỏi thông tin trên website; checklist ký thư pilot; cổng dữ liệu thật đầu tiên.
- *Ghi chú:* câu 4 chị ghi "chưa quyết" — `answers-2026-12-02.md`; `docs/legal/readiness-packet.md` §1; `docs/adr/0019-b2b-only-ecosystem-model.md` (b10); `booking.billing_entity`; GL-16.

**Quyết định 2 — Luật sư nào đọc bộ hợp đồng, và đọc khi nào?**
- *Vì sao:* luật sư chưa đọc thì các trang vẫn ghi "pending legal review", không ký được DPA với đại lý, không nhận dữ liệu thật hay tiền của đại lý nào, và chưa ai kiểm điều khoản nhà cung cấp AI cho việc phục vụ đại lý.
- *Phương án:* A. Đọc một lần cả bộ trước khi đại lý đầu tiên đưa dữ liệu thật vào hoặc trả tiền (mặc định đang chạy). B. Đọc ngay bây giờ, trước cả pilot. C. Chỉ đọc vài phần (DPA, trách nhiệm pháp lý).
- *Đề xuất:* A. Chị chọn luật sư sau khi chốt Quyết định 1; khoảng 1 tuần sau anh gom xong hồ sơ: điều khoản đối tác, AI Schedule, DPA và phụ lục, bảng nghĩa vụ quyền riêng tư, phụ lục điều khoản booking, 14 điểm cần luật sư (C1–C14), và câu hỏi về nhãn AI khi đăng dưới tên đại lý. Hỏi thêm chị một câu: có nhờ luật sư soạn luôn hợp đồng mẫu với khách sạn / DMC không (repo chưa có mẫu nào; đề xuất: có, vì AA sẽ chuyển tên khách cho họ trước ngày đi).
- *Chặn việc gì:* đại lý trả tiền đầu tiên; dữ liệu thật đầu tiên (hạn cổng 31/12/2026, chị phụ trách); DPA lên bản ký được; AI Schedule bản tiếp theo.
- *Ghi chú:* câu 5 và 6 chưa trả lời — `answers-2026-12-02.md`; `docs/legal/register.md` mục (c); `docs/legal/dpa.md` §17; `docs/legal/tenant-ai-schedule.md`; GL-16, GL-23.

**Quyết định 3 — Hai điều khoản đã duyệt mà hệ thống chưa chặn (không hoàn tiền booking dịp lễ sát ngày đi; phụ thu tỷ giá): để trong hợp đồng thôi, hay làm cho hệ thống chặn?**
- *Vì sao:* hợp đồng hứa mà hệ thống không làm thì dễ tranh chấp với đại lý. Phụ thu tỷ giá còn phải theo luật du lịch trọn gói EU/UK (có điều khoản, báo trước, cho huỷ miễn phí khi tăng quá ngưỡng).
- *Phương án:* A. Ghi trong hợp đồng, nhân viên làm tay khi gặp. B. Làm cho hệ thống chặn trước đại lý trả tiền đầu tiên. C. Bỏ hai điều khoản này.
- *Đề xuất:* A trong lúc chưa có đại lý thật, B trước đại lý trả tiền đầu tiên.
- *Chặn việc gì:* phụ lục thương mại của hợp đồng đại lý.
- *Ghi chú:* `docs/legal/register.md` mục (c); `docs/adr/0005b-price-versions.md` (d11). Cọc đoàn đã bỏ theo FIT.

---

## 4. Mục 2 — Vấn đề pháp lý nào đang làm chậm tiến độ (AI agent cần câu trả lời)

### Tình trạng hiện tại

- **Không có việc code nào bị chặn cứng hôm nay.** Mọi câu chị chưa trả lời có "mặc định tạm" anh chọn, hệ thống chạy theo đó (sổ pháp lý mục (c): 10 trong 11 dòng là "interim default"; dòng giá gói đã được chị sửa thành "không thu phí lúc ra mắt", dòng còn lại chỉ ghi lại câu trả lời Jev của chị). Bị chặn là các mốc lớn: dữ liệu thật, thu tiền, mở website, go-live; các cổng GL-16, 18, 19, 23 chưa có bằng chứng; ngày pilot và ngày go-live để trống. — `docs/legal/register.md` mục (c); `docs/ops/go-live/checklist.yaml`
- **Trang 15 câu:** chị đã trả lời 13/15. Câu 4 "chưa quyết", câu 5 (khi nào luật sư đọc) và câu 6 (5 quy tắc pháp lý khởi điểm) để trống, câu 1 "chưa pilot", câu 15 muốn xem demo trước, câu 12 cần tên một nhân viên. Câu 6 chưa có chỗ nào trong 10 quyết định: đưa vào phụ lục A (A8). — `docs/research/business-owner/answers-2026-12-02.md`; nội dung câu 6: `docs/audits/2026-12-01-S300-session/thu-share/page/decisions.json` (`starting-legal-rules`)
- **Xếp theo khối lượng việc bị ảnh hưởng nếu chị đổi ý sau:**
  1. *5 mặc định của PR-33* (đăng trên Jira 02/12): AI agent đang code theo mặc định. Câu 1–2 đã live trên Dev từ 02/12 (chỉ bán FIT, không ghép đoàn). Câu 3, 4, 5 quyết định các lát đang làm và sắp làm của quy trình mới (hỏi nhà cung cấp trước báo giá, chặn xác nhận khi còn thiếu, giá cuối, cọc, phí huỷ). Lát theo câu 3 đã merge 03/12 (Booking #392, Partner #464: hạn trả lời 24 giờ, nhắc lần đầu ở giờ 12 rồi 8 giờ một lần, tối đa 6 lần; phòng allotment còn chỗ không phải hỏi); giá trọn gói DMC cũng đã merge (Booking #393). Đổi sau thì phải sửa lại. — `docs/audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md` §3–4; `apps/AA-Booking/CONTEXT.md` (mục Supplier requests before the agency quotes)
  2. *Pháp nhân* (Quyết định 1): website vẫn để ẩn khỏi Google, trang /terms và /privacy ghi "legal entity being confirmed"; form hỏi thông tin CRM trên website chờ luật sư duyệt trang privacy; thông tin đơn vị xuất hoá đơn; nước của luật sư. — `apps/AA-Website/CONTEXT.md`; `apps/AA-Website/site/terms.html`; `docs/legal/pilot-contract-set.md` §5
  3. *Luật sư* (Quyết định 2): DPA, AI Schedule, điều khoản đối tác; cơ chế chuyển dữ liệu theo thị trường đại lý; kiểm điều khoản AWS, Anthropic API, OpenAI API. — `docs/legal/pilot-contract-set.md` §5–6; `docs/legal/register.md` mục (b)
  4. *Ngày pilot / đại lý pilot*: chưa có ngày thì chưa bắt đầu bản build prod (3–4 tuần), các cổng dữ liệu pilot chưa có hạn thật; thư pilot cần con số hạn mức AI mỗi tháng. — `docs/ops/go-live/checklist.yaml` (GL-18, GL-19); `docs/legal/pilot-contract-set.md` §5
  5. *Buổi 30 phút của chị* (mục 6): 4 việc (AA-1189, AA-1158, AA-1111 ở "In Review"; AA-1148 ở "Todo") chỉ đóng được trong phiên đăng nhập của chị hoặc khi có người duyệt thứ hai. — `docs/backlog/README.md` mục 2; `docs/backlog/tracker/plan.json`
  6. *Trách nhiệm nội dung AI*: AI Schedule §5 quy định đại lý là bên đăng và phải đọc bài AI trước khi đăng. Trước S303, bài viết lại của AI tự lên trang TripPlanner của đại lý mà đại lý không bấm duyệt; S303 làm theo câu 14 của chị: phần CIS đã merge (CIS #1805, CIS 521, mặc định bật "cần đại lý duyệt"), nút duyệt/từ chối trong Content studio chưa merge. Theo ADR, khi CIS 521 đã áp lên Dev thì bài AI chưa được đại lý duyệt không lên trang (an toàn), nhưng chưa có nút thì đại lý cũng chưa duyệt được; đã áp hay chưa: chưa kiểm. Cần kiểm live trước khi nói "xong". Còn chờ luật sư: đăng dưới tên đại lý mà không ghi nhãn AI có ổn không. — `docs/audits/2026-12-02-S302-session/thu-answers-verify/README.md` §4; `docs/adr/0019-b2b-only-ecosystem-model.md` (amendment S303, AA-1372); `docs/legal/tenant-ai-schedule.md`
  7. *Chặn ít:* hai điều khoản chưa thực thi (Quyết định 3); không gửi nội dung đại lý sang Jev (chị xác nhận câu 8); chưa thu phí phần mềm (câu 9, đã ghi vào sổ trên master). — `docs/legal/register.md` mục (c)

### Rủi ro / chỗ trống

- Repo không ghi chị đã trả lời 5 câu PR-33 trên Jira sau 02/12 hay chưa: **chưa rõ**, kiểm Jira sáng 04/12.
- Việc đại lý duyệt bài AI: tài liệu và phần CIS đã merge, nút trong Content studio chưa merge — phải kiểm live.
- Lúc rà S302 chưa có công tắc "phí phần mềm = 0"; hết 14 ngày dùng thử đại lý có thể chuyển sang quá hạn vì một khoản lẽ ra miễn phí. S303 đã merge công tắc (CIS #1803, #1804; sổ pháp lý trên master ghi giá trị `reference_only`) — kiểm live. — `docs/audits/2026-12-02-S302-session/thu-answers-verify/README.md` §2; `docs/legal/register.md` mục (c)
- Quy tắc "không gửi dữ liệu cá nhân cho mô hình AI" hiện chỉ kiểm bằng review code, chưa có kiểm tra tự động. — `docs/legal/register.md` (RoPA dòng 6)
- Việc của anh, không hỏi chị: lưu file xác nhận của nhà cung cấp có trái quy tắc "hồ sơ B2B không nhận file" không (hiện hệ thống từ chối mọi file tải lên). — `pr33-b2b-pipeline-gap/README.md` §4
- Nếu đại lý pilot là đại lý Việt Nam: phải nộp hồ sơ chuyển dữ liệu ra nước ngoài trong 60 ngày từ dữ liệu thật đầu tiên; AA có cần giấy phép Việt Nam để cung cấp CRM không: **chưa rõ**. — `docs/legal/vn-cross-border-transfer-dossier.md` §7

### Câu hỏi cần chị Thư quyết

**Quyết định 4 — Chị đồng ý các mặc định còn lại của quy trình B2B mới (PR-33) không?**
Câu 1–2 đã chạy (giữ giá mỗi khách theo số người đi kiểu tour riêng; không bán tour ghép đoàn). Còn 3 câu:
- (3) Dòng nào phải chờ nhà cung cấp trả lời trước khi đại lý báo giá: **mọi dòng**, hạn 24 giờ, nhắc ở giờ 12 và giờ 20; riêng phòng khách sạn AA đã giữ sẵn theo hợp đồng (allotment) mà còn chỗ thì coi như đã xác nhận. (Lát này đã code xong theo đúng mặc định; chị đổi thì chỉ sửa con số trên trang quản trị.)
- (4) Giá nhà cung cấp xác nhận khác giá tạm: giá cuối = giá net đã xác nhận + cùng mức lời. Giảm thì áp luôn; tăng thì đại lý phải bấm chấp nhận lại, không chấp nhận thì huỷ miễn phí.
- (5) Cọc 30 %, hạn 3 ngày làm việc sau khi AA xác nhận; quá hạn thì nhắc, không tự huỷ. Phí huỷ của đại lý theo điều khoản đại lý, nếu không có thì theo chính sách huỷ của tour.
- *Vì sao:* đây là điều khoản tiền và trách nhiệm giữa AA và đại lý, và là phần nhiều code phụ thuộc nhất; AI agent đang code theo đúng các mặc định này tuần này. Cách "giá tăng thì chấp nhận lại hoặc huỷ miễn phí" khớp luật du lịch trọn gói mà đại lý EU/UK phải theo.
- *Phương án:* A. Đồng ý cả 3 như mặc định. B. Đồng ý, sửa vài con số (mọi con số chỉnh được trên trang quản trị). C. Đổi cách làm ở câu 4 (giá cuối) hoặc câu 5 (cọc, phí huỷ).
- *Đề xuất:* A. Các con số sẽ vào phụ lục thương mại của hợp đồng đại lý và luật sư đọc cùng.
- *Chặn việc gì:* 4 lát đầu của quy trình mới, là điều kiện để chạy pilot đúng PR-33; các lát tiền và cổng trước chuyến đi phía sau.
- *Ghi chú:* Jira PR-33 comment 10753; câu 3 → AA-1357 (đã merge: Booking #392, Partner #464), AA-1358; câu 4 → AA-1359; câu 5 → AA-1361, AA-1365; epic AA-1355 — `pr33-b2b-pipeline-gap/README.md` §4; `docs/backlog/tracker/plan.json`.

**Quyết định 5 — Khi nào có đại lý pilot đầu tiên, ở thị trường nào, và 15 tour ưu tiên là tour nào?**
- *Vì sao:* ngày pilot và go-live đang trống, nên mọi cổng an toàn chỉ có hạn tạm (31/12/2026, 15/01/2027) và bản build prod 3–4 tuần chưa bắt đầu. Thư pilot cần con số hạn mức AI mỗi tháng. Danh sách tour ưu tiên cho biết nhập "giá trọn gói DMC" (giá đã gồm khách sạn, bữa ăn — chị nói ở câu 2) và bổ sung ảnh cho tour nào trước; hiện chỉ 2/893 tour sẵn sàng bán.
- *Phương án:* A. Đặt ngày pilot và ngày go-live ngay. B. Đặt tháng dự kiến cho pilot, go-live sau. C. Chưa đặt (như câu 1).
- *Đề xuất:* B, kèm chị đánh dấu khoảng 15 tour ưu tiên trong sheet (nếu chưa chọn được tour thì chọn 1–2 nước). Nhân viên nội dung và vận hành nhập giá trọn gói, anh hoặc chị duyệt bản giá. Hạn mức AI thư pilot: anh đề xuất sau khi chị chọn thị trường.
- *Chặn việc gì:* bắt đầu bản build prod; hạn thật cho các cổng go-live; mục hạn mức AI trong thư pilot; dùng màn giá trọn gói với dữ liệu thật; đo độ phủ giá và ảnh cho thị trường pilot.
- *Ghi chú:* câu 1 — `answers-2026-12-02.md`; GL-09, GL-18, GL-19 — `docs/ops/go-live/checklist.yaml`; AA-1360, AA-980; PR-32 mục 11; `docs/audits/2026-12-02-S302-session/jira-drafts.md` (PR-25: 840/893 kẹt, 2 sẵn sàng). Log S283 ghi "go-live chưa hỏi" (`docs/sessions/2026-11-17-S283-audits-ai-spend-controls-addons-delivery.md`): nêu để chị biết, không ép.

---

## 5. Mục 3 — Ảnh tour trên CIS: cấu trúc và cách quản lý

### Tình trạng hiện tại

- **Một nguồn duy nhất:** các thư mục PHOTOS trên Google Drive gắn với board Jira CON, mỗi nước một thư mục, để "ai có link cũng xem được". Nhân viên content bỏ ảnh vào Drive; CIS **không có nút tải ảnh lên**. — `docs/ecosystem-architecture.md` §4.5; `apps/AA-CIS-App/services/photos/sync.py`
- **7 nước có thư mục:** South Korea, Mongolia, China, Taiwan, Philippines, Bhutan, Sri Lanka. Laos chưa có link. Danh sách nằm cứng trong code, thêm nước mới phải sửa code. — `apps/AA-CIS-App/services/photos/sync.py`
- **Cách xếp:** nước → thư mục con mang tên tour → tên file là tên điểm đến (ví dụ "Olkhon Island1.jpeg"). CIS dò tên thư mục để biết tour, tên file để biết điểm; một ảnh chỉ ghép với điểm trong lịch trình của chính tour đó. — `apps/AA-CIS-App/services/photos/match.py`; `apps/AA-CIS-App/docs/context/data-places-settings.md`
- **Đồng bộ mỗi đêm 04:00 ICT** từ Drive sang S3: giữ bản gốc và thêm 3 cỡ WebP (1600 / 960 / 600 px); file trên 40 MB bị bỏ qua. — `apps/AA-CIS-App/docs/context/data-places-settings.md`
- **Dữ liệu ảnh:** khoảng 3.232 dòng; mỗi ảnh có nước, tour, điểm, trạng thái (đã ghép / chưa ghép / bị loại / lỗi), các cỡ, mã kiểm tra trùng và ô tác giả (`credit`). **Không có cột giấy phép hay hạn dùng.** — `docs/architecture/db-schema-reference.md` (shared.place_photo)
- **Các app khác chỉ đọc ảnh qua view chung** (ảnh theo tour, ảnh theo điểm; ảnh bìa là ảnh số 1). Tour của đại lý dùng ảnh bìa của tour AA gốc. Link ảnh công khai đi qua CDN; TripPlanner, Booking và cổng đại lý dùng cùng link. — `docs/contracts/catalog.tour.v1.3.json`; `docs/contracts/catalog.tenant_tour.v1.json`; `apps/AA-CIS-App/api/routers/admin_photos.py`
- **Trang Admin › Photos** của CIS: xem số ảnh theo nước, tour thiếu ảnh lên đầu, đồng bộ một nước, ghép ảnh, gán tay hoặc loại ảnh; chỉ vai trò admin và trưởng nhóm content được thao tác. — `apps/AA-CIS-App/api/routers/admin_photos.py`; `apps/AA-CIS-App/api/core/staff_authz.py`
- **Tour làm tay:** nhân viên chọn ảnh bìa và ảnh từng ngày từ thư viện có sẵn, không tải ảnh mới. — `apps/AA-CIS-App/services/content_workspace/images.py`; `docs/implementation-notes/AA-1181.md`
- **Tác giả:** từ S300 CIS đọc tên tác giả / dòng bản quyền có sẵn trong file ảnh, bỏ email, số điện thoại, website; không có thì để trống. Ghi chú thiết kế nói rõ: "không có cột licence, coi như thư viện chỉ chứa ảnh AA có quyền dùng". — `apps/AA-CIS-App/services/photos/credit.py`; `docs/implementation-notes/AA-1181.md`
- **Chữ mô tả ảnh** chính là tên điểm lấy từ tên file. — `apps/AA-CIS-App/services/catalog_http/mapping.py`
- **Ảnh trùng:** S267 đếm 1.919 ảnh là cùng một file chép vào nhiều thư mục tour; nơi đọc đã gộp bản trùng, S3 vẫn giữ đủ. Tổng khoảng 2,95 GB, khoảng 0,08 USD/tháng (số ngày 04/11, chưa kiểm lại). — `docs/audits/2026-11-04-S267-drive-to-s3-trial/README.md`, `estimate.txt`
- **Độ phủ thấp:** danh mục có 14 nước; 7 nước **chưa có thư mục và 0 ảnh**: India (181 tour), Japan (79), Laos (45), Nepal (81), Pakistan (18), Thailand (37), Vietnam (1). Philippines có 113 ảnh nhưng 0/46 tour có ảnh (thư mục là tour nửa ngày của nhà cung cấp, không trùng tên tour trong danh mục); Sri Lanka mới có ảnh cho 2/122 tour. Trên TripPlanner 7/14 ô nước hiện chữ thay ảnh; nhiều tour chưa có ảnh bìa. — `docs/audits/2026-12-01-S300-session/thu-share/page.md` (A2, số đọc 01/12); `docs/audits/2026-12-02-S301-session/l22-prep/README.md` (Row #18); `docs/audits/2026-12-01-S300-uiux-advisory/audit/tripplanner-and-site.md` (F6)
- **Ảnh nhà cung cấp** (khách sạn, dịch vụ) là luồng riêng trong Booking: nhân viên tải lên, mỗi ảnh có ô "quyền dùng" do bộ phận ký hợp đồng bật, CIS chỉ đăng khi ô này bật. Đây là chỗ duy nhất đang quản lý quyền dùng ảnh. — `docs/contracts/supply.hotel.v1.json`; `apps/AA-CIS-App/services/supply_content/photos.py`
- **Đại lý không tải được ảnh tour riêng**; chỗ upload trong CRM là hộ chiếu / tài liệu khách. — `apps/AA-Partner/web/lib/i18n.ts`
- **Ảnh bị loại không bị xoá khỏi S3** (để hoàn tác được); link CIS trả 404 nhưng link CDN đã phát trước đó vẫn mở được. — `apps/AA-CIS-App/docs/context/data-places-settings.md`
- **Câu 13 của chị (02/12):** anh làm mẫu nhập ảnh chuẩn, nhân viên content chọn và nhập (bìa nước, bìa tour, ảnh trong bài). AA-1367 đang ở Backlog, xếp phiên S309; hai việc liên quan: biến trang Photos thành hàng đợi việc theo độ phủ (AA-1315, S312) và ảnh dự phòng cho từng nước (trong AA-1345, S306). — `docs/research/business-owner/answers-2026-12-02.md`; `docs/backlog/tracker/plan.json`
- **Pháp lý:** điều khoản website ghi "ảnh thuộc Adventure Asia hoặc bên cấp phép cho AA"; sổ pháp lý không có mục nào về quyền tác giả ảnh. — `docs/legal/readiness-packet.md` §5; `docs/legal/register.md`

### Rủi ro / chỗ trống

- Repo không có giấy tờ nào chứng minh AA có quyền dùng khoảng 3.232 ảnh trên Drive; bao nhiêu ảnh đã có tên tác giả: **chưa rõ** (cần đếm trên dữ liệu thật).
- Ảnh đi lên trang mang thương hiệu của đại lý; một ảnh không rõ nguồn có thể bị đòi bản quyền ở nhiều trang cùng lúc.
- Thư mục Drive mở cho bất kỳ ai có link; hệ thống phụ thuộc một key Google chỉ-đọc.
- Thêm nước mới phải sửa code; 7 nước chưa có thư mục (trong đó Laos có thẻ Jira CON-31 nhưng chưa có link); Philippines chưa ghép được tour.
- Ảnh có người nhìn rõ mặt (khách, hướng dẫn viên, trẻ em, người dân): repo không có quy tắc nào về sự đồng ý của người trong ảnh.
- Ảnh hết quyền dùng vẫn có thể còn trên mạng qua link CDN cũ; S3 có quy tắc tự xoá cho thư mục ảnh không: **chưa rõ**.
- Chữ mô tả ảnh chỉ là tên file — chưa tốt cho người khiếm thị và SEO.
- Số ảnh bìa trong backlog ("162 → 302 / 892") là số cũ, mẫu số không rõ: **chưa rõ**.
- Ai gửi thư mục ảnh cho 7 nước chưa có (Jira PR-32, comment 10751): **chưa rõ** (xem A6).

### Câu hỏi cần chị Thư quyết

**Quyết định 6 — Ảnh từ nguồn nào được lên sản phẩm, và mỗi ảnh có bắt buộc kèm thông tin quyền dùng không?**
- *Vì sao:* hôm nay hệ thống mặc định mọi ảnh trên Drive là của AA và không ghi giấy phép hay hạn dùng; khi một giấy phép hết hạn sẽ không biết phải gỡ ảnh nào. Mẫu nhập ảnh anh làm cần biết phải có những cột nào. Ảnh có người nhìn rõ mặt cũng chưa có quy tắc.
- *Phương án:* A. Chỉ ảnh AA tự chụp / đã mua, và ảnh nhà cung cấp có đồng ý bằng văn bản; mỗi ảnh bắt buộc 4 ô (nguồn, tác giả, loại giấy phép, hạn dùng), thiếu thì lưu nhưng không đăng. B. Như A nhưng chỉ bắt buộc nguồn và tác giả. C. Thêm ảnh stock miễn phí có giấy phép thương mại và/hoặc ảnh AI có gắn nhãn; giữ cách hiện nay (đọc tác giả từ file nếu có).
- *Đề xuất:* A. Chưa dùng ảnh AI cho tour thật vì khách có thể hiểu nhầm là cảnh thật. Cách "thiếu thông tin thì không đăng" giống Booking đang làm với ảnh nhà cung cấp. Với ảnh đang có: nhân viên content xác nhận nguồn khi rà lại theo mẫu mới. Ảnh có người nhìn rõ mặt: chỉ dùng khi có đồng ý, không thì chọn ảnh khác (cần chị gật thêm ý này).
- *Chặn việc gì:* thiết kế mẫu nhập ảnh và các cột dữ liệu đi kèm; nhập ảnh 7 nước.
- *Ghi chú:* AA-1367 (S309); `shared.place_photo` không có cột licence, `booking.entity_media` có `usage_rights` — `docs/architecture/db-schema-reference.md`; `docs/implementation-notes/AA-1181.md`.

**Quyết định 7 — Ảnh được tổ chức và quản lý theo cách nào: xếp ra sao, ai tải lên, ai duyệt, tải qua đâu?**
- *Vì sao:* xếp theo tour thì một ảnh bị chép nhiều lần (khoảng 1.919 bản trùng), sửa hay gỡ một ảnh phải tìm khắp nơi, và tour mới không tận dụng được ảnh của điểm đã có. Drive đang mở cho ai có link và thêm nước phải sửa code. Đại lý hiện không tải được ảnh; mở cho đại lý thì phải có bước kiểm và điều khoản về quyền ảnh.
- *Phương án:* A. Giữ như nay: Drive, mỗi tour một thư mục. B. Kết hợp: thư viện chung theo nước → điểm đến, mỗi nước có khu ảnh bìa nước, mỗi tour lưu danh sách ảnh đã chọn; chỉ nhân viên content AA tải lên, trưởng nhóm content duyệt; trước mắt vẫn bỏ ảnh vào Drive kèm mẫu nhập, sau đó chuyển sang tải thẳng vào CIS. C. Như B và mở luôn cho đại lý dùng ảnh riêng (chỉ hiện trên trang của đại lý đó, đại lý tự chịu quyền ảnh).
- *Đề xuất:* B. Một ảnh lưu một lần cho một điểm, dùng cho nhiều tour (hệ thống đã chạy kiểu này cho tour làm tay). Giữ luồng ảnh nhà cung cấp trong Booking như hiện nay. Cho đại lý dùng ảnh riêng để sau, khi có đại lý thật hỏi. Khi chuyển sang tải thẳng vào CIS thì gỡ được key Google và không còn thư mục mở cho ai có link.
- *Chặn việc gì:* mẫu nhập ảnh; trang Photos thành hàng đợi việc theo độ phủ; điều khoản ảnh trong hợp đồng đại lý (nếu chọn C).
- *Ghi chú:* AA-1367, AA-1315, AA-1345 — `docs/backlog/tracker/plan.json`; `docs/audits/2026-11-04-S267-drive-to-s3-trial/`. Thời hạn giữ / gỡ ảnh và nước ưu tiên: xem phụ lục A.

---

## 6. Việc khác cần chị Thư quyết luôn

### Tình trạng liên quan

- **Đã làm theo ý chị, chỉ cần báo lại (không hỏi):** câu 9 — lúc ra mắt không thu phí phần mềm, bảng giá 16/11 chỉ để tham khảo; câu 14 — đại lý duyệt bài AI trước khi lên trang của mình; câu 11 — CRM tính tiền theo người dùng, cho phép 1–2 người (chưa làm, AA-1371 xếp S313); câu 8 — nội dung đại lý không gửi sang Jev. — `docs/legal/register.md` mục (c) (master); `docs/audits/2026-12-02-S302-session/jira-posted.md`
- **Chỉ bán FIT đã live trên Dev từ 02/12:** bỏ luật đoàn, bỏ FOC, tắt bán tour ghép đoàn. — `docs/audits/2026-12-02-S302-session/aa1356-fit-live/README.md`
- **Trang Security** (đổi mật khẩu, cài ứng dụng xác thực bằng QR) đã lên CIS ngày 03/12 — đúng chỗ chị báo thiếu ở câu 3. Đã chạy thật 03/12 trên tài khoản của anh: quét QR, nhập sai mã bị từ chối, thay và gắn authenticator đều có dòng audit (đổi mật khẩu chưa thử live). Booking **chưa có** trang này (bản ghi live: "a later slice"). — `docs/adr/0006d-staff-self-service-security.md` (trên master); `docs/audits/2026-12-03-S303-session/aa1366-security-live/README.md`
- **Buổi 30 phút của chị** đã bị dời từ 24/11 và 26/11; đang gác lại tới khi anh chọn tuần, sau khi trang Security (AA-1366) lên. — `docs/backlog/README.md` mục 2
- **Có 48 tour cưỡi voi ngừng bán từ 11/11 và 25 tour chờ trong Review Queue,** không ai phụ trách, không hạn. Tour cưỡi voi theo chính sách 08/10 của chị: giữ nguyên nội dung, người đọc quyết. — `docs/legal/register.md` mục (c)
- **Quản lý đại lý** (tạm ngưng, ngừng hợp tác, khôi phục; giữ dữ liệu 30 ngày, CRM 90 ngày) đã code xong, chạy theo mặc định tạm; câu 15 chị muốn xem demo trước. Chỗ còn hở: trong thời gian rời đi, chủ đại lý chưa tự tải được dữ liệu CRM (sổ pháp lý và DPA 11.1 ghi "planned"; issue AA-1093 đã đóng ở S281 nhưng với phần xoá dữ liệu, không phải phần này). — `docs/legal/register.md` mục (c); `docs/legal/dpa.md` 11.1
- **Mọi mặc định tạm phải xem lại với chị trước go-live / trước đại lý trả tiền đầu tiên** (hạn 15/01/2027). — `docs/ops/calendar.yaml` (OC-103); `docs/ops/go-live/checklist.yaml` (GL-23)

### Câu hỏi cần chị Thư quyết

**Quyết định 8 — Chị giao một nhân viên đọc từng tour đang bị giữ rồi quyết bán hay sửa được không? Người đó là ai?**
- *Vì sao:* 73 tour (48 cưỡi voi + 25 đang chờ) đang ngừng bán, không người phụ trách, không hạn.
- *Phương án:* A. Nhân viên nội dung và vận hành (chị cho tên). B. Chị tự đọc. C. Anh làm tạm tới khi có người.
- *Đề xuất:* A. Số ngày xử lý mỗi tour anh đề xuất, chị đồng ý là được; sửa được trên trang cài đặt. Tour cưỡi voi vẫn theo chính sách 08/10.
- *Chặn việc gì:* Review Queue có người phụ trách và hạn xử lý; các tour này bán lại được.
- *Ghi chú:* câu 12 — `answers-2026-12-02.md`; AA-1368 (S309).

**Quyết định 9 — Xem demo 5 phút phần quản lý đại lý rồi chốt luôn số ngày giữ dữ liệu (30 ngày, CRM 90 ngày)?**
- *Vì sao:* câu 15 là câu duy nhất chị chủ động muốn xem trước khi quyết; hiện đang là mặc định tạm.
- *Phương án:* A. Xem demo xong đồng ý như đang chạy. B. Xem demo rồi đổi số ngày. C. Để lần sau.
- *Đề xuất:* A. Nói rõ chỗ còn hở (đại lý chưa tự tải được dữ liệu CRM khi rời đi; hiện AA nhắc đại lý xuất dữ liệu trước khi kết thúc hợp tác). Luật sư vẫn đọc lại các mốc ngày này.
- *Chặn việc gì:* dòng "quản lý đại lý" trong sổ pháp lý chuyển từ mặc định tạm sang quyết định của chị; danh sách xem lại trước go-live ngắn đi.
- *Ghi chú:* `docs/legal/register.md` mục (c); DPA 11.1 / điểm C7 — `docs/legal/dpa.md`; AA-1093.

**Quyết định 10 — Làm luôn buổi 30 phút ngay sau họp không, và ai là "người thứ hai" khi một việc cần hai người duyệt?**
Buổi 30 phút gồm: chị quét mã QR cài ứng dụng xác thực cho tài khoản CIS; tự duyệt một bản giá tay trong Booking; duyệt tài khoản ngân hàng thử SUP-000019 (dữ liệu thử). Người thứ hai: dùng để đăng tour nhập tay qua bước duyệt và rút lại bản giá chị vừa tự duyệt — không được dùng tài khoản thử.
- *Vì sao:* chị là người duy nhất làm được các bước này; 4 việc (3 ở "In Review", 1 ở "Todo") chỉ đóng được trong phiên đăng nhập của chị hoặc khi có người duyệt thứ hai. Hai công tắc "cần hai người" chỉ bật được khi có một người thật thứ hai.
- *Phương án:* A. Làm ngay sau họp (chị cầm điện thoại có ứng dụng xác thực); hôm nay chị là người duyệt thứ hai cho một tour nhập tay anh tạo, lâu dài giao nhân viên nội dung và vận hành. B. Hẹn một ngày trong tuần sau, người thứ hai như A. C. Để tới trước khi có đại lý pilot.
- *Đề xuất:* A, trang Security đã chạy thật trên tài khoản của anh (03/12). Lưu ý: code Booking trên `main` cho chị tự duyệt mà chưa đòi mã xác thực (mục 2 bước 3), nên lần tự duyệt hôm nay là bằng chứng quy trình, chưa phải bằng chứng "tự duyệt có mã". Buổi họp gặp trực tiếp hay online đều làm được.
- *Chặn việc gì:* đóng bằng chứng tự duyệt giá và việc chị duyệt bản giá; đăng tour nhập tay qua bước duyệt; bật xác thực 2 lớp cho admin CIS và Booking, rồi áp thay đổi hạ tầng tương ứng.
- *Ghi chú:* AA-1189 (proof 2), AA-1158, AA-1148, AA-1111, Infra #935; PR-32 mục 3 — `docs/backlog/README.md` mục 2; `docs/adr/0006d-staff-self-service-security.md`.

### Phụ lục A — Xác nhận nhanh (không tính vào 10 quyết định; đề xuất sẵn, chị gật hoặc sửa)

| # | Nội dung | Đề xuất | Ghi chú / nguồn |
|---|---|---|---|
| A1 | Các con số kinh doanh đang chạy theo mặc định tạm: giảm giá cho đại lý theo hạng 0 / 3 / 6 %; giá bán lẻ gợi ý = net + 25 %; hạn mức AI theo gói chỉ dừng mềm, không tính thêm tiền; "Powered by AA" mặc định tắt; 10 giá trị mặc định của CRM | Đồng ý tất cả như đang chạy; admin sửa được, không cần code | Jira PR-26 comment 10636; AA-1066; OC-103 / GL-23 |
| A2 | Thư mục Drive nghiên cứu của chị đang để "ai có link cũng xem được" | Chuyển sang "chỉ người được mời" ngay trong buổi (1 phút); repo đã có bản chữ các file cần dùng | `docs/backlog/README.md` mục 2 (S302 c) |
| A3 | Chị làm người trực thứ hai, hẹn buổi diễn tập sự cố 1 giờ và buổi ký bộ ISMS trước dữ liệu thật | Chỉ xác nhận vai trò; ngày chốt khi có ngày pilot | AA-1110, AA-1166 |
| A4 | Giữ / gỡ ảnh | Ảnh hết quyền dùng gỡ khỏi trang ngay và xoá hẳn sau 30 ngày; ảnh bị loại vì xấu/sai giữ để khôi phục; ảnh riêng của đại lý (nếu có sau này) theo quy trình xoá dữ liệu đại lý | `apps/AA-CIS-App/docs/context/data-places-settings.md` |
| A5 | Nước bổ sung ảnh trước | Theo thị trường pilot và 15 tour ưu tiên (Quyết định 5), sau đó lần lượt 7 nước chưa có ảnh (India, Nepal, Japan, Laos, Thailand, Pakistan, Vietnam — xếp theo số tour); Philippines có ảnh nhưng chưa ghép tour, Sri Lanka 2/122 | GL-09; S300 `thu-share/page.md` A2; S300 F6 |
| A6 | Ai gửi thư mục ảnh cho 7 nước chưa có | Chị cho biết người gửi | Jira PR-32 comment 10751 |
| A7 | Điều khoản "lỗi giá" đang nháp trong Booking chờ chị duyệt (câu 7 chị ghi "Task PR-33") | Chị xem trong buổi 30 phút (Quyết định 10) | `apps/AA-Booking/CONTEXT.md`; `answers-2026-12-02.md` câu 7 |
| A8 | Câu 6 chị chưa trả lời — 5 quy tắc pháp lý khởi điểm đang chạy: (1) AA chỉ bán cho đại lý, không bán cho khách lẻ, không dùng dữ liệu khách của đại lý để tiếp thị; (2) đại lý quản lý dữ liệu khách của mình, AA chỉ xử lý theo yêu cầu; (3) dữ liệu lưu ở Mỹ, chỉ lưu ở châu Âu khi hợp đồng đòi và có tính phí; (4) đại lý là bên tổ chức tour, AA cung cấp tour và thông tin nhà cung cấp; (5) hợp đồng ghi "giá chưa gồm thuế", gửi kế toán trang câu hỏi thuế trước hoá đơn đầu tiên cho đại lý nước ngoài, phí phần mềm và tiền tour hai loại hoá đơn | Giữ như đang chạy; luật sư đọc câu chữ cùng bộ hồ sơ (Quyết định 2) | `docs/legal/register.md` mục (c) (dòng "five starting legal rules"); ADR 0019 b1, b9, b11, b12, b17; S300 `decisions.json` |
| A9 | Phụ lục hợp đồng với reseller AWS cho việc chuyển thanh toán (billing transfer): 6 điểm bổ sung đã soạn, hạn gửi 30/11 đã qua (lịch vận hành OC-021). Chuyển thanh toán đã chạy từ 01/12 | Chị gửi 6 điểm bổ sung cho reseller rồi ký; nếu chị muốn, anh soạn sẵn tin gửi | `docs/ops/calendar.yaml` OC-021 (AA-1004, S295) |

---

## 7. Tóm tắt quyết định (anh điền trong buổi họp)

| # | Câu hỏi | Đề xuất | Chị chọn | Ghi chú |
|---|---|---|---|---|
| 1 | Công ty nào ký hợp đồng với đại lý và xuất hoá đơn; kế toán nào trả lời câu hỏi thuế | A — công ty đang vận hành adventure.asia; chị cho tên, địa chỉ, tên kế toán | | |
| 2 | Luật sư nào đọc bộ hợp đồng, đọc khi nào | A — một lần cả bộ, trước dữ liệu thật / tiền thật đầu tiên; chọn luật sư sau Quyết định 1 | | |
| 3 | Hai điều khoản chưa chặn (lễ sát ngày, phụ thu tỷ giá) | A trong lúc chưa có đại lý thật, B (hệ thống chặn) trước đại lý trả tiền đầu tiên | | |
| 4 | 3 mặc định còn lại của quy trình B2B mới (chờ nhà cung cấp, giá cuối, cọc / phí huỷ) | A — đồng ý cả 3, luật sư đọc cùng phụ lục thương mại | | |
| 5 | Ngày pilot, thị trường pilot, 15 tour ưu tiên, hạn mức AI thư pilot | B — tháng dự kiến cho pilot + chị đánh dấu 15 tour | | |
| 6 | Nguồn ảnh được dùng + thông tin quyền dùng bắt buộc | A — ảnh AA / đã mua / nhà cung cấp có văn bản; bắt buộc 4 ô, thiếu thì không đăng | | |
| 7 | Cách tổ chức và quản lý ảnh | B — thư viện theo nước → điểm, content AA tải, trưởng nhóm duyệt, Drive + mẫu nhập rồi chuyển vào CIS | | |
| 8 | Nhân viên đọc tour bị giữ | A — nhân viên nội dung và vận hành (chị cho tên) | | |
| 9 | Demo quản lý đại lý, chốt số ngày giữ dữ liệu | A — xem demo, đồng ý như đang chạy | | |
| 10 | Buổi 30 phút + người duyệt thứ hai | A — làm ngay sau họp; hôm nay chị duyệt, lâu dài nhân viên | | |
| A1–A9 | Phụ lục A (xác nhận nhanh) | Như bảng phụ lục A | | |

---

## 8. Nguồn

Pháp lý và hợp đồng
- `docs/legal/register.md` (mục (b) nhà cung cấp, mục (c) quyết định / mặc định tạm; bản trên master mới hơn bản ở nhánh tính năng)
- `docs/legal/pilot-contract-set.md`
- `docs/legal/dpa.md`, `docs/legal/dpa-annex-1-processing.md`, `docs/legal/dpa-annex-3-subprocessors.md`
- `docs/legal/readiness-packet.md`
- `docs/legal/tenant-ai-schedule.md`
- `docs/legal/vn-cross-border-transfer-dossier.md`

Quyết định kiến trúc
- `docs/adr/0019-b2b-only-ecosystem-model.md`
- `docs/adr/0010-aa-partner-app.md`
- `docs/adr/0005-pricing-and-supplier-rates.md`, `docs/adr/0005b-price-versions.md`
- `docs/adr/0006d-staff-self-service-security.md`
- `docs/architecture/data-standards/02-data-management.md`
- `docs/ecosystem-architecture.md` (§4.5)

Chủ doanh nghiệp và phiên S302 / S303
- `docs/research/business-owner/README.md`, `answers-2026-12-02.md`, `pr33-b2b-pipeline.md`
- `docs/audits/2026-12-01-S300-session/thu-share/page.md` (A2), `docs/audits/2026-12-01-S300-session/thu-share/page/decisions.json` (nội dung 15 câu)
- `docs/audits/2026-12-02-S301-session/l22-prep/README.md` (Row #18, Philippines)
- `docs/sessions/2026-11-17-S283-audits-ai-spend-controls-addons-delivery.md`
- `docs/audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md`
- `docs/audits/2026-12-02-S302-session/thu-answers-verify/README.md`
- `docs/audits/2026-12-02-S302-session/aa1356-fit-live/README.md`
- `docs/audits/2026-12-02-S302-session/jira-drafts.md`, `jira-posted.md`, `state-snapshot.md`
- `docs/audits/2026-12-03-S303-session/aa1366-security-live/`
- `docs/sessions/2026-12-02-S302-pr33-thu-answers-gates-kit-scale.md`, `docs/sessions/2026-12-02-S301-22-asks-defaults-ux-confirm-usd.md`
- `.tmp-session/S303-checklist.md` (checklist phiên, không nằm trong git)
- Lịch sử merge `origin/main` 03/12: CIS #1801, #1803, #1804, #1805; Booking #392, #393; Partner #461, #464; nhánh chưa merge AA-Partner `feat/aa-1372-studio-approve`

Kế hoạch và vận hành
- `docs/backlog/README.md`, `docs/backlog/tracker/plan.json`
- `docs/ops/go-live/checklist.yaml` (GL-09, GL-16, GL-18, GL-19, GL-20, GL-23)
- `docs/ops/calendar.yaml` (OC-103)

App
- `apps/AA-Booking/CONTEXT.md` (mục Administrator MFA, Business-owner self-approval, Supplier requests before the agency quotes), `apps/AA-Booking/backend/app/auth/self_approval.py`, `apps/AA-Booking/backend/app/auth/admin_mfa.py`
- `apps/AA-Partner/CONTEXT.md`, `apps/AA-Partner/web/lib/i18n.ts`, `apps/AA-Partner/web/app/(studio)/legal/partner-terms/terms.messages.ts`
- `apps/AA-Website/CONTEXT.md`, `apps/AA-Website/site/terms.html`, `apps/AA-Website/site/privacy.html`
- `apps/AA-CIS-App/services/photos/sync.py`, `match.py`, `credit.py`
- `apps/AA-CIS-App/services/content_workspace/images.py`, `apps/AA-CIS-App/services/catalog_http/mapping.py`, `apps/AA-CIS-App/services/supply_content/photos.py`
- `apps/AA-CIS-App/api/routers/admin_photos.py`, `apps/AA-CIS-App/api/core/staff_authz.py`
- `apps/AA-CIS-App/docs/context/data-places-settings.md`, `docs/implementation-notes/AA-1181.md`

Dữ liệu và hợp đồng dữ liệu
- `docs/architecture/db-schema-reference.md` (shared.place_photo, booking.entity_media, catalog views)
- `docs/contracts/catalog.tour.v1.3.json`, `docs/contracts/catalog.tenant_tour.v1.json`, `docs/contracts/catalog.http.v1.openapi.yaml`, `docs/contracts/supply.hotel.v1.json`
- `docs/audits/2026-11-04-S267-drive-to-s3-trial/README.md`, `estimate.txt`
- `docs/audits/2026-12-01-S300-uiux-advisory/audit/tripplanner-and-site.md` (F6)

Jira (tham chiếu, không đọc trực tiếp trong phiên soạn): PR-33 comment 10753 (5 mặc định), PR-32 comment 10751 (thư mục ảnh), PR-26 comment 10636 (mặc định CRM), PR-25 (price setup).

## Trang họp (artifact) và rà soát bổ sung 03/12

- Trang quyết định: https://claude.ai/artifact/GFUpbZYPJjyjGNrWxeZV4e (tiêu đề "Họp với Ms.Thư ngày 4/12/2026"; lựa chọn, ghi chú, Chốt / Hoãn lưu vào database của artifact).
- Nguồn sinh trang: `page/` (`data.py` nội dung gốc, `overlay.py` áp kết quả rà soát, `build.py` sinh `index.html`, `links.py` đổi đường dẫn repo thành link GitHub và kiểm file còn tồn tại).
- Rà soát 03/12 (`page/gap-items.json`, 5 agent đối chiếu 22 mục sheet "Open asks", 15 câu trả lời 02/12 + 36 câu 20/10, Jira PR/KAN/CON, vấn đề kỹ thuật): 17 bản sửa, 10 quyết định mới D14–D23, 12 xác nhận nhanh A12–A23; D8 chuyển thành xác nhận nhanh A0 (câu 12 đã trả lời).
- Trang có 24 quyết định và 25 xác nhận nhanh; 10 mục gắn "Chốt hôm nay": D1, D14, D2, D4a, D4c, D11, D5, D7, D12, D10.
- Sheet "Open asks" lệch với câu trả lời 02/12 ở dòng 2, #5, #6, #11, #12, #14, #16: tech lead sửa trước khi gửi link sheet.
