#!/usr/bin/env python3
"""Write reports/<date>.md: views/likes/comments of posted videos + channel subscribers. Stdlib only."""
import json, os, sys, datetime, urllib.request
sys.path.insert(0, os.path.dirname(__file__)); from youtube import token
at = token(); H = {"Authorization": f"Bearer {at}"}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H)))
posted = json.load(open("posted.json")) if os.path.exists("posted.json") else []
ch = get("https://www.googleapis.com/youtube/v3/channels?part=statistics,snippet&mine=true")["items"][0]
today = datetime.date.today().isoformat(); lines = [f"# Ampli social report {today}", "",
  f"YouTube channel {ch['snippet']['title']}: {ch['statistics'].get('subscriberCount','?')} subscribers, {ch['statistics'].get('viewCount','?')} total views", "",
  "| Date | Video | Views | Likes | Comments |", "|---|---|---|---|---|"]
ids = [p["yt"] for p in posted if p.get("yt")][-30:]
stats = {}
for i in range(0, len(ids), 50):
    for it in get("https://www.googleapis.com/youtube/v3/videos?part=statistics&id=" + ",".join(ids[i:i+50]))["items"]:
        stats[it["id"]] = it["statistics"]
for p in reversed(posted[-30:]):
    s = stats.get(p.get("yt"), {})
    lines.append(f"| {p['date']} | [{p['title'][:50]}](https://youtu.be/{p.get('yt')}) | {s.get('viewCount','-')} | {s.get('likeCount','-')} | {s.get('commentCount','-')} |")
os.makedirs("reports", exist_ok=True)
open(f"reports/{today}.md", "w").write("\n".join(lines) + "\n"); open("reports/latest.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
