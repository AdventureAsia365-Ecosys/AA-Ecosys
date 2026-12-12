# Nháp Jira S312 (12/12/2026) — CHƯA ĐĂNG, chờ Nghiệp duyệt

Soạn lúc ~19:00 ICT 12/12 (thứ Bảy). Chỉ đọc Jira (connector), không ghi gì. Hôm nay không phải thứ Sáu → **không có
báo cáo tuần PR-20**, không tag ai. Mọi số đo trên Dev, dữ liệu thử, lấy trong phiên 12/12. Đăng bằng
`tools/jira/post_comment.py` (REST v2, token của Nghiệp) sau khi Nghiệp nói "đăng".

## Rà Jira trước khi soạn (12/12 ~19:00 ICT)

- JQL `project in (PR, KAN, CON) AND statusCategory != Done`: 100+ issue mở; không issue nào cập nhật trong ngày 12/12.
- Comment mới nhất (đều của Nghiệp, 11/12 20:32): PR-41 #10821, PR-42 #10822, PR-38 #10823, PR-20 #10824. PR-44 chỉ có
  #10819 (10/12). PR-23 (epic) comment cuối 09/12, đã chuyển cập nhật sang PR-38. PR-37, PR-36 chưa có comment nào.
- Nháp dưới đây tránh lặp nội dung 11/12: PR-41 đã nói "màn hình hồ sơ cho AA thấy AA bù 216 USD" → hôm nay chỉ thêm
  phần cảnh báo; PR-38 đã nói "tự chọn mật khẩu trên trang mời, thử trọn vòng" → hôm nay chỉ thêm Quên mật khẩu, email
  mời không kèm mật khẩu tạm, và lần chạy tự động.
- Số comment sau lượt này: PR-41 3/4, PR-42 3/4, PR-38 3/4, PR-37 1/4. Lượt sau PR-41/42/38 chỉ còn 1 comment
  (comment "xong") hoặc phải tách story mới.

---

## 1. PR-41 — Booking: Sau khi xác nhận (story dưới PR-25)

**Vì sao issue này:** cảnh báo khi đại lý huỷ mà AA phải trả phí nhà cung cấp là phần tiếp của mục "Huỷ và đổi ngày"
đã báo trên PR-41 hôm 11/12 (PR-20 kỳ 9 cũng ghi nó ở "Tiếp theo").

**Nội dung sẵn đăng (comment thứ 3):**

Cập nhật 12/12:

* **Cảnh báo khi đại lý huỷ mà AA phải trả phí nhà cung cấp:** hệ thống tự báo cho chị ngay lúc huỷ. Trang Hôm nay có ô
  theo dõi "AA trả phí nhà cung cấp" (mỗi hồ sơ một dòng, ghi số tiền AA bù), nhật ký kiểm tra có một dòng cho mỗi lần,
  và chị nhận một thông báo. Phí huỷ với đại lý giữ nguyên, cảnh báo chỉ để AA biết.
* Thử trên Dev với hồ sơ thử: đại lý huỷ, AA trả phí nhà cung cấp 216 USD; ô trên trang Hôm nay ghi 1 hồ sơ, khớp đúng 1
  dòng trong nhật ký và 1 thông báo.

Ảnh theo thứ tự: (1) ô cảnh báo trên trang Hôm nay, (2) dòng hồ sơ trong ô, (3) nhật ký kiểm tra lọc theo cảnh báo.

**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Ô theo dõi trên Hôm nay, 1 hồ sơ, AA bù 216 USD | `docs/audits/2026-12-12-S312-session/aa-1412/11-tile-final.json` (count 1 = list_count 1, aa_net -216.00) |
| Dòng nhật ký kiểm tra | `aa-1412/04-tile-after-loss.json`, `aa-1412/11-tile-final.json` (`b2b_cancellation.aa_loss`) |
| Thông báo cho chị | `aa-1412/08-notification-e2e-owner.json` ("AA pays supplier fees: TC-000059") |
| Phí huỷ với đại lý giữ nguyên | `aa-1412/05-cancellation-TC-000059.json`, `aa-1412/07-agency-shape-compare.json` |
| Đã deploy | `aa-1412/13-deploy-ci-evidence.txt` |

