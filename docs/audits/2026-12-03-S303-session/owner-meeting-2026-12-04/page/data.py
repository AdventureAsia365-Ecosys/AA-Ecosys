# Decision data for the 04/12/2026 business-owner meeting page (Vietnamese, report style).
META = {
    "title": "Họp với Ms.Thư ngày 4/12/2026",
    "when": "Thứ Sáu 04/12/2026, 14:00 ICT",
    "goal": ("Chốt các điểm đang chạy theo mặc định tạm. Không lát code nào bị chặn; các mốc phụ thuộc vào các quyết "
             "định này: dữ liệu thật của đại lý, thu tiền, mở website cho công cụ tìm kiếm, go-live."),
    "agenda": [
        "Pháp lý trong booking với đại lý",
        "Vướng mắc pháp lý / kinh doanh đang làm chậm tiến độ",
        "Ảnh tour trên CIS: cấu trúc và quản lý",
        "Vận hành: tour bị giữ, quản lý đại lý, buổi cài đặt bảo mật",
    ],
    "before": [
        "Jira PR-33 (kiểm 03/12): chưa có trả lời cho 5 mặc định của quy trình B2B → hỏi trực tiếp ở mục D4a, D4b, D4c và A10.",
        "Đã live 03/12: trang Security (quét QR, mã sai bị từ chối, có audit); đại lý duyệt text AI trên Content studio (duyệt / gỡ đã thử); phí gói = 0 (setting reference_only đã duyệt); yêu cầu nhà cung cấp trước báo giá (SR-000002 đã xác nhận); giá trọn gói DMC (tour thử có giá, net 900 USD / khách).",
        "Đang ship: AA chỉ xác nhận booking khi mọi dòng on request đã có nhà cung cấp đồng ý; admin reset đăng nhập cho nhân viên (người thứ hai).",
        "Booking: tự duyệt bản giá chưa đòi mã xác thực; công tắc MFA cho admin Booking đang tắt.",
    ],
}

GROUPS = [
    ("legal", "1. Pháp lý booking với đại lý"),
    ("pipeline", "2. Vướng mắc chặn tiến độ"),
    ("photos", "3. Ảnh tour và template dữ liệu"),
    ("ops", "4. Vận hành"),
    ("quick", "5. Xác nhận nhanh"),
]

