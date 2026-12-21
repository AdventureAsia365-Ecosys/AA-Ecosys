---
id: OPS-08-s318-system-audit
title: Audit tổng thể hệ thống tháng 12/2026 (S318)
description: "Whole-system audit of AA_Ecosys on 21/12/2026: seven areas with adversarial verification, flows and mechanisms, live Dev numbers, comparison with Asia luxury DMCs and travel-tech platforms, risks and a phased plan to the 31/12 pilot and prod."
type: report
status: draft
owner: tech-lead
audience: [cto, engineer, devops, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-21
review_every_days: 30
related: [OPS-08, OPS-08-s300-ecosystem-audit, AA-1455, AA-1329, AA-1332, AA-1456, AA-1443, AA-1440, AA-1110, AA-1158, AA-1189, AA-1364]
---

# Audit tổng thể hệ thống tháng 12/2026 (S318)

Ngày 21/12/2026 · môi trường Dev · viết cho tech lead. Adventure Asia (AA) điều phối tour cao cấp ở châu Á, bán B2B cho
đại lý du lịch; đại lý không bao giờ thấy DMC bên dưới. Nhóm 3 người: tech lead, business owner (duyệt giá và nội dung),
một content staff (viết tour, chăm sóc đại lý). Mốc pilot M-PILOT 31/12/2026, prod (M5) sau đó. Mọi dữ liệu trên Dev là mô
phỏng hoặc lấy từ file Excel tour.

Thang điểm 0-5 cho ba trục: **hoàn thiện** (luồng chạy hết chưa), **chất lượng** (đúng, an toàn, có kiểm chứng),
**hiệu quả** (chi phí và công sức so với giá trị, so với nhóm 3 người). Điểm cuối là điểm của người thẩm định đối kháng
(§8), không phải điểm tự chấm. Không so số tuyệt đối với S300 (01/12): S300 chấm 7 lĩnh vực khác theo thang trưởng thành;
phần "đã tiến bộ" ở §7.4.

Thông tin bảo mật chi tiết không nằm trong trang này (repo công khai): các mục đó chỉ ghi một dòng trung tính kèm số
issue, bản chi tiết giữ riêng ngoài repo cho tech lead.

## 1. Kết luận

- **Mức trưởng thành:** nền kỹ thuật vững và có kiểm chứng trên Dev (khoảng 3/5: luồng được định nghĩa, có guard, có
  drill), nhưng **sản phẩm chưa bán được**: hôm nay 3/1.012 trip plan bán được, 0 tenant pilot, ngày dữ liệu pilot
  (GL-19) chưa đặt. Điểm gộp có trọng số: hoàn thiện **2,9**, chất lượng **3,2**, hiệu quả **2,7**.
- **Pilot 31/12 với đại lý thật, dữ liệu thật, booking thật: không thực tế.** Thực tế là đúng định nghĩa M-PILOT hiện tại,
  "pilot-ready trên Dev": một buổi diễn tập trọn chuỗi với một đại lý tổng hợp, trên 30-50 tour do business owner chọn
  (ít nhất 10 tour "bán được hôm nay"), CRM báo giá → AA xác nhận → hoá đơn → chi trả DMC. Phần cần dữ liệu thật chuyển
  sang M5 khi GL-19 có ngày và nhóm cổng trước dữ liệu thật đóng (sớm nhất tháng 1). M-PILOT có thể lên 12/15 tiêu chí
  bằng việc của agent; 3 tiêu chí còn lại cần người.
- **Rủi ro 1 (nghiêm trọng): không có hàng bán và chưa có phạm vi pilot.** 1.002/1.012 plan không có thành phần lẫn bản
  giá; 55 DMC mô phỏng vừa được kích hoạt sáng nay nhưng không làm tour nào bán được thêm, vì N3 đọc nhà cung cấp của từng
  thành phần, không đọc DMC vận hành. Thị trường và 30-50 tour pilot chưa được chọn (mở từ S297).
- **Rủi ro 2 (cao): các bước cần người đứng yên từ 26/11.** Business owner chưa tự duyệt lần nào trong hệ thống
  (AA-1158/AA-1189), người dự phòng chưa được cấp quyền (AA-1110), ISMS chưa ký (AA-1166), DPA chưa qua luật sư (GL-16);
  10/11 dòng cổng "trước dữ liệu pilot" còn mở. Kiểm soát truy cập và khôi phục trước dữ liệu thật: còn mở, xem AA-1440 /
  AA-1054 / GL-22.
- **Rủi ro 3 (cao): nội dung cao cấp tự xuất bản mà không có cổng nào giữ bài được.** Judge tắt, day-oracle chạy shadow,
  kiểm claim chỉ "accept"; đợt 97 tour (S313) có 16 lỗi chỉ lộ ra ở lần audit sau khi live. Nguồn mỏng: 26% tour live có
  ảnh, 52% có mục "không bao gồm", 9% có "thời điểm đẹp". Trong luxury, một lỗi sự thật trong bài đắt hơn tốc độ tiết kiệm.
- **Đòn bẩy 1: một buổi owner cố định ngày trước 31/12** (60-90 phút, phiếu điền sẵn): 2-3 thị trường + 30-50 tour,
  GL-18/GL-19, một lần tự duyệt giá và chi trả, cấp quyền người dự phòng, ký ISMS, giờ làm cho thư pilot. 0 USD; mở khoá
  phần lớn cổng còn lại.
- **Đòn bẩy 2: sửa đường bán và đo nó bằng một con số.** N3 chặn tour có DMC vận hành chưa active (AA-1455, tech lead chốt
  hôm nay), lưu DMC trên dòng báo giá, kiểm lại N3 khi giữ chỗ và xác nhận, đưa tập tour pilot tới "bán được hôm nay" bằng
  bản giá; thêm KPI `sellable_today` theo nước vào snapshot và báo cáo tuần.
- **Đòn bẩy 3: dồn năng lực vào pilot.** Đóng băng công cụ quy trình và lane guard tới 31/12; ít nhất 70% slot cho M-PILOT
  (AA-1329, AA-1332, AA-1456, AA-1443, AA-1440). Hôm nay 5/6 lane S318 mang nhãn "later". Cùng lúc bật một cổng chất lượng
  rẻ: mẫu 5% tour tự xuất bản mỗi wave vào Review Queue và lật các mã day-oracle đạt ngưỡng.

## 2. Bảng điểm

| Lĩnh vực | Hoàn thiện | Chất lượng | Hiệu quả | Vì sao (một dòng) |
|---|---:|---:|---:|---|
| Luồng viết nội dung (CIS) | 3,0 | 3,0 | 3,0 | Chuỗi Excel → S1 → review → publish → A3 → đồng bộ chạy hết và được tour-sync chứng minh; nhưng không cổng LLM nào giữ bài được, nguồn mỏng, ~96k dòng cho 7 service viết. |
| Luồng dữ liệu và nền tảng dữ liệu | 3,3 | 3,6 | 3,2 | Quản trị schema, drift sạch, drill khôi phục đạt; còn thiếu xoá dữ liệu khách ở Booking/TripPlanner, kiểm đồng bộ liên app chỉ khi agent chạy, DB chung chậm khi có wave AI. |
| Nghiệp vụ Booking (B2B) | 2,5 | 3,0 | 2,5 | Có code cho gần hết chuỗi quote → hold → DMC → hoá đơn → chi trả → voucher → huỷ, guard trong DB; chưa có quyết toán, N3 bị bỏ qua ở đường giá tay, 3 plan bán được. |
| CRM đại lý, TripPlanner, trang thương mại | 3,0 | 3,3 | 2,5 | Đại lý làm được gần hết việc trên Dev (diễn tập 37/37) nhưng chỉ trên đại lý tổng hợp; trang trip chưa sẵn sàng, CRM chậm 2 minor contract, 110k dòng Python cho 0 đại lý thật. |
| Nền tảng, định danh, vận hành | 3,0 | 3,3 | 3,0 | Rollback tự động, drill, guard đêm xanh, chi phí thấp; các kiểm soát trước dữ liệu thật và prod (M5) còn mở. |
| Sẵn sàng pilot và trạng thái live | 2,5 | 3,0 | 2,5 | Live sạch (8/8 ECS, migration khớp main, 0 alarm); hàng bán được ~0, GL-18/19 trống, cách hiểu của nhóm về cổng bán sai một chỗ. |
| Quy trình giao hàng | 3,5 | 3,5 | 2,5 | Vòng lõi chặt (first-pass 76-94%, 0 revert, WIP 4-5); nhưng công cụ quy trình +31,8k dòng trong 21 ngày, lane guard lặp mỗi phiên, slot không ưu tiên pilot. |
| **Gộp có trọng số** | **2,9** | **3,2** | **2,7** | Trung bình đơn: 3,0 / 3,2 / 2,7. |

Trọng số: 1,5 cho bốn lĩnh vực chạm doanh thu (viết, Booking, CRM, sẵn sàng pilot), 1 cho dữ liệu và nền tảng, 0,5 cho
quy trình. Người thẩm định hạ điểm tự chấm ở 6/7 lĩnh vực (mức hạ 0,2-0,5), chủ yếu theo quy tắc "chỉ chạy trên Dev với
dữ liệu mô phỏng thì là một phần".

## 3. Luồng viết, luồng dữ liệu, luồng nghiệp vụ

### 3.1 Luồng viết nội dung

| Luồng | Trạng thái | Bằng chứng ngắn |
|---|---|---|
| Nhập tour từ Excel / S3 (A0: mọi tab, chạy thử, khớp, duyệt trùng) | hoàn chỉnh | S313: 27 sheet, 97 tour mới, 35 dòng bị từ chối vì thiếu lịch trình, 119 tour được bù 149 trường. |
| Đồng bộ Google Sheets (CON-44) | một phần | Snapshot là script chạy tay, đối soát chỉ đọc, không có lịch; 48 tour còn thiếu; AA-1427 chờ content staff. |
| S1 viết lại catalogue (writer v2, fact sheet do code dựng) | hoàn chỉnh | S313: 97/97 tour, 5,45 USD, 1 lỗi gọi / 4.940. Live 30 ngày: 378 tour, 0,031 USD/tour. |
| Cổng chất lượng (validate / judge / repair) | một phần | Judge tắt khỏi đường live (ADR 0020 D9), mọi mã day-oracle shadow từ 21/10, kiểm claim Jev trên A1 chỉ gỡ cờ, không giữ bài. |
| Review Queue, sửa Master, attest, gửi duyệt | hoàn chỉnh | 3 tab, văn bản nhà cung cấp cạnh câu đáng ngờ, bỏ câu có xem trước, trần AI theo ngày. Live: 75 dòng chờ, 50 chưa giao, cũ nhất 74 ngày (gồm tour giữ theo chính sách). |
| Sửa câu bị gắn cờ trên tour đang live | hoàn chỉnh | CIS #1913 (plan, generate, apply). |
| Publish sang gold | hoàn chỉnh | Live: 952 tour active + 61 inactive. |
| A3 atomize → segment → recompute | hoàn chỉnh | ~63k atom; chạy từng tour một (concurrency 1, ~1.800 s/job). |
| Lan truyền sang dữ liệu dẫn xuất + tour-sync + chặn đóng wave | hoàn chỉnh | PASS 16/16 ngày 20/12 (CLI gốc, 15 SQL + hàng đợi); job trong app có ~48 check riêng; đóng wave trả 409 khi chưa qua. |
| Bản cho đại lý / tenant (T2) | một phần | Chỉ chạy với tenant tổng hợp (`tenant_tour_pages` ~0 dòng). |
| Content studio: T9 blog / social + đăng WordPress / Facebook | một phần | Writer blog quay về v13 sau khi proof r8 hỏng (02/12); chỉ tenant tổng hợp. |
| SEO catalogue (meta, title, từ khoá) | hoàn chỉnh | Meta từ một lần gọi riêng có kiểm bằng code; ~918 dòng seo_context. |
| Ảnh (Drive, khớp SKU / thư mục, duyệt ảnh) | một phần | Live: 245/952 tour có ảnh (26%); 2.710 ảnh chưa nhập (S312); chờ đổi tên thư mục. |
| Đánh giá chất lượng viết (golden hằng tuần, regression) | một phần | Golden 3 mẫu/writer, biên 4 claim; `eval-regression.yml` chỉ test pipeline cũ đã bỏ. |
| LLM gateway, định tuyến, chi phí theo stage | hoàn chỉnh | 41 stage; ledger mỗi lần gọi có tour_id, job_id, phiên bản route; trần S1 theo ngày. |
| Wave rerun (A1 → A3 theo nước / tập tour) | hoàn chỉnh | Tập kỳ vọng, báo cáo, chặn deploy và migrate khi wave mở, cổng tour-sync khi đóng. |
| Writing memory (luật đã duyệt chèn vào writer) | một phần | Phần chèn đã có; release 0 chưa có luật nào; khai thác và kích hoạt bị đóng băng. |

### 3.2 Luồng dữ liệu

| Luồng | Trạng thái | Bằng chứng ngắn |
|---|---|---|
| Migration: repo chủ → bản copy Infra → Migration Apply / DB Migrate | hoàn chỉnh | Từ 01/12: Migration Apply 139 thành công / 0 lỗi; 92 bản copy do ci-bot tạo, không PR tay. |
| Schema reference, drift, guard catalogue RLS | hoàn chỉnh | Drift sạch (S300: 17 mở, 3 replay lỗi); 0 vi phạm chưa allowlist. |
| CIS → Booking catalogue và vòng đời tour | hoàn chỉnh | Live: `catalog.v_tour` 952 = CIS 952; bản catalogue của CRM 952 served, đồng bộ cách 0,2 giờ. |
| CIS → Booking DMC vận hành từng tour (AA-1438) | một phần | 783 tour live có supplier; Việc 11 của M-PILOT chưa tick; màn staff (AA-1455) chưa có. |
| Booking → CIS nguồn cung (khách sạn, dịch vụ, nhà cung cấp) | một phần | View đã live nhưng sổ contract vẫn ghi "planned". |
| Booking → CRM B2B (`booking.b2b.v1`) | hoàn chỉnh | Chính sách trường chặn net và margin; chỉ thử với đại lý tổng hợp. |
| CIS → TripPlanner read model địa điểm | một phần | 13.206 dòng / 923 tour, stale = 0; AA-1461 In Review; browse trượt mục tiêu p95 4 tuần (~745 ms). |
| TripPlanner → CRM lead (`lead.submitted.v1`) | hoàn chỉnh | Kỹ thuật xong; outbox ~7 dòng từ trước tới nay, gần như chưa dùng. |
| CIS → CRM (membership, entitlements, catalogue HTTP) | hoàn chỉnh | Live: lỗi feed membership 0, entitlement 0. |
| Booking / CRM → TripPlanner giá "từ" | một phần | Planner lấy giá thấp nhất mọi dòng tariff, không theo phương án giá mặc định. |
| Kiểm đồng bộ khi đổi tour, liên app | một phần | Job đêm CIS chỉ thấy CIS; check Booking/CRM chỉ chạy khi agent gọi CLI (~30 lệnh ECS exec/lần). |
| Job runner theo chủ (ADR 0003a) | hoàn chỉnh | Live 7 ngày: CIS 6.518 thành công / 8 lỗi, Booking 3.041 / 0, CRM 20.331 / 0; 0 job quá hạn trong hàng đợi. |
| Retention TTL (DM-7) | một phần | CIS 7 kind và CRM chạy thật; ~25 dòng Booking / TripPlanner chưa có cửa sổ lưu. |
| Xoá dữ liệu khách theo yêu cầu (DSAR) | một phần | GL-20 đạt dạng DRY RUN; script Booking / TripPlanner còn mở (GL-28, AA-1443). |
| Saga xoá tenant khi rời dịch vụ | một phần | Apply chỉ phần CIS (23/10); saga liên app chưa từng apply. |
| Sao lưu, PITR, bản copy khác vùng, khôi phục | một phần | Drill đạt: PITR RTO 17 phút 16 giây, khôi phục bản copy 8,5 phút, một đối tác Booking 1.726/1.726 dòng. Mục tiêu khôi phục cho pilot chưa viết (GL-22). |
| Chất lượng dữ liệu và kiểm khoá mềm | một phần | Kiểm orphan chỉ 1/~10 khoá liên app; live: 60 plan Booking không còn tour tương ứng trong catalogue. |

### 3.3 Luồng nghiệp vụ

**Booking (B2B)**

| Luồng | Trạng thái | Bằng chứng ngắn |
|---|---|---|
| Đọc catalogue từ CIS | hoàn chỉnh | Đọc live view, có test hiệu năng. |
| Cổng bán + N1-N3 | một phần | Live: 5 plan có cờ bán, 3 bán được hôm nay; N3 bỏ qua dòng giá từ bản giá tay (BK-01, sửa trong AA-1455); không kiểm lại khi hold / confirm; tour khởi hành cố định không bị kiểm. |
| Nhận và kích hoạt nhà cung cấp | một phần | Sáng 21/12: 55 DMC mô phỏng kích hoạt bằng danh tính E2E (66 active, 9 inactive); chưa có liên hệ, hợp đồng, tài khoản ngân hàng; kích hoạt không đòi các thứ đó. |
| DMC vận hành từng tour, nhiều DMC, khách sạn theo đêm | một phần | Backend xong (AA-1447/AA-1448); chưa có màn staff (AA-1455) và bộ chọn ở CRM (AA-1456). |
| Hợp đồng, giá nhà cung cấp, gói DMC | một phần | Có maker-checker; chỉ dữ liệu DMC tổng hợp. |
| Bản giá tour 2 năm, lặp năm sau, duyệt | một phần | Live: 5 bản published, 24 withdrawn, 6 draft, 1 pending; 0 bản business owner tự duyệt. |
| Giá đại lý (tier, rate card, RRP, giá "từ") | một phần | Chờ business owner tự duyệt (AA-1189). |
| Duyệt chỉ Admin (AA-1451), luật cho nhóm 3 người (AA-1158) | một phần | Mọi phê duyệt trên Dev do danh tính E2E làm; business owner chưa duyệt lần nào. |
| Quote → hold → yêu cầu DMC → giá cuối | một phần | Diễn tập S308 35/35 (tổng hợp). |
| AA xác nhận và tạo trip case | một phần | Chỉ dữ liệu tổng hợp; live 46 case B2B, 42 từ đại lý tổng hợp. |
| Hoá đơn đại lý theo booking, thanh toán ghi tay | một phần | Không cổng thanh toán, không PDF / e-mail hoá đơn. |
| Booking nhà cung cấp, PO, hoá đơn NCC, cổng chi trả | một phần | Cổng chi trả chặn trả DMC trước khi đại lý trả; e-mail NCC chuyển về hộp staff ngoài prod. |
| Cổng trước chuyến, xác nhận lại, voucher, vòng đời | một phần | Có code; diễn tập chưa phủ (dừng ở bước 10). |
| Đại lý huỷ, huỷ dây chuyền DMC, chuyển phí (AA-1416/AA-1426) | một phần | Walk TC-000064: phí DMC 864 USD chuyển cho đại lý (tổng hợp); còn đường lọt khi hợp đồng thiếu bậc huỷ (BK-08). |
| Thay đổi sau xác nhận | một phần | Có code (AA-1365). |
| Đóng case và quyết toán (AA-1364) | thiếu | Case thành `completed` theo ngày, dù còn nợ hai chiều. |
| Điều khoản đại lý | một phần | Điều khoản chung; chưa có ghi nhận ký theo đại lý. |
| UI staff và Today theo vai trò | một phần | Chưa có UI cho AA-1438/1447/1448. |

**CRM đại lý**

| Luồng | Trạng thái | Bằng chứng ngắn |
|---|---|---|
| Cấp tài khoản đại lý | một phần | Chỉ qua API, hai lời mời riêng, runbook onboarding chưa từng chạy; Dev chỉ cho 1 đại lý pilot. |
| Mời, đăng nhập, mật khẩu đầu, quên mật khẩu, thu hồi phiên | một phần | AA-1276 / AA-1399 / AA-1441 xong; chỉ đại lý tổng hợp. |
| Nhóm, vai trò, tab theo vai trò | một phần | AA-1433 xong; Dev. |
| Lead → pipeline | một phần | ~849 trip, đều trên đại lý tổng hợp. |
| Báo giá bằng giá AA | một phần | Chưa thấy net trước khi thêm dòng AA (AA-1332); chưa đọc phương án giá 1.24 (AA-1456, xếp S318). |
| Đề xuất cho khách → chấp nhận → hold → đặt cọc → AA xác nhận → hoá đơn | một phần | Diễn tập 37/37 (S307), gồm walk từng lá JSON tìm rò nhà cung cấp. |
| Đổi giá cuối, giữ hold | một phần | b2b-e2e bước 6. |
| Huỷ có chuyển phí DMC | một phần | Walk trên Dev. |
| Hoá đơn, thanh toán khách, hoàn tiền | một phần | Thủ công hoặc VNPay; Stripe tạm dừng (ADR 0019 b14). |
| Vận hành chuyến, cổng thông tin khách | một phần | Dữ liệu tổng hợp. |
| Nhắn tin và chiến dịch | một phần | Chưa có hộp thư hay nhà cung cấp thật. |
| Content studio trong CRM web | một phần | Một cửa, studio CRM-first; E2E 3/3. |
| Console staff AA | một phần | Today của staff (AA-1340) chưa có. |
| Vòng đời dữ liệu đại lý (thùng rác, xuất, xoá) | một phần | Thùng rác 30 ngày, xoá thật đầu tiên trên đại lý tổng hợp. |
| Ứng dụng cài đặt + Web Push | một phần | AA-1386 chờ điện thoại của tech lead. |
| Đại lý chọn phương án giá nhiều DMC | thiếu | Booking phục vụ 1.24 từ 19/12; CRM chưa đọc (ảnh hưởng còn tiềm ẩn). |
| Tự đăng ký / mua gói online | thiếu | Chủ ý: không làm trước go-live. |

**TripPlanner và trang thương mại**

| Luồng | Trạng thái | Bằng chứng ngắn |
|---|---|---|
| Lập kế hoạch chuyến (demo AA) | một phần | GL-12 p95 487 ms; ngưỡng tương đồng tìm kiếm (AA-1263); read model địa điểm In Review. |
| Planner white-label của đại lý → gửi đại lý → lead CRM | một phần | Có từ M-P2, nút ghi tên đại lý; ~7 dòng outbox; chưa có trình sửa theme. |
| Giá "từ" trên planner đại lý | một phần | Lấy min mọi dòng, không theo phương án mặc định. |
| Chat lập kế hoạch | một phần | Thêm đường acc1 (AA-1280); chưa có công tắc theo đại lý (AA-1444). |
| Trang thương mại (tìm hiểu) | một phần | Tĩnh, noindex, demo qua mailto, pháp lý bản nháp, giá chép tay ngày 03/12. |
| Form hỏi hàng và trang giá trên site | thiếu | Slice 2-3 chờ luật sư duyệt thông báo quyền riêng tư (AA-1348). |

### 3.4 Cơ chế chính

| Cơ chế | Thiết kế cho | Thực tế | Kết luận | Nâng cấp |
|---|---|---|---|---|
| S1 writer v2 + fact sheet do code dựng | Viết Master chỉ từ dữ kiện nguồn, chi phí cố định | 97/97, 0 giá bịa, 0 sai số ngày; 1 ngày bị mất, 3 bữa bị hứa, 4 câu lộ nguồn (đã sửa #1906, #1911) | giữ | Chạy lại copy guard ($0) trên mọi tour live sau mỗi lần đổi prompt hoặc guard, thành bước chuẩn của wave |
| Copy guard tất định (bữa ăn, từ cấm, lộ nguồn, khoảng ngày) | Chặn lỗi đã biết bằng code trước khi publish | Phần lớn enforce; hứa bữa ăn chỉ viết lại một lần, không bao giờ giữ (MODES không có "hold") | chỉnh | Sau một lần viết lại hỏng: giữ bài hoặc code tự sửa ("điểm dừng ăn trưa (không bao gồm)") |
| Judge LLM, brand-fit, `quality_score` | Chấm giọng và gate publish | Judge tắt; điểm 10/10 là "qua validate" theo thiết kế, hiển thị như điểm chất lượng | chỉnh | Đổi nhãn thành "số kiểm đã qua"; gỡ code gate sẽ không bật trước khi kappa ≥ 0,6 |
| Day oracle | Bắt ngày trùng, lệch thứ tự, thiếu, thừa | Mọi mã shadow từ 21/10, chưa đọc precision lần nào | chỉnh | Chạy `day_oracle_report.py` ($0), lật mã đạt ≥ 0,70, xoá mã không bao giờ bắn |
| Tour-sync (job CIS + CLI gốc + hook) | Chứng minh mọi dữ liệu dẫn xuất theo kịp bài đang phục vụ | Chạy tốt cho CIS; Booking / CRM chỉ khi agent gọi; hai bộ code trùng | chỉnh | Mỗi chủ một job check có lịch; một sổ check; CLI chỉ điều phối |
| Review Queue + attest + gửi duyệt | Quyết định của người với bài bị giữ hoặc bị sửa | Công cụ tốt; nhưng tour tự xuất bản không đi qua người | giữ | Đưa mẫu 5% tour tự xuất bản mỗi wave (và mọi tour pilot) vào tab Ready |
| Writing memory | Học từ chỉnh sửa của reviewer | ~12,4k dòng, release 0 rỗng | không hợp | Gác lại tới khi có chỉnh sửa thật trên nội dung pilot |
| Cổng N1-N3 khi báo giá | Không bán tour AA không đặt được | Bỏ qua dòng giá tay; không kiểm DMC vận hành; không kiểm lại khi hold / confirm | chỉnh | Kiểm trạng thái DMC vận hành (AA-1455); kiểm lại khi hold và confirm; quyết với khởi hành cố định |
| Maker-checker, chỉ Admin duyệt | Kiểm soát hai người với tiền, giá, nhà cung cấp | Guard DB kỹ; người duyệt thật chưa từng duyệt | chỉnh | Buổi owner trước booking thật; màn duyệt hàng loạt; tuổi hàng chờ duyệt trên Today của owner |
| Chuyển phí huỷ DMC cho đại lý | AA không bao giờ gánh phí DMC | Đúng ở đường chính; lọt khi hợp đồng không có bậc huỷ, khi vượt tổng booking | chỉnh | Bắt buộc bậc huỷ khi publish hợp đồng; hiện số tiền bị gánh trên lợi nhuận case |
| Lọc dữ liệu B2B (DMC ẩn) | Đại lý không bao giờ biết nhà cung cấp | Test OpenAPI, test schema, walk từng lá JSON; mở rộng sang phương án giá | giữ | Chạy walk rò rỉ theo lịch tuần và mỗi minor contract |
| `booking.b2b.v1` + reader dễ dãi ở CRM | Booking thêm trường không làm vỡ CRM | Dễ dãi che độ trễ: CRM ở ~1.22 trong khi Booking 1.24 | chỉnh | Mỗi bên tiêu thụ khai minor đang xử lý; CI đỏ khi trễ quá N ngày |
| Cổng go-live + CI + lịch vận hành | Mọi điều kiện có bằng chứng và hạn | 5/26 đạt bằng chứng thật; 13 dòng hạn 31/12 là ngày giữ chỗ, vài dòng chỉ đóng được khi có prod | chỉnh | Thêm trường "ai làm được"; dời các dòng phụ thuộc prod sang GL-18 ngay |
| Hàng chờ việc của owner (trang quyết định tuần, agenda) | Gom mọi quyết định cần người | Gom tốt, không làm xong trước hạn: G4 chờ từ 26/11 | không hợp | Một buổi cố định ngày trước 31/12; nếu không, chính thức đổi mốc M-PILOT |
| Bài học → guard, ngân sách lane | Biến lỗi lặp thành từ chối bằng máy; giới hạn token | 12-22 bài học/phiên, 21 dòng GRD mở, lane guard mỗi phiên; 33-71% lane vượt ngân sách | chỉnh | Chỉ làm guard cho lỗi lặp ≥ 2 lần hoặc chạm tiền / dữ liệu; tối đa 1 lane guard/tuần; dừng lane ở 1,5× ngân sách |
| RDS dùng chung cho 4 app | Rẻ trên Dev, ngân sách theo role | DB time 26,4 → 52,1 s/giờ trong wave AI; trigger C3 = 8 > 5; browse TripPlanner trượt 4 tuần | chỉnh | Trần đồng thời / DB time cho wave AI; probe ngay các fix AA-1460/1461 thay vì chờ W53 |

## 4. Số liệu live hôm nay (21/12/2026, Dev)

Đọc bằng ba câu SELECT chỉ đọc (role runtime của CIS, Booking, CRM) lúc ~09:10 giờ máy, sau đợt kích hoạt 55 DMC mô phỏng.
Toàn bộ là dữ liệu mô phỏng hoặc từ Excel.

| Chỉ số | Giá trị | Diễn giải |
|---|---|---|
| Tour live (`catalog.v_tour`) | 952 | Khớp CIS published active (952) và bản catalogue của CRM (952 served, cách 0,2 giờ); 61 tour inactive. Lần đầu ba nguồn cùng một số: nên lấy làm định nghĩa "tour live" duy nhất (PR-11). |
| Trip plan bán được hôm nay | 3 / 1.012 | Cờ bán + giá B2B hiệu lực hôm nay + DMC active. 5 plan có cờ bán, 7 plan có giá B2B hôm nay. S300: 3/892. Không đổi về chất. |
| Plan không có thành phần lẫn bản giá | 1.002 / 1.012 | Đây là nút thắt thật: thiếu thành phần hoặc bản giá, không phải thiếu DMC. |
| Plan có DMC vận hành active | 784 | 779 không có cờ bán, 5 có. Kích hoạt DMC không làm tour bán được; 228 plan chưa có DMC. |
| Nhà cung cấp active | 66 (56 DMC) | 55 DMC mô phỏng được kích hoạt sáng nay; 9 inactive, 2 ẩn. |
| Plan không còn tour trong catalogue | 60 | Khoá mềm mồ côi (DM-4.2) chưa được check nào đếm. |
| Tour live có ảnh | 245 / 952 (26%) | 707 tour không ảnh; 172 tour có ≥ 10 ảnh. S313 tính 21% trên 1.014 tour. |
| Trường nguồn có dữ liệu | exclusions 52%, giá 67%, thời điểm đẹp 9%, inclusions 85% | 783 tour (82%) nối với nhà cung cấp. Trần chất lượng của bài viết nằm ở đây. |
| Review Queue chờ | 75 (50 chưa giao, cũ nhất 74 ngày) | Gồm tour giữ theo chính sách (không nhắc); 2 approved, 6 rejected, 169 dismissed. |
| Bản giá tour | 5 published · 24 withdrawn · 6 draft · 1 pending | 0 bản do business owner tự duyệt. |
| Trip case B2B | 46 | 42 từ đại lý tổng hợp, 4 chưa gắn cờ; 10 completed, 30 cancelled, 6 đang mở. 0 case pilot. |
| Tenant pilot | 0 | 10 demo tổng hợp, 4 agency đang phục vụ (dữ liệu mô phỏng), 6 đang offboarding. |
| Chi LLM tháng 12 (tới 21/12) | 27,12 USD | Tháng 11: 53,37 USD. Thử nghiệm 10,89, stage adhoc 8,26 (chồng nhau). Anthropic 19,24, OpenAI 4,50. |
| Chi phí S1 mỗi tour (30 ngày) | 0,031 USD | 11,88 USD / 378 tour. Đợt S313: 0,056 USD/tour. |
| Job 7 ngày | 29.890 thành công / 8 lỗi | Lỗi đều ở CIS (photo_sync 3, recompute 3, place_dedupe 1, ai_usage_rollup 1); 0 job quá hạn chờ. |

Giới hạn đọc: số trip / đề xuất / yêu cầu AA của từng đại lý CRM nằm sau RLS FORCE nên không đọc được bằng một câu
SELECT; các dòng `setting_in_force` chỉ đếm số dòng cài đặt đã duyệt, không cho biết giá trị bật / tắt.

## 5. So sánh đối thủ và thị trường

### 5.1 Định vị

AA không thắng bằng tồn kho (Asian Trails: 20.000+ khách sạn, 5.000+ dịch vụ, đặt tức thì) hay bằng thương hiệu người
(Remote Lands, A&K, Smiling Albino). Chỗ đứng hợp lý là **"nhà thiết kế tour cao cấp có công cụ tức thì"**: một thương hiệu
AA ổn định che DMC bên dưới, nội dung viết lại theo từng đại lý đã kiểm chứng, giá và phí huỷ minh bạch trên báo giá, chi
phí vận hành rất thấp. Trong 12-24 tháng tới đối thủ có vốn sẽ có công cụ tương tự: JTB đồng ý mua 100% EXO (06/2026,
ngày hoàn tất chưa xác nhận), WeTravel mua Tourwriter (09/2026). Cửa sổ của AA là pilot và vài đại lý tham chiếu đầu tiên.

So với nền tảng mua sẵn: không vendor nào gộp hợp đồng DMC với giá theo tier đại lý, nội dung viết lại bằng LLM theo giọng
từng đại lý, CRM giao cho đại lý và planner cho khách. Các phần hàng hoá (đồng bộ kế toán, cổng thẻ, nhập PDF lịch trình,
app khách) có giá 35-149 USD/seat/tháng: nên tích hợp hoặc xuất ra, không tự xây.

### 5.2 Đối thủ DMC cao cấp châu Á

| Tên | Phân khúc | Công nghệ cho đại lý | So với AA |
|---|---|---|---|
| EXO Travel | Premium, 10 thị trường châu Á (+ Ai Cập, Maroc) | EXO Create: dựng lịch trình nhiều ngày, giá và chỗ thật, báo giá chia sẻ, "Book with Review" bởi consultant; chỉ desktop; AI mới hứa (03/2026) | Chuẩn so sánh cho báo giá chia sẻ; AA hơn về nội dung theo đại lý và mobile, kém xa về hàng bán được |
| Asian Trails | Trung đến premium, tồn kho rộng | eConnect (đặt tức thì, < 0,5 s), Cloud Tariff 5 ngôn ngữ, 200.000+ ảnh; cấm đại lý đăng lại nội dung | AA không nên đua tồn kho; học: điều khoản B2B rõ, đa ngôn ngữ |
| Destination Asia | Premium, 9 nước | Agent Hub: 3.500+ ảnh, 160+ video, 400+ factsheet khách sạn, 1.000+ lịch trình | Chuẩn kho tài nguyên thô; AA kém xa về ảnh |
| Khiri Travel | Premium, bền vững, chỉ B2B | Không portal công khai; báo giá tay, hiệu lực 30 ngày, không kiểm chỗ; GSTC cho 8 nước (gồm Việt Nam) | AA có thể nhanh hơn ở báo giá; Khiri hơn ở chứng nhận bền vững |
| Abercrombie & Kent DMC | Luxury toàn cầu, chỉ trade | Trade Hub, cổng thanh toán DMC, 24/7/365, vận hành dưới thương hiệu đại lý | Chuẩn white-label và 24/7; AA ẩn DMC tương đương, thiếu 24/7 |
| Remote Lands | Ultra-luxury chỉ châu Á, bán trực tiếp và qua advisor | Không portal; quản lý tài khoản mỗi chuyến, 24/7, app cho khách | Thắng bằng người; AA không nên bắt chước, chỉ cần chuỗi khẩn cấp rõ |
| Trails of Indochina | Luxury tailor-made Đông Dương | Có đăng nhập, tính năng không công khai; hotline 24/7 | Đối thủ trực tiếp ở vùng lõi của AA |
| Smiling Albino | Luxury riêng tư Thái Lan / Đông Dương | Không công cụ; công bố dải giá luxury theo người / ngày (từ 400 USD) | Mẫu cho dải giá "từ" công khai của AA |
| DTH Travel, Discova | B2B quy mô lớn | Tourplan + front-end riêng; tailor-made vẫn offline | Mua back office, tuỳ biến front-end: hướng phổ biến |
| LuxGroup (luxtraveldmc.asia) | DMC luxury gốc Việt Nam | Portal trade 5 ngôn ngữ (ra mắt ITB Berlin 03/2026), không mô tả chức năng đặt | Đối thủ gần nhất về định vị nội dung + portal |

### 5.3 Nền tảng mua sẵn

| Tên | Loại | Điểm chính | So với AA |
|---|---|---|---|
| Tourplan | ERP DMC kỳ cựu | 450+ khách hàng, 10.000+ người dùng/ngày; không thấy AI gốc trên trang công khai; CTO mới mùa xuân 2026 | Sâu ở hợp đồng, allotment, kế toán; giá không công bố |
| Kaptio | Nền tảng multi-day trên Salesforce | "AI teammate" Kai, Ari, Rúna (cụm "AI-native" chỉ thấy trong podcast) | Câu chuyện AI agentic rõ nhất ở nhóm cũ; chi phí doanh nghiệp + Salesforce |
| Lemax | Back office cloud cho DMC | Portal B2B, API phân phối; Lemax GO "live trong 90 ngày" | Mẫu cho allotment, PO, credit stop |
| Tourwriter (WeTravel) | Lịch trình và giá FIT luxury | 99-149 USD/user/tháng + 1.199 USD setup; không thấy CRM, portal, AI | Rẻ cho định giá FIT; thiếu phần đại lý |
| Wetu | Trình bày lịch trình, kho nội dung, phân phối cho đại lý | Co-brand / white-label, Share và Agent Access, 17 ngôn ngữ, 294.000+ tài nguyên | Gần nhất với studio của AA; AA hơn ở viết lại theo đại lý, kém ở trình bày và ngôn ngữ |
| Safari Portal | Builder đề xuất + CRM + thanh toán | 299-399 USD/tháng, AI ở mọi gói, MCP ở Pro | Chuẩn trình bày luxury giàu ảnh |
| TourConnect AI | Copilot e-mail → lịch trình có giá cho DMC | Trên Tourplan / Hero; số liệu do vendor tự báo | Khoảng trống lớn nhất của AA: soạn báo giá bằng AI |
| Maya, Jyper, flyo.ai | Agent hộp thư cho DMC | "Giá, điều khoản, ngoại lệ luôn qua người trước" (Maya) | Mẫu "AI soạn, người duyệt" khớp nhóm 3 người |
| TourRadar | Marketplace multi-day + MCP | Máy chủ MCP và endpoint ChatGPT tìm và khởi tạo đặt tour | Hướng phân phối qua trợ lý AI; chưa cần cho pilot |

### 5.4 Ma trận năng lực

| Năng lực | Chuẩn thị trường | Tốt nhất | AA hôm nay | So sánh |
|---|---|---|---|---|
| Hàng bán được (tour có giá, chỗ, DMC) | Tariff đầy đủ theo thị trường | Asian Trails eConnect | 3 plan bán được hôm nay | kém |
| Một cửa cho đại lý (tariff, lịch trình, media) | Gần như mọi DMC premium có hub | Destination Asia Agent Hub | CRM + studio một cửa, tariff AA theo tier | ngang |
| Dựng lịch trình nhiều ngày + báo giá chia sẻ | Hiếm; đa số báo giá qua e-mail | EXO Create | Builder có giá AA, diễn tập 37/37; trang trip chưa sẵn (AA-1329/1332) | kém |
| Nội dung cho đại lý tự đăng | Tài nguyên thô | Wetu (co-brand), Destination Asia (khối lượng) | Master viết lại + bản theo giọng từng đại lý; chưa thử với đại lý thật | hơn |
| White-label, ẩn DMC | Chỉ A&K nói thẳng | A&K (dịch vụ), Wetu (tài liệu) | DMC ẩn, có test từng lá JSON | hơn |
| AI viết nội dung có kiểm chứng | AI chung, miễn phí | Grounding vào catalog (Nezasa), người ký mọi hành động (Tern) | Fact sheet do code dựng, 0,031 USD/tour; chưa có cổng giữ bài, chưa hiện bản ghi review | hơn |
| AI soạn báo giá từ e-mail đại lý | DMC mới hứa, vendor đã có | TourConnect Itinerary Assist | Chưa có | thiếu |
| Tốc độ báo giá | Không có chuẩn công khai; "trong ngày hoặc ngày làm việc sau" | Đề xuất đầy đủ trong ngày | Chưa đo; chưa có cam kết | kém |
| Ảnh và media | Kho ảnh lớn cho đại lý | Asian Trails 200.000+ ảnh | 26% tour live có ảnh | kém |
| Đa ngôn ngữ | 5 ngôn ngữ ở DMC lớn | Wetu 17 ngôn ngữ | Tiếng Anh | thiếu |
| Dịch vụ 24/7, duty of care | Bắt buộc ở luxury | A&K 24/7/365; Remote Lands quản lý mỗi chuyến | Chưa có mô hình dịch vụ viết thành văn | thiếu |
| Thanh toán trade | Hoá đơn + chuyển khoản | Cổng thanh toán DMC của A&K | Hoá đơn theo booking, ghi tay + 2 người duyệt; không PDF / e-mail | kém |
| Điều khoản huỷ và phí trên báo giá | Thang huỷ công bố | Hiện khi đặt (Asian Trails) | Chuyển phí DMC theo luật (AA-1416); chưa in đủ trên báo giá | ngang |
| Kiểm soát hai người với giá, tiền | Hiếm khi quảng bá | Maya đưa giá về người | Maker-checker trong DB | hơn |
| Kết nối API / MCP cho đối tác | XML ở DMC lớn | Asian Trails API; TourRadar MCP | Contract nội bộ cho CRM; chưa có API công khai | kém |
| Chính sách phúc lợi động vật, bền vững | ABTA: cưỡi voi là "không chấp nhận được"; GSTC | Khiri GSTC 8 nước | Giữ tour + người duyệt; chưa có chính sách công bố | kém |
| Chi phí sở hữu | Bộ SME 3 user ~400-450 USD/tháng | (Tourplan ~1.250+ USD/tháng, số bên thứ ba) | Dev ~182/300 USD hạ tầng tháng 12 + 27 USD LLM; chi phí thật là công bảo trì 5 app | ngang |

### 5.5 Đại lý cao cấp kỳ vọng gì

- Thấy tiền của mình trên mỗi báo giá: net, giá bán lẻ gợi ý, biên của đại lý; hoa hồng cao là tiêu chí số 1 với nhà cung
  cấp ưu tiên (Travel Weekly 2026).
- An toàn và an ninh là nhu cầu mới số 1 của khách (Virtuoso 07/2026): số khẩn cấp 24/7, quy trình sự cố, yêu cầu bảo hiểm.
- Nội dung chính xác: 74% thành viên Virtuoso dùng AI, mối lo lớn nhất là độ chính xác (62%); "thông tin người trong
  cuộc" (khách sạn mới, trải nghiệm đi trước) được 40% nêu.
- Đề xuất nhanh, đẹp, mang thương hiệu đại lý; với AA nên tự cam kết trả lời trong ngày, đề xuất có giá trong 24-48 giờ.
- Điều khoản rõ trên báo giá: đặt cọc, hạn trả, tiền tệ, ai chịu phí ngân hàng và tỷ giá, thang huỷ (mốc tham chiếu
  Khiri: miễn phí từ 22 ngày, 25% ở 21-8 ngày, 50% từ 7 ngày).
- Sản phẩm cho gia đình nhiều thế hệ, chuyến riêng tư, giá theo cấu hình phòng.
- Thanh toán tin cậy, trả hoa hồng và hoàn tiền đúng hạn; thông tin consortium (Virtuoso…) được hỏi khi onboarding.
- Chính sách động vật và dữ liệu khách viết thành văn (UK / Úc theo ABTA; GDPR Art. 3(2) khi phục vụ khách EU).

### 5.6 Xu hướng AI và thị trường

| Xu hướng | Hàm ý cho AA |
|---|---|
| Hợp nhất: JTB-EXO, WeTravel-Tourwriter, TBO-Classic Vacations | Đối thủ có vốn sẽ có công cụ trong 12-24 tháng; khoá quan hệ đại lý sớm bằng nội dung và tốc độ |
| Copilot báo giá AI cho DMC đi qua vendor, DMC châu Á mới hứa | Bước AI dễ thấy nhất tiếp theo của AA: soạn trip plan từ e-mail đại lý, người duyệt |
| AI cơ bản thành hàng miễn phí (Travefy, WeTravel, Safari Portal) | "Dùng AI" không còn là lợi thế; lợi thế là nội dung đã kiểm chứng và giọng riêng từng đại lý |
| "Travel slop": địa điểm bịa, hình giả làm mất niềm tin | Mọi địa điểm, khách sạn, khoảng cách phải đối chiếu dữ liệu có cấu trúc; chặn publish khi lạ |
| Google yêu cầu người kiểm chứng nội dung AI; quy tắc "scaled content abuse" | Giữ bản ghi review mỗi tour; các bản theo đại lý phải khác nhau thật |
| EU AI Act Art. 50 áp dụng từ 02/08/2026 | AA không là pháp nhân EU, nhưng đại lý EU có thể hỏi; bước biên tập của người là lối miễn trừ |
| Kênh advisor tăng: Virtuoso Mỹ +21% năm 2025 | Thị trường đích đang lớn; consortium là kênh của 2027 |
| Japan đứng đầu, Việt Nam đi lên trong xếp hạng luxury | Pilot nên dẫn bằng tuyến lấy Việt Nam làm trục, kết hợp Nhật / Thái |
| Cấm cưỡi voi lan rộng (Indonesia; Đắk Lắk lộ trình sau 2026) | Business owner cần chốt chính sách công bố trước khi gặp đại lý UK / Úc |
| Phân phối qua trợ lý AI (MCP) bắt đầu | Để sau; giữ trigger "tenant trả tiền yêu cầu" |

### 5.7 AA hơn ở đâu, kém ở đâu

- **Hơn:** viết lại nội dung theo từng đại lý (Wetu chỉ co-brand, không viết lại); DMC ẩn sau thương hiệu AA; chi phí viết
  0,03-0,06 USD/tour; maker-checker trong DB; chuyển phí huỷ DMC theo luật; CRM PWA trên điện thoại (EXO Create chỉ
  desktop); AI nội dung đi trước các DMC châu Á đã xem.
- **Kém:** hàng bán được (3 plan); tốc độ báo giá (chưa có báo giá chia sẻ dùng được, chưa có AI soạn báo giá); ảnh
  (26%); dịch vụ 24/7 và duty of care; thanh toán (ghi tay, không PDF); đa ngôn ngữ; chính sách động vật và bền vững.

Nguồn chính (xem 21/12/2026):
[JTB-EXO (BusinessWire)](https://www.businesswire.com/news/home/20260615106801/en/JTB-to-Acquire-Asian-DMC-Leader-EXO-Travel-for-Accelerated-Global-Growth),
[Skift JTB-EXO](https://skift.com/2026/06/18/jtb-is-expanding-out-of-japan-exo-travel-is-the-latest-deal/),
[EXO Create](https://www.exotravel.com/exo-create),
[Asian Trails eConnect](https://www.asiantrails.travel/econnect/),
[Destination Asia](https://www.destination-asia.com/tailormade/),
[Khiri GSTC (TTG Asia)](https://www.ttgasia.com/2026/01/07/khiri-travel-achieves-group-wide-gstc-certification-in-asia/),
[Khiri terms](https://khiri.com/terms-conditions/),
[A&K DMC](https://abercrombiekent.com/dmc),
[Smiling Albino](https://www.smilingalbino.com/what-does-private-luxury-travel-cost/),
[LuxGroup (Travolution)](https://www.travolution.com/news/luxgroup-launches-luxtraveldmc.asia-and-strengthens-its-b2b-pivot/),
[Tourplan](https://www.tourplan.com/), [Kaptio](https://www.kaptio.com/),
[Lemax multi-day report](https://lemax.net/blog/the-forces-splitting-the-multi-day-tour-market/),
[Tourwriter pricing](https://tourwriter.com/software-pricing-plans),
[WeTravel-Tourwriter (Dealroom)](https://dealroom.co/news/148559-wetravel-buys-tourwriter-after-92m-raise-to-chase-luxury-travel-operator/),
[Wetu](https://webflow.wetu.com/operators), [Safari Portal](https://safariportal.app/pricing),
[Travefy](https://travefy.com/pricing),
[TourConnect](https://www.einpresswire.com/article/860317220/tourconnect-ai-launches-itinerary-assist-2-0-new-chat-interface-sets-benchmark-in-travel-ai-for-dmcs),
[Maya](https://www.mayatravel.ai/solutions/dmcs), [TourRadar AI agent](https://www.tourradar.com/mlp/ai-agent),
[Virtuoso Network Pulse 07/2026](https://static.virtuoso.com/division-finance/Network%20Pulse%20Surveys/VirtuosoNetworkPulseSurvey_2026_July_FINAL%20RESULTS%20-%20Global.pdf),
[Virtuoso Luxe Report](https://static.virtuoso.com/division-marketing/PR/2025%20Press%20Releases/2026%20Luxe%20Report_Global_FINAL.pdf),
[Virtuoso +21% (Luxury Travel Advisor)](https://www.luxurytraveladvisor.com/data-trends/virtuoso-us-forum-2026-network-reports-21-us-sales-growth-and-bullish-hiring-outlook),
[Travel Weekly survey 2026](https://www.travelweekly.com/industry-survey-2026),
[Google: gen-AI content](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content),
[EU AI Act Art. 50](https://artificialintelligenceact.eu/article/50/),
[Skift: travel slop](https://skift.com/2026/01/02/welcome-travel-slop-era/),
[Phocuswright 2026 (Hospitality Net)](https://www.hospitalitynet.org/news/4135583/ai-agents-and-the-battle-for-the-traveler-dominate-day-1-of-the-phocuswright-conference-2026.html),
[ABTA animal welfare](https://www.abta.com/sustainability/animal-welfare/abta-animal-welfare-guidelines-basic-welfare-requirements-and),
[Indonesia elephant riding ban](https://www.worldanimalprotection.org/latest/news/indonesia-bans-elephant-riding-to-protect-welfare/).
Số liệu do vendor tự báo (TourConnect, Maya) và giá bên thứ ba (Wetu, Tourplan) chưa được xác nhận; một số số liệu Virtuoso
lấy từ đoạn trích tìm kiếm.

## 6. Rủi ro chính

| Rủi ro | Mức | Bằng chứng | Ai đóng được |
|---|---|---|---|
| Không có hàng bán được, chưa có phạm vi pilot | nghiêm trọng | 3/1.012 plan bán được hôm nay; 1.002 plan không có thành phần lẫn bản giá; thị trường và 30-50 tour chưa chọn | business owner (chọn tour, giá); agent (đường bán, bản giá) |
| Bước cần người đứng yên: tự duyệt, người dự phòng, ISMS, DPA, GL-18/19 | cao | G4 chờ từ 26/11; 10/11 dòng cổng dữ liệu pilot mở | tech lead (chốt ngày); business owner |
| Kiểm soát truy cập, xác thực và khôi phục trước dữ liệu thật: còn mở | cao | Xem AA-1440, AA-1054, AA-1182, GL-22, GL-24, GL-25 | agent; tech lead |
| Nội dung tự xuất bản không có cổng giữ bài | cao | Judge tắt, day-oracle shadow; 16 lỗi / 97 tour sau khi live (CW-1) | agent |
| N3 bỏ qua DMC vận hành ở đường giá tay; DMC đọc lại lúc Generate | cao | BK-01 (sửa trong AA-1455), BK-06 | agent |
| Trang báo giá CRM chưa sẵn sàng; CRM chậm 2 minor contract | cao | AA-1329 Todo, AA-1332 Backlog; AA-1456 | agent |
| Năng lực dồn vào quy trình thay vì pilot | cao | 5/6 lane S318 "later"; công cụ quy trình +31,8k dòng / 21 ngày (DP-01) | tech lead |
| Nguồn nội dung mỏng | vừa | Ảnh 26%, exclusions 52%, thời điểm đẹp 9% | content staff; agent (đề xuất khớp ảnh) |
| Xoá dữ liệu khách theo yêu cầu ở Booking / TripPlanner: còn mở | vừa | GL-28, AA-1443 | agent |
| Liên tục vận hành khi không có agent: còn mở | vừa | AA-1110; runbook-only drill chưa chạy | tech lead; business owner |
| Chi phí sau khi hết credit 31/12 chưa có kịch bản | vừa | OC-111/112/113 chưa bắt đầu | agent |
| DB chung chậm khi có wave AI | vừa | DB time ×2; C3 8 > 5; browse TripPlanner trượt 4 tuần | agent |
| Chưa có quyết toán case; phí DMC còn đường lọt | vừa | AA-1364 Backlog; BK-08 | agent; business owner (luật phí) |
| Mô hình dịch vụ cao cấp chưa viết: 24/7, khiếu nại, dòng tiền và pháp nhân, kinh tế đơn vị | vừa | Không lĩnh vực nào audit được (critic) | business owner; tech lead |
| E2E Partner đỏ ~22% lượt, quarantine rỗng | vừa | 12/54 lượt 10-21/12 | agent |
| Số liệu catalogue không thống nhất giữa các nguồn | thấp | 845 / 929 / 952 / 1.011 ở các log | agent |

## 7. Lộ trình đề xuất

### 7.1 Giai đoạn 0: tới 31/12 (pilot-ready trên Dev)

| Việc | Issue |
|---|---|
| Buổi owner cố định ngày (60-90 phút, phiếu điền sẵn): thị trường, 30-50 tour, GL-18/GL-19, tự duyệt giá và chi trả một lần, cấp quyền người dự phòng, ký ISMS, giờ làm cho thư pilot | AA-1158, AA-1189, AA-1110, AA-1166 |
| N3 chặn tour có DMC vận hành chưa active; lưu DMC trên dòng báo giá, chặn đổi DMC khi đang có hold | AA-1455 |
| Viết lại "đường bán đúng" trong plan.json và báo cáo tuần (thành phần hoặc gói DMC + bản giá); đưa tập tour pilot tới "bán được hôm nay" | AA-1189 |
| KPI `sellable_today` theo nước + định nghĩa "tour live" duy nhất trong snapshot và M-PILOT | |
| Trang trip CRM 5 tab, thấy net trước khi thêm dòng AA; CRM đọc phương án giá 1.24 | AA-1329, AA-1332, AA-1456 |
| Script xoá dữ liệu khách Booking / TripPlanner dùng lại đường xoá tenant AA-1093, một lần apply trên đối tượng tổng hợp | AA-1443 |
| Các hạng mục truy cập trước dữ liệu thật mà agent làm được | AA-1440, AA-1054 |
| Chạy lại diễn tập B2B, thêm bước 11-14 (xác nhận lại, voucher, completed, huỷ có phí DMC) | |
| Chạy runbook onboarding đại lý trên một đại lý tổng hợp, ghi last_tested | |
| Cổng chất lượng rẻ: chạy báo cáo day-oracle và lật mã đạt; mẫu 5% tour tự xuất bản mỗi wave vào Review Queue; giữ hoặc tự sửa câu hứa bữa ăn | |
| Kịch bản chi phí không tài trợ từ budget và ledger LLM | OC-111 |
| Dời các dòng cổng phụ thuộc prod hoặc luật sư (GL-02, GL-26, GL-14) sang GL-18 | |
| Probe ngay các fix truy vấn AA-1460/1461 thay vì chờ W53 | AA-1460, AA-1461 |
| Gắn lại nhãn M-PILOT cho issue nuôi tiêu chí mở; tick tiêu chí 6 và 9 có bằng chứng | |

### 7.2 Giai đoạn 1: tháng 1/2027

| Việc | Issue |
|---|---|
| Đóng case và quyết toán | AA-1364 |
| Một bản phát hành: màn staff DMC / khách sạn + bộ chọn CRM + chặn ghi E2E, chứng minh bằng một tour tổng hợp hai DMC | AA-1455, AA-1456, AA-1457 |
| Check tour-sync của Booking và CRM thành job có lịch của từng chủ; một sổ check | |
| Sinh check khoá mềm từ sổ contract; trạng thái contract lấy từ bản dump; guard độ trễ minor contract | |
| Một lượt quyết cửa sổ lưu L3 cho Booking / TripPlanner, thêm kind TTL | |
| Ảnh: đề xuất khớp có điểm cho tập tour pilot vào tab duyệt ảnh, đặt KPI phủ ảnh | AA-1427, AA-1452 |
| Golden eval đủ lực (biên tương đối, 6 mẫu); xoá `eval-regression` s1_old; dọn đường S1 batch (giữ `batch_prompt`) | AA-790 |
| Copilot staff: soạn trip plan và báo giá từ e-mail đại lý bằng catalogue + bản giá AA, người duyệt (hỏi trước khi tạo issue) | |
| Một trang mô hình dịch vụ pilot: chuỗi khẩn cấp 24/7 (DMC → AA trực), khiếu nại, phản hồi sau chuyến, điểm DMC | |
| Một trang dòng tiền (pháp nhân, tài khoản, tiền tệ, thuế, chốt sổ, xuất kế toán) + mô hình hoà vốn | |
| E2E: một danh tính mỗi spec, ghim đồng hồ, lượt đỏ phải có fix hoặc quarantine có hạn | |
| A3 atomize song song 2-4 với khoá theo tour | |
| M5 P0 (tách module, Deploy Prod chỉ plan, bảo vệ môi trường prod): 0 USD, không đổi Dev | |
| Miền gửi thư của pilot, hoá đơn / voucher / yêu cầu DMC thử như người nhận thật | OC-114 |

### 7.3 Giai đoạn 2: trước prod (M5)

| Việc | Issue |
|---|---|
| Đóng nhóm cổng trước dữ liệu thật và trước prod | AA-1182, AA-1166, AA-1352, GL-19 |
| Mục tiêu khôi phục viết vào thư pilot và DPA; hạ tầng prod (Multi-AZ khi có prod) | GL-22 |
| Rà soát cô lập dữ liệu theo đại lý ở Booking (DATA-05) | |
| Thanh toán thẻ cho đại lý ngoài Việt Nam nếu thị trường pilot cần | AA-980 |
| Trang thương mại: form hỏi hàng vào CRM sau khi duyệt thông báo quyền riêng tư; kiểm lệch giá tự động | AA-1348 |
| Ghi trigger build-vs-buy cho back office (số đại lý, số staff) | |
| Kênh consortium 2027 (Virtuoso On-Site, Traveller Made Asia) khi có đại lý tham chiếu | |
| MCP chỉ đọc cho trợ lý AI của đại lý, chỉ khi tenant trả tiền yêu cầu | |

### 7.4 Nên dừng hoặc tạm gác

- Công cụ quy trình mới và lane guard tới 31/12 (trừ main đỏ hoặc lỗ an toàn thật); tối đa 1 lane guard/tuần sau đó.
- Guard cho mọi bài học: chỉ làm cho lỗi lặp ≥ 2 lần hoặc chạm tiền / dữ liệu / bảo mật.
- Implementation notes cho mọi issue (+457 file từ 01/12): chỉ giữ cho migration, auth, nhiều repo (quyết định của tech lead).
- Phát triển writing memory: đóng băng, giữ test.
- Đường S1 Bedrock Batch, `eval-regression` s1_old, code gate brand-fit sẽ không bật.
- Module CRM mới tới khi có đại lý thật; tắt module không dùng cho tenant pilot bằng feature key.
- Tính năng Booking mới sau AA-1455/1456: một cửa sổ cứng hoá (BK-01, BK-06, diễn tập).
- Phiên cuối tuần 13-15 giờ: chuyển sang chạy vận hành theo lịch, không cần người.
- Hai bộ tour-sync song song: giữ một sổ check.

### 7.5 Đã tiến bộ từ S300 (01/12)

- Dữ liệu: drift 17 mở → sạch; vi phạm RLS 1 → 0; Migration Apply 0 lỗi; 92 bản copy migration tự động.
- Khôi phục: có kế hoạch AWS Backup với bản copy khác vùng hằng tuần (S300: 0); PITR RTO 17 phút; khôi phục bản copy 8,5
  phút; khôi phục một đối tác Booking 1.726/1.726 dòng.
- Cổng go-live 1/20 → 5/26; load test GL-12 đạt (p95 400 / 487 ms, 0% lỗi).
- GuardDuty bật; nguồn cảnh báo vào snapshot với log sự kiện bảo mật 365 ngày (AA-1454).
- Tour-sync thành tính năng: chứng minh dữ liệu dẫn xuất và chặn đóng wave (AA-1428).
- Booking: epic B2B AA-1355 12/13 xong; chuyển phí huỷ DMC (ADR 0003 Accepted); bản giá 2 năm; nhiều DMC và khách sạn
  theo đêm (backend); CONTEXT 3.300 → 279 dòng.
- CRM và TripPlanner: tài khoản cơ bản đủ chuẩn, CRM và studio một sản phẩm, đường acc1 cho AI TripPlanner đóng rủi ro một
  nhà cung cấp.
- Quy trình: first-pass 4/9 → 76-94%; WIP thật 21 → 4-5; danh sách chờ người 79 → 8 dòng; token mỗi phiên 300M → 99M; tin
  nhắn tech lead mỗi phiên 38 → 2; lessons 243 KB → 101 KB.
- Không đổi: hàng bán được (3/892 → 3/1.012), GL-18/19 trống, các bước của business owner, bus factor 1.

## 8. Phụ lục

### 8.1 Phương pháp

- 7 lane audit theo lĩnh vực (viết, dữ liệu, Booking, CRM/TripPlanner/site, nền tảng, sẵn sàng pilot, quy trình), mỗi lane
  liệt kê luồng có trạng thái, cơ chế (thiết kế cho → quan sát → kết luận → nâng cấp), điểm, điểm mạnh, vấn đề, so với S300.
- Mỗi lane có một người thẩm định đối kháng đọc lại code và bằng chứng: phán quyết từng vấn đề (xác nhận / một phần /
  bác), sửa mức độ, chấm lại điểm, thêm vấn đề bị bỏ sót, sửa trạng thái luồng. Báo cáo này dùng điểm của người thẩm định,
  bỏ phần bị bác, dùng mức đã sửa.
- Một critic chỉ ra 10 khoảng trống không lane nào phủ (dòng tiền, vận hành trong và sau chuyến, manifest khách, thao tác
  thật của 3 người, kinh tế đơn vị, sự kiện liên app hỏng, e-mail và thương hiệu, joiner / leaver, so sánh thị trường).
- Nghiên cứu thị trường 4 góc (DMC, nền tảng, AI, thị trường advisor) từ nguồn công khai, rồi một lượt kiểm chứng: 12 chỗ
  sửa, 9 khẳng định bị bỏ.
- Số live: ba câu SELECT chỉ đọc chạy trong container của CIS, Booking, CRM ngày 21/12; nghĩa từng khoá trong
  `q_keys.md`.
- Mốc so sánh: audit S300 ngày 01/12 (`docs/audits/2026-12-01-S300-ecosystem-audit/`).

### 8.2 Giới hạn

- Số theo từng đại lý CRM (trip, đề xuất, yêu cầu AA, outbox TripPlanner) nằm sau RLS FORCE, chưa đọc.
- `setting_in_force` chỉ đếm dòng cài đặt đã duyệt, không cho biết giá trị.
- Toàn bộ dữ liệu Dev là mô phỏng hoặc từ Excel; không luồng nào chạy với đại lý, DMC hay tiền thật.
- Không đi bộ UI, không đo thời gian thao tác của từng vai trò; dòng tiền ngoài hệ thống, vận hành trong chuyến và manifest
  khách chỉ được critic nêu, chưa audit.
- Trạng thái Linear không đọc lại; dựa vào `plan.json`, backlog và log phiên.
- Giá vendor và số liệu AI do vendor tự báo chưa xác nhận; không có kiểm thử xâm nhập bên ngoài.

### 8.3 Tệp liên quan

- Dữ liệu cho trang web: [`data.json`](data.json), trang: [`index.html`](index.html).
- Đầu vào cục bộ (không commit): `.tmp-session/S318/audit/areas.json`, `market.json`, `live_cis.txt`, `live_booking.txt`,
  `live_crm.txt`, `q_keys.md`, `.tmp-session/S318-start-snapshot.md`.
- Bằng chứng trong repo: `docs/ops/go-live/checklist.yaml`, `docs/backlog/tracker/plan.json`,
  `docs/audits/2026-12-15-S313-session/con44-load/README.md`, `docs/audits/2026-12-20-S317-session/c43-w52/README.md`,
  `docs/architecture/db-schema-reference.md`.
