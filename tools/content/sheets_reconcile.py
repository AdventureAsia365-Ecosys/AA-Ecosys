#!/usr/bin/env python3
"""AA-1415 phase 1: reconcile the content team's tour sheets with the tours in CIS, per country.

Inputs (both JSON, stdlib only, no network):
  --sheets  sheet tour records (schema "aa1415.sheets.v1"): one record per tour, block itineraries already folded,
            with country / countries, title (+ aliases), days, itinerary day count, field presence, price text,
            the removal flag and the source (file, tab, row); plus the team's removal list and overlap pairs.
  --cis     the CIS tour export (schema "aa1415.cis.v1"): one record per silver_aa_internal.raw_tours row, flags only
            (no source text). Either a JSON document {"schema", "tours": [...]} or the captured output of the
            read-only ECS exec export, whose tour lines start with "TOUR_JSON=".

Matching never relies on an exact string alone: each sheet tour is scored against every CIS tour of the same country
(any country of a cross-border sheet tour): title similarity over the title and its aliases (normalised: accents,
case, punctuation, "&", the "N days / N nights" part and a "(Guided)" suffix removed; equal, prefix, token overlap,
sequence ratio), plus the day count and the country. Assignment is one-to-one, best score first, active CIS tours
first, then retired ones, then trashed ones, so a tour that only lives in the trash or was retired shows as such.

CIS state of a tour (cis_state): "trashed" (deleted, or source / master trashed), "superseded" (older source version,
left out), "retired" (lifecycle_stage retired, or the master set to inactive: off sale but not in the trash) or
"active". An active tour whose lifecycle_stage is phasing_out stays active (still sold) but carries phasing_out=true:
it counts in its own column, and a removal-list tour that is already phasing out is listed apart from the removal-list
tours still fully active.

Output: per country counts (in sheets, in CIS, matched, missing either way, matched only in the trash, differing),
the per-tour lists, the field differences of matched tours, removal-list tours still active in CIS (and those already
phasing out) and overlap pairs whose both tours are live (active or phasing out, never retired or trashed). Written
as JSON (--out-json), Markdown tables (--out-md) and one CSV row per tour (--out-csv).

The two score limits are CLI options here because this is an offline audit tool with no settings store; when the
reconcile moves into CIS (AA-1415 scope 3) they become admin settings.

Run:  python3 tools/content/sheets_reconcile.py --sheets sheets.json --cis cis.json --out-md report.md
Test: python3 -m unittest discover -s tools/content -p 'test_*.py'
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

SHEETS_SCHEMA = "aa1415.sheets.v1"
CIS_SCHEMA = "aa1415.cis.v1"
DEFAULT_MIN_SCORE = 0.75
DEFAULT_HIGH_SCORE = 0.95

# Reference data, not thresholds: the countries of the CON-44 sheets and the names CIS may store for them.
COUNTRY_ISO2 = {
    "bhutan": "BT", "china": "CN", "south korea": "KR", "korea": "KR", "republic of korea": "KR", "laos": "LA",
    "lao pdr": "LA", "mongolia": "MN", "pakistan": "PK", "philippines": "PH", "sri lanka": "LK", "taiwan": "TW",
    "thailand": "TH", "vietnam": "VN", "viet nam": "VN", "maldives": "MV", "japan": "JP", "nepal": "NP",
    "cambodia": "KH", "india": "IN", "myanmar": "MM",
}
COMPARED_FIELDS = ("highlights", "inclusions", "exclusions", "best_time_to_go", "price_text")
CIS_FLAG = {"highlights": "has_highlights", "inclusions": "has_inclusions", "exclusions": "has_exclusions",
            "best_time_to_go": "has_best_time", "price_text": "has_price"}

_DURATION = re.compile(
    r"\b\d+\s*-?\s*(?:days?|nights?|d|n|hours?|hrs?)\b(?:\s*[/&,]\s*\d+\s*-?\s*(?:days?|nights?|d|n)\b)?", re.I)
_SUFFIX = re.compile(r"\((?:guided|private|\d{4})\)", re.I)


class InputError(ValueError):
    """An input file that does not have the expected schema."""


# ---------------------------------------------------------------- normalising

def norm_title(title: str | None, strip_duration: bool = False) -> str:
    """Lower case, no accents, '&' -> 'and', punctuation to spaces; optionally without the duration part."""
    t = unicodedata.normalize("NFKD", title or "")
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace("​", "").replace("&", " and ").lower()
    t = _SUFFIX.sub(" ", t)
    if strip_duration:
        t = _DURATION.sub(" ", t)
        t = re.sub(r"\b(?:day tour|day trip)\b", " daytour ", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


def country_code(name: str | None, iso2: str | None = None) -> str | None:
    if iso2:
        return iso2.strip().upper() or None
    if not name:
        return None
    return COUNTRY_ISO2.get(" ".join(str(name).lower().replace("_", " ").split()))


def _tokens(s: str) -> set[str]:
    return set(s.split())


def title_score(sheet_titles: list[str], cis_title: str) -> tuple[float, str]:
    """Best similarity of any sheet title or alias with the CIS title, and how it matched."""
    c, cd = norm_title(cis_title), norm_title(cis_title, True)
    best, how = 0.0, "none"
    for i, raw in enumerate(t for t in sheet_titles if t):
        a, ad = norm_title(raw), norm_title(raw, True)
        if not a:
            continue
        if a == c:
            return (1.0, "exact") if i == 0 else (0.99, "exact_alias")
        if ad and ad == cd:
            if best < 0.97:
                best, how = 0.97, "equal_without_duration"
            continue
        sa, sc = (ad or a).split(), (cd or c).split()
        short, long_ = (sc, sa) if len(sc) <= len(sa) else (sa, sc)
        if len(short) >= 2 and long_[: len(short)] == short and best < 0.85:
            best, how = 0.85, "prefix"
        ratio = SequenceMatcher(None, ad or a, cd or c).ratio()
        ta, tc = _tokens(ad or a), _tokens(cd or c)
        jacc = len(ta & tc) / max(1, len(ta | tc))
        s = round(max(ratio, jacc), 3)
        if s > best:
            best, how = s, "similar"
    return best, how


def match_score(sheet: dict, cis: dict) -> tuple[float, str]:
    """0..1: 80 % title, 15 % days (equal 1, one side unknown 0.5, different 0), 5 % same primary country."""
    ts, how = title_score([sheet.get("title")] + list(sheet.get("aliases") or []), cis.get("title") or "")
    sd, cd = sheet.get("days"), cis.get("days")
    days = 0.5 if (sd is None or cd is None) else (1.0 if int(sd) == int(cd) else 0.0)
    same_primary = 1.0 if sheet.get("_cc") == cis.get("_cc") else 0.0
    return round(0.80 * ts + 0.15 * days + 0.05 * same_primary, 4), how


# ---------------------------------------------------------------- loading

def load_sheets(path: Path) -> dict:
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    if doc.get("schema") != SHEETS_SCHEMA:
        raise InputError(f"{path}: schema {doc.get('schema')!r}, expected {SHEETS_SCHEMA!r}")
    for i, t in enumerate(doc.get("tours") or []):
        for k in ("key", "country", "title"):
            if not t.get(k):
                raise InputError(f"{path}: tour #{i} has no {k}")
        t["_cc"] = country_code(t["country"])
        t["_ccs"] = {country_code(c) for c in (t.get("countries") or [t["country"]])} - {None}
    return doc


def parse_cis_text(text: str) -> dict:
    """A JSON document, or the export's stdout (TOUR_JSON= lines and a COUNT= line)."""
    s = text.lstrip()
    if s.startswith("{"):
        doc = json.loads(s)
    else:
        tours, expected = [], None
        for line in text.splitlines():
            line = line.strip().replace("\r", "")
            if line.startswith("TOUR_JSON="):
                tours.append(json.loads(line[len("TOUR_JSON="):]))
            elif line.startswith("COUNT="):
                expected = int(line[len("COUNT="):])
        if expected is None:
            raise InputError("CIS export output has no COUNT= line: the run did not finish")
        if expected != len(tours):
            raise InputError(f"CIS export output holds {len(tours)} tour lines, COUNT={expected}: output was cut")
        doc = {"schema": CIS_SCHEMA, "tours": tours}
    if doc.get("schema") != CIS_SCHEMA:
        raise InputError(f"CIS export schema {doc.get('schema')!r}, expected {CIS_SCHEMA!r}")
    ids = Counter(t.get("tour_id") for t in doc["tours"])
    dup = [k for k, n in ids.items() if n > 1 or not k]
    if dup:
        raise InputError(f"CIS export has duplicate or empty tour_id: {dup[:3]}")
    for t in doc["tours"]:
        t["_cc"] = country_code(t.get("country"), t.get("country_iso2"))
        t["_state"] = cis_state(t)
        t["_phasing_out"] = t["_state"] == "active" and t.get("lifecycle_stage") == "phasing_out"
    return doc


