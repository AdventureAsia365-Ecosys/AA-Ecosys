"""S301 l22-prep (sheet row #11): a shortlist of ~15 candidate priority tours for the business owner to tick.

Inputs (read on Dev 02/12/2026 through the read-only E2E staff sessions, not kept in git):
  plans.json      Booking GET /booking/catalog/trip-plans (every catalogue tour: photos, sellable, places)
  workbench.json  Booking GET /booking/catalog/price-workbench (reference price from the source page, price status)
  rq-pending.json CIS GET /admin/review-queue (tours held for review are left out)
Criteria: in the live catalogue, at least one photo, a plausible USD reference price (usd_reference), not held for review, no price
yet; ranked 5-12 days first, then by photo count; per-country quota over the countries that have tour photos
(the most-requested destinations of the catalogue with photos): China 5, Bhutan 4, South Korea 3, Taiwan 2,
Mongolia 1 (a country with fewer candidates is topped up from the best leftovers).
usage: python3 build_shortlist.py <in dir> <out.xlsx>
"""
import json
import re
import sys
from collections import defaultdict

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

IN, OUT = sys.argv[1], sys.argv[2]
QUOTA = [("China", 5), ("Bhutan", 4), ("South Korea", 3), ("Taiwan", 2), ("Mongolia", 1)]
TOTAL = 15

plans = json.load(open(f"{IN}/plans.json"))
wb_items = {i["tour_key"]: i for i in json.load(open(f"{IN}/workbench.json"))["items"]}
held = {x["tour_id"] for x in json.load(open(f"{IN}/rq-pending.json"))}


def usd_reference(ref):
    """A plausible USD price per person from the reference text of the source page, or None: no other currency named
    (TWD / NTD / ...), then the first "$<amount>" in the first 40 characters of the text (so "2-5 Traveller : $945" gives 945, not the 2 the
    stored parse took), else the stored amount when its digits really are in the text; at least 100."""
    raw = ref.get("raw") or ""
    if ref.get("currency") != "USD" or re.search(r"TWD|NTD|NT\$|CNY|RMB|INR|KRW|BTN", raw, re.I):
        return None
    m = re.search(r"\$\s?(\d[\d,]*(?:\.\d+)?)", raw)
    if m and m.start() > 40:  # a "$" deep inside a price table is a supplement or a total, not the headline price
        return None
    if m:
        value = float(m.group(1).replace(",", ""))
    elif ref.get("amount") and str(int(float(ref["amount"]))) in raw.replace(",", ""):
        value = float(ref["amount"])
    else:
        return None
    # 100..20000: below is a parse slip, above is a local currency written with "$" (TWD pages: "$40,500pp").
    return value if 100 <= value <= 20000 else None


def rank(p):
    d = p.get("duration_days") or 0
    return (0 if 5 <= d <= 12 else 1 if 3 <= d <= 14 else 2, -(p.get("photo_count") or 0), p["title"])


by = defaultdict(list)
for p in plans:
    w = wb_items.get(p["source_id"])
    ref = (w or {}).get("reference") or {}
    if not w or usd_reference(ref) is None or not (p.get("photo_count") or 0) or p["tour_id"] in held:
        continue
    if w.get("status") == "priced" or (w.get("hand_rows") or 0) > 0:
        continue
    by[p["country"]].append((p, w))
for c in by:
    by[c].sort(key=lambda pw: rank(pw[0]))

picked = []
for country, n in QUOTA:
    picked += [(country, pw) for pw in by.get(country, [])[:n]]
# Top up (a country with fewer candidates than its quota) from the leftovers of every country, best rank first.
extra = sorted(((c, pw) for c, n in QUOTA for pw in by.get(c, [])[n:]), key=lambda x: rank(x[1][0]))
picked += extra[: max(0, TOTAL - len(picked))]

wb = Workbook()
guide = wb.active
guide.title = "How to use"
lines = [
    "Candidate priority tours: tick the ones to price first",
    "Prepared from the Dev catalogue on 2 December 2026. Nothing here is a decision: the business owner picks.",
    "",
    "1. In the sheet 'Shortlist', set 'Pick?' to Yes for each tour to price first (any number; No or empty = later).",
    "2. For each tour marked Yes, fill its row in the price intake workbook already sent on the price ticket",
    "   (one row per season: dates the price applies, price per person in a double room by group size, single",
    "   supplement, child price if any). The reference price below is copied from the tour's source page and was",
    "   never checked: it is a hint only, not an AA price.",
    "3. AA then imports the prices, a second person approves them, and AA switches the tour on for agencies.",
    "",
    "How the list was made: tours in the live catalogue with at least one photo, a reference price on the source",
    "page and no price yet, not held for content review; 5 to 12 days first, then the tours with the most photos;",
    "spread over the countries that already have tour photos. Taiwan and Mongolia have photos too, but their source",
    "pages give no usable USD price (Taiwan quotes TWD), so none of their tours qualified.",
    "Countries without tour photos yet (India, Sri Lanka, Nepal, Japan, Laos, Thailand, Pakistan, Philippines) are",
    "not on this list; any catalogue tour can still be priced, the list only suggests where to start.",
]
for i, t in enumerate(lines, 1):
    guide.cell(row=i, column=1, value=t)
guide["A1"].font = Font(bold=True, size=14)
guide.column_dimensions["A"].width = 120

ws = wb.create_sheet("Shortlist")
head = ["Pick? (Yes / No)", "Country", "Tour", "Days", "Photos", "Reference price on the source page (not checked)",
        "Reference amount (USD, not checked)", "Main places", "Open for agencies now?", "Tour key (system, do not edit)"]
ws.append(head)
for c in ws[1]:
    c.font = Font(bold=True)
    c.fill = PatternFill("solid", fgColor="DDDDDD")
    c.alignment = Alignment(wrap_text=True, vertical="top")
yellow = PatternFill("solid", fgColor="FFF2CC")
for country, (p, w) in picked:
    ref = w["reference"]
    places = ", ".join((p.get("destinations") or [])[:5])
    ws.append([None, country, p["title"], p.get("duration_days"), p.get("photo_count"), ref.get("raw"),
               usd_reference(ref), places,
               "Yes (no confirmed price yet)" if p.get("sellable") else "No", p["source_id"]])
    ws.cell(row=ws.max_row, column=1).fill = yellow
dv = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f"A2:A{ws.max_row}")
for col, width in zip("ABCDEFGHIJ", (14, 13, 62, 6, 8, 44, 16, 60, 18, 38)):
    ws.column_dimensions[col].width = width
for row in ws.iter_rows(min_row=2):
    for c in row:
        c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["J"].hidden = True
ws.freeze_panes = "B2"
wb.active = 1
wb.save(OUT)
print(len(picked), "tours")
for country, (p, w) in picked:
    print(f"  {country:12} {p.get('duration_days'):>3}d {p.get('photo_count'):>3}ph  {w['reference'].get('amount'):>9} {p['title'][:70]}")
