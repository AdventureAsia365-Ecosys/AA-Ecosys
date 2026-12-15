---
id: GUIDE-12-booking-pricing
title: Thiết lập giá trong Booking
description: Cách nhóm chăm sóc khách hàng nhập giá tour - quyền truy cập, Thiết lập giá, khách sạn và dịch vụ từ lịch trình CIS, hợp đồng khách sạn bằng Excel và phòng được giữ, file Excel với DRY RUN, phiên bản giá, mùa, giá tạm và giá tham khảo CIS, và kiểm một tour đã mở bán.
type: how-to
status: draft
owner: nghiep
audience: [staff, owner]
applies_to: [aa-booking-admin, aa-booking-api, aa-cis-frontend, aa-cis-api]
last_reviewed: 2026-12-08
review_every_days: 90
related: [GUIDE-12, GUIDE-12-booking, GUIDE-12-cis-admin, AA-1091, AA-1153, AA-1177, AA-1187, AA-1189, AA-1256, AA-1379, AA-1380, AA-1381, AA-1382]
lang: vi
translation_of: docs/guides/booking-price-setup.md
---

# Thiết lập giá trong Booking

Hướng dẫn này dành cho nhóm chăm sóc khách hàng nhập giá tour. Nó đi qua từng trang theo đúng thứ tự bạn dùng.
Đăng nhập, vai trò và các việc khác trong Booking nằm ở [runbook Booking admin](booking-admin-runbook.vi.md). Đây
là bản tiếng Việt của [booking-price-setup.md](booking-price-setup.md).

Tên nút và tên trang bên dưới là chữ tiếng Anh trên màn hình (mặc định). Trang **Price setup**, **Seasons**,
**Holiday events** và trang **Reference prices** của CIS có nút chuyển EN | VI; khi chuyển sang VI, tên tiếng Việt
được ghi trong ngoặc.

## 1. Xin quyền truy cập

1. Nhờ một chủ nền tảng (hiện là tech lead).
2. Chủ nền tảng mở CIS admin › **Platform › Staff & access**, mở dòng của bạn và chọn **Apply pricing preset** (Áp
   dụng mẫu nhập giá). Một lần lưu cấp cho bạn vai trò CIS **Customer Success** (Giá tham khảo) và Booking
   **Contracting** (giá nhà cung cấp, quy tắc giá, tour, ngày khởi hành, phiên bản giá, mùa).
3. Đăng xuất rồi đăng nhập lại ở cả hai ứng dụng.

Mẫu này chỉ thêm quyền. Nếu bạn đang giữ một vai trò khác trong một ứng dụng (ví dụ Booking **Sales** hoặc
**Finance**), nút bị tắt và nêu tên vai trò đó: mỗi ứng dụng chỉ cho một vai trò mỗi người, nên chủ nền tảng đổi
bằng tay. Booking **Sales** mở được **Price setup**, **Agency tiers**, **Pricing policy**,
**Seasons** và **Holiday events** ở chế độ chỉ xem (không mở được **Pricing rules & FX**) và không đổi được gì.

Mọi thay đổi giá cần **hai người**: bạn lập, một người thứ hai có vai trò Contracting hoặc Booking admin duyệt. Bạn
không bao giờ tự duyệt thay đổi của mình.

## 2. Đọc trang Price setup

Bắt đầu ở **Today** (Hôm nay), trang mở đầu của Booking. Thẻ **Price setup progress** (Tiến độ thiết lập giá) cho biết
bao nhiêu tour đang **sellable** (mở bán) trên số tour có thể phục vụ đại lý ("30 sellable of 55 served tours (3 not
served)") và đếm các tour còn lại theo bước tiếp theo (cùng con số với bộ lọc **Next step** bên dưới; bước cuối là
**Ready to make sellable**); mỗi con số mở Price setup đã lọc đúng bước đó. Việc chờ bạn duyệt (phiên bản giá, dịch vụ
thêm, thay đổi mùa giá, ngày lễ) là các dòng của **Needs you now** ở đầu trang Today.

Mở Booking › **Supply › Price setup** (Thiết lập giá). Mỗi dòng là một tour (trip plan) với bảy mục kiểm tra:
**Hotels & services**, **Supplier rates**, **Exchange rate**, **Pricing rule**, **Price**, **Sellable** và
**Departures** (không bắt buộc: tour thiết kế riêng không có ngày khởi hành). Các ô trên cùng đếm mọi tour; lọc theo
**Next step**, **Missing**, **Price status** hoặc **Country**, hoặc tìm theo tên hay mã tour.

Cột **Next step** (Bước tiếp theo) cho biết tour đang chờ gì:

| Bước tiếp theo | Việc cần làm |
|---|---|
| **Add hotels & services** (Thêm khách sạn & dịch vụ) | Mở **Hotels & services** của tour (mục 3) hoặc dùng file Excel (mục 4) |
| **Replace an inactive item** (Thay mục đã ngừng) | Một khách sạn, loại phòng hay dịch vụ đã bị tắt: thay nó trong **Hotels & services** |
| **Load supplier rates** (Nhập giá nhà cung cấp) | Một thành phần chưa có giá nhà cung cấp đã duyệt: nhập bảng giá của nhà cung cấp (mục 3, bước cuối) |
| **Approve an exchange rate** (Duyệt tỷ giá) | Một đơn vị tiền của giá chưa có tỷ giá được duyệt hôm nay: đề xuất tỷ giá trên **Pricing rules & FX**; một người thứ hai có vai trò Contracting hoặc Booking admin duyệt |
| **Approve a pricing rule** (Duyệt quy tắc giá) | Chưa có quy tắc giá đại lý đã duyệt đang áp dụng: đề xuất quy tắc trên **Pricing rules & FX**; một người thứ hai có vai trò Contracting hoặc Booking admin duyệt |
| **Recompute prices** (Tính lại giá) | Đã đủ mọi thứ nhưng giá chưa được tính: chọn các tour, bấm **Recompute prices** (mỗi lần 50 tour) |
| **Make sellable** (Mở bán) | Chọn các tour, bấm **Make sellable** |
| **Sellable** (Đang mở bán) | Không còn gì phải làm |

**Tour có giá nhập tay.** Tour chưa có khách sạn hay dịch vụ nhưng có một phiên bản giá đã duyệt (đã công bố) được
báo giá cho đại lý từ phiên bản đó: giá đại lý là dòng `b2b` của phiên bản ứng với ngày đi và cỡ đoàn. Bước tiếp theo
của tour bỏ qua các bước khách sạn và giá nhà cung cấp: **Approve a pricing rule** khi chưa có quy tắc giá đại lý đang
áp dụng, rồi **Make sellable**, rồi **Sellable**. Hai mục **Hotels & services** và **Supplier rates** của tour vẫn
đỏ vì tour chưa có; điều đó không chặn việc bán. Mọi yêu cầu của đại lý cho tour này đều ở trạng thái **on request**
(chờ xác nhận): bộ phận điều hành xác nhận với nhà cung cấp trên bàn on-request. Đoàn nhỏ hơn cỡ đoàn nhỏ nhất của
phiên bản (1 khách với phiên bản tính từ 2) được báo giá theo dòng nhỏ nhất đó, cộng phụ thu phòng đơn cho khách ở một
mình một phòng (AA không có số khách tối thiểu); ngày, hoặc cỡ đoàn nằm giữa hay vượt các dòng, mà phiên bản không có
dòng giá thì chưa báo giá được. Việc gắn tour với khách sạn và dịch vụ của nhà cung cấp làm sau cũng được; khi tour
đã có chúng, giá tính từ chúng thay cho phiên bản.