DECISIONS = [
    {
        "id": "d1", "group": "legal",
        "q": "Pháp nhân ký hợp đồng với đại lý và xuất hoá đơn; kế toán trả lời câu hỏi thuế",
        "now": [
            "Đại lý là bên bán cho khách; AA xuất hoá đơn B2B cho đại lý; tiền khách vào tài khoản riêng của đại lý.",
            "Booking có 2 loại hoá đơn (phí phần mềm, tiền tour), đánh số liên tục, khoá sau phát hành.",
            "Pháp nhân phát hành và quy tắc thuế đã có chỗ lưu (booking.billing_entity) nhưng chưa điền.",
            "Website, /terms, /privacy ghi \"legal entity being confirmed\"; site đang noindex.",
            "Chưa có hoá đơn điện tử, chưa có dòng VAT tự động.",
        ],
        "why": "Tên pháp nhân cần cho điều khoản đối tác, DPA, hoá đơn, hồ sơ chuyển dữ liệu VN và chọn luật sư.",
        "options": [
            ("A", "Công ty đang vận hành adventure.asia", "Điền tên đầy đủ, địa chỉ đăng ký, tên kế toán."),
            ("B", "Một pháp nhân khác trong nhóm", "Ví dụ pháp nhân riêng cho nền tảng."),
            ("C", "Chưa quyết", "Các trang giữ \"legal entity being confirmed\"."),
        ],
        "rec": "A",
        "unblocks": "Hoá đơn đầu tiên; chọn luật sư; mở website (bỏ noindex); form liên hệ trên site; cổng dữ liệu thật.",
        "src": ["docs/adr/0019-b2b-only-ecosystem-model.md (b5, b10, b12, d9)", "apps/AA-Booking/CONTEXT.md",
                "docs/legal/readiness-packet.md §1", "docs/research/business-owner/answers-2026-12-02.md (câu 4)"],
    },
    {
        "id": "d2", "group": "legal",
        "q": "Luật sư đọc bộ hợp đồng: ai, khi nào",
        "now": [
            "Điều khoản đối tác v0.7 (chỉ phần mềm), AI Schedule v1.0, DPA v0.5 + 4 phụ lục: đều \"pending legal review\".",
            "Chưa có hợp đồng mẫu bán tour cho đại lý; điều khoản booking nằm trong Booking > Pricing > Policy.",
            "Chưa có hợp đồng mẫu AA ↔ khách sạn / DMC (AA chuyển tên khách cho nhà cung cấp trước ngày đi).",
            "Chưa ký / kiểm DPA với AWS (qua reseller), Anthropic API, OpenAI API, Sentry, Mapbox.",
            "Hồ sơ cho luật sư: 14 điểm C1–C14 đã liệt kê.",
        ],
        "why": "Chưa có luật sư đọc thì không ký được DPA, không nhận dữ liệu thật hay tiền của đại lý.",
        "options": [
            ("A", "Đọc cả bộ một lần trước dữ liệu thật / tiền thật đầu tiên", "Mặc định đang chạy; chọn luật sư sau quyết định 1."),
            ("B", "Đọc ngay, trước pilot", "Tốn sớm, giảm rủi ro sớm."),
            ("C", "Chỉ đọc vài phần (DPA, trách nhiệm)", "Rẻ hơn, để hở phần còn lại."),
        ],
        "rec": "A",
        "extra": "Kèm câu hỏi: luật sư soạn luôn hợp đồng mẫu với khách sạn / DMC? Đề xuất: có.",
        "unblocks": "Đại lý trả tiền đầu tiên; dữ liệu thật đầu tiên (hạn cổng 31/12/2026); DPA bản ký được.",
        "src": ["docs/legal/register.md mục (b), (c)", "docs/legal/pilot-contract-set.md §1–2, §5–6", "docs/legal/dpa.md §17",
                "docs/legal/tenant-ai-schedule.md", "docs/ops/go-live/checklist.yaml (GL-16, GL-23)"],
    },
    {
        "id": "d3", "group": "legal",
        "q": "Hai điều khoản đã duyệt nhưng hệ thống chưa thực thi: không hoàn tiền booking dịp lễ sát ngày đi; phụ thu tỷ giá",
        "now": [
            "Hai điều khoản chỉ có trong hợp đồng, Booking chưa chặn.",
            "Phụ thu tỷ giá phải theo luật du lịch trọn gói EU/UK: có điều khoản, báo trước, cho huỷ miễn phí khi tăng quá ngưỡng.",
            "Cọc đoàn đã bỏ từ khi chỉ bán FIT (02/12).",
        ],
        "why": "Hợp đồng hứa mà hệ thống không làm thì dễ tranh chấp với đại lý.",
        "options": [
            ("A", "Ghi trong hợp đồng, nhân viên xử lý tay", "Đủ khi chưa có đại lý thật."),
            ("B", "Hệ thống thực thi trước đại lý trả tiền đầu tiên", "Một lát Booking riêng."),
            ("C", "Bỏ hai điều khoản", ""),
        ],
        "rec": "A",
        "extra": "Đề xuất: A bây giờ, chuyển B trước đại lý trả tiền đầu tiên.",
        "unblocks": "Phụ lục thương mại của hợp đồng đại lý.",
        "src": ["docs/legal/register.md mục (c)", "docs/adr/0005b-price-versions.md (d11)"],
    },
    {
        "id": "d4a", "group": "pipeline",
        "q": "PR-33 câu 3: dòng nào phải chờ nhà cung cấp xác nhận trước khi AA xác nhận cho đại lý",
        "now": [
            "Đã live (03/12): Booking tạo yêu cầu cho từng nhà cung cấp, gộp đêm khách sạn, hạn 24 giờ, nhắc ở giờ 12 rồi 8 giờ một lần, tối đa 6 lần; các con số sửa trên Pricing > Policy.",
            "Đang ship: AA không xác nhận được booking khi còn dòng \"on request\" chưa có nhà cung cấp đồng ý; admin override phải có lý do, có audit.",
            "Phòng allotment / free sale còn chỗ và khởi hành cố định: coi là đã xác nhận theo hợp đồng, không hỏi nhà cung cấp.",
        ],
        "why": "Quy tắc tiền và trách nhiệm giữa AA và đại lý; code đã làm theo mặc định này.",
        "options": [
            ("A", "Mọi dòng on request phải chờ; allotment / free sale còn chỗ coi như đã xác nhận", "Đúng như đang chạy."),
            ("B", "Mọi dòng, kể cả allotment / free sale, đều hỏi nhà cung cấp", "Chậm hơn, thêm việc cho khách sạn có hợp đồng."),
            ("C", "Đổi con số (hạn trả lời, nhịp nhắc)", "Chỉ sửa trên Pricing > Policy, không cần code."),
        ],
        "rec": "A",
        "unblocks": "Đóng lát chặn xác nhận (AA-1358); pilot đúng quy trình PR-33.",
        "src": ["docs/research/business-owner/pr33-b2b-pipeline.md", "docs/audits/2026-12-02-S302-session/jira-drafts.md (PR-33, câu 3)",
                "apps/AA-Booking/CONTEXT.md (Supplier requests before the agency quotes)"],
    },
    {
        "id": "d4b", "group": "pipeline",
        "q": "PR-33 câu 4: giá nhà cung cấp xác nhận khác giá tạm",
        "now": [
            "Booking lưu giá net mới khi nhà cung cấp \"confirm at new net\"; chưa đưa vào giá báo cho đại lý (lát giá cuối).",
            "CRM hiện \"Supplier confirmed at a new price: AA will update the quote\".",
        ],
        "why": "Quyết định cách tính giá cuối; khớp luật du lịch trọn gói khi giá tăng.",
        "options": [
            ("A", "Giá cuối = net xác nhận + cùng mức lời; giảm áp luôn; tăng thì đại lý chấp nhận lại, không chấp nhận thì huỷ miễn phí", "Mặc định đã gửi trên Jira."),
            ("B", "Giữ giá đã báo, AA chịu chênh lệch", "Đơn giản cho đại lý, AA chịu rủi ro."),
            ("C", "Tăng giá luôn không cần chấp nhận lại", "Rủi ro pháp lý EU/UK."),
        ],
        "rec": "A",
        "unblocks": "Lát giá cuối (AA-1359).",
        "src": ["docs/audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md §4"],
    },
    {
        "id": "d4c", "group": "pipeline",
        "q": "PR-33 câu 5: cọc và phí huỷ của đại lý",
        "now": [
            "Đang chạy: cọc 30 % khi xác nhận, phần còn lại 30 ngày trước khởi hành, hạn hoá đơn 14 ngày, nhắc từ ngày 1, treo ở ngày 30.",
            "Chính sách huỷ hiện trên mọi báo giá và khoá khi xác nhận.",
        ],
        "why": "Điều khoản tiền của phụ lục thương mại.",
        "options": [
            ("A", "Cọc 30 %, hạn 3 ngày làm việc sau xác nhận; quá hạn nhắc, không tự huỷ; phí huỷ theo điều khoản đại lý, không có thì theo chính sách tour", "Mặc định đã gửi trên Jira."),
            ("B", "Đổi tỷ lệ / hạn cọc", "Sửa trên Pricing > Policy."),
            ("C", "Quá hạn cọc thì tự huỷ giữ chỗ", "Cần thêm job tự huỷ."),
        ],
        "rec": "A",
        "unblocks": "Lát hoá đơn cọc và cổng trước chuyến đi (AA-1361, AA-1365).",
        "src": ["docs/adr/0019-b2b-only-ecosystem-model.md (b16)", "apps/AA-Booking/CONTEXT.md"],
    },
    {
        "id": "d5", "group": "pipeline",
        "q": "Ngày pilot, thị trường pilot, 15 tour ưu tiên",
        "now": [
            "Ngày pilot và go-live để trống; các cổng go-live chỉ có hạn tạm (31/12/2026, 15/01/2027).",
            "Bản build prod cần 3–4 tuần, chưa bắt đầu.",
            "2/893 tour sẵn sàng bán; 840 tour thiếu khách sạn / dịch vụ; giá trọn gói DMC đã có để nhập nhanh.",
            "Thư pilot cần hạn mức AI mỗi tháng.",
        ],
        "why": "Không có ngày thì không xếp được build prod và nhập giá / ảnh theo ưu tiên.",
        "options": [
            ("A", "Đặt ngày pilot và go-live ngay", ""),
            ("B", "Đặt tháng dự kiến pilot; go-live sau", "Kèm đánh dấu ~15 tour ưu tiên (hoặc 1–2 nước)."),
            ("C", "Chưa đặt", ""),
        ],
        "rec": "B",
        "unblocks": "Bắt đầu build prod; hạn thật cho cổng go-live; nhập giá trọn gói và ảnh theo ưu tiên.",
        "src": ["docs/ops/go-live/checklist.yaml (GL-09, GL-18, GL-19)", "docs/audits/2026-12-02-S302-session/jira-drafts.md (PR-25)",
                "docs/research/business-owner/answers-2026-12-02.md (câu 1)"],
    },
    {
        "id": "d6", "group": "photos",
        "q": "Nguồn ảnh được dùng và thông tin quyền dùng bắt buộc",
        "now": [
            "Nguồn duy nhất: thư mục Google Drive (\"ai có link cũng xem\"), đồng bộ 04:00 ICT sang S3, 3 cỡ WebP.",
            "~3.232 ảnh; có ô tác giả (credit), không có cột giấy phép / hạn dùng.",
            "Ảnh nhà cung cấp trong Booking có ô \"quyền dùng\"; CIS chỉ đăng khi ô này bật.",
            "Chưa có quy tắc ảnh có người nhìn rõ mặt.",
        ],
        "why": "Ảnh lên trang mang thương hiệu đại lý; không rõ quyền thì rủi ro bản quyền nhân theo số trang.",
        "options": [
            ("A", "Chỉ ảnh AA chụp / đã mua / nhà cung cấp đồng ý bằng văn bản; bắt buộc 4 ô: nguồn, tác giả, giấy phép, hạn dùng; thiếu thì không đăng", "Giống luồng ảnh nhà cung cấp hiện có."),
            ("B", "Như A, chỉ bắt buộc nguồn và tác giả", ""),
            ("C", "Thêm ảnh stock có giấy phép thương mại / ảnh AI có nhãn", "Không đề xuất ảnh AI cho tour thật."),
        ],
        "rec": "A",
        "extra": "Ảnh có người nhìn rõ mặt: chỉ dùng khi có đồng ý.",
        "unblocks": "Mẫu nhập ảnh (AA-1367) và cột dữ liệu; nhập ảnh 7 nước còn thiếu.",
        "src": ["docs/architecture/db-schema-reference.md (shared.place_photo, booking.entity_media)", "apps/AA-CIS-App/docs/implementation-notes/AA-1181.md",
                "apps/AA-CIS-App/services/photos/sync.py", "docs/legal/readiness-packet.md §5"],
    },
    {
        "id": "d7", "group": "photos",
        "q": "Tổ chức và quản lý ảnh: cấu trúc, người tải, người duyệt, kênh tải",
        "now": [
            "Xếp: nước → thư mục tour → tên file là tên điểm; ~1.919 bản trùng giữa các tour.",
            "7 nước có thư mục; 7 nước 0 ảnh (India, Japan, Laos, Nepal, Pakistan, Thailand, Vietnam); Philippines 0/46 tour ghép được; Sri Lanka 2/122.",
            "Danh sách nước nằm cứng trong code; CIS không có nút tải ảnh; đại lý không tải ảnh tour.",
        ],
        "why": "Một ảnh lưu nhiều nơi khó gỡ khi hết quyền; tour mới không dùng lại được ảnh điểm.",
        "options": [
            ("A", "Giữ như hiện nay (Drive, mỗi tour một thư mục)", ""),
            ("B", "Thư viện theo nước → điểm; mỗi nước có ảnh bìa; tour lưu danh sách ảnh chọn; content AA tải, trưởng nhóm duyệt; trước mắt Drive + mẫu nhập, sau tải thẳng vào CIS", "Một ảnh một lần, dùng cho nhiều tour."),
            ("C", "Như B, mở cho đại lý dùng ảnh riêng", "Ảnh chỉ hiện trên trang của đại lý đó; đại lý tự chịu quyền."),
        ],
        "rec": "B",
        "unblocks": "Mẫu nhập ảnh; trang Photos thành hàng đợi theo độ phủ (AA-1315); gỡ key Google khi chuyển vào CIS.",
        "src": ["apps/AA-CIS-App/services/photos/match.py", "docs/audits/2026-11-04-S267-drive-to-s3-trial/README.md",
                "docs/audits/2026-12-01-S300-session/thu-share/page.md (A2)", "docs/backlog/tracker/plan.json"],
    },
    {
        "id": "d8", "group": "ops",
        "q": "Người phụ trách đọc và quyết các tour đang bị giữ",
        "now": [
            "73 tour ngừng bán: 48 tour cưỡi voi (từ 11/11) + 25 tour chờ trong Review Queue; không người phụ trách, không hạn.",
            "Tour cưỡi voi theo chính sách 08/10: giữ nguyên nội dung, người đọc quyết.",
        ],
        "why": "Các tour này không bán được tới khi có người quyết.",
        "options": [
            ("A", "Nhân viên nội dung và vận hành (cần tên)", "Số ngày xử lý mỗi tour đặt trên trang cài đặt."),
            ("B", "Chủ doanh nghiệp tự đọc", ""),
            ("C", "Tech lead làm tạm", ""),
        ],
        "rec": "A",
        "unblocks": "Review Queue có người phụ trách và hạn (AA-1368).",
        "src": ["docs/legal/register.md mục (c)", "docs/research/business-owner/answers-2026-12-02.md (câu 12)"],
    },
    {
        "id": "d9", "group": "ops",
        "q": "Quản lý đại lý (tạm ngưng / kết thúc / khôi phục) và số ngày giữ dữ liệu",
        "now": [
            "Đã code, chạy theo mặc định tạm: giữ dữ liệu 30 ngày, CRM 90 ngày sau kết thúc.",
            "Chưa có: đại lý tự tải dữ liệu CRM trong thời gian rời đi (DPA 11.1 ghi planned).",
            "Câu 15: cần xem demo trước khi chốt.",
        ],
        "why": "Mốc ngày nằm trong DPA; luật sư đọc lại.",
        "options": [
            ("A", "Xem demo 5 phút, đồng ý như đang chạy", ""),
            ("B", "Xem demo, đổi số ngày", ""),
            ("C", "Để lần sau", ""),
        ],
        "rec": "A",
        "unblocks": "Dòng quản lý đại lý trong sổ pháp lý thành quyết định; danh sách xem lại trước go-live ngắn lại.",
        "src": ["docs/legal/register.md mục (c)", "docs/legal/dpa.md 11.1"],
    },
    {
        "id": "d10", "group": "ops",
        "q": "Buổi cài đặt 30 phút (MFA, tự duyệt giá, duyệt tài khoản ngân hàng thử) và người duyệt thứ hai",
        "now": [
            "Trang Security đã chạy thật (03/12): quét QR, mã sai bị từ chối, audit đủ.",
            "4 việc chỉ đóng được với phiên đăng nhập của chủ doanh nghiệp hoặc người duyệt thứ hai (AA-1189, AA-1158, AA-1148, AA-1111).",
            "Booking tự duyệt bản giá chưa đòi mã xác thực; hai công tắc \"cần hai người\" chỉ bật khi có người thứ hai thật.",
        ],
        "why": "Đóng bằng chứng tự duyệt giá; bật MFA cho admin CIS và Booking.",
        "options": [
            ("A", "Làm ngay sau họp; người thứ hai hôm nay là chủ doanh nghiệp, lâu dài là nhân viên nội dung và vận hành", ""),
            ("B", "Hẹn một ngày tuần sau", ""),
            ("C", "Để tới trước pilot", ""),
        ],
        "rec": "A",
        "extra": "Nhắc: không chụp màn hình QR / setup key.",
        "unblocks": "Đóng AA-1189 (proof 2), AA-1158, AA-1148; bật MFA admin (AA-1111, Infra #935).",
        "src": ["docs/backlog/README.md mục 2", "docs/adr/0006d-staff-self-service-security.md",
                "docs/audits/2026-12-03-S303-session/aa1366-security-live/README.md"],
    },
]

