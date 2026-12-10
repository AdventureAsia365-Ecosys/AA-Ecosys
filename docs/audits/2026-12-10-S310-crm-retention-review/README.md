# Thời hạn thùng rác CRM: 7 ngày có đúng luật không, có quá ngắn không (S310)

Ngày soạn: 10/12/2026. Người đọc: tech lead. Phạm vi: AA-Partner CRM (`api/app/lifecycle/`), bảng DM-7.1
(`docs/architecture/data-standards/02-data-management.md`), DPA v0.8 và Annex 1.

> **Đây không phải tư vấn pháp lý.** Bản này tổng hợp văn bản luật và tài liệu nhà cung cấp để tech lead ra quyết định
> kỹ thuật. Trước khi có đại lý trả tiền / lên prod, luật sư cần xác nhận phần "bản ghi nào là chứng từ phải giữ bao lâu"
> (mục 3 và 6) và hai điểm mở ở mục 7.6. Mỗi khẳng định pháp lý có ghi điều khoản và nguồn; nguồn **thứ cấp** (bản dịch,
> bài tóm tắt của hãng luật/kiểm toán, trang mirror) được ghi rõ là thứ cấp. Điểm chưa kiểm được ghi là **chưa kiểm chứng**.

**Quyết định của tech lead (S310, 10/12/2026):** mặc định thùng rác CRM 7 → **30 ngày**, chủ đại lý chọn **7–30 ngày**
(setting `crm.agency_defaults.trash_days = 30`, `trash_days_min = 7`, `trash_days_max` giữ 30; tech lead đổi trong CIS
admin). Xoá theo yêu cầu chủ thể dữ liệu và xoá khi offboarding vẫn bỏ qua thùng rác. Bản ghi kế toán không được rời hệ
thống qua thùng rác: AA-1398 (chưa làm). Tài liệu gốc đã sửa theo: DM-7.1 (data standards v1.27, ADR 0008 Amendment
S310), DPA Annex 1 v0.7, CRM runbook (EN + VI). Phần app (seed setting, default cột, chữ trên UI) là việc nối tiếp.

---

## 1. Trả lời ngắn

1. **Đúng luật.** Không văn bản nào của Việt Nam (Luật 91/2025/QH15, Nghị định 356/2025/NĐ-CP, Nghị định 330/2026/NĐ-CP)
   hay GDPR / PDPA Thái / PDPA Singapore đặt số ngày tối thiểu hay tối đa cho thùng rác. 7 ngày rồi xoá cứng là hợp pháp.
2. **Có quá ngắn, nhưng là về vận hành, không phải về luật.** 7 ngày là mức thấp nhất thị trường (chỉ Tern dùng 7; phổ
   biến là 30, HubSpot/Freshsales 90). Đại lý có thể không kịp phát hiện một lần xoá nhầm; mất dữ liệu cá nhân là hành vi
   bị cấm (Luật 91 Điều 7 khoản 7).
3. **Rủi ro pháp lý thật nằm chỗ khác:** thùng rác hiện là đường xoá được **chứng từ kế toán** (hoá đơn đã đánh số nhưng
   chưa thanh toán, hoá đơn huỷ/hết hạn, hoá đơn nhà cung cấp). Luật Kế toán cấm huỷ chứng từ trước 5–10 năm. Kéo dài
   thùng rác lên 30 hay 90 ngày **không** sửa được lỗ này.
4. **Khuyến nghị:** mặc định **30 ngày** (đúng trần DB hiện tại 1–30), đại lý chỉnh trong **7–30 ngày**; chưa lên 90.
   Chặn xoá / tách lưu riêng bản ghi kế toán (cuối năm tài chính + 10 năm). Xoá theo yêu cầu chủ thể dữ liệu tiếp tục
   **bỏ qua thùng rác** (hạn luật 20 ngày, 30 ngày nếu qua bên xử lý).
5. **Lượt xoá thật đầu tiên:** duyệt được về mặt luật, **với một điều kiện**: chạy trước một truy vấn đọc (DRY RUN) xác
   nhận không mục nào sắp xoá kéo theo hoá đơn đã đánh số, hoá đơn nhà cung cấp, hoa hồng hay phí huỷ; nếu có thì đặt
   legal hold cho mục đó trước (chi tiết mục 6.4).

---

## 2. Bốn khái niệm cần tách bạch

| Khái niệm | Là gì | Ai kích hoạt | Hạn hiện tại | Luật nói gì |
|---|---|---|---|---|
| **Thùng rác (hoàn tác)** | Thành viên đại lý bấm Xoá → bản ghi bị ẩn (`deleted_at`, `purge_after`), còn khôi phục được; job `crm_lifecycle` hằng đêm xoá cứng khi hết hạn | Thành viên đại lý (quyết định thường ngày của bên kiểm soát) | 7 ngày (`crm.tenant_settings.trash_days`, DB cho 1–30) | Không có số ngày. Là "lưu trữ" phải có mục đích + có hạn + ghi vào chính sách (Luật 91 Đ.3 k.3; PDPC Singapore 18.11–18.12 coi "thùng rác chưa đổ" vẫn là đang lưu) |
| **Thời hạn lưu dữ liệu đang dùng** | Bản ghi đang sống được giữ bao lâu (khách hàng, chuyến, hoá đơn…) | Bên kiểm soát (đại lý) đặt; AA làm theo hợp đồng | Bảng DM-7.1 (vd. khách: tới khi đại lý xoá / rời; gợi ý lưu trữ sau 36 tháng — ước tính) | Lưu "trong thời gian phù hợp với mục đích xử lý, trừ khi luật có quy định khác" (Luật 91 Đ.3 k.3). "Luật khác" chính là Luật Kế toán (5/10 năm) |
| **Xoá theo yêu cầu (erasure)** | Chủ thể dữ liệu (khách du lịch) yêu cầu xoá; chủ đại lý chạy xoá qua `crm.erase_subject()` | Chủ thể dữ liệu → đại lý → AA hỗ trợ | Xoá cứng ngay, **bỏ qua thùng rác** (DM-7.1, `erase.py`) | Trả lời trong 2 ngày làm việc; xoá trong 20 ngày, 30 ngày nếu cần bên xử lý; gia hạn tối đa 1 lần 20 ngày (NĐ 356 Đ.5; phạt ở NĐ 330 Đ.44). GDPR: "không chậm trễ", tối đa 1 tháng (Đ.12(3), 17(1)) |
| **Backup** | Bản sao RDS tự động 14 ngày + bản sao hằng tuần sang vùng thứ hai (us-west-2, giữ 14 ngày, DPA v0.7) | Hạ tầng AA | DM-7.1: dữ liệu đã xoá rời mọi bản sao ≤ 30 ngày; DPA 11.3 ghi **35 ngày** | Không văn bản nào nói rõ backup có tính vào hạn 20/30 ngày hay không (xem mục 7.5) |