CIS_STATES = ("active", "retired", "trashed")  # assignment order; superseded rows are left out


def cis_state(t: dict) -> str:
    """trashed (deleted / trashed source or master), superseded (older version), retired (lifecycle_stage retired or
    master inactive: off sale, not in the trash) or active (live; phasing_out is a flag on an active tour)."""
    if t.get("deleted") or t.get("source_status") == "trashed" or t.get("master_status") == "trashed":
        return "trashed"
    if t.get("source_status") == "superseded":
        return "superseded"
    if t.get("lifecycle_stage") == "retired" or t.get("master_status") == "inactive":
        return "retired"
    return "active"


# ---------------------------------------------------------------- reconcile

def _assign(sheet_tours: list[dict], cis_tours: list[dict], min_score: float, taken_sheet: set, taken_cis: set):
    """Greedy one-to-one assignment, best score first; ties broken by keys so the result is stable."""
    cands = []
    for s in sheet_tours:
        if s["key"] in taken_sheet:
            continue
        for c in cis_tours:
            if c["tour_id"] in taken_cis or c["_cc"] not in s["_ccs"]:
                continue
            score, how = match_score(s, c)
            if score >= min_score:
                cands.append((-score, s["country"], s["key"], c["tour_id"], how))
    cands.sort()
    out = []
    for neg, _country, skey, cid, how in cands:
        if skey in taken_sheet or cid in taken_cis:
            continue
        taken_sheet.add(skey)
        taken_cis.add(cid)
        out.append((skey, cid, -neg, how))
    return out


