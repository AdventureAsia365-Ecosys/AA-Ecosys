# S306 — 06/12/2026: chuyến B2B diễn tập chạy trọn vòng, chất lượng pipeline viết, RCP danh tính org, dòng đỏ đầu phiên

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 06/12 ~11:50 → ~21:00 +07; Claude Code khởi động lại 1 lần lúc 13:05 và chạm
trần dùng 5 giờ 1 lần — lane resume từ cache, không mất việc). Số liệu cuối phiên: `docs/audits/2026-12-06-S306-session/state-snapshot.md`.

## Quyết định của Nghiệp (theo giờ)

- ~12:05 chốt danh sách 14 việc; cho phép tạo fixture B2B giả lập; agent reboot RDS khi bảng job rảnh; tạo issue mobile
  Phase 0 cho S307.
- ~12:10 thêm AA-782, AA-1278, AA-1281 vào phiên vì "pipeline viết tour và viết bài vẫn chưa thực sự ổn"; duyệt chi
  ≤ 1,50 USD cho A/B và 1 USD/tuần cho eval golden hằng tuần.
- ~13:15 duyệt deployment `org` (RCP danh tính org) sau khi agent kiểm plan 2/1/0.
- ~13:18 duyệt bản giá v2 và bật bán tour fixture (Okinawa Mangroves, DMC giả lập SUP-000015).
- ~14:40 đăng nhập SSO acc1 để agent apply root `acc1-bedrock` (quyền cho TripPlanner).
- ~20:20 đăng nhập lại SSO acc2 (phiên 8 giờ hết hạn).

## Done (bằng chứng live, comment trên Linear)