Hệ quả quan trọng nhất: **độ dài thùng rác chỉ áp vào lần xoá thường ngày của thành viên.** Nó không được phép làm chậm
một yêu cầu xoá của chủ thể dữ liệu. Thiết kế hiện tại đã đúng (erasure bỏ qua thùng rác) và phải giữ nguyên nếu tăng
thời hạn.

---

## 3. Luật Việt Nam (hiệu lực tại 10/12/2026)

**Văn bản nào đang có hiệu lực**

- Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15: hiệu lực từ 01/01/2026 (Đ.38 k.1); Đ.39 giữ hiệu lực các sự đồng ý và hồ
  sơ đánh giá tác động lập theo NĐ 13/2023. (Công báo, đã đọc bản gốc.)
- Nghị định 356/2025/NĐ-CP hướng dẫn Luật 91: hiệu lực 01/01/2026; Đ.42 chấm dứt hiệu lực NĐ 13/2023/NĐ-CP. Vì vậy quy
  tắc "xoá trong 72 giờ" của NĐ 13 Đ.16 **không còn áp dụng**. (Bản dịch LuatVietnam — thứ cấp; bản tiếng Việt trên
  thuvienphapluat không tải được.)
- Nghị định 330/2026/NĐ-CP xử phạt vi phạm hành chính về an ninh mạng và bảo vệ dữ liệu cá nhân: hiệu lực 19/08/2026
  (Đ.80). Mức phạt phần dữ liệu cá nhân là cho tổ chức; cá nhân bằng một nửa (Đ.7 k.1). (Công báo, đã đọc bản gốc.)
- Luật Kế toán 88/2015/QH13, bản hợp nhất trên Công báo số 172 ngày 31/03/2026 (đã gồm Luật 56/2024 và Luật Quản lý thuế
  108/2025); Đ.41 k.5 không đổi. Nghị định 174/2016/NĐ-CP vẫn là văn bản chi tiết thời hạn lưu (không tìm thấy nghị định
  thay thế).
- Hoá đơn điện tử: Nghị định 254/2026/NĐ-CP (hiệu lực 01/07/2026) thay NĐ 123/2020 và NĐ 70/2025 (nguồn thứ cấp: EY,
  einvoice.vn).
- Luật Quản lý thuế 108/2025/QH15 (hiệu lực 01/07/2026) thay Luật 38/2019.
- Luật An ninh mạng 116/2025/QH15 (hiệu lực 01/07/2026) và Nghị định 333/2026/NĐ-CP (hiệu lực 19/08/2026) (thứ cấp: EY).

**Bảng quy định áp vào CRM**

