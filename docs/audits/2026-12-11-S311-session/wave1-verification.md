# Đợt 1 tự động hoá — kết quả soát từng việc (S311)

Mỗi việc được một agent độc lập soát theo: đúng nghiệp vụ, giữ hàng rào an toàn, thân thiện, đúng với code. 11 giữ (đều có điều chỉnh), 1 loại. Issue soạn từ kết quả này.

## DROP · S · AA-Ecosys root (docs/audits/2026-12-11-S311-session/*.md, docs only); AA-Booking

**Nghiệp vụ.** The tile and its list only read data. They make no decision, so no business rule depends on them. The ADR 0024 FIT middle-layer flow is unchanged: supplier answers on B2B on-request lines still go through app.b2b.desk.answer_line with b2b_desk.write, under the existing confirmed-line guard (409 b2b_line_answered). Price maker-checker, two-person content publish, the BO's money decisions and the elephant-policy holds are not involved. Since 09/12 the tile counts supplier bookings in status `requested` on open trip cases (OPEN_CASE_SQL: case status not cancelled/completed and not deleted), and it opens exactly those rows. The old risk was that the desk read "0" and thought no supplier answer was overdue while 9 were outstanding, and that risk is gone. A traveller or agency is only affected if a late supplier answer is missed, and the Late badge and the overdue hint (driven by the supplier_answer_days policy setting, not hard-coded) now cover that. One limit remains: this tile counts ops supplier bookings, not the B2B desk supplier requests (app/b2b/supplier_requests.py, with 12 h/20 h reminder mails). Those show on the B2B desk Inbox chip "Supplier answered". The two are different objects, so they should not be merged into one number.

**An toàn.** No control is removed or weakened. The fix that already shipped made access stricter: the tile now needs both ops.read and supply.read (SUPPLIER_ANSWERS_PERMS), matching the rule of the Suppliers page it opens. Both endpoints stay read-only behind require("ops.read"). It adds no migration, setting, job kind or audit change, and the list's answer action stays on the trip case's Suppliers tab, where the existing audited transitions apply. Two-person rules, audit, spend caps and retention are untouched.

**Thân thiện.** Already better on Dev. The tile number now equals the "Waiting for a supplier's answer" list it opens ("N waiting", with Late badges and a line saying where to answer). The fixed roles sales/contracting/admin/finance have both ops.read and supply.read, so the B2B desk staff member sees the tile. Remaining noise is only in the documents: trang-role-guide.md (lines 32, 83, 194) and automation-over-approval.md (table row at line 88, wave-1 bullet at line 127) still tell the staff member and the BO that the tile is broken (0 vs 9). That would make them distrust a correct number. One check is also missing: the S309 UAT ran as admin, and BK-02/A11 has not been re-run live as the B2B desk persona.

**Thay đổi so với đề xuất.** Drop this item from the wave-1 code list. No code change is needed; it shipped in Booking #457 and runs on Dev. Replace it with one small root-docs and verification step (no new Linear issue; track it under AA-1394 or the S311 log): (1) In automation-over-approval.md, change the section 3 row "Tile BK-02 trên Today" to "đã sửa (Booking #457, live 2d42562b)" and remove the wave-1 bullet "S Fix the Today supplier-answers tile count (BK-02)". (2) In trang-role-guide.md, remove the "Lỗi Today đã biết ... BK-02" text at lines 32, 83 and 194, so the staff member is not told to distrust a correct number. (3) Re-run runbook A11 for this tile on Dev as the B2B desk persona (sales role) and as the BO view. Record "tile = list total" as evidence before section 3 relies on the tile for exception-based work. Optional, outside this item: a one-line hint on the tile or list saying B2B desk supplier requests are on the B2B desk Inbox ("Supplier answered"), so the two waiting counts are not confused.

## MODIFY · M · AA-Booking (backend app/catalog/price_versions.py + routers/price_versions.py, f

**Nghiệp vụ.** Tiền đề sai. "836 giá tay" không phải 836 dòng giá đang chờ duyệt. Đó là 836 tour "Need hotels and services" (UAT S308 live-ui/report-lane3.md:30: 4 bán được + 836 cần hotel/dịch vụ + 5 sẵn sàng = 845). Các tour này chưa có cơ sở giá nào, nên việc nghẽn là người nhập (TL/BO nhập component hoặc giá tay), không phải người duyệt. Con số "tiết kiệm ~14 giờ" không có hàng đợi thật đứng sau. Ngoài ra Booking duyệt theo price list VERSION (cả bảng giá của một tour trong một khung ngày), không duyệt từng dòng. ADR 0005b đã cố ý bác phương án "một version cho mỗi dòng giá".

Rủi ro nghiệp vụ nếu làm đúng như câu chữ hiện tại:
(a) "Không bị cờ" lúc này gần như đồng nghĩa với "chưa được kiểm". Trong `version_diff.diff_rows`, một dòng `added` (giá lần đầu, `before=None`) không bao giờ có `highlight`. `below_floor` chỉ tính được khi dòng có net hoặc tour có component. Tour giá tay không có component và không có net thì không bao giờ có cờ. Vì vậy giá đầu tiên của mọi tour giá tay sẽ lọt vào lô "sạch". Đây đúng là trường hợp ADR 0005b d8 bắt buộc phải có checker ("the first version of a plan, and every hand-entered or imported version, always waits for a checker").
(b) Hậu quả cho đại lý: giá b2b được publish lên tariff/RRP ngay (`_rebuild` → `recompute_plan`). Giá gõ nhầm thấp thì AA bán lỗ biên; gõ nhầm cao thì đại lý mất deal. Quote đang mở được tính lại giá khi hết hạn (`impact.open_quotes`). Booking đã confirm thì không bị tính lại giá (ADR 0005b), nên khách du lịch không bị đổi giá sau khi chốt.
(c) Với NCC không có tác động trực tiếp (chỉ là giá bán). Nhưng bán dưới net khi không có net trên hồ sơ thì không ai bắt được.
(d) Version có dòng `removed` khiến một số ngày không còn quote được. Hiện điều này không phải cờ theo từng dòng, chỉ nằm ở `summary.removed`.
(e) FIT middle layer (ADR 0024): batch không lộ net/margin/maker cho đại lý (hand_price.py "never shown to an agency"), nên không vi phạm.
(f) BO vẫn là người quyết tiền: lô chỉ dùng ngưỡng sẵn có trong Policy (`diff_highlight_pct`, floor margin của Pricing › Rules), cả hai đã là thay đổi 2 người.

**An toàn.** Có 3 chỗ làm yếu kiểm soát nếu làm như đề xuất:

(1) Maker-checker có thể sập thành 1 người. `owner_self_approval_allowed` đang ON trên Dev, và `price_versions.approve` gọi `self_approval.check(..., allow_self=True)`. Batch mà gọi lại hàm này thì BO tự duyệt hàng loạt giá của chính mình. Cụm "second person still approves" trong đề xuất khi đó sai. Cách giữ: batch phải gọi với `allow_self=False`, loại hẳn version có `created_by = caller`. BO tự duyệt vẫn chỉ được làm từng version, mở ra xem, có gắn cờ `owner_self_approved`.

(2) ADR 0005b d9: "The approve button shows only after the diff has been shown". PR #465 (10/12, AA-1241 Tradeoffs) vừa chốt "Approve is offered only on the opened version, not from the list band". Duyệt một chạm từ list đi ngược quyết định đó. Cách giữ: màn duyệt lô phải hiện diff đã đóng băng của từng version (gọn: số dòng, min/max đổi %, impact), gửi `diff_sha256` của từng version, và server kiểm từng cái (409 `diff_changed` thì bỏ cái đó, báo theo dòng). Ghi một dòng Note sửa ADR 0005b d9 ở repo gốc.

(3) Audit: mỗi version vẫn ghi `price_version.approved` qua đường sẵn có. Thêm `batch_id` và số version trong lô vào payload để truy được "duyệt theo lô".

Không đụng đến: spend cap (không gọi LLM); lưu trữ pháp lý (version không bao giờ bị xoá, đảo lại bằng withdraw có lý do của người thứ hai và `withdraw_preview` sẵn có); phân quyền (`price_version.approve`, Trang không có, bk-092/CHECK bk-062). Không cần ngưỡng mới. Nếu cần trần cỡ lô thì để là tham số Policy (2 người), không viết cứng.

**Thân thiện.** Lợi thật nhưng nhỏ, và chỉ xuất hiện sau khi có bulk import. Workbook import (`price_import.py`) tạo một draft cho mỗi tour, sau đó maker phải Submit từng tour ở tab Versions, rồi checker phải mở từng version để Approve. 50 tour là 100 lần bấm qua 50 trang. Nếu chỉ có batch approve, phía maker vẫn tắc. Nên đi kèm "Submit mọi draft của một file import với một lý do".

BO là checker chính cho giá TL nhập. Một màn "duyệt lô" mở từ ô My work "Price versions to approve" (`price_version_queue.approval_queue`, ô đã bằng list) dễ hơn và thân thiện hơn, với điều kiện:
- version không đủ điều kiện vẫn hiện, xám, ghi lý do loại ("giá lần đầu: mở ra xem", "có dòng dưới sàn", "có ngày bị bỏ", "khung ngày đã qua: chỉ Reject", theo `versionBandFlags`, "của chính bạn");
- kết quả theo từng dòng khi lô thành công một phần. Không có trạng thái "nửa duyệt" mơ hồ;
- không thêm thông báo hay nhắc mới. Ô sẵn có là đủ.

Trang không bị ảnh hưởng (không nhập hay duyệt giá).

Đề xuất ước "~14 giờ một lần". Thực tế hôm nay số version pending gần như 0 (chưa đo live trong lần kiểm này). Nên dời khỏi đợt 1, hoặc chỉ làm khi bulk import giá đầu tiên tạo ra hàng đợi thật.

**Thay đổi so với đề xuất.** Đổi tên và phạm vi thành: "Approve clean price versions from the pending list in one review sheet (second person only)".

1. Điều kiện để một version vào lô (server tính, client không quyết):
   - mọi dòng `kind` là `changed` hoặc `unchanged`, không có `added` (giá lần đầu luôn phải mở ra xem);
   - `summary.highlighted = 0` và không dòng nào `below_floor`;
   - với `component_basis=true` thì không dòng b2b nào có `component_margin` null. Với tour không có component thì mọi dòng phải có net, để floor tính được. Không kiểm được thì không phải "sạch";
   - `summary.removed = 0`;
   - `travel_to` ≥ hôm nay;
   - `created_by` khác người duyệt;
   - không phải `source='provisional'`.
   Chỉ dùng ngưỡng sẵn có (`diff_highlight_pct`, floor của rule), không thêm ngưỡng mới.
