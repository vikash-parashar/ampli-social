#!/usr/bin/env python3
"""Write reports/<date>.md: per video views, likes, how long people watch and where they drop off,
for YouTube (Data + Analytics API), Facebook and Instagram (Graph API). Stdlib only."""
import json, os, sys, datetime, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(__file__)); from youtube import token

def get(u, h=None):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=h or {}), timeout=60))
    except Exception as e: sys.stderr.write(f"stats GET failed {u.split('?')[0]}: {e}\n"); return {}

at = token(); H = {"Authorization": f"Bearer {at}"}
posted = json.load(open("posted.json")) if os.path.exists("posted.json") else []
recent = [p for p in posted if p["id"] != "test-dnd-1"][-40:]
today = datetime.date.today().isoformat()
ch = (get("https://www.googleapis.com/youtube/v3/channels?part=statistics,snippet&mine=true", H).get("items") or [{}])[0]
L = [f"# Ampli social report {today}", "",
     f"YouTube: {ch.get('statistics',{}).get('subscriberCount','?')} subscribers, {ch.get('statistics',{}).get('viewCount','?')} total views", ""]

# YouTube basic stats
ids = [p["yt"] for p in recent if p.get("yt")]; ys = {}
if ids:
    for it in get("https://www.googleapis.com/youtube/v3/videos?part=statistics,contentDetails&id=" + ",".join(ids), H).get("items", []):
        ys[it["id"]] = it
# YouTube Analytics: average % watched, and the audience curve (share still watching at 25/50/75/100%)
def yta(vid):
    q = {"ids": "channel==MINE", "startDate": "2026-12-01", "endDate": today, "filters": f"video=={vid}",
         "metrics": "views,averageViewDuration,averageViewPercentage,likes,shares,subscribersGained"}
    r = get("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), H)
    row = (r.get("rows") or [[None]*6])[0]; out = dict(zip(["views","avgDur","avgPct","likes","shares","subs"], row))
    q.update(metrics="audienceWatchRatio", dimensions="elapsedVideoTimeRatio")
    curve = {round(float(a), 2): b for a, b in (get("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), H).get("rows") or [])}
    pick = lambda x: next((round(v, 2) for k, v in sorted(curve.items()) if k >= x), None)
    out["curve"] = [pick(x) for x in (0.1, 0.25, 0.5, 0.75, 1.0)]
    return out

MT = os.environ.get("META_PAGE_TOKEN", ""); G = "https://graph.facebook.com/v27.0"
def fb(vid):
    if not (MT and vid): return {}
    r = get(f"{G}/{vid}/video_insights?metric=blue_reels_play_count,post_impressions_unique,post_video_avg_time_watched,post_video_likes_by_reaction_type&access_token={MT}")
    return {d["name"]: (d.get("values") or [{}])[0].get("value") for d in r.get("data", [])}
def ig(mid):
    if not (MT and mid): return {}
    r = get(f"{G}/{mid}/insights?metric=views,reach,likes,comments,shares,saved,ig_reels_avg_watch_time&access_token={MT}")
    return {d["name"]: (d.get("values") or [{}])[0].get("value") for d in r.get("data", [])}

L += ["| Date | Video | YT views | YT avg watched | YT still watching at 10/25/50/75/100% | FB plays | FB avg watch | IG views | IG avg watch | Likes YT/FB/IG |",
      "|---|---|---|---|---|---|---|---|---|---|"]
data = []
for p in reversed(recent):
    y = ys.get(p.get("yt"), {}); s = y.get("statistics", {}); a = yta(p["yt"]) if p.get("yt") else {}
    f = fb(p.get("fb")); i = ig(p.get("ig"))
    fbw = f.get("post_video_avg_time_watched"); igw = i.get("ig_reels_avg_watch_time")
    fl = f.get("post_video_likes_by_reaction_type") or {}
    curve = "/".join("-" if v is None else f"{int(v*100)}%" for v in a.get("curve", [])) or "-"
    L.append(f"| {p['date']} | {p['title'][:45]} | {s.get('viewCount','-')} | {a.get('avgPct') and str(round(a['avgPct']))+'%' or '-'} ({a.get('avgDur') or '-'}s) | {curve} | "
             f"{f.get('blue_reels_play_count','-')} | {fbw and round(fbw/1000,1) or '-'}s | {i.get('views','-')} | {igw and round(igw/1000,1) or '-'}s | "
             f"{s.get('likeCount','-')}/{sum(fl.values()) if isinstance(fl, dict) else '-'}/{i.get('likes','-')} |")
    data.append({"id": p["id"], "yt": {**s, **a}, "fb": f, "ig": i})
L += ["", "Analytics numbers can lag 1-2 days behind views. '-' means no data yet."]
os.makedirs("reports", exist_ok=True)
open(f"reports/{today}.md", "w").write("\n".join(L) + "\n"); open("reports/latest.md", "w").write("\n".join(L) + "\n")
json.dump(data, open("reports/latest.json", "w"), indent=1)
print("\n".join(L))