| Quy định | Điều khoản | Áp vào bản ghi nào | Hệ quả cho CRM |
|---|---|---|---|
| Hạn chế lưu trữ | Luật 91 Đ.3 k.3; phạt lưu quá mục đích 20–40 triệu đồng và buộc xoá "không thể khôi phục" (NĐ 330 Đ.39 k.1 điểm c, k.4 điểm a) | Mọi dữ liệu cá nhân, kể cả dòng trong thùng rác | Thùng rác phải có mục đích (hoàn tác) và trần rõ; 7 hay 30 ngày đều hợp lệ khi được ghi vào chính sách |
| Khi nào phải xoá | Luật 91 Đ.14 k.1: (a) chủ thể yêu cầu; (b) xong mục đích; (c) hết thời hạn lưu theo luật; (d) cơ quan có thẩm quyền quyết định; (đ) các bên thoả thuận; (e) luật khác yêu cầu | Lần xoá của thành viên = thoả thuận / lựa chọn của bên kiểm soát (b, đ) | Thùng rác rồi xoá cứng là hợp lệ |
| Khi được từ chối xoá | Luật 91 Đ.14 k.2 dẫn Đ.19 k.1: (a) bảo vệ tính mạng, sức khoẻ, quyền lợi hợp pháp; (b) tình trạng khẩn cấp, phòng chống tội phạm; (c) nhiệm vụ nhà nước; (d) thực hiện hợp đồng với chủ thể; (đ) trường hợp luật khác quy định. Không xoá được thì phải báo chủ thể (Đ.14 k.5) | Hoá đơn, thanh toán (luật kế toán → điểm đ); dữ liệu bị cơ quan nhà nước yêu cầu giữ (legal hold) | Khi đại lý từ chối xoá hoá đơn của khách, phải nói lý do cho khách (phạt NĐ 330 Đ.51 k.1 điểm a nếu không thông báo) |
| Xoá an toàn, chống khôi phục trái phép | Luật 91 Đ.14 k.3–4; phạt thiếu biện pháp chống khôi phục 10–30 triệu (NĐ 330 Đ.51 k.1 điểm c), cố ý khôi phục trái phép 50–60 triệu (Đ.51 k.3 điểm a) | Dòng bị xoá cứng, bản backup | Liên quan tới restore PITR (mục 7.5) |
| Hạn xoá theo yêu cầu | NĐ 356 Đ.5 (thứ cấp: bản dịch LuatVietnam): trả lời 2 ngày làm việc; xoá 20 ngày, 30 ngày nếu cần bên xử lý/bên thứ ba; gia hạn 1 lần ≤ 20 ngày. NĐ 330 Đ.44: không xoá đúng hạn 30–40 triệu (k.3 điểm c); không trả lời / không nêu lý do 10–20 triệu (k.1 điểm d–đ); bên xử lý không xoá đúng hạn bên kiểm soát đặt 20–30 triệu (k.2 điểm c) | Yêu cầu xoá của khách du lịch | 20/30 ngày không ghi là "ngày làm việc" nên hiểu là ngày lịch (cách hiểu, chưa có hướng dẫn). Thùng rác 30 ngày trên đường này sẽ chạm đúng giới hạn 30 ngày, 90 ngày thì vi phạm → erasure phải bỏ qua thùng rác |
| Vai trò kiểm soát / xử lý | Luật 91 Đ.2 k.7–9; bên xử lý chỉ xử lý theo hợp đồng (Đ.37 k.2 điểm a–b) | Đại lý = bên kiểm soát, AA = bên xử lý (DPA 1.3, ADR 0019) | Thời hạn thùng rác phải được ghi trong DPA như chỉ dẫn của đại lý, và chủ đại lý chỉnh được (`tenant_settings.trash_days`). Nếu AA tự đặt thời hạn vì mục đích riêng thì có nguy cơ thành "bên kiểm soát và xử lý" (cách hiểu; luật sư mục C2/C13 đang mở) |
| Chính sách lưu, xoá, huỷ phải có văn bản | NĐ 356 Đ.12 (dữ liệu trên điện toán đám mây: hợp đồng phải có lưu trữ và xoá — k.2 điểm đ; mã hoá — k.4; thứ cấp); NĐ 330 Đ.69 k.1 điểm d phạt thiếu chính sách lưu/xoá/huỷ 20–50 triệu, k.2 điểm b phạt thiếu mã hoá lưu trữ/đường truyền 50–70 triệu; biện pháp khắc phục gồm công khai chính sách (k.5 điểm a) | Toàn CRM | Con số thùng rác phải nằm trong DM-7.1 + DPA Annex 1 (hiện ghi "Deleted items: 7 days in the trash", dòng 77). Đổi số thì đổi cả hai |
| Bên xử lý khi hết hợp đồng | NĐ 330 Đ.51 k.2 điểm c: bên xử lý không xoá hoặc trả lại dữ liệu khi hợp đồng kết thúc, 30–50 triệu; NĐ 356 Đ.7 k.1 điểm c: thoả thuận phải ghi thời hạn xử lý và yêu cầu xoá/huỷ (thứ cấp) | Offboarding (cửa sổ 90 ngày, DPA 11) | Offboarding bỏ qua thùng rác là đúng; AA phải giữ đúng 90 ngày đã cam kết |
| Dữ liệu nhạy cảm | NĐ 356 Đ.4 k.1: tình trạng sức khoẻ (điểm d), ảnh CMND/CCCD (điểm i); số hộ chiếu là dữ liệu cơ bản (Đ.3 k.7) (thứ cấp); dữ liệu sức khoẻ cần đồng ý trừ trường hợp Đ.19 k.1 (Luật 91 Đ.26 k.1 điểm a) | `crm.traveler_health`, tài liệu passport_scan | Không có thời hạn lưu riêng cho dữ liệu nhạy cảm. Ảnh hộ chiếu không được liệt kê; đối xử như nhạy cảm là cách thận trọng |
| Cấm làm mất dữ liệu | Luật 91 Đ.7 k.7 (cấm "chiếm đoạt, cố ý làm lộ, làm mất" dữ liệu cá nhân); trần phạt khác 3 tỷ đồng cho tổ chức (Đ.8 k.5) | Lần xoá nhầm / xoá phá hoại của thành viên | Lý lẽ **vận hành** cho thùng rác đủ dài để đại lý kịp phát hiện |
| Cấm huỷ chứng từ kế toán trước hạn | Luật Kế toán Đ.13 k.4 (Công báo 172/2026, bản gốc) | Hoá đơn đã phát hành, thanh toán đã ghi, hoá đơn nhà cung cấp, hoa hồng đã nhận | Nghĩa vụ của **đại lý** (đơn vị kế toán). CRM hiện để đại lý vô tình vi phạm (mục 6.3) |
| Thời hạn lưu chứng từ | Luật Kế toán Đ.41 k.5: (a) ≥ 5 năm cho tài liệu dùng cho quản lý, chứng từ không dùng trực tiếp ghi sổ; (b) ≥ 10 năm cho chứng từ dùng trực tiếp ghi sổ và lập báo cáo tài chính, sổ kế toán, báo cáo tài chính năm; (c) vĩnh viễn cho tài liệu có giá trị lịch sử. NĐ 174/2016 Đ.12, Đ.13 k.1; thời hạn tính từ **kết thúc năm tài chính** (Đ.15 k.1) (trang mirror thứ cấp; Bộ Tài chính trả lời áp dụng năm 2025) | Hoá đơn phát hành 2026 → giữ tới ít nhất hết năm tài chính 2036 | Bản ghi tiền cần `retain_until` riêng, không đi theo chuyến |
| Định nghĩa chứng từ | Luật Kế toán Đ.3 k.3, Đ.17, Đ.18 k.6 (chứng từ điện tử phải tra cứu được suốt thời hạn lưu) | Hoá đơn **nháp** không phải chứng từ (chưa có nghiệp vụ hoàn thành); hoá đơn đã đánh số mà đại lý ghi doanh thu/phải thu là chứng từ | Ranh giới hợp lý: `draft` xoá được, mọi trạng thái khác phải giữ. Việc đại lý ghi sổ từ hoá đơn CRM hay từ hoá đơn điện tử riêng là do kế toán đại lý xác nhận |
| Tên người mua trên chứng từ | Luật Kế toán Đ.16 k.1 điểm d (tên, địa chỉ bên nhận) bị bãi bỏ từ 01/01/2025 bởi Luật 56/2024 Đ.2 k.9 | Hoá đơn giữ lại sau khi khách bị xoá | Chứng từ vẫn hợp lệ dù không còn tên khách. Nhưng hoá đơn CRM đọc tên người mua lúc hiển thị (crm-024), nên giữ hoá đơn thì nên chụp sẵn tối thiểu thông tin người mua |
| Hoá đơn điện tử | NĐ 254/2026 Đ.5: lưu "đúng và đủ thời hạn theo quy định của pháp luật kế toán" (thứ cấp: einvoice.vn, EY) | Chủ yếu hoá đơn GTGT đại lý xuất qua nhà cung cấp hoá đơn điện tử riêng, không qua CRM | Nếu đại lý dùng hoá đơn CRM như hoá đơn bán hàng, giữ cùng thời hạn |
| Thuế | Luật 108/2025: khai bổ sung trong 5 năm (thứ cấp: KPMG). Thời hiệu xử phạt thuế 2/5 năm: **chưa kiểm chứng** | Chi phí nhà cung cấp, hoá đơn, thanh toán | Không dài hơn 10 năm của kế toán; xác nhận chứng từ phụ phải sống ≥ 5 năm |
| Luật Du lịch | Luật 09/2017/QH14 Đ.39 k.2–3 (hợp đồng lữ hành bằng văn bản, nội dung bắt buộc); Đ.37 k.1 điểm h (lưu hồ sơ "theo quy định của pháp luật", lữ hành quốc tế áp qua Đ.37 k.2) (mirror thứ cấp; sửa đổi 2025–2026 chưa kiểm) | Báo giá đã chấp nhận, điều khoản đã đồng ý, chữ ký, `crm.agreement_doc` | Không tự đặt thời hạn; dẫn về luật kế toán và luật khác. **Không tìm thấy** quy định buộc giữ hồ sơ khách, hộ chiếu, sức khoẻ một thời gian tối thiểu (kết luận phủ định, độ tin thấp) |
| Thời hiệu khởi kiện (lý do giữ bằng chứng, không phải nghĩa vụ giữ) | Bộ luật Dân sự 2015 Đ.429: 3 năm từ ngày biết hoặc phải biết quyền lợi bị xâm phạm; Đ.588: 3 năm bồi thường ngoài hợp đồng; Luật Thương mại Đ.319: 2 năm (trừ khiếu nại chất lượng hàng hoá) (thứ cấp: Tạp chí Toà án) | Bằng chứng ký kết, huỷ chuyến, hoàn tiền; dòng B2B với AA | Khớp quy tắc hiện có "kết thúc chuyến + 3 năm" cho `signature_event` / `terms_acceptance`. Lưu ý thời hiệu có thể bắt đầu muộn hơn ngày kết thúc chuyến |
| An ninh mạng | NĐ 333/2026 Đ.20 k.1: lưu dữ liệu ≥ 24 tháng (EY hiểu là áp cho doanh nghiệp nước ngoài sau khi có quyết định của Bộ trưởng — tức kích hoạt theo yêu cầu); Đ.20 k.3: log hệ thống ≥ 12 tháng; Đ.19: lưu trữ tại Việt Nam (thứ cấp: EY) | Log, `crm.audit_event` | Không cấm xoá bản ghi CRM. Log 12 tháng đã đạt bằng `audit_event` (12 tháng DB + lưu trữ 84 tháng) mà thùng rác không chạm tới. Quy định lưu trữ tại Việt Nam với AA (host ở us-west-1) là điểm riêng nên hỏi luật sư |
| Phạt huỷ chứng từ kế toán trước hạn | NĐ 41/2018 Đ.15 (sửa bởi NĐ 102/2021 và NĐ 132/2026) | Đại lý | **Chưa kiểm chứng** khoản và mức phạt; chỉ biết có chế tài |

