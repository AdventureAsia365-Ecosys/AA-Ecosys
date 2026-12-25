# AA-TripPlanner-Web

Nguồn sự thật: `apps/AA-TripPlanner-Web/CONTEXT.md` (trang lõi) + `docs/context/*.md`; yêu cầu sản phẩm: Notion "AA_TripPlanner_AI — PRD Canonical v0.3
(Map-First)".

- `frontend/` Next.js standalone trên ECS `aa-tripplanner-dev-web` sau CloudFront (`deploy-web-dev.yml`; Vercel đã bỏ ở
  AA-1038, S272) + BFF same-origin `/api/*` (giữ API key, gửi header `X-TripPlanner-Key`); `backend/` hai
  Lambda sau API Gateway HTTP: `browse/handler.py` (đọc, stateless, cache được; gọi model duy nhất là embedding cho
  search) và `assembly/handler.py` (mọi thay đổi trip + gọi Claude qua Bedrock satellite). Endpoint đọc mới đặt ở
  browse, mọi thứ ghi trip hoặc gọi text model đặt ở assembly.
- Dữ liệu: schema `tripplanner` (key `tp-NNN`; sessions, customers, trip_events, trip_drafts, outbox, narration_cache,
  llm_spend_daily, component_id_map, traveller_accounts) + Model Gateway (`shared.llm_role_config`,
  `llm_model_catalog`, `llm_call_log`). Mọi thứ khác của CIS **chỉ đọc qua view `catalog.*`** (`v_tour`,
  `v_tour_component`, `v_tour_stop`, `v_destination`, `v_tour_retired`…). Pipeline địa danh (extract, geocode, tour
  graph) là của CIS (ADR 0007, schema `geo`); repo này không ghi dữ liệu địa danh — test
  `backend/tests/test_extraction_ops.py` chặn SQL chạm object ngoài danh sách cho phép.
- Đơn vị khách pin: component của catalog (destination + activity + thời lượng), không phải nguyên tour; id component
  từ trước lần flip AA-847 ánh xạ qua `tripplanner.component_id_map`.
- "Send to advisor" là cổng người duy nhất; bắt đăng ký trước khi bàn giao bằng env `REQUIRE_REGISTRATION_BEFORE_HANDOFF`.
  Khách đăng nhập bằng email code (Cognito EXTERNAL), trang `/sign-in`, `/trips`.
- Bàn giao sang AA-Booking: outbox `tripplanner.outbox` → view `tripplanner.v_inquiry_outbox` → Booking
  `bk_inquiry_pull`; hợp đồng `docs/contracts/inquiry.submitted.v1*.json`. TripPlanner không gửi email; email staff
  do Booking gửi.
- Lead của đại lý (`lead.submitted.v1`): CRM / webhook / email theo lead route CIS. Assembly Lambda còn phục vụ M2M
  `/trip/m2m/v1` cho CRM của AA-Partner: kéo lead (scope `tripplanner.leads/deliver`) và, từ 1.1 (AA-1139), module
  TripPlanner của app đại lý `.../tenants/{id}/planner/*` (`assembly/planner_admin.py`: danh sách lead + trạng thái
  giao, usage AI session trong tháng, xoay khoá ký webhook có version ở tp-035; scope `tripplanner.leads/manage`).
  Hai trang dùng: CRM (Settings › Add-ons › Trip planner) và Content studio (Account › Trip planner) cho đại lý
  KHÔNG có CRM add-on (không có CRM agency; CRM API hỏi CIS `tenant.membership.v1` membership studio, actor
  `studio-member:<id>`); cài đặt site (lead route, theme, locale) của studio đi thẳng CIS `/v1/account/tripplanner`.
