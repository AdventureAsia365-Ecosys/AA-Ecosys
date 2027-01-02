---
id: GUIDE-17
title: "Hộp việc Today: runbook kiểm thử"
description: Cách kiểm thử bằng tay trang Today của CIS admin và Booking admin - Today hiện gì cho từng vai trò, các bước kiểm có số thứ tự kèm đường bấm, kết quả cần thấy và chỗ có thể hỏng, cùng các bước chỉ tech lead làm được (View as, preset, quyết định của chủ doanh nghiệp, công tắc cài đặt).
type: how-to
status: draft
owner: nghiep
audience: [engineer, owner, staff]
applies_to: [aa-cis-admin, aa-cis-api, aa-booking-admin, aa-booking-api, aa-crm-api]
last_reviewed: 2026-12-09
review_every_days: 30
related: [GUIDE-16, GUIDE-12-cis-admin, GUIDE-12-booking, GUIDE-12-crm, GUIDE-12]
nav: guides
nav_order: 2
lang: vi
translation_of: docs/guides/today-inbox-test-runbook.md
---

# Hộp việc Today: runbook kiểm thử

Trang này hướng dẫn tech lead kiểm thử trang **Today** của CIS admin và Booking admin trên Dev. Mỗi bước có đường bấm,
kết quả cần thấy và chỗ có thể hỏng. Bản tiếng Anh là [today-inbox-test-runbook.md](today-inbox-test-runbook.md). Ai
làm gì nằm ở [Vai trò: ai làm gì](roles-who-does-what.vi.md).

> [!NOTE]
> Phần A đã chạy chỉ-đọc trên Dev ngày 09/12/2026 bằng các tài khoản nhân sự E2E, và chạy lại chiều cùng ngày sau khi
> sửa các lỗi nó tìm thấy. Kết quả, lần kiểm lại và ảnh chụp nằm trong
> [báo cáo UAT Today S309](../audits/2026-12-09-S309-today-uat/README.md). Phần B cần tài khoản riêng của tech lead và
> chưa chạy.

## Today là gì

Today là trang mở đầu của mỗi ứng dụng nhân sự. Nó liệt kê việc đang chờ bạn, việc gấp nhất lên trước. Mỗi dòng mở
trang xử lý việc đó với cùng bộ lọc, nên con số trên trang đó khớp với con số trên Today.

| Ứng dụng | Địa chỉ | Các dải | Ai thấy gì |
|---|---|---|---|
| CIS admin | `/admin/today` (Home › Today; `/admin/my-work` chuyển về đây) | Late, Due today, Decide, Do, Keep an eye on | Tech lead (quản trị) thấy mọi dòng, chip **Deploys** và các dòng nền tảng. Chủ doanh nghiệp không thấy các dòng kỹ thuật và chip Deploys. Nhân sự nội dung + B2B thấy các hàng việc nội dung: Review Queue, ảnh, thẻ địa điểm, bản mô tả nhà cung cấp. |
| Booking admin | `/today` (địa chỉ Dashboard cũ `/` chuyển về đây) | Late, Due today, Waiting (hàng việc Decide và Do), Keep an eye on | Quản trị viên thấy mọi hàng việc, tối đa bốn ô số, thẻ tiến độ thiết lập giá và khối bán hàng. Chủ doanh nghiệp thấy dải **Only you decide** trước tiên. Vai trò B2B desk thấy việc B2B: dòng on-request, yêu cầu gửi nhà cung cấp, hồ sơ chuyến đi. |

Quy tắc chung của hai trang:

- Dải không có dòng nào thì không vẽ. Các hàng việc có 0 mục gộp thành một dòng, "Nothing waiting in N queues".
- Hàng việc gửi kèm tên từng mục và có từ năm mục trở xuống thì hiện từng mục theo tên. Hàng việc không gửi mục
  (phê duyệt, hợp đồng sắp hết hạn, nhà cung cấp chờ kích hoạt) là một dòng kèm số đếm.
- Các dòng **Keep an eye on** không bao giờ cộng vào tổng.
- Chip nguồn ("CIS · checked 10:00", "Booking · checked 10:44") cho biết trang được đọc lúc nào. **Refresh** đọc lại
  mà không tải lại trang.
- Số đếm không đọc được thì nói rõ ("not available" hoặc "Could not load ..."). Không bao giờ hiện 0.

