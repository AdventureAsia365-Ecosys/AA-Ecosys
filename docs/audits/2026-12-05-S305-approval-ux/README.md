# Đề xuất: quy trình duyệt đơn giản, trực quan hơn

> Trang đọc (artifact riêng tư): https://claude.ai/artifact/44FfeQUhhFzhev98GaQEAz · Nguồn: workflow tư vấn S305 (đọc B2B desk, maker-checker, Review Queue; nghiên cứu; 3 phương án; giám khảo; tổng hợp).

*Bản tư vấn này chỉ dựa trên việc đọc code. Tôi không kiểm gì trên Dev, không sửa file nào, không gọi dịch vụ trả phí. Tôi đã đọc lại code để xác nhận 3 điểm chính: báo giá cuối chỉ được tạo khi giữ chỗ còn hiệu lực (`final_quote.py` L397); phí huỷ được miễn qua `free_cancel` (`cancellation.py` L18-19, L390); tham số 8% có trần 8 và được ghi chú là thuộc "legal register" (`policy_params_supplier_requests.py` L120-133).*

## 1. Tóm tắt

- **Bỏ hẳn câu "giá tăng quá 8% được huỷ miễn phí", cả câu chữ lẫn logic, với báo giá mới.** Làm được an toàn vì giá cuối từ DMC luôn đến khi đại lý còn đang giữ chỗ, tức là trước khi họ chốt. Nhả giữ chỗ vốn không mất phí, nên quyền huỷ 8% chỉ là một lối thoát thứ hai, thừa.
- **Luồng mới:** DMC báo giá → hệ thống tự áp giá → báo đại lý "giá cũ → giá mới, chênh +X USD (+Y%)". Đại lý bấm **Keep and confirm** hoặc **Let the hold go**. Không có câu chữ pháp lý nào.
- **Người duyệt chỉ xử lý ngoại lệ:** DMC trễ, DMC từ chối, giá dưới sàn, câu hỏi của đại lý. Cùng một việc thì làm hàng loạt, và hệ thống báo kết quả từng mục.
- **Sửa ngay trên các trang đang dùng**, chưa làm trang mới: B2B desk, My work, Pricing › Policy, thẻ giá trong CRM. Hộp việc chung nhiều app và link cho DMC tự trả lời để giai đoạn 2.
- **Lọc dữ liệu khách theo danh sách được phép (allow-list) ở cả hai chiều.** Chiều đi DMC: không tên khách, không tên hay mã tham chiếu của đại lý. Chiều về đại lý: không giá net, không tên hay liên hệ DMC, không ghi chú của DMC. Mỗi lần chia sẻ đều ghi sổ.
- **Số click giảm:** booking có 2 DMC hiện tốn khoảng 14 click của nhân viên, sau khi sửa còn khoảng 4-6.
- **Khối lượng:** khoảng 13 lát, mỗi lát 1 PR. Phần B2B lõi mất khoảng 2 phiên Ultracode, hoặc 3-4 phiên thường.

## 2. Hiện trạng: người duyệt đang phải làm gì, đau ở đâu

**B2B desk (Booking › Operations › B2B desk)**
- **Ghi câu trả lời của DMC:** khoảng 4 click cộng gõ phím cho mỗi yêu cầu (`SupplierRequestsTab.tsx`).
  - Dòng chỉ hiện mã `SR-000009`, không nói đang hỏi gì: không tên tour hay khách sạn, không ngày, số đêm, số khách, không giá hiện tại. Hàm `supplierRequestsApi.get` trả đủ các mục này nhưng chưa trang nào gọi.
  - Khi chọn "Confirmed at a new net", hộp thoại không cho xem trước đại lý sẽ thấy giá thay đổi thế nào.
