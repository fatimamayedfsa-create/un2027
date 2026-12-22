#!/usr/bin/env python3
"""Build data.json for the managers' page from db_query exports (one JSON object per line).
Usage: python3 tools/make_data.py <events_export.txt> [<mentions_export.txt>]
Only approved events, and only public fields of events and international reports, are written."""
import json, sys, datetime
EV_FIELDS = ["short", "name", "start", "end", "period", "place", "track", "prio", "lat", "lon"]
MEN_FIELDS = ["body", "title", "date", "ord", "kind", "says", "brief", "reply", "url"]
def rows_of(path):
    out = []
    for line in open(path, encoding="utf-8"):
        i = line.find("{")
        if i < 0:
            continue
        try:
            o = json.loads(line[i:])
        except Exception:
            continue
        out.append((o.get("id"), o.get("data") or {}))
    return out
def pick(i, d, fields):
    r = {"id": i}
    for k in fields:
        v = d.get(k)
        if v not in (None, ""):
            r[k] = v
    return r
events = [pick(i, d, EV_FIELDS) for i, d in rows_of(sys.argv[1]) if d.get("appr") == "معتمد"]
events.sort(key=lambda r: (r.get("start") or "9999", r.get("short", "")))
try:
    old = json.load(open("data.json", encoding="utf-8"))
except Exception:
    old = {}
if len(sys.argv) > 2:
    mentions = [pick(i, d, MEN_FIELDS) for i, d in rows_of(sys.argv[2])]
    mentions.sort(key=lambda r: (str(r.get("body", "")), r.get("ord") or 0))
else:
    mentions = old.get("mentions", [])
J = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True)
if J(old.get("events", [])) == J(events) and J(old.get("mentions", [])) == J(mentions):
    print("UNCHANGED")
    sys.exit(0)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).isoformat(timespec="minutes")
json.dump({"updated": now, "events": events, "mentions": mentions}, open("data.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("CHANGED", len(events), len(mentions))
