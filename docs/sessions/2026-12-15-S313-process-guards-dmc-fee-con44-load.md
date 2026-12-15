# S313 — 15/12/2026: quy trình một lệnh (snapshot, record), bài học thành guard ở mọi repo, huỷ của đại lý chuyển phí DMC, nguồn ảnh Drive, đổ toàn bộ dữ liệu CON-44 (97 tour mới)

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 15/12 ~06:25 → ~21:30 +07; thứ Ba; tài khoản claude.ai đổi 2 lần trong phiên (lane chết vì hết lượt phải chạy lại); acc1 SSO đăng nhập lại ~08:15). Số liệu cuối phiên: `docs/audits/2026-12-15-S313-session/state-snapshot.md` (chụp 21:03 +07, 14:03 UTC). **76 PR merge** trên 6 repo (gốc 30, CIS 17, Infra 10, Booking 9, Partner 6, TripPlanner 4). **11 issue Done**, 6 issue mới (AA-1422, AA-1423, AA-1424, AA-1425, AA-1426, AA-1427).

## Trạng thái kiểm cuối phiên

Không wave. Cuối phiên ECS 8/8 COMPLETED, CIS api/worker/admin cùng f20ca3e6, schema CIS 546 / bk-099 / crm-106 / tp-037, 7 endpoint health 200. shared.job bận: 35 queued + 3 running (a3_atomize và các bước sau của 97 tour mới vừa tự xuất bản; đúng dự kiến, không kẹt); booking.job rảnh; crm.job không đọc được (snapshot hết giờ 900 s). DRIFT: 3 lượt chạy lịch đỏ (CI hygiene, Ops calendar của repo gốc, E2E Dev của Partner), WIP 11/8, OC-024 quá hạn (tech lead), worktree s313-close chưa push (PR chốt phiên).

- ECS: CIS api `:1408` / worker `:977` / admin `:205` cùng `dev-f20ca3e6`; Booking api `:248` / admin `:170` `7f4d9aea`; CRM api `:281` / web `:289` `797275d0` (web 1024 MiB từ S313); TripPlanner web `:70` `a125b695`.
- Migration: CIS 546, bk-099, crm-106, tp-037.
- Bảng job: shared.job queued 35 / running 3 (a3_atomize 31 + 1, place_extract, place_geocode, recompute, tour_graph_build: hàng sau S1 của 97 tour mới), booking.job 0, crm.job không đọc được (timeout 900 s).
- PR mở: không có PR người mở; PR bot: CIS #1893, Booking #485. Gốc #1280 (nghiên cứu AA-1417) merge 7d7adaf8 sau snapshot.

**Cố ý để BẬT:** lịch xoá retention_llm_cassette chạy live (AA-1186, tech lead duyệt ~08:15; lượt tay xoá 7.450 / 7.852 ứng viên); nguồn ảnh Laos bật lại sau CIS #1898 (544); 12 / 12 nguồn bật; 13 tour danh sách gỡ CON-44 để inactive (đảo lại bằng /activate).

## Quyết định của Nghiệp (theo giờ)