- **Nhãn "Ready for AA to confirm" sai người** (`SupplierGateTab.tsx:142`). Đây là pill xanh không có nút. Người chốt thật là đại lý, từ CRM, nên nhãn làm nhân viên tưởng mình phải làm gì đó.
- **Câu 8% hiện ở 3 nơi:** dòng trạng thái desk ("The agency may cancel at no charge", `SupplierGateTab.tsx:130-136`), thẻ `BuilderAaFinal` trong CRM (`freeCancelText`), và i18n CRM (`i18n.ts:2421/2440` cùng bản VI `:5326/:5345`, sự kiện chuông `aa_free_cancel`).
- **Nhập trùng:** DMC đã nói "yes" ở tab Supplier requests, nhưng nhân viên vẫn phải bấm Accept lại cùng dòng đó ở tab On request. Có dòng còn bị đẩy sang trang thứ ba (`/cases/{code}?tab=suppliers`).
- **Duyệt giá dưới sàn** (`AgencyBookingsTab.tsx`): 1 click, không hộp xác nhận. Lý do giảm giá nằm trong tooltip. Không thấy tour, ngày, số khách, biên lợi nhuận, nên người duyệt bấm gần như mù.
- **Không chọn hàng loạt, không tìm kiếm.** Cả 5 bảng không có chọn nhiều dòng và đều để `searchable={false}`. Muốn nhắc 10 DMC trễ là 10 lần bấm riêng.
- **Một việc mang 3 tên trên 3 tab:** "Waiting for supplier", "1 line waits for suppliers", "On request". Thêm nhiều từ chuyên môn: net, hold, SLA, allotment, `SB-…`, "Ref 7f3a…".
- **Dữ liệu test lẫn với việc thật.** Các truy vấn của desk không lọc `is_synthetic` (`desk.py`, `supplier_requests.py`, `gate_desk.py`, `desk_bookings.py`), nên dòng E2E `E2E-<run>` của đại lý test hiện chung. Yêu cầu bị thay thế (`superseded`) cũng làm đầy filter "All".
- **Tab và ô số không khớp nhau.** Tab Supplier requests và Waiting for suppliers không có số đếm. My work chỉ đếm `b2b_on_request` và không có ô nào cho DMC trễ.

**Việc duyệt hai người (maker-checker)**
- **Pricing › Policy:** một trang dài khoảng 15 mục, không có bộ lọc "chỉ việc chờ duyệt", người duyệt phải cuộn tìm pill vàng. Mỗi dòng hiện khoá thô (vd. `final_quote_free_cancel_increase_pct`) và nhãn "Not enforced yet". Không duyệt hàng loạt được.
- **Thay đổi Policy và lịch phí huỷ B2B không có ô trên My work.** Không ai mở trang thì không ai biết đang có việc chờ.
- **Duyệt phiên bản giá:** khoảng 5 click mỗi phiên bản. Dòng hiện mã tour thay vì tên tour.
- **Ba hộp việc rời nhau:** My work của Booking, `/admin/my-work` của CIS, "Needs you" của CRM. Hộp thoại xác nhận mỗi nơi viết một kiểu.

**CIS Review Queue** (để sau, không thuộc luồng B2B)
- Trong drawer không có Approve, Reject hay Next.
- Lý do giữ bài là mã thô (`UNSUPPORTED_NUMBER`), phải rê chuột mới thấy giải thích.
- Chỉ có thao tác hàng loạt "Regenerate". 48 tour bị giữ theo policy phải duyệt từng cái.

## 3. Quy trình mới cho một booking B2B từ đầu tới cuối

1. **Đại lý** dựng báo giá và đặt giữ chỗ trong CRM trip builder. Không đổi, 1 click.
2. **Hệ thống** lọc dữ liệu theo allow-list chiều đi, rồi tạo một yêu cầu cho mỗi DMC và gửi mail. Nhân viên 0 click.
3. **DMC** trả lời qua mail, ở giai đoạn 1.
4. **Nhân viên** mở drawer "Record answer" và thấy ngay đang hỏi gì cùng giá hiện tại.
   - DMC đồng ý đúng như hỏi: chọn "Confirmed as asked", 2 click.
   - DMC đổi giá: chọn "Confirmed, new price", nhập số tiền, xem trước dòng "Agency will see: 1,240 → 1,310 USD (+70, +5.6%)", rồi lưu. Khoảng 3 click.
   - Có nút "Save and next" để mở ngay yêu cầu trễ tiếp theo.
