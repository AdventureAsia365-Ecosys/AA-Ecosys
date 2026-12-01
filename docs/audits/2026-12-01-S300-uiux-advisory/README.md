---
id: OPS-08-s300-uiux-advisory
title: UI/UX advisory for the AA apps (S300)
description: "Advisory for the tech lead after the S300 UI/UX audit of five AA web apps: FE foundations, market patterns, scores per app, a kit-first ranked plan, AA design principles, a PR checklist and UX metrics."
type: report
status: draft
owner: nghiep
audience: [cto, engineer, agent]
applies_to: [ecosystem]
last_reviewed: 2026-12-01
review_every_days: 90
related: [OPS-08-s300-uiux-cis-admin, OPS-08-s300-uiux-booking-admin]
---

# Tư vấn UI/UX cho các app AA (S300, 01/12/2026)

Viết cho tech lead. Tác nhân: Claude Code (lane tư vấn chỉ đọc: không push, merge, deploy hay ghi dữ liệu Dev).
Trả lời câu hỏi: kiến thức FE nào làm nên một app B2B chuyên nghiệp, đẹp, hiệu quả; thị trường làm thế nào; các trang
AA đang ở đâu; nên cải thiện gì trước.

**Nguồn của báo cáo này** (mọi nhận định đều dẫn lại tới đây):

| Loại | File | Ghi chú |
|---|---|---|
| Nghiên cứu nền FE | [research/fe-foundations.md](research/fe-foundations.md) | spacing, type, màu, density, bảng, WCAG 2.2, Core Web Vitals, Next.js |
| Mẫu B2B SaaS | [research/b2b-patterns.md](research/b2b-patterns.md) | Linear, Stripe, Vercel, Notion, Retool, Atlassian, NN/g, Baymard |
| Thị trường du lịch B2B | [research/travel-b2b-market.md](research/travel-b2b-market.md) | Tourplan, Lemax, Bókun, Rezdy, FareHarbor, Wetu, Travefy, Viator, GYG, TourRadar |
| Audit CIS admin | [audit/cis-admin.md](audit/cis-admin.md) + [audit/cis-admin-axe.json](audit/cis-admin-axe.json) | live, đăng nhập E2E, 12 route x 1440/390 x light/dark, axe-core |
| Audit Booking staff admin | [audit/booking-admin.md](audit/booking-admin.md) | **không chạy live được** (phiên E2E hết hạn, đăng nhập lại cần MFA): build `origin/main` `ccfafcb9` + visual run có mock (56 ảnh) + số liệu live tái dùng từ S299/S283/S254 |
| Audit CRM + Content studio | [audit/crm-portal.md](audit/crm-portal.md) | live, 19 trang x 3 biến thể = 57 lần tải; **chưa kiểm** staff console `/staff` (cần MFA) |
| Audit TripPlanner + trang thương mại | [audit/tripplanner-and-site.md](audit/tripplanner-and-site.md) | live, đo LCP/CLS/JS, axe |
| Ảnh | [shots/](shots/) | ≤ 8 ảnh/app, đã nén |

Quy ước đường dẫn code: CIS = `apps/AA-CIS-App/frontend/`, Booking = `apps/AA-Booking/frontend/`, CRM =
`apps/AA-Partner/web/`, TripPlanner = `apps/AA-TripPlanner-Web/frontend/`, site = `apps/AA-Website/site/`. Kit gốc
(ADR 0016) là `apps/AA-CIS-App/frontend/app/_kit/core/`; Booking chép ở `ui/core/`, CRM ở `web/app/_kit/core/`,
TripPlanner ở `frontend/ui/core/`, trang thương mại chỉ nhận `site/assets/kit/tokens.css` (mỗi app có `kit.lock.json`).
Số dòng lấy ở `origin/main` của từng repo ngày 01/12/2026 (CIS `e51621de`, Booking `ccfafcb9`, Partner `21371d1f`).

## 1. Tóm tắt

- **Hiện trạng:** nền móng tốt hơn mặt tiền. Màu đã khoá bằng token + lint (0 hex trong 256 file admin CIS, 0 hex trong
  trang Booking, `eslint-suppressions.json` của CRM rỗng), có một DataTable, EmptyState/ErrorState/skeleton dùng rộng,
  không trang nào tràn ngang ở 390 px. Điểm trung bình (1-5): CIS 3,2 · Booking 3,1 · CRM 2,9 · TripPlanner 3,5 ·
  trang thương mại 4,1.
- **Chỗ yếu chung:** (a) accessibility: vàng thương hiệu `#DB9628` dùng làm chữ chỉ đạt 2,3-2,5:1 (CIS, CRM), tiêu đề
  nhóm sidebar 9,5-10 px ở 3,21:1 trên mọi trang admin, mọi tab trình duyệt cùng một tên (CIS, CRM); (b) cỡ chữ và khoảng cách không dùng token
  (CIS 20 giá trị `fontSize`, Booking 829 `text-[Npx]`, CRM 1.873 `fontSize` số); (c) trang đầu quá dày, không chỉ ra
  việc cần làm ngay (Overview CIS 4.350 chữ, dashboard Booking ~21 ô ngang hàng, trang chuyến CRM 5.150 px một cột).
- **Ba việc đáng làm nhất:**
  1. **Một PR kit accessibility** (CIS canonical rồi `kit-sync`): chữ vàng → `accentDeep`, tiêu đề nhóm nav 11-12 px
     `--aa-side-text2`, focus ring hai tông, `document.title` theo trang, skip link, toast lỗi không tự biến mất. Sửa
     một lần, cả 4 app Next.js hưởng. Công sức S, tác động cao.
  2. **Sửa 3 lỗi làm mất tin cậy ngay:** trang Commercial của Booking không ai mở được (lỗ RBAC, Q1), tour test
     "SYNTHETIC ... AA-1181" đứng đầu trang chủ TripPlanner công khai (Q2), tìm kiếm planner trả "60 places match" cho
     chuỗi vô nghĩa (M12a). Q1, Q2 ≤ 1 ngày; M12a cần ngưỡng tương đồng + empty state, 2-3 ngày.
  3. **Thang chữ/khoảng cách thành token + lint chỉ được giảm** (`no-raw-font-size`, `no-native-confirm`, `type="date"`,
     `no-accent-text`), rồi codemod từng vùng. Đây là thứ xoá cảm giác "mỗi trang lệch một chút".

## 2. Kiến thức nền: điều gì làm nên một app B2B chuyên nghiệp, đẹp, hiệu quả

"Đẹp" trong back office không phải là trang trí: là **ít mức nhấn, nhịp đều, số thẳng hàng, trạng thái rõ, thao tác
nhanh**. Các design system lớn (Atlassian, Carbon, Material) và nghiên cứu NN/g thống nhất ở các điểm dưới.

