# S298 — Billing Transfer acc2 → acc4, xoá bảng B2C (bk-076), trang bán hàng v2, drill failover LLM

**Tác nhân:** Claude Code (VSCode/WSL, Ultracode). **Thời gian:** 29/11 ~09:00 → ~18:00 +07.
**Snapshot cuối phiên:** [state-snapshot.md](../audits/2026-11-29-S298-session/state-snapshot.md) · **Jira:** [jira-drafts.md](../audits/2026-11-29-S298-session/jira-drafts.md) · **Kiểm ops:** [ops-checks.md](../audits/2026-11-29-S298-session/ops-checks.md) · **Drill LLM:** [2026-11-29-S298-llm-failover-drill/](../audits/2026-11-29-S298-llm-failover-drill/README.md)

## Trạng thái

- Mở phiên: Nghiệp tự Accept Billing Transfer trong acc4 (~09:12), "ok danh sách việc làm đi", yêu cầu kiểm kỹ để bước
  chuyển không ảnh hưởng hệ thống đang chạy. 8 lane (l1–l8) + các PR nhỏ phát sinh (judge red-team, bật/tắt AI đại lý thử,
  sửa live check website).
- **Đóng:** AA-1061 (Done, xoá bảng B2C bk-076 + dọn script), AA-1194 (Done, drill failover LLM), AA-1192 (Done lát 1:
  trang bán hàng live; v2 theo Mockup D đã ship cùng phiên).
- **In Review:** AA-1186 (màn lọc dữ liệu cá nhân chat TripPlanner, dọn cassette, red-team VI; còn dòng Compliance
  `retention_live_enabled` chờ dòng cassette đủ 30 ngày).
- **In Progress:** AA-1187 (bk-077 + gói NCC + gói tour đã deploy; còn kiểm UI Booking bằng phiên staff của tech lead).
- **AA-1004 (chuyển acc2 sang org acc4):** audit chỉ đọc xong, runbook + checklist ngày chuyển đã merge; ngày chuyển 02/12.
- **AA-873:** trial Security Hub / Inspector / Macie kết thúc, mọi thứ đã tắt, 0 USD.
- Việc dở S297 (lane l3): kiểm xoay secret nhận tên `rds!db-`, mô tả CIS 499 bỏ mã issue, endpoint rào pilot cho CRM.
- Ops: OC-070, OC-060, OC-061 xong ([ops-checks.md](../audits/2026-11-29-S298-session/ops-checks.md)).

## Thay đổi Codebase

| Repo | PR | Nội dung |
|---|---|---|
| AA-Ecosys (root) | #1067 / #1068 / #1069 / #1071 / #1072 / #1073 / #1074 / #1075 | Script drill failover LLM + sổ quota Bedrock + playbook llm-access-denied (AA-1194); repo website, tag App, secret deploy (AA-1192); kiểm xoay secret nhận tên `rds!db-` + catalog.http.v1 1.6 rào pilot; DM-7.1, DM-6.5 + trang kiểm consent sau apply bk-076; guide gói NCC; dòng retention cassette, AI register v1.18, mapping catalogue, runner cặp red-team; host `partners.`, stack site v2, alias `website` trong công cụ ship; guide gói tour |
| AA-CIS-App | #1717 / #1733 / #1734 / #1735 | Allowlist RLS sau khi xoá bảng B2C; CIS 499 mô tả không mã issue; endpoint `GET /catalog/v1/pilot-fence` + sửa dòng setting "Allowed —"; CIS 500 kind `retention_llm_cassette` (đổi số từ 499) |
| AA-Booking | #336 / #348 / #349 / #350 / #351 | bk-076 xoá bảng B2C (pins đã duyệt, sửa regex CodeQL, 13 skip thành assert, CI checkout root thưa, probe PII trên bảng còn lại); bk-077 quyền cho import; CONTEXT ghi bảng B2C đã bỏ; importer gói NCC Check rồi Import (+27 unit test, cổng coverage); gói tour trong workbook giá (cột thương mại, room board, gặp khởi hành) |
| AA-Partner | #415 / #416 / #417 | CRM đọc rào pilot qua catalog 1.6; 3 ca red-team tiếng Việt; judge red-team so marker phân biệt hoa thường |
| AA-TripPlanner-Web | #310 / #311 | Chat lập kế hoạch công khai lọc dữ liệu cá nhân fail closed (pass / redact / refuse trước khi gọi model); judge red-team so marker phân biệt hoa thường |
| AA-CIS-Infra | #1043 / #1067 / #1068 / #1069 / #1070 / #1071 / #1072 / #1073 / #1074 / #1075 / #1076 / #1077 | Allowlist RLS; hosting trang bán hàng (S3 + CloudFront OAC + header + role OIDC); bản copy migration bk-076, CIS 499, bk-077, CIS 500 (#1068/#1071/#1072/#1074); README §6 chuyển trực tiếp org → org + runbook sẵn sàng + `docs/runbooks/org-move-day-of-checklist.md` (AA-1004); register check nhận `rds!db-`; bỏ script aa682, nhãn aa838, chuỗi consent dm65, test guard; run-script bật / tắt AI đại lý red-team; host `partners.lumiguides.it.com` (ACM + Route 53) |
| AA-Website (repo mới) | lát 1 (đẩy thẳng lúc tạo repo) / #1 / #2 | Trang tĩnh lát 1; v2 theo Mockup D (build tĩnh + JS ngoài, không Next.js vì script inline phá CSP; font tự host @fontsource; test CSP bằng Playwright); sửa bước Live check (`curl \| grep -q` dưới pipefail) |

