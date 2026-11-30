# S299 — Lịch sử chi phí acc2, hoá đơn AWS hằng tháng (AA-1197), kiểm soát giá theo đại lý, Content workspace

**Tác nhân:** Claude Code (VSCode/WSL, Ultracode). **Thời gian:** 30/11 ~06:30 → ~20:00 +07 (tech lead: làm tới 20:00; giữa phiên đổi tài khoản Claude, "reset nên cứ làm bình thường").
**Snapshot cuối phiên:** [state-snapshot.md](../audits/2026-11-30-S299-session/state-snapshot.md) · **Jira:** [jira-drafts.md](../audits/2026-11-30-S299-session/jira-drafts.md) · **Lịch sử chi phí acc2:** [2026-11-30-S299-acc2-cost-history/](../audits/2026-11-30-S299-acc2-cost-history/README.md) · **Kiểm UI:** [ui/README.md](../audits/2026-11-30-S299-session/ui/README.md) · **C4.3 W49:** [c43-w49/README.md](../audits/2026-11-30-S299-session/c43-w49/README.md)

## Trạng thái

- Mở phiên: STS acc2, ECS 7/7 COMPLETED khớp S298, CIS ready 500, Booking bk-077; `shared.job` / `booking.job` /
  `crm.job` = 0. Việc đầu tiên theo quyết định S298: kéo lịch sử Cost Explorer acc2 (OC-023).
- **Đóng:** AA-1195 (Done — nguồn traffic liên AZ tháng 10 đã tìm ra và đã hết từ 01/11).
- **Mới:** AA-1197 (hoá đơn AWS hằng tháng mọi tài khoản, tạo 30/11 theo yêu cầu tech lead, làm ngay trong ngày).
- **In Progress:**
  - AA-1197: lát 1 (bảng bill + job + tab Monthly bills + CSV, CIS 502, backfill T7–T11 cho 4 tài khoản), lát 2 (role
    chỉ-đọc chi phí trên acc1 + acc4), lát 3 (PDF từng tài khoản + bảng chi phí tháng toàn hệ thống gồm LLM, CIS 503),
    ngân sách / credit / ngưỡng (CIS 506, 507) đều live. Còn: tech lead **Close month tháng 10** để thử niêm phong PDF.
  - AA-1181: **lát a–g đều live** — (g) prefill NCC từ Booking + (c) place picker (CIS 501), (e) khung "Who this change
    reaches", (f) ảnh từ thư viện (CIS 505), (d) bản nháp facts cho tour tay đã công bố, (b) link preview TripPlanner (CIS
    #1753 `4a7cdc82`, CIS 508 + TripPlanner #314 `3cb99ccc`, contract `catalog.tour.preview.v1`). Còn: bằng chứng live của
    (d) cần một tour tay đã công bố trên Dev; (f) thư viện ảnh chưa có credit.
  - AA-1189: **D1, D2, D3, D4, D6 live** — D1 (AA prices trong gói Content), D3+D4 (giá tay = giá đại lý provisional, owner
    tự duyệt có cờ, bk-078), D6 (CRM đóng khi gói hết hạn quá ân hạn, crm-091/092), D2 assortment (root #1085 `7efe2789`,
    CIS #1752 `2358b708`, Infra #1091 `b8061490`, Booking #356 `81af5f47` bk-079 + #357 `47b3e542`, Partner #424
    `f24c0ce0` kèm sửa test quét). Done-when còn phải chứng minh live: báo giá tour giá tay ghim phiên bản và một lần owner
    tự duyệt (Dev chưa có dữ liệu); D2 thử chặn một nước với đại lý thử.
- **Ops (lịch `docs/ops/calendar.yaml`):** OC-001 (C4.3 W49), OC-002 (release tuần 4 app), OC-023, OC-071 (chuỗi bk-076
  xong S298), OC-072 (savepoint 0/phút), OC-082 (/admin → My work) xong; OC-025 xong phần "trước"; thêm OC-032 (01/12)
  và OC-033 (02/12) làm mới bill.

## Thay đổi Codebase

