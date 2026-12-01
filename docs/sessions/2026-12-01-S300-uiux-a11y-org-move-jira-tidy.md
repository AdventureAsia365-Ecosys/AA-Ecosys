# S300 — Tư vấn UI/UX + kit accessibility (AA-1199), planner search (AA-1200), trang trạng thái (AA-1198), acc2 vào org công ty, gọn Jira + Linear

**Tác nhân:** Claude Code (Ultracode) — VSCode/WSL. **Thời gian:** 01/12 06:25 → ~22:10 +07 (OOM WSL lúc ~20:15, làm tiếp sau đó).
**Snapshot cuối phiên:** [state-snapshot.md](../audits/2026-12-01-S300-session/state-snapshot.md) · **Jira:** [jira-posted.md](../audits/2026-12-01-S300-session/jira-posted.md) (nháp: [jira-drafts.md](../audits/2026-12-01-S300-session/jira-drafts.md)) · **Tư vấn UI/UX:** [2026-12-01-S300-uiux-advisory/](../audits/2026-12-01-S300-uiux-advisory/README.md) · **Audit hệ sinh thái:** [2026-12-01-S300-ecosystem-audit/](../audits/2026-12-01-S300-ecosystem-audit/README.md) · **Chuyển org:** [org-move/](../audits/2026-12-01-S300-session/org-move/README.md) · **Bước tay tech lead do agent làm:** [hand-steps/](../audits/2026-12-01-S300-session/hand-steps/README.md)

## Trạng thái

- Mở phiên: STS acc2, ECS 7/7 COMPLETED khớp S299 (CIS api 1330 / worker 899, Booking 190, CRM api 239 / web 209),
  CIS ready 508, Booking bk-079; `shared.job` / `booking.job` = 0, `crm.job` 2 job định kỳ; không wave. Nghiệp chốt
  06:40: làm cả 10 việc + AA-921; việc chờ tech lead thì agent tìm cách tự làm (không lách kiểm soát dành cho người).
- **Done:** AA-1197 (Close month tháng 10 + PDF niêm phong `X-Pdf-Seal: match`), AA-1157 (view as vai thấp hơn, CIS +
  Booking), AA-1198 (trang trạng thái: đẩy SEV1/2, nguồn Actions cache, khai báo sự cố live, smoke trang admin-only;
  CIS 509), AA-1199 (kit accessibility 4 app: axe 0/116 lỗi tương phản, toast lỗi không tự tắt), AA-1200 (planner search
  có ngưỡng + trạng thái rỗng, bỏ mã issue trong Jobs, sửa chữ; CIS 511).
- **In Review:** AA-1181 (bằng chứng live (d), (b), credit ảnh (f), ảnh gần tour O8; bản đồ preview sửa TP #322; credit
  "©" sửa CIS #1770), AA-1189 (proof 1 + 3 PASS sau 3 lỗi đã sửa; proof 2 tự duyệt chỉ chủ DN làm được), AA-1183 (phần
  code xong; còn tay tech lead), AA-1004 (acc2 đã vào org công ty, còn danh sách "từ 03/12").
