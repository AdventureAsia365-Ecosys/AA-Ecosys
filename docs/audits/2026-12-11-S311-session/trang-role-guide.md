# Giao tài khoản cho Trang (Content + Booking/B2B): làm gì, ai duyệt, luồng đã thông chưa

Tài liệu này tổng hợp từ research chỉ đọc ngày 11/12/2026: code CIS `cb0e01283`, Booking origin/main `5743b134`, log S305–S310, UAT Today S309 và Linear export. Viết tắt: **BO** = business owner, **TL** = tech lead (Nghiệp).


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

> **Đính chính (soát đợt 1, S311):** lỗi BK-02 (ô "Supplier answers pending" 0 nhưng mở ra 9) đã sửa từ 09/12 (Booking #457, đang chạy 2d42562b). Các dòng nhắc BK-02 bên dưới là dữ liệu UAT cũ.

## 1. Tóm tắt

1. **Hôm nay chưa nên giao.** Preset `content_b2b_desk` đã có và đã qua View-as ở cả hai app (AA-1393 Done, S309). Nhưng Trang chưa có e-mail riêng. Preset hiện chỉ gắn thử vào info@, mà info@ là hộp thư chung và cũng là Reply-To của NCC (AA-1384).
2. **Các trang và mô hình quyền đã chạy trên Dev.** Tuy vậy chưa có người thật nào làm một thao tác ghi nào dưới vai này. Mọi lần kiểm đều qua View-as (chỉ đọc) hoặc script với tài khoản E2E.
3. **Booking B2B thông từ đầu đến cuối, nhưng bằng script E2E.** Rehearsal đạt 37/37 ở S307 và 35/35 ở S308. Phía nội dung CIS thì chưa từng có lượt Trang viết → BO duyệt với hai người thật: AA-1148 chưa xong, phiên G4 chưa họp.
4. **Nhiều việc anh liệt kê nằm ngoài vai hiện tại** (vai thiết kế như vậy): nhập giá, nhập/kiểm DMC, bill NCC, hoá đơn đại lý, Atoms & routes, Tenant QA. Hoá đơn/thanh toán khách lẻ (B2C) đã bỏ hẳn (AA-1046). Trong Booking, Trang **không bao giờ là người duyệt**: mọi đề xuất của Trang đều rơi về BO hoặc TL.
5. **Trang vẫn làm được vài việc rủi ro mà hệ thống không chặn:** Replace/Update ở Dup Review làm tour đang bán bị tắt; chạy S1/Regenerate/draft LLM tốn tiền không có giới hạn kỹ thuật; reject/dismiss bản viết lại đã trả tiền; giao lại dòng Review Queue của BO. Cần luật team rõ trước khi giao (xem §8).
6. **Điều kiện để giao:**
   - có e-mail `@adventure.asia` riêng;
   - quyết định Trang có nhập giá/DMC không;
   - TL chọn cách nhập SKU cho CON-42 (hiện không có đường an toàn cho Trang);
   - sửa guide vai trò;
   - chạy một buổi rehearsal có giám sát dưới login của Trang;
   - họp G4 để BO duyệt thật lần đầu.

## 2. Một ngày làm việc của Trang (theo quyền hiện có)

**Đăng nhập.** Vào `https://aa-cis.lumiguides.it.com` → "Sign in with company email" → nhập mã một lần gửi qua e-mail. Booking dùng cùng tài khoản. Vai desk không bắt buộc TOTP (ADR 0006c d3).

**Buổi sáng.**
1. Mở **CIS Today** `/admin/today`. Trang thấy các ô:
   - Review Queue "ready to review" và "assigned to me";
   - Supply drafts / supply items chưa có mô tả, AA content drafts (cập nhật S312, AA-1406: supply/AA content
     drafts chỉ còn là ô "Keep an eye on" của Trang, không tính vào tổng, không trễ hạn; ô của Trang là "Sent for
     approval: yours", những gì Trang đã gửi duyệt);
   - tour bị giữ theo chính sách cưỡi voi: từ S312 giao cho Trang (người viết nội dung) để sửa chữ, ô "Tours to
     reword (animal interaction)"; sửa xong thì duyệt/publish như mọi nội dung. BO chỉ thấy số;
   - "Live tours without a cover photo".

   Trang **không** thấy ô Place cards (cần `quality.write`). Cũng không có ô "draft của tôi đang chờ duyệt". Các ô supply copy và AA content (kể cả 19 supply item + 1 AA content đang ở dải LATE) là hàng chờ **Trang không tự đóng được**: publish cần người duyệt. Đó không phải việc trễ của Trang.
2. Mở **Booking Today** `/today` ("Needs you now"; dòng tiền bị ẩn), rồi **B2B desk Inbox** `/b2b-desk`. Các chip: Quote requested, Supplier answered, Price changed, Agency confirmed, Hold ends soon. Chip "Payment received" Trang không thấy (theo thiết kế; cần `agency_billing.read`). Lỗi Today đã biết: ô "Supplier answers pending" hiện 0 nhưng mở ra 9 dòng (UAT BK-02).

**Trong ngày, theo thứ tự ưu tiên:**
3. **B2B trước, vì có hạn giờ** (hold 48 h, nhắc NCC lúc 12 h / 20 h):
   - ghi câu trả lời NCC; nếu giữ giá DMC đã hết hạn thì rút yêu cầu và hỏi NCC lại;
   - accept/decline dòng on-request;
   - theo dõi chip "Price changed" và "Hold ends soon" (nhắc NCC hoặc nhắc đại lý; Trang không gia hạn hold được);
   - nhập booking đại lý gửi qua e-mail/chat;
   - Generate / Confirm supplier booking; gửi purchase order cho NCC (Costs & profit › Purchase orders);
   - Trip checks T-7.
4. **Review Queue:** ngày 11/12 các tour held (70 dòng, 69 còn chờ) **mặc định giao cho BO** (`cis.content.review.default_reviewer = business_owner`, hạn 12/12), không phải cho Trang. Từ S312: 45 dòng chính sách cưỡi voi đã sang Trang để sửa chữ (hạn 15/12); 24 dòng thường vẫn ở BO, hạn dời sang 31/12. Trang chuẩn bị bản sửa (sửa ngày → Save edits) và Reject kèm ghi chú. Chỉ BO hoặc admin Approve ("bán"). Giao lại 69 dòng cho Trang không chuyển quyền quyết cho Trang (Approve trả 403 `approval_required`).
5. **Content workspace:** viết/sửa tour tay, tạo preview link (chỉ gửi người duyệt, không gửi đại lý), lưu draft.
6. **Photos:** làm theo danh sách `/admin/photos?cover=missing&tab=tours` (683/845 tour live chưa có cover). Gắn ảnh vào tour (hoặc cả folder), reject ảnh sai; cover tự theo ảnh khớp đầu tiên có rendition. Ảnh mới chỉ vào CIS từ folder Google Drive AA qua Drive sync hằng ngày (AA-844), nên ảnh hiện ngày hôm sau và Trang cần quyền sửa các folder ảnh trên Drive. Việc dữ liệu CON-42: đổi tên folder được; nhập SKU hiện **chưa có cách an toàn** cho Trang (xem §8).
7. **Place cards:** trang mở được dưới vai (View-as S309); verify/reject từng card chưa chạy live.
8. **Upload Excel** khi có tour mới. Với tour đang bán: chỉ Merge hoặc Create new, **không** Replace/Update. **S1 rewrite** chỉ chạy khi TL yêu cầu, lần đầu ≤ 3 tour (vì tốn tiền AI). Giới hạn này là luật team (`docs/guides/ceo.md:102`), hệ thống không chặn.

**Trang còn mở được:** Writing Lab `/admin/lab` (đọc), `/admin/settings` (đọc), `/admin/docs`, `/admin/notifications`. Nhắc Review Queue 08:00 đi tới người duyệt (BO), không tới Trang (S312: digest chỉ đếm dòng thường, không đếm dòng chính sách).

**Cuối ngày — hai trường hợp:**
- **Dòng Review Queue** (từ lượt S1 của Trang, kể cả dòng held `HELD_SUMMARY`, hoặc Save edits trên một dòng queue): job `review_assignment_tick` lúc 08:00 ICT tự giao cho BO, hạn 3 ngày, có nhắc chuông và hiện ở ô "assigned to you" trên Today của BO. Không cần báo thêm.
- **Draft ở Content workspace** (tour tay, "Save as draft for review" của tour live), **fact draft từ Upload Merge**, draft supply copy và AA content: **không tạo dòng queue, không báo BO**. Trang phải báo BO bằng kênh ngoài. Đây là đề xuất, chưa có quy trình ghi lại. **Cập nhật S312 (AA-1406, sau khi deploy):** draft chữ của tour: Trang bấm **Send for approval** (Gửi duyệt) trên draft đã lưu; draft hiện ở ô "Sent for your approval" (Chờ bạn duyệt) trên Today của BO, cùng mọi fact draft đang mở (không cần gửi). Lưu lại draft sau khi gửi là rút lại tới khi gửi lại. Chỉ kéo về (không chuông, không e-mail). Supply copy và AA content vẫn chưa có bước gửi: chúng nằm sẵn ở ô duyệt của người duyệt.

## 3. Nhóm 1 — Nội dung (CIS)

| Bước | Trang (đường dẫn) | Trang làm gì | Ai duyệt | Trạng thái + bằng chứng |
|---|---|---|---|---|
| Bắt đầu ngày | `/admin/today` | Xem các ô việc | — | **Một phần.** UAT S309 pass với admin (AA-1254), chưa chạy dưới vai Trang. Thiếu ô place cards và ô draft chờ duyệt (khớp `frontend/lib/myWork.ts`). Ô supply/AA content là việc người duyệt phải đóng. Chip Booking→CIS chưa có: `/admin/today/peers` trả 404, AA-1390 Backlog |
| Nhập tour mới (Excel) | `/admin/upload` | Select Files → Upload → Parse & Review → Commit → Dup Review. Tour đang bán: chỉ **Merge** hoặc **Create new** | Tour mới: không cần. Merge: BO publish fact draft. Replace/Update: không ai, và chỉ approver đưa tour trở lại | **Một phần, có rủi ro.** Match và Dup Review live (AA-1187). Chưa chạy re-upload live (phiên E2E bị chặn ghi `403 e2e_read_only`). Dup Review "Replace"/"update" trên tour live thay bản live và tắt Master (`superseded_pending`) tới khi có bản mới publish (`services/tour_lifecycle/service.py:480-530`). Trang **không** bị chặn (`refuse_live_change` chỉ ở Restore, `api/routers/admin_pipeline/uploads.py:586-603`) và không tự bật lại được (set-active bị từ chối, `:640-642`). Nhãn UI "Replace — incoming overwrites existing" không cảnh báo (`frontend/app/admin/upload/messages.ts:84`). SKU chỉ đọc từ Excel. AA-1307 Backlog |
| Sửa facts tour Excel đang bán | `/admin/upload` › Dup Review › Merge | Tạo fact draft | BO publish (`POST /admin/tours/{id}/fact-draft/publish`) | **Một phần.** Chưa có bằng chứng chạy live. Trường giá chỉ đọc với Trang (`may_edit_price` cần `reference_price.write`; `fact_drafts.py:194`, `uploads.py:353-362`). Không có thông báo cho BO |
| Nhập tour từ Google Drive | — | — | — | **Chưa.** Drive chỉ dùng cho ảnh |
| S1 rewrite (A1) | `/admin/s1-rewrite` | Chạy rewrite (tốn tiền) | BO ở Review Queue (dòng tự giao cho BO). Đợt > ~50 tour cần BO duyệt giá trước | **Một phần.** Code giữ bản lại chờ duyệt; mới có unit test `test_aa1393_s1_hold_for_approval.py`. Writer chưa chạy live lần nào dưới vai này. S1 single/batch mở cho `content.write` (`staff_authz.py:481-483`); giới hạn ≤ 3 / ~50 tour chỉ là luật team (`docs/guides/ceo.md:102`), chỉ trần chi phí của gateway chặn được. **Cập nhật S312 (AA-1410, sau khi deploy):** có trần kỹ thuật theo người và ngày (mặc định 10 tour, 10 USD; reset 00:00 UTC = 07:00 VN) trên cả 5 đường S1; quá trần thì bị từ chối kèm giờ reset. Bản viết lại vẫn chờ người duyệt (công tắc tự publish ở shadow, chỉ đánh dấu "lẽ ra đã publish") |
| Viết tour tay | `/admin/content-workspace` | New tour → Basics → day cards → Images → Customer wording → Run checks → Save; Preview, History, preview link | Admin (BO) publish | **Một phần.** S290 (E2E admin, không phải writer): lệnh tạo trả HTTP 201, độ đủ 85 % → 100 %, publish bị từ chối 409 `required_missing` / `revalidate_required` (chưa chạy Run checks), tour SYNTHETIC sau đó bị trash (AA-1148). **Run checks + publish chưa từng chạy live; chưa có tour tay nào được publish.** Nút Publish vẫn hiện cho Trang rồi trả 403 `approval_required`. Không có "Gửi duyệt", draft không tạo dòng queue. Không upload/crop ảnh được. Sheet Excel không bao giờ merge/replace được tour tay (AA-1181); tour tay chưa publish hiện ở Upload "Tours Ready for Rewrite", đừng chạy S1 trên nó. Preview link mở cho bất kỳ ai có link: chỉ gửi người duyệt |
| Sửa tour đã publish | Cùng trang | "Save as draft for review" | Admin publish | **Một phần.** Như dòng trên; không báo BO. Đổi facts/country của tour live bị chặn 403 ở đây; facts tour Excel đi qua Upload Merge |
| Link tour với NCC | `/admin/content-workspace/supplier-links` | "Link to…" từng tour | Gợi ý hàng loạt cần `content.publish` | **Một phần.** Chưa có bằng chứng chạy live. Dữ liệu: 917 tour chưa link, lượt gợi ý ra 0 (S290) |
| Review Queue (A2) | `/admin/review`, `/admin/review/[id]` | Lọc, đọc Reasons, sửa ngày, Save edits, Reject kèm ghi chú, Regenerate (tốn tiền), giao lại dòng | BO Approve/Publish. Dòng chính sách cưỡi voi (S312): Trang sửa chữ, rồi người có quyền publish duyệt như mọi nội dung | **Một phần.** Assign/due chạy (AA-1368, UAT CIS-07/08/09); ngày 11/12 70 dòng held đứng tên BO; từ 12/12 01:04 UTC 45 dòng chính sách đã sang ghế người viết (hạn 15/12), 24 dòng thường còn ở BO (hạn 31/12). Approve/Publish hiện cho Trang nhưng trả 403. Trang reject/dismiss được mọi dòng pending không held (bỏ một bản viết lại đã trả tiền) và giao lại dòng, kể cả của BO (`POST /admin/review-queue/assign` là `review.act`). BO chưa quyết tour held nào (runbook B7). Nhắc 08:00 gửi cho người duyệt (BO); chưa có bằng chứng live |
| Master content (A3) | `/admin/master-content` | Tìm, so version, export XLSX/DOCX | Go live / retire cần `master.admin` | **Chạy với admin.** Dưới vai Trang: chưa mở trong View-as |
| Photos | `/admin/photos` (danh sách `?cover=missing&tab=tours`) | Gắn ảnh vào tour và/hoặc place (hoặc cả folder), reject. Cover tự theo ảnh khớp đầu tiên có rendition | Không ai (ngoại lệ đã ghi) | **Một phần.** Ghi duy nhất mở cho Trang là `POST /admin/photos/{id}/assign` (`admin_photos.py:468-507`). Không có nút "cover" riêng cho tour Excel; chọn cover tay chỉ có cho tour tay ở Content workspace. "Match places + covers", Drive sync và import sheet cần `photos.bulk` (TL). Ảnh mới chỉ vào từ Drive sync hằng ngày, không upload trong CIS. Ghép ảnh theo SKU bị chặn vì dữ liệu: 6/918 tour có SKU, 0/211 folder đã đổi tên (AA-1367, CON-42) |
| Places | `/admin/places` | Xem | — | **Chạy (chỉ đọc).** View-as S309 |
| Place cards | `/admin/places/cards` | Verify / reject card | Không ai | **Một phần.** Trang mở được dưới vai (View-as S309); verify/reject (`PATCH place-cards/{id}`, `place_cards.review`) chưa chạy live dưới vai này, mới có trong route policy (`staff_authz.py:555`). Merge, build, facts cần `quality.write` |
| Atoms / segments / routes | `/admin/atom-curation` | Không mở được | — | **Chưa (với Trang).** `rbac.ts:196` đòi `atoms.write`. Không trang nào khác cho Trang xem atom/segment |
| Writing Lab | `/admin/lab` | Đọc eval A1/T2/T9 và metric (không có text tenant) | — | Có quyền (`lab.read`, migration 532; `rbac.ts:205`). Dưới vai Trang: chưa có bằng chứng |
| Facts, Reference prices | `/admin/facts`, `/admin/reference-prices` | Đọc | — | Chỉ đọc. Dưới vai Trang: chưa có bằng chứng |
| Supply copy, AA content | `/admin/supply-content`, `/admin/aa-content` | Viết draft (kể cả draft LLM, tốn tiền) | Publish/unpublish supply: người duyệt (403 `approval_required` cho vai Trang, `admin_supply_content.py:14`). AA content: `master.admin` (BO/TL) | **Một phần.** 19 supply item và 1 AA content đang trễ (UAT §7.1 F2) là hàng chờ người duyệt phải đóng. Draft không tạo dòng queue, không báo BO. Việc publish bị chặn chưa kiểm live |
| Retire tour cũ/trùng (CON-43) | Sheet + `tour_lifecycle` | Lập danh sách | TL/BO retire, kèm báo đại lý | **Chưa (với Trang)** cho tour đã từng publish: retire bị chặn bởi kiểm Q8 `_require_master_admin_if_published` (`api/routers/admin.py:102-114`). Tour chưa từng publish (S0/A0) thì Trang tự trash/restore/set-active được (`PATCH /admin/tours/{id}/trash`, `DELETE /admin/raw-tours/{id}` là `content.write`). Retire tắt Master, dismiss review, huỷ job tenant đang chờ, báo tenant; đại lý nhận thông báo WordPress "Pages to put back online" / "tour no longer offered" (`uploads.py:657-659`; content-studio-runbook §7) |

**Kết luận nhóm 1:** từng trang chạy với admin, nhưng luồng Trang viết → BO duyệt → publish chưa chạy lần nào với hai người thật. Dòng Review Queue tự tới BO; draft và fact draft thì không.

## 4. Nhóm 2 — Booking / B2B

| Bước | Trang (đường dẫn) | Trang làm gì | Ai duyệt | Trạng thái + bằng chứng |
|---|---|---|---|---|
| Booking Today | `/today` | Xem "Needs you now" | — | **Một phần.** UAT S309 BK-01..11 chạy với admin, chưa chạy với vai B2B desk. Lỗi BK-02: ô "Supplier answers pending" hiện 0 nhưng mở ra 9. BK-11 `/booking/today/peers` 404; chip theo vai chưa có (AA-1390 Backlog) |
| B2B desk Inbox | `/b2b-desk` | Xem việc đại lý đang chờ | — | **Chạy (đọc).** AA-1322 Done S308; admin BK-09 pass + View-as vai B2B desk (AA-1393, S309). Chưa có login thật dưới vai này |
| Supplier requests | B2B desk › Supplier requests | Ghi trả lời (confirmed / giá mới / declined), remind, withdraw | — | **Một phần.** Rehearsal S307 (SR-000066, SR-000065 +20 %) chạy bằng script. Nhắc 12 h/20 h đã chạy live (AA-1383, S306). Giữ giá DMC hết hạn chặn confirm lại (`price_hold_lapsed`): Trang rút yêu cầu và hỏi NCC lại từ Waiting for suppliers (`confirm_gate.py:30-36`). Trên Dev, mail NCC về inbox staff; hệ thống không tự đọc reply |
| Hold 48 h | Chip "Hold ends soon" | Theo dõi; nhắc NCC (chase) hoặc nhắc đại lý. Chỉ đại lý tự gia hạn (1 lần) qua CRM | — | **Một phần.** Live từ S307. Staff không có lệnh gia hạn: route duy nhất là API đại lý `POST /booking/b2b/v1/holds/{id}/extend` (`routers/b2b.py:751-753`). Lỗi 409/410 mới có integration test. CRM hiện giờ theo UTC |
| Final quote | Chip "Price changed" | Theo dõi đại lý | Tự động | **Chạy (script).** 4737.67 → 5205.21 USD; kiểm không lộ tên/giá NCC (no-leak) |
| Đại lý confirm | Waiting for suppliers | Hỏi NCC để có "yes" | Với confirm của chính đại lý qua API: không ai override được, chỉ có "yes" của NCC. Override (`supplier_gate.approve`, lý do 20–500 ký tự) chỉ cho booking desk staff và accept on-request, chỉ admin (contracting cũng không) | **Chạy (rehearsal).** `confirm_gate.py:42-46,69`; `staff.py:202` |
| On request | B2B desk › On request | Accept / Decline | Accept khi NCC chưa xác nhận: chỉ admin | **Một phần.** Ô hiện "5 / 5 overdue" (AA-1322). Chưa ai bấm thật |
| Booking nhập tay | `/agency-bookings` | Nhập booking từ e-mail/chat | Giá dưới sàn margin: BO hoặc TL, không ai tự duyệt | **Một phần.** TC-000048 trên dữ liệu test. Duyệt giá dưới sàn chưa chạy live |
| Supplier bookings | Case › Suppliers | Generate, Mark requested, Confirm, Voucher | — | **Chạy (script).** SB-000023 (AA-1362) |
| Purchase orders | `/finance` "Costs & profit" › Purchase orders | Gom và gửi purchase order cho NCC (có số tiền net) | — | Có quyền (`rbac.ts:152`: bất kỳ `bill.read`/`ops.read`/`profit.read`; tab cần `ops.read` + `pricing.read`; `FinanceView.tsx:20-27`). Dưới vai Trang: chưa có bằng chứng |
| Departures | `/departures` | Xem board và incident; đề xuất phí departure (`b2b_desk.write`) | `b2b_desk.approve` (BO hoặc TL) | Có quyền. Chưa có bằng chứng chạy dưới vai Trang |
| Voucher | Case / API đại lý | Tải voucher staff; trả lời đại lý vì sao chưa có voucher | — | **Trang cần biết:** voucher chỉ tải được khi đại lý trả đủ + mọi dòng confirmed + từ 7 ngày trước ngày đi (`b2b_voucher_release_days_before`). Staff tải sớm bị 409 `voucher_unpaid` / `voucher_lines_open`; preview đóng dấu "PREVIEW - NOT VALID". Phía đại lý trả 200 + `release.waiting_for` (đúng thiết kế, `b2b/vouchers.py:19-33`). Trang không thấy đại lý đã trả chưa, trừ qua `waiting_for = payment`; cần hỏi BO/TL |
| Trip checks / T-7 | Trip checks | Reconfirm, kiểm voucher | — | **Chạy.** AA-1363 Done S310, UAT AA-1323. Booking theo ngày khởi hành cố định chưa nằm trong T-7 |
| Thay đổi sau confirm | Trip case | Giảm khách, huỷ | Giảm phí huỷ: hai người, không ai tự duyệt (kể cả BO) | **Một phần.** AA-1365 In Review; mới merge migration bk-095 |
| Đóng case / quyết toán | — | — | — | **Chưa.** AA-1364 Backlog; epic AA-1355 Todo |
| Nhập giá | `/pricing/workbench`, `/pricing/seasons`, `/pricing/rules` | Chỉ đọc (Rules: không vào được) | Admin còn lại | **Chưa (với Trang).** AA-1241: 11 trang Pricing cùng Propose/PendingBand, live S310. Độ phủ giá (AA-1327, S309): 5 bán được / 836 cần giá / 845 tour |
| Pricing policy | `/pricing/policy` | Chỉ đọc | — | **Chạy**, chỉ đọc |
| Trang chỉ đọc khác | `/stop-sales`, `/hotels`, `/services`, `/add-ons`, `/pricing/calculator`, `/pricing/agency-tiers`, `/catalog/*` | Xem | — | Chỉ đọc. Dưới vai Trang: chưa có bằng chứng |
| Nhập / kiểm DMC | `/suppliers`, `/suppliers/new` | Chỉ đọc | Người thứ hai activate NCC / publish contract (BO tự duyệt được việc của mình, gắn cờ) | **Chưa (với Trang).** Hệ thống: Quick add SUP-000077 (AA-1381). "—" ở Payment terms (lỗi nhỏ đã ghi); `recomputed 0` khi publish contract cần kiểm (có thể đúng thiết kế) |
| Tài khoản ngân hàng NCC | Supplier › Bank | Không thấy, kể cả bản che | BO, TL dự phòng | **Chưa (theo thiết kế).** AA-1158 In Review, chờ G4 |
| Bill NCC / payout | `/billing` "Supplier bills" | Không thấy | — | **Chưa (theo thiết kế).** View-as trả 403 |
| Hoá đơn đại lý | `/agency-billing` | Không thấy | — | **Chưa (theo thiết kế).** Hoá đơn đại lý (cọc/còn lại) do job tự lập; phát hành và duyệt thanh toán ở Agency billing (admin/finance). Hệ thống chạy: AAT-2026-000010, AAT-2026-000014 (AA-1361). Hoá đơn/thanh toán khách lẻ (B2C) đã bỏ (AA-1046, bk-076 xoá bảng trên Dev 29/11); Trang không lập hoá đơn cho ai |
| Kiểm ảnh | Booking không có; dùng CIS Photos | — | — | Xem nhóm 1 |
| Hộp thư info@ / sales@ | Webmail | — | — | **Một phần.** Header đúng (AA-1384 Done). Chưa có ai được giao đọc hai hộp này; hệ thống không đọc reply |

**Trang không bao giờ là người duyệt trong Booking:** vai bk-092 không có capability loại approve nào, và CHECK bk-062 từ chối loại này cho mọi custom role. Mọi đề xuất desk của Trang (giá dưới sàn, giảm phí huỷ, phí departure, allotment) luôn rơi về BO hoặc TL, chỉ báo qua dòng `approve_price` ở Today / desk. Chưa ai được giao canh các dòng đó khi cả hai admin vắng.

**Kết luận nhóm 2:** chuỗi B2B thông với dữ liệu tổng hợp do script chạy. Trang chưa bấm thao tác nào. Giá, DMC, bill và hoá đơn đại lý hiện do BO và TL làm.

## 5. Nhóm 3 — Phía đại lý / T-series

T-series gần như là **việc đại lý tự làm** trong Content studio. Staff AA không làm trong studio (`docs/guides/content-studio-runbook.md` §1).

| Stage | Đại lý làm | Phần của AA | Trang? | Trạng thái |
|---|---|---|---|---|
| T0 Brand | Chủ đại lý: Brand, import .docx | Admin làm dự phòng | Không | **Một phần.** Rehearsal bước 3 còn làm tay (G3); runbook onboarding `last_tested: untested` |
| T1–T4 Rewrite, QA, My Tours | Marketplace › Rewrite | Không làm từng tour; tour AA Trang viết là đầu vào | Gián tiếp. Không thấy trạng thái phía đại lý "Waiting for my approval" / "Not on my site" | **Chạy.** AA-1372 live 03/12 (E2E agency); eval tuần t2 `non_inferior` (AA-1281) |
| T2/T3 bản bị giữ | Đại lý thấy "not ready" | Chỉ admin sửa ở Tenant content QA | Không | **Một phần / thiếu quy trình:** không có chủ, không có hàng chờ |
| T5/T6 Atoms | — | A3 tự chạy khi AA publish | Gián tiếp; không mở được Atoms & routes | Chạy như pipeline AA |
| T7 Slate | Create › Social / Articles | Admin xem Slate | Không | **Một phần.** Rehearsal bước 4 chưa có spec |
| T8–T10 viết bài | Đại lý | Không | Không | **Một phần.** AA-1169 Done. Audit AA-782 ghi "the blog pipeline is not stable yet", là lý do chạy A/B theo quyết định TL S294 D7 (`docs/audits/2026-12-06-S306-aa782-blog-writer-ab/README.md`) |
| Compliance hold | — | Release cần `quality.write` | Không | **Một phần.** Chỉ admin; trên thực tế là TL |
| T11 Publish WP/FB | Integrations › Publish | Không | Không | **Chạy** lần cuối ở S286–S287. Cần kiểm lại site test-wp (ngoại lệ ảnh hết hạn 02/12) |

**Trang kiểm gì ở phía đại lý:** chỉ chất lượng **đầu vào**:
- text tour AA, ảnh, place cards;
- draft AA content (CRM) packs;
- preview link TripPlanner cho tour tay (AA-1181 Done), chỉ gửi người duyệt;
- Writing Lab `/admin/lab` (đọc): eval và metric A1/T2/T9, không có text tenant.

**Trang không vào được:**
- Tenant 360, Tenant content QA (Content quality, Trace, Review log, Slate, Compliance);
- Jobs (`/admin/jobs`, `ops.read`, chỉ admin), CRM agencies, console CRM `/staff`.

Chỉ **admin** kiểm được T-series của một đại lý: TL; BO có quyền theo vai (CIS Administrator: `tenant.read`, `tenant_content.read`, `quality.write`) nhưng trên thực tế không làm. Câu hỏi của đại lý kiểu "vì sao tour không lên site" vì vậy chuyển cho TL.

**Lỗ hổng cho việc chăm sóc B2B:**
- Yêu cầu "Ask AA for extra nights" và cảnh báo ops-release T-21 chỉ hiện ở CRM `/staff` (nhóm `crm-ops`) và e-mail ops (`AA-Partner api/app/booking/extra_nights.py`). Trang không có quyền CRM. AA-1340 Backlog.
- Cần quyết: cấp `crm-ops` và/hoặc `tenant_content.read` cho Trang, hay để TL giữ.
- Cần giao chủ cho bản T2 bị giữ và cho Compliance hold.

## 6. Ma trận duyệt

| Việc | Người làm | Người duyệt | Duyệt ở đâu | Khi người duyệt vắng |
|---|---|---|---|---|
| Nội dung tour (S1 của Trang, Save edits trên dòng queue) | Trang | BO (dòng tự giao cho BO 08:00, hạn 3 ngày). Code nhận mọi CIS admin, nên TL duyệt được | CIS Review Queue | TL duyệt. Cả hai vắng thì chờ, không có escalate (chỉ dải Late của Today) |
| Draft tay, draft tour live, fact draft (Upload Merge) | Trang | BO publish | Mở draft của tour rồi publish; fact draft: `POST /admin/tours/{id}/fact-draft/publish` | **Không có hand-off:** Trang báo BO ngoài hệ thống. **S312 (AA-1406, sau deploy):** Trang bấm Send for approval; BO làm từ ô "Sent for your approval" trên Today (`/admin/today/to-publish`) |
| Supply copy, AA content | Trang (draft) | Người duyệt publish supply; AA content cần `master.admin` (BO/TL) | Supply content, AA content | Hàng chờ đứng ở Today của Trang mà Trang không đóng được. **S312 (AA-1406, sau deploy):** với Trang hai ô này là "Keep an eye on" (không tính, không trễ); với người duyệt là ô duyệt |
| Dòng chính sách cưỡi voi (từ S312) | Trang (sửa vài chữ ở đoạn detector bắt) | Người có quyền publish (BO hoặc admin), như mọi nội dung | Review Queue | TL duyệt |
| Đổi facts / lifecycle tour live | Trang chỉ qua Merge (fact draft); restore/set-active/retire bị chặn với tour đã từng publish. **Replace/Update ở Dup Review không bị chặn** | TL hoặc BO | Drawer tour, Upload | TL hoặc BO. Tour bị Replace nhầm chỉ approver bật lại được |
| Retire tour (CON-43) | Trang lập danh sách | TL hoặc BO retire, kèm báo đại lý | Master content / lifecycle | Chờ |
| Bật two-person publish cho mọi người (công tắc nội dung CIS) | TL đề xuất | BO | Platform › Settings | Đang tắt có chủ đích tới G4 |
| Wave rerun | TL (`wave.run`) | Không ai: qua cổng AI là tự publish | CIS Waves | **Lỗ hổng chưa quyết** |
| Pricing rules, FX, chính sách huỷ của đại lý | BO hoặc TL (không phải Trang) | Admin còn lại, **không bao giờ tự duyệt** (403 `own_row` + trigger bk-007, `pricing/policy.py:1-23`) | Pricing PendingBand, Today | Rule của BO chờ TL; rule của TL chờ BO |
| Price version, season, holiday, calendar, price adjustment, tier discount / rate card | BO hoặc TL | Admin còn lại, hoặc BO tự duyệt (gắn cờ `owner_self_approved`; tier/rate card cần thêm công tắc partner prices) | Pricing PendingBand, Today | Việc của BO: BO tự duyệt hoặc TL duyệt. Việc của TL: chờ BO |
| Pricing policy, stop-sale | BO hoặc TL | Admin còn lại; không bao giờ tự duyệt | Pricing › Policy, Stop-sales | Chờ |
| Dưới sàn margin, giảm phí huỷ, phí departure, allotment | Trang (hoặc admin) | `b2b_desk.approve` (admin, contracting), khác người đề xuất. **Cả bốn loại: luôn hai người, không ai tự duyệt (kể cả BO)** | B2B desk, Today | Admin còn lại. Việc BO tạo thì chỉ TL duyệt |
| NCC / DMC mới, publish contract | BO hoặc TL | Admin còn lại, không phải người viết; BO tự duyệt được việc của chính mình (gắn cờ, hiện ở Audit log › Business-owner self-approvals) | NCC: Suppliers `?approvable=me` (chỉ liệt kê NCC). Contract: Supplier › Contracts (`actions.publish`) | Việc của TL chờ BO |
| Bill NCC | Admin (contracting cũng có `bill.write`/`bill.approve`, nhưng team 3 người không ai giữ vai này) | Admin khác; hoặc BO tự duyệt bill của mình (gắn cờ) | Supplier bills (`/billing`), Today | Admin còn lại |
| Payout | Chỉ admin | — | Drawer bill | Người nhập/sửa bill **không bao giờ** ghi payout. Người duyệt cũng không, trừ BO (`same_approver_payer`, công tắc `owner_payout_after_approval_allowed` bật). Thứ tự chạy được: **TL nhập bill → BO duyệt → BO ghi payout** (gắn cờ), hoặc BO nhập + tự duyệt → TL ghi payout. **Ngõ cụt** nếu BO nhập bill và TL duyệt (`ops/bill_approvals.py:1-11`). Khoá ngân hàng (đang chờ đổi, hoặc 24 h sau khi duyệt) cũng chặn payout |
| Đổi tài khoản ngân hàng NCC | Admin | Chỉ BO, TL dự phòng; cần ghi chú gọi lại 10–500 ký tự | Supplier › Bank, Today | TL duyệt; sau đó payout bị khoá 24 h |
| Thanh toán của đại lý | Admin, finance | `agency_payment.approve` (admin, finance), không phải người ghi; BO tự duyệt được (gắn cờ) | Agency billing › Payments to approve | TL |
| Tài khoản staff, preset, role | Chỉ TL | — | CIS Platform › Staff & access, Platform › Roles & permissions; Booking `/roles` | Tài khoản break-glass |

**Kiểm soát việc BO tự duyệt:**
- Ba công tắc Booking `owner_self_approval_allowed`, `owner_payout_after_approval_allowed`, `owner_self_approval_partner_prices_allowed` đều **BẬT** trên Dev (`docs/audits/2026-11-26-S295-meeting-prep/live-precheck.txt:2-3`; CONTEXT.md Q5). Tài khoản BO mang `is_business_owner` từ 26/11 (`docs/audits/2026-12-01-S300-session/thu-share/login.md:40`). Dòng backlog "both two-person switches stay off" nói về hai công tắc nội dung CIS, không phải ba công tắc này.
- Mỗi lần tự duyệt được ghi `owner_self_approved` và hiện ở Audit log › "Business-owner self-approvals".
- Chưa có lịch rà định kỳ tab này.
- Tài khoản E2E không thay được BO ở bước này, vì E2E không bao giờ tự duyệt.

## 7. Những gì Trang KHÔNG làm được, và vì sao

- **Publish nội dung** (approve, publish, promote, publish draft, publish supply content): trả 403 `approval_required` cho mọi custom role thiếu `content.publish`, bất kể công tắc two-person (`api/services/content_publish_gate.py`). Đây là chủ ý: BO duyệt nội dung.
- **Đóng dòng held của chính mình** bằng dismiss/supersede: 403 `held_for_approval`. Trang vẫn rút lại được bằng reject.
- **Restore / set-active / go live / retire tour đã từng publish; atoms; wave; Tenant QA; đọc tenant:** thiếu `master.admin`, `atoms.write`, `wave.run`, `quality.write`, `tenant.read`, `tenant_content.read` (migration 532). Retire bị chặn bởi kiểm Q8 `_require_master_admin_if_published` (`api/routers/admin.py:102`); restore/set-active/Restore ở Upload có test `test_aa1393_lifecycle_routes_refuse_writer.py`. Mọi chặn lifecycle chỉ áp cho tour đã từng publish: tour chưa từng publish (S0/A0) Trang vẫn trash/restore/set-active được. Lý do chặn atom: sửa atom live sẽ tới đại lý mà không qua duyệt.
- **Drive sync, import sheet ảnh, Match places + covers:** thiếu `photos.bulk`.
- **Sửa / gộp place, facts của card:** thiếu `ops.write`, `quality.write`.
- **Sửa giá trong fact draft:** thiếu `reference_price.write`.
- **Nhập / duyệt giá, add-on, stop-sale; tạo / kích hoạt NCC; publish contract:** không có `pricing.write`, `supply.write` hay quyền approve nào (bk-092).
- **Bill NCC, payout, danh sách ngân hàng (kể cả bản che), lợi nhuận, hoá đơn và thanh toán đại lý:** Booking trả 403 và ẩn tab. Đây là quyết định S308: vai desk không có `bill.read`, `agency_billing.read`. Riêng `/finance` "Costs & profit" vẫn mở cho Trang ở tab Purchase orders.
- **Gia hạn hold:** chỉ đại lý tự gia hạn qua API/CRM.
- **Duyệt dưới sàn margin / phí huỷ / phí departure / allotment; override cổng NCC:** `b2b_desk.approve` chỉ admin và contracting có; `supplier_gate.approve` chỉ admin.
- **CRM** (CRM agencies, `/staff`): preset xoá mọi vai CRM.
- **View-as, sửa Roles, preset và tạo staff:** chỉ TL (owner). Staff, Roles (đọc), Audit log trong Booking: mọi admin, gồm BO (`rbac.ts:93-97`; `staff_roles.py:1-6`). Trang: không thấy.

## 8. Luồng chưa thông, rủi ro và việc cần làm trước khi giao

**Chưa thông:**
- **Hand-off nội dung** chỉ thông cho dòng Review Queue (tự giao cho BO). Draft ở Content workspace, fact draft từ Upload Merge, draft supply copy và AA content không có nút "Gửi duyệt" và không báo BO. (S312, AA-1406, sau deploy: draft chữ của tour có Send for approval và ô "Sent for your approval" trên Today của BO; fact draft hiện ở cùng ô; supply copy và AA content chưa có bước gửi. AA-1410: dòng S1 bị giữ mà công tắc shadow "lẽ ra đã đăng" có huy hiệu, bộ lọc và nút duyệt hàng loạt cho BO, cùng ô "Decided for you" trên Today.) Nút Publish/Approve vẫn hiện cho Trang rồi trả 403. Các issue liên quan: AA-1148 (plan.json ghi Todo, backlog README §3 ghi In Review — hai nguồn lệch nhau), AA-1302/1304 Backlog, AA-1390 Backlog.
- **BO chưa duyệt thật lần nào:** tour (AA-1148), bank SUP-000019 (AA-1158), tự duyệt giá (AA-1189). Tất cả chờ G4. Link "Your job here" của BO chưa kiểm (AA-1394 blocked).
- **Auto-publish do AI** khi approver hoặc wave chạy: chưa cần BO duyệt (ghi chú AA-1393, charter).
- **Booking:** AA-1365 In Review, AA-1364 Backlog, AA-1355 Todo. Lỗi Today BK-02 (0 vs 9) và BK-11 (404, AA-1390).
- **Dữ liệu:**
  - độ phủ giá 5/845 (GL-09);
  - cover ảnh 162/845;
  - SKU 6/918 (AA-1367, CON-42 không có hoạt động từ 07/12);
  - 917 tour chưa link NCC.

**Rủi ro:**
- Dùng info@ làm đăng nhập: ai đọc hộp thư đều đăng nhập được. Audit trail và kiểm `same_person` mất ý nghĩa. Vi phạm quy tắc AA-1384.
- **Replace/Update ở Dup Review** trên tour đang bán: Trang làm được, tour bị tắt Master, chỉ approver bật lại. Luật team: tour đang bán chỉ Merge hoặc Create new; hoặc nhờ TL thêm kiểm `refuse_live_change` cho replace/update với custom role.
- **CON-42 nhập SKU không có đường an toàn:** SKU chỉ được ghi khi chèn version raw mới (`services/tour_lifecycle/service.py:471`); Merge không mang SKU, Replace/Update tắt tour live, CIS không có ô sửa SKU. TL phải chọn cách (data fix qua DB Migrate `run-script`, hoặc Keep-both + luật match) trước khi giao CON-42.
- **Việc AI tốn tiền không có trần kỹ thuật với Trang:** S1 single/batch (`run-tour`, `s1-batch/submit`), Regenerate ở Review Queue, draft LLM supply content, SEO prefetch đều là `content.write` (`staff_authz.py:481-483, 795-800`). Migration 532 bỏ `wave.run` vì chi phí nhưng S1 vẫn mở. Chỉ trần chi phí gateway chặn được. **Cập nhật S312 (AA-1410, sau khi deploy):** S1 single/async/batch, Regenerate và SEO prefetch có trần theo người và ngày (settings `cis.content.s1.custom_role_max_tours` / `custom_role_daily_usd`, tăng cần admin thứ hai); draft LLM supply content vẫn chưa có trần.
- **Reject/dismiss dòng không held** bỏ một bản viết lại đã trả tiền; Trang cũng giao lại được dòng của BO.
- **Retire (CON-43) tới đại lý:** tắt Master, huỷ job tenant, báo WordPress; bước retire của BO/TL cần kèm báo đại lý, không chỉ một sheet.
- **Preview link TripPlanner** mở cho bất kỳ ai có link (`content-workspace messages.ts:291`): chỉ gửi người duyệt.
- **Tour tay chưa publish** hiện ở Upload "Tours Ready for Rewrite", có thể bị chạy S1 tốn tiền nhầm.
- Ngõ cụt payout với 3 người (xem §6) và đề xuất desk của Trang không ai canh khi cả hai admin vắng.
- Guide sai lệch với code:
  - `docs/guides/roles-who-does-what.md` và bản `.vi.md` vẫn ghi preset cho vai "Content" (có publish) và Booking "Sales" (đọc được bill);
  - guide liệt kê Atoms & routes trong trang của Trang, nói Today có ô place cards, nói có trang "Booking Approvals" (không có route `/approvals` trong `frontend/app/(staff)`);
  - `docs/guides/roles-who-does-what.md:227-231` ghi "Supplier payments, supplier bank changes, terms: Business owner only", trong khi code để TL làm người ghi payout dự phòng và người duyệt bank dự phòng (Booking CONTEXT.md);
  - `docs/guides/cis-admin-runbook.md:73` dùng tên preset cũ;
  - `docs/guides/booking-admin-runbook.md` §5 thiếu vai B2B desk;
  - nhãn/đường dẫn nên dùng: Booking `/billing` = "Supplier bills", `/finance` = "Costs & profit", trình sửa role Booking = `/roles` ("Roles"); custom role CIS tạo ở Platform › Roles & permissions (`/admin/platform/roles`).
- Trang sẽ là staff thật đầu tiên không phải admin. Mọi kiểm tra trước đây đều qua View-as hoặc E2E.

**Việc cần làm trước khi giao:**
1. Tạo e-mail `@adventure.asia` cho Trang (trigger WORKFORCE chỉ nhận domain này).
2. Quyết vai trò:
   - Trang có làm người nhập giá/NCC không? Nếu có: TL (owner) tạo custom role Booking clone từ B2B desk ở `/roles` (`staff_roles.py:1-6`), thêm `pricing.write` / `price_version.write` / `supply.write`, rồi gán qua trang Staff của CIS (`shared.staff_app_grant`). Custom role không giữ được quyền approve, nên BO hoặc TL vẫn duyệt hết; rule/FX của Trang không bao giờ tự duyệt (không sao vì Trang không phải BO).
   - Có cấp `photos.bulk` không (cho CON-42)? Chọn cách nhập SKU (xem rủi ro).
   - Có cấp `crm-ops` / `tenant_content.read` không?
   - Cấp quyền sửa các folder ảnh trên Google Drive AA.
3. Sửa các guide nêu trên, kèm danh sách "việc gì giao cho ai" và luật team: không Replace/Update tour đang bán; giới hạn S1/Regenerate; không reject bản đã trả tiền khi chưa hỏi; preview link chỉ cho người duyệt.
4. Chạy một buổi rehearsal có giám sát dưới login của Trang:
   - **CIS:** upload 1 tour (thử Merge trên một tour live để ra fact draft); làm 1 tour tay SYNTHETIC kèm preview link, chạy Run checks; Save edits ở Review Queue; xác nhận publish bị 403; rồi BO publish (đóng AA-1148).
   - **Booking:** desk inbox; ghi trả lời SR; nhập agency booking; Generate supplier bookings; purchase order; trip checks.
   - Ghi kết quả theo mẫu UAT S309.
5. Họp G4 với BO: two-person publish, bank, tự duyệt giá, bật hai công tắc nội dung CIS. Đi qua AA-1110, AA-1166, AA-1148, AA-1158, AA-1189.
6. Chọn người đọc info@ và sales@. Chốt thứ tự nhập bill → duyệt → ghi payout cho team 3 người (TL nhập → BO duyệt → BO ghi payout). Chọn người canh dòng `approve_price` khi một admin vắng.

## 9. Các bước giao tài khoản (theo thứ tự)

1. Tạo hộp thư `@adventure.asia` cho Trang (DreamHost).
2. TL đăng nhập bằng password + TOTP → CIS **Platform › Staff & access** → **Add staff**, nhập tên và e-mail công việc → chọn preset **Content + B2B desk** trước lần đăng nhập đầu của Trang. Nếu báo Cognito pending thì bấm **Retry Cognito**.
3. Kiểm bằng `scripts/ops/staff_preset_check.py` (chỉ đếm, chạy qua ECS exec theo kiểu S3-mediated). Mở **View as** một lần, có thêm trang Master content và Writing Lab (lần trước chưa mở).
4. Nếu đã quyết ở bước 8.2: TL tạo custom role Booking ở Booking `/roles` ("Roles") rồi gán qua trang Staff của CIS; quyền CIS bổ sung làm ở CIS Platform › Roles & permissions (`/admin/platform/roles`). Thao tác này được ghi audit.
5. Trang nhận thư mời. Resend tối đa 1 lần / 10 phút và 5 lần / ngày. Trang đăng nhập bằng mã một lần, nên bật authenticator ở menu tài khoản (góc phải) › Security (`/security`) → Authenticator app. Kiểm Booking không báo "no Booking role".
6. Gỡ preset khỏi info@ hoặc tắt dòng staff đó (quy tắc 4 của AA-1384). Ghi xong hand step T12 (tài khoản thật có custom role, đã đăng nhập cả CIS và Booking) vào log phiên / comment AA-1393. Không mở lại AA-1155 (Done từ 28/11; T12 đã tách ra thành hand step).
7. Gửi Trang guide đã sửa (không gửi bản hiện tại).
8. Chạy buổi rehearsal có giám sát (mục 8, việc 4). Họp G4 trước hoặc ngay sau khi Trang bắt đầu.
9. Việc tuần đầu:
   - CON-42: đổi tên folder; phần SKU chỉ giao sau khi TL chọn cách nhập (mở khoá AA-1367);
   - CON-43: Trang lập danh sách tour trùng/ngừng; TL/BO retire và báo đại lý;
   - cover cho 683 tour, làm theo `/admin/photos?cover=missing&tab=tours`;
   - Review Queue: ngày 11/12 có 69 tour held đứng tên BO (hạn 12/12); từ S312 45 dòng cưỡi voi đã sang Trang để sửa chữ, 24 dòng thường còn ở BO (hạn 31/12). Trang chuẩn bị bản sửa (Save edits) và reject kèm ghi chú; BO Approve hoặc dời hạn. Giao lại cho Trang không chuyển quyền quyết.

**File chính:**
- `/home/nghiep/projects/AA-Ecosys/docs/guides/roles-who-does-what.md`
- `/home/nghiep/projects/AA-Ecosys/docs/guides/cis-admin-runbook.md`
- `/home/nghiep/projects/AA-Ecosys/docs/guides/booking-admin-runbook.md`
- `/home/nghiep/projects/AA-Ecosys/docs/guides/content-studio-runbook.md`
- `/home/nghiep/projects/AA-Ecosys/docs/audits/2026-12-09-S309-today-uat/README.md`
- `/home/nghiep/projects/AA-Ecosys/docs/linear-export/cis-portal-admin-tenant-ui/AA-1393.md`
- `/home/nghiep/projects/AA-Ecosys/docs/linear-export/cis-portal-admin-tenant-ui/AA-1368.md`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/api/migrations/532_aa1393_content_desk_preset.sql`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/api/core/staff_authz.py`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/api/services/content_publish_gate.py`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/services/tour_lifecycle/service.py`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/api/routers/admin_pipeline/uploads.py`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-Booking/migrations/092_b2b_desk_custom_role.sql`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-Booking/CONTEXT.md`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/ops/bill_approvals.py`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/pricing/policy.py`
- `/home/nghiep/projects/AA-Ecosys/apps/AA-Booking/backend/app/b2b/vouchers.py`
- `/home/nghiep/projects/AA-Ecosys/docs/audits/2026-11-26-S295-meeting-prep/live-precheck.txt`
- `/home/nghiep/projects/AA-Ecosys/docs/audits/2026-12-07-S307-session/b2b-rehearsal-run1.txt`
- `/home/nghiep/projects/AA-Ecosys/docs/backlog/README.md`

## Cập nhật 12:25 — D2 đã áp cho info@

- Vai Booking của info@ đổi `custom_b2b_desk` → `custom_content_b2b_desk_entry` (22 quyền = B2B desk + `price_version.write`, `season.write`, `supply.write`; không có `pricing.write`, không quyền duyệt nào).
- Kiểm bằng View-as (chỉ đọc): NCC, bảng giá chờ duyệt, lịch mùa, ngày lễ → 200; tài khoản ngân hàng NCC, hoá đơn NCC, hoá đơn đại lý, lãi lỗ, vai nhân sự → 403.
- Lưu ý: vài thao tác "nhập" có hiệu lực ngay, không qua duyệt — dừng bán theo khoảng ngày (vẫn chờ duyệt), Hết hạn hợp đồng, Ngừng NCC. Đang giữ như hiện tại (người nhập là người trong đội, có ghi vết); nếu cần chặn thêm thì làm follow-up.
- Khi bàn giao cho Trang: gắn cùng vai này cho tài khoản Trang, không đổi gì khác.