| Repo | PR | Nội dung |
|---|---|---|
| AA-Ecosys (root) | #1079 / #1080 / #1081 / #1082 / #1083 / #1084 / #1085 | Sửa test hook PII (bảng Booking còn tồn tại sau bk-076); ADR 0001a Note S299 + ghi chú ADR 0018 (role chỉ-đọc chi phí); dòng retention + ownership cho bảng bill (CIS 502), bảng niêm phong PDF (CIS 503), `acp_shared.ops_sample` (CIS 504), `ops_event` / `ops_external_check` (CIS 507); assortment theo đại lý: sửa ADR 0019 b15, `booking.b2b.v1` 1.13, `booking.assortment.v1`, catalogue |
| AA-CIS-App | #1638 / #1645 / #1736 / #1737 / #1739 / #1740 / #1742 / #1743 / #1744 / #1745 / #1746 / #1748 / #1749 / #1750 / #1751 / #1752 / #1753 (#1747 đóng, thay bằng #1748) | Dependabot; release 0.22.0; `/admin` → My work (OC-082); AA-1181 (g)+(c) CIS 501; AA-1197 lát 1 CIS 502 (#1739 migration, #1740 code); AA-1181 (e) impact box; AA-1197 lát 3 PDF + statement CIS 503 (#1743/#1744); Jev spend index + `retention_ops_sample` CIS 504; độ phủ bill trong statement + header PDF (#1746); AA-1181 (f) ảnh CIS 505; budget / credit AWS trong Platform settings CIS 506; retention `ops_event` / `ops_external_check` + ngưỡng phủ statement CIS 507; AA-1181 (d) facts draft tour live; AA-1189 D2 reader phía CIS; AA-1181 (b) link preview TripPlanner ký ngắn hạn `GET /content/tour-previews/{token}` + TTL setting CIS 508 |
| AA-Booking | #302 / #352 / #353 / #355 / #356 / #357 | Release 0.18.0; bk-078 + D3/D4 (giá tay = giá đại lý provisional, owner tự duyệt có cờ trong Audit log); sửa ngăn Versions bị sập khi mở phiên bản đã migrate + tiêu đề ngăn không còn khoá tour; bk-079 assortment; D2: luật assortment, maker-checker, chặn bán và panel Commercial |
| AA-Partner | #380 / #418 / #420 / #421 / #422 / #423 / #424 | Release 0.15.0; D1 AA prices trong Content studio; sửa bố cục bảng (cột Tour đủ rộng, không thanh cuộn ngang); D6 crm-091/092 (khoá CRM khi gói hết hạn quá ân hạn) + follow-up; D2: tìm tour trong CRM chỉ giữ tour thuộc assortment của đại lý (kèm sửa test quét margin) |
| AA-TripPlanner-Web | #295 / #312 / #314 | Release 0.18.0; đọc dữ liệu trang tour nhanh hơn (C4.3 W49 finding 2), Lambda deploy 04:04Z; trang preview tour tay trước khi công bố (`/preview/`, noindex, không cache) |
| AA-CIS-Infra | #1078 / #1079 / #1080 / #1081–#1090 / #1091 / #1094 / #1095 | Run-script đếm savepoint (OC-072); role chỉ-đọc chi phí trên acc1 và tài khoản quản lý; xoá 4 script DB một lần (C4.3 W49 xác nhận); bản copy migration CIS 501–508, bk-078, crm-091/092, bk-079; allowlist `cis_app` đọc `booking.v_tenant_assortment_v1` |

Release tuần (OC-002): CIS 0.22.0, Booking 0.18.0, TripPlanner 0.18.0, Partner 0.15.0. Booking #330 (dependabot) đã đóng
không merge. Root #1070 (db-schema-reference) và #1048 (tài liệu infra sinh lại) merge cuối phiên. Release PR và dependabot
mới sinh sau các merge hôm nay để lượt OC-002 tuần sau (danh sách ở snapshot).

## Thay đổi Hạ tầng

- **Terraform:** Infra #1079 (role chỉ-đọc chi phí) — áp tay trên acc1 (profile break-glass) và tài khoản quản lý (SSO
  aa-mgmt; biến thêm vào tfvars + secret `MGMT_TFVARS`), phần acc2 qua Terraform Apply run 46330413712. acc1 vẫn chỉ có
  role Bedrock + break-glass + role đọc chi phí (ADR 0001a Note S299).