QUICK = [
    ("A1", "Con số kinh doanh đang chạy: giảm giá đại lý theo hạng 0 / 3 / 6 %; giá bán lẻ gợi ý = net + 25 %; hạn mức AI theo gói dừng mềm; \"Powered by AA\" mặc định tắt; 10 mặc định CRM.", "Đồng ý như đang chạy (admin sửa được).", "https://adventure-asia.atlassian.net/browse/PR-26"),
    ("A2", "Thư mục Drive nghiên cứu đang để \"ai có link cũng xem\".", "Chuyển sang \"chỉ người được mời\" ngay trong buổi.", "docs/backlog/README.md mục 2"),
    ("A3", "Người trực sự cố thứ hai; diễn tập sự cố 1 giờ; ký bộ ISMS trước dữ liệu thật.", "Xác nhận vai trò; ngày chốt khi có ngày pilot.", "https://linear.app/aa-ecosys/issue/AA-1110"),
    ("A4", "Giữ / gỡ ảnh.", "Hết quyền: gỡ ngay, xoá hẳn sau 30 ngày; ảnh loại vì xấu / sai: giữ để khôi phục.", "apps/AA-CIS-App/docs/context/data-places-settings.md"),
    ("A5", "Nước bổ sung ảnh trước.", "Theo thị trường pilot; sau đó India, Nepal, Japan, Laos, Thailand, Pakistan, Vietnam.", "docs/ops/go-live/checklist.yaml"),
    ("A6", "Người gửi thư mục ảnh cho 7 nước còn thiếu.", "Cần tên người gửi.", "https://adventure-asia.atlassian.net/browse/PR-32"),
    ("A7", "Điều khoản \"lỗi giá\" đang nháp trong Booking.", "Duyệt trong buổi cài đặt 30 phút.", "apps/AA-Booking/CONTEXT.md"),
    ("A8", "5 quy tắc pháp lý khởi điểm (chỉ B2B, đại lý kiểm soát dữ liệu khách, dữ liệu lưu ở Mỹ, đại lý là bên tổ chức tour, giá chưa gồm thuế / hai loại hoá đơn).", "Giữ như đang chạy; luật sư đọc câu chữ.", "docs/legal/register.md mục (c) · ADR 0019"),
    ("A9", "Phụ lục hợp đồng reseller AWS cho billing transfer: 6 điểm bổ sung, hạn gửi 30/11 đã qua.", "Gửi 6 điểm cho reseller rồi ký; có thể soạn sẵn tin gửi.", "docs/ops/calendar.yaml OC-021"),
]