5. **Hệ thống** tự chấp nhận dòng dịch vụ khi DMC đã xác nhận đủ mọi mục, nên nhân viên không phải Accept lại (trước 2 click, nay 0).
6. **Hệ thống** tự áp giá cuối và báo đại lý qua chuông, mail và thẻ "Price updated": giá cũ → giá mới, ±USD, ±%. Không câu 8%, không câu huỷ. Sau khi đổi giá, giữ chỗ còn hiệu lực ít nhất N giờ để đại lý kịp quyết.
7. **Đại lý** bấm **Keep and confirm** hoặc **Let the hold go** (miễn phí vì chưa đặt), hoặc **Ask AA** nếu có câu hỏi. 1 click.
8. **Hệ thống** cho tiền cọc và hạn cọc theo điều khoản của DMC, nếu không có thì lấy mặc định ở Policy. Mọi bước được ghi lên dòng thời gian của booking.
9. **Nhân viên chỉ nhận ngoại lệ:**
   - DMC trễ: chọn tất cả rồi "Remind selected", 2 click cho cả nhóm.
   - DMC từ chối: tìm phương án khác.
   - Không liên lạc được DMC (không có e-mail, hoặc gửi mail lỗi).
   - Giá dưới sàn: người thứ hai duyệt, xem đủ dữ liệu trong drawer.
   - Đại lý bấm "Ask AA".
   - Đại lý chưa trả lời sau N ngày.

Tổng cộng, booking có 2 DMC từ khoảng 14 click xuống khoảng 4-6. Khi có link cho DMC tự trả lời ở giai đoạn 2, đường suôn sẻ còn 0 click của nhân viên.

## 4. Các màn hình chính

**A. B2B desk (giữ trang cũ, sửa dần)**
- **Hàng ô số:** On request · Waiting for supplier · **Supplier overdue** (mới) · Due soon · Departures at risk. Bấm vào ô thì lọc tab tương ứng. Tab nào cũng có số đếm, và có test bảo đảm ô, tab và danh sách cho ra cùng một số.
- **Thanh công cụ:** ô tìm theo đại lý, tour, mã; các chip trạng thái; công tắc "Show test data" (mặc định tắt). Chọn dòng thì hiện thanh hàng loạt.
- **Mỗi dòng yêu cầu DMC:**
  - dòng đậm: tên DMC;
  - dòng thứ hai: "Tour X · 12 Mar · 3 nights · 2 adults";
  - dòng xám nhỏ: đại lý · mã;
  - chip hạn ("in 5 h", hoặc "2 h late" màu đỏ);
  - một nút chính.
- **Drawer bên phải** cho Record answer: 3 thẻ lựa chọn lớn, hộp xem trước giá, chân cố định với Save · Save and next.
- **Bookings waiting:** mỗi booking có thanh bước Asked suppliers → Supplier answered → Waiting for agency → Booked. Bấm vào thì hiện dòng thời gian của booking.

**B. Thao tác hàng loạt**
- Dùng `DataTable` của kit, vốn đã có `enableSelection` và `bulkActions`. Không phải sửa kit core.
- Máy chủ kiểm lại từng mục: không cho tự duyệt, trạng thái phải chưa đổi.
- Kết quả hiện từng mục, ví dụ "5 approved, 1 skipped: you made it", kèm link tới mục bị bỏ qua.

**C. Trạng thái dễ hiểu: nhãn nói rõ tới lượt ai**

| Nhãn trên UI | Ý nghĩa |
|---|---|
| Waiting for supplier | Đã hỏi DMC, chưa tới hạn trả lời |
| Supplier overdue | DMC quá hạn, cần nhắc |
| Supplier confirmed | DMC đồng ý, giá giữ nguyên |
| Confirmed, new price | DMC đồng ý nhưng đổi giá; hệ thống đã tự áp giá và báo đại lý |
| Waiting for agency | Thay "Ready for AA to confirm"; AA không phải làm gì |
| Booked / Released by agency | Đại lý đã chốt / đã nhả giữ chỗ |
| Waiting for you | Bạn là người duyệt thứ hai |
| Waiting for a second person | Bạn là người tạo nên không tự duyệt được |
| Sent back | Bị trả lại kèm lý do |
| Takes effect on {date} | Thay "Scheduled" |
| Not active yet | Thay "Not enforced yet" |

