"""The pilot-set readiness list (AA-1465): the candidate tours the business owner marks keep / drop (owner session sheet,
item 1b), rendered from the CANDIDATE lines of sellable_today.py and the REVIEW lines of review_state.py.

Pure text; `snapshot.py --pilot-list <path>` reads the data and writes the file. Dev numbers are simulated: the page
says so and every price and supplier cell carries the label. Vietnamese, like the sheet. The file names suppliers, so
it is written under .tmp-session/ only (the repos are public) and never committed.
"""
from __future__ import annotations

from datetime import datetime

SIMULATED = "(mô phỏng)"
UNREAD = "chưa đọc được"
PIECES = {
    "live_tour": "không còn trong catalogue",
    "components": "thành phần hoặc gói DMC",
    "hotel_nights": "khách sạn từng đêm",
    "price": "giá đang hiệu lực",
    "supplier": "nhà cung cấp đang hoạt động",
    "operating_dmc": "DMC vận hành đang hoạt động",
    "sell_switch": "bật cờ bán",
}
REVIEW = {"pending": "đang chờ duyệt", "approved": "đã duyệt", "rejected": "bị trả lại", "skipped": "bỏ qua"}
NO_REVIEW = "không có trong hàng đợi"
HEAD = ("#", "Giữ / bỏ", "Tour", "Nước", "Ngày", "Ảnh", "Giá từ (mỗi khách, đoàn 2)", "Nhà cung cấp", "Review Queue",
        "Bán được hôm nay", "Còn thiếu")


def _cell(value: object) -> str:
    return " ".join(str(value).split()).replace("|", "/")


def _row(n: int, item: dict, review: dict[str, str] | None) -> list[str]:
    price, dmc = item.get("price"), item.get("operating_dmc")
    status = None if review is None else review.get(item["tour_key"])
    state = UNREAD if review is None else NO_REVIEW if status is None else REVIEW.get(status, status)
    return [
        str(n),
        "[ ] / [ ]",
        item.get("title") or item["tour_key"],
        item.get("country") or "chưa rõ",
        str(item.get("duration_days") or "chưa rõ"),
        UNREAD if item.get("photos") is None else str(item["photos"]),
        f"{price['amount']} {price['currency']} {SIMULATED}" if price else "chưa có",
        f"{dmc.get('name') or dmc['code']} [{dmc['status']}] {SIMULATED}" if dmc else "chưa đặt",
        state,
        "có" if item["sellable_today"] else "chưa",
        ", ".join(PIECES.get(p, p) for p in item["missing"]) or "không",
    ]


def render(summary: dict, items: list[dict], review: dict[str, str] | None, now: datetime) -> str:
    """The list as Markdown. ``review``: tour key -> Review Queue status, None when CIS was not read."""
    out = [
        f"# Danh sách tour ứng viên cho pilot ({len(items)} tour)",
        "",
        f"Sinh lúc {now.strftime('%d/%m/%Y %H:%M')} UTC từ hệ thống thử (Dev). **Giá và nhà cung cấp là số liệu mô "
        "phỏng, không phải giá bán hay hợp đồng thật.**",
        "",
        f"Tour đang live: {summary['live_tours']}; bán được hôm nay: {summary['sellable_today']}. "
        "Đánh dấu giữ hoặc bỏ từng tour, thêm tour khác nếu cần.",
        "",
        "| " + " | ".join(HEAD) + " |",
        "|" + "---|" * len(HEAD),
    ]
    out += ["| " + " | ".join(_cell(c) for c in _row(n, item, review)) + " |" for n, item in enumerate(items, 1)]
    return "\n".join(out) + "\n"