# --- S303 additions: advice per decision, new items, live links -------------------------------------------------
ADVICE = {
    "d1": "Nên chốt hôm nay: là điều kiện của gần như mọi mốc phía sau. Nếu chưa có tên, ít nhất chốt hướng (A hay B) để chọn luật sư cùng nước.",
    "d2": "Chi phí luật sư một lần cho cả bộ thường rẻ hơn đọc từng phần nhiều lần. Đề nghị luật sư báo giá theo bộ hồ sơ C1–C14.",
    "d3": "Hai điều khoản này chỉ phát sinh khi có booking thật; làm tay đủ an toàn cho pilot nhỏ.",
    "d4a": "Đã code và chạy live theo A. Đổi sang B làm chậm mọi booking có khách sạn hợp đồng; đổi con số (C) không cần code.",
    "d4b": "A là cách duy nhất khớp luật du lịch trọn gói EU/UK khi giá tăng; B đẩy rủi ro chênh giá về AA.",
    "d4c": "A giữ dòng tiền an toàn mà không huỷ nhầm booking; tự huỷ (C) dễ mất khách khi đại lý chậm chuyển khoản.",
    "d5": "Chỉ cần tháng dự kiến là đủ để lên lịch build prod và nhập giá / ảnh theo ưu tiên.",
    "d6": "Quy tắc \"thiếu quyền thì không đăng\" đã chạy với ảnh nhà cung cấp; áp cùng quy tắc cho ảnh tour giảm rủi ro bản quyền.",
    "d7": "B giảm trùng lặp ảnh và cho phép gỡ một ảnh ở một chỗ; mở cho đại lý (C) nên để khi có đại lý thật yêu cầu.",
    "d8": "Không có người phụ trách thì 73 tour tiếp tục ngừng bán vô thời hạn.",
    "d9": "Mốc 30 / 90 ngày phổ biến với SaaS B2B; luật sư vẫn kiểm lại.",
    "d10": "Làm ngay sau họp giúp đóng 4 việc treo từ 24/11 và bật MFA cho admin trước dữ liệu thật.",
    "d11": "Chữ \"binding\" / \"final\" trên báo giá có thể bị coi là AA cam kết giá; đổi chữ không cần đổi quy trình.",
}
for _d in DECISIONS:
    _d["advice"] = ADVICE.get(_d["id"], "")