Đổi từ ngữ: "net" thành "supplier price", "SLA" thành "Answer due". Mã `SR-…` và `SB-…` chỉ hiện ở dòng xám.

**D. Thẻ "Price updated" trong CRM**
- Giá cũ gạch ngang → giá mới, chip "+70 USD (+5.6%)" màu vàng hoặc "-40 USD (-3.1%)" màu xanh.
- Nút **Keep and confirm** · **Let the hold go** · **Ask AA**.
- Sự kiện chuông đổi tên `aa_free_cancel` → `aa_price_changed`, có chữ EN và VI.

**E. My work và Policy**
- **Ô mới trên My work:** "Supplier answers overdue", "Policy changes to approve", "Cancellation fee changes to approve".
- **Pricing › Policy:**
  - Thêm bộ lọc "Waiting for you".
  - Nhãn dễ đọc lên trước, khoá thô chỉ hiện khi bật "Show technical keys".
  - Duyệt hàng loạt được.

**F. Link cho DMC tự trả lời (giai đoạn 2)**
- Trang công khai, không cần đăng nhập, mở tốt trên điện thoại, có 3 lựa chọn: Confirm · Confirm with new price · Decline.
- Token dùng một lần, có hạn. Mở link không thay đổi gì; chỉ khi bấm nút mới ghi câu trả lời. Nhờ vậy bộ quét mail tự mở link cũng vô hại.

## 5. Phần nào tự động, phần nào người duyệt, vì sao

**Tự động** (vì lặp lại và theo quy tắc):
- Gửi yêu cầu cho DMC sau khi lọc dữ liệu.
- Nhắc DMC theo lịch (khoảng cách nhắc sửa được ở Policy).
- Áp giá cuối và báo đại lý (quyết định D4b).
- Tự chấp nhận dòng khi DMC xác nhận đủ mọi mục.
- Cọc và hạn cọc theo điều khoản DMC (D4c).
- Ẩn dữ liệu test.
- Đếm số cho ô và tab.
- Ghi dòng thời gian và sổ chia sẻ dữ liệu.

**Người duyệt hoặc người quyết:**
- **Ghi câu trả lời DMC gửi qua mail hoặc điện thoại:** DMC trả lời bằng chữ tự do. Việc này chỉ giảm hẳn khi có link ở giai đoạn 2.
- **Giá dưới sàn:** đụng tới tiền, theo maker-checker nên người tạo không được tự duyệt.
- **Thay đổi Policy, FX, phí huỷ, rate card:** luôn cần người thứ hai. Chủ doanh nghiệp không bao giờ được tự duyệt các mục này.
- **Giữ hay nhả giữ chỗ:** quyết định thương mại của đại lý.
- **DMC từ chối, câu hỏi "Ask AA":** cần phán đoán.
- **Ghi chú tự do của DMC:** người xem trước khi cho đi tiếp. Mặc định ghi chú chỉ nhân viên thấy.
- **Cho DMC biết tên hoặc hộ chiếu khách:** để giai đoạn 2, thành một bước "Send rooming list" riêng, chỉ sau khi đã chốt và chỉ cho dịch vụ thật sự cần.

## 6. Lộ trình theo lát (mỗi lát 1 PR)

