---
id: OPS-08-s300-uiux-full-audit
title: Full UI/UX audit and upgrade roadmap for the AA apps (S300)
description: "Comprehensive S300 UI/UX audit for the tech lead: 234 page units in six surfaces scored with axe, role journeys, design-system maturity and target tokens, a phased upgrade roadmap (P0-P4) and 101 proposed issue rows (some are scope of existing Linear issues, see section 7)."
type: report
status: draft
owner: nghiep
audience: [cto, engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-advisory, OPS-08-s300-uiux-full-system-maturity, OPS-08-s300-uiux-full-system-inventory]
---

# Audit UI/UX toàn diện và lộ trình nâng cấp các app AA (S300, 01/12/2026)

> **Ảnh:** bộ ảnh đầy đủ của trang này (khoảng 49 MB) nằm trong kho media riêng của tài khoản hạ tầng Dev (bucket bronze, `archive/repo-media/AA-Ecosys/docs/audits/2026-12-01-S300-uiux-advisory/`, cùng đường dẫn như trong repo; cách lấy: `docs/ops/repo-media-archive.md`). Repo chỉ giữ các ảnh chính của trang tóm tắt.

Viết cho tech lead. Tác nhân: Claude Code (lane tư vấn chỉ đọc: không push, merge, deploy, ECS exec, không sửa code app,
không ghi dữ liệu Dev; mọi form ghi đều dừng ở bước confirm). Báo cáo này **tổng hợp** đợt audit đầy đủ (thư mục
`full/`) trên nền báo cáo lượt đầu [../README.md](../README.md). Phát hiện đã có ở lượt đầu chỉ nhắc lại khi có bằng
chứng mới; mục nào Linear đã nhận được gắn nhãn:

- **[AA-1199]** kit accessibility quick wins (Q3-Q8, Q11, Q14, Q15). Đã merge vào CIS (#1762, `origin/main`
  `da9e7b073`), **chưa tới Booking và Partner** (cả hai còn pin `fee08073` trong `kit.lock.json`;
  [system/maturity.md](system/maturity.md) đầu file).
- **[AA-1200]** tìm kiếm planner, mã issue trong Jobs, lỗi chữ (M12a, Q9, Q10).
- **[AA-1201]** token chữ/khoảng cách + lint + axe/Web Vitals trong CI (M1, M15).
- Mã `Qn`/`Mn`/`Ln` = mục của lượt đầu chưa có issue (xem [../README.md](../README.md) §5).

**Nguồn** (mọi nhận định dưới đây dẫn về các file này; đường dẫn tương đối từ thư mục `full/`):

| Loại | File | Nội dung |
|---|---|---|
| Inventory route | [inventory/cis-admin.md](inventory/cis-admin.md), [inventory/booking-admin.md](inventory/booking-admin.md), [inventory/crm-web.md](inventory/crm-web.md), [inventory/content-studio.md](inventory/content-studio.md), [inventory/public-sites.md](inventory/public-sites.md) | route, vai trò, cổng RBAC, chia batch |
| Ghi chú trang (29 batch) | [pages/](pages/) (`<app>--<batch>.md` + `.axe.json`) | điểm 10 tiêu chí, top issue, ý tưởng thiết kế lại, axe theo rule/impact |
| Hành trình vai trò | [journeys/tech-lead-ops.md](journeys/tech-lead-ops.md), [journeys/content-staff.md](journeys/content-staff.md), [journeys/booking-staff.md](journeys/booking-staff.md), [journeys/agency-owner-agent.md](journeys/agency-owner-agent.md), [journeys/traveller.md](journeys/traveller.md) | bước, click, thời gian, ma sát, best in class |
| Design system | [system/inventory.md](system/inventory.md), [system/maturity.md](system/maturity.md) | kit vs local, độ trưởng thành 14 chiều, token đích |
| Ảnh | [shots/](shots/) (759 WebP, đếm lại 01/12: CIS 182, Booking 181, CRM 193, studio 106, TripPlanner 77, site 20) | đã nén ≤ 300 KB |

Quy ước đường dẫn code như lượt đầu: CIS = `apps/AA-CIS-App/frontend/`, Booking = `apps/AA-Booking/frontend/`, CRM và
studio = `apps/AA-Partner/web/`, TripPlanner = `apps/AA-TripPlanner-Web/frontend/`, site = `apps/AA-Website/site/`.
Kit gốc (ADR 0016) = `apps/AA-CIS-App/frontend/app/_kit/core/`.

## 1. Tóm tắt điều hành

### 1.1 Hiện trạng

- **Đã kiểm 234 đơn vị trang** trên 6 bề mặt (CIS 63, Booking 47, CRM 64, Content studio 28, TripPlanner 25, trang
  thương mại 7), live trên Dev, 1440 và 390 px, light và dark, axe-core (WCAG 2.2 AA) mỗi lần chụp, cộng 5 hành trình
  vai trò. Lượt đầu chỉ có 56 trang và Booking chạy trên mock; đợt này Booking chạy live.
- **Nền móng vẫn tốt hơn mặt tiền.** Màu khoá bằng token + test tương phản + lint; bản chép kit giống hệt từng byte
  (50/50 file, [system/inventory.md](system/inventory.md) đầu file); không trang nào tràn ngang ở 390 px. Độ trưởng
  thành design system **2,6/5** (màu 4; chữ/khoảng cách, pattern, density, tài liệu, định dạng 2; data-viz 1,
  [system/maturity.md](system/maturity.md) §2).
- **Mặt tiền yếu ở cùng vài chỗ trên mọi app**, vì thiếu pattern trong kit chứ không phải vì từng trang làm ẩu:
  1. **Ghi mà không có lưới an toàn.** Bấm một lần là ghi thật: treo tenant ở CIS (`tenants/page.tsx:261-293`), phát
     hành số hoá đơn pháp lý ở Booking (`invoices/[ref]/page.tsx:86-90`), đổi tier đại lý ngoài maker-checker
     (`AgencyTiersView.tsx:236-241`), duyệt hoàn tiền ở CRM ([pages/crm-web--batch-4-money.md](pages/crm-web--batch-4-money.md) X-1),
     publish lên website đại lý ở studio ([pages/content-studio--batch-2-create-and-content.md](pages/content-studio--batch-2-create-and-content.md) B2-2).
     Phiên chỉ đọc vẫn thấy nút ghi trên mọi trang batch Tenants, ba trang Platform, Reports và Content workspace
     ([pages/cis-admin--2-tenants.md](pages/cis-admin--2-tenants.md) X-1,
     [pages/cis-admin--7-platform-people-operations-and-settings.md](pages/cis-admin--7-platform-people-operations-and-settings.md) P-1,
     [pages/cis-admin--3-aa-catalogue-pipeline-and-content-workspace.md](pages/cis-admin--3-aa-catalogue-pipeline-and-content-workspace.md) X-5).
  2. **Lỗi đọc trông như "không có gì".** Card biến mất hoặc ghi "all clear" khi API lỗi ở CRM Home, Grow, Settings,
     Travel ([pages/crm-web--batch-1-entry-home-and-help.md](pages/crm-web--batch-1-entry-home-and-help.md) X-1,
     [pages/crm-web--batch-3-clients-and-travel-operations.md](pages/crm-web--batch-3-clients-and-travel-operations.md) X-2,
     [pages/crm-web--batch-5-grow.md](pages/crm-web--batch-5-grow.md) X-1); CIS Places/Photos quay loader mãi
     ([pages/cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.md](pages/cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.md) X-3).
  3. **Luật đứng bị vi phạm ở nhiều nơi:** tiền ngoài USD (Booking calculator/tariff/proposals/agency billing, CIS
     Reference prices 29 currency, CRM Money/Settings), ngưỡng viết cứng trong code ở hầu hết các batch (CIS b1, b3, b5,
     b6, b7, b8; Booking B5; CRM b2, b3, b5, b6, b7, b8; studio B1), nhãn nội bộ `acc1/acc2/acc3`, UUID, mã issue và mã stage trên màn hình
     ([journeys/tech-lead-ops.md](journeys/tech-lead-ops.md) F12; [pages/cis-admin--8-platform-reference-and-developer.md](pages/cis-admin--8-platform-reference-and-developer.md) B8-1).
  4. **Trang đầu và trang bản ghi không nói việc cần làm.** Cùng một hàng đợi có 3-4 con số khác nhau
     (CIS My work 25 / nav 73 / Data coverage 80; "needs you" 1/6/5/7 trên bốn bề mặt,
     [journeys/tech-lead-ops.md](journeys/tech-lead-ops.md) F1); trang chuyến CRM 5.156 px với hai nút primary, một nút
     đi lùi ([pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md](pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md) §2).
  5. **Accessibility:** lỗi lặp do kit (nhãn nhóm nav 3,21:1, toggle 22 px, chữ vàng 2,3-2,5:1) chiếm phần lớn số nút
     axe; thêm 4 lỗi kit chưa có issue: loader DataTable `aria-label` không có role (323 nút), header cột hành động
     rỗng (129), `select-name` critical ở các hàng filter tự làm (103), nhãn không khớp tên (69)
     ([system/maturity.md](system/maturity.md) D7).

### 1.2 Điểm từng app (trung bình điểm trang, 1-5)

| App | Đơn vị trang | Lượt đầu | Đợt đầy đủ | Trang < 2,5 | Trang yếu nhất | axe nổi bật |
|---|---|---|---|---|---|---|
| CIS admin | 63 | 3,2 (12 trang) | **2,79** | 10 | `/admin/atom-curation` 1,8 | Roles 153 nút `aria-prohibited-attr`; Upload 25 (`select-name` critical) |
| Booking staff admin | 47 | 3,1 (mock) | **3,02** | 1 | `/suppliers/rate-sheets/[id]` 1,3 (HTTP 500) | shell 7-8 nút mọi trang; Commercial drawer 17 (critical) |
| CRM web (agency + staff console) | 64 | 2,9 (cùng studio) | **2,80** | 11 | `/settings/data` 1,9 | shell 4-6; `select-name` critical ở Saved replies, Data |
| Content studio | 28 | 2,9 (cùng CRM) | **2,91** | 4 | `/portal/create/write`, `/portal/content/publish` 2,2 | shell 6-7 mọi trang |
| TripPlanner (AA demo + agency) | 25 | 3,5 | **3,25** | 2 | `/plan?country=…&days=…` 2,3 | `target-size` serious trên planner; `definition-list` ở tour agency |
| Trang thương mại | 7 | 4,1 | **3,79** | 0 | Pricing 2,9 | 1 nút contrast |

Điểm đợt đầy đủ thấp hơn lượt đầu vì đợt này mở cả trang con, trạng thái lỗi/rỗng, vai trò khác và trang ít người qua;
không phải vì giao diện xấu đi. Thang điểm và 10 tiêu chí giữ như lượt đầu (H thứ bậc, D mật độ, IA, F form, T bảng,
S trạng thái, A accessibility, R responsive, C câu chữ, K nhất quán kit).

### 1.3 Năm quyết định lớn cần tech lead chốt

| # | Quyết định | Vì sao | Hệ quả |
|---|---|---|---|
| D1 | **Kit pattern trước, làm lại trang sau** (P2 trước P3), và một **SLA sync kit** (bản chép theo canonical trong 2 ngày làm việc) | 20 pattern còn thiếu được ghi chú trang đòi ≥ 60 lần; AA-1199 nằm ở CIS mà Booking/Partner chưa có ([system/maturity.md](system/maturity.md) §4, D6) | Làm lại trang theo app sẽ nhanh và đồng nhất; không có biến thể riêng từng trang (ADR 0016) |
| D2 | **Lớp "ghi an toàn" một lần cho cả hệ:** `canWrite` có cờ read-only + `RoleGate`, `ConfirmModal` nêu tên đối tượng, `undoableToast`, `ProposeDrawer` cho maker-checker | Một-click-ghi ở cả 4 app; 5 kiểu maker-checker trong Booking pricing, 5 kiểu "owner only" trong CRM ([pages/booking-admin--b5-pricing.md](pages/booking-admin--b5-pricing.md) P1; [pages/crm-web--batch-7-settings-commercial-data-and-ai.md](pages/crm-web--batch-7-settings-commercial-data-and-ai.md) X-2) | Lint cấm `window.confirm`; mọi hành động không đảo ngược có confirm, còn lại có Undo |
| D3 | **Mọi giá trị chính sách đọc từ settings:** một `useEnabledCurrencies()`/`CurrencySelect` lấy từ setting AA-1191; mọi ngưỡng (SLA hàng đợi, giới hạn file, độ dài lý do tối thiểu, cap cảnh báo) vào registry settings | Luật USD-only và "ngưỡng sửa được trong admin" đang gãy ở cả 5 app có UI nghiệp vụ (§1.1 ý 3) | Một lint cấm mảng currency viết cứng; checklist PR có dòng "ngưỡng mới = setting" |
| D4 | **Hướng thị giác "mực trầm, giấy ấm, vàng là chữ ký":** role tier cho màu, thang chữ productive 12-28 px cho app nghiệp vụ, `data-density` là theme, tenant không theme mặc định slate | Vàng đang làm chữ, trạng thái và màu dữ liệu; warning trùng sắc thương hiệu; agency không theme mặc AA gold ([system/maturity.md](system/maturity.md) §6) | Token cụ thể ở §5.4; codemod theo vùng sau AA-1201 |
| D5 | **IA theo việc:** trang đầu mỗi app = `NeedsYouNow` từ **một nguồn open-items**; trang bản ghi = `RecordLayout`; app đại lý có **một cửa vào và một shell** | Số "cần tôi" lệch nhau; trang bản ghi một cột dài; đăng nhập đại lý 27 s qua hai lựa chọn app ([journeys/agency-owner-agent.md](journeys/agency-owner-agent.md) T1) | Cần thêm API nhỏ (open-items, member-created trip), còn lại là kit + trang |

## 2. Phạm vi và phương pháp

### 2.1 Phạm vi

| App | Host Dev | Route / đơn vị | Vai trò đã kiểm | Danh tính |
|---|---|---|---|---|
| CIS admin | `aa-cis.lumiguides.it.com` | 63 route trong 8 batch (64 file `page.tsx`, trừ `/kit-gallery`) ([inventory/cis-admin.md](inventory/cis-admin.md) "Batches") | admin cho mọi batch; 9 vai trò đọc từ `rbac.ts:22-28`; phiên read-only "view as" (AA-1157) cho phần vai trò | E2E A10b `e2e-cis-admin@`, chủ E2E A10h cho trang chỉ owner |
| Booking staff admin | `booking.lumiguides.it.com` | 47 route trong 6 batch (48 file, trừ kit-gallery) ([inventory/booking-admin.md](inventory/booking-admin.md) "Audit batches") | admin live; sales/contracting/finance từ ma trận RBAC trong code | `e2e-booking@` |
| CRM web | `portal.lumiguides.it.com` | 64 route trong 8 batch (59 file `(crm)`+`staff` + trang ngoài shell) ([inventory/crm-web.md](inventory/crm-web.md)) | owner, agent, assistant; staff `crm-ops`/`crm-support` | `tools/uat/lib/crm-signin.cjs`, `crm-staff` |
| Content studio | `portal.lumiguides.it.com/portal` | 28 file trang trong 4 batch ([inventory/content-studio.md](inventory/content-studio.md)) | owner, editor; viewer **mô phỏng** (rewrite `/api/tenant/me` trong browser) | `studio`, `studio-audit`, `studio-rehearsal` |
| TripPlanner | `tripplanner.lumiguides.it.com` | 25 đơn vị (A catalog 8, B planner/share/legal 7, C site agency 10) ([inventory/public-sites.md](inventory/public-sites.md)) | khách ẩn danh AA demo + 2 tenant đại lý (`pilot-rehearsal-01`, `audit-atlas-hearth`) | không đăng nhập |
| Trang thương mại | `partners.lumiguides.it.com` | 7 đơn vị (6 section + 404) | khách tiềm năng ẩn danh | không đăng nhập |

### 2.2 Cách đo

- **Chụp:** Playwright từ `tools/uat` (headless Chromium), 1440×900 và 390×844, light và dark, trang đầy đủ + màn
  đầu; key shot nén WebP ≤ 300 KB dưới [shots/](shots/). E-mail và số điện thoại đã che.
- **axe-core** 4.11-4.14, tag `wcag2a wcag2aa wcag21a wcag21aa wcag22aa` (+ best-practice ở Booking), trên mọi lần
  chụp; kèm số đo tự viết: tiêu đề tab, số `h1`, chữ < 12 px, target < 24 px, ô ngày native, nút primary đặc, nút viết
  hoa, 10 Tab stop đầu, DOMContentLoaded và network idle. Kết quả từng batch nằm ở `pages/*.axe.json`.
- **Cột axe trong bảng §3** = số nút serious + critical lớn nhất trên một lần chụp của trang (đếm từ các file
  `.axe.json`; gồm cả nút của shell, ví dụ Booking luôn có 7 nút nhãn nhóm nav + 1 target). Nên đọc chênh lệch so với
  nền shell của app, không đọc số tuyệt đối.
- **Code:** mỗi batch export `origin/main` bằng `git archive` và dẫn `file:line`; các commit ghi ở đầu từng ghi chú
  trang. Code đổi trong lúc audit (CIS `23c73bc81` → `da9e7b073`, Partner `a42e67ce` → `55eff7f8`); dòng nào bị ảnh
  hưởng đã ghi chú tại chỗ.
- **Không ghi:** mọi request không phải GET bị chặn trong browser và ghi log (ví dụ CRM batch 2: 35 request chặn, tất
  cả là Sentry, [pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md](pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md)
  "How the evidence was taken"). Mã đăng nhập đọc bằng profile `aa365-admin`, không in ra.

### 2.3 Giới hạn

- **Không kiểm:** giao diện tiếng Việt (ghi ở "Not checked" của 17 ghi chú), trình đọc màn hình thật (chỉ axe + Tab
  stop đầu), luồng ghi đến cuối (tạo quote, booking, publish, lead form của agency), e-mail và PDF xuất ra, phiên
  support/break-glass thật trong staff console CRM, domain riêng của agency, mạng chậm (không throttle).
- **Vai trò:** viewer của studio là mô phỏng (Dev không có danh tính viewer); vai trò Booking ngoài admin và vai trò
  CIS ngoài admin chủ yếu đọc từ code + phiên view-as.
- **Hành trình chưa đi** (vai trò có trong inventory nhưng không có mục ở §4): CIS `finance`, `customer_success`/`support`
  (bàn tenant), `ai_ops`, `tenant_qa`, `viewer` ([inventory/cis-admin.md](inventory/cis-admin.md) "Roles"); Booking
  `sales`, `contracting`, `finance` đi bằng danh tính admin, không đăng nhập đúng vai trò ([journeys/booking-staff.md](journeys/booking-staff.md));
  CRM `assistant` ([journeys/agency-owner-agent.md](journeys/agency-owner-agent.md) "Not checked"), người được mời
  (`/join/invite` → `/join/accept`), staff console `crm-ops`/`crm-support` (ca hỗ trợ, release ops); studio editor/viewer
  viết và publish một piece; khách của **site agency** gửi lead form (đường doanh thu của agency,
  [inventory/public-sites.md](inventory/public-sites.md) "Writes to avoid"). Các hành trình này cần đi trước khi chốt
  mục tiêu P3 của app tương ứng.
- **Rate limit:** CRM trả HTTP 429 sau ~22 lượt tải/4 phút; các bản ghi đó bị bỏ và chụp lại với nhịp 8 s
  ([pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md](pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md)).
- **Số thời gian** đo từ WSL không throttle, Dev không cache CDN: dùng để so tương đối, không phải số field.
- Dữ liệu Dev có tour/agency tổng hợp mang mã issue ("SYNTHETIC S289 …"); các ghi chú tách rõ lỗi dữ liệu Dev với lỗi
  code.

## 3. Bản đồ toàn bộ trang

Mỗi trang một dòng. "axe" = nút serious + critical lớn nhất một lần chụp (§2.2). Chi tiết, ảnh và `file:line` đầy đủ
nằm ở ghi chú batch ghi đầu mỗi bảng; dòng nào trích code/ảnh cụ thể thì ghi kèm.

### 3.1 CIS admin (63 trang, trung bình 2,79)

Nền shell CIS: 9 nút (nhãn nhóm nav 3,21:1 [AA-1199 Q4], toggle nhóm 22,3 px `target-size`, nhãn không khớp tên
`label-content-name-mismatch`) ([pages/cis-admin--1-entry-and-home.md](pages/cis-admin--1-entry-and-home.md) K-1, K-2).

