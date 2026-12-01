"""Build the owner-facing intake workbook (Vietnamese) from the Booking price setup snapshot.

Reads only  .tmp-session/S300/workbook/workbench.json
Writes only .tmp-session/S300/workbook/out/AA-bang-du-lieu-tour-can-bo-sung.xlsx

Run: /home/nghiep/projects/AA-Ecosys/apps/AA-CIS-App/.venv/bin/python -I build_intake.py
"""

from __future__ import annotations

import json
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).resolve().parent
SRC = HERE / "workbench.json"
OUT_DIR = HERE / "out"
OUT = OUT_DIR / "AA-bang-du-lieu-tour-can-bo-sung.xlsx"

GREY = PatternFill("solid", fgColor="E7E6E6")
GREY_HEAD = PatternFill("solid", fgColor="BFBFBF")
YELLOW = PatternFill("solid", fgColor="FFF8D6")
YELLOW_HEAD = PatternFill("solid", fgColor="FFE699")
BLUE_HEAD = PatternFill("solid", fgColor="DDEBF7")
GREEN = PatternFill("solid", fgColor="E2EFDA")
EXAMPLE = PatternFill("solid", fgColor="FCE4D6")
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
BOLD = Font(bold=True)
TITLE = Font(bold=True, size=14)

# The policy group-size bands in force (pricing/pax_bands.py:8-9, describe() at l.120): 1, 2, 3, 4, 5-7, 8-10, 11+.
BANDS = [("1 khách", 1, 1), ("2 khách", 2, 2), ("3 khách", 3, 3), ("4 khách", 4, 4),
         ("5–7 khách", 5, 7), ("8–10 khách", 8, 10), ("11 khách trở lên", 11, None)]
CURRENCIES = ["USD", "EUR", "VND", "BTN"]  # sale price: USD/EUR only (selling currencies with FX on Dev, pricing/engine.py:36); VND/BTN only as a supplier net cost
PRICE_KIND = ["Giá nhà cung cấp (giá vốn)", "Giá bán cho đại lý"]
FIRMNESS = ["Chắc chắn", "Tạm tính"]

MISSING_VI = {
    "price": "chưa có giá bán cho đại lý",
    "components": "chưa gắn khách sạn / dịch vụ của nhà cung cấp (AA tự làm)",
    "rates": "chưa có bảng giá nhà cung cấp",
    "fx": "chưa duyệt tỷ giá",
    "rule": "chưa duyệt quy tắc giá",
    "sellable": "chưa mở bán cho đại lý",
    # "departures" deliberately left out: tours are tailor-made, no departure dates are asked.
}


COUNTRY_VI = {
    "Bhutan": "Bhutan", "China": "Trung Quốc", "India": "Ấn Độ", "Japan": "Nhật Bản", "Laos": "Lào",
    "Mongolia": "Mông Cổ", "Nepal": "Nepal", "Pakistan": "Pakistan", "Philippines": "Philippines",
    "South Korea": "Hàn Quốc", "Sri Lanka": "Sri Lanka", "Taiwan": "Đài Loan", "Thailand": "Thái Lan",
    "Vietnam": "Việt Nam", "Cambodia": "Campuchia", "Myanmar": "Myanmar", "Indonesia": "Indonesia",
    "Malaysia": "Malaysia",
}


def vi_key(text: str) -> str:
    """Sort key for Vietnamese text: diacritics dropped, so 'Ấn Độ' sorts under A, not after Z."""
    base = unicodedata.normalize("NFD", text.replace("Đ", "D").replace("đ", "d"))
    return "".join(ch for ch in base if not unicodedata.combining(ch)).lower()


def country_vi(name: str | None) -> str:
    return COUNTRY_VI.get(name or "", name or "(không rõ nước)")


SEASON_VI = {"low": "thấp điểm", "high": "cao điểm", "peak": "cao điểm", "shoulder": "giao mùa"}


def money(amount: str | None, currency: str | None) -> str:
    """Vietnamese thousands separator (dot), as in the example rows: 2.450 USD."""
    if not amount:
        return ""
    try:
        val = float(amount)
    except ValueError:
        return f"{amount} {currency or ''}".strip()
    return f"{val:,.0f} {currency or ''}".replace(",", ".").strip()


NEED_HEAD = "CẦN ĐIỀN GIÁ vào các ô vàng của dòng này."
AA_SIDE = "(Phần còn lại, như gắn khách sạn / dịch vụ và bật mở bán: AA tự làm.)"