| # | Lát | Repo | Xong khi |
|---|---|---|---|
| 0 | Sửa ADR 0005b d11 và ghi mục "legal register" cho tham số 8% (code ghi chú là root ADR 0023, nhưng file này có thể chưa có: kiểm rồi tạo) | gốc | ADR merge |
| 1 | Bỏ quyền huỷ 8% với báo giá mới. Ẩn tham số nhưng giữ lịch sử. Thêm "decision window" N giờ (sửa được). Đổi chữ trên desk. Đổi event thành `aa_price_changed`. Giữ trường `free_cancel` (luôn false) thêm 1 bản để CRM cũ không vỡ. Dòng cũ đã có `free_cancel` thì giữ. **Cần review độc lập** | Booking | Test: giá tăng 20% → `free_cancel` false. Booking cũ có cờ vẫn huỷ với phí 0. CI grep không còn câu "cancel at no charge" |
| 2 | Thẻ "Price updated" trong CRM, xoá `freeCancelText` cùng các khoá i18n EN/VI. **Merge cùng đợt với lát 1** | CRM | Playwright cho giá tăng và giá giảm, không còn chữ huỷ ở cả hai ngôn ngữ |
| 3 | Ẩn dữ liệu test và yêu cầu bị thay thế, thêm công tắc "Show test data" | Booking | Mặc định 0 dòng `E2E-`; bật công tắc thì thấy |
| 4 | Một việc nhập một lần: tự chấp nhận dòng khi DMC xác nhận đủ; nhãn "Waiting for agency"; bỏ link đẩy sang tab khác. **Cần review** | Booking | E2E: DMC xác nhận rồi đại lý chốt, không cần nhân viên Accept. Xác nhận một phần thì vẫn chờ |
| 5 | Drawer Record answer: thấy đang hỏi gì, xem trước giá (endpoint chạy thử), Save and next | Booking | Giá xem trước bằng giá lưu thật. 2 click cho "Confirmed as asked" |
| 6 | Tìm kiếm, số đếm trên tab, ô "Supplier overdue", nhắc và rút hàng loạt, kết quả từng mục | Booking | Nhắc 3 dòng, trong đó 1 dòng vừa được trả lời → "2 reminded, 1 skipped". Test số đếm khớp nhau |
| 7 | Drawer giá dưới sàn (`ChangeDiff`, biên lợi nhuận, lý do hiện bằng chữ) và duyệt hàng loạt | Booking | Tự duyệt trả 403, kể cả khi duyệt hàng loạt |
| 8 | Dòng thời gian booking (`TraceTimeline`) | Booking | Sự kiện đúng thứ tự trong một lần chạy E2E |
| 9 | Allow-list hai chiều (mỗi chiều một hàm; guard test `AGENCY_FIELDS` song song với `SUPPLIER_FIELDS` sẵn có), sổ chia sẻ (migration `bk-NNN`), drawer "What the supplier saw / What the agency saw". **Cần review** | Booking | Mail chụp lại không có tên khách hay mã đại lý. `GET /holds/{id}` không có net, tên DMC, ghi chú DMC. Mỗi mail một dòng sổ |
| 10 | Ô My work mới, bộ lọc "Waiting for you" trên Policy, nhãn dễ đọc, duyệt hàng loạt | Booking | Thay đổi chờ duyệt hiện cho người duyệt, không hiện cho người tạo |
| 11 | Bộ E2E đầy đủ (mục 7), ảnh và dữ liệu DB lưu vào `docs/audits/` | Booking + CRM | Mọi ca xanh, có bằng chứng |
| 12 | CIS Review Queue: Approve/Reject/Next trong drawer, lý do viết thành câu, duyệt hàng loạt các bài bị giữ theo policy, ẩn dữ liệu test | CIS | 48 tour policy duyệt một lần, có kết quả từng mục |

- **Thứ tự:** lát 0+1+2 đi trước, cùng đợt. Lát 3, 6, 8 nhỏ, chạy song song được. Lát 4, 9 đi tuần tự và qua review. Lát 11 chạy sau cùng.
- **Ước lượng:** lát 0-11 khoảng 2 phiên Ultracode, hoặc 3-4 phiên thường. Lát 12 thêm khoảng 0,5-1 phiên.
- **Giai đoạn 2** (chỉ làm khi desk đã sửa xong mà duyệt vẫn chậm): hộp việc chung nhiều app (kiểm trước API các app có nhận chung token staff không), link cho DMC tự trả lời (review bảo mật; WAF nếu cần thì báo giá tiền trước), bước rooming list.