- Trả lời HTTP của frontend (S294): `/{slug}` trần của một đại lý đang phục vụ (và `/` trên domain riêng của đại lý) là
  **307 không body** sang `/{slug}/plan`, do proxy (`proxy.ts` + `lib/tenantRoot.ts`) trả với Location tương đối; slug
  lạ / tra lỗi thì đi tiếp vào trang (404 / lỗi thử lại), trang giữ `redirect()` làm dự phòng. `/{slug}/plan` mở
  trang đầu của đại lý (tên + tour của đại lý, S322); `?view=map` mở bản đồ. BFF `/api/*`: mọi 5xx có
  body `{"error": "<code>", "request_id": "<id>"}` + header `x-request-id` (`lib/apiError.ts`; upstream 5xx chỉ giữ một
  mã ngắn, route handler ném lỗi → 500 `internal` + một dòng log `bff_error`, env thiếu → 503 `not_configured`); body
  dưới 500 đi nguyên. Trang lỗi chỉ hiện `Reference: <digest>`, không hiện message. CI (`check-agency-render.mjs`) ghim
  cả redirect không body lẫn body lỗi BFF.
- **Map engine dùng chung** (mẫu byte copy có guard của root ADR 0016): bản **canonical** ở TripPlanner
  `frontend/lib/map-engine/` (lõi không framework + binding React mỏng `useMapEngine`, `MANIFEST.json` giữ sha256 từng
  file). AA-Partner giữ **bản byte copy có guard** ở `web/lib/map-engine/` (lockfile `web/map-engine.lock.json`) cho bản đồ
  proposal builder của CRM; không sửa bản copy. Sửa engine ở TripPlanner → `node frontend/lib/map-engine/check-map-engine.mjs --write`
  (manifest cũ làm `npm test` đỏ), merge, rồi `--sync` sang AA-Partner; CI AA-Partner kiểm toàn vẹn, import guard
  (không import code app TripPlanner) và provenance so với manifest trên `main` của TripPlanner.
- Chat lập kế hoạch có bộ lọc dữ liệu cá nhân fail-closed (AA-1186, `backend/assembly/chat_pii.py`): dạng sạch (e-mail,
  SĐT kể cả kiểu VN, CMND / CCCD, hộ chiếu, thẻ, STK, tên tự giới thiệu, ngày sinh, mật khẩu) bị thay bằng placeholder;
  thứ gì trông như dữ liệu cá nhân mà không cắt sạch được thì từ chối trước mọi lời gọi model (không dòng ledger). Corpus
  `backend/tests/fixtures/chat_pii_corpus.json` là cổng CI: thêm case khi phát hiện lọt.
- Bật / tắt chat lập kế hoạch theo đại lý (AA-1186, S319): CIS setting `tripplanner.ai.plan_chat_enabled`; đại lý pilot
  mặc định **tắt** (`is_pilot` trên `catalog.v_tenant_tripplanner_v1`). Tắt thì tab chat ẩn và API từ chối, kể cả trang
  đang mở. Cách bật: `docs/ops/runbooks/pilot-agency-onboarding.md`.
- Red-team AI của chat lập kế hoạch: invoke trực tiếp chỉ cho operator của assembly Lambda (`{"redteam": {...}}`, chỉ
  dev / test / local; mặc định dry run, chạy thật cần `apply` + `stop_usd`), stage ledger `adhoc_aa1166_redteam_tp`
  (chi tiết: `docs/context/backend-and-jobs.md` mục operator-only direct invokes).
- Chịu lỗi provider (AA-1280): route Bedrock thử acc3 rồi acc1 (role invoker acc1, env `BEDROCK_*_PAYER` do Infra
  `tripplanner_llm_acc1.tf` đặt), nên acc3 từ chối thì acc1 trả lời. Phần chia budget theo connection
  (`catalog.v_llm_connection_cap_v2`, dòng của TripPlanner sửa ở CIS AI gateway > Budgets) chặn fail-closed: không đọc
  được thì không gọi. Diễn tập failover: invoke `{"failover_drill": {...}}` (stage `adhoc_aa1280_drill_tp`), chạy cùng
  CIS và CRM bằng `tools/llm/aa1280_failover_drill.py`. Chữ của TripPlanner chỉ chạy trên profile `us.` (ADR 0009
  quyết định 10): gateway gọi bản `us.` của wire id `global.` (`backend/shared/inference_geo.py`), acc1 cấp quyền các
  profile đó (`tp_us_models`); embedding tìm kiếm vẫn `global.` (quota `us.` 20 rpm cố định), chờ tech lead quyết.
- Tài nguyên AWS (Lambda, API Gateway, OIDC deploy role, trust Bedrock) ở AA-CIS-Infra `accounts/aa365/tripplanner.tf`.