Duyệt một phiên bản giá là công bố giá, không phải mở bán tour. **Make sellable** (ở trang này, trong file Excel hoặc
trong ngăn Commercial của tour) là một bước riêng.

## 3. Thêm khách sạn và dịch vụ từ lịch trình CIS

1. Trên **Price setup**, bấm vào tour hoặc liên kết **Hotels & services** của nó.
2. Với mỗi ngày, Booking gợi ý khách sạn nghỉ đêm và các dịch vụ mà lịch trình CIS nhắc tới (đưa đón, hướng dẫn
   viên, vé tham quan, hoạt động, bữa trưa hoặc tối), kèm **Why** (Vì sao) và độ khớp (khớp rõ, khá khớp, khớp yếu).
3. Với mỗi gợi ý, chọn **Accept** (Chấp nhận), chọn **Other match** (Lựa chọn khác) hoặc **Room type** (Loại
   phòng) khác, hoặc **Reject** (Từ chối). Bấm **Remove** (Bỏ) với mục sai; **Already on the tour** (Đã có trong tour)
   nghĩa là không cần làm gì.
4. Bấm **Save N changes** (Lưu N thay đổi). Tour chưa thay đổi gì trước khi lưu; gợi ý
   đã từ chối sẽ hiện lại ở lần mở tour sau.
5. **No match** (Không tìm thấy) nghĩa là không có khách sạn hay dịch vụ nào được gợi ý cho nhu cầu đó. Vẫn ở trong
   ngăn: **Choose existing** (Chọn mục có sẵn) tìm loại phòng (cho một đêm) hoặc dịch vụ đang hoạt động theo tên hay mã;
   **Create hotel** / **Create service** (Tạo khách sạn / Tạo dịch vụ) tạo nó trong một form nhỏ (nhà cung cấp, tên,
   loại phòng hoặc loại dịch vụ và đơn vị, quốc gia) và thêm vào tour khi **Save**. **Create hotel** / **Create
   service** chỉ hiện khi bạn có thêm quyền kích hoạt nguồn cung (Booking admin, Contracting): khách sạn hay dịch vụ do
   người khác tạo sẽ chưa hoạt động cho tới khi người thứ hai kích hoạt, nên chưa vào tour được. Không có quyền đó, bạn
   thấy **Choose existing** và một dòng giải thích; hãy tạo mục ở trang **Hotels** hoặc **Services** rồi nhờ người thứ
   hai kích hoạt. Chỉ nhà cung cấp chưa có mới cần **New supplier (new tab)** (hoặc, với một nhà cung cấp mới kèm mọi
   khách sạn và dịch vụ của họ, gói nhà cung cấp bên dưới).
6. Với thành phần chưa có giá: **Supply › Suppliers**, mở nhà cung cấp, **Import rate sheet**, **Download the
   template**, điền, bấm **Check**, rồi **Import as draft**. Người thứ hai công bố hợp đồng nháp.

### Nhà cung cấp mới trong một file: gói nhà cung cấp

Mỗi nhà cung cấp một file Excel, chứa nhà cung cấp, khách sạn và loại phòng, dịch vụ, giá và điều khoản hợp đồng của
họ.

1. **Supply › Suppliers**, bấm **Import supplier pack** (Nhập gói nhà cung cấp), rồi **Download the blank pack** (Tải
   gói trống). Sheet **Read me** giải thích từng cột; sheet **Lists** liệt kê các mã (nhóm dịch vụ, quốc gia, cách và
   phương thức thanh toán, loại dịch vụ, đơn vị tính, gói ăn).
2. Điền file:
   - **Supplier** (nhãn và giá trị): bắt buộc **Company name** và **Categories**. Muốn thêm vào một nhà cung cấp đã có
     trong Booking, ghi mã SUP- của họ vào **Supplier code**.
   - **Hotels & room types**: mỗi loại phòng một dòng. **Hotel code** là mã riêng của nhà cung cấp cho khách sạn; sheet
     **Rates** dùng mã này. Với khách sạn đã có trong Booking (do DMC khác bán), ghi mã HTL- của nó vào **AA hotel
     code**: khách sạn được liên kết, không tạo mới. Khi bước kiểm tra báo có khách sạn tên gần giống ở gần đó, ghi lý
     do đây là khách sạn khác vào **Not a duplicate because**. **Supplier room name** là tên nhà cung cấp gọi loại
     phòng đó.
   - **Services**: **Service code** là mã SVC- hoặc mã ngắn do bạn tự đặt (sheet **Rates** dùng mã này). Dịch vụ mới
     bắt buộc có **Type**, **Title** và **Unit**.
   - **Rates**: mỗi giá một dòng. Một dòng ghi **Hotel code** và **Room type**, hoặc **Service code**. Ghi **Net**, hoặc
     **Published** + **Commission %**. Để trống ngày thì lấy ngày của hợp đồng.
   - **Terms** (nhãn và giá trị): **Title**, **Valid from** và **Currency** (bắt buộc khi có giá), **Cancellation tiers**
     (số ngày trước : % phí, ví dụ `60:0, 30:25, 0:100`), đặt cọc, số ngày trả phần còn lại hoặc công nợ, % trẻ em.
   - Không bao giờ ghi thông tin ngân hàng: việc nhập từ chối mọi cột IBAN, SWIFT hay số tài khoản. Tài khoản ngân hàng
     nhập ở thẻ **Bank** của nhà cung cấp.
3. Bấm **Check** (Kiểm tra). Chưa lưu gì. Bạn nhận mọi lỗi theo sheet, dòng và cột, hoặc một bảng cho biết **Import**
   sẽ làm gì với từng dòng (**New** mới, **Linked** liên kết, **Already there** đã có, **Replaced** thay thế).
4. Bấm **Import** (Nhập). Một bước tạo nhà cung cấp **chờ kích hoạt**, khách sạn và dịch vụ của họ (tạm ngưng tới khi
   nhà cung cấp được kích hoạt), các loại phòng, liên kết DMC với mã của nhà cung cấp, và một hợp đồng **nháp** kèm giá
   và điều khoản.

Ai duyệt việc gì:

| Bước | Ai |
|---|---|
| Điền, kiểm tra và nhập gói | Bạn (Contracting) |
| Kích hoạt nhà cung cấp: khách sạn và dịch vụ trong gói được kích hoạt cùng | Người thứ hai có quyền kích hoạt nhà cung cấp, không bao giờ là người đã nhập |
| Công bố hợp đồng nháp (và xác nhận cảnh báo giá nếu có) | Người thứ hai có quyền công bố hợp đồng |
| Tài khoản ngân hàng của nhà cung cấp | Nhập ở thẻ **Bank**, người thứ hai duyệt |

