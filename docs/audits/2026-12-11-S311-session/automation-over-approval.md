# Tự động thay cho duyệt tay: đề xuất cho từng điểm chạm (S311, chỉ đọc)

Nguồn chính: `/home/nghiep/projects/AA-Ecosys/.tmp-session/wt/s311-root/docs/audits/2026-12-11-S311-session/trang-role-guide.md` và code. Đề xuất đã kiểm lại trong code, đã áp dụng góp ý của 3 bản phản biện. Tôi không ghi file, không gọi AWS và không đưa dữ liệu cá nhân vào đây.

> **Đính chính (S312, 12/12/2026) — Review Queue, dòng chính sách cưỡi voi và 24 dòng thường:**
> - Dòng chính sách cưỡi voi **không còn là việc chỉ BO quyết.** Theo quyết định của TL ở S311, người viết nội dung
>   sửa vài chữ ở đoạn detector bắt cho hợp chính sách, rồi dòng đi duyệt/publish như mọi nội dung (người có quyền
>   publish duyệt). Chạy live từ tick 12/12 01:04 UTC: cả 45 dòng chính sách đang chờ đã chuyển sang ghế người viết
>   (hạn 15/12, 45 dòng audit `review.assigned` lý do `policy_reword`). BO không bị nhắc và không có dòng trễ vì
>   chúng; ô WATCH `review_held_by_policy` chỉ hiện số (45). Approve thường trên dòng voi đã sửa bị từ chối
>   (409 `reworded_copy_waiting`) tới khi bản sửa được publish; người viết không thấy nút Approve.
> - **24 dòng thường ("policy none") không phải bản cũ của tour đã live:** lượt đếm thử của job đóng dòng cũ
>   (setting `cis.content.review.expire_live_days`, mặc định 0 = chỉ đếm) ngày 12/12 ra `would_close = 0`. Job đó chỉ
>   là lưới an toàn. 24 dòng vẫn đứng tên BO; TL dời hạn của chúng từ 12/12 sang 31/12 23:59 ICT (một dòng audit,
>   lý do `due_moved`). Digest nhắc 12/12 đếm 24 dòng, không đếm dòng chính sách.
> - Các dòng bên dưới đã sửa theo đính chính này; số 69/70 là số của ngày 11/12 (45 dòng chính sách + 24 dòng thường).

## 1. Tóm tắt

1. Nguyên tắc: hệ thống tự quyết theo quy tắc. Người chỉ xem ngoại lệ. Duyệt quy tắc (ngưỡng) thay cho duyệt từng món.
2. Số phút tiết kiệm bám vào pilot (mục tiêu 31/12). Dữ liệu Booking hiện đều là dữ liệu giả (S307 37/37, S308 35/35), nên mọi con số dưới đây là ước, chưa đo:
   - Staff: khoảng 30–60 phút/ngày sau pilot. Phần lớn nhờ link trả lời của NCC, mang sẵn mã và giá net, nhắc NCC tự động và xác nhận lại T-7.
   - BO: hôm nay gần như không mất phút nào cho duyệt nội dung (0 tour giữ được quyết, role guide :66). Lợi ích là tour được mở bán nhanh hơn. Riêng việc tắt nhắc chuông tránh được khoảng 10–20 phút/ngày bị làm phiền, tính từ 13/12.
   - TL: khoảng 5–15 phút/ngày, chỉ tính những món TL là người tạo. BO đang tự duyệt được món của mình vì `owner_self_approval_allowed` đang ON trên Dev.
3. Tồn đọng một lần: 836 giá tay. Duyệt theo danh sách giúp tiết kiệm khoảng 14 giờ, chỉ tính những dòng TL hoặc desk nhập. Con số "80 giờ" cho 4.858 thẻ địa điểm là ảo: thẻ đã được dùng thật và chưa ai làm hàng đợi đó.
4. Vẫn phải 2 người:
   - đổi tài khoản ngân hàng NCC;
   - trả tiền NCC và trả sớm;
   - duyệt khoản tiền đại lý trả;
   - đổi nội dung ngân hàng của pháp nhân xuất hóa đơn;
   - giảm hoặc miễn phí hủy;
   - đổi pricing rule và Policy, kể cả mọi ngưỡng tự động;
   - điều khoản với đối tác mới.