DECISIONS.append({
    "id": "d11", "group": "pipeline",
    "q": "Cách gọi giá trên báo giá gửi đại lý / khách: \"binding\" / \"final\" hay \"tham khảo đến khi AA xác nhận\"",
    "now": [
        "CRM đang gọi báo giá AA là \"binding\" / \"final\" ở một số chỗ.",
        "Nguyên tắc PR-33: giá AA đăng là giá tham khảo; giá cuối tính từ giá nhà cung cấp đã xác nhận.",
    ],
    "why": "Đại lý chuyển nguyên chữ cho khách; chữ \"final\" trước khi nhà cung cấp xác nhận tạo rủi ro cam kết giá.",
    "options": [
        ("A", "Đổi thành \"giá tham khảo – xác nhận sau khi nhà cung cấp đồng ý\"; chỉ gọi \"final\" sau khi AA xác nhận", "Khớp PR-33."),
        ("B", "Giữ \"binding\" cho báo giá đã khoá giá", "Rủi ro khi nhà cung cấp đổi giá."),
        ("C", "Để luật sư quyết câu chữ", ""),
    ],
    "rec": "A",
    "advice": ADVICE["d11"],
    "unblocks": "Lát giá cuối (AA-1359): chữ trên CRM và mẫu báo giá.",
    "src": ["apps/AA-Partner/web/lib/i18n.ts", "docs/adr/0005-pricing-and-supplier-rates.md",
            "docs/research/business-owner/pr33-b2b-pipeline.md"],
})

