#!/usr/bin/env python3
"""S312 AA-1412 live check helper (stdlib only). Calls the Booking admin BFF with the E2E owner's cookie file
(never printed). Subcommands:
  get PATH [k=v ...]            GET and print JSON
  dry CASE OUT.json            staff cancel DRY RUN of a case (no write), saved to OUT.json
  tiles OUT.json [--case C --dry D.json] [--keep-case K]
                               the cancellations_aa_loss tile vs the audit list it opens (+ optional row checks)
Base: https://booking.lumiguides.it.com/api/booking ; cookie: .tmp-session/S311/l1/.cookie-booking-owner
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

BASE = "https://booking.lumiguides.it.com/api/booking"
COOKIE = open("/home/nghiep/projects/AA-Ecosys/.tmp-session/S311/l1/.cookie-booking-owner", encoding="utf-8").read().strip()
AMOUNTS = ("aa_net_usd", "aa_net", "agency_fee", "agency_fee_usd", "supplier_fee_total_usd", "policy_scope",
           "aa_loses", "complete", "supplier_fees")


def call(method, path, params=None, body=None, key=False):
    url = f"{BASE}/{path}" + (f"?{urllib.parse.urlencode(params)}" if params else "")
    h = {"Accept": "application/json", "Cookie": COOKIE}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        h["Content-Type"] = "application/json"
    if key:
        h["Idempotency-Key"] = f"s312-aa1412-{uuid.uuid4().hex[:12]}"
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw or b"null")
        except ValueError:
            return e.code, raw.decode(errors="replace")[:300]


def tiles(out, case=None, dry=None, keep=None):
    rep = {}
    bad = 0
    st, summary = call("GET", "my-work/summary", {"items": "5"})
    t = {x["key"]: x for x in summary["tiles"]}.get("cancellations_aa_loss")
    rep["tile"] = t
    if t is None:
        print("FAIL tile missing")
        return 1
    st, listed = call("GET", "audit-logs", {**t["filter"], "limit": "200"})
    n = len(listed["items"])
    rep["list_count"] = n
    rep["list_rows"] = [{"id": r["id"], "at": r["at"], "action": r["action"], "entity_label": r["entity_label"],
                         "reason": (r.get("after") or {}).get("reason"),
                         "aa_net_usd": (r.get("after") or {}).get("aa_net_usd")} for r in listed["items"]]
    ok = t["available"] and t["count"] == n and t["band"] == "watch" and t["counts_toward_total"] is False
    print(f"{'OK  ' if ok else 'FAIL'} tile count={t['count']} list={n} days={t.get('days')} band={t['band']} filter={t['filter']}")
    for it in t.get("items", []):
        print(f"     item {it['label']} · {it['reason']} -> {it['href']}")
    bad += not ok
    if case:
        st, rows = call("GET", "audit-logs", {"q": case, "limit": "200"})
        loss = [r for r in rows["items"] if r["action"] == "b2b_cancellation.aa_loss" and r["entity_label"] == case]
        rep["case"] = {"code": case, "aa_loss_rows": len(loss), "row": loss[0] if loss else None,
                       "in_tile_list": any(r["entity_label"] == case for r in listed["items"])}
        print(f"{'OK  ' if len(loss) == 1 else 'FAIL'} {case}: {len(loss)} aa_loss row(s); in list={rep['case']['in_tile_list']}")
        bad += len(loss) != 1
        if loss and dry:
            d = json.load(open(dry, encoding="utf-8"))
            d = d.get("body", d)
            d = d.get("aa_view", d)
            cmp = {}
            for k in AMOUNTS:
                same = loss[0]["after"].get(k) == d.get(k)
                cmp[k] = {"row": loss[0]["after"].get(k), "dry": d.get(k), "same": same}
                print(f"{'OK  ' if same else 'FAIL'}   {k}: same={same}")
                bad += not same
            rep["case"]["compare"] = cmp
    if keep:
        st, rows = call("GET", "audit-logs", {"q": keep, "limit": "200"})
        loss = [r for r in rows["items"] if r["action"] == "b2b_cancellation.aa_loss" and r["entity_label"] == keep]
        inlist = any(r["entity_label"] == keep for r in listed["items"])
        rep["keep_case"] = {"code": keep, "aa_loss_rows": len(loss), "in_tile_list": inlist,
                            "all_actions": sorted({r["action"] for r in rows["items"]})}
        ok = not loss and not inlist
        print(f"{'OK  ' if ok else 'FAIL'} {keep} (AA keeps money): {len(loss)} aa_loss row(s), in list={inlist}")
        bad += not ok
    rep["result"] = "ok" if not bad else "FAILED"
    json.dump(rep, open(out, "w", encoding="utf-8"), indent=1, default=str)
    return 1 if bad else 0


def main():
    a = sys.argv[1:]
    if a[0] == "get":
        params = dict(x.split("=", 1) for x in a[2:])
        st, out = call("GET", a[1], params or None)
        print(st)
        print(json.dumps(out, indent=1, default=str))
        return 0 if st == 200 else 1
    if a[0] == "dry":
        st, out = call("POST", f"b2b-desk/bookings/{a[1]}/cancel", {"dry_run": "true"},
                       {"reason_code": "client_cancelled"}, key=True)
        print(st)
        if len(a) > 2:
            json.dump({"status": st, "body": out}, open(a[2], "w", encoding="utf-8"), indent=1, default=str)
        print(json.dumps(out, indent=1, default=str))
        return 0 if st == 200 else 1
    if a[0] == "tiles":
        kw = {}
        rest = a[2:]
        for i in range(0, len(rest), 2):
            kw[{"--case": "case", "--dry": "dry", "--keep-case": "keep"}[rest[i]]] = rest[i + 1]
        return tiles(a[1], **kw)
    return 2


if __name__ == "__main__":
    sys.exit(main())