---

## 4. Luật nước ngoài liên quan

| Chế độ | Có áp không | Thùng rác | Xoá theo yêu cầu | Nguồn |
|---|---|---|---|---|
| **GDPR (EU)** | Áp cho đại lý nhắm tới người đang ở EU khi chào bán, và cho khách hàng là công ty EU dùng CRM (AA bị ràng buộc gián tiếp qua hợp đồng Đ.28(3)). **Không** tự động áp chỉ vì đại lý Việt Nam phục vụ khách là cư dân EU (EDPB Guidelines 3/2018, tr.11, 15–16, Ví dụ 10–11). Thiết kế theo GDPR là mẫu số chung an toàn | Đ.5(1)(e) hạn chế lưu trữ, không số ngày; Recital 39: bên kiểm soát đặt hạn xoá. Đ.32(1)(b)–(c) đòi khả năng khôi phục kịp thời; Đ.4(12) coi "phá huỷ, làm mất do vô ý" là vi phạm dữ liệu → có lý do bảo mật cho một cửa sổ hoàn tác | Đ.17(1) "không chậm trễ không cần thiết"; Đ.12(3) trả lời trong 1 tháng (gia hạn thêm 2 tháng nếu phức tạp). Bước xác nhận danh tính đặt **trước** khi xoá (Đ.12(6)), không phải giữ bản khôi phục sau. Ngoại lệ Đ.17(3)(b) chỉ cho nghĩa vụ theo luật EU/nước thành viên — nghĩa vụ kế toán Việt Nam phải dựa vào căn cứ khác như Đ.17(3)(e) (điểm cho luật sư). Bên xử lý xoá hoặc trả dữ liệu khi hết dịch vụ (Đ.28(3)(g)) | eur-lex (bản chính thức) |
| **EDPB — báo cáo CEF 2025 về quyền xoá** (thông qua 10/02/2026) | Hướng dẫn thực thi | Nêu như "giải pháp đáng chú ý": hết hạn lưu, chuyển dữ liệu ra khỏi tầm truy cập của nhân viên và xoá vĩnh viễn **một tháng sau** (về xoá thường kỳ, không phải yêu cầu xoá) | Backup: không nhất thiết sửa backup, nhưng phải có quy trình theo dõi yêu cầu xoá và áp lại trên hệ thống đã khôi phục; chứng minh được đã xoá (mục 4.2.6, tr.20–21) | edpb.europa.eu (bản chính thức) |
| **PDPA Thái Lan** (B.E. 2562) | Áp khi chào bán cho người đang ở Thái Lan (s.5 đoạn 2) | Không số ngày; s.37(3) đòi hệ thống xoá khi hết thời hạn lưu | s.33 quyền xoá. Tiêu chí của PDPC (Công báo 13/08/2024, hiệu lực 11/11/2024): xử lý trong 90 ngày, **gồm cả bản sao và backup**; chưa xoá kịp thì phải làm dữ liệu "khó thu thập, sử dụng, tiết lộ" (thứ cấp: Tilleke & Gibbins). Chỉ một số điều khoản áp cho xoá thường kỳ s.37(3) | Bản dịch không chính thức KMUTT; Tilleke (thứ cấp) |
| **PDPA Singapore** | AA là "data intermediary": bị ràng buộc trực tiếp bởi s.24 (bảo vệ) và s.25 (hạn chế lưu trữ) theo s.4(2); từ sửa đổi 2020 còn s.26C(3)(a), s.26E | s.25: ngừng lưu "ngay khi hợp lý". Hướng dẫn PDPC ch.18: dữ liệu lưu trữ/giới hạn truy cập vẫn tính là đang lưu (18.11); nêu thẳng ví dụ "thùng rác chưa đổ" (18.12); nên có chính sách lưu và giải thích thời hạn dài (18.8) | Không có quyền xoá kiểu GDPR; rút đồng ý → s.25 dẫn tới xoá | pdpc.gov.sg (chính thức, bản 2019; đã có bản hợp nhất 17/05/2022 — cần đối chiếu câu chữ hiện hành) |
| **Australia — Privacy Act 1988, APP 11.2** | Áp khi có "Australian link" (s.5B); doanh nghiệp nhỏ (doanh thu ≤ 3 triệu AUD) có thể được miễn | Hết cần thì huỷ hoặc khử định danh; không số ngày | Không có quyền xoá chung (APP 13 là sửa) | **Chưa kiểm chứng** (trang OAIC, legislation.gov.au không tải được) |

Kết luận phần nước ngoài: không chế độ nào cấm 7 ngày, cũng không chế độ nào cấm 30 ngày, với điều kiện dòng trong thùng
rác bị ẩn và không dùng vào việc khác, có trần, được ghi trong bảng lưu trữ và DPA, và yêu cầu xoá bỏ qua thùng rác.

---

## 5. Thông lệ ngành (tài liệu nhà cung cấp, truy cập 10/12/2026)

