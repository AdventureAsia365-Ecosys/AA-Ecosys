# S319 — 22/12/2026: tập diễn tập 12 tour có giá mô phỏng gắn nhãn, đếm tour bán được hôm nay, công tắc chat theo đại lý, SKU ảnh CON-44, chi phí khi hết credit

Tác nhân: **Claude Code** (VSCode/WSL, Ultracode, 22/12 ~06:24 → ~17:20 +07). Số liệu cuối phiên: `docs/audits/2026-12-22-S319-pilot-rehearsal-prices/state-snapshot.md` (chụp 22/12/2026 16:07 +07). **20 PR merge** trên 6 repo (Booking 5, Partner 2, CIS 2, TripPlanner 2, Infra 2, gốc 7). **7 issue Done**.

## Trạng thái kiểm cuối phiên

8 service ECS đúng bản mới nhất (CIS api = worker 76e54f25, Booking 178100eb, CRM 8af852b7, TripPlanner ca39a432); migration 560 / bk-106 / crm-109 / tp-037; bảng job chỉ có một job lấy mẫu định kỳ; Sentry dev 0 sau khi xử lý; tour-sync PASS 16/16, nợ 0; không cảnh báo CloudWatch.

- ECS: 8 services running = desired, rollout COMPLETED; CIS api = worker dev-76e54f25e6b3.
- Migration: CIS 560, bk-106, crm-109, tp-037.
- Bảng job: 1 routine ops_status_sample running, 0 queued.
- PR mở: no open human PR (bot PRs only); root close PR to open.

**Cố ý để BẬT:** Dev ECS chạy bình thường (không tắt); Tập diễn tập 12 tour giá mô phỏng + DMC giả lập SUP-000085, SUP-000086 (giữ cho diễn tập 31/12, gỡ ở GL-29); Đại lý thử pilot-rehearsal-02-marker (giữ tới khi đọc xong job sao lưu 23/12, rồi kết thúc pilot và offboard).

## Quyết định của Nghiệp (theo giờ)

- 06:39 Tech lead confirmed the S319 list (13 items): live checks AA-1402/1460/1461/1186/1464; heavy lanes AA-1471 (+NEW-13 data repoint) and AA-1465; AA-1455/1456 live after AA-1471; AA-1452 CON-44 SKUs; XS lanes AA-1470 + S318 follow-ups; OC-111/112 cost review
- 08:06 Tech lead 22/12: build the pilot chat switch inside AA-1186 (per-agency setting, off for pilot)
- 08:06 Tech lead 22/12: a SKU the staff sheet gives to two tours stays with the first tour, the second stays empty, after checking that the tours really differ. Checked: all four pairs differ; 3 SKUs set, KR-SEOA-010 left empty (owner tour not certain)
- 08:09 Tech lead 22/12 08:06: fix Pillow CVE-2026-137940 at once with the fixed, not yet released code (no exception). 08:1x: note that at the due date CIS goes back to the official release (13.1.0, planned 02/01/2027)
- 08:48 Tech lead 22/12: KR-SEOA-010 to Explore South Korea on Foot; unclear photo folders go to the staff review queue in CIS instead of a guess. Done: 2 folders (49 photos) wait there, photos not moved
- 13:42 Tech lead 22/12: the AA-1471 rehearsal set = the 12 unblocked candidate tours (7 countries); the other 33 stay out
- 17:00 Tech lead: 'đăng Jira đi' (4 nháp CON-44, PR-24, PR-25, PR-26), 'xong hết thì dừng phiên luôn'

## Kết quả chính (theo issue)

