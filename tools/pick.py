#!/usr/bin/env python3
"""Print the first spec for today (IST) that isn't posted yet: content/videos/<date>-*.json, in name order."""
import json, os, glob, datetime
today = (datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)).date().isoformat()
posted = {p["id"] for p in (json.load(open("posted.json")) if os.path.exists("posted.json") else [])}
for p in sorted(glob.glob(f"content/videos/{today}-*.json")):
    if os.path.basename(p)[:-5] not in posted:
        print(p); break