| Sản phẩm | Thùng rác | Đổi được thời hạn? | Xoá sớm / xoá theo quyền riêng tư | Nguồn |
|---|---|---|---|---|
| Salesforce | 15 ngày | Không (gia hạn 30 ngày cho Classic chỉ thấy ở blog bên thứ ba — chưa kiểm chứng) | "Empty Recycle Bin" (quyền Modify All Data); Bulk API hard delete bỏ qua thùng rác | help.salesforce.com |
| HubSpot | 90 ngày | Không | Xoá vĩnh viễn ("GDPR delete" trước đây) **không vào thùng rác**, xoá hẳn trong ≤ 30 ngày | knowledge.hubspot.com |
| Zoho CRM | 60 ngày | Không nêu | Xoá tay trong thùng rác | help.zoho.com |
| Pipedrive | 30 ngày | Không | Không mô tả | support.pipedrive.com |
| Freshsales | 90 ngày | Không nêu | "Forget" xoá vĩnh viễn | crmsupport.freshworks.com |
| Bitrix24 CRM | 30 ngày (dài hơn nếu > 100 lần xoá/ngày) | Không; tắt được theo loại | Chỉ admin | helpdesk.bitrix24.com |
| monday.com | 30 ngày | Không | "Delete permanently" | support.monday.com |
| Dynamics 365 / Dataverse | 1–90 ngày do admin đặt; mặc định tắt | **Có** | "Delete all records" | learn.microsoft.com |
| SharePoint / OneDrive | 93 ngày (2 tầng) | Không (Purview chỉ kéo dài) | Admin site; hold chặn xoá | support.microsoft.com, learn.microsoft.com |
| Exchange Online | 14 ngày mặc định | Có, tới 30 ngày; dài hơn dùng Litigation Hold | — | learn.microsoft.com |
| Google Drive | 30 ngày + 25 ngày admin khôi phục | Không | Người dùng tự đổ; Vault hold giữ lâu hơn | support.google.com |
| Odoo | Không có thùng rác; dùng lưu trữ (trường `active`) | — | — | odoo.com (ORM); diễn đàn (thứ cấp) |
| Tern (nền tảng cho đại lý du lịch) | **7 ngày**, sau đó hỗ trợ cũng không khôi phục được | Không | Admin đại lý | help.tern.travel |

Nhận xét: 7 ngày là mức thấp nhất; 30 ngày là con số phổ biến nhất; Dataverse là mô hình gần nhất với AA (admin tự
chỉnh trong khoảng). Mẫu chung của ngành trùng với thiết kế AA: xoá theo quyền riêng tư bỏ qua thùng rác, legal hold
chặn việc xoá, admin có thể xoá sớm. Google Cloud mô tả backup theo kiểu "dữ liệu đã xoá không vào backup mới, backup cũ
hết hạn theo chu kỳ" (docs.cloud.google.com) — đây là cách nên mô tả backup RDS của AA cho đại lý.

---

## 6. Bản đồ dữ liệu CRM thật (đọc code, chưa chạy thử trên Dev)

### 6.1 Cái gì vào thùng rác, cái gì bị xoá kèm

- **8 loại vào được thùng rác** (`app/lifecycle/trash.py`): `trip`, `traveler` (chỉ owner), `task`, `note`, `document`,
  `booking_line` (chỉ dòng planning), `agency_supplier` (khi không còn dòng sống / chi phí khởi hành nào dùng), và
  `traveler_relation`. Xoá = đặt `deleted_at`, `deleted_by`, `purge_after = now() + trash_days`.
- **Job đêm** `crm_lifecycle` (`job.py`): theo thứ tự relation → task → note → document → booking_line → trip → traveler →
  agency_supplier, tối đa 500 mục/loại/đại lý/lượt, mỗi mục qua `crm.erase_subject` trong savepoint riêng; hold hoặc
  delete block giữ lại mục đó. `LIFECYCLE_DRY_RUN` chỉ đếm.
- **Hoá đơn, thanh toán, hoá đơn nhà cung cấp, payment session không tự vào thùng rác**, nhưng bị xoá cứng **kèm chuyến**
  khi chuyến bị purge: `refund_request`, `payment`, `invoice_line`, `invoice`, `payment_schedule`, proposal, signature
  request, `booking_line_money`, `booking_line`, document (cả object S3), note, task… (`038_crm_workflows_tasks.sql`
  phạm vi trip); và qua FK cascade: `cancellation_charge`, `supplier_bill_line` (qua booking_line), `payment_session`
  (qua invoice), `partner_commission`, visa, rooming. Chỉ giữ `terms_acceptance` và `signature_event` (tới kết thúc
  chuyến + 3 năm).

### 6.2 Phân loại theo tính chất

| Nhóm | Bảng | Quy tắc pháp lý | Đường xoá hiện tại |
|---|---|---|---|
| **Chứng từ kế toán (phải giữ 5–10 năm)** | `crm.invoice` (trạng thái khác `draft`) + `invoice_line`; `crm.payment` đã ghi; `crm.refund_request` đã thực hiện; `crm.supplier_bill` + `supplier_bill_line`; `crm.partner_commission` đã nhận | Luật Kế toán Đ.13 k.4, Đ.41 k.5; NĐ 174 Đ.12, 13, 15 | **Đi theo chuyến / nhà cung cấp** → xoá được sau 7 ngày (lỗ hổng, 6.3) |
| **Bằng chứng hợp đồng** | `terms_acceptance`, `signature_event` (đã được giữ tới kết thúc chuyến + 3 năm); `agreement_doc`; báo giá đã chấp nhận; tài liệu `terms_pdf`, `waiver_pdf` tải lên | Luật Du lịch Đ.39; BLDS Đ.429 (3 năm) | Hai bảng đầu được giữ; **PDF hợp đồng tải lên dạng document thì không** — xoá sau 7 ngày như mọi document |
| **Dữ liệu cá nhân / nhạy cảm** | `crm.traveler` (tên, liên lạc mã hoá), `traveler_health`, `document` (scan hộ chiếu), `consent`, `traveler_profile`, `trip_party`, `profile_history`, quan hệ, hội thoại | Hạn chế lưu trữ; không có hạn tối thiểu | Thùng rác ngắn là phía an toàn; erasure xoá ngay |
| **Dữ liệu công việc** | task, note (chữ tự do, có thể chứa dữ liệu cá nhân), danh bạ nhà cung cấp, dòng booking planning (báo giá, chưa có tiền) | Không có nghĩa vụ lưu | Thùng rác bình thường |

### 6.3 Rủi ro hiện tại (lỗ hổng code)

1. **Hoá đơn đã đánh số nhưng chưa trả.** `crm.trip_delete_blockers` (`010_crm_data_lifecycle.sql`, chưa bao giờ định
   nghĩa lại) chỉ chặn xoá chuyến khi hoá đơn ở `payment_claimed`, `paid`, `paid_unfulfillable`, hoặc thanh toán
   `succeeded` / `refunded` (cùng chữ ký, hoa hồng đã claim/nhận, dòng AA held/confirmed). Hoá đơn `open`, `void`,
   `expired` **không chặn**. 7 ngày sau, purge chuyến xoá hoá đơn, dòng hoá đơn, thanh toán chưa thành công, yêu cầu hoàn
   tiền → dãy số hoá đơn liên tục (`crm.invoice_sequence`) bị thủng lỗ. Một hoá đơn đã phát hành mà đại lý ghi phải thu là
   chứng từ 10 năm.
