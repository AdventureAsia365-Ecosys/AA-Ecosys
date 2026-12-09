# S309 — 09/12/2026: trang quyết định S309, đợt UI kit, cổng go-live trên Dev, GuardDuty + sao lưu vùng thứ hai, gỡ kiro-cli, Jira gọn

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 09/12 ~06:20 → ~19:30 +07; OOM WSL 16:40, tech lead reload, lane resume từ
worktree đã commit). Số liệu cuối phiên: `docs/audits/2026-12-09-S309-session/state-snapshot.md` (chụp ~12:20 UTC). 66 PR
merge trên 7 repo (gốc 16, CIS 13, Booking 11, TripPlanner 7, Partner 10, Website 1, Infra 8).

## Trạng thái

Phiên dài. Đầu phiên dọn 5 dòng đỏ guard_runs + 14 việc (hội tụ WIP 19/8 trước), rồi runbook + UAT trang Today theo yêu
cầu tech lead, kéo thêm 5 issue kit từ slot S310 (~13:10), rồi trang quyết định S309 (25 lựa chọn D/G/T) và các lane theo
quyết định (go-live trên Dev, sao lưu vùng thứ hai, GuardDuty, tracing AI, retention, một cửa đại lý, Booking UI). Không
wave. Cuối phiên ECS 8/8 COMPLETED: CIS api `:1391` / worker `:960` cùng `00e7481a3d`, admin `:188` `04f5251311`; Booking api
`:233` `ce0aa1436c` / admin `:154` `af068d1361`; CRM api `:268` `396f39dfa2` (mới nhất `:269` là bản mẫu Terraform, xem Hạ
tầng) / web `:269` `5fac1a284b`; TripPlanner web `:68` `b16ac7df5b`. Migration: CIS **535**, bk-093, crm-098, tp-037. Bảng
job: `shared.job` 0/0, `booking.job` 0/0, `crm.job` 3 queued (job lịch) / 0 running. PR mở chỉ còn PR bot.

**Cố ý để BẬT:** GuardDuty acc2 us-west-1 (kiểm phí 16/12). **Cố ý để TẮT:** `cis.llm.tracing_enabled` (chờ tech lead
duyệt đề xuất); sàn retention CRM trong Terraform tắt trên Dev nhưng công tắc admin vẫn dry run.

## Quyết định của Nghiệp (theo giờ)

- ~06:20 rotate 10 phiên cũ memory Notion → H11 (S300 → S291); HOT giữ S301 → S308. Xong.
- ~06:50 "ok làm hết 14 việc".
- ~07:40 OC-030: chốt luôn, không đối soát hoá đơn (bill reseller gửi chị Thư), theo dõi chi phí từ hệ thống từ tháng 12.
- ~08:10 sau khi sửa UI Today: viết runbook test kèm ảnh + chạy UAT kỹ rồi báo cáo. ~11:30 tắt auto mode; "xong UAT thì
  gửi runbook".
- ~09:35 tech lead thêm AA-Website vào App `aa-ecosys-ci-bot`.
- ~09:40 gỡ hẳn chế độ kiro-cli ("hầu như tôi chỉ dùng Claude Code").
- ~09:50 "ok, gọt cả hai, nhớ sao lưu trước": `~/.claude/CLAUDE.md` + index memory.
- ~11:50 nhân viên content/B2B chưa có e-mail riêng → để đó; gán thử preset Content + B2B desk cho info@.
- ~13:10 xong sớm thì kéo thêm việc → kéo slot S310 lên: AA-1230, AA-1232, AA-1237, AA-1239, AA-1248.
- ~15:10 trang quyết định S309 (artifact riêng, `docs/audits/2026-12-09-S309-session/decisions.md`, 25 lựa chọn):
  - D1 một cửa vào cho đại lý; D2 duyệt mọi thời hạn lưu như đề xuất; D3 em chạy thử 6 runbook lõi và tự kích hoạt; D4 một
    kiểu "đề xuất → duyệt" cho mọi thay đổi giá Booking; D6 Google calendar làm ngay, Microsoft chờ; D7 chép DB hằng tuần
    sang vùng thứ hai (~2 USD/tháng); D9 làm bản đầu trợ lý hỏi đáp đại lý ngay (khác đề xuất); D10 thay NAT gộp lúc dựng
    prod; D11 đo độ dễ dùng tự động ngay, phỏng vấn đại lý sau.
  - G1 mục tiêu nội bộ "sẵn sàng pilot trước 31/12", ngày thật chờ chủ DN; G2 làm trước trên Dev các dòng go-live không
    cần ngày; G3 đổi khoá một lượt chờ ngày dữ liệu pilot (khác đề xuất); G4 gộp việc cần chị Thư vào một buổi ~90 phút,
    em soạn sẵn, tech lead tự nhắc khi họp; G5 AA-1186 chờ 29/12 tự đóng; G6 ngày pilot chỉ bật rào, tắt tài khoản thử lúc
    prod mở; G8 CRM prod giữ dừng tới go-live (khác đề xuất); G9 bộ nhớ viết bài đóng băng tới khi có bài sửa thật; G10
    video UAT quay khi có đại lý pilot; G12 diễn tập nâng cấp DB giữ 05/2027.
  - T3 lựa chọn đảo lại được: làm trước theo đề xuất, báo sau; T8 trên Dev dùng tài khoản thử đóng vai chủ DN; T10 làm T2
    trước, đo 1 tuần rồi mới quyết thêm RAM; T11 giữ, em bàn giao tự động khi chạm trần. Tự làm: T1, T2, T4, T5, T6, T7, T9.