def missing_text(it: dict) -> str:
    step = it["next_step"]
    if step == "done":
        return "Đủ dữ liệu, đại lý đã báo giá được. Không cần điền."
    if step == "make_sellable":
        return "Đã có giá từ bảng giá nhà cung cấp; chỉ còn bật mở bán (AA tự làm). Không cần điền."
    if not it["checks"]["price"]["ok"]:
        if it["sellable"]:
            state = "Tour đang bật bán nhưng chỉ có giá tạm, chưa có giá chính thức, nên đại lý chưa báo giá được."
        else:
            state = "Tour chưa có giá nào nên chưa mở bán cho đại lý được."
        aa = [MISSING_VI[m] for m in ("fx", "rule") if m in it["missing"]]
        if aa:
            tail = f" (AA còn phải tự làm: {'; '.join(aa)}.)"
        else:
            tail = " (Gắn khách sạn / dịch vụ: AA tự làm.)" if it["sellable"] else f" {AA_SIDE}"
        return f"{NEED_HEAD} {state}{tail}"
    parts = [MISSING_VI[m] for m in ("sellable", "rates", "fx", "rule") if m in it["missing"]]
    body = "; ".join(parts)
    return (body[:1].upper() + body[1:] + ". AA tự làm, không cần điền.") if body else "Không cần điền."


def reference_text(it: dict) -> str:
    if it.get("from_price") and it["checks"]["price"]["ok"]:
        fp = it["from_price"]
        sname = SEASON_VI.get(str(fp.get("season") or "").lower(), fp.get("season"))
        season = f", mùa {sname}" if sname else ""
        return f"Giá hệ thống: từ {money(fp['amount'], fp['currency'])}/người{season}"
    if it.get("provisional"):
        pv = it["provisional"]
        return f"Giá tạm (chưa chính thức): {money(pv['amount'], pv['currency'])}/người"
    ref = it.get("reference")
    if ref and ref.get("raw"):
        raw = " ".join(str(ref["raw"]).split())
        if len(raw) > 160:
            raw = raw[:157] + "..."
        return f"Từ trang tour gốc, chưa kiểm: {raw}"
    return ""


def style_header(cell, fill, comment: str | None = None) -> None:
    cell.fill = fill
    cell.font = BOLD
    cell.alignment = CENTER
    cell.border = BOX
    if comment:
        c = Comment(comment, "AA")
        c.width, c.height = 320, 140
        cell.comment = c