def field_diffs(s: dict, c: dict) -> list[str]:
    """Differences of a matched pair; '<field>: sheet only' means CIS lost the field."""
    out = []
    if norm_title(s.get("title"), True) != norm_title(c.get("title"), True) and \
            norm_title(c.get("title"), True) not in {norm_title(a, True) for a in s.get("aliases") or []}:
        out.append("title")
    if s.get("days") is not None and c.get("days") is not None and int(s["days"]) != int(c["days"]):
        out.append(f"days: sheet {s['days']} / CIS {c['days']}")
    si, ci = s.get("itinerary_day_count") or 0, c.get("itinerary_day_count") or 0
    if si and ci and si != ci:
        out.append(f"itinerary days: sheet {si} / CIS {ci}")
    elif si and not ci:
        # An export without has_itinerary (older shape) cannot tell an empty itinerary from one without day headings.
        if c.get("has_itinerary") is False:
            out.append("itinerary: sheet only")
        else:
            out.append(f"itinerary days: sheet {si} / CIS no day headings")
    fields = s.get("fields") or {}
    for f in COMPARED_FIELDS:
        sh = bool(fields.get(f)) or bool((s.get(f) or "").strip() if isinstance(s.get(f), str) else s.get(f))
        ch = bool(c.get(CIS_FLAG[f]))
        if sh and not ch:
            out.append(f"{f}: sheet only")
        elif ch and not sh:
            out.append(f"{f}: CIS only")
    return out