2. Endpoint `POST /booking/catalog/price-versions/approve-batch` với `[{id, diff_sha256}]`:
   - cùng quyền `price_version.approve`;
   - gọi checker với `allow_self=False`, không bao giờ tự duyệt theo lô;
   - kiểm lại điều kiện và sha cho từng version;
   - trả kết quả theo từng version, có lô thành công một phần;
   - audit `price_version.approved` cho từng version, thêm `batch_id` và `batch_size`.
3. Màn review sheet mở từ ô My work hoặc list pending: hiện tóm tắt diff đã đóng băng và impact của từng version (đáp ứng d9). Version bị loại vẫn hiện, kèm lý do và link mở ra.
4. Phía maker: thêm "Submit all drafts of this import file" với một lý do. Nếu không có bước này, lô không có gì để duyệt.
5. Repo gốc: thêm Note vào ADR 0005b d9, ghi rằng review sheet là một cách "hiện diff trước khi duyệt" và giá lần đầu không bao giờ duyệt theo lô.
6. Xoá con số "836 / ~14 giờ" khỏi đề xuất. Dời mục sang sau bulk import giá đầu tiên (đợt 2), hoặc giữ ở đợt 1 nhưng ghi rõ "chưa có hàng đợi, lợi ích = 0 cho tới khi import".
7. Test: bản đầu bị loại; bản của chính BO bị loại dù switch ON; sha lệch thì 409 theo dòng; khung ngày đã qua bị loại; tour không có net hay component bị loại.

## MODIFY · M · AA-CIS-App là chính (router My work/Today, workqueue_counts, frontend Today và P

**Nghiệp vụ.** Không đụng quy tắc nghiệp vụ B2B nào: thẻ địa điểm là dữ liệu dùng chung của AA (ADR 0025 dòng 514). Thẻ không phải nội dung được publish. Việc này không chạm FIT middle layer (ADR 0024), maker-checker giá, tiền hay hold chính sách voi. Theo AA-774, thẻ không chứa câu nào về hoạt động của khách, nên không có claim cưỡi voi.

Rủi ro thật nằm ở 2 đường thẻ chảy ra ngoài, và mẫu phải bắt được cả hai:
(a) Fact của thẻ là dòng nguồn "P" mà gate F9 của T9 coi là có căn cứ (`claim_rules.py:60`, :625). Fact sai sẽ qua gate và lên bài đăng của đại lý dưới nhãn `ai_generated`. Đại lý chịu tiếng.
(b) Danh tính của thẻ (`display_name`, `locality`, `region`, `country`) đi vào `catalog.v_tour_place` (CIS 228/432), view này được grant cho tripplanner và booking. Danh tính sai thì khách du lịch thấy sai tên hoặc sai ghim bản đồ, DMC hoặc desk thấy sai tên điểm.

Vì vậy mẫu phải kiểm cả danh tính, không chỉ fact. Ngưỡng ">3 lỗi/100 thẻ" với ~10 thẻ/tuần mất khoảng 10 tuần mới đủ n cho một nhóm. Tách nhỏ theo nhóm thì gần như không bao giờ chạm ngưỡng, nên ngưỡng này phải đi kèm n tối thiểu và một đợt baseline trước.

**An toàn.** Bỏ tile không làm yếu kiểm soát nào. Tile là WATCH, `counts_toward_total=False` (`admin_my_work.py:219`). Thẻ không bao giờ chờ người: writer dùng mọi thẻ có `status <> 'rejected'` (`place_cards.py:200`, :989; view 228:147). Trạng thái `verified` không có tác dụng gì ở downstream. Kiểm soát thật vẫn giữ nguyên: model nháp + model kiểm khác vendor chỉ giữ fact `supported`, `drop_unverifiable`, giới hạn loại fact (AA-774). Phép thử lấy mẫu là kiểm soát THÊM.

Ba điểm phải giữ:
(1) Verdict của mẫu đi qua route sẵn có `PATCH /admin/content-quality/place-cards/{id}`. Route này đã ghi `audit_log` `place_card.status` và kích `source_fanout` đánh dấu các bài T9 đang trích thẻ. Thêm `details.source='weekly_sample'` cùng sample_id và nhóm, để đo được tỉ lệ lỗi mà không cần bảng audit mới.
(2) "Làm lại cả nhóm" không được tự chạy. Mỗi lần rebuild là LLM trả tiền (REBUILD_MAX_CARDS ≤40 mỗi job) và đổi fact của thẻ đang dùng ở bài T9 live. Khi nhóm chạm ngưỡng, hệ thống chỉ tạo một ngoại lệ trên digest của TL. TL bấm rebuild, chặn bởi trần chi tiêu theo mẫu `cis.spend.*` / `shared/cost_guard.py`. Panel AI dán nhãn ghi `shared.llm_call_log` với role judge.
(3) Không cần 2 người, vì không dính tiền, pháp lý hay gian lận.

**Thân thiện.** Bớt ồn rõ rệt. Hôm nay BO (role admin, tile không có cờ `not_business_owner`) và TL cùng thấy một con số 4.858 không ai xử lý được (UAT S309, S308).

Đề xuất: thay tile, không xóa trống. Thay bằng một tile "Mẫu thẻ địa điểm tuần này: N cần xem" có hạn trong tuần, chỉ giao cho TL (`not_business_owner=True`, hoặc lọc theo người được giao như `review_assigned_to_me`). Bấm vào mở `/admin/places/cards?sample=<tuần>`, mỗi thẻ hiện số tour live đang dùng và các bài T9 trích nó.

Trang không đổi gì: preset content có `place_cards.review` nhưng không có `quality.write`, nên vốn không thấy tile. Trang vẫn verify/reject được khi gặp thẻ sai.

Tránh trạng thái gây rối: không để 4.858 thẻ `auto_checked` hiểu như "chưa duyệt". Đổi nhãn trạng thái trên trang thành "dùng được (máy kiểm)", và sửa role guide (thẻ đã được dùng).

**Thay đổi so với đề xuất.** Tách thành 2 việc.

**Việc 1 (S): thay tile.** Đổi `place_cards_to_review` thành tile mẫu tuần (hoặc bỏ hẳn nếu việc 2 chưa ship).
- Sửa `TILES`, `workqueue_counts`, `myWork.ts`, `messages.ts` và test.
- Sửa registry ở repo gốc và bản copy byte trong CIS cùng một đợt (đổi contract ADR 0025).
- Tile mới: `not_business_owner=True`, có hạn theo tuần, không cộng vào tổng.

**Việc 2 (M): mẫu tuần có phân nhóm.**
1. Job kind mới chạy mỗi tuần. Rút `cis.content.place_card_sample.size_per_week` thẻ (mặc định 10; min/max seed trong migration, lint CIS 427). Trọng số theo số tour live dùng thẻ. Nhóm theo:
   - kỷ nguyên `created_at` (route/prompt);
   - thẻ khác nước với tour;
   - tên generic;
   - thẻ có locality/region bị xóa lúc kiểm;
   - thẻ ≤2 fact;
   - thẻ mới trong 7 ngày.
   Rút thêm mẫu ngay sau mỗi lần đổi route hoặc prompt của `a3_place_card` / `a3_place_card_check`.
2. Mỗi thẻ kiểm danh tính VÀ từng fact. Bỏ hai tín hiệu "unsure" và "báo lỗi" vì không tồn tại. Thay bằng các dòng F9 WARN/FAIL trích dòng P.
3. Verdict qua PATCH sẵn có, kèm `details.source/sample_id/stratum`.
4. Panel AI dán nhãn trước, ghi `llm_call_log`, có trần chi tiêu. TL chỉ xem các chỗ panel bất đồng cộng 2 thẻ panel đồng ý chọn ngẫu nhiên. Phụ thuộc quyết định TL-10.
5. Ngưỡng `.rebuild_error_pct` (3) chỉ có hiệu lực khi n trong nhóm ≥ `.min_n` (30). Riêng lỗi danh tính thì báo ngay từ lỗi đầu tiên. Vượt ngưỡng chỉ tạo ngoại lệ trên digest của TL. Rebuild do TL bấm, có trần USD, không tự chạy.
6. Làm baseline 30 thẻ trọng số cao trước tuần đầu, gộp với "AI-panel baseline audit" của đợt 3.

Sửa role guide: thẻ đã được dùng, `auto_checked` = dùng được.

## MODIFY · S · apps/AA-Booking (backend app/ops/supplier_bookings.py + a lookup shared with app

**Nghiệp vụ.** Tiền đề chỉ đúng một nửa. Phần net đã có sẵn trong code, phần mã (ref) thì chưa có.

Rủi ro nghiệp vụ chính: câu "yes" của supplier request (SR) và câu "confirm" của supplier booking (SB) là hai cam kết khác nhau.
- SR được gửi trước khi có hold. Mail SR tự gọi là "Booking request" và xin "confirmed, with your booking reference" (`b2b/supplier_request_mail.py:134-141`). Khi rút SR, mail báo "please release what you held" (`:170`). Vậy mã trong SR là mã giữ chỗ tạm của DMC.
- DMC chỉ biết booking là thật qua bước SB: "Mark requested" hoặc gửi purchase order (PO). Mail PO ghi "Please confirm each line with your booking reference" (`finance/supplier_orders.py:503`). Không có mail nào báo DMC "đại lý đã confirm" từ phía SR.
- ADR 0024 cũng ghi "a full confirmation binding at the stated net" là điều khoản của DMC contract schedule. Schedule này chưa DMC nào ký (mục 5 của đề xuất, câu hỏi cho counsel).

Vì vậy, nếu "A" được hiểu là tự confirm SB bằng mã SR thì sẽ bỏ mất bước báo DMC chốt booking:
- Với traveller: DMC có thể nhả chỗ đang giữ tạm. Khách tới nơi không có chỗ, mà voucher vẫn in "confirmation number" bằng mã SR. `b2b/vouchers.py:58` lấy `hotel_confirmation_ref`, không có thì lấy `confirmation_ref`.
- Với đại lý: bản xác nhận cũng in mã đó (`b2b/confirmation.py:73-147`), nên đại lý nhận một mã có thể không còn hiệu lực.
- Với supplier: DMC không nhận đơn chốt. Bill và payout sau này cũng không có đơn chốt để khớp.