2. **Hoá đơn nhà cung cấp.** `crm.supplier_bill` không nằm trong bất kỳ kiểm tra nào: FK `ON DELETE CASCADE` từ
   `agency_supplier`; `supplier_bill_line` cascade từ `booking_line`. Chuỗi "dòng planning có bill → xoá dòng → xoá nhà
   cung cấp" chưa được thử trên UI (độ tin trung bình–cao).
3. **Tài liệu hợp đồng.** Document mọi loại (`terms_pdf`, `waiver_pdf`, `invoice_pdf`, `confirmation_pdf`…) đều vào thùng
   rác được; chỉ legal hold chặn.
4. **Tài liệu nói một đằng, code làm một nẻo.** DM-7.1 (dòng 430) và DPA Annex 1 ghi hoá đơn và thanh toán "được giữ
   trong thời hạn luật định, kể cả qua yêu cầu xoá". Trong code (`rules.py` dòng 79, `accounting_records` `with_parent`)
   chúng chỉ được giữ **chừng nào chuyến còn bị chặn xoá**; không có gì giữ chúng độc lập.
5. **Offboarding** xoá mọi hoá đơn, thanh toán. Chấp nhận được vì nghĩa vụ Đ.41 thuộc đại lý, **với điều kiện** đại lý đã
   nhận bản xuất đầy đủ, dùng được (hoá đơn, thanh toán, hoá đơn nhà cung cấp) và được báo bằng văn bản là phải tự giữ
   10 năm.
6. **Erasure của một khách đang nằm trong thùng rác**: chưa kiểm trong code là có xoá ngay các mục trong thùng rác của
   khách đó hay phải chờ `purge_after`.
7. **Restore PITR**: `docs/ops/runbooks/restore-rds-pitr.md` không có bước áp lại các lần xoá/erasure đã chạy sau mốc
   khôi phục (grep không thấy "erase"). Khôi phục về thời điểm trước một lần xoá sẽ đưa dữ liệu đã xoá trở lại — đúng
   tình huống NĐ 330 Đ.51 và báo cáo EDPB cảnh báo.

### 6.4 Lượt xoá thật đầu tiên

- `purge_after` được đóng dấu lúc xoá, và restore từ chối khi `purge_after` đã qua (409 `trash_window_passed`), **kể cả
  khi job đang DRY RUN**. Vì vậy các mục đã đếm ngày 09/12 (122 chuyến, 124 khách, 1 dòng, 69 nhà cung cấp) **đã không
  khôi phục được từ UI**; đổi thời hạn bây giờ không cứu chúng, chỉ legal hold hoặc run-script đẩy `purge_after` mới cứu.
- 69 nhà cung cấp có thể phần lớn do migration crm-080 tự đưa vào thùng rác (`deleted_by = 'migration:crm-080'`) — **chưa
  kiểm chứng** với DB.
- Điều kiện trước khi tắt DRY RUN: một truy vấn đọc (DB Migrate `run-script` chế độ đọc, hoặc ECS exec với `DATABASE_URL`
  của app) đếm, trong các mục đến hạn: chuyến có hoá đơn trạng thái khác `draft`, có `supplier_bill`,
  `partner_commission`, `cancellation_charge`; nhà cung cấp có `supplier_bill`. Kết quả 0 → chạy thật an toàn về mặt
  này. Khác 0 → đặt legal hold (hoặc khôi phục bằng run-script) cho đúng các mục đó trước.

---

## 7. Khuyến nghị cụ thể

### 7.1 Thùng rác

| Tham số | Hiện tại | Khuyến nghị | Lý do |
|---|---|---|---|
| Mặc định (`crm.agency_defaults.trash_days`) | 7 | **30** | Phổ biến nhất ngành; trùng trần DB hiện có (không cần migration); vẫn dưới các mốc 20/30 ngày vì erasure không đi qua thùng rác |
| Khoảng đại lý chỉnh (`trash_days_min` / `trash_days_max`) | 1–30 | **7–30** | Dưới 7 ngày gần như không còn tác dụng hoàn tác; đại lý muốn xoá ngay dữ liệu nhạy cảm thì dùng đường erasure (bỏ qua thùng rác) |
| 90 ngày | Không cho (CHECK 1–30) | **Chưa làm** | Cần migration crm mới (nới CHECK + registry), sửa DM-7.1 và DPA Annex 1; dữ liệu nhạy cảm nằm lâu hơn sau khi đại lý đã quyết xoá; Singapore coi là "đang lưu". Chỉ cân nhắc nếu đại lý thật sự yêu cầu |
| Dùng dòng trong thùng rác | Ẩn khỏi danh sách | Giữ nguyên: không tìm kiếm, AI, chiến dịch, xuất dữ liệu | Điều kiện để thùng rác dài hơn vẫn hợp lệ (mục đích duy nhất: hoàn tác hoặc xoá) |

### 7.2 Bản ghi kế toán và hợp đồng: không bao giờ đi qua thùng rác

1. **Mở rộng delete block** (`crm.trip_delete_blockers` + kiểm tra mới cho `agency_supplier` và `booking_line`): chặn khi
   có hoá đơn trạng thái khác `draft`, thanh toán đã ghi hoặc hoàn tiền đã thực hiện, `supplier_bill` bất kỳ trạng thái,
   hoa hồng đã ghi nhận, phí huỷ. UI đưa ra "Huỷ chuyến / Lưu trữ" thay cho "Xoá".
2. **Tách vòng đời bản ghi tiền khỏi chuyến**: cột `retain_until` = 31/12 của năm tài chính + 10 năm (theo mẫu
   `booking.retired_b2c_record` của Booking); purge chuyến / erasure khách để lại các dòng này với dữ liệu tối thiểu.
   Chụp sẵn thông tin người mua tối thiểu lên hoá đơn lúc phát hành để hoá đơn còn đọc được sau khi khách bị xoá.
3. **Tài liệu hợp đồng**: document loại `terms_pdf`, `waiver_pdf` gắn với chuyến có chữ ký hoặc báo giá đã chấp nhận
   theo quy tắc "kết thúc chuyến + 3 năm" như `signature_event`; `invoice_pdf` theo quy tắc kế toán.
4. **Offboarding**: ghi nhận đại lý đã nhận bản xuất kế toán đầy đủ và thông báo bằng văn bản nghĩa vụ tự giữ 10 năm.
5. **Sửa DM-7.1 dòng 430 và DPA Annex 1** cho khớp code sau khi sửa (hoặc ngay bây giờ ghi rõ giới hạn hiện tại). Thêm vào
   DPA câu: thùng rác CRM không phải kho lưu trữ kế toán.