# --------------------------------------------------------------------------------------------------------------------
# Column plan of "Tung tour" (and "Vi du"): (header, width, kind, help). kind: calc | input | key
COLUMNS: list[tuple[str, int, str, str]] = [
    ("Nước", 13, "calc", "Nước của tour (hệ thống điền sẵn)."),
    ("Tên tour", 46, "calc", "Tên tour trên danh mục (hệ thống điền sẵn)."),
    ("Số ngày", 8, "calc", "Số ngày của tour."),
    ("Đang bán cho đại lý?", 12, "calc", "Có = đại lý đang thấy và gửi yêu cầu báo giá được."),
    ("Đang thiếu", 44, "calc", "Tour này còn thiếu gì trong hệ thống. Dòng ghi 'CẦN ĐIỀN GIÁ' là dòng cần điền."),
    ("Giá tham khảo hiện có", 40, "calc",
     "Giá đang có trong hệ thống hoặc chép từ trang tour gốc (chưa ai kiểm). Chỉ để tham khảo."),
    ("Nhà cung cấp (đơn vị tổ chức tại điểm đến)", 24, "input",
     "Tên công ty lo phần dịch vụ tại điểm đến. Không bắt buộc nhưng nên có."),
    ("Email nhà cung cấp", 22, "input", "Không bắt buộc."),
    ("Tên mùa", 13, "input", "Không bắt buộc. Ví dụ: Thấp điểm, Cao điểm. Mỗi mùa một dòng."),
    ("Giá áp dụng từ ngày", 13, "input",
     "Bắt buộc. Giá này áp dụng cho khách bắt đầu tour từ ngày này (ngày/tháng/năm)."),
    ("Giá áp dụng đến ngày", 13, "input",
     "Bắt buộc. Giá này áp dụng cho khách bắt đầu tour đến hết ngày này (ngày/tháng/năm)."),
    ("Tiền tệ", 8, "input", "Bắt buộc. Mặc định USD. Giá bán cho đại lý: chỉ USD hoặc EUR. VND hoặc BTN (tiền ngultrum của Bhutan) chỉ dùng khi cột 'Giá này là' chọn giá nhà cung cấp (giá vốn)."),
    ("Giá này là", 18, "input",
     "Bắt buộc. 'Giá nhà cung cấp (giá vốn)': AA tự cộng lợi nhuận theo quy tắc giá đã duyệt. "
     "'Giá bán cho đại lý': hệ thống dùng đúng số này."),
] + [(f"Giá/người – {lbl}", 11, "input",
      f"Giá cả tour cho mỗi người, ở chung phòng đôi, khi đoàn có {lbl}. Bỏ trống nếu không có giá cho cỡ đoàn này "
      "(khi đó đoàn cỡ này chưa báo giá được)."
      + (" Không cộng sẵn phụ thu phòng đơn: hệ thống tự cộng cho khách đi một mình." if lo == 1 else ""))
     for lbl, lo, _ in BANDS] + [
    ("Phụ thu phòng đơn / người", 12, "input",
     "Không bắt buộc nhưng nên có. Số tiền thêm cho mỗi khách ở phòng riêng. Đoàn số lẻ sẽ cộng 1 phụ thu."),
    ("Giá trẻ em / người", 11, "input", "Không bắt buộc. Bỏ trống = AA tính theo tỷ lệ trẻ em của quy tắc giá."),
    ("Độ tuổi trẻ em", 11, "input", "Không bắt buộc. Ví dụ: 2–11."),
    ("Giá em bé / người", 11, "input", "Không bắt buộc. Em bé dưới 2 tuổi."),
    ("Giá chắc chắn hay tạm tính?", 13, "input", "Tạm tính = AA sẽ xác nhận lại với nhà cung cấp trước khi chốt."),
    ("Giá đã gồm", 34, "input", "Ví dụ: khách sạn 3 sao, ăn sáng, xe, hướng dẫn viên, vé tham quan."),
    ("Giá chưa gồm", 26, "input", "Ví dụ: vé máy bay quốc tế, visa, tiền tip."),
    ("Điều kiện hủy của nhà cung cấp", 26, "input", "Không bắt buộc. Ví dụ: hủy trước 30 ngày mất 10%."),
    ("Ghi chú", 30, "input", "Mọi điều khác AA cần biết."),
    ("Mã tour (hệ thống, đừng sửa)", 38, "key", "AA dùng mã này để nhập lại vào hệ thống. Đừng sửa, đừng xóa."),
]
COL = {name: i + 1 for i, (name, *_rest) in enumerate(COLUMNS)}
BAND_COLS = [COL[f"Giá/người – {lbl}"] for lbl, _, _ in BANDS]
GROUPS = [  # row-1 group headers: (first col name, last col name, label, fill)
    ("Nước", "Giá tham khảo hiện có", "HỆ THỐNG ĐIỀN SẴN – không sửa", GREY_HEAD),
    ("Nhà cung cấp (đơn vị tổ chức tại điểm đến)", "Giá này là", "THÔNG TIN GIÁ – điền vào ô vàng", YELLOW_HEAD),
    (f"Giá/người – {BANDS[0][0]}", f"Giá/người – {BANDS[-1][0]}",
     "GIÁ CẢ TOUR MỖI NGƯỜI (ở chung phòng đôi), theo số khách trong đoàn", YELLOW_HEAD),
    ("Phụ thu phòng đơn / người", "Ghi chú", "THÊM (không bắt buộc nhưng nên có)", YELLOW_HEAD),
    ("Mã tour (hệ thống, đừng sửa)", "Mã tour (hệ thống, đừng sửa)", "ẨN", GREY_HEAD),
]
DATE_COLS = [COL["Giá áp dụng từ ngày"], COL["Giá áp dụng đến ngày"]]
MONEY_COLS = BAND_COLS + [COL["Phụ thu phòng đơn / người"], COL["Giá trẻ em / người"], COL["Giá em bé / người"]]


def write_table_header(ws) -> None:
    for first, last, label, fill in GROUPS:
        a, b = COL[first], COL[last]
        if b > a:
            ws.merge_cells(start_row=1, start_column=a, end_row=1, end_column=b)
        style_header(ws.cell(row=1, column=a, value=label), fill)
        for c in range(a, b + 1):
            ws.cell(row=1, column=c).fill = fill
            ws.cell(row=1, column=c).border = BOX
    for name, width, kind, help_ in COLUMNS:
        c = COL[name]
        fill = YELLOW_HEAD if kind == "input" else GREY_HEAD
        style_header(ws.cell(row=2, column=c, value=name), fill, help_)
        ws.column_dimensions[get_column_letter(c)].width = width
    ws.row_dimensions[1].height = 30
    ws.row_dimensions[2].height = 58


