---
id: PROD-01-pilot-service
title: Mô hình phục vụ pilot
description: Cách Adventure Asia phục vụ một chuyến đi đã bán trong pilot với đội ba người - chuỗi báo cấp trên 24/7 theo vai trò, khiếu nại và thời hạn trả lời, phản hồi sau chuyến đi, điểm DMC - mỗi con số là một mặc định kèm thiết lập hoặc quyết định thay đổi nó.
type: explanation
status: active
owner: nghiep
audience: [owner, staff, engineer, cto, agent]
applies_to: [aa-booking-dev-api, aa-crm-dev-api, ecosystem]
last_reviewed: 2026-12-24
review_every_days: 30
related: [PROD-01-go-live-gate, PROD-01-pilot-cash-flow, OPS-04, GUIDE-16, GUIDE-12-booking, GUIDE-15-stakeholders]
nav: operations
lang: vi
translation_of: docs/ops/go-live/pilot-service-model.md
---

# Mô hình phục vụ pilot

Trang này nói Adventure Asia (AA) chăm sóc một chuyến đi đã bán cho đại lý đối tác thế nào, từ lúc xác nhận tới phản
hồi sau chuyến đi. Trang được thiết kế cho đội ba người ([vai trò](../../guides/roles-who-does-what.vi.md)). Bản gốc
tiếng Anh là [pilot-service-model.md](pilot-service-model.md). Phần tiền nằm ở trang
[dòng tiền và điểm hoà vốn của pilot](pilot-cash-flow.md).

