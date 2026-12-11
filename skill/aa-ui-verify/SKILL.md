---
name: aa-ui-verify
description: Kiểm tra giao diện trước khi báo xong — admin AA-CIS (frontend/), tenant portal / Content studio (AA-Partner portal/) và CRM web (AA-Partner web/), Next.js với UI kit app/_kit — build, Visual trong runner, UI smoke, mở trang bằng browser, screenshot desktop/mobile/light/dark, console và network lỗi, dữ liệu thật, tuân thủ kit. Dùng mỗi khi sửa hoặc thêm trang, component, bảng, drawer, khi rà ảnh toàn portal, hoặc khi Nghiệp báo "UI không hiện / sai". Merge, deploy backend và đánh Done thuộc aa-ship. Video UAT / video giới thiệu thuộc aa-uat-video.
---

# aa-ui-verify

> Lớp AA (overlay) của skill generic [`project-ui-verify`](../kit/project-ui-verify/SKILL.md) (kit dự án mới, tiếng Anh, AA-1103): quy trình chung nằm ở đó; skill này chỉ thêm phần riêng của AA. Đổi quy tắc chung thì sửa skill generic trước.

Build pass không chứng minh trang chạy. Agent phải **nhìn thấy** trang rồi mới báo xong.
Bài học của vùng này: `aa-lessons/lessons.md` mục "Frontend" (phân trang server, Playwright chờ có trần, tràn ngang
mobile, hydrate trước khi `fill`) — đọc trước khi sửa trang.

## 0. Luật sản phẩm cho mọi UI (tech lead chốt; review FE kiểm từng điều)

Áp cho mọi app (CIS admin, tenant portal / Content studio, CRM web, Booking admin, TripPlanner, trang thương mại). Brief
lane UI phải nhắc các luật này; reviewer coi vi phạm là lỗi lớn.

- **Không mã issue trong chữ người dùng thấy** (S255): không "AA-919", "(AA-850)" trong JSX, guide/help, `detail` API hiện
  lên UI, nhãn seed; tả tính năng bằng lời. Mã issue chỉ ở comment code, tên test, commit/PR, implementation note. Sửa
  một frontend thì thêm lint/test guard nếu chưa có.
- **Tiếng Anh mặc định, không trộn ngôn ngữ** (S249, S255): ngôn ngữ UI = lựa chọn rõ của người dùng (cookie/profile) →
  English; `default_locale` của tenant/agency không tự đổi ngôn ngữ UI (định dạng ngày/số theo ngôn ngữ đã chọn). Tiếng
  Việt (nếu có) là ngôn ngữ thứ hai thật: i18n cấp kit, một nút chuyển, mọi chuỗi trong catalog, không chuỗi tiếng Việt
  viết cứng. Kiểm mặc định này trong lượt kiểm live.
- **Nhất quán, không làm lẻ một trang** (S252: "mọi thứ cần làm đồng bộ và chuyên nghiệp"): trước khi thêm control riêng
  một trang (chuyển ngôn ngữ, guide/help, filter, export, empty state, action ở header), xem kit hay setting toàn app có
  nên giữ nó không; không thì xây trong kit để mọi trang dùng. Guide trong trang theo một mẫu Guide chung.
- **Ngưỡng và chính sách sửa được trên admin, không viết cứng** (S278, S279; handbook W7): giá trị chính sách kinh doanh
  (giá, hiệu lực báo giá, biên lợi nhuận, cọc/huỷ, mùa, hạng, tiền tệ) và mọi ngưỡng vận hành (gate chất lượng, sàn độ dài,
  rate limit, trần theo đại lý, cap chi tiêu, số lần thử, thời gian lưu) là dữ liệu có version + trang admin cho vai
  administrator (maker-checker, audit, lịch sử khi cần), seed giá trị đã duyệt, code đọc qua một reader. Env var hay
  YAML registry một mình không đủ. Chỗ đặt: Booking Pricing › Policy, CIS trang setting LLM/AI gateway, CRM Settings.
  `tools/workflows/lane.js` luôn thêm lens review "settings, not hard-coded" (finding chặn).