def add_validations(ws, first_row: int, last_row: int) -> None:
    def rng(col: int) -> str:
        L = get_column_letter(col)
        return f"{L}{first_row}:{L}{last_row}"

    dv_cur = DataValidation(type="list", formula1='"' + ",".join(CURRENCIES) + '"', allow_blank=True,
                            showErrorMessage=True, errorTitle="Tiền tệ",
                            error="Chọn USD, EUR, VND hoặc BTN (VND, BTN chỉ cho giá vốn nhà cung cấp). Tiền khác: ghi vào Ghi chú.")
    dv_cur.add(rng(COL["Tiền tệ"]))
    dv_kind = DataValidation(type="list", formula1='"' + ",".join(PRICE_KIND) + '"', allow_blank=True,
                             showErrorMessage=True, errorTitle="Giá này là", error="Chọn một trong hai giá trị.")
    dv_kind.add(rng(COL["Giá này là"]))
    dv_firm = DataValidation(type="list", formula1='"' + ",".join(FIRMNESS) + '"', allow_blank=True,
                             showErrorMessage=True, errorTitle="Giá chắc chắn hay tạm tính?",
                             error="Chọn 'Chắc chắn' hoặc 'Tạm tính'.")
    dv_firm.add(rng(COL["Giá chắc chắn hay tạm tính?"]))
    dv_date = DataValidation(type="date", operator="between", formula1="DATE(2026,1,1)", formula2="DATE(2030,12,31)",
                             allow_blank=True, showErrorMessage=True, errorTitle="Ngày",
                             error="Nhập một ngày từ 2026 đến 2030, dạng ngày/tháng/năm, ví dụ 20/01/2027. "
                                   "Nếu máy vẫn báo lỗi, gõ năm-tháng-ngày: 2027-01-20.")
    for c in DATE_COLS:
        dv_date.add(rng(c))
    dv_num = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                            showErrorMessage=True, errorTitle="Giá", error="Chỉ nhập số (không ghi chữ, không ghi $).")
    for c in MONEY_COLS:
        dv_num.add(rng(c))
    for dv in (dv_cur, dv_kind, dv_firm, dv_date, dv_num):
        ws.add_data_validation(dv)


def format_row(ws, r: int, example: bool = False) -> None:
    for name, _w, kind, _h in COLUMNS:
        cell = ws.cell(row=r, column=COL[name])
        cell.border = BOX
        cell.alignment = WRAP
        if example:
            cell.fill = EXAMPLE
        else:
            cell.fill = YELLOW if kind == "input" else GREY
    for c in DATE_COLS:
        ws.cell(row=r, column=c).number_format = "DD/MM/YYYY"
    for c in MONEY_COLS:  # General: "#,##0.##" shows a trailing separator on whole numbers ("3,000.")
        ws.cell(row=r, column=c).number_format = "General"


# --------------------------------------------------------------------------------------------------------------------
SH_GUIDE, SH_OVERVIEW, SH_TOURS, SH_EXAMPLE = "Hướng dẫn", "Tổng quan", "Từng tour", "Ví dụ"