5. Việc cần làm trước: tới tenant trả tiền đầu tiên, phải tắt self-approval của BO cho các loại tiền. Nếu không, những món trên thực tế chỉ còn 1 người.

## 2. Nguyên tắc thiết kế

1. **Ngưỡng là setting admin, không viết cứng trong code.**
   - CIS: khóa ở Platform › Settings, migration seed sẵn giá trị min/max, lint CIS 427 kiểm.
   - Booking: dùng Pricing › Policy (vốn đã 2 người). Ưu tiên dùng lại khóa sẵn có: `diff_highlight_pct`, `recompute_auto_publish_pct` (đã seed nhưng chưa code nào đọc, `pricing/policy_params.py:258`), `rate_sheet_jump_warn_pct`, `b2b_fixed_departures_offered`.
   - Setting CIS chỉ cần 1 admin là đổi được (`api/routers/admin_settings.py`). Vì vậy khóa nào dính tiền (giới hạn chi, `allow_price_text`) phải có trần cứng ngay trong migration, và mỗi lần đổi phải hiện trong digest của BO.
2. **Mọi quyết định tự động đều có audit và đảo lại được.**
   - Ghi với actor `system:auto/<rule>`, kèm mã quy tắc, phiên bản, tín hiệu đã đọc và ngưỡng lúc quyết.
   - Dùng lại audit sẵn có: Booking theo mẫu `owner_self_approved`, CIS dùng dòng `review.decided`. Chỉ làm bảng mới ở nơi có quy tắc đầu tiên (nội dung CIS).
   - Log chỉ được ghi thêm, không xóa. Đảo lại thì ghi một dòng mới.
   - Dòng gắn với hóa đơn hoặc bill giữ theo thời hạn của Luật Kế toán. Sổ pháp lý (legal register) quyết số năm.
   - Thêm DB CHECK: `system` không được là người duyệt ở các bảng tiền: payout, agency payment, đổi ngân hàng, billing entity, giảm phí.
3. **Mỗi vai một digest ngoại lệ, mỗi ngày một lần, gửi 08:00 ICT.**
   - Bước 1: thêm dòng "Đã quyết thay bạn hôm qua" và số ngoại lệ vào băng Today sẵn có (Booking `owner_today/decide.py`, băng Late của CIS).
   - Digest qua e-mail và gộp liên app đi sau. Việc này cần endpoint peers của AA-1390 (`/admin/today/peers` đang trả 404).
   - Danh sách trống thì không gửi. Dòng chính sách voi: BO chỉ thấy số, không bị nhắc (từ S312 dòng đó nằm ở người viết nội dung để sửa chữ).
4. **Đo chất lượng bằng lấy mẫu.**
   - Lấy mẫu theo số món mỗi đường, không theo %: tối thiểu `cis.content.sample_min_per_week` (ví dụ 5). Đọc mọi món cho tới khi 30 món liên tiếp sạch.
   - Panel AI dán nhãn, ghi chi phí vào `shared.llm_call_log`. TL chỉ kiểm lại những món panel bất đồng.
   - Một quy tắc nội dung chỉ được bật `on` khi đủ ≥30 món, trong đó lớp "nên giữ" có ≥8 món và quy tắc bỏ sót tối đa 1 (dạng TL-10).
   - Cầu dao nội dung: lỗi tìm thấy trong mẫu (hứa điều nguồn không có, sai dữ kiện, sai thương hiệu) thì quay về `shadow`.
   - Quy tắc tiền của Booking: cầu dao theo tỉ lệ bị đảo lại. Không bao giờ tự bật `on` chỉ nhờ tỉ lệ đồng ý; bật quy tắc tiền là một lần đổi Policy, phải 2 người.
   - `off | shadow | on` chỉ dùng cho quy tắc khối lượng lớn. Quy tắc tất định, rủi ro thấp thì bật `on` luôn, kèm nút đảo lại.
   - Đếm các quyết định nằm sát mép ngưỡng (trong khoảng 10 %) theo người tạo và theo đối tác, hiện trong digest, để chặn gian lận cắt lát.