| # | Nguyên tắc | Làm thế nào | Nguồn |
|---|---|---|---|
| 1 | **Một thang spacing nền 4/8 px, chỉ dùng token** | Ô và input dùng token nhỏ, component token vừa, bố cục trang token lớn. Không px trần. | https://atlassian.design/foundations/spacing ; https://carbondesignsystem.com/elements/spacing/overview/ |
| 2 | **Thang chữ "productive" gọn** | Body 14/20 trong component, 12/16 cho chữ phụ, 16/24 chỉ cho đoạn đọc dài; ~3 cỡ mỗi màn, một `h1`, không nhảy cấp heading. Cỡ "fluid/expressive" để cho trang marketing. | https://atlassian.design/foundations/typography ; https://carbondesignsystem.com/elements/typography/overview/ |
| 3 | **Token màu đặt tên theo vai trò** | `text.subtle`, `background.danger`, `border.focus`, có cặp nền/chữ; giá trị đổi theo theme, tên không đổi. Đặt tên theo sắc (amber, purple) sẽ gãy ở dark mode. | https://atlassian.design/foundations/tokens/design-tokens ; https://ui.shadcn.com/docs/theming ; https://www.designtokens.org/ |
| 4 | **Dark mode bằng tầng bề mặt, không đảo màu** | 3-4 tầng (page, card, raised, overlay), mỗi tầng sáng hơn một bậc; hover/selected/active là bậc cố định; focus định nghĩa riêng cho từng theme. | https://carbondesignsystem.com/elements/color/overview/ ; https://m3.material.io/blog/tone-based-surface-color-m3 |
| 5 | **Density là thiết lập toàn app** | Một theme token (cao hàng, padding ô), không phải cờ trên từng bảng. Carbon: hàng 24/32/40/48/64 px, toolbar và pager khớp chiều cao hàng. | https://m3.material.io/foundations/layout/grids-spacing/density ; https://carbondesignsystem.com/components/data-table/usage/ |
| 6 | **Bảng phục vụ 4 việc: tìm, so sánh, xem/sửa một dòng, thao tác nhiều dòng** | Cột đầu là tên đọc được; header đứng yên; filter đang bật hiện rõ thành chip; chi tiết mở trong panel bên (không modal); checkbox + thanh bulk; ≤ 5 nút toolbar; số dùng `tabular-nums`, căn phải. | https://www.nngroup.com/articles/data-tables/ ; https://carbondesignsystem.com/components/data-table/usage/ (≤ 5 nút) ; https://docs.stripe.com/stripe-apps/patterns/filter-controls.md (chip) ; https://www.w3.org/TR/css-fonts-4/ |
| 7 | **WCAG 2.2 AA là sàn** | Chữ 4,5:1, thành phần UI 3:1; không chỉ dùng màu; focus thấy được và không bị thanh dính che (2.4.11); target ≥ 24x24 px (2.5.8); thông báo trạng thái được đọc mà không cướp focus (4.1.3); mỗi trang có tiêu đề riêng (2.4.2). | https://www.w3.org/WAI/standards-guidelines/wcag/new-in-22/ ; https://www.w3.org/WAI/WCAG22/quickref/ |
| 8 | **Dùng primitive có sẵn ARIA** | Dialog, menu, tabs, popover lấy từ Radix (vai trò WAI-ARIA, phím, focus) thay vì tự viết. | https://www.radix-ui.com/primitives/docs/overview/accessibility |
| 9 | **Ngân sách Core Web Vitals đo ở field** | LCP ≤ 2,5 s, INP ≤ 200 ms, CLS ≤ 0,1 ở p75, tách mobile/desktop; Lighthouse lab phải kèm số thật. | https://web.dev/articles/vitals ; https://web.dev/articles/optimize-inp |
| 10 | **Vệ sinh render Next.js** | Server Component mặc định, ranh giới `"use client"` nhỏ, `loading.js`/`error.js` theo route, fetch song song, `next/font` tự host. | https://nextjs.org/docs/app/guides/production-checklist ; https://nextjs.org/docs/app/api-reference/file-conventions/loading |
| 11 | **Phản hồi chờ theo thời lượng** | < 1 s: không gì; trang < 10 s: skeleton đúng bố cục; một khối 2-10 s: spinner; > 10 s: thanh tiến độ + ETA + nút huỷ. Giữ chỗ để không xô layout. | https://www.nngroup.com/articles/response-times-3-important-limits/ ; https://www.nngroup.com/articles/skeleton-screens/ |
| 12 | **Empty/error state là màn hình được thiết kế** | Nói rõ đang tải, lỗi hay không có dữ liệu; dạy tính năng; một nút hành động. Lỗi nằm cạnh trường, có icon + chữ, giữ dữ liệu người dùng đã nhập. Lỗi không đặt trong toast tự tắt. | https://www.nngroup.com/articles/empty-state-interface-design/ ; https://www.nngroup.com/articles/error-message-guidelines/ ; https://www.nngroup.com/articles/indicators-validations-notifications/ |
| 13 | **Ít mức nhấn, một hành động chính mỗi màn** | ≤ 3 mức tương phản, ≤ 3 cỡ chữ; nhóm bằng khoảng cách trước khi dùng viền; đỏ/vàng chỉ cho cảnh báo; thử "nheo mắt" phải thấy nút chính. | https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ ; https://lawsofux.com/ |
| 14 | **Progressive disclosure tối đa 2 tầng** | Mặc định thường dùng trước, "Advanced" sau một nhãn rõ. Giúp luật "mọi ngưỡng sửa được trong admin" không thành tường form. | https://www.nngroup.com/articles/progressive-disclosure/ |
| 15 | **Dashboard để liếc** | Một màn, số lượng mã hoá bằng độ dài/vị trí (bar, line), tránh pie/donut/gauge; màu là tín hiệu phụ; bullet chart cho giá trị so với mục tiêu. | https://www.nngroup.com/articles/dashboards-preattentive/ |
| 16 | **Chữ dịch dài ra** | Chuỗi < 10 ký tự có thể dài 200-300 %; không cắt cỡ nút/cột theo tiếng Anh; định dạng số theo locale, một chính sách thập phân cho tiền. | https://www.w3.org/International/articles/article-text-size ; https://vercel.com/design/guidelines |
| 17 | **Heuristic làm thước chấm** | 10 heuristic Nielsen + luật Jakob, Hick, Fitts, ngưỡng Doherty (~400 ms). Dùng làm phiếu chấm cho audit này. | https://www.nngroup.com/articles/ten-usability-heuristics/ ; https://lawsofux.com/ |

## 3. Thị trường làm thế nào

### 3.1 B2B SaaS (Linear, Stripe, Vercel, Notion, Retool, Atlassian)

| Mẫu | Họ làm gì | AA hôm nay | Nguồn |
|---|---|---|---|
| **Saved view chia sẻ được, có link** | Linear lưu view lọc (Alt+V), chia sẻ cho workspace, đặt làm trang đầu; Notion có "Save for everyone", "Copy link to view". | Kit lưu view chỉ trong `localStorage` (`app/_kit/core/savedViews.ts:3`), không chia sẻ, không sang máy khác. FilterBar đã ghi filter lên URL (`FilterBar.tsx:41-51`). | https://linear.app/docs/custom-views ; https://www.notion.com/help/views-filters-and-sorts |
| **Filter dạng chip, "Clear filters"** | Stripe: một chip mỗi cột, nhãn trùng tên cột, link "Clear filters" chỉ hiện khi có filter. | DataTable có sticky header, bulk bar, `aria-sort`, column picker, CSV; chưa có chip filter đang bật, chưa có density thứ ba (`DataTable.tsx:405`). | https://docs.stripe.com/stripe-apps/patterns/filter-controls.md |
| **Lỗi không nằm trong toast** | Atlassian: banner cho lỗi hệ thống, flag cho xác nhận, section message cho một vùng, inline cho việc cần làm. | Toast kit tự tắt mọi tone sau 4.000 ms, kể cả lỗi, `role="status"` (`app/_kit/core/Toast.tsx:66-70`). | https://atlassian.design/foundations/content/designing-messages ; https://www.nngroup.com/articles/indicators-validations-notifications/ |
| **Validate khi rời trường, xoá lỗi khi sửa** | Baymard: 31 % site không có inline validation; không khoá Submit trước, focus lỗi đầu tiên khi submit, cảnh báo rời trang khi chưa lưu. | Kit `Field` đã nối `aria-invalid`/`aria-describedby` (`FormControls.tsx:9-20`), nhưng mỗi trang tự quyết thời điểm báo lỗi. | https://baymard.com/blog/inline-form-validation ; https://www.nngroup.com/articles/errors-forms-design-guidelines/ ; https://vercel.com/design/guidelines (không khoá Submit, focus lỗi đầu, cảnh báo rời trang) |
| **Command palette chạy được hành động** | Retool: một ô tìm cả hành động lẫn nội dung, "Top result", giữ palette mở để nối thao tác; Linear ưu tiên lệnh của ngữ cảnh hiện tại. | Palette CIS tìm Pages/Tours/Tenants/Jobs, chỉ điều hướng (`app/_kit/CommandPalette.tsx:3-11`). Palette nằm ngoài kit core và mỗi app có bản riêng: Booking `ui/local/CommandPalette.tsx`, CRM `web/components/search/SearchPalette.tsx` + studio `web/app/_kit/local/studio/PortalCommandPalette.tsx`. | https://retool.com/blog/designing-the-command-palette |
| **Phím tắt khám phá được, `?` liệt kê** | Stripe mở danh sách phím bằng `?` ở mọi trang; NN/g: gợi ý phím trong menu và tooltip. | Chỉ có Ctrl/Cmd+K và `[` (`app/_kit/Sidebar.tsx:62`). | https://docs.stripe.com/dashboard/basics ; https://www.nngroup.com/articles/ui-accelerators/ |
| **URL là trạng thái** | Filter, tab, trang, drawer đang mở, bản ghi chọn đều nằm trên URL; Back khôi phục vị trí. | FilterBar và palette làm rồi; Drawer, tabs, phân trang chưa. | https://vercel.com/design/guidelines |
| **Điều hướng điềm tĩnh** | Stripe: đối tượng chính trước, rồi ghim/gần đây, settings tách Personal/Account/Product. Linear giảm nhiễu header/sidebar, accent tiết chế. | CIS 55 mục nav trong 9 nhóm; Booking 7 nhóm gập; CRM 21 mục, nhóm gập cả trên Home. | https://linear.app/now/how-we-redesigned-the-linear-ui ; https://www.nngroup.com/articles/breadcrumbs/ |
| **Audit trail trên mọi đối tượng** | Vercel Activity Log: ai làm gì lúc nào, export; Stripe log mọi request kèm link đối tượng. | CIS có trang audit (`app/admin/platform/audit/AuditLog.tsx`) và `TraceTimeline`; chưa có tab "History" dùng chung cho drawer. | https://vercel.com/docs/activity-log |
| **UI theo vai trò** | Ẩn cái vai trò không bao giờ dùng, disable kèm lý do cái có thể dùng sau; server vẫn là ranh giới bảo mật. | CIS: Platform settings hiện "Change" cho phiên read-only trong khi AI gateway ẩn nút (`SettingsRegistry.tsx:138`). | https://smashingmagazine.com/2024/05/hidden-vs-disabled-ux/ ; https://docs.stripe.com/get-started/account/teams/roles |
| **Trợ giúp theo ngữ cảnh, không tour carousel** | NN/g: người bỏ qua tutorial đạt 94 % task success, người đọc 91 % và thấy việc khó hơn. | Kit có `GuidePanel` (`app/_kit/core/GuidePanel.tsx`), InfoTip, EmptyState có action (`DataTable.tsx:569-588`); không thêm tour. | https://www.nngroup.com/articles/onboarding-tutorials/ ; https://www.nngroup.com/articles/mobile-tutorials/ |

### 3.2 Phần mềm DMC, cổng đại lý, trip planner