## Thay đổi Hạ tầng

- **Billing Transfer (AA-1004):** handshake từ org billing của reseller đã ACCEPTED, bắt đầu 01/12 00:00 UTC. Agent bật 5
  cost allocation tag trong acc4 (App, Component, Environment, Project, CostCenter; acc4 chưa có CUR/Data Export) và đặt
  liên hệ phụ SECURITY + OPERATIONS của acc2 = hộp thư chung info@. Đầu mối TrueIDC: bill bắt đầu 01/12, chuyển acc2 vào
  org acc4 ngày **02/12** (giờ VN). Lịch: OC-020 → 02/12; OC-027/028/029 → ≥ 03/12.
- **Audit chỉ đọc chuyển org** (4 sweep + 2 phản biện): hệ thống đang chạy trên acc2 không phụ thuộc org reseller (IAM
  trust, resource policy, RAM sạch; role gọi LLM trên acc1/acc3 chỉ tin ARN task role + ExternalId). Chuyển trực tiếp org →
  org, không có khoảng standalone. Mô phỏng: role admin acc2 được LeaveOrganization / AcceptHandshake / CreateRole dưới SCP
  của reseller.
- **Terraform:** Infra #1067 (13 add, 1 change); Infra #1076 run 46239120142 (chứng chỉ + bản ghi `partners.`).
- **DB Migrate:** bk-076 destructive (lần một dừng ở snapshot do khung backup RDS 03:00–04:00Z; lần hai run 46219265876 ok,
  chạy dưới bk_owner); bk-077; CIS 499; CIS 500.
- **Run-script Infra:** AI đại lý red-team tổng hợp bật (run 46238480136) → tắt (run 46239389992).
- **Cửa sổ tắt auto mode (~10:55Z):** xoá permission public function-URL mồ côi trên 2 Lambda TripPlanner (Critical của Prowler).
- **AA-873:** 4 lịch tự tắt chạy xong; dịch vụ tắt; analyzer v2 trả phí xoá; ECR về BASIC; role trial xoá; 4 SLR gửi xoá.
- **Deploy:** CIS api/worker :1316/:885 (41116bfb), admin :118; Booking api/admin :188/:81 (a6c0a6b4, trước đó 4c408b3b);
  CRM api :235 (7875b52d); 2 Lambda TripPlanner 06:41Z; AA-Website lên S3 + CloudFront.

## Bằng chứng verify

- AA-1061: DRY RUN 02:20Z `ready=true` (13 customer, 14 case b2c, 2 hoá đơn, 3 lịch, 3 payment — toàn dữ liệu thử Dev);
  apply run 46219265876; isolation probe 46224271937 + liveness gate 46224264218 xanh; Booking `/health/ready` = bk-077.
- AA-1194: drill trong container CIS — Claude: Anthropic API → acc1 → acc3 đều trả lời; GPT: acc1 trả lời, acc3 từ chối
  (chặn cấp tài khoản, đã biết), bản OpenAI API trả lời; `restored: yes`; 0,000358 USD. Lượt dry run đầu trong container
  bắt được NameError trong thân class.
- AA-1192: `https://partners.lumiguides.it.com` 200, noindex, CSP chặt, 0 lỗi console; ảnh
  [website-v2/](../audits/2026-11-29-S298-session/website-v2/) (lát 1: [website/](../audits/2026-11-29-S298-session/website/));
  thử hộp thư: info@ nhận được.