**Ảnh đề xuất đính kèm:** `aa-1412/after-loss-today-vi-desktop.png`, `aa-1412/after-loss-watch-row-vi-desktop.png`,
`aa-1412/after-loss-audit-list-vi-desktop.png`.

---

## 2. PR-42 — Booking: Quy tắc duyệt cho đội 3 người (story dưới PR-25)

**Vì sao issue này:** cả hai việc là quy tắc duyệt: (a) dòng "Hệ thống tự quyết" cho thấy việc nào hệ thống tự duyệt
theo luật (PR-20 kỳ 9 ghi "đã lên Dev, đang chờ thử trọn vòng"); (b) duyệt gộp phiên bản giá vẫn giữ hai người.

**Nội dung sẵn đăng (comment thứ 3):**

Cập nhật 12/12:

* **"Hệ thống tự quyết" trên trang Hôm nay của chị:** khi nhà cung cấp xác nhận đủ, dòng dịch vụ được nhận tự động, và
  mỗi lần như vậy hiện trong ô "Decided by rules" để chị xem lại. Bấm vào ô mở nhật ký kiểm tra đã lọc sẵn. Thử trên Dev:
  2 dòng được nhận tự động, ô ghi 2, nhật ký có đúng 2 dòng. Nhân viên bán hàng không thấy ô này.
* **Duyệt nhiều phiên bản giá cùng lúc:** trang "Review sheet" gom các phiên bản giá đang chờ duyệt; phiên bản không có
  thay đổi bất thường được duyệt chung bằng một lần bấm.
  * Chỉ người thứ hai duyệt được; người nhập bấm duyệt bản của chính mình bị từ chối.
  * Mỗi phiên bản vẫn có lần duyệt và dòng nhật ký riêng.
  * Phiên bản có thay đổi được tô màu (vượt ngưỡng) không duyệt gộp được, phải mở xem từng bản.
  * Rút lại một phiên bản đã duyệt thì giá trở về bản trước đó.
  * Thử trên Dev với giá thử: 3 phiên bản duyệt trong một lần, bản của người nhập bị chặn, bản bị tô màu bị từ chối, rút
    lại thì giá về như cũ; đã dọn sạch dữ liệu thử.

Ảnh theo thứ tự: (1) ô "Decided by rules" trên trang Hôm nay, (2) nhật ký lọc theo việc hệ thống tự quyết,
(3) Review sheet (tiếng Việt), (4) kết quả sau khi duyệt gộp.

**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Ô "Decided by rules" = 2, nhật ký 2 dòng, luật "nhà cung cấp xác nhận đủ" | `aa-1405/live-evidence-n2.json` (rule_decisions 2, audit_rows 2, count_equals_list true) |
| Nhân viên bán hàng không thấy ô | `aa-1405/live-evidence-n2.json` (staff: has_rule_decisions_tile false, audit 403) |
| Đã deploy | `aa-1405/deploy-ci-evidence.txt` |
| Duyệt gộp 3 bản trong một lần | `aa-1400/aa1400-approve-ui.json` (batch_size 3, approved 3) |
| Người nhập tự duyệt bị chặn | `aa-1400/aa1400-probes.json` (maker.batch_own → 403 maker_checker) |
| Bản bị tô màu bị từ chối | `aa-1400/aa1400-probes.json` (checker.batch_not_clean → 409 not_eligible) |
| Mỗi bản có duyệt + nhật ký riêng | `aa-1400/aa1400-verify.json` (A–D.after, A–D.audit) |
| Rút lại → giá về bản trước; dọn sạch | `aa-1400/aa1400-cleanup.json` (withdraw-preview priced_by v2; final.sheet items []) |

**Ảnh đề xuất:** `aa-1405/owner-today-vi-desktop-n2.png`, `aa-1405/owner-audit-decided-vi-desktop-n2.png`,
`aa-1400/aa1400-sheet-vi-1440.png`, `aa-1400/aa1400-results-en-1440.png`.

---

## 3. PR-37 — CIS: Trang việc hằng ngày cho nhân viên nội dung và bàn B2B (story dưới PR-22)