Nếu chỉ điền sẵn (prefill) mã SR vào hộp Confirm, và SB vẫn phải qua requested rồi mới tới confirmed, thì nghiệp vụ giữ đúng:
- FIT middle layer (ADR 0024 d13): mã chỉ đi ra voucher như hôm nay, không lộ tên DMC hay net.
- Maker-checker giá, quyền BO về tiền, hold chính sách voi, publish 2 người của content: item này không đụng tới.

Net không đổi: item không đặt net mới. Net vẫn là net đã xác nhận ở SR, hoặc net của final quote (đã được scale theo SR).

**An toàn.** Bản prefill không bỏ hay làm yếu control nào:
- Confirm SB vẫn cần `ops.write`, và `b2b_desk.write` khi SB gắn với dòng B2B.
- `confirm()` vẫn đòi trạng thái `requested` (`ops/supplier_bookings.py:713-719`). Bước báo DMC chốt booking vẫn còn.
- Audit `supplier_booking.confirmed` vẫn ghi người bấm.

Cần thêm để giữ truy vết:
- Audit `after` ghi `ref_source` (`supplier_request` hoặc `typed`) và mã `SR-xxxxxx`.
- Cần biết staff giữ nguyên hay sửa mã điền sẵn.

Không được làm:
- Tự confirm SB (actor `system`).
- Tự confirm ngay khi gửi PO.
Làm vậy là bỏ lời "yes" của DMC cho đơn chốt. Đây là loại "nhận dòng mà NCC chưa yes" mà mục 4 của đề xuất xếp vào nhóm phải giữ người.

Về tiền:
- Net trên SB là planned cost. Sau này bill sẽ so với nó (đề xuất "net không do người tạo bill đặt").
- Net này do desk gõ từ mail lúc trả lời SR. Đó là kiểm soát 1 người có sẵn từ trước, item này không làm tệ hơn.
- Nên hiện nguồn net (SR code, `answered_by`) trên SB để bước kiểm bill sau này đọc được.

Item không động tới spend cap, lưu giữ pháp lý hay dữ liệu cá nhân. SR không mang danh tính khách (DM-6.8).

**Thân thiện.** Lợi cho staff có thật nhưng nhỏ hơn đề xuất ước. Net đã tự mang sang, nên chỉ đỡ việc tra SR rồi gõ lại mã. Ước 1–2 phút mỗi SB, không phải "~6 phút". SB trên Dev hiện mới khoảng 4 dòng.

Hộp Confirm hôm nay để trống mã (`frontend/app/(staff)/cases/[code]/SuppliersTab.tsx:420-480`, `useState("")`).

Bản thân thiện nên làm thế này:
- Điền sẵn mã và ghi rõ nguồn, ví dụ: "Từ trả lời SR-000066 ngày dd/mm. Kiểm lại với trả lời của DMC cho PO/booking request; mã khác thì sửa."
- Nếu SR đã bị rút, thay thế hoặc nhà cung cấp khác thì không điền, tránh trạng thái gây nhầm.
- Không thêm thông báo, không thêm chip mới, nên không thêm nhiễu.

Có thể nhầm ở chỗ: mã điền sẵn trông như DMC đã trả lời đơn chốt. Dòng nguồn ở trên là cách giảm nhầm.

Các trường hợp net vẫn để trống (ghi chú `SPLIT_NET_NOTE` hoặc `NO_NET_NOTE`) giữ nguyên, vì không chia tự động an toàn được. Những SB không có net này sẽ bị bỏ khỏi "Create orders" của PO (`finance/supplier_orders.py:7`). Nên hiện chúng thành ngoại lệ rõ ràng trên tab Suppliers, đừng để mất im lặng.

Item không chạm BO: BO không thấy gì mới.

**Thay đổi so với đề xuất.** Đổi item từ A (tự động) sang "C một chạm" (prefill). Tên đề xuất: `Prefill the supplier's request ref (and show the net source) when confirming a supplier booking`.

1. Backend, phần out của SB (`ops/supplier_bookings.py`):
   - Trả thêm `request_answer`: `{code, supplier_ref, answered_at, status, net_amount, net_currency}`.
   - Chỉ trả khi SR thỏa đủ: status `confirmed` hoặc `confirmed_new_net`; cùng `supplier_id` với SB; cùng quote đã confirm hoặc final quote của nó; khớp theo `trip_plan_id` hoặc theo `quote_part_id` ∈ `part_nos`.
   - Lấy câu trả lời mới nhất theo `answered_at`.
   - SR đã `cancelled`, hoặc SB đổi nhà cung cấp (`create_for_part` với supplier khác): không trả gì.
2. Frontend `ConfirmBooking`:
   - Chỉ điền sẵn `supplier_ref` khi SB ở trạng thái `requested`, kèm dòng nguồn "Từ SR-xxxx ngày …; kiểm với trả lời của DMC".
   - Staff vẫn bấm Confirm. Không có nút "Confirm all".
3. Audit `supplier_booking.confirmed`: thêm `ref_source` (`supplier_request` hoặc `typed`) và `supplier_request_code`.
4. Không tự confirm, không actor `system`, không confirm khi gửi PO.
   - Tự confirm chỉ xét lại ở đợt sau, khi đủ cả hai: DMC đã ký schedule có điều khoản "full confirmation binding" (`terms_basis`), và có link trả lời một lần cho đơn chốt.
5. Sửa bảng mục 3 của đề xuất:
   - Ghi rõ net đã được mang sang (AA-1362, AA-1359). Item chỉ còn phần mã và việc hiện nguồn net.
   - Hạ ước tiết kiệm xuống ~1–2 phút mỗi SB.
   - Đổi cột mức tự động từ A thành C một chạm.
6. Các SB không có net (`SPLIT_NET_NOTE`, `NO_NET_NOTE`): hiện thành ngoại lệ trên tab Suppliers ("cần nhập net trước PO"). Không chia net tự động.
7. Tạo issue Linear phải hỏi Nghiệp trước (steering). Chưa tạo.

## MODIFY · S · AA-CIS-App (services/quality/review_assignment.py, api/routers/admin_pipeline/re

**Nghiệp vụ.** Đúng nghiệp vụ, nhưng chưa đủ. Lý do đúng:
- Việc này chỉ đổi cách giao dòng và cách nhắc. Không đổi ai được quyết. Approve một dòng chính sách voi vẫn cần `content.publish` (BO/admin). Trang vẫn nhận 403 `approval_required`.
- Master bị giữ vẫn `inactive / policy_hold`, nên tour cưỡi voi không bao giờ tự lên bán.
- Khớp quyết định của chị Thư ngày 08/10 (giữ nguyên văn bản, người duyệt) và memory `review-queue-no-reminders` (chỉ hiện số, không nhắc, không giao việc).
- Không đụng tầng trung gian FIT (ADR 0024), maker-checker giá hay tiền. Không ảnh hưởng đại lý, NCC hay khách: các tour này hôm nay đã ngừng bán và vẫn ngừng bán.

Chưa đủ, vì 3 lỗ:
1. Khoảng 45 dòng voi ĐÃ được tự giao cho BO, hạn 12/12. Chỉ thêm bộ lọc thì không gỡ được chúng. Từ 13/12 (ICT), ô "assigned to you" (`review_assigned_to_me`, `own_due`) và tổng late liên app (workqueue.counts.v1) sẽ báo BO trễ khoảng 45 dòng. Đó chính là kiểu nhắc mà quy tắc cấm.
2. Nút "Assign all unassigned" mặc định ở view `policy=all` (`frontend/lib/reviewPolicy.ts`; `review_assign.py:58` đổi `all` thành None). Trang bấm một lần là các dòng voi lại về tên BO, có hạn mới.
3. Rủi ro kinh doanh duy nhất: tour voi nằm im mãi thì mất doanh thu. Nhưng đây là lựa chọn của BO (trang quyết định thứ Sáu, §6 mục 1, mặc định (i)). Ô WATCH vẫn giữ số đếm, nên không bị quên trong im lặng.

**An toàn.** Không gỡ hay làm yếu kiểm soát nào:
- Không đổi người duyệt hai bước.
- Không đổi quyền (`review.act` để giao, `content.publish` để approve).
- Không đụng trần chi phí hay hạn lưu giữ pháp lý.
- Approve vẫn ghi `review.decided`, như cũ.

Điều kiện để giữ an toàn khi sửa:
1. Gỡ giao dòng phải có audit: mỗi lượt một dòng (action mới `review.unassigned`, hoặc `review.assigned` với `assignee_id=null`), actor `system:auto_assign`, details `{reason:"policy_hold", review_ids, count}`.
2. Đảo lại được: bất kỳ ai có `review.act` giao lại bằng tay là xong.
3. Chỉ gỡ dòng mà `assigned_by = 'system:auto_assign'`. Không bao giờ gỡ lượt giao bằng tay của người. Nếu BO tự nhận việc thì vẫn giữ.
4. Không thêm đường nào để approve dòng chính sách.
5. Ghi update thẳng vào bảng tiền hay dữ liệu nghiệp vụ là không cần. Chỉ đụng các cột giao việc, và CHECK `review_queue_assignment_chk` (CIS 533) cho phép cả hai cùng NULL.
6. Dòng T2 của tenant không thuộc hàng đợi master (`tenant_id = MASTER_TENANT`; `row_is_policy_sql` cũng đòi `generated_content_id IS NOT NULL`), nên không đổi gì.

**Thân thiện.** Dễ hơn và đỡ ồn:
- BO không bị chuông hay ô late báo khoảng 45 tour voi mà BO chưa định quyết.
- Ô "assigned to you" của BO chỉ còn việc quyết được thật (khoảng 24 dòng "policy none", sẽ do mục expire riêng xử lý).
- Trang không thấy việc giả trong hàng đợi của BO.

Trạng thái dễ gây nhầm cần sửa:
- Gỡ giao xong, dòng voi hiện "Unassigned". Trang có thể tưởng là bị bỏ sót rồi bấm giao lại.
- Nên hiện nhãn "Business owner decides (policy) · no due date" thay cho "Unassigned" trên dòng chính sách (đã có `policy_review` trong row view), và ẩn hoặc tắt dòng đó khỏi lượt giao hàng loạt ở view `all`.

Không tạo ồn mới: ô WATCH `review_held_by_policy` vẫn có (`counts_toward_total=False`), chỉ hiện số. Đúng tinh thần "chỉ hiện số".

Ghi chú: sau thay đổi này, việc tắt toàn bộ chuông (`reminders_enabled=false`) không còn cần vì lý do voi. Có tắt hay không chỉ phụ thuộc 24 dòng còn lại. Đây là setting, đảo lại được (T3).