Nhập lại cùng một file không bao giờ tạo bản trùng. Khi nhà cung cấp còn chờ kích hoạt, giá trị trong file thay dữ liệu
của họ; nhà cung cấp đang hoạt động thì không bị đổi (kết quả liệt kê chỗ khác nhau: sửa trên trang của họ). Khách sạn
đã có trong Booking giữ nguyên thông tin, và nhà cung cấp còn chờ kích hoạt chưa trở thành DMC ưu tiên của khách sạn đó
(kết quả có ghi chú: đặt **Preferred** sau khi kích hoạt). Hợp đồng nháp cùng **Title** và **Valid from** được thay bằng
giá và điều khoản trong file, và người công bố thấy lần nhập mới nhất (file, số dòng, kết quả kiểm); hợp đồng đã công bố
thì bị từ chối: đặt **Title** hoặc **Valid from** mới cho điều khoản mới.

Dòng có ô đầu tiên bắt đầu bằng EXAMPLE được bỏ qua (mọi việc nhập của Booking đều vậy). Một gói có tối
đa **Rate sheet: most rows in one workbook** dòng (**Supply › Pricing policy**) cộng trên mọi sheet.

### Giá gói của DMC: mỗi tour một dòng

Nhiều DMC báo một giá net mỗi khách cho trọn tour, không tách khách sạn hay dịch vụ. Hãy nhập giá đó vào **bảng giá
gói** (package grid), mỗi DMC một file. Bảng nhận diện từng tour bằng **mã tour** (tour key; phần lớn tour không có SKU).

1. **Pricing › Price setup**, bấm **DMC package prices** (Giá gói của DMC; hiện cho Contracting và Booking admin). Chọn
   DMC rồi bấm **Download the DMC's package grid** (Tải bảng giá gói của DMC).
2. File có sheet **Read me**, sheet **Contract** và sheet **Package grid**:
   - **Contract**: kiểm **Title** và **Valid from**, thêm **Valid to** khi giá có ngày kết thúc, và chọn **Currency**
     trong danh sách. Mọi giá trong file dùng đơn vị tiền đó.
   - **Package grid**: các tour của DMC đã có sẵn (tour của DMC trên Price setup, tour của các gói của DMC, và tour dùng
     dịch vụ của DMC). **Tour key**, **SKU**, **Tour name** và **Price source today** có nền xám: chỉ để đọc, đừng sửa.
     **Price source today** cho biết tour đang có giá từ gói của DMC này, gói của DMC khác, hay từ khách sạn và dịch vụ.
   - Muốn thêm một tour chưa có, chép mã tour của nó từ sheet **Tour list** sang một dòng mới.
3. Với mỗi tour DMC bán, điền:

   | Cột | Nhập gì |
   |---|---|
   | **Net 1 traveller** … **Net 11+ travellers** | Giá net mỗi khách ở phòng đôi, cho tour riêng có số khách đó. Mỗi cột là một mức số khách đặt ở **Supply › Pricing policy** (**Per-person price for N travellers**). Để trống cột nào DMC không báo giá |
   | **Single supplement** | Phụ thu mỗi khách ở phòng đơn |
   | **Child net**, **Child age min**, **Child age max** | Giá net mỗi trẻ em và độ tuổi áp dụng |
   | **Valid from**, **Valid to** | Để trống = ngày của hợp đồng. Có mùa cao và mùa thấp thì cho tour hai dòng với ngày không chồng nhau |
   | **Notes** | Tuỳ chọn |

   Để trống các dòng của tour DMC không bán: dòng không có giá được bỏ qua.
4. Quay lại **DMC package prices**, chọn file đã điền và bấm **Check the grid** (Kiểm tra bảng). Chưa có gì được ghi.
   Lỗi được liệt kê theo dòng và cột (ví dụ `Package grid row 5 · Net 5-7 travellers: a number is expected`). Bước kiểm
   tra cũng liệt kê gói của từng tour: **Goes live when the contract is published** (hoạt động khi hợp đồng được công
   bố), và gói có thay khách sạn và dịch vụ của tour hay gói của DMC khác không.
5. **Import as draft** (Nhập thành bản nháp) tạo một hợp đồng nháp với các giá. Nhập lại cùng file (cùng **Title** và
   **Valid from**) sẽ thay bản nháp đó; không tạo trùng.
6. Người thứ hai công bố bản nháp: **Supply › Suppliers**, mở DMC, thẻ **Contracts**, **Publish**. Hộp thoại công bố
   liệt kê các gói sẽ được bật. Công bố là bước duyệt duy nhất: các gói hoạt động ngay và tour của gói hiện **Priced**
   trên Price setup ngay lập tức. Người đã nhập giá không công bố được (chủ doanh nghiệp thì được, và được ghi là tự
   duyệt).

Vẫn có thể nhập từng dòng giá gói ở sheet **Package** của bảng giá đầy đủ.

### Từng tour một: form giá gói

Với một tour (tour mới, hoặc đổi giá), gõ giá ngay trên Price setup thay vì dùng file.

1. **Pricing › Price setup**, tìm tour, bấm **Package price** (Giá gói) trên dòng của tour (hiện cho Contracting và
   Booking admin).
2. Chọn DMC. DMC đang **chờ kích hoạt** (vừa thêm bằng **Quick add DMC**, bên dưới) cũng nhập giá được.
3. Ngăn kéo cho biết giá sẽ vào đâu: **Saves into the draft "Package prices 2026" (USD)** khi DMC đã có bản nháp giá
   gói, hoặc **Creates the draft …** khi chưa có (khi đó chọn **Currency**). Khi DMC đã có giá cho tour này, các ô được
   điền sẵn từ bản nháp đó hoặc từ giá đang áp dụng.
4. Điền các ô như một dòng của bảng: giá net mỗi khách cho từng mức số khách (để trống = không có giá cho mức đó; ít
   nhất một mức), **Single supplement**, **Child net** cùng **Child age min** và **Child age max**, và **Valid from** /
   **Valid to** (để trống = theo ngày của bản nháp).
5. **Save draft** (Lưu bản nháp). Lỗi hiện ngay dưới ô của nó (ví dụ dưới **5-7 travellers**: `a number is expected`)
   và chưa lưu gì. Lưu lại cho cùng tour sẽ thay giá của tour đó trong bản nháp; các tour khác của bản nháp giữ nguyên.
6. Người thứ hai công bố bản nháp như bước 6 ở trên: mỗi DMC một bản nháp gom mọi tour nhập theo cách này.

Nhập một bảng giá gói có cùng **Title** và **Valid from** với bản nháp đó sẽ thay cả bản nháp, kể cả các tour nhập bằng
form: với bản nháp của một DMC, dùng một trong hai cách.

### DMC mới với năm trường: Quick add DMC