- **In Progress:** AA-1169 (r3 chưa đạt → r4 đang chạy), AA-921 (CIS #1755 + CIS 510 live; còn phần LLM).
- **Mới:** AA-1199, AA-1200, AA-1201 (Backlog) theo yêu cầu ~08:50; tối: 12 epic AA-1202…AA-1213 + 141 issue
  AA-1214…AA-1354 (nhãn `s300-audit`) từ hai bản audit, 23 bổ sung phạm vi trên issue đang mở; archive 12 Done.
- **Ops (lịch `docs/ops/calendar.yaml`):** OC-032 / OC-031 / OC-030 / OC-003 (root #1095), OC-025 "sau", OC-026 (cap
  openai-direct 25 → 10 USD), OC-002 (release + dependabot 4 app; Infra #1092/#1093 hoãn ≥ 03/12), OC-074 (đã bật từ
  16/11), OC-020 xong; thêm OC-100 (chốt T11 bằng hoá đơn reseller), OC-101 (acc2 xem Cost Explorer, 02/12), OC-102
  (gỡ trail riêng acc2, từ 08/12).

## Thay đổi Codebase

| Repo | PR | Nội dung |
|---|---|---|
| AA-Ecosys (root) | #1089 / #1090 / #1092 / #1094 / #1095 / #1096 / #1097 / #1099 / #1100 | Dependabot; db-schema-reference; sửa ghi chú chi phí sai (báo cáo S299); UAT identity `studio-viewer` (O2); review dung lượng tháng 11 + báo cáo chi phí tới 30/11; bằng chứng live Content workspace (AA-1181); data standards v1.17 (alarm bộ nhớ RDS, lần chạy retention live đầu tiên); script đo accessibility (AA-1199); ship_wave chờ run deploy chứ không chỉ commit health |
| AA-CIS-App | #1738 / #1741 / #1754 / #1755 / #1757 / #1758 / #1759 / #1760 / #1762 / #1763 / #1764 / #1765 / #1766 / #1767 / #1768 / #1769 / #1770 / #1771 | Release 0.23.0; dependabot; O9 chú thích forecast; AA-921 tóm tắt giọng tenant trên Tenant 360 (CIS 510); AA-1181 credit ảnh từ metadata + ảnh gần tour + sửa luật "a" (FORBIDDEN_WORD); AA-1198 (CIS 509) + 2 sửa test; AA-1199 kit quick wins + contrast follow-up; AA-1200 ngưỡng planner (CIS 511), tên principal scheduler, copy check; cross-spawn GHSA; AA-1169 luật claim T9 (CIS 512, shadow) + kiểm pipeline word, t9_write v12, prereg w5-t9-r4 (CIS 513); nút Accept giá tham chiếu; credit UTF-8 EXIF |
| AA-Booking | #354 / #358 / #359 / #360 / #361 / #362 / #363 / #364 / #365 / #366 / #367 / #368 / #369 | Release 0.19.0; dependabot; AA-1189 F1 page rule Commercial, F2 tour giá tay thành sản phẩm báo giá được, bảng "Tour left out" hiện tên tour; sửa trang rate sheet 500 (useT phía server, Sentry); AA-1200 chữ; kit sync + font tự host, focus ring, tab title, route states; copy check |
| AA-Partner | #419 / #426 / #427 / #428 / #429 / #431 / #432 / #433 / #434 / #435 / #437 | Release 0.16.0; dependabot; O7 comment; AA-1200 chữ studio (tên tour trong lý do thẻ, API usage chỉ khi dùng, tên nước); cross-spawn; kit sync + accessibility CRM/studio; h1 trang Brand + badge chưa đọc; copy check; smoke h1 VI |
| AA-TripPlanner-Web | #313 / #315 / #316 / #317 / #318 / #320 / #321 / #322 | Release 0.19.0; dependabot; skip link + h1 planner; ngưỡng tương đồng + trạng thái rỗng; cross-spawn; kit sync; bản đồ preview gửi origin cho Mapbox (`strict-origin`) |
| AA-CIS-Infra | #1096 / #1097 / #1098 / #1099 / #1100 / #1101 / #1102 / #1103 / #1104 | Tắt detailed metrics API Gateway stage CIS (~9,6 USD/tháng) + sửa ghi chú chi phí; run-script kiểm ghim báo giá; copy CIS 509–513; alarm RDS FreeableMemory (< 200 MiB, 3 × 5 phút); RCP TLS + tag policy (report-only) |

Release tuần (OC-002): CIS 0.23.0, Booking 0.19.0, TripPlanner 0.19.0, Partner 0.16.0. Release mới sinh sau merge hôm
nay (CIS #1756 0.24.0, Partner #430 0.17.0, TripPlanner #319 0.20.0) để lượt tuần sau.

## Thay đổi Hạ tầng

- **acc2 vào org công ty, sớm 1 ngày** (reseller xác nhận Billing Transfer xong 17:17 ICT, tech lead đồng ý): pre-move
  snapshot, refresh Cost Explorer lần cuối 25/11–02/12 (0,03 USD), invite + accept 10:23Z, smoke (probe LLM 42 lượt,
  35 ok, 7 bị từ chối = chặn đã biết của tài khoản LLM fallback; 0,008 USD), apply 3 local (1 import, 7 add, 2 change):
  OU Transitional, budget acc2 350 USD, budget org 300 → 450 USD, anomaly monitor, Identity Center, tag quản trị; Drift
  + Terraform Apply root=management run 46627632753 "No changes" (tech lead duyệt `org`). Biên bản: [org-move/](../audits/2026-12-01-S300-session/org-move/README.md).
- **RCP + tag policy:** Infra #1103, Terraform Apply root=management run 46634726562 (tech lead duyệt `org`; 5 add, 2
  change). RCP `aa-rcp-enforce-tls` trên Transitional + NonProd: HTTP bị chặn, HTTPS ok; tag policy report-only ở root.
  ~1 h sau: log ALB, CloudTrail tài khoản và org về đều, không lỗi giao.
- **Terraform Apply CIS (Infra #1096):** run 46545330289, 2 in-place, `metricsEnabled=false` kiểm live. Alarm RDS
  FreeableMemory (Infra #1099).
- **DB Migrate apply:** CIS 509, 510, 511, 512, 513 (copy Infra #1098, #1100, #1101, #1102, #1104). `/health/ready`:
  CIS 513, Booking bk-079, CRM crm-092 (Booking / CRM không có migration mới).
- **Run-script chỉ đọc:** `aa1189_quote_pin_check.py` run 46591121805 (`pinned=true`).
- **ECS exec (đếm, không dump):** credit "©": DRY RUN 56 dòng lỗi mã hoá (Trung Quốc 49, Đài Loan 4, Philippines 2,
  Mông Cổ 1) → xoá 56 → backfill đọc lại 2.895 ảnh, ghi 56 credit (393 dòng có credit) → DRY RUN lại = 0.
- **LLM gateway:** cap openai-direct 25 → 10 USD (v3, audit `agent:S300-OC-026`).
- **Retention:** 3 kind ops (`retention_ops_sample`, `_event`, `_external_check`) và `retention_tenant_api_usage` chạy
  live lần đầu (0 dòng xoá), lịch chạy giờ là live; dòng xoá đầu tiên của tenant_api_usage từ 16/12, lần HELD đầu tiên
  dự kiến 31/12.
- **Deploy cuối (snapshot):** CIS api :1338 / worker :907 `dev-db1bc1c4`, admin :137 `dev-7a3efa24`; Booking api :191
  `0d0582b2` / admin :92 `fdf4fcdb`; CRM api :241 `55eff7f8` / web :218 `e6840358`; TripPlanner web `4a7bd9cc`.

## Bằng chứng verify

- **AA-1197:** Close month tháng 10 cả 4 tài khoản (infra 213,87 USD, LLM fallback 0,20, LLM serving 0,76, management
  0,08), mỗi PDF tải về `X-Pdf-Seal: match`, hash khớp; close lần 2 → 409 `bill_closed`
  ([hand-steps](../audits/2026-12-01-S300-session/hand-steps/README.md) bước 1).
- **AA-1157:** CIS + Booking view-as: banner, ghi bị 403 `view_as_read_only`, Back trả vai cũ, cookie đăng nhập không
  đổi, audit `staff.view_as_started/ended` (hand-steps bước 3; chạy bằng E2E owner, không phải tài khoản tech lead).
- **AA-1198:** [aa1198/README.md](../audits/2026-12-01-S300-session/aa1198/README.md) — forecast có dòng Actions cache
  (CIS 10,6 GB / 10 GB thật ngày 01/12), route check bắt lỗi render cài sẵn (trước đó lọt), sự cố SYNTHETIC #1 khai báo
  qua UI → resolved, 14 dòng timeline gồm mốc drill đẩy SEV2.
- **AA-1199:** [l1199/](../audits/2026-12-01-S300-session/l1199/README.md) — 3 lượt capture (CIS, Booking, CRM, studio,
  TripPlanner; 1440/390 × sáng/tối): axe 0 node tương phản, tab title, 1 h1, skip link, 0 request Google Fonts, 0 lỗi
  CSP; toast lỗi còn ở 2 s và 12 s, tắt bằng nút ([toast-live](../audits/2026-12-01-S300-session/l1199/toast-live/README.md)).
- **AA-1200:** [l1200/live](../audits/2026-12-01-S300-session/l1200/live/README.md) — chuỗi vô nghĩa → trạng thái rỗng,
  "Hoi An" vẫn khớp; ngưỡng 0,35 / 0,3 sửa được trong Platform settings; Jobs "By" 0/151 ô có `aa-`; chữ Booking /
  CRM / studio đã sửa live; copy check xanh trên main 3 repo. Lưu ý dữ liệu: nhiều truy vấn tiếng Anh lọc theo Việt Nam
  giờ rỗng (ít place Việt Nam có embedding trên Dev).
- **AA-1181:** [aa1181/README.md](../audits/2026-12-01-S300-session/aa1181/README.md) — (b) preview tour tay thật có 6
  ảnh PASS, header noindex/no-store/no-referrer, link hết hiệu lực khi tour đổi (CIS 410); (d) bản nháp facts chờ duyệt
  PASS, trang công khai giữ facts cũ, sau publish hiện "Tips" khi cache làm mới (F2: không purge, follow-up); (f) credit:
  6/24 ảnh CN có credit; O8: Alishan xếp khoảng cách tăng dần, chú thích "N km from the tour". Bản đồ preview: FAIL do
  `no-referrer` → TP #322 sửa, Mapbox 200 kèm origin. F3 "Â Neil Wade" → CIS #1770 + sửa dữ liệu (DRY lại = 0). Tour
  SYNTHETIC S300 đã retire (TripPlanner 410). Chưa kiểm hành vi: "Run checks" với chữ "a" sau deploy (ghi trả phí).
- **AA-1189:** [aa1189/README.md](../audits/2026-12-01-S300-session/aa1189/README.md) — proof 1 báo giá ghim v1 PASS
  (960,00 USD, `pinned=true`, sau Booking #363); proof 3 chặn Thái Lan PASS (807/844, CRM Thailand 37 → 0, AA prices
  14 → 10) rồi khôi phục (844/844, 37); dọn sạch (v1 rút, tour off sale). Proof 2 tự duyệt: chỉ phiên chủ DN.
  Lỗi tìm ra: F1 #359, F2 #363, bảng tên tour #364 (chỉ kiểm code, live cần rule deny).
- **AA-1169:** [aa1169-panel/README.md](../audits/2026-12-01-S300-session/aa1169-panel/README.md) — r2: contract 0/12,
  hứa hẹn rõ 1/12 (t9b-029) → tech lead chọn (b). r3 (run `66f93c80`, 1,34 USD): contract 2/12 (writer nhắc "source",
  "seed"), hứa hẹn rõ 1/12 (t9b-028), FPY 0,25 < 0,30 → chưa đạt. r4: CIS #1771 + 513, prereg `w5-t9-r4` (12 mẫu
  cũ, ước tối đa 2,54 USD, cap 4,8), job `c429d1fd` xếp 20:58 ICT. Kết quả r4 (run `5849edbd`, xong 21:59 ICT, 1,38 USD): non-inferior (claim lỗi/bài 2,0 vs 5,17 đối chứng), first-pass yield 0,25 (< 0,30). Panel 6 người đọc: **contract text 0/12** (đạt; r3: 2), **hứa hẹn rõ 1/12** (t9b-029: FAQ hứa thấy báo/voi khi nguồn chỉ nói công viên có chúng; chưa đạt), borderline-only 9, sạch 2. Ba lỗi r3 (006, 014, 028) đã hết. Gate replay: check từ-pipeline mới 0 câu (không bắt nhầm); 6 chặn F13_leak là luật cũ bắt câu định hướng "This guide follows days …" (r3 cũng 7/12). AA-1169 giữ In Progress; đề xuất r5 (luật nhìn thấy động vật, địa lý keyword, giữ giới từ vị trí).
- **Giá tham chiếu:** CIS #1769, 37 nút Accept / 50 dòng (trước 0/50) ([refprice-accept](../audits/2026-12-01-S300-session/refprice-accept/README.md)).
- **Chi phí (OC-032/031/030/003):** T11 acc2 269,88 USD ước tính (CIS lưu trước khi chuyển, chặn ghi đè yếu), tổng hệ
  thống ~335 USD; Bedrock khớp ≤ 1 %; Anthropic / OpenAI chưa đối chiếu (thiếu khoá admin).
- **OC-025 "sau":** [oc025-after/](../audits/2026-12-01-S300-session/oc025-after/) — gateway, failure domains, probe giống
  "trước" (acc1 / acc2 / anthropic / openai ok, acc3 access_denied như đã biết).
- **AA-1183:** 186 test OK, register 216 dòng 0 lỗi, run tuần 2 đỏ (2 token máy agent) ([lfix](../audits/2026-12-01-S300-session/lfix/README.md)).
- **AA-1154:** "I ran this" trên 1 thẻ observe (kết quả `unclear` theo thiết kế, thẻ không có measure).
- **Rate sheet 500 (Sentry):** Booking #361, guard test server/client hook ([lsentry](../audits/2026-12-01-S300-session/lsentry/README.md)).
- **Chia sẻ cho chủ DN:** [thu-share/](../audits/2026-12-01-S300-session/thu-share/README.md) — chủ DN đã đăng nhập CIS +
  Booking từ 26/11, dấu chủ DN bật, chưa TOTP; 22 mục: Done 1, một phần 4, phía mình 2, chờ chị 15; trang quyết định v3,
  sheet G/H sửa khớp. File nhập giá: [price-intake/](../audits/2026-12-01-S300-session/price-intake/README.md).
- Snapshot cuối: **xem mục "Snapshot cuối phiên"**.

## Quyết định của Nghiệp

- 06:40: làm cả 10 việc + AA-921; việc chờ tech lead thì agent tìm cách tự làm.
- ~06:55: tạo issue cho phần còn lại của trang giám sát (AA-1198) và làm luôn trong ngày.
- ~08:50: tạo AA-1199 / AA-1200 / AA-1201, làm 1199 + 1200 hôm nay; AA-1169 chọn (b) rồi đo lại (r3 → r4); alarm RDS
  FreeableMemory (~0,10 USD/tháng): có; retention `tenant_api_usage`: DRY RUN rồi bật live.
- AA-1189: tech lead làm người duyệt thứ hai (v1 giá tay, rule deny Thái Lan, rule khôi phục, rút v1).
- Tối: đưa acc2 vào org công ty sớm một ngày qua invite/accept; budget acc2 350 USD, org 450 USD; bật RCP + tag policy.
- Tạo **mọi dòng audit** thành issue Linear dưới epic (12 epic + 141 issue).
- Jira: đóng / gộp / comment theo plan rev 2 và tạo **1 ticket mới PR-32**.

## Jira

Đã đăng sau khi Nghiệp duyệt (~21:30 ICT, đứng tên Nghiệp qua REST + token): đóng 11 (PR-1, PR-7, PR-10, PR-15,
PR-16, PR-21, PR-28, PR-29, PR-30, KAN-20, KAN-90), gộp 3 (PR-11 → PR-24, PR-12 → PR-25, PR-19 → PR-26), comment epic
PR-22…PR-27 + PR-31 (kèm file nhập giá xlsx), ticket mới **PR-32** "Duyệt các quyết định trên trang tổng hợp" (con PR-20),
PR-20 ghi chú dọn + link trang quyết định. PR đang mở 26 → 15. Chi tiết: [jira-posted.md](../audits/2026-12-01-S300-session/jira-posted.md).

## Snapshot cuối phiên

Chi tiết: [state-snapshot.md](../audits/2026-12-01-S300-session/state-snapshot.md) (13:58Z / 20:58 ICT, đọc trực tiếp).

- STS acc2 còn hạn (`nghiep-admin-12h`). ECS **8/8** running = desired (gồm TripPlanner web rev 40, image 4a7bd9cc), COMPLETED, revision mới nhất = đang chạy:
  CIS api 1338 / worker 907 `dev-db1bc1c4` (cùng SHA), admin 137 `dev-7a3efa24`; Booking api 191 `0d0582b2` / admin
  92 `fdf4fcdb`; CRM api 241 `55eff7f8` / web 218 `e6840358`.
- Health 200: CIS (git `db1bc1c4`, ready **513**), Booking (`0d0582b2`, **bk-079**), CRM api (`55eff7f8`, **crm-092**),
  portal `/healthz` (`e6840358`), TripPlanner `/api/health` (`4a7bd9cc`). RDS available. Lambda browse / assembly / jobs
  Active, cùng CodeSha256. Bedrock acc2 6/6 model AVAILABLE + AUTHORIZED.
- Bảng job: snapshot không đọc; job eval r4 `c429d1fd` (CIS) xếp 20:58 ICT, xong 21:59 ICT; sau đó rảnh. Không wave.
- Head: root `521d43e5`, CIS `db1bc1c4`, Booking `f601a55b`, Partner `e6840358`, TripPlanner `4a7bd9cc`, Infra `c55c5940`.
- PR còn mở: CIS #1756 release 0.24.0, #1709/#1710 nháp, #1467 bot; Partner #430 release 0.17.0; TripPlanner #319
  release 0.20.0; Infra #1092/#1093 dependabot (hoãn ≥ 03/12), #935 (chờ TOTP chủ DN); root #1098 (tài liệu infra sinh
  lại), #1093 (db-schema-reference) + PR chốt phiên này. Booking: không.
- Cố ý BẬT: retention 4 kind chạy live theo lịch; `cis.seo.research_auto_enabled` (cap 5 USD/tháng); refresh Cost
  Explorer hằng ngày; RCP TLS + tag policy report-only; luật T9 mới của CIS 512 ở shadow, kiểm pipeline word (CIS 513)
  mặc định bật; job eval r4.

## Còn lại

- **AA-1169:** r4 chưa đạt mục hứa hẹn (1/12) → r5 với 3 thay đổi \$0 trong mục r4 của `aa1169-panel/README.md` (luật nhìn thấy động vật, địa lý keyword, giới từ vị trí + câu định hướng theo ngày), đo lại 12 mẫu, panel đọc; tech lead quyết đóng.
- **OC-101 (02/12):** acc2 xem Cost Explorer (CLI + SSO AA-Admin; còn Access denied → bật "Linked account access" ở acc4
  qua phiên console federation). **OC-100 (từ 04/12):** tính năng nhập hoá đơn reseller một tháng → nhập hoá đơn, so
  269,88, chốt tháng 11 mọi tài khoản, xuất statement. **OC-062 (03/12):** đọc ZAP.
- **Từ 03/12 (org-move):** xem pro forma billing, anomaly monitor cũ dừng, gỡ quyền reseller sau R3, apply 4 sau một
  tuần yên, OC-102 gỡ trail riêng acc2 từ 08/12; tech lead đăng nhập portal AA-Admin vào acc2 một lần (6.6).
- **Trang quyết định (PR-32):** câu trả lời của chủ DN về → ghi sheet + việc theo sau.
- **Linear S300:** bắt đầu từ epic E3 "UI trust fixes" (AA-1203, Now); 17 issue cần tech lead quyết (ghi trong plan).
- **AA-1181:** "Run checks" với chữ "a" (trả phí ~0,002 USD); F2 purge TripPlanner khi publish facts draft; O-1 tên
  tác giả `admin:<uuid>`. **AA-1189:** proof 2 chỉ chủ DN; bảng "Tour left out" live cần một rule deny.
  **AA-1183:** tech lead xoá key App cũ, 2 token local. **AA-1004:** việc sau chuyển org. **AA-921:** phần LLM còn lại.
- **Booking giá:** issue follow-up công cụ giá (file nhập giá → bản giá báo được).
- **AA-1184:** import `.ics` vào Google Calendar (connector chưa đăng nhập, để tech lead).
- **AA-1200 follow-up:** độ phủ embedding place Việt Nam trên Dev.
- Lượt OC-002 tuần sau: release CIS 0.24.0, Partner 0.17.0, TripPlanner 0.20.0 + Infra #1092/#1093.

## Lưu ý kỹ thuật cho phiên sau

- **OOM ~20:15:** 3 workflow nặng + Playwright cùng lúc làm WSL hết RAM → giữ ≤ 1 workflow nặng + ≤ 3 agent, `free -h`
  trước mỗi lần chạy.
- `ship_wave` giờ chờ run deploy (root #1100): deploy fail → exit 6, không còn báo "live" chỉ vì commit health.
- Token Mapbox công khai giới hạn theo URL: cần Referer có origin; trang `/preview/*` để `no-referrer` thì ảnh bản đồ
  phải `referrerPolicy="strict-origin"`. Kiểm UI trang có bản đồ: cuộn tới bản đồ, `naturalWidth > 0` trước khi chụp.
- EXIF Artist / Copyright Pillow đọc Latin-1 → UTF-8 thành mojibake ("Â©"); sửa bằng encode latin-1 / decode utf-8.
- Guard golden-set chỉ lấy mẫu vài vân tay mỗi đoạn: test dựng từ bài thật phải viết chữ tự đặt từ đầu; đường file nằm
  trong annotation của check run.
- Script prereg eval mới phải tải R1 report (`--r1-report`, `--two-step-report`) như mẫu S292, nếu không "power not checked".
- Jira REST search đã chuyển sang `/rest/api/3/search/jql`.
- Bài học S300 thêm vào `skill/aa-lessons/lessons.md` (6 dòng).
