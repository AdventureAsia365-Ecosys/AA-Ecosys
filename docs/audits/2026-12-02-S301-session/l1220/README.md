# S301 lane l1220 — AA-1220 internal labels (CIS + CRM)

Tác nhân: Claude Code (subagent lane l1220).

## Đã làm
- CIS (`fix/aa-1220-internal-labels`): account key -> account ID lúc chạy (Usage, Ecosystem status, AI gateway Guide,
  budgets, batches, connectionName); bỏ issue ID / mã phiên / Jira key ở Docs reader, Reports drawer, Guide (một
  helper chung); ẩn drill synthetic trên Ecosystem status; stage `adhoc_<issue>` hiện `adhoc`; copy guard kit mới.
- Partner (`fix/aa-1220-internal-labels`): staff console gọi chuyến theo tên tour + ngày (API thêm `tour_title`),
  bỏ danh sách UUID; bỏ badge SCORE ở studio writer.

## Bằng chứng (test)
- Copy guard bắt từng mẫu: `frontend/lib/kitCore.test.mjs` (AA-1220 tests: issue ID, aa1200, S278, PR-20, KAN-20,
  account key, Score {n} chỉ với --tenant). CIS `npm run test:unit` 1308/1308.
- Partner: `web/tests/aa1220StaffNames.test.ts`, vitest 39/39; pytest unit 86/86.
- Copy guard mới chạy trên Partner web (--tenant), Booking, TripPlanner: OK (sau khi bỏ badge).

## Chưa có (cần sau deploy)
- Ảnh live các trang (Usage, Ecosystem status, AI gateway Guide/Connections, Docs reader, Reports drawer, studio
  writer, staff console) chỉ chụp được sau khi PR merge + deploy (Vercel CIS, ECS + web Partner).