**Supply › Suppliers** (hoặc **Price setup**), **Quick add DMC** (Thêm nhanh DMC): **Company name**, **Country**,
**Contact e-mail**, **Currency** và **Payment terms** (cách thanh toán, % đặt cọc khi đặt cọc rồi trả nốt, và số ngày đến
hạn). Hệ thống tạo DMC **chờ kích hoạt** và bản nháp giá gói theo tiền tệ đó, điều khoản thanh toán nằm trên bản nháp.
Sau đó nhập các tour bằng form giá gói hoặc bảng giá gói. Người thứ hai kích hoạt DMC (Suppliers, mở DMC, **Activate**)
rồi công bố bản nháp. Các thông tin khác của DMC (địa chỉ, liên hệ theo vai trò, tài khoản ngân hàng) bổ sung trên trang
của DMC.

### Nâng cao: các file nhập từng mục

Gói nhà cung cấp, bảng giá đầy đủ và file Excel giá (mục 4) là **Advanced** (Nâng cao): ngăn kéo của chúng và dòng đầu
của sheet **Read me** đều ghi rõ. Với tour FIT thí điểm, dùng giá gói của DMC (bảng hoặc form) ở trên. Trong các file
này mọi cột mã đều có danh sách chọn (loại, đơn vị, cách và phương thức thanh toán, gói bữa, kênh, loại khách, tiền tệ,
quốc gia, yes / no, trạng thái); giá trị lấy từ sheet **Lists**. Cột nhận cả cách viết khác (tên quốc gia, tên gói bữa,
nhiều nhóm) chỉ cảnh báo, không chặn. Ở sheet **Package** của bảng giá, **Tour key** cũng nhận SKU của tour.

### Sửa hợp đồng khách sạn bằng Excel

Hợp đồng của một nhà cung cấp được tải ra và nhập lại bằng cùng một bảng giá.

1. **Supply › Suppliers**, mở nhà cung cấp (DMC), thẻ **Rates**, chọn hợp đồng, bấm **Excel**. File có hợp đồng, mọi
   giá (giá net, và **Published** + **Commission %** khi DMC đưa giá công bố), các **Seasons**, giá **Hotel children** và
   sheet **Inventory** (bên dưới). Khách sạn được ghi bằng mã riêng của DMC cho khách sạn đó.
2. Sửa file: một giá mới, một mùa mới, một allotment. Giữ nguyên tên cột.
3. **Import rate sheet**, chọn file, **Check**. Chưa có gì được ghi. Kết quả kiểm liệt kê lỗi theo sheet, dòng và cột,
   các cảnh báo nghiệp vụ (nửa trọn gói rẻ hơn phòng kèm ăn sáng, một khoảng trống giữa các mùa, giá tăng mạnh) và các
   thay đổi so với hợp đồng đã tải ra (giá thêm, đổi, bỏ).
4. **Import as draft**. Đây là một hợp đồng nháp mới; hợp đồng đã công bố vẫn giữ nguyên tới khi một người thứ hai
   công bố hợp đồng mới (và xác nhận đã xem mọi cảnh báo).

Một bảng giá có tối đa số dòng đặt trên **Supply › Pricing policy** (mục hotels, **Rate sheet: most rows in one
workbook**). Hợp đồng nhiều dòng hơn thì không tải được: hãy tách thành hai hợp đồng.

### Phòng được giữ: allotment, bán tự do, theo yêu cầu

Ở thẻ **Rates**, **Room and service inventory** liệt kê những gì DMC giữ cho AA theo hợp đồng. Khi hợp đồng còn là
bản nháp, **Add term** thêm một điều khoản (hoặc điền sheet **Inventory** của bảng giá: Hotel code, Room type hoặc
Service code, Kind, From, To, Units, Release days, Max pax, Notes).

| Loại | Ý nghĩa với một đặt phòng của đại lý |
|---|---|
| **Allotment** | DMC giữ chừng ấy phòng mỗi đêm cho AA. Khi còn phòng và đêm đó còn xa hơn số ngày nhả phòng, đặt chỗ của đại lý được xác nhận ngay. Ngoài ra: theo yêu cầu |
| **Free sale** (bán tự do) | AA xác nhận ngay không cần hỏi, tối đa **Max pax** khách mỗi đặt chỗ (để trống = không giới hạn) |
| **On request** (theo yêu cầu) | Mọi đặt chỗ đều hỏi DMC trên B2B desk. Cũng là cách xử lý khi không có điều khoản nào |

- **Release days** để trống = giá trị **Allotment: release days when the contract gives none** trên **Supply ›
  Pricing policy** (ban đầu 7 ngày). Giá trị được ghi vào điều khoản, nên đổi chính sách sau này không làm nó đổi.
- Phòng được giữ của mỗi DMC chỉ tính cho các đặt chỗ mà giá của DMC đó định giá: khi hai DMC cùng bán một khách sạn,
  DMC rẻ hơn (hoặc được ưu tiên) định giá phòng và chỉ allotment của DMC đó được dùng.
- Ví dụ: allotment 2 phòng, nhả phòng trước 7 ngày. Đại lý hỏi 2 phòng thì được xác nhận ngay; phòng thứ 3, hoặc mọi
  phòng ít hơn 7 ngày trước đêm ở, vào B2B desk ở dạng theo yêu cầu.

### Hợp đồng sắp hết hạn: nhắc việc

Một hợp đồng nhà cung cấp giữ giá trong một khoảng thời gian (thường là một năm). Trước khi hết hạn, Booking nhắc những
người gia hạn nó, cho mọi loại hợp đồng (khách sạn, vận chuyển, hướng dẫn viên, hoạt động, ...):

- **Thấy ở đâu**: ô **Contracts ending soon** trong **My work** trên dashboard (Booking admin và Contracting), danh sách
  **Contracts ending soon** ở đầu trang **Suppliers** (ô trên dashboard mở tới đây), cùng danh sách đó cho một nhà cung
  cấp ở thẻ **Contracts** của nó, và trang **Add-ons**. Mỗi dòng ghi số ngày còn lại, nhà cung cấp, loại, hợp đồng và
  ngày kết thúc, và nhắc việc đã **Notified** (thông báo trong ứng dụng) hay **E-mailed** (đã gửi e-mail).
- **Khi nào**: một hợp đồng đã xuất bản được liệt kê khi ngày kết thúc nằm trong **Contract expiring warning (days)**
  trên **Supply › Pricing policy** (ban đầu 60 ngày). Đổi giá trị này thì các danh sách đổi ngay.
- **E-mail**: mỗi ngày một lần (01:00 UTC), nhắc việc đăng một thông báo và gửi một e-mail cho mỗi hợp đồng và ngày
  kết thúc tới mọi nhân viên Booking đang hoạt động thuộc các vai trò trong **Contract expiring e-mail: staff roles**
  (ban đầu Booking admin và Contracting) có địa chỉ e-mail. Một vai trò tuỳ chỉnh được tính như vai trò dựng sẵn mà
  nó được sao chép từ đó, khi chưa lưu trữ và còn quyền xem nhà cung cấp. E-mail viết bằng tiếng Anh và tiếng Việt, có đường dẫn
  tới thẻ Contracts của nhà cung cấp. Một hợp đồng không bao giờ được gửi hai lần cho cùng một ngày kết thúc; nếu ngày
  kết thúc đổi, nó được báo lại. Danh sách vai trò để trống thì không gửi e-mail (thông báo và các danh sách vẫn còn).