## 3. Bảng điểm chạm

A = tự động; B = tự động, người chỉ xem ngoại lệ; C = duyệt hàng loạt 1 chạm; D = giữ 2 người.

| Việc | Hôm nay ai làm | Đề xuất | Quy tắc + ngưỡng | Tín hiệu | Tiết kiệm/ngày |
|---|---|---|---|---|---|
| Nhắc chuông Review Queue | Hệ thống giao 24 dòng thường cho BO (S312: TL dời hạn sang 31/12); 45 dòng voi đã sang người viết | A (tuỳ chọn) | Dòng voi không còn là lý do tắt nhắc: từ tick 12/12 01:04 UTC chúng sang người viết (`policy_reword`) và digest không đếm chúng. Có đặt `cis.content.review.reminders_enabled=false` hay không chỉ còn tuỳ 24 dòng thường (đảo lại được) | loại dòng | ít hơn ước ban đầu (chỉ 24 dòng) |
| S1 rewrite do custom role chạy | Bị giữ chờ BO (`content_publish_gate.py:90`) | Trần: bật ngay. Công tắc: shadow tới khi BO chốt | **Cập nhật S312 (AA-1410):** chia hai phần. (1) Trần chi tiêu, **bật ngay**: `cis.content.s1.custom_role_max_tours` (10 tour/ngày, trần 25) và `cis.content.s1.custom_role_daily_usd` (10 USD/ngày, trần 30), kiểm trước khi xếp job hoặc gọi LLM trên cả 5 đường S1, đọc ledger lỗi thì từ chối; tăng trần cần admin thứ hai. (2) Công tắc `cis.content.s1.custom_role_auto_publish` ở **shadow**: lượt chạy vẫn bị giữ như cũ, chỉ ghi một dòng audit "lẽ ra đã publish"; `on` bị khoá tới khi BO ký mục 3, có audit 30 tour và Dup Review chặn Replace/Update. Không dùng `approve_gate.blockers`; khi mở, publish chỉ qua `process_export(auto_publish)` | gate S1, chi phí | 5–20 phút/tuần |
| Review: 24 dòng thường ("policy none") | BO (S312: TL dời hạn sang 31/12) | B (lưới an toàn) | Đã làm ở S312: dòng có version cũ hơn Master đang live, quá `cis.content.review.expire_live_days` ngày (mặc định 0 = chỉ đếm), thì đóng bằng trạng thái sẵn có `dismissed`, ghi chú "Closed automatically: tour is live" (không thêm trạng thái `expired_kept_live`). Lượt đếm 12/12: `would_close = 0`, tức 24 dòng này **không** phải bản cũ của tour đã live; chúng vẫn chờ người duyệt. Tour chưa có bản live: chỉ đếm. Không tự sửa (tránh tốn tiền LLM) | version so với Master live, tuổi dòng | 0 (24 dòng không đóng được tự động) |
| Review: dòng chính sách voi (45) | Người viết nội dung (TL quyết S311, live 12/12, hạn 15/12) | C | Người viết sửa vài chữ ở đoạn detector bắt (mỗi dòng hiện đoạn đó và gợi ý `cis.content.review.policy_reword_hint`), rồi duyệt/publish như mọi nội dung. Approve thường trên dòng đã sửa bị từ chối (409 `reworded_copy_waiting`) tới khi bản sửa được publish. Không thêm câu phúc lợi động vật | marker `row_is_policy_sql` | 0 |
| Fact draft (Upload › Merge) | Trang lưu nháp rồi nhắn BO ngoài hệ thống | B | Tự publish khi: 0 conflict; không đổi price text; số đại lý bị ảnh hưởng ≤ `cis.content.fact_draft.auto_max_agencies`; chạy lại grounding tất định của văn bản live so với facts mới mà không lỗi. Không đạt thì C | merge plan, `impact.py` | chưa đo |
| Dup Review Replace/Update tour live | Trang tắt được tour đang bán | A + chặn | Gắn `_publish.refuse_live_change` đang có vào Replace/Update, chỉ `master.admin` được làm | trạng thái live | rủi ro, không tính phút |
| Tour soạn tay ở Content workspace | BO duyệt | B, có giai đoạn thử | Bộ gate riêng cho văn người viết: `publish_check`, `human_attest`, brand pre-audit, sanitizer (không dùng score hay grounding). 10 tour đầu của người mới: panel đọc sau khi publish. Gặp lỗi thì đếm lại từ đầu | gate tất định | chưa đo |
| Supply copy (19 trễ) | BO duyệt (`writer.py:15`) | C rồi B | Duyệt lô các nháp qua cap tất định: ≤120 từ, bỏ link/phone, `photo_rights`, số trong bài phải có trong facts. Judge chạy shadow tới khi có ≥30 nháp dán nhãn, ≥8 nháp lỗi | facts, cap | ~1 giờ một lần |
| AA content | BO duyệt | C cho visa/sức khỏe/an toàn/nhập cảnh; B cho template và campaign | Phần pháp lý luôn có người xem. Phần còn lại qua brand pre-audit thì tự publish | lexicon theo mục | ~0 (1 món) |
| Thẻ địa điểm (4.858) | Không ai làm; thẻ đã được dùng | A | Bỏ tile 4.858. Mẫu tuần ~10 thẻ, chia theo model tạo thẻ và trọng số số tour dùng thẻ. Thẻ có báo lỗi hoặc claim "unsure" vào ngoại lệ. Nhóm nào >3 lỗi/100 thẻ thì làm lại cả nhóm, có giới hạn chi | mẫu, báo lỗi | 0 (thêm ~10 phút/tuần cho TL) |
| Ảnh bìa (683) | Trang | A hẹp + C | `photo_sync` đã chạy mỗi ngày lúc 04:00. Chỉ tự đặt ảnh bìa khi khớp SKU đúng và `photo_rights` OK. Khớp theo tên vào trang C. Tile có tính ảnh fallback hay không là quyết định của BO | SKU (mới 6/918) | chưa đo (chờ SKU) |
| Hold compliance của tenant | TL | B | Hold quá `cis.compliance.escalate_hours` thì lên digest của TL. Gỡ hold vẫn do người, gắn với sha256 của văn bản | `subject_gate.py` | ~5 phút |
| T2/T3/T9 tenant | Đã giao dưới nhãn `ai_generated` | A (đã có) | Dòng tuần: tỉ lệ theo mã gate và phiên bản writer, kèm n; không so tuần khi n<30. Sửa role guide §5 cho đúng | mã gate | 0 |
| Giá tay (836) | Người tạo nhập rồi admin duyệt; BO tự duyệt được | C rồi B | Trước: duyệt cả danh sách các dòng không bị cờ. Sau: tự duyệt khi thay đổi so với **bản người duyệt gần nhất** ≤ `diff_highlight_pct`, trần trượt giá cộng dồn 90 ngày, biên giảm hẹp hơn biên tăng. Giá lần đầu: so với giá tham chiếu CIS do người khác đặt ≥N ngày trước | `version_diff.py` | ~14 giờ một lần |
| FX | BO/TL | giữ tay | Làm tay hằng tháng là rẻ nhất. Nếu tự động sau này: 2 nguồn độc lập, ghi rõ "chỉ dùng định giá" | — | <10 phút/tháng |
| Mùa và ngày lễ | Admin | B | Mỗi năm tự lăn lịch, không chồng lấn, lệch ±`seasons.auto_roll_shift_days`. Stop-sale range vẫn do người | lịch năm trước | chưa đo |
| Tier đại lý, rate card, assortment | Admin | A cho tính lại; D cho gán tier | Chỉ tính lại khi bảng tier đã duyệt thay đổi. Gán hoặc đổi tier cần `contract_ref` và `schedule_hash` | ADR 0024 d6 | 0 |
| Gia hạn hợp đồng DMC | Admin | B hẹp | Tự publish chỉ khi: chỉ đổi dòng giá; điều khoản giống từng byte bản người publish gần nhất; có tham chiếu tài liệu đã ký; bước nhảy giá dưới ngưỡng, tính cộng dồn. Đổi điều khoản thì D | `rate_checks` | chưa đo |
| Kích hoạt DMC mới, hotel/service | Admin | D một lần cho mỗi DMC; A cho hotel/service | Gộp một lần ký: kích hoạt và hợp đồng đầu | `readiness.py` | chưa đo |
| Bill NCC | Admin | Viết thứ tự, sau đó C | Ngay bây giờ: ghi vào guide "TL nhập → BO duyệt → BO trả". Sau pilot: C một chạm với kiểm tính sẵn: có PDF; không tính trùng giữa các bill; net không do người tạo bill đặt; đúng tiền tệ; không phải bill đầu của NCC. Không để `system` duyệt | khớp booking NCC | 0 tới khi có bill thật |
| Settlement, SaaS | Nháp đã tự tạo | A hẹp | Chỉ tự xuất hóa đơn 0đ/miễn phí. Hóa đơn có thu tiền và e-invoice do người làm (kế toán) | `drafts.py` | ~5 phút/tháng |
| Giá dưới floor ở desk | Admin còn lại | D (sau này B hẹp) | Muốn B cần migration. Không bao giờ dưới net + biên tối thiểu, không có `off_assortment`, không cộng dồn với chiết khấu tier, có trần tháng theo đại lý và theo người tạo | `desk_bookings.py` | chưa đo |
| Departures | — | ẩn | `b2b_fixed_departures_offered` đã off. Chỉ ẩn nav và job | — | 0 |
| Stop-sale (duyệt sau) | Admin thứ 2 | C giữ nguyên, bớt nhiễu | Không tự duyệt: stop-sale đã duyệt thì không rút hay từ chối được nữa, một dòng nhập sai sẽ cần yêu cầu kết thúc + người duyệt thứ hai (thêm duyệt, mất kiểm hai người). Thay vào đó: hàng chờ và tile My work chỉ giữ stop-sale pending còn ngày (`date_to` ≥ hôm nay giờ ICT); dòng hết ngày sang mục "Past dates (nothing to decide)", vẫn quyết được. Nhãn "In effect · waiting for a second look" nói rõ ngày đã đóng bán từ lúc nhập. Không tự ghi trạng thái, không actor `system` | `date_to`, giờ ICT | ~0 (bớt dòng chết trong hàng chờ) |
| Add-on | Admin | B | Publish khi `operability.py` qua | — | chưa đo |
| Trả lời của DMC (#1, #13) | Trang gõ lại từ mail | A qua link (xác nhận / không nhận / giá mới) | Tech lead S311: link thân thiện, không OTP, không ký điều khoản; giá mới theo luật tự chuyển tiếp ADR 0024 (như desk nhập tay); thiếu `price_hold_hours` thì trang hỏi luôn | link ký, một lần | ~8 phút (ước, sau pilot) |
| Nhắc DMC im lặng (#2, #14) | Trang gọi điện | A | Supplier request đã có mail nhắc 12 h/20 h. Mở rộng cho supplier booking và dòng PO | `next_reminder` | ~10 phút (ước) |
| Mang mã + net sang supplier booking (#12) | Trang tra request rồi gõ lại ref khi xác nhận supplier booking | C một chạm | Net đã được mang sang sẵn (tour giá tay lấy net DMC đã xác nhận; báo giá cuối lấy net đã scale). Chỉ còn ref: hộp Confirm của booking `requested` điền sẵn ref của request đã xác nhận (cùng NCC, cùng báo giá hoặc báo giá cuối, khớp part hoặc trip plan, câu trả lời mới nhất) và ghi nguồn; người vẫn bấm Confirm từng booking. Audit ghi `ref_source` + mã request. Booking chưa có net được gắn cờ "nhập net trước PO". Không tự xác nhận (ref của request chỉ là giữ chỗ tạm) | ref, `request_answer` | ~1–2 phút mỗi supplier booking |
| Xác nhận lại T-7 (#15), ack release (#20) | Trang | A qua link | Không trả lời trước T−`reconfirm.exception_days` thì thành ngoại lệ | `reconfirmed_at` | ~14 phút (ước) |
| Phương án thay thế, đêm thêm (#5, #17) | Trang | A | Gửi báo giá tham khảo có hash và hạn. Đặt chỗ thật vẫn qua hold và confirm | `alternatives.py` | ~10 phút (ước) |
| Báo đại lý trước khi hold hết hạn (#6, #7) | Trang | A + ngoại lệ | Báo ở T−`hold.agency_notice_hours`. Desk chỉ thấy khi tới T−`hold.desk_exception_hours` vẫn chưa ai làm | `hold.final_quote` | chưa đo |
| Đặt chỗ hoặc sửa qua mail (#10, #11) | Trang | C | Đẩy đại lý sang tự phục vụ. Mail đã parse thành nháp, người bấm Confirm | — | chưa đo |
| info@ và sales@ | Không ai đọc (guide :106) | Giao người đọc | Đo khối lượng 2–4 tuần pilot rồi mới quyết X3 | — | chưa đo |
| Yêu cầu của chủ thể dữ liệu (#18) | — | D (chỉ phân loại và chuyển) | Chuyển cho đại lý (bên kiểm soát dữ liệu) trong N giờ, N lấy từ sổ pháp lý. Không tự trả lời nội dung | — | 0 |
| Tile BK-02 trên Today | — | đã sửa | Booking #457 (09/12), live 2d42562b: ô đếm và danh sách khớp nhau | — | — |

## 4. Phải giữ người duyệt, vì sao

- **Tiền ra hoặc chuyển hướng tiền** (lừa đảo):
  - đổi ngân hàng NCC (callback, khóa 24 h);
  - payout và trả sớm: ghi từng khoản, mỗi khoản có mã chuyển và chứng từ riêng, không có nút "trả tất cả";
  - duyệt khoản đại lý trả: nếu sau này nhập sao kê, người tải file là maker, khớp mơ hồ thì không tích sẵn;
  - nội dung ngân hàng của billing entity;
  - giảm hoặc miễn phí hủy, dòng âm trong settlement.
  - X3 không bao giờ trích số tài khoản từ mail. Mail nói "tài khoản mới" là ngoại lệ loại lừa đảo.
- **Ngưỡng của chính hệ thống:** pricing rule, Policy và mọi ngưỡng tự động. Một người nới ngưỡng thì mọi quy tắc thành kiểm soát 1 người. Cần chỉ rõ ai là "finance" trong 3 người.
- **Luật và hợp đồng:**
  - DMC mới và hợp đồng đầu (KYC);
  - điều khoản đại lý và lịch hủy có `contract_ref` (ADR 0024 d6, d8);
  - hóa đơn có thu tiền và e-invoice (kế toán; sửa sau khi gửi là hóa đơn điều chỉnh/thay thế);
  - nhận dòng mà NCC chưa "yes";
  - yêu cầu của chủ thể dữ liệu;
  - đưa mail vào LLM, vì đó là chuyển dữ liệu ra nước ngoài (Luật 91/2025 Điều 20, `docs/legal/dpa-annex-4-transfers.md`).
- **Thương hiệu và pháp lý nội dung:** chính sách voi (BO, 08/10; từ S311 là việc sửa chữ của người viết, rồi duyệt như mọi nội dung), mục visa/sức khỏe/nhập cảnh, gỡ hold compliance.
- **Điểm yếu hiện tại:** trên Dev, `owner_self_approval_allowed`, `owner_payout_after_approval_allowed` và `owner_self_approval_partner_prices_allowed` đang ON. Cần checklist cutover cho tenant trả tiền đầu tiên: tắt self-approval cho các loại tiền, rồi rà lại mọi quy tắc A/B. Phải kiểm từng quy tắc xem input của desk có chảy thẳng vào giá hoặc khoản phải trả mà không có admin nào xem không.

## 5. Lộ trình 3 đợt (tên issue đề xuất, chưa tạo)

**Đợt 1: bật cái đã có, thắng nhanh**
- Không cần code:
  - đặt `cis.content.review.reminders_enabled=false`;
  - ghi thứ tự bill "TL nhập → BO duyệt → BO trả" vào guide;
  - giao người đọc info@ và sales@;
  - sửa role guide (§5 T2/T3, thẻ địa điểm đã được dùng, cách đếm ảnh bìa).
- S `Exclude policy-only holds from review auto-assign and reminders`
- S `Refuse Dup Review replace or update on live tours for custom roles`
- S `Notify the business owner on Today when a custom role saves a draft`
- S `Hide approval-required publish buttons for custom roles`
- S `Expire review rows whose tour already has a live version`
- S `Retire the place-card review tile and add a weekly stratified sample`
- S `Auto-publish gate-passing S1 runs by custom roles under a spend cap` (S312, AA-1410: tách hai phần. Trần chi tiêu theo người và ngày: bật ngay. Công tắc tự publish: chỉ shadow, lượt chạy vẫn chờ người duyệt, tới khi BO chốt mục 3 ở §6)
- S `Stop-sale review shows only live dates and says pending stop-sales are already in effect` (thay cho tự duyệt stop-sale sau khi rà độc lập; người thứ hai vẫn xem, chỉ bỏ dòng hết ngày khỏi hàng chờ)
- S `Prefill the supplier's request ref when confirming a supplier booking, and show where the net came from` (net đã mang sang từ trước; đợt này chỉ điền sẵn ref, mức C một chạm)
- S `Approve unflagged price-list rows from the list`
- S–M `Show decided-for-you and exception counts on the Today bands`

**Đợt 2: hộp thư và link NCC**
- M `Supplier answer link: confirm, decline or give a new price from one friendly page`. Tech lead S311: nhẹ nhàng, không làm DMC thấy căng thẳng — không OTP, không ký điều khoản; link riêng mỗi yêu cầu, tự hết hạn (chạy ngầm); giá mới qua link đi theo luật tự chuyển tiếp ADR 0024 như khi desk nhập tay.
- S–M `Supplier reminder mails for supplier bookings and purchase-order lines`
- M `Supplier reconfirmation at T-7 and release acknowledgement by link`
- M `Indicative alternative quote to the CRM when a DMC declines`
- S `Agency notice before a price hold expires`
- M `Escalation ladder with safe default actions and an away flag`. Cờ vắng mặt không bao giờ được rơi về tự duyệt.
- L `Exceptions-only daily digest e-mail per role` (cần AA-1390)
- M `One-click supplier bill approval with pre-computed checks`
- L `Inbound supplier and sales mail parsing for Booking`. Chỉ làm sau khi đo được khối lượng và có quyết định pháp lý. Qua mail chỉ confirm/decline được là A, yêu cầu SPF/DKIM/DMARC và HMAC Reply-To.

**Đợt 3: tự publish nội dung khi đã đo đủ**
- S `AI-panel baseline audit of 30 auto-published A1 tours` (làm trước khi bật C1/C6 `on`)
- M `Post-publish sampling for every content auto-publish path, A1 included`
- M `Human-content gate set and auto-publish for Content workspace tours`
- M `Fact-draft auto-publish with live-text regrounding and a reach cap`
- M `Supply copy deterministic checks, batch approve and a shadow fidelity judge`
- M `Price-list auto-approve within policy bands against the last human-approved version`
- M `Rate-only DMC contract renewal auto-publish`
- S `Auto-set covers on exact SKU match with photo rights`
- M `Apply DMC new nets by link for DMCs with a signed electronic-answer schedule`

## 6. Quyết định cần anh chốt (trang quyết định thứ Sáu 12/12)

1. **Chính sách voi (BO):**
   - (i) giữ như hôm nay;
   - (ii) tự `policy_keep`, không sửa chữ, gắn tag `animal_interaction`;
   - (iii) tự retire.

   Mặc định: (i), chỉ hiện số, không nhắc.

   Đã chốt (TL, S311): không phải quyết định của BO. Người viết nội dung sửa vài chữ cho hợp chính sách, rồi tour đi
   duyệt/publish bình thường; live từ 12/12 (45 dòng).
2. **TL-10:** nhãn do panel AI dán, được TL duyệt các chỗ bất đồng, có tính là "human-labelled" không? Mặc định: có. Không có quyết định này thì không quy tắc nội dung nào lên `on` được.
3. **Bỏ duyệt bắt buộc:** role hold S1 (C1) và "A review is mandatory" của supply copy (`writer.py:15`). Mặc định: bỏ cho C1 ngay ở đợt 1. Supply copy giữ C theo lô tới khi đo đủ. Cả hai đảo lại được.
4. **"Finance" và self-approval:** ai là finance trong 3 người, và ai thay khi BO hoặc TL vắng. Mặc định: BO là finance, TL thay. Ba cờ self-approval của BO tắt cho các loại tiền khi có tenant trả tiền đầu tiên; checklist cutover nằm trong đợt 2.
5. **Điều khoản hợp đồng (counsel, cùng GL-16):** trả lời qua link có giá trị ràng buộc; net mới tự áp trong band; xác nhận lại tự động. Mặc định: tới khi DMC ký schedule có điều khoản này, link chỉ confirm/decline, net mới là C.
6. **Hộp thư info@ và sales@, LLM đọc mail:** mặc định Trang đọc và đếm khối lượng 2–4 tuần pilot. Chưa làm X3 cho tới khi có hồ sơ chuyển dữ liệu (Luật 91/2025 Điều 20), có dòng subprocessor trong DPA Annex 3, và anh chọn tuyến LLM.

Ngưỡng khởi điểm cho P1/P8/P18 chưa đưa vào danh sách quyết định này. Chưa có dữ liệu thật thì chạy shadow, rồi đặt ngưỡng theo dữ liệu pilot qua Pricing › Policy (2 người).

**Nguồn đã kiểm trong code:**
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/services/quality/review_assignment.py`: có `reminders_enabled`, không lọc policy hold (ngày 11/12; từ S312 tick chuyển dòng chính sách sang người viết).
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/services/jobs/photo_sync_job.py`: có `name_fallback`.
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/api/routers/admin_pipeline/_publish.py:76`: `refuse_live_change`.
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/api/services/content_publish_gate.py`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/services/quality/approve_gate.py`
- AA-Booking origin/main: `backend/app/b2b/departures.py:73` (`b2b_fixed_departures_offered`), `backend/app/ops/bill_approvals.py`, `backend/app/catalog/version_diff.py`, `backend/app/owner_today/decide.py`.
- `/home/nghiep/projects/AA-Ecosys/docs/architecture/db-schema-reference.md` (`supply_restrictions_dates_chk`).
- `/home/nghiep/projects/AA-Ecosys/docs/adr/0024-contract-driven-b2b-policies.md`