**Thay đổi so với đề xuất.** Đổi tên issue thành "Keep elephant-riding policy reviews out of Review Queue auto-assign, reminders and due dates". Phạm vi:

1. `review_assignment._pending_where()` truyền `policy=NO_POLICY_FILTER`, nên cả auto-assign lẫn reminder digest bỏ dòng chính sách. Lọc bằng `row_is_policy_sql`, KHÔNG gọi `is_policy_only_hold` (proposal ghi sai cơ chế).
2. `daily_pass` thêm bước tự dọn: các dòng chính sách đang pending có `assigned_by = 'system:auto_assign'` thì đặt `assigned_to`, `due_at` về NULL.
   - Ghi một dòng audit `review.unassigned` (actor `system:auto_assign`, reason `policy_hold`) trong cùng transaction.
   - Không đụng lượt giao bằng tay.
   - Dòng nào BO tự nhận thì chuông vẫn không đếm (theo bước 1), nhưng ô "assigned to you" vẫn hiện, vì đó là lựa chọn của BO.
3. `review_assign._unassigned_ids`: khi view là `policy=all`, lượt giao hàng loạt bỏ dòng chính sách. Chỉ view `policy=elephant_riding`, hoặc `review_ids` chọn rõ, mới giao được dòng voi.
4. Frontend Review Queue: dòng chính sách chưa giao hiện "Business owner decides (policy) · no due date", không hiện "Unassigned". Trong modal giao hàng loạt, ghi rõ "policy reviews are not included".
5. Test:
   - unit: WHERE có `NOT row_is_policy_sql`;
   - integration: dòng voi không được giao và không được đếm vào chuông; bước dọn chỉ gỡ dòng do hệ thống giao và có audit; bulk ở view `all` bỏ dòng voi.
6. Docs:
   - sửa role guide (:42, :51, :66, :249): khoảng 24 dòng giao cho BO; dòng voi chỉ hiện số;
   - bỏ lý do "voi" khỏi đề xuất tắt chuông toàn cục (proposal :54);
   - thêm `docs/implementation-notes/<ISSUE>.md`.

Không thêm setting mới: đây là quy tắc định tuyến theo quyết định đứng sẵn, không phải ngưỡng.

Thời điểm: hạn 12/12, nên từ 13/12 ô late của BO bật. Bước 2 phải lên Dev sớm, hoặc BO/TL giao lại tay với hạn mới. Việc tạo issue Linear: hỏi Nghiệp trước, theo quy tắc.

## MODIFY · S · apps/AA-CIS-App (code + charter + test); root docs (role guide, docs/guides/ceo.

**Nghiệp vụ.** Giữ đúng nghiệp vụ, và làm chặt hơn. Hôm nay Replace/Update ở Dup Review trên một key đã publish sẽ đẩy bản live sang superseded và tắt Master (`superseded_pending`) tới khi có người duyệt publish bản mới. Trong lúc đó tour biến khỏi catalogue của đại lý mà đại lý không được báo (Q2 trong docstring của `supersede`: "invisible to tenants, no notification"). Lỗi này không sinh tiền giả hay giá sai, nhưng một lần tải lại sheet NCC có thể lặng lẽ kéo xuống một tour đang bán cho B2B, và Trang không tự bật lại được (set-active trả 403 cho chị).

Thêm một lỗ nghiệp vụ mà đề xuất chưa nêu. `_cascade` → `_dismiss_reviews` đặt `dismissed` cho mọi dòng Review Queue `pending` của các bản không còn active. Dòng bị dismiss có cả dòng policy review elephant-riding của một Master đang `policy_hold` (AA-1049, chỉ BO quyết) và dòng "held for approval" của chính Trang. Vậy Replace hiện là đường vòng qua luật "chỉ BO quyết hold voi" và qua `refuse_closing_held`. Tour bị policy hold vẫn có dòng Master nên `key_was_published` = true, và guard đề xuất chặn được đúng trường hợp này.

Các luật khác không bị ảnh hưởng:
- FIT middle layer (ADR 0024) và maker-checker giá: Replace không đụng giá Booking, và trường giá vẫn chỉ đọc với Trang theo `may_edit_price`.
- Publish hai người: Replace không tự publish, guard chỉ đưa việc tạm dừng tour về tay người duyệt.

Đường đúng cho Trang vẫn còn:
- Merge tạo fact draft, BO publish.
- Keep both thêm một bản superseded, không đổi gì live; người duyệt set-active sau.
- Create new.

Rủi ro còn lại: SKU (CON-42) vẫn chưa có đường an toàn. Guard không làm việc này tệ hơn, vì Replace vốn là đường sai cho tour đang bán.

**An toàn.** Item này không gỡ bỏ hay nới lỏng control nào. Nó thêm một lần kiểm quyền mà AA-1393 đã cố ý để mở (implementation note AA-1393 viết "Replace / Update of a published key stays hers… open decision for the tech lead"; charter `docs/context/content-role-charter.md:108-111` và `:124-127` ghi là open decision). Như vậy item đóng một quyết định đang mở của TL. Việc này làm được trên Dev và đảo lại được (T3), nhưng phải ghi rõ vào log và trang quyết định tuần, không làm lặng lẽ.

Audit vẫn giữ nguyên. Mỗi supersede ghi `gold_aa_internal.tour_lifecycle_event` kèm actor, và lần bị từ chối là 403 trước khi ghi gì. Lệnh `refuse_live_change` chạy trong transaction, nên dòng staging vẫn ở trạng thái pending và Trang chọn lại được.

Người duyệt (admin, content_lead, custom role có `content.publish`) và máy vẫn làm như cũ. Không đổi route policy (`content.write`), không đổi snapshot.

Phải chặn cả `replace` lẫn alias `update`. Không chặn `keep_both`, `create_new`, `merge`, `bypass` vì các lựa chọn này không đổi gì live.

Nit (có thể làm sau): ngay trên key chưa từng publish, Replace của Trang vẫn dismiss dòng "held for approval" của S1 chạy trước đó. Nếu muốn kín hẳn, gọi thêm kiểm `refuse_closing_held` trên các dòng pending của key đó.

**Thân thiện.** Dễ dùng hơn cho cả Trang và BO:
- Trang không còn làm sập tour đang bán do bấm nhầm. Nhãn "Replace — incoming overwrites existing" (`frontend/app/admin/upload/messages.ts:84`) hiện không cảnh báo gì.
- Luật team "tour đang bán chỉ Merge hoặc Create new" (`docs/guides/ceo.md:102`, role guide dòng 46 và 203) giờ do hệ thống giữ, không cần nhớ.
- BO không phải đi tìm tour biến mất rồi tự bật lại.
- Mặc định của Dup Review vẫn là `bypass` (`page.tsx:775`), nên không đổi luồng quen của Trang.

Chỗ dễ gây khó hiểu, cần sửa kèm:
1. Thông báo mặc định `LIVE_CHANGE_APPROVAL_MESSAGE` ("restores it or changes its live version") không nói Trang nên làm gì tiếp. Cần truyền một `message` riêng: "This tour is on sale: choose Merge (changes go to the business owner) or Keep both / Create a new tour; an administrator or a content lead replaces a published tour." `refusalText` đã hiện `detail.message`, nên không cần sửa frontend để hiện lỗi.
2. Nên có thêm (vẫn nhỏ): GET `/admin/upload-staging/{batch}` trả `matched_published`, và `decisionLabels` bỏ Replace với vai cần duyệt, giống mẫu `matched_hand_made`. Như vậy Trang không gặp 403 sau khi bấm Done. Nếu chưa làm phần này thì 403 kèm thông báo trên vẫn đủ dùng.

Không sinh thêm thông báo mới cho BO. Nhưng Merge và Keep both hiện không báo BO là có việc chờ (role guide dòng 60), nên phần thông báo đó nằm ngoài item này.

**Thay đổi so với đề xuất.** Đổi tên item thành: "Refuse Dup Review Replace/Update on a key that was ever published for a role that sends content for approval (reuse `_publish.refuse_live_change`; approvers keep it)". Bỏ cụm "only master.admin".

Thay đổi code:
1. `uploads.py` `decide_staging`: khi `body.decision in ("replace","update")` và có `matched_tour_id`, gọi `await refuse_live_change(request, matched_tour_id, conn, message=LIVE_REPLACE_APPROVAL_MESSAGE)` trong transaction, trước `_supersede`. Thêm hằng `LIVE_REPLACE_APPROVAL_MESSAGE` trong `_publish.py`, gợi ý Merge / Keep both / Create new.
2. Sửa comment `staff_authz.py:476` và docstring `refuse_live_change` cho khớp.
3. Thêm các case unit test như nêu ở code_facts.
4. Nên làm thêm: staging GET trả `matched_published`; `stagingDecisions.ts` bỏ `replace` với vai cần duyệt.

Sửa tài liệu:
5. Charter `content-role-charter.md:108-111` và `:124-127`: chuyển open decision thành đã quyết, ghi rõ do TL quyết ở S311.
6. Implementation note AA-1393 (hoặc note của issue mới).
7. Role guide dòng 59, 152, 203; `docs/guides/ceo.md:102`: "hệ thống chặn" thay cho "luật team".

Quy trình: ghi quyết định vào log phiên và trang quyết định tuần (đóng một open decision của TL). Tạo issue Linear mới chỉ sau khi Nghiệp duyệt (hỏi trước khi tạo; có thể gộp vào AA-1307 nếu Nghiệp muốn). PR này đụng quyền, nên cần một lane review độc lập trước khi merge.

## MODIFY · M · AA-CIS-App là chính: frontend/app/admin/{review,content-workspace,supply-content