- **Cần làm gì**: thoả thuận giá mới với nhà cung cấp và nhập hợp đồng tiếp theo (hoặc nhập bảng giá của nó) trước
  ngày kết thúc; một người thứ hai xuất bản. Những gì hợp đồng đã hết hạn định giá sẽ ngừng bán.

## 4. Nhiều tour một lúc: file Excel

### Tải và điền file

1. Trên **Price setup**, lọc các tour cần làm, rồi bấm **Download workbook (Advanced)** (Tải file Excel (Nâng cao);
   điền sẵn các tour đó, tối đa 300). Với tour mới, mở **Import workbook (Advanced)** (Nhập file Excel (Nâng cao)) và
   chọn **Blank workbook** (File trống).
2. Điền các sheet. Giữ cột **Tour key**; **Title** và **Country** chỉ để đọc. Ngày viết dạng `YYYY-MM-DD`.

| Sheet | Cột | Quy tắc |
|---|---|---|
| **Tours** | Tour key, Sellable, và các cột của gói tour (bên dưới) | Sellable: `yes` hoặc `no`; để trống thì giữ nguyên. Tour mở bán cần có khách sạn và dịch vụ, hoặc một phiên bản giá đã duyệt khi chưa có chúng |
| **Components** | Tour key, Day, Hotel code + Room type, hoặc Service code, Meal plan | Mỗi dòng một mục. Tour có trong sheet này nhận đúng các mục này (các mục khác bị bỏ). **Meal plan** là gói ăn của một đêm khách sạn: `RO` chỉ phòng, `BB` phòng và ăn sáng, `HB` nửa trọn gói, `FB` trọn gói, `AI` bao trọn (ghi tên cũng được, ví dụ `Half board`). Để trống thì giữ gói ăn đêm đó đang có; đêm mới nhận `BB`. Dòng dịch vụ để trống cột này |
| **Prices** | Tour key, Channel, Season, Peak, Valid from, Valid to, Pax min, Pax max, Currency, Price per person, Child price, Infant price, Single supplement, Net cost / person, Net currency | Xem bên dưới |
| **Departures** | Tour key, Start date, Capacity, Min to operate, Sales cutoff days, Decision days before, Auto confirm, Status | Chỉ ngày mới, sau hôm nay; ngày tour đã có thì bỏ qua. Status là `scheduled` (mặc định) hoặc `guaranteed` |
| **Room boards** | Tour key, Day, Hotel code, Room type, Meal plan | Bắt buộc cả năm cột. Gói ăn của một đêm khách sạn tour đã có (hoặc được thêm ở **Components** trong cùng file), không cần liệt kê lại cả tour ở **Components** |
| **Departure meeting** | Tour key, Start date, Meeting point, Meeting time | Nơi và giờ đoàn tập trung của một chuyến khởi hành tour đã có (hoặc được thêm ở **Departures** trong cùng file). Để trống thì giữ nguyên |

Sheet **Prices**, mỗi dòng một nhóm số khách và một khoảng ngày:

- **Channel**: `b2b` (mặc định) là giá mỗi khách dành cho đại lý; biểu giá đại lý và giá **From** trên TripPlanner
  chỉ đọc các dòng này. `fixed_departure` là giá một chỗ trên một chuyến khởi hành theo lịch cố định (đi ghép đoàn),
  tính theo quy tắc giá của kênh khởi hành cố định. **Currency**: để trống = USD; bước **Check** báo mọi đơn vị tiền
  không phải tiền bán.
- **Pax min** / **Pax max** (pax = số khách): số khách của nhóm, ví dụ 2–2, 3–4, 11 và để trống (để trống = không
  giới hạn trên). Các dòng cùng kênh và cùng đơn vị tiền không được chồng nhau về ngày và số khách. Dòng nhập tay được
  dùng cỡ đoàn bất kỳ; giá tính từ chi phí dùng **Group size bands** (Bậc cỡ đoàn) ở **Supply › Pricing policy** (trang
  đầu của file Excel ghi các bậc này).
- **Valid from** / **Valid to**: ngày khởi hành; ngày cuối được tính.
- **Season** là nhãn cho người đọc. **Peak** vẫn được đọc nhưng không quyết định gì: lịch mùa của tour quyết định mùa
  và phụ thu cao điểm (mục 6).
- **Price per person** hoặc **Net cost / person**: mỗi dòng cần một trong hai.
  - Chỉ có **Price per person**: đó là giá bán như đã nhập.
  - **Net cost / person** là giá vốn mỗi người của nhà cung cấp. Phiên bản nháp tính giá bán từ đó theo quy tắc giá
    của kênh (giống ô **Net cost / person** ở tab **Versions** của tour) và giữ lại giá vốn để theo dõi lợi nhuận.
    **Net currency** là đơn vị tiền của giá vốn; để trống = **Currency** của dòng. Giá vốn bằng đơn vị tiền khác (ví
    dụ `VND`) cần một tỷ giá đã duyệt hôm nay, và kênh cần một quy tắc giá đang áp dụng: nếu thiếu, **Check** ghi rõ
    dòng đó.
  - Có cả hai trên một dòng: giá bán ghi đè giá tính ra (ghi đè của bán hàng, như trên biểu mẫu).
  - File tải về để trống **Net cost / person**: giá tính từ giá vốn không được xuất ra và vẫn giữ trên tour, trừ khi
    một dòng của file phủ cùng ngày và cỡ đoàn.
- Tour có trong sheet này nhận một **phiên bản giá nháp** với đúng các giá nhập tay này. Giá tính từ giá nhà cung cấp
  được giữ, trừ khi một dòng giá tay phủ cùng ngày và số khách.

Sheet **Departures**, mỗi dòng một ngày khởi hành mới:

- **Capacity** (bắt buộc): số chỗ của chuyến, tối đa 1.000.
- **Min to operate**: số chỗ đã bán tối thiểu để chuyến chạy (không quá số chỗ); 0 hoặc để trống = không có mức tối
  thiểu. Khi số chỗ đã bán đạt mức này, lượt kiểm hằng ngày chuyển chuyến sang đảm bảo khởi hành.
- **Sales cutoff days**: ngừng bán trước ngày khởi hành bấy nhiêu ngày (tính cả ngày đó), tối đa 90; 0 hoặc để trống
  = bán tới ngày trước ngày khởi hành.
- **Decision days before**: kiểm mức tối thiểu bao nhiêu ngày trước ngày khởi hành (để trống = 21, tối đa 365). Nếu
  tới lúc đó bán chưa đủ chỗ, chuyến bị gắn cờ rủi ro và nhân viên quyết định trên B2B desk: vẫn chạy hay huỷ.
- **Auto confirm**: `yes` (hoặc để trống) = booking của đại lý còn chỗ được xác nhận ngay; `no` = mọi booking trên
  chuyến này chờ bộ phận điều hành xác nhận.

### Gói tour: mỗi nước một file

Chính file Excel này là **gói tour** (tour pack): lọc **Price setup** theo một **Country**, bấm **Download workbook**, và
một file chứa mọi thông tin thương mại của các tour nước đó. Làm gói nhà cung cấp trước: đơn vị tổ chức tour phải là
nhà cung cấp đang hoạt động.