> [!NOTE]
> Mọi thời hạn và trọng số dưới đây là **mặc định**. Mỗi mục ghi thiết lập pricing policy của Booking để thay đổi nó
> (Booking › Supply › **Pricing policy**, một người thứ hai duyệt) hoặc, khi chưa có thiết lập, quyết định của chủ
> doanh nghiệp để xác nhận hay thay đổi nó. Các câu hỏi mở nằm trong
> [agenda chủ doanh nghiệp](../../guides/working-rules/stakeholder-communication.vi.md#các-mục-agenda-đang-mở).

## Ai nằm trong chuỗi

AA chỉ bán cho đại lý (B2B). Đại lý sở hữu khách du lịch: AA không giữ liên hệ của khách trong chuyến đi của đại lý,
nên AA biết sự cố qua đại lý hoặc qua DMC (đơn vị điều hành tại điểm đến), không bao giờ qua khách.

| Bên | Vai trò khi phục vụ | Liên hệ qua |
|---|---|---|
| DMC (điều hành tại điểm đến) | Người xử lý đầu tiên tại chỗ: hướng dẫn viên, tài xế, khách sạn, một đường dây khẩn cấp 24/7 tại chỗ theo hợp đồng | Khách và đại lý, qua giấy tờ chuyến đi |
| Đại lý | Giữ quan hệ với khách; báo sự cố cho AA; trả lời khách của mình | Kênh B2B của AA |
| Nhân viên nội dung + B2B | Tuyến đầu của AA trong giờ làm việc: B2B desk, yêu cầu nhà cung cấp, kiểm tra chuyến đi, tiếp nhận khiếu nại | E-mail và chat của B2B desk |
| Chủ doanh nghiệp | Quyết mọi việc dính tới tiền hoặc một cam kết thương mại: miễn phí, hoàn tiền, bồi thường, đổi DMC; người thứ hai trực | Điện thoại, do nhân viên hoặc người trực chuyển lên |
| Tech lead | Sự cố nền tảng (các mức độ của trang [ứng phó sự cố](../incident-response.md)); kỹ sư trực | Cảnh báo và tin nhắn trực tiếp |

## Chuỗi báo cấp trên 24/7

Chuỗi có bốn cấp. Một cấp chuyển vụ việc lên khi không xử lý xong trong thời hạn ở bảng.

```mermaid
flowchart LR
  dmc["Đường dây 24/7 của DMC<br/>[Cấp 0]"]
  duty["Người trực của AA<br/>[Cấp 1]"]
  owner["Chủ doanh nghiệp<br/>[Cấp 2]"]
  tech["Tech lead<br/>[Cấp 3, chỉ hệ thống]"]
  dmc -->|"không xử lý được tại chỗ, hoặc dính tới tiền"| duty
  duty -->|"tiền hoặc cam kết, hoặc chưa xong đúng hạn"| owner
  duty -->|"nền tảng bị lỗi"| tech
```

| Cấp | Ai | Khi nào hành động | Thời hạn trả lời (mặc định) | Cái gì thay đổi mặc định |
|---|---|---|---|---|
| 0 | Đường dây 24/7 của DMC | Mọi việc tại chỗ trong chuyến đi | Theo hợp đồng DMC | Hợp đồng DMC |
| 1 | Người trực của AA: trong giờ làm việc là nhân viên nội dung + B2B; ngoài giờ là người giữ điện thoại trực tuần này | Đại lý hoặc DMC báo một sự cố DMC không tự xử lý được | Xác nhận sự cố trong chuyến đi trong 30 phút, bất kỳ giờ nào | Quyết định của chủ doanh nghiệp (chưa có thiết lập) |
| 2 | Chủ doanh nghiệp | Hoàn tiền, miễn phí, bồi thường, thay DMC, hoặc một vụ cấp 1 còn mở sau 2 giờ | Quyết trong 4 giờ khi đang có chuyến đi, nếu không thì trong 2 ngày làm việc | Quyết định của chủ doanh nghiệp (chưa có thiết lập) |
| 3 | Tech lead | Nền tảng chặn công việc (một trang lỗi, không lưu được booking) | SEV1 bất kỳ giờ nào; SEV2 trong cùng ngày làm việc ([ứng phó sự cố](../incident-response.md#severity)) | Trang ứng phó sự cố |

Giờ làm việc là thứ Hai tới thứ Sáu theo múi giờ vận hành của Booking (dòng thiết lập `b2b_ops_timezone`, hiện là
Asia/Ho_Chi_Minh). Ngoài giờ làm việc, mặc định điện thoại trực luân phiên theo tuần giữa nhân viên nội dung + B2B và
chủ doanh nghiệp; tech lead chỉ giữ nó cho sự cố nền tảng. Ai giữ là một
[câu hỏi mở](../../guides/working-rules/stakeholder-communication.vi.md#các-mục-agenda-đang-mở) cho chủ doanh nghiệp.

Một sự cố nền tảng SEV1 cũng phải tới chủ doanh nghiệp trong 30 phút, như trang ứng phó sự cố đã quy định. Chủ doanh
nghiệp trở thành người thứ hai trực cảnh báo cùng với buổi diễn tập cảnh báo của dòng GL-05 trong cổng go-live.

### Thời hạn hệ thống đã áp dụng

Đây là các thiết lập pricing policy của Booking, nên chúng hiện trên B2B desk và trong lời nhắc. Giá trị là mặc định
được seed; giá trị đang chạy nằm trên trang **Pricing policy**.

| Việc | Thiết lập | Mặc định được seed |
|---|---|---|
| AA nhận hoặc từ chối một dòng on-request | `b2b_on_request_answer_business_days` | 1 ngày làm việc |
| Desk đánh dấu một dòng on-request là "sắp đến hạn" | `b2b_on_request_due_soon_hours` | 4 giờ trước hạn |
| Nhà cung cấp trả lời một yêu cầu nhà cung cấp | `supplier_request_answer_hours` | 24 giờ |
| Lời nhắc đầu tiên tới nhà cung cấp chưa trả lời | `supplier_request_first_reminder_hours` | 12 giờ |
| Số lời nhắc tối đa trước khi nhân viên gọi điện cho nhà cung cấp | `supplier_request_max_reminders` | 6 |

### Sự cố của một chuyến khởi hành

Khi một sự kiện ảnh hưởng cả một chuyến khởi hành (thời tiết, đường sá, sức khoẻ, chính trị, nhà cung cấp, khác),
nhân viên gắn cờ trên chuyến khởi hành từ **B2B desk** và gỡ cờ khi sự kiện qua đi. Các đại lý có khách trên chuyến đó
thấy cờ qua luồng tin của họ. Cờ không phải khiếu nại: cờ ghi lại sự kiện; khiếu nại ghi lại điều đại lý yêu cầu AA
khắc phục.

## Khiếu nại

### Tiếp nhận

1. Đại lý gửi khiếu nại tới kênh B2B của AA (e-mail hoặc chat). Khiếu nại của DMC về một đại lý đi theo cùng các bước.
2. Người trực xác nhận với đại lý trong thời hạn của loại khiếu nại đó (bảng tiếp theo).
3. Cho tới khi Booking có bản ghi khiếu nại, nhân viên giữ một sổ khiếu nại dùng chung, mỗi khiếu nại một dòng: ngày giờ
   nhận, đại lý, mã trip case, loại, người phụ trách, ngày trả lời, kết quả, và có phải do DMC gây ra không. Đưa sổ này
   vào Booking là một việc tiếp theo.
4. Người phụ trách khiếu nại hỏi DMC tường trình ngay trong ngày khi DMC liên quan.
5. Câu trả lời cho đại lý nêu điều đã xảy ra, điều AA đã làm và mọi kết quả về tiền mà chủ doanh nghiệp đã duyệt.

### Loại khiếu nại và thời hạn trả lời

| Loại | Ví dụ | Xác nhận (mặc định) | Trả lời đầy đủ (mặc định) |
|---|---|---|---|
| Khẩn, trong chuyến đi | Không có xe đón, khách sạn từ chối booking, lo ngại về an toàn | 30 phút, bất kỳ giờ nào | Một phương án khả thi trong 2 giờ; DMC xử lý tại chỗ |
| Thường | Dịch vụ kém hơn mô tả, hướng dẫn viên tới muộn, sai loại phòng | 1 ngày làm việc | 5 ngày làm việc |
| Yêu cầu tiền | Yêu cầu hoàn tiền hoặc bồi thường | 1 ngày làm việc | Chủ doanh nghiệp quyết trong 10 ngày làm việc |

Mọi giá trị trong bảng này là quyết định của chủ doanh nghiệp; chưa giá trị nào là thiết lập.

### Ai trả tiền

- **Do DMC gây ra.** AA đòi DMC chi phí theo hợp đồng. Khoản DMC hoàn lại được chuyển cho đại lý. AA không bao giờ gánh
  phí hay lỗi của nhà cung cấp: cùng quy tắc mà phí huỷ áp dụng (xem
  [dòng tiền](pilot-cash-flow.md#cancellations)).
- **Do AA gây ra** (sai giá, bỏ sót yêu cầu nhà cung cấp). Chỉ chủ doanh nghiệp duyệt một khoản thiện chí; mặc định
  không ủy quyền khoản nào.
- **Do đại lý gây ra** (sai thông tin khách, đổi muộn). AA không trả; nhân viên giúp đặt lại theo giá của nhà cung cấp.

## Phản hồi sau chuyến đi

Đại lý xin khách đánh giá: CRM có sẵn mẫu quy trình **Ask for a review after the trip**, tạo một việc cho đại lý 3 ngày
sau khi chuyến đi hoàn tất. AA xin phản hồi của đại lý, không phải của khách.

1. Khi một trip case chuyển sang **completed**, nhân viên xin đại lý phản hồi trong 5 ngày làm việc (mặc định, quyết
   định của chủ doanh nghiệp).
2. Đại lý chấm bốn điểm từ 1 (kém) tới 5 (xuất sắc): DMC tại chỗ (hướng dẫn viên, tài xế, đúng giờ), khách sạn so với
   mô tả, cách AA xử lý câu hỏi và sự cố, và giấy tờ cùng thông tin trước khởi hành.
3. Nhân viên nhập bốn điểm và nhận xét vào sổ khiếu nại, trên một dòng phản hồi của trip case. Mặc định, một điểm thấp
   (2 trở xuống) mở một khiếu nại loại thường.

## Điểm DMC

Điểm DMC giúp chọn giữa các DMC cho cùng một tour và mở một buổi xem xét DMC phục vụ đại lý kém. Điểm được tính mỗi quý
cho mọi DMC có chuyến đi hoàn tất trong quý.

| Phần | Đo thế nào | Nguồn | Trọng số (mặc định) |
|---|---|---|---|
| Trả lời đúng hạn | Tỷ lệ yêu cầu nhà cung cấp được trả lời trong `supplier_request_answer_hours` | Yêu cầu nhà cung cấp trong Booking | 25 % |
| Xác nhận | Tỷ lệ dòng được yêu cầu mà DMC xác nhận thay vì từ chối | Supplier booking trong Booking | 20 % |
| Sự cố | Số chuyến khởi hành bị gắn cờ mã "supplier" trên 10 chuyến đi hoàn tất, không có thì 5 điểm, giảm dần tới 1 | Sự cố chuyến khởi hành trong Booking | 15 % |
| Khiếu nại | Số khiếu nại do DMC gây ra trên 10 chuyến đi hoàn tất, chấm cùng cách | Sổ khiếu nại | 15 % |
| Phản hồi của đại lý | Điểm trung bình phần DMC trên các dòng phản hồi | Sổ khiếu nại | 25 % |

Mỗi phần quy về thang 1 tới 5, và điểm là trung bình có trọng số. Mặc định, một DMC có ít nhất 3 chuyến đi hoàn tất trong
quý và điểm dưới 3.0 được xem xét cùng chủ doanh nghiệp: trao đổi với DMC, đổi điều khoản hợp đồng, hoặc định giá cùng
tour đó với một DMC khác. Trọng số, số chuyến tối thiểu và ngưỡng xem xét là quyết định của chủ doanh nghiệp; chưa giá
trị nào là thiết lập, và việc biến chúng thành thiết lập thuộc về việc tiếp theo đưa sổ khiếu nại vào Booking.

> [!WARNING]
> Dữ liệu trên Dev là mô phỏng. Điểm DMC tính trên Dev không nói gì về một DMC thật; chỉ tính điểm thật đầu tiên từ các
> chuyến đi pilot.

## Liên quan

- [Cổng go-live](README.md): dòng GL-05 (đường trực) liên kết tới trang này.
- [Dòng tiền và điểm hoà vốn của pilot](pilot-cash-flow.md)
- [Ứng phó sự cố](../incident-response.md)
- [Hướng dẫn vận hành Booking admin](../../guides/booking-admin-runbook.vi.md): B2B desk, yêu cầu nhà cung cấp và kiểm
  tra chuyến đi
- [Vai trò: ai làm gì](../../guides/roles-who-does-what.vi.md)