- **AA-1402:** AA-1402 Done: kill switch, one-bell exception, content policy and tour-sync 16/16 verified live.
- **AA-1460:** AA-1460 Done: four fixed statements measured under their lines on Dev.
- **AA-1184:** OC-111 / OC-112 done: no-credit scenario about 321 USD in a normal month (credits ending 31/12 change almost nothing; only the Anthropic credit matters, about 29 USD/month), shared AWS costs split CIS 53 / CRM 21 / Booking 17 / TripPlanner 9 %. Bằng chứng: docs/audits/2026-12-22-S319-cost-scenario-showback/README.md.
- **AA-1470:** Partner #596 merged: the two Today chips share one clock (E2E check), parse5 8.1.1 clears the Security Audit gate. PR: partner#596.
- **AA-1465:** AA-1465 Done: Booking counts tours sellable today (4 of 952 live on Dev, equal to the price workbench), the session snapshot and weekly report print it, 45-tour pilot list generated. PR: booking#520.
- **AA-1213:** CIS #1958 live: Pillow built from the upstream fix commit (CVE-2026-137940), mammoth 1.12.3, pinned lint tools; checked in the running image. PR: cis#1958.
- **AA-1456:** Done: synthetic agency picks the non-default of two price options, line keeps it after reload, cost 2,077.93 USD matches, no DMC identity; CRM E2E Dev green.
- **AA-1455:** Done: DMC default/hide and hotel per night through the screens, read back by the API; synthetic data cleaned.
- **AA-1471:** E2E staff route list split into its own module; live 07e2bbe2, fence unchanged (3 roles refused 403). PR: booking#523.
- **AA-1471:** Open-ended price no longer breaks the agency tariff; live 178100eb, 12/12 rehearsal tours sellable, unfiltered tariff 200, no exception in the log. PR: booking#524.
- **AA-1471:** AA-1471 Done: CRM shows the simulated price label; live 8af852b7, 81 of 81 rehearsal rows labelled at 1440 and 390, no DMC identity, two E2E Dev runs green. PR: partner#597.
- **AA-1186:** Planning chat switch per agency live (migration cis/560): off for a new pilot, on after 7 s, off again locks an open page; other agencies keep the chat. PR: cis#1959, tripplanner#383, root#1398. Bằng chứng: .tmp-session/S319/aa1186/pilot-on-1440.png.
- **AA-1413:** CON-44: staff sheet of 21/12 loaded: 88 tours got a SKU (84 + 3 shared + KR-SEOA-010), 241 tours carry one; photo folders matched by SKU 128 to 204; 62 folders without a tour, 2 Korea folders (49 photos) wait in the staff queue. Bằng chứng: .tmp-session/S319/con44/sku_report_final.json.

## Bằng chứng verify

- Live probe 22/12: CRM report medians 5.3 / 7.4 ms (W52 811 / 797), job cost summary 117.5 ms mean over 8 calls (W52 355), status page latest read 0.5 ms and 0 temp blocks over 2,008 calls (W52 47 ms), breaker lock 0 ms max; measured on Dev after generated traffic, no pipeline wave ran.
- Live 22/12: kill switch run skipped=disabled with 0 cards, setting back on (v2); 2 identity rejects gave 1 bell, 0 rebuild jobs, 0 new place_card LLM rows, card back to auto_checked; deployed policy: content role has place_cards.review, lacks quality.write (merge, build, rebuild, facts refused). The E2E content account itself is stopped earlier by e2e_read_only.
- Live 22/12: PLACE_BROWSE_SQL 20 calls, 9.6 ms mean, 29 ms max; old COUNTRY_PLACES_SQL 0 new calls while 6 country pages were opened; tour_graph_build queued tour_place_read_refresh by itself. Left: a rewrite of a SYNTHETIC tour.
- 0 new spend_budget_alert since CIS #1954 (merged 21/12 07:44Z; last bell 02:05Z).
- retention_llm_cassette scheduled run 21/12 20:59Z succeeded in live mode, 0 candidates; scheduled live deletes on 18/12 and 19/12.
- DMC panel live with 2 synthetic DMCs: make default, hide, show all, reload, 390 px no overflow: 11/11 PASS; hotel per night still open.
- Chat switch live on an invented pilot marker: default off, on after 7 s, 1 answer (0.009 USD), off locks the open page; other agencies keep the chat. Scheduled backup check due 23/12 02:33, then end pilot and offboard the marker.
- Tour-sync final run after the synthetic DMC and hotel checks: 16/16 checks 0 rows, PASS as of 2026-12-22T06:13:36Z.
- 12 tours in the rehearsal set; fence 403s, labels and no-DMC-name checks pass; removal DRY RUN lists only simulated rows; found: an open-ended price (valid_to 9999-12-31) made the whole agency tariff 500, India tour switched off until fixed.

## Jira

Đã đăng — CON-44 #10896, PR-24 #10897, PR-25 #10898, PR-26 #10899.
Tech lead duyệt nguyên văn 4 nháp ('đăng Jira đi', 22/12 ~17:00); đăng bằng tools/jira/post_comment.py, 5 ảnh, không tag.