Sheet **Tours**, các cột của gói tour (ô trống thì giữ nguyên tour; giá trị giống của tour thì không đổi gì):

| Cột | Cần nhập |
|---|---|
| **Supplier code** | Mã SUP- của đơn vị tổ chức tour tại điểm đến (DMC). Đơn vị mới hoặc đổi phải là nhà cung cấp đang hoạt động |
| **Default channel** | `b2b`, `fixed_departure` hoặc `b2c_tailor_made` |
| **Trip style** | Nhãn ngắn, tối đa 60 ký tự (ví dụ `Small group`) |
| **Child age max** | Tuổi lớn nhất tính giá trẻ em, từ 2 đến 17 (để trống = mặc định ở Pricing policy) |
| **Infant age max** | Tuổi lớn nhất tính giá em bé, từ 0 đến 4, nhỏ hơn tuổi trẻ em |
| **No-hotel nights** | Các đêm không cần khách sạn, cách nhau bằng `;` (ví dụ `3; 4`), hoặc `none` để xoá hết. Đêm N nằm giữa ngày N và ngày N + 1, nên tour 5 ngày có đêm 1 đến 4. Dùng `;`, không dùng `,`: ô số có dấu phẩy bị đọc thành số thập phân |
| **No-hotel reason** | Lý do các đêm đó không cần khách sạn (tàu giường nằm, cắm trại), 20 đến 500 ký tự; bắt buộc khi đổi các đêm |

**Room boards**: đặt gói ăn của một đêm khách sạn mà không phải gõ lại các mục khác của tour (sheet **Components**
thay cả bộ mục của tour có trong sheet). Ghi đêm bằng Tour key, Day, Hotel code và Room type đúng như tour đang có;
**Meal plan** nhận cùng mã hoặc tên như ở **Components**. Đêm tour không có là lỗi (thêm nó ở **Components**). Một dòng
**Components** cùng đêm mà Meal plan khác cũng là lỗi.

**Departure meeting**: điểm hẹn (nơi công cộng như sảnh khách sạn hay quảng trường, không bao giờ là địa chỉ của
khách, tối đa 300 ký tự) và giờ hẹn (`HH:MM`, 24 giờ, giờ địa phương). Đổi điểm hẹn sẽ báo cho mọi đại lý có booking
trên chuyến đó; chuyến đã huỷ không nhận điểm hẹn. Cần quyền sửa chuyến khởi hành (Contracting, Sales hoặc Booking
admin); gửi lại một dòng không đổi thì không cần quyền này.

File tải về đã điền sẵn giá trị hiện tại của từng tour và điểm hẹn của các chuyến sắp tới; **Room boards** để trống vì
**Components** đã ghi gói ăn của từng đêm. Gửi lại file không sửa thì không có gì thay đổi.

File tải về từ trước không bao giờ xoá một thay đổi mới hơn. File nhớ các giá trị lúc tải về. Khi có người sửa thông
tin tour hay điểm hẹn trên form sau khi bạn tải file, ô bạn để nguyên sẽ giữ giá trị mới hơn trên form; **Check** liệt
kê ô đó ở mục **Kept** (Giữ nguyên). Khi bạn gõ giá trị mới vào một ô mà người khác cũng đã sửa trên form từ lúc đó,
**Check** báo lỗi ở ô đó: tải file mới, hoặc sửa trên form. File tự tạo (mẫu trống) không có giá trị lúc tải: mọi giá
trị khác với tour đều là thay đổi.

Đổi gói ăn của một đêm ở **Room boards** sẽ lưu lại toàn bộ danh sách khách sạn và dịch vụ của tour. Nếu danh sách đó
có loại phòng, khách sạn hay dịch vụ không còn hoạt động, **Check** báo lỗi ở dòng **Room boards**: thay mục đó ở
**Components** trước.

Ai duyệt gì trong gói tour: giá nhập tay ở sheet **Prices** thành phiên bản giá nháp do người thứ hai duyệt (mục 5).
Các cột còn lại (khách sạn và dịch vụ, gói ăn, đơn vị tổ chức, kênh bán, kiểu tour, độ tuổi, đêm không cần khách sạn,
chuyến khởi hành và điểm hẹn) được lưu khi bấm **Import**, như trên form riêng của chúng, mỗi thay đổi có một dòng nhật
ký. Lịch mùa không có trong file: đổi ở tab **Versions** của tour (mục 6).

### Kiểm tra, rồi nhập

1. Mở **Import workbook**, chọn file ở ô **Filled workbook (.xlsx)** (File đã điền, tối đa 2 MB) và bấm **Check**
   (Kiểm tra). Đây là DRY RUN: chưa ghi gì.
2. Đọc kết quả. Mỗi lỗi nêu sheet, dòng và cột. Sửa file và bấm **Check** lại cho tới khi hết lỗi. Với mỗi tour, kết
   quả cho biết thay đổi gì (khách sạn và dịch vụ, giá, chuyến khởi hành, mở bán, và từ gói tour là **Details**
   (Thông tin), **Boards** (Gói ăn), **Meetings** (Điểm hẹn) đã đổi) và trạng thái giá **now** (hiện tại) và **after**
   (sau khi nhập). Dưới bảng, **Tour pack changes** (Thay đổi gói tour) cho thấy từng thông tin và điểm hẹn đổi, giá
   trị hiện tại và sau khi nhập; thay đổi điểm hẹn được đánh dấu vì đại lý trên chuyến đó sẽ được báo.
3. Bấm **Import** (Nhập). Nhập lại cùng file lần nữa không thay đổi gì.
4. Mở tab **Versions** của từng tour và gửi duyệt bản nháp (mục 5). Giá mới chỉ có hiệu lực sau khi được duyệt.

### Tải lại tour lên CIS (T01 Merge) không tự chạy lượt viết lại tốn tiền

Thông tin tour (tên, lịch trình, dịch vụ bao gồm) nằm ở CIS, không ở file Excel này. Khi nhân viên nội dung tải lại
sheet tour lên CIS và chọn **Merge** ở Duplicate Review, CIS chỉ lưu một **bản nháp sheet** của thông tin tour; bản
thân tour chưa đổi. Khi có người xuất bản bản nháp đó (người thứ hai, nếu công tắc xuất bản hai người đang bật), CIS ghi
thông tin mới và đánh dấu "nguồn đã đổi" trên các bài viết được viết từ thông tin cũ để rà soát. Việc đánh dấu không tốn
tiền: không gọi mô hình AI nào và không tự chạy lượt viết lại nào. Chỉ khi nhân viên chủ động chạy (rerun hoặc wave ở
CIS) thì mới viết lại. Merge ở CIS không đụng tới giá và thành phần tour bên Booking.

## 5. Phiên bản giá: gửi duyệt và duyệt

Mỗi lần đổi giá là một **phiên bản** mới; không có gì bị ghi đè hay xoá.