- ~16:00 G7 (sau khi em giải thích GuardDuty): **bật ngay** + kiểm bằng finding thử. G11 (sau khi giải thích tracing và
  chi phí): **làm luôn** bản pilot trên Dev, mặc định tắt.
- ~16:50 Jira: một issue cho mỗi nhóm tính năng của một app, **phương án A gọn** (9 story mới, không tạo story cho nhóm đã
  xong). ~17:00 duyệt đăng; **PR-34 để chị Thư tự đóng**.

### Đã làm theo đề xuất (T3, đảo lại được)

- UAT F2: tour trễ tính theo hạn của người duyệt (thay vì ngày tạo).
- AA-1393: tài khoản admin thứ ba giữ làm break-glass, không khoá.
- CRM api `:269` (bản mẫu Terraform sau Infra #1190) đặt `LIFECYCLE_DRY_RUN` / `AUDIT_RETENTION_DRY_RUN` = false là chủ ý
  (D2 + GL-20): việc xoá chỉ chạy khi CẢ sàn Terraform VÀ công tắc admin maker-checker cùng tắt; hai công tắc
  `crm.retention.lifecycle_dry_run` / `crm.retention.audit_dry_run` chưa có thay đổi nào được duyệt. Luật tạm: chưa có
  chặn 2× (DM-7.2) thì công tắc lifecycle chỉ tắt cho một lần chạy đã duyệt số DRY RUN rồi bật lại.
- Lane l27 (retention) trùng Infra #1190 của lane l25 → bỏ nhánh Infra l27, chỉ giữ root #1216.

## Done (bằng chứng live, comment trên Linear)

22 issue Done (export: `docs/linear-export/`):

- **Dòng đỏ đầu phiên:** migration CIS 527–530 "chưa áp" là báo nhầm (schema reference cũ) → root #1194; Partner E2E Dev
  (Partner #505, run 48196398947 xanh); TripPlanner visual (TP #358, run 48196457889 xanh); Infra #1176 merge mà chưa apply →
  Terraform Apply 48192660349; Catalogue (root #1202).
- **AA-1368** Review Queue người duyệt + hạn: CIS #1851 (650f8eaf, api `:1387` / worker `:956`), root #1203 + Booking #450 +
  Partner #506 (bản chép registry); 70/70 tour giữ của AA có người duyệt + hạn; tech lead tự giao 1 tour + Reject → audit
  `review.assigned` 04:51Z + `review.decided` 04:53Z.
- **AA-1254** CIS Today: mọi dòng Today = số trang đích; 1440/390 sáng/tối axe 0.
- **AA-1389** đếm chéo Phase A: token chéo 200 / token cùng app 403 / không token 401 (sau apply 48192660349, deploy Booking
  `:228` / CRM `:268`).
- **AA-1384** hộp thư theo vai trò: header thật DMC → info@, đại lý → sales@, kỹ thuật → admin@ (26 thư Cognito có Reply-To
  admin@) → Jira PR-34.
- **AA-1392** link "Your job here" trên Today: Booking #452, CIS #1862 (admin live).
- **AA-1393** preset Content + B2B desk: tech lead gán thử cho info@ (content_b2b_desk = 1), admin thứ ba giữ break-glass.
- **AA-1394** Booking Today của chủ DN: Booking #442/#448/#449/#457/#459, mọi số mở đúng danh sách (kiểm headless
  `booking-owner`).
- **AA-1391** màu A+ + elevation: 12 PR trên 4 app (Partner #507, TP #359 hôm nay; Booking #459 chip).
- **AA-1323 / AA-1324 / AA-1325 / AA-1326 / AA-1327 / AA-1328** Booking: timeline sức chứa + bảng sẵn sàng, NCC 360, khách sạn
  dạng bảng, cột Sellable, trip plan bán được, một tên mỗi trang (Booking #451 59a7c3bd, #456 280a9c64, root #1204).
- **AA-1154** trợ lý admin CIS A0–A2: CIS #1866 f07ea225 (replay mở trong admin, đo item_open); drill Analyse Haiku 0,0005 USD.
- **AA-1271** guardrails AA-Website + release-please: AA-Website #6, CIS #1863, Booking #453, Partner #508, TP #360, root
  #1205, Infra #1184; hook pre-push chặn file 5,7 MiB; diễn tập release-please mở CIS issue #1864 rồi tự đóng; tech lead đặt
  squash-only cho AA-Website + CodeQL default cho project-template.
- **AA-1284** thu gọn context agent: kiro-cli gỡ (root #1206, TP #363, ADR 0011 Note S309); `~/.claude/CLAUDE.md` 9.007 →
  1.727 byte; memory 143 → 48 file (root #1207 gom 78 luật vào skill), MEMORY.md 17 → 5,9 KB; sao lưu
  `.tmp-session/S309/backup-userlevel-0953/`.
- **AA-1227 / AA-1228** token màu cấp vai trò + kit lint mọi đường dẫn UI: CIS #1861, Booking #455, Partner #510, TP #362
  (+ Kit Sync #454/#509/#361).
- **AA-1232** chart tokens + Sparkline: CIS #1867 ee01ad42.
- **AA-1239** Callout, PageHeader v2, PageNotFound: CIS #1869 a300659c.
- **AA-1261** một cửa vào cho đại lý (D1): Partner #513 feee8c59, E2E Dev run 48296410518 12 passed (2 test one-entry).
- **OC-102** gỡ trail riêng của acc2 (Infra #1183, apply 48195972010); **OC-030** đóng theo quyết định tech lead.

## Ship, còn thiếu một phần bằng chứng

- **Kit adoption (CIS xong, app khác chưa):** AA-1248 (CIS #1868 e64144fd; Partner còn 5 formatter riêng), AA-1237 (CIS #1869;
  Booking còn SavedTabs 15 file, Partner còn FilterTabs 7 file), AA-1235 (CIS #1870 dee86fad; trang `/admin/docs` của mẫu chưa
  live — cần quyết; axe 1 lỗi label ở `/admin/upload`), AA-1236 (Booking `/cases` chưa có priority cột ≤ 4 trên điện thoại),
  AA-1240 (CIS #1871 04f52513; Partner RoleGate ở CRM settings + studio chưa làm), AA-1242 (Partner 15 + Booking 7 + TP 3
  `type="date"`, CountrySelect ở Travel settings), AA-1230 (kit core xong; còn câu hỏi phạm vi: shell riêng của Partner có
  tính "from the kit" không).
- **AA-1229** gate pixel kit đã là check bắt buộc (56 baseline); còn một lượt CI đỏ → xanh trên nhánh demo.
- **AA-1282** guard docs lint merged; còn dump `llm-routes` qua ECS exec + đọc lại SEC-01 baseline.
- **AA-842** OTel gen_ai spans (CIS #1872 mig 535, #1873, Infra #1188, root #1212) live, mặc định tắt; đề xuất bật
  `cis.llm.tracing_enabled` chờ tech lead.
- **AA-873** GuardDuty bật (xem Hạ tầng); kiểm phí 16/12.
- **AA-1269** chép RDS hằng tuần sang us-west-2 (Infra #1187, root #1211, Partner #514 phụ lục DPA); lần chạy đầu 13/12
  05:00 UTC, rồi diễn tập khôi phục.
- **AA-1268** thời hạn lưu duyệt (root #1216); sàn CRM thành biến (Infra #1190); còn số dry run rồi lượt xoá thật đầu tiên.
- **AA-1117** cổng go-live trên Dev (root #1215, Booking #460 diễn tập khôi phục theo đại lý, Partner #515); bảng
  `docs/audits/2026-12-09-S309-session/golive-gate-status.md`; GL-02 / GL-03 có nháp quyết định chờ tech lead.
- **AA-1011** Google nhận scope `calendar.events` (probe); còn lượt đăng nhập Google thật của tech lead.
- **AA-1173** DB Migrate chỉ đọc (Infra #1185, apply 48240926982, rev 2479, 0 EROFS) → 9/9 workload; còn GitHub App
  `aa-compliance-reader`, review tháng đầu, exception maker-checker (người thứ hai).
- **Chặn bởi người / dữ liệu:** AA-1367 (CON-42 chưa có hoạt động), AA-1276 (F-05 V6.2.4), AA-1189 (chủ DN tự duyệt), AA-1158
  (T8: tài khoản thử làm chủ DN, có thể cần tech lead bấm "Make business owner"), AA-1386 (iPhone), AA-1355 (AA-1363/1364/1365
  Backlog), AA-1209 (AA-1272/1273, theo dõi RED tới ~20/12), AA-1004 (14/12).
- **Trả về Todo/Backlog theo quyết định:** AA-1182 (G3), AA-1186 (G5, 29/12), AA-1054 (G6), AA-855 (G10), AA-1110 và AA-1166 (G4).

## Hạ tầng

- **GuardDuty BẬT** (G7): Infra #1186, apply 48262270315; detector ENABLED, publish 15 phút; finding DNS thử từ NAT qua SSM
  ra severity 8 sau ~3′, rule cảnh báo bắn. Kiểm phí 16/12.
- **Sao lưu vùng thứ hai** (D7): Infra #1187; bootstrap grant `tf_apply_crm` chạy local (`-target`) rồi apply 48284592354
  (10 add / 2 change); plan `aa-cis-dev-rds-dr-weekly` cron Chủ nhật 05:00 UTC, vault us-west-2 0 recovery point (chưa chạy).
- **IAM tracing** (G11): Infra #1188 → apply `-target` 3 tài nguyên (log group 30 ngày, policy, attachment); CIS 535 copy
  Infra #1189.
- **Sàn retention CRM** (D2): Infra #1190, Terraform Apply 48296562356 (11:57 UTC). Revision mẫu `aa-crm-dev-api:269` (image
  `:bootstrap`) khác `:268` đúng 2 cờ DRY_RUN = false → chủ ý (xem "Đã làm theo đề xuất").
- Infra #1176 (route `/workqueue/v1/counts`) apply 48192660349 (9 add / 1 change / 3 destroy); Infra #1185 DB Migrate chỉ
  đọc; Infra #1183 gỡ trail riêng acc2.
- **Sự cố OOM 16:40:** 5 lane + 1 workflow cùng chạy, lane l22 chạy cả bộ pytest CIS (4,1 GB) → WSL hết RAM, tech lead
  Reload Window. Mọi lane resume được vì worktree đã có commit; từ đó tối đa 2 lane nặng, luật cứng trong
  `tools/workflows/lane.js`.
- Terraform Drift đêm 08/12 đỏ (aa365: 10 thay đổi, 9 ngoài Terraform); chưa có run drift sau hai lần apply 09/12.
- Migration: CIS 535 (copy Infra #1189, áp trước khi merge CIS #1873). PR bot schema reference root #1214 đã merge
  (ae62c232).

## Jira

Đăng 09/12 ~17:00 (tech lead duyệt, phương án A gọn): **9 story mới PR-36 … PR-44** (CIS 2, Portal đại lý 1, TripPlanner 2,
Booking 2, CRM 2), giao cho tech lead; **10 comment**: epic PR-22 (10807), PR-23 (10808), PR-24 (10809), PR-25 (10810), PR-26
(10811), PR-27 (10812), PR-14 (10813), PR-31 (10814), PR-33 (10815), PR-34 (10816). **PR-14, PR-31, PR-33 → Done.** **PR-34 để
mở** cho chị Thư tự đóng (comment không có câu đóng). Luật mới trong skill `aa-jira-update`: một tính năng / nhóm tính năng =
một issue, tối đa 3–4 comment. Còn: gắn dòng `Jira: PR-3x/4x` vào issue Linear tương ứng. Chi tiết:
`docs/audits/2026-12-09-S309-session/jira-batch.md`.

## Bài học (đã chuyển vào skill/aa-lessons)

Máy ~10 GB: tối đa 2 lane nặng, lane chỉ chạy test nhắm đích (OOM 16:40); hai lane không nhận cùng một thay đổi (AA-1117 vs
AA-1268); hai PR cùng repo chặn nhau qua "Vendored CIS copies" thì gộp làm một (Partner #512 vào #514); helper test bỏ thẻ
`<style>` phải lặp tới ổn định (CodeQL); gộp tay `KitGallery.tsx` soát import thừa; Infra PR merge mà chưa apply thì chưa
live; guard_runs "migration chưa áp" có thể báo nhầm khi PR bot schema chưa merge; PR lane có xoá file chủ đích → ship
`--allow-deletes` ngay; ổ WSL mã hoá EFS (sửa bài học vhdx). Skill: bàn giao tự động mỗi ~30′ (`parallel-lanes.md`, T11), làm
trước theo đề xuất + tài khoản thử đóng vai chủ DN (`ai-nghiep`, T3/T8), lane phiên sau soạn sẵn (`aa-session` bước 6, T5).

## Việc đầu phiên sau (S310)

1. Kiểm nhanh qua đêm: bảng job, PR bot mới, Terraform Drift sau hai lần apply 09/12, CRM api deploy kế tiếp chép `:269`
   (chủ ý, công tắc admin vẫn dry run); sửa `date` / `migStart` trong `.tmp-session/S310-lanes.json`.
2. Kit adoption, tối đa 2 lane nặng: (a) Booking — AA-1237 gộp SavedTabs, AA-1236 cột priority `/cases`, AA-1242 ô ngày,
   (AA-1239 trang 404 tuỳ chọn); (b) Partner — AA-1237 FilterTabs, AA-1240 RoleGate studio + CRM settings, AA-1242 ô ngày +
   CountrySelect, AA-1248 formatter tiền, AA-1230 nhãn shell nếu trong phạm vi. Rồi ship, deploy, kiểm live, Done.
3. Theo quyết định: AA-1241 (D4) kiểu đề xuất → duyệt giá Booking; AA-1272 (D3) chuẩn bị diễn tập runbook; AA-1299 (D11) đo
   click/thời gian tự động; T1 công cụ bằng chứng live + T4 visual diff ở PR; AA-704 (D9) thiết kế trợ lý hỏi đáp đại lý v1.
4. Bằng chứng nhỏ của điều phối: AA-1229 (đỏ → xanh), AA-1282 (dump llm-routes + SEC-01), gắn dòng `Jira: PR-3x/4x` vào Linear.
5. Theo ngày: 13/12 lần chép DR đầu → diễn tập khôi phục (AA-1269); 14/12 anomaly monitor (AA-1004); 16/12 phí GuardDuty
   (AA-873); 29/12 kiểm job cassette (AA-1186).
6. Chờ tech lead: duyệt bật `cis.llm.tracing_enabled` (AA-842), nháp GL-02 / GL-03, đăng nhập Google thử calendar (AA-1011),
   iPhone (AA-1386), có tạo issue cho chặn 2× `crm_lifecycle` không, phạm vi AA-1230, GitHub App `aa-compliance-reader`
   (AA-1173), gói buổi chủ DN (G4, anh chọn tuần).

Chi tiết: `docs/backlog/README.md`; lane soạn sẵn: `.tmp-session/S310-lanes.json`.

## Sau khi chốt (20:40 → 21:10)

- Tech lead duyệt công tắc `cis.llm.tracing_enabled` (AA-842): một lần Analyse (Haiku, 0,000485 USD) cho trace đầu tiên `llm_gateway ops_assist` → `chat haiku-5-5` trong log group `/ecs/aa-cis-dev/llm-spans` (token, chi phí, độ trễ, mã nối với `llm_call_log`; không có nội dung prompt). Đọc chi phí 16/12.
- GL-02 và GL-03 theo đề xuất: root #1218 (ADR 0012 Note S309 — agent chỉ đọc trên prod; ADR 0014 Amendment 4 — repo giữ public kèm 4 biện pháp bù). GL-03 đạt, cổng go-live 2/23.
- Issue mới (tech lead đồng ý): AA-1396 (CRM retention dừng khi gấp 2× lần trước, DM-7.2), AA-1397 (thành viên đại lý: sửa đổi mật khẩu hỏng do cookie step-up 4.470 B > 4 KB, thêm quên mật khẩu, đặt lại app xác thực, sửa chữ mời). AA-1230: tech lead tính khung app Partner vào phạm vi.
- Kiểm luồng đăng ký lần đầu (agent, đại lý giả lập Harbour Lights): mail → Open invitation → mật khẩu tạm trên trang (tải lại thấy trong 15′, hạn 1 ngày) → đặt mật khẩu → QR app xác thực → Accept invitation → /home.
- Lịch Google (AA-1011, D6) chạy trên Dev bằng tài khoản gmail của tech lead (chủ đại lý giả lập, thêm vào Test users): 1 sự kiện "Task due…" ngày 10/12. Còn: bấm Disconnect để kiểm sự kiện biến mất; sửa log lý do 403, job trả kết quả chỉ id, tên sự kiện dễ đọc, chỗ kết nối lịch cho thành viên chỉ dùng CRM, xác minh Google trước khi đại lý thật dùng.
- Tài khoản partner cũ của gmail tech lead (tạo 02/11, giữ app xác thực cũ) đã xoá và mời lại; thành viên mới của đại lý giả lập pilot-rehearsal-01 (CRM owner + Content studio owner).