- **DB Migrate apply (đều success):** CIS 501 (run 46332759066), 502 (46337436398), 503 (46351199431), 504
  (46356310218), 505 (46362848505), 506 (46365744182), 507 (46369181797), 508 (copy Infra #1095); bk-078 (46333878655),
  bk-079 (46395345449); crm-091 (46354685887), crm-092 (46357027041). `/health/ready`: CIS 508, Booking bk-079, CRM crm-092.
- **Run-script (chỉ đọc):** C4.3 probe run 46325290865; đếm savepoint run 46325299773.
- **Cost Explorer:** 36 request (~0,36 USD) cho báo cáo lịch sử acc2; job `aws_bill_refresh` backfill 8 request (~0,08
  USD), `kept_stored` rỗng.
- **Deploy cuối (snapshot):** CIS api :1330 / worker :899 / admin :128 `dev-4a7cdc82`; Booking api :190 / admin :84
  `47b3e542`; CRM api :239 / web :209 `f24c0ce0`; TripPlanner web :34 `3cb99ccc`; Lambda browse 04:04Z (#312).

## Bằng chứng verify

- **AA-1195:** báo cáo lịch sử chi phí mục 7 — ECS + EC2-Other `USW1-DataTransfer-Regional-Bytes` 913,7 GB / 9,14 USD
  tháng 10, trong đó 14–31/10 = 7,44 USD (41,3 GB/ngày, task Fargate gọi S3 qua NAT ở AZ khác); từ 01/11 3,9 GB/ngày
  (~0,04 USD/ngày) nhờ S3 gateway endpoint (Infra #579, apply 01/11 05:39 UTC). Đoạn tóm tắt thêm vào `docs/ops/finops.md`.
- **OC-023:** 18 view (tháng + ngày), 17 CSV + 2 pivot, không account ID; panel 6 analyst + 6 verifier. Tổng: T7 105,68,
  T8 140,22, T9 134,96, T10 213,87, T11 tới 29/11 259,82 USD (ước tính); nền 9,19 USD/ngày; AWS dự báo T12 328,13 USD
  (cao hơn nhịp thật ~43 USD, chưa rõ lý do).
- **AA-1197:** backfill [aa1197/backfill-2026-11-30.txt](../audits/2026-11-30-S299-session/aa1197/backfill-2026-11-30.txt)
  (20 bill, infra T10 final 213,87); assume + Cost Explorer + invoicing OK trên LLM serving và management
  ([verify-roles](../audits/2026-11-30-S299-session/aa1197/verify-roles-2026-11-30.txt)). UI ([ui/README.md](../audits/2026-11-30-S299-session/ui/README.md)):
  Monthly bills 20 bill, drawer $213.87, CSV 45 dòng; statement tháng 10 sau #1746: AWS 214,91 + sổ hệ thống 287,27
  (gồm 248,14 Bedrock trên tài khoản LLM fallback không nằm trong bill AWS của nó) = **502,18 USD**; PDF bill có
  `X-Pdf-Seal: not_closed`; settings budget/credit + forecast đạt. Chưa thử: Close month + niêm phong.
- **AA-1181:** place picker, prefill NCC, typed place có cảnh báo, impact box, thư viện ảnh (24 ảnh) đạt; (d) không kiểm
  được trên UI vì Dev không có tour tay đã công bố (API trả `facts_draft`). (b) cổng live: token giả → CIS 404,
  TripPlanner 404 kèm `x-robots-tag: noindex, nofollow, noarchive`, `cache-control: private, no-store`,
  `referrer-policy: no-referrer`; `robots.txt` có `Disallow: /preview/`. Chưa thử với tour thật đã có ảnh.
- **AA-1189:** AA prices trong studio 14/14 dòng, lọc nước, CSV 7 dòng, bản in; curl không đăng nhập 401; tab
  "Business-owner self-approvals" trong Audit log; ngăn Versions hết sập (F1 → #355); CRM plan lapse: 2 agency thử không bị
  khoá (5/5 trang). Tự duyệt / cột margin / "From the price list" không kiểm được vì Dev thiếu dữ liệu (ghi trong ui/README).
  D2: bk-079 áp (Booking ready bk-079), Booking + CRM deploy COMPLETED; chưa thử chặn một nước với đại lý thử.
- **OC-001 C4.3 W49:** [c43-w49/README.md](../audits/2026-11-30-S299-session/c43-w49/README.md) — đọc tenant CIS đạt lại
  mục tiêu (mean 1,9 ms); TripPlanner browse p95 ~942 ms > 300 ms → TP #312; `dealloc` ~9/giờ (W48 ~94/giờ).
- **OC-072:** [savepoint-counts-2026-11-30.txt](../audits/2026-11-30-S299-session/c43-w49/savepoint-counts-2026-11-30.txt) —
  `new_asyncpg_per_min = 0.0` cho mọi role.
- **OC-025 "trước":** [oc025-before/](../audits/2026-11-30-S299-session/oc025-before/) — gateway status, failure domains,
  probe từng kết nối (acc1, acc2, anthropic-direct trả lời; acc3 access_denied như đã biết).
- **OC-082:** `/admin` khi đã đăng nhập vào `/admin/my-work` (4 biến thể), chưa đăng nhập 307 → `/login`.
- Snapshot cuối (ECS revision / SHA, health, Vercel, bảng job, PR mở): **xem mục "Snapshot cuối phiên"**.

## Quyết định của Nghiệp

- S299 làm Cost Explorer đầu tiên (chốt từ S298).
- Trang bill cho **mọi tài khoản AWS** trong admin, xuất **đúng bill AWS**; PDF từng tài khoản + bảng chi phí tháng toàn
  hệ thống gồm cả LLM.
- Tạo AA-1197 và làm lát 1 ngay trong phiên.
- acc1: thêm role **chỉ-đọc** chi phí (sửa ADR 0001a); acc4: role chỉ-đọc Cost Explorer. acc4 đã đăng nhập SSO; acc1 dùng
  profile break-glass (SSO tuỳ chọn).
- Chi phí LLM vendor tính theo **số liệu dùng của chính hệ thống** (sổ ghi).
- Làm tới 20:00; Jira PR-20 kỳ 7 soạn lúc chốt phiên.
- Sau khi đổi tài khoản Claude: "reset nên cứ làm bình thường".
- Ghi nhận số dư Jev ~11 USD (chủ doanh nghiệp báo).
- Kế hoạch 01/12 – 02/12: xem "Còn lại".

## Jira

Đã đăng sau khi Nghiệp duyệt: PR-20 kỳ 7, comment 10721 (https://adventure-asia.atlassian.net/browse/PR-20?focusedCommentId=10721), 30/11 18:38 ICT. Bản nháp (24–30/11): [jira-drafts.md](../audits/2026-11-30-S299-session/jira-drafts.md).

## Snapshot cuối phiên

Chi tiết: [state-snapshot.md](../audits/2026-11-30-S299-session/state-snapshot.md) (~10:50Z / 17:50 ICT, đọc trực tiếp).

- STS acc2 còn hạn. ECS **8/8** running = desired, rollout COMPLETED, revision mới nhất = đang chạy: CIS api 1330 /
  worker 899 / admin 128 `dev-4a7cdc82` (api và worker cùng SHA); Booking api 190 / admin 84 `47b3e542`; CRM api 239 /
  web 209 `f24c0ce0`; TripPlanner web 34 `3cb99ccc`.
- Ready: CIS 508, Booking bk-079, CRM crm-092; health 200 cho CIS admin, Booking admin, portal, TripPlanner, `partners.`.
- Bảng job: `shared.job` 0, `booking.job` 0, `crm.job` 2 job định kỳ (`crm_booking_sync`, `crm_heartbeat`); không wave.
- PR còn mở: release + dependabot mới sinh sau merge hôm nay (CIS #1738/#1741, Booking #354/#358, TripPlanner #313,
  Partner #419, Infra #1092/#1093), nháp CIS #1709/#1710, bot CIS #1467, Infra #935 (chờ TOTP chủ DN); root chỉ còn PR
  chốt phiên này.
- Cố ý BẬT: 3 kind retention ops chạy DRY RUN theo lịch (chạy thật chờ duyệt DM-7.5); `aws_bill_refresh` hằng ngày cho 4
  tài khoản, chặn ghi đè tháng đã lưu bằng câu trả lời yếu (ngưỡng 0,5).

## Còn lại

- **Tech lead:** duyệt nháp Jira PR-20 kỳ 7; Close month tháng 10 trên Monthly bills (thử niêm phong, Done-when cuối
  AA-1197); duyệt lượt chạy thật đầu tiên (DM-7.5) của `retention_ops_sample`, `ops_event`, `ops_external_check` (đang dry
  run); 02/12 invite + accept đưa acc2 vào org công ty.
- **01/12:** OC-032 làm mới bill khi đủ 30/11 UTC + cập nhật báo cáo acc2 (29–30/11); OC-025 phần "sau"; OC-026 cap
  openai-direct 25 → 10 USD; OC-030 / OC-031; đóng băng backend từ tối 01/12.
- **02/12:** OC-033 làm mới bill tài khoản hạ tầng lần cuối trước accept (runbook bước 1.8), rồi checklist ngày chuyển
  (Infra `docs/runbooks/org-move-day-of-checklist.md`); ≥ 03/12 OC-027/028/029, kéo lại số chốt tháng 11.
- **AA-1189:** đã live D1–D4, D6; còn chứng minh live: báo giá tour giá tay ghim phiên bản, một lần owner tự duyệt (khi Dev
  có dữ liệu), D2 chặn một nước với đại lý thử.
- **AA-1181:** lát a–g live; còn bằng chứng live của (d) (cần tour tay đã công bố trên Dev), credit ảnh trong thư viện
  (f) đang trống, preview (b) với tour thật đã có ảnh. Contract `catalog.tour.preview.v1` ghi live trong
  `docs/contracts/README.md`; secret `tripplanner-revalidate-hmac` giờ ký cả link preview (secrets register ghi blast radius).
- Lượt OC-002 tuần sau: release CIS 0.23.0, Booking 0.19.0, TripPlanner 0.19.0, Partner 0.16.0 + dependabot mới.
- Từ báo cáo chi phí: tắt detailed metrics API Gateway stage CIS (~9,6 USD/tháng, PR Infra nhỏ); sửa vài ghi chú chi phí
  sai; sau pilot đưa backup RDS 14 ngày về mức cũ (tech lead quyết). Trong tháng 12 tự xem chi phí theo ngày vì Cost
  Anomaly Detection tạm ngưng khi Billing Transfer.
- Quan sát UI chưa sửa: O2 (không còn E2E viewer của studio), O7 (chữ "open again" trên `/plan-ended`), O8 (thư viện ảnh
  không gợi ý ảnh gần tour), O9 (chú thích bảng forecast vẫn ghi "AWS Budget").
- C4.3 tuần sau: kiểm lại TripPlanner browse p95 sau TP #312 (mục tiêu < 300 ms).

## Lưu ý kỹ thuật cho phiên sau

- Bài học S299 đã chuyển vào `skill/aa-lessons/lessons.md` (16 dòng: group-by CE, forecast cả tháng, backfill trước chuyển
  org, hook PII, stamp pre-push, i18n escape `\u0111\u0110`, router sample, tiêu đề PR, retention trước copy, hai lane cùng
  migration, migration seed setting, margin route Partner, `pages.ts` Partner, khoá PR của công cụ ship wave, ecsx timeout).
- Statement chi phí tháng: dòng Bedrock "đã nằm trong bill AWS" chỉ coi là phủ khi sổ ghi không vượt bill quá
  max(1 USD, 20 %) (`cis.spend.statement_cover_tolerance_*`); tháng 10 LLM fallback không phủ (đổi payer) → tính 248,14
  USD vào sổ hệ thống.
- Job `aws_bill_refresh`: close day = ngày 5 tháng sau, làm mới hằng ngày; tháng đã lưu không bị ghi đè bằng câu trả lời
  rỗng / 0 (`kept_stored`) — quan trọng cho 02/12.
- Link preview TripPlanner ký bằng sub-key của `aa-cis/<env>/tripplanner-revalidate-hmac`: xoay secret này làm mất hiệu lực cả link preview đang mở; ai giữ secret đọc được bản nháp tour tay chưa retire.
- `tools/uat/lib/signin.cjs`: `staffLogin` / `crmStaffLogin` chờ URL ở mức `commit` (UI check O3, root PR S299).
