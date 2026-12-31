"""S329: FreeableMemory against the C3 trigger (< 300 MB for > 1 h/day on 3 days of an ISO week) and against the number
of connections. Input: mem.out, a GetMetricData answer (300 s periods) with the ids mmin (FreeableMemory Minimum), mavg
(FreeableMemory Average), conn (DatabaseConnections Maximum) and swap (SwapUsage Maximum). Days and weeks are UTC."""
import collections
import datetime as dt
import json
import statistics as st

MB = 1048576
d = {r["Id"]: dict(zip(r["Timestamps"], r["Values"])) for r in json.load(open("mem.out"))["MetricDataResults"]}
days = collections.defaultdict(lambda: {"u300": 0, "u200": 0, "low": 9e9, "conn": 0, "swap": 0})
for ts, avg in d["mavg"].items():
    day = days[dt.datetime.fromisoformat(ts).astimezone(dt.timezone.utc).date()]
    day["u300"] += 5 * (avg < 300 * MB)
    day["u200"] += 5 * (avg < 200 * MB)
    day["low"] = min(day["low"], d["mmin"][ts] / MB)
    day["conn"] = max(day["conn"], d["conn"].get(ts, 0))
    day["swap"] = max(day["swap"], d["swap"].get(ts, 0) / MB)
print("day (UTC)   min<300MB  min<200MB  lowest MB  max conn  max swap MB")
weeks = collections.defaultdict(list)
for k, v in sorted(days.items()):
    print(f"{k}  {v['u300']:9d}  {v['u200']:9d}  {v['low']:9.0f}  {v['conn']:8.0f}  {v['swap']:11.0f}")
    if v["u300"] > 60:
        weeks[k.isocalendar()[1]].append(k.isoformat())
for w, ds in sorted(weeks.items()):
    print(f"ISO week {w}: {len(ds)} day(s) with > 60 min below 300 MB -> {'FIRED' if len(ds) >= 3 else 'not fired'}: {ds}")
xs = [d["conn"][t] for t in d["mavg"] if t in d["conn"]]
ys = [d["mavg"][t] / MB for t in d["mavg"] if t in d["conn"]]
fit = st.linear_regression(xs, ys)
print(f"connections vs free memory: r = {st.correlation(xs, ys):.2f}, {fit.slope:.1f} MB per connection (n={len(xs)})")
bucket = collections.defaultdict(list)
for x, y in zip(xs, ys):
    bucket[int(x // 5 * 5)].append(y)
for b in sorted(bucket):
    print(f"  {b:2d}-{b + 4:2d} connections: n={len(bucket[b]):5d}  mean free {st.mean(bucket[b]):4.0f} MB  lowest {min(bucket[b]):4.0f} MB")
