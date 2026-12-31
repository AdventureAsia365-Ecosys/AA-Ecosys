---
id: ARCH-09-s329-dead-table-review-2026-12
title: Dead Table Registry review 2026-12
description: "OC-123, first monthly run: all 37 registry rows match the live dump of 30/12/2026, two quarantined tables are past their 14 days, no new candidate."
type: report
status: draft
owner: nghiep
audience: [engineer, agent]
applies_to: [ecosystem, aa-cis-dev-db]
last_reviewed: 2026-12-31
review_every_days: 30
related: [ARCH-09, OPS-08-s329-capacity-review-2026-12, AA-1353]
---

# Rà soát Dead Table Registry tháng 12/2026 (OC-123)

So từng dòng của [registry](../../architecture/dead-table-registry.md) với
[`db-schema-reference.md`](../../architecture/db-schema-reference.md) (dump 30/12/2026 12:25 UTC). Không đọc database trực tiếp.

| Trạng thái trong registry | Số dòng | Kết quả so với dump |
|---|---:|---|
| dropped | 34 | Cả 34 đều không còn (32 bảng và view, 2 cột) |
| quarantined | 2 | `retired.pipeline_lessons`, `retired.acp_output_rules` còn đó |
| candidate | 1 | Cột `published_tours.content_embedding` và index `idx_pt_embedding` còn đó |

**Không dòng nào đổi trạng thái.** Bước "verify" còn treo của `shared.tenants.api_key_hash` (CIS 369) nay xong: dump không còn cột.

## Đề xuất

1. **Hai bảng cách ly đủ điều kiện để đề nghị xoá.** File CIS 316 được copy sang Infra 30/10/2026; bản dump 30/11 đã thấy hai bảng ở
   schema `retired`, tức ít nhất 30 ngày. Từ 30/11 tới 30/12: 0 ghi, index scan không đổi (0 và 1.960), seq scan mỗi bảng tăng đúng 1
   (chưa rõ nguồn). Bước tiếp theo: DRY RUN, tech lead duyệt, rồi một migration CIS.
2. **`content_embedding`:** giữ là candidate. Còn hai nơi nhắc tới cột phải gỡ trước khi xoá: `api/services/data_coverage/`
   (`queries.py:124`, `registry.py:276`) và danh sách cột ở `api/routers/_tenant_projection.py:50`. Đọc 31/12: 0 trên
   1.127 dòng có giá trị.
3. **Không thêm candidate mới.** 56 bảng có bộ đếm ghi bằng 0. Bản này không kiểm code đọc của từng bảng trong
   số đó. Bốn bảng của wave 2 trong điều tra AA-850 vẫn 0 ghi và vẫn chờ gỡ guard hoặc code đọc: `shared.tenant_export_config`,
   `gold_aa_internal.content_exports`, `gold_aa_internal.webhook_deliveries`, `public.checkpoint_migrations`.
   `shared.pipeline_jobs` (wave 3) giữ 523 dòng lịch sử, còn code đọc.

Các ô "run ids not recorded yet" của bk-076, CIS 294 / 296 và tp-024 vẫn trống: bản này không tra lịch sử workflow.