## Trước khi bắt đầu

1. Dùng trình duyệt máy tính rộng 1440 px. Với các bước trên điện thoại, dùng chế độ thiết bị của trình duyệt ở 390 px.
2. Đăng nhập CIS admin tại <https://aa-cis.lumiguides.it.com> và Booking admin tại
   <https://booking.lumiguides.it.com> bằng tài khoản mà bước đó nêu.
3. Mở sẵn console của trình duyệt (F12). Một bước bị coi là hỏng khi có lỗi đỏ trong console hoặc một lệnh gọi `/api/`
   thất bại.
4. Các tài khoản nhân sự E2E trên Dev được thiết kế chỉ-đọc. Thao tác ghi từ chúng trả về `403 e2e_read_only`. Đó là
   điều mong đợi, không phải lỗi.
5. Trong Phần A, không bao giờ bấm Approve, Reject, Publish, Assign hay Save. Mở hộp thoại, đọc, rồi bấm **Cancel**.

## Phần A: các bước mọi tài khoản quản trị đều chạy được

### CIS admin

1. **A1. Đăng nhập xong vào Today.** Đăng nhập CIS admin.
   - Cần thấy: địa chỉ kết thúc bằng `/admin/today` và breadcrumb ghi **Home / Today**. Các dòng nằm dưới Late, Due
     today, Decide, Do và Keep an eye on, gấp nhất lên trước. Chip **Deploys** ghi **Deploys: hold**,
     **Deploys: clear (CIS)** hoặc **Deploys: not checked**; tooltip của nó nói bảng job của Booking và Partner không
     được đọc. Chờ một phút rồi bấm **Refresh**: giờ trên chip đổi và trang không tải lại.
   - Có thể hỏng: lỗi console, một lệnh gọi `/api/` thất bại, một dải rỗng vẫn được vẽ, hoặc Refresh tải lại cả trang.

   ![CIS Today với dải Late, Decide và Keep an eye on, chip Deploys và các chip nguồn](images/today-test/cis-today-1440-light.png)

2. **A2. Số đếm của mỗi dòng bằng trang nó mở.** Với mỗi dòng, ghi lại số đếm, bấm **Open** và đọc tổng trên trang vừa mở
   (ví dụ "1–25 of 25").
   - Cần thấy: hai con số bằng nhau, và địa chỉ mang cùng bộ lọc. Hàng việc nhỏ hiện từng mục theo tên kèm thời gian
     đã chờ, và không bị đếm lại thành một dòng hàng việc. **Unread alerts** và **Held by policy** nằm dưới Keep an eye
     on và không cộng vào tổng.
   - Dòng **Live tours without a cover photo** mở **Photos › Tours** tại `/admin/photos?cover=missing&tab=tours`. Thanh
     trên ghi "N live tours without a cover photo" và danh sách có N dòng, đúng con số của dòng.
   - Dòng **Unread alerts** mở `/admin/notifications?unread=1` với bộ lọc chưa đọc đã bật: danh sách có đúng bằng số
     của dòng, tất cả đều chưa đọc.
   - Dòng Review Queue tính trễ theo ngày hạn của người duyệt, cùng quy tắc với Review Queue. Dòng mà ngày hạn của
     người duyệt chưa qua nằm dưới Decide kèm chip hạn ("due 12 Dec 2026"), không nằm dưới Late. Số trễ và số tới hạn
     hôm nay của nó bằng tổng của `/admin/review?due=late` và `?due=today`.
   - Có thể hỏng: một dòng mở trang không hiện con số của nó, một dòng Review Queue nằm dưới Late trong khi `?due=late`
     rỗng, hoặc dòng Unread alerts mở mọi thông báo.

3. **A3. Một con số nền tảng.** Đọc các dòng nền tảng trên Today, rồi mở **Home › Overview**.
   - Cần thấy: con số nền tảng của Today bằng số việc cần bạn trên trang trạng thái. Không có ô "Platform problems open"
     riêng. Nếu việc đọc trạng thái chậm, chip **Platform status** ghi "checking…" và các dòng CIS vẫn hiện.
   - Có thể hỏng: hai con số nền tảng khác nhau, hoặc các dòng CIS phải chờ việc đọc trạng thái.