| Mẫu | Ai làm | Gợi ý cho AA | Nguồn |
|---|---|---|---|
| **Hàng đợi "cần xử lý" làm trang chủ back office** | Lemax: đặt chỗ chưa xác nhận, chưa gán HDV/tài xế, chưa thanh toán, đã/chưa phân công; GYG Pickup Planner gắn cờ việc cần chú ý. | Trang chủ Booking = các hàng đợi có số đếm, không phải tường KPI. | https://lemax.net/operations/ ; https://lemax.net/sales/ ; https://www.getyourguide.supply/fall2025 |
| **Quote nhiều phương án, add-on, tự tính lại** | Lemax, Tourplan: nhiều sản phẩm trong một quote, giá theo nhóm khách, đổi gì tính lại ngay, quote → booking một cú nhấp. | Quote B2B Booking: cột phương án A/B, dòng add-on, giá theo dải pax, hiện `valid_until`. | https://lemax.net/sales/ ; https://www.tourplan.com/products/ |
| **Tổng giá trước, điều khoản huỷ cạnh giá** | Airbnb hiển thị tổng giá gồm phí làm chuẩn toàn cầu; Baymard: tới 83 % site thiếu thông tin huỷ. | Quote và "Book with AA": tổng USD trên cùng, bảng phí huỷ ngay trên quote. | https://news.airbnb.com/total-price-display-is-now-standard-globally ; https://baymard.com/blog/travel-site-ux-best-practices |
| **Bảng giá riêng từng đối tác, tải được** | Bókun price catalogue theo kênh; Tourplan tariff + Excel; GYG hiện hoa hồng từng loại vé. | Booking đã có trang tariff từng đại lý (`/pricing/agency-tiers/tariff`, Booking `lib/rbac.ts:111-112`); giá theo tier chỉ đại lý đó thấy; thêm tải tariff USD (Excel/CSV) nếu trang chưa có (audit này chưa kiểm). | https://www.bokun.io/sell/pricing-tools |
| **Loại xác nhận rõ ràng + cửa sổ chờ có hạn** | Viator: instant / instant đến cut-off / on request; pending phải chấp nhận/từ chối trong cửa sổ; chỉ thu tiền sau xác nhận. | Chip trạng thái trên từng dòng quote/hold, đếm ngược hết hạn; cut-off và cửa sổ sửa trong admin settings. | https://partnerresources.viator.com/travel-commerce/merchant/cancellation-policies/ |
| **Builder theo ngày, có trạng thái hoàn thành** | Wetu: 6 bước, bản đồ vẽ lại khi dựng, một tab mỗi ngày, bước Review có dấu tick; Travefy: kéo từ thư viện hoặc nút "+" thêm vào ngày đang mở. | Proposal CRM / itinerary trip case: stepper có trạng thái, bản đồ tuyến sống, thư viện bên cạnh với cả kéo-thả và "+ add" (kéo không dùng được trên điện thoại). | https://knowledge.wetu.com/how-do-i-build-a-basic-itinerary-using-the-itinerary-builder ; https://intercom.help/travefy/en/articles/1589772-from-library-to-itinerary |
| **Dựng một lần, xuất nhiều dạng** | Wetu: web, bản đồ, Word/PDF, app offline, voucher từ một nguồn. | Proposal và xác nhận booking: một data model, nhiều template. | https://knowledge.wetu.com/what-output-options-does-wetu-give-me-for-my-itineraries |
| **Split map + list, list đi theo bản đồ** | Baymard: 65 % người dùng site mặc định list không bao giờ mở map; 95 % dùng map trong split view; 75 % người dùng Expedia quay lại list không còn lọc theo vùng map. | TripPlanner `/plan` đã map-first; giữ filter ngang, Back giữ trạng thái, điện thoại dùng toggle giữ nguyên tập kết quả. | https://baymard.com/blog/accommodations-split-view |
| **Thẻ tour = ảnh + thời lượng + giá từ + badge chính sách** | GYG thiết kế lại thẻ để hiện review, badge, thông tin chính. | Một `TourCard` trong kit cho TripPlanner, Marketplace của tenant và Booking; không điểm chất lượng nội bộ trên thẻ cho tenant. | https://www.getyourguide.supply/fall2025 ; https://baymard.com/blog/travel-site-ux-best-practices |
| **Manifest theo ngày cho nhân viên hiện trường** | FareHarbor: manifest là trung tâm ngày, trạng thái check-in tuỳ biến, in giữ filter, app quét QR offline. | Booking departures: view manifest theo ngày, dùng được ở 390 px, in được. | https://fareharbor.com/blog/smarter-scheduling-better-service-optimize-your-manifest-in-minutes |
| **Một luồng trao đổi cho mỗi booking** | TourRadar "Booking Conversation Page"; Lemax lịch sử e-mail theo đặt chỗ. | Trip case Booking và booking CRM: timeline gộp tin nhắn, đổi trạng thái, tài liệu. | https://help.tourradar.com/en/operators/enquiries-bookings |
| **Nhà cung cấp xác nhận bằng link** | Lemax gửi link YES/NO. | Yêu cầu nhà cung cấp trong Booking: link xác nhận qua e-mail, hoãn extranet đầy đủ. | https://lemax.net/operations/ |

Không chép: tính năng đa tiền tệ theo kênh (Lemax, Rezdy) vì AA chỉ dùng USD; điểm chất lượng trên thẻ cho đại lý vì
tenant chỉ thấy nội dung ([research/travel-b2b-market.md](research/travel-b2b-market.md) §4).

Với Booking, các gợi ý trên (manifest theo ngày, link xác nhận nhà cung cấp, timeline trao đổi, quote A/B) là ý tưởng
ngoài Figma: làm sau khi mọi khung Figma còn hiệu lực đã phủ (Q17), và mỗi màn mới ghi thành dòng "addition" trong
`apps/AA-Booking/docs/figma-coverage.md` để thước đo "mọi màn Figma" không lẫn với màn tự thêm.

## 4. Hiện trạng từng app AA

### 4.1 Bảng điểm (1 = kém, 5 = rất tốt)

| Tiêu chí | CIS admin | Booking admin* | CRM + studio | TripPlanner | Trang thương mại |
|---|---|---|---|---|---|
| Thứ bậc thị giác | 3 | 3 | 3 | 4 | 5 |
| Nhất quán với kit | 3 | 3 | 3 | 4 | 3 |
| Mật độ, dễ quét | **2** | 3 | **2** | 3 | 4 |
| Điều hướng / IA | 3 | **2** | 3 | 4 | 4 |
| Form, validation | 3 | 4 | 3 | 3 | 4 |
| Bảng | 4 | 3 | 3 | n/a | 4 |
| Empty/loading/error | 4 | 4 | 3 | 3 | 4 |
| Accessibility | **2** | 3 | **2** | 4 | 4 |
| Responsive (390 px) | 4 | 3 | 4 | 4 | 4 |
| Rõ nghĩa câu chữ | 3 | 3 | 3 | 3 | 4 |
| Cảm giác tốc độ | 4 | n/a | 3 | 3 | 5 |
| **Trung bình** | **3,2** | **3,1** | **2,9** | **3,5** | **4,1** |

\* Booking chấm trên bản build có dữ liệu mock (không có phiên live): tốc độ chưa đo nên không chấm (trung bình trên
10 tiêu chí; audit Booking ghi 3 cho mục này); accessibility không chạy axe (chỉ code scan + spec bàn phím), nên điểm 3
không so được với điểm 2 của CIS/CRM vốn đo bằng axe/đo tương phản: lỗi nhãn nav 3,21:1 là cùng một lỗi kit ở cả ba app.

### 4.2 CIS admin (`aa-cis.lumiguides.it.com`)

**Mạnh:** màu khoá hoàn toàn (0 hex trong 256 file `app/admin/**/*.tsx`, lint `no-hex-colour`, test cặp tương phản
`lib/tokensContrast.test.mjs`); dark mode đọc tốt trên cả 12 trang; một DataTable (aria-sort, column picker, CSV, saved
view, card mode trên điện thoại, số tabular); Ecosystem status đặt sự cố lên đầu ("8 things need you", runbook);
Platform settings cho sửa mọi ngưỡng kèm lý do, duyệt, lịch sử, Explain; DOMContentLoaded 0,25-1,0 s
([audit/cis-admin.md](audit/cis-admin.md) "Strengths to keep").

**Vấn đề chính:**

1. Vàng `#DB9628` làm chữ đạt 2,31-2,49:1 (axe "serious", [audit/cis-admin-axe.json](audit/cis-admin-axe.json));
   `app/_kit/BottomNav.tsx:77`, 49 chỗ `color: K.accent` trong `app/admin` (ví dụ
   `tenants/_components/TenantDetail.tsx:164`). `--aa-accent-deep #875D12` đã có sẵn.
2. Tiêu đề nhóm sidebar 9,5 px ở 3,21:1 trên mọi trang (`app/_kit/core/NavGroup.tsx:67`, `--aa-side-text3`
   `tokens.css:130`; test tương phản không kiểm cặp này, `lib/tokensContrast.test.mjs:46`).
3. Overview quá dày: 4.350 chữ, 12 khu, 148 dòng bảng; ở 390 px sự cố nằm dưới màn đầu, sau các control filter
   ([shots/cis-admin/01-overview-1440-light-full.png](shots/cis-admin/01-overview-1440-light-full.png)).
