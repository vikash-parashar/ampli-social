#!/usr/bin/env python3
"""Print the spec for today's slot (a = morning, b = evening, IST) that isn't posted yet."""
import json, os, sys, datetime
slot = sys.argv[1]
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).date().isoformat()
posted = {p["id"] for p in (json.load(open("posted.json")) if os.path.exists("posted.json") else [])}
p = f"content/videos/{today}-{slot}.json"
if os.path.exists(p) and os.path.basename(p)[:-5] not in posted: print(p)
