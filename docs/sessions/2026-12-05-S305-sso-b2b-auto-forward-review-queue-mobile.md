# S305 — 05/12/2026: SSO cho acc2, B2B chuyển tiếp tự động (ADR 0024), Review Queue theo ngày, tư vấn app mobile

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 05/12 ~09:00 → ~19:30 +07; chạm trần dùng 2 lần, workflow resume
sau khi đổi tài khoản). Số liệu cuối phiên lấy từ `docs/audits/2026-12-05-S305-session/state-snapshot.md`.

## Quyết định của Nghiệp (theo giờ)

- ~09:05 "Ok, làm hết đi"; ~09:20 dùng SSO `aa365-sso` cho acc2, không hỏi STS/MFA nữa (đã lưu quy tắc).
- ~10:00 STS hay SSO: SSO hằng ngày, IAM user + MFA chỉ còn cho break-glass. ~11:55 anh bật MFA luôn-luôn cho Identity
  Center acc4 (kiểm: lần đăng nhập 11:57 = mật khẩu + TOTP), rồi mới ship chuỗi PR SSO.
- ~11:30 app mobile: đồng ý 5 quyết định — web trước + Web Push (PWA) cho thành viên đại lý trên CRM (~0,40 USD/tháng),
  Phase 0 từ ~07/12, nút liên hệ + .ics trên My trip, app store chỉ xét sau go-live +8 tuần.
- ~15:00 AA-1376 UX khó dùng → làm lại; 5.1 (đối soát chi phí với cái đang có) CÓ; 5.2 KHÔNG đưa admin key (chị Thư giữ).
- ~15:30 BỎ quyền huỷ miễn phí 8 %: DMC đổi giá → tự cập nhật giá đại lý (giữ nguyên margin AA) + báo, đại lý tự quyết;
  chính sách lọc dữ liệu khách 2 chiều; thử E2E đầy đủ do agent làm.
- ~15:35 dừng AA-921 tới pilot; thu hồi 7 app OAuth cũ của tài khoản GitHub cá nhân (0 PAT còn lại ở đó).
- ~16:00 quy trình duyệt: 1 có (bỏ logic huỷ miễn phí), 2 có (tự chấp nhận khi DMC xác nhận đủ), 3 giữ 48 h sau đổi giá,
  4 giữ quy tắc phụ thu sau xác nhận, 5 hộp thư chung + link DMC để sau. Quy tắc theo hợp đồng từng DMC/đại lý, Pricing ›
  Policy là mặc định.
- ~17:00 ADR 0024 câu 1–4 có; câu 3 đổi: "DMC phải thông báo rõ ràng, AA không chịu chênh", ghi rõ trong chính sách.
  Ngoại lệ duy nhất của lọc dữ liệu (voucher): "cách nào tốt thì làm, đừng gây thiệt hại cho AA".
- ~17:20 nguyên tắc: AA bán FIT, là lớp giữa — lọc + chuyển tiếp tự động thông tin được phép giữa DMC và đại lý, không
  duyệt tay từng thứ; ghi rõ chính sách trong hợp đồng với cả hai bên (memory `fit-intermediary-auto-forward`).
- ~18:00 route LLM: giữ thiết kế — GPT chạy Bedrock acc1 trước, OpenAI API là fallback (không tắt); Anthropic API vẫn
  đứng đầu (credit startup). Thí nghiệm cũng theo acc1-first; không thêm cảnh báo AWS, giữ trần hiện tại theo app/model.
- ~18:40 nháp Jira gom tiếp sang phiên sau; "làm tiếp rồi chốt phiên".

## Done (bằng chứng live, comment Done-evidence trên Linear)

- **AA-1185** (DMARC 26 thư 0 lỗi, security.txt 200 trên 5 host), **AA-1183** (rotation check 0 đỏ, ACM 0 lỗi, 4 secret
  e2e-tenant đã mất hẳn — OC-084), **AA-1184** (lịch vận hành + .ics; collector xanh), **AA-1262** (CRM drawer New trip,
  crm-095), **AA-1279** (đối soát chi phí LLM tháng 11 với cái đang có: coverage 2,2 %, Anthropic/OpenAI hiện
  `not_configured` vì không dùng admin key; CIS 524).
- **AA-1359** (giá cuối từ net DMC đã xác nhận, D4b = C): live 584.42 → 701.31 USD; sau đó Booking #415 + Partner #480
  bỏ câu huỷ miễn phí, báo đại lý, đại lý tự quyết.