**Batch 1 Entry and Home** ([pages/cis-admin--1-entry-and-home.md](pages/cis-admin--1-entry-and-home.md))

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/login` | 3,0 | 3 | Tương phản 2,82:1 và chữ trắng trên vàng 2,49:1, thiếu `h1`, tab "AA-CIS" [AA-1199 Q6/Q14] (`shots/cis-admin/b1-login-1440-light.webp`); **deep link mất khi đăng nhập**: `proxy.ts:135,143` về `/login` trần, callback luôn về `/admin/dashboard` (`lib/cognitoRoutes.ts:87`) | Kit `AuthCard`: `h1`, nút primary kit (chữ mực trên vàng), mang `next` qua PKCE state tới callback |
| `/` | 2,0 | 0 | Admin vào `/` → Upload chứ không phải My work (`app/page.tsx:5`); khách ẩn danh hai bước chuyển hướng | Xoá `app/page.tsx`, `proxy.ts` xử lý `/` như `/admin` (một bước, theo landing của vai trò) |
| `/admin/my-work` | 3,4 | 16 | 1.306 px cuộn cho sáu con số (`shots/cis-admin/b1-my-work-1440-light-full.webp`); mọi số khác 0 đều tông warning (`my-work/page.tsx:146`); cùng hàng đợi 25 / 73 / 80; `KpiTile` in "4859" (`KpiTile.tsx:99-105`) | Một danh sách việc (DataTable): hàng đợi, nghĩa một dòng, số, tuổi cũ nhất, chip Overdue theo SLA từ Platform settings |
| `/admin/overview` | 2,6 | 21 | 4.665 chữ, 17 `h2`, cuộn 15.952 px (40.645 px ở 390); tiêu đề drill có mã issue (`tests/e2e/admin-evidence/incident-live.spec.ts:29`, `shots/cis-admin/b1-overview-1440-light-top.webp`) [mở rộng AA-1200] | Ba tab URL: Now (một màn), Trends, Reference; App health thành drawer; ẩn drill tổng hợp |
| `/admin/platform/apps` | 2,9 | 16 | Trùng phần Apps của Overview; nav "App health" nhưng `h1` "Apps"; bảng tràn card; host worker nội bộ hiện ra (`AppsBoard.tsx:333-336`) | Một DataTable mỗi app một dòng, drawer chi tiết dùng chung với Overview, rồi bỏ mục nav |
| `/admin/reports` | 3,1 | 16 | Phiên read-only thấy "Generate now" (`ReportsBoard.tsx:242`); drawer có PR-20, đường dẫn repo, nhãn acc2/acc3; `stripIssueIds` chỉ lọc AA-n (`lib/issueIds.ts:8-18`) [mở rộng AA-1200] | Master-detail theo họ báo cáo, chip Due/Overdue/Failed, Generate chỉ khi có quyền ghi và có confirm kỳ |
| `/admin/data-coverage` | 2,3 | 16 | ~150 dòng trong 9 bảng, 324 focusable; 4.446 phút so với mục tiêu ≤ 30 vẫn INFO (`api/services/data_coverage/registry.py:312-315`); limit viết cứng (`registry.py:314,362,631`) | "Gaps first": một DataTable có cột Stage, mặc định GAP+BACKLOG (34 dòng), cột "Next step" dẫn tới trang sửa, ngưỡng từ settings |

**Batch 2 Tenants** ([pages/cis-admin--2-tenants.md](pages/cis-admin--2-tenants.md); X-1 read-only thấy nút ghi, X-2
năm định dạng tiền, X-3 ba định dạng ngày, X-4 không có component notice)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/admin/tenants` | 2,4 | 10 | Bấm pill trạng thái là treo tenant, không confirm, không lý do; finance cũng có (`page.tsx:261-293`); Offboard được mời cả cho tenant AA nội bộ (`shots/cis-admin/b2-tenants-offboard-modal-1440-light.webp`); textarea lý do không nhãn (axe `label` critical) | Danh sách tài khoản: số trạng thái thành tab lọc, cột Usage vs quota, menu hàng (Suspend có confirm + lý do) |
| `/admin/tenants/[id]` | 2,6 | 23 | Loading/error là chữ 12 px không Retry (`TenantDetail.tsx:549-550`), tải lạnh 7,4 s; breadcrumb ghi "Directory"; dải 8 KPI chiếm màn đầu ở 390 | Kit `RecordLayout`: header + 5 tab (Content, Usage & money, Brand & markets, People, Audit), skeleton và ErrorState kit |
| `/admin/tenants/assignments` | 3,1 | 9 | Mọi dòng "No owner"/"Pool", chip không đếm (`Assignments.tsx:201-205`); gán từng tenant một; lỗi "HTTP 500" | Bảng phủ người phụ trách: dải "Without owner 19", picker trong dòng, gán hàng loạt |
| `/admin/tenants/agencies` | 2,7 | 9 | Không thứ tự mặc định, filter chỉ trên 50 dòng đã tải (`AgenciesConsole.tsx:188-204`); copy kỹ sư "(L1)", "$0.000"; `consoleUi.tsx` chép lại Field/Section | Danh sách gọn có link tenant CIS, tìm/sort phía server, tổng số |
| `/admin/tenants/data-erasure` | 2,4 | 11 | Form trên một log phẳng; subject là hash, actor "admin:s261-orchestrator" (`DataErasure.tsx:269-273`); runbook là đường dẫn repo; `window.confirm` (`TenantOffboarding.tsx:97`) | Danh sách ca xoá có stepper (Exit window → DRY RUN → Approve → Apply → Verify), offboarding là tab mặc định |
| `/admin/tenants/plans` | 2,8 | 9 | Catalogue bắt đầu ở y≈1.370 px dưới Commercial terms (`PlansCatalogue.tsx:104`); 5 ô tìm cho bảng 2-14 dòng [Q13]; ngày ISO (`CommercialTerms.tsx:35-37`) | Catalogue trước: card plan theo sản phẩm (giá qua kit `Money`), terms sang tab khác, key sau "Show keys" |
| `/admin/tenants/view-as` | 3,0 | 9 | Phiên partner đang mở không thấy ngoài trang này; hai banner view-as khác thiết kế (`_kit/StaffViewAsBanner.tsx:66-75` vs `ViewAsPartner.tsx:69-88`) | View-as thành chế độ của shell: một kit `ViewAsBar` trên mọi trang admin khi có phiên |

**Batch 3 AA Catalogue: pipeline và content workspace** ([pages/cis-admin--3-aa-catalogue-pipeline-and-content-workspace.md](pages/cis-admin--3-aa-catalogue-pipeline-and-content-workspace.md);
X-1 năm hàng filter tự làm, kit `FilterBar` không trang nào dùng; X-2 giới hạn viết cứng; X-3 `prompt()` lúc tải trang)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/admin/upload` | 2,4 | 25 | 50 MB, 50 tour, 1-500 viết cứng (`upload/page.tsx:1056,1014,1299`); 3 select không tên (critical); `confirm()/alert()` cho Trash (`:395-418`); Toast tự làm (`:319-333`) | "Import tours" chỉ để import: card mỗi file (parsed/landed/dropped/errors), "Recent imports" sắp xếp được, giới hạn từ Catalogue settings |
| `/admin/s1-rewrite` | 2,4 | 5 | Tab trình duyệt chạy batch trả tiền: hàng đợi client 3 worker (`s1-rewrite/page.tsx:455-468`), bỏ cuộc sau 5 phút (`:574`); "Select All (918)" không ước tính chi phí | Run composer chạy job phía server: thanh dính "N tours · ~$X · ~N min", concurrency/cap từ settings, đóng tab vẫn chạy |
| `/admin/review` | 2,8 | 8 | `prompt()` hỏi tên reviewer khi tải trang (`review/page.tsx:63-73`) dù đã có danh tính Cognito; hàng 125 px, 73 dòng ≈ 9.000 px; Approve từ dòng bỏ qua kiểm nguồn | Inbox hai pane: danh sách gọn + chi tiết có thanh quyết định cố định, phím J/K/A/R |
| `/admin/master-content` | 2,5 | 10 | Ở 390 không thấy tour nào trên màn đầu (`master-content/page.tsx:1190,1257`); 5 hành động mỗi dòng, Set inactive không confirm (`:1131-1143`); 3 nút export | "Master pool" + drawer, tab trạng thái, một menu Export, mọi thao tác retire qua `RetireTourDialog` có DRY RUN |
| `/admin/atom-curation` | 1,8 | 14 | 6.000-8.400 chữ mỗi section, 401 nút chữ < 12 px; nav trái thứ hai; số không định dạng "26046" (`:1212`); xoá atom lạc quan bỏ qua response (`:286-293`) | Tách làm và theo dõi: Atomize là hàng đợi Keep/Remove có undo; Segment/Score/Route thành tab URL chỉ đọc |
| `/admin/content-workspace` | 3,7 | 7 | Tìm không ra vẫn ghi "No hand-made tours yet" (`_kit/core/DataTable.tsx:587-588`, `shots/cis-admin/b3-16-content-workspace-empty-search-1440-light.webp`); `limit=200` không phân trang | Giữ bố cục; tab trạng thái (ẩn Deleted), phân trang server, trạng thái "no match" của kit |
| `/admin/content-workspace/new` | 3,3 | 7 | Khoảng "from-to" gãy hàng (`FactsForm.tsx:143,173-177`); select 200 supplier (`:95-98`) | Modal tạo ngắn (tên, nước, supplier qua kit Combobox) rồi vào editor; kit `RangeField` |
| `/admin/content-workspace/[tourId]` | 2,9 | 7 | Tour Deleted vẫn "100% complete … Publish" (`TourDraftEditor.tsx:264`); "Locked by admin:0059852b-…" (`:113`); lý do Unlock qua `prompt()` (`:285`); lỗi không Retry | Record layout có rail trạng thái, một primary theo trạng thái, banner khoá chung cho read-only/deleted |
| `/admin/content-workspace/supplier-links` | 2,9 | 7 | Không có trong sidebar dù phủ 917 tour; hai ô tìm (`supplier-links/page.tsx:101`, `DataTable.tsx:180`); độ dài lý do 3 viết cứng (`:221`) | Mục hàng đợi Catalogue "Supplier links · 917", nhóm theo text supplier, một lần chọn link cả nhóm có DRY RUN |

**Batch 4 AA Catalogue: assets, prices, SEO, settings** ([pages/cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.md](pages/cis-admin--4-aa-catalogue-assets-prices-seo-and-settings.md);
X-1 mã thô làm chữ, X-2 chọn tour bằng dán UUID, X-3 loader vô tận, X-4 tab không lên URL)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/admin/places` | 2,6 | 10 | Mã matcher làm chữ (`places/page.tsx:167,219`); lỗi coverage → loader vô tận (`:118,185`); báo cáo validity 29,6 s không tiến độ; Apply bằng `window.confirm` (`:277-293`) | Hàng đợi "map readiness": tiến độ gate, nhóm theo lý do có tiêu đề người đọc, xem trước fix trong panel bên có Undo |
| `/admin/places/cards` | 2,5 | 10 | 150 nút mỗi trang, không bulk (`cards/page.tsx:186-193`); "AUTO_CHECKED" (`cards/messages.ts:14`); Build cần dán UUID tour (`:213-214`) | Hàng đợi review có reading pane, thanh dính "Verify n / Reject n", picker tour |
| `/admin/photos` | 2,5 | 12 | `select-name` critical (`photos/page.tsx:294,441`); loader vô tận (`:188,283`); "Tours with photos 19%" chìm giữa 6 ô; Reject không confirm/undo (`:470`) | Phủ ảnh trước: câu trạng thái + thanh thiếu theo nước; tab Coverage/Unmatched/Library có Undo |
| `/admin/facts` | 3,5 | 10 | Ô ngày native cạnh "6 Sept 2026" (`FactsConsole.tsx:230,236`) [Q12]; nước là text tự do (`:224`); tên người và "AA-529" trên màn | Giữ layout (trang mẫu của batch); chip Kind có đếm, cột Valid-until, select nước |
| `/admin/reference-prices` | 2,9 | 10 | **USD-only gãy:** select 29 currency (`lib/referencePrices.ts:18-21`); 50 nút Save bật, 0 nút Accept; tràn 59 px ở 390 (`ReferencePricesConsole.tsx:366`) | Triage một quyết định mỗi dòng: mặc định "Suggested (539)", Accept primary, thanh "Accept 50", currency từ setting |
| `/admin/supply-content` | 3,1 | 10 | Ba tên cho một trang (`lib/adminIa.ts:100`, `supply-content/messages.ts:10-12`); chữ 10,5 px "cursor 69 / 69" (`SupplyContentList.tsx:236-243`) | Hàng đợi review catalogue Booking: chip đếm, mặc định "Draft to review", cột "facts changed since publish" |
| `/admin/supply-content/[id]` | 2,8 | 10 | Unified diff thô, key snake-case, UUID điểm đến (`SupplyContentDetail.tsx:383,428`); loading "…", lỗi không Retry (`:116-130`) | Hai cột: bản khách đọc + diff theo từ; facts Booking đã resolve tên; id sau "Show ids" |
| `/admin/aa-content` | 3,3 | 12 | `aria-required-children` critical: tablist chứa nút thường (`AaContentEditor.tsx:295`); tour là textarea UUID (`:345-351`); Field/InlineError chép lại kit (`:71-99`) | Trang nội dung `/admin/aa-content/<group>`: picker tour, cột EN/VI với kit Tabs, rail lịch sử có Restore |
| `/admin/seo-intelligence` | 3,5 | 10 | Tab Gaps render 17 DataTable theo nước (`seo-intelligence/page.tsx:197-215`); form chạy trả tiền nhận chợ bằng text tự do, không thấy cap còn lại (`ResearchTab.tsx:168-173`) | Dẫn bằng quyết định ("566 of 893 có keyword"), một bảng Gaps có filter, form có multi-select chợ và ước tính chi phí |
| `/admin/settings` | 2,8 | 11 | Cấu hình SEO lưu **ngoài** registry settings (không lý do/duyệt/lịch sử), JSON thô trong textarea không nhãn (`settings/page.tsx:159-170`, `shots/cis-admin/b4-settings-seo-1440-light.webp`); `outline:none` inline (`:244,263`) [AA-1199 Q5] | Hiện registry Platform settings lọc category "Catalogue" với luồng Change → reason → approval → history |

**Batch 5 Tenant content QA** ([pages/cis-admin--5-tenant-content-qa.md](pages/cis-admin--5-tenant-content-qa.md);
B1 ba bảng cùng một loại piece, B2 mã stage thô, B5 danh sách không giới hạn và trang 955 KB)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/admin/tenant-qa` | 2,7 | 10 | Chỉ redirect sang Content quality (`page.tsx:5-7`); không có tổng quan held/compliance/escalation | Inbox QA nhỏ: 4 `KpiTile` mở trang đã lọc + top 3 gate fail tuần này |
| `/admin/tenant-qa/quality` | 2,7 | 15 | Hàng 180-230 px, chỉ 2 piece trên màn đầu (`page.tsx:109-117,155`); tab ghi "Pieces (T9)"; `<pre>` không focus được (`PieceDrawer.tsx:84,114`) | Một workspace Pieces: saved-view chip, hàng một dòng, drawer có tab Text/Lineage/Gates/Publish; Gate stats thành pivot |
| `/admin/tenant-qa/trace` | 2,6 | 12 | Trùng bảng Quality; sort chỉ 50 dòng trên màn trong 469 (`page.tsx:65-70`); `window.confirm` (`:234`) | Bỏ bảng riêng: lineage và gate/retry thành tab trong drawer của Quality |
| `/admin/tenant-qa/review-log` | 2,1 | 11 | Filter tenant chỉ áp cho một section (`page.tsx:141,205` vs `265-268`); copy kỹ sư "T3 / A3 atomize" (`messages.ts:8-10`); 7 escalation PENDING không có hành động | "Escalations & gate trends": một filter bar URL cho cả trang, KPI, escalation nhóm theo check có link |
| `/admin/tenant-qa/slate` | 2,4 | 10 | 803 dòng không phân trang, 41.212 chữ, JSON 955 KB (`auditPanels.tsx:119-125`) | Phễu theo tenant: Proposed → Picked → Used, bảng phân trang server, mặc định Picked+Used |
| `/admin/tenant-qa/compliance` | 3,1 | 10 | Drawer flag đã giải không hiện ai/khi nào/vì sao (`page.tsx:39,48-49`); độ dài lý do 3 viết cứng (`:181`) | Hàng đợi hold có dòng thời gian quyết định; độ dài lý do từ Platform settings |

**Batch 6 AI & spend và Writing Lab** ([pages/cis-admin--6-ai-spend-and-writing-lab.md](pages/cis-admin--6-ai-spend-and-writing-lab.md);
X-1 tiền 2-6 chữ số thập phân, X-2 nhãn nội bộ, X-3 3-4 lớp chuyển tab)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/admin/ai-gateway` | 2,6 | 10 | Tổng quan không chỉ việc cần làm, 4.250 px (`shots/cis-admin/b6-01-ai-gateway-providers-1440-light.webp`); tab Guide là tài liệu kỹ thuật 18.235 px (`GuideTab.tsx:5`); stage `adhoc_aa1200` lộ mã issue [mở rộng AA-1200 Q9] | Dải trạng thái (provider, circuit, ngày vs cap, tháng vs budget) + "Needs a look"; gom còn 5 tab |
| `/admin/spend` | 2,2 | 10 | Filter Account là 9 nút trộn account id, vendor, "legacy" (`spend/page.tsx:852-878`); LLM cost bắt đầu ~1.000 px xuống (`:903-911`); `fmtUsd` cục bộ (`:188-191`) | "Tiền đi đâu tháng này": kit DateRange, tab ngay dưới header, FilterBar, một bảng Provider > Account > Tenant > Model |
| `/admin/usage` | 3,3 | 9 | Nhãn acc1/acc2/acc3 (`UsageExplorer.tsx:430-431`); ngưỡng lỗi 5 % viết cứng (`:303-304`); trạng thái "chưa setup" dò bằng chuỗi "372" (`:207`) | Giữ nền tốt (URL state, saved view server); KPI một đơn vị, ngưỡng từ settings, account id thật |
| `/admin/lab` | 2,8 | 9 | Mục "Stages" redirect sang A1 (`lab/page.tsx:7`); stage lạ báo "could not be loaded" (`WritingLabStage.tsx:115`) | Tổng quan Lab: 4 card stage theo thứ tự pipeline, trạng thái gate bằng câu ngắn, một hành động tiếp |
| `/admin/lab/[stage]` | 2,8 | 9 | Gate nêu vấn đề không nêu cách sửa (mã `golden_set`, `prompt_version_mismatch`); hai tab 4×7 bị cắt ở 390 | Checklist gate 3 bước với nút của bước đang fail |
| `/admin/lab/writing-memory` | 2,5 | 9 | 6 nút header ba kiểu, có cái chạy job trả tiền (`WritingMemory.tsx:544-557`); tenant hiện "TENANT 9149D3C6" (`:574-580`) | Hàng đợi trước, công cụ sau: một primary + menu "More actions" có lần chạy cuối, tên tenant |
| `/admin/lab/eval-runs` | 3,1 | 9 | Candidate xếp trên control cách ~2.000 px, token trích dẫn chèn giữa câu; tra cứu cần UUID | Workspace review ba cột cuộn liên kết (Source / Candidate / Control), j/k qua mẫu |
| `/admin/decisions` | 2,6 | 10 | Tự làm Kpi, fetch, lỗi, không EmptyState (`decisions/page.tsx:110-117,356-371`); tab không lên URL (`:332`); biểu đồ bỏ ngày trống (`:480`) | Trang provider Jev dưới AI & spend: FilterBar URL, KpiTile kit, biểu đồ ngày đủ ô |

**Batch 7 Platform: people, operations, settings** ([pages/cis-admin--7-platform-people-operations-and-settings.md](pages/cis-admin--7-platform-people-operations-and-settings.md);
P-1 read-only được mời ghi, P-2 cap viết cứng, P-3 bảng cuộn ngang ở 1440)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/admin/platform` | 2,8 | 13 | Gốc nhóm 14 mục chỉ redirect sang Staff (`platform/page.tsx:8`) | Hub Platform nhỏ: hàng "Needs attention" (alert, job fail 24 h, setting chờ duyệt) + 14 card |
| `/admin/platform/staff` | 2,7 | 13 | Bảng bắt đầu ở y=1.032 px dưới panel Directory health 12 dòng E2E (`DirectoryHealth.tsx:255-268`, `shots/cis-admin/b7-staff-1440-light-full.webp`); lỗi API hiện dưới màn (`StaffDirectory.tsx:237-285`) | Directory trước; Directory health thành callout chỉ mở khi drift; lỗi nằm ở chỗ bảng |
| `/admin/platform/staff/[id]` | 3,4 | 13 | 13 dòng ngang hàng; không link tới audit của tài khoản | Drawer ba khối Access / Sign-in / Record, link "See audit trail" |
| `/admin/platform/roles` | 2,5 | 153 | 144 `aria-prohibited-attr`: dấu tick là `<span aria-label>` không role, dấu trống `aria-hidden` → ma trận 45×9 rỗng với screen reader (`RolesMatrix.tsx:103-104`); quyền chỉ là mã | Card vai trò theo app + một ma trận nhóm theo khu vực, nhãn người đọc, header dính, ô accessible |
| `/admin/platform/audit` | 2,6 | 9 | 15 dòng mới nhất đều "staff.request" (`AuditLog.tsx:142-168`); filter tự làm, không lên URL (`:336-394`) | Event log: mặc định "Changes" với nhãn sự kiện, link đối tượng; kit FilterBar URL |
| `/admin/jobs` | 3,2 | 9 | Drawer in JSON thô, "by scheduler:aa-1140" [AA-1200 Q9]; lỗi tải là div tự làm (`jobs/page.tsx:331-335`); `window.confirm` (`:281`) | Drawer tóm tắt trước (kết quả, thời lượng vs kỳ vọng, chi phí), JSON gập; ErrorState + ConfirmModal |
| `/admin/platform/alerts` | 2,6 | 9 | Catalogue 26.784 px; alert đang firing không lên đầu, cột State bị cắt (`AlertsCatalogue.tsx:212`); cap viết cứng (`shared/alert_recipients.py:57-58`); read-only thấy Add/Send test (`admin_alert_recipients.py:92`) | View on-call: firing trước dạng card có runbook, KPI là chip lọc, catalogue 6 cột ~48 px/dòng |
| `/admin/platform/settings` | 3,3 | 9 | Dialog thay đổi tốt nhất batch nhưng read-only vẫn "Save and approve"; tab khu vực và tìm không lên URL (`SettingsTable.tsx:85-86`) | Khu vực là danh sách trái có đếm, `?app=&area=&q=&key=` để trang khác link thẳng tới một ngưỡng |
| `/admin/platform/compliance` | 3,0 | 9 | Mỗi framework 3 tỷ lệ + delta, 0,0 % strict cạnh 7,7 % weighted; empty dùng chữ lỗi làm tiêu đề (`CompliancePage.tsx:395`) | Một con số mỗi framework (Evidenced % strict), card xếp theo số gap |

**Batch 8 Platform: reference và developer** ([pages/cis-admin--8-platform-reference-and-developer.md](pages/cis-admin--8-platform-reference-and-developer.md);
B8-1 Docs hiện mã issue cho mọi vai trò, B8-2 trang tham chiếu tự làm phần nhỏ, B8-6 biểu đồ trang trí trong tab order)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/admin/platform/infra` | 2,8 | 9 | Hai giới hạn WAF "Not described yet" (`api/services/platform_infra.py:434`); 52 dòng trong 5 DataTable, 5.625 px | Một bảng giới hạn có chip nhóm, nguồn Terraform trong drawer, link tới lớp sửa được |
| `/admin/platform/delivery` | 2,8 | 46 | "Secret Scan 0 % (6)" tô đỏ, ngưỡng viết cứng (`lib/deliveryMetrics.ts:136-138`); workflow tên "PR #1179" (`tools/delivery/delivery_metrics.py:284`); 37 sparkline focus được trong `aria-hidden` (`DeliveryPage.tsx:73`) | Một bảng so sánh app × DORA với `n`, màu từ settings; trang app chia Flow/Deploys/CI có PageToc |
| `/admin/platform/catalogue` | 3,0 | 9 | Vai trò hiện mã thô (`ProductMap.tsx:240-241`); đồ thị chồng nhãn, node không bấm được | Mở bằng Features với chip gap; tên vai trò hiển thị; node bấm được để lọc |
| `/admin/platform/ui-kit` | 2,8 | 9 | Không có foundations (token, thang chữ, spacing); gallery coi "SAVE" viết hoa là chuẩn [AA-1199 Q11]; copy giàn giáo (`SettingsKitTab.messages.ts:15`) | Site design system nhỏ: Foundations từ `tokens.css`, mỗi mục có ví dụ, props, Do/Don't, a11y, "used on N pages" |
| `/admin/api-docs` | 2,6 | 9 | 75 nhóm đặt theo slug cho 709 endpoint; tóm tắt viết tắt nội bộ; endpoint đang mở không lên URL (`page.tsx:376-377`) | Tham chiếu API hai pane: domain có tên, chi tiết có capability RBAC, `?op=<operationId>` |
| `/admin/data-model` | 2,8 | 10 | "Neighbours only" AND với ô tìm → "2 of 585" (`page.tsx:557-567`); không có sơ đồ dù nav ghi ERD; 24.290 px ở 390 | List / bảng / đồ thị lân cận (kit MermaidDiagram), `?table=` |
| `/admin/docs` | 2,6 | 9 | Mã issue và mã phiên hiện cho cả 9 vai trò; `stripIssueIds` không dùng ở đây (`lib/issueIds.ts:20`); thân bài bắt đầu ở y≈800 vì cột TOC cần 898 px (`lib/docsReader.ts:483-489`) | Chế độ đọc kiểu docs site: rail Pages, chữ ~72ch, TOC dính bên phải ≥ 1280 px, gộp bản EN/VI trong tìm kiếm |

