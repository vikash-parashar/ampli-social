#!/usr/bin/env python3
"""Print Bhakti Katha page + reel stats (no token printed). Each metric is asked alone so one bad name doesn't sink the rest."""
import json, os, urllib.request, urllib.parse, urllib.error
G = "https://graph.facebook.com/v27.0"; TOK = os.environ["BHAKTI_PAGE_TOKEN"]
def get(path, **p):
    p["access_token"] = TOK
    try: return json.load(urllib.request.urlopen(f"{G}/{path}?{urllib.parse.urlencode(p)}", timeout=60))
    except urllib.error.HTTPError as e: return {"error": e.read().decode()[:200]}
me = get("me", fields="id,name,followers_count,fan_count")
print("PAGE", json.dumps(me, ensure_ascii=False))
for m in ["page_impressions_unique", "page_post_engagements", "page_video_views", "page_follows", "page_daily_follows_unique", "page_views_total"]:
    r = get(f"{me.get('id')}/insights", metric=m, period="day")
    print("PAGEINS", m, json.dumps([[v.get("end_time","")[:10], v.get("value")] for d in r.get("data", []) for v in d.get("values", [])] if "data" in r else r, ensure_ascii=False))
reels = get(f"{me.get('id')}/video_reels", fields="id,description,created_time,length", limit=50)
if "error" in reels: print("REELS", reels)
for v in reels.get("data", []):
    row = {"id": v["id"], "t": v.get("created_time","")[:16], "title": (v.get("description") or "")[:28].replace("\n"," "), "len": v.get("length")}
    for m in ["blue_reels_play_count", "fb_reels_total_plays", "fb_reels_replay_count", "post_impressions_unique", "post_video_avg_time_watched", "post_video_view_time", "post_video_followers", "post_video_social_actions", "post_video_retention_graph"]:
        r = get(f"{v['id']}/video_insights", metric=m)
        if "data" in r and r["data"]:
            val = r["data"][0]["values"][0]["value"]
            if m == "post_video_retention_graph" and isinstance(val, dict):
                val = {k: round(val[k], 2) for k in sorted(val, key=int) if int(k) % 5 == 0}
            row[m] = val
        elif "error" in r: row[m] = "ERR " + r["error"][:90]
    s = get(v["id"], fields="likes.summary(true).limit(0),comments.summary(true).limit(0)")
    row["likes"] = s.get("likes", {}).get("summary", {}).get("total_count"); row["comments"] = s.get("comments", {}).get("summary", {}).get("total_count")
    print("REEL", json.dumps(row, ensure_ascii=False))
