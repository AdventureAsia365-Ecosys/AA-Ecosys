# DB Schema — nguồn sự thật (Nghiệp chốt 03/10/2026, S209)

Shared RDS acc2 (`aa-cis-dev-db`, us-west-1) dùng chung bởi **CIS, TripPlanner, AA-Booking và AA-Partner (CRM)**, mỗi
app một schema: CIS (`silver_aa_internal`, `gold_aa_internal`, `acp_*`, `geo`, `catalog`, phần lớn `shared`),
TripPlanner (`tripplanner`, key `tp-NNN`), Booking (`booking`, key `bk-NNN`, role `booking`), CRM (`crm`, key `crm-NNN`,
role `crm_app`, migration chạy `crm_owner` qua DB Migrate). Tên bảng/cột đổi theo migration: **không nhớ, không đoán**.

## Quy tắc BẮT BUỘC
- **Chủ sở hữu schema** (repo nào migrate schema/bảng nào, key version): `docs/database/schema-ownership.md`. App không
  bao giờ migrate schema của app khác. Migration lên Dev qua AA-CIS-Infra (bản copy y hệt ở `db/migrations/<owner>/`,
  workflow Migration Apply / DB Migrate), không chạy từ máy cá nhân.
- **Trước khi viết query / dùng tên bảng-cột, ĐỌC `docs/architecture/db-schema-reference.md`**: file SINH TỰ ĐỘNG từ
  catalog live (mọi schema của 4 app: cột, index, FK, RLS, grant, owner, role, migration mới nhất mỗi owner), nguồn sự
  thật cho cả Kiro và Claude Code. KHÔNG sửa tay, KHÔNG introspect lại; dòng "Verified" ở đầu file cho biết bản dump.
- `skill/aa-cis-schema/SKILL.md` giữ phần GIẢI THÍCH (vai trò bảng, gotcha, ECS exec pattern); danh sách cột trong skill
  có thể lệch, khi lệch thì `db-schema-reference.md` thắng. Bảng đã bỏ / cách ly: `docs/architecture/dead-table-registry.md`.

## File reference được sinh lại thế nào (AA-807 N1)
CI làm: workflow **DB Schema Dump** của AA-CIS-Infra chạy mỗi đêm và sau mỗi lần apply migration thành công, mở/cập nhật
PR `bot/db-schema-reference` trên repo gốc khi CẤU TRÚC đổi. Việc của agent:
1. Sau một migration: chờ PR đó (hoặc chạy tay workflow `DB Schema Dump`). Sau apply, PR tự merge (ci-bot, ADR 0017 d9 /
   0011a) khi sạch; không tự merge (run summary ghi lý do) → agent merge tay. Chỉ viết code dựa trên cột mới SAU khi PR đã
   merge (Part A MIG-4).
2. Nghi file lỗi thời mà chưa có PR: chạy tay workflow (input `publish=true`), không tự viết script dump.

## Gotcha hay quên (verify S209)
- `silver_aa_internal.raw_tours` PK = `tour_id` (KHÔNG `id`); trạng thái raw ở `source_status` / `pipeline_status` /
  `review_status` / `lifecycle_stage` / `deleted_at` (KHÔNG có cột `status`).
- `silver_aa_internal.quality_scores` có `evaluated_at` (KHÔNG `created_at`); bản được chấp nhận lấy qua
  `published_tours.quality_score_id`.
- `gold_aa_internal.published_tours` + `silver_aa_internal.seo_context`: KHÔNG có `country` → JOIN `raw_tours`.
- Atom đọc qua `acp_contract.v_active_tour_atoms` (mig 203, lọc theo `published_tours.master_status`), KHÔNG đọc thẳng
  `acp_contract.tour_atoms` ở các read A3.
- LLM gateway: `shared.llm_call_log` (shadow ghi dưới cùng stage; route thật ở `shared.llm_role_config` +
  `shared.llm_shadow_log`), `shared.llm_model_catalog`.
- Job runner: mỗi owner một bảng job theo template chung (ADR 0003a): CIS `shared.job`, Booking `booking.job`, CRM
  `crm.job` (số kind đổi theo thời gian: đọc `/admin/job-runner/summary` hoặc `docs/ops/job-kinds.md`, không nhớ số
  cứng); `shared.pipeline_jobs` chỉ còn lịch sử, KHÔNG ghi mới. Apply migration chờ MỌI bảng job rảnh (DM-11.4).
