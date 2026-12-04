---
id: GUIDE-12-commercial-site
title: Runbook trang thương mại
description: Trang thương mại Adventure Asia Partner hiện gì cho đại lý du lịch, giá trên trang lấy từ đâu, một thay đổi chữ hay giá lên trang thế nào, kiểm gì sau mỗi lần đổi, và làm gì khi có gì đó sai.
type: how-to
status: draft
owner: nghiep
audience: [owner, staff, engineer]
applies_to: [website]
last_reviewed: 2026-12-04
review_every_days: 90
related: [GUIDE-12, GUIDE-12-cis-admin]
lang: vi
translation_of: docs/guides/commercial-site-runbook.md
---

# Runbook trang thương mại

Thuộc bộ [truy cập và vận hành các app](app-access-and-operations.md). Bản tiếng Anh của trang này là
[commercial-site-runbook.md](commercial-site-runbook.md).

## 1. Trang này là gì

- **Địa chỉ:** `https://partners.lumiguides.it.com` (tên miền con của tên miền Dev, cho tới khi tên miền công ty sẵn
  sàng).
- **Người xem:** chỉ đại lý du lịch (B2B). Trang giới thiệu một gói duy nhất, **Adventure Asia Partner**, gồm ba phần:
  Content Studio (gói nền), CRM (tính theo người dùng) và TripPlanner (tính theo trang).
- **Trang không làm gì:** không mở tài khoản, không thu tiền, không có biểu mẫu. Yêu cầu demo là một đường link gửi
  e-mail tới hộp thư công ty. Tài khoản, lời mời và hoá đơn nằm trong các app (CIS, app của đại lý, Booking).
- **Ngôn ngữ và tiền tệ:** chỉ tiếng Anh, giá chỉ bằng USD.
- **Công cụ tìm kiếm:** ẩn khỏi Google (`noindex`) cho tới khi chủ doanh nghiệp chọn pháp nhân ký hợp đồng và luật sư
  đã đọc các trang pháp lý.
- **Các trang:** trang chủ, trang 404 và bốn trang pháp lý: `/privacy`, `/terms`, `/cookies`, `/security`. Privacy,
  terms và cookies ghi "Draft – pending legal review"; mọi trang ghi "Operated by Adventure Asia (legal entity being
  confirmed)".
- **Không thu dữ liệu:** không cookie, không lưu trên trình duyệt, không công cụ theo dõi, không script hay font của
  bên thứ ba.

## 2. Ai làm gì

| Việc | Ai |
|---|---|
| Quyết giá, các gói, ưu đãi sáng lập và giá ra mắt | Chủ doanh nghiệp |
| Đổi giá hoặc cài đặt thương mại trong CIS admin (Plans và Settings) | Quản trị viên (tech lead), theo quyết định của chủ doanh nghiệp |
| Chép giá trị mới vào trang và đăng | Kỹ sư (agent), qua một thay đổi có review trong repository của trang |
| Duyệt câu chữ pháp lý (pháp nhân, privacy, terms) | Chủ doanh nghiệp, rồi luật sư |

## 3. Giá trên trang

- Nguồn của mọi con số là CIS admin: **Plans & add-ons** và các cài đặt thương mại (gói được ưu đãi sáng lập, sản
  phẩm combo, chế độ phí gói).
- Trang giữ một bản chép đã review của các giá trị đó trong một file (`content/pricing.json` trong repository của
  trang). Trang không tự ghi con số nào; bước build viết mọi giá từ file đó.
- **Giá ra mắt (02/12/2026):** khi cài đặt CIS "Plan fees: charged or reference only" là `reference_only`, trang hiện
  bảng giá là **giá tham khảo** và ghi phí gói **miễn phí lúc ra mắt**. Các con số giữ nguyên. Khi cài đặt đổi, bản
  chép của cài đặt trong file của trang đổi trong cùng lần phát hành.
- Vì vậy đổi giá trên trang gồm hai bước: đổi trong CIS admin, rồi nhờ kỹ sư đăng lại trang. Bước build từ chối gói
  không có, giá sai hoặc tiền tệ khác USD.

## 4. Một thay đổi lên trang thế nào

1. Kỹ sư sửa chữ trên trang hoặc file giá trong repository của trang và mở pull request.
2. Các kiểm tự động chạy: build, luật của trang (chỉ tiếng Anh, `noindex`, chỉ USD, không có câu bị cấm, đủ bốn link
  pháp lý ở chân mọi trang, `security.txt` hợp lệ), kiểm HTML và một lần mở trang bằng trình duyệt không giao diện dưới
  đúng chính sách bảo mật thật.
3. Sau khi merge, workflow **Deploy** build trang, tải lên kho lưu trữ riêng phía sau CDN và xoá cache CDN. Bản mới lên
  sau vài phút.

## 5. Kiểm sau mỗi lần đổi

- Mở `https://partners.lumiguides.it.com` và bốn trang pháp lý: trang nào cũng mở được, nền sáng và tối đều đọc rõ.
- Giá và câu "giá tham khảo / miễn phí lúc ra mắt" khớp CIS admin.
- Trang vẫn ẩn khỏi công cụ tìm kiếm (`noindex`).
- Nút demo mở e-mail tới hộp thư công ty.

## 6. Những điều trang không bao giờ được nói

Cho tới khi đúng và được duyệt: chứng nhận hay nhãn tuân thủ, cam kết thời gian hoạt động hay hỗ trợ (SLA), kiểm thử
xâm nhập, logo khách hàng, lời khen hay số lượng khách hàng, và tính năng chưa ra (đại lý đặt qua AA, API mở hay
nhúng, tự đăng ký, thanh toán online).

## 7. Khi có gì đó sai

| Bạn thấy | Làm |
|---|---|
| Trang không mở | Báo kỹ sư: kỹ sư kiểm CDN và lần Deploy gần nhất; có thể đăng lại bản trước từ repository. |
| Giá khác CIS admin | Bản chép trên trang đang cũ: nhờ kỹ sư đăng lại giá hiện tại. CIS admin là đúng. |
| Một câu sai hoặc rủi ro (lời hứa, câu pháp lý) | Nhờ kỹ sư gỡ trong lần phát hành mới; câu chữ pháp lý chờ chủ doanh nghiệp và luật sư. |
| Đại lý muốn đăng ký trên trang | Trang không có đăng ký: nhân sự Adventure Asia tạo đại lý trong CIS admin và gửi lời mời. |

## 8. Phần tiếp theo

Biểu mẫu hỏi thông tin qua CRM (sau khi luật sư duyệt thông báo quyền riêng tư), trang giá có máy tính đọc thẳng các
gói trong CIS, trang chi tiết từng sản phẩm, và tên miền chính thức của công ty cùng việc mở cho công cụ tìm kiếm.
