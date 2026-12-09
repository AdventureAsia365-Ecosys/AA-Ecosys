# Cổng go-live: trạng thái từng dòng sau lane S309 (AA-1117, quyết định G1 + G2)

Ngày 09/12/2026. Tác nhân: Claude Code (lane l25-golive-dev-rows). Nguồn: `docs/ops/go-live/checklist.yaml` (bản sửa
trong PR gốc của lane này), Linear AA-1117 (mô tả + 6 comment), quyết định S309 G1 (mục tiêu nội bộ "sẵn sàng pilot
trước 31/12") và G2 (làm ngay trên Dev mọi dòng không cần ngày, xong trước 31/12).

Bốn nhóm: **xong, có bằng chứng** · **làm được trên Dev ngay** (lane đã làm phần docs/công cụ; phần chạy live là bước của
agent điều phối) · **cần ngày hoặc người** (chủ DN, tech lead, ngày dữ liệu pilot) · **chỉ prod**.

| Dòng | Nội dung ngắn | Trạng thái | Lane này đã làm | Còn lại / ai |
|---|---|---|---|---|
| GL-01 | ADR 0012 + plan Terraform prod + một con số chi phí | chỉ prod | đề xuất baseline năng lực prod (C7.3) làm đầu vào | dựng prod; tech lead duyệt chi phí |
| GL-02 | Agent chuyển sang role chỉ Dev, rà tài khoản management | cần người (tech lead) | nháp quyết định `gl-02-agent-access-prod-decision-draft.md` | tech lead chọn; rà read-only |
| GL-03 | Chọn lại chế độ repo (ADR 0014 d4) | cần người (tech lead) | nháp quyết định `gl-03-repo-visibility-decision-draft.md` | tech lead chọn; amendment ADR 0014 |
| GL-04 | Diễn tập khôi phục trên prod, ghi RTO | chỉ prod | ghi chú (Dev có thể diễn tập PITR lại bất cứ lúc nào); thêm ref quy trình khôi phục từ bản sao tuần ở us-west-2 (Infra #1187 đã apply) | dựng prod |
| GL-05 | Alarm gọi người trực, kênh cảnh báo thứ 2, 2 SLO mỗi API | làm được trên Dev (một nửa) + cần người | viết 2 mục tiêu cho mỗi API công khai (chuẩn C1.3: khả dụng 99,5 %, p95 theo API) | chủ DN làm người trực thứ 2, thử kênh thứ 2 (buổi chủ DN G4) |
| GL-06 | Key ceremony trước dữ liệu pilot + bản PDF break-glass | cần ngày (G3: ngày dữ liệu pilot) | công cụ `tools/ops/break_glass_pdf.py` + mục E trong runbook break-glass; ref key ceremony | điều phối: build PDF, đưa lên Drive; xoay khóa vào ngày pilot |
| GL-07 | Mọi control "trước prod" của baseline bảo mật | chỉ prod | GuardDuty (một control "trước prod") đã bật từ 09/12 (Infra #1186): sửa baseline bảo mật + trang FinOps cho khớp | dựng prod |
| GL-08 | Seed nội dung lên prod, so số với Dev | chỉ prod | ghi chú | dựng prod |
| GL-09 | Độ phủ giá + ảnh theo thị trường pilot | cần người (chủ DN) | ghi chú | chủ DN nhập giá, chọn thị trường (buổi G4) |
| GL-10 | Diễn tập khôi phục 1 tenant trên Dev (CIS, TP, CRM) | **xong, có bằng chứng** (từ S294) | — | — |
| GL-11 | Diễn tập khôi phục theo đối tác của Booking | làm được trên Dev ngay | **đã build** `app/b2b/partner_restore_drill.py` (PR AA-Booking) + mục Booking trong runbook | điều phối: chạy trên đối tác synthetic, lưu JSON làm proof |
| GL-12 | Load test CIS + TripPlanner không gọi LLM | làm được trên Dev ngay | **đã build** runner có guard (tự đổi token partner lấy phiên Content studio 15 phút) + script k6 + runbook `load-test-cis-tp.md`; PR AA-Partner thêm `get_token.py --identity studio` | điều phối: chạy 8 phút, lưu summary làm proof |
| GL-13 | Rate limit ở edge cho prod (~5-6 USD/tháng) | chỉ prod | ghi giá (khoảng 6 USD/tháng) vào C7.3; dời hạn theo GL-01 (15/01/2027) | dựng cùng edge prod |
| GL-14 | Baseline năng lực prod | làm được ngay (docs) + cần tech lead duyệt | **đã viết** đề xuất C7.3 (task, cỡ, RDS, Lambda, giới hạn kết nối) | tech lead ghi một dòng "đã duyệt" vào C7.3 |
| GL-15 | Bật công tắc người duyệt của cổng merge | cần ngày (ngày dữ liệu pilot) | ghi chú | lật công tắc đúng ngày |
| GL-16 | Không dữ liệu cá nhân thật trước khi ký DPA | cần người (chủ DN, luật sư) | ghi chú (S300: chủ DN ký gói ISMS/AIMS) | chủ DN + luật sư |
| GL-17 | Hạn mức chi AI theo hồ sơ prod | chỉ prod | ghi chú (Dev giữ hạn mức cứng) | dựng prod |
| GL-20 | Đường xóa và lưu trữ chạy được cho pilot | làm được trên Dev ngay | **bước 0** trong runbook DSAR (công tắc xóa của CIS); PR Infra đổi 2 "sàn" xóa của CRM thành biến, tắt trên Dev | điều phối: đọc trước 2 công tắc admin CRM (phải đang bật, không có thay đổi chờ), rồi Terraform Apply + deploy CRM; diễn tập 1 yêu cầu DSAR trên địa chỉ test |
| GL-21 | Web CRM có 1 task on-demand từ ngày pilot | cần ngày (ngày dữ liệu pilot) | ghi chú (thay đổi Terraform viết sẵn trong ghi chú) | áp đúng ngày pilot |
| GL-22 | Mục tiêu khôi phục + luật "không chạy batch trong giờ làm việc của đại lý" | cần người (chủ DN) | đã viết DPA điều 15.5, 15.6 (v0.8), thư pilot điều [●].6, luật kiểm tay trong skill wave; ghi việc cần build: setting CIS giờ yên lặng (C1.3 "To build") | chủ DN điền giờ làm việc của đại lý + duyệt câu chữ thư pilot (buổi chủ DN G4); build setting giờ yên lặng (follow-up) |
| GL-23 | Rà mọi mặc định tạm với chủ DN | cần người (chủ DN) | ghi chú | buổi chủ DN G4 |
| GL-24 (mới) | Rào tài khoản test E2E ngày pilot, tắt khi prod mở (G6) | cần ngày | thêm dòng | ngày dữ liệu pilot |
| GL-25 (mới) | MFA cho mọi admin, chủ DN dùng app xác thực | cần người (chủ DN) | thêm dòng | buổi chủ DN G4 |
| GL-18 / GL-19 | Ngày go-live / ngày dữ liệu pilot | cần người (chủ DN) | ghi mục tiêu nội bộ 31/12 (G1) vào ghi chú; giá trị vẫn để trống | chủ DN chốt ngày |

Tổng sau lane: 1/23 dòng đạt (GL-10), 22 mở. Nếu điều phối chạy xong ba bước live (GL-11, GL-12, GL-20) thì thành
4/23; GL-14 thành 5/23 khi tech lead ghi dòng duyệt; GL-22 đạt khi chủ DN điền giờ làm việc và duyệt câu chữ.

Lưu ý khi đọc: GL-22 KHÔNG tính là đạt dù câu chữ đã viết: điều [●].6 của thư pilot còn để trống giờ làm việc
của đại lý, câu chữ thư pilot là của chủ DN, và luật batch hiện chỉ là kiểm tay (chưa có code chặn wave hay job trả
tiền trong khung giờ đó). Hai link DPA / thư pilot nằm ở `refs`; khi chủ DN điền giờ thì chuyển chúng sang `proof`.