QUICK.extend([
    ("A10", "PR-33 câu 1–2 (đã live 02/12): giá mỗi khách theo số người đi (1, 2, 3, 4, 5–7, 8–10, 11+) kiểu tour riêng; bỏ FOC, cọc đoàn; không bán tour ghép đoàn trong pilot.", "Xác nhận như đang chạy.", "https://adventure-asia.atlassian.net/browse/PR-33"),
    ("A11", "Trả nhà cung cấp chỉ khi đại lý đã trả phần tương ứng; voucher phát sau khi trả đủ và xác nhận lại 7 ngày trước khởi hành; đóng hồ sơ sau chuyến.", "Đồng ý làm theo thứ tự này (các lát PR-33 tiếp theo).", "docs/audits/2026-12-02-S302-session/pr33-b2b-pipeline-gap/README.md"),
])

EXTRA_LINKS = {
    "d4a": [("Jira PR-33 (5 mặc định, 02/12)", "https://adventure-asia.atlassian.net/browse/PR-33?focusedCommentId=10753"),
            ("Linear AA-1358", "https://linear.app/aa-ecosys/issue/AA-1358")],
    "d4b": [("Jira PR-33", "https://adventure-asia.atlassian.net/browse/PR-33?focusedCommentId=10753"),
            ("Linear AA-1359", "https://linear.app/aa-ecosys/issue/AA-1359")],
    "d4c": [("Jira PR-33", "https://adventure-asia.atlassian.net/browse/PR-33?focusedCommentId=10753"),
            ("Linear AA-1361", "https://linear.app/aa-ecosys/issue/AA-1361")],
    "d6": [("Linear AA-1367 (mẫu nhập ảnh)", "https://linear.app/aa-ecosys/issue/AA-1367")],
    "d7": [("Linear AA-1315", "https://linear.app/aa-ecosys/issue/AA-1315")],
    "d8": [("Linear AA-1368", "https://linear.app/aa-ecosys/issue/AA-1368")],
    "d10": [("Linear AA-1111", "https://linear.app/aa-ecosys/issue/AA-1111"), ("Linear AA-1189", "https://linear.app/aa-ecosys/issue/AA-1189")],
    "d11": [("Linear AA-1359", "https://linear.app/aa-ecosys/issue/AA-1359")],
}