- **AA-1265** alarm tuổi bản sao snapshot về OK (27,34 < 30 ngày); quy tắc ADR 0007 + DM-9.7; log PG 30 ngày terse.
- **AA-1378** 839/845 tour đang bán không có SKU, 0 trùng → Package grid khoá theo mã tour CIS; hợp đồng chỉ gói không che
  giá khách sạn/dịch vụ (root #1158).
- **AA-1266** cổng schema dump sạch: drift 18 → 0 mở, RLS 0 vi phạm (Infra #1148, root #1160, #1163).
- **AA-1270** `start_red.py` 9 kiểm dòng đỏ đầu phiên (root #1161); lần chạy thật tìm ra Partner E2E Dev đỏ 2,8 ngày.
- **AA-1283** validator WIP tính cả In Review, hàng chờ ngày tách riêng, baseline/forecast, khối PR-20 (root #1162).
- **AA-1264 / AA-1342 / AA-1344** TripPlanner #344: Share là nút chính (J1 4 chạm ở 1440 và 390), trang Nepal đủ 82 tour + lọc,
  form lead đại lý có nhãn và đọc lỗi.
- **AA-1267** reboot RDS 05:33:48–05:34:59Z áp `pg_stat_statements.max=20000`; Performance Insights sau reboot:
  `v_tour_place` 2,2 % tải DB (< 10 %).
- **AA-1281** eval golden hằng tuần (CIS 525 + #1831): lượt đầu tự chạy 16:12, 0,77 USD; t2 + t9_blog `non_inferior`, s1
  `inconclusive` (2/3 cặp).
- **AA-782** A/B Haiku 5.5 vs Sonnet 5.5 viết blog: **no_go** (light 2 vs 3); bản nháp đầu bị giữ 7/8 và 8/8 → chất lượng
  blog sống nhờ vòng sửa (1,8 lượt writer/bài, 0,093 USD/bài); chi 0,62 USD.
- **AA-1345** TripPlanner #348 (Included sạch, ảnh dự phòng cố định, nước của ảnh) + CIS #1833 (ô My work 162/845 tour có
  ảnh bìa).
- **AA-1201** token + lint chỉ giảm và axe trong CI ở cả 4 app (CIS #1834, Booking #424, Partner #486, TP #349); cổng axe
  CIS `--strict` xanh trên host thật.
- **AA-1383** mỗi DMC đúng 1 yêu cầu, không có danh tính khách; giữ chỗ kết thúc thì tự rút yêu cầu DMC (Booking #422 bk-088,
  #423; Partner #485).

## In Review / dở → S307

- **AA-1361** hoá đơn cọc theo booking đã chứng minh (AAT-2026-000007); còn "booking còn 20 ngày nhận một hoá đơn trọn gói".
- **AA-1362** cổng chi trả DMC: bước 10 của chuyến diễn tập đã có (root #1172) nhưng lượt chạy 20:00 dừng vì SSO hết hạn
  giữa chừng → chạy lại.
- **AA-1278** RCP: TLS thêm 4 dịch vụ + RCP danh tính org gắn NonProd (Infra #1147, apply management 06:15:40Z + aa365);
  Access Analyzer 0 ACTIVE; CloudTrail +1 giờ 0 lượt bị chặn → kiểm lần cuối rồi Done.
- **AA-1280** TripPlanner gọi được acc1 (Infra #1149, acc1 apply local, TP #347, CIS 526); drill CIS pass 5 + 1 từ chối dự
  kiến, TP pass; **CRM chưa drill** vì agency thử tắt AI.
- **AA-1355** epic B2B: lát "điều khoản thương mại theo hợp đồng DMC" live (bk-087, Booking #419/#420); còn phía đại lý,
  giữ giá 48 giờ, 409 khi giá đổi, phụ thu, voucher.
- **AA-1173** phần agent xong (Prowler 4.656 fail, triage); còn review tháng 11 và GitHub App đọc (tech lead).
- **AA-1004** anomaly monitor ≥ 08/12.

## Phát hiện và sửa trong phiên

- Bảng Pipeline CRM trả 500 khi đại lý có trên 200 thẻ (một dòng audit tối đa 200 id) — Partner #482; E2E Dev xanh lại.
- Chuyến B2B diễn tập chạy lần đầu (lane l9/l12/l14): tool thiếu `include_test`, ref câu trả lời phải bắt đầu SYNTHETIC,
  desk cần `test=1`, builder của đề xuất đã gửi không hiện thông báo giá (Partner #488 sửa). Kết quả cuối: 29/31.
- Fixture tour định giá tay: tool `tools/uat/b2b-fixture.cjs` (root #1159).

## Lưu ý kỹ thuật

- Reboot RDS không reset `pg_stat_statements` — đo "sau mốc" bằng Performance Insights.
- Không chạy script exec dài khi wave còn deploy cùng service (lượt A/B đầu mất, 0 USD).
- Phiên SSO acc2 hết sau ~8 giờ: chuyến diễn tập dài cần đăng nhập mới nếu phiên đã quá ~7 giờ.

## Sau chốt phiên (06/12 tối)

- **Jira:** tech lead duyệt, đã đăng 4 comment (PR-33 10793, PR-24 10794, PR-26 10795, PR-22 10796) sau khi kiểm lại
  từng số trên Dev; các chỉnh sửa ghi trong `docs/audits/2026-12-06-S306-session/jira-drafts.md`.
- **Quyết định của tech lead:** role SSO AA-Developer giữ toàn quyền trong giai đoạn Dev, thu hẹp khi có prod;
  khoá MFA cứng cho root acc2: không mua (đề xuất passkey miễn phí thay thế); drill CRM: làm.
- **AA-1280 drill CRM** (agency thử `sen-vang`, AI bật bằng chính chủ agency qua Settings > AI, ngân sách agency 2 USD):
  bước 0 Claude Haiku trên acc1 trả lời (pass); bước 1 (giả lập acc1 tắt) Nova Lite trên acc2 bị từ chối
  AccessDenied. Chi 0,000207 USD. Nguyên nhân: SCP vùng của org (Infra #1135, 04/12) chặn mọi việc ở us-east-2, kể cả
  Bedrock gọi qua profile `us.` (Bedrock kiểm quyền lại ở vùng đích). Từ 05/12 lượt dò hằng ngày của CIS cho mọi model
  chat acc2 (nova-lite, nova-2-lite, llama4-scout/maverick, kimi-k3) đều `refused access_denied`; Cohere embed vẫn ok.
  Sửa: Infra #1154 (merge 60be303e, agent review approve, test chặn tái phát). Tech lead cho apply: root management apply local (aa-mgmt) 06/12 ~21:20 ICT, plan 0 add / 1 change / 0 destroy, SCP live đã có `bedrock:*` ở câu 3. Drill CRM chạy lại 21:24 ICT: bước 0 acc1 3/3 pass, bước 1 Nova Lite acc2 3/3 pass, 0,000626 USD. AI của `sen-vang` đã tắt lại. AA-1280 Done (đủ drill 3 app).