### 3.2 Booking staff admin (47 trang, trung bình 3,02)

Nền shell Booking: 7 nút nhãn nhóm nav 3,21:1 + 1 toggle < 24 px trên mọi trang [AA-1199 Q4]; AA-1199 chưa sync sang
Booking (pin `fee08073`). Đợt này chạy **live** (lượt đầu là mock); F1 Commercial panel đã sửa ở `5d995453`
([inventory/booking-admin.md](inventory/booking-admin.md) I1).

**B1 Shell, overview, personal, admin** ([pages/booking-admin--b1-shell-overview-personal-admin.md](pages/booking-admin--b1-shell-overview-personal-admin.md))

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/login` | 4,0 | 0 | Vẫn hứa "customers" sau khi bỏ B2C (`app/login/page.tsx:68`); nút chính là `<a>` tự style (`:84-89`) nên sửa kit không tới | Giữ card; kit Button asChild, phạm vi hôm nay trong dòng phụ, nút khắc phục trong banner lỗi |
| `/` Dashboard | 2,7 | 8 | "2 of 844 tours ready to buy" cạnh ô "Ready to sell 1" (`MyWorkBand.tsx:186-200`); chữ dính "27 open ·0 opened" (`page.tsx:430-431`); lưới 4 cột luôn mồ côi (`:136-171`); CLS 0,169 ([journeys/booking-staff.md](journeys/booking-staff.md) Performance) | Dải NeedsYouNow (trễ trước), một thanh price-setup một từ vựng, My queue và Pipeline hai cột |
| `/notifications` | 3,1 | 7 | Backend in UUID khi mất tên tour (`catalog/lifecycle.py:195-197`); giờ local ở header, UTC ở thân; 86 dòng chưa đọc đều tô vàng (`page.tsx:168-171`) | Inbox: facet loại có đếm, dòng theo ngày, chưa đọc = đậm + chấm |
| `/settings` | 3,3 | 13 | axe **critical** `aria-allowed-attr`: `<span aria-readonly>` (`settings/page.tsx:122-127`); 7 loại tắt được nhưng ~20 loại luôn bật không giải thích (`service.py:25-39`) | Kit `SettingsSection` + `ReadOnlyValue` dạng `<dl>`; tab Notifications chia "You choose" / "Always on" |
| `/staff` | 3,1 | 8 | Filter vai trò không có vai trò custom (`staff/page.tsx:126`); 4 nút icon mỗi dòng, Change role tắt trên cả 11 dòng (`:61-98`); 5.655 px ở 390 | Bảng gọn (người + e-mail, pill vai trò kể cả custom, một RowMenu); chip lọc có đếm |
| `/staff/[cisUserId]` | 3,5 | 8 | Vai trò, trạng thái, ngày tạo lặp 2-3 lần (`page.tsx:96-108,160-171`); "staff.provisioned" thô (`:256`); Deactivate đỏ là control đầu tiên trên điện thoại | Kit `RecordLayout`: header, một dải dữ kiện, tab Assigned cases / Activity, hành động nguy hiểm trong More |
| `/roles` | 2,9 | 8 | Quyền là danh sách key API cắt cụt, đầy đủ chỉ trong tooltip (`RolesView.tsx:204-211`); owner phải gõ mã `custom_` (`:327-357`) | Ma trận khả năng theo khu vực, cột = vai trò built-in + custom, sửa tại chỗ; nhãn trong file message để CIS dùng lại |
| `/audit-log` | 3,1 | 8 | Enum và timestamp ISO trong tóm tắt (`AuditLogView.tsx:231,262-273`); "BySystem" dính [AA-1200 Q10]; cặp hold hệ thống chiếm màn đầu | Bảng theo ngày, "Show system changes" tắt mặc định, kit `ChangeDiff` map key → nhãn (dùng chung CIS) |

**B2 Sales: trip cases và proposals** ([pages/booking-admin--b2-sales-trip-cases-and-proposals.md](pages/booking-admin--b2-sales-trip-cases-and-proposals.md))

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/cases` | 3,1 | 8 | Mỗi dòng ghi B2B ba lần, tên agency bị cắt (`cases/page.tsx:217`, `shots/booking-admin/b2-cases-1440-light.webp`); dòng 88 px, 25 dòng = 2.600 px; tìm chỉ theo mã (`:107`); "Reset filters" màu đỏ | Hàng đợi B2B: tab "Needs action" có đếm, dòng dày có tiến độ Suppliers n/m, tìm theo mã/agency/tiêu đề |
| `/cases/[code]` | 3,0 | 8 | Stepper vẽ lịch sử B2B sai (tick "Proposal sent" cho case đi opened → confirmed, `ui/booking/Stepper.tsx`; `shots/booking-admin/b2-case-1440-light.webp`); Activity in key và UUID (`page.tsx:572`); không có primary bước tiếp | Workspace B2B: một pill trạng thái + một primary theo trạng thái, tiến độ 4 bước theo kênh, checklist "What is left" |
| `/cases/[code]/proposals/[n]` | 2,7 | 8 | **Lỗi:** draft đã đóng băng vẫn bật mọi control giá dưới banner "can no longer be changed" (`proposals/[n]/page.tsx:542,556` vs `:139`; `shots/booking-admin/b2-builder-readonly-draft-1440-light.webp`); copy hành động đã bỏ (`:601,680`) | Tách theo trạng thái: bản khoá mở dạng đọc; editor chỉ khi sửa được; kit `ReadOnlyBoundary` |
| `…/proposals/[n]/preview` | 3,1 | 8 | Tên tour ba lần mỗi ngày, 5 `h2` giống nhau; "customer-style" vẫn hiện Status, Sales owner (`preview/page.tsx:241,305-318`) | Render đúng tài liệu agency nhận (dùng chung component với CRM), một `h2` mỗi ngày |
| `/proposals` | 2,7 | 8 | **USD-only gãy:** tổng 3.964.000 VND (`proposals/page.tsx:460`); "Trip: Custom" mọi dòng B2B (`:446`); 4 nút icon mỗi dòng, Delete tắt hết (`:237-256`) | Gộp vào workspace case; báo cáo gọn tab Draft/Approved/Superseded, tổng USD, một menu tràn. Hai frame Figma `ITINERARY BUILDER(-1).png` trỏ route này (`apps/AA-Booking/docs/figma-coverage.md:87,91`): gộp thì phải ghi frame sang màn mới cùng PR |
| `/pricing/calculator` | 3,7 | 8 | Mặc định kênh B2C đã bỏ (`calculator/page.tsx:16`, `lib/api/channels.ts:4-8`); currency bán EUR/GBP/AUD/SGD viết cứng (`lib/api/proposals.ts:49`); currency chi phí là text tự do (`PricePanel.tsx:97-104`) | Quick quote hai cột: tier agency + ngày (peak từ lịch mùa), currency bán chỉ từ setting enabled currencies (AA-1191, hôm nay chỉ USD), thẻ kết quả USD |

**B3 B2B và operations** ([pages/booking-admin--b3-b2b-and-operations.md](pages/booking-admin--b3-b2b-and-operations.md))

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/agency-billing` | 2,8 | 8 | Draft VND 8.432.300 được liệt kê, đếm và phát hành được trong khi setting chỉ USD (`AgencyBillingView.tsx:71-80,115`; `shots/booking-admin/b3-agency-billing-1440-light-full.webp`); 29 dòng tên chỉ là "Draft"; một route hai tên nav (`nav.tsx:72-85`) | Hàng đợi billing: dải đếm làm filter, nhóm theo tháng rồi agency, "Issue selected" có confirm |
| `/agency-billing/invoices/[ref]` | 2,8 | 8 | **"Issue invoice" lấy số pháp lý liên tục bằng một click**, Remove line cũng không confirm (`invoices/[ref]/page.tsx:86-90,123,137`); maker-checker khác Payments tab (`AgencyBillingView.tsx:426-429` vs `page.tsx:281`); `crm-proposal:<uuid>` trên hoá đơn | Trang tài liệu: hoá đơn như agency thấy + rail trạng thái tiền, một primary mỗi trạng thái, Issue/Void sau confirm nêu số |
| `/b2b-desk` | 3,0 | 8 | Accept là primary một click, publish sang CRM agency không confirm/undo (`B2BDeskView.tsx:292-297`); dòng đã qua ngày dịch vụ vẫn hỏi Accept; giá "4221000.00 VND" (`AgencyBookingsTab.tsx:135`) | Inbox "việc agency đang chờ" sắp theo hạn, pane chi tiết có hai câu trả lời |
| `/b2b-desk/manifest/[id]` | 3,1 | 8 | Không breadcrumb/back; finance mở được manifest nhưng không mở được desk dẫn tới nó (`ManifestView.tsx:66-73`, inventory I5); `crm-proposal:<uuid>` (`:102`) | Run sheet in trước: điểm hẹn/giờ, guide/driver, bảng booking gọn, Print primary |
| `/departures` | 3,2 | 8 | Lịch bằng div, không role grid, tên chip không có ngày (`DepartureBoardView.tsx:272-292`); 35 ô cho 4 departure; drawer 4 form 4 kiểu nút | Timeline sức chứa: hàng theo trip plan, thanh theo trạng thái sold/capacity; drawer mở ở quyết định chạy/huỷ |
| `/trip-checks` | 2,9 | 8 | Overdue phồng: 15/42 check thuộc trip B2C đã đóng băng, 16/23 overdue của trip đã khởi hành; "Reminders: 0 check(s) due" cạnh 23 overdue | Bảng sẵn sàng "trips leaving soon": một dòng mỗi case, chỉ đỏ việc còn kịp làm |
| `/finance` | 3,0 | 8 | Margin 54,7 % gồm 3 case chi phí 0 USD/100 % margin vì chưa có cost (`ProfitTab.tsx:91-96`; `shots/booking-admin/b3-finance-1440-light-full.webp`); Planned/Billed 0.00 trên 13/14 dòng | P&L một kỳ có "costed vs pending cost" + cảnh báo "cases without cost" làm filter |
| `/billing` | 3,5 | 8 | Copy no-access ghi "admin, sales or contracting" trong khi finance có `bill.read` (`billing/page.tsx:4,28`); danh sách không hiện ai nhập/ai duyệt | Hàng đợi payables: ô làm filter ("To approve by someone else"), sắp theo hạn, primary theo quyền người xem |

**B4 Supply** ([pages/booking-admin--b4-supply.md](pages/booking-admin--b4-supply.md))

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/suppliers` | 3,1 | 8 | Header đặt cấu hình admin ngang Add supplier, chữ hoa giãn (`SuppliersListView.tsx:251-275`); KPI không lọc được, không có ô "chờ duyệt" (`:93-95`); 5.324 px ở 390 | Hàng đợi supplier: chip đếm (chờ kích hoạt, hợp đồng sắp hết theo setting, thiếu tài khoản ngân hàng), cột sức khoẻ |
| `/suppliers/new` | 3,0 | 8 | Save duy nhất ở dải trên không dính của form 2.000 px; tóm tắt lỗi ở cuối, không focus lỗi đầu (`SupplierForm.tsx:123-127,145-160,274-290`) | Form hai cột: mục lục có tick, thanh hành động dính có "N fields need attention" |
| `/suppliers/[id]` | 2,7 | 8 | Recent activity không giới hạn, 3.167 px (`SupplierDetailView.tsx:222-245`); hai kiểu nút header (`:94-99`); thiếu tài khoản ngân hàng chỉ là dòng mờ (`SupplierBankTab.tsx:87`) | Supplier 360: dải sẵn sàng (hợp đồng, rate, ngân hàng, booking cần gửi), activity 5 dòng + "Open in audit log" |
| `/suppliers/[id]/edit` | 2,9 | 8 | Như form tạo; `h1` "Edit <tên đầy đủ>" bị cắt (`SupplierForm.tsx:129,150`) | Như Add supplier + "Changed fields" trước khi Save |
| `/suppliers/rate-sheets/[id]` | 1,3 | 2 | **HTTP 500 với mọi id:** server page gọi hook client `useT` (`rate-sheets/[id]/page.tsx:4-12`; `shots/booking-admin/b4-rate-sheet-500-1440-light.webp`); placeholder lỗi thời | Xoá route + page rule (`rbac.ts:100`), redirect `/suppliers`; guard: server `page.tsx` không import `useT` |
| `/hotels` | 2,9 | 13 | "Drawer" khách sạn là trang bản ghi 880×2.178 px, 9 section, 3 form (`HotelDrawer.tsx:36`); sao là `<span aria-label>` không role (`(staff)/_parts/supply.tsx:33-43`); lưới mặc định khi 7/8 "NO PHOTO" | Bảng trước (sellable, rate in force), trang `/hotels/[code]` có tab; drawer chỉ để xem nhanh |
| `/services` | 3,3 | 8 | Cột supplier cắt "SYNTHETIC S289 …"; dịch vụ 0 rate trông như bán được; 6.337 px ở 390 | Nhóm theo supplier kèm hợp đồng, cột Sellable, chip "Not sellable" |
| `/services/[id]` | 3,3 | 8 | Hai kiểu section trên một trang; "EDIT SERVICE" viết hoa (`ServiceDetailView.tsx:87-88`) [AA-1199 Q11] | Phiếu dịch vụ: chip "Sellable until <date>", dữ kiện thiếu được đánh dấu |
| `/stop-sales` | 3,3 | 8 | Nav ghi "Stop-sales" nhưng chỉ là hàng đợi duyệt (`StopSalesView.tsx:2-7`); header cột hành động rỗng (`:154`) | Bảng đóng bán: tab Waiting / In force / Lifted, timeline supplier × ngày |
| `/add-ons` | 2,6 | 8 | **Lỗi 422:** drawer hỏi `limit=200`, API cap `le=100`, lỗi bị nuốt (`ActivityImportDrawer.tsx:82-85`; `suppliers.py:162`; cùng lỗi ở `finance/_parts/DeparturesTab.tsx:460`); Retire một click (`AddonsView.tsx:206-217`); nút gãy thành 3 dòng (`ui/core/Buttons.tsx:207-230`) | Catalogue add-on theo nơi, dải sẵn sàng, hành động trong menu có confirm, luồng import sửa lại |

**B5 Pricing** ([pages/booking-admin--b5-pricing.md](pages/booking-admin--b5-pricing.md); P1 năm kiểu maker-checker)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/pricing/rules` | 3,3 | 7 | Bảng cuộn ngang ở 1440; drawer New rule viết cứng peak 3 / card 3 / RRP 25 (`rules/_parts/PolicyDrawers.tsx:84-88`) | Rule đang hiệu lực: một card mỗi kênh, "Propose a change" điền sẵn, lịch sử gập |
| `/pricing/agency-tiers` | 2,9 | 7 | **Select tier ghi ngay, không confirm, không người thứ hai** (`AgencyTiersView.tsx:236-241`, J-01); 27 dòng gồm 11 agency suspended/test/erased (`shots/booking-admin/b5-tiers-agencies-1440-light.webp`); ba luật tạo khác nhau | Tier là 3 card; Agencies chỉ đọc có filter Status; đổi tier qua luồng pending |
| `/pricing/agency-tiers/tariff` | 3,0 | 7 | Currency USD/EUR/GBP/AUD/SGD/VND viết cứng (`lib/api/agencyPricing.ts:240`, `TariffView.tsx:195-199`, J-02); một dòng mỗi nhóm pax lặp tên tour 7 lần | Ma trận giá: một dòng mỗi tour, cột theo nhóm pax + RRP, chỉ USD |
| `/pricing/agency-tiers/commercial` | 3,1 | 7 | Id agency lạ vẫn render đầy đủ với gạch ngang và "agency sees every AA tour" giả (`CommercialView.tsx:127,171-175`); nước nhập ISO 2 chữ tự do (`:427-433`) | Bản ghi thương mại của agency: breadcrumb, chip tier, tab Price terms / Assortment / Tariff có pending band |
| `/pricing/readiness` | 2,7 | 7 | Trùng Price setup với số khác (Priced 3 vs Ready to sell 2); `REASON_MIN = 20` viết cứng (`SellExceptionDrawer.tsx:21-23`); 11.317 px ở 390 | Gộp vào Price setup thành view "Why not sellable", giữ URL redirect |
| `/pricing/workbench` | 2,9 | 7 | Drawer rời trang khi "No match" (J-05), 28 dòng sổ sách đêm (J-04); "v4 v4 (in force before versions)" (`VersionsDrawer.tsx:96-97`) | Pricing home gồm Readiness: rail bước lọc bảng, một nút bước tiếp, drawer `?tour=&tab=` độ rộng cố định |
| `/pricing/policy` | 2,7 | 7 | Editor là text tự do cho mọi kiểu giá trị (`policy/_parts/ChangeDrawer.tsx:51-75`); 15 DataTable, 13.503 px; "VN: VND" trái USD-only; nút lịch DateField tách khỏi ô (`ui/core/DateField.tsx:113,140,150-152`) | Trang settings: rail 13 section, danh sách định nghĩa, editor theo kiểu, "Planned (15)" gập |
| `/pricing/seasons` | 2,8 | 7 | Tên lịch là cụm từ itinerary "a hotel in Nasu, Tochigi" (`SeasonsView.tsx:460`); 329 lịch hầu hết 0 khoảng | Timeline 12 tháng theo nước, lịch không khoảng gập lại và xếp theo số tour ảnh hưởng |
| `/pricing/holiday-events` | 3,7 | 7 | Empty không có hành động dù DataTable có `emptyAction` (`HolidayEventsView.tsx:262-263`) | Lưới năm theo nước, primary "Copy last year's events" |

**B6 Catalog (from CIS)** ([pages/booking-admin--b6-catalog-from-cis-.md](pages/booking-admin--b6-catalog-from-cis-.md); hợp đồng
"From CIS" trung thực và nhất quán, điểm trừ là việc của Booking nằm dưới bản CIS)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/catalog/trip-plans` | 3,2 | 8 | Danh sách trả lời "CIS có gì" chứ không "bán/sửa gì": 840/844 Not for sale, ô KPI không lọc (`TripPlansView.tsx:188-205`; `shots/booking-admin/b6-trip-plans-1440-light.webp`); hai số "Countries" khác nghĩa (`:197`); tên cắt ở 236 px (`:77,80`) | Segmented control "Sellable · Ready to price · Needs prices · Not for sale · Left CIS" thay dải KPI |
| `/catalog/trip-plans/[sourceId]` | 2,7 | 8 | Mở bằng nội dung CIS, trạng thái Booking ở rail phụ; ma trận giá là list 14 mục trong rail 300 px; "Edit" mở drawer không sửa được giá | Header có pill sellable + một primary theo việc; dải Booking; tab Selling trước |
| `/catalog/trip-plans/[sourceId]/commercial` | 2,6 | 17 | Gợi ý giá cho EUR/GBP/AUD/SGD; drawer mở bằng 8 trường CIS khoá; **critical ARIA + bẫy bàn phím** trong ô read-only dùng chung | Công tắc sellable + lý do sẵn sàng ở đầu; nhóm "How it sells"; giá chỉ đọc có link "Change prices" |
| `/catalog/destinations` | 3,1 | 13 | Dải KPI không nói gì; A-Z trên 8.406 nơi đưa rác lên đầu; "Add destination" primary cho việc hiếm | Mặc định "Places used by sellable tours", tab Hidden / No photos / Inactive |
| `/catalog/countries` | 3,3 | 8 | Nửa số card rỗng; KPI lặp hai số; số trên card không phải link | Một dòng mỗi nước (tours, sellable, places, photos, suppliers), sắp theo sellable |
| `/catalog/countries/[iso]` | 3,1 | 8 | Tường ảnh trước trạng thái Booking; tab destinations cap 200/295 có pager trên cap | Header + dải phủ (link tới list đã lọc), "Sellable tours" top 10, trạng thái Booking sửa tại chỗ |

### 3.3 CRM web (64 trang, trung bình 2,80)

Nền shell CRM: 4-5 nút (nhãn nhóm nav 3,21:1 [AA-1199 Q4], dòng vai trò agency 4,06:1). Mọi tab tên "Adventure Asia
Partner", không skip link [AA-1199 Q6]. Chữ vàng 2,31-2,49:1 ở link trip/builder/tasks [AA-1199 Q3].

