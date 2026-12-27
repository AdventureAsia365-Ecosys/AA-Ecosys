# Nháp Jira S318 (21/12/2026) — CHƯA ĐĂNG, chờ Nghiệp duyệt

Sinh bởi `tools/session/jira_drafts.py` từ bản ghi phiên (`.tmp-session/S318-session.json`) và snapshot cuối phiên. Không đăng gì: Nghiệp duyệt nguyên văn rồi mới đăng bằng `tools/jira/post_comment.py` (dry run mặc định, `--post` để đăng). Không tag ai (chỉ báo cáo tuần PR-20 thứ Sáu mới tag, soạn tay).

Số liệu lấy từ snapshot lúc 21/12/2026 19:40.

**Snapshot có dòng lệch — kiểm trước khi đăng:**

- DRIFT guards: 0 red scheduled run(s), 1 RED start line(s): [dirty] main checkout root (AA-Ecosys): 4 changed/untracked file(s): docs/backlog/README.md, docs/backlog/tracker/index.html, docs/backlog/tracker/plan.json
- DRIFT host: memory index: /home/nghiep/.claude/projects/-home-nghiep-projects-AA-Ecosys/memory/MEMORY.md: 61 entries, cap 60: merge 1 or more (fold settled decisions into the skills or one combined entry); this li

---

## 1. PR-22

**Trước khi đăng:** đọc comment gần nhất trên PR-22 để không lặp; mỗi issue tính năng tối đa 3–4 comment (sắp vượt → tách story mới, `aa-jira-update`).

**Nội dung sẵn đăng:**

Dạ chị, cập nhật CIS 21/12 (bản Dev):

* Ô 'thẻ địa điểm cần duyệt' (4.858 thẻ, đã bỏ hôm 20/12) được thay bằng một mẫu nhỏ mỗi tuần, chọn theo nhóm có rủi ro cao (tên chung chung, sai nước, ít thông tin...). Lượt hằng tuần đầu tiên đã chạy ngày 21/12 (20 thẻ), kèm một lượt mẫu gốc 187 thẻ để làm mốc so sánh.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng | Ghi lúc |
|---|---|---|
| Ô 'thẻ địa điểm cần duyệt' (4.858 thẻ, đã bỏ hôm 20/12) được thay bằng một mẫu nhỏ mỗi tuần, chọn theo nhóm có rủi ro cao (tên chung chung, sai nước, ít thông tin...). Lượt hằng tuần đầu tiên đã chạy ngày 21/12 (20 thẻ), kèm một lượt mẫu gốc 187 thẻ để làm mốc so sánh. | ⚠ thiếu bằng chứng | 19:45 |

---

## 2. PR-25

**Trước khi đăng:** đọc comment gần nhất trên PR-25 để không lặp; mỗi issue tính năng tối đa 3–4 comment (sắp vượt → tách story mới, `aa-jira-update`).

**Nội dung sẵn đăng:**

Dạ chị, cập nhật Booking 21/12 (bản Dev):

* Phần nhiều DMC cho một tour và khách sạn theo từng đêm (báo ngày 19/12) giờ có màn hình riêng cho nhân viên, ở tab "DMCs & hotels" trên trang tour: chọn DMC mặc định, ẩn/hiện DMC, chỉnh riêng cho từng đại lý, chọn khách sạn AA cho từng đêm. Đã kiểm trên máy tính và điện thoại, không lỗi truy cập.
* Tour có DMC vận hành chưa được kích hoạt giờ bị chặn bán ngay ở bước báo giá. Trên bản Dev cả 784 tour đã có DMC đều đang hoạt động, nên không tour nào bị chặn thêm.
* Phần đặt DMC mặc định và ẩn DMC sẽ kiểm trọn vòng ở phiên sau, khi có tour thử với 2 DMC.

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng | Ghi lúc |
|---|---|---|
| Booking có màn hình cho nhân viên chọn DMC của từng tour (DMC mặc định, ẩn/hiện, riêng cho từng đại lý) và khách sạn AA cho từng đêm. Trước đây chỉ làm được qua hệ thống. Tour chưa có DMC đang hoạt động sẽ không bán được. Phần kiểm với tour có 2 DMC làm tiếp ở phiên sau. | ⚠ thiếu bằng chứng | 19:45 |

---

## 3. PR-26

**Trước khi đăng:** đọc comment gần nhất trên PR-26 để không lặp; mỗi issue tính năng tối đa 3–4 comment (sắp vượt → tách story mới, `aa-jira-update`).

**Nội dung sẵn đăng:**

Dạ chị, cập nhật CRM 21/12 (bản Dev):

* Trang chuyến đi trong CRM đại lý gọn lại thành 5 tab (Tổng quan, Báo giá, Đặt dịch vụ, Tiền, Khách và giấy tờ). Đầu trang có thanh giai đoạn và chỉ một nút chính cho bước tiếp theo; các thao tác lùi giai đoạn, huỷ, xoá chuyển vào nút Thêm. Mỗi tab dài tối đa 2 màn hình máy tính, xem tốt trên điện thoại.
* Khi đại lý thêm tour của AA vào chuyến, hệ thống hiện các phương án giá AA đang chào (không hiện tên nhà cung cấp). Mặc định là giá AA chọn; đại lý chọn phương án khác thì dòng giữ đúng lựa chọn đó. Phần kiểm với tour có 2 phương án giá làm tiếp ở phiên sau khi có dữ liệu thử.
* Trang chủ CRM: giờ cập nhật dữ liệu hiện đúng giờ địa phương của đại lý (trước đây lệch 7 tiếng).

**Câu → bằng chứng** (nội bộ, không đăng):

| Câu | Bằng chứng | Ghi lúc |
|---|---|---|
| Trang chuyến đi trong CRM đại lý gọn lại thành 5 tab (Tổng quan, Báo giá, Đặt dịch vụ, Tiền, Khách và giấy tờ). Đầu trang có thanh giai đoạn và chỉ một nút chính cho bước tiếp theo; các thao tác lùi giai đoạn, huỷ, xoá chuyển vào nút Thêm. Mỗi tab dài tối đa 2 màn hình máy tính, xem tốt trên điện thoại. | ⚠ thiếu bằng chứng | 19:45 |
| Khi đại lý thêm tour của AA vào chuyến, hệ thống hiện các phương án giá AA đang chào (không hiện tên nhà cung cấp). Mặc định là giá AA chọn; đại lý chọn phương án khác thì dòng giữ đúng lựa chọn đó. Phần kiểm với tour có 2 phương án giá làm tiếp ở phiên sau khi có dữ liệu thử. | ⚠ thiếu bằng chứng | 19:45 |
| Trang chủ CRM: giờ cập nhật dữ liệu hiện đúng giờ địa phương của đại lý (trước đây lệch 7 tiếng). | ⚠ thiếu bằng chứng | 19:45 |


---

**Sửa sau khi đăng (21/12):** bản PR-22 #10892 ghi sai ngày của lượt hằng tuần đầu tiên (ghi ngày 22/12 kèm thứ sai): lượt hằng tuần đã chạy ngày 21/12 lúc 12:16 UTC. Câu ở trên là bản đã sửa; đã đăng lại PR-22 #10895 và xoá #10892 (tech lead đồng ý).