def reconcile(sheets: dict, cis: dict, min_score: float = DEFAULT_MIN_SCORE,
              high_score: float = DEFAULT_HIGH_SCORE) -> dict:
    stours = sheets["tours"]
    ctours = [c for c in cis["tours"] if c["_state"] != "superseded"]
    by_key = {s["key"]: s for s in stours}
    by_id = {c["tour_id"]: c for c in ctours}
    taken_s, taken_c = set(), set()
    pairs = []
    for state in CIS_STATES:
        group = [c for c in ctours if c["_state"] == state]
        pairs += [(k, i, sc, h, state) for k, i, sc, h in _assign(stours, group, min_score, taken_s, taken_c)]

    matched = []
    for skey, cid, score, how, state in sorted(pairs, key=lambda p: (by_key[p[0]]["country"], p[0])):
        s, c = by_key[skey], by_id[cid]
        matched.append(dict(
            country=s["country"], sheet_key=skey, sheet_title=s["title"], cis_tour_id=cid, cis_title=c.get("title"),
            cis_country=c.get("country"), cis_state=state, phasing_out=c["_phasing_out"],
            published=bool(c.get("published")), lifecycle_stage=c.get("lifecycle_stage"),
            master_status=c.get("master_status"), pipeline_status=c.get("pipeline_status"), score=score, how=how,
            confidence="high" if score >= high_score else "low", diffs=field_diffs(s, c),
            source=s.get("source")))
    missing = [dict(country=s["country"], sheet_key=s["key"], sheet_title=s["title"], days=s.get("days"),
                    countries=s.get("countries"), line=s.get("line"), source=s.get("source"),
                    has_itinerary=bool(s.get("itinerary_day_count")))
               for s in stours if s["key"] not in taken_s]
    cis_only = [dict(cis_country=c.get("country"), cis_tour_id=c["tour_id"], cis_title=c.get("title"),
                     cis_state=c["_state"], phasing_out=c["_phasing_out"], published=bool(c.get("published")),
                     lifecycle_stage=c.get("lifecycle_stage"), master_status=c.get("master_status"), days=c.get("days"),
                     source_file=c.get("source_file"), entry_origin=c.get("entry_origin"))
                for c in ctours if c["tour_id"] not in taken_c]

    mstate = {m["sheet_key"]: m for m in matched}
    removal_active, removal_phasing = [], []
    for s in stours:
        if s.get("removal"):
            m = mstate.get(s["key"])
            if m and m["cis_state"] == "active":
                (removal_phasing if m["phasing_out"] else removal_active).append(dict(
                    country=s["country"], sheet_key=s["key"], title=s["title"], cis_tour_id=m["cis_tour_id"],
                    published=m["published"]))
    overlap_live = []
    for p in sheets.get("overlap_pairs") or []:
        ma, mb = mstate.get(p.get("a")), mstate.get(p.get("b"))
        if ma and mb and ma["cis_state"] == mb["cis_state"] == "active":
            overlap_live.append(dict(country=p.get("country"), a=p["a"], b=p["b"], kind=p.get("kind"),
                                     a_cis=ma["cis_tour_id"], b_cis=mb["cis_tour_id"],
                                     both_published=ma["published"] and mb["published"],
                                     phasing_out=ma["phasing_out"] or mb["phasing_out"]))

    countries = sorted({s["country"] for s in stours} | {c.get("country") or "(none)" for c in ctours})
    per_country = []
    for country in countries:
        cc = country_code(country)
        st = [s for s in stours if s["country"] == country]
        in_cis = [c for c in ctours if (c.get("country") or "(none)") == country or (cc and c["_cc"] == cc)]
        mt = [m for m in matched if m["country"] == country]
        per_country.append(dict(
            country=country,
            sheet_tours=len(st),
            cis_active=sum(1 for c in in_cis if c["_state"] == "active"),
            cis_phasing_out=sum(1 for c in in_cis if c["_phasing_out"]),
            cis_retired=sum(1 for c in in_cis if c["_state"] == "retired"),
            cis_trashed=sum(1 for c in in_cis if c["_state"] == "trashed"),
            matched_active=sum(1 for m in mt if m["cis_state"] == "active"),
            matched_retired_only=sum(1 for m in mt if m["cis_state"] == "retired"),
            matched_trash_only=sum(1 for m in mt if m["cis_state"] == "trashed"),
            missing_in_cis=sum(1 for m in missing if m["country"] == country),
            cis_not_in_sheets=sum(1 for c in cis_only if c["cis_state"] == "active"
                                  and ((c["cis_country"] or "(none)") == country
                                       or (cc and country_code(c["cis_country"]) == cc))),
            low_confidence=sum(1 for m in mt if m["confidence"] == "low"),
            differing=sum(1 for m in mt if m["diffs"]),
            removal_still_active=sum(1 for r in removal_active if r["country"] == country),
            removal_phasing_out=sum(1 for r in removal_phasing if r["country"] == country),
        ))
    totals = {k: sum(r[k] for r in per_country) for k in per_country[0] if k != "country"} if per_country else {}
    return dict(schema="aa1415.reconcile.v1", min_score=min_score, high_score=high_score,
                per_country=per_country, totals=totals, matched=matched, missing_in_cis=missing,
                cis_not_in_sheets=cis_only, removal_still_active=removal_active,
                removal_phasing_out=removal_phasing, overlap_pairs_live=overlap_live,
                field_loss=_field_loss(matched))


def _field_loss(matched: list[dict]) -> dict:
    out: dict = defaultdict(Counter)
    for m in matched:
        for d in m["diffs"]:
            key = d.split(":")[0]
            tag = "sheet only" if "sheet only" in d else ("CIS only" if "CIS only" in d else "differs")
            out[m["country"]][f"{key} ({tag})"] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