4. **A4. Chuông và thông báo.** Bấm chuông trên thanh trên cùng.
   - Cần thấy: số trên chuông bằng dòng **Unread alerts** của Today, và bằng số dòng chưa đọc ở **View all**
     (`/admin/notifications`, **Unread only**). Mỗi dòng là một câu rõ nghĩa và mở trang xử lý nó. Bảng có **View all**
     và **Open Today**. Lời nhắc duyệt ghi "Tours wait for your review" và mở `/admin/review?assignee=me`. Từ lúc đăng
     nhập, trang xử lý cách tối đa ba lần bấm. Dòng nào nhắc tới một cài đặt thì ghi nhãn của cài đặt (ví dụ "Ops
     check: replies cut at their token ceiling alert (%)"), không bao giờ ghi khoá cài đặt.
   - Có thể hỏng: một dòng hiện mã sự kiện thô hoặc khoá cài đặt có dấu chấm, một dòng không có liên kết, hoặc số trên
     chuông khác dòng Unread alerts.

   ![Trang Notifications của CIS mở từ dòng Unread alerts, bộ lọc chưa đọc đã bật](images/today-test/cis-bell-1440-light.png)

5. **A5. Bộ lọc người duyệt ở Review Queue.** Mở **AA Catalogue › Review Queue**.
   - Cần thấy: cột **Reviewer** và bộ lọc người duyệt có All reviewers, Assigned to me, Unassigned, Late và Due today.
     Late và Due today chỉ có khi trạng thái là Pending; chọn trạng thái khác thì bộ lọc trở về all. Mỗi dòng đang chờ
     có người duyệt đều hiện chip hạn ("Due 12 Dec 2026"). Không cuộn ngang ở 390 px.
   - Có thể hỏng: một dòng đang chờ có người duyệt mà không có chip hạn, hoặc dòng Late có hạn chưa qua.

6. **A6. Liên kết thẳng vào Review Queue.** Mở trực tiếp `/admin/review?assignee=me`, rồi `?due=late`, rồi `?due=today`.
   - Cần thấy: mỗi địa chỉ chọn sẵn đúng lựa chọn của bộ lọc khi tải trang. Ô **Review Queue: assigned to you** trên
     Today bằng tổng của `?assignee=me`. Dải của ô theo dòng có hạn sớm nhất: Late, Due today, nếu không thì Decide.
     Khi không có gì được giao, ô nằm trong "Nothing waiting" và danh sách ghi "Nothing is assigned to you". `?due=late`
     rỗng ghi "No tour is late" và `?due=today` rỗng ghi "No tour is due today".
   - Có thể hỏng: bộ lọc không được chọn sẵn khi tải, hoặc danh sách đã lọc lại ghi chung "Review queue is empty". Chọn bộ lọc bằng tay không đổi địa chỉ; hiện tại nó chạy như vậy,
     nên hãy chia sẻ liên kết thẳng, không chia sẻ địa chỉ sau khi bấm.

   ![Review Queue mở ở assignee=me với bộ lọc chọn sẵn và trạng thái rỗng Nothing is assigned to you](images/today-test/cis-review-assigned-to-me-1440-light.png)

7. **A7. "Your job here" mở hướng dẫn vai trò.** Trên Today, bấm **Your job here**.
   - Cần thấy: trình đọc tài liệu mở [Vai trò: ai làm gì](roles-who-does-what.vi.md) tại mục vai trò của bạn (**Tech
     lead (admin)** với quản trị viên). Chuyển thanh trên cùng sang **VI**, tải lại, bấm **Việc của bạn ở đây**: trang
     tiếng Việt mở tại tiêu đề tiếng Việt của nó (**Tech lead (quản trị)**). Chuyển lại **EN** và bấm **Your job here**
     lần nữa: trang tiếng Anh mở tại **Tech lead (admin)**. Liên kết mang ngôn ngữ của nó (`&lang=en` hoặc `&lang=vi`)
     và trình đọc không ghi nhớ ngôn ngữ của liên kết bạn đã đi theo.
   - Có thể hỏng: liên kết tiếng Anh mở trang tiếng Việt, hoặc trang mở ở đầu trang thay vì ở mục của bạn.

   ![Trình đọc tài liệu mở tại mục Tech lead (admin) của hướng dẫn vai trò](images/today-test/cis-role-guide-1440-light.png)

8. **A8. Hướng dẫn khớp với trang.** Trong trình đọc tài liệu, mở hướng dẫn vai trò, mục **7. Day-to-day tasks › Start
   your day on Today** của runbook CIS admin, và mục **6. The menu** của runbook Booking admin.
   - Cần thấy: đủ mọi mục vai trò và gọi theo vai trò, không gọi tên người. Nút EN/VI hiện cùng các mục bằng tiếng
     Việt. Nội dung runbook khớp với những gì bước A1 đến A4 cho thấy: các dải, chip Deploys, View all và Open Today.
   - Có thể hỏng: thiếu một trang hoặc một mục, hoặc nội dung mô tả một trang trông khác.

9. **A9. Địa chỉ cũ và đăng nhập.** Trong cửa sổ ẩn danh, chưa đăng nhập, mở `/admin/my-work?x=1`, rồi
   `/admin/review?assignee=me`, rồi liên kết hướng dẫn vai trò
   `/admin/docs?path=docs%2Fguides%2Froles-who-does-what.md#doc-tech-lead-admin`.
   - Cần thấy: `/admin/my-work?x=1` chuyển tới `/admin/today?x=1`, rồi tới trang đăng nhập. `/admin/review?assignee=me`
     chuyển tới trang đăng nhập và giữ trang trong `next=`. Liên kết tài liệu giữ cả đường dẫn tài liệu lẫn tiêu đề
     `#doc-tech-lead-admin`. Đăng nhập xong, bạn vào đúng trang đã yêu cầu, tại đúng tiêu đề.
   - Có thể hỏng: nội dung trang hiện ra trước khi đăng nhập, hoặc vào Today thay vì trang của liên kết thẳng.

### Booking admin

1. **A10. Today của Booking.** Đăng nhập Booking admin.
    - Cần thấy: địa chỉ là `/today`. Các dải Late, Due today, Waiting và Keep an eye on; hàng việc Decide và Do hiện
      dưới Waiting. Hàng việc gửi kèm mục và có từ năm mục trở xuống thì hiện theo tên; hàng lớn hơn là một dòng. Tối
      đa bốn ô số; **Profit** ghi "N with no cost yet" khi có hồ sơ chưa có chi phí. Chip nguồn **Booking** hiện giờ
      kiểm. 0 lỗi console. Một hoá đơn nhà cung cấp nằm trong hai hàng việc thì hiện hai lần, và mỗi dòng ghi tên hàng
      việc của nó: **Overdue supplier bill**, **Supplier bill to pay** hoặc **Supplier bill to approve**. Bấm Tab một
      lần: **Skip to content** nhận focus đầu tiên, và Enter chuyển focus vào nội dung chính.
    - Có thể hỏng: thiếu chip nguồn hoặc có lỗi console, hoặc hai dòng của cùng một hoá đơn có cùng nhãn.
      **Contracts ending soon** luôn là một dòng (theo thiết kế, nó không gửi mục).

    ![Today của Booking: Needs you now với dải Late và Waiting](images/today-test/booking-today-1440-light.png)

    ![Today của Booking ở 390 px](images/today-test/booking-today-390-light.png)

2. **A11. Mỗi dòng và ô của Booking bằng danh sách nó mở.** Với mỗi dòng và ô, ghi lại con số, bấm vào và đọc tổng trên
    danh sách.
    - Cần thấy: hai số bằng nhau với cùng bộ lọc. Ô không đếm được thì ghi "Could not load ...", không bao giờ 0.
      **Supplier answers pending** đếm các booking nhà cung cấp còn ở trạng thái đã yêu cầu và mở
      `/suppliers?bookings=requested`, danh sách **Waiting for a supplier's answer**, có tổng ("N waiting") bằng số
      trên ô.
    - Có thể hỏng: một ô mở danh sách của thứ khác (ví dụ hồ sơ chuyến đi thay vì booking nhà cung cấp).

3. **A12. "Your job here" trên Booking.** Bấm **Your job here** ở góc trên bên phải của Today.
    - Cần thấy: một tab mới mở hướng dẫn vai trò của CIS tại mục vai trò của bạn. Ở VI, liên kết trỏ tới trang tiếng
      Việt. Liên kết chưa hiện cho tới khi vai trò của bạn được đọc xong. Nếu chưa đăng nhập CIS, trang đăng nhập CIS giữ
      địa chỉ hướng dẫn và tiêu đề của nó, và đăng nhập xong bạn vào đúng mục của mình. Trong bản xem trước của chủ
      doanh nghiệp (`/today?view=owner`), liên kết vẫn mở mục của chính tech lead.
    - Có thể hỏng: sau khi đăng nhập CIS lại vào Today của CIS hoặc vào đầu trang hướng dẫn.

4. **A13. Supplier 360.** Mở **Supply › Suppliers**, rồi một nhà cung cấp.
    - Cần thấy: dải sẵn sàng (Contract, Rates, Bank account, Bookings to send) thấy được không cần cuộn ở 1440 px, và
      mỗi mục mở tab của nó. **Recent activity** hiện tối đa 5 dòng. Quản trị viên thấy tab **Bills** và **Bank
      accounts**.
    - Có thể hỏng: dải nằm dưới màn hình đầu, hoặc hoạt động gần đây quá 5 dòng.

    ![Supplier 360 với dải sẵn sàng ở màn hình đầu](images/today-test/booking-supplier-360-1440-light.png)

5. **A14. Khách sạn.** Mở **Supply › Hotels**, mở một dòng, rồi **Open hotel page**.
    - Cần thấy: bảng hiện trước, có cột **Sellable**: chip xanh "Sellable · N rate(s) in force" hoặc "Not sellable" kèm
      lý do. Ngăn kéo vừa một màn hình ở 1440 × 900. Trang khách sạn hiện cùng kết luận. Ở 390 px chỉ bảng cuộn ngang,
      trang không bao giờ cuộn ngang.
    - Có thể hỏng: thanh cuộn bên trong ngăn kéo, hoặc trang khách sạn cho kết luận khác.

    ![Ngăn kéo khách sạn vừa một màn hình, kèm kết luận Sellable](images/today-test/booking-hotel-drawer-1440-light.png)

6. **A15. Dịch vụ và add-on.** Mở **Supply › Services** và **Supply › Add-ons**.
    - Cần thấy: cả hai danh sách có cột **Sellable**. Dịch vụ không có giá đang hiệu lực ghi "Not sellable · No rate in
      force", không bao giờ là bán được.
    - Có thể hỏng: một dịch vụ có 0 giá lại hiện là bán được.

7. **A16. B2B desk.** Mở **B2B › B2B desk**, bật **Show test data**.
    - Cần thấy: số trên mỗi chip (All, Quote requested, Supplier answered, Price changed, Agency confirmed, Payment
      received, Hold ends soon) bằng số dòng nó lọc ra. Thứ tự mặc định là **Waited longest**. Liên kết **Open** tới
      đúng tab, ví dụ `/b2b-desk?tab=supplier-requests&q=SR-...`, và **Show test data** vẫn bật.
    - Có thể hỏng: số trên chip khác số dòng, hoặc công tắc dữ liệu thử tắt sau khi bấm Open.

    ![Hộp việc B2B desk khi bật dữ liệu thử, các chip và thứ tự Waited longest](images/today-test/booking-b2b-desk-1440-light.png)

### Số đếm từ ứng dụng khác

1. **A17. Số đếm từ các ứng dụng khác.** Dùng tài khoản có vai trò ở cả hai ứng dụng, mở Today của CIS rồi Today của Booking.
    CIS và Booking không có dòng hay chip CRM: CRM chưa cung cấp số đếm. Tài khoản có vai trò CRM Operations hoặc
    Support mở thêm bảng điều khiển nhân viên AA (`/staff` trên host của đại lý).
    - Cần thấy: trên Today của CIS có chip **Booking** kèm giờ kiểm, và các dòng bắt đầu bằng "Booking:"; mỗi dòng mở
      Booking ở tab mới, số đếm bằng danh sách nó mở. Trong menu CIS, **Booking** ở phần Ứng dụng hiện tổng của các dòng
      đó, "–" khi chưa biết. Trên Today của Booking, tương tự với CIS.
    - Cần thấy, trên bảng điều khiển nhân viên AA: chip và dòng của **CIS** và **Booking** dưới các dòng của CRM, và menu
      **Ứng dụng** ở thanh trên cùng với tổng của từng ứng dụng. Công tắc là cài đặt CRM
      `crm.ops.workqueue.relay_enabled` (CIS Platform › Settings).
    - Cần thấy: tài khoản không có vai trò ở ứng dụng kia thì không thấy chip, dòng hay số nào của nó.
    - Có thể hỏng: báo "All clear" trong khi chip của ứng dụng kia nói không trả lời, hoặc hiện 0 cho số chưa biết.

## Phần B: các bước chỉ tech lead làm được

Các bước này dùng tài khoản riêng của tech lead (chủ nền tảng) hoặc một tài khoản nhân sự thật khác. Vài bước ghi dữ
liệu thật: làm có chủ đích, từng bước một.

1. **B1. View as "Content + B2B desk".** Trong CIS, mở **Platform › Roles & permissions**, chọn vai trò **Content
    writer**, bấm **View as**, nhập lý do và thời lượng (15, 30 hoặc 60 phút), rồi **Start view**. Trong Booking, mở
    **Admin › Roles**, chọn **View as a role** với vai trò B2B desk, và bắt đầu xem theo cùng cách.
    - Cần thấy ở CIS: Today, Review Queue, Photos, Places (chỉ đọc) và Place cards với các nút trạng thái của nó.
    - Cần thấy ở Booking: B2B desk, hồ sơ chuyến đi và yêu cầu gửi nhà cung cấp. **Supplier bills** (`/billing`), các
      khoản trả nhà cung cấp và tab **Bank accounts** của nhà cung cấp bị ẩn, danh sách ngân hàng trả `403 forbidden`,
      và luồng thông báo không có dòng tiền. Nút publish trả `403 approval_required`.
    - Có thể hỏng: một trang lẽ ra ẩn lại mở được, hoặc luồng thông báo có dòng tiền. So với quản trị viên: quản trị
      viên thấy tab Bills và Bank accounts (bước đối chứng).

2. **B2. Áp preset trước lần đăng nhập đầu tiên.** Trong CIS, mở **Platform › Staff & access**, mở dòng của nhân sự,
    **Manage access**, và bấm **Apply** ở **Content + B2B desk**. Rồi chạy `scripts/ops/staff_preset_check.py` của
    AA-CIS-App qua ECS exec qua S3 ([runbook](../ops/runbooks/ecs-exec-s3-mediated.md)).
    - Cần thấy: JSON chỉ có số đếm, với `presets.content_b2b_desk = 1`.
    - Có thể hỏng: lưu xong báo việc cập nhật đăng nhập đang chờ. Bấm **Update sign-in again** (Cập nhật lại đăng nhập) rồi chạy lại bước kiểm.

3. **B3. Tài khoản quản trị thứ ba.** Đọc các dòng quản trị viên theo lần đăng nhập cuối của cùng bước kiểm
    (`admins_idle_30d`, `admins_never_signed_in`). Tìm trong **Staff & access** tài khoản quản trị đăng nhập lần cuối
    ngày 19/10/2026, rồi khoá nó hoặc ghi lại lý do giữ.
    - Cần thấy: một quyết định được ghi lại, và lần kiểm sau không còn quản trị viên ít dùng nào mà bạn không chọn giữ.

4. **B4. Trang riêng của chủ doanh nghiệp.** Nhờ chủ doanh nghiệp đăng nhập, hoặc xem cùng phiên của chị.
    - Cần thấy ở Booking `/today`: **Only you decide** đầu tiên, rồi **Money this month**, **B2B funnel**, **Sellable
      tours by country** và **Pilot agencies**. **Staff** và **Roles** ẩn khỏi menu của chị.
    - Cần thấy ở Today của CIS: không có dòng kỹ thuật, không có chip Deploys, và có ghi chú "Engineering rows are
      hidden on your Today page."

5. **B5. Xem trước trang của chủ doanh nghiệp.** Với tư cách tech lead, mở Booking `/today?view=owner` ở 1440 px và ở
    390 px.
    - Cần thấy: ghi chú "Preview of the business owner's Today" ở đầu trang, các dải theo cùng thứ tự với trang của
      chị, và các phê duyệt trong ngăn kéo theo quyền của chính bạn. **Back to my Today** đưa về trang của bạn. Lưu hai
      ảnh chụp vào bằng chứng của runbook Booking.
    - Có thể hỏng: không có ghi chú xem trước. Quản trị viên không có dấu chủ nền tảng thấy Today bình thường; như vậy
      là đúng.

    ![Bản xem trước của chủ doanh nghiệp trên Booking với ghi chú Preview và dải Only you decide](images/today-test/booking-owner-preview-1440-light.png)

6. **B6. Quyết định một mục thật trong ngăn kéo.** Trong **Only you decide**, mở một dòng (hoá đơn nhà cung cấp, thay đổi
    ngân hàng, giá đại lý hoặc điều khoản), rồi duyệt hoặc từ chối trong ngăn kéo.
    - Cần thấy: dòng không có nút Approve; quyết định chỉ làm trong ngăn kéo. Dòng rời khỏi dải và trang riêng của mục
      đó hiện quyết định.

7. **B7. Quyết định một tour thật đang bị giữ.** Mở **AA Catalogue › Review Queue**, mở một tour đang bị giữ. **Approve**
    để bán, hoặc **Reject** kèm ghi chú cho người viết để sửa.
    - Cần thấy: tour rời khỏi danh sách chờ, và **Platform › Audit log** có đúng một dòng `review.decided`.

8. **B8. Giao các tour chưa có người duyệt.** Ở Review Queue, lọc **Unassigned**, bấm **Assign unassigned**, chọn người
    duyệt và ngày hạn, rồi **Assign**.
    - Cần thấy: mọi tour đang bị giữ có người duyệt và ngày hạn. Danh sách người duyệt chỉ có người duyệt là nhân sự,
      không có tài khoản break-glass. Ngày hạn đã qua hoặc xa hơn một năm bị từ chối kèm thông báo dưới ô nhập ("Pick a
      day from today (...) on." / "Pick a day up to a year ahead, ... at the latest.") và **Assign** vẫn bị khoá.

9. **B9. Lời nhắc duyệt hằng ngày.** Job `review_assignment_tick` chạy lúc 08:00 giờ Việt Nam.
    - Cần thấy: chuông của người duyệt hiện "Tours wait for your review"; chuông của nhân sự khác thì không. Ô **Review
      Queue: assigned to you** trên Today của người duyệt bằng `/admin/review?assignee=me`.

10. **B10. Công tắc và cài đặt SLA.** Tắt một công tắc phục vụ workqueue, kiểm, rồi bật lại:
    - CIS: **Platform › Settings**, khoá `cis.platform.workqueue.serve_enabled`. Chiều ngược lại, CIS hỏi Booking, là
      `cis.platform.workqueue.relay_enabled`: khi tắt, Today của CIS không có chip, dòng hay số nào của Booking.
    - CRM: **Platform › Settings**, tab CRM, các khoá `crm.ops.workqueue.*` (cần nhóm quản trị nền tảng CRM).
    - Booking: **Settings › General**, công tắc workqueue (chỉ quản trị viên).
    - Cần thấy: khi công tắc tắt, route số đếm của nó trả `503 workqueue_disabled`, và mỗi lần đổi có một dòng nhật ký.
      Sau đó, trong **Platform › Settings**, vùng **today**, đổi giới hạn thời gian của một hàng việc: các dòng chuyển
      giữa Late và Due today. Đặt lại giá trị cũ.

11. **B11. Kiểm e-mail.** Đọc e-mail hệ thống mà CIS, Booking và CRM gửi (lời mời, mã, thông báo).
    - Cần thấy: **Reply-To** là hộp thư vai trò của nhóm gửi, không phải địa chỉ cá nhân. Hộp thư E2E chỉ được công cụ
      đăng nhập đọc để lấy mã; không dùng nó cho bước này.

12. **B12. Rà soát bảo mật route số đếm.** Đăng kết luận rà soát bảo mật lên các pull request của AA-1389. Quyết định Phase
    B (token gắn audience, `forbid_aud`) trước hệ thống production đầu tiên hoặc đại lý trả tiền đầu tiên.

## Đọc thêm

- [Vai trò: ai làm gì](roles-who-does-what.vi.md)
- [Runbook CIS admin](cis-admin-runbook.vi.md), mục 7
- [Runbook Booking admin](booking-admin-runbook.vi.md), mục 6
- [Báo cáo UAT Today S309](../audits/2026-12-09-S309-today-uat/README.md)

Giữ trang này khớp với [today-inbox-test-runbook.md](today-inbox-test-runbook.md).