- **AA-1375 / AA-1376 / AA-1377** Review Queue: 71/71 finding trả 200, 665 span đúng; workspace toàn chiều rộng (CIS #1825);
  anh publish 1 tour Nepal 14:48 (v3 human + attest, khoá human, audit published; sau publish chỉ có lượt gọi a3_*).
- **AA-921** chuyển Backlog (parked tới pilot, comment điều kiện mở lại).

## In Review / đang dở → S306

- **AA-1361 / AA-1362** (cọc + lịch trả DMC, cổng chi): bk-084, bk-086 (chỉ chép hợp đồng nháp, không tắt khoá duyệt)
  applied; Booking #405/#414 deployed. Còn: chứng minh trên một chuyến thử có DMC giả lập (root #1153 tool
  `node tools/uat/b2b-e2e.cjs --run`, cần tech lead duyệt 1 tour định giá tay cho fixture).
- **AA-1383**: guard + nhịp nhắc 12 h/20 h/quá hạn live (9/9 kiểm); còn "tour định giá tay gửi đúng 1 yêu cầu" (cùng chuyến thử).
- **AA-1355** epic B2B: ADR 0024 Accepted (`docs/adr/0024-contract-driven-b2b-policies.md`), contract booking.b2b.v1 1.19,
  Booking #417 B2B desk UX phase 1. Còn các lát triển khai ADR 0024 (điều khoản theo hợp đồng từng DMC/đại lý).
- **AA-1201**: Web Vitals 4 app gửi về ingest CIS (CIS #1817, Booking #412, Partner #479, TP #343); còn token/lint/axe.
- **AA-1267**: browse p95 177 ms (< 300); `pg_stat_statements.max` 20000 chờ reboot bảo trì; còn đo v_tour_place sau reboot,
  quyết t4g.medium sau 1 tuần.
- **AA-1004**: acc2 chạy SSO (Infra #1138 + root #1150 + 4 repo app); Identity Center MFA ALWAYS_ON; còn anomaly monitor ≥ 08/12.
- **AA-1265**: alarm tuổi bản sao snapshot vẫn ALARM lúc chốt (bản db-migrate-369 đã xoá, tuổi 26,5 ngày < 30) → chờ datapoint đêm nay.
- **AA-1212** epic AI: CIS #1826 — thí nghiệm + claim instrument mặc định GPT-6 Luna trên acc1; guard AA-998 thu hẹp cho
  khoá kết nối `acc1` chỉ trong code instrument.
- Nhỏ: gỡ chữ thừa "gentle" cuối Day 4 tour Nepal đã publish; source-fact matcher cho câu "Overnight at…".
- Mobile Phase 0 cần anh cho phép tạo issue Linear.

## Artifact / tư vấn

- App mobile (6 app): https://claude.ai/artifact/MYeUbGmrMfBrtdaE4FyJz8 — `docs/audits/2026-12-05-S305-mobile-app-advisory/`.
- Quy trình duyệt B2B: https://claude.ai/artifact/44FfeQUhhFzhev98GaQEAz — `docs/audits/2026-12-05-S305-approval-ux/`.
- Chính sách theo đối tác (ADR 0024 nháp + tóm tắt): `docs/audits/2026-12-05-S305-counterparty-policy/`.

## Jira

Đã đăng 05/12 ~19:4x sau khi tech lead duyệt: PR-33 (10760), PR-22 (10761), PR-26 (10762), PR-32 (10763), PR-20 (10764) — `docs/audits/2026-12-05-S305-session/jira-drafts.md`.

Bổ sung ~20:05 (ghi ở đầu S306 vì phiên SSO hết lúc chốt):

- Tech lead hỏi gỡ báo cáo app mobile trên Jira. Đã rà PR / KAN / CON: không comment nào báo nghiên cứu app mobile.
- Link PRD "AA mobile app" của chủ doanh nghiệp (mô tả PR-12, comment 10724 trên PR-25) là yêu cầu gốc của chị ấy, giữ nguyên.
- Quy tắc từ nay: nghiên cứu, tư vấn, dự tính chưa làm thì không báo cáo trên Jira; chỉ báo việc đã build và ship.
- 4 PR bot mở sau lúc chốt (root #1157, CIS #1827, Booking #418, Partner #481) mang sang S306, ship bằng một lượt `ship_wave`.

## Lưu ý kỹ thuật

- Route GPT thật: mọi stage không phải thí nghiệm chạy acc1 từ route v11 (12/11); 10 USD OpenAI tháng 11 phần lớn do thí
  nghiệm pin `gpt-6-luna-openai` (AA-1050 8,95 USD) → nay đã về acc1-first.
- CodeQL `js/incomplete-hostname-regexp`: host giả trong test dựng thành RegExp → dùng regex literal đã escape; không
  dismiss cảnh báo bằng API.
- `scripts/pre-push.sh --integration` của CIS dựng Postgres tạm và đóng dấu cho test integration bị diff chạm (pre-push chặn nếu thiếu).