# ---------------------------------------------------------------- output

def render_markdown(res: dict) -> str:
    cols = [("country", "Country"), ("sheet_tours", "In sheets"), ("cis_active", "CIS active"),
            ("cis_phasing_out", "CIS phasing out"), ("cis_retired", "CIS retired / inactive"),
            ("cis_trashed", "CIS trashed"), ("matched_active", "Matched (active)"),
            ("matched_retired_only", "Only in CIS retired"), ("matched_trash_only", "Only in CIS trash"),
            ("missing_in_cis", "Sheet, not in CIS"), ("cis_not_in_sheets", "CIS active, not in sheets"),
            ("differing", "Matched, differing"), ("low_confidence", "Low confidence"),
            ("removal_still_active", "Removal list, still active"),
            ("removal_phasing_out", "Removal list, phasing out")]
    lines = ["| " + " | ".join(h for _, h in cols) + " |", "|" + "---|" * len(cols)]
    for r in res["per_country"]:
        lines.append("| " + " | ".join(str(r[k]) for k, _ in cols) + " |")
    t = res["totals"]
    lines.append("| **Total** | " + " | ".join(f"**{t[k]}**" for k, _ in cols[1:]) + " |")
    lines += ["", "Field differences of matched tours (count of tours):", ""]
    for country, c in res["field_loss"].items():
        lines.append(f"- {country}: " + "; ".join(f"{k} {n}" for k, n in c.items()))
    lines += ["", f"Removal-list tours still active in CIS: {len(res['removal_still_active'])}"]
    for r in res["removal_still_active"]:
        lines.append(f"- {r['country']} {r['sheet_key']} {r['title']} (published: {'yes' if r['published'] else 'no'})")
    lines += ["", f"Removal-list tours already phasing out in CIS: {len(res['removal_phasing_out'])}"]
    for r in res["removal_phasing_out"]:
        lines.append(f"- {r['country']} {r['sheet_key']} {r['title']} (published: {'yes' if r['published'] else 'no'})")
    live = res["overlap_pairs_live"]
    lines += ["", f"Overlap pairs with both tours live in CIS: {len(live)}"]
    by = Counter((p["country"], p["kind"]) for p in live)
    for (country, kind), n in sorted(by.items()):
        lines.append(f"- {country}, {kind}: {n}")
    return "\n".join(lines) + "\n"


def render_csv(res: dict) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["status", "country", "sheet_key", "sheet_title", "cis_tour_id", "cis_title", "cis_state",
                "phasing_out", "score", "confidence", "diffs", "source_file", "source_tab", "source_row"])
    for m in res["matched"]:
        src = m.get("source") or {}
        w.writerow(["matched", m["country"], m["sheet_key"], m["sheet_title"], m["cis_tour_id"], m["cis_title"],
                    m["cis_state"], "yes" if m["phasing_out"] else "", m["score"], m["confidence"],
                    "; ".join(m["diffs"]), src.get("file"), src.get("tab"), src.get("row")])
    for m in res["missing_in_cis"]:
        src = m.get("source") or {}
        w.writerow(["sheet_only", m["country"], m["sheet_key"], m["sheet_title"], "", "", "", "", "", "", "",
                    src.get("file"), src.get("tab"), src.get("row")])
    for c in res["cis_not_in_sheets"]:
        w.writerow(["cis_only", c["cis_country"], "", "", c["cis_tour_id"], c["cis_title"], c["cis_state"],
                    "yes" if c["phasing_out"] else "", "", "", "", c.get("source_file"), "", ""])
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sheets", required=True, type=Path)
    ap.add_argument("--cis", required=True, type=Path)
    ap.add_argument("--min-score", type=float, default=DEFAULT_MIN_SCORE)
    ap.add_argument("--high-score", type=float, default=DEFAULT_HIGH_SCORE)
    ap.add_argument("--out-json", type=Path)
    ap.add_argument("--out-md", type=Path)
    ap.add_argument("--out-csv", type=Path)
    a = ap.parse_args(argv)
    try:
        res = reconcile(load_sheets(a.sheets), parse_cis_text(a.cis.read_text(encoding="utf-8")),
                        a.min_score, a.high_score)
    except (InputError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if a.out_json:
        a.out_json.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.out_csv:
        a.out_csv.write_text(render_csv(res), encoding="utf-8")
    md = render_markdown(res)
    if a.out_md:
        a.out_md.write_text(md, encoding="utf-8")
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