- ~06:50 "ok làm hết"; xem lại master plan + mọi issue để chọn thứ tự; quy trình trước; tăng tốc; hỏi vì sao còn openai-direct.
- ~07:00 Không nhắc hạn SSO nữa (CLI tự gia hạn trong phiên đăng nhập); chỉ báo khi lệnh AWS thật sự lỗi.
- ~07:15 "Đăng nhập acc1 đi": agent chạy aws sso login --no-browser, tech lead duyệt trên trình duyệt.
- ~08:15 Duyệt 10 mục chờ: Infra #1216 CRM web 1024 MiB (Spot, on-demand sau prod); ADR 0003 Accepted (AA-1416); AA-1417 phương án B + quyền chỉ đọc cho đại lý + 20 mục settings; AA-1000 giữ mở; tạo AA-1422, AA-1423, AA-1424; xoá thật retention_llm_cassette; agent tự kiểm link DMC (AA-1411).
- ~09:45 AA-1411: chọn (b), PR thêm 1 dòng allow-list cho PATCH e-mail @e2e-mail của nhà cung cấp SYNTHETIC trong tools/uat.
- ~10:40 Quy tắc mới: bài học bắt được bằng máy phải thành guard (CI / hook / lint / test) ở mọi repo, ngay trong phiên.
- ~10:45 Duyệt một issue AA-1425 cho A–G, làm ngay; thêm H (kỷ luật điều phối: dùng plan sẵn, lane XS/S/M, brief con trỏ, kiểm local = CI, tool kiểm live, ngân sách token) áp dụng từ giờ.
- ~11:26 Tạo AA-1426: thu của đại lý phần phí huỷ DMC xác nhận vượt phần đã thu lúc huỷ (lỗ hổng 150 USD ở walk AA-1416).
- ~16:01 Tạo AA-1427 (SKU): không chờ nhân viên nội dung; nạp SKU từ các dòng Match của sheet CON-44, Upload giữ sku, bộ ghép nhận SKU ở đầu hoặc cuối tên thư mục; đổi tên thư mục làm song song.
- ~16:37 CON-44: đổ hết dữ liệu đang có (27 sheet, 618 tour, SKU) vào hệ thống trước, rồi MỘT trả lời Jira chỉ liệt kê cái nguồn thiếu ("chứ ko làm kiểu lắc nhắc"); "ok đổ hết đi, rồi xem hệ thống báo về chi tiết thế nào". Cùng buổi chiều: connector Google (Drive / Sheets) chạy bằng Gmail cá nhân của anh.

### Đã làm theo đề xuất (T3, đảo lại được)