- AA-1186: red-team TripPlanner 13/1 (1 fail = judge báo nhầm, đã sửa #311) 0,0538 USD; CRM 12/12 0,0035 USD; tổng
  0,0573 / trần 1 USD. Dọn cassette DRY RUN 0 ứng viên; live `max_rows 0` bị từ chối đúng thiết kế.
- AA-1187: `ship_wave` báo deploy Booking api + admin live chứa merge (4c408b3b rồi a6c0a6b4); T01 Merge không chạy writer trả phí.
- Ops: OC-070 run 46140872837; OC-060 số đếm [aa873-trial-counts.txt](../audits/2026-11-29-S298-session/aa873-trial-counts.txt);
  OC-061 Prowler run 46236910909 (10.651 check, 2.973 FAIL, 4 Critical đã phân loại).
- Snapshot cuối: 7/7 service ECS COMPLETED, revision mới nhất = đang chạy; CIS ready 500, Booking bk-077, CRM crm-090.

## Quyết định của Nghiệp

- Tự Accept Billing Transfer trong acc4 (~09:12); "ok danh sách việc làm đi"; "phải kiểm tra kỹ để làm và đảm bảo bước
  chuyển đổi ko ảnh hưởng hệ thống đang chạy".
- "duyệt pins" (pins DRY RUN bk-076).
- Hỏi vì sao tạo repo mới mà không hỏi → bài học: hỏi trước mọi repo mới / tài nguyên cấp org.
- Trang bán hàng: v1 tĩnh "chưa đẹp, cần sinh động, trực quan"; domain là sub-domain của lumiguides.it.com; "tạo 3 mẫu được
  tôi duyệt" → "kết hợp cả 3 lại … dùng tông màu đúng của Adventure Asia" → "ok" (Mockup D); "lấy logo từ trang gốc hoặc
  giống các app khác".
- "duyệt red-team trần 1 USD".
- Tắt auto mode cho bước xoá permission Lambda.

## Jira

Đã đăng 3/3: PR-26 comment 10718 (trang giới thiệu, 4 ảnh), PR-24 comment 10719 (chat TripPlanner bảo vệ dữ liệu cá nhân), PR-25 comment 10720 (nhập giá bằng file, 2 ảnh, sau khi Nghiệp kiểm giao diện Booking 29/11). Chi tiết: jira-drafts.md.

## Còn lại

- Tay tech lead: kiểm UI Booking hai gói import (đóng AA-1187); gửi tin hỏi 5 điểm cho đầu mối TrueIDC (nháp trong chat);
  kiểm console: Seller of Record acc2 = acc4, e-mail acc4 đã verify.
- 30/11: OC-025 probe LLM "trước", OC-023 kéo số Cost Explorer tháng 11, baseline Cohere (Marketplace); OC-002 release PR,
  OC-007 báo cáo tuần.
- 02/12: chuyển org theo `org-move-day-of-checklist.md` (đóng băng backend từ tối 01/12 tới sau smoke); ≥ 03/12 OC-027/028/029.
- Ghi nhớ khi chuyển: Cost Anomaly Detection ngừng báo dưới billing transfer; bản CloudTrail thứ hai tốn ~17–53 USD/30 ngày
  tới khi bỏ trail riêng của acc2 (đề xuất chồng 3 ngày); số tháng 11 cuối cùng chỉ có trên statement của reseller.
- AA-1186: phần còn lại (dòng Compliance retention chờ cassette đủ 30 ngày). Prowler: AdministratorAccess trên role
  Identity Center của reseller bỏ sau 02/12; MFA root dạng virtual là quyết định của chủ DN.

## Lưu ý kỹ thuật cho phiên sau

- DB Migrate destructive: kiểm `DBInstanceStatus = available` trước khi dispatch, tránh 03:00–04:00 UTC (khung backup RDS).
- PR nháp để lâu: CodeQL chỉ quét khi ready / có push → chạy lint regex trước; regex literal SQL không `\s*` giữa các literal.
- Test pins: chấp nhận null-hết hoặc đủ bộ {n, md5}; test cờ một dòng của run-script suy kỳ vọng từ cờ, không ghim "on".
- Python: `x = staticmethod(x)` trong thân class không đọc được biến cục bộ hàm bao → dùng alias import; cần một test gọi thật.
- Lịch GitHub của compliance-aws.yml đến trễ hoặc bị bỏ → hạn ops tính theo ngày, cuối ngày chưa chạy thì dispatch tay.
- `curl | grep -q` dưới `set -o pipefail` gây curl (23) → đọc trang vào biến rồi grep.
- Đóng issue Linear: tick từng dòng Done-when vào comment bằng chứng trước khi Done (AA-1061 phải mở lại vì quên mục dọn script).
- `ship_merge.py` cần alias repo mới (đã thêm `website`, root #1074); xoá file trong PR cần `--allow-deletes`.
- Hỏi tech lead trước khi tạo repo / tài nguyên cấp org mới.