**Bộ E2E đầy đủ** (Dev, đại lý test):
- giá giữ nguyên, giá tăng, giá giảm;
- DMC từ chối;
- DMC trễ rồi nhắc hàng loạt;
- không có e-mail DMC;
- đại lý nhả giữ chỗ sau khi giá tăng (phí 0);
- cửa sổ quyết định che được việc giữ chỗ hết hạn;
- giá dưới sàn do người thứ hai duyệt, người tạo bị từ chối (cả khi duyệt hàng loạt);
- lô hàng loạt trộn mục hợp lệ, mục của chính mình và mục đã cũ;
- kiểm quyền riêng tư cả hai chiều trên mail và payload;
- booking cũ có `free_cancel` vẫn huỷ với phí 0;
- ẩn và hiện dữ liệu test.

## 7. Rủi ro và cách giảm

- **Giá sai tới tay đại lý.**
  - Xem trước giá trong drawer phải dùng đúng phép tính của `final_quote.py`, có test so khớp.
  - DMC trả lời bằng ngoại tệ khác thì quy đổi theo tỷ giá FX đã duyệt.
  - Không deploy các lát đụng tiền (1, 4) khi `booking.job` còn job (DM-11.4).
- **Tự chấp nhận nhầm:** chỉ khi DMC xác nhận đủ mọi mục. Có dòng audit "accepted by supplier confirmation". Admin vẫn có quyền ghi đè, kèm lý do.
- **Duyệt hàng loạt làm yếu maker-checker:** máy chủ kiểm lại từng mục (người tạo, danh sách mục chủ doanh nghiệp được tự duyệt, phiên bản dữ liệu), không tin danh sách client gửi lên.
- **Lộ dữ liệu khách sang DMC:**
  - Dùng allow-list theo trường có cấu trúc, không dùng block-list.
  - Ghi chú tự do của đại lý không bao giờ gửi thô: lọc bỏ số điện thoại, e-mail, số giống hộ chiếu, rồi cho nhân viên xem trước.
  - Tên và hộ chiếu chỉ gửi ở bước rooming list.
- **Lộ thông tin DMC sang đại lý:** giá net, biên lợi nhuận, tên, mã và liên hệ DMC, ghi chú DMC đều nằm lại trong Booking. Có guard test.
- **CRM bản cũ vỡ:** giữ trường `free_cancel` và `increase_pct` (luôn false) thêm một bản, sau đó mới xoá.
- **Pháp lý:**
  - Quy tắc 8% đến từ luật du lịch trọn gói EU/UK, áp dụng giữa đơn vị tổ chức tour và khách lẻ. Quan hệ DMC → đại lý (B2B) không bắt buộc câu này.
  - Nếu đại lý tự làm đơn vị tổ chức cho khách EU/UK thì họ vẫn tự lo thông báo cho khách của mình; AA chỉ đưa con số.
  - Luật dữ liệu cá nhân VN (Luật 91/2025, Nghị định 356/2025) yêu cầu đánh giá chuyển dữ liệu ra nước ngoài. Chia sẻ ít trường thì hồ sơ gọn hơn. Đây là việc của chủ doanh nghiệp hoặc luật sư, không chặn phần kỹ thuật.
- **Ẩn nhầm đại lý thật bị gắn cờ test:** công tắc luôn hiện, và cờ có audit.

## 8. Quyết định cần tech lead chọn

1. **Bỏ luôn quyền "huỷ miễn phí khi giá tăng" với báo giá mới, không chỉ bỏ câu chữ?** Booking cũ vẫn giữ quyền. *Đề xuất: có. Đại lý luôn thấy giá cuối trước khi chốt và nhả giữ chỗ không mất phí.*
2. **Khi DMC xác nhận đủ mọi mục thì hệ thống tự chấp nhận dòng, nhân viên khỏi bấm lại?** *Đề xuất: có. Xác nhận một phần vẫn để người làm.*
3. **Sau khi đổi giá, giữ chỗ còn ít nhất bao lâu để đại lý quyết?** *Đề xuất: 48 giờ, sửa được ở Pricing › Policy.*
4. **Quy tắc phụ thu sau khi đã chốt (báo trước 20 ngày, tăng quá 8% được huỷ — `surcharge_free_cancel_pct`) có đụng tới không?** *Đề xuất: giữ nguyên trong đợt này và xem riêng với chủ doanh nghiệp, vì quy tắc này áp dụng sau khi đại lý đã chốt.*
5. **Hộp việc chung nhiều app và link cho DMC tự trả lời làm bây giờ hay để sau?** *Đề xuất: để giai đoạn 2, sau khi desk sửa xong và chạy thử.*