- Ghim judge bài chấm golden tuần về gpt-6-luna qua acc1 (trước ghim OpenAI API trực tiếp), AA-1212.
- Xếp lại plan.json theo lượt rà master plan (88 slot đổi) và gộp 13 issue trùng thành Duplicate (comment hai chiều).
- Tạm tắt nguồn ảnh Laos khi worker CIS OOM, sửa đồng bộ tiết kiệm bộ nhớ (CIS #1898, 544) rồi bật lại.
- Viết lại 2 tour mức vừa của lượt kiểm nội dung CON-44 (Maldives là báo nhầm; Đài Loan tìm ra nguyên nhân gốc, sửa ở S314).

## Kết quả chính (theo issue)

- **AA-1418 / AA-1419 / AA-1420 (quy trình):** snapshot.py chạy mọi kiểm đầu/cuối phiên trong 1 lệnh (live 4m08s, bắt được DRIFT thật), record.py ghi bản ghi phiên dần trong phiên, jira_drafts.py, /aa-start /aa-end; skill aa-session 313 → 270 dòng. AA-1420: model theo lane (review ghim opus), hook format + nhắc checklist, guardrail subagent chặt thêm 4 lỗ, ci_watch.py chạy nền, bỏ cảnh báo hạn SSO giả. PR: root#1277, root#1281. Bằng chứng: .tmp-session/S313-snapshot-verify.md.
- **AA-1425 (bài học thành guard):** A–G ship: context pack + kết quả lane ngắn (#1292), lane_checks + hook lint (#1288), q.sh truy vấn chỉ đọc có giới hạn + ship_status một lệnh (#1290), số migration lúc ship (#1294). Phân loại 396 bài học (2 vòng) rồi 5 lane guard theo repo: hook gốc 34 (#1298), tools/CI gốc 40/41 (#1299), CIS 24 (#1900, guard env chạy thật trong Deploy Dev), Infra 18 (#1222, bắt ngay một lệch ERD #1297), Partner/Booking/TripPlanner 15 (wave 4/4 first pass). Sổ bài học 656 → 186 dòng (#1300), 210 dòng sang guards.md; GRD-18…22 có slot. PR: root#1288, root#1290, root#1291, root#1292, root#1294, root#1298, root#1299, root#1300, AA-CIS-App#1899, AA-CIS-App#1900, AA-CIS-Infra#1222, AA-Booking#486, AA-Partner#562, AA-TripPlanner-Web#369.
- **AA-1416:** Huỷ của đại lý huỷ mọi dòng DMC, phí DMC chuyển cho đại lý, AA không gánh: walk Dev TC-000064 phí DMC 864 USD chuyển cho đại lý, xác nhận DMC được ghi, ô lệch hợp đồng 4 = 4, dọn 5/5; ADR 0003 Accepted; Done. PR: root#1282, AA-Booking#482, AA-Booking#484, AA-CIS-App#1894, AA-Partner#561, root#1287, root#1289, root#1295. Bằng chứng: docs/audits/2026-12-15-S313-session/aa-1416/.
- **AA-1426:** Thu bù phần phí DMC xác nhận vượt phần đã thu (bk-099): live TC-000065 thu 864 lúc huỷ, DMC giá tay xác nhận 150 → +150 vào nháp quyết toán, tổng 1.014, AA net 0; xác nhận lại không cộng thêm; Done. PR: root#1301, AA-Booking#487, AA-Booking#488. Bằng chứng: docs/audits/2026-12-15-S313-session/aa-1426/.
- **AA-1411:** Agent tự chứng minh link trả lời của DMC: lượt 5 52/52 check, 9/9 Done-when (hệ thống tự phát link + mail khi DMC có e-mail); link hết hạn, token xoá; Done. PR: root#1286. Bằng chứng: docs/audits/2026-12-15-S313-session/aa-1411/.
- **AA-1406 / AA-1407 / AA-1410:** Gửi duyệt cho mọi loại nháp + kiểm trước khi gửi + Withdraw + cảnh báo người duyệt (CIS 543); lỗi 500 to-publish khi mục AA content không có tour (Sentry AA-CIS-API-1X) sửa ở #1897; live 9/9 bước; AA-1410 hướng dẫn 543 đúng chiều + dialog nới trần S1 không cho tự duyệt. Cả ba Done (AA-1407 Done-with-scope: bước người viết publish → 403 chỉ có test, không có E2E writer). PR: AA-CIS-App#1895, AA-CIS-App#1896, AA-CIS-App#1897. Bằng chứng: docs/audits/2026-12-15-S313-session/aa-1406/; docs/audits/2026-12-15-S313-session/aa-1410/.
- **AA-1413:** Nguồn ảnh Drive dán link (CIS 541/542): 12 nguồn, 5.942 / 5.942 ảnh; Laos 2.070 ảnh sau bản sửa bộ nhớ #1898 (544, worker đỉnh 79 % RAM); ảnh bị xoá khỏi Drive được đánh dấu gone (thử thật bằng thư mục 3 ảnh giả); Done. PR: root#1278, AA-CIS-App#1891, AA-CIS-App#1892, root#1279, AA-CIS-App#1898, root#1293. Bằng chứng: docs/audits/2026-12-15-S313-session/aa-1413/.
- **AA-1415 / AA-1427 (CON-44 đổ toàn bộ):** Upload đọc mọi tab (#1902 545, #1903 546). Bù trường trống 119 tour / 149 trường (8 nước; 11 cặp độ tin thấp rà 2 vòng độc lập: 9 nạp, LK-034/LK-036 đảo lại sau khi bị ghép chéo, LA-40/LA-46 bỏ). 97 tour mới (Sri Lanka 91, trong đó 43 không giá; Laos 3; Đài Loan 3), 3 trùng Laos bỏ qua, 35 dòng bị từ chối vì nguồn thiếu (Philippines 25, Pakistan 1, Sri Lanka 4, Đài Loan 4 không có / mỏng lịch trình; Đài Loan 1 thiếu số ngày). 13 tour danh sách gỡ inactive (11 tour Trung Quốc + 2 bản trùng). SKU 6 → 132 → 162 (#1901). Đối chiếu khớp 473 → 551 / 618, thiếu 137 → 48, danh sách gỡ còn bán 11 → 0. PR: AA-CIS-App#1901, AA-CIS-App#1902, AA-CIS-App#1903, root#1296, root#1303. Bằng chứng: docs/audits/2026-12-15-S313-session/con44-load/README.md.
- **AA-1415 (S1 + kiểm nội dung 97 tour):** S1 97/97 succeeded, tự duyệt + xuất bản, 5,45 USD (writer 5,04), 1 lượt lỗi / 4.940. Kiểm độc lập cả 97 tour (4 workflow, audit + phản biện): 0 giá bịa, 0 sai số ngày; 1 vừa (Đài Loan Wuling Sixiu mất ngày 3: nguồn lặp tiêu đề "Day 3 Itinerary", day_plan giữ khối đầu rỗng), 11 nhẹ (3 tour ghi "with lunch" khi nguồn loại trừ bữa ăn…), 4 lỗi câu chữ ("described in the source"); "tàu 15 phút" Maldives là báo nhầm do đợt đầu cắt nguồn. Quét lại ảnh 12/12 nguồn: tour có ảnh 206 → 208, ảnh Sri Lanka gắn tour 29 → 46. Độ đầy đủ (1.014 tour active): live 837 → 929, chưa từng xuất bản 119 → 25. Bằng chứng: docs/audits/2026-12-15-S313-session/con44-load/README.md.
- **AA-1209:** CRM web OOM: Infra #1216 (1024 MiB Spot + heap 640 + alarm 85 %), Terraform apply xanh, aa-crm-dev-web:289 COMPLETED, healthz 200; epic Done. PR: AA-CIS-Infra#1216.
- **AA-1269:** Drill restore bản sao DR us-west-2: available 8m30s, 5 bảng > 0, đầu migration CIS 540 / crm-106, dọn sạch; Done. Bằng chứng: docs/audits/2026-12-15-S313-dr-copy-restore-drill/README.md.
- **AA-1212:** Bài chấm golden tuần dùng judge v7 trên gpt-6-luna qua acc1 (trước ghim OpenAI API); worker :969 nạp plan đúng judge; epic Done. PR: AA-CIS-App#1889.
- **AA-1353:** Tách CONTEXT.md của Booking (core 279/275/204 dòng ở các repo), 4 PR, lịch OC-123; Done. PR: AA-Booking#483, AA-Partner#560, AA-TripPlanner-Web#368, root#1285.
- **AA-1184:** OC-107 runbook chứng chỉ (11 cert OK, sửa 2 dòng sổ), OC-108 plan acc1 No changes (7 resource), OC-109 plan acc3 No changes, OC-118 đọc bản sao DR, OC-028 tag + budget có; anomaly monitor không hỗ trợ dưới Billing Transfer. PR: root#1276. Bằng chứng: docs/audits/2026-12-15-S313-manual-plan-llm-serving/README.md.
- **AA-1186:** Xoá thật retention_llm_cassette (tech lead duyệt): job live tay xoá 7.450 / 7.852 ứng viên, archived 0; lịch chuyển live.
- **AA-1417:** Nghiên cứu một workspace cho nhân viên 3 việc: 22 trang CIS + 14 Booking + 7 CRM chạm tour, mô hình 46 mục / 20 bắt buộc, phương án B được duyệt (tour workspace ở CIS, case đại lý ở Booking); đo độ đầy đủ dữ liệu tour trên Dev. PR: root#1280. Bằng chứng: docs/audits/2026-12-15-S313-session/tour-data-completeness/.
- **AA-1213 (Linear):** 13 issue gộp Duplicate (AA-1367, AA-1315 → AA-1414; AA-1249 → AA-1243; AA-1247 → AA-1246; AA-1245 → AA-1307; AA-1306 → AA-1305; AA-1312, AA-1313 → AA-1311; AA-1250, AA-1251 → AA-1252; AA-1290 → AA-1289; AA-1330 → AA-1329; AA-1387 → AA-1386); AA-1418/1419/1420 chuyển về epic AA-1213; OC-002 13/13 PR release + dependabot merge.

## Thay đổi Hạ tầng

- Migration Apply cis/541, 542, 543, 544, 545, 546; booking bk-098 (AA-1416), bk-099 (AA-1426); bản copy Infra #1221, #1224, #1225.
- Infra #1216: CRM web 1024 MiB Spot + NODE_OPTIONS heap 640 + alarm 85 %, Terraform apply run 49437750286.
- Infra #1222: 18 bài học Infra thành guard; DB Isolation Probe chạy tay trên main sau đó.
- Terraform plan tay acc1 (OC-108) và acc3 (OC-109): No changes.
- Drill restore bản sao DR ở us-west-2 (OC-118): instance tạm đã xoá.

## Bằng chứng verify

- Comment Done-evidence trên Linear cho mọi issue đóng hôm nay (done_audit: cờ là heuristic theo chữ của bullet, comment bằng chứng có đủ).
- docs/audits/2026-12-15-S313-session/: aa-1406, aa-1410, aa-1411, aa-1413, aa-1416, aa-1426, c43-w51, con44-load, tour-data-completeness, state-snapshot.
- docs/audits/2026-12-15-S313-dr-copy-restore-drill/ và docs/audits/2026-12-15-S313-manual-plan-llm-serving/.

## Jira

Đã đăng 15/12 ~21:58 sau khi tech lead duyệt ("ok đăng hết 4 comment đi"), qua REST v2 bằng token của anh (không nhãn "Claude with"), dạng wiki:
- CON-44 comment 10829: một trả lời sau khi đổ dữ liệu, kèm file `CON-44-thieu-du-lieu.xlsx` (35 tour thiếu lịch trình / số ngày, 43 thiếu giá, 46 + 7 SKU chưa khớp). Trước khi đăng, theo câu hỏi của anh: "149 trường" viết lại thành "149 ô của 119 tour" kèm bảng theo trường; dòng 551 / 618 ghi rõ là tính từ phía sheet (hệ thống 1.014 tour, ~460 tour từ file khác).
- PR-41 comment 10830 (3/4, 6 ảnh, mã nội bộ đã che); PR-36 comment 10831 (1/4, 2 ảnh, thêm cột "Ảnh chưa gán tour" 1.771 theo anh); PR-37 comment 10832 (2/4, 3 ảnh).
Nháp `.tmp-session/S313/jira/CON-44-draft.md` và `drafts-open-issues.md` (rà 129 issue Jira mở). Nháp PR-41 cũ của S312 KHÔNG đăng (sai từ khi AA không bù phí NCC, AA-1416). Không có báo cáo tuần (thứ Ba).

## Còn lại

- **AA-1415** (In Review): còn đối chiếu sheet ↔ CIS thành trang admin + ảnh Upload preview.
- **AA-1427** (In Progress): chờ nhân viên nội dung đổi tên thư mục ảnh theo cột SKU + trả lời CON-44 được đăng; 46 dòng SKU không thấy tour, 7 dòng khớp nhiều tour trùng tên.
- **AA-1417** (In Progress): root #1280 (nghiên cứu) còn mở.
- **AA-1425** (In Review): A–G đã ship, chờ đóng với bằng chứng; AA-1418, AA-1419, AA-1420 (In Progress) cũng đã ship, chờ đóng.
- **AA-1004** (In Progress): OC-028: anomaly monitor không hỗ trợ dưới Billing Transfer, chờ chốt cách thay.
- Tour Đài Loan Wuling Sixiu vẫn thiếu ngày 3 sau khi viết lại (lỗi day_plan, sửa ở S314).
- Mục AA content tổng hợp lượt 1 của lane l11 (zz-s313-l11-*) còn draft, chưa retire.
- Log S312 ghi Jira "chờ" nhưng PR-42, PR-37, PR-38 đã đăng 12/12, PR-41 không đăng: sửa log ở root PR sau.

## Việc cần làm đầu phiên sau (S314)

1. S1 writer v2: day_plan gộp mọi khối cùng số ngày (không giữ khối đầu), coi "Day N Schedule / Notes" là một phần của ngày N; test day_parse + day_plan; guard validate từ chối ngày viết "nguồn không có chi tiết" khi khối nguồn của ngày đó không rỗng; viết lại tour Đài Loan Wuling Sixiu (cần issue: hỏi tech lead).
2. Guard validate S1 tất định: từ chối câu lộ quy trình ("in the source", "the supplier says") trong các trường aa_*, và kiểm bữa ăn đối chiếu exclusions ("with lunch" khi nguồn loại trừ bữa ăn), có test.
3. **AA-1415:** S314: đối chiếu sheet ↔ CIS thành trang admin + ảnh Upload preview (preview tách cảnh báo missing_fields khỏi lý do bỏ dòng; đối chiếu khớp theo country hoặc countries cho 8 tour Maldives), rồi Done.
4. **AA-1427:** S314: sau khi nhân viên nội dung đổi tên thư mục theo cột SKU: quét lại nguồn ảnh, đếm thư mục gắn tour theo SKU, báo trên CON-44; 7 SKU khớp nhiều tour đi cùng danh sách trùng CON-43.
5. 3 lượt chạy lịch đỏ: CI hygiene (gốc), Ops calendar (gốc, do OC-024 quá hạn), E2E Dev (Partner): đọc log, sửa hoặc ghi lý do.
6. Hội tụ WIP 11/8: đóng AA-1418, AA-1419, AA-1420, AA-1425 với bằng chứng đã có, chốt root #1280 (AA-1417), không kéo issue mới sang In Progress trước khi WIP ≤ 8.
7. snapshot.py: đọc crm.job hết giờ 900 s → giới hạn thời gian / truy vấn nhẹ hơn; OC-024 quá hạn (tech lead: e-mail root của tài khoản LLM serving).

## Bài học (đã chuyển vào skill/aa-lessons)

- Guard từ chối chạy cả bộ test thì không chạy từng file qua vòng lặp: thu hẹp bộ test hoặc hỏi (lane g5, RAM-1).
- Bên bằng chứng (nguồn) trong đầu vào lượt kiểm không được cắt ngắn; cắt thì kiểm viên báo nhầm "bịa" (Maldives).
- Đọc kết quả chạy thử Upload theo câu thông báo từng dòng, không theo blocked_count (missing_fields chỉ là cảnh báo).
- Viết lại một tour phải gửi batch_id mới: run-tour-async chống trùng theo tour + batch.
- SELECT … FOR UPDATE cần quyền UPDATE của role app; bảng chỉ ghi thêm khoá bằng pg_advisory_xact_lock (GRD-22).
- REVOKE quyền trên bảng xoá luôn GRANT cùng loại theo cột: replay migration cũ trong DB test dùng chung làm mất quyền cột (GRD-22).
- Guard mới: lane_start_guard coi lane là xong khi đã ghi file kết quả sau lần khởi động (guards.md).

## Lưu ý kỹ thuật cho phiên sau

- Sau root #1298 (g1, 34 hook): mở lại phiên Claude Code để nạp 2 hook mới.
- Điểm S1 10/10 với judge rỗng là đúng thiết kế (ADR 0020 D9: judge ngoài luồng chính với writer v2; điểm = validate).
- Deploy CIS khi đồng bộ ảnh đang chạy làm chết job sync (worker bị thay); từ CIS #1900 photo_sync chặn deploy.
- Danh sách tour trùng tên (CN 5, IN 11, LA 8, NP 3, JP 2, TH 1 nhóm) là việc hệ thống cho CON-43, không phải sửa tay.
- Script viết lại nhiều tour nên dùng route hàng loạt (hoặc "select all" của trang S1) thay vì một POST mỗi tour.

## Số đo phiên (AA-1418)

- Bắt đầu phiên: 2026-12-15T06:25+0700
- Tổng lượt gọi tool của điều phối: chưa đo
- Lượt gọi tool cho bước kiểm trạng thái đầu phiên: chưa đo
- Phút từ đầu phiên tới PR đầu tiên: chưa đo
- Số lần Nghiệp phải can thiệp: chưa đo

<!-- generated by tools/session/close_outputs.py from .tmp-session/S313-session.json; edit the record and run the tool again -->
