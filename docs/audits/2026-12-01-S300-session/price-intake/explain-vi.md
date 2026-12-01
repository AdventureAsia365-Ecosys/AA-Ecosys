# Vì sao hai file tải về khó đọc, và hệ thống thật sự thiếu gì

Snapshot: `workbench.json` của trang Price setup, ngày 01/12/2026. Mã nguồn: AA-Booking `backend/app/...`.

## (a) Vì sao hai file tải về khó đọc

Cả hai file đều là **công cụ nhập liệu cho nhân viên AA**. Chúng không được làm để chủ doanh nghiệp đọc hay điền.

- **File thiết lập giá** ("Download workbook", các sheet Read me / Tours / Components / Prices / Departures / Room boards / Departure meeting):
  - Mỗi dòng có khoá là UUID (`Tour key`).
  - Sheet Components cần `Hotel code`, `Room type`, `Service code` của hệ thống (`catalog/price_import.py:9-13`).
  - Sheet Departures hỏi ngày khởi hành, nhưng tour của mình là tour thiết kế riêng, không có lịch khởi hành.
  - Sheet Prices chỉ có giá bán, không có cột giá vốn (`price_import.py:100-113`).
  - Người ngoài không biết điền gì vào đâu, và cũng không biết dòng nào đang thiếu.
- **File mẫu nhà cung cấp** (Supplier / Hotels & room types / Services / Rates / Terms / Lists) dùng để nhập **hợp đồng từng nhà cung cấp**: từng khách sạn, hạng phòng, dịch vụ, bảng giá theo mùa. Để báo giá cho đại lý ngay bây giờ thì không cần file này.

Bảng giá chị đã gửi trên Jira (PR-31) là chữ trong phần mô tả, không có file đính kèm. Bảng đó đã **đúng hình dạng hệ thống cần**:
- một khoảng ngày áp dụng;
- các cỡ đoàn 2 / 4 / 5-7 / 8 khách;
- giá USD mỗi người ở phòng đôi.

Chỉ còn thiếu: tour nào, giá vốn hay giá bán, phụ thu phòng đơn, giá trẻ em.

## (b) Hệ thống thiếu gì, tính theo tour (từ `workbench.json`)

| | Số tour |
|---|---|
| Tổng số tour có trong Booking | 893 |
| Đang trên danh mục CIS (`in_catalog`) | 844 |
| Tạm dừng hoặc ngừng (`not_served`, không có tên) | 49: bỏ qua |
| Đã có giá (`status = priced`, tính từ bảng giá nhà cung cấp) | 3 |
| … trong đó đại lý báo giá được ngay (`next_step = done`) | 2 (Philippines, Thailand) |
| … chỉ còn bật mở bán (`make_sellable`) | 1 (Okinawa, Nhật) |
| **Chưa có giá nào** (`no_components`, `hand_priced = 0`) | **841** |
| … trong đó có một đoạn giá chép từ trang tour gốc, chưa kiểm (`reference`) | 593 |
| Tour bất thường: đang bật bán nhưng chưa có giá chính thức, đại lý chưa báo giá được | 1 (Bumdra Trek, Bhutan, chỉ có giá tạm 2.450 USD) |

Có 892 tour bị đánh "thiếu ngày khởi hành" (`departures`). Con số này **không liên quan**: tour thiết kế riêng thì báo giá không cần ngày khởi hành (dòng `tp:` không có departure là `on_request`, xem `b2b/quotes.py` docstring ~l.59-60).

Trên Dev, quy tắc giá b2b đã duyệt và tỷ giá BTN/EUR/VND đã có (`rules`, `fx_currencies` trong snapshot). Vậy với 841 tour, dữ liệu còn thiếu là **giá**. Sau khi có giá, phía AA còn ba bước: nhập thành bản giá, một người thứ hai duyệt (hoặc chủ doanh nghiệp tự duyệt), rồi bật mở bán trên trang của tour (không dùng cột Sellable của file nhập hay nút mở bán hàng loạt: hai chỗ này còn đòi thành phần). Một file nhập chứa tối đa 300 tour.

## (c) Chị hoặc đội điều hành cần đưa gì: file mới

File mới: `/home/nghiep/projects/AA-Ecosys/.tmp-session/S300/workbook/out/AA-bang-du-lieu-tour-can-bo-sung.xlsx`. Sinh bằng `build_intake.py` và chỉ đọc `workbench.json`.