**Vì sao issue này:** cả bốn việc là "người viết nội dung chỉ thấy đúng việc và nút của mình", đúng phạm vi PR-37 (vai
trò gán cho tài khoản thật, chỉ thấy trang đúng vai trò). Phương án khác: dòng "Thay thế / Cập nhật tour đã đăng chờ
người duyệt" cũng khớp PR-36 (công bố qua người duyệt thứ hai); để chung ở PR-37 cho gọn. PR-37 đang **Backlog** →
Nghiệp có thể chuyển sang In Progress khi đăng (không tự đổi).

**Nội dung sẵn đăng (comment thứ 1):**

Cập nhật 12/12:

* **Người viết nội dung chỉ thấy nút mình dùng được:** các nút Duyệt, Xuất bản, Đưa lên Master, Gỡ xuống không còn hiện
  với người viết. Mỗi trang ghi rõ ai duyệt ("quản trị viên hoặc trưởng nhóm nội dung xuất bản; bạn lưu bản nháp, bản
  nháp chờ sẵn cho họ").
* **Review Queue ghi rõ đang chờ ai:** mỗi dòng có "Chờ <người được giao>, hạn <ngày>".
* **Tour đã đăng có bản trùng:** Thay thế hoặc Cập nhật tour đã đăng giờ chờ người duyệt; người viết bấm thì bị từ chối
  và tour không đổi (đã thử trên Dev).
* **45 tour có hoạt động cưỡi voi** đã chuyển từ chị sang người viết để sửa câu chữ, hạn 15/12. **24 tour thường** còn chờ
  chị duyệt: tôi đã dời hạn đến 31/12.
* **Giới hạn chi phí AI cho người viết:** khi người viết chạy viết lại tour bằng AI, mỗi người tối đa 10 tour và 10 USD
  một ngày; nâng giới hạn cần một quản trị viên thứ hai duyệt. Tự xuất bản sau khi viết lại vẫn tắt, hệ thống chỉ ghi
  lại "lẽ ra đã xuất bản" để xem trước.

Ảnh theo thứ tự: (1) Review Queue nhìn từ người viết, có dòng "Chờ …, hạn …", (2) trang tour của người viết, không có nút
Xuất bản và có dòng ai duyệt, (3) Review Queue của chị sau khi 45 tour chuyển đi.

**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Không còn nút Duyệt/Xuất bản/… với người viết; mỗi trang ghi ai duyệt | `aa-1407/live-verify-pass2.json` (publish_refusal approval_required + message), `aa-1407/live-verify.json`; ảnh `aa-1407/writer-view-*.png` |
| "Chờ <người>, hạn <ngày>" | `aa-1407/live-verify.json` ("Waiting for Adventure Asia info, due 15 Dec 2026") |
| Thay thế / Cập nhật tour đã đăng: người viết bị từ chối, tour không đổi | `aa-1401/probe.json` (writer_replace/update 403 approval_required, unchanged true, rolled_back true) |
| 45 tour cưỡi voi → người viết, hạn 15/12 | `aa-1404/read_milestone_b.out.json` (content_writer n 45, min_due 2026-12-15 16:59 UTC = 23:59 ICT 15/12; 45 dòng audit), `aa-1404/live-report.json` (policy_moved 45) |
| 24 tour thường dời hạn 31/12 | `review-queue-due-moved.json` (moved 24, new_due 2026-12-31T23:59:59+07:00) |
| Giới hạn 10 tour / 10 USD / ngày, nâng cần người thứ hai, tự xuất bản chỉ ghi lại | `aa-1410/daily-limit.json` (người viết: 0/10 tour, 0/10 USD; xin 11 tour → daily_ai_limit), `aa-1410/settings-keys.json` (4 key, maker_checker, auto-publish = shadow) — kiểm live 18:55. |

**Ảnh đề xuất:** `aa-1407/writer-view-review-policy-vi-desktop.png`, `aa-1407/writer-view-tour-draft-en-desktop.png`
(chưa có bản VI), `aa-1404/owner-review-policy-vi-desktop.png`.

---

## 4. PR-38 — Portal đại lý: theo vai trò và trang đầu cho đại lý (story dưới PR-23)

**Vì sao issue này:** mời thành viên và mật khẩu đầu tiên của CRM đã báo ở PR-38 hôm 11/12 (#10823); Quên mật khẩu là
phần tiếp. (PR-44 là M365/SMTP/lịch, không khớp.)

**Nội dung sẵn đăng (comment thứ 3):**

Cập nhật 12/12:

* **Quên mật khẩu ngay trong CRM:** đại lý có trang "Quên mật khẩu" riêng, cùng giao diện CRM: nhập email, nhận mã, đặt
  mật khẩu mới rồi đăng nhập.
* **Email mời an toàn hơn:** email mời, kể cả khi gửi lại, không còn kèm mật khẩu tạm; người được mời tự chọn mật khẩu
  trên trang mời.
* Thử tự động trọn vòng trên Dev: mời một thành viên → thành viên tự chọn mật khẩu và vào được đại lý sau 11 giây → dùng
  Quên mật khẩu đặt lại → đăng nhập được.


**Câu → bằng chứng:**

| Câu | Bằng chứng |
|---|---|
| Trang Quên mật khẩu riêng của CRM | `/auth/forgot` 200 sau deploy (checklist S312 06:50); ADR 0006f A2 (root #1265 65dfbc99) |
| Email mời không kèm mật khẩu tạm | ADR 0006f A2 ("a re-issued invitation never e-mails a Cognito temporary password"); Partner #547 merged f7fd4061 |
| Trọn vòng: mời → hoạt động 11 s, đặt lại → đăng nhập | `aa-1276/e2e-invite-run.md` (run 48969867725 success: first_password chosen, invite→active 11 s, reset signed_in). |

**Ảnh:** không có ảnh trang Quên mật khẩu trong thư mục bằng chứng → bỏ dòng "Ảnh:" khi đăng.

---

## Không đăng hôm nay (đề xuất)

| Việc | Đề xuất |
|---|---|
| Thẻ "deploy đỏ không do code" trên trang Delivery (mọi app < 5 %) | Không lên Jira: việc kỹ thuật của tech lead (luật 9). |
| Diễn tập yêu cầu dữ liệu của khách du lịch (DRY RUN qua TripPlanner, Booking, CIS: 11 dòng của khách thử, 0 thay đổi) | Không comment riêng (PR-27 là epic, không nhận comment tiến độ; không có story bảo vệ dữ liệu). Đưa một dòng vào báo cáo tuần thứ Sáu 18/12, mục "An toàn". Bằng chứng: `dsar-drill/README.md`, `dsar-drill/lookup.txt`, `dsar-drill/cis_dry_run.json`. |
| PR-44 (CRM M365/SMTP/lịch) | Không có thay đổi ship → không comment. |
| PR-23, PR-25, PR-26 (epic) | Không comment (epic không nhận comment tiến độ). |

## Issue mở do người khác cập nhật từ 11/12

| Issue | Ai, khi nào | Nội dung | Đề xuất (một dòng) |
|---|---|---|---|
| CON-44 "Photo folder" | Thi Quynh Trang Tran, tạo 11/12 12:54, cập nhật 13:04 ICT; chưa giao ai, 0 comment | 12 link thư mục Drive ảnh theo nước (11 nước), tên file theo địa danh | Không comment trên CON (bảng nội dung của đội AA, chưa có gì ship); xin Nghiệp duyệt tạo 1 issue Linear "đưa danh sách thư mục Drive ra cấu hình + thêm Pakistan/Lào/Nepal + ghép ảnh kho phẳng theo địa danh" (chi tiết `.tmp-session/S312/con44-answer.md`); lời nhắn cho Trang (quy ước thư mục, ảnh trùng/sai nước, nguồn bản quyền) Nghiệp nói trực tiếp, không qua Jira. |

Không issue mở nào khác có cập nhật của người khác từ 11/12 (CON-43 của Trang cập nhật 10/12, ngoài cửa sổ).

## Trạng thái đăng

- Chưa đăng. Chờ Nghiệp duyệt từng mục (PR-41, PR-42, PR-37, PR-38). Hai chỗ cần bổ sung bằng chứng trước khi đăng:
  dòng giới hạn chi phí AI (PR-37) và lần chạy tự động mời/đặt lại mật khẩu + ảnh (PR-38).
- Sau khi đăng: ghi comment id vào file này, chép bản lưu sang `docs/audits/2026-12-12-S312-session/jira-drafts.md`
  (không chứa account ID, secret hay link Drive riêng).