4. Cỡ chữ/khoảng cách không token: 5.066 object style inline, 20 giá trị `fontSize` (12.5 x281, 11.5 x141), 113 giá trị
   padding; token `SPACE` dùng 4 lần (scan `app/admin/**/*.tsx`, [audit/cis-admin.md](audit/cis-admin.md) #4).
5. Mọi trang và tab trình duyệt tên "AA-CIS" (`app/layout.tsx:14`).
6. Tab trong tab: AI gateway 9 tab + hàng tab thứ hai, Tenant 360 14 tab (`tenants/_components/TenantDetail.tsx:557-576`),
   Settings 15+ nhóm bị cắt "Quali…"
   ([shots/cis-admin/04-tenant360-1440-light-full.png](shots/cis-admin/04-tenant360-1440-light-full.png),
   [shots/cis-admin/07-platform-settings-1440-light.png](shots/cis-admin/07-platform-settings-1440-light.png)).
7. Monthly bills: 20 dòng phẳng, không nhóm theo tháng, `$-0.16`, ~5.000 px trên điện thoại
   (shots/cis-admin/02-spend-bills-1440-light-full.png (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/shots/cis-admin/02-spend-bills-1440-light-full.png`),
   shots/cis-admin/03-spend-bills-390-light-full.png (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/shots/cis-admin/03-spend-bills-390-light-full.png`)).
8. Kit `DateField` dùng 0 lần, 14 ô ngày native hiện `mm/dd/yyyy` (`app/admin/spend/page.tsx:841`,
   `app/admin/jobs/JobsTable.tsx:280`); 23 `confirm()`/`alert()` (`app/admin/master-content/page.tsx:1093`).
9. Mã issue lọt ra UI: cột "By" của Jobs hiện `scheduler:aa-1140` (`services/jobs/ops_status_sample_job.py:29`;
   tổng cộng 23 chỗ trong 21 file `api/`, `services/`, ví dụ `api/core/ops_metrics_sampler.py:304` `scheduler:aa-917`,
   `services/jobs/ai_usage_rollup_job.py:33`; `git grep "scheduler:aa-"` trên `e51621de`;
   [shots/cis-admin/05-jobs-1440-light.png](shots/cis-admin/05-jobs-1440-light.png)); pill chứa cả câu viết hoa
   ([shots/cis-admin/08-content-workspace-1440-light.png](shots/cis-admin/08-content-workspace-1440-light.png)).

![CIS Overview, 1440 light](shots/cis-admin/01-overview-1440-light-full.png)

### 4.3 Booking staff admin (`booking.lumiguides.it.com`)

**Mạnh:** 0 hex, 0 class màu Tailwind trong trang; `FormField` dùng kit `Field` nên lỗi 422 hiện inline có ARIA
(`app/(staff)/_parts/FormField.tsx:31-35`); 110/111 file query xử lý loading/error; CI đã có visual run (overflow,
console, 1440 + 390, hai theme) và spec bàn phím bảng → drawer → Escape (`e2e/visual/a11y-keyboard.spec.ts`); gap
"hotels photo grid" của S258 đã đóng ([audit/booking-admin.md](audit/booking-admin.md) "Strengths").

**Vấn đề chính:**

1. **Lỗi:** trang Commercial của tier đại lý (`/pricing/agency-tiers/commercial`) không ai mở được, kể cả admin:
   không có page rule, `canSeePage` từ chối đường dẫn lạ (`lib/rbac.ts:110-112`, `:172-176`); visual run vẫn xanh vì
   không bắt trạng thái access-denied.
2. Điều hướng: 7 nhóm gập, tiêu đề 9,5 px 3,21:1 (`ui/core/NavGroup.tsx:67`); "Supply" chứa 12 mục, 8 là pricing
   (`ui/local/nav.tsx:122-141`); Title Case lẫn sentence case.
3. Dashboard là tường ~21 ô ngang hàng, có ô "Not available yet" cố định (`app/(staff)/_parts/MyWorkBand.tsx:273`);
   ~4.300 px trên điện thoại ([shots/booking-admin/01-dashboard-1440-dark.png](shots/booking-admin/01-dashboard-1440-dark.png)).
4. Price setup: hàng cao 1-6 dòng, 2-3 link vàng mỗi hàng, KPI không lọc được; 25 hàng = 3.347 px
   ([shots/booking-admin/02-price-setup-1440-light.png](shots/booking-admin/02-price-setup-1440-light.png)).
5. 829 tiện ích `text-[Npx]` (9 cỡ từ 11 đến 15 px); kit có `--aa-text-small/caption/kicker` (`ui/core/tokens.css:284-286`)
   nhưng `@theme` không ánh xạ.
6. Bảng cắt cột tên trong khi cột khác còn chỗ ("Grand Indochina D..."), column picker + pager trên bảng 3 dòng
   ([shots/booking-admin/04-trip-cases-1440-light.png](shots/booking-admin/04-trip-cases-1440-light.png),
   [shots/booking-admin/03-agency-tiers-1440-light.png](shots/booking-admin/03-agency-tiers-1440-light.png)).
7. Điện thoại: card lặp mọi cột, 4 select xếp chồng, trang dài 4-15 màn
   ([shots/booking-admin/08-mobile-390-price-setup-dark-and-cases-light.png](shots/booking-admin/08-mobile-390-price-setup-dark-and-cases-light.png)).
8. Lỗi chữ nhỏ: "later date.B2B rule" thiếu dấu cách (`AgencyTiersView.tsx:403-406`), avatar "T(" (`ui/booking/PersonCell.tsx:7-10`),
   "ByNguyen" (`app/(staff)/audit-log/AuditLogView.tsx:223-229`).
9. `apps/AA-Booking/docs/figma-coverage.md` vẫn đánh dấu khung hoá đơn/thanh toán B2C là "built" dù đã nghỉ theo ADR 0019, nên độ phủ
   "mọi màn Figma" đang đo trên khung không còn áp dụng.

![Booking dashboard, 1440 dark (mock data)](shots/booking-admin/01-dashboard-1440-dark.png)

### 4.4 CRM + Content studio (`portal.lumiguides.it.com`)

**Mạnh:** 0 lỗi console, 0 request lỗi, 0 px tràn trên 57 lần tải; lint màu mức error, `eslint-suppressions.json`
rỗng; cả hai shell trên kit `ShellFrame`; mọi control có tên truy cập, mọi Tab stop có vòng focus; ô ngày CRM đọc lại
"Read as: 20 Dec 2026" (`web/components/DateInput.tsx:3`) là mẫu đáng đưa vào kit; bảng Content của studio là bảng
tham chiếu tốt ([shots/crm-portal/studio-content-1440-light.png](shots/crm-portal/studio-content-1440-light.png)).

**Vấn đề chính:**

1. Vàng làm chữ (31 chỗ, ví dụ `web/components/proposals/ProposalPanel.tsx:337`) và làm vòng focus
   (`web/app/globals.css:25`, ~2,3:1 trên nền trắng).
2. Cả app không có `loading.tsx`/`error.tsx`; 50 file CRM `force-dynamic` (ví dụ `web/app/(crm)/clients/page.tsx:22`);
   network idle trung vị 3,9 s, tối đa 7,3 s (số đo nằm trong `results.json` ở scratchpad, không commit: coi là chỉ
   báo), bấm nav không có phản hồi tức thì.
3. Trang chuyến là một cột 5.150 px, ~20 card ngang hàng, Messages ở cuối, "Delete trip" cạnh hành động chính
   ([shots/crm-portal/crm-trip-1440-light.png](shots/crm-portal/crm-trip-1440-light.png)).
4. Hai bộ khung khác nhau trong một app (tên sản phẩm, top bar, menu tài khoản, nav điện thoại, tiêu đề tài liệu)
   ([shots/crm-portal/crm-home-1440-light.png](shots/crm-portal/crm-home-1440-light.png) so với
   [shots/crm-portal/studio-dashboard-1440-light.png](shots/crm-portal/studio-dashboard-1440-light.png)).
5. 1.873 `fontSize` số, 3.278 padding/margin/gap số, 0 lần dùng biến; `RADIUS` trong `tokens.ts:134` (md 8, lg 12)
   lệch `--aa-radius-md/lg` 12/16 px (`tokens.css:289-290`).
6. Card pipeline là tường chip viết hoa, cột không có tổng giá trị
   ([shots/crm-portal/crm-pipeline-1440-dark.png](shots/crm-portal/crm-pipeline-1440-dark.png); Badge ép uppercase
   `web/app/_kit/core/primitives.tsx:125-126`).
7. UUID và thuật ngữ dev trong chữ cho người dùng ("From the AA tour cbfc127e-…" `web/lib/i18nTags.ts:99`; "API Calls",
   "300 RPM" `web/app/(studio)/portal/_components/dashboard.messages.ts:22-24`; mã nước ISO "AE, SA, SG, HK"
   [studio-create](shots/crm-portal/studio-create-1440-light.png)); intro settings cũ (`web/lib/i18n.ts:346`).
8. Form proposal có 5 nút Save riêng, ba kiểu nhập ngày, hạn trả đã qua không cảnh báo
   ([shots/crm-portal/crm-proposal-1440-light.png](shots/crm-portal/crm-proposal-1440-light.png)).
9. Clients là `<ul>` trần, nút "Search" là primary còn "+ New client" là phụ
   ([shots/crm-portal/crm-clients-1440-light.png](shots/crm-portal/crm-clients-1440-light.png)); Social posts có nút
   primary trên mọi hàng; điện thoại mở ra là tường filter
   ([shots/crm-portal/studio-content-390-light.png](shots/crm-portal/studio-content-390-light.png)).

![CRM trip workspace, 1440 light](shots/crm-portal/crm-trip-1440-light.png)

### 4.5 TripPlanner (`tripplanner.lumiguides.it.com`) và trang thương mại (`partners.lumiguides.it.com`)

**Mạnh:** trang catalog nhanh (LCP desktop 0,3-1,2 s, CLS 0), 0 vi phạm axe trên 4/5 loại trang, skip link,
landmark, canonical, JSON-LD; motion lộ diện do server render và có nút "Reduce motion"
(`app/globals.css:212-236`); thanh dính "Customise / Ask an advisor" trên điện thoại; trang thương mại chỉ 169 KB
(14 KB JS), font tự host, CSP chặt, chỉ USD
([shots/site/home-1440-light.webp](shots/site/home-1440-light.webp)).

**Vấn đề chính:**

1. Tour test "SYNTHETIC S300 AA-1181 Taiwan old towns…" là thẻ đầu tiên trên trang chủ công khai
   ([shots/tripplanner/home-featured-1440-light.webp](shots/tripplanner/home-featured-1440-light.webp)); trang chủ
   lấy `getTours({sort:'featured', limit:9})` (`app/page.tsx:91`) nên tour test nào publish cũng có thể lên đầu.
2. Tìm "zzqxw" ra "60 places match" và 60 ghim, không có trạng thái không-kết-quả
   ([shots/tripplanner/plan-search-gibberish-1440-light.webp](shots/tripplanner/plan-search-gibberish-1440-light.webp)).
3. Nội dung chính của planner và CTA "Start with this route" ở 11 px, target < 24 px (`components/RoutePlanner.tsx:112`,
   `:117`; 27 phần tử < 12 px trên `/plan`;
   [shots/tripplanner/plan-1440-light.webp](shots/tripplanner/plan-1440-light.webp)).
4. Dark mode: bản đồ planner vẫn sáng, màu layer hard-code (`components/MapView.tsx:254`, `:313-560`;
   [shots/tripplanner/plan-1440-dark.webp](shots/tripplanner/plan-1440-dark.webp)).
5. Panel filter che bản đồ, vẫn mở sau khi chọn tuyến; trên điện thoại che ~45 % bản đồ
   ([shots/tripplanner/plan-390-light.webp](shots/tripplanner/plan-390-light.webp)).
6. Số ngày lệch: thẻ tuyến "7 days" thành chuyến "4 days" sau khi bấm
   ([shots/tripplanner/plan-route-picked-1440-light.webp](shots/tripplanner/plan-route-picked-1440-light.webp)).
7. 7/14 điểm đến không có ảnh
   ([shots/tripplanner/home-destinations-1440-light.webp](shots/tripplanner/home-destinations-1440-light.webp)).
8. `/plan`: không `h1` (`components/TripPanel.tsx:218` chỉ có `h2`), CLS 0,077, 576 KB JS, danh sách tuyến hiện sau
   6,6-9,3 s (gồm lần reload do WAF challenge) mà không có skeleton ([audit](audit/tripplanner-and-site.md) §1, đo từ
   WSL không throttle: số tương đối, không phải field data).
9. Trang thương mại: thẻ giá không nói tier trên có thêm gì
   ([shots/site/pricing-1440-light.webp](shots/site/pricing-1440-light.webp)); 24 cỡ chữ literal trong
   `assets/css/site.css`; nav điện thoại bị cắt không có gợi ý cuộn
   ([shots/site/home-390-light.webp](shots/site/home-390-light.webp)); không có Open Graph.

![TripPlanner planner, 1440 light](shots/tripplanner/plan-1440-light.webp)

### 4.6 Điều thấy khi nhìn cả hệ

Phần lớn lỗi lặp lại ở nhiều app vì chúng sinh ra trong kit hoặc thiếu trong kit. Sửa ở kit (CIS canonical, rồi
`tools/kit/kit-sync.sh`) đóng nhiều phát hiện cùng lúc:

| Lỗi lặp | CIS | Booking | CRM | TripPlanner | Sửa ở |
|---|---|---|---|---|---|
| Vàng làm chữ / focus < 3:1 | có | chưa đo (mock) | có | – | kit token + lint |
| Tiêu đề nhóm nav 9,5 px 3,21:1 | có | có | có | – | kit `NavGroup` |
| Tiêu đề tài liệu tĩnh, thiếu `h1`/skip link | có | không (đã có template `"%s · Booking"`, `app/layout.tsx:23`) | có | `/plan` | kit `PageHeader`/`ShellFrame` |
| Cỡ chữ px trần | 20 giá trị | 829 lần | 1.873 lần | 64x `text-[11px]` | kit token + lint |
| Ô ngày native lẫn `DateField` | 14 | 5 | 17 | – | kit `DateField` + lint |
| `confirm()`/`alert()` trình duyệt | 23 | 2 | 6 (ví dụ `web/components/pipeline/TripPanel.tsx:301` xoá chuyến) | – | kit `ConfirmModal` + lint |
| Badge/nút viết hoa có letter-spacing | có | có | có | – | kit `Badge`/`Buttons` |
| Card điện thoại lặp mọi cột, tường filter | có | có | có | có | kit DataTable phone template + FilterBar phone mode |
| Command palette / ô tìm riêng mỗi app | `app/_kit/CommandPalette.tsx` | `ui/local/CommandPalette.tsx` | `components/search/SearchPalette.tsx` + `PortalCommandPalette.tsx` | – | kit core `CommandPalette` + registry (L4) |

## 5. Kế hoạch cải thiện (xếp theo tác động / công sức)

Ký hiệu: **Kit** = sửa ở `apps/AA-CIS-App/frontend/app/_kit/core/` rồi sync (ADR 0016, không sửa bản chép);
**Trang** = sửa trong app; **Dữ liệu/BE** = backend hoặc nội dung. Mọi ngưỡng mới (độ tương đồng tối thiểu, hạn
cảnh báo, cut-off) đặt trong admin settings, không hard-code.

### 5.1 Quick wins (≤ 1 ngày mỗi việc)

| # | Vấn đề | Bằng chứng | Đề xuất | App | Ở đâu |
|---|---|---|---|---|---|
| Q1 | Trang Commercial không ai mở được | Booking `lib/rbac.ts:110-112`, `:172-176` | Thêm rule `/pricing/agency-tiers/commercial` (quyền như API); test "mọi `page.tsx` có page rule"; visual run fail khi danh tính mock đủ quyền thấy access-denied | Booking | Trang + test |
| Q2 | Tour test có mã issue đứng đầu trang chủ công khai | [home-featured](shots/tripplanner/home-featured-1440-light.webp); TP `app/page.tsx:91` | Ngay: gỡ publish/đổi tên tour test trên Dev, sau khi hỏi lane AA-1181 còn cần tour này làm bằng chứng không (phiên S300 có nhánh `docs/s300-aa1181-evidence`; tour mang tên chính issue đó). Hệ thống: cờ synthetic bị view `catalog.*` loại ra (CIS sở hữu), guard nội dung chặn tiêu đề khớp `AA-\d+` hoặc `SYNTHETIC` | TP, CIS | Dữ liệu/BE |
| Q3 | Vàng làm chữ 2,3-2,5:1 | `app/_kit/BottomNav.tsx:77`; CRM `ProposalPanel.tsx:337`; axe JSON | Chữ dùng `accentDeep` (5,83:1), `accent` chỉ cho nền/viền/icon; lint `no-accent-text` (suppression chỉ giảm); thêm cặp vào `tokensContrast.test.mjs` | CIS, CRM (Booking hưởng qua kit) | Kit |
| Q4 | Tiêu đề nhóm nav 9,5 px 3,21:1 | `app/_kit/core/NavGroup.tsx:67`; `tokens.css:130` | 11-12 px, bớt tracking, `--aa-side-text2` (4,69:1 / 5,56:1); thêm cặp `side-text3/side-bg` vào test | CIS, Booking, CRM | Kit |
| Q5 | Vòng focus vàng ~2,3:1 | CRM `web/app/globals.css:25` | Focus hai tông (viền mực + quầng vàng) trong kit, áp mọi app | CRM (+ tất cả) | Kit |
| Q6 | Mọi tab tên giống nhau, thiếu `h1`, không skip link | CIS `app/layout.tsx:14`; CRM `web/app/layout.tsx:23`; TP `TripPanel.tsx:218` | `PageHeader` luôn render `h1` và đặt `document.title = "<trang> · <mục> · <app>"` (theo mẫu template sẵn có của Booking `app/layout.tsx:23`); `ShellFrame` render "Skip to content" | tất cả | Kit |
| Q7 | Toast lỗi tự biến mất sau 4 s | `app/_kit/core/Toast.tsx:66-70` | Tone error: không tự tắt, nút đóng, `role="alert"`, cho phép action Retry/Undo; lỗi lưu/validate chuyển sang inline | tất cả | Kit |
| Q8 | Route không có loading/error | CRM: không có `loading.tsx`/`error.tsx`; 50 file `force-dynamic` | Kit `RouteLoading` (skeleton header + bảng) và `RouteError` (ErrorState + reset); gắn vào `(crm)`, `(studio)/portal`, `staff`, rồi CIS, Booking | CRM trước | Kit + Trang |
| Q9 | Mã issue trong cột "By" của Jobs | [05-jobs](shots/cis-admin/05-jobs-1440-light.png); `services/jobs/ops_status_sample_job.py:29` + 22 chỗ khác (`git grep "scheduler:aa-"`) | Đặt principal theo loại job (`scheduler:ops-status-sample`) ở cả 23 chỗ; helper nhãn trong UI ("Scheduler · status sample") cũng map giá trị cũ `scheduler:aa-*` đã nằm trong bảng job/report (dòng lịch sử không đổi được); check mã issue không phân biệt hoa thường | CIS | Dữ liệu/BE + Trang |
| Q10 | Lỗi chữ | Booking `AgencyTiersView.tsx:403-406`, `PersonCell.tsx:7-10`, `AuditLogView.tsx:223-229`; CRM `i18nTags.ts:99`, `i18n.ts:346` | Thêm dấu cách, initials chỉ từ chữ cái (`/\p{L}/u`), `t("By {0}")`, thay UUID bằng tên tour (fallback "an AA tour"), viết lại intro; studio: "Rewrites this month" thay "API Calls/RPM" (chỉ hiện API/RPM khi đại lý có API key), tên nước thay mã ISO (`dashboard.messages.ts:22-24`); mở rộng `check-kit-copy.mjs` bắt ".X" và chuỗi dạng UUID | Booking, CRM | Trang + Kit check |
| Q11 | Badge/nút viết hoa, cỡ nút header lệch | CIS kit `app/_kit/core/primitives.tsx:126,179`, `Buttons.tsx:225` (CRM bản chép `web/app/_kit/core/primitives.tsx:125-126`); [06-tenants](shots/cis-admin/06-tenants-1440-light.png) vs [05-jobs](shots/cis-admin/05-jobs-1440-light.png) | Badge và Button sentence case mặc định (caps opt-in cho trang public); `PageFrame` tự chọn một cỡ cho actions; pill ≤ 2 từ | tất cả | Kit |
| Q12 | Ô ngày native (CIS 14, Booking 5) | CIS `spend/page.tsx:841`, `jobs/JobsTable.tsx:280`; Booking `AgencyBillingView.tsx:307` | Đổi sang `DateField` (cùng hợp đồng YYYY-MM-DD); bật lint cấm `type="date"` | CIS, Booking | Trang + Kit lint |
| Q13 | Bảng ít dòng vẫn đủ chrome; cột tên bị cắt | [03-agency-tiers](shots/booking-admin/03-agency-tiers-1440-light.png), [04-trip-cases](shots/booking-admin/04-trip-cases-1440-light.png) | DataTable: ẩn column picker và pager khi ít hơn một trang (mặc định bật); cột định danh có `minSize` + ưu tiên co giãn; chip thành "Hotel +3" | Booking (+ tất cả) | Kit |
| Q14 | Lỗi a11y nhỏ | axe: select Spend không tên, sparkline focus được trong `aria-hidden` (`overview/_status/Panels.tsx:100`), helper login 2,82:1, nút đăng nhập chữ trắng trên vàng 2,49:1 ([audit/cis-admin.md](audit/cis-admin.md) #16, #17) | `aria-label`, `tabIndex=-1` cho chart trang trí + tóm tắt bằng chữ, helper dùng `--aa-muted`; nút vàng dùng chữ mực hoặc nền `accentDeep` (kit `Button` primary, nên mọi app cùng đổi) | CIS (+ kit Button) | Trang + Kit |
| Q15 | Font Google tải lúc chạy, lỗi CSP mỗi trang | CIS `app/layout.tsx:55-58`, `lib/securityHeaders.ts:34-35`; CRM `web/app/layout.tsx:49-52`; Booking `app/layout.tsx:49-53`; kit `_kit/core/tokens.css:267-270` | Kit thêm một module `fonts.ts` (`next/font` tự host Fahkwang/Poppins/JetBrains Mono, đặt `--font-*` mà `tokens.css` đã đọc); layout mỗi app chỉ import nó; font script riêng (Booking Satisfy, TP) giữ ở app; bỏ `fonts.googleapis.com` khỏi CSP | CIS, CRM, Booking | Kit + layout |
| Q16 | Ô số ngày bị kẹp im lặng; thiếu og:image; nav site bị cắt | TP `components/site/HomeSearch.tsx:32-49`; TP `app/tours/[slug]/page.tsx:68`; site `site.css:88` | Gợi ý "2-30 days" + thông báo khi sửa, khoảng đọc từ settings; og:image mặc định 1200x630; fade cạnh phải nav | TP, site | Trang |
| Q17 | Bảng Figma coverage cũ | `apps/AA-Booking/docs/figma-coverage.md` dòng 78, 96-99 | Đánh dấu khung B2C "retired (root ADR 0019)", ghi gap hotels grid đã đóng | Booking | Docs |

### 5.2 Việc vừa (2-5 ngày mỗi việc)

| # | Vấn đề | Bằng chứng | Đề xuất | App | Ở đâu |
|---|---|---|---|---|---|
| M1 | Thang chữ/khoảng cách không dùng | CIS 20 giá trị `fontSize`; Booking 829 `text-[Npx]`; CRM 1.873; site 24 cỡ | Kit thêm thang chữ "productive" cố định cho app nghiệp vụ: 12 (caption, sàn) / 13 / 14 (body) / 16 / 20 / 24 px, tái dùng `--aa-text-kicker` 12, `-caption` 13, `-small` 14 sẵn có và thêm các bước còn thiếu; thang fluid `--aa-text-display/h1/h3` (`_kit/core/tokens.css:279-281`, clamp 28-52 px, body 16) chỉ dùng cho TripPlanner và trang thương mại. `TYPE` và `SPACE` trong `tokens.ts` trỏ tới các biến này (CIS, CRM), cùng tên map vào Tailwind `@theme` (Booking, TP); sửa `RADIUS` (`tokens.ts:134`) khớp `--aa-radius-*`; lint `no-raw-font-size` với bulk suppression chỉ được giảm; codemod nửa cỡ 12.5/13.5/11.5/10.5 về bước gần nhất; nâng nhãn 9,5-10 px lên 12 px. (Audit CIS #4 đề xuất bước 11 px; README chọn sàn 12 px theo Atlassian và nguyên tắc §6.4.) | tất cả | Kit |
| M2 | Trang đầu không chỉ việc cần làm | CIS Overview 4.350 chữ; Booking ~21 ô ([01-dashboard](shots/booking-admin/01-dashboard-1440-dark.png)); CRM Home xu hướng viết bằng chữ ([crm-home](shots/crm-portal/crm-home-1440-light.png)) | Kit component `NeedsYouNow` (một dải dùng chung): chỉ mục khác 0, quá hạn trước, số + tuổi cũ nhất + một hành động; gập phần còn lại thành tóm tắt một dòng; ẩn ô có nguồn chưa xây thay vì "Not available yet" (Booking `MyWorkBand.tsx:273`). Kit `KpiTile` thêm `href`/`onClick` (bỏ wrapper `MyWorkTileLink`, Booking `MyWorkBand.tsx:154`), delta so kỳ trước, sparkline, mục tiêu (mục tiêu sửa trong admin); tiền nguyên đô trong ô, có cent trong bảng. Áp cho Booking dashboard và CRM Home ở đây; CIS Overview ở M9 | CIS, Booking, CRM | Kit + Trang |
| M3 | Tab trong tab, tab bị cắt | [04-tenant360](shots/cis-admin/04-tenant360-1440-light-full.png), [07-settings](shots/cis-admin/07-platform-settings-1440-light.png); `TenantDetail.tsx:557-576` | Kit `Tabs` có menu "More" + gợi ý cuộn; Settings: danh sách nhóm bên trái có đếm; Tenant 360 gom thành 5 tab (Content, Usage & money, Brand & markets, People, Audit) | CIS (+ tất cả) | Kit + Trang |
| M4 | Điện thoại: card lặp cột, tường filter | [08-mobile](shots/booking-admin/08-mobile-390-price-setup-dark-and-cases-light.png); [studio-content-390](shots/crm-portal/studio-content-390-light.png); 03-bills-390 (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/shots/cis-admin/03-spend-bills-390-light-full.png`) | DataTable: meta `priority` cho cột; template điện thoại "tiêu đề + trạng thái / một dòng phụ / một dòng meta + More". FilterBar: ô tìm + nút "Filters (n)" mở bottom sheet + chip filter đang bật + "Clear filters" | tất cả | Kit |
| M5 | Nav quá tải | Booking `ui/local/nav.tsx:122-141`; CRM `web/lib/nav.ts:46-69`; CIS 55 mục | Booking tách nhóm "Pricing" (setup → rules → tiers → policy → seasons → events → calculator); CRM ghim Pipeline, Inbox, Clients, Tasks, mỗi mục một icon, đổi "Client bookings" / "AA bookings"; CIS: một breadcrumb duy nhất sinh từ `lib/adminIa.ts` + lá (tên tenant/tour), bỏ 20 breadcrumb trong trang lệch IA ([audit/cis-admin.md](audit/cis-admin.md) #12); kit `NavGroup` nhớ nhóm người dùng đã mở; sentence case | Booking, CRM, CIS | Kit + Trang |
| M6 | Price setup khó quét | [02-price-setup](shots/booking-admin/02-price-setup-1440-light.png); `WorkbenchView.tsx:203-230` | Kiểm tra gọn thành thanh "4/7" + tooltip; một nút bước tiếp theo mỗi hàng, phần còn lại vào `RowMenu`; KPI bấm được để lọc | Booking | Trang |
| M7 | Form CRM rời rạc | [crm-proposal](shots/crm-portal/crm-proposal-1440-light.png); 17 `type="date"`, 22 `DateInput` | Đưa hành vi đọc lại của `DateInput` vào kit `DateField`; kit form hook (validate on blur, xoá lỗi khi sửa, focus lỗi đầu, chặn rời trang khi chưa lưu); một thanh "Save changes" dính; cảnh báo hạn đã qua (ngưỡng trong admin); kit `FileDrop` | CRM (+ tất cả) | Kit + Trang |
| M8 | Pipeline và Clients | [crm-pipeline](shots/crm-portal/crm-pipeline-1440-dark.png); [crm-clients](shots/crm-portal/crm-clients-1440-light.png); `BoardView.tsx:363-413`; `clients/page.tsx:133` | Card: tiêu đề, khách, ngày, giá USD, một chip khẩn nhất, avatar, tag "+n"; header cột = số + tổng USD. Clients dùng DataTable (Name, Trips, Last trip, Source, Added), "New client" làm primary | CRM | Trang |
| M9 | Overview CIS quá dày | [01-overview](shots/cis-admin/01-overview-1440-light-full.png) | Dùng `NeedsYouNow` của M2 cho "N things need you" + Apps trên cùng, gập 10 khu còn lại sau tóm tắt một dòng; gộp change marker theo giờ; card sự cố hiện câu ngắn + link Runbook thay text CloudWatch; filter vào sheet trên điện thoại | CIS | Trang |
| M10 | Monthly bills | 02-bills (ảnh trong kho media: `docs/audits/2026-12-01-S300-uiux-advisory/shots/cis-admin/02-spend-bills-1440-light-full.png`) | Nhóm theo tháng có dòng tổng (hoặc ma trận tháng x account), ẩn cột toàn 0, `Money` in số âm `−$0.16`, chú thích 3 trạng thái Estimated/Closed/Final | CIS | Trang + Kit `Money` |
| M11 | `confirm()`/`alert()` trình duyệt: CIS 23, CRM 6, Booking 2 | CIS `master-content/page.tsx:1093`, `places/MergesTab.tsx:189`; CRM `web/components/pipeline/TripPanel.tsx:301`, `web/components/team/TeamAdmin.tsx:125`; Booking `pricing/workbench/_parts/ComponentsDrawer.tsx:200` | Đổi sang `ConfirmModal` (nêu tên đối tượng và hậu quả, kiểu destructive); câu "unsaved changes" của studio (`BrandFacts.tsx:347`) dùng guard rời trang của kit form hook (M7); lint cấm `window.confirm/alert` | CIS, CRM, Booking | Trang + Kit lint |
| M12a | Planner: chuỗi vô nghĩa vẫn "60 places match" (lỗi tin cậy, làm trước M12b) | [gibberish](shots/tripplanner/plan-search-gibberish-1440-light.webp); [audit TP](audit/tripplanner-and-site.md) F2 | Ngưỡng tương đồng tối thiểu (setting trong admin, không hằng số) + empty state thật (giữ query, gợi ý chip, "search all countries", log truy vấn rỗng làm tín hiệu thiếu nội dung) | TP | Trang + BE |
| M12b | Planner: panel, cỡ chữ, số ngày | [plan-390](shots/tripplanner/plan-390-light.webp), [route-picked](shots/tripplanner/plan-route-picked-1440-light.webp) | Panel gập thành ô tìm + "Filters (n)" sau khi người dùng thao tác, bottom sheet trên điện thoại; một bộ chọn quốc gia; một định nghĩa "days" ("4 stops over 7 days"); 11 px → token; `h1` ẩn, skeleton danh sách tuyến | TP | Trang + BE |
| M13 | Bản đồ planner không theo dark mode | `components/MapView.tsx:254`; `lib/map-engine/engine.ts:62` | Map engine đọc style URL + bảng màu layer từ biến CSS kit, `setStyle` khi đổi `data-theme`; làm ở `lib/map-engine` canonical để bản chép ở CRM cũng có | TP, CRM | Thư viện chung |
| M14 | Trang giá không so sánh tier | [pricing](shots/site/pricing-1440-light.webp) | 3-5 dòng "what you get" cho tier đang chọn + bảng so sánh 5-8 thuộc tính khác nhau, sinh từ `content/pricing.json` (snapshot plan settings của CIS), tab theo sản phẩm trên điện thoại | site | Trang |
| M15 | Không đo được a11y và vitals liên tục | không có `useReportWebVitals` trong CIS frontend (grep); axe chỉ chạy tay | axe (Playwright) trong UI smoke của mỗi app Next.js; một hook kit gửi Web Vitals về một trang observability trong admin CIS (0 USD, không dùng dịch vụ trả phí); Lighthouse CI cho `/plan` | tất cả | Kit + CI |

### 5.3 Việc lớn (1-3 tuần, nên chia lát)

| # | Vấn đề | Bằng chứng | Đề xuất | App | Ở đâu |
|---|---|---|---|---|---|
| L1 | Codemod chữ/khoảng cách sau M1 | xem M1 | Codemod theo vùng (shell → bảng → trang), mỗi PR giảm số suppression; xong vùng nào khoá vùng đó | tất cả | Trang |
| L2 | Hai bộ khung trong app đại lý | [crm-home](shots/crm-portal/crm-home-1440-light.png) vs [studio-dashboard](shots/crm-portal/studio-dashboard-1440-light.png); `CrmShell.tsx` 357 dòng vs `_kit/local/studio/*` ~1.650 dòng | Một khung trên `ShellFrame`: một tên sản phẩm, một top bar (breadcrumb, Cmd/Ctrl K, thông báo, menu tài khoản chứa ngôn ngữ, theme, đăng xuất), một bottom bar điện thoại (Home, Pipeline, Inbox, Content, More), một cây `NavGroup` | CRM | Kit + Trang |
| L3 | Trang bản ghi là một cột dài | [crm-trip](shots/crm-portal/crm-trip-1440-light.png); [05-trip-case-detail](shots/booking-admin/05-trip-case-detail-1440-light.png); Tenant 360 14 tab | Kit `RecordLayout`: trái = dữ kiện chính, giai đoạn, người phụ trách; giữa = tab (Overview, Conversation, Proposal, Money, Travel, Documents); phải = khách, task, tag; tab "History" dùng chung (ai, gì, trước/sau, lúc nào, lọc, export). Dùng cho trip CRM, hồ sơ khách, trip case Booking, Tenant 360 | CRM, Booking, CIS | Kit |
| L4 | Năng suất người dùng thạo | `savedViews.ts:3`; `CommandPalette.tsx:3-11`; `Sidebar.tsx:62` | Saved view lưu server (cá nhân + nhóm, link được); Drawer/tabs/trang lên URL; gộp 4 palette riêng (CIS `app/_kit/CommandPalette.tsx`, Booking `ui/local/CommandPalette.tsx`, CRM `SearchPalette.tsx`, studio `PortalCommandPalette.tsx`) thành một kit core `CommandPalette` có registry: mỗi app đăng ký nguồn tìm và hành động theo vai trò ("New booking", "Retry job"); registry phím tắt + `?` | tất cả | Kit + BE nhỏ |
| L5 | Nền token cho giai đoạn sau | `tokens.ts:36-46` (tên theo sắc), `DataTable.tsx:140,405` (cờ `compact`) | Đổi tên token theo vai trò (warning, info, neutral, accent) + cặp foreground; 3-4 tầng bề mặt cho hai theme; density thành `data-density` toàn app, mặc định trong admin settings + chọn riêng từng người; cân nhắc Radix dưới Modal/Drawer/RowMenu/Tabs, giữ API | tất cả | Kit |
| L6 | Ảnh và nội dung trình diễn | [home-destinations](shots/tripplanner/home-destinations-1440-light.webp) | Độ phủ ảnh theo nước/tour là KPI trong admin CIS; danh sách "featured" là danh sách tuyển chọn sửa được trong CIS; fallback dùng ảnh tuyển chọn từ thư viện ảnh CIS | CIS, TP | Dữ liệu/BE + Trang |

**Thứ tự gợi ý:** Q1-Q2 + M12a ngay (lỗi thật) → một PR kit Q3-Q8 + Q11 → M1 + M15 (để từ đây có guard) → M2, M4
(mẫu kit dùng nhiều nhất) → việc trang theo app → L-series theo lát.

**Không đưa vào bảng** (thấp, xem audit gốc): CIS #14 Tenants (KPI lặp, banner 6 dòng, nút "Offboard" đỏ mỗi hàng:
xử lý bằng nguyên tắc §6.3), #19 mã nội bộ trong nhãn ("A1 · master rewrite (S1)"), #20 My work bỏ trống bề ngang;
Booking F10 audit log, F12 stepper trip case; CRM F9 trang Settings một cột; TP F7 bản đồ "Where you go", F15. Mỗi PR kit chạy `kit-sync`, smoke 1440/390, light/dark
trên cả 4 app (`skill/aa-ui-verify`).

## 6. Nguyên tắc thiết kế đề xuất cho AA

1. **Kit trước, trang sau.** Mẫu nào xuất hiện ở hai nơi thì thuộc kit; không biến thể riêng từng trang (ADR 0016).
   Mỗi phát hiện của audit này đều kèm cột "Ở đâu" vì lý do đó.
2. **Việc cần làm trước, số liệu sau.** Trang đầu mỗi app mở bằng hàng đợi "Needs you now" có số đếm và một hành động;
   biểu đồ và KPI đứng sau (Lemax https://lemax.net/operations/ ; Stripe Home https://docs.stripe.com/dashboard/basics ;
   https://www.nngroup.com/articles/dashboards-preattentive/).
3. **Một hành động chính mỗi màn.** Nút primary duy nhất trong header; hàng bảng tối đa một nút, còn lại vào `RowMenu`;
   hành động xoá không đứng cạnh hành động chính.
4. **Chữ đọc được là sàn, không phải tuỳ chọn.** Không chữ dưới 12 px trong app nghiệp vụ (`--aa-text-kicker` đã là
   12 px; ngoại lệ duy nhất: kicker in hoa 11,5 px của trang public), tương phản 4,5:1 cho chữ, 3:1 cho viền/focus,
   vàng thương hiệu chỉ là nền, viền, icon (https://atlassian.design/foundations/typography ;
   https://www.w3.org/WAI/WCAG22/quickref/).
5. **Ngôn ngữ của người dùng.** Nhãn người đọc trước, mã kỹ thuật sau (mono, chữ phụ); không UUID, mã issue, tên job
   kind thô trong UI; sentence case; UI mở bằng tiếng Anh, tiếng Việt khi người dùng chọn; tiền chỉ USD.
6. **Tiết lộ dần, tối đa hai tầng.** Mặc định thường dùng trước, "Advanced" sau; ngưỡng nào cũng sửa được trong admin
   settings nhưng không đổ hết lên một màn.
7. **Tenant chỉ thấy nội dung.** Điểm, cờ nội bộ, chi phí LLM chỉ ở trang staff; cột và filter điểm bị ẩn (không chỉ
   disable) với vai trò tenant.
8. **Điện thoại là bố cục riêng.** Card 3 dòng, filter trong sheet, bottom nav; không thu nhỏ bảng desktop.
9. **Trạng thái nào cũng được thiết kế.** Loading theo thời lượng, empty có lý do + một nút, lỗi cạnh nguyên nhân, việc
   dài có tiến độ và nút huỷ.

### Checklist UI cho mỗi PR (dán vào PR template của app frontend)

```
UI checklist
- [ ] Uses kit components/tokens only: no raw px font size, no raw colour, no native date input, no window.confirm/alert
- [ ] Kit change made in AA-CIS-App app/_kit/core and synced (tools/kit/kit-sync.sh); no edit to a kit copy
- [ ] One primary action per view; destructive actions in RowMenu + ConfirmModal
- [ ] Admin/CRM page sets its h1 and document title through PageHeader (public sites: own h1 + metadata)
- [ ] Text contrast >= 4.5:1, UI/focus >= 3:1 in light AND dark; brand gold not used as text
- [ ] Targets >= 24x24 px; keyboard path works; focus visible and not hidden by sticky bars
- [ ] Loading (skeleton), empty (reason + one action), error (inline, persistent) states present
- [ ] Checked at 1440 and 390, light and dark; no horizontal scroll; phone card shows <= 4 fields
- [ ] Copy: English default, sentence case, no issue IDs / UUIDs / raw job kinds; USD only
- [ ] Tenant-facing view shows content only (no internal scores)
- [ ] Any new threshold/limit is an admin setting, not a constant
- [ ] Booking: Figma coverage row updated if a Figma screen is touched
- [ ] Screenshots attached (key ones, compressed <= 500 KiB)
```

Mục nào kiểm được bằng máy thì biến thành guard (lint kit, `check-kit-copy.mjs`, axe trong UI smoke, test RBAC route)
và bỏ khỏi checklist khi guard chạy, đúng cách repo đã làm với màu.

## 7. Đo lường UX

Dev chưa có người dùng thật, nên đo theo hai lớp: **đo máy ngay bây giờ** (chạy được trong CI, 0 USD) và **đo người**
khi có đại lý pilot.

| Chỉ số | Đo gì | Cách đo ở AA | Mục tiêu đề xuất | Nguồn |
|---|---|---|---|---|
| Task success rate | % nhiệm vụ làm xong không cần trợ giúp | 5-8 nhiệm vụ chuẩn mỗi app (ví dụ: tạo quote 2 phương án, tìm booking chưa thanh toán, đổi một ngưỡng có lý do, viết một bài từ tour); 5 người mỗi vòng | ≥ 80 % | https://www.nngroup.com/articles/success-rate-the-simplest-usability-metric/ ; https://www.nngroup.com/articles/why-you-only-need-to-test-with-5-users/ |
| Time on task | thời gian hoàn thành nhiệm vụ | Bản máy: Playwright chạy kịch bản nhiệm vụ với danh tính E2E, đo số bước + thời gian chờ mạng mỗi release; bản người: bấm giờ khi test | giảm theo release; số click không tăng | https://www.nngroup.com/articles/usability-metrics/ (task time) |
| Error rate | lỗi validation, 4xx/5xx do người dùng gây ra, thao tác huỷ/undo | Phía server: đếm 422/4xx theo route API từ log ứng dụng của API CIS/Booking/CRM; phía client: lỗi validation hôm nay không được ghi ở đâu, nên kit `Field` đếm lần hiện lỗi và gửi cùng endpoint Web Vitals của M15; tỷ lệ submit lỗi / submit theo form | giảm sau mỗi lần sửa form | https://www.nngroup.com/articles/errors-forms-design-guidelines/ |
| SUS | cảm nhận tổng thể (10 câu, 0-100) | Sau mỗi vòng test với pilot; ghi theo app | ≥ 68 (trung bình ngành), hướng tới ≥ 80 | https://measuringu.com/sus/ |
| SEQ | độ khó từng nhiệm vụ (1 câu, 1-7) | Hỏi ngay sau mỗi nhiệm vụ | ≥ 5,5 | https://measuringu.com/seq10/ |
| INP / LCP / CLS | độ phản hồi, tải, ổn định bố cục | `useReportWebVitals` qua một hook kit → endpoint CIS → trang observability; p75 tách mobile/desktop; Lighthouse CI trên `/plan` | INP ≤ 200 ms, LCP ≤ 2,5 s, CLS ≤ 0,1 | https://web.dev/articles/vitals |
| Lỗi accessibility | số vi phạm axe serious/critical | axe trong UI smoke mỗi app, 1440/390, hai theme | 0 serious/critical trên trang mới; giảm dần trang cũ | https://www.w3.org/WAI/WCAG22/quickref/ |
| Kit drift | mức lệch khỏi kit | đếm suppression của lint kit (font size, date, confirm, accent text) mỗi PR, như `eslint-suppressions.json` của CRM | chỉ được giảm | https://atlassian.design/foundations/tokens/design-tokens |
| Khung HEART | gom chỉ số theo Happiness, Engagement, Adoption, Retention, Task success | dùng khi có tenant thật để chọn 1-2 chỉ số cho mỗi tính năng lớn | – | https://research.google/pubs/measuring-the-user-experience-on-a-large-scale-user-centered-metrics-for-web-applications/ |

Đo lại sau mỗi đợt sửa bằng đúng bộ script của audit này (cùng trang, cùng biến thể), so điểm theo bảng §4.1.

## Giới hạn của audit

- Booking chấm trên bản build `origin/main` với dữ liệu mock vì phiên E2E hết hạn và đăng nhập lại cần MFA; trang
  Commercial (Q1) kiểm bằng code + node, cần verify live khi có phiên.
- CRM: chưa kiểm staff console `/staff`, vai trò viewer/agent/assistant, giao diện tiếng Việt, luồng ghi (không submit
  form), bẫy bàn phím trong drawer.
- CIS: không lặp lại các mục đã có trong `docs/audits/2026-11-17-S283-fe-audit/README.md`.
- Độ phủ: CIS 12 trên 55 mục nav, Booking 14 trang (mock), CRM 12 + studio 7 trang, TripPlanner 6 loại trang, site 1
  trang. Chưa kiểm ở app nào: giao diện tiếng Việt (chỉ thấy có nút EN/VI), trang đăng nhập Cognito managed login
  (`staff-auth`), luồng ghi (tạo quote/booking/proposal), e-mail và PDF xuất ra (proposal, hoá đơn), trình đọc màn
  hình thật (chỉ axe + Tab stop đầu).
- Một số số đo (CRM network idle, thời gian TripPlanner) nằm trong file thô ở scratchpad không commit, đo từ WSL không
  throttle: dùng để so tương đối giữa các trang, không phải số field.
- Nguồn §7 (NN/g success rate, 5 users, MeasuringU SUS/SEQ, HEART) không nằm trong ghi chú `research/`; đã kiểm link
  mở được và hai mốc SUS 68, SEQ ~5,5 khớp nguồn ngày 01/12/2026.
- Nguồn thị trường là trang công khai của vendor (nói sản phẩm có gì, không nói làm tốt đến đâu).

> Hai ảnh `shots/cis-admin/02-spend-bills-1440-light-full.png` và `03-spend-bills-390-light-full.png` chỉ nằm trong kho media (chúng hiện số tài khoản AWS, không để trong repo công khai).