# --- PR-33 report: done since the ticket (02/12) and what comes next --------------------------------------------
PR33 = {
    "intro": ("Jira PR-33 (02/12/2026): 3 quy tắc (chỉ FIT; nhà cung cấp xác nhận trước; giá AA đăng là tham khảo) và sheet "
              "11 bước. Đối chiếu ngày 02/12: thứ tự booking của hệ thống ngược quy tắc 2; thiếu chốt chặn giữa các bước và "
              "các bước tiền (cọc theo booking, trả nhà cung cấp theo tiền đại lý, voucher, xác nhận lại T-7, đóng hồ sơ). "
              "Kế hoạch: epic AA-1355, 11 phần việc."),
    "rows": [
        ("AA-1356", "Bỏ luật đoàn khỏi giá FIT (quy tắc 1)", "done", "Live 02/12: bỏ on-request từ 9 khách, FOC, cọc đoàn; nhãn \"giá mỗi khách khi đi N người (tour riêng)\"; ẩn tour ghép đoàn."),
        ("AA-1357", "Hỏi nhà cung cấp trước khi báo giá (bước 1–3)", "done", "Live 03/12: mỗi nhà cung cấp một yêu cầu, gộp đêm khách sạn, hạn 24 giờ, nhắc tự động; CRM hiện \"Waiting for supplier\"; nhắc và xác nhận đã thử thật (SR-000002)."),
        ("AA-1360", "Giá trọn gói DMC cho cả tour (bước 0)", "live", "Live 03/12: sheet Package, bản nháp không đổi giá đang bán, publish xong tour có giá (net 900 USD / khách). Còn: hiện gói trong tab Hotels & services."),
        ("AA-1369", "Giá tour AA gồm gì + đối chiếu inclusions CIS (trả lời câu 2)", "live", "Live 03/12: bảng giá đại lý ghi \"Includes: N nights BB…\", CSV có cột includes; cờ \"inclusions not priced\" trên Price setup. Còn: cảnh báo trùng bữa tối cần dữ liệu thử."),
        ("AA-1358", "AA chỉ xác nhận khi mọi dòng nhà cung cấp đã xác nhận (bước 3→4)", "shipping", "03/12: code xong, đang ship (contract 1.17); admin override có lý do và audit; tab \"Waiting for suppliers\" trên B2B desk."),
        ("AA-1359", "Giá cuối từ giá nhà cung cấp xác nhận (quy tắc 3)", "next", "Chờ quyết định D4b; đổi chữ \"binding / final\" theo D11."),
        ("AA-1361", "Hoá đơn cọc và phần còn lại theo từng booking (bước 4, 5, 7)", "next", "Chờ quyết định D4c."),
        ("AA-1362", "Lịch trả nhà cung cấp; chỉ trả khi đại lý đã trả phần tương ứng (bước 6, 8)", "next", "Xác nhận thứ tự ở A11."),
        ("AA-1363", "Cổng trước chuyến đi: voucher sau khi trả đủ, xác nhận lại T-7, cảnh báo 14 ngày (bước 8, 9)", "next", "Xác nhận thứ tự ở A11."),
        ("AA-1364", "Đóng hồ sơ và quyết toán (bước 10)", "next", ""),
        ("AA-1365", "Thay đổi sau xác nhận: phí huỷ, đổi ngày / số khách, nhà cung cấp từ chối", "next", ""),
    ],
}

# --- S303: fix D1 to the owner's earlier answer; content-team templates ------------------------------------------
for _d in DECISIONS:
    if _d["id"] == "d1":
        _d["now"].insert(0, "Trả lời trước (bảng 36 câu CRM, 20/10, câu P2 / D4 / V5): luật sư khi AA chọn pháp nhân Dubai hay Australia; AA không làm với đại lý / khách Việt Nam.")
        _d["options"] = [
            ("A", "Công ty Australia đang có", "Khớp ghi chú sheet \"đề xuất pháp nhân Úc\"; luật sư Úc."),
            ("B", "Công ty Dubai", "Theo câu trả lời 20/10; luật sư UAE."),
            ("C", "Công ty Việt Nam chỉ làm bên ký", "Đại lý vẫn ở ngoài Việt Nam; thêm hồ sơ chuyển dữ liệu VN."),
            ("D", "Chưa quyết", "Các trang giữ \"legal entity being confirmed\"."),
        ]
        _d["rec"] = "A"
        _d["advice"] = ("Nên chốt ít nhất giữa Australia và Dubai hôm nay: quyết định nước của luật sư, cách tính thuế / hoá đơn "
                        "và có cần hồ sơ chuyển dữ liệu Việt Nam hay không.")
        _d["src"].append("docs/audits/2026-10-20-S245-tenant-crm/v2.1/thu-questions.md")