**Nghiệp vụ.** Đúng nghiệp vụ nếu chỉ đổi giao diện: backend vẫn quyết ai được publish (api/services/content_publish_gate.py refusal(), api/routers/admin_pipeline/_publish.py enforce_publish_gate), nên two-person publish, BO duyệt nội dung và maker-checker giá Booking không đổi. Item không đụng Booking hay FIT/ADR 0024. Đại lý, NCC và khách không thấy gì cho tới khi BO publish, vì "Send for review" không được publish gì. Nhưng làm như item đang viết thì sai ở 5 chỗ:
(1) Điều kiện ẩn "custom role" là sai. Role built-in `content` (có review.act, không có content.publish) vẫn publish hợp lệ khi `cis.content.publish_two_person` tắt. Khi G4 bật công tắc, role này nhận `two_person_required`, còn admin/BO là tác giả thì nhận `same_person`. Ẩn theo isCustomRole ở client sẽ chặn nhầm một đường hợp lệ hôm nay, và sai lại ngay sau G4.
(2) Review Queue không cần "Send for review": dòng của Trang đã tự giao cho BO lúc 08:00, hạn 3 ngày. Nút gửi ở đây sẽ thành một lời nhắc thừa. Với hold chính sách voi thì nó vi phạm luật "BO quyết, không bao giờ nhắc" (review-queue-no-reminders).
(3) Gửi bản nháp mà không ghim phiên bản: Trang sửa sau khi gửi thì BO publish một bản khác bản đã gửi.
(4) Gửi bản chưa qua kiểm (Run checks, photo_rights, outdated) thì BO nhận việc không publish được.
(5) Ở Supply content, `canReview` đang gate cả Publish lẫn Reject. Ẩn theo cờ đó thì Trang mất luôn Reject.

**An toàn.** Không làm yếu kiểm soát nào, miễn là backend giữ nguyên: 403 approval_required / held_for_approval / two_person_required / same_person và các test test_aa1393_*. Không đụng spend cap hay lưu trữ pháp lý. Cần giữ thêm mấy điều:
(a) Cờ hiển thị phải tính ở server bằng đúng gate.refusal(), có cả editors, không viết lại logic ở client. Payload review đã trả `two_person_publish` và `text_sha` (review_days.py:152-153), chỉ cần thêm `publish_refusal`.
(b) Thiếu cờ (API cũ) thì giữ hành vi hiện tại: hiện nút, backend trả 403 kèm message. UI fail-open ở đây vẫn an toàn vì server mới là nơi chặn.
(c) Send và Withdraw ghi audit với actor admin:<id>. Lệnh gửi chỉ cần content.write, không publish, không gọi LLM, không tạo hay gửi preview link.
(d) Không gửi chuông hay e-mail cho từng lần gửi, chỉ hiện số trên Today của BO. Hold chính sách chỉ hiện số.
(e) Nếu lưu trạng thái "đã gửi" bằng bảng mới thì có migration CIS, tức PR rủi ro: cần review độc lập trước khi merge.

**Thân thiện.** Dễ hơn rõ rệt cho Trang: hôm nay Trang thấy Publish/Approve ở ít nhất 7 chỗ rồi bấm vào là 403. Đổi nút thành dòng trạng thái kiểu "Saved. Waiting for <BO>, due <date>" hoặc "Business owner decides (policy hold)", và tách bạch "đang soạn" với "đã gửi duyệt". Có 3 điểm dễ gây rối:
(1) Sửa sau khi gửi phải hiện rõ "changed since sent, send again".
(2) Today của Trang vẫn có ô review_assigned_to_me ở band "approve" (review.act), và các ô supply_drafts / aa_content_drafts báo LATE dù Trang không tự đóng được. Phải chuyển hoặc đổi nhãn những ô này cho role cần duyệt, nếu không lại nhiễu.
(3) Phía BO: kích hoạt theo "khi save" (item wave-1 "Notify BO on Today when a custom role saves a draft") gây nhiễu vì bản đang soạn cũng được báo. Kích hoạt theo lệnh "Send" sạch hơn. Hai item nên gộp làm một.

**Thay đổi so với đề xuất.** Đổi item thành: "Replace refused publish actions with the approver status and an explicit Send for review on drafts" (EN). Gộp với item wave-1 "Notify the business owner on Today when a custom role saves a draft" để còn 1 issue Linear. Việc tạo issue vẫn chờ Nghiệp duyệt (có thể đưa vào trang quyết định hôm nay). Các thay đổi:
1. Server: thêm `publish_refusal` (null | approval_required | two_person_required | same_person) vào payload review workspace, draft tour, fact draft, supply detail và tour versions, tính bằng gate.refusal + editors. Thêm cờ phiên `content_publish_mode` cho các trang danh sách.
2. Client: ẩn Publish/Approve/Promote/Make current/Unpublish khi refusal không null. Giữ Save, Reject, Run checks. Ẩn Dismiss trên dòng held. Sửa master-content canPromote và gate TourDetailPanelV2 "Make current" theo cùng cờ. Hiện message của gate.MESSAGES ngay tại chỗ.
3. Review Queue: KHÔNG có nút gửi. Hiện "Waiting for <assignee>, due <date>". Hold chính sách hiện "Business owner decides", không hạn, không nhắc.
4. Draft tour tay, draft tour live, fact draft, supply copy, AA content: lệnh "Send for review" (content.write) chỉ bật khi đã qua kiểm, ghim text_sha/revision và ghi audit. Sửa sau khi gửi thì tự rút. Có Withdraw. BO publish khi sha lệch thì phải thấy cảnh báo hoặc diff.
5. Today: thêm ô "Sent for your approval" ở band approve cho người có content.publish, chỉ đếm. Với role cần duyệt, chuyển review_assigned_to_me và các ô supply / AA content sang nhãn "waiting for approver" thay vì LATE.
6. Test: so khớp cờ với gate.refusal ở cả 4 trường hợp, kể cả `content` built-in khi công tắc tắt/bật. Giữ nguyên các test 403 backend. Chạy UI verify dưới View-as Content writer.
7. Sửa docs/guides/roles-who-does-what.md (+ .vi.md) và role guide §2/§8 (Trang không phải báo BO ngoài hệ thống nữa).

## MODIFY · M · AA-Booking (tile watch, audit marker, filter audit-log, migration partial index,

**Nghiệp vụ.** Việc này chỉ thêm chỗ hiển thị, không đổi quy tắc nào. Luồng FIT (ADR 0024), hai người publish nội dung, maker-checker giá và các quyết định của BO giữ nguyên. Đại lý, NCC và khách không thấy gì khác: Today chỉ có trên trang staff, và mục này chỉ hiện số đếm, không hiện tiền.

Có bốn điểm sai nghiệp vụ nếu làm đúng như chữ trong đề xuất:

(1) Đặt dòng "Đã quyết thay bạn" vào `owner_today/decide.py` là sai chỗ. Băng đó tên là "Only you decide", nghĩa là việc đang chờ chính BO quyết. Một việc hệ thống đã quyết mà nằm trong băng này thì BO dễ hiểu nhầm là việc đã được duyệt, hoặc ngược lại là việc mình còn phải duyệt. TL là người kiểm thay BO nhưng không thấy trang này, trừ khi dùng preview.

(2) "Số ngoại lệ" tách riêng thì chính là con số thứ hai. ADR 0025 d1 cấm điều này ("same tiles, same WHERE… no second count"). Ngoại lệ đã chính là các queue trên Today rồi.

(3) Hold chính sách voi: tile `review_assigned_to_me` của CIS không lọc policy hold và lấy hạn theo hạn của người duyệt (`own_due=True`). Các dòng giữ đã được giao cho BO với hạn 12/12, nên từ 13/12 chúng sẽ hiện ở băng LATE màu đỏ trên Today của BO. Nếu cộng các băng lại thành "số ngoại lệ", khoảng 69 hold voi sẽ bị tính là ngoại lệ trễ. Như vậy là nhắc BO, trái với quy tắc review-queue-no-reminders.

(4) "Quyết định tự động" phải là một danh sách đóng. Booking có nhiều actor `system:*` không phải là quyết định: tenant_pull, view-as kết thúc, legacy_cases, hold_expired, tính lại giá `system:bk_price_recompute`. Nếu đếm hết, BO sẽ nghĩ giá được duyệt tự động, trong khi tính lại giá không phải là duyệt.

Quyết định tự động thật hôm nay trong Booking mới có một loại: `b2b_line.accepted` bởi `system:supplier_confirmation`, khi NCC xác nhận đủ (ADR 0024 d7e, DMC tắt được). Hiện số này cho BO và TL là tốt cho luồng FIT, vì họ kiểm mẫu được dòng đã báo `line.confirmed` cho đại lý.

**An toàn.** Việc này chỉ đọc, không gỡ kiểm soát nào. Hai người cho tiền, audit, quyền theo capability, trần chi và thời hạn lưu giữ pháp lý đều giữ nguyên. Có bốn chỗ phải giữ đúng:

(a) Các loại tiền hai người (payout, đổi ngân hàng NCC, khoản đại lý trả, billing entity, giảm phí hủy) không bao giờ được tự quyết. Vì vậy chúng không được xuất hiện trong tile này. Phải giữ DB CHECK "system không là người duyệt" theo nguyên tắc 2 của đề xuất. Tile không được trở thành lối tắt duyệt: không có nút approve hay undo trên Today (ADR 0025 d3: chỉ duyệt trong drawer). Đảo lại thì làm ở trang record và ghi một dòng audit mới.

(b) Count phải áp `hidden_families` của người đọc (AA-1393, `audit.list_logs`). Nếu không, số đếm khác danh sách và làm lộ là có các dòng thuộc nhóm bị ẩn, ví dụ supplier_bank_account.

(c) Phía CIS, audit `review.decided` ghi theo kiểu best-effort (lỗi thì chỉ log, không raise; xem `services/quality/review_assignment.py` `record_decision`) và chỉ ghi quyết định của người. Không được đếm "đã quyết thay" từ nguồn có thể thiếu dòng. Quyết định tự động phải ghi audit trong cùng transaction.

(d) Ai thấy: theo capability `audit.read`, tức BO và TL, giống tile `owner_self_approvals` (AA-1158: "the oversight never rests with the person it lists"). Không làm riêng cho người có marker BO.

**Thân thiện.** Làm đúng thì dễ hơn cho BO: mỗi sáng một dòng "Đã quyết theo quy tắc từ <ngày> (N)", mở ra danh sách audit đúng N dòng. Tin số thì mới bỏ được việc duyệt từng món.

Có năm chỗ dễ gây rối hoặc ồn cần tránh:

1. Dòng "0 đã quyết thay" là ồn. Count = 0 thì ẩn, như các tile watch khác.
2. "Hôm qua" bỏ sót cuối tuần: thứ Hai sẽ không thấy quyết định của thứ Bảy và Chủ nhật. Cửa sổ phải là setting (ví dụ số ngày, mặc định 1, thứ Hai gộp cả cuối tuần), tính theo ngày ICT. Tile `owner_self_approvals` đang tính theo tháng UTC; tile mới không được chép cách đó.
3. Trang (bk-092) không có `audit.read`. Link sang `/audit-log` sẽ báo 403, gây rối. Vì vậy không hiện tile này cho Trang. Desk của Trang đã ghi nhãn "Accepted on the supplier's yes" trên dòng.
4. Lỗi BK-02 (tile hiện 0, mở ra 9) phải sửa trước. Nếu không, mọi số mới trên Today đều mất lòng tin.
5. Tile phải là watch: không tính vào badge, không bao giờ "late", không gửi chuông.