### 7.3 Xoá theo yêu cầu

- Giữ nguyên: erasure và offboarding **bỏ qua thùng rác**; bước xác nhận đặt trước (dry run, xác minh danh tính), không
  đặt sau.
- Đảm bảo erasure một khách xoá ngay cả các mục của khách đó đang nằm trong thùng rác (6.3 điểm 6; viết test).
- Mục tiêu nội bộ: xong trong vài ngày, xa dưới 20 ngày; trả lời khách/đại lý trong 2 ngày làm việc. Khi từ chối xoá hoá
  đơn vì luật kế toán, biên nhận phải nêu lý do (Luật 91 Đ.14 k.5).

### 7.4 Backup

- Hiện tại: RDS 14 ngày + bản sao tuần ở us-west-2 14 ngày; DM-7.1 hứa ≤ 30 ngày, DPA 11.3 hứa 35 ngày.
- Thêm vào `restore-rds-pitr.md` bước bắt buộc: sau mọi restore, phát lại các erasure và purge đã chạy sau mốc khôi phục
  (từ `crm.erasure_request`, `crm.lifecycle_run`), trước khi mở cho người dùng. Đây là khuyến nghị trực tiếp của EDPB và
  là biện pháp "chống khôi phục trái phép" theo Luật 91 Đ.14 k.3–4.
- Mô tả cho đại lý theo kiểu ngành: backup không bị sửa, dữ liệu đã xoá không vào backup mới, backup cũ hết hạn theo chu
  kỳ, được cô lập ("ngoài tầm sử dụng") trong thời gian đó.

### 7.5 Ai quyết, cần đổi gì

| Việc | Ai quyết | Thay đổi |
|---|---|---|
| Mặc định 7 → 30, khoảng 7–30 | Tech lead (đổi quyết định D2 / DM-7.1 dòng 432) | Đổi setting nền tảng `crm.agency_defaults.trash_days` (maker-checker) và `trash_days_min`; **thêm run-script** cập nhật các dòng `crm.tenant_settings` đã có (mặc định nền tảng không chạm tới đại lý đã có dòng; một số đường tạo dòng dùng `DEFAULT VALUES` = 7 của cột → cân nhắc migration đổi default cột); sửa DM-7.1 + DPA Annex 1 dòng 77; các mục đã trong thùng rác giữ `purge_after` cũ |
| Thời hạn riêng của từng đại lý | Chủ đại lý | Đã có (`PATCH /lifecycle/settings`, chỉ owner) |
| Delete block + `retain_until` cho bản ghi tiền | Tech lead (PR migration crm → review độc lập theo quy trình) | Migration crm mới + code `rules.py`, `trash.py`, `suppliers.py`; test |
| Bước replay erasure sau restore | Tech lead | Sửa runbook + (tuỳ chọn) script |
| Bản ghi nào là chứng từ 5 hay 10 năm; đại lý ghi sổ từ hoá đơn CRM hay hoá đơn điện tử | Kế toán đại lý + luật sư | Ghi vào DPA / hướng dẫn đại lý |
| Lượt xoá thật đầu tiên | Tech lead (đã duyệt) | Kèm điều kiện DRY RUN ở 6.4 |

### 7.6 Hai điểm mở cho luật sư (ngoài thùng rác)

1. **Backup 35 ngày (DPA 11.3, mục C8) so với hạn xoá 20/30 ngày.** Không văn bản nào nói backup có tính vào hạn. Lập
   luận được nếu backup bị cô lập, ngoài tầm sử dụng và xoá lại trước mọi restore; nếu luật sư không chấp nhận thì phải đưa
   giới hạn backup xuống dưới 30 ngày (hoặc 20).
2. **Giấy chứng nhận "kinh doanh dịch vụ xử lý dữ liệu cá nhân".** NĐ 330 Đ.59 k.3 điểm a phạt 50–80 triệu đồng nếu kinh
   doanh dịch vụ này mà không có giấy chứng nhận của Bộ Công an (chế độ cấp phép trong NĐ 356; thứ cấp: lsvn.vn); Luật 91
   Đ.38 k.2–3 bỏ miễn trừ doanh nghiệp nhỏ cho loại hình này và cho bên xử lý dữ liệu nhạy cảm. Chưa xác định được một
   SaaS CRM đóng vai bên xử lý có thuộc loại này không. Cần trả lời trước đại lý Việt Nam trả tiền đầu tiên.

Thêm: căn cứ GDPR nào cho việc đại lý giữ hoá đơn của khách EU theo luật kế toán Việt Nam (Đ.17(3)(b) chỉ cho luật EU),
và con số "kết thúc chuyến + 3 năm" (đang là ước tính).

---

## 8. Nguồn

**Việt Nam — văn bản gốc (Công báo / cổng Chính phủ)**
- Luật 91/2025/QH15 (Công báo số 971+972, 24/07/2025): https://congbaocdn.chinhphu.vn/CongBaoCP/VanBan/2025/6/45578/57730-1-2025971-97291-2025-qh15.pdf
- Nghị định 330/2026/NĐ-CP (Công báo số 498, 04/09/2026): https://congbaocdn.chinhphu.vn/180507251028987904/2026/9/4/470339-1787824085_v1_1788483945_signed.pdf
- Luật Kế toán hợp nhất (Công báo số 172, 31/03/2026): https://congbaocdn.chinhphu.vn/180507251028987904/2026/3/31/469126-1774925150_v1_1774926294_signed.pdf ; hồ sơ văn bản: https://vanban.chinhphu.vn/default.aspx?pageid=27160&docid=183198
- Nghị định 174/2016/NĐ-CP (hồ sơ): https://congbao.chinhphu.vn/van-ban/nghi-dinh-so-174-2016-nd-cp-21879/16271.htm
- Bộ Tài chính hỏi đáp về thời hạn lưu theo NĐ 174: https://portal.mof.gov.vn/hoidapcstc/home/cthoidap/162984
- Nghị định 254/2026/NĐ-CP (toàn văn dạng ảnh): https://xaydungchinhsach.chinhphu.vn/toan-van-nghi-dinh-so-254-2026-nd-cp-ve-hoa-don-dien-tu-chung-tu-dien-tu-119260713164251972.htm ; https://vanban.chinhphu.vn/?pageid=27160&docid=218689
- Luật Du lịch 09/2017/QH14 (hồ sơ): https://vanban.chinhphu.vn/default.aspx?pageid=27160&docid=190290
- Luật An ninh mạng 116/2025/QH15 (Bộ Tư pháp): https://vbpl.moj.gov.vn/TW/Lists/vbpq/Attachments/187039/116.2025.QH15.docx

