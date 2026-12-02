# S301 — Dọn 22 mục chờ chị Thư (16/22 Done), mặc định tạm + lịch xem lại trước prod, xác nhận thao tác không quay lại được, USD-only, chất lượng blog T9 đạt

**Tác nhân:** Claude Code (Ultracode) — VSCode/WSL. **Thời gian:** 02/12 06:25 → ~14:45 +07 (đổi tài khoản Claude 1 lần giữa phiên).
**Snapshot cuối phiên:** [state-snapshot.md](../audits/2026-12-02-S301-session/state-snapshot.md) · **Jira:** [jira-posted.md](../audits/2026-12-02-S301-session/jira-posted.md) (nháp: [jira-drafts.md](../audits/2026-12-02-S301-session/jira-drafts.md)) · **Bằng chứng:** [2026-12-02-S301-session/](../audits/2026-12-02-S301-session/) · **Trang học FE:** [fe-foundations/](../audits/2026-12-02-S301-session/fe-foundations/index.html)

## Trạng thái

- Mở phiên: STS acc2, ECS 8/8 COMPLETED khớp S300 (CIS api 1338 / worker 907, admin 137; Booking 191 / 92; CRM 241 /
  218), CIS ready 513, Booking bk-079; `shared.job` chỉ 1 job định kỳ; không wave. Lệch: lịch ops thiếu `done:` cho các
  dòng S300 → đã đánh dấu (root #1105).
- **Quyết định của Nghiệp (theo giờ):** 06:45 làm hết danh sách; kiểm sheet 22 mục theo Jira + trang 15 câu; OC-073 bỏ
  bước duyệt, dọn luôn; AA-1189 anh duyệt rule tạm (TH deny rồi restore); trả phí ≤ 5 USD rồi AA-921 "chạy hết hôm nay,
  trần 20 USD"; kéo lên sớm AA-1218/1222/1223/1224/1225/1226/1263; mặc định tạm cho mục vận hành, rồi pháp lý/thương mại;
  #2 ship trang pháp lý với pháp nhân "đang xác nhận"; #17 tạo NCC pending + nối hết; #11 cấp preset "Pricing team" cho
  e2e-cis-cs và **giữ luôn** (agent dùng chủ động, báo mỗi lần); AA-1169 giữ luật thương hiệu gia đình, chặn hứa hẹn,
  rồi "đo thêm 1 lượt" (r7); AA-1256 duyệt bản giá Bhutan thật (không bật bán); AA-1263 đóng: không áp dụng; tiền tệ
  chi phí net NCC giữ nhiều tiền tệ; guard CI retention log group (ổn định hơn tiết kiệm nhỏ); Jira "PR-32 + 1 tóm tắt
  trên PR-20", "Đóng cả 4 + đăng".
- **Done (bằng chứng live):** AA-1181, AA-1214, AA-1215, AA-1216, AA-1217 (đóng lúc chốt phiên: Review Queue live không còn hộp thoại trình duyệt), AA-1218, AA-1219, AA-1220, AA-1222, AA-1223,
  AA-1224, AA-1225, AA-1226, AA-1256, **AA-1169** (r7 xác nhận: FPY 0,417, non-inferior, 0 hard stop, panel 0/12 contract + 0/12 hứa hẹn, lần thứ hai liên tiếp). **Canceled:** AA-1263 (catalog không có tour Việt Nam; 0 dòng thiếu embedding).
- **In Review:** AA-1277 (chờ hoá đơn reseller thật 04–08/12, OC-100), AA-1189 (chỉ còn chủ DN tự duyệt giá — buổi TOTP).
- **In Progress:** AA-921 (code live CIS #1778;
  phần trả phí bị chặn vì writer t9_blog chưa có R1 pass, chốt S271 → đề xuất R1 phiên sau), AA-1004 (phần "từ 03/12").
- **22 mục chờ chị Thư (sheet):** 16 Done, 6 mở (#3 #6 #10 #11 #14 #18) — đúng 6 việc chỉ chị làm được, đã đăng lên PR-32.
  Trang 15 câu: 0 câu trả lời.

## Thay đổi Codebase

| Repo | PR | Nội dung |
|---|---|---|
| AA-Ecosys (root) | #1104 / #1105 / #1106 / #1107 / #1108 | Retention + ownership `shared.aws_bill_invoice`; lịch ops S301, hướng dẫn giá, mặc định tạm; luật tour live bỏ tour SYNTHETIC (CIS 516); guard registry retention log group; 6 mặc định tạm thêm + lịch xem lại mọi mặc định tạm trước go-live (OC-103, GL-23) |
| AA-CIS-App | #1772–#1787 | AA-1277 hoá đơn reseller là bill chính thức tháng (CIS 514); kit ConfirmModal v2 + useConfirm + toast hoàn tác, 27 hộp thoại trình duyệt thay bằng kit, lint `no-native-dialog` (AA-1217); câu trả lời Jev của chủ DN làm dữ liệu hiệu chỉnh; AA-1169 kiểm động vật hoang dã + địa lý, t9_write v13 (CIS 515), hard stop pipeline-word ghi lại mà vẫn đo, prereg r5/r7; kit ChangeDiff (AA-1226); AA-921 R2 tenant hiệu chỉnh writer-wide; AA-1223 tour SYNTHETIC ra khỏi catalog + số ngày planner (CIS 516); theme slate trung tính cho trang tenant (AA-1224); job `place_embed_fill` (AA-1263); ẩn nút ghi với phiên chỉ xem (AA-1215); kit CurrencySelect + enabled currencies (AA-1219); bỏ nhãn nội bộ trên màn staff + mở rộng copy guard (AA-1220) |
| AA-Booking | #370–#379 (trừ #377 đóng) | Picker NCC phân trang tới cap API (AA-1214); xác nhận thao tác không quay lại + khoá draft đề xuất đã chốt (AA-1216); tour có giá theo version published coi là sẵn sàng (AA-1256); Figma coverage đúng lại (AA-1225); audit log tên + giờ địa phương + diff có nhãn (AA-1226); picker tiền tệ chỉ tiền tệ bật (AA-1219); 3 lần kit sync |
| AA-Partner | #439–#450 (trừ #446 đóng) | Xác nhận / hoàn tác thao tác tiền, pháp lý, đăng bài, xoá (AA-1218); minimatch GHSA; thêm quan hệ bằng POST search + kết quả tại chỗ (AA-1222); chuông studio xác nhận (AA-1218); CRM CurrencySelect (AA-1219); tên chuyến theo tour + ngày, bỏ badge điểm studio (AA-1220); 3 lần kit sync; annex DPA sinh lại; **#450** job Visual trên host thật giữ dưới ngưỡng WAF; **#451** spec E2E Dev bấm xác nhận |
| AA-TripPlanner-Web | #323 / #324 / #325 / #327 / #328 | Add-on SYNTHETIC ẩn, "Getting there" từ điểm dừng đầu, số ngày gõ tay (AA-1223); không dấu Adventure Asia / vàng trên trang đại lý (AA-1224); 3 lần kit sync; **#329** kéo nhanh điểm dừng đặt đúng chỗ |
| AA-CIS-Infra | #1105–#1110 | Copy CIS 514 / 515 / 516; trang HTML ngắn khi CRM bị giới hạn tốc độ (AA-1222); guard CI mọi log group có retention + mọi Lambda có log group riêng; #1110 Migration Sync đọc main hiện tại |
| AA-Website | #3 | Trang Privacy / Terms / Cookies / Security, địa chỉ sạch, link chân trang (#2, pháp nhân "đang xác nhận") |

## Thay đổi Hạ tầng

- **DB Migrate apply:** CIS 514, 515, 516 (copy Infra #1105, #1107, #1108). Booking / CRM không có migration mới.
- **Terraform Apply CIS:** Infra #1106 (trang 429 HTML cho CRM edge).
- **Dữ liệu Dev (đếm, không dump):** OC-073 rút 2 TK ngân hàng SYNTHETIC; AA-1189 rule TH deny tạm rồi restore (844/844);
  55 NCC pending tạo + 854/917 tour cũ nối NCC (64 còn lại có lý do); bản giá Bhutan Honeymoon v1 (e2e-cis-cs nhập,
  submit; tech lead duyệt, Published, không mở bán); Philippines 18 ảnh → 11 điểm đến; place card (Khövsgöl fact,
  Nong Khouay rejected); 1 chuyến khách thử cho AA-1223; hoá đơn SYNTHETIC-S301-1 ghi rồi rút.
- **Log group:** 23/23 có retention; guard CI chặn log group không retention.
- **Alarm CRM edge rate (07:52–12:14):** nguồn là job Visual sau deploy của AA-Partner (Playwright từ runner GitHub, mọi
  trang × 2 cỡ × 2 theme) vượt 5000 request / 5 phút → WAF 429, 9/9 run Visual sau deploy đỏ. Sửa phía test (Partner
  #450, ngân sách 4000 request / 5 phút); luật WAF giữ nguyên.
- **Org:** acc2 đã vào org acc4 lúc 17:23 ICT 01/12 (mail "An AWS account has joined your organization"); bill T11 acc4
  1,31 USD (thẻ), acc3 Marketplace T11 1,06 USD.

## Bằng chứng verify

Ảnh và kết quả script trong `docs/audits/2026-12-02-S301-session/` (llive, l22-*, verify-booking, verify-2..4, l1214,
aa1169-r6-panel). Chi phí trả phí: AA-1181 0,0019 USD; AA-1169 r5 0,53 USD (dừng sớm vì hard stop), r6 1,35 USD,
r7 1,34 USD → **tổng trả phí phiên ≈ 3,23 USD** (trần đã duyệt 5 USD cho AA-1169).

- **AA-1169 r7** (prereg `w5-t9-r7`, run `df03038e`): non_inferior (1,17 vs 4,42 claim lỗi / bài, cận trên −1,76 so
  với biên 4), first-pass yield 0,417 (r6 0,333), hard stop 0, writer 1 request / 0,056 USD mỗi bài. Panel 6 agent:
  contract 0/12, hứa hẹn rõ 0/12, không split ([aa1169-r7-panel/](../audits/2026-12-02-S301-session/aa1169-r7-panel/README.md)).
- **AA-1217:** `/admin/review` live không bật hộp thoại trình duyệt (Playwright chỉ đọc, ảnh `l1217/review-queue-live-1440.png`).
- **Alarm CRM edge:** run Visual tay toàn bộ trang trên portal (run 46819270171) xanh, 0 request bị chặn ([crm-edge-alarm/](../audits/2026-12-02-S301-session/crm-edge-alarm/README.md)).
- **Bill tháng 11 (Cost Explorer từng tài khoản):** acc1 0,34 USD, acc3 1,24 USD (1,06 hoá đơn Marketplace riêng trước
  11/11 + 0,18 qua acc1), acc4 1,31 USD (KMS key 1,00) → ≈ 2,89 USD trả thẻ; credit Lift chỉ trừ Cost Explorer.
- **CI đỏ trên nhánh chính lúc chốt phiên → đã sửa:** TripPlanner Visual (lỗi thật: kéo nhanh điểm dừng lệch 1 ô, TP
  #329), Partner E2E Dev (spec chưa bấm xác nhận sau AA-1218, Partner #451), Infra Migration Sync (2 run chồng nhau đọc
  main cũ, Infra #1110), Booking Release Please (v0.19.0 kẹt vì PR release đi chung batch với PR đổi workflow → nhánh tạm trỏ
  commit release (tag thôi vẫn 403), chạy lại: release v0.19.0 + file OpenAPI, #354 "autorelease: tagged", xoá nhánh tạm).

## Còn lại

- AA-1277: hoá đơn reseller thật 04–08/12 (OC-100) → ghi lên Monthly bills, đóng.
- AA-1189: chủ DN tự duyệt một bảng giá (buổi TOTP 30 phút, PR-32 mục 3).
- AA-921: đề xuất R1 cho writer t9_blog rồi mới trả phí phần LLM.
- AA-1221 (LoadError theo thẻ) — mục cuối của epic AA-1203.
- Mail AWS/GAPV Roadshow: tech lead trả lời "1-1 và KIRO" (đề xuất; QUICK bỏ qua).
- AA-1004: việc "từ 03/12" (gỡ role SSO reseller trong acc2, tag từ acc4, budget/cảnh báo acc4, đối soát T11).
- OC-101 kiểm lại Cost Explorer acc2 (dữ liệu sau chuyển org); OC-062 ZAP 03/12.
- Follow-up nhỏ: log guard cải thiện nhỏ; Partner copy-text cờ `--tenant`; đường template drawer Reports; hash audit
  log; desk accept seats; lý do huỷ hoa hồng; picker dịch vụ Booking cap 50.

## Lưu ý kỹ thuật cho phiên sau

- Thân PR do lane viết chỉ nhắc mã issue ở dòng `Refs` (check "PR title" đỏ nếu lạc).
- Sửa phụ lục DPA ở repo gốc → kèm PR Partner sinh lại `annex3.generated.json`.
- Số migration giao lúc ship, không lúc mở lane.
- Job Visual chạy trên host thật phải tự giới hạn số request (WAF 5000 / 5 phút / viewer).
- PR release-please merge một mình, không chung batch merge queue với PR đổi `.github/workflows` (release kẹt 403).
- Không chạy kiểm live bằng tài khoản E2E owner CRM trùng lúc E2E Dev chạy (chung bucket 600 request / phút → 429).
- Tài khoản ngoài acc2 đọc chi phí: `acc1-admin` (payer, thấy cả acc3 sau 11/11), `nghiep_aa365` (acc3 cả tháng), `aa-mgmt` (acc4).