**Thay đổi so với đề xuất.** Đổi tên: "Show rule-decided counts as a watch tile on Booking Today (CIS with its first auto rule)". Thay đổi cụ thể:

(1) Bỏ phần "số ngoại lệ" riêng. Tổng các band hiện có đã là số ngoại lệ (ADR 0025 d1). Kèm theo, phải bảo đảm hold chính sách không bao giờ thành ngoại lệ hay LATE: thêm `NOT row_is_policy` vào `_review_assigned` của CIS (hoặc gỡ assignee và hạn của các dòng held đã giao). Gộp việc này vào item đợt 1 "Exclude policy-only holds from review auto-assign and reminders" và làm trước 13/12.

(2) Booking: không sửa `decide.py`. Thêm một tile watch `rule_decisions` ngay cạnh `owner_self_approvals` trong `my_work.py`: capability `audit.read`, `counts_toward_total=false`, không bao giờ late, count = 0 thì ẩn.
- Count đọc các dòng audit có marker `after.auto_rule = <rule code>`. Marker chỉ được ghi bởi một danh sách đóng các action quyết định, hôm nay chỉ có `b2b_line.accepted` của `auto_accept.py`; sau này thêm stop-sale auto-approve và các quy tắc khác. Không đếm actor housekeeping và không đếm recompute.
- Count dùng cùng WHERE với filter mới `/audit-log?auto_decided=true&from=<ngày ICT>` và áp `hidden_families` của người đọc.
- Thêm partial index giống bk-064, migration riêng theo MIG-4.
- Cửa sổ thời gian là một khóa Pricing › Policy, không viết cứng "hôm qua", tính theo ngày ICT.
- Nhãn: "Decided by rules since <date>", trang audit chia theo quy tắc. Không hiện số tiền, không có nút approve hay undo.
- Thêm key vào bản mirror `frontend/lib/myWork.ts`, kèm test parity.

(3) Hiện cho BO và TL qua `audit.read`, không hiện cho vai desk.

(4) Phía CIS: không làm trong item này. Tile watch CIS cùng dạng sẽ đi chung PR với quy tắc tự động đầu tiên của CIS. Quy tắc đó phải ghi audit trong cùng transaction kèm marker, không dựa vào audit best-effort `review.decided`.

(5) Phụ thuộc: sửa BK-02 xong trước. Không đưa tile này vào peers hay workqueue registry ở v1, chỉ trong cùng app.

## MODIFY · M · AA-CIS-App (api/routers/admin_my_work.py, api/services/open_items.py, api/router

**Nghiệp vụ.** Mục này giữ đúng nghiệp vụ, với điều kiện chỉ HIỆN việc chứ không đổi ai được publish. Cổng publish không đụng tới: custom role không có `content.publish` vẫn nhận 403 `approval_required` (`api/services/content_publish_gate.py` `needs_approval`/`refusal`). BO (hoặc TL dự phòng) vẫn duyệt nội dung tour, cổng two-person vẫn như cũ. Fact draft vẫn qua stale check và required list (`services/content_workspace/facts_draft.py`). Trang không sửa được giá trong fact draft (`may_edit_price` cần `reference_price.write`). Mục này không đụng tiền, maker-checker giá Booking hay ADR 0024: chỉ là CIS, không có giá bán, không có Booking/CRM.

Đại lý, NCC và khách được lợi. Hôm nay fact draft (Upload Merge, Content workspace) chỉ có Trang và BO biết khi nhắn ngoài hệ thống. Trong lúc chờ, đại lý vẫn nhận facts cũ qua source fan-out (chỉ chạy sau publish, `fact_drafts.py` `_source_fanout_raw`). Draft nằm lâu còn bị stale check từ chối, Trang phải làm lại. Có ô trên Today thì thời gian chờ ngắn hơn.

Có 3 cách làm sai nghiệp vụ, phải chặn:
(a) Hold chính sách voi: draft "Save edits" trên dòng Review Queue (PUT /draft với `base_version_num`, AA-1376) đã nằm trong ô review. Nếu ô mới đếm lại các tour có dòng review pending, kể cả hold `elephant_riding`, thì nó thành lời nhắc BO, trái memory review-queue-no-reminders. Phải loại mọi tour còn dòng `review_queue` pending.
(b) Nháp dở dang: tour tay chưa publish tự lưu theo từng phím gõ, và `create_tour` tạo ngay một wording draft. "Báo khi lưu draft" sẽ đưa nháp chưa xong tới BO.
(c) "Báo cho BO" theo người là trái quy tắc Today "Shown by capability, never by person" (`admin_my_work.py`). Ô phải hiện cho người giữ `content.publish`, tức BO và TL, đúng bảng dự phòng của role guide.

**An toàn.** Mục này không gỡ hay làm yếu kiểm soát nào: không đổi capability, cổng two-person, `human_attest`, required list, audit hay trần chi phí. Phần thêm vào chỉ đọc (một ô đếm và một danh sách), cộng một route "Send for approval" chỉ ghi dấu và audit, không publish.

Cần giữ:
1. Ô duyệt dùng capability `content.publish` (với AA content là `master.admin`), không dùng `content.write`. Như vậy custom role không thấy hàng duyệt.
2. Loại draft do chính người xem viết, giống cách ô settings dùng `_own_refused`. Với switch two-person ON thì đúng như route sẽ từ chối `same_person`.
3. Dấu "đã gửi duyệt" ghi một dòng audit (`tour_version.sent_for_approval` / `raw_tour.facts_draft_sent`) và tự mất khi có lần lưu sau, theo mẫu `text_sha` của `human_attest`. Khi đó BO không duyệt một bản khác với bản Trang đã gửi.
4. Không bell, không e-mail, không đẩy dữ liệu ra ngoài: chỉ đếm khi BO tự mở Today, nên không có điểm lộ dữ liệu mới.
5. Hold chính sách voi chỉ còn ở ô watch sẵn có `review_held_by_policy`: không tính vào tổng, không SLA, không nhắc.

Tạo issue: anh phải duyệt trước khi tạo. Nên gắn vào epic AA-1204 hoặc làm lát trước của AA-1302 (review inbox), không mở issue rời, để giữ quota gói Free.

**Thân thiện.** Lợi cho BO: một ô "Content to publish" ở dải approve trên Today. Ô liệt kê tên các món cũ nhất (open_items.v1, tối đa 5 món) và mở thẳng tới draft. BO không phải đợi tin nhắn ngoài. Ô kéo (pull), không chuông, nên không thêm ồn. Danh sách trống thì ô gộp vào dòng "Nothing waiting".

Lợi cho Trang: nút "Send for approval" rõ ràng, thay cho câu hiện nay "Save your draft; it stays ready for them" mà không ai được báo. Thêm một dòng watch "Sent for approval (N)" cho chính Trang, không tính vào tổng, để Trang biết việc đã giao.

Đang có chỗ gây rối: các ô `supply_drafts`, `supply_no_description`, `aa_content_drafts` dùng capability `content.write` và dải `work`. Vì vậy Trang thấy 19 supply + 1 AA content LATE mà không tự đóng được (role guide :31). Nên chia theo người xem: ai publish được thì thấy ở dải approve; custom role không có quyền publish thì thấy ở watch, không tính vào tổng, không late. (Riêng `supply_no_description` là việc viết của Trang, giữ ở dải work.)

Nếu làm đúng đề xuất gốc "báo mỗi lần lưu draft" thì sẽ ồn và rối: autosave của tour tay, nháp dở dang, và cùng một draft hiện hai lần (ô review và ô mới).

**Thay đổi so với đề xuất.** Đổi tên và phạm vi thành "Show content waiting to publish on Today, with a Send for approval step". Cụ thể:

1. Ô mới `content_to_publish`, dải approve, capability `content.publish`, hiện theo capability (BO và TL). Không giới hạn theo role của người viết: đếm mọi draft người xem không tự viết. Đếm:
   (a) wording draft origin human có dấu `sent_for_approval` còn khớp `text_sha`;
   (b) mọi fact draft mở, cả sheet lẫn workspace.
   Loại tour còn dòng `review_queue` pending (gồm hold voi, không đếm trùng). Thêm một danh sách chỉ đọc dùng chung câu WHERE với bộ đếm làm trang đích.
2. Route `POST /admin/tours/{id}/draft/send` (`content.write`). Route này ghi dấu vào `metadata` và một dòng audit, không publish. Lần lưu wording hoặc facts sau đó xóa dấu. Thêm nút "Send for approval" ở Content workspace. Bỏ nút Publish với custom role (gộp với mục "Hide approval-required publish buttons").
3. Chia dải theo người xem cho `supply_drafts` và `aa_content_drafts`: approve với người publish được; watch, không tính tổng, không late với custom role thiếu quyền publish.
4. Dòng watch "Sent for approval" cho người viết.
5. Không bell, không e-mail, không nhắc. Hold voi giữ nguyên ở `review_held_by_policy`.
6. Khóa SLA là follow-up qua migration seed (setting, có min/max). Trước khi có khóa, ô hiện không có hạn.
7. Sửa role guide (dòng hand-off :52, :149, :191): Trang bấm Send for approval, BO xem ô Content to publish.

Test:
- `test_aa1156_my_work` giữ key và capability FE/BE bằng nhau;
- custom role không thấy ô approve;
- draft của chính mình bị loại;
- tour có hold voi không được đếm;
- lưu sau khi gửi thì dấu mất.

Tạo issue chỉ sau khi TL duyệt. Ưu tiên làm lát của AA-1204/AA-1302.

## MODIFY · S · AdventureAsia365-Ecosys/AA-Booking (backend/app/supply/restrictions.py, FE stop-

**Nghiệp vụ.** Đề xuất gốc là "Stop-sale (duyệt sau) → A: tự duyệt với actor system:auto/stop_sale" (automation-over-approval.md:77, wave 1 :125). Việc này không chạm giá, cũng không chạm maker-checker giá, publish nội dung hay hold chính sách voi. Stop-sale chỉ đổi availability: dòng báo giá thành on_request, add-on bị ẩn ở những ngày đó. Giá không đổi (restrictions.py:24, ADR 0005b). FIT middle layer ADR 0024 không bị ảnh hưởng trực tiếp.