**Batch 1 Entry, home, help** ([pages/crm-web--batch-1-entry-home-and-help.md](pages/crm-web--batch-1-entry-home-and-help.md);
X-1 lỗi trên Home trông như "all clear", X-2 ba tên sản phẩm, X-3 trang 404 lồng trong trang)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/` | 3,0 | 0 | Mọi link về `/` rời CRM; hai bộ chọn agency với hai danh sách khác nhau | Một cửa: một agency → khu dùng gần nhất; nhiều agency → một chooser ghi rõ "CRM · Content studio" |
| `/home` | 2,6 | 5 | "Needs you" ở cuối trang; cùng số đếm hai lần; checklist setup hiện cho người không làm được; đọc lỗi thành "all clear" (X-1: `components/finance/AgendaTiles.tsx:24`, `components/home/NeedsYou.tsx:11`, `shots/crm-web/b1-home-assistant-1440-light.webp`) | Trang bắt đầu cá nhân: NeedsYouNow (chỉ mục khác 0, cũ nhất trước), "All clear" chỉ sau khi đọc thành công |
| `/onboarding` | 2,8 | 5 | Primary duy nhất là xác nhận pháp lý, đứng trên các bước; 22 hành động ngang hàng | Hướng dẫn setup: thanh "Required 2/3", một primary là bước bắt buộc kế tiếp |
| `/help` | 2,5 | 5 | Một cột 3.730 px không tìm, không mục lục; What's new cũ hai tuần | Help centre có tìm + 4 ô việc + rail mục; changelog tự sinh |
| `/legal/terms` | 3,1 | 8 | Danh sách đánh số một mục; không phiên bản/ngày | Trang pháp lý có header phiên bản + mục lục, giữ anchor `#ai` |
| `/[section]` (404, role state) | 2,3 | 6 | "404" làm tiêu đề; trạng thái bị cấm là ngõ cụt; Home trỏ sang studio | Kit `NotFoundState` + `RoleGate` trong shell, ô tìm và 3 mục hay dùng |
| `/select-agency` | 3,3 | 1 | Câu "more than one agency" trên danh sách một mục; agency hiện tại chỉ là màu nền | Card chuyển tài khoản dùng chung (cùng `/portal-access/select`), badge "Current" |
| `/join/invite` | 3,0 | 1 | Mọi lỗi là ngõ cụt; select ngôn ngữ tải lại trang; mật khẩu một lần không có nút copy | Card lời mời nêu người mời, nút copy kit, dải 3 bước |
| `/join/accept` | 3,2 | 1 | Accept không nói chấp nhận cái gì; "Go to AA Partner" về `/` | "Join <Agency> as <role>?" + Signed in as … |
| `/signed-out` | 3,0 | 1 | Đăng nhập thất bại vẫn ghi "You are signed out"; "Sign-in is not configured on this server yet." | Ba kết quả rõ trên một card, có nguyên nhân có thể và mã tham chiếu |
| `/plan-ended` | 2,8 | 1 | Trạng thái hết gói style như lỗi; ba panel nặng trong card 640 px | Trang "CRM đang tạm dừng" bình tĩnh, một đường chính "Renew the CRM" |

**Batch 2 Pipeline, trip workspace, daily work** ([pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md](pages/crm-web--batch-2-pipeline-trip-workspace-and-daily-work.md);
X-1 trang chuyến 19 lần đọc mỗi lần tải trên cổng 2 slot, X-2 select lưu ngay không Undo, X-4 ngưỡng pipeline là hằng số)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/pipeline` | 2,8 | 6 | Chuyển card chỉ bằng kéo chuột (`BoardView.tsx:345-357`, WCAG 2.5.7); 2/7 stage khuất không gợi ý (`:186`); cột 68 card, trang 7.956 px; "Me" và "Mine" là hai filter khác nhau (`shots/crm-web/b2-owner-pipeline-1440-light.webp`) | Board dùng được không cần chuột + List view song sinh: cột 280 px, cột rỗng gập, menu "Move to" trên card, tổng USD mỗi cột [M8] |
| `/pipeline/[tripId]` | 2,3 | 8 | Hai nút primary stage, một cái đi lùi (`TripPanel.tsx:258-268`); editor proposal thứ hai trống dưới proposal đã gửi (`shots/crm-web/b2-owner-trip-1440-light-proposal-card.webp`); task quá hạn trông như thường | `RecordLayout`: stepper 7 bước, một primary "Move to Booked", tab Overview/Conversation/Proposal/Money/Travel tải khi mở [L3] |
| `…/proposal/[proposalId]` | 2,9 | 7 | Assistant được báo về margin không được xem; panel đầu là bản đồ trống 250 px; cảnh báo không có cách xử lý; múi giờ là IANA id | Builder ba pane, một thanh trạng thái dính với "2 issues" có hành động |
| `…/proposal/[proposalId]/text` | 2,9 | 6 | Text gửi khách có hạn đã qua và số nhiều kiểu template; "Send by e-mail" là primary trên bản đã gửi; "Price reference f6d51f041b0b" | Dialog gửi có preview thật và danh sách kiểm |
| `/tasks` | 3,0 | 8 | Overdue nói "khi nào" không nói "trễ bao lâu"; 13 link trip vàng 2,49:1 (`TasksBoard.tsx:65,69,111`) [AA-1199 Q3] | Inbox task: nhóm Overdue/Today/7 ngày, "18 days late", bulk Mark done |
| `/inbox` | 2,9 | 5 | Liên hệ hiện rõ ở đây trong khi trên trip phải Reveal có audit; "2 messages" chỉ hiện một | Inbox triage hai pane, hộp "Match" ba kết quả |
| `/calendar` | 2,6 | 5 | Owner thấy "Nothing this month" khi một trip khởi hành sau hai ngày; agenda không phải lịch; tháng chọn theo UTC | Lịch tháng thật + Agenda trên điện thoại, departure 14 ngày tới ghim trên đầu |

**Batch 3 Clients và travel operations** ([pages/crm-web--batch-3-clients-and-travel-operations.md](pages/crm-web--batch-3-clients-and-travel-operations.md);
X-1 id thô thay tên, X-2 section lỗi im lặng, X-3 thêm quan hệ không thể chạy, X-4 ngưỡng viết cứng)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/clients` | 2,7 | 5 | Chỉ tên bấm được; metadata không nhãn; tìm chính xác mà chỉ biết sau khi trượt | DataTable có New client (drawer kiểm trùng), FilterBar |
| `/clients/[travelerId]` | 2,2 | 6 | Giá trị hồ sơ gãy từng chữ; Edit hiện mọi trường trống; Archive một click không confirm/undo; Reveal mất focus; **thêm quan hệ không chạy**: `GET /bff/travelers?q=` → 422 và từ khoá (tên/e-mail/SĐT) nằm trong URL (`components/clients/ClientProfileView.tsx:97-101`, `api/app/routers/travellers.py:191-192`, `shots/crm-web/b3-client-relation-search-1440-light.webp`) | Trang bản ghi: header card + tab, Archive có Undo |
| `/clients/duplicates` | 3,0 | 5 | Owner gộp mù; confirm chỉ nêu bản giữ lại; cụm hiện thành cặp | Hàng đợi review từng cụm, bảng so sánh cạnh nhau |
| `/travelling` | 2,7 | 5 | Không có "all clear" cho incident; trả lời "trip nào" chứ không "ai ở đâu hôm nay" | Bảng trực: trạng thái incident trước, nhóm theo nước, Day x of y |
| `/departures` | 3,3 | 5 | Departure đã qua vẫn "Scheduled"; "Stage 3" là thuật ngữ nội bộ | Danh sách manifest theo ngày, trạng thái suy ra, cột "Next action" |
| `/departures/[ref]` | 2,3 | 6 | Phụ đề tả cuối trang; số lặp hai lần; 3 khách nhưng 2 dòng roster; ref bất kỳ mở departure trống | Bản ghi departure ba tab, dải tóm tắt một lần, Download manifest primary |

**Batch 4 Money** ([pages/crm-web--batch-4-money.md](pages/crm-web--batch-4-money.md); X-1 quyết định tiền một click,
xoá bằng `confirm()`; X-3 USD-only không được ép; X-5 trang 429 là JSON thô)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/payments` | 3,0 | 6 | Approve/Reject hoàn tiền một click, dưới màn (`components/invoices/RefundActions.tsx:75-80`, `shots/crm-web/b4-payments-1440-light.webp`); không có tổng trên trang phải thu | Worklist phải thu: dải "Needs a decision" qua ConfirmModal có lý do, tab theo tuổi nợ |
| `/bookings` | 2,3 | 5 | 93 dòng không phân trang, không tìm; filter là 5 link gạch chân không có trạng thái chọn | Sổ cái nhóm theo trip, FilterBar có chip đếm |
| `/aa-bookings` | 2,4 | 6 | Trang rộng 539 px trên điện thoại 390; 39/49 dòng đã huỷ đều "Not invoiced yet" | "Tài khoản của tôi với AA": dải trạng thái billing, tab Bookings mặc định Active |
| `/aa-tariff` | 3,1 | 5 | Một dòng mỗi nhóm pax lặp tour; select currency một lựa chọn | Ma trận giá có filter (cùng kit `PriceMatrix` với Booking tariff và studio AA prices, §5.2), currency từ setting enabled currencies (hôm nay chỉ USD, nên chỉ là nhãn) |
| `/commissions` | 3,3 | 5 | Form mở trong dòng bảng; 4 nút ngang hàng mỗi dòng | Giữ layout, việc vào drawer, một primary theo trạng thái, RowMenu |
| `/partners` | 2,7 | 5 | Hành động tiền/link không confirm, một `confirm()`; empty bảo agent làm việc họ không được làm; currency text tự do | Hai tab dưới một header, Delete qua ConfirmModal |

**Batch 5 Grow** ([pages/crm-web--batch-5-grow.md](pages/crm-web--batch-5-grow.md); X-1 lỗi im lặng, X-2 ngưỡng/mục tiêu
là hằng số, X-6 USD-only gãy ở Reports và Services)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/reports` | 2,4 | 6 | Không thứ tự quan trọng; bảng cắt ở 1440; tháng trống lấp trang; dòng link tới danh sách chưa lọc | Báo cáo hai tầng: dải Money (KpiTile có delta), Pipeline health, một menu Export |
| `/marketing` | 2,7 | 5 | Form campaign rời rạc; trạng thái tắt gói tự mâu thuẫn; chip lọc cục bộ | Luồng audience → send, Campaigns là DataTable |
| `/suppliers` | 2,7 | 5 | Edit trong ô tên; copy trái dữ liệu; UI và API khác nhau về ai được xoá | Bảng directory + drawer, Move to trash có confirm + Undo |
| `/services` | 3,0 | 5 | Empty là một câu, sai đối tượng; xoá không confirm | Catalogue theo nhóm, EmptyState có 3 gợi ý điền sẵn |
| `/library` | 2,8 | 5 | Trang ba link, trùng nav | Làm thành thư viện thật có tìm, hoặc bỏ |
| `/automations` | 2,7 | 6 | Thư viện AA lấn át; preview/coverage lỗi im lặng; tiêu đề thuật ngữ | "Your automations" là bảng, thư viện là drawer gallery |

**Batch 6 Settings: agency, team, channels** ([pages/crm-web--batch-6-settings-agency-team-and-channels.md](pages/crm-web--batch-6-settings-agency-team-and-channels.md);
X-1 thiếu key copy hiện chữ trống, X-3 xoá không confirm, X-5 mỗi form tự dựng input)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/settings` | 2,7 | 6 | 15 panel xếp chồng trong cột 820 px, 2.251 px; ghi chú owner-only hiện thành link | Layout settings hai pane trong kit (dùng được cho Booking, CIS) |
| `/settings/team` | 2,7 | 6 | 7/8 dòng "Owner 1", "Agent 1"; đổi vai trò lưu ngay; Remove bằng `window.confirm` [M11] | Đồng hồ ghế, Invite là drawer, bảng thành viên có tên |
| `/settings/mailbox` | 2,4 | 5 | "Who sends what" 5 dòng trống (X-1); mailbox mất kết nối không có Reconnect | Card kết nối theo trạng thái, primary "Reconnect Gmail" |
| `/settings/saved-replies` | 2,7 | 6 | axe **critical**: select phạm vi không nhãn (`SavedReplies.tsx:96-103`); xoá không confirm | Gộp với Templates thành Message library |
| `/settings/templates` | 2,6 | 5 | 2.492 px thân template thô, `{{traveller_first_name}}`; EN và VI là hai dòng khác tên | Message library list-detail, preview điền giá trị mẫu, EN/VI là tab |
| `/settings/channels` | 3,3 | 6 | Form 8 trường luôn mở khi đã kết nối; Disconnect cạnh Test; sandbox hiện "ready" | Trạng thái trước, Send test trong drawer, form chỉ cho lần setup đầu |
| `/settings/forms` | 2,7 | 5 | 5 nút Save độc lập; cài đặt pipeline nằm dưới trang tên "Inquiry forms"; Turn off một click | Bảng form + drawer Share/Settings một Save |
| `/settings/connections` | 3,7 | 5 | Mọi dòng "Open setup →" bất kể trạng thái; hai badge trái nhau | Hub Connections, primary theo trạng thái, hỏng trước |
| `/settings/import` | 2,8 | 5 | 4 bước có thứ tự hiển thị như tab tự do; 20 dòng lịch sử giống nhau; input file thô | Stepper Clients → Relationships → Past trips → Notes, kit FileDrop + preview |

**Batch 7 Settings: commercial, data, AI** ([pages/crm-web--batch-7-settings-commercial-data-and-ai.md](pages/crm-web--batch-7-settings-commercial-data-and-ai.md);
X-1 hành động xoá/pháp lý chạy ngay click đầu, X-2 năm cách nói "owner only" (`shots/crm-web/b7-assistant-owner-only-montage.webp`), X-4 currency text tự do)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/settings/agreements` | 2,8 | 5 | Form "New version" trống đứng đầu; Publish một click không preview/diff/confirm | Danh sách tài liệu có reader và editor, Publish có diff |
| `/settings/payments` | 2,2 | 6 | 9 form 9 nút Save một trang; panel FX và input currency trong khi chỉ USD | Nhóm "Money" bốn trang ngắn, mỗi trang một thanh Save |
| `/settings/pricing` | 2,8 | 5 | "Only this AA tour" là id tự do; form thêm luôn mở dài hơn danh sách | DataTable rule + drawer editor, TourPicker |
| `/settings/cancellation` | 2,8 | 5 | Empty không nói hôm nay áp gì; Publish bỏ qua thay đổi chưa lưu | Card chính sách có dòng "In use", bảng bậc 3 cột |
| `/settings/inclusions` | 3,0 | 5 | Danh sách rỗng không dạy gì; "Show archived" là checkbox ở đây, Switch ở Tags | Hai cột Included/Not included, thêm inline, gợi ý 5-8 dòng |
| `/settings/tags` | 2,6 | 5 | "No tags yet" trên 13 tag; số chết và số nhiều sai | Một bảng tag, "Used on" là link tới list đã lọc |
| `/settings/travel` | 3,0 | 5 | Nước 2 chữ, currency 3 chữ gõ tay; một lỗi đọc làm trống cả hai panel | Card rule hộ chiếu + DataTable visa có CountrySelect |
| `/settings/add-ons` | 3,1 | 5 | Trang Trip planner trỏ về đây để lấy snippet nhưng snippet không ở đây | Card catalogue theo trạng thái, snippet + Copy trên card |
| `/settings/add-ons/trip-planner` | 2,9 | 5 | Chưa bật là câu chết; "Where leads go" tự mâu thuẫn; bảng lead có nội bộ | Tổng quan trước, cấu hình sau tab |
| `/settings/ai` | 3,1 | 5 | Công tắc và budget nằm trong form dưới đồng hồ; ngưỡng cảnh báo cố định trong code | Bảng điều khiển: công tắc lớn có Undo, đồng hồ tháng, voices là card |
| `/settings/data` | 1,9 | 7 | 10 panel một cuộn, tham chiếu trước; 34 dòng trash "UNDEFINED" (`shots/crm-web/b7-data-trash-kind-undefined.webp`); lỗi im lặng; control theo id, `select-name` critical | Hub Data & privacy: ba card trạng thái (Requests, Trash, Exports) dẫn tới trang con |
| `/settings/access-log` | 2,5 | 5 | Lượt đọc chuông lấn log; danh sách phẳng không link đối tượng | Bảng audit, mặc định ẩn lượt đọc thường lệ có đếm |

**Batch 8 AA staff console** ([pages/crm-web--batch-8-aa-staff-console.md](pages/crm-web--batch-8-aa-staff-console.md);
X-1 id thay chữ, X-3 ngưỡng là hằng số, X-5 giờ UTC cho staff ở Việt Nam)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/staff` | 3,8 | – | Redirect, không phải trang chủ; màn trắng khi board tải | Trang "Today": ba bộ đếm có link (NeedsYouNow) |
| `/staff/ops` | 2,9 | 1 | Nhãn cửa sổ sai, trip đã qua lẫn trip sắp đi; 9 cột 980 px, 3 cột là id | Hàng đợi ops: tab theo cửa sổ, sắp theo ngày khởi hành, tên tour + ngày |
| `/staff/ops/[tenantId]/[tripId]` | 2,9 | 1 | Tiêu đề là id, phụ đề là ghi chú privacy; số người và danh sách khách lệch nhau | Header "cái gì, khi nào", bảng Travellers, primary "Download supplier list" |
| `/staff/support` | 3,0 | 1 | Break-glass mặc định tối đa 60 phút; select 67 mục không tìm | Hai card: với quyền owner / khẩn cấp (dialog 3 bước có combobox) |
| `/staff/support/[tenantId]` | 2,6 | 1 | "No session" hiện như lỗi đỏ không lối ra | Trang ca agency, banner phiên có đếm ngược, EmptyState đúng nhóm |
| `/staff/support/[tenantId]/trips/[tripId]` | 2,1 | 1 | Không heading, không agency, không trip; thông báo sai cho "chưa từng có phiên" | Header như trang agency + dải tóm tắt trip + timeline |
| `/staff/signed-out` | 3,0 | 1 | "You are signed out" cho mọi lý do; "Not set up" kèm nút Sign-in | Một card mỗi kết quả, "Request access" cho tài khoản thiếu nhóm |

### 3.4 Content studio (28 trang, trung bình 2,91)

Nền shell studio: 6-7 nút (nhãn nhóm nav, target 20,3 px). UI phần lớn **mù vai trò**: chỉ 5 chỗ đọc vai trò
(`web/app/_kit/local/studio/useShellData.ts:31`), còn lại dựa vào 403 `studio_role_forbidden` của CIS
([inventory/content-studio.md](inventory/content-studio.md) "How access works").

**Batch 1 Overview, Tours, Brand** ([pages/content-studio--batch-1-overview-tours-brand.md](pages/content-studio--batch-1-overview-tours-brand.md);
B1-1 ghi mù vai trò ở bốn trang và Brand in mã lỗi, B1-2 "Request rewrite" tiêu một lượt viết bằng một click, B1-5 giới hạn trong code)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/portal` | 4,0 | – | Redirect đúng; slug cũ còn đi hai nơi | Giữ; `/portal/marketplace` về browse |
| `/portal/dashboard` | 2,8 | 6 | Editor thấy hành động không làm được; tiền chiếm màn đầu của công cụ nội dung | Home theo việc: NeedsYouNow, quick actions, dải gói "0 of 200 rewrites" |
| `/portal/tours` (browse Marketplace) | – | – | **Không chấm lại ở đợt này**: lượt đầu đã chụp ([../audit/crm-portal.md](../audit/crm-portal.md)); ghi chú batch 1 chỉ dùng drawer của nó (`shots/content-studio/b1-viewer-sim-marketplace-drawer-1440-light.webp`: nút rewrite hiện cho viewer mô phỏng) | Chấm lại khi làm P2-15 `TourCard` |
| `/portal/tours?view=mine` | 2,9 | 7 | Danh sách My Tours thứ hai; badge giá/phiên bản ít nghĩa | Bỏ view, redirect về `/portal/tours/mine`, chip "In My Tours" trên browse |
| `/portal/tours/mine` | 2,6 | 7 | Rewrite trả tiền một click, viewer thấy nút sửa (`shots/content-studio/b1-viewer-sim-my-tours-drawer-1440-light.webp`); hai CSV khác nhau | Một workspace My Tours: DataTable, Status chỉ hiện ngoại lệ |
| `/portal/aa-prices` | 3,0 | 7 | Một dòng mỗi nhóm pax lặp tour; giá trị trông như lỗi dữ liệu | Một dòng mỗi tour × mùa, cột nhóm pax (dùng chung ma trận CRM AA prices) |
| `/portal/brand` | 2,4 | 7 | Viewer sửa được và nhận `studio_role_forbidden` (`shots/content-studio/b1-viewer-sim-brand-save403-1440-light.webp`); upload brand guide nằm cuối; 13 trường một cột | Hồ sơ brand chia section, "Start from your brand guide" trước, thanh Save dính |
| `/portal/facts` | 2,8 | 7 | Không theo vai trò; form mời thêm thứ agency không thêm được; nước là text phải khớp chính xác | Checklist "Your booking terms" + Facts của AA chỉ để tham chiếu, CountrySelect |