## 9. Nguồn tham khảo

**Code đã đọc** (đường dẫn tuyệt đối):
- /home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/b2b/final_quote.py (L397: chỉ giữ chỗ còn hiệu lực)
- /home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/b2b/cancellation.py (L18-19, L390: miễn phí qua `free_cancel`)
- /home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/pricing/policy_params_supplier_requests.py (L120-133: tham số 8%, legal register)
- /home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/pricing/policy_guides.py (L162 `surcharge_free_cancel_pct`)
- /home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/b2b/confirm_gate.py, holds.py, supplier_request_plan.py, supplier_request_mail.py, desk.py, supplier_requests.py, gate_desk.py, desk_bookings.py, my_work.py
- /home/nghiep/projects/AA-Ecosys/apps/AA-Booking/frontend/app/(staff)/b2b-desk/_parts/ (SupplierGateTab.tsx, SupplierRequestsTab.tsx, AgencyBookingsTab.tsx, B2BDeskView.tsx)
- /home/nghiep/projects/AA-Ecosys/apps/AA-Partner/web/components/proposals/BuilderAaFinal.tsx, /home/nghiep/projects/AA-Ecosys/apps/AA-Partner/web/lib/i18n.ts
- /home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/frontend/app/_kit/core/DataTable.tsx (đã có chọn nhiều dòng và thao tác hàng loạt)
- /home/nghiep/projects/AA-Ecosys/docs/adr/0005b-price-versions.md (d11), /home/nghiep/projects/AA-Ecosys/docs/audits/2026-12-04-S304-session/meeting-decisions.md

**UX duyệt và hàng loạt:**
- https://www.nngroup.com/videos/bulk-actions-design-guidelines/
- https://www.patternfly.org/patterns/bulk-selection/
- https://www.eleken.co/blog-posts/bulk-actions-ux
- https://design-system.service.gov.uk/components/task-list/
- https://designsystem.maersk.com/components/timeline/
- https://cloudscape.design/gen-ai/patterns/timeline-overview/
- https://support.microsoft.com/en-us/teams/free/what-is-approvals
- https://peakflo.co/blog/email-mobile-expense-approval-adoption
- https://docs.didit.me/console/case-management/four-eyes.md

**DMC tự xác nhận qua link:**
- https://learn.tourwriter.com/portal/en/kb/articles/can-suppliers-respond-to-a-booking-request-without-a-login
- https://www.inntravel.co.uk/information/company/resources/receiving-reservations
- https://manual.tourpaq.com/hotel-and-transfer-confirmation-e-mail-to-suppliers

**Bảo mật link:**
- https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html

**Pháp lý:**
- https://www.legislation.gov.uk/eudr/2015/2302/chapter/III/data.html
- https://www.legislation.gov.uk/uksi/2018/634/part/3/data.xht
- https://www.abta.com/node/8123
- https://fpf.org/wp-content/uploads/2026/01/January-2026-FPF-Issue-Brief-Making-Sense-of-Vietnams-Latest-Data-Protection-and-Governance-Regime-1.pdf
- https://cms.law/en/int/legal-updates/demystifying-vietnam-s-new-laws-regulating-data-and-navigating-key-compliance-for-businesses

---

## Quyết định của tech lead (05/12/2026, S305)

1 có (bỏ hẳn huỷ miễn phí khi giá tăng cho báo giá mới) · 2 có (DMC xác nhận đủ thì tự chấp nhận dòng) · 3 48 giờ giữ chỗ sau đổi giá · 4 giữ quy tắc phụ thu sau khi chốt · 5 hộp việc chung + link DMC để giai đoạn 2.

Thêm: các quy tắc (giờ trả lời, nhắc, giữ chỗ, cọc, huỷ, phụ thu) phải nằm trong **chính sách / hợp đồng của từng DMC và từng đại lý**, Pricing › Policy chỉ là giá trị mặc định; không cố định trong code.