Vấn đề nghiệp vụ là đề xuất nhầm hướng: duyệt không làm stop-sale có hiệu lực, vì stop-sale đã có hiệu lực ngay khi nhập (pending). Chuyển pending → approved chỉ có 2 tác dụng:
(a) Bỏ lần xem duy nhất của người thứ hai, tức lần kiểm xem NCC có thật sự đóng ngày không. Ý của thiết kế T13 (advisory-r3-t13-roles.md §2.4, mục 5) là "đóng ngay, người thứ hai xem lại sau".
(b) Khóa cửa sửa sai rẻ. Khi còn pending, người nhập tự rút được, hoặc người kia bấm từ chối. Khi đã approved, guard DB cấm đổi status và cấm đổi lại decided_by/decided_at (060_supply_model.sql guard: "an approved stop-sale ends through an end request", "the approval ... is fixed"). Muốn gỡ thì phải tạo end request, rồi một người KHÁC duyệt gỡ.

Ví dụ thật: TL nhập stop-sale sai loại phòng hoặc sai năm (khoảng ngày tối đa 2 năm, CHECK ≤731 ngày) và hệ thống tự duyệt ngay. Đại lý thấy on_request và mất xác nhận tức thì. Add-on của những ngày đó biến khỏi catalogue CRM. Desk phải hỏi NCC cho từng yêu cầu. Muốn sửa thì BO phải duyệt gỡ. Kết quả là số lần duyệt tăng chứ không giảm.

Lỗi ngược chiều (đóng nhầm một NCC để lái khách sang NCC khác) mất luôn lần xem thứ hai, chỉ còn dòng audit stop_sale_set. Khoản tiết kiệm được chỉ khoảng 1 phút cho mỗi stop-sale. Stop-sale hiếm và dữ liệu Booking hiện là dữ liệu giả, nên lợi ích gần như bằng 0.

**An toàn.** Nếu làm đúng như đề xuất thì ba kiểm soát bị yếu đi:
1. Kiểm soát 2 người của việc bật stop-sale thành 1 người cộng audit.
2. Trái nguyên tắc 2 của chính đề xuất ("mọi quyết định tự động phải đảo lại được"). Guard trigger cấm approved → status khác, nên không có nút đảo lại. Muốn có thì cần migration nới guard, mà nới guard lại làm yếu luật "approval is fixed".
3. Mất đường rút nhanh của người nhập.

Không dính tiền, giới hạn chi hay lưu giữ pháp lý: audit_logs vẫn chỉ ghi thêm, và stop_sale.approve vẫn là quyền dành riêng, không cấp cho custom role (062:90). Về kỹ thuật thì làm được mà không cần migration: decided_by là text, CHECK decided_by <> created_by qua được, và đã có mẫu actor system:* (b2b/auto_accept.py:42, allotments.py:62). Vì làm được dễ như vậy nên càng phải nói rõ là không nên.

Bản sửa bên dưới không ghi status nào. Nó giữ nguyên: người nhập tự rút, người thứ hai từ chối hoặc duyệt, gỡ stop-sale vẫn cần 2 người, guard và CHECK giữ nguyên. Không có dòng nào ghi decided_by = system trên bảng supply_restrictions.

**Thân thiện.** Hôm nay tile "stop_sales_to_review" nằm ở băng "decide" của Today/My work (workqueue.py:79). Tile không có hạn hay nhắc (review_queue trả earliest_due None), nên tiếng ồn đã thấp.

Hai chỗ gây khó chịu thật:
(1) WAITING (restrictions.py:227-229) không lọc date_to. Một stop-sale pending mà ngày đã qua vẫn nằm mãi trong "Đang chờ duyệt", dù không còn gì để quyết. Đây là tồn đọng ảo.
(2) Nhãn trang /stop-sales ghi "Waiting for review / Đang chờ duyệt". Người đọc dễ hiểu là ngày vẫn còn mở bán, trong khi stop-sale đã có hiệu lực.

Tự duyệt không sửa được (1) hay (2). Nó còn thêm trạng thái khó hiểu: "đã duyệt" mà không ai duyệt, và muốn gỡ thì phải nhờ người kia.

Bản sửa giúp BO và TL thấy ít việc hơn mà không mất quyền. Trang không bị ảnh hưởng vì không có stop_sale.write (role guide :181). Không có tiếng ồn mới.

**Thay đổi so với đề xuất.** Thay item này bằng: S `Stop-sale review: drop expired rows from the waiting queue and label pending stop-sales as in effect`.
1. restrictions.WAITING: một stop-sale pending chỉ tính là đang chờ khi r.date_to >= ngày hôm nay theo ICT. End request giữ nguyên. Cùng một filter dùng cho list review=waiting|me và tile My work, để tile vẫn khớp list (bất biến AA-1159, test_aa1389_workqueue_parity). Không ghi status, không migration, không động vào guard hay CHECK.
2. FE StopSalesView: đổi "Waiting for review/Đang chờ duyệt" thành "In effect · waiting for a second look / Đang hiệu lực · chờ người thứ hai xem". Đoạn intro nói rõ ngày đã đóng. Có thêm bộ lọc "Past dates (nothing to decide)" cho phần đã quá hạn.
3. Tùy chọn, nếu BO muốn bớt nữa: thêm tham số Pricing › Policy `stop_sale_review_window_days`. Đổi tham số này cần 2 người, giá trị seed lấy từ migration chứ không viết cứng. Quá cửa sổ thì stop-sale pending rời băng decide, chỉ còn là số đếm trong digest hoặc băng watch. Quyết vẫn làm được bất cứ lúc nào. Nếu đổi băng thì phải sửa thêm registry gốc (workqueue.registry.v1.json) và bản copy ở Booking.
4. Ghi rõ: không bao giờ để decided_by = system:* trên stop-sale; item không áp dụng cho season-calendar ranges; gỡ stop-sale giữ 2 người.
5. Test: stop-sale pending quá ngày không vào tile hay list review; pending còn trong khoảng ngày vẫn vào; end request vẫn vào; người nhập vẫn tự rút được.

## MODIFY · S · apps/AA-CIS-App: services/quality/review_assignment.py, review route và nhãn trê

**Nghiệp vụ.** Giữ được luật nghiệp vụ, với điều kiện thu hẹp phạm vi như mục "changes" bên dưới.

Không đụng tới quyền nào:
- Việc đóng dòng không publish gì, không đổi văn bản đang bán và không đổi giá (price text). BO vẫn là người quyết tiền và quyết hold voi.
- Maker-checker giá và FIT middle layer ADR 0024 (chuyển tiếp B2B Booking/CRM) không chạm vào Review Queue S1.

Bốn chỗ bản đề xuất hiện tại có thể làm sai nghiệp vụ:
(1) Dòng HELD (AA-1393) là bản viết lại của Trang chờ BO publish. Dòng này cố ý vào 'pending' kể cả khi tour đang live (_engine.py:_route_approved, _shared.py:_enqueue_review held=True). Nó là dòng "policy none", nên luật như đang viết sẽ để hệ thống tự đóng bài Trang gửi. Bài đó đã tốn tiền LLM mà BO chưa từng thấy. Việc này ngược contract "only an approver closes it" (content_publish_gate.py:15, _publish.py:refuse_closing_held) và phá luồng publish nội dung hai người.
(2) "Có bản live" phải hiểu là master_status='active'. Định nghĩa "live" sẵn có trong _enqueue_review là master_status <> 'trashed', tức tính cả tour inactive/policy_hold. Tour bị hold voi có thể còn một dòng pending không phải policy, vì dòng pending mới supersede cả dòng policy (_shared.py:286-296). Đóng dòng đó thì tour voi nằm ngoài bán mãi mà không còn dòng nào để BO quyết.
(3) Chỉ được đóng dòng có phiên bản CŨ hơn Master đang live. Một dòng mới hơn có thể là bản sửa lỗi dữ kiện; mất nó thì khách đọc mãi văn bản sai.
(4) Không đóng dòng đang có bản nháp người sửa dở (Save edits). Nếu đóng, Trang mất lối Publish from Review Queue.

Phần "tour chưa có bản live → digest tuần" nên bỏ: nó trái memory review-queue-no-reminders (các review cũ chỉ báo số, không nhắc).

Ảnh hưởng tới đại lý: không có, nếu chỉ đóng dòng S1 của tenant master (generated_content_id NOT NULL) và loại dòng T2 của tenant (tenant_tour_version_id). Ảnh hưởng tới NCC: không có.

**An toàn.** Luật này không bỏ kiểm soát nào nếu có các lớp loại trừ. Nó còn bớt một rủi ro đang có: route approve và review publish không chặn bản cũ hơn Master live (v1_pipeline.approve_review chỉ kiểm gate và nguồn còn sống; review_days.py:ReviewPublish publish bản sửa của phiên bản trong dòng). Vì vậy một dòng pending cũ trên tour live có thể bị duyệt nhầm và đè lên bản live mới hơn.

Cần giữ để còn an toàn:
- Two-person: không bao giờ đóng dòng HELD_SUMMARY hoặc dòng policy (row_is_policy_sql).
- Audit: ghi một dòng write_audit_log cho mỗi dòng bị đóng, action `review.expired`, actor `system:auto/review_expire_live`, kèm phiên bản quy tắc, ngưỡng ngày, id phiên bản Master live và tuổi dòng. KHÔNG ghi reason code vào writing-memory và KHÔNG ghi grounding outcome, vì đây không phải phán xét của người và sẽ làm bẩn tín hiệu huấn luyện.
- Đảo lại được: dòng chỉ chuyển trạng thái mềm, không xoá. Không bảng retention nào purge review_queue (services/retention/policy.py). Thêm nút Reopen chỉ cho admin, ghi audit; từ chối khi tour hết live hoặc đã có dòng pending mới hơn.
- Quyền: setting mới chỉ admin đổi được (Platform › Settings). Không dính tiền nên approval=single là đủ. Phải có min/max trong migration theo lint CIS 427.
- Không có trần chi tiêu nào bị đụng, vì luật không gọi LLM.

Lỗi có sẵn từ trước (không do item này gây ra), cần ghi lại: bước 3c của export handler (services/export/handler.py:775-797) dismiss MỌI dòng pending của tour khi tour được publish. Trong đó có cả dòng HELD của Trang, kể cả bản mới hơn. Bước này không có audit và không có reviewer_notes.

**Thân thiện.** Dễ hơn cho BO và Trang:
- Hàng chờ của BO chỉ còn món cần quyết. Dải Late trên Today không còn dòng cũ của tour đã bán.
- Trang không gặp tình huống khó hiểu "duyệt bản cũ của một tour đang bán". Hôm nay Trang phải tự dismiss tay; role guide :66 ghi Trang dismiss được mọi dòng pending không held.