**Batch 2 Create và Content** ([pages/content-studio--batch-2-create-and-content.md](pages/content-studio--batch-2-create-and-content.md);
B2-1 lỗi từ chối in mã máy, B2-2 ghi một click lên website công khai, B2-3 số và id nội bộ cho agency)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/portal/create` | 3,5 | – | Redirect cố định sang Social | Về trang Create dùng gần nhất |
| `/portal/create/social` | 2,6 | 7 | Card phân bổ lại hiện id tour; "Skip topic" bằng dialog trình duyệt | Một workspace Create; card phân bổ thành thông báo có tên tour |
| `/portal/create/article` | 2,5 | 7 | Chủ đề là dòng itinerary chứ không phải ý tưởng bài; "Best first" không thấy được; 14-26 nút vàng primary giống nhau | Bảng chủ đề có lý do trong tầm mắt (tiêu đề làm việc, nơi · tour), một primary |
| `/portal/create/write` | 2,2 | 7 | Route mồ côi; badge "SCORE 593" là điểm nội bộ, **vi phạm "tenant chỉ thấy nội dung"** (B2-3; `_c/writer.messages.ts:214` tự ghi "never … score"); lỗi "request_id=… not found" thô; không có tiêu đề | Bỏ làm đích; URL thành deep link mở drawer writer |
| `/portal/content` | 2,9 | 7 | Drawer không nói piece đang live; Publish ở trang khác qua link nhỏ | Một danh sách piece, chip trạng thái, publish trong menu và drawer |
| `/portal/content/publish` | 2,2 | 7 | Mở bằng hai form editor không submit được; Publish một click lên WordPress/Facebook (`_c/PublishPendingList.tsx:196-203`), Unpublish có confirm (`_c/PublishedList.tsx:174-193`); form kết nối thiếu nhãn | Publish thành view trạng thái của My Content |
| `/portal/help/facebook` | 3,1 | 6 | Gửi người dùng tới hai nơi khác nhau; không có trong nav | Kit Stepper/checklist guide, nhóm Help trong nav |

**Batch 3 Account** ([pages/content-studio--batch-3-account.md](pages/content-studio--batch-3-account.md); B3-1 editor nhận
form của owner rồi mã máy, B3-4 bốn cách báo "could not load")

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/portal/account` | 4,0 | – | Redirect | Trang tổng quan tài khoản: 4 ô (gói và số phải trả, rewrite đã dùng, thành viên, kết nối) |
| `/portal/account/settings` | 3,1 | 7 | Câu "Signed in to AA Partner as …, with no agency selected." | Chỉ còn settings dạng dòng |
| `/portal/account/members` | 2,6 | 7 | Người hiện bằng mảnh UUID; không có dòng "You"; đủ chrome bảng cho một dòng | Danh sách người: tên/e-mail, "You", vai trò bằng chữ có nghĩa |
| `/portal/account/billing` | 2,6 | 7 | Số phải trả nổi bật kém nhất; dark mất thứ bậc | Trang statement: "December 2026 · $409.50 due" là hero |
| `/portal/account/activity` | 2,8 | 7 | Đăng nhập lấn log; ô ngày native | Timeline theo ngày, gộp đăng nhập liên tiếp |
| `/portal/account/add-ons` | 3,1 | 7 | Owner được bảo "Ask your owner"; quyết định cũ dưới add-on đang chạy | Kệ hai card, một primary theo trạng thái |
| `/portal/account/integrations` | 2,4 | 7 | Trang owner-only hiện cho mọi người; mỗi kênh nói ba lần; Page hiện bằng id số thay vì tên | Danh sách kết nối, form trong drawer, tên Page |
| `/portal/account/trip-planner` | 2,8 | 6 | Trang mồ côi; viewer bị từ chối hoàn toàn | Trang module Trip planner trong nav, ba tab |

**Batch 4 Access và legal** ([pages/content-studio--batch-4-access-and-legal.md](pages/content-studio--batch-4-access-and-legal.md);
X-1 hai frame duy nhất bỏ qua token kit: `BRAND.accentDeep` 4,47:1, nút 1,68:1 ở dark (`shots/content-studio/b4-select-1440-dark.webp`); X-2 bốn tên sản phẩm)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/portal-access/select` | 2,8 | 8 | Không đánh dấu agency hiện tại; câu trên danh sách trái với trang | Kit account switcher dùng chung với CRM `/select-agency` |
| `/portal-access/none` | 2,8 | 2 | Nói sai với thành viên; Sign out là hành động mạnh nhất; "Try again" mất đích | Trang truy cập theo nguyên nhân (4 trạng thái do server quyết) |
| `/legal/partner-terms` | 3,4 | 0 | Tài liệu dài không mục lục | Legal centre: rail mục lục dính, cột 720 px |
| `/legal/privacy` | 3,5 | 0 | Người đã đăng nhập không có đường quay lại | Như trên + hộp "In brief" |
| `/legal/data` | 3,3 | 0 | Hai tên trong hai khối đầu; cả trang là một danh sách | Bốn dữ kiện dạng card nhỏ dẫn tới section |
| `/legal/subprocessors` | 2,9 | 0 | Dữ liệu bảng hiển thị dạng card; "To be confirmed" trông như câu trả lời | DataTable ≥ 1024 px, badge trạng thái, "Get notified of changes" |

### 3.5 TripPlanner (25 đơn vị, trung bình 3,25) và trang thương mại (7 đơn vị, trung bình 3,79)

Hai host public sạch nhất về axe (0 nút serious ở catalog, legal, share). Điểm yếu là **nội dung** (ảnh thiếu, cụm
từ thô, dữ liệu test) và **bề mặt agency** (vẫn mặc dấu AA).

**A. Catalog AA demo** ([pages/public-sites (AA-TripPlanner-Web + AA-Website)--a-tripplanner-catalog-aa-demo-anonymous-traveller-.md](pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--a-tripplanner-catalog-aa-demo-anonymous-traveller-.md))

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/` | 3,6 | 0 | Hàng featured 7/9 là Bhutan; ô số ngày bị giấu ngoài màn trên điện thoại; hai bản "ways in" lệch nhau | Một card mỗi nước theo danh sách tuyển chọn trong admin, có cap mỗi nước |
| `/destinations` | 3,9 | 0 | Thứ tự giấu điểm đến lớn nhất; trùng section trang chủ | "See {n} tours", sắp theo số tour |
| `/destinations/vietnam` | 3,3 | 0 | Intro và danh sách nơi theo A-Z; một tour lẻ trong lưới 3 cột, ảnh trống | Lưới tự co, ảnh tuyển chọn |
| `/destinations/bhutan` | 3,6 | 0 | 3/4 card không ảnh; 12/32 tour, không list/filter (T4) | Chip lọc (độ dài, hoạt động, tháng), 12 mỗi trang, tab "Where tours go" |
| Tour ngắn (2 ngày) | 3,4 | 0 | Không ảnh → màn đầu là khối navy trống 440 px; số thứ tự không theo itinerary | Hero fallback từ thư viện ảnh CIS; giá/"quoted by your agency" |
| Tour dài (20 ngày) | 3,4 | 0 | 45 điểm dừng đánh số có lặp, card trống 1.180 px; "Included" bắt đầu bằng "Included:" | Gom điểm dừng, lọc dòng tiêu đề trong Included (`lib/text.ts`) |
| 410 / 308 | 2,9 | – | Trang 410 nằm ngoài hệ brand (K = 1) | Dùng state page của kit |
| 404 | 3,9 | 0 | Tab title không nói "not found" | Title + gợi ý gần nhất |

