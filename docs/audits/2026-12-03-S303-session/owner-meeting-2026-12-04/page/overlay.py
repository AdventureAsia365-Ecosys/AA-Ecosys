"""Apply the 03/12 gap review (gap-items.json) on top of data.py: corrections, new decisions d14-d23, quick A12-A23."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PR26_10636 = "https://adventure-asia.atlassian.net/browse/PR-26?focusedCommentId=10636"
CRM36 = "https://claude.ai/artifact/SJD31VTYU1YNP98fyePMNT"
SHEET = "https://docs.google.com/spreadsheets/d/191pTSn1GuMLYZJ_FfexAQ9NZh5q1GnNqLCbdH7tqmVc"


def _opt(o):
    if isinstance(o, dict):
        return [o["k"], o["label"], o.get("detail", "")]
    return list(o)


def _src(s):
    return s if isinstance(s, list) else [s]


def apply(g):
    gap = json.load(open(os.path.join(HERE, "gap-items.json")))
    for d in g["DECISIONS"]:
        d["options"] = [list(o) for o in d["options"]]
        d["src"] = list(d["src"])
    g["QUICK"] = [list(q) for q in g["QUICK"]]
    D = {d["id"]: d for d in g["DECISIONS"]}

    def opt(did, k, label=None, detail=None):
        for o in D[did]["options"]:
            if o[0] == k:
                if label is not None:
                    o[1] = label
                if detail is not None:
                    o[2] = detail

    def add_src(did, *items):
        for s in items:
            if s not in D[did]["src"]:
                D[did]["src"].append(s)

    # d1: legal entity
    D["d1"]["now"] += [
        "Trả lời 20/10 (P1): một pháp nhân dùng chung cho hợp đồng đối tác và các tài khoản nền tảng (Meta, Stripe Connect, xác minh app Google).",
        "Jira KAN-62: công ty AdventureAsia Vietnam dự kiến chỉ là công ty chi phí (giám đốc địa phương, tài khoản ngân hàng, không doanh thu).",
    ]
    opt("d1", "C", detail="Ngược KAN-62 (công ty VN chỉ là công ty chi phí); đại lý vẫn ở ngoài Việt Nam; thêm hồ sơ chuyển dữ liệu VN.")
    D["d1"]["unblocks"] += (" Sau khi chọn cần: tên đầy đủ, địa chỉ đăng ký, mã số doanh nghiệp (ABN nếu công ty Úc);"
                            " đăng ký Meta / Google (T3). Nếu chọn Úc: kế toán xem GST, luật sư xem Privacy Act Úc.")
    add_src("d1", CRM36 + " (P1, T3)", "https://adventure-asia.atlassian.net/browse/KAN-62", SHEET + " (Tasks #3)")

    # d2: lawyer
    D["d2"]["now"] = [x.replace("hợp đồng mẫu AA ↔ khách sạn / DMC", "hợp đồng mẫu AA ↔ DMC mỗi nước") for x in D["d2"]["now"]]
    D["d2"]["now"] += [
        "Trả lời 20/10 (P8): AA không làm trực tiếp với khách sạn, nhà xe mà qua DMC mỗi nước.",
        "Trả lời 20/10 (T3): thủ tục với Meta, Google chỉ làm khi luật sư đồng ý.",
    ]
    D["d2"]["extra"] = ("Kèm câu hỏi: luật sư soạn luôn hợp đồng mẫu với DMC mỗi nước? Đề xuất: có. Hồ sơ luật sư thêm:"
                        " vai trò AA và bảo hiểm (D14), quyền nội dung (D15), 3 mốc luật Việt Nam (A16).")
    add_src("d2", CRM36 + " (P8, T3)")

    # d4a: who waits for the supplier
    D["d4a"]["now"] = [x for x in D["d4a"]["now"] if not x.startswith("Phòng allotment")]
    D["d4a"]["now"] += [
        "Trả lời 20/10 (P8, V1): AA làm qua DMC mỗi nước, không hợp đồng trực tiếp với khách sạn; tour tailor-made, không khởi hành cố định, AA xác nhận trong 36–48 giờ. Từ 02/12 chỉ bán FIT (công tắc khởi hành cố định tắt).",
        "Nhịp nhắc đang chạy 24 / 12 / 8 / 6: nhắc ở giờ 12, 20, 28, 36, 44, 52 (4 lần sau khi đã quá hạn). Jira PR-33 (02/12) đã báo \"trả lời trong 24 giờ, nhắc sau 12 giờ và 20 giờ\".",
    ]
    opt("d4a", "A", label="Mọi dòng on request phải chờ DMC; chỗ DMC báo còn (allotment) coi như đã xác nhận")
    opt("d4a", "B", label="Mọi dòng đều hỏi DMC, kể cả chỗ DMC có allotment", detail="Chậm hơn mỗi booking.")
    opt("d4a", "C", label="Nhịp nhắc theo đúng Jira: tối đa 2 lần nhắc trước hạn, quá hạn thì báo nhân viên",
        detail="Sửa trên Pricing > Policy, không cần code; khớp con số đã báo trên PR-33.")
    D["d4a"]["rec"] = "A + C"
    D["d4a"]["advice"] = ("A đã code và chạy live. Nên chọn thêm C để nhịp nhắc khớp con số đã báo chị trên PR-33"
                          " (hiện hệ thống nhắc thêm 4 lần sau hạn).")
    add_src("d4a", CRM36 + " (P8, V1)", "https://adventure-asia.atlassian.net/browse/PR-33?focusedCommentId=10753")

    # d4c: deposit
    D["d4c"]["now"] = [
        "Câu 10 (02/12): dùng điều kiện như đang chạy; luật sư đọc cùng hợp đồng đại lý.",
        "Điều kiện đang hiện cho đại lý (Jira PR-26, 27/11): cọc 30 % khi xác nhận, hoá đơn đến hạn sau 14 ngày; phần còn lại 30 ngày trước khởi hành; nhắc từ ngày 1, treo ở ngày 30.",
        "Mặc định PR-33 (02/12) lại ghi hạn cọc 3 ngày làm việc: hai con số lệch nhau.",
        "Trả lời 20/10 (G4): đại lý trả theo đợt tuỳ quy định của nhà cung cấp, có thể 2–3 lần.",
        "Chính sách huỷ hiện trên mọi báo giá và khoá khi xác nhận.",
    ]
    D["d4c"]["q"] = "PR-33 câu 5: hạn trả cọc của đại lý (14 ngày đã duyệt 02/12 hay 3 ngày làm việc theo PR-33)"
    D["d4c"]["options"] = [
        ["A", "Đổi hạn cọc xuống 3 ngày làm việc sau khi AA xác nhận; quá hạn nhắc, không tự huỷ",
         "Khung \"Booking conditions with AA\" trong CRM đổi theo; sửa trên Pricing > Policy."],
        ["B", "Giữ 14 ngày như đang chạy (đã duyệt 02/12)", "Không đổi gì; giữ chỗ với DMC lâu hơn trước khi có cọc."],
        ["C", "Quá hạn cọc thì tự huỷ giữ chỗ", "Cần thêm job tự huỷ."],
    ]
    D["d4c"]["rec"] = "A"
    D["d4c"]["extra"] = "Trả nhiều đợt theo DMC (G4) để sau pilot."
    D["d4c"]["advice"] = ("DMC thường chỉ giữ chỗ vài ngày; 3 ngày làm việc an toàn hơn cho AA. Nếu chị muốn"
                          " giữ 14 ngày thì chọn B, chỉ cần sửa Jira PR-33.")
    add_src("d4c", "docs/research/business-owner/answers-2026-12-02.md (câu 10)", CRM36 + " (G4)",
            "https://adventure-asia.atlassian.net/browse/PR-26?focusedCommentId=10712")

    # d5: pilot date
    D["d5"]["now"] = [
        "Câu 1 (02/12): \"Not now\", chưa chọn đại lý pilot.",
        "Trả lời 20/10 (T1): chiến dịch quảng cáo dự kiến tháng 2/2027, sau khi chạy thử trơn tru.",
        "File 15 tour gợi ý (Trung Quốc 5, Bhutan 7, Hàn Quốc 3; đã có ảnh và giá tham khảo) gửi ở Jira PR-32 ngày 02/12: cột Pick? chưa ai điền. File nhập giá 844 tour gửi ở PR-31 ngày 01/12.",
        "Các cổng go-live chỉ có hạn tạm (31/12/2026, 15/01/2027); bản build prod cần 3–4 tuần, chưa bắt đầu.",
        "2/893 tour sẵn sàng bán; 840 tour thiếu khách sạn / dịch vụ; giá trọn gói DMC đã có để nhập nhanh.",
    ]
    opt("d5", "B", label="Giữ tháng 2/2027 làm mốc mở bán; đánh dấu Pick? trong file 15 tour 02/12",
        detail="Hạn mức AI cho thư pilot chỉ cần khi có đại lý.")
    add_src("d5", CRM36 + " (T1, T2)", "https://adventure-asia.atlassian.net/browse/PR-31",
            "https://adventure-asia.atlassian.net/browse/PR-32?focusedCommentId=10751")

    # d7: photos
    D["d7"]["now"] = [
        "Xếp: nước → thư mục tour → tên file là tên điểm; ~1.919 bản trùng giữa các tour.",
        "CIS chỉ đọc 7 thư mục chốt cứng ngày 01/10 (cột PHOTOS bảng Jira CON). 7 nước chưa có ảnh trong CIS.",
        "Trên Jira đã có: Nepal (CON-41, thư mục \"photos nepal\" 25/11, xếp theo tên điểm), Nhật (KAN-54, ảnh AA tự chụp); Lào (CON-31) chưa có link; Thái Lan (KAN-55) mới có sheet. Thiếu hẳn: India, Pakistan, Vietnam.",
        "Philippines 0/46 tour ghép được; Sri Lanka 2/122. CIS không có nút tải ảnh; đại lý không tải ảnh tour.",
    ]
    D["d7"]["extra"] = "Nạp Nepal và Nhật vào CIS là việc kỹ thuật. Thư mục Nepal xếp theo điểm đến, đúng kiểu thư viện của B: dùng làm ví dụ."
    add_src("d7", "apps/AA-CIS-App/services/photos/sync.py", "https://adventure-asia.atlassian.net/browse/CON-41",
            "https://adventure-asia.atlassian.net/browse/KAN-54")

    # d8 -> quick
    g["DECISIONS"] = [d for d in g["DECISIONS"] if d["id"] != "d8"]
    g["QUICK"].insert(0, ["A0", "Tour đang bị giữ (73: 48 tour cưỡi voi + 25 chờ Review Queue): câu 12 (02/12) đã chọn giao một nhân viên đọc từng tour và quyết bán hay sửa. Sổ pháp lý (c) còn ghi mặc định cũ \"giữ nguyên, không hạn\": phía kỹ thuật sửa sau họp.",
                          "Xác nhận tên nhân viên và số ngày xử lý mỗi tour (đặt trên trang cài đặt).",
                          "https://linear.app/aa-ecosys/issue/AA-1368"])

    # d10: second approver
    opt("d10", "A", label="Làm ngay sau họp. Người thứ hai hôm nay và trước pilot: chủ doanh nghiệp; lâu dài: một người không nhập liệu (chủ doanh nghiệp, kế toán hoặc người mới)",
        detail="Nhân viên content (info@) là người nhập liệu, hệ thống chặn tự duyệt.")
    add_src("d10", "https://adventure-asia.atlassian.net/browse/PR-27?focusedCommentId=10691")

    # d11: quote wording
    D["d11"]["now"][0] = ("Chữ trong CRM: \"Indicative: a quote is the binding price.\", \"… so the quote is the final price.\","
                          " và khung điều kiện \"A quote holds its price for {days} days\" (PR-26 27/11 đã báo \"giữ giá 14 ngày\").")
    D["d11"]["now"].append("Giữ giá 14 ngày là cam kết giá trước khi nhà cung cấp xác nhận, ngược quy tắc 3 của PR-33 và D4b.")
    opt("d11", "A", label="Đổi thành \"giá tham khảo – xác nhận sau khi nhà cung cấp đồng ý\"; \"final\" và giữ giá 14 ngày chỉ tính từ khi AA xác nhận")
    add_src("d11", "https://adventure-asia.atlassian.net/browse/PR-26?focusedCommentId=10712")

    # d12: content templates
    D["d12"]["now"][1] = ("Tài khoản đã cấp từ 24/11: info@ có quyền Content ở CIS và vai \"Product, ops & accounting\" ở Booking"
                          " (nhập gói nhà cung cấp và gói tour, không duyệt); còn thiếu lần đăng nhập đầu (kiểm 01/12). Tải lên có dry run, bản nháp chờ người thứ hai duyệt.")
    D["d12"]["now"].insert(2, "File nhập giá 844 tour đã gửi trên Jira PR-31 ngày 01/12.")
    opt("d12", "A", label="Nhân viên content đăng nhập lần đầu (xem D16) rồi tự tải / nhập 2 gói template")
    opt("d12", "B", label="Đợt đầu dùng file 01/12 trên PR-31 (đã điền sẵn); team content điền, tech lead nhập")
    add_src("d12", "https://adventure-asia.atlassian.net/browse/PR-31?focusedCommentId=10745")

    # quick corrections
    Q = {q[0]: q for q in g["QUICK"]}
    Q["A1"][1] = ("Con số kinh doanh đang chạy: giảm giá đại lý theo hạng 0 / 3 / 6 %; giá bán lẻ gợi ý = net + 25 %;"
                  " hạn mức AI theo gói báo ở 80 %, dừng hẳn ở 100 % (không thu phí vượt); \"Powered by AA\" mặc định tắt.")
    Q["A1"][2] = "Đồng ý như đang chạy (admin sửa được)."
    i = g["QUICK"].index(Q["A1"]) + 1
    g["QUICK"].insert(i, ["A1b", "10 câu mặc định CRM / Booking (M-OD, Jira PR-26 10/11, chưa trả lời): câu về khởi hành cố định và giữ chỗ trên ngày khởi hành không còn áp dụng (chỉ FIT từ 02/12); câu VNPay lệch trả lời 20/10 và USD-only.",
                          "Duyệt các câu còn áp dụng, bỏ câu khởi hành cố định; cổng thanh toán Stripe, VNPay chỉ khi có đại lý Việt Nam.", PR26_10636])
    Q["A2"][1] = ("Chia sẻ Drive (kiểm 03/12): sheet \"Open asks\" đang \"ai có link cũng sửa\"; thư mục \"Legal readiness packet\" (21/10) và"
                  " \"Template bổ sung dữ liệu (27/11)\" đang \"ai có link cũng bình luận\". Thư mục ảnh tour phải giữ mở link: job đồng bộ ảnh 04:00 đọc bằng API key.")
    Q["A2"][2] = "Sheet chuyển sang mời theo e-mail; 2 thư mục cũ thu hẹp hoặc gỡ; thư mục ảnh giữ nguyên tới khi ảnh vào CIS (D7-B)."
    Q["A2"][3] = SHEET
    Q["A3"][1] = ("3 vai của chủ doanh nghiệp: (1) người giữ quyền thứ hai (GitHub org, AWS quản lý, nhà đăng ký tên miền, break-glass; AA-1110),"
                  " cũng là người thứ hai nhận báo động khi AA mở dữ liệu khẩn cấp (P12: báo đại lý trong 72 giờ); (2) ký gói ISMS kèm chấp nhận rủi ro 8 tuần (AA-1166);"
                  " (3) đồng ký rà soát quyền theo quý, lần đầu 04/01/2027.")
    Q["A3"][2] = "Xác nhận 3 vai; ngày diễn tập chốt khi có ngày pilot."
    Q["A6"][1] = ("Ảnh 5 nước còn thiếu: nhân viên content gom và xếp ảnh (KAN-64), nộp ở cột PHOTOS bảng CON (Nepal đã nộp, CON-41)."
                  " Gộp với A5: thứ tự nước.")
    Q["A6"][2] = "Chốt hạn và thứ tự cho India, Pakistan, Vietnam, Lào, Thái Lan; mẫu nhập ảnh ở D13."
    Q["A6"][3] = "https://adventure-asia.atlassian.net/browse/KAN-64"
    Q["A7"][1] = ("2 điều khoản đối tác nháp trong Booking: \"lỗi giá\" (huỷ miễn phí trong 2 ngày, hoàn đủ) và \"phí khởi hành cố định\""
                  " (thiếu khách tối thiểu / chỗ giữ không dùng).")
    Q["A7"][2] = "Duyệt \"lỗi giá\" trong buổi cài đặt; \"phí khởi hành cố định\" giữ nháp, không hiện cho đại lý (chỉ FIT). Đóng sheet #6 và mục 9 PR-32."
    Q["A9"][1] = ("Phụ lục reseller AWS: billing transfer đã có hiệu lực từ 01/12, tài khoản hạ tầng vào tổ chức AWS công ty ngày 01/12;"
                  " phụ lục giờ là hợp thức hoá. Gỡ quyền admin của reseller trong tài khoản hạ tầng (OC-027) vẫn mở.")

    # new decisions
    for d in gap["decisions"]:
        nd = dict(d)
        nd["options"] = [_opt(o) for o in d["options"]]
        nd["src"] = [x.replace(".tmp-session/S301/l22-suppliers/plan.json", "docs/audits/2026-12-02-S301-session/l22-suppliers/README.md") for x in _src(d.get("src", []))]
        g["DECISIONS"].append(nd)
    for q in gap["quick"]:
        g["QUICK"].append([q["id"], q["text"], q["rec"], q["src"]])

    # stable order: by group then id number
    order = [k for k, _ in g["GROUPS"]]
    def key(d):
        n = d["id"][1:]
        num = int("".join(c for c in n if c.isdigit()) or 0)
        return (order.index(d["group"]) if d["group"] in order else 99, num, n)
    g["DECISIONS"].sort(key=key)
    prio = {"d1", "d14", "d2", "d4a", "d4c", "d11", "d5", "d7", "d12", "d10"}
    for d in g["DECISIONS"]:
        d["prio"] = d["id"] in prio
    g["META"]["before"].insert(0, "10 mục gắn nhãn \"Chốt hôm nay\" cần quyết trong buổi; các mục khác chốt nếu còn thời gian, hoặc chị chọn sau trên chính trang này.")
    late_updates(g)
    g["SHEET_FIXES"] = next(c for c in gap["corrections"] if c["id"] == "sheet-22")


def late_updates(g):
    """S303 evening: AA-1358 done, AA-1373 deployed; Jira PR-32 / PR-33 drafts held for this meeting."""
    g["PR33"]["rows"] = [list(r) for r in g["PR33"]["rows"]]
    for r in g["PR33"]["rows"]:
        if r[0] == "AA-1358":
            r[2] = "done"
            r[3] = ("Live 03/12: Booking từ chối xác nhận khi còn dòng chờ nhà cung cấp (409 kèm dòng còn mở, kiểm bằng lệnh "
                    "thật); trang khách ghi \"AA is confirming availability (not bookable yet)\", khách chưa bấm chấp nhận được; "
                    "tab \"Waiting for suppliers\" ghi tên tour và ngày đi.")
    b = g["META"]["before"]
    b[:] = [x for x in b if not x.startswith("Đang ship:")]
    b.insert(2, "Live thêm 03/12 tối: AA chỉ xác nhận booking khi mọi dòng nhà cung cấp đã đồng ý (AA-1358 xong); admin thứ hai reset đăng nhập cho nhân viên (code đã chạy, còn một lần thử thật).")
    b.append("Báo cáo PR-32 (câu 3, 9, 14) và PR-33 (4 phần đã chạy) đã soạn nhưng không đăng Jira: trình bày trực tiếp trong buổi này.")
