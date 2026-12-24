#!/usr/bin/env python3
"""record.py <spec> [yt_id] [meta_json] -> append to posted.json"""
import json, os, sys, datetime
spec = json.load(open(sys.argv[1])); yt = sys.argv[2] if len(sys.argv) > 2 else ""
meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else {}
posted = json.load(open("posted.json")) if os.path.exists("posted.json") else []
posted.append({"id": spec["id"], "date": spec.get("publish", datetime.date.today().isoformat()), "product": spec["product"],
               "title": spec["title"], "yt": yt, "fb": meta.get("fb", ""), "ig": meta.get("ig", "")})
json.dump(posted, open("posted.json", "w"), indent=1, ensure_ascii=False)