Điểm có thể gây rối và cách tránh:
- Trạng thái 'dismissed' bị ẩn khỏi view "all" (review.py:164-166), nên dòng tự đóng có thể "biến mất" mà không ai hiểu vì sao. Cần nhãn chữ thường "Closed automatically: tour is live" (reviewer_notes, theo mẫu tour_lifecycle._dismiss_reviews) trong view status=dismissed.
- Chỉ hiện MỘT dòng số "Closed automatically yesterday: N" trên Today của TL (admin). Không bell, không danh sách, không gửi cho BO.
- Chạy trong job review_assignment_tick, TRƯỚC bước auto-assign và reminder digest, để BO không bị giao rồi nhắc một dòng sắp đóng.
- Không thêm lời nhắc mới nào.

Mốc 12/12: các dòng đang giao cho BO hết hạn ngày mai. Item này không kịp; phần không cần code (reminders_enabled=false) mới xử lý được tiếng ồn đó.

**Thay đổi so với đề xuất.** Giữ ý tưởng nhưng sửa như sau:

1. Dùng 'dismissed' đang có (đúng ngữ nghĩa AA-626/AA-653), KHÔNG thêm enum `expired_kept_live`. Ghi reviewed_by='system:auto/review_expire_live', reviewer_notes='Closed automatically: tour live since <date>; this older version was never published'.

2. Một dòng chỉ được đóng khi đạt TẤT CẢ các điều kiện sau:
- tenant master và generated_content_id NOT NULL (không đụng dòng T2 của tenant);
- review_status='pending' và nguồn còn sống;
- NOT row_is_policy_sql;
- failure_summary không chứa HELD_SUMMARY;
- published_tours.master_status='active' AND master_status_reason IS NULL;
- version_num của dòng < version_num của Master live;
- không có bản nháp người sửa mở dựa trên phiên bản đó;
- tuổi tính từ max(rq.created_at, lúc Master hiện tại live) ≥ ngưỡng.

3. Setting `cis.content.review.expire_live_days`: int, min 0, max 90, 0 = tắt, mặc định 0. Seed trong migration CIS có guide en/vi. Lần đầu chạy dry-run: kết quả job ghi số dòng "sẽ đóng"; TL xem rồi mới đặt giá trị.

4. Chạy trong review_assignment_tick, trước auto-assign và reminders, tối đa MAX_BULK dòng mỗi lượt.

5. Audit `review.expired` cho mỗi dòng (actor, rule@v1, ngưỡng, id Master live, tuổi). Không ghi writing-memory reason, không ghi grounding outcome.

6. Thêm Reopen chỉ cho admin, kèm audit `review.reopened`. Từ chối khi tour hết active hoặc đã có dòng pending mới hơn.

7. Trên UI: nhãn "Closed automatically: tour is live" trong view status=dismissed. Today của TL có một dòng số; BO không nhận gì, không bell.

8. Bỏ nửa sau "tour chưa có bản live → digest tuần" (trái review-queue-no-reminders); các dòng đó ở yên trên hàng chờ, chỉ báo số.

9. Trước khi tạo issue:
- đếm read-only số dòng đủ điều kiện (qua GET /admin/review-queue?policy=none + join published_tours, hoặc script đọc DB Migrate). Nếu gần 0 thì hạ ưu tiên xuống "lưới an toàn" và sửa câu "24 dòng" trong đề xuất;
- hỏi Nghiệp trước khi tạo issue Linear.

10. Ghi riêng lỗi có sẵn (pre-existing): bước 3c của export dismiss dòng HELD mà không audit. Đây là issue riêng, không gộp vào item này.

Đường đi: migration seed setting → copy sang AA-CIS-Infra → apply → PR code. PR có migration nên cần review độc lập.

## MODIFY · M · apps/AA-CIS-App (code, tests and the CIS settings migration; the migration's byt

**Nghiệp vụ.** The item does not touch B2B prices, contracts or the FIT middle layer. ADR 0024 (docs/adr/0024-contract-driven-b2b-policies.md) is not affected. Booking prices are separate, and CIS reference prices are never auto-confirmed (services/reference_price/store.py). The problem is content.

1. It reverses the AA-1393 decision (S308), "the business owner approves tour content". The proposal itself lists this as Friday decision item 3 (§6.3), yet it also schedules the item in wave 1 with the default "drop now". That conflicts with its own §2.4 (content rules go shadow first and turn on only after 30 labelled items) and with its wave-3 item "AI-panel baseline audit of 30 auto-published A1 tours (do before turning C1 on)". C1 is this item.

2. What can go wrong for an agency or a traveller:
- (a) A new tour from a wrong or badly typed supplier sheet becomes a live Master with no second person. It reaches the marketplace and A3 atoms. Agencies then spend their AI allowance on T2 rewrites of it, and a traveller can see wrong itinerary facts on an agency site.
- (b) An S1 rerun on a live tour replaces text the business owner approved. The agency T2 versions built on it drift. The source_changed marks are admin-only, so agencies get no noise but also no warning.
- (c) The two real one-person paths are in safety, point 1.

3. Supplier: no direct effect.

4. Elephant holds stay with the business owner only if the implementation reuses the existing auto-publish path (see safety, point 3).

**An toàn.** As written, it weakens four controls.

1. Two-person rule on hand-made tours. services/content_workspace/store.py export_guard refuses an automatic exit only while cis.content.publish_two_person is ON. That switch is OFF on Dev until G4. So the writer could type a hand-made tour's facts, run S1, and it auto-publishes with nobody else looking. Today the AA-1393 hold is the only thing stopping this. Fix: custom-role runs on hand-made tours stay held whatever the switch.

2. Dup Review Replace/Update is still open to custom roles (role guide :59, uploads.py). The writer can replace a live tour's source facts, run S1, and the tour goes live: one person, end to end. Fix: the wave-1 item "Refuse Dup Review replace or update on live tours for custom roles" is a hard prerequisite. Also hold any run whose raw source changed by a person since the last human-approved publish.

3. Elephant policy. The proposal's condition is "publish when approve_gate.blockers is empty". But services/quality/approve_gate.py exempts policy-only elephant holds (is_policy_keep), because it assumes a human approve. Separately, services/tour_lifecycle/policy.py human_approved counts ANY review_queue row with review_status='approved' and does not check reviewed_by. So an implementation that "auto-approves the held review row as system" would put elephant tours live without the business owner. Fix:
- Do not use approve_gate.blockers as the condition.
- Route the approved version to the existing _auto_publish (process_export contract_exit='auto_publish'), which keeps the elephant, human-lock, dead-source and hand-made guards.
- Never write 'approved' on a review row with a system actor, and make human_approved ignore reviewed_by 'system:%'.

4. Audit. An auto-publish records only published_tours.approved_by='pipeline', the job's created_by admin:<id>, and the report-mode final_contract. There is no single row that links the run's starter, the rule, the rule version and the gate snapshot. Fix: one append-only acp_shared.audit_log row per decision, with actor system:auto/s1_custom_role and started_by. The decision is undone by promoting the previous version. Once the review row no longer exists, this row is the approval record that retention relies on.

Spend cap: this adds a control, which is good. Today custom-role S1 runs have no technical cap (role guide :205).
- The cap must cover run-tour, run-tour-async, s1-batch/submit, Regenerate (run-tour-async with review_id) and s1/seo-prefetch (DataForSEO spend). Otherwise it is bypassed.
- Count per actor per day from shared.llm_call_log, and fail closed.
- Put hard ceilings in the migration, well under the business owner's "large paid run, about 50 tours" rule (docs/guides/ceo.md).
- The cap keys and the new auto-publish switch must be maker_checker, like CIS 458. A single admin edit must not be able to remove an approval or raise a money limit.

**Thân thiện.** What gets better for the staff member and the business owner:
- Her tours reach sale without waiting. This matters because the business owner has decided 0 held tours so far (role guide :66), so held rows would sit unseen.
- The business owner's queue gets no row for clean runs.
- The real saving is small. The writer runs S1 at most 3 tours, on the tech lead's request, and has never run it live under this role (role guide :62). The 5–20 minutes a week the proposal claims is a guess. The gain is faster time to sale, not minutes.

Confusing states to fix:
- HELD_SUMMARY ("The staff role that started it sends tour content for approval") becomes wrong in shadow/on mode. It is a data contract: changing it needs a data fix of pending rows.
- The S1 page needs one plain result per tour: "Published automatically, all checks passed" / "Held: <check> failed" / "Held: hand-made tour, an approver publishes it" / "Not started: today's AI limit reached, resets <time>". It should also show the cap left before submit.

Noise:
- None, as long as the business owner only sees a "decided for you" count on Today plus the weekly post-publish sample, and there is no bell.
- In shadow mode, give the business owner one batch-approve of the "would have published" rows (type C, one click), not one-by-one reviews.

**Thay đổi so với đề xuất.** Split the item into two proposed issues. Their names are proposals only: creating issues waits for the tech lead's approval.

1. "Daily AI spend cap for S1, Regenerate and SEO prefetch started by custom roles". Wave 1, on right away.
- A per-actor daily USD limit and tour count, checked before enqueue on all five routes. Fail closed with 402/409 and a plain message.
- The keys are maker_checker and have hard ceilings in the migration.

2. "S1 custom-role auto-publish switch (off|shadow|on)". Wave 1 ships it in SHADOW only.
- Shadow: runs are held as today, and each held row is marked "would have published", so the business owner can approve them in one batch click.
- 'on' needs all of: Friday decision item 3 signed by the business owner; the 30-tour baseline audit; and the Dup Review Replace/Update refusal shipped.

Rules when on:
- (a) Route to the existing _auto_publish. Never use approve_gate.blockers, and never approve a review row as system. Harden policy.human_approved to ignore reviewed_by 'system:%'.
- (b) Sheet tours only. Hand-made tours stay held whatever cis.content.publish_two_person says.
- (c) Hold when the raw source was changed by a person (replace, update, set-active) since the last human-approved publish.
- (d) A per-actor daily auto-publish count; above it, the run is held.
- (e) One append-only audit_log row per decision (actor system:auto/s1_custom_role, started_by, rule version, gate snapshot). It shows in a Today "decided for you" count and in the post-publish sample. Undo is a promote of the previous version.
- (f) Separate result messages per outcome. Change HELD_SUMMARY only with a data fix.
- (g) Update the role guide row for S1, and the proposal's §3 row and §5 wording.