- **Hướng dẫn**: giải thích ngắn bằng tiếng Việt, nghĩa từng màu, và một dòng ví dụ điền đủ.
- **Tổng quan**: theo từng nước. Gồm số tour, đã có giá, đang bán, báo giá được ngay, cần bổ sung, có giá tham khảo.
- **Từng tour**: 844 dòng, xếp theo nước rồi theo tên.
  - Cột xám (hệ thống điền sẵn): Nước, Tên tour, Số ngày, Đang bán?, Đang thiếu, Giá tham khảo hiện có.
  - Cột vàng **bắt buộc**:
    - Giá áp dụng từ / đến ngày.
    - Tiền tệ, mặc định USD. Giá bán cho đại lý chỉ nhận USD hoặc EUR (tiền bán có tỷ giá trên Dev). VND hoặc BTN chỉ dùng cho giá vốn của nhà cung cấp; khi đó quy tắc giá tự tính ra giá bán USD.
    - "Giá này là": giá vốn nhà cung cấp hoặc giá bán cho đại lý.
    - Giá mỗi người ở phòng đôi theo 7 cỡ đoàn **1, 2, 3, 4, 5–7, 8–10, 11+**. Đây là các band policy đang dùng (`pricing/pax_bands.py:8-9`, `describe()` l.120). Hàng nhập tay chấp nhận band bất kỳ, nên cỡ nào nhà cung cấp không báo thì để trống.
  - Cột vàng **không bắt buộc**: nhà cung cấp, email, tên mùa, phụ thu phòng đơn, giá trẻ em + độ tuổi, giá em bé, chắc chắn hay tạm tính, giá đã gồm / chưa gồm, điều kiện hủy, ghi chú.
  - Mỗi mùa một dòng: chép dòng cũ rồi sửa ngày.
  - Cột cuối (ẩn) là `tour_key`, để AA nhập lại vào hệ thống.
  - Dòng đã có giá được tô xanh và ghi "Không cần điền".
- **Ví dụ**: 2 dòng (thấp điểm, cao điểm), số liệu bịa, có nhãn rõ. Kèm cách hệ thống tính giá:
  - Đoàn lẻ cộng 1 phụ thu phòng đơn (`b2b/hand_price.py:168-172`).
  - Công thức: người lớn × giá + trẻ em × giá trẻ em + phòng đơn × phụ thu (`hand_price.py:181-189`).
  - Đoàn nằm ngoài mọi band sẽ nhận 409 `price_not_published` (`hand_price.py:85-87`).

Những gì **không hỏi**: ngày khởi hành, mã khách sạn / dịch vụ / nhà cung cấp, cách gắn component. AA tự suy ra hoặc tự làm.

## (d) AA làm gì sau khi nhận file (đường kỹ thuật)

**Đường A: giá nhập tay làm giá đại lý (nhanh nhất).** Code có từ PR #353, `b2b/hand_price.py:4-9`, `quotes.py:653-655`.

1. Chuyển mỗi dòng của "Từng tour" thành các dòng **sheet `Prices`** của file thiết lập giá (`price_import.py:14-19`, `100-113`). Cách ghép cột:
   - `Tour key` lấy từ cột ẩn; `Channel = b2b`; `Season` lấy từ Tên mùa.
   - `Valid from/to`, `Currency` lấy theo cột tương ứng.
   - Mỗi ô giá cỡ đoàn không trống thành 1 dòng, `Pax min/Pax max` lần lượt 1/1, 2/2, 3/3, 4/4, 5/7, 8/10, 11/(trống = mở; `pax_max` None hợp lệ, `price_import.py:201`, `353`).
   - `Price per person`, `Child price`, `Infant price`, `Single supplement` lấy theo cột tương ứng.

   Import xong, mỗi tour có một **bản giá nháp** (`source = import`).
   - Nếu "Giá này là" = **giá vốn** thì sheet Prices không có cột net. Phải nhập ở tab **Versions** của tour, ô "Net cost / person" (`PriceMatrixEditor.tsx:142`). Hệ thống tính giá bán theo quy tắc b2b và giữ lại net (`catalog/trip_plan_prices.py:5-10`).
   - Nếu nhập giá bán qua workbook thì `net_cost_usd = 0` (`hand_price.py:27-28`): không theo dõi được lợi nhuận.
   - Đề xuất code: thêm cột `Net cost / person` vào sheet Prices để nhập hàng loạt được giá vốn.
2. Người làm bấm **Submit** từng bản nháp trên tab Versions (có lý do ≤ 300 ký tự). Người thứ hai có quyền `price_version.approve` **duyệt** (`routers/price_versions.py:633-649`). Chủ doanh nghiệp tự duyệt được chỉ khi công tắc policy đang bật.
3. **Bật mở bán**: Catalog > Trip plans > tour > Commercial drawer > tick **Sellable** > Save (`CommercialDrawer.tsx:183`). Bước này gọi `PUT /trip-plans/{key}/commercial` và chỉ cần một giá đã duyệt (`trip_plan_prices.py:573-578`).
   - **Không** dùng cột Sellable của workbook hay nút bulk "Make sellable": cả hai từ chối tour không có component (`price_import.py:581-584`; `price_workbench.py:452-453`).
   - Với 841 tour, việc này là bấm tay từng tour. Đề xuất code: nới hai cổng này cho tour đã có bản giá published.