1. Trên **Price setup**, mở liên kết **Price versions** (Phiên bản giá) của tour (hoặc mở tour, tab **Versions**).
2. Lần nhập file Excel đã tạo sẵn bản nháp. Để đổi giá bằng tay: **New draft from the prices in force** (Bản nháp
   mới từ giá đang áp dụng), sửa các dòng và khoảng ngày khởi hành, bấm **Save draft** (Lưu nháp).
3. Nhập **Reason for the change** (Lý do thay đổi; bắt buộc, tối đa 300 ký tự) và bấm **Submit for approval** (Gửi
   duyệt).
4. Người thứ hai thấy phiên bản ở **My work**, ô **Price versions to approve** (Phiên bản giá cần duyệt; ô này mở
   Price setup với danh sách phiên bản chờ họ duyệt), mở tab của tour và đọc **Changes against the prices in force** (Thay đổi so với giá đang áp dụng): mỗi
   dòng trước và sau, thay đổi lớn được đánh dấu, dòng dưới mức lợi nhuận thấp nhất cho phép được gắn cờ, và các dòng
   giá kết thúc cùng phiên bản này. **What it touches** (Ảnh hưởng) đếm số báo giá còn hạn, chuyến khởi hành và dòng giá đại lý trong các ngày đó.
5. Người thứ hai bấm **Approve** (Duyệt) (hoặc **Reject** (Từ chối) kèm lý do). Phiên bản thành **Published** (Đã
   áp dụng) và giá của tour được cập nhật.

Sau khi duyệt:

- Báo giá mới, biểu giá đại lý và giá bán lẻ gợi ý dùng giá mới cho các ngày khởi hành mà phiên bản phủ. Các chuyến
  khởi hành sắp tới trong các ngày đó nhận giá mới.
- Báo giá còn hạn giữ giá cho tới khi hết hạn; báo giá lại sau đó dùng phiên bản mới. Booking đã xác nhận không bao
  giờ đổi giá.
- **Withdraw** (Rút lại) dừng phiên bản cho mọi việc mới; hộp thoại cho biết phiên bản cũ nào áp giá lại cho các ngày
  đó và ngày nào không báo giá được nữa. Phiên bản đã áp dụng do người thứ hai rút lại.

Thời hạn báo giá, số khách được báo giá theo yêu cầu, các bậc cỡ đoàn của giá tính tự động và các quy tắc kinh doanh
khác nằm ở **Supply › Pricing policy**. Đổi chúng cũng cần người thứ hai; xem [runbook Booking admin](booking-admin-runbook.vi.md).

## 6. Lịch mùa và ngày lễ

Mỗi điểm đến có một lịch mùa; tour dùng lịch của điểm đến ngày đầu tiên. Khi lịch chưa có khoảng nào được duyệt và
chưa đặt mùa mặc định khác (**Season of the other dates** khác Low), báo giá và biểu giá đại lý coi mọi ngày là thấp
điểm, còn giá hiện có giữ cờ cao điểm cũ: không giá nào thay đổi.

1. Mở **Supply › Seasons** (Mùa) và mở lịch.
2. **Add a range** (Thêm khoảng): **Kind** (**Season** hoặc **Stop-sale**), **Season** (Low, High, Peak,
   Festive), **First day**, **Last day**, một **Reason**, rồi bấm **Propose**. Khoảng lễ hội có thể **Follow a
   holiday event** (Theo một ngày lễ) thay cho ngày cố định (quốc gia, mã ngày lễ, số ngày trước và sau).
3. Người thứ hai bấm **Approve**. **Season of the other dates** đặt mùa cho mọi ngày không khoảng nào phủ (**Ask to
   change**, rồi chờ duyệt).
4. Ngày lễ là dữ liệu: **Supply › Holiday events** (Ngày lễ), **New holiday event** cho mỗi quốc gia và mỗi năm (ví
   dụ Tết Nguyên đán), người thứ hai duyệt.

Ngày đỉnh điểm và lễ hội nhận phụ thu cao điểm của quy tắc giá. Ngày lễ hội còn rút ngắn thời hạn báo giá. Khoảng
ngừng bán chuyển tour sang "theo yêu cầu" vào các ngày đó; nó không bao giờ đổi giá. Để tour dùng lịch khác, dùng ô
**Season calendar** (Lịch mùa) ở tab **Versions** của tour: thay đổi chờ người thứ hai duyệt.

## 7. Giá tạm từ giá tham khảo CIS

Với tour chưa có giá nhà cung cấp, bạn có thể hiện giá tham khảo CIS làm giá bán lẻ **tạm**.

1. Trên **Price setup**, chọn các tour và bấm **Show CIS price as provisional** (Dùng giá CIS làm giá tạm).
2. Trang đánh dấu chúng **Provisional: no supplier price yet** (Giá tạm: chưa có giá nhà cung cấp). **Clear
   provisional price** (Xoá giá tạm) bỏ giá này.

Giá tạm không bao giờ là giá hợp đồng. Nó không bao giờ được báo cho đại lý, không có trong biểu giá đại lý và không
hiện trên TripPlanner: các nơi đó chỉ dùng giá nhà cung cấp và giá nhập tay. Tour bị bỏ qua khi CIS chưa có số tiền
tham khảo, khi tour đã có giá nhà cung cấp, hoặc khi nhân viên đã gõ tay giá gợi ý.

Công tắc **Quote provisional CIS prices** (Báo giá theo giá tham khảo CIS; mặc định tắt) trên **Pricing policy** hiện
chỉ được lưu và chưa thay đổi điều này: giá tạm vẫn chỉ để hiển thị.

## 8. Giá tham khảo CIS

Giá tham khảo là giá mà file nguồn ghi cho một tour: số tiền, đơn vị tiền và cách tính. Nhân viên Booking so nó với
giá tính ra. Nó không bao giờ là giá bán.

Mở CIS admin › **AA Catalogue › Reference prices** (Giá tham khảo). Trạng thái: **No price** (Chưa có giá),
**Suggested** (Có gợi ý: CIS đọc được giá trong đoạn văn bản), **Not reviewed** (Chưa duyệt), **Needs review** (Cần
xem lại: có điểm nghi ngờ, hoặc đoạn văn bản nguồn đã đổi), **Confirmed** (Đã xác nhận).

- **Một tour**: nhập **Amount**, chọn **Currency** và **Basis** (**Per person**, **Per group**, **From (per
  person)**), thêm ghi chú nếu cần (không có dữ liệu cá nhân), rồi bấm **Save** (Lưu). **Accept** (Chấp nhận) xác
  nhận gợi ý đúng như nó là.
- **Nhiều tour trên màn hình**: **Read source texts** (Đọc đoạn giá gốc, một DRY RUN), rồi **Save these
  suggestions** (Lưu các gợi ý này). Lọc **Not reviewed**, chọn các dòng và bấm **Accept N selected** (Chấp nhận N
  dòng đã chọn).
- **Excel**: **Export Excel** (theo bộ lọc hiện tại), điền Amount, Currency, Basis và giữ cột **Key**. Gõ `yes` ở
  cột **Confirm** để xác nhận một giá đúng như nó là. **Import Excel**, **Check the file (DRY RUN)**, sửa mọi dòng
  lỗi, rồi **Apply import** (Áp dụng). File có một lỗi thì không lưu gì.