- **Admin hiện account ID AWS, không nhãn nội bộ** (S255): trang admin (cost-ops, platform cost, setting LLM, mọi chỗ
  chọn account) không in "acc1/acc2/acc3"; backend trả ID từ config runtime (env ECS/Lambda hoặc STS), UI hiển thị. Repo
  app public nên ID không nằm trong code/docs; giá trị nội bộ trong code/DB (`account_route = 'acc3'`,
  `llm_call_log.account`) giữ khoá ngắn được.
- **Tenant chỉ thấy nội dung** (S232, S270): tour viết lại T2 và bài T9 luôn giao cho tenant dù kết quả gate thế nào
  (approved / held / flagged); phía tenant không chặn "held", không điểm, mã gate, câu bị flag hay thuật ngữ kỹ thuật —
  bán sản phẩm, không bán kỹ thuật. Mọi dữ liệu chất lượng (kết quả gate, lý do held, câu flag + hành động cắt/viết lại,
  "writer được đưa gì", thống kê lỗi gate) chỉ ở admin (Writing Lab, `/admin/atom-curation`). Báo cáo cho tech lead: nói
  "đại lý nhận đủ X/X" (từ API tenant) và riêng "tín hiệu cho Writing Lab: M/X dưới ngưỡng", không "N đạt / M cần duyệt".
- **Chỉ USD** (S295): toàn hệ (trang thương mại, gói/giá, hoá đơn SaaS, giá AA cho đại lý, báo giá CRM) chỉ hiện USD. Không
  đề xuất VND hay hiển thị đa tiền tệ; ẩn tiền tệ khác bằng setting admin "Enabled currencies" (không xoá cột; code vẫn hỗ
  trợ VND/EUR). Nhà cung cấp báo giá tiền địa phương → nhân viên quy USD theo tỷ giá hợp đồng, ghi bản gốc ở Notes.
- **Trang thương mại (AA-Website): chỉ tiếng Anh, chỉ USD** (S295): không trang `.vi`, không hreflang, không nút đổi ngôn
  ngữ, không giá VND; đây là ngoại lệ của quy ước `.vi.md` chỉ cho repo đó.
- **Booking admin phủ mọi màn Figma** (S253): kể cả màn spec cũ đánh dấu "cố ý không làm". Nội dung/hành động thuộc CIS
  (mật khẩu, mời, nội dung nước/điểm đến/hoạt động/template) vẫn làm màn: hiện dữ liệu CIS chỉ đọc ("From CIS") + link
  "Edit in CIS ↗", hoặc gọi API CIS qua BFF. Hộp xoá cứng thành hành động mềm (deactivate, archive, cancel) đúng layout
  Figma. Ownership quyết định dữ liệu sửa ở đâu, không quyết định màn có hay không. Audit so ảnh Figma với live chạy sau
  cùng, khi mọi việc khác đã xong.

## 1. Trước khi viết code

- Đọc `frontend/AGENTS.md` của AA-CIS-App: Next.js 16 có breaking changes — đọc guide trong
  `node_modules/next/dist/docs/` trước khi viết code FE (áp dụng cả `portal/` và `web/` của AA-Partner).
- Trang mới ráp từ kit `app/_kit/` (DataTable, Drawer, Modal, Toast, PageHeader, Tabs, Badge, StatusBadge,
  EmptyState/ErrorState/Skeleton, apiGet/apiSend). Không tự viết lại bảng/modal.