**B. Planner, share, legal AA demo** ([pages/public-sites (AA-TripPlanner-Web + AA-Website)--b-tripplanner-planner-share-and-legal-aa-demo-.md](pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--b-tripplanner-planner-share-and-legal-aa-demo-.md))

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/plan` trống | 2,8 | 0 | Hai control nước; listbox tự làm không có mô hình bàn phím (`shots/tripplanner/b1-plan-country-listbox-1440-light.webp`) | Ba card bắt đầu (tour thật / ghim trên bản đồ / hỏi trợ lý), một control nước |
| `/plan?country=…&days=…` | 2,3 | 0 | **Ô số ngày không gõ được: kẹp mỗi phím**; card kết quả 11 px, CTA 23 px; loading trông như "không có gì" | Danh sách route card 14 px, chip "7 of 12 days", skeleton, ô ngày gõ tự do + gợi ý từ settings |
| `/plan?tour=…` | 2,7 | 4 | **Dữ liệu test trên chuyến của khách:** 5 hoạt động "SYNTHETIC S289" (`shots/tripplanner/b3-optional-synthetic-1440-light.webp`); "fly into Siem Reap" cho chuyến bắt đầu ở Huế; nút chính là ngõ cụt demo | "Getting there" suy từ điểm đầu, hoạt động tuỳ chọn gập, nút chính = Share |
| `/plan?…&ask=1` + chat | 3,2 | 5 | "Ask an advisor" về đúng planner với nút ngõ cụt; prompt xác nhận là live region, focus không di chuyển | Gợi ý theo tour, diff trước khi áp |
| `/plan/shared` | 3,7 | 0 | CLS 0,201; "Trip plan" chung chung, không bản đồ, không bước tiếp | Tên chuyến `h1`, bản đồ tĩnh, og:image, giữ chỗ layout |
| `/privacy` | 3,9 | 0 | Văn bản không còn mô tả sản phẩm; `[to be confirmed]` 10 lần | "In brief" + phần AI sinh từ AI Use Register |
| `/terms` | 3,9 | 0 | "Use of AI" chỉ nêu một đường provider, bỏ chat | "Use of AI" thành card ngắn được mọi thông báo AI link tới |

**C. Site agency (tenant)** ([pages/public-sites (AA-TripPlanner-Web + AA-Website)--c-tripplanner-agency-tenant-site.md](pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--c-tripplanner-agency-tenant-site.md);
X-1 hai dấu AA trên mọi trang agency, X-2 agency không theme mặc vàng AA, X-3 bản đồ agency hiện cả catalogue AA)

| Trang | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| `/{slug}` → `/plan` | 3,5 | – | Agency không có trang chủ; hai URL một trang | Agency start view: tên, logo, pitch từ studio, tour dạng card |
| `/{slug}/plan` + lead form | 2,4 | 8 | Bản đồ là catalogue AA, tour agency sau một tab; placeholder làm nhãn; lỗi chỉ là viền đỏ | Planner mở bằng tour của agency, bản đồ giới hạn nước của agency, form có nhãn và lỗi chữ |
| `/audit-atlas-hearth/plan` | 2,5 | 6 | Không brand → vàng AA; favicon AA (`shots/tripplanner/c3-hearth-plan-1440-dark.webp`) | Tenant không theme = trung tính slate (§5.4) |
| `/{slug}/plan/shared` | 3,4 | – | Dòng cuối nói "the travel advisor" không nói agency; không liên hệ agency | Card chân trang agency: "Ask {agency} for a quote" |
| `/{slug}/tours/…` | 2,8 | 5 | Bản sao mỏng của trang tour AA; `<dl>` sai (serious); vùng giá trống | Render qua `TourDetailView` chế độ agency |
| `/{slug}/privacy` | 3,6 | – | Motif núi của AA ở dải tiêu đề; "Contact {agency}" không có kênh | Layout legal B, dải tiêu đề trung tính |
| `/{slug}/terms` | 3,6 | – | Như privacy | Như privacy + "The essentials" |
| `/{slug}/destinations` (404) | 2,9 | 0 | Không thanh agency, vàng AA, không heading | Shell agency quanh state toàn trang |
| `/aa-tripplanner/privacy` | 3,0 | – | Slug demo chỉ redirect một nửa | 308 mọi `/aa-tripplanner/**` |
| `app/[tenant]/error.tsx` | 3,0 | – | "Home" dẫn về Adventure Asia (đọc code) | Lỗi trung tính, Try again tự thử lại một lần |

**D. Trang thương mại** ([pages/public-sites (AA-TripPlanner-Web + AA-Website)--d-commercial-site-partners-lumiguides-it-com-agency-prospect-.md](pages/public-sites%20(AA-TripPlanner-Web%20+%20AA-Website)--d-commercial-site-partners-lumiguides-it-com-agency-prospect-.md))

| Đơn vị | Điểm | axe | Vấn đề chính | Thiết kế lại |
|---|---|---|---|---|
| D1 Hero | 4,0 | 1 | Hero gần hai màn điện thoại, sản phẩm bắt đầu ~1.700 px; header dính tốn 117 px | Thứ tự h1 → lead → CTA → bản đồ cắt 16:10 trên điện thoại |
| D2 Products | 3,8 | – | Danh sách tour cuộn ngang bị cắt không gợi ý; 3 tab thành 3 card chồng | Tab bar segmented dính, demo trước bullet |
| D3 How it works | 3,7 | 1 | Bốn bước không nói bao lâu, ai làm; copy lặp với Founding | Timeline có "who", "typical time" (từ `apps/AA-Website/content/*.json` lúc build, không viết trong HTML), một link |
| D4 Pricing | 2,9 | – | Yearly hiện cả giá năm và tháng; ba kiểu control chọn; stepper ghế không giới hạn (`shots/site/d4-pricing-1440-light.webp`) | Một configurator thay card + estimator [M14] |
| D5 Founding | 3,9 | – | 10 ghim đặc đọc thành "đã hết 10"; nút apply gửi đúng e-mail "Demo request" | Card ưu đãi hai cột, ghim viền, subject riêng |
| D6 Contact + footer | 3,8 | – | Ba link cùng hộp thư trong 550 px; footer không có link | Một card "Book a demo" + footer ba cột |
| D7 404 | 4,4 | – | Địa chỉ trông như link nhưng là chữ | Ba link section, mailto + Copy |

## 4. Hành trình theo vai trò

Mỗi hành trình đi live với danh tính E2E, dừng ở bước confirm của mọi thao tác ghi. "Mục tiêu" là con số đề xuất sau
khi làm các issue ở §7 (cột cuối); đo lại bằng cùng script (§8).

### 4.1 Tech lead / administrator trên CIS ([journeys/tech-lead-ops.md](journeys/tech-lead-ops.md))

| Việc | Hiện tại | Mục tiêu | Ma sát chính | Issue |
|---|---|---|---|---|
| T1 Kiểm buổi sáng (My work → Ecosystem status → alerts) | 8 bước, 11 click (3 là đăng nhập); xong nhưng chậm | 3 click sau đăng nhập, **một** con số "cần tôi" | Bốn con số "needs you" khác nhau 1 / 6 / 5 / 7 trên bốn bề mặt, không cái nào link tới cái kia (F1); chuông là ngõ cụt (F2); sidebar là button không phải link (F4) | P3-C01, P1-07 |
| T2 Điều tra job lỗi | 5 bước, 4-5 click; xong một phần | Drawer trả lời "vì sao / làm gì tiếp" ngay | Drawer nói cái gì lỗi, không nói vì sao; Retry được mời cho lỗi `NonRetryable` (F5, F6) | P3-C10 |
| T3 Đổi một platform setting có maker-checker | 6 bước, 3 click + 2 trường; tới bước confirm | Mặc định chọn người duyệt khác, lỗi inline | Tự duyệt là mặc định; spinner toàn màn (F7, F8) | P3-C10, P2-08 |
| T4 Đọc hoá đơn AWS và statement | 7 bước, 7 click | Statement mở ở tháng đã đóng gần nhất, cùng tháng với Bills | Statement mở tháng tạm tính không banner; Bills và Statement không chung tháng (F9, F10) | P3-C09 |
| T5 Xem chi tiêu AI gateway | 6 bước, 5 click; xong một phần | Một dải "budget health" giải thích được cảnh báo chuông | Chuông báo 84 % một budget mà UI hiện 0 %; chi tiêu rải 5 trang, 3 mốc múi giờ, 4 độ chính xác tiền; nhãn `bedrock:acc1` (F11, F12) | P3-C09, P0-10 |

### 4.2 Content staff trên CIS ([journeys/content-staff.md](journeys/content-staff.md))

| Việc | Hiện tại | Mục tiêu | Ma sát chính | Issue |
|---|---|---|---|---|
| T1 Tìm tour (Everest Base Camp, Nepal) | 4-5 bước, 2-3 click; một phần | Kết quả palette có định danh (nước, mã, trạng thái), fuzzy theo ngưỡng trong settings | 4 kết quả cùng tên không phân biệt; không chịu lỗi gõ | P4-02, P2-10 |
| T2 Review tour bị giữ vì chính sách cưỡi voi | 8 bước, 5 click + cuộn; một phần | 3 click trong một `ReviewPanel` (lý do bằng chữ + nhảy tới bằng chứng, thanh Approve · Reject · Next dính) | Lý do chỉ hiện khi hover; editor che lý do; nút quyết định không ở editor; **Regenerate được mời trái chính sách** | P3-C04 |
| T2b Cùng việc trong Writing Lab | 2 bước; thất bại (sai chỗ) | Một chỗ cho "held" | Lab chỉ hiện id và số; vai trò `content` không mở được; "held" có ba nghĩa ở ba nơi | P3-C04 |
| T3 Tạo tour tay 1 ngày tới bước publish | 23 bước, 19 click + 6 trường; +5 click mỗi ngày thêm | Stepper có tick checklist, một lượt viết, Publish có confirm tác động | Hai lượt viết riêng; "refresh in a minute" sau kiểm; Publish một click | P3-C04 (editor), P2-08, P2-13 |
| T4 Chọn ảnh bìa và ảnh ngày (Vietnam) | 5 bước, 3 click; thất bại | Empty state thật + ô My work "tours without a cover" | Thư viện không có ảnh cho 7/14 nước AA; empty gợi ý ảnh nước khác | P3-C11, P3-T05 |
| T5 Kiểm các nơi của tour | 2-4 bước; một phần | Picker nhóm theo nước, badge loại | Bản trùng và tuyến được mời như nơi; vai trò `content` không mở được Place cards | P3-C11 |

Thời gian tới nội dung dùng được: editor tour ~5,6 s với "…" trống (`TourWorkspaceEditor.tsx:72`), Photos ~6,2 s, Writing
Lab ~6,3 s, deep link palette ~7 s ([journeys/content-staff.md](journeys/content-staff.md) "Time to usable content"): đều quá
ngưỡng 1 s và dùng loader chữ trần.

### 4.3 Booking staff ([journeys/booking-staff.md](journeys/booking-staff.md))

| Việc | Hiện tại | Mục tiêu | Ma sát chính | Issue |
|---|---|---|---|---|
| T1 Dựng giá cho một tour (Price setup) | 4 màn, 3 nhóm nav; 4 click tới draft; **+4 click và đổi trang cho mỗi khách sạn/dịch vụ chưa khớp** (~50 với tour 15 ngày) | 0 lần rời drawer: chọn có sẵn hoặc tạo trong sheet; drawer trong URL | 14 dòng block lặp có mã rule đẩy gợi ý xuống dưới (J-04); "No match" đưa người dùng sang `/suppliers/new` (J-05) | P3-B03 |
| T2 Tier agency và Commercial panel | 3 màn, 6 click | Đổi tier qua cùng luồng pending như phần còn lại | Select tier **ghi ngay**, không confirm, không người thứ hai, trong khi panel ghi "Every change needs a second person" (J-01) | P0-06 |
| T3 Trip case từ quote tới booking | 5 màn, 9 click tới yêu cầu supplier đầu; +2 click mỗi dòng supplier (7 dòng ở TC-000040) | Chọn tất cả → "Request selected" (2 click) | Không có bulk; "Generate from approved version" tắt không lý do; ba bộ hành động khác nhau (J-09, J-10, J-11) | P3-B02 |
| T4 Tài khoản ngân hàng supplier | 3 màn + drawer, 6 click + 9 trường | Currency và nước là select | Currency, nước gõ tự do "3 letters"/"2 letters" trong sản phẩm USD-only (J-13) | P0-09, P2-09 |
| T5 Audit log: ai nhập tài khoản ngân hàng | 2 màn, 5 click | Diff có nhãn người đọc | Diff hiện key và enum thô `pending → inactive` (J-15) | P3-B10 (renderer chung với CIS) |
| T6 Xem tài chính (bills, settlement, profit) | 3 trang trong 2 nhóm nav, 2 click mỗi trang | Một tên mỗi trang, chỉ USD | Một trang hai tên "Settlement" / "Agency billing"; số VND cạnh USD (J-16, J-17) | P3-B10, P0-09 |

Hiệu năng Booking tốt: DOMContentLoaded ~0,5 s, dữ liệu sẵn sàng 1,2-1,9 s; riêng dashboard CLS 0,169
([journeys/booking-staff.md](journeys/booking-staff.md) "Performance").

### 4.4 Chủ và nhân viên đại lý: CRM + Content studio ([journeys/agency-owner-agent.md](journeys/agency-owner-agent.md))

| Việc | Hiện tại | Mục tiêu | Ma sát chính | Issue |
|---|---|---|---|---|
| T1 Đăng nhập tới CRM Home (owner) | 9 bước, 6 click + 3 trường, **~27 s**, vào studio trước | 1 cửa: owner chỉ có CRM → `/home`; có cả hai → khu dùng gần nhất | Hai lựa chọn app trước khi làm việc; "Open CRM" trong nhóm gập | P3-P01 |
| T1b Đăng nhập (agent) | 8 bước, 4 click + 3 trường | Không có trang từ chối | Mỗi lần đăng nhập rơi vào "No Content studio access" | P3-P01 |
| T3 Mở pipeline và một chuyến | 3 bước, 3 click | Phản hồi ngay khi bấm, trang chuyến tải tab theo nhu cầu | Chuyến mở sau 7,1 s không có phản hồi; 19 lượt đọc mỗi lần tải | P3-P03 |
| T4 Khách gọi điện: tạo inquiry | 4 lần thử, 3 ngõ cụt; đường vòng ≥ 5 click + 6 trường; **thất bại** | "New trip" (2 click: mở drawer, lưu), e-mail tuỳ chọn, ghi đồng ý bằng lời | Không thể tạo chuyến từ trong CRM; chỉ có form công khai đòi e-mail và tick đồng ý của khách | P3-P02 |
| T5 Tìm tour AA để bán (Vietnam) | 6 bước, 6 click + 1; một phần | Kit `TourPicker` có nước, số ngày, giá "from" của agency, badge bán được | Kết quả là `<select>` trần; 2/2 tour chưa có giá trả "Something went wrong" dưới màn | P3-P05, P2-10 |
| T6 Báo giá tới "Add AA item" | 9 bước, 8 click + 2 | Thấy net agency, RRP, giá bán gợi ý, margin trước khi thêm | Hai đường báo giá trong một panel; hỏi giá bán trước khi hiện net | P3-P05 |
| T7 Trả lời tin nhắn khách | 4 bước, 3 click + cuộn 6.000 px; một phần | Inbox mọi hội thoại, pane đọc, trả lời tại chỗ | Inbox chỉ có thư chưa khớp; Messages của chuyến ở 91 % chiều cao trang | P3-P06 |
| T8 Đang dùng gói nào, giá bao nhiêu (owner) | 6 bước, 6 click; một phần | Một trang "Plan and billing" từ cả hai khu | "Plan: Core" ở CRM vs "Growth $349 … $409.50" ở studio | P3-P13 |
| S2 Studio: giá AA cho Vietnam | 3 bước, 2 click + 1 | Một nguồn giá AA | Cùng agency, cùng phút: "2 of 844" ở studio, "3 of 844" ở CRM | P3-P13 |

Điện thoại: báo giá làm được nhưng dài: trang chuyến 6.861 px (8 màn), Proposal ở 3.116 px, builder 4.543 px
([journeys/agency-owner-agent.md](journeys/agency-owner-agent.md) "Phone").

### 4.5 Khách du lịch và khách tiềm năng ([journeys/traveller.md](journeys/traveller.md))

| Việc | Hiện tại | Mục tiêu | Ma sát chính | Issue |
|---|---|---|---|---|
| J1 Tìm trek Nepal, làm thành của mình, gửi cho bạn đồng hành | 5 click desktop / 7 phone, 6 màn, ~25-30 s; planner chờ **5,4-8,8 s** tới dòng ngày đầu | ≤ 5 click; planner ≤ 2,5 s LCP; nút chính = Share | Nút chính toàn chiều rộng là ngõ cụt demo, nút làm được là pill phụ 26 px (T1); hứa "advisor" demo không có (T2); trang nước chỉ 12/81 tour (T4); điện thoại vào bản đồ bị filter che (T6) | P3-T01, P3-T02 |
| J1 người nhận link chia sẻ | 0 click, 5,0-5,4 s | Trang có tên chuyến, bản đồ, ảnh, bước tiếp | "Trip plan" chung chung, không bản đồ, không liên hệ; một điểm dừng "Everest North Base Camp, China" (T7, T3) | P3-T07, P3-T05 |
| J2 Khách tiềm năng: hiểu, tính giá, liên hệ | 6 click, 1 trang (5.683 px desktop, 10.953 px phone) | Ước tính đi theo vào e-mail; có link xem sản phẩm thật | Ước tính mất ở "Book a demo" (S1); không thấy sản phẩm thật (S2); không nói khi nào trả lời (S3) | P3-T08 |

## 5. Design system

### 5.1 Độ trưởng thành: 2,6 / 5 ([system/maturity.md](system/maturity.md) §2)

Thang: 1 ad hoc, 2 emerging, 3 defined, 4 enforced (lint/CI chặn drift), 5 measured.

| Chiều | Điểm | Bằng chứng ngắn | Cần gì để lên 4 |
|---|---|---|---|
| D1 Colour tokens | 4 | Một nguồn `core/tokens.css`, hai theme, `tokensContrast.test.mjs` fail build; nhưng 129 tên, nhiều tên theo sắc (`tokens.css:84-119`); hằng `BRAND` hex bỏ qua theme | Role tier (§5.4), lint `BRAND.` ngoài core |
| D2 Scales | 2 | `var(--aa-space/text/radius-*)` 0 lần dùng ở CIS, Booking, Partner; `fontSize:` thô CIS 2.055, Partner 1.956; hai thang radius (`tokens.ts:134` vs CSS) | Thang productive + lint giảm dần + codemod [AA-1201] |
| D3 Components | 3 | 64 component; thiếu key-value, notice, search field, text link, combobox, file drop | Đóng 12 gap |
| D4 Patterns | 2 | Không có record page, work queue, settings page, import flow, role gate, confirm-or-undo; ~4.000 dòng shell quanh `ShellFrame` 235 dòng | P1-P8 trong kit, mỗi cái một trang dùng |
| D5 Docs | 2 | Gallery + comment đầu file; không do/don't; CRM `Panel` 179 vs kit `Section` 14, Booking `Pill` 124 vs `Badge` 2 | Trang doc mỗi component trong `/admin/docs` |
| D6 Governance & lint | 3 | Bản chép giống byte, `kit.lock.json`, 10 rule + 2 staged; lint không phủ `app/_kit/**` CIS, `ui/local/**` Booking; Partner không bật `no-raw-form-control` (109 input, 67 select thô) | Phạm vi lint = mọi nơi render UI; SLA sync |
| D7 Accessibility | 3 | Test a11y kit + gate unnamed control; axe 0 lần trong CI | Sửa lỗi kit một lần; axe làm gate |
| D8 Theming & dark | 3 | Hai theme, lớp brand tenant kiểm tương phản (`brandTheme.ts:1-40`); tenant không theme mặc vàng AA | Surface roles, mặc định tenant trung tính |
| D9 Density | 2 | Một boolean `compact` mỗi bảng (`DataTable.tsx:140,405,749`); dòng Booking 88 px | `data-density` toàn app |
| D10 i18n | 3 | Kit `en`/`vi`; **Poppins không có subset vietnamese** → ạ ấ ộ ự rơi về font hệ thống | Fallback Be Vietnam Pro, một `LangSwitch` |
| D11 Formatting | 2 | Kit `Money` dùng 1 lần ở CIS, 0 ở Partner; 5 formatter tiền cục bộ ở Partner | Một luật tiền trong kit + `CurrencySelect` |
| D12 Testing & visual | 3 | `visual.yml` ở CIS, Booking, Partner; **0 `toHaveScreenshot`** dù ADR 0016 d9 yêu cầu baseline | Baseline gallery bắt buộc |
| D13 Data-viz | 1 | `SERIES_VARS` mượn màu trạng thái (`frontend/lib/deliveryRange.ts:74`); vàng 2,50:1 dưới mức 3:1 cho mark | Palette đã kiểm (§5.4) + kit `Sparkline` |
| D14 Adoption | 3 | Tỷ lệ JSX dùng kit: CIS 85 %, Booking 59 % (69 % kể wrapper), Partner 71 % | ≥ 85 % mọi app full-profile |

So với Atlassian, Carbon, Polaris, Material: AA gần ngang ở **cách quản trị màu**; chậm hai bậc ở **thang, density,
component thông báo và tài liệu** ([system/maturity.md](system/maturity.md) §3; nguồn:
https://atlassian.design/foundations/tokens/design-tokens ,
https://carbondesignsystem.com/elements/themes/overview/ ,
https://atlassian.design/components/eslint-plugin-design-system/ensure-design-token-usage/usage ).

### 5.2 Pattern còn thiếu (build một lần ở CIS canonical rồi `kit-sync`)

Chi tiết từng dòng, các ghi chú trang đòi nó và hình dạng đề xuất: [system/maturity.md](system/maturity.md) §4.

| # | Pattern | Đòi ở đâu (ví dụ) | Linear | Issue đề xuất |
|---|---|---|---|---|
| P1 | `RecordLayout` + tab History + `ActivityList` | trang chuyến CRM, trip case Booking, Tenant 360, hotel record, supplier 360 | không | P2-13 |
| P2 | `NeedsYouNow` + `KpiTile` v2 (`href`, định dạng số, delta, target, sparkline) | CIS My work, Booking dashboard, CRM Home, staff console, studio | không (M2) | P2-01 |
| P3 | `FilterBar` chế độ phone + `FilterChips` + `SegmentedControl`, state trên URL | 5 hàng filter tự làm ở CIS b3, 4 kiểu filter ở CRM b3 | không (M4) | P2-02 |
| P4 | `Tabs` v2: overflow "More", `urlParam`, `variant="links"` | tab mất khi reload (CIS b4), ARIA tab điều hướng (CRM b4) | không (M3) | P2-04 |
| P5 | `CommandPalette` + registry hành động | 4 bản sao, CIS/Booking giống 72 % | không (L4) | P4-02 |
| P6 | `useKitForm` + `SettingsPage`/`SettingsSection` | 22 component settings CRM tự dựng frame, feedback, field | không (M7) | P2-05 |
| P7 | `Callout` (notice) | CIS b2 X-4, b6 X-4; studio B1-4, B2-4 | không | P2-06 |
| P8 | `RoleGate` + `ReadOnly` + `canWrite` gồm cờ read-only | 5 kiểu "owner only" CRM; read-only được mời ghi (CIS) | không | P2-07 |
| P9 | `FactList` (key-value `dl`) | `<dt>` tự dựng trong 38 file | không | P2-11 |
| P10 | Confirm-or-undo + `ProposeDrawer`/`PendingBand` | Booking b3, b5; CRM b4, b7; studio B2-2 | không (M11 chỉ browser dialog) | P2-08 |
| P11 | `ImportFlow` + `FileDrop` | 4 drawer import hai luồng (Booking b4), CRM import, CIS Upload | không | P2-12 |
| P12 | Trường có kiểu: `Combobox`, `CurrencySelect`, `CountrySelect`, `PercentField`, `MonthDayField`, `NumberStepper`, `SearchField`, `DateField` đọc lại | dán UUID (CIS b4), text tự do (Booking b5), currency viết cứng | không | P2-09, P2-10 |
| P13 | Trạng thái load / no-match / error | DataTable "No hand-made tours yet" khi tìm không ra; lỗi đọc như rỗng | route-level [AA-1199 Q8] | P2-03, P2-06 |
| P14 | `PageHeader` v2 + `PageNotFound` | tên nav/crumb/`h1` khác nhau (CIS K-7) | `h1`/title [AA-1199 Q6] | P2-06 |
| P15 | `ButtonLink`, `TextLink`, `InlineCode` | anchor tự style (Booking b4), `linkStyle` trong 11 file CIS | không | P2-11 |
| P16 | `CenteredCard` + một hằng tên sản phẩm | hai frame "card trên nền kem" (studio b4) | không | P2-11 |
| P17 | DataTable chi tiết: header "Actions" ẩn, `groupBy`, tên region từ caption, ẩn chrome dưới một trang, loader có `role="status"` | 129 nút `empty-table-header`, 323 nút loader | chrome = Q13 (chưa có issue) | P1-07, P2-03 |
| P18 | Một app shell (`AppShell` trên `ShellFrame`) | ~4.000 dòng shell | không (L2) | P4-06 |
| P19 | `TourCard` | TripPlanner, studio Marketplace, Booking | không | P2-15 |
| P20 | Chart tokens + `Sparkline` | D13 | sparkline a11y [AA-1199 Q14] | P1-09 |

**Bốn pattern cắt ngang §3 đề xuất theo từng trang mà bảng trên chưa có** (theo ADR 0016 và luật "xây một lần trong
kit", phải làm ở CIS canonical, không làm riêng từng app; chưa có trong [system/maturity.md](system/maturity.md) §4):

- `PriceMatrix` (một dòng mỗi tour, cột nhóm pax + RRP, filter, CSV/print): Booking `/pricing/agency-tiers/tariff`,
  CRM `/aa-tariff`, studio `/portal/aa-prices` (§3.2 B5, §3.3 b4, §3.4 b1). Gắn vào P3-P13.
- `LegalDocument` (rail mục lục dính, "In brief", header phiên bản): TripPlanner `/privacy` `/terms`, site agency,
  studio `/legal/*`, CRM `/legal/terms` (§3.3 b1, §3.4 b4, §3.5 B/C). Gắn vào P3-T06.
- `AccountSwitcher` (badge "Current", tên + vai trò mỗi agency): CRM `/select-agency` và studio `/portal-access/select`.
  Gắn vào P3-P01.
- `ChangeDiff` / renderer sự kiện audit (key → nhãn, enum → chữ): CIS `/admin/platform/audit`, Booking `/audit-log`,
  CRM `/settings/access-log`. Gắn vào P3-B10.

### 5.3 Component trùng cần gộp vào kit ([system/maturity.md](system/maturity.md) §5, [system/inventory.md](system/inventory.md) §4-§7)

| Bản cục bộ | Ở đâu | Quy mô | Gộp vào | Issue |
|---|---|---|---|---|
| `PageTitle` + `Panel` | Partner `components/PageTitle.tsx:5-48` | 63 + 179 lần dùng | `PageHeader`, `Section` | P2-16a |
| Studio `Card`, `CardHead`, `StickyBar`, `CtaLink` | Partner `_kit/local/studio/StudioCard.tsx:13-72` | 33 | `Section` + footer dính, `ButtonLink` | P2-16a |
| `Pill` + `*StatusBadge` | Booking `ui/booking/StatusBadge.tsx:142` | 124 (kit `Badge` 2) | `Badge` + bảng map trạng thái | P2-16b |
| `Fact` ×3, staff `Row` ×3, `<dt>` tự dựng | Booking `_parts/DetailHeader.tsx:117`, `BillFields.tsx:21`; Partner staff; 38 file | 86+ | `FactList` | P2-11 |
| `EmptyState`/`ErrorState`/`Section`/`Field`/`Stat`/`Kpi`/`Pagination` cục bộ | CIS `_components/auditPanels.tsx:18-47`, `consoleUi.tsx`, `erasureUi.tsx`, `decisions/page.tsx:110`, … | 70 lần dùng | kit states, `Section`, `Field`, `KpiTile` | P2-16c |
| File chết `FilterBar.tsx`, `components/NavBar.tsx` | CIS | 0 importer | xoá | P2-16c |
| `DateInput`, `type="date"` | Partner `components/DateInput.tsx:16` (24 lần) | 24 + 5 file | `DateField` đọc lại | P2-09 |
| `LocaleSwitch` | Partner | 10 | `LangSwitch` | P2-16a |
| `FilterTabs`, `SavedTabs` | Partner, Booking `_parts/SavedTabs.tsx:11` | 15 | `Tabs variant="links"` | P2-04 |
| 5 formatter tiền (một có nhánh VND) | Partner `lib/ai.ts:64`, `lib/studio/*` | 5 | `Money`/`formatMoney` + setting currency | P2-14 |
| Command palette ×4 | CIS 246, Booking 216, studio 217, CRM 220 dòng | ~900 dòng | `CommandPalette` core | P4-02 |
| Shell (sidebar, topbar, bottom nav, banner view-as) | CIS, Booking, studio, `CrmShell` 357, `StaffShell` 122 | ~4.000 dòng | `AppShell` | P4-06 |
| Object style `field` cục bộ | 8 file settings CRM (`TeamAdmin.tsx:20`, `MailboxSettings.tsx:25`, …) | 8 | `Field` + `Input`/`Select` (+ `STAGED_RULES`) | P2-05, P1-04 |
| `PageError`/`PageSkeleton`/`QueryError` | Booking `ui/booking/PageState.tsx:14,39` | 13 | `RouteStates` + `LoadError` | P2-06 |
| `--bk-font-*`, `--f-mono` của site | Booking `ui/booking-tokens.css:12-15`; site `site.css:24-26` | 4 biến | `--aa-font-*` | P1-02 |

### 5.4 Hướng thị giác đích: "mực trầm, giấy ấm, vàng là chữ ký"

App nghiệp vụ theo sự tiết chế kiểu Linear/Stripe (một accent, ít mức nhấn); public site giữ lớp "Golden Hour"
expressive của TripPlanner. Vàng thương hiệu = nhận diện + nút chính; **không bao giờ** là chữ thân, trạng thái hay
màu dữ liệu đứng một mình. Tỷ lệ tương phản tính theo công thức WCAG ([system/maturity.md](system/maturity.md) §6).

**Màu (role tier, thêm làm alias của giá trị hiện có; ngày đầu không đổi hình):**

| Role token | Light | Dark | Ghi chú |
|---|---|---|---|
| `--aa-surface-page` / `-card` / `-sunken` | `#F8F6F2` / `#FFFFFF` / `#FAFAF8` | `#0F141B` / `#19212C` / `#1C242F` | text-primary 14,76 / 13,92:1 trên card |
| `--aa-surface-raised` (popover, drawer) | `#FFFFFF` + `shadow-md` | **mới** `#212B38` | 12,29:1 |
| `--aa-surface-inverse` (sidebar, tooltip) | `#1F2933` | `#141A22` | side text 9,42:1 |
| `--aa-text-primary` / `-body` / `-subtle` | `#1F2933` / `#33363D` / `#5A6270` | `#EAEEF4` / `#D4DAE2` / `#A0A8B4` | subtle 6,15 / 6,76:1 |
| `--aa-text-on-inverse-subtle` (tiêu đề nhóm nav, 12 px) | `#8A929D` | như light | 4,69:1 |
| `--aa-text-link` | `#1D4ED8` | `#8FB0F5` | 6,70 / 7,49:1 |
| `--aa-text-accent` (chữ vàng duy nhất được phép) | `#875D12` | `#F0C070` | 5,83 / 9,63:1 |
| `--aa-fill-accent` / `-hover` | `#DB9628` / **mới** `#C4841D` | `#E8A838` / `#F0B04A` | chỉ làm nền; `--aa-on-accent #1A1206` 7,42:1 |
| `--aa-border-input` (WCAG 1.4.11) | **mới** `#857E73` | **mới** `#66748A` | 3,72 / 3,42:1 |
| `--aa-warning-text` | **`#B45309`** (thay `#8F5F16` trùng sắc thương hiệu) | `#F0B04A` | 5,02:1 |
| `--aa-danger-text` / `--aa-success-text` / `--aa-info-text` | `#C20101` / `#276B4E` / `#1E40AF` | `#F2746F` / `#4FB488` / `#A5BEF7` | ≥ 6,3:1 |
| Accent mặc định của **tenant không theme** | `#35495E` (slate), on-accent `#FFFFFF` | | 9,27:1; vàng AA chỉ còn trên bề mặt AA |

**Chữ:** thang *productive* cho admin và app đại lý: `caption 12/16` (sàn), `small 13/18`, `body 14/20`, `h3 16/24`,
`h2 20/28`, `h1 24/32` (Fahkwang, một mỗi trang), `metric 28/36` (Poppins `tabular-nums`). Trọng lượng 400/500/600;
không chữ hoa giãn trong UI sản phẩm. Thang *expressive* (TripPlanner, site) giữ fluid `--aa-text-display/h1/h3` và
thêm `--aa-text-h2: clamp(1.375rem, 1.2rem + 0.8vw, 1.875rem)`. Fallback tiếng Việt:
`--aa-font-sans: var(--font-poppins), var(--font-be-vietnam-pro), system-ui, …` (chưa kiểm Poppins có `tnum`).

**Khoảng cách và bo góc:** space nền 4: `0, 2, 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 96`; `SPACE.xl` 22 → 24. Radius:
`sm 6`, `md 8`, `lg 12` (card, drawer), `xl 16` (dialog), `2xl 24`, `pill`; `rounded-card` của TripPlanner 16 → 12 là
thay đổi nhìn thấy, ship kèm ảnh trước/sau. Độ rộng: form 720, settings 880, page 1280, wide 1440.

**Density:** `<html data-density="comfortable|compact">`, mặc định trong admin settings, mỗi người tự chọn. Comfortable /
compact: hàng 40 / 32 px, padding ô 16 / 10, control 36 / 32, chữ bảng 14 / 13, khoảng section 24 / 16. Target vẫn ≥ 24 px
(WCAG 2.5.8). Đề xuất mặc định: Booking và CIS spend/jobs compact; CRM và studio comfortable.

**Data-viz (đã chạy validator, đạt cả hai theme):** categorical theo thứ tự cố định, light
`#2B6CB0 #B57A12 #D0577E #3C8A2E #6A4FC9 #008C7E #C2532D #9B3FB0`, dark
`#4F8FDB #C98C26 #E2709C #4FAF3C #8F7AE8 #1FA898 #E06B42 #BC6DD0`; biểu đồ so mọi cặp (scatter, map) tối đa 3 slot đầu.
Sequential một sắc ink blue; diverging blue ↔ brick, giữa `#E9E4DB` / `#2A3542` (chưa validate). Trạng thái trong biểu
đồ dùng role danger/warning/success/info kèm icon, không dùng slot series. Thay `SERIES_VARS`.

**Định dạng file token:** giữ `tokens.css` lúc chạy, sinh từ một `tokens.json` DTCG ba tầng (palette → role →
component), để test tương phản đọc JSON và Figma variables import được (https://www.designtokens.org/).

## 6. Lộ trình nâng cấp theo giai đoạn

Nguyên tắc thứ tự: **sửa lỗi làm mất tin cậy trước, rồi đặt guard, rồi xây pattern trong kit, rồi mới làm lại trang**.
Mọi thay đổi cắt ngang làm ở CIS canonical `frontend/app/_kit/core/` rồi `tools/kit/kit-sync.sh` (ADR 0016); mỗi PR
kit smoke 1440/390, light/dark trên cả 4 app (`skill/aa-ui-verify`). Cỡ: **S** ≤ 2 ngày, **M** 3-5 ngày, **L** 1-3 tuần
(chia lát khi làm). Danh sách issue chi tiết ở §7.

```
P0 sửa ngay ──► P1 nền tảng (token, lint, CI) ──► P2 bộ pattern kit ──► P3 làm lại từng app theo hành trình ──► P4 nâng cao
   (song song: P0-01 sync kit là điều kiện cho mọi việc kit sau)          (P3 mỗi app một lane song song)
```

### P0. Sửa ngay (đã có một phần trong AA-1199, AA-1200)

- **Mục tiêu:** hết các lỗi làm người dùng mất tin: trang 500, ghi một click không đảo ngược được, tiền ngoài USD,
  nhãn nội bộ, lỗi đọc trông như "không có gì", dấu AA trên site đại lý; và đưa AA-1199 tới Booking và Partner.
- **Việc:** P0-01 … P0-15 (15 dòng; P0-01 là bước còn lại của AA-1199, P0-09 là phần sót của AA-1191, xem §7).
- **Phụ thuộc:** P0-01 không phụ thuộc gì và mở khoá mọi PR kit sau; P0-09 cần setting enabled currencies của AA-1191
  (đã có); P0-10 mở rộng AA-1200; các confirm trong P0-06/07/08 dùng `ConfirmModal` hiện có (bản v2 là P2-08).
- **Công sức:** ~7 S + 8 S-M/M ≈ 3 tuần một lane, hoặc ~1 tuần với 3 lane (Booking, CIS, Partner + TP).
- **Xong khi:** (1) `kit.lock.json` của Booking và Partner pin cùng bản CIS có #1762; (2) 0 route trả 5xx trong smoke
  route mỗi app; (3) grep không còn mảng currency viết cứng và Dev live chỉ mời USD; (4) phiên read-only (view-as viewer)
  chụp lại các trang của P0-05 không thấy control ghi; (5) không trang nào trong §3 còn nhãn `acc1/acc2/acc3`, mã
  `AA-\d+` từ code, điểm nội bộ trên trang tenant; (6) site agency `audit-atlas-hearth` không còn favicon/vàng AA;
  (7) mọi thao tác một-click ở §1.1 ý 1 và trong P0-06/07/08 mở confirm hoặc Undo (E2E dừng ở confirm, 0 request ghi
  trước khi xác nhận); (8) test chặn API: mọi card của P0-11 hiện lỗi có Retry, 0 "all clear"; (9) 0 response 422 ở
  import add-on Booking và tìm quan hệ CRM; `/plan?tour=…` không còn "SYNTHETIC"; (10) mọi hàng
  `apps/AA-Booking/docs/figma-coverage.md` trỏ route có thật hoặc ghi "retired" có lý do (P0-15).

### P1. Nền tảng: token, thang, lint, axe/Vitals CI (AA-1201 và phần mở rộng)

- **Mục tiêu:** đưa D1, D2, D6, D7, D12, D13 lên mức 4: một role tier màu, một thang chữ/khoảng cách/bo góc, lint phủ
  mọi đường render UI và chỉ được giảm, axe và pixel baseline chặn drift, biết khi nào bản chép kit tụt sau.
- **Việc:** P1-01 … P1-11 (13 issue, codemod chia ba app).
- **Phụ thuộc:** P0-01 (để codemod chạy trên kit mới); P1-02 trước P1-03 và P1-10; P1-05 và P1-06 trước P2 (để mọi
  pattern mới có gate ngay từ đầu).
- **Công sức:** ~4-6 tuần (codemod theo vùng là phần dài, chạy song song mỗi app một lane).
- **Xong khi:** `var(--aa-space/text/radius-*)` được dùng thay giá trị thô ở vùng đã codemod và suppression của lint chữ/
  khoảng cách giảm mỗi PR; axe trong visual job của 4 app với baseline, 0 nút serious/critical **mới**; gallery có
  baseline pixel bắt buộc; warning `#B45309` và tenant mặc định slate live; Web Vitals p75 hiện trên một trang admin CIS.

### P2. Bộ pattern kit

- **Mục tiêu:** đóng 20 khoảng trống P1-P20 (§5.2) và gộp bản trùng (§5.3), để làm lại trang ở P3 chỉ còn là ghép
  pattern; D3, D4, D5, D11, D14 lên 4.
- **Việc:** P2-01 … P2-17 (19 issue). Mỗi pattern ship cùng **một trang dùng thật** (ghi trong cột Done-when) và một
  trang doc trong `/admin/docs`.
- **Phụ thuộc:** P1-02 (thang), P1-05/P1-06 (gate); P2-07 `RoleGate` và P2-08 confirm/propose trước P3 của Booking
  pricing và CRM settings; P2-13 `RecordLayout` trước P3-C07, P3-B02, P3-P03, P3-P10.
- **Công sức:** ~6-8 tuần (2 lane kit song song + lane adopt).
- **Xong khi:** mỗi pattern có ví dụ gallery + baseline + doc "used by"; tỷ lệ JSX dùng kit ≥ 85 % ở CIS, Booking,
  Partner (đo bằng script inventory, [system/inventory.md](system/inventory.md) "Method"); Partner `PageTitle`/`Panel`
  và Booking `Pill` còn 0 lần dùng.

### P3. Làm lại từng app theo hành trình

- **Mục tiêu:** mỗi hành trình ở §4 đạt cột "Mục tiêu"; điểm trung bình trang mỗi app ≥ 3,5, không trang nào < 2,5.
- **Việc:** CIS P3-C01 … C13 (13), Booking P3-B01 … B10 (10), CRM + studio P3-P01 … P15 (15), TripPlanner + site
  P3-T01 … T08 (8): 46 issue. Thứ tự trong mỗi app theo hành trình tốn nhiều click nhất trước (CRM T4 New trip, Booking
  T1 Price setup, CIS T1 kiểm buổi sáng, TripPlanner J1).
- **Phụ thuộc:** P2 tương ứng; vài việc cần API nhỏ: open-items (P3-C01), member-created trip `POST /trips` (P3-P02),
  quote preview GET (P3-P05), rewrite run job (P3-C05).
- **Công sức:** ~3-4 tháng với 3-4 lane song song (mỗi app một lane, theo luật RAM khi chạy Kiro).
- **Xong khi:** chạy lại script hành trình của đợt này (cùng danh tính, cùng trang) và đạt số click/thời gian ở §4;
  chấm lại trang theo cùng 10 tiêu chí; Booking cập nhật `apps/AA-Booking/docs/figma-coverage.md` cho mọi màn Figma đã chạm,
  và **không frame Figma nào mất màn** khi gộp/bỏ route (ví dụ `/proposals`; 9 trang Pricing không có frame Figma,
  [pages/booking-admin--b5-pricing.md](pages/booking-admin--b5-pricing.md) "Every Figma screen"). Mục tiêu §4 chưa có
  số (T2 tech lead, T2b content, T4/T5 booking) được đo dạng pass/fail bằng script hành trình; các hành trình ở §2.3
  "Hành trình chưa đi" phải có số hiện tại trước khi issue P3 của app đó được tạo.

### P4. Nâng cao

- **Mục tiêu:** năng suất cho người dùng thạo và cá nhân hoá: saved view lưu server, command palette có registry
  hành động, phím tắt, density, một app shell, token DTCG, và đo UX bằng người khi có đại lý pilot.
- **Việc:** P4-01 … P4-08 (8 issue).
- **Phụ thuộc:** P2 (Tabs/Filter trên URL là điều kiện của saved view), P1-01 (role tier cho DTCG), P2-13/P3 (shell
  chung sau khi trang đã dùng pattern).
- **Công sức:** ~6-8 tuần.
- **Xong khi:** cùng một palette (⌘/Ctrl K) và một shell ở 4 app; saved view chia sẻ được bằng link; density đổi được
  trong admin và từng người; SUS ≥ 68 ở vòng test đầu với đại lý pilot (chỉ đo được khi có đại lý pilot; trước đó
  thước đo thay thế là bảng click/thời gian §4 tự sinh bởi P4-08 không xấu đi giữa hai release).

## 7. Danh sách issue đề xuất (chưa tạo Linear)

Chỉ là đề xuất; theo luật Linear gói Free, nên tạo theo từng giai đoạn khi bắt đầu giai đoạn đó, gom thành ít issue
hơn nếu cần. Cột "Linear" ghi issue sẵn có mà dòng đó thuộc về hoặc mở rộng, theo ba nghĩa (kiểm Linear 01/12):

- **"= AA-xxxx"**: dòng nằm trong scope/Done-when của issue đang mở, **không tạo issue mới**, chỉ thêm bằng chứng vào
  issue đó: P0-01 (AA-1199 Done-when "app PRs live on Dev for … Booking admin, CRM web"), P1-02, P1-05, P1-10a/b/c
  (AA-1201 scope 1-5).
- **"sót của AA-xxxx (Done)"**: issue đã đóng nhưng Dev vẫn sai; mở issue follow-up nhỏ trích issue cũ: P0-09 (AA-1191
  "USD only … hide VND across CIS, Booking and Partner", Done; VND vẫn live ở Booking agency billing và proposals).
- **"liên quan AA-xxxx"**: issue đang mở chạm cùng màn; làm sau hoặc gộp vào khi issue đó merge, tránh sửa chồng:
  AA-1189 và AA-1158 (Commercial panel, maker-checker có business owner tự duyệt), AA-1148 và AA-1181 (Content workspace),
  AA-1154 (CIS admin assistant đọc cùng nguồn open-items).

**Lát quá lớn:** các dòng cỡ **L** (1-3 tuần) chưa phải một lát Linear; khi tạo, chia theo gợi ý "chia:" ở cột Phạm
vi (mỗi lát ~1 PR hoặc nhóm PR nhỏ, một repo). Dòng chạm nhiều repo (P0-09, P0-10, P1-04, P1-05) nên tách một lát mỗi
repo nếu không ship trong một wave.

**Số lượng theo giai đoạn:** P0 = 15 · P1 = 13 · P2 = 19 · P3 = 46 (CIS 13, Booking 10, CRM + studio 15, TripPlanner +
site 8) · P4 = 8 · **tổng 101 dòng**; trừ 5 dòng "=" của AA-1199/AA-1201, còn **96 issue mới** trước khi chia các dòng L.

### 7.1 P0 sửa ngay (15)

| ID | Title | Phạm vi | Done when | App | Cỡ | Linear |
|---|---|---|---|---|---|---|
| P0-01 | Sync the AA-1199 kit release into Booking and Partner | Bump `kit.lock.json` từ `fee08073` lên bản có #1762, `kit-sync`, smoke | Hai pin bằng canonical; focus ring hai tông và tiêu đề nhóm nav 12 px live trên Booking và portal; visual job xanh | Booking, Partner | S | = AA-1199 (bước Done-when còn lại, không tạo issue) |
| P0-02 | Booking: retire the rate-sheet placeholder route that returns HTTP 500 | Xoá `suppliers/rate-sheets/[id]` + page rule `rbac.ts:100`, redirect; test cấm server `page.tsx` import `useT/useLang/useFormat`; smoke 5xx | `/suppliers/rate-sheets/x` → `/suppliers`; test đỏ khi thêm lại import | Booking | S | mới |
| P0-03 | Booking: fix the supplier list limit that breaks activity import and departure costs | `ActivityImportDrawer.tsx:82-85`, `finance/_parts/DeparturesTab.tsx:460` theo cap API `le=100` (hoặc phân trang), lỗi hiện ra | Drawer import liệt kê supplier, 0 response 422 | Booking | S | mới |
| P0-04 | Booking: lock frozen proposal drafts and refuse unknown agencies on the Commercial panel | `proposals/[n]/page.tsx:542,556` tắt theo `!editable`; `CommercialView.tsx:127` hiện not-found | E2E: 0 input bật dưới banner read-only; id lạ ra trang not found | Booking | S | mới (phần Commercial: liên quan AA-1189, In Review) |
| P0-05 | CIS: hide write controls from read-only sessions | `canWrite` của identity hook gồm cờ read-only; Tenants, Reports, Staff "Check now", Alerts recipients (cả API `admin_alert_recipients.py:92`), Compliance refresh, Settings save, editor Content workspace | Ảnh view-as viewer từng trang không còn control ghi; API recipients trả 403 cho read-only | CIS | S-M | mới (mở rộng lượt đầu #15) |
| P0-06 | Booking: confirm irreversible writes and send tier changes through maker-checker | Issue invoice + Remove line, desk Accept, add-on Retire/Back to draft có confirm nêu đối tượng; tier select → pending như rate card (J-01), giữ luật business owner tự duyệt có cờ `owner_self_approved` của AA-1158/AA-1189 | Không thao tác nào trong danh sách ghi bằng một click; tier đổi chỉ sau người thứ hai duyệt hoặc business owner tự duyệt có cờ | Booking | M | mới (liên quan AA-1158, AA-1189) |
| P0-07 | CIS: confirm one-click state changes and remove browser prompts on load | Pill trạng thái tenant (confirm + lý do), Set inactive, Reject ảnh (Undo), bỏ `prompt()` tên reviewer (dùng danh tính Cognito), lý do Unlock trong modal | Lint `no-native-dialog` 0 vi phạm ở các file này; Review mở không có prompt | CIS | S-M | mới (README M11; editor Unlock: liên quan AA-1148/AA-1181) |
| P0-08 | CRM and studio: confirm or undo money, legal and delete actions | Duyệt/từ chối hoàn tiền, publish agreement, archive client (Undo), xoá ở settings, đổi vai trò team, studio Publish, "Request rewrite" hiện quota | Danh sách thao tác trong CRM b4 X-1, b6 X-3, b7 X-1, studio B1-2/B2-2 đều có confirm hoặc Undo | CRM, studio | M | mới |
| P0-09 | Enforce USD-only from the enabled-currencies setting in every currency control | Một `useEnabledCurrencies()` mỗi app đọc setting AA-1191; Booking calculator/tariff/commercial/proposals/agency billing, CIS Reference prices, CRM Money và Settings | Dev live chỉ mời USD; draft VND được gắn cờ hoặc ẩn theo setting; grep 0 mảng currency viết cứng | Booking, CIS, CRM | M | sót của AA-1191 (Done) |
| P0-10 | Remove internal labels from staff and tenant screens | `acc1/2/3` → account id (AI gateway, Spend, Usage); `stripIssueIds` cho Docs reader và drawer Reports, mở rộng mã phiên/Jira key; ẩn drill tổng hợp; bỏ badge SCORE ở studio; tên thay UUID ở staff console | Copy guard `check-kit-copy.mjs` bắt các mẫu trên; ảnh lại các trang không còn nhãn | CIS, studio, CRM | M | mở rộng AA-1200 |
| P0-11 | CRM and studio: failed reads never look empty or all clear | Card-level error có Retry ở Home, Grow, Settings, Travelling, AI voices, studio Account; thiếu key copy làm CI đỏ | Chặn API trong test: mọi card hiện lỗi, không "all clear"; 0 key copy trống | CRM, studio | S-M | mới |
| P0-12 | CRM: fix adding a relationship and style the rate-limited page | Sửa luồng b3 X-3; trang 429 là HTML có thương hiệu (edge/Infra) | Thêm quan hệ thành công trên Dev; 429 không còn JSON thô | CRM, Infra | S | mới |
| P0-13 | TripPlanner: traveller trip trust fixes | Loại mục synthetic khỏi view traveller (view `catalog.*` của CIS), "Getting there" suy từ điểm đầu, ô số ngày gõ được (khoảng từ settings) | Chuyến `/plan?tour=…` không còn "SYNTHETIC"; Huế không ra Siem Reap; gõ "12" được | TP, CIS | S-M | mới (gần Q2) |
| P0-14 | TripPlanner agency site: no Adventure Asia marks or gold on agency pages | Favicon, motif núi, shell 404/error, accent mặc định slate khi tenant không theme | Ảnh `audit-atlas-hearth` light/dark không còn dấu/vàng AA | Kit (`brandTheme.ts` ở CIS canonical, rồi sync) + TP | S | mới |
| P0-15 | Booking: make the Figma coverage matrix true again | Hàng trỏ route đã bỏ (`/customers` 8, `/billing/invoices/[number]` 3, `/billing/payments/[ref]` 1, Send proposal, `?tab=billing`) ghi "retired" + lý do (root ADR 0019); frame `ADD NEW TRIP 8.png` trỏ `/cases/new` không có trang (`figma-coverage.md:41`) và page rule treo `rbac.ts:86`: build hoặc ghi replaced-by; test so cột route với `git ls-tree` | Mọi hàng trỏ route có thật hoặc có trạng thái retired/replaced-by; 0 page rule không có trang | Booking | S | mới (lượt đầu F13/Q17; [inventory/booking-admin.md](inventory/booking-admin.md) I2, I8; [pages/booking-admin--b2-sales-trip-cases-and-proposals.md](pages/booking-admin--b2-sales-trip-cases-and-proposals.md) "Figma coverage") |

### 7.2 P1 nền tảng (13)

| ID | Title | Phạm vi | Done when | App | Cỡ | Linear |
|---|---|---|---|---|---|---|
| P1-01 | Add role-tier colour tokens and lint brand hex outside the kit | Alias role §5.4, warning `#B45309`, 4 giá trị mới, cặp mới trong `tokensContrast.test.mjs`, lint `BRAND.` ngoài core | Test tương phản xanh với bảng role; 0 `BRAND.` ngoài core | Kit (mọi app) | M | mới |
| P1-02 | Ship the productive type scale and one space and radius scale | Token §5.4; `TYPE/SPACE/RADIUS` trong `tokens.ts` khớp CSS; `--aa-text-h2`; bỏ `--bk-font-*` | Một bảng radius; `SPACE.xl` = 24; gallery hiện thang | Kit | M | = AA-1201 (scope 1-2) |
| P1-03 | Lint raw font size and spacing with a shrinking baseline, plus native dialogs, date inputs and literal currency lists | Rule mới trong `core/eslint-kit.mjs`, suppression chỉ được giảm | CI đỏ khi thêm vi phạm mới; số suppression in ra mỗi PR | Kit | M | `no-raw-font-size` = AA-1201 scope 3; khoảng cách, dialog, ngày, currency: mới |
| P1-04 | Extend kit lint to every path that renders UI | CIS `app/_kit/**` + `components/`, Booking `ui/local/**`, Partner bật `STAGED_RULES` | Ba `eslint.config.mjs` phủ các đường trên; suppression ban đầu ghi lại | CIS, Booking, Partner | S-M | mới |
| P1-05 | Gate axe in the visual job and report Web Vitals | axe Playwright 1440/390 hai theme, baseline mỗi app; hook kit gửi Vitals tới trang observability CIS | 0 nút serious/critical mới qua gate; p75 LCP/INP/CLS hiện trong admin | Mọi app | M | = AA-1201 (scope 4-5; baseline "0 nút mới" là phần thêm) |
| P1-06 | Require pixel baselines for the kit gallery | `toHaveScreenshot` theo component × trạng thái × theme (ADR 0016 d9) | PR kit đổi hình phải cập nhật baseline có review | Kit | M | mới |
| P1-07 | Fix kit-level accessibility defects | Loader DataTable `role="status"`, header "Actions" ẩn, toggle `NavGroup` ≥ 24 px, `NavItem` là `Link`, label-in-name, biểu đồ trang trí ra khỏi tab order | axe: 0 nút `aria-prohibited-attr`, `empty-table-header`, `target-size`, `label-content-name-mismatch` từ kit | Kit | S | mở rộng AA-1199 (Q4, Q14) |
| P1-08 | Add a Vietnamese glyph fallback to the kit font stack | Be Vietnam Pro subset vietnamese trong `core/fonts.ts`, `--aa-font-sans` | Ảnh một trang VI: dấu hiển thị cùng họ font | Kit | S | mới |
| P1-09 | Add validated chart tokens and a kit Sparkline | Palette §5.4, thay `SERIES_VARS` (`lib/deliveryRange.ts:74`), chart chrome vào core | Delivery và Overview dùng token; sparkline `aria-hidden` + tóm tắt chữ | Kit, CIS | S-M | mới (sparkline: AA-1199 Q14) |
| P1-10a | Codemod CIS to the type and space scales by area | Shell → bảng → trang, mỗi PR giảm suppression | Suppression chữ/khoảng cách CIS = 0 | CIS | L (chia theo vùng: shell, bảng, từng nhóm nav) | = AA-1201 (scope 3, codemod) |
| P1-10b | Codemod Booking to the type and space scales | 696 `text-[Npx]` về token Tailwind | Suppression Booking = 0 | Booking | L (chia theo vùng) | = AA-1201 (scope 3, codemod) |
| P1-10c | Codemod Partner (CRM and studio) to the type and space scales | 1.956 `fontSize:` về token | Suppression Partner = 0 | Partner | L (chia: CRM, studio) | = AA-1201 (scope 3, codemod) |
| P1-11 | Warn when a kit consumer falls behind | Workflow `kit-consumers` báo khi pin chậm > 2 ngày làm việc so với bản kit phát hành | Có cảnh báo khi pin cũ; SLA ghi trong ADR 0016 | Kit, CI | S | mới |

### 7.3 P2 bộ pattern kit (19)

| ID | Title | Phạm vi | Done when (gồm trang dùng đầu tiên) | App | Cỡ | Linear |
|---|---|---|---|---|---|---|
| P2-01 | Add NeedsYouNow and KpiTile v2 | Dải mục khác 0 (số, tuổi cũ nhất, một hành động); `KpiTile` có `href`, định dạng số, delta, target (sửa trong admin), sparkline, giữ chỗ skeleton | Booking dashboard dùng; CLS < 0,1 | Kit, Booking | M | mới (README M2) |
| P2-02 | Add FilterBar phone mode, FilterChips and SegmentedControl with URL state | Sheet "Filters (n)" dưới 768 px, chip đang bật + "Clear filters" tông trung tính | CIS Upload và Master content dùng; 0 `select-name` critical | Kit, CIS | M | mới (M4) |
| P2-03 | Extend DataTable with no-match state, groupBy, phone card template and light chrome | `filtered` + `noMatchTitle`, `groupBy`, meta `priority`, ẩn pager/column picker dưới một trang, region đặt tên theo caption | Content workspace "no match" đúng; Booking cases ≤ 4 trường trên điện thoại | Kit | M | mới (Q13, M4) |
| P2-04 | Add Tabs v2 with overflow, URL param and link variant | "More", `urlParam`, `variant="links"` (`nav` + `aria-current`) | CIS Places/Photos giữ tab khi reload; gộp `FilterTabs`, `SavedTabs` | Kit | S-M | mới (M3) |
| P2-05 | Add a kit form hook and SettingsPage/SettingsSection | `useKitForm` (validate on blur, focus lỗi đầu, chặn rời trang), frame độ rộng cố định, footer dính một Save | CRM Settings › Team và Mailbox dùng; 0 object `field` cục bộ ở hai file đó | Kit, CRM | M | mới (M7) |
| P2-06 | Add Callout, LoadError, PageHeader v2 and PageNotFound | Notice có tone/role; lỗi mức card có Retry; tiêu đề lấy từ IA, `back`, một hằng tên sản phẩm; 404 có `h1` + đường về | Nav, crumb, `h1` cùng tên ở CIS batch 4; Booking 404 có `h1` | Kit | M | một phần AA-1199 Q6/Q8 |
| P2-07 | Add RoleGate and read-only rendering | Trạng thái khoá (ai đổi được, "Ask the owner"), giá trị disabled cho trang đọc được | Studio và CRM settings: một kiểu "owner only" | Kit, Partner | S-M | mới |
| P2-08 | Add ConfirmModal v2, undoable toast and ProposeDrawer with PendingBand | Confirm nêu đối tượng + hậu quả; `undoableToast()`; drawer đề xuất (lý do, ai duyệt) | Booking pricing: 5 kiểu maker-checker → 1 | Kit, Booking | M | mới (M11) |
| P2-09 | Add typed fields: DateField read-back, CurrencySelect, CountrySelect | `DateField` đọc lại theo locale + sửa nút tách ở canonical `_kit/core/DateField.tsx` (thấy ở bản chép Booking `ui/core/DateField.tsx:113,140`), rồi sync; select theo setting | 0 `type="date"`; CRM settings Travel dùng CountrySelect | Kit | S-M | mới (Q12, M7) |
| P2-10 | Add async Combobox, TourPicker and number fields | `Combobox`, `TourPicker` (nước, ngày, giá "from", badge bán được), `NumberStepper`, `PercentField`, `MonthDayField`, `SearchField` | CIS chọn tour không còn dán UUID; Booking policy dùng field có kiểu | Kit | M | mới |
| P2-11 | Add FactList, the link family and CenteredCard | `FactList` (mono, copy, read-only), `ButtonLink`, `TextLink`, `InlineCode`, `CenteredCard` có slot logo | Booking `Fact` ×3 và staff `Row` ×3 về 0 | Kit | S-M | mới |
| P2-12 | Add ImportFlow and FileDrop | Template → drop → Check (dry run) → lỗi theo sheet/dòng → Import | CRM Settings › Import và một drawer import Booking dùng | Kit | M | mới |
| P2-13 | Add RecordLayout with a History tab and ActivityList | Trái dữ kiện, giữa tab URL, phải người/task/tag; History dùng chung; `ActivityList` có `limit` + "Open in audit log" | Booking supplier detail dùng (activity ≤ 5 dòng) | Kit | L (chia: a. `RecordLayout`; b. History tab + `ActivityList`) | mới (L3) |
| P2-14 | Add one money rule and fold local formatters | Nguyên đô trong ô, cent trong bảng, dưới cent chỉ khi có đơn vị; lint `toFixed`/`toLocaleString` trên tiền | CIS Spend một độ chính xác; Partner 5 formatter → 0 | Kit, CIS, Partner | S-M | mới |
| P2-15 | Add a shared TourCard | Ảnh, độ dài, giá "from" USD, badge chính sách, không điểm nội bộ | TripPlanner và studio Marketplace dùng | Kit, TP, studio | M | mới |
| P2-16a | Fold Partner local frames into the kit | `PageTitle`, `Panel`, studio `Card`/`StickyBar`/`CtaLink`, `LocaleSwitch` | 0 lần dùng các bản cục bộ | Partner | M | mới |
| P2-16b | Fold Booking Pill and status badges into kit Badge | `Badge` tone `orange` + bảng map trạng thái | `Pill` 0 lần dùng | Booking | M | mới |
| P2-16c | Fold CIS shadow components and delete dead files | `auditPanels`, `consoleUi`, `erasureUi`, `costOpsUi`…; xoá `FilterBar.tsx`, `components/NavBar.tsx` | 70 lần dùng cục bộ → 0 | CIS | S-M | mới |
| P2-17 | Publish kit documentation pages with generated usage | Một trang `/admin/docs` mỗi component/pattern: ví dụ, props, Do/Don't, a11y, "used by" sinh từ script inventory | Trang UI kit có Foundations + mục lục; mỗi pattern P2 có trang | Kit, CIS | M | mới |

### 7.4 P3 làm lại từng app theo hành trình (46)

**CIS (13)**

| ID | Title | Phạm vi | Done when | Cỡ | Linear |
|---|---|---|---|---|---|
| P3-C01 | CIS: one open-items source behind My work, the bell and Alerts | API open-items; My work thành danh sách gọn với SLA mỗi hàng đợi trong Platform settings; chuông có link | T1 tech lead: một con số trên mọi bề mặt; 3 click | M | mới (liên quan AA-1154: assistant đọc cùng nguồn) |
| P3-C02 | CIS: Ecosystem status in three tabs and App health as a drawer | Now / Trends / Reference; drawer app dùng chung; `/` một bước theo vai trò | Overview "Now" vừa một màn 1440 | M | mới (M9) |
| P3-C03 | CIS: keep the requested page through sign-in | `next` qua PKCE state tới callback (`proxy.ts:135,143`, `lib/cognitoRoutes.ts:87`) | Deep link sau đăng nhập mở đúng trang | S | mới |
| P3-C04 | CIS: review inbox with a shared ReviewPanel | Review Queue, Compliance, Supply copy, editor tour; policy-held không `retryable`, không Regenerate | T2 content: 3 click, lý do bằng chữ; J/K | L (chia: a. kit `ReviewPanel` + Review Queue; b. Compliance + Supply copy; c. editor tour) | mới (c: liên quan AA-1148/AA-1181) |
| P3-C05 | CIS: server-side rewrite run composer with cost and time estimate | Wave/job phía server, cap và concurrency từ settings | Đóng tab không dừng run; thanh hiện ~$ và ~phút | L (chia: a. job rewrite phía server + cap từ settings; b. UI composer) | mới |
| P3-C06 | CIS: Import tours page with ImportFlow and limits from settings | Upload chỉ import; danh sách "ready for rewrite" sang trang Rewrite | 50 MB / 50 tour / 1-500 là setting | M | mới |
| P3-C07 | CIS: tenant accounts list and Tenant 360 on RecordLayout | Tab trạng thái, cột Usage vs quota, menu hàng; Tenant 360 năm tab | Tenant đầu tiên trên màn đầu ở 390 | M | mới (M3) |
| P3-C08 | CIS: Tenant QA as one Pieces workspace with a gate pivot | Bỏ bảng Trace riêng, Review log một filter bar, slate phân trang server | Slate < 100 KB mỗi trang; filter lên URL | M | mới |
| P3-C09 | CIS: spend and AI gateway answer "is spend OK" in one strip | Dải budget health có tên kỳ, Statement mở tháng đã đóng, AI gateway 5 tab, caps TripPlanner sang Budgets | T4/T5 tech lead: cảnh báo chuông đối chiếu được trong UI | M | mới (M10) |
| P3-C10 | CIS: Platform operations views | Alerts on-call, Audit event log, Staff directory trước, ma trận Roles accessible, drawer job "why / next", mặc định checker khác người đề xuất | T2/T3 tech lead đạt mục tiêu §4.1; Roles 0 `aria-prohibited-attr` | L (chia: a. Alerts on-call + Audit event log; b. Staff directory + Roles matrix; c. drawer job + checker mặc định) | mới |
| P3-C11 | CIS: catalogue work queues | Places validity, Place cards bulk, Photos coverage, Reference prices triage, Data coverage gaps-first | Mỗi trang mở bằng hàng đợi có đếm; T4/T5 content đạt | L (chia: a. Places + Place cards; b. Photos; c. Reference prices + Data coverage) | mới |
| P3-C12 | CIS: move hard-coded limits into Platform settings | Data coverage limits, độ dài lý do, cap recipients, ngưỡng lỗi Usage 5 %, ngưỡng đỏ Delivery, giới hạn Upload | Grep các hằng ở §3.1 không còn trong code trang | M | mới |
| P3-C13 | CIS: docs reader mode and a two-pane API reference | Đọc ~72ch, TOC phải, gộp EN/VI; API `?op=`, capability RBAC | Thân bài Docs bắt đầu trong màn đầu 1440 | M | mới |

**Booking (10)**

| ID | Title | Phạm vi | Done when | Cỡ | Linear |
|---|---|---|---|---|---|
| P3-B01 | Booking: dashboard with NeedsYouNow and one ready-to-sell vocabulary | Một từ vựng "Ready to make sellable" (`lib/myWork.ts:254`), "of 844 served (49 not served)" | CLS < 0,1; không còn hai số gần nghĩa | S-M | mới (M2) |
| P3-B02 | Booking: B2B case workspace with a next-step action and bulk supplier requests | Một primary theo trạng thái, tiến độ theo kênh, Activity có nhãn, chọn nhiều → "Request selected" | T3 booking: +0 click mỗi dòng supplier | M | mới |
| P3-B03 | Booking: pricing home that absorbs Readiness and keeps the drawer in place | Rail bước lọc bảng, chọn/tạo hotel trong sheet, `?tour=&tab=`, gom block lines (J-04, J-05) | T1 booking: 0 lần rời drawer | L (chia: a. drawer trong URL + gom block lines; b. chọn/tạo hotel trong sheet; c. gộp Readiness) | mới (M6) |
| P3-B04 | Booking: pricing policy as a settings page with typed editors | Rail 13 section, editor theo kiểu, "Planned" gập; Seasons timeline năm; Holiday "Copy last year" | Policy < 4.000 px ở 1440; 0 text tự do cho giá trị có kiểu | M | mới |
| P3-B05 | Booking: agency billing work queue and invoice document page | Dải đếm làm filter, Issue hàng loạt có confirm, trang hoá đơn như PDF + rail trạng thái tiền | Người duyệt và thời gian duyệt hiện trên hoá đơn đã trả | M | mới |
| P3-B06 | Booking: B2B desk inbox for what agencies wait on | Sắp theo hạn, pane chi tiết, trạng thái "service date passed" | Accept có confirm/Undo; Agency bookings sang trang riêng | M | mới |
| P3-B07 | Booking: departures capacity timeline and trip-checks readiness board | Timeline có role grid; checks theo case, quá hạn chỉ cho trip chưa đi | Overdue không đếm trip đã đi hoặc B2C đã đóng | M | mới |
| P3-B08 | Booking: supply records (supplier 360, hotels, services, add-ons) | Dải sẵn sàng, hotel table-first + `/hotels/[code]`, cột Sellable | Hotel drawer ≤ một màn; activity ≤ 5 dòng | L (chia: a. supplier 360 + form; b. hotels table + `/hotels/[code]`; c. services + add-ons) | mới |
| P3-B09 | Booking: sell-ready trip plan list and Booking-first plan detail | Segmented Sellable/Ready to price/…; tab Selling trước | 840 "Not for sale" không còn là mặc định | M | mới |
| P3-B10 | Booking: navigation, page names and audit labels | Nhóm Pricing, một tên mỗi trang (Settlement/Agency billing), `ChangeDiff` kit có nhãn (§5.2 ghi chú), cập nhật hàng `apps/AA-Booking/docs/figma-coverage.md` của trang đổi tên (ma trận cũ sửa ở P0-15) | Nav, crumb, `h1` trùng tên; diff không còn key thô | S-M | mới (M5) |

**CRM + Content studio (15)**

| ID | Title | Phạm vi | Done when | Cỡ | Linear |
|---|---|---|---|---|---|
| P3-P01 | Partner: one door and one agency chooser | `/` theo người (`proxy.ts:198,339`), chooser là kit `AccountSwitcher` dùng chung CRM/studio (§5.2 ghi chú) | T1 owner ≤ 3 click; agent không gặp trang từ chối | S-M | mới |
| P3-P02 | CRM: member-created trips with a New trip drawer | `POST /trips`, nguồn phone/walk-in/e-mail, e-mail tuỳ chọn, ghi đồng ý bằng lời | T4 agency: 2 click, không dùng form công khai | M | mới |
| P3-P03 | CRM: trip workspace on RecordLayout with a stage stepper and lazy tabs | Một primary đi tới, More cho lùi/huỷ/xoá; tab tải khi mở (19 → ≤ 6 lượt đọc lúc mở) | Trang chuyến ≤ 2 màn ở 1440; 1 primary | L (chia: a. header + stepper + một primary; b. tab tải khi mở) | mới (L3) |
| P3-P04 | CRM: pipeline board that works without a mouse | "Move to" trên card, List view, tổng USD cột, cột rỗng gập | WCAG 2.5.7 đạt; 7 stage thấy được ở 1440 | M | mới (M8) |
| P3-P05 | CRM: proposal builder with TourPicker and agency net before Add AA item | Net agency, RRP, giá gợi ý, margin; map `aa_product_not_found` (`lib/builder.ts:203-228`) | T5/T6 agency: không còn "Something went wrong" | M | mới |
| P3-P06 | CRM: inbox of all conversations with a reading pane | Needs reply, trả lời tại chỗ, Match ba kết quả | T7 agency: 0 cuộn trang chuyến | M | mới |
| P3-P07 | CRM: Money worklists | Receivables có tuổi nợ, ledger nhóm theo trip, "My account with AA", commissions drawer, partners tab | Mọi quyết định tiền qua confirm; `/aa-bookings` không tràn ở 390 | M | mới |
| P3-P08 | CRM: two-pane settings layout and Money settings split | Dùng kit `SettingsPage` (P2-05), không layout riêng CRM; sub-nav settings dính, Payments tách 4 trang một Save | Không trang settings nào > 1 nút Save mỗi section | M | mới |
| P3-P09 | CRM: Data and privacy hub and access log defaults | Ba card Requests/Trash/Exports, trang con; access log ẩn lượt đọc thường lệ | `/settings/data` 0 `select-name`; không "UNDEFINED" | M | mới |
| P3-P10 | CRM: client directory and client record page | DataTable + New client drawer; hồ sơ RecordLayout, Archive có Undo | Edit hiện giá trị hiện có; Reveal giữ focus | M | mới |
| P3-P11 | Studio: role-aware UI for owner, editor and viewer | Đọc vai trò ở mọi trang ghi, map `studio_role_forbidden` thành câu người đọc | Viewer mô phỏng không thấy nút ghi; 0 mã máy trên màn | M | mới |
| P3-P12 | Studio: Create workspace and Publish inside My Content | Gộp Social/Article/Write; Publish thành trạng thái + hành động trong My Content | Một danh sách piece; `/portal/create/write` là deep link | M | mới |
| P3-P13 | Partner: one Plan and billing page and one AA price source | Một tên gói, giá theo dòng, cùng nguồn giá AA cho CRM và studio, hiển thị qua kit `PriceMatrix` (§5.2 ghi chú) | T8 và S2 agency: một câu trả lời | M | mới (liên quan AA-1189 scope 1: trang AA prices của studio) |
| P3-P14 | CRM staff console: Today page, ops queue with names, local time | NeedsYouNow, tên tour + ngày thay id, giờ theo múi giờ của người xem (không cố định UTC hay Việt Nam), break-glass mặc định ngắn (thời lượng mặc định và tối đa là setting, hôm nay hằng 15-60 phút) | 0 UUID làm tiêu đề | M | mới |
| P3-P15 | CRM: thresholds and targets into settings | Ngưỡng pipeline/task, mức cảnh báo AI, khung giờ gọi, cửa sổ staff (b2 X-4, b3 X-4, b5 X-2, b7 X-6, b8 X-3) | Grep các hằng đó không còn trong code trang | M | mới |

**TripPlanner + trang thương mại (8)**

| ID | Title | Phạm vi | Done when | Cỡ | Linear |
|---|---|---|---|---|---|
| P3-T01 | TripPlanner: planner end actions | Share là primary trên AA demo, điện thoại mở tab chuyến, quay lại thấy chuyến trên bản đồ (T1, T6, T8) | J1 ≤ 5 click phone | S-M | mới (M12b) |
| P3-T02 | TripPlanner: full country tour list with filters | `TourGrid` + chip (độ dài, hoạt động, tháng), sort, phân trang | `/destinations/nepal` hiện đủ 81 tour | M | mới |
| P3-T03 | TripPlanner: agency start view and agency-scoped planner | Trang đầu agency (tên, logo, tour), bản đồ giới hạn nước của agency | Tour agency trên màn đầu `/{slug}/plan` | M | mới |
| P3-T04 | TripPlanner: agency lead form and agency tour page | Nhãn thật, lỗi chữ; tour agency qua `TourDetailView` chế độ agency | 0 `definition-list`; lỗi form đọc được bằng screen reader | M | mới |
| P3-T05 | CIS and TripPlanner: traveller content trust | Lọc dòng tiêu đề trong Included, kiểm điểm dừng sai nước, ảnh fallback tuyển chọn, danh sách featured trong admin CIS | Không còn "Included:" ở đầu danh sách; ô phủ ảnh trên My work | M | mới (L6) |
| P3-T06 | TripPlanner and studio: legal centre layout with a generated AI section | Kit `LegalDocument` một lần ở canonical (§5.2 ghi chú), dùng ở TripPlanner, site agency, studio `/legal/*`, CRM `/legal/terms`; mục lục dính, "In brief", phần AI sinh từ AI Use Register | Privacy/Terms khớp sản phẩm hiện tại | M | mới |
| P3-T07 | TripPlanner: shared trip page with name, map, preview image and agency CTA | `h1` tên chuyến, bản đồ tĩnh, og:image, giữ chỗ | CLS < 0,1; người nhận có một bước tiếp | M | mới |
| P3-T08 | Commercial site: pricing configurator and estimate in the demo e-mail | Một configurator, mailto mang ước tính, "reply within N days" và giá từ `apps/AA-Website/content/*.json` (site tĩnh S3, không có admin settings; build đã đọc `content/pricing.json`), footer có link | J2: ước tính có trong e-mail | M | mới (M14) |

### 7.5 P4 nâng cao (8)

| ID | Title | Phạm vi | Done when | App | Cỡ | Linear |
|---|---|---|---|---|---|---|
| P4-01 | Server-side saved views, personal and team | Lưu server, chia sẻ bằng link, dùng chung DataTable | Một view lưu ở CIS mở được bằng link ở máy khác | Kit + BE | L | mới (L4) |
| P4-02 | One CommandPalette with an action registry | Gộp 4 palette; app đăng ký nguồn tìm và hành động theo vai trò | 0 palette cục bộ; "New trip", "Retry job" chạy từ palette | Kit | L | mới (L4) |
| P4-03 | Keyboard shortcut registry and help overlay | Registry, `?` overlay, J/K/A/R ở hàng đợi review | `?` mở danh sách phím ở 4 app | Kit | M | mới |
| P4-04 | App-wide density setting | `data-density` + default trong admin + chọn riêng từng người | Booking wrapper `compact` thành setting | Kit | M | mới (L5) |
| P4-05 | Personalisation: remembered landing area and navigation | Khu vào mặc định theo người, `NavGroup` nhớ nhóm mở, theme/density theo người | Đăng nhập lại về khu dùng gần nhất | Kit + Partner | S-M | mới |
| P4-06 | One app shell for every app | `AppShell` trên `ShellFrame` từ config nav | ~4.000 dòng shell → config | Kit, mọi app | L | mới (L2) |
| P4-07 | DTCG token source with a Figma variables export | `tokens.json` ba tầng sinh `tokens.css`; test đọc JSON | Booking import được Figma variables | Kit | M | mới |
| P4-08 | UX measurement harness | Script nhiệm vụ Playwright đo click/thời gian mỗi release; SUS/SEQ với đại lý pilot | Bảng số §4 tự sinh mỗi release | CI + vận hành | M | mới |

## 8. Đo lường và quản trị

### 8.1 Thước đo UX (bổ sung bảng §7 của lượt đầu, [../README.md](../README.md))

| Thước đo | Hiện tại (đợt này) | Mục tiêu sau P3 | Đo thế nào |
|---|---|---|---|
| Điểm trung bình trang (10 tiêu chí) | CIS 2,79 · Booking 3,02 · CRM 2,80 · studio 2,91 · TP 3,25 · site 3,79 | ≥ 3,5 mỗi app | Chấm lại cùng trang, cùng biến thể mỗi quý |
| Số trang < 2,5 | 28 (CIS 10, CRM 11, studio 4, TP 2, Booking 1) | 0 | Như trên |
| Nút axe serious/critical nền shell | CIS 9, Booking 8, studio 6-7, CRM 4-5 mỗi trang | 0 (sau P0-01 + P1-07) | axe gate P1-05 |
| Click và thời gian các hành trình §4 | ví dụ: CRM T4 thất bại; Booking T1 +4 click/dòng; TP planner 5,4-8,8 s | cột "Mục tiêu" §4 | Script hành trình của đợt này, P4-08 |
| Web Vitals p75 | Booking dashboard CLS 0,169; `/plan/shared` CLS 0,201 | LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 | Hook kit P1-05 (https://web.dev/articles/vitals) |
| Tỷ lệ JSX dùng kit | CIS 85 %, Booking 59 %, Partner 71 % | ≥ 85 % | Script inventory ([system/inventory.md](system/inventory.md)) |
| Suppression lint kit | (đếm khi bật P1-03/P1-04) | chỉ giảm, về 0 sau codemod | In mỗi PR |
| Độ trễ pin kit | Booking, Partner chậm sau #1762 | ≤ 2 ngày làm việc | P1-11 |
| Vi phạm luật đứng | currency viết cứng, ngưỡng hằng số, nhãn nội bộ ở hầu hết batch | 0 | Lint P1-03 + copy guard + review PR |
| SUS / SEQ | chưa có người dùng thật | SUS ≥ 68 vòng đầu, SEQ ≥ 5,5 | Với đại lý pilot (https://measuringu.com/sus/) |

### 8.2 Checklist PR (bổ sung vào checklist của lượt đầu [../README.md](../README.md) §6)

```
UI checklist additions (S300 full audit)
- [ ] A read-only session (view-as viewer) sees no write control on this page; the API refuses the write too
- [ ] No one-click irreversible write: ConfirmModal names the object, or the action has Undo; maker-checker uses ProposeDrawer
- [ ] Currency choices come from the enabled-currencies setting; no literal currency list
- [ ] A failed read shows an error with Retry; never an empty or "all clear" state
- [ ] Page name is the same in nav, breadcrumb, h1 and the tab title
- [ ] Tab, filter, drawer and selection state live in the URL
- [ ] No ids (UUID, issue, session, account label acc1/2/3) or raw codes in visible text; labels first, codes in a "Show ids" disclosure
- [ ] Lists over one page are paged on the server; tables under one page show no pager or column picker
- [ ] New pattern built in the CIS canonical kit, with gallery baseline and a docs page
- [ ] Booking: a route added, merged or removed updates its rows in docs/figma-coverage.md in the same PR
```

### 8.3 Review thiết kế

- **Issue P3**: mở bằng ảnh hiện tại (đã có trong `shots/`) + phác thảo bố cục đích (ý tưởng ở §3) + hành trình bị ảnh
  hưởng; PR kèm ảnh trước/sau 1440/390, light/dark. Thay đổi nhìn thấy trên public site (ví dụ radius 16 → 12) ship
  kèm ảnh trước/sau theo ADR 0016 d4.
- **Pattern kit mới**: chỉ vào core khi có ít nhất một trang dùng ngay; review theo gallery baseline + trang doc.
- **Review promotion hằng quý** từ script inventory: phần nào xuất hiện ở hai app thì đưa vào core (ADR 0016 d3),
  danh sách K1-K9 của [system/inventory.md](system/inventory.md) §7 là điểm bắt đầu.
- **Quyết định cần tech lead** (§1.3 D1-D5, thêm hai lựa chọn mở): dùng Be Vietnam Pro làm fallback hay chuyển hẳn UI
  sang nó; giữ Fahkwang cho `h1` app nghiệp vụ hay chỉ public.

### 8.4 Giữ không thoái lui

| Guard | Bắt được gì | Giai đoạn |
|---|---|---|
| Lint kit mở rộng (chữ, khoảng cách, dialog, ngày, currency, `BRAND.`) | Thang lệch, browser dialog, USD-only | P1-03, P1-04 |
| `check-kit-copy.mjs` mở rộng | Mã issue, UUID, mã phiên, nhãn `acc*`, câu dính | P0-10 |
| axe gate + pixel baseline | Hồi quy a11y và hình | P1-05, P1-06 |
| Test RBAC route + smoke 5xx + test server page không import hook client | Trang không mở được, trang 500 | P0-02 |
| Test read-only render (view-as viewer) | Nút ghi lộ cho phiên chỉ đọc | P0-05, P2-07 |
| Chặn API trong test UI | Lỗi đọc trông như rỗng | P0-11 |
| Cảnh báo pin kit | Bản chép tụt sau canonical | P1-11 |
| Test ma trận Figma Booking (cột route ↔ file trang, 0 page rule không có trang) | Màn Figma mất route khi gộp/bỏ trang | P0-15 |
| Chạy lại script audit này mỗi quý | Điểm trang, click hành trình, axe | §8.1 |