DECISIONS.extend([
    {
        "id": "d12", "group": "photos",
        "q": "Template bổ sung dữ liệu cho team content (giá, khách sạn, dịch vụ của tour còn thiếu)",
        "now": [
            "Booking sinh 2 template khi tải: Gói nhà cung cấp (nhà cung cấp, khách sạn + phòng, dịch vụ, giá, điều khoản) và Gói tour theo nước (Tours, Components, Prices, Room boards; bản điền sẵn tối đa 300 tour).",
            "Chỉ tài khoản staff có vai Contracting tải và nhập được; tải lên có chạy thử (dry run) và bản nháp chờ người thứ hai duyệt.",
            "Giá trọn gói DMC (sheet Package) đã thêm 03/12: một dòng giá cho cả tour, không cần tách khách sạn / dịch vụ.",
            "Bộ 13 template trên Drive (27/11) đã lỗi thời; ghi chú sheet \"điền vào file mẫu\" trỏ tới file không mở được nếu không đăng nhập.",
            "840/893 tour đang thiếu khách sạn / dịch vụ.",
        ],
        "why": "Team content cần một file mở được ngay để bổ sung dữ liệu cho tour ưu tiên.",
        "options": [
            ("A", "Cấp tài khoản Booking vai Contracting cho nhân viên content, tự tải / nhập template", "Đúng quy trình, có dry run và người duyệt."),
            ("B", "Tech lead xuất file điền sẵn cho 15 tour ưu tiên lên thư mục Drive riêng, team content điền, tech lead nhập", "Không cần đăng nhập; chậm hơn ở bước nhập."),
            ("C", "A cho lâu dài, B cho đợt đầu", "Đợt đầu chạy ngay, sau đó tự làm."),
        ],
        "rec": "C",
        "extra": "Ưu tiên giá trọn gói DMC (một dòng / tour) cho tour DMC báo giá cả gói; chỉ tách khách sạn / dịch vụ khi cần.",
        "advice": "Gỡ bộ 13 template cũ trên Drive (đánh dấu superseded) để team content không điền nhầm file.",
        "unblocks": "Nhập giá cho tour ưu tiên; giảm số tour \"Add hotels & services\".",
        "src": ["docs/audits/2026-12-01-S300-session/thu-share/templates.md", "docs/guides/booking-price-setup.md",
                "apps/AA-Booking/backend/app/suppliers/pack_template.py", "apps/AA-Booking/backend/app/catalog/price_import_pack.py"],
    },
    {
        "id": "d13", "group": "photos",
        "q": "Mẫu nhập ảnh tour (câu 13 ngày 02/12): các cột và người nhập",
        "now": [
            "Câu 13 (02/12): tech lead làm mẫu nhập ảnh chuẩn; nhân viên content chọn và nhập ảnh bìa nước, ảnh bìa tour, ảnh trong bài.",
            "Chưa làm: AA-1367 trong backlog (dự kiến S309).",
            "Hiện ảnh vào qua thư mục Drive theo tour; CIS không có nút tải ảnh.",
        ],
        "why": "Cột của mẫu phụ thuộc quyết định D6 (thông tin quyền dùng) và D7 (cấu trúc thư viện).",
        "options": [
            ("A", "Mẫu Excel: nước, loại ảnh (bìa nước / bìa tour / trong bài), mã tour, điểm đến, tên file, nguồn, tác giả, giấy phép, hạn dùng, có người nhìn rõ mặt (có / không)", "Khớp D6-A và D7-B; nhập vào CIS kèm kiểm tra."),
            ("B", "Mẫu tối thiểu: nước, loại ảnh, mã tour, tên file, nguồn", ""),
            ("C", "Chưa làm mẫu, giữ thư mục Drive", ""),
        ],
        "rec": "A",
        "advice": "Làm mẫu ngay sau khi chốt D6 / D7, kéo AA-1367 lên sớm hơn S309 nếu pilot cần ảnh.",
        "unblocks": "Nhập ảnh 7 nước còn thiếu; ảnh bìa nước trên TripPlanner.",
        "src": ["docs/research/business-owner/answers-2026-12-02.md", "https://linear.app/aa-ecosys/issue/AA-1367"],
    },
])


import overlay as _overlay  # noqa: E402

_overlay.apply(globals())
META["before"].append("Sheet \"Open asks\" lệch với câu trả lời 02/12 ở dòng 2, #5, #6, #11, #12, #14, #16: sửa trước khi gửi link sheet kèm trang này (13/15 câu đã trả lời; #5 bỏ vì chỉ FIT; #11 bản giá Bhutan v1 đã công bố; #12 phí gói = 0; #14 câu 1 \"chưa\"; #16 giao một nhân viên).")