Giá **Per group** không cho Booking số tiền mỗi khách, nên không dùng làm giá tạm được.

## 9. Kiểm một tour đã mở bán

1. **Price setup**: bước tiếp theo của tour là **Sellable**, trạng thái **Priced** (Có giá) (hoặc **Priced by
   hand** (Giá nhập tay), với tour được báo giá từ phiên bản giá đã duyệt), và mục **Sellable** đã đạt. Bộ lọc **Status** và **Can operate** của Price setup liệt kê mọi tour ở cùng trạng thái.
2. **Biểu giá đại lý**: **Supply › Agency tiers**, tab **Agencies**, bấm **View tariff** ở một đại lý. Tour có
   trong danh sách với giá theo mùa và nhóm số khách. Tour đang bán mà báo giá không tính được thì nằm ở danh sách
   riêng kèm lý do.
3. **TripPlanner**: trang tour hiện **From $X**, giá bán lẻ gợi ý thấp nhất mỗi khách cho 2 khách trong các giá đại
   lý còn hiệu lực. Giá tạm không bao giờ hiện ở đó.

## 10. Khi có gì đó không đúng

| Bạn thấy | Thì |
|---|---|
| **Check** liệt kê lỗi | Sửa đúng sheet, dòng, cột được nêu trong file rồi kiểm lại; chưa có gì được ghi |
| **Check** báo một ô đã được sửa trên form sau khi tải file | Có người đã lưu giá trị mới hơn trên form tour hoặc chuyến khởi hành: tải file mới rồi gõ thay đổi của bạn vào đó, hoặc sửa trên form |
| Tour cứ ở **Load supplier rates** | Một bảng giá vẫn là nháp, hoặc giá không phủ năm tới: nhờ người thứ hai công bố |
| Không thấy nút duyệt | Bạn lập phiên bản này: người thứ hai duyệt |
| Dải thông báo **No approved agency pricing rule is in force** | Không tour nào có giá từ giá nhà cung cấp; đề xuất quy tắc trên **Pricing rules & FX**; một người thứ hai có vai trò Contracting hoặc Booking admin duyệt |
| Trang từ chối một thay đổi | Vai trò của bạn không có quyền đó; hỏi chủ nền tảng |
| Phòng DMC giữ bằng allotment vẫn hiện theo yêu cầu | Đêm đó đã trong số ngày nhả phòng, allotment đã hết, hoặc một DMC khác định giá phòng (chỉ phòng được giữ của chính DMC đó được tính) |
| **Import supplier pack** từ chối một cột về ngân hàng | Thông tin ngân hàng (IBAN, SWIFT, số tài khoản) không bao giờ được nhập từ file: xoá cột đó và nhập ở thẻ **Bank** của nhà cung cấp |
| Gói nhà cung cấp báo hợp đồng đã công bố | Điều khoản mới là hợp đồng mới: đổi **Title** hoặc **Valid from** trên sheet **Terms** |
| **Excel** báo hợp đồng có quá nhiều dòng | Tách hợp đồng, hoặc tăng **Rate sheet: most rows in one workbook** trên **Supply › Pricing policy** |
| Bạn không nhận được e-mail về một hợp đồng sắp hết hạn | Vai trò của bạn (hoặc, với vai trò tuỳ chỉnh, vai trò nó được sao chép từ đó) không nằm trong **Contract expiring e-mail: staff roles**, vai trò tuỳ chỉnh của bạn không có quyền xem nhà cung cấp, tài khoản nhân viên của bạn không có địa chỉ e-mail, hoặc bạn nhận vai trò sau khi e-mail đã gửi; danh sách trên **Suppliers** vẫn hiện hợp đồng đó |

Trong giai đoạn dev, tech lead là kỹ sư trực: tạo issue Jira cho vấn đề thường, nhắn trực tiếp khi gấp. Gửi kèm địa
chỉ trang, mã tour, thời điểm và ảnh chụp màn hình.

## Nguồn (cho người bảo trì)

Đọc từ AA-Booking `main` ngày 13/11/2026: `frontend/ui/local/nav.tsx`, các trang `(staff)/pricing` và `messages.ts`
của chúng (workbench, versions, seasons), `suppliers/_parts/RateSheetDrawer.tsx`,
`backend/app/catalog/price_import.py` (cột, kiểm tra và các dòng Read me của file Excel), `CONTEXT.md` ("Tour price
chain", "Agency price tiers"), `docs/implementation-notes/AA-1091*.md`; AA-CIS-App `frontend/lib/adminIa.ts`,
`frontend/app/admin/reference-prices/messages.ts`, `frontend/app/admin/platform/staff/messages.ts`,
`docs/implementation-notes/AA-1091-cis.md`. AA-1153 phần 2 (S290): `suppliers/_parts/InventoryTerms.tsx`,
`backend/app/supply/rate_sheet_export.py`, `rate_sheet_inventory.py`, `availability.py`, `CONTEXT.md` ("Hotel contracts
through DMCs"). AA-1177 (S290): `suppliers/_parts/ExpiringContracts.tsx`, `backend/app/supply/contract_expiry_mail.py`,
`CONTEXT.md` ("Add-on offers", e-mail hợp đồng sắp hết hạn). AA-1187 bước 2 (S297):
`suppliers/_parts/SupplierPackDrawer.tsx`, `backend/app/suppliers/pack_sheet.py`, `pack_template.py` (các dòng Read
me), `pack_import.py`, `CONTEXT.md` ("Supplier pack"). AA-1187 bước 3 (S298): `backend/app/catalog/price_import_pack.py`
(cột, sheet, kiểm tra và các dòng Read me của gói tour), `price_import_cells.py`,
`pricing/workbench/_parts/ImportDrawer.tsx`; câu trả lời về T01 Merge đọc từ AA-CIS-App
`api/routers/admin_pipeline/uploads.py` (`_decide_merge`), `fact_drafts.py` (`publish_fact_draft`) và
`services/quality/source_fanout.py`. AA-1379 / AA-1380 (S307): `backend/app/supply/rate_sheet_grid.py`,
`package_grid_export.py` (các dòng Read me), `package_grid.py`, `backend/app/catalog/package_rates.py`
(`publish_contract`), `pricing/workbench/_parts/PackageGridDrawer.tsx`, `CONTEXT.md` ("DMC package rate"). AA-1381 /
AA-1382 (S307): `backend/app/supply/package_price.py`, `backend/app/suppliers/quick_add.py`,
`backend/app/supply/template_lists.py` (các cột có danh sách chọn), `workbook_lists.py` (dòng Read me),
`pricing/workbench/_parts/PackagePriceDrawer.tsx`, `suppliers/_parts/QuickAddDmcDrawer.tsx`.
Từ AA-1353 (S313), các mục `CONTEXT.md` đó nằm ở `docs/context/pricing.md` ("Tour price chain", "Agency price tiers",
"DMC package rate") và `docs/context/supply-model.md` ("Hotel contracts through DMCs", "Add-on offers", "Supplier pack")
của AA-Booking.
Quyết định: ADR gốc 0005, 0005b và 0019. Giữ trang này khớp với
[booking-price-setup.md](booking-price-setup.md).
