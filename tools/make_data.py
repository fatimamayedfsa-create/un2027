#!/usr/bin/env python3
"""Build data.json for the managers' page from a db_query export (one JSON object per line).
Usage: python3 tools/make_data.py <export.txt>
Only approved events and only these public fields are written."""
import json, sys, datetime
FIELDS = ["short", "name", "start", "end", "period", "place", "track", "prio", "lat", "lon"]
src = sys.argv[1]
rows = []
for line in open(src, encoding="utf-8"):
    i = line.find("{")
    if i < 0:
        continue
    try:
        o = json.loads(line[i:])
    except Exception:
        continue
    d = o.get("data") or {}
    if d.get("appr") != "معتمد":
        continue
    r = {"id": o.get("id")}
    for k in FIELDS:
        v = d.get(k)
        if v not in (None, ""):
            r[k] = v
    rows.append(r)
rows.sort(key=lambda r: (r.get("start") or "9999", r.get("short", "")))
new_events = json.dumps(rows, ensure_ascii=False, sort_keys=True)
try:
    old = json.load(open("data.json", encoding="utf-8"))
    old_events = json.dumps(old.get("events", []), ensure_ascii=False, sort_keys=True)
except Exception:
    old_events = None
if old_events == new_events:
    print("UNCHANGED")
    sys.exit(0)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).isoformat(timespec="minutes")
json.dump({"updated": now, "events": rows}, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("CHANGED", len(rows))