def vn_date(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{d}/{m}/{y}"


def build(data: dict) -> tuple[Workbook, dict]:
    items = data["items"]
    served = [x for x in items if x["in_catalog"]]
    not_served = [x for x in items if not x["in_catalog"]]
    served.sort(key=lambda x: (vi_key(country_vi(x["country"])), (x["title"] or "").lower()))
    stats: dict = {"total": len(items), "served": len(served), "not_served": len(not_served)}
    paused = sum(1 for x in not_served if x.get("catalog_state") == "paused")
    retired = len(not_served) - paused

    wb = Workbook()
    # ---------------------------------------------------------------- Huong dan
    ws = wb.active
    ws.title = SH_GUIDE
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 120
    need = sum(1 for x in served if not x["checks"]["price"]["ok"])
    stats["need_price"] = need
    lines: list[tuple[str, str]] = [
        ("title", "Bảng dữ liệu tour cần bổ sung"),
        ("text", f"Số liệu lấy từ hệ thống ngày {vn_date(data['today'])}. File này thay cho hai file Excel tải về trước đây "
                 "(file thiết lập giá và file mẫu nhà cung cấp): hai file đó là công cụ nhập liệu kỹ thuật của AA, "
                 "người ngoài đội kỹ thuật không cần đọc."),
        ("h", "1. File này dùng để làm gì"),
        ("text", f"Hệ thống có {len(items)} tour, trong đó {len(served)} tour đang trên danh mục (các tour "
                 f"còn lại đã tạm dừng hoặc ngừng, không có trong file). {need} tour chưa có giá bán cho đại lý, "
                 "nên đại lý chưa gửi yêu cầu báo giá được. Điều duy nhất hệ thống cần từ người nắm giá là: "
                 "giá cả tour mỗi người theo số khách trong đoàn, và giá đó áp dụng từ ngày nào đến ngày nào."),
        ("text", "Không cần điền ngày khởi hành: tour thiết kế riêng theo yêu cầu khách. Không cần điền mã khách sạn, "
                 "mã dịch vụ hay mã nhà cung cấp: AA tự làm phần đó."),
        ("h", "2. Màu sắc"),
        ("grey", "Ô xám = hệ thống điền sẵn (nước, tên tour, số ngày, đang thiếu gì, giá tham khảo). Đừng sửa."),
        ("yellow", "Ô vàng nhạt = chỗ cần điền."),
        ("green", "Ô xanh lá = tour đã có giá trong hệ thống, không cần điền."),
        ("example", f"Ô cam nhạt (trang '{SH_EXAMPLE}') = ví dụ minh họa, số liệu bịa, không phải tour thật."),
        ("text", "Cột cuối 'Mã tour' đang ẩn: AA dùng nó để nhập lại vào hệ thống. Đừng xóa cột này, đừng xóa dòng."),
        ("h", "3. Các trang trong file"),
        ("text", f"{SH_OVERVIEW}: mỗi nước có bao nhiêu tour, bao nhiêu tour đã có giá, bao nhiêu tour cần bổ sung."),
        ("text", f"{SH_TOURS}: mỗi dòng một tour, xếp theo nước rồi theo tên. Dùng nút lọc ở dòng tiêu đề để chọn "
                 "một nước, hoặc lọc cột 'Đang thiếu' theo chữ 'CẦN ĐIỀN GIÁ'."),
        ("text", f"{SH_EXAMPLE}: hai dòng mẫu đã điền đầy đủ, kèm cách hệ thống tính giá từ đó."),
        ("h", "4. Điền gì cho mỗi tour (bắt buộc)"),
        ("text", "a) Giá áp dụng từ ngày, đến ngày: giá dùng cho khách bắt đầu tour trong khoảng ngày này. "
                 "Ví dụ 20/01/2027 đến 31/03/2027."),
        ("text", "b) Tiền tệ (mặc định USD)."),
        ("text", "c) Giá này là: 'Giá nhà cung cấp (giá vốn)' hoặc 'Giá bán cho đại lý'. Nếu là giá vốn, hệ thống tự "
                 "cộng lợi nhuận theo quy tắc giá đã duyệt. Nếu là giá bán, hệ thống dùng đúng số đó."),
        ("text", "d) Giá cả tour cho mỗi người (ở chung phòng đôi) theo số khách trong đoàn: 1, 2, 3, 4, 5–7, 8–10, "
                 "11 trở lên. Điền ít nhất một cỡ đoàn. Cỡ nào bỏ trống thì đoàn cỡ đó chưa báo giá được. "
                 "Giá cho 1 khách cũng là giá ở phòng đôi: hệ thống tự cộng phụ thu phòng đơn cho khách đi một mình."),
        ("h", "5. Nên điền thêm (không bắt buộc)"),
        ("text", "Phụ thu phòng đơn / người (đoàn số lẻ sẽ cộng một phụ thu), giá trẻ em và độ tuổi, giá em bé, "
                 "tên nhà cung cấp và email, giá đã gồm / chưa gồm, điều kiện hủy, giá chắc chắn hay tạm tính, "
                 "ghi chú."),
        ("h", "6. Tour có nhiều mùa (cao điểm, thấp điểm)"),
        ("text", "Mỗi mùa một dòng. Chọn cả dòng của tour (bấm vào số dòng bên trái), Copy, rồi chuột phải vào "
                 "số dòng ngay bên dưới > 'Insert Copied Cells' (Excel tiếng Việt: 'Chèn Ô đã Sao chép'). Sửa ngày, tên mùa và giá ở dòng mới. "
                 "Hai dòng của cùng một tour không được trùng ngày."),
        ("h", "7. AA làm gì sau khi nhận file"),
        ("text", "AA nhập mỗi dòng thành một bảng giá nháp cho tour đó. Một người thứ hai kiểm và duyệt. Sau đó AA "
                 "bật 'mở bán' cho tour. Từ lúc đó đại lý thấy giá và gửi yêu cầu được."),
        ("text", "Mọi yêu cầu của đại lý cho các tour này đều ở trạng thái 'chờ xác nhận': AA hỏi lại nhà cung cấp "
                 "rồi mới chốt với đại lý."),
        ("text", "Không cần điền hết một lần: gửi lại file theo từng nước cũng được. Tour nào chưa có giá thì bỏ trống."),
        ("h", "8. Ví dụ một dòng điền đầy đủ (số liệu bịa)"),
    ]
    r = 1
    for kind, text in lines:
        cell = ws.cell(row=r, column=2, value=text)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        if kind == "title":
            cell.font = TITLE
        elif kind == "h":
            cell.font = Font(bold=True, size=12)
            r += 0
        elif kind in ("grey", "yellow", "green", "example"):
            ws.cell(row=r, column=1).fill = {"grey": GREY, "yellow": YELLOW, "green": GREEN, "example": EXAMPLE}[kind]
            ws.cell(row=r, column=1).border = BOX
        ws.row_dimensions[r].height = {"title": 24, "h": 20}.get(kind) or max(15, 15 * (len(text) // 115 + 1))
        r += 1
    example_pairs = [
        ("Tên tour", "Ví dụ: Tour mẫu Bhutan — 8 Days (không phải tour thật)"),
        ("Nhà cung cấp", "Công ty Mẫu Thimphu (ví dụ)"),
        ("Tên mùa", "Thấp điểm"),
        ("Giá áp dụng", "từ 01/06/2027 đến 31/08/2027"),
        ("Tiền tệ / Giá này là", "USD / Giá bán cho đại lý"),
        ("Giá/người theo cỡ đoàn", "1 khách: 3.000 · 2 khách: 2.200 · 3 khách: 2.050 · 4 khách: 1.900 · "
                                   "5–7 khách: 1.750 · 8–10 khách: 1.600 · 11 trở lên: bỏ trống"),
        ("Phụ thu phòng đơn", "400"),
        ("Trẻ em / độ tuổi / em bé", "1.500 / 2–11 / 0"),
        ("Giá đã gồm", "Khách sạn 3 sao phòng đôi, ăn 3 bữa, xe và tài xế, hướng dẫn viên, phí bền vững, vé tham quan"),
        ("Giá chưa gồm", "Vé máy bay quốc tế, bảo hiểm du lịch, tiền tip"),
        ("Điều kiện hủy", "Hủy trước 30 ngày: 10%; 15–29 ngày: 50%; dưới 15 ngày: 100%"),
    ]
    for k, v in example_pairs:
        ws.cell(row=r, column=1).fill = EXAMPLE
        cell = ws.cell(row=r, column=2, value=f"{k}: {v}")
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 15 * (len(cell.value) // 115 + 1)
        r += 1
    ws.cell(row=r + 1, column=2, value=f"Trang '{SH_EXAMPLE}' có thêm dòng mùa cao điểm và cách hệ thống tính giá cho một "
                                       "đoàn cụ thể.").alignment = WRAP

    # ---------------------------------------------------------------- Tong quan
    ws = wb.create_sheet(SH_OVERVIEW)
    heads = ["Nước", "Số tour trên danh mục", "Đã có giá trong hệ thống", "Đang bật bán cho đại lý",
             "Đại lý báo giá được ngay", "Cần bổ sung giá", "Có giá tham khảo từ trang tour gốc (chưa kiểm)"]
    ws.cell(row=1, column=1, value=f"Tổng quan theo nước (số liệu ngày {vn_date(data['today'])})").font = TITLE
    for i, h in enumerate(heads, start=1):
        style_header(ws.cell(row=3, column=i, value=h), BLUE_HEAD)
        ws.column_dimensions[get_column_letter(i)].width = 16 if i > 1 else 18
    ws.column_dimensions["G"].width = 24
    agg: dict[str, Counter] = defaultdict(Counter)
    for x in served:
        a = agg[country_vi(x["country"])]
        a["total"] += 1
        a["priced"] += x["checks"]["price"]["ok"]
        a["sellable"] += bool(x["sellable"])
        a["done"] += x["next_step"] == "done"
        a["need"] += not x["checks"]["price"]["ok"]
        a["ref"] += bool(x.get("reference") and x["reference"].get("raw")) and not x["checks"]["price"]["ok"]
    r = 4
    tot = Counter()
    for country in sorted(agg, key=vi_key):
        a = agg[country]
        tot.update(a)
        vals = [country, a["total"], a["priced"], a["sellable"], a["done"], a["need"], a["ref"]]
        for i, v in enumerate(vals, start=1):
            c = ws.cell(row=r, column=i, value=v)
            c.border = BOX
            if i == 6 and v:  # bold, not yellow: yellow means "type here" everywhere else
                c.font = BOLD
        r += 1
    vals = ["Tổng", tot["total"], tot["priced"], tot["sellable"], tot["done"], tot["need"], tot["ref"]]
    for i, v in enumerate(vals, start=1):
        c = ws.cell(row=r, column=i, value=v)
        c.font = BOLD
        c.border = BOX
        c.fill = GREEN
    stats["overview"] = {k: tot[k] for k in ("total", "priced", "sellable", "done", "need", "ref")}
    notes = [
        f"Hệ thống có tổng cộng {len(items)} tour: {len(served)} tour đang trên danh mục (bảng trên) và "
        f"{len(not_served)} tour đã tạm dừng ({paused}) hoặc ngừng hẳn ({retired}) trên danh mục. "
        f"{len(not_served)} tour này không bán nên không đưa vào file, không cần điền.",
        "'Đã có giá' = giá tính từ bảng giá nhà cung cấp đã nhập. 'Đại lý báo giá được ngay' = đã có giá và đã bật bán.",
        "Tour đang bật bán nhưng chưa có giá chính thức thì đại lý vẫn chưa báo giá được: tour đó vẫn nằm trong "
        "cột 'Cần bổ sung giá'.",
        "'Giá tham khảo từ trang tour gốc' là đoạn chữ giá chép từ trang của nhà cung cấp; nhiều chỗ chưa đúng định dạng "
        "và chưa ai kiểm, nên không dùng thẳng làm giá bán được. Có thể dùng làm điểm xuất phát khi hỏi nhà cung cấp.",
    ]
    for n in notes:
        r += 2 if n is notes[0] else 1
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
        c = ws.cell(row=r, column=1, value=n)
        c.alignment = WRAP
        ws.row_dimensions[r].height = 32
    ws.freeze_panes = "B4"

    # ---------------------------------------------------------------- Tung tour
    ws = wb.create_sheet(SH_TOURS)
    write_table_header(ws)
    r = 3
    for x in served:
        if x["sellable"] and not x["checks"]["price"]["ok"]:
            selling = "Bật, nhưng chưa báo giá được"
        else:
            selling = "Có" if x["sellable"] else "Chưa"
        vals = {
            "Nước": country_vi(x["country"]),
            "Tên tour": x["title"] or "",
            "Số ngày": x["duration_days"],
            "Đang bán cho đại lý?": selling,
            "Đang thiếu": missing_text(x),
            "Giá tham khảo hiện có": reference_text(x),
            "Tiền tệ": "USD" if not x["checks"]["price"]["ok"] else None,
            "Mã tour (hệ thống, đừng sửa)": x["tour_key"],
        }
        for name, v in vals.items():
            ws.cell(row=r, column=COL[name], value=v)
        format_row(ws, r)
        if x["checks"]["price"]["ok"]:  # nothing to fill: mark the whole row grey-green
            for name, _w, kind, _h in COLUMNS:
                if kind == "input":
                    ws.cell(row=r, column=COL[name]).fill = GREEN
        r += 1
    last = r - 1
    stats["tung_tour_rows"] = last - 2
    add_validations(ws, 3, last + 500)  # room for added season rows
    ws.freeze_panes = ws.cell(row=3, column=COL["Đang bán cho đại lý?"])
    ws.auto_filter.ref = f"A2:{get_column_letter(len(COLUMNS))}{last}"
    ws.column_dimensions[get_column_letter(COL["Mã tour (hệ thống, đừng sửa)"])].hidden = True
    ws.sheet_view.zoomScale = 90

    # ---------------------------------------------------------------- Vi du
    ws = wb.create_sheet(SH_EXAMPLE)
    write_table_header(ws)
    ws.cell(row=1, column=COL["Nước"]).value = "VÍ DỤ – SỐ LIỆU BỊA, KHÔNG PHẢI TOUR THẬT"
    base = {
        "Nước": "Bhutan", "Tên tour": "VÍ DỤ: Tour mẫu Bhutan — 8 Days (không phải tour thật)", "Số ngày": 8,
        "Đang bán cho đại lý?": "Chưa",
        "Đang thiếu": f"{NEED_HEAD} Tour chưa có giá nào nên chưa mở bán cho đại lý được. {AA_SIDE}",
        "Giá tham khảo hiện có": "",
        "Nhà cung cấp (đơn vị tổ chức tại điểm đến)": "Công ty Mẫu Thimphu (ví dụ)",
        "Email nhà cung cấp": "sales@vi-du.example", "Tiền tệ": "USD", "Giá này là": "Giá bán cho đại lý",
        "Phụ thu phòng đơn / người": 400, "Giá trẻ em / người": 1500, "Độ tuổi trẻ em": "2–11",
        "Giá em bé / người": 0, "Giá chắc chắn hay tạm tính?": "Chắc chắn",
        "Giá đã gồm": "Khách sạn 3 sao phòng đôi, ăn 3 bữa, xe và tài xế, hướng dẫn viên, phí bền vững, vé tham quan",
        "Giá chưa gồm": "Vé máy bay quốc tế, bảo hiểm du lịch, tiền tip",
        "Điều kiện hủy của nhà cung cấp": "Hủy trước 30 ngày: 10%; 15–29 ngày: 50%; dưới 15 ngày: 100%",
        "Mã tour (hệ thống, đừng sửa)": "(ví dụ – không có mã thật)",
    }
    seasons = [
        ("Thấp điểm", date(2027, 6, 1), date(2027, 8, 31), [3000, 2200, 2050, 1900, 1750, 1600, None], "Mùa mưa"),
        ("Cao điểm", date(2027, 9, 1), date(2027, 11, 30), [3400, 2500, 2350, 2200, 2000, 1850, None],
         "Dòng thứ hai của cùng tour: chép dòng trên rồi sửa ngày, tên mùa, giá"),
    ]
    for i, (sname, d1, d2, prices, note) in enumerate(seasons):
        rr = 3 + i
        vals = dict(base, **{"Tên mùa": sname, "Giá áp dụng từ ngày": d1, "Giá áp dụng đến ngày": d2,
                             "Ghi chú": note})
        for name, v in vals.items():
            ws.cell(row=rr, column=COL[name], value=v)
        for c, p in zip(BAND_COLS, prices):
            ws.cell(row=rr, column=c, value=p)
        format_row(ws, rr, example=True)
    expl = [
        "Hệ thống đọc dòng 'Thấp điểm' như sau (minh họa):",
        "• Đoàn 2 người lớn, đi 10/07/2027: 2 × 2.200 = 4.400 USD (giá bán cho đại lý, trước chiết khấu riêng của "
        "từng đại lý).",
        "• Khách đi một mình: 3.000 + 1 phụ thu phòng đơn 400 = 3.400 USD.",
        "• Đoàn 3 người lớn: 3 × 2.050 + 1 phụ thu phòng đơn 400 = 6.550 USD (đoàn số lẻ: một người ở phòng đơn).",
        "• Đoàn 2 người lớn + 1 trẻ em 8 tuổi: đoàn tính là 3 khách (số lẻ) → 2 × 2.050 + 1 × 1.500 + 1 phụ thu "
        "phòng đơn 400 = 6.000 USD (nếu đại lý chọn phòng khác, phụ thu tính theo số phòng đơn thật).",
        "• Đoàn 12 người: cột '11 khách trở lên' bỏ trống → đoàn này chưa báo giá được, AA phải hỏi nhà cung cấp.",
        "• Nếu 'Giá này là' = 'Giá nhà cung cấp (giá vốn)': hệ thống cộng lợi nhuận và phí thẻ theo quy tắc giá "
        "đã duyệt để ra giá bán; người điền không cần tự tính.",
        "• Mọi yêu cầu của đại lý cho tour này ở trạng thái 'chờ xác nhận' cho tới khi AA xác nhận với nhà cung cấp.",
    ]
    rr = 7
    for e in expl:
        ws.merge_cells(start_row=rr, start_column=1, end_row=rr, end_column=8)
        c = ws.cell(row=rr, column=1, value=e)
        c.alignment = WRAP
        c.font = BOLD if rr == 7 else Font()
        ws.row_dimensions[rr].height = 30
        rr += 1
    ws.freeze_panes = ws.cell(row=3, column=COL["Đang bán cho đại lý?"])
    ws.column_dimensions[get_column_letter(COL["Mã tour (hệ thống, đừng sửa)"])].hidden = True

    wb.active = wb.sheetnames.index(SH_GUIDE)
    return wb, stats


def main() -> int:
    data = json.loads(SRC.read_text(encoding="utf-8"))
    wb, stats = build(data)
    OUT_DIR.mkdir(exist_ok=True)
    wb.save(OUT)
    warnings = []
    if data.get("degraded"):
        warnings.append(f"snapshot degraded: {data['degraded']}")
    bad = [x["tour_key"] for x in data["items"] if x["in_catalog"] and not x["title"]]
    if bad:
        warnings.append(f"{len(bad)} catalogue tours without title")
    print(json.dumps({"out": str(OUT), "stats": stats, "warnings": warnings}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