4. Đại lý thấy tour (mặc định assortment `all`) và gửi yêu cầu báo giá.
   - Giá lấy theo dòng band. Dòng báo giá luôn là `on_request`.
   - Sau đó hold rồi confirm; dòng mở trên bàn on-request và AA xác nhận tay.
   - **Chưa có test end-to-end cho hold/confirm của dòng giá tay.** Test AA-1189 chỉ phủ quote/tariff/products (`tests/integration/test_aa1189_hand_price_api.py:106-180`).

**Đường B: mỗi tour một dịch vụ "gói" của nhà cung cấp.** Làm khi muốn trang Price setup báo "Done" và có liên kết nhà cung cấp.

1. Dùng file mẫu nhà cung cấp:
   - Supplier;
   - Services: 1 dòng/tour, `Type = activity`, `Unit = person`;
   - Rates: theo band;
   - Terms: điều kiện hủy.
2. Người thứ hai kích hoạt nhà cung cấp và publish hợp đồng (`supplier pack activation`; `suppliers/service.py:766-783`).
3. Trong file thiết lập giá:
   - sheet Components: `Day = 1`, `Service code = SVC-…`;
   - sheet Tours: `Sellable = yes`, `No-hotel nights = 1; …; days-1` kèm lý do (`price_import_pack.py:14-16`, `418-440`).

   Cách đánh dấu "không cần khách sạn" là lách nghĩa của cổng N1 (`catalog/operability.py:7-9`). Ops cũng sẽ không thấy khách sạn. Chỉ nên làm khi chủ doanh nghiệp chấp nhận điều đó.

Các cột nhà cung cấp, email và điều kiện hủy trong file mới đủ để AA làm đường B sau này mà không phải hỏi lại.

## (e) Câu "cách nhanh" trên trang quyết định có đúng không

**Phần lớn đúng.** Từ PR #353, tour không có component nhưng có bản giá published sẽ được báo giá cho đại lý từ dòng b2b của bản đó, khớp theo ngày và theo band. Việc gắn nhà cung cấp làm sau được (`hand_price.py:4-26`, `quotes.py:656-662`).

**Ba chỗ chưa chính xác:**
1. "Bán được ngay khi giá được duyệt" là **sai**. Duyệt chỉ publish giá. Mở bán là một công tắc riêng, và với tour này chỉ bật được ở Commercial drawer (`trip_plan_prices.py:573-578`).
2. "Duyệt" nghĩa là một **người thứ hai** duyệt bản đã submit. Chủ doanh nghiệp tự duyệt được chỉ khi công tắc policy đang bật (`price_versions.py:633-649`).
3. Công cụ nhân viên vẫn nói ngược lại:
   - Price setup vẫn hiện "Add hotels & services", không bao giờ "Ready to sell" (`price_workbench.py:149-156`).
   - Dòng Read me của workbook (`price_import.py:135`) và guide `docs/guides/booking-price-setup.md:63-64` vẫn ghi "Hand prices alone never make a tour Ready to sell". Câu này đã lỗi thời từ #353.

Thêm hai điểm:
- Mọi yêu cầu đều ở trạng thái chờ xác nhận.
- Đoàn nằm ngoài mọi cỡ đã có giá thì không báo giá được.

**Câu đề xuất thay trên trang của chị** (tiếng Việt, trung tính, không mã issue, không tên người):

> **Cách nhanh:** với mỗi tour, chỉ cần một bảng giá: giá cả tour cho mỗi người (ở chung phòng đôi) theo từng cỡ
> đoàn, kèm khoảng ngày áp dụng. Người điền dùng file "Bảng dữ liệu tour cần bổ sung"; AA nhập file đó vào hệ thống.
> Một người thứ hai kiểm và duyệt giá, sau đó AA bật mở bán cho tour. Từ lúc đó đại lý thấy giá và gửi yêu cầu được.
> Mọi yêu cầu ở trạng thái chờ xác nhận: AA hỏi lại nhà cung cấp rồi mới chốt với đại lý. Đoàn có số khách chưa có
> giá thì chưa báo giá được. Việc gắn khách sạn và dịch vụ của từng nhà cung cấp làm sau, không cần cho bước này.

## Câu hỏi còn mở

- **PR #353 đã chạy trên Dev chưa?** Chưa kiểm live. Snapshot ghi `hand_priced = 0`, nên chưa có bản giá tay nào.
- **Hold / confirm** của một dòng giá tay chưa được test end-to-end.
- **Có nên nới hai cổng mở bán hàng loạt** (workbook Sellable, bulk Make sellable) cho tour có bản giá published không? `next_step` của các tour này có nên ra `done` không?
- **Nhà cung cấp báo giá vốn hay giá bán?** Câu trả lời quyết định nhập qua Versions (Net cost) hay qua sheet Prices.
- **Có người thứ hai giữ quyền `price_version.approve`** không, hay sẽ dùng công tắc tự duyệt của chủ doanh nghiệp?