## Còn lại

- **AA-1186** (In Review): Công tắc chat live và kiểm đủ; còn đọc job sao lưu hằng ngày 02:33 23/12 có đại lý marker, rồi kết thúc pilot thử, offboard, Done + OC-120.
- **AA-1461** (In Review): Tốc độ đạt (9,6 ms); còn chứng minh bằng một lượt viết lại tour SYNTHETIC, gộp vào wave của AA-1468.
- **AA-1470** (In Progress): Phép so 2 chip đã merge; lượt E2E theo lịch xanh 1/5, sớm nhất đủ 25/12.
- **AA-1452** (Todo): Chưa làm. File lane S319 gắn nhầm mã này cho việc SKU CON-44; issue là ảnh bìa địa điểm.
- **AA-1471** (Done): Việc sau, ngoài phạm vi: giá mô phỏng có thể vào báo giá gửi khách mà không có nhãn; dòng tour mất nhãn khi giá mô phỏng bị thay; ba chỗ CRM có nhãn mới kiểm bằng test (tab Đặt dịch vụ, soạn báo giá, form thêm mục AA).
- Bảng giá đại lý Booking: một tour lỗi vẫn làm hỏng cả bảng; đại lý thấy ngày 9999-12-31 thay vì không thời hạn; 4 bộ lọc 'đến ngày' lỗi khi gõ 9999-12-31. Chưa có issue.
- Trang Hôm nay của chủ doanh nghiệp trong Booking đếm bước 'xong', có thể lớn hơn số tour bán được hôm nay.

## Việc cần làm đầu phiên sau (S320)

1. **AA-1186:** Sau 02:33 23/12 đọc trạng thái job sao lưu tp_tenant_backup, phải có đại lý marker; rồi kết thúc pilot thử, offboard, Done, đóng OC-120.
2. **AA-1466:** Lane nặng: DMC của phương án lưu trên dòng báo giá, 409 khi đổi DMC lúc đang giữ chỗ, kiểm lại N1-N3 lúc giữ và xác nhận; migration + review độc lập.
3. **AA-1468:** Lane nặng thứ hai (kéo từ S321, chỗ trống vì AA-1329 xong sớm): cổng chất lượng rẻ, PR 0 USD; wave mẫu đóng luôn AA-1461.
4. **AA-1467:** Lane nhẹ: thêm bước 11-14 vào b2b-e2e, chỉ --check, chưa chạy thật.
5. **AA-1470:** Đếm lượt E2E Dev theo lịch xanh (đích 5).
6. Hỏi tech lead có tạo issue cho bảng giá đại lý bền hơn (một tour lỗi không làm hỏng cả bảng, ngày không thời hạn, 4 bộ lọc).

## Lưu ý kỹ thuật cho phiên sau

- Mã nhầm: file lane S319 ghi AA-1452 cho việc CON-44; đúng là việc dữ liệu không có issue riêng, bằng chứng ở log và nháp Jira.
- Bật bán tour Ấn Độ làm bảng giá đại lý trả 500 cho mọi đại lý trên Dev khoảng 10 phút; tắt lại ngay, sửa bằng Booking #524.
- CRM E2E Dev và script kiểm màn hình CRM dùng chung tài khoản E2E: chờ E2E xong rồi mới chạy.

Chốt phiên: 60 phút (từ bản ghi phiên tới đầu ra cuối cùng).

## Số đo phiên (AA-1418)

- Bắt đầu phiên: 2026-12-22T06:24+0700
- Tổng lượt gọi tool của điều phối: 699
- Lượt gọi tool cho bước kiểm trạng thái đầu phiên: 2
- Phút từ đầu phiên tới PR đầu tiên: 56
- Số lần Nghiệp phải can thiệp: 2
- Đo từ transcript lúc 2026-12-22T16:13+0700 (W = input + 2×cache write + 0,1×cache read + 5×output)
- W cả phiên: 64,3M (điều phối 25,7M, subagent 38,5M); W mỗi PR: 3,2M
- Lane: 6, trung vị 25 phút và 4,1M W; vượt budget 1/6
- Tin nhắn Nghiệp gõ: 7

<!-- generated by tools/session/close_outputs.py from .tmp-session/S319-session.json; edit the record and run the tool again -->