- Kit của `portal/` và `web/` (AA-Partner) là bản copy byte của AA-CIS-App `frontend/app/_kit` (check "Vendored CIS
  copies"): sửa file ở CIS trước, rồi chép sang.
- Fetch dữ liệu bằng react-query. Không fetch trong `useEffect` (React Compiler lỗi `set-state-in-effect`).
- Style: inline style + brand token, **không** Tailwind `className`. Kit prop khác legacy: EmptyState `description`
  (không phải `sub`), Badge `tone` (không phải `color`/`variant`).
- Mở rộng trang có sẵn trước khi tạo route mới (ví dụ Tenant 360 là panel inline trong trang Tenants; Kit demo là tab
  trong Settings).
- Làm ADMIN trước, TENANT sau; mỗi issue một PR.

## 2. Build

```
export PATH="$HOME/.nvm/versions/node/v22.22.3/bin:/usr/local/bin:/usr/bin:/bin"
cd frontend && npm run lint && npm run build
```

Node mặc định 18 sẽ fail. tsc trong build bắt lỗi prop mà eslint bỏ sót.

- Tenant portal: code ở **AA-Partner `portal/`** (cùng lệnh, `cd portal`). `portal/` của AA-CIS-App là bản đóng băng,
  không deploy — không sửa.
- CRM web: AA-Partner `web/` → `npm test && npm run build`.
- Máy WSL ít RAM: mỗi lúc chỉ một `next build` / Playwright.

## 3. Kiểm trước merge (CI) và trên Dev (sau merge)

1. **Không còn preview Vercel** cho admin CIS và Booking admin (AA-911, S272: hai project Vercel, `vercel-deploy.yml`,
   host Preview cố định `aa-cis-preview.` / `booking-preview.` và label `preview-signin` đều đã bỏ). Trước merge: check
   bắt buộc **`Visual (next start, …)`** (`visual.yml`, `next build` + `next start` trong runner, trang công khai + kit
   gallery; Booking có API giả) — đọc artifact ảnh + bảng trang × 4 trong job summary. Trang staff CIS có đăng nhập
   **không có kiểm trước merge** (xem bảng ở bước 3). Sau merge: `Deploy Admin Dev`
   (CIS / Booking) deploy lên ECS (`aa-cis-dev-admin`, `aa-booking-dev-admin`) rồi tự chạy smoke + visual trên host thật.
   CRM web (`deploy-web-dev.yml`) và Content studio deploy lên ECS sau merge, cũng không có preview.
2. **Smoke tự động** (chỉ là sàn tối thiểu, trang vừa sửa vẫn kiểm tay các bước dưới):
   - **CIS sau mỗi deploy** (`deploy-admin-dev.yml` job `smoke-production` → `ui-smoke.yml`): spec công khai
     (`smoke-public`) + **smoke có đăng nhập** (project `smoke`, spec gắn tag `@staff`, ảnh desktop/mobile × light/dark)
     bằng người dùng Cognito E2E trên `https://aa-cis.lumiguides.it.com`, vai **content**; trang vai đó không được mở
     phải chuyển về trang đích (`frontend/lib/rbac.ts` `PAGE_RULES`). Sau đó `visual-production` chụp các trang push đổi.
   - **Danh sách trang của visual CIS** (`tests/e2e/visual/pages.ts`, S294): phủ **mọi route admin động** — `EXCLUDED`
     rỗng. Route động có `path` cố định khi slug là code (ví dụ `/admin/lab/t2-rewrite`), còn lại dùng `openFirst`:
     mở trang danh sách, lấy dòng đầu khớp selector. Dòng có `href` (link) thì đi theo link; dòng DataTable mở bằng
     router push (không có `href`) thì gắn `rowTestId` trên DataTable của kit (`staff-row`, `supply-content-row`,
     `tenant-row`), run focus dòng đầu và bấm **Enter** (phím mở dòng của kit, không bao giờ click — dòng có switch /
     menu thao tác), chờ pathname đổi rồi tự mở lại địa chỉ đó để chụp; run vẫn chỉ đọc. Danh sách rỗng, lỗi tải hoặc
     dòng không mở gì → test **skip** có lý do, không đỏ. Trang vai E2E (read-only, vai content) không được mở theo
     `PAGE_RULES` (trang chỉ-admin) cũng **skip** có lý do → trang đó vẫn kiểm qua mục 3a. Thêm route động mới: thêm
     một dòng vào `pages.ts` (`path` cố định hoặc `openFirst` + test id ổn định); `frontend/lib/visualPages.test.mjs`
     đỏ khi một route động thiếu dòng hoặc test id `openFirst` không có trang nào render. Đổi gì trong
     `tests/e2e/visual/` thì lần visual sau deploy chụp **mọi** trang staff (đỏ ở trang khác không phải do PR đó).
   - **Booking sau mỗi deploy** (`deploy-admin-dev.yml` job `smoke`): `/login` công khai trên
     `https://booking.lumiguides.it.com` (200, header bảo mật, không lỗi console), rồi visual các trang công khai.
   - Chạy lại tay (điều phối, từ `main`): dispatch `ui-smoke.yml` với `base_url=https://aa-cis.lumiguides.it.com`,
     `staff_session=true` (chỉ host production là callback Cognito).
   - Local: `BASE_URL=<URL> npx playwright test --project=smoke-public`. Smoke có đăng nhập **không chạy được từ máy
     local** (role đọc hộp thư chỉ tin `refs/heads/main` + environment `e2e`).
   - Thêm trang = thêm 1 dòng vào danh sách trong `tests/e2e/smoke/ui-smoke.spec.ts`.
   - Verify hoặc smoke sau deploy đỏ (CIS admin, Booking admin, CRM web, TripPlanner web) → workflow tự rollback về
     revision trước và mở issue `deploy-smoke-red` (AA-1119; `docs/ops/runbooks/rollback-ecs.md`). Smoke đỏ vì spec
     lỗi cũng làm bản tốt bị rollback: sửa spec cùng PR đổi chữ/trang, đọc issue trước khi kết luận "UI hỏng".
   - Portal: smoke ở AA-Partner (`e2e/smoke-portal/`, `e2e/playwright.portal.config.ts`), workflow `UI Smoke (portal)`
     tự chạy sau `Deploy Portal Dev` trên `portal.` (đăng nhập partner pool + mã TOTP của user studio e2e, secret
     `E2EPORTALEMAIL` / `E2EPORTALPASSWORD` / `E2EPORTALTOTP`; đăng nhập bằng API key đã tắt từ AA-979 dọn dẹp).
3. Mở trang bằng browser (Claude in Chrome hoặc Playwright), đúng vai. **Không còn đăng nhập staff bằng mật khẩu ở bất kỳ
   host CIS nào** (AA-816 S2, root ADR 0006a A12): API từ chối mọi phiên HS256 (`/auth/verify-admin` → 401 "Password
   sessions are switched off"), `/login` chỉ có "Sign in with company email". Agent không đọc được hộp thư
   `@adventure.asia` nên phần có đăng nhập staff đi qua CI — trừ trang chỉ-admin, agent tự chụp local bằng user E2E CIS
   admin (mục 3a).

   | Cần kiểm | Ở đâu, bằng gì |
   |---|---|
   | Trang công khai, layout chung, trang `/login` | Trước merge: check `Visual (next start)`; local `next start` + browser không đăng nhập |
   | Trang staff trước merge | Booking: `Visual (next start, mocked API …)` có trang staff trên API giả. **CIS: không có** — từ AA-911 (S272) không còn đường nào kiểm trang CIS có đăng nhập trên code CHƯA merge (host Preview cố định đã bỏ; `Visual (next start)` CIS chỉ có trang công khai + kit gallery, không phiên, không API giả; mục 3a đăng nhập trên host production nên chỉ chụp code ĐÃ deploy). Trang staff CIS chỉ được kiểm sau merge: `smoke-production` / `visual-production` (tự chạy sau `Deploy Admin Dev`) và mục 3a. Báo cáo PR ghi rõ "trang staff CIS chưa kiểm trước merge" |
   | Trang vai content sau merge | Smoke production có đăng nhập (tự chạy sau `Deploy Admin Dev`) hoặc `e2e-cognito.yml` |
   | Trang chỉ-admin (`/admin/tenant-qa/quality`, `/admin/writing-memory`, …) | Agent tự chụp local bằng user E2E CIS admin (mục 3a, A10b) |
   | Cut / Edit câu ở Content quality (mẫu AA-916 WM-07) | Cùng phiên mục 3a: chỉ 2 route `…/sentences/apply` mode `cut` / `manual` được ghi, trên tenant tổng hợp Dev |
   | Thao tác ghi admin khác | Phiên E2E admin bị chặn 403 `e2e_read_only`: sau deploy nhờ **Nghiệp** kiểm (hoặc gửi ảnh); báo cáo ghi rõ phần này chưa do agent kiểm |
   | Tenant portal | Key tenant E2E (mục 3b) trên preview hoặc `https://portal.lumiguides.it.com` |
   | CRM web | Phần có đăng nhập: workflow `E2E Dev` (`e2e-dev.yml`, dispatch từ `main`) trên `https://partner-dev.lumiguides.it.com`; trang không đăng nhập mở bằng browser |
   | UI Booking | Agent chưa có tài khoản Booking dùng được: nhờ Nghiệp, ghi rõ "chưa do agent kiểm" |

   **3a. Trang chỉ-admin — user E2E CIS admin (AA-816 A10b, root ADR 0006a A10b; chỉ Dev).** `e2e-cis-admin@e2e-mail.lumiguides.it.com`,
   nhóm `cis-admin`, phiên chỉ đọc (mọi ghi khác GET/HEAD/OPTIONS → 403 `e2e_read_only`) trừ Cut / Edit câu ở Content
   quality. Mã đăng nhập vào prefix `inbound-admin/`, **chỉ admin đọc được** (role MFA admin hoặc permission set Identity Center AA-Admin, AA-1004 S305), nên chỉ chạy local, không có CI:
   1. `aws sts get-caller-identity --profile aa365-sso` (hết phiên → nhờ Nghiệp chạy `aws sso login --sso-session aa-mgmt-sso --no-browser`).
   2. `cd apps/AA-CIS-App && AWS_PROFILE=aa365-sso E2EADMIN=1 npx playwright test --project admin-evidence`
      (spec `tests/e2e/admin-evidence/admin-pages.spec.ts`: đăng nhập 1 lần, retries 0, chụp 1440 + 390 × light/dark,
      thử 1 lệnh ghi phải ra 403 `e2e_read_only`, rồi sign out). Thêm trang = thêm vào `PAGES` trong spec.
   3. Ảnh ở `tests/e2e/results/admin-evidence/` (gitignore) → chép sang root `docs/audits/<ngày>-S<nnn>-<slug>/`.
   Không chụp, không trace khi đang ở `staff-auth` sau khi đã gõ mã. Chưa có user (runbook A10b chưa chạy) thì quay về
   cách cũ: nhờ Nghiệp. Mục 3a chạy trên `https://aa-cis.lumiguides.it.com` (code đã deploy), **không** thay được kiểm
   trước merge.

   Không in hay ghi mã email / token / API key ra file, log hay PR. Rollback đăng nhập mật khẩu (chỉ khi sự cố): runbook
   root `docs/ops/runbooks/legacy-login-flag.md`, mục "Roll back or abort"; cần deploy, không phải bật một công tắc.
4. Với **mỗi trang đã đổi**, ghi lại:
   - Screenshot desktop 1440px và mobile 390px; light + dark.
   - Console: 0 error. Liệt kê warning mới.
   - Network: API của trang 2xx. Có 401/403/500 → đọc response body, đừng đoán (500 thật từng bị tưởng là 401).
   - Dữ liệu: bảng có dòng thật, hoặc đúng empty state. Số đếm khớp với query DB. Dữ liệu > 1 trang → đổi page size,
     sang trang 2, đếm option filter.
   - Mobile 390px: không tràn ngang (`scrollWidth <= clientWidth` của cả trang lẫn khung cuộn chứa bảng). Shell admin
     và CRM cuộn trong `main`: đo trên `main`, không chỉ trên document — document = viewport vẫn có thể giấu một tab
     rộng hơn `main` (S260 F3). Portal: §3b.
   - Hành động chính (nút, filter, drawer, bulk) bấm được và có tác dụng; sau thao tác, chờ trạng thái server (đọc lại
     API hoặc phần tử đích), không chờ chữ thông báo tạm.
5. Nút hay panel phụ thuộc trạng thái (ví dụ Live view chỉ hiện với job do trang tự kích) → thử cả trạng thái có và không.

## 3b. Audit ảnh chụp toàn trang — tenant portal (và admin)

Dùng khi cần rà cả portal chứ không chỉ trang vừa sửa.

1. **Chụp:** chạy smoke portal của AA-Partner local (thư mục `e2e/`), trỏ vào production portal
   (`https://portal.lumiguides.it.com`), lần lượt từng tenant brand:
   `PORTAL_TARGET=fargate BASE_URL=<portal> npx playwright test -c playwright.portal.config.ts --project=portal --workers=1`.
   Từ AA-979 dọn dẹp (S256) portal không còn đăng nhập bằng API key: mỗi tenant cần một user partner pool có membership
   studio trên tenant đó; email / mật khẩu / TOTP seed đọc vào `E2EPORTALEMAIL` / `E2EPORTALPASSWORD` / `E2EPORTALTOTP`
   ngay trong lệnh — không in, không ghi file.
2. **Gom ảnh:** sau mỗi tenant, chép PNG từ AA-Partner `e2e/results/smoke-portal/` sang
   `.tmp-session/<issue>-shots/<tenant>/` (lần chạy sau ghi đè thư mục kết quả).
3. **Review:** agent review mở **từng ảnh** theo nhóm trang và điền checklist: trạng thái (loading/lỗi), empty state,
   nhãn/copy, layout desktop + phone, dark mode, dữ liệu thật, **lộ thông tin nội bộ** (tenant chỉ thấy nội dung —
   mục 0: không gate/held/flag/QA).
4. **Sửa:** một agent sửa gom mọi phát hiện; rồi **một agent verify độc lập** chụp lại và kiểm.

Bẫy khi chụp:

- Chờ dữ liệu xong mới chụp: không còn phần tử `[aria-busy="true"]`.
- Shell portal cuộn bên trong `main[data-pshell=main]`, không cuộn `body` → full-page chỉ ra khung nhìn; đặt kích
  thước viewport theo chiều cao nội dung của `main` trước khi chụp.
- Login smoke: điền key lặp lại tới khi input (đã hydrate) giữ được giá trị (`auth.setup.ts`); điền trước hydrate bị
  React reset im lặng.

## 4. Báo cáo

```
UI verify <trang> — <PR #n>, deploy <xanh / READY>
- Desktop/mobile, light/dark: <ảnh>
- Console: 0 error | Network: <endpoint> 200
- Dữ liệu: <n> dòng, khớp query <…>
- Đã thử: <hành động>
- Còn thiếu / ngoài phạm vi: <…>
```

Lane bằng chứng live nhiều mục (mỗi mục = issue + PR, PASS/FAIL từng mục con, findings F1..Fn) → khung và luật ở
`references/evidence-report.md`.

Không có ảnh hoặc chưa mở được trang → không báo "xong"; nói rõ còn thiếu bước nào. Câu "chạy được" chỉ cho đúng kênh/
vai đã thử thật, có ảnh.