**Việt Nam — thứ cấp (bản dịch, mirror, tóm tắt)**
- Nghị định 356/2025/NĐ-CP, bản dịch tiếng Anh LuatVietnam: https://english.luatvietnam.vn/decree-no-356-2025-nd-cp-dated-december-31-2025-of-the-government-detailing-a-number-of-articles-and-measures-for-the-implementation-of-the-law-on-p-422896-doc1.html
- Nghị định 356 (tiếng Việt, không tải được khi soạn): https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx
- EY Việt Nam về NĐ 356: https://www.ey.com/en_vn/technical/tax/tax-and-law-updates/legal-alert-march-2026-decree-no-356-2025-nd-cp-providing-detailed-guidance-for-implementation-of-personal-data-protection-law
- NĐ 13/2023 Đ.16 (quy tắc 72 giờ cũ): https://hethongphapluat.com/nghi-dinh-13-2023-nd-cp-ve-bao-ve-du-lieu-ca-nhan/dieu-16
- NĐ 174/2016 (mirror): https://hethongphapluat.com/nghi-dinh-174-2016-nd-cp-huong-dan-luat-ke-toan.html ; https://caselaw.vn/van-ban-phap-luat/116303-nghi-dinh-174-2016-nd-cp-huong-dan-luat-ke-toan
- NĐ 254/2026: https://einvoice.vn/tin-tuc/luu-tru-hoa-don-dien-tu-nd-254 ; https://www.ey.com/vi_vn/technical/tax/tax-and-law-updates/nghi-dinh-254-2026-nd-cp-ve-hoa-don-dien-tu-va-chung-tu-dien-tu
- Luật Quản lý thuế 108/2025 (KPMG): https://assets.kpmg.com/content/dam/kpmg/vn/pdf/2026/01/law-on-tax-administration-no-108-en.pdf
- Luật Du lịch Đ.37, Đ.39 (mirror): https://hethongphapluat.com/luat-du-lich-2017/dieu-37 ; https://hethongphapluat.com/luat-du-lich-2017/dieu-39
- Thời hiệu khởi kiện (Tạp chí Toà án): https://tapchitoaan.vn/bai-viet/phap-luat/thoi-hieu-va-thoi-hieu-khoi-kien ; BLDS Đ.429: https://hethongphapluat.com/bo-luat-dan-su-2015/dieu-429
- NĐ 333/2026 (EY): https://www.ey.com/en_vn/technical/tax/tax-and-law-updates/legal-alert-decree-no-333-2026-nd-cp-providing-detailed-guidance-on-a-number-of-articles-of-the-law-on-cybersecurity
- Giấy chứng nhận dịch vụ xử lý dữ liệu cá nhân: https://lsvn.vn/dieu-kien-cua-to-chuc-kinh-doanh-dich-vu-xu-ly-du-lieu-ca-nhan-a167918.html

**Nước ngoài**
- GDPR (Regulation (EU) 2016/679): https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679
- EDPB Guidelines 3/2018 (phạm vi lãnh thổ): https://www.edpb.europa.eu/sites/default/files/files/file1/edpb_guidelines_3_2018_territorial_scope_after_public_consultation_en_1.pdf
- EDPB CEF 2025 về quyền xoá: https://www.edpb.europa.eu/system/files/2026-02/edpb_cef-report_2025_right-to-erasure_en.pdf
- PDPA Thái Lan (bản dịch không chính thức KMUTT): https://cc.kmutt.ac.th/Files/Act%20Eng/personal-data-protection-act-2019-en.pdf
- Tiêu chí xoá của PDPC Thái Lan (thứ cấp, Tilleke & Gibbins): https://www.tilleke.com/insights/thailand-issues-criteria-for-deletion-destruction-and-de-identification-of-personal-data/
- PDPC Singapore, Advisory Guidelines ch.18: https://www.pdpc.gov.sg/-/media/Files/PDPC/PDF-Files/Advisory-Guidelines/AG-on-Key-Concepts/Chapter-18-9-Oct-2019.pdf
- PDPC Singapore, quyết định The Cellar Door (s.4(2)): https://pdpc.gov.sg/-/media/Files/PDPC/PDF-Files/Commissions-Decisions/grounds-of-decision---the-cellar-door---231216.pdf
- Australia Privacy Act 1988 (chưa trích được): https://www.legislation.gov.au/C2004A03712/latest/text

**Nhà cung cấp**
- Salesforce: https://help.salesforce.com/HTViewHelpDoc?id=home_delete.htm
- HubSpot: https://knowledge.hubspot.com/records/restore-deleted-records ; https://knowledge.hubspot.com/privacy-and-consent/how-do-i-perform-a-gdpr-delete-in-hubspot
- Zoho CRM: https://help.zoho.com/portal/en/kb/crm/manage-crm-data/recycle-bin/articles/recycle-bin
- Pipedrive: https://support.pipedrive.com/en/article/restore-data
- Freshsales: https://crmsupport.freshworks.com/support/solutions/articles/50000002562-how-to-restore-deleted-records-from-the-recycle-bin-
- Bitrix24: https://helpdesk.bitrix24.com/open/8858945/
- monday.com: https://support.monday.com/hc/en-us/articles/115005312729
- Dataverse: https://learn.microsoft.com/en-us/power-platform/admin/restore-deleted-table-records
- SharePoint / Purview: https://support.microsoft.com/en-us/office/restore-items-in-the-recycle-bin-of-a-sharepoint-site-6df466b6-55f2-4898-8d6e-c0dff851a0be ; https://learn.microsoft.com/en-us/purview/retention-policies-sharepoint
- Exchange Online: https://learn.microsoft.com/en-us/exchange/recipients-in-exchange-online/manage-user-mailboxes/change-deleted-item-retention
- Google Drive: https://support.google.com/drive/answer/2375102 ; https://knowledge.workspace.google.com/admin/drive/recover-deleted-files-and-folders-for-drive-users
- Google Cloud (xoá và backup): https://docs.cloud.google.com/docs/security/deletion
- Odoo ORM: https://www.odoo.com/documentation/18.0/developer/reference/backend/orm.html
- Tern: https://help.tern.travel/en/articles/14834087-deleting-a-trip-and-using-trash-in-tern

**Repo (đọc, không sửa)**
- `apps/AA-Partner/api/app/lifecycle/` (`trash.py`, `job.py`, `erase.py`, `policy.py`, `window.py`, `rules.py`)
- `apps/AA-Partner/api/migrations/010_crm_data_lifecycle.sql`, `024_crm_invoices_payments.sql`,
  `038_crm_workflows_tasks.sql`, `051_crm_trip_finance.sql`, `064_crm_settings_registry.sql`
- `docs/architecture/data-standards/02-data-management.md` (DM-7.1, dòng 426–457)
- `docs/legal/dpa.md` (v0.8, mục 11.3, C8), `docs/legal/dpa-annex-1-processing.md` (dòng 77)
- `docs/ops/runbooks/restore-rds-pitr.md`
